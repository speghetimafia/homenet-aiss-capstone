"""Device identity model and OUI vendor identification for HomeNet-AiSS."""

from __future__ import annotations

import re
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

# Static table of common IoT and network equipment vendor OUI prefixes (lower-case 3-byte prefix)
OUI_VENDOR_MAP: dict[str, str] = {
    # Raspberry Pi Foundation
    "b8:27:eb": "Raspberry Pi Foundation",
    "dc:a6:32": "Raspberry Pi Foundation",
    "e4:5f:01": "Raspberry Pi Foundation",
    "e4:5f:02": "Raspberry Pi Foundation",
    "28:cd:c1": "Raspberry Pi Trading Ltd",
    "d8:3a:dd": "Raspberry Pi Trading Ltd",
    # Espressif Systems (ESP8266 / ESP32)
    "24:0a:c4": "Espressif Inc.",
    "24:6f:28": "Espressif Inc.",
    "24:b2:de": "Espressif Inc.",
    "30:ae:a4": "Espressif Inc.",
    "3c:61:05": "Espressif Inc.",
    "3c:71:bf": "Espressif Inc.",
    "40:f5:20": "Espressif Inc.",
    "48:3f:da": "Espressif Inc.",
    "48:55:19": "Espressif Inc.",
    "4c:11:ae": "Espressif Inc.",
    "54:43:b2": "Espressif Inc.",
    "54:5a:a6": "Espressif Inc.",
    "5c:cf:7f": "Espressif Inc.",
    "60:01:94": "Espressif Inc.",
    "68:c6:3a": "Espressif Inc.",
    "70:03:9f": "Espressif Inc.",
    "7c:df:a1": "Espressif Inc.",
    "80:7d:3a": "Espressif Inc.",
    "84:0d:8e": "Espressif Inc.",
    "84:f3:eb": "Espressif Inc.",
    "8c:aa:b5": "Espressif Inc.",
    "90:97:d5": "Espressif Inc.",
    "a0:20:a6": "Espressif Inc.",
    "a4:cf:12": "Espressif Inc.",
    "a8:03:2a": "Espressif Inc.",
    "ac:67:b2": "Espressif Inc.",
    "b4:e6:2d": "Espressif Inc.",
    "bc:dd:c2": "Espressif Inc.",
    "c4:4f:33": "Espressif Inc.",
    "c4:dd:57": "Espressif Inc.",
    "cc:50:e3": "Espressif Inc.",
    "d4:d4:da": "Espressif Inc.",
    "d8:a0:1d": "Espressif Inc.",
    "dc:4f:22": "Espressif Inc.",
    "e0:98:06": "Espressif Inc.",
    "e8:31:cd": "Espressif Inc.",
    "ec:62:60": "Espressif Inc.",
    "ec:fa:bc": "Espressif Inc.",
    # Tuya / Smart Plugs / IoT Modules
    "10:5a:f7": "Tuya Smart Inc.",
    "18:69:d8": "Tuya Smart Inc.",
    "50:8a:06": "Tuya Smart Inc.",
    "68:57:2d": "Tuya Smart Inc.",
    "70:89:76": "Tuya Smart Inc.",
    "74:a7:8e": "Tuya Smart Inc.",
    "80:7a:bf": "Tuya Smart Inc.",
    "84:f7:03": "Tuya Smart Inc.",
    "a0:92:08": "Tuya Smart Inc.",
    "bc:33:ac": "Tuya Smart Inc.",
    "c8:2b:96": "Tuya Smart Inc.",
    "d4:a6:51": "Tuya Smart Inc.",
    "ec:1b:bd": "Tuya Smart Inc.",
    # TP-Link
    "50:c7:bf": "TP-Link Technologies Co.,Ltd.",
    "60:32:b1": "TP-Link Technologies Co.,Ltd.",
    "68:ff:7b": "TP-Link Technologies Co.,Ltd.",
    "70:4f:57": "TP-Link Technologies Co.,Ltd.",
    "98:da:c4": "TP-Link Technologies Co.,Ltd.",
    "9c:a2:f4": "TP-Link Technologies Co.,Ltd.",
    "ac:84:c6": "TP-Link Technologies Co.,Ltd.",
    "b0:be:76": "TP-Link Technologies Co.,Ltd.",
    "c0:06:c3": "TP-Link Technologies Co.,Ltd.",
    "c0:25:e9": "TP-Link Technologies Co.,Ltd.",
    "c4:6e:1f": "TP-Link Technologies Co.,Ltd.",
    "d8:0d:17": "TP-Link Technologies Co.,Ltd.",
    "d8:47:32": "TP-Link Technologies Co.,Ltd.",
    "dc:fe:18": "TP-Link Technologies Co.,Ltd.",
    "e8:48:b8": "TP-Link Technologies Co.,Ltd.",
    "ec:08:6b": "TP-Link Technologies Co.,Ltd.",
    "f4:f2:6d": "TP-Link Technologies Co.,Ltd.",
    "f8:1a:67": "TP-Link Technologies Co.,Ltd.",
    # Philips Lighting
    "00:17:88": "Philips Lighting BV",
    "ec:b5:fa": "Philips Lighting BV",
    # Amazon / Ring / Echo
    "00:fc:8b": "Amazon Technologies Inc.",
    "0c:47:c9": "Amazon Technologies Inc.",
    "18:74:2e": "Amazon Technologies Inc.",
    "34:d2:70": "Amazon Technologies Inc.",
    "38:f7:3d": "Amazon Technologies Inc.",
    "40:b4:cd": "Amazon Technologies Inc.",
    "44:65:0d": "Amazon Technologies Inc.",
    "50:dc:e7": "Amazon Technologies Inc.",
    "54:40:99": "Amazon Technologies Inc.",
    "68:37:e9": "Amazon Technologies Inc.",
    "68:54:fd": "Amazon Technologies Inc.",
    "74:75:48": "Amazon Technologies Inc.",
    "84:d6:d0": "Amazon Technologies Inc.",
    "a0:02:dc": "Amazon Technologies Inc.",
    "ac:63:be": "Amazon Technologies Inc.",
    "b4:7c:9c": "Amazon Technologies Inc.",
    "cc:f4:11": "Amazon Technologies Inc.",
    "fc:65:de": "Amazon Technologies Inc.",
    "fc:a6:67": "Amazon Technologies Inc.",
    # Google / Nest
    "00:1a:11": "Google, Inc.",
    "1c:56:fe": "Google, Inc.",
    "20:df:b9": "Google, Inc.",
    "30:fd:38": "Google, Inc.",
    "48:d6:d5": "Google, Inc.",
    "54:60:09": "Google, Inc.",
    "6c:ad:f8": "Google, Inc.",
    "74:c6:3b": "Google, Inc.",
    "94:eb:2c": "Google, Inc.",
    "a4:77:33": "Google, Inc.",
    "b8:27:c5": "Google, Inc.",
    "d8:6c:63": "Google, Inc.",
    "e4:f0:42": "Google, Inc.",
    "f8:0f:f9": "Google, Inc.",
    "f8:8f:ca": "Google, Inc.",
    # Samsung / SmartThings
    "00:07:ab": "Samsung Electronics Co.,Ltd",
    "00:12:47": "Samsung Electronics Co.,Ltd",
    "00:15:99": "Samsung Electronics Co.,Ltd",
    "28:27:bf": "Samsung Electronics Co.,Ltd",
    "2c:44:01": "Samsung Electronics Co.,Ltd",
    "30:cd:a7": "Samsung Electronics Co.,Ltd",
    "48:44:f7": "Samsung Electronics Co.,Ltd",
    "50:85:69": "Samsung Electronics Co.,Ltd",
    "68:05:71": "Samsung Electronics Co.,Ltd",
    "84:25:19": "Samsung Electronics Co.,Ltd",
    "b8:27:eb": "Raspberry Pi Foundation",
    "cc:07:ab": "Samsung Electronics Co.,Ltd",
    # Dahua Technology
    "3c:ef:8c": "Zhejiang Dahua Technology Co., Ltd.",
    "48:1d:92": "Zhejiang Dahua Technology Co., Ltd.",
    "74:c2:46": "Zhejiang Dahua Technology Co., Ltd.",
    "90:02:a9": "Zhejiang Dahua Technology Co., Ltd.",
    "a0:bd:1d": "Zhejiang Dahua Technology Co., Ltd.",
    "bc:32:53": "Zhejiang Dahua Technology Co., Ltd.",
    # Hikvision
    "10:12:48": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "18:68:cb": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "28:57:be": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "40:b0:34": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "44:19:b6": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "54:c4:15": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "70:b3:d5": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "bc:ad:28": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "c0:56:e3": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
    "ec:a8:6b": "Hangzhou Hikvision Digital Technology Co.,Ltd.",
}

