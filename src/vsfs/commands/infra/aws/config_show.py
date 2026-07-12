from __future__ import annotations

from pathlib import Path

import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(aws_app: typer.Typer, ctx: AppContext) -> None:
    @aws_app.command("config")
    def config_show(
        config_path: Path | None = typer.Option(
            None, "--config", "-c", help="Path to vsfs.yaml (default: cwd or VSFS_CONFIG)."
        ),
    ) -> None:
        """Show effective AWS deploy settings from vsfs.yaml."""
        path = ctx.resolve_config_path(config_path)
        try:
            cfg = ctx.load_config(path)
        except (FileNotFoundError, ValueError) as exc:
            console.print(f"[red]Cannot load config:[/red] {exc}")
            raise typer.Exit(code=1) from exc

        deploy = cfg.aws.deploy
        console.print(f"[cyan]Config:[/cyan] {path}")
        console.print(f"  enabled: {deploy.enabled}")
        console.print(f"  region: {deploy.region}")
        console.print(f"  stack_name: {deploy.stack_name}")
        console.print(f"  template_path: {deploy.template_path}")
