"""Local-first session storage for comparison runs."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone


class SessionStore:
    """Saves comparison results as timestamped JSON files in a directory."""

    def __init__(self, directory: str = "sessions") -> None:
        self.directory = directory
        os.makedirs(self.directory, exist_ok=True)

    def save(
        self,
        prompt: str,
        endpoint_a: str,
        model_a: str,
        response_a: str,
        error_a: str | None,
        endpoint_b: str,
        model_b: str,
        response_b: str,
        error_b: str | None,
    ) -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = os.path.join(self.directory, f"{stamp}.json")
        counter = 1
        while os.path.exists(path):
            path = os.path.join(self.directory, f"{stamp}-{counter}.json")
            counter += 1
        data = {
            "created_at": stamp,
            "prompt": prompt,
            "endpoint_a": endpoint_a,
            "model_a": model_a,
            "response_a": response_a,
            "error_a": error_a,
            "endpoint_b": endpoint_b,
            "model_b": model_b,
            "response_b": response_b,
            "error_b": error_b,
        }
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
        return path

    def list_sessions(self) -> list[str]:
        if not os.path.isdir(self.directory):
            return []
        return sorted(
            name for name in os.listdir(self.directory) if name.endswith(".json")
        )

    def load(self, name: str) -> dict:
        path = os.path.join(self.directory, name)
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
