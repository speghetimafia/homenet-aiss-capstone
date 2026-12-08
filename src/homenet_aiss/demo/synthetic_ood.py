"""Proposed synthetic OOD generator, unavailable until a specific human gate exists.

This module does not run inference. Its approval check precedes any fixture access.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.fixture_loader import DemoFixtureLoader

GATE_PATH = Path('research/gates/capstone-synthetic-ood-authorization.json')
PROTOCOL_PATH = Path('docs/capstone/SYNTHETIC_OOD_PROTOCOL_PROPOSED.md')


def verify_approval(root: Path) -> None:
    """Fail closed before accessing source rows; no approval file is created here."""
    gate_path = root / GATE_PATH
    if not gate_path.is_file():
        raise PermissionError('Synthetic OOD research approval is absent')
    try:
        gate = json.loads(gate_path.read_text(encoding='utf-8'))
        digest = hashlib.sha256((root / PROTOCOL_PATH).read_bytes()).hexdigest()
    except (OSError, ValueError) as exc:
        raise PermissionError('Synthetic OOD approval is unreadable') from exc
    if (gate.get('status') != 'APPROVED_FOR_SYNTHETIC_OOD_DEMO'
            or gate.get('protocol_sha256') != digest
            or not gate.get('approved_by') or not gate.get('approved_at_utc')):
        raise PermissionError('Synthetic OOD approval is invalid or does not match the protocol')


def transform_values(values: np.ndarray, names: list[str]) -> np.ndarray:
    """Apply the predeclared deterministic perturbation to an independently supplied vector."""
    if names != GovernedContractLoader.FROZEN_115_FEATURE_NAMES:
        raise ValueError('Feature names or order do not match the frozen schema')
    result = np.asarray(values, dtype=np.float64).copy()
    if result.shape != (115,) or not np.isfinite(result).all():
        raise ValueError('Expected 115 finite input features')
    for i, name in enumerate(names):
        if name.endswith('_mean'):
            result[i] *= 10.0
    if not np.isfinite(result).all():
        raise ValueError('Perturbation produced non-finite features')
    return result


def generate_approved(root: Path, output_dir: Path) -> dict[str, str]:
    """Generate the fixed, labeled vector after approval; never run a detector."""
    root = root.resolve()
    verify_approval(root)
    output_dir = output_dir.resolve()
    if output_dir.is_relative_to(root) and not output_dir.is_relative_to(root / 'runtime_data'):
        raise ValueError('Within the checkout, output must be under ignored runtime_data/')
    fixture = DemoFixtureLoader(root / 'fixtures/demo').load()
    if fixture.fixture_id != 'FIXTURE-DEMO-DANMINI-10-20260818' or fixture.device != 'Danmini_Doorbell':
        raise ValueError('Unexpected governed source fixture')
    names = list(fixture.df.columns)
    source = np.asarray(fixture.get_row(0), dtype=np.float64)
    result = transform_values(source, names)
    output_dir.mkdir(parents=True, exist_ok=False)
    csv = output_dir / 'synthetic-ood.csv'
    pd.DataFrame([result], columns=names).to_csv(csv, index=False)
    metadata = {'mode': 'SYNTHETIC_OOD_DEMO', 'source_mode': 'OFFLINE_REPLAY',
                'scientific_role': 'NOT_RESEARCH_EVIDENCE', 'traffic_claim': 'NOT_REAL_ATTACK',
                'source_fixture_id': fixture.fixture_id, 'source_row': 0,
                'source_fixture_sha256': fixture.csv_sha256,
                'schema_header_sha256': fixture.schema_header_sha256,
                'source_vector_sha256': hashlib.sha256(np.ascontiguousarray(source).tobytes()).hexdigest(),
                'transformed_vector_sha256': hashlib.sha256(np.ascontiguousarray(result).tobytes()).hexdigest(),
                'transformed_csv_sha256': hashlib.sha256(csv.read_bytes()).hexdigest(),
                'model_inference': 'NOT_PERFORMED'}
    (output_dir / 'manifest.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    return metadata


def main(argv: list[str] | None = None) -> int:
    import argparse
    from homenet_aiss.core.resource_root import resource_root

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True, help='New output directory outside frozen evidence')
    args = parser.parse_args(argv)
    try:
        metadata = generate_approved(resource_root(), args.output_dir)
    except (PermissionError, OSError, ValueError) as exc:
        parser.exit(1, f'Synthetic OOD generation blocked: {exc}\n')
    print(json.dumps(metadata, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
