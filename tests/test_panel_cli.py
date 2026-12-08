from pathlib import Path

from homenet_aiss.service import panel_cli


def test_panel_preflight_with_trusted_models(tmp_path, capsys):
    assert panel_cli.main(['--check-only', '--db-path', str(tmp_path / 'panel.sqlite3')]) == 0
    output = capsys.readouterr().out
    assert 'Preflight passed' in output and 'SIMULATED_OFFLINE' in output


def test_panel_preflight_rejects_missing_resource_root(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('HOMENET_AISS_RESOURCE_ROOT', str(tmp_path))
    assert panel_cli.main(['--check-only', '--db-path', str(tmp_path / 'panel.sqlite3')]) == 1
    assert 'preflight failed' in capsys.readouterr().err.lower()


def test_panel_preflight_rejects_invalid_port(tmp_path, capsys):
    assert panel_cli.main(['--check-only', '--port', '0', '--db-path', str(tmp_path / 'panel.sqlite3')]) == 1
    assert 'preflight failed' in capsys.readouterr().err.lower()


def test_panel_preflight_rejects_missing_and_corrupt_models(tmp_path, monkeypatch, capsys):
    import shutil

    project = Path(__file__).resolve().parents[1]
    resource = tmp_path / 'resources'
    contract = resource / 'research/contracts'
    contract.mkdir(parents=True)
    shutil.copy2(project / 'research/contracts/track-a-freeze-manifest.json', contract)
    shutil.copytree(project / 'fixtures/demo', resource / 'fixtures/demo')
    monkeypatch.setenv('HOMENET_AISS_RESOURCE_ROOT', str(resource))
    db = tmp_path / 'not-created.sqlite3'
    assert panel_cli.main(['--check-only', '--db-path', str(db)]) == 1
    assert 'missing' in capsys.readouterr().err.lower()
    assert not db.exists()
    artifact = resource / 'experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/raw/Danmini_Doorbell/preprocessor.joblib'
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b'corrupt test artifact')
    assert panel_cli.main(['--check-only', '--db-path', str(db)]) == 1
    assert 'hash mismatch' in capsys.readouterr().err.lower()
    assert not db.exists()
