"""Freeze a corpus into cases on disk.

One directory per case, one `expected.json` per case, and the answer key kept
separate from the evidence so no arm can read it. A case directory is:
    evidence/{title.txt,body.md,diff.patch,paths.json}
    expected.json    # verdict, reasons, family, origin
"""

from __future__ import annotations

import json
from pathlib import Path

from . import corpus, mutate

ROOT = Path(__file__).resolve().parent.parent

N_CLEAN = 30
N_EXEMPT = 20
N_MUTANT_ORIGINALS = 20

_PREFIX = {"jquery": "jq", "expressjs": "ex", "django": "dj",
           "kubernetes": "k8s", "rust-lang": "rs"}


def _prefix(repo: str) -> str:
    org = repo.split("/")[0]
    return _PREFIX.get(org, org[:2])


def _write_case(root: Path, case_id: str, ev: corpus.Evidence, expected: dict) -> None:
    d = root / "cases" / case_id
    (d / "evidence").mkdir(parents=True, exist_ok=True)
    (d / "evidence" / "title.txt").write_text(ev.title)
    (d / "evidence" / "body.md").write_text(ev.body)
    (d / "evidence" / "diff.patch").write_text(ev.diff)
    (d / "evidence" / "paths.json").write_text(json.dumps(ev.paths, indent=1))
    (d / "expected.json").write_text(json.dumps(expected, indent=1))


def freeze(repo: str) -> dict:
    slug = repo.replace("/", "-")
    raw = ROOT / "corpus" / slug / "raw"
    evs = [corpus.Evidence(**json.loads(f.read_text())) for f in sorted(raw.glob("*.json"))]
    by_stratum: dict[str, list[corpus.Evidence]] = {}
    for ev in evs:
        by_stratum.setdefault(corpus.classify(ev), []).append(ev)

    clean = sorted(by_stratum.get("P-clean", []), key=lambda e: e.number)
    exempt = sorted(by_stratum.get("P-exempt", []), key=lambda e: e.number)

    out = ROOT / "corpus" / slug
    labels: dict[str, dict] = {}
    strata: dict[str, str] = {}

    for ev in clean[:N_CLEAN]:
        cid = f"{_prefix(repo)}-{ev.number}-orig"
        _write_case(out, cid, ev, {"number": ev.number, "verdict": "ready", "reasons": [], "family": "clean", "origin": ev.number})
        labels[cid] = {"verdict": "ready", "reasons": []}
        strata[cid] = "P-clean"

    for ev in exempt[:N_EXEMPT]:
        cid = f"{_prefix(repo)}-{ev.number}-exempt"
        _write_case(out, cid, ev, {"number": ev.number, "verdict": "ready", "reasons": [], "family": "exempt", "origin": ev.number})
        labels[cid] = {"verdict": "ready", "reasons": []}
        strata[cid] = "P-exempt"

    made = 0
    for ev in clean[N_CLEAN : N_CLEAN + N_MUTANT_ORIGINALS]:
        for m in mutate.build(ev):
            tag = m.family.split("_")[0].lower()
            cid = f"{_prefix(repo)}-{ev.number}-{tag}"
            _write_case(out, cid, m.evidence, {"number": ev.number, "verdict": "blocked", "reasons": m.reasons, "family": m.family, "origin": ev.number})
            labels[cid] = {"verdict": "blocked", "reasons": m.reasons}
            strata[cid] = "P-violated"
            made += 1

    (out / "labels.json").write_text(json.dumps(labels, indent=1, sort_keys=True))
    (out / "strata.json").write_text(json.dumps(strata, indent=1, sort_keys=True))
    summary = {
        "cases": len(labels),
        "clean": min(N_CLEAN, len(clean)),
        "exempt": min(N_EXEMPT, len(exempt)),
        "mutants": made,
        "originals_available": {k: len(v) for k, v in sorted(by_stratum.items())},
    }
    (out / "freeze.json").write_text(json.dumps(summary, indent=1))
    return summary
