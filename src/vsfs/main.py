from __future__ import annotations

import typer

from vsfs.commands.registry import register_all_commands
from vsfs.core.cli_group import configured_group
from vsfs.core.container import AppContainer, get_container
from vsfs.core.platform import configure_stdio


def create_app(container: AppContainer | None = None) -> typer.Typer:
    app_container = container or get_container()
    ctx = app_container.context

    group_cls = configured_group(
        app_container.catalog_policy.get_policy().suggestion,
        bus=ctx.events,
    )
    app = typer.Typer(
        name="vsfs",
        help="Version Shift Forecasting System — API change impact analysis.",
        no_args_is_help=True,
        cls=group_cls,
    )

    register_all_commands(app, container=app_container)
    return app


configure_stdio()
app = create_app()


if __name__ == "__main__":
    app()
