import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("explore")
    def explore_cmd() -> None:
        """Explore a change with configured agents."""
        _ = ctx
        console.print("[yellow]explore stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
