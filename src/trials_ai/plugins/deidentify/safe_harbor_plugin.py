from __future__ import annotations

import re

from trials_ai.plugins.base import DeidentifyPlugin
from trials_ai.plugins.registry import register_plugin


# A subset of HIPAA Safe Harbor identifiers. Not exhaustive — verify your
# de-identification with your IRB / privacy officer before any export.
_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("EMAIL",      re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("PHONE_IN",   re.compile(r"\+?91[\- ]?\d{10}")),
    ("PHONE_US",   re.compile(r"\(?\d{3}\)?[\- .]?\d{3}[\- .]?\d{4}")),
    ("AADHAAR",    re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")),
    ("PAN",        re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")),
    ("SSN",        re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("MRN",        re.compile(r"\bMRN[-: ]?\d{4,}\b", re.IGNORECASE)),
    ("DOB",        re.compile(r"\b(0?[1-9]|[12]\d|3[01])[/-](0?[1-9]|1[0-2])[/-](19|20)\d{2}\b")),
    ("ZIP_US",     re.compile(r"\b\d{5}(?:-\d{4})?\b")),
    ("IP_ADDRESS", re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")),
    ("URL",        re.compile(r"https?://\S+")),
]


class SafeHarborDeidentifyPlugin(DeidentifyPlugin):
    """Best-effort HIPAA Safe Harbor-style redaction of free text.

    Replaces matches with `[REDACTED:<kind>]`. This is a heuristic and does
    NOT replace formal de-identification review."""

    name = "safe_harbor"

    def redact_text(self, text: str) -> str:
        if not text:
            return text
        for kind, pat in _PATTERNS:
            text = pat.sub(f"[REDACTED:{kind}]", text)
        return text


register_plugin("deidentify", "safe_harbor", SafeHarborDeidentifyPlugin)
