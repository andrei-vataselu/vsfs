#!/usr/bin/env python3
"""Start local Neo4j for VSFS development via Docker Compose."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import DEV_DIR  # noqa: E402


def _load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ[key] = value


def main() -> int:
    _load_env_file(DEV_DIR / ".env")
    try:
        subprocess.run(["docker", "compose", "up", "-d"], cwd=DEV_DIR, check=True)
    except FileNotFoundError:
        print("docker not found — install Docker Desktop or Docker Engine", file=sys.stderr)
        return 1
    print("Neo4j: http://localhost:7474 (bolt://localhost:7687)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
