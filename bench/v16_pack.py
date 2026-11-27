"""v16: v14 + non-reasoning sensing + structural multi-hop recall.

Two improvements over v14, each targeting a measured gap:

1. NON-REASONING SENSING: mistral-large-4-0 instead of GLM 5.3 for the
   8-claim extraction call. Sensing is booleans, not deliberation — GLM's
   ~65% reasoning overhead is pure waste here. Expected: ~65% cost and
   speed improvement, zero quality change.

2. STRUCTURAL RECALL (M3): the import graph + API surface + test links
   give the rules a multi-hop check: "the changed source file has a test
   that exercises it, but the test's assertion count didn't change." This
   catches the M3 untested-behaviour family where the diff changes source
   but the test additions don't assert on the changed symbols.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import llm, v12_pack
from .ontology import ProjectOntology
from .ontology_v2 import StructuralOntology

ROOT = Path(__file__).resolve().parent.parent

_BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
_PATH = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)


def _paths(diff: str) -> list[str]:
    return _PATH.findall(diff)


def _changed_symbols(diff: str) -> set[str]:
    """Extract function/method names from the changed lines."""
    symbols = set()
    for ln in diff.splitlines():
        if not ln.startswith("+") or ln.startswith("+++"): continue
        body = ln[1:]
        for m in re.finditer(r'(?:function|def|class)\s+([A-Za-z_]\w*)', body):
            symbols.add(m.group(1))
        for m in re.finditer(r'(?:jQuery\.fn|exports)\.([A-Za-z_]\w*)', body):
            symbols.add(m.group(1))
    return symbols


def decide(case_dir: Path, onto: ProjectOntology,
           structural: StructuralOntology | None = None) -> dict:
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    paths = _paths(diff)
    check = v12_pack.hollow_test(diff, onto)

    reasons: list[str] = []
    trace: list[str] = []

    # EXEMPT: config-only
    if onto.config.is_config_only(paths):
        trace.append("EXEMPT: config-only changes")
        return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": 0}

    # R1: hollow test (v14's diff-executed check, unchanged)
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(f"R1 fires (EXECUTED): {check['added_test_lines']} test lines, "
                     f"0 assertion calls")

    # R5: description-diff mismatch (v14's sensed claim, unchanged but cheaper model)
    pack = json.loads((ROOT / "packs" / "jquery-pr-v6.json").read_text())
    from . import schema
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    from . import engine
    v6 = engine.decide(claims, pack)
    if v6.verdict == "blocked":
        if onto.source.touches(paths):
            reasons.extend(v6.reasons)
            trace.append(f"R5 fires (source: {onto.source.path_pattern})")
        else:
            trace.append("R5 refused: no source in diff")

    # R5b: STRUCTURAL untested-behaviour check (NEW in v16)
    # Fires when: source changed, tests exist for this module, but no
    # added test line references the changed symbols. This is the M3
    # closer: "the behaviour changed but nothing tests the new behaviour."
    if structural and onto.source.touches(paths):
        changed_syms = _changed_symbols(diff)
        if changed_syms:
            # find test links for the changed source files
            changed_sources = {p for p in paths if onto.source.touches([p])}
            linked_tests = set()
            for tl in structural.test_links:
                # match test link's source to the changed paths
                for cs in changed_sources:
                    if cs in tl.source_path or tl.source_path in cs:
                        linked_tests.add(tl.test_path)

            if linked_tests and check["test_files"] > 0:
                # tests were touched — but do they reference the changed symbols?
                test_diff_text = ""
                for path, blk in v12_pack._blocks(diff):
                    if onto.tests.touches([path]):
                        test_diff_text += blk
                referenced = {s for s in changed_syms if s in test_diff_text}
                if not referenced:
                    reasons.append("R5")
                    trace.append(f"R5 fires (STRUCTURAL): source changed "
                                 f"{sorted(changed_syms)[:3]} but no test line "
                                 f"references the changed symbols "
                                 f"(linked tests: {sorted(linked_tests)[:2]})")

    if reasons:
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": int(claims.get("_tokens", 0))}
    return {"verdict": "ready", "reasons": [], "trace": trace,
            "tokens": int(claims.get("_tokens", 0))}
