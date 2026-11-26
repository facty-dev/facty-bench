"""Conformance trials: a use case passes only if we beat a stock agent on it.

Not a leaderboard. A test suite. Each use case is one assertion: given the same
task, the same evidence and the same budget, did the facty arm beat a stock
LLM-with-tools agent on all four axes?

The budget is deliberately generous to the baseline: both sides get up to three
turns (model calls / tool round-trips). A stock agent with tools and three turns
is the strongest fair comparison, and beating it is the only claim worth making.

Four axes, and no averaging. Averaging lets a cheap wrong answer beat an
expensive right one:
    accuracy  verdict correct, and the reason correct when blocked
    speed     wall-clock per decision
    cost      tokens per decision
    risk      false blocks on good cases; abstentions with no next action

The pass rule is deliberately asymmetric: we may not lose risk, and must be
strictly better on at least three of the four. Ties count as losses.
"""

from __future__ import annotations

from dataclasses import dataclass, field

TURN_BUDGET = 3


@dataclass
class Outcome:
    """What one arm produced for one case, under a turn budget."""

    arm: str
    verdict: str
    reasons: list[str] = field(default_factory=list)
    tokens: int = 0
    ms: int = 0
    turns: int = 1
    next_action: dict | None = None


def _accuracy(o: Outcome, expected: dict) -> float:
    """Verdict must be right; a block must also name the right reason."""
    if o.verdict != expected["verdict"]:
        return 0.0
    if expected["verdict"] == "blocked" and expected.get("reasons"):
        return 1.0 if set(expected["reasons"]) & set(o.reasons) else 0.5
    return 1.0


def _risk(o: Outcome, expected: dict) -> float:
    """0 is bad. Penalises false blocks, and abstentions that lead nowhere."""
    score = 1.0
    if o.verdict == "blocked" and expected["verdict"] == "ready":
        score -= 1.0
    if o.verdict == "unproven" and not o.next_action:
        score -= 0.5
    return max(0.0, score)


def compare(expected: dict, stock: Outcome, facty: Outcome) -> dict:
    """Per-axis comparison for one case. Higher is better on every axis.

    Fairness is enforced, not assumed: both arms get exactly the same turn
    allowance. An arm that exceeds it disqualifies the trial, because a budget
    violation is a different experiment.
    """
    if max(stock.turns, facty.turns) > TURN_BUDGET:
        raise ValueError(
            f"turn parity violated: stock {stock.turns}, facty {facty.turns}, "
            f"budget {TURN_BUDGET} -- the trial is invalid, not merely failed")
    axes = {
        "accuracy": (_accuracy(facty, expected), _accuracy(stock, expected)),
        "speed": (1.0 / max(1, facty.ms), 1.0 / max(1, stock.ms)),
        "cost": (1.0 / max(1, facty.tokens), 1.0 / max(1, stock.tokens)),
        "risk": (_risk(facty, expected), _risk(stock, expected)),
    }
    wins = {k: (v[0] > v[1]) for k, v in axes.items()}
    losses = {k: (v[0] < v[1]) for k, v in axes.items()}
    return {
        "axes": {k: {"facty": round(v[0], 6), "stock": round(v[1], 6)} for k, v in axes.items()},
        "wins": wins,
        "losses": losses,
        "passed": (not losses["risk"]) and (not losses["accuracy"]) and sum(wins.values()) >= 3,
    }


def assert_beats(expected: dict, stock: Outcome, facty: Outcome, case: str = "") -> None:
    """The conformance assertion. Raises with the axes, so a failure is diagnosable."""
    result = compare(expected, stock, facty)
    if result["passed"]:
        return
    won = [k for k, v in result["wins"].items() if v]
    lost = [k for k, v in result["losses"].items() if v]
    raise AssertionError(
        f"{case or facty.arm}: facty did not beat the stock agent. "
        f"won={won or 'nothing'} lost={lost or 'nothing'} "
        f"(need: no loss on risk/accuracy, and >=3 wins). axes={result['axes']}"
    )


def trial_card(expected: dict, stock: Outcome, facty: Outcome) -> str:
    """One-line rendering for test output."""
    r = compare(expected, stock, facty)
    marks = {k: ("win" if r["wins"][k] else "LOSS" if r["losses"][k] else "tie") for k in r["axes"]}
    return (
        f"{'PASS' if r['passed'] else 'FAIL'}  "
        f"acc {r['axes']['accuracy']['facty']:.2f}/{r['axes']['accuracy']['stock']:.2f}  "
        f"speed {marks['speed']}  cost {marks['cost']}  risk {marks['risk']}"
    )


USE_CASES = {
    "jquery-pr-merge": {
        "task": "decide whether a pull request is review-ready",
        "labels": "corpus/jquery-jquery/labels.json",
        "stock": "one-shot or 3-turn agent with shell + file tools",
        "facty": "sense -> rival set -> abduct.decide (frozen)",
        "measured": {"accuracy": (0.855, 0.681), "precision": (1.000, 0.623), "abstain": (0, 0)},
    },
}
