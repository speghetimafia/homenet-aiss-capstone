"""Test Phase 1B Track A Calibration runner and selection audit table structure."""

from pathlib import Path
import pytest
from homenet_aiss.core.config import ExecutionMode, ExperimentConfig
from homenet_aiss.core.errors import FinalTestAccessBlockedError
from homenet_aiss.ledger.calibration_runner import TrackACalibrationRunner


def test_calibration_runner_pilot_execution(tmp_path):
    config = ExperimentConfig.from_governed_contracts()
    runner = TrackACalibrationRunner(output_root=tmp_path)

    # Verify device count matches frozen 9 devices
    assert len(runner.resolver.DEVICES) == 9

    # Verify runner rejects final-evaluation mode if attempted
    invalid_config = ExperimentConfig(execution_mode=ExecutionMode.FINAL_EVALUATION)
    invalid_runner = TrackACalibrationRunner(config=invalid_config, output_root=tmp_path)
    with pytest.raises(FinalTestAccessBlockedError):
        invalid_runner.run_full_calibration()
