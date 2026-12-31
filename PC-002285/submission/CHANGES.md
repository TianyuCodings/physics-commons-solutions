# Revision Summary for PC-002285 (Issue #14917)

This revision thoroughly addresses all three reviewers' requests on Physics Commons issue #14917, together with citation-metadata, table/figure-number, and observation-count corrections. Every updated calculation is implemented and asserted in `verify.py` (`python3 -W error verify.py`, exit 0, runtime ~7 s).

---

## Request 1: Model B Identifiability, Gaussian-Tail Penalties, and Missing He II Implementation

**Reviewer critique**: The previous $39.8\sigma$ ($\Delta\chi^2 = 1582.7$) rejection of pure single-degenerate (SD) models in Model B came almost entirely ($\sim 1575$ of $\chi^2 = 1603$) from two zero-centered Gaussian penalties on SD fractions whose widths were inferred from quoted 95% upper limits and extrapolated far into the tail, whereas SN Ia rate and DTD data alone gave $\Delta\chi^2 \approx 2$; in addition, the He II limit discussed in the write-up was absent from `verify.py`.

**Changes made**:
1. **Removed all zero-centered Gaussian fraction penalties and withdrew the $39.8\sigma$ claim**: `verify.py` no longer places Gaussian penalties on $f_{\rm SD,H}^{\rm late}$ or $f_{\rm SD,H}^{\rm tot}$, and all Gaussian-tail $\sigma$ claims for Model B pure-SD rejection are removed from `SOLUTION.md`.
2. **Added direct observational He II likelihood (`Tier 3A`) and full external audits in `verify.py`**:
   - Embedded `Gilfanov & Bogdán (2010)` Table 1 (6 ellipticals: $L_{X,\rm obs}/L_{X,\rm pred} = 1.51\text{--}2.74\%$, mean $2.13\%$), `Bogdán & Gilfanov (2010)` Table 2 (8 constraining spirals: $3.2\text{--}15.2\%$, median $5.8\%$, mean $7.6\%$), `Johansson et al. (2014)` Table 3 (4 stacked SDSS retired-galaxy age bins; $<4$ Gyr / $2.8$ Gyr stack $\mathrm{He\,II}\,\lambda 4686/\mathrm{H}\beta = 0.075 \pm 0.023$, $\log U \approx -3.5$), and `Woods & Gilfanov (2013)` Fig. 9 & Fig. 7's nonlinear 3 Gyr `MAPPINGS III` photoionization band ($0.070\text{--}0.379$ along the $\log U=-3.5$ upper edge matched to $[\mathrm{O\,III}]/\mathrm{H}\beta$, and $0.047\text{--}0.265$ along the $\log U=-4.0$ lower edge, for $T_{\rm eff}=2\times 10^5$ K, $\Delta M_{\rm SB}=0.3\,M_\odot$).
   - Direct SSP inversion at $\log U=-3.5$ yields $f_{\rm SD,H}(3\,{\rm Gyr}) \le 3.5\%$ (90% one-sided), $\le 4.5\%$ (95% one-sided / 90% two-sided, $\Delta\chi^2=2.71$), and $\le 5.3\%$ (95% two-sided, $\Delta\chi^2=3.84$), alongside `Johansson+ (2014)`'s composite-SFH bound $\le 10\%$ (90% CL) and a $\log U=-4.0$ lower-edge sensitivity check ($\Delta\chi^2=67.9$ at $100\%$ SD, 95% one-sided UL $12.1\%$).
   - In `Tier 3A`, the likelihood term is built directly from the observed $\mathrm{He\,II}/\mathrm{H}\beta$ measurement and its uncertainty (`(r3_pred - 0.075)^2 / 0.023^2`), yielding $\Delta\chi^2 = 174.8$ against pure steady-burning SD in Model B (explicitly scoped to H-accreting SD progenitors burning $\Delta M_{\rm SB}\ge 0.3\,M_\odot$ at $T_{\rm eff}\sim (1\text{--}7)\times 10^5$ K, not long-delay spin-down or low-$T_{\rm eff}$ channels).
