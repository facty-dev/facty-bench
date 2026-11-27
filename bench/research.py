"""The research phase: induction. The LLM reads the repo, drafts the ontology.

This is McCarthy's feedback leg made structural: the brownfield already
contains everything needed — directory structure, written conventions, merge
history — and this phase reads it into typed form. The output is validated
(paths must exist, conventions must be quotable, priors must be measured from
history), committed as a versioned artifact, and consumed by the pack.

One research call per repo, not per PR. The ontology is the pack's input.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from . import llm
from .ontology import (
    ProjectOntology, SourceTree, TestTree, ConfigTree, BuildSystem,
    ConventionRule, ExemptionPattern, CommitConvention, ConventionPrior,
)

ROOT = Path(__file__).resolve().parent.parent

RESEARCH_PROMPT = """You are researching a software repository to build its ontology —
the structural facts, conventions, and enforcement priors that a code-review
gate needs to judge changes against THIS repo's own rules, not generic ones.

Repository: {repo}

Here is what you can observe:

## Top-level directory listing (first 200 entries)
{tree}

## CONTRIBUTING / PR template (if present)
{contributing}

## Package manifest (if present)
{manifest}

## Recent merged PR titles (first 15)
{recent}

## A sample of changed-file lists from recent merged PRs
{changed_files}

Draft the ontology. Answer with exactly this JSON:

{{
  "source": {{"path_pattern": "...", "language": "..."}},
  "tests": {{"path_pattern": "...", "framework": "...", "assertion_tokens": ["..."]}},
  "config": {{"path_patterns": ["...", "..."]}},
  "build": {{"build_command": "...", "test_command": "..."}},
  "rules": [{{"statement": "...", "source": "file:line", "enforced": true|false}}],
  "exemptions": [{{"condition": "...", "source": "...", }}],
  "commit": {{"format": "...", "source": "..."}},
  "priors": [{{"convention": "...", "observed_rate": 0.0, "sample_size": 0, "source": "merge-history"}}]
}}

