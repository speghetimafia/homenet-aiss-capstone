"""V2 training, replay and shadow watching; no privileged network operations."""
from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path
from .cli import read_events
from .model import digest, pcap_events
from .paths import validate_output
from .v2_features import extract
from .v2_model import ALGORITHMS, load, read_manifest, score, train
from .v2_shadow import persist


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('train'); s.add_argument('--manifest',type=Path,required=True); s.add_argument('--output',type=Path,required=True); s.add_argument('--algorithm',choices=ALGORITHMS,required=True)
    s=sub.add_parser('features'); s.add_argument('--pcap',type=Path,required=True); s.add_argument('--session',required=True); s.add_argument('--output',type=Path,required=True)
    for cmd in ('replay','watch'):
        s=sub.add_parser(cmd); s.add_argument('--model',type=Path,required=True); s.add_argument('--sha256',required=True); s.add_argument('--db',type=Path,required=True)
        if cmd=='replay': s.add_argument('--pcap',type=Path,required=True); s.add_argument('--session',required=True)
        else: s.add_argument('--events',type=Path,required=True); s.add_argument('--interval',type=float,default=2); s.add_argument('--once',action='store_true')
    s=sub.add_parser('evaluate'); s.add_argument('--manifest',type=Path,required=True); s.add_argument('--model',type=Path,required=True); s.add_argument('--sha256',required=True)
    s=sub.add_parser('report'); s.add_argument('--db',type=Path,required=True); s.add_argument('--session',required=True)
    a=p.parse_args(argv)
    try:
        if a.cmd=='train': print(json.dumps(train(a.manifest,a.output,a.algorithm),sort_keys=True))
        elif a.cmd=='features':
            valid,excluded=extract(pcap_events(a.pcap,a.session)); validate_output(a.output)
            if not valid: raise ValueError('no eligible V2 windows')
            with a.output.open('x') as f:
                f.write(json.dumps({'eligible':valid,'excluded':excluded},sort_keys=True)+'\n')
            print(f'{len(valid)} eligible, {len(excluded)} excluded; no inference')
        elif a.cmd=='report':
            from .v2_shadow import report
            print(json.dumps(report(a.db,a.session),sort_keys=True))
        elif a.cmd=='evaluate':
            m=load(a.model,a.sha256)
            if digest(a.manifest)!=m['training_manifest_sha256']: raise ValueError('manifest differs from predeclared split')
            _,splits,excluded=read_manifest(a.manifest); results=[score(m,r)[1] for r in splits['test']]
            print(json.dumps({'mode':'BENIGN_HELDOUT_TEST','model_version':m['algorithm'],'windows':len(results),'flagged':sum(results),'false_positive_rate':sum(results)/len(results),'excluded':len([e for e in excluded if e['split']=='test']),'model_sha256':a.sha256}))
        else:
            validate_output(a.db); m=load(a.model,a.sha256)
            if a.cmd=='replay':
                valid,excluded=extract(pcap_events(a.pcap,a.session))
                result=persist(a.db,m,a.sha256,valid,excluded,'PCAP_REPLAY',digest(a.pcap),a.pcap.stat().st_size,closed=True)
                print(f'V2 recorded {result[0]} decisions, {result[1]} exclusions')
            else:
                if not .2<=a.interval<=60: raise ValueError('poll interval must be 0.2..60 seconds')
                while True:
                    events,closed,source_hash,size=read_events(a.events)
                    valid,excluded=extract(events)
                    result=persist(a.db,m,a.sha256,valid,excluded,'LIVE_CAPTURE_FILE',source_hash,size,closed=closed)
                    print(f'V2 recorded {result[0]} decisions, {result[1]} exclusions',flush=True)
                    if closed or a.once: break
                    time.sleep(a.interval)
        return 0
    except (Exception,KeyboardInterrupt) as exc:
        print(f'LAB_WINDOW_V2 failed: {exc}',file=sys.stderr); return 1

if __name__ == '__main__': sys.exit(main())
