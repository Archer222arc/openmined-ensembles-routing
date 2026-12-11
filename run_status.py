"""Read-only status probe for in-flight runs. No spend, no effect on a live run.

The client prints no progress while sf.evaluate blocks, so this asks the engine
instead. Needs its own Cloudflare Access login (the token is per process).

    python run_status.py
"""

import screamingface as sf


def main():
    runs = sf.runs.list(limit=10)
    if not runs:
        print("no runs visible")
        return 0
    for r in runs:
        fin = r.finished_at or "-"
        print(f"\n{r.id}  [{r.state}]  {r.benchmark}")
        print(f"  created {r.created_at}   finished {fin}"
              f"   detached={r.detached}  stopped_by={r.stopped_by}")
        total = 0
        for c in r.candidates:
            cost = float(c.cost_usd or 0)
            total += cost
            err = f"  ERROR {c.error_code}" if c.error_code else ""
            print(f"    {str(c.name)[:40]:<42}{str(c.state):<12}${cost:>8.4f}{err}")
        print(f"    {'run total':<42}{'':<12}${total:>8.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
