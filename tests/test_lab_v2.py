"""Rootless V2 tests; all packets and training files are synthetic."""
from datetime import datetime,timezone,timedelta
import json
from pathlib import Path
import sqlite3
import pytest
from fastapi.testclient import TestClient
from scapy.layers.inet import IP,ICMP
from scapy.layers.l2 import Ether
from scapy.packet import Raw
from scapy.utils import wrpcap
from homenet_aiss.lab_live.features import from_packet
from homenet_aiss.lab_live.model import digest,pcap_events
from homenet_aiss.lab_live.v2_features import CONTRACT_SHA256,SCHEMA,event_microseconds,extract
from homenet_aiss.lab_live.v2_model import load,read_manifest,score,train
from homenet_aiss.lab_live.v2_shadow import latest,persist
from homenet_aiss.lab_live import v2_cli


def packet(t,size=8,reverse=False):
    src,dst=('10.250.42.20','10.250.42.10') if reverse else ('10.250.42.10','10.250.42.20')
    p=Ether(src='02:00:00:00:00:01',dst='02:00:00:00:00:02')/IP(src=src,dst=dst)/ICMP()/Raw(b'x'*size);p.time=t;return p


def make_manifest(tmp_path):
    items=[]
    for split,n,base in [('train',22,1700000000),('validation',12,1700001000),('test',12,1700002000)]:
        packets=[]
        for i in range(n):
            for k in range(1+i%4): packets.append(packet(base+i*5+k*.2,8+i%3,reverse=bool(k%2)))
        path=tmp_path/(split+'.pcap');wrpcap(str(path),packets)
        items.append({'session_id':split,'split':split,'label':'TRUSTED_BENIGN','pcap':str(path),'sha256':digest(path)})
    manifest=tmp_path/'manifest.json';manifest.write_text(json.dumps({'schema':SCHEMA,'sessions':items}));return manifest,items


def test_boundaries_sparse_empty_and_order():
    now=datetime(2026,1,1,tzinfo=timezone.utc)
    events=[from_packet(packet(t),'s',now) for t in (1700000000,1700000005,1700000010,1700000020)]
    valid,excluded=extract(events)
    assert [r['window_start_epoch'] for r in valid]==[1700000005,1700000010]
    assert all(r['packet_count']==1 for r in valid)
    assert valid[0]['features']==[1,1.0,50.0,1.0]
    assert {reason for x in excluded for reason in x['reasons']}=={'FIRST_OBSERVED_WINDOW_UNPROVEN','LAST_OBSERVED_WINDOW_UNPROVEN','EMPTY_WINDOWS_NO_INFERENCE'}
    assert len(extract(events[:1])[0])==0
    with pytest.raises(ValueError,match='out-of-order'): extract(events[::-1])
    with pytest.raises(ValueError,match='mixed'): extract([events[0],{**events[1],'session_id':'other'}])


def test_pcap_live_precision_and_boundary_sensitivity(tmp_path):
    assert event_microseconds('2023-11-14T22:13:24.999999+00:00') // 5_000_000 != event_microseconds('2023-11-14T22:13:25+00:00') // 5_000_000
    p=tmp_path/'input.pcap';packets=[packet(t) for t in (1700000000.1,1700000005.1,1700000010.1)]
    wrpcap(str(p),packets);now=datetime.now(timezone.utc)
    live=[from_packet(p,'s',now) for p in packets]; replay=pcap_events(p,'s')
    assert extract(live)==extract(replay)
    altered=[dict(e) for e in live]; altered[1]['event_time_utc']='2023-11-14T22:13:24.999999+00:00'
    # Rounding across a boundary changes bin membership; it must not be hidden by tolerance.
    assert extract(altered)!=extract(live)


