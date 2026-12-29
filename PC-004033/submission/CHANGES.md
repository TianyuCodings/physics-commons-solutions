# Revision Log for PC-004033 (GitHub Issue #11917)

This document details every change made to `/workspace/submission/PC-004033/SOLUTION.md` and `/workspace/submission/PC-004033/verify.py` in direct response to all three reviewer requests on [Issue #11917](https://github.com/OpenRSI-Foundation/physics-commons/issues/11917). Every old and new numerical value below is reproduced directly by running `python3 /workspace/submission/PC-004033/verify.py`.

---

## Reviewer Request 1: Withdraw or Rebuild the Asymmetry Claim & Its p-Values

### Reviewer Critique
- He II $\lambda 4686$ is flagged `Y` in all $39/39$ flashers, so the `He I + He II` count is simply the `He I` count, and `C III + C IV` rests on only 3 objects.
- The prior result depended on an unexplained $\pm 0.15$ d tolerance: at $\pm 0.30$ d, the prior grid-averaged test gives $p = 0.014\text{--}0.044$ (He) and $0.21\text{--}0.26$ (C); at $\pm 0.50$ d, $p = 0.05\text{--}0.19$ (He) and $0.71\text{--}0.74$ (C).
- A valid test requires a justified timing uncertainty and a comparison against models consistent with each object rather than a uniform average over the grid.

### Actions Taken
1. **Complete withdrawal of the asymmetry claim and its p-values**: Removed all claims of a "proof" or "population-level spectroscopic evidence" for CSM asymmetry from `SOLUTION.md` (`## Result` item 1, `## Which open part` item 3, `## Derivation` §2, `## Verification`, and `## Comparison with known results`).
2. **Full audit of JG+24 (`arXiv:2403.02382`, Tables 1, 2, 9) flags and published $\sigma_{t_0}$**:
   - Explicitly recorded that `He II = Y` in $39/39$ flashers by sample selection, that `He I` ($9/38$, all $9/9$ in Class 1) includes $5$ marginal (`Y^c`) detections leaving only $4$ firm `Y` detections, and that `C III + C IV` ($3/38$) includes $2$ marginal (`Y^c`) detections leaving only **$1$ firm `Y+Y` object** (`SN 2020pni`).
   - Extracted published explosion-epoch uncertainties $\sigma_{t_0}$ for all $39$ flashers directly from `2403.02382` Table 2 (median $0.60$ d, IQR $[0.40, 1.10]$ d, range $[0.02, 3.00]$ d).
3. **Rebuilt as an object-consistent, $\sigma_{t_0}$-marginalized Poisson-binomial audit**:
   - In `verify.py` (Part 1) and `SOLUTION.md` (`## Derivation` §2), each SN $i$ is weighted across the 27 `2510.17676` models by its 4-observable likelihood (using $\sqrt{t_{\rm off}^{\rm HeII} t_{\rm IIn}^{\rm ub}}$ for the 23 $\le$ models and $>15$ d survival probability for the 4 censored models), marginalized over $\mathcal{N}(t_{{\rm spec},i}, \sigma_{t_0,i}^2)$ conditioned on He II visibility, and tested via Poisson-binomial tail probabilities across CMFGEN snapshot tolerances $\Delta t_{\rm snap} \in \{0.00, 0.15, 0.25, 0.50\}$ d for both all (`Y`+`Y^c`) and firm (`Y`) detections.
   - Retained the robust conclusion on marginal C/N rates at fixed RSG composition ($X_{\rm N}/X_{\rm C}=1.50$), which resolves Issue #10308 Critique #3, and Boian & Groh (2020; $N=17$) CMFGEN CNO-enrichment posteriors.

### Old vs. New Numbers (`SOLUTION.md` §Result item 1, §Derivation §2; `verify.py` Part 1)

| Quantity / Test | Previous Submission (Withdrawn) | Revised Submission (`verify.py` Part 1) |
| :--- | :--- | :--- |
| Prior grid-averaged tolerance scan (`Mdot<=0.01` / `All 27`) | Only $\pm 0.15$ d reported: He $p = 4.89\times 10^{-4}$ / $6.04\times 10^{-4}$; C $p = 0$ / $1.50\times 10^{-3}$ | Documented fragility & withdrawn: at $\pm 0.30$ d, He $p = 0.0144$ / $0.0438$, C $p = 0.206$ / $0.263$; at $\pm 0.50$ d, He $p = 0.0541$ / $0.191$, C $p = 0.709$ / $0.740$ |
| JG+24 firm vs. marginal flag audit | Not separated (`9/38`, `3/38` treated as firm) | `He II` $39/39$ (selection); `He I` $9/38$ ($4$ firm `Y`, $5$ marginal `Y^c`); `C III+C IV` $3/38$ ($1$ firm `Y+Y` [`2020pni`], $2$ marginal `Y^c`); $\sigma_{t_0}$ med $= 0.60$ d (IQR $[0.40, 1.10]$ d) |
| Object-consistent + $\sigma_{t_0}$ firm-detection p-values | Not computed | `He I` ($4/38$): $p = 0.212$ ($\pm 0.00$ d), $0.691$ ($\pm 0.15$ d), $0.861$ ($\pm 0.25$ d), $0.979$ ($\pm 0.50$ d); `C III+C IV` ($1/38$): $p = 0.981\text{--}0.998$ (fully consistent with 1D models) |
| Object-consistent + $\sigma_{t_0}$ all-detection p-values | Not computed | `He I` ($9/38$): $p = 1.34\times 10^{-5}$ ($\pm 0.00$ d), $7.08\times 10^{-3}$ ($\pm 0.15$ d), $0.0428$ ($\pm 0.25$ d), $0.289$ ($\pm 0.50$ d); `C III+C IV` ($3/38$): $p = 2.79\times 10^{-3}$, $0.0469$, $0.177$, $0.658$ |
| Marginal C/N rates (object-consistent, $\pm 0.00\text{--}0.25$ d) | Grid-averaged $\pm 0.15$ d: C III $10.3\%$, C IV $55.3\%$, N III–C III $50.8\%$ | C III $10.8\%\text{--}16.7\%$ (obs $10.5\%$); C IV $49.9\%\text{--}61.5\%$ (obs $53.8\%$); N III–C III $34.5\%\text{--}45.9\%$ (obs $51.3\%$; $54.6\%$ at $\pm 0.50$ d) |
| Population-level asymmetry claim | Claimed as statistically significant evidence | **Withdrawn** (JG+24 optical line-coexistence counts do not establish population-level asymmetry) |

---

## Reviewer Request 2: Withdraw/Reword Hinds et al. "Falsification" and JG+24 "Refutation"; Respect `2510.17676` Table 3 `<=` Upper Limits & Structural $R_{\rm phot}$ Scaling

### Reviewer Critique
- `23/28` vs. `10/14` (Fisher $p = 0.45$) does not show that the Hinds et al. threshold fails to discriminate, and the rank test shows the masses differ (MW $p = 0.021$, AUC $= 0.72$).
- JG+24's $t_{\rm IIn} \approx 3.8\,(\dot{M}/10^{-2})$ d relation is stated for a single-explosion-model grid, so misfit on a different grid does not refute it on its own grid.
- The tight $R_{\rm phot}$ law should be presented as largely expected from the model definition (IIn phase = while optically thick unshocked CSM remains, $R_{\rm phot}$ = its initial photosphere).
- Table 3 of `arXiv:2510.17676` gives all 23 finite IIn-phase durations as upper limits ($\le$), not point measurements.

### Actions Taken
1. **Rebalanced Hinds et al. (2025) audit (`SOLUTION.md` §Result item 2, §Derivation §3, §Comparison; `verify.py` Part 2)**:
   - Removed all `"falsification"` and `"null binary discrimination"` claims.
   - Foregrounded the **positive continuous rank separation** (median $M_{\rm CSM}=0.0463$ vs. $0.0091\,M_\odot$, MW $p = 0.0210$, AUC $= 0.722$; on $t_{25\_75}\le 5$ d, MW $p = 0.0031$, AUC $= 0.797$) and the high-mass regime $M_{\rm CSM} > 0.03686\,M_\odot$ ($14/28 = 50.0\%$ flashers vs. $0/14$ flash-free SNe, Fisher $p = 0.0012$; volumetric $13.98\%$ `Weight_g` / $16.72\%$ `Weight_r`, consistent with Bruch+23 sustained flasher bounds).
   - Scoped the $10^{-2.5}\,M_\odot$ binary cut honestly as a low-power $2\times 2$ test (Fisher $p = 0.4508$, OR $= 1.81$, 95% CI $[0.29, 10.57]$) that does not demonstrate zero discrimination, while documenting the $71.4\%$ ($10/14$, 95% CP CI $[41.9\%, 91.6\%]$) spectroscopic false-positive rate and the cross-model tension between M23 STELLA masses and `2510.17676` $s=2$ He II windows ($9/10$ flash-free spectra bracketed inside $[t_{\rm on}^{\rm HeII}, t_{\rm off}^{\rm HeII}(1.8\,\mathrm{foe})]$).
   - Retained the two self-contained catalog diagnostics: the $97.91\times$ polynomial-stitch cliff at $t_{25\_75}=5.0$ d (MW $p = 1.20\times 10^{-4}$, Fisher $p = 6.66\times 10^{-6}$, 3 misclassified Class 1 flashers) and $1/V_{\max}$ weight concentration ($\mathrm{ESS}_g = 33.55/377 = 8.90\%$, top-3 $25.47\%$, dusty share $24.61\%$, bootstrap 68% CI $[30.90\%, 44.48\%]$).
2. **Rescoped JG+24 `3.8 Mdot` comparison (`SOLUTION.md` §Result item 1, §Derivation §1, §Comparison; `verify.py` Part 1)**:
   - Removed all `"refutes"` / `"refutation"` claims.
   - Explicitly quoted JG+24 Sec. 4.1 scoping $t_{\rm IIn} \approx 3.8\,(\dot{M}/10^{-2})$ d to their single-explosion-model ($E_{\rm kin}=1.2$ foe) grid, verified its internal scatter across JG+24's own 14 uncensored `tab:models` entries ($\mathrm{RMSE} = 0.324$ dex), and framed the $\mathrm{RMSE} = 0.704$ dex (max $15.2\times$) scatter on `2510.17676` strictly as **cross-grid systematic sensitivity** when $E_{\rm kin}$ and $R_{\rm CSM}$ vary independently.
   - Added an explicit caveat that `2510.17676` evaluates $V_{\rm ej,max}$ at $15$ d while JG+24 measures $V_{\max}$ at $50\pm 10$ d (motivating both 4-obs and 3-obs inversions).
3. **Respected `2510.17676` Table 3 $\le$ upper limits and framed $R_{\rm phot}$ scaling as structurally expected (`SOLUTION.md` §Result item 1, §Derivation §1; `verify.py` Part 1)**:
   - Explicitly noted that all 23 finite durations in Table 3 are upper limits ($\le t_{\rm IIn}^{\rm ub}$) and 4 are $>15.0$ d.
   - Explicitly explained that the tight $t_{\rm IIn}(R_{\rm phot})$ scaling is largely expected from the model definition (IIn phase = optically thick unshocked CSM; $R_{\rm phot}$ = initial electron-scattering photosphere) combined with Chevalier (1982) self-similar kinematics.
   - Replaced OLS point-measurement regression with an **all-27-model interval/right-censored Gaussian MLE** using $[t_{\rm off}^{\rm HeII}, t_{\rm IIn}^{\rm ub}]$ + $(15\,\mathrm{d}, \infty)$ as primary (plus $[t_{\rm last}, t_{\rm IIn}^{\rm ub}]$ and 23-model $\le$ OLS as explicit sensitivity checks), and propagated the all-27 censored calibration through the 39-SN Bayesian inversion and Hinds+25 cross-model check.

### Old vs. New Numbers (`SOLUTION.md` §Result items 1–2, §Derivation §§1, 3; `verify.py` Parts 1–2)

| Quantity / Metric | Previous Submission | Revised Submission (`verify.py` Parts 1–2) |
| :--- | :--- | :--- |
| $t_{\rm IIn}(R_{\rm phot})$ scaling | 23-model OLS (treating $\le$ as point values): $6.286$ d, $(-0.539, +0.135, +1.133)$, $\mathrm{RMSE}=0.018$ dex | **All-27 IV-MLE** $[t_{\rm off}^{\rm HeII}, \mathrm{ub}] + >15$ d: **$6.061$ d, $(-0.502, +0.138, +1.130)$**, $\sigma = 0.019$ dex (check $[t_{\rm last}, \mathrm{ub}]$: $6.110$ d, $(-0.502, +0.139, +1.129)$, $\sigma = 0.016$ dex; OLS on 23 $\le$ bounds retained for comparison). Framed as structurally expected. |
| 4 censored ($>15$ d) $R_{\rm phot}$ predictions | $17.42, 28.12, 19.36, 15.56$ d (OLS) | **$16.34, 26.50, 18.71, 15.26$ d** (all-27 IV-MLE; all $4/4 > 15$ d) |
| $t_{\rm IIn}(R_{\rm CSM})$ scaling | 23-model OLS: $5.521$ d, $(-0.493, +0.265, +0.847)$, $\mathrm{RMSE}=0.077$ dex | **All-27 IV-MLE** $[t_{\rm off}^{\rm HeII}, \mathrm{ub}] + >15$ d: **$5.365$ d, $(-0.473, +0.285, +0.864)$**, $\sigma = 0.084$ dex (check $[t_{\rm last}, \mathrm{ub}]$: $5.531$ d, $(-0.458, +0.289, +0.886)$) |
| JG+24 $t_{\rm IIn}=3.8(\dot{M}/10^{-2})$ d | Framed as "refuted" ($\mathrm{RMSE}=0.704$ dex on `2510.17676`) | Framed as **cross-grid sensitivity**: $\mathrm{RMSE}=0.324$ dex on JG+24's own 14-model fixed-$E$ grid vs. $0.704$ dex ($15.2\times$ max) on orthogonal 3D `2510.17676` grid |
| Jacobian cond. (3-obs / 4-obs) | $13.88$ ($\det = -0.1913$) / $8.48$ | **$13.64$ ($\det = -0.1970$) / $8.44$** (primary `IV_27`) |
| JG+24 4-obs inversion (Class 1 / 2 / 3) | $R = 8.91/6.31/8.91\times 10^{14}$, $\log\dot{M} = -1.85/-2.20/-2.80$, $M_{\rm CSM} = 0.071/0.033/0.012\,M_\odot$ | Primary `IV_27`: $R = 9.46/6.31/8.91\times 10^{14}$, $\log\dot{M} = -1.85/-2.15/-2.80$, $M_{\rm CSM} = 0.071/0.033/0.012\,M_\odot$; `SN 2018zd` $M_{\rm CSM}=0.240\,M_\odot$, $M_{\rm CDS,1D}=0.262\,M_\odot$ (vs. $0.266\,M_\odot$); 3-obs $M_{\rm CDS,JG}/M_{\rm CDS,1D} = 0.42$ (IQR $0.20\text{--}0.94$, vs. $0.43$) |
| Hinds+25 spectroscopic cross-match ($N=42$) | Framed as "falsification" / "null binary discrimination" ($p=0.4508$) | Balanced framing: **positive rank separation** (med $0.0463$ vs. $0.0091\,M_\odot$, MW $p=0.0210$, AUC $=0.722$; $>0.03686\,M_\odot$: $14/28$ vs. $0/14$, Fisher $p=0.0012$, vol $13.98\%\text{--}16.72\%$); $10^{-2.5}\,M_\odot$ cut low-power (OR $=1.81\,[0.29, 10.57]$, Fisher $p=0.4508$) with high FPR ($10/14=71.4\%\,[41.9\%, 91.6\%]$) and cross-model STELLA vs. `2510.17676` $s=2$ tension ($9/10$ bracketed; $t_{\rm IIn}=2.78\text{--}5.53$ d) |

---

## Reviewer Request 3: Withdraw the 15–35% Debiased Stripped-Envelope Incidence or Replace Estimator & Validate Simulations

### Reviewer Critique
- Dividing $14/192$ by $\bar{\epsilon}$ is not a valid per-object completeness correction.
- The true per-object Horvitz-Thompson form $\frac{1}{192}\sum 1/\epsilon_i$ gives $\approx 195\%$ ($2$ d) and $\approx 290\%$ ($3$ d) for KK24, and diverges for Piro+21 because one detected object has zero simulated efficiency.
- Detected events being nearly undetectable in the simulation demonstrates that the assumed light-curve or population model does not describe the sample.

### Actions Taken
1. **Complete withdrawal of the 15–35% debiased stripped-envelope incidence**: Removed `15.3%–22.4%` (KK24) and `25.0%–34.9%` (Piro+21) from all results, tables, and conclusions in `SOLUTION.md` (`## Result` item 4, `## Which open part` item 4, `## Derivation` §§5–6, `## Comparison with known results`).
2. **Exact reproduction and root-cause validation diagnosis (`SOLUTION.md` §Derivation §5.2; `verify.py` Part 4)**:
   - Reproduced both the withdrawn naive ratios (`Piro 25.0%–34.9%`, `KK24 15.3%–22.4%`) and the reviewer's Horvitz-Thompson failure check (`Piro+21`: `SN 2021nng` has $\epsilon = 0$, diverging; `KK24(oom_csmbo)`: `194.6%` at $2$ d and `289.9%` at $3$ d).
   - Identified the three physical and survey causes of the mismatch directly from Das et al. (2024; `arXiv:2306.04698`) verbatim tables:
     1. `table_oom_csmbo` is **optically thin ($\tau_0 < 1$) in $13/14$ SNe** ($\min = 8.73\times 10^{-5}$ for `2018lqo`, median $0.037$, $\max = 1.90$ for `2020bvc`), violating KK24's optically thick ($\tau_0 \gtrsim 30$) breakout assumption (and Das et al. Sec. 4.2 themselves disfavor pure CSM-breakout for these events).
     2. Das et al.'s $192$-SN denominator mixes flux-limited BTS with volume-limited CLU ($6/14$ detected SCE SNe are faint low-$M_{\rm ej}$ CLU-like Ib SNe with $M_{r2}\in [-16.4, -14.8]$ mag; $M_{r1}$–$M_{r2}$ Pearson $r=0.89$, $p=1.81\times 10^{-5}$), and `SN 2021nng` ($M_{\rm ext}=1.88\,M_\odot$, true $\Delta t_{12}=45$ d, $\tau_m=38.8$ d) blends into a generic $17$ d $^{56}\mathrm{Ni}$ rise when uncorrelated BTS parameters are assumed.
     3. Das et al. rely on $3\sigma$ forced photometry plus multi-telescope follow-up and visual inspection, and do not publish redshifts, peak magnitudes, or cadences for the 178 non-detected denominator SNe—making a single population-integrated debiased total rate unidentifiable from published data alone.
3. **Retained strictly empirical rates + illustrative valid-domain single-point visibility maps (`SOLUTION.md` §Result item 4, §Derivation §§5.1, 5.3; `verify.py` Part 4)**:
   - Preserved all strictly empirical SESN rates (`14/192 = 7.29%`, `17/192 = 8.85%`, `14/475 = 2.95%`; IIb DP `43/193 = 22.28%`, IIb `<2 d` flash `2/6 = 33.3%`; BTS IIn `4.40%` vol; Ibn+Icn `9.46% -> 0.65%–1.30%` vol; Ni+26 medians; Fremling+26 `23^{+17}_{-9}%`).
   - Evaluated illustrative single-point ZTF BTS-like visibility $\epsilon_{\rm ZTF}(M, R)$ strictly within valid model domains (Piro+21 for $M_e \ll M_c$; KK24 strictly for $\tau_0 > 30$) at both $5\sigma$ ($m_{\rm lim}=20.5$) and $3\sigma$ forced photometry ($m_{\rm lim}=21.05$) for $2.0$ and $3.0$ d cadences—demonstrating the compact/low-mass blind zone without extrapolating to an unsupported debiased total rate.

### Old vs. New Numbers (`SOLUTION.md` §Result item 4, §Derivation §5; `verify.py` Part 4)

| Quantity / Metric | Previous Submission | Revised Submission (`verify.py` Part 4) |
| :--- | :--- | :--- |
| Debiased Type Ibc(BL) total compact-CSM incidence | $15.3\%\text{--}22.4\%$ (KK24) / $25.0\%\text{--}34.9\%$ (Piro+21) via invalid $(14/192)/\bar{\epsilon}$ | **Withdrawn** (unidentifiable from public tables; true HT diverges for Piro+21 [`SN 2021nng` $\epsilon=0$] and gives $194.6\%\text{--}289.9\%$ for KK24 on optically thin `table_oom_csmbo` [$\tau_0 < 1$ in $13/14$ SNe]) |
| Strictly empirical Type Ibc(BL) SCE rate | $14/192 = 7.29\%$ (95% CI $[4.0\%, 11.9\%]$) | Retained verbatim: $14/192 = 7.29\%$ (95% CP CI $[4.04\%, 11.93\%]$); $17/192 = 8.85\%$; lower bound $14/475 = 2.95\%$ |
| Single-point ZTF BTS-like blind zone (valid domains, $20.5$ vs. $3\sigma$ $21.05$ mag) | Only $m_{\rm lim}=20.5$, converted to 95% UL via $11.93\%/\epsilon$ | Pure single-point $\epsilon_{\rm ZTF}(M, R)$ (no invalid total-rate extrapolation): Piro+21 $(0.003\,M_\odot, 10^{13}\,\mathrm{cm})$ $1.0\%\text{--}1.7\%$ ($2$ d) / $0.7\%\text{--}1.1\%$ ($3$ d); $(0.01\,M_\odot, 10^{13}\,\mathrm{cm})$ $13.0\%\text{--}16.9\%$ ($2$ d) / $3.5\%\text{--}5.3\%$ ($3$ d); KK24 $(0.003\,M_\odot, 3\times 10^{13}\,\mathrm{cm}, \tau_0=105.5)$ $9.5\%\text{--}11.9\%$ ($2$ d) / $1.7\%\text{--}3.1\%$ ($3$ d); peak sensitivity $(0.03\,M_\odot, 10^{14}\,\mathrm{cm})$ $73.9\%\text{--}76.8\%$ ($2$ d) / $50.4\%\text{--}62.0\%$ ($3$ d) |

---

## Additional Consistency & Quality Updates
- **Bruch et al. (2023) bootstrap precision**: Increased bootstrap replicates in `verify.py` Part 3 from `200` to `500` draws (`M1` $f$ 68% CI $[49.8\%, 100.0\%]$, $F(\ge 1\,\mathrm{d})$ $[45.2\%, 65.0\%]$, $F(\ge 2\,\mathrm{d})$ $[34.7\%, 48.2\%]$, $F(\ge 5\,\mathrm{d})$ $[15.3\%, 26.2\%]$; `M2` $F(\ge 1\,\mathrm{d})$ $[42.2\%, 63.4\%]$, $F(\ge 2\,\mathrm{d})$ $[29.5\%, 44.1\%]$, $F(\ge 5\,\mathrm{d})$ $[15.0\%, 22.8\%]$).
- **Expanded verified bibliography**: Added direct citations for Moriya et al. (2023; `arXiv:2303.01532`), Bellm et al. (2019; `arXiv:1902.01932`), Chevalier (1982; `doi:10.1086/160126`), Matzner & McKee (1999; `arXiv:astro-ph/9807046`), and Issue #11917 alongside all 16 directly unpacked arXiv LaTeX/data sources.
- **Language hygiene**: Removed unsupported absolutes (`proof`, `falsified`, `falsification`, `refuted`, `refutation`, `definitive`) throughout `SOLUTION.md`.
