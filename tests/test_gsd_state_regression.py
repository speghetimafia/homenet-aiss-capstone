"""Test to ensure .planning/STATE.md preserves valid GSD YAML frontmatter and required fields."""

from __future__ import annotations

from pathlib import Path


def test_gsd_state_yaml_frontmatter():
    state_path = Path(".planning/STATE.md")
    assert state_path.exists(), ".planning/STATE.md must exist"

    content = state_path.read_text(encoding="utf-8")
    assert content.startswith("---"), ".planning/STATE.md must begin with YAML frontmatter delimiter '---'"

    parts = content.split("---", 2)
    assert len(parts) >= 3, ".planning/STATE.md must contain opening and closing '---' frontmatter delimiters"

    frontmatter_text = parts[1].strip()
    fm_lines = frontmatter_text.splitlines()

    # Parse simple key-value YAML frontmatter without external yaml library
    fm_keys = set()
    for line in fm_lines:
        line_clean = line.strip()
        if ":" in line_clean and not line_clean.startswith("#"):
            key = line_clean.split(":", 1)[0].strip()
            fm_keys.add(key)

    required_keys = ["gsd_state_version", "milestone", "current_phase", "status", "progress"]
    for k in required_keys:
        assert k in fm_keys, f"Frontmatter missing required key '{k}'"


def test_b6a_and_b6b1_governance_state_reconciliation():
    """Assert .planning/STATE.md contains reconciled B6-A and B6-B1 governance state fields."""
    state_path = Path(".planning/STATE.md")
    content = state_path.read_text(encoding="utf-8")

    assert "status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED" in content, (
        "STATE.md must specify status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED"
    )
    assert "B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK" in content, (
        "STATE.md must specify disposition B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK"
    )
    assert "B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED" in content, (
        "STATE.md must contain B6-B1 parity status"
    )
    assert "FlowBuilder" not in content, (
        "STATE.md must not contain stale 'FlowBuilder' terminology"
    )
