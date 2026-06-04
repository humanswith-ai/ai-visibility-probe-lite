# AI Visibility Probe Lite — measure if AI engines mention *and* cite you

[![CI](https://github.com/humanswith-ai/ai-visibility-probe-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/humanswith-ai/ai-visibility-probe-lite/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

**AI Visibility Probe Lite is an open-source, manual-first toolkit that teaches you AEO /
AI-Visibility methodology** — how to tell whether ChatGPT, Perplexity, Gemini and other answer
engines actually surface your brand, and whether they *cite your own pages* or just your
competitors'. You paste what the engines said; the tool turns it into a **topic → prompt map**, a
**query fan-out**, a **visibility-vs-citation report**, and a **Mini Briefing Test**. It runs
**fully offline** with **zero API keys** and **zero runtime dependencies**.

> **Honest scope:** this is a *methodology toolkit*, not an automated scanner. It does **not** query
> AI engines for you, run a learning loop, or promise rankings. It gives you the *discipline*:
> brand-free prompts, the visibility-vs-citation distinction, and a citability test — plus reusable
> files you keep. The automated multi-engine version is the hosted Workspace (see below).

## Why it's different

- **Visibility ≠ citation.** Most "AI SEO" tools count mentions. This one reports **two distinct
  numbers**: *mention-share* (did the answer name you?) and *citation-share* (did it cite a URL on a
  domain you own?). The gap between them is the whole game.
- **Brand-free by design.** Discovery prompts must **not** name your brand — otherwise you measure
  sentiment, not visibility. The tool generates brand-free prompts and **flags brand leakage** in
  code. Branded prompts are opt-in only.
- **Query fan-out, not one phrasing.** Real engines expand a question into sub-queries before
  answering. The tool models that so you test the *cluster*.
- **A citability test you can read.** The Mini Briefing Test is a transparent heuristic — direct
  answer, named entities, a sourced number, on-topic, structured — not a black box.
- **No keys, no network, no deps.** Pure Python stdlib. Your data never leaves your machine.

## Verify before you install (do this first)

This tool is meant to be **inspected before it's trusted** — clone and prove it, *then* use it:

```bash
git clone https://github.com/humanswith-ai/ai-visibility-probe-lite
cd ai-visibility-probe-lite
bash scripts/agent-preinstall-check.sh      # lists every write path + scans for secrets; exits 0 if clean
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                # the test suite that proves the behavior
```

Full contract: [TRUST.md](TRUST.md) · machine-readable: [`trust/ai-visibility-probe-lite.trust.json`](trust/ai-visibility-probe-lite.trust.json) · security: [SECURITY.md](SECURITY.md).

## Quickstart (60 seconds)

```bash
# 1. scaffold a config you fill in (brand, owned domains, competitors, topics)
python -m scripts.cli init --into .

# 2. generate the topic -> prompt map + query fan-out (brand-free discovery prompts)
python -m scripts.cli map --config ai-visibility-config.json --out runs/

# 3. open runs/topic_prompt_map.json, ask each prompt in ChatGPT / Perplexity / Gemini,
#    and record what they said in an observations file (JSON or CSV):
#    { "prompt": "...", "platform": "chatgpt", "answer_text": "...", "cited_urls": ["https://..."] }

# 4. compute the two DISTINCT metrics: mention-share vs citation-share
python -m scripts.cli report --config ai-visibility-config.json \
    --observations observations.json --out runs/

# 5. test whether your own pages are citable for those prompts
python -m scripts.cli briefing --input briefing_input.json --out runs/
```

See a complete worked run in [`examples/saas-payments/`](examples/) (mention-share 75% vs
citation-share 50% — the gap, made visible).

## The methodology (what this tool teaches)

| Concept | What it means | Where it lives |
|---|---|---|
| **Brand-free prompts** | Discovery/category/problem prompts must not name your brand, or you measure sentiment not visibility. | `map` + the brand-free gate in `scripts/promptmap.py` |
| **Query fan-out** | One question → several sub-queries, the way engines actually answer. | `prompt_fanout.json` |
| **Visibility (mention-share)** | Of the prompts you tested, how often did the answer name your brand at all? | `report` |
| **Citation (citation-share)** | Of the prompts you tested, how often did it cite a URL on a domain *you own*? | `report` |
| **Mention-share vs citation-share** | The two reported **distinctly** — a gap means engines talk about you while sourcing competitors. | `visibility_vs_citation_report.md` |
| **Mini Briefing Test** | Per (prompt, owned URL): would AI cite this page? why / what's missing? | `briefing` |
| **Topic → prompt map starter** | Turn topics into the real questions buyers ask engines, tagged by intent. | `topic_prompt_map.json` |

## Commands

| Command | Reads | Writes |
|---|---|---|
| `init --into <dir>` | — | `ai-visibility-config.json` (template) + `.env.example` |
| `map --config <cfg> --out <dir>` | config | `topic_prompt_map.json`, `prompt_fanout.json` |
| `report --config <cfg> --observations <json\|csv> --out <dir>` | config + your observations | `visibility_vs_citation_report.md` + `.json` |
| `briefing --input <json> --out <dir>` | `[{prompt,url,page_text}]` | `briefing_test_report.md` + `.json` |

Observations accept **JSON** (a list of `{prompt, platform, answer_text, cited_urls[]}`) **or CSV**
(columns `prompt,platform,answer_text,cited_urls`; URLs space/pipe/comma-separated).

## Free vs the hosted Workspace

| | **AI Visibility Probe Lite** (this repo, free) | **Humanswith.ai Workspace** (hosted) |
|---|---|---|
| Brand-free prompt map + fan-out | ✅ | ✅ |
| Visibility vs citation distinction | ✅ (you paste observations) | ✅ **automated multi-engine scans** |
| Engines | you ask them manually | ChatGPT / Perplexity / Gemini / AI Overviews, scheduled |
| Languages | EN (heuristics are language-light) | **EN / RU / AR** native coverage |
| Citability | Mini Briefing Test (heuristic) | ContentOS (per-engine AEO, KG+NLI fact-check, best-of-N) |
| Publishing + re-measurement | — | publishing + **post-publish re-measurement / proof loop** |
| Team scale, dashboards, history | self-run files | managed |

Outgrow the toolkit? → **[See the Humanswith.ai Workspace](https://humanswith.ai/platform/hermes/)** for
automated multi-engine AI-visibility scans, RU/AR coverage, ContentOS, publishing, and post-publish
re-measurement.

Pairs with its sibling, the open-source content agent:
**[contentos-agent-lite](https://github.com/humanswith-ai/contentos-agent-lite)** — write from a
process, not a prompt. (Probe Lite tells you *where you're invisible*; ContentOS Agent Lite helps you
*write the citable answer*.)

## FAQ

### Is it free?
Yes — MIT-licensed, open-source, **zero runtime dependencies** (Python stdlib only). Dev tests use
`pytest`.

### Do I need an API key?
**No.** This tool never queries an AI engine — *you* paste what the engines said. It makes no network
calls and reads no keys. (The shipped `.env.example` keys are optional placeholders, unused by the
lite tool.)

### What's the difference between mention-share and citation-share?
Mention-share = the AI's *answer text* named your brand. Citation-share = the AI *cited a URL on a
domain you own*. An engine can praise you in prose while sourcing only your competitors — high
mention-share, zero citation-share. Owned citations are what compound, so the tool reports both
distinctly.

### Why must discovery prompts be brand-free?
Because asking "is `<Brand>` good?" measures sentiment about you, not whether engines consider you an
authority for the *category*. Brand-free discovery prompts reveal who the engine surfaces when the
buyer hasn't heard of you yet. The tool flags brand leakage so you don't fool yourself.

### Is the Mini Briefing Test a guarantee my page will be cited?
No. It's a transparent **heuristic** (direct answer, named entities, a sourced number, on-topic,
structured) you can read in `scripts/briefing.py`. It tells you what's *missing*; it does not promise
the engine will cite you. Anyone promising guaranteed AI citations is selling you something.

### Does it work for Russian or Arabic content?
The lite heuristics are deliberately language-light (so they don't over-claim). Native **EN / RU /
AR** AI-visibility coverage is the hosted [Humanswith.ai Workspace](https://humanswith.ai/platform/hermes/).

### What is AEO / GEO / AI-Visibility?
Answer-Engine / Generative-Engine Optimization: getting AI search (ChatGPT, Perplexity, Gemini,
Google AI Overviews) to *mention and cite* you — via brand-free discoverability, clear answers, named
entities, sourced numbers, and citable owned pages.

## Part of the free Humanswith.ai suite

Three open-source agents (MIT, zero-key) that mirror the loop of the hosted
[Humanswith.ai Workspace](https://humanswith.ai/platform/):

- **Measure** — **ai-visibility-probe-lite** (this repo): where do AI engines ignore you?
- **Produce + Publish** — [contentos-agent-lite](https://github.com/humanswith-ai/contentos-agent-lite): write from a process, not a prompt — incl. gate 08, publish & distribute.
- **Optimize** — [aeo-site-audit-lite](https://github.com/humanswith-ai/aeo-site-audit-lite): is your page Fetchable, Chosen, and Extractable?
- **Design** — [brand-card-lite](https://github.com/humanswith-ai/brand-card-lite): your brand tokens → on-brand social/OG cards.

## Contributing & license

Issues and PRs welcome. MIT — [LICENSE](LICENSE). Security: [SECURITY.md](SECURITY.md) ·
verify before install: [TRUST.md](TRUST.md).

## Built by

**Gregory Shevchenko**, founder of [**Humanswith.ai**](https://humanswith.ai). MIT · © 2026 Humanswith.ai
