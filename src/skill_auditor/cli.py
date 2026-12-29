"""Command line interface: skill-auditor <path> [--json | --sarif]"""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .rules import EXIT_CODES, RULES
from .sarif import to_sarif
from .scanner import ScanResult, scan

SEVERITY_LABEL = {
    "critical": "CRITICAL",
    "high": "HIGH",
    "medium": "MEDIUM",
    "low": "LOW",
}


def format_report(result: ScanResult) -> str:
    lines = [
        f"Scanned {result.files_scanned} file(s) under {result.root}",
    ]
    if not result.findings:
        lines.append("No risky patterns found. Still review before installing.")
        return "\n".join(lines)

    counts = result.counts()
    summary = ", ".join(
        f"{counts[level]} {level}"
        for level in ("critical", "high", "medium", "low")
        if counts[level]
    )
    lines.append(f"Found {len(result.findings)} finding(s): {summary}")
    lines.append("")
    for finding in result.findings:
        lines.append(
            f"[{SEVERITY_LABEL[finding.severity]}] {finding.rule_id} "
            f"{finding.rule_name}"
        )
        lines.append(f"  {finding.path}:{finding.line}")
        lines.append(f"  > {finding.snippet}")
        lines.append(f"  Why: {finding.description}")
        lines.append(f"  Fix: {finding.remediation}")
        lines.append("")
    lines.append(
        "A finding means 'review this before installing', not proof of "
        "malice. False positives happen; read the surrounding context."
    )
    return "\n".join(lines)


def format_rules() -> str:
    lines = ["Detection rules:"]
    for rule in RULES:
        lines.append(
            f"  {rule.id}  [{rule.severity}]  {rule.name} - {rule.description}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="skill-auditor",
        description=(
            "Audit an AI agent skill (SKILL.md plus bundled scripts) for "
            "risky patterns before installing it."
        ),
    )
    parser.add_argument("path", nargs="?", help="Skill directory or file to scan")
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--json", action="store_true", help="Output machine-readable JSON"
    )
    output.add_argument(
        "--sarif",
        action="store_true",
        help="Output SARIF 2.1.0 (e.g. for GitHub code scanning)",
    )
    parser.add_argument(
        "--list-rules", action="store_true", help="List detection rules and exit"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

    if args.list_rules:
        print(format_rules())
        return 0
    if not args.path:
        parser.error("path is required (or use --list-rules)")

    try:
        result = scan(args.path)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 64

    if args.sarif:
        print(json.dumps(to_sarif(result), indent=2, ensure_ascii=False))
    elif args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(format_report(result))

    if result.max_severity is None:
        return 0
    return EXIT_CODES[result.max_severity]


if __name__ == "__main__":
    raise SystemExit(main())
