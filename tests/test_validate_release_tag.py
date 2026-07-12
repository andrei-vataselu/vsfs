from __future__ import annotations

import importlib.util
from pathlib import Path


def _load_validate_module():
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "validate_release_tag",
        root / "src" / "scripts" / "validate-release-tag.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tag_from_release_branch_script() -> None:
    mod = _load_validate_module()
    assert mod.tag_from_release_branch("release/v0.0.1") == "v0.0.1"
    assert mod.tag_from_release_branch("origin/release/v1.2.3") == "v1.2.3"


def test_validate_release_tag_rejects_downgrade() -> None:
    mod = _load_validate_module()
    assert mod.is_valid_next_version((0, 1, 0), (0, 0, 9)) is False


def test_validate_release_tag_allows_forward_minor() -> None:
    mod = _load_validate_module()
    assert mod.is_valid_next_version((0, 0, 1), (0, 1, 2)) is True


def test_validate_release_tag_allows_patch_bump() -> None:
    mod = _load_validate_module()
    assert mod.is_valid_next_version((0, 1, 0), (0, 1, 1)) is True
