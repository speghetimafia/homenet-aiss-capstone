"""Rootless deception, evidence and REDIRECT boundary tests."""

from __future__ import annotations

from datetime import datetime, timezone
from dataclasses import replace
import json
import socket

import pytest

from homenet_aiss.deception.contracts import (
    DeceptionContractError,
    DeceptionGroundTruth,
    DeceptionInteraction,
    IsolationContract,
    RedirectProposal,
)
from homenet_aiss.deception.evidence import DeceptionEvidenceError, DeceptionEvidenceStore
from homenet_aiss.deception.provider import LoopbackDeceptionProvider
from homenet_aiss.deception.redirect import RedirectGateway


def _isolation(*, allow_redirect: bool = False) -> IsolationContract:
    return IsolationContract(
        namespace="hn-aiss-deception",
        namespace_inode=222,
        host_namespace_inode=111,
        approved_redirect_cidrs=("192.0.2.0/24",),
        allow_redirect=allow_redirect,
    )


def _interaction(interaction_id: str = "interaction-1") -> DeceptionInteraction:
    return DeceptionInteraction(
        interaction_id=interaction_id,
        session_id="session-1",
        event_type="REQUEST",
        observed_at_utc="2026-12-04T00:00:00+00:00",
        source_identity="127.0.0.1",
        payload_sha256="a" * 64,
        ground_truth=DeceptionGroundTruth.UNKNOWN,
    )


def test_isolation_contract_rejects_host_identity_and_default_route():
    with pytest.raises(DeceptionContractError, match="differ from host"):
        IsolationContract("hn-aiss-deception", 1, 1).validate()
    with pytest.raises(DeceptionContractError, match="default route"):
        IsolationContract("hn-aiss-deception", 2, 1, protected_cidrs=("0.0.0.0/0",)).validate()


def test_evidence_is_append_only_idempotent_and_sealable(tmp_path):
    store = DeceptionEvidenceStore(tmp_path / "evidence")
    first = store.append(_interaction())
    assert first["event_digest_sha256"]
    assert store.append(_interaction()) == first
    with pytest.raises(DeceptionEvidenceError, match="different content"):
        store.append(replace(_interaction(), source_identity="192.0.2.9"))
    assert store.health()["integrity"] == "VERIFIED"
    manifest = store.seal(experiment_id="M2-ROOTLESS-001", git_commit="a" * 40, isolation=_isolation().as_dict())
    assert manifest["event_count"] == 1
    assert json.loads((tmp_path / "evidence" / "evidence-manifest.json").read_text())["integrity"] == "VERIFIED"
    restarted = DeceptionEvidenceStore(tmp_path / "evidence")
    assert restarted.list()[1] == 1


def test_evidence_seal_fails_closed_after_tampering(tmp_path):
    store = DeceptionEvidenceStore(tmp_path / "evidence")
    store.append(_interaction())
    path = tmp_path / "evidence" / "interactions.jsonl"
    path.write_text(path.read_text().replace('"source_identity":"127.0.0.1"', '"source_identity":"192.0.2.9"'), encoding="utf-8")
    assert store.health()["integrity"] == "FAILED"
    with pytest.raises(DeceptionEvidenceError, match="cannot seal"):
        store.seal(experiment_id="M2-TAMPER-001", git_commit="a" * 40, isolation=_isolation().as_dict())


def test_loopback_provider_starts_bounds_and_stops_without_privilege(tmp_path):
    evidence = DeceptionEvidenceStore(tmp_path / "evidence")
    provider = LoopbackDeceptionProvider(isolation=_isolation(), evidence=evidence)
    health = provider.start()
    assert health["state"] == "RUNNING"
    assert health["bind"] == "127.0.0.1"
    with socket.create_connection(("127.0.0.1", health["ports"]["ssh"]), timeout=1.0) as client:
        assert client.recv(128).startswith(b"SSH-2.0-")
        client.sendall(b"not-a-shell-command\n")
    stopped = provider.stop()
    assert stopped["state"] == "STOPPED"
    assert evidence.health()["event_count"] == 1
    assert provider.health()["state"] == "STOPPED"


def test_redirect_defaults_to_dry_run_and_is_idempotent():
    isolation = _isolation(allow_redirect=True)
    proposal = RedirectProposal(
        action_id="redirect-1",
        event_id="event-1",
        session_id="session-1",
        source_identity="10.250.42.10",
        original_destination="10.250.42.20",
        redirect_destination="192.0.2.20",
        namespace=isolation.namespace,
        interface="ha-r0",
    )
    gateway = RedirectGateway(isolation=isolation)
    first = gateway.submit(proposal)
    assert first.status == "PROPOSED"
    assert first.effect == "NO_NETWORK_EFFECT"
    assert gateway.submit(proposal) == first
    with pytest.raises(DeceptionContractError, match="protected network"):
        RedirectProposal(**{**proposal.__dict__, "redirect_destination": "10.0.0.9"}).validate(isolation)

    with pytest.raises(DeceptionContractError, match="approved deception scope"):
        RedirectProposal(**{**proposal.__dict__, "redirect_destination": "198.51.100.20"}).validate(isolation)


def test_redirect_lab_execute_requires_explicit_authorization():
    isolation = _isolation(allow_redirect=True)
    proposal = RedirectProposal(
        action_id="redirect-2", event_id="event-2", session_id="session-2", source_identity="10.250.42.10",
        original_destination="10.250.42.20", redirect_destination="192.0.2.21", namespace=isolation.namespace,
        interface="ha-r0", execution_mode="LAB_EXECUTE",
    )
    with pytest.raises(DeceptionContractError, match="authorization"):
        proposal.validate(isolation)


def test_redirect_lab_execute_requires_isolation_enablement():
    isolation = _isolation(allow_redirect=False)
    proposal = RedirectProposal(
        action_id="redirect-3", event_id="event-3", session_id="session-3", source_identity="10.250.42.10",
        original_destination="10.250.42.20", redirect_destination="192.0.2.22", namespace=isolation.namespace,
        interface="ha-r0", execution_mode="LAB_EXECUTE", authorization_reference="R3-REDIRECT-001",
    )
    with pytest.raises(DeceptionContractError, match="disabled"):
        proposal.validate(isolation)
