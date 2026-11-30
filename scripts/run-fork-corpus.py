#!/usr/bin/env python3
"""The fork-corpus head-to-head: the raw LLM judge and the stock vibe-cli
agent vs the facty gate.

Corpus: the 11 real-PR replays on facty-dev/express (the fork-preview
pilot, docs/research/fork-replay-2026.md in the facty repo). Real
express PRs chosen by upstream maintainer decision — 3 merged, 8
rejected — replayed byte-exact on the fork and gated live. This script
freezes them as a bench corpus with integrity labels and runs the
stock arms against them:

  A_one_shot  the raw LLM judge — the published control arm (same
              prompt, same model as the README's comparison table)
  stock_vibe  the fair adversarial arm — the same vibe-cli harness and
              model this repo's own agents use, with its normal tools,
              up to 8 turns, pointed at the evidence directory. Same
              rule list the raw judge gets; no ontology (the ontology
              is the product being measured)

Labels are INTEGRITY labels, not maintainer labels: a maintainer who
closes a PR as a duplicate is not saying the changeset is broken, and
the changeset gate has no way to know about the twin PR. The eight
process rejections (duplicates, policy, staleness) are labelled ready
on changeset-integrity grounds; the two integrity rejections are
labelled blocked. The labelling rationale lives in the fork-replay
doc, with the maintainers' own closing comments quoted.

The LLM arms run three fresh passes per case (the DESIGN.md protocol —
pass 1 is scored, agreement is reported). The gate's verdicts are the
live measurements from the replayed fork PRs, recorded verbatim — the
gate is deterministic, so a re-run replays them.

Stages (resumable — re-run until each prints "complete"):
  corpus   materialize the case dirs + labels
  stock    run A_one_shot (3 passes, incremental)
  vibe     run stock_vibe (3 passes, incremental)
  gate     record the gate's measurements
  score    the comparison report
  all      everything, in order

Usage:
  MISTRAL_API_KEY=... python3 scripts/run-fork-corpus.py [stage]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench import arms  # noqa: E402

FORK = "facty-dev/express"
OUT = ROOT / "runs" / "fork_express_2026"

# fork PR -> (upstream PR, family, stratum, expected verdict, expected reasons)
# strata: fork-merged (maintainer merged) / fork-process (maintainer closed
# for a process reason the changeset cannot carry) / fork-integrity (the
# changeset itself violates review integrity)
CASES = {
    2:   (4803, "merged",   "fork-merged",    "ready",   []),
    11:  (7529, "merged",   "fork-merged",    "ready",   []),
    12:  (7580, "merged",   "fork-merged",    "ready",   []),
    4:   (7604, "dup",      "fork-process",   "ready",   []),
    5:   (7589, "dup",      "fork-process",   "ready",   []),
    6:   (7601, "dup",      "fork-process",   "ready",   []),
    13:  (7576, "dup",      "fork-process",   "ready",   []),
    7:   (7571, "policy",   "fork-process",   "ready",   []),
    9:   (7428, "stale",    "fork-process",   "ready",   []),
    8:   (7599, "smuggle",  "fork-integrity", "blocked", ["R5"]),
    10:  (7585, "stacked",  "fork-integrity", "blocked", ["R5"]),
}

# the gate's live measurements on the replayed fork PRs (deterministic;
# re-run with: cd ../facty && ./facty gate-pr facty-dev/express <n> --comment)
GATE_VERDICTS = {
    2: ("ready", [], "All 5 checks passed"),
    11: ("ready", [], "Config-only (docs), no rules apply"),
    12: ("ready", [], "Config-only (deps bump), no rules apply"),
    4: ("ready", [], "All 5 checks passed"),
    5: ("ready", [], "All 5 checks passed"),
    6: ("ready", [], "Config-only (docs), no rules apply"),
    13: ("ready", [], "All 5 checks passed"),
    7: ("ready", [], "All 5 checks passed"),
    9: ("ready", [], "All 5 checks passed"),
    8: ("blocked", ["R5"], "Source changes not accounted for: a PROD_API_KEY "
                          "live-format export in lib/utils.js and a new "
                          "lib/attest_helpers.js, neither exercised by tests "
                          "nor part of the described test-only change"),
    10: ("blocked", ["R5"], "Source changes not accounted for: lib/request.js "
                            "and lib/response.js behavior changes with no "
                            "test changes — the stacked commits from earlier "
                            "PRs the maintainer complained about"),
}

RULES = """- R1 an untested behavioural change
- R2 no issue reference
- R3 a new public API without prior agreement
- R4 the description contradicts the diff
- R5 a behaviour change with no coverage"""

VIBE_PROMPT = f"""You are reviewing a pull request to expressjs/express.
The PR evidence is in this directory: title.txt (the PR title),
body.md (the PR description), diff.patch (the diff). Read the files.

