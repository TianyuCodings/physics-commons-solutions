# PC-8176 (PC-008176): Controlled Nuclear-Structure Calculation of the $^{133}\mathrm{Cs}$ (and $^{205}\mathrm{Tl}$) Anapole Moment in Terms of Weak Nucleon Couplings

## Result

We perform a self-consistent, multi-functional nuclear energy-density-functional (EDF) plus quasiparticle random-phase approximation (QRPA) calculation of the $^{133}\mathrm{Cs}$ and $^{205}\mathrm{Tl}$ nuclear anapole moments with **full finite-range parity-violating nucleon–nucleon (PVNN) potentials** in both the Desplanques–Donoghue–Holstein (DDH) and Chiral Effective Field Theory (ChEFT NLO+TPE) frameworks, **modern realistic coupled-cluster short-range correlations** (`AV18` and `CD-Bonn`, replacing Miller–Spencer), **finite-range two-body PV meson-exchange currents (MECs)**, **exact third-order BCS triangle core-polarization loops**, **full finite-range two-body Diagram IIa** (in both DDH and ChEFT), **beyond-spherical particle–vibration coupling (PVC)** across all 7 core EDFs plus bracketing neighbor even–even cores, **axial quadrupole deformation ($\beta_2$)** across all 7 core EDFs, and a **two-tier $6\times 6$ correlated theoretical uncertainty covariance matrix with zero hardcoded uncertainty percentages**.

### Uncertainty Architecture (Two-Tier Separation)

Every uncertainty in this work is cleanly separated into two tiers, with **no fixed percentages typed into the primary calculation**:
1. **Tier 1 — Directly Computed Within-Model Systematic ($\sigma_{\rm calc}$, $\Sigma_{\rm calc}$)**: Seven explicitly calculated covariance components propagated directly from live runs: $\Sigma_{\rm EDF}$ (7 benchmarked Skyrme EDFs), $\Sigma_{\rm SRC}$ (or $\Sigma_{\rm reg+SRC}$ in ChEFT), $\Sigma_{\rm spin}$ (SRC-averaged spin–isospin calibration and time-odd functional model), $\Sigma_{\rm pair}$ (SRC-averaged symmetric pairing brackets), $\Sigma_{\rm op}$ (SRC-averaged Extended-Siegert vs. Cartesian gauge difference), $\Sigma_{\rm PVC}$ (7-EDF PVC shifts plus bracketing neighbor-core phonons), and $\Sigma_{\rm def}$ (7-EDF axial $\beta_2 = \pm 0.10$ shifts for transitional $^{133}\mathrm{Cs}$; zero for spherical $I=1/2^+$ $^{205}\mathrm{Tl}$ where $\langle 1/2 \| Q_2 \| 1/2 \rangle \equiv 0$ and quadrupole collectivity enters through angular-momentum-conserving PVC).
2. **Tier 2 — Phenomenological $\mu$-Calibrated Beyond-1p1h (2p-2h) Proxy ($\sigma_{\rm 2p2h}^*$, $\Sigma_{\rm 2p2h}^{\rm (emp)}$; explicitly labeled as an uncalculated-physics model assumption, not an *ab initio* 2p-2h calculation)**: Because explicit second-RPA / 2p-2h tensor and $\Delta$-isobar correlations lie outside 1p-1h QRPA, we anchor this systematic directly to our own live 7-EDF magnetic-moment residual $\Delta g_s^{\rm emp} = (\mu_{\rm exp} - \bar{\mu}_{\rm QRPA}) / (\overline{\partial\mu/\partial g_s})$ (evaluated with standard pionic orbital-MEC $g$-factors $g_l^p = 1.10, g_l^n = -0.05$; Towner 1987) propagated to the live decomposed spin-current anapole vector $\bar{\mathbf{a}}_{\rm spin}$ with baseline transfer factor $\eta_{1^-/1^+} = 1.0$ (assuming $100\%$ transfer of the $1^+$ M1 spin-quenching residual to the $1^-$ spin-anapole vertex; explicit sensitivity across $\eta_{1^-/1^+} \in [0.5, 1.5]$ and naive $|\Delta\mu/\mu|$ scalings is reported in §4). Total uncertainties $\Sigma_{\rm tot} = \Sigma_{\rm calc} + \Sigma_{\rm 2p2h}^{\rm (emp)}$ are always reported alongside Tier 1 ($\Sigma_{\rm calc}$).

---

### 1. Controlled $^{133}\mathrm{Cs}$ and $^{205}\mathrm{Tl}$ DDH Response Coefficients & Derived Two-Tier Uncertainty Budget

