#!/usr/bin/env python3
"""Hot-reload dev loop: re-run checks when project files are saved."""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import REPO_ROOT  # noqa: E402

DEFAULT_PATHS = (
    REPO_ROOT / "src" / "vsfs",
    REPO_ROOT / "tests",
    REPO_ROOT / "src" / "scripts" / "generate-docs.py",
    REPO_ROOT / "src" / "vsfs" / "data" / "command-registry.yaml",
)


def _run_command(command: list[str], cwd: Path) -> int:
    label = " ".join(shlex.quote(part) for part in command)
    print(f"\n[vsfs-watch] running: {label}", flush=True)
    started = time.perf_counter()
    completed = subprocess.run(command, cwd=cwd, check=False)
    elapsed = time.perf_counter() - started
    status = "OK" if completed.returncode == 0 else f"exit {completed.returncode}"
    print(f"[vsfs-watch] finished in {elapsed:.1f}s ({status})\n", flush=True)
    return completed.returncode


def _watch_loop(paths: tuple[Path, ...], command: list[str], debounce_ms: int) -> int:
    try:
        from watchfiles import watch
    except ImportError:
        print(
            "watchfiles is required for hot reload. Install dev deps:\n"
            '  py -m pip install -e ".[dev]"',
            file=sys.stderr,
        )
        return 1

    existing = [path for path in paths if path.exists()]
    if not existing:
        print("[vsfs-watch] no watch paths exist", file=sys.stderr)
        return 1

    print("[vsfs-watch] hot reload enabled — save a file to re-run checks")
    print("[vsfs-watch] watching:")
    for path in existing:
        print(f"  - {path.relative_to(REPO_ROOT)}")
    print("[vsfs-watch] press Ctrl+C to stop\n", flush=True)

    last_code = _run_command(command, REPO_ROOT)
    for changes in watch(
        *existing,
        debounce=debounce_ms,
        step=50,
        rust_timeout=5000,
        yield_on_timeout=True,
    ):
        if not changes:
            continue
        changed = sorted({path for _change, path in changes})
        preview = ", ".join(Path(path).name for path in changed[:4])
        if len(changed) > 4:
            preview += f", +{len(changed) - 4} more"
        kinds = {_change.name for _change, _path in changes}
        print(f"[vsfs-watch] detected {','.join(sorted(kinds))}: {preview}", flush=True)
        last_code = _run_command(command, REPO_ROOT)

    return last_code


def _parse_command(cmd: str) -> list[str]:
    return shlex.split(cmd, posix=sys.platform != "win32")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cmd",
        default="pytest -q",
        help='Shell command to run on each save (default: "pytest -q")',
    )
    parser.add_argument(
        "--debounce",
        type=int,
        default=400,
        metavar="MS",
        help="Debounce window in milliseconds (default: 400)",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run the command once and exit (no file watching)",
    )
    args = parser.parse_args(argv)
    command = _parse_command(args.cmd)

    if args.once:
        return _run_command(command, REPO_ROOT)

    return _watch_loop(DEFAULT_PATHS, command, args.debounce)


if __name__ == "__main__":
    raise SystemExit(main())
