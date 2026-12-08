"""Rootless tc RATE_LIMIT driver tests."""

from __future__ import annotations

import pytest

from homenet_aiss.executor.network_actions import ActionError
from homenet_aiss.executor.tc_lab import (
    FakeTcBackend,
    RateLimitAuthorization,
    RateLimitExecutor,
    RateLimitRequest,
    rate_limit_commands,
)


def _request(action_id="rate-1", owner="a" * 32):
    return RateLimitRequest(action_id=action_id, owner=owner, rate_kbit=256, ttl_seconds=10)


def test_rate_limit_scope_and_argv_are_exact():
    request = _request()
    commands = rate_limit_commands(request)
    assert commands[0][:5] == ("/usr/bin/tc", "qdisc", "add", "dev", "ha-r0")
    assert "ingress" in commands[0]
    assert "10.250.42.10" in commands[1]
    assert "10.250.42.20" in commands[1]
    assert "256kbit" in commands[1]
    with pytest.raises(ActionError):
        rate_limit_commands(RateLimitRequest(action_id="bad", owner="b" * 32, rate_kbit=1))
    with pytest.raises(ActionError):
        rate_limit_commands(RateLimitRequest(action_id="bad", owner="b" * 32, rate_kbit=256, interface="eth0"))


def test_real_rate_limit_is_disabled_without_explicit_gate():
    with pytest.raises(ActionError, match="disabled"):
        RateLimitExecutor(FakeTcBackend()).execute(_request())


def test_fake_rate_limit_apply_verify_rollback_and_duplicate():
    backend = FakeTcBackend()
    request = _request()
    authorization = RateLimitAuthorization(request.owner, 222, 111, 4_000_000_000, approved=True)
    executor = RateLimitExecutor(backend, allow_apply=True, authorization=authorization)
    assert executor.execute(request)["status"] == "VERIFIED"
    assert executor.execute(request)["status"] == "IDEMPOTENT"
    assert backend.verify(request)
    assert executor.rollback(request.action_id)["status"] == "ROLLED_BACK"
    assert executor.rollback(request.action_id)["status"] == "NOOP"


def test_partial_apply_rolls_back_only_owned_object():
    backend = FakeTcBackend()
    backend.fail = "partial"
    request = _request()
    authorization = RateLimitAuthorization(request.owner, 222, 111, 4_000_000_000, approved=True)
    executor = RateLimitExecutor(backend, allow_apply=True, authorization=authorization)
    with pytest.raises(OSError, match="partial apply"):
        executor.execute(request)
    assert backend.objects == {}
    assert [call[0] for call in backend.calls] == ["apply", "remove"]


def test_foreign_object_is_not_removed():
    backend = FakeTcBackend()
    request = _request()
    foreign = _request(owner="b" * 32)
    backend.objects[request.action_id] = foreign
    with pytest.raises(OSError, match="foreign"):
        backend.remove(request)
    assert backend.objects[request.action_id] == foreign

