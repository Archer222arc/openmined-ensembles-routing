"""Dump everything the gateway serves to a local file, in one login.

The Cloudflare Access token lives only in process memory, so every new process
needs another login. This pulls the full model and benchmark catalogue once so
the rest of the analysis can happen offline.

    python dump_catalogue.py
"""

import json
import pathlib

import screamingface as sf

OUT = pathlib.Path(__file__).parent / "runs" / "catalogue.json"


def as_dict(obj):
    for attr in ("to_dict", "model_dump", "_asdict"):
        if hasattr(obj, attr):
            try:
                return getattr(obj, attr)()
            except Exception:
                pass
    out = {}
    for k in dir(obj):
        if k.startswith("_"):
            continue
        try:
            v = getattr(obj, k)
        except Exception:
            continue
        if callable(v):
            continue
        out[k] = v if isinstance(v, (str, int, float, bool, type(None))) else repr(v)
    return out


def main():
    models = sf.models.list()
    benchmarks = sf.benchmarks.list()
    print(f"{len(models)} models, {len(benchmarks)} benchmarks")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "models": [as_dict(m) for m in models],
        "benchmarks": [as_dict(b) for b in benchmarks],
    }, indent=1, default=str))
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
