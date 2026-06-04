"""Visibility vs citation — the two metrics that matter, reported DISTINCTLY.

* **Mention-share** = of the prompts you tested, in what fraction did the AI's
  *answer text* mention your brand at all? (Visibility / share of voice.)
* **Citation-share** = of the prompts you tested, in what fraction did the AI
  cite a URL on a *domain you own*? (Owned-source authority.)

These are NOT the same. An engine can praise you in prose while citing only your
competitors' pages — high mention-share, zero citation-share. Owned citations are
what compound: they are the pages the engine treats as a source of record. We
report both, per-prompt and aggregate, against your competitors.

Pure stdlib, no I/O, deterministic.
"""
import re
from urllib.parse import urlparse


def _word_present(needle: str, haystack: str) -> bool:
    needle = (needle or "").strip()
    if not needle:
        return False
    pat = r"(?<!\w)" + re.escape(needle) + r"(?!\w)"
    return re.search(pat, haystack or "", re.IGNORECASE) is not None


def _registrable(url: str) -> str:
    """Lower-cased hostname for a URL, stripping scheme/path/port/leading www."""
    u = (url or "").strip()
    if "://" not in u:
        u = "http://" + u  # urlparse needs a scheme to populate netloc
    host = (urlparse(u).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def owned_url_match(url: str, owned_domains) -> bool:
    """True iff url's host equals an owned domain or is a subdomain of one.
    Lookalikes ('acmepay.com.evil.com', 'notacmepay.com') are rejected because
    we compare on host LABELS, not substrings (see HWAI bug-class O)."""
    host = _registrable(url)
    if not host:
        return False
    for d in owned_domains or []:
        d = (d or "").strip().lower()
        if d.startswith("www."):
            d = d[4:]
        if not d:
            continue
        if host == d or host.endswith("." + d):
            return True
    return False


def score_observation(obs: dict, brand: str, variants, owned_domains, competitors) -> dict:
    """Score one pasted observation into the two distinct signals + competitors."""
    answer = obs.get("answer_text", "")
    cited = obs.get("cited_urls", []) or []
    brand_mentioned = any(_word_present(c, answer) for c in [brand, *(variants or [])] if c)
    owned_cited = any(owned_url_match(u, owned_domains) for u in cited)
    comp = {c: _word_present(c, answer) for c in (competitors or [])}
    return {
        "prompt": obs.get("prompt", ""),
        "platform": obs.get("platform", ""),
        "brand_mentioned": brand_mentioned,
        "owned_url_cited": owned_cited,
        "owned_urls_cited": [u for u in cited if owned_url_match(u, owned_domains)],
        "competitor_mentioned": comp,
    }


def compute_visibility(observations, brand: str, variants, owned_domains, competitors) -> dict:
    """Aggregate the two DISTINCT metrics across all observations."""
    rows = [score_observation(o, brand, variants, owned_domains, competitors)
            for o in (observations or [])]
    n = len(rows)
    mention = sum(1 for r in rows if r["brand_mentioned"])
    citation = sum(1 for r in rows if r["owned_url_cited"])
    comp_share = {}
    for c in (competitors or []):
        hits = sum(1 for r in rows if r["competitor_mentioned"].get(c))
        comp_share[c] = round(hits / n, 4) if n else 0.0
    return {
        "brand": brand,
        "owned_domains": list(owned_domains or []),
        "competitors": list(competitors or []),
        "rows": rows,
        "aggregate": {
            "n_prompts": n,
            "mention_share": round(mention / n, 4) if n else 0.0,
            "citation_share": round(citation / n, 4) if n else 0.0,
            "brand_mentions": mention,
            "owned_citations": citation,
            "competitor_mention_share": comp_share,
        },
    }
