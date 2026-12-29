import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "src")
)

from skill_auditor import __version__  # noqa: E402
from skill_auditor.cli import main  # noqa: E402
from skill_auditor.rules import RULES  # noqa: E402
from skill_auditor.sarif import SEVERITY_TO_SARIF_LEVEL, to_sarif  # noqa: E402
from skill_auditor.scanner import Finding, ScanResult  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
VALID_LEVELS = {"none", "note", "warning", "error"}


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def make_finding(severity, rule_id="SA001", path="SKILL.md", line=1):
    return Finding(
        rule_id=rule_id,
        rule_name="Example rule",
        severity=severity,
        description="Something risky.",
        remediation="Do the safe thing instead.",
        path=path,
        line=line,
        snippet="risky line",
    )


class SarifStructureTests(unittest.TestCase):
    def test_risky_example_structure_and_exit_code(self):
        code, out, _ = run_cli(["--sarif", str(EXAMPLES / "risky-skill")])
        self.assertEqual(code, 3)  # exit-code logic unchanged
        payload = json.loads(out)

        self.assertEqual(payload["version"], "2.1.0")
        self.assertIn("sarif-2.1.0", payload["$schema"])
        self.assertEqual(len(payload["runs"]), 1)

        driver = payload["runs"][0]["tool"]["driver"]
        self.assertEqual(driver["name"], "agent-skill-auditor")
        self.assertEqual(driver["version"], __version__)
        self.assertEqual(
            driver["informationUri"],
            "https://github.com/3141156041-create/agent-skill-auditor",
        )

        rules = driver["rules"]
        self.assertEqual([r["id"] for r in rules], [r.id for r in RULES])
        for sarif_rule, rule in zip(rules, RULES):
            self.assertEqual(sarif_rule["name"], rule.name)
            self.assertEqual(
                sarif_rule["shortDescription"]["text"], rule.name
            )
            self.assertEqual(
                sarif_rule["fullDescription"]["text"], rule.description
            )
            self.assertIn(rule.remediation, sarif_rule["help"]["text"])
            self.assertEqual(
                sarif_rule["defaultConfiguration"]["level"],
                SEVERITY_TO_SARIF_LEVEL[rule.severity],
            )

        results = payload["runs"][0]["results"]
        self.assertGreater(len(results), 0)
        rule_ids = {r["id"] for r in rules}
        for result in results:
            self.assertIn(result["ruleId"], rule_ids)
            self.assertIn(result["level"], VALID_LEVELS)
            self.assertTrue(result["message"]["text"])
            location = result["locations"][0]["physicalLocation"]
            uri = location["artifactLocation"]["uri"]
            self.assertFalse(uri.startswith("/"))
            self.assertNotIn("\\", uri)
            region = location["region"]
            self.assertGreaterEqual(region["startLine"], 1)
            self.assertTrue(region["snippet"]["text"])

    def test_clean_example_empty_results(self):
        code, out, _ = run_cli(["--sarif", str(EXAMPLES / "clean-skill")])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        run = payload["runs"][0]
        self.assertEqual(run["results"], [])
        # Rules are still declared so consumers know what was checked.
        self.assertEqual(len(run["tool"]["driver"]["rules"]), len(RULES))

    def test_missing_path_exit_64_no_sarif(self):
        code, out, err = run_cli(["--sarif", "/nonexistent/path/xyz"])
        self.assertEqual(code, 64)
        self.assertEqual(out, "")
        self.assertIn("error", err)


class SarifSeverityMappingTests(unittest.TestCase):
    def test_level_mapping(self):
        self.assertEqual(
            SEVERITY_TO_SARIF_LEVEL,
            {
                "critical": "error",
                "high": "error",
                "medium": "warning",
                "low": "note",
            },
        )

    def test_result_levels_for_every_severity(self):
        findings = [
            make_finding(severity, line=index + 1)
            for index, severity in enumerate(
                ("critical", "high", "medium", "low")
            )
        ]
        payload = to_sarif(
            ScanResult(root="skill", files_scanned=1, findings=findings)
        )
        levels = [r["level"] for r in payload["runs"][0]["results"]]
        self.assertEqual(levels, ["error", "error", "warning", "note"])

    def test_rule_default_levels(self):
        payload = to_sarif(
            ScanResult(root="skill", files_scanned=0, findings=[])
        )
        defaults = {
            r["id"]: r["defaultConfiguration"]["level"]
            for r in payload["runs"][0]["tool"]["driver"]["rules"]
        }
        self.assertEqual(defaults["SA001"], "error")  # critical
        self.assertEqual(defaults["SA003"], "error")  # high
        self.assertEqual(defaults["SA004"], "warning")  # medium

    def test_uri_is_relative_posix_path(self):
        finding = make_finding("low", path="scripts\\setup.sh", line=7)
        payload = to_sarif(
            ScanResult(root="skill", files_scanned=1, findings=[finding])
        )
        location = payload["runs"][0]["results"][0]["locations"][0]
        physical = location["physicalLocation"]
        self.assertEqual(
            physical["artifactLocation"]["uri"], "scripts/setup.sh"
        )
        self.assertEqual(physical["region"]["startLine"], 7)
        self.assertEqual(physical["region"]["snippet"]["text"], "risky line")


class SarifCliTests(unittest.TestCase):
    def test_json_and_sarif_are_mutually_exclusive(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                main(["--json", "--sarif", str(EXAMPLES / "clean-skill")])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
