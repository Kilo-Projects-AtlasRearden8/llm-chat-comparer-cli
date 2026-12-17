"""Tests for local session storage."""

from __future__ import annotations

import json
import os
import tempfile
import unittest

from llm_compare.session import SessionStore


class SessionStoreTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.store = SessionStore(self.tmpdir)

    def test_save_creates_json_file_with_all_fields(self):
        path = self.store.save(
            prompt="hello",
            endpoint_a="http://a/v1",
            model_a="model-a",
            response_a="answer a",
            error_a=None,
            endpoint_b="http://b/v1",
            model_b="model-b",
            response_b="answer b",
            error_b=None,
        )
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(data["prompt"], "hello")
        self.assertEqual(data["model_a"], "model-a")
        self.assertEqual(data["model_b"], "model-b")
        self.assertEqual(data["response_a"], "answer a")
        self.assertEqual(data["response_b"], "answer b")
        self.assertIsNone(data["error_a"])
        self.assertIsNone(data["error_b"])
        self.assertTrue(data["created_at"].endswith("Z"))

    def test_save_records_errors(self):
        self.store.save(
            prompt="p",
            endpoint_a="http://a/v1",
            model_a="m",
            response_a="",
            error_a="connection failed",
            endpoint_b="http://b/v1",
            model_b="m",
            response_b="ok",
            error_b=None,
        )
        name = self.store.list_sessions()[0]
        data = self.store.load(name)
        self.assertEqual(data["error_a"], "connection failed")

    def test_list_sessions_returns_sorted_json_files(self):
        with open(os.path.join(self.tmpdir, "b.json"), "w") as handle:
            handle.write("{}")
        with open(os.path.join(self.tmpdir, "a.json"), "w") as handle:
            handle.write("{}")
        with open(os.path.join(self.tmpdir, "notes.txt"), "w") as handle:
            handle.write("ignore me")
        self.assertEqual(self.store.list_sessions(), ["a.json", "b.json"])

    def test_list_sessions_empty_when_missing_directory(self):
        empty = SessionStore(os.path.join(self.tmpdir, "does-not-exist"))
        self.assertEqual(empty.list_sessions(), [])

    def test_save_avoids_overwriting_same_second(self):
        first = self.store.save(
            prompt="one",
            endpoint_a="http://a/v1",
            model_a="m",
            response_a="a",
            error_a=None,
            endpoint_b="http://b/v1",
            model_b="m",
            response_b="b",
            error_b=None,
        )
        second = self.store.save(
            prompt="two",
            endpoint_a="http://a/v1",
            model_a="m",
            response_a="c",
            error_a=None,
            endpoint_b="http://b/v1",
            model_b="m",
            response_b="d",
            error_b=None,
        )
        self.assertNotEqual(first, second)
        self.assertTrue(os.path.exists(first))
        self.assertTrue(os.path.exists(second))

    def test_save_creates_directory_when_missing(self):
        nested = os.path.join(self.tmpdir, "brand-new", "sessions")
        store = SessionStore(nested)
        path = store.save(
            prompt="p",
            endpoint_a="http://a/v1",
            model_a="m",
            response_a="a",
            error_a=None,
            endpoint_b="http://b/v1",
            model_b="m",
            response_b="b",
            error_b=None,
        )
        self.assertTrue(os.path.isdir(nested))
        self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
