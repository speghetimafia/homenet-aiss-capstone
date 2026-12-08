"""V2 bracketed five-second windows; first and last observed bins never scored."""
from __future__ import annotations
import hashlib
import json
import math
from datetime import datetime, timezone
from .features import validate, timestamp

SCHEMA = 'LAB_WINDOW_V2'
FEATURE_NAMES = ('packet_count', 'forward_fraction', 'length_mean_bytes', 'icmp_fraction')
CONTRACT = {'schema':SCHEMA, 'features':list(FEATURE_NAMES), 'window_seconds':5,
            'alignment':'unix_epoch_half_open', 'eligibility':'occupied_bins_strictly_between_first_and_last_observed_bins',
            'minimum_packets':1, 'empty_windows':'exclude', 'direction':'10.250.42.10_to_10.250.42.20',
            'time_basis':'packet_event_time_utc_integer_microseconds', 'processing_time':'not_a_feature'}
CONTRACT_SHA256 = hashlib.sha256(json.dumps(CONTRACT,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def event_microseconds(value: str) -> int:
    delta = timestamp(value) - datetime(1970,1,1,tzinfo=timezone.utc)
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


def extract(events: list[dict]) -> tuple[list[dict], list[dict]]:
    """Return eligible and excluded rows, with deterministic conservative boundaries.

    A prior and later observed bin bracket every eligible occupied bin. No
    assumption about rate is used. This establishes time brackets, not proof of
    capture integrity or zero packet loss; operator validation remains required.
    """
    groups={}; last=None; session=None
    for event in events:
        validate(event)
        t=event_microseconds(event['event_time_utc'])
        if last is not None and t < last: raise ValueError('out-of-order event time')
        if session is not None and event['session_id'] != session: raise ValueError('mixed capture sessions')
        last=t; session=event['session_id']
        start=(t // 5_000_000)*5
        groups.setdefault(start,[]).append(event)
    keys=sorted(groups); eligible=[]; excluded=[]
    for index,start in enumerate(keys):
        group=groups[start]
        if index == 0 or index == len(keys)-1:
            reasons=[]
            if index == 0: reasons.append('FIRST_OBSERVED_WINDOW_UNPROVEN')
            if index == len(keys)-1: reasons.append('LAST_OBSERVED_WINDOW_UNPROVEN')
            excluded.append({'session_id':session,'window_start_epoch':start,'packet_count':len(group),'reasons':reasons})
            continue
        count=len(group)
        vector=[count, sum(p['source']=='10.250.42.10' for p in group)/count,
                sum(p['length_bytes'] for p in group)/count,
                sum(p['protocol']=='ICMP' for p in group)/count]
        if not all(math.isfinite(value) for value in vector): raise ValueError('non-finite feature')
        eligible.append({'schema':SCHEMA, 'schema_sha256':CONTRACT_SHA256, 'session_id':session,
                         'window_start_epoch':start,'window_end_epoch':start+5,
                         'last_event_time_utc':group[-1]['event_time_utc'], 'packet_count':count,
                         'feature_names':list(FEATURE_NAMES),'features':vector,
                         'coverage':'BRACKETED_EVENT_TIME_NOT_LOSS_PROOF'})
    # Represent empty runs compactly; they are excluded, never imputed as zero rows.
    for left,right in zip(keys,keys[1:]):
        if right-left > 5:
            excluded.append({'session_id':session,'window_start_epoch':left+5,'window_end_epoch':right,
                             'reasons':['EMPTY_WINDOWS_NO_INFERENCE']})
    return eligible,excluded
