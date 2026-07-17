from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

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


@dataclass(frozen=True, slots=True)
class CommandExecutionRecord:
    command: str
    started_at: datetime
    finished_at: datetime
    passed: bool
    exit_code: int
    error: str | None = None


class CommandHistorySubscriber(EventSubscriber):
    """Stores a bounded in-memory command execution history."""

    def __init__(
        self,
        *,
        max_records: int = 500,
        retention_minutes: int = 180,
        prune_every: int = 25,
    ) -> None:
        self._records: deque[CommandExecutionRecord] = deque(maxlen=max_records)
        self._active: dict[str, datetime] = {}
        self._retention = timedelta(minutes=retention_minutes)
        self._prune_every = max(1, prune_every)
        self._events_seen = 0

    def on_event(self, event: DomainEvent) -> None:
        self._events_seen += 1
        if self._events_seen % self._prune_every == 0:
            self._prune_old_records()

        if isinstance(event, CommandStarted):
            self._active[event.command] = event.timestamp
            return

        if isinstance(event, CommandFinished):
            started = self._active.pop(event.command, event.timestamp)
            self._records.append(
                CommandExecutionRecord(
                    command=event.command,
                    started_at=started,
                    finished_at=event.timestamp,
                    passed=event.exit_code == 0,
                    exit_code=event.exit_code,
                )
            )
            return

        if isinstance(event, CommandFailed):
            started = self._active.pop(event.command, event.timestamp)
            self._records.append(
                CommandExecutionRecord(
                    command=event.command,
                    started_at=started,
                    finished_at=event.timestamp,
                    passed=False,
                    exit_code=1,
                    error=event.error,
                )
            )

    def recent(self, limit: int = 20) -> list[CommandExecutionRecord]:
        self._prune_old_records()
        if limit <= 0:
            return []
        return list(self._records)[-limit:][::-1]

    def _prune_old_records(self) -> None:
        cutoff = datetime.now(UTC) - self._retention
        while self._records and self._records[0].finished_at < cutoff:
            self._records.popleft()
