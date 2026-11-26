"""SDLC use cases for the adversarial trial suite.

Each entry is one assertion: *on this task, the facty arm beats a stock
LLM-with-tools agent on accuracy, speed, cost and risk, at a 3-turn budget.*

Selection rule for what belongs here (learned the hard way in facty-bench):
  - ground truth must be executable — rerun, revert, or bisect. Anything whose
    label is a maintainer's merge decision measures taste, not correctness, and
    32% of those labels turn out to be wrong.
  - multiple plausible causes, one symptom — where a checklist is structurally
    helpless and rival elimination is the only honest shape.
  - the discriminating evidence is cheap and mechanical, so induction and
    deduction can actually ratchet.

Run a trial: uv run --no-project python -m bench.trials_sdlc <case>
"""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

from . import trials

ROOT = Path(__file__).resolve().parent.parent


_MODULE_FOR = {  # use-case name -> module: kebab module names are illegal
    "ci-red-triage": "ci_red_triage",
    "test-demonstration": "test_demonstration",
    "docs-drift": "docs_drift",
}


def _load(case: str):
    return importlib.import_module(f"bench.sdlc.{_MODULE_FOR[case]}")


USE_CASES = {
    "ci-red-triage": {
        "task": "a CI job failed: rank real regression vs flake vs env drift vs dependency break",
        "rivals": ["regression", "flaky-test", "environment-drift", "dependency-break"],
        "label": "rerun the job on the same SHA, twice; then inspect resource metrics",
        "cost": "each case is one test run — labels are mechanical, no maintainer involved",
    },
    "test-demonstration": {
        "task": "does the added test actually demonstrate this change?",
        "rivals": ["demonstrates", "hollow-test", "unrelated-test"],
        "label": "revert the source hunk and run the test: a demonstrated change fails without its fix",
        "cost": "label = one revert-and-run — facty-bench already has the harness (bench/execute.py)",
    },
    "docs-drift": {
        "task": "does the documented claim still match the code?",
        "rivals": ["claim-supported", "claim-stale", "claim-contradicted"],
        "label": "execute the documented command, or grep the property; no human opinion survives contact",
        "cost": "cheap; this is the dogfooding gate and needs no fixtures beyond the repo",
    },
}


def run_trial(case: str) -> str:
    """One adversarial trial, reported as a pass/fail card per case."""
    spec = USE_CASES[case]
    sys.path.insert(0, str(ROOT))
    mod = _load(case)
    lines = [f"# {case}: {spec['task']}"]
    any_fail = False
    for expected, stock, facty in mod.load_cases():
        card = trials.trial_card(expected, stock, facty)
        passed = card.startswith("PASS")
        any_fail = any_fail or not passed
        lines.append(f"  {facty.arm:<18} {card}")
    lines.append("VERDICT: " + ("PASS" if not any_fail else "FAIL — use case not earned yet"))
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in USE_CASES:
        print("\n".join(f"{k:<20} {v['task']}" for k, v in USE_CASES.items()))
        raise SystemExit(1)
    print(run_trial(sys.argv[1]))
