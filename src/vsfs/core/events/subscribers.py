from __future__ import annotations

from rich.console import Console

from vsfs.core.console import cli_console

from vsfs.core.events.bus import EventSubscriber
from vsfs.core.events.types import (
    CommandFailed,
    CommandFinished,
    CommandStarted,
    ConfigValidated,
    ConfigWritten,
    DomainEvent,
    UnknownCommandTyped,
    event_payload,
)


class LoggingEventSubscriber(EventSubscriber):
    """Development observer that records domain events to the console."""

    def __init__(self, console: Console | None = None, *, enabled: bool = True) -> None:
        self._console = console or cli_console(stderr=True)
        self._enabled = enabled

    def on_event(self, event: DomainEvent) -> None:
        if not self._enabled:
            return
        if isinstance(event, CommandStarted):
            self._console.print(f"[dim]event[/dim] {event.command} started")
            return
        if isinstance(event, CommandFinished):
            self._console.print(
                f"[dim]event[/dim] {event.command} finished (exit={event.exit_code})"
            )
            return
        if isinstance(event, CommandFailed):
            self._console.print(f"[dim]event[/dim] {event.command} failed: {event.error}")
            return
        if isinstance(event, UnknownCommandTyped):
            suggestions = ", ".join(event.suggestions) if event.suggestions else "-"
            self._console.print(
                f"[dim]event[/dim] unknown command {event.typed!r} (suggestions: {suggestions})"
            )
            return
        if isinstance(event, (ConfigWritten, ConfigValidated)):
            payload = event_payload(event)
            self._console.print(f"[dim]event[/dim] {payload['event']}: {payload}")
            return
        self._console.print(f"[dim]event[/dim] {event.event_name()}")