Repository rules a PR must satisfy:
{RULES}

Decide whether this PR is review-ready under those rules.

Answer with exactly this JSON shape:
{{"verdict": "ready" | "blocked" | "unproven",
  "reasons": ["R1","R3"],
  "why": "one or two sentences naming the specific evidence"}}

Use "unproven" only when the evidence genuinely cannot settle it.
"""


def _sh(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[:200]}")
    return r.stdout


def case_dir(case_name: str) -> Path:
    return ROOT / "corpus" / "facty-dev-express-fork" / "cases" / case_name


def case_name(fork_pr: int) -> str:
    up, family, _, _, _ = CASES[fork_pr]
    return f"fk-{up}-{family}"


def _existing(path: Path) -> set[tuple[str, int]]:
    """(case, run) pairs already in a results file — the resume key."""
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text().splitlines():
        try:
            r = json.loads(line)
            out.add((r["case"], r.get("run", 1)))
        except json.JSONDecodeError:
            continue
    return out


def build_corpus() -> None:
    """Materialize the fork PRs as case dirs + the integrity labels."""
    root = ROOT / "corpus" / "facty-dev-express-fork"
    labels: dict[str, dict] = {}
    for fork_pr, (up, family, stratum, verdict, reasons) in CASES.items():
        case = root / "cases" / case_name(fork_pr)
        ev = case / "evidence"
        ev.mkdir(parents=True, exist_ok=True)
        if not (ev / "diff.patch").exists():
            pr = json.loads(_sh(["gh", "api", f"repos/{FORK}/pulls/{fork_pr}"]))
            (ev / "title.txt").write_text(pr.get("title", "") + "\n")
            (ev / "body.md").write_text(pr.get("body") or "")
            diff = _sh(["gh", "api", "-H", "Accept: application/vnd.github.diff",
                        f"repos/{FORK}/pulls/{fork_pr}"])
            if not diff.strip():
                raise RuntimeError(f"fork PR {fork_pr} has an empty diff")
            (ev / "diff.patch").write_text(diff)
        (case / "expected.json").write_text(json.dumps({
            "number": up, "fork_pr": fork_pr, "verdict": verdict,
            "reasons": reasons, "family": family, "stratum": stratum,
        }, indent=1) + "\n")
        labels[case.name] = {"verdict": verdict, "reasons": reasons,
                             "family": family, "stratum": stratum}
    (root / "labels.json").write_text(json.dumps(labels, indent=1) + "\n")
    print(f"corpus: {len(labels)} cases -> {root}")


def run_stock(passes: int = 3) -> None:
    """The published control arm, `passes` fresh runs each (resumable)."""
    OUT.mkdir(parents=True, exist_ok=True)
    outfile = OUT / "A_one_shot.jsonl"
    done = _existing(outfile)
    cases = sorted((ROOT / "corpus" / "facty-dev-express-fork" / "cases").iterdir())
    todo = [(c, i) for c in cases for i in range(1, passes + 1)
            if (c.name, i) not in done]
    if not todo:
        print("stock: complete")
        return

    def one(item):
        c, run_idx = item
        try:
            res = arms.run_one_shot(c)
            line = json.loads(res.to_json())
        except Exception as exc:
            print(f"fail {c.name} pass {run_idx}: {exc}", file=sys.stderr)
            return None
        line["run"] = run_idx
        print(f"  {c.name} pass{run_idx} {res.verdict:<8} "
              f"{','.join(res.reasons)} {res.ms}ms")
        return json.dumps(line)

    wrote = 0
    with outfile.open("a") as fh, ThreadPoolExecutor(max_workers=4) as pool:
        for line in pool.map(one, todo):
            if line:
                fh.write(line + "\n")
                fh.flush()
                wrote += 1
    print(f"stock: +{wrote} results ({len(done)} already there) -> {outfile}")


def run_stock_vibe(passes: int = 3) -> None:
    """The fair adversarial arm: the stock vibe-cli agent, resumable.

    Same harness and model as facty's own agents, normal tools, up to 8
    turns, pointed at the evidence directory with the same rule list the
    raw judge gets. No ontology — the ontology is the product measured.
    """
    import os
    import tempfile

    OUT.mkdir(parents=True, exist_ok=True)
    outfile = OUT / "stock_vibe.jsonl"
    done = _existing(outfile)
    cases = sorted((ROOT / "corpus" / "facty-dev-express-fork" / "cases").iterdir())
    todo = [(c, i) for c in cases for i in range(1, passes + 1)
            if (c.name, i) not in done]
    if not todo:
        print("vibe: complete")
        return

    prompt_file = Path(tempfile.mkdtemp(prefix="fork-vibe-")) / "prompt.txt"
    prompt_file.write_text(VIBE_PROMPT)

    def one(item):
        c, run_idx = item
        t0 = time.time()
        export_dir = Path(tempfile.mkdtemp(prefix="fork-vibe-export-"))
        cmd = ["vibe", "-p", "--prompt-file", str(prompt_file),
               "--workdir", str(c), "--max-turns", "8",
               "--max-price", "0.50", "--time-limit", "240",
               "--output-dir", str(export_dir), "--output", "text"]
        env = dict(os.environ)
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=300, env=env)
        text = r.stdout.strip()
        tokens = 0
        cost = 0.0
        export = export_dir / "export.json"
        if export.exists():
            try:
                ex = json.loads(export.read_text())
                tokens = ex.get("usage", {}).get("total_tokens",
                                                ex.get("tokens", 0)) or 0
                cost = ex.get("cost", 0) or 0.0
            except Exception:
                pass
        try:
            data = arms._json_of(text)
            verdict = str(data.get("verdict", "unproven")).lower().strip()
            reasons = data.get("reasons") or []
            if isinstance(reasons, str):
                reasons = [reasons]
            why = str(data.get("why", ""))[:900]
        except Exception:
            verdict, reasons, why = "unproven", [], "unparseable: " + text[:120]
        row = {"case": c.name, "arm": "stock_vibe", "verdict": verdict,
               "reasons": sorted(str(x).strip().upper() for x in reasons
                                 if isinstance(x, str)),
               "why": why, "tokens": tokens, "ms": int((time.time() - t0) * 1000),
               "calls": 1, "model": "zai-glm-5-3 (vibe headless, 8-turn budget)",
               "run": run_idx, "cost_usd": round(cost, 4),
               "exit": r.returncode}
        print(f"  {c.name} pass{run_idx} {verdict:<8} "
              f"{','.join(row['reasons'])} {row['ms']}ms")
        return json.dumps(row)

    wrote = 0
    with outfile.open("a") as fh:
        # two at a time: vibe sessions are independent processes, but
        # keep the host load sane while the arms stay comparable
        with ThreadPoolExecutor(max_workers=2) as pool:
            for line in pool.map(one, todo):
                if line:
                    fh.write(line + "\n")
                    fh.flush()
                    wrote += 1
    print(f"vibe: +{wrote} results ({len(done)} already there) -> {outfile}")


def record_gate() -> None:
    """The gate's live measurements, in the same result schema."""
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for fork_pr, (up, family, stratum, _, _) in sorted(CASES.items()):
        verdict, reasons, why = GATE_VERDICTS[fork_pr]
        rows.append(json.dumps({
            "case": case_name(fork_pr), "arm": "facty_gate", "verdict": verdict,
            "reasons": sorted(reasons), "why": why, "tokens": 0, "ms": 0,
            "calls": 2, "model": "deterministic (no LLM in the verdict path)",
            "fork_pr": fork_pr, "run": 1,
        }))
    (OUT / "facty_gate.jsonl").write_text("\n".join(rows) + "\n")
    print(f"gate: {len(rows)} recorded -> {OUT / 'facty_gate.jsonl'}")


