"""The LLM-affordance experiment: which substrate do LLMs speak better?

The open question: LLMs author queries against both stores — Cypher for
LadybugDB, WOQL JSON-LD for TerminusDB — over the SAME case data, with
equally good API references for each. Executed-correctness against
ground truth computed deterministically in Python. Parse failures are
recorded as failures (that is part of speaking a language).

Writes runs/llm_affordance.json and prints the score table.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/Users/chart/code/facty-bench")
sys.path.insert(0, "/Users/chart/code/facty")

from substrates.terminusdb_adapter import TerminusDBStore
from substrates.ladybug_adapter import LadybugStore

from bench import llm  # facty-bench's model client (zai-glm-5-3)

BUNDLE = Path("/Users/chart/code/facty/bundles/epli-coverage-demand")

CYPHER_REF = """The store is a property-graph database (Kuzu/Ladybug style) with node tables:

CREATE NODE TABLE Fact(id STRING, subject STRING, predicate STRING,
  value_str STRING, value_bool BOOLEAN, value_num DOUBLE,
  confidence DOUBLE, source STRING, PRIMARY KEY (id))
CREATE NODE TABLE Derivation(id STRING, fact STRING, rule STRING, PRIMARY KEY (id))
CREATE REL TABLE Via(FROM Fact TO Derivation)
CREATE REL TABLE Derives(FROM Derivation TO Fact)

Queries are Cypher. Answer with ONLY the query, nothing else.
Example: MATCH (f:Fact {subject: 'policy'}) RETURN f.id
"""

WOQL_REF = """The store is TerminusDB, queried with WOQL as canonical @type JSON-LD.
Field names: Fact documents have id, subject, predicate, valueString,
valueBool, valueNum, confidence, source. Derivation documents have
id, fact, rule, via (a set of fact ids).

Every query operator is an object with an @type. The canonical forms
(the server REJECTS compact forms like {"and": [...], "triple": [...]}
with "Missing parameter: query" — only these @type forms parse):

- a triple pattern:
  {"@type": "Triple", "subject": {"@type": "NodeValue", "variable": "F"},
   "predicate": {"@type": "NodeValue", "node": "subject"},
   "object": {"@type": "Value", "variable": "Fsub"}}
- a string-literal object: {"@type": "Value", "data": {"@type": "xsd:string", "@value": "policy"}}
- a boolean literal: {"@type": "Value", "data": {"@type": "xsd:boolean", "@value": false}}
- AND: {"@type": "And", "and": [ ...patterns... ]}
- SELECT: {"@type": "Select", "variables": [{"@type": "Value", "variable": "F"}],
  "query": <an And or a Triple>}
- comparison: {"@type": "Less", "left": {"@type": "Value", "variable": "Fc"},
  "right": {"@type": "Value", "data": {"@type": "xsd:decimal", "@value": 0.9}}}
  (also "Greater", "GreaterEqual" like Less with inverted semantics)

