"""Data models and type definitions for live passive ingestion and capture sessions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


def get_utc_timestamp_iso() -> str:
    """Return current UTC timestamp formatted as ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


class PacketMetadata(BaseModel):
    """Deterministic internal packet metadata record extracted from passive capture."""

    model_config = ConfigDict(extra="forbid")

    capture_session_id: str = Field(..., description="Unique capture session identifier.")
    timestamp_utc: str = Field(
        default_factory=get_utc_timestamp_iso,
        description="Packet capture observation timestamp in UTC ISO-8601 format.",
    )
    interface: str = Field(..., description="Network interface name where packet was observed.")
    src_mac: str | None = Field(None, description="Normalized source MAC address (lowercase colon-delimited).")
    dst_mac: str | None = Field(None, description="Normalized destination MAC address (lowercase colon-delimited).")
    src_ip: str | None = Field(None, description="Source IP address if IP/ARP packet.")
    dst_ip: str | None = Field(None, description="Destination IP address if IP/ARP packet.")
    ip_version: int | None = Field(None, description="IP version (4 or 6) if IP packet.")
    protocol: str | None = Field(None, description="Transport / Network protocol name (e.g. TCP, UDP, ICMP, ARP).")
    src_port: int | None = Field(None, description="Source transport port if TCP/UDP.")
    dst_port: int | None = Field(None, description="Destination transport port if TCP/UDP.")
    packet_length: int = Field(..., ge=0, description="Observed wire length in bytes.")
    arp_operation: str | None = Field(None, description="ARP operation name ('who-has', 'is-at', etc.) if ARP packet.")
    parse_status: Literal["PARSED", "PARSE_ERROR"] = Field(
        "PARSED", description="Parsing outcome status."
    )
    error_message: str | None = Field(None, description="Error diagnostics if parse_status is PARSE_ERROR.")


class CaptureSessionRecord(BaseModel):
    """Metadata record representing a live ingestion capture session."""

    model_config = ConfigDict(extra="forbid")

    capture_session_id: str = Field(
        ...,
        description="Session identifier in format HN-AISS-CAPTURE-<YYYYMMDD>-<NNN> or custom.",
    )
    git_commit_sha: str | None = Field(None, description="Repository git commit SHA at capture execution.")
    host_platform: str = Field(..., description="Host OS platform and architecture fingerprint.")
    capture_interface: str = Field(..., description="Explicit network interface bound to sniffer.")
    configured_filter: str | None = Field(None, description="Configured BPF capture filter expression.")
    start_timestamp_utc: str = Field(
        default_factory=get_utc_timestamp_iso,
        description="Session start timestamp in UTC ISO-8601 format.",
    )
    stop_timestamp_utc: str | None = Field(
        None,
        description="Session termination timestamp in UTC ISO-8601 format.",
    )
    observed_packet_count: int = Field(0, ge=0, description="Total observed packets processed.")
    parse_error_count: int = Field(0, ge=0, description="Total packet parse errors encountered.")
    ingestion_queue_drop_count: int = Field(
        0, ge=0, description="Total queue drops when consumer queue is saturated."
    )
    operator_notes: str | None = Field(None, description="Optional operator notes or annotations.")


class CaptureEvent(BaseModel):
    """Structured event for JSONL persistence during capture."""

    model_config = ConfigDict(extra="forbid")

    capture_session_id: str = Field(..., description="Associated session identifier.")
    timestamp_utc: str = Field(
        default_factory=get_utc_timestamp_iso,
        description="Event timestamp in UTC ISO-8601 format.",
    )
    event_type: Literal[
        "SESSION_START",
        "PACKET_OBSERVED",
        "DEVICE_OBSERVED",
        "DEVICE_UPDATED",
        "INGESTION_QUEUE_DROP",
        "PARSE_ERROR",
        "SESSION_STOP",
    ] = Field(..., description="Category of capture event.")
    data: dict[str, Any] = Field(default_factory=dict, description="Structured event payload.")
