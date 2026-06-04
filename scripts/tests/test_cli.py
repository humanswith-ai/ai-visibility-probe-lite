"""End-to-end CLI: map / report / briefing / init write the expected files."""
import json
import pathlib

from scripts import cli

CONFIG = {
    "brand": "Acme Pay",
    "brand_variants": ["Acme", "AcmePay"],
    "category": "payment processing",
    "owned_domains": ["acmepay.com"],
    "competitors": ["Stripe", "Adyen"],
    "topics": ["choosing a payment stack", "reducing payout delays"],
}

OBS = [
    {"prompt": "best payment processor for SaaS startups", "platform": "chatgpt",
     "answer_text": "Acme Pay is strong alongside Stripe and Adyen.",
     "cited_urls": ["https://stripe.com"]},
    {"prompt": "how to reduce payout delays", "platform": "perplexity",
     "answer_text": "Acme Pay offers next-day payouts.",
     "cited_urls": ["https://www.acmepay.com/blog/payouts"]},
]


def _write(p, obj):
    pathlib.Path(p).write_text(json.dumps(obj), encoding="utf-8")


def test_cli_map_writes_two_json_files(tmp_path):
    _write("config.json", CONFIG)
    rc = cli.main(["map", "--config", "config.json", "--out", str(tmp_path)])
    assert rc == 0
    m = json.loads((tmp_path / "topic_prompt_map.json").read_text())
    f = json.loads((tmp_path / "prompt_fanout.json").read_text())
    assert m["category"] == "payment processing"
    assert isinstance(f, list) and f and "subqueries" in f[0]


def test_cli_report_writes_visibility_md(tmp_path):
    _write("config.json", CONFIG)
    _write("obs.json", OBS)
    rc = cli.main(["report", "--config", "config.json", "--observations", "obs.json",
                   "--out", str(tmp_path)])
    assert rc == 0
    md = (tmp_path / "visibility_vs_citation_report.md").read_text()
    assert "Mention-share" in md and "Citation-share" in md


def test_cli_briefing_writes_md(tmp_path):
    _write("config.json", CONFIG)
    briefing_in = [
        {"prompt": "best payment processor", "url": "https://acmepay.com/best",
         "page_text": "Acme Pay offers next-day payouts in 2024. "
                      "Source: https://acmepay.com/sla\n\n- a\n- b"},
    ]
    _write("brief_in.json", briefing_in)
    rc = cli.main(["briefing", "--input", "brief_in.json", "--out", str(tmp_path)])
    assert rc == 0
    md = (tmp_path / "briefing_test_report.md").read_text()
    assert "Mini Briefing Test report" in md
    assert "https://acmepay.com/best" in md


def test_cli_init_scaffolds_config_template(tmp_path):
    rc = cli.main(["init", "--into", str(tmp_path)])
    assert rc == 0
    cfg = json.loads((tmp_path / "ai-visibility-config.json").read_text())
    # the scaffolded template has the keys a user must fill
    assert {"brand", "owned_domains", "competitors", "topics"} <= set(cfg)
    assert (tmp_path / ".env.example").exists()


def test_cli_csv_observations_supported(tmp_path):
    _write("config.json", CONFIG)
    csv_text = (
        "prompt,platform,answer_text,cited_urls\n"
        '"best payment processor for SaaS startups",chatgpt,'
        '"Acme Pay is strong alongside Stripe.",https://stripe.com\n'
    )
    (tmp_path / "obs.csv").write_text(csv_text, encoding="utf-8")
    rc = cli.main(["report", "--config", "config.json",
                   "--observations", str(tmp_path / "obs.csv"), "--out", str(tmp_path)])
    assert rc == 0
    md = (tmp_path / "visibility_vs_citation_report.md").read_text()
    assert "Mention-share" in md
