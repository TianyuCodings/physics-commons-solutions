# Revision Summary for PC-003265 (Issue #11427)

This revision addresses both numbered reviewer requests on [Issue #11427](https://github.com/OpenRSI-Foundation/physics-commons/issues/11427) and updates `SOLUTION.md` and `verify.py` accordingly (while also correcting three minor table discrepancies uncovered during a full numerical audit).

---

## Request 1: Do not report `-1.155 sigma` (39% of observed) as a Southern Ocean–corrected forced estimate; separate the internal-IPO-induced Southern Ocean cooling (or label strictly as what-if) and update explained-share statements

### What changed
1. **Removed the unconditional "Southern Ocean–corrected forced estimate" framing everywhere:** The unadjusted CMIP 10-LE forced mean (`S0`) is now the **only** unconditional CMIP forced estimate reported:
   - `EOF_obs_pacsub`: **$-0.747 \pm 0.145\,\sigma/44\,\text{yr}$** (95% CI $[-1.075, -0.419]$), explaining **25.3%** of the 3-product observed trend ($-2.95\,\sigma$; 27.6% of 4-obs), leaving **74.7%** unexplained.
   - `TPI_raw_norm`: **$-0.235 \pm 0.191\,\sigma/44\,\text{yr}$** (95% CI $[-0.668, +0.198]$, indistinguishable from zero), explaining **8.5%** of the 3-product observed trend ($-2.76\,\sigma$; 8.7% of 4-obs), leaving **91.5%** unexplained.
2. **Quantified and removed the internal-IPO-induced portion of the Southern Ocean gap directly from our 10-LE internal covariance (`verify.py` Section 4 & `SOLUTION.md` Derivation Sec. 5):**
   - Exact per-model internal Southern Ocean SD recovery ($\sigma_{\text{SO},m} = r_{\text{TPI},\text{SO},m}\,\sigma_{\text{TPI},m}/\beta_{\text{TPI}|\text{SO},m}^{\text{int}}$) matches the embedded `so_int_sd_pooled = 0.1623 K` to $6 \times 10^{-6}\,\text{K}$.
   - Inverting our 10-LE internal covariance yields reverse internal regression slopes $\beta_{\text{SO}|\text{Proj}}^{\text{int}} = +0.0640 \pm 0.0186\,\text{K}/\sigma$ (global-moment; matching 10-model equal-weighted mean $+0.0641 \pm 0.0346\,\text{K}/\sigma$) and $\beta_{\text{SO}|\text{TPI}}^{\text{int}} = +0.0431 \pm 0.0166\,\text{K}/\sigma$ ($+0.0497 \pm 0.0362\,\text{K}/\sigma$ 10-model mean).
   - Conditioning on the observed negative internal IPO realization accounts for **$-0.141\,\text{K}$ (41.3% of the $-0.342\,\text{K}$ SO gap)** in one-step conditioning and **$-0.124\,\text{K}$ (36.4%)** in self-consistent simultaneous two-way equilibrium on `EOF_obs_pacsub` (and **30.5–36.8%** on `TPI_raw_norm`), directly confirming the reviewer's ~35–40% estimate. Sensitivity across alternative slope estimators (2$\times$2 structural pure one-way $\lambda_{\text{IPO}\to\text{SO}} = +0.0429\,\text{K}/\sigma$ giving 23.8–27.6%; precision-weighted DL-RE $+0.0481$; median $+0.0347$; 481-member $(N-1)$-pooled $+0.0199$ giving 11–13%) is also documented transparently.
3. **Explained both the physical evidence supporting a forced component in the remainder AND why ALL Southern Ocean adjustments must remain labeled conditional "what-if" scenarios:**
   - *Supporting physical evidence:* Omitted historical Antarctic meltwater stratification cooling (Rye et al. 2020; Dong et al. 2022; Schmidt et al. 2023; Swart et al. 2023 SOFIA; Dong et al. 2026; and especially Roach et al. 2023 finding comparable ~50%/50% meltwater and wind contributions to 1990–2021 SO SST cooling in GISS-E2-1-G) and unresolved ocean mesoscale eddy heat-transport adjustments across ACC fronts (Kang et al. 2026, PNAS).
   - *Statistical & transferability caveats:* Propagating conditional non-IPO internal SO variability ($\sigma_{\text{SO}|\text{IPO}} = 0.152\,\text{K}$) yields a residual SO gap of $-0.216\,[-0.589, +0.162]\,\text{K}$ ($|z| = 1.13$, 95% CI crossing zero), so SST statistics alone cannot prove the remainder is purely forced; moreover, linear transfer of equilibrium TOA ETIN-MIP sensitivities and Dong et al. (2026)'s equatorial ITCZ factor ($1.70\times$) to transient meltwater/eddy SO trends and basin-wide IPO indices is an assumption.
4. **Updated all Monte Carlo scenarios and explained-share statements (`verify.py` Section 5):**

| Quantity (3-product full-SO obs unless noted) | Previous submission (Issue #11427) | Revised submission |
|---|---|---|
| Headline forced estimate (`EOF_obs_pacsub`) | Reported `-1.155 [-1.744, -0.621] sigma` as "Southern Ocean-corrected forced estimate" | **Baseline CMIP10 only:** `-0.747 [-1.074, -0.418] sigma` (**25.3%** of 3-obs; **74.7%** unexplained) |
| Headline forced estimate (`TPI_raw_norm`) | Reported `-0.392 [-0.891, +0.079] sigma` as "Southern Ocean-corrected forced estimate" | **Baseline CMIP10 only:** `-0.235 [-0.667, +0.199] sigma` (**8.5%** of 3-obs; **91.5%** unexplained; indist. from 0) |
| Internal-IPO share of $-0.342\,\text{K}$ SO gap | Not removed (implicitly 0%) | **41.3%** (`-0.141 K`, one-step) / **36.4%** (`-0.124 K`, simultaneous) on `EOF_obs_pacsub`; **30.5–36.8%** on `TPI_raw_norm` |
| **What-if S1** (int-IPO removed, ETIN-MIP only) | Not reported | `EOF_obs_pacsub`: **$-0.888$** (1-step, **30.1%**) / **$-0.894$** (simult., **30.3%**); `TPI_raw_norm`: **$-0.298$/$-0.299$** (**10.8%**) |
| **What-if S1** (int-IPO removed, $+1.70\times$ ITCZ) | Not reported | `EOF_obs_pacsub`: **$-0.986\,[-1.557, -0.440]$** (1-step, **33.4%**) / **$-1.005\,[-1.610, -0.430]$** (simult., **34.1%**; 4-obs exc. 3.6%); `TPI_raw_norm`: **$-0.342$/$-0.345\,[-0.841, +0.136]$** (**12.4–12.5%**, crosses zero) |
| **Upper-bound What-if S2** (100% SO forced, $+1.70\times$ ITCZ) | Presented as main SO-corrected forced estimate (`-1.155`, 39.2%; `-0.392`, 14.2%) | Explicitly demoted & labeled **upper-bound what-if illustration only (ignoring internal-IPO SO cooling)**: `-1.154 [-1.742, -0.617]` (**39.1%**) on `EOF_obs_pacsub`; `-0.392 [-0.887, +0.086]` (**14.2%**) on `TPI_raw_norm` |
| Unexplained observed share | "$\sim 60\%$ to $\sim 85\%$ remains unexplained" | **74.7–91.5%** in baseline CMIP10; **65.9–87.5%** even under internal-IPO-removed $+1.70\times$ ITCZ what-if `S1b` |

---

## Request 2: Replace blanket sign and resolution claims with an index-by-index conclusion matching our own table

### What changed
1. **Removed all three overbroad statements everywhere (`Result`, `Which open part`, `Derivation`, `Comparison with known results`):**
   - *Old:* Claimed forced IPO is "consistently negative" once nonlinear global-warming leakage is removed / "sign holds for mean-removed EOF indices"; claimed linear detrending yields only non-significant or positive values; claimed in `Which open part` that the submission **"directly resolves (i)"** for CMIP5/CMIP6.
   - *New:* Explicitly states an **index-by-index classification** matching all 10 definitions in our table and live-asserted in `verify.py`:
     - **Significantly negative (4/10 definitions, 9–10/10 models, $p \le 0.0257$):** `EOF_GMSST` ($-0.755 \pm 0.082$, 10/10), `EOF_obs_pacsub` ($-0.747 \pm 0.145$, 9/10), `EOF_obs_gmsub` ($-0.746 \pm 0.144$, 9/10), and **linearly detrended Henley TPI `TPI_dtlin` ($-0.426 \pm 0.160$, 95% CI $[-0.787, -0.065]$, $p = 0.0257$, 9/10 negative)**.
     - **Negative point estimates, NOT statistically distinguishable from zero at 95% (4/10 definitions):** **global-mean-removed model-internal EOF1 `EOF_int_gmsub` ($-0.377 \pm 0.218$, 95% CI $[-0.870, +0.116]$, $p = 0.1180$, 8/10 negative)**, **standard raw Henley TPI `TPI_raw_norm` ($-0.235 \pm 0.191$, 95% CI $[-0.668, +0.198]$, $p = 0.2511$, 6/10 negative)**, `TPI_raw_C` ($-0.077 \pm 0.057\,^\circ\text{C}$, $p = 0.2062$, 6/10 negative), and `EOF_LW26_lin` ($-0.357 \pm 0.366$, 95% CI $[-1.185, +0.471]$, $p = 0.3545$, 7/10 negative).
     - **Positive point estimate, marginally crossing zero (1/10):** `EOF_int_dtlin` ($+0.687 \pm 0.335$, 95% CI $[-0.070, +1.443]$, $p = 0.0704$, 8/10 positive).
     - **Significantly positive (1/10):** `EOF_obs_dtlin` ($+0.574 \pm 0.128$, 95% CI $[+0.285, +0.864]$, $p = 0.0015$, 10/10 positive).
2. **Added exact algebraic and physical explanations for `TPI_dtlin`, `EOF_int_gmsub`, and `EOF_GMSST` (`Derivation` Sec. 2 & `verify.py` Sec. 1):**
   - Proved why `TPI_dtlin` is significantly negative despite linear detrending: $\alpha_{\text{unif,TPI}} \equiv 0$ prevents uniform nonlinear-warming leakage, so 1920–2023 linear detrending subtracts the positive 104-yr secular TPI drift ($+0.160 \pm 0.064\,\sigma/44\,\text{yr}$, positive in 8/10 models), shifting 8/10 models more negative (mean $-0.191 \pm 0.055\,\sigma$).
   - Proved why `EOF_int_gmsub` crosses zero despite removing global-mean SST: projecting onto each model's own internal EOF1 shifts 9/10 models positively relative to `EOF_obs_gmsub` (mean $+0.369 \pm 0.097\,\sigma$, $r = +0.906$ with `TPI_raw_norm`) and inflates structural heterogeneity $\hat\tau$ from $0.404$ to $0.601$.
   - Explained why `EOF_GMSST` is tightest (10/10 negative, $\hat\tau = 0.207$): gridpoint linear regression onto GMSST removes patterned local warming proportional to GMSST (including equatorial GHG warming).
   - Replaced "directly resolves (i)" in `Which open part` with "provides an index-by-index quantification of (i)" and explicitly noted that the forced IPO sign and magnitude remain index-dependent even within CMIP5/CMIP6.

---

## Additional Audit Fixes (Verified Live in `verify.py`)
1. **ETIN-MIP `gamma_TPI` positive count ($n=8$):** Corrected prose from `6/8 positive` to **`7/8 positive`** (only `noresm` is negative at $-0.124\,\sigma/\text{K}$; now asserted in `verify.py`).
2. **DAMIP 1979–2020 `dsstx` and `SO_pac` table values:** Corrected `hist-aer` `dsstx` from `-0.039 ± 0.023` to **`-0.021 ± 0.028 °C`**, and `hist-nat` `dsstx` / `SO_pac` from `+0.023 ± 0.013` / `+0.119 ± 0.055` to **`+0.042 ± 0.013 °C`** / **`+0.147 ± 0.059 K`** (all rows of the DAMIP table are now printed and verified live in `verify.py`).
3. **CMIP5 / CMIP6 rounding for `EOF_obs_pacsub`:** Corrected `-0.655 / -0.786` to **`-0.654 / -0.787`**.
4. **Sources hygiene:** Directly opened and verified every cited paper in this session (including adding newly opened primary sources supporting the Southern Ocean forced vs. internal analysis: Kang et al. 2023 PNAS, Roach et al. 2023 GRL, Schmidt et al. 2023 GRL, Rye et al. 2020 GRL, Dong et al. 2022 GRL, Swart et al. 2023 GMD, Bonfils & Santer 2011 Clim. Dyn., and Frankignoul et al. 2017 J. Climate; and removing uncited references not reopened in this revision).
