# -*- coding: utf-8 -*-
"""Build external_lab_questions_review.html from questions + examiner reviews."""
import html as H
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML_SRC = ROOT / "external_lab_questions.html"
QJ = ROOT / "questions.json"
OUT = ROOT / "external_lab_questions_review.html"

# Review data keyed by question id
# status: approved | needs_modification | rejected
REVIEWS = {
    "LAB-004": {
        "status": "approved",
        "issues": "None material.",
        "revised": None,
        "justification": "Clear I/O; Unit I; Easy; objectively checkable.",
    },
    "LAB-005": {
        "status": "needs_modification",
        "issues": "“Difference” not defined as `a - b` (vs absolute difference). Ambiguous if `a < b`.",
        "revised": """Task:
Write a Python program that reads two floating-point numbers `a` and `b`, computes sum (`a + b`), difference (`a - b`), product (`a * b`) and average (`(a + b) / 2`), and prints the results.

Input:
12.5
7.5

Output:
Sum: 20.0
Difference: 5.0
Product: 93.75
Average: 10.0""",
        "justification": "Preserves intent; removes ambiguity for assessment.",
    },
    "LAB-006": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Types and arithmetic match sample; Easy; Unit I.",
    },
    "LAB-007": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Formula and output exact; feasible and assessable.",
    },
    "LAB-008": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Classic Unit I swap; sample I/O sufficient.",
    },
    "LAB-009": {
        "status": "needs_modification",
        "issues": "Task does not state floating-point inputs, but sample expects `15.0` / `16.0`.",
        "revised": """Task:
Write a Python program that reads floating-point `length` and `breadth`, computes area as `length * breadth` and perimeter as `2 * (length + breadth)`, and prints both.

Input:
5
3

Output:
Area: 15.0
Perimeter: 16.0""",
        "justification": "Completeness for matching float output.",
    },
    "LAB-010": {
        "status": "approved",
        "issues": "Division sample uses Python float repr (`3.3333333333333335`) — correct if students print `a / b` directly.",
        "revised": None,
        "justification": "All operators specified; objectively testable.",
    },
    "LAB-011": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Simple Boolean even-check; Easy.",
    },
    "LAB-012": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Six relational results fully specified by sample order.",
    },
    "LAB-013": {
        "status": "approved",
        "issues": "Only “Eligible” sample; “Not eligible” wording is clear from task.",
        "revised": None,
        "justification": "Logical operators; Easy; assessable.",
    },
    "LAB-014": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Membership operators; clear.",
    },
    "LAB-015": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Identity operators demonstrated correctly via alias vs copy.",
    },
    "LAB-016": {
        "status": "approved",
        "issues": "Exact note text must match sample (acceptable for lab portal).",
        "revised": None,
        "justification": "Precedence intent clear; Easy.",
    },
    "LAB-017": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "SI formula given; output matches.",
    },
    "LAB-018": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Amount/CI formulas correct; Easy.",
    },
    "LAB-019": {
        "status": "approved",
        "issues": "Exact parenthetical note must match sample.",
        "revised": None,
        "justification": "Precedence vs parentheses; assessable.",
    },
    "LAB-020": {
        "status": "approved",
        "issues": "Formula uses `/`, so sum is float (`55.0`) — consistent with sample.",
        "revised": None,
        "justification": "Unit I formula task; Easy.",
    },
    "EASY-021": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Straightforward square/cube.",
    },
    "EASY-022": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "`pi = 3.14` fixed; sample arithmetic correct.",
    },
    "EASY-023": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Clear average of three floats.",
    },
    "EASY-024": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Floor division and remainder; Easy.",
    },
    "EASY-025": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Square area/perimeter; clear.",
    },
    "EASY-026": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Simple conversion; Easy.",
    },
    "EASY-027": {
        "status": "needs_modification",
        "issues": "Completeness/clarity — reading Booleans via `bool(input())` makes `bool(\"False\")` → `True`. How to parse `True`/`False` text is unspecified.",
        "revised": """Task:
Write a Python program that reads two lines containing the text `True` or `False`. Convert each line to a Boolean by treating the line as True only when it equals `True` (for example, `p = input() == "True"`). Then evaluate `p and q`, `p or q` and `not p`, and print all three results.

Input:
True
False

Output:
p and q: False
p or q: True
not p: False""",
        "justification": "Fixes a common Easy-level trap without changing intent.",
    },
    "EASY-028": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Last digit via `%`; Easy.",
    },
    "EASY-029": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Conversion formula and sample are consistent.",
    },
    "EASY-030": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Cube volume; Easy.",
    },
    "EASY-031": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "`ord` is within Unit I type/character basics used in the course.",
    },
    "EASY-032": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "`round(value, 2)`; clear.",
    },
    "EASY-033": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Absolute difference; Easy.",
    },
    "LAB-022": {
        "status": "needs_modification",
        "issues": "Difficulty — positive/negative/zero is Easy, not Medium.",
        "revised": "Reclassify as Easy. Keep wording and sample unchanged.",
        "justification": "Same concept appears as early Unit II; overstated difficulty.",
    },
    "LAB-023": {
        "status": "approved",
        "issues": "None (nested `if` required).",
        "revised": None,
        "justification": "Matches Unit II nested-if largest; Medium OK.",
    },
    "LAB-024": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Symmetric to LAB-023; Medium OK.",
    },
    "LAB-025": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Leap-year rule fully stated; Medium OK.",
    },
    "LAB-026": {
        "status": "needs_modification",
        "issues": "Difficulty — single `if` voting check is Easy.",
        "revised": "Reclassify as Easy. Keep wording unchanged.",
        "justification": "Too light for Medium band.",
    },
    "LAB-027": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Grade ladder complete; Medium OK.",
    },
    "LAB-028": {
        "status": "approved",
        "issues": "None (`1` treated as not prime).",
        "revised": None,
        "justification": "Prime check; Medium appropriate.",
    },
    "LAB-029": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Validity rule complete; Medium OK.",
    },
    "LAB-030": {
        "status": "needs_modification",
        "issues": "Difficulty — print 1..N with labels is Easy.",
        "revised": "Reclassify as Easy. Keep wording unchanged.",
        "justification": "Overstated for Medium.",
    },
    "LAB-031": {
        "status": "approved",
        "issues": "None (absolute value for digits).",
        "revised": None,
        "justification": "Digit sum; Medium OK.",
    },
    "LAB-032": {
        "status": "approved",
        "issues": "None (leading zeros rule stated).",
        "revised": None,
        "justification": "Reverse number; Medium OK.",
    },
    "LAB-033": {
        "status": "approved",
        "issues": "None (`x` spacing matches sample).",
        "revised": None,
        "justification": "Multiplication table; Medium OK.",
    },
    "LAB-034": {
        "status": "approved",
        "issues": "None (`0! = 1` stated).",
        "revised": None,
        "justification": "Factorial; Medium OK.",
    },
    "LAB-035": {
        "status": "approved",
        "issues": "None (`Prime: none` edge case good).",
        "revised": None,
        "justification": "Primes in range; Medium OK.",
    },
    "LAB-036": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Largest of N; Medium OK.",
    },
    "LAB-037": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Sum/average of N floats; Medium OK.",
    },
    "LAB-038": {
        "status": "approved",
        "issues": "None (`F1=0`, `F2=1` stated).",
        "revised": None,
        "justification": "Fibonacci; Medium OK.",
    },
    "LAB-039": {
        "status": "approved",
        "issues": "None (3-digit Armstrong constrained).",
        "revised": None,
        "justification": "Medium OK; assessable.",
    },
    "LAB-040": {
        "status": "approved",
        "issues": "None (single-digit rule stated).",
        "revised": None,
        "justification": "Palindrome number; Medium OK.",
    },
    "LAB-041": {
        "status": "approved",
        "issues": "Near duplicate of LAB-033 except `while` — acceptable if both may appear in a bank.",
        "revised": None,
        "justification": "Tests while-loop table; Medium OK.",
    },
    "LAB-042": {
        "status": "approved",
        "issues": "None (`0` has 1 digit stated).",
        "revised": None,
        "justification": "Digit count; Medium OK.",
    },
    "LAB-052": {
        "status": "approved",
        "issues": "None (last-name length assumption stated).",
        "revised": None,
        "justification": "Concat/repeat/slice; Medium OK.",
    },
    "LAB-053": {
        "status": "approved",
        "issues": "None (length 15 and preserved spaces match sample).",
        "revised": None,
        "justification": "String methods; Medium OK.",
    },
    "LAB-054": {
        "status": "approved",
        "issues": "None (case/spaces ignored stated).",
        "revised": None,
        "justification": "String palindrome; Medium OK.",
    },
    "LAB-055": {
        "status": "needs_modification",
        "issues": "Difficulty — string reverse is Easy.",
        "revised": "Reclassify as Easy. Keep wording unchanged.",
        "justification": "Overstated for Medium.",
    },
    "LAB-056": {
        "status": "approved",
        "issues": "None (non-letters like `!` excluded via “other letters”).",
        "revised": None,
        "justification": "Counts match sample; Medium OK.",
    },
    "LAB-058": {
        "status": "needs_modification",
        "issues": "Syllabus alignment — Unit II string topic, but required output is a dictionary repr (Unit IV). Also couples assessment to dict formatting.",
        "revised": """Task:
Write a Python program that reads a string, counts how many times each character appears while ignoring the space character `' '`, and prints each character with its count. Counting is case-sensitive. Print characters in first-occurrence order, one per line, as `<character>:<count>`.

Input:
hello world

Output:
h:1
e:1
l:3
o:2
w:1
r:1
d:1""",
        "justification": "Same intent; stays in Unit II string manipulation; clearer marking.",
    },
    "LAB-059": {
        "status": "approved",
        "issues": "None (anagrams via sorting/counting without dict display).",
        "revised": None,
        "justification": "Medium OK for Unit II.",
    },
    "LAB-060": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "List create/traverse; Medium OK.",
    },
    "LAB-061": {
        "status": "approved",
        "issues": "Scaffolding is heavy but still assessable; input guarantees `20` for `remove`.",
        "revised": None,
        "justification": "List operations sequence; Medium OK.",
    },
    "LAB-062": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Max/min of list; Medium OK.",
    },
    "LAB-063": {
        "status": "approved",
        "issues": "None (order-preserving unique).",
        "revised": None,
        "justification": "Medium OK.",
    },
    "LAB-065": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Tuple create/access; Medium OK.",
    },
    "LAB-066": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Concat/slice/unpack; Medium OK.",
    },
    "LAB-067": {
        "status": "needs_modification",
        "issues": "Difficulty — unpacking swap is Easy; overlaps Unit I swap.",
        "revised": "Reclassify as Easy. Keep wording unchanged.",
        "justification": "Overstated Medium.",
    },
    "LAB-068": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "List→tuple then max/min; Medium OK.",
    },
    "LAB-069": {
        "status": "needs_modification",
        "issues": "Assessment — sample shows one set order, but set display order is not stable; “order does not matter” conflicts with exact sample matching.",
        "revised": """Task:
Write a Python program that reads three course codes into empty set `set_a` and three course codes into empty set `set_b`, then computes the union, the intersection and the difference `set_a - set_b`. Print each result as a sorted list of elements.

Input:
PY101
MA102
CS103
MA102
CS103
EN104

Output:
Union: ['CS103', 'EN104', 'MA102', 'PY101']
Intersection: ['CS103', 'MA102']
Difference: ['PY101']""",
        "justification": "Objective marking without changing set concepts.",
    },
    "LAB-070": {
        "status": "needs_modification",
        "issues": "Assessment — `Values: {1, 3}` order can vary.",
        "revised": """Keep the same set operations. Change the final print to a sorted list:

Values: [1, 3]

(Keep `Contains 3: True` unchanged.)""",
        "justification": "Same set operations; objective output.",
    },
    "LAB-071": {
        "status": "approved",
        "issues": "None (count only — no set order issue).",
        "revised": None,
        "justification": "Unique via set; Medium OK.",
    },
    "LAB-072": {
        "status": "needs_modification",
        "issues": "Completeness — sample shows float outputs; task should state floating-point `length`/`breadth`.",
        "revised": "Add “reads floating-point `length` and `breadth`” to the task; keep formula and sample.",
        "justification": "Matches expected `15.0` / `16.0`.",
    },
    "LAB-046": {
        "status": "approved",
        "issues": "None (spacing rules precise).",
        "revised": None,
        "justification": "Pattern; Difficult appropriate.",
    },
    "LAB-047": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Inverted triangle; Difficult OK.",
    },
    "LAB-048": {
        "status": "approved",
        "issues": "None (leading spaces exact).",
        "revised": None,
        "justification": "Centred number pyramid; Difficult OK.",
    },
    "LAB-050": {
        "status": "approved",
        "issues": "None (left-aligned Pascal; no trailing spaces).",
        "revised": None,
        "justification": "Difficult OK; feasible.",
    },
    "LAB-051": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Floyd’s triangle; Difficult OK.",
    },
    "LAB-073": {
        "status": "approved",
        "issues": "None (default/positional/keyword calls specified).",
        "revised": None,
        "justification": "Unit III function args; Difficult OK.",
    },
    "LAB-076": {
        "status": "approved",
        "issues": "None (recursive definition given).",
        "revised": None,
        "justification": "Recursive factorial; Difficult OK.",
    },
    "LAB-077": {
        "status": "approved",
        "issues": "None (`fib(0)`..`fib(n-1)` clear).",
        "revised": None,
        "justification": "Recursive Fibonacci; Difficult OK.",
    },
    "LAB-078": {
        "status": "approved",
        "issues": "None (Euclidean recurrence given).",
        "revised": None,
        "justification": "Recursive GCD; Difficult OK.",
    },
    "LAB-080": {
        "status": "needs_modification",
        "issues": "(1) Difficulty — dictionary lookup is Medium. (2) Completeness — exact “not found” message unspecified.",
        "revised": """Task:
Write a Python program that uses `grocery = {"rice": 60, "oil": 140, "sugar": 45}`, reads an item name and an integer quantity, and prints the payable amount if the item exists, or prints exactly `Item not found`. The payable amount is price times quantity.

Input:
oil
2

Output:
Payable: 280

(Also reclassify as Medium.)""",
        "justification": "Completeness + fair difficulty.",
    },
    "LAB-081": {
        "status": "needs_modification",
        "issues": "Difficulty — dictionary methods walkthrough is Medium, not Difficult.",
        "revised": "Reclassify as Medium. Keep wording/sample.",
        "justification": "Aligns difficulty with content.",
    },
    "LAB-082": {
        "status": "approved",
        "issues": "None (lowercase + first-occurrence order stated).",
        "revised": None,
        "justification": "Word frequency; Difficult OK.",
    },
    "LAB-084": {
        "status": "needs_modification",
        "issues": "Difficulty — create and iterate a 3-entry dict is Medium.",
        "revised": "Reclassify as Medium. Keep wording/sample.",
        "justification": "Difficulty mismatch.",
    },
    "LAB-088": {
        "status": "needs_modification",
        "issues": "(1) Difficulty — nested-dict lookup is Medium. (2) Assessment — full nested `dict` repr is brittle (spacing/quotes).",
        "revised": "Reclassify as Medium. Prefer printing lookup only (or fixed fields); keep `Student: ...` / `Student: Not found`, and drop or simplify the full `Records:` dump if portal auto-matches stdout.",
        "justification": "Same nested-dict intent; fairer marking.",
    },
    "LAB-095": {
        "status": "approved",
        "issues": "None (`b ≠ 0` assumed when conversion succeeds).",
        "revised": None,
        "justification": "`ValueError` only; Difficult OK.",
    },
    "LAB-096": {
        "status": "approved",
        "issues": "None (separate excepts; messages exact).",
        "revised": None,
        "justification": "Multiple exceptions; Difficult OK.",
    },
    "LAB-097": {
        "status": "approved",
        "issues": "None (`else`/`finally` roles clear).",
        "revised": None,
        "justification": "Full try structure; Difficult OK.",
    },
    "LAB-098": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Distinct `ValueError`/`ZeroDivisionError`; Difficult OK.",
    },
    "LAB-099": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "`raise` + catch; Difficult OK.",
    },
    "LAB-100": {
        "status": "approved",
        "issues": "None (custom exception named and messaged).",
        "revised": None,
        "justification": "Difficult OK.",
    },
    "LAB-101": {
        "status": "approved",
        "issues": "None (loop-until-valid clear).",
        "revised": None,
        "justification": "Robust input; Difficult OK; feasible.",
    },
    "LAB-102": {
        "status": "approved",
        "issues": "None (construction without `__init__` shown).",
        "revised": None,
        "justification": "Class/object basics; Difficult band OK for Unit V.",
    },
    "LAB-103": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Constructor; Unit V Difficult OK.",
    },
    "LAB-104": {
        "status": "approved",
        "issues": "None (instance/class/static specified).",
        "revised": None,
        "justification": "Difficult OK.",
    },
    "LAB-105": {
        "status": "approved",
        "issues": "None (public/protected/private + getter).",
        "revised": None,
        "justification": "Encapsulation; Difficult OK.",
    },
    "LAB-106": {
        "status": "approved",
        "issues": "None (valid then invalid `set_marks` order clear).",
        "revised": None,
        "justification": "Getter/setter validation; Difficult OK.",
    },
    "LAB-107": {
        "status": "approved",
        "issues": "None.",
        "revised": None,
        "justification": "Single inheritance; Difficult OK.",
    },
    "LAB-108": {
        "status": "needs_modification",
        "issues": "Practical feasibility — two full inheritance demos (multiple + multilevel) in one question is heavy for typical lab exam time.",
        "revised": "Keep one of the two demos (multiple inheritance or multilevel), with the same I/O style for the chosen part. If both concepts must be tested, split into two questions.",
        "justification": "Preserves OOP inheritance intent; improves time feasibility and clearer marking.",
    },
    "LAB-110": {
        "status": "needs_modification",
        "issues": "Technical correctness / assessment — `3.14 * 3 * 3` is `28.259999999999998` in Python, but sample shows `28.26`.",
        "revised": """Prefer requiring rounded area for Circle:

... Circle ... area() returns round(3.14 * radius * radius, 2). ...

Output:
Area: 16
Area: 28.26

(Alternatively change the sample to Area: 28.259999999999998.)""",
        "justification": "Sample must match real Python evaluation.",
    },
    "LAB-111": {
        "status": "approved",
        "issues": "None (`__add__` / `__str__` format clear).",
        "revised": None,
        "justification": "Operator overloading; Difficult OK.",
    },
    "LAB-112": {
        "status": "approved",
        "issues": "None (`abc` abstract method; do not instantiate `Shape`).",
        "revised": None,
        "justification": "Abstraction; Difficult OK; feasible.",
    },
}


