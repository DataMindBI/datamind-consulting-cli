"""Deterministic synthetic-data generator for the DataMind Consulting CLI demo.

Regenerates — from a fixed seed — the two files the CLIs actually consume:

* ``data/clients.yaml``  — four fictional consulting clients + contract rates.
* ``data/hours_log.csv`` — a realistic consulting time ledger for those clients
  across two months: some rows invoiced, some billable-but-unbilled, some
  non-billable internal work.

Everything is 100% synthetic. Because both ``random`` and ``faker`` are seeded
(``SEED``), every run is reproducible: ``python data/generate.py`` always yields
byte-identical files. That is what makes the README's "reproducible faker seeder"
claim literally true — the generator lives here, in the repo.

Usage:
    python data/generate.py
"""

import csv
import random
from datetime import date
from pathlib import Path

from faker import Faker

SEED = 20260705
DATA_DIR = Path(__file__).resolve().parent

# The four fictional clients. Slugs + rates are fixed (the CLIs and README refer
# to them by slug); names are stable Northwind-style inventions. No real entity.
CLIENTS = [
    {"slug": "acme-robotics", "name": "Acme Robotics", "rate": 165.0,
     "engagement": "Power BI Rollout",
     "window": (date(2026, 1, 6), date(2026, 1, 31)), "invoice": "INV-2026-001"},
    {"slug": "blue-harbor", "name": "Blue Harbor Logistics", "rate": 145.0,
     "engagement": "Logistics Analytics",
     "window": (date(2026, 1, 9), date(2026, 2, 5)), "invoice": "INV-2026-002"},
    {"slug": "vela-media", "name": "Vela Media", "rate": 135.0,
     "engagement": "Marketing Data Warehouse",
     "window": (date(2026, 2, 3), date(2026, 2, 26)), "invoice": None},
    {"slug": "northstar-mfg", "name": "Northstar Manufacturing", "rate": 185.0,
     "engagement": "Plant Efficiency Model",
     "window": (date(2026, 2, 4), date(2026, 2, 27)), "invoice": None},
]

# Realistic BI/data-consulting activities per engagement, in natural project
# order (discovery -> build -> review). Each entry is (activity, billable); the
# non-billable internal items (QA, peer review, knowledge transfer) sit at their
# realistic mid/late positions so a chronological slice still contains some.
ACTIVITY_POOL: dict[str, list[tuple[str, bool]]] = {
    "acme-robotics": [
        ("Discovery workshop and data source inventory", True),
        ("Semantic model design and star schema build", True),
        ("Internal QA and documentation", False),
        ("DAX measure library and testing", True),
        ("Executive dashboard build", True),
        ("Row-level security configuration", True),
        ("Team knowledge-transfer session", False),
        ("Stakeholder review and revisions", True),
        ("Incremental refresh configuration", True),
    ],
    "blue-harbor": [
        ("Requirements gathering session", True),
        ("ETL pipeline design for shipment data", True),
        ("Data quality checks and reconciliation", True),
        ("Internal peer review", False),
        ("On-time-delivery KPI modeling", True),
        ("Carrier scorecard report build", True),
        ("Rolling-12 trend measures", True),
        ("Team knowledge-transfer session", False),
        ("Freight cost variance analysis", True),
    ],
    "vela-media": [
        ("Kickoff and access provisioning", True),
        ("Campaign spend ingestion pipeline", True),
        ("Attribution model prototyping", True),
        ("Internal peer review", False),
        ("ROAS dashboard build", True),
        ("Funnel-stage conversion measures", True),
        ("Automated refresh scheduling", True),
        ("Documentation cleanup", False),
    ],
    "northstar-mfg": [
        ("OEE metric discovery and mapping", True),
        ("Downtime data ingestion", True),
        ("Scrap-rate DAX measures", True),
        ("Internal peer review", False),
        ("Shift-level drilldown report", True),
        ("Sensor data integration", True),
        ("Forecasting model calibration", True),
        ("Documentation and handoff prep", False),
    ],
}

HEADER = ["date", "client", "engagement", "activity", "hours", "billable", "invoice"]
HOURS_POOL = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0]


def _unique_sorted_dates(faker: Faker, start: date, end: date, n: int) -> list[date]:
    """Deterministically draw ``n`` distinct dates in [start, end], ascending."""
    picked: set[date] = set()
    while len(picked) < n:
        picked.add(faker.date_between_dates(date_start=start, date_end=end))
    return sorted(picked)


def build_ledger() -> list[dict]:
    """Build the full synthetic ledger deterministically (seeded)."""
    faker = Faker()
    Faker.seed(SEED)
    random.seed(SEED)

    rows: list[dict] = []
    for client in CLIENTS:
        pool = ACTIVITY_POOL[client["slug"]]
        # Take the first n activities in natural project order, then pair them
        # with ascending dates so the ledger reads chronologically.
        n = random.randint(6, 7)
        chosen = pool[:n]
        dates = _unique_sorted_dates(faker, *client["window"], n)

        # Assemble rows (activity order shuffled, dates ascending).
        client_rows = []
        for when, (activity, billable) in zip(dates, chosen):
            client_rows.append({
                "date": when.isoformat(),
                "client": client["slug"],
                "engagement": client["engagement"],
                "activity": activity,
                "hours": random.choice(HOURS_POOL),
                "billable": billable,
                "invoice": "",
            })

        # Invoice the earliest ~half of this client's billable rows (if the
        # client has an invoice assigned). The rest stay billable-but-unbilled.
        if client["invoice"]:
            billable_rows = [r for r in client_rows if r["billable"]]
            for r in billable_rows[: max(1, len(billable_rows) // 2)]:
                r["invoice"] = client["invoice"]

        rows.extend(client_rows)
    return rows


def write_clients() -> None:
    lines = ["# Synthetic consulting clients - Northwind demo",
             "# Generated by data/generate.py (fixed seed) - do not hand-edit."]
    for c in CLIENTS:
        lines.append(f"{c['slug']}:")
        lines.append(f"  name: {c['name']}")
        lines.append(f"  rate: {c['rate']}")
    (DATA_DIR / "clients.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_hours(rows: list[dict]) -> None:
    path = DATA_DIR / "hours_log.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        for r in rows:
            w.writerow([
                r["date"], r["client"], r["engagement"], r["activity"],
                f"{r['hours']:.1f}", "yes" if r["billable"] else "no", r["invoice"],
            ])


def main() -> int:
    rows = build_ledger()
    write_clients()
    write_hours(rows)
    print(f"Wrote {DATA_DIR / 'clients.yaml'} ({len(CLIENTS)} clients)")
    print(f"Wrote {DATA_DIR / 'hours_log.csv'} ({len(rows)} ledger rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
