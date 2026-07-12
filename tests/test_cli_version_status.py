from __future__ import annotations

from typer.testing import CliRunner

from vsfs.main import app

runner = CliRunner()


def test_vsfs_version_command() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "VSFS" in result.stdout
    assert "Python" in result.stdout


def test_vsfs_status_command() -> None:
    result = runner.invoke(app, ["status"])
    assert result.exit_code == 0
    assert "setup" in result.stdout
    assert "implemented" in result.stdout
    assert "neo4j connect" in result.stdout
