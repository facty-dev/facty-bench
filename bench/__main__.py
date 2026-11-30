"""CLI: collect evidence, measure the funnel, freeze cases, run arms, score."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import arms, corpus, freeze, score

ROOT = Path(__file__).resolve().parent.parent


def cmd_funnel(args: argparse.Namespace) -> int:
    res = corpus.funnel(args.repo, args.limit, args.since)
    print(json.dumps({k: v for k, v in res.items() if k != "numbers"}, indent=2))
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    out = ROOT / "corpus" / args.repo.replace("/", "-") / "raw"
    for f in sorted(out.glob("*.json"))[: args.limit]:
        ev = corpus.Evidence(**json.loads(f.read_text()))
        est = corpus.naive_estimate(ev)
        print(
            f"#{ev.number:<6} {corpus.classify(ev):<14} naive={est['verdict']:<8}"
            f"{','.join(est['reasons']):<8} src={int(ev.src_changed)} test={int(ev.test_touched)}"
            f" api={int(ev.adds_public_api)}  {ev.title[:48]}"
        )
    return 0


def cmd_freeze(args: argparse.Namespace) -> int:
    print(json.dumps(freeze.freeze(args.repo), indent=2))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    from concurrent.futures import ThreadPoolExecutor

    root = ROOT / "corpus" / args.repo.replace("/", "-") / "cases"
    case_dirs = sorted(d for d in root.iterdir() if d.is_dir())
    if args.grep:
        case_dirs = [d for d in case_dirs if args.grep in d.name]
    if args.limit:
        case_dirs = case_dirs[: args.limit]
    outdir = ROOT / "runs" / args.arm
    outdir.mkdir(parents=True, exist_ok=True)
    outfile = outdir / "results.jsonl"
    runner = arms.ARMS[args.arm]

    def one(d):
        try:
            return runner(d)
        except Exception as exc:  # a single bad case must never end the run
            print(f"fail {d.name}: {exc}", file=sys.stderr)
            return None

    done = 0
    with outfile.open("a") as fh, ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for res in pool.map(one, case_dirs):
            if res is None:
                continue
            fh.write(res.to_json() + "\n")
            fh.flush()
            done += 1
            print(f"{res.case:<24} {res.verdict:<9} {','.join(res.reasons)}  {res.ms}ms")
    print(f"\n{done} results -> {outfile}")
    return 0


def cmd_rejected(args: argparse.Namespace) -> int:
    from . import rejected as rejected_mod
    print(json.dumps(rejected_mod.measure(args.repo, args.limit), indent=1))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    slug = args.repo.replace("/", "-")
    labels = json.loads((ROOT / "corpus" / slug / "labels.json").read_text())
    strata = json.loads((ROOT / "corpus" / slug / "strata.json").read_text())
    rows = score.load(ROOT / "runs" / args.arm / "results.jsonl")
    print(json.dumps(score.summary(rows, labels, strata), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bench")
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("funnel", help="sample merged PRs and measure baseline resolvability")
    f.add_argument("--repo", default="jquery/jquery")
    f.add_argument("--since", default="2022-11-25")
    f.add_argument("--limit", type=int, default=400)
    f.set_defaults(fn=cmd_funnel)

    s = sub.add_parser("show", help="print frozen candidates with their classification")
    s.add_argument("--repo", default="jquery/jquery")
    s.add_argument("--limit", type=int, default=40)
    s.set_defaults(fn=cmd_show)

    z = sub.add_parser("freeze", help="materialise cases and the answer key")
    z.add_argument("--repo", default="jquery/jquery")
    z.set_defaults(fn=cmd_freeze)

    r = sub.add_parser("run", help="run one arm over the frozen cases")
    r.add_argument("--arm", default="naive", choices=sorted(arms.ARMS))
    r.add_argument("--repo", default="jquery/jquery")
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--grep", default="", help="substring filter on case id")
    r.add_argument("--jobs", type=int, default=4)
    r.set_defaults(fn=cmd_run)

    rej = sub.add_parser("rejected", help="belt-and-suspenders: do maintainer-rejected PRs get blocked?")
    rej.add_argument("--repo", default="jquery/jquery")
    rej.add_argument("--limit", type=int, default=20)
    rej.set_defaults(fn=cmd_rejected)

    q = sub.add_parser("report", help="score one arm's results")
    q.add_argument("--arm", default="naive")
    q.add_argument("--repo", default="jquery/jquery")
    q.set_defaults(fn=cmd_report)

    t = sub.add_parser("table", help="comparison table across every arm that has results")
    t.add_argument("--repo", default="jquery/jquery")
    t.set_defaults(fn=cmd_table)

    args = p.parse_args(argv)
    return args.fn(args)


def cmd_table(args: argparse.Namespace) -> int:
    from . import table

    slug = args.repo.replace("/", "-")
    print(table.build(slug))
    print()
    print(table.per_family(slug))
    return 0


if __name__ == "__main__":
    sys.exit(main())
