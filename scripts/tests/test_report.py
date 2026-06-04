"""Deterministic markdown rendering for the two reports."""
from scripts import report, visibility, briefing

OWNED = ["acmepay.com"]
COMPETITORS = ["Stripe", "Adyen"]
OBS = [
    {"prompt": "best payment processor for SaaS startups", "platform": "chatgpt",
     "answer_text": "Acme Pay is strong alongside Stripe and Adyen.",
     "cited_urls": ["https://stripe.com"]},
    {"prompt": "how to reduce payout delays", "platform": "perplexity",
     "answer_text": "Acme Pay offers next-day payouts.",
     "cited_urls": ["https://www.acmepay.com/blog/payouts"]},
]


def test_visibility_report_is_deterministic():
    rep = visibility.compute_visibility(OBS, "Acme Pay", [], OWNED, COMPETITORS)
    a = report.render_visibility_report_md(rep)
    b = report.render_visibility_report_md(rep)
    assert a == b  # same input -> byte-identical output


def test_visibility_report_has_key_sections_and_distinct_metrics():
    rep = visibility.compute_visibility(OBS, "Acme Pay", [], OWNED, COMPETITORS)
    md = report.render_visibility_report_md(rep)
    assert "# AI Visibility vs Citation report" in md
    assert "Mention-share" in md
    assert "Citation-share" in md
    # the two distinct numbers must both be present in the rendered text
    assert "100%" in md  # mention-share 1.0
    assert "50%" in md   # citation-share 0.5
    # per-prompt section present
    assert "best payment processor for SaaS startups" in md


def test_briefing_report_is_deterministic_and_has_sections():
    rows = [
        briefing.briefing_test("best payment processor",
                               "https://acmepay.com/best",
                               "Acme Pay offers next-day payouts in 2024. "
                               "Source: https://acmepay.com/sla\n\n- a\n- b"),
        briefing.briefing_test("best payment processor",
                               "https://acmepay.com/thin", "We love payments."),
    ]
    a = report.render_briefing_report_md(rows)
    b = report.render_briefing_report_md(rows)
    assert a == b
    assert "# Mini Briefing Test report" in a
    assert "https://acmepay.com/best" in a
    assert "https://acmepay.com/thin" in a
