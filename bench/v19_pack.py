"""v19: v18 + the coverage claim — the M3 closer.

The fresh-run miss analysis: v18 catches M3 (untested behaviour) only via
the broad description-matches-diff claim. For a smuggled hunk that is the
wrong question — the description honestly describes the ORIGINAL changes,
so the model reasonably answers true and the uncovered hunk slips through
(3/11 on the regenerated corpus).

The right question is narrow and structural: do the changed TEST files
exercise the changed SOURCE files? At file level the answer is visible in
the diff's own path lists — no test hunk touches what the appended source
hunk changed. One typed claim, asked only when the diff touches source
files and the pack would otherwise say ready; the per-claim cache key
means nothing already sensed re-runs.

Pipeline: R9 (mechanical) → v14 flow (description claim + rules) →
R5-coverage (narrow claim, src-touching diffs only).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from . import research, schema, syntax, v12_pack
from .llm import chat

COVERAGE_PROMPT = """Answer ONE question about this pull request. Answer only from the evidence.

Here are the SOURCE changes from the diff (hunks for source files only):
{src_hunks}

Here are the TEST changes from the diff (hunks for test files only):
{test_hunks}

For EACH changed source file listed below, decide separately: is THIS file's change accounted for?
Accounted for means EITHER the changed TEST files in this diff exercise or verify it, OR it is an implementation detail of the change the PR's description says it makes (a file the description's fix necessarily touches).
A source file whose change is NOT exercised by any changed test AND is NOT part of the change the PR describes — an unrelated change the description does not mention — gets false.

Changed source files:
{src_files_json}

PR title: {title}

PR body:
{body}

Answer with exactly this JSON: {{"coverage": {{ "<path>": true | false, ... }} }} — one boolean per listed source file, keyed by path, no other keys."""


def _file_hunks(diff: str, paths: list[str], per_file: int = 1500,
                total: int = 6000) -> str:
    """The diff blocks for the given files, with a PER-FILE budget. A
    blanket truncation hides the last file's hunk entirely -- on a 60-file
    build PR the coverage claim cannot see the wrapper change it is asked
    to judge (measured: jq-5255-orig). Every listed file gets its head
    shown; the budget is spent file by file."""
    import re
    BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return ""
    starts.append(len(diff))
    out: list[str] = []
    spent = 0
    for a, b in zip(starts, starts[1:]):
        block = diff[a:b]
        m = re.search(r"^diff --git a/\S+ b/(\S+)$", block, re.M)
        if not (m and m.group(1) in paths):
            continue
        if spent >= total:
            out.append(f"(diff for {m.group(1)} truncated: budget spent)\n")
            continue
        piece = block[:per_file]
        spent += len(piece)
        out.append(piece)
    return "".join(out)


def _behavioral_src_files(diff: str, src_files: list[str]) -> list[str]:
    """Source files whose hunks contain actual code changes. A hunk that
    only adds blank lines or comments has no behaviour to test — asking
    the coverage claim about it lets the model pedantically false-block
    whitespace-only build tweaks (measured: jq-5255-orig, one blank line
    in wrapper.js)."""
    import re
    BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return []
    starts.append(len(diff))
    behavioral: list[str] = []
    for a, b in zip(starts, starts[1:]):
        block = diff[a:b]
        m = re.search(r"^diff --git a/\S+ b/(\S+)$", block, re.M)
        if not (m and m.group(1) in src_files):
            continue
        for ln in block.splitlines():
            if not (ln.startswith("+") or ln.startswith("-")) or ln.startswith(("+++", "---")):
                continue
            body = ln[1:]
            if not body.strip():
                continue  # whitespace-only
            if body.lstrip().startswith(("//", "/*", "*", "#")):
                continue  # comment
            behavioral.append(m.group(1))
            break
    return behavioral


def _coverage_claim(case_dir: Path, src_files: list[str], test_files: list[str],
                   behavioral: list[str] | None = None) -> bool:
    """Per-file coverage claims, cached per case+diff+vocab. The model
    adjudicates each source file separately; the RULE does the AND —
    an aggregate question lets the model rationalize one true over a
    smuggled hunk (measured: jq-5466-m3 answered true twice)."""
    vocab = [{"name": "coverage",
              "question": "per changed source file: is its change exercised by the changed tests or part of the described change"}]
    ev = case_dir / "evidence"
    diff = (ev / "diff.patch").read_text()
    judged = behavioral if behavioral is not None else src_files
    key = schema._cache_key(case_dir.name + "|coverage-claim-v5", vocab, diff)
    if key.exists():
        cov = json.loads(key.read_text())["coverage"]
        return all(cov.get(p, True) for p in judged)

    src_hunks = _file_hunks(diff, src_files, per_file=1500, total=6000) or "(no source hunks visible)"
    test_hunks = _file_hunks(diff, test_files, per_file=1000, total=4000) or "(no test hunks visible)"
    text, tokens = chat(
        COVERAGE_PROMPT.format(
            src_hunks=src_hunks,
            test_hunks=test_hunks,
            src_files_json=json.dumps(src_files, indent=1),
            title=(ev / "title.txt").read_text().strip(),
            body=(ev / "body.md").read_text()[:6000] or "(empty)"),
        system="You answer only with JSON.",
        max_tokens=6000, sensing=True,
    )
    import re
    m = re.search(r'"coverage"\s*:\s*\{(.*?)\}', text, re.S)
    cov: dict[str, bool] = {}
    if m:
        for pm in re.finditer(r'"([^"]+)"\s*:\s*(true|false)', m.group(1)):
            cov[pm.group(1)] = pm.group(2).lower() == "true"
    key.write_text(json.dumps({"coverage": cov, "tokens": tokens}))
    return all(cov.get(p, True) for p in judged)


def decide(case_dir: Path, onto) -> dict:
    diff = (case_dir / "evidence" / "diff.patch").read_text()

    # R9: changeset well-formedness (mechanical, pre-sensing)
    orphans_ = syntax.orphans(diff)
    if orphans_:
        detail = "; ".join(f"{d.path}: added {d.added} vs deleted {d.deleted}"
                          for d in orphans_)
        return {"verdict": "blocked", "reasons": ["R9"],
                "trace": [f"R9 fires: added lines orphan closers — the post-patch "
                          f"file cannot parse ({detail}); no sensing needed"],
                "tokens": 0}

    out = v12_pack.decide(case_dir, onto)
    if out["verdict"] == "blocked":
        return out  # already blocked; the coverage claim cannot change it

    # R5-coverage: only for diffs that touch source files
    paths = [l.split(" b/")[-1] for l in diff.splitlines() if l.startswith("diff --git")]
    src_files = [p for p in paths if onto.source.touches([p])]
    behavioral = _behavioral_src_files(diff, src_files)
    if not behavioral:
        return out  # only whitespace/comment changes: no behaviour to cover
    test_files = [p for p in paths if onto.tests.touches([p])]
    covered = _coverage_claim(case_dir, src_files, test_files, behavioral)
    if not covered:
        return {"verdict": "blocked", "reasons": ["R5"],
                "trace": [f"R5 fires: source changes not covered by any test change "
                          f"in the diff (src: {', '.join(src_files[:3])})"],
                "tokens": out["tokens"]}
    return out
