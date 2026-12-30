# PC-000820 (Issue #11612): Is the El Niño–Southern Oscillation Damped or Self-Sustained?

Revised submission (Round 2) for Physics Commons problem **PC-820 / PC-000820** (Claim: **partial result**).

## Contents

- [`SOLUTION.md`](SOLUTION.md) — Complete analytical derivation, quantitative verification, literature sources, and comparison with Weeks & Tziperman (2025, `arXiv:2504.05513`) and Han, Fedorov & Vialard (2026, `arXiv:2506.11206v2`).
- [`verify.py`](verify.py) — Standalone, deterministic, offline Python 3 verification script (stdlib, `numpy`, `scipy` only; zero network access; SHA-256 verified embedded monthly NOAA HadISST, ERSSTv5, and PMEL WWV datasets). Passes all assertions under `python3 -W error verify.py` in **131.9 s** (exit code `0`).
- [`CHANGES.md`](CHANGES.md) — Point-by-point response to all Round 2 reviewer requests (with old vs. new numbers) plus ready-to-apply GitHub Issue `#11612` metadata updates.

## Summary of Main Results

1. **Universal Negativity of Linear RO Fits & Six-Source Bias Theory (Theorem 1 & Proposition 1):** Proves $\hat{\gamma}_{\mathrm{LRO}} = -\frac{1}{4\Delta t}\mathbb{E}[\|\Sigma_0^{-1/2}(X_{n+1}-X_n)\|^2] < 0$, $\hat{\gamma}_{\mathrm{LIM}} \le 0$, and continuous-time $\gamma_{\mathrm{eff}}^{\mathrm{LRO}} = -\frac{1}{4}\operatorname{tr}(\Sigma_0^{-1}\bar{Q}) < 0$, and decomposes all six bias mechanisms in monthly nonlinear RO regression.
2. **Exact $3\pi/4$ Kurtosis Ceiling, Han et al. Section 4 Reproduction, & Self-Sustained Counterexamples (Theorem 2 & Proposition 2):** Proves $\operatorname{Kurt}_{\mathrm{avg}}(T) < 3\pi/4 \approx 2.3562$ for symmetric additive-noise supercritical cubic ROs. Accurately reproduces Han et al.'s (`arXiv:2506.11206v2`, Section 4) additional `Self-sustained 3` runs with $B = 1.0, b_T = 0.05$ ($R_a = b_h = 0$), showing why their Table 3 sweep stays low in skewness ($+0.368$ mean, $0.0\%$ reaching $\ge 0.90$ at realistic period/amplitude) and kurtosis ($2.28$ mean). Decomposes why `SS_opt2` ($\mathrm{skew} = +0.74, \mathrm{kurt} = 3.41$) and `SS_opt3` ($+0.79, 3.50$) reach high skewness (identifying $B$, cubic-rectified $b_h$ skewness sign reversal, $b_T$, elevated $\sigma_T/\sigma_h$, and $R_a$, while $F_1 = 0.14$ vs. $0.15$ is negligible) and constructs `SS_T3_strict` using exact grid points of Han et al.'s closed Table 3 + Table 6 parameter ranges ($\gamma_F = +0.1200\text{ yr}^{-1}$, $\mathrm{std} = 0.83\text{ K}$, $\mathrm{skew} = +0.74$, $\mathrm{kurt} = 3.44$, 50-yr median deseasonalized $3.20$, AC RMSE $= 0.064$).
3. **Debiased Coordinate-Invariant Estimator (`SeasTrapz-IV`):** Eliminates discretization, boxcar-aggregation, short-lag red-noise, seasonal omitted-variable, and mean-rectification biases on Weeks & Tziperman's and Han et al.'s synthetic benchmarks.
4. **Exact FDT–Cramér–Rao Record-Length Identity & Non-Discrimination on 1980–2026 NOAA Data (Theorem 3):** Proves $T_{\min}^{\mathrm{NRO}} = (z_\alpha + z_\beta)^2 \frac{|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}|}{\gamma^2}[f_T \mathrm{VIF}_{\mathrm{NRO}}^{(c)} + (1 - f_T)]$ for additive-noise nonlinear ROs (with $B > 0$ adding $1.01\text{--}1.23\times$ warm-tail downweighting). There is neither a sign asymmetry favouring damped models nor a universal multi-century near-Hopf barrier over $|\gamma| \in [0.095, 0.24]\text{ yr}^{-1}$: near-linear `Han-like WeakDamp` at $-0.24\text{ yr}^{-1}$ requires only $34.5\text{ yr}$ ($41.9\text{ yr}$ FullCubic, shorter than the 46.5-yr record), whereas the $336\text{--}1227\text{ yr}$ NRO ($430\text{--}1572\text{ yr}$ FullCubic) figures hold specifically for the high-noise, strongly cubic-saturated parameter sets (`WT25_SS`, `SS_T3_strict`, `SS_opt2`, `SS_opt3`, and their damped twins) where $|\gamma_{\mathrm{eff}}^{\mathrm{LRO}}| \gg |\gamma|$. Model-based 46.5-year Monte Carlo testing across all four ERSSTv5 + PMEL WWV index pairs shows the 1980–2026 record does not reliably discriminate realistic damped from realistic seasonal, multiplicative-noise self-sustained ROs.

## Running Verification

```bash
python3 -W error verify.py
```
