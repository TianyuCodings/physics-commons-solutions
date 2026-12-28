# PC-334: Decay channels and homogeneous linewidth of thorium-229 in clock crystals

## Result

For $^{229}\text{Th}$ doped into bulk $\text{CaF}_2$ clock crystals, we establish unified statistical bounds on radiative branching and dark/radiation-induced nonradiative decay rates (Part 1), resolve the non-Markovian $^{19}\text{F}$ spin-bath and phonon-broadening homogeneous linewidth budgets across realistic charge-compensated defect geometries (Part 2), identify transverse-field Kramers quenching and an exact 3D zero-first-order-Zeeman (ZEFOZ) clock point on Site 2, and determine the resulting fundamental coherence and quantum-projection-noise (QPN) stability limits:

1. **Radiative branching ratio and dark nonradiative decay bounds (Part 1, re-analysis of 2024–2026 lifetime data)**:
   - Combining six independent unquenched bulk $^{229}\text{Th:CaF}_2$ lifetime measurements yields $\tau_{\rm CaF_2} = 629.90 \pm 0.56_{\rm stat}\,\text{s}$ ($\chi^2/\text{dof} = 10.16/5$, PDG-scaled $\pm 0.80\,\text{s}$; conservative systematic-inclusive value $630.0 \pm 3.0\,\text{s}$), fixing the radiative natural linewidth at $\Gamma_{\rm rad}/(2\pi) = 0.2526\,\text{mHz}$ ($T_2^{\max} = 2\tau_{\rm rad} = 1260\,\text{s}$).
   - **Model-independent differential bounds** (independent of both the trapped-ion vacuum lifetime $\tau_{\rm vac}$ and the dielectric local-field factor $F_{M1}$) from Hiraki et al. (`2509.00041` Table 5 [Appendix]):
     - Site 1 ($\tau = 628.64 \pm 0.79\,\text{s}$) vs. Site 2 ($\tau = 630.88 \pm 0.90\,\text{s}$): $\Gamma_{\rm S1} - \Gamma_{\rm S2} = (+5.65 \pm 3.02)\,\mu\text{s}^{-1}$ ($+1.87\sigma$), bounding differential dark nonradiative quenching at $|\Delta\Gamma_{\rm nr}^{\rm S1-S2}| \le 11.57\,\mu\text{s}^{-1}$ ($< 0.73\%$ of $\Gamma_{\rm rad}$, conservative $95\%$ CL).
     - Concentration slope across C10/C13/X2 using `2509.00041` crystal concentrations ($0.4, 0.8, 5.0 \times 10^{18}\,\text{cm}^{-3}$, Sites 1+2 combined): $d\Gamma/dn_{\rm Th} = (+0.71 \pm 0.73)\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$, giving $|d\Gamma/dn_{\rm Th}| \le 2.15\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ ($95\%$ CL; sensitivity check with `2610.04205` nominal concentrations $0.3, 0.8, 4.0 \times 10^{18}\,\text{cm}^{-3}$ gives $+0.96 \pm 0.93$, $\le 2.79\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$), consistent with Elskens et al. (`2607.21245`) self-irradiation $\alpha/\beta$-quenching estimates.
     - **Previously unremarked Sites 3+4 lifetime shortening**: pooling compact dimers Site 3 ($618.23 \pm 4.94\,\text{s}$) and Site 4 ($620.05 \pm 2.59\,\text{s}$) yields $\tau_{\rm S3+4} = 619.66 \pm 2.29\,\text{s}$, decaying faster than Site 2 by $+28.70 \pm 6.39\,\mu\text{s}^{-1}$ ($+4.49\sigma$, $+1.81\%$, statistical errors only — indicating either a $\sim 1.8\%$ compact-dimer dark nonradiative/electronic-bridge channel or an acquisition-window/efficiency-correction systematic in `2509.00041` requiring direct experimental verification).
   - **Common-mode radiative branching lower bound** comparing $\tau_{\rm CaF_2} = 630.0 \pm 3.0\,\text{s}$ against the trapped-$^{229\mathrm{m}}\text{Th}^{3+}$ lifetime $T_{1/2}^{\rm vac} = 1400^{+600}_{-300}\,\text{s}$ ($\tau_{\rm vac} = 2020^{+866}_{-433}\,\text{s}$, Yamaguchi et al. 2024 as cited in `2405.09577` and `2606.11048`) using the decay-rate Gaussian likelihood ($\Gamma_{\rm vac} = 4.951^{+1.350}_{-1.485} \times 10^{-4}\,\text{s}^{-1}$, symmetrized $\pm 1.418 \times 10^{-4}\,\text{s}^{-1}$) and explicit M1 local-field sensitivity checks:
     - Macroscopic M1 relation $F_{M1} = n^3 = 3.982 \pm 0.038$ ($n = 1.585 \pm 0.005$): $B_{\rm rad} \ge 0.55$ ($90\%$ CL Bayesian flat prior on $[0, 1]$; $\ge 0.52$ with exact asymmetric rate errors; $\ge 0.73$ constrained one-sided $90\%$ exact profile likelihood; $\Gamma_{\rm nr} \le 7.22 \times 10^{-4}\,\text{s}^{-1}$).
     - Including conservative $\pm 15\%$ electronic-bridge/local-field uncertainty ($F_{M1} = 3.982 \pm 0.597$): $B_{\rm rad} \ge 0.53$ ($90\%$ CL Bayesian; $\ge 0.51$ asymmetric; $\ge 0.71$ exact profile likelihood; $\Gamma_{\rm nr} \le 7.40 \times 10^{-4}\,\text{s}^{-1}$).
     - Even under an extreme E1 empty-cavity stress-test ($F = 2.481 \pm 0.124$): $B_{\rm rad} \ge 0.47$ ($90\%$ CL Bayesian; $\ge 0.45$ asymmetric).

2. **Microscopic $^{19}\text{F}$ spin-bath homogeneous linewidth at zero and finite magnetic field (Part 2)**:
   - Replacing Kazakov et al. (`1204.3268`) Appendix A with measured nuclear moments ($\mu_g = +0.366(6)\,\mu_N$, $\mu_e = -0.378(8)\,\mu_N$ from `2606.11048` Table 1 — a $24.7\times$ increase in $\mu_e^2$), exact Site 2 Kramers $g$-tensors ($\eta = 0.59163(5)$ at $150\,\text{K}$ from `2409.11590`), exact 3D infinite-lattice non-secular bath moments evaluated in each defect's true EFG principal frame across four geometries (pristine $O_h$, unrelaxed $C_{2v} + 2\text{F}_i^-$, DFT-relaxed 98-atom $2\text{F}_i^-$ core from `2610.39288` Supplement, and schematic 10-coordinate $C_{3v}$ $\mathrm{F}_{90}$ from `2612.15403` / `2612.12630`), and validating against $512 \times 512$ exact many-body diagonalization (ED) of the $^{229}\text{Th} + {}^{19}\text{F}_8$ cube (agreeing with the Gaussian second cumulant to $< 0.007$ up to $150\,\mu\text{s} \approx 9.7\,\tau_{\rm flip}$):
     - At **$B_0 = 0$**, adding DFT-relaxed interstitial $2\text{F}_i^-$ increases $B_{\rm rms}$ by $+12.7\%$ ($7.298 \to 8.224\,\text{G}$, $+27\%$ in $B^2$) while accelerating $\tau_{\rm flip}^{\rm ZF}$ by $-28\text{--}42\%$ ($10.04 \to 5.85\text{--}7.23\,\mu\text{s}$ in the $C_{2v}$ EFG frame), yielding a net partial cancellation in $B_a^2 \tau_a$ ($178.3 \to [161.8, 145.7, 145.6]\,\text{G}^2\mu\text{s}$).
     - For **Site 2 Line $b$ ($5/2 \to 3/2$)** at $B_0 = 0$ (Gaussian bath $\alpha = \sqrt{\pi/2}$; shape bracket $[0.848\times, 1.253\times]$ across Abragam $\text{CaF}_2$ and Fine $\operatorname{sech}$): $\mathrm{FWHM}_{19\text{F}} = 718.3\,\text{Hz}$ ($T_2 = 0.44\,\text{ms}$) in the DFT-relaxed $2\text{F}_i^-$ $C_{2v}$ EFG frame ($718.0\,\text{Hz}$ cubic frame, $878.5\,\text{Hz}$ pristine $O_h$, $871.8\,\text{Hz}$ for frozen Site 1 $\mathrm{F}_{90}$ in its $C_{3v}$ EFG frame). Strong zero-field polarization selectivity appears on asymmetric lines (e.g., Site 2 Line $a$: $171.3\,\text{Hz}$ for $x$-pol vs. $516.2\,\text{Hz}$ for $y$-pol).
     - At **high magnetic field**, we prove the exact infinite-lattice short-time Hahn-echo theorem $\chi_{\rm echo}(T) = \frac{1}{32} C_2 T^4 + O(T^6)$, show that interstitial $2\text{F}_i^-$ ions break pristine $[100]$ magic-angle cancellation (raising parallel $K_{\rm hf}([010])$ by $9.6\times$ from $195$ to $1875\,\text{Hz}/\mu_N^2$), diagnose isolated-pair CCE-2 breakdown in the dense weak-coupling regime ($\kappa \ll 1$), and show that CW optical CPMG at $148.38\,\text{nm}$ requires $I \ge 3.04 \times 10^6\,\text{W/cm}^2$ to beat $\tau_{\rm flip}$ and is therefore experimentally infeasible, motivating static field engineering or RF $^{19}\text{F}$ NMR decoupling.
   - **Transverse-field Kramers quenching and exact 3D ZEFOZ point on Site 2** (evaluated with exact 3D vector secular coupling $\mathbf{v}_{\rm eff}\cdot\delta\mathbf{B}^{\rm sec}(\hat{\mathbf{b}})$ for both cubic-aligned EFG and $C_{2v}$-aligned EFG):
     - Applying $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$ ($B_0 \ge 0.25\,\text{T}$, suppressing intra-doublet $T_1$ flips exponentially) on **Site 2 Line $b$** ($T_0 = 195(5)\,\text{K}$ zero-shift clock line, `2507.01180`) quenches $|\mathbf{v}_{\rm eff}|$ from $0.7270\,\mu_N$ to $0.0550\,\mu_N$ (branch $0$, single-branch $s = 0.0762$, pair $0.152$), reducing $\mathrm{FWHM}_{19\text{F}}$ by $\sim 70\text{--}126\times$ vs. $B_0 = 0$ to **$5.68\,\text{Hz}$** ($T_2 = 56.0\,\text{ms}$, cubic EFG; **$10.21\,\text{Hz}$** for $C_{2v}$ EFG), with exact 3D $2\times$-FWHM angular alignment $\delta\theta \le 0.28^\circ$ [cub] / $0.36^\circ$ [$C_{2v}$] (even at the $10.7^\circ$ $\mathrm{D}_{211}$ canting angle under $\mathbf{B}_0 \parallel [010]$, branch $0$ retains $14.3\,\text{Hz}$ [cub] / $19.0\,\text{Hz}$ [$C_{2v}$] at $s = 0.0219$).
     - On **Site 2 Line $c$** ($1/2 \to 1/2$, $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$, $B_0 = 0.25\,\text{T}$), opposite-sign Kramers cancellation gives $|\mathbf{v}_{\rm eff}| = 0.0169\,\mu_N$, **$\mathrm{FWHM}_{19\text{F}} = 0.53\,\text{Hz}$** [cub] / **$0.96\,\text{Hz}$** [$C_{2v}$] ($T_2 = 0.60\,\text{s}$) with wide angular tolerance ($\delta\theta = 15^\circ \implies 0.48\,\text{Hz}$ [cub] / $1.04\,\text{Hz}$ [$C_{2v}$]).
     - On **Site 2 Line $e$** ($1/2 \to 3/2$, branch $0 \to 2$, $s = 0.00567$, $100\%$ $x$-polarized), an **exact 3D ZEFOZ point** ($\nabla_{\mathbf{B}}\nu_e \equiv \mathbf{0}$) exists at **$\mathbf{B}_0^* = 0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$** (robust across the full joint $\pm 1\sigma$ nuclear-moment box $[0.052, 0.743]\,\text{T}$), eliminating all first-order $^{19}\text{F}$ and $^{229}\text{Th}$–$^{229}\text{Th}$ magnetic broadening identically. Computing the exact spin-$1/2$ quadratic operator moments $(M_2^{\rm quad}, C_2^{\rm quad})$ (verified to $< 10^{-13}$ against 4-spin dense matrix commutators) yields a quadratic secular $^{19}\text{F}$ floor of **$1.68\,\text{mHz}$** ($T_{2,19\text{F}} = 189\,\text{s}$, cubic EFG; **$1.26\,\text{mHz}$**, $T_{2,19\text{F}} = 253\,\text{s}$ in $C_{2v}$ EFG; conservative isotropic upper bound $15.1\,\text{mHz}$, $21.1\,\text{s}$) within $\delta\theta \le 0.84^\circ$ [cub] / $0.68^\circ$ [$C_{2v}$] for $< 1\,\text{Hz}$.