3. **Separated rate+DTD bounds from hard conditional external bounds (`Tier 3B`)**:
   - Implemented explicit nonlinear inequality constraints (`SLSQP`) for hard conditional external bounds (`Tier 3B-cond`: `GB10` $\le 5\%$ & `BG10` $\le 15\%$; `Tier 3B-HeII-cond`: `Johansson+ 2014` $\le 10\%$ late with no spiral X-ray cap; `Tier 3B-strict`: `GB10` $\le 5\%$ & `BG10` $\le 8\%$) with **zero penalty inside the allowed interval** and **no extrapolated $\sigma$ claim**.
   - Also upgraded Model B's tardy ($>2.4$ Gyr) $f_{\rm DD}$ lower bound and Model A's delay-time-resolved $f_{\rm DD}(\tau)$ bounds to continuous constrained profile-likelihood optimizations ($\Delta\chi^2 \le 3.841$), correcting the previous Tier 1/2 tardy bounds (`7.0%` / `2.3%`) to the consistent value `0.0%` (since pure SD has $\Delta\chi^2 = 2.1 \le 3.841$ at Tier 1).

| Quantity (95% CL) | Previous submission | Revised submission |
|---|---|---|
| Model A Tier 1 $f_{\rm SD}$ / pure-SD $\Delta\chi^2$ | $[0.0, 42.4]\%$ / $582.1$ | $[0.0, 42.4]\%$ / $582.1$ |
| Model A Tier 2 $f_{\rm SD}$ ($f_{\rm SD,H}, f_{\rm SD,He}$) | $[0.0, 31.5]\%$ ($\le 10.4\%, 23.6\%$) | $[0.0, 31.6]\%$ ($\le 10.5\%, 23.7\%$) |
| Model A Tier 3A (direct J14 He II obs) | *(absent from `verify.py`)* | $[0.0, 31.4]\%$ ($\le 10.3\%, 23.6\%$) |
| Model A Tier 3B-cond (`GB10<=5%, BG10<=15%`) | $[0.0, 29.5]\%$ *(Gaussian artifact)* | $[0.0, 31.6]\%$ ($\le 10.5\%, 23.7\%$) |
| Model A Tier 3B-strict (`GB10<=5%, BG10<=8%`) | $[0.0, 26.1]\%$ *(Gaussian artifact)* | $[0.0, 31.4]\%$ ($f_{\rm SD,H}\le 8.0\%, f_{\rm SD,He}\le 23.7\%$) |
| Model A Tier 3B-cond $f_{\rm DD}(\tau)$ [prompt, interm, tardy] | $[55.9, 78.2, 99.7]\%$ | $[53.1, 72.3, 99.5]\%$ |
| Model B Tier 1 pure-SD $\Delta\chi^2$ / $f_{\rm SD}$ / tardy $f_{\rm DD}$ | $2.1$ / $[0,100]\%$ / $\ge 7.0\%$ | $2.1$ (not rejected) / $[0,100]\%$ / $\ge 0.0\%$ |
| Model B Tier 2 $f_{\rm SD}$ / tardy $f_{\rm DD}$ | $[0,100]\%$ / $\ge 2.3\%$ | $[0,100]\%$ / $\ge 0.0\%$ |
| Model B Tier 3A (direct J14 He II obs) | *(absent from `verify.py`)* | $[0.0, 31.4]\%$, tardy $\ge 95.1\%$, pure-SD $\Delta\chi^2 = 174.8$ |
| Model B Tier 3B-cond (`GB10<=5%, BG10<=15%` hard) | $[0.0, 29.5]\%$, $39.8\sigma$ ($\Delta\chi^2=1582.7$) | $[0.0, 34.9]\%$, tardy $\ge 95.0\%$ *(conditional, no $\sigma$)* |
| Model B Tier 3B-HeII-cond (`J14<=10%`, no spiral cap) | *(not computed)* | $[0.0, 38.5]\%$, tardy $\ge 90.0\%$ *(conditional, no $\sigma$)* |
| Model B Tier 3B-strict (`GB10<=5%, BG10<=8%` hard) | *(not computed)* | $[0.0, 32.8]\%$, tardy $\ge 95.0\%$ *(conditional, no $\sigma$)* |

---

## Request 2: Withdrawal and Redo of the `Yoon+ 2026` Crossover Analysis

**Reviewer critique**: The previous refutation of `Yoon+ (2026)`'s $z \simeq 0.5$ crossover used an assumed lognormal DTD with assumed yields (crossing at $z = 0.80$ rather than $\sim 0.5$), compared against alternative models with much lower assumed SD yields and custom templates, and relied on a main-sequence lifetime argument that does not exclude $50\text{--}100$ Myr events because a main-sequence donor can overflow its Roche lobe well before the end of its main-sequence life (Case A RLOF).

