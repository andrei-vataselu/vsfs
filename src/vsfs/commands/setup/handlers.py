from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from vsfs.core.context import AppContext
from vsfs.core.events import ConfigValidated


@dataclass
class ValidateConfigHandler:
    """Validate vsfs.yaml against the schema."""

    ctx: AppContext
    console: Console

    def run(self, config_path: Path | None) -> None:
        path = self.ctx.resolve_config_path(config_path)
        try:
            cfg = self.ctx.load_config(path)
        except (FileNotFoundError, ValueError) as exc:
            self.console.print(f"[red]Validation failed:[/red] {exc}")
            raise typer.Exit(code=1) from exc

        self.ctx.events.publish(
            ConfigValidated(
                path=str(path),
                tenant_id=cfg.tenant.id,
                repo_count=len(cfg.repos),
            )
        )
        self.console.print(Panel(f"Config OK: [cyan]{path}[/cyan]", border_style="green"))
        self.console.print(f"Tenant: [bold]{cfg.tenant.id}[/bold]")
        self.console.print(f"Repos: {len(cfg.repos)}")
        if cfg.aws.deploy.enabled:
            self.console.print(
                f"AWS stack: {cfg.aws.deploy.stack_name} ({cfg.aws.deploy.region})"
            )
