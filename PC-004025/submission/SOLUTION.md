# PC-004025: Cumulative All-Sky Fast Radio Burst Rate as a Function of Fluence

## Result

We present a selection-corrected, repeat-burst-inclusive synthesis of the cumulative all-sky fast radio burst (FRB) rate $R_{\rm all}(>F)$ and its logarithmic slope $\alpha_{\rm eff}(F) \equiv d\ln R_{\rm all}(>F)/d\ln F$ across the **$3.55$ orders of magnitude** in band-averaged fluence directly constrained by blind radio detections (**$0.0146\text{–}52.2\ \mathrm{Jy\,ms}$** in native survey bands across 10 detection surveys from FAST CRAFTS to ASKAP CRAFT Fly's Eye; **$0.0141\text{–}51.7\ \mathrm{Jy\,ms}$**, or $3.56\ \mathrm{dex}$, scaled to the $1.35\ \mathrm{GHz}$ reference band) over $145\ \mathrm{MHz}\text{–}1.4\ \mathrm{GHz}$. The synthesis integrates the 2026 CHIME/FRB Catalog 2 dataset (`chimefrbcat2.csv`, arXiv:2601.09399), the official 4D injection selection function (McGregor et al. 2026, arXiv:2606.26334), the 2026 Catalog 2 volumetric population analysis (Jain et al. 2026, arXiv:2611.28334), and 12 independent blind radio surveys (10 detection surveys plus 2 non-detection upper-limit surveys—LOFAR ARTEMIS at $310\ \mathrm{Jy\,ms}$ and GReX at $5\times 10^4\ \mathrm{Jy\,ms}$—both of which sit $>100\times$ above the model prediction and serve as weak consistency bounds rather than slope constraints), alongside 4 external cross-checks. Values beyond $52.2\ \mathrm{Jy\,ms}$ are explicitly identified as extrapolations.

1. **Resolution of a $4\pi$ volumetric-rate normalization discrepancy in the CHIME/FRB literature:**
   Direct inspection of Shin et al. (2023, arXiv:2207.14316, Appendix A, $R(z)=\chi(z)^2(d\chi/dz)\Phi(z)$, and public code `debias/model_objects.py` lines 756–770) shows that `differential_volume_element(z)` evaluates $\chi(z)^2 d\chi/dz$ (per steradian) rather than the full-sky comoving volume element $4\pi \chi(z)^2 d\chi/dz$, while combining it with the dimensionless sky fraction $f_{\rm sky}=0.0277$. Consequently, published $\Phi_0(>10^{39}\ \mathrm{erg})$ values in analyses inheriting this formalism—Shin et al. (2023), Jain et al. (2026), and Lei et al. (2026, arXiv:2612.16024)—are inflated by an algebraic factor of $4\pi \approx 12.5664$ relative to the true all-sky volumetric density ($\Phi_0^{\rm true} = \Phi_0^{\rm pub}/(4\pi)$). Applying the $4\pi$ correction brings Shin et al. (2023)'s projection at $600\ \mathrm{MHz}$ ($F>5\ \mathrm{Jy\,ms}$, $\tau_{600}<10\ \mathrm{ms}$) from $7534.1$ down to $599.5\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ (within $0.5\sigma$ of the Catalog 1 Erratum rate $525\pm 30^{+140}_{-130}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$), brings Jain et al. (2026)'s Catalog 2 Base and Rate projections ($\tau_{600}<30\ \mathrm{ms}$) from $5650.0$ and $12544.7$ down to $449.6$ and $998.3\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ (unique sources), brings Lei et al. (2026) from $3337.0$ down to $265.6\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$, and reconciles shallow-$\gamma$ CHIME intensity fits with steep-$\gamma$ fits that explicitly include $4\pi$ (such as Gupta et al. 2025, arXiv:2501.09810, whose published $552^{+47}_{-52}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ is reproduced as $469.3\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ without any $4\pi$ rescaling).

2. **Repeat-burst-inclusive CHIME Catalog 2 rate at $600\ \mathrm{MHz}$ ($B=400\ \mathrm{MHz}$, $F>5\ \mathrm{Jy\,ms}$):**
   From the 2,489 clean Catalog 2 bursts ($\mathrm{S/N}\ge 12$, $\mathrm{DM}\ge 100\ \mathrm{pc\,cm}^{-3}$, $\tau_{600}<30\ \mathrm{ms}$: 2,099 unique sources plus 390 subsequent bursts from 73 repeaters), the raw repeat-burst multiplier is $M_{\rm rep}=1.1858$ with source-level bootstrap 68% CI $[1.1058, 1.2635]$ and 95% CI $[1.0700, 1.3654]$ (dominated by hyperactive-repeater cosmic variance: excluding FRB 20220912A [148 bursts] gives $1.1158$; excluding the top two repeaters [+ FRB 20180916B, 63 bursts] gives $1.0863$). Because repeat bursts are $4.24\times$ wider (median $w=2.25\ \mathrm{ms}$ vs $0.53\ \mathrm{ms}$) and narrower in bandwidth ($134.1$ vs $296.8\ \mathrm{MHz}$), the official McGregor et al. (2026) 4D selection function yields a relative detection efficiency $\mathcal{E}_{\rm rep}(5\ \mathrm{Jy\,ms}) = \langle S_{\rm rep,sub}\rangle/\langle S_{\rm uniq}\rangle = 0.8685$ (rising monotonically from $0.7663$ at $2\ \mathrm{Jy\,ms}$ to $1.0318$ at $100\ \mathrm{Jy\,ms}$), raising the selection-corrected 5.15-yr Catalog 2 multiplier to $M_{\rm rep}^{\rm sel}(5\ \mathrm{Jy\,ms}) = 1.2139$ and the 5-year mean 1-yr baseline multiplier to $M_{\rm rep}^{\rm sel}(1\,\mathrm{yr}, 5\ \mathrm{Jy\,ms}) = 1.1974$ (Year-1 Cat 1 subset: $1.0560$). Transferring the Catalog 1 Erratum anchor across scattering domains using the 2026 scattering distributions (Jain et al. lognormal+UL vs McGregor et al. lognormal) gives:
   - **Unique sources:** $R_{\rm uniq}(>5\ \mathrm{Jy\,ms}; 600\ \mathrm{MHz}) = 670\text{–}727\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ ($\tau_{600}<30\ \mathrm{ms}$) and $822\text{–}931\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ (all-$\tau$).
   - **All bursts (repeat-inclusive, 5-yr mean 1-yr $M_{\rm rep}^{\rm sel}=1.1974$):** $R_{\rm all}(>5\ \mathrm{Jy\,ms}; 600\ \mathrm{MHz}) = 802\text{–}870\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ ($\tau_{600}<30\ \mathrm{ms}$; $707\text{–}767$ using Year-1 $M_{\rm rep}^{\rm sel}=1.0560$) and $984\text{–}1114\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ (all-$\tau$).
   - **Joint multi-band synthesis value at $600\ \mathrm{MHz}$ ($F>5\ \mathrm{Jy\,ms}$, Jain+26 scattering):** $R_{\rm all}(>5\ \mathrm{Jy\,ms}) = 821\ [643, 1050]_{68\%}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ (all-$\tau$) and $669\ [524, 853]_{68\%}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ ($\tau_{600}<30\ \mathrm{ms}$), consistent within $1\sigma$ with both the direct transfer and the $4\pi$-corrected Jain et al. (2026) projections ($546$ Base to $1212$ Rate $\mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ for $\tau_{600}<30\ \mathrm{ms}$).

   Separately, on the raw observed Catalog 2 S/N distribution ($\mathrm{S/N}\in[12,200]$; distinct from injection-deconvolved unique-source fluence distributions), including subsequent repeat bursts steepens the truncated Pareto MLE slope by $\Delta\alpha_{\rm rep}=-0.129$ ($-1.431\pm 0.037$ unique vs $-1.560\pm 0.036$ all-burst). Because $344/390$ ($88.2\%$) of subsequent repeat bursts occur at $\mathrm{DM}<500\ \mathrm{pc\,cm}^{-3}$ (median DM $265.7$ vs $553.9\ \mathrm{pc\,cm}^{-3}$ for unique sources; median S/N $16.22$ vs $19.80$), adding them shifts the observed Catalog 2 low-DM vs high-DM S/N split from $4.9\sigma$ ($-1.232\pm 0.053$ at $\mathrm{DM}<500$ vs $-1.600\pm 0.052$ at $\mathrm{DM}\ge 500$) to $1.6\sigma$ ($-1.503\pm 0.050$ vs $-1.619\pm 0.052$). This Catalog 2 steepening is itself heavily weighted by nearby hyperactive repeaters: excluding FRB 20220912A and FRB 20180916B yields an all-burst slope of $-1.489\pm 0.037$ and retains a $3.7\sigma$ split ($-1.345\pm 0.052$ vs $-1.619\pm 0.052$).

3. **Cumulative all-sky rate $R_{\rm all}(>F)$ and fluence-dependent slope $\alpha_{\rm eff}(F)$ across the detection-constrained range $0.0146\text{–}52.2\ \mathrm{Jy\,ms}$ (with bright-end extrapolations):**
   In the joint Poisson-lognormal likelihood fit across 12 independent surveys ($145\ \mathrm{MHz}\text{–}1.4\ \mathrm{GHz}$) using broadband finite-bandwidth spectral transfer (`M1_BB`) and Jain et al. (2026) scattering transfer, the **10 surveys with detections ($N>0$)** span **$0.0146\text{–}52.2\ \mathrm{Jy\,ms}$** ($3.55\ \mathrm{dex}$ native, from FAST CRAFTS $N=4$ to ASKAP CRAFT Fly's Eye $F_{\rm eff}=52.2\ \mathrm{Jy\,ms}$ at $\alpha_{\rm hi}=-1.605$, $N=19$; equivalent to **$0.0141\text{–}51.7\ \mathrm{Jy\,ms}$**, $3.56\ \mathrm{dex}$, at $1.35\ \mathrm{GHz}$). The two $N=0$ non-detection upper-limit surveys included in the likelihood provide only weak consistency checks and do **not** constrain the rate or slope: GReX ($1.40\ \mathrm{GHz}$, $5\times 10^4\ \mathrm{Jy\,ms}$, 95% UL $<2.29\times 10^{-2}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$) sits **$136\times$ above** the SBPL prediction ($1.68\times 10^{-4}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$, $\lambda_{\rm pred}=0.022$, $-2\ln\mathcal{L}_i=0.04$; dropping GReX shifts $\alpha_{\rm hi}$ by $<0.005$ and $\alpha_{\rm sp}$ by $0.001$), and LOFAR ARTEMIS ($145\ \mathrm{MHz}$, $310\ \mathrm{Jy\,ms}$, 95% UL $<29\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$) sits **$337\times$ above** the SBPL prediction ($8.62\times 10^{-2}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$, $\lambda_{\rm pred}=0.0089$, $-2\ln\mathcal{L}_i=0.02$).

   Over the full 12-survey dataset, a smoothly broken power law (`SBPL`, $\Delta=0.35$, 5 parameters) yields $-2\ln\mathcal{L}=46.97$ ($\mathrm{BIC}=59.39$), outperforming a single power law (`PL`, $-2\ln\mathcal{L}=70.93$, $\mathrm{BIC}=78.38$) by $\Delta(-2\ln\mathcal{L}) = 23.96$ ($2\ \mathrm{dof}$, $p = 6.27\times 10^{-6}$, $4.5\sigma$; $\Delta\mathrm{BIC}=-18.99$), while a single power law rejects a pure Euclidean $\alpha=-3/2$ slope by $\Delta(-2\ln\mathcal{L})=17.85$ ($p=2.38\times 10^{-5}$). Best-fit SBPL parameters and profile-likelihood confidence intervals at the $1.35\ \mathrm{GHz}$ ($B=330\ \mathrm{MHz}$) anchor are:
   - Break fluence: $\log_{10}(F_b/\mathrm{Jy\,ms}) = -0.696\ [-0.996, -0.229]_{68\%}\ [-1.201, +0.085]_{95\%}$, i.e., $F_b = 0.201\ [0.101, 0.590]_{68\%}\ [0.063, 1.216]_{95\%}\ \mathrm{Jy\,ms}$.
   - Rate at break: $\log_{10}(R_b/\mathrm{sky}^{-1}\,\mathrm{d}^{-1}) = +4.802\ [+4.133, +5.207]_{68\%}\ [+3.704, +5.437]_{95\%}$.
   - Low-fluence asymptotic slope ($F\ll F_b$): $\alpha_{\rm lo} = -0.170\ [-0.601, 0.000]_{68\%}\ [-0.825, 0.000]_{95\%}$.
   - High-fluence asymptotic slope ($F\gg F_b$, constrained up to $52.2\ \mathrm{Jy\,ms}$): $\alpha_{\rm hi} = -1.605\ [-1.710, -1.502]_{68\%}\ [-1.868, -1.408]_{95\%}$ (compatible with Euclidean $-1.50$ at the $1\sigma$ boundary, **subject to strong ASKAP leverage below**).
   - Broadband spectral index: $\alpha_{\rm sp} = -0.423\ [-0.649, -0.194]_{68\%}\ [-0.866, +0.030]_{95\%}$ (`Jain+26` scattering, **subject to strong CHIME leverage below**).

   **Critical leave-one-survey-out leverage diagnostics:** Three individual surveys dominate the three key structural inferences of the multi-band fit, meaning that the formal profile-likelihood intervals understate single-survey systematic sensitivity:
   - **Faint-end break depends on FAST CRAFTS ($0.0146\ \mathrm{Jy\,ms}$, $N=4$):** Dropping any single survey other than FAST CRAFTS preserves a statistically significant break (e.g., dropping Parkes HTRU-HiLAT still gives $\Delta(-2\ln\mathcal{L})=10.88$, $p=4.34\times 10^{-3}$, and inflating all Poisson systematic floors to $\sigma_{\rm sys}=0.50$ gives $\Delta(-2\ln\mathcal{L})=13.26$, $p=1.32\times 10^{-3}$). However, dropping FAST CRAFTS collapses $\Delta(-2\ln\mathcal{L})$ to **$0.41$** ($p=0.814$), leaving the remaining detection-constrained range ($0.132\text{–}52.2\ \mathrm{Jy\,ms}$, $2.60\ \mathrm{dex}$) well described by a single power law $\alpha=-1.582\ [-1.679, -1.487]_{68\%}$.
   - **Negative cross-band spectral index depends on CHIME Cat 1+2 ($600\ \mathrm{MHz}$, $N=265$):** Dropping CHIME causes the inferred cross-band spectral index to **flip positive**—to **$\alpha_{\rm sp} = +0.328\ [-0.213, +0.940]_{68\%}\ [-0.672, +1.589]_{95\%}$** ($+0.33$) under SBPL and **$+0.711\ [-0.035, +1.518]_{68\%}$** ($+0.71$) under PL (with `Jain+26` scattering). In fact, without CHIME the best-fit $\alpha_{\rm sp}$ is positive under *all four* scattering models ($+0.479$ `none`, $+0.328$ `jain`, $+0.300$ `mcgregor`, $+0.078$ `sbi` for SBPL; $+0.868$, $+0.711$, $+0.690$, $+0.400$ for PL), with wide 68% CIs spanning zero. This flip is driven by UTMOST's low observed rate at $843\ \mathrm{MHz}$ ($98$ vs $284\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ predicted, contributing $-2\ln\mathcal{L}_i=9.73$, the single largest residual in the fit): dropping both CHIME and UTMOST leaves only $N=1$ GBNCC below $1\ \mathrm{GHz}$ and reverts $\alpha_{\rm sp}$ to $-0.656$.
   - **High-fluence slope depends strongly on ASKAP CRAFT Fly's Eye ($F_{\rm eff}=52.2\ \mathrm{Jy\,ms}$, $N=19$):** Dropping ASKAP contracts the detection-constrained fluence range to $0.0146\text{–}8.0\ \mathrm{Jy\,ms}$ ($0.0146\text{–}4.1\ \mathrm{Jy\,ms}$ at L-band) and steepens the standard-fit high-fluence slope from $-1.605$ to **$\alpha_{\rm hi}=-1.90$** (`-1.899`, $F_b=0.321\ \mathrm{Jy\,ms}$, $\alpha_{\rm sp}=-0.623$), **outside both the 68% ($[-1.710, -1.502]$) and 95% ($[-1.868, -1.408]$) intervals** of the full fit, driven by the steep rate drop between Parkes HTRU-HiLAT ($0.60\ \mathrm{Jy\,ms}$) and Apertif/UTMOST ($4.1\text{–}8.0\ \mathrm{Jy\,ms}$). Moreover, without ASKAP the steep side of the $\alpha_{\rm hi}$ likelihood profile is unbounded down to the prior boundary ($\alpha_{\rm hi}=-2.50$, $F_b=1.30\ \mathrm{Jy\,ms}$, $-2\ln\mathcal{L}=35.85$ vs $38.23$ at $-1.899$; 68% upper bound $-1.702$) because no detections remain above $8.0\ \mathrm{Jy\,ms}$. Conversely, dropping Parkes HTRU-HiLAT flattens $\alpha_{\rm hi}$ to $-1.500\ [-1.637, -1.380]_{68\%}$. Thus, the leave-one-survey-out systematic envelope on $\alpha_{\rm hi}$ spans at least $[-1.90, -1.50]$ (and is unbounded on the steep side without ASKAP), substantially wider than the formal 68% CI $[-1.710, -1.502]$; our conclusion that $\alpha_{\rm hi}$ is consistent with a near-Euclidean slope is contingent on ASKAP Fly's Eye's bright-end calibration.

   **Table 1: Cumulative all-sky rate $R_{\rm all}(>F)$ and local slope $\alpha_{\rm eff}(F)$ (`M1_BB` + `SBPL`, Jain+26 scattering).** Rows with $F \le 50\ \mathrm{Jy\,ms}$ lie within the detection-constrained range at $1.35\ \mathrm{GHz}$ ($0.0141\text{–}51.7\ \mathrm{Jy\,ms}$; note $0.015\text{–}0.13\ \mathrm{Jy\,ms}$ is anchored by FAST CRAFTS, and at $600\ \mathrm{MHz}$ only $5\ \mathrm{Jy\,ms}$ is directly anchored by CHIME while $0.1\text{–}50\ \mathrm{Jy\,ms}$ relies on spectral transfer from L-band detections). Rows above $52.2\ \mathrm{Jy\,ms}$ ($1000$ and $50{,}000\ \mathrm{Jy\,ms}$) are **extrapolations** beyond detections.

   | Fluence $F$ [Jy ms] | Regime ($1.35\ \mathrm{GHz}$ / $600\ \mathrm{MHz}$) | $R_{\rm all}(>F)$ at $1.35\ \mathrm{GHz}$ ($B=330\ \mathrm{MHz}$, all-$\tau$) [$\mathrm{sky}^{-1}\,\mathrm{d}^{-1}$] | 68% Profile CI ($1.35\ \mathrm{GHz}$) | 95% Profile CI ($1.35\ \mathrm{GHz}$) | $\alpha_{\rm eff}(F)$ ($1.35\ \mathrm{GHz}$) | $R_{\rm all}(>F)$ at $600\ \mathrm{MHz}$ ($B=400\ \mathrm{MHz}$, all-$\tau$) [68% CI] | $R_{\rm all}(>F)$ at $600\ \mathrm{MHz}$ ($\tau_{600}<30\ \mathrm{ms}$) [68% CI] |
   |---:|:---|---:|---:|---:|---:|---:|---:|
   | $0.015$ | Detection (FAST-anchored) / — | $1.26\times 10^5$ | $[6.89\times 10^4,\ 2.19\times 10^5]$ | $[3.81\times 10^4,\ 3.50\times 10^5]$ | $-0.17$ | — | — |
   | $0.1$ | Detection (FAST–PALFA) / Band transfer | $8.93\times 10^4$ | $[4.19\times 10^4,\ 1.76\times 10^5]$ | $[2.67\times 10^4,\ 2.48\times 10^5]$ | $-0.25$ | $9.63\times 10^4\ [4.77\times 10^4,\ 1.96\times 10^5]$ | $7.85\times 10^4\ [3.89\times 10^4,\ 1.60\times 10^5]$ |
   | $0.2$ | Detection / — | $6.38\times 10^4$ | $[2.98\times 10^4,\ 9.76\times 10^4]$ | $[1.95\times 10^4,\ 1.29\times 10^5]$ | $-0.88$ | — | — |
   | $0.5$ | Detection / Band transfer | $1.86\times 10^4$ | $[1.41\times 10^4,\ 2.45\times 10^4]$ | $[1.07\times 10^4,\ 3.14\times 10^4]$ | $-1.57$ | $3.20\times 10^4\ [2.01\times 10^4,\ 4.52\times 10^4]$ | $2.61\times 10^4\ [1.64\times 10^4,\ 3.68\times 10^4]$ |
   | $1.0$ | Detection / Band transfer | $6.16\times 10^3$ | $[4.88\times 10^3,\ 7.81\times 10^3]$ | $[3.88\times 10^3,\ 1.03\times 10^4]$ | $-1.60$ | $1.08\times 10^4\ [8.07\times 10^3,\ 1.46\times 10^4]$ | $8.84\times 10^3\ [6.58\times 10^3,\ 1.19\times 10^4]$ |
   | $5.0$ | Detection / Direct ($600\ \mathrm{MHz}$) | $466$ | $[392,\ 559]$ | $[328,\ 684]$ | $-1.61$ | $821\ [643,\ 1.05\times 10^3]$ | $669\ [524,\ 853]$ |
   | $50$ | Detection (ASKAP-anchored) / Band transfer | $11.6$ | $[8.34,\ 15.7]$ | $[6.15,\ 20.9]$ | $-1.61$ | $20.4\ [14.5,\ 28.5]$ | $16.6\ [11.8,\ 23.2]$ |
   | $1000$ | **Extrapolation** / **Extrapolation** | $9.42\times 10^{-2}$ | $[5.10\times 10^{-2},\ 0.170]$ | $[2.58\times 10^{-2},\ 0.290]$ | $-1.61$ | $0.166\ [9.06\times 10^{-2},\ 0.299]$ | $0.135\ [7.39\times 10^{-2},\ 0.244]$ |
   | $50{,}000$ | **Extrapolation** (GReX UL $136\times$ above) / — | $1.77\times 10^{-4}$ | $[6.38\times 10^{-5},\ 4.62\times 10^{-4}]$ | $[1.77\times 10^{-5},\ 1.14\times 10^{-3}]$ | $-1.61$ | — | — |

   **Table 2: Full 15-variant leave-one-survey-out and systematic sensitivity suite (`M1_BB`, Jain+26 scattering).**

   | Variant | $\Delta(-2\ln\mathcal{L})$ (SBPL vs PL) | $p_{\rm break}$ | $F_b$ [Jy ms] | $\alpha_{\rm lo}$ | $\alpha_{\rm hi}$ | $\alpha_{\rm sp}$ (SBPL) | $\alpha_{\rm sp}$ (PL) |
   |:---|---:|---:|---:|---:|---:|---:|---:|
   | Full 12 independent surveys | $23.96$ | $6.27\times 10^{-6}$ | $0.201$ | $-0.17$ | $-1.61$ | $-0.423$ | $-0.647$ |
   | **Drop FAST_CRAFTS** | **$0.41$** | **$8.14\times 10^{-1}$** | $0.195$ | $-0.00$ | $-1.61$ | $-0.423$ | $-0.442$ |
   | Drop Parkes_HTRU24 | $10.88$ | $4.34\times 10^{-3}$ | $0.116$ | $-0.05$ | $-1.50$ | $-0.571$ | $-1.007$ |
   | Drop Arecibo_PALFA | $23.54$ | $7.72\times 10^{-6}$ | $0.151$ | $-0.00$ | $-1.60$ | $-0.423$ | $-0.662$ |
   | Drop MeerTRAP_CB | $23.80$ | $6.78\times 10^{-6}$ | $0.227$ | $-0.17$ | $-1.64$ | $-0.385$ | $-0.683$ |
   | Drop UTMOST | $23.12$ | $9.53\times 10^{-6}$ | $0.197$ | $-0.17$ | $-1.57$ | $-0.523$ | $-0.784$ |
   | **Drop CHIME_Cat12** | $22.02$ | $1.65\times 10^{-5}$ | $0.202$ | $-0.17$ | $-1.59$ | **$+0.328$** | **$+0.711$** |
   | **Drop ASKAP_FE** | $25.08$ | $3.58\times 10^{-6}$ | $0.321$ | $-0.26$ | **$-1.90$** | $-0.623$ | $-0.460$ |
   | Drop Apertif_ALERT | $24.79$ | $4.15\times 10^{-6}$ | $0.225$ | $-0.19$ | $-1.61$ | $-0.337$ | $-0.639$ |
   | Drop GReX | $23.01$ | $1.01\times 10^{-5}$ | $0.200$ | $-0.17$ | $-1.60$ | $-0.422$ | $-0.628$ |
   | Drop LOFAR_ARTEMIS | $23.89$ | $6.49\times 10^{-6}$ | $0.201$ | $-0.17$ | $-1.60$ | $-0.424$ | $-0.656$ |
   | Add Parkes_SUPERB (13 surveys) | $24.36$ | $5.13\times 10^{-6}$ | $0.195$ | $-0.17$ | $-1.60$ | $-0.438$ | $-0.607$ |
   | Drop MeerTRAP (CB+IBs) | $22.14$ | $1.56\times 10^{-5}$ | $0.210$ | $-0.17$ | $-1.63$ | $-0.428$ | $-0.747$ |
   | MeerTRAP $\eta_p=1.0$ | $19.06$ | $7.28\times 10^{-5}$ | $0.148$ | $-0.12$ | $-1.54$ | $-0.523$ | $-0.730$ |
   | Inflated sys error ($\sigma_{\rm sys}=0.50$) | $13.26$ | $1.32\times 10^{-3}$ | $0.194$ | $-0.19$ | $-1.60$ | $-0.532$ | $-0.604$ |

4. **Cross-band scattering–spectrum degeneracy (CHIME-anchored) & broadband vs narrowband test:**
   In the full 12-survey fit, omitting scattering completeness recovers the historical "flat-spectrum" inference ($\alpha_{\rm sp}=-0.089\ [-0.310,+0.140]_{68\%}$ under SBPL; $-0.174\ [-0.437,+0.102]_{68\%}$ under PL). Including the 2026 CHIME Catalog 2 scattering completeness ($\tau\propto\nu^{-4}$) shifts the full-sample cross-band spectral index monotonically negative: $\alpha_{\rm sp}=-0.423\ [-0.649,-0.194]_{68\%}$ (`Jain+26` lognormal+UL), $-0.516\ [-0.742,-0.287]_{68\%}$ (`McGregor+26` lognormal), and $-0.746\ [-0.972,-0.520]_{68\%}$ (`McGregor+26` 4D-SBI tail; $-1.062\ [-1.342,-0.779]_{68\%}$ under PL), moving cross-band rates toward Jain et al. (2026)'s internal $k$-correction constraint $\alpha_{\rm sp}=-1.0^{+0.5}_{-0.6}$. **Qualification:** As Table 2 demonstrates, this negative cross-band spectral index is anchored by the CHIME $600\ \mathrm{MHz}$ vs $1.25\text{–}1.4\ \mathrm{GHz}$ lever arm rather than by an independent multi-instrument sub-GHz consensus. Without CHIME, the remaining sub-GHz detections (UTMOST $843\ \mathrm{MHz}$, $N=6$, and GBNCC $350\ \mathrm{MHz}$, $N=1$) pull $\alpha_{\rm sp}$ positive under every scattering model ($+0.33$ SBPL, $+0.71$ PL under `Jain+26`, with 68% CI $[-0.213, +0.940]$ spanning zero). Thus, resolving the cross-band scattering–spectrum degeneracy depends critically on CHIME's absolute $600\ \mathrm{MHz}$ rate normalization and scattering completeness relative to L-band, and remains in tension with UTMOST's lower rate at $843\ \mathrm{MHz}$.

   Explicit band-averaged narrowband modeling (`M2_NB`, $\Delta\nu_{\rm FWHM}/\nu_0=0.223$, featuring receiver-bandwidth dilution $\propto (B/B_{\rm ref})^{1+\alpha_F}$) worsens the fit by $\Delta(-2\ln\mathcal{L})=+4.82$ relative to broadband (`M1_BB`) because UTMOST's narrow fractional band ($B/\nu_c=0.037$) raises its predicted rate from $284$ to $379\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ against $98\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ observed. A hybrid 85% broadband + 15% narrowband mixture (`M3_MIX`) performs nearly identically to `M1_BB` ($-2\ln\mathcal{L}=47.40$, $\alpha_{\rm sp}=-0.484$).

5. **External checks and ultra-bright Galactic magnetar upturn (extrapolation regime):**
   Extrapolating the extragalactic fit far above the $52.2\ \mathrm{Jy\,ms}$ detection boundary to $1.405\ \mathrm{GHz}$ at $F>1.5\times 10^6\ \mathrm{Jy\,ms}$ predicts $7.14\times 10^{-7}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$, whereas STARE2 (Bochenek et al. 2020, arXiv:2005.10828, Galactic magnetar SGR 1935+2154) measures $9.81^{+9.42}_{-5.56}\times 10^{-3}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$—a $1.37\times 10^4\times$ ($4.14\ \mathrm{dex}$) excess indicating a distinct Galactic shelf above $F\gtrsim 10^5\ \mathrm{Jy\,ms}$, bounded from above by GReX ($<2.29\times 10^{-2}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ at $5\times 10^4\ \mathrm{Jy\,ms}$, $136\times$ above the extrapolated extragalactic prediction $1.68\times 10^{-4}$). Within the detection-constrained fluence range, external predictions match Parkes SUPERB ($2.00\times 10^3$ predicted vs $1.7^{+1.5}_{-0.9}\times 10^3\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ observed at $2.0\ \mathrm{Jy\,ms}$) and sit near the lower edge of the LOFAR+R3 90% CI $[3, 450]\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ at $150\ \mathrm{MHz}$, $50\ \mathrm{Jy\,ms}$ ($2.94$ under `Jain+26`, $1.48$ under `McGregor+26`, $2.53$ under `SBI`).

## Claim

improvement of the published record

## Which open part

PC-004025 asks for the selection-corrected cumulative all-sky FRB rate $R(>F)$ **counting individual bursts including repeat detections from the same source**, its logarithmic slope $d\ln R(>F)/d\ln F$ and variation with fluence, and an explicit spectral comparison across radio bands. As of December 2026, four specific parts remained open in the published record:

1. **No repeat-burst-inclusive CHIME Catalog 2 all-sky rate $R(>F)$:** CHIME/FRB Catalog 2 (arXiv:2601.09399, §4.2) explicitly deferred inferring $R(>F)$; McGregor et al. (2026, arXiv:2606.26334) released the 4D selection function and extended scattering characterization to $\tau_{600}<30\ \mathrm{ms}$ without computing $R(>F)$; and Jain et al. (2026, arXiv:2611.28334) fit a unique-source volumetric rate $\Phi_0$ (excluding subsequent repeat bursts) without projecting $R(>F)$ or $\alpha_{\rm eff}(F)$. Moreover, an undocumented missing $4\pi$ factor in the Shin et al. (2023) volume-element implementation prevented direct projection of published $\Phi_0$ values into $R(>F)$.
2. **Quantification of repeat-burst inclusion and morphology selection bias:** Previous anchor rates (CHIME Cat 1 Erratum, Baseband Cat 1, Apertif ALERT, Jain+26) excluded subsequent repeat bursts, leaving both the selection-corrected multiplier $M_{\rm rep}^{\rm sel}(F)$ and the repeat-induced raw S/N slope steepening $\Delta\alpha_{\rm rep}$ unquantified in Catalog 2.
3. **Fluence-dependent slope $\alpha_{\rm eff}(F)$ and leave-one-out leverage diagnostics across the detection-constrained range $0.0146\text{–}52.2\ \mathrm{Jy\,ms}$:** Prior cross-survey syntheses did not combine the 2023–2026 survey updates (Parkes HTRU-HiLAT 2024, Apertif ALERT 2025, MeerTRAP 2023, GReX 2025, CHIME Cat 2 2026) in a marginal Poisson-lognormal likelihood with self-consistent ASKAP beam-slope coupling and full leave-one-out leverage auditing (identifying the single-survey dependencies on FAST CRAFTS, CHIME Cat 1+2, and ASKAP Fly's Eye).
4. **Explicit cross-band spectral and scattering transfer:** Prior rate comparisons (CHIME Cat 1 Fig. 25, Jankowski et al. 2023) assumed a flat spectrum ($\alpha_{\rm sp}=0$), neglected scattering-cutoff transfer $f_{\rm sc}(\nu,\tau_{\max})$ across $145\ \mathrm{MHz}\text{–}1.4\ \mathrm{GHz}$, and did not test finite-bandwidth broadband vs narrowband band-averaged fluence dilution.

What remains open even after this work is clearly identified: (i) an injection-calibrated fluence completeness measurement below $0.1\ \mathrm{Jy\,ms}$ independent of FAST CRAFTS to establish whether the sub-$\mathrm{Jy\,ms}$ flattening is cosmological/energetic or instrumental; (ii) bright-end blind detections above ASKAP Fly's Eye's $52.2\ \mathrm{Jy\,ms}$ completeness threshold (spanning $\sim 10^2\text{–}10^5\ \mathrm{Jy\,ms}$, where GReX currently provides only a $>100\times$ non-constraining upper limit) to break the single-survey ASKAP leverage on $\alpha_{\rm hi}$; (iii) independent sub-GHz survey calibrations (and resolution of the UTMOST $843\ \mathrm{MHz}$ rate deficit) so cross-band spectral inference no longer rests solely on the CHIME $600\ \mathrm{MHz}$ anchor; (iv) full raw CHIME Catalog 2 injection-weighted absolute exposure calibration (rather than scattering/repeat transfer from the Catalog 1 Erratum); (v) a complete accounting of the ultra-wide burst domain ($16\ \mathrm{ms}<w<5\ \mathrm{s}$) probed by CHIME/Slow (Mate et al. 2026, arXiv:2602.12793); and (vi) tighter constraints on hyperactive-repeater cosmic variance and low-frequency scattering scaling ($\tau\propto\nu^{-\beta}$).

## Derivation

### 1. Cosmological Projection and the $4\pi$ Volume-Element Discrepancy

In a flat $\Lambda$CDM cosmology (Planck 2018: $H_0=67.4\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m=0.315$, $\Omega_\Lambda=0.685$), the comoving distance is $\chi(z) = (c/H_0)\int_0^z [\Omega_m(1+z')^3+\Omega_\Lambda]^{-1/2}\,dz'$, the luminosity distance is $D_L(z) = (1+z)\chi(z)$, and the **all-sky** differential comoving volume element is
$$\frac{dV}{dz} = 4\pi \chi(z)^2 \frac{d\chi}{dz}.$$
For a Schechter isotropic-equivalent energy distribution $P(E) \propto (E/E_{\rm char})^\gamma \exp(-E/E_{\rm char})$ normalized above $E_{\rm pivot}=10^{39}\ \mathrm{erg}$ (with rest-frame bandwidth $\Delta\nu=1\ \mathrm{GHz}$) and comoving rate density $\Phi(z) = \Phi_0 (1+z)^{-1} [\mathrm{SFR}(z)/\mathrm{SFR}(0)]^{n_{\rm sfr}}$ (Madau & Dickinson 2014), the cumulative observer-frame all-sky rate above fluence $F$ is
$$R(>F) = \frac{1}{365.25} \int_0^{z_{\max}} dz\, \frac{dV}{dz}\, \Phi(z)\, \frac{\Gamma\big(\gamma+1,\, \max[E_{\rm th}(F,z), E_{\min}]/E_{\rm char}\big)}{\Gamma(\gamma+1,\, E_{\rm pivot}/E_{\rm char})},$$
where $E_{\rm th}(F,z) = 4\pi D_L(z)^2 (1+z)^{-(2+\alpha_{\rm sp})} \Delta\nu\, F$ in the spectral-index convention (or $k$-exponent $2$ with $\Phi(z)\propto (1+z)^{\alpha'}$ in the rate-index convention), and $\Gamma(a,x)=\int_x^\infty t^{a-1}e^{-t}\,dt$ is evaluated for $a=\gamma+1<0$ via upward recurrence for $x<1.5$ and modified Lentz continued fraction for $x\ge 1.5$ (verified to max relative error $4.70\times 10^{-15}$ against adaptive quadrature across $x\in[10^{-4},50]$).

In Shin et al. (2023, arXiv:2207.14316, Appendix A and `kaitshin/CHIMEFRB-Cat1-Energy-Dist-Distrs/debias/model_objects.py` lines 756–770), the volume element is defined without $4\pi$ as $R(z)=\chi(z)^2 (d\chi/dz)\Phi(z)$, while the survey weight multiplies by the dimensionless sky fraction $f_{\rm sky}=0.0277$ (not solid angle $\Omega=4\pi f_{\rm sky}$). Matching the observed count $N_{\rm obs} = \Delta t\, f_{\rm sky} \int R(z)\,dz$ therefore forces $\Phi_0^{\rm pub} = 4\pi \Phi_0^{\rm true}$. In contrast, Gupta et al. (2025, arXiv:2501.09810, §3, Eqs. 11–12) explicitly includes $dV = 4\pi d_{\rm com}^2 (c/H(z))\,dz$. Dividing Shin et al. (2023), Jain et al. (2026), and Lei et al. (2026) $\Phi_0^{\rm pub}$ by $4\pi$ immediately reconciles their projected $600\ \mathrm{MHz}$ rates with the direct Catalog 1 Erratum and Catalog 2 measurements.

### 2. Repeat-Burst Multiplier, 4D Selection Efficiency, and Exposure-Baseline Matching

From the official CHIME/FRB Catalog 2 table (`chimefrbcat2.csv`, 5,045 sub-burst rows = 4,539 unique bursts), selecting primary sub-bursts (`sub_num == 0`) with `excluded_flag = sidelobe_flag = citizen_science_flag = 0`, $\mathrm{DM}\ge 100\ \mathrm{pc\,cm}^{-3}$, and $\tau_{600} = \tau_{400}(400/600)^4 < 30\ \mathrm{ms}$ (using unresolved width upper limits when $\tau_{400}$ is unmeasured) yields 3,209 bursts at $\mathrm{S/N}\ge 10$ and 2,489 bursts at $\mathrm{S/N}\ge 12$ ($N_{\rm uniq}=2099$, $N_{\rm rep,sub}=390$, $N_{\rm rep,all}=463$ across 73 repeaters).

Because repeat bursts have larger widths and narrower spectra than non-repeaters, their average pipeline detection probability differs from unique-source first bursts. Evaluating McGregor et al. (2026)'s 70-parameter order-4 polynomial logistic selection function $S(F, \tau_{1\,\mathrm{GHz}}, w, \mathrm{DM})$ (with $\tau_{1\,\mathrm{GHz}} = \tau_{600}\times 0.6^4$) over the empirical burst populations gives the relative selection efficiency
$$\mathcal{E}_{\rm rep}(F) \equiv \frac{\langle S(F,\tau_{1\,\mathrm{GHz}},w,\mathrm{DM})\rangle_{\rm rep,sub}}{\langle S(F,\tau_{1\,\mathrm{GHz}},w,\mathrm{DM})\rangle_{\rm uniq}}, \qquad M_{\rm rep}^{\rm sel}(F) = 1 + \frac{N_{\rm rep,sub}/N_{\rm uniq}}{\mathcal{E}_{\rm rep}(F)}.$$

A subtle baseline effect must be controlled when converting a unique-source rate $R_{\rm uniq}(T)$ measured over dwell baseline $T$ into an all-burst rate $R_{\rm all}$: for a power-law repetition-rate density $dN_{\rm src}/dR \propto R^{R_\gamma}$ on $[R_{\min}, R_{\max}]$ (Hoffmann et al. 2026, arXiv:2609.27282: $R_\gamma=-2.20$, $\log_{10}R_{\min}=-4.23$), the unique-source detection count saturates as $\int (1-e^{-RT})\,R^{R_\gamma}\,dR$, whereas the all-burst count grows linearly as $T\int R\cdot R^{R_\gamma}\,dR$. Thus $R_{\rm all} = M_{\rm rep}(T)\,R_{\rm uniq}(T)$ requires evaluating $M_{\rm rep}$ at the **same** dwell baseline $T$ as the unique-source anchor ($T=1\ \mathrm{yr}$ for the Catalog 1 Erratum). Evaluating $M_{\rm rep}(1\,\mathrm{yr})$ across all 5 independent 1-year slices of Catalog 2 yields $[1.0607, 1.0796, 1.1391, 1.0777, 1.5000]$, with mean $1.1714\pm 0.0832$ (median $1.0796$; Year-1 Catalog 1 overlap $1.0627$) and 4D-selection-corrected $M_{\rm rep}^{\rm sel}(1\,\mathrm{yr}, 5\ \mathrm{Jy\,ms}) = 1.1974$ (Year-1 alone: $1.0560$). For short-dwell surveys ($T_{\rm dwell}\sim 0.05\ \mathrm{d}$, e.g., Apertif ALERT's 3–12 h field visits), the Hoffmann et al. model gives $M_{\rm rep}(0.05\ \mathrm{d})\approx 1.001\text{–}1.006$ (we adopt a conservative $1.04$ factor for Apertif's one-off-only rate, verified insensitive in the jackknife).

For the internal Catalog 2 raw observed S/N slope on $\mathrm{S/N}\in[s_{\min}, s_{\max}]=[12, 200]$, we maximize the truncated Pareto log-likelihood for cumulative distribution $N(>s)\propto s^\alpha$ ($\alpha<0$, $k=-\alpha$):
$$\ln \mathcal{L}(k) = n\ln k - n\ln\!\left(1 - (s_{\max}/s_{\min})^{-k}\right) - (k+1)\sum_{i=1}^n \ln(s_i/s_{\min}),$$
obtaining Fisher-information standard errors $\sigma_\alpha = [-\partial^2\ln\mathcal{L}/\partial\alpha^2]^{-1/2}$. We note explicitly that this evaluates raw pipeline S/N in Catalog 2 rather than an injection-deconvolved fluence distribution; hence its comparison between unique sources and repeat-inclusive all bursts characterizes a separate Catalog 2 repeater-addition effect rather than Catalog 1's unique-source deconvolved fluence slope.

### 3. Scattering-Domain Completeness Transfer

Assuming standard Kolmogorov/thin-screen scaling $\tau(\nu) = \tau_{600}(\nu/600\ \mathrm{MHz})^{-4}$, a survey sensitive up to maximum pulse broadening $\tau_{\max}(\nu)$ at frequency $\nu$ probes the intrinsic scattering fraction $f_{\rm sc}(\nu,\tau_{\max}) = P\big(\tau_{600} < \tau_{\max}(\nu)\,(\nu/600\ \mathrm{MHz})^4\big)$. We evaluate four 2026 CHIME Catalog 2 models:
1. **Jain+26 lognormal+UL** (fiducial, incorporating unresolved upper limits): $\eta_\tau=4.86\ \mathrm{ms}$, $\zeta_\tau=2.03$ at $600\ \mathrm{MHz}$.
2. **McGregor+26 lognormal** (measured-$\tau$ sample): $\mu_\tau=7.49\ \mathrm{ms}$, $\sigma_\tau=1.79$.
3. **McGregor+26 4D-SBI piecewise tail** ($\tau_{\rm piv}=7.64\ \mathrm{ms}$, $\theta=1.81$, power-law tail $p(\ln\tau)\propto (\tau/\tau_{\rm piv})^\kappa$ with $\kappa=-0.036$, truncated at $\tau_{\rm cap}=300\ \mathrm{ms}$ or $1000\ \mathrm{ms}$).
4. **No scattering transfer** ($f_{\rm sc}\equiv 1$, diagnostic baseline).

For the Catalog 1 anchor ($\tau_{600}<10\ \mathrm{ms}$), transferring to $\tau_{600}<30\ \mathrm{ms}$ multiplies by $f_{\rm sc}(30)/f_{\rm sc}(10) = 1.276$ (`Jain+26`) to $1.384$ (`McGregor+26`; $1.421$ under SBI), and transferring to all-$\tau$ divides by $f_{\rm sc}(10) = 0.639$ (`Jain+26`) to $0.564$ (`McGregor+26`). At $1.4\ \mathrm{GHz}$ ($\tau_{1.4}<10\ \mathrm{ms} \Leftrightarrow \tau_{600}<296\ \mathrm{ms}$), $f_{\rm sc}\approx 0.98$, whereas at $600\ \mathrm{MHz}$ ($\tau_{600}<10\ \mathrm{ms}$) $f_{\rm sc}=0.639$ and at $350\ \mathrm{MHz}$ ($\tau_{350}<20\ \mathrm{ms}$) $f_{\rm sc}=0.357$. Ignoring this factor artificially suppresses low-frequency rates relative to L-band and shifts the CHIME-anchored cross-band spectral index toward $\alpha_{\rm sp}\approx 0$.

### 4. Explicit Band-Averaged Spectral Transfer Models

To compare surveys at center frequency $\nu_c$ and receiver bandwidth $B$ (fractional bandwidth $r=B/\nu_c$) against the reference band $(\nu_{\rm ref}, B_{\rm ref})=(1350, 330)\ \mathrm{MHz}$ in terms of band-averaged fluence $F = B^{-1}\int_{\nu_c-B/2}^{\nu_c+B/2} F_\nu\,d\nu$, we evaluate four explicit spectral models:

- **`M0_flat` (baseline):** $F_{\rm eq} = F$, $R_{\rm pred} = R_{\rm ref}(>F)\, f_{\rm sc}(\nu_c,\tau_{\max})$.
- **`M1_BB` (broadband power-law spectrum $F_\nu \propto \nu^{\alpha_{\rm sp}}$):** Averaging $F_\nu$ over $[\nu_c(1-r/2), \nu_c(1+r/2)]$ gives $F = F_{\nu_c}\, C_{\rm band}(\alpha_{\rm sp}, r)$, where
  $$C_{\rm band}(\alpha_{\rm sp}, r) = \frac{(1+r/2)^{\alpha_{\rm sp}+1} - (1-r/2)^{\alpha_{\rm sp}+1}}{r(\alpha_{\rm sp}+1)} \quad (\text{or } r^{-1}\ln[(1+r/2)/(1-r/2)] \text{ at }\alpha_{\rm sp}=-1).$$
  The equivalent reference-band fluence is therefore $F_{\rm eq} = F\,(\nu_c/\nu_{\rm ref})^{-\alpha_{\rm sp}}\,C_{\rm band}(\alpha_{\rm sp}, r_{\rm ref})/C_{\rm band}(\alpha_{\rm sp}, r)$, and $R_{\rm pred}(>F;\nu_c,B) = R_{\rm ref}(>F_{\rm eq})\,f_{\rm sc}(\nu_c,\tau_{\max})$.
- **`M2_NB` (pure narrowband Gaussian bursts):** Bursts centered at $\nu_0$ with occurrence $dn/d\ln\nu_0 \propto \nu_0^{\alpha'}$ and fractional FWHM $\eta \equiv \Delta\nu_{\rm FWHM}/\nu_0 = 0.223$ ($\sigma_\nu = \eta\nu_0/2.3548$) contribute band-averaged fluence $F = F_{\rm peak}\,(\sqrt{2\pi}\sigma_\nu/B)\,\phi_{\rm ov}(\nu_0;\nu_c,B,\eta)$, where $\phi_{\rm ov}$ is the Gaussian fraction inside $[\nu_c-B/2, \nu_c+B/2]$. Integrating over $\ln\nu_0$ for local cumulative slope $\alpha_F<0$ yields
  $$\frac{R_{\rm NB}(>F;\nu_c,B)}{R_{\rm NB}(>F;\nu_{\rm ref},B_{\rm ref})} = \frac{\int d\ln\nu_0\,(\nu_0/\nu_{\rm ref})^{\alpha'}\,\big[(\sqrt{2\pi}\sigma_\nu/B)\,\phi_{\rm ov}\big]^{-\alpha_F}}{\int d\ln\nu_0\,(\nu_0/\nu_{\rm ref})^{\alpha'}\,\big[(\sqrt{2\pi}\sigma_\nu/B_{\rm ref})\,\phi_{\rm ov,ref}\big]^{-\alpha_F}}.$$
  In the small-$\eta$ limit, this reduces to the analytic dilution law $(\nu_c/\nu_{\rm ref})^{\alpha'-\alpha_F-1}\,(B/B_{\rm ref})^{1+\alpha_F}\, C_{\rm band}(\alpha'-\alpha_F-1, r)/C_{\rm band}(\alpha'-\alpha_F-1, r_{\rm ref})$, meaning wider receiver bands *dilute* band-averaged fluences of narrowband bursts and lower $R(>F)$ for $\alpha_F<-1$.
- **`M3_MIX` (hybrid population):** $85\%$ broadband (`M1_BB`) plus $15\%$ narrowband (`M2_NB`, $\eta=0.223$, $\alpha'=0.7\alpha_{\rm sp}$).

### 5. Joint Marginal Poisson-Lognormal Likelihood, Profile Bands, and Leverage Auditing

For each counting survey $i$ with $N_i$ detections (including the $N_i=0$ Poisson likelihood terms for LOFAR ARTEMIS and GReX), effective sky-time exposure $E_i = N_i/R_{{\rm obs},i}$ (or $2.9957/R_{{\rm UL},95\%}$ for $N_i=0$), and lognormal calibration/beam systematic uncertainty $\sigma_{{\rm sys},i}\in[0.22,0.35]$, we marginalize the systematic multiplier $e^s$ ($s\sim\mathcal{N}(-\tfrac{1}{2}\sigma_{\rm sys}^2,\sigma_{\rm sys}^2)$ so $\mathbb{E}[e^s]=1$) using 11-point Gauss-Hermite quadrature:
$$\ln\mathcal{L}_i = \ln \int_{-\infty}^{\infty} \frac{(\lambda_i e^s)^{N_i} e^{-\lambda_i e^s}}{N_i!}\, \mathcal{N}(s\mid -\tfrac{1}{2}\sigma_{{\rm sys},i}^2, \sigma_{{\rm sys},i}^2)\,ds, \qquad \lambda_i = \frac{R_{{\rm pred},i}\,E_i}{m_i},$$
where $m_i=1.04$ for Apertif ALERT (converting one-offs to all-bursts) and $m_i=1$ otherwise. For ASKAP CRAFT Fly's Eye (James et al. 2019, arXiv:1810.04356, Table 1), $(F_{\rm eff}(\alpha_{\rm loc}), E_{\rm eff}(\alpha_{\rm loc}))$ is interpolated self-consistently at the model's local slope around $50\ \mathrm{Jy\,ms}$ at every likelihood evaluation. For CHIME Cat 1+2, we use the injection-deconvolved lognormal likelihood at $F=5\ \mathrm{Jy\,ms}$, $\tau_{600}<10\ \mathrm{ms}$ ($R_{\rm obs}=525\times 1.1974=628.6\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$, $\sigma_{\ln}=0.268$ combining statistical, Catalog 1 systematic, and $M_{\rm rep}$ cosmic variance) while explicitly multiplying $R_{\rm pred}$ by $f_{\rm sc}(600\ \mathrm{MHz}, 10\ \mathrm{ms})$ to avoid circularity. Parkes SUPERB is excluded from the primary 12-survey fit to avoid overlap with Parkes HTRU-HiLAT and is tested both as an external check and in a 13-survey sensitivity run.

We test four fluence shapes: Euclidean (`euclid`, $\alpha\equiv -1.5$), single power law (`pl`), smoothly broken power law (`sbpl`, smoothness $\Delta=0.35$, physical monotonicity $\alpha_{\rm hi}\le\alpha_{\rm lo}\le 0$):
$$R_{\rm ref}(>F) = R_b \left[\frac{1}{2}\left(\left(\frac{F}{F_b}\right)^{-\alpha_{\rm lo}/\Delta} + \left(\frac{F}{F_b}\right)^{-\alpha_{\rm hi}/\Delta}\right)\right]^{-\Delta},$$
and physical cosmological Schechter + SFR evolution (`cosmo_schechter`, both free-$\gamma$ and fixed literature shapes with free $n_{\rm sfr}$ and $E_{\min}$). Confidence intervals (68% at $\Delta(-2\ln\mathcal{L})=1.00$; 95% at $\Delta(-2\ln\mathcal{L})=3.8415$) for every parameter and for $R_{\rm all}(>F^*)$ at each fiducial fluence $F^*$ are obtained by profile likelihood, solving analytically for $\log_{10}R_b$ at fixed $R_{\rm all}(>F^*)$ and optimizing over all remaining nuisance parameters. To separate genuine multi-survey constraints from single-survey leverage, we compute the complete 15-variant leave-one-survey-out and systematics jackknife suite, plus dedicated profile-likelihood checks for `Drop FAST_CRAFTS`, `Drop CHIME_Cat12` (across all four scattering models and with/without UTMOST), `Drop ASKAP_FE` (including steep-tail boundary probing), and `Drop Parkes_HTRU24`.

## Verification

All calculations are independently reproduced by the standalone script `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; single-threaded BLAS enforced via `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`; zero network calls; zero external file reads). It embeds verbatim: (i) the 70 `beta_est` coefficients of McGregor et al. (2026)'s official 4D selection function (`IRLS_output_fluence-scattering_time-width-dm_order4_snr12_sl5.0.npz`, verified bit-for-bit against the official GitHub repository to max abs diff `0.0`), (ii) the zlib+base64-compressed clean CHIME Catalog 2 table (3,209 bursts, $\mathrm{S/N}\ge 10$, $\mathrm{DM}\ge 100$, $\tau_{600}<30\ \mathrm{ms}$, extracted from `chimefrbcat2.csv`, SHA-256 `5108ada779d279a2547d9f9e73ae25bfdd40d8496d6ba7255ec29c6629057a48`), and (iii) the complete 13-survey + ASKAP Table 1 + external-check compilation.

Executed standalone from `/tmp` (`python3 -u verify.py`), it completes in **28.2 s** with exit code `0` and verifies every claim via automated assertions:
- **Section 1 (Special-function & $4\pi$ audit):** `upper_inc_gamma(-0.41, x)` vs `scipy.integrate.quad` (`max rel err = 4.70e-15 < 1e-12`); raw vs $4\pi$-corrected $600\ \mathrm{MHz}$ projections for Shin+23, Jain+26 Base & Rate, Lei+26, and Gupta+25.
- **Section 2 (CHIME Cat 2 repeaters, 4D selection & raw S/N Pareto MLE):** Clean counts ($2489/2099/390$), bootstrap CIs, hyperactive-repeater exclusions, repeater DM/S/N concentration ($344/390 = 88.2\%$ at $\mathrm{DM}<500$), 4D $\mathcal{E}_{\rm rep}(F)$ and $M_{\rm rep}^{\rm sel}(F)$, 5 independent 1-yr baseline slices, Hoffmann+26 dwell-time scaling, and raw observed S/N truncated Pareto slopes (unique, all-burst, and excluding top-2 repeaters).
- **Section 3 (Scattering completeness & two-path $600\ \mathrm{MHz}$ rate):** `Jain+26`, `McGregor+26`, and `SBI` scattering fractions $f_{\rm sc}(\nu,\tau_{\max})$ and two-path reconciliation.
- **Section 4 (13-model likelihood matrix, detection-constrained fluence range & profile bands):** Narrowband dilution limit vs analytic formulas ($<0.7\%$), all 13 models (`-2lnL`, `AICc`, `BIC`), likelihood-ratio tests, per-survey residuals, detection-constrained fluence span ($0.0146\text{–}52.23\ \mathrm{Jy\,ms}$, $3.55\ \mathrm{dex}$; $0.0141\text{–}51.73\ \mathrm{Jy\,ms}$ at $1.35\ \mathrm{GHz}$, $3.56\ \mathrm{dex}$), non-detection UL ratios (GReX $136.2\times$, LOFAR ARTEMIS $336.6\times$), scattering-model profile CIs on $\alpha_{\rm sp}$, all 5 SBPL parameter CIs, and 15 fluence anchor points labeled `[DETECTION]`, `[DIRECT 600MHz]`/`[BAND TRANSFER]`, or `[EXTRAPOLATION]`.
- **Section 5 (Cosmological Schechter+$E_{\min}$, 15-variant jackknife & high-leverage profile audit):** Fixed-shape cosmological fits with nested $E_{\min}\ge 0$ optimality, full 15-variant jackknife table, and dedicated profile-likelihood diagnostics for `Drop FAST_CRAFTS`, `Drop CHIME_Cat12` (all 4 scattering models + `Drop CHIME+UTMOST`), `Drop ASKAP_FE` (including steep-tail prior-wall check), and `Drop Parkes_HTRU24`.
- **Section 6 (External consistency checks):** Parkes SUPERB, LOFAR+R3 across scattering models, GReX extrapolation bound, and STARE2 $1.37\times 10^4\times$ Galactic excess.

Verbatim output of `python3 -u verify.py` (run standalone from `/tmp`):

```text
==============================================================================
SECTION 1: UPPER INCOMPLETE GAMMA & 4*pi VOLUME-ELEMENT AUDIT
==============================================================================
  upper_inc_gamma(-0.41, x) vs quad across [1e-4, 50]: max rel err = 4.70e-15 (<1e-12 OK)
  All-sky unique-source R(>5 Jy ms) at 600 MHz [sky^-1 d^-1]:
    Shin+23  (2207.14316, tau<10ms): raw Phi0=7.3e4  ->  7534.1 | /4pi (Phi0=5.81e3) -> 599.5 (vs Cat1 Erratum 525)
    Jain+26  Base (2611.28334, <30): raw Phi0=1.15e5 ->  5650.0 | /4pi (Phi0=9.14e3) -> 449.6
    Jain+26  Rate (2611.28334, <30): raw Phi0=9.55e4 -> 12544.7 | /4pi (Phi0=7.60e3) -> 998.3
    Lei+26   (2612.16024, S23 fw)  : raw Phi0=1.26e5 ->  3337.0 | /4pi (Phi0=1.00e4) -> 265.6
    Gupta+25 (2501.09810, incl 4pi): raw Phi0=5.4e4  ->   469.3 (pub 552 +47/-52; already includes 4*pi)

==============================================================================
SECTION 2: CHIME CATALOG 2 REPEATER MULTIPLIER, 4D SELECTION & S/N SLOPE
==============================================================================
  Cat 2 clean (SNR>=12, DM>=100, tau600<30ms): N_all=2489, N_uniq=2099, N_rep_sub=390, N_rep_all=463 (73 repeaters)
  Raw M_rep = 1.1858 | source bootstrap 68% CI [1.1058, 1.2635], 95% CI [1.0700, 1.3654]
  Hyperactive sensitivity: FRB20220912A=148 bursts, FRB20180916B=63 bursts -> excl R117: 1.1158, excl top 2: 1.0863
  Morphology medians: width non-rep=0.53 ms vs rep=2.25 ms (4.24x); BW non-rep=296.8 MHz vs rep=134.1 MHz
  Repeater DM/SNR concentration: 344/390 (88.2%) subsequent bursts at DM<500 | med DM uniq=553.9 vs rep_sub=265.7 | med SNR uniq=19.80 vs rep_sub=16.22

  4D Selection Efficiency Ratio E_rep(F) = <S_rep_sub>/<S_uniq> (McGregor+26 official model):
    F=  2.0 Jy ms: <S_uniq>=0.03794, <S_rep_sub>=0.02907, E_rep=0.7663 -> M_rep_sel=1.2425
    F=  3.0 Jy ms: <S_uniq>=0.10771, <S_rep_sub>=0.08771, E_rep=0.8144 -> M_rep_sel=1.2282
    F=  5.0 Jy ms: <S_uniq>=0.23380, <S_rep_sub>=0.20304, E_rep=0.8685 -> M_rep_sel=1.2139
    F= 10.0 Jy ms: <S_uniq>=0.39146, <S_rep_sub>=0.36288, E_rep=0.9270 -> M_rep_sel=1.2004
    F= 20.0 Jy ms: <S_uniq>=0.50100, <S_rep_sub>=0.48868, E_rep=0.9754 -> M_rep_sel=1.1905
    F= 50.0 Jy ms: <S_uniq>=0.61231, <S_rep_sub>=0.62445, E_rep=1.0198 -> M_rep_sel=1.1822
    F=100.0 Jy ms: <S_uniq>=0.70566, <S_rep_sub>=0.72809, E_rep=1.0318 -> M_rep_sel=1.1801

  Exposure-baseline reconciliation:
    Cat 1 subset (T=1.0 yr): N_all=305, N_uniq=287, raw M_rep=1.0627, 4D-sel(5 Jy ms)=1.0560
    5 independent 1-yr Cat 2 slices: [1.0607, 1.0796, 1.1391, 1.0777, 1.5]
    1-yr mean = 1.1714 +- 0.0832 (median 1.0796) -> 4D-sel(5 Jy ms) = 1.1974
  Analytic M_rep(T_dwell) from Hoffmann+26 (arXiv:2609.27282, R_gamma=-2.20, logRmin=-4.23):
    R_max= 1.0/d -> T=0.05d:1.001 | T=1.00d:1.018 | T=4.85d:1.064 | T=10.00d:1.101
    R_max= 3.0/d -> T=0.05d:1.002 | T=1.00d:1.035 | T=4.85d:1.095 | T=10.00d:1.135
    R_max=10.0/d -> T=0.05d:1.006 | T=1.00d:1.058 | T=4.85d:1.123 | T=10.00d:1.166

  S/N-dependent repeat fraction & truncated Pareto MLE (SNR in [12, 200], DM>=100, tau600<30ms):
    SNR>=10.0: N_all=3209, N_uniq=2631, M_rep=1.2197
    SNR>=12.0: N_all=2489, N_uniq=2099, M_rep=1.1858
    SNR>=15.0: N_all=1794, N_uniq=1574, M_rep=1.1398
    SNR>=20.0: N_all=1156, N_uniq=1061, M_rep=1.0895
    SNR>=30.0: N_all= 583, N_uniq= 565, M_rep=1.0319
    SNR>=40.0: N_all= 343, N_uniq= 339, M_rep=1.0118
    SNR>=60.0: N_all= 151, N_uniq= 151, M_rep=1.0000
    Truncated Pareto MLE [12, 200] (raw observed S/N in Cat 2; distinct from Cat 1 deconvolved unique-source fluence):
      Unique sources (N=2099): alpha_SNR = -1.431 +- 0.037 | DM<500: -1.232 +- 0.053 | DM>=500: -1.600 +- 0.052 (4.9 sigma split)
      All bursts     (N=2489): alpha_SNR = -1.560 +- 0.036 | DM<500: -1.503 +- 0.050 | DM>=500: -1.619 +- 0.052 (1.6 sigma split)
      Excl top-2 rep (N=2278): alpha_SNR = -1.489 +- 0.037 | DM<500: -1.345 +- 0.052 | DM>=500: -1.619 +- 0.052 (3.7 sigma split)
      Repeat-burst steepening Delta_alpha_rep = -0.129

==============================================================================
SECTION 3: SCATTERING COMPLETENESS f_sc(nu, tau_max) & TWO-PATH 600 MHz RATE
==============================================================================
  Jain+26 Lognorm+UL (4.86ms, 2.03)  : f(<10)=0.639, f(<30)=0.815 (30/10=1.276), f_1.4G=0.979, f_350M=0.357, f_150M=0.057
  McGregor+26 Lognorm (7.49ms, 1.79) : f(<10)=0.564, f(<30)=0.781 (30/10=1.384), f_1.4G=0.980, f_350M=0.256, f_150M=0.021
  McGregor+26 SBI tail (cap 300ms)   : f(<10)=0.444, f(<30)=0.631 (30/10=1.421), f_1.4G=0.998, f_350M=0.203, f_150M=0.017
  McGregor+26 SBI tail (cap 1000ms)  : f(<10)=0.376, f(<30)=0.535 (30/10=1.421), f_1.4G=0.845, f_350M=0.172, f_150M=0.014

  Two-Path Reconciliation at 600 MHz (F > 5 Jy ms) [sky^-1 d^-1]:
    Path (b) Direct transfer (unique, tau<30ms):     670 - 727 | all-tau: 822 - 931
    Path (b) ALL-BURST (5-yr 1-yr M_rep=1.197): tau<30ms 802 - 870 | all-tau: 984 - 1114
    Path (b) ALL-BURST (Yr-1 M_rep=1.056):      tau<30ms 707 - 767
    Path (a) 4pi-corr Jain+26 (all-burst, tau<30ms): Base=546, Rate=1212 (all-tau Base=670)

==============================================================================
SECTION 4: MULTI-BAND JOINT POISSON-LOGNORMAL SYNTHESIS (145 MHz - 1.4 GHz)
==============================================================================
  CHIME Cat 1+2 anchor (600 MHz, F>5 Jy ms, tau<10ms): R_all_obs = 628.6 sky^-1 d^-1, sigma_ln = 0.268
  Narrowband dilution check:
    Small-r limit (B=40 vs 10 MHz, eta=0.0005):  num=0.5034, analytic 4^(-0.5)=0.5000
    Finite-r band (B=400 vs 100 MHz, eta=0.005): num=0.5103, analytic small-eta=0.5069

  Model comparison matrix (12 independent surveys, Jain+26 scattering):
  Model                          | k  | -2lnL   | AICc    | BIC     | Best-fit parameters
  ------------------------------------------------------------------------------------------------
  M0_flat + euclid               |  1 |   97.67 |  100.07 |  100.15 | [2.627]
  M0_flat + pl                   |  2 |   75.88 |   81.21 |   80.85 | [2.695, -1.242]
  M0_flat + sbpl                 |  4 |   50.33 |   64.04 |   60.27 | [4.742, -0.615, -0.213, -1.592]
  M1_BB + euclid                 |  2 |   88.78 |   94.12 |   93.75 | [2.497, -0.723]
  M1_BB + pl                     |  3 |   70.93 |   79.93 |   78.38 | [2.598, -1.255, -0.647]
  M1_BB + sbpl                   |  5 |   46.97 |   66.97 |   59.39 | [4.802, -0.696, -0.170, -1.605, -0.423]
  M2_NB + euclid                 |  2 |   91.86 |   97.20 |   96.83 | [2.498, -1.347]
  M2_NB + pl                     |  3 |   73.00 |   82.00 |   80.45 | [2.600, -1.246, -0.934]
  M2_NB + sbpl                   |  5 |   51.78 |   71.78 |   64.21 | [4.850, -0.754, -0.078, -1.572, -0.974]
  M3_MIX + euclid                |  2 |   88.91 |   94.24 |   93.88 | [2.496, -0.795]
  M3_MIX + pl                    |  3 |   71.13 |   80.13 |   78.58 | [2.597, -1.255, -0.704]
  M3_MIX + sbpl                  |  5 |   47.40 |   67.40 |   59.82 | [4.808, -0.701, -0.161, -1.605, -0.484]
  M1_BB + cosmo_schechter        |  4 |   49.81 |   63.53 |   59.75 | [4.508, -0.500, 39.915, -0.222]

  Key likelihood-ratio tests:
    M1_BB+pl vs M1_BB+euclid:  Delta(-2lnL) = 17.85 (1 dof, p = 2.38e-05)
    M1_BB+sbpl vs M1_BB+pl:    Delta(-2lnL) = 23.96 (2 dof, p = 6.27e-06, 4.5 sigma), Delta_BIC = -18.99
    M2_NB+sbpl vs M1_BB+sbpl:  Delta(-2lnL) = +4.82 (broadband preferred over pure narrowband)
    UTMOST (843 MHz, B=31.25 MHz, obs=98): M1_BB+sbpl pred=284 vs M2_NB+sbpl pred=379 sky^-1 d^-1

  Per-survey fit table (M1_BB + SBPL, Jain+26 scattering):
  Survey          | nu    | F_lim    | F_1350   | f_sc  | N   | lam_p   | R_obs     | R_pred    | -2lnL_i
  LOFAR_ARTEMIS   |   145 |      310 |    120.8 | 0.031 |   0 |    0.01 | <      29 |    0.0862 |    0.02
  GBNCC           |   350 |      2.1 |    1.186 | 0.434 |   1 |    0.60 |   3.4e+03 |  2.04e+03 |    2.30
  CHIME_Cat12     |   600 |        5 |    3.512 | 0.639 | 265 |  221.02 |       629 |       524 |   -0.34
  UTMOST          |   843 |        8 |    6.565 | 0.945 |   6 |   17.40 |        98 |       284 |    9.73
  FAST_CRAFTS     |  1250 |   0.0146 |  0.01412 | 0.984 |   4 |    4.04 |  1.24e+05 |  1.25e+05 |    3.57
  MeerTRAP_CB     |  1284 |     0.66 |   0.6442 | 0.986 |   6 |    8.98 |   8.2e+03 |  1.23e+04 |    4.72
  MeerTRAP_IBs    |  1284 |     3.44 |    3.358 | 0.986 |   5 |    2.56 |   1.7e+03 |       870 |    5.30
  ASKAP_FE        |  1320 |    52.23 |    51.73 | 0.988 |  19 |   14.61 |      14.1 |      10.8 |    6.17
  Parkes_HTRU24   |  1352 |      0.6 |   0.6003 | 0.989 |  28 |   21.61 |  1.79e+04 |  1.38e+04 |    7.10
  Apertif_ALERT   |  1370 |      4.1 |    4.127 | 0.990 |  20 |   26.28 |       459 |       603 |    6.24
  Arecibo_PALFA   |  1375 |    0.132 |    0.133 | 0.990 |   1 |    1.04 |   7.8e+04 |   8.1e+04 |    2.12
  GReX            |  1400 |    5e+04 | 5.083e+04 | 0.979 |   0 |    0.02 | <  0.0229 |  0.000168 |    0.04

  Detection-constrained fluence range & non-detection upper-limit diagnostics:
    10 detection surveys (N>0): native 0.0146 (FAST_CRAFTS) to 52.23 Jy ms (ASKAP_FE) -> 3.55 dex
    1.35 GHz equivalent range:  0.0141 to 51.73 Jy ms -> 3.56 dex (600 MHz transferred: 0.0201 to 73.63 Jy ms)
    Excluding FAST_CRAFTS (9 det surveys): 0.132 (Arecibo_PALFA) to 52.23 Jy ms -> 2.60 dex
    Non-detection UL LOFAR_ARTEMIS : R_UL/R_pred(SBPL) = 336.6x (lam=0.0089, -2lnL_i=0.02) | PL: 69.4x (lam=0.0431)
    Non-detection UL GReX          : R_UL/R_pred(SBPL) = 136.2x (lam=0.0220, -2lnL_i=0.04) | PL:  6.4x (lam=0.4664)

  Scattering-spectrum degeneracy analysis (profile-likelihood CIs on alpha_sp):
    scat=none     | sbpl: -2lnL= 45.05 | alpha_sp = -0.089 | 68% [-0.310, +0.140] | 95% [-0.516, +0.368]
    scat=none     | pl  : -2lnL= 68.95 | alpha_sp = -0.174 | 68% [-0.437, +0.102] | 95% [-0.676, +0.378]
    scat=jain     | sbpl: -2lnL= 46.97 | alpha_sp = -0.423 | 68% [-0.649, -0.194] | 95% [-0.866, +0.030]
    scat=jain     | pl  : -2lnL= 70.93 | alpha_sp = -0.647 | 68% [-0.929, -0.362] | 95% [-1.192, -0.079]
    scat=mcgregor | sbpl: -2lnL= 47.75 | alpha_sp = -0.516 | 68% [-0.742, -0.287] | 95% [-0.962, -0.064]
    scat=mcgregor | pl  : -2lnL= 71.89 | alpha_sp = -0.769 | 68% [-1.053, -0.484] | 95% [-1.320, -0.201]
    scat=sbi      | sbpl: -2lnL= 47.68 | alpha_sp = -0.746 | 68% [-0.972, -0.520] | 95% [-1.194, -0.300]
    scat=sbi      | pl  : -2lnL= 71.54 | alpha_sp = -1.062 | 68% [-1.342, -0.779] | 95% [-1.606, -0.505]

  Profile-likelihood 68% & 95% CIs for all 5 SBPL parameters (M1_BB, Jain+26 scattering):
    log10_Rb   = +4.802 | 68% [+4.133, +5.207] | 95% [+3.704, +5.437]
    log10_Fb   = -0.696 | 68% [-0.996, -0.229] | 95% [-1.201, +0.085]
    alpha_lo   = -0.170 | 68% [-0.601, -0.000] | 95% [-0.825, -0.000]
    alpha_hi   = -1.605 | 68% [-1.710, -1.502] | 95% [-1.868, -1.408]
    alpha_sp   = -0.423 | 68% [-0.649, -0.194] | 95% [-0.866, +0.030]
    F_b [Jyms] = 0.201 | 68% [0.101, 0.590] | 95% [0.063, 1.216]

  Profile-likelihood confidence bands for R_all(>F) [sky^-1 d^-1] & alpha_eff(F):
  --- 1.35 GHz (B = 330 MHz, all-burst, all-tau; detections cover 0.0141-51.7 Jy ms) ---
    F=   0.015 Jy ms [DETECTION    ] | R= 1.26e+05 | 68% [6.89e+04, 2.19e+05] | 95% [3.81e+04,  3.5e+05] | a_eff=-0.17
    F=     0.1 Jy ms [DETECTION    ] | R= 8.93e+04 | 68% [4.19e+04, 1.76e+05] | 95% [2.67e+04, 2.48e+05] | a_eff=-0.25
    F=     0.2 Jy ms [DETECTION    ] | R= 6.38e+04 | 68% [2.98e+04, 9.76e+04] | 95% [1.95e+04, 1.29e+05] | a_eff=-0.88
    F=     0.5 Jy ms [DETECTION    ] | R= 1.86e+04 | 68% [1.41e+04, 2.45e+04] | 95% [1.07e+04, 3.14e+04] | a_eff=-1.57
    F=       1 Jy ms [DETECTION    ] | R= 6.16e+03 | 68% [4.88e+03, 7.81e+03] | 95% [3.88e+03, 1.03e+04] | a_eff=-1.60
    F=       5 Jy ms [DETECTION    ] | R=      466 | 68% [     392,      559] | 95% [     328,      684] | a_eff=-1.61
    F=      50 Jy ms [DETECTION    ] | R=     11.6 | 68% [    8.34,     15.7] | 95% [    6.15,     20.9] | a_eff=-1.61
    F=    1000 Jy ms [EXTRAPOLATION] | R=   0.0942 | 68% [   0.051,     0.17] | 95% [  0.0258,     0.29] | a_eff=-1.61
    F=   50000 Jy ms [EXTRAPOLATION] | R= 0.000177 | 68% [6.38e-05, 0.000462] | 95% [1.77e-05,  0.00114] | a_eff=-1.61
  --- 600 MHz (B = 400 MHz, all-burst, all-tau and tau600<30ms; direct CHIME at 5 Jy ms, L-band transfer 0.020-73.6 Jy ms) ---
    F=   0.1 Jy ms [BAND TRANSFER] | all-tau R= 9.63e+04 [4.77e+04, 1.96e+05] | tau<30ms R=7.85e+04 [3.89e+04, 1.6e+05] | a_eff=-0.19
    F=   0.5 Jy ms [BAND TRANSFER] | all-tau R=  3.2e+04 [2.01e+04, 4.52e+04] | tau<30ms R=2.61e+04 [1.64e+04, 3.68e+04] | a_eff=-1.47
    F=     1 Jy ms [BAND TRANSFER] | all-tau R= 1.08e+04 [8.07e+03, 1.46e+04] | tau<30ms R=8.84e+03 [6.58e+03, 1.19e+04] | a_eff=-1.60
    F=     5 Jy ms [DIRECT 600MHz] | all-tau R=      821 [     643, 1.05e+03] | tau<30ms R=     669 [    524,     853] | a_eff=-1.61
    F=    50 Jy ms [BAND TRANSFER] | all-tau R=     20.4 [    14.5,     28.5] | tau<30ms R=    16.6 [   11.8,    23.2] | a_eff=-1.61
    F=  1000 Jy ms [EXTRAPOLATION] | all-tau R=    0.166 [  0.0906,    0.299] | tau<30ms R=   0.135 [ 0.0739,   0.244] | a_eff=-1.61

==============================================================================
SECTION 5: COSMOLOGICAL SCHECHTER+E_min & LEAVE-ONE-OUT JACKKNIFE SUITE
==============================================================================
  Physical cosmological Schechter + SFR^n + E_min fits (4 free params):
    Jain+26    (g=-1.41, lEc=41.30): -2lnL=62.47 (Emin=0: 62.47) | logPhi0=3.14, n_sfr=1.67, logEmin=35.36, a_sp=-0.446
    Arcus+24   (g=-1.82, lEc=41.80): -2lnL=60.66 (Emin=0: 60.91) | logPhi0=2.73, n_sfr=2.49, logEmin=38.82, a_sp=-0.231
    Lei+26     (g=-1.84, lEc=41.83): -2lnL=60.40 (Emin=0: 60.81) | logPhi0=2.60, n_sfr=2.67, logEmin=38.87, a_sp=-0.213
    Gupta+25   (g=-1.94, lEc=42.45): -2lnL=65.95 (Emin=0: 66.39) | logPhi0=1.53, n_sfr=4.00, logEmin=38.99, a_sp=-0.542

  Leave-one-survey-out jackknife & systematic sensitivity suite (M1_BB, Jain+26 scattering):
  Variant                        | d2lnL  | p_break   | F_b   | a_lo  | a_hi  | a_sp(SB) | a_sp(PL)
  Full 12 independent surveys    |  23.96 |  6.27e-06 | 0.201 | -0.17 | -1.61 |   -0.423 |   -0.647
  Drop FAST_CRAFTS               |   0.41 |  8.14e-01 | 0.195 | -0.00 | -1.61 |   -0.423 |   -0.442
  Drop Parkes_HTRU24             |  10.88 |  4.34e-03 | 0.116 | -0.05 | -1.50 |   -0.571 |   -1.007
  Drop Arecibo_PALFA             |  23.54 |  7.72e-06 | 0.151 | -0.00 | -1.60 |   -0.423 |   -0.662
  Drop MeerTRAP_CB               |  23.80 |  6.78e-06 | 0.227 | -0.17 | -1.64 |   -0.385 |   -0.683
  Drop UTMOST                    |  23.12 |  9.53e-06 | 0.197 | -0.17 | -1.57 |   -0.523 |   -0.784
  Drop CHIME_Cat12               |  22.02 |  1.65e-05 | 0.202 | -0.17 | -1.59 |   +0.328 |   +0.711
  Drop ASKAP_FE                  |  25.08 |  3.58e-06 | 0.321 | -0.26 | -1.90 |   -0.623 |   -0.460
  Drop Apertif_ALERT             |  24.79 |  4.15e-06 | 0.225 | -0.19 | -1.61 |   -0.337 |   -0.639
  Drop GReX                      |  23.01 |  1.01e-05 | 0.200 | -0.17 | -1.60 |   -0.422 |   -0.628
  Drop LOFAR_ARTEMIS             |  23.89 |  6.49e-06 | 0.201 | -0.17 | -1.60 |   -0.424 |   -0.656
  Add Parkes_SUPERB (13 surv)    |  24.36 |  5.13e-06 | 0.195 | -0.17 | -1.60 |   -0.438 |   -0.607
  Drop MeerTRAP (CB+IBs)         |  22.14 |  1.56e-05 | 0.210 | -0.17 | -1.63 |   -0.428 |   -0.747
  MeerTRAP eta_p=1.0             |  19.06 |  7.28e-05 | 0.148 | -0.12 | -1.54 |   -0.523 |   -0.730
  Inflated sys error (sig=0.50)  |  13.26 |  1.32e-03 | 0.194 | -0.19 | -1.60 |   -0.532 |   -0.604

  High-leverage survey sensitivity & profile-likelihood diagnostics:
    Drop FAST (jain     ): break vanishes d2lnL=0.41 (p=0.814); single-PL alpha=-1.582 68%[-1.679,-1.487]
    Drop CHIME (none    ): SBPL a_sp=+0.479 68%[-0.020,+1.063] 95%[-0.416,+1.698] | PL a_sp=+0.868 68%[+0.194,+1.643]
    Drop CHIME (jain    ): SBPL a_sp=+0.328 68%[-0.213,+0.940] 95%[-0.672,+1.589] | PL a_sp=+0.711 68%[-0.035,+1.518]
    Drop CHIME (mcgregor): SBPL a_sp=+0.300 68%[-0.252,+0.918] 95%[-0.724,+1.572] | PL a_sp=+0.690 68%[-0.067,+1.502]
    Drop CHIME (sbi     ): SBPL a_sp=+0.078 68%[-0.466,+0.690] 95%[-0.931,+1.336] | PL a_sp=+0.400 68%[-0.352,+1.209]
    Drop CHIME+UTMOST   : SBPL a_sp=-0.656, a_hi=-1.567 (confirming UTMOST 843 MHz drives positive flip without CHIME)
    Drop ASKAP (jain    ): std fit a_hi=-1.899 (-2lnL=38.23, F_b=0.321, a_sp=-0.623; outside full 68% [-1.710,-1.502] & 95% [-1.868,-1.408])
                           steep-tail check (no det >8 Jy ms): 68% upper bound -1.702; lower side runs to prior wall a_hi=-2.500 (F_b=1.30, -2lnL=35.85)
    Drop Parkes_HTRU24  : SBPL a_hi=-1.500 68%[-1.637,-1.380] | F_b=0.116 | a_sp=-0.571

==============================================================================
SECTION 6: EXTERNAL CONSISTENCY CHECKS (LOFAR+R3, SUPERB, GReX, STARE2)
==============================================================================
  LOFAR+R3 (150 MHz, 50 Jy ms)          : pred =      2.94 sky^-1 d^-1 (a_eff=-1.61) | obs 90% CI [3, 450] (2012.08348)
  Parkes SUPERB (1352 MHz, 2.0 Jy ms)   : pred =     2e+03 sky^-1 d^-1 (a_eff=-1.61) | obs 1700 +1500/-900 (1711.08110)
  GReX (1400 MHz, 5.0e4 Jy ms, extrap)  : pred =  0.000168 sky^-1 d^-1 (a_eff=-1.61) | obs < 2.29e-2 95% UL (2504.18680; 136x above model)
  STARE2 (1405 MHz, 1.5e6 Jy ms, Gal)   : pred =  7.14e-07 sky^-1 d^-1 (a_eff=-1.61) | obs 9.81e-3 +9.42e-3/-5.56e-3 (2005.10828)
  STARE2 Galactic excess factor over extragalactic continuation: 1.37e+04 (4.14 dex)
  LOFAR+R3 (150 MHz, 50 Jy ms) under mcgregor scattering: pred = 1.48 sky^-1 d^-1 (obs 90% CI [3, 450])
  LOFAR+R3 (150 MHz, 50 Jy ms) under sbi      scattering: pred = 2.53 sky^-1 d^-1 (obs 90% CI [3, 450])

==============================================================================
ALL VERIFICATION CHECKS PASSED! Runtime: 28.2 s
==============================================================================
```

## Sources

All 28 primary papers and 3 public data/code repositories listed below were directly downloaded and opened from primary arXiv LaTeX/PDF releases or official public repositories during this analysis:

1. **Cordes, J. M. & Chatterjee, S. (2019)**, *Fast Radio Bursts: An Extragalactic Enigma*, Annu. Rev. Astron. Astrophys. 57, 417 — <https://arxiv.org/abs/1906.05878> (arXiv:1906.05878; DOI: 10.48550/arXiv.1906.05878)
2. **CHIME/FRB Collaboration (2021; Erratum 2023)**, *The First CHIME/FRB Fast Radio Burst Catalog*, Astrophys. J. Suppl. 257, 59 — <https://arxiv.org/abs/2106.04352> (arXiv:2106.04352; DOI: 10.48550/arXiv.2106.04352)
3. **CHIME/FRB Collaboration (2026)**, *The Second CHIME/FRB Catalog of Fast Radio Bursts*, Astrophys. J. Suppl. 283, 34 — <https://arxiv.org/abs/2601.09399> (arXiv:2601.09399; DOI: 10.48550/arXiv.2601.09399); official catalog release `chimefrbcat2.csv` (2025-12-31): <https://assets.chime-frb.ca/catalogs/catalog2/releases/20251231/data/chimefrbcat2.csv>
4. **McGregor, K. et al. (2026)**, *Debiasing the Observed Fast Radio Burst Population with the CHIME/FRB Selection Function* — <https://arxiv.org/abs/2606.26334> (arXiv:2606.26334; DOI: 10.48550/arXiv.2606.26334); official 4D selection repository: <https://github.com/CHIMEFRB/chimefrb-selection>
5. **Jain, N. et al. (2026)**, *The FRB Population Revisited: Rate, Energy, Evolution, and Host-DM Constraints from the Second CHIME/FRB Catalog* — <https://arxiv.org/abs/2611.28334> (arXiv:2611.28334; DOI: 10.48550/arXiv.2611.28334)
6. **Shin, K. et al. (2023)**, *Inferring the Energy and Distance Distributions of Fast Radio Bursts using the First CHIME/FRB Catalog*, Astrophys. J. 944, 105 — <https://arxiv.org/abs/2207.14316> (arXiv:2207.14316; DOI: 10.48550/arXiv.2207.14316); official pipeline repository: <https://github.com/kaitshin/CHIMEFRB-Cat1-Energy-Dist-Distrs>
7. **Lei, Q.-Z., Deng, C.-M. & Lü, H.-J. (2026)**, *Constraints on the Intrinsic Energy Distribution, Cosmic Evolution, and Milky Way Halo Dispersion Measure of Fast Radio Bursts* — <https://arxiv.org/abs/2612.16024> (arXiv:2612.16024; DOI: 10.48550/arXiv.2612.16024)
8. **Gupta, O. et al. (2025)**, *The Cosmic Evolution of Fast Radio Bursts Inferred from the CHIME/FRB Baseband Catalog 1*, Astrophys. J. 986, 100 — <https://arxiv.org/abs/2501.09810> (arXiv:2501.09810; DOI: 10.48550/arXiv.2501.09810)
9. **CHIME/FRB Collaboration (2024)**, *Updating the first CHIME/FRB catalog of fast radio bursts with baseband data*, Astrophys. J. 969, 145 — <https://arxiv.org/abs/2311.00111> (arXiv:2311.00111; DOI: 10.48550/arXiv.2311.00111)
10. **Mate, S. et al. (2026)**, *CHIME/Slow overview and pilot survey: A new backend to search for second-duration radio transients with the CHIME telescope* — <https://arxiv.org/abs/2602.12793> (arXiv:2602.12793; DOI: 10.48550/arXiv.2602.12793)
11. **Cook, A. M. et al. (2026)**, *Discovery of 30 Repeating Fast Radio Burst Sources and Uniform Population Statistics of 80 Repeating Sources from CHIME/FRB* — <https://arxiv.org/abs/2605.08410> (arXiv:2605.08410; DOI: 10.48550/arXiv.2605.08410)
12. **Hoffmann, J. L. et al. (2026)**, *A multi-telescope fit to the FRB population, allowing for FRB repetition* — <https://arxiv.org/abs/2609.27282> (arXiv:2609.27282; DOI: 10.48550/arXiv.2609.27282)
13. **Hoffmann, J. et al. (2025)**, *Modelling DSA, FAST and CRAFT surveys in a z-DM analysis and constraining a minimum FRB energy* — <https://arxiv.org/abs/2408.04878> (arXiv:2408.04878; DOI: 10.48550/arXiv.2408.04878)
14. **Arcus, W. R. et al. (2025)**, *The Fast Radio Burst Population Energy Distribution*, Publ. Astron. Soc. Aust. 42, e003 — <https://arxiv.org/abs/2408.09351> (arXiv:2408.09351; DOI: 10.48550/arXiv.2408.09351)
15. **James, C. W. et al. (2022)**, *The z-DM distribution of fast radio bursts*, MNRAS 509, 4775 — <https://arxiv.org/abs/2101.08005> (arXiv:2101.08005; DOI: 10.48550/arXiv.2101.08005)
16. **Karastergiou, A. et al. (2015)**, *Limits on Fast Radio Bursts at 145 MHz with ARTEMIS, a real-time software backend*, MNRAS 452, 1254 — <https://arxiv.org/abs/1506.03370> (arXiv:1506.03370; DOI: 10.48550/arXiv.1506.03370)
17. **Pastor-Marazuela, I. et al. (2021)**, *Chromatic periodic activity down to 120 MHz in a Fast Radio Burst*, Nature 596, 505 — <https://arxiv.org/abs/2012.08348> (arXiv:2012.08348; DOI: 10.48550/arXiv.2012.08348)
18. **Parent, E. et al. (2020)**, *First Discovery of a Fast Radio Burst at 350 MHz by the GBNCC Survey*, Astrophys. J. 904, 92 — <https://arxiv.org/abs/2008.04217> (arXiv:2008.04217; DOI: 10.48550/arXiv.2008.04217)
19. **Farah, W. et al. (2019)**, *Five new real-time detections of Fast Radio Bursts with UTMOST*, MNRAS 488, 2989 — <https://arxiv.org/abs/1905.02293> (arXiv:1905.02293; DOI: 10.48550/arXiv.1905.02293)
20. **Niu, C.-H. et al. (2021)**, *CRAFTS for Fast Radio Bursts: Extending the dispersion-fluence relation with new FRBs detected by FAST*, Astrophys. J. Lett. 909, L8 — <https://arxiv.org/abs/2102.10546> (arXiv:2102.10546; DOI: 10.48550/arXiv.2102.10546)
21. **Jankowski, F. et al. (2023)**, *A sample of Fast Radio Bursts discovered and localised with MeerTRAP at the MeerKAT telescope*, MNRAS 524, 4275 — <https://arxiv.org/abs/2302.10107> (arXiv:2302.10107; DOI: 10.5281/zenodo.6047539)
22. **James, C. W. et al. (2019)**, *The Performance and Calibration of the CRAFT Fly's Eye Fast Radio Burst Survey*, Publ. Astron. Soc. Aust. 36, e009 — <https://arxiv.org/abs/1810.04356> (arXiv:1810.04356; DOI: 10.48550/arXiv.1810.04356)
23. **Bhandari, S. et al. (2018)**, *The SUrvey for Pulsars and Extragalactic Radio Bursts II: New FRB discoveries and their follow-up*, MNRAS 475, 1427 — <https://arxiv.org/abs/1711.08110> (arXiv:1711.08110; DOI: 10.48550/arXiv.1711.08110)
24. **Trudu, M. et al. (2024)**, *Eighteen new fast radio bursts in the High Time Resolution Universe survey*, Astron. Astrophys. 690, A204 — <https://arxiv.org/abs/2408.14384> (arXiv:2408.14384; DOI: 10.48550/arXiv.2408.14384)
25. **Pastor-Marazuela, I. et al. (2025)**, *Comprehensive analysis of the Apertif Fast Radio Burst sample: similarities with young, energetic neutron stars*, Astron. Astrophys. 693, A279 — <https://arxiv.org/abs/2406.00482> (arXiv:2406.00482; DOI: 10.48550/arXiv.2406.00482)
26. **Patel, C. et al. (2018)**, *PALFA Single-Pulse Pipeline: New Pulsars, Rotating Radio Transients and a Candidate Fast Radio Burst*, Astrophys. J. 869, 181 — <https://arxiv.org/abs/1808.03710> (arXiv:1808.03710; DOI: 10.48550/arXiv.1808.03710)
27. **Shila, K. A. et al. (2025)**, *GReX: An Instrument Overview and New Upper Limits on the Galactic FRB Population*, Publ. Astron. Soc. Pac. 137 (7) — <https://arxiv.org/abs/2504.18680> (arXiv:2504.18680; DOI: 10.48550/arXiv.2504.18680)
28. **Bochenek, C. D. et al. (2020)**, *A fast radio burst associated with a Galactic magnetar*, Nature 587, 59 — <https://arxiv.org/abs/2005.10828> (arXiv:2005.10828; DOI: 10.48550/arXiv.2005.10828)

## Comparison with known results

- **Prior Physics Commons submissions:** A query of the `OpenRSI-Foundation/physics-commons` GitHub Issues API for `"PC-4025"` and `"PC-004025"` returns only Issue `#14946` (the initial submission of this analysis; zero competing submissions). This revision directly addresses all three review points on `#14946` by correcting the Catalog 1 low-DM discussion, restating the detection-constrained fluence range and marking bright-end extrapolations, and explicitly presenting and qualifying the CHIME and ASKAP leave-one-survey-out sensitivities.
- **CHIME/FRB Catalog 1 (arXiv:2106.04352 + 2023 Erratum) and Baseband Catalog 1 (Gupta et al. 2025, arXiv:2501.09810):** Both published unique-source rates at $600\ \mathrm{MHz}$, $F>5\ \mathrm{Jy\,ms}$, $\tau_{600}<10\ \mathrm{ms}$ ($525\pm 30^{+140}_{-130}$ and $552^{+47}_{-52}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$). We extend this anchor to the Catalog 2 scattering domain ($\tau_{600}<30\ \mathrm{ms}$ and all-$\tau$) and to the repeat-burst-inclusive rate required by PC-004025 ($802\text{–}870\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ for $\tau_{600}<30\ \mathrm{ms}$ and $984\text{–}1114\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ all-$\tau$ via direct transfer; $669\ [524, 853]$ and $821\ [643, 1050]\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ from the 12-survey joint fit). Importantly, Catalog 1 (`arXiv:2106.04352`, §4) explicitly excluded all subsequent bursts from repeaters—retaining only the first burst of each repeater ($N=265$ unique sources)—so repeat bursts **cannot** explain Catalog 1's low-DM vs high-DM deconvolved fluence flattening ($\alpha=-0.95\pm 0.15^{+0.06}_{-0.09}$ for $100<\mathrm{DM}<500$ vs $-1.76\pm 0.15^{+0.06}_{-0.09}$ for $\mathrm{DM}>500\ \mathrm{pc\,cm}^{-3}$, $3.8\sigma$). As Catalog 1 (§5–6.3) demonstrates, that unique-source flattening arises physically from distance-dependent sampling of the shallower low-energy vs steeper high-energy regimes of the FRB energy function ($P(F,\mathrm{DM})\propto \mathrm{DM}^4 n_E(C\,\mathrm{DM}^2 F)$), together with injection deconvolution of the shallower low-DM $P(\mathrm{S/N}\mid F,\mathrm{DM})$ mapping induced by wideband RFI clipping of bright low-DM bursts (and Jain et al. 2026, arXiv:2611.28334, §4.1–4.2 likewise find a persistent bright, low-DM unique-source excess in Catalog 2). As a **separate effect** on the raw observed Catalog 2 S/N distribution ($\mathrm{S/N}\in[12,200]$), unique sources show a $4.9\sigma$ DM split ($-1.232\pm 0.053$ vs $-1.600\pm 0.052$, overall $-1.431\pm 0.037$), whereas adding Catalog 2's 390 subsequent repeat bursts—88.2% of which occur at $\mathrm{DM}<500\ \mathrm{pc\,cm}^{-3}$ (consistent with Cook et al. 2026's observational bias toward detecting repeaters at lower DM) with lower median S/N ($16.22$ vs $19.80$)—steepens the observed all-burst low-DM S/N slope to $-1.503\pm 0.050$ (overall $-1.560\pm 0.036$, $\Delta\alpha_{\rm rep}=-0.129$; reducing the raw observed DM split to $1.6\sigma$, or $3.7\sigma$ if the two hyperactive repeaters FRB 20220912A and FRB 20180916B are excluded).
- **Shin et al. (2023, arXiv:2207.14316), Jain et al. (2026, arXiv:2611.28334), and Lei et al. (2026, arXiv:2612.16024):** These volumetric analyses reported $\Phi_0(>10^{39}\ \mathrm{erg}) \sim (0.7\text{–}1.3)\times 10^5\ \mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ without projecting $R(>F)$. Our identification of the missing $4\pi$ factor in `differential_volume_element(z)` revises their true all-sky densities downward by $4\pi$ to $(5.8\text{–}10.0)\times 10^3\ \mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$, explaining why shallow-$\gamma$ ($\approx -1.3$ to $-1.4$) fits require an order-of-magnitude lower $\Phi_0(>10^{39}\ \mathrm{erg})$ than steep-$\gamma$ ($\approx -1.94$ to $-2.09$) fits (Gupta et al. 2025: $5.4\times 10^4$; James et al. 2022: $\sim 3\times 10^4$) to match the same observed sky rate, and bringing Jain et al.'s projections into $1\sigma$ agreement with direct Catalog 2 transfer.
- **Jankowski et al. (2023, arXiv:2302.10107) and CHIME Cat 1 Fig. 25:** Earlier cross-survey rate comparisons assumed $\alpha_{\rm sp}=0$, neglected scattering transfer, and (in Jankowski et al.) used the pre-Erratum CHIME rate ($820\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$). In our full 12-survey fit, ignoring scattering produces a flat $\alpha_{\rm sp}=-0.089\ [-0.310,+0.140]_{68\%}$, whereas including 2026 Catalog 2 scattering pulls $\alpha_{\rm sp}$ to $-0.423\ [-0.649,-0.194]_{68\%}$ (`Jain+26`), $-0.516\ [-0.742,-0.287]_{68\%}$ (`McGregor+26`), and $-0.746\ [-0.972,-0.520]_{68\%}$ (`SBI`, or $-1.062$ under PL), moving cross-band rate scaling toward internal CHIME $k$-correction estimates ($\alpha_{\rm sp}=-1.0^{+0.5}_{-0.6}$ in Jain+26). However, our leave-one-out sensitivity analysis shows that this negative cross-band spectral index relies critically on CHIME: omitting CHIME flips $\alpha_{\rm sp}$ positive ($+0.33$ SBPL, $+0.71$ PL under `Jain+26`, with 68% CI $[-0.213, +0.940]$; positive across all four scattering models) because UTMOST ($843\ \mathrm{MHz}$) sits below L-band expectations. Independent sub-GHz calibrations are therefore still required to establish the cross-band spectral index robustly without CHIME.
- **Arcus et al. (2025, arXiv:2408.09351), Hoffmann et al. (2025, arXiv:2408.04878; 2026, arXiv:2609.27282), and James et al. (2022, arXiv:2101.08005):** Over the upper portion of our detection-constrained range ($0.5\text{–}52.2\ \mathrm{Jy\,ms}$), our full-sample slope $\alpha_{\rm hi}=-1.605\ [-1.710,-1.502]_{68\%}$ aligns with the near-Euclidean/mildly-steep regime seen in ASKAP/Parkes and cosmological Schechter models, **provided ASKAP Fly's Eye is included**: dropping ASKAP steepens the fitted slope to $-1.90$ (outside both the 68% and 95% full-fit intervals, with an unbounded steep tail down to $-2.50$ because no detections remain above $8.0\ \mathrm{Jy\,ms}$), whereas dropping Parkes HTRU-HiLAT flattens it to $-1.50$. Below $F_b\approx 0.20\ \mathrm{Jy\,ms}$, fixed-shape cosmological Schechter models (`Arcus+24` $\gamma=-1.82$, `Lei+26` $\gamma=-1.84$) fit the 12-survey rates best with strong evolution ($n_{\rm sfr}\approx 2.5\text{–}2.7$) and $\log_{10}(E_{\min}/\mathrm{erg})\approx 38.8\text{–}38.9$ (consistent within $1\sigma$ of Hoffmann et al. 2025's $\log_{10}E_{\min}=39.47^{+0.54}_{-1.28}$), though our leave-one-out jackknife demonstrates that FAST CRAFTS alone drives the statistical significance of the sub-$\mathrm{Jy\,ms}$ turnover relative to a single power law ($\alpha=-1.582\ [-1.679,-1.487]_{68\%}$ across $0.132\text{–}52.2\ \mathrm{Jy\,ms}$ when FAST CRAFTS is omitted).
- **Mate et al. (2026, CHIME/Slow, arXiv:2602.12793), Shila et al. (2025, GReX, arXiv:2504.18680), and Bochenek et al. (2020, STARE2, arXiv:2005.10828):** Our rate applies to standard millisecond-duration searches ($\lesssim 16\text{–}32\ \mathrm{ms}$); CHIME/Slow indicates a potentially substantial additional ultra-wide population ($16\ \mathrm{ms}<w<5\ \mathrm{s}$, $[184,4556]\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$ at 95% CR). Above the $52.2\ \mathrm{Jy\,ms}$ detection boundary, GReX's $5\times 10^4\ \mathrm{Jy\,ms}$ non-detection upper limit ($<2.29\times 10^{-2}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$) lies $136\times$ above our extragalactic extrapolation ($1.68\times 10^{-4}\ \mathrm{sky}^{-1}\,\mathrm{d}^{-1}$) and does not constrain the bright-end slope; at $F>1.5\times 10^6\ \mathrm{Jy\,ms}$, STARE2's Galactic magnetar rate exceeds our extragalactic extrapolation by $1.37\times 10^4\times$, showing that the extragalactic continuation cannot describe the local Galactic shelf above $F\gtrsim 10^5\ \mathrm{Jy\,ms}$.
