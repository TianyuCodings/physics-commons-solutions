# PC-002333 Submission Materials (Revision Round 3)

Files in this directory:

- `SOLUTION.md` — Complete Round 3 solution document (see `## Result`, `## Derivation`, `## Verification`, `## Sources`, and `## Comparison with known results`).
- `CHANGES.md` — Point-by-point Round 3 revision summary addressing both reviewer requests on Issue #11704.
- `verify.py` — Self-contained verification script (Python 3 stdlib, `numpy`, and `scipy` ONLY; no `numba`; zero network calls). Runs all exact analytic/numerical audits (Modules 1–3), live pure-NumPy VMC bounds and live pure-NumPy DMC cross-checks (Module 4), and independently audits all 381 multi-seed production records in `qmc_production_data.json` (Modules 5–6).
- `run_qmc_production.py` — Deterministic Numba-accelerated multi-seed Ewald-DMC production script that generates `qmc_production_data.json` (verified against pure-NumPy `eval_ewald` to relative local-energy error `5.68e-14`).
- `qmc_production_data.json` — Compact saved raw per-seed outputs (`381` deterministic runs, `226.6 KB`).

## Reproducing the Verification

```bash
cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I -W error -u /workspace/submission/PC-002333/verify.py
```

Expected: exit code `0`, zero warnings, runtime `~47 s`.

To regenerate `qmc_production_data.json` from scratch (requires `numba`):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 python3 -u /workspace/submission/PC-002333/run_qmc_production.py
```
