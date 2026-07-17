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

    def load_yaml_with_list_sources(self, relative_path: str, list_key: str) -> dict[str, Any]:
        return self._load_yaml_with_list_sources(relative_path, list_key, seen=set())

    def _load_yaml_with_list_sources(
        self,
        relative_path: str,
        list_key: str,
        *,
        seen: set[str],
    ) -> dict[str, Any]:
        normalized_relative_path = self._normalize_path(relative_path)
        if normalized_relative_path in seen:
            raise ValueError(f"source cycle detected while loading {normalized_relative_path}")

        merged = self.load_yaml(normalized_relative_path)
        base_items = merged.get(list_key, [])
        if not isinstance(base_items, list):
            raise ValueError(f"{normalized_relative_path} key {list_key!r} must be a list")

        items = list(base_items)

        sources = merged.get("sources", [])
        if sources not in (None, "") and not isinstance(sources, list):
            raise ValueError(f"{normalized_relative_path} key 'sources' must be a list")

        for source in sources or []:
            if not isinstance(source, str):
                raise ValueError(f"{normalized_relative_path} contains non-string source entry")
            source_path = self._resolve_relative_to_file(normalized_relative_path, source)
            source_data = self._load_yaml_with_list_sources(
                source_path,
                list_key,
                seen={*seen, normalized_relative_path},
            )
            source_items = source_data.get(list_key, [])
            if not isinstance(source_items, list):
                raise ValueError(f"{source_path} key {list_key!r} must be a list")
            items.extend(source_items)

        merged[list_key] = items
        return merged

    def _resolve_relative_to_file(self, base_file: str, child: str) -> str:
        base = Path(self._normalize_path(base_file))
        child_path = Path(self._normalize_path(child))
        return (base.parent / child_path).as_posix()

    def _normalize_path(self, relative_path: str) -> str:
        return relative_path.replace("\\", "/").lstrip("/")
