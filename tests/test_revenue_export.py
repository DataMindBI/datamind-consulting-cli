"""Tests for the revenue export derivation."""
from src.dataset import load_clients, load_hours
from src.revenue_export import build_revenue_rows, HEADER

CLIENTS = {"acme-robotics": {"name": "Acme Robotics", "rate": 165.0}}
ROWS = [
    {"date": "2026-01-06", "client": "acme-robotics", "engagement": "Rollout",
     "activity": "a", "hours": 6.0, "billable": True, "invoice": "INV-2026-001"},
    {"date": "2026-01-20", "client": "acme-robotics", "engagement": "Rollout",
     "activity": "a", "hours": 8.0, "billable": True, "invoice": ""},
    {"date": "2026-01-15", "client": "acme-robotics", "engagement": "Rollout",
     "activity": "a", "hours": 2.0, "billable": False, "invoice": ""},
]


def test_invoiced_row_is_priced_others_blank():
    out = build_revenue_rows(ROWS, CLIENTS)
    invoiced, unbilled, nonbill = out
    assert invoiced["status"] == "invoiced"
    assert invoiced["amount_billed"] == round(6.0 * 165.0, 2)  # 990.0
    assert unbilled["status"] == "billable"
    assert unbilled["amount_billed"] == ""      # not billed until invoiced
    assert nonbill["status"] == "non-billable"


def test_client_slug_maps_to_display_name():
    out = build_revenue_rows(ROWS, CLIENTS)
    assert out[0]["client"] == "Acme Robotics"


def test_header_matches_keys():
    out = build_revenue_rows(ROWS, CLIENTS)
    assert set(out[0].keys()) == set(HEADER)


def test_runs_against_packaged_synthetic_data():
    out = build_revenue_rows(load_hours(), load_clients())
    assert len(out) > 0
    assert all(r["status"] in {"invoiced", "billable", "non-billable"} for r in out)
