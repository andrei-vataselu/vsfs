from __future__ import annotations

from typer.testing import CliRunner

from vsfs.main import app

runner = CliRunner(mix_stderr=True)


def test_unknown_command_suggests_scan() -> None:
    result = runner.invoke(app, ["scna"])
    assert result.exit_code != 0
    output = result.stdout.lower()
    assert "did you mean" in output
    assert "scan" in output


def test_unknown_aws_subcommand_suggests_deploy() -> None:
    result = runner.invoke(app, ["aws", "depoy"])
    assert result.exit_code != 0
    output = result.stdout.lower()
    assert "did you mean" in output
    assert "deploy" in output
