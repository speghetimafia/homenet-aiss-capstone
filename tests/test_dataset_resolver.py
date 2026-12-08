"""Test dataset resolution and manifest verification."""

import pytest
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.core.errors import ManifestIntegrityError


def test_dataset_resolver_paths():
    resolver = DatasetResolver()
    assert len(resolver.DEVICES) == 9
    for dev in resolver.DEVICES:
        benign_path = resolver.get_benign_csv_path(dev)
        assert benign_path.name == "benign_traffic.csv"


def test_dataset_resolver_verifies_manifest_if_data_present():
    resolver = DatasetResolver()
    if resolver.is_dataset_available():
        res = resolver.verify_manifest()
        assert res["verified"] is True
        assert res["verified_files_count"] > 0
