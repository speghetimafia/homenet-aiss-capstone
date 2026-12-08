"""Rootless S8-0 tests: the backend below stores state in Python dictionaries only."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import threading

import pytest

from homenet_aiss.executor.network_actions import (
    ActionError, ActionRequest, Authorization, Environment, FakeLedger, FakeCommandBackend,
    NetworkActionExecutor, NAMESPACE, INTERFACE,
)

NOW = datetime(2026, 12, 2, tzinfo=timezone.utc)


def FakeBackend():
    return FakeCommandBackend(Environment(NAMESPACE, 42, 1, frozenset({INTERFACE})))


def setup(*, backend=None, clock=lambda: NOW, ledger=None):
    fake = backend if backend is not None else FakeBackend()
    executor = NetworkActionExecutor(mode="LAB_EXECUTE", backend=fake, clock=clock, ledger=ledger)
    req = ActionRequest("LAB_001")
    auth = Authorization(req, 42, NOW + timedelta(minutes=10), approved=True)
    return executor, fake, req, auth


def test_default_dry_run_has_no_backend_calls():
    fake = FakeBackend()
    executor = NetworkActionExecutor(backend=fake)
    req = ActionRequest("LAB_001")
    receipt = executor.execute(req)
    assert (receipt.mode, receipt.status, receipt.effect) == ("DRY_RUN", "PROPOSED", "NO_SIDE_EFFECT")
    assert executor.execute(req) == receipt
    assert fake.calls == []


@pytest.mark.parametrize("change", [
    {"namespace": "host"}, {"namespace": "hn-aiss-receiver/../../host"},
    {"interface": "lo"}, {"source": "garbage"}, {"source": "::1"},
    {"source": "10.250.42.20"}, {"destination": "10.250.42.10"},
    {"protocol": "tcp"}, {"protocol": "icmp"}, {"ttl_seconds": 0},
    {"ttl_seconds": 301}, {"ttl_seconds": True}, {"action_id": "../bad"},
])
def test_reject_invalid_scope_before_backend(change):
    executor, fake, req, auth = setup()
    with pytest.raises(ActionError):
        executor.execute(replace(req, **change), auth)
    assert fake.calls == []


@pytest.mark.parametrize("variant", ["missing", "not-approved", "expired", "mismatch", "ttl", "naive"])
def test_execution_requires_exact_fresh_authorization(variant):
    executor, fake, req, auth = setup()
    variants = {"missing": None, "not-approved": replace(auth, approved=False),
                "expired": replace(auth, expires_at=NOW),
                "mismatch": replace(auth, action=replace(req, action_id="OTHER")),
                "ttl": replace(auth, expires_at=NOW + timedelta(seconds=1)),
                "naive": replace(auth, expires_at=datetime(2026, 12, 3))}
    with pytest.raises(ActionError):
        executor.execute(req, variants[variant])
    assert not any(c[0] == "apply" for c in fake.calls)


@pytest.mark.parametrize("env", [
    Environment("wrong", 42, 1, frozenset({INTERFACE})),
    Environment(NAMESPACE, 43, 1, frozenset({INTERFACE})),
    Environment(NAMESPACE, 42, 42, frozenset({INTERFACE})),
    Environment(NAMESPACE, 42, 1, frozenset({"lo"})),
])
def test_namespace_and_interface_mismatch_cannot_fallback(env):
    executor, fake, req, auth = setup()
    fake.env = env
    with pytest.raises(ActionError, match="identity"):
        executor.execute(req, auth)
    assert fake.calls == [("environment", NAMESPACE)]


def test_no_backend_means_no_real_execution():
    req = ActionRequest("LAB_001")
    executor = NetworkActionExecutor(mode="LAB_EXECUTE", clock=lambda: NOW)
    with pytest.raises(ActionError, match="real execution unavailable"):
        executor.execute(req, Authorization(req, 42, NOW + timedelta(minutes=1), True))


def test_arbitrary_injected_backend_is_rejected_before_any_method():
    class Impostor:
        def environment(self, namespace):
            raise AssertionError("must not be called")
    req = ActionRequest("LAB_001")
    executor = NetworkActionExecutor(mode="LAB_EXECUTE", backend=Impostor(), clock=lambda: NOW)
    with pytest.raises(ActionError, match="only the in-memory fake backend"):
        executor.execute(req, Authorization(req, 42, NOW + timedelta(minutes=1), True))


def test_fake_lifecycle_exact_scope_idempotency_and_rollback():
    executor, fake, req, auth = setup()
    receipt = executor.execute(req, auth)
    assert receipt.history == ("PROPOSED", "EXECUTED", "VERIFIED")
    assert receipt.effect == "FAKE_BACKEND_ONLY"
    assert receipt.expires_at == NOW + timedelta(seconds=30)
    assert ("apply", "LAB_001", receipt.owner, NAMESPACE, INTERFACE,
            "10.250.42.10", "10.250.42.20", "icmp-echo-request") in fake.calls
    before = list(fake.calls)
    assert executor.execute(req, auth) == receipt
    assert fake.calls == before
    with pytest.raises(ActionError, match="different request"):
        executor.execute(replace(req, ttl_seconds=31), replace(auth, action=replace(req, ttl_seconds=31)))
    rolled = executor.rollback(req.action_id)
    assert rolled.status == "ROLLED_BACK" and fake.objects == {} and fake.watchdogs == {}
    before = list(fake.calls)
    assert executor.rollback(req.action_id) == rolled
    assert fake.calls == before


@pytest.mark.parametrize("failure", ["arm", "apply", "partial"])
def test_failure_propagates_and_only_owned_partial_state_is_removed(failure):
    executor, fake, req, auth = setup()
    fake.fail = failure
    with pytest.raises(ActionError, match="failure") as raised:
        executor.execute(req, auth)
    assert raised.value.receipt.status == "FAILED"
    assert fake.objects == {} and fake.watchdogs == {}
    with pytest.raises(ActionError, match="failure"):
        executor.execute(req, auth)


def test_unarmed_watchdog_prevents_apply():
    executor, fake, req, auth = setup()
    fake.armed = False
    with pytest.raises(ActionError, match="watchdog not armed"):
        executor.execute(req, auth)
    assert not any(c[0] == "apply" for c in fake.calls)
    assert fake.watchdogs == {}


def test_existing_foreign_object_never_removed():
    executor, fake, req, auth = setup()
    fake.objects[req.action_id] = "foreign"
    with pytest.raises(ActionError, match="refusing"):
        executor.execute(req, auth)
    assert fake.objects[req.action_id] == "foreign"
    assert not any(c[0] == "remove" for c in fake.calls)


def test_foreign_replacement_and_namespace_swap_prevent_rollback():
    executor, fake, req, auth = setup()
    receipt = executor.execute(req, auth)
    fake.objects[req.action_id] = "foreign"
    with pytest.raises(ActionError, match="foreign"):
        executor.rollback(req.action_id)
    assert fake.objects[req.action_id] == "foreign"
    fake.objects[req.action_id] = receipt.owner
    fake.env = replace(fake.env, namespace_inode=43)
    with pytest.raises(ActionError, match="identity"):
        executor.rollback(req.action_id)
    assert fake.objects[req.action_id] == receipt.owner


def test_failed_rollback_keeps_fake_watchdog_and_can_be_retried():
    executor, fake, req, auth = setup()
    receipt = executor.execute(req, auth)
    fake.fail = "remove"
    with pytest.raises(ActionError, match="remove failure"):
        executor.rollback(req.action_id)
    assert fake.objects[req.action_id] == receipt.owner
    assert req.action_id in fake.watchdogs
    fake.fail = None
    assert executor.rollback(req.action_id).status == "ROLLED_BACK"


def test_expiry_recovery_from_shared_fake_ledger():
    ledger, fake = FakeLedger(), FakeBackend()
    executor, _, req, auth = setup(backend=fake, ledger=ledger)
    receipt = executor.execute(req, auth)
    resumed, _, _, _ = setup(backend=fake, ledger=ledger, clock=lambda: NOW + timedelta(seconds=31))
    with pytest.raises(ActionError, match="expired; recovery required"):
        resumed.execute(req, auth)
    assert resumed.recover_expired()[0].status == "ROLLED_BACK"
    assert fake.objects == {} and fake.watchdogs == {}
    assert resumed.recover_expired() == []
    assert receipt.effect == "FAKE_BACKEND_ONLY"


def test_fake_watchdog_models_coordinator_crash_and_preserves_foreign_state():
    executor, fake, req, auth = setup()
    receipt = executor.execute(req, auth)
    # Simulated independent watchdog tick: no executor call is involved.
    fake.simulate_watchdog_tick(receipt.expires_at)
    assert fake.objects == {} and fake.watchdogs == {}
    assert executor.rollback(req.action_id).status == "ROLLED_BACK"

    executor, fake, req, auth = setup()
    receipt = executor.execute(req, auth)
    fake.objects[req.action_id] = "foreign"
    fake.simulate_watchdog_tick(receipt.expires_at)
    assert fake.objects[req.action_id] == "foreign"


def test_expiry_during_watchdog_setup_prevents_apply():
    times = iter([NOW, NOW + timedelta(seconds=31)])
    executor, fake, req, auth = setup(clock=lambda: next(times))
    with pytest.raises(ActionError, match="expired before apply"):
        executor.execute(req, auth)
    assert not any(call[0] == "apply" for call in fake.calls)


def test_simultaneous_duplicate_is_serialized():
    executor, fake, req, auth = setup()
    results = []
    threads = [threading.Thread(target=lambda: results.append(executor.execute(req, auth))) for _ in range(2)]
    for thread in threads: thread.start()
    for thread in threads: thread.join(5)
    assert len(results) == 2 and results[0] == results[1]
    assert sum(call[0] == "apply" for call in fake.calls) == 1
