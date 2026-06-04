# Security

## What this tool does on your machine

- It is a **small pure-Python (stdlib-only) toolkit** (`scripts/`).
- It makes **no network calls** and needs **no API keys**. You paste your own AI-engine
  observations; it computes the metrics locally.
- It writes only inside the directory you pass via `--out` / `--init` (its JSON / Markdown outputs).
- It contains **no secrets**. The shipped `.env.example` keys are optional and unused by the lite
  tool; `.env` is git-ignored regardless.

## Reporting a vulnerability

Email **security@humanswith.ai** with details and steps to reproduce. Please do not open a public
issue for security reports. We aim to acknowledge within 72 hours.

## Your data

Your pasted observations stay in the files you create. The tool transmits nothing, anywhere.
