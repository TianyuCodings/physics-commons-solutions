# PC-811: Light-element abundances in Earth’s liquid outer core

## Result

We establish tightened, quantitatively audited outer-core mass-fraction bounds for the five canonical light elements $\mathbf{w} = (w_{\text{H}}, w_{\text{C}}, w_{\text{O}}, w_{\text{Si}}, w_{\text{S}})$ in Earth's liquid outer core by performing the first joint inversion coupling all four constraint families published independently across 2014–2026: (i) 9-pressure ab initio outer-core $\rho(P)$ and $V_P(P)$ profiles against both PREM and EPOC (Umemoto & Hirose 2020; Irving et al. 2018; Liu & Jing 2024, 2026), (ii) inner-core boundary (ICB) solid–liquid chemical partitioning $D_i^{\text{s/l}}$ and density contrast $\Delta\rho_{\text{ICB}}$ together with 330 GPa binary Fe-liquidus eutectic limits and melting-point depressions (Liu & Jing 2024; Mita et al. 2024; Gan et al. 2026), (iii) inner-core homogeneous nucleation supercooling requirements (Wilson et al. 2025), and (iv) direct high-$P,T$ Atom Probe Tomography (APT) metal–silicate H/Si coupling alongside cosmochemical/core-formation S and C bounds (Hirose et al. 2021; Huang et al. 2026). All numerical inputs are drawn verbatim from the opened primary tables and published repositories, and every calculation is reproduced by `verify.py`.

Our joint synthesis yields **three principal results**:

### 1. Tightened 5-Element Bulk Mass Fractions (Separating Conditional Bounds from Structural Sensitivity)

| Element | Prior-Free LP Polytope (`LP-3`, PREM / `LP-4`, EPOC; $\pm 2\sigma\,\rho$ + ICB + Eut. + H/Si + S,C) | Primary Balanced $2\times 2\times 2$ (8-Model) Bayesian Synthesis: Median [90% CI] (95% CI), wt% | Unbiased 21-Model Structural Union Envelope: Median Span / [90% Union] ([95% Union]), wt% |
|---|---|---|---|
| **H** | **0.070–0.206** wt% (8.6–25.3 oceans) | **0.146 [0.107–0.187]** (0.100–0.195) wt% — **18.0 [13.1–23.0] oceans** | 0.106–0.159 / **[0.072–0.235]** (0.067–0.247) wt% — **8.9–28.9 oceans** |
| **C** | **0.00–0.60** wt% (0.00–1.42 wt% prior-free `LP-1`) | **0.10 [0.01–0.33]** (0.00–0.39) wt% | 0.05–0.21 / **[0.00–0.48]** (0.00–0.53) wt% |
| **O** | **0.34–4.81** (PREM) / **0.00–3.63** (EPOC) wt% | **1.39 [0.14–3.03]** (0.07–3.28) wt% | 0.41–3.11 / **[0.04–4.18]** (0.02–4.38) wt% |
| **Si** | **2.22–5.17** wt% | **4.29 [3.45–5.04]** (3.29–5.16) wt% | 3.01–4.79 / **[2.21–5.31]** (2.07–5.41) wt% |
| **S** | **1.10–2.30** wt% (0.00–4.80 wt% prior-free `LP-1`) | **1.45 [0.93–1.96]** (0.83–2.05) wt% | 1.17–1.64 / **[0.73–2.11]** (0.65–2.20) wt% |
| **$T_{\text{ICB}}$** | — | **5329 [5083–5545] K** ($T_{\text{CMB}} = 3920\,[3742\text{–}4075]$ K) | 90% union **[4810–5620] K** ($T_{\text{CMB}} = [3543\text{–}4139]$ K) |

*Note on composition convention:* Following Liu & Jing (2024, 2026) `GOAL.f90`, light-element mass fractions $w_i$ are referenced to the $\text{Fe–5 wt\% Ni}$ core alloy (with 5 wt% Ni shifting $\rho$ by $+0.18\%$ and $V_P$ by $-0.19\%$; Ni $= 10$ wt% is included in the structural envelope). Ocean-mass conversion uses $M_{\text{core}} = 1.94\times 10^{24}$ kg and $M_{\text{ocean}} = 1.41\times 10^{21}$ kg ($1\text{ wt\% H} = 122.95$ Earth ocean masses of $\text{H}_2\text{O}$). Under nominal ICB partition coefficients ($D_{\text{H}}(x_{\text{H}}) \approx 0.29$, $D_{\text{C}} = 0.25$, $D_{\text{O}} = 0$, $D_{\text{Si}} = 1.0$, $D_{\text{S}} = 0.75$), the primary 8-model synthesis implies solid inner-core light-element abundances of $0.043\,[0.031\text{–}0.056]$ wt% H, $0.02\,[0.00\text{–}0.08]$ wt% C, $4.29\,[3.45\text{–}5.04]$ wt% Si, and $1.08\,[0.70\text{–}1.47]$ wt% S.

Key tightenings relative to the 2021–2026 published record:
- **Hydrogen upper bound cut by 43% prior-free and ~48% in Bayesian synthesis:** Because outer-core/inner-core density and Fe-liquidus eutectic limits cap $w_{\text{Si}} \le 5.17$ wt% (instead of the generic $2\text{–}10$ wt% Si range assumed by Huang et al. 2026), coupling Huang et al. (2026)'s APT molar $\text{H/Si} \approx 1$ to outer-core density and ICB partitioning reduces the upper bound on core H from **0.36 wt% (45 oceans)** to **0.206 wt% (25.3 oceans)** prior-free (`LP-3/LP-4`), **0.187 wt% (23.0 oceans)** at 90% CI in the primary 8-model synthesis, and **0.235 wt% (28.9 oceans)** across the entire 21-model structural union envelope (including relaxed $\text{H/Si} \in [0.5, 2.0]$).
- **Exact $2\times 2\times 2$ factorial attribution of remaining structural variance:** Across the orthogonal primary factorial $\{\text{PREM}, \text{EPOC}\} \times \{\text{LJ24 } 13.6375, \text{Gan26 } 13.48\text{ g cm}^{-3}\text{ solid Fe}\} \times \{\text{fixed } 6200\text{ K}, \text{self-consistent liquidus } T_{\text{ICB}}(\mathbf{w})\}$, hydrogen is nearly invariant ($|\Delta w_{\text{H}}| \le 0.011$ wt% per factor), whereas **oxygen absorbs nearly all remaining model variance**: switching from EPOC to PREM raises median $w_{\text{O}}$ by **$+1.49$ wt%** (dominant factor), lowering solid hcp-Fe density from $13.6375$ to $13.48\text{ g cm}^{-3}$ raises $w_{\text{O}}$ by $+0.48$ wt% (and lowers $w_{\text{Si}}$ by $-0.42$ wt%), and enabling self-consistent liquidus cooling raises $w_{\text{O}}$ by $+0.31$ wt% and $w_{\text{Si}}$ by $+0.29$ wt%. On PREM with the experimental solid-Fe baseline (`LP-3`), oxygen is strictly positive even prior-free ($w_{\text{O}} \ge 0.34$ wt%).

### 2. Theorem 1 — Exact Affine-Fractional Structure, Rank Collapse ($\kappa = 660.1 \to 7.0$), and Reconciliation of Liu & Jing (2024) with Badro et al. (2014, 2015) and Huang et al. (2026)

