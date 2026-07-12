from __future__ import annotations

from pathlib import Path

import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext
from vsfs.infrastructure.aws.cloudformation import CloudFormationDeployer

console = cli_console()


def register(aws_app: typer.Typer, ctx: AppContext) -> None:
    @aws_app.command("deploy")
    def deploy(
        config_path: Path | None = typer.Option(
            None, "--config", "-c", help="Path to vsfs.yaml (default: cwd or VSFS_CONFIG)."
        ),
        stack_name: str | None = typer.Option(None, help="Override CloudFormation stack name."),
        region: str | None = typer.Option(None, help="Override AWS region."),
    ) -> None:
        """Deploy VSFS CloudFormation stack."""
        path = ctx.resolve_config_path(config_path)
        try:
            cfg = ctx.load_config(path)
        except (FileNotFoundError, ValueError) as exc:
            console.print(f"[red]Cannot deploy:[/red] {exc}")
            raise typer.Exit(code=1) from exc

        deploy_cfg = cfg.aws.deploy.model_copy(deep=True)
        if stack_name:
            deploy_cfg.stack_name = stack_name
        if region:
            deploy_cfg.region = region

        CloudFormationDeployer(deploy_cfg).deploy()
