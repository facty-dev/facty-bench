"""Mechanical well-formedness sweep: does the case diff apply and parse?

Corpus-build step (like execute.py), not part of any arm. For each case:
check out the PR's base commit, apply the case diff, and run the language
parser (`node --check`) over every changed file. A diff that does not
apply or leaves unparsable files has no mechanical decision ground truth
for its intended family -- the case is an artifact, not a test.

Writes cases/<case>/syntax.json:
    {case, base_sha, applies, parse_errors: {path: first error line}}

Idempotent: skips cases that already have a syntax.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.execute import REPO, _apply, _base_sha, _blocks, _path, _reset  # noqa: E402


def _changed_js_paths(diff: str) -> list[str]:
    out: list[str] = []
    for block in _blocks(diff):
        path = _path(block)
        if path.endswith(".js"):
            out.append(path)
    return out


def _node_check(path: str) -> str | None:
    r = subprocess.run(
        ["node", "--check", path], cwd=str(REPO), capture_output=True, text=True, timeout=60
    )
    if r.returncode == 0:
        return None
    for ln in (r.stderr or "").splitlines():
        if ln.strip():
            return ln.strip()[:200]
    return "parse error"


def check(case_dir: Path, write: bool = True) -> dict:
    diff_text = (case_dir / "evidence" / "diff.patch").read_text()
    paths = _changed_js_paths(diff_text)

    base_sha = ""
    executed = case_dir / "executed.json"
    if executed.exists():
        base_sha = json.loads(executed.read_text()).get("base_sha", "")
    if not base_sha:
        try:
            base_sha = _base_sha(json.loads((case_dir / "expected.json").read_text())["number"])
        except RuntimeError as e:
            return {"case": case_dir.name, "base_sha": "", "applies": False,
                    "parse_errors": {}, "note": f"base sha lookup failed: {e}"}

    _reset(base_sha)
    tmp = ROOT / ".cache" / f"{case_dir.name}.syntax.diff"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(diff_text)
    applies = _apply(tmp)

    errors: dict[str, str] = {}
    if applies:
        for p in paths:
            if (REPO / p).exists():
                err = _node_check(p)
                if err:
                    errors[p] = err

    out = {"case": case_dir.name, "base_sha": base_sha,
           "applies": applies, "parse_errors": errors}
    if write:
        (case_dir / "syntax.json").write_text(json.dumps(out, indent=1))
    return out


def sweep(cases_dir: Path) -> list[dict]:
    results = []
    for case_dir in sorted(cases_dir.iterdir()):
        if not (case_dir / "evidence" / "diff.patch").exists():
            continue
        if (case_dir / "syntax.json").exists():
            results.append(json.loads((case_dir / "syntax.json").read_text()))
            continue
        r = check(case_dir)
        tag = "ok" if r["applies"] and not r["parse_errors"] else "ARTIFACT"
        print(f"{r['case']}: applies={r['applies']} parse_errors={len(r['parse_errors'])} {tag}",
              flush=True)
        results.append(r)
    return results


if __name__ == "__main__":
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(REPO),
                          capture_output=True, text=True).stdout.strip()
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "corpus/jquery-jquery/cases"
    try:
        rows = sweep(target)
    finally:
        _reset(head)
    bad = [r for r in rows if not r["applies"] or r["parse_errors"]]
    print(f"\nswept {len(rows)} cases, {len(bad)} artifacts")
    for r in bad:
        print(f"  {r['case']}: applies={r['applies']} errors={r['parse_errors']}")
