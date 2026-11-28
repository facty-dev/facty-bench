# facty-bench

A head-to-head benchmark for decision gates: **agent + context window** versus
**agent + symbolic belief state + deterministic adjudicator**.

Runs offline against public PR data. Opens no PRs, posts no comments, and is
not affiliated with the projects it samples.

## Status

v0 — corpus, harness, baseline and one LLM arm are live. See
[DESIGN.md](DESIGN.md) for the protocol and the pre-registered decision rules.

## Quickstart

```bash
# requires: gh (authenticated), uv, python 3.12+
uv run --no-project python -m bench funnel --repo jquery/jquery --since 2022-11-25
uv run --no-project python -m bench show --limit 30
uv run --no-project python -m bench freeze
uv run --no-project python -m bench run --arm naive
uv run --no-project python -m bench report --arm naive
```

## What the funnel measures

`funnel` samples merged PRs, classifies each by *construction*, and reports how
many a dumb regex gate can already resolve. That number is the difficulty
budget: cases a shell script decides teach you nothing about reasoning.

First run on `jquery/jquery` (355 merged PRs, 48 months):

```
P-clean     58     src + tests, no new public surface
P-exempt   192     no src change (docs / build / release)
P-disputed  29     src changed, no test — needs adjudication
skip        76     tests-only
```

## Results (three-repo corpus, GLM 5.3, November 2026)

The current champion is **v19**: v14 + R9 (a mechanical well-formedness
pre-rule) + per-file coverage claims with the rule doing the AND + the
fixed hollow-test signature. After the corpus was made mechanically
honest (see "Label hygiene" below):

| arm | repo | n | accuracy | precision | recall | over-block | tok/case |
|---|---|---|---|---|---|---|---|
| Stock one-shot LLM judge | jQuery holdout | 61 | 0.852 | 0.727 | 1.000 | 0.273 | 7,507 |
| **Facty v19** | jQuery holdout | 61 | **1.000** | **1.000** | **1.000** | **0.000** | 5,479 |
| **Facty v19** | Express | 30 | **1.000** | **1.000** | — | **0** | — |
| **Facty v19** | Django | 30 | **1.000** | **1.000** | — | **0** | — |

82/82 across every labeled case: hollow tests 2/2, untested behaviour
15/15, claim-vs-diff 15/15, clean merges 30/30, exempt 20/20.

### What actually mattered (each step measured)

1. **R9, the mechanical pre-rule**: a diff whose added lines orphan
   closers cannot parse — blocked deterministically, zero sensing tokens.
2. **Per-file coverage claims, rule-side AND**: the broad
   description-matches-diff question let smuggled hunks pass (the
   description honestly describes the original changes). One narrow
   question per changed source file — "accounted for" = exercised by the
   changed tests OR part of the described change — with the deterministic
   rule doing the AND. The model cannot rationalize an aggregate it is
   not asked to compute.
3. **The hollow signature counts comments**: a cleanly hollowed test adds
   nothing but comments; requiring substantive lines let clean hollow
   mutants pass silently.
4. **Not everything is askable**: whitespace/comment-only hunks are
   excluded mechanically; per-file hunk budgets keep the change under
   judgment visible in the prompt.

### Label hygiene is part of the benchmark

The first-generation mutant corpus was 39/108 mechanically broken: 18/18
hollow-test mutants failed `node --check` (the line-level assertion
stripper orphaned closers), 20/20 untested-behaviour mutants failed
`git apply` (a fixed synthetic hunk that matched no base). The families
were regenerated (`bench/regen.py`) and machine-checked; cases whose
construction failed are excluded with the reason recorded in
`expected.json`. A measured gate is only as honest as its ground truth.

### Rejected (all measured negative)

Ontology in the sensing prompt (-13% recall — the model reads priors as
permission), more rules, agent scaffolding, narrated absence, slim
sensing (-20% recall), non-reasoning sensing models, multi-pass sensing
(perfect recall but over-blocks like stock).
