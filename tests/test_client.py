"""Tests for the OpenAI-compatible HTTP client."""

from __future__ import annotations

import json
import unittest
from unittest.mock import MagicMock, patch

from llm_compare.client import LLMCompareError, OpenAICompatibleClient

ENDPOINT = "http://localhost:11434/v1"
BODY = json.dumps(
    {"choices": [{"message": {"content": "Paris is the capital of France."}}]}
).encode("utf-8")


def _fake_urlopen(response_bytes: bytes):
    response = MagicMock()
    response.status = 200
    response.read.return_value = response_bytes
    response.__enter__.return_value = response
    response.__exit__.return_value = False
    return response


class OpenAICompatibleClientTest(unittest.TestCase):
    def test_chat_sends_correct_payload_and_returns_content(self):
        with patch(
            "llm_compare.client.urllib.request.urlopen",
            return_value=_fake_urlopen(BODY),
        ) as mock_urlopen:
            client = OpenAICompatibleClient(ENDPOINT, "llama3.2")
            content = client.chat("What is the capital of France?")

        self.assertEqual(content, "Paris is the capital of France.")
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(
            request.full_url, f"{ENDPOINT}/chat/completions"
        )
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(payload["model"], "llama3.2")
        self.assertEqual(payload["stream"], False)
        self.assertEqual(payload["messages"][0]["role"], "user")
        self.assertEqual(payload["messages"][0]["content"], "What is the capital of France?")
        headers = {k.lower(): v for k, v in request.header_items()}
        self.assertEqual(headers.get("content-type"), "application/json")
        self.assertEqual(headers.get("accept"), "application/json")

    def test_http_error_raises_llm_compare_error(self):
        import urllib.error

        error = urllib.error.HTTPError(f"{ENDPOINT}/chat/completions", 500, "boom", {}, None)
        with patch(
            "llm_compare.client.urllib.request.urlopen",
            side_effect=error,
        ):
            client = OpenAICompatibleClient(ENDPOINT, "llama3.2")
            with self.assertRaises(LLMCompareError) as ctx:
                client.chat("prompt")
        self.assertIn("500", str(ctx.exception))
        self.assertIn(ENDPOINT, str(ctx.exception))

    def test_connection_error_raises_llm_compare_error(self):
        import urllib.error

        error = urllib.error.URLError("connection refused")
        with patch(
            "llm_compare.client.urllib.request.urlopen",
            side_effect=error,
        ):
            client = OpenAICompatibleClient(ENDPOINT, "llama3.2")
            with self.assertRaises(LLMCompareError):
                client.chat("prompt")

    def test_invalid_json_raises_llm_compare_error(self):
        with patch(
            "llm_compare.client.urllib.request.urlopen",
            return_value=_fake_urlopen(b"{not json"),
        ):
            client = OpenAICompatibleClient(ENDPOINT, "llama3.2")
            with self.assertRaises(LLMCompareError):
                client.chat("prompt")

    def test_unexpected_shape_raises_llm_compare_error(self):
        with patch(
            "llm_compare.client.urllib.request.urlopen",
            return_value=_fake_urlopen(json.dumps({}).encode("utf-8")),
        ):
            client = OpenAICompatibleClient(ENDPOINT, "llama3.2")
            with self.assertRaises(LLMCompareError):
                client.chat("prompt")


if __name__ == "__main__":
    unittest.main()
