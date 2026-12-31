"""The web auditor must embed exactly the CLI's rules.

docs/index.html (and its modelscope-studio mirror) claim to share one
rule set with the Python CLI. This guards against drift: after
changing rules.py, run tools/sync_web_rules.py.
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skill_auditor import rules  # noqa: E402

PAGES = [ROOT / "docs" / "index.html", ROOT / "modelscope-studio" / "index.html"]


def audit_data(page: Path) -> dict:
    match = re.search(r"const AUDIT_DATA = (\{.*\});", page.read_text("utf-8"))
    assert match, f"AUDIT_DATA not found in {page}"
    return json.loads(match.group(1))


class WebSyncTests(unittest.TestCase):
    def test_pages_embed_cli_rules(self):
        for page in PAGES:
            with self.subTest(page=str(page.relative_to(ROOT))):
                data = audit_data(page)
                self.assertEqual(
                    [r["id"] for r in data["rules"]],
                    [r.id for r in rules.RULES],
                )
                for embedded, rule in zip(data["rules"], rules.RULES):
                    self.assertEqual(embedded["severity"], rule.severity)
                    self.assertEqual(
                        embedded["respectNegation"], rule.respect_negation
                    )
                    self.assertEqual(
                        embedded["patterns"],
                        [p.pattern for p in rule.patterns],
                    )
                self.assertEqual(data["negation"], rules.NEGATION.pattern)
                self.assertEqual(
                    data["tailNegation"], rules._TAIL_NEGATION.pattern
                )
                self.assertEqual(
                    data["clauseSeparator"], rules._CLAUSE_SEPARATOR.pattern
                )
                self.assertEqual(
                    data["affirmativeIdiom"],
                    rules._AFFIRMATIVE_IDIOM.pattern,
                )


if __name__ == "__main__":
    unittest.main()
