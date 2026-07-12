import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("audit")
    def audit_cmd() -> None:
        """Audit VSFS operations and configuration."""
        _ = ctx
        console.print("[yellow]audit stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
