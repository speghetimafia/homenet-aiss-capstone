"""Train, replay, capture or watch an experimental lab-only shadow detector."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from scapy.all import sniff
from .features import SCHEMA, from_packet, windows
from .model import train, load, digest, pcap_events, read_manifest, score
from .shadow import persist
from .paths import validate_output

MAX_INPUT = 16 * 1024 * 1024


def read_events(path: Path) -> tuple[list[dict], bool, str, int]:
    with path.open('rb') as source:
        raw = source.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT: raise ValueError('capture log exceeds limit')
    # Defer a partial line until the capture writer completes it.
    if raw and not raw.endswith(b'\n'): raw = raw[:raw.rfind(b'\n')+1]
    records = [json.loads(line) for line in raw.splitlines()]
    closed = bool(records and records[-1] == {'kind':'SESSION_END'})
    if closed: records.pop()
    if any(not isinstance(item,dict) or item.get('kind') == 'SESSION_END' for item in records):
        raise ValueError('malformed capture log')
    return records, closed, hashlib.sha256(raw).hexdigest(), len(raw)


def capture(path: Path, session: str, duration: int, owner_uid: int | None = None) -> None:
    if not session or duration < 1 or duration > 300: raise ValueError('session and bounded duration 1..300 required')
    if owner_uid is not None and (owner_uid <= 0 or (os.geteuid() != 0 and owner_uid != os.geteuid())):
        raise ValueError('invalid output owner')
    validate_output(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    if owner_uid is not None:
        try:
            os.fchown(fd, owner_uid, -1)
        except BaseException:
            os.close(fd)
            raise
    with os.fdopen(fd, 'w') as f:
        errors = []
        def receive(packet):
            try:
                event = from_packet(packet, session, datetime.now(timezone.utc))
                line = json.dumps(event,sort_keys=True)+'\n'
                if f.tell() + len(line.encode()) > MAX_INPUT - 64:
                    raise ValueError('capture log capacity exceeded')
                f.write(line); f.flush()
            except Exception as exc:
                errors.append(exc)
        sniff(iface='ha-o0', filter='ip and host 10.250.42.10 and host 10.250.42.20 and (icmp or tcp or udp)',
              prn=receive, stop_filter=lambda _packet: bool(errors), store=False, timeout=duration)
        if errors:
            f.write(json.dumps({'kind':'CAPTURE_ERROR'})+'\n'); f.flush(); os.fsync(f.fileno())
            raise ValueError('capture packet could not be recorded') from errors[0]
        f.write(json.dumps({'kind':'SESSION_END'})+'\n'); f.flush(); os.fsync(f.fileno())


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    tr = sub.add_parser('train'); tr.add_argument('--manifest',type=Path,required=True); tr.add_argument('--output',type=Path,required=True)
    fe = sub.add_parser('features'); fe.add_argument('--pcap',type=Path,required=True); fe.add_argument('--session',required=True); fe.add_argument('--output',type=Path,required=True)
    for cmd in ('replay','watch'):
        s=sub.add_parser(cmd); s.add_argument('--model',type=Path,required=True); s.add_argument('--sha256',required=True); s.add_argument('--db',type=Path,required=True)
        if cmd == 'replay': s.add_argument('--pcap',type=Path,required=True); s.add_argument('--session',required=True)
        else: s.add_argument('--events',type=Path,required=True); s.add_argument('--interval',type=float,default=2); s.add_argument('--once',action='store_true')
    ca=sub.add_parser('capture'); ca.add_argument('--output',type=Path,required=True); ca.add_argument('--session',required=True); ca.add_argument('--duration',type=int,default=60); ca.add_argument('--owner-uid',type=int)
    ev=sub.add_parser('evaluate'); ev.add_argument('--manifest',type=Path,required=True); ev.add_argument('--model',type=Path,required=True); ev.add_argument('--sha256',required=True)
    rep=sub.add_parser('report'); rep.add_argument('--db',type=Path,required=True); rep.add_argument('--session',required=True)
    a=p.parse_args(argv)
    try:
        if a.cmd=='train': print(json.dumps(train(a.manifest,a.output),sort_keys=True))
        elif a.cmd=='features':
            rows=windows(pcap_events(a.pcap,a.session),include_last=True)
            if not rows: raise ValueError('no eligible windows')
            validate_output(a.output)
            with a.output.open('x') as f:
                for row in rows: f.write(json.dumps(row,sort_keys=True)+'\n')
            print(f'{len(rows)} windows; {SCHEMA}; no inference')
        elif a.cmd=='capture': capture(a.output,a.session,a.duration,a.owner_uid)
        elif a.cmd=='report':
            from .shadow import report
            print(json.dumps(report(a.db,a.session),sort_keys=True))
        elif a.cmd=='evaluate':
            model=load(a.model,a.sha256)
            if model.get('training_manifest_sha256') != digest(a.manifest):
                raise ValueError('evaluation manifest differs from predeclared training manifest')
            _, splits=read_manifest(a.manifest)
            decisions=[score(model,row)[1] for row in splits['test']]
            print(json.dumps({'mode':'BENIGN_HELDOUT_TEST','windows':len(decisions),'flagged':sum(decisions),'false_positive_rate':sum(decisions)/len(decisions),'model_sha256':a.sha256}))
        else:
            validate_output(a.db)
            model=load(a.model,a.sha256)
            if a.cmd=='replay':
                rows=windows(pcap_events(a.pcap,a.session),include_last=True)
                if not rows: raise ValueError('no eligible windows')
                print(f"recorded {persist(a.db,model,a.sha256,rows,'PCAP_REPLAY',digest(a.pcap),a.pcap.stat().st_size)} shadow windows")
            else:
                if not 0.2 <= a.interval <= 60: raise ValueError('poll interval must be 0.2..60 seconds')
                while True:
                    events,closed,source_hash,source_bytes=read_events(a.events)
                    rows=windows(events,include_last=closed)
                    print(f"recorded {persist(a.db,model,a.sha256,rows,'LIVE_CAPTURE_FILE',source_hash,source_bytes)} shadow windows",flush=True)
                    if closed or a.once: break
                    time.sleep(a.interval)
        return 0
    except (Exception, KeyboardInterrupt) as exc:
        print(f'LAB_LIVE_MODEL_EXPERIMENTAL failed: {exc}',file=sys.stderr)
        return 1

if __name__ == '__main__': sys.exit(main())
