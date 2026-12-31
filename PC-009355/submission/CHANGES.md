# Revision Changelog for PC-009355 (GitHub Issue #15205)

This revision addresses all three reviewer requests posted on Issue `#15205` (`OpenRSI-Foundation/physics-commons`). All numerical values below are reproduced deterministically by `python3 -W error verify.py` (runtime `~3 s`, exit code `0`).

---

## Request 1: Like-for-Like Comparison with `arXiv:2512.24315`, Poor-Fit Status of `M1`, and Shared-$Z$ Covariance Dependence (d'Agostini/Peelle Bias)

> **Reviewer Request #1 (verbatim):**
> *"1. Please revise the headline comparison with arXiv:2512.24315 (title, Result item 1, Comparison section): your own fit of Eq. (15) gives 0.209(19) with the shared-Z covariance, not the published 0.231, and there M1 (chi2 45.6/21, p=0.001) fits no better than it (44.6/21), so measure the parity-fix shift like for like and state that 0.1555 from that covariance is not a good fit. Please also show the covariance dependence: building the shared-Z term from fitted values instead of the data (to avoid d'Agostini/Peelle bias) moves M2 from 0.115 to about 0.088 and M1 from 0.156 to about 0.169."*

### Changes Made
1. **Title & Headline Framing (`SOLUTION.md` Title, Result item 1, Comparison):**
   - Revised the document title from *"Symmetry-Corrected Continuum $\Delta G$..."* (and removed the previous `#15205` issue headline framing of `M1 = 0.1555(457)` vs. published `0.231`) to *"Symmetry- and Covariance-Audited Continuum $\Delta G$, One-Loop $\overline{\mathrm{MS}}$ Reanalysis of Polarized Gluon Pseudo-ITDs, and Convex Positivity Bounds on $\Delta g(x,\mu^2)$"*. (If updating the GitHub issue title, the recommended headline should reference the like-for-like covariance-audited `M2` continuum range `0.088–0.120` rather than `0.1555 vs 0.231`.)
2. **Strictly Like-for-Like Comparisons & Explicit Poor-Fit Statement for `M1`:**
   - **Old:** Compared `M1` (`0.1555(457)` under `data_corr`) directly against CLQCD's published `0.231(17)(44)` from Eq. (15), without highlighting in Result item 1 / Comparison that our own `data_corr` fit of Eq. (15) (`M0`) gives `0.2088(188)` (`chi2/dof = 44.62/21`, `p = 0.0019`) and that `M1` (`45.61/21`, `p = 0.0014`) fits no better than `M0`.
   - **New:** Every comparison between `M0` (Eq. (15)), `M1` (parity-only fix), and `M2` (parity + Coulomb-gauge boost-breaking $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$) is reported strictly like-for-like within the same covariance matrix. Result item 1, Derivation §1.2, and Comparison explicitly state that `M1` is **not a good fit** under any shared-$Z$ covariance (`data_corr`: `45.61/21`, `p = 0.0014` vs. `M0` `44.62/21`, `p = 0.0019`; `t0_iter`/`nuis_bare`: `52.71/21`, `p = 0.0002` vs. `M0` `51.76/21` / `51.60/21`), receives `0.000` AICc weight in every scheme, and that `M2` is the first statistically acceptable fit (`p = 0.889–0.996`).
