import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("scan")
    def scan_cmd() -> None:
        """Run scanners across configured repositories."""
        _ = ctx
        console.print("[yellow]scan stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
