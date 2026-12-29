# Revision Summary for PC-000823 (Issue #11615)

This revision addresses all three numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11615`, updating `SOLUTION.md` and `verify.py` so that every mathematical scope condition, literature attribution, model-averaging decision, inter-site correlation sweep, and numerical entry is mutually consistent and reproduced cleanly by `python3 -W error verify.py` (exit code `0`, runtime $35.15\;\text{s}$).

---

## Response to Reviewer Point 1 — Restrict Theorem 1 to Spherically Symmetric Mantles, 3D Basal-Pile Counterexample, and Attribution to Šrámek et al. (2013) & Dye (2010)

**Reviewer request:**
> Restrict Theorem 1 to spherically symmetric mantles: remove LLVP piles and "distribution-free" for both bounds, and say that the intervals do not include lateral heterogeneity (for example, a basal pile with 10% of mantle mass and sixfold enrichment gives a detector above it about 1.16 times the homogeneous-mantle response), and credit Šrámek et al. 2013 (Sec. 4.2, and Dye 2010 as cited there) for the homogeneous and basal-layer limits and the PREM ratio 0.76 (given there for a basal layer of 10% of mantle mass), stating only what your depleted-mantle floor adds.

**Changes implemented:**
1. **Explicit spherical-symmetry restriction & removal of overbroad phrasing:**
   - Theorem 1 in `SOLUTION.md` (§Result, §Which open part, §Derivation §2, §Verification, §Comparison) and `verify.py` (Section 1) is now explicitly restricted to **spherically symmetric (1D radial) mantles** with radially non-increasing HPE profiles $a_X = a_X(r)$, $a_X'(r) \le 0$.
   - Removed all claims that Theorem 1 covers LLVP/LLSVP piles (including replacing the former `"LLVP-like basal 500 km"` 1D test profile in `verify.py` with `"1D 10%-mass basal (427 km EL)"`).
   - Removed every occurrence of `"distribution-free"` for both bounds across `SOLUTION.md` and `verify.py`.
   - Added a prominent scope note in `## Result` and explicit statements throughout `SOLUTION.md` that all Theorem 1 bounds and posterior credible intervals **do not include 3D lateral mantle heterogeneity**.
