# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""SARIF 2.1.0 output, e.g. for GitHub code scanning.

Reference: https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html
The document contains a single run whose tool driver lists every
detection rule (even when nothing matched) and one result per finding.
"""
from __future__ import annotations

import hashlib

from . import __version__
from .rules import RULES, Rule
from .scanner import Finding, ScanResult

SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
SARIF_VERSION = "2.1.0"
TOOL_NAME = "agent-skill-auditor"
INFORMATION_URI = "https://github.com/3141156041-create/agent-skill-auditor"

# SARIF result levels: "none" | "note" | "warning" | "error".
SEVERITY_TO_SARIF_LEVEL = {
    "critical": "error",
    "high": "error",
    "medium": "warning",
    "low": "note",
}

# GitHub code scanning reads properties["security-severity"] (0.0-10.0)
# to bucket alerts; keep it consistent with the level mapping above.
SEVERITY_TO_SECURITY_SEVERITY = {
    "critical": "9.0",
    "high": "7.0",
    "medium": "4.0",
    "low": "1.0",
}


def _rule_to_sarif(rule: Rule) -> dict:
    return {
        "id": rule.id,
        "name": rule.name,
        "shortDescription": {"text": rule.name},
        "fullDescription": {"text": rule.description},
        "help": {
            "text": f"{rule.description}\n\nFix: {rule.remediation}",
        },
        "defaultConfiguration": {
            "level": SEVERITY_TO_SARIF_LEVEL[rule.severity],
        },
        "properties": {
            "security-severity": SEVERITY_TO_SECURITY_SEVERITY[rule.severity],
            "tags": ["security"],
        },
    }


def _artifact_uri(path: str) -> str:
    """Relative, forward-slash URI for a finding path, as SARIF expects."""
    uri = path.replace("\\", "/")
    while uri.startswith("./"):
        uri = uri[2:]
    return uri.lstrip("/")


def _finding_to_sarif(finding: Finding) -> dict:
    uri = _artifact_uri(finding.path)
    fingerprint = hashlib.sha256(
        f"{finding.rule_id}\0{uri}\0{finding.line}\0{finding.snippet}".encode(
            "utf-8"
        )
    ).hexdigest()
    return {
        "ruleId": finding.rule_id,
        "level": SEVERITY_TO_SARIF_LEVEL[finding.severity],
        "message": {
            "text": (
                f"{finding.rule_name}: {finding.description} "
                f"Fix: {finding.remediation}"
            ),
        },
        "locations": [
            {
                "physicalLocation": {
                    "artifactLocation": {"uri": uri},
                    "region": {
                        "startLine": finding.line,
                        "snippet": {"text": finding.snippet},
                    },
                },
            }
        ],
        "partialFingerprints": {"skillAuditor/v1": fingerprint},
        "properties": {"severity": finding.severity},
    }


def to_sarif(result: ScanResult) -> dict:
    """Build a SARIF 2.1.0 log dict from a scan result."""
    return {
        "$schema": SARIF_SCHEMA,
        "version": SARIF_VERSION,
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": TOOL_NAME,
                        "version": __version__,
                        "informationUri": INFORMATION_URI,
                        "rules": [_rule_to_sarif(rule) for rule in RULES],
                    }
                },
                "results": [
                    _finding_to_sarif(finding) for finding in result.findings
                ],
            }
        ],
    }
