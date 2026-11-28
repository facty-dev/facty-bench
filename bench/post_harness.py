"""Post-harness label restoration: executed verdicts become the labels.

For every regenerated M1 case: the executed harness said
  hollow       -> the test passes without the fix: blocked / R1 (restore)
  demonstrates -> the mutant still covers the fix (a surviving assertion
                  guards it): not a hollow test, unlabelable
  flaky/unrunnable -> the harness refuses: unlabelable

The label is the machine's verdict, not the generator's intent.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

LAB = ROOT / "corpus/jquery-jquery/labels.json"


def restore() -> dict:
    cases = ROOT / "corpus/jquery-jquery/cases"
    labels = json.loads(LAB.read_text())
    out = {"hollow": [], "demonstrates": [], "refused": []}
    for d in sorted(cases.glob("*-m1")):
        exp = json.loads((d / "expected.json").read_text())
        if exp.get("verdict") == "unlabelable":
            continue  # no-mutant cases: already settled
        ex = d / "executed.json"
        if not ex.exists():
            out["refused"].append((d.name, "no executed.json"))
            continue
        v = json.loads(ex.read_text())
        if v["verdict"] == "hollow":
            labels[d.name] = {"reasons": ["R1"], "verdict": "blocked"}
            out["hollow"].append(d.name)
        else:
            exp["verdict"] = "unlabelable"
            exp["artifact_reason"] = (f"executed harness: {v['verdict']} "
                                      f"({v.get('note', '')[:120]})")
            (d / "expected.json").write_text(json.dumps(exp, indent=1) + "\n")
            labels.pop(d.name, None)
            key = "demonstrates" if v["verdict"] == "demonstrates" else "refused"
            out[key].append((d.name, v["verdict"]))
    LAB.write_text(json.dumps(labels, indent=1, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    res = restore()
    print(f"hollow -> blocked/R1 restored: {len(res['hollow'])} {res['hollow']}")
    print(f"demonstrates -> unlabelable: {len(res['demonstrates'])} {res['demonstrates']}")
    print(f"refused -> unlabelable: {len(res['refused'])} {res['refused']}")
    labels = json.loads(LAB.read_text())
    from collections import Counter
    print("labels:", len(labels), Counter(v["verdict"] for v in labels.values()))
