from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

CATEGORY_ALIASES: dict[str, list[str]] = {
    "foundation": [
        "foundation", "classic", "basic", "intro", "survey", "ddpm", "ddim", "score", "sde",
        "cfg", "classifier-free", "stable", "latent", "ldm", "edm", "rectified", "flow matching",
    ],
    "one_step": [
        "one-step", "one step", "few-step", "few step", "shortcut", "meanflow", "mean flow",
        "consistency model", "lcm", "instaflow",
    ],
    "distillation": [
        "distill", "distillation", "teacher", "student", "dmd", "add", "turbo", "lcm-lora",
        "progressive", "consistency distillation",
    ],
    "solver": [
        "solver", "sampler", "sampling", "schedule", "scheduler", "ode", "sde", "dpm-solver",
        "dpm solver", "pndm", "deis", "unipc",
    ],
    "cache": [
        "cache", "caching", "reuse", "forecast", "forecasting", "deepcache", "teacache", "fastercache",
        "feature reuse", "token cache", "block cache",
    ],
}

CATEGORY_LABELS = {
    "foundation": "Diffusion Foundations",
    "one_step": "One-step / Few-step Diffusion",
    "distillation": "Diffusion Distillation",
    "solver": "Diffusion Solver / Scheduler",
    "cache": "Diffusion Cache / Reuse",
}


@dataclass
class Plan:
    query: str
    categories: list[str] = field(default_factory=list)
    intent: str = "search"
    top_k: int = 6
    notes: list[str] = field(default_factory=list)

    @property
    def category_labels(self) -> list[str]:
        return [CATEGORY_LABELS.get(c, c) for c in self.categories]


def detect_categories(query: str) -> list[str]:
    query_lower = query.lower()
    scores: dict[str, int] = {}
    for category, aliases in CATEGORY_ALIASES.items():
        score = sum(1 for alias in aliases if alias.lower() in query_lower)
        if score:
            scores[category] = score
    return [category for category, _ in sorted(scores.items(), key=lambda item: (-item[1], item[0]))]


def detect_intent(query: str) -> str:
    query_lower = query.lower()
    if any(token in query_lower for token in ["compare", "vs", "versus", "difference", "relationship"]):
        return "compare"
    if any(token in query_lower for token in ["roadmap", "timeline", "order", "reading path", "how to read"]):
        return "roadmap"
    if any(token in query_lower for token in ["more", "another", "recommend more", "next"]):
        return "follow_up"
    return "search"


def make_plan(query: str, memory_categories: Iterable[str] | None = None, top_k: int = 6) -> Plan:
    categories = detect_categories(query)
    intent = detect_intent(query)
    notes: list[str] = []
    if intent == "follow_up" and not categories and memory_categories:
        categories = list(memory_categories)
        notes.append("Using the previous query category as short-term context.")
    if not categories:
        notes.append("No single category was selected, so the full corpus is searched.")
    if intent == "roadmap":
        top_k = max(top_k, 8)
    return Plan(query=query, categories=categories, intent=intent, top_k=top_k, notes=notes)
