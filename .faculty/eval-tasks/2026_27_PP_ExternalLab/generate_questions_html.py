"""Generate a mobile-friendly HTML listing of the external lab question bank."""
from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "questions.json"
OUT = HERE / "external_lab_questions.html"

# Bump BANK_VERSION when the active question bank or Export wording changes meaningfully.
BANK_VERSION = "0.1"
IST = timezone(timedelta(hours=5, minutes=30))

LEVELS = ("Easy", "Medium", "Difficult")
VIEWS = ("Easy", "Medium", "Difficult", "Needs input")

MARK_ICON = (
    '<svg class="mark-icon" viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M6 2h12a1 1 0 0 1 1 1v19l-7-4-7 4V3a1 1 0 0 1 1-1z"/>'
    "</svg>"
)


def format_inline(text: str) -> str:
    """Escape HTML and turn `code` spans into <code>."""
    parts: list[str] = []
    for i, chunk in enumerate(text.split("`")):
        if i % 2 == 0:
            parts.append(html.escape(chunk))
        else:
            parts.append(f"<code>{html.escape(chunk)}</code>")
    return "".join(parts)


def copy_plain(text: str) -> str:
    """Plain text for portal paste: drop markdown backticks, keep real newlines."""
    return text.replace("`", "")


def section_block(label: str, content: str, css: str) -> str:
    body_class = "prose" if css == "task" else "sample"
    return f"""
  <section class="sec {css}">
    <div class="sec-label">{html.escape(label)}</div>
    <div class="{body_class}">{format_inline(content)}</div>
  </section>"""


def render_question(q: dict, *, id_prefix: str = "") -> str:
    source = f'Lab {q["lab"]}' if q.get("lab") is not None else "New"
    desc = ""
    if q.get("new") and q.get("description"):
        desc = f'<p class="desc">{html.escape(q["description"])}</p>'
    note = ""
    if q.get("review_note"):
        note = f'<p class="review-note">{html.escape(q["review_note"])}</p>'
    elif q.get("stdin_testable") is False:
        note = (
            '<p class="review-note">Needs reframing: no stdin. '
            "Rewrite so the program reads input and prints output, "
            "then public/private tests can use different inputs.</p>"
        )
    if q.get("task") and q.get("input") is not None and q.get("output") is not None:
        combined = (
            f"Task:\n{q['task']}\n\nInput:\n{q['input']}\n\nOutput:\n{q['output']}"
        )
        body = (
            section_block("Task", q["task"], "task")
            + section_block("Input", q["input"], "input")
            + section_block("Output", q["output"], "output")
        )
    else:
        combined = q["text"]
        body = section_block("Question", q["text"], "task")
    qid = html.escape(q["id"])
    bank_no = q.get("bank_no")
    title = html.escape(bank_no) if bank_no else qid
    copy_id = html.escape(f"{id_prefix}{q['id']}-all")
    level = html.escape(q["level"].lower())
    stdin_ok = "true" if q.get("stdin_testable", True) else "false"
    badges = f'<span class="badge level {level}">{html.escape(q["level"])}</span>'
    if q.get("skipped"):
        badges += '<span class="badge skipped">Skipped · validation</span>'
    elif q.get("held"):
        badges += '<span class="badge held">Held · quota</span>'
    elif q.get("stdin_testable") is False:
        badges += '<span class="badge needs-input">No stdin</span>'
    skipped_attr = "true" if q.get("skipped") else "false"
    held_attr = "true" if q.get("held") else "false"
    bank_attr = html.escape(bank_no) if bank_no else ""
    ref_bits = []
    if bank_no:
        ref_bits.append(f'<span class="lab-ref" title="Original lab id">{qid}</span>')
    ref_bits.append(f"<span>{html.escape(source)}</span>")
    ref_bits.append('<span class="dot" aria-hidden="true">·</span>')
    ref_bits.append(f'<span>{html.escape(q["topic"])}</span>')
    submeta = "\n          ".join(ref_bits)
    return f"""
<article class="q" data-qid="{qid}" data-bank-no="{bank_attr}" data-level="{level}" data-stdin-testable="{stdin_ok}" data-skipped="{skipped_attr}" data-held="{held_attr}">
  <header class="q-head">
    <div class="q-head-main">
      <button type="button" class="mark" data-qid="{qid}" title="Mark question" aria-label="Mark {html.escape(bank_no or q['id'])}" aria-pressed="false">{MARK_ICON}</button>
      <div class="q-titles">
        <div class="q-title-row">
          <span class="qid">{title}</span>
          {badges}
        </div>
        <div class="q-submeta">
          {submeta}
        </div>
      </div>
    </div>
    <button type="button" class="copy" data-target="{copy_id}">Copy for portal</button>
  </header>
  {desc}
  {note}
  <div class="q-body">{body}</div>
  <textarea id="{copy_id}" class="copy-source" readonly hidden>{html.escape(copy_plain(combined))}</textarea>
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
<section class="level-view" id="view-{level.lower()}" data-view="{level.lower()}"{hidden}>
  <p class="view-summary">{html.escape(level)} · {len(questions)} questions</p>
  {"".join(blocks)}
</section>"""


