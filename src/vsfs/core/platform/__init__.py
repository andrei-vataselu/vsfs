from __future__ import annotations

from typing import Any

from rich.console import Console

from vsfs.core.platform.base import HostPlatform, HostPlatformFactory
from vsfs.core.platform.factory import SystemHostPlatformFactory

_factory: HostPlatformFactory | None = None
_platform: HostPlatform | None = None


def get_host_platform_factory() -> HostPlatformFactory:
    global _factory
    if _factory is None:
        _factory = SystemHostPlatformFactory()
    return _factory


def set_host_platform_factory(factory: HostPlatformFactory | None) -> None:
    """Replace the active factory (used in tests)."""
    global _factory, _platform
    _factory = factory
    _platform = None


def reset_host_platform() -> None:
    """Clear cached factory and platform instances."""
    set_host_platform_factory(None)


def get_host_platform() -> HostPlatform:
    global _platform
    if _platform is None:
        _platform = get_host_platform_factory().create_platform()
    return _platform


def configure_stdio() -> None:
    get_host_platform().configure_stdio()


def host_os() -> str:
    return get_host_platform().name


def is_windows() -> bool:
    return host_os() == "windows"


def contributor_script(name: str) -> str:
    return get_host_platform().contributor_script(name)


def create_console(**kwargs: Any) -> Console:
    return get_host_platform().create_console(**kwargs)
