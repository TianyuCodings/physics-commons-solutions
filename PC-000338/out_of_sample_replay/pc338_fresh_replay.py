#!/usr/bin/env python3
"""PC-338 out-of-sample check: replay fresh, never-used launches with the package's own replay.py.

Pools: master seed 33820261204 (the package's) with pool ids FRESH (not 0/1/2 of the package, not 100-106 used
by our agent; #880 used another master seed). Each launch at both registered resolutions, same solver,
same step-halving rule. Results go to <workdir>/<pool>_<resolution>_<id>.json like replay.py writes them.

Usage: pc338_fresh_replay.py <verifier_copy_dir> <workdir> [--launches 40] [--workers 6]
       pc338_fresh_replay.py <verifier_copy_dir> <workdir> --assemble <out.json>   (benchmark.json layout,
       fresh pools stored under the names test_a / test_b so the unmodified check.py scores them)
"""
import argparse, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

FRESH = {"fresh_a": 338001, "fresh_b": 338002}
VER = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(VER))
import replay  # noqa: E402  (the package's replay.py, unmodified)

replay.POOLS.update(FRESH)   # runs at import in every worker process too


def job(args):
    return replay.simulate(args)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("verifier")
    ap.add_argument("workdir", type=Path)
    ap.add_argument("--launches", type=int, default=40)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--assemble", type=Path)
    a = ap.parse_args()
    a.workdir.mkdir(parents=True, exist_ok=True)
    if a.assemble:
        pools = {}
        for name, pool in (("test_a", "fresh_a"), ("test_b", "fresh_b")):
            pools[name] = {}
            for res in ("standard", "refined"):
                n, per_unit = replay.DISCRETIZATIONS[res]
                rows = [json.loads((a.workdir / f"{pool}_{res}_{i:04}.json").read_text()) for i in range(a.launches)]
                assert all(replay.accurate(res, r["diagnostics"]) for r in rows)
                pools[name][res] = {"n": n, "minimum_steps_per_unit": per_unit, "launches": rows}
        import numpy as np
        data = {"master_seed": replay.MASTER_SEED, "thresholds": replay.THRESHOLDS, "distances": replay.DISTANCES,
                "counts_sampling": "all periodic grid points at each output distance", "numpy_version": np.__version__,
                "pools": pools, "fresh_pool_ids": FRESH}
        a.assemble.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n")
        print("assembled", a.assemble)
        return
    pending = [(pool, i, res, a.workdir) for i in range(a.launches) for pool in FRESH for res in ("standard", "refined")
               if not (a.workdir / f"{pool}_{res}_{i:04}.json").is_file()]
    print(f"{len(pending)} runs pending", flush=True)
    t0 = time.monotonic()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for name, steps, mx in ex.map(job, pending):
            print(f"{time.monotonic() - t0:8.1f}s {name} steps={steps} diag={mx}", flush=True)


if __name__ == "__main__":
    main()
