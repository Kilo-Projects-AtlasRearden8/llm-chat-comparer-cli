"""Tests for the command line interface."""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from llm_compare.cli import run
from llm_compare.client import LLMCompareError


def _fake_client_instance(response: str):
    instance = MagicMock()
    instance.chat.return_value = response
    return instance


class CLITest(unittest.TestCase):
    def test_positional_prompt_runs_and_saves_session(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sessions_dir = os.path.join(tmpdir, "sessions")
            fake_a = _fake_client_instance("answer from A")
            fake_b = _fake_client_instance("answer from B")
            with patch(
                "llm_compare.cli.OpenAICompatibleClient",
                side_effect=[fake_a, fake_b],
            ):
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    exit_code = run(["compare something", "--sessions-dir", sessions_dir])
            self.assertEqual(exit_code, 0)
            output = buffer.getvalue()
            self.assertIn("answer from A", output)
            self.assertIn("answer from B", output)
            self.assertIn("Session saved:", output)
            files = [f for f in os.listdir(sessions_dir) if f.endswith(".json")]
            self.assertEqual(len(files), 1)
            with open(os.path.join(sessions_dir, files[0]), "r", encoding="utf-8") as handle:
                data = json.load(handle)
            self.assertEqual(data["prompt"], "compare something")
            self.assertEqual(data["model_a"], "llama3.2")
            self.assertEqual(data["model_b"], "llama3.2")

    def test_piped_stdin_prompt(self):
        fake = _fake_client_instance("stdin answer")
        with patch("llm_compare.cli.OpenAICompatibleClient", return_value=fake):
            with tempfile.TemporaryDirectory() as tmpdir:
                sessions_dir = os.path.join(tmpdir, "sessions")
                old_stdin = sys.stdin
                try:
                    sys.stdin = io.StringIO("piped prompt\n")
                    buffer = io.StringIO()
                    with contextlib.redirect_stdout(buffer):
                        exit_code = run(["--sessions-dir", sessions_dir])
                finally:
                    sys.stdin = old_stdin
                self.assertEqual(exit_code, 0)
                self.assertIn("stdin answer", buffer.getvalue())
                files = [f for f in os.listdir(sessions_dir) if f.endswith(".json")]
                self.assertEqual(len(files), 1)
                with open(os.path.join(sessions_dir, files[0]), "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                self.assertEqual(data["prompt"], "piped prompt")

    def test_no_prompt_and_empty_stdin_errors(self):
        old_stdin = sys.stdin
        try:
            sys.stdin = io.StringIO("")
            with self.assertRaises(SystemExit):
                run([])
        finally:
            sys.stdin = old_stdin

    def test_endpoint_error_is_reported_and_session_still_saved(self):
        fake_a = _fake_client_instance("ok")
        fake_b = MagicMock()
        fake_b.chat.side_effect = LLMCompareError("connection failed")
        with tempfile.TemporaryDirectory() as tmpdir:
            sessions_dir = os.path.join(tmpdir, "sessions")
            with patch(
                "llm_compare.cli.OpenAICompatibleClient",
                side_effect=[fake_a, fake_b],
            ):
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    exit_code = run(["prompt", "--sessions-dir", sessions_dir])
            self.assertEqual(exit_code, 0)
            self.assertIn("connection failed", buffer.getvalue())
            files = [f for f in os.listdir(sessions_dir) if f.endswith(".json")]
            self.assertEqual(len(files), 1)


if __name__ == "__main__":
    unittest.main()
