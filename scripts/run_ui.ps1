$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")
$env:PYTHONPATH = "src"

python -m paper_agent.web_app --host 0.0.0.0 --port $(if ($env:PORT) { $env:PORT } else { "7860" })
