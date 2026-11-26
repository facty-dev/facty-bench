"""The ontology revision loop: the LLM proposes, measurement decides.

The measured problem (see the sensing-token analysis): the model can always
evidence what is PRESENT (100% quote rate on true claims) and almost never what
is ABSENT (0-30% on false). Since verdicts ride on the false side, the sensing
layer is asserting its most important facts.

The loop the user describes is the fix: let the LLM look at its own measured
behaviour and propose typed revisions to the evidence contract, gated by a
validator, then RE-MEASURE. Not unlike the pack factory, but one level up --
this ratchet revises the instrument, not the rules.

The stop rule matches the adversary's budget: three turns. Same allowance on
both sides, no more for us.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import llm, schema

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "packs" / "ontology-state.json"

# the typed action space. A proposal outside it is invalid; the ontology is
# never edited freehand.
CONTRACTS = {"quote", "quote-or-absence"}


def current() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"version": 0, "evidence_contract": "quote", "revisions": []}


def measure(cases: list[Path], vocab: list[dict], contract: str, tag: str) -> tuple[dict, list[dict]]:
    """Sensing under the given contract; returns false-with-evidence rates per claim."""
    out: list[dict] = []
    for c in cases:
        out.append(schema.sense_quoted_contract(c, vocab, contract, tag))
    per: dict[str, dict] = {}
    claims = [v for d in out for v in d.items() if not v[0].startswith("_")]
    for name, val in claims:
        s = per.setdefault(name, {"n": 0, "qed_false": 0})
        s["n"] += 1
        if not val.get("value") and (val.get("quote") or val.get("absence") or val.get("absence_search")):
            s["qed_false"] += 1
    rates = {k: round(v["qed_false"] / max(1, v["n"]), 3) for k, v in per.items()}
    return rates, out


PROPOSE = """You maintain the evidence contract for a sensing layer.

Measured behaviour under the current contract ({contract}):
{measured}

The instruction says: for each claim give a value and a VERBATIM quote
justifying it. The measurement shows the model always quotes when the value is
true, and almost never when it is false -- you cannot paste a span of text that
is not there. Yet false values decide most verdicts.

The contract may be one of:
  quote            a verbatim span is required either way
  quote-or-absence for a false value, the requirement is the FAILED SEARCH that
                   proves absence: a locator, the pattern searched, and the
                   result "no matches"

Propose ONE revision, chosen from those two, as JSON:
{{"evidence_contract": "quote" | "quote-or-absence",
  "reason": "one sentence, grounded in the measured numbers"}}

If the current contract is already right, say so with evidence_contract set to
the current one and the reason why.
"""

SYSTEM = "You maintain sensing contracts. You answer with JSON only."


def propose(measured: dict, contract: str) -> dict:
    prompt = PROPOSE.format(
        contract=contract,
        measured=json.dumps(measured, indent=1)[:1500],
    )
    text, tokens = llm.chat(prompt, system=SYSTEM, max_tokens=400)
    m = re.search(r'"evidence_contract"\s*:\s*"(quote(?:-or-absence)?)"', text)
    reason = re.search(r'"reason"\s*:\s*"([^"]*)"', text)
    if not m:
        raise ValueError(f"unparsable proposal: {text[:200]}")
    return {"evidence_contract": m.group(1), "reason": (reason.group(1) if reason else ""),
            "_tokens": tokens}


def revise(cases: list[Path], vocab: list[dict], iterations: int = 3, verbose: bool = True) -> dict:
    """Turns 1..3, mirroring the adversary's allowance exactly."""
    state = current()
    contract = state["evidence_contract"]
    measured, _ = measure(cases, vocab, contract, tag=f"v{state['version']}")
    if verbose:
        print(json.dumps({"iter": 0, "contract": contract, "measured": measured}, indent=1))

    for turn in range(1, iterations + 1):
        worst = min(measured.values()) if measured else 0.0
        if worst >= 0.8:
            if verbose:
                print(f"stop: every claim's false side is >= 80% evidenced")
            break
        proposal = propose(measured, contract)
        if proposal["evidence_contract"] == contract:
            if verbose:
                print(f"stop at turn {turn}: the loop found no better contract ({proposal['reason'][:80]})")
            break
        contract = proposal["evidence_contract"]
        measured, _ = measure(cases, vocab, contract, tag=f"t{turn}")
        state["version"] += 1
        state["evidence_contract"] = contract
        state["revisions"].append({"turn": turn, **proposal, "false_evidence_rate": worst})
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1))
        if verbose:
            print(json.dumps({"iter": turn, "contract": contract,
                              "reason": proposal["reason"][:120], "measured": measured}, indent=1))
    return state


if __name__ == "__main__":
    split = json.loads((ROOT / "corpus" / "jquery-jquery" / "split.json").read_text())
    root = ROOT / "corpus" / "jquery-jquery" / "cases"
    cases = [root / c for c in split["dev"][:12]]
    pack = json.loads((ROOT / "packs" / "jquery-pr-v2.json").read_text())
    revise(cases, pack["vocabulary"])
