# Ensembles & Routing — evaluation recipes

Code for an OpenMined Research Grant project (Ensembles & Routing, Winter 2026)
testing when paying for several models improves the quality–cost frontier, and
when routing to a single strong model is better.

Released under Apache 2.0, as the grant requires. This repository holds the
runnable recipes; results are published on the ScreamingFace leaderboard.

## What is here

| | |
|---|---|
| `week2_baselines.py` | Builds and runs the baselines: four single models and an ordinary synthesizer fusion, on `ifeval` and `frames_oracle`. Subcommands `check`, `pilot`, `full`, `submit`. |
| `submit_week2.py` | Publishes finished runs to the leaderboard. |
| `run_status.py` | Read-only progress for a run in flight. `sf.evaluate` prints nothing while it blocks. |
| `dump_catalogue.py` | Caches the gateway's model and benchmark catalogue locally. |
| `verify_runs.py` | Pre-submission checks on completed runs. |

## Running

Needs Python 3.12+ and the `screamingface` client:

```bash
pip install screamingface
```

Authentication is Cloudflare Access: the client prints a login URL and polls for
the result, with no localhost callback, so it works over SSH. The token lives
only in process memory, so each new process logs in again.

```bash
python week2_baselines.py check
```

`check` spends nothing — it confirms the gateway serves the configured routes
and both benchmark ids. Then `pilot --limit 5` measures real cost before
scaling, `full --benchmark all` produces publishable full runs, and submission
is a separate deliberate step:

```bash
SF_AUTHORS=you@example.edu python submit_week2.py --confirm
```

## Notes on the platform

- Candidates queue at full size rather than all running in parallel, so wall
  time is closer to the sum of candidate durations than to the longest one.
- A `cases=` run cannot be submitted and a `limit=` run carries a partial
  advisory; publishable artifacts are full runs.
- When a fusion is evaluated alongside its own members, the members' calls come
  from cache and the fusion's billed cost understates its standalone cost. Add
  `cache_saved_cost_usd` back before comparing.

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