3. **$^{229}\text{Th}$–$^{229}\text{Th}$ dipolar, phonon-broadening, Site-1 freeze-out, and fundamental coherence limits**:
   - **Intra-dimer and inter-dopant $^{229}\text{Th}$–$^{229}\text{Th}$ dipolar broadening**: For Wang & Zhao (`2612.12630`) $\mathrm{D}_{211}$ ($d = 6.37\,\text{\AA}$), orientation-averaged zero-field Line $b$ intra-dimer rms splitting is $2.96\,\text{Hz}$, which transverse-field quenching suppresses to **$0.150\,\text{Hz}$** (max aligned $\le \sqrt{5}\times$) and Line $e$ ZEFOZ eliminates to first order; Anderson–Weiss statistical inter-dopant broadening at $n_{\rm Th} = 10^{18}\,\text{cm}^{-3}$ is $\le 5.59\,\text{mHz}$ ($\le 0.331\,\text{mHz}$ under transverse field).
   - **Correction of Kazakov (2012) second-order Doppler (SOD) broadening**: Quantum two-phonon Raman motional narrowing in $\text{CaF}_2$ ($\Theta_D = 510\,\text{K}$), including the exact Brout–Visscher heavy-$^{229}\text{Th}$ quasi-local phonon resonance ($M_{\rm Th}/M_{\rm Ca} = 5.715$, $T_{\rm res} = 136\,\text{K}$), suppresses SOD homogeneous FWHM by **$3.00 \times 10^9\times$** at $293\,\text{K}$ from Kazakov's classical $292.9\,\text{Hz}$ down to **$9.76 \times 10^{-8}\,\text{Hz}$**.
   - **Two-phonon Raman EFG/monopole pure dephasing & Van Kranendonk $T_{1Q}(T)$**: Calibrating McCumber–Sturge Raman theory to measured `2409.11590` / `2507.01180` thermal slopes (Line $b$ uncancelled channel bound $15\,\text{kHz/K}$, Line $c$ $17.3\text{--}18.4\,\text{kHz/K}$, and Line $e$ $45.7\,\text{kHz/K}$ at $229\text{--}293\,\text{K}$) and Van Kranendonk $T_{1Q}(T)$ to $V_{\rm lig} = V_{zz}/2 = 55\,\text{V/\AA}^2$ (benchmarked against $^{23}\text{Na:NaCl}$, $^{79}\text{Br:CsBr}$, $^{127}\text{I:CsI}$) reveals that at $T_0 = 195\,\text{K}$, **quadrupole spin-lattice relaxation ($\mathrm{FWHM}_{T_{1Q}} \approx 13.3\,\text{Hz}$, bracket $5.0\text{--}32\,\text{Hz}$) becomes the dominant homogeneous bottleneck once $^{19}\text{F}$ is transversely quenched to $5.68\,\text{Hz}$**. Cooling to $T \le 20\,\text{K}$ freezes $T_{1Q}$ to $\approx 0.94\,\text{mHz}$ ($0.35\text{--}2.3\,\text{mHz}$) and freezes Raman pure dephasing below $0.64\,\text{mHz}$ on Line $b$ ($5.94\,\text{mHz}$ conservative $100\%$-Raman upper bound on Line $e$; $6.95\,\text{nHz}$ at $4\,\text{K}$), while suppressing the Line $e$ thermal shift slope to $|d\nu_e/dT| = 259\,\text{Hz/K}$ ($20\,\text{K}$) and **$2.07\,\text{Hz/K}$ at $4\,\text{K}$** ($1.0 \times 10^{-18}/\text{mK}$).
   - **Site 1 (O-center) hopping freeze-out** (`2612.15403`): Hopping drops below the frozen $^{19}\text{F}$ floor ($872\,\text{Hz}$) at $T < 70.8\,\text{K}$, below $1\,\text{Hz}$ at $T < 53.9\,\text{K}$, and below the radiative limit ($0.2526\,\text{mHz}$) at $T < 41.7\,\text{K}$.
   - **Fundamental coherence & QPN stability limits** ($N_{\rm eff} = 10^{12}$, including radiative $\mathrm{FWHM}_{\rm rad} = 0.2526\,\text{mHz}$ in all homogeneous regimes): Zero-field Site 2 Line $b$ yields $T_2 = 0.443\,\text{ms}$ ($\sigma_y^{\rm QPN}(1\,\text{s}) = 8.73 \times 10^{-21}$); transverse-field Line $b$ yields $T_2 \approx 16.8\,\text{ms}$ at $195\,\text{K}$ ($1.42 \times 10^{-21}$) and $56.0\,\text{ms}$ at $\le 20\,\text{K}$ ($7.76 \times 10^{-22}$); cryogenic Line $e$ ZEFOZ yields $T_2 \approx 111\,\text{s}$ at $20\,\text{K}$ ($1.75 \times 10^{-23}$) and **$T_2 \approx 165\,\text{s}$ at $4\,\text{K}$** ($1.43 \times 10^{-23}$, within $2.8\times$ of the ultimate radiative limit $5.17 \times 10^{-24}$ at $T_2 = 1260\,\text{s}$).

## Claim

partial result

## Which open part

Physics Commons problem PC-000334 asks to *"directly measure (1) the radiative branching ratio and any weak nonradiative/quenching decay rates in the absence and presence of ionizing radiation, and (2) the intrinsic homogeneous linewidth (...), and determine the resulting fundamental coherence limit on a solid-state $^{229}\text{Th:CaF}_2$ nuclear frequency reference."*

- **Open parts resolved theoretically and via statistical re-analysis here**:
  1. Tighter unified bounds on dark nonradiative decay rates (model-independent site-to-site and concentration-slope bounds at the $< 0.73\%$ and $\le 2.15\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ levels, identification of a $4.5\sigma$ statistical lifetime shortening in compact dimers Sites 3+4 in `2509.00041` Table 5, and conservative local-field-aware common-mode $B_{\rm rad}$ bounds vs. trapped-ion $\tau_{\rm vac}$).
  2. Resolution of the open non-Markovian $^{19}\text{F}$ spin-bath dephasing problem explicitly identified in Derevianko, Elwell & Hudson (`2606.11048`, Oct 2026), updating and replacing Kazakov et al. (`1204.3268`) across actual charge-compensated crystal geometries in their true EFG principal frames and validating with exact $512 \times 512$ many-body diagonalization.
  3. Discovery and quantitative 3D-vector characterization of transverse-field Kramers quenching (Site 2 Lines $b, c, a$) and the exact 3D ZEFOZ clock point on Site 2 Line $e$ (with exact spin-$1/2$ quadratic operator moments), plus the complete $^{229}\text{Th}$–$^{229}\text{Th}$ dipolar, phonon (SOD, line-resolved two-phonon Raman EFG/monopole, Van Kranendonk $T_{1Q}$), Site-1 hopping freeze-out, and fundamental coherence / QPN stability limits.
- **Open parts that strictly remain experimental (requiring physical laboratory measurements)**:
  1. Direct absolute sub-percent measurement of $B_{\rm rad}$ in bulk $^{229}\text{Th:CaF}_2$ (e.g., via calibrated resonant VUV/X-ray excitation-fluorescence accounting or a sub-percent trapped-ion $\tau_{\rm vac}$ measurement paired with an *ab initio* crystal electronic-bridge calculation), and experimental discrimination of whether the $1.8\%$ Sites 3+4 lifetime shortening in `2509.00041` is physical dark quenching/electronic-bridge enhancement or an acquisition-window/background/efficiency-correction systematic.
  2. Direct inhomogeneity-insensitive experimental measurement of the intrinsic homogeneous linewidth of Site 2 (or frozen Site 1 below $70\,\text{K}$) — e.g., via nuclear forward-scattering coherence lifetime, spectral hole burning, photon echo, or RF-EIT (`2610.04205`) — and direct measurement of $T_{1Q}(T)$ in $^{229}\text{Th:CaF}_2$.

## Derivation

### 1. Radiative Branching Ratio and Dark / Radiation-Induced Quenching Bounds

Following the first direct observation of $^{229\mathrm{m}}\text{Th}$ VUV radiative decay in fluorides (`2209.10276`), the total excited-state decay rate of $^{229\mathrm{m}}\text{Th}$ in a bulk crystal under irradiation is
$$\Gamma_{\rm obs}(s, n_{\rm Th}, T, \Phi) = \Gamma_{\rm rad}^{\rm med}(s) + \Gamma_{\rm nr}^{\rm dark}(s, n_{\rm Th}, T) + \Gamma_{\rm Q}^{\rm irrad}(s, T, \Phi), \qquad \Gamma_{\rm rad}^{\rm med} = F_{M1}\, \Gamma_{\rm rad}^{\rm vac} = \frac{F_{M1}}{\tau_{\rm vac}},$$
where $s \in \{\text{S1}, \text{S2}, \text{S3}, \text{S4}\}$ labels the microscopic site, $B_{\rm rad} \equiv \Gamma_{\rm rad}^{\rm med}/\Gamma_{\rm obs} \in (0, 1]$, and $F_{M1}$ is the dielectric radiative enhancement factor.

#### 1.1 Model-Independent Differential Bounds (Zero $\tau_{\rm vac}$ or $F_{M1}$ Dependence)
From Hiraki et al. (`2509.00041` Appendix Table 5, statistical $1\sigma$ errors across crystals X2 [$5\times 10^{15}\,\text{mm}^{-3} = 5.0 \times 10^{18}\,\text{cm}^{-3}$], C13 [$8\times 10^{14}\,\text{mm}^{-3} = 0.8 \times 10^{18}\,\text{cm}^{-3}$], and C10 [$4\times 10^{14}\,\text{mm}^{-3} = 0.4 \times 10^{18}\,\text{cm}^{-3}$]), inverse-variance weighted means per site are:
- Site 1 ($\mathrm{F}_{90}$ O-center): $\tau_{\rm S1} = 628.64 \pm 0.79\,\text{s}$ ($\chi^2/\text{dof} = 3.41/2$),
- Site 2 ($\mathrm{D}_{211}$): $\tau_{\rm S2} = 630.88 \pm 0.90\,\text{s}$ ($\chi^2/\text{dof} = 2.46/2$),
- Site 3 ($\mathrm{D}_{01}$): $\tau_{\rm S3} = 618.23 \pm 4.94\,\text{s}$ ($\chi^2/\text{dof} = 0.87/1$),
- Site 4 ($\mathrm{D}_{200}$): $\tau_{\rm S4} = 620.05 \pm 2.59\,\text{s}$ ($\chi^2/\text{dof} = 1.88/1$).

Comparing Sites 1 and 2 gives $\Gamma_{\rm S1} - \Gamma_{\rm S2} = (+5.65 \pm 3.02)\,\mu\text{s}^{-1}$ ($+1.87\sigma$), giving the conservative two-sided $95\%$ CL upper endpoint $|\Delta\Gamma_{\rm nr}^{\rm S1-S2}| \le |\hat{\Delta}| + 1.96\sigma = 11.57\,\mu\text{s}^{-1}$ ($< 0.73\%$ of $\Gamma_{\rm rad}$). Weighted linear regression of $\Gamma(n_{\rm Th})$ across C10/C13/X2 using `2509.00041`'s crystal concentrations yields $d\Gamma/dn_{\rm Th} = (+0.71 \pm 0.73)\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ (Sites 1+2 combined), or $|d\Gamma/dn_{\rm Th}| \le 2.15\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ ($95\%$ CL; using the alternative nominal concentrations $0.3/0.8/4.0 \times 10^{18}\,\text{cm}^{-3}$ reported in `2610.04205` yields $+0.96 \pm 0.93$, $\le 2.79\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$). This bounds bulk self-irradiation quenching and radiation trapping at $< 0.7\%$ at $5 \times 10^{18}\,\text{cm}^{-3}$, consistent with Elskens et al. (`2607.21245`), whose $\alpha/\beta$-quenching parameters ($q_\beta = 6.5^{+1.6}_{-1.4}\times 10^{-12}\,\text{Bq}^{-1}$ in UV-grade $\text{CaF}_2$, $q_\alpha^{(1)}/q_\beta^{(1)} = 4.0 \pm 0.7$) predict a self-irradiation fractional quenching effect of order $10^{-5}$ at $5 \times 10^{18}\,\text{cm}^{-3}$.

Pooling the two compact dimer sites (Sites 3+4: $\tau_{\rm S3+4} = 619.66 \pm 2.29\,\text{s}$, $\chi^2/\text{dof} = 2.85/3$) reveals a statistically significant lifetime shortening relative to Site 2:
$$\Gamma_{\rm S3+4} - \Gamma_{\rm S2} = (+28.70 \pm 6.39)\,\mu\text{s}^{-1} \quad (+4.49\sigma,\; +1.81\%), \qquad \Gamma_{\rm S3+4} - \Gamma_{\rm S1+2} = (+25.50 \pm 6.16)\,\mu\text{s}^{-1} \quad (+4.14\sigma,\; +1.61\%).$$
This $4.5\sigma$ tension must be interpreted cautiously because `2509.00041` Table 5 reports statistical uncertainties only, uses a shorter acquisition window for Sites 3 and 4 ($3600\,\text{s}$ vs. $5400\,\text{s}$ for Sites 1 and 2), and notes that the acquisition-efficiency correction shifts fitted lifetimes *"typically by a few seconds"*. It therefore represents either a $\sim 1.8\%$ compact-dimer dark nonradiative/electronic-bridge channel or an unquantified acquisition-window/background/efficiency-correction systematic on the weak ($\sim 3\%$ population) Site 3/4 peaks.

#### 1.2 Common-Mode $B_{\rm rad}$ Bounds Including M1 Local-Field Factor Uncertainty
Combining all six independent bulk unquenched $\text{CaF}_2$ measurements (Hiraki 2024 `2405.09577`: $645(37)\,\text{s}$; Tiedau 2024 as cited in `2606.11048`: $630(15)\,\text{s}$; Zhang 2024 `2406.18719`: $641(4)\,\text{s}$; Schaden 2025 `2412.12339`: $618(9)\,\text{s}$ over $100\text{--}350\,\text{K}$; Hiraki 2026 `2509.00041` S1+S2: $629.61(59)\,\text{s}$; Huang 2026 `2606.08870`: $631(2)\,\text{s}$) yields $\tau_{\rm CaF_2} = 629.90 \pm 0.56\,\text{s}$ ($\chi^2/\text{dof} = 10.16/5$, PDG scale factor $S = 1.43 \implies \pm 0.80\,\text{s}$). To absorb inter-laboratory systematics we adopt the conservative value $\tau_{\rm CaF_2} = 630.0 \pm 3.0\,\text{s}$.