**Changes made**:
1. **Withdrew both the crossover refutation and the `HPT00` main-sequence-lifetime argument**: Removed the `HPT00` $\tau_{\rm MS}$ exclusion from `verify.py` and `SOLUTION.md`, explicitly acknowledging that Case A RLOF permits WD+MS mass transfer well before $\tau_{\rm MS}$. Also corrected the previous apples-to-oranges yield comparison: harmonized onto Chabrier03+Moe17, `Meng & Podsiadlowski (2017)`'s WD+MS yield ($0.25\text{--}0.33\times 10^{-3}\,M_\odot^{-1}$) is within $\sim 1.3\times$ of `Yoon+ (2026)`'s WD+MS subchannel ($0.41\times 10^{-3}$).
2. **Digitized and convolved `Yoon+ (2026)`'s actual published DTDs and cosmic rate**: Extracted all 49 bins of their published global channel DTDs directly from vector PDF `DTD.pdf` ($Y_{\rm SD} = 0.977\times 10^{-3}$, `SD_H` $= 0.693$, `SD_He` $= 0.284$; $Y_{\rm DD} = 0.759\times 10^{-3}\,M_\odot^{-1}$) and their published TNG100+COMPAS cosmic rate from `Cosmic_crossover.pdf` ($z_{\rm cross} = 0.51$, $f_{\rm SD}(0) = 35.6\%$, `Palicio+ 2024` $\chi^2/26 = 3.51$, mean ratio $130.8\%$).
3. **Performed a non-circular model comparison against `Palicio+ 2024 + SDSS-II` (29 observations)**:
   - Convolving `Yoon+ (2026)`'s published DTDs with `MD14`/`MF17` reproduces $z_{\rm cross} = 0.55\text{--}0.62$ (vs. previous synthetic $0.80$).
   - Freely rescaling `Yoon+ (2026)`'s published DTD shapes ($k_{\rm SD}=0.89\text{--}0.97, k_{\rm DD}=0.50\text{--}0.53$) fits the 29 observations well ($\chi^2 = 15.7\text{--}19.6$) and **retains a crossover** ($z_{\rm cross} = 0.04\text{--}0.19$; or $0.08\text{--}0.24$ with $f_{\rm SD,H}(0) \le 15\%$ and free `SD_He`).
   - Replacing their prompt-suppressed DD ($10.7\%$ at $<1$ Gyr) with a continuous $\tau^{-1.08}$ DD ($59.9\%$ at $<1$ Gyr) plus optional `Yoon+ 2026` SD achieves the **same $\chi^2 = 15.7\text{--}19.6$** with **no crossover for $z \le 5$**.
   - Restated the conclusion honestly: the cosmic crossover is **prescription-dependent** (controlled by whether DD is prompt-suppressed at $<1$ Gyr vs. continuous $\tau^{-1.1}$) and is neither refuted nor mandated by current volumetric SN Ia rate and DTD data.

| Quantity | Previous submission | Revised submission |
|---|---|---|
| Baseline DTD source | Assumed lognormal (`M0`) | Digitized `Yoon+ 2026` `DTD.pdf` (49 bins) & `Cosmic_crossover.pdf` |
| Published TNG100+COMPAS $z_{\rm cross}$ / `Palicio` $\chi^2/26$ | *(not extracted)* | $0.51$ / $3.51$ (mean ratio $130.8\%$) |
| `MD14`/`MF17` raw baseline $z_{\rm cross}$ / `Palicio` $\chi^2/26$ | $0.80$ / $5.70\text{--}7.23$ | $0.55\text{--}0.62$ / $6.19\text{--}7.80$ (`SDSS-II` $\chi^2=36.0$) |
| Rescaled `Yoon+ 2026` shapes (29 pts) $\chi^2$ / $z_{\rm cross}$ | *(synthetic `M0r`)* | $15.7\text{--}19.6$ / $0.04\text{--}0.19$ ($0.08\text{--}0.24$ with $f_{\rm SD,H}(0)\le 15\%$) |
| Continuous $\tau^{-1.08}$ DD + Yoon SD (29 pts) $\chi^2$ / $z_{\rm cross}$ | `M1`–`M4`: no crossover | $15.7\text{--}19.6$ / none ($z \le 5$) |
| MS-lifetime exclusion ($50\text{--}100$ Myr) | Claimed via `HPT00` | **Withdrawn** (Case A RLOF can precede $\tau_{\rm MS}$) |
| Overall crossover conclusion | "Refuted / eliminated" | **Prescription-dependent** (neither refuted nor mandated) |

