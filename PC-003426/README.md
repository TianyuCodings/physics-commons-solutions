# PC-3426: Effect of applied mechanical stress on microstructural hydrogen trap binding strength

## Result

We establish a unified grand-canonical Gibbs framework for the stress-dependent hydrogen trap binding free energy $\Delta G_b(\boldsymbol{\sigma}, T)$ in metallic hosts under arbitrary Cauchy stress tensors $\boldsymbol{\sigma}$, derive an exact three-way thermodynamic decomposition separating bulk solubility, intrinsic binding, and site-multiplicity/structural changes along general loading paths, and evaluate the theory quantitatively using published DFT, atomistic, and validated continuum HEDE parameters for **bcc tungsten (W)** and **bcc $\alpha$-iron (Fe)** across vacancies, dislocations, and grain boundaries.

### 1. Unified Stress-Dependent Trap Binding Free Energy Law

For a microstructural defect $\mathcal{T}$ holding $n \in \{0, 1, \dots, n_{\max}(\boldsymbol{\sigma})\}$ hydrogen atoms with configurational degeneracy $g_n(\boldsymbol{\sigma})$, the $k$-th incremental intrinsic trap binding free energy relative to a normal interstitial lattice site (NILS) in the **same host under the same load** $\boldsymbol{\sigma}$ (positive = attractive binding) is
$$
\Delta G_{b,k}(\boldsymbol{\sigma}, T) \equiv g_L^{\text{eff}}(\boldsymbol{\sigma}, T) - \bigl[G_k(\boldsymbol{\sigma}, T) - G_{k-1}(\boldsymbol{\sigma}, T)\bigr]
$$
$$
= \Delta G_{b,k}(0, T)
  + \boldsymbol{\sigma}:\bigl(\Delta\boldsymbol{\Omega}_{\text{add},k}^{\mathcal{T}} - \tfrac{1}{3}\Omega_L^{\text{iso}}\mathbf{I}\bigr)
  + \frac{1}{2}\boldsymbol{\sigma}:\bigl(\Delta\boldsymbol{\mathcal{A}}_{\text{add},k}^{\mathcal{T}} - \boldsymbol{\mathcal{A}}_L\bigr):\boldsymbol{\sigma}
  + \Bigl[\Delta g_L^{\text{Snoek}}(\boldsymbol{\sigma}, T) - \delta\Delta G_{\mathcal{T},k}^{\text{orient}}(\boldsymbol{\sigma}, T)\Bigr],