def bank_sort_key(q: dict) -> tuple:
    m = re.match(r"([EMD])(\d+)$", q.get("bank_no") or "")
    if m:
        return (m.group(1), int(m.group(2)))
    return ("Z", 0, q["id"])


def render_export_question(q: dict, *, level: str, show_level: bool) -> str:
    """One print page per task — styled like the lab eval sheet PDF."""
    bank = html.escape(q.get("bank_no") or q["id"])
    lab_id = html.escape(q["id"])
    task = format_inline(q.get("task") or "")
    inp = html.escape(q.get("input") or "")
    out = html.escape(q.get("output") or "")
    level_line = (
        f'<p class="elevel">{html.escape(level)}</p>' if show_level else ""
    )
    return f"""
<article class="eq">
  {level_line}
  <h3 class="eq-heading">{bank} <span class="eid">{lab_id}</span></h3>
  <div class="elabel">Task</div>
  <div class="eprose">{task}</div>
  <div class="elabel">Input</div>
  <pre class="esample">{inp}</pre>
  <div class="elabel">Output</div>
  <pre class="esample">{out}</pre>
</article>"""


def build_export_body(
    by_level: dict[str, list[dict]],
    *,
    version: str,
    updated: str,
) -> str:
    ver = html.escape(version)
    upd = html.escape(updated)
    parts: list[str] = [
        f"""
<header class="sheet-header">
  <p class="subject">Python Programming</p>
  <p class="paper-title">External Lab Questions</p>
  <p class="paper-meta">Academic Year 2026–27 · Semester 1</p>
  <p class="paper-meta">Version {ver} · Last updated {upd}</p>
</header>
<section class="instructions">
  <h2>Instructions</h2>
  <ol>
    <li>Each page is one task. Read the <strong>Task</strong>, then use the sample <strong>Input</strong> and <strong>Output</strong> as the required I/O format.</li>
    <li>Write a complete Python program for the assigned task. Match the exact output text and labels shown in the sample.</li>
    <li>Read input with bare <code>input()</code> (no prompt strings). Values are supplied one per line by the test cases, in the order shown under Input.</li>
    <li>Use 4-space indentation; do not mix tabs and spaces.</li>
    <li>Use meaningful <code>snake_case</code> names for variables and functions; use <code>PascalCase</code> for classes. Do not use cryptic single-letter or abbreviated names unless the question itself requires them.</li>
    <li>Put spaces around operators.</li>
  </ol>
</section>
"""
    ]
    for level in LEVELS:
        items = sorted(by_level.get(level, []), key=bank_sort_key)
        if not items:
            continue
        for i, q in enumerate(items):
            parts.append(
                render_export_question(q, level=level, show_level=(i == 0))
            )
    return "".join(parts)


def render_extra_view(
    view_id: str,
    title: str,
    summary: str,
    questions: list[dict],
    *,
    id_prefix: str,
) -> str:
    if not questions:
        body = f'<p class="marked-empty">No questions in this list.</p>'
    else:
        by_unit: dict[str, list[dict]] = defaultdict(list)
        for q in questions:
            by_unit[q["unit"]].append(q)
        blocks = []
        for unit, items in by_unit.items():
            blocks.append(f'<h2 class="unit">Unit {html.escape(unit)}</h2>')
            blocks.extend(render_question(q, id_prefix=id_prefix) for q in items)
        body = "".join(blocks)
    return f"""
<section class="level-view" id="view-{view_id}" data-view="{view_id}" hidden>
  <p class="view-summary">{html.escape(summary)}</p>
  {body}
</section>"""


