#!/usr/bin/env python3
"""Install the release wheel and run vsfs version."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import REPO_ROOT, python_executable, venv_vsfs  # noqa: E402


def main() -> int:
    py = python_executable()
    install_script = Path(__file__).resolve().parent / "install_release.py"
    completed = subprocess.run([py, str(install_script)], cwd=REPO_ROOT, check=False)
    if completed.returncode != 0:
        return completed.returncode

    if not venv_vsfs().is_file():
        print(f"vsfs entry point not found at {venv_vsfs()}", file=sys.stderr)
        return 1

    return subprocess.run([str(venv_vsfs()), "version"], cwd=REPO_ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
