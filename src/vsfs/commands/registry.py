from __future__ import annotations

import typer

from vsfs.core.container import AppContainer, get_container


def register_all_commands(app: typer.Typer, container: AppContainer | None = None) -> None:
    target = container or get_container()
    target.register_commands(app)
