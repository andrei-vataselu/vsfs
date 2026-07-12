from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
DEV_DIR = SRC_ROOT / "dev"
SCRIPTS_DIR = SRC_ROOT / "scripts"
DIST_DIR = REPO_ROOT / "dist"
BUILD_DIR = REPO_ROOT / "build"
VENV_RELEASE = REPO_ROOT / ".venv-release"


def python_executable() -> str:
    return sys.executable


def venv_python() -> Path:
    if sys.platform == "win32":
        return VENV_RELEASE / "Scripts" / "python.exe"
    return VENV_RELEASE / "bin" / "python"


def venv_vsfs() -> Path:
    if sys.platform == "win32":
        return VENV_RELEASE / "Scripts" / "vsfs.exe"
    return VENV_RELEASE / "bin" / "vsfs"


def contributor_tool_script(name: str) -> str:
    """Repo-relative path to a cross-platform contributor Python tool."""
    return f"src/scripts/dev_{name}.py"
