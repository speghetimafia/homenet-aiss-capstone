"""Rootless tests for the separately versioned operational policy mapping."""

from homenet_aiss.operational_v1.policy import OperationalRiskPolicy


def test_policy_does_not_reuse_research_policy_and_is_explicit():
    policy = OperationalRiskPolicy()
    baseline = policy.evaluate(score=0.2, threshold=0.2)
    elevated = policy.evaluate(score=0.21, threshold=0.2)
    assert policy.version == "LIVE_OPERATIONAL_V1_POLICY_001"
    assert baseline.action_proposed == "MONITOR"
    assert baseline.risk_level == "OBSERVED_BASELINE"
    assert elevated.action_proposed == "BLOCK_CONTAIN_PROPOSED"
    assert elevated.validated_for_action is False
