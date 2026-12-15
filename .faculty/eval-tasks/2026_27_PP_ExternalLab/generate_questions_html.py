"""Generate a print-friendly HTML listing of the external lab question bank."""
from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "questions.json"
OUT = HERE / "external_lab_questions.html"


def field_block(qid: str, label: str, value: str, css: str) -> str:
    safe_id = html.escape(f"{qid}-{label.lower()}")
    return f"""
  <div class="field {css}">
    <div class="field-bar">
      <strong>{html.escape(label)}</strong>
      <button type="button" class="copy" data-target="{safe_id}">Copy</button>
    </div>
    <textarea id="{safe_id}" class="portal" readonly rows="{max(3, min(18, value.count(chr(10)) + 2))}">{html.escape(value)}</textarea>
  </div>"""


def main() -> None:
    questions = json.loads(SRC.read_text(encoding="utf-8"))
    counts = Counter(q["level"] for q in questions)
    rows = []
    current_unit = None
    for q in questions:
        if q["unit"] != current_unit:
            current_unit = q["unit"]
            rows.append(
                f'<h2 class="unit">Unit {html.escape(current_unit)}</h2>'
            )
        source = f'Lab {q["lab"]}' if q.get("lab") is not None else "New"
        desc = ""
        if q.get("new") and q.get("description"):
            desc = f'<p class="desc">{html.escape(q["description"])}</p>'
        if q.get("task") and q.get("input") and q.get("output"):
            body = (
                field_block(q["id"], "Task", q["task"], "task")
                + field_block(q["id"], "Input", q["input"], "input")
                + field_block(q["id"], "Output", q["output"], "output")
            )
        else:
            body = field_block(q["id"], "Question", q["text"], "task")
        rows.append(
            f"""
<article class="q">
  <header>
    <span class="qid">{html.escape(q["id"])}</span>
    <span class="meta">{html.escape(source)}</span>
    <span class="level {html.escape(q["level"].lower())}">{html.escape(q["level"])}</span>
    <span class="meta">{html.escape(q["topic"])}</span>
  </header>
  {desc}
  {body}
</article>"""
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
      margin: 0 0 14pt;
      color: #333;
      font-size: 10.5pt;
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
      font: 9.5pt Consolas, "Courier New", monospace;
      padding: 2pt 8pt;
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
    @media print {{
      body {{ padding: 0; font-size: 11pt; }}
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
  <p class="sub">2026-27 · {len(questions)} questions · Easy {counts["Easy"]} · Medium {counts["Medium"]} · Difficult {counts["Difficult"]} · solutions not included · use Copy to paste into portal fields</p>
  {"".join(rows)}
  <script>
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
