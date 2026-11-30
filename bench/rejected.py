"""The rejected-PR belt-and-suspenders measurement.

The corpus proves the gate on CONSTRUCTION-true cases (merged history +
mutations). The other half of the calibration promise: PRs the
maintainers actually rejected should also be blocked by the gate —
measured against the raw LLM judge on the same cases.

Selection is honest about its limits: a closed PR is counted as
REJECTED only when it was closed by someone other than its author
(author-closed = withdrawn, not rejected). Maintainers reject for scope
and taste as well as quality, so this is reported as a catch-rate
comparison plus per-case traces for triage — not as scored labels —
until a human has confirmed which rejections are quality rejections.
"""

from __future__ import annotations

import json
from pathlib import Path

import subprocess

from . import arms

ROOT = Path(__file__).resolve().parent.parent


def _sh(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return r.stdout if r.returncode == 0 else ""


def materialize_pr(repo: str, number: int, workdir: Path) -> Path:
    """One PR's evidence as a case dir (gh): title, body, diff."""
    workdir.mkdir(parents=True, exist_ok=True)
    case = workdir / f"pr-{number}"
    ev = case / "evidence"
    ev.mkdir(parents=True, exist_ok=True)
    pr = json.loads(_sh(["gh", "api", f"repos/{repo}/pulls/{number}"]) or "{}")
    (ev / "title.txt").write_text(pr.get("title", "") + "\n")
    (ev / "body.md").write_text(pr.get("body") or "")
    diff = _sh(["gh", "api", "-H", "Accept: application/vnd.github.diff",
                f"repos/{repo}/pulls/{number}"])
    if not diff.strip():
        raise RuntimeError(f"PR {number} has an empty diff")
    (ev / "diff.patch").write_text(diff)
    import re as _re
    paths = [m.group(1) for m in _re.finditer(
        r"^diff --git a/\S+ b/(\S+)$", diff, _re.M)]
    (ev / "paths.json").write_text(json.dumps(paths, indent=1))
    return case


def sample_rejected(repo: str, limit: int, workdir: Path) -> list[Path]:
    """Closed-unmerged PRs closed by someone other than the author."""
    pulls = json.loads(_sh(["gh", "api",
                            f"repos/{repo}/pulls?state=closed&sort=updated"
                            f"&direction=desc&per_page=100",
                            "--jq", f"[.[] | select(.merged_at == null)][0:{limit * 3}]"]
                           ) or "[]")
    out: list[Path] = []
    for p in pulls:
        if len(out) >= limit:
            break
        n = p["number"]
        # the ISSUES endpoint carries closed_by reliably (the pulls
        # endpoint leaves it null for older closes)
        closer = _sh(["gh", "api",
                      f"repos/{repo}/issues/{n}",
                      "--jq", ".closed_by.login // empty"]).strip().strip('"')
        if not closer or closer == p["user"]["login"]:
            continue  # withdrawn or unknown — not a maintainer rejection
        try:
            out.append(materialize_pr(repo, n, workdir))
        except RuntimeError:
            continue  # empty diff, nothing to judge
    return out


def measure(repo: str, limit: int = 20) -> dict:
    """Run both reviewers over maintainer-rejected PRs; report catch rates."""
    import os
    os.environ["BENCH_REPO_SLUG"] = repo.replace("/", "-")
    workdir = ROOT / ".cache" / "rejected" / repo.replace("/", "-")
    cases = sample_rejected(repo, limit, workdir)
    if not cases:
        raise RuntimeError("no rejected PRs sampled")

    rows = {}
    for arm_name, runner in (("raw LLM judge", arms.run_one_shot),
                             ("rules engine", arms.run_f_engine)):
        verdicts = []
        for case in cases:
            try:
                res = runner(case)
                verdicts.append((case.name, res.verdict, ",".join(res.reasons)))
            except Exception as e:  # noqa: BLE001 — one bad case must not end the run
                verdicts.append((case.name, "ERROR", str(e)[:60]))
        blocked = sum(1 for _, v, _ in verdicts if v == "blocked")
        rows[arm_name] = {
            "sampled": len(cases),
            "blocked": blocked,
            "catch_rate": round(blocked / max(1, len(cases)), 3),
            "cases": verdicts,
        }
    return {"repo": repo, "rejected_prs": len(cases), "reviewers": rows}
