"""Governed demonstration fixture loader with cryptographic integrity validation."""

from __future__ import annotations

from homenet_aiss.core.resource_root import resource_root

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List

import pandas as pd

from homenet_aiss.data.schema_verifier import SchemaVerifier


@dataclass(frozen=True)
class DemoFixture:
    """Validated in-memory demonstration fixture descriptor and data."""

    fixture_id: str
    role: str
    scientific_evidence_role: str
    device: str
    row_count: int
    feature_count: int
    csv_filename: str
    csv_sha256: str
    schema_header_sha256: str
    df: pd.DataFrame

    def get_row(self, row_index: int) -> list[float]:
        """Returns canonical 115-float feature list for the given row index."""
        if not (0 <= row_index < self.row_count):
            raise ValueError(f"row_index {row_index} out of bounds (0-{self.row_count - 1})")
        return self.df.iloc[row_index].tolist()


class DemoFixtureLoader:
    """Loads and verifies the authoritative demonstration fixture and manifest."""

    def __init__(self, fixture_dir: Path | str | None = None) -> None:
        if fixture_dir is None:
            self.fixture_dir = resource_root() / "fixtures" / "demo"
        else:
            self.fixture_dir = Path(fixture_dir).resolve()

    def load(self) -> DemoFixture:
        """Loads and verifies manifest and CSV integrity fail-closed."""
        manifest_path = self.fixture_dir / "fixture-manifest.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Fixture manifest not found at '{manifest_path}'")

        try:
            manifest_bytes = manifest_path.read_bytes()
            if hashlib.sha256(manifest_bytes).hexdigest() != "88c4dd87762af8aa19a7a2f5f63ce683390b480723096c39cab60ddd726f7fab":
                raise ValueError("Demo fixture manifest SHA-256 mismatch")
            manifest = json.loads(manifest_bytes)
        except Exception as err:
            raise ValueError(f"Failed to parse fixture manifest JSON: {err}") from err

        # 1. Verify manifest metadata invariants
        fixture_id = manifest.get("fixture_id")
        if not fixture_id:
            raise ValueError("Fixture manifest missing 'fixture_id'")

        role = manifest.get("role")
        if role != "DEMO_ONLY":
            raise ValueError(f"Fixture manifest role must be 'DEMO_ONLY', got {role!r}")

        sci_role = manifest.get("scientific_evidence_role")
        if sci_role != "NOT_NEW_SCIENTIFIC_EVIDENCE":
            raise ValueError(
                f"Fixture manifest scientific_evidence_role must be 'NOT_NEW_SCIENTIFIC_EVIDENCE', got {sci_role!r}"
            )

        device = manifest.get("device")
        if device != "Danmini_Doorbell":
            raise ValueError(f"Built-in demo fixture device must be 'Danmini_Doorbell', got {device!r}")

        row_count = manifest.get("row_count")
        if row_count != 10:
            raise ValueError(f"Built-in demo fixture row_count must be 10, got {row_count!r}")

        feature_count = manifest.get("feature_count")
        if feature_count != 115:
            raise ValueError(f"Fixture feature_count must be 115, got {feature_count!r}")

        exp_schema_hash = manifest.get("schema_header_sha256")
        if exp_schema_hash != SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256:
            raise ValueError(
                f"Manifest schema hash mismatch: expected '{SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256}', got '{exp_schema_hash}'"
            )

        csv_filename = manifest.get("csv_filename", "danmini_validation_sample_10.csv")
        csv_path = self.fixture_dir / csv_filename
        if not csv_path.is_file():
            raise FileNotFoundError(f"Fixture CSV file not found at '{csv_path}'")

        # 2. Verify CSV file SHA-256
        csv_bytes = csv_path.read_bytes()
        actual_csv_sha = hashlib.sha256(csv_bytes).hexdigest()
        expected_csv_sha = manifest.get("csv_sha256")
        if actual_csv_sha != expected_csv_sha:
            raise ValueError(
                f"CSV SHA-256 digest mismatch: expected '{expected_csv_sha}', got '{actual_csv_sha}'"
            )

        # 3. Verify DataFrame shape and exact column ordering
        df = pd.read_csv(csv_path)
        if len(df) != row_count:
            raise ValueError(f"CSV row count mismatch: manifest says {row_count}, actual is {len(df)}")

        valid_schema, schema_err = SchemaVerifier.validate_columns(list(df.columns))
        if not valid_schema:
            raise ValueError(f"CSV column schema mismatch: {schema_err}")

        return DemoFixture(
            fixture_id=fixture_id,
            role=role,
            scientific_evidence_role=sci_role,
            device=device,
            row_count=row_count,
            feature_count=feature_count,
            csv_filename=csv_filename,
            csv_sha256=actual_csv_sha,
            schema_header_sha256=exp_schema_hash,
            df=df,
        )
