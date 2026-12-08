"""Rootless tests for Stage-A preparation and callback wiring."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from homenet_aiss.ingestion.r3_authorization import AuthorizationBundle, AuthorizationError, PostCreationIdentitySeal, PreCreationApproval
from homenet_aiss.ingestion.r3_lab import TopologyPlan
from homenet_aiss.ingestion.r3_stage_a import StageAConfig, StageARunner


COMMIT = "a" * 64
FILTER = "ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20"


def _bundle(tmp_path: Path) -> AuthorizationBundle:
    plan = TopologyPlan()
    pre = PreCreationApproval(
        experiment_id="R3-STAGE-A-TEST",
        commit_sha=COMMIT,
        namespace_names=(plan.source_namespace, plan.gateway_namespace, plan.receiver_namespace),
        veth_interfaces=(plan.source_veth, plan.gateway_source_veth, plan.gateway_receiver_veth, plan.receiver_veth),
        private_cidrs=("10.250.42.0/29", "10.250.42.8/29", "10.250.42.16/29"),
        allowed_commands=plan.commands(),
        max_duration_seconds=30,
        rollback_procedure="delete only recorded namespaces and veths in reverse order",
        host_baseline_sha256="b" * 64,
        operator="operator@example.invalid",
        approved_at_utc="2029-01-01T00:00:00Z",
        expires_at_utc="2030-01-01T00:00:00Z",
        approved=True,
    )
    seal = PostCreationIdentitySeal(
        pre_creation_digest=pre.digest(),
        host_namespace_inode=99,
        namespace_inodes={name: index + 100 for index, name in enumerate(pre.namespace_names)},
        interfaces={name: {"namespace": plan.receiver_namespace if name == plan.receiver_veth else plan.gateway_namespace, "ifindex": str(index + 1), "mac": f"02:00:00:00:00:{index + 1:02x}"} for index, name in enumerate(pre.veth_interfaces)},
        addresses={plan.source_namespace: (plan.source_address,), plan.gateway_namespace: (plan.gateway_source_address, plan.gateway_receiver_address), plan.receiver_namespace: (plan.receiver_address,)},
        routes={name: () for name in pre.namespace_names},
        capture_executable="/usr/bin/tcpdump",
        capture_executable_sha256="c" * 64,
        capture_library="/usr/lib/libpcap.so",
        capture_library_sha256="d" * 64,
        bpf_filter=FILTER,
        evidence_dir=str(tmp_path / "evidence"),
        cleanup_identity="cleanup-r3-stage-a-v1",
        watchdog_identity="watchdog-r3-stage-a-v1",
        sealed_at_utc="2029-01-01T00:00:01Z",
    )
    return AuthorizationBundle(pre, seal)


class NoSocketSniffer:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.is_running = False

    def start(self):
        return None

    def stop(self):
        return None


def test_stage_a_prepare_refuses_missing_identity_seal(tmp_path):
    plan = TopologyPlan()
    pre = next(iter([_bundle(tmp_path).pre_creation]))
    runner = StageARunner(AuthorizationBundle(pre), StageAConfig(evidence_dir=tmp_path), current_commit=COMMIT)
    with pytest.raises(AuthorizationError):
        runner.prepare()

def test_stage_a_rootless_fake_capture_seals_inconclusive_evidence(tmp_path):
    bundle = _bundle(tmp_path)
    config = StageAConfig(evidence_dir=tmp_path / "evidence", session_id="R3-STAGE-A-ROOTLESS", max_duration_seconds=0.1)
    runner = StageARunner(bundle, config, current_commit=COMMIT, sniffer_factory=NoSocketSniffer)
    evidence = runner.run()
    assert evidence.exists()
    assert "R3-STAGE-A-ROOTLESS" in evidence.name
    assert "INCONCLUSIVE" in evidence.read_text()


def test_stage_a_rejects_interface_sealed_in_wrong_namespace(tmp_path):
    bundle = _bundle(tmp_path)
    seal = bundle.post_creation
    assert seal is not None
    payload = {key: value for key, value in seal.as_dict().items() if key != "schema"}
    interfaces = dict(payload["interfaces"])
    interfaces["ha-r0"] = {**interfaces["ha-r0"], "namespace": "hn-aiss-source"}
    from homenet_aiss.ingestion.r3_authorization import PostCreationIdentitySeal

    bad = PostCreationIdentitySeal(**{**payload, "interfaces": interfaces})
    runner = StageARunner(AuthorizationBundle(bundle.pre_creation, bad), StageAConfig(evidence_dir=tmp_path), current_commit=COMMIT)
    with pytest.raises(AuthorizationError):
        runner.prepare()
# End of rootless Stage-A tests.
__all__ = ()
