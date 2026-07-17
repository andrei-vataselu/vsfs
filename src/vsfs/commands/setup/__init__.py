from __future__ import annotations

from pathlib import Path

import typer
from vsfs.commands._banner import turtle_banner
from vsfs.core.console import cli_console
from vsfs.core.context import AppContext
from vsfs.helpers.environment import contributor_workspace_available, dev_mode_active
from vsfs.helpers.paths import DEV_DIR
from vsfs.core.platform import contributor_script
from vsfs.core.events.lifecycle import observe_command
from rich.panel import Panel

from vsfs.commands.setup.handlers import ValidateConfigHandler
from vsfs.commands.setup.service import SetupWizardService
from vsfs.commands.setup.wizard import SetupWizardOptions

console = cli_console()


def _success_panel(cfg_path: Path, dev: bool, aws_enabled: bool) -> Panel:
    lines = [
        f"Wrote [cyan]{cfg_path}[/cyan]",
        "",
        "Next steps:",
        f"  -> [bold]vsfs validate -c {cfg_path}[/bold]",
    ]
    show_contributor_hints = dev_mode_active(dev) and contributor_workspace_available()
    if show_contributor_hints:
        lines.append(
            f"  -> Start Neo4j: [bold]py {contributor_script('up')}[/bold]"
        )
        lines.append(f"  -> Set [bold]NEO4J_PASSWORD[/bold] (see [cyan]{DEV_DIR / '.env.example'}[/cyan])")
    elif dev_mode_active(dev):
        lines.append("  -> Point Neo4j URI at your local or Aura instance in vsfs.yaml")
    if aws_enabled:
        lines.append("  -> [bold]vsfs aws deploy[/bold] when ready to provision infrastructure")
    else:
        lines.append("  -> AWS deploy is off; enable in config or re-run setup when needed")
    return Panel("\n".join(lines), title="VSFS Setup complete", border_style="green")


def register(app: typer.Typer, ctx: AppContext) -> None:
    wizard = SetupWizardService(ctx.setup_defaults, ctx.config_writer, ctx)
    validate_handler = ValidateConfigHandler(ctx, console)

    @app.command("setup")
    @observe_command(ctx, "setup")
    def setup(
        config_path: Path | None = typer.Option(
            None, "--config", "-c", help="Path to vsfs.yaml to create or update."
        ),
        dev: bool = typer.Option(
            False,
            "--dev",
            help="Use local development defaults (tenant dev-local, local Neo4j, AWS off).",
        ),
        non_interactive: bool = typer.Option(
            False,
            "--non-interactive",
            help="Write config from flags and defaults without prompts.",
        ),
        force: bool = typer.Option(False, "--force", help="Overwrite existing config."),
        tenant_id: str | None = typer.Option(None, "--tenant-id", help="Tenant identifier."),
        tenant_name: str | None = typer.Option(None, "--tenant-name", help="Tenant display name."),
        neo4j_uri: str | None = typer.Option(None, "--neo4j-uri", help="Neo4j Bolt URI."),
        aws_deploy: bool | None = typer.Option(
            None,
            "--aws-deploy/--no-aws-deploy",
            help="Enable or disable AWS CloudFormation deploy in config.",
        ),
        aws_region: str | None = typer.Option(None, "--aws-region", help="AWS region for deploy."),
        stack_name: str | None = typer.Option(None, "--stack-name", help="CloudFormation stack name."),
        environment_name: str | None = typer.Option(
            None, "--environment", help="Environment tag (e.g. dev, staging, prod)."
        ),
    ) -> None:
        """Interactive or scripted setup wizard for vsfs.yaml."""
        console.print(turtle_banner("VSFS Setup"))
        target = ctx.resolve_config_path(config_path)
        opts = SetupWizardOptions(
            config_path=target,
            dev=dev,
            non_interactive=non_interactive,
            force=force,
            tenant_id=tenant_id,
            tenant_name=tenant_name,
            neo4j_uri=neo4j_uri,
            aws_deploy_enabled=aws_deploy,
            aws_region=aws_region,
            stack_name=stack_name,
            environment_name=environment_name,
        )
        try:
            cfg = wizard.run(opts)
        except FileExistsError as exc:
            console.print(
                Panel(
                    f"{exc}\nUse [bold]--force[/bold] to overwrite or [bold]vsfs validate[/bold].",
                    title="VSFS Setup",
                    border_style="yellow",
                )
            )
            raise typer.Exit(code=0) from exc

        console.print(_success_panel(target, dev=dev, aws_enabled=cfg.aws.deploy.enabled))

    @app.command("validate")
    @observe_command(ctx, "validate")
    def validate(
        config_path: Path | None = typer.Option(
            None, "--config", "-c", help="Path to vsfs.yaml (default: cwd or VSFS_CONFIG)."
        ),
    ) -> None:
        """Validate vsfs.yaml against the schema."""
        validate_handler.run(config_path)
