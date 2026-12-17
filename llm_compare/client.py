"""HTTP client for OpenAI-compatible chat/completions endpoints."""

from __future__ import annotations

import json
import urllib.error
import urllib.request


class LLMCompareError(Exception):
    """Raised when an LLM endpoint cannot be reached or returns bad data."""


class OpenAICompatibleClient:
    """Thin client over an OpenAI-compatible /chat/completions endpoint."""

    def __init__(self, base_url: str, model: str, timeout: float = 120.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, prompt: str) -> str:
        """Send a prompt and return the assistant's message content."""
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            try:
                detail = exc.read().decode("utf-8", "replace")
            except Exception:
                detail = ""
            raise LLMCompareError(
                f"endpoint {self.base_url} returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise LLMCompareError(
                f"could not reach endpoint {self.base_url}: {exc}"
            ) from exc
        except OSError as exc:
            raise LLMCompareError(
                f"request to {self.base_url} failed: {exc}"
            ) from exc
        try:
            parsed = json.loads(body.decode("utf-8", "replace"))
        except json.JSONDecodeError as exc:
            raise LLMCompareError(
                f"invalid JSON from {self.base_url}: {exc}"
            ) from exc
        try:
            content = parsed["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMCompareError(
                f"unexpected response shape from {self.base_url}"
            ) from exc
        if not isinstance(content, str):
            raise LLMCompareError(
                f"unexpected response shape from {self.base_url}"
            )
        return content
