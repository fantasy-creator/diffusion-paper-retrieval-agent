#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH=src

{
  python -m paper_agent.cli --list-categories
  python -m paper_agent.cli "Recommend foundational papers for one-step diffusion" --top-k 6
  python -m paper_agent.cli "Which diffusion solver papers should I read first" --top-k 8
  python -m paper_agent.cli "Compare DDPM DDIM EDM and DPM-Solver" --top-k 8
  python -m paper_agent.cli "Find papers about diffusion cache methods" --top-k 6
  python -m paper_agent.cli "Build a beginner to advanced reading path for Stable Diffusion foundations" --top-k 8
  python -m paper_agent.cli "Recommend diffusion distillation papers" --top-k 6
  python -m paper_agent.cli "Find related work on DeepCache TeaCache and FasterCache" --top-k 6
  python -m paper_agent.cli "How should I read MeanFlow consistency model and shortcut model papers" --top-k 8
} | tee outputs/demo_transcript.txt
