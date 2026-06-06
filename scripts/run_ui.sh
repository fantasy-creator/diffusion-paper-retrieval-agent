#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH=src

python -m paper_agent.web_app --host 0.0.0.0 --port "${PORT:-7860}"
