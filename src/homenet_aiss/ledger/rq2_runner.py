"""Development-Validation Integration Runner for RQ2 Policy Evaluation.

Invariants:
1. Operates strictly in DEVELOPMENT_VALIDATION mode over BENIGN_VALIDATION data.
2. Refuses and fails closed if BENIGN_FINAL_TEST or ATTACK_FINAL_TEST are requested.
3. Cryptographically verifies RQ2 research contract SHA, freeze ID, and amendment ID before data access.
4. Cryptographically verifies frozen Track A preprocessor, IF, and AE artifacts (zero fitting/tuning).
5. Processes all 5 governed AE seeds [42, 1337, 2026, 7, 99] across all 9 devices.
6. Evaluates detector signals once per row/seed and reuses them across both controlled contexts.
7. Streams chunks into PolicyMetricsAccumulator and writes append-only raw shards via RQ2EvidenceLedger.
8. Distinguishes DEVELOPMENT_ENGINEERING_METRIC from formal research outcomes (RQ2_RESULTS = UNKNOWN).
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Final, Iterator, Sequence
import numpy as np
import pandas as pd

from homenet_aiss.benchmarking.policy_latency import (
    PolicyLatencyBenchmarkResult,
    PolicyLatencyBenchmarkRunner,
)
from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    ContractParityError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    SplitIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.data.split_manager import SplitManager, FROZEN_BENIGN_COUNTS
from homenet_aiss.evaluation.detector_adapter import (
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
    DetectorSignalAdapter,
    DetectorSignals,
)
from homenet_aiss.evaluation.policy_metrics import (
    HierarchicalMetricsSummary,
    PolicyMetricsAccumulator,
)
from homenet_aiss.evaluation.resampling import (
    FORMAL_BLOCK_LENGTH_L,
    FORMAL_BOOTSTRAP_REPLICATES_B,
    MASTER_RNG_SEED,
    FORMAL_QUANTILE_METHOD,
    AttackClusterBootstrapResult,
    BenignMBBResult,
    MatchedNullTestResult,
    run_attack_cluster_bootstrap,
    run_benign_moving_block_bootstrap,
    run_matched_null_test_ucr,
)
from homenet_aiss.evaluation.row_evaluator import (
    MatchedRowEvaluator,
    MatchedRowEvaluation,
)
from homenet_aiss.ledger.rq2_evidence_ledger import (
    DEFAULT_CHUNK_SIZE,
    GOVERNED_AMENDMENT_ID,
    GOVERNED_CONTRACT_SHA256,
    GOVERNED_FREEZE_ID,
    RQ2_RAW_EVIDENCE_SCHEMA_VERSION,
    RQ2EvidenceLedger,
)

FROZEN_BENIGN_VALIDATION_COUNTS: Final[dict[str, int]] = {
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

TOTAL_BENIGN_VALIDATION_ROWS: Final[int] = 111183
EXPECTED_BENIGN_FINAL_TEST_ROWS: Final[int] = 111193
EXPECTED_ATTACK_FINAL_TEST_ROWS: Final[int] = 6506674
EXPECTED_TOTAL_FINAL_ROWS: Final[int] = 6617867


@dataclass(frozen=True)
class RQ2DevelopmentRunResult:
    """Immutable result metadata from a development-validation integration execution."""

    run_id: str
    attempt_dir: Path
    execution_mode: str
    contract_sha: str
    freeze_id: str
    amendment_id: str
    devices_processed: list[str]
    seeds_processed: list[int]
    total_source_rows_processed: int
    total_row_evaluations: int
    shards_written: int
    final_test_rows_accessed: int
    status: str
    hierarchical_metrics_summary: dict[str, Any]
    metric_classification: str = "DEVELOPMENT_ENGINEERING_METRIC"


@dataclass(frozen=True)
class RQ2FormalRunResult:
    """Immutable result metadata from a publication-grade formal RQ2 evaluation execution."""

    experiment_id: str
    attempt_num: int
    attempt_dir: Path
    execution_mode: str
    contract_sha: str
    freeze_id: str
    amendment_id: str
    devices_processed: list[str]
    seeds_processed: list[int]
    benign_source_rows_processed: int
    attack_source_rows_processed: int
    total_source_rows_processed: int
    matched_benign_evaluations: int
    matched_attack_evaluations: int
    total_policy_action_evaluations: int
    shards_written: int
    final_test_rows_accessed: int
    status: str
    hierarchical_metrics_summary: dict[str, Any]
    statistical_summary: dict[str, Any]
    policy_latency_summary: dict[str, Any]
    manifest_sha256: str
    classification: str = "FORMAL_RQ2_OUTCOME"


class RQ2Runner:
    """Orchestrates RQ2 policy evaluation pipeline execution from frozen artifacts."""

    def __init__(
        self,
        execution_mode: ExecutionMode = ExecutionMode.DEVELOPMENT_VALIDATION,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        base_artifacts_dir: Path | str | None = None,
        freeze_manifest_path: Path | str | None = None,
        repo_root: Path | str | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.execution_mode = execution_mode
        self.chunk_size = chunk_size
        self.data_dir = data_dir
        self.output_root = output_root

        if base_artifacts_dir is not None:
            self.base_artifacts_dir = Path(base_artifacts_dir).resolve()
        else:
            self.base_artifacts_dir = None

        if freeze_manifest_path is not None:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()
        else:
            self.freeze_manifest_path = (
                self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
            ).resolve()

        # Fail-closed guard: check execution mode authorization
        if self.execution_mode == ExecutionMode.FINAL_EVALUATION:
            self._verify_formal_authorization_gates()
        elif self.execution_mode != ExecutionMode.DEVELOPMENT_VALIDATION:
            raise FinalTestAccessBlockedError(
                f"Execution mode {self.execution_mode.value} is not recognized or permitted."
            )

        self.resolver = DatasetResolver(data_dir=self.data_dir, repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.execution_mode)
        self.ledger = RQ2EvidenceLedger(output_root=self.output_root, repo_root=self.repo_root)
        self.row_evaluator = MatchedRowEvaluator()

    def _verify_formal_authorization_gates(self) -> None:
        """Strictly verifies that implementation verification and human authorization gates are passed."""
        # 1. Implementation verification gate
        impl_gate_path = self.repo_root / "research" / "gates" / "rq2-implementation-verification.json"
        if not impl_gate_path.is_file():
            raise FinalTestAccessBlockedError(
                f"Implementation verification gate not found at {impl_gate_path}. Final-test access blocked."
            )
        with open(impl_gate_path, "r", encoding="utf-8") as f:
            impl_gate = json.load(f)
        if not impl_gate.get("rq2_implementation_verified", False):
            raise FinalTestAccessBlockedError(
                "RQ2 implementation verification is incomplete (rq2_implementation_verified != True). Final-test access blocked."
            )
        if impl_gate.get("contract_sha256") != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Implementation gate contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {impl_gate.get('contract_sha256')}"
            )

        # 2. Human authorization gate
        auth_gate_path = self.repo_root / "research" / "gates" / "rq2-final-execution-authorization.json"
        if not auth_gate_path.is_file():
            raise FinalTestAccessBlockedError(
                f"Human final-execution authorization gate not found at {auth_gate_path}. Final-test access blocked."
            )
        with open(auth_gate_path, "r", encoding="utf-8") as f:
            auth_gate = json.load(f)
        if auth_gate.get("status") != "HUMAN_APPROVED" or not auth_gate.get("authorization", False):
            raise FinalTestAccessBlockedError(
                f"Human final-execution authorization is false or pending approval (status={auth_gate.get('status')}). Final-test access blocked."
            )
        if auth_gate.get("final_test_access") != "AUTHORIZED_FOR_SINGLE_GOVERNED_ATTEMPT":
            raise FinalTestAccessBlockedError(
                f"final_test_access status is '{auth_gate.get('final_test_access')}', expected 'AUTHORIZED_FOR_SINGLE_GOVERNED_ATTEMPT'."
            )
        prereqs = auth_gate.get("prerequisites", {})
        if prereqs.get("rq2_contract_sha256") != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Authorization gate contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {prereqs.get('rq2_contract_sha256')}"
            )


    def _verify_contract_identity(self) -> None:
        """Verifies that research contracts and freeze manifests match governed identities."""
        contract_path = self.repo_root / "research" / "contracts" / "rq2-policy-evaluation-contract.json"
        if not contract_path.is_file():
            raise ContractParityError(f"RQ2 policy evaluation contract not found at {contract_path}")

        h = hashlib.sha256()
        with open(contract_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        actual_sha = h.hexdigest()

        if actual_sha != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {actual_sha}"
            )

        freeze_path = self.repo_root / "research" / "gates" / "rq2-contract-freeze.json"
        if not freeze_path.is_file():
            raise ContractParityError(f"RQ2 contract freeze gate not found at {freeze_path}")

        with open(freeze_path, "r", encoding="utf-8") as f:
            freeze_data = json.load(f)

        if freeze_data.get("freeze_id") != GOVERNED_FREEZE_ID:
            raise ContractParityError(
                f"Freeze ID mismatch: expected {GOVERNED_FREEZE_ID}, got {freeze_data.get('freeze_id')}"
            )
        if freeze_data.get("contract_sha256") != GOVERNED_CONTRACT_SHA256:
            raise ContractParityError(
                f"Freeze gate contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {freeze_data.get('contract_sha256')}"
            )
        if freeze_data.get("governed_amendment_id") != GOVERNED_AMENDMENT_ID:
            raise ContractParityError(
                f"Amendment ID mismatch: expected {GOVERNED_AMENDMENT_ID}, got {freeze_data.get('governed_amendment_id')}"
            )

    def _generate_dev_run_id(self, date_str: str | None = None, sequence_num: int = 1) -> str:
        """Generates a dedicated development integration run ID to preserve formal experiment ID namespace."""
        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        return f"DEV-RQ2-INTEGRATION-{date_str}-{sequence_num:03d}"

    def run_development_validation(
        self,
        devices: Sequence[str] | None = None,
        ae_seeds: Sequence[int] | None = None,
        max_rows_per_device: int | None = None,
        attempt_num: int = 1,
        date_str: str | None = None,
    ) -> RQ2DevelopmentRunResult:
        """Executes development-validation integration pipeline over BENIGN_VALIDATION data.

        Args:
            devices: Subset of devices to evaluate (defaults to all 9 GOVERNED_DEVICES).
            ae_seeds: Subset of seeds to evaluate (defaults to all 5 GOVERNED_AE_SEEDS).
            max_rows_per_device: Optional cap on rows per device for rapid integration testing.
            attempt_num: Attempt sequence number.
            date_str: Optional date string for run ID.

        Returns:
            RQ2DevelopmentRunResult with execution metadata and development metrics.
        """
        # 1. Contract verification
        self._verify_contract_identity()

        # 2. Scope & Target selection
        target_devices = list(devices or GOVERNED_DEVICES)
        target_seeds = list(ae_seeds or GOVERNED_AE_SEEDS)

        for dev in target_devices:
            if dev not in GOVERNED_DEVICES:
                raise ValueError(f"Unknown device {dev!r}. Must be in {GOVERNED_DEVICES}")
        for s in target_seeds:
            if s not in GOVERNED_AE_SEEDS:
                raise ValueError(f"Unapproved AE seed {s!r}. Must be in {GOVERNED_AE_SEEDS}")

        run_id = self._generate_dev_run_id(date_str=date_str, sequence_num=attempt_num)
        attempt_info = self.ledger.create_attempt(
            experiment_id=run_id,
            attempt_num=attempt_num,
            config={
                "execution_mode": self.execution_mode.value,
                "target_devices": target_devices,
                "target_seeds": target_seeds,
                "max_rows_per_device": max_rows_per_device,
                "chunk_size": self.chunk_size,
            },
        )
        attempt_dir = attempt_info["attempt_dir"]

        shards_written = 0
        total_source_rows = 0
        total_evaluations = 0
        accumulator = PolicyMetricsAccumulator(formal_mode=False)

        try:
            for dev_name in target_devices:
                # 3. Load Benign Validation partition
                val_df = self.split_manager.load_benign_partition(
                    device_name=dev_name,
                    role=PartitionRole.BENIGN_VALIDATION,
                )

                if max_rows_per_device is not None:
                    val_df = val_df.iloc[:max_rows_per_device].copy()

                n_rows = len(val_df)
                total_source_rows += n_rows
                source_file_id = f"{dev_name}_benign_validation.csv"

                # 4. Load verified preprocessor from adapter
                first_adapter = DetectorSignalAdapter(
                    device_name=dev_name,
                    ae_seed=target_seeds[0],
                    repo_root=self.repo_root,
                    base_artifacts_dir=self.base_artifacts_dir,
                )
                preproc = first_adapter.preprocessor
                if preproc is None:
                    raise ArtifactIntegrityError(f"Preprocessor missing from adapter for {dev_name}")
                x_val = preproc.transform(val_df)

                if x_val.shape[1] != 115:
                    raise ArtifactIntegrityError(f"Preprocessed features must have 115 columns, got {x_val.shape[1]}")

                # 5. Evaluate all requested AE seeds
                for seed in target_seeds:
                    # Instantiating adapter verifies artifact digests
                    adapter = (
                        first_adapter
                        if seed == target_seeds[0]
                        else DetectorSignalAdapter(
                            device_name=dev_name,
                            ae_seed=seed,
                            repo_root=self.repo_root,
                            base_artifacts_dir=self.base_artifacts_dir,
                            preprocessor=preproc,
                        )
                    )

                    # 6. Stream through chunks
                    for chunk_start in range(0, n_rows, self.chunk_size):
                        chunk_end = min(chunk_start + self.chunk_size, n_rows)
                        chunk_x = x_val[chunk_start:chunk_end]
                        chunk_indices = list(range(chunk_start, chunk_end))

                        # Evaluate detector signals
                        signals_list = adapter.evaluate_signals_batch(chunk_x, is_preprocessed=True)

                        chunk_evaluations: list[MatchedRowEvaluation] = []
                        for local_idx, signals in enumerate(signals_list):
                            src_idx = chunk_indices[local_idx]
                            row_eval = self.row_evaluator.evaluate_row(
                                device_name=dev_name,
                                source_file_id=source_file_id,
                                source_order_index=src_idx,
                                partition=PartitionRole.BENIGN_VALIDATION.value,
                                ground_truth=0,
                                attack_family=None,
                                attack_subtype=None,
                                signals=signals,
                            )
                            chunk_evaluations.append(row_eval)

                        # Accumulate metrics
                        accumulator.update_batch(chunk_evaluations)
                        total_evaluations += len(chunk_evaluations)

                        # Write raw shard
                        chunk_idx = chunk_start // self.chunk_size
                        self.ledger.write_raw_shard(
                            attempt_dir=attempt_dir,
                            partition=PartitionRole.BENIGN_VALIDATION.value,
                            device_name=dev_name,
                            ae_seed=seed,
                            chunk_index=chunk_idx,
                            evaluations=chunk_evaluations,
                        )
                        shards_written += 1

            # 7. Finalize derived metrics and manifests
            hierarchical_summary = accumulator.finalize()
            import dataclasses
            summary_dict = dataclasses.asdict(hierarchical_summary)
            summary_dict["classification"] = "DEVELOPMENT_ENGINEERING_METRIC"
            summary_dict["governance_notice"] = (
                "This metric summary was computed on BENIGN_VALIDATION during development integration. "
                "It is NOT a formal RQ2 research finding and must not be used to evaluate H2."
            )

            self.ledger.save_derived_hierarchical_summary(attempt_dir, summary_dict)
            self.ledger.mark_attempt_completed(attempt_dir, derived_summary=summary_dict)
            self.ledger.verify_attempt_integrity(attempt_dir)

        except Exception as e:
            # Mark attempt failed and preserve partial raw evidence
            self.ledger.mark_attempt_failed(attempt_dir, error_info=str(e))
            raise

        return RQ2DevelopmentRunResult(
            run_id=run_id,
            attempt_dir=attempt_dir,
            execution_mode=self.execution_mode.value,
            contract_sha=GOVERNED_CONTRACT_SHA256,
            freeze_id=GOVERNED_FREEZE_ID,
            amendment_id=GOVERNED_AMENDMENT_ID,
            devices_processed=target_devices,
            seeds_processed=target_seeds,
            total_source_rows_processed=total_source_rows,
            total_row_evaluations=total_evaluations,
            shards_written=shards_written,
            final_test_rows_accessed=0,
            status="COMPLETED",
            hierarchical_metrics_summary=summary_dict,
        )

    def run_formal_evaluation(
        self,
        experiment_id: str = "HN-AISS-R2-20260817-001",
        attempt_num: int = 1,
        config_path: Path | str | None = None,
    ) -> RQ2FormalRunResult:
        """Executes publication-grade formal RQ2 policy evaluation over final test partitions."""
        if self.execution_mode != ExecutionMode.FINAL_EVALUATION:
            raise FinalTestAccessBlockedError(
                f"Formal evaluation requires ExecutionMode.FINAL_EVALUATION, got {self.execution_mode.value}"
            )

        # 1. Contract & Gate verifications
        self._verify_contract_identity()
        self._verify_formal_authorization_gates()

        # Load final execution config
        cfg_path = Path(config_path or self.repo_root / "research" / "configs" / "rq2-final-execution-config.json").resolve()
        if not cfg_path.is_file():
            raise FileNotFoundError(f"Formal execution config not found at {cfg_path}")
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        target_devices = list(GOVERNED_DEVICES)
        target_seeds = list(GOVERNED_AE_SEEDS)

        attempt_info = self.ledger.create_attempt(
            experiment_id=experiment_id,
            attempt_num=attempt_num,
            config=cfg,
        )
        attempt_dir = attempt_info["attempt_dir"]

        shards_written = 0
        benign_source_rows = 0
        attack_source_rows = 0
        matched_benign_evals = 0
        matched_attack_evals = 0
        total_policy_evals = 0
        final_test_rows_accessed = 0

        accumulator = PolicyMetricsAccumulator(formal_mode=True)

        # Per-seed data structures for statistical resampling
        # benign_device_d_ucr: {seed: {dev_name: list[float]}}
        benign_device_d_ucr: dict[int, dict[str, list[float]]] = {
            s: {d: [] for d in target_devices} for s in target_seeds
        }
        benign_shard_counters: dict[tuple[str, int], int] = {
            (d, s): 0 for d in target_devices for s in target_seeds
        }
        attack_shard_counters: dict[tuple[str, int], int] = {
            (d, s): 0 for d in target_devices for s in target_seeds
        }

        try:
            # -------------------------------------------------------------------
            # 2. Process BENIGN_FINAL_TEST (111,193 rows across 9 devices)
            # -------------------------------------------------------------------
            for dev_name in target_devices:
                benign_df = self.split_manager.load_benign_partition(
                    device_name=dev_name,
                    role=PartitionRole.BENIGN_FINAL_TEST,
                )
                n_b_rows = len(benign_df)
                expected_b_rows = FROZEN_BENIGN_COUNTS[dev_name]["final_test"]
                if n_b_rows != expected_b_rows:
                    raise SplitIntegrityError(
                        f"BENIGN_FINAL_TEST row count mismatch for {dev_name}: expected {expected_b_rows}, got {n_b_rows}"
                    )
                benign_source_rows += n_b_rows
                final_test_rows_accessed += n_b_rows
                source_file_id = f"{dev_name}_benign_final_test.csv"

                first_adapter = DetectorSignalAdapter(
                    device_name=dev_name,
                    ae_seed=target_seeds[0],
                    repo_root=self.repo_root,
                    base_artifacts_dir=self.base_artifacts_dir,
                )
                preproc = first_adapter.preprocessor
                if preproc is None:
                    raise ArtifactIntegrityError(f"Preprocessor missing from adapter for {dev_name}")
                x_benign = preproc.transform(benign_df)

                for seed in target_seeds:
                    adapter = (
                        first_adapter
                        if seed == target_seeds[0]
                        else DetectorSignalAdapter(
                            device_name=dev_name,
                            ae_seed=seed,
                            repo_root=self.repo_root,
                            base_artifacts_dir=self.base_artifacts_dir,
                            preprocessor=preproc,
                        )
                    )

                    for chunk_start in range(0, n_b_rows, self.chunk_size):
                        chunk_end = min(chunk_start + self.chunk_size, n_b_rows)
                        chunk_x = x_benign[chunk_start:chunk_end]
                        chunk_indices = list(range(chunk_start, chunk_end))

                        signals_list = adapter.evaluate_signals_batch(chunk_x, is_preprocessed=True)
                        chunk_evaluations: list[MatchedRowEvaluation] = []
                        for local_idx, signals in enumerate(signals_list):
                            src_idx = chunk_indices[local_idx]
                            row_eval = self.row_evaluator.evaluate_row(
                                device_name=dev_name,
                                source_file_id=source_file_id,
                                source_order_index=src_idx,
                                partition=PartitionRole.BENIGN_FINAL_TEST.value,
                                ground_truth=0,
                                attack_family=None,
                                attack_subtype=None,
                                signals=signals,
                            )
                            chunk_evaluations.append(row_eval)
                            benign_device_d_ucr[seed][dev_name].append(row_eval.d_ucr)

                        accumulator.update_batch(chunk_evaluations)
                        matched_benign_evals += len(chunk_evaluations)
                        total_policy_evals += len(chunk_evaluations) * 6  # 2 contexts * 3 policies

                        chunk_idx = benign_shard_counters[(dev_name, seed)]
                        benign_shard_counters[(dev_name, seed)] += 1
                        self.ledger.write_raw_shard(
                            attempt_dir=attempt_dir,
                            partition=PartitionRole.BENIGN_FINAL_TEST.value,
                            device_name=dev_name,
                            ae_seed=seed,
                            chunk_index=chunk_idx,
                            evaluations=chunk_evaluations,
                        )
                        shards_written += 1

            if benign_source_rows != EXPECTED_BENIGN_FINAL_TEST_ROWS:
                raise SplitIntegrityError(
                    f"Total BENIGN_FINAL_TEST rows mismatch: expected {EXPECTED_BENIGN_FINAL_TEST_ROWS}, got {benign_source_rows}"
                )

            # -------------------------------------------------------------------
            # 3. Process ATTACK_FINAL_TEST (6,506,674 rows across 80 attack files)
            # -------------------------------------------------------------------
            total_attack_files = 0
            for dev_name in target_devices:
                attack_files = self.resolver.list_attack_csv_paths(dev_name)
                total_attack_files += len(attack_files)

                first_adapter = DetectorSignalAdapter(
                    device_name=dev_name,
                    ae_seed=target_seeds[0],
                    repo_root=self.repo_root,
                    base_artifacts_dir=self.base_artifacts_dir,
                )
                preproc = first_adapter.preprocessor
                if preproc is None:
                    raise ArtifactIntegrityError(f"Preprocessor missing from adapter for {dev_name}")

                for atk_path in attack_files:
                    parent_name = atk_path.parent.name.lower()
                    family = "Gafgyt" if "gafgyt" in parent_name else "Mirai"
                    subtype = atk_path.stem.lower()

                    atk_df = self.split_manager.load_attack_partition(dev_name, atk_path)
                    n_atk_rows = len(atk_df)
                    attack_source_rows += n_atk_rows
                    final_test_rows_accessed += n_atk_rows
                    source_file_id = f"{dev_name}_{family}_{subtype}.csv"

                    x_atk = preproc.transform(atk_df)

                    for seed in target_seeds:
                        adapter = (
                            first_adapter
                            if seed == target_seeds[0]
                            else DetectorSignalAdapter(
                                device_name=dev_name,
                                ae_seed=seed,
                                repo_root=self.repo_root,
                                base_artifacts_dir=self.base_artifacts_dir,
                                preprocessor=preproc,
                            )
                        )

                        for chunk_start in range(0, n_atk_rows, self.chunk_size):
                            chunk_end = min(chunk_start + self.chunk_size, n_atk_rows)
                            chunk_x = x_atk[chunk_start:chunk_end]
                            chunk_indices = list(range(chunk_start, chunk_end))

                            signals_list = adapter.evaluate_signals_batch(chunk_x, is_preprocessed=True)
                            chunk_evaluations: list[MatchedRowEvaluation] = []
                            for local_idx, signals in enumerate(signals_list):
                                src_idx = chunk_indices[local_idx]
                                row_eval = self.row_evaluator.evaluate_row(
                                    device_name=dev_name,
                                    source_file_id=source_file_id,
                                    source_order_index=src_idx,
                                    partition=PartitionRole.ATTACK_FINAL_TEST.value,
                                    ground_truth=1,
                                    attack_family=family,
                                    attack_subtype=subtype,
                                    signals=signals,
                                )
                                chunk_evaluations.append(row_eval)

                            accumulator.update_batch(chunk_evaluations)
                            matched_attack_evals += len(chunk_evaluations)
                            total_policy_evals += len(chunk_evaluations) * 6  # 2 contexts * 3 policies

                            chunk_idx = attack_shard_counters[(dev_name, seed)]
                            attack_shard_counters[(dev_name, seed)] += 1
                            self.ledger.write_raw_shard(
                                attempt_dir=attempt_dir,
                                partition=PartitionRole.ATTACK_FINAL_TEST.value,
                                device_name=dev_name,
                                ae_seed=seed,
                                chunk_index=chunk_idx,
                                evaluations=chunk_evaluations,
                            )
                            shards_written += 1



            if attack_source_rows != EXPECTED_ATTACK_FINAL_TEST_ROWS:
                raise SplitIntegrityError(
                    f"Total ATTACK_FINAL_TEST rows mismatch: expected {EXPECTED_ATTACK_FINAL_TEST_ROWS}, got {attack_source_rows}"
                )
            if total_attack_files != 80:
                raise SplitIntegrityError(f"Expected 80 attack files, found {total_attack_files}")

            # -------------------------------------------------------------------
            # 4. Finalize Derived Metrics Summary
            # -------------------------------------------------------------------
            hierarchical_summary = accumulator.finalize()
            import dataclasses
            summary_dict = dataclasses.asdict(hierarchical_summary)
            summary_dict["classification"] = "FORMAL_RQ2_OUTCOME"
            self.ledger.save_derived_hierarchical_summary(attempt_dir, summary_dict)

            # -------------------------------------------------------------------
            # 5. Statistical Resampling Analysis (MBB & Subtype-Cluster Bootstrap)
            # -------------------------------------------------------------------
            per_seed_statistical_results: dict[str, Any] = {}
            bootstrap_replicates_dict: dict[str, np.ndarray] = {}

            for seed in target_seeds:
                seed_summary = next(s for s in hierarchical_summary.seed_macros if s.ae_seed == seed)

                # Benign MBB for Delta_UCR
                mbb_res = run_benign_moving_block_bootstrap(
                    device_series=benign_device_d_ucr[seed],
                    ae_seed=seed,
                    block_length_L=FORMAL_BLOCK_LENGTH_L,
                    replicates_B=FORMAL_BOOTSTRAP_REPLICATES_B,
                    master_seed=MASTER_RNG_SEED,
                    analysis_type="benign_mbb_ucr",
                    formal_mode=True,
                )

                # Benign Matched Null Test for Delta_UCR
                null_res = run_matched_null_test_ucr(
                    device_series=benign_device_d_ucr[seed],
                    ae_seed=seed,
                    block_length_L=FORMAL_BLOCK_LENGTH_L,
                    replicates_B=FORMAL_BOOTSTRAP_REPLICATES_B,
                    master_seed=MASTER_RNG_SEED,
                    formal_mode=True,
                )

                # Construct attack stratum hierarchy for subtype-cluster bootstrap
                # device -> family -> subtype -> delta_acr
                attack_strata: dict[str, dict[str, dict[str, float]]] = {}
                for dev_obj in seed_summary.device_attack:
                    dev_name = dev_obj.device_name
                    attack_strata[dev_name] = {}
                    for fam_obj in dev_obj.families:
                        fam_name = fam_obj.family_name
                        attack_strata[dev_name][fam_name] = {}
                        for sub_obj in fam_obj.subtypes:
                            sub_name = sub_obj.subtype_name
                            attack_strata[dev_name][fam_name][sub_name] = sub_obj.delta_acr

                # Attack Stratified Subtype-Cluster Bootstrap for Delta_ACR
                atk_boot_res = run_attack_cluster_bootstrap(
                    device_family_subtypes=attack_strata,
                    ae_seed=seed,
                    replicates_B=FORMAL_BOOTSTRAP_REPLICATES_B,
                    master_seed=MASTER_RNG_SEED,
                    analysis_type="attack_cluster_acr",
                    formal_mode=True,
                )

                per_seed_statistical_results[str(seed)] = {
                    "ae_seed": seed,
                    "benign_ucr": {
                        "p0_macro": seed_summary.macro_ucr.p0,
                        "p1_macro": seed_summary.macro_ucr.p1,
                        "p2_macro": seed_summary.macro_ucr.p2,
                        "delta_ucr_observed": seed_summary.delta_ucr,
                        "mbb_ci_95": {
                            "lower": mbb_res.ci_95.lower,
                            "upper": mbb_res.ci_95.upper,
                            "confidence_level": mbb_res.ci_95.confidence_level,
                            "quantile_method": mbb_res.ci_95.quantile_method,
                        },
                        "null_test": {
                            "p_value": null_res.p_value,
                            "observed_macro": null_res.observed_macro,
                            "is_all_zero": null_res.is_all_zero,
                            "interpretation": null_res.interpretation,
                        },
                    },
                    "attack_acr": {
                        "p0_macro": seed_summary.macro_acr.p0,
                        "p1_macro": seed_summary.macro_acr.p1,
                        "p2_macro": seed_summary.macro_acr.p2,
                        "delta_acr_observed": seed_summary.delta_acr,
                        "cluster_bootstrap_ci_95": {
                            "lower": atk_boot_res.ci_95.lower,
                            "upper": atk_boot_res.ci_95.upper,
                            "confidence_level": atk_boot_res.ci_95.confidence_level,
                            "quantile_method": atk_boot_res.ci_95.quantile_method,
                        },
                        "limitation_note": atk_boot_res.limitation_note,
                    },
                    "benign_acs": {
                        "p0_macro": seed_summary.macro_benign_acs.p0,
                        "p1_macro": seed_summary.macro_benign_acs.p1,
                        "p2_macro": seed_summary.macro_benign_acs.p2,
                        "delta_acs_observed": seed_summary.delta_benign_acs,
                    },
                    "attack_acs": {
                        "p0_macro": seed_summary.macro_attack_acs.p0,
                        "p1_macro": seed_summary.macro_attack_acs.p1,
                        "p2_macro": seed_summary.macro_attack_acs.p2,
                        "delta_acs_observed": seed_summary.delta_attack_acs,
                    },
                }

                bootstrap_replicates_dict[f"mbb_replicates_seed_{seed}"] = mbb_res.replicate_macro_values
                bootstrap_replicates_dict[f"null_macro_seed_{seed}"] = null_res.null_macro_values
                bootstrap_replicates_dict[f"attack_cluster_replicates_seed_{seed}"] = atk_boot_res.replicate_macro_values


            # Cross-seed aggregated stats
            delta_ucr_seeds = [per_seed_statistical_results[str(s)]["benign_ucr"]["delta_ucr_observed"] for s in target_seeds]
            delta_acr_seeds = [per_seed_statistical_results[str(s)]["attack_acr"]["delta_acr_observed"] for s in target_seeds]
            benign_delta_acs_seeds = [per_seed_statistical_results[str(s)]["benign_acs"]["delta_acs_observed"] for s in target_seeds]
            attack_delta_acs_seeds = [per_seed_statistical_results[str(s)]["attack_acs"]["delta_acs_observed"] for s in target_seeds]

            cross_seed_summary = {
                "delta_ucr": {
                    "mean": float(np.mean(delta_ucr_seeds)),
                    "sample_sd": float(np.std(delta_ucr_seeds, ddof=1)),
                    "values": delta_ucr_seeds,
                },
                "delta_acr": {
                    "mean": float(np.mean(delta_acr_seeds)),
                    "sample_sd": float(np.std(delta_acr_seeds, ddof=1)),
                    "values": delta_acr_seeds,
                },
                "benign_delta_acs": {
                    "mean": float(np.mean(benign_delta_acs_seeds)),
                    "sample_sd": float(np.std(benign_delta_acs_seeds, ddof=1)),
                    "values": benign_delta_acs_seeds,
                },
                "attack_delta_acs": {
                    "mean": float(np.mean(attack_delta_acs_seeds)),
                    "sample_sd": float(np.std(attack_delta_acs_seeds, ddof=1)),
                    "values": attack_delta_acs_seeds,
                },
            }

            statistical_summary_dict = {
                "per_seed": per_seed_statistical_results,
                "cross_seed": cross_seed_summary,
                "parameters": {
                    "mbb_block_length_L": FORMAL_BLOCK_LENGTH_L,
                    "bootstrap_replicates_B": FORMAL_BOOTSTRAP_REPLICATES_B,
                    "master_rng_seed": MASTER_RNG_SEED,
                    "quantile_method": FORMAL_QUANTILE_METHOD,
                    "seeds": target_seeds,
                    "devices": target_devices,
                },
            }
            self.ledger.save_derived_statistical_results(
                attempt_dir=attempt_dir,
                statistical_summary=statistical_summary_dict,
                bootstrap_distributions=bootstrap_replicates_dict,
            )

            # -------------------------------------------------------------------
            # 6. Policy-Rule Latency Micro-Benchmark Execution
            # -------------------------------------------------------------------
            latency_runner = PolicyLatencyBenchmarkRunner()
            latency_result = latency_runner.run_benchmark(warmup_count=10000, timed_count=100000)
            latency_summary_dict = latency_result.to_dict()
            self.ledger.save_derived_latency_evidence(
                attempt_dir,
                summary_data=latency_summary_dict,
                timing_arrays=latency_result.get_timing_arrays(),
            )

            # -------------------------------------------------------------------
            # 7. Complete Attempt and Verify Cryptographic Manifest
            # -------------------------------------------------------------------
            top_level_summary = {
                "experiment_id": experiment_id,
                "attempt_num": attempt_num,
                "classification": "FORMAL_RQ2_OUTCOME",
                "contract_sha256": GOVERNED_CONTRACT_SHA256,
                "freeze_id": GOVERNED_FREEZE_ID,
                "amendment_id": GOVERNED_AMENDMENT_ID,
                "row_counts": {
                    "benign_final_test": benign_source_rows,
                    "attack_final_test": attack_source_rows,
                    "total_source_rows": benign_source_rows + attack_source_rows,
                    "matched_benign_evaluations": matched_benign_evals,
                    "matched_attack_evaluations": matched_attack_evals,
                    "total_policy_action_evaluations": total_policy_evals,
                },
                "hierarchical_metrics": summary_dict,
                "statistical_summary": statistical_summary_dict,
                "policy_latency": latency_summary_dict,
            }

            self.ledger.save_final_rq2_summary(attempt_dir, top_level_summary)
            self.ledger.mark_attempt_completed(attempt_dir, derived_summary=top_level_summary)
            self.ledger.verify_attempt_integrity(attempt_dir)

            manifest_path = attempt_dir / "manifests" / "hash_manifest.json"
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest_data = json.load(f)
            manifest_sha = manifest_data.get("manifest_sha256", "UNKNOWN")

        except Exception as e:
            self.ledger.mark_attempt_failed(attempt_dir, error_info=str(e))
            raise

        return RQ2FormalRunResult(
            experiment_id=experiment_id,
            attempt_num=attempt_num,
            attempt_dir=attempt_dir,
            execution_mode=self.execution_mode.value,
            contract_sha=GOVERNED_CONTRACT_SHA256,
            freeze_id=GOVERNED_FREEZE_ID,
            amendment_id=GOVERNED_AMENDMENT_ID,
            devices_processed=target_devices,
            seeds_processed=target_seeds,
            benign_source_rows_processed=benign_source_rows,
            attack_source_rows_processed=attack_source_rows,
            total_source_rows_processed=benign_source_rows + attack_source_rows,
            matched_benign_evaluations=matched_benign_evals,
            matched_attack_evaluations=matched_attack_evals,
            total_policy_action_evaluations=total_policy_evals,
            shards_written=shards_written,
            final_test_rows_accessed=final_test_rows_accessed,
            status="COMPLETED",
            hierarchical_metrics_summary=summary_dict,
            statistical_summary=statistical_summary_dict,
            policy_latency_summary=latency_summary_dict,
            manifest_sha256=manifest_sha,
        )


# Alias
RQ2DevelopmentRunner = RQ2Runner
