from __future__ import annotations

import typer

from vsfs.commands.scanning import scan, watch
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    scan.register(app, ctx)
    watch.register(app, ctx)
