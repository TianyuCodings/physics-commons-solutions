# Revision Summary — PC-006311 (Issue #14998)

This revision addresses both numbered reviewer requests on GitHub issue `#14998` (`#issuecomment-8223832068`) and resolves the automated arXiv title-audit flags noted in the issue body.

---

## Request 1

> *"1. Please either compute the profile likelihood in Theorem 1 from the actual AMOCp record (the preprint gives a data repository), maximizing over all other parameters including sigma squared, or state in the title, Part A and the comparison section that these are model-expected approximations rather than confidence intervals obtained from data."*

### Direct Repository Availability Audit
- We tested the exact ERDA data/code repository cited in Ditlevsen et al. (2026, `rs-9180655` v1, p. 13), `https://www.erda.dk/archives/e3cfe2b5af4a73c148bac99cc6ee333c/published-archive.html`, on 2026-12-31.
- Every live endpoint returns **HTTP 404 Not Found** (`www.erda.dk` and `erda.ku.dk`: `published-archive.html`, `published-files.json`, `published-doi.json`, `archive-preview.html`, `files/sst_fingerprints.csv`, `files/co2.csv`, `AMOCpCodeERDA.Rmd`).
- The cached ERDA preview metadata (`erda/wb_2026.html`) carries the explicit banner **`THIS IS ONLY A DRAFT - EXPLICIT FREEZE IS STILL PENDING!`** (created `2026-03-17 16:39:00`). Research Square has no `v2` (`/v2` redirects to `/error?message=Resource%20not%20found`), and no public mirror exists. Because `rs-9180655` also omits the VEC lag order $k$, deterministic specification, spatial polygon mask, and scaling constant required to reconstruct the 7-fingerprint `AMOCp` series uniquely from raw HadISST1, empirical profile-likelihood confidence intervals on the 2026 `AMOCp` record cannot be computed.

### Revisions Made
1. **Explicit "model-expected approximations, not empirical data CIs" labeling everywhere requested:**
   - **Title (H1 of `SOLUTION.md`):** Explicitly updated to *"Probability of AMOC Collapse Onset Before 2100: Observation-Constrained Dynamical Ensembles, Model-Expected Profile-Likelihood Audit of Ditlevsen et al. (2026) (Not Data-Derived CIs), and Onset-vs.-Arrival Sensitivity Analysis"* (recommended updated issue title as well).
   - **Result opening, Part A (Theorem 1), Part B table, Derivation (Sec. 1), Verification (Sec. 1), and Comparison with known results (Item 1):** Explicitly state that Theorem 1's likelihood-ratio curves and intervals are **model-expected (expected log-likelihood / Asimov) approximations** under Ditlevsen et al.'s published Table 1 MLE rather than empirical confidence intervals obtained from the unavailable `AMOCp` data.
2. **Upgraded Theorem 1 & `verify.py` to full 5-parameter discrete monthly Strang-splitting profiling maximizing over ALL nuisance parameters INCLUDING $\sigma^2$:**
   - Replaced the previous 4-parameter fixed-$\sigma^2$ continuous-time-only profile calculation and 200-path Monte Carlo Strang-OPG estimate with deterministic (zero Monte Carlo noise) Chang–Cooper + 7-point Gauss–Hermite quadrature of Ditlevsen et al.'s discrete monthly ($\Delta = 1/12\text{ yr}$, $n = 1860$) 5-parameter Strang-splitting pseudo-likelihood (Eqs. 15–17), maximizing analytically over $\sigma^2$ via the closed-form population counterpart of Eq. (17) alongside $(A, m, \lambda_0)$, and cross-checking against the continuous-time Chang–Cooper Girsanov quadratic form.
   - Forward Fokker–Planck SSP probability intervals (Sec. 1D) are now evaluated at the 5-parameter profile-optimized $(A^*, m^*, \lambda_0^*, \sigma^{2*})$.

### Before / After Numbers (Request 1)