$$
where $\Delta\boldsymbol{\Omega}_{\text{add},k}^{\mathcal{T}} \equiv \boldsymbol{\Omega}_{\text{rel}}(\mathcal{T}H_k) - \boldsymbol{\Omega}_{\text{rel}}(\mathcal{T}H_{k-1})$ is the incremental defect relaxation-volume tensor, $\boldsymbol{\Omega}_L^{(\nu)} = \mathbf{S}:\mathbf{P}_L^{(\nu)}$ is the bulk interstitial relaxation-volume tensor for crystallographic variant $\nu \in \{1,\dots,m_L\}$ (with invariant trace $\Omega_L^{\text{iso}}$), $\boldsymbol{\mathcal{A}} = \mathbf{S}:\boldsymbol{\alpha}:\mathbf{S}$ is the stress-form diaelastic polarizability obtained by exact dilute-limit Legendre transformation of the Helmholtz defect functional, and
$$
\Delta g_L^{\text{Snoek}}(\boldsymbol{\sigma}, T) = -k_B T \ln\!\left[\frac{1}{m_L}\sum_{\nu=1}^{m_L} \exp\!\bigl(\beta\,\boldsymbol{\sigma}:\boldsymbol{\Omega}_L^{\text{dev},(\nu)}\bigr)\right] \le 0
$$
is the bulk orientational degeneracy-lifting (Snoek) free energy (strictly non-positive by Jensen's inequality).

### 2. Universal Hydrostatic Sign-Reversal Criterion & Quantitative DFT Results in BCC Tungsten

Under hydrostatic stress $\boldsymbol{\sigma} = \sigma_h \mathbf{I}$, the linear binding-stress slope is controlled by the dimensionless incremental trap-to-bulk relaxation volume ratio $\eta_k^{\mathcal{T}} \equiv \Delta\Omega_{\text{add},k}^{\mathcal{T}} / \Omega_L^{\text{iso}}$:
$$
\frac{\partial \Delta G_{b,k}}{\partial \sigma_h}\bigg|_{\sigma_h=0} = \Delta\Omega_{\text{add},k}^{\mathcal{T}} - \Omega_L^{\text{iso}} = \Omega_L^{\text{iso}}\bigl(\eta_k^{\mathcal{T}} - 1\bigr).
$$
Hydrostatic tension ($\sigma_h > 0$) **weakens** intrinsic trap binding whenever $\eta_k^{\mathcal{T}} < 1$ (open-volume traps) and **strengthens** it whenever $\eta_k^{\mathcal{T}} > 1$ (over-constrained/crowded traps). Evaluated directly from published VASP DFT relaxation-volume tables for bcc W (`arXiv:2305.10814` Tables 1 & 4; `arXiv:2509.22012` Table 4):

- **Monovacancy $VH_1\dots VH_6$ (`arXiv:2305.10814`, $\Omega_L = 0.15\,\Omega_0 = 2.4255\text{ \AA}^3$):** Every occupancy state satisfies $\eta_n \in [0.233, 0.533] < 1$, so hydrostatic tension weakens binding across all 6 steps at $-7.06\text{ meV/GPa}$ ($n=1$) and $-11.20$ to $-11.61\text{ meV/GPa}$ ($n=2\dots 6$), with cumulative 6H slope $-64.09\text{ meV/GPa}$. At $\sigma_h = 5\text{ GPa}$, the $VH_5 \leftrightarrow VH_6$ binding energy drops from $0.320\text{ eV}$ to $0.264\text{ eV}$ ($-17.5\%$, increasing the critical bulk H fraction $x_L^{\text{crit}}$ at $300\text{ K}$ by $8.73\times$), and at $10\text{ GPa}$ drops to $0.208\text{ eV}$ ($-35.0\%$).
- **Self-interstitial crowdion $iH$ (`arXiv:2305.10814`):** $\Delta\Omega_{\text{add}} = +0.149\,\Omega_0$ ($\eta = 0.993$), yielding a nearly stress-invariant binding slope of $-0.101\text{ meV/GPa}$.
- **Explicit sign reversal with trap crowding (`arXiv:2509.22012` Table 4, $\Omega_L = 0.18\,\Omega_0$):** Open vacancies weaken under tension ($V\to VH_1$: $\eta = 0.278$, $-13.12\text{ meV/GPa}$; $V\text{He}_1 H_{0\to 3}$: $\eta = 0.500\text{--}0.667$, $-6.06$ to $-9.08\text{ meV/GPa}$), whereas crowded complexes cross $\eta = 1$ and **strengthen** under tension ($V\text{He}_1 H_3 \to V\text{He}_1 H_4$: $\eta = 1.111$, $+2.02\text{ meV/GPa}$; $V\text{He}_3 \to V\text{He}_3 H_1$: $\eta = 1.278$, $+5.05\text{ meV/GPa}$; interstitial $\text{He}_1 \to \text{He}_1 H_1$: $\eta = 1.278$, $+5.05\text{ meV/GPa}$).

### 3. Exact Three-Way Decomposition Along Loading Paths (Open vs. Closed Systems)

For any multi-occupancy trap at fixed $(T, \mu_H)$, the mean occupancy $\langle n\rangle$ and total trapped concentration $C_T = \rho_{\mathcal{T}}\langle n\rangle$ satisfy the exact differential covariance identity
$$
\frac{\partial \langle n \rangle}{\partial \sigma_{ij}}\bigg|_{T,\mu_H}
= \underbrace{\beta\,\mathrm{Var}(n)\,\overline{\Omega}^{\text{eff}}_{L,ij}}_{\text{(I) Bulk solubility shift}}
+ \underbrace{\beta\,\mathrm{Cov}\!\left(n,\, \frac{\partial B_n}{\partial \sigma_{ij}}\right)}_{\text{(II) Intrinsic binding shift}}
+ \underbrace{\mathrm{Cov}\!\left(n,\, \frac{\partial \ln g_n}{\partial \sigma_{ij}}\right) + \Delta_{\text{struct}}\langle n \rangle}_{\text{(III) Site multiplicity / structure}},
$$
which integrates exactly along any loading path $\boldsymbol{\sigma}(s)$ ($s\in[0,1]$). Key quantitative findings:

- **Open W monovacancies ($\sigma_h: 0 \to 5\text{ GPa}$, fixed $\mu_H$):** At $T = 600\text{ K}$ ($x_L(0) = 10^{-6}$), the stress-dependent occupancy change is $\Delta\langle n\rangle = +0.0836 = \underbrace{+0.3380}_{\text{(I) sol}} \underbrace{-0.2544}_{\text{(II) bind}}$; intrinsic binding weakening cancels **$75.3\%$** of the bulk-solubility gain. Standard stress-independent-$E_b$ Oriani theory omits Term (II), overestimating $\Delta\langle n\rangle$ by **$3.03\times$** ($+0.2536$ vs $+0.0836$, robust across $W_5=6$, ZPE, and $\Omega_L=0.18\,\Omega_0$ at $2.68\text{--}3.35\times$) and underestimating $\mathrm{Var}(n)$ by $2.08\times$ ($0.1017$ vs $0.2119$). At $T = 1000\text{ K}$ ($x_L(0)=10^{-5}$), cancellation is $75.7\%$ and constant-$E_b$ overestimates $\Delta\langle n\rangle$ by **$3.51\times$**. If vacancies equilibrate at sources/sinks (Term III, $\Omega_v^{\text{form}} = \Omega_0 + \Omega_{\text{rel}}^v = +0.68\,\Omega_0$), $\rho_v$ increases by $762.6\times$ ($600\text{ K}$) and $53.6\times$ ($1000\text{ K}$), dominating $\ln[C_T(5\text{ GPa})/C_T(0)]$.
- **Exact Closed-System Cancellation Theorem (fixed $C_H^{\text{tot}}$):** Under uniform stress in a closed specimen, Term (I) **cancels identically**; a constant-$E_b$, fixed-structure model predicts identically zero redistribution ($\Delta x_L = \Delta\langle n_\alpha\rangle = 0$). In contrast, DFT stress-dependent W vacancy binding ($\rho_v = 10^{-4}$, $C_{\text{tot}}/\rho_v = 5.1$, $300\text{ K}$) drives **stress-induced detrapping** into mobile bulk H: $x_L$ increases by **$1.95\times$** at $5\text{ GPa}$ ($2.21\times$ at $10\text{ GPa}$), boosting both MSD effective diffusivity $D_{\text{eff}}/D_0$ ($1.95\times$) and transient variance diffusivity $\tilde{D}_{\text{eff}}/D_0$ ($1.90\times$ at $5\text{ GPa}$, $2.14\times$ at $10\text{ GPa}$).

### 4. Anisotropic Loading Paths, Dislocation Diaelastic Coupling & Core Reconstruction in BCC $\alpha$-Fe

Using the published $\alpha$-Fe elastic constants, tetragonal H dipole tensor ($p_1 = 5.87\text{ eV}, p_2 = 5.44\text{ eV}$), and cubic diaelastic polarizability ($\alpha_{11} = 7.52, \alpha_{12} = 9.55, \alpha_{44} = -9.08\text{ eV}$) from Lucas et al. (`arXiv:2606.26782`):

- **Crystallographic anisotropy at fixed $\sigma_h$:** At $5\text{ GPa}$ uniaxial tension ($\sigma_h = 1.67\text{ GPa}$, $300\text{ K}$), rotating the tensile axis from $[100]$ to $[111]$ shifts $g_L^{\text{eff}}$ by **$+4.176\text{ meV}$** ($-48.921\text{ meV}$ vs $-44.745\text{ meV}$) via combined Snoek variant splitting ($-0.833\text{ meV}$ for $[100]$ vs $0$ for $[111]$) and shear diaelastic stiffening ($+3.787\text{ meV}$ vs $+0.443\text{ meV}$).
- **Nonzero pure-shear response ($\sigma_h = 0$) & temperature crossover:** Pure $(100)[010]$ shear ($\tau = 5\text{ GPa}$) destabilizes bulk H by **$+12.316\text{ meV}$** ($+10.698\text{ meV}$ with DFT $C_{ij}$), purely from $\alpha_{44} < 0$. Pure $(110)[1\bar{1}0]$ shear exhibits a competition between Snoek variant stabilization ($\propto -\tau^2/T$) and tetragonal diaelastic stiffening ($\propto +\tau^2$) with an elastic-constant-independent small-stress crossover temperature
  $$
  T_\times^{\text{shear}} = \frac{(p_1 - p_2)^2}{3 k_B (\alpha_{12} - \alpha_{11})} = 352.33\text{ K}.
  $$
- **Dislocation Cottrell atmosphere & EC$\leftrightarrow$HC core transition:** Outside the dislocation core, linear dipole superposition cancels $-\boldsymbol{\Omega}^0:\boldsymbol{\sigma}^{\text{ext}}$ identically; the leading stress dependence of Cottrell binding is the diaelastic cross-coupling $\delta(\Delta G_b^{\text{Cott}}) = \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}):\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}$, which **strengthens** edge-dislocation trapping under $\sigma_h = 3\text{ GPa}$ by $+6.155\text{ meV}$ ($+2.28\%$) at $r=2b$ (bulk softening $\alpha_h = +26.62\text{ eV}$) and induces an **anti-symmetric shear modulation** $\pm 7.527\text{ meV}$ at $r=2b$, $\tau = 1\text{ GPa}$ around a screw dislocation ($\alpha_{44} = -9.08\text{ eV}$). At the screw core, grand-canonical competition between Easy Core and Hard Core (`arXiv:2606.26782` Tables 1–3) yields a structural switching threshold at $x_L^{\text{crit}} = 261\text{--}567\text{ appm}$ ($300\text{ K}$) with an abrupt occupancy jump of $+0.53\text{--}0.64\text{ H}/b$.

### 5. Quantitative Embrittlement Impact in a Validated Multiscale HEDE Model (AISI 4135 Steel)