def esc(s: str) -> str:
    return H.escape(s, quote=True)


def md_lite(s: str) -> str:
    """Minimal `code` → <code> conversion after escape."""
    out = esc(s)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = out.replace("\n", "<br>\n")
    return out


def extract_active():
    text = HTML_SRC.read_text(encoding="utf-8")
    qj = {q["id"]: q for q in json.loads(QJ.read_text(encoding="utf-8"))}
    articles = re.findall(r'<article class="q"([^>]*)>(.*?)</article>', text, re.S)
    active = []
    for attrs, body in articles:
        if 'data-skipped="true"' in attrs:
            continue
        qid = re.search(r'data-qid="([^"]+)"', attrs).group(1)
        level = re.search(r'data-level="([^"]+)"', attrs).group(1)
        ta = re.search(
            r'<textarea[^>]*class="copy-source"[^>]*>(.*?)</textarea>', body, re.S
        )
        copy = H.unescape(ta.group(1)).strip() if ta else ""
        # Prefer visible task/input/output sections if present
        task_m = re.search(
            r'<section class="sec task">.*?<div class="prose">(.*?)</div>', body, re.S
        )
        inp_m = re.search(
            r'<section class="sec input">.*?<div class="sample">(.*?)</div>', body, re.S
        )
        out_m = re.search(
            r'<section class="sec output">.*?<div class="sample">(.*?)</div>', body, re.S
        )
        jq = qj.get(qid, {})
        task = (
            re.sub(r"<[^>]+>", "", task_m.group(1)).strip()
            if task_m
            else jq.get("task", "")
        )
        task = H.unescape(task)
        inp = H.unescape(inp_m.group(1)).strip() if inp_m else (jq.get("input") or "")
        outp = H.unescape(out_m.group(1)).strip() if out_m else (jq.get("output") or "")
        active.append(
            {
                "id": qid,
                "level": level,
                "unit": jq.get("unit", ""),
                "topic": jq.get("topic", ""),
                "task": task,
                "input": inp,
                "output": outp,
                "copy": copy,
            }
        )
    return active


