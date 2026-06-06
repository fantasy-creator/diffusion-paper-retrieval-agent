from __future__ import annotations

from typing import Iterable

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .planner import CATEGORY_LABELS, Plan
from .retriever import SearchResult


def reading_hint(plan: Plan) -> str:
    if plan.intent == "roadmap":
        return "Read by year and concept dependency: start with foundations, then move to solver, cache, and distillation papers."
    if plan.intent == "compare":
        return "Compare the roles first: foundations define the generative process, solvers change the sampler, distillation trains a faster student, and cache methods reuse intermediate features."
    if plan.categories:
        labels = ", ".join(plan.category_labels)
        return f"Focused category: {labels}."
    return "Mixed retrieval is used, ranking papers by query relevance across the whole corpus."


def render_results(console: Console, plan: Plan, results: Iterable[SearchResult]) -> None:
    console.print(
        Panel.fit(
            f"[bold]Query[/bold]: {plan.query}\n"
            f"[bold]Intent[/bold]: {plan.intent}\n"
            f"[bold]Router[/bold]: {', '.join(plan.category_labels) if plan.categories else 'mixed corpus'}\n"
            f"[bold]Hint[/bold]: {reading_hint(plan)}",
            title="Diffusion Paper Retrieval Agent",
            border_style="cyan",
        )
    )
    for note in plan.notes:
        console.print(f"[yellow]Note[/yellow]: {note}")
    table = Table(show_lines=True)
    table.add_column("Rank", style="bold", width=5)
    table.add_column("Paper", style="bold cyan", ratio=2)
    table.add_column("Year", width=6)
    table.add_column("Category", ratio=1)
    table.add_column("Core idea / Why read", ratio=3)
    for rank, result in enumerate(results, 1):
        paper = result.paper
        category = CATEGORY_LABELS.get(paper.get("category", ""), paper.get("category", ""))
        summary = f"{paper.get('core_idea', '')}\n[dim]Why read: {paper.get('why_read', '')}[/dim]"
        if paper.get("url"):
            summary += f"\n[dim]{paper.get('url')}[/dim]"
        table.add_row(str(rank), paper.get("title", ""), str(paper.get("year", "")), category, summary)
    console.print(table)
