"""V2 benign-only Isolation Forest and distance-based novelty candidates."""
from __future__ import annotations
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path
import joblib
import numpy as np
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
from . import features as v1_features, model as v1_model, cli as v1_cli, v2_features
from .model import digest, pcap_events
from .paths import validate_output
from .v2_features import CONTRACT, CONTRACT_SHA256, FEATURE_NAMES, SCHEMA, event_microseconds, extract

# The already examined V1 captures cannot be represented as fresh validation or test.
V1_DEVELOPMENT_HASHES = frozenset({
    'f14cdffaf2b5931b63e0105a062557c4346779835df895c12f2faf23e605846f',
    'e4e7ccdacc3580df83bcc1d76d5b157fef7f2168281a066730fc4d3223f88c6b',
    '4f1f899507b6cd0908498f57e105dac9576d8f16b38a6edd08219eec7ae0bcc2',
    '64010bc83e2e08c4d40ad16c77508f1137ca4974c4c5d9359443267a5382044b',
})
V1_BURST_SHA = '64010bc83e2e08c4d40ad16c77508f1137ca4974c4c5d9359443267a5382044b'
ALGORITHMS = ('iforest_v2', 'knn5_v2')
PREPROCESSING = {'scaler':'StandardScaler_train_only','iforest_v2':{'trees':100,'seed':42,'max_samples':'auto','contamination':'auto','n_jobs':1},
                 'knn5_v2':{'neighbors':5,'metric':'euclidean','algorithm':'auto','score':'mean_neighbor_distance'},
                 'calibration':'validation_95_percentile_higher_strict_greater'}
CONFIG_SHA256 = hashlib.sha256(json.dumps({'window':CONTRACT,'models':PREPROCESSING},sort_keys=True,separators=(',',':')).encode()).hexdigest()


