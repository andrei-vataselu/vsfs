from __future__ import annotations

from pathlib import Path
from typing import Protocol

from vsfs.configuration.schema import VsfsConfig


class PackageDataSource(Protocol):
    """Reads packaged YAML/JSON assets shipped with VSFS."""

    def read_text(self, relative_path: str) -> str: ...

    def resolve_path(self, relative_path: str) -> Path: ...

    def load_yaml(self, relative_path: str) -> dict: ...

    def load_yaml_with_list_sources(self, relative_path: str, list_key: str) -> dict: ...


class ConfigReaderPort(Protocol):
    def resolve(self, explicit: Path | None = None) -> Path: ...

    def load(self, path: Path | str | None = None) -> VsfsConfig: ...


class ConfigWriterPort(Protocol):
    def write(self, cfg: VsfsConfig, path: Path) -> None: ...
