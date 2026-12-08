"""Disabled Linux tooling tests; no shell, namespace mutation, or firewall backend."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pytest
from homenet_aiss.executor.network_actions import ActionRequest, ActionError
from homenet_aiss.executor.nft_lab import main, plan, inspect, preflight


def test_persistent_plan_idempotency_and_conflict(tmp_path):
    path = tmp_path / 'actions.jsonl'
    request = ActionRequest('test-1')
    first = plan(path, request)
    assert first['effect'] == 'NOT_APPLIED' and first['status'] == 'PROPOSED'
    assert plan(path, request) == first
    assert inspect(path) == [first]
    with pytest.raises(ActionError, match='conflicts'):
        plan(path, ActionRequest('test-1', ttl_seconds=40))
    assert len(path.read_text().splitlines()) == 1


def test_concurrent_plan_creation_is_serialized(tmp_path):
    journal = tmp_path / 'actions.jsonl'
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(lambda _: plan(journal, ActionRequest('same-id')), range(16)))
    assert all(row == rows[0] for row in rows)
    assert len(inspect(journal)) == 1


def test_disabled_commands_never_access_backend(tmp_path, capsys):
    for command in ('apply', 'rollback', 'recover'):
        assert main([command, '--journal', str(tmp_path / 'no-file'), '--action-id', 'x']) == 1
        assert 'disabled' in capsys.readouterr().err
    assert not (tmp_path / 'no-file').exists()
    assert preflight()['apply_enabled'] is False


def test_private_journal_guards(tmp_path):
    target = tmp_path / 'target'; target.write_text('untouched')
    link = tmp_path / 'link'; link.symlink_to(target)
    with pytest.raises(OSError): plan(link, ActionRequest('a'))
    assert target.read_text() == 'untouched'
    malformed = tmp_path / 'bad'; malformed.write_text('{broken}\n')
    malformed.chmod(0o600)
    with pytest.raises(ActionError, match='malformed'): inspect(malformed)
    bad_dir = tmp_path / 'public'; bad_dir.mkdir(mode=0o755)
    with pytest.raises(ActionError, match='owner-only'): plan(bad_dir / 'plan', ActionRequest('a'))


def test_cli_plan_inspect_and_scope_rejection(tmp_path, capsys):
    journal = str(tmp_path / 'plan.jsonl')
    assert main(['plan', '--journal', journal, '--action-id', 'safe', '--ttl-seconds', '30']) == 0
    assert json.loads(capsys.readouterr().out)['scope']['destination'] == '10.250.42.20'
    assert main(['inspect', '--journal', journal]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 1
    assert main(['plan', '--journal', journal, '--action-id', '../unsafe']) == 1
    assert len(inspect(Path(journal))) == 1
