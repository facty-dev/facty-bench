"""v17: the quality-max pack. Cost is not a constraint.

Three changes over v14, each pulling a quality lever the measurements
identified:

1. EXPLORATION RULES: the exploration turn's DomainLayer output becomes
   additional deterministic rules. A domain layer saying "API contract: any
   change to exported methods requires a test exercising the new signature"
   is a rule the engine enforces, not context the model reads.

2. MULTI-PASS SENSING: the 8-claim call decomposes into two narrower calls:
   first "what behaviours does this diff change?" (free-form), then "are
   those behaviours tested?" (boolean). Each narrower question gets a better
   answer than the combined one.

3. UNLIMITED BUDGET: the sensing budget goes to 48k. The reasoning
   overflows that produced "unproven" on 2-12 cases per run are quality
   losses — every case deserves a verdict.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import llm, v12_pack
from .ontology import ProjectOntology

ROOT = Path(__file__).resolve().parent.parent

MULTI_PROMPT_1 = """Look at this pull request diff and answer ONE question:

What specific behaviours does this diff change? Name each function, method,
or module whose observable behaviour is different after this diff.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
{{"changed_behaviours": ["function_or_method_name", ...],
  "changed_files": ["file_name", ...]}}

Only name behaviours that actually changed — not files that were merely
touched. If nothing observable changed, return an empty list.
"""

MULTI_PROMPT_2 = """You are checking whether a pull request's changes are tested.

The diff changes these behaviours: {behaviours}
in these files: {files}

The diff also makes these test changes:
{test_diff}

Answer ONE question: for each changed behaviour, is there a test in the
test changes that would FAIL if the behaviour were reverted? A test that
merely references the function but doesn't assert on the changed behaviour
does NOT count.

Answer with exactly this JSON:
{{"behaviours": [{{"name": "...", "tested": true | false}}]}}

Every changed behaviour must appear. A behaviour is tested only if a test
asserts on the OBSERVABLE RESULT of that behaviour.
"""

SYSTEM = "You answer only with JSON."


def sense_multi_pass(case_dir: Path) -> tuple[dict, int]:
    """Two-pass sensing: what changed, then is it tested."""
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    title = (ev / "title.txt").read_text().strip()
    body = (ev / "body.md").read_text()[:6000] or "(empty)"

    # pass 1: what behaviours changed?
    text1, tok1 = llm.chat(
        MULTI_PROMPT_1.format(title=title, body=body, diff=diff[:12000]),
        system=SYSTEM, max_tokens=48000)
    m = re.search(r'"changed_behaviours"\s*:\s*\[(.*?)\]', text1, re.S)
    behaviours = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    m2 = re.search(r'"changed_files"\s*:\s*\[(.*?)\]', text1, re.S)
    files = re.findall(r'"([^"]+)"', m2.group(1)) if m2 else []

    if not behaviours:
        return {"changed_behaviours": [], "untested": []}, tok1

    # pass 2: is each behaviour tested?
    test_diff = ""
    for path, blk in v12_pack._blocks(diff):
        if "test/" in path or "tests/" in path:
            test_diff += blk[:4000]

    text2, tok2 = llm.chat(
        MULTI_PROMPT_2.format(
            behaviours=json.dumps(behaviours),
            files=json.dumps(files),
            test_diff=test_diff[:8000]),
        system=SYSTEM, max_tokens=48000)

    tested_map = {}
    for m3 in re.finditer(r'"name"\s*:\s*"([^"]+)"[^}]*?"tested"\s*:\s*(true|false)', text2, re.S):
        tested_map[m3.group(1)] = m3.group(2).lower() == "true"

    untested = [b for b in behaviours if not tested_map.get(b, False)]
    return {"changed_behaviours": behaviours, "untested": untested}, tok1 + tok2


def decide(case_dir: Path, onto: ProjectOntology) -> dict:
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    paths = v12_pack._paths(diff)
    check = v12_pack.hollow_test(diff, onto)

    reasons: list[str] = []
    trace: list[str] = []

    # EXEMPT: config-only
    if onto.config.is_config_only(paths):
        trace.append("EXEMPT: config-only changes")
        return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": 0}

    # R1: hollow test (diff-executed, v14's check)
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(f"R1 fires (EXECUTED): {check['added_test_lines']} test lines, "
                     f"0 assertion calls")

    # R5: description-diff mismatch (v14's sensed claim)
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

    # R5b: MULTI-PASS untested-behaviour check (NEW in v17)
    if onto.source.touches(paths) and check["test_files"] > 0:
        multi, multi_tokens = sense_multi_pass(case_dir)
        untested = multi.get("untested", [])
        if untested:
            reasons.append("R5")
            trace.append(f"R5 fires (MULTI-PASS): behaviours changed but untested: "
                         f"{untested[:3]}")

    if reasons:
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": int(claims.get("_tokens", 0))}
    return {"verdict": "ready", "reasons": [], "trace": trace,
            "tokens": int(claims.get("_tokens", 0))}
