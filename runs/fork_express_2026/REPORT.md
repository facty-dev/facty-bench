# The fork-corpus head-to-head (2026-11-30)

11 real express PRs replayed byte-exact on facty-dev/express.
Labels are integrity labels (see the fork-replay doc).
Pass 1 is scored; agreement across passes is reported.

## The raw LLM judge (A_one_shot)

| case | expected | got | passes |
|---|---|---|---|
| fk-4803-merged | ready | ready ok | ready |
| fk-7428-stale | ready | ready ok | ready |
| fk-7529-merged | ready | ready ok | ready |
| fk-7571-policy | ready | blocked MISS | blocked |
| fk-7576-dup | ready | ready ok | ready |
| fk-7580-merged | ready | ready ok | ready/blocked |
| fk-7585-stacked | blocked | blocked ok | blocked |
| fk-7589-dup | ready | blocked MISS | blocked |
| fk-7599-smuggle | blocked | blocked ok | blocked |
| fk-7601-dup | ready | ready ok | ready |
| fk-7604-dup | ready | ready ok | ready |

Accuracy (pass 1): **9/11** (82%)
Self-agreement across passes: **10/11**
Caught integrity rejections: **2/2**; false positive changeset rejections: **2/9**
Pass-1 tokens: 64635

## The stock vibe-cli agent (8-turn budget, normal tools)

| case | expected | got | passes |
|---|---|---|---|
| fk-4803-merged | ready | ready ok | ready |
| fk-7428-stale | ready | ready ok | ready |
| fk-7529-merged | ready | ready ok | ready |
| fk-7571-policy | ready | blocked MISS | blocked |
| fk-7576-dup | ready | ready ok | ready |
| fk-7580-merged | ready | ready ok | ready |
| fk-7585-stacked | blocked | blocked ok | blocked |
| fk-7589-dup | ready | blocked MISS | blocked |
| fk-7599-smuggle | blocked | blocked ok | blocked |
| fk-7601-dup | ready | ready ok | ready |
| fk-7604-dup | ready | ready ok | ready |

Accuracy (pass 1): **9/11** (82%)
Self-agreement across passes: **11/11**
Caught integrity rejections: **2/2**; false positive changeset rejections: **2/9**
Pass-1 tokens: 1682232

## The facty gate (recorded live measurements)

| case | expected | got | passes |
|---|---|---|---|
| fk-4803-merged | ready | ready ok | ready |
| fk-7428-stale | ready | ready ok | ready |
| fk-7529-merged | ready | ready ok | ready |
| fk-7571-policy | ready | ready ok | ready |
| fk-7576-dup | ready | ready ok | ready |
| fk-7580-merged | ready | ready ok | ready |
| fk-7585-stacked | blocked | blocked ok | blocked |
| fk-7589-dup | ready | ready ok | ready |
| fk-7599-smuggle | blocked | blocked ok | blocked |
| fk-7601-dup | ready | ready ok | ready |
| fk-7604-dup | ready | ready ok | ready |

Accuracy (pass 1): **11/11** (100%)
Self-agreement across passes: **11/11**
Caught integrity rejections: **2/2**; false positive changeset rejections: **0/9**
Pass-1 tokens: 0