STATUS_LABEL = {
    "approved": "Approved",
    "needs_modification": "Needs Modification",
    "rejected": "Rejected",
}


def render_question(n: int, q: dict) -> str:
    rev = REVIEWS.get(q["id"])
    if not rev:
        rev = {
            "status": "needs_modification",
            "issues": "No review recorded for this question.",
            "revised": None,
            "justification": "Missing from review map.",
        }
    status = rev["status"]
    status_label = STATUS_LABEL[status]
    revised_block = ""
    if rev.get("revised"):
        revised_block = f"""
    <section class="rev-block revised">
      <div class="sec-label">Suggested revision</div>
      <pre class="sample">{esc(rev["revised"])}</pre>
    </section>"""

    return f"""
<article class="q" data-qid="{esc(q["id"])}" data-level="{esc(q["level"])}" data-status="{esc(status)}" data-unit="{esc(str(q["unit"]))}">
  <header class="q-head">
    <div class="q-titles">
      <div class="q-title-row">
        <span class="qnum">#{n}</span>
        <span class="qid">{esc(q["id"])}</span>
        <span class="badge level {esc(q["level"])}">{esc(q["level"].title())}</span>
        <span class="badge status {esc(status)}">{esc(status_label)}</span>
      </div>
      <div class="q-submeta">
        <span>Unit {esc(str(q["unit"]))}</span>
        <span class="dot">·</span>
        <span>{esc(q["topic"])}</span>
      </div>
    </div>
  </header>
  <div class="q-body">
    <section class="sec task">
      <div class="sec-label">Task</div>
      <div class="prose">{md_lite(q["task"]).replace("<br>\n", " ")}</div>
    </section>
    <section class="sec input">
      <div class="sec-label">Input</div>
      <pre class="sample">{esc(q["input"])}</pre>
    </section>
    <section class="sec output">
      <div class="sec-label">Output</div>
      <pre class="sample">{esc(q["output"])}</pre>
    </section>
    <section class="rev-panel">
      <div class="sec-label">Examiner review</div>
      <div class="rev-grid">
        <div><strong>Status</strong><div class="rev-val">{esc(status_label)}</div></div>
        <div><strong>Identified issues</strong><div class="rev-val">{md_lite(rev["issues"])}</div></div>
        <div><strong>Justification</strong><div class="rev-val">{md_lite(rev["justification"])}</div></div>
      </div>
      {revised_block}
    </section>
  </div>
</article>
"""


