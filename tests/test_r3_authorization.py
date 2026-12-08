"""Rootless tests for the two-stage disposable R3 authorization boundary."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from homenet_aiss.ingestion.r3_authorization import (
    AuthorizationBundle,
    AuthorizationError,
    PostCreationIdentitySeal,
    PreCreationApproval,
)
from homenet_aiss.ingestion.r3_lab import DisposableTopologyController, TopologyPlan


COMMIT = "a" * 64
GIT_COMMIT = "a" * 40
FILTER = "ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20"


class FakeBackend:
    def __init__(self, fail_at: int | None = None):
        self.calls: list[tuple[str, ...]] = []
        self.fail_at = fail_at

    def execute(self, argv: tuple[str, ...]) -> None:
        if self.fail_at is not None and len(self.calls) == self.fail_at:
            raise RuntimeError("injected backend failure")
        self.calls.append(argv)


def _approval(plan: TopologyPlan, *, approved: bool = True, expires: str = "2030-01-01T00:00:00Z") -> PreCreationApproval:
    return PreCreationApproval(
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
        expires_at_utc=expires,
        approved=approved,
    )


def _bundle(tmp_path: Path, *, approved: bool = True) -> AuthorizationBundle:
    plan = TopologyPlan()
    pre = _approval(plan, approved=approved)
    seal = PostCreationIdentitySeal(
        pre_creation_digest=pre.digest(),
        host_namespace_inode=99,
        namespace_inodes={name: index + 100 for index, name in enumerate(pre.namespace_names)},
        interfaces={name: {"namespace": plan.receiver_namespace if name == plan.receiver_veth else plan.gateway_namespace, "ifindex": str(index + 1), "mac": f"02:00:00:00:00:{index + 1:02x}"} for index, name in enumerate(pre.veth_interfaces)},
        addresses={
            plan.source_namespace: (plan.source_address,),
            plan.gateway_namespace: (plan.gateway_source_address, plan.gateway_receiver_address),
            plan.receiver_namespace: (plan.receiver_address,),
        },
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


def test_pre_creation_requires_explicit_approval_and_expiry():
    plan = TopologyPlan()
    with pytest.raises(AuthorizationError):
        _approval(plan, approved=False).validate(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))
    with pytest.raises(AuthorizationError):
        _approval(plan, expires="2028-01-01T00:00:00Z").validate(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))


def test_pre_creation_accepts_actual_git_sha1_length():
    plan = TopologyPlan()
    approval = _approval(plan)
    approval = PreCreationApproval(**{key: value for key, value in approval.as_dict().items() if key != "schema"} | {"commit_sha": GIT_COMMIT})
    approval.validate(current_commit=GIT_COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))


def test_bundle_requires_post_creation_identity_seal(tmp_path):
    plan = TopologyPlan()
    pre = _approval(plan)
    assert not AuthorizationBundle(pre).can_execute(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))
    bundle = _bundle(tmp_path)
    assert bundle.can_execute(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))
    assert not bundle.can_execute(current_commit="f" * 64, now=datetime(2029, 1, 2, tzinfo=timezone.utc))


def test_identity_seal_digest_tampering_fails_closed(tmp_path):
    bundle = _bundle(tmp_path)
    seal = bundle.post_creation
    assert seal is not None
    tampered_payload = {key: value for key, value in seal.as_dict().items() if key != "schema"}
    tampered = PostCreationIdentitySeal(**{**tampered_payload, "pre_creation_digest": "e" * 64})
    assert not AuthorizationBundle(bundle.pre_creation, tampered).can_execute(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))


def test_host_namespace_identity_cannot_alias_disposable_namespace(tmp_path):
    bundle = _bundle(tmp_path)
    seal = bundle.post_creation
    assert seal is not None
    payload = {key: value for key, value in seal.as_dict().items() if key != "schema"}
    bad = PostCreationIdentitySeal(**{**payload, "host_namespace_inode": 100})
    assert not AuthorizationBundle(bundle.pre_creation, bad).can_execute(current_commit=COMMIT, now=datetime(2029, 1, 2, tzinfo=timezone.utc))


def test_authorization_is_immutable_on_disk(tmp_path):
    bundle = _bundle(tmp_path)
    path = tmp_path / "approval.json"
    bundle.pre_creation.write_atomic(path)
    with pytest.raises(FileExistsError):
        bundle.pre_creation.write_atomic(path)


def test_topology_plan_is_argv_only_and_has_no_host_mutation():
    commands = TopologyPlan().commands()
    assert commands
    assert all(isinstance(command, tuple) for command in commands)
    assert all("-c" not in command and "sh" not in command for command in commands)
    assert not any(command[:3] == ("ip", "route", "add") for command in commands)
    assert not any("iptables" in item or item == "nft" for command in commands for item in command)


def test_topology_controller_allows_precreation_only_and_blocks_capture_without_seal(tmp_path):
    plan = TopologyPlan()
    pre = _approval(plan)
    controller = DisposableTopologyController(AuthorizationBundle(pre), plan)
    backend = FakeBackend()
    controller.apply(backend, current_commit=COMMIT)
    with pytest.raises(AuthorizationError):
        controller.capture_ready(current_commit=COMMIT)


def test_topology_controller_records_only_owned_commands_and_rolls_back(tmp_path):
    bundle = _bundle(tmp_path)
    controller = DisposableTopologyController(bundle)
    backend = FakeBackend()
    applied = controller.apply(backend, current_commit=COMMIT)
    assert applied == TopologyPlan().commands()
    removed = controller.rollback(backend)
    assert removed
    assert all(command[0:3] == ("ip", "link", "delete") or command[0:4] == ("ip", "netns", "del", command[3]) for command in removed)
    assert controller.rollback(backend) == ()


def test_partial_backend_failure_does_not_claim_success(tmp_path):
    bundle = _bundle(tmp_path)
    controller = DisposableTopologyController(bundle)
    with pytest.raises(RuntimeError):
        controller.apply(FakeBackend(fail_at=2), current_commit=COMMIT)
