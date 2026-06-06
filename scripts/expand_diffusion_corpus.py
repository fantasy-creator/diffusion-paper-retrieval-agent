from __future__ import annotations

import json
import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TARGET_SIZE = 1000
CJK_PATTERN = re.compile(r"[\u4e00-\u9fff\u3001\uff0c\uff1a\uff1b]+")


def normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def extract_arxiv_id(item: dict) -> str:
    for key in ["arxiv_id", "source_ids"]:
        value = item.get(key)
        if isinstance(value, str) and re.match(r"^\d{4}\.\d{4,5}", value):
            return value
        if isinstance(value, list):
            for candidate in value:
                if isinstance(candidate, str) and re.match(r"^\d{4}\.\d{4,5}", candidate):
                    return candidate
    urls = []
    for key in ["url", "pdf_url", "hf_url"]:
        if item.get(key):
            urls.append(str(item[key]))
    urls.extend(str(url) for url in item.get("urls", []) if url)
    for url in urls:
        match = re.search(r"(\d{4}\.\d{4,5})(?:v\d+)?", url)
        if match:
            return match.group(1)
    return ""


def as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str):
        if ";" in value:
            return [v.strip() for v in value.split(";") if v.strip()]
        if "," in value:
            return [v.strip() for v in value.split(",") if v.strip()]
        return [value.strip()] if value.strip() else []
    return [str(value).strip()]


def remove_cjk(text: str) -> str:
    return re.sub(r"\s+", " ", CJK_PATTERN.sub(" ", text)).strip()


def infer_category(item: dict) -> str:
    text = " ".join(
        [
            str(item.get("title", "")),
            str(item.get("summary", "")),
            str(item.get("abstract", ""))[:500],
            str(item.get("category", "")),
            str(item.get("category_zh", "")),
            " ".join(as_list(item.get("tags"))),
            " ".join(as_list(item.get("keywords"))),
        ]
    ).lower()
    if any(k in text for k in ["cache", "caching", "reuse", "forecast", "teacache", "deepcache", "fastercache", "feature caching"]):
        return "cache"
    if any(k in text for k in ["solver", "scheduler", "sampling", "sampler", "dpm-solver", "unipc", "pndm", "deis", "ode", "sde"]):
        return "solver"
    if any(k in text for k in ["distill", "distillation", "teacher", "student", "dmd", "adversarial diffusion", "turbo", "lora"]):
        return "distillation"
    if any(k in text for k in ["one-step", "one step", "few-step", "few step", "shortcut", "meanflow", "mean flow", "consistency", "flow-map", "flow map"]):
        return "one_step"
    return "foundation"


def convert_landscape_item(item: dict) -> dict:
    title = str(item.get("title", "")).strip()
    year = item.get("year") or ""
    try:
        year = int(str(year)[:4])
    except ValueError:
        year = 0
    tags = as_list(item.get("tags"))
    keywords = [remove_cjk(keyword) for keyword in as_list(item.get("keywords")) + tags]
    keywords = [keyword for keyword in keywords if keyword]
    category = infer_category(item)
    summary = str(item.get("summary") or "").strip()
    abstract = str(item.get("abstract") or "").strip()
    core = remove_cjk(summary or abstract[:260]) or "Metadata comes from a diffusion landscape index; read the paper for experimental details."
    if len(core) > 280:
        core = core[:277] + "..."
    url = str(item.get("url") or "").strip()
    if not url and item.get("urls"):
        url = str(item["urls"][0])
    venue = str(item.get("venue") or "").strip()
    source = str(item.get("source") or "").strip()
    source_category = remove_cjk(str(item.get("category_zh") or "").strip())
    score = item.get("curator_score") or item.get("opportunity_score") or item.get("student_fit_score") or ""
    why_parts = []
    if source_category:
        why_parts.append(f"source category: {source_category}")
    if venue:
        why_parts.append(f"venue/source: {venue}")
    if score != "":
        why_parts.append(f"curator/opportunity score: {score}")
    why = "; ".join(why_parts) or "Imported from the Efficient Diffusion landscape candidate set; useful as extended reading."
    return {
        "title": title,
        "year": year,
        "category": category,
        "keywords": list(dict.fromkeys([k for k in keywords + [category, source_category, venue] if k])),
        "core_idea": core,
        "why_read": why,
        "url": url,
        "arxiv_id": extract_arxiv_id(item),
        "venue": venue,
        "source": source,
    }


def main() -> None:
    existing = yaml.safe_load((DATA / "papers.yaml").read_text(encoding="utf-8"))
    curated = json.loads((DATA / "landscape_papers_curated.json").read_text(encoding="utf-8"))
    all_items = json.loads((DATA / "landscape_papers_all.json").read_text(encoding="utf-8"))

    result: list[dict] = []
    seen: set[str] = set()

    def add(paper: dict) -> None:
        title = str(paper.get("title", "")).strip()
        key = normalize_title(title)
        if not key or key in seen or len(result) >= TARGET_SIZE:
            return
        seen.add(key)
        result.append(paper)

    for paper in existing:
        add(dict(paper))
    for item in curated:
        add(convert_landscape_item(item))
    ranked_all = sorted(
        all_items,
        key=lambda item: (
            int(item.get("curator_score") or 0),
            int(item.get("opportunity_score") or 0),
            int(item.get("student_fit_score") or 0),
            int(item.get("year") or 0),
        ),
        reverse=True,
    )
    for item in ranked_all:
        add(convert_landscape_item(item))

    for idx, paper in enumerate(result, 1):
        paper["id"] = f"P{idx:04d}"

    (DATA / "papers_73_backup.yaml").write_text(yaml.safe_dump(existing, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    (DATA / "papers.yaml").write_text(yaml.safe_dump(result, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(f"expanded papers: {len(result)}")
    counts: dict[str, int] = {}
    for paper in result:
        counts[paper["category"]] = counts.get(paper["category"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
