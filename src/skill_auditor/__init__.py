# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""skill_auditor: static safety checks for AI agent skills."""

__version__ = "0.3.0"

from .scanner import Finding, ScanResult, scan  # noqa: E402,F401
