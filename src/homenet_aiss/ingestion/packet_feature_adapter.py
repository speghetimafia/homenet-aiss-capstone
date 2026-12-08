"""Versioned packet-to-115 feature adapter for the authorized B6-B2 engineering slice.

This module deliberately does *not* provide a canonical live-model path.  The
N-BaIoT extractor lineage, H-family implementation, and the HH/HpHp ``std``
versus variance meaning remain unresolved in B6-A.  The default adapter is
therefore fail-closed.  ``ENGINEERING_UNQUALIFIED`` is an explicitly opt-in,
deterministic replay profile for fixtures and oracle development only; its
records cannot be passed to the frozen IF/AE decision service.
"""

from __future__ import annotations

import hashlib
import ipaddress
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import AdapterInputError, SemanticCompatibilityError
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.stream_stats import DampedCovariance, DampedStat1D, StreamStatDatabase


B6B2_PACKET_ADAPTER_VERSION = "B6B2-PACKET-ADAPTER-0.1.0"
ENGINEERING_UNQUALIFIED = "ENGINEERING_UNQUALIFIED"
B6B2_ENGINEERING_UNQUALIFIED = ENGINEERING_UNQUALIFIED
STRICT_CANONICAL = "STRICT_CANONICAL"
QUALIFICATION_STATUS = "UNQUALIFIED_SEMANTICS_PENDING"
LAMBDAS: tuple[float, ...] = (5.0, 3.0, 1.0, 0.1, 0.01)
REFERENCE_COMMITS = {
    "afterimage": "28a654b5813936380d264c0934136efda672174a",
    "netstat": "f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0",
}
UNRESOLVED_SEMANTICS: tuple[str, ...] = (
    "N_BAIOT_EXACT_EXTRACTOR_VERSION",
    "H_FAMILY_SOURCE_AND_DIRECTIONAL_SEMANTICS",
    "HH_HPHP_STD_VS_VAR_SEMANTIC",
)


