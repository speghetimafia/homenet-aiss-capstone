"""Deterministic offline response receipts; this module has no network effects."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from homenet_aiss.demo.constants import GOVERNED_DEVICES

ACTIONS = frozenset({"MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"})


def simulate_action(decision_id: str, target: str, action: str) -> dict[str, str]:
    """Validate an offline proposal and return a stable receipt identity for retries."""
    if not isinstance(decision_id, str) or not decision_id.strip():
        raise ValueError("A decision ID is required")
    if target not in GOVERNED_DEVICES:
        raise ValueError("Target is not a governed device profile")
    if action not in ACTIONS:
        raise ValueError("Unsupported action")
    identifier = uuid.uuid5(uuid.NAMESPACE_URL, f"homenet-aiss:{decision_id}:{target}:{action}")
    return {
        "action_id": f"HN-AISS-SIM-{identifier}",
        "source_decision_id": decision_id,
        "target": target,
        "requested_action": action,
        "mode": "SIMULATED_OFFLINE",
        "status": "SIMULATED",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "validation": "PASSED",
        "message": "Simulated only; no network enforcement was performed.",
    }
