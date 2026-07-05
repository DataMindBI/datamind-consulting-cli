"""Roll up the consulting hours ledger by client — deterministically.

No LLM, no fabrication: this only sums the rows already in ``hours_log.csv``.
For each client it reports total logged hours, billable hours, and *unbilled*
hours (billable rows that carry no invoice number yet — i.e. money on the table).

Pure functions (``compute_rollups`` / ``rollup_table``) do the math and can be
unit-tested in isolation; the CLI is a thin file-reading wrapper.
"""

import argparse

from .dataset import load_clients, load_hours


def compute_rollups(rows: list[dict], clients: dict[str, dict]) -> dict:
    """Aggregate ledger rows into per-client and grand totals.

    Returns::

        {
          "by_client": {slug: {"hours", "billable", "unbilled", "last"}},
          "hours_total": float, "billable_total": float,
          "unbilled_total": float, "last_logged": str | None,
        }
    """
    by_client = {
        slug: {"hours": 0.0, "billable": 0.0, "unbilled": 0.0, "last": ""}
        for slug in clients
    }
    hours_total = billable_total = unbilled_total = 0.0
    last_logged = ""

    for row in rows:
        slug = row["client"]
        bucket = by_client.get(slug)
        if bucket is None:  # unknown client slug — skip rather than invent one
            continue
        h = row["hours"]
        bucket["hours"] = round(bucket["hours"] + h, 2)
        hours_total += h
        bucket["last"] = max(bucket["last"], row["date"])
        last_logged = max(last_logged, row["date"])
        if row["billable"]:
            bucket["billable"] = round(bucket["billable"] + h, 2)
            billable_total += h
            if not row["invoice"]:
                bucket["unbilled"] = round(bucket["unbilled"] + h, 2)
                unbilled_total += h

    return {
        "by_client": by_client,
        "hours_total": round(hours_total, 2),
        "billable_total": round(billable_total, 2),
        "unbilled_total": round(unbilled_total, 2),
        "last_logged": last_logged or None,
    }


def rollup_table(rollup: dict, clients: dict[str, dict]) -> str:
    """Render the rollup as a GitHub-flavored Markdown table."""
    lines = [
        "| Client | Hours | Billable | Unbilled | Last logged |",
        "|--------|------:|---------:|---------:|-------------|",
    ]
    for slug, bucket in rollup["by_client"].items():
        name = clients[slug]["name"]
        lines.append(
            f"| {name} | {bucket['hours']:g} | {bucket['billable']:g} | "
            f"{bucket['unbilled']:g} | {bucket['last'] or ''} |"
        )
    lines.append(
        f"| **Total** | **{rollup['hours_total']:g}** | "
        f"**{rollup['billable_total']:g}** | **{rollup['unbilled_total']:g}** | "
        f"{rollup['last_logged'] or ''} |"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=None,
                    help="data directory (defaults to packaged synthetic data)")
    args = ap.parse_args(argv)

    clients = load_clients(args.data)
    rows = load_hours(args.data)
    rollup = compute_rollups(rows, clients)

    print("## Hours by Client (synthetic Northwind demo)\n")
    print(rollup_table(rollup, clients))
    print(
        f"\n{rollup['hours_total']:g}h logged | "
        f"{rollup['billable_total']:g}h billable | "
        f"{rollup['unbilled_total']:g}h unbilled | "
        f"last logged {rollup['last_logged']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