def frozen_schema_sha256(feature_names: Iterable[str] | None = None) -> str:
    """Digest the ordered schema header exactly once, without model artifacts."""

    names = list(feature_names or GovernedContractLoader().get_115_feature_names())
    return hashlib.sha256(("\n".join(names) + "\n").encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class FeatureVectorRecord:
    """Auditable vector plus the evidence needed to keep it out of live inference."""

    vector: tuple[float, ...]
    feature_names: tuple[str, ...]
    feature_schema_sha256: str
    adapter_version: str
    qualification_status: str
    unresolved_semantics: tuple[str, ...]
    source: Mapping[str, Any]
    packet_count: int
    first_event_timestamp_utc: str | None
    last_event_timestamp_utc: str | None

    @property
    def is_qualified(self) -> bool:
        return False

    @property
    def vector_sha256(self) -> str:
        payload = ",".join(format(v, ".17g") for v in self.vector).encode("ascii")
        return hashlib.sha256(payload).hexdigest()

    def as_dict(self) -> dict[str, Any]:
        return {
            "adapter_version": self.adapter_version,
            "qualification_status": self.qualification_status,
            "is_qualified": self.is_qualified,
            "feature_names": list(self.feature_names),
            "feature_schema_sha256": self.feature_schema_sha256,
            "vector": list(self.vector),
            "vector_sha256": self.vector_sha256,
            "unresolved_semantics": list(self.unresolved_semantics),
            "source": dict(self.source),
            "packet_count": self.packet_count,
            "first_event_timestamp_utc": self.first_event_timestamp_utc,
            "last_event_timestamp_utc": self.last_event_timestamp_utc,
        }


class PacketFeatureAdapter:
    """Build a deterministic engineering vector from parsed B5 packet metadata.

    ``profile=STRICT_CANONICAL`` (the default) raises when a record is requested.
    ``profile=ENGINEERING_UNQUALIFIED`` is safe for fixture/replay calculations,
    but always marks the result unqualified and exposes the unresolved list.
    """

    def __init__(
        self,
        *,
        profile: str = STRICT_CANONICAL,
        expected_interface: str | None = None,
        max_packets: int = 100_000,
        max_streams: int = 100_000,
        source_label: str = "B5_PACKET_METADATA",
    ) -> None:
        if profile not in {STRICT_CANONICAL, ENGINEERING_UNQUALIFIED}:
            raise ValueError(f"unsupported adapter profile: {profile}")
        if max_packets <= 0 or max_streams <= 0:
            raise ValueError("adapter limits must be positive")
        self.profile = profile
        self.expected_interface = expected_interface
        self.max_packets = int(max_packets)
        self.source_label = source_label
        self.db = StreamStatDatabase(max_capacity=max_streams)
        self.feature_names = tuple(GovernedContractLoader().get_115_feature_names())
        if len(self.feature_names) != 115:
            raise RuntimeError("governed feature contract did not contain exactly 115 names")
        self.feature_schema_sha256 = frozen_schema_sha256(self.feature_names)
        self.packet_count = 0
        self.first_event_timestamp_utc: str | None = None
        self.last_event_timestamp_utc: str | None = None
        self._last_epoch: float | None = None
        self._session_id: str | None = None
        self._values: dict[str, float] = {name: 0.0 for name in self.feature_names}

    @staticmethod
    def _timestamp(value: str) -> tuple[float, str]:
        if not isinstance(value, str) or not value.strip():
            raise AdapterInputError("packet timestamp must be a non-empty ISO-8601 string")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise AdapterInputError("packet timestamp is not valid ISO-8601") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise AdapterInputError("packet timestamp must include an explicit timezone")
        epoch = parsed.astimezone(timezone.utc).timestamp()
        if not math.isfinite(epoch) or epoch < 0:
            raise AdapterInputError("packet timestamp must be a finite post-epoch instant")
        return epoch, parsed.astimezone(timezone.utc).isoformat()

    @staticmethod
    def _ip(value: str | None, field: str) -> str:
        if not value:
            raise AdapterInputError(f"{field} is required for IP packet features")
        try:
            return str(ipaddress.ip_address(value))
        except ValueError as exc:
            raise AdapterInputError(f"invalid {field}: {value!r}") from exc

    @staticmethod
    def _mac(value: str | None, field: str) -> str:
        if not value or len(value.split(":")) != 6:
            raise AdapterInputError(f"{field} is required for ARP packet features")
        parts = value.lower().split(":")
        if any(len(p) != 2 or any(c not in "0123456789abcdef" for c in p) for p in parts):
            raise AdapterInputError(f"invalid {field}: {value!r}")
        return ":".join(parts)

    def _validate(self, packet: PacketMetadata) -> tuple[float, str, str, str, str, str]:
        if packet.parse_status != "PARSED":
            raise AdapterInputError("parse-error packets cannot enter feature state")
        if self.expected_interface is not None and packet.interface != self.expected_interface:
            raise AdapterInputError("packet interface does not match the adapter scope")
        if not isinstance(packet.packet_length, int) or packet.packet_length < 0:
            raise AdapterInputError("packet_length must be a non-negative integer")
        epoch, canonical_time = self._timestamp(packet.timestamp_utc)
        if self._last_epoch is not None and epoch < self._last_epoch:
            raise AdapterInputError("out-of-order event timestamp; reset or repair the source")
        protocol = (packet.protocol or "").strip().upper()
        if not protocol or len(protocol) > 32 or any(ord(c) < 32 for c in protocol):
            raise AdapterInputError("packet protocol is missing or malformed")
        if protocol == "ARP":
            src_mac = self._mac(packet.src_mac, "src_mac")
            dst_mac = self._mac(packet.dst_mac, "dst_mac")
            # ARP carries both L2 and (when present) psrc/pdst identities. The
            # H/HH/jitter families are host-IP keyed; only HpHp uses MAC keys.
            src_host = self._ip(packet.src_ip, "src_ip") if packet.src_ip else src_mac
            dst_host = self._ip(packet.dst_ip, "dst_ip") if packet.dst_ip else dst_mac
            src = src_host
            dst = dst_host
        else:
            # MI_dir's governed key includes the Ethernet source identity.  A
            # missing MAC is therefore an evidence gap, not a value to replace
            # with an IP address.
            self._mac(packet.src_mac, "src_mac")
            self._mac(packet.dst_mac, "dst_mac")
            src = self._ip(packet.src_ip, "src_ip")
            dst = self._ip(packet.dst_ip, "dst_ip")
            if packet.ip_version is not None and packet.ip_version != ipaddress.ip_address(src).version:
                raise AdapterInputError("ip_version does not match src_ip")
            if packet.ip_version is not None and packet.ip_version != ipaddress.ip_address(dst).version:
                raise AdapterInputError("ip_version does not match dst_ip")
            src_host, dst_host = src, dst
        return epoch, canonical_time, protocol, src, dst, f"{src_host}\x1f{dst_host}"

    @staticmethod
    def _endpoint(host: str, protocol: str, port: int | None, mac: str | None = None) -> str:
        if protocol == "ARP" and mac:
            return mac
        if port is not None:
            if not isinstance(port, int) or not 0 <= port <= 65535:
                raise AdapterInputError("transport ports must be integers in [0, 65535]")
            return f"{host}{port}"
        return f"{host}{protocol}"

    @staticmethod
    def _one(stats: DampedStat1D) -> tuple[float, float, float]:
        return stats.weight, stats.mean, stats.variance

    def _set_1d(self, family: str, lam: float, stats: DampedStat1D) -> None:
        prefix = f"{family}_L{lam:g}"
        weight, mean, variance = self._one(stats)
        self._values[f"{prefix}_weight"] = weight
        self._values[f"{prefix}_mean"] = mean
        self._values[f"{prefix}_variance"] = variance

    def _set_2d(self, family: str, lam: float, cov: DampedCovariance) -> None:
        prefix = f"{family}_L{lam:g}"
        src, _dst = cov.stats
        self._values[f"{prefix}_weight"] = src.weight
        self._values[f"{prefix}_mean"] = src.mean
        # The frozen header says ``std`` while B6-A found the reference output's
        # variance/std meaning unresolved. Engineering profile records variance
        # explicitly and retains the unresolved gate in provenance.
        self._values[f"{prefix}_std"] = src.variance
        self._values[f"{prefix}_magnitude"] = cov.magnitude
        self._values[f"{prefix}_radius"] = cov.radius
        self._values[f"{prefix}_covariance"] = cov.covariance
        self._values[f"{prefix}_pcc"] = cov.pcc

    def process(self, packet: PacketMetadata) -> int:
        """Consume one packet and return its pre-feature packet ordinal (1-based)."""

        if self.packet_count >= self.max_packets:
            raise AdapterInputError("adapter packet limit reached; start a new bounded window")
        epoch, canonical_time, protocol, src, dst, host_pair = self._validate(packet)
        if self._session_id is None:
            self._session_id = packet.capture_session_id
        elif packet.capture_session_id != self._session_id:
            raise AdapterInputError("mixed capture sessions require an explicit adapter reset")

        src_mac = self._mac(packet.src_mac, "src_mac") if packet.src_mac else None
        dst_mac = self._mac(packet.dst_mac, "dst_mac") if packet.dst_mac else None
        mi_key = f"{src_mac or ''}{src}"
        h_key = src
        hp_src = self._endpoint(src, protocol, packet.src_port, src_mac)
        hp_dst = self._endpoint(dst, protocol, packet.dst_port, dst_mac)
        hp_pair = f"{src}{dst}"
        length = float(packet.packet_length)

        for lam in LAMBDAS:
            self._set_1d("MI_dir", lam, self.db.update(mi_key, epoch, length, lam))
            self._set_1d("H", lam, self.db.update(h_key, epoch, length, lam))
            hh_cov = self.db.register_cov(src, dst, lam, init_time=epoch)
            hh_cov.stats[0].insert(length, epoch)
            self._set_2d("HH", lam, hh_cov)
            jit = self.db.update(host_pair, epoch, 0.0, lam, is_type_diff=True)
            self._set_1d("HH_jit", lam, jit)
            hp_cov = self.db.register_cov(hp_src, hp_dst, lam, init_time=epoch)
            hp_cov.stats[0].insert(length, epoch)
            self._set_2d("HpHp", lam, hp_cov)

        if not all(math.isfinite(v) for v in self._values.values()):
            raise AdapterInputError("feature state produced a non-finite value")
        self.packet_count += 1
        self._last_epoch = epoch
        if self.first_event_timestamp_utc is None:
            self.first_event_timestamp_utc = canonical_time
        self.last_event_timestamp_utc = canonical_time
        return self.packet_count

    process_packet = process

    def reset(self) -> None:
        """Drop state explicitly; callers must create a new provenance window."""

        self.db = StreamStatDatabase(max_capacity=self.db.max_capacity)
        self.packet_count = 0
        self.first_event_timestamp_utc = None
        self.last_event_timestamp_utc = None
        self._last_epoch = None
        self._session_id = None
        self._values = {name: 0.0 for name in self.feature_names}

    def feature_vector(self) -> tuple[float, ...]:
        if self.profile == STRICT_CANONICAL:
            raise SemanticCompatibilityError(
                "canonical B6-B2 vector blocked: unresolved semantics "
                + ", ".join(UNRESOLVED_SEMANTICS)
            )
        if self.packet_count == 0:
            raise AdapterInputError("cannot emit a vector for an empty window")
        return tuple(self._values[name] for name in self.feature_names)

    build_feature_vector = feature_vector

    def record(self) -> FeatureVectorRecord:
        vector = self.feature_vector()
        return FeatureVectorRecord(
            vector=vector,
            feature_names=self.feature_names,
            feature_schema_sha256=self.feature_schema_sha256,
            adapter_version=B6B2_PACKET_ADAPTER_VERSION,
            qualification_status=QUALIFICATION_STATUS,
            unresolved_semantics=UNRESOLVED_SEMANTICS,
            source={
                "label": self.source_label,
                "capture_session_id": self._session_id,
                "reference_commits": dict(REFERENCE_COMMITS),
                "std_semantics": "variance_for_engineering_only",
                "h_semantics": "source_ip_event_stream_engineering_only",
                "live_inference_allowed": False,
                "network_action_allowed": False,
            },
            packet_count=self.packet_count,
            first_event_timestamp_utc=self.first_event_timestamp_utc,
            last_event_timestamp_utc=self.last_event_timestamp_utc,
        )

    to_record = record


__all__ = [
    "B6B2_PACKET_ADAPTER_VERSION",
    "ENGINEERING_UNQUALIFIED",
    "B6B2_ENGINEERING_UNQUALIFIED",
    "STRICT_CANONICAL",
    "UNRESOLVED_SEMANTICS",
    "FeatureVectorRecord",
    "PacketFeatureAdapter",
    "frozen_schema_sha256",
]
