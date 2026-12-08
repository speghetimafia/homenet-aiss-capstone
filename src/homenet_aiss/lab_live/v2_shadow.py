"""V2 isolated SQLite shadow results; no action executor or frozen detector."""
from __future__ import annotations
import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from .features import timestamp
from .v2_features import SCHEMA, CONTRACT_SHA256
from .v2_model import CONFIG_SHA256, score


def persist(db:Path, model:dict, model_sha:str, rows:list[dict], excluded:list[dict], source:str, source_sha:str, source_bytes:int, *, closed:bool) -> tuple[int,int]:
    if source not in {'PCAP_REPLAY','LIVE_CAPTURE_FILE'}: raise ValueError('unknown source')
    if not rows and not excluded: return 0,0
    added=0; dropped=0
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS lab_shadow_v2 (session_id TEXT, window_start INTEGER, model_sha256 TEXT, source TEXT, feature_json TEXT, result_json TEXT, PRIMARY KEY(session_id,window_start,model_sha256,source))')
        con.execute('CREATE TABLE IF NOT EXISTS lab_v2_exclusions (session_id TEXT, window_start INTEGER, model_sha256 TEXT, source TEXT, reason TEXT, result_json TEXT, PRIMARY KEY(session_id,window_start,model_sha256,source,reason))')
        for row in rows:
            before=time.perf_counter_ns(); value,decision=score(model,row); latency=(time.perf_counter_ns()-before)/1_000_000
            now=datetime.now(timezone.utc); delay=(now-timestamp(row['last_event_time_utc'])).total_seconds()*1000 if source=='LIVE_CAPTURE_FILE' else None
            if delay is not None and delay<0: delay=None
            result={'mode':'LAB_LIVE_MODEL_EXPERIMENTAL','policy':'SHADOW_NO_ACTION','enforcement':'NOT_PERFORMED',
                    'source':source,'source_sha256':source_sha,'source_bytes':source_bytes,'schema':SCHEMA,
                    'schema_sha256':CONTRACT_SHA256,'config_sha256':CONFIG_SHA256,'model_version':model['algorithm'],
                    'model_sha256':model_sha,'training_config_sha256':model['training_manifest_sha256'],
                    'session_id':row['session_id'],'window_id':f"{row['session_id']}:{row['window_start_epoch']}",
                    'window_start_epoch':row['window_start_epoch'],'window_end_epoch':row['window_end_epoch'],
                    'features':row['features'],'feature_names':row['feature_names'],'coverage':row['coverage'],
                    'score':value,'threshold':model['threshold'],'decision':'ANOMALY' if decision else 'NORMAL',
                    'inference_latency_ms':latency,'event_to_inference_ms':delay,'recorded_utc':now.isoformat()}
            vector=json.dumps(row['features'],separators=(',',':'),allow_nan=False)
            key=(row['session_id'],row['window_start_epoch'],model_sha,source)
            previous=con.execute('SELECT feature_json FROM lab_shadow_v2 WHERE session_id=? AND window_start=? AND model_sha256=? AND source=?',key).fetchone()
            if previous:
                if previous[0]!=vector: raise ValueError('previously committed V2 window changed')
                continue
            con.execute('INSERT INTO lab_shadow_v2 VALUES (?,?,?,?,?,?)',(*key,vector,json.dumps(result,sort_keys=True,allow_nan=False))); added+=1
        for row in excluded:
            for reason in row['reasons']:
                # A live trailing bin can later become an interior bin.
                if reason=='LAST_OBSERVED_WINDOW_UNPROVEN' and not closed: continue
                key=(row['session_id'],row['window_start_epoch'],model_sha,source,reason)
                record={'schema':SCHEMA,'source':source,'model_sha256':model_sha,'session_id':row['session_id'],'reason':reason, **row}
                cur=con.execute('INSERT OR IGNORE INTO lab_v2_exclusions VALUES (?,?,?,?,?,?)',(*key,json.dumps(record,sort_keys=True)))
                dropped+=cur.rowcount
    return added,dropped


def latest(db:Path, limit:int=20) -> list[dict]:
    if not db.is_file(): return []
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as con:
        return [json.loads(r[0]) for r in con.execute('SELECT result_json FROM lab_shadow_v2 ORDER BY rowid DESC LIMIT ?', (min(max(limit,1),100),))]


def report(db:Path, session:str) -> dict:
    if not session or not db.is_file(): raise ValueError('existing database and session required')
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as con:
        rows=[json.loads(r[0]) for r in con.execute('SELECT result_json FROM lab_shadow_v2 WHERE session_id=? ORDER BY window_start',(session,))]
        if not rows: raise ValueError('no scored V2 windows for session')
        if len({(r['model_sha256'],r['source'],r['threshold']) for r in rows}) != 1:
            raise ValueError('session contains mixed models, sources or thresholds')
        excluded=[json.loads(r[0]) for r in con.execute('SELECT result_json FROM lab_v2_exclusions WHERE session_id=? AND model_sha256=? AND source=? ORDER BY window_start',(session,rows[0]['model_sha256'],rows[0]['source']))]
    return {'schema':SCHEMA,'scope':'EXPERIMENTAL_NOT_VALIDATED','session_id':session,
            'windows':len(rows),'flagged':sum(r['decision']=='ANOMALY' for r in rows),
            'decisions':rows,'excluded':excluded,'notice':'Labels require independent evidence; no action performed.'}
