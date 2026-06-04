#!/usr/bin/env bash
# Pre-install verification for ai-visibility-probe-lite.
# No sudo, no network, no keys. Exit 0 = safe to install. See TRUST.md for the full contract.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "ai-visibility-probe-lite — pre-install check"
echo "Root: $ROOT"
echo

echo "[1] Expected write paths (this tool writes ONLY where you point --out / --into):"
echo "    init    ->  <dir>/ai-visibility-config.json   (a config template you fill in)"
echo "                <dir>/.env.example                 (all keys optional / unused by the lite tool)"
echo "    map     ->  <out>/topic_prompt_map.json , <out>/prompt_fanout.json"
echo "    report  ->  <out>/visibility_vs_citation_report.md , <out>/visibility_vs_citation.json"
echo "    briefing -> <out>/briefing_test_report.md , <out>/briefing_test.json"
echo "    Nothing is written outside the directory you pass."
echo

echo "[2] Network behavior:"
echo "    - NONE. This tool makes NO network calls and needs NO API keys."
echo "    - You paste your own AI-engine observations; it computes the metrics locally."
echo

echo "[3] Secret scan (tracked files must contain NO real keys):"
if grep -REn 'sk-[A-Za-z0-9]{20,}|tvly-[A-Za-z0-9]{20,}|fc-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}' \
     --include='*.py' --include='*.md' --include='*.txt' --include='*.toml' --include='*.sh' --include='*.json' \
     --exclude-dir='.venv' --exclude-dir='.git' --exclude-dir='__pycache__' --exclude-dir='.pytest_cache' \
     "$ROOT" | grep -v '.env.example' ; then
  echo "    FAIL: potential secret found above — do NOT install until resolved."
  exit 1
else
  echo "    ok: no real-key patterns in tracked files"
fi
echo

echo "[4] Runtime:"
if command -v python3 >/dev/null 2>&1 ; then
  echo "    ok: python3 present ($(python3 -V 2>&1)) — pure stdlib, no third-party runtime deps"
else
  echo "    note: python3 not found — required to run the CLI (stdlib only, nothing to pip-install for runtime)."
fi
echo

echo "PASS: pre-install check passed. Safe to install. Read TRUST.md for the full contract."