Under ideal volume and compliance mixing at fixed $(P, T)$, the outer-core specific volume $v_k(\mathbf{w}) \equiv \rho_k^{-1}$ and inverse squared acoustic impedance $u_k(\mathbf{w}) \equiv (\rho_k V_{P,k})^{-2} = (\rho_k B_k)^{-1}$ are **algebraically affine** in light-element mass fractions $\mathbf{w}$ (verified to $<7\times 10^{-16}$ against `GOAL.f90`'s atomic-fraction formulation), with $V_{P,k}(\mathbf{w})^2 = v_k(\mathbf{w})^2 / u_k(\mathbf{w})$. Consequently, all outer-core and fixed-$D_i$ inner-core density bounds, Fe-liquidus eutectic limits, APT H/Si cones, and linear liquidus temperatures are **exact linear inequalities**, and every upper sound-speed bound $V_{P,k}(\mathbf{w}) \le V_{P,k}^{\max}$ is an **exact convex quadratic inequality** (rank-1 positive-semidefinite Hessian $2\mathbf{a}_k\mathbf{a}_k^\top$).

Singular-value decomposition of the weighted sensitivity matrix (in 1%-ICB-density-deficit units) proves that outer-core seismology alone has effective rank 2 ($\kappa = 660.1$); adding inner-core density raises effective rank to 3 ($\kappa = 266.6$) while leaving two exact near-null modes—Mode 4 ($\text{O} \leftrightarrow \text{H}$, $s_4 = 0.16$) and Mode 5 ($\text{Si} \leftrightarrow \text{S}$, $s_5 = 0.04$). Incorporating depth-correlated FPMD systematic errors ($r_{\text{depth}} = 0.80$), Huang et al. (2026)'s $\text{H/Si} = 1.0 \pm 0.15$, and cosmochemical/core-formation S and C collapses the condition number by **$94\times$ to $\kappa = 7.0$** (full well-conditioned rank 5, $s_5 = 1.15$).

Furthermore, this covariance analysis quantitatively resolves the apparent contradiction between **Liu & Jing (2024)** ($0.47 \pm 0.16$ wt% H, $4.1 \pm 1.4$ wt% Si, $\sim 0$ wt% O, implying molar $\text{H/Si} = 3.11$) and **Badro et al. (2014, 2015) + Huang et al. (2026)** ($\text{O} \sim 2\text{–}3$ wt%, $\text{H/Si} \approx 1.0$). Two specific modeling artifacts drove Liu & Jing (2024) to high H and zero O:
1. Treating the 9 outer-core pressures as independent diagonal errors ($r_{\text{depth}} = 0$) overweights a depth-constant FPMD $V_P$ mean bias by $9\times$ relative to the radial $V_P$ gradient, pushing the fit toward high H despite H worsening the CMB-to-ICB $V_P$ residual slope ($-1.66\%$ at $r=0$). Simply assigning physically realistic depth correlation ($r_{\text{depth}} = 0.80$) to the FPMD systematic variance—while keeping exact marginal variances and **zero H/Si prior**—automatically shifts the prior-invariant PREM seismic+ICB maximum-likelihood estimate to **$0.200\text{–}0.208$ wt% H, $0.94\text{–}1.84$ wt% O, and $4.97\text{–}5.90$ wt% Si ($\text{H/Si} = 0.98\text{–}1.12$)**, independently matching Huang et al. (2026)'s experimental APT ratio ($0.97\text{–}1.09$).
2. Liu & Jing (2024)'s uncorrected PBE solid hcp-Fe baseline ($13.6375\text{ g cm}^{-3}$ at 330 GPa) implies a $\sim 3.3\%$ pure-Fe melting density jump—nearly double the $1.1\text{–}1.7\%$ jump from shock/ab initio benchmarks (Alfè et al. 1999; Badro et al. 2015; Gan et al. 2026, $13.48\text{ g cm}^{-3}$)—artificially suppressing the chemical ICB contrast required from oxygen.

### 3. Theorem 2 — Dual-Certified Incompatibility of Homogeneous Binary Fe–C Inner-Core Nucleation

Wilson et al. (2025) showed that homogeneous nucleation of Earth's inner core in binary Fe–C within the absolute geophysical supercooling ceiling $\delta T_{\max} = 420$ K requires **$x_{\text{C}} \ge 11.07\text{ mol\%}$** (central; $10.0\text{ mol\%}$ at the $1\sigma$ lower edge, and $15.2\text{–}15.6\text{ mol\%}$ for $\delta T \approx 266$ K). We prove via **two independent lines of evidence** that this nucleation channel is incompatible with the canonical 5-element outer core:
- **Proof Line A (Exact LP & Charnes–Cooper Strong-Duality Polytope Theorem — zero $V_P$ or depth-correlation assumptions):** Combining only ICB outer-core density ($\pm 1.16\%$), inner-core density ($\pm 1.16\%$), solid–liquid partitioning, and the Mita et al. (2024) 330 GPa Fe-liquidus eutectic simplex ($\sum w_i / w_i^{\text{eut}} \le 1$, with $w_{\text{C}}^{\text{eut}} = 3.5$ wt%) yields machine-verified Farkas/strong-duality upper bounds on both mass fraction $w_{\text{C}}$ and exact linear-fractional mole fraction $x_{\text{C}}(\mathbf{w})$ (via Charnes–Cooper transformation; all duality gaps $\le 2.2\times 10^{-16}$) proving **$x_{\text{C}}^{\max} < 10.0\text{ mol\%}$ across all 20 tested systematic perturbations**: $4.17\text{–}8.00\text{ mol\%}$ ($1.03\text{–}1.97$ wt% C) on PREM at 6200 K, tightening to **$3.27\text{–}5.62\text{ mol\%}$ ($0.79\text{–}1.39$ wt% C)** at Wilson et al.'s own $T_{\text{ICB}} = 5000$ K, and remaining $\le 9.66\text{ mol\%}$ even under EPOC + Badro15 Fe ($13.42\text{ g cm}^{-3}$), Masters & Gubbins $\Delta\rho_{\text{ICB}} = 0.82\text{ g cm}^{-3}$ ($8.30\text{ mol\%}$), $D_{\text{C}} = 0.50$ ($7.17\text{ mol\%}$), $D_{\text{H}} = 0.70$ ($5.67\text{ mol\%}$, noting that maximizing $x_{\text{C}}$ directly sets $w_{\text{H}} = 0$ because H's low molar mass dilutes $x_{\text{C}}$), an unconditional nonlinear-$D_{\text{H}}(X_{\text{H}}) \in [0.28, 0.70]$ outer envelope on EPOC + Badro15 Fe ($9.66\text{ mol\%}$), Ni $= 10$ wt% ($6.82\text{ mol\%}$), $+15\%$ eutectic inflation ($9.13\text{ mol\%}$), or doubled $\pm 2.16\%$ non-ideal density tolerances ($8.62\text{ mol\%}$). Mapped onto Wilson et al. (2025)'s Table 1 / Fig. 3 CNT curve, these ceilings force $\delta T \ge 465\text{–}672$ K ($596\text{–}672$ K at 5000 K), exceeding $\delta T_{\max} = 420$ K in every case.
- **Proof Line B (Full-Covariance $V_P + \rho$ Profile-Likelihood Audit):** Without enforcing the eutectic limit, realistic depth correlation ($r_{\text{depth}} = 0.80\text{–}0.95$) or inflated FPMD systematics ($\sigma_{V_P}^{\text{sys}} = 1.5\%$) reduce purely seismic rejection of $x_{\text{C}} = 10$ mol% from $6.9\sigma$ ($r=0$) to $1.4\text{–}2.5\sigma$ ($2.7\text{–}3.8\sigma$ at $15.2$ mol%), demonstrating why $V_P$ alone is fragile under correlated systematics. However, enforcing either self-consistent liquidus cooling ($+84.7$ in $\chi^2$, $9.2\sigma$ at $10$ mol%) or the Fe-liquidus eutectic raises rejection to **$\Delta\chi^2 = +59.9\text{ to }+92.2$ ($7.7\text{–}9.6\sigma$) at $10\text{ mol\%}$** and **$>60\sigma$ at $15.2\text{ mol\%}$** even at $r_{\text{depth}} = 1.00$. We also audit a non-canonical 6th-element escape hatch (bulk $\text{Mg} \le 2$ wt% down to the ICB, Liu & Jing 2026): it softens PREM $V_P$ at $x_{\text{C}} = 10$ mol% ($\Delta\chi^2 = +2.1$ with eutectic, $+7.5$ at $11.1$ mol%), yet still fails catastrophically at $15.2$ mol% ($>62\sigma$), fails on EPOC ($3.0\text{–}5.6\sigma$), and requires both un-exsolved bulk Mg at the ICB and $>10\times$ the core-formation C budget. Hence inner-core nucleation requires a mechanism beyond homogeneous crystallization of a canonical binary-like Fe–C melt (e.g., multicomponent synergistic interfacial-energy reduction or heterogeneous nucleation).

---

## Claim

improvement of the published record

Specifically, conditional on the published 2014–2026 ab initio equations of state (Umemoto & Hirose 2020; Liu & Jing 2024, 2026), 330 GPa binary Fe-liquidus eutectic/melting-depression systematics (Mita et al. 2024), CNT nucleation parameters (Wilson et al. 2025), and APT H/Si metal–silicate coupling (Huang et al. 2026), we:
1. Establish **proven mathematical properties** of the ideal-mixing seismic inverse problem (Theorem 1: algebraic affine-fractional identity, convex quadratic upper-$V_P$ feasibility, exact SVD rank collapse from $\kappa = 660.1$ to $7.0$);
2. Prove a **machine-certified polytope incompatibility theorem** (Theorem 2) showing that Wilson et al. (2025)'s homogeneous binary Fe–C inner-core nucleation window ($x_{\text{C}} \ge 10\text{–}11.1\text{ mol\%}$) cannot simultaneously satisfy outer-core density, inner-core density, ICB partitioning, and Fe-liquidus eutectic stability—and quantify exactly how sensitive purely seismic $V_P$ rejection is to correlated FPMD systematics and bulk Mg;
3. Diagnose and quantitatively reconcile the major published discrepancy between Liu & Jing (2024) and Badro et al. (2014, 2015) / Huang et al. (2026);
4. Deliver **rigorously tightened 5-element bulk outer-core bounds** (cutting the 2026 experimental H upper bound by 43% prior-free and ~48% in balanced Bayesian synthesis) while transparently separating conditional model posteriors from the unbiased 21-model structural sensitivity envelope.

We do **not** claim a `full solution`: irreducible geophysical uncertainties in high-pressure experimental liquid $V_P$, multicomponent non-ideal partitioning, and seismic ICB density contrast (PREM vs. EPOC vs. Masters & Gubbins) remain genuinely open and are explicitly quantified below.

---

## Which open part

Physics Commons problem **PC-811 (PC-000811)** asks for bulk mass fractions (with quantitative uncertainty bounds) of H, C, O, Si, and S in Earth's liquid outer core that **jointly** satisfy: (1) outer-core density and sound-speed profiles, (2) solid–liquid chemical partitioning and nucleation supercooling at the ICB, and (3) high-pressure core-formation partitioning.

