"""The vertical slice: one case, end to end, through the real substrate.

Every measured number in this bench so far came from a Python side-channel:
abduct.py holds its own rival list, its own decide(), and never touches the
TerminusDB ontology or the tool surface. The ontology and the tools were built
and tested *beside* the decision path, never *under* it. That is the gap this
module closes.

What must be true when this is done: the stances the LLM senses are COMMITTED
as Hypothesis docs; the rival set is a real link set; eliminations are real
Constraint docs; the decision READS COMMITTED STATE rather than a local dict;
and injecting the RivalSet/Test docs via the ops-layer tool names works too.

Comparing against abduct.decide(stances) is the falsifier: if deciding from the
committed database ever disagrees with the side-channel, the substrate is
broken, not the numbers.

Run: uv run --no-project python -m bench.vertical <case-name> [...]
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/Users/chart/code/facty/src")  # the engine under test

from facty.client import Client as FactyClient  # noqa: E402
from facty.schema import SCHEMA  # noqa: E402

from . import abduct  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def _decide_from_state(docs: list[dict], source: str) -> abduct.Abduction:
    """SUFFICIENCY, decided from committed state -- not from an in-memory dict."""
    hyps = {d["id"]: d for d in docs if d.get("@type") == "Hypothesis"}
    eliminated = {d["hypothesis"] for d in docs if d.get("@type") == "Constraint"
                  and d.get("type") == "eliminate"}
    supported = {hid for hid, d in hyps.items() if d.get("evidenceFor")}
    alive_supported = [c for c in supported if c not in eliminated]
    trace = [f"{source}: {len(hyps)} committed, {len(eliminated)} eliminated, "
             f"{len(alive_supported)} supported-and-alive"]

    if not alive_supported:
        silent = [c for c in hyps if c not in supported and c not in eliminated]
        pick = silent[0] if silent else "OK"
        kind, what, cost = abduct.NEXT.get(pick, ("check", "inspect by hand", "medium"))
        return abduct.Abduction("unproven", [], [], trace,
                                {"kind": kind, "target": pick, "description": what, "cost": cost})

    if len(alive_supported) == 1:
        code = alive_supported[0]
        if code == "OK":
            return abduct.Abduction("ready", [], alive_supported, trace)
        return abdict_blocked(alive_supported, trace)

    defects = [c for c in alive_supported if c != "OK"]
    return abduct.Abduction("blocked", defects or alive_supported, alive_supported,
                            trace + ["multiple survivors: prefer defect reading"])


def abdict_blocked(supported: list, trace: list) -> abduct.Abduction:
    """A single supported defect: same next-action contract as the side-channel."""
    code = supported[0]
    kind, what, cost = abduct.NEXT.get(code, ("check", "inspect the diff by hand", "medium"))
    return abduct.Abduction("blocked", [code], supported, trace,
                            {"kind": kind, "target": code, "description": what, "cost": cost})


def run(case_dir: Path, keep_db: bool = False) -> dict:
    t0 = time.time()
    stances, tokens = abduct.sense_stances(case_dir)
    t_sense = time.time() - t0

    t1 = time.time()
    db = f"facty-vertical-{case_dir.name}"
    c = FactyClient(db=db)
    try:
        c.delete_db()
    except Exception:
        pass
    c.create_db()
    c.install_schema(SCHEMA)

    # induction committed: each stance becomes a Hypothesis doc
    hyps = []
    for code, statement in abduct.RIVALS:
        stance = stances.get(code, "silent")
        hyps.append({
            "@type": "Hypothesis", "id": code, "status": "open", "prior": 0.2,
            "statement": f"[{stance}] {statement}",
            "claims": [], "evidenceFor": [stance] if stance == "supports" else [],
            "evidenceAgainst": [stance] if stance == "contradicts" else [],
            "discriminatingTests": [],
        })
    c.insert_docs(hyps, message="rivals sensed (induction)")
    ids = {d["id"]: d["@id"] for d in c.get_all_docs() if d.get("@type") == "Hypothesis"}

    # deduction committed: eliminations are Constraint docs; the pair set is a real link doc
    c.insert_docs([{
        "@type": "RivalSet", "id": "RS1", "question": "what does this PR actually do?",
        "exhaustive": "declared", "members": [ids[code] for code, _ in abduct.RIVALS],
    }], message="rival set")
    # the discriminating test: real links to two rivals, real tool name from the ops layer
    from . import mcp_surface  # tool names only -- execution is not ontology (ADR-0014)

    tool_names = mcp_surface.names()
    kind, what, cost = abduct.NEXT.get("R1", ("check", "", "low"))
    c.insert_docs([{
        "@type": "Test", "id": "T1",
        "description": what, "kind": "check", "cost": cost,
        "executedBy": "tdb_doc" if "tdb_doc" in tool_names else "manual",
        "separates": [ids["OK"], ids["R1"]],
    }], message="discriminating test")
    c.insert_docs([{
        "@type": "Constraint", "id": f"C-{code}", "type": "eliminate",
        "hypothesis": code, "when": [{"subject": "pr", "predicate": "stance", "valueBool": True}],
        "reason": f"evidence contradicts {code}",
    } for code, st in stances.items() if st == "contradicts"], message="eliminations (deduction)")
    t_commit = time.time() - t1

    t2 = time.time()
    committed = c.get_all_docs()
    from_db = _decide_from_state(committed, "committed-state")
    t_deduce = time.time() - t2

    # falsifier: the side-channel and the substrate must agree
    side_channel = abduct.decide(stances)
    assert from_db.verdict == side_channel.verdict, (
        f"substrate disagrees with side-channel: {from_db.verdict} vs {side_channel.verdict}")
    assert from_db.reasons == side_channel.reasons, "reason drift between substrate and side-channel"

    out = {
        "case": case_dir.name,
        "verdict": from_db.verdict,
        "reasons": from_db.reasons,
        "survivors": from_db.survivors,
        "next_action": from_db.next_action.get("description"),
        "committed_docs": len(committed),
        "tokens": tokens,
        "seconds": {"sense": round(t_sense, 2), "commit": round(t_commit, 2),
                    "deduce_from_state": round(t_deduce, 3)},
        "substrate": "agrees with side-channel",
    }
    if not keep_db:
        c.delete_db()
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or ["jq-5165-orig"]
    for name in names:
        result = run(ROOT / "corpus" / "jquery-jquery" / "cases" / name)
        print(json.dumps(result, indent=1))