def build():
    active = extract_active()
    missing = [q["id"] for q in active if q["id"] not in REVIEWS]
    if missing:
        raise SystemExit(f"Missing reviews for: {missing}")

    counts = {"approved": 0, "needs_modification": 0, "rejected": 0}
    for q in active:
        counts[REVIEWS[q["id"]]["status"]] += 1

    by_level = {"easy": [], "medium": [], "difficult": []}
    for i, q in enumerate(active, 1):
        by_level[q["level"]].append((i, q))

    sections = []
    for level in ("easy", "medium", "difficult"):
        items = by_level[level]
        body = "\n".join(render_question(n, q) for n, q in items)
        sections.append(
            f"""
<section class="level-view" id="view-{level}" data-view="{level}">
  <p class="view-summary">{level.title()} · {len(items)} questions</p>
  {body}
</section>
"""
        )

    # Needs modification view
    needs = [(i, q) for i, q in enumerate(active, 1) if REVIEWS[q["id"]]["status"] == "needs_modification"]
    needs_body = "\n".join(render_question(n, q) for n, q in needs)
    sections.append(
        f"""
<section class="level-view" id="view-needs" data-view="needs" hidden>
  <p class="view-summary">Needs Modification · {len(needs)} questions</p>
  {needs_body}
</section>
"""
    )

    # Approved view
    approved = [(i, q) for i, q in enumerate(active, 1) if REVIEWS[q["id"]]["status"] == "approved"]
    approved_body = "\n".join(render_question(n, q) for n, q in approved)
    sections.append(
        f"""
<section class="level-view" id="view-approved" data-view="approved" hidden>
  <p class="view-summary">Approved · {len(approved)} questions</p>
  {approved_body}
</section>
"""
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>2026-27 PP External Lab — Examiner Review</title>
  <style>
    :root {{
      --bg: #eef1f4;
      --bg-elevated: #ffffff;
      --bg-head: #f7f9fb;
      --bg-input: #f3f8ff;
      --bg-output: #f7faf3;
      --bg-review: #fff8f0;
      --bg-revised: #f3eefc;
      --text: #1a1a1a;
      --text-muted: #4a5560;
      --border: #d0d5dc;
      --border-card: #d5dae2;
      --easy-bg: #e8f5e9; --easy-fg: #1b5e20;
      --medium-bg: #e3f2fd; --medium-fg: #0d47a1;
      --difficult-bg: #ffebee; --difficult-fg: #b71c1c;
      --approved-bg: #e8f5e9; --approved-fg: #1b5e20;
      --needs-bg: #fff3e0; --needs-fg: #e65100;
      --rejected-bg: #fce4ec; --rejected-fg: #880e4f;
      --shadow: 0 1px 2px rgba(20, 30, 40, 0.04);
      --code-bg: #eef2f7;
    }}
    html[data-theme="dark"] {{
      --bg: #12151a;
      --bg-elevated: #1c2128;
      --bg-head: #232a33;
      --bg-input: #1a2534;
      --bg-output: #1a2820;
      --bg-review: #2a2418;
      --bg-revised: #241f2e;
      --text: #e8eaed;
      --text-muted: #a8b0ba;
      --border: #303843;
      --border-card: #303843;
      --easy-bg: #1b3a22; --easy-fg: #9ccc9c;
      --medium-bg: #1a2f4a; --medium-fg: #8ab4f8;
      --difficult-bg: #3a1c1c; --difficult-fg: #f2a0a0;
      --approved-bg: #1b3a22; --approved-fg: #9ccc9c;
      --needs-bg: #3a2a18; --needs-fg: #ffb74d;
      --rejected-bg: #3a1a28; --rejected-fg: #f48fb1;
      --code-bg: #2a3340;
      color-scheme: dark;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--text);
      background: var(--bg);
      font-family: Georgia, "Times New Roman", Times, serif;
      font-size: 16px;
      line-height: 1.55;
      padding: 20px clamp(12px, 3vw, 28px) 40px;
      max-width: 920px;
      margin-inline: auto;
    }}
    .topbar {{ display: flex; justify-content: flex-end; margin-bottom: 4px; }}
    .theme-toggle {{
      display: inline-flex; align-items: center; gap: 8px;
      min-height: 40px; padding: 8px 12px;
      border: 1px solid var(--border); border-radius: 10px;
      background: var(--bg-elevated); color: var(--text);
      font: 600 0.85rem "Segoe UI", Tahoma, sans-serif; cursor: pointer;
    }}
    h1 {{ margin: 0 0 6px; text-align: center; font-size: clamp(1.15rem, 4vw, 1.4rem); }}
    .sub {{ margin: 0 0 10px; text-align: center; color: var(--text-muted); font: 0.92rem/1.45 "Segoe UI", Tahoma, sans-serif; }}
    .summary-cards {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;
      margin: 0 0 16px; font-family: "Segoe UI", Tahoma, sans-serif;
    }}
    .summary-cards .card {{
      background: var(--bg-elevated); border: 1px solid var(--border-card);
      border-radius: 12px; padding: 12px 14px; text-align: center;
      box-shadow: var(--shadow);
    }}
    .summary-cards .n {{ font-size: 1.6rem; font-weight: 700; }}
    .summary-cards .l {{ color: var(--text-muted); font-size: 0.85rem; }}
    .summary-cards .card.approved .n {{ color: var(--approved-fg); }}
    .summary-cards .card.needs .n {{ color: var(--needs-fg); }}
    .summary-cards .card.rejected .n {{ color: var(--rejected-fg); }}
    .tabs {{
      display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 18px;
      font-family: "Segoe UI", Tahoma, sans-serif;
    }}
    .tab {{
      border: 1px solid var(--border); background: var(--bg-elevated);
      color: var(--text); border-radius: 999px; padding: 8px 14px;
      font: 600 0.85rem "Segoe UI", Tahoma, sans-serif; cursor: pointer;
    }}
    .tab.active {{ background: #263238; color: #fff; border-color: #263238; }}
    html[data-theme="dark"] .tab.active {{ background: #90a4ae; color: #12151a; }}
    .view-summary {{
      font: 600 0.95rem "Segoe UI", Tahoma, sans-serif;
      color: var(--text-muted); margin: 0 0 12px;
    }}
    .q {{
      background: var(--bg-elevated); border: 1px solid var(--border-card);
      border-radius: 14px; margin: 0 0 16px; box-shadow: var(--shadow);
      overflow: hidden;
    }}
    .q[data-status="needs_modification"] {{ border-color: #ffb74d; }}
    .q[data-status="rejected"] {{ border-color: #f48fb1; }}
    .q-head {{
      display: flex; justify-content: space-between; gap: 12px;
      padding: 12px 16px; background: var(--bg-head); border-bottom: 1px solid var(--border);
    }}
    .q-title-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
    .qnum {{ font: 700 0.85rem "Segoe UI", Tahoma, sans-serif; color: var(--text-muted); }}
    .qid {{ font: 700 1rem "Segoe UI", Tahoma, sans-serif; }}
    .q-submeta {{
      margin-top: 4px; color: var(--text-muted);
      font: 0.85rem "Segoe UI", Tahoma, sans-serif;
    }}
    .dot {{ margin: 0 4px; }}
    .badge {{
      display: inline-block; border-radius: 999px; padding: 3px 10px;
      font: 700 0.72rem/1.3 "Segoe UI", Tahoma, sans-serif; text-transform: uppercase;
      letter-spacing: 0.03em;
    }}
    .badge.level.easy {{ background: var(--easy-bg); color: var(--easy-fg); }}
    .badge.level.medium {{ background: var(--medium-bg); color: var(--medium-fg); }}
    .badge.level.difficult {{ background: var(--difficult-bg); color: var(--difficult-fg); }}
    .badge.status.approved {{ background: var(--approved-bg); color: var(--approved-fg); }}
    .badge.status.needs_modification {{ background: var(--needs-bg); color: var(--needs-fg); }}
    .badge.status.rejected {{ background: var(--rejected-bg); color: var(--rejected-fg); }}
    .q-body {{ padding: 14px 16px 16px; }}
    .sec {{ margin: 0 0 12px; }}
    .sec-label {{
      font: 700 0.78rem/1.2 "Segoe UI", Tahoma, sans-serif;
      text-transform: uppercase; letter-spacing: 0.04em;
      color: var(--text-muted); margin: 0 0 6px;
    }}
    .sec.input .sec-label {{ color: #1565c0; }}
    .sec.output .sec-label {{ color: #2e7d32; }}
    html[data-theme="dark"] .sec.input .sec-label {{ color: #7eb6ff; }}
    html[data-theme="dark"] .sec.output .sec-label {{ color: #8fd19a; }}
    .prose {{ white-space: normal; }}
    .prose code, .rev-val code, pre code {{
      font-family: Consolas, "Courier New", monospace;
      font-size: 0.92em; background: var(--code-bg); padding: 0.05em 0.35em;
      border-radius: 4px;
    }}
    pre.sample {{
      margin: 0; padding: 10px 12px; border-radius: 10px;
      border: 1px solid var(--border); white-space: pre-wrap; word-break: break-word;
      font-family: Consolas, "Courier New", monospace; font-size: 0.9rem;
      background: var(--bg-input);
    }}
    .sec.output pre.sample {{ background: var(--bg-output); }}
    .rev-panel {{
      margin-top: 14px; padding: 12px; border-radius: 12px;
      background: var(--bg-review); border: 1px solid #ffcc80;
    }}
    html[data-theme="dark"] .rev-panel {{ border-color: #8d6e41; }}
    .rev-grid {{ display: grid; gap: 10px; font-family: "Segoe UI", Tahoma, sans-serif; font-size: 0.92rem; }}
    .rev-grid strong {{ display: block; color: var(--text-muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 3px; }}
    .rev-val {{ color: var(--text); }}
    .rev-block.revised {{
      margin-top: 12px; padding-top: 10px; border-top: 1px dashed #c9a06a;
    }}
    .rev-block.revised pre.sample {{ background: var(--bg-revised); }}
    .notes {{
      margin: 18px 0 0; padding: 14px 16px; border-radius: 12px;
      background: var(--bg-elevated); border: 1px solid var(--border-card);
      font-family: "Segoe UI", Tahoma, sans-serif; font-size: 0.92rem;
    }}
    .notes h2 {{ margin: 0 0 8px; font-size: 1rem; }}
    .notes ul {{ margin: 0; padding-left: 1.2rem; }}
    .notes li {{ margin: 0 0 6px; }}
    @media (max-width: 640px) {{
      .summary-cards {{ grid-template-columns: 1fr; }}
    }}
    @media print {{
      .topbar, .tabs {{ display: none; }}
      .level-view[hidden] {{ display: block !important; }}
      .q {{ break-inside: avoid; }}
      body {{ max-width: none; background: #fff; color: #000; }}
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <button type="button" class="theme-toggle" id="theme-toggle" aria-label="Toggle dark mode">
      <span id="theme-toggle-label">Dark</span>
    </button>
  </div>
  <h1>Python Programming — External Lab Examiner Review</h1>
  <p class="sub">2026-27 · 101 active questions reviewed · Skipped questions excluded · Criteria: technical correctness, clarity, completeness, syllabus alignment, difficulty, feasibility, assessment</p>

  <div class="summary-cards">
    <div class="card approved"><div class="n">{counts["approved"]}</div><div class="l">Approved</div></div>
    <div class="card needs"><div class="n">{counts["needs_modification"]}</div><div class="l">Needs Modification</div></div>
    <div class="card rejected"><div class="n">{counts["rejected"]}</div><div class="l">Rejected</div></div>
  </div>

  <nav class="tabs" aria-label="Review views">
    <button type="button" class="tab active" data-view="easy">Easy ({len(by_level["easy"])})</button>
    <button type="button" class="tab" data-view="medium">Medium ({len(by_level["medium"])})</button>
    <button type="button" class="tab" data-view="difficult">Difficult ({len(by_level["difficult"])})</button>
    <button type="button" class="tab" data-view="needs">Needs Modification ({len(needs)})</button>
    <button type="button" class="tab" data-view="approved">Approved ({len(approved)})</button>
  </nav>

  {"".join(sections)}

  <aside class="notes">
    <h2>Cross-cutting notes</h2>
    <ul>
      <li>Difficulty banding is mixed: some Medium items are Unit I–II Easy; some Difficult dict tasks are Medium. Prefer reclassification where flagged.</li>
      <li>Set / dict repr samples are fragile for automated stdout checks — prefer sorted lists or field-wise prints.</li>
      <li>Skipped items (break/continue/pass, diamond, <code>*args</code>/<code>**kwargs</code>/scope/lambda, comprehensions, file I/O, modules/packages) are sensible exclusions for a timed external lab.</li>
      <li>No question was Rejected; flagged issues are fixable while preserving original intent.</li>
    </ul>
  </aside>

  <script>
    (function () {{
      const root = document.documentElement;
      const key = "pp-lab-review-theme";
      const saved = localStorage.getItem(key);
      if (saved === "dark" || (!saved && matchMedia("(prefers-color-scheme: dark)").matches)) {{
        root.setAttribute("data-theme", "dark");
        document.getElementById("theme-toggle-label").textContent = "Light";
      }}
      document.getElementById("theme-toggle").addEventListener("click", () => {{
        const dark = root.getAttribute("data-theme") === "dark";
        if (dark) {{
          root.removeAttribute("data-theme");
          localStorage.setItem(key, "light");
          document.getElementById("theme-toggle-label").textContent = "Dark";
        }} else {{
          root.setAttribute("data-theme", "dark");
          localStorage.setItem(key, "dark");
          document.getElementById("theme-toggle-label").textContent = "Light";
        }}
      }});

      const tabs = [...document.querySelectorAll(".tab")];
      const views = [...document.querySelectorAll(".level-view")];
      tabs.forEach((tab) => {{
        tab.addEventListener("click", () => {{
          const view = tab.dataset.view;
          tabs.forEach((t) => t.classList.toggle("active", t === tab));
          views.forEach((v) => {{
            v.hidden = v.dataset.view !== view;
          }});
          window.scrollTo({{ top: 0, behavior: "smooth" }});
        }});
      }});
    }})();
  </script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(
        f"Approved={counts['approved']} Needs={counts['needs_modification']} Rejected={counts['rejected']} Total={len(active)}"
    )


if __name__ == "__main__":
    build()
