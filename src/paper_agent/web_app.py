from __future__ import annotations

import json
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from paper_agent.memory import Memory
from paper_agent.planner import CATEGORY_LABELS, make_plan
from paper_agent.retriever import PaperRetriever


ROOT = Path(__file__).resolve().parents[2]
PAPER_PATH = ROOT / "data" / "papers.yaml"
MEMORY_PATH = ROOT / "outputs" / "web_memory.json"

RETRIEVER = PaperRetriever(PAPER_PATH)
MEMORY = Memory(MEMORY_PATH)

HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Diffusion Paper Retrieval Agent</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --panel: #ffffff;
      --text: #18202a;
      --muted: #5e6a78;
      --line: #d8dee7;
      --accent: #0f766e;
      --accent-dark: #115e59;
      --chip: #e8f4f2;
      --warn: #fff7ed;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
      line-height: 1.5;
    }
    header {
      border-bottom: 1px solid var(--line);
      background: #fff;
    }
    .wrap {
      width: min(1120px, calc(100vw - 32px));
      margin: 0 auto;
    }
    .top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 18px 0;
    }
    h1 {
      font-size: 22px;
      margin: 0;
      font-weight: 700;
      letter-spacing: 0;
    }
    .sub {
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 14px;
    }
    main {
      display: grid;
      grid-template-columns: 340px 1fr;
      gap: 18px;
      padding: 20px 0 32px;
    }
    .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }
    label {
      display: block;
      font-size: 13px;
      font-weight: 650;
      margin-bottom: 8px;
    }
    textarea {
      width: 100%;
      min-height: 112px;
      resize: vertical;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 10px 12px;
      font: inherit;
      background: #fff;
    }
    select, input {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 9px 10px;
      font: inherit;
      background: #fff;
    }
    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-top: 12px;
    }
    button {
      width: 100%;
      margin-top: 14px;
      border: 0;
      border-radius: 6px;
      background: var(--accent);
      color: white;
      font-weight: 700;
      padding: 11px 12px;
      cursor: pointer;
    }
    button:hover { background: var(--accent-dark); }
    button:disabled { opacity: .6; cursor: progress; }
    .examples {
      margin-top: 18px;
    }
    .examples h2, .results h2 {
      font-size: 15px;
      margin: 0 0 10px;
    }
    .example {
      display: block;
      width: 100%;
      text-align: left;
      margin: 8px 0 0;
      padding: 8px 10px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #fff;
      color: var(--text);
      font-weight: 500;
    }
    .meta {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 12px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      min-height: 28px;
      padding: 4px 9px;
      border-radius: 999px;
      background: var(--chip);
      color: var(--accent-dark);
      font-size: 13px;
      font-weight: 650;
    }
    .notice {
      border: 1px solid #fed7aa;
      background: var(--warn);
      color: #9a3412;
      border-radius: 6px;
      padding: 10px 12px;
      font-size: 14px;
      margin-bottom: 12px;
    }
    .paper {
      padding: 14px 0;
      border-top: 1px solid var(--line);
    }
    .paper:first-of-type { border-top: 0; }
    .paper-title {
      display: flex;
      gap: 8px;
      align-items: baseline;
      justify-content: space-between;
      font-weight: 750;
      font-size: 16px;
    }
    .paper-title a {
      color: var(--accent-dark);
      text-decoration: none;
    }
    .paper-title a:hover { text-decoration: underline; }
    .year {
      color: var(--muted);
      font-size: 13px;
      white-space: nowrap;
      font-weight: 650;
    }
    .category {
      margin-top: 6px;
      color: var(--accent-dark);
      font-size: 13px;
      font-weight: 700;
    }
    .paper p {
      margin: 8px 0 0;
      color: #273241;
    }
    .why {
      color: var(--muted);
      font-size: 14px;
    }
    .empty {
      color: var(--muted);
      padding: 36px 0;
      text-align: center;
    }
    footer {
      color: var(--muted);
      font-size: 13px;
      padding: 10px 0 22px;
    }
    @media (max-width: 820px) {
      main { grid-template-columns: 1fr; }
      .top { align-items: flex-start; flex-direction: column; }
    }
  </style>