Propagating our stress-dependent Oriani law into the validated continuum multi-trap HEDE fracture model of Isfandbod & Martínez-Pañeda (`arXiv:2108.00856` Table 1 & Eq. 29: AISI 4135 steel, $\sigma_Y = 1235\text{ MPa}$, $\bar{V}_H = 2.0\times 10^{-6}\text{ m}^3/\text{mol}$, $W_B^{(gb)} = -24.7\text{ kJ/mol}$, $W_B^{(d)} = -35.2\text{ kJ/mol}$, $\chi = 0.89$, $T = 293\text{ K}$) reveals that the standard constant-$E_b$ assumption ($\eta_{\text{gb}} \equiv 1$) introduces order-of-magnitude embrittlement errors:

- **Open crack-tip equilibrium ($\sigma_H = 4.5\text{ GPa} = 3.64\,\sigma_Y$, $C_0 = 0.1\text{ wt ppm}$):** The standard constant-$E_b$ model ($\eta_{\text{gb}}=1$) predicts $\theta_T^{(gb)} = 0.4853$ and a **$43.19\%$** drop in fracture energy ($G_c/G_c(0) = 0.5681$, $K_{\text{Ic}}/K_{\text{Ic}}(0) = 0.7537$). For a DFT-bracketed open-volume trap ($\eta_{\text{gb}} = 0.25$), $\Delta E_b = -69.96\text{ meV}$, reducing $\theta_T^{(gb)}$ to $0.0558$ and the fracture-energy drop to **$4.96\%$** ($G_c/G_c(0) = 0.9504$) — an **$8.71\times$ overestimate** of HEDE damage by the standard model, with the critical environmental concentration $C_0^{\text{crit}}$ for $50\%$ $G_c$ loss shifting by $\exp[(1-\eta_{\text{gb}})\bar{V}_H\sigma_H/RT] = \mathbf{15.97\times}$ ($0.136\text{ ppm} \to 2.171\text{ ppm}$, and $40.22\times$ at $\eta_{\text{gb}}=0$). Conversely, a close-packed trap ($\eta_{\text{gb}} = 1.25$) increases the fracture-energy drop to **$62.63\%$** ($G_c/G_c(0) = 0.3737$, $C_0^{\text{crit}}$ reduced to $0.40\times$).
- **Closed pre-charged specimen under fast loading ($\sigma_H = 0 \to 4.5\text{ GPa}$, $C_L(0) = 0.5\text{ wt ppm}$, $C_{\text{tot}} = 11.28\text{ wt ppm}$):** Constant-$E_b$ Oriani predicts identically zero change ($G_c/G_c(0) = 0.9066$, $\Delta G_c = 0$). In contrast, when deeper open-volume traps ($\eta = 0.25$, $35.2\text{ kJ/mol}$) compete with close-packed GBs ($\eta_{\text{gb}} = 1.25$, $24.7\text{ kJ/mol}$), hydrostatic tension pumps H out of the deeper open traps ($\theta_d: 0.8972 \to 0.5487$) onto the embrittling GBs ($\theta_{\text{gb}}: 0.1049 \to 0.3965$, $3.78\times$), dropping $G_c/G_c(0)$ from $0.9066$ to **$0.6471$** ($\Delta G_c = -25.95\%$) with **zero external H ingress**; conversely, an open GB ($\eta_{\text{gb}} = 0.25$) competing with a Cottrell dislocation ($\eta_d = 1.0$) is depleted ($\theta_{\text{gb}}: 0.1049 \to 0.0141$), **increasing** $G_c/G_c(0)$ to $0.9875$. Two competing traps invert their relative binding order at the linear-order crossover stress $\sigma_h^\times = [W_{B,1}(0) - W_{B,2}(0)] / [\bar{V}_H(\eta_2 - \eta_1)]$ ($5.25\text{ GPa}$ for the AISI 4135 parameters above), providing a quantitative thermodynamic law for both the $\Sigma 5 \leftrightarrow \Sigma 3$ GB crossover observed in `arXiv:2403.04741` and stress-induced trap-efficacy breakdown.

## Claim

partial result

We deliver an analytically rigorous grand-canonical elastic-thermodynamic formulation of stress-dependent hydrogen trap binding strength $\Delta G_b(\boldsymbol{\sigma}, T)$, an exact three-way thermodynamic decomposition separating bulk solubility, intrinsic binding, and site-multiplicity/structural changes along general loading paths, complete DFT-grounded quantitative predictions for multi-occupancy vacancies/complexes in bcc W and anisotropic loading/dislocation coupling in bcc $\alpha$-Fe, and direct quantitative propagation into a validated continuum multi-trap HEDE fracture model for AISI 4135 steel. We classify this as a **partial result** rather than a full solution because (i) our elastic expansion is valid within the linear-plus-diaelastic regime ($\sigma \lesssim 5\text{ GPa}$, $\varepsilon \lesssim 2\%$) and excludes finite-strain anharmonic bond-rupture regimes near ideal cleavage, (ii) direct DFT relaxation-volume tensors $\boldsymbol{\Omega}_{\text{add}}^{\text{GB}}$ and diaelastic tensors $\boldsymbol{\alpha}^{\text{GB}}$ for stressed bcc Fe grain boundaries are not yet tabulated in the published literature (so the continuum HEDE propagation uses DFT-bracketed $\eta_{\text{gb}}$ classes anchored to published W DFT complexes and the qualitative sign of `arXiv:2403.04741` Fe STGBs), and (iii) matched new laboratory mechanical experiments under controlled triaxiality are outside our computational scope.

## Which open part

This work directly addresses the central open questions of **PC-003426** (posed in Chen et al., `arXiv:2404.07736`, Sec. 5, p. 77):

1. **General tensorial law for $\Delta G_b(\boldsymbol{\sigma}, T)$:** Whereas `arXiv:2403.04741` computed 0 K uniaxial-strain GB solution energies relative to a fixed external $\mu_H$ without subtracting the stressed bulk NILS reference, and `arXiv:2606.03298` treated one stressed W dislocation instability, no prior study formulated a unified grand-canonical law combining relaxation-volume mismatch $\Delta\boldsymbol{\Omega}$, bulk crystallographic Snoek degeneracy lifting, Legendre-transformed diaelastic polarizability/dislocation cross-coupling, and multi-occupancy defect statistics.
2. **Exact separation of binding, bulk solubility, and trap-number/structure changes:** Standard continuum trapping/HEDE models (`arXiv:2108.00856`, `arXiv:2509.17364`) place stress solely in bulk $\mu_L$ while holding $K_T$ constant—implicitly forcing $\Omega_T \equiv \Omega_L$—and multi-occupancy trap thermodynamics (`arXiv:2607.06122`) was previously restricted to $\boldsymbol{\sigma} = \mathbf{0}$. Our covariance path-integral decomposition rigorously separates all three contributions in both open (fixed $\mu_H$) and closed (fixed $C_H^{\text{tot}}$) systems.
3. **Impact on hydrogen embrittlement efficacy:** We quantitatively propagate $\Delta G_b(\boldsymbol{\sigma}, T)$ into the experimentally validated multi-trap HEDE fracture model (`arXiv:2108.00856`), proving how the stress-independent-$E_b$ approximation mispredicts crack-tip $G_c$ degradation, $C_0^{\text{crit}}$, and closed-system trap-to-trap H redistribution.

