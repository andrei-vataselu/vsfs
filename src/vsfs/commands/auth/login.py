import typer
from vsfs.core.console import cli_console

from vsfs.core.context import AppContext

console = cli_console()


def register(app: typer.Typer, ctx: AppContext) -> None:
    @app.command("login")
    def login_cmd(
        provider: str = typer.Option("aws", "--provider", help="Identity provider (aws, neo4j)."),
    ) -> None:
        """Authenticate with configured providers (stub)."""
        _ = ctx
        console.print(f"[yellow]login stub[/yellow]: provider={provider} — not implemented yet.")
        raise typer.Exit(code=0)