2. **Direct 3D lateral-heterogeneity counterexample computed in `verify.py`:**
   - Implemented exact 3D spherical-cap integration (`cap_g`, cross-checked against 32-point Gauss–Legendre angular quadrature to $< 10^{-11}$) for Šrámek et al.'s (2013, Sec. 4.3, Table 4) Model `P1`: a $1000\;\text{km}$-thick spherical-cap basal pile on the CMB ($r \in [3480, 4480]\;\text{km}$) containing $10\%$ of PREM mantle mass (half-angle $\theta_0 = 75.84^\circ$ on full PREM $[3480, 6346.6]\;\text{km}$; $74.79^\circ$ on the $80\;\text{km}$ LAB mantle $[3480, 6291]\;\text{km}$).
   - At sixfold enrichment ($E = 6.0$), a detector directly above the pile receives **$1.1525\times$** (full PREM; **$1.1697\times$** on $80\;\text{km}$ LAB; matching Šrámek et al. 2013 Table 4's $0.66/0.57 \approx 1.16\times$) the homogeneous-mantle response, and an antipodal detector receives **$0.7704\times$** ($0.7720\times$, matching $0.44/0.57 = 0.77\times$) — directly breaking the 1D homogeneous upper-response bound (and reaching $1.4574\times$ above / $0.3112\times$ antipodal as $E \to \infty$, violating both 1D bounds).
3. **Accurate credit to Šrámek et al. (2013) & Dye (2010) and modest statement of what our DM floor adds:**
   - Added **Dye (2010)** (*Earth Planet. Sci. Lett.* **297**, 1–9, `arXiv:1005.4465`, DOI: `10.1016/j.epsl.2010.06.012`) to `## Sources` and credited both **Šrámek et al. (2013, *EPSL* 361, 356–366, `arXiv:1207.0853`, Sec. 4.2)** and **Dye (2010, as cited therein)** for establishing the homogeneous upper-response limit, the basal-layer lower-response limit, and the PREM flux ratio **$0.76$** for a $10\%$-mass basal layer (verified directly in `verify.py` on PREM $[3480, 6346.6]\;\text{km}$, $M = 4.0024\times 10^{24}\;\text{kg}$: $r_{\text{top,EL}} = 3907.4\;\text{km}$, thickness $427.4\;\text{km}$, $g_{\text{EL,10\%}}/g_{\text{hom}} = 0.7621$).
   - Stated narrowly what Theorem 1 adds beyond those established 1D limits: (i) Chebyshev formalization of the homogeneous upper-response limit to arbitrary continuous radially non-increasing profiles $a_X'(r) \le 0$, and (ii) a closed-form *inverse* upper bound on $H_M$ from a pointwise MORB depleted-mantle floor $a_X(r) \ge a_{\text{DM,min},X}$ independent of enriched-layer thickness (tightening the pure-CMB upper bound by $0.63\;\text{TW}$ U+Th / $0.77\;\text{TW}$ +K at fixed $\mathrm{Th/U}$, and by **$0.71\;\text{TW}$** U+Th / **$0.87\;\text{TW}$** total $H_{\text{rad}}$ under MORB $\mathrm{Th/U}_{\text{DM}} = 2.47$ and BSE $^{40}\mathrm{K}$ mass balance).

---

## Response to Reviewer Point 2 — Correct `E2_SM22` vs. `E4_W20` Three-Site Fit Description & Include `E4_W20` in the Three-Site Model Average

**Reviewer request:**
> Correct the description of `E2_SM22` as the best three-site fit, since your own table gives `E4_W20` a lower chi-square (1.59/2 against 1.60/2 correlated, 0.78/2 uncorrelated), and either include `E4_W20` in the three-site model average and update the dependent numbers or give a reason for excluding it that applies to the three-site data.

**Changes implemented:**
1. **Corrected all descriptions of the 3-site goodness-of-fit ranking:**
   - Replaced every description of `E2_SM22` as the "best three-site fit" with the accurate statement that **`E4_W20` (LITHO1.0) achieves the lowest 3-site $\chi^2$ at every $\rho \in [0, 1]$** ($0.78/2$ vs. $1.39/2$ at $\rho = 0$; $1.01/2$ vs. $1.46/2$ at $\rho = 0.50$; $1.59/2$ vs. $1.60/2$ at $\rho = 1.0$, asserted in `verify.py`), while `E2_SM22` is the lowest-$\chi^2$ *site-refined* 3-site ensemble.
2. **Included `E4_W20` in our primary peer-reviewed 3-site model average (and updated all dependent numbers):**
   - Defined the primary peer-reviewed 3-site BMA as the equal-weight 4-ensemble average **`3-site BMA {E1, E2, E3, E4}`** (and symmetrically added **`4-site BMA {E1, E2, E3, E4}`** alongside the 3-ensemble site-refined / JULOC-I subset `{E1, E2, E3}` for full transparency).
   - **Old vs. new headline 3-site BMA numbers ($\rho = 1.0, \rho_H = 1.0$):**

| Quantity | Previous 3-Site BMA `{E1, E2, E3}` (excluded `E4_W20`) | **Revised Primary 3-Site BMA `{E1, E2, E3, E4}` (includes `E4_W20`)** | Revised 3-Site `{E1, E2, E3}` (side-by-side subset) |
|---|---|---|---|
| $S_M(\mathrm{U}+\mathrm{Th})$ [TNU] | $9.4^{+5.8}_{-5.0}$ | **$9.0^{+6.0}_{-5.2}$** | $9.5^{+5.5}_{-5.2}$ |
| $H_{\text{LS}}$ [TW] | $8.6^{+1.9}_{-1.6}$ | **$8.3^{+1.8}_{-1.5}$** | $8.6^{+1.8}_{-1.6}$ |
| $H_M(\mathrm{U}+\mathrm{Th})$ [TW] | $10.2^{+6.8}_{-6.0}$ | **$9.8^{+7.0}_{-6.1}$** | $10.2^{+6.8}_{-6.0}$ |
| $H_M(\mathrm{U}+\mathrm{Th}+\mathrm{K})$ [TW] | $12.8^{+8.3}_{-7.3}$ | **$12.3^{+8.5}_{-7.4}$** | $12.8^{+8.2}_{-7.3}$ |
| $H_{\text{K,BSE}}$ [TW] | $3.9^{+1.5}_{-1.2}$ | **$3.8^{+1.5}_{-1.3}$** | $3.9^{+1.5}_{-1.2}$ |
| **$H_{\text{rad}}$ [TW]** | $21.6^{+7.4}_{-6.4}$ $[12.3, 34.2]$ | **$21.0^{+7.7}_{-6.6}$** $[11.5, 33.9]$ | $21.6^{+7.4}_{-6.4}$ $[12.3, 34.2]$ |
| **$Q_{\text{prim}}$ [TW]** | $25.0^{+6.6}_{-7.7}$ $[12.0, 35.0]$ | **$25.7^{+6.8}_{-7.9}$** $[12.4, 35.8]$ | $25.0^{+6.6}_{-7.6}$ $[12.1, 35.0]$ |
| **$Q_{\text{sec,sens}}$ [TW]** | $19.7^{+6.8}_{-7.8}$ $[6.5, 30.0]$ | **$20.4^{+6.9}_{-8.0}$** $[6.9, 30.8]$ | $19.7^{+6.8}_{-7.8}$ $[6.6, 30.0]$ |
| **$Q_{S,\text{mantle}}$ [TW]** | $14.4^{+7.0}_{-8.0}$ $[0.9, 25.3]$ | **$15.1^{+7.2}_{-8.3}$** $[1.3, 26.1]$ | $14.5^{+7.0}_{-8.0}$ $[1.0, 25.3]$ |
| $UR_{\text{bulk}}$ / $UR_{\text{conv}}$ | $0.46^{+0.16}_{-0.14}$ / $0.36^{+0.20}_{-0.17}$ | **$0.45^{+0.17}_{-0.14}$** / **$0.35^{+0.20}_{-0.18}$** | $0.46^{+0.16}_{-0.14}$ / $0.36^{+0.19}_{-0.17}$ |
| $P(Q_{\text{prim}}>0)$ / $P(Q_{\text{sec,sens}}>0)$ / $P(Q_{S,\text{mantle}}>0)$ | $99.86\%$ / $99.17\%$ / $96.00\%$ | **$99.87\%$ / $99.21\%$ / $96.31\%$** | $99.87\%$ / $99.18\%$ / $96.07\%$ |
| BSE $z$ (Poor / Med / Rich) | $+1.40$ / $+0.34$ / $-1.26$ | **$+1.28$ / $+0.25$ / $-1.31$** | $+1.40$ / $+0.34$ / $-1.26$ |

   - On 4 sites (+JUNO preliminary), we likewise now include `4-site E4_W20` ($H_{\text{rad}} = 22.9^{+9.3}_{-8.0}\;\text{TW}$) and report both **`4-site BMA {E1..E4}`** ($H_{\text{rad}} = 24.9^{+7.7}_{-7.2}\;\text{TW}$, $Q_{\text{sec,sens}} = 16.5^{+7.6}_{-8.1}\;\text{TW}$) and **`4-site BMA {E1..E3}`** ($H_{\text{rad}} = 25.4^{+7.3}_{-6.7}\;\text{TW}$, $Q_{\text{sec,sens}} = 16.0^{+7.2}_{-7.8}\;\text{TW}$).

---

## Response to Reviewer Point 3 — Inter-Site Correlation Sensitivity ($\rho \in [0, 1]$) & Withdrawal of 99% South China Near-Field Claim

**Reviewer request:**
> State that the drop in mantle-signal significance and the four-site rejection of `E4_W20` assume fully correlated far-field crust and lithospheric mantle errors between sites and show how they vary with that correlation (in a simple check, at correlation 0.5 the `E1_LD26` significance is about 3.0 sigma rather than 2.65, and the `E4_W20` p-value about 0.04 rather than 0.01), and withdraw the statement that this confirms at 99% confidence that a global crust underpredicts the South China near field, because a joint goodness-of-fit test with a uniform mantle and a preliminary JUNO rate cannot identify which assumption fails.

**Changes implemented:**
1. **Explicit statement of the $\rho = 1.0$ assumption:** Every reference to the drop in `E1_LD26` significance (`3.43 sigma -> 2.65 sigma`) and the `E4_W20` 4-site $\chi^2$ (`p = 0.010`) now explicitly states that those endpoint values assume **fully correlated ($\rho = 1.0$) inter-site FFC and CLM errors**.
2. **Generalized Theorem 2 and full $\rho \in \{0.00, 0.25, 0.50, 0.75, 1.00\}$ sensitivity sweep (frequentist & Bayesian):**
   - Generalized Theorem 2 (linear GLS) to arbitrary $\rho \in [0, 1]$, proving strictly $d\,\mathrm{Var}_{\text{GLS}}(\hat{S}_M;\,\rho)/d\rho > 0$ and $\mathrm{Var}(\hat{H}_{\text{rad}};\,\rho, \rho_H) = \mathrm{Var}(\hat{H}_{\text{rad}};\,\rho, 0) - 2\rho_H\sqrt{\rho}\sum_r R_r(\rho)\sigma_{H_r}^2$.
   - Added a complete frequentist equi-correlation sweep across $\rho \in \{0.00, 0.25, 0.50, 0.75, 1.00\}$ for all four ensembles on both 3-site and 4-site datasets (`Table 5A` in `SOLUTION.md`, Section 4 in `verify.py`), directly reproducing the reviewer's $\rho = 0.50$ check:
     - **`E1_LD26` 4-site uniform-mantle significance (split-Gaussian):** $3.43\sigma$ ($\rho = 0.00$) $\to$ $3.20\sigma$ ($\rho = 0.25$) $\to$ **$3.00\sigma$ ($\rho = 0.50$)** $\to$ $2.82\sigma$ ($\rho = 0.75$) $\to$ $2.65\sigma$ ($\rho = 1.00$). (With KamLAND 2D profile: $3.04\sigma$ at $\rho = 0.50$, $2.71\sigma$ at $\rho = 1.00$; with log-normal priors: $2.46\sigma$ at $\rho = 0.50$, $1.97\sigma$ at $\rho = 1.00$.)
     - **`E4_W20` 4-site goodness-of-fit $\chi^2/3$ ($p$-value):** $6.61/3$ ($p = 0.085$, $\rho = 0.00$) $\to$ $7.32/3$ ($p = 0.062$, $\rho = 0.25$) $\to$ **$8.19/3$ ($p = 0.042$, $\rho = 0.50$)** $\to$ $9.33/3$ ($p = 0.025$, $\rho = 0.75$) $\to$ $11.39/3$ ($p = 0.010$, $\rho = 1.00$).
     - **`E4_W20` Jiangmen–Kamioka contrast ($\Delta S = 39.70\;\text{TNU}$):** $\pm 15.36\;\text{TNU}$ ($2.58\sigma$, $\rho = 0.00$) $\to$ $\pm 13.75\;\text{TNU}$ ($2.89\sigma$, $\rho = 0.50$) $\to$ $\pm 11.92\;\text{TNU}$ ($3.33\sigma$, $\rho = 1.00$).
   - Added a full Bayesian $\rho$-sweep (`Table 5B` in `SOLUTION.md`, Section 5C in `verify.py`) showing smooth behavior across $\rho \in [0, 1]$: `3-site BMA {E1..E4}` $H_{\text{rad}} = 21.4^{+8.0}_{-7.2}$ ($\rho=0$) $\to$ $21.3^{+7.6}_{-6.7}$ ($\rho=0.50$) $\to$ $21.0^{+7.7}_{-6.6}\;\text{TW}$ ($\rho=1.0$); `4-site BMA {E1..E4}` $H_{\text{rad}} = 26.2^{+7.7}_{-7.2}$ ($\rho=0$) $\to$ $25.6^{+7.5}_{-7.0}$ ($\rho=0.50$) $\to$ $24.9^{+7.7}_{-7.2}\;\text{TW}$ ($\rho=1.0$).
3. **Complete withdrawal of the 99% South China near-field confirmation claim:**
   - Withdrew completely the prior statement that the 4-site $\chi^2$ test "confirms at 99% confidence that a global crust underpredicts the South China near field."
   - Replaced it with the explicit statistical caveat that a joint 4-site goodness-of-fit test simultaneously assuming a spatially uniform mantle, a specific inter-site correlation $\rho$, LITHO1.0 lithospheric errors, and the preliminary JUNO 207.2-day rate ($73 \pm 11\;\text{TNU}$, preprint `arXiv:2609.37895`) **cannot uniquely identify which assumption fails** (South China near-field crust, 3D lateral mantle heterogeneity, overestimated $\rho$, or preliminary JUNO systematics/statistics).

---

## Additional Verification & Citation Improvements

- Added direct citation to **JUNO Collaboration (2026)** (`arXiv:2609.37895`, 207.2-day preprint reporting the preliminary $73 \pm 11\;\text{TNU}$ geoneutrino rate and updated $\sin^2\theta_{12} = 0.3036 \pm 0.0064$) and audited its $+0.76\%$ $\langle P_{ee}\rangle_{\text{vac}}$ shift ($-0.34\;\text{TW}$ on 3-site `E2_SM22`, $-0.43\;\text{TW}$ on 4-site `E1_LD26`).
- Accelerated `verify.py` via analytical subgradients in frequentist profiling and chunked likelihood evaluation, running all 11 automated assertion suites cleanly in **$35.15\;\text{s}$** under `python3 -W error` (exit code `0`).
