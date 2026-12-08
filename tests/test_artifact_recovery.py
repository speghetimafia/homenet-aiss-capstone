import hashlib
import json
from pathlib import Path

import pytest

from homenet_aiss.demo import recover_artifacts as recovery


def test_recovery_verifies_every_file_before_copy_and_never_replaces(tmp_path, monkeypatch):
    repo, source = tmp_path / "repo", tmp_path / "source"
    source.mkdir()
    manifest_path = repo / "research/contracts/track-a-freeze-manifest.json"
    manifest_path.parent.mkdir(parents=True)
    entries = {}
    for name in ("pre", "if", "ae"):
        data = name.encode()
        (source / name).write_bytes(data)
        entries[name] = hashlib.sha256(data).hexdigest()
    manifest = {"devices": {"device": {
        "preprocessor": {"relative_path": "pre", "sha256": entries["pre"]},
        "isolation_forest_primary": {"relative_path": "if", "sha256": entries["if"]},
        "autoencoder": {"retained_seed_models": {"42": {"checkpoint_relative_path": "ae", "checkpoint_sha256": entries["ae"]}}},
    }}}
    data = json.dumps(manifest).encode()
    manifest_path.write_bytes(data)
    monkeypatch.setattr(recovery, "MANIFEST_SHA256", hashlib.sha256(data).hexdigest())
    (source / "ae").unlink()
    with pytest.raises(FileNotFoundError, match=entries["ae"]):
        recovery.recover(source, repo, "device")
    assert not (repo / recovery.ATTEMPT).exists()
    (source / "ae").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        recovery.recover(source, repo, "device")
    assert not (repo / recovery.ATTEMPT).exists()
    (source / "ae").write_bytes(b"ae")
    assert len(recovery.recover(source, repo, "device")) == 3
    assert recovery.recover(source, repo, "device") == []
    (repo / recovery.ATTEMPT / "pre").write_bytes(b"different")
    with pytest.raises(ValueError, match="Destination already exists"):
        recovery.recover(source, repo, "device")
    assert (repo / recovery.ATTEMPT / "pre").read_bytes() == b"different"
    with pytest.raises(ValueError, match="Unknown device or seed"):
        recovery.recover(source, repo, "unknown")
    manifest_path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="manifest SHA-256 mismatch"):
        recovery.recover(source, repo, "device")
