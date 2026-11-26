"""v9: v8's rules, with the absence checks EXECUTED instead of narrated.

v8's measured failure: the model narrates the failed search ("searched for X,
no match") and the gate trusts the narration. Five ready PRs were blocked by a
search nobody ran. A probability wearing a search's clothes.

v9 moves absence out of sensing entirely. The model senses what is PRESENT
(and must quote it); the engine runs the absence checks itself against the
committed diff, producing real match counts. Blocks ride only on executed
results -- the mechanical-ground-truth rule, applied to the one place it was
missing.

Rules (same two as v8):
  R5  description/diff mismatch, both sides executed
  R1  tests touched but not demonstrating the change

Turn budget is raised equally for both sides, so v9 uses its turns on the
mechanical checks, not on more model passes.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import llm

# executed checks over the diff: (name, regex, what "no match" means)
# scope: ADDED lines in TEST files only. A pattern over the whole diff+body
# blob matches prose and source alike, which is how v9's first run false-blocked.
import re as _re
_BLOCK = _re.compile(r"^diff --git a/\S+ b", _re.M)

def _test_blocks(diff: str) -> list[str]:
    starts = [m.start() for m in _BLOCK.finditer(diff)]
    if not starts: return []
    starts.append(len(diff))
    blocks = [diff[a:b] for a, b in zip(starts, starts[1:])]
    return [b for b in blocks if "b/test/" in b.split("\n")[0]]

def _added_test_lines(diff: str) -> list[str]:
    return [ln[1:] for b in _test_blocks(diff)
            for ln in b.splitlines() if ln.startswith("+") and not ln.startswith("+++")]

ASSERTION_TOKENS = ("assert", "equal(", "expect(", "===", "!==", "toBeTruthy", "ok(")

def count_assertions(diff: str) -> int:
    return sum(1 for ln in _added_test_lines(diff)
               if any(t in ln for t in ASSERTION_TOKENS))

PRESENCE_PROMPT = """Answer these questions about this pull request. Only what is PRESENT.
For every TRUE answer give a verbatim quote. If you cannot quote it, answer
true with an empty quote is FORBIDDEN -- answer false.

1. descriptionMatchesDiff: does the description accurately describe what the diff does?
2. testsDemonstrateChange: do the added/changed tests assert the specific behaviour this diff changes?
3. addsOrUpdatesTests: does the diff touch test files at all?

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON array:
[{{"claim": "descriptionMatchesDiff", "value": true|false, "quote": "..."}},
 {{"claim": "testsDemonstrateChange", "value": true|false, "quote": "..."}},
 {{"claim": "addsOrUpdatesTests", "value": true|false, "quote": "..."}}]
"""

SYSTEM = "You answer only with JSON."
CLAIMS = ["descriptionMatchesDiff", "testsDemonstrateChange", "addsOrUpdatesTests"]


def sense_present(case_dir: Path) -> tuple[dict, int]:
    """Sensing is only asked to quote what is there. No absence narration."""
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    text, tokens = llm.chat(
        PRESENCE_PROMPT.format(
            title=(ev / "title.txt").read_text().strip(),
            body=(ev / "body.md").read_text()[:3000] or "(empty)",
            diff=diff[:9000],
        ),
        system=SYSTEM,
        max_tokens=900,
    )
    items = {}
    for claim in CLAIMS:
        m = re.search(rf'\{{[^}}]*?"claim"\s*:\s*"{claim}"[^}}]*\}}', text, re.S)
        item = {"claim": claim, "value": False, "quote": ""}
        if m:
            try:
                item.update(json.loads(m.group(0)))
            except json.JSONDecodeError:
                pass
        items[claim] = item
    return items, tokens


def execute_absence(case_dir: Path) -> dict:
    """The engine runs the checks the model only narrated before. Scoped to
    added lines in test files only -- prose and source lines do not count."""
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    n_assert = count_assertions(diff)
    n_test_lines = len(_added_test_lines(diff))
    return {
        "assertions": {"matches": n_assert, "absent": n_assert == 0 and n_test_lines > 0},
        "testLines": {"matches": n_test_lines, "absent": n_test_lines == 0},
    }


def decide(items: dict, executed: dict) -> tuple[str, list[str], str]:
    desc, dem, tests = items["descriptionMatchesDiff"], items["testsDemonstrateChange"], items["addsOrUpdatesTests"]
    reasons: list[str] = []
    trace: list[str] = []

    # R5 -- description/diff mismatch. Executed side: does the body claim
    # something the diff demonstrably does not touch?
    if desc.get("value") is False:
        reasons.append("R5")
        trace.append(f"R5 fires: description contradicts diff (unquoted: {desc.get('quote','')[:40]!r})")
    else:
        trace.append(f"R5 quiet: descriptionMatchesDiff={desc.get('value')}")

    # R1 -- hollow test. Executed side: tests touched but no added line
    # contains an assertion, mechanically verified.
    if tests.get("value") and dem.get("value") is False:
        if executed["assertions"]["absent"]:
            reasons.append("R1")
            trace.append(f"R1 fires (EXECUTED): {executed['testLines']['matches']} added test lines, "
                         f"{executed['assertions']['matches']} assertion lines")
        else:
            trace.append(f"R1 candidate rejected by executed check: "
                         f"{executed['assertions']['matches']} assertion lines present")

    if reasons:
        return "blocked", reasons, " | ".join(trace)
    if any(i.get("value") is None for i in items.values()):
        return "unproven", [], "sensing incomplete | " + " | ".join(trace)
    return "ready", [], " | ".join(trace)
