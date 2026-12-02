"""Arm B — the auto-ontology element model on their Postgres substrate.

The honest interpretation post-spike: not their connector/agent surface
(SQL-shaped, ruled out), but their ELEMENT MODEL as a persistence
target. Facty's artifacts map onto the six elements: a Fact becomes a
Concept (their term), a Rule becomes a Metric-like reviewed definition,
a Derivation becomes a Relationship/Lineage edge, the case's verdict
state becomes Certification. The mapping friction IS the measurement.

Substrate: the running auto-ontology compose Postgres (Postgres 17),
schema created for the bakeoff in their style: element tables with
certification flags, lineage edges.
"""

from __future__ import annotations

import os
import time

import psycopg

from .contract import ArtifactStore  # noqa: E402

_DSN = os.environ.get(
    "BAKEOFF_PG_DSN",
    "host=localhost port=5432 dbname=auto_ontology user=postgres "
    "password=IeRHCwuhGWcfUnCdNjIf")


class ElementStore(ArtifactStore):
    name = "B: auto-ontology element model (Postgres)"
    isolation = "one schema per case (Postgres has no branches; schema-per-case is the honest equivalent)"

    def __init__(self):
        self.case_schema = ""
        self.conn = None

    def open_case(self, case_id: str) -> None:
        self.case_schema = f"case_{case_id.replace('-', '_')}"
        self.conn = psycopg.connect(_DSN, autocommit=True)
        with self.conn.cursor() as cur:
            cur.execute(f'DROP SCHEMA IF EXISTS "{self.case_schema}" CASCADE')
            cur.execute(f'CREATE SCHEMA "{self.case_schema}"')
            # element-model shape, after their six elements:
            # Concept (term), Relationship (lineage edge), Certification
            cur.execute(f"""
                CREATE TABLE "{self.case_schema}".concept (
                    id TEXT PRIMARY KEY,
                    element_type TEXT NOT NULL,       -- Fact | Rule | Verdict
                    subject TEXT, predicate TEXT,
                    value_str TEXT, value_bool BOOLEAN, value_num DOUBLE PRECISION,
                    confidence DOUBLE PRECISION, source TEXT,
                    certified BOOLEAN NOT NULL DEFAULT FALSE
                )""")
            cur.execute(f"""
                CREATE TABLE "{self.case_schema}".relationship (
                    id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,               -- derivation | premise
                    from_id TEXT NOT NULL, to_id TEXT NOT NULL,
                    rule TEXT
                )""")
            cur.execute(f"CREATE INDEX ON \"{self.case_schema}\".concept (subject, predicate)")
            cur.execute(f"CREATE INDEX ON \"{self.case_schema}\".relationship (to_id)")

    def write_facts(self, facts: list[dict]) -> float:
        t0 = time.perf_counter()
        with self.conn.cursor() as cur:
            for f in facts:
                cur.execute(
                    f"""INSERT INTO "{self.case_schema}".concept
                        (id, element_type, subject, predicate, value_str,
                         value_bool, value_num, confidence, source)
                        VALUES (%s, 'Fact', %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (id) DO NOTHING""",
                    (f["id"], f["subject"], f["predicate"], f.get("valueString"),
                     f.get("valueBool"), f.get("valueNum"),
                     f.get("confidence", 1.0), f.get("source", "bakeoff")))
        return time.perf_counter() - t0

    def match(self, conditions: list[dict]) -> list[dict]:
        """SQL joins across the element table; one alias per condition.
        The lineage edge is a first-class row (their Relationship), so
        premise-to-derivation provenance is a join, not a traversal."""
        where, params, aliases = [], [], []
        for i, c in enumerate(conditions):
            a = f"c{i}"
            aliases.append(a)
            where.append(f"{a}.subject = %s AND {a}.predicate = %s")
            params += [c["subject"], c["predicate"]]
            if "valueString" in c:
                where.append(f"{a}.value_str = %s")
                params.append(c["valueString"])
            if "valueBool" in c:
                where.append(f"{a}.value_bool = %s")
                params.append(c["valueBool"])
            if "valueNum" in c:
                op = {None: "=", "gt": ">", "gte": ">=", "lt": "<", "lte": "<="}.get(c.get("cmp"), "=")
                where.append(f"{a}.value_num {op} %s")
                params.append(c["valueNum"])
        selects = ", ".join(f"{a}.id" for a in aliases)
        q = (f'SELECT {selects} FROM "{self.case_schema}".concept AS {aliases[0]} '
             + " ".join(f'JOIN "{self.case_schema}".concept AS {a} ON true'
                        for a in aliases[1:])
             + " WHERE " + " AND ".join(where))
        out = []
        with self.conn.cursor() as cur:
            cur.execute(q, params)
            for row in cur.fetchall():
                out.append({i: row[i] for i in range(len(aliases))})
        return out

    def write_derivation(self, der: dict) -> None:
        with self.conn.cursor() as cur:
            cur.execute(
                f"""INSERT INTO "{self.case_schema}".relationship
                    (id, kind, from_id, to_id, rule)
                    VALUES (%s, 'derivation', %s, %s, %s)""",
                (der["id"], der["rule"], der["fact"], der["rule"]))
            for v in der["via"]:
                cur.execute(
                    f"""INSERT INTO "{self.case_schema}".relationship
                        (id, kind, from_id, to_id, rule)
                        VALUES (%s, 'premise', %s, %s, %s)""",
                    (f"{der['id']}-p-{v}", v, der["id"], der["rule"]))

    def read_derivations(self) -> list[dict]:
        """The lineage read: a derivation, its rule, its premises —
        a two-hop join in SQL where the graph arms do one traversal."""
        q = f"""
            SELECT p.to_id AS did, d.rule AS rule, d.to_id AS fact, p.from_id AS via
            FROM "{self.case_schema}".relationship d
            JOIN "{self.case_schema}".relationship p ON p.to_id = d.id
            WHERE d.kind = 'derivation' AND p.kind = 'premise'
            ORDER BY did, via"""
        by_id: dict[str, dict] = {}
        with self.conn.cursor() as cur:
            cur.execute(q)
            for did, rule, fact, via in cur.fetchall():
                d = by_id.setdefault(did, {"id": did, "fact": fact,
                                           "rule": rule, "via": []})
                if via not in d["via"]:
                    d["via"].append(via)
        return [by_id[k] for k in sorted(by_id)]

    def close_case(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute(f'DROP SCHEMA IF EXISTS "{self.case_schema}" CASCADE')
        self.conn.close()
