#!/usr/bin/env python3
"""Validate release git tags and release/v* production branches."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

RELEASE_BRANCH_RE = re.compile(
    r"^release/v(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$"
)
SEMVER_RE = re.compile(r"^v?(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")


def normalize_branch_name(branch: str) -> str:
    name = branch.strip()
    if name.startswith("refs/heads/"):
        name = name.removeprefix("refs/heads/")
    if name.startswith("origin/"):
        name = name.removeprefix("origin/")
    return name


def tag_from_release_branch(branch: str) -> str:
    name = normalize_branch_name(branch)
    match = RELEASE_BRANCH_RE.match(name)
    if not match:
        raise ValueError(
            f"invalid release branch: {branch!r} (expected release/vMAJOR.MINOR.PATCH)"
        )
    return (
        f"v{match.group('major')}.{match.group('minor')}.{match.group('patch')}"
    )


def _list_release_branch_names(repo_root: Path) -> list[str]:
    try:
        completed = subprocess.run(
            ["git", "branch", "-a", "--list", "*release/v*"],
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


def latest_release_branch_tag(repo_root: Path | None = None) -> str | None:
    root = repo_root or ROOT
    branches = _list_release_branch_names(root)
    if not branches:
        return None

    def sort_key(branch: str) -> tuple[int, int, int]:
        return parse_version(tag_from_release_branch(branch))

    return tag_from_release_branch(max(branches, key=sort_key))


def parse_version(tag: str) -> tuple[int, int, int]:
    match = SEMVER_RE.match(tag.strip())
    if not match:
        raise ValueError(f"invalid semver tag: {tag!r} (expected vMAJOR.MINOR.PATCH)")
    return (
        int(match.group("major")),
        int(match.group("minor")),
        int(match.group("patch")),
    )


def is_valid_next_version(previous: tuple[int, int, int], proposed: tuple[int, int, int]) -> bool:
    """True when proposed is a strictly newer semver than previous."""
    return proposed > previous


def latest_git_tag(repo_root: Path) -> str | None:
    try:
        completed = subprocess.run(
            [
                "git",
                "tag",
                "--list",
                "v*.*.*",
                "--sort=-v:refname",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=repo_root,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    for line in completed.stdout.splitlines():
        tag = line.strip()
        if tag:
            return tag
    return None


def validate_tag(proposed_tag: str, repo_root: Path | None = None) -> tuple[bool, str]:
    root = repo_root or ROOT
    try:
        proposed = parse_version(proposed_tag)
    except ValueError as exc:
        return False, str(exc)

    latest = latest_git_tag(root)
    if latest is None:
        return True, "no existing tags; proposed tag is acceptable"

    try:
        previous = parse_version(latest)
    except ValueError:
        return False, f"latest git tag {latest!r} is not valid semver"

    if is_valid_next_version(previous, proposed):
        return True, f"OK: {latest} -> v{proposed[0]}.{proposed[1]}.{proposed[2]}"

    prev_s = f"v{previous[0]}.{previous[1]}.{previous[2]}"
    prop_s = f"v{proposed[0]}.{proposed[1]}.{proposed[2]}"
    return False, (
        f"invalid bump {prev_s} -> {prop_s}: proposed version must be newer than the latest tag"
    )


def suggest_next_patch(repo_root: Path | None = None) -> str:
    root = repo_root or ROOT
    latest = latest_git_tag(root)
    if latest is None:
        return "v0.0.1"
    major, minor, patch = parse_version(latest)
    return f"v{major}.{minor}.{patch + 1}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", nargs="?", help="Proposed release tag, e.g. v0.2.0")
    parser.add_argument("--suggest", action="store_true", help="Print suggested next patch tag")
    parser.add_argument(
        "--from-branch",
        help="Release branch name (release/vMAJOR.MINOR.PATCH) to resolve as a tag",
    )
    parser.add_argument(
        "--latest-release-branch",
        action="store_true",
        help="Print the latest production release branch tag (e.g. v0.0.1)",
    )
    args = parser.parse_args(argv)

    if args.latest_release_branch:
        tag = latest_release_branch_tag()
        if tag:
            print(tag)
        return 0

    if args.from_branch:
        try:
            print(tag_from_release_branch(args.from_branch))
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0

    if args.suggest:
        print(suggest_next_patch())
        return 0

    if not args.tag:
        parser.error("tag is required unless --suggest, --from-branch, or --latest-release-branch is set")

    ok, message = validate_tag(args.tag)
    if ok:
        print(message)
        return 0
    print(message, file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
