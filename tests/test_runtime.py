from __future__ import annotations

import os
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from vsfs.commands.meta.help import render_help_text
from vsfs.helpers.environment import (
    contributor_workspace_available,
    dev_mode_active,
    is_release_install,
)
from vsfs.main import app

runner = CliRunner()


@pytest.mark.parametrize(
    ("env", "flag", "expected"),
    [
        ({}, False, False),
        ({}, True, True),
        ({"VSFS_DEV": "1"}, False, True),
        ({"VSFS_DEV": "true"}, False, True),
        ({"VSFS_DEV": "0"}, True, True),
    ],
)
def test_dev_mode_active(env: dict[str, str], flag: bool, expected: bool) -> None:
    with patch.dict(os.environ, env, clear=True):
        assert dev_mode_active(flag) is expected


def test_contributor_workspace_available_in_repo() -> None:
    assert contributor_workspace_available() is True
    assert is_release_install() is False


def test_default_help_text_no_dev_readme() -> None:
    text = render_help_text(dev=False)
    assert "src/dev/README" not in text
    assert "--dev" not in text
    assert "Create or update vsfs.yaml" in text


def test_dev_help_text_includes_contributor_section_when_workspace() -> None:
    if not contributor_workspace_available():
        pytest.skip("contributor workspace not present")
    text = render_help_text(dev=True)
    assert "src/dev/README" in text or "src\\dev\\README" in text
    assert "Contributor workspace" in text


def test_help_cli_default_no_dev_paths() -> None:
    result = runner.invoke(app, ["help"])
    assert result.exit_code == 0
    assert "src/dev/README" not in result.stdout


def test_help_cli_dev_flag() -> None:
    result = runner.invoke(app, ["help", "--dev"])
    assert result.exit_code == 0
    if contributor_workspace_available():
        assert "Contributor workspace" in result.stdout
