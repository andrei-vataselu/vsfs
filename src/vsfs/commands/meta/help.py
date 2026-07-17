from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from io import StringIO

import typer
from rich.align import Align
from rich.panel import Panel
from rich.table import Table

from vsfs.commands._banner import turtle_banner
from vsfs.core.console import cli_console
from vsfs.core.context import AppContext
from vsfs.helpers.environment import contributor_dev_readme_path, contributor_workspace_available
from vsfs.core.platform import contributor_script
from vsfs.core.events.lifecycle import observe_command

console = cli_console()


@dataclass
class HelpCommandHandler:
    ctx: AppContext

    def _render_into(self, out, dev: bool) -> None:
        out.print(turtle_banner())
        out.print()

        top_level = [
            record
            for record in self.ctx.command_catalog.list_commands()
            if " " not in record.command
        ]
        by_domain: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for record in top_level:
            by_domain[record.domain].append((record.command, record.description))

        for domain in self.ctx.domain_registry.list_domains():
            rows = by_domain.get(domain.id)
            if not rows:
                continue
            out.print(Align.center(f"[dim]──────── {domain.label} ────────[/dim]"))
            table = Table(show_header=True, header_style="bold")
            table.add_column("Command")
            table.add_column("Description")
            for command, description in sorted(rows):
                table.add_row(command, description)
            out.print(Align.center(table))
            out.print()

        more_lines = ["Run vsfs <command> --help for flags and examples."]
        more_lines.append("Repo: https://github.com/andrei-vataselu/vsfs")
        more_lines.append("Documentation: https://andrei-vataselu.github.io/Version-Shift-Forecasting-System/")
        if dev and contributor_workspace_available():
            readme = contributor_dev_readme_path()
            dev_readme = str(readme) if readme else "src/dev/README.md"
            more_lines.extend(
                [
                    "",
                    "Contributor workspace:",
                    f"  Guide: {dev_readme}",
                    f"  Local Neo4j: py {contributor_script('up')}",
                    "  Config: vsfs setup --dev (see src/dev/vsfs.yaml)",
                ]
            )
        out.print()
        out.print(Align.center(Panel.fit("\n".join(more_lines), title="More help", border_style="dim")))

    def render(self, dev: bool) -> str:
        buffer = StringIO()
        out = cli_console(file=buffer, force_terminal=False, width=120)
        self._render_into(out, dev=dev)
        return buffer.getvalue()


    def print(self, dev: bool) -> None:
        self._render_into(console, dev=dev)


def render_help_text(dev: bool, ctx: AppContext | None = None) -> str:
    from vsfs.core.container import get_container

    context = ctx or get_container().context
    return HelpCommandHandler(context).render(dev)


def register(app: typer.Typer, ctx: AppContext) -> None:
    handler = HelpCommandHandler(ctx)

    @app.command("help")
    @observe_command(ctx, "help")
    def help_cmd(
        dev: bool = typer.Option(
            False,
            "--dev",
            help="Show contributor local-development pointers (src/dev/ folder).",
        ),
    ) -> None:
        """Overview of VSFS commands."""
        handler.print(dev=dev)