---

## Request 3: Aligning Prescription Claims with Computed Grids, First-MT Tests, and Non-Universal CE Window

**Reviewer critique**: `verify.py` previously harmonized only `Claeys+ 2014` and `SeBa` and screened only `Claeys+` variants; first mass-transfer requirements were not tested; and the common-envelope window was not universal as stated (the $1.4+4.0\,M_\odot$ pair excluded the fiducial $\lambda_{\rm ion}=0.55$, and the $3.5\,M_\odot$ case gave $\alpha_{\rm CE}\lambda_{\rm AGB}=0.90 < 1.00$).

**Changes made**:
1. **Expanded Module 1 to harmonize all six BPS codes and screen multiple published grids**:
   - Explicitly computed harmonization integrals on each code's published $[M_{\min}, M_{\max}]$, IMF, $f_{\rm bin}$, and $a$-distribution for `binary_c` ($\times 2.07$), `SeBa` ($\times 3.06$; all-DWD integrated over $[1,8]\,M_\odot$: $\times 1.28\text{--}1.49 \to 3.06\text{--}3.58\times 10^{-3}\,M_{\odot,{\rm form}}^{-1}$ vs. Milky Way formed-mass $2.76\text{--}3.78\times 10^{-3}$), `StarTrack` ($\times 2.58$), `Brussels` ($\times 1.84$), `Yunnan/BSE` ($\times 1.32$, using an analytical CDF variable substitution for Eggleton89/Miller–Scalo79), and `COMPAS` ($\times 0.95$), showing DD convergence across 5 codes from $3.80\times$ raw spread down to $1.69\times$ ($[0.61, 1.03]\times 10^{-3}\,M_\odot^{-1}$).
   - Added explicit multi-grid screening for `StarTrack` (`Ruiter+ 2011` Table 1: `A1` pass, `A.125` and `G1.5` fail), `SeBa` SD retention (`Bours+ 2013` Table 1: $>1500\times$ span), and explicit mass-transfer diagnostics in `Claeys+ 2014` (`#C, #D, #E2, #H2` fail; `#E1, #H1` pass).
2. **Added direct analytical first mass-transfer tests in Module 1C**:
   - Integrated `Mennekens+ (2010)` Eqs. (2)–(5) (L2/circumbinary angular-momentum loss, $\eta=2.3$) vs. isotropic re-emission ($\gamma_{\rm RLOF}=M_d/M_a$) on the canonical $4.0+3.6\,M_\odot$ ($P_i=5.0$ d $\to M_{1f}=0.65\,M_\odot$) binary: showing $\beta \gtrsim 0.8\text{--}0.9$ ($a_f = 59.8\text{--}245.8\,R_\odot$) is specifically required under L2 loss (whereas $\beta \le 0.5$ shrinks to $\le 6.6\,R_\odot$ and merges), while isotropic re-emission widens to $245.8\text{--}254.9\,R_\odot$ ($P_f=161.94\text{--}228.48$ d, matching the conservative limit at $\beta=1$) for all $\beta \in [0, 1]$.
   - Evaluated `Nelemans+ (2000)` / `Woods+ (2012)` Eq. (4) $\gamma$-CE vs. Webbink $\alpha$-CE ($\alpha\lambda=1$), demonstrating $31\text{--}36\times$ shrinkage for $\alpha$-CE vs. $a_f/a_i = 0.54\text{--}2.43$ with high sensitivity $|\partial(a_f/a_i)/\partial\gamma| = 2.48\text{--}6.33$ for $\gamma \in [1.50, 1.75]$.
