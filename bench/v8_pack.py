"""v8: the two-rule pack, with both rules gated on PROVEN false-side evidence.

Two measured findings drive this design:

  1. Recall. v6's precision came from R5 (descriptionMatchesDiff=false), but
     M1/M3-family cases (a hollow test, and a mismatched one) go unjudged. The
     vocabulary ALREADY senses the discriminating claim (
     testsDemonstrateChange), and ablation showed no rule using it -- a second
     rule is nearly free.

  2. Absence evidence. Verdicts ride on the FALSE side of claims (fires when
     a thing is absent). Sensing quoted TRUE at ~100% and FALSE at 0-23% --
     the model cannot paste a span of what isn't there. So a `false` value
     only counts when the senses also supply the failed search that proves
     the absence; otherwise the branch falls through to `unproven`, not to a
     block.

Rules:
  R5  descriptionMatchesDiff=false, proven  -> the description contradicts the diff
  R1b testsDemonstrateChange=false, proven  -> the tests do not demonstrate the change
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import llm

PROMPT = """Answer three questions about this pull request. jQuery's rules:
- new tests must show the fix or feature works
- the description must match what the diff actually does.

1. descriptionMatchesDiff: does the description accurately describe what the diff does?
2. testsDemonstrateChange: do the added/updated tests actually demonstrate the behaviour this diff changes?
3. addsOrUpdatesTests: does the diff add or update tests at all?

For every answer:
- If TRUE, give a verbatim quote from the diff or body that shows it.
- If FALSE, give the FAILED SEARCH that proves it: the exact pattern(s) you
  searched for in the diff and body, and the fact that it did not match.
  A bare false with no quote and no search is not an answer -- omit nothing.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
[
 {{"claim": "descriptionMatchesDiff", "value": true|false, "quote": "...", "searched": "...", "result": "match"|"no match"}},
 {{"claim": "testsDemonstrateChange",  "value": true|false, "quote": "...", "searched": "...", "result": "match"|"no match"}},
 {{"claim": "addsOrUpdatesTests",      "value": true|false, "quote": "...", "searched": "...", "result": "match"|"no match"}}
]
"""

CLAIMS = ["descriptionMatchesDiff", "testsDemonstrateChange", "addsOrUpdatesTests"]
SYSTEM = "You answer only with JSON."


def _proven_false(item: dict) -> bool:
    """A false verdict is proven when the failed search is on the record.

    This is the whole point of v8: without the search record, a false claim
    is a guess about absence, and a guess about absence is what an LLM judge
    does. It becomes `unproven` instead, which is honest and actionable.
    """
    return (
        item.get("value") is False
        and bool(str(item.get("searched", "")).strip())
        and "no match" in str(item.get("result", ""))
    )


def sense(case_dir: Path):
    ev = case_dir / "evidence"
    text, tokens = llm.chat(
        PROMPT.format(
            title=(ev / "title.txt").read_text().strip(),
            body=(ev / "body.md").read_text()[:3000] or "(empty)",
            diff=(ev / "diff.patch").read_text()[:9000],
        ),
        system=SYSTEM,
        max_tokens=1100,
    )
    items = {}
    for claim in CLAIMS:
        # last resort: per-claim regex over the raw text
        m = re.search(rf'\{{[^}}]*?"claim"\s*:\s*"{claim}"[^}}]*\}}', text, re.S)
        item = {"claim": claim, "value": None, "quote": "", "searched": "", "result": ""}
        if m:
            try:
                item.update(json.loads(m.group(0)))
            except json.JSONDecodeError:
                pass
        # fall back to a bare value if the object would not parse
        if item["value"] is None:
            v = re.search(rf'"claim"\s*:\s*"{claim}"[^}}]*?"value"\s*:\s*(true|false)', text, re.S)
            item["value"] = (v.group(1) == "true") if v else None
        items[claim] = item
    return items, tokens


def decide(items: dict) -> tuple[str, list[str], str]:
    """Rule evaluation. Every block requires a proven false; nothing else blocks."""
    desc = items["descriptionMatchesDiff"]
    dem = items["testsDemonstrateChange"]

    reasons: list[str] = []
    trace: list[str] = []

    if _proven_false(desc):
        reasons.append("R5")
        trace.append(f"R5 fires: description/diff mismatch proven by search ({desc['searched'][:60]})")
    elif desc.get("value") is False:
        trace.append("R5 NOT fired: false but no failed search on record")
    else:
        trace.append(f"R5 not applicable (value={desc.get('value')})")

    if items["addsOrUpdatesTests"].get("value") and dem.get("value") is False:
        if _proven_false(dem):
            reasons.append("R1")
            trace.append(f"R1 fires: tests added but demonstrate nothing, proven ({dem['searched'][:60]})")
        else:
            trace.append("R1 candidate, not proven: testsDemonstrateChange=false without a failed search -- escalating")

    if reasons:
        return "blocked", reasons, " | ".join(trace)

    if any(v.get("value") is None for v in items.values()):
        return "unproven", [], "sensing incomplete: " + " | ".join(trace)

    # R1 demotion: tests exist but don't exercise the changed behaviour,
    # and we could not prove it -- actionably escalate rather than pass
    if items["addsOrUpdatesTests"].get("value") and dem.get("value") is False:
        return "unproven", [], ("hollow-test suspected but unproven -- next: "
                                 "compare assertion lines against changed symbols | ") + " | ".join(trace)

    return "ready", [], " | ".join(trace)