For a predominantly M1 transition in a non-magnetic ($\mu_r = 1$, $|\chi_m| \sim 10^{-5}$) isotropic dielectric, continuity of $\mathbf{B}$ across a cavity implies $L_{M1} = 1$ in macroscopic QED (as cited in `2405.09577` and `2606.11048`), yielding $F_{M1} = n^3$. At $\lambda = 148.382\,\text{nm}$, $n = 1.585 \pm 0.005$ (bracketing $1.588$ at $148.2\,\text{nm}$ in `2405.09577` and $1.582$ at $148.5\,\text{nm}$ in `2607.21245`) gives $F_{M1} = n^3 = 3.982 \pm 0.038$. However, virtual $\text{F}^- 2p \to \text{Th}\, 5f/6d$ electronic-bridge (EB) mixing and microscopic defect-cavity modifications can shift $F_{M1}$ at the $\sim 1\text{--}15\%$ level. We evaluate the common-mode lower bound on $B_{\rm rad} = F_{M1}\tau_{\rm CaF_2}/\tau_{\rm vac} \in (0, 1]$ against trapped-$^{229\mathrm{m}}\text{Th}^{3+}$ $T_{1/2}^{\rm vac} = 1400^{+600}_{-300}\,\text{s}$ ($\tau_{\rm vac} = 2020^{+866}_{-433}\,\text{s}$, Yamaguchi et al. 2024 as cited in `2405.09577` and `2606.11048`) across four local-field prescriptions. The asymmetric lifetime error $+600/-300\,\text{s}$ corresponds to a nearly symmetric Gaussian uncertainty in the decay rate $\Gamma_{\rm vac} = 4.951^{+1.350}_{-1.485} \times 10^{-4}\,\text{s}^{-1}$ (symmetrized $\sigma_\Gamma = 1.418 \times 10^{-4}\,\text{s}^{-1}$). Because the unconstrained MLE at $F = n^3$ lies above unity ($\hat{B}_{\rm rad} = F_{M1}\tau_{\rm CaF_2}\Gamma_{\rm vac} = 1.242$), the constrained likelihood peaks at the physical boundary $B_{\rm rad} = 1$. Marginalizing over nuisance uncertainties $(F_{M1}, \tau_{\rm CaF_2})$ on $B_{\rm rad} \in (0, 1]$ and also computing the exact constrained profile likelihood over $(F_{M1}, \tau_{\rm CaF_2})$ ($\Delta(-2\ln L) \le 1.6424$) gives:
- **Exact M1 $n^3$** ($F = 3.982 \pm 0.038$): $B_{\rm rad} \ge 0.55$ ($90\%$ CL Bayesian flat prior; $\ge 0.52$ exact asymmetric rate sigma; $\ge 0.45$ at $95\%$ CL; $\ge 0.73$ constrained one-sided $90\%$ exact profile likelihood), bounding $\Gamma_{\rm nr} \le 7.22 \times 10^{-4}\,\text{s}^{-1}$.
- **M1 $n^3$ with $\pm 15\%$ EB/local-field systematic** ($F = 3.982 \pm 0.597$): $B_{\rm rad} \ge 0.53$ ($90\%$ CL Bayesian; $\ge 0.51$ asymmetric; $\ge 0.71$ exact profile likelihood; $\Gamma_{\rm nr} \le 7.40 \times 10^{-4}\,\text{s}^{-1}$).
- **E1 Lorentz-cavity stress-test** ($n[(n^2+2)/3]^2 = 3.586 \pm 0.179$, conservative non-M1 test below $n^3$): $B_{\rm rad} \ge 0.54$ ($90\%$ CL Bayesian; $\ge 0.52$ asymmetric).
- **E1 empty-cavity stress-test** ($n[3n^2/(2n^2+1)]^2 = 2.481 \pm 0.124$): $B_{\rm rad} \ge 0.47$ ($90\%$ CL Bayesian; $\ge 0.45$ asymmetric).

Because the current bound is dominated by the $\pm 29\%$ fractional uncertainty in $\tau_{\rm vac}$, reducing $\sigma(\tau_{\rm vac})$ to $< 5\%$ in ion traps would sharpen $B_{\rm rad}$ directly to the local-field/EB uncertainty floor. Under active ionizing irradiation, the total decay rate adds Guan et al. (`2505.03852`, Eqs. 2–3, 14; defect-trap dynamics in `2609.38843`) X-ray quenching, where $\tau_{\rm ir}(T) = \tau_0/[1 + \beta e^{-E_a/(k_B T)}]$ implies a purely Arrhenius quenching rate $\Gamma_{\rm XIQ}(\Phi_X, T) = b\Phi_X \exp[-\frac{E_a}{k_B}(\frac{1}{T} - \frac{1}{T_{\rm ref}})]$ ($b = 1.5(4)\times 10^{-4}\,\text{s}^{-1}/(10^{10}\,\text{ph/s})$, $E_a = 0.033(6)\,\text{eV}$, $\beta = 28(11)$), Schaden et al. (`2412.12339`) / Hiraki et al. (`2509.00041`) site-dependent laser-induced quenching ($\lambda \lesssim 420\,\text{nm}$, suppressed at $T \le 100\,\text{K}$), and Elskens et al. (`2607.21245`) $\lambda_Q = q_\beta A_\beta + q_\alpha A_\alpha$.

---

### 2. Zero-Field $^{19}\text{F}$ Spin-Bath Dephasing & Exact $512 \times 512$ ED Validation

#### 2.1 Exact Kramers-Doublet $g$-Tensors and Polarization Eigenmodes
In the EFG principal frame ($|V_{zz}| \ge |V_{yy}| \ge |V_{xx}|$, $\eta = (V_{xx} - V_{yy})/V_{zz} \in [0, 1]$), the nuclear quadrupole Hamiltonian for spin $I \in \{5/2, 3/2\}$ is
$$H_Q^{(I)} = \frac{e Q_I V_{zz}}{4 I (2I - 1)} \left[ 3 I_z^2 - I(I+1) + \eta (I_x^2 - I_y^2) \right],$$
with measured Site 2 parameters $Q_g V_{zz} = 339.258(7)\,e\text{b}\cdot\text{V/\AA}^2$ ($e Q_g V_{zz}/h = 820.322\,\text{MHz}$), $Q_e V_{zz} = 193.387(5)\,e\text{b}\cdot\text{V/\AA}^2$ ($467.608\,\text{MHz}$), and $\eta = 0.59163(5)$ at $150\,\text{K}$ (`2409.11590`). Because quadrupole splittings ($\sim 100\text{--}300\,\text{MHz}$) vastly exceed local $^{19}\text{F}$ Zeeman energies ($\sim 2\text{--}3\,\text{kHz}$), each Kramers doublet projects the nuclear magnetic moment onto an exact effective Pauli vector $\boldsymbol{\mu}^{(\alpha)} = (m_x^\alpha \sigma_x, m_y^\alpha \sigma_y, m_z^\alpha \sigma_z)$ (verified in `verify.py` to satisfy $P^\dagger I_a P = c_a \sigma_a$ to $< 10^{-12}$ on all three axes). In the canonical positive-determinant gauge ($c_x, c_y, c_z > 0$) for Site 2 ($\eta = 0.59163$) with measured $\mu_g = +0.366\,\mu_N$, $\mu_e = -0.378\,\mu_N$ (`2606.11048` Table 1):
- Ground doublets: $g_{5/2}$: $(+0.01042, +0.00853, +0.36249)\,\mu_N$; $g_{3/2}$: $(+0.13515, +0.12175, +0.18610)\,\mu_N$; $g_{1/2}$: $(+0.07403, +0.33282, +0.04322)\,\mu_N$.
- Excited doublets: $e_{3/2}$: $(-0.07731, -0.06378, -0.36447)\,\mu_N$; $e_{1/2}$: $(-0.17469, -0.31578, -0.11247)\,\mu_N$.

