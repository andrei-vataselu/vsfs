from __future__ import annotations

import sys

from vsfs.core.platform.base import HostPlatform, HostPlatformFactory
from vsfs.core.platform.generic import GenericHostPlatform
from vsfs.core.platform.unix import UnixHostPlatform
from vsfs.core.platform.windows import WindowsHostPlatform


class SystemHostPlatformFactory(HostPlatformFactory):
    """Selects a concrete host platform from ``sys.platform``."""

    def create_platform(self) -> HostPlatform:
        if sys.platform == "win32":
            return WindowsHostPlatform()
        if sys.platform == "darwin":
            return UnixHostPlatform("darwin")
        if sys.platform.startswith("linux"):
            return UnixHostPlatform("linux")
        return GenericHostPlatform()