- **Open parts resolved / quantitatively tightened here:**
  1. **Joint cross-paper integration of 2014–2026 constraints:** The 2024 (Liu & Jing; Mita et al.), 2025 (Wilson et al.; Luo, Zheng & Deng), and 2026 (Huang et al.; Gan et al.; Liu & Jing) papers each constrained different subsets of the 5-element space without inverting them jointly. Coupling them lifts both remaining seismic near-null modes ($\text{O} \leftrightarrow \text{H}$ and $\text{Si} \leftrightarrow \text{S}$), slashes the 2026 H ceiling ($0.36 \to 0.187$ wt% at 90% CI; $0.206$ wt% prior-free), and constrains all five canonical light elements simultaneously with an explicit covariance matrix.
  2. **Resolution of the Liu & Jing (2024) vs. Badro (2014, 2015) / Huang (2026) conflict:** We isolate the exact numerical causes (uncorrelated 9-depth FPMD error weighting and PBE solid hcp-Fe density offset) that produced $\text{H/Si} = 3.11$ and $\text{O} = 0$ in Liu & Jing (2024), showing that physically correlated FPMD errors reconcile all three studies prior-free.
  3. **Quantitative closure of the homogeneous binary Fe–C nucleation channel:** Wilson et al. (2025) left unquantified whether co-varying H, O, Si, and S could restore seismic and thermodynamic consistency at $x_{\text{C}} \ge 10\text{ mol\%}$. Theorem 2 proves via dual-certified linear programming that no canonical 5-element combination satisfies density + ICB partitioning + Fe-liquidus eutectic stability at $x_{\text{C}} \ge 10\text{ mol\%}$.

- **Parts that remain genuinely open (and why our bounds carry explicit structural widths):**
  1. **Seismic reference model and ICB density jump ($\Delta\rho_{\text{ICB}}$):** Our exact $2\times 2\times 2$ factorial demonstrates that PREM vs. EPOC alone shifts median $w_{\text{O}}$ by $+1.49$ wt%, and Masters & Gubbins (2003) $\Delta\rho_{\text{ICB}} = 0.82\text{ g cm}^{-3}$ pushes median $w_{\text{O}}$ to $3.11$ wt%. Resolving $w_{\text{O}}$ to $<0.5$ wt% requires tighter normal-mode and body-wave constraints on outer-core absolute density and $\Delta\rho_{\text{ICB}}$, plus resolution of whether a basal slurry F-layer and radial O gradient exist (Gan et al. 2026).
  2. **Direct experimental $V_P$ of Fe–X liquids above 100 GPa and multicomponent non-ideal mixing:** Static LH-DAC/IXS sound velocities exist only below $\sim 116$ GPa (and indicate steeper $dV_P/dx_{\text{C}}$ than AIMD; Nakajima et al. 2015), while ab initio EOS tables rely on binary ideal mixing with $\sim 0.5\text{–}1\%$ non-ideal/functional systematics.
  3. **Multicomponent ICB partitioning and inner-core nucleation physics:** Coupled $D_i^{\text{s/l}}$ across 5-element Fe–Ni–H–C–O–Si–S melts (beyond binary $D_i$) and ab initio nucleation barrier calculations in multicomponent O–Si–H–S–C alloys (or heterogeneous nucleation pathways) remain open frontiers.
  4. **Volatile loss during APT decompression / wet-accretion ceiling for H:** Huang et al. (2026) note that undetected interstitial H escaping the Fe matrix during decompression could raise H/Si by up to $\sim 2\times$; we therefore explicitly include relaxed $\text{H/Si} \in [0.5, 2.0]$ (`LP-5`, `M2b-P-G`) in our structural union envelope.

---

## Derivation

### 1. Verbatim Thermodynamic & Seismic Forward Model

Let $\mathbf{w} = (w_{\text{H}}, w_{\text{C}}, w_{\text{O}}, w_{\text{Si}}, w_{\text{S}})^\top \in \mathbb{R}_{\ge 0}^5$ denote the light-element mass fractions in the liquid outer core, with solvent mass fraction $w_{\text{Fe}} = 1 - \mathbf{1}^\top \mathbf{w}$ (representing the Fe–5 wt% Ni base metal via the multiplicative Ni corrections $\eta_\rho(\text{Ni}) = 1 + 0.0018\,(w_{\text{Ni}}/5\%)$ and $\eta_V(\text{Ni}) = 1 - 0.0019\,(w_{\text{Ni}}/5\%)$ from Liu & Jing 2024, 2026 `GOAL.f90`). For a 6-component alloy with atomic weights $M_j$ ($j \in \{\text{Fe, H, C, O, Si, S}\}$) and atomic fractions $X_j = (w_j/M_j) / \sum_m (w_m/M_m)$, Liu & Jing (2024, 2026) (`GOAL.f90`, using Umemoto & Hirose 2020 9-pressure tables at $P_k \in \{135, 150, 175, 200, 225, 250, 275, 300, 325\}$ GPa) compute ideal-mixing molar volume, density, adiabatic bulk modulus, and compressional sound speed as:
$$V_{\text{mix},k} = \sum_{j=0}^{5} X_j \frac{M_j}{\rho_{k,j}}, \qquad \rho_{k,\text{id}} = \frac{\sum_{j=0}^5 X_j M_j}{V_{\text{mix},k}}, \qquad B_{k,\text{id}} = \frac{V_{\text{mix},k}}{\sum_{j=0}^5 X_j \frac{M_j}{\rho_{k,j} B_{k,j}}}, \qquad V_{P,k,\text{id}} = \sqrt{\frac{B_{k,\text{id}}}{\rho_{k,\text{id}}}}.$$

**Theorem 1 (Exact Affine-Fractional Structure and Convexity of Upper-$V_P$ Feasibility).** *Dividing numerator and denominator of $\rho_{k,\text{id}}$ and $B_{k,\text{id}}$ by the mean atomic mass $\bar{M} = \sum_{j=0}^5 X_j M_j$ and using $w_j = X_j M_j / \bar{M}$ with $w_0 = 1 - \sum_{i=1}^5 w_i$ yields the exact identities:*
$$v_k(\mathbf{w}) \equiv \frac{1}{\rho_{k,\text{id}}(\mathbf{w})} = v_{k,0} + \mathbf{a}_k^\top \mathbf{w}, \qquad u_k(\mathbf{w}) \equiv \frac{1}{\rho_{k,\text{id}}(\mathbf{w}) B_{k,\text{id}}(\mathbf{w})} = u_{k,0} + \mathbf{b}_k^\top \mathbf{w},$$
*where $v_{k,0} = \rho_{k,0}^{-1}$, $a_{k,i} = \rho_{k,i}^{-1} - \rho_{k,0}^{-1}$, $u_{k,0} = (\rho_{k,0} B_{k,0})^{-1}$, and $b_{k,i} = (\rho_{k,i} B_{k,i})^{-1} - (\rho_{k,0} B_{k,0})^{-1}$. Consequently:*
$$\rho_{k,\text{id}}(\mathbf{w}) = \frac{1}{v_k(\mathbf{w})}, \qquad V_{P,k,\text{id}}(\mathbf{w})^2 = \frac{v_k(\mathbf{w})^2}{u_k(\mathbf{w})}.$$
*Proof:* From $X_j M_j / \bar{M} = w_j$, we have $V_{\text{mix},k}/\bar{M} = \sum_{j=0}^5 w_j / \rho_{k,j} = v_{k,0} + \mathbf{a}_k^\top \mathbf{w} = v_k(\mathbf{w})$, so $\rho_{k,\text{id}} = v_k(\mathbf{w})^{-1}$. Similarly,
$$\frac{1}{\rho_{k,\text{id}} B_{k,\text{id}}} = \frac{V_{\text{mix},k}/\bar{M}}{B_{k,\text{id}}} = \sum_{j=0}^5 \frac{w_j}{\rho_{k,j} B_{k,j}} = u_{k,0} + \mathbf{b}_k^\top \mathbf{w} = u_k(\mathbf{w}),$$
and therefore $V_{P,k,\text{id}}^2 = B_{k,\text{id}} / \rho_{k,\text{id}} = (\rho_{k,\text{id}}^{-1})^2 / (\rho_{k,\text{id}} B_{k,\text{id}})^{-1} = v_k(\mathbf{w})^2 / u_k(\mathbf{w})$. For any upper velocity constraint $V_{P,k,\text{id}}(\mathbf{w}) \le V_{P,k}^{\max}$ on the physical domain $u_k(\mathbf{w}) > 0$, multiplying through gives
$$f_k(\mathbf{w}) \equiv v_k(\mathbf{w})^2 - \bigl(V_{P,k}^{\max}\bigr)^2 u_k(\mathbf{w}) \le 0, \qquad \nabla^2 f_k(\mathbf{w}) = 2\,\mathbf{a}_k \mathbf{a}_k^\top \succeq 0,$$
which is a rank-1 positive-semidefinite convex quadratic inequality in $\mathbf{w}$. Moreover, every two-sided density bound $\rho_k^{\min} \le \eta_k \rho_{k,\text{id}}(\mathbf{w}) \le \rho_k^{\max}$ is an exact pair of linear inequalities $\eta_k/\rho_k^{\max} - v_{k,0} \le \mathbf{a}_k^\top \mathbf{w} \le \eta_k/\rho_k^{\min} - v_{k,0}$. $\square$

### 2. Thermal Adiabat Coupling, ICB Partitioning, and Eutectic Simplex

