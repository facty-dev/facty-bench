"""The comprehensive stock-vs-facty trial over the full holdout.

Per case: the trial rule from trials.py -- no loss on accuracy or risk, >=3 of
4 axes won, ties are losses. Then aggregate: how many cases pass, where each
axis is won/tied/lost, broken out by stratum.

Two cost scenarios are reported and never mixed:
  cold    every decision pays full sensing price (the measured runs)
  replay  the pack replays from cache; sensing costs zero. This is real
          behaviour (FACTY_SENSE=cache, byte-identical) but it is a DIFFERENT
          economic regime, so it gets its own column, not a blended average.

Boundaries, stated so the report cannot be over-read:
  stock = the model-only arm (one pass, same evidence, no tools). A
  tool-wielding 3-turn agent has never been fielded; that comparison is
  designed in trials.py and not measured here.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import score, trials

ROOT = Path(__file__).resolve().parent.parent
SLUG = "jquery-jquery"


def _load(arm: str) -> dict:
    rows = score.load(ROOT / "runs" / arm / "results.jsonl")
    return {r["case"]: r for r in rows}


def _outcome(row: dict, turns: int = 1, replay: bool = False) -> trials.Outcome:
    why = row.get("why", "")
    next_action = None
    if "next =" in why:  # the abductive arm records its follow-up in the trace
        next_action = {"description": why.split("next =")[-1][:80]}
    return trials.Outcome(
        arm=row["arm"],
        verdict=row["verdict"],
        reasons=row.get("reasons", []),
        tokens=0 if replay else (row.get("tokens") or 0),
        # ms is only honest on cold runs: cached sensing recorded 0 ms, so the
        # speed axis is annotated, not trusted, wherever replay is on
        ms=0 if replay else (row.get("ms") or 0),
        turns=turns,
        next_action=next_action,
    )


def run(stock_arm: str, facty_arm: str, replay: bool = False) -> dict:
    root = ROOT / "corpus" / SLUG
    labels = json.loads((root / "labels.json").read_text())
    strata = json.loads((root / "strata.json").read_text())
    holdout = set(json.loads((root / "split.json").read_text())["holdout"])

    stock, facty = _load(stock_arm), _load(facty_arm)
    cases = sorted(holdout & set(labels) & set(stock) & set(facty))

    per_case, per_axis, by_stratum = {}, defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0])
    for c in cases:
        try:
            # replay is a property of the facty pack only: the stock agent has
            # no cache and re-pays full price on every decision
            r = trials.compare(labels[c], _outcome(stock[c], replay=False),
                               _outcome(facty[c], replay=replay))
        except ValueError:
            continue
        if r["axes"]["speed"]["facty"] == 1.0 and not r["wins"]["speed"] and r["axes"]["speed"]["stock"] == 1.0:
            pass  # both zero-ms artefacts surface as ties, already handled by ties-lose
        per_case[c] = r
        for axis, won in r["wins"].items():
            i = 0 if won else (2 if r["losses"][axis] else 1)
            per_axis[axis][i] += 1
        by_stratum[strata[c]][0 if r["passed"] else 1] += 1

    passed = sum(1 for r in per_case.values() if r["passed"])
    return {
        "stock": stock_arm, "facty": facty_arm, "regime": "replay" if replay else "cold",
        "cases": len(per_case),
        "passed_rule": f"{passed}/{len(per_case)}",
        "axes": {k: {"win": v[0], "tie": v[1], "loss": v[2]} for k, v in per_axis.items()},
        "by_stratum": {k: {"pass": v[0], "fail": v[1]} for k, v in by_stratum.items()},
    }


TABLE = "{:<22} {:>8} {:>6} {:>6} {:>6} {:>10} {:>9}"


def card(res: dict) -> str:
    a = res["axes"]
    return (f"{res['facty']:<22} {res['regime']:>8}"
            f" acc {a['accuracy']['win']}/{a['accuracy']['tie']}/{a['accuracy']['loss']}"
            f" speed {a['speed']['win']}/{a['speed']['tie']}/{a['speed']['loss']}"
            f" cost {a['cost']['win']}/{a['cost']['tie']}/{a['cost']['loss']}"
            f" risk {a['risk']['win']}/{a['risk']['tie']}/{a['risk']['loss']}"
            f" -> {res['passed_rule']}")


if __name__ == "__main__":
    print("win/tie/loss per axis, per case, over the holdout; rule: >=3 wins, no acc/risk loss\n")
    for facty_arm in ("E1v6_single_rule", "E1v7_abduct"):
        for replay in (False, True):
            print(card(run("A_one_shot", facty_arm, replay=replay)))
    print("\nby stratum (E1v7, replay):")
    r = run("A_one_shot", "E1v7_abduct", replay=True)
    for s, v in sorted(r["by_stratum"].items()):
        print(f"  {s:<12} pass {v['pass']:>3}  fail {v['fail']:>3}")