</head>
<body>
  <header>
    <div class="wrap top">
      <div>
        <h1>Diffusion Paper Retrieval Agent</h1>
        <p class="sub">Search diffusion papers across foundations, one-step methods, distillation, solvers, and cache/reuse.</p>
      </div>
      <span class="chip">__PAPER_COUNT__ papers</span>
    </div>
  </header>
  <main class="wrap">
    <section class="panel">
      <label for="query">Query</label>
      <textarea id="query">Recommend foundational papers for one-step diffusion</textarea>
      <div class="row">
        <div>
          <label for="topk">Results</label>
          <input id="topk" type="number" min="3" max="12" value="6" />
        </div>
        <div>
          <label for="category">Category Filter</label>
          <select id="category">
            <option value="">Auto route</option>
            <option value="foundation">Foundations</option>
            <option value="one_step">One-step</option>
            <option value="distillation">Distillation</option>
            <option value="solver">Solver</option>
            <option value="cache">Cache</option>
          </select>
        </div>
      </div>
      <button id="search">Search Papers</button>
      <div class="examples">
        <h2>Example Queries</h2>
        <button class="example">Which diffusion solver papers should I read first</button>
        <button class="example">Compare DDPM DDIM EDM and DPM-Solver</button>
        <button class="example">Find papers about diffusion cache methods</button>
        <button class="example">Recommend diffusion distillation papers</button>
        <button class="example">How should I read MeanFlow consistency model and shortcut model papers</button>
      </div>
    </section>
    <section class="panel results">
      <h2>Results</h2>
      <div id="status" class="empty">Click "Search Papers" to start.</div>
      <div id="content"></div>
    </section>
  </main>
  <footer class="wrap">Local retrieval only. No model training, no external API call.</footer>
  <script>
    const queryEl = document.getElementById("query");
    const topkEl = document.getElementById("topk");
    const categoryEl = document.getElementById("category");
    const button = document.getElementById("search");
    const statusEl = document.getElementById("status");
    const contentEl = document.getElementById("content");

    function escapeHtml(text) {
      return String(text ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
      }[c]));
    }

    function paperUrl(paper) {
      return paper.url || (paper.arxiv_id ? `https://arxiv.org/abs/${paper.arxiv_id}` : "");
    }

    async function search() {
      const query = queryEl.value.trim();
      if (!query) return;
      button.disabled = true;
      statusEl.textContent = "Searching...";
      statusEl.className = "empty";
      contentEl.innerHTML = "";
      const params = new URLSearchParams({
        q: query,
        top_k: topkEl.value || "6",
        category: categoryEl.value || ""
      });
      try {
        const apiBase = window.location.protocol === "file:" ? "http://127.0.0.1:7860" : window.location.origin;
        const response = await fetch(`${apiBase}/api/search?${params.toString()}`, {
          method: "GET",
          headers: { "Accept": "application/json" },
          cache: "no-store"
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "request failed");
        const categories = data.plan.category_labels.length ? data.plan.category_labels : ["mixed corpus"];
        statusEl.className = "";
        statusEl.innerHTML = `
          <div class="meta">
            <span class="chip">Intent: ${escapeHtml(data.plan.intent)}</span>
            ${categories.map(c => `<span class="chip">${escapeHtml(c)}</span>`).join("")}
          </div>
          ${data.plan.notes.map(n => `<div class="notice">${escapeHtml(n)}</div>`).join("")}
        `;
        contentEl.innerHTML = data.results.map((item, idx) => {
          const p = item.paper;
          const url = paperUrl(p);
          const title = url
            ? `<a href="${escapeHtml(url)}" target="_blank" rel="noreferrer">${escapeHtml(p.title)}</a>`
            : escapeHtml(p.title);
          return `
            <article class="paper">
              <div class="paper-title"><span>${idx + 1}. ${title}</span><span class="year">${escapeHtml(p.year)}</span></div>
              <div class="category">${escapeHtml(p.category_label)} · score ${item.score.toFixed(3)}</div>
              <p>${escapeHtml(p.core_idea)}</p>
              <p class="why">Why read: ${escapeHtml(p.why_read)}</p>
            </article>
          `;
        }).join("");
      } catch (err) {
        statusEl.className = "notice";
        statusEl.textContent = `Search failed: ${err.message}. If you are accessing a remote server through a local browser, run ssh -L 7860:127.0.0.1:7860 10.154.32.185, then open http://127.0.0.1:7860.`;
      } finally {
        button.disabled = false;
      }
    }

    button.addEventListener("click", search);
    queryEl.addEventListener("keydown", event => {
      if ((event.ctrlKey || event.metaKey) && event.key === "Enter") search();
    });
    for (const el of document.querySelectorAll(".example")) {
      el.addEventListener("click", () => {
        queryEl.value = el.textContent;
        categoryEl.value = "";
        search();
      });
    }
  </script>
</body>
</html>
"""


def make_payload(query: str, top_k: int, forced_category: str = "") -> dict:
    plan = make_plan(query, memory_categories=MEMORY.last_categories(), top_k=top_k)
    if forced_category:
        plan.categories = [forced_category]
        plan.notes.append("The web category filter overrides automatic routing.")
    results = RETRIEVER.search(query, categories=plan.categories, top_k=plan.top_k)
    MEMORY.save_turn(query=query, categories=plan.categories, result_ids=[r.paper.get("id", "") for r in results])
    return {
        "plan": {
            "query": plan.query,
            "intent": plan.intent,
            "categories": plan.categories,
            "category_labels": plan.category_labels,
            "notes": plan.notes,
        },
        "results": [
            {
                "score": result.score,
                "paper": {
                    **result.paper,
                    "category_label": CATEGORY_LABELS.get(result.paper.get("category", ""), result.paper.get("category", "")),
                },
            }
            for result in results
        ],
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            return

    def _send_json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_OPTIONS(self) -> None:
        self._send(204, b"", "text/plain; charset=utf-8")

    def do_GET(self) -> None:
        try:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                page = HTML.replace("__PAPER_COUNT__", str(len(RETRIEVER.papers)))
                self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
                return
            if parsed.path == "/health":
                self._send_json(200, {"ok": True, "papers": len(RETRIEVER.papers)})
                return
            if parsed.path == "/api/search":
                params = parse_qs(parsed.query)
                query = (params.get("q") or [""])[0].strip()
                if not query:
                    self._send_json(400, {"error": "missing q"})
                    return
                try:
                    top_k = int((params.get("top_k") or ["6"])[0])
                except ValueError:
                    top_k = 6
                top_k = min(max(top_k, 3), 12)
                category = (params.get("category") or [""])[0].strip()
                if category and category not in CATEGORY_LABELS:
                    category = ""
                payload = make_payload(query=query, top_k=top_k, forced_category=category)
                self._send_json(200, payload)
                return
            self._send(404, b"Not found", "text/plain; charset=utf-8")
        except Exception as exc:
            traceback.print_exc()
            self._send_json(500, {"error": str(exc)})

    def log_message(self, fmt: str, *args: object) -> None:
        return


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Web UI for Diffusion Paper Retrieval Agent")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Diffusion Paper Retrieval Agent UI: http://{args.host}:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
