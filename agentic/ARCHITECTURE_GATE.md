# Architecture Gate — AI Visibility Probe Lite

> Contracts first, prompts last. Transparent, public record of what the LLM does vs
> what code does in this tool. Every file named here is in this repo.

## Task class
A **manual-first methodology toolkit** (deterministic, local). It is NOT an automated
scanner and makes no LLM calls of its own: the user runs the brand-free prompts in
*their own* AI engine (ChatGPT / Perplexity / Gemini), pastes the answers, and the
tool turns them into reports. Pure local files; no network by default; zero API keys.

## LLM-owned
**None inside the tool.** The only "model" is the engine the *user* queries by hand;
its answers enter as pasted observations. The tool never calls an LLM. (The hosted
Humanswith.ai Workspace is what automates the engine queries.)

## Code-owned (deterministic)
- **Brand-free gate** (`scripts/promptmap.py`) — flags brand leakage in discovery
  prompts (word-boundary match); branded mode is opt-in.
- **Query fan-out** (`scripts/promptmap.py`) — seed prompt → sub-queries.
- **Visibility vs citation** (`scripts/visibility.py`) — mention-share AND owned-URL
  citation-share computed **distinctly**; owned-URL match handles www/subdomain/path.
- **Mini Briefing Test** (`scripts/briefing.py`) — transparent citability heuristic
  (direct answer / named entities / sourced number / on-topic / structured).
- **Report rendering** (`scripts/report.py`) — deterministic markdown.

## Required schemas
- Config (`ai-visibility-config.json`): brand, owned_domains[], competitors[], category, topics[].
- Observations (JSON or CSV): `{prompt, platform, answer_text, cited_urls[]}`.
- Outputs: `topic_prompt_map.json`, `prompt_fanout.json`,
  `visibility_vs_citation_report.md` (+ `.json`), `briefing_test_report.md` (+ `.json`).

## Required validators
- Brand-free gate catches brand leakage (and allows it only in branded mode).
- citation-share is computed independently of mention-share (a mention with no owned
  citation ⇒ mention-share>0, citation-share=0).
- Owned-URL citation detection (subdomain/www/path); competitor URLs not counted.
- Topic→prompt map exports valid JSON; reports render deterministically.
All enforced by `scripts/tests/` (pytest).

## Required golden cases
- `examples/saas-payments/` — a filled run (mention-share 75% vs citation-share 50%).
- The pytest suite (brand-free gate, distinct shares, owned-URL detection, map export,
  stable report) is the regression set, written tests-first (verify-red).

## Proof gate ("accepted")
1. `bash scripts/agent-preinstall-check.sh` passes (declared write paths + secret scan).
2. `pytest` green; tool runs fully offline with zero API keys and zero runtime deps.
3. No secrets / internal references; no scanner engine, no network in the core path.

## Human gate
The tool **never publishes or acts** — it produces local analysis files the user reads.
There is no auto-action and no engine querying on the user's behalf.
