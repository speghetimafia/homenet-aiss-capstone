"""HomeNet-AiSS service package.

The frozen offline decision service is imported lazily so lightweight
components (simulated receipts and LIVE_OPERATIONAL_V1) do not require the
optional Torch artifact runtime merely to import this package.
"""

from typing import TYPE_CHECKING, Any

from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.event_store import EventStore, SQLiteEventStore
from homenet_aiss.service.schemas import (
    DecisionRequest,
    DecisionResponse,
    EventListResponse,
    HealthResponse,
    RuntimeCapabilities,
)

__all__ = [
    "ApplicationConfig",
    "DecisionRequest",
    "DecisionResponse",
    "DecisionService",
    "EventListResponse",
    "EventStore",
    "HealthResponse",
    "RuntimeCapabilities",
    "SQLiteEventStore",
]

if TYPE_CHECKING:  # pragma: no cover - static type checking only
    from homenet_aiss.service.decision_service import DecisionService


def __getattr__(name: str) -> Any:
    if name == "DecisionService":
        from homenet_aiss.service.decision_service import DecisionService

        return DecisionService
    raise AttributeError(name)
