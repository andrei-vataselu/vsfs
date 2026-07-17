from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "vsfs"


def _python_files(package: str) -> list[Path]:
    base = SRC / package
    return sorted(path for path in base.rglob("*.py") if path.is_file())


def _vsfs_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("vsfs."):
                    imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith("vsfs."):
                imports.add(node.module)
    return imports


def test_core_does_not_depend_on_commands() -> None:
    violations: list[str] = []
    for file in _python_files("core"):
        for module in _vsfs_imports(file):
            if module.startswith("vsfs.commands"):
                violations.append(f"{file.relative_to(ROOT)} imports {module}")
    assert not violations, "\n".join(violations)


def test_core_infrastructure_dependencies_limited_to_context() -> None:
    allowed = {Path("src/vsfs/core/context.py")}
    violations: list[str] = []
    for file in _python_files("core"):
        for module in _vsfs_imports(file):
            if module.startswith("vsfs.infrastructure") and file.relative_to(ROOT) not in allowed:
                violations.append(f"{file.relative_to(ROOT)} imports {module}")
    assert not violations, "\n".join(violations)


def test_configuration_does_not_depend_on_commands_or_infrastructure() -> None:
    violations: list[str] = []
    for file in _python_files("configuration"):
        for module in _vsfs_imports(file):
            if module.startswith("vsfs.commands") or module.startswith("vsfs.infrastructure"):
                violations.append(f"{file.relative_to(ROOT)} imports {module}")
    assert not violations, "\n".join(violations)


def test_infrastructure_does_not_depend_on_commands() -> None:
    violations: list[str] = []
    for file in _python_files("infrastructure"):
        for module in _vsfs_imports(file):
            if module.startswith("vsfs.commands"):
                violations.append(f"{file.relative_to(ROOT)} imports {module}")
    assert not violations, "\n".join(violations)
