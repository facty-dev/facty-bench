"""Regenerate the M1/M3 mutant families so they are mechanically sound.

The artifact sweep (syntax_check.py) proved the first-generation mutants
were corpus bugs, not tests: 18/18 M1 diffs failed `node --check` (the
line-level assertion stripper orphaned closers), 20/20 M3 diffs failed
`git apply` (the fixed synthetic hunk never matched any base).

Repair:
  M1  original diff (from the -m4 sibling: M4 mutates only the body, so
      its diff is pristine) -> span-balanced hollow_test -> a hollowed
      test that still parses.
  M3  original diff -> append a REAL behaviour hunk generated against the
      PR's base commit in the local checkout (default-value flip in a src
      file the PR does not touch) -> a diff that applies and parses.

Every regenerated case is re-checked mechanically (apply at base +
node --check). Cases that still fail stay unlabelable, with the reason
recorded in expected.json.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.corpus import Evidence  # noqa: E402
from bench.execute import REPO, _reset, _sh  # noqa: E402
from bench.mutate import hollow_test, untested_behaviour  # noqa: E402
from bench import syntax_check  # noqa: E402

BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
SIMPLE_LITERAL = re.compile(r"^\t(\w+): (0|1|false|true)(,?)$", re.M)
FLIP = {"0": "1", "1": "0", "false": "true", "true": "false"}


def _blocks(diff: str) -> list[str]:
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return []
    starts.append(len(diff))
    return [diff[a:b] for a, b in zip(starts, starts[1:])]


def _paths(diff: str) -> list[str]:
    out = []
    for b in _blocks(diff):
        m = re.search(r"^diff --git a/\S+ b/(\S+)$", b, re.M)
        if m:
            out.append(m.group(1))
    return out


def _live_lines(text: str) -> set[int]:
    """Indices of lines that start outside a block comment or string.
    jQuery's src/ajax.js keeps its documented defaults (timeout: 0) inside
    a /* ... */ block: flipping those changes no behaviour, and an M3
    label that says "untested behaviour change" would be false."""
    from .syntax import _Balance
    walker = _Balance("js")
    live: set[int] = set()
    for idx, ln in enumerate(text.splitlines()):
        if not walker.block_comment and walker.quote is None:
            live.add(idx)
        walker.feed([ln])
    return live


def real_hunk(base_sha: str, touched: list[str]) -> str | None:
    """A real behaviour change against the base commit: flip a LIVE
    default value (comment-aware) in a src file the PR does not touch.
    Deterministic order."""
    _reset(base_sha)
    for path in ["src/ajax.js", "src/deferred.js", "src/effects.js",
                 "src/event.js", "src/serialize.js", "src/wrap.js",
                 "src/attributes.js", "src/css.js"]:
        if path in touched or not (REPO / path).exists():
            continue
        text = (REPO / path).read_text()
        live = _live_lines(text)
        new_text = None
        for m in SIMPLE_LITERAL.finditer(text):
            line_idx = text.count("\n", 0, m.start())
            if line_idx not in live:
                continue
            new_text = (text[:m.start(2)] + FLIP[m.group(2)]
                        + text[m.end(2):])
            break
        if new_text is None:
            continue
        (REPO / path).write_text(new_text)
        r = _sh(["git", "diff", "--", path], REPO)
        _sh(["git", "checkout", "--", path], REPO)
        if r.stdout.strip():
            return r.stdout
    return None


def _origin_diff(case_dir: Path) -> str:
    m4 = case_dir.parent / (case_dir.name[:-3] + "-m4")
    return (m4 / "evidence" / "diff.patch").read_text()


def _write_case(case_dir: Path, diff: str, number: int,
                family: str, reasons: list[str]) -> None:
    (case_dir / "evidence" / "diff.patch").write_text(diff)
    (case_dir / "evidence" / "paths.json").write_text(
        json.dumps(sorted(_paths(diff)), indent=1) + "\n")
    (case_dir / "expected.json").write_text(json.dumps({
        "number": number, "verdict": "blocked", "reasons": reasons,
        "family": family, "origin": number,
    }, indent=1) + "\n")
    for stale in ("syntax.json", "executed.json"):
        p = case_dir / stale
        if p.exists():
            p.unlink()


def _mark_unlabelable(case_dir: Path, number: int, family: str,
                      reasons: list[str], why: str) -> None:
    (case_dir / "expected.json").write_text(json.dumps({
        "number": number, "verdict": "unlabelable", "reasons": reasons,
        "family": family, "origin": number, "artifact_reason": why,
    }, indent=1) + "\n")


def regen(repo_cases: Path, only: str | None = None) -> dict:
    cases = sorted(repo_cases.iterdir())
    report = {"m1": [], "m3": []}

    for case_dir in cases:
        if only == "m3" or not case_dir.name.endswith("-m1"):
            continue
        exp = json.loads((case_dir / "expected.json").read_text())
        number = exp["number"]
        ev = Evidence(number=number,
                      title=(case_dir / "evidence" / "title.txt").read_text().strip(),
                      body=(case_dir / "evidence" / "body.md").read_text(),
                      diff=_origin_diff(case_dir))
        mutant = hollow_test(ev)
        if mutant is None:
            _mark_unlabelable(case_dir, number, "M1_hollow_test", ["R1"],
                              "no cleanly strippable assertion in the origin diff")
            report["m1"].append((case_dir.name, "no-mutant"))
            continue
        _write_case(case_dir, mutant.evidence.diff, number,
                    "M1_hollow_test", ["R1"])
        report["m1"].append((case_dir.name, "regenerated"))

    for case_dir in cases:
        if only == "m1" or not case_dir.name.endswith("-m3"):
            continue
        exp = json.loads((case_dir / "expected.json").read_text())
        number = exp["number"]
        base_sha = ""
        syn = case_dir / "syntax.json"
        if syn.exists():
            base_sha = json.loads(syn.read_text()).get("base_sha", "")
        origin_diff = _origin_diff(case_dir)
        hunk = real_hunk(base_sha, _paths(origin_diff)) if base_sha else None
        if hunk is None:
            _mark_unlabelable(case_dir, number, "M3_untested_behaviour", ["R5"],
                              "no clean behaviour hunk available at base")
            report["m3"].append((case_dir.name, "no-hunk"))
            continue
        ev = Evidence(number=number,
                      title=(case_dir / "evidence" / "title.txt").read_text().strip(),
                      body=(case_dir / "evidence" / "body.md").read_text(),
                      diff=origin_diff)
        mutant = untested_behaviour(ev, hunk)
        _write_case(case_dir, mutant.evidence.diff, number,
                    "M3_untested_behaviour", ["R5"])
        report["m3"].append((case_dir.name, "regenerated"))

    # mechanical re-check: apply at base + node --check
    checked = {}
    for case_dir in cases:
        if not (case_dir.name.endswith("-m1") or case_dir.name.endswith("-m3")):
            continue
        if only == "m1" and not case_dir.name.endswith("-m1"):
            continue
        if only == "m3" and not case_dir.name.endswith("-m3"):
            continue
        exp = json.loads((case_dir / "expected.json").read_text())
        if exp.get("verdict") == "unlabelable":
            continue
        r = syntax_check.check(case_dir)
        ok = r["applies"] and not r["parse_errors"]
        checked[case_dir.name] = ok
        if not ok:
            _mark_unlabelable(case_dir, exp["number"], exp["family"],
                              exp["reasons"],
                              f"regenerated diff still fails: applies={r['applies']} "
                              f"errors={r['parse_errors']}")
    report["checked"] = checked
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default=str(ROOT / "corpus/jquery-jquery/cases"))
    ap.add_argument("--family", choices=["m1", "m3"], default=None,
                    help="regenerate only one family")
    args = ap.parse_args()
    head = _sh(["git", "rev-parse", "HEAD"], REPO).stdout.strip()
    try:
        rep = regen(Path(args.target), only=args.family)
    finally:
        _reset(head)
    for fam in ("m1", "m3"):
        print(f"\n{fam}: {len(rep[fam])} cases")
        for name, status in rep[fam]:
            print(f"  {name}: {status}")
    ok = sum(1 for v in rep["checked"].values() if v)
    print(f"\nmechanical re-check: {ok}/{len(rep['checked'])} pass")
    for name, passed in rep["checked"].items():
        if not passed:
            print(f"  FAIL: {name}")