def read_manifest(path: Path) -> tuple[dict, dict, list]:
    spec=json.loads(path.read_text())
    if set(spec) != {'schema','sessions'} or spec['schema'] != SCHEMA or not isinstance(spec['sessions'],list):
        raise ValueError('invalid V2 manifest')
    splits={'train':[],'validation':[],'test':[]}; ids=set(); hashes=set(); timebins=set(); exclusions=[]
    for item in spec['sessions']:
        if set(item) != {'session_id','split','label','pcap','sha256'} or item['split'] not in splits or item['label'] != 'TRUSTED_BENIGN':
            raise ValueError('all inputs must be declared trusted benign')
        if not isinstance(item['session_id'],str) or not item['session_id'] or item['session_id'] in ids: raise ValueError('invalid or duplicate session')
        p=Path(item['pcap'])
        if not p.is_absolute(): raise ValueError('absolute capture path required')
        p=p.resolve(strict=True)
        if not p.is_file() or p.stat().st_size>64*1024*1024: raise ValueError('invalid or oversized PCAP')
        sha=digest(p)
        if sha!=item['sha256'] or sha in hashes: raise ValueError('capture hash mismatch or duplicate')
        if sha==V1_BURST_SHA: raise ValueError('V1 burst cannot be benign training or evaluation')
        if item['split'] in {'validation','test'} and sha in V1_DEVELOPMENT_HASHES:
            raise ValueError('V1 observed capture is development evidence, not fresh validation/test')
        ids.add(item['session_id']); hashes.add(sha)
        events=pcap_events(p,item['session_id'])
        bins={event_microseconds(e['event_time_utc'])//5_000_000 for e in events}
        if bins & timebins: raise ValueError('overlapping session windows')
        timebins.update(bins)
        valid,excluded=extract(events); splits[item['split']].extend(valid)
        exclusions.extend({'split':item['split'],**row} for row in excluded)
    for key,minimum in [('train',20),('validation',10),('test',10)]:
        if len(splits[key]) < minimum: raise ValueError('insufficient complete windows: train 20, validation 10, test 10 required')
    return spec,splits,exclusions


def raw_score(model: dict, matrix):
    scaled=model['scaler'].transform(matrix)
    if model['algorithm']=='iforest_v2': return -model['estimator'].score_samples(scaled)
    return model['estimator'].kneighbors(scaled,return_distance=True)[0].mean(axis=1)


def train(manifest: Path, output: Path, algorithm: str) -> dict:
    if algorithm not in ALGORITHMS: raise ValueError('candidate must be selected before evaluation')
    spec,splits,exclusions=read_manifest(manifest); validate_output(output)
    if output.exists(): raise FileExistsError('model output already exists')
    source_root=Path(__file__).resolve().parents[3]
    try:
        git_sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source_root,text=True,stderr=subprocess.DEVNULL).strip()
        dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=source_root,text=True,stderr=subprocess.DEVNULL))
    except (OSError,subprocess.CalledProcessError): git_sha=os.getenv('HOMENET_AISS_LAB_CODE_COMMIT',''); dirty=None
    if not re.fullmatch(r'[0-9a-f]{40}',git_sha): raise ValueError('full Git commit required')
    x=np.array([r['features'] for r in splits['train']],dtype=np.float64)
    val=np.array([r['features'] for r in splits['validation']],dtype=np.float64)
    scaler=StandardScaler().fit(x)
    estimator=(IsolationForest(n_estimators=100,random_state=42,n_jobs=1,max_samples='auto',contamination='auto').fit(scaler.transform(x)) if algorithm=='iforest_v2'
               else NearestNeighbors(n_neighbors=5,metric='euclidean').fit(scaler.transform(x)))
    model={'schema':SCHEMA,'schema_sha256':CONTRACT_SHA256,'config_sha256':CONFIG_SHA256,
           'feature_names':list(FEATURE_NAMES),'features_sha256':digest(Path(v2_features.__file__)),
           'model_source_sha256':digest(Path(__file__)),
           'base_features_sha256':digest(Path(v1_features.__file__)),
           'pcap_reader_sha256':digest(Path(v1_model.__file__)), 'event_reader_sha256':digest(Path(v1_cli.__file__)),
           'sklearn_version':sklearn.__version__,'algorithm':algorithm,'scaler':scaler,'estimator':estimator,
           'training_manifest_sha256':digest(manifest)}
    model['threshold']=float(np.quantile(raw_score(model,val),.95,method='higher'))
    output.mkdir(mode=0o700,parents=False)
    artifact=output/'lab-v2-model.joblib'; joblib.dump(model,artifact)
    metadata={'schema':SCHEMA,'schema_sha256':CONTRACT_SHA256,'config_sha256':CONFIG_SHA256,'algorithm':algorithm,
              'contract':CONTRACT,'preprocessing':PREPROCESSING,
              'artifact_sha256':digest(artifact),'manifest_sha256':digest(manifest),'threshold':model['threshold'],
              'threshold_source':'validation only; 95th percentile higher; strictly greater',
              'sessions':spec['sessions'],'counts':{s:len(rows) for s,rows in splits.items()},
              'excluded_windows':exclusions,'git_commit':git_sha,'git_worktree_dirty':dirty,'python':sys.version,
              'numpy':np.__version__,'scikit_learn':sklearn.__version__,'platform':platform.platform(),
              'source_sha256':{n:digest(Path(__file__).parent/n) for n in ('v2_features.py','v2_model.py','v2_cli.py','v2_shadow.py')}}
    (output/'manifest.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
    return metadata


def load(path: Path, sha: str) -> dict:
    if len(sha)!=64 or digest(path)!=sha: raise ValueError('V2 artifact SHA-256 mismatch')
    # Operator must trust provenance: joblib is pickle and hash matching alone is not safe.
    m=joblib.load(path)
    if (m.get('schema')!=SCHEMA or m.get('schema_sha256')!=CONTRACT_SHA256 or m.get('config_sha256')!=CONFIG_SHA256
        or m.get('features_sha256')!=digest(Path(v2_features.__file__)) or m.get('feature_names')!=list(FEATURE_NAMES)
        or m.get('model_source_sha256')!=digest(Path(__file__))
        or m.get('base_features_sha256')!=digest(Path(v1_features.__file__))
        or m.get('pcap_reader_sha256')!=digest(Path(v1_model.__file__)) or m.get('event_reader_sha256')!=digest(Path(v1_cli.__file__))
        or m.get('sklearn_version')!=sklearn.__version__ or m.get('algorithm') not in ALGORITHMS
        or not np.isfinite(m.get('threshold',np.nan))): raise ValueError('incompatible V2 artifact')
    return m


def score(m: dict,row: dict) -> tuple[float,int]:
    if row.get('schema')!=SCHEMA or row.get('schema_sha256')!=CONTRACT_SHA256 or row.get('feature_names')!=list(FEATURE_NAMES):
        raise ValueError('V2 schema mismatch')
    values=row.get('features')
    if not isinstance(values,list) or len(values)!=len(FEATURE_NAMES) or any(type(v) not in (int,float) or not np.isfinite(v) for v in values):
        raise ValueError('invalid V2 feature vector')
    result=float(raw_score(m,np.asarray(values,dtype=np.float64).reshape(1,-1))[0])
    if not np.isfinite(result): raise ValueError('nonfinite V2 score')
    return result,int(result>m['threshold'])
