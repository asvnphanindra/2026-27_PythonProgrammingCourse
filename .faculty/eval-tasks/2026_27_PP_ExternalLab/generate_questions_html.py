"""Generate a print-friendly HTML listing of the external lab question bank."""
from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "questions.json"
OUT = HERE / "external_lab_questions.html"


def preserve_leading_spaces(line: str) -> str:
    stripped = line.lstrip(" ")
    return ("&nbsp;" * (len(line) - len(stripped))) + stripped


def format_text(text: str) -> str:
    parts = text.split("`")
    chunks: list[str] = []
    for i, part in enumerate(parts):
        escaped = html.escape(part)
        if i % 2 == 1:
            chunks.append(f'<code class="py">{escaped}</code>')
        else:
            lines = [preserve_leading_spaces(line) for line in escaped.split("\n")]
            chunks.append("<br>\n".join(lines))
    return "".join(chunks)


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
            body = f"""
  <div class="task"><strong>Task</strong><div class="text">{format_text(q["task"])}</div></div>
  <div class="io input"><strong>Input</strong><div class="text">{format_text(q["input"])}</div></div>
  <div class="io output"><strong>Output</strong><div class="text">{format_text(q["output"])}</div></div>"""
        else:
            body = f'<div class="text">{format_text(q["text"])}</div>'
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
      margin: 0 0 10pt;
      padding: 7pt 8pt;
      border: 1px solid #ccc;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    .q header {{
      display: flex;
      flex-wrap: wrap;
      gap: 6pt 12pt;
      margin-bottom: 5pt;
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
    .task, .io {{
      margin-top: 6pt;
      padding: 5pt 7pt;
      border: 1px solid #ddd;
    }}
    .io.input {{
      background: #f7f9fc;
    }}
    .io.output {{
      background: #f8f8f4;
    }}
    .task strong, .io strong {{
      display: block;
      margin-bottom: 3pt;
      font-size: 10pt;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}
    .text {{
      text-align: left;
      white-space: pre-wrap;
    }}
    code.py {{
      font-family: Consolas, "Courier New", monospace;
      font-weight: 700;
      font-size: 0.95em;
    }}
    @media print {{
      body {{ padding: 0; font-size: 11pt; }}
    }}
  </style>
</head>
<body>
  <h1>Python Programming — External Lab Question Bank</h1>
  <p class="sub">2026-27 · {len(questions)} questions · Easy {counts["Easy"]} · Medium {counts["Medium"]} · Difficult {counts["Difficult"]} · solutions not included</p>
  {"".join(rows)}
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT} ({len(questions)} questions)")


if __name__ == "__main__":
    main()
