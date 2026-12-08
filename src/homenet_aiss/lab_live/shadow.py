"""Isolated, durable lab shadow decisions; no action or frozen detector calls."""
from __future__ import annotations
import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from .features import SCHEMA, timestamp
from .model import score

MODE = 'LAB_LIVE_MODEL_EXPERIMENTAL'


def persist(db: Path, model: dict, model_sha: str, rows: list[dict], source: str, source_sha: str, source_bytes: int | None = None) -> int:
    if source not in {'PCAP_REPLAY', 'LIVE_CAPTURE_FILE'}:
        raise ValueError('unknown source')
    if not rows: return 0
    added = 0
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS lab_shadow_v1 (session_id TEXT NOT NULL, window_start INTEGER NOT NULL, model_sha256 TEXT NOT NULL, source TEXT NOT NULL, feature_json TEXT NOT NULL, result_json TEXT NOT NULL, PRIMARY KEY(session_id, window_start, model_sha256, source))')
        for row in rows:
            started = time.perf_counter_ns()
            value, decision = score(model, row)
            latency = (time.perf_counter_ns()-started)/1_000_000
            recorded = datetime.now(timezone.utc)
            event_delay = (recorded - timestamp(row['last_event_time_utc'])).total_seconds() * 1000 if source == 'LIVE_CAPTURE_FILE' else None
            if event_delay is not None and event_delay < 0:
                event_delay = None
            result = {'mode': MODE, 'policy':'SHADOW_NO_ACTION', 'source':source,
                      'source_sha256':source_sha, 'source_bytes':source_bytes, 'schema':SCHEMA, 'session_id':row['session_id'],
                      'window_id':f"{row['session_id']}:{row['window_start_epoch']}",
                      'window_start_epoch':row['window_start_epoch'], 'window_end_epoch':row['window_end_epoch'],
                      'feature_names':row['feature_names'], 'features':row['features'],
                      'score':value, 'threshold':float(model['threshold']), 'decision':'ANOMALY' if decision else 'NORMAL',
                      'model_sha256':model_sha, 'training_config_sha256':model['training_manifest_sha256'],
                      'inference_latency_ms':latency, 'event_to_inference_ms':event_delay,
                      'last_event_time_utc':row['last_event_time_utc'],
                      'recorded_utc':recorded.isoformat(), 'enforcement':'NOT_PERFORMED'}
            vector = json.dumps(row['features'], separators=(',',':'), allow_nan=False)
            previous = con.execute('SELECT feature_json FROM lab_shadow_v1 WHERE session_id=? AND window_start=? AND model_sha256=? AND source=?', (row['session_id'],row['window_start_epoch'],model_sha,source)).fetchone()
            if previous:
                if previous[0] != vector: raise ValueError('previously committed window changed')
                continue
            con.execute('INSERT INTO lab_shadow_v1 VALUES (?,?,?,?,?,?)', (row['session_id'],row['window_start_epoch'],model_sha,source,vector,json.dumps(result,sort_keys=True,allow_nan=False)))
            added += 1
    return added


def latest(db: Path, limit: int = 20) -> list[dict]:
    if not db.is_file(): return []
    with sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True) as con:
        return [json.loads(row[0]) for row in con.execute('SELECT result_json FROM lab_shadow_v1 ORDER BY rowid DESC LIMIT ?', (min(max(limit,1),100),))]


def report(db: Path, session: str) -> dict:
    """Report stored decisions without changing the model or its threshold."""
    if not session or not db.is_file():
        raise ValueError('existing database and session required')
    with sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True) as con:
        rows = [json.loads(row[0]) for row in con.execute('SELECT result_json FROM lab_shadow_v1 WHERE session_id=? ORDER BY window_start', (session,))]
    if not rows:
        raise ValueError('no recorded windows for session')
    if len({(row['model_sha256'], row['source'], row['threshold']) for row in rows}) != 1:
        raise ValueError('session has mixed models, sources or thresholds')
    return {'mode':MODE, 'session_id':session, 'windows':len(rows),
            'flagged':sum(row['decision'] == 'ANOMALY' for row in rows),
            'inference_latency_ms':[row['inference_latency_ms'] for row in rows],
            'decisions':rows, 'notice':'Labels and end-to-end latency require independent experiment evidence.'}
