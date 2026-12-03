# DataMind Consulting CLI

> Governed, tested Python automation for the consulting back office — hours rollups,
> invoice drafting, and revenue exports, with a data-governance guard baked in.

A small, production-shaped toolkit that takes a time ledger and turns it into the
three things a consulting practice actually needs: **who owes what hours where**, a
**draft invoice** priced at contract rate, and a **clean revenue export**. Every
artifact is derived (never hand-typed), every calculation is unit-tested, and every
generated document passes a masking guard before it is written to disk.

All data in this repository is **100% synthetic** — a fictional "Northwind Property
Group" universe generated with `faker` on a fixed seed. No real client, person, rate,
or figure appears anywhere.

---

## What this shows

- **Tested back-office automation** — pure, deterministic functions with a green
  `pytest` suite; the CLIs are thin wrappers around testable logic.
- **Data governance as a first-class feature** — a standalone masking guard
  (`src/masking.py`) that refuses to emit any text containing an SSN/EIN/routing/card
  pattern. It is wired into the invoice writer, not just documented.
- **Draft-only by design** — the invoice tool writes a local *draft* and stops. It
  never sends, emails, or transmits. That boundary is deliberate.
- **A reproducible reporting pipeline** — a Quarto template renders a draft into a
  polished, self-contained HTML invoice.

## Features

| Tool | What it does |
|------|--------------|
| `src/hours_rollup.py` | Rolls the ledger up by client: total, billable, and *unbilled* hours (billable work with no invoice yet). |
| `src/invoice_draft.py` | Builds a draft invoice from unbilled billable rows for one client in a period, priced at the client's contract rate. Draft-only. |
| `src/revenue_export.py` | Emits a flat `revenue_export.csv`; only invoiced rows are priced, so it never overstates recognized revenue. |
| `src/masking.py` | The governance guard: `assert_clean(text)` raises on any 🔴 pattern. |
| `reports/invoice.qmd` | Quarto template that renders a draft into HTML. |

## Quickstart

```bash
# 1. install (editable) with dev extras
python -m pip install -e ".[dev]"

# 2. see hours rolled up by client (synthetic data ships in data/)
python -m src.hours_rollup

# 3. draft an invoice from unbilled hours — writes to out/ (git-ignored)
python -m src.invoice_draft --client acme-robotics \
    --period-start 2026-01-01 --period-end 2026-01-31

# 4. export the revenue CSV
python -m src.revenue_export --out out/revenue_export.csv
```

Example rollup (from the shipped synthetic ledger):

```
| Client                  | Hours | Billable | Unbilled | Last logged |
|-------------------------|------:|---------:|---------:|-------------|
| Acme Robotics           |  29.5 |       23 |     12.5 | 2026-01-27  |
| Blue Harbor Logistics   |  32.5 |     27.5 |     16.5 | 2026-02-04  |
| Vela Media              |  29.5 |     23.5 |     23.5 | 2026-02-25  |
| Northstar Manufacturing |    26 |     19.5 |     19.5 | 2026-02-25  |
| **Total**               | 117.5 |     93.5 |       72 | 2026-02-25  |
```

Drafting `acme-robotics` for January (the step above) selects its three unbilled
billable rows and prices them at $165/hr → **12.5 h = $2,062.50**.

## Data governance

The headline control is `src/masking.py` — a small, dependency-free module that
encodes one rule: **publish nothing that fails masking.**

```python
from src.masking import assert_clean

assert_clean("Total due: $4,250.00")       # ok - returns the text unchanged
assert_clean("SSN NNN-NN-NNNN on file")    # an SSN-shaped value raises ValueError
```

`RED_PATTERNS` covers dashed and bare SSNs, dashed EINs, any bare run of **9 or more
digits** (routing and longer account numbers), and 13–19 digit card/account runs with
space/dash separators. The patterns intentionally
err toward caution — a few false positives beat one leaked identifier. `assert_clean`
is called inside `invoice_draft` before any draft is written, so a document that would
contain a sensitive value is never produced in the first place. This is the same
governance posture DataMind applies to every client deliverable.

## Testing

```bash
python -m pytest -q
```

The suite covers the rollup totals, invoice rate/line math and selection rules, the
revenue derivation, and the masking guard (including that `assert_clean` blocks a
canonical SSN-shaped value and passes clean text). **The suite is green.**

## Reporting pipeline

`reports/` holds a Quarto invoice template. After drafting an invoice, render it:

```powershell
pwsh reports/render.ps1
```

Rendered `*.html` is git-ignored. See `reports/README.md` for setup.

<!-- SCREENSHOT PLACEHOLDER: add a rendered sample invoice image here, e.g.
     ![Sample rendered invoice](reports/sample-invoice.png) -->

## Data

Synthetic data lives in `data/`:

- `clients.yaml` — consulting clients (slug → display name + bill rate).
- `hours_log.csv` — the time ledger the CLIs read.
- `generate.py` — the fixed-seed generator that produces both files above.

### Regenerate the demo data

Both `clients.yaml` and `hours_log.csv` are produced deterministically by a seeded
`faker` + `random` generator, so a regeneration is byte-identical every time:

```bash
python data/generate.py   # requires the dev extras (installs faker)
```

Everything is fictional. There is zero PII or client data in this repository.

---

*Produced by **DataMind Consulting** — Power BI, ML, and automation. All data shown is
synthetic Northwind demo data.*

---

<sub>Built by **Ronald K. "Kenny" Bush** — Founder & Principal, DataMind Consulting ·
U.S. Navy veteran · Virginia SWaM-certified (#845287) · [datamindbi.com](https://datamindbi.com)</sub>