3. **Dropped the false "universal" CE claim and mapped the full donor-mass-dependent window (including $3.5\,M_\odot$)**:
   - Tested all 6 `(RGB, TP-AGB)` pairs (`1.2–1.8 Msun` RGB vs. `3.5–6.0 Msun` TP-AGB) in Module 2.
   - Explicitly reported that both `1.4 + 3.5` ($\alpha_{\rm CE}\in[0.18,0.24], \lambda_{\rm ion}\in[0.68,1.00]$) and `1.4 + 4.0` ($[0.18,0.24]\times[0.65,1.00]$) exclude $\lambda_{\rm ion}=0.55$, and that $(0.25, 0.55)$ yields $\alpha\lambda_{\rm AGB}=0.90 < 1.00$ for $3.5\,M_\odot$.
   - Showed that fixed `1.4 Msun` RGB vs. all `3.5–6.0 Msun` TP-AGB intersects only in a narrow high-recombination corner ($\alpha_{\rm CE}\in[0.18,0.24], \lambda_{\rm ion}\in[0.68,1.00]$; e.g., $(0.20, 0.90)$ gives $\alpha\lambda_{\rm RGB1.4}=0.57$, $\alpha\lambda_{\rm AGB3.5}=1.03$, $\alpha\lambda_{\rm AGB5.0}=1.48$), whereas including `1.8 Msun` RGB renders the 6-pair joint intersection **empty**—proving constant $(\alpha_{\rm CE}, \lambda_{\rm ion})$ is **not universal**.

| Quantity | Previous submission | Revised submission |
|---|---|---|
| Codes harmonized in `verify.py` | 2 (`Claeys+`, `SeBa`: $\times 2.10, \times 3.10$ on $[0.1,80]$) | 6 (`binary_c` $\times 2.07$, `SeBa` $\times 3.06$, `StarTrack` $\times 2.58$, `Brussels` $\times 1.84$, `Yunnan/BSE` $\times 1.32$, `COMPAS` $\times 0.95$ on code-specific $[M_{\min},M_{\max}]$) |
| Grids screened in `verify.py` | `Claeys+ 2014` only | `Claeys+ 2014` (35), `StarTrack` (`Ruiter+ 2011` Table 1), `SeBa` SD (`Bours+ 2013` Table 1) |
| First-MT analytical tests | Absent from `verify.py` | `Mennekens+ 2010` L2 vs. isotropic re-emission; `Nelemans+ 2000`/`Woods+ 2012` $\gamma$-CE vs. $\alpha$-CE |
| CE $(\alpha_{\rm CE}, \lambda_{\rm ion})$ claim | "Single universal window $[0.12,0.33]\times[0.28,1.00]$, fiducial $(0.25, 0.55)$" | **Non-universal, mass-dependent**: $1.4+3.5/4.0\,M_\odot$ require $\alpha\in[0.18,0.24], \lambda_{\rm ion}\in[0.68/0.65, 1.00]$ (excluding $0.55$, where $3.5\,M_\odot$ gives $\alpha\lambda=0.90<1.00$); 6-pair joint intersection **empty** |

---

## Additional Corrections

- **SN Ia observation count and table/figure numbers**: Corrected the text count from "41 SN Ia observations (25 detections + 1 UL in `Palicio+ 2024`)" to the count present in `verify.py`: **42 SN Ia detections** (3 SDSS-II + 2 DES + 11 cluster + 26 `Palicio+ 2024` detections) + 1 high-$z$ upper limit; also verified published table/figure numbers (`Maoz+ 2012` Table 2, `Johansson+ 2014` Table 3, `Woods & Gilfanov 2013` Fig. 9 & Fig. 7, `Mennekens+ 2010` Eqs. 2–5).
- **Verified `## Sources` metadata and 1-to-1 citation hygiene**: Audited every arXiv ID and title against downloaded arXiv sources, fixing mismatches from issue #14917 (using `astro-ph/0006216` for `Nelemans+ 2000` and `1102.1039` for `Woods+ 2012` ApJ, updating arXiv titles for `Bogdán & Gilfanov 2010`, `Wang+ 2010`, `Maoz 2024`, `Palicio+ 2024`, `van Zeist+ 2025`, `Mandel+ 2025`, `Heiger+ 2026`, `Yoon+ 2026`, adding directly opened `Johansson+ 2014` `1401.1344`, `Moe & Di Stefano 2017` `1606.05347`, `Madau & Dickinson 2014` `1403.0007`, and `Madau & Fragos 2017` `1606.07887`, and pruning 4 uncited bibliography entries so all 42 listed sources are both opened and explicitly cited in `SOLUTION.md`).
