"""Representative BENIGN_VALIDATION workload generator and manifest serializer for RQ1 resource benchmarking."""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import SplitIntegrityError, WorkloadIntegrityError
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager


class RepresentativeWorkloadGenerator:
    """Generates deterministic BENIGN_VALIDATION raw and preprocessed workload fixtures for all 9 devices."""

    WORKLOAD_ID: str = "WORKLOAD-RQ1-BENIGN-VAL-111183-V1"
    GENERATOR_VERSION: str = "1.0.0"

    GOVERNED_VALIDATION_COUNTS: dict[str, int] = {
        "Danmini_Doorbell": 9909,
        "Ecobee_Thermostat": 2622,
        "Ennio_Doorbell": 7820,
        "Philips_B120N10_Baby_Monitor": 35048,
        "Provision_PT_737E_Security_Camera": 12430,
        "Provision_PT_838_Security_Camera": 19702,
        "Samsung_SNH_1011_N_Webcam": 10430,
        "SimpleHome_XCS7_1002_WHT_Security_Camera": 9317,
        "SimpleHome_XCS7_1003_WHT_Security_Camera": 3905,
    }
    GOVERNED_TOTAL_VALIDATION_ROWS: int = 111183

    def __init__(
        self,
        resolver: DatasetResolver | None = None,
        output_dir: Path | str | None = None,
        freeze_manifest_path: Path | str | None = None,
        repo_root: Path | str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.resolver = resolver or DatasetResolver(repo_root=self.repo_root)
        self.contract_loader = GovernedContractLoader(repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)

        if output_dir is None:
            self.output_dir = self.repo_root / "research" / "workloads" / "rq1-resource"
        else:
            self.output_dir = Path(output_dir).resolve()

        if freeze_manifest_path is None:
            self.freeze_manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        else:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    @classmethod
    def compute_semantic_content_sha256(
        cls,
        device: str,
        source_partition: str,
        row_start_offset: int,
        row_end_offset: int,
        features: np.ndarray,
        fixture_layer: str,
    ) -> str:
        """Computes a deterministic canonical cryptographic SHA-256 over canonical little-endian float32 array bytes."""
        canonical_arr = np.asarray(features, dtype="<f4", order="C")
        h = hashlib.sha256()

        header = (
            f"WORKLOAD:{cls.WORKLOAD_ID}|"
            f"VERSION:{cls.GENERATOR_VERSION}|"
            f"DEVICE:{device}|"
            f"PARTITION:{source_partition}|"
            f"LAYER:{fixture_layer}|"
            f"START:{row_start_offset}|"
            f"END:{row_end_offset}|"
            f"SHAPE:{canonical_arr.shape}|"
            f"DTYPE:<f4\n"
        )
        h.update(header.encode("utf-8"))
        h.update(canonical_arr.tobytes())
        return h.hexdigest()

    def generate_and_serialize_fixtures(
        self,
        base_artifacts_dir: Path | str = "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
    ) -> dict[str, Any]:
        """Generates raw and preprocessed validation fixtures for all 9 devices, asserting exact row counts."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        base_artifacts_p = Path(base_artifacts_dir).resolve()

        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            freeze_manifest = json.load(f)

        devices = list(self.GOVERNED_VALIDATION_COUNTS.keys())
        device_fixtures_meta: dict[str, Any] = {}
        total_rows_generated = 0

        for dev in devices:
            # 1. Load exact BENIGN_VALIDATION partition via SplitManager
            val_df = self.split_manager.load_benign_partition(dev, PartitionRole.BENIGN_VALIDATION)
            row_count = len(val_df)
            expected_count = self.GOVERNED_VALIDATION_COUNTS[dev]

            if row_count != expected_count:
                raise SplitIntegrityError(
                    f"Validation row count mismatch for {dev}: expected {expected_count}, observed {row_count}"
                )

            total_rows_generated += row_count

            # Load frozen preprocessor
            preproc_rel = freeze_manifest["devices"][dev]["preprocessor"]["relative_path"]
            preproc_p = base_artifacts_p / preproc_rel
            preprocessor = TrackAPreprocessor.load(preproc_p)

            # Raw feature array (115 columns, explicitly little-endian float32)
            raw_matrix = np.asarray(val_df.to_numpy(dtype=np.float32), dtype="<f4", order="C")
            if raw_matrix.shape[1] != 115:
                raise WorkloadIntegrityError(f"Expected 115 features for {dev}, got {raw_matrix.shape[1]}")

            # Preprocessed feature array (explicitly little-endian float32)
            scaled_matrix = np.asarray(preprocessor.transform(val_df), dtype="<f4", order="C")

            # Partition range metadata
            benign_csv_path = self.resolver.get_benign_csv_path(dev)
            with open(benign_csv_path, "r", encoding="utf-8") as benign_stream:
                total_benign_rows = sum(1 for _ in benign_stream) - 1
            ranges = SplitManager.compute_partition_ranges(total_benign_rows)
            t_start, t_end = ranges[PartitionRole.BENIGN_TRAIN.value]
            v_start, v_end = ranges[PartitionRole.BENIGN_VALIDATION.value]
            ft_start, ft_end = ranges[PartitionRole.BENIGN_FINAL_TEST.value]

            # Compute deterministic canonical semantic content hashes
            raw_semantic_sha = self.compute_semantic_content_sha256(
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=v_start,
                row_end_offset=v_end,
                features=raw_matrix,
                fixture_layer="RAW",
            )
            preproc_semantic_sha = self.compute_semantic_content_sha256(
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=v_start,
                row_end_offset=v_end,
                features=scaled_matrix,
                fixture_layer="PREPROCESSED",
            )

            # Serialize raw fixture
            raw_file = self.output_dir / f"workload_raw_{dev}.npz"
            np.savez_compressed(
                raw_file,
                device=dev,
                source_partition="BENIGN_VALIDATION",
                fixture_layer="RAW",
                semantic_content_sha256=raw_semantic_sha,
                row_start_offset=v_start,
                row_end_offset=v_end,
                row_count=row_count,
                feature_count=115,
                features=raw_matrix,
            )
            raw_file_sha = self.compute_sha256(raw_file)

            # Serialize preprocessed fixture
            scaled_file = self.output_dir / f"workload_preprocessed_{dev}.npz"
            np.savez_compressed(
                scaled_file,
                device=dev,
                source_partition="BENIGN_VALIDATION",
                fixture_layer="PREPROCESSED",
                semantic_content_sha256=preproc_semantic_sha,
                row_start_offset=v_start,
                row_end_offset=v_end,
                row_count=row_count,
                feature_count=115,
                features=scaled_matrix,
            )
            scaled_file_sha = self.compute_sha256(scaled_file)

            device_fixtures_meta[dev] = {
                "device": dev,
                "total_benign_rows": total_benign_rows,
                "train_range": [t_start, t_end],
                "validation_range": [v_start, v_end],
                "final_test_range": [ft_start, ft_end],
                "validation_row_count": row_count,
                "feature_count": 115,
                "raw_fixture_path": str(raw_file.name),
                "raw_semantic_sha256": raw_semantic_sha,
                "raw_file_sha256": raw_file_sha,
                "preprocessed_fixture_path": str(scaled_file.name),
                "preprocessed_semantic_sha256": preproc_semantic_sha,
                "preprocessed_file_sha256": scaled_file_sha,
                "frozen_preprocessor_sha256": freeze_manifest["devices"][dev]["preprocessor"]["sha256"],
            }

        if total_rows_generated != self.GOVERNED_TOTAL_VALIDATION_ROWS:
            raise SplitIntegrityError(
                f"Total validation rows mismatch: expected {self.GOVERNED_TOTAL_VALIDATION_ROWS}, got {total_rows_generated}"
            )

        split_contract_p = self.repo_root / "research" / "contracts" / "split-leakage-contract.json"
        split_contract_sha = self.compute_sha256(split_contract_p)
        freeze_manifest_sha = self.compute_sha256(self.freeze_manifest_path)

        manifest_data = {
            "workload_id": self.WORKLOAD_ID,
            "generator_version": self.GENERATOR_VERSION,
            "dataset_id": "DS-NBAIOT-UCI-2018",
            "governed_source_zip_sha256": self.contract_loader.get_source_zip_sha256(),
            "schema_header_sha256": self.contract_loader.get_frozen_schema_digest(),
            "split_contract_sha256": split_contract_sha,
            "freeze_manifest_sha256": freeze_manifest_sha,
            "source_partition": "BENIGN_VALIDATION",
            "total_devices": len(devices),
            "total_validation_rows": total_rows_generated,
            "final_test_rows_accessed": 0,
            "feature_count": 115,
            "dtype": "<f4",
            "device_fixtures": device_fixtures_meta,
        }

        manifest_file = self.output_dir / "workload-manifest.json"
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(manifest_data, f, indent=2)

        master_sha = self.compute_sha256(manifest_file)

        return {
            "manifest_file": str(manifest_file),
            "master_workload_manifest_sha256": master_sha,
            "total_rows_generated": total_rows_generated,
            "device_fixtures": device_fixtures_meta,
        }

    def validate_workload(self) -> dict[str, Any]:
        """Validates all 18 fixture files on disk against manifest metadata, checking both semantic and file hashes."""
        manifest_file = self.output_dir / "workload-manifest.json"
        if not manifest_file.is_file():
            raise WorkloadIntegrityError(f"Workload manifest not found: {manifest_file}")

        with open(manifest_file, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        if manifest.get("total_validation_rows") != self.GOVERNED_TOTAL_VALIDATION_ROWS:
            raise WorkloadIntegrityError(f"Manifest total rows mismatch: {manifest.get('total_validation_rows')}")

        if manifest.get("final_test_rows_accessed") != 0:
            raise WorkloadIntegrityError("Manifest indicates non-zero final test rows accessed.")

        device_fixtures = manifest.get("device_fixtures", {})
        if len(device_fixtures) != 9:
            raise WorkloadIntegrityError(f"Expected 9 device fixtures in manifest, found {len(device_fixtures)}")

        semantic_verified_count = 0
        file_hash_verified_count = 0
        total_rows_verified = 0

        for dev, info in device_fixtures.items():
            exp_count = self.GOVERNED_VALIDATION_COUNTS[dev]
            raw_path = self.output_dir / info["raw_fixture_path"]
            preproc_path = self.output_dir / info["preprocessed_fixture_path"]

            if not raw_path.is_file() or not preproc_path.is_file():
                raise WorkloadIntegrityError(f"Missing workload fixture file for {dev}")

            # 1. Verify exact file SHA on disk
            raw_file_sha_actual = self.compute_sha256(raw_path)
            if raw_file_sha_actual != info["raw_file_sha256"]:
                raise WorkloadIntegrityError(f"Raw file SHA mismatch for {dev}: expected {info['raw_file_sha256']}, got {raw_file_sha_actual}")
            file_hash_verified_count += 1

            preproc_file_sha_actual = self.compute_sha256(preproc_path)
            if preproc_file_sha_actual != info["preprocessed_file_sha256"]:
                raise WorkloadIntegrityError(f"Preprocessed file SHA mismatch for {dev}: expected {info['preprocessed_file_sha256']}, got {preproc_file_sha_actual}")
            file_hash_verified_count += 1

            # 2. Verify raw fixture array and semantic content SHA
            raw_npz = np.load(raw_path)
            raw_arr = raw_npz["features"]
            if raw_arr.shape != (exp_count, 115):
                raise WorkloadIntegrityError(f"Raw shape mismatch for {dev}: expected ({exp_count}, 115), got {raw_arr.shape}")

            raw_sem_actual = self.compute_semantic_content_sha256(
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=info["validation_range"][0],
                row_end_offset=info["validation_range"][1],
                features=raw_arr,
                fixture_layer="RAW",
            )
            if raw_sem_actual != info["raw_semantic_sha256"]:
                raise WorkloadIntegrityError(f"Raw semantic SHA mismatch for {dev}: expected {info['raw_semantic_sha256']}, got {raw_sem_actual}")
            semantic_verified_count += 1

            # 3. Verify preprocessed fixture array and semantic content SHA
            prep_npz = np.load(preproc_path)
            prep_arr = prep_npz["features"]
            if prep_arr.shape != (exp_count, 115):
                raise WorkloadIntegrityError(f"Preprocessed shape mismatch for {dev}: expected ({exp_count}, 115), got {prep_arr.shape}")

            prep_sem_actual = self.compute_semantic_content_sha256(
                device=dev,
                source_partition="BENIGN_VALIDATION",
                row_start_offset=info["validation_range"][0],
                row_end_offset=info["validation_range"][1],
                features=prep_arr,
                fixture_layer="PREPROCESSED",
            )
            if prep_sem_actual != info["preprocessed_semantic_sha256"]:
                raise WorkloadIntegrityError(f"Preprocessed semantic SHA mismatch for {dev}: expected {info['preprocessed_semantic_sha256']}, got {prep_sem_actual}")
            semantic_verified_count += 1

            total_rows_verified += exp_count

        return {
            "verified": True,
            "semantic_fixtures_verified": semantic_verified_count,
            "file_hashes_verified": file_hash_verified_count,
            "total_validation_rows_verified": total_rows_verified,
            "final_test_rows_accessed": 0,
        }
