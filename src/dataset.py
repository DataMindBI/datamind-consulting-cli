"""Shared, side-effect-free loaders for the synthetic consulting dataset.

The CLI cluster (`hours_rollup`, `invoice_draft`, `revenue_export`) all read the
same two files, so the parsing lives here once:

* ``data/clients.yaml``  — consulting client slugs -> display name + bill rate.
* ``data/hours_log.csv`` — the time ledger (one row per logged activity).

Everything is 100% synthetic Northwind demo data. No real client, person, or
figure appears anywhere in this repository.
"""

import csv
from pathlib import Path

import yaml

# Repo-root/data — resolved relative to this file so the CLIs work from any cwd.
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"

_TRUE = {"yes", "y", "true", "x", "1"}


def data_dir(override: str | Path | None = None) -> Path:
    """Return the data directory to read from (override or the packaged default)."""
    return Path(override) if override else DEFAULT_DATA_DIR


def is_billable(value: str) -> bool:
    """Interpret a ledger 'billable' cell as a boolean."""
    return str(value).strip().lower() in _TRUE


def load_clients(data: str | Path | None = None) -> dict[str, dict]:
    """Load ``clients.yaml`` -> ``{slug: {"name": str, "rate": float}}``."""
    path = data_dir(data) / "clients.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    clients: dict[str, dict] = {}
    for slug, cfg in raw.items():
        clients[slug] = {"name": cfg["name"], "rate": float(cfg["rate"])}
    return clients


def load_hours(data: str | Path | None = None) -> list[dict]:
    """Load ``hours_log.csv`` into a list of normalized row dicts.

    Each row: ``date, client, engagement, activity, hours(float),
    billable(bool), invoice(str|"")``.
    """
    path = data_dir(data) / "hours_log.csv"
    rows: list[dict] = []
    with path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append(
                {
                    "date": r["date"].strip(),
                    "client": r["client"].strip(),
                    "engagement": r["engagement"].strip(),
                    "activity": r["activity"].strip(),
                    "hours": float(r["hours"]),
                    "billable": is_billable(r["billable"]),
                    "invoice": r["invoice"].strip(),
                }
            )
    return rows
