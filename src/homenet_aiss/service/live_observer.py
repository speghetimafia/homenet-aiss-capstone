"""Bounded read-only view of an operator-selected B5 JSONL capture file."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import stat

from homenet_aiss.ingestion.packet_types import CaptureEvent, PacketMetadata, CaptureSessionRecord
from homenet_aiss.ingestion.device_identity import DeviceIdentity

MAX_BYTES = 4 * 1024 * 1024
MAX_ITEMS = 50
STALE_SECONDS = 15


def snapshot(root: str | None, name: str | None, *, now: datetime | None = None) -> dict:
    """Read one direct child of an owner-controlled directory; never accept a request path."""
    result = {"source": "LIVE_PACKET_OBSERVATION", "status": "NOT_AVAILABLE", "session_id": None,
              "packet_count": 0, "packets": [], "devices": [], "last_event_utc": None,
              "inference": "NOT_PERFORMED", "timestamp_basis": "B5_PROCESSING_TIME",
              "notice": "Log observations only; recent writes do not prove a collector is alive."}
    if not root or not name:
        return result
    root_path = Path(root)
    if (not root_path.is_absolute() or root_path.resolve() != root_path
            or not root_path.is_relative_to(Path.home().resolve())
            or name in {"", ".", ".."} or Path(name).name != name or not name.endswith('.jsonl')):
        result['status'] = 'ERROR'
        return result
    root_fd = file_fd = None
    try:
        root_fd = os.open(root_path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        root_stat = os.fstat(root_fd)
        if root_stat.st_uid != os.getuid() or root_stat.st_mode & 0o022:
            raise ValueError('untrusted evidence directory')
        file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
        file_stat = os.fstat(file_fd)
        if (not stat.S_ISREG(file_stat.st_mode) or file_stat.st_uid != os.getuid()
                or file_stat.st_mode & 0o022 or file_stat.st_nlink != 1 or file_stat.st_size > MAX_BYTES):
            raise ValueError('untrusted evidence file')
        with os.fdopen(file_fd, 'rb') as stream:
            file_fd = None
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES or (raw and not raw.endswith(b'\n')):
            raise ValueError('oversized or incomplete evidence')
        events = [CaptureEvent.model_validate(json.loads(line)) for line in raw.splitlines()]
        if not events or events[0].event_type != 'SESSION_START':
            raise ValueError('missing session start')
        start = CaptureSessionRecord.model_validate(events[0].data)
        session_id = events[0].capture_session_id
        if start.capture_session_id != session_id:
            raise ValueError('session mismatch')
        packets, devices = [], {}
        stopped = False
        for index, event in enumerate(events):
            if event.capture_session_id != session_id or (index and event.event_type == 'SESSION_START') or stopped:
                raise ValueError('invalid session sequence')
            if event.event_type == 'PACKET_OBSERVED':
                packet = PacketMetadata.model_validate(event.data)
                if packet.capture_session_id != session_id:
                    raise ValueError('packet session mismatch')
                packets.append({key: getattr(packet, key) for key in ('timestamp_utc', 'src_ip', 'dst_ip', 'protocol', 'src_mac', 'dst_mac')})
            elif event.event_type in ('DEVICE_OBSERVED', 'DEVICE_UPDATED'):
                device = DeviceIdentity.model_validate(event.data)
                devices[device.observed_mac] = {'mac': device.observed_mac, 'ips': device.observed_ips,
                                                'manufacturer_hint': device.manufacturer_hint}
            elif event.event_type == 'SESSION_STOP':
                stop = CaptureSessionRecord.model_validate(event.data)
                if stop.capture_session_id != session_id or not stop.stop_timestamp_utc:
                    raise ValueError('invalid session stop')
                stopped = True
        latest = datetime.fromisoformat(events[-1].timestamp_utc.replace('Z', '+00:00'))
        current = now or datetime.now(timezone.utc)
        if latest.tzinfo is None or current.tzinfo is None:
            raise ValueError('timezone missing')
        age = (current - latest).total_seconds()
        if age < -5:
            raise ValueError('future timestamp')
        result.update(session_id=session_id, packet_count=len(packets), packets=packets[-MAX_ITEMS:],
                      devices=list(devices.values())[-MAX_ITEMS:], last_event_utc=events[-1].timestamp_utc,
                      status='STOPPED' if stopped else ('ACTIVE' if age <= STALE_SECONDS else 'STALE'))
    except FileNotFoundError:
        result['status'] = 'NOT_AVAILABLE'
    except (OSError, ValueError, TypeError, KeyError, UnicodeError):
        result['status'] = 'ERROR'
    finally:
        if file_fd is not None:
            os.close(file_fd)
        if root_fd is not None:
            os.close(root_fd)
    return result
