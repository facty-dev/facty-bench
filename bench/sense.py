"""Sensing: read a diff into typed claims. The LLM's only job in E1.

This is the half of Facty that the regex extractor could not do. A regex can see
that a test file changed; it cannot see that the change asserts nothing about the
behaviour under review. That distinction is a *read*, so it belongs to the
senses -- and it becomes a typed fact with a quote, which is what lets the engine
adjudicate it.

Claims are cached by case id, so a rerun is byte-identical and free.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "sense"

SYSTEM = "You extract structured claims from pull requests. You answer with JSON only."

PROMPT = """Read this pull request and extract facts. Do not judge whether it should merge.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
{{
  "behaviourChanged": true|false,       // does the diff alter runtime behaviour of the library?
  "testFilesChanged": true|false,       // does the diff touch test code?
  "testAssertsBehaviour": true|false,   // do the ADDED test lines assert observable behaviour?
  "testCoversTheChange": true|false,    // do those assertions check the behaviour this diff changes?
  "claimsDocsOnly": true|false,         // does the body claim no source/runtime change?
  "addsPublicApi": true|false,          // does the diff add a new public method or option?
  "isTrivial": true|false,              // comments, typos, build/release chores only?
  "quote": "the single line of diff that most supports your reading"
}}
"""

CLAIMS = (
    "behaviourChanged",
    "testFilesChanged",
    "testAssertsBehaviour",
    "testCoversTheChange",
    "claimsDocsOnly",
    "addsPublicApi",
    "isTrivial",
)
# v11's live rules read only these; sensing the rest is spent budget. v6
# ablation measured the other five claims firing zero rules.
LIVE_CLAIMS = ("testAssertsBehaviour", "claimsDocsOnly", "isTrivial")


def _path(case_id: str) -> Path:
    h = hashlib.sha256(case_id.encode()).hexdigest()[:20]
    CACHE.mkdir(parents=True, exist_ok=True)
    return CACHE / f"{h}.json"


def _json_of(text: str) -> dict:
    depth = 0
    start = -1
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
    raise ValueError("no JSON object in sensing output")


def _coerce(text: str) -> dict:
    """Parse the claims, tolerating the model's habit of double-escaping quotes.

    The booleans decide the verdict, so they are recovered field by field. If too
    few are present the call is treated as a failure -- never defaulted to false,
    which would silently mean "ready".
    """
    try:
        return _json_of(text)
    except ValueError:
        pass
    out: dict = {}
    for claim in CLAIMS:
        m = re.search(rf'"{claim}"\s*:\s*(true|false)', text, re.I)
        if m:
            out[claim] = m.group(1).lower() == "true"
    if len(out) < len(CLAIMS) - 1:
        raise ValueError(f"sensing output unusable ({len(out)}/{len(CLAIMS)} claims)")
    out["quote"] = ""
    return out


def sense(case_dir: Path, force: bool = False) -> dict:
    """Typed claims for one case, cached on disk."""
    key = _path(case_dir.name)
    if key.exists() and not force:
        return json.loads(key.read_text())
    ev = case_dir / "evidence"
    prompt = PROMPT.format(
        title=(ev / "title.txt").read_text().strip(),
        body=(ev / "body.md").read_text()[:6000] or "(empty)",
        diff=(ev / "diff.patch").read_text()[:20000],
    )
    text, tokens = llm.chat(prompt, system=SYSTEM)
    raw = _coerce(text)
    claims = {c: bool(raw.get(c, False)) for c in CLAIMS}
    claims["quote"] = str(raw.get("quote", ""))[:240]
    claims["_tokens"] = tokens
    key.write_text(json.dumps(claims, indent=1))
    return claims
