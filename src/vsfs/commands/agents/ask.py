import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("ask")
    def ask_cmd() -> None:
        """Ask the VSFS agent a question about impact."""
        _ = ctx
        console.print("[yellow]ask stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
