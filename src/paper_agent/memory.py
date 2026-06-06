from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class Memory:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.state: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"history": []}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"history": []}

    def save_turn(self, query: str, categories: list[str], result_ids: list[str]) -> None:
        history = self.state.setdefault("history", [])
        history.append({"query": query, "categories": categories, "result_ids": result_ids})
        self.state["history"] = history[-10:]
        self.path.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")

    def last_categories(self) -> list[str]:
        history = self.state.get("history", [])
        if not history:
            return []
        return list(history[-1].get("categories", []))
