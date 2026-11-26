"""Abductive adjudication: pick the surviving explanation, not a checklist score.

The checklist pack asks five independent questions and blocks if any is bad. This
asks one question -- *which of these is true of this PR?* -- with exactly one
answer, and decides by elimination.

That changes the failure mode. A checklist can have three rules fire at once and
no principled way to choose between them; a rival set must resolve to one, and
when it cannot, the honest answer is `unproven` plus the test that would settle
it. SUFFICIENCY in base.py is the contract this implements.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from . import llm, sense  # sense for the shared JSON coercion

# The rival set for this domain. Exactly one holds. `code` maps to the reason
# vocabulary the labels use, so the verdict is directly comparable.
RIVALS = [
    ("OK", "the change is review-ready as described"),
    ("R1", "the tests changed but do not demonstrate the behaviour under review"),
    ("R5", "the diff changes behaviour that no test checks"),
    ("R4", "the description does not match what the diff actually does"),
    ("R3", "a public API is added or changed with no recorded agreement"),
]

PROMPT = """Decide which ONE of these is true of this pull request. They are mutually exclusive.

{rivals}

PR title: {title}

PR body:
{body}

Diff:
{diff}

For each rival say whether the evidence supports it, contradicts it, or is silent.
Quote the evidence. Do not force a fit: if nothing bears on a rival, say silent.

Answer with exactly this JSON:
{{"rivals": [{{"code": "OK", "stance": "supports|contradicts|silent",
              "quote": "verbatim evidence, or empty"}}]}}
"""

SYSTEM = "You answer only with JSON."


# What would settle each rival, when nothing has. This is the "investigate"
# branch of SUFFICIENCY: an abstention has to leave the user with a next step,
# or it is just a shrug.
NEXT = {
    "OK": ("check", "run the pack's own checks over the diff and confirm nothing fires", "low"),
    "R1": ("check", "compare every added test line with the symbols the diff changed", "low"),
    "R5": ("check", "list the changed behaviours and match each to an asserting test", "medium"),
    "R4": ("check", "diff each claim in the body against the files and hunks present", "low"),
    "R3": ("check", "list added exports and look for a linked issue or design note", "low"),
}


@dataclass
class Abduction:
    verdict: str
    reasons: list[str]
    survivors: list[str] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)
    next_action: dict = field(default_factory=dict)


def decide(stances: dict[str, str]) -> Abduction:
    """Apply SUFFICIENCY to the per-rival stances."""
    supported = [c for c, s in stances.items() if s == "supports"]
    trace = [f"{c}: {s}" for c, s in stances.items() if s != "silent"]

    if not supported:
        # Nothing fired: name the observation that would settle the closest rival.
        silent = [c for c, s in stances.items() if s == "silent"]
        pick = silent[0] if silent else "OK"
        kind, what, cost = NEXT.get(pick, ("check", "inspect the diff by hand", "medium"))
        return Abduction(
            "unproven", [], [],
            trace + [f"no rival supported: next = {what}"],
            {"kind": kind, "target": pick, "description": what, "cost": cost},
        )

    if len(supported) == 1:
        code = supported[0]
        if code == "OK":
            return Abduction("ready", [], supported, trace)
        return Abduction("blocked", [code], supported, trace)

    # More than one survives. OK wins only if nothing contradicts it; a defect
    # that is supported and not contradicted is the safer reading.
    defects = [c for c in supported if c != "OK"]
    if defects and "OK" in supported:
        return Abduction("blocked", defects, supported,
                         trace + ["OK and a defect both supported: prefer the defect"])
    pick = defects[0] if defects else supported[0]
    kind, what, cost = NEXT.get(pick, ("check", "inspect the diff by hand", "medium"))
    return Abduction("blocked", defects, supported, trace + ["multiple defects supported"],
                     {"kind": kind, "target": pick, "description": what, "cost": cost})


def sense_stances(case_dir) -> tuple[dict[str, str], int]:
    ev = case_dir / "evidence"
    prompt = PROMPT.format(
        rivals="\n".join(f"- {code}: {text}" for code, text in RIVALS),
        title=(ev / "title.txt").read_text().strip(),
        body=(ev / "body.md").read_text()[:6000] or "(empty)",
        diff=(ev / "diff.patch").read_text()[:18000],
    )
    text, tokens = llm.chat(prompt, system=SYSTEM, max_tokens=1200)
    stances: dict[str, str] = {}
    for code, _ in RIVALS:
        m = re.search(rf'"{code}"\s*:\s*\{{[^}}]*?"stance"\s*:\s*"(supports|contradicts|silent)"',
                      text, re.S | re.I)
        if not m:
            m = re.search(rf'"code"\s*:\s*"{code}"[^}}]*?"stance"\s*:\s*"(supports|contradicts|silent)"',
                          text, re.S | re.I)
        stances[code] = m.group(1).lower() if m else "silent"
    if all(v == "silent" for v in stances.values()):
        raise ValueError("sensing produced no usable stances")
    return stances, tokens


if __name__ == "__main__":
    import sys
    from pathlib import Path

    d = Path(sys.argv[1])
    st, tok = sense_stances(d)
    print(json.dumps({"stances": st, "tokens": tok}, indent=1))
    a = decide(st)
    print(json.dumps({"verdict": a.verdict, "reasons": a.reasons, "survivors": a.survivors}, indent=1))
