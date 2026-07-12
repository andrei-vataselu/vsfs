#!/usr/bin/env python3
"""Suggest and validate the next release tag."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import REPO_ROOT, python_executable  # noqa: E402


def main() -> int:
    py = python_executable()
    validate = Path(__file__).resolve().parent / "validate-release-tag.py"
    suggested = subprocess.run(
        [py, str(validate), "--suggest"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    print(f"Suggested next tag: {suggested}")
    print(f"Validate with: {py} src/scripts/validate-release-tag.py {suggested}")
    return subprocess.run([py, str(validate), suggested], cwd=REPO_ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
