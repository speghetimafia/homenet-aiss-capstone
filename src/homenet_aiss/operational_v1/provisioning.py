"""Fail-closed provisioning and verification for LIVE_OPERATIONAL_V1 models."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_FEATURE_SCHEMA
from homenet_aiss.operational_v1.detector import OPERATIONAL_MODEL_SCHEMA, OperationalDetector


class ModelProvisioningError(RuntimeError):
    """Raised when an operational artifact cannot be trusted or loaded."""


@dataclass(frozen=True)
class VerifiedOperationalModel:
    detector: OperationalDetector
    artifact_path: Path
    manifest_path: Path | None
    artifact_sha256: str
    manifest: dict[str, Any]


def _digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _load_manifest(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ModelProvisioningError(f"model manifest is unreadable: {path}") from exc
    if not isinstance(value, dict):
        raise ModelProvisioningError("model manifest must be a JSON object")
    return value


def verify_and_load_model(
    artifact_path: Path | str,
    *,
    manifest_path: Path | str | None = None,
    expected_sha256: str | None = None,
) -> VerifiedOperationalModel:
    """Verify digest/schema/provenance before deserializing a model artifact."""
    artifact = Path(artifact_path).expanduser().resolve()
    if not artifact.is_file() or artifact.stat().st_size <= 0:
        raise ModelProvisioningError(f"operational model artifact is missing: {artifact}")
    actual_digest = _digest(artifact)
    if expected_sha256 is not None and actual_digest != expected_sha256:
        raise ModelProvisioningError("operational model artifact digest mismatch")

    manifest_file = Path(manifest_path).expanduser().resolve() if manifest_path else None
    external = _load_manifest(manifest_file) if manifest_file else None
    if external is not None and external.get("artifact_sha256") not in {None, actual_digest}:
        raise ModelProvisioningError("operational manifest artifact digest mismatch")
    try:
        detector = OperationalDetector.load(artifact)
    except Exception as exc:
        raise ModelProvisioningError(f"operational model load failed: {exc}") from exc
    manifest = detector.manifest()
    required = {
        "model_schema": OPERATIONAL_MODEL_SCHEMA,
        "feature_schema": OPERATIONAL_FEATURE_SCHEMA,
        "feature_names": list(FEATURE_NAMES),
    }
    for key, expected in required.items():
        if manifest.get(key) != expected:
            raise ModelProvisioningError(f"operational model {key} mismatch")
        if external is not None and external.get(key) != expected:
            raise ModelProvisioningError(f"operational manifest {key} mismatch")
    if not detector.ready or not manifest.get("training_provenance"):
        raise ModelProvisioningError("operational model is not ready or lacks provenance")
    if external is not None:
        for key in ("model_version", "random_state", "threshold", "training_provenance"):
            if key in external and external[key] != manifest.get(key):
                raise ModelProvisioningError(f"operational manifest {key} mismatch")
    return VerifiedOperationalModel(detector, artifact, manifest_file, actual_digest, manifest)

