from __future__ import annotations

import os
from pathlib import Path

from vsfs.helpers.paths import (
    DEV_DIR,
    REPO_ROOT,
    SRC_ROOT,
    contributor_dev_readme,
    contributor_workspace_marker,
)


def dev_mode_active(flag: bool) -> bool:
    """True when CLI --dev was passed or VSFS_DEV=1 (contributor env)."""
    if flag:
        return True
    return os.environ.get("VSFS_DEV", "").strip().lower() in ("1", "true", "yes")


def _candidate_repo_roots() -> list[Path]:
    roots: list[Path] = []
    seen: set[Path] = set()

    def add(path: Path) -> None:
        resolved = path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            roots.append(resolved)

    add(REPO_ROOT)
    add(SRC_ROOT)
    cwd = Path.cwd()
    add(cwd)
    for parent in cwd.parents:
        add(parent)
    return roots


def contributor_workspace_available() -> bool:
    """True when src/dev/README.md exists in the VSFS repository layout."""
    marker = contributor_workspace_marker()
    if marker.is_file():
        return True
    for root in _candidate_repo_roots():
        if (root / "src" / "dev" / "README.md").is_file():
            return True
        if (root / "dev" / "README.md").is_file():
            return True
    return False


def is_release_install() -> bool:
    """True for pip installs without the contributor dev/ tree."""
    return not contributor_workspace_available()


def contributor_dev_readme_path() -> Path | None:
    """Path to src/dev/README.md when the contributor workspace is present."""
    readme = contributor_dev_readme()
    if readme.is_file():
        return readme
    for root in _candidate_repo_roots():
        candidate = root / "src" / "dev" / "README.md"
        if candidate.is_file():
            return candidate
        legacy = root / "dev" / "README.md"
        if legacy.is_file():
            return legacy
    return None


def dev_env_example_path() -> Path:
    return DEV_DIR / ".env.example"
