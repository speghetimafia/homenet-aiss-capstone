"""Locate the explicitly supplied, trusted checkout containing governed resources."""
from __future__ import annotations

import os
from pathlib import Path


def resource_root() -> Path:
    explicit = os.environ.get("HOMENET_AISS_RESOURCE_ROOT")
    if explicit:
        root = Path(explicit).expanduser().resolve()
        if not (root / "research/contracts/track-a-freeze-manifest.json").is_file():
            raise ValueError("HOMENET_AISS_RESOURCE_ROOT must point to a trusted checkout with the Track A manifest")
        return root
    return Path(__file__).resolve().parents[3]
