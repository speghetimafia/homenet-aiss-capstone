from pathlib import Path

import numpy as np
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo import synthetic_ood


def test_missing_gate_blocks_before_fixture_access(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('fixture access must not occur before approval')
    monkeypatch.setattr(synthetic_ood, 'DemoFixtureLoader', forbidden)
    with pytest.raises(PermissionError, match='approval is absent'):
        synthetic_ood.generate_approved(tmp_path, tmp_path / 'output')
    assert not (tmp_path / 'output').exists()


def test_transform_uses_only_dummy_non_governed_values():
    names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
    original = np.ones(115)
    transformed = synthetic_ood.transform_values(original, names)
    for name, value in zip(names, transformed):
        assert value == (10.0 if name.endswith('_mean') else 1.0)
    assert np.all(original == 1.0)
    with pytest.raises(ValueError):
        synthetic_ood.transform_values(np.ones(114), names)


def test_invalid_or_mismatched_gate_does_not_access_fixture(tmp_path, monkeypatch):
    import json
    gate = tmp_path / synthetic_ood.GATE_PATH
    protocol = tmp_path / synthetic_ood.PROTOCOL_PATH
    gate.parent.mkdir(parents=True)
    protocol.parent.mkdir(parents=True)
    protocol.write_text('test-only protocol', encoding='utf-8')
    gate.write_text(json.dumps({'status': 'APPROVED_FOR_SYNTHETIC_OOD_DEMO',
                                'protocol_sha256': '0' * 64,
                                'approved_by': 'test-only', 'approved_at_utc': 'test-only'}))
    monkeypatch.setattr(synthetic_ood, 'DemoFixtureLoader', lambda *args: pytest.fail('fixture must not be read'))
    with pytest.raises(PermissionError, match='does not match'):
        synthetic_ood.generate_approved(tmp_path, tmp_path / 'output')
    assert not (tmp_path / 'output').exists()
