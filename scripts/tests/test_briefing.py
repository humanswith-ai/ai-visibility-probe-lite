"""Mini Briefing Test — heuristic 'would AI cite this page?' verdict."""
from scripts import briefing

PROMPT = "best payment processor for SaaS startups"

CITABLE_PAGE = """# Best payment processor for SaaS startups

For SaaS startups, the best payment processor is the one with the fastest payouts
and a clean API. Acme Pay offers next-day payouts and a 99.99% uptime SLA in 2024.

- Payouts: next day
- Uptime: 99.99% (2024)

Source: https://acmepay.com/sla
"""

THIN_PAGE = "We are passionate about payments. Contact us to learn more!"


def test_citable_page_is_yes_or_maybe():
    r = briefing.briefing_test(PROMPT, "https://acmepay.com/best", CITABLE_PAGE)
    assert r["citable"] in ("yes", "maybe")
    assert r["url"] == "https://acmepay.com/best"
    assert isinstance(r["why"], list) and r["why"]
    # signals are reported transparently
    assert set(r["signals"]) == {
        "has_direct_answer", "has_named_entities", "has_sourced_number",
        "matches_prompt_intent", "has_structure"}


def test_thin_page_is_no_with_missing_list():
    r = briefing.briefing_test(PROMPT, "https://acmepay.com/about", THIN_PAGE)
    assert r["citable"] == "no"
    # it must tell you WHAT is missing
    assert r["missing"], "a non-citable page must list what's missing"
    assert any("source" in m.lower() or "number" in m.lower() for m in r["missing"])


def test_no_page_text_returns_maybe_or_no_not_crash():
    r = briefing.briefing_test(PROMPT, "https://acmepay.com/best", None)
    assert r["citable"] in ("no", "maybe")
    assert "missing" in r


def test_signals_are_booleans():
    r = briefing.briefing_test(PROMPT, "https://acmepay.com/best", CITABLE_PAGE)
    assert all(isinstance(v, bool) for v in r["signals"].values())


def test_intent_mismatch_lowers_verdict():
    off_topic = ("Our company history began in 1999 when two friends met. "
                 "We love coffee and ping pong. 1999 was a great year.")
    r = briefing.briefing_test(PROMPT, "https://acmepay.com/history", off_topic)
    assert r["signals"]["matches_prompt_intent"] is False