3. **Full Five-Scheme Covariance Dependence & d'Agostini/Peelle Bias Analysis (`verify.py` Module `[1A]`–`[1E]`, `SOLUTION.md` Result item 1 & Derivation §1.2):**
   - Added iterative fitted-value Ball et al. $t_0$ shared-$Z$ covariance (`t0_iter`, citing D'Agostini 1994 and Ball et al. `arXiv:0912.2276`), exact linearized multiplicative nuisance profiling (`nuis_lin`), and exact nonlinear bare-data Gaussian profiling of $Z_e$ (`nuis_bare`) alongside `tot_diag` and `data_corr`.

| Covariance Model | `M0` Eq. (15) ($\chi^2/21$, $p$) | `M1` parity-only ($\chi^2/21$, $p$) | Like-for-like $\Delta(\text{M1}-\text{M0})$ | `M2` parity + HT split ($\chi^2/20$, $p$) | Like-for-like $\Delta(\text{M2}-\text{M0})$ | AICc $\mathcal{O}(a^2)$ `M1`–`M5` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `tot_diag` (old: diagonal) | `0.2219(185)` (`27.75`, `0.148`) | `0.1549(330)` (`24.35`, `0.276`) | `-0.0670` | `0.1201(341)` (`7.20`, `0.996`) | `-0.1019` | `0.1152(411)` |
| `data_corr` (old: data-based shared-$Z$) | `0.2088(188)` (`44.62`, `0.0019`) | `0.1555(457)` (`45.61`, `0.0014`, **poor fit**) | `-0.0533` | `0.1153(462)` (`12.57`, `0.895`) | `-0.0935` | `0.1134(494)` |
| `t0_iter` (**new**: fitted-value $t_0$) | `0.2382(195)` (`51.76`, `0.0002`) | `0.1693(466)` (`52.71`, `0.0002`, **poor fit**) | `-0.0689` | **`0.0884(463)`** (`12.71`, `0.889`) | `-0.1498` | `0.0881(492)` |
| `nuis_lin` (**new**: linearized $Z$ prof.) | `0.2390(198)` (`51.75`, `0.0002`) | `0.1702(469)` (`52.71`, `0.0002`, **poor fit**) | `-0.0688` | **`0.0888(453)`** (`12.71`, `0.890`) | `-0.1502` | — |
| `nuis_bare` (**new**: exact bare $Z_e$ prof.) | `0.2354(195)` (`51.60`, `0.0002`) | `0.1707(414)` (`52.71`, `0.0002`, **poor fit**) | `-0.0647` | **`0.0900(450)`** (`12.72`, `0.889`) | `-0.1454` | `0.0894(474)` |

- Explicitly verifies the reviewer's d'Agostini/Peelle bias shifts: `M2` moves from `0.1153` (`data_corr`) to `0.0884` (`t0_iter`) / `0.0900` (`nuis_bare`), and `M1` moves from `0.1555` (`data_corr`) to `0.1693` (`t0_iter`) / `0.1707` (`nuis_bare`), while `M0` moves from `0.2088` to `0.2382` / `0.2354`.

---

## Request 2: HadStruc Intra-Ensemble Correlations & Withdrawal of Uncorrelated Significances (`4.53 sigma`, `Delta chi2 = 35.48`) and `'proves'`

> **Reviewer Request #2 (verbatim):**
> *"2. Please either include correlations between the HadStruc points or remove the significances and the word 'proves' for the B0(z) decay (4.53 sigma) and the Method-I comparison (Delta chi2=35.48) in Result item 2 and the Comparison section. The fits in verify.py treat points from a single ensemble as independent, and chi2/dof=3.76/28 indicates that this error model is not adequate."*

### Changes Made
1. **Verified Non-Availability of Public $48\times 48$ Covariance Matrix:**
   - Directly audited `arXiv:2207.08733` (`GluonITD.tex`, Table V, and arXiv e-print archive), HEPData, `QCDHUB/database`, `QCDHUB/JAMpol25`, `g-koutsou/hadstruct-analysis`, and `orginos/HadStruc`. Confirmed that only marginal zero-flow-time values $c_0(p,z)$ and within-point $\mathrm{cov}[c_0, c_1]$ are publicly published (the $48\times 48$ covariance used internally by JAM+HadStruc `2310.18179` and JAMpol25 `2506.13616` is stored privately on JLab disk).
2. **Removed Invalid Significances and `'proves'` Language Everywhere:**
   - **Old:** Claimed *"a $45.1\%$ ($4.53\sigma$) monotonic $z$-decay"* and *"Our fixed-$z$ analysis proves that $B_0(z)$ drops $45.1\%$ ($4.53\sigma$)... ($\Delta\chi^2 = 35.48$)"*, with `assert z_b0_drop > 4.0` in `verify.py`.
   - **New:** Completely withdrew `4.53 sigma`, `Delta chi2 = 35.48`, and the word `'proves'` for the $B_0(z)$ decay and Method-I comparison from Result item 2, Which open part, Derivation §2, Verification, Comparison, and `verify.py` (retaining `'proves'` strictly for exact algebraic/perturbative identities and Theorems 1–3).
3. **Explicit Diagnosis of `chi2_diag/dof = 3.76/28` & Synthetic Correlation Sensitivity Diagnostic (`verify.py` Module `[2D]`–`[2F]`):**
   - Explicitly diagnoses `chi2_diag/dof = 3.76/28 = 0.134` (and `5.19/32 = 0.162` for per-$z$ fits) as evidence of strong positive intra-ensemble point-to-point correlations showing that an uncorrelated error model is statistically inadequate.
   - Labels all HadStruc Table V fit error bars as `diag_err` (diagonal-weighted point estimates) and adds a transparent synthetic separable Toeplitz sensitivity diagnostic (`Corr = rho_z^|dz| * rho_p^|dip|`, explicitly marked `DIAGNOSTIC ONLY`), showing that plausible positive correlations $(\rho_z,\rho_p)\sim(0.70\text{--}0.85, 0.50)$ bring $\chi^2/\mathrm{dof}$ into the realistic $0.5\text{--}1.1$ range, inflate $\sigma(\langle x^2\Delta g\rangle)$ by $\sim 1.6\text{--}1.8\times$ (`0.0041 -> 0.0068–0.0069`), and preserve the deterministic $+46\text{--}71\%$ upward $\overline{\mathrm{MS}}$ vs. BMR central-value shift.

---

## Request 3: Requalification of Theorem 2 (`Delta G_-` Bound) with Full Uncertainty Propagation, Hard `$g(x)$` Sensitivity, and Non-Localization in `$x$`

> **Reviewer Request #3 (verbatim):**
> *"3. Please requalify the statement in Result item 3 that the data force Delta G_- >= 0.031-0.096 at small x (or a 30-50% shift): it uses central values only (your U2(0.094)=0.0144 already exceeds M2=0.0141, and M2=0.0193(60) is within one error of it, while Delta G=0.060(39)), and the lower figure falls to 0.0006 for your hard g(x). Theorem 2 also does not determine where in x the negative helicity sits."*

### Changes Made
1. **Withdrew "Data Force $\Delta G_- \ge 0.031\text{--}0.096$ at small $x$ (or a $30\text{--}50\%$ shift)" Everywhere:**
   - **Old:** Stated in Result item 3 and Comparison that HadStruc central values saturate/exceed $\mathcal{U}_2$, *"forcing either $\Delta G_- \ge 0.031\text{--}0.096$ at small $x$ or a $\sim 30\text{--}50\%$ downward continuum/chiral/higher-twist shift"*.
   - **New:** Explicitly requalified in Result item 3, Which open part, Derivation §3, Verification, and Comparison:
     - Notes explicitly that the previous numbers used **central values only** and a single (`Std`, $\beta=5.5$) $g(x)$ benchmark: already at central values, $\mathcal{U}_2(0.094) = 0.0143\text{--}0.0144$ (`M1` `data_corr`, and `0.0154` for `M1` `t0_iter`) exceeds `HS[2-6a]` $M_2 = 0.0141$ ($\Delta G_-^{\min} = 0$), and switching to `Hard` $g(x)$ ($\beta=4.5$) drops `[M2 data_corr, HS 2-6a]` to **`0.0006`** at rounded inputs (`0.060, 0.0141`) and **`0.0002`** unrounded (`0.0602, 0.01407`).
2. **Added Full Deterministic Monte Carlo ($N = 200{,}000$) & Linear Gaussian Uncertainty Propagation (`verify.py` Module `[3D]`):**

| Scenario ($\mu^2 = 4\text{ GeV}^2$) | $\Delta G(4\text{ GeV}^2)$ | $M_2(4\text{ GeV}^2)$ | Std $g(x)$: cen / $z(M_2-\mathcal{U}_2)$ / 95% LB | Hard $g(x)$: cen / $z(M_2-\mathcal{U}_2)$ / 95% LB |
| :--- | :---: | :---: | :---: | :---: |
| `M2 (data_corr)` + `HS_rat[2-6a]` | `0.060(39)` | `0.0141(41)` | `0.0307` / `+0.52σ` / **`0.0000`** | `0.0002` (`0.0006` rnd) / `+0.00σ` / **`0.0000`** |
| `M2 (data_corr)` + `HS_rat[1-4a]` | `0.060(39)` | `0.0193(60)` | `0.0948` / `+1.11σ` / **`0.0000`** | `0.0380` / `+0.61σ` / **`0.0000`** |
| `M1 (data_corr)` + `HS_rat[2-6a]` | `0.094(39)` | `0.0141(41)` | `0.0000` / `-0.05σ` / **`0.0000`** | `0.0000` / `-0.72σ` / **`0.0000`** |
| `M1 (data_corr)` + `HS_rat[1-4a]` | `0.094(39)` | `0.0193(60)` | `0.0614` / `+0.70σ` / **`0.0000`** | `0.0046` / `+0.07σ` / **`0.0000`** |
| `M2 (t0_iter)` + `HS_rat[2-6a]` | `0.038(39)` | `0.0141(41)` | `0.0531` / `+0.87σ` / **`0.0000`** | `0.0225` / `+0.45σ` / **`0.0000`** |
| `M2 (t0_iter)` + `HS_rat[1-4a]` | `0.038(39)` | `0.0193(60)` | `0.1171` / `+1.37σ` / **`0.0000`** | `0.0603` / `+0.94σ` / **`0.0000`** |

   - Concludes clearly that **current lattice uncertainties do NOT statistically force $\Delta G_- > 0$** (all standard, hard, and $+10\%$ NLO-relaxed scenarios give $z \le 1.37\sigma$ and 95% lower bound `0`, even before accounting for HadStruc's unquantified intra-ensemble correlations).
3. **Explicit Non-Localization Statement & Constructive LP Counterexample (`verify.py` Module `[3E]`):**
   - Explicitly states in Result item 3, Derivation §3, and Comparison that **Theorem 2 bounds only the total negative integral $\Delta G_- = \int_0^1 \max(0, -\Delta g(x))\,dx$ and does NOT determine where in $x$ any negative helicity sits**.
   - Adds a constructive LP check (`verify.py` `[3E]`) showing that for $(\Delta G = 0.060, M_2 = 0.0141)$ and standard $g(x)$, enforcing $\Delta g(x) \ge 0$ everywhere on $[0, 0.20)$ and allowing negative helicity **only** on $[0.20, 1]$ remains feasible ($\min \Delta G_- = 0.0625$).

---

## Referee Audit Precision Fixes
1. **`verify.py` `[2C]` header (and verbatim stdout block in `SOLUTION.md`):** Corrected the printed label from `r(2GeV)=1.342` to `<x_g>(2GeV)=0.420, r(2GeV)=1.381`, matching the exact `evolve_xg_r(0.420, mu_z)` call (`0.580/0.420 = 1.381`).
2. **`SOLUTION.md` Result item 2 & Derivation §2.2:** Tightened the quoted Eq. (39) vs. Eqs. (50)–(51) Ioffe-time cross-check tolerance to exact stdout values (`<= 8.7e-17` overall, `8.7e-17` at `\nu=0.5` and `5.6e-17` at `\nu=1.5, 3.0`).
3. **`SOLUTION.md` Derivation §3:** Updated the LP strong-duality upper bound from `<= 1.2e-17` to `<= 1.21e-17` to strictly bound the printed `1.21e-17` residual at `\Delta G = 0.094`.
