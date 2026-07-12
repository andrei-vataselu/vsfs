from __future__ import annotations

import functools
from collections.abc import Callable
from typing import ParamSpec, TypeVar

import typer

from vsfs.core.context import AppContext
from vsfs.core.events import CommandFailed, CommandFinished, CommandStarted

P = ParamSpec("P")
R = TypeVar("R")


def observe_command(ctx: AppContext, command_name: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorator that publishes command lifecycle events to the injected event bus."""

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            ctx.events.publish(CommandStarted(command=command_name))
            try:
                result = func(*args, **kwargs)
            except typer.Exit as exc:
                ctx.events.publish(CommandFinished(command=command_name, exit_code=exc.exit_code))
                raise
            except Exception as exc:
                ctx.events.publish(CommandFailed(command=command_name, error=str(exc)))
                raise
            else:
                ctx.events.publish(CommandFinished(command=command_name, exit_code=0))
                return result

        return wrapper

    return decorator
