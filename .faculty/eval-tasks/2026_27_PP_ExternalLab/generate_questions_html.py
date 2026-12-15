"""Generate a print-friendly HTML listing of the external lab question bank."""
from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "questions.json"
OUT = HERE / "external_lab_questions.html"

LEVELS = ("Easy", "Medium", "Difficult")


def render_question(q: dict) -> str:
    source = f'Lab {q["lab"]}' if q.get("lab") is not None else "New"
    desc = ""
    if q.get("new") and q.get("description"):
        desc = f'<p class="desc">{html.escape(q["description"])}</p>'
    if q.get("task") and q.get("input") and q.get("output"):
        combined = (
            f"Task:\n{q['task']}\n\nInput:\n{q['input']}\n\nOutput:\n{q['output']}"
        )
    else:
        combined = q["text"]
    copy_id = html.escape(f"{q['id']}-all")
    rows = max(8, min(28, combined.count("\n") + 2))
    return f"""
<article class="q" data-level="{html.escape(q['level'].lower())}">
  <header>
    <span class="qid">{html.escape(q["id"])}</span>
    <span class="meta">{html.escape(source)}</span>
    <span class="level {html.escape(q["level"].lower())}">{html.escape(q["level"])}</span>
    <span class="meta">{html.escape(q["topic"])}</span>
    <button type="button" class="copy" data-target="{copy_id}">Copy</button>
  </header>
  {desc}
  <div class="field">
    <textarea id="{copy_id}" class="portal" readonly rows="{rows}">{html.escape(combined)}</textarea>
  </div>
</article>"""


def render_level_view(level: str, questions: list[dict], active: bool) -> str:
    by_unit: dict[str, list[dict]] = defaultdict(list)
    for q in questions:
        by_unit[q["unit"]].append(q)
    blocks = []
    for unit, items in by_unit.items():
        blocks.append(f'<h2 class="unit">Unit {html.escape(unit)}</h2>')
        blocks.extend(render_question(q) for q in items)
    hidden = "" if active else " hidden"
    return f"""
<section class="level-view" id="view-{level.lower()}" data-level="{level.lower()}"{hidden}>
  <p class="view-summary">{html.escape(level)} · {len(questions)} questions</p>
  {"".join(blocks)}
</section>"""


