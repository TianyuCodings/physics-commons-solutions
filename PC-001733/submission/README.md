# PC-001733 (Revision Round 2) — Circuit-Level Comparison of Provably Good & Finite Lifted Quantum Tanner Codes vs. BB, HGP, and Surface Codes

**Claim:** `partial result` *(any claim of a full resolution of PC-001733 is explicitly withdrawn)*

This submission evaluates finite blocks from **two provably asymptotically good Quantum Tanner (QT) families** (`QT-Good-108` $[[108,12,6]]$ and `QT-Good-128` $[[128,32,4]]$, constructed via uniform Kazhdan Property (T) $\mathrm{SL}_3(\mathbb{Z})$ congruence-quotient rules under Zhu–Lin–Zheng–Wang `arXiv:2612.26879`, Lemma 3.3 & Prop. 3.4) alongside **all 13 moderate-blocklength finite-size lifted QT variants** (`arXiv:2512.20532`, `arXiv:2608.12509`, $144 \le n \le 864$, explicitly audited as finite variants failing both `2202.13641` and `2612.26879` asymptotic hypotheses) against circuit-level **Bivariate Bicycle** (`BB-72/144/288`), full-rank **$(3,4)$-HGP** (`HGP-225/400/625`), and **rotated surface** (`SC-d3/d5/d7`) baselines directly at each memory workload's required syndrome-extraction round count ($R_m = \lceil 104/P \rceil \in [7,18]$).

## Files in This Submission

- [`SOLUTION.md`](./SOLUTION.md) — Full technical report with the 7 required Physics Commons sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`), exact derivations, workload-round Monte Carlo tables, round-convergence audit, and architectural Clifford+$T$ error-budget audit.
- [`verify.py`](./verify.py) — Standalone verification suite (**Python 3 standard library, `numpy`, and `scipy` ONLY**; zero network calls, zero external files). Reproduces every algebraic check, theorem-departure audit, lift-universal interleaved schedule symplectic test, exact distance proof (MITM, Tillich–Zémor, 3-XOR MILP), direct workload-round BP+OSD-CS memory simulation, round-convergence audit ($R=3\text{–}18$), 60-iter BP + OSD-16 decoder ablation, Stage 6 architectural audit, and Stage 7 scaling-law extrapolations.
- [`CHANGES.md`](./CHANGES.md) — Point-by-point response to Revision Round 2 Reviewer Requests 1 and 2 on Issue `#11667`, with complete old-vs-new tables and updated public issue metadata.
- [`README.md`](./README.md) — This summary (synced with `SOLUTION.md` and `verify.py`).

## How to Reproduce

Run standalone from this directory with strict warning checking and unset thread environment variables:

```bash
env -u OMP_NUM_THREADS -u OPENBLAS_NUM_THREADS -u MKL_NUM_THREADS \
    -u VECLIB_MAXIMUM_THREADS -u NUMEXPR_NUM_THREADS \
    python3 -W error verify.py
```

- **Verified outcome:** Exit code `0`, zero warnings, **`651.5 s` total CPU across 10 workers** (`~55 s` wall time on an idle 10-CPU node; `162.2 s` wall time under heavy concurrent host load `loadavg ~66`).

## Summary of Verified Headline Results (Directly at Actual Workload Rounds $R_m = \lceil 104/P \rceil$)

