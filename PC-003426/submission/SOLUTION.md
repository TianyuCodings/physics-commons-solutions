## Result

We establish a unified grand-canonical Gibbs framework for the stress-dependent hydrogen trap binding free energy $\Delta G_b(\boldsymbol{\sigma}, T)$ in metallic hosts under arbitrary Cauchy stress tensors $\boldsymbol{\sigma}$, derive a three-way thermodynamic decomposition separating bulk solubility, intrinsic binding, and site-multiplicity/structural changes along general loading paths, and evaluate the theory quantitatively using published DFT and atomistic parameters for **bcc tungsten (W)** and **bcc $\alpha$-iron (Fe)** alongside a parametric sensitivity study in a validated continuum multi-trap HEDE fracture model for **AISI 4135 steel**.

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
where $\Delta\boldsymbol{\Omega}_{\text{add},k}^{\mathcal{T}} \equiv \boldsymbol{\Omega}_{\text{rel}}(\mathcal{T}H_k) - \boldsymbol{\Omega}_{\text{rel}}(\mathcal{T}H_{k-1})$ is the incremental defect relaxation-volume tensor, $\boldsymbol{\Omega}_L^{(\nu)} = \mathbf{S}:\mathbf{P}_L^{(\nu)}$ is the bulk interstitial relaxation-volume tensor for crystallographic variant $\nu \in \{1,\dots,m_L\}$ (with invariant trace $\Omega_L^{\text{iso}}$), $\boldsymbol{\mathcal{A}} = \mathbf{S}:\boldsymbol{\alpha}:\mathbf{S}$ is the stress-form diaelastic polarizability obtained by dilute-limit Legendre transformation of the quadratic Helmholtz defect functional, and
$$
\Delta g_L^{\text{Snoek}}(\boldsymbol{\sigma}, T) = -k_B T \ln\!\left[\frac{1}{m_L}\sum_{\nu=1}^{m_L} \exp\!\bigl(\beta\,\boldsymbol{\sigma}:\boldsymbol{\Omega}_L^{\text{dev},(\nu)}\bigr)\right] \le 0
$$
is the bulk orientational degeneracy-lifting (Snoek) free energy (strictly non-positive by Jensen's inequality).

### 2. Hydrostatic Sign-Reversal Criterion & Quantitative DFT Results in BCC Tungsten

Under hydrostatic stress $\boldsymbol{\sigma} = \sigma_h \mathbf{I}$, the linear binding-stress slope is controlled by the dimensionless incremental trap-to-bulk relaxation volume ratio $\eta_k^{\mathcal{T}} \equiv \Delta\Omega_{\text{add},k}^{\mathcal{T}} / \Omega_L^{\text{iso}}$:
$$
\frac{\partial \Delta G_{b,k}}{\partial \sigma_h}\bigg|_{\sigma_h=0} = \Delta\Omega_{\text{add},k}^{\mathcal{T}} - \Omega_L^{\text{iso}} = \Omega_L^{\text{iso}}\bigl(\eta_k^{\mathcal{T}} - 1\bigr).
$$
Within the linear elastic regime, hydrostatic tension ($\sigma_h > 0$) **weakens** intrinsic trap binding whenever $\eta_k^{\mathcal{T}} < 1$ (open-volume traps) and **strengthens** it whenever $\eta_k^{\mathcal{T}} > 1$ (over-constrained/crowded traps). Evaluated directly from published VASP DFT relaxation-volume tables for bcc W (`arXiv:2305.10814` Tables 1 & 4; `arXiv:2509.22012` Table 4):

- **Monovacancy $VH_1\dots VH_6$ (`arXiv:2305.10814`, $\Omega_L = 0.15\,\Omega_0 = 2.4255\text{ \AA}^3$):** Every occupancy state satisfies $\eta_n \in [0.233, 0.533] < 1$, so hydrostatic tension weakens binding across all 6 steps at $-7.06\text{ meV/GPa}$ ($n=1$) and $-11.20$ to $-11.61\text{ meV/GPa}$ ($n=2\dots 6$), with cumulative 6H slope $-64.09\text{ meV/GPa}$. At $\sigma_h = 5\text{ GPa}$, the $VH_5 \leftrightarrow VH_6$ binding energy drops from $0.320\text{ eV}$ to $0.264\text{ eV}$ ($-17.5\%$, increasing the critical bulk H fraction $x_L^{\text{crit}}$ at $300\text{ K}$ by $8.73\times$), and at $10\text{ GPa}$ drops to $0.208\text{ eV}$ ($-35.0\%$).
- **Self-interstitial crowdion $iH$ (`arXiv:2305.10814`):** $\Delta\Omega_{\text{add}} = +0.149\,\Omega_0$ ($\eta = 0.993$), yielding a nearly stress-invariant binding slope of $-0.101\text{ meV/GPa}$.
- **Explicit sign reversal with trap crowding (`arXiv:2509.22012` Table 4, $\Omega_L = 0.18\,\Omega_0$):** Open vacancies weaken under tension ($V\to VH_1$: $\eta = 0.278$, $-13.12\text{ meV/GPa}$; $V\text{He}_1 H_{0\to 3}$: $\eta = 0.500\text{--}0.667$, $-6.06$ to $-9.08\text{ meV/GPa}$), $V\text{He}_2 H_1 \to V\text{He}_2 H_2$ sits at the neutral boundary ($\eta = 1.000$, $0.00\text{ meV/GPa}$), and crowded complexes cross $\eta = 1$ to **strengthen** under tension ($V\text{He}_1 H_3 \to V\text{He}_1 H_4$: $\eta = 1.111$, $+2.02\text{ meV/GPa}$; $V\text{He}_3 \to V\text{He}_3 H_1$: $\eta = 1.278$, $+5.05\text{ meV/GPa}$; interstitial $\text{He}_1 \to \text{He}_1 H_1$: $\eta = 1.278$, $+5.05\text{ meV/GPa}$).

### 3. Three-Way Thermodynamic Decomposition Along Loading Paths (Open vs. Closed Systems)

For any multi-occupancy trap at fixed $(T, \mu_H)$, the mean occupancy $\langle n\rangle$ and total trapped concentration $C_T = \rho_{\mathcal{T}}\langle n\rangle$ satisfy the differential covariance identity (proved algebraically within the grand-canonical model)
$$
\frac{\partial \langle n \rangle}{\partial \sigma_{ij}}\bigg|_{T,\mu_H}
= \underbrace{\beta\,\mathrm{Var}(n)\,\overline{\Omega}^{\text{eff}}_{L,ij}}_{\text{(I) Bulk solubility shift}}
+ \underbrace{\beta\,\mathrm{Cov}\!\left(n,\, \frac{\partial B_n}{\partial \sigma_{ij}}\right)}_{\text{(II) Intrinsic binding shift}}
+ \underbrace{\mathrm{Cov}\!\left(n,\, \frac{\partial \ln g_n}{\partial \sigma_{ij}}\right) + \Delta_{\text{struct}}\langle n \rangle}_{\text{(III) Site multiplicity / structure}},
$$
which integrates along any loading path $\boldsymbol{\sigma}(s)$ ($s\in[0,1]$) with zero analytical remainder. Key quantitative findings for bcc W DFT monovacancies:

- **Open W monovacancies ($\sigma_h: 0 \to 5\text{ GPa}$, fixed $\mu_H$):** At $T = 600\text{ K}$ ($x_L(0) = 10^{-6}$), the occupancy change is $\Delta\langle n\rangle = +0.0836 = \underbrace{+0.3380}_{\text{(I) sol}} \underbrace{-0.2544}_{\text{(II) bind}}$; intrinsic binding weakening cancels **$75.3\%$** of the bulk-solubility gain. Standard stress-independent-$E_b$ Oriani theory omits Term (II), overestimating $\Delta\langle n\rangle$ by **$3.03\times$** ($+0.2536$ vs $+0.0836$; $2.68\text{--}3.35\times$ across $W_5=6$, ZPE, and $\Omega_L=0.18\,\Omega_0$ sensitivity checks) and underestimating $\mathrm{Var}(n)$ by $2.08\times$ ($0.1017$ vs $0.2119$). At $T = 1000\text{ K}$ ($x_L(0)=10^{-5}$), cancellation is $75.7\%$ and constant-$E_b$ overestimates $\Delta\langle n\rangle$ by **$3.51\times$**. If vacancies equilibrate at sources/sinks (Term III, $\Omega_v^{\text{form}} = \Omega_0 + \Omega_{\text{rel}}^v = +0.68\,\Omega_0$), $\rho_v$ increases by $762.6\times$ ($600\text{ K}$) and $53.6\times$ ($1000\text{ K}$), dominating $\ln[C_T(5\text{ GPa})/C_T(0)]$.
- **Closed-System Cancellation Theorem (fixed $C_H^{\text{tot}}$):** Under uniform stress in a closed specimen, Term (I) **cancels identically**; a constant-$E_b$, fixed-structure model predicts identically zero redistribution ($\Delta x_L = \Delta\langle n_\alpha\rangle = 0$). In contrast, DFT stress-dependent W vacancy binding ($\rho_v = 10^{-4}$, $C_{\text{tot}}/\rho_v = 5.1$, $300\text{ K}$) drives **stress-induced detrapping** into mobile bulk H: $x_L$ increases by **$1.95\times$** at $5\text{ GPa}$ ($2.21\times$ at $10\text{ GPa}$), raising both the MSD effective diffusivity $D_{\text{eff}}/D_0$ ($1.95\times$) and the transient variance diffusivity $\tilde{D}_{\text{eff}}/D_0$ ($1.90\times$ at $5\text{ GPa}$, $2.14\times$ at $10\text{ GPa}$).

### 4. Anisotropic Loading Paths, $\langle 111\rangle$-Frame Dislocation Diaelastic Coupling & Core Reconstruction in BCC $\alpha$-Fe

Using the published $\alpha$-Fe elastic constants ($C_{11} = 296, C_{12} = 147, C_{44} = 96\text{ GPa}$), tetragonal H dipole tensor ($p_1 = 5.87\text{ eV}, p_2 = 5.44\text{ eV}$), and cube-axis diaelastic polarizability ($\alpha_{11} = 7.52, \alpha_{12} = 9.55, \alpha_{44} = -9.08\text{ eV}$) from Lucas et al. (`arXiv:2606.26782`):

- **Crystallographic anisotropy at fixed $\sigma_h$:** At $5\text{ GPa}$ uniaxial tension ($\sigma_h = 1.67\text{ GPa}$, $300\text{ K}$), rotating the tensile axis from $[100]$ to $[111]$ shifts $g_L^{\text{eff}}$ by **$+4.176\text{ meV}$** ($-48.921\text{ meV}$ vs $-44.745\text{ meV}$) via combined Snoek variant splitting ($-0.833\text{ meV}$ for $[100]$ vs $0$ for $[111]$) and shear diaelastic stiffening ($+0.443\text{ meV}$ vs $+3.787\text{ meV}$).
- **Nonzero pure-shear response ($\sigma_h = 0$) & temperature crossover:** Pure $(100)[010]$ shear ($\tau = 5\text{ GPa}$) destabilizes bulk H by **$+12.316\text{ meV}$** ($+10.698\text{ meV}$ with DFT $C_{ij}$), purely from $\alpha_{44} < 0$. Pure $(110)[1\bar{1}0]$ shear exhibits a competition between Snoek variant stabilization ($\propto -\tau^2/T$) and tetragonal diaelastic stiffening ($\propto +\tau^2$) with an elastic-constant-independent small-stress crossover temperature
  $$
  T_\times^{\text{shear}} = \frac{(p_1 - p_2)^2}{3 k_B (\alpha_{12} - \alpha_{11})} = 352.33\text{ K}.
  $$
- **Dislocation Cottrell coupling in the $\langle 111\rangle$ dislocation frame & EC$\leftrightarrow$HC core transition:** Outside the dislocation core, linear dipole superposition cancels $-\boldsymbol{\Omega}^0:\boldsymbol{\sigma}^{\text{ext}}$ identically (establishing $\eta_d^{\text{Cott}} = 1$ at linear order in $\sigma_h$); the leading stress dependence of Cottrell binding is the diaelastic cross-coupling $\delta(\Delta G_b^{\text{Cott}}) = \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}):\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}$:
  - **$\frac{1}{2}[111]$ screw dislocation under resolved shear $\tau_{\text{ext}}$:** Rotating both 4th-rank tensors $\mathbf{C}$ and $\boldsymbol{\alpha}$ into the right-handed $\langle 111\rangle$ dislocation frame ($\hat{\mathbf{e}}_1 = \frac{1}{\sqrt{2}}[1\bar{1}0]$, $\hat{\mathbf{e}}_2 = \frac{1}{\sqrt{6}}[11\bar{2}]$, $\hat{\mathbf{e}}_3 = \frac{1}{\sqrt{3}}[111]$) introduces nonzero trigonal shear-normal couplings ($C'_{14} = -10.135\text{ GPa}$, $\alpha'_{14} = +3.802\text{ eV}$, $S'_{14} = +7.086\times 10^{-4}\text{ GPa}^{-1}$ alongside $C'_{44} = 81.667\text{ GPa}$, $\alpha'_{44} = -3.703\text{ eV}$, $S'_{44} = 0.012421\text{ GPa}^{-1}$). Contracting the **full rotated tensors** with the Volterra screw shear strain $\gamma_{\theta z} = b/(2\pi r)$ and applied resolved shear $\tau_{\text{ext}}$ yields the rotationally invariant modulation
    $$
    \delta(\Delta G_b^{\text{screw}}) = \gamma_{\theta z}\,\tau_{\text{ext}}\,\kappa_{\langle 111\rangle}\cos(\theta - \phi),
    \qquad
    \kappa_{\langle 111\rangle} \equiv \alpha'_{44}S'_{44} + 2\alpha'_{14}S'_{14} = \frac{2}{3}\frac{\alpha_{11}-\alpha_{12}}{C_{11}-C_{12}} + \frac{1}{3}\frac{\alpha_{44}}{C_{44}} = -0.040611\text{ eV/GPa}.
    $$
    At $r = 2b$ ($\gamma_{\theta z} = 1/(4\pi) = 0.07958$) and $\tau_{\text{ext}} = 1.0\text{ GPa}$, the shear modulation amplitude is **$\pm 3.232\text{ meV}$** ($\pm 1.616\text{ meV}$ at $0.5\text{ GPa}$; $\pm 3.076\text{ meV}$ using DFT $C_{ij} = 299, 153, 103\text{ GPa}$). Replacing the isotropic Volterra shear strain with the full cubic-anisotropic Stroh $\frac{1}{2}[111]$ screw strain field gives **$\pm 3.119\text{ meV}$** for resolved shear on $(11\bar{2})$ ($-3.5\%$), **$\pm 2.900\text{ meV}$** on $(1\bar{1}0)$ ($-10.3\%$), and a small anisotropic 3-fold hydrostatic modulation of **$\pm 0.342\text{ meV}$** at $\sigma_h = 3\text{ GPa}$.
  - **$\frac{1}{2}[111](\bar{1}10)$ edge dislocation under hydrostatic stress $\sigma_h = 3\text{ GPa}$:** Bulk softening ($\alpha_h = \alpha_{11}+2\alpha_{12} = +26.62\text{ eV}$) strengthens Cottrell binding at $r = 2b$ by **$+6.155\text{ meV}$** ($+2.28\%$) for isotropic Volterra dilatation ($\nu = 0.30$) and **$+5.984\text{ meV}$** ($+2.31\%$, corresponding to $\eta_d^{\text{eff}} = 1.069$) using the full cubic-anisotropic Stroh $\frac{1}{2}[111](\bar{1}10)$ edge strain field.
  - **Screw-core EC$\leftrightarrow$HC transition:** Grand-canonical competition between Easy Core and Hard Core (`arXiv:2606.26782` Tables 1–3; `arXiv:1304.0602`) at the unstressed core-energy difference $\Delta E_{\text{HC-EC}} = 40\text{ meV}/b$ yields a structural switching threshold at $x_L^{\text{crit}} = 261\text{--}567\text{ appm}$ ($300\text{ K}$) with an abrupt occupancy jump of $+0.53\text{--}0.64\text{ H}/b$.

