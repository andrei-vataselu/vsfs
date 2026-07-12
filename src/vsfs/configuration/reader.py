from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import ValidationError

from vsfs.configuration.schema import VsfsConfig

DEFAULT_CONFIG_NAMES = ("vsfs.yaml", "vsfs.yml")


def resolve_config_path(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()

    env_path = os.environ.get("VSFS_CONFIG")
    if env_path:
        return Path(env_path).expanduser().resolve()

    cwd = Path.cwd()
    for name in DEFAULT_CONFIG_NAMES:
        candidate = cwd / name
        if candidate.is_file():
            return candidate.resolve()

    return (cwd / DEFAULT_CONFIG_NAMES[0]).resolve()


def load_config(path: Path | str | None = None) -> VsfsConfig:
    config_path = resolve_config_path(Path(path) if path else None)
    if not config_path.is_file():
        raise FileNotFoundError(f"VSFS config not found: {config_path}")

    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError(f"Config root must be a mapping: {config_path}")

    try:
        return VsfsConfig.model_validate(raw)
    except ValidationError as exc:
        raise ValueError(f"Invalid VSFS config at {config_path}: {exc}") from exc
