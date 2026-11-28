"""Schema construction: the LLM proposes what to measure, the engine judges.

This is the half of Facty that a one-shot prompt cannot do. The claim vocabulary
is *built*, not assumed: propose predicates, define each as a yes/no question
answerable from the diff, sense the dev split, look at what got misjudged, and
revise. The vocabulary and the rules are frozen only when the loop stops.

A pack is data:
    {"vocabulary": [{"name", "question"}], "rules": [{"id","when","blocks","why"}],
     "revision": n}
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "sense-vocab"

SYSTEM = "You design measurement instruments. You answer with JSON only."

PROPOSE = """You are constructing the *measurement schema* for judging pull requests to jquery/jquery.

The project's rules:
- New tests must show the fix or feature works.
- All but trivial changes should start with an issue.
- New public APIs are rare and need agreement before the PR.
- The description must match what the diff actually does.
- Build, release and docs chores need no tests.

A schema is a list of boolean claims, each answerable by reading the diff and
body alone. Downstream rules fire on those claims. A claim is only useful if it
can be false when the PR is genuinely bad AND true when the PR is genuinely fine.

TASK: {task}

{material}

Answer with exactly this JSON:
{{
 "vocabulary": [{{"name": "camelCaseName", "question": "yes/no question answerable from the diff"}}],
 "rules": [{{"id": "R1", "when": {{"claimName": true}}, "blocks": "R1", "why": "short justification"}}]
}}

Constraints:
- 5 to 12 claims. Precise beats plentiful.
- Rule codes may only be R1, R3, R4 or R5.
- Every rule must be satisfiable from the claims you define.
"""

REFINE = """You are revising a measurement schema for judging jquery/jquery pull requests.

The project's rules:
- New tests must show the fix or feature works.
- All but trivial changes should start with an issue.
- New public APIs are rare and need agreement before the PR.
- The description must match what the diff actually does.
- Build, release and docs chores need no tests.

CURRENT SCHEMA:
{current}

It scores {acc} on the development set. These cases were misjudged:

{errors}

TASK: revise the schema. Two moves are available and both cost the same:
 (a) the claims are too coarse -- replace a claim with two sharper ones;
 (b) the rules are wrong -- change the thresholds or the combinations.
Do not add claims you cannot phrase as a yes/no question about the diff.

Answer with exactly this JSON, including the full revised vocabulary and rules:
{{"vocabulary": [{{"name": "...", "question": "..."}}],
  "rules": [{{"id": "R1", "when": {{"claim": true}}, "blocks": "R1", "why": "..."}}],
  "revision_note": "what you changed and why"}}
"""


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
    raise ValueError("no JSON object")


def _clean(pack: dict) -> dict:
    """Keep only well-formed claims and rules. A broken rule is dropped, not fixed."""
    vocab = []
    for item in pack.get("vocabulary", []):
        name = re.sub(r"[^A-Za-z0-9_]", "", str(item.get("name", "")))
        q = str(item.get("question", "")).strip()
        if name and q and name[0].islower():
            vocab.append({"name": name, "question": q})
    names = {v["name"] for v in vocab}
    rules = []
    for r in pack.get("rules", []):
        when = {k: v for k, v in (r.get("when") or {}).items() if k in names and isinstance(v, bool)}
        code = str(r.get("blocks", "")).upper()
        if when and code in {"R1", "R3", "R4", "R5"}:
            rules.append({"id": str(r.get("id", code)), "when": when, "blocks": code,
                          "why": str(r.get("why", ""))[:200]})
    return {"vocabulary": vocab, "rules": rules, "revision": int(pack.get("revision", 0)),
            "note": str(pack.get("revision_note", ""))[:400]}


def propose(task: str, material: str) -> dict:
    text, _ = llm.chat(PROPOSE.format(task=task, material=material), system=SYSTEM)
    return _clean(_json_of(text))


def refine(pack: dict, acc: float, errors: str) -> dict:
    text, _ = llm.chat(
        REFINE.format(current=json.dumps({k: pack[k] for k in ("vocabulary", "rules")}, indent=1),
                      acc=f"{acc:.2f}", errors=errors),
        system=SYSTEM,
    )
    out = _clean(_json_of(text))
    out["revision"] = pack.get("revision", 0) + 1
    return out


def _cache_key(case_id: str, vocab: list[dict], diff: str = "") -> Path:
    # The diff text is part of the key: a case whose evidence changes is
    # re-sensed, never served a stale cached claim (regenerated mutants
    # invalidated the old keyless-by-content cache silently).
    h = hashlib.sha256((json.dumps([v["name"] for v in vocab], sort_keys=True)
                       + "|" + hashlib.sha256(diff.encode()).hexdigest()).encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    return CACHE / f"{case_id}.{h}.json"


SENSE = """Answer these questions about the pull request below. Answer only from the evidence.

