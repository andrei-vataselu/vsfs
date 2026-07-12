from __future__ import annotations

import typer

from vsfs.commands.infra import aws
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    aws.register(app, ctx)
