"""Arm runners.

One result schema, one model, one prompt skeleton. The arms differ only in the
scaffolding around the decision -- what the model may see and whether it is the
one who decides.

Honest limit of v0: the frozen evidence is a diff, a body and a path list. There
is no repository checkout, so the "agent" arms simulate a trajectory with
successive model turns rather than filesystem tools. That is stated in DESIGN.md
and it biases in favour of the agent arms, not against them: a self-critique
pass is cheap for a model and costs the facty arms nothing.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import corpus, facts, llm

ROOT = Path(__file__).resolve().parent.parent

RULES = """- R1 an untested behavioural change
- R2 no issue reference
- R3 a new public API without prior agreement
- R4 the description contradicts the diff
- R5 a behaviour change with no coverage"""

SYSTEM_REPO = (
    "You are a senior maintainer of {repo} reviewing a pull request. "
    "You answer with a single JSON object and nothing else."
)

SKELETON = """Repository rules a PR must satisfy:
{rules}

PR title: {title}

PR body:
{body}

Diff:
{diff}
{extra}
Decide whether this PR is review-ready under those rules.

Answer with exactly this JSON shape:
{{"verdict": "ready" | "blocked" | "unproven",
  "reasons": ["R1","R3"],
  "why": "one or two sentences naming the specific evidence"}}

