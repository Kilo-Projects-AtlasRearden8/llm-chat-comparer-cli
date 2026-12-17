# llm-compare

Compare answers from two AI models side by side, and save every comparison
locally. No API keys, no cloud account, no browser tab juggling.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io) — plain-English,
step-by-step AI tools for the readers of *The Massive AI Manual*.

## What this does

If you've ever wanted to see whether one local model answers a question better
than another, you probably opened two browser tabs, copied the same prompt into
each, and prayed you could remember which answer came from which model once the
tabs were closed. `llm-compare` removes that hassle.

Run one command, and it sends your prompt to two OpenAI-compatible endpoints
(default: Ollama running on your own computer), prints both answers side by
side in your terminal, and saves the whole comparison as a timestamped file you
can open later. Everything stays on your machine — nothing is uploaded, and no
API key is ever needed.

## Install

From this folder:

```bash
pip install .
```

That gives you the `llm-compare` command. To install while you're actively
editing the code, use:

```bash
pip install -e .
```

## Usage

### Compare two local Ollama models (the defaults)

```bash
llm-compare "Explain version control in one paragraph" --model-a llama3.2 --model-b qwen2.5:3b
```

Both endpoints default to `http://localhost:11434/v1` (Ollama), so you only
need to pick the models you want to compare.

### Pipe a prompt from a file

```bash
cat my-prompt.txt | llm-compare
```

### Use custom endpoints and models

```bash
llm-compare "Summarize this article" \
  --url-a http://localhost:11434/v1 --model-a llama3.2 \
  --url-b http://localhost:11434/v1 --model-b codellama:7b
```

### Save sessions to a different folder

```bash
llm-compare "..." --sessions-dir ./comparisons
```

### See every option

```bash
llm-compare --help
```

## What you get back

Each run prints both answers in adjacent terminal columns so you can read them
at the same time, then saves a timestamped JSON file under `./sessions` (or
whatever folder you passed to `--sessions-dir`). You can open that file later
to see exactly what was asked and what each model said — no more copy-pasting
between browser tabs.

## Run the tests

No API keys and no network needed — the test suite uses mock endpoints:

```bash
python3 -m unittest discover -s tests
```

## Troubleshooting

**`connection refused` or `could not reach endpoint`**

Make sure Ollama (or your other OpenAI-compatible server) is running and
reachable at the URL you passed with `--url-a` / `--url-b`. The default is
`http://localhost:11434/v1`.

**`model 'llama3.2' not found`**

Pull the model first, e.g. `ollama pull llama3.2`, or pass a different model
with `--model-a` / `--model-b`.

**No output and no session saved**

You need to provide a prompt, either as an argument or piped to standard input:

```bash
llm-compare "your prompt here"
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About

Asdale Dynamics, LLC (Indiana, formed October 2026) is Dylan Asdale's
beginner-friendly AI education and tools studio — plain English, step by step,
never condescending. Local-first, no secrets, no personal data.
