"""Arm D — LadybugDB (embedded columnar graph, Cypher; the Kuzu lineage).

No server process: one database file per case is the honest isolation
semantic (an embedded DB has no in-database branches — recorded, not
faked). The premise matcher is a Cypher property match over a Fact
node table.
"""

from __future__ import annotations

import time
from pathlib import Path

import ladybug

from .contract import ArtifactStore  # noqa: E402


class LadybugStore(ArtifactStore):
    name = "D: LadybugDB (embedded, Cypher)"
    isolation = "one database file per case (embedded: no native branches)"
    inexpressible: list[str] = ["in-database branch/merge semantics"]

    def __init__(self, root: str = "/tmp/facty-bakeoff-ladybug"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.conn = None

    def open_case(self, case_id: str) -> None:
        path = self.root / f"case-{case_id}.lbg"
        if path.exists():
            path.unlink()  # clean pilot run
        db = ladybug.Database(str(path))
        self.conn = ladybug.Connection(db)
        self.conn.execute(
            "CREATE NODE TABLE Fact(id STRING, subject STRING, predicate STRING, "
            "value_str STRING, value_bool BOOL, value_num DOUBLE, "
            "confidence DOUBLE, source STRING, PRIMARY KEY (id))")
        self.conn.execute(
            "CREATE NODE TABLE Derivation(id STRING, fact STRING, rule STRING, "
            "PRIMARY KEY (id))")
        self.conn.execute(
            "CREATE REL TABLE Via(FROM Fact TO Derivation)")
        self.conn.execute(
            "CREATE REL TABLE Derives(FROM Derivation TO Fact)")

    def write_facts(self, facts: list[dict]) -> float:
        t0 = time.perf_counter()
        # bulk: multi-node CREATE per statement (Cypher allows comma-
        # separated node creations), chunked so the parser stays happy
        CH = 100
        for i in range(0, len(facts), CH):
            chunk = facts[i:i + CH]
            stmt = "CREATE " + ", ".join(
                "(:Fact {id: $id%d, subject: $s%d, predicate: $p%d, "
                "value_str: $vs%d, value_bool: $vb%d, value_num: $vn%d, "
                "confidence: $c%d, source: $src%d})"
                % ((j,) * 8 if False else (j, j, j, j, j, j, j, j))
                for j in range(len(chunk)))
            params = {}
            for j, f in enumerate(chunk):
                params.update({
                    f"id{j}": f["id"], f"s{j}": f["subject"], f"p{j}": f["predicate"],
                    f"vs{j}": f.get("valueString"), f"vb{j}": f.get("valueBool"),
                    f"vn{j}": f.get("valueNum"), f"c{j}": f.get("confidence", 1.0),
                    f"src{j}": f.get("source", "bakeoff")})
            self.conn.execute(stmt, params)
        return time.perf_counter() - t0

    def match(self, conditions: list[dict]) -> list[dict]:
        """Cypher property patterns in MATCH, value predicates in WHERE;
        one node alias per condition."""
        patterns, conds, params, aliases = [], [], {}, []
        for i, c in enumerate(conditions):
            a = f"c{i}"
            aliases.append(a)
            patterns.append(f"({a}:Fact {{subject: ${a}_s, predicate: ${a}_p}})")
            params[f"{a}_s"] = c["subject"]
            params[f"{a}_p"] = c["predicate"]
            if "valueString" in c:
                conds.append(f"{a}.value_str = ${a}_v")
                params[f"{a}_v"] = c["valueString"]
            if "valueBool" in c:
                conds.append(f"{a}.value_bool = ${a}_v")
                params[f"{a}_v"] = c["valueBool"]
            if "valueNum" in c:
                op = {None: "=", "gt": ">", "gte": ">=", "lt": "<", "lte": "<="}.get(c.get("cmp"), "=")
                conds.append(f"{a}.value_num {op} ${a}_v")
                params[f"{a}_v"] = c["valueNum"]
        ids = ", ".join(f"{a}.id AS id{i}" for i, a in enumerate(aliases))
        q = f"MATCH {', '.join(patterns)}"
        if conds:
            q += " WHERE " + " AND ".join(conds)
        q += f" RETURN {ids}"
        result = self.conn.execute(q, params)
        out = []
        while result.has_next():
            row = result.get_next()  # a list, column-ordered
            out.append({i: row[i] for i in range(len(aliases))})
        return out

    def write_derivation(self, der: dict) -> None:
        self.conn.execute(
            "CREATE (d:Derivation {id: $id, fact: $fact, rule: $rule})",
            {"id": der["id"], "fact": der["fact"], "rule": der["rule"]})
        self.conn.execute(
            "MATCH (d:Derivation {id: $id}), (f:Fact {id: $fid}) "
            "CREATE (d)-[:Derives]->(f)", {"id": der["id"], "fid": der["fact"]})
        for v in der["via"]:
            self.conn.execute(
                "MATCH (d:Derivation {id: $id}), (f:Fact {id: $fid}) "
                "CREATE (f)-[:Via]->(d)", {"id": der["id"], "fid": v})

    def read_derivations(self) -> list[dict]:
        result = self.conn.execute(
            "MATCH (f:Fact)-[:Via]->(d:Derivation)-[:Derives]->(out:Fact) "
            "RETURN d.id, d.rule, d.fact, f.id ORDER BY d.id, f.id")
        by_id: dict[str, dict] = {}
        while result.has_next():
            did, rule, fact, via = result.get_next()
            d = by_id.setdefault(did, {"id": did, "fact": fact,
                                       "rule": rule, "via": []})
            if via not in d["via"]:
                d["via"].append(via)
        return [by_id[k] for k in sorted(by_id)]

    def close_case(self) -> None:
        self.conn = None  # the file IS the case; isolation by construction
