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


def test_vsfs_recent_command() -> None:
    runner.invoke(app, ["version"])
    runner.invoke(app, ["status"])
    result = runner.invoke(app, ["recent", "--limit", "5"])
    assert result.exit_code == 0
    assert "Recent VSFS command executions" in result.stdout
    assert "PASS" in result.stdout or "FAIL" in result.stdout


def test_vsfs_help_shows_turtle_banner() -> None:
    result = runner.invoke(app, ["help"])
    assert result.exit_code == 0
    assert "_____     ____" in result.stdout
    assert "|_|_| |_|_|" in result.stdout