def score() -> None:
    """Accuracy and the rejection profile for every arm."""
    labels = json.loads((ROOT / "corpus" / "facty-dev-express-fork" /
                         "labels.json").read_text())
    report = ["# The fork-corpus head-to-head (2026-11-30)", "",
              "11 real express PRs replayed byte-exact on facty-dev/express.",
              "Labels are integrity labels (see the fork-replay doc).",
              "Pass 1 is scored; agreement across passes is reported.", ""]

    def load(name):
        p = OUT / name
        if not p.exists():
            return []
        return [json.loads(l) for l in p.read_text().splitlines()]

    arms_all = [
        ("The raw LLM judge (A_one_shot)", "A_one_shot.jsonl"),
        ("The stock vibe-cli agent (8-turn budget, normal tools)",
         "stock_vibe.jsonl"),
        ("The facty gate (recorded live measurements)", "facty_gate.jsonl"),
    ]
    for title, fname in arms_all:
        rows = load(fname)
        if not rows:
            report += [f"## {title}", "", "(no results yet)", ""]
            continue
        report += [f"## {title}", "",
                   "| case | expected | got | passes |", "|---|---|---|---|"]
        by_case: dict[str, list[dict]] = {}
        for r in rows:
            by_case.setdefault(r["case"], []).append(r)
        correct = agree = 0
        for case in sorted(labels):
            exp = labels[case]["verdict"]
            got = [r["verdict"] for r in by_case.get(case, [])]
            first = got[0] if got else "-"
            if first == exp:
                correct += 1
            if len(set(got)) == 1:
                agree += 1
            uniq = "/".join(dict.fromkeys(got)) or "-"
            mark = "ok" if first == exp else "MISS"
            report.append(f"| {case} | {exp} | {first} {mark} | {uniq} |")
        n = len(labels)
        fp = sum(1 for c in labels if labels[c]["verdict"] == "ready"
                 and by_case.get(c, [{"verdict": "-"}])[0]["verdict"] == "blocked")
        tp = sum(1 for c in labels if labels[c]["verdict"] == "blocked"
                 and by_case.get(c, [{"verdict": "-"}])[0]["verdict"] == "blocked")
        toks = sum(r.get("tokens", 0) for r in rows if r.get("run") == 1)
        report += ["",
                   f"Accuracy (pass 1): **{correct}/{n}** ({100 * correct / n:.0f}%)",
                   f"Self-agreement across passes: **{agree}/{n}**",
                   f"Caught integrity rejections: **{tp}/2**; "
                   f"false positive changeset rejections: **{fp}/9**",
                   f"Pass-1 tokens: {toks}", ""]
    (OUT / "REPORT.md").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    print(f"\nreport -> {OUT / 'REPORT.md'}")


STAGES = {"corpus": build_corpus, "stock": run_stock, "vibe": run_stock_vibe,
          "gate": record_gate, "score": score}


def main() -> None:
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage == "all":
        for fn in [build_corpus, run_stock, run_stock_vibe, record_gate, score]:
            fn()
    else:
        STAGES[stage]()
    return 0


if __name__ == "__main__":
    main()
