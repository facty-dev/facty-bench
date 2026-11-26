"""v11: v10 plus two refinements, each closing a named, measured defect.

1. R5 (description-diff mismatch) now requires the diff to touch source.
   Measured defect: jq-5289-exempt -- a .mailmap-only chore with a template-
   empty body. "The description does not match the diff" fired because there
   was no description to match; on a no-source diff nothing can contradict
   behaviour, and M4 mutants all touch src/ so no M4 recall is lost.

2. R1 (hollow test) escalates to EXECUTED evidence when the diff signal is
   ambiguous: test scaffolding touched, added lines carry no assertion calls,
   but data entries are present (the v10 exemption). The revert-and-run
   harness settles it: a test that still passes with the source change
   reverted demonstrates nothing. Absent executed evidence, v10's verdict
   stands -- the escalation adds recall without touching v10's decisions.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import engine, schema, v10_pack

_BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
_PATH = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)


def _src_touched(diff: str) -> bool:
    return any(p.startswith("src/") for p in _PATH.findall(diff))


def _ambiguous_hollow(check: dict) -> bool:
    """Scaffolding present, no assertions, but data entries exempt it: ambiguous."""
    return (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] > 0)


def decide(case_dir: Path) -> dict:
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    check = v10_pack.hollow_test(diff)

    reasons: list[str] = []
    trace: list[str] = []

    # ── R1, diff-executed (v10's rule, unchanged) ────────────────────────
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(f"R1 fires (EXECUTED diff): {check['added_test_lines']} added test lines, "
                     f"0 assertion calls, 0 data entries")

    # ── R1, revert-and-run escalation (only when diff signal is ambiguous) ──
    executed = case_dir / "executed.json"
    if _ambiguous_hollow(check) and executed.exists():
        ex = json.loads(executed.read_text())
        if ex.get("verdict") == "hollow":
            reasons.append("R1")
            trace.append(f"R1 fires (EXECUTED revert-and-run): test passes with the "
                         f"source change reverted -- demonstrates nothing")
        elif ex.get("verdict") == "demonstrates":
            trace.append("R1 escalation resolved by revert-and-run: the test "
                         "fails without the fix -- it demonstrates the change")
        else:
            trace.append(f"R1 escalation inconclusive: {ex.get('verdict')}")

    # ── R5, scoped to source-touching diffs ─────────────────────────────
    pack = json.loads((Path(__file__).resolve().parent.parent
                       / "packs" / "jquery-pr-v6.json").read_text())
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v6 = engine.decide(claims, pack)
    if v6.verdict == "blocked":
        if _src_touched(diff):
            reasons.extend(v6.reasons)
            trace.append("R5 fires (src touched): " + (v6.trace[0][:100] if v6.trace else ""))
        else:
            trace.append("R5 candidate refused: the diff touches no source -- "
                         "a description cannot contradict a no-behaviour diff")
    else:
        trace.append(f"R5 quiet: {v6.trace[0][:80] if v6.trace else ''}")

    if reasons:
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": int(claims.get("_tokens", 0))}
    return {"verdict": "ready", "reasons": [], "trace": trace,
            "tokens": int(claims.get("_tokens", 0))}
