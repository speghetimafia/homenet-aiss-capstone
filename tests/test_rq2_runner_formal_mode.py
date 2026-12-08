"""Unit and fail-closed security tests for RQ2Runner formal final evaluation mode."""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import (
    ContractParityError,
    FinalTestAccessBlockedError,
)
from homenet_aiss.ledger.rq2_evidence_ledger import GOVERNED_CONTRACT_SHA256
from homenet_aiss.ledger.rq2_runner import RQ2Runner


def test_final_evaluation_blocked_when_authorization_false(tmp_path: Path) -> None:
    """Verify that RQ2Runner blocks instantiation in FINAL_EVALUATION mode when authorization gate is false."""
    repo_copy = tmp_path / "repo"
    repo_copy.mkdir()
    gates_dir = repo_copy / "research" / "gates"
    gates_dir.mkdir(parents=True)

    impl_gate = {
        "rq2_implementation_verified": True,
        "contract_sha256": GOVERNED_CONTRACT_SHA256,
    }
    with open(gates_dir / "rq2-implementation-verification.json", "w") as f:
        json.dump(impl_gate, f)

    auth_gate = {
        "status": "AWAITING_HUMAN_APPROVAL",
        "authorization": False,
        "final_test_access": "BLOCKED",
        "prerequisites": {"rq2_contract_sha256": GOVERNED_CONTRACT_SHA256},
    }
    with open(gates_dir / "rq2-final-execution-authorization.json", "w") as f:
        json.dump(auth_gate, f)

    with pytest.raises(FinalTestAccessBlockedError) as exc_info:
        RQ2Runner(execution_mode=ExecutionMode.FINAL_EVALUATION, repo_root=repo_copy)
    assert "Final-test access blocked" in str(exc_info.value) or "authorization is false" in str(exc_info.value)


def test_formal_runner_instantiates_with_live_gates() -> None:
    """Verify that RQ2Runner instantiates cleanly in FINAL_EVALUATION mode with live authorized gates."""
    runner = RQ2Runner(execution_mode=ExecutionMode.FINAL_EVALUATION)
    assert runner.execution_mode == ExecutionMode.FINAL_EVALUATION


def test_final_evaluation_blocked_when_impl_gate_missing(tmp_path: Path) -> None:
    """Verify that formal mode fails closed if implementation verification gate is missing."""
    repo_copy = tmp_path / "repo"
    repo_copy.mkdir()
    gates_dir = repo_copy / "research" / "gates"
    gates_dir.mkdir(parents=True)

    # Put authorization gate with true but no impl gate
    auth_gate = {
        "status": "HUMAN_APPROVED",
        "authorization": True,
        "final_test_access": "AUTHORIZED_FOR_SINGLE_GOVERNED_ATTEMPT",
        "prerequisites": {"rq2_contract_sha256": GOVERNED_CONTRACT_SHA256},
    }
    with open(gates_dir / "rq2-final-execution-authorization.json", "w") as f:
        json.dump(auth_gate, f)

    with pytest.raises(FinalTestAccessBlockedError) as exc_info:
        RQ2Runner(execution_mode=ExecutionMode.FINAL_EVALUATION, repo_root=repo_copy)
    assert "Implementation verification gate not found" in str(exc_info.value)


def test_final_evaluation_blocked_when_contract_sha_mismatch(tmp_path: Path) -> None:
    """Verify that formal mode fails closed if contract SHA in gate mismatches governed SHA."""
    repo_copy = tmp_path / "repo"
    repo_copy.mkdir()
    gates_dir = repo_copy / "research" / "gates"
    gates_dir.mkdir(parents=True)

    impl_gate = {
        "rq2_implementation_verified": True,
        "contract_sha256": "wrong_sha_hash",
    }
    with open(gates_dir / "rq2-implementation-verification.json", "w") as f:
        json.dump(impl_gate, f)

    with pytest.raises(ContractParityError) as exc_info:
        RQ2Runner(execution_mode=ExecutionMode.FINAL_EVALUATION, repo_root=repo_copy)
    assert "Implementation gate contract SHA mismatch" in str(exc_info.value)