_MAC_CLEAN_RE = re.compile(r"^[0-9a-f]{12}$")


def normalize_mac(mac: str | None) -> str:
    """Normalize arbitrary MAC address string to standard lowercase colon-delimited format (aa:bb:cc:dd:ee:ff).

    Raises:
        ValueError: If mac string is None, empty, or cannot be parsed as a valid 6-byte MAC.
    """
    if not mac or not isinstance(mac, str):
        raise ValueError(f"Invalid MAC address: {mac!r}")

    cleaned = re.sub(r"[\W_]+", "", mac.strip().lower())
    if not _MAC_CLEAN_RE.match(cleaned):
        raise ValueError(f"Cannot normalize invalid MAC address '{mac}'")

    return ":".join(cleaned[i : i + 2] for i in range(0, 12, 2))


def get_manufacturer_hint(mac: str) -> str | None:
    """Lookup manufacturer hint by OUI prefix using the local curated table.

    NOTE: Manufacturer hint is a local static heuristic only (not derived from live IEEE
    registry queries) and MUST NOT be treated as proof of exact device model, N-BaIoT class,
    firmware version, or vulnerability profile.
    """
    try:
        norm = normalize_mac(mac)
    except ValueError:
        return None

    prefix = norm[:8]  # "aa:bb:cc"
    return OUI_VENDOR_MAP.get(prefix)


