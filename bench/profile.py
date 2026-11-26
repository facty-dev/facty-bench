"""Profiles: a pack expressed as instances of the base layer.

A profile is the middle rung between the fixed base schema and a domain pack.
It names the claims a domain needs, says which primitive each one instantiates,
and gives the rules in terms of those claims. Compiling a profile yields the
pack format the engine already consumes, so nothing downstream changes.

Keeping the profile separate buys three things the raw pack cannot:
  * validation against the base (every claim instantiates a primitive)
  * structural comparability between packs, which is what a transfer metric needs
  * a place to record exceptions, which the pack has no slot for
"""

from __future__ import annotations

import json
from pathlib import Path

from . import base

VALID_CODES = {"R1", "R3", "R4", "R5"}


def validate(profile: dict) -> list[str]:
    """Return the list of problems. Empty means the profile is usable."""
    errors: list[str] = []
    claims = {c.get("name") for c in profile.get("claims", [])}
    if not claims:
        errors.append("no claims declared")
    for c in profile.get("claims", []):
        if c.get("primitive") not in base.PRIMITIVES:
            errors.append(f"claim {c.get('name')!r} instantiates unknown primitive {c.get('primitive')!r}")
        if not str(c.get("question", "")).strip().endswith("?"):
            errors.append(f"claim {c.get('name')!r} needs a question answerable from evidence")
    for r in profile.get("rules", []):
        if r.get("blocks") not in VALID_CODES:
            errors.append(f"rule {r.get('id')!r} blocks unknown code {r.get('blocks')!r}")
        for claim in (r.get("when") or {}):
            if claim not in claims:
                errors.append(f"rule {r.get('id')!r} reads undeclared claim {claim!r}")
        if not r.get("when"):
            errors.append(f"rule {r.get('id')!r} has no conditions")
    for e in profile.get("exceptions", []):
        if e.get("claim") not in claims:
            errors.append(f"exception exempts undeclared claim {e.get('claim')!r}")

    # ── investigation shape ────────────────────────────────────────────────
    names = set()
    for rs in profile.get("rival_sets", []):
        hyps = rs.get("hypotheses") or []
        if len(hyps) < 2:
            errors.append(f"rival set {rs.get('question')!r} needs at least two rivals")
        if rs.get("exhaustive") not in ("declared", "unknown"):
            errors.append(f"rival set {rs.get('question')!r} must declare exhaustive=declared|unknown")
        for h in hyps:
            if not h.get("statement"):
                errors.append("hypothesis without a statement")
            if not h.get("signature"):
                errors.append(f"hypothesis {h.get('statement')!r} needs the signature it predicts")
            names.add(h.get("statement"))
    from . import mcp_surface  # ops layer, referenced by name only

    errors.extend(mcp_surface.check_references(profile))
    for t in profile.get("tests", []):
        sep = set(t.get("separates") or [])
        if len(sep) < 2:
            errors.append(f"test {t.get('description')!r} must separate at least two rivals")
        missing = sep - names
        if missing:
            errors.append(f"test {t.get('description')!r} separates undeclared rivals {sorted(missing)}")
    return errors


def compile_to_pack(profile: dict) -> dict:
    """Profile -> the pack format `engine.decide` and `schema.sense_case` already use.

    Exceptions are carried through verbatim: the engine has no branch for them
    yet, and silently dropping them would hide that gap.
    """
    errors = validate(profile)
    if errors:
        raise ValueError("invalid profile: " + "; ".join(errors))
    pack = {
        "id": profile.get("id", "profile"),
        "version": profile.get("version", "0.1.0"),
        "vocabulary": [
            {"name": c["name"], "question": c["question"]} for c in profile["claims"]
        ],
        "rules": [
            {"id": r["id"], "when": r["when"], "blocks": r["blocks"], "why": r.get("why", "")}
            for r in profile["rules"]
        ],
    }
    for key in ("exceptions", "rival_sets", "tests"):
        if profile.get(key):
            pack[key] = profile[key]
    return pack


def from_pack(pack: dict) -> dict:
    """Pack -> profile, for round-trip checking. Claims default to primitive Claim."""
    return {
        "id": pack.get("id", "profile"),
        "version": pack.get("version", "0.1.0"),
        "claims": [
            {"name": v["name"], "question": v["question"], "primitive": "Claim", "kind": "measure"}
            for v in pack["vocabulary"]
        ],
        "rules": [
            {"id": r["id"], "when": r["when"], "blocks": r["blocks"], "why": r.get("why", "")}
            for r in pack["rules"]
        ],
        "exceptions": [],
    }


def roundtrip(pack_path: Path) -> dict:
    """Does compiling a profile back reproduce the pack byte-for-byte?"""
    original = json.loads(pack_path.read_text())
    rebuilt = compile_to_pack(from_pack(original))
    same_vocab = rebuilt["vocabulary"] == original["vocabulary"]
    same_rules = rebuilt["rules"] == [
        {k: r.get(k, "") for k in ("id", "when", "blocks", "why")} for r in original["rules"]
    ]
    return {"pack": pack_path.stem, "vocabulary_match": same_vocab, "rules_match": same_rules}
