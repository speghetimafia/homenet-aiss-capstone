"""Pydantic schemas for HomeNet-AiSS demonstration decision service and REST API."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictInt, field_validator, model_validator

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.constants import GOVERNED_AE_SEEDS, GOVERNED_DEVICES

NumericValue = Union[StrictFloat, StrictInt]


class PolicySimulationRequest(BaseModel):
    """Explicit hypothetical decisions; no detector is invoked."""
    model_config = ConfigDict(extra="forbid")
    if_decision: StrictInt = Field(ge=0, le=1)
    ae_decision: StrictInt = Field(ge=0, le=1)
    vulnerability: StrictInt = Field(ge=0, le=1)
    importance: StrictInt = Field(ge=0, le=1)
    persist: bool = False
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")


class DecisionRequest(BaseModel):
    """Request schema for evaluating a 115-feature IoT traffic record."""

    model_config = ConfigDict(extra="forbid")

    device_name: str = Field(
        ...,
        description="Governed IoT device name.",
        examples=["Danmini_Doorbell"],
    )
    features: list[NumericValue] | dict[str, NumericValue] = Field(
        ...,
        description="Canonical 115-feature representation as an ordered list of finite floats or keyed dict.",
    )
    schema_header_sha256: str | None = Field(
        None,
        description="Authoritative SHA-256 digest of canonical 115-feature schema header. Required when features is a list.",
    )
    ae_seed: int = Field(
        42,
        description="Autoencoder model seed (42, 1337, 2026, 7, 99).",
    )
    context_preset: str | None = Field(
        None,
        description="Governed context regime preset ('CTX_LOW' or 'CTX_HIGH').",
    )
    vulnerability_context: int | None = Field(
        None,
        description="Binary vulnerability context indicator V in {0, 1}.",
    )
    device_criticality: int | None = Field(
        None,
        description="Binary device importance / criticality indicator D in {0, 1}.",
    )
    policy: str = Field(
        "all",
        description="Response policy to evaluate ('P0', 'P1', 'P2', or 'all').",
    )
    persist: bool = Field(
        True,
        description="Whether to persist this demonstration decision event to durable storage.",
    )
    source_identifier: str | None = Field(
        None,
        description="Optional client-provided provenance source identifier.",
    )

    @field_validator("device_name")
    @classmethod
    def validate_device_name(cls, v: str) -> str:
        if v not in GOVERNED_DEVICES:
            raise ValueError(f"Unknown device '{v}'. Governed devices are: {GOVERNED_DEVICES}")
        return v

    @field_validator("ae_seed")
    @classmethod
    def validate_ae_seed(cls, v: int) -> int:
        if v not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unsupported AE seed {v}. Governed seeds are: {GOVERNED_AE_SEEDS}")
        return v

    @field_validator("policy")
    @classmethod
    def validate_policy(cls, v: str) -> str:
        if v not in ("P0", "P1", "P2", "all"):
            raise ValueError(f"Unsupported policy '{v}'. Supported: P0, P1, P2, all")
        return v

    @field_validator("context_preset")
    @classmethod
    def validate_preset(cls, v: str | None) -> str | None:
        if v is not None and v not in ("CTX_LOW", "CTX_HIGH"):
            raise ValueError(f"Unknown context preset '{v}'. Supported: CTX_LOW, CTX_HIGH")
        return v

    @field_validator("vulnerability_context")
    @classmethod
    def validate_v(cls, v: int | None) -> int | None:
        if v is not None and v not in (0, 1):
            raise ValueError(f"vulnerability_context V must be binary {{0, 1}}, got {v}")
        return v

    @field_validator("device_criticality")
    @classmethod
    def validate_d(cls, v: int | None) -> int | None:
        if v is not None and v not in (0, 1):
            raise ValueError(f"device_criticality D must be binary {{0, 1}}, got {v}")
        return v

    @model_validator(mode="after")
    def validate_features_and_context(self) -> DecisionRequest:
        canonical = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
        expected_hash = SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256

        # 1. Validate features schema & numeric values
        if isinstance(self.features, list):
            if not self.schema_header_sha256:
                raise ValueError(
                    "schema_header_sha256 is required when submitting features as an ordered list. "
                    f"Expected frozen hash: '{expected_hash}'"
                )
            if self.schema_header_sha256 != expected_hash:
                raise ValueError(
                    f"schema_header_sha256 mismatch: expected '{expected_hash}', got '{self.schema_header_sha256}'"
                )

            if len(self.features) != 115:
                raise ValueError(f"features list must contain exactly 115 elements, got {len(self.features)}")

            for idx, val in enumerate(self.features):
                if not math.isfinite(val):
                    raise ValueError(f"feature element at index {idx} must be a finite number, got {val}")

        elif isinstance(self.features, dict):
            if self.schema_header_sha256 is not None and self.schema_header_sha256 != expected_hash:
                raise ValueError(
                    f"schema_header_sha256 mismatch: expected '{expected_hash}', got '{self.schema_header_sha256}'"
                )

            dict_keys_set = set(self.features.keys())
            canonical_set = set(canonical)

            missing = [c for c in canonical if c not in dict_keys_set]
            unexpected = [c for c in dict_keys_set if c not in canonical_set]

            if missing or unexpected:
                details: list[str] = []
                if missing:
                    details.append(f"missing {len(missing)} features (e.g. {missing[:3]})")
                if unexpected:
                    details.append(f"unexpected {len(unexpected)} features (e.g. {unexpected[:3]})")
                raise ValueError(f"features dict schema mismatch: {'; '.join(details)}")

            for k, val in self.features.items():
                if not math.isfinite(val):
                    raise ValueError(f"feature '{k}' must be a finite number, got {val}")

        # 2. Validate context mutual exclusivity
        has_preset = self.context_preset is not None
        has_explicit_v = self.vulnerability_context is not None
        has_explicit_d = self.device_criticality is not None

        if has_preset and (has_explicit_v or has_explicit_d):
            exp_v = 0 if self.context_preset == "CTX_LOW" else 1
            exp_d = 0 if self.context_preset == "CTX_LOW" else 1
            if (has_explicit_v and self.vulnerability_context != exp_v) or (
                has_explicit_d and self.device_criticality != exp_d
            ):
                raise ValueError(
                    f"Conflicting context: preset '{self.context_preset}' conflicts with explicit V={self.vulnerability_context}, D={self.device_criticality}"
                )

        if (has_explicit_v and not has_explicit_d) or (has_explicit_d and not has_explicit_v):
            raise ValueError(
                "Incomplete explicit context: both vulnerability_context and device_criticality must be provided together"
            )

        return self


class DemoRunRequest(BaseModel):
    """Request schema for running a decision on the built-in sample demonstration fixture."""

    model_config = ConfigDict(extra="forbid")

    device_name: str | None = Field(
        None,
        description="Optional target device name. If provided, must match fixture manifest device ('Danmini_Doorbell').",
    )
    ae_seed: int = Field(
        42,
        description="Autoencoder model seed (42, 1337, 2026, 7, 99).",
    )
    context_preset: str | None = Field(
        "CTX_HIGH",
        description="Governed context regime preset ('CTX_LOW' or 'CTX_HIGH').",
    )
    vulnerability_context: int | None = Field(
        None,
        description="Binary vulnerability context indicator V in {0, 1}.",
    )
    device_criticality: int | None = Field(
        None,
        description="Binary device importance / criticality indicator D in {0, 1}.",
    )
    policy: str = Field(
        "all",
        description="Response policy to evaluate ('P0', 'P1', 'P2', or 'all').",
    )
    row_index: int = Field(
        0,
        ge=0,
        le=9,
        description="Row index (0-9) from the built-in 10-row demonstration fixture.",
    )
    persist: bool = Field(
        True,
        description="Whether to persist this demonstration decision event to durable storage.",
    )

    @field_validator("device_name")
    @classmethod
    def validate_device_name(cls, v: str | None) -> str | None:
        if v is not None and v != "Danmini_Doorbell":
            raise ValueError(f"device_name '{v}' does not match fixture device. Built-in demo fixture is for 'Danmini_Doorbell' only.")
        return v

    @field_validator("ae_seed")
    @classmethod
    def validate_ae_seed(cls, v: int) -> int:
        if v not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unsupported AE seed {v}. Governed seeds are: {GOVERNED_AE_SEEDS}")
        return v

    @field_validator("policy")
    @classmethod
    def validate_policy(cls, v: str) -> str:
        if v not in ("P0", "P1", "P2", "all"):
            raise ValueError(f"Unsupported policy '{v}'. Supported: P0, P1, P2, all")
        return v


class DecisionResponse(BaseModel):
    """Response schema returned by the decision service."""

    event_id: str | None = None
    persisted: bool
    decision_record: dict[str, Any]
    service_metadata: dict[str, Any]


class EventListResponse(BaseModel):
    """Paginated list of demonstration decision events."""

    items: list[dict[str, Any]]
    total_count: int
    limit: int
    offset: int


class PersistenceHealth(BaseModel):
    """Sanitized persistence status."""

    status: str
    backend: str = "sqlite"
    event_count: int
    writable: bool = True


class HealthResponse(BaseModel):
    """Application health status response."""

    status: str
    service: str = "HomeNet-AiSS Demonstration Decision Service"
    version: str = "0.1.0"
    mode: str = "OFFLINE_DEMO"
    action_mode: str = "SIMULATED_OFFLINE"
    persistence: PersistenceHealth


class RuntimeCapabilities(BaseModel):
    """Immutable runtime capabilities descriptor."""

    mode: str = "OFFLINE_DEMO"
    action_mode: str = "SIMULATED_OFFLINE"
    supported_devices: list[str] = GOVERNED_DEVICES
    supported_ae_seeds: list[int] = GOVERNED_AE_SEEDS
    supported_policies: list[str] = ["P0", "P1", "P2", "all"]
    supported_context_presets: list[str] = ["CTX_LOW", "CTX_HIGH"]
    context_domain: dict[str, Any] = {
        "vulnerability_context_v": [0, 1],
        "device_criticality_d": [0, 1],
        "composite_risk_r": [0, 1, 2],
    }
    feature_count: int = 115
    schema_header_sha256: str = SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256
    available_actions: list[str] = ["MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"]
    network_enforcement_available: bool = False
    live_capture_available: bool = False
