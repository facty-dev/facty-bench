# facty-bench

**When an AI reviews a pull request, can you trust its verdict?**

This benchmark measures two ways to build an automatic code reviewer —
one that answers *merge* or *block* for a real PR — against ground truth
that no human annotator and no model ever voted on.

| | How it works |
|---|---|
| **A raw LLM judge** | The model reads the PR (title, description, diff) and answers alone. This is how most "AI code review" products work today. |
| **The same LLM + a rules engine** ([facty](https://github.com/facty-dev/facty)) | The model only *reads* — it turns the PR into typed yes/no facts. Plain, boring, deterministic code decides merge or block, and names the rule that fired. |

Same model in both reviewers (GLM 5.3). The only difference is the
scaffolding — so the numbers measure the architecture, not the model.

*(The tables below were measured with `zai-glm-5-3` and keep that id. New
runs default to `deepseek-v4-1-flash-1017` with `reasoning_effort: max`, per
the PO directive of 2026-12-09.)*

## The headline (November 2026)

On held-out pull requests from three real repositories:

| Reviewer | Repo | Language | n | Correct | Wrong blocks | Missed problems |
|---|---|---|---|---|---|---|
| Raw LLM judge | jQuery | JavaScript | 61 | 85% | 21% of its blocks | 0% |
| Raw LLM judge | Express | JavaScript | 30 | 53% | 58% of its blocks | 0% |
| Raw LLM judge | Django | Python | 30 | 80% | 38% of its blocks | 0% |
| Raw LLM judge | Kubernetes | Go | 69 | 81% | 41% of its blocks | 0% |
| **Facty — LLM reads, rules decide** | jQuery | JavaScript | 61 | **100%** | **0** | **0%** |
| | Express | JavaScript | 30 | **100%** | **0** | **0%** |
| | Django | Python | 30 | **100%** | **0** | **0%** |
| | Kubernetes | Go | 70 | **100%** | **0** | **0%** |

Four repositories, three languages, 191 labeled cases — every one correct.
The raw LLM judge over-blocks 21-58% of its blocks on the same cases,
which is the behavior the GitHub community thread says makes
maintainers uninstall AI reviewers.

The rules-based reviewer caught every problem PR in the test set while
blocking zero good PRs — and cost ~27% fewer tokens than the raw LLM.
The raw LLM judge catches problems mostly by blocking aggressively, which
means developers stop trusting it and uninstall it. Every run, prompt,
and result row is in this repo.

The benchmarked decision is concrete: **should this pull request
merge?** The value of deciding it mechanically is unsupervised merging —
at least into UAT environments, where review volume is relentless,
decisions are hardest, and scarce human attention is spent on exactly
the checks a machine can be *proven* to make — and where the
alternative, a human rubber-stamping an LLM's confident prose, is the
**reverse centaur** failure mode (the machine decides, the human serves
the illusion of oversight). A deterministic verdict with a
plain-language trace either gets audited properly or delegates to
something replayable — never to vibes.

## Why believe the ground truth

Most benchmarks pay people to label examples, then argue about the
labels. This one refuses both:

1. **Good PRs are the repo's own merge history.** The maintainers
   decided; we only recorded it.
2. **Bad PRs are built by breaking real merged PRs.** We take a merged
   PR and remove or contradict something it actually contained — strip
   the assertions out of its tests (the test now guards nothing), or
   append an untested change to its source. If the mutation removed
   something the merge contained, "block" is true *by construction*.
3. **The labels are machine-checked.** Every case must apply to the repo
   at its base commit and parse (`git apply` + `node --check` / the
   language parser). Cases that fail are excluded with the reason
   recorded — 39 of the first 108 were, and the families were rebuilt
   (`bench/regen.py`).

## What actually mattered (each step measured)

1. **Mechanical checks before the LLM sees anything.** A diff whose
   added lines orphan closers cannot parse — block it deterministically,
   spend zero tokens, never ask the model.
2. **Ask narrow questions; do the aggregation in code.** One question
   per changed source file ("is this change covered by the tests in this
   diff, or part of what the description says it does?"), and the rule
   ANDs the answers. An aggregate question lets the model rationalize
   over a smuggled change — measured, twice.
3. **The repo's own structure seeds the rules, never the prompt.**
   Injecting it into the prompt cost 13% recall — the model reads priors
   as permission.
4. **Not everything is worth asking about.** Whitespace-only changes are
   excluded mechanically before any question is asked.

## What's still missing (the honest transferability roadmap)

The corpus today is jQuery (JS, browser library, QUnit), Express (JS,
server framework), and Django (Python, web framework, pytest). To round
out the claim that this transfers to *any* repository:

1. **The hard mutant families beyond one repo.** Hollow-test and
   untested-behaviour cases exist only on jQuery today; Express and
   Django carry the easier claim-vs-diff family plus merge-history
   cases. Porting the mutation builders to pytest (`self.assertEqual`)
   and mocha (`expect()`) semantics is the highest-value addition.
2. **A statically-typed repository** (TypeScript-first: types carry
   semantics the gate currently has to infer; vitest/jest is a different
   assertion culture). Cheapest new repo — the mechanical checker already
   reads TS.
3. **A third language family** (Go or Rust — table-driven tests, doc
   tests, another lexer to prove the syntax checker generalizes).
4. **A non-web domain** (a data or systems library) and, eventually, a
   monorepo — the ontology's path patterns at a different scale.

## Reproduce it

The codebase calls each reviewer configuration an **arm** (clinical-trial
shorthand for one group in a comparison — the flag is `--arm`). Two matter
to a reader: the raw LLM judge and the rules engine.

```bash
# requires: gh (authenticated), uv, python 3.12+
uv run --no-project python -m bench funnel --repo jquery/jquery --since 2022-11-25
uv run --no-project python -m bench show --limit 30
uv run --no-project python -m bench freeze
uv run --no-project python -m bench run --arm A_one_shot     # reviewer: the raw LLM judge
uv run --no-project python -m bench run --arm E1v19_coverage # reviewer: the rules engine
uv run --no-project python -m bench report --arm E1v19_coverage
```

Every reviewer configuration's prompts, packs, and result rows (with
their model ids) are in `runs/`. If a reader cannot re-run it, it is a claim, not a benchmark.
See [DESIGN.md](DESIGN.md) for the protocol, the pre-registered decision
rules, and the trajectory regime; [NOTICE](NOTICE) for the sampled
projects and the no-contact guarantees.

## What the funnel measures

`funnel` samples merged PRs, classifies each by *construction*, and
reports how many a dumb regex gate can already resolve — the difficulty
budget: cases a shell script decides teach you nothing about reasoning.

```
P-clean     58     src + tests, no new public surface
P-exempt   192     no src change (docs / build / release)
P-disputed  29     src changed, no test — needs adjudication
skip        76     tests-only
```

## The Rust harness (cleanroom port)

`rust/` is the Rust port of this harness (`bench-rs`). It runs the system
under test as a subprocess — `facty-rs gate <case> --ontology <file>
--mechanical-only` — and scores the same metrics: accuracy and confusion,
blocked precision/recall with the over-block rate, reason-name accuracy.

```bash
cd rust && cargo build --release
./target/release/bench-rs run --repo expressjs-express --arm gate \
  --facty-rs ../../facty/rust/target/release/facty --mechanical \
  --out runs/rs-mechanical-express.jsonl
./target/release/bench-rs score --repo expressjs-express \
  --results runs/rs-mechanical-express.jsonl
```

Mechanical mode (`--mechanical`) is the keyless rung: it measures the
deterministic layer alone (R9, the exemption, R1) and abstains elsewhere.

The full arm replays the sensed claims from the facty cache
(`--cache ../../facty/.cache/sensing`), so it decides with no model call.
First head-to-head on express (30 cases, same labels, adversary's own model
`zai-glm-5-3`):

| Arm | Correct | False blocks | Catch | Reason exact | Avg ms | Tokens |
|---|---|---|---|---|---|---|
| **F_rs (full gate, replayed)** | **30/30** | **0** | 10/10 | **10/10** | **13** | 0 (≤2 narrow calls live) |
| A_one_shot (naive judge) | 16/30 | 14 (over-block 0.583) | 10/10 | 3/10 | 45,212 | 203,094 |

One mapping fix is in this harness: the gate's `description-mismatch` slug is
R4 in the rule vocabulary (the Python arm's map said R5). The model adversary
arms still run through the Python harness; their recorded rows are scored
here on the same cases until the Rust adversary arms land.


## The author arm (planned): blind initialization, same harness

The product bar is cold start: install, point at your repo, no pre-written
ruleset. The author arm measures that directly. `bench-rs` gains an arm that
bootstraps a pack for a repo it has never seen — sense the repo (tree, tests,
config, CONTRIBUTING, history) into an ontology, seed rules from the quoted
conventions, build the corpus from the repo's merged PRs plus
construction-true mutants, and run `facty-rs author loop` until the engine
accepts (zero false rejections).

The fair adversary is the same model with the same corpus access and standard
tools, given the same per-case budget — no symbolic layer, no replayable
verdict. Scored on the same cases and axes as the gate arms, with one extra
pair of numbers reported separately:

- **bootstrap cost** — calls and tokens to build the pack (paid once per repo)
- **steady-state cost** — calls per case afterwards (the gate: at most two
  narrow claims; the adversary: one large call on every case, every time)

The distinguishing axis is not only accuracy but repeatability: a replayed
gate verdict is byte-identical without a model call, while the adversary's
answers vary run to run. That is the claim the author arm exists to test,
not assert.

## Blind cold start, measured (2026-12-09)

Target: a fresh clone of express (`43fca52`), no ontology file anywhere.
The Rust harness induces the ontology from the tree (`{lib/**,index.js}`,
`test/**` — zero model calls), senses live in Rust at
`deepseek-v4-1-flash-1017` (max thinking), and the naive adversary is the
same harness's `one_shot` arm on the same model and corpus:

| Arm (Rust) | Correct | False blocks | Over-block | Reason exact | Tokens | Avg ms |
|---|---|---|---|---|---|---|
| **F_rs blind** (induced ontology, 34 narrow calls) | **29/30** | **1** | **0.091** | **10/10** | narrow calls; replay 0 | 5,227* |
| F_rs + evidence ladder (quote → corroborate) | 29/30 | 1 | 0.091 | 10/10 | 1.17 calls/case | 19 (replay) |
| A_one_shot (naive judge, 1 turn) | 15/30 | 15 | 0.600 | 2/10 | 151,779 | 20,398 |
| B_agent (up to 8 turns, settles naturally) | 16/30 | 14 | 0.583 | 2/10 | 291,206 | 38,072 |

*one case needed a 64k reasoning-budget retry (155 s); the rest replay from
the committed cache in tens of milliseconds.

The fair-turn arm gets the same per-case budget as the gate's sensing (up to
eight review passes, stopping when the answer settles). It settled in 2–3
turns on every case — the extra turns added cost, not accuracy.

The evidence ladder makes a block quote the description and survive a second
corroboration call. It shrinks the unverifiable class; the one remaining
false block is a confident wrong quote that corroborated, which is the
human-review lane.

The single false block is a sensed R4 on a merged PR — a model-read error,
which is why claims are cached and verdicts replay rather than trusted. And
sensing is not byte-stable across calls: ex-2237 flipped from blocked (4k
budget) to ready (64k retry) on the same prompt. The cache is what makes a
verdict reproducible; the model remains the sensor, never the judge.

Reproduce: `bench-rs run --repo expressjs-express --arm gate --facty-rs
<path> --ontology <induced> --cache <dir> --live --jobs 4` and
`bench-rs run --repo expressjs-express --arm one_shot --jobs 4`.


## Second blind target: nestjs/nest (2026-12-09)

Fresh clone (41d2d06), no ontology file. Induction is repo-agnostic now
(path-aware globs + filename-shape inference): `packages/**` source,
`{integration,packages}/**/*.ts` tests (fixed on 2026-12-10, see below), jest
assertion tokens. Blind + live is the default (`--repo-dir`, `--replay` to
force cache-only). This was the first run:

| Arm (Rust, deepseek max) | Correct | False blocks | Over-block | Catch | Reason exact | Tokens | Avg ms |
|---|---|---|---|---|---|---|---|
| **F_rs blind** (induced) | **57/68 (0.838)** | **1** | **0.067** | 14/24 | 12/14 | narrow; replay 0 | 19* |
| A_one_shot | 30/67 (0.448) | 37 | 0.607 | 24/24 | 0/24 | 490,602 | 28,916 |

*one case needed a 64k reasoning-budget retry; the rest replay from cache.

The gate wins accuracy, false blocks, reason naming and cost. It loses catch
rate on the ten `M3` smuggled-source mutants — the known sensing-leniency gap
from the earlier bake-off; the naive judge catches them only by blocking 37 of
43 good changesets.

**The targeted coverage question did not work** (`runs/rs-blind-nest-v2.jsonl`).
Asking "does the description say this file's change is part of the PR?" per
uncovered file, with a quote required on yes, left catch unchanged at 14/24
(the model answered `described: true` anyway), raised sensing calls per case
from 1.22 to 1.79, and added one false block (ne-17667). Reverted. The next
candidate is mechanical (source changed, no changed test, path absent from the
description) and must be calibrated on merged PRs before it can block.

## The structural rule closes the catch gap (2026-12-10)

`runs/rs-blind-nest-v5.jsonl`. The
smuggled file is `src/ajax.js` in a repo whose code lives under `packages/**`:
a code file no known tree can place. Induction now also records the repo's side
trees (samples, tools, fixtures) in `Ontology.other`, and test patterns are
anchored on test naming shapes (`**/*.spec.ts`) and test directories instead of
a common filename suffix — the old suffix guess produced
`{integration,packages}/**/*.ts`, which matched library source as well. The gate
check is `unexplained-file`; a description that names the file withdraws it.

| Arm (Rust, deepseek max) | Correct | False blocks | Over-block | Catch | Reason exact | Calls/case |
|---|---|---|---|---|---|---|
| **F_rs blind v5** | **68/69 (0.986)** | **1** | **0.040** | **24/24** | 23/24 | 1.62 |
| A_one_shot | 30/67 (0.448) | 37 | 0.607 | 24/24 | 0/24 | — |

**Token cost, measured (`runs/rs-blind-express-tokens.jsonl`).** The gate reports
what it pays now, so the cost column is comparable: express, 30 blind cases,
253,096 tokens (8.4k per case, median 2.3k) over 44 calls; the one-shot judge
used 151,779 (5.1k per case). Facty spends more tokens for far fewer false
blocks, and a replay from the pinned cache is zero. Induction costs nothing.

A note on the `calls` column: the gate now counts **paid** model calls only, so
a replay from a pinned cache reports 0. The rows above were produced before
that correction and counted claims evaluated (on a cold cache the two numbers
are close; on a warm one they are not). Verdicts, false blocks and catch rates
are unaffected.

`facty-rs calibrate` measures the rule without any model call: 12/12 `M3`
caught, 0 flags on the 30 clean and 15 exempt cases. On express (source
`{lib/**,index.js}`, tests `test/**`) it flags nothing, and the express arm
scores the same 29/30 it scored before the change. The one remaining false
block here is ne-17667, a sensed description-mismatch claim, not the new rule.