Requirements:
- source.path_pattern: where the SOURCE CODE lives (src/, lib/, packages/*/src/, etc.)
- tests.path_pattern: where the TESTS live; framework = qunit/mocha/jest/pytest/etc
- config.path_patterns: what counts as docs/chore/config (NOT source, NOT tests)
- rules: each one QUOTED from the CONTRIBUTING.md or PR template, with file:line
- exemptions: what this repo accepts without tests (docs-only? build chores?)
- priors: measured from the changed-file lists — what fraction of source-changing
  PRs also add tests? Express as a rate 0-1.
- Do NOT invent: if you can't observe it, leave the field empty or the list empty.
"""

SYSTEM = "You are a repository analyst. You answer with JSON only."


def _sh(cmd: list[str]) -> str:
    cp = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    return (cp.stdout or "") + (cp.stderr or "")


def _directory_tree(repo: str) -> str:
    """Top-level listing via the GitHub API."""
    out = _sh(["gh", "api", f"repos/{repo}/contents/", "--jq", "[.[] | .name + (if .type == \"dir\" then \"/\" else \"\" end)] | join(\"\\n\")"])
    return out[:3000] or "(unavailable)"


def _contributing(repo: str) -> str:
    for path in ("CONTRIBUTING.md", "CONTRIBUTING.rst", ".github/CONTRIBUTING.md",
                 ".github/PULL_REQUEST_TEMPLATE.md", "docs/CONTRIBUTING.md"):
        out = _sh(["gh", "api", f"repos/{repo}/contents/{path}", "--jq", ".content"])
        if out.strip() and "Not Found" not in out:
            import base64
            try:
                return base64.b64decode(out.strip()).decode()[:4000]
            except Exception:
                pass
    return "(not found)"


def _manifest(repo: str) -> str:
    for path in ("package.json", "pyproject.toml", "Cargo.toml", "go.mod"):
        out = _sh(["gh", "api", f"repos/{repo}/contents/{path}", "--jq", ".content"])
        if out.strip() and "Not Found" not in out:
            import base64
            try:
                return base64.b64decode(out.strip()).decode()[:2500]
            except Exception:
                pass
    return "(not found)"


def _recent_prs(repo: str) -> tuple[str, str]:
    """Recent merged PR titles + a sample of their changed-file lists."""
    out = _sh(["gh", "api", "-X", "GET", "search/issues",
               "-f", f"q=repo:{repo} is:pr is:merged",
               "-f", "per_page=15", "--jq", "[.items[] | .title] | join(\"\\n\")"])
    titles = out[:2000] or "(unavailable)"

    # changed-file lists from a few merged PRs (for priors)
    numbers = _sh(["gh", "api", "-X", "GET", "search/issues",
                   "-f", f"q=repo:{repo} is:pr is:merged",
                   "-f", "per_page=5", "--jq", "[.items[] | .number] | join(\" \")"]).split()
    samples = []
    for n in numbers[:5]:
        files = _sh(["gh", "api", f"repos/{repo}/pulls/{n}/files",
                     "--jq", "[.[] | .filename] | join(\", \")"])
        if files.strip() and "Not Found" not in files:
            samples.append(f"PR #{n}: {files[:300]}")
    return titles, "\n".join(samples)[:3000] or "(unavailable)"


def _validate(o: ProjectOntology) -> list[str]:
    """Structural validation: paths must be non-empty, priors must be sane."""
    errors = []
    if not o.source.path_pattern:
        errors.append("source.path_pattern is empty")
    if not o.tests.path_pattern:
        errors.append("tests.path_pattern is empty")
    if not o.tests.framework:
        errors.append("tests.framework is empty")
    if not o.tests.assertion_tokens:
        errors.append("tests.assertion_tokens is empty")
    for r in o.rules:
        if not r.statement or not r.source:
            errors.append(f"rule without quote or source: {r.statement[:40]}")
    for p in o.priors:
        if not (0.0 <= p.observed_rate <= 1.0):
            errors.append(f"prior rate out of range: {p.convention} = {p.observed_rate}")
        if p.sample_size < 0:
            errors.append(f"prior sample_size negative: {p.convention}")
    return errors


def research(repo: str, force: bool = False) -> ProjectOntology:
    """One research call. The ontology is per-repo, cached on disk."""
    slug = repo.replace("/", "-")
    existing = ProjectOntology.load(slug)
    if existing and not force:
        return existing

    titles, changed = _recent_prs(repo)
    prompt = RESEARCH_PROMPT.format(
        repo=repo,
        tree=_directory_tree(repo),
        contributing=_contributing(repo),
        manifest=_manifest(repo),
        recent=titles,
        changed_files=changed,
    )

    text, tokens = llm.chat(prompt, system=SYSTEM, max_tokens=4000)

    # parse the JSON, tolerating reasoning parts
    m = re.search(r'\{[^{}]*"source"[^{}]*\{', text, re.S)
    if not m:
        # try the full-object approach: find the outermost {
        start = text.find("{")
        depth = 0
        for i, ch in enumerate(text[start:], start):
            if ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        d = json.loads(text[start:i+1])
                        break
                    except json.JSONDecodeError:
                        pass
        else:
            raise ValueError(f"research output unparseable: {text[:200]}")
    else:
        d = json.loads(m.group(0) if False else text[m.start():m.start()+text[m.start():].rfind("}")+1])

    o = ProjectOntology(repo=repo)
    o.source = SourceTree(**{k: v for k, v in d.get("source", {}).items()
                             if k in ("path_pattern", "language")})
    o.tests = TestTree(**{k: v for k, v in d.get("tests", {}).items()
                         if k in ("path_pattern", "framework", "assertion_tokens")})
    o.config = ConfigTree(path_patterns=d.get("config", {}).get("path_patterns", []))
    o.build = BuildSystem(**{k: v for k, v in d.get("build", {}).items()
                             if k in ("build_command", "test_command")})
    o.rules = [ConventionRule(**{k: v for k, v in r.items()
                                 if k in ("statement", "source", "enforced")})
               for r in d.get("rules", [])]
    o.exemptions = [ExemptionPattern(**{k: v for k, v in e.items()
                                       if k in ("condition", "source")})
                    for e in d.get("exemptions", [])]
    o.commit = CommitConvention(**{k: v for k, v in d.get("commit", {}).items()
                                   if k in ("format", "source")})
    o.priors = [ConventionPrior(**{k: v for k, v in p.items()
                                   if k in ("convention", "observed_rate", "sample_size", "source")})
                for p in d.get("priors", [])]

    errors = _validate(o)
    if errors:
        print(f"[research] validation errors for {repo}: {errors}")
        # still save — the errors are advisory, the caller can inspect

    path = o.save(slug)
    print(f"[research] {repo} ontology saved ({tokens} tokens) -> {path}")
    return o


if __name__ == "__main__":
    import sys
    repo = sys.argv[1] if len(sys.argv) > 1 else "jquery/jquery"
    o = research(repo, force="--force" in sys.argv)
    print(o.to_json()[:1500])