## Derivation

### 1. Dilute-Limit Legendre Transform & Effective Bulk Interstitial Reference $g_L^{\text{eff}}(\boldsymbol{\sigma}, T)$

Following Clouet, Varvenne, and Jourdan (`arXiv:1802.04062`, Sec. 3.4, Eqs. 20–21 & 29), the Helmholtz free energy of a crystal of volume $V$ containing a single point defect with permanent elastic dipole $\mathbf{P}^0$ and diaelastic polarizability $\boldsymbol{\alpha}$ ($\alpha_{ijkl} = -V\Delta C_{ijkl}$, positive for elastic softening) under homogeneous strain $\boldsymbol{\varepsilon}$ is
$$
F(\boldsymbol{\varepsilon}) = F_0 + E^{\text{PD}} + \frac{V}{2}\boldsymbol{\varepsilon}:\bigl(\mathbf{C} - \tfrac{1}{V}\boldsymbol{\alpha}\bigr):\boldsymbol{\varepsilon} - \mathbf{P}^0:\boldsymbol{\varepsilon}.
$$
Minimizing the Gibbs functional $G(\boldsymbol{\sigma}) = \min_{\boldsymbol{\varepsilon}}[F(\boldsymbol{\varepsilon}) - V\boldsymbol{\sigma}:\boldsymbol{\varepsilon}]$ yields $\boldsymbol{\varepsilon}_{\text{eq}} = (\mathbf{C} - \frac{1}{V}\boldsymbol{\alpha})^{-1}:(\boldsymbol{\sigma} + \frac{1}{V}\mathbf{P}^0)$. Expanding $(\mathbf{C} - \frac{1}{V}\boldsymbol{\alpha})^{-1} = \mathbf{S} + \frac{1}{V}\mathbf{S}\boldsymbol{\alpha}\mathbf{S} + \frac{1}{V^2}\mathbf{S}\boldsymbol{\alpha}\mathbf{S}\boldsymbol{\alpha}\mathbf{S} + O(V^{-3})$ with compliance $\mathbf{S} = \mathbf{C}^{-1}$ and subtracting the defect-free Gibbs energy $G_{\text{perf}}(\boldsymbol{\sigma}) = F_0 - \frac{V}{2}\boldsymbol{\sigma}:\mathbf{S}:\boldsymbol{\sigma}$ gives the defect Gibbs free energy to $O(V^{-1})$:
$$
G^{\text{PD}}(\boldsymbol{\sigma}) = E^{\text{PD}} - \boldsymbol{\sigma}:\boldsymbol{\Omega}^0 - \frac{1}{2}\boldsymbol{\sigma}:\boldsymbol{\mathcal{A}}:\boldsymbol{\sigma} - \frac{1}{V}\!\left[\frac{1}{2}\mathbf{P}^0:\mathbf{S}:\mathbf{P}^0 + \boldsymbol{\sigma}:\boldsymbol{\mathcal{A}}:\mathbf{P}^0 + \frac{1}{2}\boldsymbol{\sigma}:\boldsymbol{\mathcal{A}}:\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}\right] + O(V^{-2}),
$$
where $\boldsymbol{\Omega}^0 = \mathbf{S}:\mathbf{P}^0$ and $\boldsymbol{\mathcal{A}} = \mathbf{S}:\boldsymbol{\alpha}:\mathbf{S}$. In the dilute limit $V \to \infty$, both the linear relaxation-volume term and the quadratic diaelastic term carry minus signs: elastic softening ($\boldsymbol{\alpha} > 0$) lowers Gibbs energy under stress of either sign.

In a bcc host ($\beta = 6$ tetrahedral sites per host atom divided equally among $m_L = 3$ tetragonal orientational variants $\nu \in \{x, y, z\}$), the variant Gibbs energies are $g_L^{(\nu)}(\boldsymbol{\sigma}, T) = g_L^0(T) - \boldsymbol{\sigma}:\boldsymbol{\Omega}_L^{(\nu)} - \frac{1}{2}\boldsymbol{\sigma}:\boldsymbol{\mathcal{A}}_L:\boldsymbol{\sigma}$. In the dilute bulk regime ($\theta_L^{(\nu)} \ll 1$), the mean bulk occupancy $\theta_L = \frac{1}{m_L}\sum_{\nu=1}^{m_L} \theta_L^{(\nu)} = \exp[\beta(\mu_H - g_L^{\text{eff}}(\boldsymbol{\sigma}, T))]$ defines the effective bulk interstitial chemical-potential reference
$$
g_L^{\text{eff}}(\boldsymbol{\sigma}, T) = g_L^0(T) - \sigma_h\,\Omega_L^{\text{iso}} - \frac{1}{2}\boldsymbol{\sigma}:\boldsymbol{\mathcal{A}}_L:\boldsymbol{\sigma} + \Delta g_L^{\text{Snoek}}(\boldsymbol{\sigma}, T),
$$
where $\sigma_h = \frac{1}{3}\operatorname{Tr}\boldsymbol{\sigma}$, $\Omega_L^{\text{iso}} = \operatorname{Tr}\boldsymbol{\Omega}_L^{(\nu)}$, and for tetragonal variants $\boldsymbol{\Omega}_L^{(z)} = \mathrm{diag}(\Omega_1, \Omega_1, \Omega_2)$ with $\delta\Omega = \Omega_1 - \Omega_2 = (p_1 - p_2)/(C_{11} - C_{12})$ and diagonal deviatoric stresses $s_{ii} = \sigma_{ii} - \sigma_h$:
$$
\Delta g_L^{\text{Snoek}}(\boldsymbol{\sigma}, T) = -k_B T \ln\!\left[\frac{1}{3}\sum_{i=1}^3 \exp(-\beta\,\delta\Omega\,s_{ii})\right] = -\frac{(\delta\Omega)^2}{6 k_B T}\bigl(s_{11}^2 + s_{22}^2 + s_{33}^2\bigr) + O(\sigma^3) \le 0.
$$
For pure $(110)[1\bar{1}0]$ shear ($\sigma_{11} = -\sigma_{22} = \tau, \sigma_h = 0$), $\Delta g_L^{\text{dia}} = \frac{\alpha_{12}-\alpha_{11}}{(C_{11}-C_{12})^2}\tau^2$ while $\Delta g_L^{\text{Snoek}} = -\frac{(p_1-p_2)^2}{3 k_B T (C_{11}-C_{12})^2}\tau^2 + O(\tau^4)$. The elastic stiffness $(C_{11}-C_{12})^2$ cancels identically from their sum, yielding the small-stress crossover temperature
$$
T_\times^{\text{shear}} = \frac{(p_1 - p_2)^2}{3 k_B (\alpha_{12} - \alpha_{11})}.
$$

### 2. Multi-Occupancy Trap Binding Free Energy & Dislocation Cottrell Diaelastic Cross-Coupling

