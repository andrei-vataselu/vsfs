#!/usr/bin/env python3
"""Fail CI when commits contain unwanted co-author trailers."""

from __future__ import annotations

import re
import subprocess
import sys

BLOCKED = (
    re.compile(r"^co-authored-by:\s*cursor\b", re.IGNORECASE),
    re.compile(r"cursoragent@cursor\.com", re.IGNORECASE),
)


def _commit_messages() -> list[str]:
    completed = subprocess.run(
        ["git", "log", "--format=%B%x00", "-n", "50"],
        check=True,
        capture_output=True,
        text=True,
    )
    return [chunk for chunk in completed.stdout.split("\0") if chunk.strip()]


def main() -> int:
    offenders: list[str] = []
    for index, message in enumerate(_commit_messages(), start=1):
        for line in message.splitlines():
            for pattern in BLOCKED:
                if pattern.search(line):
                    offenders.append(f"commit~{index - 1}: {line.strip()}")
                    break
    if offenders:
        print("Blocked contributor attribution found in recent commits:", file=sys.stderr)
        for item in offenders:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print("No blocked co-author trailers in recent commits.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
