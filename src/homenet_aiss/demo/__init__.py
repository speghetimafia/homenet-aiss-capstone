"""HomeNet-AiSS offline decision demonstration runtime package.

Frozen artifact modules are loaded lazily so operational and receipt-only
components can run without Torch installed. Accessing the legacy names still
imports the same modules and preserves their behavior when dependencies exist.
"""

from typing import Any, TYPE_CHECKING

__all__ = ["ArtifactResolver", "DeviceRuntimeArtifacts", "OfflineDecisionEngine"]

if TYPE_CHECKING:  # pragma: no cover
    from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts
    from homenet_aiss.demo.engine import OfflineDecisionEngine


def __getattr__(name: str) -> Any:
    if name in {"ArtifactResolver", "DeviceRuntimeArtifacts"}:
        from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts

        return {"ArtifactResolver": ArtifactResolver, "DeviceRuntimeArtifacts": DeviceRuntimeArtifacts}[name]
    if name == "OfflineDecisionEngine":
        from homenet_aiss.demo.engine import OfflineDecisionEngine

        return OfflineDecisionEngine
    raise AttributeError(name)