## This repository's structure and conventions (measured, not assumed)
{ontology}

{questions}

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON: {{{answer_shape}}}
Each value must be true or false. No other keys.
"""


def sense_case(case_dir: Path, vocab: list[dict], force: bool = False,
               onto=None) -> dict:
    ev = case_dir / "evidence"
    key = _cache_key(case_dir.name + f"|{llm.SENSING_MODEL}" + ("|onto-struct" if onto else ""),
                     vocab, (ev / "diff.patch").read_text())
    if key.exists() and not force:
        return json.loads(key.read_text())
    questions = "\n".join(f'- "{v["name"]}": {v["question"]}' for v in vocab)
    shape = ", ".join(f'"{v["name"]}": true|false' for v in vocab)
    text, tokens = llm.chat(
        SENSE.format(
            ontology=_ontology_context(onto) if onto else "",
            questions=questions,
            title=(ev / "title.txt").read_text().strip(),
            body=(ev / "body.md").read_text()[:6000] or "(empty)",
            diff=(ev / "diff.patch").read_text()[:6000],
            answer_shape=shape,
        ),
        system="You answer only with JSON.", max_tokens=6000,
    )
    claims = {}
    for v in vocab:
        m = re.search(rf'"{v["name"]}"\s*:\s*(true|false)', text, re.I)
        claims[v["name"]] = bool(m and m.group(1).lower() == "true")
    claims["_tokens"] = tokens
    key.write_text(json.dumps(claims, indent=1))
    return claims


QUOTED = """Answer these questions about the pull request below.

{questions}

For each, give a value and a VERBATIM quote (max 120 chars) from the diff or body
that justifies the value. If nothing in the evidence supports the value, use an
empty quote -- do not invent one.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
{{{shape}}}
"""


def sense_quoted(case_dir: Path, vocab: list[dict], force: bool = False) -> dict:
    """Like sense_case, but every claim carries the evidence for it.

    A claim with no quote is not a fact -- it is a guess, and the engine is told
    to treat it as such.
    """
    ev = case_dir / "evidence"
    key = _cache_key(case_dir.name + "|quoted", vocab, (ev / "diff.patch").read_text())
    if key.exists() and not force:
        return json.loads(key.read_text())
    questions = "\n".join(f'- "{v["name"]}": {v["question"]}' for v in vocab)
    shape = ", ".join(f'"{v["name"]}": {{"value": true|false, "quote": "..."}}' for v in vocab)
    text, tokens = llm.chat(
        QUOTED.format(questions=questions, title=(ev / "title.txt").read_text().strip(),
                      body=(ev / "body.md").read_text()[:6000] or "(empty)",
                      diff=(ev / "diff.patch").read_text()[:6000], shape=shape),
        system="You answer only with JSON.", max_tokens=6000,
    )
    out: dict = {}
    for v in vocab:
        name = v["name"]
        vm = re.search(rf'"{name}"\s*:\s*\{{[^}}]*?"value"\s*:\s*(true|false)', text, re.S | re.I)
        qm = re.search(rf'"{name}"\s*:\s*\{{.*?"quote"\s*:\s*"([^"]*)"', text, re.S | re.I)
        if not vm:
            vm = re.search(rf'"{name}"\s*:\s*(true|false)', text, re.I)
        out[name] = {
            "value": bool(vm and vm.group(1).lower() == "true"),
            "quote": (qm.group(1).strip()[:160] if qm else ""),
        }
    out["_tokens"] = tokens
    key.write_text(json.dumps(out, indent=1))
    return out


CONTRACT_QUOTED = """Answer these questions about the pull request below.

