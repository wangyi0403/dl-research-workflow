"""Run a command from a project with process-local temporary and cache paths."""
from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


def project_environment(project: Path, parent: dict[str, str] | None = None) -> dict[str, str]:
    project = project.resolve(strict=True)
    if not (project / 'AGENTS.md').is_file() or not (project / 'skill-manifest.json').is_file():
        raise ValueError('Select an initialized research project, not a global agent directory.')
    root = project / 'tmp'
    folders = {'TEMP':'process','TMP':'process','TMPDIR':'process',
               'MPLCONFIGDIR':'cache/matplotlib','XDG_CACHE_HOME':'cache',
               'HF_HOME':'cache/huggingface','TORCH_HOME':'cache/torch',
               'JOBLIB_TEMP_FOLDER':'joblib','PIP_CACHE_DIR':'cache/pip','UV_CACHE_DIR':'cache/uv',
               'TEXMFVAR':'cache/texmf-var'}
    paths = {name: (root / relative).resolve() for name, relative in folders.items()}
    for target in paths.values():
        if not target.is_relative_to(project) or target == project:
            raise ValueError(f'Project temporary directory resolves outside its storage area: {target}')
    # Child processes need an existing temp directory. Tools create their own caches on use.
    paths['TEMP'].mkdir(parents=True, exist_ok=True)
    env = dict(os.environ if parent is None else parent)
    env.update({name: str(path) for name, path in paths.items()})
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    return env


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command:
        parser.error('Provide a command after --.')
    project = args.project.resolve(strict=True)
    return subprocess.run(command, cwd=project, env=project_environment(project), check=False).returncode


if __name__ == '__main__':
    raise SystemExit(main())
