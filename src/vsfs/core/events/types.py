from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True, slots=True, kw_only=True)
class DomainEvent:
    """Base type for observable VSFS lifecycle events."""

    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))

    def event_name(self) -> str:
        return self.__class__.__name__


@dataclass(frozen=True, slots=True, kw_only=True)
class CommandStarted(DomainEvent):
    command: str


@dataclass(frozen=True, slots=True, kw_only=True)
class CommandFinished(DomainEvent):
    command: str
    exit_code: int = 0


@dataclass(frozen=True, slots=True, kw_only=True)
class CommandFailed(DomainEvent):
    command: str
    error: str


@dataclass(frozen=True, slots=True, kw_only=True)
class UnknownCommandTyped(DomainEvent):
    typed: str
    suggestions: tuple[str, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigWritten(DomainEvent):
    path: str
    tenant_id: str


@dataclass(frozen=True, slots=True, kw_only=True)
class ConfigValidated(DomainEvent):
    path: str
    tenant_id: str
    repo_count: int


def event_payload(event: DomainEvent) -> dict[str, Any]:
    data = {key: value for key, value in event.__dict__.items() if key != "timestamp"}
    data["event"] = event.event_name()
    data["timestamp"] = event.timestamp.isoformat()
    return data
