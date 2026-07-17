from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from vsfs.commands.setup.wizard import SetupWizardOptions, dev_defaults, run_setup_wizard
from vsfs.configuration.reader import load_config
from vsfs.main import app

runner = CliRunner()


def test_non_interactive_setup_writes_valid_yaml(tmp_path: Path) -> None:
    config_path = tmp_path / "vsfs.yaml"
    opts = SetupWizardOptions(
        config_path=config_path,
        non_interactive=True,
        force=True,
        tenant_id="acme-test",
        tenant_name="Acme Test",
    )
    cfg = run_setup_wizard(opts)
    assert config_path.is_file()
    loaded = load_config(config_path)
    assert loaded.tenant.id == cfg.tenant.id == "acme-test"
    assert loaded.storage.neo4j.uri.startswith("bolt://")


def test_dev_defaults_non_interactive(tmp_path: Path) -> None:
    config_path = tmp_path / "dev.yaml"
    opts = SetupWizardOptions(
        config_path=config_path,
        dev=True,
        non_interactive=True,
        force=True,
    )
    cfg = run_setup_wizard(opts)
    defaults = dev_defaults()
    assert cfg.tenant.id == defaults["tenant_id"]
    assert cfg.storage.neo4j.uri == defaults["neo4j_uri"]
    assert cfg.aws.deploy.enabled is False
    loaded = load_config(config_path)
    assert loaded.tenant.id == "dev-local"


def test_setup_cli_dev_non_interactive(tmp_path: Path) -> None:
    config_path = tmp_path / "vsfs.yaml"
    result = runner.invoke(
        app,
        [
            "setup",
            "--dev",
            "--non-interactive",
            "--force",
            "-c",
            str(config_path),
        ],
    )
    assert result.exit_code == 0, result.stdout
    assert "_____     ____" in result.stdout
    cfg = load_config(config_path)
    assert cfg.tenant.id == "dev-local"
    assert cfg.aws.deploy.enabled is False


def test_setup_refuses_overwrite_without_force(tmp_path: Path) -> None:
    config_path = tmp_path / "vsfs.yaml"
    config_path.write_text("tenant: {}\n", encoding="utf-8")
    result = runner.invoke(
        app,
        ["setup", "--non-interactive", "-c", str(config_path)],
    )
    assert result.exit_code == 0
    assert "force" in result.stdout.lower()
