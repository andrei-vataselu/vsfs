from __future__ import annotations

from vsfs.core.events.types import DomainEvent


class EventBus:
    """In-process observer bus (publish/subscribe)."""

    def __init__(self) -> None:
        self._subscribers: list[EventSubscriber] = []

    def subscribe(self, subscriber: EventSubscriber) -> None:
        self._subscribers.append(subscriber)

    def publish(self, event: DomainEvent) -> None:
        for subscriber in tuple(self._subscribers):
            subscriber.on_event(event)


class EventSubscriber:
    """Observer interface — extend to react to domain events."""

    def on_event(self, event: DomainEvent) -> None:
        raise NotImplementedError
