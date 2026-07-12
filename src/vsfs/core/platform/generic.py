from __future__ import annotations

from vsfs.core.platform.base import HostPlatform


class GenericHostPlatform(HostPlatform):
    """Fallback for unknown OS families; behaves like Unix."""

    @property
    def name(self) -> str:
        return "other"

    def legacy_windows_console(self) -> bool:
        return False
