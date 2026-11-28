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
# A line that STARTS an assertion statement (assert.* call, or old-style
# QUnit global asserts). assert.expect(N) declarations are INCLUDED: a
# kept expect(N) whose assertions were stripped fails QUnit at runtime
# (expected N, ran 0) and the executed harness refuses to label the case.
# Scaffold lines -- QUnit.test/module headers, function( assert )
# parameters -- still do not match (they are not line-anchored asserts).
_EXPECT_DECL = re.compile(r"^\s*assert\.expect\s*\(")
_ASSERT_START = re.compile(
    r"^\s*(?:assert\.[A-Za-z_$][\w$]*\s*\("
    r"|(?:strictEqual|deepEqual|notStrictEqual|notEqual|propEqual"
    r"|notPropEqual|equal|ok)\s*\()")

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
    """Keep the test hunk, remove whole assertion statements.

    A regex sees "test file changed" and passes. The truth is that nothing
    is asserted, so the fix is untested: blocked / R1.

    Statements are removed whole, balanced: the walk consumes the added
    lines from the assertion call until its delimiters close, so the test
    file still parses. The original line-level stripper replaced single
    lines mid-construct and orphaned closers -- the artifact sweep found
    18/18 mutants syntactically invalid (node --check), unlabelable by
    the executed harness. Assertions that continue into context lines
    (not fully added) are left in place: they cannot be removed cleanly.
    """
    from .syntax import _Balance

    blocks = _split_blocks(ev.diff)
    if not any(_path_of(b).startswith("test/") for b in blocks):
        return None
    out: list[str] = []
    stripped = 0
    for block in blocks:
        if not _path_of(block).startswith("test/"):
            out.append(block)
            continue
        lines = block.splitlines(keepends=True)
        # process per HUNK: a context `assert.expect( N )` only dooms the
        # hunk it lives in (same test), not the whole file
        groups: list[list[str]] = [[]]
        for ln in lines:
            if ln.startswith("@@") and len(groups[-1]) > 1:
                groups.append([])
            groups[-1].append(ln)
        block_out: list[str] = []
        for group in groups:
            res: list[str] = []
            hunk_stripped = 0
            i = 0
            while i < len(group):
                line = group[i]
                body = line[1:] if line.startswith("+") and not line.startswith("+++") else None
                if body is not None and _ASSERT_START.match(body):
                    walker = _Balance("js")
                    j = i
                    end = None
                    while j < len(group):
                        lj = group[j]
                        if not (lj.startswith("+") and not lj.startswith("+++")):
                            break  # continues into context: cannot strip cleanly
                        walker.feed([lj[1:]])
                        j += 1
                        if walker.balance == 0:
                            end = j
                            break
                    if end is not None:
                        res.append("+\t// (assertion removed by mutation)\n")
                        hunk_stripped += 1
                        i = end
                        continue
                res.append(line)
                i += 1
            # A pre-existing `assert.expect( N )` (a context line) survives
            # the strip; with its assertions removed the test fails QUnit
            # at runtime (expected N, ran 0) and the executed harness
            # refuses to label. Hunks whose expect declaration cannot be
            # removed are left intact -- hollowing them is not clean.
            if hunk_stripped and any(
                    ln.startswith(" ") and _EXPECT_DECL.match(ln[1:])
                    for ln in group):
                block_out.append("".join(group))
            else:
                stripped += hunk_stripped
                block_out.append("".join(res))
        out.append("".join(block_out))
    if not stripped:
        return None
    return Mutant(replace(ev, diff="".join(out)), "M1_hollow_test", ["R1"])


def untested_behaviour(ev: Evidence, hunk: str | None = None) -> Mutant:
    """Add a behaviour change on a public surface with no test of it.

    No new symbol is introduced, so "did this PR add a public API?" is false --
    and irrelevant. The rule that fires is about behaviour, not surface.

    The hunk is supplied by the caller: a real change generated against the
    PR's base commit (regen.py), so the combined diff applies and parses.
    The old fixed BEHAVIOUR_HUNK never applied at any base (20/20 mutants
    failed `git apply` -- the artifact sweep).
    """
    return Mutant(replace(ev, diff=ev.diff + "\n" + (hunk or BEHAVIOUR_HUNK)),
                 "M3_untested_behaviour", ["R5"])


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
