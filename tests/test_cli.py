import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "src")
)

from skill_auditor.cli import main  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_clean_example_exit_zero(self):
        code, out, _ = run_cli([str(EXAMPLES / "clean-skill")])
        self.assertEqual(code, 0)
        self.assertIn("No risky patterns", out)

    def test_risky_example_exit_critical(self):
        code, out, _ = run_cli([str(EXAMPLES / "risky-skill")])
        self.assertEqual(code, 3)
        self.assertIn("CRITICAL", out)
        self.assertIn("SA001", out)

    def test_json_output(self):
        code, out, _ = run_cli(["--json", str(EXAMPLES / "risky-skill")])
        self.assertEqual(code, 3)
        payload = json.loads(out)
        self.assertEqual(payload["max_severity"], "critical")
        self.assertGreater(payload["counts"]["critical"], 0)
        first = payload["findings"][0]
        for key in ("rule_id", "severity", "path", "line", "snippet",
                    "description", "remediation"):
            self.assertIn(key, first)

    def test_list_rules(self):
        code, out, _ = run_cli(["--list-rules"])
        self.assertEqual(code, 0)
        for rule_id in ("SA001", "SA005", "SA010"):
            self.assertIn(rule_id, out)

    def test_missing_path_exit_64(self):
        code, _, err = run_cli(["/nonexistent/path/xyz"])
        self.assertEqual(code, 64)
        self.assertIn("error", err)


if __name__ == "__main__":
    unittest.main()
