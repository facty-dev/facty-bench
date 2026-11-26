"""The MCP tool surface, as data.

Two servers, one menu. `terminusdb` owns the raw graph; `facty` owns validated
operations. The split is not cosmetic -- it encodes the LLM-Modulo rule: the
agent may *add* beliefs, never remove them, and never write the store directly.

Kept short on purpose. A large tool menu degrades selection accuracy, and every
extra tool is another way for the model to pick the wrong verb.
"""

from __future__ import annotations

from . import base

# phase / cost / produces -- the fields the base layer reasons over when it
# routes a test to a tool. Kept beside each tool so drift is visible.
CAPABILITY = {
    "tdb_query":     {"phase": "discriminate", "cost": "low",    "produces": "observation"},
    "tdb_doc":       {"phase": "discriminate", "cost": "low",    "produces": "document"},
    "tdb_history":   {"phase": "discriminate", "cost": "low",    "produces": "document"},
    "profile_draft": {"phase": "bootstrap",    "cost": "high",   "produces": "artifact"},
    "profile_validate": {"phase": "bootstrap", "cost": "low",    "produces": "artifact"},
    "claim_propose": {"phase": "sense",        "cost": "medium", "produces": "artifact"},
    "evidence_attach": {"phase": "sense",      "cost": "low",    "produces": "document"},
    "check_record":  {"phase": "sense",        "cost": "low",    "produces": "test-result"},
    "question_open": {"phase": "sense",        "cost": "low",    "produces": "artifact"},
    "run_verdict":   {"phase": "judge",        "cost": "low",    "produces": "artifact"},
    "prove":         {"phase": "explain",      "cost": "low",    "produces": "artifact"},
    "answer":        {"phase": "sense",        "cost": "low",    "produces": "artifact"},
    "state":         {"phase": "explain",      "cost": "low",    "produces": "artifact"},
}

TOOLS: list[dict] = [
    # ── terminusdb: generic graph, read-mostly ──────────────────────────────
    {
        "name": "tdb_query",
        "owner": "terminusdb",
        "mutates": False,
        "description": "Read-only WOQL against a case branch. Last resort: prefer the base-layer tools.",
        "input": {"woql": "object", "case": "string"},
        "returns": "rows",
    },
    {
        "name": "tdb_doc",
        "owner": "terminusdb",
        "mutates": False,
        "description": "Fetch one document (Claim, Evidence, Case, Turn, Verdict) by id.",
        "input": {"id": "string", "case": "string"},
        "returns": "document",
    },
    {
        "name": "tdb_history",
        "owner": "terminusdb",
        "mutates": False,
        "description": "Commit log or diff for a branch — the audit trail of what changed and when.",
        "input": {"case": "string", "since": "string?"},
        "returns": "commits",
    },
    # ── facty: validated, committed, trace-returning ────────────────────────
    {
        "name": "profile_draft",
        "owner": "facty",
        "mutates": False,
        "description": "Propose a measurement profile (claims, checks, exceptions) for a domain, as instances of the base primitives. No verdict, no case.",
        "input": {"evidence_sample": "array", "base": "object"},
        "returns": "profile_draft",
    },
    {
        "name": "profile_validate",
        "owner": "facty",
        "mutates": False,
        "description": "Check a profile against the base layer: every claim instantiates a primitive, every rule is satisfiable.",
        "input": {"profile": "object"},
        "returns": "errors[]",
    },
    {
        "name": "claim_propose",
        "owner": "facty",
        "mutates": True,
        "description": "Add a Claim with its Evidence to a case. Proposals only — nothing here can eliminate a hypothesis.",
        "input": {"case": "string", "claim": "object"},
        "returns": "claim_id, trace",
    },
    {
        "name": "evidence_attach",
        "owner": "facty",
        "mutates": True,
        "description": "Attach Evidence to an existing Claim, with a locator and a verbatim quote. Evidence without a quote is rejected.",
        "input": {"case": "string", "claim_id": "string", "evidence": "object"},
        "returns": "evidence_id, trace",
    },
    {
        "name": "check_record",
        "owner": "facty",
        "mutates": True,
        "description": "Record the outcome of a mechanical check (pass/fail/unknown) against a claim.",
        "input": {"case": "string", "claim_id": "string", "outcome": "pass|fail|unknown"},
        "returns": "trace",
    },
    {
        "name": "question_open",
        "owner": "facty",
        "mutates": True,
        "description": "Open the question that would settle an unproven claim — including evidence that fit no claim.",
        "input": {"case": "string", "claim_id": "string?", "text": "string"},
        "returns": "question_id",
    },
    {
        "name": "run_verdict",
        "owner": "facty",
        "mutates": True,
        "description": "Run the frozen pack over committed state. Deterministic: no model in this call.",
        "input": {"case": "string", "profile": "string"},
        "returns": "verdict, reasons[], trace",
    },
    {
        "name": "prove",
        "owner": "facty",
        "mutates": False,
        "description": "Backward-chain a claim to the evidence beneath it, as a proof tree.",
        "input": {"case": "string", "subject": "string", "predicate": "string"},
        "returns": "proof_tree",
    },
    {
        "name": "answer",
        "owner": "facty",
        "mutates": True,
        "description": "Answer an open question. The pick is recorded in the Turn doc; ranked mode only.",
        "input": {"case": "string", "question_id": "string", "choice": "string"},
        "returns": "trace",
    },
    {
        "name": "state",
        "owner": "facty",
        "mutates": False,
        "description": "Current belief state: live claims, pruned hypotheses, open questions, last verdict.",
        "input": {"case": "string"},
        "returns": "state",
    },
]

