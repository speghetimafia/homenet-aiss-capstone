"""S8-1 read-only preflight and fake-only rehearsals; no privileged operations."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import json
import multiprocessing
import os
import select
import subprocess
import sys
import time
import pytest

from homenet_aiss.executor.network_actions import ActionError, ActionRequest
from homenet_aiss.executor import s8_1

OWNER='a'*32


class Alive:
    def poll(self): return None

class Dead:
    def poll(self): return 1


def process_reserve(path, owner):
    try:
        return s8_1.reserve(Path(path),ActionRequest('same'),owner,42,1,100)['owner']
    except ActionError:
        return 'rejected'


def ready(path, request=ActionRequest('case',ttl_seconds=30), now=100):
    s8_1.reserve(path,request,OWNER,42,1,now)
    s8_1.transition(path,request.action_id,OWNER,42,'WATCHDOG_READY_FAKE')
    return s8_1.FakeTimedSet(42)


def test_real_apply_is_unconditionally_disabled(monkeypatch):
    monkeypatch.setattr(subprocess,'run',lambda *a,**kw: pytest.fail('command executed'))
    with pytest.raises(ActionError,match='NO_GO'): s8_1.real_apply('approved',True)
    assert s8_1.main(['apply'])==1 and s8_1.main(['rollback'])==1 and s8_1.main(['recover'])==1


def test_preview_exact_scope_and_timeout_never_executes(monkeypatch):
    monkeypatch.setattr(subprocess,'run',lambda *a,**kw: pytest.fail('command executed'))
    result=s8_1.nft_transaction_preview(ActionRequest('case'),OWNER,12)
    assert result['candidate_argv']==['nft','-f','-']
    text=result['candidate_stdin']
    assert 'hook input' in text and 'policy accept' in text and 'flags timeout' in text and 'timeout 12s' in text
    assert 'iifname "ha-r0"' in text and '10.250.42.10' in text and '10.250.42.20' in text and 'icmp type echo-request' in text
    assert 'forward' not in text and 'nat ' not in text and result['status'].startswith('PREVIEW_ONLY')


@pytest.mark.parametrize('changes',[{'namespace':'host'},{'interface':'wlan0'},{'source':'1.2.3.4'},
    {'destination':'10.250.42.21'},{'source':'::1'},{'protocol':'tcp'}, {'ttl_seconds':0},
    {'ttl_seconds':301}, {'action_id':'../../x'}])
def test_preview_rejects_other_scope(changes):
    from dataclasses import replace
    with pytest.raises((ActionError,ValueError)):
        s8_1.nft_transaction_preview(replace(ActionRequest('case'),**changes),OWNER,1)


def test_namespace_fd_pinned_and_recreation_rejected(tmp_path,monkeypatch):
    target=tmp_path/'namespace'; target.write_text('fake namespace')
    inode=target.stat().st_ino; original_open=os.open; original_stat=os.stat
    def fake_open(path,*a,**kw):
        return original_open(target,*a,**kw) if str(path)=='/run/netns/hn-aiss-receiver' else original_open(path,*a,**kw)
    def fake_stat(path,*a,**kw):
        if str(path) in ('/proc/self/ns/net','/proc/1/ns/net'): return SimpleNamespace(st_ino=1)
        if str(path)=='/run/netns/hn-aiss-receiver': return SimpleNamespace(st_ino=inode+1)
        return original_stat(path,*a,**kw)
    monkeypatch.setattr(os,'open',fake_open);monkeypatch.setattr(os,'stat',fake_stat)
    monkeypatch.setattr(s8_1.fcntl,'ioctl',lambda fd,op:s8_1.CLONE_NEWNET)
    with pytest.raises(ActionError,match='recreated'):
        with s8_1.pinned_receiver(inode): pass
    with pytest.raises(ActionError,match='aliases'):
        with s8_1.pinned_receiver(inode+1): pass
    monkeypatch.setattr(s8_1.fcntl,'ioctl',lambda fd,op:123)
    with pytest.raises(ActionError,match='not a network namespace'):
        with s8_1.pinned_receiver(inode): pass


def test_pid1_identity_permission_failure_is_fail_closed_without_mutation(tmp_path, monkeypatch):
    target = tmp_path / 'namespace'
    target.write_text('fake namespace')
    inode = target.stat().st_ino
    original_open, original_stat = os.open, os.stat

    def fake_open(path, *args, **kwargs):
        return original_open(target, *args, **kwargs) if str(path) == '/run/netns/hn-aiss-receiver' else original_open(path, *args, **kwargs)

    def fake_stat(path, *args, **kwargs):
        if str(path) == '/proc/self/ns/net':
            return SimpleNamespace(st_ino=1)
        if str(path) == '/proc/1/ns/net':
            raise PermissionError(13, 'permission denied')
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(os, 'open', fake_open)
    monkeypatch.setattr(os, 'stat', fake_stat)
    monkeypatch.setattr(s8_1.fcntl, 'ioctl', lambda fd, op: s8_1.CLONE_NEWNET)
    with pytest.raises(ActionError, match='PID1_NAMESPACE_IDENTITY_UNAVAILABLE'):
        with s8_1.pinned_receiver(inode):
            pytest.fail('unreadable PID1 identity must prevent entering the namespace')
    assert target.read_text() == 'fake namespace'


def test_journal_duplicate_conflict_and_integrity(tmp_path):
    path=tmp_path/'journal'; req=ActionRequest('case')
    first=s8_1.reserve(path,req,OWNER,42,1,100)
    assert s8_1.reserve(path,req,OWNER,42,1,101)==first
    with pytest.raises(ActionError,match='ownership'): s8_1.reserve(path,req,'b'*32,42,1,100)
    with pytest.raises(ActionError,match='active'): s8_1.reserve(path,ActionRequest('other'),'c'*32,42,1,100)
    with pytest.raises(ActionError,match='foreign'): s8_1.transition(path,'case','b'*32,42,'WATCHDOG_READY_FAKE')
    with pytest.raises(ActionError,match='identity'): s8_1.transition(path,'case',OWNER,43,'WATCHDOG_READY_FAKE')
    path.write_bytes(path.read_bytes()[:-1])
    with pytest.raises(ActionError,match='incomplete'): s8_1.inspect_rehearsal(path,'case')


def test_cross_thread_lock_conflicting_owners(tmp_path):
    path=tmp_path/'journal'
    def attempt(owner):
        try: return s8_1.reserve(path,ActionRequest('same'),owner,42,1,100)['owner']
        except ActionError: return 'rejected'
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(attempt,[format(i,'032x') for i in range(1,9)]))
    assert len([x for x in results if x!='rejected'])==1
    assert len(s8_1.inspect_rehearsal(path,'same'))==1


def test_cross_process_lock_conflicting_owners(tmp_path):
    from concurrent.futures import ProcessPoolExecutor
    path=tmp_path/'journal'
    with ProcessPoolExecutor(max_workers=4, mp_context=multiprocessing.get_context('fork')) as pool:
        results=list(pool.map(process_reserve,[str(path)]*4,[format(i,'032x') for i in range(1,5)]))
    assert len([x for x in results if x!='rejected'])==1
    assert len(s8_1.inspect_rehearsal(path,'same'))==1


def test_concurrent_duplicate_fake_apply_is_idempotent(tmp_path):
    path=tmp_path/'journal'; fake=ready(path)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101),range(2)))
    assert results[0]==results[1]
    assert len([call for call in fake.calls if call[0]=='apply'])==1


def test_hash_mismatch_rejected_after_restart(tmp_path):
    path=tmp_path/'journal';s8_1.reserve(path,ActionRequest('case'),OWNER,42,1,100)
    row=json.loads(path.read_text());row['event']['inode']=999
    path.write_text(json.dumps(row)+'\n')
    with pytest.raises(ActionError,match='corrupt'): s8_1.inspect_rehearsal(path,'case')


def test_fake_timeout_failure_and_foreign_protection(tmp_path):
    path=tmp_path/'journal'; fake=ready(path)
    with pytest.raises(ActionError,match='watchdog'): s8_1.rehearse_apply(path,'case',OWNER,42,fake,Dead(),101)
    event=s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101)
    assert event['state']=='APPLIED_FAKE' and fake.effective('case',129) and not fake.effective('case',130)
    fake.objects['case']['owner']='f'*32
    with pytest.raises(ActionError,match='foreign'): s8_1.rehearse_rollback(path,'case',OWNER,42,fake)
    assert fake.objects['case']['owner']=='f'*32
    fake.objects['case']['owner']=OWNER; fake.inode=99
    with pytest.raises(ActionError,match='recreated'): s8_1.rehearse_rollback(path,'case',OWNER,42,fake)
    fake.inode=42
    assert s8_1.rehearse_rollback(path,'case',OWNER,42,fake)['state']=='ROLLED_BACK_FAKE'


def test_fake_rollback_failure_can_be_recovered(tmp_path):
    path=tmp_path/'journal';fake=ready(path)
    s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101)
    fake.fail='remove'
    with pytest.raises(ActionError,match='removal failure'):
        s8_1.rehearse_rollback(path,'case',OWNER,42,fake)
    assert s8_1.inspect_rehearsal(path,'case')[-1]['state']=='APPLIED_FAKE'
    assert 'case' in fake.objects
    fake.fail=None
    assert s8_1.rehearse_rollback(path,'case',OWNER,42,fake)['state']=='ROLLED_BACK_FAKE'
    assert s8_1.rehearse_rollback(path,'case',OWNER,42,fake)['state']=='ROLLED_BACK_FAKE'


def test_fake_existing_foreign_object_survives_failed_apply(tmp_path):
    path=tmp_path/'journal';fake=ready(path)
    fake.objects['case']={'owner':'f'*32,'inode':42,'expires':130}
    with pytest.raises(ActionError,match='foreign'):
        s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101)
    assert fake.objects['case']['owner']=='f'*32
    assert s8_1.inspect_rehearsal(path,'case')[-1]['state']=='WATCHDOG_READY_FAKE'


@pytest.mark.parametrize('failure',['before','partial'])
def test_partial_fake_failure_rolls_back_and_records_failure(tmp_path,failure):
    path=tmp_path/'journal'; fake=ready(path);fake.fail=failure
    with pytest.raises(ActionError,match='fake'): s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101)
    assert fake.objects=={} and s8_1.inspect_rehearsal(path,'case')[-1]['state']=='FAILED_FAKE'


def test_expiry_prevents_late_apply_and_early_expiry(tmp_path):
    path=tmp_path/'journal'; fake=ready(path)
    with pytest.raises(ActionError,match='expired'): s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),130)
    s8_1.rehearse_apply(path,'case',OWNER,42,fake,Alive(),101)
    with pytest.raises(ActionError,match='not expired'): s8_1.transition(path,'case',OWNER,42,'EXPIRED_FAKE',now=129)
    assert s8_1.transition(path,'case',OWNER,42,'EXPIRED_FAKE',now=130)['state']=='EXPIRED_FAKE'
    assert s8_1.rehearse_rollback(path,'case',OWNER,42,fake)['state']=='ROLLED_BACK_FAKE'


def test_detached_fake_worker_survives_controller_exit(tmp_path):
    path=tmp_path/'journal'
    script='''import sys,time\nfrom pathlib import Path\nfrom homenet_aiss.executor.s8_1 import *\np=Path(sys.argv[1]); owner="a"*32\nreserve(p,ActionRequest("crash",ttl_seconds=3),owner,42,1,time.time())\nw=start_fake_watchdog(p,"crash",owner,42)\nfor _ in range(100):\n if inspect_rehearsal(p,"crash")[-1]["state"]=="WATCHDOG_READY_FAKE": break\n time.sleep(.02)\nelse: sys.exit(2)\ntransition(p,"crash",owner,42,"APPLIED_FAKE",now=time.time())\nprint("READY",flush=True)\ntime.sleep(60)\n'''
    controller=subprocess.Popen([sys.executable,'-c',script,str(path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        ready_stream,_,_=select.select([controller.stdout],[],[],5)
        assert ready_stream and controller.stdout.readline().strip()=='READY'
        controller.kill()
        controller.wait(timeout=5)
    finally:
        if controller.poll() is None:
            controller.kill();controller.wait(timeout=5)
    deadline=time.monotonic()+8
    while time.monotonic()<deadline:
        history=s8_1.inspect_rehearsal(path,'crash')
        if history[-1]['state']=='EXPIRED_FAKE': break
        time.sleep(.05)
    assert [e['state'] for e in history]==['INTENT_FAKE','WATCHDOG_READY_FAKE','APPLIED_FAKE','EXPIRED_FAKE']
    assert all(e['effect']=='NO_NETWORK_EFFECT' for e in history)
