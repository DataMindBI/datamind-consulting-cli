"""Tests for the hours rollup math."""
from src.dataset import load_clients, load_hours
from src.hours_rollup import compute_rollups, rollup_table

CLIENTS = {
    "acme-robotics": {"name": "Acme Robotics", "rate": 165.0},
    "blue-harbor": {"name": "Blue Harbor Logistics", "rate": 145.0},
}


def _rows():
    return [
        # acme: 10 billable (6 invoiced + 4 unbilled) + 2 non-billable
        {"date": "2026-01-06", "client": "acme-robotics", "engagement": "e",
         "activity": "a", "hours": 6.0, "billable": True, "invoice": "INV-2026-001"},
        {"date": "2026-01-20", "client": "acme-robotics", "engagement": "e",
         "activity": "a", "hours": 4.0, "billable": True, "invoice": ""},
        {"date": "2026-01-15", "client": "acme-robotics", "engagement": "e",
         "activity": "a", "hours": 2.0, "billable": False, "invoice": ""},
        # blue-harbor: 5 billable, all unbilled
        {"date": "2026-01-21", "client": "blue-harbor", "engagement": "e",
         "activity": "a", "hours": 5.0, "billable": True, "invoice": ""},
    ]


def test_totals():
    r = compute_rollups(_rows(), CLIENTS)
    assert r["hours_total"] == 17.0        # 6 + 4 + 2 + 5
    assert r["billable_total"] == 15.0     # 6 + 4 + 5
    assert r["unbilled_total"] == 9.0      # 4 + 5 (invoiced 6 excluded)
    assert r["last_logged"] == "2026-01-21"


def test_per_client_buckets():
    r = compute_rollups(_rows(), CLIENTS)["by_client"]
    assert r["acme-robotics"] == {
        "hours": 12.0, "billable": 10.0, "unbilled": 4.0, "last": "2026-01-20"}
    assert r["blue-harbor"]["unbilled"] == 5.0


def test_unknown_client_slug_is_ignored():
    rows = _rows() + [{"date": "2026-01-01", "client": "ghost", "engagement": "e",
                       "activity": "a", "hours": 99.0, "billable": True, "invoice": ""}]
    r = compute_rollups(rows, CLIENTS)
    assert r["hours_total"] == 17.0  # the 99h phantom client is not summed


def test_table_has_total_row():
    table = rollup_table(compute_rollups(_rows(), CLIENTS), CLIENTS)
    assert "**Total**" in table
    assert "Acme Robotics" in table


def test_runs_against_packaged_synthetic_data():
    clients = load_clients()
    rollup = compute_rollups(load_hours(), clients)
    # Sanity: the shipped ledger has billable work and some of it is unbilled.
    assert rollup["hours_total"] > 0
    assert 0 < rollup["unbilled_total"] <= rollup["billable_total"]