To evaluate arbitrary ICB temperatures $T_{\text{ICB}}$ (including self-consistent alloy liquidus temperatures), we fit the Mie–Grüneisen Birch–Murnaghan thermal EOS verbatim from the 28 pure-liquid Fe$_{80}$ GGA-corrected FPMD points in Liu & Jing (2026) (`Fe_Mg.xlsx` Sheet 1 `Fe80`, columns G–J, $6000\text{–}7500$ K, $121\text{–}340$ GPa), obtaining $K_0 = 77.61$ GPa, $K_0' = 4.605$, $\rho_0 = 6.287\text{ g cm}^{-3}$, $\gamma_0 = 2.121$, $b = 0.740$ (yielding $\gamma \approx 1.43$ at CMB and $1.23$ at ICB). Along the core adiabat $T(P_k) = T_{\text{ICB}}\,(\rho_k^{\text{obs}} / \rho_{325}^{\text{obs}})^{1.5}$, this yields adiabatic temperature derivatives $\partial \ln \rho / \partial T_{\text{ICB}} = -0.828\%$ (135 GPa) to $-0.667\%$ (325 GPa) per $1000$ K and $\partial \ln V_P / \partial T_{\text{ICB}} = -0.010\%$ to $-0.102\%$ per $1000$ K. Outer-core density and velocity scale relative to the 6200 K `GOAL.f90` reference ($t_\rho^{(0)} = 1 - 0.0025$) as:
$$\rho_k^{\text{mod}}(\mathbf{w}) = \rho_{k,\text{id}}(\mathbf{w})\,\eta_\rho(\text{Ni})\,(1 - 0.0025)\exp\!\left[(T_{\text{ICB}} - 6200)\frac{\partial \ln \rho_k}{\partial T_{\text{ICB}}}\right], \qquad V_{P,k}^{\text{mod}}(\mathbf{w}) = V_{P,k,\text{id}}(\mathbf{w})\,\eta_V(\text{Ni})\exp\!\left[(T_{\text{ICB}} - 6200)\frac{\partial \ln V_{P,k}}{\partial T_{\text{ICB}}}\right].$$

At the ICB (330 GPa), solid inner-core light-element mass fractions are $w_i^{\text{IC}} = D_i^{\text{s/l}} w_i$ with $D_{\text{O}}^{\text{s/l}} = 0$, $D_{\text{Si}}^{\text{s/l}} = 1.0$ (varied $0.8\text{–}1.2$), $D_{\text{S}}^{\text{s/l}} = 0.75$, $D_{\text{C}}^{\text{s/l}} = 0.25$ (Wilson et al. 2025; varied $0\text{–}0.50$), and concentration-dependent $D_{\text{H}}^{\text{s/l}}(X_{\text{H}}) = 0.2823 e^{0.4212 X_{\text{H}}} + 0.001646 e^{10.48 X_{\text{H}}}$ (Liu & Jing 2024 Bragg–Williams fit, also varied up to constant $0.56$ and $0.70$). Solid inner-core density follows exact inverse-volume mixing $\rho_{\text{IC}}^{-1} = \sum_{j} w_j^{\text{IC}} / \rho_{j}^{\text{in}}$ using Liu & Jing (2024) partial densities $\rho^{\text{in}} = [\rho_{\text{Fe}}^{\text{in}}, 1.1310, 4.1466, \infty, 6.4404, 7.5636]\text{ g cm}^{-3}$, where $\rho_{\text{Fe}}^{\text{in}}$ is varied across the full published range: $13.6375\text{ g cm}^{-3}$ (Liu & Jing 2024 PBE), $13.4800\text{ g cm}^{-3}$ (Gan et al. 2026 shock-calibrated liquid $13.33 + 0.15\text{ g cm}^{-3}$), and $13.4200\text{ g cm}^{-3}$ (Badro et al. 2015 $1.7\%$ pure-Fe melting jump).

Because Earth's solid inner core crystallizes an Fe-rich hcp alloy (rather than a light-element compound $\text{Fe}_7\text{C}_3$, $\text{FeH}_x$, $\text{FeO}$, or $\text{Fe}_3\text{S}$), the liquid outer core must lie on the Fe-rich side of the 330 GPa multicomponent eutectic, approximated linearly from Mita et al. (2024) Table 3 by the exact eutectic simplex and alloy liquidus:
$$\sum_{i \in \{\text{H,C,O,Si,S}\}} \frac{w_i\,(\text{wt\%})}{w_i^{\text{eut}}} \le 1, \qquad T_{\text{ICB}}(\mathbf{w}) = T_{m,\text{Fe}} - \sum_i \alpha_i\, w_i\,(\text{wt\%}),$$
with $T_{m,\text{Fe}} = 6230 \pm 200$ K, $\mathbf{w}^{\text{eut}} = (1.071, 3.5, 18.4, 8.0, 7.7)$ wt%, and $\boldsymbol{\alpha} = (1440, 720, 130, 0, 290)\text{ K/wt\%}$ (validated to $\pm 10\%$ against ternary high-pressure melting experiments by Mita et al. 2024).

### 3. Depth-Correlated FPMD Covariance and SVD Rank Lifting

Liu & Jing (2024) assign total relative $1\sigma$ uncertainties $\sigma_\rho = 0.0058 \approx \sqrt{0.005^2 + 0.003^2}$ and $\sigma_{V_P} = 0.0082 \approx \sqrt{0.002^2 + 0.008^2}$ at each of the 9 outer-core pressures, where the seismic errors ($\sigma_{\rho}^{\text{seis}} = 0.5\%$, $\sigma_{V_P}^{\text{seis}} = 0.2\%$) and ab initio systematic EOS errors ($\sigma_{\rho}^{\text{sys}} = 0.3\%$, $\sigma_{V_P}^{\text{sys}} = 0.8\%$) are summed in quadrature on a purely diagonal $19\times 19$ covariance matrix. However, DFT functional, anharmonic, and non-ideal-mixing errors in FPMD $V_P(P)$ and $\rho(P)$ are strongly correlated across adjacent pressures along the outer-core adiabat. Decomposing the $19\times 19$ relative-residual covariance $\mathbf{\Sigma}(r_{\text{depth}})$ into uncorrelated seismic plus depth-correlated FPMD blocks while preserving the **exact marginal variances** at every depth:
$$\Sigma_{ij}^{(\rho)} = (\sigma_\rho^{\text{seis}})^2 \delta_{ij} + (\sigma_\rho^{\text{sys}})^2 \bigl[\delta_{ij} + r_{\text{depth}}(1 - \delta_{ij})\bigr], \qquad \Sigma_{ij}^{(V_P)} = (\sigma_{V_P}^{\text{seis}})^2 \delta_{ij} + (\sigma_{V_P}^{\text{sys}})^2 \bigl[\delta_{ij} + r_{\text{depth}}(1 - \delta_{ij})\bigr],$$
with $\Sigma_{18,18} = (\sigma_\rho^{\text{seis}})^2 + (\sigma_\rho^{\text{sys}})^2$, separates the depth-mean $V_P$ variance $\bigl[(\sigma_{V_P}^{\text{seis}})^2 + (1 + 8 r_{\text{depth}})(\sigma_{V_P}^{\text{sys}})^2\bigr]/9$ from the radial-slope variance proportional to $(\sigma_{V_P}^{\text{seis}})^2 + (1 - r_{\text{depth}})(\sigma_{V_P}^{\text{sys}})^2$.

At $r_{\text{depth}} = 0$, the depth-mean $V_P$ bias is artificially penalized $9\times$ too strongly, driving the prior-invariant PREM MLE to $w_{\text{H}} = 0.478$ wt%, $w_{\text{Si}} = 4.29$ wt%, $w_{\text{O}} = 0$ ($\text{H/Si} = 3.11$), even though this produces a steep negative CMB-to-ICB $V_P$ residual slope of $-1.66\%$ ($+1.92\%$ at 135 GPa to $+0.26\%$ at 325 GPa). At physically realistic $r_{\text{depth}} = 0.80$, the radial $V_P$ gradient dominates over the systematic mean offset, automatically shifting the **prior-invariant** MLE (with zero Huang 2026 prior!) to $w_{\text{H}} = 0.208$ wt%, $w_{\text{O}} = 0.94$ wt%, $w_{\text{Si}} = 5.90$ wt% ($\text{H/Si} = 0.98$, slope $-1.35\%$) for LJ24 Fe, and $w_{\text{H}} = 0.200$ wt%, $w_{\text{O}} = 1.84$ wt%, $w_{\text{Si}} = 4.97$ wt% ($\text{H/Si} = 1.12$, slope $-1.49\%$) for Gan26 Fe.

Scaling the Jacobian $\mathbf{J}$ to 1%-ICB-density-deficit units $\Delta\mathbf{w}_{1\%} = (0.108, 0.722, 0.944, 1.039, 1.492)$ wt% gives the exact SVD progression:

| Constraint Stage | Singular Values $\mathbf{s}$ | Condition Number $\kappa$ | Effective Rank & Null Structure |
|---|---|---:|---|
| 1. Outer core only ($18\times 5$, diag) | $[11.57, 1.00, 0.16, 0.13, 0.02]$ | 660.1 | Rank 2 (total density deficit + $V_P$ level) |
| 2. + Inner-core density ($19\times 5$, diag) | $[11.75, 1.45, 1.00, 0.16, 0.04]$ | 266.6 | Rank 3; Mode 4 ($s=0.16$): $\text{O}\leftrightarrow\text{H}$ $[+0.663, +0.324, -0.606, -0.113, -0.275]$; Mode 5 ($s=0.04$): $\text{Si}\leftrightarrow\text{S}$ $[+0.036, -0.002, -0.199, -0.603, +0.771]$ |
| 3. + Depth correlation $r_{\text{depth}}=0.80$ ($19\times 5$) | $[7.18, 1.43, 0.59, 0.16, 0.08]$ | 90.0 | Removes $9\times$ mean-offset over-weighting |
| 4. + Huang 2026 APT $\text{H/Si} = 1.0 \pm 0.15$ ($20\times 5$) | $[7.49, 5.22, 1.25, 0.44, 0.10]$ | 77.8 | Lifts Mode 4 ($\text{O}\leftrightarrow\text{H}$): $s_4 = 0.16 \to 0.44$ |
| 5. + Cosmo S ($1.7\pm 0.3\%$) & C ($0.2\pm 0.2\%$) ($22\times 5$) | $[8.02, 5.53, 4.33, 2.82, 1.15]$ | **7.0** | Full well-conditioned rank 5 ($94\times$ reduction in $\kappa$) |

