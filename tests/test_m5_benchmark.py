from __future__ import annotations

import csv
from pathlib import Path

from docs.capstone.m5.scripts.run_m5_rootless import packet, percentiles


def test_m5_percentiles_are_monotonic_and_bounded():
    result = percentiles([4.0, 1.0, 3.0, 2.0])
    assert result["n"] == 4
    assert result["min_ms"] == 1.0
    # The runner uses a deterministic nearest-rank index, not interpolation.
    assert result["p50_ms"] == 3.0
    assert result["p95_ms"] == 4.0
    assert result["max_ms"] == 4.0


def test_m5_packet_fixture_is_explicitly_bounded():
    value = packet("M5-TEST", 7)
    assert value.capture_session_id == "M5-TEST"
    assert value.interface == "m5-benchmark0"
    assert value.src_ip == "10.250.42.10"
    assert value.dst_ip == "10.250.42.20"
    assert value.protocol in {"ICMP", "TCP", "UDP", "ARP"}
    assert 98 <= value.packet_length <= 129


def test_m5_derived_table_has_run_level_repetitions():
    table = Path(__file__).parents[1] / "docs/capstone/m5/derived/throughput_and_drops.csv"
    if not table.exists():
        return
    rows = list(csv.DictReader(table.open(encoding="utf-8")))
    assert rows
    assert all(int(row["repetitions"]) >= 5 for row in rows)
    assert all(float(row["rejected_mean"]) == 0.0 for row in rows)