| Quantity | Previous Submission (4-param CT-FP, fixed $\sigma^2$, `dt=0.25 yr` + MC OPG) | Revised Submission (5-param discrete Strang incl. $\sigma^2$, zero-MC quadrature; CT-FP `dt=1/12 yr` cross-check) |
|---|---|---|
| Status labeling | Called "valid expected profile-likelihood CIs" without data-vs.-model distinction in title / comparison | Explicitly labeled **model-expected (Asimov) approximations, not empirical data CIs**, in title, Part A, Derivation, Verification, and Comparison |
| $\mathrm{VIF}_\beta$ ($\sqrt{\mathrm{VIF}_\beta}$) | `63.3` (`7.96x`, CT-FP) / `62.8` (`7.92x`, 200-path MC) | **`62.4` (`7.90x`, 5×5 Strang incl. $\sigma^2$; 4×4 block `62.4`; $\mathrm{Corr}(\hat\beta,\hat\sigma^2)=+0.0045$)** / `63.5` (`7.97x`, CT-FP) |
| $\mathrm{VIF}_{\sigma^2}$ ($\sqrt{\mathrm{VIF}_{\sigma^2}}$) | Not reported | **`1.2` (`1.11x`)** |
| Model-expected coverage of Table 1 66% / 90% slice CI | `9.5%–9.6%` / `16.4%` | **`9.6%` / `16.5%`** (5-param Strang) · `9.5%` / `16.4%` (CT-FP) |
| Profile $2\Delta\mathbb{E}[\ell]$ at `653.4 / 798.7 ppm` | `0.0454 / 0.0405` (CT-FP, fixed $\sigma^2$) | **`0.0459 / 0.0410`** (5-param Strang incl. $\sigma^2$, $59\times\text{--}66\times$ below slice `2.709 / 2.703`) · `0.0452 / 0.0404` (CT-FP) |
| Non-tipping Linear OU limit ($[\mathrm{CO}_2]_c \to +\infty$) | `2.367` (CT-FP, fixed $\sigma^2$) | **`2.395`** (5-param Strang, $\sigma^{2*}=22.512$, vs. fixed-$\sigma^2$ `2.396`) · `2.359` (CT-FP); all `< 2.706` |
| 66% model-expected profile interval for $[\mathrm{CO}_2]_c$ | `[538.1, 2376.5] ppm` | **`[538.5, 2332.1] ppm`** ($\sigma^{2*}=22.528, 22.531$) · `[537.9, 2390.1] ppm` (CT-FP) |
| 90% model-expected profile interval for $[\mathrm{CO}_2]_c$ | `[486.2 ppm, +∞)` | **`[486.5 ppm, +∞)`** ($\sigma^{2*}=22.507$; fixed-$\sigma^2$ `486.5 ppm`) · `[485.9 ppm, +∞)` (CT-FP) |
| SSP1-1.9 / SSP1-2.6 90% model-expected profile upper bound (<2100) | `58.6%` / `99.8%` | **`57.7%` (`57.65%`) / `99.7%` (`99.73%`)** (SSP2-4.5/3-7.0/5-8.5 unchanged: `[0.0%, 100.0%]`) |
| Theorem 2 Girsanov $D_{\mathrm{KL}}$ (monthly `dt=1/12 yr`) | `0.5916 nats` (`TV <= 0.6683`, Bayes error `>= 16.6%`) | **`0.5909 nats`** (`TV <= 0.6679`, Bayes error **`>= 16.6%`**) |

---

## Request 2

> *"2. In Theorem 4, Boerner et al. place the boundary crisis only somewhere between 360 and 460 ppm, so 2031.7 is not an established start date for the lag, and the fitted 1.0e-6 is about 40 times below Cini et al.'s 4.10e-5. Please justify the date and show how the lag depends on it, or withdraw the claim that this reconciles the two figures."*

### Revisions Made
1. **Withdrew the quantitative reconciliation claim:** Explicitly withdrew in Title, Result (Part A, Theorem 4), Derivation (Sec. 4), and Comparison with known results (Item 2) the prior claim that a 2-point lognormal fit from $t_c = 2031.7$ quantitatively reconciles Börner et al. (2025/2026) and Cini et al. (2026)'s $4.10\times 10^{-5}$ figure.
2. **Full `[360, 460] ppm` boundary-crisis sensitivity table across four parametric families:** Showed that Börner et al.'s `[360, 460] ppm` bracket maps to a $37.3\text{ yr}$ span of SSP5-8.5 crossing dates $t_c \in [1994.4, 2031.7]$ (so `2031.7` is only the upper endpoint at `460 ppm`), and quantified how both the implied median lag and the extrapolated pre-2100 tail probability vary across `[360, 460] ppm` and across Lognormal, Gamma, Gaussian, and Weibull 2-point fits to Cini et al.'s `(2150: 20.5%, 2200: 95.5%)` quantiles.
3. **Model-free delay proof & zero-lag crisis hazard test:** Replaced the overclaimed reconciliation with (i) the distribution-free onset-vs.-arrival inequality $P(T_{\mathrm{arr}}\le 2100)\le P(T_{\mathrm{onset}}\le 2100)$, (ii) model-free direct delay ratios inside Cini et al. Table 1 (no assumption on $t_c$ or lag family), and (iii) a quasi-steady power-law crisis hazard test $h(C) = A(C - C_c)^\gamma$ matched to constant `500` and `600 ppm`, proving that zero-lag equilibrium escape overpredicts $4.10\times 10^{-5}$ by $>2{,}500\times$ across the entire `[360, 460] ppm` bracket.

