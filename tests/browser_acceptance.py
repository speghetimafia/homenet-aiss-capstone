"""Run a real local browser acceptance session; never touches research outputs.

Usage: .venv/bin/python tests/browser_acceptance.py --output docs/capstone/evidence/browser/<new-run>
Requires Playwright Chromium and the trusted, locally provisioned frozen artifacts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='New output directory; never overwritten')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    env = {**os.environ, 'HOMENET_AISS_RESOURCE_ROOT': str(ROOT)}
    with tempfile.TemporaryDirectory(prefix='homenet-browser-') as work:
        db = Path(work) / 'events.sqlite3'
        def start():
            process = subprocess.Popen([sys.executable, '-m', 'homenet_aiss.service', '--host', '127.0.0.1',
                                        '--port', str(port), '--db-path', str(db)], cwd=work, env=env,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            import urllib.request
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError('service exited during startup')
                try:
                    with urllib.request.urlopen(base + '/health', timeout=.4) as response:
                        if response.status == 200:
                            return process
                except OSError:
                    time.sleep(.1)
            process.terminate(); process.wait(timeout=15)
            raise RuntimeError('service startup timed out')
        def stop(process):
            process.terminate(); process.wait(timeout=15)
        process = start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE') or None)
                page = browser.new_page(viewport={'width': 1920, 'height': 1080})
                page.goto(base, wait_until='networkidle')
                expect(page.locator('#status-text')).to_have_text('CONNECTED')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                expect(page.locator('#recent-activity').get_by_text('No demo events recorded', exact=True)).to_be_visible()
                page.screenshot(path=str(output / '01-desktop-empty.png'), full_page=True)
                # Focus the governed control explicitly, then activate it by
                # keyboard.  The console has navigation and refresh controls
                # before this button, so assuming it is the first tab stop is
                # brittle and does not test the button itself.
                page.locator('#btn-open-run-demo').focus()
                assert page.evaluate('document.activeElement.id') == 'btn-open-run-demo'
                page.keyboard.press('Enter')
                expect(page.locator('#run-demo-modal')).to_have_class('modal-overlay open')
                page.locator('#btn-execute-demo').focus(); page.keyboard.press('Enter')
                expect(page.locator('#btn-execute-demo')).to_have_text('RUNNING...', timeout=5000)
                page.screenshot(path=str(output / '00-loading.png'), full_page=True)
                expect(page.locator('#insp-if-dec')).to_contain_text('NORMAL', timeout=30000)
                expect(page.locator('#insp-ae-dec')).to_contain_text('NORMAL')
                expect(page.locator('#prov-stages')).to_contain_text('ACTION_SIMULATED', timeout=10000)
                expect(page.locator('#receipt-status')).to_have_text('Receipt: simulated')
                event_id = page.locator('#prov-event-id').inner_text()
                response = page.request.get(base + '/v1/events/' + event_id)
                assert response.ok
                event = response.json()
                assert abs(float(page.locator('#insp-if-score').inner_text()) - event['detector_results']['isolation_forest']['score']) < 1e-6
                assert abs(float(page.locator('#insp-ae-score').inner_text()) - event['detector_results']['autoencoder']['score']) < 1e-6
                assert page.locator('#insp-if-thresh').inner_text() != '--'
                assert page.locator('#insp-ae-thresh').inner_text() != '--'
                for name in ('01-desktop-overview.png', '02-benign-inference.png'):
                    page.screenshot(path=str(output / name), full_page=True)
                page.locator('.provenance-card').screenshot(path=str(output / '03-stage-correlation.png'))
                page.locator('.action-strip').screenshot(path=str(output / '04-simulated-receipt.png'))
                stages = page.request.get(base + '/v1/stages', params={'correlation_id':event_id, 'limit':2, 'offset':2}).json()
                assert stages['total_count'] == 6 and stages['items'][0]['stage'] == 'DETECTION'
                page.locator('#btn-policy-simulation').click()
                expect(page.locator('#policy-simulation-result')).to_contain_text('no model inference or scores')
                page.screenshot(path=str(output / '05-policy-simulation.png'), full_page=True)
                payload={'if_decision':1,'ae_decision':0,'vulnerability':1,'importance':1,'persist':True,'idempotency_key':'browser-acceptance'}
                a=page.request.post(base + '/v1/demo/policy-simulation', data=payload)
                b=page.request.post(base + '/v1/demo/policy-simulation', data=payload)
                assert a.ok and b.json() == a.json()
                assert page.request.post(base + '/v1/demo/policy-simulation', data={**payload, 'importance':0}).status == 400
                assert page.request.get(base + '/v1/demo/policy-simulations', params={'correlation_id':a.json()['correlation_id'], 'limit':1}).json()['total_count'] == 1
                page.get_by_role('button', name='Event explorer').click()
                page.locator('#filter-device').select_option('Ecobee_Thermostat')
                expect(page.locator('#event-table-body').get_by_text('NO MATCHING DEMO EVENTS', exact=True)).to_be_visible()
                page.locator('#filter-device').select_option('')
                page.locator('#filter-action').select_option('BLOCK_CONTAIN')
                expect(page.locator('#event-table-body').get_by_text('NO MATCHING DEMO EVENTS', exact=True)).to_be_visible()
                page.locator('#filter-action').select_option('')
                expect(page.locator('#prov-event-id')).to_have_text(event_id, timeout=10000)
                assert page.request.get(base + '/v1/events', params={'device':'Danmini_Doorbell', 'limit':1, 'offset':0}).json()['total_count'] == 1
                # A real temporary SQLite trigger forces a decision-write failure; no research files are touched.
                with sqlite3.connect(db) as conn:
                    conn.execute("CREATE TRIGGER browser_reject BEFORE INSERT ON demo_events BEGIN SELECT RAISE(ABORT, 'browser test'); END")
                failed = page.request.post(base + '/v1/demo/run', data={'row_index':0, 'persist':True})
                assert failed.status == 500 and failed.headers.get('x-failure-recorded') == 'true'
                failure_id = failed.headers['x-correlation-id']
                failure = page.request.get(base + '/v1/failures', params={'correlation_id':failure_id, 'limit':1}).json()
                assert failure['total_count'] == 1 and failure['items'][0]['failure_stage'] == 'PERSISTENCE'
                expect(page.locator('#pipeline-failure-status')).to_contain_text(failure_id, timeout=10000)
                page.screenshot(path=str(output / '06-controlled-failure.png'), full_page=True)
                with sqlite3.connect(db) as conn:
                    conn.execute('DROP TRIGGER browser_reject')
                recovered = page.request.post(base + '/v1/demo/run', data={'row_index':1, 'persist':True})
                assert recovered.ok
                assert page.request.get(base + '/v1/events', params={'limit': 1}).json()['total_count'] == 2
                page.screenshot(path=str(output / '07-recovery.png'), full_page=True)
                for width, height, name in [(390,844,'08-mobile.png'), (768,1024,'09-tablet.png')]:
                    page.set_viewport_size({'width':width,'height':height})
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    expect(page.locator('#btn-open-run-demo')).to_be_visible()
                    page.screenshot(path=str(output / name), full_page=True)
                # Hold a temporary write lock until the real health probe reports degradation.
                lock = sqlite3.connect(db, timeout=1)
                try:
                    lock.execute('BEGIN IMMEDIATE')
                    expect(page.locator('#status-text')).to_have_text('DEGRADED', timeout=25000)
                    page.screenshot(path=str(output / '12-database-degraded.png'), full_page=True)
                finally:
                    lock.rollback(); lock.close()
                expect(page.locator('#status-text')).to_have_text('CONNECTED', timeout=15000)
                page.screenshot(path=str(output / '13-database-recovered.png'), full_page=True)
                stop(process); process=None
                expect(page.locator('#status-text')).to_have_text('OFFLINE', timeout=15000)
                expect(page.locator('#bar-store-status')).to_have_text('Unavailable')
                page.screenshot(path=str(output / '10-disconnected.png'), full_page=True)
                process=start()
                expect(page.locator('#status-text')).to_have_text('CONNECTED', timeout=15000)
                assert page.request.get(base + '/v1/events', params={'limit': 1}).json()['total_count'] == 2
                assert page.request.get(base + '/v1/events/' + event_id).ok
                page.screenshot(path=str(output / '11-reconnected.png'), full_page=True)
                metadata={'created_utc':datetime.now(timezone.utc).isoformat(), 'browser':browser.version,
                          'python':sys.version, 'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                          'viewport_checks':[[1920,1080],[390,844],[768,1024]], 'event_id':event_id,
                          'source_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                            for path in [ROOT / 'src/homenet_aiss/service/static/app.css', ROOT / 'src/homenet_aiss/service/static/app.js', ROOT / 'src/homenet_aiss/service/static/index.html', ROOT / 'src/homenet_aiss/demo/artifact_resolver.py', ROOT / 'src/homenet_aiss/demo/fixture_loader.py', ROOT / 'tests/browser_acceptance.py']},
                          'failure_id':failure_id, 'screenshots':{}}
                for file in sorted(output.glob('*.png')):
                    data=file.read_bytes(); assert len(data)>1000 and data.startswith(b'\x89PNG\r\n\x1a\n')
                    metadata['screenshots'][file.name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
                assert len(metadata['screenshots']) == 15
                (output / 'metadata.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
                browser.close()
                print(json.dumps(metadata, indent=2))
        finally:
            if process is not None: stop(process)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
