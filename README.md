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

## Results (83 held-out cases)

| arm | accuracy | precision | recall | over-block | reason hit | tok/case |
|---|---|---|---|---|---|---|
| Regex gate | 0.614 | 0.612 | 0.872 | 0.388 | 0.00 | 0 |
| Model: one pass | 0.723 | 0.687 | 0.979 | 0.313 | 0.05 | 2706 |
| Model: self-critique | 0.711 | 0.671 | 1.000 | 0.329 | 0.04 | 5537 |
| Model: scratchpad | 0.735 | 0.708 | 0.979 | 0.292 | 0.06 | 6198 |
| Model + fact sheet | 0.771 | 0.726 | 0.957 | 0.274 | 0.19 | 2809 |
| Model + sensed claims | 0.795 | 0.763 | 0.957 | 0.237 | 0.27 | 5556 |
| Facty: hand-written pack | 0.590 | 0.697 | 0.489 | 0.303 | 0.52 | 2767 |
| Facty: constructed pack | 0.831 | 0.971 | 0.723 | 0.029 | 0.43 | 2771 |
| Facty: corrected pack | 0.663 | 0.667 | 0.809 | 0.333 | 0.21 | 2866 |
| Facty: corrected pack + quoted evidence | 0.614 | 0.750 | 0.702 | 0.250 | 0.39 | 3169 |
| **Facty: one ablation-selected rule** | **0.843** | **1.000** | 0.723 | **0.000** | 0.44 | 2771 |

What the numbers say:

1. **The gate never cries wolf.** The best Facty pack blocks nothing that was
   labelled fine, at 1.000 precision, while every model arm blocks a quarter to a
   third of good PRs.
2. **It is also silent a lot.** It says nothing on 58% of cases and catches 0.72
   of bad ones. Precision without coverage is safe, not finished.
3. **Rule count is not the lever.** Three of the four rules in the constructed
   pack fired zero times; ablation over every single- and two-claim rule found
   nothing that improved on one rule. The vocabulary is the constraint.
4. **Agent scaffolding buys nothing.** Self-critique and scratchpad arms spend
   2–2.3x the tokens for no accuracy gain.
5. **Evidence gating fixes noisy packs, not restrained ones.** Adding a quote
   requirement lifted the corrected pack from 0.667 to 0.750 precision; on the
   constructed pack it changed nothing.

## Layout

```
bench/gh.py       GitHub access through the gh CLI (cached)
bench/corpus.py   evidence model, strata classification, naive baseline, funnel
bench/mutate.py   the three semantic mutation families
bench/freeze.py   case materialisation + answer key
bench/arms.py     one result schema, one runner per arm
bench/score.py    precision-constrained recall, agreement, costs
corpus/<repo>/    raw evidence, frozen cases, labels, strata
runs/<arm>/       results.jsonl
```

## Licence

Apache-2.0. PR data is fetched at runtime and cached locally; nothing is
redistributed.