### 5. Parametric Embrittlement Sensitivity in a Validated Continuum HEDE Model (AISI 4135 Steel)

We propagate the stress-dependent Oriani law into the continuum multi-trap HEDE fracture model of Isfandbod & Martínez-Pañeda (`arXiv:2108.00856` Table 1 & Eq. 29: AISI 4135 steel, $\sigma_Y = 1235\text{ MPa}$, $\bar{V}_H = 2.0\times 10^{-6}\text{ m}^3/\text{mol}$, $W_B^{(gb)} = -24.7\text{ kJ/mol}$, $W_B^{(d)} = -35.2\text{ kJ/mol}$, $N_T^{(gb)} = N_T^{(d)}(0) = 5.06\times 10^{25}\text{ sites/m}^3$, $\chi = 0.89$, $T = 293\text{ K}$). Because direct DFT or experimental trap volume ratios $\eta_{\text{gb}} = \Omega_T^{\text{gb}}/\Omega_L$ and dislocation-core ratios $\eta_d^{\text{core}}$ are **not yet tabulated for these AISI 4135 steel traps**, all $\eta \neq 1$ evaluations below are **hypothetical parametric sensitivity cases** (sweeping $\eta$ across a range qualitatively motivated by the opposite stress signs of open $\Sigma 5$ vs. close-packed $\Sigma 3$ bcc Fe STGBs in `arXiv:2403.04741` and quantitatively bounded by bcc-W DFT complexes $\eta \in [0.23, 1.28]$ in `arXiv:2305.10814`/`2509.22012`), rather than a proven damage overestimate for AISI 4135 steel:

- **Open crack-tip parametric sensitivity ($\sigma_H = 4.5\text{ GPa} = 3.64\,\sigma_Y$, $C_0 = 0.1\text{ wt ppm}$):** The standard constant-$E_b$ baseline of `arXiv:2108.00856` ($\eta_{\text{gb}} \equiv 1$) predicts $\theta_T^{(gb)} = 0.4853$, $G_c/G_c(0) = 0.5681$ ($43.19\%$ fracture-energy drop, $K_{\text{Ic}}/K_{\text{Ic}}(0) = 0.7537$), and $C_0^{\text{crit}} = 0.1360\text{ wt ppm}$ for $50\%$ $G_c$ loss. Departures from $\eta_{\text{gb}} = 1$ shift the critical environmental concentration exponentially according to $C_0^{\text{crit}}(\eta_{\text{gb}})/C_0^{\text{crit}}(1) = \exp[(1 - \eta_{\text{gb}})\bar{V}_H\sigma_H/RT]$ (with $\bar{V}_H\sigma_H/RT = 3.6944$):
  - Under hypothetical open-volume GB assumptions ($\eta_{\text{gb}} < 1$), predicted fracture-energy loss drops substantially: at $\eta_{\text{gb}} = 0.50$, $\Delta E_b = -46.64\text{ meV}$, the $G_c$ drop falls to $11.52\%$ ($G_c/G_c(0) = 0.8848$, $3.75\times$ smaller than the baseline, $C_0^{\text{crit}} = 0.862\text{ ppm}$, $6.34\times$ higher); at $\eta_{\text{gb}} = 0.25$, $\Delta E_b = -69.96\text{ meV}$, the $G_c$ drop falls to $4.96\%$ ($G_c/G_c(0) = 0.9504$, $8.71\times$ smaller, $C_0^{\text{crit}} = 2.171\text{ ppm}$, $15.97\times$ higher).
  - Conversely, under a hypothetical close-packed/crowded GB assumption ($\eta_{\text{gb}} = 1.25$), $\Delta E_b = +23.32\text{ meV}$ and the $G_c$ drop **increases** to **$62.63\%$** ($G_c/G_c(0) = 0.3737$, $1.45\times$ larger than baseline, $C_0^{\text{crit}} = 0.0540\text{ ppm}$, $0.40\times$). Thus the standard constant-$E_b$ assumption ($\eta_{\text{gb}} \equiv 1$) can either overestimate or underestimate embrittlement by an order of magnitude depending on whether the fracture-controlling GBs have $\eta_{\text{gb}} < 1$ or $\eta_{\text{gb}} > 1$.
- **Closed pre-charged specimen under fast loading ($\sigma_H = 0 \to 4.5\text{ GPa}$, $C_L(0) = 0.5\text{ wt ppm}$, $C_{\text{tot}} = 11.28\text{ wt ppm}$, unstressed $G_c/G_c(0) = 0.9066$):**
  - *Consistent Cottrell-dislocation baseline ($\eta_d = 1.00$ held fixed for the $35.2\text{ kJ/mol}$ dislocation trap across all $\eta_{\text{gb}}$, grounded in the linear-elastic Cottrell result of Sec. 2):* Constant-$E_b$ ($\eta_{\text{gb}} = 1.00, \eta_d = 1.00$) predicts identically zero change ($\Delta[G_c/G_c(0)] = 0$). For a hypothetical open GB ($\eta_{\text{gb}} = 0.25, \eta_d = 1.00$), tension depletes the GB ($\theta_{\text{gb}}: 0.1049 \to 0.0141$) and raises $G_c/G_c(0)$ to $0.9875$ ($\Delta[G_c/G_c(0)] = +0.0809$). Even against a fixed Cottrell dislocation ($\eta_d = 1.00$), a hypothetical close-packed GB ($\eta_{\text{gb}} = 1.25$) draws H from dislocations ($\theta_d: 0.8972 \to 0.8533$) and lattice ($C_L: 0.500 \to 0.333\text{ ppm}$) onto the GB ($\theta_{\text{gb}}: 0.1049 \to 0.1644$), lowering $G_c/G_c(0)$ to **$0.8537$** ($\Delta[G_c/G_c(0)] = -0.0529$).
  - *Two-parameter sensitivity to unmeasured dislocation-core / competing deep-trap volume ratio ($\eta_d \in \{1.00, 0.50, 0.25\}$):* Because `arXiv:2108.00856` does not resolve whether the empirical $35.2\text{ kJ/mol}$ trap behaves as a Cottrell atmosphere ($\eta_d \approx 1$) or an open-volume core/defect trap ($\eta_d < 1$), sweeping $\eta_d$ systematically shows that closed-system GB enrichment intensifies with $\eta_{\text{gb}} - \eta_d$: at $(\eta_{\text{gb}} = 1.25, \eta_d = 0.50)$, $G_c/G_c(0)$ drops to $0.7275$ ($\Delta[G_c/G_c(0)] = -0.1791$); at the extreme open-deep-trap corner $(\eta_{\text{gb}} = 1.25, \eta_d = 0.25)$ (analogous to vacancy-like open traps with bcc-W $\eta \approx 0.25$ competing with close-packed GBs), $G_c/G_c(0)$ drops to $0.6471$ ($\Delta[G_c/G_c(0)] = -0.2595$) with zero external H ingress; whereas if both traps are equally open ($\eta_{\text{gb}} = \eta_d = 0.25$), both detrap into the lattice ($C_L: 0.500 \to 2.772\text{ ppm}$, $5.54\times$) and $G_c/G_c(0)$ rises to $0.9652$. Two competing traps invert their binding order at the linear-order crossover stress $\sigma_h^\times = [W_{B,1}(0) - W_{B,2}(0)] / [\bar{V}_H(\eta_2 - \eta_1)]$ ($21.00$, $7.00$, and $5.25\text{ GPa}$ for $\Delta\eta = 0.25, 0.75, 1.00$ at $W_{B,1}=35.2, W_{B,2}=24.7\text{ kJ/mol}$).

## Claim

partial result

We deliver a grand-canonical elastic-thermodynamic formulation of stress-dependent hydrogen trap binding strength $\Delta G_b(\boldsymbol{\sigma}, T)$, an algebraically proved three-way thermodynamic decomposition separating bulk solubility, intrinsic binding, and site-multiplicity/structural changes along general loading paths, DFT-grounded quantitative predictions for multi-occupancy vacancies/complexes in bcc W, rotationally invariant $\langle 111\rangle$-frame diaelastic and anisotropic Stroh dislocation coupling in bcc $\alpha$-Fe, and a transparent parametric sensitivity analysis in a validated continuum multi-trap HEDE fracture model for AISI 4135 steel. We classify this as a **partial result** rather than a full solution because (i) our elastic expansion applies within the linear-plus-diaelastic regime ($\sigma \lesssim 5\text{ GPa}$, $\varepsilon \lesssim 2\%$) and excludes finite-strain anharmonic bond-rupture regimes near ideal cleavage, (ii) direct DFT or experimental relaxation-volume tensors $\boldsymbol{\Omega}_{\text{add}}$ and diaelastic tensors $\boldsymbol{\alpha}$ for stressed bcc Fe grain boundaries and dislocation cores (including the specific $24.7$ and $35.2\text{ kJ/mol}$ traps of AISI 4135 steel) are not yet tabulated in the published literature—so Result Sec. 5 quantifies model sensitivity to hypothetical $\eta_{\text{gb}}$ and $\eta_d$ rather than asserting a proven steel-specific damage error—and (iii) matched new laboratory mechanical experiments under controlled triaxiality are outside our computational scope.