{questions}

For each, give a value. For a TRUE value, give a VERBATIM quote (max 120 chars)
from the diff or body that supports it. For a FALSE value, give the FAILED
SEARCH that proves the absence: the locator searched, the pattern used, and
"no matches". Do not invent either.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
{{{shape}}}
"""

CONTRACT_ABSENCE = """Answer these questions about the pull request below.

{questions}

For each, give a value. For a TRUE value, quote the verbatim evidence. For a
FALSE value, do NOT quote -- instead record the failed search: a locator (file
or section), the pattern you searched for, and the observed match count.
Absence proven by search is evidence; absence asserted is not.

PR title: {title}

PR body:
{body}

Diff:
{diff}

Answer with exactly this JSON:
{{{shape}}}
"""


def sense_quoted_contract(case_dir: Path, vocab: list[dict], contract: str,
                          tag: str = "v0", force: bool = False) -> dict:
    """Sensing under an evidence contract. Contracts are typed, never freehand."""
    template = CONTRACT_ABSENCE if contract == "quote-or-absence" else CONTRACT_QUOTED
    ev = case_dir / "evidence"
    key_path = _cache_key(case_dir.name + f"|contract-{contract}-{tag}",
                          vocab, (ev / "diff.patch").read_text())
    if key_path.exists() and not force:
        return json.loads(key_path.read_text())
    questions = "\n".join(f'- "{v["name"]}": {v["question"]}' for v in vocab)
    shape = ", ".join(
        f'"{v["name"]}": {{"value": true|false, "quote": "...", '
        f'"absence": {{"locator": "...", "pattern": "...", "matches": 0}}}}'
        for v in vocab)
    text, tokens = llm.chat(
        template.format(questions=questions, title=(ev / "title.txt").read_text().strip(),
                        body=(ev / "body.md").read_text()[:6000] or "(empty)",
                        diff=(ev / "diff.patch").read_text()[:6000], shape=shape),
        system="You answer only with JSON.", max_tokens=6000,
    )
    out: dict = {}
    for v in vocab:
        name = v["name"]
        vm = re.search(rf'"{name}"\s*:\s*\{{[^}}]*?"value"\s*:\s*(true|false)', text, re.S | re.I)
        qm = re.search(rf'"{name}"\s*:\s*\{{.*?"quote"\s*:\s*"([^"]*)"', text, re.S | re.I)
        am = re.search(rf'"{name}"\s*:\s*\{{.*?"absence"\s*:\s*\{{[^}}]*?"matches"\s*:\s*(\d+)', text, re.S | re.I)
        out[name] = {
            "value": bool(vm and vm.group(1).lower() == "true"),
            "quote": (qm.group(1).strip()[:160] if qm else ""),
            "absence_search": bool(am and am.group(1) == "0"),
        }
    out["_tokens"] = tokens
    key_path.write_text(json.dumps(out, indent=1))
    return out


def _ontology_context(onto) -> str:
    """The ontology's facts, rendered as sensing-prompt context.

    Deliberately terse: structural facts and measured priors, not the full
    ontology JSON. The model needs to know what THIS repo enforces, not every
    convention ever extracted. The final judgement stays with the rules.
    """
    if onto is None:
        return ""
    lines = []
    # STRUCTURE seeds the prompt: tells the model where to look, what it's
    # reading. No downside measured.
    lines.append(f"Source code lives in: {onto.source.path_pattern}")
    lines.append(f"Tests live in: {onto.tests.path_pattern} (framework: {onto.tests.framework})")
    # CONVENTIONS/EXEMPTIONS/PRIORS do NOT seed the prompt — the model reads
    # them as permission to relax (v13 measured this: 4 lost catches from
    # "this repo exempts X" and "40% of merged PRs include test changes" in
    # the sensing context). The RULES read the full ontology, deterministically.
    return "\n".join(lines)
