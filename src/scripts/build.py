#!/usr/bin/env python3
"""Build a release wheel into dist/."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import BUILD_DIR, DIST_DIR, REPO_ROOT, python_executable  # noqa: E402


def main() -> int:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)

    py = python_executable()
    subprocess.run([py, "-m", "pip", "install", "build", "-q"], check=True)
    subprocess.run([py, "-m", "build", "--wheel"], cwd=REPO_ROOT, check=True)

    wheels = sorted(DIST_DIR.glob("*.whl"))
    for wheel in wheels:
        print(wheel)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
