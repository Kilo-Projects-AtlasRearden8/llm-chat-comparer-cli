# llm-compare

Compare responses from two OpenAI-compatible LLM endpoints side by side,
saving sessions locally. Default endpoints point at Ollama, so no API keys or
cloud accounts are required.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io) — practical,
local-first tools for the readers of *The Massive AI Manual*.

## Usage

Install from the folder:

```bash
pip install .
```

Compare the same prompt on two local Ollama models (defaults):

```bash
llm-compare "Explain version control in one paragraph" --model-a llama3.2 --model-b qwen2.5:3b
```

Pipe a prompt from a file:

```bash
cat my-prompt.txt | llm-compare
```

Use custom endpoints and models:

```bash
llm-compare "Summarize this article" \
  --url-a http://localhost:11434/v1 --model-a llama3.2 \
  --url-b http://localhost:11434/v1 --model-b codellama:7b
```

Save sessions to a different folder:

```bash
llm-compare "..." --sessions-dir ./comparisons
```

See all options:

```bash
llm-compare --help
```

Each run prints both responses side by side in the terminal and saves a
timestamped JSON session file under `./sessions` (or `--sessions-dir`), so you
can revisit comparisons later instead of copy-pasting between browser tabs.

## Tests

Run the offline test suite (no keys, no network, mock endpoints):

```bash
python3 -m unittest discover -s tests
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About

Asdale Dynamics, LLC (Indiana, formed October 2026) is Dylan Asdale's
beginner-friendly AI education and tools studio — plain English, step by step,
never condescending. Local-first, no secrets, no personal data.
