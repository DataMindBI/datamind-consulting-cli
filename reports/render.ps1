# Render every Quarto report in this folder to self-contained HTML.
# Usage:  pwsh reports/render.ps1
# Prereqs (one-time):
#   - Quarto (https://quarto.org) on PATH, or a portable build.
#   - A Python with: pip install jupyter nbformat nbclient pyyaml
$ErrorActionPreference = "Stop"

# Prefer a portable Quarto if present; otherwise rely on `quarto` being on PATH.
$portable = Join-Path $env:LOCALAPPDATA "Quarto\bin\quarto.cmd"
$quarto = if (Test-Path $portable) { $portable } else { "quarto" }

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Get-ChildItem $here -Filter *.qmd | ForEach-Object {
    Write-Host "Rendering $($_.Name) ..." -ForegroundColor Cyan
    & $quarto render $_.FullName --to html
}
Write-Host "Done. Open the .html file(s) in this folder." -ForegroundColor Green