@pytest.mark.parametrize('algorithm',['iforest_v2','knn5_v2'])
def test_train_real_inference_integrity_and_restart(tmp_path,algorithm):
    manifest,items=make_manifest(tmp_path);meta=train(manifest,tmp_path/'model',algorithm)
    assert meta['counts']=={'train':20,'validation':10,'test':10} and len(meta['excluded_windows'])==6
    artifact=tmp_path/'model/lab-v2-model.joblib';model=load(artifact,meta['artifact_sha256'])
    with pytest.raises(ValueError,match='SHA-256'): load(artifact,'0'*64)
    events=pcap_events(Path(items[2]['pcap']),'test');valid,excluded=extract(events)
    value,decision=score(model,valid[0]); assert value>=0 and decision in (0,1)
    with pytest.raises(ValueError,match='schema'): score(model,{**valid[0],'schema_sha256':'wrong'})
    with pytest.raises(ValueError,match='invalid'): score(model,{**valid[0],'features':[float('nan')]*4})
    if algorithm=='knn5_v2':
        farther={**valid[0],'features':[1000,*valid[0]['features'][1:]]}
        very_far={**valid[0],'features':[10000,*valid[0]['features'][1:]]}
        assert score(model,very_far)[0]>score(model,farther)[0]>score(model,valid[0])[0]
    db=tmp_path/'shadow.sqlite3'
    assert persist(db,model,meta['artifact_sha256'],valid,excluded,'PCAP_REPLAY',items[2]['sha256'],100,closed=True)==(10,2)
    assert persist(db,model,meta['artifact_sha256'],valid,excluded,'PCAP_REPLAY',items[2]['sha256'],100,closed=True)==(0,0)
    assert len(latest(db))==10 and latest(db)[0]['policy']=='SHADOW_NO_ACTION'
    with sqlite3.connect(db) as c:
        assert c.execute('SELECT count(*) FROM lab_v2_exclusions').fetchone()[0]==2
    assert v2_cli.main(['evaluate','--manifest',str(manifest),'--model',str(artifact),'--sha256',meta['artifact_sha256']])==0


def test_watch_trailing_bin_is_not_prematurely_excluded(tmp_path):
    manifest,_=make_manifest(tmp_path);meta=train(manifest,tmp_path/'model','knn5_v2')
    model=load(tmp_path/'model/lab-v2-model.joblib',meta['artifact_sha256']);now=datetime.now(timezone.utc)
    events=[from_packet(packet(t),'live',now) for t in (1700010000,1700010005,1700010010,1700010015)]
    db=tmp_path/'live.sqlite3'; a,b=extract(events[:3]); assert persist(db,model,meta['artifact_sha256'],a,b,'LIVE_CAPTURE_FILE','a'*64,100,closed=False)==(1,1)
    a,b=extract(events); assert persist(db,model,meta['artifact_sha256'],a,b,'LIVE_CAPTURE_FILE','b'*64,200,closed=True)==(1,1)
    with sqlite3.connect(db) as c:
        rows=c.execute('SELECT window_start,reason FROM lab_v2_exclusions ORDER BY window_start').fetchall()
    assert rows==[(1700010000,'FIRST_OBSERVED_WINDOW_UNPROVEN'),(1700010015,'LAST_OBSERVED_WINDOW_UNPROVEN')]
    assert len(latest(db))==2


def test_real_v2_cli_capture_watch_replay_and_report(tmp_path,monkeypatch,capsys):
    from homenet_aiss.lab_live import cli
    manifest,items=make_manifest(tmp_path)
    assert v2_cli.main(['train','--manifest',str(manifest),'--output',str(tmp_path/'model'),'--algorithm','knn5_v2'])==0
    meta=json.loads(capsys.readouterr().out); artifact=str(tmp_path/'model/lab-v2-model.joblib')
    def fake_sniff(**kw):
        for t in (1700010000,1700010005,1700010010,1700010015): kw['prn'](packet(t))
    monkeypatch.setattr(cli,'sniff',fake_sniff)
    events=tmp_path/'capture.jsonl'; cli.capture(events,'live-test',10)
    db=str(tmp_path/'shadow.sqlite3')
    args=['watch','--events',str(events),'--model',artifact,'--sha256',meta['artifact_sha256'],'--db',db,'--once']
    assert v2_cli.main(args)==0 and v2_cli.main(args)==0
    assert len(latest(Path(db)))==2
    assert v2_cli.main(['replay','--pcap',items[2]['pcap'],'--session','test','--model',artifact,'--sha256',meta['artifact_sha256'],'--db',db])==0
    assert v2_cli.main(['report','--db',db,'--session','test'])==0
    with sqlite3.connect(db) as c:
        assert c.execute('SELECT count(*) FROM lab_shadow_v2').fetchone()[0]==12