For a multi-occupancy trap $\mathcal{T}$ holding $n \in \{0, \dots, n_{\max}(\boldsymbol{\sigma})\}$ H atoms (at fixed host-atom count, so the host formation volume cancels identically in $G_n - G_0$), the cumulative binding free energy relative to stressed bulk NILS is $B_n(\boldsymbol{\sigma}, T) \equiv n\,g_L^{\text{eff}}(\boldsymbol{\sigma}, T) - [G_n(\boldsymbol{\sigma}, T) - G_0(\boldsymbol{\sigma}, T)] = \sum_{k=1}^n \Delta G_{b,k}(\boldsymbol{\sigma}, T)$. Under hydrostatic loading $\boldsymbol{\sigma} = \sigma_h\mathbf{I}$ (where $\Delta g_L^{\text{Snoek}} = 0$), keeping linear order in $\sigma_h$ gives
$$
\Delta G_{b,k}(\sigma_h, T) = \Delta G_{b,k}(0, T) + \sigma_h\bigl(\Delta\Omega_{\text{add},k}^{\mathcal{T}} - \Omega_L^{\text{iso}}\bigr) = \Delta G_{b,k}(0, T) + \sigma_h\,\Omega_L^{\text{iso}}(\eta_k^{\mathcal{T}} - 1).
$$

For an elastic-field trap outside a dislocation core (Cottrell atmosphere), the total local strain is $\boldsymbol{\varepsilon}_{\text{tot}}(\mathbf{r}) = \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}) + \boldsymbol{\varepsilon}^{\text{ext}}$ with $\boldsymbol{\varepsilon}^{\text{ext}} = \mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}$ (`arXiv:1802.04062`, Sec. 3.4). Expanding the quadratic interaction energy and subtracting the bulk interstitial energy at the same $\boldsymbol{\varepsilon}^{\text{ext}}$ ($\boldsymbol{\varepsilon}^{\text{def}} = \mathbf{0}$) cancels BOTH $-\mathbf{P}^0:\boldsymbol{\varepsilon}^{\text{ext}}$ and $-\frac{1}{2}\boldsymbol{\varepsilon}^{\text{ext}}:\boldsymbol{\alpha}:\boldsymbol{\varepsilon}^{\text{ext}}$ identically, leaving the diaelastic cross-coupling law (within the quadratic dipole model, up to orientational degeneracy lifting):
$$
\Delta G_b^{\text{Cottrell}}(\mathbf{r}; \boldsymbol{\sigma}^{\text{ext}}) = \Delta G_b^{\text{Cottrell}}(\mathbf{r}; \mathbf{0}) + \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}):\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}.
$$
Thus for a Volterra edge dislocation ($\varepsilon^{\text{edge}}_{kk} = -\frac{b(1-2\nu)}{2\pi(1-\nu)}\frac{\sin\theta}{r}$) under hydrostatic stress $\sigma_h$, $\delta(\Delta G_b^{\text{edge}}) = \frac{\alpha_{11}+2\alpha_{12}}{3B}\varepsilon^{\text{edge}}_{kk}\,\sigma_h$; for a screw dislocation ($\gamma^{\text{screw}}_{\theta z} = \frac{b}{2\pi r}$) under resolved shear $\tau_{\text{ext}}$, $\delta(\Delta G_b^{\text{screw}}) = \pm \frac{\alpha_{44}}{C_{44}}\gamma^{\text{screw}}_{\theta z}\,\tau_{\text{ext}}$.

### 3. Exact Three-Way Thermodynamic Decomposition (Open & Closed Ensembles)

Expressing the grand-canonical trap state probabilities $y_n(\boldsymbol{\sigma}, \mu_H) = \exp[\Phi_n(\boldsymbol{\sigma}, \mu_H)] / \sum_m \exp[\Phi_m(\boldsymbol{\sigma}, \mu_H)]$ via the exact identity
$$
\Phi_n(\boldsymbol{\sigma}, \mu_H) = \ln g_n(\boldsymbol{\sigma}) + n \ln \lambda_L(\boldsymbol{\sigma}, \mu_H) + \beta B_n(\boldsymbol{\sigma}, T),
\qquad
\lambda_L(\boldsymbol{\sigma}, \mu_H) \equiv \exp\!\bigl[\beta\bigl(\mu_H - g_L^{\text{eff}}(\boldsymbol{\sigma}, T)\bigr)\bigr],
$$
and differentiating $\langle n \rangle = \sum_n n y_n$ with respect to $\sigma_{ij}$ at fixed $(T, \mu_H)$ yields the exact covariance identity (at fixed $n_{\max}$, plus discrete jump $\Delta_{\text{struct}}\langle n\rangle$ if $n_{\max}$ or defect core phase switches):
$$
\frac{\partial \langle n \rangle}{\partial \sigma_{ij}}\bigg|_{T,\mu_H}
= \beta\,\mathrm{Var}(n)\,\overline{\Omega}^{\text{eff}}_{L,ij}
+ \beta\,\mathrm{Cov}\!\left(n,\, \frac{\partial B_n}{\partial \sigma_{ij}}\right)
+ \mathrm{Cov}\!\left(n,\, \frac{\partial \ln g_n}{\partial \sigma_{ij}}\right) + \Delta_{\text{struct}}\langle n\rangle,
$$
where $\overline{\Omega}^{\text{eff}}_{L,ij} \equiv -\frac{\partial g_L^{\text{eff}}}{\partial \sigma_{ij}} = \langle \Omega_{L,ij} \rangle_{\text{variants}} + \mathcal{A}_{L,ijkl}\sigma_{kl}$. Integrating along a loading path $\boldsymbol{\sigma}(s) = s\boldsymbol{\sigma}$ ($s \in [0, 1]$) separates finite-load changes in $\langle n\rangle$ (and in $\ln[C_T(\boldsymbol{\sigma})/C_T(\mathbf{0})]$ when $\rho_{\mathcal{T}}(\boldsymbol{\sigma})$ also varies, e.g., thermally equilibrated vacancies with $\frac{d\ln\rho_v}{d\sigma_h} = \beta\Omega_v^{\text{form}} = \beta(\Omega_0 + \Omega_{\text{rel}}^v)$) with zero remainder.