def main() -> None:
    questions = json.loads(SRC.read_text(encoding="utf-8"))
    counts = Counter(q["level"] for q in questions)
    by_level = {level: [q for q in questions if q["level"] == level] for level in LEVELS}
    views = [
        render_level_view(level, by_level[level], active=(level == "Easy"))
        for level in LEVELS
    ]
    tabs = []
    for level in LEVELS:
        active = " active" if level == "Easy" else ""
        tabs.append(
            f'<button type="button" class="tab{active}" data-view="{level.lower()}">'
            f"{html.escape(level)} ({counts[level]})</button>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>2026-27 PP External Lab — Question Bank</title>
  <style>
    @page {{ size: A4 portrait; margin: 16mm 14mm; }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html {{
      -webkit-text-size-adjust: 100%;
      text-size-adjust: 100%;
    }}
    body {{
      font-family: "Palatino Linotype", Palatino, "Times New Roman", Times, serif;
      color: #111;
      margin: 0;
      padding: 16px clamp(12px, 4vw, 40px) 32px;
      padding-left: max(12px, env(safe-area-inset-left));
      padding-right: max(12px, env(safe-area-inset-right));
      padding-bottom: max(24px, env(safe-area-inset-bottom));
      font-size: 16px;
      line-height: 1.5;
      max-width: 920px;
      margin-inline: auto;
      overflow-x: hidden;
    }}
    h1 {{
      font-size: clamp(1.05rem, 4vw, 1.25rem);
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin: 0 0 8px;
      line-height: 1.3;
    }}
    .sub {{
      text-align: center;
      margin: 0 0 14px;
      color: #333;
      font-size: clamp(0.85rem, 3.2vw, 0.95rem);
    }}
    .tabs {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      margin: 0 0 14px;
      position: sticky;
      top: 0;
      z-index: 5;
      padding: 8px 0;
      padding-top: max(8px, env(safe-area-inset-top));
      background: #fff;
      border-bottom: 1px solid #ccc;
    }}
    .tab {{
      font: 0.95rem Consolas, "Courier New", monospace;
      min-height: 44px;
      padding: 8px 6px;
      border: 1px solid #888;
      border-radius: 6px;
      background: #fff;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
    }}
    .tab.active {{
      background: #111;
      color: #fff;
      border-color: #111;
    }}
    .tab[data-view="easy"].active {{ background: #1b5e20; border-color: #1b5e20; }}
    .tab[data-view="medium"].active {{ background: #0d47a1; border-color: #0d47a1; }}
    .tab[data-view="difficult"].active {{ background: #b71c1c; border-color: #b71c1c; }}
    .view-summary {{
      text-align: center;
      margin: 0 0 12px;
      font-size: 0.95rem;
      color: #333;
    }}
    .level-view[hidden] {{
      display: none;
    }}
    h2.unit {{
      font-size: 1.05rem;
      margin: 18px 0 10px;
      padding-bottom: 4px;
      border-bottom: 1px solid #999;
    }}
    .q {{
      margin: 0 0 14px;
      padding: 12px;
      border: 1px solid #ccc;
      border-radius: 8px;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    .q header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 10px;
      margin-bottom: 8px;
      font-size: 0.85rem;
      color: #333;
    }}
    .qid {{
      font-family: Consolas, "Courier New", monospace;
      font-weight: 700;
      color: #111;
    }}
    .level {{
      font-weight: 700;
    }}
    .level.easy {{ color: #1b5e20; }}
    .level.medium {{ color: #0d47a1; }}
    .level.difficult {{ color: #b71c1c; }}
    .meta {{
      overflow-wrap: anywhere;
    }}
    .desc {{
      margin: 0 0 8px;
      font-size: 0.9rem;
      font-style: italic;
      color: #333;
    }}
    .field {{
      margin-top: 6px;
      border: 1px solid #ccc;
      border-radius: 6px;
      background: #fafafa;
      overflow: hidden;
    }}
    .copy {{
      margin-left: auto;
      font: 0.9rem Consolas, "Courier New", monospace;
      min-height: 40px;
      min-width: 72px;
      padding: 6px 12px;
      border: 1px solid #888;
      border-radius: 6px;
      background: #fff;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
    }}
    .copy.copied {{
      border-color: #1b5e20;
      color: #1b5e20;
    }}
    textarea.portal {{
      display: block;
      width: 100%;
      max-width: 100%;
      margin: 0;
      padding: 12px;
      border: 0;
      resize: vertical;
      background: transparent;
      font-family: Consolas, "Courier New", monospace;
      font-size: 0.92rem;
      line-height: 1.5;
      color: #111;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      word-break: break-word;
      min-height: 8rem;
    }}
    @media (max-width: 640px) {{
      body {{
        padding: 12px 10px 28px;
        font-size: 15px;
      }}
      .tabs {{
        gap: 6px;
      }}
      .tab {{
        font-size: 0.8rem;
        padding: 8px 4px;
      }}
      .q header {{
        gap: 6px 8px;
      }}
      .copy {{
        width: 100%;
        margin-left: 0;
        order: 10;
      }}
      textarea.portal {{
        font-size: 0.88rem;
        padding: 10px;
      }}
    }}
    @media (max-width: 420px) {{
      .tabs {{
        grid-template-columns: 1fr;
      }}
      .tab {{
        width: 100%;
      }}
    }}
    @media print {{
      body {{
        padding: 0;
        font-size: 11pt;
        max-width: none;
      }}
      .tabs {{ display: none; }}
      .level-view[hidden] {{ display: block !important; }}
      .copy {{ display: none; }}
      .q {{ border-radius: 0; }}
      textarea.portal {{
        border: 0;
        overflow: hidden;
      }}
    }}
  </style>
</head>
<body>
  <h1>Python Programming — External Lab Question Bank</h1>
  <p class="sub">2026-27 · {len(questions)} questions · Easy {counts["Easy"]} · Medium {counts["Medium"]} · Difficult {counts["Difficult"]} · solutions not included</p>
  <nav class="tabs" aria-label="Difficulty views">
    {"".join(tabs)}
  </nav>
  {"".join(views)}
  <script>
    const tabs = document.querySelectorAll(".tab");
    const views = document.querySelectorAll(".level-view");
    tabs.forEach((tab) => {{
      tab.addEventListener("click", () => {{
        const level = tab.dataset.view;
        tabs.forEach((item) => item.classList.toggle("active", item === tab));
        views.forEach((view) => {{
          view.hidden = view.dataset.level !== level;
        }});
      }});
    }});
    document.addEventListener("click", async (event) => {{
      const button = event.target.closest("button.copy");
      if (!button) return;
      const target = document.getElementById(button.dataset.target);
      if (!target) return;
      try {{
        await navigator.clipboard.writeText(target.value);
      }} catch (error) {{
        target.focus();
        target.select();
        document.execCommand("copy");
      }}
      button.textContent = "Copied";
      button.classList.add("copied");
      setTimeout(() => {{
        button.textContent = "Copy";
        button.classList.remove("copied");
      }}, 1200);
    }});
  </script>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT} ({len(questions)} questions)")


if __name__ == "__main__":
    main()
