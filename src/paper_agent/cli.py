from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .memory import Memory
from .planner import CATEGORY_LABELS, make_plan
from .retriever import PaperRetriever
from .summarizer import render_results

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PAPER_PATH = ROOT / "data" / "papers.yaml"
DEFAULT_MEMORY_PATH = ROOT / "outputs" / "memory.json"

EXAMPLE_QUERIES = [
    "Recommend foundational papers for one-step diffusion",
    "Which diffusion solver papers should I read first",
    "Compare DDPM DDIM EDM and DPM-Solver",
    "Find papers about diffusion cache methods",
    "Build a beginner to advanced reading path for Stable Diffusion foundations",
    "Recommend diffusion distillation papers",
    "Find related work on DeepCache TeaCache and FasterCache",
    "How should I read MeanFlow consistency model and shortcut model papers",
]


def list_categories(console: Console, retriever: PaperRetriever) -> None:
    grouped = retriever.by_category()
    table = Table(title="Paper Corpus Categories")
    table.add_column("Category")
    table.add_column("Label")
    table.add_column("Count", justify="right")
    for category, label in CATEGORY_LABELS.items():
        table.add_row(category, label, str(len(grouped.get(category, []))))
    console.print(table)


def run_query(query: str, top_k: int, paper_path: Path, memory_path: Path, save_memory: bool = True) -> list[str]:
    console = Console()
    retriever = PaperRetriever(paper_path)
    memory = Memory(memory_path)
    plan = make_plan(query, memory_categories=memory.last_categories(), top_k=top_k)
    results = retriever.search(query, categories=plan.categories, top_k=plan.top_k)
    render_results(console, plan, results)
    result_ids = [result.paper.get("id", "") for result in results]
    if save_memory:
        memory.save_turn(query=query, categories=plan.categories, result_ids=result_ids)
    return result_ids


def self_test(paper_path: Path, memory_path: Path, top_k: int) -> None:
    console = Console()
    console.rule("Self Test")
    for query in EXAMPLE_QUERIES:
        run_query(query, top_k=top_k, paper_path=paper_path, memory_path=memory_path, save_memory=False)
    console.print("[bold green]Self-test finished.[/bold green]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Diffusion Paper Retrieval Agent")
    parser.add_argument("query", nargs="*", help="Natural-language paper search query")
    parser.add_argument("--top-k", type=int, default=6, help="Number of papers to return")
    parser.add_argument("--paper-path", type=Path, default=DEFAULT_PAPER_PATH)
    parser.add_argument("--memory-path", type=Path, default=DEFAULT_MEMORY_PATH)
    parser.add_argument("--list-categories", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    console = Console()
    retriever = PaperRetriever(args.paper_path)
    if args.list_categories:
        list_categories(console, retriever)
        return
    if args.self_test:
        self_test(args.paper_path, args.memory_path, args.top_k)
        return
    query = " ".join(args.query).strip()
    if not query:
        console.print("Please provide a query, or run with --self-test.")
        return
    plan = make_plan(query, memory_categories=Memory(args.memory_path).last_categories(), top_k=args.top_k)
    results = retriever.search(query, categories=plan.categories, top_k=plan.top_k)
    render_results(console, plan, results)
    Memory(args.memory_path).save_turn(query=query, categories=plan.categories, result_ids=[result.paper.get("id", "") for result in results])


if __name__ == "__main__":
    main()