def test_reject_data_leakage_and_untrusted_data(tmp_path):
    manifest,items=make_manifest(tmp_path);spec=json.loads(manifest.read_text())
    spec['sessions'][1]['pcap']=items[0]['pcap'];spec['sessions'][1]['sha256']=items[0]['sha256']
    manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='duplicate'): read_manifest(manifest)
    spec['sessions'][1]=items[1];spec['sessions'][0]['label']='UNKNOWN';manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='trusted benign'): read_manifest(manifest)
    spec['sessions']=items[:2];manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError,match='insufficient'): read_manifest(manifest)


def test_distinct_captures_with_overlapping_bins_are_rejected(tmp_path):
    manifest,items=make_manifest(tmp_path)
    overlapping=tmp_path/'other.pcap'
    wrpcap(str(overlapping),[packet(1700000000,77),packet(1700000005,78)])
    items[1]['pcap']=str(overlapping);items[1]['sha256']=digest(overlapping)
    manifest.write_text(json.dumps({'schema':SCHEMA,'sessions':items}))
    with pytest.raises(ValueError,match='overlapping'): read_manifest(manifest)


def test_known_v1_observed_pcap_not_fresh_validation(tmp_path,monkeypatch):
    from homenet_aiss.lab_live import v2_model
    manifest,items=make_manifest(tmp_path); original=v2_model.digest
    old_hash=next(iter(v2_model.V1_DEVELOPMENT_HASHES - {v2_model.V1_BURST_SHA}))
    spec=json.loads(manifest.read_text()); spec['sessions'][1]['sha256']=old_hash
    manifest.write_text(json.dumps(spec))
    monkeypatch.setattr(v2_model,'digest',lambda path: old_hash if path==Path(items[1]['pcap']) else original(path))
    with pytest.raises(ValueError,match='development evidence'): read_manifest(manifest)


def test_v2_features_source_integrity(tmp_path,monkeypatch):
    from homenet_aiss.lab_live import v2_features
    manifest,_=make_manifest(tmp_path);meta=train(manifest,tmp_path/'model','knn5_v2')
    replacement=tmp_path/'other.py';replacement.write_text('different')
    monkeypatch.setattr(v2_features,'__file__',str(replacement))
    with pytest.raises(ValueError,match='incompatible'): load(tmp_path/'model/lab-v2-model.joblib',meta['artifact_sha256'])


def test_dashboard_v2_is_separate(tmp_path,monkeypatch):
    from homenet_aiss.service.api import create_app
    from homenet_aiss.service.config import ApplicationConfig
    from homenet_aiss.service.decision_service import DecisionService
    from homenet_aiss.service.event_store import SQLiteEventStore
    manifest,items=make_manifest(tmp_path);meta=train(manifest,tmp_path/'model','knn5_v2')
    model=load(tmp_path/'model/lab-v2-model.joblib',meta['artifact_sha256']);rows,excluded=extract(pcap_events(Path(items[2]['pcap']),'test'))
    db=tmp_path/'v2.sqlite3';persist(db,model,meta['artifact_sha256'],rows,excluded,'PCAP_REPLAY',items[2]['sha256'],100,closed=True)
    monkeypatch.setenv('HOME',str(tmp_path));monkeypatch.setenv('HOMENET_AISS_LAB_V2_DB',str(db))
    cfg=ApplicationConfig(runtime_dir=tmp_path,db_path=tmp_path/'demo.sqlite3')
    c=TestClient(create_app(DecisionService(config=cfg,event_store=SQLiteEventStore(cfg.db_path))))
    result=c.get('/v1/lab/shadow-v2').json()
    assert result['status']=='AVAILABLE' and result['items'][0]['schema_sha256']==CONTRACT_SHA256
    assert result['items'][0]['model_version']=='knn5_v2' and result['items'][0]['enforcement']=='NOT_PERFORMED'
    assert 'LAB_WINDOW_V2' in c.get('/').text
