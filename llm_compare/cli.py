"""Command line interface for the LLM chat comparer."""

from __future__ import annotations

import argparse
import sys

from .client import LLMCompareError, OpenAICompatibleClient
from .display import render_side_by_side
from .session import SessionStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-compare",
        description=(
            "Compare responses from two OpenAI-compatible LLM endpoints side by "
            "side (defaults to Ollama) and save the session locally."
        ),
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="Prompt to send to both endpoints (read from stdin if omitted).",
    )
    parser.add_argument(
        "--url-a",
        default="http://localhost:11434/v1",
        help="Endpoint A base URL (default: http://localhost:11434/v1, Ollama).",
    )
    parser.add_argument(
        "--url-b",
        default="http://localhost:11434/v1",
        help="Endpoint B base URL (default: http://localhost:11434/v1, Ollama).",
    )
    parser.add_argument(
        "--model-a",
        default="llama3.2",
        help="Model used on endpoint A (default: llama3.2).",
    )
    parser.add_argument(
        "--model-b",
        default="llama3.2",
        help="Model used on endpoint B (default: llama3.2).",
    )
    parser.add_argument(
        "--sessions-dir",
        default="sessions",
        help="Directory where sessions are saved (default: ./sessions).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=120.0,
        help="HTTP request timeout in seconds (default: 120).",
    )
    return parser


def _stdin_is_tty() -> bool:
    stdin = sys.stdin
    return hasattr(stdin, "isatty") and stdin.isatty()


def _read_prompt(prompt: str | None) -> str:
    if prompt:
        return prompt
    if _stdin_is_tty():
        return ""
    return sys.stdin.read()


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    prompt = _read_prompt(args.prompt).strip()
    if not prompt:
        parser.error(
            "a prompt is required: pass it as an argument or pipe it to stdin"
        )

    client_a = OpenAICompatibleClient(args.url_a, args.model_a, timeout=args.timeout)
    client_b = OpenAICompatibleClient(args.url_b, args.model_b, timeout=args.timeout)

    response_a = error_a = None
    response_b = error_b = None
    try:
        response_a = client_a.chat(prompt)
    except LLMCompareError as exc:
        response_a, error_a = "", str(exc)
    try:
        response_b = client_b.chat(prompt)
    except LLMCompareError as exc:
        response_b, error_b = "", str(exc)

    label_a = f"{args.url_a} / {args.model_a}"
    label_b = f"{args.url_b} / {args.model_b}"
    render_side_by_side(response_a or "", response_b or "", label_a=label_a, label_b=label_b)
    if error_a:
        print(f"\n[endpoint A error] {error_a}")
    if error_b:
        print(f"\n[endpoint B error] {error_b}")

    store = SessionStore(args.sessions_dir)
    path = store.save(
        prompt=prompt,
        endpoint_a=args.url_a,
        model_a=args.model_a,
        response_a=response_a or "",
        error_a=error_a,
        endpoint_b=args.url_b,
        model_b=args.model_b,
        response_b=response_b or "",
        error_b=error_b,
    )
    print(f"\nSession saved: {path}")
    return 0


def main() -> int:
    return run()


if __name__ == "__main__":
    sys.exit(main())
