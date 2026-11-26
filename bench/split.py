"""A stratified dev/holdout split.

The factory may only see `dev`. Every arm is scored on `holdout`, so a pack that
was constructed by iterating against dev cannot have seen its own exam.
Deterministic: same corpus, same split, every run.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DEV_PER_STRATUM = {"P-clean": 8, "P-exempt": 5, "P-violated": 11}


def build(repo_slug: str) -> dict:
    strata = json.loads((ROOT / "corpus" / repo_slug / "strata.json").read_text())
    by: dict[str, list[str]] = defaultdict(list)
    for case, stratum in sorted(strata.items()):
        by[stratum].append(case)

    dev: list[str] = []
    for stratum, n in DEV_PER_STRATUM.items():
        dev.extend(by[stratum][:n])

    holdout = [c for c in sorted(strata) if c not in set(dev)]
    split = {"dev": sorted(dev), "holdout": sorted(holdout)}
    (ROOT / "corpus" / repo_slug / "split.json").write_text(json.dumps(split, indent=1))
    return {"dev": len(dev), "holdout": len(holdout)}


if __name__ == "__main__":
    import argparse, json as _json
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="jquery/jquery")
    a = ap.parse_args()
    print(_json.dumps(build(a.repo.replace("/", "-")), indent=2))
