# datamind-consulting-cli — Agent Context

**Purpose:** PUBLIC portfolio: Python CLI turning a time ledger into hours rollups, draft invoices, and revenue CSV, headlined by a PII masking guard (`src/masking.py`). 100% synthetic seeded data.
**Stack:** Python >=3.11, setuptools, pyyaml; pytest + faker dev extras; Quarto report template; gitleaks CI. MIT.
**Privacy:** PUBLIC-professional. Synthetic only — keep it that way.

## Commands
- `python -m pip install -e ".[dev]"` · `python -m pytest -q` · `python data/generate.py`
- `python -m src.hours_rollup` · `python -m src.invoice_draft --client acme-robotics --period-start 2026-01-01 --period-end 2026-01-31` · `python -m src.revenue_export --out out/revenue_export.csv`
- `pwsh reports/render.ps1` (needs Quarto)

## Do not touch
- `data/clients.yaml`, `data/hours_log.csv` — deterministic fixed-seed outputs of generate.py
- Invoice tool is draft-only (never sends); masking `assert_clean` blocks SSN/EIN/routing/card — preserve both boundaries

Vault MOC: `Knowledge\vault-command-center\40-projects\datamind-consulting-cli.md` (Phase 5)
