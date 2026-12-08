"""Environment, software metadata, and experiment provenance capture."""

from __future__ import annotations

import datetime
import importlib.metadata
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional


class EnvironmentProvenance:
    """Captures exact system, runtime, Git, and package metadata for reproducible experiment tracking."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root

    @staticmethod
    def get_git_commit(repo_root: Path | None = None) -> str:
        try:
            cwd = repo_root or Path.cwd()
            res = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(cwd),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                check=True,
            )
            return res.stdout.strip()
        except Exception:
            return "UNKNOWN_GIT_COMMIT"

    @staticmethod
    def get_git_status_clean(repo_root: Path | None = None) -> bool:
        try:
            cwd = repo_root or Path.cwd()
            res = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(cwd),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                check=True,
            )
            return len(res.stdout.strip()) == 0
        except Exception:
            return False

    @staticmethod
    def get_installed_package_versions() -> dict[str, str]:
        packages = ["numpy", "scipy", "scikit-learn", "torch", "pandas", "joblib", "pytest"]
        versions = {}
        for pkg in packages:
            try:
                versions[pkg] = importlib.metadata.version(pkg)
            except Exception:
                versions[pkg] = "not_installed"
        return versions

    @classmethod
    def capture_manifest_metadata(cls, repo_root: Path | None = None) -> dict[str, Any]:
        return {
            "captured_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "git_commit": cls.get_git_commit(repo_root),
            "git_working_tree_clean": cls.get_git_status_clean(repo_root),
            "python_version": sys.version.split()[0],
            "python_executable": sys.executable,
            "platform": {
                "system": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "processor": platform.processor(),
            },
            "packages": cls.get_installed_package_versions(),
        }

    def capture_provenance(self) -> dict[str, Any]:
        return self.capture_manifest_metadata(self.repo_root)


# Alias
ProvenanceTracker = EnvironmentProvenance
