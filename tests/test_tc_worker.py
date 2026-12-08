"""Rootless durable tc lease/watchdog lifecycle tests."""

from dataclasses import replace

import pytest

from homenet_aiss.executor.network_actions import ActionError
from homenet_aiss.executor.tc_lab import FakeTcBackend
from homenet_aiss.executor.tc_worker import journal, recover, row, serve, submit, tick
from homenet_aiss.executor.tc_lab import RateLimitRequest


def request():
    return RateLimitRequest("tc-worker-1", "a" * 32, 256, 4)


def test_worker_persists_apply_expiry_and_idempotent_recovery(tmp_path):
    backend = FakeTcBackend()
    path = tmp_path / "tc.sqlite3"
    with journal(path) as db:
        submit(db, request(), wall=100.0, boot=100.0)
        tick(db, backend, wall=lambda: 101.0, boot=lambda: 101.0)
        assert row(db)["state"] == "ACTIVE"
        assert backend.verify(request())
        tick(db, backend, wall=lambda: 105.0, boot=lambda: 105.0)
        assert row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"
        assert backend.objects == {}
        recover(db, backend)
        assert row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"


def test_worker_rejects_duplicate_and_foreign_cleanup(tmp_path):
    backend = FakeTcBackend()
    path = tmp_path / "tc.sqlite3"
    with journal(path) as db:
        submit(db, request())
        with pytest.raises(ActionError, match="already exists"):
            submit(db, request())
    foreign = replace(request(), owner="b" * 32)
    backend.objects[request().action_id] = foreign
    with journal(path) as db:
        with pytest.raises(OSError, match="foreign"):
            recover(db, backend)
        assert row(db)["state"] == "RECOVERY_FAILED"
        assert backend.objects[request().action_id] == foreign


def test_worker_partial_apply_records_failure_and_removes_owned_object(tmp_path):
    backend = FakeTcBackend()
    backend.fail = "partial"
    path = tmp_path / "tc.sqlite3"
    with journal(path) as db:
        submit(db, request())
        with pytest.raises(OSError, match="partial"):
            tick(db, backend)
        assert backend.objects == {}
        assert row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"


def test_worker_waits_for_controller_intent_before_exiting(tmp_path):
    backend = FakeTcBackend()
    path = tmp_path / "tc.sqlite3"
    with journal(path) as db:
        submitted = False

        def pause(_):
            nonlocal submitted
            if not submitted:
                import time
                submit(db, request(), wall=time.time(), boot=time.monotonic())
                submitted = True

        serve(db, backend, pause=pause, intent_wait_seconds=1.0)
        assert row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"

