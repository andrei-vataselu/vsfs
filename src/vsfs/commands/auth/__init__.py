from __future__ import annotations

import typer

from vsfs.commands.auth import login
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    login.register(app, ctx)
