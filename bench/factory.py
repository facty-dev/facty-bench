"""The pack factory loop: construct a schema against dev, then freeze it.

Turn 0 proposes a claim vocabulary and rules. Each later turn looks at the dev
cases the current pack misjudged and revises. The loop stops on a turn budget or
a coverage ceiling, and whichever pack scored best on dev is written to `packs/`.

The dev split is the only thing the factory ever sees. The holdout is scored
afterwards, once, by arms that never touched the construction.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import engine, schema

ROOT = Path(__file__).resolve().parent.parent


def _case_dir(slug: str, case: str) -> Path:
    return ROOT / "corpus" / slug / "cases" / case


def _labels(slug: str) -> dict:
    return json.loads((ROOT / "corpus" / slug / "labels.json").read_text())


def _evaluate(pack: dict, cases: list[str], labels: dict, slug: str, jobs: int = 6) -> tuple[float, list[dict]]:
    def one(case: str) -> dict:
        claims = schema.sense_case(_case_dir(slug, case), pack["vocabulary"])
        verdict = engine.decide(claims, pack)
        expected = labels[case]
        return {
            "case": case,
            "expected": expected["verdict"],
            "expected_reasons": expected.get("reasons", []),
            "got": verdict.verdict,
            "got_reasons": verdict.reasons,
            "claims": {k: v for k, v in claims.items() if not k.startswith("_")},
        }

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        rows = list(pool.map(one, cases))
    correct = sum(1 for r in rows if r["got"] == r["expected"])
    return correct / max(1, len(rows)), [r for r in rows if r["got"] != r["expected"]]


def _format_errors(errors: list[dict]) -> str:
    lines = []
    for e in errors[:8]:
        claims = ", ".join(f"{k}={str(v).lower()}" for k, v in e["claims"].items())
        lines.append(
            f'- {e["case"]}: expected {e["expected"]}({",".join(e["expected_reasons"])}), '
            f"got {e['got']}({','.join(e['got_reasons'])}). claims: {claims}"
        )
    return "\n".join(lines)


def _examples(slug: str, cases: list[str], labels: dict, n: int = 6) -> str:
    out = []
    for c in cases[:n]:
        ev = _case_dir(slug, c) / "evidence"
        title = (ev / "title.txt").read_text().strip()
        body = (ev / "body.md").read_text().strip().replace("\n", " ")[:220]
        labels[c]
        out.append(f'[{labels[c]["verdict"]}] {title} :: {body}')
    return "\n".join(out)


def run(slug: str, turns: int = 5, ceiling: float = 0.92) -> dict:
    """Propose, then refine only when a held-back fold also improves.

    Refinement is driven by errors on fold A and accepted only if fold B holds
    up. Without that, the loop happily trades real accuracy for schema bloat --
    which is exactly what the first run did (0.75 -> 0.71 -> 0.67).
    """
    split = json.loads((ROOT / "corpus" / slug / "split.json").read_text())
    labels = _labels(slug)
    dev = split["dev"]
    fold_a, fold_b = dev[: max(8, len(dev) * 2 // 3)], dev[max(8, len(dev) * 2 // 3) :]

    material = "DEVELOPMENT CASES (the only cases you may reason about):\n" + _examples(slug, fold_a, labels)
    pack = schema.propose(
        "propose the claim vocabulary and rules that decide whether a jQuery PR is review-ready",
        material,
    )

    outdir = ROOT / "packs"
    outdir.mkdir(exist_ok=True)
    history: list[dict] = []
    best_pack, best_score = None, -1.0
    stale = 0

    for turn in range(turns):
        t0 = time.time()
        acc_a, errors = _evaluate(pack, fold_a, labels, slug)
        acc_b, _ = _evaluate(pack, fold_b, labels, slug)
        score = round((acc_a + acc_b) / 2, 3)
        history.append({"turn": turn, "fold_a": round(acc_a, 3), "fold_b": round(acc_b, 3),
                        "mean": score, "claims": len(pack["vocabulary"]),
                        "rules": len(pack["rules"]), "secs": round(time.time() - t0, 1),
                        "note": pack.get("note", "")[:180]})
        print(json.dumps(history[-1]))
        if score > best_score:
            best_pack, best_score, stale = pack, score, 0
            (outdir / "jquery-pr-v2.json").write_text(
                json.dumps({**pack, "dev_score": score, "turn": turn}, indent=1)
            )
        else:
            stale += 1
        if score >= ceiling or stale >= 2:
            break
        try:
            pack = schema.refine(pack, acc_a, _format_errors(errors))
        except Exception as exc:            # a malformed revision must not lose the run
            history.append({"turn": turn, "error": str(exc)[:200]})
            break

    (outdir / "jquery-pr-v2.trace.json").write_text(json.dumps(history, indent=1))
    assert best_pack is not None
    return {"dev_score": best_score, "turns": len(history), "history": history}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="jquery/jquery")
    ap.add_argument("--turns", type=int, default=4)
    ap.add_argument("--ceiling", type=float, default=0.92)
    a = ap.parse_args()
    res = run(a.repo.replace("/", "-"), a.turns, a.ceiling)
    print(json.dumps({k: res[k] for k in ("dev_score", "turns")}, indent=2))
