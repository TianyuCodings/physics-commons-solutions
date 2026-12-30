# [PC-334] Solution: Systematic-qualified Th-229:CaF2 lifetime re-analysis and theoretical 19F spin-bath/ZEFOZ linewidth model estimates

## Result

For $^{229}$Th:CaF$_2$, we report a **systematic-qualified re-analysis** of 2024-2026 lifetime data (Part 1) and **theoretical model estimates** of $^{19}$F spin-bath, Th-Th, and phonon broadening, transverse quenching, and a Site 2 3D ZEFOZ point (Part 2). **All linewidths, $T_2$, and QPN figures are model estimates; the non-Markovian $^{19}$F spin-bath problem is NOT resolved, and direct measurements of $B_{\rm rad}$, quenching, homogeneous linewidth, and $T_{1Q}$ remain open.**

1. **Lifetime & $B_{\rm rad}$ re-analysis (Part 1)**:
   - **Bulk lifetime (6 expts)**: $\tau_{\rm CaF_2}=629.90\pm 0.56_{\rm stat}$ s (PDG $\pm 0.80$ s; adopted $630.0\pm 3.0$ s sys-inclusive) $\Rightarrow \Gamma_{\rm rad}/2\pi=0.2526$ mHz ($T_2^{\max}=1260$ s).
   - **Sites 3+4 shortening withdrawn**: In `2509.00041` Table 5, X2 (45% eff., 1.0 cps bg, 3600 vs 5400 s) holds 92.3% weight ($+4.07\sigma_{\rm stat}\to +2.70/+1.91\sigma$ w/ 3/5 s sys); C13 (>94% eff.) gives $+0.76\sigma_{\rm stat}$.
   - **Site & conc. bounds (stat-only vs sys)**: Paired S1-S2 $|\Delta\Gamma|\le 13.25$ $\mu$s$^{-1}$ (0.84%, **stat-only**; PDG 14.81; pooled 11.57, **stat-only**, 35.9% X2 leakage) $\to$ **14.95-32.41 $\mu$s$^{-1}$ (0.94-2.04%)** (1-5 s sys). Crystal-level $|d\Gamma/dn_{\rm Th}|\le 1.50$ $\mu$s$^{-1}/(10^{18}$ cm$^{-3})$ (**stat-only**; 1.96 `2610.04205`) $\to$ **2.40-6.70** (3.16-8.74) w/ 1.5-5 s X2 sys (§1.1-1.2).
   - **Common-mode $B_{\rm rad}$ (90% CL vs $T_{1/2}^{\rm vac}=1400^{+600}_{-300}$ s)**: $\ge 0.55$ Bay ($\ge 0.52$ asym, $\ge 0.73$ prof-lik) for $n^3$; $\ge 0.53$ ($\pm 15\%$ EB); $\ge 0.47$ (E1 empty).

2. **Spin-Hamiltonian & $^{19}$F / ED / phonon estimates (Part 2)**:
   - **EFG-intrinsic Site 2** (`2409.11590`, `2606.11048`): $B_0\parallel\hat{y}_{\rm EFG}$ quenches $|v_{\rm eff}|$ to 0.0550 $\mu_N$ ($b$, 0.5 T), 0.0169 ($c$), 0.0410 ($a$, $\hat{x}$); **3D ZEFOZ Line $e$** at 0.3979 T $\hat{x}_{\rm EFG}$ ($[0.052,0.743]$ T $\pm 1\sigma$; partner below $r_{\rm crit}=0.9891$; ~0.615 T at 4 K).
   - **Proxy $^{19}$F estimates** (all sym. frames; $[0.848,1.253]\times$): **Monomer (`2607.12202`, 6f)** $B_0=0$ $b$ **660-741 Hz**, $b(\hat{y})$ **2.81-9.45 Hz**, $c(\hat{y})$ **0.26-0.89 Hz**, ZEFOZ **0.64-1.07 mHz**, Th-Th 0 Hz; **Dimer D$_{211}$ (`2612.12630`, 4f)** $B_0=0$ $b$ **848-849 Hz**, $b(\hat{y})$ **6.42-8.59 Hz**, $c(\hat{y})$ **0.60-0.81 Hz**, ZEFOZ **0.69-1.20 mHz** (iso 15.56 mHz), [211] Th-Th 1.85-4.55 $\to$ 0.081-0.168 Hz ($\hat{y}$) $\to 0$. $71.52^\circ\to 90^\circ$: +4.3% ($B_0=0$), +34.8%/-16.2% (finite $B_0$).
   - **ED, phonons & model $T_2$/QPN ($N_{\rm eff}=10^{12}$)**: $N=10$ interstitial ED (2048x2048, $M_z$-block) shows kurtosis 3.2-4.1, faster decay & zero-modes (~20-35% uncertainty). $1-\frac{1}{32}C_2T^4$ echo; CW CPMG infeasible ($\ge 3.04\times 10^6$ W/cm$^2$); SOD $9.76\times 10^{-8}$ Hz (293 K); $T_{1Q}$ 13.3 [5-32] Hz (195 K) $\to 0.94$ mHz (20 K); Site-1 hopping <872 Hz (<70.8 K). Model $T_2$: 0.375-0.482 ms ($B_0=0$) $\to$ 14.0-19.8 ms (195 K) $\to$ 33.7-113 ms ($\le 20$ K) $\to$ 219-355 s (4 K ZEFOZ, $\sigma_y^{\rm QPN}=0.98$-$1.24\times 10^{-23}$).

## Claim

partial result

## Which open part

PC-000334 asks to directly measure (1) radiative branching and weak nonradiative/quenching rates, and (2) the intrinsic homogeneous linewidth and coherence limit of $^{229}$Th:CaF$_2$.

- **Re-analysis & theoretical model estimates here**:
  1. Six-experiment bulk lifetime combination, common-mode $B_{\rm rad}$ bounds with local-field/EB checks, and crystal-by-crystal systematic-qualified site/concentration bounds from `2509.00041` Table 5 (explicitly separating **statistical-only** from systematic-inclusive bounds; pooled Sites 3+4 shortening **withdrawn**).
  2. Structural-proxy second-cumulant $^{19}$F **model estimates** across all symmetry-allowed EFG frames for Monomer (`2607.12202`) and Dimer D$_{211}$ (`2612.12630`), plus $N=8,10$ ED benchmarks exposing single-$\tau_f$ breakdown.
  3. EFG-intrinsic Site 2 transverse quenching and 3D ZEFOZ point on Line $e$, plus Th-Th, phonon (SOD, Raman, $T_{1Q}$), and Site-1 hopping estimates.
- **NOT resolved here (remains open)**:
  - **The non-Markovian $^{19}$F spin-bath problem is NOT resolved**: full-lattice widths remain second-cumulant estimates (~20-35% lineshape/heterogeneity uncertainty beyond geometry brackets).
  - **All direct measurements asked by PC-000334 remain open**: sub-% $B_{\rm rad}$, quenching, matched-eff. lifetimes, direct homogeneous linewidth, $T_{1Q}(T)$, and Site 2 structure/EFG axes.

## Derivation

### 1. Radiative Branching Ratio and Qualified Lifetime Comparisons

Following the first direct observation of $^{229\mathrm{m}}\text{Th}$ VUV radiative decay in fluorides (`2209.10276`), the total excited-state decay rate of $^{229\mathrm{m}}\text{Th}$ in a bulk crystal under irradiation is
$$\Gamma_{\rm obs}(s, n_{\rm Th}, T, \Phi) = \Gamma_{\rm rad}^{\rm med}(s) + \Gamma_{\rm nr}^{\rm dark}(s, n_{\rm Th}, T) + \Gamma_{\rm Q}^{\rm irrad}(s, T, \Phi), \qquad \Gamma_{\rm rad}^{\rm med} = F_{M1}\,\Gamma_{\rm rad}^{\rm vac} = \frac{F_{M1}}{\tau_{\rm vac}},$$
where $s \in \{\text{S1}, \text{S2}, \text{S3}, \text{S4}\}$ labels the microscopic site, $B_{\rm rad} \equiv \Gamma_{\rm rad}^{\rm med}/\Gamma_{\rm obs} \in (0, 1]$, and $F_{M1}$ is the dielectric radiative enhancement factor.

#### 1.1 Crystal-by-Crystal Breakdown of Hiraki et al. (`2509.00041` Table 5) and Withdrawal of the Sites 3+4 Finding
Hiraki et al. (`2509.00041`, Sec. 2 & Appendix D Table 5) report site-resolved unquenched lifetimes with **68% statistical uncertainties only** across three crystals: **C10** ($4\times 10^{14}\,\text{mm}^{-3} = 0.4\times 10^{18}\,\text{cm}^{-3}$, unannealed), **C13** ($8\times 10^{14}\,\text{mm}^{-3} = 0.8\times 10^{18}\,\text{cm}^{-3}$, annealed at $1250^\circ\text{C}$ in $\text{CF}_4$), and **X2** ($5\times 10^{15}\,\text{mm}^{-3} = 5.0\times 10^{18}\,\text{cm}^{-3}$, annealed). Crucial apparatus systematics documented in `2509.00041` Sec. 2 and Appendix D are: (i) VUV signal selection efficiency is **$> 94\%$ in C10 and C13** versus **$45\%$ in X2**; (ii) post-veto background rates are **$0.2\,\text{cps}$ (C10)**, **$0.3\,\text{cps}$ (C13)**, and **$1.0\,\text{cps}$ (X2)**; (iii) acquisition windows are **$5400\,\text{s}$** per set for Sites 1/2 versus **$3600\,\text{s}$** per set for Sites 3/4; (iv) the efficiency correction using a $200\,\text{Hz}$ monitor clock *"shifts the fitted lifetime typically by a few seconds"* (Appendix D); and (v) X2 exhibits lower spectral fit quality, possibly indicating an unresolved fifth site.

Evaluating Table 5 crystal by crystal (`verify.py` Section 1.1):

| Crystal ($n_{\rm Th}$ [$10^{18}\,\text{cm}^{-3}$]; eff.; bg.) | Site 1 ($\text{s}$, stat) | Site 2 ($\text{s}$, stat) | $\Delta\Gamma_{\rm S1-S2}$ [$\mu\text{s}^{-1}$] (stat $z$) | Site 3 / Site 4 ($\text{s}$, stat) | S3+4 pooled vs. crystal S2: $\Delta\tau$ ($\text{s}$), $\Delta\Gamma$ [$\mu\text{s}^{-1}$] (stat; +3s sys; +5s sys) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **X2** ($5.0$; $45\%$; $1.0\,\text{cps}$) | $628.9 \pm 1.4$ | $629.9 \pm 1.1$ | $+2.52 \pm 4.50$ ($+0.56\sigma$) | $619.4 \pm 5.1$ / $619.0 \pm 2.7$ | $619.09 \pm 2.39$: $-10.81 \pm 2.63$, $+27.73 \pm 6.82$ ($+4.07\sigma$; $+2.70\sigma$; $+1.91\sigma$) |
| **C13** ($0.8$; $>94\%$; $0.3\,\text{cps}$) | $626.9 \pm 1.3$ | $633.1 \pm 2.0$ | $+15.62 \pm 5.99$ ($+2.61\sigma$) | $600.2 \pm 20.0$ / $632.0 \pm 9.1$ | $626.55 \pm 8.28$: $-6.55 \pm 8.52$, $+16.52 \pm 21.68$ ($+0.76\sigma$; $+0.72\sigma$; $+0.66\sigma$) |
| **C10** ($0.4$; $>94\%$; $0.2\,\text{cps}$) | $630.4 \pm 1.4$ | $632.6 \pm 2.6$ | $+5.52 \pm 7.39$ ($+0.75\sigma$) | — | — |

Three conclusions follow immediately:
1. **The pooled $4.5\sigma$ Sites 3+4 lifetime shortening claim is withdrawn.** Crystal X2 supplies **$92.3\%$** of the inverse-variance weight of pooled Sites 3+4 ($\tau_{\rm S3+4} = 619.66 \pm 2.29_{\rm stat}\,\text{s}$), while C13 alone differs from its own Site 2 by only $+0.76\sigma_{\rm stat}$ (with $\pm 8.5\,\text{s}$ uncertainty). Even inside X2 alone, adding a $3\text{--}5\,\text{s}$ differential systematic between the bright $5400\,\text{s}$ Site 2 runs and the weak ($3.0\text{--}3.6\%$ signal fraction) $3600\,\text{s}$ Site 3/4 runs reduces the significance from $+4.07\sigma_{\rm stat}$ to $+2.70\sigma$ ($3\,\text{s}$) or $+1.91\sigma$ ($5\,\text{s}$). The apparent $4.5\sigma$ figure arose from combining X2's $+4.07\sigma$ stat-only offset with C13/C10 pulling the pooled Site 2 mean up by $+1.0\,\text{s}$ to $630.88\,\text{s}$.
2. **Site 1 vs. Site 2 differential bounds and crystal-shift leakage.** In the naive across-crystal pooled difference ($\tau_{\rm S1} = 628.64 \pm 0.79_{\rm stat}\,\text{s}$ vs. $\tau_{\rm S2} = 630.88 \pm 0.90_{\rm stat}\,\text{s}$), X2 receives $31.6\%$ of the inverse-variance weight in Site 1 versus $67.5\%$ in Site 2, so **$35.9\%$ of any X2-specific systematic leaks directly into the pooled S1–S2 difference** ($\Delta\Gamma = +5.65 \pm 3.02_{\rm stat}\,\mu\text{s}^{-1}$, stat-only 95% bound $\le 11.57\,\mu\text{s}^{-1}$, $0.73\%$ of $\Gamma_{\rm rad}$). Computing the **within-crystal paired difference** cancels any crystal-wide constant shift $\delta\tau_c$ identically, yielding $\Delta\tau_{\rm S1-S2}^{\rm paired} = -2.74 \pm 1.28_{\rm stat}\,\text{s}$, $\Delta\Gamma_{\rm S1-S2}^{\rm paired} = (+6.92 \pm 3.23_{\rm stat})\,\mu\text{s}^{-1}$ ($+2.14\sigma_{\rm stat}$, $\chi^2/\text{dof} = 3.10/2$, PDG $S = 1.25$), and a stat-only 95% bound of $\le 13.25\,\mu\text{s}^{-1}$ ($0.84\%$; PDG-scaled stat-only $\le 14.81\,\mu\text{s}^{-1}$, $0.93\%$). Residual *site-differential* within-crystal systematics (different S1 vs. S2 signal fractions and initial count rates: $72.6\text{--}73.8\%$ vs. $24.0\text{--}26.4\%$ in C10/C13 and $34.8\%$ vs. $58.6\%$ in X2, `2509.00041` Table 1) do not cancel; propagating $\sigma_{\rm sys}^{\rm diff} = 1, 2, 3, 5\,\text{s}$ in quadrature relaxes the 95% CL upper bound $|\Delta\Gamma| \le |\hat{\Delta}| + 1.96\sigma_{\rm tot}$ to:
   - Paired within-crystal: **$14.95\,\mu\text{s}^{-1}$ ($0.94\%$)** at $1\,\text{s}$, **$18.65\,\mu\text{s}^{-1}$ ($1.18\%$)** at $2\,\text{s}$, **$23.03\,\mu\text{s}^{-1}$ ($1.45\%$)** at $3\,\text{s}$, and **$32.41\,\mu\text{s}^{-1}$ ($2.04\%$)** at $5\,\text{s}$.
   - Across-crystal pooled: $13.36, 17.17, 21.61, 31.06\,\mu\text{s}^{-1}$ ($0.84\%, 1.08\%, 1.36\%, 1.96\%$).
