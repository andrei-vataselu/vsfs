from __future__ import annotations

from pathlib import Path

from vsfs.configuration.reader import load_config, resolve_config_path
from vsfs.configuration.schema import VsfsConfig
from vsfs.configuration.writer import write_config


class ConfigReaderGateway:
    """Adapter for tenant configuration reads (dependency inversion)."""

    def resolve(self, explicit: Path | None = None) -> Path:
        return resolve_config_path(explicit)

    def load(self, path: Path | str | None = None) -> VsfsConfig:
        return load_config(path)


class ConfigWriterGateway:
    """Adapter for tenant configuration writes."""

    def write(self, cfg: VsfsConfig, path: Path) -> None:
        write_config(cfg, path)
