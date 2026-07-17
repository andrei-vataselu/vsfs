from __future__ import annotations

import re
import subprocess
import sys

# Import from src/scripts when executed in-repo, or as scripts package when imported.
try:
    from release_branches import latest_release_branch_name, latest_release_branch_tag  # type: ignore
except ImportError:  # pragma: no cover
    from scripts.release_branches import latest_release_branch_name, latest_release_branch_tag

_GIT_SHA_RE = re.compile(r"\+g([0-9a-f]+)", re.IGNORECASE)
_RELEASE_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


def package_version() -> str:
    try:
        from vsfs._version import __version__
    except ImportError:
        return "0.0.0+unknown"
    return __version__


def version_tuple() -> tuple[int | str, ...]:
    try:
        from vsfs._version import __version_tuple__
    except ImportError:
        return (0, 0, 0)
    return __version_tuple__


def commit_id_from_version_file() -> str | None:
    try:
        from vsfs._version import commit_id
    except ImportError:
        return None
    return commit_id


def is_release_build() -> bool:
    """True when the installed wheel was built from a clean semver git tag."""
    return _RELEASE_VERSION_RE.match(package_version()) is not None


def release_tag_label() -> str | None:
    """GitHub release tag for release builds, e.g. v0.2.0."""
    if not is_release_build():
        return None
    return f"v{package_version()}"


def _git_commit_short() -> str | None:
    commit = commit_id_from_version_file()
    if commit:
        return commit[:12] if len(commit) > 12 else commit

    version = package_version()
    match = _GIT_SHA_RE.search(version)
    if match:
        return match.group(1)[:12]

    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    commit = result.stdout.strip()
    return commit or None


def version_info_lines(is_release_install: bool) -> list[str]:
    version = package_version()
    install = "release" if is_release_install else "contributor"
    lines = [
        f"VSFS {version}",
        f"Python {sys.version.split()[0]} ({sys.executable})",
        f"Install: {install}",
    ]

    tag = release_tag_label()
    if tag:
        lines.append(f"GitHub release: {tag}")
    elif "dev" in version_tuple():
        latest = latest_release_branch_tag()
        if latest:
            branch = latest_release_branch_name()
            lines.append(f"Latest production release: {latest} ({branch})")
        else:
            lines.append("Build: development on main (push release/v* for production releases)")

    commit = _git_commit_short()
    if commit:
        lines.append(f"Commit: {commit}")

    return lines