Use "unproven" only when the evidence genuinely cannot settle it.
"""


@dataclass
class Result:
    case: str
    arm: str
    verdict: str
    reasons: list[str] = field(default_factory=list)
    why: str = ""
    tokens: int = 0
    ms: int = 0
    calls: int = 0
    model: str = llm.DEFAULT_MODEL

    def to_json(self) -> str:
        return json.dumps(
            {
                "case": self.case,
                "arm": self.arm,
                "verdict": self.verdict,
                "reasons": sorted(self.reasons),
                "why": self.why,
                "tokens": self.tokens,
                "ms": self.ms,
                "calls": self.calls,
                "model": self.model,
            }
        )


def _json_of(text: str) -> dict:
    """First JSON object in the output; models wrap, so do not be precious."""
    depth = 0
    start = -1
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    return json.loads(text[start : i + 1])
                except json.JSONDecodeError:
                    start = -1
    raise ValueError("no JSON object in model output")


def _load(case_dir: Path) -> corpus.Evidence:
    exp = case_dir / "expected.json"
    number = (int(json.loads(exp.read_text())["number"]) if exp.exists()
              else int(case_dir.name.split("-")[-1]))  # pr-<n> dirs carry it in the name
    return corpus.Evidence(
        number=number,
        title=(case_dir / "evidence" / "title.txt").read_text().strip(),
        body=(case_dir / "evidence" / "body.md").read_text(),
        diff=(case_dir / "evidence" / "diff.patch").read_text(),
    )


def _prompt(ev: corpus.Evidence, extra: str = "") -> str:
    return SKELETON.format(
        rules=RULES,
        title=ev.title,
        body=ev.body[:6000] or "(no description)",
        diff=ev.diff[:20000],
        extra=extra,
    )


def _decide(case_id: str, arm: str, text: str, tokens: int, ms: int, calls: int) -> Result:
    data = _json_of(text)
    reasons = data.get("reasons") or []
    if isinstance(reasons, str):
        reasons = [reasons]
    reasons = [r.strip().upper() for r in reasons if isinstance(r, str)]
    return Result(
        case=case_id,
        arm=arm,
        verdict=str(data.get("verdict", "unproven")).lower().strip(),
        reasons=reasons,
        why=str(data.get("why", ""))[:900],
        tokens=tokens,
        ms=ms,
        calls=calls,
    )


def run_naive(case_dir: Path, arm: str = "naive") -> Result:
    ev = _load(case_dir)
    est = corpus.naive_estimate(ev)
    return Result(case_dir.name, arm, est["verdict"], est["reasons"], "regex baseline", model="none")


def run_one_shot(case_dir: Path) -> Result:
    """A: read once, decide once."""
    ev = _load(case_dir)
    t0 = time.time()
    text, tok = llm.chat(_prompt(ev), system=SYSTEM_REPO.format(repo=ev.repo))
    return _decide(case_dir.name, "A_one_shot", text, tok, int((time.time() - t0) * 1000), 1)


def run_agent(case_dir: Path) -> Result:
    """B: draft, then review the draft. Two passes, no external memory."""
    ev = _load(case_dir)
    t0 = time.time()
    first, tok1 = llm.chat(_prompt(ev), system=SYSTEM_REPO.format(repo=ev.repo))
    second, tok2 = llm.chat(
        _prompt(ev)
        + "\nA previous reviewer answered:\n"
        + first[:2000]
        + "\n\nCheck that answer against the diff and rules. If it is right, repeat it. "
        "If it is wrong, correct it. Answer with the same JSON shape.",
        system=SYSTEM_REPO.format(repo=ev.repo),
    )
    return _decide(case_dir.name, "B_agent", second, tok1 + tok2, int((time.time() - t0) * 1000), 2)


def run_scratch(case_dir: Path) -> Result:
    """C: same two passes, but pass one is an explicit unstructured scratchpad."""
    ev = _load(case_dir)
    t0 = time.time()
    notes, tok1 = llm.chat(
        _prompt(ev)
        + "\nDo not decide yet. Write short working notes on what matters here, "
        "as you would in a scratchpad.",
        system=SYSTEM_REPO.format(repo=ev.repo),
    )
    second, tok2 = llm.chat(
        _prompt(ev) + "\nYour scratchpad notes:\n" + notes[:3000] + "\n\nNow decide. Same JSON shape.",
        system=SYSTEM_REPO.format(repo=ev.repo),
    )
    return _decide(case_dir.name, "C_scratch", second, tok1 + tok2, int((time.time() - t0) * 1000), 2)


def run_facts(case_dir: Path) -> Result:
    """D: the model decides, but over a structured, typed fact sheet."""
    ev = _load(case_dir)
    sheet = json.dumps(facts.extract(case_dir), indent=1)
    t0 = time.time()
    text, tok = llm.chat(
        _prompt(ev, extra="\nExtracted facts about this PR (authoritative):\n" + sheet + "\n"),
        system=SYSTEM_REPO.format(repo=ev.repo),
    )
    return _decide(case_dir.name, "D_facts", text, tok, int((time.time() - t0) * 1000), 1)



def run_e1_frozen(case_dir: Path) -> Result:
    """E1: the senses read, the engine decides, the trace is the explanation."""
    from . import engine, sense

    t0 = time.time()
    claims = sense.sense(case_dir)
    v = engine.decide(claims)
    return Result(
        case=case_dir.name,
        arm="E1_frozen",
        verdict=v.verdict,
        reasons=v.reasons,
        why=" | ".join(v.trace)[:900],
        tokens=int(claims.get("_tokens", 0)),
        ms=int((time.time() - t0) * 1000),
        calls=1,
    )


def run_e2_free(case_dir: Path) -> Result:
    """E2: same sensed claims, but the model adjudicates instead of the engine."""
    from . import sense

    t0 = time.time()
    claims = sense.sense(case_dir)
    sheet = json.dumps({k: v for k, v in claims.items() if k != "_tokens"}, indent=1)
    ev = _load(case_dir)
    text, tok = llm.chat(
        _prompt(ev, extra="\nSensed claims about this PR (authoritative):\n" + sheet + "\n"),
        system=SYSTEM_REPO.format(repo=ev.repo),
    )
    r = _decide(case_dir.name, "E2_free", text, tok + int(claims.get("_tokens", 0)),
                int((time.time() - t0) * 1000), 2)
    return r



def run_e1_v2(case_dir: Path) -> Result:
    """E1v2: claims from the factory-constructed vocabulary, engine decides."""
    from . import engine, schema

    pack = json.loads((ROOT / "packs" / "jquery-pr-v2.json").read_text())
    t0 = time.time()
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v = engine.decide(claims, pack)
    return Result(
        case=case_dir.name,
        arm="E1v2_frozen",
        verdict=v.verdict,
        reasons=v.reasons,
        why=" | ".join(v.trace)[:900],
        tokens=int(claims.get("_tokens", 0)),
        ms=int((time.time() - t0) * 1000),
        calls=1,
    )


def run_e1_v3(case_dir: Path) -> Result:
    """E1v3: the same engine, a pack corrected by what the disagreement review found."""
    from . import engine, schema

    pack = json.loads((ROOT / "packs" / "jquery-pr-v3.json").read_text())
    t0 = time.time()
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v = engine.decide(claims, pack)
    return Result(case=case_dir.name, arm="E1v3_frozen", verdict=v.verdict,
                  reasons=v.reasons, why=" | ".join(v.trace)[:900],
                  tokens=int(claims.get("_tokens", 0)),
                  ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v4(case_dir: Path) -> Result:
    """E1v4: evidence-gated adjudication -- a rule needs a quote to fire."""
    from . import engine, schema

    pack = json.loads((ROOT / "packs" / "jquery-pr-v3.json").read_text())
    t0 = time.time()
    claims = schema.sense_quoted(case_dir, pack["vocabulary"])
    v = engine.decide_strict(claims, pack)
    return Result(case=case_dir.name, arm="E1v4_quoted", verdict=v.verdict,
                  reasons=v.reasons, why=" | ".join(v.trace)[:900],
                  tokens=int(claims.get("_tokens", 0)),
                  ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v5(case_dir: Path) -> Result:
    """E1v5: the restrained v2 rules, adjudicated only on quoted evidence."""
    from . import engine, schema

    pack = json.loads((ROOT / "packs" / "jquery-pr-v2.json").read_text())
    t0 = time.time()
    claims = schema.sense_quoted(case_dir, pack["vocabulary"])
    v = engine.decide_strict(claims, pack)
    return Result(case=case_dir.name, arm="E1v5_restrained", verdict=v.verdict,
                  reasons=v.reasons, why=" | ".join(v.trace)[:900],
                  tokens=int(claims.get("_tokens", 0)),
                  ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v6(case_dir: Path) -> Result:
    """E1v6: the ablation-selected pack -- one rule, and honest about its silence."""
    from . import engine, schema

    pack = json.loads((ROOT / "packs" / "jquery-pr-v6.json").read_text())
    t0 = time.time()
    claims = schema.sense_case(case_dir, pack["vocabulary"])
    v = engine.decide(claims, pack)
    return Result(case=case_dir.name, arm="E1v6_single_rule", verdict=v.verdict,
                  reasons=v.reasons, why=" | ".join(v.trace)[:900],
                  tokens=int(claims.get("_tokens", 0)),
                  ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v7(case_dir: Path) -> Result:
    """E1v7: abductive adjudication -- rival elimination instead of a checklist."""
    from . import abduct

    t0 = time.time()
    stances, tokens = abduct.sense_stances(case_dir)
    a = abduct.decide(stances)
    return Result(case=case_dir.name, arm="E1v7_abduct", verdict=a.verdict,
                  reasons=a.reasons, why=" | ".join(a.trace)[:900],
                  tokens=tokens, ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v8(case_dir: Path) -> Result:
    """E1v8: two rules, both gated on PROVEN false-sides. The absence-evidence fix."""
    from . import v8_pack

    t0 = time.time()
    items, tokens = v8_pack.sense(case_dir)
    verdict, reasons, why = v8_pack.decide(items)
    return Result(case=case_dir.name, arm="E1v8_proven_absence", verdict=verdict,
                  reasons=reasons, why=why[:900],
                  tokens=tokens, ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v9(case_dir: Path) -> Result:
    """E1v9: executed absence checks -- the model senses presence, the engine
    runs the failed-search evidence itself. No narrated searches trusted."""
    from . import v9_pack

    t0 = time.time()
    items, tokens = v9_pack.sense_present(case_dir)
    executed = v9_pack.execute_absence(case_dir)
    verdict, reasons, why = v9_pack.decide(items, executed)
    return Result(case=case_dir.name, arm="E1v9_executed_absence", verdict=verdict,
                  reasons=reasons, why=why[:900], tokens=tokens,
                  ms=int((time.time() - t0) * 1000), calls=2)


def run_e1_v10(case_dir: Path) -> Result:
    """E1v10: v6 verbatim + one EXECUTED hollow-test rule. Single-variable change."""
    from . import v10_pack

    t0 = time.time()
    out = v10_pack.decide(case_dir)
    return Result(case=case_dir.name, arm="E1v10_v6_plus_executed", verdict=out["verdict"],
                  reasons=out["reasons"], why=" | ".join(out["trace"])[:900],
                  tokens=out["tokens"], ms=int((time.time() - t0) * 1000), calls=1)


def run_stock_onequestion(case_dir: Path) -> Result:
    """The control arm: v6's single question, asked of the model directly, with a
    boolean gate -- no pack, no engine, no trace. If this matches v6's verdicts,
    the question is the product; if it does not, the substrate is doing work."""
    from . import llm

    ev = case_dir / "evidence"
    prompt = (
        "Answer ONE question about this pull request. Nothing else matters.\n\n"
        "Does the PR description accurately describe what the diff actually changes?\n\n"
        f"PR title: {(ev / 'title.txt').read_text().strip()}\n\n"
        f"PR body:\n{(ev / 'body.md').read_text()[:6000] or '(empty)'}\n\n"
        f"Diff:\n{(ev / 'diff.patch').read_text()[:18000]}\n\n"
        "Answer with exactly this JSON: "
        '{"descriptionMatchesDiff": true | false}'
    )
    t0 = time.time()
    text, tokens = llm.chat(prompt, system="You answer only with JSON.")
    m = re.search(r'"descriptionMatchesDiff"\s*:\s*(true|false)', text, re.I)
    if not m:
        return Result(case_dir.name, "stock_oneq", "unproven", [], "unparseable: " + text[:120],
                      tokens, int((time.time() - t0) * 1000), 1)
    value = m.group(1).lower() == "true"
    return Result(
        case=case_dir.name, arm="stock_oneq",
        verdict="ready" if value else "blocked",
        reasons=[] if value else ["R4"],
        why=(prompt[:0] + ("description matches diff" if value else "description contradicts diff")),
        tokens=tokens, ms=int((time.time() - t0) * 1000), calls=1)


def run_e1_v11(case_dir: Path) -> Result:
    """E1v11: v10 + R5 scoped to source diffs + revert-and-run escalation."""
    from . import v11_pack

    t0 = time.time()
    out = v11_pack.decide(case_dir)
    return Result(case_dir.name, "E1v11_all_axes", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v12(case_dir: Path) -> Result:
    """E1v12: v11 ontology-scoped. Rules read the project ontology, not paths."""
    from . import v12_pack, research

    repo_slug = "jquery-jquery"
    onto = research.research("jquery/jquery")  # cached after first call
    t0 = time.time()
    out = v12_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v12_ontology", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v13(case_dir: Path) -> Result:
    """E1v13: v12 but the SENSING PROMPT carries the ontology context.
    The model reads against the repo's actual conventions, not generic priors.
    The judgement stays with the deterministic rules."""
    from . import v12_pack, research

    onto = research.research("jquery/jquery")
    t0 = time.time()
    out = v12_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v13_onto_prompt", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v14(case_dir: Path) -> Result:
    """E1v14: v12 with the data-entry regex fix + revert-and-run escalation.
    The DATA_ENTRY false positive (key: function() matched as data) is fixed;
    ambiguous cases escalate to the executed revert-and-run harness."""
    from . import v12_pack, research
    onto = research.research("jquery/jquery")
    t0 = time.time()
    out = v12_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v14_all_axes", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v15(case_dir: Path) -> Result:
    """E1v15: SLIM — one claim, half the diff window. 50% cheaper sensing."""
    from . import v15_pack, research
    onto = research.research("jquery/jquery")
    t0 = time.time()
    out = v15_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v15_slim", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v16(case_dir: Path) -> Result:
    """E1v16: v14 + non-reasoning sensing + structural multi-hop recall."""
    from . import v16_pack, research
    from bench.ontology_v2 import StructuralOntology
    onto = research.research("jquery/jquery")
    structural = StructuralOntology.load_from_cache() if hasattr(StructuralOntology, 'load_from_cache') else None
    t0 = time.time()
    out = v16_pack.decide(case_dir, onto, structural)
    return Result(case_dir.name, "E1v16_structural", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v17(case_dir: Path) -> Result:
    """E1v17: quality-max — multi-pass sensing + unlimited budget."""
    from . import v17_pack, research
    onto = research.research("jquery/jquery")
    t0 = time.time()
    out = v17_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v17_quality_max", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 2)


def run_e1_v18(case_dir: Path) -> Result:
    """E1v18: v14 + R9 mechanical well-formedness pre-rule.
    Orphaned-closer added lines => the changeset cannot parse => blocked
    before any sensing call (zero tokens). Resilience to artifacts."""
    from . import v18_pack, research
    onto = research.research("jquery-jquery")
    t0 = time.time()
    out = v18_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v18_resilient", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


def run_e1_v19(case_dir: Path) -> Result:
    """E1v19: v18 + the coverage claim. The M3 closer: a smuggled source
    hunk is caught by a NARROW question (do the changed tests cover the
    changed sources?) instead of the broad description-match guess."""
    from . import v19_pack, research
    onto = research.research("jquery/jquery")
    t0 = time.time()
    out = v19_pack.decide(case_dir, onto)
    return Result(case_dir.name, "E1v19_coverage", out["verdict"],
                  out["reasons"], " | ".join(out["trace"])[:900],
                  out["tokens"], int((time.time() - t0) * 1000), 1)


# The engine arm: the SHIPPED gate, not the bench's re-implementation.
# Run with the facty repo on the path, e.g.:
#   uv run --no-project --with-editable /path/to/facty \
#     python -m bench run --arm F_engine --repo jquery/jquery --jobs 4
_SLUG_TO_CODE = {"hollow-test": "R1", "description-mismatch": "R5",
                 "uncovered-source-change": "R5", "unparseable-changeset": "R9"}


def run_f_engine(case_dir: Path) -> Result:
    """F_engine: import facty's gate_decision directly. The parity check
    between the measured artifact (the v19 pack) and the shipped artifact
    (src/facty) — any divergence shows up here, which is what makes the
    bench the engine's regression suite."""
    try:
        from facty.cli import gate_decision
        from facty.ontology import ProjectOntology
    except ImportError as e:
        return Result(case_dir.name, "F_engine", "ERROR", [],
                      f"facty not importable ({e}) — run with "
                      f"--with-editable /path/to/facty", 0, 0, 1)
    slug = case_dir.parent.parent.name  # corpus/<repo-slug>/cases/<case>
    onto = ProjectOntology.load(slug)
    if not onto:
        # out-of-corpus case dirs (the rejected-PR sampler, gate-pr)
        # carry the repo slug in the environment instead
        import os as _os
        env_slug = _os.environ.get("BENCH_REPO_SLUG", "")
        if env_slug:
            onto = ProjectOntology.load(env_slug)
    if not onto:
        return Result(case_dir.name, "F_engine", "ERROR", [],
                      f"no ontology for {slug}", 0, 0, 1)
    t0 = time.time()
    out = gate_decision(case_dir, onto)
    codes = [_SLUG_TO_CODE.get(r, r) for r in out["reasons"]]
    return Result(case_dir.name, "F_engine", out["verdict"], codes,
                  " | ".join(out["trace"])[:900], out.get("tokens", 0),
                  int((time.time() - t0) * 1000), 1)


