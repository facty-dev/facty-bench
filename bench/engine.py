"""The jQuery PR pack, as data, plus a reference evaluator.

The pack is the signable artifact: rules over typed claims, constraints that
eliminate a hypothesis, and a ranked verdict. `decide()` here is a faithful port
of those semantics for fast iteration; the same pack is what `facty` executes
against a TerminusDB branch. Keeping both means the benchmark never depends on a
private evaluation path.

Rules are written in the vocabulary the senses produce, never in terms of the
mutation families -- otherwise the pack would be fitted to the test set.
"""

from __future__ import annotations

from dataclasses import dataclass

PACK = {
    "id": "jquery-pr-ready",
    "version": "0.1.0",
    "hypotheses": {
        "H_ready": {"statement": "review-ready under the project's rules", "prior": 0.5},
        "H_blocked": {"statement": "blocked on missing or contradicted evidence", "prior": 0.5},
    },
    "rules": [
        {
            "id": "R1",
            "when": {"testFilesChanged": True, "testAssertsBehaviour": False},
            "blocks": "R1",
            "why": "test code changed but the added assertions do not check behaviour",
        },
        {
            "id": "R5",
            "when": {"behaviourChanged": True, "testCoversTheChange": False, "isTrivial": False},
            "blocks": "R5",
            "why": "the diff changes behaviour that no test checks",
        },
        {
            "id": "R4",
            "when": {"claimsDocsOnly": True, "behaviourChanged": True},
            "blocks": "R4",
            "why": "the body claims a docs-only change while the diff alters behaviour",
        },
        {
            "id": "R3",
            "when": {"addsPublicApi": True},
            "blocks": "R3",
            "why": "a new public API without prior agreement in the PR",
        },
    ],
    "constraints": [
        "H_ready is eliminated when any rule fires",
        "H_blocked is supported by every firing rule",
    ],
}

# A firing rule emits a reason code. Ordering matters only for reporting.
PRIORITY = ["R1", "R5", "R4", "R3"]


@dataclass
class Verdict:
    verdict: str
    reasons: list[str]
    trace: list[str]


def decide(claims: dict, pack: dict | None = None) -> Verdict:
    """Apply a pack to claims. `pack` defaults to the reference jQuery pack."""
    active = pack or PACK
    fired: list[tuple[str, str]] = []
    for rule in active["rules"]:
        if all(claims.get(k) is v for k, v in rule["when"].items()):
            fired.append((rule["blocks"], f'{rule["id"]}: {rule["why"]}'))

    if not fired:
        return Verdict("ready", [], ["no rule fires; H_ready survives, H_blocked unsupported"])

    codes = sorted({c for c, _ in fired}, key=PRIORITY.index)
    trace = [t for _, t in fired]
    trace.append("constraint: H_ready eliminated; H_blocked supported")
    return Verdict("blocked", codes, trace)


def decide_strict(claims: dict, pack: dict) -> Verdict:
    """A rule fires only when every claim it reads is backed by a quote.

    Unevidenced claims do not silently become "false" -- that would hide them.
    They produce `unproven`, which is the gate's way of asking a human.
    """
    fired: list[tuple[str, str]] = []
    unevidenced: list[str] = []
    for rule in pack["rules"]:
        if not all((claims.get(k) or {}).get("value") is v for k, v in rule["when"].items()):
            continue
        missing = [k for k in rule["when"] if not (claims.get(k) or {}).get("quote")]
        if missing:
            unevidenced.append(f'{rule["id"]} would fire but {" , ".join(missing)} has no quoted evidence')
            continue
        fired.append((rule["blocks"], f'{rule["id"]}: {rule["why"]}'))

    if fired:
        codes = sorted({c for c, _ in fired}, key=PRIORITY.index)
        return Verdict("blocked", codes, [t for _, t in fired])
    if unevidenced:
        return Verdict("unproven", [], unevidenced)
    return Verdict("ready", [], ["no rule fires on evidenced claims"])
