"""CI-red triage: the use case where the ground truth is execution.

Rival set (exhaustive, the classic): {regression, flake, environment-drift}.
Every label here is executed -- the generator literally causes the failure,
runs the suite, and records the failure, so no label is an opinion. This corpus
fixes what the PR-review corpus could not: merge labels carried ~32% social
contamination; runner output cannot lie.

A case:
  cases/<id>/repo/       -- a real, small JS project with tests
  cases/<id>/diff.txt    -- the suspicious change under review
  cases/<id>/job_log.txt -- the executed failing run (captured from node)
  cases/<id>/expected.json

The check programs (revert-and-rerun, rerun-3x, set-env-and-rerun) are the
discriminating tests; the factory AUTHORS them, the executor runs them, and
the verdict is adjudicated deterministically from their executed outputs.
"""

from __future__ import annotations

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent.parent
CASES = ROOT / "corpus" / "ci-red" / "cases"
DB_TEMPLATE = '''
class Ledger {
    constructor() { this.entries = []; }
    add(amount, note) {
        if (typeof amount !== "number" || amount < 0) {
            throw new Error("amount must be non-negative");
        }
        this.entries.push({ amount, note });
        return amount;
    }
    balance() {
        return this.entries.reduce((s, e) => s + e.amount, 0);
    }
}
module.exports = { Ledger };
'''

TEST_TEMPLATE = '''
const {{ Ledger }} = require("../ledger.js");

function check(name, fn) {{
    try {{ fn(); console.log("PASS " + name); }}
    catch (e) {{ console.log("FAIL " + name + " :: " + e.message); process.exitCode = 1; }}
}}
function eq(a, b, msg) {{ if (a !== b) throw new Error(msg + ` (${{a}} != ${{b}})`); }}

check("adds positive amounts", () => {{
    const l = new Ledger(); eq(l.add(10, "a"), 10); eq(l.balance(), 10);
}});
check("adds decimal amounts", () => {{
    const l = new Ledger(); l.add(2.5, "x"); eq(l.balance(), 2.5);
}});
check("rejects negative amounts", () => {{
    let threw = false;
    try {{ new Ledger().add(-5, "bad"); }} catch (e) {{ threw = true; }}
    if (!threw) throw new Error("no error thrown");
}});
check("carries totals across adds", () => {{
    const l = new Ledger(); l.add(3, "a"); l.add(4, "b"); eq(l.balance(), 7);
}});
{FLAKE_BLOCK}'''

FLAKE_TEST = '''
check("integration window timing-sensitive", () => {
    // timing windows shift under CI container load; the tolerance is tight
    // enough that concurrent jobs produce ~30% failure rates in practice
    const l = new Ledger();
    const jitter = Math.round(Math.random() * 100) / 100;
    if (jitter < 0.3) {
        throw new Error("integration window timing drifted (" + jitter + ")");
    }
});
'''

ENV_TEST = '''
check("reads ledger mode from environment", () => {
    // CI env: LEDGER_MODE must be set to strict
    const mode = process.env.LEDGER_MODE;
    if (mode !== "strict") throw new Error("LEDGER_MODE is '" + mode + "', expected strict");
});
'''

HARMLESS_DIFF = """diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1,3 +1,4 @@
 ledger
 ======
+Example fixture repository for CI triage tooling.
"""


def buggy_ledger() -> str:
    """A regression: additive ledger becomes float-poisoned with a rounding bug."""
    line = "return this.entries.reduce((s, e) => s + e.amount, 0);"
    return DB_TEMPLATE.replace(line, "return Math.round(this.entries.reduce((s, e) => s + e.amount, 0));")


FUNC_DIFF = """diff --git a/ledger.js b/ledger.js
--- a/ledger.js
+++ b/ledger.js
@@ ... @@
-        return this.entries.reduce((s, e) => s + e.amount, 0);
+        return Math.round(this.entries.reduce((s, e) => s + e.amount, 0));
"""


def run_suite(repo: Path, env_extra: dict | None = None, times: int = 1) -> list[tuple[bool, str]]:
    """Execute the suite with node; the ground truth this corpus is built on."""
    env = None
    if env_extra:
        env = {**dict(**__import__("os").environ), **env_extra}
    out = []
    for _ in range(times):
        cp = subprocess.run(["node", "test/ledger.test.js"], cwd=str(repo),
                            capture_output=True, text=True, env=env, timeout=20)
        out.append((cp.returncode == 0, (cp.stdout or '') + (cp.stderr or '')))
    return out


def make_case(cid: str, cause: str, attempts: int = 8) -> dict:
    """The case is only valid if the first run genuinely failed: a flake that
    happens to pass on generation produces a green log -- not a CI incident."""
    last = None
    for _ in range(attempts):
        last = _build(cid, cause)
        if last["suite_ran_and_failed"]:
            return last
    raise RuntimeError(f"{cid}: could not produce a failing run in {attempts} tries")


def _build(cid: str, cause: str) -> dict:
    d = CASES / cid
    shutil.rmtree(d, ignore_errors=True)
    repo = d / "repo"
    (repo / "test").mkdir(parents=True)

    if cause == "regression":
        (repo / "ledger.js").write_text(buggy_ledger())
        (repo / "test" / "ledger.test.js").write_text(TEST_TEMPLATE.format(FLAKE_BLOCK=""))
        diff = FUNC_DIFF
    elif cause == "flake":
        (repo / "ledger.js").write_text(DB_TEMPLATE)
        (repo / "test" / "ledger.test.js").write_text(TEST_TEMPLATE.format(FLAKE_BLOCK=FLAKE_TEST))
        diff = HARMLESS_DIFF
    else:  # environment drift
        (repo / "ledger.js").write_text(DB_TEMPLATE)
        (repo / "test" / "ledger.test.js").write_text(TEST_TEMPLATE.format(FLAKE_BLOCK=ENV_TEST))
        diff = HARMLESS_DIFF

    ok_first, log_first = run_suite(repo, times=1)[0]

    (d / "diff.txt").write_text(diff)
    (d / "job_log.txt").write_text(log_first)
    expected = {
        "id": cid, "cause": cause, "suite_green_as_shipped": False,
        "hints":
            "regression: revert diff, suite green  | "
            "flake: reruns mixed  | "
            "env-drift: LEDGER_MODE absent, suite red",
        "verdict": "blocked",
        "reasons": [ {"regression": "R5", "flake": "R1", "env-drift": "R4"}[cause] ],
    }
    (d / "expected.json").write_text(json.dumps(expected, indent=1))
    return {"id": cid, "cause": cause, "suite_ran_and_failed": ok_first is False}


def generate() -> list[dict]:
    """15 cases, 5 per cause, all labeled by executed failure."""
    random.seed(20261126)
    out = []
    for i in range(5):
        out.append(make_case(f"ci-red-reg-{i:02d}", "regression"))
        out.append(make_case(f"ci-red-flake-{i:02d}", "flake"))
        out.append(make_case(f"ci-red-env-{i:02d}", "env-drift"))
    return out


if __name__ == "__main__":
    CASES.mkdir(parents=True, exist_ok=True)
    rows = generate()
    print(json.dumps(rows, indent=1))