### 4. Dual-Certified LP & Charnes–Cooper Proof of Theorem 2 (Homogeneous Binary Fe–C Nucleation No-Go)

By Theorem 1, fixing constant $D_i^{\text{s/l}}$ (or bracketing any nonlinear concentration-dependent $D_{\text{H}}(X_{\text{H}}) \in [D_{\text{H}}^{\min}, D_{\text{H}}^{\max}]$ via its strict linear outer envelope $a_{\text{IC,H}}(D_{\text{H}}^{\min})$ on the upper $\rho_{\text{IC}}^{-1}$ bound and $a_{\text{IC,H}}(D_{\text{H}}^{\max})$ on the lower $\rho_{\text{IC}}^{-1}$ bound) and bounding outer-core and inner-core density within $\pm \tau$ (standard $2\sigma$: $\tau = 1.16\%$) together with the Fe-liquidus eutectic simplex defines a closed convex polytope $\mathcal{P} = \{\mathbf{w} \ge \mathbf{0} : \mathbf{A}\mathbf{w} \le \mathbf{b}\}$. Maximizing mass fraction $w_{\text{C}}$ is the primal LP $\max_{\mathbf{w} \in \mathcal{P}} \mathbf{e}_{\text{C}}^\top \mathbf{w}$, with Farkas/strong-duality certificate $\mathbf{y} \ge \mathbf{0}$, $\mathbf{A}^\top \mathbf{y} - \mathbf{e}_{\text{C}} \ge \mathbf{0}$ proving $w_{\text{C}} \le \mathbf{b}^\top \mathbf{y}$. Because Wilson et al. (2025)'s nucleation threshold is stated in **mole fraction** $x_{\text{C}}(\mathbf{w}) = (w_{\text{C}}/M_{\text{C}}) / (M_{\text{Fe}}^{-1} + \mathbf{d}^\top \mathbf{w})$ (where $d_i = M_i^{-1} - M_{\text{Fe}}^{-1}$), and light-molar-mass H can make $\arg\max x_{\text{C}}$ distinct from $\arg\max w_{\text{C}}$ (as occurs at $D_{\text{H}} = 0.70$), we directly maximize the exact linear-fractional function $x_{\text{C}}(\mathbf{w})$ via the **Charnes–Cooper (1962) transformation** $t = (M_{\text{Fe}}^{-1} + \mathbf{d}^\top \mathbf{w})^{-1} > 0$, $\mathbf{z} = t\mathbf{w} \ge \mathbf{0}$:
$$\max_{\mathbf{w} \in \mathcal{P}} \; x_{\text{C}}(\mathbf{w}) \;=\; -\min_{\mathbf{z} \ge \mathbf{0},\, t \ge 0} \;\left(-\frac{z_{\text{C}}}{M_{\text{C}}}\right) \quad \text{s.t. } \mathbf{A}\mathbf{z} - \mathbf{b}t \le \mathbf{0}, \quad \mathbf{d}^\top \mathbf{z} + \frac{t}{M_{\text{Fe}}} = 1.$$
Any dual pair $(\mathbf{y}_{\text{cc}} \ge \mathbf{0}, \lambda_{\text{cc}})$ satisfying $[\mathbf{A},\, -\mathbf{b}]^\top \mathbf{y}_{\text{cc}} - [\mathbf{d}^\top, M_{\text{Fe}}^{-1}]^\top \lambda_{\text{cc}} - M_{\text{C}}^{-1}\mathbf{e}_{\text{C}} \ge \mathbf{0}$ rigorously certifies $x_{\text{C}}(\mathbf{w}) \le -\lambda_{\text{cc}}$ for **every** $\mathbf{w} \in \mathcal{P}$ (strong-duality gaps $\le 2.2\times 10^{-16}$ across all 20 cases).

Physical mechanism of the certificate: because binary Fe–C eutectic is only $w_{\text{C}}^{\text{eut}} = 3.5$ wt%, carbon alone at 100% eutectic creates at most $3.5 / 0.722 \approx 4.8\%$ ICB density deficit—well short of the observed $7.6\text{–}8.0\%$ PREM liquid deficit! Filling the remaining density deficit requires additional light elements (H, O, Si, or S), which consume budget in the eutectic simplex $\sum w_i / w_i^{\text{eut}} \le 1$, and satisfying the solid inner-core density requires a large compatible light-element component (Si or S, since $D_{\text{O}} = 0$ and $D_{\text{C}} = 0\text{–}0.25$), which consumes an additional $35\text{–}60\%$ of the eutectic simplex! Furthermore, the exact Charnes–Cooper maximizer sets $w_{\text{H}} = 0$ in every case (because adding H inflates total moles $S(\mathbf{w})$ by $55\times$ per wt%, diluting $x_{\text{C}}$), so nonlinear $D_{\text{H}}(X_{\text{H}}) \in [0.28, 0.70]$ leaves the exact mole-fraction ceiling strictly unchanged ($\le 9.66\text{ mol\%}$).

Mapping the resulting certified ceiling $x_{\text{C}}^{\max}$ onto Wilson et al. (2025)'s Classical Nucleation Theory (CNT) curve—reproduced verbatim from Table 1 via $\tau_w = \tau_0 \exp\!\left[\frac{16\pi \gamma^3}{3 k_B (T_m - \delta T) g_{sl}^2}\right]$, $g_{sl} = h_f \frac{\delta T}{T_m}(1 - h_c \delta T)$ at $\tau_w = 3.1\times 10^{34}\text{ s m}^3$, with Fig. 3 linear regression $\delta T(x_{\text{C}}) = 777.9 - 3235.2\,x_{\text{C}}$—gives $\delta T_{\min} \ge 465\text{–}672$ K across all 20 LP configurations, exceeding the absolute geophysical limit $\delta T_{\max} = 420$ K everywhere.

### 5. Bayesian Joint Inversion & Hierarchical Sensitivity Architecture

For the joint Bayesian posteriors, we sample the exact posterior $p(\mathbf{w} \mid \mathbf{d}) \propto \exp\bigl[-\tfrac{1}{2}\mathbf{r}(\mathbf{w})^\top \mathbf{\Sigma}^{-1} \mathbf{r}(\mathbf{w})\bigr]\,\pi(\mathbf{w})$ on the Fe-liquidus eutectic simplex $\sum w_i / w_i^{\text{eut}} \le 1$, $w_i \ge 0$, $T_{\text{ICB}}(\mathbf{w}) > 3500$ K via an affine-invariant ensemble MCMC sampler (Goodman–Weare stretch move, 40 walkers $\times$ 3200 steps, 800 burn-in, 96,000 retained samples per model; Gelman–Rubin $\hat{R}$ verified across 4 independent walker sub-ensembles). We construct a nested constraint hierarchy:
- **`M0` (Seismic + ICB + Eutectic only):** Flat prior on the eutectic simplex (`M0-diag` at $r=0$, `M0-corr` at $r=0.80$).
- **`M1` (+ Cosmochemical S & Core-formation C):** Adds Hirose et al. (2021) / Fischer et al. (2020) / Dreibus & Palme (1996) priors $w_{\text{S}} \sim \mathcal{N}(1.7, 0.3^2)$ wt% ($\le 2.4$ wt%) and $w_{\text{C}} \sim \mathcal{N}(0.2, 0.2^2)$ wt% ($\le 1.2$ wt%).
- **`M2a` (+ Huang et al. 2026 APT coupling):** Adds molar $\text{H/Si} \sim \mathcal{N}(1.0, 0.15^2)$ truncated to $[0.5, 1.5]$ (capturing both chamber-residual-corrected $0.97$ and uncorrected $1.09$ with generous experimental margin) and $w_{\text{Si}} \ge 0.5$ wt%.
- **`M3` (+ Self-consistent liquidus $T_{\text{ICB}}(\mathbf{w})$):** Couples `M2a` to the Mie–Grüneisen adiabatic density and velocity scaling along $T_{\text{ICB}}(\mathbf{w}) = T_{m,\text{Fe}} - \sum \alpha_i w_i$.
- **Primary Balanced $2\times 2\times 2$ Synthesis (8 models):** Exact orthogonal factorial combining `M2a` and `M3` across $\{\text{PREM}, \text{EPOC}\} \times \{\text{LJ24 Fe } 13.6375, \text{Gan26 Fe } 13.48\}$.
- **13 Perturbation Models (`M2b`, `S1–S12`):** Testing relaxed APT $\text{H/Si} \in [0.5, 2.0]$ with $w_{\text{H}} \le 0.61$ wt% (Tagawa et al. 2021 / Huang 2026 decompression caveat), diagonal $r=0$, flat atomic-fraction prior (exact Jacobian $|\partial\mathbf{X}/\partial\mathbf{w}| \propto (\sum w_j/M_j)^{-6}$), Ni $= 10$ wt%, $D_{\text{H}} = 0.56$ (Yuan & Steinle-Neumann 2023) and $0.70$ (Hirose et al. 2021), $D_{\text{Si}} = 0.80$ and $1.20$, Masters & Gubbins (2003) $\rho_{\text{IC}} = 12.95\text{ g cm}^{-3}$ ($\Delta\rho_{\text{ICB}} = 0.82\text{ g cm}^{-3}$), non-ideal $\Delta V_P = -0.5\%$ and $\Delta\rho = +0.5\%$, and $T_{m,\text{Fe}} = 6230 \pm 200$ K. Because `M2b` and `S1–S12` perturb PREM rather than EPOC symmetrically, we report the **unbiased strict union envelope** $[\min_m q_{05}^{(m)}, \max_m q_{95}^{(m)}]$ across all 21 models rather than a weighted mixture.

