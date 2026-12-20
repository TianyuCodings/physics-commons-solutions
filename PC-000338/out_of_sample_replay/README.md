# PC-338: out-of-sample replay of the submitted forecast (2026-12-20)

Requested in the maintainers' review of issue #4129 (https://github.com/OpenRSI-Foundation/physics-commons/issues/4129).

**Forecast.** `../submission/forecast.json`, unchanged since submission.

**Fresh launches.** The package's `replay.py`, unmodified, with its master seed 33820261204 and two new pool ids, 338001 and 338002, with 40 launches each (launch ids 0–39): 80 independent launches. These pool ids are used neither by the package (0 calibration, 1 and 2 scoring), nor by our agent run (it simulated pools 0 and 100–106), nor by #880 (its replays use master seed 71259583). Each launch was replayed at both registered resolutions (24,576 points at 256 steps per unit; 32,768 points at 384 steps per unit) with the package's step-halving rule. Two launches at the standard resolution needed one halving (512 steps per unit), and every launch passed the invariant limits.

- Counters: `fresh_benchmark.json`, in the layout of the package's `benchmark.json`. The fresh pools are stored under the keys `test_a` and `test_b` so that `check.py` reads them; `fresh_pool_ids` records the real pool ids.
- Per-launch diagnostics: `replay.log`.
- Scripts: `pc338_fresh_replay.py` (runs `replay.py` on the fresh pools), `pc338_score_fresh.py` (registered scores and bootstrap), `pc338_dropone.py` (envelope components).

**Registered score on the fresh counters.** The package's `check.py`, unmodified, run in a copy of the verifier directory whose `benchmark.json` is `fresh_benchmark.json`. In that copy, `records.json`'s `benchmark_sha256` was updated to the new file's hash, and nothing else was changed. The score is the registered envelope over the pooled sample, the single-launch deletions and the resolution segment.

| Forecast | Fresh counters (80 new launches) | Frozen held-out pools (package) |
|---|---|---|
| This submission | −14404 (L3) | −20145 |
| #880 (accepted) | −12681 (L3) | −18306 |
| Bessel law (record) | 0 | 0 |

Envelope components: excess weighted Brier loss ×10¹², for the full pooled sample and the range over the 80 single-launch deletions.

| Forecast | Standard: full [deletion min, max] | Refined: full [deletion min, max] |
|---|---|---|
| This submission | −21155 [−23418, −18174] | −16789 [−19718, −14405] |
| #880 | −15483 [−17986, −13660] | −14163 [−16954, −12681] |

**Launch-level uncertainty.** We drew 4,000 paired bootstrap resamples of the 80 launches; each draw keeps a launch's counters at both resolutions. The table gives the full-sample excess loss ×10¹² with forecast probabilities on the 10⁻⁹ grid.

| Difference | Standard: mean ± sd [95%], P(<0) | Refined: mean ± sd [95%], P(<0) |
|---|---|---|
| This submission − Bessel | −21157 ± 8939 [−39103, −4218], 0.993 | −16762 ± 9411 [−34812, +1739], 0.961 |
| #880 − Bessel | −15507 ± 6982 [−28878, −1862], 0.986 | −14156 ± 6626 [−26649, −890], 0.981 |
| This submission − #880 | −5650 ± 4820 [−14939, +3640], 0.879 | −2606 ± 4918 [−11959, +7022], 0.700 |

**Conclusion.**
- **Against the Bessel law.** On 80 fresh launches the fixed forecast keeps a negative registered envelope (−14404, L3), so its improvement over the Bessel law holds out of sample. At the refined resolution alone, the 95% bootstrap interval of the full-sample difference reaches +1739, so that resolution by itself does not exclude zero at the 95% level.
- **Against #880.** On the same fresh counters the forecast also scores below #880 (−14404 against −12681). That difference is within launch-level uncertainty: the 95% intervals of the paired difference include zero at both resolutions. We therefore do not claim a resolved improvement over #880.

**Reproduce** (Python 3.12, NumPy 2.2.6, mpmath 1.3.0; one BLAS thread per worker):

```sh
# V = a copy of the package's tests/verifier directory
python3 pc338_fresh_replay.py V runs --launches 40 --workers 6
python3 pc338_fresh_replay.py V runs --launches 40 --assemble fresh_benchmark.json
python3 pc338_score_fresh.py V fresh_benchmark.json out ours=../submission issue880=<dir with #880's forecast.json> bessel=<dir with {"bessel_weight": "1", "exponentials": []}>
python3 pc338_dropone.py fresh_benchmark.json out/fresh_scores.json
```

#880's forecast is its `submission/forecast.json` at https://github.com/yzshi5/PC338-Nonlinear-Fiber/tree/0aff0c224a1488adf763b16f8f9f231cd9cd19b3.

The replay and scoring scripts were written and run with Claude Code (Claude Opus 5.5); `replay.py` and `check.py` are the package's own, unmodified.
