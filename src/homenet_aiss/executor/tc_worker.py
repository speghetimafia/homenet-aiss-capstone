"""Durable, independently runnable tc RATE_LIMIT lease worker.

The FastAPI process never starts this worker.  A controller writes one exact
intent to a private SQLite journal, then a separately supervised worker owns
apply, expiry and owner-scoped removal.  The production command backend is
injected so all lifecycle tests remain rootless.
"""

from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import sqlite3
import time
from typing import Callable

from .network_actions import ActionError
from .tc_lab import RateLimitRequest, TcBackend


TERMINAL = {"OBJECT_ABSENCE_VERIFIED", "CANCELLED"}
ACTIVE = {"INSTALLING", "ACTIVE", "RECOVERY_FAILED"}


def elapsed() -> float:
    return time.clock_gettime(time.CLOCK_BOOTTIME)


@contextmanager
def journal(path: Path | str):
    db = sqlite3.connect(path, timeout=4)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA synchronous=FULL")
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS action (
                slot INTEGER PRIMARY KEY CHECK(slot=1),
                request TEXT NOT NULL,
                state TEXT NOT NULL,
                deadline REAL NOT NULL,
                boot_deadline REAL NOT NULL,
                cancel INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS events (
                sequence INTEGER PRIMARY KEY,
                epoch REAL NOT NULL,
                state TEXT NOT NULL,
                detail TEXT
            );
            """
        )
        yield db
    finally:
        db.close()


def row(db: sqlite3.Connection):
    return db.execute("SELECT * FROM action WHERE slot=1").fetchone()


def _record(db: sqlite3.Connection, state: str, detail: str | None = None) -> None:
    db.execute("UPDATE action SET state=? WHERE slot=1", (state,))
    db.execute(
        "INSERT INTO events(epoch,state,detail) VALUES (?,?,?)",
        (time.time(), state, detail),
    )


def submit(
    db: sqlite3.Connection,
    request: RateLimitRequest,
    *,
    wall: float | None = None,
    boot: float | None = None,
) -> None:
    request.validate()
    wall = time.time() if wall is None else wall
    boot = elapsed() if boot is None else boot
    with db:
        db.execute("BEGIN IMMEDIATE")
        if row(db) is not None:
            raise ActionError("rate-limit action already exists")
        db.execute(
            "INSERT INTO action(request,state,deadline,boot_deadline,cancel) VALUES (?,?,?,?,0)",
            (json.dumps(request.__dict__, sort_keys=True), "QUEUED", wall + request.ttl_seconds, boot + request.ttl_seconds),
        )
        _record(db, "QUEUED")


def _request(current) -> RateLimitRequest:
    try:
        request = RateLimitRequest(**json.loads(current["request"]))
        request.validate()
        return request
    except (TypeError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise ActionError("rate-limit journal is corrupt") from exc


def recover(db: sqlite3.Connection, backend: TcBackend) -> None:
    current = row(db)
    if current is None or current["state"] in TERMINAL:
        return
    request = _request(current)
    try:
        backend.remove(request)
    except Exception as exc:
        with db:
            _record(db, "RECOVERY_FAILED", str(exc))
        raise
    with db:
        _record(db, "OBJECT_ABSENCE_VERIFIED", "owned tc object removed and absence verified")


def tick(
    db: sqlite3.Connection,
    backend: TcBackend,
    *,
    wall: Callable[[], float] = time.time,
    boot: Callable[[], float] = elapsed,
) -> None:
    current = row(db)
    if current is None:
        return
    state = current["state"]
    request = _request(current)
    if state == "QUEUED":
        if current["cancel"]:
            recover(db, backend)
            return
        if current["deadline"] <= wall() or current["boot_deadline"] <= boot():
            recover(db, backend)
            return
        with db:
            _record(db, "INSTALLING")
        try:
            backend.apply(request)
            if not backend.verify(request):
                raise ActionError("tc read-back verification failed")
            with db:
                _record(db, "ACTIVE")
        except Exception as exc:
            with db:
                _record(db, "RECOVERY_FAILED", f"apply failed: {exc}")
            try:
                recover(db, backend)
            except Exception:
                pass
            raise
    elif state == "ACTIVE":
        if current["cancel"] or current["deadline"] <= wall() or current["boot_deadline"] <= boot():
            recover(db, backend)
    elif state == "RECOVERY_FAILED":
        recover(db, backend)
    elif state not in TERMINAL:
        raise ActionError("unexpected rate-limit journal state")


def serve(
    db: sqlite3.Connection,
    backend: TcBackend,
    *,
    pause: Callable[[float], None] = time.sleep,
    stop: Callable[[], bool] | None = None,
    intent_wait_seconds: float = 30.0,
) -> None:
    """Run as a separate supervised process until the lease is terminal."""
    stop = stop or (lambda: False)
    deadline = time.monotonic() + intent_wait_seconds
    while not stop():
        if row(db) is None:
            if time.monotonic() >= deadline:
                raise ActionError("no rate-limit intent arrived before worker readiness deadline")
            pause(0.1)
            continue
        tick(db, backend)
        current = row(db)
        if current["state"] in TERMINAL:
            return
        pause(0.1)

