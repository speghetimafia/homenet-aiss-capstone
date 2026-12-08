"""Regression tests for attempt_004 forensic CASE_A defects.

RQ2-REGR-001: Latency formal-path integration.
  The formal runner called timing_arrays_dict() which does not exist.
  The correct API is get_timing_arrays(). This test exercises the full chain:
    PolicyLatencyBenchmarkRunner.run_benchmark()
    -> PolicyLatencyBenchmarkResult.get_timing_arrays()
    -> RQ2EvidenceLedger.save_derived_latency_evidence()

RQ2-REGR-002: Primary-contrast serialization.
  Explicitly asserts delta_ucr/delta_acr/d_acs = P2 - P1 (not P2 - P0).

No final dataset access. Synthetic data only.
Classification: CASE_A = COMPUTATION_CORRECT_P2_MINUS_P1_REPORT_LABEL_WRONG
Forensic experiment: HN-AISS-R2-20260817-001 / attempt_004
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from homenet_aiss.benchmarking.policy_latency import PolicyLatencyBenchmarkRunner
from homenet_aiss.evaluation.policy_metrics import PolicyMetricsAccumulator
from homenet_aiss.ledger.rq2_evidence_ledger import RQ2EvidenceLedger


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_attempt_dir(tmp_path: Path) -> Path:
    """Creates minimal attempt directory with RUNNING manifest."""
    attempt_dir = tmp_path / "attempt_test"
    (attempt_dir / "manifests").mkdir(parents=True)
    (attempt_dir / "derived").mkdir(parents=True)
    (attempt_dir / "raw").mkdir(parents=True)
    (attempt_dir / "logs").mkdir(parents=True)
    (attempt_dir / "config").mkdir(parents=True)
    manifest = {
        "experiment_id": "TEST-EXP",
        "attempt_id": "attempt_test",
        "schema_version": "1.0.0",
        "status": "RUNNING",
        "start_utc": "2026-01-01T00:00:00+00:00",
        "completion_utc": None,
        "contract": {},
        "statistical_protocol": {},
        "provenance": {},
        "config": {},
    }
    with open(attempt_dir / "manifests" / "manifest.json", "w") as f:
        json.dump(manifest, f)
    return attempt_dir


def _make_mock_row(
    device_name: str,
    ground_truth: int,
    a: int,
    ae_decision: int,
    ae_seed: int = 42,
    index: int = 0,
    family: str | None = None,
    subtype: str | None = None,
):
    """Constructs a MatchedRowEvaluation from synthetic signals."""
    from homenet_aiss.evaluation.detector_adapter import DetectorSignals
    from homenet_aiss.evaluation.row_evaluator import MatchedRowEvaluator

    c_val = 1 if a == ae_decision else 0
    signals = DetectorSignals(
        device_name=device_name,
        ae_seed=ae_seed,
        a=a,
        if_decision=a,
        ae_decision=ae_decision,
        c=c_val,
        if_score=0.75 if a == 1 else 0.45,
        ae_score=0.08 if ae_decision == 1 else 0.02,
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    return MatchedRowEvaluator().evaluate_row(
        device_name=device_name,
        source_file_id=f"{device_name}_synthetic.csv",
        source_order_index=index,
        partition="SYNTHETIC_TEST",
        ground_truth=ground_truth,
        signals=signals,
        attack_family=family,
        attack_subtype=subtype,
    )


# ---------------------------------------------------------------------------
# RQ2-REGR-001: Latency formal-path integration regression
# ---------------------------------------------------------------------------

class TestLatencyFormalPathIntegration:
    """RQ2-REGR-001: Exercises the full latency chain that failed in attempt_004.

    attempt_004 failed post-streaming at step 6 with:
      AttributeError: 'PolicyLatencyBenchmarkResult' object has no attribute 'timing_arrays_dict'

    The fix: caller uses get_timing_arrays() (the actual public API).
    """

    def test_get_timing_arrays_reaches_ledger_no_attribute_error(self, tmp_path: Path) -> None:
        """Core regression: get_timing_arrays() must exist; arrays must reach ledger."""
        attempt_dir = _make_attempt_dir(tmp_path)
        ledger = RQ2EvidenceLedger()

        runner = PolicyLatencyBenchmarkRunner()
        latency_result = runner.run_benchmark(warmup_count=5, timed_count=10)

        # Corrected call — must NOT raise AttributeError
        timing_arrays = latency_result.get_timing_arrays()
        summary_data = latency_result.to_dict()

        # Step that was never reached in attempt_004
        summary_path, dist_path = ledger.save_derived_latency_evidence(
            attempt_dir,
            summary_data=summary_data,
            timing_arrays=timing_arrays,
        )

        assert summary_path.exists(), "policy_latency.json not written"
        assert dist_path.exists(), "policy_latency_arrays.npz not written"

    def test_timing_arrays_all_keys_present_and_correct_shape(self, tmp_path: Path) -> None:
        """All 7 timing array keys must be present in NPZ after ledger save."""
        attempt_dir = _make_attempt_dir(tmp_path)
        ledger = RQ2EvidenceLedger()

        runner = PolicyLatencyBenchmarkRunner()
        latency_result = runner.run_benchmark(warmup_count=5, timed_count=15)
        timing_arrays = latency_result.get_timing_arrays()

        _, dist_path = ledger.save_derived_latency_evidence(
            attempt_dir,
            summary_data=latency_result.to_dict(),
            timing_arrays=timing_arrays,
        )

        loaded = np.load(dist_path, allow_pickle=False)

        expected_keys = {
            "baseline_raw_ns",
            "p0_raw_ns",
            "p0_adjusted_ns",
            "p1_raw_ns",
            "p1_adjusted_ns",
            "p2_raw_ns",
            "p2_adjusted_ns",
        }
        assert set(loaded.files) == expected_keys, (
            f"Expected {expected_keys}, got {set(loaded.files)}"
        )
        # baseline + all policy arrays must have length = timed_count
        for key in expected_keys - {"baseline_raw_ns"}:
            assert len(loaded[key]) == 15, f"{key}: expected 15 elements"
        assert len(loaded["baseline_raw_ns"]) == 15

    def test_wrong_api_name_does_not_exist(self) -> None:
        """timing_arrays_dict() must NOT exist — documents the original defect name."""
        runner = PolicyLatencyBenchmarkRunner()
        result = runner.run_benchmark(warmup_count=2, timed_count=5)
        assert not hasattr(result, "timing_arrays_dict"), (
            "timing_arrays_dict() must NOT exist on PolicyLatencyBenchmarkResult. "
            "Correct API is get_timing_arrays(). Adding an alias requires governance review."
        )

    def test_policy_latency_json_schema_complete(self, tmp_path: Path) -> None:
        """JSON summary written to ledger must contain required schema fields."""
        attempt_dir = _make_attempt_dir(tmp_path)
        ledger = RQ2EvidenceLedger()

        runner = PolicyLatencyBenchmarkRunner()
        latency_result = runner.run_benchmark(warmup_count=5, timed_count=10)

        summary_path, _ = ledger.save_derived_latency_evidence(
            attempt_dir,
            summary_data=latency_result.to_dict(),
            timing_arrays=latency_result.get_timing_arrays(),
        )

        with open(summary_path) as f:
            saved = json.load(f)

        assert saved["benchmark_type"] == "POLICY_RULE_CPU_LATENCY"
        assert saved["scope"] == "SCALAR_POLICY_EVALUATION_ONLY"
        assert "p0" in saved
        assert "p1" in saved
        assert "p2" in saved
        assert "baseline_summary" in saved


# ---------------------------------------------------------------------------
# RQ2-REGR-002: Primary-contrast serialization regression
# ---------------------------------------------------------------------------

class TestPrimaryContrastSerializationRegression:
    """RQ2-REGR-002: delta metrics must equal P2-P1, not P2-P0.

    Forensic audit (CASE_A) proved the computation is correct.
    These regressions protect against future refactor errors.
    Synthetic data only. No attempt_004 outcome numbers used.
    """

    def test_delta_ucr_is_p2_minus_p1_not_p2_minus_p0(self) -> None:
        """delta_ucr == P2 - P1 and != P2 - P0 when P0 differs from P1."""
        rows = [
            _make_mock_row("Danmini_Doorbell", ground_truth=0, a=1, ae_decision=0, index=i)
            for i in range(200)
        ]

        accumulator = PolicyMetricsAccumulator(formal_mode=False)
        accumulator.update_batch(rows)
        summary = accumulator.finalize()

        seed_mac = summary.seed_macros[0]
        dev = seed_mac.device_benign[0]

        p0, p1, p2 = dev.ucr.p0, dev.ucr.p1, dev.ucr.p2
        delta_ucr = dev.delta_ucr

        assert delta_ucr == pytest.approx(p2 - p1), (
            f"delta_ucr must equal P2-P1={p2 - p1}, got {delta_ucr}"
        )
        if not np.isclose(p0, p1):
            assert not np.isclose(delta_ucr, p2 - p0), (
                f"delta_ucr={delta_ucr} must NOT equal P2-P0={p2 - p0}; "
                f"P0={p0} P1={p1} P2={p2}"
            )
        assert seed_mac.delta_ucr == pytest.approx(p2 - p1)

    def test_delta_acr_is_p2_minus_p1_not_p2_minus_p0(self) -> None:
        """delta_acr == P2 - P1 and != P2 - P0 when P0 differs from P1."""
        rows = [
            _make_mock_row(
                "Danmini_Doorbell", ground_truth=1, a=1, ae_decision=0,
                index=i, family="gafgyt", subtype="combo"
            )
            for i in range(100)
        ]

        accumulator = PolicyMetricsAccumulator(formal_mode=False)
        accumulator.update_batch(rows)
        summary = accumulator.finalize()

        dev = summary.seed_macros[0].device_attack[0]
        p0, p1, p2 = dev.acr.p0, dev.acr.p1, dev.acr.p2
        delta_acr = dev.delta_acr

        assert delta_acr == pytest.approx(p2 - p1), (
            f"delta_acr must equal P2-P1={p2 - p1}, got {delta_acr}"
        )
        if not np.isclose(p0, p1):
            assert not np.isclose(delta_acr, p2 - p0), (
                f"delta_acr={delta_acr} must NOT equal P2-P0={p2 - p0}; "
                f"P0={p0} P1={p1} P2={p2}"
            )

    def test_seed_macro_delta_ucr_matches_p2_minus_p1_serialization(self) -> None:
        """SeedMacroMetrics.delta_ucr (which is serialized as delta_ucr_observed) == P2 - P1."""
        rows = (
            [_make_mock_row("Danmini_Doorbell", ground_truth=0, a=1, ae_decision=0, index=i) for i in range(200)]
            + [_make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=i) for i in range(200, 500)]
        )

        accumulator = PolicyMetricsAccumulator(formal_mode=False)
        accumulator.update_batch(rows)
        seed_mac = accumulator.finalize().seed_macros[0]

        macro_p0 = seed_mac.macro_ucr.p0
        macro_p1 = seed_mac.macro_ucr.p1
        macro_p2 = seed_mac.macro_ucr.p2
        serialized_delta = seed_mac.delta_ucr  # -> statistical_summary.json delta_ucr_observed

        assert serialized_delta == pytest.approx(macro_p2 - macro_p1), (
            f"delta_ucr_observed must be macro_ucr.p2 - macro_ucr.p1. "
            f"Got {serialized_delta}, expected {macro_p2 - macro_p1}"
        )
        if not np.isclose(macro_p0, macro_p1, atol=1e-10):
            assert not np.isclose(serialized_delta, macro_p2 - macro_p0, atol=1e-10), (
                f"Serialized delta_ucr={serialized_delta} must NOT equal "
                f"P2-P0={macro_p2 - macro_p0}. Primary contrast is P2-P1."
            )

    def test_d_acs_is_p2_minus_p1_for_benign_and_attack(self) -> None:
        """d_acs = P2 - P1 for both benign and attack rows; not P2 - P0."""
        benign_row = _make_mock_row("Danmini_Doorbell", ground_truth=0, a=1, ae_decision=0, index=0)
        attack_row = _make_mock_row(
            "Danmini_Doorbell", ground_truth=1, a=1, ae_decision=0,
            index=1, family="gafgyt", subtype="combo"
        )

        for row in (benign_row, attack_row):
            p1_acs = sum(ctx.p1_action_weight * ctx.within_unit_weight for ctx in row.context_results)
            p2_acs = sum(ctx.p2_action_weight * ctx.within_unit_weight for ctx in row.context_results)
            p0_acs = sum(ctx.p0_action_weight * ctx.within_unit_weight for ctx in row.context_results)

            assert row.d_acs == pytest.approx(p2_acs - p1_acs), (
                f"d_acs must be P2-P1 for ground_truth={row.ground_truth}"
            )
            if not np.isclose(p0_acs, p1_acs, atol=1e-12):
                assert not np.isclose(row.d_acs, p2_acs - p0_acs, atol=1e-12), (
                    f"d_acs={row.d_acs} must NOT equal P2-P0={p2_acs - p0_acs}"
                )
