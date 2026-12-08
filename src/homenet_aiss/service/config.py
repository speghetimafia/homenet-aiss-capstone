"""Application and service configuration for HomeNet-AiSS runtime."""

from __future__ import annotations

from homenet_aiss.core.resource_root import resource_root

import os
from dataclasses import dataclass
from pathlib import Path

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


@dataclass(frozen=True)
class ApplicationConfig:
    """Configuration settings for local demonstration service and persistence."""

    runtime_dir: Path
    db_path: Path
    server_host: str = "127.0.0.1"
    server_port: int = 8000
    log_level: str = "INFO"

    @classmethod
    def resolve(
        cls,
        cli_host: str | None = None,
        cli_port: int | None = None,
        cli_db_path: str | Path | None = None,
        cli_log_level: str | None = None,
        repo_root: Path | str | None = None,
    ) -> ApplicationConfig:
        """Resolves configuration with precedence: CLI explicit option > Environment variable > Built-in default."""
        if repo_root is None:
            root = resource_root()
        else:
            root = Path(repo_root).resolve()

        # 1. Runtime directory & DB path
        runtime_dir_env = os.getenv("HOMENET_AISS_RUNTIME_DIR")
        if runtime_dir_env:
            runtime_dir = Path(runtime_dir_env).resolve()
        else:
            runtime_dir = root / "runtime_data"

        if cli_db_path is not None:
            db_path = Path(cli_db_path).resolve()
            runtime_dir = db_path.parent
        else:
            db_path_env = os.getenv("HOMENET_AISS_DB_PATH")
            if db_path_env:
                db_path = Path(db_path_env).resolve()
                runtime_dir = db_path.parent
            else:
                db_path = runtime_dir / "demo_events.sqlite3"

        # 2. Host resolution & loopback validation
        if cli_host is not None:
            host = cli_host
        else:
            host = os.getenv("HOMENET_AISS_SERVER_HOST", "127.0.0.1")

        if host.lower() not in LOOPBACK_HOSTS:
            raise ValueError(
                f"Non-loopback bind host '{host}' is rejected in offline demonstration mode. "
                f"Allowed hosts: {sorted(LOOPBACK_HOSTS)}"
            )

        # 3. Port resolution & range validation
        if cli_port is not None:
            port = cli_port
        else:
            port_env = os.getenv("HOMENET_AISS_SERVER_PORT")
            if port_env is not None:
                try:
                    port = int(port_env)
                except ValueError as err:
                    raise ValueError(
                        f"Invalid HOMENET_AISS_SERVER_PORT '{port_env}'. Must be an integer between 1 and 65535."
                    ) from err
            else:
                port = 8000

        if not (1 <= port <= 65535):
            raise ValueError(f"Server port must be between 1 and 65535, got {port}")

        # 4. Log level resolution
        if cli_log_level is not None:
            log_level = cli_log_level.upper()
        else:
            log_level = os.getenv("HOMENET_AISS_LOG_LEVEL", "INFO").upper()

        return cls(
            runtime_dir=runtime_dir,
            db_path=db_path,
            server_host=host,
            server_port=port,
            log_level=log_level,
        )

    @classmethod
    def from_env(cls, repo_root: Path | str | None = None) -> ApplicationConfig:
        """Convenience factory resolving strictly from environment and defaults."""
        return cls.resolve(repo_root=repo_root)
