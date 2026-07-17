from __future__ import annotations

import typer

from vsfs.commands.meta import help, recent, status, version
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    help.register(app, ctx)
    version.register(app, ctx)
    status.register(app, ctx)
    recent.register(app, ctx)
