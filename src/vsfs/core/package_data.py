from __future__ import annotations

from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml


class PackageDataLoader:
    """Load YAML assets from the vsfs.data package or source tree."""

    def __init__(
        self,
        package: str = "vsfs.data",
        fallback_root: Path | None = None,
        *,
        local_only: bool = False,
    ) -> None:
        self._package = package
        self._fallback_root = fallback_root or Path(__file__).resolve().parent.parent / "data"
        self._local_only = local_only

    def read_text(self, relative_path: str) -> str:
        normalized = relative_path.replace("\\", "/").lstrip("/")
        if not self._local_only:
            try:
                return files(self._package).joinpath(normalized).read_text(encoding="utf-8-sig")
            except (FileNotFoundError, ModuleNotFoundError, TypeError, OSError):
                pass
        path = self._fallback_root / normalized
        return path.read_text(encoding="utf-8-sig")

    def resolve_path(self, relative_path: str) -> Path:
        normalized = relative_path.replace("\\", "/").lstrip("/")
        candidate = self._fallback_root / normalized
        return candidate

    def load_yaml(self, relative_path: str) -> dict[str, Any]:
        data = yaml.safe_load(self.read_text(relative_path))
        if not isinstance(data, dict):
            msg = f"{relative_path} root must be a mapping"
            raise ValueError(msg)
        return data
