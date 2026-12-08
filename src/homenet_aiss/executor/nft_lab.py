"""Disabled S8-1 Linux operator tooling: durable plans, never firewall actuation.

An nft driver and an independently verified crash-safe watchdog do not exist.
No approval flag can make this module invoke a firewall or enter a namespace.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import stat
import sys
from datetime import datetime, timezone

from homenet_aiss.executor.network_actions import ActionRequest, ActionError, _validate

MAX_JOURNAL = 1024 * 1024


def preflight() -> dict:
    """Inspect only fixed namespace descriptors; not an isolation or R3 check."""
    result = {'mode': 'LAB_ENFORCEMENT', 'status': 'NOT_AVAILABLE', 'apply_enabled': False,
              'namespace': 'hn-aiss-receiver', 'interface': 'ha-r0',
              'namespace_identity': 'NOT_VERIFIED', 'watchdog': 'NOT_AVAILABLE',
              'reason': 'No independently verified expiry, privileged driver or rollback worker'}
    fd = None
    try:
        current = os.stat('/proc/self/ns/net').st_ino
        fd = os.open('/run/netns/hn-aiss-receiver', os.O_RDONLY | os.O_NOFOLLOW)
        target = os.fstat(fd).st_ino
        result['namespace_identity'] = 'SAME_AS_PROCESS_REJECTED' if target == current else 'DIFFERENT_FROM_PROCESS_UNVERIFIED'
        result['namespace_inode'] = target
        result['process_namespace_inode'] = current
    except OSError:
        result['namespace_identity'] = 'NOT_AVAILABLE'
    finally:
        if fd is not None:
            os.close(fd)
    return result


def _locked(path: Path):
    """Create/open a private append journal with an interprocess exclusive lock."""
    if not path.is_absolute() or path.name in ('', '.', '..') or path.parent.resolve() != path.parent:
        raise ActionError('journal must be an absolute path in a real directory')
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        ds = os.fstat(directory)
        if ds.st_uid != os.getuid() or ds.st_mode & 0o077:
            raise ActionError('journal directory must be owner-only')
        fd = os.open(path.name, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=directory)
        try:
            fs = os.fstat(fd)
            if not stat.S_ISREG(fs.st_mode) or fs.st_uid != os.getuid() or fs.st_nlink != 1 or fs.st_mode & 0o077:
                raise ActionError('journal must be a private, owned regular file')
            fcntl.flock(fd, fcntl.LOCK_EX)
            return fd
        except BaseException:
            os.close(fd)
            raise
    finally:
        os.close(directory)


def _read(fd: int) -> list[dict]:
    os.lseek(fd, 0, os.SEEK_SET)
    data = os.read(fd, MAX_JOURNAL + 1)
    if len(data) > MAX_JOURNAL or (data and not data.endswith(b'\n')):
        raise ActionError('journal is oversized or incomplete')
    try:
        rows = [json.loads(line) for line in data.splitlines()]
        if any(not isinstance(row, dict) or row.get('schema') != 'S8_PLAN_V1' for row in rows):
            raise ValueError('unexpected journal schema')
        return rows
    except (ValueError, TypeError, UnicodeError) as exc:
        raise ActionError('journal is malformed') from exc


def inspect(path: Path) -> list[dict]:
    fd = _locked(path)
    try:
        return _read(fd)
    finally:
        os.close(fd)


def plan(path: Path, request: ActionRequest) -> dict:
    _validate(request)
    fd = _locked(path)
    try:
        rows = _read(fd)
        scope = {'namespace': request.namespace, 'interface': request.interface, 'source': request.source,
                 'destination': request.destination, 'protocol': request.protocol, 'ttl_seconds': request.ttl_seconds}
        for row in rows:
            if row.get('action_id') == request.action_id:
                if row.get('scope') != scope:
                    raise ActionError('action ID conflicts with existing plan')
                return row
        entry = {'schema': 'S8_PLAN_V1', 'action_id': request.action_id, 'scope': scope,
                 'status': 'PROPOSED', 'mode': 'LAB_ENFORCEMENT', 'effect': 'NOT_APPLIED',
                 'created_utc': datetime.now(timezone.utc).isoformat()}
        encoded = (json.dumps(entry, sort_keys=True) + '\n').encode()
        if os.lseek(fd, 0, os.SEEK_END) + len(encoded) > MAX_JOURNAL:
            raise ActionError('journal capacity exceeded')
        remaining = memoryview(encoded)
        while remaining:
            written = os.write(fd, remaining)
            if written <= 0:
                raise OSError('short journal write')
            remaining = remaining[written:]
        os.fsync(fd)
        # Durability for first creation requires syncing the parent directory too.
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        return entry
    finally:
        os.close(fd)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['preflight', 'plan', 'inspect', 'apply', 'rollback', 'recover'])
    parser.add_argument('--journal', type=Path)
    parser.add_argument('--action-id')
    parser.add_argument('--ttl-seconds', type=int, default=30)
    args = parser.parse_args(argv)
    try:
        if args.command == 'preflight':
            result = preflight()
        elif args.command in ('apply', 'rollback', 'recover'):
            raise ActionError(f'{args.command} disabled: no verified real backend or watchdog')
        elif args.journal is None:
            raise ActionError('an explicit private journal path is required')
        elif args.command == 'inspect':
            result = inspect(args.journal)
        else:
            result = plan(args.journal, ActionRequest(action_id=args.action_id, ttl_seconds=args.ttl_seconds))
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ActionError, OSError, ValueError) as exc:
        print(f'LAB_ENFORCEMENT NOT_AVAILABLE: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