### Before / After Numbers (Request 2)

| Quantity | Previous Submission | Revised Submission |
|---|---|---|
| Claim about Börner et al. & Cini et al. | Claimed 2-point LN fit from `2031.7` (`1.02e-6`) "reconciles" Cini's `4.10e-5` | **Quantitative reconciliation claim explicitly withdrawn**; establishes qualitative onset-vs.-arrival distinction model-freely and proves 2-point tail extrapolation cannot predict `4.10e-5` |
| Crisis-crossing start date $t_c$ (SSP5-8.5) | Single point `2031.7` (at `460 ppm`) | Full bracket **`[1994.4, 2031.7]`** across `[360, 460] ppm` (SSP4-6.0: `[1994.4, 2034.6]`; SSP2-4.5: `[1994.4, 2034.9]`; SSP1-2.6: `[1994.4, 2040.4]`) |
| Implied median lag (LN fit to 2150/2200) | `132.7 yr` (single point) | **`170.4 yr` (`360 ppm`) to `132.7 yr` (`460 ppm`)** |
| Extrapolated $P(<2100)$ across `[360, 460] ppm` | `1.02e-6` (LN at `460 ppm` only) | **Lognormal:** `7.50e-6` (`5.5x` below) to `1.02e-6` (`40.3x` below) · **Gamma:** `3.61e-5` (`1.1x` below) to `1.22e-5` (`3.4x` below) · **Gaussian:** `4.14e-4` (`10.1x` above, $t_c$-independent) · **Weibull:** `6.11e-3` (`149x` above) to `3.96e-3` (`97x` above) |
| Model-free delay ratios inside Cini Table 1 | Not quantified | `SSP4-6.0 (<2200, 783.9 ppm)`: **`900x`** higher than `SSP5-8.5 (<2100, 1135.2 ppm)`; `SSP2-4.5 (<2200, 643.1 ppm)`: **`537x`** higher; constant `500 ppm` (150 yr): **`317x`** higher |
| Zero-lag quasi-steady hazard $P_{\text{SSP5-8.5}}(<2100)$ | Not computed | **`29.3%` (`360 ppm`, `7151x` Cini) to `10.3%` (`460 ppm`, `2514x` Cini)** — proves dynamical transit lag is essential |

---

## Additional Bibliographic & Precision Cleanups

- **Fixed all automated arXiv/PDF title mismatches** in `## Sources`:
  - `Dijkstra & van Westen (2026)` -> *"The Probability of an AMOC Collapse Onset in the Twenty-First Century"*
  - `van Westen, Börner & Dijkstra (2026, arXiv:2602.09964)` -> *"Failure to track a stable AMOC state under rapid climate change"*
  - `van Westen, Vanderborght & Dijkstra (2025, 10.5194/esd-16-2063-2025)` -> *"A saddle-node bifurcation may be causing the AMOC collapse in the Community Earth System Model"*
  - `R. Chapman, P. Ashwin, J. Baker & R. A. Wood (2024, arXiv:2405.10929)` -> *"Quantifying risk of a noise-induced AMOC collapse from northern and tropical Atlantic Ocean variability"* (corrected first author initials from `W. E.` to `R.`)
  - `Morr et al. (2026, arXiv:2604.20341)` -> *"Extrapolation from historical data cannot reliably predict the time of a potential AMOC collapse"*
- **Removed four uncited/unopened entries** from `## Sources` (`Alkhayuon et al. 2019`, `Smolders et al. 2024`, `Jacques-Dumas et al. 2024`, `arXiv:2612.29312`) so all 17 cited sources are directly opened primary PDFs.
- **Corrected equation reference** for `arXiv:2407.19909`: Eq. `(3b)`, p. 15 (was misreferenced as "Eq. 645") and p. 4 CESM buoyancy split (`47%` of `0.28 J kg^-1` = `0.132 J kg^-1`).
- **Removed unproved superlatives** ("exact" on numerical discretizations/regressions, "reconcile" on the 4-order-of-magnitude divergence) throughout `SOLUTION.md`.
