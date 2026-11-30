# Publishing facty-bench

Three gates before this goes public. The push itself is a manual step — do not
publish from an agent session.

## 1. Results gate

Publish only when every arm has run the full corpus and `runs/` is complete.
A benchmark with three of seven arms measured is a blog post, not a benchmark.

```bash
for a in naive A_one_shot B_agent C_scratch D_facts E1_frozen E2_free; do
  printf "%-12s %s\n" "$a" "$(wc -l < runs/$a/results.jsonl 2>/dev/null || echo 0)"
done
```

## 2. Provenance gate

- `LICENSE` — Apache-2.0, copied verbatim from the main facty repo.
- `pyproject.toml` — `license = "Apache-2.0"`, `license-files = ["LICENSE"]`.
- Every result row carries its `model` id, so a reader can tell which model
  produced the numbers.
- Prompts and packs are in-repo. If a reader cannot re-run it, it is a claim,
  not a benchmark.

## 3. Ethics gate

- No PRs opened against any sampled project; no comments posted; no bot accounts.
- Evidence is fetched at runtime and cached locally. **Do not commit
  `corpus/*/raw/`** — it contains PR bodies and diffs authored by other people.
  Commit the frozen cases only if their licence permits redistribution; safer is
  to commit the *builders* and let readers regenerate.
- `jquery/jquery` is MIT-licensed; its PR text is public but authorship is not
  ours. A `NOTICE` naming the sampled project and the sampling window is the
  minimum courtesy.

## 4. The push

```bash
cd facty-bench
git init -b main
git add -A
git -c user.name="..." -c user.email="..." commit -m "feat: facty-bench v0 — corpus, harness, baseline arms"
gh repo create facty-dev/facty-bench --public \
  --description "A head-to-head benchmark for decision gates: agents with and without a symbolic belief state" \
  --license apache-2.0
git remote add origin git@github.com:facty-dev/facty-bench.git
git push -u origin main
gh repo edit facty-dev/facty-bench --add-topic benchmark,neurosymbolic,code-review,agents,determinism
```

Run it by hand, and only after the results gate passes.


## 5. Published

2026-11-29 — published to facty-dev/facty-bench (public, Apache-2.0,
branch `ontology-layer` pushed as `main`) with the PO's explicit
authorization from the agent session. Gates at publication: results
(every arm measured through v19, the measured-perfect gate), provenance
(LICENSE + pyproject + model ids on every row), ethics (NOTICE,
no-contact). The frozen corpus is committed with per-case attribution;
regeneration remains `python -m bench funnel && python -m bench freeze`.