Variables appear in subject/predicate/object positions as
{"@type": "NodeValue", "variable": "X"} or {"@type": "Value", "variable": "X"}.
Answer with ONLY the JSON query object, nothing else.
"""


def ground_truth(facts, ders):
    s = {f["id"] for f in facts if f["subject"] == "policy"}
    derived = {f["id"] for f in facts if (f.get("source") or "").startswith("rule:")}
    via_d3 = sorted(next(d["via"] for d in ders if d["fact"] == "d3"))
    low_conf = sorted(f["id"] for f in facts if f.get("confidence", 1.0) < 0.9)
    excl_subj = sorted({f["subject"] for f in facts
                        if f["predicate"] == "exclusionMatchesDenial"
                        and f.get("valueBool") is False})
    return {
        "List every fact whose subject is 'policy' (return the fact ids).": s,
        "Which facts were derived by a rule, i.e. their source starts with 'rule:' (return the fact ids)?": derived,
        "Which facts does rule 'r-epli-covered' derive from — the via list of its derivation for fact d3 (return the fact ids)?": via_d3,
        "Find every fact with confidence below 0.9 (return the fact ids).": low_conf,
        "Which subjects have at least one fact with predicate 'exclusionMatchesDenial' whose value is false (return the subjects)?": excl_subj,
    }


def as_ids(result, var_hint="id"):
    """normalize a query result to a flat set of strings"""
    out = set()
    rows = result.get("bindings", []) if isinstance(result, dict) else result
    for row in rows:
        for v in (row.values() if isinstance(row, dict) else row):
            if isinstance(v, dict) and "@value" in v:
                out.add(str(v["@value"]))
            elif isinstance(v, str):
                out.add(v)
            elif v is not None and not isinstance(v, (dict, list)):
                out.add(str(v))
    return out


def run() -> dict:
    docs = json.loads((BUNDLE / "bundle.json").read_text())
    rules = [d for d in docs if d.get("@type") == "Rule"]
    facts = json.loads((BUNDLE / "fixtures" / "facts-initial.json").read_text())

    from substrates.contract import run_case
    tg = TerminusDBStore(); tg.open_case("afford")
    res = run_case(tg, facts, rules)
    # replay the same on ladybug — run_case loads the facts itself
    lb = LadybugStore(); lb.open_case("afford")
    run_case(lb, facts, rules)

    ders = res["derivations"]
    qs = ground_truth(facts, ders)

    scores = {"cypher": [], "woql": []}
    detail = []
    for q, truth in qs.items():
        for kind, ref, store, tag in (
                ("cypher", CYPHER_REF, lb, "LadybugDB/Cypher"),
                ("woql", WOQL_REF, tg, "TerminusDB/WOQL")):
            prompt = (f"{ref}\n\nThe question: {q}\n"
                      "Answer with ONLY the query, nothing else.")
            try:
                text, _ = llm.chat(prompt, system="You answer only with the requested artifact.")
            except Exception as e:
                scores[kind].append((q, "no-answer", str(e)[:80])); continue
            try:
                if kind == "cypher":
                    r = store.conn.execute(text.strip())
                    got = set()
                    while r.has_next():
                        row = r.get_next()
                        for v in row:
                            got.add(str(v))
                else:
                    qd = json.loads(text.strip())
                    r = store._client().query_docs(qd)
                    got = as_ids(r)
                ok = (got == {str(x) for x in truth}) if isinstance(truth, set) else False
                scores[kind].append((q, "correct" if ok else "wrong", len(got)))
                detail.append({"q": q, "lang": kind, "ok": ok,
                               "got_n": len(got), "truth_n": len(truth),
                               "answer": text.strip()[:300]})
            except Exception as e:
                scores[kind].append((q, "error", str(e)[:120]))
                detail.append({"q": q, "lang": kind, "ok": False,
                               "error": str(e)[:160], "answer": text.strip()[:300]})
    tg.close_case(); lb.close_case()

    def tally(kind):
        rows = scores[kind]
        c = sum(1 for r in rows if r[1] == "correct")
        e = sum(1 for r in rows if r[1] == "error")
        w = sum(1 for r in rows if r[1] == "wrong")
        return c, w, e

    for kind, label in (("cypher", "LadybugDB/Cypher"), ("woql", "TerminusDB/WOQL")):
        c, w, e = tally(kind)
        print(f"{label:<20} correct: {c}/{len(scores[kind])}  wrong: {w}  errors: {e}")
        for q, st, extra in scores[kind]:
            print(f"   [{st}] {q[:70]}  ({extra})")

    out = Path("/Users/chart/code/facty-bench/runs/llm_affordance.json")
    out.write_text(json.dumps({
        "cypher": {"correct": tally("cypher")[0], "n": len(scores["cypher"])},
        "woql": {"correct": tally("woql")[0], "n": len(scores["woql"])},
        "detail": detail}, indent=1) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    run()
