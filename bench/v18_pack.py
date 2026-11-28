"""v18: v14 + R9, the mechanical well-formedness pre-rule.

Resilience to unverifiable changesets: a diff whose added lines orphan
closers cannot parse, so no behavioural judgment is possible -- the gate
blocks it mechanically, BEFORE any sensing call. This is the lesson of the
corpus artifact sweep: 18/18 hollow-test mutants were silently judged
(ready or blocked on vibes) when the honest, cheap, deterministic answer
was "this changeset does not even parse".

Pipeline: R9 (deterministic, zero tokens) -> v14 (sense 1 claim, adjudicate
with ontology-scoped rules). R9 firing skips sensing entirely.
"""

from __future__ import annotations

import time
from pathlib import Path

from . import research, syntax, v12_pack


def decide(case_dir: Path, onto) -> dict:
    diff = (case_dir / "evidence" / "diff.patch").read_text()

    # R9: changeset well-formedness (mechanical, pre-sensing)
    orphans = syntax.orphans(diff)
    if orphans:
        detail = "; ".join(f"{d.path}: added {d.added} vs deleted {d.deleted}"
                          for d in orphans)
        return {
            "verdict": "blocked",
            "reasons": ["R9"],
            "trace": [f"R9 fires: added lines orphan closers — the post-patch "
                      f"file cannot parse ({detail}); no sensing needed"],
            "tokens": 0,
        }

    out = v12_pack.decide(case_dir, onto)
    return out
