from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .planner import CATEGORY_LABELS


@dataclass
class SearchResult:
    paper: dict[str, Any]
    score: float


class PaperRetriever:
    def __init__(self, paper_path: Path):
        self.paper_path = paper_path
        self.papers: list[dict[str, Any]] = yaml.safe_load(paper_path.read_text(encoding="utf-8"))
        self.documents = [self._paper_to_text(paper) for paper in self.papers]
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), lowercase=True)
        self.matrix = self.vectorizer.fit_transform(self.documents)

    def _paper_to_text(self, paper: dict[str, Any]) -> str:
        fields = [
            paper.get("title", ""),
            paper.get("category", ""),
            CATEGORY_LABELS.get(paper.get("category", ""), ""),
            " ".join(str(keyword) for keyword in paper.get("keywords", [])),
            paper.get("core_idea", ""),
            paper.get("why_read", ""),
            str(paper.get("year", "")),
        ]
        return " ".join(fields).lower()

    def search(self, query: str, categories: list[str] | None = None, top_k: int = 6) -> list[SearchResult]:
        categories = categories or []
        query_vec = self.vectorizer.transform([query.lower()])
        similarities = cosine_similarity(query_vec, self.matrix).ravel()
        query_lower = query.lower()
        results: list[SearchResult] = []
        for idx, paper in enumerate(self.papers):
            score = float(similarities[idx])
            if categories and paper.get("category") in categories:
                score += 0.35
            if categories and paper.get("category") not in categories:
                score -= 0.08
            title_lower = paper.get("title", "").lower()
            keywords_lower = " ".join(str(keyword).lower() for keyword in paper.get("keywords", []))
            for token in query_lower.replace("/", " ").replace("-", " ").split():
                if len(token) >= 3 and (token in title_lower or token in keywords_lower):
                    score += 0.08
            results.append(SearchResult(paper=paper, score=score))
        results.sort(key=lambda result: (result.score, int(result.paper.get("year", 0))), reverse=True)
        return results[:top_k]

    def by_category(self) -> dict[str, list[dict[str, Any]]]:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for paper in self.papers:
            grouped.setdefault(paper.get("category", "unknown"), []).append(paper)
        for values in grouped.values():
            values.sort(key=lambda paper: (int(paper.get("year", 0)), paper.get("title", "")))
        return grouped
