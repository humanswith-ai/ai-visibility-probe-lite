"""Visibility (mention-share) vs citation (owned-URL) — reported DISTINCTLY."""
from scripts import visibility

OWNED = ["acmepay.com"]
COMPETITORS = ["Stripe", "Adyen"]

# A prompt where the brand is MENTIONED in the answer but NO owned URL is cited.
OBS_MENTION_NO_CITATION = {
    "prompt": "best payment processor for SaaS startups",
    "platform": "chatgpt",
    "answer_text": "Acme Pay is a strong option alongside Stripe and Adyen.",
    "cited_urls": ["https://stripe.com/pricing", "https://adyen.com/docs"],
}

# A prompt where an owned URL IS cited (and brand mentioned). Stripe is named
# in this answer too (Adyen is not) so the two competitors get distinct shares.
OBS_CITED = {
    "prompt": "how to reduce payout delays",
    "platform": "perplexity",
    "answer_text": "Acme Pay offers next-day payouts, faster than Stripe.",
    "cited_urls": ["https://www.acmepay.com/blog/payouts", "https://stripe.com"],
}


# --- owned-URL detection -----------------------------------------------------

def test_owned_url_match_handles_www_path_https():
    assert visibility.owned_url_match("https://www.acmepay.com/blog/x", OWNED) is True


def test_owned_url_match_handles_subdomain():
    assert visibility.owned_url_match("https://docs.acmepay.com/api", OWNED) is True


def test_owned_url_match_rejects_competitor():
    assert visibility.owned_url_match("https://stripe.com/pricing", OWNED) is False


def test_owned_url_match_rejects_lookalike_domain():
    # "acmepay.com.evil.com" must NOT count as owned
    assert visibility.owned_url_match("https://acmepay.com.evil.com/x", OWNED) is False
    # nor a domain that merely contains the owned string as a substring
    assert visibility.owned_url_match("https://notacmepay.com/x", OWNED) is False


# --- mention-share != citation-share -----------------------------------------

def test_mention_without_owned_citation_yields_mention_but_zero_citation():
    row = visibility.score_observation(OBS_MENTION_NO_CITATION, "Acme Pay", [],
                                       OWNED, COMPETITORS)
    assert row["brand_mentioned"] is True
    assert row["owned_url_cited"] is False
    # the two metrics are DISTINCT: mentioned yes, cited no
    assert row["brand_mentioned"] != row["owned_url_cited"]


def test_owned_citation_detected_when_present():
    row = visibility.score_observation(OBS_CITED, "Acme Pay", [], OWNED, COMPETITORS)
    assert row["owned_url_cited"] is True
    assert row["brand_mentioned"] is True


def test_aggregate_mention_share_and_citation_share_are_distinct():
    rep = visibility.compute_visibility(
        [OBS_MENTION_NO_CITATION, OBS_CITED], "Acme Pay", [], OWNED, COMPETITORS)
    agg = rep["aggregate"]
    # 2 prompts: brand mentioned in both -> mention_share 1.0;
    # owned URL cited in only 1 -> citation_share 0.5
    assert agg["mention_share"] == 1.0
    assert agg["citation_share"] == 0.5
    assert agg["mention_share"] != agg["citation_share"]
    assert agg["n_prompts"] == 2


def test_competitor_mention_share_tracked():
    rep = visibility.compute_visibility(
        [OBS_MENTION_NO_CITATION, OBS_CITED], "Acme Pay", [], OWNED, COMPETITORS)
    comp = rep["aggregate"]["competitor_mention_share"]
    assert comp["Stripe"] == 1.0  # Stripe in both answers
    assert comp["Adyen"] == 0.5   # Adyen only in the first


def test_brand_mention_uses_variants():
    obs = {
        "prompt": "p", "platform": "chatgpt",
        "answer_text": "AcmePay is great.", "cited_urls": [],
    }
    row = visibility.score_observation(obs, "Acme Pay", ["AcmePay"], OWNED, COMPETITORS)
    assert row["brand_mentioned"] is True


def test_empty_observations_safe():
    rep = visibility.compute_visibility([], "Acme Pay", [], OWNED, COMPETITORS)
    assert rep["aggregate"]["n_prompts"] == 0
    assert rep["aggregate"]["mention_share"] == 0.0
    assert rep["aggregate"]["citation_share"] == 0.0