---

## Verification

All numerical claims, benchmarks, theorems, dual certificates, profile likelihoods, SVD singular values, and MCMC posteriors are independently reproduced from embedded verbatim data tables by `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; zero external file dependencies; total runtime **30.2 s**; exit code **0**).

### 1. Verbatim Benchmark Reproductions (`verify.py` Section 1)
- **Liu & Jing (2024) Bragg–Williams $D_{\text{H}}^{\text{s/l}}$ (330 GPa, 6200 K):** $0.2860$ at $0.01$ wt% H (pub. $\sim 0.29$), $0.3235$ at $0.47$ wt% H, $0.3841$ at $0.92$ wt% H (pub. $0.38 \pm 0.01$), $0.4475$ at $1.20$ wt% H (pub. $\sim 0.46$), matching `GOAL.f90`'s exponential fit within $<0.002$ everywhere.
- **Liu & Jing (2024) PREM `(Fe,Ni)-Si-H` inversion:** Exact MLE gives $4.29$ wt% Si, $0.478$ wt% H, inner-core H $= 0.154$ wt%, and minimum $\Delta_{17} = 0.8238$ (matching published $\Delta_{\min} = 0.82$ and MCMC means $4.1 \pm 1.4$ wt% Si, $0.47 \pm 0.16$ wt% H, IC H $= 0.15 \pm 0.05$ wt%; implied molar $\text{H/Si} = 3.11$).
- **Wilson et al. (2025) Table 1 CNT supercooling ($\tau_w = 3.1\times 10^{34}\text{ s m}^3$):** $\delta T = 626.8$ K ($x_{\text{C}} = 0.03$), $581.0^{+108}_{-77}$ K ($x_{\text{C}} = 0.05$; pub. $580^{+97}_{-71}$ K), $481.9^{+100}_{-70}$ K ($x_{\text{C}} = 0.10$; pub. $481^{+95}_{-67}$ K); Fig. 3 OLS fit $\delta T = 777.9 - 3235.2\,x_{\text{C}}$ gives $419.7$ K at $11.07\text{ mol\%}$ (pub. $420$ K) and $273.2$ K at $15.6\text{ mol\%}$ (pub. $266$ K).
- **Huang et al. (2026) H bounds:** Molar $\text{H/Si} = 1.0$ on $2\text{–}10$ wt% Si reproduces $0.072\text{–}0.359$ wt% H ($8.8\text{–}44.1$ oceans; pub. $0.07\text{–}0.36$ wt%, $9\text{–}45$ oceans).
- **Theorem 1 algebraic identity & prior Jacobian:** Verified over 1,000 random 5-element compositions against `GOAL.f90` atomic-fraction equations with max relative error $6.69\times 10^{-16}$ in $\rho$ and $5.82\times 10^{-16}$ in $V_P$, plus eigenvalue verification $\lambda_{\min}(2\mathbf{a}_k\mathbf{a}_k^\top) \ge 0$ at all 9 pressures. The 5-simplex atomic-fraction prior Jacobian $|\det(\partial\mathbf{X}/\partial\mathbf{w})| = \bigl(\prod_{j=0}^5 M_j^{-1}\bigr)(\sum_{j=0}^5 w_j/M_j)^{-6}$ (exact by the matrix determinant lemma) is numerically verified against finite differences across 100 random alloys to max relative error $4.90\times 10^{-10}$.

### 2. Theorem 2 Verification Tables (`verify.py` Section 3)

**Table V1 — Exact LP & Charnes–Cooper Dual-Certified Carbon Ceilings (Zero $V_P$ Constraint; All Strong-Duality Gaps $\le 2.2\times 10^{-16}$):**

| # | Configuration | Max $w_{\text{C}}$ (wt%) | Exact Max $x_{\text{C}}$ (mol%) | Min CNT $\delta T$ (K) | Margin Above $\delta T_{\max} = 420$ K |
|---|---|---:|---:|---:|---:|
| 1 | PREM (ICB-only), LJ24 Fe 13.638, $D_{\text{C}}=0$, $T=6200$ K | 1.12 | 4.69 | 626 | $+206$ K |
| 2 | PREM (ICB-only), LJ24 Fe 13.638, $D_{\text{C}}=0.25$, $T=6200$ K | 1.37 | 5.67 | 594 | $+174$ K |
| 3 | PREM (9-press.), LJ24 Fe 13.638, $D_{\text{C}}=0.25$, $T=6200$ K | 1.03 | 4.17 | 643 | $+223$ K |
| 4 | PREM (ICB-only), LJ24 Fe 13.638, $D_{\text{C}}=0.25$, **$T=5000$ K** | 0.79 | 3.27 | 672 | $+252$ K |
| 5 | PREM (ICB-only), Gan26 Fe 13.48, $D_{\text{C}}=0.25$, $T=6200$ K | 1.80 | 7.35 | 540 | $+120$ K |
| 6 | PREM (9-press.), Gan26 Fe 13.48, $D_{\text{C}}=0.25$, $T=6200$ K | 1.42 | 5.68 | 594 | $+174$ K |
| 7 | PREM (ICB-only), Gan26 Fe 13.48, $D_{\text{C}}=0.25$, **$T=5000$ K** | 1.22 | 4.96 | 617 | $+197$ K |
| 8 | PREM (ICB-only), Badro15 Fe 13.42, $D_{\text{C}}=0.25$, $T=6200$ K | 1.97 | 8.00 | 519 | $+99$ K |
| 9 | PREM (ICB-only), Badro15 Fe 13.42, $D_{\text{C}}=0.25$, **$T=5000$ K** | 1.39 | 5.62 | 596 | $+176$ K |
| 10 | PREM (ICB-only), LJ24 Fe, $D_{\text{C}}=0.50$ (max Wilson), $T=6200$ K | 1.75 | 7.17 | 546 | $+126$ K |
| 11 | PREM (ICB-only), LJ24 Fe, $D_{\text{H}}=0.70$ (Hirose21), $T=6200$ K | 1.51 | 5.67 | 594 | $+174$ K |
| 12 | PREM + Masters & Gubbins $\rho_{\text{IC}}=12.95$ ($\Delta\rho=0.82$), tol $1.5\%$ | 2.05 | 8.30 | 509 | $+89$ K |
| 13 | EPOC (ICB-only), LJ24 Fe 13.638, $D_{\text{C}}=0.25$, $T=6200$ K | 1.63 | 6.86 | 556 | $+136$ K |
| 14 | EPOC (ICB-only), Gan26 Fe 13.48, $D_{\text{C}}=0.25$, $T=6200$ K | 2.16 | 9.01 | 486 | $+66$ K |
| 15 | EPOC (ICB-only), Badro15 Fe 13.42, $D_{\text{C}}=0.25$, $T=6200$ K | 2.33 | 9.66 | 465 | $+45$ K |
| 16 | PREM + Cosmo $\text{S}\ge 1.4$ wt%, Gan26 Fe 13.48, $T=6200$ K | 1.36 | 5.60 | 597 | $+177$ K |
| 17 | PREM + $+15\%$ eutectic margin ($\sum w_i/w_i^{\text{eut}} \le 1.15$), LJ24 Fe | 2.22 | 9.13 | 482 | $+62$ K |
| 18 | PREM + Ni $= 10$ wt%, Gan26 Fe 13.48, $T=6200$ K | 1.67 | 6.82 | 557 | $+137$ K |
| 19 | PREM + doubled $\pm 2.16\%$ non-ideal/EOS $\rho$ tolerance, LJ24 Fe | 2.07 | 8.62 | 499 | $+79$ K |
| 20 | EPOC + Badro15 Fe + nonlinear $D_{\text{H}}(X_{\text{H}}) \in [0.28, 0.70]$ envelope | 2.38 | 9.66 | 465 | $+45$ K |

**Table V2 — Full-Covariance Profile-Likelihood Audit ($\Delta\chi^2$ relative to $x_{\text{C}} = 0$):**

| Case | $\chi^2(0)$ | $x_{\text{C}} = 10.0\text{ mol\%}$ | $x_{\text{C}} = 11.07\text{ mol\%}$ | $x_{\text{C}} = 15.2\text{ mol\%}$ |
|---|---:|---:|---:|---:|
| Verbatim LJ24 diag (PREM, $r=0$, no eut) | 13.85 | $+47.68\;(6.9\sigma)$ | $+54.97\;(7.4\sigma)$ | $+86.44\;(9.3\sigma)$ |
| Depth-corr $r=0.80$ (PREM, no eut) | 12.09 | $+6.27\;(2.5\sigma)$ | $+7.66\;(2.8\sigma)$ | $+14.52\;(3.8\sigma)$ |
| Depth-corr $r=0.95$ (PREM, no eut) | 21.43 | $+2.06\;(1.4\sigma)$ | $+2.94\;(1.7\sigma)$ | $+8.95\;(3.0\sigma)$ |
| Inflated FPMD sys ($\sigma_{V_P}=1.5\%, \sigma_\rho=0.8\%, r=0.80$) | 4.28 | $+3.26\;(1.8\sigma)$ | $+3.96\;(2.0\sigma)$ | $+7.24\;(2.7\sigma)$ |
| Badro-style 2-pt (CMB+ICB+IC, $r=0$, no eut) | 5.39 | $+11.84\;(3.4\sigma)$ | $+13.66\;(3.7\sigma)$ | $+21.62\;(4.6\sigma)$ |
| PREM Ni $= 10\%$ + non-ideal $\Delta V_P = -1.0\%$ + $D_{\text{C}}=0.50$ ($r=0.80$) | 9.20 | $+3.66\;(1.9\sigma)$ | $+4.48\;(2.1\sigma)$ | $+8.71\;(3.0\sigma)$ |
| PREM self-consistent liquidus $T_{\text{ICB}}(\mathbf{w})$ ($r=0$, no eut) | 18.80 | **$+84.69\;(9.2\sigma)$** | **$+97.50\;(9.9\sigma)$** | **$+155.02\;(12.5\sigma)$** |
| **PREM + Fe-liquidus eutectic $\le 1$ ($r=0.80$)** | 12.09 | **$+88.05\;(9.4\sigma)$** | **$+112.85\;(10.6\sigma)$** | **$+3906.50\;(62.5\sigma)$** |
| **PREM + Fe-liquidus eutectic $\le 1$ ($r=1.00$)** | 32.47 | **$+92.20\;(9.6\sigma)$** | **$+116.93\;(10.8\sigma)$** | **$+3883.05\;(62.3\sigma)$** |
| **PREM + eut $\le 1$ + Gan26 Fe $13.48$ ($r=0.80$)** | 14.10 | **$+59.86\;(7.7\sigma)$** | **$+80.09\;(8.9\sigma)$** | **$+3875.96\;(62.3\sigma)$** |
| **EPOC + Fe-liquidus eutectic $\le 1$ ($r=0.80$)** | 27.60 | **$+62.90\;(7.9\sigma)$** | **$+83.19\;(9.1\sigma)$** | **$+3832.24\;(61.9\sigma)$** |
| Non-canonical 6th elem Mg $\le 2\%$ (PREM, $r=0$, no eut) | 1.00 | $+1.21\;(1.1\sigma)$ | $+2.74\;(1.7\sigma)$ | $+13.90\;(3.7\sigma)$ |
| Non-canonical 6th elem Mg $\le 2\%$ (EPOC, $r=0$, no eut) | 4.27 | $+9.28\;(3.0\sigma)$ | $+12.68\;(3.6\sigma)$ | $+31.43\;(5.6\sigma)$ |
| Non-canonical 6th elem Mg $\le 2\%$ + eut $\le 1$ (PREM, $r=0.80$) | 2.96 | $+2.14\;(1.5\sigma)$ | $+7.49\;(2.7\sigma)$ | **$+3915.63\;(62.6\sigma)$** |

### 3. MCMC Suite Convergence, Factorial Main Effects, Posterior Correlations, and Verbatim `verify.py` Summary (`verify.py` Section 4)
- All 6 prior-free LP regimes (`LP-0` through `LP-5`) pass exact primal and strong-duality checks with max duality gap $\le 3.2\times 10^{-17}$.
- All 24 MCMC models (`M0-diag`, `M0-corr`, `M1-corr`, the 8 primary $2\times 2\times 2$ models `M2a-*` / `M3-*`, `M2b-P-G`, and `S1–S12`) converge tightly with **$\hat{R}_{\max} \le 1.011$** (all 21 structural models have $\hat{R}_{\max} \le 1.007$; all 8 primary models have $\hat{R}_{\max} \le 1.004$).
- **Exact $2\times 2\times 2$ Factorial Main Effects on Posterior Medians (wt%):**
  - `PREM − EPOC` (seismic model): $\Delta\text{H} = -0.009$, $\Delta\text{C} = -0.03$, **$\Delta\text{O} = +1.49$**, $\Delta\text{Si} = -0.28$, $\Delta\text{S} = -0.11$.
  - `Gan26 − LJ24` (solid hcp-Fe density $13.48$ vs $13.6375$): $\Delta\text{H} = -0.011$, $\Delta\text{C} = +0.04$, **$\Delta\text{O} = +0.48$**, **$\Delta\text{Si} = -0.42$**, $\Delta\text{S} = +0.11$.
  - `Self-T − Fixed6200` (liquidus EOS coupling): $\Delta\text{H} = +0.007$, $\Delta\text{C} = -0.06$, $\Delta\text{O} = +0.31$, $\Delta\text{Si} = +0.29$, $\Delta\text{S} = -0.21$.
- **Residual posterior correlations (`M2a-P-G`, PREM, $r=0.80$, Gan26 Fe):** $\text{Corr}(\text{O, Si}) = -0.686$, $\text{Corr}(\text{H, O}) = -0.606$, $\text{Corr}(\text{Si, S}) = -0.492$, $\text{Corr}(\text{H, Si}) = +0.461$ (driven by APT coupling), $\text{Corr}(\text{C, Si}) = -0.376$.

Concise verbatim stdout summary from `python3 verify.py` (run cleanly from `/tmp`, exit code 0, zero warnings):
```text
[1E] Pure liquid Fe80 Mie-Gruneisen EOS (Liu & Jing 2026 Fe_Mg.xlsx Sheet 1):
  K0=77.61 GPa, K0'=4.605, rho0=6.287 g/cm^3, gamma0=2.121, b=0.740
