# Verify before you install

ai-visibility-probe-lite is designed to be **inspected before it's trusted**. You should not have
to take our word for it. Here's exactly what it does — and how to prove it.

## What it is
- A small **pure-Python (stdlib-only)** toolkit (`scripts/`) for AEO / AI-visibility methodology.
- It runs **fully offline**: you paste your own observations from ChatGPT / Perplexity / Gemini /
  etc., and it computes the topic→prompt map, query fan-out, visibility-vs-citation report, and a
  Mini Briefing Test — locally, in your terminal.
- No binaries, no install scripts that touch your system, no `sudo`, no telemetry, **no API keys**.

## The contract

| Property | Guarantee |
|---|---|
| **Network** | **None.** This tool makes zero network calls and needs zero keys. It never queries an AI engine for you — *you* paste what the engines said. |
| **Writes** | Only inside the directory you pass via `--out` / `--into`. `init` writes `ai-visibility-config.json` + `.env.example`; `map` / `report` / `briefing` write their named output files there. Nothing outside that directory. |
| **Secrets** | None used, none committed. The shipped `.env.example` keys are all optional and unused by the lite tool; `.env` is git-ignored. |
| **Privilege** | No `sudo`, no system changes. |
| **Dependencies** | Zero runtime dependencies (Python stdlib only). Dev-only: `pytest`. |
| **Your data** | Your observations stay in the files you create. The tool transmits nothing, anywhere. |

## Prove it (60 seconds, no install side effects)

```bash
git clone https://github.com/humanswith-ai/ai-visibility-probe-lite
cd ai-visibility-probe-lite
bash scripts/agent-preinstall-check.sh      # lists write paths + scans for secrets, exits 0 if clean
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                # the test suite that proves the behavior
```

Machine-readable contract: [`trust/ai-visibility-probe-lite.trust.json`](trust/ai-visibility-probe-lite.trust.json).

## Forbidden patterns (we will never ship these)
- `curl … | bash` from an untrusted host
- anything requiring `sudo`
- writing outside the directory you point it at
- bundling or transmitting your data/keys anywhere
- silently querying a paid API on your behalf

If you ever see one of these, it is not us — stop and report to security@humanswith.ai.
