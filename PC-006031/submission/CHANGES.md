# Revision Changes for PC-006031 (Issue #14996)

This revision directly addresses both numbered reviewer requests on GitHub issue `#14996` (`2026-12-30`). All updated numbers below are deterministically reproduced by `python3 /workspace/submission/PC-006031/verify.py` (stdlib + `numpy` + `scipy` only, zero network calls, exit code `0` in `158.3 s`, verified identical across repeated independent runs).

---

## Reviewer Request 1: Deterministic Multi-Start Global MAPs, Long-Chain MCMC with Autocorrelation Diagnostics, and Elimination of Suite 4 `AssertionError`

> *Reviewer request:* "Please make `submission/verify.py` reproduce the result table: on a rerun (Python 3.10, numpy 2.2.6, scipy 1.15.3) the Regime I MAP came out at 338.1 GPa, 10,016 K, logP -9.80 (yours: 316.0 GPa, 9,717 K, -8.15) and Suite 4 stopped with an `AssertionError` in `_run_regime_task`, so no posterior value was reproduced. A multi-start optimisation that finds the same optimum on different machines, and much longer chains than 90 burn-in + 120 steps for 13-14 parameters (with autocorrelation times), would settle it."

### Root Causes Identified in Previous `verify.py`
1. **Path-dependent single-start MAP optimizer stalled on local ridges:** The previous script stored Newton warm-starts in a mutable global `_V_CACHE` dictionary (making `eval_lp` slightly path-dependent) and relied on a single-start `Powell(ftol=2e-3)` + `Nelder-Mead(maxiter=800)` optimization against a hard `-inf` barrier at $\Delta V_{\mathrm{B2\text{–}liq}}(1{,}950\text{ GPa}) > 0$. Because the true global MAP sits along this curved nonlinear feasibility manifold, small floating-point / SciPy differences sent Powell into different suboptimal ridges (e.g., `-9.80` at `338.1 GPa` on the reviewer's machine vs. `-8.15` at `316.0 GPa` previously—neither of which was the true global MAP at `-7.299`, `343.6 GPa`).
2. **Severe MCMC under-sampling & flawed $\hat{R}$ calculation:** Previously, Suite 4 ran only `90` burn-in + `120` production steps (`2 × 28` walkers) for 13–14 correlated parameters, whereas actual Goodman–Weare/Sokal integrated autocorrelation times are $\tau_{\mathrm{int}} \approx 243\text{–}428$ steps for $(P_{\mathrm{tp}}, T_{\mathrm{tp}}, dP/dT_{\mathrm{tp}})$ and `852–1,229` steps for the slowest EOS parameter. Moreover, the previous `rhat_split` flattened `(14 thinned steps × 28 walkers)` into a 1D array, masking non-convergence.
3. **Suite 4 `AssertionError` in `_run_regime_task`:** Rare high-$P$/high-$T$ posterior tail draws exceeded the previous hard 2D-Newton clipping box (`[80, 580] GPa × [5000, 15000] K`), causing `find_triple_point` to return `None` and triggering an assertion failure.

### Fixes Implemented in `submission/verify.py`
1. **Stateless vectorized EOS engine:** Removed `_V_CACHE` completely and replaced scalar evaluations with a stateless vectorized batch evaluator (`eval_lp_and_cons_batch`) using 19-knot cubic splines for B1 (`max |dT_H| = 3.13e-4 K`, `max |dG1| = 4.58e-5 kJ/mol` verified in Suite 2) and vectorized Newton solvers for B2 and liquid phases (`~24×` speedup), with every MAP and profile value cross-checked against the non-spline reference evaluator (`eval_lp_exact_parts`) to `< 1e-4`.
2. **Multi-seed global DE + explicit inequality-constrained central-difference SLSQP (Suite 3):** Every regime (`I, II, IIIa, IIIb`) is optimized from **3 independent global `differential_evolution` seeds (`42, 999, 2026`)** followed by central-difference `SLSQP` handling the nonlinear feasibility inequalities ($\Delta V \ge 10^{-4}$, $\Delta S \ge 2\times 10^{-4}$, $C_{V,\mathrm{eff}} \ge 0.015$) explicitly. Suite 3 asserts 3-seed agreement $|\Delta\ln p| < 10^{-3}$ and $|\Delta P_{\mathrm{tp}}| < 0.05\text{ GPa}$; actual 3-seed spreads are $|\Delta\ln p| \le 2.2\times 10^{-6}$ and $|\Delta P_{\mathrm{tp}}| \le 0.003\text{ GPa}$ across all four regimes.
3. **Long-chain hybrid Stretch + DE-MC ensemble MCMC with autocorrelation & proper split-$\hat{R}$ diagnostics (Suite 4):** Upgraded to `2 × 48` walkers × (`2,000` burn-in + `4,000` production = `384,000` production draws per regime; `33×` longer chains), alternating Goodman–Weare stretch moves ($a = 1.55$) and symmetric DE-MC moves ($\gamma = 0.65\times 2.38/\sqrt{2d}$ with 5% mode-hopping). Suite 4 computes and asserts conservative split-chain Gelman–Rubin $\hat{R} < 1.05$ across all parameters and derived observables (actual max `1.0122`), Goodman–Weare/Sokal $\tau_{\mathrm{int}}$, $\mathrm{ESS}(P_{\mathrm{tp}}) \ge 600$ (actual `1,020–1,440`), and minimum parameter $\mathrm{ESS} \ge 200$ (actual `313–451`), as well as inter-ensemble mean agreement (`|dMean| = 0.03–1.29 GPa`).
4. **Bulletproof vectorized triple-point & coexistence extractor:** Widened solver bounds to `[40, 1200] GPa × [3500, 22000] K` with an automatic multi-bracket nested-`brentq` scalar fallback (`find_tp_robust_scalar`). Across all `96,000` thinned posterior draws (`5 × 19,200`), there are `0` solver failures (`fb = 0`), max Schreinemakers closure error is `5.55e-17 GPa/K`, and max finite-difference Clausius–Clapeyron error is `4.94e-07 MPa/K`.

### Before / After Numerical Comparison (Request 1)

| Quantity | Previous Submission (`90+120` steps / single-start Powell) | Revised Submission (`2000+4000` steps / 3-seed DE+SLSQP) |
| :--- | :---: | :---: |
| **MAP I** ($\ln p$; $P_{\mathrm{tp}}$, $T_{\mathrm{tp}}$) | `-8.15`; `316.0 GPa, 9,717 K` *(reviewer rerun: `-9.80`, `338.1 GPa`)* | **`-7.299`** (`3-seed spread: 5.9e-07, 0.003 GPa`); **`343.6 GPa, 10,019 K`** |
| **MAP II** ($\ln p$; $P_{\mathrm{tp}}$, $T_{\mathrm{tp}}$) | `-8.69`; `296.6 GPa, 9,421 K` | **`-8.542`** (`3-seed spread: 2.2e-06, 0.001 GPa`); **`299.7 GPa, 9,458 K`** |
| **MAP IIIa** ($\ln p$; $P_{\mathrm{tp}}$, $T_{\mathrm{tp}}$, $t_0$) | `-8.27`; `316.4 GPa, 9,726 K`, $t_0=2.30$ | **`-7.544`** (`3-seed spread: 5.2e-07, 0.003 GPa`); **`343.5 GPa, 10,018 K`**, $t_0=3.21$ |
| **MAP IIIb** ($\ln p$; $P_{\mathrm{tp}}$, $T_{\mathrm{tp}}$, $a_{\mathrm{B1}}, t_0$) | `-10.52`; `335.9 GPa, 9,854 K`, $a_{\mathrm{B1}}=1.48, t_0=2.45$ | **`-8.351`** (`3-seed spread: 2.1e-07, 0.002 GPa`); **`357.7 GPa, 10,100 K`**, $a_{\mathrm{B1}}=1.63, t_0=4.38$ |
| **Regime I MCMC** ($P_{\mathrm{tp}}$; $T_{\mathrm{tp}}$; $(dP/dT)_{\mathrm{avg}}$) | `351.5 (+36.1/-28.8) GPa`; `10,067 K`; `-14.2 MPa/K` | **`341.4 (+41.9/-32.4) [281.0..432.9] GPa`**; **`9,959 (+569/-453) K`**; **`-15.3 (+4.7/-4.0) MPa/K`** |
| **Regime I (no static/ramp) MCMC** | *(not computed)* | **`341.4 (+39.8/-34.4) [279.3..430.0] GPa`**; **`9,948 (+553/-456) K`**; **`-15.3 (+4.4/-4.2) MPa/K`** |
| **Regime II MCMC** ($P_{\mathrm{tp}}$; $T_{\mathrm{tp}}$; $(dP/dT)_{\mathrm{avg}}$) | `311.4 (+20.9/-16.1) GPa`; `9,522 K`; `-19.2 MPa/K` | **`304.5 (+19.3/-19.2) [266.3..341.5] GPa`**; **`9,484 (+290/-269) K`**; **`-19.8 (+2.6/-2.6) MPa/K`** |
| **Regime IIIa MCMC** ($P_{\mathrm{tp}}$; $T_{\mathrm{tp}}$; $t_0$) | `334.7 (+33.1/-22.3) GPa`; `9,836 K`; `2.72 GPa` | **`341.1 (+31.4/-28.2) [288.3..402.3] GPa`**; **`9,951 (+440/-387) K`**; **`3.18 (+2.14/-1.80) GPa`** |
| **Regime IIIb MCMC** ($P_{\mathrm{tp}}$; $T_{\mathrm{tp}}$; $t_0$) | `342.1 (+38.4/-27.5) GPa`; `9,911 K`; `3.78 GPa` | **`349.2 (+31.5/-27.5) [299.3..410.4] GPa`**; **`10,014 (+439/-387) K`**; **`3.99 (+2.44/-2.15) GPa`** |
| **MCMC Diagnostics** ($\tau_{\mathrm{int}}$, ESS, Split $\hat{R}$) | `90+120` steps, no $\tau_{\mathrm{int}}$/ESS, flattened $\hat{R}$, Suite 4 crashed on rerun | `2000+4000` steps (`384,000` draws/regime); $\tau_{\mathrm{int}}(P_{\mathrm{tp}})=267\text{–}377$, $\mathrm{ESS}(P_{\mathrm{tp}})=1{,}020\text{–}1{,}440$, min param $\mathrm{ESS}=313\text{–}451$, max Split $\hat{R}=1.0122$, `fb=0` |

---

## Reviewer Request 2: True Full-Parameter Profiles in $P_{\mathrm{tp}}$, Withdrawal of `>3.3 sigma` / Wall Claims, and Explicit Accounting of Priors and Static/Ramp Bounds

> *Reviewer request:* "In `verify.py` Suite 5, `profile_fixed_solid` fixes four solid-phase parameters and re-optimises only the liquid ones, so it is not a profile likelihood in `P_tp`: re-optimising all 13 Regime I parameters near `P_tp = 462 GPa` gives `logP = -13.06`, i.e. `2*Delta ln p` of at most `9.8` against your MAP rather than `+11.5`. Please compute true profiles in `P_tp` and revise or withdraw the `'>3.3 sigma'` and wall statements in `SOLUTION.md`, also noting that Regime I uses static/ramp bounds and Gaussian priors, not only melting and liquid Hugoniot data."

### Fixes Implemented in `submission/verify.py` and `submission/SOLUTION.md`
1. **Replaced `profile_fixed_solid` with true full-13-parameter profiles in $P_{\mathrm{tp}}$ (Suite 5):** Using the closed-form bijection $(P^*, T_{\mathrm{tp}}, u_{1..11}) \mapsto \theta \in \mathbb{R}^{13}$ solving analytically for $\delta E = G_{\mathrm{B1}}(P^*, T_{\mathrm{tp}}) - G_{\mathrm{B2}}^{(0)}(P^*, T_{\mathrm{tp}})$ and $F_{0,L} = G_{\mathrm{B1}}(P^*, T_{\mathrm{tp}}) - G_L^{(0)}(P^*, T_{\mathrm{tp}})$, `verify.py` re-optimizes **all 13 Regime I parameters simultaneously** subject to $P_{\mathrm{tp}}(\theta) = P^*$ across 13 grid points $P^* \in [240, 490]\text{ GPa}$ via outward central-difference `SLSQP` continuation, and cross-checks `265` and `462 GPa` against independent global `DE+SLSQP` optimization (agreeing to $|\Delta\ln p| \le 4.84\times 10^{-8}$).
2. **Three explicit profile decompositions (`[A]`, `[B]`, `[C]`) + $K_{0,L}$ box-bound check:** `verify.py` computes and prints the component-by-component breakdown (`prior`, `melt+H`, `solidB`) for:
   - **`[A]` Full Regime I** (melting + liquid Hugoniot/density + static/ramp bounds + Gaussian EOS priors);
   - **`[B]` Regime I without static/ramp bounds** (melting + liquid Hugoniot/density + Gaussian EOS priors);
   - **`[C]` Pure melting + liquid Hugoniot/density only** (zero static/ramp bounds, zero Gaussian priors);
   - Plus a box-bound sensitivity check relaxing $K_{0,L} \le 84\text{ GPa}$ to $120\text{ GPa}$ at `462 GPa`.
3. **Withdrew `>3.3 sigma` and thermodynamic "wall" claims in `SOLUTION.md`:** Removed every occurrence of `>3.3 sigma`, `+11.5`, and "double-sided thermodynamic closure walls" across `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison with known results`. Replaced them with the true full-13-parameter results showing:
   - At `462 GPa`: Full Regime I gives `logP = -10.330` vs. MAP `-7.299`, i.e., **$2\Delta\ln p = +6.06$ (`2.46σ`)** (driven by B1+B2 melting and liquid Hugoniot closure: `melt+H: -5.47 -> -8.61`, `solidB = 0.00`, `prior: -1.83 -> -1.72`); relaxing $K_{0,L} \le 120\text{ GPa}$ lowers this to `2*dLnP = +5.08` (`2.25σ`), while pure-data `[C]` without priors gives `2*dLnL = +7.65` (`2.77σ`). This is described accurately as **moderate (`~2.3–2.8σ`) tension**, not a wall.
   - At `265 GPa`: Full Regime I gives `logP = -9.637`, i.e., **$2\Delta\ln p = +4.68$ (`2.16σ`)** (`+4.51` / `2.12σ` without static/ramp bounds), of which **~88% comes from the Gaussian EOS priors** (`prior: -1.83 -> -3.90`) rather than melting/Hugoniot data (`-5.47 -> -5.66`) or static/ramp bounds (`0.00 -> -0.07`). In pure-data `[C]` (zero priors, zero static/ramp bounds), the global MLE is at `260.48 GPa` (`logL = -3.013`) and `265 GPa` has **$2\Delta\ln\mathcal{L} = 0.00$ (`0.07σ`)**.
4. **Explicit disclosure of Regime I priors and static/ramp bounds:** Updated `Result`, `Derivation` Sec. 2 & 5, and `Comparison with known results` to state plainly that Regime I includes static/ramp solid bounds (Dubrovinskaia 2019; Bausch 2026) and six Gaussian EOS priors in addition to melting and liquid Hugoniot/density data, and added the Regime I (no static/ramp) MCMC row directly into the main `Result` table (`341.4+39.8/−34.4 GPa` vs. `341.4+41.9/−32.4 GPa`).

### Before / After Numerical Comparison (Request 2)

| Profile Point / Claim | Previous Submission (`profile_fixed_solid` — 4 solid params fixed) | Revised Submission (True Full-13-Parameter Profile, DE-verified) |
| :--- | :---: | :---: |
| **`P_tp = 265 GPa` (Full Regime I `[A]`)** | `2*dLnP = +5.4` ("low-$P$ wall") | `logP = -9.637`, **`2*dLnP = +4.68` (`2.16σ`)** (`prior: -3.90`, `melt+H: -5.66`, `solidB: -0.07`) |
| **`P_tp = 265 GPa` (No static/ramp `[B]`)** | *(not computed)* | `logP = -9.553`, **`2*dLnP = +4.51` (`2.12σ`)** |
| **`P_tp = 265 GPa` (Pure melt+Hug `[C]`, no priors)** | *(not computed)* | `logL = -3.015`, **`2*dLnL = 0.00` (`0.07σ`)** (MLE at `260.48 GPa, logL = -3.013`) |
| **`P_tp = 462 GPa` (Full Regime I `[A]`)** | `2*dLnP = +11.5` (`>3.3σ` "wall") *(reviewer full-13 check: `logP=-13.06`, `<= 9.8`)* | `logP = -10.330`, **`2*dLnP = +6.06` (`2.46σ`)** (`prior: -1.72`, `melt+H: -8.61`, `solidB: 0.00`) |
| **`P_tp = 462 GPa` (`K0_L <= 120 GPa` check)** | *(not computed)* | `logP = -9.841` vs MAP `-7.299`, **`2*dLnP = +5.08` (`2.25σ`)** |
| **`P_tp = 462 GPa` (Pure melt+Hug `[C]`, no priors)** | *(not computed)* | `logL = -6.837`, **`2*dLnL = +7.65` (`2.77σ`)** |

---

## Additional Hygiene & Literature Updates
- **Opened-sources verification (`## Sources`):** Removed Wicks et al. (2024) from the opened-sources list because its PMC URL served an anti-bot CAPTCHA gate (not bypassed); `[100]` Wicks et al. (2024) comparison points are cited transparently through the directly opened sources Dong et al. (2025) `MgO.csv`, Smith et al. (2026) Table I/Fig. 5, and Ye et al. (2024) Fig. 7.
- **Prior Physics Commons search (`## Comparison with known results`):** Updated to the 2026-12-31 search noting issue `#14996` (prior submission revised here) and upheld challenge `#14495` (`[111]` vs. `[110]` anisotropy and uninverted `266 GPa`).
- **Wording audit:** Removed all casual occurrences of "exact", "first-principles", and "definitive" from `SOLUTION.md` prose.
