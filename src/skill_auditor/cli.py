# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""Command line interface: skill-auditor <path> [--json | --sarif]"""
from __future__ import annotations

import argparse
import functools
import json
import sys

from . import __version__
from .i18n import (
    LANGS,
    LANG_ALIASES,
    detect_lang,
    normalize_lang,
    severity_label,
    severity_name,
    t,
)
from .rules import EXIT_CODES, RULES
from .sarif import to_sarif
from .scanner import ScanResult, scan

# English labels, kept for backwards compatibility.
SEVERITY_LABEL = {
    "critical": "CRITICAL",
    "high": "HIGH",
    "medium": "MEDIUM",
    "low": "LOW",
}


def format_report(result: ScanResult, lang: str = "en") -> str:
    lang = normalize_lang(lang) or "en"
    lines = [
        t(lang, "scanned", count=result.files_scanned, root=result.root),
    ]
    if not result.findings:
        lines.append(t(lang, "no_risks"))
        return "\n".join(lines)

    counts = result.counts()
    summary = ", ".join(
        f"{counts[level]} {severity_name(lang, level)}"
        for level in ("critical", "high", "medium", "low")
        if counts[level]
    )
    lines.append(t(lang, "found", count=len(result.findings), summary=summary))
    lines.append("")
    for finding in result.findings:
        lines.append(
            f"[{severity_label(lang, finding.severity)}] {finding.rule_id} "
            f"{finding.rule_name}"
        )
        lines.append(f"  {finding.path}:{finding.line}")
        lines.append(f"  > {finding.snippet}")
        lines.append(f"  {t(lang, 'why')}: {finding.description}")
        lines.append(f"  {t(lang, 'fix')}: {finding.remediation}")
        lines.append("")
    if lang != "en":
        # Rule names/descriptions/remediations are English data (rules.py).
        lines.append(t(lang, "rule_text_note"))
    lines.append(t(lang, "footer"))
    return "\n".join(lines)


def format_rules(lang: str = "en") -> str:
    lang = normalize_lang(lang) or "en"
    lines = [t(lang, "rules_title")]
    for rule in RULES:
        lines.append(
            f"  {rule.id}  [{severity_name(lang, rule.severity)}]  "
            f"{rule.name} - {rule.description}"
        )
    if lang != "en":
        lines.append(t(lang, "rule_text_note"))
    return "\n".join(lines)


class _Formatter(argparse.HelpFormatter):
    """HelpFormatter with a localised ``usage:`` prefix."""

    def __init__(self, prog, lang: str = "en", **kwargs):
        super().__init__(prog, **kwargs)
        self.lang = lang

    def _format_usage(self, usage, actions, groups, prefix):
        if prefix is None or prefix.startswith("usage:"):
            prefix = f"{t(self.lang, 'usage')}: "
        return super()._format_usage(usage, actions, groups, prefix)


class _Parser(argparse.ArgumentParser):
    """ArgumentParser with a localised usage line and error prefix."""

    def __init__(self, *args, lang: str = "en", **kwargs):
        super().__init__(*args, **kwargs)
        self.lang = lang

    def format_usage(self) -> str:
        usage = super().format_usage()
        prefix = "usage:"
        if usage.startswith(prefix):
            usage = f"{t(self.lang, 'usage')}:" + usage[len(prefix):]
        return usage

    def error(self, message: str):  # noqa: D102 - argparse hook
        self.print_usage(sys.stderr)
        self.exit(
            2, f"{self.prog}: {t(self.lang, 'error_prefix')}: {message}\n"
        )


def _requested_lang(argv: list[str]) -> str:
    """Language for the parser itself: --lang if given, else environment.

    The help text must be localised before argparse runs, so scan the
    raw arguments for ``--lang`` ahead of the real parse.  An invalid
    value falls back to the detected language; argparse then reports
    the bad choice.
    """
    for index, token in enumerate(argv):
        if token == "--":
            break
        value = None
        if token == "--lang" and index + 1 < len(argv):
            value = argv[index + 1]
        elif token.startswith("--lang="):
            value = token[len("--lang="):]
        if value is not None:
            return normalize_lang(value) or detect_lang()
    return detect_lang()


def _build_parser(lang: str) -> argparse.ArgumentParser:
    parser = _Parser(
        prog="skill-auditor",
        description=t(lang, "description"),
        add_help=False,
        lang=lang,
        formatter_class=functools.partial(_Formatter, lang=lang),
    )
    parser.add_argument(
        "-h", "--help", action="help", help=t(lang, "help_help")
    )
    parser.add_argument("path", nargs="?", help=t(lang, "help_path"))
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--json", action="store_true", help=t(lang, "help_json")
    )
    output.add_argument(
        "--sarif",
        action="store_true",
        help=t(lang, "help_sarif"),
    )
    parser.add_argument(
        "--list-rules", action="store_true", help=t(lang, "help_list_rules")
    )
    parser.add_argument(
        "--lang",
        choices=[*LANGS, *LANG_ALIASES],
        metavar="LANG",
        default=None,
        help=t(lang, "help_lang"),
    )
    parser.add_argument(
        "--update", action="store_true",
        help="check GitHub Releases for a new version",
    )
    parser.add_argument(
        "--download", action="store_true",
        help="with update: download the new package into Downloads",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help=t(lang, "help_version"),
    )
    # Localise the argument-group headings argparse prints in --help.
    positionals = getattr(parser, "_positionals", None)
    if positionals is not None:
        positionals.title = t(lang, "positional_arguments")
    optionals = getattr(parser, "_optionals", None)
    if optionals is not None:
        optionals.title = t(lang, "options")
    return parser



def _run_update(lang, as_json=False, download=False):
    """`update` command: check GitHub Releases; optionally download."""
    from . import updates
    info = updates.check_software_update()
    if download and info["asset"]:
        try:
            info["downloaded_to"] = updates.download_update(info["asset"])
        except Exception as exc:
            info["error"] = str(exc)
    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    elif info["error"] and not info["latest"]:
        print(f"update check failed (offline?): {info['error']}")
    elif info["update"]:
        print(f"new version {info['latest']} available "
              f"(current {info['current']}): {info['url']}")
        if info.get("downloaded_to"):
            print(f"downloaded to {info['downloaded_to']}")
        elif download:
            print("no package for this system in the release; "
                  "open the release page above")
        else:
            print("run with --download to fetch the package for "
                  "this system into Downloads")
    else:
        print(f"already up to date ({info['current']})")
    return 0

def main(argv: list[str] | None = None) -> int:
    argv_list = list(sys.argv[1:] if argv is None else argv)
    lang = _requested_lang(argv_list)
    parser = _build_parser(lang)
    args = parser.parse_args(argv_list)
    if args.lang:
        lang = normalize_lang(args.lang) or lang

    if args.update or args.path == "update":
        return _run_update(lang, as_json=args.json,
                           download=args.download)
    if args.list_rules:
        print(format_rules(lang))
        return 0
    if not args.path:
        parser.error(t(lang, "path_required"))

    try:
        result = scan(args.path)
    except FileNotFoundError as exc:
        print(f"{t(lang, 'error_prefix')}: {exc}", file=sys.stderr)
        return 64

    if args.sarif:
        print(json.dumps(to_sarif(result), indent=2, ensure_ascii=False))
    elif args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(format_report(result, lang))

    if result.max_severity is None:
        return 0
    return EXIT_CODES[result.max_severity]


if __name__ == "__main__":
    raise SystemExit(main())
