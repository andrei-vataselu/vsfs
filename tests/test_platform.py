from __future__ import annotations

import sys

from vsfs.core.platform import (
    configure_stdio,
    get_host_platform,
    host_os,
    is_windows,
    reset_host_platform,
)
from vsfs.core.platform.generic import GenericHostPlatform
from vsfs.core.platform.unix import UnixHostPlatform
from vsfs.core.platform.windows import WindowsHostPlatform


def test_configure_stdio_does_not_raise() -> None:
    configure_stdio()


def test_host_os_matches_platform() -> None:
    reset_host_platform()
    if sys.platform == "win32":
        assert host_os() == "windows"
    elif sys.platform == "darwin":
        assert host_os() == "darwin"
    elif sys.platform.startswith("linux"):
        assert host_os() == "linux"
    else:
        assert host_os() == "other"


def test_windows_platform_adapter() -> None:
    platform = WindowsHostPlatform()
    assert platform.name == "windows"
    assert platform.contributor_script("up") == "src/scripts/dev_up.py"
    assert platform.legacy_windows_console() is True


def test_unix_platform_adapter() -> None:
    unix = UnixHostPlatform("linux")
    assert unix.contributor_script("watch") == "src/scripts/dev_watch.py"
    assert unix.legacy_windows_console() is False

    generic = GenericHostPlatform()
    assert generic.name == "other"
    assert generic.contributor_script("up") == "src/scripts/dev_up.py"


def test_get_host_platform_caches_instance() -> None:
    reset_host_platform()
    first = get_host_platform()
    second = get_host_platform()
    assert first is second


def test_is_windows() -> None:
    reset_host_platform()
    assert is_windows() == (sys.platform == "win32")
