"""v15: the slim pack — one claim, half the diff window, same rules.

The v6 ablation measured that only ONE claim (descriptionMatchesDiff) is read
by any live rule. The other seven cost tokens per sensing call and produce
nothing. v15 drops them.

The diff window halves (3000 chars): the description-mismatch signal is in
the first hunks (what the body claims vs what the diff starts doing), not
deep in the file list. The risk is missing mismatches on very long diffs —
measured, not assumed.

Rules are IDENTICAL to v14: R5 (description-diff mismatch) reads the sensed
claim; R1 (hollow test) is a diff-executed check that doesn't use sensing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import llm
from . import v12_pack
from .ontology import ProjectOntology

ROOT = Path(__file__).resolve().parent.parent

SLIM_PROMPT = """Answer ONE question about this pull request.

Does the PR description accurately describe what the diff actually changes?

PR title: {title}

PR body:
{body}

Diff (first 3000 chars):
{diff}

Answer with exactly this JSON: {{"descriptionMatchesDiff": true | false}}
"""

SYSTEM = "You answer only with JSON."


def sense_slim(case_dir: Path) -> tuple[bool, int]:
    """One claim, half the window. The only sensing call."""
    ev = case_dir / "evidence"
    text, tokens = llm.chat(
        SLIM_PROMPT.format(
            title=(ev / "title.txt").read_text().strip(),
            body=(ev / "body.md").read_text()[:3000] or "(empty)",
            diff=(ev / "diff.patch").read_text()[:3000],
        ),
        system=SYSTEM, max_tokens=2000,
    )
    m = re.search(r'"descriptionMatchesDiff"\s*:\s*(true|false)', text, re.I)
    return (m.group(1).lower() == "true" if m else True), tokens


def decide(case_dir: Path, onto: ProjectOntology) -> dict:
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    check = v12_pack.hollow_test(diff, onto)
    paths = v12_pack._paths(diff)

    reasons: list[str] = []
    trace: list[str] = []

    # exemption: config-only
    if onto.config.is_config_only(paths):
        trace.append(f"EXEMPT: all {len(paths)} files match config patterns")
        return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": 0}

    # R1: hollow test (diff-executed, no sensing)
    if (check["test_files"] > 0 and check["added_test_lines"] > 0
            and check["assertion_calls"] == 0 and check["data_entries"] == 0
            and check["test_scaffolding"] > 0):
        reasons.append("R1")
        trace.append(f"R1 fires (EXECUTED): {check['added_test_lines']} added test lines, "
                     f"0 assertion calls")

    # R1 escalation: revert-and-run when ambiguous
    ambiguous = (check["test_files"] > 0 and check["added_test_lines"] > 0
                 and check["assertion_calls"] == 0 and check["data_entries"] > 0)
    executed = case_dir / "executed.json"
    if ambiguous and executed.exists():
        ex = json.loads(executed.read_text())
        if ex.get("verdict") == "hollow":
            reasons.append("R1")
            trace.append("R1 fires (EXECUTED revert-and-run)")

    # R5: description-diff mismatch (the ONE sensed claim)
    desc_match, tokens = sense_slim(case_dir)
    if not desc_match:
        if onto.source.touches(paths):
            reasons.append("R5")
            trace.append("R5 fires: description does not match the diff "
                         f"(ontology source: {onto.source.path_pattern})")
        else:
            trace.append("R5 candidate refused: no source in diff")

    if reasons:
        return {"verdict": "blocked", "reasons": sorted(set(reasons)), "trace": trace,
                "tokens": tokens}
    return {"verdict": "ready", "reasons": [], "trace": trace, "tokens": tokens}
