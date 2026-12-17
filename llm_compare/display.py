"""Side-by-side terminal rendering of two responses."""

from __future__ import annotations

import shutil
import textwrap
from itertools import zip_longest


def _fit(text: str, width: int) -> str:
    if len(text) <= width:
        return text.ljust(width)
    return text[: width - 1] + "\u2026"


def _wrap_lines(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        wrapped = textwrap.wrap(paragraph, width=width) or [""]
        lines.extend(wrapped)
    return lines


def render_side_by_side(
    left: str,
    right: str,
    label_a: str = "A",
    label_b: str = "B",
    width: int | None = None,
) -> None:
    """Print two responses in adjacent terminal columns."""
    total = width or shutil.get_terminal_size((80, 20)).columns
    gap = 3
    col = max(20, (total - gap) // 2)

    left_lines = _wrap_lines(left, col) or [""]
    right_lines = _wrap_lines(right, col) or [""]

    print(_fit(label_a, col) + " | " + _fit(label_b, col))
    print("-" * col + "-+-" + "-" * col)
    for left_line, right_line in zip_longest(left_lines, right_lines, fillvalue=""):
        print(left_line.ljust(col) + " | " + right_line)
