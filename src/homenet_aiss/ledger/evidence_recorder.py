"""Append-only evidence recorder with collision prevention and provenance tracking."""

from __future__ import annotations

import datetime
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig
from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, ProvenanceIntegrityError
from homenet_aiss.core.provenance import ProvenanceTracker


class EvidenceRecorder:
    """Manages immutable, append-only experiment attempt directories and evidence manifests."""

    DEFAULT_OUTPUT_ROOT = Path("experiments/track_a")

    def __init__(self, output_root: Path | str | None = None, repo_root: Path | str | None = None) -> None:
        if output_root is not None:
            self.output_root = Path(output_root).resolve()
        else:
            self.output_root = (Path(repo_root or Path(__file__).resolve().parents[3]) / self.DEFAULT_OUTPUT_ROOT).resolve()
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.provenance_tracker = ProvenanceTracker(self.repo_root)

    def generate_experiment_id(self, date_str: str | None = None, sequence_num: int = 1) -> str:
        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        return f"HN-AISS-P1A-{date_str}-{sequence_num:03d}"

    def get_attempt_dir(self, experiment_id: str, attempt_num: int) -> Path:
        return self.output_root / experiment_id / f"attempt_{attempt_num:03d}"

    def _compute_active_contract_hashes(self) -> dict[str, str]:
        contracts_dir = self.repo_root / "research" / "contracts"
        hashes = {}
        if contracts_dir.is_dir():
            for p in sorted(contracts_dir.glob("*.json")):
                h = hashlib.sha256()
                with open(p, "rb") as f:
                    while chunk := f.read(65536):
                        h.update(chunk)
                hashes[p.name] = h.hexdigest()
        return hashes

    def create_attempt(
        self,
        experiment_id: str,
        attempt_num: int,
        config: ExperimentConfig | None = None,
    ) -> dict[str, Any]:
        """Creates a new unique attempt directory. Refuses execution if formal mode has dirty working tree."""
        cfg = config or ExperimentConfig.from_governed_contracts(self.repo_root)
        attempt_dir = self.get_attempt_dir(experiment_id, attempt_num)
        if attempt_dir.exists():
            raise EvidenceOverwriteBlockedError(
                f"Attempt directory already exists: {attempt_dir}. Overwriting existing evidence is prohibited."
            )

        provenance_info = self.provenance_tracker.capture_provenance()

        # Hardening rule: formal evaluation mode requires clean Git working tree
        if cfg.execution_mode == ExecutionMode.FINAL_EVALUATION:
            if not provenance_info.get("git_working_tree_clean", False):
                raise ProvenanceIntegrityError(
                    "Formal FINAL_EVALUATION execution requires a clean Git working tree. Uncommitted changes detected."
                )

        raw_dir = attempt_dir / "raw"
        derived_dir = attempt_dir / "derived"
        raw_dir.mkdir(parents=True, exist_ok=False)
        derived_dir.mkdir(parents=True, exist_ok=False)

        start_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        active_contract_hashes = self._compute_active_contract_hashes()

        attempt_metadata = {
            "experiment_id": experiment_id,
            "attempt_id": f"attempt_{attempt_num:03d}",
            "status": "RUNNING",
            "start_utc": start_utc,
            "config_hash": cfg.compute_config_hash(),
            "config": cfg.to_dict(),
            "active_contract_hashes": active_contract_hashes,
            "provenance": provenance_info,
            "raw_dir": str(raw_dir),
            "derived_dir": str(derived_dir),
        }

        manifest_path = attempt_dir / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(attempt_metadata, f, indent=2)

        return {
            "attempt_dir": attempt_dir,
            "raw_dir": raw_dir,
            "derived_dir": derived_dir,
            "manifest_path": manifest_path,
            "metadata": attempt_metadata,
        }

    def record_attempt_completion(
        self,
        attempt_dir: Path,
        status: str = "COMPLETED",
        derived_metrics: dict[str, Any] | None = None,
        error_info: str | None = None,
    ) -> Path:
        """Finalizes attempt manifest with completion timestamp, status, and comprehensive checksums across raw and derived artifacts."""
        manifest_path = attempt_dir / "manifest.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found for attempt at {attempt_dir}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        manifest["status"] = status
        manifest["end_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        if derived_metrics is not None:
            manifest["derived_metrics"] = derived_metrics
        if error_info is not None:
            manifest["error_info"] = error_info

        # Compute checksums across all generated raw and derived files
        raw_checksums = {}
        derived_checksums = {}
        all_artifact_checksums = {}

        raw_dir = attempt_dir / "raw"
        if raw_dir.is_dir():
            for p in sorted(raw_dir.rglob("*")):
                if p.is_file():
                    h = hashlib.sha256()
                    with open(p, "rb") as f:
                        while chunk := f.read(65536):
                            h.update(chunk)
                    rel_p = str(p.relative_to(attempt_dir))
                    digest = h.hexdigest()
                    raw_checksums[rel_p] = digest
                    all_artifact_checksums[rel_p] = digest

        derived_dir = attempt_dir / "derived"
        if derived_dir.is_dir():
            for p in sorted(derived_dir.rglob("*")):
                if p.is_file():
                    h = hashlib.sha256()
                    with open(p, "rb") as f:
                        while chunk := f.read(65536):
                            h.update(chunk)
                    rel_p = str(p.relative_to(attempt_dir))
                    digest = h.hexdigest()
                    derived_checksums[rel_p] = digest
                    all_artifact_checksums[rel_p] = digest

        manifest["raw_checksums"] = raw_checksums
        manifest["derived_checksums"] = derived_checksums
        manifest["artifact_checksums"] = all_artifact_checksums

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)

        return manifest_path
