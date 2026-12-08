from __future__ import annotations

import json
import importlib.util
import hashlib
from pathlib import Path

import numpy as np
import pytest

from homenet_aiss.core.errors import SemanticCompatibilityError
from homenet_aiss.ingestion.packet_feature_adapter import (
    ENGINEERING_UNQUALIFIED,
    PacketFeatureAdapter,
)
from homenet_aiss.ingestion.packet_types import PacketMetadata


FIXTURE = Path(__file__).parent / "fixtures" / "b6b2" / "packet_sequences.json"
RTOL = 1e-12
ATOL = 1e-12
LAMBDAS = (5.0, 3.0, 1.0, 0.1, 0.01)


def _load_events() -> list[PacketMetadata]:
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return [PacketMetadata.model_validate(item) for item in raw["events"]]


def _reference_vectors(events: list[PacketMetadata]) -> list[np.ndarray]:
    """Run the pinned upstream AfterImage implementation as a separate oracle.

    The oracle keeps H separate from HH so the distinction is explicit. This is
    an engineering comparison profile, not evidence that the 2018 extractor
    used that choice; the unresolved extractor lineage remains a NO-GO.
    """

    np.Inf = np.inf  # type: ignore[attr-defined]
    np.na = np.nan  # type: ignore[attr-defined]
    ref_path = Path(__file__).parent / "reference" / "AfterImage.py"
    spec = importlib.util.spec_from_file_location("b6b2_upstream_afterimage", ref_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    incStatDB = module.incStatDB

    mi_db, h_db, hh_db, jit_db, hp_db = (incStatDB() for _ in range(5))
    output: list[np.ndarray] = []
    for packet in events:
        epoch = __import__("datetime").datetime.fromisoformat(
            packet.timestamp_utc.replace("Z", "+00:00")
        ).timestamp()
        src = packet.src_ip or packet.src_mac
        dst = packet.dst_ip or packet.dst_mac
        assert src and dst
        protocol = (packet.protocol or "").lower()
        src_key = packet.src_mac + src if packet.src_mac else src
        if protocol == "arp":
            hp_src, hp_dst = packet.src_mac, packet.dst_mac
        else:
            hp_src = src + str(packet.src_port if packet.src_port is not None else protocol)
            hp_dst = dst + str(packet.dst_port if packet.dst_port is not None else protocol)

        values: dict[str, float] = {}
        for lam in LAMBDAS:
            mi = mi_db.update_get_1D_Stats(src_key, epoch, packet.packet_length, lam)
            host = h_db.update_get_1D_Stats(src, epoch, packet.packet_length, lam)
            channel = hh_db.update_get_1D2D_Stats(src, dst, epoch, packet.packet_length, lam)
            jitter = jit_db.update_get_1D_Stats(src + dst, epoch, 0, lam, isTypeDiff=True)
            socket = hp_db.update_get_1D2D_Stats(hp_src, hp_dst, epoch, packet.packet_length, lam)
            for prefix, stats in (("MI_dir", mi), ("H", host), ("HH_jit", jitter)):
                values[f"{prefix}_L{lam:g}_weight"] = float(stats[0])
                values[f"{prefix}_L{lam:g}_mean"] = float(stats[1])
                values[f"{prefix}_L{lam:g}_variance"] = float(stats[2])
            for prefix, stats in (("HH", channel), ("HpHp", socket)):
                # Upstream allstats_1D returns variance at the header's std slot.
                values[f"{prefix}_L{lam:g}_weight"] = float(stats[0])
                values[f"{prefix}_L{lam:g}_mean"] = float(stats[1])
                values[f"{prefix}_L{lam:g}_std"] = float(stats[2])
                values[f"{prefix}_L{lam:g}_radius"] = float(stats[3])
                values[f"{prefix}_L{lam:g}_magnitude"] = float(stats[4])
                values[f"{prefix}_L{lam:g}_covariance"] = float(stats[5])
                values[f"{prefix}_L{lam:g}_pcc"] = float(stats[6])
        from homenet_aiss.core.contract_loader import GovernedContractLoader

        output.append(np.asarray([values[n] for n in GovernedContractLoader.FROZEN_115_FEATURE_NAMES]))
    return output


def test_complete_vector_comparison_preserves_no_go_result():
    events = _load_events()
    candidate = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED, expected_interface="fixture0")
    reference = _reference_vectors(events)
    mismatch_indices: list[int] = []
    comparisons = 0
    for expected in reference:
        candidate.process(events[len(mismatch_indices) if False else comparisons // 115])
        actual = np.asarray(candidate.feature_vector())
        close = np.isclose(actual, expected, rtol=RTOL, atol=ATOL, equal_nan=False)
        mismatch_indices.extend(np.flatnonzero(~close).tolist())
        comparisons += 115
        # Continue only one candidate event per reference row.
    assert comparisons == len(events) * 115
    assert mismatch_indices, "the independent oracle unexpectedly validated unresolved choices"
    assert len(set(mismatch_indices)) >= 1
    with pytest.raises(SemanticCompatibilityError):
        strict = PacketFeatureAdapter(profile="STRICT_CANONICAL")
        strict.process(events[0])
        strict.feature_vector()


def test_oracle_source_is_pinned_and_fixture_is_not_model_input():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert raw["fixture_id"] == "B6B2-PACKET-SEQUENCES-001"
    assert len(raw["events"]) == 5
    assert raw["negative_cases"]
    digest = hashlib.sha256((Path(__file__).parent / "reference" / "AfterImage.py").read_bytes()).hexdigest()
    assert digest == "2046762b3db4abe92bcb792be78a5a2c30e086fddb0ba9687feb550f01738c42"
