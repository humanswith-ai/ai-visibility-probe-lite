"""Mini Briefing Test — a heuristic 'would an AI engine cite this page?' check.

For a (prompt, owned URL, pasted page text) it returns a verdict
(yes / maybe / no), the reasons, and — when not citable — what's *missing*
(a sourced number, a direct answer, structure, ...). It models the qualities
AI engines reward when picking a source:

* a **direct answer** up top (not a slow brand intro),
* **named entities** (concrete nouns, not vague "solutions"),
* a **sourced number** (a stat with a date or a link),
* it **matches the prompt's intent** (on-topic),
* and some **structure** (a list / table / headings).

IMPORTANT: this is a transparent HEURISTIC you can read, not a guarantee. It does
NOT fetch the page, run a hidden model, or promise the engine will cite you. The
hosted Humanswith.ai Workspace does the real multi-engine measurement.

Pure stdlib, no I/O, deterministic.
"""
import re

_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "be", "to", "of", "for", "and",
    "or", "in", "on", "at", "by", "with", "as", "it", "this", "that", "these",
    "those", "i", "we", "you", "they", "he", "she", "our", "your", "their", "how",
    "what", "why", "when", "where", "which", "who", "do", "does", "did", "can",
    "best", "good", "great", "most", "more", "about", "from", "into", "than",
}


def _content_words(text: str) -> set:
    words = re.findall(r"[A-Za-z][A-Za-z0-9]+", (text or "").lower())
    return {w for w in words if len(w) >= 3 and w not in _STOP}


def _has_direct_answer(text: str) -> bool:
    """A declarative sentence early on (first ~60 words) that isn't a question
    and reads like an answer."""
    body = re.sub(r"^#.*$", "", text or "", flags=re.M)
    lead = " ".join(body.split()[:60])
    if not lead:
        return False
    first_sentence = re.split(r"(?<=[.!?])\s", lead.strip())[0]
    return (len(first_sentence.split()) >= 6
            and not first_sentence.strip().endswith("?"))


def _has_named_entities(text: str) -> bool:
    # capitalised multi/standalone words that aren't sentence-start-only noise
    ents = re.findall(r"\b[A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)*\b", text or "")
    return len(set(ents)) >= 2


def _has_sourced_number(text: str) -> bool:
    """A number anchored by a date token, a percent, or a nearby URL/citation."""
    t = text or ""
    if not re.search(r"\d", t):
        return False
    if re.search(r"\b\d+(?:\.\d+)?\s*%", t):
        return True
    # a number within ~40 chars of a URL or a (YYYY date or [n] marker
    if re.search(r"\d[\d.,]*[^.\n]{0,40}(https?://|\(\d{4}|\[\d+\]|\b(19|20)\d{2}\b)", t):
        return True
    if re.search(r"\b(19|20)\d{2}\b[^.\n]{0,40}\d", t):
        return True
    return False


def _has_structure(text: str) -> bool:
    has_list = bool(re.search(r"^\s*[-*]\s+\S", text or "", re.M))
    has_table = bool("|" in (text or "") and re.search(r"^\s*\|.*\|", text or "", re.M))
    has_headings = len(re.findall(r"^#{1,6}\s+\S", text or "", re.M)) >= 1
    return has_list or has_table or has_headings


def _matches_prompt_intent(prompt: str, text: str) -> bool:
    p = _content_words(prompt)
    if not p:
        return False
    overlap = p & _content_words(text)
    # at least 2 shared content words, OR half the prompt's content words
    return len(overlap) >= 2 or len(overlap) >= max(1, len(p) // 2)


_SIGNAL_FIX = {
    "has_direct_answer": "Open with a one-sentence direct answer to the question (move the brand intro down).",
    "has_named_entities": "Name concrete entities (products, places, people) instead of vague 'solutions'.",
    "has_sourced_number": "Add at least one sourced number — a stat with a date or a link.",
    "matches_prompt_intent": "Re-focus the page on the prompt's actual topic; it reads off-topic.",
    "has_structure": "Add structure: a list, a table, or question-style headings.",
}


def briefing_test(prompt: str, url: str, page_text) -> dict:
    text = page_text or ""
    signals = {
        "has_direct_answer": _has_direct_answer(text),
        "has_named_entities": _has_named_entities(text),
        "has_sourced_number": _has_sourced_number(text),
        "matches_prompt_intent": _matches_prompt_intent(prompt, text),
        "has_structure": _has_structure(text),
    }
    score = sum(signals.values())
    if not text.strip():
        citable, score = "no", 0
    elif score >= 4:
        citable = "yes"
    elif score >= 2:
        citable = "maybe"
    else:
        citable = "no"
    why = [f"has {k.replace('has_', '').replace('_', ' ')}"
           for k, v in signals.items() if v]
    missing = [_SIGNAL_FIX[k] for k, v in signals.items() if not v]
    return {
        "url": url,
        "prompt": prompt,
        "citable": citable,
        "score": score,
        "signals": signals,
        "why": why,
        "missing": missing,
    }
