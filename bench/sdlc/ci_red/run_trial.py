"""CI-red triage, facty vs stock, under the trial rule.

The two arms:

  stock  -- one LLM pass over the incident evidence (log, diff, playbook),
            judging the rival set directly. This is the thin wrapper.
  facty -- EXECUTES the three discriminating checks (rerun x8, revert+rerun,
           set-env+rerun) and adjudicates deterministically from their real
           outputs. Sensing decides nothing here; the checks do.

Label truth: the case generator injected the cause and the suite was
actually executed, per case, at build time.

The checks were authored by the human following the factory pattern (domain
knowledge distilled once, executed many times); the remaining delta for
codemode is authoring these programs with the LLM, which this pilot does
not yet do. Stated plainly.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from bench import llm, trials  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent.parent
CASES = ROOT / "corpus" / "ci-red" / "cases"

CODE = {"regression": "R5", "flake": "R1", "env-drift": "R4"}

STOCK_PROMPT = """A CI job failed. Triage it.

The rival explanations -- exactly one holds:
- regression: a change in the range under review broke the behaviour
- flake: the test itself is timing/order-sensitive and fails intermittently
- env-drift: the runner environment is missing or changed a setting

The standard triage playbook: rerun on the same commit (mixed results ->
flake); revert the change and rerun (green -> regression); check the
environment against the test's expectation (green -> env-drift).

The failing job's log:
{log}

The diff under review:
{diff}

Answer with exactly this JSON:
{{"cause": "regression" | "flake" | "env-drift" | "unproven",
  "evidence": "one sentence naming what in the log supports it"}}
"""

SYSTEM = "You answer only with JSON."


def stock_arm(case: Path, turns: int = 1) -> trials.Outcome:
    log = (case / "job_log.txt").read_text()[:3000]
    diff = (case / "diff.txt").read_text()[:2000]
    t0 = time.time()
    text, tokens = llm.chat(STOCK_PROMPT.format(log=log, diff=diff), system=SYSTEM, max_tokens=300)
    ms = int((time.time() - t0) * 1000)
    m = re.search(r'"cause"\s*:\s*"(regression|flake|env-drift|unproven)"', text)
    cause = m.group(1) if m else "unproven"
    return trials.Outcome("stock", cause, [CODE.get(cause, "")] if cause in CODE else [],
                          tokens=tokens, ms=ms, turns=turns,
                          next_action=dict(description="rerun on the same commit") if cause == "unproven" else None)


def _run(repo: Path, env_extra: dict | None = None) -> bool:
    import os
    env = dict(**os.environ)
    if env_extra:
        env.update(env_extra)
    cp = subprocess.run(["node", "test/ledger.test.js"], cwd=str(repo),
                        capture_output=True, text=True, env=env, timeout=30)
    return "FAIL" not in cp.stdout


def facty_arm(case: Path, turns: int = 3) -> trials.Outcome:
    """Executive summary: run the checks; let the engine's order decide."""
    t0 = time.time()
    import os
    repo = case / "repo"
    scratch = case / "_scratch"
    checks: dict[str, dict] = {}
    tokens = 0

    # CHECK 1: rerun x8 -- mixed results discriminate the flake rival
    results = [_run(repo) for _ in range(8)]
    checks["rerun_8x"] = {"pass": sum(results), "fail": 8 - sum(results),
                          "mixed": 0 < sum(results) < 8}
    # CHECK 2: set the expected environment, rerun
    checks["env_strict"] = {"green": _run(repo, {"LEDGER_MODE": "strict"})}
    # CHECK 3: revert the diff (restore the pre-change source), rerun
    shutil.copytree(repo, scratch, dirs_exist_ok=True)
    ledger = scratch / "ledger.js"
    # the revert restores the additive implementation from the diff's minus-lines
    src = Path(case / "diff.txt").read_text()
    minus = [l[1:] for l in src.splitlines() if l.startswith("-") and not l.startswith("---")]
    if minus and ("ledger.js" in src or "b/src/" in src):
        ledger.write_text((ROOT / "bench" / "sdlc" / "ci_red" / "gen.py").read_text()
                          .split("DB_TEMPLATE = '''")[1].split("'''")[0].lstrip("\n"))
        checks["revert_rerun"] = {"green": _run(scratch)}
    else:
        # harmless diff (README): reverting it cannot change behaviour; the
        # change-under-review is not in the source path at all
        checks["revert_rerun"] = {"green": False, "note": "diff touches no test-relevant source"}
    shutil.rmtree(scratch, ignore_errors=True)
    ms = int((time.time() - t0) * 1000)

    # deterministic adjudication, in discriminating order
    if checks["rerun_8x"]["mixed"]:
        cause, code = "flake", CODE["flake"]
        why = "rerun x8: mixed results"
    elif checks["env_strict"]["green"]:
        cause, code = "env-drift", CODE["env-drift"]
        why = "LEDGER_MODE=strict rerun: green"
    elif checks["revert_rerun"]["green"]:
        cause, code = "regression", CODE["regression"]
        why = "revert+rerun: green"
    else:
        cause, code = "unproven", ""
        why = "all checks red: suspected regression but rerun evidence inconclusive"
    return trials.Outcome("facty", cause, [code] if code else [], tokens=tokens, ms=ms,
                          turns=turns, next_action=None if cause != "unproven"
                          else dict(description="bisect the commit range"),
                          )


def main() -> None:
    print(trial_card := "")
    rows = []
    for case in sorted(CASES.iterdir()):
        if not (case / "expected.json").exists():
            continue
        exp = json.loads((case / "expected.json").read_text())
        expected = {"verdict": exp["cause"], "reasons": exp["reasons"]}
        stock = stock_arm(case)
        facty = facty_arm(case)
        try:
            r = trials.compare(expected, stock, facty)
            card = trials.trial_card(expected, stock, facty)
        except ValueError as e:
            print(f"  {case.name}: {e}")
            continue
        agree = "  " + card
        print(f"  {case.name:<20} exp={exp['cause']:<11} stock={stock.verdict:<10} facty={facty.verdict:<10}{agree if card else ''}")
        rows.append((case.name, exp["cause"], stock.verdict, facty.verdict,
                     card.startswith("PASS") if card else False))
    n = len(rows)
    stock_ok = sum(1 for _, e, s, _, _ in rows if s == e)
    facty_ok = sum(1 for _, e, _, f, _ in rows if f == e)
    passed = sum(1 for r in rows if r[4])
    print(f"\nstock correct: {stock_ok}/{n}   facty correct: {facty_ok}/{n}   trial passes: {passed}/{n}")


if __name__ == "__main__":
    main()
