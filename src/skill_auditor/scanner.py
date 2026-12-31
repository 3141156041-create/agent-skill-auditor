# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""Walk a skill directory (or single file) and apply the rules."""
from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from pathlib import Path

from .rules import RULES, SEVERITY_ORDER, match_is_negated

TEXT_SUFFIXES = {
    "", ".md", ".markdown", ".txt", ".py", ".sh", ".bash", ".zsh",
    ".js", ".mjs", ".cjs", ".ts", ".tsx", ".json", ".yaml", ".yml",
    ".toml", ".ps1", ".bat", ".cmd", ".rb", ".pl", ".php",
}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".tox"}
MAX_FILE_BYTES = 1_000_000
SNIPPET_LIMIT = 160


@dataclass
class Finding:
    rule_id: str
    rule_name: str
    severity: str
    description: str
    remediation: str
    path: str
    line: int
    snippet: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ScanResult:
    root: str
    files_scanned: int
    findings: list[Finding]

    @property
    def max_severity(self) -> str | None:
        if not self.findings:
            return None
        return max(
            (f.severity for f in self.findings),
            key=lambda s: SEVERITY_ORDER[s],
        )

    def counts(self) -> dict[str, int]:
        result = {level: 0 for level in SEVERITY_ORDER}
        for finding in self.findings:
            result[finding.severity] += 1
        return result

    def to_dict(self) -> dict:
        return {
            "root": self.root,
            "files_scanned": self.files_scanned,
            "max_severity": self.max_severity,
            "counts": self.counts(),
            "findings": [f.to_dict() for f in self.findings],
        }


def _iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            yield Path(dirpath) / name


def _rule_matches(rule, line: str) -> bool:
    """True if any pattern matches without a governing prohibition.

    Negation is checked per match, not per line, so one prohibited
    mention cannot whitewash a second, affirmative instruction.
    """
    for pattern in rule.patterns:
        for match in pattern.finditer(line):
            if rule.respect_negation and match_is_negated(
                line, match.start()
            ):
                continue
            return True
    return False


def scan(root: str | Path) -> ScanResult:
    root_path = Path(root)
    if not root_path.exists():
        raise FileNotFoundError(f"path does not exist: {root}")

    findings: list[Finding] = []
    files_scanned = 0

    for path in _iter_files(root_path):
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            continue
        files_scanned += 1
        display = (
            str(path.relative_to(root_path))
            if root_path.is_dir()
            else path.name
        )
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule in RULES:
                if _rule_matches(rule, line):
                    findings.append(
                        Finding(
                            rule_id=rule.id,
                            rule_name=rule.name,
                            severity=rule.severity,
                            description=rule.description,
                            remediation=rule.remediation,
                            path=display,
                            line=lineno,
                            snippet=line.strip()[:SNIPPET_LIMIT],
                        )
                    )

    findings.sort(
        key=lambda f: (-SEVERITY_ORDER[f.severity], f.path, f.line, f.rule_id)
    )
    return ScanResult(
        root=str(root), files_scanned=files_scanned, findings=findings
    )
