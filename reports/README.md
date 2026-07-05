# Reports — reproducible invoice rendering with Quarto

This folder turns a synthetic invoice **draft** (produced by
`python -m src.invoice_draft`) into a polished, self-contained HTML invoice using
[Quarto](https://quarto.org). Every figure is rebuilt on each render from the draft
note itself — nothing is hand-typed, so a rendered invoice can never drift from the
numbers the CLI computed.

## What's here

| File | What it is |
|------|-----------|
| `invoice.qmd` | Invoice template. Reads the newest `inv-*.md` draft from `../out/` (or an explicit `INVOICE_NOTE`) and renders it to `theme: none`, `embed-resources: true` HTML. |
| `render.ps1` | One-command renderer for every `.qmd` in this folder. |
| `no-web-font.scss` | Optional SCSS include that disables a theme's web-font fetch, keeping renders fully offline/deterministic. |
| `*.html` | Rendered output — **git-ignored**, regenerate any time. |

## How to render

```powershell
# 1. produce a synthetic draft
python -m src.invoice_draft --client acme-robotics --period-start 2026-01-01 --period-end 2026-01-31

# 2. render the newest draft to HTML
pwsh reports/render.ps1
```

Then open the generated `invoice.html`. To render a specific draft, set
`INVOICE_NOTE` to its path before running.

## One-time setup

- **Quarto** — install from <https://quarto.org> (or use a portable build) and make
  sure `quarto` is on your PATH.
- **Python packages** — `pip install jupyter nbformat nbclient pyyaml`.

## Safety

All inputs are **synthetic Northwind demo data**. Draft invoices pass through the
repository's masking guard (`src/masking.py`) before they are written, so a rendered
report can never contain an SSN/EIN/account-number pattern. Templates only — no real
client, person, or figure appears anywhere in this repository.
