"""Draft a consulting invoice from unbilled ledger rows — DRAFT ONLY.

Picks every billable, not-yet-invoiced row for one client inside a period, prices
it at the client's contracted rate (from ``clients.yaml``), and writes a Markdown
invoice *draft* to an output folder.

**Draft-only by design.** This tool never sends, emails, or transmits anything and
never touches an external system. It writes a local draft note and returns a
summary; a human reviews and sends. That boundary is deliberate and load-bearing.

The math lives in the pure ``build_invoice`` function so it can be unit-tested;
``render_invoice_md`` turns the result into a document; the CLI just wires files.
"""

import argparse
import re
from pathlib import Path

from .dataset import load_clients, load_hours
from .masking import assert_clean


def build_invoice(rows: list[dict], slug: str, name: str, rate: float,
                  period_start: str, period_end: str, number: str) -> dict:
    """Select unbilled billable rows for ``slug`` in the period and price them.

    Returns a dict with ``number, client, slug, rate, hours, amount`` and a
    ``line_items`` list of ``{date, activity, hours, amount}``. Raises
    ``ValueError`` if no matching rows exist (nothing to bill).
    """
    line_items = []
    total_hours = 0.0
    for row in rows:
        if (row["client"] == slug and row["billable"] and not row["invoice"]
                and period_start <= row["date"] <= period_end):
            hours = row["hours"]
            total_hours += hours
            line_items.append({
                "date": row["date"],
                "activity": row["activity"],
                "hours": hours,
                "amount": round(hours * rate, 2),
            })
    if not line_items:
        raise ValueError(
            f"No unbilled billable rows for '{slug}' in {period_start}..{period_end}"
        )
    total_hours = round(total_hours, 2)
    return {
        "number": number,
        "client": name,
        "slug": slug,
        "rate": rate,
        "hours": total_hours,
        "amount": round(total_hours * rate, 2),
        "period_start": period_start,
        "period_end": period_end,
        "line_items": line_items,
    }


def render_invoice_md(inv: dict) -> str:
    """Render an invoice dict to a self-contained Markdown draft."""
    head = (
        f"---\n"
        f"type: invoice\n"
        f"number: {inv['number']}\n"
        f"client: {inv['client']}\n"
        f"rate: {inv['rate']}\n"
        f"hours: {inv['hours']}\n"
        f"amount: {inv['amount']}\n"
        f"period-start: {inv['period_start']}\n"
        f"period-end: {inv['period_end']}\n"
        f"status: draft\n"
        f"---\n\n"
    )
    lines = [
        f"# {inv['number']} — {inv['client']}",
        "",
        f"**Bill to:** {inv['client']}  ",
        f"**Period:** {inv['period_start']} to {inv['period_end']}  ",
        f"**Terms:** Net-30  ",
        f"**Remit to:** DataMind Consulting",
        "",
        "## Line items",
        "",
        "| Date | Activity | Hours | Rate | Amount |",
        "|------|----------|------:|-----:|-------:|",
    ]
    for item in inv["line_items"]:
        lines.append(
            f"| {item['date']} | {item['activity']} | {item['hours']:g} | "
            f"{inv['rate']:.2f} | {item['amount']:,.2f} |"
        )
    lines.append(
        f"| **Total** | | **{inv['hours']:g}** | | **{inv['amount']:,.2f}** |"
    )
    lines += [
        "",
        f"### Amount due: **${inv['amount']:,.2f}**",
        "",
        "*Draft — not sent. A human reviews and sends after approval.*",
        "",
    ]
    return head + "\n".join(lines)


def next_number(out_dir: Path, year: int = 2026) -> str:
    """Next sequential ``INV-<year>-NNN`` given existing drafts in ``out_dir``."""
    n = 0
    if out_dir.exists():
        for f in out_dir.glob(f"inv-{year}-*.md"):
            m = re.search(rf"inv-{year}-(\d+)", f.name)
            if m:
                n = max(n, int(m.group(1)))
    return f"INV-{year}-{n + 1:03d}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--client", required=True, help="client slug, e.g. acme-robotics")
    ap.add_argument("--period-start", required=True)
    ap.add_argument("--period-end", required=True)
    ap.add_argument("--data", default=None)
    ap.add_argument("--out", default="out", help="output folder for the draft")
    args = ap.parse_args(argv)

    clients = load_clients(args.data)
    if args.client not in clients:
        raise SystemExit(f"Unknown client '{args.client}'. Known: {', '.join(clients)}")
    rows = load_hours(args.data)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    number = next_number(out_dir)
    client = clients[args.client]

    try:
        inv = build_invoice(rows, args.client, client["name"], client["rate"],
                            args.period_start, args.period_end, number)
    except ValueError as e:
        raise SystemExit(str(e))

    note = out_dir / f"{number.lower()}-{args.client}.md"
    # Governance gate: never write an artifact that fails the masking guard.
    note.write_text(assert_clean(render_invoice_md(inv)), encoding="utf-8")
    print(f"Drafted {inv['number']}: {inv['hours']:g}h = ${inv['amount']:,.2f} -> {note}")
    print("(draft only - nothing was sent)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
