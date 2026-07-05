"""Data-governance guard: refuse to emit text that contains sensitive identifiers.

This is the headline governance control of the toolkit. Any function that produces
a shareable artifact (an invoice draft, an export, a rendered report) can call
``assert_clean(text)`` first; if the text contains a pattern that looks like a
government ID, bank number, or payment card, the call raises ``ValueError`` and the
artifact is never produced. The rule is simple and auditable: *publish nothing that
fails masking.*

The patterns intentionally err toward caution (a few false positives beat one leaked
SSN). They are standalone and have no dependency on any application or data store.

Detected 🔴 patterns:

* **SSN**            — dashed ``NNN-NN-NNNN`` and bare 9-digit forms
* **EIN**            — dashed employer ID ``NN-NNNNNNN``
* **Routing/account**— 9+ contiguous digits (US routing is 9; accounts run longer)
* **Payment card**   — 13-19 digit runs allowing single space/dash separators
"""

import re

# Each entry is (label, compiled-regex). Order is stable for readable error output.
RED_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("SSN (dashed)", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("EIN (dashed)", re.compile(r"\b\d{2}-\d{7}\b")),
    # A bare run of 9+ digits covers an undashed SSN, a US bank routing number,
    # and longer bank account numbers (10-12+ digits) — anything 9 or longer.
    ("SSN/routing/account (9+ digits)", re.compile(r"\b\d{9,}\b")),
    # 13–19 digits with optional single space/dash separators: cards & long accounts.
    ("card/account", re.compile(r"\b\d(?:[ -]?\d){12,18}\b")),
]


def find_red(text: str) -> list[tuple[str, str]]:
    """Return every 🔴 match as ``(label, matched_text)`` (empty list if clean)."""
    hits: list[tuple[str, str]] = []
    for label, pattern in RED_PATTERNS:
        for m in pattern.finditer(text):
            hits.append((label, m.group()))
    return hits


def is_clean(text: str) -> bool:
    """True iff ``text`` contains no 🔴 pattern."""
    return not find_red(text)


def assert_clean(text: str) -> str:
    """Return ``text`` unchanged if clean; raise ``ValueError`` on the first 🔴 hit.

    Designed to sit inline in a pipeline: ``note.write_text(assert_clean(body))``.
    """
    hits = find_red(text)
    if hits:
        label, value = hits[0]
        raise ValueError(
            f"Refusing to emit: possible {label} value {value!r} detected. "
            f"Mask or remove it before publishing."
        )
    return text


if __name__ == "__main__":  # tiny self-check / demo
    # The "bad" sample is assembled from parts so this source file never itself
    # contains a full SSN-shaped literal (the repo's own PII scan gate would flag it).
    bad = "SSN " + "-".join(["123", "45", "6789"]) + " leaked"
    samples = ["Total due: $4,250.00", bad]
    for s in samples:
        try:
            assert_clean(s)
            print(f"CLEAN : {s}")
        except ValueError as e:
            print(f"BLOCK : {e}")
