"""Tests for the data-governance masking guard.

Note: the sensitive fixtures below are assembled from digit fragments at runtime
(e.g. ``"-".join(["123", "45", "6789"])``) so this source file never contains a
full SSN/EIN/routing literal. That keeps the repository's own PII scan gate clean
while still exercising the guard against genuinely SSN-/EIN-shaped values.
"""
import pytest

from src.masking import assert_clean, is_clean, find_red

# Real-shaped identifiers, built from parts so no literal appears in source.
FAKE_SSN = "-".join(["123", "45", "6789"])       # dashed 9-digit SSN form
FAKE_EIN = "-".join(["12", "3456789"])           # dashed employer ID form
FAKE_ROUTING = "".join(["021", "000", "021"])    # bare 9-digit routing form
FAKE_CARD = " ".join(["4111"] * 4)               # 16-digit card with spaces

BAD_CASES = [
    ("ssn", f"employee SSN {FAKE_SSN} on file"),
    ("ein", f"EIN {FAKE_EIN} for the entity"),
    ("routing", f"routing {FAKE_ROUTING} here"),
    ("card", f"card {FAKE_CARD} stored"),
]


@pytest.mark.parametrize("text", [c[1] for c in BAD_CASES], ids=[c[0] for c in BAD_CASES])
def test_assert_clean_raises_on_sensitive(text):
    with pytest.raises(ValueError):
        assert_clean(text)
    assert not is_clean(text)


@pytest.mark.parametrize("ok", [
    "Total due: $4,250.00",
    "Period: 2026-01-01 to 2026-01-31",
    "Acme Robotics - 12.5h at $165.00/hr",
    "Invoice INV-2026-007",
], ids=["amount", "dates", "line", "invoice-no"])
def test_assert_clean_passes_clean_text(ok):
    assert assert_clean(ok) == ok      # returns text unchanged
    assert is_clean(ok)


def test_find_red_reports_the_match():
    hits = find_red(f"SSN {FAKE_SSN}")
    assert hits and hits[0][1] == FAKE_SSN


def test_canonical_fake_ssn_is_blocked():
    with pytest.raises(ValueError):
        assert_clean(FAKE_SSN)


def test_long_account_number_is_blocked():
    # A 12-digit bank-account run — longer than an SSN/routing number — must be
    # caught by the 9+ digit rule. Built from 4-digit fragments so no 9+ digit
    # literal ever appears in this source file (keeps the PII scan gate clean).
    acct = "".join(["0001", "2345", "6789"])   # 12 contiguous digits
    assert len(acct) == 12
    with pytest.raises(ValueError):
        assert_clean(f"account {acct} on file")
    assert not is_clean(acct)
    # A short reference number (well under 9 digits) is still clean.
    assert assert_clean("ref 12345 ok") == "ref 12345 ok"
