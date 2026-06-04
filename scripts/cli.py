"""ai-visibility-probe-lite CLI: init / map / report / briefing.

Runs fully offline. You paste your own AI-engine observations; the tool computes
the topic->prompt map, the query fan-out, the visibility-vs-citation report, and
the Mini Briefing Test. No network, no keys required.
"""
import argparse
import csv
import io
import json
import pathlib
import sys

from scripts import promptmap, visibility, briefing, report

_HERE = pathlib.Path(__file__).resolve().parent

_CONFIG_TEMPLATE = {
    "brand": "Your Brand",
    "brand_variants": ["YourBrand", "YB"],
    "category": "your product category",
    "owned_domains": ["yourbrand.com"],
    "competitors": ["Competitor A", "Competitor B"],
    "topics": [
        "the main problem you solve",
        "a second buyer question you answer",
    ],
    "include_branded": True,
}


def _read_json(path: str):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def _read_observations(path: str) -> list:
    """Accept a JSON list OR a CSV with columns prompt, platform, answer_text,
    cited_urls (cited_urls = space/pipe/comma-separated URLs)."""
    p = pathlib.Path(path)
    raw = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".csv":
        rows = []
        for row in csv.DictReader(io.StringIO(raw)):
            cited = row.get("cited_urls", "") or ""
            urls = [u.strip() for u in cited.replace("|", " ").replace(",", " ").split()
                    if u.strip()]
            rows.append({
                "prompt": (row.get("prompt") or "").strip(),
                "platform": (row.get("platform") or "").strip(),
                "answer_text": row.get("answer_text") or "",
                "cited_urls": urls,
            })
        return rows
    return json.loads(raw)


def _cmd_map(a) -> int:
    cfg = _read_json(a.config)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    m = promptmap.generate_topic_prompt_map(cfg)
    fan = promptmap.build_fanout_for_map(m)
    (out / "topic_prompt_map.json").write_text(
        json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "prompt_fanout.json").write_text(
        json.dumps(fan, ensure_ascii=False, indent=2), encoding="utf-8")
    n = sum(len(t["prompts"]) for t in m["topics"])
    print(f"Wrote topic_prompt_map.json ({n} prompts) and prompt_fanout.json -> {out}")
    return 0


def _cmd_report(a) -> int:
    cfg = _read_json(a.config)
    obs = _read_observations(a.observations)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rep = visibility.compute_visibility(
        obs, cfg.get("brand", ""), cfg.get("brand_variants", []),
        cfg.get("owned_domains", []), cfg.get("competitors", []))
    (out / "visibility_vs_citation_report.md").write_text(
        report.render_visibility_report_md(rep), encoding="utf-8")
    (out / "visibility_vs_citation.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    agg = rep["aggregate"]
    print(f"mention-share {round(agg['mention_share']*100)}%  "
          f"citation-share {round(agg['citation_share']*100)}%  "
          f"({agg['n_prompts']} prompts) -> {out}/visibility_vs_citation_report.md")
    return 0


def _cmd_briefing(a) -> int:
    items = _read_json(a.input)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = [briefing.briefing_test(i.get("prompt", ""), i.get("url", ""),
                                   i.get("page_text")) for i in items]
    (out / "briefing_test_report.md").write_text(
        report.render_briefing_report_md(rows), encoding="utf-8")
    (out / "briefing_test.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote briefing_test_report.md ({len(rows)} pages) -> {out}")
    return 0


def _cmd_init(a) -> int:
    into = pathlib.Path(a.into)
    into.mkdir(parents=True, exist_ok=True)
    cfg_path = into / "ai-visibility-config.json"
    cfg_path.write_text(json.dumps(_CONFIG_TEMPLATE, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    env_src = _HERE.parent / ".env.example"
    if env_src.exists():
        (into / ".env.example").write_text(env_src.read_text(encoding="utf-8"),
                                           encoding="utf-8")
    else:
        (into / ".env.example").write_text(
            "TAVILY_API_KEY=\nFIRECRAWL_API_KEY=\nSERPER_API_KEY=\n", encoding="utf-8")
    print(f"Scaffolded ai-visibility-config.json (fill it in) and .env.example -> {into}")
    print("Next: `ai-visibility-probe-lite map --config ai-visibility-config.json --out runs/`")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="ai-visibility-probe-lite")
    sub = p.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("map", help="topic->prompt map + query fan-out")
    m.add_argument("--config", required=True)
    m.add_argument("--out", default=".")
    m.set_defaults(fn=_cmd_map)

    r = sub.add_parser("report", help="visibility-vs-citation report from observations")
    r.add_argument("--config", required=True)
    r.add_argument("--observations", required=True, help="JSON list or CSV")
    r.add_argument("--out", default=".")
    r.set_defaults(fn=_cmd_report)

    b = sub.add_parser("briefing", help="Mini Briefing Test report")
    b.add_argument("--input", required=True, help="JSON list of {prompt,url,page_text}")
    b.add_argument("--out", default=".")
    b.set_defaults(fn=_cmd_briefing)

    i = sub.add_parser("init", help="scaffold a config template + .env.example")
    i.add_argument("--into", default=".")
    i.set_defaults(fn=_cmd_init)

    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
