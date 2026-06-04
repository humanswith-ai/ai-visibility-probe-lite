"""Topic -> prompt map, query fan-out, and the brand-free gate."""
import json

from scripts import promptmap

CONFIG = {
    "brand": "Acme Pay",
    "brand_variants": ["Acme", "AcmePay"],
    "category": "payment processing",
    "owned_domains": ["acmepay.com"],
    "competitors": ["Stripe", "Adyen"],
    "topics": ["choosing a payment stack", "reducing payout delays"],
}


# --- brand-free gate ---------------------------------------------------------

def test_brand_free_gate_flags_brand_in_discovery_prompt():
    leak = promptmap.is_brand_free("Is Acme Pay the best payment processor?",
                                   "Acme Pay", ["Acme", "AcmePay"])
    assert leak is False  # brand present -> NOT brand-free


def test_brand_free_gate_flags_variant_case_insensitive():
    # a variant ("acmepay") in any case must still be caught
    assert promptmap.is_brand_free("how does acmepay compare?", "Acme Pay",
                                   ["Acme", "AcmePay"]) is False


def test_brand_free_gate_allows_clean_discovery_prompt():
    assert promptmap.is_brand_free("best payment processor for SaaS startups",
                                   "Acme Pay", ["Acme", "AcmePay"]) is True


def test_brand_free_gate_does_not_falsely_flag_substring():
    # "acme" must match as a word, not inside "acmestone" / "macme"
    assert promptmap.is_brand_free("how to pick a payment macmestone vendor",
                                   "Acme", []) is True


# --- topic -> prompt map -----------------------------------------------------

def test_topic_prompt_map_shape_and_json_serializable():
    m = promptmap.generate_topic_prompt_map(CONFIG)
    assert m["category"] == "payment processing"
    assert m["brand"] == "Acme Pay"
    topics = {t["topic"]: t for t in m["topics"]}
    assert set(topics) == {"choosing a payment stack", "reducing payout delays"}
    for t in m["topics"]:
        assert len(t["prompts"]) >= 1
        for p in t["prompts"]:
            assert {"prompt", "tags", "mode"} <= set(p)
    # must round-trip through JSON (the CLI writes it as JSON)
    assert json.loads(json.dumps(m)) == m


def test_unbranded_prompts_are_brand_free_branded_are_not():
    m = promptmap.generate_topic_prompt_map(CONFIG)
    prompts = [p for t in m["topics"] for p in t["prompts"]]
    unbranded = [p for p in prompts if p["mode"] == "unbranded"]
    branded = [p for p in prompts if p["mode"] == "branded"]
    assert unbranded, "expected discovery (unbranded) prompts"
    # every unbranded/discovery prompt must pass the brand-free gate
    for p in unbranded:
        assert promptmap.is_brand_free(p["prompt"], CONFIG["brand"],
                                       CONFIG["brand_variants"]) is True
    # branded prompts (if any) legitimately contain the brand
    for p in branded:
        assert promptmap.is_brand_free(p["prompt"], CONFIG["brand"],
                                       CONFIG["brand_variants"]) is False


def test_branded_mode_off_by_default_emits_no_branded_prompts():
    cfg = dict(CONFIG)
    cfg["include_branded"] = False
    m = promptmap.generate_topic_prompt_map(cfg)
    prompts = [p for t in m["topics"] for p in t["prompts"]]
    assert all(p["mode"] == "unbranded" for p in prompts)


# --- query fan-out -----------------------------------------------------------

def test_fanout_expands_seed_into_subqueries():
    fan = promptmap.generate_fanout("best payment processor for SaaS startups")
    assert fan["seed"] == "best payment processor for SaaS startups"
    assert len(fan["subqueries"]) >= 3
    assert len(set(fan["subqueries"])) == len(fan["subqueries"])  # no dups
    assert all(isinstance(q, str) and q for q in fan["subqueries"])


def test_fanout_for_map_covers_every_prompt():
    m = promptmap.generate_topic_prompt_map(CONFIG)
    fan = promptmap.build_fanout_for_map(m)
    seeds = {f["seed"] for f in fan}
    all_prompts = {p["prompt"] for t in m["topics"] for p in t["prompts"]}
    assert seeds == all_prompts
