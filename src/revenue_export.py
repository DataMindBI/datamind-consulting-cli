"""Export the hours ledger to a flat revenue CSV — a derived, never-hand-edited file.

Each ledger row becomes one output row priced at the client's contracted rate.
``amount_billed`` is only populated once a row carries an invoice number; unbilled
work is left blank so the export never overstates recognized revenue.

``build_revenue_rows`` is pure and unit-tested; the CLI writes the CSV.
"""

import argparse
import csv
from pathlib import Path

from .dataset import load_clients, load_hours

HEADER = ["date", "client", "engagement", "hours", "rate",
          "amount_billed", "amount_collected", "status", "invoice_number"]


def build_revenue_rows(rows: list[dict], clients: dict[str, dict]) -> list[dict]:
    """Turn ledger rows into revenue-export rows (list of dicts keyed by HEADER)."""
    out = []
    for row in rows:
        client = clients.get(row["client"])
        rate = client["rate"] if client else ""
        name = client["name"] if client else row["client"]
        invoiced = bool(row["invoice"])
        billed = round(row["hours"] * rate, 2) if (invoiced and rate != "") else ""
        if invoiced:
            status = "invoiced"
        elif row["billable"]:
            status = "billable"
        else:
            status = "non-billable"
        out.append({
            "date": row["date"],
            "client": name,
            "engagement": row["engagement"],
            "hours": row["hours"],
            "rate": rate,
            "amount_billed": billed,
            "amount_collected": "",
            "status": status,
            "invoice_number": row["invoice"],
        })
    return out


def write_csv(out_rows: list[dict], out_path: Path) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER)
        w.writeheader()
        w.writerows(out_rows)
    return len(out_rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=None)
    ap.add_argument("--out", default="out/revenue_export.csv")
    args = ap.parse_args(argv)

    clients = load_clients(args.data)
    rows = load_hours(args.data)
    out_rows = build_revenue_rows(rows, clients)
    out_path = Path(args.out)
    n = write_csv(out_rows, out_path)
    print(f"wrote {n} rows -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