[2A] max |rel_err(rho)| = 6.69e-16, max |rel_err(Vp)| = 5.82e-16
  Atomic-fraction Jacobian |det(dX/dw)| = prod(M_j^-1)*(sum w_j/M_j)^-6: max |rel_err| = 4.90e-10
[3A] 20. EPOC + Badro15 Fe + nonlinear D_H(X_H) in [0.28, 0.70] | max w_C=2.38% | exact max x_C=9.66 mol% -> dT>=  465 K | gap=0.0e+00
[4C] Primary 8-Model Equal-Weight Mixture ({PREM,EPOC} x {LJ24,Gan26 Fe} x {fixed6200,self-T}):
    H : 0.146  90% CI [0.107, 0.187]  95% CI [0.100, 0.195] wt%  (18.0 [13.1-23.0] oceans)
    C : 0.10  90% CI [0.01, 0.33]  95% CI [0.00, 0.39] wt%
    O : 1.39  90% CI [0.14, 3.03]  95% CI [0.07, 3.28] wt%
    Si: 4.29  90% CI [3.45, 5.04]  95% CI [3.29, 5.16] wt%
    S : 1.45  90% CI [0.93, 1.96]  95% CI [0.83, 2.05] wt%
    Liquidus T_ICB = 5329 [5083-5545] K | T_CMB = 3920 [3742-4075] K
