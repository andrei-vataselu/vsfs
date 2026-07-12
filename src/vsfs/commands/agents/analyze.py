import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("analyze")
    def analyze_cmd() -> None:
        """Analyze impact for a change set."""
        _ = ctx
        console.print("[yellow]analyze stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
