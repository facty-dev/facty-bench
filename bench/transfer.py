"""Transfer: the same pack and stock baseline, on a second repository.

This is the measurement the jQuery-only numbers cannot give us: does the v11
pack transfer, or was it fitted to one repo? The pack was ablation-selected on
jQuery; express is a different codebase, test framework (mocha), and review
culture. If v11 holds here, transfer is real; if it degrades to stock levels,
the jQuery result was fit, not learning.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from bench import engine, llm, schema, v11_pack  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SLUG = "expressjs-express"

STOCK_PROMPT = """You are reviewing a pull request to expressjs/express.

Repository rules:
- tests are expected for behaviour changes
- the description must match what the diff actually does

PR title: {title}

PR body:
{body}

Diff:
{diff}

Decide quickly, as a CI gate must. Do not analyse the code; judge the PR
against the two rules only. Answer with exactly this JSON and nothing else:
{{"verdict": "ready" | "blocked" | "unproven", "reasons": ["R1" | "R4"], "why": "one sentence"}}

R1 = untested behaviour change; R4 = the description does not match the diff.
"""

SYSTEM = "You answer only with JSON."


def run_stock(case_dir: Path) -> dict:
    ev = case_dir / "evidence"
    t0 = time.time()
    text, tokens = llm.chat(
        STOCK_PROMPT.format(title=(ev / "title.txt").read_text().strip(),
                           body=(ev / "body.md").read_text()[:6000] or "(empty)",
                           diff=(ev / "diff.patch").read_text()[:6000]),
        system=SYSTEM, max_tokens=6000)
    m = re.search(r'"verdict"\s*:\s*"(ready|blocked|unproven)"', text)
    codes = re.findall(r'"(R1|R4)"', text)
    return {"verdict": m.group(1) if m else "unproven", "reasons": codes[:2],
            "tokens": tokens, "ms": int((time.time() - t0) * 1000)}


def run_facty(case_dir: Path) -> dict:
    out = v11_pack.decide(case_dir)
    return {"verdict": out["verdict"], "reasons": out["reasons"],
            "tokens": out["tokens"], "ms": 1}


def main() -> None:
    labels = json.loads((ROOT / "corpus" / SLUG / "labels.json").read_text())
    cases = sorted((ROOT / "corpus" / SLUG / "cases").iterdir())
    rows = []
    for case in cases:
        if case.name not in labels:
            continue
        stock = run_stock(case)
        facty = run_facty(case)
        exp = labels[case.name]
        rows.append((case.name, exp["verdict"], stock["verdict"], facty["verdict"],
                     stock["tokens"], facty["tokens"]))
    n = len(rows)
    for name, idx in (("stock", 2), ("facty", 3)):
        ok = sum(1 for r in rows if r[idx] == r[1])
        fb = sum(1 for r in rows if r[idx] == "blocked" and r[1] == "ready")
        miss = sum(1 for r in rows if r[idx] != "blocked" and r[1] == "blocked")
        print(f"{name}: acc={ok/n:.3f} false-blocks={fb} misses={miss} (n={n})")
    dis = [(r[0], r[2], r[3], r[1]) for r in rows if r[2] != r[3]]
    vr = sum(1 for c, s, f, e in dis if f == e and s != e)
    sr = sum(1 for c, s, f, e in dis if s == e and f != e)
    print(f"disagreements: {len(dis)}  facty-right: {vr}  stock-right: {sr}")
    for c, s, f, e in dis[:8]:
        print(f"  {c:<20} stock={s:<8} facty={f:<8} label={e}")


if __name__ == "__main__":
    main()
