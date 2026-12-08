"""HomeNet-AiSS passive live network ingestion and device identity layer."""

from homenet_aiss.ingestion.capture_log import CaptureLogger
from homenet_aiss.ingestion.device_identity import (
    DeviceIdentity,
    get_manufacturer_hint,
    normalize_mac,
)
from homenet_aiss.ingestion.device_registry import DeviceRegistry
from homenet_aiss.ingestion.packet_types import (
    CaptureEvent,
    CaptureSessionRecord,
    PacketMetadata,
    get_utc_timestamp_iso,
)
from homenet_aiss.ingestion.sniffer import (
    LiveSniffer,
    PacketParser,
    generate_session_id,
    list_available_interfaces,
)
from homenet_aiss.ingestion.r3_qualification import (
    QualificationBridge,
    QualificationSession,
    QualificationSourceConfig,
    QualificationState,
)
from homenet_aiss.ingestion.r3_authorization import (
    AuthorizationBundle,
    AuthorizationError,
    PostCreationIdentitySeal,
    PreCreationApproval,
)
from homenet_aiss.ingestion.r3_lab import DisposableTopologyController, TopologyPlan
from homenet_aiss.ingestion.r3_watchdog import (
    IpNamespaceBackend,
    StageAWatchdog,
    TopologySnapshot,
    WatchdogError,
    WatchdogReceipt,
    WatchdogScope,
)

__all__ = [
    "CaptureEvent",
    "CaptureLogger",
    "CaptureSessionRecord",
    "DeviceIdentity",
    "DeviceRegistry",
    "LiveSniffer",
    "PacketMetadata",
    "PacketParser",
    "generate_session_id",
    "get_manufacturer_hint",
    "get_utc_timestamp_iso",
    "list_available_interfaces",
    "normalize_mac",
    "QualificationBridge",
    "QualificationSession",
    "QualificationSourceConfig",
    "QualificationState",
    "AuthorizationBundle",
    "AuthorizationError",
    "PostCreationIdentitySeal",
    "PreCreationApproval",
    "DisposableTopologyController",
    "TopologyPlan",
    "IpNamespaceBackend",
    "StageAWatchdog",
    "TopologySnapshot",
    "WatchdogError",
    "WatchdogReceipt",
    "WatchdogScope",
]
