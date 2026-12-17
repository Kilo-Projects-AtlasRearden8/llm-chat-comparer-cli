"""Tests for side-by-side terminal rendering."""

from __future__ import annotations

import contextlib
import io
import os
import unittest
from unittest.mock import patch

from llm_compare.display import render_side_by_side


class RenderSideBySideTest(unittest.TestCase):
    def test_renders_both_labels_and_content(self):
        buffer = io.StringIO()
        with patch(
            "llm_compare.display.shutil.get_terminal_size",
            return_value=os.terminal_size((80, 20)),
        ), contextlib.redirect_stdout(buffer):
            render_side_by_side(
                "left answer", "right answer", label_a="endpoint A", label_b="endpoint B"
            )
        output = buffer.getvalue()
        self.assertIn("endpoint A", output)
        self.assertIn("endpoint B", output)
        self.assertIn("left answer", output)
        self.assertIn("right answer", output)

    def test_column_width_stays_within_terminal(self):
        buffer = io.StringIO()
        with patch(
            "llm_compare.display.shutil.get_terminal_size",
            return_value=os.terminal_size((80, 20)),
        ), contextlib.redirect_stdout(buffer):
            render_side_by_side("x" * 200, "y" * 200, label_a="A", label_b="B")
        for line in buffer.getvalue().splitlines():
            if "|" in line:
                parts = line.split("|")
                self.assertLessEqual(len(parts[0]), 39)
                self.assertLessEqual(len(parts[1]), 39)

    def test_handles_empty_responses(self):
        buffer = io.StringIO()
        with patch(
            "llm_compare.display.shutil.get_terminal_size",
            return_value=os.terminal_size((80, 20)),
        ), contextlib.redirect_stdout(buffer):
            render_side_by_side("", "", label_a="A", label_b="B")
        output = buffer.getvalue()
        self.assertIn("A", output)
        self.assertIn("B", output)


if __name__ == "__main__":
    unittest.main()
