#!/usr/bin/env python3
"""Sync the web auditor's embedded rules with the Python CLI.

The online version (docs/index.html, mirrored in modelscope-studio/)
embeds an AUDIT_DATA JSON blob that must match src/skill_auditor/
rules.py exactly; the page claims the two share one rule set.
Localized name/description/remediation text lives only in the HTML
and is preserved. Run after changing rules.py:

    python3 tools/sync_web_rules.py           # rewrite both pages
    python3 tools/sync_web_rules.py --check   # exit 1 if out of sync
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skill_auditor import rules  # noqa: E402

PAGES = [ROOT / "docs" / "index.html", ROOT / "modelscope-studio" / "index.html"]
_DATA_RE = re.compile(r"const AUDIT_DATA = (\{.*\});")


def build_data(existing: dict) -> dict:
    localized = {r["id"]: r for r in existing["rules"]}
    synced_rules = []
    for rule in rules.RULES:
        old = localized[rule.id]
        synced_rules.append(
            {
                "id": rule.id,
                "severity": rule.severity,
                "respectNegation": rule.respect_negation,
                "name": old["name"],
                "description": old["description"],
                "remediation": old["remediation"],
                "patterns": [p.pattern for p in rule.patterns],
            }
        )
    return {
        "rules": synced_rules,
        "negation": rules.NEGATION.pattern,
        "tailNegation": rules._TAIL_NEGATION.pattern,
        "clauseSeparator": rules._CLAUSE_SEPARATOR.pattern,
        "affirmativeIdiom": rules._AFFIRMATIVE_IDIOM.pattern,
    }


def synced_text(page_text: str) -> str:
    match = _DATA_RE.search(page_text)
    if not match:
        raise ValueError("AUDIT_DATA not found")
    data = build_data(json.loads(match.group(1)))
    blob = json.dumps(data, ensure_ascii=False)
    return page_text[: match.start(1)] + blob + page_text[match.end(1):]


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        new_text = synced_text(text)
        if new_text == text:
            continue
        stale.append(page.relative_to(ROOT))
        if not check:
            page.write_text(new_text, encoding="utf-8")
    if stale and check:
        print("out of sync:", ", ".join(str(p) for p in stale))
        print("run: python3 tools/sync_web_rules.py")
        return 1
    print("updated:", ", ".join(str(p) for p in stale) if stale else "already in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
