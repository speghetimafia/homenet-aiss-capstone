"""Test exact 60/20/20 additive split ranges and per-device row counts."""

import pytest
from homenet_aiss.data.split_manager import SplitManager, FROZEN_BENIGN_COUNTS


def test_compute_partition_ranges_exact_all_devices():
    """Verifies that for every device, compute_partition_ranges produces exact additive integer counts."""
    total_train = 0
    total_val = 0
    total_final = 0

    for dev_name, counts in FROZEN_BENIGN_COUNTS.items():
        total_rows = counts["total"]
        ranges = SplitManager.compute_partition_ranges(total_rows)

        train_start, train_end = ranges["BENIGN_TRAIN"]
        val_start, val_end = ranges["BENIGN_VALIDATION"]
        final_start, final_end = ranges["BENIGN_FINAL_TEST"]

        # Exact boundary continuity
        assert train_start == 0
        assert train_end == val_start
        assert val_end == final_start
        assert final_end == total_rows

        # Exact row counts
        train_len = train_end - train_start
        val_len = val_end - val_start
        final_len = final_end - final_start

        assert train_len == counts["train"], f"Train count mismatch on {dev_name}"
        assert val_len == counts["validation"], f"Validation count mismatch on {dev_name}"
        assert final_len == counts["final_test"], f"Final test count mismatch on {dev_name}"

        total_train += train_len
        total_val += val_len
        total_final += final_len

    # Governed repository totals
    assert total_train == 333556
    assert total_val == 111183
    assert total_final == 111193


def test_danmini_doorbell_exact_indices():
    """Specific regression check for Danmini Doorbell boundary index (39637, not 39638)."""
    ranges = SplitManager.compute_partition_ranges(49548)
    assert ranges["BENIGN_TRAIN"] == (0, 29728)
    assert ranges["BENIGN_VALIDATION"] == (29728, 39637)
    assert ranges["BENIGN_FINAL_TEST"] == (39637, 49548)
