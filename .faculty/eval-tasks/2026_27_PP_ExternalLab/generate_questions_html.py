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


def field_block(label: str, value: str, css: str) -> str:
    return f"""
  <div class="field {css}">
    <div class="field-bar">
      <strong>{html.escape(label)}</strong>
    </div>
    <textarea class="portal" readonly rows="{max(3, min(18, value.count(chr(10)) + 2))}">{html.escape(value)}</textarea>
  </div>"""


def render_question(q: dict) -> str:
    source = f'Lab {q["lab"]}' if q.get("lab") is not None else "New"
    desc = ""
    if q.get("new") and q.get("description"):
        desc = f'<p class="desc">{html.escape(q["description"])}</p>'
    if q.get("task") and q.get("input") and q.get("output"):
        combined = (
            f"Task:\n{q['task']}\n\nInput:\n{q['input']}\n\nOutput:\n{q['output']}"
        )
        body = (
            field_block("Task", q["task"], "task")
            + field_block("Input", q["input"], "input")
            + field_block("Output", q["output"], "output")
        )
    else:
        combined = q["text"]
        body = field_block("Question", q["text"], "task")
    copy_id = html.escape(f"{q['id']}-all")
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
  <textarea id="{copy_id}" class="combined" readonly hidden>{html.escape(combined)}</textarea>
  {body}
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
  <title>2026-27 PP External Lab — Question Bank</title>
  <style>
    @page {{ size: A4 portrait; margin: 16mm 14mm; }}
    body {{
      font-family: "Palatino Linotype", Palatino, "Times New Roman", Times, serif;
      color: #111;
      margin: 0;
      padding: 12mm 10mm;
      font-size: 12pt;
      line-height: 1.45;
    }}
    h1 {{
      font-size: 14pt;
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin: 0 0 6pt;
    }}
    .sub {{
      text-align: center;
      margin: 0 0 12pt;
      color: #333;
      font-size: 10.5pt;
    }}
    .tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 8pt;
      justify-content: center;
      margin: 0 0 14pt;
      position: sticky;
      top: 0;
      z-index: 5;
      padding: 8pt 0;
      background: #fff;
      border-bottom: 1px solid #ccc;
    }}
    .tab {{
      font: 11pt Consolas, "Courier New", monospace;
      padding: 5pt 14pt;
      border: 1px solid #888;
      background: #fff;
      cursor: pointer;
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
      margin: 0 0 10pt;
      font-size: 11pt;
      color: #333;
    }}
    .level-view[hidden] {{
      display: none;
    }}
    h2.unit {{
      font-size: 12.5pt;
      margin: 16pt 0 8pt;
      padding-bottom: 3pt;
      border-bottom: 1px solid #999;
    }}
    .q {{
      margin: 0 0 12pt;
      padding: 8pt 9pt;
      border: 1px solid #ccc;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    .q header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6pt 12pt;
      margin-bottom: 6pt;
      font-size: 9.5pt;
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
    .desc {{
      margin: 0 0 5pt;
      font-size: 10pt;
      font-style: italic;
      color: #333;
    }}
    .field {{
      margin-top: 7pt;
      border: 1px solid #ccc;
      background: #fff;
    }}
    .field.task {{ background: #fafafa; }}
    .field.input {{ background: #f5f8fc; }}
    .field.output {{ background: #f8f7f2; }}
    .field-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8pt;
      padding: 4pt 7pt;
      border-bottom: 1px solid #ddd;
      background: rgba(255,255,255,0.65);
    }}
    .field-bar strong {{
      font-size: 10pt;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}
    .copy {{
      margin-left: auto;
      font: 9.5pt Consolas, "Courier New", monospace;
      padding: 2pt 10pt;
      border: 1px solid #888;
      background: #fff;
      cursor: pointer;
    }}
    .copy.copied {{
      border-color: #1b5e20;
      color: #1b5e20;
    }}
    textarea.portal {{
      display: block;
      width: 100%;
      box-sizing: border-box;
      margin: 0;
      padding: 7pt 8pt;
      border: 0;
      resize: vertical;
      background: transparent;
      font-family: Consolas, "Courier New", monospace;
      font-size: 10.5pt;
      line-height: 1.4;
      color: #111;
    }}
    textarea.combined {{
      display: none;
    }}
    @media print {{
      body {{ padding: 0; font-size: 11pt; }}
      .tabs {{ display: none; }}
      .level-view[hidden] {{ display: block !important; }}
      .copy {{ display: none; }}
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
        target.hidden = false;
        target.focus();
        target.select();
        document.execCommand("copy");
        target.hidden = true;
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
