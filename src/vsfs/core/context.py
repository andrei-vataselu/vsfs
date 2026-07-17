from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vsfs.configuration.schema import VsfsConfig
from vsfs.core.command_catalog import CatalogPolicyService, CommandCatalog, DomainRegistry
from vsfs.core.events import CommandHistorySubscriber, EventBus
from vsfs.core.package_data import PackageDataLoader
from vsfs.core.protocols import ConfigReaderPort, ConfigWriterPort, PackageDataSource
from vsfs.core.setup_defaults import SetupDefaultsService
from vsfs.infrastructure.config_gateways import ConfigReaderGateway, ConfigWriterGateway
import os
from vsfs.helpers.environment import dev_mode_active
from vsfs.core.events import LoggingEventSubscriber


@dataclass(frozen=True, slots=True)
class AppContext:
    """Immutable application context passed to command handlers (dependency injection)."""

    package_data: PackageDataSource
    catalog_policy: CatalogPolicyService
    command_catalog: CommandCatalog
    domain_registry: DomainRegistry
    setup_defaults: SetupDefaultsService
    config_reader: ConfigReaderPort
    config_writer: ConfigWriterPort
    events: EventBus
    command_history: CommandHistorySubscriber

    @classmethod
    def bootstrap(
        cls,
        loader: PackageDataSource | None = None,
        *,
        observe_events: bool = True,
    ) -> AppContext:
        package_data = loader or PackageDataLoader()
        catalog_policy = CatalogPolicyService(package_data)
        events = EventBus()
        command_history = CommandHistorySubscriber()
        events.subscribe(command_history)
        if observe_events:
            enabled = dev_mode_active(False) or os.environ.get("VSFS_OBSERVE", "").lower() in (
                "1",
                "true",
                "yes",
            )
            events.subscribe(LoggingEventSubscriber(enabled=enabled))
        return cls(
            package_data=package_data,
            catalog_policy=catalog_policy,
            command_catalog=CommandCatalog(package_data, catalog_policy),
            domain_registry=DomainRegistry(package_data),
            setup_defaults=SetupDefaultsService(package_data),
            config_reader=ConfigReaderGateway(),
            config_writer=ConfigWriterGateway(),
            events=events,
            command_history=command_history,
        )

    def resolve_config_path(self, explicit: Path | None) -> Path:
        return self.config_reader.resolve(explicit)

    def load_config(self, path: Path | str | None = None) -> VsfsConfig:
        return self.config_reader.load(path)

    def write_config(self, cfg: VsfsConfig, path: Path) -> None:
        self.config_writer.write(cfg, path)
