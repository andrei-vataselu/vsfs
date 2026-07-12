from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from typing import Any

from rich.console import Console

from vsfs.core.paths import contributor_tool_script


class HostPlatform(ABC):
    """OS-specific host behavior (stdio, console, contributor tools)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Host OS family: windows, darwin, linux, or other."""

    @abstractmethod
    def legacy_windows_console(self) -> bool:
        """Whether Rich should use legacy Windows rendering."""

    def configure_stdio(self) -> None:
        """Prefer UTF-8 stdio when the runtime supports reconfiguration."""
        for stream in (sys.stdout, sys.stderr):
            reconfigure = getattr(stream, "reconfigure", None)
            if reconfigure is None:
                continue
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass

    def contributor_script(self, name: str) -> str:
        """Repo-relative path to a cross-platform contributor Python tool."""
        return contributor_tool_script(name)

    def create_console(self, **kwargs: Any) -> Console:
        if "legacy_windows" not in kwargs:
            kwargs["legacy_windows"] = self.legacy_windows_console()
        return Console(**kwargs)


class HostPlatformFactory(ABC):
    """Abstract factory for host platform implementations."""

    @abstractmethod
    def create_platform(self) -> HostPlatform:
        """Build the platform adapter for the current runtime."""
