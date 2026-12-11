"""Publish the Week 2 baselines to the ScreamingFace leaderboard.

Submission is public. This script submits every candidate of both full runs,
printing the outcome of each; a failure on one does not abort the rest.

    python submit_week2.py            # dry run: print what would be submitted
    python submit_week2.py --confirm  # actually submit
"""

import os
import sys

import screamingface as sf

# The platform validates authors as email addresses and the public leaderboard
# shows only the local part. Kept out of the source so a public clone carries no
# address: set SF_AUTHORS="you@example.edu" (comma-separated for several).
AUTHORS = [a.strip() for a in os.environ.get("SF_AUTHORS", "").split(",") if a.strip()]

REPORTS = {
    "ifeval": "NsoEkYQRBUZmO81SmIw8X13SbDTFvFyI4rdPbplhHyzCWE9IF3vSylrj0Url4YBb",
    "frames_oracle": "30K2hfyaUBLV2SdetGZh7e75D2i14ekkDVWi7vCdl8szmxvn8dkV87IaoOvWwqMb",
}


def main():
    confirm = "--confirm" in sys.argv
    if not AUTHORS:
        print("set SF_AUTHORS to the email the leaderboard should credit, e.g.\n    SF_AUTHORS=you@example.edu python submit_week2.py --confirm")
        return 2
    print(f"authors: {AUTHORS}")
    print("MODE:", "SUBMITTING (public)" if confirm else "dry run")

    ok, failed = [], []
    for bench, report_id in REPORTS.items():
        print(f"\n=== {bench}  report {report_id[:16]}...")
        try:
            report = sf.reports.get(report_id)
        except Exception as exc:
            print(f"  cannot fetch report: {type(exc).__name__}: {exc}")
            failed.append((bench, "<report>", f"{type(exc).__name__}: {exc}"))
            continue

        doc = report.to_dict()
        for entry in doc.get("candidates", []):
            name = entry.get("name")
            score = entry.get("score")
            cap = entry.get("capture_status")
            print(f"  {str(name)[:36]:<38} score={score}  capture={cap}")
            if not confirm:
                continue
            try:
                cand = report.candidates[name]
                res = sf.leaderboards.submit(cand, authors=AUTHORS)
                sid = getattr(res, "id", None) or getattr(res, "score_id", None)
                url = getattr(res, "url", None)
                print(f"      -> submitted  id={sid}  {url or ''}")
                ok.append((bench, name, sid, url))
            except Exception as exc:
                print(f"      -> FAILED  {type(exc).__name__}: {exc}")
                failed.append((bench, name, f"{type(exc).__name__}: {exc}"))

    if confirm:
        print(f"\nsubmitted {len(ok)}, failed {len(failed)}")
        for bench, name, sid, url in ok:
            print(f"  ok   {bench:<15}{str(name)[:34]:<36}{sid}  {url or ''}")
        for bench, name, err in failed:
            print(f"  FAIL {bench:<15}{str(name)[:34]:<36}{err}")
    else:
        print("\nDry run only. Re-run with --confirm to publish.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
