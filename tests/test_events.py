from __future__ import annotations

from vsfs.core.container import get_container, reset_container
from vsfs.core.events import ConfigWritten, EventBus, EventSubscriber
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
