"""The big-case benchmark: 10k facts, same data, two substrates.

Answers the one unknown the pivot needs: can LadybugDB (embedded) hold
platform-scale cases — bulk load, premise matching, lineage reads — at
speeds comparable to TerminusDB, on identical data through the same
adapter contract?

Writes runs/big_case.json and prints the comparison.
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

import sys
sys.path.insert(0, "/Users/chart/code/facty-bench")
sys.path.insert(0, "/Users/chart/code/facty")

from substrates.terminusdb_adapter import TerminusDBStore
from substrates.ladybug_adapter import LadybugStore

N_FACTS = 10_000
SUBJECTS = [f"entity-{i:04d}" for i in range(50)]
PREDICATES = ["covered", "excluded", "amount", "filed", "timely", "noted", "denied"]
random.seed(42)


def gen_facts() -> list[dict]:
    facts = []
    for i in range(N_FACTS):
        p = PREDICATES[i % len(PREDICATES)]
        f = {"@type": "Fact", "id": f"f{i:05d}", "type": "evidence",
             "subject": SUBJECTS[i % 50], "predicate": p,
             "confidence": round(random.uniform(0.5, 1.0), 2),
             "source": f"bench/doc-{i % 100}.txt:{i % 40}"}
        if p in ("covered", "excluded", "filed", "timely", "noted", "denied"):
            f["valueBool"] = bool(i % 3)
        else:
            f["valueNum"] = round(random.uniform(10, 5000), 2)
        facts.append(f)
    return facts


def bench(store, label: str) -> dict:
    facts = gen_facts()
    out = {"arm": label, "facts": N_FACTS}

    t0 = time.perf_counter()
    store.open_case("bigcase")
    out["open_case_s"] = round(time.perf_counter() - t0, 3)

    # bulk write — the adapters take lists; the load is honest per-adapter
    t0 = time.perf_counter()
    store.write_facts(facts)
    out["bulk_load_s"] = round(time.perf_counter() - t0, 3)

    # premise matching: 100 realistic queries — exact-value patterns and
    # comparisons, single- and two-condition (the rule engine's shapes)
    t0 = time.perf_counter()
    hits = 0
    for i in range(100):
        subj = SUBJECTS[i % 50]
        pred = PREDICATES[i % len(PREDICATES)]
        conds = [{"subject": subj, "predicate": pred, "valueBool": bool(i % 2)}] \
            if pred not in ("amount",) else \
            [{"subject": subj, "predicate": pred, "valueNum": 2500, "cmp": "gt"}]
        hits += len(store.match(conds))
    out["match_100_s"] = round(time.perf_counter() - t0, 3)
    out["match_hits"] = hits

    # two-condition premise (the AND shape the rules use)
    t0 = time.perf_counter()
    two = store.match([
        {"subject": SUBJECTS[0], "predicate": "covered", "valueBool": True},
        {"subject": SUBJECTS[0], "predicate": "timely", "valueBool": True},
    ])
    out["match_two_cond_s"] = round(time.perf_counter() - t0, 4)

    # lineage read on a small derivation set
    for k in range(50):
        store.write_derivation({"id": f"der-{k}", "fact": f"f{k:05d}",
                                "rule": f"r-{k % 5}", "via": [f"f{k:05d}", f"f{k+1:05d}"]})
    t0 = time.perf_counter()
    ders = store.read_derivations()
    out["read_50_ders_s"] = round(time.perf_counter() - t0, 4)
    out["ders_read"] = len(ders)

    t0 = time.perf_counter()
    store.close_case()
    out["close_s"] = round(time.perf_counter() - t0, 3)
    return out


def main() -> None:
    results = [bench(LadybugStore(), "D: LadybugDB (embedded)"),
               bench(TerminusDBStore(), "A: TerminusDB (server, HTTP)")]
    out = Path("/Users/chart/code/facty-bench/runs/big_case.json")
    out.write_text(json.dumps(results, indent=1) + "\n")
    print(f"{'metric':<18} {'LadybugDB':<12} {'TerminusDB':<12}")
    for k in ("open_case_s", "bulk_load_s", "match_100_s", "match_hits",
              "match_two_cond_s", "read_50_ders_s", "close_s"):
        a, b = results[0].get(k), results[1].get(k)
        print(f"{k:<18} {a!s:<12} {b!s:<12}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
