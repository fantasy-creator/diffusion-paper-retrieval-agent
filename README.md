# Diffusion Paper Retrieval Agent

A lightweight research assistant for navigating diffusion-model papers. The agent routes natural-language queries to diffusion subareas, retrieves papers from a local metadata corpus, and returns ranked papers with categories, core ideas, reading reasons, and direct paper links.

This project is designed as a compact Agent/RAG prototype: it does not train models, does not require a GPU, and does not call any external LLM API at runtime.

## Web Link

After starting the web server, open:

[http://127.0.0.1:7860](http://127.0.0.1:7860)

If the server runs on a remote machine, forward the port first:

```bash
ssh -L 7860:127.0.0.1:7860 user@remote-host
```

Then open the same local link in your browser.

## Features

- Planner: detects user intent such as search, comparison, reading roadmap, or follow-up.
- Category router: routes queries to foundations, one-step/few-step methods, distillation, solvers, or cache/reuse.
- Retriever: ranks papers with TF-IDF plus category and keyword boosts.
- Memory: stores recent query context for follow-up requests.
- Summarizer: formats results with title, year, category, core idea, why-read note, and URL.
- Web UI: browser-based search page with clickable paper links.

## Corpus

`data/papers.yaml` contains 1000 diffusion-paper metadata records. The corpus covers:

- Diffusion foundations: DDPM, DDIM, Score SDE, CFG, Latent Diffusion, Stable Diffusion, EDM, Rectified Flow, Flow Matching, DiT.
- One-step and few-step diffusion: Consistency Models, Latent Consistency Models, InstaFlow, Shortcut Models, MeanFlow, fast flow matching.
- Diffusion distillation: Progressive Distillation, Consistency Distillation, ADD, DMD, SDXL Turbo, LCM-LoRA.
- Diffusion solvers and schedulers: PNDM, DPM-Solver, DPM-Solver++, DEIS, UniPC, EDM sampler, adaptive schedules.
- Diffusion cache and reuse: DeepCache, TeaCache, FasterCache, token/layer/block caching, feature reuse, video diffusion cache.

Each record stores `title`, `year`, `category`, `keywords`, `core_idea`, `why_read`, `url`, `arxiv_id`, and `id` when available.

## Install

Python 3.10 or newer is recommended.

```bash
git clone <your-repo-url>
cd diffusion-paper-retrieval-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
git clone <your-repo-url>
cd diffusion-paper-retrieval-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Command Line Usage

```bash
PYTHONPATH=src python -m paper_agent.cli --list-categories
PYTHONPATH=src python -m paper_agent.cli "Recommend foundational papers for one-step diffusion"
PYTHONPATH=src python -m paper_agent.cli "Which diffusion solver papers should I read first" --top-k 8
PYTHONPATH=src python -m paper_agent.cli "Compare DDPM DDIM EDM and DPM-Solver"
PYTHONPATH=src python -m paper_agent.cli "Find papers about diffusion cache methods"
PYTHONPATH=src python -m paper_agent.cli --self-test --top-k 5
```

On Windows PowerShell, use:

```powershell
$env:PYTHONPATH="src"
python -m paper_agent.cli "Recommend diffusion distillation papers"
```

## Web UI Usage

Start the local web UI:

```bash
bash scripts/run_ui.sh
```

Or on Windows PowerShell:

```powershell
.\scripts\run_ui.ps1
```

Then open [http://127.0.0.1:7860](http://127.0.0.1:7860). Paper titles in the result list are clickable and open the original paper page in a new browser tab.

## Demo

Run the canned demo queries:

```bash
bash scripts/run_demo.sh
```

Or on Windows PowerShell:

```powershell
.\scripts\run_demo.ps1
```

The generated transcript is written to `outputs/demo_transcript.txt`.

## Project Structure

```text
diffusion-paper-retrieval-agent/
  data/papers.yaml
  outputs/demo_transcript.txt
  scripts/run_demo.sh
  scripts/run_demo.ps1
  scripts/run_ui.sh
  scripts/run_ui.ps1
  src/paper_agent/
    cli.py
    memory.py
    planner.py
    retriever.py
    summarizer.py
    web_app.py
  pyproject.toml
  requirements.txt
  README.md
```

## Notes

The corpus is a curated metadata collection for retrieval and learning-roadmap support. It is not a substitute for reading the original papers. The agent intentionally keeps retrieval local and transparent to reduce hallucination risk.
