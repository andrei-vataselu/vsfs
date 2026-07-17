from __future__ import annotations

from dataclasses import dataclass

import typer
from rich.console import Console
from rich.table import Table

from vsfs.core.console import cli_console
from vsfs.core.context import AppContext
from vsfs.core.events.lifecycle import observe_command

console = cli_console()


@dataclass
class RecentCommandHandler:
    ctx: AppContext
    console: Console

    def run(self, limit: int) -> None:
        table = Table(title=f"Recent VSFS command executions (last {limit})", show_header=True)
        table.add_column("Time")
        table.add_column("Command")
        table.add_column("Result")
        table.add_column("Exit")
        table.add_column("Error")

        for record in self.ctx.command_history.recent(limit=limit):
            result = "PASS" if record.passed else "FAIL"
            result_style = "green" if record.passed else "red"
            table.add_row(
                record.finished_at.strftime("%Y-%m-%d %H:%M:%S"),
                record.command,
                f"[{result_style}]{result}[/{result_style}]",
                str(record.exit_code),
                record.error or "-",
            )

        self.console.print(table)


def register(app: typer.Typer, ctx: AppContext) -> None:
    handler = RecentCommandHandler(ctx, console)

    @app.command("recent")
    @observe_command(ctx, "recent")
    def recent_cmd(
        limit: int = typer.Option(
            20,
            "--limit",
            "-n",
            min=1,
            max=200,
            help="How many recent command executions to show.",
        ),
    ) -> None:
        """Show recent command pass/fail status and errors from the event bus history."""
        handler.run(limit)
