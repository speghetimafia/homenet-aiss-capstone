"""Synthetic PCAP tests: no capture, network traffic, malware or frozen models."""
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path

import pytest
from scapy.layers.inet import IP, ICMP
from scapy.layers.l2 import Ether
from scapy.packet import Raw
from scapy.utils import wrpcap, PcapReader

from homenet_aiss.lab_live import cli
from homenet_aiss.lab_live.features import FEATURE_NAMES, SCHEMA, from_packet, windows
from homenet_aiss.lab_live.model import digest, load, pcap_events, read_manifest, score, train
from homenet_aiss.lab_live.shadow import latest, persist


def packet(t, length=8):
    p = Ether(src='02:00:00:00:00:01', dst='02:00:00:00:00:02') / IP(src='10.250.42.10', dst='10.250.42.20') / ICMP() / Raw(b'x'*length)
    p.time=t
    return p


def make_sessions(tmp_path):
    sessions=[]
    for split, count, base in [('train',20,1700000000),('validation',5,1700001000),('test',5,1700002000)]:
        path=tmp_path/(split+'.pcap'); packets=[]
        for i in range(count):
            t=base+i*5
            packets.extend([packet(t, 8+i%4),packet(t+1, 10+i%6)])
        wrpcap(str(path), packets)
        sessions.append({'session_id':split+'-session','split':split,'label':'TRUSTED_BENIGN','pcap':str(path),'sha256':digest(path)})
    manifest=tmp_path/'sessions.json'; manifest.write_text(json.dumps({'schema':SCHEMA,'sessions':sessions}))
    return manifest,sessions


def test_event_and_processing_time_are_distinct_and_feature_parity(tmp_path):
    path=tmp_path/'in.pcap'; wrpcap(str(path), [packet(1700000000),packet(1700000001),packet(1700000005),packet(1700000006)])
    with PcapReader(str(path)) as reader: packets=list(reader)
    now=datetime(2026,12,2,tzinfo=timezone.utc)
    events=[from_packet(p,'one',now) for p in packets]
    assert events[0]['event_time_utc'] != events[0]['processing_time_utc']
    assert windows(events,include_last=True) == windows(pcap_events(path,'one'),include_last=True)
    assert len(windows(events)) == 1 and len(windows(events,include_last=True)) == 2
    assert windows(events,include_last=True)[0]['feature_names'] == list(FEATURE_NAMES)
    assert windows(events,include_last=True)[0]['features'] == [2, 100, .4, 20., 50., 0., 1., 0., 2, 0, 0]
    assert windows([],include_last=True) == []
    with pytest.raises(ValueError,match='out-of-order'): windows(events[::-1],include_last=True)
    with pytest.raises(ValueError,match='mixed'): windows([events[0],{**events[1],'session_id':'other'}])
    for change in [{'length_bytes':-1},{'length_bytes':float('nan')},{'event_time_utc':'bad'},
                   {'processing_time_utc':'2026-01-01T00:00:00'},{'source':'8.8.8.8'}]:
        with pytest.raises((ValueError,TypeError)): windows([{**events[0],**change}])


def test_real_model_train_score_replay_recovery_and_integrity(tmp_path):
    manifest,sessions=make_sessions(tmp_path)
    meta=train(manifest,tmp_path/'model')
    assert (meta['train_windows'],meta['validation_windows'],meta['test_windows']) == (20,5,5)
    artifact=tmp_path/'model/lab-model.joblib'; model=load(artifact,meta['artifact_sha256'])
    with pytest.raises(ValueError,match='SHA-256'): load(artifact,'0'*64)
    rows=windows(pcap_events(Path(sessions[2]['pcap']),'test-session'),include_last=True)
    value, decision=score(model,rows[0]); assert 0 < value < 1 and decision in (0,1)
    with pytest.raises(ValueError,match='schema'): score(model,{**rows[0], 'schema':'wrong'})
    with pytest.raises(ValueError,match='invalid feature'): score(model,{**rows[0], 'features':[float('nan')]*len(FEATURE_NAMES)})
    db=tmp_path/'shadow.sqlite3'
    assert persist(db,model,meta['artifact_sha256'],rows,'PCAP_REPLAY',sessions[2]['sha256']) == 5
    assert persist(db,model,meta['artifact_sha256'],rows,'PCAP_REPLAY',sessions[2]['sha256']) == 0
    record=latest(db)[0]
    assert record['mode']=='LAB_LIVE_MODEL_EXPERIMENTAL' and record['enforcement']=='NOT_PERFORMED'
    assert record['model_sha256']==meta['artifact_sha256'] and record['score'] == score(model,rows[-1])[0]
    assert record['training_config_sha256'] == digest(manifest)
    changed={**rows[0], 'features':[v+1 for v in rows[0]['features']]}
    with pytest.raises(ValueError,match='changed'): persist(db,model,meta['artifact_sha256'],[changed],'PCAP_REPLAY',sessions[2]['sha256'])
    assert cli.main(['evaluate','--manifest',str(manifest),'--model',str(artifact),'--sha256',meta['artifact_sha256']]) == 0


def test_reject_leakage_untrusted_and_insufficient_training(tmp_path):
    manifest,sessions=make_sessions(tmp_path)
    spec=json.loads(manifest.read_text())
    spec['sessions'][1]['pcap']=spec['sessions'][0]['pcap']; spec['sessions'][1]['sha256']=spec['sessions'][0]['sha256']
    manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='duplicate capture'): read_manifest(manifest)
    spec['sessions'][1]=sessions[1]; spec['sessions'][0]['label']='MALICIOUS'
    manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='trusted benign'): read_manifest(manifest)
    spec['sessions']=sessions[:2]; manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='insufficient'): read_manifest(manifest)


