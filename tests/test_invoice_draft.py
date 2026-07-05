"""Tests for invoice draft selection + rate/line math."""
import pytest

from src.invoice_draft import build_invoice, render_invoice_md, next_number

RATE = 165.0
ROWS = [
    {"date": "2026-01-20", "client": "acme-robotics", "engagement": "e",
     "activity": "Dashboard build", "hours": 8.0, "billable": True, "invoice": ""},
    {"date": "2026-01-22", "client": "acme-robotics", "engagement": "e",
     "activity": "RLS config", "hours": 4.5, "billable": True, "invoice": ""},
    # already invoiced -> excluded
    {"date": "2026-01-06", "client": "acme-robotics", "engagement": "e",
     "activity": "Discovery", "hours": 6.0, "billable": True, "invoice": "INV-2026-001"},
    # non-billable -> excluded
    {"date": "2026-01-15", "client": "acme-robotics", "engagement": "e",
     "activity": "QA", "hours": 2.0, "billable": False, "invoice": ""},
    # different client -> excluded
    {"date": "2026-01-21", "client": "blue-harbor", "engagement": "e",
     "activity": "KPI", "hours": 5.0, "billable": True, "invoice": ""},
    # outside period -> excluded
    {"date": "2026-03-01", "client": "acme-robotics", "engagement": "e",
     "activity": "Later", "hours": 3.0, "billable": True, "invoice": ""},
]


def _inv():
    return build_invoice(ROWS, "acme-robotics", "Acme Robotics", RATE,
                         "2026-01-01", "2026-01-31", "INV-2026-007")


def test_selects_only_unbilled_billable_in_period():
    inv = _inv()
    assert [li["activity"] for li in inv["line_items"]] == ["Dashboard build", "RLS config"]
    assert inv["hours"] == 12.5  # 8.0 + 4.5


def test_line_and_total_amounts():
    inv = _inv()
    assert inv["line_items"][0]["amount"] == round(8.0 * RATE, 2)   # 1320.00
    assert inv["line_items"][1]["amount"] == round(4.5 * RATE, 2)   # 742.50
    assert inv["amount"] == round(12.5 * RATE, 2)                   # 2062.50


def test_raises_when_nothing_to_bill():
    with pytest.raises(ValueError):
        build_invoice(ROWS, "acme-robotics", "Acme Robotics", RATE,
                      "2026-06-01", "2026-06-30", "INV-2026-008")


def test_rendered_markdown_is_a_draft_and_never_sent():
    md = render_invoice_md(_inv())
    assert "status: draft" in md
    assert "Draft — not sent" in md
    assert "2,062.50" in md  # formatted amount due


def test_next_number_increments(tmp_path):
    assert next_number(tmp_path) == "INV-2026-001"
    (tmp_path / "inv-2026-004-acme-robotics.md").write_text("x", encoding="utf-8")
    assert next_number(tmp_path) == "INV-2026-005"
