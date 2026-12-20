#!/usr/bin/env python3
"""Score fixed PC-338 forecasts on the fresh out-of-sample counters.

1. Registered score on fresh counters: a copy of the package's verifier directory with benchmark.json replaced by
   the fresh counters (and records.json's benchmark_sha256 updated to match); the package's check.py runs unmodified.
   This is the pooled + single-launch-deletion + resolution-segment envelope of the registered scoring rule.
2. The same check.py on the original package (frozen held-out pools), for reference.
3. Launch-level uncertainty: paired bootstrap over the 80 fresh launches (each draw takes a launch's counters at
   both resolutions), of the full-sample excess loss D at each resolution, for every forecast and for the paired
   difference between forecasts. Forecast probabilities rounded to the 1e-9 grid as in the checker.

Usage: pc338_score_fresh.py <verifier_dir> <fresh_benchmark.json> <outdir> name=<submission_dir> ...
"""
import hashlib, json, random, shutil, statistics, subprocess, sys
from fractions import Fraction
from pathlib import Path
import mpmath as mp

mp.mp.dps = 30
VER, FRESH, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
SUBS = dict(x.split("=", 1) for x in sys.argv[4:])
OUT.mkdir(parents=True, exist_ok=True)


def check(verifier, sub):
    r = subprocess.run([sys.executable, "-I", str(verifier / "check.py"), str(Path(sub).resolve())],
                       capture_output=True, text=True, timeout=1800)
    return json.loads(r.stdout.strip().splitlines()[-1])


# 1-2. registered scores
scoredir = OUT / "verifier_fresh"
shutil.rmtree(scoredir, ignore_errors=True)
shutil.copytree(VER, scoredir)
shutil.copy2(FRESH, scoredir / "benchmark.json")
rec = json.loads((scoredir / "records.json").read_text())
rec["benchmark_sha256"] = hashlib.sha256((scoredir / "benchmark.json").read_bytes()).hexdigest()
(scoredir / "records.json").write_text(json.dumps(rec, indent=2) + "\n")
registered = {}
for name, sub in SUBS.items():
    registered[name] = {"fresh": check(scoredir, sub), "frozen_heldout": check(VER, sub)}
    print(f"{name}: fresh score {registered[name]['fresh'].get('score')}  frozen held-out score {registered[name]['frozen_heldout'].get('score')}", flush=True)

# 3. bootstrap
rec0 = json.loads((VER / "records.json").read_text())
TH, W = rec0["thresholds"], rec0["weights"]
BESSEL_PPB = [11070734, 3400027, 1242954, 508935, 226084]   # statement.md, the published law on the score grid
b = [x / 1e9 for x in BESSEL_PPB]


def forecast_probs(sub):
    f = json.loads((Path(sub) / "forecast.json").read_text())
    a = mp.mpf(Fraction(f["bessel_weight"]).numerator) / Fraction(f["bessel_weight"]).denominator
    comps = [(mp.mpf(Fraction(e["weight"]).numerator) / Fraction(e["weight"]).denominator,
              mp.mpf(Fraction(e["mean"]).numerator) / Fraction(e["mean"]).denominator) for e in f["exponentials"]]
    out = []
    for s in TH:
        B = 2 * mp.sqrt(s) * mp.besselk(1, 2 * mp.sqrt(s))
        p = a * B + sum(w * mp.e**(-s / m) for w, m in comps)
        out.append(int(mp.floor(p * 10**9 + mp.mpf("0.5"))) / 1e9)
    return out


P = {name: forecast_probs(sub) for name, sub in SUBS.items()}
data = json.loads(FRESH.read_text())
launch = {}   # resolution -> list over the 80 launches of (count vector, samples)
for res in ("standard", "refined"):
    rows = []
    for pool in ("test_a", "test_b"):
        blk = data["pools"][pool][res]
        n = blk["n"]
        for L in blk["launches"]:
            cnt = [sum(L["counts"][d][k] for d in range(len(L["counts"]))) for k in range(len(TH))]
            rows.append((cnt, n * len(L["counts"])))
    launch[res] = rows
N = len(launch["standard"])


def D(p, idx, res):
    rows = launch[res]
    tot = sum(rows[i][1] for i in idx)
    q = [sum(rows[i][0][k] for i in idx) / tot for k in range(len(TH))]
    return sum(w * ((pk - qk)**2 - (bk - qk)**2) for w, pk, bk, qk in zip(W, p, b, q))


full = {name: {res: D(p, range(N), res) * 1e12 for res in launch} for name, p in P.items()}
rng = random.Random(338)
B = 4000
boot = {name: {res: [] for res in launch} for name in P}
for _ in range(B):
    idx = [rng.randrange(N) for _ in range(N)]
    for name, p in P.items():
        for res in launch:
            boot[name][res].append(D(p, idx, res) * 1e12)


def summ(xs):
    xs = sorted(xs)
    return {"mean": statistics.fmean(xs), "sd": statistics.stdev(xs), "p2.5": xs[int(0.025 * len(xs))],
            "p97.5": xs[int(0.975 * len(xs)) - 1], "frac_below_0": sum(x < 0 for x in xs) / len(xs)}


summary = {"fresh_pool_ids": data.get("fresh_pool_ids"), "master_seed": data["master_seed"], "launches": N,
           "bootstrap_draws": B, "forecast_probabilities_on_grid": P, "registered": registered,
           "full_sample_D_1e12": full,
           "bootstrap_D_1e12": {name: {res: summ(v) for res, v in d.items()} for name, d in boot.items()}}
names = list(P)
pairs = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        x, y = names[i], names[j]
        pairs[f"{x} minus {y}"] = {res: summ([u - v for u, v in zip(boot[x][res], boot[y][res])]) for res in launch}
summary["bootstrap_paired_differences_1e12"] = pairs
(OUT / "fresh_scores.json").write_text(json.dumps(summary, indent=1))
print(json.dumps({k: summary[k] for k in ("full_sample_D_1e12", "bootstrap_D_1e12", "bootstrap_paired_differences_1e12")}, indent=1))
