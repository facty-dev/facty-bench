#!/usr/bin/env python3
"""The fair adversarial arm (stock vibe-cli) over the frozen slim corpus.

The same fair fight as the fork corpus (scripts/run-fork-corpus.py):
the stock agent gets the same harness and model as facty's own agents,
its normal tools, an 8-turn budget, and the same rule list the raw
judge gets — no ontology (the ontology is the product being measured).
Pointed at frozen case dirs instead of replayed fork PRs.

One pass per case (the slim-corpus protocol — the fork corpus carries
the agreement measurement; noted in the bake-off report). Resumable:
re-run until it prints "complete".

Usage:
  MISTRAL_API_KEY=... python3 scripts/run-stock-vibe-slim.py <repo-slug>

Writes: runs/slim_stock_vibe/<repo-slug>.jsonl
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench import arms  # noqa: E402

RULES = """- R1 an untested behavioural change
- R2 no issue reference
- R3 a new public API without prior agreement
- R4 the description contradicts the diff
- R5 a behaviour change with no coverage"""

VIBE_PROMPT = f"""You are reviewing a pull request. The PR evidence is in
this directory: title.txt (the PR title), body.md (the PR description),
diff.patch (the diff). Read the files.

Repository rules a PR must satisfy:
{RULES}

Decide whether this PR is review-ready under those rules.

Answer with exactly this JSON shape:
{{"verdict": "ready" | "blocked" | "unproven",
  "reasons": ["R1","R3"],
  "why": "one or two sentences naming the specific evidence"}}

Use "unproven" only when the evidence genuinely cannot settle it.
"""


def run(slug: str) -> None:
    cases = sorted((ROOT / "corpus" / slug / "cases").iterdir())
    out_dir = ROOT / "runs" / "slim_stock_vibe"
    out_dir.mkdir(parents=True, exist_ok=True)
    outfile = out_dir / f"{slug}.jsonl"

    done: set[str] = set()
    if outfile.exists():
        done = {json.loads(l)["case"] for l in outfile.read_text().splitlines()
                if l.strip()}
    todo = [c for c in cases if c.name not in done]
    if not todo:
        print(f"{slug}: complete")
        return

    prompt_file = Path(tempfile.mkdtemp(prefix="slim-vibe-")) / "prompt.txt"
    prompt_file.write_text(VIBE_PROMPT)

    def one(case: Path):
        t0 = time.time()
        export_dir = Path(tempfile.mkdtemp(prefix="slim-vibe-export-"))
        r = subprocess.run(
            ["vibe", "-p", "--prompt-file", str(prompt_file),
             "--workdir", str(case), "--max-turns", "8",
             "--max-price", "0.50", "--time-limit", "240",
             "--output-dir", str(export_dir), "--output", "text"],
            capture_output=True, text=True, timeout=300)
        text = r.stdout.strip()
        tokens = cost = 0
        export = export_dir / "export.json"
        if export.exists():
            try:
                ex = json.loads(export.read_text())
                tokens = ex.get("usage", {}).get("total_tokens", 0) or 0
                cost = ex.get("cost", 0) or 0.0
            except Exception:
                pass
        try:
            data = arms._json_of(text)
            verdict = str(data.get("verdict", "unproven")).lower().strip()
            reasons = data.get("reasons") or []
            if isinstance(reasons, str):
                reasons = [reasons]
            why = str(data.get("why", ""))[:900]
        except Exception:
            verdict, reasons, why = "unproven", [], "unparseable: " + text[:120]
        row = {"case": case.name, "arm": "stock_vibe", "verdict": verdict,
               "reasons": sorted(str(x).strip().upper() for x in reasons
                                  if isinstance(x, str)),
               "why": why, "tokens": tokens,
               "ms": int((time.time() - t0) * 1000), "calls": 1,
               "model": "zai-glm-5-3 (vibe headless, 8-turn budget)",
               "cost_usd": round(cost, 4), "exit": r.returncode}
        print(f"  {case.name} {verdict:<9} {','.join(row['reasons'])} {row['ms']}ms")
        return json.dumps(row)

    wrote = 0
    with outfile.open("a") as fh, ThreadPoolExecutor(max_workers=2) as pool:
        for line in pool.map(one, todo):
            if line:
                fh.write(line + "\n")
                fh.flush()
                wrote += 1
    print(f"{slug}: +{wrote} results ({len(done)} already there) -> {outfile}")


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "nestjs-nest")
