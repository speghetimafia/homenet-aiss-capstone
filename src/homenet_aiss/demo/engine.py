"""Core decision engine for HomeNet-AiSS capstone demonstration runtime."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.artifact_resolver import DeviceRuntimeArtifacts
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2


class OfflineDecisionEngine:
    """Orchestrates 7-step preprocessing, detector scoring, consensus gating, and policy evaluation."""

    def __init__(self, artifacts: DeviceRuntimeArtifacts) -> None:
        self.artifacts = artifacts
        self.feature_names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES

    def _prepare_dataframe(self, raw_input: np.ndarray | pd.DataFrame) -> pd.DataFrame:
        """Validates raw input into a DataFrame matching the canonical 115 features.

        For DataFrame input:
          Enforces exact ordered feature names matching SchemaVerifier.FROZEN_115_FEATURE_NAMES.
          Fails closed with detailed missing/unexpected/order mismatch error if columns do not match.

        For ndarray input:
          Interprets raw array as having canonical feature order by explicit caller contract.
          Validates that the array is numeric, 1D or 2D, with exactly 115 columns.
        """
        if isinstance(raw_input, pd.DataFrame):
            cols = list(raw_input.columns)
            valid, err = SchemaVerifier.validate_columns(cols)
            if not valid:
                missing = [c for c in self.feature_names if c not in cols]
                unexpected = [c for c in cols if c not in self.feature_names]
                details: list[str] = []
                if missing:
                    details.append(f"missing {len(missing)} features (e.g. {missing[:3]})")
                if unexpected:
                    details.append(f"unexpected {len(unexpected)} features (e.g. {unexpected[:3]})")
                if not missing and not unexpected and cols != self.feature_names:
                    details.append("column ordering does not match canonical 115-feature order")
                detail_msg = f" ({'; '.join(details)})" if details else ""
                raise ValueError(f"Input DataFrame schema mismatch: {err}{detail_msg}")
            df = raw_input.copy()
        elif isinstance(raw_input, np.ndarray):
            if not np.issubdtype(raw_input.dtype, np.number):
                raise ValueError(f"Input ndarray must have numeric dtype, got {raw_input.dtype}")
            if raw_input.ndim == 1:
                raw_input = raw_input.reshape(1, -1)
            elif raw_input.ndim != 2:
                raise ValueError(f"Input ndarray must be 1D or 2D, got {raw_input.ndim}D array")
            if raw_input.shape[1] != 115:
                raise ValueError(f"Expected exactly 115 features, got array of shape {raw_input.shape}")
            # Caller contract guarantees canonical feature order for direct ndarrays
            df = pd.DataFrame(raw_input, columns=self.feature_names)
        else:
            raise TypeError(
                f"Unsupported input type: {type(raw_input).__name__}. Expected numpy ndarray or pandas DataFrame."
            )

        if len(df) == 0:
            raise ValueError("Input contains 0 rows. Evaluation requires at least 1 row.")

        return df

    def evaluate(
        self,
        raw_input: np.ndarray | pd.DataFrame,
        v: int = 0,
        d: int = 0,
        policy: str = "all",
        context_preset: str | None = None,
        row_offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Evaluates one or more flow vectors through preprocessing, detectors, consensus, and policies.

        Args:
            raw_input: Raw 115-feature array or DataFrame.
            v: Binary vulnerability context indicator V in {0, 1}.
            d: Binary device importance / criticality context indicator D in {0, 1}.
            policy: Policy to evaluate ("P0", "P1", "P2", or "all").
            context_preset: Governed context preset name ("CTX_LOW", "CTX_HIGH") if used.
            row_offset: Row index offset for reporting.

        Returns:
            List of structured dictionary records containing all decision stages.
        """
        if v not in (0, 1):
            raise ValueError(f"Vulnerability context V must be binary {{0, 1}}, got {v!r}")
        if d not in (0, 1):
            raise ValueError(f"Device context D must be binary {{0, 1}}, got {d!r}")

        r = v + d
        assert 0 <= r <= 2, f"Composite risk R must be in {{0, 1, 2}}, got {r}"

        df_raw = self._prepare_dataframe(raw_input)
        num_rows = len(df_raw)

        # 1. Preprocess raw input
        X_scaled = self.artifacts.preprocessor.transform(df_raw)

        # 2. Isolation Forest scoring
        if_scores = self.artifacts.if_detector.decision_function(X_scaled)
        if_decisions = (if_scores > self.artifacts.if_threshold).astype(int)

        # 3. Autoencoder scoring
        ae_scores = self.artifacts.ae_detector.decision_function(X_scaled)
        ae_decisions = (ae_scores > self.artifacts.ae_threshold).astype(int)

        # 4. Detector agreement consensus
        consensus_array = (if_decisions == ae_decisions).astype(int)

        records: list[dict[str, Any]] = []

        for i in range(num_rows):
            row_idx = row_offset + i
            s_if = float(if_scores[i])
            a_if = int(if_decisions[i])
            s_ae = float(ae_scores[i])
            a_ae = int(ae_decisions[i])
            c_val = int(consensus_array[i])

            p0_act = evaluate_p0(a=a_if)
            p1_act = evaluate_p1(a=a_if, v=v, d=d)
            p2_act = evaluate_p2(a=a_if, v=v, d=d, c=c_val)

            policy_decisions = {
                "P0": p0_act.name,
                "P1": p1_act.name,
                "P2": p2_act.name,
            }

            policy_severities = {
                "P0": int(p0_act.value),
                "P1": int(p1_act.value),
                "P2": int(p2_act.value),
            }

            if policy == "all":
                selected_policy = "all"
                final_action = p2_act.name
            elif policy in ("P0", "P1", "P2"):
                selected_policy = policy
                final_action = policy_decisions[policy]
            else:
                raise ValueError(f"Unsupported policy selection: '{policy}'. Supported: P0, P1, P2, all")

            record = {
                "schema_version": "1.0.0",
                "mode": "OFFLINE_DEMO",
                "action_mode": "SIMULATED_OFFLINE",
                "device_name": self.artifacts.device_name,
                "row_index": row_idx,
                "manifest_id": self.artifacts.manifest_id,
                "feature_schema_hash": self.artifacts.feature_schema_hash,
                "detector_results": {
                    "isolation_forest": {
                        "score": s_if,
                        "threshold": self.artifacts.if_threshold,
                        "anomaly_decision": a_if,
                    },
                    "autoencoder": {
                        "seed": self.artifacts.ae_seed,
                        "architecture": self.artifacts.ae_architecture,
                        "score": s_ae,
                        "threshold": self.artifacts.ae_threshold,
                        "anomaly_decision": a_ae,
                    },
                    "detector_consensus": {
                        "c": c_val,
                        "agreement": bool(c_val == 1),
                        "semantic_role": "uncalibrated_model_agreement_reliability_proxy",
                    },
                },
                "context": {
                    "vulnerability_score_v": v,
                    "device_criticality_d": d,
                    "composite_risk_r": r,
                    "preset": context_preset,
                },
                "policy_decisions": policy_decisions,
                "policy_severities": policy_severities,
                "selected_policy": selected_policy,
                "final_action": final_action,
            }
            records.append(record)

        return records
