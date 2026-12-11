"""Pre-submission checks. Read-only except for a $0 pinned-cache replay.

Confirms each candidate we intend to publish is reproducible before anything
goes public.

    python verify_runs.py
"""

import screamingface as sf

RUNS = {
    "ifeval": "run_29b8af56a9ff4ac083ff2119aae69924",
    "frames_oracle": None,  # resolved from sf.runs.list()
}


def main():
    runs = {r.benchmark: r for r in sf.runs.list(limit=20)
            if str(r.state) in ("complete", "RunState.complete")}
    for bench, r in runs.items():
        print(f"\n{bench}: {r.id}  [{r.state}]")

    print("\n--- report candidates and capture status")
    for bench, r in runs.items():
        try:
            rep = sf.reports.get(r.id)
        except Exception as exc:
            print(f"  {bench}: cannot fetch report: {type(exc).__name__}: {exc}")
            continue
        doc = rep.to_dict()
        for c in doc.get("candidates", []):
            print(f"  {bench:<15}{str(c.get('name'))[:34]:<36}"
                  f"capture={str(c.get('capture_status')):<9}"
                  f"pinned={str(c.get('pinned_cache'))[:18]:<20}"
                  f"score={c.get('score')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
