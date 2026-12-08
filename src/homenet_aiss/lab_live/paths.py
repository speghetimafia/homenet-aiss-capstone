"""Keep lab-generated outputs away from every Git repository's governed files."""
from pathlib import Path
import subprocess


def validate_output(path: Path) -> Path:
    resolved = path.resolve()
    parent = resolved.parent
    while not parent.exists():
        if parent == parent.parent:
            break
        parent = parent.parent
    result = subprocess.run(['git', '-C', str(parent), 'rev-parse', '--show-toplevel'],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, check=False)
    if result.returncode == 0:
        root = Path(result.stdout.strip()).resolve()
        if resolved.is_relative_to(root) and not resolved.is_relative_to(root / 'runtime_data' / 'lab_live'):
            raise ValueError('lab outputs inside a Git repository require runtime_data/lab_live')
    return path
