"""S8-1 guarded namespace preflight and durable *rehearsal* coordinator.

Real apply is deliberately unavailable: neither kernel set expiry nor an
independent privileged rollback service has been verified in the target lab.
No function in this module executes nft, enters a namespace, or changes rules.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager
from dataclasses import asdict

from .network_actions import ActionError, ActionRequest, _validate
from .nft_lab import _locked

MAX_BYTES = 1024 * 1024
NS_GET_NSTYPE = 0xB703
CLONE_NEWNET = 0x40000000
TOKEN = re.compile(r'[0-9a-f]{32}\Z')
REAL_APPLY_STATUS = 'NO_GO_UNVERIFIED_KERNEL_EXPIRY_AND_WATCHDOG'


def _namespace_inode(path: str, label: str) -> int:
    """Read one namespace identity and convert permission failures to a gate."""
    try:
        inode = os.stat(path).st_ino
    except OSError as exc:
        raise ActionError(f'{label}_NAMESPACE_IDENTITY_UNAVAILABLE') from exc
    if type(inode) is not int or inode <= 0:
        raise ActionError(f'{label}_NAMESPACE_IDENTITY_MALFORMED')
    return inode


@contextmanager
def pinned_receiver(expected_inode: int):
    """Open and retain the fixed netns FD, reject process/PID1 namespace aliases.

    This read-only check does not establish that PID 1 is the initial host,
    topology is isolated, interface belongs to this namespace, or R3 approval.
    """
    if type(expected_inode) is not int or expected_inode <= 0:
        raise ActionError('a positive reviewed namespace inode is required')
    fd = os.open('/run/netns/hn-aiss-receiver', os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:
        actual = os.fstat(fd).st_ino
        own = _namespace_inode('/proc/self/ns/net', 'PROCESS')
        # PID 1 is only an independently observed identity sample.  It is not
        # assumed to be the host namespace; unreadable/malformed identity is a
        # hard safety failure rather than a reason to continue.
        pid1 = _namespace_inode('/proc/1/ns/net', 'PID1')
        if fcntl.ioctl(fd, NS_GET_NSTYPE) != CLONE_NEWNET:
            raise ActionError('namespace FD is not a network namespace')
        if actual != expected_inode or actual in {own, pid1}:
            raise ActionError('namespace inode changed or aliases process/PID1 namespace')
        yield fd
        # Detect replacement of the named bind mount while retaining the pinned FD.
        if os.stat('/run/netns/hn-aiss-receiver', follow_symlinks=False).st_ino != actual:
            raise ActionError('receiver namespace was recreated')
    finally:
        os.close(fd)


def read_only_preflight(expected_inode: int) -> dict:
    try:
        with pinned_receiver(expected_inode) as fd:
            inode = os.fstat(fd).st_ino
        return {'status':'PARTIAL', 'namespace':'hn-aiss-receiver', 'inode':inode,
                'interface':'NOT_VERIFIED', 'host_initial_namespace':'NOT_VERIFIED',
                'kernel_expiry':'NOT_VERIFIED', 'independent_watchdog':'NOT_VERIFIED',
                'real_apply':REAL_APPLY_STATUS}
    except (OSError, ActionError) as exc:
        return {'status':'FAILED', 'reason':str(exc), 'real_apply':REAL_APPLY_STATUS}


def nft_transaction_preview(request: ActionRequest, owner: str, seconds_remaining: int) -> dict:
    """Generate a non-executable preview of a proposed timed-set transaction.

    It is not parsed by nft in this task and is not an approved command.
    Kernel support, exact syntax and rule ownership need independent R3 review.
    """
    _validate(request)
    if not isinstance(owner,str) or not TOKEN.fullmatch(owner): raise ActionError('invalid owner token')
    if type(seconds_remaining) is not int or not 1 <= seconds_remaining <= request.ttl_seconds:
        raise ActionError('invalid remaining TTL')
    table = 'hn_aiss_' + owner[:24]
    batch = (f'add table ip {table}\n'
             f'add chain ip {table} input {{ type filter hook input priority 0; policy accept; }}\n'
             f'add set ip {table} timed_src {{ type ipv4_addr; flags timeout; }}\n'
             f'add element ip {table} timed_src {{ 10.250.42.10 timeout {seconds_remaining}s }}\n'
             f'add rule ip {table} input iifname "ha-r0" ip saddr @timed_src ip daddr 10.250.42.20 icmp type echo-request counter drop comment "hn-aiss-{owner}"\n')
    return {'scope':asdict(request), 'table':table, 'owner':owner, 'remaining_seconds':seconds_remaining,
            'candidate_argv':['nft','-f','-'], 'candidate_stdin':batch,
            'status':'PREVIEW_ONLY_UNVERIFIED_NOT_EXECUTABLE'}


def real_apply(*args, **kwargs):
    """Hard gate: no approval token can turn an unverified backend on."""
    raise ActionError(REAL_APPLY_STATUS)


class FakeTimedSet:
    """Test-only mock of owner-scoped, timed entries; no commands or network."""
    def __init__(self, inode: int):
        self.inode = inode
        self.objects: dict[str, dict] = {}
        self.fail = None
        self.calls: list[tuple] = []

    def apply(self, action_id: str, owner: str, inode: int, expires: float) -> None:
        self.calls.append(('apply',action_id,owner,inode,expires))
        if inode != self.inode: raise ActionError('namespace recreated')
        if action_id in self.objects: raise ActionError('existing object, refusing adoption')
        if self.fail == 'before': raise ActionError('fake command failure')
        self.objects[action_id]={'owner':owner,'inode':inode,'expires':expires}
        if self.fail == 'partial': raise ActionError('fake partial apply')

    def remove(self, action_id: str, owner: str, inode: int) -> None:
        self.calls.append(('remove',action_id,owner,inode))
        if inode != self.inode: raise ActionError('namespace recreated')
        obj=self.objects.get(action_id)
        if obj is None: return
        if obj['owner'] != owner: raise ActionError('foreign object, refusing removal')
        if self.fail == 'remove': raise ActionError('fake removal failure')
        del self.objects[action_id]

    def effective(self, action_id: str, now: float) -> bool:
        """Model a timeout set; does not establish real kernel expiry."""
        obj=self.objects.get(action_id)
        return obj is not None and now < obj['expires']


def _read(fd: int) -> list[dict]:
    os.lseek(fd,0,os.SEEK_SET)
    data=os.read(fd,MAX_BYTES+1)
    if len(data)>MAX_BYTES or (data and not data.endswith(b'\n')):
        raise ActionError('rehearsal journal oversized or incomplete')
    rows=[]; previous='0'*64; states={}; identities={}
    try:
        for line in data.splitlines():
            row=json.loads(line)
            if not isinstance(row,dict) or set(row)!={'seq','previous','event','hash'} or row['seq']!=len(rows)+1 or row['previous']!=previous:
                raise ValueError('invalid journal structure')
            material=json.dumps({'seq':row['seq'],'previous':row['previous'],'event':row['event']},sort_keys=True,separators=(',',':')).encode()
            expected=hashlib.sha256(material).hexdigest()
            if row['hash']!=expected or not isinstance(row['event'],dict) or row['event'].get('schema')!='S8_REHEARSAL_V1':
                raise ValueError('invalid journal hash or schema')
            event=row['event']
            if set(event)!={'schema','action_id','owner','inode','host_inode','scope','expires_epoch','state','effect'}:
                raise ValueError('invalid event fields')
            request=ActionRequest(**event['scope']); _validate(request)
            if (event['action_id']!=request.action_id or not isinstance(event['owner'],str)
                    or not TOKEN.fullmatch(event['owner']) or type(event['inode']) is not int
                    or type(event['host_inode']) is not int or event['inode']<=0 or event['host_inode']<=0
                    or event['inode']==event['host_inode'] or event['effect']!='NO_NETWORK_EFFECT'
                    or not isinstance(event['expires_epoch'],(int,float)) or isinstance(event['expires_epoch'],bool)
                    or not 0 < event['expires_epoch'] < 10**11):
                raise ValueError('invalid event identity')
            action=event['action_id']; state=event['state']
            identity={k:v for k,v in event.items() if k!='state'}
            if action not in states:
                if state!='INTENT_FAKE': raise ValueError('missing intent')
                identities[action]=identity
            elif identity!=identities[action] or state not in TRANSITIONS.get(states[action],set()):
                raise ValueError('invalid event transition')
            states[action]=state
            previous=row['hash']; rows.append(row)
    except (ValueError,TypeError,KeyError,UnicodeError,ActionError) as exc:
        raise ActionError('rehearsal journal is corrupt') from exc
    return rows


def _append(fd: int, rows: list[dict], event: dict) -> None:
    previous=rows[-1]['hash'] if rows else '0'*64
    unsigned={'seq':len(rows)+1,'previous':previous,'event':event}
    raw=json.dumps(unsigned,sort_keys=True,separators=(',',':')).encode()
    line=(json.dumps({**unsigned,'hash':hashlib.sha256(raw).hexdigest()},sort_keys=True)+'\n').encode()
    if os.lseek(fd,0,os.SEEK_END)+len(line)>MAX_BYTES: raise ActionError('rehearsal journal full')
    view=memoryview(line)
    while view:
        n=os.write(fd,view)
        if n<=0: raise OSError('short write')
        view=view[n:]
    os.fsync(fd)


def _events(rows: list[dict], action_id: str) -> list[dict]:
    return [r['event'] for r in rows if r['event'].get('action_id')==action_id]


def reserve(path: Path, request: ActionRequest, owner: str, inode: int, host_inode: int, now: float) -> dict:
    """Persist fake-only intent and absolute deadline under a process lock."""
    _validate(request)
    if not isinstance(owner,str) or not TOKEN.fullmatch(owner): raise ActionError('invalid owner token')
    if type(inode) is not int or type(host_inode) is not int or inode<=0 or host_inode<=0 or inode==host_inode:
        raise ActionError('unsafe namespace identity')
    if not isinstance(now,(int,float)) or isinstance(now,bool) or not (0 < now < 10**11): raise ActionError('invalid clock')
    fd=_locked(path)
    try:
        rows=_read(fd); prior=_events(rows,request.action_id)
        if prior:
            initial=prior[0]
            if initial.get('owner')!=owner or initial.get('scope')!=asdict(request) or initial.get('inode')!=inode:
                raise ActionError('conflicting action ownership or scope')
            return prior[-1]
        active={}
        for row in rows:
            e=row['event']; active[e['action_id']]=e['state']
        if any(v not in {'ROLLED_BACK_FAKE','EXPIRED_FAKE','FAILED_FAKE'} for v in active.values()):
            raise ActionError('another rehearsal action is active')
        event={'schema':'S8_REHEARSAL_V1','action_id':request.action_id,'owner':owner,'inode':inode,
               'host_inode':host_inode,'scope':asdict(request),'expires_epoch':float(now)+request.ttl_seconds,
               'state':'INTENT_FAKE','effect':'NO_NETWORK_EFFECT'}
        _append(fd,rows,event)
        directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try: os.fsync(directory)
        finally: os.close(directory)
        return event
    finally: os.close(fd)


TRANSITIONS={'INTENT_FAKE':{'WATCHDOG_READY_FAKE','FAILED_FAKE'},
             'WATCHDOG_READY_FAKE':{'APPLIED_FAKE','FAILED_FAKE','ROLLED_BACK_FAKE'},
             'APPLIED_FAKE':{'EXPIRED_FAKE','ROLLED_BACK_FAKE','FAILED_FAKE'},
             'EXPIRED_FAKE':{'ROLLED_BACK_FAKE'}}


def transition(path: Path, action_id: str, owner: str, inode: int, state: str, *, now: float | None = None) -> dict:
    fd=_locked(path)
    try:
        rows=_read(fd); prior=_events(rows,action_id)
        if not prior: raise ActionError('unknown action')
        last=prior[-1]
        if last.get('owner')!=owner: raise ActionError('foreign action owner')
        if last.get('inode')!=inode: raise ActionError('namespace identity changed')
        if last['state']==state: return last
        if state not in TRANSITIONS.get(last['state'],set()): raise ActionError('invalid rehearsal transition')
        if state=='EXPIRED_FAKE' and (now is None or now<last['expires_epoch']): raise ActionError('deadline has not expired')
        if state=='APPLIED_FAKE' and (now is None or now>=last['expires_epoch']): raise ActionError('deadline expired before apply')
        event={**last,'state':state}
        _append(fd,rows,event); return event
    finally: os.close(fd)


def inspect_rehearsal(path: Path, action_id: str) -> list[dict]:
    fd=_locked(path)
    try: return _events(_read(fd),action_id)
    finally: os.close(fd)


def rehearse_apply(path: Path, action_id: str, owner: str, inode: int,
                   backend: FakeTimedSet, worker: subprocess.Popen, now: float) -> dict:
    """Apply only to the exact in-memory fake after the fake worker handshake."""
    if type(backend) is not FakeTimedSet: raise ActionError('only fake timed backend is permitted')
    fd=_locked(path)
    try:
        rows=_read(fd); history=_events(rows,action_id)
        if not history: raise ActionError('unknown action')
        current=history[-1]
        if current['owner']!=owner or current['inode']!=inode or backend.inode!=inode:
            raise ActionError('owner or namespace mismatch')
        expected={'owner':owner,'inode':inode,'expires':current['expires_epoch']}
        if now>=current['expires_epoch']: raise ActionError('deadline expired before apply')
        if current['state']=='APPLIED_FAKE':
            if backend.objects.get(action_id)!=expected: raise ActionError('fake object identity mismatch')
            return current
        if current['state'] != 'WATCHDOG_READY_FAKE' or worker.poll() is not None:
            raise ActionError('independent fake watchdog is not ready')
        try:
            backend.apply(action_id,owner,inode,current['expires_epoch'])
            if backend.objects.get(action_id) != expected:
                raise ActionError('fake object verification failed')
            event={**current,'state':'APPLIED_FAKE'}
            _append(fd,rows,event)
            return event
        except Exception as exc:
            try:
                backend.remove(action_id,owner,inode)
            except Exception as cleanup:
                raise ActionError(f'{exc}; fake cleanup failed: {cleanup}') from exc
            _append(fd,rows,{**current,'state':'FAILED_FAKE'})
            raise
    finally:
        os.close(fd)


def rehearse_rollback(path: Path, action_id: str, owner: str, inode: int,
                      backend: FakeTimedSet) -> dict:
    if type(backend) is not FakeTimedSet: raise ActionError('only fake timed backend is permitted')
    fd=_locked(path)
    try:
        rows=_read(fd); history=_events(rows,action_id)
        if not history or history[-1]['owner']!=owner or history[-1]['inode']!=inode:
            raise ActionError('unknown action, owner or namespace mismatch')
        current=history[-1]
        if current['state']=='ROLLED_BACK_FAKE': return current
        if 'ROLLED_BACK_FAKE' not in TRANSITIONS.get(current['state'],set()):
            raise ActionError('invalid rehearsal transition')
        backend.remove(action_id,owner,inode)
        event={**current,'state':'ROLLED_BACK_FAKE'}
        _append(fd,rows,event)
        return event
    finally:
        os.close(fd)


def fake_watchdog(path: Path, action_id: str, owner: str, inode: int, *, poll_seconds: float=.05) -> None:
    """Independent test worker, which changes the rehearsal journal only."""
    transition(path,action_id,owner,inode,'WATCHDOG_READY_FAKE')
    while True:
        history=inspect_rehearsal(path,action_id)
        if not history: raise ActionError('missing rehearsal intent')
        last=history[-1]; state=last['state']
        if state in {'ROLLED_BACK_FAKE','EXPIRED_FAKE','FAILED_FAKE'}: return
        now=time.time()
        if now>=last['expires_epoch']:
            if state=='APPLIED_FAKE': transition(path,action_id,owner,inode,'EXPIRED_FAKE',now=now)
            else: transition(path,action_id,owner,inode,'FAILED_FAKE')
            return
        time.sleep(min(poll_seconds,last['expires_epoch']-now))


def start_fake_watchdog(path: Path, action_id: str, owner: str, inode: int) -> subprocess.Popen:
    """Spawn a detached fake worker; this is not a privileged rollback service."""
    return subprocess.Popen([sys.executable,'-m','homenet_aiss.executor.s8_1','_fake-watchdog',
                             '--journal',str(path),'--action-id',action_id,'--owner',owner,'--inode',str(inode)],
                            stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                            start_new_session=True,close_fds=True)


def main(argv=None) -> int:
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('preflight');a.add_argument('--inode',type=int,required=True)
    a=sub.add_parser('preview');a.add_argument('--action-id',required=True);a.add_argument('--owner',required=True);a.add_argument('--ttl',type=int,default=30)
    a=sub.add_parser('_fake-watchdog');a.add_argument('--journal',type=Path,required=True);a.add_argument('--action-id',required=True);a.add_argument('--owner',required=True);a.add_argument('--inode',type=int,required=True)
    sub.add_parser('apply');sub.add_parser('rollback');sub.add_parser('recover')
    args=p.parse_args(argv)
    try:
        if args.command=='preflight':
            result=read_only_preflight(args.inode); print(json.dumps(result,sort_keys=True)); return 0 if result['status']=='PARTIAL' else 1
        if args.command=='preview':
            print(json.dumps(nft_transaction_preview(ActionRequest(args.action_id,ttl_seconds=args.ttl),args.owner,args.ttl),sort_keys=True));return 0
        if args.command=='_fake-watchdog': fake_watchdog(args.journal,args.action_id,args.owner,args.inode);return 0
        real_apply()
    except (ActionError,OSError,ValueError) as exc:
        print(f'S8-1 unavailable: {exc}',file=sys.stderr); return 1
    return 1

if __name__=='__main__': sys.exit(main())
