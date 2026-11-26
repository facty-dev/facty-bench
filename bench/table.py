"""Build the comparison table across arms.

Headline numbers are computed on the **paired subset** — cases that every arm
completed — because an arm that skipped its hard cases must not look better than
one that did not.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import score

ROOT = Path(__file__).resolve().parent.parent


def load_arms(repo_slug: str) -> dict[str, dict[str, dict]]:
    runs = ROOT / "runs"
    out: dict[str, dict[str, dict]] = {}
    for d in sorted(p for p in runs.iterdir() if p.is_dir() and p.name != "_pilot_vibe"):
        rows = score.load(d / "results.jsonl")
        if rows:
            out[d.name] = {r["case"]: r for r in rows}
    return out


ARM_NAMES = {
    "naive": "Regex gate",
    "A_one_shot": "Model: one pass",
    "B_agent": "Model: self-critique",
    "C_scratch": "Model: scratchpad",
    "D_facts": "Model + fact sheet",
    "E1_frozen": "Facty: hand-written pack",
    "E1v2_frozen": "Facty: constructed pack",
    "E1v3_frozen": "Facty: corrected pack",
    "E2_free": "Model + sensed claims",
    "E1v4_quoted": "Facty: corrected pack + quotes",
    "E1v5_restrained": "Facty: constructed pack + quotes",
    "E1v6_single_rule": "Facty: one ablation-selected rule",
}

REASON_NAMES = {
    "R1": "test added but asserts nothing",
    "R2": "no issue reference",
    "R3": "public API without agreement",
    "R4": "description does not match diff",
    "R5": "behaviour change with no coverage",
}


def friendly(arm: str) -> str:
    return ARM_NAMES.get(arm, arm)


def build(repo_slug: str) -> str:
    labels = json.loads((ROOT / "corpus" / repo_slug / "labels.json").read_text())
    strata = json.loads((ROOT / "corpus" / repo_slug / "strata.json").read_text())
    per_arm = load_arms(repo_slug)
    if not per_arm:
        return "no results yet"

    shared = set.intersection(*[set(v) for v in per_arm.values()])
    split_path = ROOT / "corpus" / repo_slug / "split.json"
    if split_path.exists():
        holdout = set(json.loads(split_path.read_text())["holdout"])
        shared = shared & holdout
    lines = [
        f"paired cases (present in every arm): **{len(shared)}**",
        "",
        "| arm | n | acc | precision | recall | over-block | reason acc | abstain | tok/case | ms/case |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for arm, rows in per_arm.items():
        sub = [rows[c] for c in sorted(shared)]
        s = score.summary(sub, labels, strata)
        o, b, r = s["overall"], s["blocked"], s["reasons"]
        tok = s["tokens"] / max(1, len(sub))
        timed = [r0.get("ms", 0) for r0 in sub if r0.get("ms", 0) > 0]
        ms = sum(timed) / len(timed) if timed else 0
        lines.append(
            f"| {friendly(arm)} | {o['n']} | {o['accuracy']:.3f} | {b['precision']:.3f} | "
            f"{b['recall']:.3f} | {b['over_block_rate']:.3f} | {r['accuracy']:.3f} | "
            f"{s['abstentions']} | {tok:.0f} | {('cached' if ms == 0 else str(round(ms)))} |"
        )
    return "\n".join(lines)


def per_family(repo_slug: str) -> str:
    """Recall by mutation family — where reasoning arms should separate."""
    labels = json.loads((ROOT / "corpus" / repo_slug / "labels.json").read_text())
    families = {c: json.loads((ROOT / "corpus" / repo_slug / "cases" / c / "expected.json").read_text())["family"]
                for c in labels}
    per_arm = load_arms(repo_slug)
    arms = list(per_arm)
    fams = sorted({f for f in families.values() if f.startswith("M")})
    lines = ["| family | " + " | ".join(friendly(a) for a in arms) + " |", "|---" * (len(arms) + 1) + "|"]
    for fam in fams:
        cells = []
        for arm in arms:
            rows = per_arm[arm]
            cases = [c for c in rows if families.get(c) == fam]
            hit = sum(1 for c in cases if rows[c]["verdict"] == "blocked")
            cells.append(f"{hit}/{len(cases)}" if cases else "-")
        lines.append(f"| `{fam}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)
