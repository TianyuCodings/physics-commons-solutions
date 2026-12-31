# Changes in Response to Review on Issue #11726 (PC-002791)

Below we quote all three reviewer requests from issue `#11726` verbatim and document the exact revisions made in `SOLUTION.md` and `verify.py`.

---

## Request 1

> 1. Please calibrate the half-sky result against end-to-end simulations that include aberration (or refit de-aberrated maps) with the same pipeline, or else present it as a model-based indication rather than a resolution: your analytic covariance is not validated, and for a cosine fit it gives dipole scatter about 1.3 to 1.8 times smaller than the Yeung and Chu FFP8 simulations as you digitised and rescaled them, and the Fosalba and Gaztañaga recalibration likewise uses Planck parameter correlations as a stand-in for those of their disc maps.

### How Addressed
1. **Reframed epistemic status as a model-based indication (`partial result`) rather than a full end-to-end resolution**:
   - **H1 title**: Changed from `# PC-002791: Resolution of Claimed Directional \Lambda CDM Parameter Anisotropies in Planck CMB Maps` (and prior issue title `...Solution: ...traced to...`) to `# PC-002791: Model-Based Recalibration of Directional \Lambda CDM Parameter Variations in Planck CMB Maps`.
   - **`## Claim`**: Downgraded from `` `improvement of the published record` `` to `` `partial result` ``.
   - **`## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`**: Explicitly separated exact algebraic/kinematic facts (conformal Lorentz aberration formula, Planck 2018 VIII FFP8 omission erratum, FG2021 algebraic $+d$ shift identity) from unvalidated model-based calibrations, and clearly stated that full end-to-end pipeline calibration (refitting de-aberrated Planck maps or calibrating against aberrated FFP10/NPIPE simulations through Yeung & Chu's `PolSpice`+`CosmoMC` pipeline, and running noisy end-to-end disc-map simulations for FG2021) remains open.
2. **Explicit quantitative audit of the analytic overlap covariance shortfall vs. Yeung & Chu FFP8 simulations (`verify.py` Part 1 & `SOLUTION.md` Table 1)**:
   - Added an explicit comparison showing that at $|b|>20^\circ$ our idealized OLS cosine-fit scatter $(0.7642, 0.7643, 1.0567)\,\sigma_f$ at $N_{\mathrm{side}}=2$ (and $(0.8119, 0.8125, 1.1117)\,\sigma_f$ at $N_{\mathrm{side}}=1$) is **$1.27\text{--}1.77\times$ smaller** (exact ratios $\boldsymbol{\kappa} = [1.374, 1.269, 1.766]$ at $N_{\mathrm{side}}=2$; $[1.383, 1.277, 1.749]$ at $N_{\mathrm{side}}=1$) than Yeung & Chu's digitized and rescaled Fig. 6 FFP8 scatter $(1.0499, 0.9703, 1.8657)\,\sigma_f$ ($(1.1230, 1.0379, 1.9440)\,\sigma_f$ at $N_{\mathrm{side}}=1$).
   - Added an empirically **FFP8-rescaled physical-GLS covariance** ($\mathbf{\Sigma}_{d,\mathrm{resc}} = \mathrm{diag}(\boldsymbol{\kappa})\,\mathbf{F}_h^{-1}\,\mathrm{diag}(\boldsymbol{\kappa})$) alongside our analytic overlap covariance, Yeung & Chu's digitized FFP8 scatter, and Table I diagonal errors (`verify.py` Part 2c & `SOLUTION.md` Table 2): under FFP8-rescaled covariance, $100\theta_{\mathrm{MC}}$ moves from raw $\chi^2_3 = 6.18$ ($p = 0.1032$) to aberration-subtracted $\chi^2_3 = 2.13$ ($p = 0.5460$), and the 5-parameter 15-d.o.f. test moves from $11.98$ ($p = 0.6808$) to $8.82$ ($p = 0.8866$).
   - Added a **synthetic harmonic-space ($a_{\ell m}, L_{\max}=120$, $N_{\mathrm{iso}}=200$, $N_{\mathrm{aber}}=60$) masked half-sky + exact Solar-aberration ($\beta = 1.23357\times 10^{-3}$) Monte Carlo** (`verify.py` Part 2e): verifies that on pure cosmic-variance Gaussian skies the overlap geometry tracks dipole scatter within $\sim 3\text{--}4\%$ (OLS cosine equatorial ratio $1.030$, $z$ ratio $0.989$; physical GLS equatorial ratio $1.029$, $z$ ratio $0.989$) and reproduces map-level Lorentz aberration shifts to $r = 0.9989$ (amplitude ratio $0.947$), showing that the $1.27\text{--}1.77\times$ FFP8 excess stems from real Planck-pipeline effects omitted from the idealized model (multi-frequency T66/T57/T47 masks, anisotropic noise, `PolSpice`, `CosmoMC` nuisances, and Yeung & Chu's Nott–Dunsmuir two-pole GP covariance estimator).
3. **Explicit stand-in disclosure and 6-model Wishart sensitivity sweep for Fosalba & Gaztañaga (2021) (`verify.py` Part 4e & `SOLUTION.md` Table 5)**:
   - Explicitly noted everywhere that full-sky Planck 2018 TT correlations ($\mathbf{R}_{\mathrm{FG}}$) are used as a **model stand-in** for FG2021's $60^\circ$-disc map correlations (and similarly Planck 2018 TTTEEE/TT correlations are a stand-in in the PR4 look-elsewhere calculation).
   - Expanded the combined $d=10$ Wishart check ($N_{\mathrm{sim}}=300$, $50{,}000$ common-random-number ensembles) from 2 correlation matrices ($\mathbf{I}_5$, $\mathbf{R}_{\mathrm{FG}}$) to **6 stand-in correlation and mask structures**:
     - Independent $\mathbf{R}=\mathbf{I}_5$: $p_W(N=300) = 3.68\times 10^{-3}$ ($1.18\times 10^6\times$),
     - Half-correlated $0.5\mathbf{R}_{\mathrm{FG}}+0.5\mathbf{I}_5$: $5.10\times 10^{-3}$ ($1.64\times 10^6\times$),
     - Planck TT marginalized (free $\tau,\mathrm{cal}$): $4.74\times 10^{-3}$ ($1.52\times 10^6\times$),
     - Planck TT fixed $(\tau,\mathrm{cal})$ $\mathbf{R}_{\mathrm{FG}}$: $5.56\times 10^{-3}$ ($1.79\times 10^6\times$; previous run with independent RNG seed gave $5.24\times 10^{-3}$),
     - Strong disc-like ($90\%$ PC1 $+ 10\%\,\mathbf{I}_5$): $6.16\times 10^{-3}$ ($1.98\times 10^6\times$),
     - Masked $f_{\mathrm{sky}}=0.76$ Galactic-bulge mode coupling $+\,\mathbf{R}_{\mathrm{FG}}$: $7.06\times 10^{-3}$ ($2.27\times 10^6\times$).

---

## Request 2

> 2. Please limit the aberration claim to what the calculation shows: aberration is subtracted only from theta_MC (the other half-sky parameters are consistent under your covariance without it), and the remaining theta_MC dipole has p of about 0.02 with Yeung and Chu's Table I errors (taken as diagonal), about 0.12 to 0.16 with their simulation scatter and 0.21 with your model, while your nested Bayes factor at a prior width of 2 sigma is 1.01, which is neutral.

### How Addressed
1. **Restricted aberration claim strictly to $100\theta_{\mathrm{MC}}$**:
   - Explicitly stated in `## Result`, `## Derivation`, `## Verification`, and `## Comparison with known results` that kinematic aberration is subtracted **only from $100\theta_{\mathrm{MC}}$**, and that the other five half-sky parameters ($\Omega_b h^2, \Omega_c h^2, n_s, H_0, A_s e^{-2\tau}$) are already consistent with isotropy without aberration subtraction ($p = 0.065\text{--}0.224$ under the analytic overlap model, $p = 0.234\text{--}0.470$ under FFP8-rescaled covariance, and $p = 0.112\text{--}0.691$ under Yeung & Chu's Table I diagonal errors; verified in `verify.py` Part 2d).
2. **Reported all residual $100\theta_{\mathrm{MC}}$ $p$-values side-by-side without cherry-picking (`verify.py` Part 2c & `SOLUTION.md` Table 2)**:
   - Yeung & Chu Table I dipole with **Table I errors (diagonal)**: residual $\chi^2_3 = 9.54$, **$p = 0.0229$** ($\approx 0.02$) for direct $\mathbf{d}_{h,\mathrm{aber}}$ subtraction ($p = 0.0143$ with masked-OLS response $\mathbf{M}_{\mathrm{ols}}\mathbf{d}_{h,\mathrm{aber}}$).
   - Yeung & Chu Table I dipole with **digitized Fig. 6 FFP8 scatter (diagonal)**: residual $\chi^2_3 = 5.83$, **$p = 0.1202$** ($N_{\mathrm{side}}=1\to 2$ rescaled) and $\chi^2_3 = 5.12$, **$p = 0.1635$** (direct $N_{\mathrm{side}}=1$) for direct subtraction ($p = 0.0886\text{--}0.1265$ with masked-OLS response).
   - **Idealized analytic physical masked-hemisphere model ($|b|>20^\circ$)**: residual $\chi^2_3 = 4.49$, **$p = 0.2127$** ($\approx 0.21$; $p = 0.1895\text{--}0.2500$ across masks $|b|>15^\circ\text{--}30^\circ$ and Planck-bulge).
   - **FFP8-rescaled physical-GLS covariance**: residual $\chi^2_3 = 2.13$, **$p = 0.5460$**.
3. **Removed overstatement of Bayes-factor evidence for isotropy**:
   - Replaced the previous claim that the nested Bayes factor "favors isotropy across all prior widths $[-2,2]$ to $[-8,8]\sigma_f$" with the explicit statement that at a dipole prior width of **$2\sigma_f$**, the nested Bayes factor is **$K_{\mathrm{nest}} = 1.01$** under the analytic model (**neutral / inconclusive**, with non-nested $K_{\mathrm{nn}} = 0.34$), and is $K_{\mathrm{nest}} = 0.13$ (Table I diag) and $0.47\text{--}0.59$ (FFP8 diag) at $2\sigma_f$. Reported the full prior-width progression across $L_d = 2, 3, 4, 6\,\sigma_f$ for every error model in Table 2 (rising to $K_{\mathrm{nest}} = 1.02\text{--}1.25$ for FFP8 diag and $4.84$ for the analytic model at $L_d = 4\sigma_f$).

---

## Request 3

> 3. Please correct the description of Planck PR4 (arXiv:2504.05597): the 11.5 sigma H0 and 19.6 sigma A_s mean-field dipoles are your own projections, not detections reported there; that paper reports a dipolar A_s mean field aligned with the CMB dipole, says Doppler boosting is a contributing factor, and subtracts the mean field.

### How Addressed
- Verified directly against the downloaded LaTeX source of `arXiv:2504.05597` (`3.Results.tex` Sec. 3.2 & Fig. 14 `Mean_Field_As.png`; `4.Conclusions.tex`).
- Corrected every description of `arXiv:2504.05597` across `SOLUTION.md` (`## Result`, `## Derivation` Sec. 3, Table 3, `## Comparison with known results`) and `verify.py` (Part 3):
  - **Before**: Claimed PR4 "explicitly detect and subtract the $11.5\sigma$ $H_0$ aberration and $19.6\sigma$ $A_s$ modulation mean-field dipoles" (Comparison) and labeled both as "Detected & removed in 600-sim mean field" (Table 2).
  - **After**: Accurately states that `arXiv:2504.05597` uses 600 NPIPE/FFP10 E2E simulations, **reports a dipolar $A_s$ mean field aligned with the CMB dipole** (Sec. 3.2, Fig. 14 left), **states that Doppler boosting is a contributing factor** to the observed bias, plots the five parameter mean-field dipole directions in Fig. 14 right (without reporting an $H_0$ aberration detection or mean-field SNRs), and **subtracts the simulation mean field** prior to fitting dipoles. Explicitly labels the **$11.5\sigma$ ($H_0$)** and **$19.6\sigma$ ($A_s$)** (and $57.2\sigma$ counterfactual $100\theta_{\mathrm{MC}}$) values everywhere as **our own zero-free-parameter Fisher/model projections** for 600 FFP10-like realizations, not detections reported in `arXiv:2504.05597`.
- Also updated the PR4 Monte Carlo look-elsewhere table (`SOLUTION.md` Table 6) to match the exact deterministic output of the updated `verify.py` ($N_{\mathrm{eff}} = 3.45$, $p_{\mathrm{global}} = 2.85\%$ for fixed-$\tau$ $A_s$, $4.90\%$ for $\ell_{\max}^{EE}=1000$, $6.35\%$ for free-$\tau$ $A_s e^{-2\tau}$, $8.37\%$ for $\ell_{\min}=62$, correlated Fisher combined $5.60\%$ TTTEEE / $63.45\%$ Only T), and corrected the `2506.14878` citation in `## Comparison with known results` to clarify that $p = 0.66$ is for the combined SNe+CMB isotropy test.

---

## Verification Summary
- Ran `verify.py` under both default (`62–98 s`) and `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4` (`122.70 s`) environments: exit code `0`, all assertions pass, bit-for-bit identical numerical outputs across both runs, and every number in `SOLUTION.md` and `CHANGES.md` matches `verify.py` stdout.
