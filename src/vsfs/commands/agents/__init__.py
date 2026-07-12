from __future__ import annotations

import typer

from vsfs.commands.agents import analyze, ask, explore
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    ask.register(app, ctx)
    explore.register(app, ctx)
    analyze.register(app, ctx)
