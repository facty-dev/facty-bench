"""A correctness rubric that does not depend on who merged what.

Merge outcomes carry social bias: timing, contributor relationship, review
capacity, "we'll fix it later". A gate graded against them is graded against
taste. This module builds labels from four checks that are mechanical and
reproducible from the diff alone, so a third party can re-derive every label.

    C1  the change is demonstrated by a test
        the added test lines reference a symbol the diff actually changed

    C2  the description does not contradict the diff
        a body that claims "docs only" while touching src is false on its face

    C3  new public surface has a recorded discussion
        a new exported entry point with no issue/PR reference anywhere

    C4  a build/tooling change that alters behaviour carries a test
        build/ or tools/ changes are not automatically exempt from coverage

A PR fails the rubric if any check fires. Nothing here consults a maintainer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

DOCS_ONLY = re.compile(r"\bdocs-only\b|\bdocumentation only\b|\bno source files? (?:are )?touched\b", re.I)
PUBLIC_ADD = re.compile(r"^\+jQuery(?:\.fn)?\.[A-Za-z_$][\w$]*\s*=", re.M)
EXPORTS_ADD = re.compile(r'^\+\s*"(?:exports|imports|main|module)"\s*:', re.M)
ISSUE_REF = re.compile(r"#\d+|\bgh-\d+|\bissue\b|\bdiscussion\b", re.I)
FILE_HEADER = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)
TOKEN = re.compile(r"[A-Za-z_$][\w$-]{3,}")

STOP = {
    "this", "that", "with", "from", "true", "false", "null", "undefined", "return",
    "function", "var", "let", "const", "typeof", "the", "and", "for", "when",
    "test", "tests", "http", "https", "jquery", "module", "exports", "import",
}


@dataclass
class Rubric:
    failed: list[str]
    detail: dict

    @property
    def verdict(self) -> str:
        return "blocked" if self.failed else "ready"


def _blocks(diff: str) -> list[str]:
    starts = [m.start() for m in re.finditer(r"^diff --git a/\S+ b", diff, re.M)]
    if not starts:
        return []
    starts.append(len(diff))
    return [diff[a:b] for a, b in zip(starts, starts[1:])]


def _lines(block: str, sign: str) -> list[str]:
    return [ln[1:] for ln in block.splitlines() if ln.startswith(sign) and not ln.startswith(sign * 3)]


def _ids(lines: list[str]) -> set[str]:
    out: set[str] = set()
    for ln in lines:
        for tok in TOKEN.findall(ln):
            if tok.lower() not in STOP:
                out.add(tok)
    return out


def assess(title: str, body: str, diff: str) -> Rubric:
    blocks = _blocks(diff)
    src = [b for b in blocks if re.search(r"^diff --git a/\S+ b/src/", b, re.M)]
    tests = [b for b in blocks if re.search(r"^diff --git a/\S+ b/test/", b, re.M)]
    paths = FILE_HEADER.findall(diff)

    failed: list[str] = []
    detail: dict = {}

    # C1 — is the change demonstrated by a test?
    if src:
        src_added = _ids([ln for b in src for ln in _lines(b, "+")])
        src_removed = _ids([ln for b in src for ln in _lines(b, "-")])
        changed = {t for t in (src_added | src_removed) if t in src_added and t in src_removed}
        new = src_added - src_removed
        test_added = _ids([ln for b in tests for ln in _lines(b, "+")])
        touched = (changed | new) & test_added
        detail["c1_changed_symbols"] = len(changed | new)
        detail["c1_referenced_by_test"] = len(touched)
        if not tests or not touched:
            failed.append("C1")

    # C2 — does the body contradict the diff?
    if src and DOCS_ONLY.search(body):
        failed.append("C2")

    # C3 — new public surface with no recorded discussion
    if (PUBLIC_ADD.search(diff) or EXPORTS_ADD.search(diff)) and not ISSUE_REF.search(body):
        failed.append("C3")

    # C4 — build/tooling behaviour change without a test
    chore = [p for p in paths if re.match(r"(build|tools|Makefile|Gruntfile)", p)]
    if chore and not tests:
        failed.append("C4")

    return Rubric(failed, detail)