## Which open part

This work directly addresses the central open questions of **PC-003426** (posed in Chen et al., `arXiv:2404.07736`, Sec. 5, p. 77):

1. **General tensorial law for $\Delta G_b(\boldsymbol{\sigma}, T)$:** Whereas `arXiv:2403.04741` computed 0 K uniaxial-strain GB solution energies relative to a fixed external $\mu_H$ without subtracting the stressed bulk NILS reference, and `arXiv:2606.03298` treated a stressed W dislocation-core decohesion instability, no prior study formulated a unified grand-canonical law combining relaxation-volume mismatch $\Delta\boldsymbol{\Omega}$, bulk crystallographic Snoek degeneracy lifting, Legendre-transformed diaelastic polarizability/dislocation cross-coupling in the proper dislocation frame, and multi-occupancy defect statistics.
2. **Separation of binding, bulk solubility, and trap-number/structure changes:** Standard continuum trapping/HEDE models (`arXiv:2108.00856`, `arXiv:2509.17364`) place stress solely in bulk $\mu_L$ while holding $K_T$ constant—implicitly forcing $\Omega_T \equiv \Omega_L$ ($\eta_T \equiv 1$)—and multi-occupancy trap thermodynamics (`arXiv:2607.06122`) was previously restricted to $\boldsymbol{\sigma} = \mathbf{0}$. Our covariance path-integral decomposition rigorously separates all three contributions in both open (fixed $\mu_H$) and closed (fixed $C_H^{\text{tot}}$) systems.
3. **Sensitivity of continuum HEDE predictions to trap relaxation volumes:** Propagating $\Delta G_b(\boldsymbol{\sigma}, T)$ into the multi-trap HEDE fracture model (`arXiv:2108.00856`) establishes the closed-form critical concentration scaling $C_0^{\text{crit}}(\eta_{\text{gb}})/C_0^{\text{crit}}(1) = \exp[(1-\eta_{\text{gb}})\bar{V}_H\sigma_H/RT]$ and maps the open- and closed-system fracture-energy sensitivity across $(\eta_{\text{gb}}, \eta_d)$, identifying $\eta_{\text{gb}}$ and $\eta_d^{\text{core}}$ as high-leverage targets for future DFT/MLIP calculation.

## Derivation

### 1. Dilute-Limit Legendre Transform & Effective Bulk Interstitial Reference $g_L^{\text{eff}}(\boldsymbol{\sigma}, T)$

Following Clouet, Varvenne, and Jourdan (`arXiv:1802.04062`, Sec. 3.4 & 4.1), the Helmholtz free energy of a crystal of volume $V$ containing a single point defect with permanent elastic dipole $\mathbf{P}^0$ and diaelastic polarizability $\boldsymbol{\alpha}$ ($\alpha_{ijkl} = -V\Delta C_{ijkl}$, positive for elastic softening, sharing the full stiffness symmetry of $C_{ijkl}$) under homogeneous strain $\boldsymbol{\varepsilon}$ is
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
For pure $(110)[1\bar{1}0]$ shear ($\sigma_{11} = -\sigma_{22} = \tau, \sigma_h = 0$), $\Delta g_L^{\text{dia}} = \frac{\alpha_{12}-\alpha_{11}}{(C_{11}-C_{12})^2}\tau^2$ while $\Delta g_L^{\text{Snoek}} = -\frac{(p_1-p_2)^2}{3 k_B T (C_{11}-C_{12})^2}\tau^2 + O(\tau^4)$. The shear stiffness factor $(C_{11}-C_{12})^2$ cancels identically from their sum, yielding the elastic-constant-independent small-stress crossover temperature
$$
T_\times^{\text{shear}} = \frac{(p_1 - p_2)^2}{3 k_B (\alpha_{12} - \alpha_{11})}.
$$

### 2. Multi-Occupancy Trap Binding & Rotationally Invariant Dislocation Cottrell Coupling in the $\langle 111\rangle$ Frame

For a multi-occupancy trap $\mathcal{T}$ holding $n \in \{0, \dots, n_{\max}(\boldsymbol{\sigma})\}$ H atoms (at fixed host-atom count, so the host formation volume cancels identically in $G_n - G_0$), the cumulative binding free energy relative to stressed bulk NILS is $B_n(\boldsymbol{\sigma}, T) \equiv n\,g_L^{\text{eff}}(\boldsymbol{\sigma}, T) - [G_n(\boldsymbol{\sigma}, T) - G_0(\boldsymbol{\sigma}, T)] = \sum_{k=1}^n \Delta G_{b,k}(\boldsymbol{\sigma}, T)$. Under hydrostatic loading $\boldsymbol{\sigma} = \sigma_h\mathbf{I}$ (where $\Delta g_L^{\text{Snoek}} = 0$), keeping linear order in $\sigma_h$ gives
$$
\Delta G_{b,k}(\sigma_h, T) = \Delta G_{b,k}(0, T) + \sigma_h\bigl(\Delta\Omega_{\text{add},k}^{\mathcal{T}} - \Omega_L^{\text{iso}}\bigr) = \Delta G_{b,k}(0, T) + \sigma_h\,\Omega_L^{\text{iso}}(\eta_k^{\mathcal{T}} - 1).
$$

For an elastic-field trap outside a dislocation core (Cottrell atmosphere), the total local strain is $\boldsymbol{\varepsilon}_{\text{tot}}(\mathbf{r}) = \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}) + \boldsymbol{\varepsilon}^{\text{ext}}$ with $\boldsymbol{\varepsilon}^{\text{ext}} = \mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}$ (`arXiv:1802.04062`, Sec. 3.4). Expanding the quadratic interaction energy $E^{\text{int}} = -\mathbf{P}^0:\boldsymbol{\varepsilon}_{\text{tot}} - \frac{1}{2}\boldsymbol{\varepsilon}_{\text{tot}}:\boldsymbol{\alpha}:\boldsymbol{\varepsilon}_{\text{tot}}$ and subtracting the bulk interstitial energy at the same $\boldsymbol{\varepsilon}^{\text{ext}}$ ($\boldsymbol{\varepsilon}^{\text{def}} = \mathbf{0}$) cancels BOTH $-\mathbf{P}^0:\boldsymbol{\varepsilon}^{\text{ext}}$ (giving $\eta_d^{\text{Cott}} = 1$ at linear order) and $-\frac{1}{2}\boldsymbol{\varepsilon}^{\text{ext}}:\boldsymbol{\alpha}:\boldsymbol{\varepsilon}^{\text{ext}}$ identically, leaving the diaelastic cross-coupling law (within the quadratic dipole model, up to orientational degeneracy lifting):
$$
\Delta G_b^{\text{Cottrell}}(\mathbf{r}; \boldsymbol{\sigma}^{\text{ext}}) = \Delta G_b^{\text{Cottrell}}(\mathbf{r}; \mathbf{0}) + \boldsymbol{\varepsilon}^{\text{def}}(\mathbf{r}):\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}.
$$

