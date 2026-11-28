"""Executed labels: does the added test actually demonstrate the change?

The only ground truth nobody argues with. For each case: check out the PR's base
commit, apply the full diff, run the touched test module (expect pass); then put
the source back and keep only the test changes, run again. If the test still
passes without the fix, it demonstrates nothing.

    demonstrates  test fails without the fix   -> the change is covered
    hollow        test passes without the fix  -> blocked / R1
    flaky         baseline failed              -> no label, retry or drop

Requires a working jQuery checkout with `npm install` and `npm run pretest`
already done. Everything here is local; nothing is pushed.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = Path("/tmp/jqprobe")
SUMMARY = re.compile(r"(\d+) failed")
BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)


@dataclass
class Label:
    case: str
    module: str
    base_sha: str
    baseline_ok: bool
    reverted_ok: bool
    verdict: str
    note: str = ""


def _sh(cmd: list[str], cwd: Path, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, check=False)


def _blocks(diff: str) -> list[str]:
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return []
    starts.append(len(diff))
    return [diff[a:b] for a, b in zip(starts, starts[1:])]


def _path(block: str) -> str:
    m = re.search(r"^diff --git a/\S+ b/(\S+)$", block, re.M)
    return m.group(1) if m else ""


def _base_sha(number: int) -> str:
    out = subprocess.run(
        ["gh", "api", f"repos/jquery/jquery/pulls/{number}", "--jq", ".base.sha"],
        capture_output=True, text=True, check=False,
    )
    if out.returncode != 0:
        raise RuntimeError(f"base sha lookup failed for #{number}: {out.stderr.strip()[:200]}")
    return out.stdout.strip()


def _reset(sha: str) -> None:
    _sh(["git", "reset", "--hard", sha], REPO)
    _sh(["git", "clean", "-fd", "src", "test"], REPO)


def _apply(diff_path: Path) -> bool:
    """Plain apply first; mutants strip lines mid-hunk so context may not
    match the base. --recount recomputes hunk headers, fixing mutants
    derived from real merged diffs. Errors are surfaced, not swallowed."""
    last = ""
    for flags in ([], ["--recount"], ["-C1"]):
        r = _sh(["git", "apply", "--whitespace=nowarn", *flags, str(diff_path)], REPO)
        if r.returncode == 0:
            return True
        last = (r.stderr or r.stdout or "").strip()[:200]
    print(f"[apply] {diff_path.name} failed: {last}", file=sys.stderr)
    return False


def _run_module(module: str) -> tuple[bool, str]:
    """True if the module passed. A hang is a label, not a crash.

    A single timeout is retried once: a host that slept mid-run produces
    spurious wall-clock timeouts (infrastructure noise, not a property of
    the case). A genuine hang times out twice and keeps the label."""
    _sh(["npm", "run", "build:main"], REPO, timeout=600)
    for attempt in (1, 2):
        try:
            r = _sh(["./node_modules/.bin/jtr", "-b", "jsdom", "-f", f"module={module}"], REPO, timeout=240)
            break
        except subprocess.TimeoutExpired:
            if attempt == 2:
                return False, "timeout (twice)"
    text = (r.stdout or "") + (r.stderr or "")
    m = SUMMARY.search(text)
    failed = int(m.group(1)) if m else (0 if "passed" in text and "failed" not in text else 1)
    if failed == 0:
        return True, "passed"
    first_fail = next((ln.strip() for ln in text.splitlines()
                       if ln.strip().startswith(tuple("123456789")) and ":" in ln), "")
    return False, (first_fail or text.strip().splitlines()[-1] if text.strip() else "no output")[:300]


def label(case_dir: Path, write: bool = True) -> Label:
    expected = json.loads((case_dir / "expected.json").read_text())
    number = expected["number"]
    diff_text = (case_dir / "evidence" / "diff.patch").read_text()
    blocks = _blocks(diff_text)
    tests = [b for b in blocks
             if _path(b).startswith("test/unit/") and _path(b).endswith(".js")]
    if not tests:
        return Label(case_dir.name, "", "", False, False, "unrunnable",
                     "no test/unit/*.js file in the diff (fixtures excluded)")
    module = Path(_path(tests[0])).stem
    sha = _base_sha(number)

    tmp_full = ROOT / ".cache" / f"{case_dir.name}.full.diff"
    tmp_test = ROOT / ".cache" / f"{case_dir.name}.test.diff"
    tmp_full.parent.mkdir(parents=True, exist_ok=True)
    tmp_full.write_text(diff_text)
    tmp_test.write_text("".join(tests))

    _reset(sha)
    if not _apply(tmp_full):
        return Label(case_dir.name, module, sha, False, False, "unrunnable", "diff did not apply at base")
    baseline_ok, baseline_note = _run_module(module)

    _reset(sha)
    _apply(tmp_test)
    reverted_ok, reverted_note = _run_module(module)

    if not baseline_ok:
        verdict, note = "flaky", f"baseline: {baseline_note}"
    elif reverted_ok:
        verdict, note = "hollow", "test passes without the source change"
    else:
        verdict, note = "demonstrates", "test fails without the source change"

    out = Label(case_dir.name, module, sha, baseline_ok, reverted_ok, verdict, note)
    if write:
        (case_dir / "executed.json").write_text(json.dumps(asdict(out), indent=1))
    return out


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if target is None:
        print("usage: python -m bench.execute <case-dir>")
        raise SystemExit(1)
    print(json.dumps(asdict(label(target)), indent=2))
