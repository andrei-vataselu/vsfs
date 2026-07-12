from __future__ import annotations

from vsfs.core.command_catalog import CommandCatalog, build_command_catalog
from vsfs.core.container import AppContainer, get_container, reset_container
from vsfs.core.context import AppContext
from vsfs.core.models import CommandRecord, DomainDefinition
from vsfs.core.package_data import PackageDataLoader

__all__ = [
    "AppContainer",
    "AppContext",
    "CommandCatalog",
    "CommandRecord",
    "DomainDefinition",
    "PackageDataLoader",
    "build_command_catalog",
    "get_container",
    "list_commands",
    "load_command_registry",
    "registry_yaml_path",
    "reset_container",
]


def load_command_registry() -> tuple[CommandRecord, ...]:
    return get_container().command_catalog.load()


def list_commands() -> list[CommandRecord]:
    return get_container().command_catalog.list_commands()


def registry_yaml_path():
    return get_container().command_catalog.resolve_path()
