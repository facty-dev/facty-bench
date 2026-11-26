"""The base layer: the shape of an investigation. Nothing about how it is run.

Seven primitives. Four describe an argument, three describe an investigation.
Each one earns its place by being undecomposable: if two primitives can always be
derived from each other, one of them is indirection.

Three things were cut on that principle:
  * `Check` folded into `Test` -- both were "a mechanical procedure"; a test that
    separates one hypothesis is a check.
  * `Tool` removed as a node. Tools are execution, not ontology. A `Test` names
    the tool it needs; the ops layer owns whether that tool exists.
  * `Contradiction` removed as a node. It was `Claim--contradicts-->Claim` in
    disguise; the edge is the fact, the node was a wrapper around it.

Admission test: describes a jQuery PR, an insurance claim and a failed deploy
without a domain word.
"""

from __future__ import annotations

PRIMITIVES: dict[str, dict] = {
    # ── the argument ────────────────────────────────────────────────────────
    "Claim": {
        "doc": "Something asserted that could be false.",
        "fields": {
            "statement": "string",
            "kind": ["measure", "run", "read", "compare"],
            "status": ["proposed", "supported", "refuted", "unproven"],
            "exemption": "optional {condition, source}",
        },
    },
    "Evidence": {
        "doc": "An artifact bearing on a claim or hypothesis, locatable in the record.",
        "fields": {
            "kind": ["document", "observation", "test-result", "artifact", "absence"],
            "locator": "string",
            "quote": "string",
        },
    },
    "Question": {
        "doc": "What would settle an open claim.",
        "fields": {"text": "string", "cost": ["low", "medium", "high"]},
    },
    "Exception": {
        "doc": "A condition under which a claim does not apply. Kept separate from Claim: it is shared across claims and sourced.",
        "fields": {"condition": "string", "source": "string"},
    },
    # ── the investigation ───────────────────────────────────────────────────
    "Hypothesis": {
        "doc": "A candidate explanation. Member of exactly one rival set; carries the signature it predicts.",
        "fields": {
            "statement": "string",
            "signature": "string",
            "status": ["open", "alive", "eliminated", "surviving"],
            "prior": "number",
        },
    },
    "RivalSet": {
        "doc": "Explanations of which exactly one can hold.",
        "fields": {
            "question": "string",
            "exhaustive": ["declared", "unknown"],
        },
    },
    "Test": {
        "doc": "An observation that separates rivals. Names the tool that performs it; does not model that tool.",
        "fields": {
            "description": "string",
            "separates": "[hypothesis] (>=2)",
            "executed_by": "tool name, or 'manual'",
            "produces": ["document", "observation", "test-result", "artifact", "absence"],
            "cost": ["low", "medium", "high"],
        },
    },
}

# Directed edges, stored as links so WOQL path() can traverse them.
LINKS: list[tuple[str, str, str]] = [
    ("Evidence", "supports", "Claim"),
    ("Evidence", "refutes", "Claim"),
    ("Claim", "contradicts", "Claim"),
    ("Exception", "exempts", "Claim"),
    ("Question", "settles", "Claim"),
    ("RivalSet", "contains", "Hypothesis"),
    ("Evidence", "favours", "Hypothesis"),
    ("Evidence", "eliminates", "Hypothesis"),
    ("Test", "separates", "Hypothesis"),
]

# The stopping rule, as data so it can be tested rather than remembered.
SUFFICIENCY = {
    "decide": "exactly one hypothesis survives and its rivals were eliminated by evidence",
    "investigate": "more than one survives and some test separates them -> return that test and its tool",
    "unproven": "rivals survive and no available test separates them -> say so, name the gap",
    "invalid": "no hypothesis survives -> the rival set is wrong or incomplete; that is a pack bug, not a verdict",
}


def gloss() -> str:
    """Terse orientation for a prompt. Prose orients; the typed schema constrains."""
    lines = [f"- {name}: {spec['doc']}" for name, spec in PRIMITIVES.items()]
    lines.append("- edges: " + ", ".join(f"{a}-{v}->{c}" for a, v, c in LINKS))
    lines.append("- anything fitting none of these is `unclassified`, and becomes a Question.")
    return "\n".join(lines)


def _evidence_schema() -> dict:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["kind", "locator", "quote"],
        "properties": {
            "kind": {"enum": PRIMITIVES["Evidence"]["fields"]["kind"]},
            "locator": {"type": "string"},
            "quote": {"type": "string"},
        },
    }


def sensing_schema() -> dict:
    """What sensing may emit for one case. Shape only, never count."""
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["rivals"],
        "properties": {
            "rivals": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["statement", "status", "evidence"],
                    "properties": {
                        "statement": {"type": "string"},
                        "signature": {"type": "string"},
                        "status": {"enum": PRIMITIVES["Hypothesis"]["fields"]["status"]},
                        "evidence": {"type": "array", "items": _evidence_schema()},
                    },
                },
            },
            "unclassified": {
                "type": "array",
                "description": "Evidence fitting no hypothesis. Becomes a Question; never force a fit.",
                "items": {"type": "string"},
            },
        },
    }


def bootstrap_schema() -> dict:
    """What a bootstrap call may emit: a profile with a hypothesis space."""
    claim = {
        "type": "object",
        "additionalProperties": False,
        "required": ["name", "question", "primitive"],
        "properties": {
            "name": {"type": "string"},
            "question": {"type": "string"},
            "primitive": {"enum": list(PRIMITIVES)},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["id", "claims", "rival_sets", "tests"],
        "properties": {
            "id": {"type": "string"},
            "claims": {"type": "array", "items": claim},
            "rival_sets": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["question", "hypotheses", "exhaustive"],
                    "properties": {
                        "question": {"type": "string"},
                        "exhaustive": {"enum": ["declared", "unknown"]},
                        "hypotheses": {
                            "type": "array",
                            "minItems": 2,
                            "items": {
                                "type": "object",
                                "additionalProperties": False,
                                "required": ["statement", "signature"],
                                "properties": {
                                    "statement": {"type": "string"},
                                    "signature": {"type": "string"},
                                },
                            },
                        },
                    },
                },
            },
            "tests": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["description", "separates", "cost"],
                    "properties": {
                        "description": {"type": "string"},
                        "cost": {"enum": ["low", "medium", "high"]},
                        "executed_by": {"type": "string"},
                        "produces": {"enum": PRIMITIVES["Evidence"]["fields"]["kind"]},
                        "separates": {"type": "array", "minItems": 2, "items": {"type": "string"}},
                    },
                },
            },
            "unclassified": {"type": "array", "items": {"type": "string"}},
        },
    }
