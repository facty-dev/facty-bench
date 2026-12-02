"""The bake-off contract: the artifact-store ops every arm implements.

The variable under test is ONLY the symbolic persistence layer. The
forward-chaining driver (`run_case`) is shared, byte-identical across
arms: it calls the store's `match` for each rule's premises and writes
derived facts and derivation edges through the same contract. The
canonical case is the epli pack (bundles/epli-coverage-demand): 10
facts, 5 rules — the same pack whose TerminusDB reference chain was
verified live (d3 <- r-epli-covered <- f07,f08).

Measured per arm: op timings, adapter module size (LOC), the translated
query semantics (fidelity vs the reference chain), case-isolation
semantics, and anything the substrate cannot express (recorded, never
faked).
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod


class ArtifactStore(ABC):
    """The ops the shared driver exercises — the adapter surface."""

    name: str = "?"

    @abstractmethod
    def open_case(self, case_id: str) -> None:
        """Per-case isolation. TerminusDB: a branch. Others: whatever
        the substrate offers — record the semantics in `isolation`."""

    @abstractmethod
    def write_facts(self, facts: list[dict]) -> float:
        """Bulk insert fact docs. Returns wall seconds."""

    @abstractmethod
    def match(self, conditions: list[dict]) -> list[dict]:
        """The premise matcher — the expressiveness test.
        conditions: [{subject, predicate, valueString|valueBool|valueNum, cmp?}]
        Returns one dict per satisfying assignment: {i: fact_id} for
        condition index i."""

    @abstractmethod
    def write_derivation(self, der: dict) -> None:
        """der: {id, fact, rule, via: [fact ids]} — the lineage edge."""

    @abstractmethod
    def read_derivations(self) -> list[dict]:
        """Read the chain back — the recursive/lineage read test."""

    @abstractmethod
    def close_case(self) -> None:
        """Cleanup; verifies isolation ended cleanly."""

    # optional per-arm notes recorded in the report
    isolation: str = "?"
    inexpressible: list[str] = []


def run_case(store: ArtifactStore, facts: list[dict], rules: list[dict],
             max_rounds: int = 5) -> dict:
    """The shared forward-chaining driver — identical for every arm.

    For each round: for each rule, get premise assignments from the
    store, apply the rule's derive actions, write the derived fact and
    its derivation edge. Fixpoint when a round derives nothing new.
    """
    timings = {"write_facts": 0.0, "match": 0.0, "write_derivation": 0.0}
    timings["write_facts"] = store.write_facts(facts)
    known = {f["id"] for f in facts}
    derived: list[dict] = []
    rounds = 0
    for _ in range(max_rounds):
        rounds += 1
        new: list[dict] = []
        for rule in rules:
            t0 = time.perf_counter()
            assignments = store.match(rule["when"])
            timings["match"] += time.perf_counter() - t0
            for action in rule["then"]:
                if action.get("op") != "derive":
                    continue
                tpl = action["fact"]
                for asg in assignments:
                    fact = {"@type": "Fact", "id": tpl["id"], "type": "derived",
                            "subject": tpl["subject"], "predicate": tpl["predicate"]}
                    for k in ("valueString", "valueBool", "valueNum"):
                        if k in tpl:
                            fact[k] = tpl[k]
                    fact["confidence"] = tpl.get("confidence", 0.99)
                    fact["source"] = f"rule:{rule['id']}"
                    if fact["id"] in known:
                        continue
                    t0 = time.perf_counter()
                    store.write_facts([fact])
                    timings["write_facts"] += time.perf_counter() - t0
                    der = {"id": f"der-{rule['id']}-{fact['id']}", "fact": fact["id"],
                           "rule": rule["id"], "via": sorted(asg.values())}
                    t0 = time.perf_counter()
                    store.write_derivation(der)
                    timings["write_derivation"] += time.perf_counter() - t0
                    known.add(fact["id"])
                    new.append(fact)
                    derived.append(fact)
        if not new:
            break
    return {"derived_ids": sorted(known - {f["id"] for f in facts}),
            "derivations": store.read_derivations(),
            "timings": {k: round(v, 4) for k, v in timings.items()},
            "rounds": rounds}
