from __future__ import annotations

from functools import lru_cache
from pathlib import Path

_PKG = Path(__file__).resolve()
SRC_ROOT = _PKG.parents[1]
REPO_ROOT = _PKG.parents[2]

DEV_DIR = SRC_ROOT / "dev"
AWS_DIR = SRC_ROOT / "aws"
SCRIPTS_DIR = SRC_ROOT / "scripts"
DOCS_DIR = REPO_ROOT / "docs"
TESTS_DIR = REPO_ROOT / "tests"

DEFAULT_CFN_TEMPLATE_REL = "src/aws/cloudformation/vsfs-stack.yaml"
DEFAULT_CFN_TEMPLATE = AWS_DIR / "cloudformation" / "vsfs-stack.yaml"


def contributor_tool_script(name: str) -> str:
    """Repo-relative path to a cross-platform contributor Python tool."""
    return f"src/scripts/dev_{name}.py"


@lru_cache(maxsize=1)
def contributor_dev_readme() -> Path:
    return DEV_DIR / "README.md"


def contributor_workspace_marker() -> Path:
    """Path used to detect a contributor checkout (not a release-only install)."""
    return contributor_dev_readme()
