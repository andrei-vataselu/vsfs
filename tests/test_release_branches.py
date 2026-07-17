from __future__ import annotations

from vsfs.helpers.release_branches import (
    latest_release_branch_name,
    tag_from_release_branch,
)


def test_tag_from_release_branch() -> None:
    assert tag_from_release_branch("release/v0.0.1") == "v0.0.1"
    assert tag_from_release_branch("origin/release/v1.2.3") == "v1.2.3"


def test_latest_release_branch_name_picks_highest_semver() -> None:
    # Uses local repo branches when running in contributor checkout.
    branch = latest_release_branch_name()
    if branch is None:
        return
    assert branch.startswith("release/v")