3. **Concentration slope $d\Gamma/dn_{\rm Th}$ and non-cancellation of the X2 efficiency shift.** Because X2 ($5.0 \times 10^{18}\,\text{cm}^{-3}$) operates at $45\%$ selection efficiency versus $> 94\%$ in C10 and C13, the efficiency-correction shift on X2 does **not** cancel in a concentration regression. Pooling Sites 1+2 per crystal first (avoiding double-counting X2's correlated systematic across two sites) gives crystal means $\tau_{\rm X2} = 629.52 \pm 0.86\,\text{s}$, $\tau_{\rm C13} = 628.74 \pm 1.09\,\text{s}$, $\tau_{\rm C10} = 630.89 \pm 1.23\,\text{s}$. Weighted linear regression across `2509.00041` concentrations ($0.4, 0.8, 5.0 \times 10^{18}\,\text{cm}^{-3}$) yields:
   - Stat-only (not systematic-inclusive): $+0.16 \pm 0.68 \implies 95\%\;|d\Gamma/dn_{\rm Th}| \le 1.50\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ ($< 0.47\%$ at $5\times 10^{18}\,\text{cm}^{-3}$; per-site stat-only reference $+0.71 \pm 0.73$, $\le 2.15$).
   - With uncancelled X2 systematic $\sigma_{\rm sys}^{\rm X2} = 1.5, 3.0, 5.0\,\text{s}$: slope $= +0.25 \pm 1.10, +0.52 \pm 1.83, +1.12 \pm 2.85$, giving 95% upper bounds **$2.40, 4.11, 6.70\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$** ($0.76\%, 1.29\%, 2.11\%$ at $5\times 10^{18}\,\text{cm}^{-3}$). (Sensitivity check with `2610.04205` nominal concentrations $0.3, 0.8, 4.0 \times 10^{18}\,\text{cm}^{-3}$ gives $1.96$ stat-only, $< 0.49\%$ at $4\times 10^{18}\,\text{cm}^{-3}$, and **$3.16, 5.43, 8.74\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$** — $0.80\%, 1.37\%, 2.20\%$ at $4\times 10^{18}\,\text{cm}^{-3}$ — for $\sigma_{\rm sys}^{\rm X2} = 1.5, 3.0, 5.0\,\text{s}$.) All remain consistent with Elskens et al. (`2607.21245`), whose $\alpha/\beta$ self-irradiation quenching parameters ($q_\beta = 6.5^{+1.6}_{-1.4}\times 10^{-12}\,\text{Bq}^{-1}$, $q_\alpha^{(1)}/q_\beta^{(1)} = 4.0 \pm 0.7$) predict a $\sim 10^{-5}$ effect at $5\times 10^{18}\,\text{cm}^{-3}$.

#### 1.2 Quantitative Estimate of Systematic Survival in the 3-Parameter Decay Fit
To quantify how efficiency and background systematics survive in lifetime differences under `2509.00041`'s 3-parameter fit $\mu(t) = p_0 e^{-t/\tau} + p_2$, we evaluate the first-order linearized Poisson-weighted Fisher-information bias $\delta\boldsymbol{\theta} = (J^T W J)^{-1} J^T W\,\delta\boldsymbol{\mu}$ (`verify.py` Section 1.4, cross-checked against full nonlinear Poisson MLE to $< 0.06\,\text{s}$) for representative count rates (matching the $\sim 200\,\text{cps}$ initial rate in `2509.00041` Fig. 4 and Table 1 S3/S4 signal fractions) and acquisition windows ($T = 5400\,\text{s}$ for S1/S2 vs. $3600\,\text{s}$ for S3/S4):
- A **$1\%$ rate-dependent selection-efficiency residual** ($\delta\mu(t) = -0.01[\mu(t)/\mu(0)]\mu(t)$) shifts fitted $\tau$ by **$+1.98\,\text{s}$** (NL $+1.99\,\text{s}$) on X2 S1/S2 ($S_0 = 200\,\text{cps}$, $B = 1.0\,\text{cps}$) and **$+1.88\,\text{s}$** (NL $+1.89\,\text{s}$) on C13 S1/S2 ($B = 0.3\,\text{cps}$), versus **$+2.57\,\text{s}$** (NL $+2.59\,\text{s}$) on both X2 and C13 S3/S4 ($T = 3600\,\text{s}$, $S_0 = 10$ or $3\,\text{cps}$). Thus even an identical fractional residual leaves a $\sim 0.6\text{--}0.7\,\text{s}$ differential bias between $5400\,\text{s}$ and $3600\,\text{s}$ fits, while an uncancelled $1\text{--}2.5\%$ differential residual between X2 ($45\%$ efficiency) and C10/C13 ($>94\%$) readily produces $2\text{--}5\,\text{s}$ shifts.
- A **$0.05\,\text{cps}$ slow background/afterglow drift** ($0.05\,e^{-t/1800\,\text{s}}\,\text{cps}$, just $5\%$ of X2's $1.0\,\text{cps}$ background) perturbs bright S1/S2 by only **$+0.26\,\text{s}$** (X2) and **$+0.29\,\text{s}$** (C13), but shifts weak S3/S4 by **$+2.88\,\text{s}$ in X2** (NL $+2.87\,\text{s}$) and **$+9.59\,\text{s}$ in C13** (NL $+9.53\,\text{s}$; opposite sign for a rising baseline or shorter-lived contaminant). This directly justifies assigning $1\text{--}5\,\text{s}$ uncancelled differential systematic scales in Section 1.1 (`verify.py` Sections 1.1–1.3) rather than quoting statistical-only bounds as conservative.

#### 1.3 Common-Mode $B_{\rm rad}$ Bounds Including M1 Local-Field Uncertainty
Combining six independent bulk unquenched $\text{CaF}_2$ lifetime measurements (Hiraki 2024 `2405.09577`: $645(37)\,\text{s}$; Tiedau 2024 as cited in `2606.11048`: $630(15)\,\text{s}$; Zhang 2024 `2406.18719`: $641(4)\,\text{s}$; Schaden 2025 `2412.12339`: $618(9)\,\text{s}$; Hiraki 2026 `2509.00041` S1+S2: $629.61(59)\,\text{s}$; Huang 2026 `2606.08870`: $631(2)\,\text{s}$) gives $\tau_{\rm CaF_2} = 629.90 \pm 0.56_{\rm stat}\,\text{s}$ ($\chi^2/\text{dof} = 10.16/5$, PDG $S = 1.43 \implies \pm 0.80\,\text{s}$). Adopting $\tau_{\rm CaF_2} = 630.0 \pm 3.0\,\text{s}$ to absorb inter-laboratory systematics, we compare against trapped-$^{229\mathrm{m}}\text{Th}^{3+}$ $T_{1/2}^{\rm vac} = 1400^{+600}_{-300}\,\text{s}$ ($\Gamma_{\rm vac} = 4.951^{+1.350}_{-1.485}\times 10^{-4}\,\text{s}^{-1}$, symmetrized $\pm 1.418\times 10^{-4}\,\text{s}^{-1}$, Yamaguchi et al. 2024 as cited in `2405.09577`). At $\lambda = 148.382\,\text{nm}$, $n = 1.585 \pm 0.005$ (bracketing $1.588$ in `2405.09577` and $1.582$ in `2607.21245`) gives macroscopic M1 $F_{M1} = n^3 = 3.982 \pm 0.038$ and unconstrained MLE $\hat{B}_{\rm rad} = 1.242$ (peaking at the physical boundary $B_{\rm rad} = 1$). Marginalizing over $(F_{M1}, \tau_{\rm CaF_2})$ on $B_{\rm rad} \in (0, 1]$ by deterministic 25-point 2D Gauss–Hermite quadrature and also computing the one-sided $90\%$ CL constrained profile likelihood relative to the physical boundary $B_{\rm rad} = 1$ ($\Delta(-2\ln L) \le 1.6424$) gives:
- **Macroscopic M1 $n^3$ model** ($F = 3.982 \pm 0.038$): $B_{\rm rad} \ge 0.55$ ($90\%$ CL Bayesian flat prior; $\ge 0.52$ asymmetric; $\ge 0.45$ at $95\%$ CL; $\ge 0.73$ constrained profile likelihood; $\Gamma_{\rm nr} \le 7.22 \times 10^{-4}\,\text{s}^{-1}$).
- **M1 $n^3$ with $\pm 15\%$ electronic-bridge/local-field systematic** ($F = 3.982 \pm 0.597$): $B_{\rm rad} \ge 0.53$ ($90\%$ CL Bayesian; $\ge 0.51$ asymmetric; $\ge 0.71$ constrained profile likelihood; $\Gamma_{\rm nr} \le 7.40 \times 10^{-4}\,\text{s}^{-1}$).
- **Non-M1 local-field stress-tests**: E1 Lorentz-cavity ($F = 3.586 \pm 0.179$) yields $B_{\rm rad} \ge 0.54$ ($\ge 0.52$ asym); E1 empty-cavity ($F = 2.481 \pm 0.124$) yields $B_{\rm rad} \ge 0.47$ ($\ge 0.45$ asym).

The bound is presently dominated by the $\pm 29\%$ uncertainty in $\tau_{\rm vac}$. Under active ionizing irradiation, the total rate additionally includes Guan et al. (`2505.03852`, defect dynamics in `2609.38843`) X-ray quenching $\Gamma_{\rm XIQ}(\Phi_X, T) = b\Phi_X\exp[-\frac{E_a}{k_B}(\frac{1}{T}-\frac{1}{T_{\rm ref}})]$ ($T_{\rm ref} \approx 300\,\text{K}$, $b = 1.5(4)\times 10^{-4}\,\text{s}^{-1}/(10^{10}\,\text{ph/s})$, $E_a = 0.033(6)\,\text{eV}$, $\beta = 28(11)$), Schaden et al. (`2412.12339`) / Hiraki et al. (`2509.00041`) laser-induced quenching ($\lambda \lesssim 420\,\text{nm}$, suppressed for $T \le 100\,\text{K}$), and Elskens et al. (`2607.21245`) self-irradiation $\lambda_Q = q_\beta A_\beta + q_\alpha A_\alpha$.

---

### 2. Zero-Field $^{19}\text{F}$ Second-Cumulant Model Estimates & Small-Cluster ED Benchmarks

#### 2.1 EFG-Frame-Intrinsic Kramers Doublets and Polarization Eigenmodes
In the EFG principal frame ($|V_{zz}| \ge |V_{yy}| \ge |V_{xx}|$, $\eta = (V_{xx} - V_{yy})/V_{zz} \in [0, 1]$), the nuclear quadrupole Hamiltonian for $I \in \{5/2, 3/2\}$ is
$$H_Q^{(I)} = \frac{e Q_I V_{zz}}{4 I (2I - 1)} \left[ 3 I_z^2 - I(I+1) + \eta (I_x^2 - I_y^2) \right],$$
with measured Site 2 constants $Q_g V_{zz} = 339.258(7)\,e\text{b}\cdot\text{V/\AA}^2$ ($820.322\,\text{MHz}$), $Q_e V_{zz} = 193.387(5)\,e\text{b}\cdot\text{V/\AA}^2$ ($467.608\,\text{MHz}$), and $\eta = 0.59163(5)$ at $150\,\text{K}$ (`2406.18719`, `2409.11590`). Because quadrupole splittings ($\sim 100\text{--}300\,\text{MHz}$) vastly exceed local $^{19}\text{F}$ dipolar Zeeman energies ($\sim 2\text{--}3\,\text{kHz}$), each Kramers doublet projects the nuclear magnetic moment onto an effective Pauli vector $\boldsymbol{\mu}^{(\alpha)} = (m_x^\alpha \sigma_x, m_y^\alpha \sigma_y, m_z^\alpha \sigma_z)$ ($P^\dagger I_a P = c_a \sigma_a$ verified to $< 10^{-12}$ by $D_2$ symmetry from direct matrix diagonalization). Using measured $\mu_g = +0.366(6)\,\mu_N$ and $\mu_e = -0.378(8)\,\mu_N$ (`2606.11048` Table 1 — a $24.7\times$ increase in $\mu_e^2$ over Kazakov's $-0.076\,\mu_N$):
- Ground doublets: $g_{5/2} = (+0.01042, +0.00853, +0.36249)\,\mu_N$, $g_{3/2} = (+0.13515, +0.12175, +0.18610)\,\mu_N$, $g_{1/2} = (+0.07403, +0.33282, +0.04322)\,\mu_N$.
- Excited doublets: $e_{3/2} = (-0.07731, -0.06378, -0.36447)\,\mu_N$, $e_{1/2} = (-0.17469, -0.31578, -0.11247)\,\mu_N$.

For a $2\times 2$ M1 optical transition block $T_\alpha = P_e^\dagger T_\alpha^{\rm M1} P_g$ ($\alpha \in \{x, y, z\}$), $D_2$ symmetry ensures that each Cartesian polarization $T_\alpha$ is an eigenmode of the zero-field magnetic-noise dissipator with second moment
$$M_2^{(\alpha)} = \sum_{b \in \{x,y,z\}} \frac{\langle B_b^2\rangle}{\hbar^2}\,\frac{\operatorname{Tr}\!\left|m_{e,b}\sigma_b T_\alpha - m_{g,b} T_\alpha \sigma_b\right|^2}{\operatorname{Tr}(T_\alpha^\dagger T_\alpha)}.$$
Benchmarking against Kazakov et al. (`1204.3268` Eq. 71: $\eta = 0$, $\mu_g = +0.45\,\mu_N$, $\mu_e = -0.076\,\mu_N$, $\alpha = 1$, $\mathcal{H}_{\rm Th}^2 = 48.5\,\text{G}^2$, $t_c = 15\,\mu\text{s}$) reproduces all algebraic coefficients of Eq. (71) to $< 10^{-12}$ on Lines $a, b, d, e$ and $c(x/y)$ (Line $b = 244.95\,\text{Hz}$ vs. Kazakov's rounded $251\,\text{Hz}$), while on Line $c(z)$ the full $2\times 2$ dissipator additionally captures the $-\frac{24}{15}\mu_e\mu_g$ coherence-transfer term.

#### 2.2 Site 2 Structural Proxies Consistent with Competing Literature Assignments
In the earlier submission (#11544), the interstitial coordinates ($d_{\rm Th-F_i} = 2.298\,\text{\AA}$, $\theta = 70.8^\circ$) were taken from the 98-atom neutral monomer control in Y. Li et al. (`2610.39288` Table S8), whose calculated EFG ($V_{zz} = +157.3$ or $+145.6\,\text{V/\AA}^2$, $\eta = 0.327$ or $0.158$) does **not** match experimental Site 2 ($V_{zz} \approx +108\text{--}109\,\text{V/\AA}^2$, $\eta = 0.57\text{--}0.59$), while the $10.7^\circ$ canting angle and $d_{\rm Th-Th} = 6.37\,\text{\AA}$ were borrowed separately from Wang & Zhao (`2612.12630`). To remove this inconsistency, we explicitly survey structural proxies consistent with **all competing Site 2 assignments** in the 2026 literature, explicitly labeling every resulting $^{19}\text{F}$ linewidth as a **structural-proxy model estimate** (because neither `2607.12202` nor `2612.12630` publishes full 3D atomic coordinates or EFG eigenvector-to-axis assignments):

- **Assignment A — Neutral $C_{2v}$ Monomer (`arXiv:2607.12202`, Rehn et al.)**: Assigns Site 2 to an isolated neutral monomer $\text{Th}_{\rm Ca}^{\bullet\bullet} + 2\text{F}_i'$ in a relaxed $90^\circ$-starting first-shell motif ($C_{2v}$ stabilizer, initially $(+x, +y)$). In the converged $5^3$ zero-stress cell (`ISIF=3`, Tables S8 & S21), $d_{\rm Th-F_i} = 2.296\,\text{\AA}$, $\theta_{\rm F_i-Th-F_i} = 71.52^\circ$ symmetric about $[110]$, giving $V_{zz} = +100.13\,\text{V/\AA}^2$ and $\eta = 0.533$ (closest monomer match to experimental Site 2); Table S11 reports an expanded 8-F host cage average radius $\langle d_{\rm cage}\rangle = 2.409\text{--}2.416\,\text{\AA}$ (vs. pristine $2.360\,\text{\AA}$). We construct `M_2607_expcage` ($d_{\rm Th-F_i} = 2.296\,\text{\AA}, \theta = 71.52^\circ, \langle d_{\rm cage}\rangle = 2.410\,\text{\AA}$) and also check `M_2607_unexp` ($2.360\,\text{\AA}$ unexpanded cage), plus $90^\circ$ angle-sensitivity tests (`M_2607_90deg_exp`, `M_2607_90deg_unexp`), `M_2610_TableS8` (legacy `2610.39288` S8), and `M_unrelaxed_90` ($2.726\,\text{\AA}, 90^\circ$). By $C_{2v}$ symmetry, the EFG principal axes are a permutation of $\{[1\bar{1}0], [110], [001]\}$; since the eigenvector ordering is not published, we sweep **all 6 symmetry-allowed $C_{2v}$ EFG frames**.
- **Assignment B — Neutral $C2/m$ $[211]$ Dimer $\mathrm{D}_{211}^{(333)}$ (`arXiv:2612.12630`, Wang & Zhao)**: Assigns Site 2 to an inversion-symmetric third-nearest-neighbor $[211]$ dimer $2\text{Th}_{\rm Ca} + 4\text{F}_i^-$ ($d_{\rm Th-Th} = 6.37\,\text{\AA}$, $V_{zz} = +102.6\,\text{V/\AA}^2$, $\eta = 0.569$, $\theta_{\langle 100\rangle} = 10.7^\circ$). Each $\text{Th}^{4+}$ sits in a 10-coordinate $\mathrm{F}_{90}$-like distorted cage (7 host F + 1 vacated host corner facing the inversion center $i = (a/2, a/4, a/4)$ + 3 displaced/interstitial F triad) with mirror plane $(01\bar{1})$. We construct `D211_proxy` (triad $r = 2.32\,\text{\AA}, t = 0.18$, strictly $C2/m$-symmetric) and a triad-geometry sensitivity check `D211_proxy_t25` ($r = 2.35\,\text{\AA}, t = 0.25$). Mirror symmetry fixes one EFG principal axis along $[01\bar{1}]$ and places $\hat{\mathbf{z}}_{\rm EFG}$ in $(01\bar{1})$ canted $\pm 10.7^\circ$ from $[100]$; since the sign of the canting and the $(\hat{\mathbf{x}}, \hat{\mathbf{y}})$ in-plane vs. out-of-plane assignment are not published, we sweep **all 4 symmetry-allowed $C2/m$ EFG frames**.
- **Assignment C — Bare-lattice proxy (`pristine_Oh`)**: Represents the bare uncompensated $[110]$ dimer models discussed in `2509.00041` and `2610.04205` where charge-compensating $\text{F}_i^-$ ions are remote. (We also include the frozen Site 1 $C_{3v}$ $\mathrm{F}_{90}$ monomer proxy from `2612.15403` / `2612.12630`.)

#### 2.3 Infinite-Lattice Zero-Field Second-Cumulant Model Estimates
At $B_0 = 0$, the non-secular $^{19}\text{F}$ dipolar Hamiltonian $H_{\rm FF} = \sum_{j<k} \frac{\mu_0\hbar\gamma_F^2}{4\pi r_{jk}^3} [\mathbf{I}_j\cdot\mathbf{I}_k - 3(\mathbf{I}_j\cdot\hat{\mathbf{r}}_{jk})(\mathbf{I}_k\cdot\hat{\mathbf{r}}_{jk})]$ drives the local field $\mathbf{B}(0) = \sum_j \frac{\mu_0\hbar\gamma_F}{4\pi r_j^3}(3\hat{\mathbf{r}}_j\hat{\mathbf{r}}_j^T - \mathbf{1})\mathbf{I}_j$. Computing truncated-radius 2-body trace tensors $\langle B_a B_b\rangle$ ($R_B = 26\,\text{\AA}$) and $\langle \dot{B}_a \dot{B}_b\rangle = \operatorname{Tr}([H_{\rm FF}, B_a]^\dagger [H_{\rm FF}, B_b])/2^N$ ($R_{\rm in} = 10.5\,\text{\AA}$, $R_{\rm pair} = 9.0\,\text{\AA}$, converged to $\sim 0.5\%$ vs. $R_B = 34\,\text{\AA}$ and verified to $< 10^{-11}$ against dense 8-spin traces; Van Vleck $^{19}\text{F}$ NMR $\sqrt{M_2}$ benchmarked against Bruce 1957 to $< 2\%$: $3.569, 2.195, 1.475\,\text{G}$ vs. $3.60, 2.22, 1.50\,\text{G}$) gives one harmonic correlation time per EFG axis $\tau_{f,a} = \sqrt{\langle B_a^2\rangle/\langle \dot{B}_a^2\rangle}$, plus a per-spin heterogeneity diagnostic $\mathrm{het}_a \equiv \tau_{{\rm site},a}/\tau_{{\rm harm},a}$ comparing the variance-weighted average of individual-spin flip times against the harmonic mean.

In the motional-narrowing regime ($\kappa = \sqrt{M_2}\tau_f \approx 0.1\text{--}0.22$), the single-$\tau_f$ second-cumulant model estimate is $\Gamma_2^{(\alpha)} = \alpha_{\rm shape}\sum_b M_{2,b}^{(\alpha)}\tau_{f,b}$ ($\mathrm{FWHM} = \Gamma_2/\pi$), with Gaussian central value $\alpha_{\rm Gau} = \sqrt{\pi/2} = 1.2533$ and lineshape bracket $[0.848\times, 1.253\times]$ spanning Abragam's $\text{CaF}_2$ sinc-Gaussian ($\alpha = 1.063$) to Fine's $\operatorname{sech}$ ($\alpha = \pi/2 = 1.571$). Across all structural proxies (`verify.py` Section 2):

| Site 2 Structural Proxy | $S_6$ | $B_{\rm rms}$ ($\text{G}$) | $\tau_f$ ($\mu\text{s}$, rep. frame) | $\mathrm{het} = \tau_{\rm site}/\tau_{\rm harm}$ | Zero-Field Line $b$ FWHM ($\text{Hz}$, all sym. frames) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Monomer `2607.12202` ($71.5^\circ$, exp. cage, 6 frames)** | $24.009$ | $7.871$ | $[7.27, 6.00, 7.33]$ | $[1.104, 1.112, 1.099]$ | **$660.0\text{--}741.0$** |
| Monomer `2607.12202` ($71.5^\circ$, unexp. cage, 6 frames) | $26.235$ | $8.228$ | $[7.18, 5.89, 7.24]$ | $[1.105, 1.119, 1.104]$ | $720.1\text{--}799.3$ |
| Angle test ($90^\circ, 2.296\,\text{\AA}$, exp. / unexp., 6 frames) | $24.009 / 26.235$ | $7.871 / 8.228$ | $[7.10, 7.08, 7.65]$ | $[1.051, 1.066, 1.044]$ | $689.0\text{--}764.0$ / $751.5\text{--}818.9$ |
| Legacy `2610.39288` Table S8 ($70.8^\circ$, unexp., 6 frames) | $26.206$ | $8.224$ | $[7.17, 5.85, 7.23]$ | $[1.108, 1.122, 1.108]$ | $718.0\text{--}796.0$ |
| Unrelaxed $C_{2v} + 2\text{F}_i^-$ ($2.726\,\text{\AA}, 90^\circ$, 6 frames) | $22.639$ | $7.644$ | $[8.19, 8.19, 8.56]$ | $[1.023, 1.033, 1.022]$ | $786.0\text{--}803.4$ |
| **Dimer $\mathrm{D}_{211}$ `2612.12630` ($r=2.32, t=0.18$, 4 frames)** | $26.178$ | $8.219$ | $[7.77, 7.63, 7.60]$ | $[1.032, 1.036, 1.036]$ | **$848.0\text{--}849.1$** |
| Dimer $\mathrm{D}_{211}$ triad check ($r=2.35, t=0.25$, 4 frames) | $25.607$ | $8.129$ | $[7.88, 7.63, 7.56]$ | $[1.040, 1.043, 1.044]$ | $831.1\text{--}832.5$ |
| Bare-lattice proxy (`pristine_Oh`, $S_6 = 20.639$) | $20.639$ | $7.298$ | $[10.04, 10.04, 10.04]$ | $[1.000, 1.000, 1.000]$ | $878.5$ |
| Frozen Site 1 $\mathrm{F}_{90}$ ($\eta = 0$, $C_{3v}$ EFG) | $26.155$ | $8.216$ | $[7.76, 7.76, 7.50]$ | — | $871.8$ (Line $a$: $388.9$) |

Strong zero-field polarization selectivity appears on asymmetric lines in both assignments — e.g., for representative Monomer (`exp cage, z=[001], y=[110]`): Line $a$ $x$-pol $158.8\,\text{Hz}$ vs. $y$-pol $483.1\,\text{Hz}$, Line $c$ $y$-pol $91.5\,\text{Hz}$ vs. $z$-pol $645.9\,\text{Hz}$; for representative $\mathrm{D}_{211}$ (`+10.7 deg, y=in`): Line $a$ $202.3$ vs. $594.9\,\text{Hz}$, Line $c$ $106.0$ vs. $800.8\,\text{Hz}$.

#### 2.4 Small-Cluster Direct Many-Body ED Benchmarks: Scope and Explicit Limitations
To test where the single-$\tau_f$ Gaussian second-cumulant approximation holds and where it breaks down, we run three full-Hilbert-space direct matrix diagonalization (ED) benchmarks (`verify.py` Section 2.4):
1. **ED-1 ($512 \times 512$, distorted 8-F cube *without* interstitials; all active polarizations on Lines $b$ and $a$, up to $300\,\mu\text{s}$)**: Because all 8 fluorines are nearly equivalent, the cluster bath kurtosis is almost Gaussian ($M_4/M_2^2 = [2.96, 2.95, 2.96]$; $\int_0^{50\mu\text{s}} C(t)\,dt/(\alpha_{\rm Gau}\tau_f) = [1.02, 1.02, 1.02]\times$). Coupled $512 \times 512$ ED agrees closely with the Gaussian second cumulant across all five polarizations up to $150\text{--}200\,\mu\text{s}$ (e.g., Line $b$ $x$-pol: $0.8976/0.8977$ at $40\,\mu\text{s}$, $0.5786/0.5853$ at $150\,\mu\text{s}$, $0.4818/0.4818$ at $200\,\mu\text{s}$; Line $a$ $y$-pol: $0.6648/0.6860$ at $150\,\mu\text{s}$), before finite-$N=8$ recurrences lift ED above the cumulant at $300\,\mu\text{s}$ ($0.3745$ vs. $0.3265$). **Scope limit**: This benchmark verifies algebraic consistency of the zero-field tensor formalism on a uniform-coordination small cluster; it does **not** validate the full lattice, interstitial defects, or finite-field regimes.
2. **ED-2 ($2048 \times 2048$, $N=10$ first-shell clusters *with* interstitials)**: Including interstitials exposes the actual limitations of the single-$\tau_f$ Gaussian approximation:
   - In the isolated **Monomer 10-F cluster** ($8\,\text{host F} + 2\,\text{F}_i^-$), cluster bath kurtosis increases to $M_4/M_2^2 = [3.92, 3.43, 4.08]$ (super-Gaussian) and $\int_0^{50\mu\text{s}} C(t)\,dt/(\alpha_{\rm Gau}\tau_f) = [1.51, 1.56, 1.43]\times$. Coupled $2048 \times 2048$ ED on Line $b$ ($x$- and $y$-pol) matches the cumulant at short time ($20\,\mu\text{s}$: $0.9694$ vs. $0.9706$) but decays **faster** at $50\text{--}300\,\mu\text{s}$ ($0.8857/0.9065$ at $50\,\mu\text{s}$; $0.7520/0.8088$ at $100\,\mu\text{s}$; $0.6415/0.7215$ at $150\,\mu\text{s}$; $0.5511/0.6437$ at $200\,\mu\text{s}$; $0.4155/0.5123$ at $300\,\mu\text{s}$).
   - In the **$\mathrm{D}_{211}$ 10-F cluster** ($7\,\text{host F} + 3$ triad F), kurtosis is milder ($[3.22, 3.35, 3.35]$, integral ratio $[1.29, 1.32, 1.32]\times$).
   - **Physical interpretation**: Close-packed interstitials flip faster than more distant host-cage fluorines, so a single harmonic correlation time $\tau_f$ underweights the slower tail from weaker-coupled cage spins (reflected in the full-lattice heterogeneity factor $\mathrm{het} = 1.10\text{--}1.12$ for Monomer and $1.03\text{--}1.04$ for $\mathrm{D}_{211}$, and amplified in a truncated 10-spin cluster whose outer fluorines lack exterior lattice neighbors). Together with the $[0.848\times, 1.253\times]$ lineshape bracket, this indicates an irreducible $\sim 20\text{--}35\%$ systematic model uncertainty beyond geometric/frame uncertainty.
3. **ED-3 ($N=10$ finite-field secular $M_z$-block ED, max block $252 \times 252$, FID & Hahn Echo)**: At finite field, the secular $^{19}\text{F}$ Hamiltonian conserves total $M_z = \sum_j I_{jz}$, producing an algebraic conserved-$M_z$ static zero-mode fraction $N\bar{A}^2 / \sum_j A_j^2$ ($20.0\%$ for Monomer $\mathbf{B}_0 \parallel [001]$, $4.8\%$ for $[110]$). Even when the static $M_z$ fraction vanishes ($\mathrm{D}_{211}$ transverse $[01\bar{1}]$, $v = 0.055\,\mu_N$, `Mz-static = 0.0%`), finite-cluster low-frequency eigenmodes and missing exterior bath spins cause cluster-ED FID to decay much faster than the Gaussian cumulant ($0.534$ vs. $0.918$ at $4000\,\mu\text{s}$), whereas Hahn Echo refocuses the quasi-static weight ($0.900$ at $4000\,\mu\text{s}$). Consequently, **small-cluster ED does not validate the infinite-lattice finite-field cumulant FID widths**, and in a real crystal long-time diffusive $t^{-3/2}$ spin-diffusion tails remain an unmodeled theoretical uncertainty awaiting direct measurement. Accordingly, the non-Markovian $^{19}\text{F}$ spin-bath problem is **not** resolved here: all full-lattice $^{19}\text{F}$ linewidths remain theoretical second-cumulant model estimates.

---

### 3. High-Field Non-Markovian Dynamics, CCE-2 Diagnostic, and Optical CPMG Limit

At high magnetic field ($\omega_F \gg \omega_{\rm FF}$), $^{19}\text{F}$ spins quantize along $\hat{\mathbf{b}} = \mathbf{B}_0/B_0$ under the secular dipolar Hamiltonian $H_{\rm FF}^{\rm sec} = \sum_{j<k} d_{jk}[I_{jz}I_{kz} - \frac{1}{4}(I_j^+ I_k^- + I_j^- I_k^+)]$, $d_{jk} = \frac{\mu_0\hbar\gamma_F^2}{4\pi r_{jk}^3}(1 - 3\cos^2\theta_{jk})$, with secular shift $V = \sum_j A_j I_{jz}$ and 2-body trace moments
$$M_2 = \frac{1}{4}\sum_j A_j^2, \qquad C_2 = -\ddot{C}_{\omega\omega}(0) = \frac{1}{32}\sum_{j<k} d_{jk}^2 (A_j - A_k)^2, \qquad \tau_{\rm flip} = \sqrt{\frac{M_2}{C_2}}.$$
For any secular high-temperature many-body spin bath, writing the Hahn-echo unitary $U_{\rm echo}(T) = e^{i(H_{\rm FF}^{\rm sec}-\frac{1}{2}V)T/2} e^{i(H_{\rm FF}^{\rm sec}+\frac{1}{2}V)T/2} e^{-i(H_{\rm FF}^{\rm sec}-\frac{1}{2}V)T/2} e^{-i(H_{\rm FF}^{\rm sec}+\frac{1}{2}V)T/2} \equiv e^{i\Omega(T)}$ via the Baker–Campbell–Hausdorff group commutator $[e^X, e^Y] = \exp([X, Y] + \dots)$ gives $\Omega(T) = \frac{1}{4}\dot{V} T^2 + O(T^3)$ ($\dot{V} = i[H_{\rm FF}^{\rm sec}, V]$). Because $i\Omega$ and $-i\Omega^3/6$ are anti-Hermitian and have zero real trace, taking $\operatorname{Re}[2^{-N}\operatorname{Tr} U_{\rm echo}(T)]$ proves the short-time $T^4$ Hahn-echo identity (which also coincides identically with expanding the Gaussian second-cumulant filter function $|Y_1(\omega, T)|^2 = 16\sin^4(\omega T/4)/\omega^2$):
$$\operatorname{Re}\mathcal{L}_{\rm echo}(T) = 1 - \frac{1}{32}\,C_2\,T^4 + O(T^6), \qquad \chi_{\rm echo}^{\rm Gauss}(T) = \frac{1}{2\pi}\int_0^\infty S(\omega)\,|Y_1(\omega, T)|^2\,d\omega = \frac{1}{32}\,C_2\,T^4 + O(T^6),$$
verified in `verify.py` Section 3 to $< 10^{-4}$ against direct 4-spin non-Gaussian many-body matrix exponentials and to $< 10^{-3}$ in both the Gaussian-bath cumulant integral and the SU(2) CCE-2 pair product (each pair verified to $< 10^{-12}$ against direct $4\times 4$ matrix exponentials).

In the pristine $O_h$ high-field model for Site 2 Line $b$ ($|\mathbf{v}_{\rm eff}| = 0.72696\,\mu_N$, $N_{\rm in} = 160$, $R = 9.6\,\text{\AA}$), CCE-2 and the Gaussian cumulant agree within $1.4\text{--}1.7\times$ along $[110]$ ($\kappa = 0.442$: $0.160$ vs. $0.279\,\text{ms}$) and $[111]$ ($\kappa = 0.682$: $0.172$ vs. $0.235\,\text{ms}$), whereas along $[100]$ ($\kappa = 0.091$) isolated-pair CCE-2 severely underestimates $T_2^{\rm echo}$ ($0.435$ vs. $3.166\,\text{ms}$) because undamped distant pairs oscillate coherently in CCE-2 without many-body bath damping. Moreover, adding local interstitials breaks pristine $[100]$ magic-angle cancellation in *both* Site 2 assignments, raising parallel $K_{\rm hf} \equiv \mathrm{FWHM}_{19\text{F}}/(v_{\rm eff}/\mu_N)^2$ by **$9.5\text{--}9.7\times$** relative to pristine $[100]$ ($195\,\text{Hz}/\mu_N^2$): to **$1853\,\text{Hz}/\mu_N^2$** along $[010]$ ($926$ along $[001]$, $3119$ along $[110]$) for Monomer `2607.12202`, and **$1887\,\text{Hz}/\mu_N^2$** along $[100]$ ($2118$ along $[01\bar{1}]$) for Dimer $\mathrm{D}_{211}$ `2612.12630`.

For optical CPMG-$N$ decoupling to beat $\tau_{\rm flip} \approx 32\text{--}58\,\mu\text{s}$ ($t_\pi \le 10\,\mu\text{s}$, $f_R \ge 50\,\text{kHz}$), the optimally circularly polarized M1 Rabi relation $\Omega_R^2 = \frac{3\lambda^3 A_b}{2\pi h c n^2} I$ ($\lambda = 148.38\,\text{nm}$, $n = 1.585$, $\tau_{\rm rad} = 630\,\text{s}$, calculated Site 2 Line $b$ M1 branching ratio $\mathrm{BR}_b = 0.6550$, matching the maximal circular singular-value weight $4\sigma_{\max}^2 = 0.6537$ to $0.2\%$) yields $f_R = 14.5\,\text{Hz}$ ($t_\pi = 34.5\,\text{ms}$) for a benchmark $10\,\mu\text{W}$ CW beam focused to $w_0 = 50\,\mu\text{m}$ (already exceeding the $\sim 5\,\mu\text{W}$, $\sim 1\,\text{mm}$ CW beam of `2606.08870` and sub-nW beam of `2606.04997`), and requires **$I \ge 3.04 \times 10^6\,\text{W/cm}^2$** ($5.67 \times 10^6\,\text{W/cm}^2$ for linear $y$-polarization) for $f_R = 50\,\text{kHz}$ — experimentally infeasible CW due to VUV crystal damage (`2612.38708`). Suppressing $^{19}\text{F}$ broadening therefore favors RF $^{19}\text{F}$ NMR decoupling or static magnetic-field engineering below.

---

### 4. Transverse-Field Kramers Quenching and 3D ZEFOZ Point (Intrinsic + Proxy Ranges)

#### 4.1 EFG-Frame-Intrinsic Nuclear Spin-Hamiltonian Results
Direct numerical diagonalization of $H_g(\mathbf{B})$ ($6\times 6$) and $H_e(\mathbf{B})$ ($4\times 4$) using measured Site 2 parameters ($\eta = 0.59163$ at $150\,\text{K}$) yields the Hellmann–Feynman sensitivity $\mathbf{v}_{\rm eff}(\mathbf{B}) = -h\nabla_{\mathbf{B}}\nu_{eg}(\mathbf{B})$ and $3\times 3$ Hessian $K_{ab} = \partial^2\nu_{eg}/\partial B_a\partial B_b$ (computed by centered finite differences; off-diagonals vanish by $D_2$ symmetry) **independent of any lattice proxy**:
1. **Transverse-field quenching of Site 2 Line $b$ ($5/2 \to 3/2$)**: Site 2's asymmetry $\eta = 0.59163$ gives nonzero transverse Kramers moments $m_y^g = +0.00853\,\mu_N$, $m_y^e = -0.06378\,\mu_N$. Applying $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$ at $B_0 = 0.25\text{--}0.50\,\text{T}$ splits the doublets by $f_Z^g = 32.5\text{--}65.0\,\text{kHz}$ and $f_Z^e = 243.1\text{--}486.1\,\text{kHz}$ (suppressing intra-doublet $T_1$ flips by $\exp[-\frac{1}{2}(2\pi f_Z^g \tau_{\rm flip})^2] = 9.1\times 10^{-3}$ at $0.25\,\text{T}$ and $6.9\times 10^{-9}$ at $0.50\,\text{T}$) while locking both doublets transversely to give tiny differential moments: branch 0 ($s = 0.0762$, partner pair $0.152$) has **$|\mathbf{v}_{\rm eff}| = 0.0550\,\mu_N$** ($13.2\times$ below $0.7270\,\mu_N$), and branch 1 ($s = 0.0876$) has $|\mathbf{v}_{\rm eff}| = 0.0725\,\mu_N$.
2. **Opposite-sign cancellation on Lines $c$ and $a$**: At $B_0 = 0.25\,\text{T}$, Line $c$ ($1/2 \to 1/2$, $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$) gives $|\mathbf{v}_{\rm eff}| = 0.0169\,\mu_N$ ($s = 0.0039$, $f_Z^g = 1268\,\text{kHz}$), and Line $a$ ($3/2 \to 1/2$, $\mathbf{B}_0 \parallel \hat{\mathbf{x}}_{\rm EFG}$) gives $|\mathbf{v}_{\rm eff}| = 0.0410\,\mu_N$ ($s = 0.0225$, $f_Z^g = 515\,\text{kHz}$).
3. **3D ZEFOZ clock point on Site 2 Line $e$ ($1/2 \to 3/2$, branch $0 \to 2$)**: Because $m_x^{g,1/2} = +0.07403\,\mu_N$ and $m_x^{e,3/2} = -0.07731\,\mu_N$ differ by $4.3\%$, second-order quadrupole-Zeeman mixing cancels the linear Zeeman slope at
$$\mathbf{B}_0^* = 0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}, \qquad \|\nabla_{\mathbf{B}}\nu_e(\mathbf{B}_0^*)\|_2 = 0, \qquad s = 0.00567\; (100\%\; x\text{-pol}),$$
for the measured $150\,\text{K}$ EFG constants (`2406.18719`, `2409.11590`). Parameter sensitivity (`verify.py` Section 4.1):
   - **Nuclear-moment & EFG uncertainties**: Across the $\pm 1\sigma$ box on $(\mu_g, \mu_e)$, $B_0^* \in [0.052, 0.743]\,\text{T}$ ($+1.58\sigma$ margin above $r_{\rm crit} = |\mu_e|/\mu_g = 0.9891$), whereas $+1\sigma$ shifts in $(Q_g V_{zz}, Q_e V_{zz}, \eta)$ move $B_0^*$ by only $(+4.5\,\mu\text{T}, +4.7\,\mu\text{T}, +1.73\,\text{mT})$. Crucially, because $K_{xx} > 0$ on both Kramers-partner branches while their zero-field slopes have opposite signs, if $|\mu_e|/\mu_g$ falls below $r_{\rm crit}(\eta)$ (or at elevated temperature such as $293\,\text{K}$), the 3D ZEFOZ point does **not** vanish — it transfers continuously to the Kramers partner branch $1 \to 3$ (e.g., $B_0^* = 0.2832\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$ at $293\,\text{K}$, $\eta = 0.57184$).
   - **Hessian, adiabaticity, and $4\,\text{K}$ EFG extrapolation**: At $150\,\text{K}$, the diagonal Hessian is $(K_{xx}, K_{yy}, K_{zz}) = (+62.69, +27670.3, -32420.3)\,\text{kHz/T}^2$ (off-diagonals vanish by $D_2$ symmetry), with $f_Z^g = 449.2\,\text{kHz}$, $f_Z^e = 469.0\,\text{kHz}$, and $f_F = \gamma_F B_0^*/(2\pi) = 15.95\,\text{MHz}$ (suppressing non-secular AC-Zeeman shifts by $(f_Z/f_F)^2 \le 8.6\times 10^{-4}$). Extrapolating `2409.11590` Table 1 ($150, 229, 293\,\text{K}$) to $4\,\text{K}$ via the Debye $T^4$ model gives $Q_g V_{zz} \approx 340.56$, $Q_e V_{zz} \approx 194.14\,e\text{b}\cdot\text{V/\AA}^2$, $\eta \approx 0.5978$, shifting branch $0 \to 2$ up to $B_0^*(4\,\text{K}) \approx 0.6148\,\text{T}$ ($+2.40\sigma$ margin above $r_{\rm crit}(4\,\text{K}) = 0.9664$) and lowering transverse curvatures to $(+62.19, +18216.8, -20737.8)\,\text{kHz/T}^2$ ($2.4\times$ smaller $K_{\rm trans}^2$, narrowing quadratic $^{19}\text{F}$ estimates further; below we retain the directly measured $150\,\text{K}$ EFG benchmark). A high-field scan up to $5\,\text{T}$ also locates a weak candidate on Line $b$ ($4\to 2, \mathbf{B}_0 \parallel \hat{\mathbf{z}}$) at $B_0^* = 4.98\,\text{T}$ ($s = 1.52\times 10^{-4}$, sensitive to $\mu_e/\mu_g$).

#### 4.2 Finite-Field $^{19}\text{F}$ Second-Cumulant Structural-Proxy Brackets & $90^\circ$ Angle Test
Using the 3D vector secular coupling $A_j(\mathbf{v}_{\rm eff}, \hat{\mathbf{b}}) = \frac{\mu_0\gamma_F}{4\pi r_j^3}[3(\hat{\mathbf{r}}_j\cdot\hat{\mathbf{b}})(\hat{\mathbf{r}}_j\cdot\mathbf{v}_{\rm eff}) - \hat{\mathbf{b}}\cdot\mathbf{v}_{\rm eff}]$ and, at the Line $e$ ZEFOZ point, the spin-$1/2$ quadratic operator moments $M_2^{\rm quad} = \frac{1}{2}\sum_{a,b}(2\pi K_{aa})(2\pi K_{bb}) R_{ab}^2 - \frac{1}{32}\sum_j Q_{jj}^2$ and $C_2^{\rm quad} = \frac{1}{128}\sum_{p<q} d_{pq}^2\sum_{r\ne p,q}(Q_{pr}-Q_{qr})^2$ (verified algebraically to $< 10^{-13}$ against dense 4-spin matrix traces), we evaluate **proxy model estimates** across all symmetry-allowed EFG frames for each Site 2 structural candidate (`verify.py` Section 4.3):

| Site 2 Structural Proxy (EFG frames) | Line $b$, $\mathbf{B}_0 \parallel \hat{\mathbf{z}}$ ($\text{Hz}$) | Line $b$, $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$ ($\text{Hz}$) | Line $c$, $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$ ($\text{Hz}$) | Line $a$, $\mathbf{B}_0 \parallel \hat{\mathbf{x}}$ ($\text{Hz}$) | Line $e$ ZEFOZ quad. ($\text{mHz}$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A1. Monomer `2607.12202` (exp. cage, 6 frames)** | **$490\text{--}1648$** | **$2.81\text{--}9.45$** | **$0.26\text{--}0.89$** | **$1.56\text{--}5.25$** | **$0.64\text{--}1.07$** |
| A2. Monomer `2607.12202` (unexp. cage, 6 frames) | $495\text{--}1767$ | $2.84\text{--}10.13$ | $0.27\text{--}0.95$ | $1.58\text{--}5.63$ | $0.74\text{--}1.30$ |
| A3. Angle test $90^\circ$ (exp. cage, 6 frames) | $658\text{--}1372$ | $3.77\text{--}7.87$ | $0.35\text{--}0.74$ | $2.10\text{--}4.37$ | $0.81\text{--}1.08$ |
| A4. Angle test $90^\circ$ (unexp. cage, 6 frames) | $668\text{--}1481$ | $3.83\text{--}8.49$ | $0.36\text{--}0.80$ | $2.13\text{--}4.72$ | $0.92\text{--}1.33$ |
| A5. Legacy `2610.39288` S8 ($70.8^\circ, z=[001], y=[110]$) | $484$ | $10.21$ | $0.96$ | $4.86$ | $1.26$ |
| **B1. Dimer $\mathrm{D}_{211}$ `2612.12630` (4 $C2/m$ frames)** | **$778\text{--}1223$** | **$6.42\text{--}8.59$** | **$0.60\text{--}0.81$** | **$3.57\text{--}4.78$** | **$0.69\text{--}1.20$** |
| B2. Dimer $\mathrm{D}_{211}$ triad check ($r=2.35, t=0.25$) | $563\text{--}985$ | $7.04\text{--}8.80$ | $0.66\text{--}0.83$ | $3.91\text{--}4.89$ | $0.79\text{--}1.14$ |
| C. Bare-lattice proxy ($O_h$, 3 frames) | $103\text{--}1810$ | $0.59\text{--}10.37$ | $0.06\text{--}0.97$ | $0.33\text{--}5.77$ | $0.92\text{--}1.61$ |

Key findings from this geometry survey:
- **3D angular alignment tolerances (structural-proxy estimates)**: For Monomer `2607.12202` (6 frames), Line $b$ $2\times$-FWHM tilt tolerance around $\hat{\mathbf{y}}_{\rm EFG}$ is $\delta\theta \le 0.20^\circ\text{--}0.54^\circ$ ($10.7^\circ$ tilt toward $\hat{\mathbf{z}}_{\rm EFG}$ gives $12.7\text{--}20.2\,\text{Hz}$), Line $c$ at $15^\circ$ tilt remains $0.23\text{--}1.02\,\text{Hz}$, and Line $e$ ZEFOZ stays $< 1\,\text{Hz}$ within $\delta\theta \le 0.71^\circ\text{--}1.15^\circ$. For Dimer $\mathrm{D}_{211}$ `2612.12630` (4 frames), the corresponding ranges are tighter: $\delta\theta \le 0.24^\circ\text{--}0.26^\circ$ ($10.7^\circ$ tilt gives $17.2\text{--}20.1\,\text{Hz}$), Line $c(15^\circ) = 0.65\text{--}1.04\,\text{Hz}$, and ZEFOZ $< 1\,\text{Hz}$ within $\delta\theta \le 0.73^\circ\text{--}0.85^\circ$.
- **Explicit $71.52^\circ \to 90^\circ$ angle-sensitivity test** (at fixed $r = 2.296\,\text{\AA}$, $z=[001], y=[110]$, `verify.py` Section 4.4): Zero-field Line $b$ moves by only **$+4.3\%$** ($720.4 \to 751.5\,\text{Hz}$), whereas finite-field widths move by **$+34.8\%$** on $b(\mathbf{B}_0 \parallel \hat{\mathbf{z}})$ ($495.4 \to 667.7\,\text{Hz}$), **$-16.2\%$** on $b(\mathbf{B}_0 \parallel \hat{\mathbf{y}})$ ($10.13 \to 8.49\,\text{Hz}$), and **$-11.2\%$** on Line $e$ ZEFOZ ($1.26 \to 1.12\,\text{mHz}$). This quantifies why single-frame finite-field numbers cannot be claimed to better than $\sim 15\text{--}40\%$ (and up to $\sim 3\times$ across unknown EFG-axis permutations) until full DFT atomic coordinates and EFG eigenvectors are published and experimentally assigned.
- **Robustness of the qualitative mechanism**: Across *every* structural proxy (Monomer, $\mathrm{D}_{211}$ Dimer, angle-varied, or bare lattice) and *every* symmetry-allowed EFG frame, transverse quenching reduces Line $b$ $^{19}\text{F}$ broadening by $\sim 70\text{--}260\times$ into the $\sim 3\text{--}10\,\text{Hz}$ range, Line $c$ reaches $< 1\,\text{Hz}$, and Line $e$ ZEFOZ reaches $\sim 0.6\text{--}1.6\,\text{mHz}$ (isotropic full-field upper estimate **$15.56\,\text{mHz}$**, $T_2 = 20.5\,\text{s}$).

---

### 5. $^{229}\text{Th}$–$^{229}\text{Th}$ Intra-Dimer and Inter-Dopant Dipolar Broadening

- **Assignment A (Monomer `2607.12202`)**: Isolated monomer $\implies$ **intra-dimer $^{229}\text{Th}$–$^{229}\text{Th}$ dipolar splitting is identically $0\,\text{Hz}$**.
- **Assignment B (Dimer $\mathrm{D}_{211}$ `2612.12630`, $d = 6.37\,\text{\AA}$ along $[211]$)**: Evaluating the $[211]$-direction bond vector across all 4 $C2/m$ EFG frames (using thermally averaged partner ground-doublet rms moments) gives Line $b$ intra-dimer rms splitting **$1.85\text{--}4.55\,\text{Hz}$** at $B_0 = 0$, suppressed by transverse quenching ($\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$, $0.50\,\text{T}$) to **$0.081\text{--}0.168\,\text{Hz}$**, and **$0\,\text{Hz}$ to first order** at Line $e$ ZEFOZ. Orientation-averaged rms splittings for the three `2612.12630` dimers are $2.959\,\text{Hz}$ ($\mathrm{D}_{211}, 6.37\,\text{\AA}$; $0.1501\,\text{Hz}$ at $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$), $5.766\,\text{Hz}$ ($\mathrm{D}_{200}, 5.10\,\text{\AA}$; $0.2924\,\text{Hz}$), and $11.950\,\text{Hz}$ ($\mathrm{D}_{01}, 4.00\,\text{\AA}$; $0.6061\,\text{Hz}$), with maximum aligned factor $\le \sqrt{5}\times$.
- **Inter-dopant statistical broadening (both assignments)**: The Anderson–Weiss Lorentzian dipolar FWHM $\frac{8\pi}{9\sqrt{3}}\frac{\mu_0}{4\pi}\frac{n_{\rm Th}|\mathbf{v}_{\rm eff}|\langle|m_b|\rangle}{\hbar}$ upper-bounds inter-dopant homogeneous broadening at $0.56, 5.59, 22.37\,\text{mHz}$ ($\mathbf{B}_0 \parallel \hat{\mathbf{z}}$) and $0.033, 0.331, 1.326\,\text{mHz}$ ($\mathbf{B}_0 \parallel \hat{\mathbf{y}}$) at $n_{\rm Th} = 10^{17}, 10^{18}, 4\times 10^{18}\,\text{cm}^{-3}$.

---

### 6. Phonon Model Estimates, Site-1 Freeze-Out, and Model-Estimated Coherence/QPN Ranges

#### 6.1 Motional Narrowing of Second-Order Doppler (SOD) Broadening
Kazakov et al. (`1204.3268`, Sec. 2.2) estimated SOD broadening from the classical instantaneous kinetic-energy variance $\Delta\nu_{\rm SOD}^{\rm static} = \sqrt{6} k_B T \nu_0 / (2 M_{\rm Th} c^2) = 0.9995\,T\,\text{Hz}$ ($292.85\,\text{Hz}$ at $293\,\text{K}$). In a crystal, kinetic energy fluctuates at phonon frequencies $\sim \omega_D = k_B\Theta_D/\hbar = 6.68\times 10^{13}\,\text{rad/s}$ ($\Theta_D = 510\,\text{K}$). By energy-conserving two-phonon Raman scattering ($a_s^\dagger a_{s'}, \omega_s = \omega_{s'}$),
$$\mathrm{FWHM}_{\rm SOD}^{\rm hom}(T) = 3\left(\frac{\hbar\omega_0}{2 M_{\rm Th} c^2}\right)^2 \omega_D \int_0^1 y^2\,g_{\rm Th}(y)^2\,n(y)[n(y)+1]\,dy, \qquad y = \frac{\omega}{\omega_D}.$$
Including the Brout–Visscher / Dawber–Elliott isotopic mass-defect LDOS for heavy $^{229}\text{Th}$ substituting for Ca ($\lambda_{\rm Ca} = M_{\rm Th}/M_{\rm Ca} - 1 = 4.715$, quasi-local resonance $T_{\rm res} = 136\,\text{K}$, sum rule $\int_0^1 g_{\rm Th}(y)\,dy = 1.00000000$) yields $\mathrm{FWHM}_{\rm SOD}^{\rm hom}(293\,\text{K}) = 9.76\times 10^{-8}\,\text{Hz}$ ($3.83\times 10^{-8}\,\text{Hz}$ pure Debye) — a **$3.00\times 10^9\times$ suppression** below Kazakov's static estimate ($4.61\times 10^9\times$ at $195\,\text{K}$, $1.44\times 10^{10}\times$ at $77\,\text{K}$).

#### 6.2 Two-Phonon Raman Pure Dephasing and Van Kranendonk $T_{1Q}(T)$ Model Estimates
Eliminating the quadratic phonon coupling between the McCumber–Sturge shift slope $S_T = d\nu/dT$ at $T_{\rm ref} = 260\,\text{K}$ and the Raman linewidth integral gives the single-channel upper bound (benchmarked on ruby $R_1$: $632$ vs. experimental $544\,\text{cm}^{-1}$):
$$\mathrm{FWHM}_{\rm Raman}^{\rm pure}(T) \le \eta_{\rm disp}(T)\,\frac{2\pi S_T^2 \Theta_D^2}{f_D}\,\frac{(T/\Theta_D)^7 J_6(\Theta_D/T)}{[(T_{\rm ref}/\Theta_D)^3 J_4(\Theta_D/T_{\rm ref})]^2},$$
with displacement factor $\eta_{\rm disp}(T) = \max[1, \text{boost}_{\rm SOD}(T)/(1+\lambda_{\rm Ca})^2]$ ($1.24\times$ at $4\,\text{K}$, $13.58\times$ at $20\,\text{K}$, $2.73\times$ at $40\,\text{K}$, $1.00\times$ for $T \ge 77\,\text{K}$). Calibrating to Higgins et al. (`2409.11590` Table 1: $Q_e V_{zz}(293\,\text{K}) = 191.140(5)\,e\text{b}\cdot\text{V/\AA}^2$) and Ooi et al. (`2507.01180`, $T_0 = 195(5)\,\text{K}$ on Line $b$) slopes ($|S_b^{\rm ch}| \le 15\,\text{kHz/K}$, $|S_c(260\,\text{K})| = 17.2\,\text{kHz/K}$, $|S_e(260\,\text{K})| = 45.8\,\text{kHz/K}$) bounds $\mathrm{FWHM}_{\rm Raman}^{\rm pure}$ on Line $b$ at $\le 25.0\,\text{Hz}$ ($293\,\text{K}$), $\le 8.98\,\text{Hz}$ ($195\,\text{K}$), $\le 0.30\,\text{Hz}$ ($77\,\text{K}$), $\le 0.64\,\text{mHz}$ ($20\,\text{K}$), $\le 0.75\,\text{nHz}$ ($4\,\text{K}$), and on Line $e$ at $\le 233\,\text{Hz}$ ($293\,\text{K}$), $\le 83.7\,\text{Hz}$ ($195\,\text{K}$), $\le 2.76\,\text{Hz}$ ($77\,\text{K}$), $\le 5.96\,\text{mHz}$ ($20\,\text{K}$), $\le 6.97\,\text{nHz}$ ($4\,\text{K}$).

For inelastic two-phonon quadrupole relaxation $T_{1Q}(T)$, the Van Kranendonk formula (benchmarked at $E_{\rm eff} = 200$ within $2.7\times$ on $^{23}\text{Na:NaCl}$ $0.034$ vs. $0.083\,\text{s}^{-1}$, $^{79}\text{Br:CsBr}$ $33.4$ vs. $12.3\,\text{s}^{-1}$, $^{127}\text{I:CsI}$ $64.3$ vs. $100\,\text{s}^{-1}$) evaluated for $^{229}\text{Th:CaF}_2$ ($V_{\rm lig} = V_{zz}/2 = 55\,\text{V/\AA}^2$, $E_{\rm eff} \in [75, 480]$, $(1/T_{1Q}^e)/(1/T_{1Q}^g) = 1.350$) gives model estimates $\mathrm{FWHM}_{T_{1Q}} = 36.9\,[14\text{--}88]\,\text{Hz}$ ($293\,\text{K}$), **$13.3\,[5.0\text{--}32]\,\text{Hz}$ ($195\,\text{K}$)**, $0.44\,[0.16\text{--}1.0]\,\text{Hz}$ ($77\,\text{K}$), $23.5\,[8.8\text{--}57]\,\text{mHz}$ ($40\,\text{K}$), **$0.94\,[0.35\text{--}2.3]\,\text{mHz}$ ($20\,\text{K}$)**, and $1.10\,\text{nHz}$ ($4\,\text{K}$). Thus at $T_0 = 195\,\text{K}$, once $^{19}\text{F}$ broadening is transversely quenched to $2.8\text{--}9.5\,\text{Hz}$, **$T_{1Q}$ is estimated to become the primary homogeneous bottleneck**, whereas cooling to $T \le 20\,\text{K}$ freezes $T_{1Q}$ below $1\,\text{mHz}$ ($1.1\,\text{nHz}$ at $4\,\text{K}$) and suppresses the Line $e$ thermal shift slope to $259\,\text{Hz/K}$ ($20\,\text{K}$) and **$2.07\,\text{Hz/K}$ at $4\,\text{K}$** ($1.0\times 10^{-18}/\text{mK}$).

#### 6.3 Site-1 Hopping Freeze-Out & Model-Estimated Coherence / QPN Ranges
For Site 1 (O-center), Pimon et al.'s (`2612.15403`) slow-regime hopping width $\mathrm{FWHM}_b^{\rm hop}(T) = 2.593\,\nu^*\exp(-E_a/k_B T)/\pi$ ($E_a = 131.9\,\text{meV}$, $\nu^* = 2.6\times 10^{12}\,\text{s}^{-1}$) crosses below the frozen $^{19}\text{F}$ floor ($872\,\text{Hz}$) at $T < 70.8\,\text{K}$, below $1\,\text{Hz}$ at $T < 53.9\,\text{K}$, and below the radiative limit ($0.2526\,\text{mHz}$) at $T < 41.7\,\text{K}$.

For coherence-limited Ramsey interrogation ($T_R = T_2/2$, $C = e^{-1/2}$, $N_{\rm eff} = 10^{12}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = \sqrt{2e}/(\omega_0\sqrt{N_{\rm eff} T_2})$, plus $10\,\text{s}$ LIQ-readout dead time factor $\sqrt{1 + 10\,\text{s}/(T_2/2)}$), Section 7 of `verify.py` lists the model-estimated ranges across both Monomer (`2607.12202`, 6 frames) and Dimer $\mathrm{D}_{211}$ (`2612.12630`, 4 frames) assignments (including $\mathrm{FWHM}_{\rm rad} = 0.2526\,\text{mHz}$ everywhere):
- Current inhomogeneous crystal (`2610.04205` C10 Line $b$, exp.): $28.6\,\text{kHz}$, $T_2^* = 11.1\,\mu\text{s}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 5.51\times 10^{-20}$ ($7.38\times 10^{-17}$ with $10\,\text{s}$ LIQ).
- Zero-field homogeneous Site 2 Line $b$: Monomer $660\text{--}741\,\text{Hz}$ ($T_2 = 0.430\text{--}0.482\,\text{ms}$, $8.36\text{--}8.86\times 10^{-21}$); Dimer $\mathrm{D}_{211}$ $848\text{--}849\,\text{Hz}$ ($T_2 = 0.375\,\text{ms}$, $9.48\text{--}9.49\times 10^{-21}$).
- Transverse $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$ Line $b$ at $195\,\text{K}$ ($^{19}\text{F} + T_{1Q}\,\text{mid} + \text{rad}$): Monomer $16.1\text{--}22.7\,\text{Hz}$ ($T_2 = 14.0\text{--}19.8\,\text{ms}$, $1.30\text{--}1.55\times 10^{-21}$); Dimer $\mathrm{D}_{211}$ $19.7\text{--}21.8\,\text{Hz}$ ($T_2 = 14.6\text{--}16.2\,\text{ms}$, $1.44\text{--}1.52\times 10^{-21}$).
- Transverse $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$ Line $b$ at $\le 20\,\text{K}$: Monomer $2.81\text{--}9.45\,\text{Hz}$ ($T_2 = 33.7\text{--}113\,\text{ms}$, $5.46\times 10^{-22}\text{--}1.00\times 10^{-21}$); Dimer $\mathrm{D}_{211}$ $6.42\text{--}8.59\,\text{Hz}$ ($T_2 = 37.1\text{--}49.6\,\text{ms}$, $8.25\text{--}9.54\times 10^{-22}$).
- Transverse $\mathbf{B}_0 \parallel \hat{\mathbf{y}}$ Line $c$ at $\le 20\,\text{K}$: Monomer $0.265\text{--}0.889\,\text{Hz}$ ($T_2 = 358\text{--}1200\,\text{ms}$, $1.68\text{--}3.07\times 10^{-22}$); Dimer $\mathrm{D}_{211}$ $0.604\text{--}0.808\,\text{Hz}$ ($T_2 = 394\text{--}527\,\text{ms}$, $2.53\text{--}2.93\times 10^{-22}$).
- Cryogenic ZEFOZ Line $e$ ($0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$) at $20\,\text{K}$ ($^{19}\text{F} + T_{1Q}\,\text{mid} + \text{rad}$): Monomer $1.84\text{--}2.26\,\text{mHz}$ ($T_2 = 141\text{--}173\,\text{s}$, $1.40\text{--}1.55\times 10^{-23}$); Dimer $\mathrm{D}_{211}$ $1.89\text{--}2.40\,\text{mHz}$ ($T_2 = 133\text{--}169\,\text{s}$, $1.41\text{--}1.59\times 10^{-23}$).
- Cryogenic ZEFOZ Line $e$ at $4\,\text{K}$ (2nd-order $^{19}\text{F} + \text{rad}$): Monomer $0.897\text{--}1.32\,\text{mHz}$ ($T_2 = 241\text{--}355\,\text{s}$, $9.75\times 10^{-24}\text{--}1.18\times 10^{-23}$); Dimer $\mathrm{D}_{211}$ $0.941\text{--}1.45\,\text{mHz}$ ($T_2 = 219\text{--}338\,\text{s}$, $9.98\times 10^{-24}\text{--}1.24\times 10^{-23}$); isotropic full-field upper estimate $15.81\,\text{mHz}$ ($T_2 = 20.14\,\text{s}$, $4.09\times 10^{-23}$); radiative $T_1$ limit $0.2526\,\text{mHz}$ ($T_2 = 1260\,\text{s}$, $5.17\times 10^{-24}$).

## Verification

Executed `python3 -W error verify.py` from a clean temporary working directory (`/tmp`) (Python 3.12, stdlib + `numpy` + `scipy` only, no network access; exit code `0`, zero warnings, total runtime `23.12 s`). Verbatim output:

```text
==============================================================================
SECTION 1: RADIATIVE BRANCHING RATIO & QUALIFIED LIFETIME COMPARISONS
==============================================================================
1.1 Crystal-by-crystal lifetimes (2509.00041 Table 5, stat 1-sigma only):
  X2 : S1=628.9+/-1.4 s, S2=629.9+/-1.1 s | S1-S2: dtau=-1.0+/-1.8 s, dG=+2.52+/-4.50 us^-1 (+0.56 sig stat)
       S3=619.4+/-5.1 s (+1.98 sig) | S4=619.0+/-2.7 s (+3.69 sig)
       S3+4 pooled=619.09+/-2.39 s vs X2 S2: dtau=-10.81+/-2.63 s, dG=+27.73+/-6.82 us^-1 (+4.07 sig stat; +2.70 sig w/ 3s sys; +1.91 sig w/ 5s sys)
  C13: S1=626.9+/-1.3 s, S2=633.1+/-2.0 s | S1-S2: dtau=-6.2+/-2.4 s, dG=+15.62+/-5.99 us^-1 (+2.61 sig stat)
       S3=600.2+/-20.0 s (+1.55 sig) | S4=632.0+/-9.1 s (+0.12 sig)
       S3+4 pooled=626.55+/-8.28 s vs C13 S2: dtau=-6.55+/-8.52 s, dG=+16.52+/-21.68 us^-1 (+0.76 sig stat; +0.72 sig w/ 3s sys; +0.66 sig w/ 5s sys)
  C10: S1=630.4+/-1.4 s, S2=632.6+/-2.6 s | S1-S2: dtau=-2.2+/-3.0 s, dG=+5.52+/-7.39 us^-1 (+0.75 sig stat)
  Pooled across crystals (stat-only; S3+4 withdrawn as finding due to X2 dominance + systematics):
    S1=628.64+/-0.79 s (chi2/dof=3.41/2) | S2=630.88+/-0.90 s (chi2/dof=2.46/2) | S3+4=619.66+/-2.29 s (chi2/dof=2.85/3)
    X2 inverse-variance weight share: 92.3% of pooled S3+4; 31.6% of pooled S1 vs 67.5% of pooled S2 (35.9% X2 shift leakage in pooled S1-S2)

1.2 Site 1 vs. Site 2 differential bounds (stat-only vs. uncancelled efficiency/baseline systematic):
  Within-crystal paired (cancels crystal-wide shifts): dtau(S1-S2) = -2.74 +/- 1.28 s, dG = +6.92 +/- 3.23 us^-1 (+2.14 sig stat, chi2/dof=3.10/2, PDG S=1.25 => stat-PDG 95% <= 14.81 us^-1, 0.93%)
  [stat-only (NOT sys-inclusive)]: paired 95% |dG| <= 13.25 us^-1 (0.84%) | pooled 95% |dG| <= 11.57 us^-1 (0.73%)
  [stat + 1s uncancelled sys    ]: paired 95% |dG| <= 14.95 us^-1 (0.94%) | pooled 95% |dG| <= 13.36 us^-1 (0.84%)
  [stat + 2s uncancelled sys    ]: paired 95% |dG| <= 18.65 us^-1 (1.18%) | pooled 95% |dG| <= 17.17 us^-1 (1.08%)
  [stat + 3s uncancelled sys    ]: paired 95% |dG| <= 23.03 us^-1 (1.45%) | pooled 95% |dG| <= 21.61 us^-1 (1.36%)
  [stat + 5s uncancelled sys    ]: paired 95% |dG| <= 32.41 us^-1 (2.04%) | pooled 95% |dG| <= 31.06 us^-1 (1.96%)

1.3 Concentration slope dGamma/dn_Th (X2=45% eff vs C10/C13>94% eff -> X2 eff shift does NOT cancel):
  Per-site stat-only reference (2509.00041 conc): +0.71+/-0.73 => 95% <= 2.15 us^-1/(10^18 cm^-3)
  Crystal-level S1+S2 [2509.00041 conc (0.4/0.8/5.0)]:
    stat-only   : slope=+0.16+/-0.68 => 95% <= 1.50 us^-1/(10^18 cm^-3) (at 5e18: < 0.47%)
    sys_X2=1.5s : slope=+0.25+/-1.10 => 95% <= 2.40 us^-1/(10^18 cm^-3) (at 5e18: < 0.76%)
    sys_X2=3.0s : slope=+0.52+/-1.83 => 95% <= 4.11 us^-1/(10^18 cm^-3) (at 5e18: < 1.29%)
    sys_X2=5.0s : slope=+1.12+/-2.85 => 95% <= 6.70 us^-1/(10^18 cm^-3) (at 5e18: < 2.11%)
  Crystal-level S1+S2 [2610.04205 conc (0.3/0.8/4.0)]:
    stat-only   : slope=+0.25+/-0.87 => 95% <= 1.96 us^-1/(10^18 cm^-3) (at 4e18: < 0.49%)
    sys_X2=1.5s : slope=+0.43+/-1.39 => 95% <= 3.16 us^-1/(10^18 cm^-3) (at 4e18: < 0.80%)
    sys_X2=3.0s : slope=+0.94+/-2.29 => 95% <= 5.43 us^-1/(10^18 cm^-3) (at 4e18: < 1.37%)
    sys_X2=5.0s : slope=+1.98+/-3.45 => 95% <= 8.74 us^-1/(10^18 cm^-3) (at 4e18: < 2.20%)

1.4 3-parameter decay-fit systematic sensitivity (p0*exp(-t/tau)+p2; 5400s vs 3600s; linear Fisher vs NL Poisson MLE):
  X2  S1/2 (T=5400s, S0=200 cps, B=1.0 cps): 1% rate-dep eff residual -> dtau=+1.98 s (NL +1.99 s) | 0.05 cps 1800s drift -> dtau=+0.26 s (NL +0.26 s)
  X2  S3/4 (T=3600s, S0= 10 cps, B=1.0 cps): 1% rate-dep eff residual -> dtau=+2.57 s (NL +2.59 s) | 0.05 cps 1800s drift -> dtau=+2.88 s (NL +2.87 s)
  C13 S1/2 (T=5400s, S0=200 cps, B=0.3 cps): 1% rate-dep eff residual -> dtau=+1.88 s (NL +1.89 s) | 0.05 cps 1800s drift -> dtau=+0.29 s (NL +0.29 s)
  C13 S3/4 (T=3600s, S0=  3 cps, B=0.3 cps): 1% rate-dep eff residual -> dtau=+2.57 s (NL +2.59 s) | 0.05 cps 1800s drift -> dtau=+9.59 s (NL +9.53 s)

1.5 Global bulk CaF2 lifetime (6 expts): 629.90 +/- 0.56 s (chi2/dof=10.16/5, PDG S=1.43 => +/-0.80 s; sys-inclusive 630.0 +/- 3.0 s)
    Natural radiative FWHM = 1/(2*pi*tau_c) = 0.2526 mHz, T_2_max = 2*tau_c = 1260.0 s
Common-mode radiative branching ratio B_rad lower bounds (vs Yamaguchi 2024 T1/2 = 1400 +600/-300 s, cited in 2405.09577):
  Unconstrained MLE at F=n^3: B_hat = 1.242 (>1, constrained max at physical boundary B=1)
  Macroscopic M1 n^3 (n = 1.585 +/- 0.005)    | F=3.982+/-0.038 | Bay90>=0.55 (asym>=0.52, Bay95>=0.45, Prof90>=0.73) | Split-tau>=0.72 | Gnr<=7.22e-4 s^-1
  M1 n^3 + +/-15% EB/local-field check        | F=3.982+/-0.597 | Bay90>=0.53 (asym>=0.51, Bay95>=0.44, Prof90>=0.71) | Split-tau>=0.68 | Gnr<=7.40e-4 s^-1
  E1 Lorentz-cavity stress-test (+/-5%)       | F=3.586+/-0.179 | Bay90>=0.54 (asym>=0.52, Bay95>=0.45, Prof90>=0.69) | Split-tau>=0.68 | Gnr<=7.30e-4 s^-1
  E1 empty-cavity stress-test (+/-5%)         | F=2.481+/-0.124 | Bay90>=0.47 (asym>=0.45, Bay95>=0.39, Prof90>=0.49) | Split-tau>=0.53 | Gnr<=8.46e-4 s^-1

==============================================================================
SECTION 2: ZERO-FIELD 19F SECOND-CUMULANT ESTIMATES ACROSS SITE 2 PROXIES
==============================================================================
Benchmark 1 — CaF2 19F NMR Van Vleck sqrt(M2) (a=5.463 A):
  [100]: 3.569 G (Bruce 1957: 3.60 G) | [110]: 2.195 G (2.22 G) | [111]: 1.475 G (1.50 G)

Benchmark 2 — Kazakov (2012) Eq. (71) algebraic verification (alpha=1, H^2=48.5 G^2, tc=15 us, eta=0):
  <1e-12 algebraic match: Line b=244.95 Hz (Kaz: 251), a=81.76 (84), d=105.99 (108), e=153.47 (158)

EFG-frame-intrinsic Site 2 Kramers doublet moments (direct diagonalization; eta=0.59163, mu_g=+0.366, mu_e=-0.378 mu_N):
  g_1/2: [0.07403 0.33282 0.04322] mu_N
  g_3/2: [0.13515 0.12175 0.1861 ] mu_N
  g_5/2: [0.01042 0.00853 0.36249] mu_N
  e_1/2: [-0.17469 -0.31578 -0.11247] mu_N
  e_3/2: [-0.07731 -0.06378 -0.36447] mu_N

Zero-field second-cumulant model estimates across ALL Site 2 structural proxies (Gaussian alpha=1.2533; shape bracket [Abragam 0.848x, Fine 1.253x]):
  Monomer 2607.12202 (71.5deg, exp cage): S6=24.009, B_rms=7.871 G, tau_f=[7.27 6.   7.33] us, het=[1.104 1.112 1.099] | Line b FWHM = 660.0--741.0 Hz (across 6 sym frames)
  Monomer 2607.12202 (71.5deg, unexp)   : S6=26.235, B_rms=8.228 G, tau_f=[7.18 5.89 7.24] us, het=[1.105 1.119 1.104] | Line b FWHM = 720.1--799.3 Hz (across 6 sym frames)
  Monomer angle test (90deg, exp cage)  : S6=24.009, B_rms=7.871 G, tau_f=[7.1  7.08 7.65] us, het=[1.051 1.066 1.044] | Line b FWHM = 689.0--764.0 Hz (across 6 sym frames)
  Monomer angle test (90deg, unexp)     : S6=26.235, B_rms=8.228 G, tau_f=[7.   6.98 7.55] us, het=[1.051 1.068 1.046] | Line b FWHM = 751.5--818.9 Hz (across 6 sym frames)
  Legacy 2610.39288 S8 (70.8deg, unexp) : S6=26.206, B_rms=8.224 G, tau_f=[7.17 5.85 7.23] us, het=[1.108 1.122 1.108] | Line b FWHM = 718.0--796.0 Hz (across 6 sym frames)
  Unrelaxed C2v + 2Fi- (2.726A, 90deg)  : S6=22.639, B_rms=7.644 G, tau_f=[8.19 8.19 8.56] us, het=[1.023 1.033 1.022] | Line b FWHM = 786.0--803.4 Hz (across 6 sym frames)
  Dimer D211 2612.12630 (r=2.32,t=0.18) : S6=26.178, B_rms=8.219 G, tau_f=[7.77 7.63 7.6 ] us, het=[1.032 1.036 1.036] | Line b FWHM = 848.0--849.1 Hz (across 4 sym frames)
  Dimer D211 check (r=2.35, t=0.25)     : S6=25.607, B_rms=8.129 G, tau_f=[7.88 7.63 7.56] us, het=[1.04  1.043 1.044] | Line b FWHM = 831.1--832.5 Hz (across 4 sym frames)
  Bare lattice proxy (pristine O_h)     : S6=20.639, B_rms=7.298 G, tau_f=[10.04 10.04 10.04] us, het=[1. 1. 1.] | Line b FWHM = 878.5--878.5 Hz (across 2 sym frames)
  Frozen Site 1 F_90 (eta=0, C3v EFG)   : S6=26.155, B_rms=8.216 G, tau_f=[7.76 7.76 7.5 ] us | Line b FWHM = 871.8 Hz, Line a = 388.9 Hz

Representative zero-field polarization-resolved model estimates (Lines a-e):
  Monomer 2607.12202 (exp cage, z=[001],y=[110]):
    Line b (5/2->3/2): avg=660.2 Hz (T2=0.48 ms) | x:656.9Hz(s=0.1519), y:664.0Hz(s=0.1754)
    Line a (3/2->1/2): avg=392.2 Hz (T2=0.81 ms) | x:158.8Hz(s=0.0444), y:483.1Hz(s=0.1321), z:186.5Hz(s=0.0079)
    Line c (1/2->1/2): avg=596.8 Hz (T2=0.53 ms) | x:550.8Hz(s=0.1135), y:91.5Hz(s=0.0080), z:645.9Hz(s=0.1883)
    Line d (3/2->3/2): avg=433.9 Hz (T2=0.73 ms) | x:87.0Hz(s=0.0102), y:105.4Hz(s=0.0065), z:476.7Hz(s=0.1323)
    Line e (1/2->3/2): avg=348.2 Hz (T2=0.91 ms) | x:294.8Hz(s=0.0110), y:433.5Hz(s=0.0099), z:249.3Hz(s=0.0026)
  Dimer D211 2612.12630 (+10.7 deg, y=in):
    Line b (5/2->3/2): avg=848.0 Hz (T2=0.38 ms) | x:844.0Hz(s=0.1519), y:852.6Hz(s=0.1754)
    Line a (3/2->1/2): avg=484.3 Hz (T2=0.66 ms) | x:202.3Hz(s=0.0444), y:594.9Hz(s=0.1321), z:220.1Hz(s=0.0079)
    Line c (1/2->1/2): avg=741.7 Hz (T2=0.43 ms) | x:688.3Hz(s=0.1135), y:106.0Hz(s=0.0080), z:800.8Hz(s=0.1883)
    Line d (3/2->3/2): avg=548.7 Hz (T2=0.58 ms) | x:109.8Hz(s=0.0102), y:126.9Hz(s=0.0065), z:603.2Hz(s=0.1323)
    Line e (1/2->3/2): avg=440.8 Hz (T2=0.72 ms) | x:376.1Hz(s=0.0110), y:546.5Hz(s=0.0099), z:313.2Hz(s=0.0026)

==============================================================================
SECTION 2.4: SMALL-CLUSTER MANY-BODY ED BENCHMARKS (SCOPE & LIMITS)
==============================================================================
ED-1 — Zero-field bath kurtosis & 512x512 coupled ED (distorted 8-F cube, NO interstitials; all pols, Lines b & a):
  Distorted 8-F cube (N=8, dim=256)     : tau_f=[15.42 15.41 15.44] us | kurtosis M4/M2^2=[2.96 2.95 2.96] | int_0^50us C(t)dt / (alpha_Gau*tau_f) = [1.02 1.02 1.02]x
    Line b (5/2->3/2) pol=x (s=0.1519) ED/GaussCum: 40us:0.8976/0.8977 | 100us:0.7052/0.7110 | 150us:0.5786/0.5853 | 200us:0.4818/0.4818 | 300us:0.3745/0.3265
    Line b (5/2->3/2) pol=y (s=0.1754) ED/GaussCum: 40us:0.8966/0.8968 | 100us:0.7025/0.7085 | 150us:0.5752/0.5821 | 200us:0.4781/0.4783 | 300us:0.3715/0.3228
    Line a (3/2->1/2) pol=x (s=0.0444) ED/GaussCum: 40us:0.9746/0.9745 | 100us:0.9185/0.9215 | 150us:0.8708/0.8796 | 200us:0.8261/0.8395 | 300us:0.7469/0.7648
    Line a (3/2->1/2) pol=y (s=0.1321) ED/GaussCum: 40us:0.9262/0.9269 | 100us:0.7757/0.7866 | 150us:0.6648/0.6860 | 200us:0.5742/0.5982 | 300us:0.4534/0.4550
    Line a (3/2->1/2) pol=z (s=0.0079) ED/GaussCum: 40us:0.9724/0.9723 | 100us:0.9116/0.9151 | 150us:0.8603/0.8699 | 200us:0.8119/0.8270 | 300us:0.7275/0.7474

ED-2 — Zero-field bath kurtosis & 2048x2048 ED WITH interstitials (N=10 first-shell clusters):
  Monomer 10-F (8 host F + 2 Fi-, C2v)  : tau_f=[8.66 6.62 8.81] us | kurtosis M4/M2^2=[3.92 3.43 4.08] | int_0^50us C(t)dt / (alpha_Gau*tau_f) = [1.51 1.56 1.43]x
  D211 10-F (7 host F + 3 triad F)      : tau_f=[9.57 9.33 9.32] us | kurtosis M4/M2^2=[3.22 3.35 3.35] | int_0^50us C(t)dt / (alpha_Gau*tau_f) = [1.29 1.32 1.32]x
    Monomer 10-F 2048x2048 Line b pol=x ED/GaussCum: 20us:0.9694/0.9706 | 50us:0.8857/0.9065 | 100us:0.7520/0.8088 | 150us:0.6415/0.7215 | 200us:0.5511/0.6437 | 300us:0.4155/0.5123
    Monomer 10-F 2048x2048 Line b pol=y ED/GaussCum: 20us:0.9691/0.9703 | 50us:0.8844/0.9056 | 100us:0.7493/0.8069 | 150us:0.6378/0.7190 | 200us:0.5467/0.6407 | 300us:0.4107/0.5087

ED-3 — N=10 finite-field secular ED (Mz-block diagonalization, max block 252x252; FID & Hahn Echo):
  Monomer 10-F, B0||[001] (v=0.727)   : tau=38.9 us, Mz-static=20.0% | 50us: FID=0.967(cum 0.968), Echo=0.998 ; 150us: FID=0.780(cum 0.844), Echo=0.964 ; 300us: FID=0.411(cum 0.682), Echo=0.903
  Monomer 10-F, B0||[110] (v=0.727)   : tau=49.1 us, Mz-static= 4.8% | 50us: FID=0.872(cum 0.876), Echo=0.995 ; 150us: FID=0.353(cum 0.456), Echo=0.896 ; 300us: FID=0.063(cum 0.158), Echo=0.602
  Monomer 10-F, Transv [110] (v=0.055): tau=49.1 us, Mz-static= 4.8% | 500us: FID=0.950(cum 0.982), Echo=0.991 ; 2000us: FID=0.584(cum 0.924), Echo=0.941 ; 4000us: FID=0.349(cum 0.852), Echo=0.898
  D211 10-F, Transv [01-1] (v=0.055)  : tau=30.0 us, Mz-static= 0.0% | 500us: FID=0.973(cum 0.990), Echo=0.990 ; 2000us: FID=0.799(cum 0.958), Echo=0.934 ; 4000us: FID=0.534(cum 0.918), Echo=0.900

==============================================================================
SECTION 3: HIGH-FIELD NON-MARKOVIAN MODEL, ECHO/CPMG-N & VUV RABI LIMIT
==============================================================================
Site 2 Line b longitudinal differential moment |m_e,z - m_g,z| = 0.72696 mu_N
Pristine O_h high-field model (N_in=160, R=9.6 A, Gaussian bath; 4x4 CCE-2 verified to <1e-12):
  B0 || [100]: sqrt(M2)/2pi=  452 Hz, tau_flip= 32.0 us, kappa=0.091 | FID=3.115 ms, Echo(cum)=3.166 ms, Echo(CCE2)=0.435 ms | CPMG-4=3.319 ms, CPMG-16=3.932 ms, CPMG-64=6.371 ms
  B0 || [110]: sqrt(M2)/2pi= 1634 Hz, tau_flip= 43.0 us, kappa=0.442 | FID=0.210 ms, Echo(cum)=0.279 ms, Echo(CCE2)=0.160 ms | CPMG-4=0.470 ms, CPMG-16=1.181 ms, CPMG-64=3.638 ms
  B0 || [111]: sqrt(M2)/2pi= 1869 Hz, tau_flip= 58.0 us, kappa=0.682 | FID=0.146 ms, Echo(cum)=0.235 ms, Echo(CCE2)=0.172 ms | CPMG-4=0.467 ms, CPMG-16=1.335 ms, CPMG-64=4.356 ms
VUV M1 optical CPMG check (148.38 nm, n=1.585, tau=630 s, Line b M1 BR=0.6550, optimal circ. pol.):
  10 uW CW at w0=50 um (I=0.255 W/cm^2) => f_Rabi = 14.5 Hz (t_pi = 34.5 ms)
  Optical CPMG threshold (t_pi=10 us < tau_flip, f_Rabi=50 kHz): I = 3.04e+06 W/cm^2 (linear y-pol: 5.67e+06 W/cm^2; infeasible CW)

==============================================================================
SECTION 4: TRANSVERSE QUENCHING & 3D ZEFOZ (INTRINSIC + PROXY RANGES)
==============================================================================
4.1 EFG-frame-intrinsic Site 2 nuclear spin-Hamiltonian results (direct diagonalization from measured Q*Vzz, eta, mu_g, mu_e):
  Line b B0=0.05T || y_EFG: fZg=  6.5 kHz, fZe= 48.6 kHz (T1 supp=8.3e-01) | br0: |v|=0.0552 mu_N (s=0.0761) | br1: |v|=0.0723 mu_N (s=0.0877)
  Line b B0=0.25T || y_EFG: fZg= 32.5 kHz, fZe=243.1 kHz (T1 supp=9.1e-03) | br0: |v|=0.0551 mu_N (s=0.0761) | br1: |v|=0.0724 mu_N (s=0.0876)
  Line b B0=0.50T || y_EFG: fZg= 65.0 kHz, fZe=486.1 kHz (T1 supp=6.9e-09) | br0: |v|=0.0550 mu_N (s=0.0762) | br1: |v|=0.0725 mu_N (s=0.0876)
  Line b B0=1.00T || y_EFG: fZg=130.1 kHz, fZe=972.2 kHz (T1 supp=2.4e-33) | br0: |v|=0.0548 mu_N (s=0.0763) | br1: |v|=0.0727 mu_N (s=0.0875)
  Line c (B0=0.25T || y_EFG): |v|=0.0169 mu_N (s=0.0039, fZg=1268 kHz)
  Line a (B0=0.25T || x_EFG): |v|=0.0410 mu_N (s=0.0225, fZg=515 kHz)
  3D ZEFOZ Line e (ig=0->ie=2, B0 || x_EFG, 150K EFG): B0* = 0.3979 T (1-sig moment box [0.052, 0.743] T)
    |grad nu_e(B0*)| = 5.41e-07 Hz/T | K_diag = (+62.69, +27670.3, -32420.3) kHz/T^2
    s = 0.00567 (100% x-pol), fZg = 449.2 kHz, fZe = 469.0 kHz, f_F = 15.95 MHz (AC-Zeeman <= 8.6e-04)
    EFG sensitivity (+1sig QVg/QVe/eta): +4.5 uT / +4.7 uT / +1.73 mT | partner transfer below r_crit=0.9891 (293K br 1->3: B0*=0.2832 T)
    4K Debye-T^4 EFG extrap (eta=0.5978): B0*=0.6148 T, K_diag=(+62.19, +18216.8, -20737.8) kHz/T^2 (2.4x smaller K_trans^2)
    High-field scan note: weak Line b (4->2, B0||z) ZEFOZ at B0*=4.98 T (s=1.52e-04)

4.2 High-field parallel K_hf = FWHM_19F / (v_eff/mu_N)^2 [Hz/mu_N^2] (structural-proxy estimates):
  Pristine O_h:          [100]=195, [110]=3424, [111]=6042
  Monomer 2607.12202:    [010]=1853 (9.5x vs pristine [100]), [001]=926, [110]=3119
  Dimer D211 2612.12630: [100]=1887 (9.7x vs pristine [100]), [01-1]=2118

4.3 Finite-field 19F second-cumulant proxy brackets across Site 2 assignments & symmetry-allowed EFG frames:
  A1. Monomer 2607.12202 (exp cage, 6f) : b(B||z)=  490--1648 Hz | b(B||y)=2.81-- 9.45 Hz | c(B||y)=0.26--0.89 Hz | a(B||x)=1.56--5.25 Hz | ZEFOZ=0.64--1.07 mHz
    -> 3D proxy tolerances: Line b 2x-FWHM tol=0.20--0.54 deg (10.7deg=12.7--20.2 Hz) | Line c(15deg)=0.23--1.02 Hz | ZEFOZ<1Hz tol=0.71--1.15 deg
  A2. Monomer 2607.12202 (unexp, 6f)    : b(B||z)=  495--1767 Hz | b(B||y)=2.84--10.13 Hz | c(B||y)=0.27--0.95 Hz | a(B||x)=1.58--5.63 Hz | ZEFOZ=0.74--1.30 mHz
  A3. Angle test 90deg (exp cage, 6f)   : b(B||z)=  658--1372 Hz | b(B||y)=3.77-- 7.87 Hz | c(B||y)=0.35--0.74 Hz | a(B||x)=2.10--4.37 Hz | ZEFOZ=0.81--1.08 mHz
  A4. Angle test 90deg (unexp, 6f)      : b(B||z)=  668--1481 Hz | b(B||y)=3.83-- 8.49 Hz | c(B||y)=0.36--0.80 Hz | a(B||x)=2.13--4.72 Hz | ZEFOZ=0.92--1.33 mHz
  A5. Legacy 2610.39288 S8 (70.8deg)    : b(B||z)=  484-- 484 Hz | b(B||y)=10.21--10.21 Hz | c(B||y)=0.96--0.96 Hz | a(B||x)=4.86--4.86 Hz | ZEFOZ=1.26--1.26 mHz
  B1. Dimer D211 2612.12630 (4 C2/m f)  : b(B||z)=  778--1223 Hz | b(B||y)=6.42-- 8.59 Hz | c(B||y)=0.60--0.81 Hz | a(B||x)=3.57--4.78 Hz | ZEFOZ=0.69--1.20 mHz
    -> 3D proxy tolerances: Line b 2x-FWHM tol=0.24--0.26 deg (10.7deg=17.2--20.1 Hz) | Line c(15deg)=0.65--1.04 Hz | ZEFOZ<1Hz tol=0.73--0.85 deg
  B2. Dimer D211 triad check (r=2.35)   : b(B||z)=  563-- 985 Hz | b(B||y)=7.04-- 8.80 Hz | c(B||y)=0.66--0.83 Hz | a(B||x)=3.91--4.89 Hz | ZEFOZ=0.79--1.14 mHz
  C.  Bare lattice proxy (O_h, 3f)      : b(B||z)=  103--1810 Hz | b(B||y)=0.59--10.37 Hz | c(B||y)=0.06--0.97 Hz | a(B||x)=0.33--5.77 Hz | ZEFOZ=0.92--1.61 mHz

4.4 Explicit angle-sensitivity test (71.52 deg -> 90 deg at fixed r=2.296 A, z=[001], y=[110]):
  Zero-field Line b: 720.4 -> 751.5 Hz (+4.3%) | b(B||z): 495.4 -> 667.7 Hz (+34.8%) | b(B||y): 10.13 -> 8.49 Hz (-16.2%) | ZEFOZ: 1.26 -> 1.12 mHz (-11.2%)
  Isotropic full-field upper estimate on Line e ZEFOZ quadratic 19F FWHM: 15.56 mHz (T2 = 20.5 s)

==============================================================================
SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT MAGNETIC DIPOLAR BROADENING
==============================================================================
Assignment A (Monomer 2607.12202): intra-dimer Th-Th dipolar splitting = 0 Hz (isolated monomer).
Assignment B (Dimer D211 2612.12630, d=6.37 A along [211]):
  [211]-direction bond vector across 4 C2/m EFG frames: B0=0 Line b = 1.85--4.55 Hz | B0||y (0.5T) Line b = 0.081--0.168 Hz | Line e ZEFOZ = 0 Hz (1st order)
  Orientation-averaged rms splittings (2612.12630 distances; max aligned <= sqrt(5)x):
    Site 2 (D_211, 6.37 A)  : B0=0 Line b =  2.959 Hz | B0||y (0.5T) = 0.1501 Hz | ZEFOZ = 0 Hz
    Site 4 (D_200, 5.10 A)  : B0=0 Line b =  5.766 Hz | B0||y (0.5T) = 0.2924 Hz | ZEFOZ = 0 Hz
    Site 3 (D_01, 4.00 A)   : B0=0 Line b = 11.950 Hz | B0||y (0.5T) = 0.6061 Hz | ZEFOZ = 0 Hz
Statistical inter-dopant Anderson-Weiss dipolar FWHM (applies to both monomer & dimer):
  n_Th = 1e+17 cm^-3: Line b (B0||z) =  0.56 mHz | Line b (B0||y) = 0.033 mHz
  n_Th = 1e+18 cm^-3: Line b (B0||z) =  5.59 mHz | Line b (B0||y) = 0.331 mHz
  n_Th = 4e+18 cm^-3: Line b (B0||z) = 22.37 mHz | Line b (B0||y) = 1.326 mHz

==============================================================================
SECTION 6: PHONON MODEL ESTIMATES (SOD, RAMAN, T_1Q) & SITE-1 HOPPING
==============================================================================
6.1 Second-Order Doppler (SOD) motional narrowing (Brout-Visscher LDOS sum rule = 1.00000000, T_res = 136 K):
  T=  4.0 K: Kazakov static=  4.00 Hz | Debye=9.24e-19 Hz | Th/Ca defect=3.74e-17 Hz (narrowing 1.07e+17x)
  T= 20.0 K: Kazakov static= 19.99 Hz | Debye=7.22e-14 Hz | Th/Ca defect=3.20e-11 Hz (narrowing 6.24e+11x)
  T= 40.0 K: Kazakov static= 39.98 Hz | Debye=8.97e-12 Hz | Th/Ca defect=7.99e-10 Hz (narrowing 5.01e+10x)
  T= 77.0 K: Kazakov static= 76.96 Hz | Debye=4.54e-10 Hz | Th/Ca defect=5.35e-09 Hz (narrowing 1.44e+10x)
  T=195.0 K: Kazakov static=194.90 Hz | Debye=1.38e-08 Hz | Th/Ca defect=4.23e-08 Hz (narrowing 4.61e+09x)
  T=293.0 K: Kazakov static=292.85 Hz | Debye=3.83e-08 Hz | Th/Ca defect=9.76e-08 Hz (narrowing 3.00e+09x)

Benchmark 3 & 4 — McCumber-Sturge ruby R1 = 632 cm^-1 (exp 544); Van Kranendonk (E_eff=200):
  23Na:NaCl 0.034 s^-1 (exp 0.083) | 79Br:CsBr 33.4 s^-1 (exp 12.3) | 127I:CsI 64.3 s^-1 (exp 100)

6.2-6.3 Phonon Broadening Budget vs T (V_lig=55 V/A^2=V_zz/2; S_c(260K)=17.2, S_e(260K)=45.8 kHz/K):
   T(K) |  eta_d |   Ram b<= |   Ram e<= |      T1Q FWHM [lo,hi] (Hz) | |dnu_e/dT|
    4.0 |  1.24x |  7.48e-10 |  6.97e-09 | 1.10e-09 [4.1e-10,2.7e-09] |   2.07e+00
   20.0 | 13.58x |  6.40e-04 |  5.96e-03 | 9.44e-04 [3.5e-04,2.3e-03] |   2.59e+02
   40.0 |  2.73x |  1.59e-02 |  1.49e-01 | 2.35e-02 [8.8e-03,5.7e-02] |   2.06e+03
   77.0 |  1.00x |  2.96e-01 |  2.76e+00 | 4.37e-01 [1.6e-01,1.0e+00] |   1.19e+04
  150.0 |  1.00x |  4.17e+00 |  3.89e+01 | 6.16e+00 [2.3e+00,1.5e+01] |   3.29e+04
  195.0 |  1.00x |  8.98e+00 |  8.37e+01 | 1.33e+01 [5.0e+00,3.2e+01] |   4.00e+04
  293.0 |  1.00x |  2.50e+01 |  2.33e+02 | 3.69e+01 [1.4e+01,8.8e+01] |   4.76e+04

6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403, Line b):
  Below frozen 19F floor (872 Hz): T < 70.8 K | < 1 Hz: T < 53.9 K | < 0.2526 mHz rad limit: T < 41.7 K

==============================================================================
SECTION 7: MODEL-ESTIMATED COHERENCE & QPN STABILITY RANGES (N_eff = 10^12)
==============================================================================
  Operating regime (model est.; #1 exp, #8 rad lim)    |         FWHM (Hz) |          T_2 (ms) |    QPN(1s) [Ramsey] |         QPN+10s LIQ
  1. Current EFG-inhom (C10 Line b, exp)               |          2.86e+04 |           0.01113 |            5.51e-20 |            7.38e-17
  2a. Zero-field Line b — Monomer 2607.12202 (6f)      |          660--741 |       0.43--0.482 |  8.36e-21--8.86e-21 |  1.70e-18--1.91e-18
  2b. Zero-field Line b — Dimer D211 2612.12630 (4f)   |          848--849 |      0.375--0.375 |  9.48e-21--9.49e-21 |  2.19e-18--2.19e-18
  3a. Transv B0||y Line b, 195K (Monomer+T1Q mid+rad)  |        16.1--22.7 |          14--19.8 |  1.30e-21--1.55e-21 |  4.15e-20--5.86e-20
  3b. Transv B0||y Line b, 195K (D211+T1Q mid+rad)     |        19.7--21.8 |        14.6--16.2 |  1.44e-21--1.52e-21 |  5.08e-20--5.64e-20
  4a. Transv B0||y Line b, <=20K (Monomer+T1Q+rad)     |        2.81--9.45 |         33.7--113 |  5.46e-22--1.00e-21 |  7.27e-21--2.44e-20
  4b. Transv B0||y Line b, <=20K (D211+T1Q+rad)        |        6.42--8.59 |        37.1--49.6 |  8.25e-22--9.54e-22 |  1.66e-20--2.22e-20
  5a. Transv B0||y Line c, <=20K (Monomer+T1Q+rad)     |      0.265--0.889 |      358--1.2e+03 |  1.68e-22--3.07e-22 |  7.04e-22--2.31e-21
  5b. Transv B0||y Line c, <=20K (D211+T1Q+rad)        |      0.604--0.808 |          394--527 |  2.53e-22--2.93e-22 |  1.58e-21--2.11e-21
  6a. ZEFOZ Line e 20K (Monomer+T1Q mid+rad)           |  0.00184--0.00226 | 1.41e+05--1.73e+05 |  1.40e-23--1.55e-23 |  1.48e-23--1.66e-23
  6b. ZEFOZ Line e 20K (D211+T1Q mid+rad)              |   0.00189--0.0024 | 1.33e+05--1.69e+05 |  1.41e-23--1.59e-23 |  1.49e-23--1.71e-23
  7a. ZEFOZ Line e 4K (Monomer 2nd-ord 19F+rad)        | 0.000897--0.00132 | 2.41e+05--3.55e+05 |  9.75e-24--1.18e-23 |  1.00e-23--1.23e-23
  7b. ZEFOZ Line e 4K (D211 2nd-ord 19F+rad)           | 0.000941--0.00145 | 2.19e+05--3.38e+05 |  9.98e-24--1.24e-23 |  1.03e-23--1.30e-23
  7c. ZEFOZ Line e 4K (iso full-field 19F+rad)         |           0.01581 |         2.014e+04 |            4.09e-23 |            5.78e-23
  8.  Radiative T1 limit (2*tau_rad = 1260 s)          |         0.0002526 |          1.26e+06 |            5.17e-24 |            5.22e-24

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 23.12 s
==============================================================================
```

## Sources

**Primary arXiv sources (20 verified):**
1. Kazakov et al., *Performance of a 229 Thorium solid-state nuclear clock*, NJP 14, 083019 (2012), arXiv:1204.3268.
2. Kraemer et al., *Observation of the radiative decay of the 229Th nuclear clock isomer*, Nature 617, 706 (2023), arXiv:2209.10276.
3. Hiraki et al., *Controlling 229Th isomeric state population in a VUV transparent crystal*, Nat. Commun. 15, 5536 (2024), arXiv:2405.09577.
4. Zhang et al., *Frequency ratio of the 229mTh nuclear isomeric transition and the 87Sr atomic clock*, Nature 633, 63 (2024), arXiv:2406.18719.
5. Higgins et al., *Temperature sensitivity of a Thorium-229 solid-state nuclear clock*, PRL 134, 113801 (2025), arXiv:2409.11590.
6. Schaden et al., *Laser-Induced Quenching of the Th-229 Nuclear Clock Isomer in Calcium Fluoride*, PRR 7, L022036 (2025), arXiv:2412.12339.
7. Guan et al., *X-ray-induced quenching of the 229Th clock isomer in CaF2*, PRL 136, 013203 (2026), arXiv:2505.03852.
8. Ooi et al., *Frequency reproducibility of solid-state Th-229 nuclear clocks*, Nature 650, 72 (2026), arXiv:2507.01180.
9. Hiraki et al., *Laser Mössbauer spectroscopy of 229Th*, Science 393, 795 (2026), arXiv:2509.00041.
10. Toscani De Col et al., *A thorium-229 optical nuclear clock with feedback loop*, Nature 658, 897 (2026), arXiv:2606.04997.
11. Huang et al., *A nuclear clock synchronized to 229Th*, Nature 658, 903 (2026), arXiv:2606.08870.
12. Derevianko, Elwell & Hudson, *Colloquium: Nuclear clocks* (2026), arXiv:2606.11048.
13. Rehn et al., *Defect assignment of the clock site in 229Th:CaF2*, PRL 137, 273001 (2026), arXiv:2607.12202.
14. Elskens et al., *Exploring alpha- and beta-decay-induced quenching of the 229Th nuclear-clock isomer in solid-state hosts* (2026), arXiv:2607.21245.
15. Guan et al., *Defect Dynamics and Isomer Quenching in 229Th:CaF2 Crystals* (2026), arXiv:2609.38843.
16. K. Li et al., *Origin of the inhomogeneous linewidth in a solid state 229Th:CaF2 nuclear clock* (2026), arXiv:2610.04205.
17. Y. Li et al., *Th4+ ion cluster structures and electric field gradients in 229Th:CaF2* (2026), arXiv:2610.39288.
18. Wang & Zhao, *Identification of the thorium defect sites in 229Th:CaF2 nuclear clocks* (2026), arXiv:2612.12630.
19. Pimon et al., *Thermal collapse and dynamical narrowing of a Th-229 nuclear clock transition in Calcium Fluoride* (2026), arXiv:2612.15403.
20. Schaden et al., *Suppression of laser damage in Th:CaF2 for solid-state nuclear clocks* (2026), arXiv:2612.38708.

**Secondary benchmarks:** Yamaguchi et al., Nature 629, 62 (2024); Tiedau et al., PRL 132, 182501 (2024); Porsev et al., PRL 127, 253001 (2021); Van Vleck (1948); Bruce (1957); Abragam (1961); Fine (2005); Brout & Visscher (1962); Dawber & Elliott (1963); McCumber & Sturge (1963); Van Kranendonk (1954); Wikner et al. (1960).

## Comparison with known results

- **Earlier PC-334 submissions**: Only issue `#11544` (our prior draft, updated here); 0 other PC-334 submissions.
- **Comparison against published literature (Dec 2026)**:

| Quantity | Published (Dec 2026) | This Work (Re-analysis & Model Estimates) | Open Status |
| :--- | :--- | :--- | :--- |
| Common-mode $B_{\rm rad}$ (90% CL) | $\ge 0.45$ / $\ge 0.37$ (`2405.09577`) | $\ge 0.55$ ($n^3$, $\ge 0.73$ prof-lik); $\ge 0.53$ ($\pm 15\%$ EB); $\ge 0.47$ (E1 empty) | Sub-% $B_{\rm rad}$ open |
| Site & conc. quenching (`2509.00041`) | "no clear discrepancies"; $\sim 10^{-5}$ self-rad (`2607.21245`) | **Sites 3+4 shortening withdrawn** (X2 92.3% wt, C13 $+0.76\sigma$ stat); paired S1-S2 $\le 13.25$ $\mu$s$^{-1}$ (0.84% **stat-only**), **14.95-32.41** (1-5 s sys); $\lvert d\Gamma/dn_{\rm Th}\rvert\le 1.50$ $\mu$s$^{-1}/(10^{18}$ cm$^{-3})$ (**stat-only**), **2.40-6.70** (1.5-5 s X2 sys) | Matched-eff. lifetimes open |
| Zero-field $^{19}$F FWHM (Site 2 Line $b$) | `1204.3268`: 502 Hz (old $\mu_e,\eta=0$); `2606.11048` $\lesssim 20$ kHz; `2610.04205` exp $\lesssim 5$ kHz | **Proxy model estimates** (all sym. frames, $[0.848,1.253]\times$): **660-741 Hz** (Monomer `2607.12202`), **848-849 Hz** (Dimer D$_{211}$ `2612.12630`); $N=8,10$ ED show kurtosis 3.2-4.1 & ~20-35% uncertainty | **Non-Markovian problem NOT resolved**; direct meas. open |
| High-field echo, CPMG & sweet spots | None published for $^{229}$Th:CaF$_2$ | $\frac{1}{32}C_2T^4$ echo; CW CPMG infeasible ($3.04\times 10^6$ W/cm$^2$); **EFG-intrinsic** transv. $\lvert v_{\rm eff}\rvert=0.0550\,\mu_N$ ($b$), 0.0169 ($c$), 3D ZEFOZ $e$ 0.3979 T $\hat{x}_{\rm EFG}$; **proxy est.**: $b(\hat{y})$ 2.81-9.45 / 6.42-8.59 Hz, $c$ 0.26-0.89 / 0.60-0.81 Hz, ZEFOZ 0.64-1.20 mHz (iso 15.56) | EFG axes, echo/RF & ZEFOZ demo open |
| Intra-dimer Th-Th | "a few hertz" (`2612.12630`) | **0 Hz** (Monomer `2607.12202`); **1.85-4.55 Hz** ($B_0=0$) $\to$ 0.081-0.168 Hz ($\hat{y}$) $\to$ 0 (ZEFOZ) (D$_{211}$) | Site 2 defect identity open |
| Phonons & QPN ($N_{\rm eff}=10^{12}$) | `1204.3268`: SOD 273 Hz, $T_{1Q}$ ~5-100 Hz; `2606.08870` $5\times 10^{-13}/\sqrt{\tau}$ | SOD $9.76\times 10^{-8}$ Hz (293 K); $T_{1Q}$ 13.3 [5-32] Hz (195 K) $\to 0.94$ mHz (20 K); model $T_2$ 0.375-0.482 ms ($B_0=0$) $\to$ 219-355 s (4 K ZEFOZ, $\sigma_y^{\rm QPN}\sim 10^{-23}$) | Direct $T_{1Q}(T)$ & $T_2$ meas. open |
