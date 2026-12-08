"""Controlled benchmark launcher ensuring strict single-threaded environment controls prior to numerical imports."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Sequence


def launch_with_thread_controls(args: Sequence[str], env_overrides: dict[str, str] | None = None) -> int:
    """Executes a python command with governed single-thread numerical environment variables set before startup."""
    env = dict(os.environ)
    env["OMP_NUM_THREADS"] = "1"
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"
    env["VECLIB_MAXIMUM_THREADS"] = "1"
    env["NUMEXPR_NUM_THREADS"] = "1"
    if env_overrides:
        env.update(env_overrides)

    res = subprocess.run([sys.executable] + list(args), env=env)
    return res.returncode
