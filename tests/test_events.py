from __future__ import annotations

from datetime import UTC, datetime

from vsfs.core.container import get_container, reset_container
from vsfs.core.events import (
    CommandFailed,
    CommandFinished,
    CommandHistorySubscriber,
    CommandStarted,
    ConfigWritten,
    EventBus,
    EventSubscriber,
)
from vsfs.core.events.types import DomainEvent


class RecordingSubscriber(EventSubscriber):
    def __init__(self) -> None:
        self.events: list[DomainEvent] = []

    def on_event(self, event: DomainEvent) -> None:
        self.events.append(event)


def test_event_bus_delivers_to_subscriber() -> None:
    bus = EventBus()
    recorder = RecordingSubscriber()
    bus.subscribe(recorder)
    bus.publish(ConfigWritten(path="/tmp/vsfs.yaml", tenant_id="acme"))
    assert len(recorder.events) == 1
    assert isinstance(recorder.events[0], ConfigWritten)


def test_setup_publishes_config_written_event(tmp_path) -> None:
    reset_container()
    from vsfs.commands.setup.wizard import SetupWizardOptions, run_setup_wizard

    container = get_container()
    recorder = RecordingSubscriber()
    container.context.events.subscribe(recorder)

    config_path = tmp_path / "vsfs.yaml"
    opts = SetupWizardOptions(
        config_path=config_path,
        dev=True,
        non_interactive=True,
        force=True,
    )
    run_setup_wizard(opts, ctx=container.context)
    assert any(isinstance(event, ConfigWritten) for event in recorder.events)


def test_command_history_subscriber_records_pass_and_fail() -> None:
    history = CommandHistorySubscriber(retention_minutes=60, prune_every=1)
    now = datetime.now(UTC)

    history.on_event(CommandStarted(command="status", timestamp=now))
    history.on_event(CommandFinished(command="status", exit_code=0, timestamp=now))
    history.on_event(CommandStarted(command="scan", timestamp=now))
    history.on_event(CommandFailed(command="scan", error="boom", timestamp=now))

    recent = history.recent(limit=10)
    assert len(recent) == 2
    assert recent[0].command == "scan"
    assert recent[0].passed is False
    assert recent[0].error == "boom"
    assert recent[1].command == "status"
    assert recent[1].passed is True
