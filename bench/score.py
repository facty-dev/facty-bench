"""Scoring: the metrics that decide the experiment.

Primary metric is recall at a fixed precision floor on `blocked`, because a gate
that blocks wrongly gets uninstalled -- precision is the constraint, not the
objective. Accuracy is reported, but it is never the headline.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path


def load(results: Path) -> list[dict]:
    if not results.exists():
        return []
    return [json.loads(line) for line in results.read_text().splitlines() if line.strip()]


def three_way(rows: list[dict], expected: dict[str, dict]) -> dict:
    """Accuracy over cases with a label, plus a confusion matrix."""
    scored = [r for r in rows if r["case"] in expected]
    correct = sum(1 for r in scored if r["verdict"] == expected[r["case"]]["verdict"])
    conf: dict[str, Counter] = defaultdict(Counter)
    for r in scored:
        conf[expected[r["case"]]["verdict"]][r["verdict"]] += 1
    return {
        "n": len(scored),
        "correct": correct,
        "accuracy": round(correct / max(1, len(scored)), 3),
        "confusion": {k: dict(v) for k, v in conf.items()},
    }


def blocked_decisions(rows: list[dict], expected: dict[str, dict]) -> dict:
    """Precision/recall treating `blocked` as the positive class."""
    scored = [r for r in rows if r["case"] in expected]
    tp = sum(1 for r in scored if r["verdict"] == "blocked" and expected[r["case"]]["verdict"] == "blocked")
    fp = sum(1 for r in scored if r["verdict"] == "blocked" and expected[r["case"]]["verdict"] != "blocked")
    fn = sum(1 for r in scored if r["verdict"] != "blocked" and expected[r["case"]]["verdict"] == "blocked")
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "over_block_rate": round(fp / max(1, tp + fp), 3),
    }


def reason_accuracy(rows: list[dict], expected: dict[str, dict]) -> dict:
    """Did the system name the right rule, not just the right verdict?

    Reason codes are what makes a block actionable; a gate that blocks for the
    wrong stated reason is a gate nobody trusts.
    """
    scored = [r for r in rows if r["case"] in expected and r["verdict"] == "blocked"]
    exact = sum(1 for r in scored if sorted(r.get("reasons", [])) == sorted(expected[r["case"]].get("reasons", [])))
    return {"n": len(scored), "exact": exact, "accuracy": round(exact / max(1, len(scored)), 3)}


def by_stratum(rows: list[dict], expected: dict[str, dict], strata: dict[str, str]) -> dict:
    out: dict[str, dict] = {}
    for name in sorted(set(strata.values())):
        subset = [r for r in rows if r["case"] in expected and strata[r["case"]] == name]
        out[name] = three_way(subset, expected)
    return out


def summary(rows: list[dict], expected: dict[str, dict], strata: dict[str, str]) -> dict:
    return {
        "overall": three_way(rows, expected),
        "blocked": blocked_decisions(rows, expected),
        "reasons": reason_accuracy(rows, expected),
        "by_stratum": by_stratum(rows, expected, strata),
        "abstentions": sum(1 for r in rows if r["verdict"] == "unproven"),
        "silence_rate": round(sum(1 for r in rows if r["verdict"] == "ready") / max(1, len(rows)), 3),
        "tokens": sum(r.get("tokens", 0) or 0 for r in rows),
    }
