"""LAB_WINDOW_V1: fixed event-time windows shared by PCAP and live capture."""
from __future__ import annotations
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from scapy.layers.inet import IP, ICMP, TCP, UDP

SCHEMA = 'LAB_WINDOW_V1'
WINDOW_SECONDS = 5
FEATURE_NAMES = ('packet_count', 'bytes', 'packets_per_second', 'bytes_per_second',
                 'length_mean_bytes', 'length_variance_bytes2', 'iat_mean_seconds',
                 'iat_variance_seconds2', 'icmp_count', 'tcp_count', 'udp_count')
ALLOWED = {'10.250.42.10', '10.250.42.20'}


def timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError('timestamp must be an ISO-8601 string')
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError('timestamp must be timezone-aware')
    return t.astimezone(timezone.utc)


def from_packet(packet, session_id: str, processing_time: datetime) -> dict:
    """Capture time is packet.time; processing time is a distinct field."""
    if not session_id or not packet.haslayer(IP):
        raise ValueError('session and IPv4 packet required')
    src, dst = str(packet[IP].src), str(packet[IP].dst)
    if {src, dst} != ALLOWED:
        raise ValueError('unknown lab identity')
    protocol = 'ICMP' if packet.haslayer(ICMP) else 'TCP' if packet.haslayer(TCP) else 'UDP' if packet.haslayer(UDP) else None
    if protocol is None:
        raise ValueError('unsupported protocol')
    epoch = float(packet.time)
    if not math.isfinite(epoch) or epoch < 0 or processing_time.tzinfo is None or processing_time.utcoffset() is None:
        raise ValueError('invalid capture or processing time')
    event_time = datetime.fromtimestamp(epoch, timezone.utc)
    event = {'session_id': session_id, 'event_time_utc': event_time.isoformat(),
             'processing_time_utc': processing_time.astimezone(timezone.utc).isoformat(),
             'source': src, 'destination': dst, 'protocol': protocol, 'length_bytes': len(packet)}
    validate(event)
    return event


def validate(event: dict) -> None:
    if not isinstance(event, dict) or set(event) != {'session_id', 'event_time_utc', 'processing_time_utc', 'source', 'destination', 'protocol', 'length_bytes'}:
        raise ValueError('invalid packet event schema')
    if not isinstance(event['session_id'], str) or not event['session_id'] or len(event['session_id']) > 128:
        raise ValueError('invalid session identity')
    if {event['source'], event['destination']} != ALLOWED:
        raise ValueError('unknown lab identity')
    if event['protocol'] not in {'ICMP', 'TCP', 'UDP'}:
        raise ValueError('unsupported protocol')
    if type(event['length_bytes']) is not int or not 1 <= event['length_bytes'] <= 65535:
        raise ValueError('invalid packet length')
    if timestamp(event['event_time_utc']).timestamp() < 0:
        raise ValueError('event time predates epoch')
    timestamp(event['processing_time_utc'])


def windows(events: list[dict], *, include_last: bool = False) -> list[dict]:
    """Emit nonempty windows with >=2 packets; reject reordered/mixed sessions.

    The current trailing window is withheld until a subsequent window arrives;
    include_last is for a definitively closed capture only.
    """
    groups: dict[int, list[dict]] = {}
    last = None; session = None
    for event in events:
        validate(event)
        t = timestamp(event['event_time_utc']).timestamp()
        if last is not None and t < last:
            raise ValueError('out-of-order event time')
        if session is not None and event['session_id'] != session:
            raise ValueError('mixed capture sessions')
        last = t; session = event['session_id']
        start = math.floor(t / WINDOW_SECONDS) * WINDOW_SECONDS
        groups.setdefault(start, []).append(event)
    keys = sorted(groups)
    if not include_last and keys:
        keys.pop()
    result = []
    for start in keys:
        group = groups[start]
        if len(group) < 2:
            continue
        ts = [timestamp(p['event_time_utc']).timestamp() for p in group]
        lengths = [p['length_bytes'] for p in group]
        gaps = [b-a for a,b in zip(ts, ts[1:])]
        def moments(values):
            mean = sum(values) / len(values)
            return mean, sum((v-mean)**2 for v in values) / len(values)
        lm, lv = moments(lengths); im, iv = moments(gaps)
        n = len(group); total = sum(lengths)
        vector = [n, total, n/WINDOW_SECONDS, total/WINDOW_SECONDS, lm, lv, im, iv,
                  sum(p['protocol'] == 'ICMP' for p in group),
                  sum(p['protocol'] == 'TCP' for p in group), sum(p['protocol'] == 'UDP' for p in group)]
        if not all(math.isfinite(v) for v in vector):
            raise ValueError('non-finite feature vector')
        result.append({'schema': SCHEMA, 'session_id': session, 'window_start_epoch': start,
                       'window_end_epoch': start + WINDOW_SECONDS, 'last_event_time_utc': group[-1]['event_time_utc'],
                       'feature_names': list(FEATURE_NAMES),
                       'features': vector, 'packet_count': n})
    return result
