"""v12: v11 with all path scoping read from the project ontology.

The measured transfer failure: v11's R5 hardcoded "src/" and express uses
"lib/". The fix is not to add a second hardcoded path — it is to read the
ontology, which the research phase extracted per-repo. The rules become
repo-agnostic; only the ontology instance differs between repos.

v12 = v11's rule set, ontology-scoped:
  R5   descriptionMatchesDiff=false AND ontology.source.touches(diff)
       (not just src/ — whatever THIS repo's ontology says is source)
  R1   ontology.tests.touches(diff) AND added test lines have no assertion
       calls (checked against ontology.tests.assertion_tokens, not a
       hardcoded list)
  R1'  escalation to revert-and-run when the diff signal is ambiguous
  EXEMPTION: ontology.config.is_config_only(diff) -> no rules fire at all
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import engine, schema, v10_pack
from .ontology import ProjectOntology

ROOT = Path(__file__).resolve().parent.parent

_BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
_PATH = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)


def _paths(diff: str) -> list[str]:
    return _PATH.findall(diff)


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


def hollow_test(diff: str, onto: ProjectOntology) -> dict:
    """The executed check, but scoped to the ontology's test tree."""
    tokens = onto.tests.assertion_tokens
    touched = added_total = added_any = asserts = data_entries = scaffolding = dels = 0
    for path, blk in _blocks(diff):
        if not onto.tests.touches([path]):
            continue
        touched += 1
        if _SCAFFOLD.search(blk):
            scaffolding += 1
        for ln in blk.splitlines():
            if ln.startswith("-") and not ln.startswith("---"):
                dels += 1
                continue
            if not ln.startswith("+") or ln.startswith("+++"):
                continue
            body = ln[1:]
            if body.strip():
                added_any += 1  # comments included: a hollowed test adds prose
            if (_COMMENT.match(body) or _FUNC.match(body)
                    or _SCAFFOLD.search(body) or not body.strip()):
                continue  # scaffold lines are structure, not content
            added_total += 1
            if any(t in body for t in tokens):
                asserts += 1
            if _DATA.search(body):
                data_entries += 1
    return {"test_files": touched, "added_test_lines": added_total,
            "added_test_any": added_any, "test_deletions": dels,
            "assertion_calls": asserts, "data_entries": data_entries,
            "test_scaffolding": scaffolding}


_SCAFFOLD = re.compile(r"\b(QUnit\.test|assert\.expect|testIframe|QUnit\.module"
                      r"|describe\(|it\(|test\(|def\s+test_|class\s+Test"
                      r"|@pytest\.mark|@pytest\.fixture"
                      r"|func\s+Test\w*\s*\(|t\.Run\("
                      r"|#\[test\]|#\[tokio::test\]|mod\s+tests)\s*[(\w:=]")
_COMMENT = re.compile(r"^\s*(//|/\*|\*|#)")
_FUNC = re.compile(r"function\s*\(|=>\s*\{")
_DATA = re.compile(r"^\s*[\w$.]+\s*:\s*(?!function\b)(!?[\w]|\[|\{)")


def decide(case_dir: Path, onto: ProjectOntology) -> dict:
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    paths = _paths(diff)
    check = hollow_test(diff, onto)

    reasons: list[str] = []
    trace: list[str] = []

    # ── exemption: config/docs-only diffs get no rules fired at all ─────
    if onto.config.is_config_only(paths):
        trace.append(f"EXEMPT: all {len(paths)} file(s) match config patterns "
                     f"{onto.config.path_patterns[:3]} — no rules apply")
        return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": 0}

    # ── R1: hollow test, ontology-scoped ─────────────────────────────────
    # The added-lines signal counts comments: a CLEANLY hollowed test adds
    # only comment lines (regenerated M1s), while a hollowed test with
    # leftover code lines trips the old signal too. Requiring substantive
    # lines let 9/13 clean hollow mutants pass silently.
    # R1 v4: addition-dominant, assertion-free test content (a hollow
    # test is ADDED; a rename refactor is balanced adds:deletes)
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["added_test_lines"] > check["test_deletions"]
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(f"R1 fires (EXECUTED): {check['added_test_any']} added test lines "
                     f"(incl. comments), 0 assertion calls "
                     f"(ontology tokens: {onto.tests.assertion_tokens[:3]})")

    # ── R1 escalation: revert-and-run when the diff signal is ambiguous ──
    ambiguous = (check["test_files"] > 0 and check["added_test_lines"] > 0
                 and check["assertion_calls"] == 0 and check["data_entries"] > 0)
    executed = case_dir / "executed.json"
    if ambiguous and executed.exists():
        ex = json.loads(executed.read_text())
        if ex.get("verdict") == "hollow":
            reasons.append("R1")
            trace.append("R1 fires (EXECUTED revert-and-run): the test passes "
                         "without the source change — demonstrates nothing")
        elif ex.get("verdict") == "demonstrates":
            trace.append("R1 escalation resolved: the test fails without the fix")
        else:
            trace.append(f"R1 escalation inconclusive: {ex.get('verdict')}")

    # ── R5: description-diff mismatch, ontology-scoped source check ──────
    pack = json.loads((ROOT / "packs" / "jquery-pr-v6.json").read_text())
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v6 = engine.decide(claims, pack)
    if v6.verdict == "blocked":
        if onto.source.touches(paths):
            reasons.extend(v6.reasons)
            trace.append(f"R5 fires (ontology source: {onto.source.path_pattern}): "
                         + (v6.trace[0][:80] if v6.trace else ""))
        else:
            trace.append(f"R5 candidate refused: diff touches no ontology source "
                         f"({onto.source.path_pattern}) — a description cannot "
                         "contradict a no-behaviour diff")
    else:
        trace.append(f"R5 quiet: {v6.trace[0][:60] if v6.trace else ''}")

    if reasons:
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": int(claims.get("_tokens", 0))}
    return {"verdict": "ready", "reasons": [], "trace": trace,
            "tokens": int(claims.get("_tokens", 0))}
