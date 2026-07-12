from __future__ import annotations

import typer

from vsfs.commands.governance import audit, policy
from vsfs.core.context import AppContext


def register(app: typer.Typer, ctx: AppContext) -> None:
    policy.register(app, ctx)
    audit.register(app, ctx)
