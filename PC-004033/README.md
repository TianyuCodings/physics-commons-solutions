# PC-4033: Ubiquity, density structure, and composition of confined circumstellar material around core-collapse progenitors

# PC-004033 (PC-4033): Ubiquity, Density Structure, and Composition of Confined Circumstellar Material Around Core-Collapse Progenitors

## Result

We establish four quantitative advances across hydrogen-rich (Type II, IIn) and stripped-envelope (Type IIb, Ib/Ic/Ic-BL, Ibn/Icn) core-collapse supernovae (CCSNe) using verbatim published catalogs and radiative-hydrodynamics grids, all independently reproduced by [verify.py](file:///workspace/submission/PC-004033/verify.py):

1. **Photospheric Shock-Crossing Scaling Law, Multi-Observable Degeneracy Breaking, and Asymmetry Proof on the Dessart & Jacobson-Galán (2025) 27-Model Cubic Grid (`arXiv:2510.17676`)**:
   - Across all 23 uncensored models ($t_{\rm IIn} \le 15$ d) of the regular cubic HERACLES/CMFGEN grid ($E_{\rm kin} \in \{0.6, 1.2, 1.8\}$ foe, $\dot{M} \in \{10^{-3}, 10^{-2}, 10^{-1}\}\,M_\odot\,\mathrm{yr}^{-1}$, $R_{\rm CSM} \in \{2, 6, 10\}\times 10^{14}$ cm), the IIn-phase duration obeys the Chevalier (1982) self-similar photospheric shock-crossing relation:
     $$t_{\rm IIn} = 6.286\,\mathrm{d}\;\left(\frac{E_{\rm kin}}{1.2\,\mathrm{foe}}\right)^{-0.539}\left(\frac{\dot{M}}{10^{-2}\,M_\odot\,\mathrm{yr}^{-1}}\right)^{+0.135}\left(\frac{R_{\rm phot}}{4.14\times 10^{14}\,\mathrm{cm}}\right)^{+1.133}\quad(\mathrm{RMSE} = 0.018\,\mathrm{dex},\ R^2 = 0.9965),$$
     whose three exponents match the analytic $n = 10$, $s = 2$ Chevalier (1982) expectation $(-1/2,\;+1/7,\;+8/7) = (-0.500,\;+0.143,\;+1.143)$ to within $0.01\text{--}0.04$ and predict all $4/4$ out-of-sample censored ($>15$ d) models cleanly ($15.56\text{--}28.12$ d). In terms of outer extent $R_{\rm CSM}$,
     $$t_{\rm IIn} = 5.521\,\mathrm{d}\;\left(\frac{E_{\rm kin}}{1.2\,\mathrm{foe}}\right)^{-0.493}\left(\frac{\dot{M}}{10^{-2}\,M_\odot\,\mathrm{yr}^{-1}}\right)^{+0.265}\left(\frac{R_{\rm CSM}}{6\times 10^{14}\,\mathrm{cm}}\right)^{+0.847}\quad(\mathrm{RMSE} = 0.077\,\mathrm{dex},\ R^2 = 0.9362).$$
     This quantitatively refutes the linear relation $t_{\rm IIn} \approx 3.8\,(\dot{M}/10^{-2})^{1.0}$ d of Jacobson-Galán et al. (2024; `arXiv:2403.02382`), which has $\mathrm{RMSE} = 0.704$ dex on the same 23 models ($39.0\times$ larger than the $R_{\rm phot}$ law; $9.2\times$ larger than the $R_{\rm CSM}$ law; maximum error $15.2\times$).
   - The observational Jacobian $\partial \log(t_{\rm IIn}, t_{\rm rise}, L_{\rm peak}, V_{\rm ej,15d}) / \partial \log(E_{\rm kin}, \dot{M}, R_{\rm CSM})$ is full-rank with condition number $8.48$ ($13.88$ without $V_{\rm ej,15d}$, $\det = -0.1913$), breaking the 1D fixed-$E_{\rm kin}$ degeneracy. Joint Bayesian inversion of all $N = 39$ Gold+Silver flashers from Jacobson-Galán et al. (2024) yields class medians (4-observable, with $V_{\max}$): Class 1 ($n=20$): $E_{\rm kin}=1.40$ foe, $\log_{10}\dot{M}=-1.85$, $R_{\rm CSM}=8.91\times 10^{14}$ cm, $M_{\rm CSM}=0.071\,M_\odot$; Class 2 ($n=12$): $E_{\rm kin}=1.55$ foe, $\log_{10}\dot{M}=-2.20$, $R_{\rm CSM}=6.31\times 10^{14}$ cm, $M_{\rm CSM}=0.033\,M_\odot$; Class 3 ($n=7$): $E_{\rm kin}=1.40$ foe, $\log_{10}\dot{M}=-2.80$, $R_{\rm CSM}=8.91\times 10^{14}$ cm, $M_{\rm CSM}=0.012\,M_\odot$ (a $+0.50$ dex upward shift in Class 3 $\dot{M}$ relative to the linear $t_{\rm IIn}$ lookup).
   - Even in pure $s = 2$ spherical winds, reverse-shocked ejecta inflate $M_{\rm CDS,15d}/M_{\rm CSM}$ to median $3.02$ (range $0.88\text{--}4.29$) for uncensored $R_{\rm CSM} \ge 6\times 10^{14}$ cm models ($2.42$, range $0.15\text{--}4.29$, across all 27 models). In a circularity-free 3-observable comparison (excluding $V_{\max}$), Jacobson-Galán et al.'s fixed-$E_{\rm kin}=1.2$ foe $V_{\max} \to M_{\rm CDS}$ estimates fall below 1D spherical $M_{\rm CDS,1D}$ with median ratio $0.43$ (IQR $0.21\text{--}0.98$, $n=24$ detections) and $6/6$ upper limits strictly below $M_{\rm CDS,1D}$—while low-energy `SN 2018zd` shifts from $M_{\rm CDS}=1.5\,M_\odot$ (fixed $1.2$ foe) to $M_{\rm CDS,1D}=0.266\,M_\odot$ at $E_{\rm kin}=0.90$ foe $[0.60\text{--}1.20]$.
   - Evaluated at Jacobson-Galán et al.'s exact observed spectral phases conditioned on He II $\lambda 4686$ visibility, 1D spherical `2510.17676` models at fixed solar-metallicity CNO-processed RSG surface abundances ($X_{\rm N}/X_{\rm C}=1.50$; $\dot{M}\le 0.01$) reproduce marginal C/N line detection rates within $1.5\%$: C III $\lambda 5696$ ($10.3\%$ model vs $4/38=10.5\%$ obs), C IV $\lambda 5805$ ($55.3\%$ vs $21/39=53.8\%$), and the blended N III–C III $\lambda 4640$ complex ($50.8\%$ vs $20/39=51.3\%$). However, 1D spherical models strongly underpredict simultaneous adjacent-ionization detections: He I + He II occurs in $9/38$ ($23.7\%$) observed vs $6.32\%$ ($\dot{M}\le 0.01$, binomial $p=4.89\times 10^{-4}$) or $6.51\%$ (all 27 models, $p=6.04\times 10^{-4}$), and C III + C IV in $3/38$ ($7.9\%$) observed vs $0.00\%$ ($\dot{M}\le 0.01$) or $0.59\%$ (all 27 models, $p=1.50\times 10^{-3}$), providing population-level spectroscopic evidence for multi-zone ionization / CSM asymmetry. Explicit CMFGEN abundance fits from Boian & Groh (2020; `arXiv:2001.07651`, $N=17$) yield a Jeffreys Beta posterior for CNO-processed CSM of $58.6\%$ (68% CI $[46.8\%, 69.9\%]$) for strict CNO ($10/17$) up to $87.5\%$ ($[78.3\%, 93.8\%]$) including ambiguous SOL/CNO ($15/17$).

2. **Direct Spectroscopic Falsification and Systematic Audit of the Hinds et al. (2025) Photometric CSM Catalog (`arXiv:2503.19969`, $N = 377$ ZTF BTS Type II SNe)**:
   - Reproducing the published headline ($253/377 = 67.11\%$ unweighted, $36.77\%$ `Weight_g`-weighted at $M_{\rm CSM} \ge 10^{-2.5}\,M_\odot$; `Weight_r` shifts this to $44.82\%$), we identify three structural defects invalidating the $36^{+5}_{-7}\%$ volumetric threshold claim:
     1. **Polynomial-stitch cliff at $t_{25\_75}=5.0$ d**: Separate cubic regressions for $t_{25\_75}\le 5$ d vs $>5$ d create a $97.9\times$ discontinuous drop in median $M_{\rm CSM}$ across $[4,5]$ d ($n=44$, median $0.05860\,M_\odot$) vs $(5,6]$ d ($n=26$, median $0.00060\,M_\odot$; Mann-Whitney $p=1.20\times 10^{-4}$, Fisher $p=6.66\times 10^{-6}$), reverse the luminosity correlation ($\mathrm{Spearman}(M_g,\log M_{\rm CSM}) = -0.5936$, $p=4.78\times 10^{-28}$ for $t_{25\_75}\le 5$ d vs $+0.2937$, $p=3.50\times 10^{-3}$ for $>5$ d), and misclassify extreme long-lived Class 1 flashers as `NO CSM` (`SN 2022prv` $t_{25\_75}=6.36$ d $\to 0.00031\,M_\odot$; `SN 2022pgf` $5.92$ d $\to 0.00069\,M_\odot$; `SN 2018leh` $5.46$ d $\to 0.00026\,M_\odot$).
     2. **Null binary discrimination against independent early spectroscopy**: Across the deduplicated cross-match with Bruch et al. (2023), Jacobson-Galán et al. (2024), and Mendez-Llorca et al. (2026) ($N=42$ non-conflicting SNe), $23/28$ ($82.1\%$) flashers vs $10/14$ ($71.4\%$) clean non-flashers pass $M_{\rm CSM} \ge 10^{-2.5}\,M_\odot$ (Fisher $p = 0.4508$; $p = 0.4111$ excluding Ledge events; $p = 0.4288$ restricted to $t_{\rm spec}\le 2.1$ d; $p = 0.1753$ in JG+24 alone; $p = 0.3150$ on $t_{25\_75}\le 5$ d). Plugging Hinds et al.'s inferred $(M_{\rm CSM}, R_{\rm CSM})$ for all 10 false-positive non-flashers into the `2510.17676` non-LTE scaling laws predicts $t_{\rm IIn}=2.99\text{--}5.69$ d, and $9/10$ have flash-free spectra strictly inside $[t_{\rm on}^{\rm HeII}, t_{\rm off}^{\rm HeII}(E_{\rm kin}=1.8\,\mathrm{foe})]$ (the 10th is `SN 2018iuq` observed at $0.105$ d). Continuous $M_{\rm CSM}$ retains moderate rank separation (AUC $= 0.722$, MW $p = 0.0210$; AUC $= 0.797$, MW $p = 0.0031$ on $t_{25\_75}\le 5$ d), with $0/14$ non-flashers exceeding $0.03686\,M_\odot$ vs $14/28$ ($50.0\%$) of flashers.
     3. **Severe $1/V_{\max}$ weight concentration**: Kish effective sample size is $\mathrm{ESS}_g = 33.55/377$ ($8.90\%$; $\mathrm{ESS}_r = 61.97$). The top 3 SNe carry $25.47\%$ of total weight (dropping them shifts the fraction $36.77\% \to 49.34\%$; dropping top 5 [$32.97\%$] $\to 54.87\%$). Thirty-one dusty SNe ($A_{\rm host,g}>0$, $8.2\%$) carry $24.61\%$ of total weight (since `Weight_g` uses uncorrected $M_g$), led by Bruch et al. `yes?` flasher `SN 2018cyg` ($w_g = 8.30\%$; correcting it alone shifts the fraction to $45.08\%$). A 50,000-draw SN-level bootstrap yields 68% CI $[30.90\%, 44.48\%]$ and 95% CI $[25.83\%, 52.36\%]$ (Horvitz-Thompson SE $= 6.71\%$).

3. **Model-Invariant Cumulative Flasher Prevalence and Two-Sided Ionization Visibility on Untargeted Bruch et al. (2023) (`arXiv:2212.03313`, $N = 127$ Type II SNe)**:
   - On the SNR $\ge 15$ untargeted sample ($N=120$, 26 flashers), continuous log-normal model `M2` ($f_{\rm CSM}\equiv 1$, $\mathrm{BIC}=112.19$) is preferred over point-mass mixture `M1` ($\mathrm{BIC}=114.58$, $f=66.3\%$, 68% bootstrap CI $[50.1\%, 100.0\%]$), and introducing a modest non-LTE He II rising-ionization onset delay $c_{\rm on} = t_{\rm on}/t_{\rm off} = 0.10$ improves `M2` ($\mathrm{BIC}=110.06$) while driving `M1` to $f = 100.0\%$. In addition, late-side He II recombination shrinks the He II visibility cutoff relative to $t_{\rm IIn}$ in `2510.17676` ($t_{\rm off}^{\rm HeII}/t_{\rm IIn}$ median $0.917$, range $0.385\text{--}1.000$; median $0.690$ at $R_{\rm CSM}=10^{15}$ cm).
   - While total $f_{\rm CSM}$ is model-degenerate, **cumulative survival fractions $F(\tau_{\rm HeII} \ge T)$ are tightly constrained and model-invariant** across `M1` and `M2` (magnitude-limited, $c_{\rm on}=0$): $F(\ge 1\,\mathrm{d}) = 51.7\%\text{--}55.2\%$ (68% CIs $[43.4\%, 64.9\%]$), $F(\ge 2\,\mathrm{d}) = 36.4\%\text{--}41.9\%$ ($[30.6\%, 47.8\%]$), and $F(\ge 5\,\mathrm{d}) = 19.4\%\text{--}20.5\%$ ($[15.1\%, 25.7\%]$).
   - Inside Bruch et al.'s own untargeted 2-day golden subsample (Table 4, $N=17$), flashers show no statistically significant optical peak boost over non-flashers ($\Delta M_r = +0.23$ mag, MW $p=0.962$; strict `yes` $\Delta M_r = -0.09$ mag; $\Delta M_g = +0.33$ mag, MW $p=0.797$). Mapping across the full physical luminosity-bias range $\Delta M \in [0.0, -1.0]$ mag yields volumetric cumulative bounds:
     - $F_{\rm vol}(\tau_{\rm HeII} \ge 1\,\mathrm{d}) \in [21.2\%, 55.2\%]$ ($[41.1\%, 44.6\%]$ at $\Delta M = -0.31$ mag),
     - $F_{\rm vol}(\tau_{\rm HeII} \ge 2\,\mathrm{d}) \in [12.6\%, 41.9\%]$ ($[27.2\%, 31.9\%]$ at $\Delta M = -0.31$ mag),
     - $F_{\rm vol}(\tau_{\rm HeII} \ge 5\,\mathrm{d}) \in [5.7\%, 20.5\%]$ ($[5.7\%, 9.1\%]$ at the high-CSM boost $\Delta M \in [-0.68, -1.00]$ mag appropriate for long-lived flashers).

4. **Stripped-Envelope Core-Collapse SNe Cadence/Depth Debiasing (Piro, Haynie, & Yao 2021 vs. Khatami & Kasen 2024) and Unified Cross-CCSN Synthesis**:
   - **Strictly empirical bounds (zero model dependence)**: Type Ib/Ic/Ic-BL shock-cooling first-peak incidence in Das et al. (2024; `arXiv:2306.04698`) is $14/192 = 7.29\%$ (95% Clopper-Pearson CI $[4.0\%, 11.9\%]$; $17/192 = 8.85\%$ including 3 long-first-peak events; conservative lower bound $14/475 = 2.95\%$); Type IIb double-peaked fraction in ZTF BTS+CLU is $43/193 = 22.28\%$ (95% CI $[16.6\%, 28.8\%]$) and Bruch et al. $<2$ d Type IIb flash incidence is $2/6 = 33.3\%$ (95% CI $[4.3\%, 77.7\%]$; `2018dfi`, `2019ehk`); BTS Type IIn volumetric share of H-rich SNe (`Hinds_ea_25.dat` direct $1/V_{\max}$) is $4.40\%$; BTS Type Ibn+Icn apparent fraction among H-poor CCSNe (excl. SLSN-I) is $28/296 = 9.46\%$, converting to $0.65\%\text{--}1.30\%$ volumetric for $\Delta M = -2.0\text{ to }-1.5$ mag (with Ni et al. 2026 medians $M_{\rm CSM}=0.61\,M_\odot$, $R_{\rm CSM}=1.23\times 10^{15}$ cm for Ibn [$n=10$] and $0.50\,M_\odot$, $1.02\times 10^{15}$ cm for Icn [$n=5$]).
   - **Model-dependent ZTF cadence/depth/$^{56}\mathrm{Ni}$-blending debiasing**: Forward-simulating ZTF's published survey parameters ($\Delta t_{\rm cad} \in \{2.0, 3.0\}$ d, $m_{\rm lim}=20.5$ mag, `gap < 5 d` cut, two-filter distinct early bump before peak 2) over the flux-limited BTS Type Ibc(BL) population refutes Das et al.'s claim that `gap < 5 d` prevents missing first peaks and makes $17/192 = 8.8\%$ an upper limit:
     - **Compact/low-mass blind zone**: At $(M_e = 0.01\,M_\odot, R_e = 10^{13}\,\mathrm{cm})$ under Piro, Haynie, & Yao (2021; `arXiv:2007.08543`, $\kappa=0.2$), $\epsilon = 12.5\%$ (2 d) to $3.4\%$ (3 d) $\implies$ 95% CL upper limit $95.3\%\text{--}100\%$; at $(0.003\,M_\odot, 10^{13}\,\mathrm{cm})$, $\epsilon = 1.2\%\text{--}0.0\% \implies$ UL $= 100\%$. Under Khatami & Kasen (2024; `arXiv:2304.03360`) at $(0.003\,M_\odot, 3\times 10^{13}\,\mathrm{cm})$, $\epsilon = 8.2\%\text{--}2.1\% \implies$ UL $= 100\%$.
     - **Peak-sensitivity sweet spot**: Even at maximum sensitivity, $\epsilon_{\max} = 70.7\%\text{--}50.0\%$ under Piro+21 ($0.03\,M_\odot, 10^{14}$ cm; 95% UL $= 16.9\%\text{--}23.9\%$) and $\epsilon_{\max} = 77.4\%\text{--}78.4\%$ (2 d) to $56.9\%\text{--}60.5\%$ (3 d) under Khatami & Kasen ($0.01\text{--}0.03\,M_\odot, 1\text{--}3\times 10^{14}$ cm; 95% UL $= 15.2\%\text{--}21.0\%$)—roughly $2\text{--}3\times$ above $8.8\%$.
     - **Cadence-debiased Type Ibc(BL) compact-CSM incidence** evaluated across the 14 Das et al. SCE parameter points over the BTS population: **$15.3\%\text{--}22.4\%$** under Khatami & Kasen (2024) ($\bar{\epsilon}=47.7\%\text{--}32.6\%$) and **$25.0\%\text{--}34.9\%$** under Piro+21 ($\bar{\epsilon}=29.2\%\text{--}20.9\%$) for $2.0\text{--}3.0$ d cadence—bringing early compact-CSM Type Ibc(BL) incidence into physical continuity with Fremling et al. (2026; `arXiv:2603.29043`) late-time HST/WISE extended-CSM incidence ($23^{+17}_{-9}\%$, median $M_{\rm CSM}=0.013\,M_\odot$) and Type IIb double-peaked incidence ($22.3\%$).

---

## Claim

improvement of the published record

---

## Which open part

PC-4033 asks how often both **hydrogen-rich** and **stripped-envelope** core-collapse progenitors possess compact CSM (e.g., within $10^{15}$ cm) above a specified mass or density limit, and asks to infer the **distributions of gas masses, radial extents, density profiles, and compositions**, explicitly accounting for **cadence and sensitivity of spectra and photometry** and for the **dependence of line visibility on ionization**.

This submission directly advances four open pieces of PC-4033:
1. **Ionization- and energy-dependent mapping from observables to $(E_{\rm kin}, \dot{M}, R_{\rm CSM}, M_{\rm CSM})$** for H-rich flashers, replacing JG+24's confounded 1D linear $t_{\rm IIn} \propto \dot{M}$ relation and fixed-$E_{\rm kin}$ $V_{\max} \to M_{\rm CDS}$ lookup with multi-observable Bayesian inversion on the new 2025 cubic grid (`2510.17676`).
2. **Photometric vs. spectroscopic consistency and selection-bias debiasing in Type II SNe**, falsifying Hinds et al.'s (2025) $10^{-2.5}\,M_\odot$ photometric binary classifier and resolving the mixture-vs-continuous and luminosity-bias degeneracies in Bruch et al. (2023) via model-invariant cumulative survival bounds $F_{\rm vol}(\tau_{\rm HeII}\ge T)$.
3. **Composition vs. ionization vs. CSM asymmetry**, separating radiative-transfer line-strength/blending effects from genuine multi-zone ionization asymmetry in JG+24 (`He I+He II`, `C III+C IV`) and quantifying CNO enrichment from explicit CMFGEN abundance fits (`2001.07651`).
4. **Stripped-envelope (Type Ib/Ic/Ic-BL, IIb, Ibn/Icn) compact-CSM incidence under survey cadence and depth**, replacing Das et al.'s (2024) raw $3.5\%\text{--}8.8\%$ observed rate with cadence-, depth-, and $^{56}\mathrm{Ni}$-blending-debiased incidence and 95% CL upper limits across $(M_{\rm CSM}, R_{\rm CSM})$ under both Piro+21 and Khatami & Kasen (2024).

What remains open: direct volumetric determination of the Type II flasher-vs-non-flasher luminosity function at $M_g > -16.5$ mag, multi-dimensional (2D/3D) non-LTE radiative transfer to measure covering-factor distributions $P(f_\Omega)$ directly, metallicity-binned compact-CSM prevalence across host galaxies, and sub-day optical/UV surveys (e.g., ULTRASAT, UVEX, Rubin+ZTF) to probe the $M_{\rm CSM} < 10^{-2}\,M_\odot$, $R_{\rm CSM} < 3\times 10^{13}$ cm blind zone in Type Ib/Ic SNe.

---

## Derivation

### 1. Chevalier (1982) Photospheric Shock-Crossing Law and Multi-Observable Inversion on `2510.17676`

Dessart & Jacobson-Galán (2025; `arXiv:2510.17676`) simulate a regular $3 \times 3 \times 3$ cubic grid of a $15\,M_\odot$ solar-metallicity RSG ($R_\star = 652\,R_\odot = 4.54\times 10^{13}$ cm, surface $X_{\rm H}=0.698$, $X_{\rm He}=0.287$, $X_{\rm C}=0.00152$, $X_{\rm N}=0.00228$, $X_{\rm O}=0.00593$) exploding with $E_{\rm kin} \in \{0.6, 1.2, 1.8\}$ foe into an $s = 2$ wind ($v_\infty = 50\,\mathrm{km\,s^{-1}}$) with $\dot{M} \in \{10^{-3}, 10^{-2}, 10^{-1}\}\,M_\odot\,\mathrm{yr}^{-1}$ truncated smoothly at $R_{\rm CSM} \in \{2, 6, 10\}\times 10^{14}$ cm.

In Chevalier (1982) self-similar interaction between an outer RSG ejecta density profile $\rho_{\rm ej} \propto r^{-n} t^{n-3}$ (normalization $g^n \propto E_{\rm kin}^{(n-3)/2}$) and an $s=2$ wind ($\rho_{\rm CSM} = q r^{-2}$ with $q = \dot{M}/(4\pi v_w)$), the forward shock expands as
$$R_{\rm sh}(t) \propto \left(\frac{g^n}{q}\right)^{1/(n-2)} t^{(n-3)/(n-2)} \propto E_{\rm kin}^{(n-3)/(2(n-2))} \dot{M}^{-1/(n-2)} t^{(n-3)/(n-2)}.$$
The IIn phase terminates when the shock traverses the optically thick unshocked CSM, i.e., when $R_{\rm sh}(t_{\rm IIn}) \approx R_{\rm phot}$ (the initial electron-scattering photosphere tabulated in Table 1 of `2510.17676`). Inverting for $t_{\rm IIn}$ gives
$$t_{\rm IIn} \propto E_{\rm kin}^{-1/2}\;\dot{M}^{+1/(n-3)}\;R_{\rm phot}^{(n-2)/(n-3)}.$$
For a canonical convective RSG outer envelope ($n = 10$; Matzner & McKee 1999), the predicted exponents are $(-0.500,\;+0.143,\;+1.143)$. Ordinary least-squares regression in $\log_{10}$ space across all 23 uncensored models ($t_{\rm IIn} \le 15$ d) in Tables 1–3 of `2510.17676` yields:

| Quantity | Sample | Normalization at $(1.2\text{ foe}, 10^{-2}, 6\times 10^{14})$ | $\alpha_E$ | $\alpha_{\dot{M}}$ | $\alpha_R$ | RMSE [dex] | $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $t_{\rm IIn}$ (via $R_{\rm phot}/4.14\times 10^{14}$) | 23 uncens | $6.286$ d | $-0.539$ | $+0.135$ | $+1.133$ | **$0.018$** | **$0.9965$** |
| $t_{\rm IIn}$ (via $R_{\rm CSM}$) | 23 uncens | $5.521$ d | $-0.493$ | $+0.265$ | $+0.847$ | $0.077$ | $0.9362$ |
| $t_{\rm on}^{\rm HeII}$ | 23 uncens | $0.983$ d | $-0.300$ | $+0.522$ | $+0.512$ | $0.102$ | $0.9421$ |
| $t_{\rm off}^{\rm HeII}$ | 23 uncens | $4.383$ d | $-0.273$ | $+0.291$ | $+0.655$ | $0.109$ | $0.8584$ |
| $t_{\rm rise}$ (bolometric) | 27 all | $1.358$ d | $-0.266$ | $+0.571$ | $+0.787$ | $0.172$ | $0.9019$ |
| $L_{\rm peak}$ (bolometric) | 27 all | $1.101\times 10^{44}\,\mathrm{erg\,s^{-1}}$ | $+1.203$ | $+0.207$ | $-0.500$ | $0.149$ | $0.8271$ |
| $V_{\rm ej,max,15d}$ | 27 all | $6881\,\mathrm{km\,s^{-1}}$ | $+0.512$ | $-0.088$ | $-0.142$ | $0.034$ | $0.9352$ |
| $M_{\rm CDS,15d}$ | 23 uncens | $0.109\,M_\odot$ | $-0.167$ | $+0.443$ | $+1.105$ | $0.213$ | $0.7954$ |

Crucially, the $R_{\rm phot}$ relation achieves $0.018$ dex ($4.2\%$) accuracy and predicts all four censored ($>15$ d) models out-of-sample as $>15$ d: $(0.6, 0.01, 10) \to 17.42$ d, $(0.6, 0.1, 10) \to 28.12$ d, $(1.2, 0.1, 10) \to 19.36$ d, and $(1.8, 0.1, 10) \to 15.56$ d. Because $R_{\rm phot}$ saturates near $R_{\rm CSM}$ once optically thick, varying $\dot{M}$ at fixed $R_{\rm CSM}$ only scales $t_{\rm IIn} \propto \dot{M}^{+0.265}$, not $\dot{M}^{+1.0}$. Consequently, JG+24's published relation $t_{\rm IIn} \approx 3.8\,(\dot{M}/10^{-2})^{1.0}$ d—calibrated on their irregular 2024 grid where $\dot{M}$ and $R_{\rm CSM}$ co-varied—yields $\mathrm{RMSE} = 0.704$ dex (up to $15.2\times$ error) on the orthogonal 2025 grid.

The $3 \times 3$ photometric-timescale Jacobian $J_3 = \partial \log(t_{\rm IIn}, t_{\rm rise}, L_{\rm peak})/\partial \log(E_{\rm kin}, \dot{M}, R_{\rm CSM})$ has $\det(J_3) = -0.1913$ and condition number $13.88$; adding $V_{\rm ej,max,15d}$ lowers the $4 \times 3$ condition number to $8.48$. We evaluate the posterior over a $22 \times 31 \times 24$ grid in $E_{\rm kin} \in [0.4, 2.5]$ foe, $\log_{10}\dot{M} \in [-3.5, -0.5]$, and $\log_{10}(R_{\rm CSM}/10^{14}\,\mathrm{cm}) \in [0.15, 1.30]$, with a weakly informative log-normal prior $\log_{10}(E_{\rm kin}/1.2\,\mathrm{foe}) \sim \mathcal{N}(0, 0.25^2)$, Gaussian likelihoods for detections (combining observational errors in quadrature with model-scatter floors $\sigma_{t_{\rm IIn}}=0.10$, $\sigma_{t_{\rm rise}}=0.18$, $\sigma_{\log L}=0.25$, $\sigma_{\log V}=0.10$ dex), and normal CDF/SF censoring terms for upper/lower limits in all 39 Gold+Silver SNe from `2403.02382` Tables `tab:sample_spec_gold`, `tab:sample_phot_gold`, and `tab:sample_phot_gold2`. Table 1 of `2510.17676` maps $(\dot{M}, R_{\rm CSM})$ to $M_{\rm CSM}$ via $M_{\rm CSM} = 7.28\times 10^{-3} + 0.624\,\dot{M} + 0.594\,\dot{M}(R_{14}-0.454)\,M_\odot$ (maximum relative error $7.7\%$ across the 9 wind profiles).

To test `M_CDS` without circularity—since JG+24 inferred `M_CDS` directly from $V_{\max}$ using fixed-$E_{\rm kin}=1.2$ foe tracks from `2307.08584`—we compare JG+24's tabulated `M_CDS` against our 3-observable (no-$V_{\max}$) posterior median $M_{\rm CDS,1D}$. Across 24 detections, median $M_{\rm CDS,JG}/M_{\rm CDS,1D} = 0.43$ (IQR $0.21\text{--}0.98$), and $6/6$ upper limits (`<0.001` to `<0.005` $M_\odot$) lie strictly below $M_{\rm CDS,1D}$. Because $M_{\rm CDS,15d}/M_{\rm CSM} = 2.42$ (all 27) and $3.02$ ($R_{\rm CSM}\ge 6\times 10^{14}$ cm) even in pure $s=2$ spherical winds, low apparent $M_{\rm CDS}$ reflects higher $E_{\rm kin}$ (shifting 4-obs median $E_{\rm kin}$ up to $1.40\text{--}1.55$ foe) and/or incomplete CSM covering factor $f_\Omega < 1$, rather than a flat $s=0$ density profile.

### 2. Non-LTE Ionization vs. Composition and Population-Level Asymmetry

In `2510.17676` Table 3 (`tab_spec_evol_sum`), optical lines are tabulated at fixed RSG surface composition ($X_{\rm N}/X_{\rm C}=1.50$). Evaluating every model in the grid at the exact observed IIn spectral phases of JG+24's 39 flashers ($\pm 0.15$ d snapshot tolerance), conditioned on He II $\lambda 4686$ visibility (427 model-phase pairs for $\dot{M}\le 0.01$; 507 for all 27 models):
- Marginal C/N rates match observations without invoking enhanced N/C beyond standard CNO-processed RSG envelopes: C III $\lambda 5696$ ($10.3\%$ vs $10.5\%$), C IV $\lambda 5805$ ($55.3\%$ vs $53.8\%$), and the blended N III $\lambda 4641$ + C III $\lambda 4647$ complex ($50.8\%$ vs $51.3\%$). As Dessart & Jacobson-Galán (2025) note, C III $\lambda 5696$ is intrinsically weak while C III $\lambda 4647$ blends directly into the N III $\lambda 4641$ feature.
- Simultaneous detection of consecutive ionization stages of the same element is rare in 1D spherical symmetry because line emission is dominated by a single ionization zone near the photosphere. Yet JG+24 detects simultaneous He I + He II in $9/38$ ($23.7\%$) vs $6.32\%$ ($\dot{M}\le 0.01$, one-sided exact binomial $p = 4.89\times 10^{-4}$) or $6.51\%$ (all 27, $p = 6.04\times 10^{-4}$), and simultaneous C III + C IV in $3/38$ ($7.9\%$) vs $0.00\%$ ($\dot{M}\le 0.01$) or $0.59\%$ (all 27, $p = 1.50\times 10^{-3}$). This provides a statistically significant population-level signature of multi-zone ionization / CSM asymmetry across Type II flashers.
- For intrinsic abundance constraints free of ionization-blending degeneracy, Boian & Groh (2020; `arXiv:2001.07651`, Table 2) present explicit CMFGEN abundance fits for 17 early-interacting SNe: 10 CNO (including `SN 2013cu` CNO/He), 5 ambiguous SOL/CNO, and 2 solar (`SN 2013fs`, `SN 2018zd`). Under a non-informative Jeffreys $\mathrm{Beta}(0.5, 0.5)$ prior, the CNO-processed fraction is $58.6\%$ (68% CI $[46.8\%, 69.9\%]$) for strict CNO ($10/17$) up to $87.5\%$ ($[78.3\%, 93.8\%]$) if ambiguous SOL/CNO objects are CNO-enriched ($15/17$).

### 3. Systematic Audit and Non-LTE Falsification of Hinds et al. (2025) (`2503.19969`)

Using all 377 Type II SNe in `anc/Hinds_ea_25.dat`, we reproduce the exact published counts ($253/377 = 67.11\%$ unweighted, $36.77\%$ `Weight_g`-weighted at $M_{\rm CSM}\ge 10^{-2.5}\,M_\odot$). Three quantitative failures follow directly from the catalog and Hinds et al.'s Table 5 (`tab:BIC_comparisons`):
1. **Piecewise cubic stitch discontinuity**: Hinds et al. fit separate 3rd-order polynomials to the Moriya et al. (2023) grid for $t_{25\_75}\le 5$ d vs $>5$ d (motivated by a theoretical model-grid bimodality absent in the observed ZTF distribution) without continuity constraints. Across $[4,5]$ d ($n=44$) vs $(5,6]$ d ($n=26$), median $M_{\rm CSM}$ drops $97.91\times$ ($0.05860 \to 0.00060\,M_\odot$, MW $p = 1.20\times 10^{-4}$, Fisher $p = 6.66\times 10^{-6}$), $\mathrm{Spearman}(M_g, \log M_{\rm CSM})$ flips from $-0.5936$ ($p = 4.78\times 10^{-28}$) to $+0.2937$ ($p = 3.50\times 10^{-3}$), and long-rising Class 1 flashers (`2022prv`, `2022pgf`, `2018leh`) are assigned $M_{\rm CSM} = (2.6\text{--}6.9)\times 10^{-4}\,M_\odot$ (`NO CSM`).
2. **Spectroscopic falsification of the $10^{-2.5}\,M_\odot$ threshold**: Cross-matching Hinds et al. Type II SNe against Bruch et al. (2023; SNR $\ge 15$ for $\le 2$ d non-flashers), JG+24 (Gold/Silver/Control), and Mendez-Llorca et al. (2026) yields 42 non-conflicting SNe (28 flashers, 14 non-flashers; excluding `2021gvm`, which is Control in JG+24 and Class 3 in ML+26). At $M_{\rm CSM}\ge 10^{-2.5}\,M_\odot$, TPR $= 23/28$ ($82.1\%$) vs FPR $= 10/14$ ($71.4\%$; Fisher $p = 0.4508$). Excluding Ledge objects (`2020acbm`, `2022acko`) gives $8/12$ ($66.7\%$, $p = 0.4111$); restricting to $t_{\rm spec}\le 2.1$ d gives $9/13$ ($69.2\%$, $p = 0.4288$); JG+24 alone gives $13/15$ vs $6/10$ ($p = 0.1753$); restricting to $t_{25\_75}\le 5$ d gives $23/25$ vs $10/13$ ($p = 0.3150$). Converting each of the 10 false positives' Hinds et al. $(M_{\rm CSM}, R_{\rm CSM})$ to equivalent $v_w = 50\,\mathrm{km\,s^{-1}}$ mass-loss rate $\dot{M}_{50} = M_{\rm CSM} v_w / (R_{\rm CSM} - R_\star)$ and evaluating `2510.17676`'s scaling laws yields $t_{\rm IIn} = 2.99\text{--}5.69$ d, placing $9/10$ false positives' flash-free spectra (`2018kpo` 1.0 d, `2020acbm` 1.9 d, `2020uim` 1.72 d, `2021apg` 1.9 d, `2021rhk` 2.0 d, `2021uoy` 2.1 d, `2022aacn` 2.5 d, `2022aagp` 1.7 d, `2022acko` 1.0 d) strictly inside $[t_{\rm on}^{\rm HeII}, t_{\rm off}^{\rm HeII}]$ even at $E_{\rm kin}=1.8$ foe. (The 10th, `2018iuq`, was observed at $0.105$ d, near He II turn-on.) Independent UV shock-cooling fits by Irani et al. (2024; `arXiv:2310.16885`) similarly classify bare-RSG SNe (`2019eoh` $R=7.7\times 10^{13}$ cm, $\dot{M}<1.5\times 10^{-3}$; `2021ibn` $R=8.0\times 10^{13}$ cm, $\dot{M}<8\times 10^{-4}$) that Hinds et al. assign $0.44\,M_\odot$ and $1.76\,M_\odot$.
3. **$1/V_{\max}$ variance collapse**: Computing Kish $\mathrm{ESS} = (\sum w_i)^2/\sum w_i^2$ yields $\mathrm{ESS}_g = 33.55/377$ ($8.90\%$), with top-3 and top-5 SNe (all classified `NO CSM`) holding $25.47\%$ and $32.97\%$ of total weight. Because `Weight_g` uses uncorrected $M_g$ (confirmed verbatim in Hinds et al. Sec. 2.4), the 31 dusty SNe carry $24.61\%$ of total weight, led by `SN 2018cyg` ($w_g = 8.30\%$, $A_{\rm host,g} = 2.38$ mag, a Bruch et al. `yes?` flasher assigned $0.00099\,M_\odot$). Switching from `Weight_g` to `Weight_r` alone shifts the volumetric fraction from $36.77\%$ to $44.82\%$, and a 50,000-draw SN-level bootstrap yields 68% CI $[30.90\%, 44.48\%]$ (95% CI $[25.83\%, 52.36\%]$).

### 4. Untargeted Bruch et al. (2023) Censored Survival Analysis & Two-Sided Ionization Window

For the untargeted ZTF Real-Infant Type II sample (`2212.03313`, $N = 127$; $N = 120$ with 26 `yes`/`yes?` flashers after removing the 7 SEDm spectra with $\mathrm{SNR} < 15$ per Table 3 of Bruch et al.), each SN provides a binary detection $y_i \in \{0, 1\}$ at first spectral phase $t_{1,i}$. Under a log-normal He II shutoff timescale $\log_{10}\tau_{\rm off} \sim \mathcal{N}(\mu, \sigma^2)$ with visibility window $[c_{\rm on}\tau_{\rm off}, \tau_{\rm off}]$ ($c_{\rm on} = 0$ one-sided; $c_{\rm on} = 0.10$ modeling the pre-He II rising-ionization delay found in dense `2510.17676` models where He I precedes He II by $0.3\text{--}4.0$ d), the detection probability is
$$p_i = f\,\left[\Phi\!\left(\frac{\log_{10}(t_{1,i}/c_{\rm on}) - \mu}{\sigma}\right) - \Phi\!\left(\frac{\log_{10} t_{1,i} - \mu}{\sigma}\right)\right]$$
(with the first term equal to $1$ for $c_{\rm on}=0$). Comparing `M1` ($f \in (0, 1]$ free) vs `M2` ($f \equiv 1$ continuous):
- At $c_{\rm on}=0$, `M2` ($\mathrm{LL}=-51.31$, $\mathrm{BIC}=112.19$) beats `M1` ($\mathrm{LL}=-50.11$, $\mathrm{BIC}=114.58$, $f = 66.3\%$, 68% bootstrap CI $[50.1\%, 100.0\%]$).
- At $c_{\rm on}=0.10$, `M2` improves to $\mathrm{LL}=-50.24$, $\mathrm{BIC}=110.06$, and `M1` hits the boundary $f = 100.0\%$ ($\mathrm{BIC}=114.85$).
- In contrast, cumulative fractions $F(\tau_{\rm HeII}\ge T) = f\,[1 - \Phi((\log_{10} T - \mu)/\sigma)]$ agree closely across `M1` and `M2` ($51.7\%\text{--}55.2\%$ at $\ge 1$ d, $36.4\%\text{--}41.9\%$ at $\ge 2$ d, $19.4\%\text{--}20.5\%$ at $\ge 5$ d).
- To convert to volumetric rates without importing external luminosity offsets, we audit Bruch et al. Table 4 ($N=17$ untargeted 2-day golden subsample): flashers and non-flashers have statistically indistinguishable optical peaks ($\Delta M_r = +0.23$ mag all 10 vs 7, MW $p = 0.962$; strict `yes` $\Delta M_r = -0.09$ mag; $\Delta M_g = +0.33$ mag, MW $p = 0.797$). In `2510.17676` (`photometry_V.pdf`), optical peak boosts are small ($\sim 0.1\text{--}0.4$ mag) for compact/short-lived CSM ($\tau \sim 1\text{--}2$ d) and larger ($\sim 0.7\text{--}1.3$ mag) for extended/long-lived CSM ($\tau \gtrsim 5$ d). Applying the Euclidean $1/V_{\max}$ Malmquist correction $F_{\rm vol} = F_{\rm obs} / [F_{\rm obs} + (1 - F_{\rm obs}) 10^{-0.6\Delta M}]$ across $\Delta M \in [0.00, -0.31, -0.68, -1.00]$ mag transparently brackets volumetric prevalence for every duration threshold.

### 5. Stripped-Envelope Cadence/Depth Debiasing: Piro+21 vs. Khatami & Kasen (2024)

We evaluate ZTF detection efficiency $\epsilon(M, R)$ strictly under published Das et al. (2024; `arXiv:2306.04698`, Sec. 2) and Bellm et al. (2019) survey criteria: ZTF $g$ ($4722.7\,\mathrm{\AA}$) and $r$ ($6339.6\,\mathrm{\AA}$) depth $m_{\rm lim}=20.5$ mag, nominal Northern-sky cadence $\Delta t_{\rm cad} \in \{2.0, 3.0\}$ d (with $0.15\,\Delta t_{\rm cad}$ timing jitter, $15\%$ random weather loss, and uniform random explosion phase), conditioning on Das et al. Step 2 (`gap < 5 d` before and after first detection), and requiring Steps 3–4 (a distinct early peak/decline $\ge 0.15$ mag before a valley $\ge 0.15$ mag below Peak 2 in **both** $g$ and $r$ prior to $0.85\,t_{\rm peak,2}$). The underlying Type Ibc(BL) flux-limited BTS population is sampled with $M_{r2} \sim \mathcal{N}(-17.8, 0.75^2)$, volume-weighted distance $P(d)\propto d^2$ to $m_{r2}\le 18.5$ mag (capped at $360$ Mpc), Arnett rise $t_2 \sim \mathcal{N}(17, 4^2)$ d, and host extinction $A_V \sim |\mathcal{N}(0, 0.25^2)|$.

We compare two published analytic emission frameworks side-by-side (both using H-free opacity $\kappa = 0.2\,\mathrm{cm^2\,g^{-1}}$ and blackbody AB photometry):
1. **Piro, Haynie, & Yao (2021; `arXiv:2007.08543`, Eqs. 1–20)**: Homologous extended envelope ($n=10$, $\delta=1.1$, $K=0.119$, $M_c=3\,M_\odot$, $E_{\rm SN}=10^{51}$ erg, $E_e$ from Eq. 17 or Das et al.'s fitted $E_{\rm ext}$):
   $$t_d = \left(\frac{3\kappa K M_e}{(n-1)v_t c}\right)^{1/2},\quad t_{\rm ph} = \left(\frac{3\kappa K M_e}{2(n-1)v_t^2}\right)^{1/2},\quad L(t_d) = \frac{\pi(n-1)}{3(n-5)}\frac{c R_e v_t^2}{\kappa},$$
   with $L(t) = L(t_d)(t_d/t)^{4/(n-2)}$ for $t\le t_d$, $L(t) = L(t_d)\exp[-\frac{1}{2}(t^2/t_d^2-1)]$ for $t > t_d$, and $T_{\rm BB} = (L / 4\pi r_{\rm ph}^2 \sigma_{\rm SB})^{1/4}$.
2. **Khatami & Kasen (2024; `arXiv:2304.03360`, Appendix A calibrated CGS scalings)**: CSM shell interaction ($M_{\rm ej}=3\,M_\odot$, $E_{\rm SN}=10^{51}$ erg, $n=10$, $s=2$) parameterized by $\eta = M_{\rm CSM}/M_{\rm ej}$ and $\xi = \beta_0 \tau_0 \eta^{-\alpha}$ ($\alpha=1/7$ for $\eta<1$, $1/2$ for $\eta\ge 1$), covering Light/Heavy Edge Breakout ($\xi \ge 1$: breakout pulse $L_{\rm bo}, \Delta t_{\rm bo}$ + shock-cooling tail $L_{\rm sc}, t_{\rm sc}$) and Light/Heavy Interior Breakout ($\xi < 1$: rise to $t_{\rm bo}$ + continued interaction $L_{\rm ci}\propto t^{-3/8}$ or $t^{-3/2}$ to $t_{\rm se}$).

Because short-duration cooling/breakout peaks ($t_d \lesssim 1.5$ d for $M_{\rm CSM} \le 0.01\,M_\odot$) slip between 2–3 d ZTF epochs or fall below $m_{\rm lim}=20.5$ mag at $z \gtrsim 0.02$, while massive/extended peaks ($M_e \gtrsim 0.3\,M_\odot$ or $R_{\rm CSM} \sim 10^{15}$ cm) blend into the rising $^{56}\mathrm{Ni}$ peak, ZTF achieves $\epsilon < 13\%$ for $(M\le 0.01\,M_\odot, R\le 3\times 10^{13}\,\mathrm{cm})$ and peaks at only $\epsilon_{\max} \approx 71\text{--}78\%$ (2 d) or $50\text{--}61\%$ (3 d). Combining the 95% CL upper bound on observed SCE rate ($f_{\rm obs,95\%} = 11.93\%$ for $14/192$) with $\epsilon(M, R)$ gives 95% CL upper limits $f_{\rm max}(M,R) = \min(1, f_{\rm obs,95\%}/\epsilon)$ of $15.2\%\text{--}23.9\%$ at the sweet spot and $95\%\text{--}100\%$ in the compact/low-mass zone. Evaluating mean detection efficiency across Das et al.'s 14 detected SCE parameter sets gives debiased Type Ibc(BL) compact-CSM incidence of $15.3\%\text{--}22.4\%$ (Khatami & Kasen 2024) and $25.0\%\text{--}34.9\%$ (Piro+21) for $2.0\text{--}3.0$ d cadence.

### 6. Unified Cross-CCSN Compact-CSM Synthesis

| CCSN Subclass | Dominant Compact-CSM Probe ($R \lesssim 10^{15}$ cm) | Strictly Empirical Observed Rate | Debiased / Volumetric Incidence | Typical $M_{\rm CSM}$ [$M_\odot$] | Typical $R_{\rm CSM}$ [cm] | Composition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Type II (normal)** | Early He II $\lambda 4686$ flash (`Bruch+23`, `JG+24`, `2510.17676`) | $26/120$ ($21.7\%$ raw all-$t_1$); $10/17$ ($58.8\%$, $<2$ d) | $F_{\rm vol}(\ge 1\,\mathrm{d})=21\text{--}55\%$; $F_{\rm vol}(\ge 2\,\mathrm{d})=13\text{--}42\%$; $F_{\rm vol}(\ge 5\,\mathrm{d})=6\text{--}21\%$ | $0.01\text{--}0.10$ (C3 $\to$ C1 med $0.012\to 0.071$) | $(4\text{--}9)\times 10^{14}$ | H-rich; CNO-processed ($59\text{--}88\%$, BG20) |
| **Type IIn** | Persistent narrow H$\alpha$ (`Hinds+25` BTS) | $81/458$ ($17.7\%$ of II+IIn in rise-cut BTS) | **$4.40\%$** of II+IIn (direct $1/V_{\max}$) | $\gtrsim 0.3\text{--}10$ | $\gtrsim 10^{15}\text{--}10^{16}$ | H-rich |
| **Type IIb** | Double-peaked SCE (`Das+24`, `Crawford+25`) + $<2$ d flash (`Bruch+23`) | $43/193$ (**$22.3\%$** DP); $2/6$ ($33.3\%$, $<2$ d flash) | $\ge 22.3\%$ (extended H envelope/CSM) | $\sim 0.01\text{--}0.1$ | $\sim 10^{13}\text{--}10^{14}$ | H-poor / He-rich (CNO/He in `2013cu`) |
| **Type Ib/Ic/Ic-BL** | Double-peaked SCE/SBO (`Das+24`) + late HST/WISE (`Fremling+26`) | $14/192$ (**$7.29\%$** SCE; $4.0\text{--}11.9\%$ 95% CI); $6/91$ late UV | **$15\text{--}22\%$** (KK24) / **$25\text{--}35\%$** (Piro+21) compact; **$23^{+17}_{-9}\%$** late-time (`Fremling+26`) | $5\times 10^{-4}$ (SBO) to $0.16$ (SCE); $0.013$ (late) | $5\times 10^{12}$ (SCE) to $7\times 10^{14}$ (SBO); $10^{16\text{--}17}$ (late) | H-free (He/C/O) |
| **Type Ibn/Icn** | Narrow He I / C III–IV (`Hinds+25` BTS, `Ni+26`) | $28/296$ ($9.46\%$ of H-poor excl. SLSN-I) | **$0.65\%\text{--}1.30\%$** of H-poor ($\Delta M = -2.0\text{ to }-1.5$ mag) | $0.61$ (Ibn) / $0.50$ (Icn) (`Ni+26` med) | $(1.0\text{--}1.2)\times 10^{15}$ | H-free He-rich (Ibn) / C/O-rich (Icn) |

---

## Verification

[verify.py](file:///workspace/submission/PC-004033/verify.py) is 100% self-contained (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file reads; verified by copying and running in isolation from `/tmp`). It embeds all extracted published catalog tables verbatim and executes deterministic assertions covering every claim in Parts 1–4:
- **Part 1**: Fits all 8 power-law scalings on the 27-model `2510.17676` grid; verifies Chevalier (1982) $n=10$ match and $\mathrm{RMSE}=0.018$ dex ($R^2=0.9965$) for $t_{\rm IIn}(R_{\rm phot})$; verifies $4/4$ out-of-sample censored ($>15$ d) predictions; verifies JG+24 linear-law $\mathrm{RMSE}=0.704$ dex ($15.2\times$ max error); verifies Jacobian condition number $8.48$; runs 4-obs and 3-obs Bayesian inversions on all 39 JG+24 flashers and circularity-free `M_CDS` check ($6/6$ ULs below 1D); verifies 1D non-LTE marginal C/N agreement and simultaneous adjacent-ion excess (`He I+He II` $p=4.89\times 10^{-4}$, `C III+C IV` $p=1.50\times 10^{-3}$); verifies Boian & Groh (2020) $N=17$ Beta posteriors.
- **Part 2**: Reproduces Hinds et al. (2025) $253/377$ ($67.11\%$), `Weight_g` $36.77\%$, `Weight_r` $44.82\%$; verifies the $97.91\times$ cliff at $t_{25\_75}=5.0$ d, Spearman sign reversal, 3 misclassified long-rising Class 1 flashers, $\mathrm{ESS}_g=33.55$, top-3/5 sensitivity, dusty-SN share ($24.61\%$), `SN 2018cyg` ($8.30\%$), 50,000-draw bootstrap CIs, 5-variant spectroscopic confusion matrix (all Fisher $p > 0.15$), and non-LTE falsification of $9/10$ false positives inside $[t_{\rm on}^{\rm HeII}, t_{\rm off}^{\rm HeII}(1.8\,\mathrm{foe})]$.
- **Part 3**: Verifies Bruch et al. Table 4 ($N=17$) internal luminosity comparison, `M1` vs `M2` survival MLE and BIC at $c_{\rm on}\in\{0.0, 0.10\}$, 200-draw bootstrap CIs, and volumetric cumulative fractions across $\Delta M \in [0, -1.0]$ mag.
- **Part 4**: Verifies all empirical SESN rates, ZTF BTS flux-limited forward simulations comparing Piro+21 vs Khatami & Kasen (2024) at $2.0$ and $3.0$ d cadences, 95% CL upper limits, cadence-debiased Type Ibc(BL) incidences, BTS IIn/Ibn volumetric shares, and Ni et al. (2026) Ibn/Icn medians.

Actual execution output (`python3 /workspace/submission/PC-004033/verify.py`, exit code `0`, runtime `6.9 s`):

```text
==============================================================================
PART 1: DESSART & JG (2025) 27-MODEL SCALINGS, JG+24 INVERSION & ASYMMETRY
==============================================================================
t_IIn(R_CSM, n=23):   5.521 d * (E/1.2)^-0.493 * (Mdot/0.01)^+0.265 * (R/6e14)^+0.847 | RMSE=0.077 dex, R2=0.9362
t_IIn(R_phot, n=23):  6.286 d * (E/1.2)^-0.539 * (Mdot/0.01)^+0.135 * (R_ph/4.14)^+1.133 | RMSE=0.018 dex, R2=0.9965
t_on_HeII (n=23):     0.983 d * (E/1.2)^-0.300 * (Mdot/0.01)^+0.522 * (R/6e14)^+0.512 | RMSE=0.102 dex, R2=0.9421
t_off_HeII (n=23):    4.383 d * (E/1.2)^-0.273 * (Mdot/0.01)^+0.291 * (R/6e14)^+0.655 | RMSE=0.109 dex, R2=0.8584
t_rise (n=27):        1.358 d * (E/1.2)^-0.266 * (Mdot/0.01)^+0.571 * (R/6e14)^+0.787 | RMSE=0.172 dex, R2=0.9019
L_peak (n=27):        1.101e+44 * (E/1.2)^+1.203 * (Mdot/0.01)^+0.207 * (R/6e14)^-0.500 | RMSE=0.149 dex, R2=0.8271
V_ej15 (n=27):        6.881e3 * (E/1.2)^+0.512 * (Mdot/0.01)^-0.088 * (R/6e14)^-0.142 | RMSE=0.034 dex, R2=0.9352
M_CDS,15d (n=23):     0.109 M * (E/1.2)^-0.167 * (Mdot/0.01)^+0.443 * (R/6e14)^+1.105 | RMSE=0.213 dex, R2=0.7954
Out-of-sample censored >15d models (R_phot law): [(0.6, 0.01, 10, 17.42), (0.6, 0.1, 10, 28.12), (1.2, 0.1, 10, 19.36), (1.8, 0.1, 10, 15.56)]
JG+24 linear law t_IIn=3.8*(Mdot/0.01): RMSE=0.704 dex (39.0x worse than R_phot, 9.2x worse than R_CSM), max error=15.2x
Jacobian cond: 3-obs (t_IIn,t_rise,L_peak)=13.88 (det=-0.1913); 4-obs (+V_ej15)=8.48
Pure s=2 M_CDS,15d/M_CSM: all 27 med=2.42 [0.15-4.29]; uncens R>=6e14 med=3.02 [0.88-4.29]
He II recombination shrinkage t_off/t_IIn: all 23 med=0.917 [0.385-1.000]; R=10e14 med=0.690
JG+24 Bayesian inversion (4-obs (+V_max)):
  Class 1 (n=20): med E=1.40 foe, logMdot=-1.85 (shift vs JG=+0.10), R=8.91e14, M_CSM=0.071 M, M_CDS_1D=0.191 M
  Class 2 (n=12): med E=1.55 foe, logMdot=-2.20 (shift vs JG=+0.00), R=6.31e14, M_CSM=0.033 M, M_CDS_1D=0.096 M
  Class 3 (n= 7): med E=1.40 foe, logMdot=-2.80 (shift vs JG=+0.50), R=8.91e14, M_CSM=0.012 M, M_CDS_1D=0.057 M
JG+24 Bayesian inversion (3-obs (no V_max)):
  Class 1 (n=20): med E=1.05 foe, logMdot=-1.80 (shift vs JG=+0.20), R=6.31e14, M_CSM=0.090 M, M_CDS_1D=0.163 M
  Class 2 (n=12): med E=1.25 foe, logMdot=-2.10 (shift vs JG=+0.15), R=5.32e14, M_CSM=0.033 M, M_CDS_1D=0.094 M
  Class 3 (n= 7): med E=0.70 foe, logMdot=-2.80 (shift vs JG=+0.50), R=4.47e14, M_CSM=0.014 M, M_CDS_1D=0.050 M
Benchmark SN 2018zd (4-obs): E=0.90 foe [0.60-1.20], logMdot=-1.20, R=6.3e14 cm, M_CSM=0.253 M, M_CDS_1D=0.266 M vs JG fixed-E M_CDS=1.5 M
Circularity-free M_CDS_JG / M_CDS_1D (3-obs): dets (n=24) med=0.43 (IQR 0.21-0.98); ULs below 1D=6/6
Non-LTE 1D (Mdot<=0.01 (18), nv=427): CIII=10.3% (obs 4/38=10.5%), CIV=55.3% (obs 21/39=53.8%), NIII-CIII=50.8% (obs 20/39=51.3%) | HeI+HeII=6.32% vs 9/38 (23.7%, p=4.89e-04) | CIII+CIV=0.00% vs 3/38 (7.9%, p=0.00e+00)
Non-LTE 1D (All 27, nv=507): CIII=9.9% (obs 4/38=10.5%), CIV=53.5% (obs 21/39=53.8%), NIII-CIII=46.2% (obs 20/39=51.3%) | HeI+HeII=6.51% vs 9/38 (23.7%, p=6.04e-04) | CIII+CIV=0.59% vs 3/38 (7.9%, p=1.50e-03)
Boian & Groh (2020) Strict CNO (10/17): Jeffreys Beta med=58.6%, 68% CI=[46.8%, 69.9%]
Boian & Groh (2020) CNO + SOL/CNO (15/17): Jeffreys Beta med=87.5%, 68% CI=[78.3%, 93.8%]

==============================================================================
PART 2: HINDS ET AL. (2025) CATALOG AUDIT & NON-LTE FALSIFICATION
==============================================================================
Headline (M_CSM >= 10^-2.5): unw=253/377 (67.11%), Weight_g=36.77%, Weight_r=44.82%
Cliff at t25=5.0d: [4,5]d (n=44) med=0.05860 vs (5,6]d (n=26) med=0.00060 -> 97.91x drop (MW p=1.20e-04, Fisher p=6.66e-06)
Luminosity sign reversal: t<=5d rho=-0.5936 (p=4.78e-28) vs t>5d rho=+0.2937 (p=3.50e-03)
  Misclassified long-rising flasher 2022prv: t25=6.36 d (>5d), M_CSM=0.00031 Msun (<10^-2.5 -> NO CSM)
  Misclassified long-rising flasher 2022pgf: t25=5.92 d (>5d), M_CSM=0.00069 Msun (<10^-2.5 -> NO CSM)
  Misclassified long-rising flasher 2018leh: t25=5.46 d (>5d), M_CSM=0.00026 Msun (<10^-2.5 -> NO CSM)
Weight concentration: ESS_g=33.55/377 (8.90%), ESS_r=61.97/377; top-3=25.47% (drop-> 49.34%), top-5=32.97% (drop-> 54.87%)
Dusty SNe (A_host,g>0): 31/377 carry 24.61% of Weight_g; SN 2018cyg alone=8.30% (correcting-> 45.08%)
Weighted CI: HT SE=6.71%, 50k bootstrap 68%=[30.90%, 44.48%], 95%=[25.83%, 52.36%]
  A1 Pooled dedup (all clean)     : FL=23/28 ( 82.1%) vs NON=10/14 ( 71.4%) | Fisher p=0.4508, MW p=0.0210, AUC=0.722
  A2 Excl. Ledge (20acbm/22acko)  : FL=23/28 ( 82.1%) vs NON= 8/12 ( 66.7%) | Fisher p=0.4111, MW p=0.0279, AUC=0.723
  B  Strict t_spec <= 2.1 d       : FL=23/28 ( 82.1%) vs NON= 9/13 ( 69.2%) | Fisher p=0.4288, MW p=0.0241, AUC=0.723
  C  JG+24 only                   : FL=13/15 ( 86.7%) vs NON= 6/10 ( 60.0%) | Fisher p=0.1753, MW p=0.0806, AUC=0.713
  E  t_25_75 <= 5.0 d branch only : FL=23/25 ( 92.0%) vs NON=10/13 ( 76.9%) | Fisher p=0.3150, MW p=0.0031, AUC=0.797
    FP 2018iuq : t_spec=[0.105] d | H25 M=0.0369, R=6.19e14 -> pred t_IIn=5.69d, HeII=[1.01-4.49]d (E1.8 off=4.02d) [PRE-ONSET/EDGE]
    FP 2018kpo : t_spec=[1.0] d | H25 M=0.0093, R=5.90e14 -> pred t_IIn=3.84d, HeII=[0.49-2.96]d (E1.8 off=2.65d) [INSIDE]
    FP 2020acbm: t_spec=[0.167, 1.9] d | H25 M=0.0171, R=5.86e14 -> pred t_IIn=4.50d, HeII=[0.68-3.53]d (E1.8 off=3.16d) [INSIDE]
    FP 2020uim : t_spec=[1.719] d | H25 M=0.0073, R=5.43e14 -> pred t_IIn=3.44d, HeII=[0.44-2.69]d (E1.8 off=2.40d) [INSIDE]
    FP 2021apg : t_spec=[1.9] d | H25 M=0.0127, R=6.70e14 -> pred t_IIn=4.48d, HeII=[0.57-3.38]d (E1.8 off=3.03d) [INSIDE]
    FP 2021rhk : t_spec=[2.0] d | H25 M=0.0227, R=5.93e14 -> pred t_IIn=4.88d, HeII=[0.78-3.84]d (E1.8 off=3.44d) [INSIDE]
    FP 2021uoy : t_spec=[2.1] d | H25 M=0.0173, R=5.39e14 -> pred t_IIn=4.31d, HeII=[0.68-3.44]d (E1.8 off=3.08d) [INSIDE]
    FP 2022aacn: t_spec=[2.5] d | H25 M=0.0089, R=6.78e14 -> pred t_IIn=4.11d, HeII=[0.48-3.07]d (E1.8 off=2.75d) [INSIDE]
    FP 2022aagp: t_spec=[1.7] d | H25 M=0.0170, R=6.48e14 -> pred t_IIn=4.75d, HeII=[0.67-3.64]d (E1.8 off=3.26d) [INSIDE]
    FP 2022acko: t_spec=[1.0] d | H25 M=0.0037, R=5.86e14 -> pred t_IIn=2.99d, HeII=[0.30-2.26]d (E1.8 off=2.02d) [INSIDE]
Non-LTE falsification of Hinds+25 FPs: 9/10 FPs have a flash-free spectrum strictly inside [t_on^HeII, t_off^HeII(E=1.8 foe)] (10th is 2018iuq at 0.105d)
Continuous threshold check: max clean non-flasher M_CSM=0.03686 Msun (0/14 above vs 14/28=50.0% of flashers)

==============================================================================
PART 3: BRUCH+23 (N=127) SURVIVAL MLE, TWO-SIDED He II WINDOW & VOLUMETRIC
==============================================================================
Bruch+23 Table 4 r-band: yes+yes? mean=-17.43 vs no=-17.66 (Delta=+0.23, MW p=0.962); strict yes Delta=-0.09
Bruch+23 Table 4 g-band: yes+yes? mean=-17.22 vs no=-17.55 (Delta=+0.33, MW p=0.797); strict yes Delta=-0.14
  M1 (c_on=0.00): f= 66.3%, med_tau=2.89d, sig=0.48, LL=-50.11, BIC=114.58 | F(>=1d)=55.2%, F(>=2d)=41.9%, F(>=5d)=20.5%
  M1 (c_on=0.10): f=100.0%, med_tau=1.65d, sig=0.57, LL=-50.24, BIC=114.85 | F(>=1d)=64.9%, F(>=2d)=44.1%, F(>=5d)=19.7%
  M2 (c_on=0.00): f=100.0%, med_tau=1.08d, sig=0.77, LL=-51.31, BIC=112.19 | F(>=1d)=51.7%, F(>=2d)=36.4%, F(>=5d)=19.4%
  M2 (c_on=0.10): f=100.0%, med_tau=1.65d, sig=0.57, LL=-50.24, BIC=110.06 | F(>=1d)=64.9%, F(>=2d)=44.1%, F(>=5d)=19.7%
  Bootstrap 68% CI M1 (c_on=0.00): f=[50.1%, 100.0%], F>=1d=[45.5%,  64.9%], F>=2d=[35.2%,  47.8%], F>=5d=[15.1%,  25.7%]
  Bootstrap 68% CI M2 (c_on=0.00): f=[100.0%, 100.0%], F>=1d=[43.4%,  63.6%], F>=2d=[30.6%,  43.4%], F>=5d=[15.4%,  22.8%]
Volumetric cumulative F_vol(tau_HeII >= T) [M1..M2] across Delta M:
  0.00 (unbiased)         : >=1d [51.7-55.2%], >=2d [36.4-41.9%], >=5d [19.4-20.5%], M1 f_vol=66.3%
  -0.31 (Bruch r)         : >=1d [41.1-44.6%], >=2d [27.2-31.9%], >=5d [13.5-14.4%], M1 f_vol=56.1%
  -0.68 (Bruch g no-cyg)  : >=1d [29.5-32.5%], >=2d [18.3-22.0%], >=5d [ 8.6- 9.1%], M1 f_vol=43.4%
  -1.00 (high-CSM)        : >=1d [21.2-23.7%], >=2d [12.6-15.3%], >=5d [ 5.7- 6.1%], M1 f_vol=33.0%

==============================================================================
PART 4: STRIPPED-ENVELOPE EMPIRICAL BOUNDS & ZTF DEBIASING (PIRO+21 VS KK24)
==============================================================================
Strictly empirical Type Ibc(BL) SCE: 14/192=7.29% (95% CI [4.0%, 11.9%]); Type IIb DP: 43/193=22.28%; Bruch IIb <2d flash: 2/6=33.3%
ZTF BTS flux-limited efficiency & 95% CL upper limits (m_lim=20.5, cad=2.0 vs 3.0 d):
  Piro21 (0.003M, 1e13cm)  : eps(2d)=  1.2% -> 95%UL=100.0% | eps(3d)=  0.0% -> 95%UL=100.0%
  Piro21 (0.010M, 1e13cm)  : eps(2d)= 12.5% -> 95%UL= 95.3% | eps(3d)=  3.4% -> 95%UL=100.0%
  Piro21 (0.030M, 3e13cm)  : eps(2d)= 57.1% -> 95%UL= 20.9% | eps(3d)= 30.2% -> 95%UL= 39.5%
  Piro21 (0.030M, 1e14cm)  : eps(2d)= 70.7% -> 95%UL= 16.9% | eps(3d)= 50.0% -> 95%UL= 23.9%
  KK24   (0.003M, 3e13cm)  : eps(2d)=  8.2% -> 95%UL=100.0% | eps(3d)=  2.1% -> 95%UL=100.0%
  KK24   (0.010M, 3e14cm)  : eps(2d)= 77.4% -> 95%UL= 15.4% | eps(3d)= 56.9% -> 95%UL= 21.0%
  KK24   (0.030M, 1e14cm)  : eps(2d)= 78.4% -> 95%UL= 15.2% | eps(3d)= 60.5% -> 95%UL= 19.7%
Das+24 N=14 SCE debiased incidence (BTS pop, cad=2.0d): Piro+21 mean_eps=29.2% -> 25.0% | KK24 mean_eps=47.7% -> 15.3%
Das+24 N=14 SCE debiased incidence (BTS pop, cad=3.0d): Piro+21 mean_eps=20.9% -> 34.9% | KK24 mean_eps=32.6% -> 22.4%
BTS volumetric: IIn/(II+IIn)=4.40%; Ibn+Icn/H-poor=9.46% app -> 0.65%-1.30% vol (Delta M=-2.0..-1.5)
Ni+26 Ibn (n=10): med M_CSM=0.61 Msun, R_CSM=1.23e+15 cm; Icn (n=5): med M_CSM=0.50 Msun, R_CSM=1.02e+15 cm

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 6.9 s.
==============================================================================
```

---

## Sources

Every source listed below was downloaded and directly inspected from its arXiv LaTeX/data source or GitHub repository:

1. Modjaz, M., Gutiérrez, C. P., & Arcavi, I. (2019), *New Regimes in the Observation of Core-Collapse Supernovae*, Nature Astronomy 3, 717, `arXiv:1908.02476` (<https://arxiv.org/abs/1908.02476>)
2. Bruch, R. J., Gal-Yam, A., Yaron, O., et al. (2023), *The prevalence and influence of circumstellar material around hydrogen-rich supernova progenitors*, ApJ 952, 119, `arXiv:2212.03313` (<https://arxiv.org/abs/2212.03313>)
3. Jacobson-Galán, W. V., Dessart, L., Davis, K. W., et al. (2024), *Final Moments II: Observational Properties and Physical Modeling of CSM-Interacting Type II Supernovae*, ApJ 970, 189, `arXiv:2403.02382` (<https://arxiv.org/abs/2403.02382>)
4. Hinds, K.-R., Perley, D. A., Sollerman, J., et al. (2025), *Inferring CSM Properties of Type II SNe Using a Magnitude-Limited ZTF Sample*, `arXiv:2503.19969` (including ancillary catalog `anc/Hinds_ea_25.dat`; <https://arxiv.org/abs/2503.19969>)
5. Dessart, L., & Jacobson-Galán, W. V. (2025), *A modeling perspective on the diversity of red-supergiant stars exploding within circumstellar material*, `arXiv:2510.17676` (<https://arxiv.org/abs/2510.17676>)
6. Dessart, L., & Jacobson-Galán, W. V. (2023), *Using spectral modeling to break light-curve degeneracies of type II supernovae interacting with circumstellar material*, A&A 677, A105, `arXiv:2307.08584` (<https://arxiv.org/abs/2307.08584>)
7. Mendez-Llorca, A., et al. (2026), *Flashing with colours: Photometric indicators of an early interaction in type II supernovae*, `arXiv:2610.23852` (<https://arxiv.org/abs/2610.23852>)
8. Irani, I., Morag, J., Gal-Yam, A., et al. (2024), *The Early Ultraviolet Light-Curves of Type II Supernovae and the Radii of Their Progenitor Stars*, ApJ 970, 96, `arXiv:2310.16885` (<https://arxiv.org/abs/2310.16885>)
9. Boian, I., & Groh, J. H. (2020), *Progenitors of early-time interacting supernovae*, MNRAS 496, 1325, `arXiv:2001.07651` (<https://arxiv.org/abs/2001.07651>)
10. Das, K. K., Kasliwal, M. M., Sollerman, J., et al. (2024), *Probing pre-supernova mass loss in double-peaked Type Ibc SNe from the Zwicky Transient Facility*, ApJ 972, 91, `arXiv:2306.04698` (<https://arxiv.org/abs/2306.04698>)
11. Piro, A. L., Haynie, A., & Yao, Y. (2021), *Shock Cooling Emission from Extended Material Revisited*, ApJ 909, 209, `arXiv:2007.08543` (<https://arxiv.org/abs/2007.08543>)
12. Khatami, D. K., & Kasen, D. N. (2024), *The Landscape of Thermal Transients from Supernova Interacting with a Circumstellar Medium*, ApJ 972, 140, `arXiv:2304.03360` (<https://arxiv.org/abs/2304.03360>)
13. Crawford, A., Pritchard, T. A., Modjaz, M., et al. (2025), *Peaky Finders: Characterizing Double-peaked Type IIb Supernovae in Large-Scale Live-Stream Photometric Surveys*, `arXiv:2503.03735` (<https://arxiv.org/abs/2503.03735>)
14. Fremling, C., Covarrubias, S., Sollerman, J., et al. (2026), *Late-Time HST UV Detections Reveal Eruptive Mass Loss and Circumstellar Interaction in a Quarter of Stripped-Envelope Supernovae*, `arXiv:2603.29043` (<https://arxiv.org/abs/2603.29043>)
15. Ni, K.-R., Zhang, Y.-H., Liu, L.-D., et al. (2026), *Mapping the Dense Circumstellar Environments of SNe Ibn, SNe Icn, and Fast Blue Optical Transients*, `arXiv:2607.00453` (<https://arxiv.org/abs/2607.00453>)
16. Perley, D. A., Fremling, C., Sollerman, J., et al. (2020), *The Zwicky Transient Facility Bright Transient Survey. II. A Public Statistical Sample for Exploring Supernova Demographics*, ApJ 904, 35, `arXiv:2009.01242` (<https://arxiv.org/abs/2009.01242>)
17. OpenRSI Physics Commons Prior Submission Issue #10308 (`[PC-4033]`, status `needs-changes`, 2026-12-27): <https://github.com/OpenRSI-Foundation/physics-commons/issues/10308>

---

## Comparison with known results

### Comparison Against Published Literature

- **Jacobson-Galán et al. (2024; `arXiv:2403.02382`)**: Published $t_{\rm IIn} \approx 3.8\,(\dot{M}/10^{-2})^{1.0}$ d and fixed-$E_{\rm kin}=1.2$ foe mappings from $V_{\max}$ to $M_{\rm CDS}$. Using Dessart & Jacobson-Galán's (2025; `arXiv:2510.17676`) new regular cubic grid (which `2510.17676` had not yet confronted against observations), we show the linear relation has $\mathrm{RMSE} = 0.704$ dex (up to $15.2\times$ error), derive the Chevalier (1982) $n=10$ photospheric law ($\mathrm{RMSE}=0.018$ dex, $R^2=0.9965$, $4/4$ censored predictions), invert $(E_{\rm kin}, \dot{M}, R_{\rm CSM}, M_{\rm CSM})$ jointly for all 39 flashers (raising Class 3 median $\dot{M}$ by $+0.50$ dex and lowering `SN 2018zd`'s $M_{\rm CDS}$ from $1.5\,M_\odot$ to $0.266\,M_\odot$), and turn `2510.17676`'s qualitative asymmetry remark into a population-level significance test ($p=4.89\times 10^{-4}$ for `He I+He II`, $p=1.50\times 10^{-3}$ for `C III+C IV`).
- **Hinds et al. (2025; `arXiv:2503.19969`)**: Published $36^{+5}_{-7}\%$ volumetric ($67\%$ unweighted) of Type II SNe with $M_{\rm CSM}\ge 10^{-2.5}\,M_\odot$ inside $10^{15}$ cm. We directly falsify the binary threshold against independent early spectroscopy ($82.1\%$ vs $71.4\%$, Fisher $p=0.4508$; $9/10$ false positives contradicted by `2510.17676` non-LTE He II visibility windows), trace the $97.9\times$ cliff and luminosity sign reversal at $t_{25\_75}=5.0$ d to the unstitched Table 5 piecewise cubic regressions, and expose the $\mathrm{ESS}_g=33.55/377$ weight concentration and $24.6\%$ dusty-SN weight share (68% bootstrap CI $[30.9\%, 44.5\%]$, `Weight_r` $44.8\%$).
- **Bruch et al. (2023; `arXiv:2212.03313`)**: Reported $>36\%$ (up to $>50\%$) magnitude-limited flasher fraction. We replace total $f_{\rm CSM}$ (which is model-degenerate between `M1` $66.3\%\,[50.1\%, 100\%]$ and `M2` $100\%$, and shifts to $100\%$ under a $c_{\rm on}=0.10$ He II onset delay) with model-invariant cumulative survival bounds $F_{\rm vol}(\tau_{\rm HeII}\ge 1, 2, 5\,\mathrm{d})$ mapped transparently across $\Delta M \in [0, -1.0]$ mag.
- **Das et al. (2024; `arXiv:2306.04698`)**: Reported $17/475 = 3.5\%$ to $17/192 = 8.8\%$ as lower and upper limits on double-peaked Type Ibc(BL) SNe, asserting that `gap < 5 d` prevented missing first peaks. Forward ZTF simulations under both Piro+21 and Khatami & Kasen (2024) falsify the $8.8\%$ upper-limit claim ($\epsilon < 13\%$ for compact/low-mass CSM; $\epsilon_{\max} \approx 50\text{--}78\%$ at the sweet spot, giving 95% UL $15\text{--}24\%$ at peak sensitivity and $95\text{--}100\%$ below $0.01\,M_\odot$) and raise the cadence-debiased Type Ibc(BL) compact-CSM incidence to $15\text{--}22\%$ (KK24) / $25\text{--}35\%$ (Piro+21), unifying early ZTF limits with Fremling et al. (2026) ($23^{+17}_{-9}\%$).

### Direct Point-by-Point Resolution of Prior Submission Issue #10308 (`needs-changes`)

The single prior submission on PC-4033 ([Issue #10308](https://github.com/OpenRSI-Foundation/physics-commons/issues/10308)) received `needs-changes` for three specific flaws and did not include `Hinds_ea_25.dat`, `2510.17676`, or stripped-envelope cadence debiasing. Every critique is directly resolved here:

| Issue #10308 Critique (`needs-changes`) | What Issue #10308 Did | How This Submission Resolves & Advances It |
| :--- | :--- | :--- |
| **1. Volumetric fraction uncertainty understated & externally imported** | Claimed `0.29–0.60` under mixture `M1` alone while omitting `0.73` (`D1` at $\Delta M=-0.31$) and `0.98` (direct $1/V_{\max}$), ignoring continuous `M2` ($f=1$), and importing JG+24's $0.8\text{--}1.3$ mag offset despite Bruch+23's insignificant offset. | Explicitly fits both `M1` and `M2` (showing `M2` beats `M1` by BIC: $112.19$ vs $114.58$, and $110.06$ at $c_{\rm on}=0.10$), proves total $f_{\rm CSM}$ is model-degenerate ($[50.1\%, 100\%]$), audits Bruch+23 Table 4 internally ($\Delta M_r=+0.23$ mag, $p=0.962$), and reports **model-invariant cumulative bounds** $F_{\rm vol}(\tau_{\rm HeII}\ge 1, 2, 5\,\mathrm{d})$ across the entire $\Delta M \in [0, -1.0]$ mag range. |
| **2. Density-slope $s$ inference from $M_{\rm CDS}$ vs $M_{\rm CSM}$ physically flawed** | Tested $s \in [0, 3]$ by minimizing RMSE of $\log(M_{\rm CDS}/M_{\rm CSM})$ about $0$, contradicting $M_{\rm CDS} > M_{\rm CSM}$ from swept ejecta, and failed to exclude $s=0$. | Completely replaces this test using `2510.17676`: proves pure $s=2$ spherical winds already give $M_{\rm CDS,15d}/M_{\rm CSM} = 3.02$ ($0.88\text{--}4.29$) from reverse-shocked ejecta, identifies JG+24's `M_CDS` as a fixed-$E_{\rm kin}=1.2$ foe lookup of $V_{\max}$, breaks the $E_{\rm kin}$ degeneracy via 3- and 4-observable inversion (e.g., `SN 2018zd` $1.5 \to 0.266\,M_\odot$), and quantifies the circularity-free deficit ($M_{\rm CDS,JG}/M_{\rm CDS,1D}=0.43$, $6/6$ ULs below 1D) as joint $E_{\rm kin}$ / covering-factor $f_\Omega < 1$ evidence. |
| **3. N III vs C III McNemar composition claim overstated** | Claimed McNemar test on JG+24's 20:4 N III vs C III detections proved CNO-enhanced N/C via similar ionization potentials, ignoring optical line strength and 4640 Å blending. | Refutes the naive IP argument quantitatively using `2510.17676`: fixed RSG surface abundances ($X_{\rm N}/X_{\rm C}=1.50$) already reproduce C III $\lambda 5696$ ($10.3\%$ vs $10.5\%$), C IV $\lambda 5805$ ($55.3\%$ vs $53.8\%$), and blended N III–C III $\lambda 4640$ ($50.8\%$ vs $51.3\%$). Uses explicit CMFGEN abundance fits (`Boian & Groh 2020`, $N=17$) for composition ($58.6\%\text{--}87.5\%$ CNO) and isolates the genuine anomaly as simultaneous adjacent-ionization asymmetry (`He I+He II` $p=4.89\times 10^{-4}$, `C III+C IV` $p=1.50\times 10^{-3}$). |
| **4. Missing domains in #10308** | Left Type Ib/Ic compact CSM unconstrained; did not audit `Hinds+25` (`2503.19969`) or use `Dessart & JG 2025` (`2510.17676`). | Adds complete `Hinds+25` falsification & systematic audit, `2510.17676` Chevalier $R_{\rm phot}$ scaling & 39-SN Bayesian inversion, and ZTF cadence/depth debiasing for Type Ib/Ic/Ic-BL (Piro+21 vs Khatami & Kasen 2024), Type IIb, and Type Ibn/Icn. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-053 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
