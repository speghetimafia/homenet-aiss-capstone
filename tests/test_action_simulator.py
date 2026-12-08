import pytest

from homenet_aiss.service.action_simulator import simulate_action


@pytest.mark.parametrize("action", ["MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"])
def test_simulation_receipt_is_retry_identifiable(action):
    first = simulate_action("decision-1", "Danmini_Doorbell", action)
    second = simulate_action("decision-1", "Danmini_Doorbell", action)
    assert first["action_id"] == second["action_id"]
    assert first["source_decision_id"] == "decision-1"
    assert first["status"] == "SIMULATED"
    assert first["mode"] == "SIMULATED_OFFLINE"
    assert first["requested_action"] == action


@pytest.mark.parametrize("decision,target,action", [
    ("", "Danmini_Doorbell", "MONITOR"),
    ("id", "unknown", "MONITOR"),
    ("id", "Danmini_Doorbell", "DROP"),
])
def test_simulation_rejects_invalid_inputs(decision, target, action):
    with pytest.raises(ValueError):
        simulate_action(decision, target, action)