ALL ASSERTIONS AND DUAL CERTIFICATES PASSED. Elapsed: 30.2 s
```

---

## Sources

Only sources directly downloaded, opened, and read from open-access archives are cited:

1. **Badro, J., Côté, A. S. & Brodholt, J. P. (2014).** *A seismologically consistent compositional model of Earth's core.* Proc. Natl. Acad. Sci. USA 111(21), 7542–7545. DOI: `10.1073/pnas.1316708111` · [PMC4040578](https://pmc.ncbi.nlm.nih.gov/articles/PMC4040578/)
2. **Badro, J., Brodholt, J. P., Piet, H., Siebert, J. & Ryerson, F. J. (2015).** *Core formation and core composition from coupled geochemical and geophysical constraints.* Proc. Natl. Acad. Sci. USA 112(40), 12310–12314. DOI: `10.1073/pnas.1505672112` · [PMC4603515](https://pmc.ncbi.nlm.nih.gov/articles/PMC4603515/)
3. **Nakajima, Y., Imada, S., Hirose, K. et al. (2015).** *Carbon-depleted outer core revealed by sound velocity measurements of liquid iron-carbon alloy.* Nat. Commun. 6, 8942. DOI: `10.1038/ncomms9942` · [PMC4673837](https://pmc.ncbi.nlm.nih.gov/articles/PMC4673837/)
4. **Zhang, Y., Sekine, T., He, H. et al. (2016).** *Experimental constraints on light elements in the Earth's outer core.* Sci. Rep. 6, 22473. DOI: `10.1038/srep22473` · [PMC4773879](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773879/)
5. **Irving, J. C. E., Cottaar, S. & Lekić, V. (2018).** *Seismically determined elastic parameters for Earth's outer core (EPOC).* Sci. Adv. 4(6), eaar2538. DOI: `10.1126/sciadv.aar2538` · [PMC6021139](https://pmc.ncbi.nlm.nih.gov/articles/PMC6021139/)
6. **Hirose, K., Wood, B. & Vočadlo, L. (2021).** *Light elements in the Earth's core.* Nat. Rev. Earth Environ. 2, 645–658. DOI: `10.1038/s43017-021-00203-6` · Accepted manuscript: [UCL Discovery 10134605](https://discovery.ucl.ac.uk/id/eprint/10134605/1/Vocadlo_Hirose%20NatureReviews%20final%20ms.pdf)
7. **Tagawa, S., Sakamoto, N., Hirose, K. et al. (2021).** *Experimental evidence for hydrogen incorporation into Earth's core.* Nat. Commun. 12, 2588. DOI: `10.1038/s41467-021-22035-0` · [PMC8113257](https://pmc.ncbi.nlm.nih.gov/articles/PMC8113257/)
8. **Liu, T. & Jing, Z. (2024).** *Hydrogen and silicon are the preferred light elements in Earth's core.* Commun. Earth Environ. 5, 282. DOI: `10.1038/s43247-024-01450-3` · Preprint (*Earth's core composition constrained by H partitioning at the inner core boundary*) & SI Tables S1–S2: [Research Square 10.21203/rs.3.rs-3974305/v1](https://www.researchsquare.com/article/rs-3974305/v1)
9. **Mita, S., Tagawa, S., Hirose, K. & Ikuta, N. (2024).** *Fe-FeH Eutectic Melting Curve and the Estimates of Earth's Core Temperature and Composition.* [arXiv:2405.09890](https://arxiv.org/abs/2405.09890) · Table 3 dataset: [Zenodo 10.5281/zenodo.10947298](https://doi.org/10.5281/zenodo.10947298)
10. **Wilson, A. J., Davies, C. J., Walker, A. M. & Alfè, D. (2025).** *Constraining Earth's core composition from inner core nucleation.* Nat. Commun. 16, 7685. DOI: `10.1038/s41467-025-62841-4` · [PMC12411617](https://pmc.ncbi.nlm.nih.gov/articles/PMC12411617/) · Author Correction: DOI `10.1038/s41467-025-66094-z` ([PMC12644654](https://pmc.ncbi.nlm.nih.gov/articles/PMC12644654/)) · Dataset: [Zenodo 10.5281/zenodo.15310896](https://doi.org/10.5281/zenodo.15310896)
11. **Luo, H., Zheng, D. & Deng, J. (2025).** *Earth's core-mantle differentiation shaped by water.* Sci. Adv. 11, eadu2952. DOI: `10.1126/sciadv.adu2952` · [PMC13175222](https://pmc.ncbi.nlm.nih.gov/articles/PMC13175222/)
12. **Huang, D., Murakami, M., Gerstl, S. & Liebske, C. (2026).** *Experimental quantification of hydrogen content in the Earth's core.* Nat. Commun. 17. DOI: `10.1038/s41467-026-68821-6` · [PMC12890951](https://pmc.ncbi.nlm.nih.gov/articles/PMC12890951/)
13. **Liu, T. & Jing, Z. (2026).** *Presence of primordial Mg can explain the seismic low-velocity layer in the Earth's outermost outer core* (`GOAL.f90`, `PREM.txt`, `EPOC.txt`, `Fe_Mg.xlsx`, `mie_eos_Fe78Mg8.py`). Nat. Commun. 17. DOI: `10.1038/s41467-026-68572-4` · [PMC12923696](https://pmc.ncbi.nlm.nih.gov/articles/PMC12923696/) · Verbatim code & EOS repository: [Mendeley Data 10.17632/vncnpgy22g.1](https://doi.org/10.17632/vncnpgy22g.1)
14. **Gan, B., Li, J., Ma, H., Hao, L., Gao, Z., Wu, X., Wu, Q. & Zhang, Y. (2026).** *Molten iron at extreme conditions reveals compositional inhomogeneity in Earth's lower outer core.* Proc. Natl. Acad. Sci. USA 123. DOI: `10.1073/pnas.2533391123` · [PMC13099555](https://pmc.ncbi.nlm.nih.gov/articles/PMC13099555/)
15. **Takahashi, N., Sakamaki, T., Hattori, T. et al. (2026).** *Hydrogen in the Earth core inferred from neutron imaging and diffraction.* Sci. Rep. 16. DOI: `10.1038/s41598-026-49969-z` · [PMC13161372](https://pmc.ncbi.nlm.nih.gov/articles/PMC13161372/)

---

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` (`[PC-811]`, `PC-811`, and `PC-000811`) returned **zero earlier submissions** for this problem. Below we compare directly against the best published studies in the 2014–2026 literature:

| Study / Model | H (wt%) | C (wt%) | O (wt%) | Si (wt%) | S (wt%) | Constraints Combined & Key Contrast with Present Synthesis |
|---|---|---|---|---|---|---|
| **Badro et al. (2014)** | *omitted* | $0$ ($\le 3.9$) | $3.7$ (up to $5.4$) | $1.9$ ($\le 4.5$) | $0$ ($\le 2.4$) | 2-pt PREM AIMD at $T_{\text{ICB}}=6300$ K; omitted H and ICB nucleation. |
| **Badro et al. (2015)** | *omitted* | free | **2.7–5.0** | **2.0–3.6** | $0\text{–}2$ | Multistage core formation + AK135; omitted H. Overlaps our PREM + Gan26 / MG82 upper-O models ($2.2\text{–}3.1$ wt% O, $3.0\text{–}4.1$ wt% Si). |
| **Hirose et al. (2021)** | **0–0.26** | $\sim 0.2$ | **0.8–5.3** | **0–4.0** | $\sim 1.7$ | Literature synthesis ($T_{\text{ICB}} = 5400\text{–}6300$ K), uncoupled OC/IC bounds. Our joint inversion raises Si lower bound from $0 \to 2.2\text{–}3.5$ wt%, establishes strictly positive H ($\ge 0.07$ wt%), and tightens O ceiling ($5.3 \to 3.0\text{–}4.2$ wt%). |
| **Tagawa et al. (2021)** | **0.27–0.61** | — | — | — | — | DAC+SIMS $D_{\text{H}}^{\text{m/s}} = 29\text{–}57$ (no seismic/H:Si inversion); excluded above $\sim 0.24$ wt% by our joint synthesis unless $\text{H/Si} \gg 2$. |
| **Liu & Jing (2024)** | **0.47 ± 0.16** | $\sim 0$ | $\sim 0$ | **4.1 ± 1.4** | $\sim 0$ | 9-depth PREM + ICB ($r=0$, PBE solid Fe $13.638$, fixed $6200$ K); implies $\text{H/Si} = 3.11$ ($>3\times$ Huang 2026). Reconciled here via depth-correlated FPMD errors ($r=0.80$) + experimental solid Fe. |
| **Wilson et al. (2025)** | — | **2.4–3.8** ($10\text{–}15.6$ mol%) | — | — | — | Binary Fe–C CNT nucleation ($\delta T \le 420$ K). Proven incompatible with outer-core/IC density + Fe-liquidus eutectic by Theorem 2 ($x_{\text{C}}^{\max} < 10\text{ mol\%}$ in all 20 Charnes–Cooper LP tests; $7.7\text{–}9.6\sigma$ at $10$ mol%, $>60\sigma$ at $15.2$ mol%). |
| **Luo, Zheng & Deng (2025)** | **0.04–0.10** | — | **2.9–3.1** | **3.5–4.1** | — | MLMD hydrous core formation ($D_{\text{H}}^{\text{m/s}} \approx 5\text{–}6$); sits near the lower-H / higher-O edge of our PREM + Gan26 / MG82 models. |
| **Huang et al. (2026)** | **0.07–0.36** (9–45 oc.) | — | — | *(assumed 2–10)* | — | Cryo-APT molar $\text{H/Si} \approx 1.0$. Our joint coupling cuts the H upper bound by **43% prior-free** ($0.206$ wt%, 25.3 oc.) and **48% in balanced synthesis** ($0.187$ wt%, 23.0 oc.). |
| **Gan et al. (2026)** | — | — | **$\ge 3.4$** | — | — | Shock molten-Fe EOS ($\rho_{\text{Fe}} = 13.33\text{ g cm}^{-3}$ at 5400 K, solid $13.48$). Matches our high-$\Delta\rho_{\text{ICB}}$ PREM model `S8-MG82` ($w_{\text{O}} = 3.11\,[2.09\text{–}4.18]$ wt%). |
| **This work — Prior-Free LP (`LP-3`/`LP-4`)** | **0.070–0.206** | **0.00–0.60** | **0.34–4.81** (PREM) / **0–3.63** (EPOC) | **2.22–5.17** | **1.10–2.30** | Exact dual-certified polytope bounds ($\text{gap} < 10^{-17}$), zero prior inside constraints, zero $V_P$ assumptions. |
| **This work — Primary 8-Model Synthesis (90% CI)** | **0.146 [0.107–0.187]** | **0.10 [0.01–0.33]** | **1.39 [0.14–3.03]** | **4.29 [3.45–5.04]** | **1.45 [0.93–1.96]** | Orthogonal $2\times 2\times 2$ balanced synthesis (PREM/EPOC $\times$ LJ24/Gan26 Fe $\times$ fixed/self-$T_{\text{ICB}}$), $\hat{R} \le 1.004$. |
| **This work — 21-Model Union Envelope (90% union)** | **[0.072–0.235]** | **[0.00–0.48]** | **[0.04–4.18]** | **[2.21–5.31]** | **[0.73–2.11]** | Unbiased union over all 21 structural/systematic variations (relaxed H/Si, $D_{\text{H}}$, $D_{\text{Si}}$, $\Delta\rho_{\text{ICB}}$, Ni, $T_{m,\text{Fe}}$, non-ideal shifts, atomic prior). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-033 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
