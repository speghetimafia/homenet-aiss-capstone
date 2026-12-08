"""
tests/test_capstone_completion_lock.py
Unit and regression tests for Capstone Requirements Traceability & Completion Lock audit.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_completion_lock_audit_artifacts_exist():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    md_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.md"
    plan_path = REPO_ROOT / ".planning/CAPSTONE_COMPLETION_PLAN.md"
    state_path = REPO_ROOT / ".planning/STATE.md"

    assert json_path.exists()
    assert md_path.exists()
    assert plan_path.exists()
    assert state_path.exists()


def test_completion_lock_counts_and_cross_artifact_consistency():
    """Verifies that JSON summary, matrix array, and STATE.md agree dynamically on exact counts."""
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    reqs = data["requirements_matrix"]
    stats = data["summary_statistics"]

    assert len(reqs) == stats["total_source_requirements_audited"]
    assert stats["total_source_requirements_audited"] == 37

    # Mandatory deadline counts derived from boolean flags
    assert stats["mandatory_before_live_demo"] == sum(1 for r in reqs if r["required_before_final_live_demo"] is True)
    assert stats["mandatory_before_final_paper"] == sum(1 for r in reqs if r["required_before_final_paper"] is True)
    assert stats["scientific_requirement_count"] == sum(1 for r in reqs if r["scientific_req"] is True)
    assert stats["capstone_demo_requirement_count"] == sum(1 for r in reqs if r["capstone_demo_req"] is True)

    # Status breakdown sum
    assert sum(stats["status_breakdown"].values()) == len(reqs)
    assert sum(stats["original_fulfillment_breakdown"].values()) == len(reqs)
    assert sum(stats["refined_governed_status_breakdown"].values()) == len(reqs)
    assert sum(stats["success_metric_status_breakdown"].values()) == len(reqs)

    # Check STATE.md contains the exact total
    state_text = (REPO_ROOT / ".planning/STATE.md").read_text(encoding="utf-8")
    assert f"{len(reqs)} source requirements" in state_text


def test_requirements_schema_and_uniqueness():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    reqs = data["requirements_matrix"]
    seen_ids = set()

    allowed_statuses = [
        "IMPLEMENTED_AND_VERIFIED",
        "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "PARTIALLY_IMPLEMENTED",
        "DESIGN_ONLY",
        "NOT_IMPLEMENTED",
        "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "DEFERRED_HARDWARE_UNAVAILABLE",
        "SUPERSEDED_BY_VALIDATED_DESIGN",
    ]
    allowed_classes = [
        "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE",
        "RESEARCH_REQUIRED",
        "DEMO_REQUIRED",
        "OPTIONAL_PRODUCTIZATION",
        "DEFERRED_WITH_JUSTIFICATION",
        "SUPERSEDED_WITH_DOCUMENTED_REASON",
    ]
    allowed_metric_statuses = [
        "MET_AS_WRITTEN",
        "MET_WITH_REFINED_TERMINOLOGY",
        "NOT_MET_AS_WRITTEN",
        "NOT_TESTED",
        "DEFERRED",
        "SCIENTIFICALLY_SUPERSEDED",
        "NOT_APPLICABLE",
    ]
    allowed_fulfillments = [
        "MET_AS_WRITTEN",
        "NOT_IMPLEMENTED_AS_WRITTEN",
        "PARTIALLY_IMPLEMENTED_AS_WRITTEN",
        "SCIENTIFICALLY_SUPERSEDED",
        "DEFERRED",
    ]

    for r in reqs:
        req_id = r["req_id"]
        assert req_id not in seen_ids, f"Duplicate requirement ID: {req_id}"
        seen_ids.add(req_id)

        assert r["current_status"] in allowed_statuses, f"Invalid status {r['current_status']} for {req_id}"
        assert r["primary_classification"] in allowed_classes, f"Invalid class {r['primary_classification']} for {req_id}"
        assert r["original_success_metric_status"] in allowed_metric_statuses, f"Invalid metric status for {req_id}"
        assert r["original_requirement_fulfillment"] in allowed_fulfillments, f"Invalid fulfillment status for {req_id}"

        # If IMPLEMENTED_AND_VERIFIED, ensure code + test files are explicitly provided
        if r["current_status"] == "IMPLEMENTED_AND_VERIFIED":
            assert len(r["current_implementation_files"]) > 0, f"{req_id} missing implementation files"
            assert len(r["current_validation_files"]) > 0, f"{req_id} missing validation files"


def test_scientific_truth_and_no_overclaims():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    reqs_by_id = {r["req_id"]: r for r in data["requirements_matrix"]}

    # 1. SM-01 / PROP-OBJ-1C must acknowledge NOT_MET_AS_WRITTEN at primary q=.01
    sm01 = reqs_by_id["PROP-OBJ-1C"]
    assert sm01["original_success_metric_status"] == "NOT_MET_AS_WRITTEN"
    assert sm01["original_requirement_fulfillment"] == "NOT_IMPLEMENTED_AS_WRITTEN"
    assert "H1 is NOT_SUPPORTED" in sm01["research_claim_impact"]
    assert "72.07" in sm01["research_claim_impact"]

    # 2. PRD-FR-07 (Exact CVE retrieval) must be NOT_IMPLEMENTED for exact CVE
    fr07 = reqs_by_id["PRD-FR-07"]
    assert fr07["current_status"] == "NOT_IMPLEMENTED"
    assert fr07["original_requirement_fulfillment"] == "NOT_IMPLEMENTED_AS_WRITTEN"
    assert fr07["original_success_metric_status"] == "SCIENTIFICALLY_SUPERSEDED"
    assert "EXACT_DEVICE_CVE_CVSS" in fr07["research_claim_impact"]
    assert reqs_by_id["PROP-OBJ-2B"]["current_status"] == "NOT_IMPLEMENTED"

    # 3. PRD-NFR-SCALE must NOT be marked MET_AS_WRITTEN or IMPLEMENTED_AND_VERIFIED
    scale_req = reqs_by_id["PRD-NFR-SCALE"]
    assert scale_req["current_status"] == "IMPLEMENTED_NOT_LIVE_VALIDATED"
    assert scale_req["original_success_metric_status"] == "NOT_TESTED"
    assert scale_req["original_requirement_fulfillment"] == "PARTIALLY_IMPLEMENTED_AS_WRITTEN"

    # 4. PRD-FR-08 original formula R = alpha*A + beta*V + gamma*D must NOT be marked MET_AS_WRITTEN
    fr08 = reqs_by_id["PRD-FR-08"]
    assert fr08["original_requirement_fulfillment"] == "NOT_IMPLEMENTED_AS_WRITTEN"
    assert fr08["original_success_metric_status"] == "SCIENTIFICALLY_SUPERSEDED"

    # 5. PRD-FR-02 (Live Flow Feature Extraction) must be NOT_IMPLEMENTED
    assert reqs_by_id["PRD-FR-02"]["current_status"] == "NOT_IMPLEMENTED"
    assert "LIVE" in reqs_by_id["PRD-FR-02"]["original_req_type"] or reqs_by_id["PRD-FR-02"]["original_req_type"] == "LIVE_FLOW_FEATURE_EXTRACTION"

    # 5b. REDIRECT must not be claimed as primary RQ2 evaluated action
    for req_id in ("PROP-OBJ-3A", "PRD-FR-10"):
        impact = reqs_by_id[req_id]["research_claim_impact"]
        assert "NOT_EVALUATED_AS_PRIMARY_RQ2_ACTION" in impact
        assert "All 4 tiers validated" not in impact
        assert "all four response tiers were validated" not in impact.lower()

    # 5c. PROP-OBJ-2A original risk-fusion formula superseded, governed design verified
    obj2a = reqs_by_id["PROP-OBJ-2A"]
    assert obj2a["original_requirement_fulfillment"] == "SCIENTIFICALLY_SUPERSEDED"
    assert obj2a["refined_governed_design_status"] == "IMPLEMENTED_AND_VERIFIED"

    # 6. PRD-NFR-PERF must NOT claim complete live E2E latency is verified
    assert reqs_by_id["PRD-NFR-PERF"]["current_status"] == "IMPLEMENTED_NOT_LIVE_VALIDATED"

    # 7. RQ3 retraining must remain deferred
    assert reqs_by_id["PROP-OBJ-4D"]["current_status"] == "DEFERRED_BY_RESEARCH_GOVERNANCE"
    assert reqs_by_id["PRD-FR-17"]["current_status"] == "DEFERRED_BY_RESEARCH_GOVERNANCE"

    # 8. RQ4 gate remains closed with frozen findings (STATE.md disclosure)
    state_text = (REPO_ROOT / ".planning/STATE.md").read_text(encoding="utf-8")
    assert "RQ4_CLOSED_WITH_FROZEN_FINDINGS" in state_text
    assert "RQ3 remains DEFERRED" in state_text
    assert "LIVE_115_FEATURE_EXTRACTION = NOT_IMPLEMENTED" in (
        REPO_ROOT / "research/audits/capstone-requirements-completion-lock.md"
    ).read_text(encoding="utf-8")


def test_audit_findings_separated_from_matrix():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    # Survey finding is stored under audit_findings, not inflating requirements_matrix
    req_ids = [r["req_id"] for r in data["requirements_matrix"]]
    assert "HW-SURVEY-EVALUATION" not in req_ids

    findings = {f["finding_id"]: f for f in data["audit_findings"]}
    assert findings["FINDING-SURVEY-AUDIT"]["status"] == "SURVEY_NOT_REQUIRED_BY_SOURCES"
    assert findings["FINDING-JETSON-HARDWARE"]["status"] == "DEFERRED_HARDWARE_UNAVAILABLE_ARM64_PORTABLE"
    assert findings["FINDING-RQ3-DEFERRED"]["status"] == "DEFERRED_BY_RESEARCH_GOVERNANCE"


def test_governance_authorization_states():
    json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))

    meta = data["audit_meta"]
    assert meta["b4_governance_status"] == "B4_FINAL_AWAITING_HUMAN_ACCEPTANCE"
    assert meta["b5_authorization_status"] == "B5_UNAUTHORIZED"
