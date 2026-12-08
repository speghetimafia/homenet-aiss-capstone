"""Read-only V1 development diagnostics. Never changes models or findings."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import sklearn
from .features import FEATURE_NAMES, timestamp, windows
from .model import digest, load, pcap_events, score


def rows(path: Path) -> list[dict]:
    if path.stat().st_size > 8 * 1024 * 1024: raise ValueError('input too large')
    return [json.loads(line) for line in path.read_text().splitlines()]


def analyze(model: dict, splits: dict[str, list[dict]]) -> dict:
    result = {'scope':'DEVELOPMENT_DIAGNOSTICS_NOT_FINAL_EVALUATION', 'threshold':model['threshold'], 'splits':{},
              'perturbation_notice':'Synthetic one-feature edits can violate feature relationships; not packet observations.'}
    for name, data in splits.items():
        if not data: raise ValueError('empty diagnostic split')
        values = [score(model, row)[0] for row in data]
        grouped = {}
        for idx, row in enumerate(data): grouped.setdefault(row['session_id'], []).append(idx)
        boundaries = {index for indices in grouped.values() for index in (indices[0], indices[-1])}
        mat = np.asarray([row['features'] for row in data], dtype=float)
        corr = []
        for i in range(len(FEATURE_NAMES)):
            for j in range(i+1,len(FEATURE_NAMES)):
                if np.std(mat[:,i]) and np.std(mat[:,j]):
                    c = float(np.corrcoef(mat[:,i],mat[:,j])[0,1])
                    if abs(c) > .999999: corr.append([FEATURE_NAMES[i],FEATURE_NAMES[j],c])
        result['splits'][name] = {'count':len(values), 'score_min':min(values), 'score_max':max(values),
            'score_mean':float(np.mean(values)), 'boundary_candidate_scores':[values[i] for i in sorted(boundaries)],
            'interior_scores':[v for i,v in enumerate(values) if i not in boundaries],
            'max_score_window':data[int(np.argmax(values))]['window_start_epoch'],
            'max_score_packet_count':data[int(np.argmax(values))]['packet_count'],
            'feature_ranges':{n:[float(mat[:,i].min()),float(mat[:,i].max())] for i,n in enumerate(FEATURE_NAMES)},
            'near_perfect_correlations':corr}
    baseline = splits['train'][len(splits['train'])//2]
    base = np.asarray(baseline['features'], dtype=float)
    high = np.max(np.asarray([r['features'] for r in splits['train']],dtype=float),axis=0)
    perturb=[]
    for i,name in enumerate(FEATURE_NAMES):
        for multiple in (1, 10, 100):
            vector = base.copy(); vector[i] = high[i] + multiple * max(abs(high[i]),1)
            value,decision = score(model,{**baseline,'features':vector.tolist()})
            perturb.append({'feature':name,'multiple':multiple,'value':float(vector[i]),'score':value,'decision':decision})
    result['controlled_perturbations'] = perturb
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('artifact','train','validation','test','burst','pcap','live'): p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--sha256',required=True)
    a=p.parse_args(argv)
    model=load(a.artifact,a.sha256)
    result=analyze(model,{name:rows(getattr(a,name)) for name in ('train','validation','test','burst')})
    with a.live.open() as f:
        live=[json.loads(line) for line in f if line.strip()]
    live=[x for x in live if x.get('kind') != 'SESSION_END']
    replay=pcap_events(a.pcap,'diagnostic')
    if len(live) != len(replay): raise ValueError('packet counts differ')
    diffs=[]; mismatches=0
    for l,r in zip(live,replay):
        if any(l.get(k)!=r.get(k) for k in ('source','destination','protocol','length_bytes')): mismatches+=1
        diffs.append(abs((timestamp(l['event_time_utc'])-timestamp(r['event_time_utc'])).total_seconds()))
    result['timestamp_comparison']={'count':len(diffs),'tuple_mismatches':mismatches,'max_abs_seconds':max(diffs,default=0),
                                    'mean_abs_seconds':float(np.mean(diffs)) if diffs else 0}
    live_windows=windows(live,include_last=True); replay_windows=windows(replay,include_last=True)
    if [r['window_start_epoch'] for r in live_windows] != [r['window_start_epoch'] for r in replay_windows]:
        raise ValueError('packet windows differ')
    delta=np.abs(np.asarray([r['features'] for r in live_windows])-np.asarray([r['features'] for r in replay_windows]))
    result['timestamp_comparison']['feature_nonidentical_count']=int(np.count_nonzero(delta))
    result['timestamp_comparison']['feature_max_abs_delta']={name:float(delta[:,i].max()) for i,name in enumerate(FEATURE_NAMES)} if len(delta) else {}
    result['input_sha256']={name:digest(getattr(a,name)) for name in ('artifact','train','validation','test','burst','pcap','live')}
    result['provenance']={'recorded_utc':datetime.now(timezone.utc).isoformat(),
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[3],text=True).strip(),
        'diagnostic_source_sha256':digest(Path(__file__)), 'python':sys.version,
        'numpy':np.__version__,'scikit_learn':sklearn.__version__}
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))

if __name__ == '__main__': main()
