"""v10: v6 exactly, plus ONE executed rule for the hollow-test family.

v6 sensing is byte-identical (same vocabulary, same cached sense calls). The
one change is a rule whose evidence is produced by CODE, not by the model:

  R1  a test file is touched, added lines exist, and none of them contains an
      assertion call -> the tests assert nothing.

v9's lesson applied: only one variable changes. The sensing prompt that won
M4 stays untouched; the recall gain comes from an executed check on the diff,
which is free and deterministic.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import engine, schema

_BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
_PATH = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)

ASSERT_CALL = re.compile(r"\b(assert|equal|strictEqual|deepEqual|ok|expect)\s*\(")
COMMENT = re.compile(r"^\s*(//|/\*|\*)")
FUNC_PARAM = re.compile(r"function\s*\(")
# key: value or bare literal/array entries -- expectation tables, not statements
DATA_ENTRY = re.compile(r"^\s*[\w$.]+\s*:\s*(!?\w+|\[[^]]*\]|\{)" )


def _blocks(diff: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    starts = [m.start() for m in _BLOCK.finditer(diff)]
    if not starts:
        return out
    starts.append(len(diff))
    for a, b in zip(starts, starts[1:]):
        blk = diff[a:b]
        pm = _PATH.search(blk)
        out.append((pm.group(1) if pm else "", blk))
    return out


TEST_SCAFFOLD = re.compile(r"\b(QUnit\.test|assert\.expect|testIframe|QUnit\.module)\s*[(=]")

def hollow_test(diff: str) -> dict:
    """EXECUTED: a test file with real test scaffolding was added to, yet the
    added lines contain no assertion call and no data entry -- the test asserts
    nothing. Config files and require-based smoke harnesses have no scaffolding
    in their added lines, so they are exempt from this rule."""
    touched, added_total, asserts, data_entries, scaffolding = 0, 0, 0, 0, 0
    for path, blk in _blocks(diff):
        if not path.startswith("test/"):
            continue
        touched += 1
        if TEST_SCAFFOLD.search(blk):
            scaffolding += 1
        for ln in blk.splitlines():
            if not ln.startswith("+") or ln.startswith("+++"):
                continue
            body = ln[1:]
            if COMMENT.match(body) or FUNC_PARAM.search(body):
                continue
            if not body.strip():
                continue
            added_total += 1
            if ASSERT_CALL.search(body):
                asserts += 1
            if DATA_ENTRY.search(body):
                data_entries += 1
    # a hollow test asserts nothing AND carries no expectation data; the
    # jq-5206/5207 family updates support-table data, which is legitimate
    # coverage of a different kind (expected values, not assertions)
    return {"test_files": touched, "added_test_lines": added_total,
            "assertion_calls": asserts, "data_entries": data_entries,
            "test_scaffolding": scaffolding}


def decide(case_dir: Path) -> dict:
    ev = case_dir / "evidence"
    check = hollow_test((ev / "diff.patch").read_text())

    reasons: list[str] = []
    trace: list[str] = []
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(
            f"R1 fires (EXECUTED): {check['test_files']} test file(s) touched, "
            f"{check['added_test_lines']} added lines, 0 assertion calls")
    else:
        trace.append(
            f"R1 quiet: test_files={check['test_files']} added={check['added_test_lines']} "
            f"asserts={check['assertion_calls']}")

    # v6's rule, unchanged, on the same cached sensing
    pack = json.loads((Path(__file__).resolve().parent.parent / "packs" / "jquery-pr-v6.json").read_text())
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v6 = engine.decide(claims, pack)
    if v6.verdict == "blocked":
        reasons.extend(v6.reasons)
        trace.append("v6 R5: " + v6.trace[0][:120])
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": int(claims.get("_tokens", 0)) + 0}
    if v6.verdict == "ready" and not reasons:
        return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": int(claims.get("_tokens", 0))}
    return {"verdict": "blocked" if reasons else "ready", "reasons": sorted(set(reasons)),
            "trace": trace, "tokens": int(claims.get("_tokens",0))}


import json  # used above in decide; placed here to keep the header clean