def main() -> None:
    questions = json.loads(SRC.read_text(encoding="utf-8"))
    updated = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    # Active bank excludes validation skips and quota holds.
    active = [q for q in questions if not q.get("skipped") and not q.get("held")]
    skipped = [q for q in questions if q.get("skipped")]
    held = [q for q in questions if q.get("held")]
    counts = Counter(q["level"] for q in active)
    needs_input = [q for q in active if q.get("stdin_testable") is False]
    by_level = {level: [q for q in active if q["level"] == level] for level in LEVELS}
    views = [
        render_level_view(level, by_level[level], active=(level == "Easy"))
        for level in LEVELS
    ]
    views.append(
        render_extra_view(
            "needs-input",
            "Needs input",
            f"Needs input · {len(needs_input)} questions · still in bank but must be reframed for stdin tests",
            needs_input,
            id_prefix="needs-",
        )
    )
    views.append(
        render_extra_view(
            "skipped",
            "Skipped (validation)",
            f"Skipped · validation · {len(skipped)} questions · not suitable for public/private stdin tests",
            skipped,
            id_prefix="skipped-",
        )
    )
    views.append(
        render_extra_view(
            "held",
            "Held (quota)",
            f"Held · quota · {len(held)} questions · stdin-testable but outside the 25-per-level active bank",
            held,
            id_prefix="held-",
        )
    )
    tabs = []
    for level in LEVELS:
        active_cls = " active" if level == "Easy" else ""
        tabs.append(
            f'<button type="button" class="tab{active_cls}" data-view="{level.lower()}">'
            f"{html.escape(level)} ({counts[level]})</button>"
        )
    tabs.append(
        f'<button type="button" class="tab tab-needs" data-view="needs-input">'
        f"Needs input ({len(needs_input)})</button>"
    )
    tabs.append(
        f'<button type="button" class="tab tab-skipped" data-view="skipped">'
        f"Skipped · validation ({len(skipped)})</button>"
    )
    tabs.append(
        f'<button type="button" class="tab tab-held" data-view="held">'
        f"Held · quota ({len(held)})</button>"
    )
    tabs.append(
        '<button type="button" class="tab tab-marked" data-view="marked">'
        f"{MARK_ICON}<span>Marked (<span id=\"marked-count\">0</span>)</span></button>"
    )

    export_body = build_export_body(
        by_level, version=BANK_VERSION, updated=updated
    )

    doc = f"""<!DOCTYPE html>
<!-- External Lab Questions · version {html.escape(BANK_VERSION)} · last updated {html.escape(updated)} -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="external-lab-version" content="{html.escape(BANK_VERSION)}">
  <meta name="external-lab-updated" content="{html.escape(updated)}">
  <title>2026-27 PP External Lab — Questions</title>
  <style>
    @page {{ size: A4 portrait; margin: 14mm; }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    :root {{
      --bg: #eef1f4;
      --bg-elevated: #ffffff;
      --bg-head: #f7f9fb;
      --bg-input: #f3f8ff;
      --bg-output: #f7faf3;
      --bg-sample: #ffffff;
      --bg-mark: #fff4ec;
      --bg-comment: #fffaf5;
      --bg-empty: #ffffff;
      --text: #1a1a1a;
      --text-muted: #4a5560;
      --text-soft: #5a6570;
      --text-label: #607080;
      --text-input-label: #1565c0;
      --text-output-label: #2e7d32;
      --border: #d0d5dc;
      --border-card: #d5dae2;
      --border-soft: #e4e8ee;
      --border-sec: #edf0f4;
      --border-sample: #d7deea;
      --border-sample-out: #d5e3c8;
      --border-ui: #b7bec8;
      --border-marked: #f0a060;
      --code-bg: #eef2f7;
      --code-bg-sample: #e8eef8;
      --shadow: 0 1px 2px rgba(20, 30, 40, 0.04);
      --easy-bg: #e8f5e9;
      --easy-fg: #1b5e20;
      --medium-bg: #e3f2fd;
      --medium-fg: #0d47a1;
      --difficult-bg: #ffebee;
      --difficult-fg: #b71c1c;
      --mark-fg: #e65100;
      --comment-fg: #bf360c;
      --copied: #1b5e20;
      --needs-bg: #fff3e0;
      --needs-fg: #e65100;
      --needs-note-bg: #fff8e1;
      --needs-note-border: #ffcc80;
    }}
    html[data-theme="dark"] {{
      --bg: #12151a;
      --bg-elevated: #1c2128;
      --bg-head: #232a33;
      --bg-input: #1a2534;
      --bg-output: #1a2820;
      --bg-sample: #151a21;
      --bg-mark: #3a2418;
      --bg-comment: #2a1f18;
      --bg-empty: #1c2128;
      --text: #e8eaed;
      --text-muted: #a8b0ba;
      --text-soft: #9aa3ad;
      --text-label: #9aa8b8;
      --text-input-label: #7eb6ff;
      --text-output-label: #8fd19a;
      --border: #303843;
      --border-card: #303843;
      --border-soft: #2a313a;
      --border-sec: #2a313a;
      --border-sample: #3a4656;
      --border-sample-out: #3a5244;
      --border-ui: #4a5563;
      --border-marked: #e65100;
      --code-bg: #2a3340;
      --code-bg-sample: #243041;
      --shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
      --easy-bg: #1b3a22;
      --easy-fg: #9ccc9c;
      --medium-bg: #1a2f4a;
      --medium-fg: #8ab4f8;
      --difficult-bg: #3a1c1c;
      --difficult-fg: #f2a0a0;
      --mark-fg: #ff8a50;
      --comment-fg: #ffab91;
      --copied: #81c784;
      --needs-bg: #3a2a18;
      --needs-fg: #ffb74d;
      --needs-note-bg: #2e2618;
      --needs-note-border: #8d6e41;
      color-scheme: dark;
    }}
    html {{
      -webkit-text-size-adjust: 100%;
      text-size-adjust: 100%;
    }}
    body {{
      margin: 0;
      color: var(--text);
      background: var(--bg);
      font-family: Georgia, "Times New Roman", Times, serif;
      font-size: 17px;
      line-height: 1.55;
      padding: 20px clamp(12px, 3vw, 28px) 40px;
      padding-left: max(12px, env(safe-area-inset-left));
      padding-right: max(12px, env(safe-area-inset-right));
      padding-bottom: max(28px, env(safe-area-inset-bottom));
      max-width: 880px;
      margin-inline: auto;
      overflow-x: hidden;
    }}
    .topbar {{
      display: flex;
      align-items: flex-start;
      justify-content: flex-end;
      gap: 8px;
      margin: 0 0 4px;
    }}
    .theme-toggle,
    .export-btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 40px;
      padding: 8px 12px;
      border: 1px solid var(--border-ui);
      border-radius: 10px;
      background: var(--bg-elevated);
      color: var(--text);
      font: 600 0.85rem "Segoe UI", Tahoma, sans-serif;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
    }}
    .theme-toggle .theme-icon {{
      width: 16px;
      height: 16px;
      fill: currentColor;
    }}
    .theme-toggle .theme-icon-moon {{ display: none; }}
    html[data-theme="dark"] .theme-toggle .theme-icon-sun {{ display: none; }}
    html[data-theme="dark"] .theme-toggle .theme-icon-moon {{ display: block; }}
    h1 {{
      margin: 0 0 6px;
      text-align: center;
      font-size: clamp(1.15rem, 4.2vw, 1.45rem);
      line-height: 1.25;
      letter-spacing: 0.02em;
    }}
    .sub {{
      margin: 0 0 16px;
      text-align: center;
      color: var(--text-muted);
      font-size: 0.92rem;
      line-height: 1.4;
    }}
    .tabs {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      position: sticky;
      top: 0;
      z-index: 8;
      margin: 0 0 16px;
      padding: 10px 0;
      padding-top: max(10px, env(safe-area-inset-top));
      background: var(--bg);
      border-bottom: 1px solid var(--border);
    }}
    .tab {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      min-height: 44px;
      padding: 8px 6px;
      border: 1px solid var(--border-ui);
      border-radius: 10px;
      background: var(--bg-elevated);
      color: var(--text);
      font: 600 0.85rem "Segoe UI", Tahoma, sans-serif;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
    }}
    .tab .mark-icon {{
      width: 14px;
      height: 14px;
      fill: currentColor;
    }}
    .tab.active {{
      color: #fff;
      border-color: transparent;
    }}
    .tab[data-view="easy"].active {{ background: #1b5e20; }}
    .tab[data-view="medium"].active {{ background: #0d47a1; }}
    .tab[data-view="difficult"].active {{ background: #b71c1c; }}
    .tab[data-view="needs-input"].active {{ background: #ef6c00; }}
    .tab[data-view="skipped"].active {{ background: #546e7a; }}
    .tab[data-view="held"].active {{ background: #6a1b9a; }}
    .tab[data-view="marked"].active {{ background: #e65100; }}
    .view-summary {{
      margin: 0 0 14px;
      text-align: center;
      color: var(--text-muted);
      font: 0.95rem "Segoe UI", Tahoma, sans-serif;
    }}
    .level-view[hidden],
    .marked-view[hidden] {{
      display: none;
    }}
    h2.unit {{
      margin: 22px 0 12px;
      padding-bottom: 6px;
      border-bottom: 2px solid var(--border);
      font: 700 1.05rem "Segoe UI", Tahoma, sans-serif;
      color: var(--text);
    }}
    .q {{
      margin: 0 0 18px;
      padding: 0;
      background: var(--bg-elevated);
      border: 1px solid var(--border-card);
      border-radius: 14px;
      box-shadow: var(--shadow);
      overflow: hidden;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    .q.is-marked {{
      border-color: var(--border-marked);
      box-shadow: inset 4px 0 0 var(--mark-fg);
    }}
    .q-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px 12px;
      padding: 14px 14px 12px;
      background: var(--bg-head);
      border-bottom: 1px solid var(--border-soft);
    }}
    .q-head-main {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      min-width: 0;
      flex: 1 1 220px;
    }}
    .q-titles {{
      min-width: 0;
    }}
    .q-title-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .qid {{
      font: 700 1rem Consolas, "Courier New", monospace;
      color: var(--text);
    }}
    .lab-ref {{
      font: 600 0.85rem Consolas, "Courier New", monospace;
      color: var(--text-muted);
    }}
    .badge.level {{
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      font: 700 0.72rem "Segoe UI", Tahoma, sans-serif;
      letter-spacing: 0.03em;
      text-transform: uppercase;
    }}
    .badge.level.easy {{ background: var(--easy-bg); color: var(--easy-fg); }}
    .badge.level.medium {{ background: var(--medium-bg); color: var(--medium-fg); }}
    .badge.level.difficult {{ background: var(--difficult-bg); color: var(--difficult-fg); }}
    .badge.needs-input,
    .badge.skipped,
    .badge.held {{
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      font: 700 0.72rem "Segoe UI", Tahoma, sans-serif;
      letter-spacing: 0.03em;
      text-transform: uppercase;
    }}
    .badge.needs-input {{
      background: var(--needs-bg);
      color: var(--needs-fg);
    }}
    .badge.skipped {{
      background: #eceff1;
      color: #455a64;
    }}
    html[data-theme="dark"] .badge.skipped {{
      background: #37474f;
      color: #cfd8dc;
    }}
    .badge.held {{
      background: #f3e5f5;
      color: #6a1b9a;
    }}
    html[data-theme="dark"] .badge.held {{
      background: #4a148c;
      color: #e1bee7;
    }}
    .review-note {{
      margin: 0;
      padding: 10px 14px;
      border-top: 1px solid var(--needs-note-border);
      border-bottom: 1px solid var(--needs-note-border);
      background: var(--needs-note-bg);
      color: var(--needs-fg);
      font: 0.9rem "Segoe UI", Tahoma, sans-serif;
    }}
    .q[data-stdin-testable="false"] {{
      border-color: var(--needs-fg);
    }}
    .q-submeta {{
      margin-top: 4px;
      color: var(--text-soft);
      font: 0.86rem "Segoe UI", Tahoma, sans-serif;
      overflow-wrap: anywhere;
    }}
    .q-submeta .dot {{
      margin: 0 4px;
      opacity: 0.6;
    }}
    .desc {{
      margin: 0;
      padding: 10px 14px 0;
      color: var(--text-muted);
      font: italic 0.92rem Georgia, "Times New Roman", serif;
    }}
    .q-body {{
      display: grid;
      gap: 0;
      padding: 4px 0 6px;
    }}
    .sec {{
      padding: 14px 16px 16px;
      border-top: 1px solid var(--border-sec);
    }}
    .sec:first-child {{
      border-top: 0;
    }}
    .sec.task {{
      background: var(--bg-elevated);
    }}
    .sec.input {{
      background: var(--bg-input);
    }}
    .sec.output {{
      background: var(--bg-output);
    }}
    .sec-label {{
      margin: 0 0 8px;
      font: 700 0.72rem "Segoe UI", Tahoma, sans-serif;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-label);
    }}
    .sec.input .sec-label {{ color: var(--text-input-label); }}
    .sec.output .sec-label {{ color: var(--text-output-label); }}
    .prose {{
      font-family: Georgia, "Times New Roman", Times, serif;
      font-size: 1.05rem;
      line-height: 1.65;
      color: var(--text);
      white-space: pre-wrap;
      overflow-wrap: anywhere;
    }}
    .sample {{
      margin: 0;
      padding: 12px 14px;
      border: 1px solid var(--border-sample);
      border-radius: 10px;
      background: var(--bg-sample);
      font: 0.95rem/1.55 Consolas, "Courier New", monospace;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      word-break: break-word;
      color: var(--text);
    }}
    .sec.output .sample {{
      border-color: var(--border-sample-out);
    }}
    .prose code,
    .sample code {{
      font-family: Consolas, "Courier New", monospace;
      font-weight: 700;
      font-size: 0.95em;
      background: var(--code-bg);
      border-radius: 4px;
      padding: 0.05em 0.3em;
    }}
    .sample code {{
      background: var(--code-bg-sample);
    }}
    .mark,
    .copy,
    .copy-marked {{
      border-radius: 10px;
      border: 1px solid var(--border-ui);
      background: var(--bg-elevated);
      color: var(--text);
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
      font: 600 0.88rem "Segoe UI", Tahoma, sans-serif;
    }}
    .mark {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 42px;
      height: 42px;
      flex: 0 0 auto;
      color: var(--text-soft);
    }}
    .mark .mark-icon {{
      width: 18px;
      height: 18px;
      fill: none;
      stroke: currentColor;
      stroke-width: 1.6;
    }}
    .mark[aria-pressed="true"] {{
      color: var(--mark-fg);
      border-color: var(--mark-fg);
      background: var(--bg-mark);
    }}
    .mark[aria-pressed="true"] .mark-icon {{
      fill: currentColor;
    }}
    .copy,
    .copy-marked {{
      min-height: 42px;
      padding: 8px 14px;
      white-space: nowrap;
    }}
    .copy.copied,
    .copy-marked.copied {{
      border-color: var(--copied);
      color: var(--copied);
    }}
    textarea.copy-source {{
      position: absolute;
      left: -9999px;
      width: 1px;
      height: 1px;
      opacity: 0;
    }}
    .comment-wrap {{
      margin: 0 14px 14px;
      border: 1px dashed var(--mark-fg);
      border-radius: 10px;
      background: var(--bg-comment);
      overflow: hidden;
    }}
    .comment-wrap label {{
      display: block;
      padding: 10px 12px 0;
      font: 700 0.72rem "Segoe UI", Tahoma, sans-serif;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--comment-fg);
    }}
    textarea.comment {{
      display: block;
      width: 100%;
      min-height: 4.5rem;
      margin: 0;
      padding: 10px 12px 12px;
      border: 0;
      resize: vertical;
      background: transparent;
      font: 0.95rem/1.5 Georgia, "Times New Roman", serif;
      color: var(--text);
    }}
    .marked-toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      justify-content: center;
      margin: 0 0 14px;
    }}
    .marked-empty {{
      text-align: center;
      color: var(--text-soft);
      padding: 28px 14px;
      border: 1px dashed var(--border);
      border-radius: 12px;
      background: var(--bg-empty);
      font: 0.95rem "Segoe UI", Tahoma, sans-serif;
    }}
    @media (max-width: 900px) {{
      .tabs {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }}
    }}
    @media (max-width: 640px) {{
      .tabs {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }}
      body {{
        padding: 12px 10px 28px;
        font-size: 16px;
      }}
      .q-head {{
        padding: 12px;
      }}
      .copy {{
        width: 100%;
      }}
      .copy-marked {{
        width: 100%;
      }}
      .prose {{
        font-size: 1.02rem;
      }}
      .sec {{
        padding: 12px;
      }}
      .sample {{
        padding: 10px 12px;
        font-size: 0.9rem;
      }}
    }}
    @media print {{
      body {{
        background: #fff;
        color: #111;
        padding: 0;
        max-width: none;
        font-size: 11pt;
      }}
      .tabs,
      .mark,
      .copy,
      .copy-marked,
      .theme-toggle,
      .export-btn,
      .topbar,
      .marked-toolbar,
      .comment-wrap,
      textarea.copy-source {{
        display: none !important;
      }}
      .level-view[hidden] {{ display: block !important; }}
      .marked-view {{ display: none !important; }}
      .q {{
        box-shadow: none;
        border-radius: 0;
      }}
    }}
  </style>
  <script>
    (function () {{
      const key = "pp-external-lab-theme-v1";
      try {{
        const saved = localStorage.getItem(key);
        const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
        const theme = saved === "dark" || saved === "light" ? saved : (prefersDark ? "dark" : "light");
        document.documentElement.setAttribute("data-theme", theme);
      }} catch (error) {{
        document.documentElement.setAttribute("data-theme", "light");
      }}
    }})();
  </script>
</head>
<body>
  <div class="topbar">
    <button type="button" class="export-btn" id="export-btn" aria-label="Export active questions">Export</button>
    <button type="button" class="theme-toggle" id="theme-toggle" aria-label="Toggle dark mode">
      <svg class="theme-icon theme-icon-sun" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4.5V2m0 20v-2.5M4.5 12H2m20 0h-2.5M6.3 6.3 4.5 4.5m13.2 13.2 1.8 1.8m0-15-1.8 1.8M6.3 17.7 4.5 19.5M12 8a4 4 0 1 1 0 8 4 4 0 0 1 0-8z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
      <svg class="theme-icon theme-icon-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A7.5 7.5 0 0 1 9.5 4 8 8 0 1 0 20 14.5z" fill="currentColor"/></svg>
      <span id="theme-toggle-label">Dark</span>
    </button>
  </div>
  <h1>Python Programming — External Lab Questions</h1>
  <p class="sub">Version {html.escape(BANK_VERSION)} · Last updated {html.escape(updated)} · 2026-27 · {len(active)} active · Easy {counts["Easy"]} · Medium {counts["Medium"]} · Difficult {counts["Difficult"]} · Skipped (validation) {len(skipped)} · Held (quota) {len(held)} · Needs input {len(needs_input)} · bookmark to mark · Copy for portal pastes Task/Input/Output text</p>
  <nav class="tabs" aria-label="Question views">
    {"".join(tabs)}
  </nav>
  {"".join(views)}
  <template id="export-template">{export_body}</template>
  <section class="marked-view" id="view-marked" data-view="marked" hidden>
    <p class="view-summary">Marked questions</p>
    <div class="marked-toolbar">
      <button type="button" class="copy-marked" id="copy-marked">Copy numbers and comments</button>
    </div>
    <div id="marked-list"></div>
    <p class="marked-empty" id="marked-empty">No marked questions yet. Tap the bookmark icon on any question.</p>
  </section>
  <script>
    const STORAGE_KEY = "pp-external-lab-marks-v1";
    const THEME_KEY = "pp-external-lab-theme-v1";
    const tabs = document.querySelectorAll(".tab");
    const views = document.querySelectorAll(".level-view, .marked-view");
    const markedCount = document.getElementById("marked-count");
    const markedList = document.getElementById("marked-list");
    const markedEmpty = document.getElementById("marked-empty");
    const copyMarkedBtn = document.getElementById("copy-marked");
    const themeToggle = document.getElementById("theme-toggle");
    const themeToggleLabel = document.getElementById("theme-toggle-label");
    const exportBtn = document.getElementById("export-btn");
    const exportTemplate = document.getElementById("export-template");

    function currentTheme() {{
      return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    }}

    function applyTheme(theme) {{
      document.documentElement.setAttribute("data-theme", theme);
      try {{
        localStorage.setItem(THEME_KEY, theme);
      }} catch (error) {{}}
      themeToggleLabel.textContent = theme === "dark" ? "Light" : "Dark";
      themeToggle.setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
    }}

    applyTheme(currentTheme());
    themeToggle.addEventListener("click", () => {{
      applyTheme(currentTheme() === "dark" ? "light" : "dark");
    }});

    function openExport() {{
      const bodyHtml = exportTemplate ? exportTemplate.innerHTML : "";
      const win = window.open("", "_blank");
      if (!win) {{
        alert("Pop-up blocked. Allow pop-ups to export.");
        return;
      }}
      win.document.write(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>External Lab Questions</title>
  <style>
    @page {{
      size: A4 portrait;
      margin: 16mm 14mm 18mm 14mm;
      @bottom-center {{
        content: counter(page);
        font-family: "Palatino Linotype", Palatino, "Book Antiqua", "Times New Roman", Times, serif;
        font-size: 9pt;
        color: #333;
      }}
    }}
    html, body {{ height: auto; }}
    * {{
      box-sizing: border-box;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    body {{
      margin: 0;
      padding: 12mm 10mm;
      color: #111;
      background: #fff;
      font-family: "Palatino Linotype", Palatino, "Book Antiqua", "Times New Roman", Times, serif;
      font-size: 12pt;
      line-height: 1.5;
      text-rendering: optimizeLegibility;
    }}
    .toolbar {{
      position: sticky;
      top: 0;
      z-index: 2;
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      padding: 0 0 12px;
      background: #fff;
    }}
    .toolbar button {{
      min-height: 40px;
      padding: 8px 14px;
      border: 1px solid #888;
      border-radius: 0;
      background: #f7f7f7;
      font: 600 0.9rem "Segoe UI", Tahoma, sans-serif;
      cursor: pointer;
    }}
    .sheet-header {{
      text-align: center;
      margin: 0 0 14pt;
      padding: 0 0 10pt;
      border-bottom: 2.5px double #222;
    }}
    .sheet-header .subject {{
      font-size: 13pt;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      margin: 0 0 4pt;
    }}
    .sheet-header .paper-title {{
      font-size: 11.5pt;
      font-weight: 600;
      margin: 0 0 4pt;
    }}
    .sheet-header .paper-meta {{
      font-size: 10.5pt;
      font-weight: 600;
      margin: 0;
      color: #222;
    }}
    .instructions {{
      margin: 0 0 14pt;
      padding: 8pt 10pt;
      border: 1px solid #888;
      font-size: 10pt;
      line-height: 1.35;
    }}
    .instructions h2 {{
      font-size: 11pt;
      font-weight: 700;
      margin: 0 0 6pt;
      text-align: center;
      letter-spacing: 0.02em;
    }}
    .instructions ol {{
      margin: 0;
      padding-left: 1.35em;
    }}
    .instructions li {{
      margin: 0 0 3pt;
    }}
    .instructions code {{
      font-family: Consolas, "Courier New", monospace;
      font-weight: 700;
      font-size: 0.95em;
    }}
    .eq {{
      margin: 0 0 18pt;
      padding: 0;
    }}
    .elevel {{
      margin: 0 0 8pt;
      font-size: 11pt;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}
    .eq-heading {{
      font-size: 12.5pt;
      font-weight: 700;
      margin: 0 0 10pt;
      padding: 0 0 4pt;
      border-bottom: 1px solid #999;
    }}
    .eid {{
      margin-left: 0.5em;
      font-weight: 600;
      font-size: 11pt;
      color: #333;
      font-family: Consolas, "Courier New", monospace;
    }}
    .elabel {{
      margin: 10pt 0 4pt;
      font-size: 10pt;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: #333;
    }}
    .eprose {{
      text-align: justify;
      hyphens: auto;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      word-wrap: break-word;
    }}
    .eprose code {{
      font-family: Consolas, "Courier New", monospace;
      font-weight: 700;
      font-size: 0.95em;
    }}
    .esample {{
      margin: 0;
      padding: 7pt 8pt;
      border: 1px solid #bbb;
      background: #f7f7f7;
      font-family: Consolas, "Courier New", monospace;
      font-size: 10pt;
      line-height: 1.4;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      word-break: break-word;
    }}
    @media print {{
      .toolbar {{ display: none !important; }}
      body {{
        padding: 0;
        font-size: 11.5pt;
        line-height: 1.45;
      }}
      .sheet-header {{
        border-bottom-color: #000;
        margin-bottom: 10pt;
      }}
      .instructions {{
        font-size: 9.5pt;
        margin-bottom: 0;
        break-inside: avoid;
        page-break-inside: avoid;
      }}
      .eq {{
        break-before: page;
        page-break-before: always;
        break-inside: avoid;
        page-break-inside: avoid;
        margin: 0;
      }}
      .eq-heading {{
        break-after: avoid-page;
        page-break-after: avoid;
      }}
      .elabel {{
        break-after: avoid;
        page-break-after: avoid;
      }}
      .esample {{
        background: #f2f2f2;
        border-color: #999;
      }}
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <button type="button" onclick="window.print()">Print / Save PDF</button>
  </div>
  ${{bodyHtml}}
</body>
</html>`);
      win.document.close();
    }}

    exportBtn.addEventListener("click", openExport);

    function loadMarks() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        const data = raw ? JSON.parse(raw) : {{}};
        return data && typeof data === "object" ? data : {{}};
      }} catch (error) {{
        return {{}};
      }}
    }}

    function saveMarks(data) {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    }}

    let marks = loadMarks();

    function markedIds() {{
      return Object.keys(marks).sort((a, b) => a.localeCompare(b, undefined, {{ numeric: true }}));
    }}

    function flashCopied(button, label) {{
      const original = button.dataset.label || label || button.textContent;
      button.dataset.label = original;
      button.textContent = "Copied";
      button.classList.add("copied");
      setTimeout(() => {{
        button.textContent = button.dataset.label;
        button.classList.remove("copied");
      }}, 1200);
    }}

    async function copyText(text, button, label) {{
      try {{
        await navigator.clipboard.writeText(text);
      }} catch (error) {{
        const area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.left = "-9999px";
        document.body.appendChild(area);
        area.focus();
        area.select();
        document.execCommand("copy");
        area.remove();
      }}
      flashCopied(button, label);
    }}

    function syncMarkButtons() {{
      document.querySelectorAll("button.mark").forEach((button) => {{
        const qid = button.dataset.qid;
        const on = Boolean(marks[qid]);
        button.setAttribute("aria-pressed", on ? "true" : "false");
        button.title = on ? "Unmark question" : "Mark question";
        const article = button.closest(".q");
        if (article) article.classList.toggle("is-marked", on);
      }});
      markedCount.textContent = String(markedIds().length);
    }}

    function renderMarkedView() {{
      const ids = markedIds();
      markedList.innerHTML = "";
      markedEmpty.hidden = ids.length > 0;
      copyMarkedBtn.disabled = ids.length === 0;
      ids.forEach((qid) => {{
        const source = document.querySelector(
          `.level-view[data-view="easy"] article.q[data-qid="${{qid}}"], .level-view[data-view="medium"] article.q[data-qid="${{qid}}"], .level-view[data-view="difficult"] article.q[data-qid="${{qid}}"], .level-view[data-view="needs-input"] article.q[data-qid="${{qid}}"], .level-view[data-view="skipped"] article.q[data-qid="${{qid}}"], .level-view[data-view="held"] article.q[data-qid="${{qid}}"]`
        );
        if (!source) return;
        const card = source.cloneNode(true);
        card.querySelectorAll("[id]").forEach((el) => {{
          el.id = `marked-${{el.id}}`;
        }});
        card.querySelectorAll("button.copy").forEach((button) => {{
          button.classList.add("copy-marked-item");
          button.removeAttribute("data-target");
          button.dataset.qid = qid;
          button.textContent = "Copy number & comment";
          button.dataset.label = "Copy number & comment";
        }});
        const commentWrap = document.createElement("div");
        commentWrap.className = "comment-wrap";
        commentWrap.innerHTML = `<label for="comment-${{qid}}">Comment</label>`;
        const comment = document.createElement("textarea");
        comment.className = "comment";
        comment.id = `comment-${{qid}}`;
        comment.rows = 3;
        comment.placeholder = "Write a note for this marked question";
        comment.value = marks[qid].comment || "";
        comment.addEventListener("input", () => {{
          if (!marks[qid]) return;
          marks[qid].comment = comment.value;
          saveMarks(marks);
        }});
        commentWrap.appendChild(comment);
        card.appendChild(commentWrap);
        markedList.appendChild(card);
      }});
      syncMarkButtons();
    }}

    function showView(name) {{
      tabs.forEach((tab) => tab.classList.toggle("active", tab.dataset.view === name));
      views.forEach((view) => {{
        view.hidden = view.dataset.view !== name;
      }});
      if (name === "marked") renderMarkedView();
    }}

    tabs.forEach((tab) => {{
      tab.addEventListener("click", () => showView(tab.dataset.view));
    }});

    document.addEventListener("click", async (event) => {{
      const markBtn = event.target.closest("button.mark");
      if (markBtn) {{
        const qid = markBtn.dataset.qid;
        if (marks[qid]) {{
          delete marks[qid];
        }} else {{
          marks[qid] = {{ comment: "" }};
        }}
        saveMarks(marks);
        syncMarkButtons();
        const markedTab = document.querySelector('.tab[data-view="marked"]');
        if (markedTab && markedTab.classList.contains("active")) {{
          renderMarkedView();
        }} else {{
          markedCount.textContent = String(markedIds().length);
        }}
        return;
      }}

      const markedItemCopy = event.target.closest("button.copy-marked-item");
      if (markedItemCopy) {{
        const qid = markedItemCopy.dataset.qid;
        const comment = ((marks[qid] && marks[qid].comment) || "").trim();
        const text = comment ? `${{qid}}: ${{comment}}` : qid;
        await copyText(text, markedItemCopy, "Copy number & comment");
        return;
      }}

      const copyBtn = event.target.closest("button.copy");
      if (copyBtn) {{
        const target = document.getElementById(copyBtn.dataset.target);
        if (!target) return;
        await copyText(target.value, copyBtn, "Copy for portal");
        return;
      }}
    }});

    copyMarkedBtn.addEventListener("click", async () => {{
      const ids = markedIds();
      if (!ids.length) return;
      const text = ids.map((qid) => {{
        const comment = (marks[qid].comment || "").trim();
        return comment ? `${{qid}}: ${{comment}}` : qid;
      }}).join("\\n");
      await copyText(text, copyMarkedBtn, "Copy numbers and comments");
    }});

    syncMarkButtons();
  </script>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT} ({len(questions)} questions)")


if __name__ == "__main__":
    main()