In a **closed system** at fixed total H fraction $C_H^{\text{tot}} = x_L(\boldsymbol{\sigma}, \mu_H) + \sum_\alpha \rho_\alpha \langle n_\alpha\rangle(\boldsymbol{\sigma}, \mu_H)$, differentiating $dC_H^{\text{tot}} = 0$ eliminates $\overline{\Omega}^{\text{eff}}_{L,ij}$ identically:
$$
\frac{\partial \langle n_\alpha \rangle}{\partial \sigma_{ij}}\bigg|_{T, C_H^{\text{tot}}}
= \beta\,\mathrm{Cov}_\alpha\!\left(n_\alpha,\, \frac{\partial B_{n_\alpha}^{(\alpha)}}{\partial \sigma_{ij}}\right)
- \beta\,\mathrm{Var}(n_\alpha)\,\frac{\sum_\gamma \rho_\gamma\,\mathrm{Cov}_\gamma\!\bigl(n_\gamma,\, \partial B_{n_\gamma}^{(\gamma)}/\partial\sigma_{ij}\bigr)}{x_L(1-\theta_L) + \sum_\gamma \rho_\gamma\,\mathrm{Var}(n_\gamma)}
\quad (\text{for fixed } g_n, \rho_\alpha).
$$
Hence if $\partial B_n/\partial\boldsymbol{\sigma} \equiv 0$, $\frac{\partial\langle n_\alpha\rangle}{\partial\sigma_{ij}}\big|_{C_H^{\text{tot}}} \equiv 0$ identically: uniform stress causes **zero** redistribution in standard constant-$E_b$ Oriani theory. Furthermore, extending Mason et al. (`arXiv:2607.06122`, Eq. 6) to a time-varying stress field $\boldsymbol{\sigma}(\mathbf{x}, t)$, mass conservation $\partial C_H^{\text{tot}}/\partial t = -\nabla\cdot\mathbf{J}_L$ introduces both the stress-modified retardation factor $\tilde{D}_{\text{eff}}(\boldsymbol{\sigma})/D_0 = [1 + \sum_\alpha \rho_\alpha \mathrm{Var}_\alpha(n_\alpha;\boldsymbol{\sigma})/x_L]^{-1}$ and an explicit mechanochemical detrapping source $\sum_\alpha \rho_\alpha \chi_{\dot{\sigma}}^{(\alpha)}:\dot{\boldsymbol{\sigma}}$ with $\chi_{\dot{\sigma},ij}^{(\alpha)} \equiv \frac{\partial\langle n_\alpha\rangle}{\partial\sigma_{ij}}\big|_{\lambda_L} = \beta\,\mathrm{Cov}_\alpha(n_\alpha, \partial B_{n_\alpha}^{(\alpha)}/\partial\sigma_{ij})$.

### 4. Connection to Grain Boundary Uniaxial-Strain DFT (`arXiv:2403.04741`) & Continuum HEDE (`arXiv:2108.00856`)

In `arXiv:2403.04741`, Eq. (5) computes the GB solution energy $E_{\text{sol}}^{\text{GB}}(\sigma_{nn})$ under uniaxial strain (suppressed lateral Poisson contraction) relative to fixed external $\mu_H$. In cubic elasticity, uniaxial strain along unit GB normal $\hat{\mathbf{n}}$ produces hydrostatic stress $\sigma_h = (B / M_{\hat{\mathbf{n}}})\sigma_{nn}$, where $M_{\hat{\mathbf{n}}} = C_{11} - 2(C_{11}-C_{12}-2C_{44})(n_1^2 n_2^2 + n_2^2 n_3^2 + n_3^2 n_1^2)$, giving $\sigma_h/\sigma_{nn} = 0.6475$ for $\Sigma 5(310)$ and $0.6194$ for $\Sigma 3(112)$ in $\alpha$-Fe. Subtracting the stressed bulk reference $g_L(\sigma) = g_L(0) - \sigma_h\Omega_L$ separates fixed-$\mu_H$ solubility shifts $-\boldsymbol{\sigma}:\boldsymbol{\Omega}_T^{\text{GB}}$ from intrinsic trap binding shifts $\delta(\Delta G_b^{\text{GB}}) = \boldsymbol{\sigma}:(\boldsymbol{\Omega}_T^{\text{GB}} - \boldsymbol{\Omega}_L)$.

For single-occupancy traps in the validated AISI 4135 steel continuum HEDE model (`arXiv:2108.00856`, Eqs. 11–18, 29), replacing constant $K^{(i)}$ with the thermodynamically consistent stress-dependent Oriani relation gives
$$
\frac{\theta_T^{(i)}(\sigma_H)}{1 - \theta_T^{(i)}(\sigma_H)} = \frac{\theta_L(0)}{1 - \theta_L(0)} \exp\!\left(\frac{W_B^{(i)}(0) + \eta_i \bar{V}_H \sigma_H}{R T}\right),
\qquad
\frac{G_c(\theta_T^{(gb)})}{G_c(0)} = 1 - \chi\,\theta_T^{(gb)},
$$
where $W_B^{(i)}(0) > 0$ denotes the zero-stress binding magnitude and $\eta_i = \Omega_{T,i}/\Omega_L$ ($\eta_i \equiv 1$ recovers the constant-$E_b$ baseline of `arXiv:2108.00856`). Setting $G_c/G_c(0) = \text{const}$ yields the critical environmental concentration ratio $C_0^{\text{crit}}(\eta_{\text{gb}}) / C_0^{\text{crit}}(1) = \exp[(1 - \eta_{\text{gb}})\bar{V}_H\sigma_H / RT]$, and equating $W_{B,1}(\sigma_h) = W_{B,2}(\sigma_h)$ yields the linear-order two-trap crossover stress $\sigma_h^\times = [W_{B,1}(0) - W_{B,2}(0)] / [\bar{V}_H(\eta_2 - \eta_1)]$.

## Verification