1. **Provably Asymptotically Good QT Blocks (`QT-Good-108` & `QT-Good-128`, $R_m = 7$):**
   - Lift-universal interleaved schedules cut CNOT depth $24 \to 13$ ($P=15$, $-45.8\%$; $13.19\times$ lower per-round $p_L$ on `QT-Good-108` at $p=10^{-3}$).
   - Model A break-even pseudo-thresholds: `QT-Good-108-int` $p_0 = 0.146\%\,[0.111, 0.176]$ (exact certified $d=6$), `QT-Good-128-int` $p_0 = 0.046\%\,[<0.02, 0.068]$ (exact certified $d=4$).
   - **Workload M0** ($K=12, T=104, p=5\times 10^{-4}, \epsilon=0.02$): **`QT-Good-108-int` passes at 95%** ($Q=204, V=21{,}420, P_{\mathrm{reg}}=0.0049\,[0.0009,0.0171]$), beating `HGP-400` ($86{,}240$, $4.03\times V$), `HGP-225` ($97{,}020$, $4.53\times V$), and `SC-d5` ($63{,}504$, $2.96\times V$), while **`BB-72` ($Q=144, V=14{,}976$, `0/1024`, $p_0=0.505\%$) still wins by $1.43\times$**. Both provably good blocks fail **M1** and **M2** at 95%.

2. **Direct Workload-Round Re-evaluation ($R_m = 7\text{–}18$) & M2 Reversal:**
   - Reproducing the reviewer's `(31,34)/256` ($\approx 24\%$) result on `QT-576-int` at $p=3\times 10^{-3}, R_m=8$, we obtain **`(31,33)/256` $\implies$ `p_blk = 23.44% [15.82%, 32.57%]`** ($p_L = 3.28\times 10^{-2}$, **FAIL at 95%**) as BP convergence falls from $21.9\%$ ($R=3$) to $0.4\%$ ($R=8$) and $0.0\%$ ($R=12$). Raising BP to `60` iterations + `OSD-16` still gives `(5,5)/64` $\implies$ `15.01% [4.27%, 34.00%]` (`> 10%` M2 target).
   - **Workload M1** ($K=16, T=104, p=2\times 10^{-3}, \epsilon=0.05$): Finite lifted variants `QT-288-int` ($Q=576, V=59{,}904, P_{\mathrm{reg}}=0.0059$), `QT-432-int` ($0.0078$), and `QT-576-int` ($0.0000\,[0.0000,0.0337]$) **pass at 95%**, outperforming failing `HGP-400` ($0.1162$, $16.74\times$ higher $p_L$ than `QT-288-int`) and `SC-d5` ($0.1584$); however `BB-72` passes at half the spacetime volume ($V=29{,}952$) and `BB-144` ties `QT-288-int`.
   - **Workload M2** ($K=24, T=104, p=3\times 10^{-3}, \epsilon=0.10$): **All 15 QT blocks (`P_reg = 0.2344–1.0000`), all HGP (`0.3551–0.7525`), and all SC (`0.4321–0.7186`) fail at 95%**; **only `BB-144` ($V=59{,}904, P_{\mathrm{reg}}=0.0136$) and `BB-288` ($V=119{,}808, P_{\mathrm{reg}}=0.0052$) pass at 95%.**

3. **BB Dominance & Architectural Scope:**
   - Across all 15 QT blocks, actual-$R_m$ Model A break-even pseudo-thresholds ($p_0 \in [0.046\%, 0.328\%]$, with all 4 weight-12 variants in $[0.145\%, 0.188\%]$) remain well below `BB-72/144/288` ($0.505\%, 0.577\%, 0.603\%$).
   - In Stage 6 (architectural estimates; surgery circuits are **not simulated**), all 11 distance-comparable QT variants ($d_{\mathrm{pub}} \ge 16$) incur $1.59\times\text{–}28.06\times$ (SC) and $1.04\times\text{–}17.24\times$ (NA) larger per-cycle surgery volume than `BB-288`, with memory-only $N_{T,\max}^{\mathrm{mem}}(\epsilon=0.05) \le 0.1$ at $p=3\times 10^{-3}$ across all 15 QT blocks vs `BB-144` (`2.9`) and `BB-288` (`5.2`).
   - Stage 7 scaling-law crossover values (re-calibrated to actual-$R_m$ thresholds: $n_{\mathrm{err}}^* = 1{,}436$, $n_{\mathrm{QT}}^* = 927$ at $p=10^{-3}$ Model A) are **illustrative extrapolations from assumed thresholds, not rigorous bounds**.
