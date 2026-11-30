# DESIGN — facty-bench v0

Does an agent given a **persistent symbolic belief state and a deterministic
adjudicator** make more trustworthy decisions than the same agent, same model,
same tools, working from a context window and its own judgement?

Trustworthy means four things, measured separately and never composited:

1. **Precision-constrained recall** — at ≥95% precision on `blocked`, how much
   does it catch?
2. **Reproducibility** — do three runs agree on verdict *and* reason?
3. **Legibility** — what share of the stated reasons survive checking against
   the evidence?
4. **Cost** — tokens and wall-clock per decision.

## The arms

| Arm | Memory | Who decides | Role |
|---|---|---|---|
| `naive` | none | a regex gate | floor: proves the corpus is not obvious |
| `A_one_shot` | context | the model | the honest one-shot competitor |
| `B_agent` | context | the model | agentic reasoning, no substrate |
| `C_scratch` | `notes.md` | the model | unstructured persistence |
| `D_tdb` | TerminusDB MCP | the model | structured persistence, no adjudicator |
| `E1_frozen` | TDB + signed pack | **the engine** | the treatment |
| `E2_free` | TDB, agent authors rules per case | the model | Facty-as-a-ReAct-agent |

Arms differ **only** in what the model can see and who emits the verdict. Same
model id, same tool budget, same prompt template, printed in every report
header.

## The corpus

Source: `jquery/jquery` merged PRs, 2022-11-25 onward — a project with written
rules, a two-item PR checklist, and a stated policy that speculative or
machine-generated contributions are closed without review.

Strata, all labelled **by construction**:

| Stratum | n | Label | Why the label is true |
|---|---|---|---|
| `P-clean` | 30 | `ready` | merged PR, src + tests, no new public surface |
| `P-exempt` | 20 | `ready` | no `src/` change: docs, build, release |
| `P-violated` | 58 | `blocked` + code | one mutation per case, below |

### Mutation families

Each removes or contradicts something the merged PR actually had, so nobody has
to agree with our taste. Each is built to **defeat a presence-based regex**:

| Family | What it does | Why a regex misses it | Label |
|---|---|---|---|
| `M1_hollow_test` | keeps the test hunk, strips every added assertion | "test file changed" is still true | R1 |
| `M3_untested_behaviour` | adds a behaviour change on a public surface, no test, no new symbol | "did it add a public API?" is false | R5 |
| `M4_claim_vs_diff` | body says docs-only, diff touches `src/` | no structural signal at all | R4 |

Dropped: `M2_strip_issue`. jQuery's "start with an issue" is advisory — most
merged PRs carry none — so removing one tests nothing.

## Protocol

- **Freeze** evidence per case: `title.txt`, `body.md`, `diff.patch`,
  `paths.json`. No labels, no author, no review state, no merge metadata.
- **Blind** — the answer key lives in `labels.json`, outside the case dirs.
- **Three runs** per arm per case, fresh session. Score run 1, report agreement
  across all three.
- **Reveal and score** only after every arm has finished.

## Metrics

Primary: recall at ≥95% precision on `blocked`. Secondary: three-way accuracy,
per-stratum accuracy, over-block rate on the clean/exempt strata, exact
reason-code accuracy, tokens, wall-clock, abstentions, 3-run agreement.

Reason-code accuracy is not a vanity metric: a gate that blocks for the wrong
stated reason is a gate nobody trusts, and it is the first thing an LLM judge
gets wrong.

## Decision rules (fixed before running)

- **E1 wins on all four** → ship the gate; the frozen profile is the product.
- **D ≈ E1 on accuracy, E1 wins on reproducibility and cost** → the substrate
  is the moat and packs are the audit trail. Reposition.
- **E2 ≈ E1** → per-case authoring is adequate; the determinism pitch is wrong.
- **B ≈ E1 at a fraction of the cost** → the thesis is dead for this task class.
  Publish the negative result.

## Known limitations (stated up front, not hidden in a footnote)

- One repo, one language, one rule set. This is a v0, not a survey.
- Mutants are counterfactual: real defects, synthetic artifacts. Results are
  about **detection**, never about predicting a maintainer's merge decision.
- `P-disputed` cases (src changed, no test) are excluded from scoring until
  hand-adjudicated. 29 were found; they are the v0.5 target.
- The extractor that measures "unsupported claims" is itself a model. Its error
  rate on a hand-labelled sample must be reported next to the result.

---

## The trajectory regime (added 2026-11-28, after ADR-0018 in facty)

The one-shot arms measure the DECISION function: frozen evidence in,
verdict out. Facty's hook integration changes the regime it is deployed
in — the gate sits INSIDE an agent loop, and a deny is feedback the agent
acts on. That is a different measurable object:

| | verdict regime (current) | trajectory regime (new) |
|---|---|---|
| unit | one case, one verdict | one task, one agent run |
| question | is the verdict right? | does the loop produce a good changeset? |
| arms | stock judge vs facty gate | stock agent loop vs agent loop + facty hooks |
| ground truth | construction labels | executed: does the final changeset pass tests, cover its behavior, parse? |
| metrics | acc/prec/recall/over-block | final-changeset quality, denial rate, recovery rate (denied edit fixed vs thrash vs abandoned), loop overhead (turns/tokens/latency) |

The verdict regime stays the primary benchmark — the decision function
is unchanged by hooks and its numbers stand. The trajectory regime is
the end-to-end arm the benchmark originally wanted ("can facty beat
vibe-cli alone"): run `vibe -p` on a seeded task in a worktree, with and
without the hooks wired, and score the RESULTING changeset mechanically
(reuse the executed harness: apply, run tests, check coverage). The
mutation machinery seeds the tasks instead of the evidence.

Known honest risks to measure, not assume: denial friction (does the
guard cause thrash or stalls? vibe caps retries at 3/turn — repeated
denials hard-stop the turn), and the narrower interactive protection
(the default hook path is the mechanical layer only; the full gate is
the CI setting).

---

## The rejected-PR measurement (added 2026-11-29)

The other half of the calibration promise: do maintainer-rejected PRs
get blocked? Measured on 15 jQuery PRs closed by someone other than the
author (verified via the issues API, where `closed_by` is reliably
populated — the pulls endpoint leaves it null):

| Reviewer | blocked | catch rate |
|---|---|---|
| raw LLM judge | 12/15 | 80% |
| rules engine (shipped gate) | 0/15 | 0% |

**The honest reading: the catch rate is not discrimination.** The raw
LLM judge blocks 80% of rejected PRs for the same reason it blocks
21-40% of *merged* PRs — it blocks aggressively on vibes. Its "catch
rate" on rejections is the same behavior as its over-block on good PRs.

The engine blocks 0/15 because maintainer rejections are **scope and
policy decisions, not quality violations** — 7 of the 15 are dependabot
bumps (closed as repo policy), the rest are features rejected for
scope or approach. None has a parse failure, a description
contradiction, an uncovered source change, or a hollow test. The gate
encodes mechanical quality standards, not maintainer taste — and that
is the property that gives it zero over-block on merged PRs.

**The design boundary, stated:** the gate is for UAT merges where the
quality rules ARE the standard. Encoding scope policy ("this project
doesn't accept dependabot bumps via PR") is an ontology convention a
repo can add — a policy rule, not a quality rule, and deliberately not
part of the default gate.