class DeviceIdentity(BaseModel):
    """Passive device identity record combining observation state, OUI hint, and manual operator overrides."""

    model_config = ConfigDict(extra="forbid")

    observed_mac: str = Field(..., description="Normalized hardware MAC address.")
    observed_ips: list[str] = Field(
        default_factory=list,
        description="Unique IP addresses observed associated with this MAC.",
    )
    first_seen: str = Field(..., description="UTC ISO-8601 timestamp of first observation.")
    last_seen: str = Field(..., description="UTC ISO-8601 timestamp of most recent observation.")
    manufacturer_hint: str | None = Field(
        None,
        description="Manufacturer name inferred from local curated OUI table (heuristic only, not proof of device class).",
    )
    operator_assigned_device_class: str | None = Field(
        None,
        description="Operator assigned testbed device class (e.g. 'TESTBED_DOORBELL'). Distinct from manufacturer_hint and frozen_model_device_class. None indicates UNKNOWN.",
    )
    mapping_source: Literal["OBSERVED_DEFAULT", "MANUAL_OPERATOR", "OUI_HINT"] = Field(
        "OBSERVED_DEFAULT",
        description="Provenance of device identity and classification metadata.",
    )
    friendly_name: str | None = Field(
        None,
        description="Human-readable device label configured by operator.",
    )
    device_importance: int | None = Field(
        None,
        description="Operator-configured criticality/importance factor (e.g. 0 or 1).",
    )
    vulnerability_context: int | None = Field(
        None,
        description="Operator-configured demonstration scenario context factor (e.g. 0 or 1). Demonstrative only; NOT derived from CVE/CVSS assessments.",
    )
    status: str = Field("ACTIVE", description="Device lifecycle status in testbed.")
    notes: str | None = Field(None, description="Operator notes or observation annotations.")
