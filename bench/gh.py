"""GitHub access through the `gh` CLI — authenticated, cached, stdlib only."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "gh"


def _key(parts: tuple[str, ...]) -> str:
    return hashlib.sha256("\x00".join(parts).encode()).hexdigest()[:24]


def _run(args: list[str]) -> str:
    cp = subprocess.run(args, capture_output=True, text=True, check=False)
    if cp.returncode != 0:
        raise RuntimeError(f"{' '.join(args[:4])} failed: {cp.stderr.strip()[:400]}")
    return cp.stdout


def api(path: str, jq: str | None = None, paginate: bool = False, accept: str | None = None) -> str:
    args = ["gh", "api", path]
    if paginate:
        args.append("--paginate")
    if accept:
        args += ["-H", f"Accept: {accept}"]
    if jq:
        args += ["--jq", jq]
    return _run(args)


def get_json(path: str) -> dict:
    """Cached JSON GET."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(("json", path)) + ".json")
    if f.exists():
        return json.loads(f.read_text())
    out = api(path, jq=".")
    data = json.loads(out) if out.strip() else {}
    f.write_text(json.dumps(data))
    return data


def get_text(path: str, accept: str) -> str:
    """Cached raw GET (used for PR diffs)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(("text", path, accept)) + ".txt")
    if f.exists():
        return f.read_text()
    out = api(path, accept=accept)
    f.write_text(out)
    return out


def search_merged(repo: str, since: str, per_page: int = 100, max_pages: int = 5) -> list[int]:
    q = f"repo:{repo} is:pr is:merged merged:>={since}"
    numbers: list[int] = []
    for page in range(1, max_pages + 1):
        args = [
            "gh", "api", "-X", "GET", "search/issues",
            "-f", f"q={q}",
            "-f", f"per_page={per_page}",
            "-f", f"page={page}",
            "-f", "sort=updated",
            "-f", "order=desc",
            "--jq", "[.items[].number]",
        ]
        batch = json.loads(_run(args))
        numbers.extend(batch)
        if len(batch) < per_page:
            break
    return numbers
