from __future__ import annotations

from unittest.mock import patch

from vsfs.helpers import versioning


def test_release_build_detects_clean_semver() -> None:
    with patch.object(versioning, "package_version", return_value="0.2.0"):
        with patch.object(versioning, "version_tuple", return_value=(0, 2, 0)):
            assert versioning.is_release_build() is True
            assert versioning.release_tag_label() == "v0.2.0"


def test_dev_build_detects_hatch_vcs_dev_suffix() -> None:
    with patch.object(
        versioning,
        "package_version",
        return_value="0.1.dev2+g95b340749.d20260711",
    ):
        with patch.object(
            versioning,
            "version_tuple",
            return_value=(0, 1, "dev2", "g95b340749.d20260711"),
        ):
            assert versioning.is_release_build() is False
            assert versioning.release_tag_label() is None


def test_version_info_mentions_github_release_on_tagged_build() -> None:
    with patch.object(versioning, "package_version", return_value="0.2.0"):
        with patch.object(versioning, "version_tuple", return_value=(0, 2, 0)):
            with patch.object(versioning, "is_release_install", return_value=True):
                with patch.object(versioning, "_git_commit_short", return_value="abc1234"):
                    lines = versioning.version_info_lines()
    assert any("GitHub release: v0.2.0" in line for line in lines)
