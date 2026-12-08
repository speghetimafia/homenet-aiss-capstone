"""Benign-only experimental model training and hash-verified shadow inference."""
from __future__ import annotations
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from scapy.utils import PcapReader
from . import features as feature_module
from .features import FEATURE_NAMES, SCHEMA, WINDOW_SECONDS, from_packet, timestamp, windows
from .paths import validate_output

MIN_TRAIN, MIN_VALIDATION, MIN_TEST = 20, 5, 5


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''): h.update(chunk)
    return h.hexdigest()


def pcap_events(path: Path, session_id: str) -> list[dict]:
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError('PCAP exceeds 64 MiB')
    events = []
    with PcapReader(str(path)) as reader:
        for packet in reader:
            if len(events) >= 100000:
                raise ValueError('PCAP exceeds packet limit')
            # Replay processing time is recorded separately; it does not affect features.
            events.append(from_packet(packet, session_id, datetime.now(timezone.utc)))
    return events


def read_manifest(path: Path) -> tuple[dict, dict]:
    """Predeclared benign sessions with distinct files, IDs and nonoverlapping times."""
    spec = json.loads(path.read_text())
    if set(spec) != {'schema', 'sessions'} or spec['schema'] != SCHEMA or not isinstance(spec['sessions'], list):
        raise ValueError('invalid training manifest')
    sets = {'train': [], 'validation': [], 'test': []}; ids = set(); hashes = set(); all_windows = set()
    for item in spec['sessions']:
        if set(item) != {'session_id','split','label','pcap','sha256'} or item['split'] not in sets or item['label'] != 'TRUSTED_BENIGN':
            raise ValueError('each session must be explicitly trusted benign with a valid split')
        if not isinstance(item['session_id'], str) or not item['session_id'] or item['session_id'] in ids:
            raise ValueError('duplicate or invalid session identity')
        p = Path(item['pcap'])
        if not p.is_absolute():
            raise ValueError('capture paths must be absolute')
        p = p.resolve(strict=True)
        if not p.is_file() or p.stat().st_size > 64 * 1024 * 1024:
            raise ValueError('capture must be a file of at most 64 MiB')
        actual = digest(p)
        if actual != item['sha256'] or actual in hashes:
            raise ValueError('source hash mismatch or duplicate capture')
        ids.add(item['session_id']); hashes.add(actual)
        events = pcap_events(p, item['session_id'])
        keys = {int(timestamp(event['event_time_utc']).timestamp() // WINDOW_SECONDS) for event in events}
        for key in keys:
            if key in all_windows:
                raise ValueError('overlapping windows across sessions or splits')
            all_windows.add(key)
        rows = windows(events, include_last=True)
        sets[item['split']].extend(rows)
    if any(len(sets[k]) < n for k,n in [('train', MIN_TRAIN), ('validation', MIN_VALIDATION), ('test', MIN_TEST)]):
        raise ValueError('insufficient separate benign windows: require 20 train, 5 validation, 5 test')
    return spec, sets


def train(manifest: Path, output: Path) -> dict:
    spec, splits = read_manifest(manifest)
    validate_output(output)
    source_root = Path(__file__).resolve().parents[3]
    try:
        git_sha = subprocess.check_output(['git','rev-parse','HEAD'], cwd=source_root, text=True, stderr=subprocess.DEVNULL).strip()
        dirty = bool(subprocess.check_output(['git','status','--porcelain'], cwd=source_root, text=True, stderr=subprocess.DEVNULL))
    except (OSError, subprocess.CalledProcessError):
        git_sha = os.environ.get('HOMENET_AISS_LAB_CODE_COMMIT', '')
        dirty = None
    if not re.fullmatch(r'[0-9a-f]{40}', git_sha):
        raise ValueError('a full Git code commit is required for model provenance')
    if output.exists(): raise FileExistsError('model output must not already exist')
    output.mkdir(mode=0o700, parents=False)
    xtrain = np.asarray([r['features'] for r in splits['train']], dtype=np.float64)
    xvalid = np.asarray([r['features'] for r in splits['validation']], dtype=np.float64)
    scaler = StandardScaler().fit(xtrain)
    detector = IsolationForest(n_estimators=100, max_samples='auto', contamination='auto', random_state=42, n_jobs=1).fit(scaler.transform(xtrain))
    # Higher score is more anomalous. Validation only; threshold is fixed before test.
    threshold = float(np.quantile(-detector.score_samples(scaler.transform(xvalid)), .95, method='higher'))
    obj = {'schema': SCHEMA, 'features': list(FEATURE_NAMES), 'scaler': scaler, 'detector': detector,
           'threshold': threshold, 'training_manifest_sha256': digest(manifest), 'sklearn_version': sklearn.__version__,
           'features_source_sha256': digest(Path(feature_module.__file__))}
    artifact = output / 'lab-model.joblib'
    joblib.dump(obj, artifact)
    meta = {'mode':'LAB_LIVE_MODEL_EXPERIMENTAL', 'schema':SCHEMA, 'artifact_sha256':digest(artifact),
            'manifest_sha256':digest(manifest), 'sessions':spec['sessions'], 'threshold':threshold,
            'threshold_method':'95th percentile validation -score_samples, higher', 'seed':42,
            'train_windows':len(splits['train']), 'validation_windows':len(splits['validation']),
            'test_windows':len(splits['test']), 'git_commit':git_sha, 'git_worktree_dirty':dirty, 'python':sys.version,
            'scikit_learn':sklearn.__version__, 'numpy':np.__version__, 'platform':platform.platform(),
            'features_source_sha256': obj['features_source_sha256'],
            'source_sha256': {name: digest(Path(__file__).parent / name) for name in ('features.py', 'model.py', 'cli.py', 'shadow.py')}}
    (output/'manifest.json').write_text(json.dumps(meta, indent=2, sort_keys=True)+'\n')
    return meta


def load(artifact: Path, expected_sha256: str) -> dict:
    if len(expected_sha256) != 64 or digest(artifact) != expected_sha256:
        raise ValueError('model artifact SHA-256 mismatch')
    # Only load an operator-trusted artifact: joblib/pickle can execute code.
    model = joblib.load(artifact)
    if (model.get('schema') != SCHEMA or model.get('features') != list(FEATURE_NAMES)
            or model.get('sklearn_version') != sklearn.__version__
            or model.get('features_source_sha256') != digest(Path(feature_module.__file__))
            or not np.isfinite(model.get('threshold', np.nan))):
        raise ValueError('incompatible lab artifact schema')
    return model


def score(model: dict, row: dict) -> tuple[float, int]:
    if row.get('schema') != SCHEMA or row.get('feature_names') != list(FEATURE_NAMES):
        raise ValueError('feature schema mismatch')
    if not isinstance(row.get('features'), list) or any(type(value) not in (int, float) for value in row['features']):
        raise ValueError('invalid feature vector')
    x = np.asarray(row['features'], dtype=np.float64)
    if x.shape != (len(FEATURE_NAMES),) or not np.isfinite(x).all():
        raise ValueError('invalid feature vector')
    value = float(-model['detector'].score_samples(model['scaler'].transform(x.reshape(1,-1)))[0])
    return value, int(value > model['threshold'])
