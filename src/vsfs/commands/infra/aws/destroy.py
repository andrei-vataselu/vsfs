from __future__ import annotations

from pathlib import Path

import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext
from vsfs.infrastructure.aws.cloudformation import CloudFormationDeployer

console = cli_console()


def register(aws_app: typer.Typer, ctx: AppContext) -> None:
    @aws_app.command("destroy")
    def destroy(
        config_path: Path | None = typer.Option(
            None, "--config", "-c", help="Path to vsfs.yaml (default: cwd or VSFS_CONFIG)."
        ),
        stack_name: str | None = typer.Option(None, help="Override CloudFormation stack name."),
        yes: bool = typer.Option(False, "--yes", help="Skip confirmation."),
    ) -> None:
        """Destroy VSFS CloudFormation stack."""
        if not yes:
            console.print("[red]Refusing to destroy without --yes[/red]")
            raise typer.Exit(code=1)

        path = ctx.resolve_config_path(config_path)
        try:
            cfg = ctx.load_config(path)
        except (FileNotFoundError, ValueError) as exc:
            console.print(f"[red]Cannot load config:[/red] {exc}")
            raise typer.Exit(code=1) from exc

        deploy_cfg = cfg.aws.deploy.model_copy(deep=True)
        if stack_name:
            deploy_cfg.stack_name = stack_name
        CloudFormationDeployer(deploy_cfg).destroy()
