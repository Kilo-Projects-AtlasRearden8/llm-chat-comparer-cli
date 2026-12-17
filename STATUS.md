# STATUS

## What was built

`llm-compare` — a local-first Python CLI (package `llm-chat-comparer`) that
sends the same prompt to two OpenAI-compatible LLM endpoints side by side and
saves each comparison as a timestamped JSON session file. Default endpoints
point at Ollama (`http://localhost:11434/v1`), so no API keys or cloud
accounts are required. Built for the readers of *The Massive AI Manual* and
Asdale Dynamics, LLC's beginner-friendly AI audience.

Files:
- `llm_compare/client.py` — `OpenAICompatibleClient`: POSTs
  `{model, messages, stream: false}` to `<base-url>/chat/completions` via
  stdlib `urllib`, returns the assistant message content, and raises
  `LLMCompareError` on HTTP/connection/JSON/shape failures.
- `llm_compare/display.py` — `render_side_by_side`: prints both responses in
  adjacent terminal columns, wrapping long lines to fit the terminal width.
- `llm_compare/session.py` — `SessionStore`: saves/loads/list timestamped
  JSON sessions under `./sessions` (configurable with `--sessions-dir`).
  Same-second saves get a `-1`, `-2`, … suffix so nothing is overwritten.
- `llm_compare/cli.py` — `llm-compare` CLI: prompt as argument or piped to
  stdin, `--url-a/--url-b`, `--model-a/--model-b`, `--sessions-dir`,
  `--timeout`; errors on one endpoint are reported without failing the run;
  every run saves a session and prints its path.
- `tests/` — 18 unittest tests with mocked endpoints (no keys, no network):
  `test_client.py`, `test_display.py`, `test_session.py`, `test_cli.py`.
- `pyproject.toml` — setuptools project with `llm-compare` console script.
- `README.md` — plain-English, step-by-step usage with copy-paste commands,
  troubleshooting, test command, credits Asdale Dynamics, LLC.
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC.
- `idea.md` — Step 0 quality-gate verdict (VERDICT: BUILD).
- `STATUS.md` — this file.

## How to run it

Install:

```bash
pip install .
```

Compare two local Ollama models (defaults):

```bash
llm-compare "Explain version control in one paragraph" --model-a llama3.2 --model-b qwen2.5:3b
```

Pipe a prompt from a file:

```bash
cat my-prompt.txt | llm-compare
```

Custom endpoints:

```bash
llm-compare "Summarize this article" \
  --url-a http://localhost:11434/v1 --model-a llama3.2 \
  --url-b http://localhost:11434/v1 --model-b codellama:7b
```

Sessions are saved to `./sessions/` as timestamped JSON files; use
`--sessions-dir ./comparisons` to change the folder.

Run the offline test suite:

```bash
python3 -m unittest discover -s tests
```

## Verification results

- `python3 -m unittest discover -s tests`: 18 tests, all OK (mock endpoints,
  no API keys, no network).
- CLI smoke test without an Ollama server: connection errors are reported per
  endpoint, the run still exits 0, and a session JSON is saved.
- `python3 -m pip wheel . --no-deps --no-build-isolation`: builds a valid
  wheel containing all modules and the `llm-compare` entry point; the
  installed wheel's `--help` runs correctly.
- No TODO/FIXME/stub/placeholder content anywhere in the project.
- LICENSE copyright line: `Copyright (c) 2026 Asdale Dynamics, LLC`; README
  credits Asdale Dynamics, LLC.

## Known gaps

- Only the OpenAI chat format (`/chat/completions`) is supported, not raw
  `/completions`.
- No streaming; responses are fetched and printed in full.
- Single-shot comparisons only; no interactive mode or re-running a saved
  session (use `SessionStore.load` to read saved JSON directly).
- Side-by-side wrapping is character-based via `textwrap`; very long unbroken
  tokens are truncated to fit the column.
- No authentication support (intentional: keyless, local-first default).
- Real-world use requires a running OpenAI-compatible server (e.g. Ollama);
  tests cover the client with mocked endpoints.
