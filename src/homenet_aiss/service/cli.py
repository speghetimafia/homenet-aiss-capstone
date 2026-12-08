"""CLI runner for HomeNet-AiSS demonstration REST API server."""

from __future__ import annotations

import argparse
import sys
import uvicorn

from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService


def main(argv: list[str] | None = None) -> int:
    """Main CLI server entry point."""
    parser = argparse.ArgumentParser(
        description="HomeNet-AiSS Demonstration REST API Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Server bind address (default: 127.0.0.1; non-loopback hosts are rejected in demo mode).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Server bind port (default: 8000).",
    )
    parser.add_argument(
        "--db-path",
        type=str,
        default=None,
        help="Path to SQLite events database file.",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default=None,
        choices=["debug", "info", "warning", "error"],
        help="Log level (default: info).",
    )

    args = parser.parse_args(argv)

    try:
        config = ApplicationConfig.resolve(
            cli_host=args.host,
            cli_port=args.port,
            cli_db_path=args.db_path,
            cli_log_level=args.log_level,
        )
    except ValueError as err:
        sys.stderr.write(f"Configuration Error: {err}\n")
        return 1

    service = DecisionService(config=config)
    app = create_app(service=service)

    print(f"Starting HomeNet-AiSS Demonstration REST API on http://{config.server_host}:{config.server_port}")
    print(f"Database Path: {config.db_path}")
    print("Mode: OFFLINE_DEMO | Action Mode: SIMULATED_OFFLINE")
    print(f"Interactive Documentation: http://{config.server_host}:{config.server_port}/docs")

    uvicorn.run(
        app,
        host=config.server_host,
        port=config.server_port,
        log_level=config.log_level.lower(),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
