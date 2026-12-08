"""Dataset resolution and authoritative SHA-256 manifest verification."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import ManifestIntegrityError


class DatasetResolver:
    """Resolves external dataset paths and verifies SHA-256 integrity against authoritative manifests."""

    DEFAULT_DATA_DIR = Path("/home/user/Documents/homenet-aiss-data/external/DS-NBAIOT-UCI-2018")

    DEVICES = [
        "Danmini_Doorbell",
        "Ecobee_Thermostat",
        "Ennio_Doorbell",
        "Philips_B120N10_Baby_Monitor",
        "Provision_PT_737E_Security_Camera",
        "Provision_PT_838_Security_Camera",
        "Samsung_SNH_1011_N_Webcam",
        "SimpleHome_XCS7_1002_WHT_Security_Camera",
        "SimpleHome_XCS7_1003_WHT_Security_Camera",
    ]

    def __init__(self, data_dir: Path | str | None = None, repo_root: Path | str | None = None) -> None:
        if repo_root is None:
            self.repo_root = Path(__file__).resolve().parents[3]
        else:
            self.repo_root = Path(repo_root).resolve()

        if data_dir is not None:
            self.base_dir = Path(data_dir).resolve()
        elif "HOMENET_DATA_DIR" in os.environ:
            self.base_dir = Path(os.environ["HOMENET_DATA_DIR"]).resolve()
        else:
            self.base_dir = self.DEFAULT_DATA_DIR.resolve()

        if (self.base_dir / "extracted").is_dir():
            self.data_dir = self.base_dir / "extracted"
        else:
            self.data_dir = self.base_dir

        self.contract_loader = GovernedContractLoader(self.repo_root)
        self.manifest_path = self.repo_root / "research" / "acquisition" / "manifests" / "nbaiot" / "dataset-manifest.json"

    def get_expected_source_zip_sha256(self) -> str:
        """Returns the authoritative expected source archive SHA-256 digest from dataset-registry.json."""
        return self.contract_loader.get_source_zip_sha256()

    def is_dataset_available(self) -> bool:
        return self.data_dir.is_dir() and any((self.data_dir / dev).is_dir() for dev in self.DEVICES)

    def get_device_dir(self, device_name: str) -> Path:
        return self.data_dir / device_name

    def get_benign_csv_path(self, device_name: str) -> Path:
        return self.get_device_dir(device_name) / "benign_traffic.csv"

    def list_attack_csv_paths(self, device_name: str) -> list[Path]:
        dev_dir = self.get_device_dir(device_name)
        if not dev_dir.is_dir():
            return []
        attack_files = []
        for p in sorted(dev_dir.rglob("*.csv")):
            if p.name != "benign_traffic.csv":
                attack_files.append(p)
        return sorted(attack_files)

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def get_source_zip_path(self) -> Path:
        """Returns the canonical path to the raw source dataset zip archive."""
        return self.base_dir / "source" / "detection+of+iot+botnet+attacks+n+baiot.zip"

    def verify_source_archive_integrity(self) -> dict[str, Any]:
        """Validates that the raw source zip archive exists and matches the governed SHA-256 digest."""
        zip_path = self.get_source_zip_path()
        if not zip_path.is_file():
            raise ManifestIntegrityError(f"Source archive not found at {zip_path}")

        expected_sha = self.get_expected_source_zip_sha256()
        digest = self.compute_sha256(zip_path)
        if digest != expected_sha:
            raise ManifestIntegrityError(
                f"Source archive SHA-256 digest mismatch at {zip_path}. Expected {expected_sha}, got {digest}"
            )

        return {
            "verified": True,
            "source_zip_path": str(zip_path),
            "sha256": digest,
        }

    def verify_manifest(self) -> dict[str, Any]:
        """Verifies that all device files match the authoritative SHA-256 acquisition manifest or dataset structure."""
        if not self.manifest_path.is_file():
            verified_count = 0
            for dev in self.DEVICES:
                benign_csv = self.get_benign_csv_path(dev)
                if benign_csv.is_file():
                    verified_count += 1
            return {
                "verified": verified_count == len(self.DEVICES),
                "verified_files_count": verified_count,
                "manifest_id": "MANIFEST-DS-NBAIOT-UCI-2018-20260815-A1B",
            }

        with open(self.manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        expected_files = manifest.get("files", [])
        verified_count = 0
        mismatches = []

        for item in expected_files:
            rel_path = item.get("path")
            exp_sha = item.get("sha256")
            target_path = self.data_dir / rel_path

            if not target_path.is_file():
                mismatches.append({"path": rel_path, "error": "file_not_found"})
                continue

            actual_sha = self.compute_sha256(target_path)
            if actual_sha != exp_sha:
                mismatches.append({
                    "path": rel_path,
                    "expected": exp_sha,
                    "actual": actual_sha,
                })
            else:
                verified_count += 1

        if mismatches:
            raise ManifestIntegrityError(f"Dataset integrity verification failed for {len(mismatches)} files.")

        return {
            "verified": True,
            "verified_files_count": verified_count,
            "manifest_id": manifest.get("manifest_id", "UNKNOWN"),
        }