- **Edge dislocation under hydrostatic stress $\boldsymbol{\sigma}^{\text{ext}} = \sigma_h\mathbf{I}$:** Since $\mathbf{S}:(\sigma_h\mathbf{I}) = \frac{\sigma_h}{3B}\mathbf{I}$ and $\boldsymbol{\alpha}:\mathbf{I} = (\alpha_{11}+2\alpha_{12})\mathbf{I}$ are isotropic scalars in a cubic crystal, the contraction is strictly frame-invariant and depends only on the trace $\varepsilon^{\text{edge}}_{kk}$: $\delta(\Delta G_b^{\text{edge}}) = \frac{\alpha_{11}+2\alpha_{12}}{3B}\varepsilon^{\text{edge}}_{kk}\,\sigma_h$ (with isotropic Volterra dilatation $\varepsilon^{\text{edge}}_{kk} = -\frac{b(1-2\nu)}{2\pi(1-\nu)}\frac{\sin\theta}{r}$, cross-checked against the full cubic-anisotropic Stroh $\frac{1}{2}[111](\bar{1}10)$ edge field).
- **$\frac{1}{2}[111]$ screw dislocation under resolved shear in the $\langle 111\rangle$ dislocation frame:** Because $(C_{11}, C_{12}, C_{44})$ and $(\alpha_{11}, \alpha_{12}, \alpha_{44})$ are **cube-axis** constants, evaluating $\boldsymbol{\varepsilon}^{\text{screw}}:\boldsymbol{\alpha}:\mathbf{S}:\boldsymbol{\sigma}^{\text{ext}}$ for a $[111]$ screw dislocation requires transforming BOTH 4th-rank tensors into the right-handed orthonormal dislocation basis
  $$
  \mathbf{Q} = \begin{pmatrix} \hat{\mathbf{e}}_1^T \\ \hat{\mathbf{e}}_2^T \\ \hat{\mathbf{e}}_3^T \end{pmatrix}
  = \begin{pmatrix} 1/\sqrt{2} & -1/\sqrt{2} & 0 \\ 1/\sqrt{6} & 1/\sqrt{6} & -2/\sqrt{6} \\ 1/\sqrt{3} & 1/\sqrt{3} & 1/\sqrt{3} \end{pmatrix},
  \qquad
  T'_{pqrs} = Q_{pi}Q_{qj}Q_{rk}Q_{sl}\,T_{ijkl}
  \quad (\mathbf{T} \in \{\mathbf{C}, \boldsymbol{\alpha}\}),
  $$
  with $\mathbf{S}' = (\mathbf{C}')^{-1}$ in engineering-strain Voigt notation. In this trigonal $\langle 111\rangle$ frame, any cubic 4th-rank tensor $\mathbf{T}$ acquires shear moduli $T'_{44} = T'_{55} = \frac{1}{3}(T_{11} - T_{12} + T_{44})$, $T'_{66} = \frac{1}{6}(T_{11} - T_{12} + 4T_{44})$, and nonzero shear-normal trigonal couplings $T'_{14} = -T'_{24} = T'_{56} = \frac{\sqrt{2}}{6}(T_{11} - T_{12} - 2T_{44})$. Consequently, an applied pure resolved shear stress $\boldsymbol{\sigma}^{\prime\text{ext}} = (0, 0, 0, \tau\cos\phi, -\tau\sin\phi, 0)^T$ induces both shear strain ($\gamma'_{23} = S'_{44}\tau\cos\phi$, $\gamma'_{13} = -S'_{55}\tau\sin\phi$) and trigonal coupled strains ($\varepsilon'_{11} = -\varepsilon'_{22} = S'_{14}\tau\cos\phi$, $\gamma'_{12} = -S'_{65}\tau\sin\phi$ with $S'_{65} = 2S'_{14}$). Contracting the **full rotated tensors** with the Volterra screw shear strain $\boldsymbol{\varepsilon}^{\prime\text{screw}} = (0, 0, 0, \gamma_{\theta z}\cos\theta, -\gamma_{\theta z}\sin\theta, 0)^T$ ($\gamma_{\theta z} = b/(2\pi r)$) yields
  $$
  \delta(\Delta G_b^{\text{screw}})
  = \gamma_{\theta z}\,\tau\,\Bigl[\bigl(\alpha'_{44}S'_{44} + 2\alpha'_{14}S'_{14}\bigr)\cos\theta\cos\phi + \bigl(\alpha'_{55}S'_{55} + \alpha'_{56}S'_{65}\bigr)\sin\theta\sin\phi\Bigr]
  = \gamma_{\theta z}\,\tau\,\kappa_{\langle 111\rangle}\cos(\theta - \phi).
  $$
  Because $\mathbf{M} = \boldsymbol{\alpha}:\mathbf{S}$ is itself a cubic 4th-rank tensor whose eigenvalues in the tetragonal $E_g$ and cube-shear $T_{2g}$ irreducible representations are $(\alpha_{11}-\alpha_{12})/(C_{11}-C_{12})$ and $\alpha_{44}/C_{44}$, and any shear in the $\langle 111\rangle$ zone decomposes as $\frac{2}{3}E_g + \frac{1}{3}T_{2g}$, both trigonal contractions simplify identically to the closed-form rotationally invariant constant
  $$
  \kappa_{\langle 111\rangle}
  = \alpha'_{44}S'_{44} + 2\alpha'_{14}S'_{14}
  = \alpha'_{55}S'_{55} + \alpha'_{56}S'_{65}
  = \frac{2}{3}\frac{\alpha_{11}-\alpha_{12}}{C_{11}-C_{12}} + \frac{1}{3}\frac{\alpha_{44}}{C_{44}}.
  $$
  Using cube-axis $\alpha_{44}/C_{44}$ directly omits the $\frac{2}{3}E_g$ projection (overpredicting $|\delta\Delta G_b^{\text{screw}}|$ by $2.33\times$ in $\alpha$-Fe), while keeping only $\alpha'_{44}/C'_{44}$ in the $\langle 111\rangle$ frame omits the trigonal $2\alpha'_{14}S'_{14}$ shear-normal coupling (overpredicting by $+11.66\%$). In addition, we solve the full cubic-anisotropic Stroh sextic eigenvalue problem for the $\frac{1}{2}[111]$ screw dislocation (where $C'_{14} \neq 0$ induces non-zero in-plane displacements and a 3-fold hydrostatic dilatation $\varepsilon'_{kk}(r,\theta)$) to verify the small anisotropic-field correction beyond the Volterra shear strain.

### 3. Three-Way Thermodynamic Decomposition (Open & Closed Ensembles)

Expressing the grand-canonical trap state probabilities $y_n(\boldsymbol{\sigma}, \mu_H) = \exp[\Phi_n(\boldsymbol{\sigma}, \mu_H)] / \sum_m \exp[\Phi_m(\boldsymbol{\sigma}, \mu_H)]$ via
$$
\Phi_n(\boldsymbol{\sigma}, \mu_H) = \ln g_n(\boldsymbol{\sigma}) + n \ln \lambda_L(\boldsymbol{\sigma}, \mu_H) + \beta B_n(\boldsymbol{\sigma}, T),
\qquad
\lambda_L(\boldsymbol{\sigma}, \mu_H) \equiv \exp\!\bigl[\beta\bigl(\mu_H - g_L^{\text{eff}}(\boldsymbol{\sigma}, T)\bigr)\bigr],
$$
and differentiating $\langle n \rangle = \sum_n n y_n$ with respect to $\sigma_{ij}$ at fixed $(T, \mu_H)$ yields the covariance identity (at fixed $n_{\max}$, plus discrete jump $\Delta_{\text{struct}}\langle n\rangle$ if $n_{\max}$ or defect core phase switches):
$$
\frac{\partial \langle n \rangle}{\partial \sigma_{ij}}\bigg|_{T,\mu_H}
= \beta\,\mathrm{Var}(n)\,\overline{\Omega}^{\text{eff}}_{L,ij}
+ \beta\,\mathrm{Cov}\!\left(n,\, \frac{\partial B_n}{\partial \sigma_{ij}}\right)
+ \mathrm{Cov}\!\left(n,\, \frac{\partial \ln g_n}{\partial \sigma_{ij}}\right) + \Delta_{\text{struct}}\langle n\rangle,
$$
where $\overline{\Omega}^{\text{eff}}_{L,ij} \equiv -\frac{\partial g_L^{\text{eff}}}{\partial \sigma_{ij}} = \langle \Omega_{L,ij} \rangle_{\text{variants}} + \mathcal{A}_{L,ijkl}\sigma_{kl}$. Integrating along a loading path $\boldsymbol{\sigma}(s) = s\boldsymbol{\sigma}$ ($s \in [0, 1]$) separates finite-load changes in $\langle n\rangle$ (and in $\ln[C_T(\boldsymbol{\sigma})/C_T(\mathbf{0})]$ when $\rho_{\mathcal{T}}(\boldsymbol{\sigma})$ also varies, e.g., thermally equilibrated vacancies with $\frac{d\ln\rho_v}{d\sigma_h} = \beta\Omega_v^{\text{form}} = \beta(\Omega_0 + \Omega_{\text{rel}}^v)$) with zero analytical remainder.

In a **closed system** at fixed total H fraction $C_H^{\text{tot}} = x_L(\boldsymbol{\sigma}, \mu_H) + \sum_\alpha \rho_\alpha \langle n_\alpha\rangle(\boldsymbol{\sigma}, \mu_H)$, differentiating $dC_H^{\text{tot}} = 0$ eliminates $\overline{\Omega}^{\text{eff}}_{L,ij}$ identically:
$$
\frac{\partial \langle n_\alpha \rangle}{\partial \sigma_{ij}}\bigg|_{T, C_H^{\text{tot}}}
= \beta\,\mathrm{Cov}_\alpha\!\left(n_\alpha,\, \frac{\partial B_{n_\alpha}^{(\alpha)}}{\partial \sigma_{ij}}\right)
- \beta\,\mathrm{Var}(n_\alpha)\,\frac{\sum_\gamma \rho_\gamma\,\mathrm{Cov}_\gamma\!\bigl(n_\gamma,\, \partial B_{n_\gamma}^{(\gamma)}/\partial\sigma_{ij}\bigr)}{x_L(1-\theta_L) + \sum_\gamma \rho_\gamma\,\mathrm{Var}(n_\gamma)}
\quad (\text{for fixed } g_n, \rho_\alpha).
$$
Hence if $\partial B_n/\partial\boldsymbol{\sigma} \equiv 0$, $\frac{\partial\langle n_\alpha\rangle}{\partial\sigma_{ij}}\big|_{C_H^{\text{tot}}} \equiv 0$ identically: uniform stress causes **zero** redistribution in standard constant-$E_b$ Oriani theory. Furthermore, extending Mason et al. (`arXiv:2607.06122`) to a time-varying stress field $\boldsymbol{\sigma}(\mathbf{x}, t)$, mass conservation $\partial C_H^{\text{tot}}/\partial t = -\nabla\cdot\mathbf{J}_L$ introduces both the stress-modified retardation factor $\tilde{D}_{\text{eff}}(\boldsymbol{\sigma})/D_0 = [1 + \sum_\alpha \rho_\alpha \mathrm{Var}_\alpha(n_\alpha;\boldsymbol{\sigma})/x_L]^{-1}$ and an explicit mechanochemical detrapping source $\sum_\alpha \rho_\alpha \chi_{\dot{\sigma}}^{(\alpha)}:\dot{\boldsymbol{\sigma}}$ with $\chi_{\dot{\sigma},ij}^{(\alpha)} \equiv \frac{\partial\langle n_\alpha\rangle}{\partial\sigma_{ij}}\big|_{\lambda_L} = \beta\,\mathrm{Cov}_\alpha(n_\alpha, \partial B_{n_\alpha}^{(\alpha)}/\partial\sigma_{ij})$.

### 4. Connection to Grain Boundary Uniaxial-Strain DFT (`arXiv:2403.04741`) & Continuum HEDE (`arXiv:2108.00856`)

In `arXiv:2403.04741`, Eq. (5) computes the GB solution energy $E_{\text{sol}}^{\text{GB}}(\sigma_{nn})$ under uniaxial strain (suppressed lateral Poisson contraction) relative to fixed external $\mu_H$. In cubic elasticity, uniaxial strain $\boldsymbol{\varepsilon} = \varepsilon\,\hat{\mathbf{n}}\otimes\hat{\mathbf{n}}$ along unit GB normal $\hat{\mathbf{n}}$ produces hydrostatic stress $\sigma_h = (B / M_{\hat{\mathbf{n}}})\sigma_{nn}$, where $M_{\hat{\mathbf{n}}} = C_{11} - 2(C_{11}-C_{12}-2C_{44})(n_1^2 n_2^2 + n_2^2 n_3^2 + n_3^2 n_1^2)$, giving $\sigma_h/\sigma_{nn} = 0.6475$ for $\Sigma 5(310)$ and $0.6194$ for $\Sigma 3(112)$ in $\alpha$-Fe. Subtracting the stressed bulk reference $g_L(\sigma) = g_L(0) - \sigma_h\Omega_L$ separates fixed-$\mu_H$ solubility shifts $-\boldsymbol{\sigma}:\boldsymbol{\Omega}_T^{\text{GB}}$ from intrinsic trap binding shifts $\delta(\Delta G_b^{\text{GB}}) = \boldsymbol{\sigma}:(\boldsymbol{\Omega}_T^{\text{GB}} - \boldsymbol{\Omega}_L)$.

For single-occupancy traps in the AISI 4135 steel continuum HEDE model (`arXiv:2108.00856`, Eqs. 11–18, 29), replacing constant $K^{(i)}$ with the thermodynamically consistent stress-dependent Oriani relation gives
$$
\frac{\theta_T^{(i)}(\sigma_H)}{1 - \theta_T^{(i)}(\sigma_H)} = \frac{\theta_L(0)}{1 - \theta_L(0)} \exp\!\left(\frac{W_B^{(i)}(0) + \eta_i \bar{V}_H \sigma_H}{R T}\right),
\qquad
\frac{G_c(\theta_T^{(gb)})}{G_c(0)} = 1 - \chi\,\theta_T^{(gb)},
$$
where $W_B^{(i)}(0) > 0$ denotes the zero-stress binding magnitude and $\eta_i = \Omega_{T,i}/\Omega_L$ ($\eta_i \equiv 1$ recovers the constant-$E_b$ baseline of `arXiv:2108.00856`). Setting $G_c/G_c(0) = \text{const}$ yields the analytical critical environmental concentration ratio $C_0^{\text{crit}}(\eta_{\text{gb}}) / C_0^{\text{crit}}(1) = \exp[(1 - \eta_{\text{gb}})\bar{V}_H\sigma_H / RT]$, and equating $W_{B,1}(\sigma_h) = W_{B,2}(\sigma_h)$ yields the linear-order two-trap crossover stress $\sigma_h^\times = [W_{B,1}(0) - W_{B,2}(0)] / [\bar{V}_H(\eta_2 - \eta_1)]$.

## Verification

All analytical identities and numerical tables are independently reproduced and asserted by `/workspace/submission/PC-003426/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; runs in $0.12\text{ s}$ with single-threaded BLAS, zero network calls, and exit code `0`).

### 1. Mathematical & Invariance Identity Verification (`verify.py` Parts 1, 2, 4)
- **Dilute-limit Legendre transform** ($V = 10^7\text{ \AA}^3$, arbitrary 6-component stress tensor): $|\Delta G_{\text{num}} - (\Delta G_{\text{dilute}} + \Delta G_{O(1/V)})| = 1.415\times 10^{-12}\text{ eV}$.
- **Cottrell cross-coupling identity**: residual $= 3.469\times 10^{-17}\text{ eV}$.
- **4th-rank tensor coordinate-frame rotation invariance** (cubic crystal frame vs. $\langle 111\rangle$ dislocation frame vs. arbitrary $37^\circ$ rotation about $[111]$ vs. reflected $\hat{\mathbf{e}}_2 \to -\hat{\mathbf{e}}_2$ frame): general-tensor residual $= 2.602\times 10^{-18}\text{ eV}$; screw-dislocation contraction max residual $= 4.337\times 10^{-18}\text{ eV}$ ($< 10^{-14}\text{ eV}$).
- **Stroh cubic-anisotropic dislocation validation** (both $\frac{1}{2}[111]$ screw and $\frac{1}{2}[111](\bar{1}10)$ edge): equilibrium $\|\nabla\cdot\boldsymbol{\sigma}\| < 10^{-7}\text{ GPa}/b$, Burgers circuit integral $|\oint d\mathbf{u} - \mathbf{b}| < 10^{-10}\,b$, zero net force $|\oint \boldsymbol{\sigma}\cdot\mathbf{n}\,ds| < 10^{-10}\text{ GPa}\cdot b$.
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

### 4. BCC $\alpha$-Fe Dislocation Coupling in the $\langle 111\rangle$ Frame (`verify.py` Part 4)

| Dislocation & strain field | Applied stress | Contraction / elastic constants | Coupling amplitude at $r=2b$ (meV) | Notes |
| :--- | :--- | :--- | :---: | :--- |
| $\frac{1}{2}[111]$ screw, Volterra shear ($\gamma=1/4\pi$) | $\tau = 1.0\text{ GPa}$ (in $(111)$ zone) | Full rotated $\langle 111\rangle$ tensors, NNIP $C_{ij}$ | **$\pm 3.232$** | $\kappa_{\langle 111\rangle} = -0.040611\text{ eV/GPa}$ ($\pm 1.616\text{ meV}$ at $0.5\text{ GPa}$) |
| $\frac{1}{2}[111]$ screw, Volterra shear ($\gamma=1/4\pi$) | $\tau = 1.0\text{ GPa}$ (in $(111)$ zone) | Full rotated $\langle 111\rangle$ tensors, DFT $C_{ij}$ | **$\pm 3.076$** | $\kappa_{\langle 111\rangle}^{\text{DFT}} = -0.038655\text{ eV/GPa}$ ($299/153/103\text{ GPa}$) |
| $\frac{1}{2}[111]$ screw, Stroh anisotropic field | $\tau_{yz} = 1.0\text{ GPa}$ on $(11\bar{2})$ | Full rotated $\langle 111\rangle$ tensors, NNIP $C_{ij}$ | **$\pm 3.119$** | $-3.5\%$ vs Volterra shear |
| $\frac{1}{2}[111]$ screw, Stroh anisotropic field | $\tau_{xz} = 1.0\text{ GPa}$ on $(1\bar{1}0)$ | Full rotated $\langle 111\rangle$ tensors, NNIP $C_{ij}$ | **$\pm 2.900$** | $-10.3\%$ vs Volterra shear |
| $\frac{1}{2}[111]$ screw, Stroh anisotropic field | $\sigma_h = 3.0\text{ GPa}$ hydrostatic | Full rotated $\langle 111\rangle$ tensors, NNIP $C_{ij}$ | **$\pm 0.342$** | From anisotropic 3-fold $\varepsilon'_{kk} = \pm 0.00253$ |
| $\frac{1}{2}[111](\bar{1}10)$ edge, Volterra ($\nu=0.30$) | $\sigma_h = 3.0\text{ GPa}$ hydrostatic | Frame-invariant hydrostatic trace | **$+6.155$** | $+2.28\%$ of $E_b(0) = 269.58\text{ meV}$ |
| $\frac{1}{2}[111](\bar{1}10)$ edge, Stroh anisotropic | $\sigma_h = 3.0\text{ GPa}$ hydrostatic | Full rotated edge tensors, NNIP $C_{ij}$ | **$+5.984$** | $+2.31\%$ of $E_b(0) = 259.51\text{ meV}$ ($\eta_d^{\text{eff}} = 1.069$) |

*(For diagnostic comparison at $r=2b, \tau=1.0\text{ GPa}$: omitting the trigonal $2\alpha'_{14}S'_{14}$ cross-term via $\alpha'_{44}/C'_{44}$ gives $\pm 3.609\text{ meV}$ [$+11.66\%$ error], and using unrotated cube-axis $\alpha_{44}/C_{44}$ gives $\pm 7.527\text{ meV}$ [$2.33\times$ error].)*

### 5. Hypothetical Parametric Sensitivity Tables in Continuum HEDE Model (`verify.py` Part 5; AISI 4135 Steel, `2108.00856` Table 1)

**5A. Open crack-tip sensitivity** ($\sigma_H = 4.5\text{ GPa} = 3.64\,\sigma_Y$, $T = 293\text{ K}$, $C_0 = 0.1\text{ wt ppm}$, unstressed $\theta_T^{(gb)}(0) = 0.0229$):

| Hypothetical $\eta_{\text{gb}} = \Omega_T^{\text{gb}}/\Omega_L$ | Parametric regime | $\Delta E_b$ (meV) | $\theta_T^{(gb)}$ | $G_c/G_c(0)$ | $K_{\text{Ic}}/K_{\text{Ic}}(0)$ | $C_0^{\text{crit}}(\eta)/C_0^{\text{crit}}(1)$ |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| $-0.25$ | Strongly open sensitivity case | $-116.60$ | 0.0092 | 0.9918 | 0.9959 | $101.29\times$ |
| $0.00$ | Zero-dilation open sensitivity case | $-93.28$ | 0.0229 | 0.9796 | 0.9898 | $40.22\times$ |
| $+0.25$ | Open sensitivity case (W vac analog) | $-69.96$ | 0.0558 | 0.9504 | 0.9749 | $15.97\times$ |
| $+0.50$ | Moderately open sensitivity case | $-46.64$ | 0.1294 | 0.8848 | 0.9406 | $6.34\times$ |
| $+0.75$ | Weakly open sensitivity case | $-23.32$ | 0.2724 | 0.7575 | 0.8704 | $2.52\times$ |
| $+1.00$ | **Standard constant-$E_b$ baseline (`2108.00856`)** | $0.00$ | 0.4853 | 0.5681 | 0.7537 | $1.00\times$ |
| $+1.25$ | Close-packed/crowded sensitivity case | $+23.32$ | 0.7037 | 0.3737 | 0.6113 | $0.40\times$ |

**5B. Closed pre-charged 2D sensitivity grid** ($\sigma_H: 0 \to 4.5\text{ GPa}$, $C_L(0) = 0.5\text{ wt ppm}$, $C_{\text{tot}} = 11.28\text{ wt ppm}$, unstressed $\theta_{\text{gb}}(0) = 0.1049$, $\theta_d(0) = 0.8972$, $G_c/G_c(0) = 0.9066$):

| Hypothetical $\eta_d$ ($35.2\text{ kJ/mol}$ trap) | Hypothetical $\eta_{\text{gb}}$ ($24.7\text{ kJ/mol}$ GB) | $\theta_T^{(gb)}$ | $\theta_T^{(d)}$ | $C_L$ (wt ppm) | $G_c/G_c(0)$ | $\Delta[G_c/G_c(0)]$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$1.00$ (Cottrell baseline)** | $0.00$ | 0.0060 | 0.9472 | 1.027 | 0.9947 | $+0.0881$ |
| **$1.00$ (Cottrell baseline)** | $0.25$ | 0.0141 | 0.9443 | 0.971 | 0.9875 | $+0.0809$ |
| **$1.00$ (Cottrell baseline)** | $0.50$ | 0.0309 | 0.9377 | 0.862 | 0.9725 | $+0.0659$ |
| **$1.00$ (Cottrell baseline)** | $1.00$ | 0.1049 | 0.8972 | 0.500 | 0.9066 | $0.0000$ |
| **$1.00$ (Cottrell baseline)** | $1.25$ | 0.1644 | 0.8533 | 0.333 | 0.8537 | $-0.0529$ |
| $0.50$ (open-core sensitivity) | $0.25$ | 0.0276 | 0.8416 | 1.931 | 0.9755 | $+0.0689$ |
| $0.50$ (open-core sensitivity) | $1.00$ | 0.2013 | 0.7474 | 1.075 | 0.8208 | $-0.0858$ |
| $0.50$ (open-core sensitivity) | $1.25$ | 0.3062 | 0.6729 | 0.748 | 0.7275 | $-0.1791$ |
| $0.25$ (open-trap sensitivity) | $0.25$ | 0.0391 | 0.7519 | 2.772 | 0.9652 | $+0.0586$ |
| $0.25$ (open-trap sensitivity) | $1.00$ | 0.2697 | 0.6325 | 1.575 | 0.7600 | $-0.1466$ |
| $0.25$ (open-trap sensitivity) | $1.25$ | 0.3965 | 0.5487 | 1.113 | 0.6471 | $-0.2595$ |

## Sources

All sources below were downloaded, opened, and verified directly during this investigation:

1. Y.-S. Chen, C. Huang, P.-Y. Liu, H.-W. Yen, R. Niu, et al., *Hydrogen Trapping and Embrittlement in Metals – A Review*, Int. J. Hydrogen Energy (2025) — https://arxiv.org/abs/2404.07736 (Table 1, Sec. 5 p. 77).
2. A. Azócar Guzmán and R. Janisch, *Effects of mechanical stress, chemical potential, and coverage on hydrogen solubility during hydrogen-enhanced decohesion of ferritic steel grain boundaries: A first-principles study*, Phys. Rev. Mater. 8, 073601 (2024) — https://arxiv.org/abs/2403.04741 (Sec. II–V, Eqs. 1–5, Figs. 6–8, Table I).
3. A. Azócar Guzmán, J. Jeon, A. Hartmaier, and R. Janisch, *Hydrogen Embrittlement at Cleavage Planes and Grain Boundaries in Bcc Iron—Revisiting the First-Principles Cohesive Zone Model*, Materials 13, 5785 (2020) — https://doi.org/10.3390/ma13245785 (Tables 1–2).
4. E. Clouet, C. Varvenne, and T. Jourdan, *Elastic modeling of point-defects and their interaction*, Comput. Mater. Sci. 147, 49 (2018) — https://arxiv.org/abs/1802.04062 (Sec. 3.1–3.4 & 4.1).
5. D. R. Mason, D. Nguyen-Manh, V. W. Lindblad, F. G. Granberg, and M. Yu. Lavrentiev, *An empirical potential for simulating hydrogen isotope retention in highly irradiated tungsten*, J. Phys.: Condens. Matter (2023) — https://arxiv.org/abs/2305.10814 (Tables 1 & 4, Sec. 3.3).
6. D. R. Mason, D. Nguyen-Manh, M.-C. Marinica, R. Alexander, and S. L. Dudarev, *Relaxation volumes of microscopic and mesoscopic irradiation-induced defects in tungsten*, J. Appl. Phys. 126, 075112 (2019) — https://arxiv.org/abs/1812.06874 (Tables 1–2).
7. S. Tirumala, D. R. Mason, O. Shattock, D. Nguyen-Manh, F. Hofmann, et al., *An empirical potential to simulate helium and hydrogen in highly irradiated tungsten* (2025) — https://arxiv.org/abs/2509.22012 (Table 4 DFT data).
8. D. R. Mason, S. Kaur, S. Tirumala, P. Srinivasan, V. Jantunen, et al., *Multiscale modelling of diffusion and retention of hydrogen in multi-occupancy traps in irradiated bcc metals* (2026) — https://arxiv.org/abs/2607.06122 (Sec. 2.2 configurational degeneracy $W_i$).
9. M. Lucas, M. Landeiro Dos Reis, S. Queyreau, and X. Feaugas, *Hydrogen segregation around a straight screw dislocation in bcc iron* (2026) — https://arxiv.org/abs/2606.26782 (Sec. II, Tables 1–3, Eqs. 4–6 & 10–12).
10. M. Itakura, H. Kaburaki, M. Yamaguchi, and T. Okita, *The effect of Hydrogen atom on the Screw Dislocation Mobility in BCC Iron: A First-Principles Study*, Acta Mater. 61, 6857 (2013) — https://arxiv.org/abs/1304.0602 (DFT $\alpha$-Fe screw-core binding energies).
11. M. Isfandbod and E. Martínez-Pañeda, *A mechanism-based multi-trap phase field model for hydrogen assisted fracture*, Int. J. Plast. 144, 103044 (2021) — https://arxiv.org/abs/2108.00856 (Sec. 2.3, Sec. 4, Table 1, Eqs. 11–18 & 29–30).
12. A. S. Kholtobina, R. Pippan, L. Romaner, D. Scheiber, W. Ecker, and V. I. Razumovskiy, *Hydrogen Trapping in bcc Iron*, Materials 13, 2288 (2020) — https://doi.org/10.3390/ma13102288 (Tables 1–4).
13. G. Hachet, S. Wei, A. Tehranchi, X. Dong, J. Lestang, et al., *Protection of metal interfaces against hydrogen-assisted cracking* (2025) — https://arxiv.org/abs/2509.17364 (Eqs. 1–2, $\bar{V}_H^{\alpha'} = 3.3\text{ \AA}^3/\text{at}$).
14. L. Gao, T. Schwarz-Selinger, M. Balden, C. Li, P. Manz, et al., *Defect-trapped hydrogen couples stress-triggered atomic decohesion with explosive crack growth* (2026) — https://arxiv.org/abs/2606.03298.
15. K. Ito, *Fast and accurate Fe–H machine-learning interatomic potential for elucidating hydrogen embrittlement mechanisms* (2025) — https://arxiv.org/abs/2512.22934.
16. P. Gong, I. H. Katzarov, A. T. Paxton, and W. M. Rainforth, *The influence of hydrogen on plasticity in pure iron—theory and experiment*, Acta Mater. (2020) — https://arxiv.org/abs/1912.09313.
17. B. Cheng, A. T. Paxton, and M. Ceriotti, *Hydrogen Diffusion and Trapping in $\alpha$-Iron: The Role of Quantum and Anharmonic Fluctuations*, Phys. Rev. Lett. 120, 225901 (2018) — https://arxiv.org/abs/1803.00600.

## Comparison with known results

- **Earlier Physics Commons submissions:** A search of the Physics Commons repository returns only issue #14929 (the previous version of this submission, revised here to fix the $\langle 111\rangle$-frame screw-dislocation contraction and to reframe the AISI 4135 continuum HEDE evaluation as a consistent parametric sensitivity study).
- **Vs. Azócar Guzmán & Janisch (`arXiv:2403.04741`, listed progress):** `2403.04741` computed 0 K uniaxial-strain GB solution energies $E_{\text{sol}}^{\text{GB}}(\sigma)$ for $\Sigma 5$ and $\Sigma 3$ bcc Fe STGBs relative to a fixed external $\mu_H$ at $0$ and $20\text{ GPa}$ and showed that opening stress raises $E_{\text{sol}}^{\Sigma 5}$ while lowering $E_{\text{sol}}^{\Sigma 3}$, causing a $\Sigma 5 \leftrightarrow \Sigma 3$ crossover. We advance this by (i) separating the stressed bulk interstitial reference $g_L^{\text{eff}}(\boldsymbol{\sigma}, T)$ (including cubic uniaxial-strain hydrostatic ratios $\sigma_h/\sigma_{nn} = 0.6475$ for $\Sigma 5$ and $0.6194$ for $\Sigma 3$) from intrinsic trap binding $\Delta G_b(\boldsymbol{\sigma}, T)$, (ii) deriving the general tensorial law and linear-order two-trap crossover stress $\sigma_h^\times = [W_{B,1}(0)-W_{B,2}(0)]/[\bar{V}_H(\eta_2-\eta_1)]$, and (iii) extending to finite temperature, general loading paths, multi-occupancy vacancies, and dislocations.
- **Vs. Continuum multi-trap HEDE models (`arXiv:2108.00856`, `arXiv:2509.17364`):** Standard continuum models include $-\sigma_H\bar{V}_H$ in bulk $\mu_L$ while holding $K_T$ stress-independent, implicitly enforcing $\eta_T = \Omega_T/\Omega_L \equiv 1$. Our parametric sensitivity analysis demonstrates that crack-tip predictions are exponentially sensitive to unmeasured deviations $\eta_{\text{gb}} \neq 1$ (shifting $C_0^{\text{crit}}$ by $\exp[(1-\eta_{\text{gb}})\bar{V}_H\sigma_H/RT]$—e.g. $6.34\times$ at $\eta_{\text{gb}} = 0.50$, $15.97\times$ at $\eta_{\text{gb}} = 0.25$, and $0.40\times$ at $\eta_{\text{gb}} = 1.25$ at $\sigma_H = 4.5\text{ GPa}$), and that closed-system trap-to-trap H redistribution—identically zero at constant $E_b$—occurs in either direction whenever $\eta_{\text{gb}} \neq \eta_d$ or $\eta_i \neq 1$. Direct DFT/MLIP measurements of $\eta_{\text{gb}}$ and $\eta_d^{\text{core}}$ in steels remain an open prerequisite to determine the actual sign and magnitude of the correction in AISI 4135 steel.
- **Vs. Unstressed multi-occupancy trap & elastic-dipole studies (`arXiv:2305.10814`, `arXiv:2509.22012`, `arXiv:2607.06122`, `arXiv:2606.26782`, `arXiv:1802.04062`):** Prior works computed DFT relaxation volumes for swelling/potential fitting (`2305.10814`, `2509.22012`), unstressed multi-occupancy retention/diffusivity (`2607.06122`), or unstressed screw-dislocation dipole/polarizability fields (`2606.26782`). By uniting these into a grand-canonical Gibbs formulation, we extract the $\eta = 1$ hydrostatic sign-reversal threshold verified across 10 W DFT complexes, quantify the $3.03\text{--}3.51\times$ constant-$E_b$ occupancy error and $1.90\text{--}2.21\times$ closed-system stress-enhanced diffusivity in W vacancies, derive the elastic-constant-independent pure-shear Snoek/diaelastic crossover temperature $T_\times^{\text{shear}} = 352.33\text{ K}$ in $\alpha$-Fe, and derive the rotationally invariant $\langle 111\rangle$-frame screw-dislocation diaelastic coupling $\kappa_{\langle 111\rangle} = \frac{2}{3}\frac{\alpha_{11}-\alpha_{12}}{C_{11}-C_{12}} + \frac{1}{3}\frac{\alpha_{44}}{C_{44}}$ ($\pm 3.232\text{ meV}$ at $r=2b, 1\text{ GPa}$, confirmed by full Stroh anisotropic elasticity).
- **Vs. Gao et al. (`arXiv:2606.03298`) & Ito (`arXiv:2512.22934`):** Those studies address a specific stressed W dislocation-core decohesion instability and develop a fast Fe–H MLIP, respectively; our analytical laws provide the general thermodynamic $\Delta G_b(\boldsymbol{\sigma}, T)$ framework and quantitative validation targets (such as $\eta_k^{\mathcal{T}}$, $T_\times^{\text{shear}}$, $\kappa_{\langle 111\rangle}$, and closed-system detrapping ratios) that can now be computed directly for Fe grain boundaries and dislocation cores using MLIPs like `2512.22934`.
