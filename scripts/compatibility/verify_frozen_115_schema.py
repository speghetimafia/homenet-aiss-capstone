#!/usr/bin/env python3
"""Script to verify frozen 115-feature N-BaIoT schema against governed contracts."""

from __future__ import annotations

import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier


def verify_schema() -> int:
    loader = GovernedContractLoader(REPO_ROOT)
    features = loader.get_115_feature_names()
    expected_digest = loader.get_frozen_schema_digest()

    print(f"============================================================")
    print(f" HomeNet-AiSS Frozen 115-Feature Schema Verification")
    print(f"============================================================")
    print(f" Total Features:         {len(features)}")
    print(f" Governed Header Digest: {expected_digest}")

    if len(features) != 115:
        print(f"[FAIL] Expected exactly 115 features, found {len(features)}", file=sys.stderr)
        return 1

    valid, err = SchemaVerifier.validate_columns(features)
    if not valid:
        print(f"[FAIL] SchemaVerifier rejected column list: {err}", file=sys.stderr)
        return 1

    manifest_path = REPO_ROOT / "research" / "compatibility" / "b6a-frozen-feature-manifest.json"
    if not manifest_path.is_file():
        print(f"[FAIL] Manifest not found at {manifest_path}", file=sys.stderr)
        return 1

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    if manifest.get("schema_header_sha256") != expected_digest:
        print(
            f"[FAIL] Manifest schema_header_sha256 mismatch: {manifest.get('schema_header_sha256')} vs {expected_digest}",
            file=sys.stderr,
        )
        return 1

    manifest_feature_names = [feat["name"] for feat in manifest.get("features", [])]
    if manifest_feature_names != features:
        print("[FAIL] Manifest feature names do not match GovernedContractLoader ordering.", file=sys.stderr)
        return 1

    # Check family counts
    family_counts: dict[str, int] = {}
    for feat in manifest.get("features", []):
        fam = feat["family"]
        family_counts[fam] = family_counts.get(fam, 0) + 1

    expected_counts = {"MI_dir": 15, "H": 15, "HH": 35, "HH_jit": 15, "HpHp": 35}
    if family_counts != expected_counts:
        print(f"[FAIL] Feature family count mismatch: {family_counts} vs {expected_counts}", file=sys.stderr)
        return 1

    print(f" Feature Family Breakdown:")
    for fam, cnt in family_counts.items():
        print(f"   - {fam:10s}: {cnt} features")

    print("[SUCCESS] All 115 frozen feature names, ordering, and schema contracts verified.")
    return 0


if __name__ == "__main__":
    sys.exit(verify_schema())
