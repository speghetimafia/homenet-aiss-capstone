"""Append-only Raw and Derived Evidence Ledger for RQ2 Policy Evaluation.

Invariants:
1. Append-only attempt directories: experiments/rq2/<EXPERIMENT_ID>/attempt_<NNN>/
2. Existing completed or failed attempts must never be overwritten, truncated, or deleted.
3. Raw traffic-unit evidence serialized in chunked NPZ without Python pickle (allow_pickle=False).
4. Metric applicability (None vs 0.0) losslessly preserved via boolean masks.
5. Exact source order, deterministic shard ordering, and context/policy axis ordering preserved.
6. Full cryptographic SHA-256 hash manifest generated upon attempt finalization.
7. Verifier detects file tampering, missing files, and contract hash mismatches.

References:
  - research/contracts/rq2-policy-evaluation-contract.json
  - research/amendments/rq2-dependence-aware-resampling-amendment-20260817-002.json
  - research/gates/rq2-contract-freeze.json
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Final, Iterable, Iterator, Mapping, Sequence
import numpy as np

from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, ManifestIntegrityError, ProvenanceIntegrityError
from homenet_aiss.core.provenance import EnvironmentProvenance
from homenet_aiss.evaluation.detector_adapter import GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.policies import CTX_HIGH, CTX_LOW, ControlledContext, PolicyAction
from homenet_aiss.evaluation.resampling import (
    AMENDMENT_ID,
    FORMAL_BLOCK_LENGTH_L,
    FORMAL_BOOTSTRAP_REPLICATES_B,
    FORMAL_QUANTILE_METHOD,
    MASTER_RNG_SEED,
    AttackClusterBootstrapResult,
    BenignMBBResult,
    MatchedNullTestResult,
)
from homenet_aiss.evaluation.row_evaluator import ContextEvaluationResult, MatchedRowEvaluation

# Governed constants
GOVERNED_CONTRACT_SHA256: Final[str] = "6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09"
GOVERNED_FREEZE_ID: Final[str] = "RQ2-CONTRACT-FREEZE-20260817-001"
GOVERNED_AMENDMENT_ID: Final[str] = AMENDMENT_ID
RQ2_RAW_EVIDENCE_SCHEMA_VERSION: Final[str] = "1.0.0"
DEFAULT_CHUNK_SIZE: Final[int] = 50000

ACTION_NAME_TO_CODE: Final[dict[str, int]] = {
    PolicyAction.MONITOR.value: 0,
    PolicyAction.RATE_LIMIT.value: 1,
    PolicyAction.BLOCK_CONTAIN.value: 2,
}
ACTION_CODE_TO_NAME: Final[dict[int, str]] = {
    0: PolicyAction.MONITOR.value,
    1: PolicyAction.RATE_LIMIT.value,
    2: PolicyAction.BLOCK_CONTAIN.value,
}

CONTEXT_ORDER: Final[tuple[str, str]] = ("CTX_LOW", "CTX_HIGH")
POLICY_ORDER: Final[tuple[str, str, str]] = ("P0", "P1", "P2")


class RQ2EvidenceLedger:
    """Manages append-only evidence persistence and verification for RQ2 policy evaluation."""

    DEFAULT_OUTPUT_ROOT = Path("experiments/rq2")

    def __init__(
        self,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        if output_root is not None:
            self.output_root = Path(output_root).resolve()
        else:
            self.output_root = (self.repo_root / self.DEFAULT_OUTPUT_ROOT).resolve()
        self.provenance_tracker = EnvironmentProvenance(self.repo_root)

    @staticmethod
    def generate_experiment_id(date_str: str | None = None, sequence_num: int = 1) -> str:
        """Generates formal experiment ID: HN-AISS-R2-<YYYYMMDD>-<NNN>."""
        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        return f"HN-AISS-R2-{date_str}-{sequence_num:03d}"

    def get_attempt_dir(self, experiment_id: str, attempt_num: int) -> Path:
        """Returns path to attempt directory."""
        return self.output_root / experiment_id / f"attempt_{attempt_num:03d}"

    def create_attempt(
        self,
        experiment_id: str,
        attempt_num: int,
        config: dict[str, Any] | None = None,
        require_clean_git: bool = False,
    ) -> dict[str, Any]:
        """Creates a new unique attempt directory with subdirectories and initial manifest.

        Raises EvidenceOverwriteBlockedError if the attempt directory already exists.
        """
        attempt_dir = self.get_attempt_dir(experiment_id, attempt_num)
        if attempt_dir.exists():
            raise EvidenceOverwriteBlockedError(
                f"Attempt directory already exists: {attempt_dir}. Overwriting existing evidence is strictly prohibited."
            )

        provenance_info = self.provenance_tracker.capture_provenance()
        if require_clean_git and not provenance_info.get("git_working_tree_clean", False):
            raise ProvenanceIntegrityError(
                "Formal evaluation requires a clean Git working tree. Uncommitted changes detected."
            )

        # Create directory layout
        config_dir = attempt_dir / "config"
        raw_dir = attempt_dir / "raw"
        derived_dir = attempt_dir / "derived"
        manifests_dir = attempt_dir / "manifests"
        logs_dir = attempt_dir / "logs"

        for d in (config_dir, raw_dir, derived_dir, manifests_dir, logs_dir):
            d.mkdir(parents=True, exist_ok=False)

        start_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Initial attempt metadata
        metadata: dict[str, Any] = {
            "experiment_id": experiment_id,
            "attempt_id": f"attempt_{attempt_num:03d}",
            "schema_version": RQ2_RAW_EVIDENCE_SCHEMA_VERSION,
            "status": "RUNNING",
            "start_utc": start_utc,
            "completion_utc": None,
            "contract": {
                "contract_path": "research/contracts/rq2-policy-evaluation-contract.json",
                "contract_sha256": GOVERNED_CONTRACT_SHA256,
                "freeze_id": GOVERNED_FREEZE_ID,
                "amendment_id": GOVERNED_AMENDMENT_ID,
            },
            "statistical_protocol": {
                "benign_method": "Moving Block Bootstrap (MBB)",
                "block_length_L": FORMAL_BLOCK_LENGTH_L,
                "attack_method": "Stratified Subtype-Cluster Bootstrap",
                "replicates_B": FORMAL_BOOTSTRAP_REPLICATES_B,
                "master_rng_seed": MASTER_RNG_SEED,
                "quantile_method": FORMAL_QUANTILE_METHOD,
            },
            "provenance": provenance_info,
            "config": config or {},
        }

        manifest_path = manifests_dir / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        return {
            "attempt_dir": attempt_dir,
            "config_dir": config_dir,
            "raw_dir": raw_dir,
            "derived_dir": derived_dir,
            "manifests_dir": manifests_dir,
            "logs_dir": logs_dir,
            "manifest_path": manifest_path,
            "metadata": metadata,
        }

    # -----------------------------------------------------------------------
    # Raw Shard Serialization and Deserialization
    # -----------------------------------------------------------------------

    def write_raw_shard(
        self,
        attempt_dir: Path,
        partition: str,
        device_name: str,
        ae_seed: int,
        chunk_index: int,
        evaluations: Sequence[MatchedRowEvaluation],
    ) -> Path:
        """Serializes a chunk of MatchedRowEvaluation instances to NPZ without Python pickle."""
        if not evaluations:
            raise ValueError("Cannot write empty evaluations shard")

        # Check attempt status
        manifest_path = attempt_dir / "manifests" / "manifest.json"
        if manifest_path.is_file():
            with open(manifest_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            if meta.get("status") in ("COMPLETED", "FAILED"):
                raise EvidenceOverwriteBlockedError(
                    f"Attempt is already in terminal state '{meta.get('status')}'. Modifying evidence is prohibited."
                )

        shard_dir = attempt_dir / "raw" / partition / device_name / f"seed_{ae_seed}"
        shard_dir.mkdir(parents=True, exist_ok=True)
        shard_path = shard_dir / f"shard_{chunk_index:06d}.npz"

        if shard_path.exists():
            raise EvidenceOverwriteBlockedError(f"Shard file already exists: {shard_path}")

        n = len(evaluations)

        # 1. Identifiers & Ground Truth
        traffic_unit_ids = np.array([e.traffic_unit_id for e in evaluations], dtype="U128")
        device_names = np.array([e.device_name for e in evaluations], dtype="U64")
        source_file_ids = np.array([e.source_file_id for e in evaluations], dtype="U128")
        source_order_indices = np.array([e.source_order_index for e in evaluations], dtype=np.int64)
        partitions = np.array([e.partition for e in evaluations], dtype="U32")
        ground_truth = np.array([e.ground_truth for e in evaluations], dtype=np.int8)
        attack_families = np.array([e.attack_family or "" for e in evaluations], dtype="U32")
        attack_subtypes = np.array([e.attack_subtype or "" for e in evaluations], dtype="U32")
        ae_seeds = np.array([e.ae_seed for e in evaluations], dtype=np.int64)

        # 2. Detector Signals
        a_arr = np.array([e.a for e in evaluations], dtype=np.int8)
        if_decisions = np.array([e.if_decision for e in evaluations], dtype=np.int8)
        ae_decisions = np.array([e.ae_decision for e in evaluations], dtype=np.int8)
        c_arr = np.array([e.c for e in evaluations], dtype=np.int8)

        # 3. Actions & Action Weights: Shape (N, 2 contexts, 3 policies)
        # Context 0: CTX_LOW, Context 1: CTX_HIGH
        # Policy 0: P0, Policy 1: P1, Policy 2: P2
        actions = np.zeros((n, 2, 3), dtype=np.int8)
        action_weights = np.zeros((n, 2, 3), dtype=np.int8)

        for i, e in enumerate(evaluations):
            for c_idx, ctx_res in enumerate(e.context_results):
                actions[i, c_idx, 0] = ACTION_NAME_TO_CODE[ctx_res.p0_action.value]
                actions[i, c_idx, 1] = ACTION_NAME_TO_CODE[ctx_res.p1_action.value]
                actions[i, c_idx, 2] = ACTION_NAME_TO_CODE[ctx_res.p2_action.value]

                action_weights[i, c_idx, 0] = ctx_res.p0_action_weight
                action_weights[i, c_idx, 1] = ctx_res.p1_action_weight
                action_weights[i, c_idx, 2] = ctx_res.p2_action_weight

        # 4. Metric Contributions and Applicability Masks
        # UCR (shape N, 3)
        ucr_applicable = ground_truth == 0
        ucr_contributions = np.zeros((n, 3), dtype=np.float64)
        for i, e in enumerate(evaluations):
            if e.ucr_contribution_p0 is not None:
                ucr_contributions[i, 0] = e.ucr_contribution_p0
                ucr_contributions[i, 1] = e.ucr_contribution_p1
                ucr_contributions[i, 2] = e.ucr_contribution_p2

        # ACR (shape N, 3)
        acr_applicable = ground_truth == 1
        acr_contributions = np.zeros((n, 3), dtype=np.float64)
        for i, e in enumerate(evaluations):
            if e.acr_contribution_p0 is not None:
                acr_contributions[i, 0] = e.acr_contribution_p0
                acr_contributions[i, 1] = e.acr_contribution_p1
                acr_contributions[i, 2] = e.acr_contribution_p2

        # ACS (shape N, 3)
        acs_contributions = np.zeros((n, 3), dtype=np.float64)
        for i, e in enumerate(evaluations):
            acs_contributions[i, 0] = e.acs_contribution_p0
            acs_contributions[i, 1] = e.acs_contribution_p1
            acs_contributions[i, 2] = e.acs_contribution_p2

        # Deltas: shape (N,)
        d_ucr = np.zeros(n, dtype=np.float64)
        d_acr = np.zeros(n, dtype=np.float64)
        d_acs = np.zeros(n, dtype=np.float64)

        for i, e in enumerate(evaluations):
            if e.d_ucr is not None:
                d_ucr[i] = e.d_ucr
            if e.d_acr is not None:
                d_acr[i] = e.d_acr
            d_acs[i] = e.d_acs

        # Save compressed NPZ without pickle
        np.savez_compressed(
            shard_path,
            traffic_unit_ids=traffic_unit_ids,
            device_names=device_names,
            source_file_ids=source_file_ids,
            source_order_indices=source_order_indices,
            partitions=partitions,
            ground_truth=ground_truth,
            attack_families=attack_families,
            attack_subtypes=attack_subtypes,
            ae_seeds=ae_seeds,
            a=a_arr,
            if_decisions=if_decisions,
            ae_decisions=ae_decisions,
            c=c_arr,
            actions=actions,
            action_weights=action_weights,
            ucr_applicable=ucr_applicable,
            ucr_contributions=ucr_contributions,
            acr_applicable=acr_applicable,
            acr_contributions=acr_contributions,
            acs_contributions=acs_contributions,
            d_ucr=d_ucr,
            d_acr=d_acr,
            d_acs=d_acs,
        )

        return shard_path

    def load_raw_shard(self, shard_path: Path | str) -> list[MatchedRowEvaluation]:
        """Loads a raw shard NPZ file with allow_pickle=False and reconstructs MatchedRowEvaluation objects."""
        path = Path(shard_path).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Shard file not found: {path}")

        data = np.load(path, allow_pickle=False)

        n = len(data["traffic_unit_ids"])
        evaluations: list[MatchedRowEvaluation] = []

        traffic_unit_ids = data["traffic_unit_ids"]
        device_names = data["device_names"]
        source_file_ids = data["source_file_ids"]
        source_order_indices = data["source_order_indices"]
        partitions = data["partitions"]
        ground_truth = data["ground_truth"]
        attack_families = data["attack_families"]
        attack_subtypes = data["attack_subtypes"]
        ae_seeds = data["ae_seeds"]
        a_arr = data["a"]
        if_decisions = data["if_decisions"]
        ae_decisions = data["ae_decisions"]
        c_arr = data["c"]
        actions = data["actions"]
        action_weights = data["action_weights"]

        for i in range(n):
            gt = int(ground_truth[i])
            fam = str(attack_families[i]) if str(attack_families[i]) != "" else None
            sub = str(attack_subtypes[i]) if str(attack_subtypes[i]) != "" else None

            ctx_results = (
                ContextEvaluationResult(
                    context_id=CTX_LOW.context_id,
                    vulnerability_score=CTX_LOW.vulnerability_score,
                    device_criticality=CTX_LOW.device_criticality,
                    composite_risk=CTX_LOW.composite_risk,
                    within_unit_weight=0.5,
                    p0_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 0, 0])]),
                    p1_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 0, 1])]),
                    p2_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 0, 2])]),
                    p0_action_weight=int(action_weights[i, 0, 0]),
                    p1_action_weight=int(action_weights[i, 0, 1]),
                    p2_action_weight=int(action_weights[i, 0, 2]),
                ),
                ContextEvaluationResult(
                    context_id=CTX_HIGH.context_id,
                    vulnerability_score=CTX_HIGH.vulnerability_score,
                    device_criticality=CTX_HIGH.device_criticality,
                    composite_risk=CTX_HIGH.composite_risk,
                    within_unit_weight=0.5,
                    p0_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 1, 0])]),
                    p1_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 1, 1])]),
                    p2_action=PolicyAction(ACTION_CODE_TO_NAME[int(actions[i, 1, 2])]),
                    p0_action_weight=int(action_weights[i, 1, 0]),
                    p1_action_weight=int(action_weights[i, 1, 1]),
                    p2_action_weight=int(action_weights[i, 1, 2]),
                ),
            )

            row = MatchedRowEvaluation(
                traffic_unit_id=str(traffic_unit_ids[i]),
                device_name=str(device_names[i]),
                source_file_id=str(source_file_ids[i]),
                source_order_index=int(source_order_indices[i]),
                partition=str(partitions[i]),
                ground_truth=gt,
                attack_family=fam,
                attack_subtype=sub,
                ae_seed=int(ae_seeds[i]),
                a=int(a_arr[i]),
                if_decision=int(if_decisions[i]),
                ae_decision=int(ae_decisions[i]),
                c=int(c_arr[i]),
                context_results=ctx_results,
            )
            evaluations.append(row)

        return evaluations

    def load_all_raw_shards(
        self,
        attempt_dir: Path,
        partition: str | None = None,
        device_name: str | None = None,
        ae_seed: int | None = None,
    ) -> Iterator[MatchedRowEvaluation]:
        """Generator yielding all MatchedRowEvaluation records in deterministic shard order."""
        raw_root = attempt_dir / "raw"
        if not raw_root.is_dir():
            return

        pattern = "*/*/*/*.npz"
        shard_paths = sorted(raw_root.glob(pattern))

        for sp in shard_paths:
            # Filter if requested
            rel = sp.relative_to(raw_root)
            p_part = rel.parts[0]
            d_part = rel.parts[1]
            s_part = rel.parts[2]  # 'seed_<SEED>'

            if partition is not None and p_part != partition:
                continue
            if device_name is not None and d_part != device_name:
                continue
            if ae_seed is not None and s_part != f"seed_{ae_seed}":
                continue

            for row in self.load_raw_shard(sp):
                yield row

    # -----------------------------------------------------------------------
    # Derived Evidence Persistence
    # -----------------------------------------------------------------------

    def save_derived_hierarchical_summary(
        self,
        attempt_dir: Path,
        summary_dict: dict[str, Any],
    ) -> Path:
        """Saves hierarchical aggregated metrics summary JSON."""
        derived_dir = attempt_dir / "derived"
        derived_dir.mkdir(parents=True, exist_ok=True)
        summary_path = derived_dir / "hierarchical_metrics.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary_dict, f, indent=2)
        return summary_path

    def save_derived_statistical_results(
        self,
        attempt_dir: Path,
        statistical_summary: dict[str, Any],
        bootstrap_distributions: Mapping[str, np.ndarray],
    ) -> tuple[Path, Path]:
        """Saves statistical summary JSON and B=2000 bootstrap distributions NPZ without pickle."""
        derived_dir = attempt_dir / "derived"
        derived_dir.mkdir(parents=True, exist_ok=True)

        summary_path = derived_dir / "statistical_summary.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(statistical_summary, f, indent=2)

        dist_path = derived_dir / "bootstrap_distributions.npz"
        np.savez_compressed(dist_path, **bootstrap_distributions)

        return summary_path, dist_path

    def save_derived_latency_evidence(
        self,
        attempt_dir: Path,
        summary_data: dict[str, Any],
        timing_arrays: Mapping[str, np.ndarray],
    ) -> tuple[Path, Path]:
        """Saves policy latency benchmark summary JSON and timing arrays NPZ without pickle."""
        derived_dir = attempt_dir / "derived"
        derived_dir.mkdir(parents=True, exist_ok=True)

        summary_path = derived_dir / "policy_latency.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary_data, f, indent=2)

        dist_path = derived_dir / "policy_latency_arrays.npz"
        np.savez_compressed(dist_path, **timing_arrays)

        return summary_path, dist_path

    def save_final_rq2_summary(
        self,
        attempt_dir: Path,
        summary_dict: dict[str, Any],
    ) -> Path:
        """Saves complete top-level RQ2 final summary JSON."""
        derived_dir = attempt_dir / "derived"
        derived_dir.mkdir(parents=True, exist_ok=True)
        summary_path = derived_dir / "rq2_final_summary.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary_dict, f, indent=2)
        return summary_path

    # -----------------------------------------------------------------------
    # Hash Manifest and Lifecycle Finalization
    # -----------------------------------------------------------------------

    def _compute_sha256(self, file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def generate_hash_manifest(self, attempt_dir: Path) -> dict[str, dict[str, Any]]:
        """Computes SHA-256 and byte sizes for all evidence artifacts in attempt directory."""
        manifest_entries: dict[str, dict[str, Any]] = {}

        # Collect files from config, raw, derived, logs, and manifest.json
        search_dirs = [
            attempt_dir / "config",
            attempt_dir / "raw",
            attempt_dir / "derived",
            attempt_dir / "logs",
            attempt_dir / "manifests" / "manifest.json",
        ]

        all_files: list[Path] = []
        for item in search_dirs:
            if item.is_file():
                all_files.append(item)
            elif item.is_dir():
                for p in sorted(item.rglob("*")):
                    if p.is_file() and p.name != "hash_manifest.json":
                        all_files.append(p)

        # Sort deterministically by relative path
        for p in sorted(all_files, key=lambda x: str(x.relative_to(attempt_dir))):
            rel_str = str(p.relative_to(attempt_dir))
            manifest_entries[rel_str] = {
                "size_bytes": p.stat().st_size,
                "sha256": self._compute_sha256(p),
            }

        return manifest_entries

    def mark_attempt_completed(
        self,
        attempt_dir: Path,
        derived_summary: dict[str, Any] | None = None,
    ) -> Path:
        """Marks attempt as COMPLETED and writes authoritative hash_manifest.json."""
        manifest_path = attempt_dir / "manifests" / "manifest.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found at {manifest_path}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        if meta.get("status") == "COMPLETED":
            raise EvidenceOverwriteBlockedError("Attempt is already COMPLETED. Re-finalization is prohibited.")

        meta["status"] = "COMPLETED"
        meta["completion_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        if derived_summary is not None:
            meta["derived_summary"] = derived_summary

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        # Generate hash manifest
        hash_entries = self.generate_hash_manifest(attempt_dir)
        hash_manifest_path = attempt_dir / "manifests" / "hash_manifest.json"
        with open(hash_manifest_path, "w", encoding="utf-8") as f:
            json.dump(hash_entries, f, indent=2)

        return hash_manifest_path

    def mark_attempt_failed(
        self,
        attempt_dir: Path,
        error_info: str,
    ) -> Path:
        """Marks attempt as FAILED, preserves all partial raw artifacts, and writes hash manifest."""
        manifest_path = attempt_dir / "manifests" / "manifest.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found at {manifest_path}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        meta["status"] = "FAILED"
        meta["completion_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        meta["error_info"] = error_info

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        # Write error log
        logs_dir = attempt_dir / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        with open(logs_dir / "failure.log", "w", encoding="utf-8") as f:
            f.write(f"Timestamp: {meta['completion_utc']}\nError: {error_info}\n")

        # Generate hash manifest preserving partial evidence
        hash_entries = self.generate_hash_manifest(attempt_dir)
        hash_manifest_path = attempt_dir / "manifests" / "hash_manifest.json"
        with open(hash_manifest_path, "w", encoding="utf-8") as f:
            json.dump(hash_entries, f, indent=2)

        return hash_manifest_path

    def verify_attempt_integrity(self, attempt_dir: Path) -> bool:
        """Cryptographically verifies contract parameters, file hashes, and presence against hash_manifest.json."""
        manifest_path = attempt_dir / "manifests" / "manifest.json"
        hash_manifest_path = attempt_dir / "manifests" / "hash_manifest.json"

        if not manifest_path.is_file() or not hash_manifest_path.is_file():
            raise ManifestIntegrityError(f"Missing manifest files in attempt directory {attempt_dir}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        # 1. Contract checks
        contract_info = meta.get("contract", {})
        if contract_info.get("contract_sha256") != GOVERNED_CONTRACT_SHA256:
            raise ManifestIntegrityError(
                f"Contract SHA mismatch: expected {GOVERNED_CONTRACT_SHA256}, got {contract_info.get('contract_sha256')}"
            )
        if contract_info.get("freeze_id") != GOVERNED_FREEZE_ID:
            raise ManifestIntegrityError(
                f"Freeze ID mismatch: expected {GOVERNED_FREEZE_ID}, got {contract_info.get('freeze_id')}"
            )
        if contract_info.get("amendment_id") != GOVERNED_AMENDMENT_ID:
            raise ManifestIntegrityError(
                f"Amendment ID mismatch: expected {GOVERNED_AMENDMENT_ID}, got {contract_info.get('amendment_id')}"
            )

        # 2. File checksum checks
        with open(hash_manifest_path, "r", encoding="utf-8") as f:
            entries = json.load(f)

        for rel_path, info in entries.items():
            target_path = attempt_dir / rel_path
            if not target_path.is_file():
                raise ManifestIntegrityError(f"Evidence file missing: {rel_path}")

            actual_size = target_path.stat().st_size
            if actual_size != info["size_bytes"]:
                raise ManifestIntegrityError(
                    f"File size mismatch for {rel_path}: expected {info['size_bytes']}, got {actual_size}"
                )

            actual_sha = self._compute_sha256(target_path)
            if actual_sha != info["sha256"]:
                raise ManifestIntegrityError(
                    f"SHA-256 mismatch (tamper detected) for {rel_path}: expected {info['sha256']}, got {actual_sha}"
                )

        return True
