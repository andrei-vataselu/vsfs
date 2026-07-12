from __future__ import annotations

from vsfs.core.platform.base import HostPlatform


class WindowsHostPlatform(HostPlatform):
    @property
    def name(self) -> str:
        return "windows"

    def legacy_windows_console(self) -> bool:
        return True
