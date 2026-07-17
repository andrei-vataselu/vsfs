from __future__ import annotations

import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext
from vsfs.core.events.lifecycle import observe_command
from vsfs.helpers.versioning import version_info_lines

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("version")
    @observe_command(ctx, "version")
    def version_cmd() -> None:
        """Show VSFS version, Python, install type, and GitHub release metadata."""
        for line in version_info_lines():
            console.print(line)
