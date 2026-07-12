import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("watch")
    def watch_cmd() -> None:
        """Run change watches and schedulers."""
        _ = ctx
        console.print("[yellow]watch stub[/yellow] — not implemented yet.")
        raise typer.Exit(code=0)
