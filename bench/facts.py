"""Deterministic fact extraction: a frozen case becomes typed Facty facts.

No model in this step, by design. Every fact below is a mechanical property of
the diff or the body, so the E1 arm's evidence is reproducible byte for byte.
The LLM only enters in the arms that need to *read* prose; here the prose is
one regex away from a typed fact.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

BLOCK = re.compile(r"^diff --git a/\S+ b", re.M)
BLOCK_PATH = re.compile(r"^diff --git a/\S+ b/(\S+)$", re.M)
PUBLIC_API_ADD = re.compile(r"^\+jQuery(?:\.fn)?\.[A-Za-z_$][\w$]*\s*=", re.M)
DOCS_ONLY = re.compile(r"\bdocs-only\b|\bdocumentation only\b|\bno source files? (?:are )?touched\b", re.I)
ASSERTION = ("assert", "equal(", "expect(", "===", "!==")

SUBJECT = "PR"


def _blocks(diff: str) -> list[str]:
    starts = [m.start() for m in BLOCK.finditer(diff)]
    if not starts:
        return []
    starts.append(len(diff))
    return [diff[a:b] for a, b in zip(starts, starts[1:])]


def _path(block: str) -> str:
    m = BLOCK_PATH.search(block)
    return m.group(1) if m else ""


def _module(path: str) -> str:
    """src/ajax.js -> ajax ; test/unit/ajax.js -> ajax"""
    return Path(path).stem


def extract(case_dir: Path) -> dict:
    body = (case_dir / "evidence" / "body.md").read_text()
    diff = (case_dir / "evidence" / "diff.patch").read_text()
    blocks = _blocks(diff)

    src = {_module(p) for p in map(_path, blocks) if p.startswith("src/")}
    tests = {_module(p) for p in map(_path, blocks) if p.startswith("test/")}

    test_added_lines = [
        line
        for b in blocks
        if _path(b).startswith("test/")
        for line in b.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]

    return {
        "touchesSrc": bool(src),
        "touchesTest": bool(tests),
        "addsAssertions": any(a in line for line in test_added_lines for a in ASSERTION),
        "addsPublicApi": bool(PUBLIC_API_ADD.search(diff)),
        "claimsDocsOnly": bool(DOCS_ONLY.search(body)),
        "hasUncoveredModule": bool(src - tests),
        "hollowTest": bool(tests) and not any(a in line for line in test_added_lines for a in ASSERTION),
        "srcModules": sorted(src),
        "testModules": sorted(tests),
    }


def to_facts(props: dict, case_id: str) -> list[dict]:
    """Only boolean properties become facts; the module lists are provenance."""
    out = []
    for i, (k, v) in enumerate((k, v) for k, v in props.items() if isinstance(v, bool)):
        out.append(
            {
                "@type": "Fact",
                "id": f"f{i:02d}",
                "type": "case",
                "subject": SUBJECT,
                "predicate": k,
                "valueBool": v,
                "confidence": 1.0,
                "source": f"{case_id}:diff",
                "observedAt": "frozen",
            }
        )
    return out


def facts_for(case_dir: Path) -> list[dict]:
    return to_facts(extract(case_dir), case_dir.name)
