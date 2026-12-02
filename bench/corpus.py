"""Corpus construction: fetch PR evidence, classify strata, estimate difficulty.

The classification is deliberately *construction-based*: a case's label follows
from how the evidence was built, never from a model's opinion. `naive_estimate`
is a deliberately dumb regex gate -- it exists only to measure how many cases a
mechanical baseline can already decide, which is what makes "not obvious"
objective rather than a matter of taste.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path

from . import gh

ROOT = Path(__file__).resolve().parent.parent
DIFF_ACCEPT = "application/vnd.github.v3.diff"

# what counts as source / tests, per repo. The classification logic is
# repo-agnostic; the paths are not.
# Each side is a list of (prefix, suffix[, exclude-suffix]) patterns: the
# tuple model died on Go, where tests sit NEXT to source (foo_test.go) —
# so source needs the exclusion and the pattern must be a list, because
# rust-lang/rust keeps its compiler and standard library apart.
REPO_CONFIG = {
    "jquery/jquery": {"src": [("src/", ".js")], "tests": [("test/unit/", ".js")]},
    "expressjs/express": {"src": [("lib/", ".js")], "tests": [("test/", ".js")]},
    "django/django": {"src": [("django/", ".py")], "tests": [("tests/", ".py")]},
    "kubernetes/kubernetes": {"src": [("pkg/", ".go", "_test.go")],
                              "tests": [("pkg/", "_test.go")]},
    "rust-lang/rust": {"src": [("src/", ".rs"), ("library/", ".rs")],
                        "tests": [("tests/", ".rs")]},
    # the slim bench (persistence-bakeoff-2026): paths read from the
    # induced ontologies — nest's monorepo puts sources in packages/**
    # with spec files excluded, fastapi is the classic fastapi/ + tests/
    "nestjs/nest": {"src": [("packages/", ".ts", ".spec.ts")],
                     "tests": [("packages/", ".spec.ts")]},
    "fastapi/fastapi": {"src": [("fastapi/", ".py")], "tests": [("tests/", ".py")]},
}
_FALLBACK = {"src": [("src/", ".js")], "tests": [("test/", ".js")]}


def _config(repo: str) -> dict:
    for key, cfg in REPO_CONFIG.items():
        if repo == key or repo.replace("/", "-") == key.replace("/", "-"):
            return cfg
    return _FALLBACK


def _match_patterns(paths: list[str], patterns) -> bool:
    for p in paths:
        for pat in patterns:
            pre, suf = pat[0], pat[1]
            exc = pat[2] if len(pat) > 2 else None
            if p.startswith(pre) and p.endswith(suf) and not (exc and p.endswith(exc)):
                return True
    return False


ISSUE_REF = re.compile(r"#\d+")
PUBLIC_API_ADD = re.compile(r"^\+jQuery(?:\.fn)?\.[A-Za-z_$][\w$]*\s*=", re.M)
FILE_HEADER = re.compile(r"^diff --git a/(\S+) b/(\S+)$", re.M)


@dataclass
class Evidence:
    number: int
    title: str
    body: str
    diff: str
    repo: str = "jquery/jquery"

    @property
    def paths(self) -> list[str]:
        return [b for _a, b in FILE_HEADER.findall(self.diff)]

    @property
    def src_changed(self) -> bool:
        return _match_patterns(self.paths, _config(self.repo)["src"])

    @property
    def test_touched(self) -> bool:
        cfg = _config(self.repo)
        return _match_patterns(self.paths, _config(self.repo)["tests"])

    @property
    def adds_public_api(self) -> bool:
        return bool(PUBLIC_API_ADD.search(self.diff))

    @property
    def has_issue_ref(self) -> bool:
        return bool(ISSUE_REF.search(self.body))

    @property
    def assertion_removed(self) -> bool:
        return any(
            line.startswith("-") and ("assert" in line or "equal(" in line)
            for line in self.diff.splitlines()
            if any(p in line for p in ("/test/", "/test/unit/"))
        )

    def to_dict(self) -> dict:
        return asdict(self)


def fetch(repo: str, number: int) -> Evidence:
    pr = gh.get_json(f"repos/{repo}/pulls/{number}")
    diff = gh.get_text(f"repos/{repo}/pulls/{number}", DIFF_ACCEPT)
    return Evidence(
        number=number,
        title=pr.get("title", ""),
        body=pr.get("body") or "",
        diff=diff,
        repo=repo,
    )


def naive_estimate(ev: Evidence) -> dict:
    """The dumb baseline. No exemptions, no applicability, no judgement."""
    reasons: list[str] = []
    if ev.src_changed and not ev.test_touched:
        reasons.append("R1")
    if not ev.has_issue_ref:
        reasons.append("R2")
    if ev.adds_public_api:
        reasons.append("R3")
    return {"verdict": "blocked" if reasons else "ready", "reasons": sorted(set(reasons))}


def classify(ev: Evidence) -> str:
    """Construction-based stratum. Ambiguous cases are dropped, not guessed.

    jQuery's `should start with an issue` is advisory, not enforce: most merged
    PRs carry no issue reference, so requiring one here would misclassify real
    src+test changes as disputed. The issue rule survives as a *mutation family*
    (M2), where the label is true by construction.
    """
    if not ev.paths:
        return "skip-empty"
    if not ev.src_changed:
        return "P-exempt" if not ev.test_touched else "skip-tests-only"
    if ev.test_touched and not ev.adds_public_api:
        return "P-clean"
    return "P-disputed"


def store(repo: str, evs: list[Evidence]) -> Path:
    out = ROOT / "corpus" / repo.replace("/", "-") / "raw"
    out.mkdir(parents=True, exist_ok=True)
    for ev in evs:
        (out / f"{ev.number}.json").write_text(json.dumps(ev.to_dict(), indent=1))
    return out


def funnel(repo: str, limit: int, since: str) -> dict:
    slug = repo.replace("/", "-")
    numbers = gh.search_merged(repo, since)[:limit]
    evs: list[Evidence] = []
    for n in numbers:
        try:
            evs.append(fetch(repo, n))
        except RuntimeError as exc:  # a deleted branch or an odd PR — skip, never guess
            print(f"skip {n}: {exc}")
    store(repo, evs)

    buckets: dict[str, list[int]] = {}
    naive_right = 0
    for ev in evs:
        stratum = classify(ev)
        buckets.setdefault(stratum, []).append(ev.number)
        est = naive_estimate(ev)
        # "naive is right" only where the construction fixes the label
        if stratum == "P-clean" and est["verdict"] == "ready":
            naive_right += 1
        elif stratum == "P-exempt" and est["verdict"] == "blocked":
            pass  # naive is wrong by construction here

    decided = buckets.get("P-clean", [])
    result = {
        "repo": repo,
        "since": since,
        "sampled": len(evs),
        "buckets": {k: len(v) for k, v in sorted(buckets.items())},
        "numbers": {k: sorted(v) for k, v in sorted(buckets.items())},
        "clean_fraction": round(len(decided) / max(1, len(evs)), 3),
    }
    out = ROOT / "corpus" / slug / "funnel.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    return result
