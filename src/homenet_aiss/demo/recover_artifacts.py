"""Recover manifest-pinned runtime artifacts from a trusted directory, without loading them."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

from homenet_aiss.core.resource_root import resource_root

MANIFEST_SHA256 = "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b"
ATTEMPT = Path("experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def recover(source: Path, repo: Path, device: str, seed: int = 42) -> list[str]:
    """Copy only approved bytes. Existing files are checked and never replaced."""
    source, repo = source.resolve(strict=True), repo.resolve(strict=True)
    manifest_bytes = (repo / "research/contracts/track-a-freeze-manifest.json").read_bytes()
    if digest(manifest_bytes) != MANIFEST_SHA256:
        raise ValueError("Frozen manifest SHA-256 mismatch")
    manifest = json.loads(manifest_bytes)
    try:
        spec = manifest["devices"][device]
        prep, forest = spec["preprocessor"], spec["isolation_forest_primary"]
        ae = spec["autoencoder"]["retained_seed_models"][str(seed)]
        entries = [(prep["relative_path"], prep["sha256"]),
                   (forest["relative_path"], forest["sha256"]),
                   (ae["checkpoint_relative_path"], ae["checkpoint_sha256"])]
    except KeyError as exc:
        raise ValueError(f"Unknown device or seed: {device!r}, {seed}") from exc
    target_root = repo / ATTEMPT
    staged = []
    # Validate every source and any existing destination before creating anything.
    for relative, expected in entries:
        rel = Path(relative)
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"Unsafe manifest path: {relative}")
        candidate = source / rel
        try:
            resolved = candidate.resolve(strict=True)
        except FileNotFoundError as exc:
            raise FileNotFoundError(f"Missing {relative}; expected SHA-256 {expected}") from exc
        if not resolved.is_relative_to(source) or not resolved.is_file():
            raise ValueError(f"Source escapes archive or is not a file: {relative}")
        data = resolved.read_bytes()
        if digest(data) != expected:
            raise ValueError(f"SHA-256 mismatch for {relative}; expected {expected}")
        dest = target_root / rel
        if not dest.resolve().is_relative_to(repo):
            raise ValueError(f"Destination escapes repository: {relative}")
        if dest.exists() and (not dest.is_file() or digest(dest.read_bytes()) != expected):
            raise ValueError(f"Destination already exists with different content: {relative}")
        staged.append((dest, data, relative))
    copied = []
    for dest, data, relative in staged:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            continue
        # Link a complete temporary file into place atomically; never replace a file.
        fd, name = tempfile.mkstemp(dir=dest.parent, prefix=".recovery-")
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
            os.link(name, dest)
            copied.append(relative)
        finally:
            os.unlink(name)
    return copied


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Trusted attempt_001 directory, containing raw/")
    parser.add_argument("--repo", type=Path, default=resource_root())
    parser.add_argument("--device", required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        files = recover(args.source, args.repo, args.device, args.seed)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Recovery failed: {exc}\n")
    print(f"Verified {args.device}, seed {args.seed}; copied {len(files)} file(s). No models were loaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
