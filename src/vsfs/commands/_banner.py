from __future__ import annotations

from rich.align import Align
from rich.panel import Panel
from rich.text import Text

def turtle_banner(title: str = "VSFS") -> Panel:
    left = [
        "  _____     ____",
        " /      \\  |  o |",
        "|        |/ ___\\|",
        "|_________/",
        "|_|_| |_|_|",
    ]
    right = [
        "CLI for schema and API impact intelligence",
        "",
        "Author: Vataselu Andrei",
        "",
        "Built openly. Shared freely.",
    ]

    right_width = max(len(line) for line in right)
    divider = "─" * right_width
    right[1] = divider
    right[3] = divider

    left_width = max(len(line) for line in left)
    content = Text()
    for idx, left_line in enumerate(left):
        content.append(left_line.ljust(left_width), style="green")
        content.append("  ")
        content.append("|", style="green")
        content.append("  ")
        if right[idx]:
            style = "green" if right[idx] == divider else "white"
            content.append(right[idx], style=style)
        if idx < len(left) - 1:
            content.append("\n")

    return Align.center(Panel.fit(content, title=title, border_style="green"))