For a $2 \times 2$ M1 optical transition block $T_\alpha = P_e^\dagger T_\alpha^{\rm M1} P_g$ ($\alpha \in \{x, y, z\}$), the $D_2$ symmetry of $H_Q$ guarantees that each Cartesian polarization $T_\alpha$ is a **pure eigenmode** of the zero-field magnetic-noise dissipator $\mathcal{D}_b(T_\alpha) = \hbar^{-2}[(m_{e,b}^2 + m_{g,b}^2)T_\alpha - 2 m_{e,b} m_{g,b}\sigma_b T_\alpha \sigma_b] = (M_{2,b}^{(\alpha)}/\langle B_b^2\rangle) T_\alpha$, with exact second moment
$$M_2^{(\alpha)} = \sum_{b \in \{x,y,z\}} \frac{\langle B_b^2 \rangle}{\hbar^2} \frac{\operatorname{Tr}\!\left|m_{e,b}\sigma_b T_\alpha - m_{g,b} T_\alpha \sigma_b\right|^2}{\operatorname{Tr}(T_\alpha^\dagger T_\alpha)}.$$
Significantly, the cross term $-2 m_{e,b} m_{g,b} \sigma_b T_\alpha \sigma_b$ changes sign depending on whether $T_\alpha$ commutes or anticommutes with $\sigma_b$, causing strong polarization-dependent linewidths at $B_0 = 0$. Checking against Kazakov et al. (`1204.3268` Eq. 71, $\eta = 0$, $\mu_g = +0.45\,\mu_N$, $\mu_e = -0.076\,\mu_N$, $\alpha = 1$, $\mathcal{H}_{\rm Th}^2 = 48.5\,\text{G}^2$, $t_c = 15\,\mu\text{s}$) matches all algebraic formulas of Eq. (71) to $< 10^{-12}$ on Lines $a, b, d, e$ and Line $c$ ($x/y$-pol) (the $\sim 2.5\%$ offset from Kazakov's printed `251, 84, 108, 158 Hz` reflects his internal rounding of $\mathcal{H}_{\rm Th}^2 t_c$), while on Line $c$ ($z$-pol, $T_z \propto \mathbf{I}$) our exact $2\times 2$ dissipator additionally captures the $-\frac{24}{15}\mu_e\mu_g$ secular coherence-transfer coupling between $|+1/2\rangle\leftrightarrow|+1/2\rangle$ and $|-1/2\rangle\leftrightarrow|-1/2\rangle$ omitted by Kazakov's diagonal-only element $R_{38,38}$.

#### 2.2 Infinite-3D-Lattice Non-Secular Bath Moments Across Defect Geometries
At $B_0 = 0$, the full non-secular homonuclear $^{19}\text{F}$ dipolar Hamiltonian $H_{\rm FF} = \sum_{j<k} \frac{\mu_0\hbar\gamma_F^2}{4\pi r_{jk}^3} (\mathbf{I}_j\cdot\mathbf{I}_k - 3(\mathbf{I}_j\cdot\hat{\mathbf{r}}_{jk})(\mathbf{I}_k\cdot\hat{\mathbf{r}}_{jk}))$ drives the local magnetic field $\mathbf{B}(0) = \sum_j \frac{\mu_0\hbar\gamma_F}{4\pi r_j^3}(3\hat{\mathbf{r}}_j\hat{\mathbf{r}}_j^T - \mathbf{1})\mathbf{I}_j$. Computing the exact high-temperature trace moments $\langle B_a^2 \rangle$ ($R_B = 26\,\text{\AA}$) and $\langle \dot{B}_a^2 \rangle = \operatorname{Tr}(|[H_{\rm FF}, B_a]|^2)/2^N$ (exact 2-body commutator sum over $R_{\rm pair} = 10.5\,\text{\AA}$, verified to $< 10^{-11}$ against dense 8-spin matrix traces) in each defect's **true EFG principal frame** gives the exact correlation time $\tau_{{\rm flip},a}^{\rm ZF} = \sqrt{\langle B_a^2\rangle / \langle \dot{B}_a^2\rangle}$:
- **Pristine $O_h$ $\text{CaF}_2$** ($a = 5.451\,\text{\AA}$): exact lattice sum $S_6 = \sum_j (r_a/r_j)^6 = 20.639$ (correcting Kazakov's $\approx 19$), $B_{\rm rms} = 7.298\,\text{G}$, $\tau_{\rm flip}^{\rm ZF} = 10.04\,\mu\text{s}$, $B_a^2\tau_a = 178.3\,\text{G}^2\mu\text{s}$.
- **Unrelaxed $C_{2v} + 2\text{F}_i^-$** ($C_{2v}$ EFG frame $([1\bar{1}0],[110],[001])$): $S_6 = 22.639$, $B_{\rm rms} = 7.644\,\text{G}$, $\tau_{\rm flip}^{\rm ZF} = (8.19, 8.19, 8.56)\,\mu\text{s}$, $B_a^2\tau_a = (163.1, 163.0, 159.4)\,\text{G}^2\mu\text{s}$.
- **DFT-relaxed $2\text{F}_i^-$ core** (Y. Li et al. `2610.39288` Supplement Table, 98-atom neutral $\text{Th}_{\rm Ca}+2\text{F}_i^-$ monomer with $r_{\rm Th-F_i} = 2.298\,\text{\AA}$, $\angle 70.8^\circ$ symmetric around $[110]$, used as a local $2\text{F}_i^-$ proxy): $S_6 = 26.206$ ($+27\%$), $B_{\rm rms} = 8.224\,\text{G}$; in its true $C_{2v}$ EFG frame $([1\bar{1}0], [110], [001])$, $\tau_{\rm flip}^{\rm ZF} = (7.17, 5.85, 7.23)\,\mu\text{s}$ and $B_a^2\tau_a = (161.8, 145.7, 145.6)\,\text{G}^2\mu\text{s}$ (in the cubic frame $([100],[010],[001])$ relevant to $\mathrm{D}_{211}$ where $\theta_{\langle 100\rangle} = 10.7^\circ$: $\tau_{\rm flip}^{\rm ZF} = (6.38, 6.38, 7.23)\,\mu\text{s}$, $B_a^2\tau_a = (151.4, 151.4, 145.6)\,\text{G}^2\mu\text{s}$).
- **Schematic 10-coordinate $C_{3v}$ $\mathrm{F}_{90}$ monomer** (7 cube corners + 3 fluorines in a $C_{3v}$ triangle around the vacant $[111]$ corner at $r \approx 2.32\,\text{\AA}$, consistent with `2612.15403` Fig. 1 and `2612.12630`), evaluated in its true $C_{3v}$ EFG frame $([1\bar{1}0], [11\bar{2}], [111])$: $S_6 = 26.155$, $B_{\rm rms} = 8.216\,\text{G}$, $\tau_{\rm flip}^{\rm ZF} = (7.76, 7.76, 7.50)\,\mu\text{s}$, $B_a^2\tau_a = (172.7, 172.7, 172.1)\,\text{G}^2\mu\text{s}$.

In the motional-narrowing regime ($\kappa = \sqrt{M_2}\tau_{\rm flip} \approx 0.1\text{--}0.22 \ll 1$), the second-cumulant optical decay rate is $\Gamma_2^{(\alpha)} = \alpha_{\rm shape} \sum_b M_{2,b}^{(\alpha)}\tau_{{\rm flip},b}^{\rm ZF}$ ($\mathrm{FWHM} = \Gamma_2/\pi$), where $\alpha_{\rm shape} = \int_0^\infty g(u)\,du$ (normalized to $g''(0) = -1$) spans $[1.063, 1.571]$ across Abragam's $\text{CaF}_2$ sinc-Gaussian ($M_4/M_2^2 = 2.20$, $\alpha = 1.063$), Gaussian ($3.00$, $\alpha = \sqrt{\pi/2} = 1.253$), and Fine's $\operatorname{sech}$ ($5.00$, $\alpha = \pi/2 = 1.571$). Using the Gaussian central value (shape bracket $[0.848\times, 1.253\times]$), Site 2 Line $b$ has unpolarized zero-field $\mathrm{FWHM} = 718.3\,\text{Hz}$ ($T_2 = 0.44\,\text{ms}$) in the DFT-relaxed $2\text{F}_i^-$ $C_{2v}$ EFG frame ($718.0\,\text{Hz}$ cubic frame; $878.5\,\text{Hz}$ in pristine $O_h$; $871.8\,\text{Hz}$ for frozen Site 1 $\mathrm{F}_{90}$), while Site 2 Line $a$ splits sharply by polarization ($171.3\,\text{Hz}$ for $x$-pol, $516.2\,\text{Hz}$ for $y$-pol).

#### 2.3 Validation via Exact $512 \times 512$ Zero-Field Many-Body Diagonalization
To validate the zero-field cumulant treatment without any secular, Markovian, or cluster truncation, we diagonalized the full $512 \times 512$ coupled $^{229}\text{Th} + {}^{19}\text{F}_8$ Hamiltonians $H_g$ and $H_e$ (with a $3\%$ symmetry-breaking cage distortion removing artificial finite-$O_h$ singlet degeneracies). Up to $t = 150\,\mu\text{s} \approx 9.7\,\tau_{\rm flip}$ (spanning $42\%$ of the coherence decay, prior to the finite-$N=8$ Heisenberg recurrence time $t_H \sim 200\,\mu\text{s}$), exact many-body ED matches the Gaussian second-order cumulant to $< 0.007$ ($C_{\rm ED} = 0.9652, 0.8976, 0.7651, 0.5786$ vs. $C_{\rm GaussCum} = 0.9652, 0.8977, 0.7685, 0.5853$ at $t = 20, 40, 80, 150\,\mu\text{s}$).

---

### 3. High-Field Non-Markovian Dynamics, CCE-2 Diagnostic, and Optical CPMG Limit

At high field ($\omega_F \gg \omega_{\rm FF}$), $^{19}\text{F}$ spins quantize along $\hat{\mathbf{b}} = \mathbf{B}_0/B_0$ under the Van Vleck secular dipolar Hamiltonian $H_{\rm FF}^{\rm sec} = \sum_{j<k} d_{jk}[I_{jz}I_{kz} - \frac{1}{4}(I_j^+ I_k^- + I_j^- I_k^+)]$ with $d_{jk} = \frac{\mu_0\hbar\gamma_F^2}{4\pi r_{jk}^3}(1 - 3\cos^2\theta_{jk})$, while the $^{229}\text{Th}$ optical transition experiences secular shift $\delta\omega = \sum_j A_j I_{jz}$. The exact bath moments are
$$M_2 = \frac{1}{4}\sum_j A_j^2, \qquad C_2 = -\ddot{C}_{\omega\omega}(0) = \frac{1}{32}\sum_{j<k} d_{jk}^2 (A_j - A_k)^2, \qquad \tau_{\rm flip} = \sqrt{\frac{M_2}{C_2}}.$$
From the exact Hahn-echo filter function $|Y_1(\omega, T)|^2 = 16\sin^4(\omega T/4)/\omega^2$, expanding to leading order in $T$ proves the exact short-time theorem
$$\chi_{\rm echo}(T) = \frac{1}{2\pi}\int_0^\infty S(\omega)\,|Y_1(\omega, T)|^2\,d\omega = \frac{1}{32}\,C_2\,T^4 + O(T^6),$$
which is strictly 2-body and verified numerically to $< 10^{-3}$ in both the cumulant integral and the vectorized SU(2) CCE-2 product $L_{\rm CCE2}(T) = \prod_{j<k}[1 - \frac{4\omega_x^2\omega_z^2}{(\omega_x^2+\omega_z^2)^2}\sin^4(\frac{T}{4}\sqrt{\omega_x^2+\omega_z^2})]$ ($\omega_x = d_{jk}/2$, $\omega_z = (A_j - A_k)/2$; individually verified to $< 10^{-12}$ against exact $4\times 4$ two-spin matrix exponentials).

Comparing CCE-2 against the smooth-bath cumulant across pristine $O_h$ crystal axes for Site 2 Line $b$ ($|\mathbf{v}_{\rm eff}| = 0.7270\,\mu_N$) uncovers an important dense-bath diagnostic: at $\mathbf{B}_0 \parallel [110]$ ($\kappa = 0.442$) and $[111]$ ($\kappa = 0.682$), CCE-2 ($0.160, 0.172\,\text{ms}$) and cumulant ($0.279, 0.235\,\text{ms}$) agree within a factor of $1.4\text{--}1.7$, whereas at $\mathbf{B}_0 \parallel [100]$ ($\kappa = 0.091$), isolated-pair CCE-2 severely underestimates $T_2^{\rm echo}$ ($0.435\,\text{ms}$ vs. cumulant $3.166\,\text{ms}$) because distant weakly coupled pairs oscillate coherently in CCE-2 without many-body bath damping. Moreover, including the two DFT-relaxed interstitial $\text{F}_i^-$ ions breaks the pristine $[100]$ magic-angle cancellation of the $\text{F}_8$ cube, raising the parallel high-field rate coefficient $K_{\rm hf} \equiv \mathrm{FWHM}_{19\text{F}}/(v_{\rm eff}/\mu_N)^2$ along $[010]$ by **$9.6\times$** from $195$ to **$1875\,\text{Hz}/\mu_N^2$** ($915\,\text{Hz}/\mu_N^2$ along $[001]$, $3370\,\text{Hz}/\mu_N^2$ along $[110]$, $2883\,\text{Hz}/\mu_N^2$ along $[1\bar{1}0]$).

For CPMG-$N$ dynamical decoupling, significant coherence extension requires pulse spacing $\tau_p = T/N \lesssim \tau_{\rm flip} \approx 32\text{--}58\,\mu\text{s}$ (e.g., CPMG-64 extends $[111]$ $T_2$ from $0.146\,\text{ms}$ FID to $4.356\,\text{ms}$). However, for an M1 nuclear transition in $\text{CaF}_2$ ($\lambda = 148.38\,\text{nm}$, $n = 1.585$, $\tau_{\rm rad} = 630\,\text{s}$, exact Site 2 Line $b$ branching ratio $\mathrm{BR}_b = 0.6550 \implies A_b = 0.6550/\tau_{\rm rad}$), the aligned linear-polarization Rabi frequency satisfies $\Omega_R^2 = \frac{3\lambda^3 A_b}{2\pi h c n^2} I$. A $10\,\mu\text{W}$ CW laser (`2606.08870`; companion closed-loop clock in `2606.04997`) focused to $w_0 = 50\,\mu\text{m}$ yields only $f_R = 14.5\,\text{Hz}$ ($t_\pi = 34.5\,\text{ms}$), whereas optical CPMG ($t_\pi \le 10\,\mu\text{s}$, $f_R \ge 50\,\text{kHz}$) demands $I \ge 3.04 \times 10^6\,\text{W/cm}^2$ — experimentally infeasible CW due to VUV crystal damage (`2612.38708`). Thus, suppressing $^{19}\text{F}$ dephasing requires either RF $^{19}\text{F}$ NMR decoupling ($\sim 10\,\text{MHz}$, $\omega_1/(2\pi) \gtrsim 50\,\text{kHz}$) or passive static magnetic-field engineering below.

---

### 4. Transverse-Field Kramers Quenching and the Exact 3D ZEFOZ Point on Site 2

Diagonalizing the exact coupled quadrupole-plus-Zeeman Hamiltonians $H_g(\mathbf{B})$ ($6 \times 6$) and $H_e(\mathbf{B})$ ($4 \times 4$) for Site 2 ($\eta = 0.59163$) yields the exact Hellmann–Feynman first-order sensitivity vector $\mathbf{v}_{\rm eff}(\mathbf{B}) = -h\nabla_{\mathbf{B}}\nu_{eg}(\mathbf{B})$ and $3 \times 3$ Hessian $K_{ab} = \partial^2\nu_{eg}/\partial B_a\partial B_b$. Crucially, because secular $^{19}\text{F}$ spins polarized along $\hat{\mathbf{b}}$ generate dipolar fields both parallel and perpendicular to $\hat{\mathbf{b}}$, first-order dephasing is governed by the **exact 3D vector secular coupling**
$$A_j(\mathbf{v}_{\rm eff}, \hat{\mathbf{b}}) = \frac{\mu_0 \gamma_F}{4\pi r_j^3}\left[3(\hat{\mathbf{r}}_j\cdot\hat{\mathbf{b}})(\hat{\mathbf{r}}_j\cdot\mathbf{v}_{\rm eff}) - \hat{\mathbf{b}}\cdot\mathbf{v}_{\rm eff}\right],$$
which we evaluate explicitly across all DFT-$2\text{F}_i^-$ spins for both cubic-aligned EFG axes (`[cub]`, approximate orientation of $\mathrm{D}_{211}$ Site 2 with $\theta_{\langle 100\rangle} = 10.7^\circ$) and $C_{2v}$-aligned EFG axes (`[C2v]`, $([1\bar{1}0],[110],[001])$):

1. **Transverse-field quenching of Site 2 Line $b$ ($5/2 \to 3/2$)**: Unlike an axial ($\eta = 0$) site where $m_x^{5/2} = m_y^{5/2} = 0$ leaves the doublet vulnerable to local $B_z$ fields, Site 2's measured asymmetry $\eta = 0.59163$ produces nonzero transverse $g$-factors ($m_y^g = +0.00853\,\mu_N$, $m_y^e = -0.06378\,\mu_N$). Applying $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$ at $B_0 \ge 0.25\,\text{T}$ opens Kramers splittings $f_Z^g = 32.5\,\text{kHz}$ ($65.0\,\text{kHz}$ at $0.50\,\text{T}$) and $f_Z^e = 243.1\,\text{kHz}$ ($486.1\,\text{kHz}$ at $0.50\,\text{T}$), exponentially suppressing intra-doublet $T_1$ flips ($\exp[-\frac{1}{2}(2\pi f_Z^g \tau_{\rm flip})^2] = 9.1 \times 10^{-3}$ at $0.25\,\text{T}$ and $6.9 \times 10^{-9}$ at $0.50\,\text{T}$) while locking both doublets transversely. Both maximally bright resolved Zeeman pairs acquire tiny differential moments: branch $0$ ($s = 0.0762$, partner pair $0.152$) has $|\mathbf{v}_{\rm eff}| = 0.0550\,\mu_N$ ($\mathrm{FWHM}_{19\text{F}} = 5.68\,\text{Hz}$ [cub] / $10.21\,\text{Hz}$ [$C_{2v}$] — a **$70\text{--}126\times$ reduction** from $718\,\text{Hz}$ at $B_0 = 0$ and **$47\text{--}85\times$** from $483.8\,\text{Hz}$ at $\mathbf{B}_0 \parallel \hat{\mathbf{z}}_{\rm EFG} = [001]$!), and branch $1$ ($s = 0.0876$) has $|\mathbf{v}_{\rm eff}| = 0.0725\,\mu_N$ ($9.85\,\text{Hz}$ [cub] / $17.71\,\text{Hz}$ [$C_{2v}$]). Because $m_z^g / m_y^g = 42.5$, keeping $\mathrm{FWHM}_{19\text{F}}$ within $2\times$ requires aligning $\mathbf{B}_0$ within $\delta\theta \le 0.28^\circ$ [cub] / $0.36^\circ$ [$C_{2v}$] of the $xy$-plane; notably, at the $10.7^\circ$ $\mathrm{D}_{211}$ canting angle (`2612.12630`) under $\mathbf{B}_0 \parallel [010]$, branch $0$ retains $|\mathbf{v}_{\rm eff}| = 0.1015\,\mu_N$ ($\mathrm{FWHM}_{19\text{F}} = 14.3\,\text{Hz}$ [cub] / $19.0\,\text{Hz}$ [$C_{2v}$] at $s = 0.0219$).
2. **Wide-tolerance opposite-sign sweet spots on Lines $c$ and $a$**: On Line $c$ ($1/2 \to 1/2$, $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$, $B_0 = 0.25\,\text{T}$), opposite-sign Kramers cancellation between $|m_y^g| = 0.3328\,\mu_N$ and $|m_y^e| = 0.3158\,\mu_N$ gives $|\mathbf{v}_{\rm eff}| = 0.0169\,\mu_N$ (**$\mathrm{FWHM}_{19\text{F}} = 0.53\,\text{Hz}$ [cub] / $0.96\,\text{Hz}$ [$C_{2v}$]**, $T_2 = 0.60\,\text{s}$, $s = 0.0039$) with $f_Z^g = 1268\,\text{kHz}$ and wide angular tolerance ($\delta\theta = 15^\circ$ keeps $\mathrm{FWHM}_{19\text{F}} = 0.48\,\text{Hz}$ [cub] / $1.04\,\text{Hz}$ [$C_{2v}$]). On Line $a$ ($3/2 \to 1/2$, $\mathbf{B}_0 \parallel \hat{\mathbf{x}}_{\rm EFG}$), $|\mathbf{v}_{\rm eff}| = 0.0410\,\mu_N$ ($\mathrm{FWHM}_{19\text{F}} = 3.16\,\text{Hz}$ [cub] / $4.86\,\text{Hz}$ [$C_{2v}$], $s = 0.0225$).
3. **Exact 3D ZEFOZ clock point on Site 2 Line $e$ ($1/2 \to 3/2$)**: Because $m_x^{g,1/2} = +0.07403\,\mu_N$ and $m_x^{e,3/2} = -0.07731\,\mu_N$ differ by only $4.3\%$, the small opposite-sign linear slope on branch $(i_g=0 \to i_e=2)$ ($s = 0.00567$, $100\%$ $x$-polarized) is canceled **identically** by second-order quadrupole-Zeeman mixing at
$$\mathbf{B}_0^* = 0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}, \qquad \|\nabla_{\mathbf{B}}\nu_e(\mathbf{B}_0^*)\|_2 = 0, \qquad f_Z^g = 449.2\,\text{kHz},\; f_Z^e = 469.0\,\text{kHz}.$$
Across the full joint $\pm 1\sigma$ nuclear-moment uncertainty box $(\mu_g \pm 0.006, \mu_e \pm 0.008)\,\mu_N$, the ZEFOZ point remains guaranteed at $B_0^* \in [0.052, 0.743]\,\text{T}$. The exact diagonal Hessian is $(K_{xx}, K_{yy}, K_{zz}) = (+62.69, +27670.3, -32420.3)\,\text{kHz/T}^2$ (off-diagonals vanish by $D_2$ symmetry), giving exact 3D angular alignment $\delta\theta \le 0.84^\circ$ [cub] / $0.68^\circ$ [$C_{2v}$] for $\mathrm{FWHM}_{19\text{F}} < 1\,\text{Hz}$. Crucially, the exact frequency hierarchy $(2\pi\tau_q)^{-1} \approx 10.4\,\text{kHz} \ll f_Z^{g,e} \approx 450\text{--}469\,\text{kHz} \ll f_F = \gamma_F B_0^*/(2\pi) = 15.95\,\text{MHz}$ guarantees that secular transverse dipolar fields $(B_y^{\rm sec}, B_z^{\rm sec})$ act strictly adiabatically through the static curvature $(K_{yy}, K_{zz})$, while fast non-secular $^{19}\text{F}$ fields precessing at $f_F$ are AC-Zeeman suppressed by $(f_Z/f_F)^2 \le 8.6 \times 10^{-4}$. Writing the exact spin-$1/2$ quadratic shift operator $\delta\omega = \pi\sum_a K_{aa}(B_a^{\rm sec})^2 = \text{const} + \sum_{j<k} Q_{jk} I_{jx} I_{kx}$ ($Q_{jk} = \sum_a 2\pi K_{aa} c_{ja} c_{ka}$), we evaluate the exact operator second moment $M_2^{\rm quad} = \frac{1}{2}\sum_{a,b}(2\pi K_{aa})(2\pi K_{bb}) R_{ab}^2 - \frac{1}{32}\sum_j Q_{jj}^2$ (including both cross-axis covariance $R_{ab}$ and non-Gaussian spin-$1/2$ self-term subtraction) and exact commutator curvature $C_2^{\rm quad} = \frac{1}{128}\sum_{p<q} d_{pq}^2 \sum_{r\ne p,q}(Q_{pr}-Q_{qr})^2$ (both verified to $< 10^{-13}$ against dense 4-spin matrix traces), yielding **$\mathrm{FWHM}_{\rm ZEFOZ}^{\rm quad} = 1.68\,\text{mHz}$ ($T_{2,19\text{F}} = 189.4\,\text{s}$, $\tau_q = 15.27\,\mu\text{s}$)** in cubic EFG and **$1.26\,\text{mHz}$ ($T_{2,19\text{F}} = 252.8\,\text{s}$, $\tau_q = 22.28\,\mu\text{s}$)** in $C_{2v}$ EFG (conservative isotropic upper bound $15.07\,\text{mHz}$, $T_{2,19\text{F}} = 21.1\,\text{s}$). An exhaustive scan over all 24 Site 2 transitions up to $5\,\text{T}$ confirms that Line $e$ ($0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$) is the unique robust sub-Tesla ZEFOZ point (a weak high-field candidate also appears on Line $b$ branch $4\to 2$ at $4.98\,\text{T}\,\hat{\mathbf{z}}_{\rm EFG}$ with $s = 1.52\times 10^{-4}$, sensitive to the exact $\mu_e/\mu_g$ ratio).

---

### 5. $^{229}\text{Th}$–$^{229}\text{Th}$ Intra-Dimer and Inter-Dopant Magnetic Dipolar Broadening

Using Wang & Zhao (`2612.12630`) dimer separations ($d = 6.37\,\text{\AA}$ for $\mathrm{D}_{211}$ Site 2, $5.10\,\text{\AA}$ for $\mathrm{D}_{200}$ Site 4, $4.00\,\text{\AA}$ for $\mathrm{D}_{01}$ Site 3) and thermally averaged partner ground-doublet rms moments $\sqrt{\langle m_{p,a}^2\rangle} = (0.0892, 0.2047, 0.2366)\,\mu_N$ (reduced by quadrupole truncation of inter-doublet matrix elements), averaging over dimer-axis vs. EFG-frame orientation (maximum aligned-bond factor $\le \sqrt{5} \approx 2.24\times$):
- At $B_0 = 0$ or $\mathbf{B}_0 \parallel \hat{\mathbf{z}}_{\rm EFG}$, Line $b$ intra-dimer orientation-averaged rms dipolar splittings are $2.959\,\text{Hz}$ (Site 2 $\mathrm{D}_{211}$), $5.766\,\text{Hz}$ (Site 4 $\mathrm{D}_{200}$), and $11.950\,\text{Hz}$ (Site 3 $\mathrm{D}_{01}$).
- Under transverse-field quenching ($\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$, $0.50\,\text{T}$, $|\mathbf{v}_{\rm eff}| = 0.0550\,\mu_N$), the same $13\times$ moment reduction suppresses Site 2 $\mathrm{D}_{211}$ intra-dimer splitting to **$0.150\,\text{Hz}$** (aligned $\le 0.34\,\text{Hz}$); at the Line $e$ ZEFOZ point, first-order intra-dimer splitting vanishes **identically**.
- For randomly distributed dopants of density $n_{\rm Th}$, the exact Anderson–Weiss statistical Lorentzian dipolar FWHM,
$$\mathrm{FWHM}_{\rm Th\text{-}Th}^{\rm stat} = \frac{8\pi}{9\sqrt{3}}\,\frac{\mu_0}{4\pi}\,\frac{n_{\rm Th}\,|\mathbf{v}_{\rm eff}|\,\langle|m_b|\rangle}{\hbar},$$
upper-bounds homogeneous $^{229}\text{Th}$–$^{229}\text{Th}$ dephasing at $\le 5.59\,\text{mHz}$ at $n_{\rm Th} = 10^{18}\,\text{cm}^{-3}$ for Line $b$ ($\mathbf{B}_0 \parallel \hat{\mathbf{z}}$) and $\le 0.331\,\text{mHz}$ under transverse field ($\mathbf{B}_0 \parallel \hat{\mathbf{y}}$).

---

### 6. Phonon Broadening Budget, Site-1 Freeze-Out, and Fundamental Coherence Limits

#### 6.1 Motional Narrowing of Second-Order Doppler (SOD) Broadening
Kazakov et al. (`1204.3268`, Sec. 2.2) estimated SOD broadening from the classical instantaneous kinetic-energy variance $\Delta\nu_{\rm SOD}^{\rm static} = \sqrt{6} k_B T \nu_0 / (2 M_{\rm Th} c^2) = 0.9995\,T\,\text{Hz}$ ($292.9\,\text{Hz}$ at $293\,\text{K}$). In a crystal, however, the kinetic-energy perturbation $\Delta H_{\rm SOD} = -(\hbar\omega_0 / M_{\rm Th} c^2)\,\mathbf{p}_{\rm Th}^2/(2 M_{\rm Th})$ fluctuates at phonon frequencies $\sim \omega_D = k_B\Theta_D/\hbar = 6.68 \times 10^{13}\,\text{rad/s}$ ($\Theta_D = 510\,\text{K}$ for $\text{CaF}_2$). By exact second-order cumulant / Fermi's golden rule for energy-conserving two-phonon Raman scattering ($a_s^\dagger a_{s'}$, $\omega_s = \omega_{s'}$), the homogeneous SOD linewidth is
$$\mathrm{FWHM}_{\rm SOD}^{\rm hom}(T) = \frac{\gamma_{\rm SOD}}{\pi} = 3\left(\frac{\hbar\omega_0}{2 M_{\rm Th} c^2}\right)^2 \omega_D \int_0^1 y^2\, g_{\rm Th}(y)^2\, n(y)\,[n(y)+1]\,dy, \qquad y = \frac{\omega}{\omega_D},$$
where $g_{\rm Th}(y)$ is the normalized mass-weighted local vibrational density of states ($\int_0^1 g_{\rm Th}(y)\,dy = 1$). Including the exact Brout–Visscher / Dawber–Elliott isotopic mass-defect Green's function for heavy $^{229}\text{Th}$ substituting for Ca ($\lambda_{\rm Ca} = M_{\rm Th}/M_{\rm Ca} - 1 = 4.715$, creating a quasi-local resonance at $y_{\rm res} = (3\lambda_{\rm Ca})^{-1/2} = 0.266$, $T_{\rm res} = 136\,\text{K}$, sum rule verified to $10^{-8}$) yields $\mathrm{FWHM}_{\rm SOD}^{\rm hom}(293\,\text{K}) = 9.76 \times 10^{-8}\,\text{Hz}$ ($3.83 \times 10^{-8}\,\text{Hz}$ in pure Debye) — a **$3.00 \times 10^9\times$ suppression** below Kazakov's static value ($4.61 \times 10^9\times$ at $195\,\text{K}$, $1.44 \times 10^{10}\times$ at $77\,\text{K}$).

#### 6.2 Two-Phonon Raman EFG/Monopole Pure Dephasing and Van Kranendonk $T_{1Q}(T)$
For a quadratic phonon coupling producing a Debye thermal shift slope $S_T = d\nu/dT$ at reference temperature $T_{\rm ref} = 260\,\text{K}$, eliminating the coupling constant between the McCumber–Sturge shift and Raman linewidth integrals gives the single-channel ($N_{\rm ch} = 1$) upper bound
$$\mathrm{FWHM}_{\rm Raman}^{\rm pure}(T) \le \eta_{\rm disp}(T)\,\frac{2\pi\,S_T^2\,\Theta_D^2}{f_D}\,\frac{(T/\Theta_D)^7\,J_6(\Theta_D/T)}{\left[(T_{\rm ref}/\Theta_D)^3\,J_4(\Theta_D/T_{\rm ref})\right]^2}, \qquad J_n(u) = \int_0^u \frac{x^n\,e^x}{(e^x - 1)^2}\,dx,$$
where $\eta_{\rm disp}(T) = \max[1, \text{boost}_{\rm SOD}(T)/(1+\lambda_{\rm Ca})^2]$ isolates the relative Th–F displacement enhancement near the Brout–Visscher resonance ($1.24\times$ at $4\,\text{K}$, $13.58\times$ at $20\,\text{K}$, $2.73\times$ at $40\,\text{K}$, $1.00\times$ for $T \ge 77\,\text{K}$). Benchmark check: for the ruby $R_1$ line ($\alpha = -400\,\text{cm}^{-1}$, $f_D = 530\,\text{cm}^{-1}$, $N_{\rm ch} = 3$), this exact ratio predicts $\bar{\alpha} = 632\,\text{cm}^{-1}$ vs. experimental $544\,\text{cm}^{-1}$. Evaluating the exact measured Site 2 line slopes directly from Higgins et al. (`2409.11590` Table 1) and Ooi et al. (`2507.01180`, Extended Data Table 1, which established Line $b$'s zero-shift temperature $T_0 = 195(5)\,\text{K}$) yields at $229\text{--}293\,\text{K}$: Line $a$ $+13.3\,\text{kHz/K}$, Line $b$ $+1.1\,\text{kHz/K}$ (canceling monopole $-5.4\,\text{kHz/K}$ against quadrupole $+6.5\,\text{kHz/K}$, giving an uncancelled single-channel bound $|S_b^{\rm ch}| \le 15\,\text{kHz/K}$), Line $c$ $-17.3\,\text{kHz/K}$ ($-17.5\,\text{kHz/K}$ at $260\,\text{K}$ in `2507.01180`), Line $d$ $-15.2\,\text{kHz/K}$, and **ZEFOZ Line $e$ $-45.7\,\text{kHz/K}$** ($-42.3\,\text{kHz/K}$ mean over $150\text{--}293\,\text{K}$; Site 1 monopole shift is $-6.87\,\text{kHz/K}$ in `2612.15403`). Attributing $100\%$ of these slopes to explicit Raman scattering (even though $\text{CaF}_2$ thermal expansion $\alpha_L \approx 1.6 \times 10^{-5}\,\text{K}^{-1}$ already accounts for $\sim 60\text{--}80\%$ of $dV_{zz}/dT$) bounds:
- **Line $b$** ($|S_b^{\rm ch}| = 15\,\text{kHz/K}$): $\mathrm{FWHM}_{\rm Raman}^{\rm pure} \le 25.0\,\text{Hz}$ ($293\,\text{K}$), $\le 8.98\,\text{Hz}$ ($195\,\text{K}$), $\le 0.30\,\text{Hz}$ ($77\,\text{K}$), $\le 0.64\,\text{mHz}$ ($20\,\text{K}$), $\le 0.75\,\text{nHz}$ ($4\,\text{K}$).
- **ZEFOZ Line $e$** ($|S_e| = 45.7\,\text{kHz/K}$): $\le 232\,\text{Hz}$ ($293\,\text{K}$), $\le 83.4\,\text{Hz}$ ($195\,\text{K}$), $\le 2.75\,\text{Hz}$ ($77\,\text{K}$), $\le 5.94\,\text{mHz}$ ($20\,\text{K}$), and $\le 6.95\,\text{nHz}$ ($4\,\text{K}$).

For inelastic two-phonon Raman quadrupole spin-lattice relaxation $T_{1Q}(T)$ between Kramers doublets, the Van Kranendonk rate scales as
$$\frac{1}{T_{1Q}^{(I)}} = \frac{E_{\rm eff}}{16\pi^3}\,\frac{2}{5}\,\frac{2I+3}{I^2(2I-1)}\,\frac{(e Q_I V_{\rm lig})^2}{\rho^2 v_D^{10}}\left(\frac{k_B T}{\hbar}\right)^7 J_6\!\left(\frac{\Theta_D}{T}\right)\,\eta_{\rm disp}(T).$$
Benchmarking with $E_{\rm eff} = 200$ across three ionic halides reproduces experimental $295\,\text{K}$ rates within a factor of $2.7$: $^{23}\text{Na:NaCl}$ ($0.034$ vs. $0.083\,\text{s}^{-1}$), $^{79}\text{Br:CsBr}$ ($33.4$ vs. $12.3\,\text{s}^{-1}$), and $^{127}\text{I:CsI}$ ($64.3$ vs. $100\,\text{s}^{-1}$). Evaluating for $^{229}\text{Th:CaF}_2$ using $\rho = 3180\,\text{kg/m}^3$, $v_D = 4079\,\text{m/s}$, $\Theta_D = 510\,\text{K}$, Site 2 per-ligand EFG calibrated as $V_{\rm lig} = V_{zz}/2 = 55\,\text{V/\AA}^2$, excited-to-ground ratio $(1/T_{1Q}^e)/(1/T_{1Q}^g) = 1.350$, and covalency/model bracket $E_{\rm eff} \in [75, 480]$ yields $\mathrm{FWHM}_{T_{1Q}} = (1/T_{1Q}^g + 1/T_{1Q}^e)/(2\pi) = 36.9\,[14\text{--}88]\,\text{Hz}$ ($293\,\text{K}$), **$13.3\,[5.0\text{--}32]\,\text{Hz}$ ($195\,\text{K}$)**, $0.44\,[0.16\text{--}1.0]\,\text{Hz}$ ($77\,\text{K}$), $23.5\,[8.8\text{--}57]\,\text{mHz}$ ($40\,\text{K}$), **$0.94\,[0.35\text{--}2.3]\,\text{mHz}$ ($20\,\text{K}$)**, and $1.10\,\text{nHz}$ ($4\,\text{K}$). Consequently, at $T_0 = 195\,\text{K}$ under transverse-field quenching ($\mathrm{FWHM}_{19\text{F}} = 5.68\,\text{Hz}$), **$T_{1Q}$ emerges as the primary homogeneous bottleneck**, whereas cooling to $T \le 20\,\text{K}$ freezes out $T_{1Q}$ below $1\,\text{mHz}$ ($1.1\,\text{nHz}$ at $4\,\text{K}$) while suppressing the worst-case Line $e$ Debye thermal shift to $|d\nu_e/dT| = 259\,\text{Hz/K}$ ($20\,\text{K}$) and **$2.07\,\text{Hz/K}$ at $4\,\text{K}$** ($1.0 \times 10^{-18}/\text{mK}$, and $\le 0.4\times 10^{-18}/\text{mK}$ on Lines $a\text{--}d$).

#### 6.3 Site-1 Hopping Freeze-Out & Ultimate QPN Stability Limits
For Site 1 (O-center), Pimon et al. (`2612.15403`) measured slow-regime hopping $\mathrm{FWHM}_b^{\rm hop}(T) = 2.593\,\nu^*\exp(-E_a/k_B T)/\pi$ ($E_a = 131.9\,\text{meV}$, $\nu^* = 2.6\times 10^{12}\,\text{s}^{-1}$), which crosses below the frozen $^{19}\text{F}$ floor ($872\,\text{Hz}$) at $T < 70.8\,\text{K}$, below $1\,\text{Hz}$ at $T < 53.9\,\text{K}$, and below the radiative limit ($0.2526\,\text{mHz}$) at $T < 41.7\,\text{K}$.

For coherence-limited Ramsey interrogation ($T_R = T_2/2$, contrast $C = e^{-1/2}$) on $N_{\rm eff} = 10^{12}$ effective nuclei (Kazakov `1204.3268` benchmark; note that on ZEFOZ Line $e$ with $s = 0.00567$, a $\pi/2$ pulse in $t_{\pi/2} \sim 1\,\text{s} \ll T_2 \approx 165\,\text{s}$ needs only $f_R \approx 0.25\,\text{Hz}$, readily achievable with $\mu\text{W}$ CW VUV lasers), the zero-dead-time QPN Allan deviation is $\sigma_y^{\rm QPN}(\tau) = \sqrt{2e}/(\omega_0\sqrt{N_{\rm eff} T_2 \tau})$, and with a $10\,\text{s}$ LIQ-assisted readout dead time multiplies by $\sqrt{1 + 10\,\text{s}/(T_2/2)}$. Including the ever-present radiative natural linewidth $\mathrm{FWHM}_{\rm rad} = 0.2526\,\text{mHz}$ across all homogeneous regimes (all reproduced in `verify.py` Section 7):
- Current EFG-inhomogeneous crystals (`2610.04205` C10 Line $b$, $28.6\,\text{kHz}$): $T_2^* = 11.1\,\mu\text{s}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 5.51 \times 10^{-20}$ ($7.38 \times 10^{-17}$ with $10\,\text{s}$ LIQ).
- Zero-field homogeneous Site 2 Line $b$ ($718.3\,\text{Hz}$): $T_2 = 0.443\,\text{ms}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 8.73 \times 10^{-21}$ ($1.85 \times 10^{-18}$ with $10\,\text{s}$ LIQ).
- Transverse-field Site 2 Line $b$ at $195\,\text{K}$ ($18.94\,\text{Hz}$, $^{19}\text{F}+T_{1Q}+\text{rad}$): $T_2 = 16.8\,\text{ms}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 1.42 \times 10^{-21}$ ($4.89 \times 10^{-20}$ with $10\,\text{s}$ LIQ).
- Transverse-field Site 2 Line $b$ at $\le 20\,\text{K}$ ($5.681\,\text{Hz}$, $^{19}\text{F}$-limited): $T_2 = 56.0\,\text{ms}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 7.76 \times 10^{-22}$ ($1.47 \times 10^{-20}$ with $10\,\text{s}$ LIQ).
- Transverse-field Site 2 Line $c$ at $\le 20\,\text{K}$ ($0.535\,\text{Hz}$): $T_2 = 595\,\text{ms}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 2.38 \times 10^{-22}$ ($1.40 \times 10^{-21}$ with $10\,\text{s}$ LIQ).
- Cryogenic ZEFOZ Site 2 Line $e$ ($0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$) at $20\,\text{K}$ ($2.878\,\text{mHz}$, $^{19}\text{F}+T_{1Q}+\text{rad}$): $T_2 = 110.6\,\text{s}$, $\sigma_y^{\rm QPN}(1\,\text{s}) = 1.75 \times 10^{-23}$ ($1.90 \times 10^{-23}$ with $10\,\text{s}$ LIQ); at $4\,\text{K}$ ($1.933\,\text{mHz}$, 2nd-order $^{19}\text{F}+\text{rad}$): **$T_2 = 164.6\,\text{s}$**, **$\sigma_y^{\rm QPN}(1\,\text{s}) = 1.43 \times 10^{-23}$** ($1.52 \times 10^{-23}$ with $10\,\text{s}$ LIQ; vs. ultimate radiative limit $5.17 \times 10^{-24}$ at $T_2 = 1260\,\text{s}$).

## Verification

Executed `cd /tmp && python3 /workspace/submission/PC-000334/verify.py` (Python 3.12, `numpy`, `scipy`, no network access; exit code `0`, total runtime `7.81 s`). Verbatim output:

```text
==============================================================================
SECTION 1: RADIATIVE BRANCHING RATIO & DARK/RADIATION QUENCHING BOUNDS
==============================================================================
Site-resolved unquenched lifetimes (Hiraki et al. 2509.00041 Table 5 [Appendix], stat 1-sigma):
  Site 1 (O-center): tau = 628.64 +/- 0.79 s  (chi2/dof=3.41/2)
  Site 2 (D211):     tau = 630.88 +/- 0.90 s  (chi2/dof=2.46/2)
  Site 3 (D01):      tau = 618.23 +/- 4.94 s  (chi2/dof=0.87/1)
  Site 4 (D200):     tau = 620.05 +/- 2.59 s  (chi2/dof=1.88/1)
  Sites 3+4 pooled:  tau = 619.66 +/- 2.29 s  (chi2/dof=2.85/3)
Model-independent differential decay rates (zero local-field / tau_vac dependence):
  Gamma(S1)-Gamma(S2)    = +5.65 +/- 3.02 us^-1 (+1.87 sigma) => |Delta Gamma_nr| <= 11.57 us^-1 (< 0.73% of Gamma_rad, 95% CL)
  Gamma(S3+4)-Gamma(S2)  = +28.70 +/- 6.39 us^-1 (+4.49 sigma; +1.81%)
  Gamma(S3+4)-Gamma(S1+2)= +25.50 +/- 6.16 us^-1 (+4.14 sigma; +1.61%)
Concentration slope dGamma/dn_Th (S1+S2 combined, 2509.00041 conc 0.4/0.8/5.0e18 cm^-3):
  Primary: +0.71 +/- 0.73 us^-1/(10^18 cm^-3) => 95% CL |dGamma/dn_Th| <= 2.15 us^-1/(10^18 cm^-3)
  Check (2610.04205 conc 0.3/0.8/4.0e18): +0.96 +/- 0.93 => <= 2.79 us^-1/(10^18 cm^-3)
Global bulk CaF2 lifetime (6 expts): 629.90 +/- 0.56 s (chi2/dof=10.16/5, PDG S=1.43 => +/-0.80 s; conservative 630.0 +/- 3.0 s)
  Natural radiative FWHM = 1/(2*pi*tau_c) = 0.2526 mHz, T_2_max = 2*tau_c = 1260.0 s
Common-mode radiative branching ratio B_rad lower bounds (vs Yamaguchi 2024 T1/2 = 1400 +600/-300 s):
  Unconstrained MLE at F=n^3: B_hat = 1.242 (>1, constrained max at physical boundary B=1)
  M1 exact n^3 (n = 1.585 +/- 0.005)          | F=3.982+/-0.038 | Bay90>=0.55 (asym>=0.52, Bay95>=0.45, Prof90>=0.73) | Split-tau>=0.72 | Gnr<=7.22e-4 s^-1
  M1 n^3 + conservative +/-15% EB/local-field | F=3.982+/-0.597 | Bay90>=0.53 (asym>=0.51, Bay95>=0.44, Prof90>=0.71) | Split-tau>=0.68 | Gnr<=7.40e-4 s^-1
  E1 Lorentz-cavity stress-test (+/-5%)       | F=3.586+/-0.179 | Bay90>=0.54 (asym>=0.52, Bay95>=0.45, Prof90>=0.69) | Split-tau>=0.68 | Gnr<=7.30e-4 s^-1
  E1 empty-cavity stress-test (+/-5%)         | F=2.481+/-0.124 | Bay90>=0.47 (asym>=0.45, Bay95>=0.39, Prof90>=0.49) | Split-tau>=0.53 | Gnr<=8.46e-4 s^-1

==============================================================================
SECTION 2: EXACT ZERO-FIELD 19F SPIN-BATH DEPHASING & 512x512 ED VALIDATION
==============================================================================
Benchmark 1 — CaF2 19F NMR Van Vleck sqrt(M2) (a=5.463 A):
  [100]: 3.569 G (Bruce 1957: 3.60 G) | [110]: 2.195 G (2.22 G) | [111]: 1.475 G (1.50 G)
Infinite-3D-lattice exact zero-field non-secular 19F bath moments (R_B=26 A, R_pair=10.5 A):
  Pristine O_h CaF2             : S6=20.639 | B_rms=7.298 G | tau_flip=[10.04 10.04 10.04] us | B_a^2*tau_a=[178.3 178.3 178.3] G^2*us
  Unrelaxed C2v + 2Fi- (EFG)    : S6=22.639 | B_rms=7.644 G | tau_flip=[8.19 8.19 8.56] us | B_a^2*tau_a=[163.1 163.  159.4] G^2*us
  DFT-relaxed 2Fi- (C2v EFG)    : S6=26.206 | B_rms=8.224 G | tau_flip=[7.17 5.85 7.23] us | B_a^2*tau_a=[161.8 145.7 145.6] G^2*us
  DFT-relaxed 2Fi- (cubic frame): S6=26.206 | B_rms=8.224 G | tau_flip=[6.38 6.38 7.23] us | B_a^2*tau_a=[151.4 151.4 145.6] G^2*us
  10-coord F_90 (C3v EFG)       : S6=26.155 | B_rms=8.216 G | tau_flip=[7.76 7.76 7.5 ] us | B_a^2*tau_a=[172.7 172.7 172.1] G^2*us

Benchmark 2 — Kazakov (2012) Eq. (71) exact algebraic verification (alpha=1, H^2=48.5 G^2, tc=15 us, eta=0):
  Exact <1e-12 match to Kazakov Eq.(71) on Lines a,b,d,e & c(x/y-pol) (~2.5% vs Kazakov's rounded printed numbers);
  on c(z-pol), exact 2x2 dissipator also captures the -24/15 mu_e*mu_g secular coherence-transfer term.
  Line b: 244.95 Hz (Kaz: 251) | Line a: 81.76 Hz (Kaz: 84) | Line d: 105.99 Hz (Kaz: 108) | Line e: 153.47 Hz (Kaz: 158)

Exact Site 2 Kramers doublet Pauli moments (eta=0.59163, mu_g=+0.366, mu_e=-0.378 mu_N):
  g_1/2: [0.07403 0.33282 0.04322] mu_N
  g_3/2: [0.13515 0.12175 0.1861 ] mu_N
  g_5/2: [0.01042 0.00853 0.36249] mu_N
  e_1/2: [-0.17469 -0.31578 -0.11247] mu_N
  e_3/2: [-0.07731 -0.06378 -0.36447] mu_N

Updated Zero-Field Homogeneous Linewidths (Gaussian bath alpha=1.2533; shape bracket [Abragam 0.848x, Fine 1.253x]):
  Site 2 (eta = 0.59163, DFT-relaxed 2Fi- in true C2v EFG frame [1-10],[110],[001]):
    Line b (5/2->3/2): avg FWHM=718.3 Hz (T2=0.44 ms) | x: FWHM=714.7Hz (s=0.1519), y: FWHM=722.4Hz (s=0.1754)
    Line a (3/2->1/2): avg FWHM=419.5 Hz (T2=0.76 ms) | x: FWHM=171.3Hz (s=0.0444), y: FWHM=516.2Hz (s=0.1321), z: FWHM=199.6Hz (s=0.0079)
    Line c (1/2->1/2): avg FWHM=632.2 Hz (T2=0.50 ms) | x: FWHM=582.3Hz (s=0.1135), y: FWHM=98.4Hz (s=0.0080), z: FWHM=684.9Hz (s=0.1883)
    Line d (3/2->3/2): avg FWHM=470.1 Hz (T2=0.68 ms) | x: FWHM=93.2Hz (s=0.0102), y: FWHM=113.7Hz (s=0.0065), z: FWHM=516.6Hz (s=0.1323)
    Line e (1/2->3/2): avg FWHM=374.3 Hz (T2=0.85 ms) | x: FWHM=318.0Hz (s=0.0110), y: FWHM=465.1Hz (s=0.0099), z: FWHM=267.9Hz (s=0.0026)
  Site 2 Line b comparisons: cubic-frame DFT-2Fi- = 718.0 Hz | pristine O_h = 878.5 Hz (T2=0.36 ms)
  Frozen Site 1 (eta=0, C3v F_90 EFG frame): Line b FWHM = 871.8 Hz, Line a FWHM = 388.9 Hz

Exact 512x512 Zero-Field ED Validation (229Th + distorted 19F_8, Line b pol x):
  Trace vs analytical pair formula: exact match to <1e-11 (tau_flip = [15.42 15.41 15.44] us)
  t =  20 us ( 1.3 tau_flip): C_ED = 0.9652 vs C_GaussCum = 0.9652 (diff = -0.0000)
  t =  40 us ( 2.6 tau_flip): C_ED = 0.8976 vs C_GaussCum = 0.8977 (diff = -0.0001)
  t =  80 us ( 5.2 tau_flip): C_ED = 0.7651 vs C_GaussCum = 0.7685 (diff = -0.0034)
  t = 150 us ( 9.7 tau_flip): C_ED = 0.5786 vs C_GaussCum = 0.5853 (diff = -0.0066)

==============================================================================
SECTION 3: HIGH-FIELD NON-MARKOVIAN SPIN BATH, ECHO/CPMG-N & VUV RABI LIMIT
==============================================================================
Site 2 Line b exact longitudinal differential moment |m_e,z - m_g,z| = 0.72696 mu_N
Infinite-3D-lattice high-field dynamics (N_in=160 inner spins, R=9.6 A, Gaussian bath; 4x4 CCE-2 verified to <1e-12):
  B0 || [100]: sqrt(M2)/2pi=  452 Hz, tau_flip= 32.0 us, kappa=0.091 | FID=3.115 ms, Echo(cum)=3.166 ms, Echo(CCE2)=0.435 ms | CPMG-4=3.319 ms, CPMG-16=3.932 ms, CPMG-64=6.371 ms
  B0 || [110]: sqrt(M2)/2pi= 1634 Hz, tau_flip= 43.0 us, kappa=0.442 | FID=0.210 ms, Echo(cum)=0.279 ms, Echo(CCE2)=0.160 ms | CPMG-4=0.470 ms, CPMG-16=1.181 ms, CPMG-64=3.638 ms
  B0 || [111]: sqrt(M2)/2pi= 1869 Hz, tau_flip= 58.0 us, kappa=0.682 | FID=0.146 ms, Echo(cum)=0.235 ms, Echo(CCE2)=0.172 ms | CPMG-4=0.467 ms, CPMG-16=1.335 ms, CPMG-64=4.356 ms
VUV M1 optical CPMG check (148.38 nm, n=1.585, tau=630 s, exact Line b BR=0.6550):
  10 uW CW at w0=50 um (I=0.255 W/cm^2) => f_Rabi = 14.5 Hz (t_pi = 34.5 ms)
  Optical CPMG threshold (t_pi=10 us < tau_flip, f_Rabi=50 kHz): I = 3.04e+06 W/cm^2 (infeasible CW!)

==============================================================================
SECTION 4: TRANSVERSE-FIELD QUENCHING & EXACT 3D ZEFOZ SWEET SPOT (SITE 2)
==============================================================================
High-field parallel 19F FWHM coefficient K_hf = FWHM_19F / (v_eff/mu_N)^2 [Hz / mu_N^2]:
  Pristine O_h:  [100]=195, [110]=3424, [111]=6042
  DFT-2Fi-:      [010]=1875 (9.6x vs pristine [100]!), [001]=915, [110]=3370, [1-10]=2883

Site 2 Line b transverse-field quenching (B0 || y_EFG; exact 3D secular coupling + intra-doublet T1 check):
  B0=0.05 T: fZg=  6.5 kHz, fZe=  48.6 kHz (T1 supp=8.3e-01) | br0 (s=0.0761): |v|=0.0552 mu_N, FWHM= 5.72 Hz [cub] / 10.28 Hz [C2v] | br1 (s=0.0877): |v|=0.0723, FWHM= 9.81/17.63 Hz
  B0=0.25 T: fZg= 32.5 kHz, fZe= 243.1 kHz (T1 supp=9.1e-03) | br0 (s=0.0761): |v|=0.0551 mu_N, FWHM= 5.70 Hz [cub] / 10.25 Hz [C2v] | br1 (s=0.0876): |v|=0.0724, FWHM= 9.83/17.67 Hz
  B0=0.50 T: fZg= 65.0 kHz, fZe= 486.1 kHz (T1 supp=6.9e-09) | br0 (s=0.0762): |v|=0.0550 mu_N, FWHM= 5.68 Hz [cub] / 10.21 Hz [C2v] | br1 (s=0.0876): |v|=0.0725, FWHM= 9.85/17.71 Hz
  B0=1.00 T: fZg=130.1 kHz, fZe= 972.2 kHz (T1 supp=2.4e-33) | br0 (s=0.0763): |v|=0.0548 mu_N, FWHM= 5.63 Hz [cub] / 10.13 Hz [C2v] | br1 (s=0.0875): |v|=0.0727, FWHM= 9.90/17.80 Hz
Exact 3D-vector comparison of high-field lines at B0=0.25-0.50 T (DFT-2Fi- [cub EFG] / [C2v EFG]):
  Line b bright (B0||z, 0.25T, s=0.1637): |v|=0.7270 mu_N => FWHM_19F =  483.8 Hz (z=[001])
  Line b br0 (D211 10.7 deg tilt, 0.5T, s=0.0219): |v|=0.1015 mu_N => FWHM_19F =  14.3 Hz [cub] /  19.0 Hz [C2v]
  Line c (1/2->1/2, B0||y, 0.25T, s=0.0039): |v|=0.0169 mu_N => FWHM_19F =  0.53 Hz [cub] /  0.96 Hz [C2v] (fZg=1268 kHz)
  Line a (3/2->1/2, B0||x, 0.25T, s=0.0225): |v|=0.0410 mu_N => FWHM_19F =  3.16 Hz [cub] /  4.86 Hz [C2v] (fZg=515 kHz)
  Line b 2x-FWHM tilt tolerance around y_EFG (exact 3D, B0=0.5T): delta_theta <= 0.28 deg [cub] / 0.36 deg [C2v]
  Line c wide angular tolerance (15 deg tilt, 0.25T): |v|=0.0203 mu_N => FWHM_19F = 0.48 Hz [cub] / 1.04 Hz [C2v]

EXACT 3D ZEFOZ CLOCK POINT — Site 2 Line e (ig=0 -> ie=2, B0 || x_EFG):
  B0* = 0.3979 T  (1-sigma nuclear-moment range: [0.052, 0.743] T)
  |grad nu_e(B0*)| = 1.45e-07 Hz/T  (exact 3D zero!)
  Diagonal Hessian (kHz/T^2): K_xx=+62.69, K_yy=+27670.3, K_zz=-32420.3
  M1 strength s = 0.00567 (100% x-pol), fZg = 449.2 kHz, fZe = 469.0 kHz, f_F = 15.95 MHz
  Adiabaticity hierarchy: 1/(2pi tau_q) ~ 10.4 kHz << fZ ~ 460 kHz << f_F = 15.95 MHz (non-sec AC-Zeeman <= 8.6e-04)
  Exact spin-1/2 quadratic 19F FWHM (4-spin trace verified to <1e-13):
    Cubic EFG: Bsec=[2.46 3.02 2.92] G, tau_q=15.27 us => FWHM = 1.68 mHz (T2_19F = 189.4 s)
    C2v   EFG: Bsec=[2.95 2.3  2.92] G, tau_q=22.28 us => FWHM = 1.26 mHz (T2_19F = 252.8 s)
    Conservative isotropic upper bound: FWHM = 15.07 mHz (T2_19F = 21.1 s)
  Exact 3D angular alignment for FWHM_19F < 1 Hz: delta_theta <= 0.84 deg [cub] / 0.68 deg [C2v]
  High-field scan note: weak Line b (4->2, B0||z) ZEFOZ at B0*=4.98 T (s=1.52e-04, sensitive to mu_e/mu_g)

==============================================================================
SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT MAGNETIC DIPOLAR BROADENING
==============================================================================
Intra-dimer 229Th-229Th orientation-averaged rms dipolar splitting (Wang & Zhao 2612.12630 distances; max aligned <= sqrt(5)x):
  Site 2 (D_211, 6.37 A)  : B0=0/B0||z Line b =  2.959 Hz | B0||y (0.5T) Line b = 0.1501 Hz | Line e ZEFOZ = 0 Hz (1st order)
  Site 4 (D_200, 5.10 A)  : B0=0/B0||z Line b =  5.766 Hz | B0||y (0.5T) Line b = 0.2924 Hz | Line e ZEFOZ = 0 Hz (1st order)
  Site 3 (D_01, 4.00 A)   : B0=0/B0||z Line b = 11.950 Hz | B0||y (0.5T) Line b = 0.6061 Hz | Line e ZEFOZ = 0 Hz (1st order)
Statistical inter-dopant 229Th-229Th dipolar FWHM (upper bound on homogeneous Th-Th broadening):
  n_Th = 1e+17 cm^-3: Line b (B0||z) =  0.56 mHz | Line b (B0||y) = 0.033 mHz
  n_Th = 1e+18 cm^-3: Line b (B0||z) =  5.59 mHz | Line b (B0||y) = 0.331 mHz
  n_Th = 4e+18 cm^-3: Line b (B0||z) = 22.37 mHz | Line b (B0||y) = 1.326 mHz

==============================================================================
SECTION 6: PHONON HOMOGENEOUS BROADENING (SOD, RAMAN, T_1Q) & SITE-1 HOPPING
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

6.2-6.3 Complete Phonon Broadening Budget vs T (V_lig=55 V/A^2=V_zz/2; S_c(260K)=17.3, S_e(260K)=45.7 kHz/K):
   T(K) |  eta_d |   Ram b<= |   Ram e<= |      T1Q FWHM [lo,hi] (Hz) | |dnu_e/dT|
    4.0 |  1.24x |  7.48e-10 |  6.95e-09 | 1.10e-09 [4.1e-10,2.7e-09] |   2.07e+00
   20.0 | 13.58x |  6.40e-04 |  5.94e-03 | 9.44e-04 [3.5e-04,2.3e-03] |   2.59e+02
   40.0 |  2.73x |  1.59e-02 |  1.48e-01 | 2.35e-02 [8.8e-03,5.7e-02] |   2.06e+03
   77.0 |  1.00x |  2.96e-01 |  2.75e+00 | 4.37e-01 [1.6e-01,1.0e+00] |   1.19e+04
  150.0 |  1.00x |  4.17e+00 |  3.88e+01 | 6.16e+00 [2.3e+00,1.5e+01] |   3.28e+04
  195.0 |  1.00x |  8.98e+00 |  8.34e+01 | 1.33e+01 [5.0e+00,3.2e+01] |   4.00e+04
  293.0 |  1.00x |  2.50e+01 |  2.32e+02 | 3.69e+01 [1.4e+01,8.8e+01] |   4.75e+04

6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403, Line b):
  Below frozen 19F floor (872 Hz): T < 70.8 K | < 1 Hz: T < 53.9 K | < 0.2526 mHz rad limit: T < 41.7 K

==============================================================================
SECTION 7: FUNDAMENTAL COHERENCE & CLOCK-STABILITY LIMITS (N_eff = 10^12)
==============================================================================
  Operating regime                                   |  FWHM (Hz) |   T_2 (ms) | QPN Ramsey(1s) |  QPN+10s LIQ
  1. Current EFG-inhom (C10/TS1 Line b)              |   2.86e+04 |    0.01113 |       5.51e-20 |     7.38e-17
  2. Zero-field 19F hom (Site 2 Line b, 2Fi-)        |      718.3 |     0.4431 |       8.73e-21 |     1.85e-18
  3. Transv B0||y (Line b, 195K, 19F+T1Q mid+rad)    |      18.94 |      16.81 |       1.42e-21 |     4.89e-20
  4. Transv B0||y (Line b, <=20K, 19F+T1Q+rad)       |      5.681 |      56.03 |       7.76e-22 |     1.47e-20
  5. Transv B0||y (Line c, <=20K, 19F+T1Q+rad)       |     0.5349 |      595.1 |       2.38e-22 |     1.40e-21
  6. ZEFOZ B0||x 0.40T (Line e, 20K, 19F+T1Q+rad)    |   0.002878 |  1.106e+05 |       1.75e-23 |     1.90e-23
  7. ZEFOZ B0||x 0.40T (Line e, 4K, 2nd-ord 19F+rad) |   0.001933 |  1.646e+05 |       1.43e-23 |     1.52e-23
  8. Radiative T1 limit (2*tau_rad = 1260 s)         |  0.0002526 |   1.26e+06 |       5.17e-24 |     5.22e-24

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 7.81 s
==============================================================================
```

## Sources

### Primary arXiv Sources (All 19 Opened and Read in Full: 18 LaTeX Sources + 1 PDF)

1. G. A. Kazakov et al., *Performance of a $^{229}$Thorium solid-state nuclear clock*, New J. Phys. **14**, 083019 (2012) — [arXiv:1204.3268](https://arxiv.org/abs/1204.3268), DOI: `10.1088/1367-2630/14/8/083019`.
2. S. Kraemer et al., *Observation of the radiative decay of the $^{229}$Th nuclear clock isomer*, Nature **617**, 706 (2023) — [arXiv:2209.10276](https://arxiv.org/abs/2209.10276), DOI: `10.1038/s41586-023-05894-z`.
3. T. Hiraki et al., *Controlling $^{229}$Th isomeric state population in a VUV transparent crystal*, Nature Commun. **15**, 5536 (2024) — [arXiv:2405.09577](https://arxiv.org/abs/2405.09577), DOI: `10.1038/s41467-024-49631-0`.
4. C. Zhang et al., *Frequency ratio of the $^{229\mathrm{m}}$Th nuclear isomeric transition and the $^{87}$Sr atomic clock*, Nature **633**, 63 (2024) — [arXiv:2406.18719](https://arxiv.org/abs/2406.18719) (PDF), DOI: `10.1038/s41586-024-07839-6`.
5. J. S. Higgins et al., *Temperature sensitivity of a Thorium-229 solid-state nuclear clock*, Phys. Rev. Lett. **134**, 113801 (2025) — [arXiv:2409.11590](https://arxiv.org/abs/2409.11590), DOI: `10.1103/PhysRevLett.134.113801`.
6. F. Schaden et al., *Laser-Induced Quenching of the Th-229 Nuclear Clock Isomer in Calcium Fluoride*, Phys. Rev. Research **7**, L022036 (2025) — [arXiv:2412.12339](https://arxiv.org/abs/2412.12339), DOI: `10.1103/PhysRevResearch.7.L022036`.
7. M. Guan et al., *X-ray-induced quenching of the $^{229}$Th clock isomer in CaF$_2$*, Phys. Rev. Lett. **136**, 013203 (2026) — [arXiv:2505.03852](https://arxiv.org/abs/2505.03852), DOI: `10.1103/75bb-thn7`.
8. T. Ooi et al., *Frequency reproducibility of solid-state Th-229 nuclear clocks*, Nature **650**, 72–78 (2026) — [arXiv:2507.01180](https://arxiv.org/abs/2507.01180), DOI: `10.1038/s41586-025-09999-5`.
9. T. Hiraki et al., *Laser Mössbauer spectroscopy of $^{229}$Th*, Science **393**, 795–799 (2026) — [arXiv:2509.00041](https://arxiv.org/abs/2509.00041).
10. L. Toscani De Col et al., *A thorium-229 optical nuclear clock with feedback loop*, Nature **658**, 897–902 (2026) — [arXiv:2606.04997](https://arxiv.org/abs/2606.04997).
11. B. Huang et al., *A nuclear clock synchronized to $^{229}$Th*, Nature **658**, 903–908 (2026) — [arXiv:2606.08870](https://arxiv.org/abs/2606.08870), DOI: `10.1038/s41586-026-11122-1`.
12. A. Derevianko, R. Elwell, E. R. Hudson, *Colloquium: Nuclear clocks* (Oct 2026) — [arXiv:2606.11048](https://arxiv.org/abs/2606.11048).
13. Y. Elskens et al., *Exploring $\alpha$- and $\beta$-decay-induced quenching of the $^{229}$Th nuclear-clock isomer in solid-state hosts* (Jul 2026) — [arXiv:2607.21245](https://arxiv.org/abs/2607.21245).
14. M. Guan et al., *Defect Dynamics and Isomer Quenching in $^{229}$Th:CaF$_2$ Crystals* (Sep 2026) — [arXiv:2609.38843](https://arxiv.org/abs/2609.38843).
15. K. Li et al., *Origin of the inhomogeneous linewidth in a solid state $^{229}$Th:CaF$_2$ nuclear clock* (Oct 2026) — [arXiv:2610.04205](https://arxiv.org/abs/2610.04205).
16. Y. Li et al., *Th$^{4+}$ ion cluster structures and electric field gradients in $^{229}$Th:CaF$_2$* (Oct 2026) — [arXiv:2610.39288](https://arxiv.org/abs/2610.39288).
17. H. Wang & R. Zhao, *Identification of the thorium defect sites in $^{229}$Th:CaF$_2$ nuclear clocks* (Dec 2026) — [arXiv:2612.12630](https://arxiv.org/abs/2612.12630).
18. M. Pimon et al., *Thermal collapse and dynamical narrowing of a Th-229 nuclear clock transition in Calcium Fluoride* (Dec 2026) — [arXiv:2612.15403](https://arxiv.org/abs/2612.15403).
19. F. Schaden et al., *Suppression of laser damage in Th:CaF$_2$ for solid-state nuclear clocks* (Dec 2026) — [arXiv:2612.38708](https://arxiv.org/abs/2612.38708).

### Secondary & Classic Benchmark References (Cited via Primary Sources Above or Standard NMR / Optical Literature)

- A. Yamaguchi et al., *Nature* **629**, 62–66 (2024) [$T_{1/2}^{\rm vac} = 1400^{+600}_{-300}\,\text{s}$, $\mu_m = -0.378(8)\,\mu_N$; cited in `2405.09577`, `2606.11048`]; J. Tiedau et al., *Phys. Rev. Lett.* **132**, 182501 (2024) [$\tau_{\rm CaF_2} = 630(15)\,\text{s}$; cited in `2606.11048`]; S. G. Porsev, M. S. Safronova & M. G. Kozlov, *Phys. Rev. Lett.* **127**, 253001 (2021) [$\mu_g = +0.366(6)\,\mu_N$, $Q_g = 3.11(2)\,e\text{b}$; cited in `2606.11048`].
- J. H. Van Vleck, *Phys. Rev.* **74**, 1168 (1948) and C. R. Bruce, *Phys. Rev.* **107**, 43 (1957) [$\text{CaF}_2$ $^{19}\text{F}$ NMR second-moment benchmark: $\sqrt{M_2} = 3.60, 2.22, 1.50\,\text{G}$]; A. Abragam, *The Principles of Nuclear Magnetism* (1961); B. V. Fine, *Phys. Rev. Lett.* **94**, 247601 (2005) [cited in `2606.11048`].
- R. Brout & W. Visscher, *Phys. Rev. Lett.* **9**, 54 (1962) and P. G. Dawber & R. J. Elliott, *Proc. R. Soc. A* **273**, 222 (1963) [heavy-impurity mass-defect LDOS]; D. E. McCumber & M. D. Sturge, *J. Appl. Phys.* **34**, 1682 (1963) [ruby $R_1$ two-phonon Raman benchmark]; J. Van Kranendonk, *Physica* **20**, 781 (1954) and E. G. Wikner, W. E. Blumberg & E. L. Hahn, *Phys. Rev.* **118**, 631 (1960) [alkali-halide $T_{1Q}$ benchmark; cited in `1204.3268`].

## Comparison with known results

- **Earlier GitHub submissions for PC-000334 / PC-334**: Verified **0 earlier submissions** in `OpenRSI-Foundation/physics-commons` (searched titles and bodies for `"[PC-334]"`, `"PC-334"`, and `"PC-000334"`).
- **Comparison against published literature**:

| Quantity / Open Question | Best Published Result (through Dec 2026) | This Work (`verify.py`) | What Is Genuinely New |
| :--- | :--- | :--- | :--- |
| Common-mode $B_{\rm rad}$ (90% CL) | $\ge 0.45$ (*Basso*) / $\ge 0.37$ (*Alto*) from X-ray yield (`2405.09577`) | $\ge 0.55$ (Rate-Gauss Bay; $\ge 0.52$ asym; $\ge 0.73$ exact profile-lik) for M1 $n^3$; $\ge 0.53$ ($\ge 0.71$ prof-lik) with $\pm 15\%$ EB/local-field; $\ge 0.47$ E1 empty-cavity check | Unified 6-experiment lifetime meta-analysis vs. trapped-ion $\Gamma_{\rm vac}$ with exact profile-likelihood and local-field/EB sensitivity analysis |
| Site-dependent & concentration dark quenching | Qualitative statement *"no clear discrepancies"* (`2509.00041`); $\sim 10^{-5}$ self-rad (`2607.21245`) | $\|\Delta\Gamma_{\rm nr}^{\rm S1-S2}\| \le 11.57\,\mu\text{s}^{-1}$ ($< 0.73\%$, 95% CL); $\|d\Gamma/dn_{\rm Th}\| \le 2.15\,\mu\text{s}^{-1}/(10^{18}\,\text{cm}^{-3})$ ($\le 2.79$ with `2610.04205` conc.); **Sites 3+4 $+4.49\sigma$ ($+1.81\%$) faster than Site 2** | Tightest model-independent differential & concentration bounds; previously unremarked $4.5\sigma$ Sites 3+4 lifetime shortening anomaly with explicit acquisition-window caveat |
| Zero-field $^{19}\text{F}$ homogeneous FWHM (Site 2 Line $b$) | Kazakov (`1204.3268`): $502\,\text{Hz}$ ($\Gamma = 251\,\text{Hz}$, outdated $\mu_e = -0.076\,\mu_N$, $\eta = 0$, Markovian); `2606.11048` notes non-Markovian gap ($\lesssim 20\,\text{kHz}$); `2610.04205` exp bound $\lesssim 5\,\text{kHz}$ | **$718.3\,\text{Hz}$** ($T_2 = 0.44\,\text{ms}$) in DFT-relaxed $2\text{F}_i^-$ $C_{2v}$ EFG frame ($878.5\,\text{Hz}$ pristine $O_h$; shape bracket $[0.848, 1.253]\times$); $512 \times 512$ ED verified to $< 0.007$ up to $9.7\,\tau_{\rm flip}$; strong polarization selectivity ($171.3$ vs. $516.2\,\text{Hz}$ on Line $a$) | First non-Markovian 3D lattice + exact $512\times 512$ ED calculation with real $(\mu_g, \mu_e)$, real Site 2 $\eta = 0.59163$, true EFG frames, and explicit interstitial $2\text{F}_i^-$ relaxation |
| High-field $^{19}\text{F}$ spin-bath & CPMG decoupling | No published 3D CCE-2 / filter-function / VUV Rabi analysis for $^{229}\text{Th:CaF}_2$ | Exact $\frac{1}{32}C_2 T^4$ Hahn-echo theorem; $9.6\times$ breaking of $[100]$ magic angle by $2\text{F}_i^-$; CCE-2 dense-bath $\kappa \ll 1$ diagnostic; optical CPMG requires $3.04 \times 10^6\,\text{W/cm}^2$ (infeasible CW) | Proves why interstitials alter high-field $K_{\rm hf}$ by $9.6\times$ and why passive magnetic sweet spots replace optical CPMG |
| Magnetic-field coherence sweet spots (Site 2) | None published for $^{229}\text{Th:CaF}_2$ | **Transverse quenching** ($\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG} \ge 0.25\,\text{T}$): Line $b$ **$5.68\,\text{Hz}$** [cub] / $10.21\,\text{Hz}$ [$C_{2v}$] ($70\text{--}126\times$ drop), Line $c$ **$0.53 / 0.96\,\text{Hz}$** ($\delta\theta = 15^\circ$); **exact 3D ZEFOZ** on Line $e$ at **$0.3979\,\text{T}\,\hat{\mathbf{x}}_{\rm EFG}$** (exact spin-$1/2$ $\mathrm{FWHM}_{\rm quad} = 1.68\,\text{mHz}$ [cub] / $1.26\,\text{mHz}$ [$C_{2v}$], $T_{2,19\text{F}} = 189\text{--}253\,\text{s}$) | Discovery and exact 3D-vector + spin-$1/2$ Hessian/tolerance characterization of transverse-field Kramers quenching and an exact 3D ZEFOZ point on Site 2 |
| Intra-dimer $^{229}\text{Th}$–$^{229}\text{Th}$ dipolar splitting ($\mathrm{D}_{211}$) | Qualitative *"a few hertz"* at $B_0 = 0$ (`2612.12630`) | $2.96\,\text{Hz}$ at $B_0 = 0$, suppressed to **$0.150\,\text{Hz}$** under transverse $\mathbf{B}_0 \parallel \hat{\mathbf{y}}_{\rm EFG}$ and **$0\,\text{Hz}$** (1st order) at Line $e$ ZEFOZ | Exact Kramers-truncated intra-dimer & Anderson–Weiss inter-dopant bounds proving dimerization does not block sub-Hz clock operation |
| Second-order Doppler (SOD) homogeneous broadening | Kazakov (`1204.3268`): $0.93\,T\,\text{Hz}$ ($273\,\text{Hz}$ at $293\,\text{K}$), widely repeated | **$9.76 \times 10^{-8}\,\text{Hz}$** at $293\,\text{K}$ ($4.23 \times 10^{-8}\,\text{Hz}$ at $195\,\text{K}$), including exact Brout–Visscher heavy-$^{229}\text{Th}$ LDOS ($T_{\rm res} = 136\,\text{K}$) | Corrects $3.00 \times 10^9\times$ un-narrowed static SOD error in `1204.3268` |
| Phonon Raman pure dephasing & $T_{1Q}(T)$ | Kazakov (`1204.3268`): $T_{1Q} \sim 5\text{--}100\,\text{Hz}$ at $300\,\text{K}$ with naive $T^2$ scaling; Raman pure unquantified | Raman pure $\le 8.98\,\text{Hz}$ ($195\,\text{K}$), $\le 0.64\,\text{mHz}$ ($20\,\text{K}$) on Line $b$ ($\le 5.94\,\text{mHz}$ at $20\,\text{K}$, $\le 6.95\,\text{nHz}$ at $4\,\text{K}$ on Line $e$); benchmarked $T_{1Q} = 13.3\,[5.0\text{--}32]\,\text{Hz}$ ($195\,\text{K}$), $0.94\,\text{mHz}$ ($20\,\text{K}$); Site-1 hopping $< ^{19}\text{F}$ below $70.8\,\text{K}$ | Identifies $T_{1Q}$ as the hidden bottleneck at $T_0 = 195\,\text{K}$ once $^{19}\text{F}$ is quenched, and quantifies cryogenic $T \le 20\,\text{K}$ phonon & thermal-shift freeze-out across Lines $b$–$e$ |
| Fundamental coherence & QPN clock limit ($N_{\rm eff} = 10^{12}$) | Kazakov (`1204.3268`): $1.6 \times 10^{-17}/\sqrt{\tau}$ (fluorescence); Huang (`2606.08870`) / Toscani De Col (`2606.04997`) exp: $5\times 10^{-13}$ / $3\times 10^{-12}/\sqrt{\tau}$ | $T_2 = 0.443\,\text{ms}$ ($B_0=0$) $\to$ $16.8\text{--}56.0\,\text{ms}$ (transverse Line $b$) $\to$ **$111\text{--}165\,\text{s}$** (cryogenic Line $e$ ZEFOZ + rad, $\sigma_y^{\rm QPN}(1\,\text{s}) = 1.43\text{--}1.75 \times 10^{-23}$) | Extends the fundamental $^{229}\text{Th:CaF}_2$ coherence ceiling by $> 3.7 \times 10^5\times$ over zero-field $^{19}\text{F}$ limits to within an order of magnitude of the radiative $2\tau_{\rm rad} = 1260\,\text{s}$ bound |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-037 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
