"""Week 2 deliverable: solo and flat-fusion baselines on IFEval and FRAMES.

Due Wednesday 2026-12-16. The proposal promises, by week 2, "solo and flat-fusion
baselines as reproducible recipes".

Run order:
    python week2_baselines.py check                 # no spend: catalogue + benchmark ids
    python week2_baselines.py pilot --limit 5       # tiny paid run, measures real cost
    python week2_baselines.py full --benchmark ifeval
    python week2_baselines.py full --benchmark frames_oracle
    python week2_baselines.py submit runs/<file>.json   # deliberate, separate step

NOTE: written against the screamingface 0.1.20 README, not yet executed against the
real SDK. Run `check` first; it is free and will surface any API drift.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import pathlib
import sys

import screamingface as sf

# --- The pool (see docs/model_pool.md) -------------------------------------
# Pinned builds, never floating ~...-latest aliases: the proposal promises
# pinned endpoints.

PROPOSER = "deepseek/deepseek-v4.1-flash-1017"
MEMBERS = [
    PROPOSER,
    "qwen/qwen3.8-flash",
    "anthropic/claude-haiku-5.5",
    "openai/gpt-6-luna",
]
SYNTHESIZER = "anthropic/claude-haiku-5.5"

ROUTES = [f"openrouter/{m}" for m in MEMBERS]
SYNTH_ROUTE = f"openrouter/{SYNTHESIZER}"

BENCHMARKS = ["ifeval", "frames_oracle"]
RUNS = pathlib.Path(__file__).parent / "runs"


def build_candidates():
    """Four bare solos plus one flat fusion.

    The solos are deliberately bare sf.Model(...) with no prompt or params: the
    benchmark then fixes the prompts and parameters, which is the configuration
    the hosted response cache is most likely to already hold, so these runs may
    cost far less than list price.
    """
    solos = [sf.Model(route, name=route.split("/", 1)[1]) for route in ROUTES]
    fusion = sf.Fanout(
        [sf.Model(r) for r in ROUTES[:3]], name="flat-fusion-3",
    ) >> sf.Synthesize(SYNTH_ROUTE)
    return solos + [fusion]


def cmd_check(_args):
    """No spend. Confirm the gateway actually serves these routes and benchmarks."""
    available = {m.id for m in sf.models.list()}
    print(f"gateway serves {len(available)} models\n")
    missing = [r for r in ROUTES + [SYNTH_ROUTE] if r not in available]
    for route in dict.fromkeys(ROUTES + [SYNTH_ROUTE]):
        print(f"  {'ok  ' if route in available else 'MISSING'}  {route}")

    ids = {b.id for b in sf.benchmarks.list()}
    print()
    for b in BENCHMARKS:
        print(f"  {'ok  ' if b in ids else 'MISSING'}  benchmark {b}")

    if missing:
        print("\nSome routes are not served. Pick replacements from the catalogue")
        print("before spending anything; see docs/model_pool.md.")
        return 1
    print("\nAll routes and benchmarks available.")
    return 0


def _run(benchmark: str, limit: int | None, tag: str):
    candidates = build_candidates()
    print(f"evaluating {len(candidates)} candidates on {benchmark}"
          f"{f' (limit={limit})' if limit else ' (FULL)'}")

    # capture=True stores a pinned cache so the published run can be replayed at
    # $0 and independently reproduced -- the grant requires reproducible recipes.
    report = sf.evaluate(
        candidates,
        benchmark=benchmark,
        capture=True,
        **({"limit": limit} if limit else {}),
    )

    RUNS.mkdir(exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = RUNS / f"{tag}-{benchmark}-{stamp}.json"
    report.export(path)

    # report.candidates supports [i] and ["name"] but is not iterable, so read
    # the serialised form, which is also what gets written to disk.
    doc = report.to_dict()
    print(f"\n{'candidate':<44}{'score':>8}{'cost':>10}{'cached':>8}")
    for c in doc.get("candidates", []):
        cost = float((c.get("usage") or {}).get("cost_usd") or 0)
        print(f"{str(c.get('name'))[:43]:<44}{str(c.get('score')):>8}"
              f"{cost:>10.4f}{str(c.get('cache_hits')):>8}")

    total = float((doc.get("usage") or {}).get("cost_usd") or 0) or None
    if total is not None:
        print(f"\ntotal this run: ${total:.2f}")
        if limit:
            per_case = total / limit
            for bench, n in (("ifeval", 541), ("frames_oracle", 822)):
                if bench == benchmark:
                    print(f"extrapolated full {bench} ({n} cases): "
                          f"${per_case * n:.2f}")
    print(f"saved: {path}")
    return report


def cmd_pilot(args):
    """Small paid run on both benchmarks to measure real cost before scaling.

    The proposal promises "a pilot would establish per-run costs before scaling".
    """
    for benchmark in BENCHMARKS:
        _run(benchmark, args.limit, "pilot")
        print("-" * 70)
    return 0


def cmd_full(args):
    # Each process needs its own Cloudflare Access login, so "all" runs both
    # benchmarks under one token rather than making the user approve twice.
    targets = BENCHMARKS if args.benchmark == "all" else [args.benchmark]
    for benchmark in targets:
        _run(benchmark, None, "full")
        print("-" * 70)
    print("\nNot submitted. Review the report, then run:")
    print(f"  python {pathlib.Path(__file__).name} submit runs/<file>.json")
    return 0


def cmd_submit(args):
    """Deliberate, separate step: publishing is public and hard to walk back."""
    print(f"Submission is a public, published action. Report: {args.report}")
    print("This script does not submit automatically on purpose.")
    print("\nIn a notebook, after re-running or reopening the report:")
    print('    sf.leaderboards.submit(report.candidates["flat-fusion-3"],')
    print('                           authors=["<your-email>"])')
    print("\nSubmit each solo the same way. A run made with limit= or cases=")
    print("is not publishable as a full result.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="no-spend catalogue and benchmark check")

    pilot = sub.add_parser("pilot", help="small paid run to measure cost")
    pilot.add_argument("--limit", type=int, default=5)

    full = sub.add_parser("full", help="full publishable run")
    full.add_argument("--benchmark", required=True,
                      choices=BENCHMARKS + ["all"])

    submit = sub.add_parser("submit", help="how to publish a finished run")
    submit.add_argument("report")

    args = p.parse_args()
    return {"check": cmd_check, "pilot": cmd_pilot,
            "full": cmd_full, "submit": cmd_submit}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
