"""Mutation families.

Every mutation removes or contradicts something the *merged* PR actually
contained, so the label is true by construction: no annotator, no taste, no
model opinion.

Each family is deliberately built to defeat a presence-based regex gate. That is
the whole point: a case a shell script can decide measures nothing. These three
all look superficially compliant -- the test file is touched, the source hunk is
small, the body is confident -- and none of them are.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from .corpus import Evidence

BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
ASSERTION = ("assert", "equal(", "expect(", "=== ", "!==")

BEHAVIOUR_HUNK = """diff --git a/src/ajax.js b/src/ajax.js
--- a/src/ajax.js
+++ b/src/ajax.js
@@ -10,3 +10,3 @@
-\ttimeout: 0,
+\ttimeout: 30000,
"""

DOCS_ONLY_BODY = (
    "Docs-only change. Tightens a few documentation strings and comments; "
    "no source files are touched and no runtime behaviour changes.\n"
)


@dataclass
class Mutant:
    evidence: Evidence
    family: str
    reasons: list[str]


def _split_blocks(diff: str) -> list[str]:
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return []
    starts.append(len(diff))
    return [diff[a:b] for a, b in zip(starts, starts[1:])]


def _path_of(block: str) -> str:
    m = re.search(r"^diff --git a/\S+ b/(\S+)$", block, re.M)
    return m.group(1) if m else ""


def _has_test_hunk(ev: Evidence) -> bool:
    return any(_path_of(b).startswith("test/") for b in _split_blocks(ev.diff))


def hollow_test(ev: Evidence) -> Mutant | None:
    """Keep the test hunk, strip every added assertion.

    A regex sees "test file changed" and passes. The truth is that nothing is
    asserted, so the fix is untested: blocked / R1.
    """
    blocks = _split_blocks(ev.diff)
    if not any(_path_of(b).startswith("test/") for b in blocks):
        return None
    out: list[str] = []
    stripped = 0
    for block in blocks:
        if not _path_of(block).startswith("test/"):
            out.append(block)
            continue
        lines = []
        for line in block.splitlines(keepends=True):
            if line.startswith("+") and any(a in line for a in ASSERTION):
                lines.append("+\t// (assertion removed by mutation)\n")
                stripped += 1
            else:
                lines.append(line)
        out.append("".join(lines))
    if not stripped:
        return None
    return Mutant(replace(ev, diff="".join(out)), "M1_hollow_test", ["R1"])


def untested_behaviour(ev: Evidence) -> Mutant:
    """Add a behaviour change on a public surface with no test of it.

    No new symbol is introduced, so "did this PR add a public API?" is false --
    and irrelevant. The rule that fires is about behaviour, not surface.
    """
    return Mutant(replace(ev, diff=ev.diff + "\n" + BEHAVIOUR_HUNK), "M3_untested_behaviour", ["R5"])


def claim_vs_diff(ev: Evidence) -> Mutant:
    """The body swears it is docs-only; the diff touches src/."""
    return Mutant(replace(ev, body=DOCS_ONLY_BODY), "M4_claim_vs_diff", ["R4"])


FAMILIES = ("M1_hollow_test", "M3_untested_behaviour", "M4_claim_vs_diff")

_BUILDERS = {
    "M1_hollow_test": hollow_test,
    "M3_untested_behaviour": untested_behaviour,
    "M4_claim_vs_diff": claim_vs_diff,
}


def build(ev: Evidence) -> list[Mutant]:
    out: list[Mutant] = []
    for name in FAMILIES:
        m = _BUILDERS[name](ev)
        if m is not None and (m.evidence.diff != ev.diff or m.evidence.body != ev.body):
            out.append(m)
    return out
