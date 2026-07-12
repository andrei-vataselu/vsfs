from __future__ import annotations

from vsfs.core.platform.base import HostPlatform


class UnixHostPlatform(HostPlatform):
    """Linux and macOS hosts share POSIX shell scripts and terminal behavior."""

    def __init__(self, os_name: str) -> None:
        self._name = os_name

    @property
    def name(self) -> str:
        return self._name

    def legacy_windows_console(self) -> bool:
        return False
