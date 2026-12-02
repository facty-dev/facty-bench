"""Arm A — the reference: facty's TerminusDB client (WOQL via woql.py).

The measured baseline. Branch-per-case, schema-as-ontology, and the
WOQL premise matcher compiled by rules.py's helpers — the same code the
engine runs in production.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "/Users/chart/code/facty")  # facty as editable dep

from facty import woql  # noqa: E402
from facty.client import Client  # noqa: E402

from .contract import ArtifactStore  # noqa: E402


class TerminusDBStore(ArtifactStore):
    name = "A: TerminusDB (current)"
    isolation = "branch per case (case-<id> off main); merge/squash on completion"

    def __init__(self):
        self.db = os.environ.get("TERMINUSDB_DB", "facty-bakeoff")
        self.case_id = ""
        self._c = None

    def _client(self) -> Client:
        if self._c is None or self._c.ref != f"case-{self.case_id}":
            self._c = Client(db=self.db)
            self._c.ref = f"case-{self.case_id}"
        return self._c

    def open_case(self, case_id: str) -> None:
        self.case_id = case_id
        c = Client(db=self.db)
        if not c.db_exists():
            c.create_db("facty bakeoff")
        c.ref = "main"
        from facty.schema import SCHEMA  # schema-as-ontology, installed once
        if c.ref == "main":
            try:
                c.install_schema(SCHEMA)
            except Exception:
                pass  # already installed on a re-run
        c.branch(f"case-{case_id}", origin="main")
        # branch() created it; re-branching on an existing branch is fine
        # for the pilot (delete first for a clean run)
        self._client()

    def write_facts(self, facts: list[dict]) -> float:
        t0 = time.perf_counter()
        docs = []
        for f in facts:
            d = {"@type": "Fact", "id": f["id"], "type": f.get("type", "evidence"),
                 "subject": f["subject"],
                 "predicate": f["predicate"], "confidence": f.get("confidence", 1.0),
                 "source": f.get("source", "bakeoff")}
            for k in ("valueString", "valueBool", "valueNum"):
                if k in f:
                    d[k] = f[k]
            if f.get("observedAt"):
                d["observedAt"] = f["observedAt"]
            docs.append(d)
        self._client().insert_docs(docs, message="bakeoff facts")
        return time.perf_counter() - t0

    def match(self, conditions: list[dict]) -> list[dict]:
        """The premise matcher via the rules compiler's own helper:
        select id vars from AND of fact patterns."""
        from facty.rules import compile_when
        query, id_vars = compile_when(conditions)
        rows = self._client().query_docs(query).get("bindings", [])
        out = []
        for row in rows:
            asg = {}
            for i, v in enumerate(id_vars):
                val = row.get(v)
                if isinstance(val, dict):
                    val = val.get("@value")
                asg[i] = val
            out.append(asg)
        return out

    def write_derivation(self, der: dict) -> None:
        self._client().insert_docs([{
            "@type": "Derivation", "id": der["id"], "fact": der["fact"],
            "rule": der["rule"], "via": der["via"]}], message="bakeoff trace")

    def read_derivations(self) -> list[dict]:
        q = woql.select(["D", "F", "R", "V"], woql.and_(
            woql.triple("D", "fact", "v:F"),
            woql.triple("D", "rule", "v:R"),
            woql.triple("D", "via", "v:V")))
        rows = self._client().query_docs(q).get("bindings", [])
        by_id: dict[str, dict] = {}
        for r in rows:
            d = by_id.setdefault(r["D"], {"id": r["D"],
                                          "fact": r["F"]["@value"],
                                          "rule": r["R"]["@value"], "via": []})
            if r["V"]["@value"] not in d["via"]:
                d["via"].append(r["V"]["@value"])
        return [by_id[k] for k in sorted(by_id)]

    def close_case(self) -> None:
        c = Client(db=self.db)
        try:
            c.delete_branch(f"case-{self.case_id}")
        except Exception:
            pass