def test_different_pcaps_with_overlapping_event_windows_are_rejected(tmp_path):
    manifest,sessions=make_sessions(tmp_path)
    duplicate_time=tmp_path/'different.pcap'
    wrpcap(str(duplicate_time),[packet(1700000000, 77),packet(1700000001, 78)])
    sessions[1]['pcap']=str(duplicate_time); sessions[1]['sha256']=digest(duplicate_time)
    manifest.write_text(json.dumps({'schema':SCHEMA,'sessions':sessions}))
    with pytest.raises(ValueError,match='overlapping windows'): read_manifest(manifest)


def test_model_rejects_changed_feature_implementation(tmp_path, monkeypatch):
    from homenet_aiss.lab_live import features
    manifest,_=make_sessions(tmp_path); meta=train(manifest,tmp_path/'model')
    replacement=tmp_path/'features.py'; replacement.write_text('different implementation')
    monkeypatch.setattr(features,'__file__',str(replacement))
    with pytest.raises(ValueError,match='incompatible'):
        load(tmp_path/'model/lab-model.joblib',meta['artifact_sha256'])


def test_features_replay_report_commands_and_manifest_binding(tmp_path, capsys):
    manifest,sessions=make_sessions(tmp_path)
    assert cli.main(['train','--manifest',str(manifest),'--output',str(tmp_path/'model')]) == 0
    meta=json.loads(capsys.readouterr().out); artifact=str(tmp_path/'model/lab-model.joblib')
    pcap=sessions[2]['pcap']; db=str(tmp_path/'shadow.sqlite3'); features=tmp_path/'features.jsonl'
    assert cli.main(['features','--pcap',pcap,'--session','test-session','--output',str(features)]) == 0
    assert len(features.read_text().splitlines()) == 5
    assert cli.main(['replay','--pcap',pcap,'--session','test-session','--model',artifact,'--sha256',meta['artifact_sha256'],'--db',db]) == 0
    assert cli.main(['report','--db',db,'--session','test-session']) == 0
    assert len(latest(Path(db))) == 5
    manifest.write_text(manifest.read_text()+'\n')
    assert cli.main(['evaluate','--manifest',str(manifest),'--model',artifact,'--sha256',meta['artifact_sha256']]) == 1


def test_capture_and_watch_mock_packet_source_only(tmp_path, monkeypatch):
    manifest,_=make_sessions(tmp_path); meta=train(manifest,tmp_path/'model')
    artifact=tmp_path/'model/lab-model.joblib'; events=tmp_path/'live.jsonl'; db=tmp_path/'shadow.sqlite3'
    def fake_sniff(**kw):
        assert kw['iface']=='ha-o0' and kw['store'] is False
        for t in [1700010000,1700010001,1700010005,1700010006]: kw['prn'](packet(t))
    monkeypatch.setattr(cli,'sniff',fake_sniff)
    cli.capture(events,'live-test',10)
    assert cli.main(['watch','--events',str(events),'--model',str(artifact),'--sha256',meta['artifact_sha256'],'--db',str(db),'--once']) == 0
    assert len(latest(db))==2 and latest(db)[0]['source']=='LIVE_CAPTURE_FILE'
    assert cli.main(['watch','--events',str(events),'--model',str(artifact),'--sha256',meta['artifact_sha256'],'--db',str(db),'--once']) == 0
    assert len(latest(db))==2
    with pytest.raises(FileExistsError): cli.capture(events,'live-test',10)


def test_dashboard_reads_shadow_results_without_inference(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from homenet_aiss.service.api import create_app
    from homenet_aiss.service.config import ApplicationConfig
    from homenet_aiss.service.decision_service import DecisionService
    from homenet_aiss.service.event_store import SQLiteEventStore
    manifest,sessions=make_sessions(tmp_path); meta=train(manifest,tmp_path/'model')
    model=load(tmp_path/'model/lab-model.joblib',meta['artifact_sha256'])
    rows=windows(pcap_events(Path(sessions[2]['pcap']),'test-session'),include_last=True)
    db=tmp_path/'shadow.sqlite3'; persist(db,model,meta['artifact_sha256'],rows,'PCAP_REPLAY',sessions[2]['sha256'])
    monkeypatch.setenv('HOME',str(tmp_path))
    monkeypatch.setenv('HOMENET_AISS_LAB_SHADOW_DB',str(db))
    config=ApplicationConfig(runtime_dir=tmp_path, db_path=tmp_path/'demo.sqlite3')
    client=TestClient(create_app(DecisionService(config=config,event_store=SQLiteEventStore(config.db_path))))
    data=client.get('/v1/lab/shadow').json()
    assert data['status']=='AVAILABLE' and data['items'][0]['mode']=='LAB_LIVE_MODEL_EXPERIMENTAL'
    assert data['items'][0]['source']=='PCAP_REPLAY' and data['items'][0]['policy']=='SHADOW_NO_ACTION'
    assert 'LAB_LIVE_MODEL_EXPERIMENTAL' in client.get('/').text


def test_capture_failure_has_no_successful_footer(tmp_path, monkeypatch):
    def fake_sniff(**kw):
        p=packet(1700010000); p[IP].src='8.8.8.8'; kw['prn'](p)
    monkeypatch.setattr(cli,'sniff',fake_sniff)
    output=tmp_path/'failed.jsonl'
    with pytest.raises(ValueError,match='could not be recorded'):
        cli.capture(output,'session',10)
    records,closed,_,_=cli.read_events(output)
    assert not closed and records[-1]['kind']=='CAPTURE_ERROR'
    with pytest.raises(ValueError): windows(records,include_last=True)