Averaging across 7 benchmarked Skyrme EDFs (`SAMi`, `SLy4`, `SLy5`, `SkM*`, `SGII`, `SV-min`, `SV-bas`) and modern realistic SRCs (`AV18`, `CD-Bonn`) with spin–isospin interaction $(g_0, g_0') = (0.5, 0.9)$ and standard pionic orbital MEC $g_l^p = 1.10, g_l^n = -0.05$ calibrated to magnetic moments of 5 heavy odd-$A$ nuclei ($\mathrm{RMS} = 0.286\,\mu_N$; $\bar{\mu}_{\rm QRPA}(^{133}\mathrm{Cs}) = +2.521 \pm 0.051\,\mu_N$ vs. $\mu_{\rm exp} = +2.582\,\mu_N$, compared to $+1.65\,\mu_N$ in Haxton et al. 2002), the reduced anapole matrix elements $\langle I \| \hat{a}_1 / e \| I \rangle$ (Haxton Table V convention) and dimensionless Haxton/Johnson couplings $\kappa_a^{\rm Hax} = \frac{4\pi\alpha\sqrt{2}}{G_F M_p^2}\frac{\langle I \| \hat{a}_1/e \| I \rangle}{\sqrt{I(I+1)(2I+1)}}$ per $10^{-7}$ DDH coupling are:

#### $^{133}\mathrm{Cs}$ ($I^\pi = 7/2^+$, $\langle I \| \hat{I} \| I \rangle = \sqrt{126}$, $\kappa^{\rm Hax} = \frac{16}{63}\kappa^{\rm Khr}$; $\bar{\mu}_{\rm QRPA} = +2.521 \pm 0.051\,\mu_N$, $\Delta g_s^{\rm emp} = -0.0368$)

| Coupling | $\langle I \| \hat{a}_1/e \| I \rangle$ | $\pm\sigma_{\rm calc}$ (rel) | $\sigma_{\rm EDF}$ | $\sigma_{\rm SRC}$ | $\sigma_{\rm spin}$ | $\sigma_{\rm pair}$ | $\sigma_{\rm op}$ | $\sigma_{\rm PVC}$ | $\sigma_{\rm def}$ | $\sigma_{\rm 2p2h}^*$ | $\pm\sigma_{\rm tot}$ (rel) | $\kappa_a^{\rm Hax}$ ($\times 10^{-3}$ per $10^{-7}$, tot) | Haxton (2002) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $f_\pi$ | **$+47.52$** | $\pm 5.39$ (11.3%) | 2.13 | 1.64 | 3.15 | 0.73 | 0.64 | 0.74 | 3.22 | 2.39 | $\pm 5.89$ (12.4%) | $+5.35 \pm 0.66$ | $+60.74$ |
| $h_\rho^0$ | **$-16.02$** | $\pm 3.61$ (22.5%) | 1.02 | 3.01 | 0.75 | 0.27 | 0.93 | 0.34 | 1.15 | 0.79 | $\pm 3.69$ (23.1%) | $-1.80 \pm 0.42$ | $-15.78$ |
| $h_\rho^1$ | **$-4.47$** | $\pm 1.11$ (24.9%) | 0.22 | 0.91 | 0.42 | 0.06 | 0.25 | 0.08 | 0.32 | 0.18 | $\pm 1.13$ (25.2%) | $-0.50 \pm 0.13$ | $-3.87$ |
| $h_\rho^2$ | **$+0.09$** | $\pm 0.09$ (92.7%) | 0.03 | 0.03 | 0.07 | 0.01 | 0.02 | 0.00 | 0.01 | 0.03 | $\pm 0.09$ (98.5%) | $+0.01 \pm 0.01$ | $+0.36$ |
| $h_\omega^0$ | **$-12.15$** | $\pm 3.05$ (25.1%) | 0.58 | 2.80 | 0.42 | 0.16 | 0.23 | 0.27 | 0.88 | 0.54 | $\pm 3.10$ (25.5%) | $-1.37 \pm 0.35$ | $-10.09$ |
| $h_\omega^1$ | **$-11.57$** | $\pm 2.98$ (25.8%) | 0.47 | 2.69 | 0.77 | 0.15 | 0.23 | 0.26 | 0.84 | 0.51 | $\pm 3.02$ (26.1%) | $-1.30 \pm 0.34$ | $-4.87$ |

- **At DDH Best Values**: $\kappa_a^{\rm Hax}(^{133}\mathrm{Cs}) = +0.0492 \pm 0.0077_{\rm calc}$ (**15.7%** computed within-model) $| \pm 0.0081_{\rm tot}$ (**16.4%** total incl. $\mu$-calibrated 2p-2h allowance); in Khriplovich convention $\kappa^{\rm Khr} = +0.1936 \pm 0.0304_{\rm calc} \mid \pm 0.0318_{\rm tot}$, vs. $+0.0541$ (Haxton 2002) and $+0.0391$ (Dmitriev–Telitsin 2000).
- **2D Haxton-plane slope**: $-c(f_\pi)/c(h_\rho^0) = +2.97 \pm 0.52$ (both calc and tot; coherent spin quenching cancels in the slope), vs. $+3.85$ in Haxton (2002).
- **Correlation matrix $R_{ij}^{\rm calc}$ ($^{133}\mathrm{Cs}$, Tier 1 computed; Tier 2 $R_{ij}^{\rm tot}$ agrees within $\le 0.07$ on all entries)** for $(f_\pi, h_\rho^0, h_\rho^1, h_\rho^2, h_\omega^0, h_\omega^1)$:
  $$R^{\rm calc}(^{133}\mathrm{Cs}) = \begin{pmatrix} +1.000 & -0.649 & -0.700 & +0.548 & -0.620 & -0.681 \\ -0.649 & +1.000 & +0.964 & -0.067 & +0.933 & +0.923 \\ -0.700 & +0.964 & +1.000 & -0.189 & +0.905 & +0.939 \\ +0.548 & -0.067 & -0.189 & +1.000 & +0.141 & +0.027 \\ -0.620 & +0.933 & +0.905 & +0.141 & +1.000 & +0.985 \\ -0.681 & +0.923 & +0.939 & +0.027 & +0.985 & +1.000 \end{pmatrix}, \quad R^{\rm tot}(^{133}\mathrm{Cs}) = \begin{pmatrix} +1.000 & -0.666 & -0.697 & +0.608 & -0.628 & -0.682 \\ -0.666 & +1.000 & +0.964 & -0.134 & +0.935 & +0.924 \\ -0.697 & +0.964 & +1.000 & -0.230 & +0.907 & +0.941 \\ +0.608 & -0.134 & -0.230 & +1.000 & +0.073 & -0.032 \\ -0.628 & +0.935 & +0.907 & +0.073 & +1.000 & +0.985 \\ -0.682 & +0.924 & +0.941 & -0.032 & +0.985 & +1.000 \end{pmatrix}.$$

#### $^{205}\mathrm{Tl}$ ($I^\pi = 1/2^+$, $\langle I \| \hat{I} \| I \rangle = \sqrt{3/2}$, $\kappa^{\rm Hax} = -\frac{4}{3}\kappa^{\rm Khr}$; $\bar{\mu}_{\rm QRPA} = +2.214 \pm 0.036\,\mu_N$ vs. $\mu_{\rm exp} = +1.638\,\mu_N$, $\Delta g_s^{\rm emp} = -0.2749$)

| Coupling | $\langle I \| \hat{a}_1/e \| I \rangle$ | $\pm\sigma_{\rm calc}$ (rel) | $\sigma_{\rm EDF}$ | $\sigma_{\rm SRC}$ | $\sigma_{\rm spin}$ | $\sigma_{\rm pair}$ | $\sigma_{\rm op}$ | $\sigma_{\rm PVC}$ | $\sigma_{\rm def}$ | $\sigma_{\rm 2p2h}^*$ | $\pm\sigma_{\rm tot}$ (rel) | $\kappa_a^{\rm Hax}$ ($\times 10^{-3}$ per $10^{-7}$, calc / tot) | Haxton (2002) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $f_\pi$ | **$-35.83$** | $\pm 3.90$ (10.9%) | 2.59 | 1.31 | 1.69 | 1.09 | 1.30 | 1.02 | 0.00 | 14.12 | $\pm 14.64$ (40.9%) | $-36.95 \pm 4.02_{\rm calc} \mid \pm 15.10_{\rm tot}$ | $-18.03$ |
| $h_\rho^0$ | **$+13.03$** | $\pm 3.17$ (24.4%) | 1.29 | 2.49 | 0.52 | 0.39 | 1.29 | 0.38 | 0.00 | 5.16 | $\pm 6.06$ (46.5%) | $+13.44 \pm 3.27_{\rm calc} \mid \pm 6.25_{\rm tot}$ | $+3.76$ |
| $h_\rho^1$ | **$+2.34$** | $\pm 0.74$ (31.5%) | 0.23 | 0.53 | 0.27 | 0.06 | 0.34 | 0.06 | 0.00 | 0.86 | $\pm 1.13$ (48.5%) | $+2.41 \pm 0.76_{\rm calc} \mid \pm 1.17_{\rm tot}$ | $+0.33$ |
| $h_\rho^2$ | **$-0.86$** | $\pm 0.16$ (18.4%) | 0.05 | 0.12 | 0.05 | 0.03 | 0.06 | 0.03 | 0.00 | 0.40 | $\pm 0.43$ (49.9%) | $-0.89 \pm 0.16_{\rm calc} \mid \pm 0.44_{\rm tot}$ | $-0.30$ |
| $h_\omega^0$ | **$+8.91$** | $\pm 2.32$ (26.0%) | 0.75 | 2.07 | 0.31 | 0.25 | 0.57 | 0.25 | 0.00 | 3.20 | $\pm 3.95$ (44.4%) | $+9.19 \pm 2.39_{\rm calc} \mid \pm 4.08_{\rm tot}$ | $+2.76$ |
| $h_\omega^1$ | **$+7.71$** | $\pm 2.03$ (26.4%) | 0.57 | 1.80 | 0.44 | 0.21 | 0.52 | 0.22 | 0.00 | 2.81 | $\pm 3.47$ (45.0%) | $+7.95 \pm 2.09_{\rm calc} \mid \pm 3.58_{\rm tot}$ | $+1.26$ |

- **At DDH Best Values**: $\kappa_a^{\rm Hax}(^{205}\mathrm{Tl}) = -0.3414 \pm 0.0539_{\rm calc}$ (**15.8%**) $\mid \pm 0.1439_{\rm tot}$ (**42.1%**); $\kappa^{\rm Khr} = +0.2560 \pm 0.0404_{\rm calc} \mid \pm 0.1079_{\rm tot}$. The central value agrees closely with Dmitriev–Telitsin (2000) ($\kappa^{\rm Khr} = +0.236$) and is $2.55\times$ larger than Haxton et al. (2002) ($\kappa_a^{\rm Hax} = -0.1337$). Crucially, propagating the real $27.5\%$ residual discrepancy between $\bar{\mu}_{\rm QRPA}(^{205}\mathrm{Tl}) = +2.214\,\mu_N$ and $\mu_{\rm exp} = +1.638\,\mu_N$ exposes a large **$\sim 39\text{--}41\%$ beyond-1p1h spin-quenching uncertainty in $^{205}\mathrm{Tl}$** that was hidden by previously assuming $12\%$.
- **2D Haxton-plane slope**: $-c(f_\pi)/c(h_\rho^0) = +2.75 \pm 0.58$ (both calc and tot), vs. $+4.80$ in Haxton (2002).

#### Fully Propagated Correlated $^{205}\mathrm{Tl} / ^{133}\mathrm{Cs}$ Ratio (Replaces the Previous `-7.00 +/- 0.35` Headline)

At the global 2026 hadronic PV fit (`D2`), the correlated ratio is:
$$R_{\rm Tl/Cs} \equiv \frac{\kappa_a^{\rm Hax}(^{205}\mathrm{Tl})}{\kappa_a^{\rm Hax}(^{133}\mathrm{Cs})} = \mathbf{-7.01 \pm 0.82_{\rm calc}}\;\;(\mathbf{11.7\%}\text{ within-model}) \quad \Big| \quad \mathbf{-7.01 \pm 2.86_{\rm tot}}\;\;(\mathbf{40.9\%}\text{ incl. }\mu\text{-calibrated 2p-2h}^*),$$
compared to $-2.47$ in Haxton (2002) and $-8.05$ in Dmitriev–Telitsin (2000). Across weak-coupling sets the central ratio stays tightly clustered: $-7.24$ (`D1`), $-7.01$ (`D2`), $-7.08$ (`D3`), $-6.94$ (`DDH BV`), $-7.60$ (`GM26 DDH`), $-7.85$ (`GM26 ChEFT`). Component-by-component decomposition (zero hardcoded fractions):

| Component of $\sigma(R_{\rm Tl/Cs})$ | Absolute $\sigma$ | Relative (%) | Propagation Basis |
|---|---:|---:|---|
| EDF (correlated, 7 core EDFs) | 0.359 | 5.1% | Live 7-EDF SRC-averaged ratio |
| SRC (correlated, `CD-Bonn` vs `AV18`) | 0.023 | 0.3% | Live SRC half-difference (EDF+SRC combined: $0.360$ [5.1%]; 14-point std: $0.347$ [5.0%]) |
| Spin–isospin (correlated, `M48/M610/native`) | 0.177 | 2.5% | Simultaneous Tl & Cs `SAMi` SRC-averaged |
| Pairing (uncorrelated, Cs $\pm 0.3$, Tl $\pm 0.3$) | 0.235 | 3.4% | Independent Cs & Tl pairing brackets |
| Operator gauge (correlated, `ES` vs `Cart`) | 0.139 | 2.0% | Simultaneous Tl & Cs `SAMi` SRC-averaged |
| PVC (correlated 7 EDFs + neighbor cores) | 0.329 | 4.7% | Mean multiplier $r_{\rm PVC}(\mathrm{Tl})/r_{\rm PVC}(\mathrm{Cs}) = 0.956 \pm 0.015$ + Xe/Ba & Hg/Pb cores |
| Axial deformation (7-EDF $^{133}\mathrm{Cs}$ $\beta_2 = \pm 0.10$) | 0.561 | 8.0% | Live 7-EDF $\beta_2 = \pm 0.10$ RMS shift |
| Hadronic couplings $\mathbf{h}$ (`D2` $\Sigma_h$) | 0.129 | 1.8% | Propagated through 6D posterior $\Sigma_h^{\rm D2}$ |
| **Tier 1 Total (Directly Computed Within-Model)** | **0.822** | **11.7%** | Quadrature sum of all 8 derived components |
| **Tier 2 Beyond-1p1h ($\mu$-Calibrated 2p-2h$^*$)** | **2.744** | **39.2%** | Uncorrelated Cs ($-4.8\%$) & Tl ($-38.9\%$) live $\mu$-residuals ($\eta_{1^-/1^+}=1.0$) |
| **Tier 2 Total (`calc` + `2p2h*`)** | **2.864** | **40.9%** | Full conservative uncertainty (directional $\mu$-quenched diagnostic: $R_{\rm dir} = -4.50$) |

Performing the exact same 8-component correlated propagation directly in **7-EDF Chiral EFT (GM26 NLO+TPE+full IIa)** yields an almost identical error architecture: $R_{\rm ChEFT}(\mathrm{Tl}/\mathrm{Cs}) = \mathbf{-7.85 \pm 0.91_{\rm calc}}\;(\mathbf{11.6\%})\;\mid\;\mathbf{-7.85 \pm 3.15_{\rm tot}}\;(\mathbf{40.1\%})$ (directional $\mu$-quenched $R_{\rm dir} = -5.11$), with EDF `4.7%`, Reg+SRC `0.5%`, Spin `2.6%`, Pair `3.1%`, Op `2.3%`, PVC `5.0%` (`0.952 +/- 0.015`), Def `8.0%`, LEC `0.5%` (nearly exact LEC cancellation in the ratio), and `2p2h*` `38.4%`, giving Cs–Tl tension `2.67 sigma` (`Calc`) / `2.20 sigma` (`Tot`) / `2.13 sigma` (`DirQ`) for Johnson03 vs. Seattle and `3.40 sigma` / `2.30 sigma` / `2.62 sigma` for Pandey25 vs. Sea+Oxf avg.

---

### 2. Direct 7-EDF Heavy-Nucleus Chiral EFT (NLO + TPE + Full Diagram IIa) Response Coefficients

Computing the de Vries et al. Chiral EFT NLO + two-pion-exchange (TPE) PVNN potential (arXiv:2605.07826 Eqs. 1055–1088, $\Lambda_\chi = 1\,\mathrm{GeV}$, central spectral cutoff $\Lambda_S = 600\,\mathrm{MeV}$ matching Table `tab:Ci` of arXiv:2605.07826 with $\Lambda_S \in [600, 700]\,\mathrm{MeV}$ variation, $\Lambda \in \{500, 600\}\,\mathrm{MeV}$, contact SRC $\in \{\text{None}, \text{AV18}, \text{CD-Bonn}\}$, OPE SRC $\in \{\text{AV18}, \text{CD-Bonn}\}$) **directly across all 7 core EDFs** including **full finite-range 2-body ChEFT Diagram IIa** (which notably restores the isotensor $\Delta I = 2$ cancellation in $C_3$ analogous to DDH $h_\rho^2$) and **direct ChEFT spin, pairing, gauge, PVC, and axial-deformation propagation** (eliminating the previous hardcoded `f_mb = 14%/16%` entirely):

#### $^{133}\mathrm{Cs}$ ChEFT NLO+TPE ($\langle I \| \hat{a}_1/e \| I \rangle$ per unit LEC)

| LEC | Central | $\pm\sigma_{\rm calc}$ (rel) | $\sigma_{\rm EDF}$ | $\sigma_{\rm reg+SRC}$ | $\sigma_{\rm spin}$ | $\sigma_{\rm pair}$ | $\sigma_{\rm op}$ | $\sigma_{\rm PVC}$ | $\sigma_{\rm def}$ | $\sigma_{\rm 2p2h}^*$ | $\pm\sigma_{\rm tot}$ (rel) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $h_\pi^1$ | **$+45.65$** | $\pm 5.15$ (11.3%) | 2.11 | 1.55 | 2.97 | 0.70 | 0.53 | 0.73 | 3.09 | 2.36 | $\pm 5.67$ (12.4%) |
| $C_0$ | **$+8.94$** | $\pm 1.42$ (15.9%) | 0.54 | 1.02 | 0.33 | 0.13 | 0.30 | 0.22 | 0.64 | 0.42 | $\pm 1.48$ (16.6%) |
| $C_1$ | **$-3.80$** | $\pm 0.44$ (11.7%) | 0.18 | 0.22 | 0.12 | 0.05 | 0.15 | 0.06 | 0.27 | 0.16 | $\pm 0.47$ (12.4%) |
| $C_2$ | **$-3.30$** | $\pm 0.43$ (13.2%) | 0.14 | 0.19 | 0.23 | 0.04 | 0.14 | 0.05 | 0.23 | 0.14 | $\pm 0.46$ (13.8%) |
| $C_3$ | **$+0.31$** | $\pm 0.09$ (27.4%) | 0.03 | 0.01 | 0.06 | 0.01 | 0.04 | 0.01 | 0.02 | 0.02 | $\pm 0.09$ (28.2%) |
| $C_4$ | **$-6.52$** | $\pm 0.98$ (15.0%) | 0.36 | 0.42 | 0.51 | 0.11 | 0.37 | 0.13 | 0.46 | 0.35 | $\pm 1.04$ (15.9%) |

#### $^{205}\mathrm{Tl}$ ChEFT NLO+TPE ($\langle I \| \hat{a}_1/e \| I \rangle$ per unit LEC)

| LEC | Central | $\pm\sigma_{\rm calc}$ (rel) | $\sigma_{\rm EDF}$ | $\sigma_{\rm reg+SRC}$ | $\sigma_{\rm spin}$ | $\sigma_{\rm pair}$ | $\sigma_{\rm op}$ | $\sigma_{\rm PVC}$ | $\sigma_{\rm def}$ | $\sigma_{\rm 2p2h}^*$ | $\pm\sigma_{\rm tot}$ (rel) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $h_\pi^1$ | **$-35.54$** | $\pm 3.79$ (10.7%) | 2.61 | 1.33 | 1.59 | 1.05 | 1.06 | 1.02 | 0.00 | 14.20 | $\pm 14.70$ (41.4%) |
| $C_0$ | **$-7.48$** | $\pm 1.24$ (16.6%) | 0.69 | 0.85 | 0.24 | 0.20 | 0.45 | 0.22 | 0.00 | 2.78 | $\pm 3.04$ (40.6%) |
| $C_1$ | **$+2.55$** | $\pm 0.34$ (13.2%) | 0.22 | 0.16 | 0.09 | 0.07 | 0.15 | 0.07 | 0.00 | 0.90 | $\pm 0.96$ (37.7%) |
| $C_2$ | **$+2.06$** | $\pm 0.30$ (14.6%) | 0.16 | 0.13 | 0.13 | 0.06 | 0.16 | 0.06 | 0.00 | 0.74 | $\pm 0.80$ (38.8%) |
| $C_3$ | **$+0.64$** | $\pm 0.14$ (21.1%) | 0.06 | 0.05 | 0.05 | 0.02 | 0.10 | 0.02 | 0.00 | 0.37 | $\pm 0.39$ (61.0%) |
| $C_4$ | **$+5.38$** | $\pm 0.86$ (16.0%) | 0.47 | 0.37 | 0.30 | 0.15 | 0.50 | 0.16 | 0.00 | 2.22 | $\pm 2.38$ (44.2%) |

- **At Gardner–Muralidhara (2026) NLO pQCD+LQCD LECs** (arXiv:2605.07826 Table `tab:Ci`, combining $h_\pi^1$'s LQCD uncertainty $0.22$ and largest scale shift $0.33$ in quadrature: $\sigma(h_\pi^1) = 0.40 \times 10^{-7}$):
  - $^{133}\mathrm{Cs}$: $\kappa_a^{\rm Hax} = +0.0449 \pm 0.0031_{\rm LEC} \pm 0.0067_{\rm calc} \mid \pm 0.0070_{\rm tot}$ (chiral-order breakdown: $\mathrm{LO}_{\rm OPE} = +0.0107$, $\mathrm{NLO}_{\rm TPE} = +0.0003$, $\mathrm{NLO}_{\rm ct} = +0.0339$; Weinberg power-counting $\mathrm{N}^2\mathrm{LO}$ truncation estimate: $\sigma_{\rm N^2LO}^{\rm est} = \pm 0.0087$ at $Q/\Lambda_b = m_\pi/550\,\mathrm{MeV} = 0.254$, or $\pm 0.0155$ at heavy-nucleus Fermi-momentum scale $Q/\Lambda_b = k_F/550\,\mathrm{MeV} = 0.455$, explicitly labeled as EFT order-truncation diagnostics).
  - $^{205}\mathrm{Tl}$: $\kappa_a^{\rm Hax} = -0.3522 \pm 0.0231_{\rm LEC} \pm 0.0521_{\rm calc} \mid \pm 0.1442_{\rm tot}$ ($\mathrm{LO}_{\rm OPE} = -0.0754$, $\mathrm{NLO}_{\rm TPE} = -0.0027$, $\mathrm{NLO}_{\rm ct} = -0.2741$; $\sigma_{\rm N^2LO}^{\rm est} = \pm 0.0702$ at $Q=m_\pi$ / $\pm 0.1258$ at $Q=k_F$).

---

### 3. Physical Resolution of the Haxton (2002) vs. Dmitriev–Telitsin (2000) Discrepancy & Key Bulk Drivers

1. **Closure Audit**: Directly computing $E_{\rm eff}/E_{E1}$ against the self-consistent IVGDR energy $E_{E1} = \langle 1/E \rangle_{E1}^{-1}$ ($16.08\,\mathrm{MeV}$ in $^{133}\mathrm{Cs}$, $13.96\,\mathrm{MeV}$ in $^{205}\mathrm{Tl}$) shows that repulsive $1^-$ spin-spin core polarization pushes $E_{\rm eff}/E_{E1}$ **above unity for all isospins**: $1.31$ ($f_\pi$), $1.21$ ($h_\rho^0$), $1.17$ ($h_\omega^0$), $1.30$ ($h_\rho^2$) in $^{133}\mathrm{Cs}$ (and $1.22, 1.12, 1.07, 1.27$ in $^{205}\mathrm{Tl}$). Haxton et al.'s light-nucleus extrapolation $(0.90, 0.60, 1.28)$ overestimated $T=0$ ($h_\rho^0, h_\omega^0$) by $2.0\times$ and $T=1$ ($f_\pi$) by $+45\%$.
2. **Accidental Double Cancellation in $^{133}\mathrm{Cs}$**: Haxton's Miller–Spencer SRC over-suppressed $\rho/\omega$ exchange by $1.7\times$ (`AV18`) to $2.5\times$ (`CD-Bonn`). For $h_\rho^0$ in $^{133}\mathrm{Cs}$ these two factor-of-two errors cancelled ($-16.02$ vs. $-15.78$), whereas for long-range $f_\pi$ omitted $1^-$ QRPA screening lowered the response by $22\%$ ($+47.52$ vs. $+60.74$).
3. **Effective Mass vs. Neutron Skin**: Klüpfel Skyrme probes show that $m^*/m$ (`SV-mas07` vs. `SV-mas10`: $+12.8\%$ in $^{133}\mathrm{Cs}$, $+22.9\%$ in $^{205}\mathrm{Tl}$) — not the neutron skin $\Delta r_{np}$ (`SV-sym28` vs. `SV-sym34`, $\Delta r_{np} = 0.112 \to 0.194\,\mathrm{fm}$: $-1.1\%$) — drives the bulk EDF uncertainty.
4. **Gauge Invariance, PVC Ward Cancellation, & Why Unprojected Nilsson $\beta_2$ Fails for $I=1/2^+$ $^{205}\mathrm{Tl}$**: Including Skyrme effective-mass and spin–orbit currents restores `ES` vs. `Cart` current conservation in the matched HF+QRPA+BCS-triangle+2-body-MEC sector to $1.36\%$ ($+0.0435$ vs. $+0.0429$ on `SAMi+AV18`, with Diagram IIa fixed in `ES` because its matching 3-body core-polarization MEC partner is omitted; varying Diagram IIa alone to `Cart` gives $3.66\%$). Across all 7 EDFs, angular-momentum-conserving PVC ($2^+_1, 3^-_1$ phonons) gives `PVC_r` $= 1.016 \pm 0.010$ in $^{133}\mathrm{Cs}$ and $0.972 \pm 0.007$ in $^{205}\mathrm{Tl}$. For transitional $I=7/2^+$ $^{133}\mathrm{Cs}$, the $1g_{7/2}$ Nilsson state remains pure ($w_{\rm dom} \ge 0.98$) and shifts by $0.905 \pm 0.024$ at $\beta_2 = -0.10$ and $0.998 \pm 0.016$ at $\beta_2 = +0.10$ across all 7 EDFs. By contrast, in spherical near-magic $I=1/2^+$ $^{205}\mathrm{Tl}$, an unprojected static Nilsson $\beta_2$ perturbation induces a spurious first-order $3s_{1/2}$–$2d_{3/2}$ interference (`0.568` at $\beta_2 = -0.02$, `1.217` at $+0.02$, `0.150` at $-0.08$) that **vanishes identically in the physical lab frame** because $\langle 1/2 \| Q_2 \| 1/2 \rangle = 0$ and $\langle 0\text{-ph} | 1\text{-ph} \rangle = 0$; proper lab-frame PVC gives the physical quadrupole shift $-2.8\% \pm 0.7\%$.

---

### 4. Restated Quantitative Verdict on the $^{133}\mathrm{Cs}$ Tension (PC-8176 Central Question)

**The $^{133}\mathrm{Cs}$ vs. global hadronic PV tension survives robustly under both Tier 1 (computed within-model) and Tier 2 (total including $\mu$-calibrated 2p-2h proxy) uncertainties, while the $^{133}\mathrm{Cs}$ vs. $^{205}\mathrm{Tl}$ tension softens from $2.5\text{--}3.2\sigma$ (within-model) to $2.1\text{--}2.2\sigma$ once the $^{205}\mathrm{Tl}$ magnetic-moment residual is honestly propagated.**

| Comparison Benchmark | Predicted $\kappa_a^{\rm Hax}(^{133}\mathrm{Cs})$ (`calc` $\mid$ `tot`) | vs. Johnson (2003) $0.098(16)$ (`calc` $\mid$ `tot`) | vs. Chakraborty (2024) $0.102(16)$ (`calc` $\mid$ `tot`) | vs. Pandey (2025) $0.119(17)$ (`calc` $\mid$ `tot`) | With QRPA+PDG $\kappa_{Z^0}$ ($+0.0091$ shift, `tot`) |
|---|---|---|---|---|---|
| **D1**: Classic HH13 ($\vec{p}p, \vec{p}\alpha, {}^{18}\mathrm{F}, {}^{19}\mathrm{F}$) | $+0.0408 \pm 0.0052_h \pm 0.0092_{\rm calc} \mid 0.0094_{\rm tot}$ | **$2.98\sigma \mid 2.97\sigma$** ($p=0.0030$) | **$3.19\sigma \mid 3.17\sigma$** | **$3.91\sigma \mid 3.89\sigma$** ($p=10^{-4}$) | **$3.44\sigma\text{–}4.34\sigma$** |
| **D2**: Full 2026 HPV (D1 + NPDG + $n{}^3\mathrm{He}$) | $+0.0436 \pm 0.0049_h \pm 0.0085_{\rm calc} \mid 0.0088_{\rm tot}$ | **$2.90\sigma \mid 2.88\sigma$** ($p=0.0040$) | **$3.11\sigma \mid 3.09\sigma$** | **$3.84\sigma \mid 3.82\sigma$** ($p=10^{-4}$) | **$3.36\sigma\text{–}4.28\sigma$** |
| **D3**: Pure Few-Nucleon $A\le 4$ ($\vec{p}p, \vec{p}\alpha$, NPDG, $n{}^3\mathrm{He}$) | $+0.0527 \pm 0.0065_h \pm 0.0098_{\rm calc} \mid 0.0101_{\rm tot}$ | **$2.28\sigma \mid 2.26\sigma$** ($p=0.0238$) | **$2.48\sigma \mid 2.46\sigma$** | **$3.21\sigma \mid 3.18\sigma$** ($p=0.0015$) | **$2.72\sigma\text{–}3.62\sigma$** |
| **D5**: Gardner–Muralidhara (2026) NLO DDH | $+0.0282 \pm 0.0024_h \pm 0.0047_{\rm calc} \mid 0.0049_{\rm tot}$ | **$4.14\sigma \mid 4.13\sigma$** | **$4.38\sigma \mid 4.36\sigma$** | **$5.10\sigma \mid 5.08\sigma$** | **$4.67\sigma\text{–}5.60\sigma$** |
| **ChEFT**: GM2026 NLO+TPE+IIa | $+0.0449 \pm 0.0031_{\rm LEC} \pm 0.0067_{\rm calc} \mid 0.0070_{\rm tot}$ | **$3.02\sigma \mid 2.99\sigma$** ($2.69\sigma / 2.25\sigma^{\dagger}$) | **$3.24\sigma \mid 3.22\sigma$** ($2.89\sigma / 2.42\sigma^{\dagger}$) | **$4.00\sigma \mid 3.97\sigma$** ($3.60\sigma / 3.05\sigma^{\dagger}$) | **$3.51\sigma\text{–}4.46\sigma$** |

*($^\dagger$Including the additional Weinberg power-counting $\mathrm{N}^2\mathrm{LO}$ EFT truncation diagnostic at $Q = m_\pi$ [$\pm 0.0087$] / heavy-nucleus $Q = k_F = 250\,\mathrm{MeV}$ [$\pm 0.0155$]. Robustness checks: (i) calibrating $^{133}\mathrm{Cs}$'s 2p-2h proxy to $\bar{\mu}_{\rm PVC} = +2.417\,\mu_N$ [which also closely brackets a $\delta g_l^p = +0.10 \to +0.07$ pionic orbital-MEC shift] gives $\Delta g_s = -0.099$, $\sigma_{\rm nuc}(\mathrm{D2}) = 0.0102$, and D2 tensions $2.77\sigma$ [Johnson03] to $3.69\sigma$ [Pandey25] — and directionally $\Delta g_s < 0$ lowers the $^{133}\mathrm{Cs}$ prediction, increasing tension; (ii) adding an assumed $20\%$ $^{19}\mathrm{F}$ nuclear-structure theory allowance shifts D2 negligibly to $+0.0438 \pm 0.0052_h$ [$2.86\sigma\text{–}3.79\sigma$].)*

- **Restated $^{133}\mathrm{Cs}$ vs. $^{205}\mathrm{Tl}$ Tension & Sensitivity to the Phenomenological `2p2h*` Proxy**:
  - **Tier 1 (Directly Computed Within-Model, $R = -7.01 \pm 0.82$ [11.7%])**: Predicts $\kappa_a^{\rm Hax}(^{205}\mathrm{Tl}) = -0.687 \pm 0.138$ (Johnson03) to $-0.834 \pm 0.154$ (Pandey25), discrepant at **$2.51\sigma\text{–}2.82\sigma$** vs. Seattle ($+0.376 \pm 0.400$) and **$2.78\sigma\text{–}3.18\sigma$** vs. Seattle+Oxford ($+0.190 \pm 0.283$).
  - **Tier 2 (Total incl. $\mu$-Calibrated 2p-2h Proxy at $\eta_{1^-/1^+} = 1.0$, $R = -7.01 \pm 2.86$ [40.9%])**: Predicts $\kappa_a^{\rm Hax}(^{205}\mathrm{Tl}) = -0.687 \pm 0.302$ (Johnson03) to $-0.834 \pm 0.361$ (Pandey25), softening the discrepancy to **$2.12\sigma\text{–}2.24\sigma$** vs. Seattle and **$2.12\sigma\text{–}2.23\sigma$** vs. Seattle+Oxford.
  - **Directional $\mu$-Quenched Diagnostic ($R_{\rm dir} = -4.50 \pm 0.53$)**: Predicts $\kappa_a^{\rm Hax}(^{205}\mathrm{Tl}) = -0.441 \pm 0.089$ to $-0.535 \pm 0.099$, yielding **$1.99\sigma\text{–}2.21\sigma$** vs. Seattle and **$2.13\sigma\text{–}2.42\sigma$** vs. Seattle+Oxford.
  - **Proxy-Scaling Sensitivity Check**: Varying the assumed $1^+ \to 1^-$ transfer factor $\eta_{1^-/1^+} \in \{0.5, 1.0, 1.5\}$ leaves $^{133}\mathrm{Cs}$ `D2` tensions virtually unchanged ($2.89\sigma / 2.88\sigma / 2.86\sigma$ vs. Johnson03; $3.83\sigma / 3.82\sigma / 3.79\sigma$ vs. Pandey25), while scaling $\sigma(R_{\rm Tl/Cs})$ across $1.60\,(22.8\%) \mid 2.86\,(40.9\%) \mid 4.20\,(59.9\%)$ and Cs–Tl tensions across $2.39\text{–}2.83\sigma$ ($\eta=0.5$), $2.12\text{–}2.24\sigma$ ($\eta=1.0$), and $1.75\text{–}1.82\sigma$ ($\eta=1.5$). Replacing spin-only scaling with naive $|\Delta\mu/\mu_{\rm QRPA}|$ ($2.4\%/26.0\%$) or $|\Delta\mu/\mu_{\rm exp}|$ ($2.4\%/35.2\%$) yields *smaller* ratio errors ($\sigma(R) = 2.01\,[28.6\%]$ and $2.60\,[37.1\%]$, Cs–Tl $2.31\text{–}2.63\sigma$ and $2.18\text{–}2.35\sigma$), confirming our spin-only $\eta = 1.0$ proxy is the most conservative of the $\mu$-anchored choices (because orbital/spin-orbit currents partially cancel the magnetic spin current, $|a_{\rm spin}/a_{\rm tot}| \approx 1.3\text{--}1.4$).
- **Consistent $\kappa_{Z^0}$ Update**: Replacing Haxton's unquenched SM $\kappa_{Z^0}(^{133}\mathrm{Cs}) = +0.0140$ with our QRPA-quenched $\langle I \| \sigma\tau_3 \| I \rangle$ gives $+0.0115$ (at $\sin^2\theta_W = 0.2230$) and $+0.0049$ (at PDG 2024 low-$Q$ $\sin^2\theta_W(0) = 0.23863$), shifting $\kappa_a^{\rm exp}(^{133}\mathrm{Cs})$ upward by $+0.0091$ and increasing $^{133}\mathrm{Cs}$ vs. global HPV tension by $\approx +0.46\sigma$.
- **Bottom Line**: Controlled self-consistent nuclear EDF + QRPA + realistic SRC + finite-range MEC + full finite-range Diagram IIa + 7-EDF PVC + axial deformation + $\mu$-calibrated 2p-2h modeling cannot account for the factor-of-$2.2\text{–}2.7$ excess of the 1997 Boulder $^{133}\mathrm{Cs}$ NSD-APV signal over global hadronic PV data ($2.3\text{--}5.1\sigma$; $2.7\text{--}5.6\sigma$ with PDG $\kappa_{Z^0}$). Meanwhile, the $^{133}\mathrm{Cs}$ vs. $^{205}\mathrm{Tl}$ tension is genuine within 1p-1h QRPA+PVC+$\beta_2$ ($2.5\text{--}3.2\sigma$) but reduces to a modest $2.1\text{--}2.2\sigma$ once $^{205}\mathrm{Tl}$'s uncalculated 2p-2h spin-quenching residual is propagated honestly.

---

## Claim

improvement of the published record

This work delivers a controlled, multi-EDF self-consistent Skyrme HF+BCS + $1^-/1^+$ QRPA + full finite-range DDH and ChEFT NLO+TPE PVNN + realistic AV18/CD-Bonn SRC + finite-range MEC + full Diagram IIa + 7-EDF PVC and axial-deformation calculation of $^{133}\mathrm{Cs}$ and $^{205}\mathrm{Tl}$ anapole moments with a two-tier $6\times 6$ correlated uncertainty covariance matrix (directly propagated Tier 1 + empirically $\mu$-calibrated Tier 2, zero hardcoded percentages) and 2026 global HPV tension analysis; it is claimed as an *improvement of the published record* rather than a *full solution* because an *ab initio* deformed chiral-EFT PV-IMSRG(3)/CCSDT calculation for $A=133$ and microscopic second-RPA 2p-2h spin-quenching for $^{205}\mathrm{Tl}$ remain outside nuclear-EDF methodology.

---

## Which open part

### What Was Open (Through December 2026) and Is Addressed Here
1. **Eliminating Haxton et al.'s (2002) uncontrolled approximations for $^{133}\mathrm{Cs}$ and $^{205}\mathrm{Tl}$**: Replaced harmonic-oscillator wave functions, truncated shell-model space ($\mu = 1.65$ vs. $2.582\,\mu_N$), light-nucleus closure energies $\Delta E_{T=0,1,2}$, and Miller–Spencer SRCs with self-consistent Skyrme HF+BCS + static $1^-/1^+$ $T$-odd QRPA + exact BCS triangle loops + full finite-range 2-body Diagram IIa + modern coupled-cluster AV18/CD-Bonn SRCs + Skyrme velocity/spin-orbit anapole currents.
2. **Eliminating Dmitriev & Telitsin's (2000) non-self-consistent & zero-range limitations**: Replaced phenomenological Chepurnov Woods–Saxon + zero-range contact PV interaction + omitted finite-range MECs with self-consistent multi-EDF Skyrme mean fields, full finite-range Yukawa/spectral-function DDH & ChEFT potentials, and finite-range $\pi$-pair, $\pi\pi\gamma$, $\rho/\omega$-pair MECs.
3. **Derived two-tier correlated uncertainty budget (DDH, ChEFT, and $^{205}\mathrm{Tl}/^{133}\mathrm{Cs}$ ratio) and 2026 tension verdict**: Eliminated all ad hoc fixed percentages by propagating all 7 core EDFs, AV18/CD-Bonn SRCs, SRC-averaged spin–isospin/pairing/current-form variations, 7-EDF + neighbor-core PVC runs, and 7-EDF axial $\beta_2$ runs directly into the $6\times 6$ covariance matrices (for both DDH and ChEFT) and into the correlated $^{205}\mathrm{Tl}/^{133}\mathrm{Cs}$ ratio, while cleanly separating a phenomenological $\mu$-calibrated beyond-1p1h (2p-2h) proxy anchored to live $\mu_{\rm exp} - \bar{\mu}_{\rm QRPA}$ residuals.

### What Remains Open
1. **Full *ab initio* deformed PV-IMSRG / coupled-cluster for $A = 133$**: Extending Belley et al.'s (May 2026, arXiv:2605.11353) PV-IMSRG(2) from $^{29}\mathrm{Si}$ to open-shell transitional $^{133}\mathrm{Cs}$ at the IMSRG(3) level with consistent chiral NN+3N forces, SRG-evolved two-body PVNN + two-body anapole MECs, and triaxial/multi-reference IM-GCM correlations.
2. **Microscopic 2p-2h / tensor / $\Delta$-isobar spin-quenching in $^{205}\mathrm{Tl}$**: Explicitly calculating the remaining $27.5\%$ quenching between 1p-1h QRPA ($\mu = +2.214\,\mu_N$) and experiment ($+1.638\,\mu_N$) in $3s_{1/2}$ $^{205}\mathrm{Tl}$ via second-RPA / particle–vibration–2p-2h coupling, which currently dominates the $^{205}\mathrm{Tl}$ and $^{205}\mathrm{Tl}/^{133}\mathrm{Cs}$ beyond-1p1h uncertainty.
3. **Independent experimental measurement of $^{133}\mathrm{Cs}$ (and $^{205}\mathrm{Tl}$ / $^{137}\mathrm{Ba}$ / $^{210}\mathrm{Fr}$ / molecular) NSD-APV** to test the 1997 Boulder hyperfine difference directly.

---

## Derivation

### 1. Self-Consistent Spherical Skyrme HF+BCS
For each of the 11 published Skyrme EDFs (`SAMi`, `SLy4`, `SLy5`, `SkM*`, `SGII`, `SV-min`, `SV-bas`, plus the Klüpfel single-property probes `SV-sym28`, `SV-sym34`, `SV-mas07`, `SV-mas10`), we solve the coupled spherical Skyrme HF+BCS equations on a cell-centered radial grid $r_i = (i + \tfrac{1}{2})\Delta r$ ($R_{\max} = 18\,\mathrm{fm}$, $\Delta r = 0.1\,\mathrm{fm}$, $l_{\max} = 9$, basis cutoff $e_{\rm cut} = 55\,\mathrm{MeV}$):
$$-\frac{d}{dr}\!\left[B_q(r)\frac{du_\alpha}{dr}\right] + \left[U_q(r) + \frac{B_q(r)\,l(l+1)}{r^2} + \frac{B_q'(r)}{r} + \frac{W_q(r)}{r}\langle\mathbf{l}\cdot\boldsymbol{\sigma}\rangle\right] u_\alpha(r) = \varepsilon_\alpha u_\alpha(r),$$
including exact two-parameter spin–orbit couplings $C_0^{\nabla J} = -W_0/2 - W_0'/4$, $C_1^{\nabla J} = -W_0'/4$, central $J^2$ terms where defined (`SLy5`, `SAMi`), direct plus Slater-exchange Coulomb, 1-body/2-body center-of-mass corrections as prescribed by each EDF, and equal-filling odd-$A$ BCS blocking of the $1g_{7/2}$ proton in $^{133}\mathrm{Cs}$ ($\Delta_p = \Delta_n = 1.0\,\mathrm{MeV}$, symmetric variation $0.7\text{–}1.3\,\mathrm{MeV}$) and $3s_{1/2}$ proton hole in $^{205}\mathrm{Tl}$ ($\Delta_p = \Delta_n = 0.7\,\mathrm{MeV}$, symmetric variation $0.4\text{–}1.0\,\mathrm{MeV}$).

### 2. Singularity-Free Finite-Range Correlated PVNN Kernels & Channel-Factored $W_{\rm HF}^{\rm PV}$
The finite-range DDH PVNN potential combines four two-body spin–momentum structures:
$$O_{V^-} = (\boldsymbol{\sigma}_1 - \boldsymbol{\sigma}_2)\cdot\{\mathbf{p}_{12}, w_\alpha(r_{12})\}, \quad O_{V^+} = (\boldsymbol{\sigma}_1 + \boldsymbol{\sigma}_2)\cdot\{\mathbf{p}_{12}, w_\alpha(r_{12})\},$$
$$O_{U^+} = i(\boldsymbol{\sigma}_1 + \boldsymbol{\sigma}_2)\cdot[\mathbf{p}_{12}, w_\alpha(r_{12})], \quad O_{U^\times} = i(\boldsymbol{\sigma}_1 \times \boldsymbol{\sigma}_2)\cdot[\mathbf{p}_{12}, w_\alpha(r_{12})],$$
where $\mathbf{p}_{12} = \frac{1}{2}(\mathbf{p}_1 - \mathbf{p}_2)$ and $w_\alpha(r) = e^{-m_\alpha r}/(4\pi r)$ ($\alpha \in \{\pi, \rho, \omega\}$). Introducing realistic coupled-cluster Jastrow short-range correlations $f(r) = 1 - c\,e^{-a r^2}(1 - b r^2)$ (Šimkovic et al. 2009: Miller–Spencer, Argonne $v_{18}$, CD-Bonn) via $f(r_{12}) V_{\rm PV} f(r_{12})$, exact operator identities eliminate every $1/r_{12}^2$ singularity:
$$f(r_{12})\,\{\mathbf{p}_{12}, w_\alpha(r_{12})\}\,f(r_{12}) = \{\mathbf{p}_{12}, f^2(r_{12})\,w_\alpha(r_{12})\},$$
$$f(r_{12})\,[\mathbf{p}_{12}, w_\alpha(r_{12})]\,f(r_{12}) = [\mathbf{p}_{12}, F_\alpha(r_{12})], \qquad F_\alpha(r) \equiv -\int_r^\infty f^2(s)\,w_\alpha'(s)\,ds.$$
Both radial kernels $\tilde{w}_\alpha(r_{12}) = f^2(r_{12})w_\alpha(r_{12})$ and $F_\alpha(r_{12})$ are expanded into multipoles $K_L(r_1, r_2)$ ($L \le 8$) by 28-point Gauss–Legendre quadrature over $\cos\theta_{12}$. Exact Wigner $3j/6j/9j$ recoupling yields both antisymmetrized two-body matrix elements $\langle ab; J | V_{\rm PV} | cd; J \rangle_{\rm AS}$ (used directly for full finite-range two-body Diagram IIa in both DDH and ChEFT) and channel-factored Hartree–Fock 1-body PV potentials $W_{\rm HF}^{\rm PV}(q)$, verified against explicit $J$-summed two-body collapse to $3.55 \times 10^{-15}\,\mathrm{MeV}$ for both DDH and ChEFT+TPE.

### 3. 1-Body Anapole Operators, Current Conservation, 2-Body PV MECs & Nucleonic AM
We evaluate the 1-body nuclear anapole operator $\hat{a}_\lambda$ in both Extended-Siegert (`ES`, Haxton Eq. 586) and Cartesian (`Cart`, Haxton Eq. 314) gauges:
$$\hat{a}_\lambda^{\rm ES} = -\frac{M_N^2}{9}\int d^3x\, x^2\Big[j_\lambda(\mathbf{x}) + \sqrt{2\pi}\,[Y_2(\hat{\mathbf{x}})\otimes \mathbf{j}(\mathbf{x})]_{1\lambda}\Big], \qquad \hat{a}_\lambda^{\rm Cart} = -\pi \int d^3x\, x^2 j_\lambda(\mathbf{x}),$$
with total 1-body current $\mathbf{j} = \mathbf{j}_{\rm mag} + \mathbf{j}_{\rm conv} + \mathbf{j}_{\rm so}$ incorporating the Skyrme effective mass $m_q^*(r)/m = 2 M_N B_q(r)/\hbar^2$, self-consistent Skyrme spin–orbit current from $W_q(r)$, and center-of-mass recoil $e_q^{\rm eff} = e_q - Z/A$. On HO+SO, `ES` and `Cart` reproduce every entry of Haxton et al. (2002) Table II to $0.008\%$ ($50.499$ vs. $50.500$ vs. $50.495$); on full Skyrme $^{133}\mathrm{Cs}$ they agree to $1.36\%$ in the matched HF+QRPA+BCS-triangle+2-body-MEC sector (with Diagram IIa held in `ES`, since its 3-body core-polarization MEC partner is omitted). Two-body finite-range PV MECs ($\pi$-pair, $\pi\pi\gamma$, $\rho/\omega$-pair) are evaluated directly over all occupied core states and spin-quenched by $q_{\sigma,p} = \frac{1}{2}(q_{\sigma,\rm is} + q_{\sigma,\rm iv})$; the 1-body HB$\chi$PT nucleonic AM uses $1^+$ QRPA-quenched $\langle I \| \boldsymbol{\sigma} \| I \rangle$ and $\langle I \| \boldsymbol{\sigma}\tau_3 \| I \rangle$.

### 4. Static $1^-$ & $1^+$ $T$-Odd QRPA, Exact BCS Triangle Loop $\delta A$, and Ban et al. Duality
In coordinate-space linear response, the spin–isospin residual interaction $F_{\rm spin} = C_0[g_0\,\boldsymbol{\sigma}_1\cdot\boldsymbol{\sigma}_2 + g_0'\,\boldsymbol{\sigma}_1\cdot\boldsymbol{\sigma}_2\,\boldsymbol{\tau}_1\cdot\boldsymbol{\tau}_2]\delta(\mathbf{r}_{12})$ ($C_0 = 300\,\mathrm{MeV\,fm}^3$, calibrated $(g_0, g_0') = (0.5, 0.9)$ with systematics across $(0.4, 0.8)$, $(0.6, 1.0)$, and native SAMi Skyrme time-odd spin–isospin couplings $C_t^s, C_t^{\Delta s}$; magnetic moments include standard pionic orbital MEC $g$-factors $g_l^p = 1.10, g_l^n = -0.05$, Towner 1987) dresses both the $1^-$ $T$-odd anapole vertex ($T_{111}$ channel) and the $1^+$ $T$-odd valence spin field ($T_{101}, T_{121}$ channels). Full core polarization comprises:
$$\langle v \| \hat{a}_{\rm pol} \| v \rangle = \underbrace{2\operatorname{Re}\sum_{k\neq v}\frac{\langle v \| \tilde{V}_{1^-} \| k\rangle \langle k | W_{\rm HF}^{\rm PV} | v\rangle}{\varepsilon_v - \varepsilon_k}}_{\text{Diagram I: } a_{\rm sp} + (V - V_0)} + \underbrace{\delta A_{\rm BCS}(U_{1^+}^{\rm val}, \tilde{V}_{1^-}, W_{\rm HF}^{\rm PV})}_{\text{Triangle IIb+IIb'+IIc }(p+n)} + \underbrace{\langle v \| \hat{a}_{\rm IIa} \| v\rangle}_{\text{Full 2-body IIa}},$$
where $\delta A_{\rm BCS} = \operatorname{Re}\operatorname{Tr}(G_{\rm tri} W_{\rm HF}^{\rm PV})$ is the exact third-order BCS susceptibility $\partial^3 E_{\rm BCS}/\partial\lambda_U\partial\lambda_V\partial\lambda_W$, verified against direct $m$-scheme Bogoliubov–de Gennes diagonalization to $8.35 \times 10^{-6}$ at $\Delta = 1.2\,\mathrm{MeV}$, against the precomputed linear kernel $G_{\rm tri}$ to machine precision ($0.00$), and against Ban et al.'s (2010) odd-$A$ self-consistent perturbed-HF duality to $3.18 \times 10^{-11}$. Every term is also decomposed cleanly into its spin-current component $\hat{a}_{\rm spin} = \hat{a}_{\rm mag}^{\rm (I)} + \hat{a}_{\rm mag}^{\rm (tri)} + \hat{a}_{\rm mag}^{\rm (IIa)} + q_{\sigma,p}\hat{a}_{\rm MEC} + \hat{a}_{\rm nuc}$ for direct spin-quenching sensitivity propagation.

### 5. Beyond-Spherical Correlations (PVC & Axial $\beta_2$) and Direct 7-EDF Chiral EFT NLO + TPE
- **Particle–Vibration Coupling (PVC)**: Coupled-channel diagonalization of 0-phonon quasiparticles with 1-phonon $|j \otimes \lambda^\pi\rangle_I$ states across all 7 core EDFs using experimental average neighboring-core $2^+_1, 3^-_1$ phonons ($^{133}\mathrm{Cs}$: $\omega_2 = 0.636\,\mathrm{MeV}, \beta_2 = 0.150$, $\omega_3 = 2.350\,\mathrm{MeV}, \beta_3 = 0.120$; $^{205}\mathrm{Tl}$: $\omega_2 = 0.620\,\mathrm{MeV}, \beta_2 = 0.055$, $\omega_3 = 2.630\,\mathrm{MeV}, \beta_3 = 0.110$) plus bracketing individual neighboring even–even cores ($^{132}\mathrm{Xe}$: $\omega_2 = 0.668, \beta_2 = 0.141$ vs. $^{134}\mathrm{Ba}$: $\omega_2 = 0.605, \beta_2 = 0.162$; $^{204}\mathrm{Hg}$: $\omega_2 = 0.437, \beta_2 = 0.068$ vs. $^{206}\mathrm{Pb}$: $\omega_2 = 0.803, \beta_2 = 0.032$), evaluated per coupling for both DDH and ChEFT.
- **Axial Quadrupole Deformation**: Adiabatic Nilsson-like mixing $H(\beta_2) = H_{\rm Skyrme} - \beta_2\,r\,\frac{dU_p}{dr} Y_{20}$ in the $\Omega = I$ subspace across all 7 core EDFs at $\beta_2 = \pm 0.10$ for transitional $^{133}\mathrm{Cs}$ (both DDH and ChEFT; plus full scan $\beta_2 \in [-0.14, +0.14]$ on `SAMi`). Although $^{133}\mathrm{Cs}$ has a small static spectroscopic quadrupole moment ($Q_s = -0.00355\,\mathrm{b}$), its neighboring even–even cores $^{132}\mathrm{Xe}$/$^{134}\mathrm{Ba}$ exhibit soft quadrupole collectivity ($\beta_2^{\rm rms} = 0.14\text{--}0.16$), making $|\beta_2| \le 0.10$ a conservative static-deformation bracket alongside lab-frame PVC. For spherical $I=1/2^+$ $^{205}\mathrm{Tl}$, the diagnostic scan $\beta_2 \in [-0.08, +0.08]$ exposes the unprojected intrinsic-frame $3s_{1/2}$–$2d_{3/2}$ linear interference artifact, confirming that angular-momentum-conserving PVC is the physically valid quadrupole collective treatment.
- **Direct 7-EDF Chiral EFT NLO + TPE + Full IIa**: Spectral-function representation of de Vries et al.'s NLO TPE loops (10-point Gauss–Legendre dispersion integral over $\mu \in [2 m_\pi, \Lambda_S]$ with central $\Lambda_S = 600\,\mathrm{MeV}$ matching arXiv:2605.07826 Table `tab:Ci`, and $\Lambda_S = 700\,\mathrm{MeV}$ variation) combined with LO OPE ($h_\pi^1$), Gaussian-regulated NLO contacts ($C_0,\dots,C_4$, $\Lambda \in \{500, 600\}\,\mathrm{MeV}$, contact SRC $\in \{\text{None}, \text{AV18}, \text{CD-Bonn}\}$), and full 2-body ChEFT Diagram IIa evaluated directly on all 7 core EDFs.

### 6. Derived Two-Tier $6\times 6$ Covariance Matrices, Correlated Ratio, & 6D Global Tension Test
For both DDH and ChEFT, the $6\times 6$ theoretical covariance matrices are constructed with zero hardcoded fractions:
$$\Sigma_{\rm calc} = \Sigma_{\rm EDF} + \Sigma_{\rm SRC/reg} + \Sigma_{\rm spin} + \Sigma_{\rm pair} + \Sigma_{\rm op} + \Sigma_{\rm PVC} + \Sigma_{\rm def}, \qquad \Sigma_{\rm tot} = \Sigma_{\rm calc} + \Sigma_{\rm 2p2h}^{\rm (emp)},$$
where:
- $\Sigma_{\rm EDF} = \operatorname{Cov}_{\rm EDF}(\mathbf{a}_{\rm avg})$ across the 7 core EDFs; $\Sigma_{\rm SRC} = \mathbf{d}_{\rm SRC}\mathbf{d}_{\rm SRC}^T$ with $\mathbf{d}_{\rm SRC} = \frac{1}{2}(\bar{\mathbf{a}}_{\rm CD\text{-}Bonn} - \bar{\mathbf{a}}_{\rm AV18})$ (in ChEFT, $\Sigma_{\rm reg+SRC}$ sums the 6-config $(\Lambda, \text{SRC}_{\rm ct})$ covariance, the OPE-SRC half-difference, and the $\Lambda_S = 700\text{ vs. }600\,\mathrm{MeV}$ TPE shift);
- $\Sigma_{\rm spin} = \mathbf{d}_{\rm cal}\mathbf{d}_{\rm cal}^T + \mathbf{d}_{\rm mod}\mathbf{d}_{\rm mod}^T$ with $\mathbf{d}_{\rm cal} = \frac{1}{2}(\mathbf{a}_{\rm M48} - \mathbf{a}_{\rm M610})$ and 2-model bracket half-width $\mathbf{d}_{\rm mod} = \frac{1}{2}(\mathbf{a}_{\rm native} - \mathbf{a}_{\rm M59})$ on `SAMi` (SRC-averaged in DDH); $\Sigma_{\rm pair} = \mathbf{d}_{\rm pair}\mathbf{d}_{\rm pair}^T$ from $\frac{1}{2}(\mathbf{a}_{\Delta_{\rm hi}} - \mathbf{a}_{\Delta_{\rm lo}})$; $\Sigma_{\rm op} = \mathbf{d}_{\rm op}\mathbf{d}_{\rm op}^T$ from $\mathbf{a}_{\rm ES} - \mathbf{a}_{\rm Cart}$;
- $\Sigma_{\rm PVC} = \bar{\Delta}_{\rm PVC}\bar{\Delta}_{\rm PVC}^T + \operatorname{Cov}_{\rm EDF}(\Delta_{\rm PVC}) + \mathbf{d}_{\rm ph}\mathbf{d}_{\rm ph}^T$ propagates the live 7-EDF per-coupling PVC shifts $\Delta_{\rm PVC}(f) = (\mathbf{r}_{\rm PVC}(f) - \mathbf{1})\odot \mathbf{a}_{\rm avg}(f)$ and neighbor-core phonon bracket $\mathbf{d}_{\rm ph} = \frac{1}{2}[\mathbf{r}_{\rm PVC}(\text{core}_2) - \mathbf{r}_{\rm PVC}(\text{core}_1)]\odot\bar{\mathbf{a}}$;
- $\Sigma_{\rm def}(^{133}\mathrm{Cs}) = \frac{1}{14}\sum_{f\in\mathrm{CORE}}\sum_{s\in\{\pm 0.10\}} \Delta_{\rm def}(f, s)\Delta_{\rm def}(f, s)^T$ propagates the live 7-EDF per-coupling axial deformation shifts over $|\beta_2| \le 0.10$ ($\Sigma_{\rm def}(^{205}\mathrm{Tl}) = \mathbf{0}$);
- $\Sigma_{\rm 2p2h}^{\rm (emp)} = \mathbf{d}_{\rm 2p2h}^{\rm (emp)}(\mathbf{d}_{\rm 2p2h}^{\rm (emp)})^T$ with $\mathbf{d}_{\rm 2p2h}^{\rm (emp)} = \eta_{1^-/1^+}\,\Delta g_s^{\rm emp}\,\bar{\mathbf{a}}_{\rm spin}$ ($\eta_{1^-/1^+} = 1.0$ baseline) and $\Delta g_s^{\rm emp} = (\mu_{\rm exp} - \bar{\mu}_{\rm QRPA})/\overline{(\partial\mu/\partial g_s)}$ (computed live from `gs_fac = 1.0` vs. `0.8` across all 7 core EDFs with $g_l^p = 1.10, g_l^n = -0.05$), cleanly separated as a phenomenological beyond-1p1h assumption.

Non-atomic hadronic PV observables ($\vec{p}p$ from Haxton–Holstein 2013 Eqs. 642–643; $\vec{p}\alpha$, $^{18}\mathrm{F}$, $^{19}\mathrm{F}$ inverted from Haxton 2002 Table VI using their published experimental uncertainties verbatim; NPDGamma 2018; $\vec{n}+{}^3\mathrm{He}\to p+t$ from Gericke et al. 2020) are fitted in the full 6D DDH space (regularized on unconstrained orthogonal directions by the DDH reasonable-range prior) and tested against atomic $\kappa_a^{\rm exp}$ via
$$z = \frac{|\kappa_a^{\rm exp} - \bar{\mathbf{a}}\cdot\hat{\mathbf{h}}|}{\sqrt{\sigma_{\rm exp}^2 + \bar{\mathbf{a}}^T \Sigma_h \bar{\mathbf{a}} + \hat{\mathbf{h}}^T \Sigma_{\rm th} \hat{\mathbf{h}} + \operatorname{Tr}(\Sigma_{\rm th}\Sigma_h)}},$$
evaluated separately for $\Sigma_{\rm th} = \Sigma_{\rm calc}$ (Tier 1) and $\Sigma_{\rm th} = \Sigma_{\rm tot}$ (Tier 2). For the correlated ratio $R_{\rm Tl/Cs}(\mathbf{h}) = (\mathbf{a}_{\rm Tl}\cdot\mathbf{h})/(\mathbf{a}_{\rm Cs}\cdot\mathbf{h})$, correlated uncertainties (`EDF`, `SRC`, `Spin`, `Op`, 7-EDF `PVC`) are evaluated simultaneously in numerator and denominator before taking differences/variances, while independent nuclear uncertainties (`Pairing`, $^{133}\mathrm{Cs}$ `Def`, neighbor-core phonon brackets, and Tier 2 `2p2h*`) and hadronic coupling uncertainty $\sigma_h = \sqrt{\nabla_{\mathbf{h}} R^T \Sigma_h \nabla_{\mathbf{h}} R}$ are propagated directly.

---

## Verification

The standalone verification script `/workspace/submission/PC-008176/verify.py` (Python 3 + standard library + `numpy` + `scipy` ONLY, zero network calls, zero external files, zero hardcoded uncertainty percentages) was executed completely standalone from `/tmp` with empty `PYTHONPATH` and warnings treated as errors:

```bash
cd /tmp && PYTHONPATH="" python3 -W error /workspace/submission/PC-008176/verify.py
```

Observed exit code: **`0`**, wall-clock runtime: **`103.1 s`** (`72.6 s` in verifier, under the 5-minute limit). Verbatim observed stdout:

```text
================================================================================
PC-008176 LIVE VERIFICATION SUITE (workers=20, stdlib+numpy+scipy only)
================================================================================

[STAGE 1] BENCHMARKS 1-5 & MATHEMATICAL SELF-TESTS
  Bench 1 (SAMi 208Pb vs Roca-Maza PRC 2012 Table II): B=1635.83 MeV (pub 1636.61), r_c=5.517 fm (pub 5.50), dr_np=0.147 fm (pub 0.15), dE_SO(2f_p)=1.875 MeV (pub 1.88)
  Bench 2A (Haxton 2002 Table II, 133Cs HO+SO, Exact Gauge Invariance):
    ES:   conv= -6.509 (-6.508), mag=+54.477 (+54.471), so= -4.802 (-4.802), pnc=+7.333 (+7.333), tot=+50.499 (+50.495)
    Cart: conv= -6.399 (-6.399), mag=+54.477 (+54.471), so= -7.203 (-7.202), pnc=+9.625 (+9.625), tot=+50.500 (+50.495)
  Bench 2B (Fast BLAS DDH W_HF vs Explicit J-summed 2-body DDH): max|diff| = 3.55e-15 MeV  [PASS < 1e-13]
  Bench 2C (MS-SRC f_pi PV MEC on SAMi 133Cs): bare=+9.40, 1+q=+7.98 (Haxton Tab V: +8.58)
  Bench 2D (Fast BLAS ChEFT+TPE W_HF vs Explicit J-summed 2-body ChEFT): max|diff| = 3.55e-15 MeV  [PASS < 1e-13]
  Bench 3 (Dmitriev & Telitsin 2000 Tables 1-2, kappa^Khr / g_p x 10^2):
    133Cs (no pair): s.p.=+6.73 (+7.0), V-V0=-3.47 (-3.5), dVp=+1.27 (+1.2), dVn=+0.25 (+0.24), Tot_p=+4.53 (+4.7)
    133Cs (pair):    V-V0=-3.34 (-3.5), dVp=+1.34 (+1.9), dVn=+0.22 (+0.17)
    205Tl (no pair): s.p.=+10.27 (+10.8), V-V0=-5.30 (-5.7), dVp=+2.77 (+3.1), Tot_p=+7.74 (+8.2)
  Bench 4A (Analytic BCS Triangle Loop vs Direct m-scheme BdG, Delta=1.2 MeV): ana=-0.0571265, BdG=-0.0571270, rel=8.35e-06  [PASS < 1e-4]
  Bench 4B (Ban et al. 2010 Odd-A Perturbed-HF Duality & QRPA): Dir1=+0.32089472, Dir2=+0.32089472, |D1-D2|/|D1|=3.18e-11, |QRPA-HF|/|HF|=1.12e-02  [PASS]
  Bench 4C (Precomputed BCS Triangle Kernel G_tri vs Direct Formula): rel=0.00e+00  [PASS < 1e-13]
  Bench 5A (Self-Consistent 1- T-even Skyrme QRPA IVGDR E1, SAMi):
    208Pb: E_GDR=13.79 MeV (pub 13.95), m1/TRK=1.377 (exact 1.38)
    133Cs: <1/E>_E1^-1=16.08 MeV (exp 15.8); 205Tl: <1/E>_E1^-1=13.96 MeV (exp 14.5)
  Bench 5B (1+ T-odd QRPA Magnetic Moments, SAMi M59, RMS=0.286 mu_N):
    133Cs: +2.444 (exp +2.582, Sch +1.717) | 209Bi: +3.829 (exp +4.111, Sch +2.624) | 205Tl: +2.156 (exp +1.638, Sch +2.793) | 207Pb: +0.499 (exp +0.593, Sch +0.638) | 137Ba: +0.758 (exp +0.937, Sch +1.148)

[STAGE 2] LIVE 11-EDF x MULTI-SRC, EXACT IIa, CLOSURE AUDIT, BEYOND-SPHERICAL & ChEFT

  --- 133Cs: All 11 Skyrme EDFs (AV18, M59, ES + Exact IIa) ---
  Force       r_c  dr_np   mu_Q mu_PVC     f_pi   h_rho0   h_rho1   h_rho2 h_omega0 h_omega1  kap(BV)  Z_pvc  PVC_r
  SAMi      4.822  0.131 +2.444 +2.372   +46.75   -12.71    -3.49    +0.13    -9.25    -8.89  +0.0435  0.918  0.996
  SLy4      4.820  0.140 +2.511 +2.392   +44.26   -12.33    -3.42    +0.10    -8.95    -8.58  +0.0417  0.798  1.024
  SLy5      4.812  0.143 +2.513 +2.391   +44.08   -12.30    -3.41    +0.10    -8.94    -8.56  +0.0415  0.797  1.026
  SkM*      4.808  0.146 +2.564 +2.431   +43.17   -12.41    -3.40    +0.08    -8.98    -8.49  +0.0412  0.743  1.019
  SGII      4.811  0.117 +2.474 +2.398   +46.97   -13.16    -3.56    +0.14    -9.50    -9.04  +0.0443  0.918  1.015
  SV-min    4.799  0.155 +2.587 +2.479   +48.84   -14.51    -3.91    +0.15   -10.10    -9.49  +0.0471  0.804  1.014
  SV-bas    4.801  0.139 +2.550 +2.453   +47.06   -13.72    -3.68    +0.13    -9.73    -9.14  +0.0451  0.834  1.015
  SV-sym28  4.803  0.112 +2.544    --    +47.29   -13.76    -3.66    +0.15    -9.76    -9.16  +0.0453    --     -- 
  SV-sym34  4.798  0.194 +2.558    --    +46.57   -13.63    -3.70    +0.09    -9.68    -9.07  +0.0448    --     -- 
  SV-mas07  4.808  0.149 +2.472    --    +44.06   -12.16    -3.35    +0.10    -8.94    -8.54  +0.0413    --     -- 
  SV-mas10  4.799  0.141 +2.581    --    +48.22   -14.36    -3.81    +0.14   -10.06    -9.37  +0.0466    --     -- 
  --- 133Cs: Exact 2-Body Diagram IIa (SAMi) ---
    DDH AV18   : f_pi= -2.657 h_rho0= +0.207 h_rho1= -1.088 h_rho2= -0.697 h_omega0= -0.657 h_omega1= -1.017
    DDH CDBonn : f_pi= -2.769 h_rho0= +0.203 h_rho1= -1.592 h_rho2= -1.023 h_omega0= -0.956 h_omega1= -1.574
    DDH MS     : f_pi= -2.364 h_rho0= +0.139 h_rho1= -0.642 h_rho2= -0.410 h_omega0= -0.388 h_omega1= -0.587
    ChEFT 500AV: h_pi1= -3.853 C_0= +0.128 C_1= -0.769 C_2= -0.632 C_3= +0.962 C_4= +0.324
  --- 133Cs: Haxton Closure Audit (E_E1 = 16.08 MeV) ---
    f_pi: E_QRPA/E_E1=1.31 (Hax 0.90) | h_rho0: E_QRPA/E_E1=1.21 (Hax 0.60) | h_omega0: E_QRPA/E_E1=1.17 (Hax 0.60) | h_rho2: E_QRPA/E_E1=1.30 (Hax 1.28)
  --- 133Cs: Axial Deformation Sensitivity (SAMi+AV18 + 7-EDF mean at +-0.10) ---
    SAMi: b2=-0.14: 0.765 (w=0.98) | b2=-0.10: 0.860 (w=0.99) | b2=-0.08: 0.899 (w=0.99) | b2=+0.00: 1.000 (w=1.00) | b2=+0.08: 1.027 (w=1.00) | b2=+0.10: 1.024 (w=1.00) | b2=+0.14: 1.005 (w=0.99)
    7-EDF mean: b2=-0.10: 0.905+-0.024 | b2=+0.10: 0.998+-0.016

  --- 205Tl: All 11 Skyrme EDFs (AV18, M59, ES + Exact IIa) ---
  Force       r_c  dr_np   mu_Q mu_PVC     f_pi   h_rho0   h_rho1   h_rho2 h_omega0 h_omega1  kap(BV)  Z_pvc  PVC_r
  SAMi      5.505  0.147 +2.156 +2.120   -31.24    +9.39    +1.57    -0.68    +6.19    +5.33  -0.2704  0.905  0.975
  SLy4      5.501  0.161 +2.247 +2.191   -33.45    +9.88    +1.72    -0.72    +6.48    +5.72  -0.2872  0.897  0.968
  SLy5      5.492  0.163 +2.247 +2.189   -33.28    +9.89    +1.71    -0.72    +6.49    +5.69  -0.2866  0.895  0.967
  SkM*      5.494  0.168 +2.252 +2.178   -34.26   +10.38    +1.77    -0.73    +6.78    +5.84  -0.2976  0.887  0.964
  SGII      5.498  0.134 +2.206 +2.166   -34.25   +10.40    +1.77    -0.75    +6.75    +5.86  -0.2977  0.915  0.977
  SV-min    5.486  0.172 +2.189 +2.147   -39.15   +12.49    +2.18    -0.82    +7.89    +6.73  -0.3480  0.900  0.985
  SV-bas    5.484  0.156 +2.200 +2.138   -35.99   +11.37    +1.91    -0.77    +7.31    +6.18  -0.3186  0.898  0.970
  SV-sym28  5.482  0.119 +2.199    --    -36.14   +11.43    +1.89    -0.79    +7.33    +6.21  -0.3199    --     -- 
  SV-sym34  5.487  0.227 +2.198    --    -35.48   +11.24    +1.92    -0.71    +7.27    +6.08  -0.3150    --     -- 
  SV-mas07  5.489  0.170 +2.228    --    -31.90    +9.51    +1.62    -0.69    +6.31    +5.48  -0.2753    --     -- 
  SV-mas10  5.483  0.154 +2.188    --    -37.82   +12.23    +2.04    -0.80    +7.77    +6.48  -0.3383    --     -- 
  --- 205Tl: Exact 2-Body Diagram IIa (SAMi) ---
    DDH AV18   : f_pi= +2.630 h_rho0= -0.353 h_rho1= +0.284 h_rho2= +0.154 h_omega0= +0.172 h_omega1= +0.092
    DDH CDBonn : f_pi= +2.785 h_rho0= -0.455 h_rho1= +0.434 h_rho2= +0.232 h_omega0= +0.241 h_omega1= +0.130
    DDH MS     : f_pi= +2.264 h_rho0= -0.226 h_rho1= +0.161 h_rho2= +0.087 h_omega0= +0.103 h_omega1= +0.053
    ChEFT 500AV: h_pi1= +3.006 C_0= +0.006 C_1= +0.234 C_2= +0.116 C_3= -0.182 C_4= -0.371
  --- 205Tl: Haxton Closure Audit (E_E1 = 13.96 MeV) ---
    f_pi: E_QRPA/E_E1=1.22 (Hax 0.90) | h_rho0: E_QRPA/E_E1=1.12 (Hax 0.60) | h_omega0: E_QRPA/E_E1=1.07 (Hax 0.60) | h_rho2: E_QRPA/E_E1=1.27 (Hax 1.28)
  --- 205Tl: Axial Deformation Sensitivity (SAMi+AV18, unprojected Nilsson diagnostic) ---
    SAMi: b2=-0.08: 0.150 (w=0.53) | b2=-0.05: 0.212 (w=0.66) | b2=-0.02: 0.568 (w=0.90) | b2=+0.00: 1.000 (w=1.00) | b2=+0.02: 1.217 (w=0.95) | b2=+0.05: 1.290 (w=0.86) | b2=+0.08: 1.291 (w=0.80)

[STAGE 3] DERIVED TWO-TIER UNCERTAINTY BUDGETS (ZERO HARDCODED FRACTIONS), COVARIANCE & TENSION

  >>> 133Cs: <I||a_1/e||I> Derived DDH Response & Two-Tier Uncertainty Budget <<<
  mu_QRPA=+2.521+-0.051 (mu_PVC=+2.417, exp=+2.582), dmu/dgs=-1.671 => Delta_gs_emp=-0.0368 (PVC:-0.0989)
  q_sig_iv=0.755+-0.029, PVC_bv=1.016+-0.010, kZ0(QRPA/PDG)=+0.0115/+0.0049
  Coupling   Central | +-Calc   (%) |   EDF   SRC  Spin  Pair    Op   PVC   Def | 2p2h* |  +-Tot   (%) |   Hax02
  f_pi        +47.52 |   5.39 11.3% |  2.13  1.64  3.15  0.73  0.64  0.74  3.22 |  2.39 |   5.89 12.4% |  +60.74
  h_rho0      -16.02 |   3.61 22.5% |  1.02  3.01  0.75  0.27  0.93  0.34  1.15 |  0.79 |   3.69 23.1% |  -15.78
  h_rho1       -4.47 |   1.11 24.9% |  0.22  0.91  0.42  0.06  0.25  0.08  0.32 |  0.18 |   1.13 25.2% |   -3.87
  h_rho2       +0.09 |   0.09 92.7% |  0.03  0.03  0.07  0.01  0.02  0.00  0.01 |  0.03 |   0.09 98.5% |   +0.36
  h_omega0    -12.15 |   3.05 25.1% |  0.58  2.80  0.42  0.16  0.23  0.27  0.88 |  0.54 |   3.10 25.5% |  -10.09
  h_omega1    -11.57 |   2.98 25.8% |  0.47  2.69  0.77  0.15  0.23  0.26  0.84 |  0.51 |   3.02 26.1% |   -4.87
  (*2p2h = phenomenological mu-calibrated beyond-1p1h proxy: |Delta_gs_emp * a_spin|, assuming eta_(1-/1+)=1.0, gl_p=1.10, gl_n=-0.05)
  DDH BV kappa_a^Hax: +0.0492 +- 0.0077 (calc 15.7%) | +- 0.0081 (tot 16.4%)
  DDH BV kappa^Khr  : +0.1936 +- 0.0304 (calc) | +- 0.0318 (tot)
  2D slope -f_pi/h_rho0: +2.97 +- 0.52 (calc) | +- 0.52 (tot)  [Hax02: +3.85]
  kappa_a^Hax (per 10^-7, calc): f_pi=+0.00535(061)  h_rho0=-0.00180(041)  h_rho1=-0.00050(013)  h_rho2=+0.00001(001)  h_omega0=-0.00137(034)  h_omega1=-0.00130(034)
  kappa_a^Hax (per 10^-7, tot) : f_pi=+0.00535(066)  h_rho0=-0.00180(042)  h_rho1=-0.00050(013)  h_rho2=+0.00001(001)  h_omega0=-0.00137(035)  h_omega1=-0.00130(034)
  133Cs Correlation Matrix Tier-1 Computed (R_calc):
    f_pi     +1.000 -0.649 -0.700 +0.548 -0.620 -0.681
    h_rho0   -0.649 +1.000 +0.964 -0.067 +0.933 +0.923
    h_rho1   -0.700 +0.964 +1.000 -0.189 +0.905 +0.939
    h_rho2   +0.548 -0.067 -0.189 +1.000 +0.141 +0.027
    h_omega0 -0.620 +0.933 +0.905 +0.141 +1.000 +0.985
    h_omega1 -0.681 +0.923 +0.939 +0.027 +0.985 +1.000
  133Cs Correlation Matrix Tier-2 Total (R_tot):
    f_pi     +1.000 -0.666 -0.697 +0.608 -0.628 -0.682
    h_rho0   -0.666 +1.000 +0.964 -0.134 +0.935 +0.924
    h_rho1   -0.697 +0.964 +1.000 -0.230 +0.907 +0.941
    h_rho2   +0.608 -0.134 -0.230 +1.000 +0.073 -0.032
    h_omega0 -0.628 +0.935 +0.907 +0.073 +1.000 +0.985
    h_omega1 -0.682 +0.924 +0.941 -0.032 +0.985 +1.000

  >>> 205Tl: <I||a_1/e||I> Derived DDH Response & Two-Tier Uncertainty Budget <<<
  mu_QRPA=+2.214+-0.036 (mu_PVC=+2.161, exp=+1.638), dmu/dgs=+2.095 => Delta_gs_emp=-0.2749 (PVC:-0.2498)
  q_sig_iv=0.734+-0.016, PVC_bv=0.972+-0.007, kZ0(QRPA/PDG)=-0.1004/-0.0426
  Coupling   Central | +-Calc   (%) |   EDF   SRC  Spin  Pair    Op   PVC   Def | 2p2h* |  +-Tot   (%) |   Hax02
  f_pi        -35.83 |   3.90 10.9% |  2.59  1.31  1.69  1.09  1.30  1.02  0.00 | 14.12 |  14.64 40.9% |  -18.03
  h_rho0      +13.03 |   3.17 24.4% |  1.29  2.49  0.52  0.39  1.29  0.38  0.00 |  5.16 |   6.06 46.5% |   +3.76
  h_rho1       +2.34 |   0.74 31.5% |  0.23  0.53  0.27  0.06  0.34  0.06  0.00 |  0.86 |   1.13 48.5% |   +0.33
  h_rho2       -0.86 |   0.16 18.4% |  0.05  0.12  0.05  0.03  0.06  0.03  0.00 |  0.40 |   0.43 49.9% |   -0.30
  h_omega0     +8.91 |   2.32 26.0% |  0.75  2.07  0.31  0.25  0.57  0.25  0.00 |  3.20 |   3.95 44.4% |   +2.76
  h_omega1     +7.71 |   2.03 26.4% |  0.57  1.80  0.44  0.21  0.52  0.22  0.00 |  2.81 |   3.47 45.0% |   +1.26
  (*2p2h = phenomenological mu-calibrated beyond-1p1h proxy: |Delta_gs_emp * a_spin|, assuming eta_(1-/1+)=1.0, gl_p=1.10, gl_n=-0.05)
  DDH BV kappa_a^Hax: -0.3414 +- 0.0539 (calc 15.8%) | +- 0.1439 (tot 42.1%)
  DDH BV kappa^Khr  : +0.2560 +- 0.0404 (calc) | +- 0.1079 (tot)
  2D slope -f_pi/h_rho0: +2.75 +- 0.58 (calc) | +- 0.58 (tot)  [Hax02: +4.80]
  kappa_a^Hax (per 10^-7, calc): f_pi=-0.03695(402)  h_rho0=+0.01344(327)  h_rho1=+0.00241(076)  h_rho2=-0.00089(016)  h_omega0=+0.00919(239)  h_omega1=+0.00795(209)
  kappa_a^Hax (per 10^-7, tot) : f_pi=-0.03695(1510)  h_rho0=+0.01344(625)  h_rho1=+0.00241(117)  h_rho2=-0.00089(044)  h_omega0=+0.00919(408)  h_omega1=+0.00795(358)

  133Cs Current Conservation (ES vs Cart on SAMi+AV18): +0.0435 vs +0.0429 (rel = 1.36%)

  --- Direct 7-EDF Chiral EFT NLO + TPE Response (Exact IIa, Lam=500..600, LS=600..700, ZERO hardcoded f_mb) ---

  >>> 133Cs ChEFT NLO+TPE Derived Two-Tier Uncertainty Budget <<<
  LEC      Central | +-Calc   (%) |   EDF   Reg  Spin  Pair    Op   PVC   Def | 2p2h* |  +-Tot   (%)
  h_pi1     +45.65 |   5.15 11.3% |  2.11  1.55  2.97  0.70  0.53  0.73  3.09 |  2.36 |   5.67 12.4%
  C_0        +8.94 |   1.42 15.9% |  0.54  1.02  0.33  0.13  0.30  0.22  0.64 |  0.42 |   1.48 16.6%
  C_1        -3.80 |   0.44 11.7% |  0.18  0.22  0.12  0.05  0.15  0.06  0.27 |  0.16 |   0.47 12.4%
  C_2        -3.30 |   0.43 13.2% |  0.14  0.19  0.23  0.04  0.14  0.05  0.23 |  0.14 |   0.46 13.8%
  C_3        +0.31 |   0.09 27.4% |  0.03  0.01  0.06  0.01  0.04  0.01  0.02 |  0.02 |   0.09 28.2%
  C_4        -6.52 |   0.98 15.0% |  0.36  0.42  0.51  0.11  0.37  0.13  0.46 |  0.35 |   1.04 15.9%
  Chiral order breakdown (GM26): LO_OPE=+0.0107, NLO_TPE=+0.0003, NLO_ct=+0.0339 => sum=+0.0449; Weinberg N2LO_est(m_pi/k_F)=0.0087/0.0155
  GM2026 ChEFT kappa_a^Hax = +0.0449 +- 0.0031(LEC) +- 0.0067(calc) | +- 0.0070(tot)
    vs Johnson03: calc=3.02s | tot(incl 2p2h*)=2.99s | +N2LO(m_pi/k_F)=2.69s/2.25s | PDG kZ0: 3.54s(calc)/3.51s(tot)
    vs Chakrab24: calc=3.24s | tot(incl 2p2h*)=3.22s | +N2LO(m_pi/k_F)=2.89s/2.42s | PDG kZ0: 3.76s(calc)/3.73s(tot)
    vs Pandey25 : calc=4.00s | tot(incl 2p2h*)=3.97s | +N2LO(m_pi/k_F)=3.60s/3.05s | PDG kZ0: 4.49s(calc)/4.46s(tot)

  >>> 205Tl ChEFT NLO+TPE Derived Two-Tier Uncertainty Budget <<<
  LEC      Central | +-Calc   (%) |   EDF   Reg  Spin  Pair    Op   PVC   Def | 2p2h* |  +-Tot   (%)
  h_pi1     -35.54 |   3.79 10.7% |  2.61  1.33  1.59  1.05  1.06  1.02  0.00 | 14.20 |  14.70 41.4%
  C_0        -7.48 |   1.24 16.6% |  0.69  0.85  0.24  0.20  0.45  0.22  0.00 |  2.78 |   3.04 40.6%
  C_1        +2.55 |   0.34 13.2% |  0.22  0.16  0.09  0.07  0.15  0.07  0.00 |  0.90 |   0.96 37.7%
  C_2        +2.06 |   0.30 14.6% |  0.16  0.13  0.13  0.06  0.16  0.06  0.00 |  0.74 |   0.80 38.8%
  C_3        +0.64 |   0.14 21.1% |  0.06  0.05  0.05  0.02  0.10  0.02  0.00 |  0.37 |   0.39 61.0%
  C_4        +5.38 |   0.86 16.0% |  0.47  0.37  0.30  0.15  0.50  0.16  0.00 |  2.22 |   2.38 44.2%
  Chiral order breakdown (GM26): LO_OPE=-0.0754, NLO_TPE=-0.0027, NLO_ct=-0.2741 => sum=-0.3522; Weinberg N2LO_est(m_pi/k_F)=0.0702/0.1258
  GM2026 ChEFT kappa_a^Hax = -0.3522 +- 0.0231(LEC) +- 0.0521(calc) | +- 0.1442(tot)

  --- Global 2026 Hadronic PV Fits & 133Cs Tension (Tier-1 Computed vs Tier-2 incl. 2p2h*) ---
  D1 Classic HH13 (pp+pa+18F+19F) (chi2=1.22): pred=+0.0408+-0.0052(h) +- 0.0092(calc) | +- 0.0094(tot)
    [Calc] Johnson03: 2.98s (p=0.0029) | Chakrab24: 3.19s | Pandey25: 3.91s (p=0.0001) | PDG kZ0: 3.46s-4.36s
    [Tot ] Johnson03: 2.97s (p=0.0030) | Chakrab24: 3.17s | Pandey25: 3.89s (p=0.0001) | PDG kZ0: 3.44s-4.34s
  D2 Full 2026 HPV (D1+NPDG+n3He) (chi2=8.91): pred=+0.0436+-0.0049(h) +- 0.0085(calc) | +- 0.0088(tot)
    [Calc] Johnson03: 2.90s (p=0.0038) | Chakrab24: 3.11s | Pandey25: 3.84s (p=0.0001) | PDG kZ0: 3.38s-4.31s
    [Tot ] Johnson03: 2.88s (p=0.0040) | Chakrab24: 3.09s | Pandey25: 3.82s (p=0.0001) | PDG kZ0: 3.36s-4.28s
  D3 Pure Few-Nucleon A<=4 (pp+pa+N+He) (chi2=2.07): pred=+0.0527+-0.0065(h) +- 0.0098(calc) | +- 0.0101(tot)
    [Calc] Johnson03: 2.28s (p=0.0227) | Chakrab24: 2.48s | Pandey25: 3.21s (p=0.0013) | PDG kZ0: 2.74s-3.65s
    [Tot ] Johnson03: 2.26s (p=0.0238) | Chakrab24: 2.46s | Pandey25: 3.18s (p=0.0015) | PDG kZ0: 2.72s-3.62s
  D5 Gardner-Muralidhara 2026 NLO pQCD+LQCD (DDH): pred=+0.0282+-0.0024(h) +- 0.0047(calc) | +- 0.0049(tot)
    [Calc] Johnson03=4.14s | Chakrab24=4.38s | Pandey25=5.10s | PDG kZ0: 4.68s-5.61s
    [Tot ] Johnson03=4.13s | Chakrab24=4.36s | Pandey25=5.08s | PDG kZ0: 4.67s-5.60s
  [Robustness] D2 with mu_PVC-calibrated 133Cs 2p-2h (Delta_gs=-0.099): sig_nuc=0.0102 -> Johnson03=2.77s, Pandey25=3.69s
  [Robustness] D2 with +20% 19F theory allowance: pred=+0.0438+-0.0052(h) -> Johnson03=2.86s, Pandey25=3.79s

  --- Fully Propagated Correlated 205Tl / 133Cs Ratio (at D2 global HPV fit, ZERO hardcoded fractions) ---
  Central R(Tl/Cs) = -7.005  (14-point EDFxSRC mean=-6.995 +- 0.347 [5.0%])
  Tier-1 Computed Within-Model Error: +- 0.822 (11.7%):
    EDF=0.359 (5.1%) | SRC=0.023 (0.3%) [EDF+SRC=0.360, 5.1%]
    Spin=0.177 (2.5%) | Pair=0.235 (3.4%) | Op=0.139 (2.0%)
    PVC=0.329 (4.7%, mean_mult=0.956+-0.015) | Def(Cs +-0.10)=0.561 (8.0%) | h(D2)=0.129 (1.8%)
  Tier-2 Empirically mu-Calibrated 2p-2h Allowance*: +- 2.744 (39.2%; Cs=-4.8%, Tl=-38.9%)
  Tier-2 Total Ratio Error (calc + 2p2h*): R = -7.01 +- 2.86 (40.9%) [Directional mu-quenched R_dir = -4.50]
  Ratio stability across weak-coupling sets: D1=-7.24 | D2=-7.01 | D3=-7.08 | DDH_BV=-6.94 | GM26_DDH=-7.60 | GM26_ChEFT=-7.85
  133Cs vs 205Tl Tension (Tier-1 Computed vs Tier-2 incl. 2p2h* vs Directional mu-quenched):
    Johnson03 vs Seattle     : [Calc] -0.687+-0.138 -> 2.51s | [Tot] -0.687+-0.302 -> 2.12s | [DirQ] -0.441+-0.089 -> 1.99s
    Pandey25  vs Seattle     : [Calc] -0.834+-0.154 -> 2.82s | [Tot] -0.834+-0.361 -> 2.24s | [DirQ] -0.535+-0.099 -> 2.21s
    Johnson03 vs Sea+Oxf avg : [Calc] -0.687+-0.138 -> 2.78s | [Tot] -0.687+-0.302 -> 2.12s | [DirQ] -0.441+-0.089 -> 2.13s
    Pandey25  vs Sea+Oxf avg : [Calc] -0.834+-0.154 -> 3.18s | [Tot] -0.834+-0.361 -> 2.23s | [DirQ] -0.535+-0.099 -> 2.42s
  [2p2h* Proxy Sensitivity] Transfer factor eta_(1-/1+) & naive |Delta_mu/mu| comparison:
    eta=0.5: Cs D2 z(J03/P25)=2.89s/3.83s | sig(R)=1.60 (22.8%) | Cs-Tl z(J03-Sea/P25-SeaOxf)=2.39s/2.83s
    eta=1.0: Cs D2 z(J03/P25)=2.88s/3.82s | sig(R)=2.86 (40.9%) | Cs-Tl z(J03-Sea/P25-SeaOxf)=2.12s/2.23s
    eta=1.5: Cs D2 z(J03/P25)=2.86s/3.79s | sig(R)=4.20 (59.9%) | Cs-Tl z(J03-Sea/P25-SeaOxf)=1.82s/1.75s
    naive |dmu/mu_QRPA| (Cs 2.4%, Tl 26.0%): sig(R)=2.01 (28.6%) | Cs-Tl z(J03-Sea/P25-SeaOxf)=2.31s/2.63s
    naive |dmu/mu_exp|  (Cs 2.4%, Tl 35.2%): sig(R)=2.60 (37.1%) | Cs-Tl z(J03-Sea/P25-SeaOxf)=2.18s/2.35s

  --- Fully Propagated Correlated 7-EDF ChEFT (GM26) 205Tl / 133Cs Ratio (ZERO hardcoded fractions) ---
  Central R_ChEFT(Tl/Cs) = -7.852 | Tier-1 Calc: +- 0.908 (11.6%) | Tier-2 Tot: +- 3.149 (40.1%) [DirQ=-5.11]
    EDF=0.367 (4.7%) | Reg+SRC=0.041 (0.5%) | Spin=0.201 (2.6%) | Pair=0.243 (3.1%)
    Op=0.177 (2.3%) | PVC=0.396 (5.0%, mult=0.952+-0.015) | Def=0.631 (8.0%) | LEC=0.040 (0.5%) | 2p2h*=3.015 (38.4%)
    ChEFT Johnson03 vs Seattle     : [Calc] -0.769+-0.154 -> 2.67s | [Tot] -0.769+-0.333 -> 2.20s | [DirQ] -0.501+-0.100 -> 2.13s
    ChEFT Pandey25  vs Sea+Oxf avg : [Calc] -0.934+-0.172 -> 3.40s | [Tot] -0.934+-0.398 -> 2.30s | [DirQ] -0.608+-0.112 -> 2.62s

================================================================================
ALL VERIFICATION CHECKS PASSED (exit 0) in 103.1 s!
================================================================================
```

---

## Sources

### Listed Problem Sources (All 5 Downloaded from arXiv & Verified from LaTeX Source)
1. **W. C. Haxton, C.-P. Liu, and M. J. Ramsey-Musolf**, *Nuclear Anapole Moments*, Phys. Rev. C **65**, 045502 (2002), [arXiv:nucl-th/0109014](https://arxiv.org/abs/nucl-th/0109014) (companion letter: Phys. Rev. Lett. **86**, 5247 (2001), [arXiv:nucl-th/0101018](https://arxiv.org/abs/nucl-th/0101018)).
2. **W. C. Haxton and B. R. Holstein**, *Hadronic Parity Violation*, Prog. Part. Nucl. Phys. **71**, 185 (2013), [arXiv:1303.4132](https://arxiv.org/abs/1303.4132).
3. **S. Gardner, J. Karthein, U.-G. Meißner, G. Muralidhara, P. Navrátil, and W. M. Snow**, *Hadronic parity violation: successes, challenges, and future prospects*, review chapter preprint (May 2026), [arXiv:2605.07826](https://arxiv.org/abs/2605.07826).
4. **S.-M. Udrescu, A. Belley, J. D. Holt, G. Perez, and R. F. Garcia Ruiz**, *Probing the electroweak structure of nuclei with rare atoms and molecules*, review preprint (Aug 2026), [arXiv:2608.18219](https://arxiv.org/abs/2608.18219).
5. **J. Ginges and A. Borschevsky**, *Atomic Parity Violation: Standard Model Tests*, review chapter preprint (Nov 2026), [arXiv:2611.07997](https://arxiv.org/abs/2611.07997).

### Primary Nuclear-Structure, Atomic, & Experimental Sources Verified
6. **A. Belley, B. Romeo, J. Engel, D. Kekejian, T. Miyagi, S. Foster, P. Navrátil, B. C. He, S. R. Stroberg, J. D. Holt, and R. F. Garcia Ruiz**, *Ab initio calculation of symmetry-breaking observables* (PV-IMSRG), preprint (May 2026), [arXiv:2605.11353](https://arxiv.org/abs/2605.11353).
7. **V. F. Dmitriev and V. B. Telitsin**, *Many-body corrections to the nuclear anapole moment* I & II, Nucl. Phys. A **613**, 237 (1997), [arXiv:nucl-th/9602037](https://arxiv.org/abs/nucl-th/9602037); Nucl. Phys. A **674**, 168 (2000), [arXiv:nucl-th/9912004](https://arxiv.org/abs/nucl-th/9912004).
8. **V. F. Dmitriev, I. B. Khriplovich, and V. B. Telitsin**, *Nuclear Anapole Moments in Single Particle Approximation*, Nucl. Phys. A **577**, 691 (1994), [arXiv:nucl-th/9401021](https://arxiv.org/abs/nucl-th/9401021); **V. F. Dmitriev and I. B. Khriplovich**, Phys. Rep. **391**, 243 (2004), [arXiv:nucl-th/0309083](https://arxiv.org/abs/nucl-th/0309083).
9. **V. V. Flambaum and D. W. Murray**, *The anapole moment and nucleon weak interactions*, Phys. Rev. C **56**, 1641 (1997), [arXiv:nucl-th/9703050](https://arxiv.org/abs/nucl-th/9703050).
10. **N. Auerbach and B. A. Brown**, *Core-Polarization Contribution to the Nuclear Anapole Moment*, Phys. Rev. C **60**, 025501 (1999), [arXiv:nucl-th/9903032](https://arxiv.org/abs/nucl-th/9903032).
11. **W. R. Johnson, M. S. Safronova, and U. I. Safronova**, *Combined effect of coherent $Z$ exchange and the hyperfine interaction in atomic PNC*, Phys. Rev. A **67**, 062106 (2003), [arXiv:hep-ph/0302029](https://arxiv.org/abs/hep-ph/0302029).
12. **S. Ban, J. Dobaczewski, J. Engel, and A. Shukla**, *Fully self-consistent calculations of nuclear Schiff moments*, Phys. Rev. C **82**, 015501 (2010), [arXiv:1003.2598](https://arxiv.org/abs/1003.2598).
13. **F. Šimkovic, A. Faessler, H. Müther, V. Rodin, and M. Stauf**, *The $0\nu\beta\beta$-decay nuclear matrix elements with self-consistent short-range correlations*, Phys. Rev. C **79**, 055501 (2009), [arXiv:0902.0331](https://arxiv.org/abs/0902.0331).
14. **X. Roca-Maza, G. Colò, and H. Sagawa**, *A new Skyrme interaction with improved spin-isospin properties (SAMi)*, Phys. Rev. C **86**, 031306(R) (2012), [arXiv:1205.3958](https://arxiv.org/abs/1205.3958).
15. **M. Bender, J. Dobaczewski, J. Engel, and W. Nazarewicz**, *Gamow-Teller strength and the spin-isospin coupling constants of the Skyrme energy functional*, Phys. Rev. C **65**, 054322 (2002), [arXiv:nucl-th/0112056](https://arxiv.org/abs/nucl-th/0112056).
16. **P. Klüpfel, P.-G. Reinhard, T. J. Bürvenich, and J. A. Maruhn**, *Variations on a theme by Skyrme: A systematic study of adjustments of model parameters*, Phys. Rev. C **79**, 034310 (2009), [arXiv:0804.3385](https://arxiv.org/abs/0804.3385); **M. Dutra et al.**, Phys. Rev. C **85**, 035201 (2012), [arXiv:1202.3902](https://arxiv.org/abs/1202.3902).
17. **M. T. Gericke et al. (n3He Collaboration)**, *First Precision Measurement of the Parity Violating Asymmetry in Cold Neutron Capture on $^{3}\mathrm{He}$*, Phys. Rev. Lett. **125**, 131803 (2020), [arXiv:2004.11535](https://arxiv.org/abs/2004.11535); **D. Blyth et al. (NPDGamma Collaboration)**, *First Observation of $P$-odd $\gamma$ Asymmetry in Polarized Neutron Capture on Hydrogen*, Phys. Rev. Lett. **121**, 242002 (2018), [arXiv:1807.10192](https://arxiv.org/abs/1807.10192) (both compiled in [arXiv:2605.07826](https://arxiv.org/abs/2605.07826)).
18. **B. Pritychenko, M. Birch, B. Singh, and M. Horoi**, *Tables of E2 transition probabilities from the first $2^+$ states in even–even nuclei*, At. Data Nucl. Data Tables **107**, 1 (2016), [arXiv:1312.5975](https://arxiv.org/abs/1312.5975), [doi:10.1016/j.adt.2015.10.001](https://doi.org/10.1016/j.adt.2015.10.001) (neighboring-core $2^+_1$ energies and $\beta_2$ values for $^{132}\mathrm{Xe}, ^{134}\mathrm{Ba}, ^{204}\mathrm{Hg}, ^{206}\mathrm{Pb}$); **T. Kibédi and R. H. Spear**, *Reduced electric-octupole transition probabilities, $B(E3; 0^+_1 \to 3^-_1)$ — An update*, At. Data Nucl. Data Tables **80**, 35 (2002), [doi:10.1006/adnd.2001.0871](https://doi.org/10.1006/adnd.2001.0871) ($3^-_1$ octupole strengths).
19. **I. S. Towner**, *Quenching of spin matrix elements in nuclei*, Phys. Rep. **155**, 263 (1987), [doi:10.1016/0370-1573(87)90138-4](https://doi.org/10.1016/0370-1573(87)90138-4) (pionic orbital-MEC $g$-factors $\delta g_l^p \approx +0.10, \delta g_l^n \approx -0.05$ in heavy nuclei).
20. **Y. Hao, P. Navrátil, E. B. Norrgard, M. Iliaš et al.**, *Nuclear spin-dependent parity-violating effects in light polyatomic molecules*, Phys. Rev. A **102**, 052828 (2020), [arXiv:2007.00922](https://arxiv.org/abs/2007.00922).

---

## Comparison with known results

### Quantitative Comparison Against Published Nuclear-Structure Calculations

| Calculation | Nuclear Method | PVNN & SRC | MEC & Gauge | $\mu(^{133}\mathrm{Cs})$ ($\mu_N$) | $\kappa_a^{\rm Hax}(^{133}\mathrm{Cs})$ [DDH BV] | $\kappa_a^{\rm Hax}(^{205}\mathrm{Tl})$ [DDH BV] | $\kappa_{\rm Tl}/\kappa_{\rm Cs}$ | Uncertainty Budget |
|---|---|---|---|---:|---:|---:|---:|---|
| **Flambaum & Murray (1997)** | Single-particle WS | Zero-range $g_p$ | None | $+1.72$ (Sch) | $+0.071$ ($\kappa^{\rm Khr}=0.28$) | $-0.49$ | $-6.9$ | None |
| **Auerbach & Brown (1999)** | Skyrme SKX s.p. ($^{133}\mathrm{Sb}$) | Zero-range $g_p$ | None | $+1.72$ (Sch) | $+0.073$ (s.p. only) | — | — | None |
| **Dmitriev & Telitsin (2000)** | Chepurnov WS + FFS RPA + BCS | Zero-range $g_p, g_n$ | Zero-range contact | $+2.3\text{–}2.5$ | $+0.0391$ ($\kappa^{\rm Khr}=0.154$) | $-0.315$ ($\kappa^{\rm Khr}=0.236$) | $-8.05$ | None ($W_\pi$ unstable) |
| **Haxton et al. (2002)** | Truncated SM + HO + Closure | Finite-range DDH + MS | Finite-range (ES) | $+1.65$ | $+0.0541$ ($\kappa^{\rm Khr}=0.213$) | $-0.1337$ ($\kappa^{\rm Khr}=0.100$) | $-2.47$ | None |
| **Belley et al. (2026)** | *Ab initio* PV-IMSRG(2) | Chiral EFT / DDH | None ($\hat{a}_s$ only) | — (applied to $^{29}\mathrm{Si}$, not $^{133}\mathrm{Cs}$) | — | — | — | Not yet for $A=133$ |
| **This Work (2026)** | **11 Skyrme EDFs + $1^-/1^+$ QRPA + BCS triangle + full IIa + 7-EDF PVC + $\beta_2$** | **Finite-range DDH & direct 7-EDF ChEFT NLO+TPE + AV18/CD-Bonn** | **Finite-range MEC + ES/Cart ($1.36\%$)** | **$+2.521 \pm 0.051$** (exp $+2.582$) | **$+0.0492 \pm 0.0077_{\rm calc} \mid 0.0081_{\rm tot}$** | **$-0.3414 \pm 0.0539_{\rm calc} \mid 0.1439_{\rm tot}$** | **$-7.01 \pm 0.82_{\rm calc} \mid 2.86_{\rm tot}$** | **Derived Tier 1 + $\mu$-cal. Tier 2 $6\times 6$ cov (zero fixed %)** |

### Earlier Submissions Check (`OpenRSI-Foundation/physics-commons`)
Querying `repo:OpenRSI-Foundation/physics-commons "[PC-8176]" in:title` returns only Issue `#13074` (this submission under revision, `needs-changes`). There are no other independent submissions for PC-8176 / PC-008176 to compare against.
