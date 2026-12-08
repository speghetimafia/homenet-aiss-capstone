"""Preflight and launch the supported offline capstone panel demonstration."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--db-path', type=Path, default=Path('runtime_data/panel_demo.sqlite3'))
    parser.add_argument('--check-only', action='store_true', help='Validate prerequisites without starting the server')
    args = parser.parse_args(argv)
    try:
        import sklearn
        from homenet_aiss.demo.artifact_resolver import ArtifactResolver
        from homenet_aiss.demo.fixture_loader import DemoFixtureLoader
        from homenet_aiss.service.config import ApplicationConfig
        from homenet_aiss.service.event_store import SQLiteEventStore

        config = ApplicationConfig.resolve(cli_host='127.0.0.1', cli_port=args.port, cli_db_path=args.db_path)
        if sklearn.__version__ != '1.9.0':
            raise ValueError(f'This tested panel profile requires scikit-learn 1.9.0; found {sklearn.__version__}. See docs/capstone/demo-constraints-py314-x86.txt.')
        fixture = DemoFixtureLoader().load()
        resolver = ArtifactResolver()
        artifacts = resolver.resolve_device(fixture.device, ae_seed=42)
        store = SQLiteEventStore(config.db_path)
        if store.health()['status'] != 'HEALTHY':
            raise RuntimeError('SQLite preflight failed; choose a writable demo database path.')
        print(f'Preflight passed: {fixture.fixture_id}; {artifacts.device_name}; AE seed 42; SQLite {config.db_path}', flush=True)
        print('MODE: OFFLINE_DEMO | ACTION: SIMULATED_OFFLINE | No live enforcement', flush=True)
        if args.check_only:
            return 0
        # api.py exposes a module-level app; point its initialization at the same
        # explicit database rather than creating a second default database.
        os.environ['HOMENET_AISS_DB_PATH'] = str(config.db_path)
        from homenet_aiss.service.api import create_app
        from homenet_aiss.service.decision_service import DecisionService
        import uvicorn
        service = DecisionService(config=config, event_store=store, artifact_resolver=resolver)
        service._artifact_cache[(fixture.device, 42)] = artifacts
        print(f'Open http://127.0.0.1:{config.server_port}/', flush=True)
        uvicorn.run(create_app(service), host=config.server_host, port=config.server_port, log_level=config.log_level.lower())
        return 0
    except Exception as exc:
        print(f'Panel preflight failed: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
