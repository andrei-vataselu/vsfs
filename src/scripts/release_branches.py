from __future__ import annotations

import re
import subprocess
from pathlib import Path

RELEASE_BRANCH_RE = re.compile(
    r"^release/v(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$"
)


def normalize_branch_name(branch: str) -> str:
    name = branch.strip()
    if name.startswith("refs/heads/"):
        name = name.removeprefix("refs/heads/")
    if name.startswith("origin/"):
        name = name.removeprefix("origin/")
    return name


def tag_from_release_branch(branch: str) -> str:
    """Map ``release/v1.2.3`` to ``v1.2.3``."""
    name = normalize_branch_name(branch)
    match = RELEASE_BRANCH_RE.match(name)
    if not match:
        raise ValueError(
            f"invalid release branch: {branch!r} (expected release/vMAJOR.MINOR.PATCH)"
        )
    return (
        f"v{match.group('major')}.{match.group('minor')}.{match.group('patch')}"
    )


def parse_release_branch_version(branch: str) -> tuple[int, int, int]:
    return _parse_tag_version(tag_from_release_branch(branch))


def _parse_tag_version(tag: str) -> tuple[int, int, int]:
    match = re.match(r"^v?(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$", tag.strip())
    if not match:
        raise ValueError(f"invalid semver tag: {tag!r}")
    return (
        int(match.group("major")),
        int(match.group("minor")),
        int(match.group("patch")),
    )


def _list_release_branch_names(repo_root: Path) -> list[str]:
    try:
        completed = subprocess.run(
            [
                "git",
                "branch",
                "-a",
                "--list",
                "*release/v*",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=repo_root,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

    names: list[str] = []
    for line in completed.stdout.splitlines():
        raw = line.strip().lstrip("* ").strip()
        if not raw:
            continue
        name = normalize_branch_name(raw)
        if RELEASE_BRANCH_RE.match(name):
            names.append(name)
    return names


def latest_release_branch_name(repo_root: Path | None = None) -> str | None:
    """Highest semver ``release/v*`` branch in the local repo (after fetch)."""
    root = repo_root or Path(__file__).resolve().parents[2]
    branches = _list_release_branch_names(root)
    if not branches:
        return None

    def sort_key(branch: str) -> tuple[int, int, int]:
        return parse_release_branch_version(branch)

    return max(branches, key=sort_key)


def latest_release_branch_tag(repo_root: Path | None = None) -> str | None:
    branch = latest_release_branch_name(repo_root)
    if branch is None:
        return None
    return tag_from_release_branch(branch)