All analytical identities and numerical tables are independently reproduced and asserted by `/workspace/submission/PC-003426/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; runs in $< 1\text{ s}$ with zero network calls and exit code `0`).

### 1. Mathematical Identity Verification (`verify.py` Parts 1–2)
- **Dilute-limit Legendre transform** (`V = 10^7 Å^3`, arbitrary 6-component stress tensor): $|\Delta G_{\text{num}} - (\Delta G_{\text{dilute}} + \Delta G_{O(1/V)})| = 1.415\times 10^{-12}\text{ eV}$.
- **Cottrell cross-coupling identity**: residual $= 3.469\times 10^{-17}\text{ eV}$.
- **Differential covariance identity** ($\partial\langle n\rangle/\partial\sigma_h$ vs central finite difference at $600\text{ K}, 2.5\text{ GPa}$): residual $= 5.284\times 10^{-12}\text{ GPa}^{-1}$.
- **Finite-load path-integrated 3-way decomposition** ($0 \to 5\text{ GPa}$): residual $= 4.4\times 10^{-16}$ ($600\text{ K}$) and $2.1\times 10^{-15}$ ($1000\text{ K}$); logarithmic $C_T$ decomposition residual $< 10^{-13}$.
- **Closed-system Term I cancellation**: at constant $E_b$, $|\Delta x_L| < 10^{-12}$ and $|\Delta\langle n\rangle| < 10^{-12}$ (both W vacancies and AISI 4135 steel).

### 2. BCC Tungsten VASP DFT Quantitative Tables (`verify.py` Part 2)

| Defect transition (source) | $E_b^0$ (eV) | $\Delta\Omega_{\text{add}}/\Omega_0$ | $\eta = \Delta\Omega_{\text{add}}/\Omega_L$ | $\partial\Delta G_b/\partial\sigma_h$ (meV/GPa) | $E_b(5\text{ GPa})$ (eV) | Sign under tension |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $V \to VH_1$ (`2305.10814` Tab 4, $\Omega_L=0.15\Omega_0$) | 1.28 (1.43 ZPE) | +0.080 | 0.533 | $-7.06$ | 1.245 | Weaken |
| $VH_1 \to VH_2$ (`2305.10814` Tab 4) | 1.25 (1.41 ZPE) | +0.035 | 0.233 | $-11.61$ | 1.192 | Weaken |
| $VH_2 \to VH_3$ (`2305.10814` Tab 4) | 1.11 (1.22 ZPE) | +0.035 | 0.233 | $-11.61$ | 1.052 | Weaken |
| $VH_3 \to VH_4$ (`2305.10814` Tab 4) | 1.00 (1.11 ZPE) | +0.039 | 0.260 | $-11.20$ | 0.944 | Weaken |
| $VH_4 \to VH_5$ (`2305.10814` Tab 4) | 0.91 (1.00 ZPE) | +0.037 | 0.247 | $-11.40$ | 0.853 | Weaken |
| $VH_5 \to VH_6$ (`2305.10814` Tab 4) | 0.32 (0.47 ZPE) | +0.039 | 0.260 | $-11.20$ | 0.264 | Weaken |
| SIA $i \to iH$ (`2305.10814` Tabs 1, 4) | 0.33 | +0.149 | 0.993 | $-0.10$ | 0.329 | Neutral |
| $V\text{He}_1H_2 \to V\text{He}_1H_3$ (`2509.22012` Tab 4, $\Omega_L=0.18\Omega_0$) | 0.91 | +0.090 | 0.500 | $-9.08$ | 0.865 | Weaken |
| $V\text{He}_1H_3 \to V\text{He}_1H_4$ (`2509.22012` Tab 4) | 0.87 | +0.200 | 1.111 | $+2.02$ | 0.880 | **Strengthen** |
| $V\text{He}_2H_1 \to V\text{He}_2H_2$ (`2509.22012` Tab 4) | 0.92 | +0.180 | 1.000 | $0.00$ | 0.920 | Neutral |
| $V\text{He}_3 \to V\text{He}_3H_1$ (`2509.22012` Tab 4) | 0.93 | +0.230 | 1.278 | $+5.05$ | 0.955 | **Strengthen** |
| $\text{He}_1 \to \text{He}_1H_1$ (`2509.22012` Tab 4) | 0.15 | +0.230 | 1.278 | $+5.05$ | 0.175 | **Strengthen** |

### 3. BCC $\alpha$-Fe Loading Paths (`verify.py` Part 3; $T = 300\text{ K}$, Stress Magnitude $5.0\text{ GPa}$, `2606.26782` Tensors)

| Loading path | $\sigma_h$ (GPa) | $\Delta g_L^{\text{iso}}$ (meV) | $\Delta g_L^{\text{Snoek}}$ (meV) | $\Delta g_L^{\text{dia}}$ (meV) | $\Delta g_L^{\text{eff}}$ (meV) | Variant split (meV) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Hydrostatic | 5.00 | $-145.593$ | $0.000$ | $-2.868$ | $-148.461$ | 0.00 |
| Uniaxial $[100]$ | 1.67 | $-48.531$ | $-0.833$ | $+0.443$ | $-48.921$ | 14.43 |
| Uniaxial $[110]$ | 1.67 | $-48.531$ | $-0.230$ | $+2.951$ | $-45.810$ | 7.21 |
| Uniaxial $[111]$ | 1.67 | $-48.531$ | $0.000$ | $+3.787$ | $-44.745$ | 0.00 |
| Pure shear $(110)[1\bar{1}0]$ | 0.00 | $0.000$ | $-2.618$ | $+2.286$ | $-0.332$ | 28.86 |
| Pure shear $(100)[010]$ | 0.00 | $0.000$ | $0.000$ | $+12.316$ | $+12.316$ | 0.00 |
| Mode-I crack tip $[100]$ | 5.00 | $-145.593$ | $-0.326$ | $-2.584$ | $-148.503$ | 9.99 |

*Caveat documented:* In `arXiv:2606.26782`, $p_1, p_2$ and $\alpha_{ijkl}$ were computed with the Meng et al. (2021) NNIP, yielding $\Omega_{\text{iso}}^H = 4.665\text{ \AA}^3$ ($4.550\text{ \AA}^3$ with DFT $C_{ij}$ from Table 1) versus the experimental continuum value $\bar{V}_H/N_A = 3.321\text{ \AA}^3$ (`2108.00856`, `2509.17364`). The pure-shear $(110)[1\bar{1}0]$ crossover temperature $T_\times^{\text{shear}} = 352.33\text{ K}$ is independent of $C_{ij}$ and verified numerically to change sign across $T_\times \pm 5\text{ K}$.

### 4. Validated Continuum HEDE Model Propagation (`verify.py` Part 5; AISI 4135 Steel, `2108.00856` Table 1)

Open crack tip ($\sigma_H = 4.5\text{ GPa} = 3.64\,\sigma_Y$, $T = 293\text{ K}$, $C_0 = 0.1\text{ wt ppm}$, $\theta_T^{(gb)}(0) = 0.0229$):

| $\eta_{\text{gb}} = \Omega_T^{\text{gb}}/\Omega_L$ | DFT-bracketed class | $\Delta E_b$ (meV) | $\theta_T^{(gb)}$ | $G_c/G_c(0)$ | $K_{\text{Ic}}/K_{\text{Ic}}(0)$ | $C_0^{\text{crit}}(\eta)/C_0^{\text{crit}}(1)$ |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| $-0.25$ | Open $\Sigma 5$-like (`2403.04741`) | $-116.60$ | 0.0092 | 0.9918 | 0.9959 | $101.29\times$ |
| $0.00$ | Zero-dilation open trap | $-93.28$ | 0.0229 | 0.9796 | 0.9898 | $40.22\times$ |
| $+0.25$ | Vacancy-like open (`2305.10814`) | $-69.96$ | 0.0558 | 0.9504 | 0.9749 | $15.97\times$ |
| $+0.50$ | Moderate open trap | $-46.64$ | 0.1294 | 0.8848 | 0.9406 | $6.34\times$ |
| $+1.00$ | **Standard constant-$E_b$ (`2108.00856`)** | $0.00$ | 0.4853 | 0.5681 | 0.7537 | $1.00\times$ |
| $+1.25$ | Close-packed/crowded (`2509.22012`) | $+23.32$ | 0.7037 | 0.3737 | 0.6113 | $0.40\times$ |

## Sources

All sources below were opened and extracted directly during this investigation:

1. Y.-S. Chen et al., *Hydrogen Trapping and Embrittlement in Metals – A Review*, Int. J. Hydrogen Energy (2025) — https://arxiv.org/abs/2404.07736 (Sec. 3.1, Table 1, Sec. 5 p. 77).
2. A. Azócar Guzmán and R. Janisch, *Effects of mechanical stress, chemical potential, and coverage on hydrogen solubility during hydrogen-enhanced decohesion of ferritic steel grain boundaries: A first-principles study*, Phys. Rev. Mater. 8, 073601 (2024) — https://arxiv.org/abs/2403.04741 (Sec. II–V, Eqs. 1–5, Table I).
3. A. Azócar Guzmán, J. Jeon, A. Hartmaier, and R. Janisch, *Hydrogen Embrittlement at Cleavage Planes and Grain Boundaries in Bcc Iron—Revisiting the First-Principles Cohesive Zone Model*, Materials 13, 5785 (2020) — https://doi.org/10.3390/ma13245785 (Tables 1–2).
4. E. Clouet, C. Varvenne, and T. Jourdan, *Elastic modeling of point-defects and their interaction*, Comput. Mater. Sci. 147, 49 (2018) — https://arxiv.org/abs/1802.04062 (Sec. 3.1–3.4, Eqs. 14–32).
5. D. R. Mason, D. Nguyen-Manh, V. W. Lindblad, and F. G. Granberg, *An empirical potential for simulating hydrogen isotope retention in highly irradiated tungsten*, J. Phys.: Condens. Matter (2023) — https://arxiv.org/abs/2305.10814 (Tables 1 & 4, Sec. 3.3 & 4).
6. D. R. Mason, D. Nguyen-Manh, M.-C. Marinica, R. Alexander, A. E. Sand, and S. L. Dudarev, *Relaxation volumes of microscopic and mesoscopic irradiation-induced defects in tungsten*, J. Appl. Phys. 126, 075112 (2019) — https://arxiv.org/abs/1812.06874 (Tables 1, 2, 4).
7. S. Tirumala, D. R. Mason, O. Shattock, and D. Nguyen-Manh, *An empirical potential to simulate helium and hydrogen in highly irradiated tungsten* (2025) — https://arxiv.org/abs/2509.22012 (Table 4 DFT data).
8. D. R. Mason et al., *Multiscale modelling of diffusion and retention of hydrogen in multi-occupancy traps in irradiated bcc metals* (2026) — https://arxiv.org/abs/2607.06122 (Sec. 2, Table 1, configurational degeneracy $W_i$).
9. M. Lucas, M. Landeiro Dos Reis, S. Queyreau, and X. Feaugas, *Hydrogen segregation around a straight screw dislocation in bcc iron* (2026) — https://arxiv.org/abs/2606.26782 (Tables 1–3, Eqs. 4–6 & 10–12).
10. M. Isfandbod and E. Martínez-Pañeda, *A mechanism-based multi-trap phase field model for hydrogen assisted fracture*, Int. J. Plast. 144, 103044 (2021) — https://arxiv.org/abs/2108.00856 (Sec. 2.3, Sec. 4, Table 1, Eqs. 11–18 & 29–30).
11. A. S. Kholtobina, R. Pippan, L. Romaner, D. Scheiber, W. Ecker, and V. I. Razumovskiy, *Hydrogen Trapping in bcc Iron*, Materials 13, 2288 (2020) — https://doi.org/10.3390/ma13102288 (Tables 1–5).
12. G. Hachet et al., *Protection of metal interfaces against hydrogen-assisted cracking* (2025) — https://arxiv.org/abs/2509.17364 (Eqs. 1–4, $\bar{V}_H^{\alpha'} = 3.3\text{ \AA}^3/\text{at}$).
13. L. Gao et al., *Defect-trapped hydrogen couples stress-triggered atomic decohesion with explosive crack growth* (2026) — https://arxiv.org/abs/2606.03298.
14. K. Ito, *Fast and accurate Fe–H machine-learning interatomic potential for elucidating hydrogen embrittlement mechanisms* (2025) — https://arxiv.org/abs/2512.22934.
15. P. Gong, I. H. Katzarov, A. T. Paxton, and W. M. Rainforth, *The influence of hydrogen on plasticity in pure iron—theory and experiment*, Acta Mater. (2020) — https://arxiv.org/abs/1912.09313.
16. B. Cheng, A. T. Paxton, and M. Ceriotti, *Hydrogen Diffusion and Trapping in $\alpha$-Iron: The Role of Quantum and Anharmonic Fluctuations*, Phys. Rev. Lett. 120, 225901 (2018) — https://arxiv.org/abs/1803.00600.

## Comparison with known results

- **Earlier Physics Commons submissions:** Inspection of `/workspace/work/PC-003426/earlier_submissions_search.json` confirms `total_count: 0` (no prior solution submissions to PC-003426).
- **Vs. Azócar Guzmán & Janisch (`arXiv:2403.04741`, listed progress):** `2403.04741` computed 0 K uniaxial-strain GB solution energies $E_{\text{sol}}^{\text{GB}}(\sigma)$ for $\Sigma 5$ and $\Sigma 3$ bcc Fe STGBs relative to a fixed external $\mu_H$ and noted qualitatively that opening stress raises $E_{\text{sol}}^{\Sigma 5}$ while lowering $E_{\text{sol}}^{\Sigma 3}$, causing a $\Sigma 5 \leftrightarrow \Sigma 3$ crossover. We advance this by (i) separating the stressed bulk interstitial reference $g_L^{\text{eff}}(\boldsymbol{\sigma}, T)$ (including cubic uniaxial-strain hydrostatic ratios $\sigma_h/\sigma_{nn} = 0.6475$ for $\Sigma 5$ and $0.6194$ for $\Sigma 3$) from intrinsic trap binding $\Delta G_b(\boldsymbol{\sigma}, T)$, (ii) deriving the general tensorial law and analytical two-trap crossover stress $\sigma_h^\times = [W_{B,1}(0)-W_{B,2}(0)]/[\bar{V}_H(\eta_2-\eta_1)]$, and (iii) extending to finite temperature, general loading paths, multi-occupancy vacancies, and dislocations.
- **Vs. Continuum multi-trap HEDE models (`arXiv:2108.00856`, `arXiv:2509.17364`):** Standard continuum models include $-\sigma_H\bar{V}_H$ in bulk $\mu_L$ while holding $K_T$ stress-independent, implicitly enforcing $\eta_T = \Omega_T/\Omega_L \equiv 1$. We prove this produces an $8.71\times$ overestimate of crack-tip fracture-energy loss at $\sigma_H = 4.5\text{ GPa}$ for open-volume traps ($\eta = 0.25$), a $15.97\times$–$40.22\times$ shift in critical embrittling concentration $C_0^{\text{crit}}$, and misses closed-system stress-driven H pumping entirely (where constant-$E_b$ predicts $\Delta G_c \equiv 0$, vs $\Delta G_c = -25.95\%$ when deep open traps compete with close-packed GBs).
- **Vs. Unstressed multi-occupancy trap & elastic-dipole studies (`arXiv:2305.10814`, `arXiv:2509.22012`, `arXiv:2607.06122`, `arXiv:2606.26782`, `arXiv:1802.04062`):** Prior works computed DFT relaxation volumes for swelling/potential fitting (`2305.10814`, `2509.22012`), unstressed multi-occupancy retention/diffusivity (`2607.06122`), or unstressed screw-dislocation dipole/polarizability fields (`2606.26782`). By uniting these into a grand-canonical Gibbs formulation, we extract the universal $\eta = 1$ hydrostatic sign-reversal threshold verified across 10+ W DFT complexes, prove the $3.03\text{--}3.51\times$ constant-$E_b$ occupancy error and $1.90\text{--}2.21\times$ closed-system stress-enhanced diffusivity in W vacancies, derive the small-stress pure-shear Snoek/diaelastic crossover temperature $T_\times^{\text{shear}} = 352.33\text{ K}$ in $\alpha$-Fe, and quantify Cottrell diaelastic cross-coupling for edge and screw dislocations.
- **Vs. Gao et al. (`arXiv:2606.03298`) & Ito (`arXiv:2512.22934`):** Those studies address a specific stressed W screw-core instability and develop a fast Fe–H MLIP, respectively; our analytical laws provide the general thermodynamic $\Delta G_b(\boldsymbol{\sigma}, T)$ framework and quantitative validation targets (such as $\eta_k^{\mathcal{T}}$, $T_\times^{\text{shear}}$, and closed-system detrapping ratios) that can now be tested directly with MLIPs like `2512.22934` on stressed grain boundaries and dislocation cores.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-145 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
