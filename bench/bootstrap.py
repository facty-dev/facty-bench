"""Bootstrap: draft a profile from a sample of evidence.

This is the exploring half of the ratchet. It runs before any case is judged,
sees only a sample, and returns *what should be measured* -- never a verdict.
That separation is what keeps the factory from overfitting to whichever cases it
happened to look at: the profile is built once, then frozen, then run.

The base layer goes in as a typed constraint plus a ten-line gloss. The gloss
orients; the schema constrains. Either alone is weaker.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import base, llm, profile

SYSTEM = "You design measurement instruments. You answer with JSON only."

PROMPT = """You are designing the measurement profile for a class of decisions.

The base layer is fixed. Every claim you propose must instantiate one of these:

{gloss}

Existing profile (may be empty):
{existing}

A sample of the evidence you will have to judge:
{sample}

Propose a profile. Two parts, and the first is the one that matters:

1. A hypothesis space: the rival explanations of what could be going on, of
   which exactly one can hold. For each rival, the signature it predicts --
   what you would see if it were true and what you would NOT see.
2. Tests that separate them: for each pair of similar rivals, the cheapest
   observation that tells them apart. Note what it costs.

Also list the claims worth measuring for the checklist part, but a profile with
no rival set is a checklist and will degenerate into a single rule that rarely
fires. Do not do that.

A rival is only useful if its signature is falsifiable from the evidence you
will actually have. Do not propose rivals whose signatures need data you cannot
see.

Answer with exactly this JSON:
{{
 "id": "short-slug",
 "rival_sets": [{{"question": "which explanation holds?",
                 "exhaustive": "declared|unknown",
                 "hypotheses": [{{"statement": "...", "signature": "what this predicts"}}]}}],
 "tests": [{{"description": "cheapest observation that separates X and Y",
            "cost": "low|medium|high", "separates": ["statement X", "statement Y"]}}],
 "claims": [{{"name": "camelCase", "question": "yes/no question answerable from the evidence",
             "primitive": "Claim", "kind": "measure|run|read|compare"}}],
 "rules": [{{"id": "R1", "when": {{"claimName": true}}, "blocks": "R1",
            "why": "why this rule earns its place"}}],
 "exceptions": [{{"claim": "claimName", "condition": "when this does not apply",
                 "source": "where the exception comes from"}}]
}}

Rule codes are limited to R1, R3, R4, R5. If something in the evidence fits no
claim you can phrase, say so in an "unclassified" array of strings -- do not
invent a claim just to cover it.
"""


def _json_of(text: str) -> dict:
    depth, start = 0, -1
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    return json.loads(text[start : i + 1])
                except json.JSONDecodeError:
                    start = -1
    raise ValueError("no JSON object in bootstrap output")


def sample_of(cases: list[Path], limit: int = 6, chars: int = 700) -> str:
    out = []
    for c in cases[:limit]:
        ev = c / "evidence"
        if not ev.exists():
            continue
        title = (ev / "title.txt").read_text().strip()
        body = (ev / "body.md").read_text().strip().replace("\n", " ")[:chars // 2]
        paths = json.loads((ev / "paths.json").read_text()) if (ev / "paths.json").exists() else []
        out.append(f"* {title}\n  files: {', '.join(paths[:6])}\n  body: {body}")
    return "\n".join(out)


def draft(cases: list[Path], existing: dict | None = None, write: bool = True) -> dict:
    prompt = PROMPT.format(
        gloss=base.gloss(),
        existing=json.dumps(existing or {}, indent=1)[:1500],
        sample=sample_of(cases),
    )
    text, tokens = llm.chat(prompt, system=SYSTEM, max_tokens=2600)
    raw = _json_of(text)
    raw.setdefault("claims", [])
    raw.setdefault("rival_sets", [])
    raw.setdefault("tests", [])
    raw.setdefault("rules", [])
    raw.setdefault("exceptions", [])
    raw["_tokens"] = tokens
    errors = profile.validate(raw)
    raw["_errors"] = errors
    if write:
        out = Path(__file__).resolve().parent.parent / "packs" / "bootstrap-draft.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(raw, indent=1))
    return raw


if __name__ == "__main__":
    import sys

    root = Path(__file__).resolve().parent.parent / "corpus" / "jquery-jquery" / "cases"
    split = json.loads((root.parent / "split.json").read_text())
    cases = [root / c for c in split["dev"][:6]]
    draft = draft(cases)
    print(json.dumps({k: draft[k] for k in ("id", "claims", "rules", "exceptions", "_errors")}, indent=1)[:2000])
