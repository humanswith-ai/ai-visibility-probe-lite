"""Topic -> prompt map, query fan-out, and the brand-free gate.

AEO methodology embedded here:

* **Brand-free prompts.** Discovery / category / problem prompts must NOT name
  your brand. AI engines surface who they consider authoritative for the
  *category*; if you only ask "is <Brand> good?" you measure sentiment, not
  visibility. Branded prompts are allowed only in an explicit branded mode.
* **Topic -> prompt map.** Turn each topic into the real questions a buyer
  asks an AI engine, tagged by intent (discovery / comparison / how-to / ...).
* **Query fan-out.** A modern AI engine expands one question into several
  sub-queries before answering. We model that so you test the *cluster*, not a
  single phrasing.

Pure stdlib, no I/O, deterministic.
"""
import re

# Discovery/category prompt templates. {cat} = category. Brand-free by design.
_DISCOVERY_TEMPLATES = [
    ("best {cat} for startups", ["discovery", "category"]),
    ("how to choose a {cat} provider", ["how-to", "discovery"]),
    ("what is the best {cat} in 2026", ["discovery", "category"]),
    ("top {cat} tools compared", ["comparison", "discovery"]),
]

# Per-topic prompt templates. {topic} = the user's topic phrasing.
_TOPIC_TEMPLATES = [
    ("how do I approach {topic}", ["how-to", "problem"]),
    ("what matters most when {topic}", ["discovery", "problem"]),
    ("best way to handle {topic}", ["how-to", "comparison"]),
]

# Branded templates (only emitted when include_branded is true).
_BRANDED_TEMPLATES = [
    ("is {brand} good for {topic}", ["branded", "sentiment"]),
    ("{brand} vs alternatives for {topic}", ["branded", "comparison"]),
]


def _word_present(needle: str, haystack: str) -> bool:
    """Word-boundary, case-insensitive match. Avoids substring false positives
    (e.g. 'Acme' must not match inside 'macmestone'). See HWAI bug-class O."""
    needle = (needle or "").strip()
    if not needle:
        return False
    pat = r"(?<!\w)" + re.escape(needle) + r"(?!\w)"
    return re.search(pat, haystack or "", re.IGNORECASE) is not None


def is_brand_free(prompt: str, brand: str, variants=None) -> bool:
    """True iff the prompt contains NONE of the brand or its variants (as whole
    words). A discovery/category prompt MUST be brand-free."""
    candidates = [brand] + list(variants or [])
    return not any(_word_present(c, prompt) for c in candidates if c)


def generate_fanout(prompt: str) -> dict:
    """Expand one seed prompt into deterministic, deduped sub-queries that model
    how an AI engine fans a question out before answering."""
    seed = prompt.strip()
    base = seed.rstrip("?")
    candidates = [
        base,
        f"{base} for B2B SaaS",
        f"{base} pros and cons",
        f"{base} pricing and features",
        f"how to evaluate {base}",
    ]
    seen, out = set(), []
    for q in candidates:
        q = " ".join(q.split())
        key = q.lower()
        if q and key not in seen:
            seen.add(key)
            out.append(q)
    return {"seed": seed, "subqueries": out}


def generate_topic_prompt_map(config: dict) -> dict:
    """category + topics -> {category, brand, topics:[{topic, prompts:[{prompt,
    tags, mode}]}]}. Discovery prompts are brand-free; branded prompts are
    opt-in via config['include_branded'] (default True, but a discovery-only
    run can set it False)."""
    cat = config.get("category", "")
    brand = config.get("brand", "")
    include_branded = config.get("include_branded", True)
    topics_in = config.get("topics", [])

    topics_out = []
    for topic in topics_in:
        prompts = []
        # category-level discovery prompts (brand-free)
        for tmpl, tags in _DISCOVERY_TEMPLATES:
            prompts.append({"prompt": tmpl.format(cat=cat),
                            "tags": list(tags), "mode": "unbranded"})
        # topic-specific prompts (brand-free)
        for tmpl, tags in _TOPIC_TEMPLATES:
            prompts.append({"prompt": tmpl.format(topic=topic),
                            "tags": list(tags), "mode": "unbranded"})
        # branded prompts (opt-in)
        if include_branded and brand:
            for tmpl, tags in _BRANDED_TEMPLATES:
                prompts.append({"prompt": tmpl.format(brand=brand, topic=topic),
                                "tags": list(tags), "mode": "branded"})
        # de-dup prompts within a topic (discovery templates repeat per topic)
        seen, deduped = set(), []
        for p in prompts:
            if p["prompt"].lower() not in seen:
                seen.add(p["prompt"].lower())
                deduped.append(p)
        topics_out.append({"topic": topic, "prompts": deduped})

    return {"category": cat, "brand": brand, "topics": topics_out}


def build_fanout_for_map(prompt_map: dict) -> list:
    """One fan-out object per unique prompt across the whole map."""
    seen, out = set(), []
    for t in prompt_map.get("topics", []):
        for p in t.get("prompts", []):
            seed = p["prompt"]
            if seed.lower() in seen:
                continue
            seen.add(seed.lower())
            out.append(generate_fanout(seed))
    return out
