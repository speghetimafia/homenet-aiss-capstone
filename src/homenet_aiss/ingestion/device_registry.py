"""Thread-safe device identity registry for passive IoT device observation and operator overrides."""

from __future__ import annotations

import json
from pathlib import Path
import threading
from typing import Any
import yaml

from homenet_aiss.ingestion.device_identity import (
    DeviceIdentity,
    get_manufacturer_hint,
    normalize_mac,
)
from homenet_aiss.ingestion.packet_types import get_utc_timestamp_iso


def is_special_or_multicast_mac(mac: str) -> bool:
    """Check if MAC is broadcast (ff:ff:ff:ff:ff:ff), null (00:00:00:00:00:00), or multicast/link-local."""
    try:
        norm = normalize_mac(mac)
    except ValueError:
        return True

    if norm in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00"):
        return True

    first_byte = int(norm[:2], 16)
    # Bit 0 of first octet set indicates multicast
    if first_byte & 1 == 1:
        return True

    return False


class DeviceRegistry:
    """In-memory thread-safe registry tracking discovered devices and manual overrides."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._devices: dict[str, DeviceIdentity] = {}
        self._manual_mappings: dict[str, dict[str, Any]] = {}

    def load_manual_mappings(self, config_source: str | Path | dict[str, Any] | list[dict[str, Any]]) -> int:
        """Load manual device mapping configurations from a YAML/JSON file path or in-memory dictionary/list.

        Returns:
            Number of manual device mappings loaded.
        """
        raw_data: Any
        if isinstance(config_source, (str, Path)):
            p = Path(config_source).resolve()
            if not p.is_file():
                raise FileNotFoundError(f"Device mapping config file not found: {p}")
            content = p.read_text(encoding="utf-8")
            if p.suffix.lower() in (".yaml", ".yml"):
                raw_data = yaml.safe_load(content)
            else:
                raw_data = json.loads(content)
        else:
            raw_data = config_source

        parsed_mappings: dict[str, dict[str, Any]] = {}

        if isinstance(raw_data, dict):
            if "devices" in raw_data and isinstance(raw_data["devices"], list):
                items = raw_data["devices"]
            elif "devices" in raw_data and isinstance(raw_data["devices"], dict):
                items = [{"mac": k, **v} if isinstance(v, dict) else {"mac": k} for k, v in raw_data["devices"].items()]
            else:
                # Dict keyed by MAC or single device
                items = [{"mac": k, **v} if isinstance(v, dict) else {"mac": k} for k, v in raw_data.items()]
        elif isinstance(raw_data, list):
            items = raw_data
        else:
            raise ValueError(f"Unsupported manual mapping configuration format: {type(raw_data)}")

        for item in items:
            if not isinstance(item, dict) or "mac" not in item:
                continue
            try:
                norm_mac = normalize_mac(item["mac"])
            except ValueError:
                continue

            parsed_mappings[norm_mac] = {
                "friendly_name": item.get("friendly_name"),
                "operator_assigned_device_class": item.get("operator_assigned_device_class"),
                "device_importance": item.get("device_importance"),
                "vulnerability_context": item.get("vulnerability_context"),
                "status": item.get("status", "ACTIVE"),
                "notes": item.get("notes"),
            }

        with self._lock:
            self._manual_mappings.update(parsed_mappings)
            # Retroactively apply new overrides to existing registered devices
            for norm_mac, mapping in self._manual_mappings.items():
                if norm_mac in self._devices:
                    dev = self._devices[norm_mac]
                    self._devices[norm_mac] = DeviceIdentity(
                        observed_mac=dev.observed_mac,
                        observed_ips=dev.observed_ips,
                        first_seen=dev.first_seen,
                        last_seen=dev.last_seen,
                        manufacturer_hint=dev.manufacturer_hint,
                        operator_assigned_device_class=mapping.get("operator_assigned_device_class"),
                        mapping_source="MANUAL_OPERATOR",
                        friendly_name=mapping.get("friendly_name") or dev.friendly_name,
                        device_importance=mapping.get("device_importance"),
                        vulnerability_context=mapping.get("vulnerability_context"),
                        status=mapping.get("status", dev.status),
                        notes=mapping.get("notes") or dev.notes,
                    )

        return len(parsed_mappings)

    def register_observation(
        self,
        mac: str,
        ip: str | None = None,
        timestamp_utc: str | None = None,
    ) -> DeviceIdentity | None:
        """Register or update an observation for a hardware MAC address.

        Special/broadcast/multicast MACs are ignored.

        Returns:
            The updated or created DeviceIdentity, or None if MAC is invalid/special.
        """
        if is_special_or_multicast_mac(mac):
            return None

        norm_mac = normalize_mac(mac)
        ts = timestamp_utc or get_utc_timestamp_iso()

        with self._lock:
            if norm_mac in self._devices:
                dev = self._devices[norm_mac]
                ips = list(dev.observed_ips)
                if ip and ip not in ips:
                    ips.append(ip)

                updated = DeviceIdentity(
                    observed_mac=dev.observed_mac,
                    observed_ips=ips,
                    first_seen=dev.first_seen,
                    last_seen=ts,
                    manufacturer_hint=dev.manufacturer_hint,
                    operator_assigned_device_class=dev.operator_assigned_device_class,
                    mapping_source=dev.mapping_source,
                    friendly_name=dev.friendly_name,
                    device_importance=dev.device_importance,
                    vulnerability_context=dev.vulnerability_context,
                    status=dev.status,
                    notes=dev.notes,
                )
                self._devices[norm_mac] = updated
                return updated
            else:
                hint = get_manufacturer_hint(norm_mac)
                ips = [ip] if ip else []

                if norm_mac in self._manual_mappings:
                    mapping = self._manual_mappings[norm_mac]
                    new_dev = DeviceIdentity(
                        observed_mac=norm_mac,
                        observed_ips=ips,
                        first_seen=ts,
                        last_seen=ts,
                        manufacturer_hint=hint,
                        operator_assigned_device_class=mapping.get("operator_assigned_device_class"),
                        mapping_source="MANUAL_OPERATOR",
                        friendly_name=mapping.get("friendly_name"),
                        device_importance=mapping.get("device_importance"),
                        vulnerability_context=mapping.get("vulnerability_context"),
                        status=mapping.get("status", "ACTIVE"),
                        notes=mapping.get("notes"),
                    )
                else:
                    new_dev = DeviceIdentity(
                        observed_mac=norm_mac,
                        observed_ips=ips,
                        first_seen=ts,
                        last_seen=ts,
                        manufacturer_hint=hint,
                        operator_assigned_device_class=None,
                        mapping_source="OBSERVED_DEFAULT",
                        friendly_name=None,
                        device_importance=None,
                        vulnerability_context=None,
                        status="ACTIVE",
                        notes=None,
                    )

                self._devices[norm_mac] = new_dev
                return new_dev

    def get_device(self, mac: str) -> DeviceIdentity | None:
        """Retrieve device identity by MAC address."""
        try:
            norm_mac = normalize_mac(mac)
        except ValueError:
            return None

        with self._lock:
            return self._devices.get(norm_mac)

    def get_device_by_ip(self, ip: str) -> DeviceIdentity | None:
        """Retrieve first device identity matching an observed IP address."""
        with self._lock:
            for dev in self._devices.values():
                if ip in dev.observed_ips:
                    return dev
        return None

    def get_all_devices(self) -> list[DeviceIdentity]:
        """Return snapshot list of all registered devices."""
        with self._lock:
            return list(self._devices.values())

    def clear(self) -> None:
        """Clear all registered devices and manual mappings."""
        with self._lock:
            self._devices.clear()
            self._manual_mappings.clear()
