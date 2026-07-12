import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("policy")
    def policy_cmd() -> None:
        """Evaluate policy rules against findings."""
        _ = ctx
        console.print("[yellow]policy stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
