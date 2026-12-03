# Contributing

Use Python 3.11 or later. Install the package and development dependencies, then run the tests from the repository root.

```sh
python -m pip install -e ".[dev]"
python -m pytest -q
```

Try the three CLI commands with the included fictional data.

```sh
python -m src.hours_rollup
python -m src.invoice_draft --client acme-robotics --period-start 2026-01-01 --period-end 2026-01-31
python -m src.revenue_export --out out/revenue_export.csv
```

Regenerate the fixed-seed fixtures with `python data/generate.py`. Keep sample data synthetic and use the generator for changes to `data/clients.yaml` and `data/hours_log.csv`. Preserve the draft-only invoice workflow and the masking checks in `src/masking.py`.

Follow the [report guide](reports/README.md) for Quarto setup and run `pwsh reports/render.ps1` to render the sample report.
