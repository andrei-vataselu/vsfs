#!/usr/bin/env python3
"""Install the latest release wheel into .venv-release (non-editable)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import DIST_DIR, REPO_ROOT, VENV_RELEASE, python_executable, venv_python, venv_vsfs  # noqa: E402


def _latest_wheel() -> Path | None:
    wheels = sorted(DIST_DIR.glob("vsfs-*.whl"), key=lambda path: path.stat().st_mtime, reverse=True)
    return wheels[0] if wheels else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-build", action="store_true", help="Skip building the wheel first")
    args = parser.parse_args(argv)

    py = python_executable()
    if not args.skip_build:
        build_script = Path(__file__).resolve().parent / "build.py"
        completed = subprocess.run([py, str(build_script)], cwd=REPO_ROOT, check=False)
        if completed.returncode != 0:
            return completed.returncode

    if not VENV_RELEASE.is_dir():
        subprocess.run([py, "-m", "venv", str(VENV_RELEASE)], check=True)

    wheel = _latest_wheel()
    if wheel is None:
        print("No wheel found in dist/. Run: py src/scripts/build.py", file=sys.stderr)
        return 1

    subprocess.run(
        [str(venv_python()), "-m", "pip", "install", "--force-reinstall", str(wheel)],
        check=True,
    )

    print()
    print("Installed release wheel (non-editable). Try:")
    print(f"  py {venv_vsfs()} version")
    print("Or run via venv Python:")
    print(f"  {venv_python()} -m vsfs.main version")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
