from __future__ import annotations

import importlib

import typer

from vsfs.core.context import AppContext
from vsfs.core.protocols import PackageDataSource


class AppContainer:
    """Composition root — builds AppContext and registers CLI commands."""

    def __init__(
        self,
        loader: PackageDataSource | None = None,
        *,
        observe_events: bool = True,
    ) -> None:
        self._context = AppContext.bootstrap(loader, observe_events=observe_events)

    @property
    def context(self) -> AppContext:
        return self._context

    # Backward-compatible service accessors for scripts/tests
    @property
    def package_data(self) -> PackageDataSource:
        return self._context.package_data

    @property
    def catalog_policy(self):
        return self._context.catalog_policy

    @property
    def command_catalog(self):
        return self._context.command_catalog

    @property
    def domain_registry(self):
        return self._context.domain_registry

    @property
    def setup_defaults(self):
        return self._context.setup_defaults

    @property
    def events(self):
        return self._context.events

    def register_commands(self, app: typer.Typer) -> None:
        ctx = self._context
        for module_name in ctx.domain_registry.cli_modules():
            module = importlib.import_module(module_name)
            register = getattr(module, "register", None)
            if register is None:
                msg = f"{module_name} must expose register(app, ctx)"
                raise AttributeError(msg)
            register(app, ctx)


_container: AppContainer | None = None


def get_container(loader: PackageDataSource | None = None) -> AppContainer:
    global _container
    if loader is not None:
        return AppContainer(loader)
    if _container is None:
        _container = AppContainer()
    return _container


def reset_container() -> None:
    global _container
    _container = None