# The rules the split enforces. Anything that violates these is a design bug.
INVARIANTS = [
    "no tool removes a belief: elimination happens only inside run_verdict",
    "no tool writes the store directly: every mutation goes through an op that commits a Turn",
    "no tool returns a verdict from a model: run_verdict is deterministic",
    "`unproven` is a normal return value, never an error",
    "every mutating tool returns its trace, so the next action is informed",
    "evidence without a quote is rejected",
]


def menu(owner: str | None = None) -> list[dict]:
    return [t for t in TOOLS if owner is None or t["owner"] == owner]


def summary() -> str:
    lines = []
    for owner in ("terminusdb", "facty"):
        group = menu(owner)
        mut = sum(1 for t in group if t["mutates"])
        lines.append(f"{owner}: {len(group)} tools ({mut} mutating)")
    return "\n".join(lines)


def names() -> set[str]:
    return {tool["name"] for tool in TOOLS}


def check_references(profile: dict) -> list[str]:
    """Every test's tool must exist. The ontology names tools; it does not model them."""
    errors = []
    for test in profile.get("tests", []):
        who = test.get("executed_by", "manual")
        if who != "manual" and who not in names():
            errors.append(f"test {test.get('description')!r} names unknown tool {who!r}")
    return errors


def capabilities() -> list[dict]:
    """The tool menu expressed as base-layer `Tool` nodes.

    One source for both consumers: the MCP server registers these, and the
    engine reads them to turn "two rivals survive" into a concrete next call.
    """
    out = []
    for tool in TOOLS:
        cap = CAPABILITY.get(tool["name"])
        if cap is None:
            raise ValueError(f"tool {tool['name']!r} has no capability declared")
        out.append({
            "primitive": "Tool",
            "name": tool["name"],
            "owner": tool["owner"],
            "mutates": tool["mutates"],
            **cap,
            "invariants": [k for k in ("mutates",) if tool.get(k)],
        })
    return out


def coverage() -> list[str]:
    """Problems that mean the schema and the server disagree."""
    errors: list[str] = []
    names = {t["name"] for t in TOOLS}
    caps = {c["name"] for c in capabilities()}
    for n in sorted(names - caps):
        errors.append(f"tool {n!r} has no capability")
    for n in sorted(caps - names):
        errors.append(f"capability {n!r} names no tool")
    for c in capabilities():
        if c["produces"] not in base.PRIMITIVES["Tool"]["fields"]["produces"]:
            errors.append(f"tool {c['name']!r} produces unknown evidence kind {c['produces']!r}")
    return errors
