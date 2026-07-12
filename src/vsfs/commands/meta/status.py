from __future__ import annotations

from dataclasses import dataclass

import typer
from rich.console import Console
from vsfs.core.console import cli_console
from rich.table import Table

from vsfs.core.context import AppContext
from vsfs.core.events.lifecycle import observe_command

console = cli_console()


@dataclass
class StatusCommandHandler:
    ctx: AppContext
    console: Console

    def run(self) -> None:
        status_styles = self.ctx.catalog_policy.get_policy().status_styles
        table = Table(title="VSFS command status", show_header=True, header_style="bold")
        table.add_column("Domain")
        table.add_column("Command")
        table.add_column("Status")
        table.add_column("Planned version")
        table.add_column("Notes")

        for record in self.ctx.command_catalog.list_commands():
            style = status_styles.get(record.status, "")
            planned = record.planned_version or "-"
            notes = record.notes or record.description
            table.add_row(
                record.domain,
                record.command,
                f"[{style}]{record.status}[/{style}]" if style else record.status,
                planned,
                notes,
            )

        self.console.print(table)


def register(app: typer.Typer, ctx: AppContext) -> None:
    handler = StatusCommandHandler(ctx, console)

    @app.command("status")
    @observe_command(ctx, "status")
    def status_cmd() -> None:
        """Show CLI command implementation status from the registry."""
        handler.run()
