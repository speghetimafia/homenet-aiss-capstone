"""Test fail-closed protection of final-test data partitions."""

import pytest
from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import FinalTestAccessBlockedError
from homenet_aiss.data.split_manager import SplitManager


def test_benign_final_test_access_blocked_in_dev_mode():
    mgr = SplitManager(execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
    with pytest.raises(FinalTestAccessBlockedError) as exc_info:
        mgr.load_benign_partition("Danmini_Doorbell", PartitionRole.BENIGN_FINAL_TEST)
    assert "is blocked in execution mode development_validation" in str(exc_info.value)


def test_attack_final_test_access_blocked_in_dev_mode():
    mgr = SplitManager(execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
    with pytest.raises(FinalTestAccessBlockedError) as exc_info:
        mgr.load_attack_partition("Danmini_Doorbell", "Danmini_Doorbell/gafgyt_attacks/combo.csv")
    assert "is blocked in execution mode development_validation" in str(exc_info.value)