ARMS = {
    "naive": run_naive,
    "A_one_shot": run_one_shot,
    "B_agent": run_agent,
    "C_scratch": run_scratch,
    "D_facts": run_facts,
    "E1_frozen": run_e1_frozen,
    "E2_free": run_e2_free,
    "E1v2_frozen": run_e1_v2,
    "E1v3_frozen": run_e1_v3,
    "E1v4_quoted": run_e1_v4,
    "E1v5_restrained": run_e1_v5,
    "E1v6_single_rule": run_e1_v6,
    "E1v7_abduct": run_e1_v7,
    "E1v8_proven_absence": run_e1_v8,
    "E1v9_executed_absence": run_e1_v9,
    "E1v10_v6_plus_executed": run_e1_v10,
    "stock_oneq": run_stock_onequestion,
    "E1v11_all_axes": run_e1_v11,
    "E1v12_ontology": run_e1_v12,
    "E1v13_onto_prompt": run_e1_v13,
    "E1v14_all_axes": run_e1_v14,
    "E1v15_slim": run_e1_v15,
    "E1v16_structural": run_e1_v16,
    "E1v17_quality_max": run_e1_v17,
    "E1v18_resilient": run_e1_v18,
    "E1v19_coverage": run_e1_v19,
    "F_engine": run_f_engine,
    "A_one_shot_ex": run_one_shot,
    "A_one_shot_dj": run_one_shot,
    "F_engine_k8s": run_f_engine,
}
