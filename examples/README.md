# Examples

One **illustrative** end-to-end run, so you can see the shapes before you start.

> The `observations.json` answers are **synthetic** — they stand in for answers *you* would paste
> from real AI engines (ChatGPT / Perplexity / Gemini / …). Replace them with your own observations
> for real use. Every `*_report.md` here is the **actual** output of the CLI on these inputs.

## `saas-payments/`

A fictional brand **Acme Pay** in the `payment processing` category, probed against Stripe / Adyen / PayPal.

Inputs (you write these):

| File | What it is |
|---|---|
| [`config.json`](saas-payments/config.json) | brand, owned domains, competitors, topics |
| [`observations.json`](saas-payments/observations.json) | rows you paste from AI engines: `{prompt, platform, answer_text, cited_urls}` |
| [`briefing_input.json`](saas-payments/briefing_input.json) | `{prompt, url, page_text}` pages to run the Mini Briefing Test on |

Outputs (the tool writes these):

| File | What it shows |
|---|---|
| [`topic_prompt_map.json`](saas-payments/topic_prompt_map.json) | category → topics → brand-free prompts (+ branded), tagged by intent |
| [`prompt_fanout.json`](saas-payments/prompt_fanout.json) | each prompt → its query fan-out sub-queries |
| [`visibility_vs_citation_report.md`](saas-payments/visibility_vs_citation_report.md) | **mention-share 75%** vs **citation-share 50%** — the gap, per-prompt + aggregate, vs competitors |
| [`briefing_test_report.md`](saas-payments/briefing_test_report.md) | per page: citable? why / what's missing |

The headline of this run is the **gap**: engines *mention* Acme Pay in 75% of answers but *cite an
owned URL* in only 50%. That gap — visibility without owned-source authority — is exactly what the
tool exists to make visible, so you know to make your own pages the most citable answer.

Reproduce it:

```bash
EX=examples/saas-payments
python -m scripts.cli map      --config $EX/config.json --out $EX
python -m scripts.cli report   --config $EX/config.json --observations $EX/observations.json --out $EX
python -m scripts.cli briefing --input  $EX/briefing_input.json --out $EX
```
