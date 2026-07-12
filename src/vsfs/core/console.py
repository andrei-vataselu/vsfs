from __future__ import annotations

from typing import Any

from rich.console import Console

from vsfs.core.platform import create_console as _create_console


def cli_console(**kwargs: Any) -> Console:
    """Rich console tuned for the current host platform."""
    return _create_console(**kwargs)
