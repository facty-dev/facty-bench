"""Run the substrate bake-off: the canonical epli case on every arm.

Everything constant, only the store varies. The canonical case is the
epli pack (10 facts, 5 rules) whose TerminusDB reference chain was
verified live earlier (d1/d2/d3 with their premise edges). The driver
(`contract.run_case`) is shared byte-identically across arms.

Writes runs/bakeoff_substrates.json and prints the comparison.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE = Path("/Users/chart/code/facty/bundles/epli-coverage-demand")


def loc(module_path: Path) -> int:
    return sum(1 for line in module_path.read_text().splitlines()
               if line.strip() and not line.strip().startswith("#"))


def main() -> None:
    docs = json.loads((BUNDLE / "bundle.json").read_text())
    rules = [d for d in docs if d.get("@type") == "Rule"]
    facts = json.loads((BUNDLE / "fixtures" / "facts-initial.json").read_text())

    arms = []
    from .terminusdb_adapter import TerminusDBStore
    from .element_adapter import ElementStore
    from .ladybug_adapter import LadybugStore

    for cls in (TerminusDBStore, ElementStore, LadybugStore):
        t0 = time.perf_counter()
        try:
            store = cls()
            store.open_case("epli-pilot")
            result = __import__("substrates.contract", fromlist=["run_case"]).run_case(
                store, facts, rules)
            result = dict(result)
            result["ok"] = True
            result["error"] = None
        except Exception as e:  # a broken arm is a finding, not a crash
            result = {"ok": False, "error": f"{type(e).__name__}: {e}",
                      "derived_ids": [], "derivations": [], "timings": {}, "rounds": 0}
        wall = time.perf_counter() - t0
        try:
            store.close_case()
        except Exception:
            pass
        src = Path(__import__(f"substrates.{cls.__module__.split('.')[-1]}",
                              fromlist=["x"]).__file__)
        arms.append({
            "arm": store.name if result["ok"] else cls.name,
            "ok": result["ok"],
            "error": result.get("error"),
            "derived_ids": result.get("derived_ids"),
            "derivations": result.get("derivations"),
            "timings": result.get("timings"),
            "rounds": result.get("rounds"),
            "wall_s": round(wall, 3),
            "isolation": getattr(cls, "isolation", "?"),
            "inexpressible": getattr(cls, "inexpressible", []),
            "adapter_loc": loc(src),
        })

    # fidelity vs the first successful arm (the reference: TerminusDB)
    ref = next((a for a in arms if a["ok"]), None)
    if ref:
        for a in arms:
            if a["ok"]:
                same_ids = set(a["derived_ids"] or []) == set(ref["derived_ids"] or [])
                ref_edges = {(d["fact"], d["rule"], tuple(sorted(d["via"])))
                             for d in ref["derivations"]}
                arm_edges = {(d["fact"], d["rule"], tuple(sorted(d["via"])))
                             for d in a["derivations"]}
                a["fidelity"] = {"derived_ids_match": same_ids,
                                 "edges_match": ref_edges == arm_edges,
                                 "edges": len(arm_edges)}

    out = ROOT / "runs" / "bakeoff_substrates.json"
    out.write_text(json.dumps(arms, indent=1) + "\n")

    print(f"{'arm':<42} {'ok':<4} {'derived':<9} {'edges':<7} {'wall_s':<8} {'adapter LOC'}")
    for a in arms:
        d = len(a.get("derived_ids") or [])
        e = len(a.get("derivations") or [])
        print(f"{a['arm']:<42} {'yes' if a['ok'] else 'NO':<4} {d:<9} {e:<7} "
              f"{a['wall_s']:<8} {a['adapter_loc']}")
        if not a["ok"]:
            print(f"    error: {a['error']}")
        if a.get("fidelity"):
            f = a["fidelity"]
            print(f"    fidelity: ids_match={f['derived_ids_match']} "
                  f"edges_match={f['edges_match']} ({f['edges']} edges)")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
