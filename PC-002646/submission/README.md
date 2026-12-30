# PC-2646: First-principles prediction of the rate of asymmetric collisionless reconnection

# Two-Scale Hall–Kinetic Control-Volume Model for the Geometry and Rate of Asymmetric Collisionless Magnetic Reconnection

## Result

We construct a closed analytical two-scale Hall–kinetic control-volume model of steady two-dimensional antiparallel asymmetric collisionless reconnection in an electron–ion plasma (upstream fields $B_2 \ge B_1 > 0$, densities $n_1, n_2 > 0$, zero guide field, zero imposed shear flow) under upstream total pressure balance $P_1 + B_1^2/(2\mu_0) = P_2 + B_2^2/(2\mu_0) \equiv P_{\rm tot}$. Setting $b \equiv B_1/B_2 \in (0, 1]$, $\nu \equiv n_1/n_2 > 0$, $\beta_j \equiv 2\mu_0 P_j / B_j^2$, and ion pressure fractions $f_{ij} \equiv P_{ij}/P_j$, total pressure balance enforces
$$\beta_1 = \frac{1 + \beta_2}{b^2} - 1, \qquad \beta_{i1} = f_{i1}\beta_1, \qquad \beta_{i2} = f_{i2}\beta_2.$$

**Primary asymmetric reconnection-rate prediction:** **Model II** (the pressure-balanced kinetic Hall control-volume model, yielding $R \equiv R^{(II)} = E_X/(B_* V_*)$ with $B_* = 2B_1B_2/(B_1+B_2)$, $n_* = (n_1B_2 + n_2B_1)/(B_1+B_2)$, and $V_* = \sqrt{B_1B_2/(\mu_0 m_i n_*)}$) is our prediction for antiparallel asymmetric collisionless reconnection. **Model I** (the zero-$\beta$, cold-outflow limit, $R^{(I)}$) is retained strictly as an idealized diagnostic baseline to isolate the consequences of neglecting upstream total pressure balance and exhaust thermal back-pressure (at $b = 1, \beta_2 = 0$, the two models differ by the exact cold-Fermi outflow factor $R^{(II)}/R^{(I)} = \sqrt{2/11} = 0.4264$, and in asymmetric sheets Model I overpredicts antiparallel full-PIC rates by $3.2\text{–}6.0\times$ while violating two-sided tension balance and sub-Alfvénic inflow).

The model consists of three elements—carefully separating exact identities, explicit closure assumptions, and quantitative comparisons against zero-guide-field asymmetric kinetic simulations:

1. **Exact inflow-line parity, qualitative Hall energy void, and global force-balance identity:** Under $B_g = 0$ and zero shear flow, exact $x \to -x$ Vlasov–Maxwell parity enforces $B_y = B_z = E_x = V_{ix} = V_{ex} = J_x = P_{xz} = 0$ identically along $x = 0$ for arbitrary $(b, \nu, \beta_2)$. Within the Hall-IDR approximation (neglecting electron inertia, $\partial_x P_{exz}$, and $-J_z V_{iy} B_x$), outward Poynting-flux diversion ($\partial_x S_x|_{x=0} > 0$) persists across all three sub-regions of the asymmetric ion diffusion region (IDR), including the counter-flowing layer between the electron diffusion region (EDR) and the offset ion stagnation point. Global $z$-force balance along $x = 0$ (neglecting inflow inertia and $\partial_x P_{xz}$) combined with upstream total pressure balance yields the two-sided tension balance identity $\mathcal{T}_1 = P_{\rm tot} - P_{zz}|_X = \mathcal{T}_2$. This identity by itself does **not** bound $\Delta P_{\rm dep} \equiv P_{\rm tot} - P_{zz}|_X$ (because $\mathcal{T}_1$ depends on the unknown separatrix slope $S_1$, and for $\beta_1 \gg 1$ it does not prevent $P_{zz}|_X$ from dropping below $P_1$).
2. **Assumed weak-side Hall-depletion closure and predicted asymmetric geometry:** To close the geometry without ad-hoc maximization of $E_X(S_1)$, we adopt as an **explicit closure assumption (ansatz)** the symmetric low-$\beta$ Hall-depletion slope relation of Liu et al. (2022) on the weak-field side ($j = 1$), coupled to the EDR via steady Faraday's law and straight separatrices:
   $$\epsilon_e \equiv \frac{B_{xe1}}{B_{xi1}} = \frac{B_{xe2}}{B_{xi2}} = \left(\frac{m_e}{m_i}\right)^{1/4}\left(\frac{n_{*e}}{n_{*i}}\right)^{1/4}, \qquad S_1 = S_{\rm Hall}(\epsilon_e) \equiv \sqrt{\frac{1}{3}\frac{1 - \epsilon_e}{1 + \epsilon_e}},$$
   $$B_{zm,i} = B_1 \bar{B}_1(S_1,\beta_1)\,S_1 = B_2 \bar{B}_2(S_2,\beta_2)\,S_2, \qquad S_2 = b_i S_1 \quad \left(b_i \equiv \frac{B_{xi1}}{B_{xi2}}\right),$$
   $$S_{\rm eff} \equiv \frac{\delta}{L} = \frac{S_1 + S_2}{2} = \frac{1 + b_i}{2} S_1, \qquad S_X \equiv \left[\frac{(\partial_x B_z)^2}{(\partial_z B_x)^2}\right]^{1/4}\Bigg|_X = \sqrt{S_1 S_2} = \sqrt{b_i}\, S_1.$$
   This weak-side closure is **not** derived from first principles for asymmetric or high-$\beta_1$ inflow (Section 4 details both the $\beta_1 \gg 1$ breakdown of the low-$\beta$ ion enthalpy closure and the exact thresholds $b_i < S_{\rm Hall}$ and $b_i < 1/\sqrt{3} = 0.5774$ outside which strong-side selection $S_2 = S_{\rm Hall}$ also admits feasible roots). For $n_{*e} = n_{*i}$ (closure E1), $S_1 = 0.4950$ ($\theta_1 = 26.33^\circ$) at $m_i/m_e = 1836$ and $S_1 = 0.3568$ ($\theta_1 = 19.64^\circ$) at $m_i/m_e = 25$; using the stagnation-side density in the EDR ($n_{*e} = n_{\rm stag}$, closure E2) shifts $R^{(II)}$ by $< 2\%$ across typical magnetospheric/PIC regimes.
3. **Model II rate predictions and direct comparison against published zero-guide-field asymmetric full-PIC simulations:** Incorporating the mandatory $\beta_1 = (1+\beta_2)/b^2 - 1$ into asymmetric CGL/Boltzmann mesoscale inflow balance (generalizing Li & Liu 2021) and asymmetric two-population ion-Fermi exhaust momentum balance with Cassak–Shay volume-flux mixing weights $w_j = V_{{\rm in},j}/(V_{{\rm in},1}+V_{{\rm in},2})$ yields:
   - **Direct test against five published 2D antiparallel ($B_g = 0$, zero shear flow, exact pressure balance) asymmetric full-PIC runs ($m_i/m_e = 25$):** Comparing **Model II's own predicted rate $R^{(II)} = E_X/(B_* V_*)$** directly against $R_{\rm PIC}$ gives:
     - Doss et al. (2016) Set $n$ ($b=1, \nu=3, \beta_1=\beta_2=2.40, f_i=2/3$): $R^{(II)} = 0.0597$ vs $R_{\rm PIC} = 0.0626$ ($-4.6\%$; Model I: $0.1998$, $3.19\times$).
     - Doss et al. (2016) Set $B$ ($b=1/3, \nu=1, \beta_2=0.356, \beta_1=11.20, f_i=2/3$): $R^{(II)} = 0.0510$ vs $R_{\rm PIC} = 0.0413$ ($+23.4\%$; Model I: $0.1579$, $3.82\times$).
     - Aunai et al. (2013) Run FC ($b=1/3, \nu=3, \beta_2=4/9, \beta_1=12.0, f_i=5/6$): $R^{(II)} = 0.0454$ vs $R_{\rm PIC} = 0.0402\text{–}0.0420$ ($+13.0\%$ plateau / $+8.0\%$ peak; Model I: $0.1553$, $3.87\times$).
     - Zenitani et al. (2017) ($b=1/3, \nu=3, \beta_2=4/9, \beta_1=12.0, f_i=5/6$, $2\times$ longer box): $R^{(II)} = 0.0454$ vs $R_{\rm PIC} = 0.0417\text{–}0.0435$ ($+8.8\%$ mean / $+4.2\%$ X-line; Model I: $0.1553$, $3.72\times$).
     - Liang et al. (2024) $M_A = 0$ ($b=1/3, \nu=2, \beta_2=8/9, \beta_1=16.0, f_i=2/3$): $R^{(II)} = 0.0438$ vs $R_{\rm PIC} = 0.0260$ steady / $0.031$ peak ($+68.6\%$ steady / $+41.4\%$ peak; Model I: $0.1560$, $6.00\times$).
     - Secondary higher-mass-ratio qualitative cross-check: Hesse et al. (2021, $m_i/m_e=100, B_g=0, b=5/7, \nu=52/3, \beta_1=1.25$) gives $R^{(II)} = 0.0722$ ($E_y = 0.0954$) vs raster Fig. 4b $E_y \approx 0.10\text{–}0.12$ ($R \approx 0.08\text{–}0.09$), whereas Model I gives $R^{(I)} = 0.1820$ ($E_y = 0.2404$).
     - Thus Model II eliminates the $3.2\text{–}6.0\times$ overshoot of zero-$\beta$ models (Model I / Liu et al. 2018) and agrees to $-4.6\%$ to $+23.4\%$ on the four larger-box runs, **but systematically overpredicts all four high-$\beta_1$ ($b=1/3, \beta_1 = 11\text{–}16$) runs**, most strongly on Liang et al. (2024). Supplying Liang et al.'s directly measured IDR aspect ratio $\delta/L \approx 0.10$ into Model II's exhaust balance reduces $R$ from $0.0438$ to $0.0209$ ($-19.6\%$ vs $0.026$), isolating the positive bias primarily to applying the low-$\beta$ weak-side slope closure $S_1 = S_{\rm Hall}$ at $\beta_1 \gg 1$ (alongside omitted electron exhaust heating $\Delta P_{exx}$ and $\sim 10\%$ box-size asymptotic $B$ depletion in Liang et al.).
   - **Exclusion of guide-field simulations and MMS observational data as validation:** Strong-guide-field asymmetric runs (such as Genestreti et al. 2020 Run 2 with $B_M = -B_1$, discussed in Heuer et al. 2025) violate our $B_g = 0$ assumption: Aunai et al. (2013) Run FG ($B_{gf} = 1.0$) directly shows that adding a guide field to an otherwise identical $b=1/3, \nu=3$ sheet raises $R_{\rm PIC}$ by $+73\text{–}74\%$ (consistent with Haggerty et al. 2018's finding that guide fields suppress exhaust Fermi/firehose outflow reduction). Accordingly, neither Genestreti et al. (2020) Run 2 nor Heuer et al. (2025)'s finite-guide-field MMS null correlation is presented as support for Model II.
   - **Symmetric finite-$\beta$ limit ($b=1, \nu=1, m_i/m_e=400, f_i=0.5$):** Without maximizing over opening angle, Model II predicts $R^{(II)} = 0.0711, 0.0651, 0.0388, 0.0213$ at $\beta_0 = 0.25, 1, 10, 40$, all lying within the published time-averaging ranges of Li & Liu (2021, Fig. 5d) VPIC simulations ($0.0823\,[0.0653\text{–}0.1054]$, $0.0719\,[0.0606\text{–}0.0813]$, $0.0405\,[0.0369\text{–}0.0446]$, $0.0267\,[0.0166\text{–}0.0381]$, $-4.2\%$ to $-20.0\%$ below the time means), with exact high-$\beta$ asymptotics $R^{(II)} \simeq \frac{\sqrt{\pi}}{4} S_1 \frac{1-2S_1^2-S_1^4}{1+S_1^2}\beta_{i0}^{-1/2} = 0.0793\,\beta_{i0}^{-1/2}$ ($m_i/m_e=1836$) and exact firehose cutoff $S_c = \sqrt{\sqrt{2}-1} = 0.6436 > 1/\sqrt{3}$.
   - **Untested theoretical predictions at $m_i/m_e = 1836$ and extreme asymmetry:** For $\nu = 10, \beta_2 = 0.1, m_i/m_e = 1836$, Model II predicts a relatively flat plateau across $b \in [0.3, 1.0]$ ($R^{(II)} = 0.0711 \pm 5.4\%$ for $f_i=0.5$, $0.0676 \pm 6.5\%$ for $f_i=2/3$, $0.0647 \pm 7.7\%$ for $f_i=5/6$), a sharp crossover to $R^{(II)} \simeq \frac{\sqrt{\pi}}{8}\frac{S_1}{\sqrt{f_{i1}(1+\beta_2)}}\sqrt{b}$ for $b \ll 0.1$ ($\nu \gg b$, dropping below $50\%$ of its peak at $b_{1/2} = 0.0674$ for $f_i = 0.5$), and a high-$\beta$ pure density-asymmetry enhancement $\sqrt{2(\nu+1)}/(\sqrt{\nu}+1) \in [1, \sqrt{2}]$ at $b=1$. None of these $m_i/m_e = 1836$, $b \ll 0.1$, or high-$\beta$ $\nu \gg 1$ predictions has yet been tested in antiparallel asymmetric PIC simulations.

## Claim

partial result

## Which open part

This addresses the open problem posed in PC-002646 and stated explicitly in Liu et al. (2025, *Space Sci. Rev.*, arXiv:2406.00875, Sec. 3.2.2): *"As of now, there has not been a first-principles calculation of the reconnection rate for collisionless asymmetric reconnection, generalizing the symmetric result in Sec. 3.1.3."* Specifically:

- **What this model accomplishes (within a two-fluid/kinetic control-volume closure):** (i) establishes exact $x \to -x$ Vlasov–Maxwell parity on $x = 0$ and generalizes the Hall-IDR Poynting-flux diversion argument to three asymmetric sub-regions (including the counter-flowing layer between EDR and offset ion stagnation point); (ii) couples the IDR and EDR across asymmetric fields and densities via steady Faraday's law and straight separatrices; (iii) self-consistently incorporates the mandatory upstream total-pressure-balance constraint $\beta_1 = (1+\beta_2)/b^2 - 1$ into asymmetric mesoscale CGL/Boltzmann inflow force balance and asymmetric two-population ion-Fermi exhaust momentum balance (Model II), eliminating the $3.2\text{–}6.0\times$ overprediction, $56\text{–}75\%$ tension imbalance, and super-Alfvénic inflow breakdown of zero-$\beta$ models (Model I / Liu et al. 2018); and (iv) benchmarks Model II's own predicted $E_X/(B_* V_*)$ directly against five published zero-guide-field, zero-shear-flow asymmetric full-PIC simulations ($m_i/m_e = 25$), achieving $-4.6\%$ to $+23.4\%$ agreement on the four larger-box runs and diagnosing the larger $+68.6\%$ overshoot on the highest-$\beta_1$ smaller-box run (Liang et al. 2024).
- **Remaining open parts (why this is a `partial result` rather than a full first-principles solution):**
  1. **Slope selection at high $\beta_1$ and moderate $b$ remains an unproved closure assumption:** Adopting Liu et al. (2022)'s symmetric low-$\beta$ relation $S_1 = S_{\rm Hall}(\epsilon_e)$ on the weak-field side is a modeling ansatz, not a kinetic derivation for asymmetric high-$\beta_1$ inflow; the systematic $+9\%$ to $+69\%$ positive bias of Model II on $b=1/3, \beta_1 = 11\text{–}16$ PIC runs (and Liang et al. 2024's directly measured $\delta/L \approx 0.10$ vs Model II's $S_{\rm eff} = 0.237$) indicates that a genuine high-$\beta_1$ kinetic derivation of the asymmetric separatrix slopes $(S_1, S_2)$ is still needed.
  2. **Control-volume and microphysics approximations:** The model relies on discretized control-volume force balance and straight-separatrix matching (leaving a residual $\mathcal{T}_1/\mathcal{T}_2 \in [0.853, 1.069]$ as $b \to 0$), Li & Liu (2021)'s empirical inflow density–field scaling $\bar{n} = 1 - (1-\bar{B})/(\sqrt{2\beta_i}+1)$, neglect of electron exhaust heating $\Delta P_{exx}$ (known to be finite in asymmetric PIC, e.g., Abova-Volkova et al. 2026), neglect of non-gyrotropic off-diagonal pressure gradients $\partial_x P_{xz}$ and Larmor electric fields when $\rho_{i2} > \delta_{S2}$ (Malakit et al. 2013), comparable IDR/EDR fractional outflow reduction ($\alpha_i/\alpha_e \simeq 1$), and steady single-X-line 2D geometry without secondary plasmoids.
  3. **Untested parameter regimes:** All five precision zero-guide-field asymmetric PIC benchmarks available in the open literature have $m_i/m_e = 25$ and $b \ge 1/3$ (with Hesse et al. 2021 providing only a raster cross-check at $m_i/m_e = 100, b = 5/7$). Direct antiparallel asymmetric PIC tests at higher mass ratio ($m_i/m_e \gtrsim 400$), extreme magnetic asymmetry ($b \lesssim 0.1$, testing the predicted $R \propto \sqrt{b}$ crossover), and high-$\beta$ pure density asymmetry ($\nu \gg 1$ at $b = 1$) remain open.

## Derivation

### 1. Problem Setup, Dimensionless Parameters, and Exact Vlasov–Maxwell Parity

Consider steady ($\partial_t = 0$), 2D ($\partial_y = 0$), antiparallel collisionless reconnection in SI units with outflow along $x$, out-of-plane reconnection electric field $E_y = E_X = \text{const} > 0$ (by Faraday's law $\nabla \times \mathbf{E} = 0$), and inflow normal along $z$. Far upstream:
- Side 1 ($z \to -\infty$, weaker field): $\mathbf{B} \to -B_1\hat{\mathbf{x}}$, density $n_1$, thermal pressure $P_1 = P_{i1} + P_{e1}$.
- Side 2 ($z \to +\infty$, stronger field, $B_2 \ge B_1 > 0$): $\mathbf{B} \to +B_2\hat{\mathbf{x}}$, density $n_2$, thermal pressure $P_2 = P_{i2} + P_{e2}$.

Upstream total pressure balance (omitting $\mathcal{O}(M_{Ai1}^2)$ inflow ram pressure, checked *a posteriori* in Section 5) gives
$$P_1 + \frac{B_1^2}{2\mu_0} = P_2 + \frac{B_2^2}{2\mu_0} \equiv P_{\rm tot} \implies \beta_1 \equiv \frac{2\mu_0 P_1}{B_1^2} = \frac{1 + \beta_2}{b^2} - 1, \tag{1}$$
where $b \equiv B_1/B_2 \in (0, 1]$, $\nu \equiv n_1/n_2 > 0$, and $\beta_2 \equiv 2\mu_0 P_2/B_2^2 \ge 0$. Even for $\beta_2 = 0$, Eq. (1) mandates $\beta_1 = b^{-2} - 1 \gg 1$ whenever $b \ll 1$.

**Exact inflow-line parity:** With zero guide field and zero imposed shear flow, the full 2D Vlasov–Maxwell system is invariant under $(x, z, v_x, v_y, v_z) \mapsto (-x, z, -v_x, v_y, v_z)$ together with $(B_x, B_y, B_z) \mapsto (B_x, -B_y, -B_z)$ and $(E_x, E_y, E_z) \mapsto (-E_x, E_y, E_z)$. Consequently, **along the entire inflow symmetry line $x = 0$**,
$$B_y(0,z) = B_z(0,z) = E_x(0,z) = V_{ix}(0,z) = V_{ex}(0,z) = J_x(0,z) = P_{xz}(0,z) = 0 \tag{2}$$
identically for arbitrary $(b, \nu, \beta_2)$—even though $B_y(x,z)$ is generally asymmetric (skewed/bipolar) in $z$ for $x \neq 0$.

### 2. Three-Region Asymmetric Hall Poynting-Flux Diversion

Inside the IDR and outside the EDR, electrons are approximately frozen-in ($\mathbf{E} + \mathbf{V}_e\times\mathbf{B} \simeq -\nabla\cdot\mathbf{P}_e/(ne)$, neglecting electron inertia $m_e \to 0$). Using Eq. (2) on $x = 0$ and neglecting $\partial_x P_{exz}$ inside the IDR:
$$E_X \simeq -V_{ez} B_x, \qquad E_z \simeq -\frac{J_y B_x}{ne} - \frac{1}{ne}\frac{\partial P_{ezz}}{\partial z}, \qquad S_z(0,z) = -\frac{E_X B_x}{\mu_0}, \tag{3}$$
where $J_y = (\partial_z B_x - \partial_x B_z)/\mu_0 > 0$. Combining steady-state Poynting's theorem $\partial_x S_x + \partial_z S_z = -\mathbf{J}\cdot\mathbf{E}$ with $\partial_z S_z = -(E_X/\mu_0)\partial_z B_x = -E_X J_y - (E_X/\mu_0)\partial_x B_z$ and approximating $\mathbf{J}\cdot\mathbf{E} = J_y E_X + J_z E_z \simeq -V_{iz} J_y B_x - (V_{iz} - V_{ez})\partial_z P_{ezz}$ (using $J_z = en(V_{iz}-V_{ez})$ and neglecting the ion out-of-plane current contribution $-J_z V_{iy} B_x$, a standard Hall-IDR approximation that omits finite ion $V_{iy}$ inside the IDR) yields along $x = 0$:
$$\left.\frac{\partial S_x}{\partial x}\right|_{x=0} \simeq \frac{E_X}{\mu_0}\frac{\partial B_z}{\partial x} + J_y\left(E_X + V_{iz} B_x\right) + \left(V_{iz} - V_{ez}\right)\frac{\partial P_{ezz}}{\partial z}. \tag{4}$$
Consider the standard magnetopause ordering $n_{i1}/B_{xi1} \ge n_{i2}/B_{xi2}$, where the ion stagnation point $z_{Si}$ ($V_{iz}=0$) lies on Side 2 ($z_{Si} > z_{e2} > z_X$; the opposite case follows by swapping $1 \leftrightarrow 2$ for the stagnation offset):
- **Region I (Side-1 IDR, $z_{i1} < z < z_{e1}$):** $B_x < 0$, $V_{iz} > 0$, ion decoupling implies $|V_{iz} B_x| < E_X$, so $E_X + V_{iz} B_x > 0$ and Hall fields divert inflowing Side-1 Poynting flux outward ($\partial_x S_x > 0$).
- **Region II (Counter-flowing layer between EDR and ion stagnation point, $z_{e2} < z < z_{Si}$):** Side-1 ions still flow in $+z$ ($V_{iz} > 0$) across $B_x > 0$, while frozen-in Side-2 electrons flow in $-z$ ($V_{ez} = -E_X/B_x < 0$). Hence $E_X + V_{iz} B_x = E_X + |V_{iz}|B_x > E_X > 0$: the counter-streaming Hall current $J_z = en(V_{iz} - V_{ez}) > 0$ amplifies outward Poynting-flux diversion, converting both incoming Side-2 Poynting flux and kinetic energy lost by decelerating Side-1 ions into exhaust electromagnetic energy flux.
- **Region III (Side-2 IDR above $z_{Si}$, $z_{Si} < z < z_{i2}$):** $B_x > 0$, $V_{iz} < 0$, $|V_{iz} B_x| < E_X$, so $E_X + V_{iz} B_x > 0$ again diverts Side-2 Poynting flux outward.

Qualitatively, this indicates that Hall Poynting-flux diversion (an energy void around the X-line) persists in asymmetric electron–ion current sheets, although Eq. (4) alone does not quantitatively fix the X-line pressure $P_{zz}|_X$ or separatrix slopes $(S_1, S_2)$.

### 3. Two-Sided Force-Balance Identity, Geometry Relations, and Two-Scale IDR–EDR Coupling

Along $x = 0$, the steady $z$-momentum equation (neglecting inflow inertia and off-diagonal pressure gradients $\partial_x P_{xz}$) is $\partial_z(P_{zz} + B_x^2/2\mu_0) = \varepsilon (B_x/\mu_0)\partial_x B_z$, where $\varepsilon = 1 - \mu_0(P_\parallel - P_\perp)/B^2$ in the magnetized mesoscale upstream region and $\varepsilon \simeq 1$ inside the demagnetized IDR (as in Liu et al. 2022, Fig. 3f). Integrating from $z \to -\infty$ to $z_X$ (where $B_x = 0$) and from $z_X$ to $z \to +\infty$, and applying Eq. (1), gives the **two-sided force-balance identity**:
$$\mathcal{T}_1 \equiv \int_{-\infty}^{z_X} \varepsilon\frac{|B_x|}{\mu_0}\frac{\partial B_z}{\partial x}\,dz = P_{\rm tot} - P_{zz}\big|_X = \int_{z_X}^{+\infty} \varepsilon\frac{B_x}{\mu_0}\frac{\partial B_z}{\partial x}\,dz \equiv \mathcal{T}_2. \tag{5}$$
**Important qualification:** Eq. (5) is a global balance identity, **not** an *a priori* bound on the pressure depletion $\Delta P_{\rm dep} \equiv P_{\rm tot} - P_{zz}|_X$. Because $\mathcal{T}_1$ depends on the unknown separatrix slope $S_1$ (and on $\varepsilon_1, B_{xi1}$), Eq. (5) by itself neither fixes $S_1$ nor prevents $P_{zz}|_X$ from falling below $P_1$ when $\beta_1 \gg 1$ (note that in a $b \ll 1$ pressure-balanced sheet, $P_1 \simeq P_{\rm tot} - B_1^2/(2\mu_0) \gg B_1^2/(2\mu_0)$, so $P_{zz}|_X < P_1$ is algebraically consistent with $P_{zz}|_X > 0$!). Determining $\Delta P_{\rm dep}$ and $S_1$ therefore requires an additional kinetic closure (Section 4).

Across the diffusion region of half-length $L$ and half-thickness $\delta = (\delta_1 + \delta_2)/2$ (where $\delta_1, \delta_2$ are the separatrix opening heights on sides 1 and 2 at $x = L$, as in Liu et al. 2018, Fig. 2), integrating $\nabla\cdot\mathbf{B}=0$ around the two outflow triangles yields
$$B_{zm,i} = B_{xi1} S_1 = B_{xi2} S_2 = B_{*i} S_{\rm eff}, \qquad S_j \equiv \frac{\delta_j}{L} = \tan|\theta_j|, \tag{6}$$
where $B_{*i} \equiv 2 B_{xi1} B_{xi2}/(B_{xi1} + B_{xi2})$ and the Cassak–Shay effective aspect ratio is the arithmetic mean of the two separatrix slopes:
$$S_{\rm eff} \equiv \frac{\delta}{L} = \frac{S_1 + S_2}{2} = \frac{1 + b_i}{2} S_1, \qquad b_i \equiv \frac{B_{xi1}}{B_{xi2}} = \frac{S_2}{S_1} \le 1. \tag{7}$$
Right at the X-point, approximating $\partial_x B_z \simeq B_{zm,i}/L$ and $\partial_z B_x \simeq (B_{xi1} + B_{xi2})/(2\delta)$ gives the local magnetic-gradient eigenvalue aspect ratio of Heuer et al. (2025, Eq. 1) as the geometric mean of the two slopes:
$$S_X \equiv \left[\frac{(\partial_x B_z)^2}{(\partial_z B_x)^2}\right]^{1/4}\Bigg|_X \simeq \sqrt{\frac{B_{zm,i}/L}{(B_{xi1}+B_{xi2})/(2\delta)}} = \sqrt{S_1 S_2} = \sqrt{b_i}\, S_1. \tag{8}$$

**Two-scale IDR–EDR coupling:** Following Liu et al. (2022), assuming straight separatrices across the IDR–EDR transition ($S_{e1} \simeq S_1$, $S_{e2} \simeq S_2$) together with $\nabla\cdot\mathbf{B}=0$ across both the IDR and EDR ($B_{zm,e} = B_{xe1} S_1 = B_{xe2} S_2$) enforces a single micro-to-ion field ratio on both sides:
$$\frac{B_{xe1}}{B_{xi1}} = \frac{B_{xe2}}{B_{xi2}} \equiv \epsilon_e. \tag{9}$$
In the cold-outflow scaling—or more generally whenever ion and electron outflows suffer comparable fractional thermal/back-pressure reduction $\alpha_i/\alpha_e \simeq 1$ between the IDR and EDR—$V_{{\rm out},i} = \alpha_i\sqrt{B_{xi1}B_{xi2}(1 - S_1 S_2)/(\mu_0 m_i n_{*i})}$ and $V_{{\rm out},e} = \alpha_e\sqrt{B_{xe1}B_{xe2}(1 - S_1 S_2)/(\mu_0 m_e n_{*e})}$. Equating $E_X = B_{zm,i} V_{{\rm out},i} = B_{zm,e} V_{{\rm out},e}$ cancels $\sqrt{S_1 S_2(1 - S_1 S_2)}$ and yields
$$\epsilon_e = \left(\frac{\alpha_i}{\alpha_e}\right)^{1/2}\left(\frac{m_e}{m_i}\right)^{1/4}\left(\frac{n_{*e}}{n_{*i}}\right)^{1/4} \simeq \left(\frac{m_e}{m_i}\right)^{1/4}\left(\frac{n_{*e}}{n_{*i}}\right)^{1/4}, \qquad n_{*i} = \frac{n_1 B_{xi2} + n_2 B_{xi1}}{B_{xi1} + B_{xi2}}. \tag{10}$$
We test both $n_{*e} = n_{*i}$ (closure E1, default) and $n_{*e} = n_{\rm stag}$ (closure E2, where plasma from the high-$n/B$ side dominates EDR density; for $\nu \ge b$, $n_1/n_{*i} \in [1, 2]$ so $(n_{*e}/n_{*i})^{1/4} \in [1, 1.189]$). We note as a modeling assumption that setting $\alpha_i/\alpha_e \simeq 1$ neglects possible differences between ion Fermi outflow reduction and electron outflow physics inside the asymmetric EDR (Hesse et al. 2021).

### 4. Discretized Force Balance and Weak-Side Slope Closure Assumption

Discretizing $\mathcal{T}_j = \mathcal{T}_{{\rm meso},j} + \mathcal{T}_{{\rm IDR},j} + \mathcal{T}_{{\rm EDR},j}$ across the three nested scales on each side $j \in \{1, 2\}$ (generalizing Liu et al. 2017; Liu et al. 2022, Eqs. 7, 10, and 11):
$$\mathcal{T}_{{\rm IDR},j} = \frac{(B_{xij} + B_{xej})^2}{2\mu_0} S_j^2 = \frac{B_{zm,i}^2}{2\mu_0}(1 + \epsilon_e)^2, \qquad \mathcal{T}_{{\rm EDR},j} = \frac{B_{xej}^2}{2\mu_0} S_j^2 = \frac{B_{zm,i}^2}{2\mu_0}\epsilon_e^2. \tag{11}$$
By Eqs. (6) and (9), $\mathcal{T}_{{\rm IDR},1} \equiv \mathcal{T}_{{\rm IDR},2}$ and $\mathcal{T}_{{\rm EDR},1} \equiv \mathcal{T}_{{\rm EDR},2}$ are algebraically identical on the two sides. Thus global force balance $\mathcal{T}_1 = \mathcal{T}_2$ reduces in this discretization to $\mathcal{T}_{{\rm meso},1} = \mathcal{T}_{{\rm meso},2}$, equivalently $P_{zz}(z_{i1}) + B_{xi1}^2/(2\mu_0) = P_{zz}(z_{i2}) + B_{xi2}^2/(2\mu_0)$.

**Weak-side Hall-depletion closure assumption (ansatz):** To determine $S_1$ without invoking ad-hoc maximization of $E_X(S_1)$, we **assume** that the symmetric low-$\beta$ ion enthalpy-flux closure of Liu et al. (2022, Eq. 4) carries over to the weak-field side ($j = 1$) of the asymmetric IDR:
$$\Delta P_{zz,1}^{\rm IDR} \equiv P_{zz}(z_{e1}) - P_{zz}(z_{i1}) \simeq \frac{2}{3}\left(\frac{B_{xi1}^2 - B_{xe1}^2}{2\mu_0}\right) \qquad \text{(closure assumption)}. \tag{12}$$
Substituting Eq. (12) into the discretized Side-1 IDR $z$-force balance $(B_{xi1}^2 - B_{xe1}^2)/(2\mu_0) - \Delta P_{zz,1}^{\rm IDR} = \mathcal{T}_{{\rm IDR},1}$ gives
$$S_1 = S_{\rm Hall}(\epsilon_e) \equiv \sqrt{\frac{1}{3}\frac{1 - \epsilon_e}{1 + \epsilon_e}} \qquad \text{(weak-side slope ansatz)}. \tag{13}$$
With $S_1$ fixed by Eq. (13), Side-2 IDR force balance gives $\Delta P_{zz,2}^{\rm IDR} = (B_{xi2}^2 - B_{xe2}^2)/(2\mu_0) - (B_{zm,i}^2/2\mu_0)(1+\epsilon_e)^2 = [(B_{xi2}^2 - B_{xe2}^2)/(2\mu_0)][1 - \frac{1}{3} b_i^2] > 0$, representing quasi-static balance of Side-2 magnetic pressure by the hot Side-1 plasma penetrating across $z_X$ against the Side-2 Hall potential cliff.

**Why Eqs. (12)–(13) are an explicit closure assumption rather than a derivation:**
1. *Breakdown of the low-$\beta$ ion-stream-tube argument at $\beta_1 \gg 1$:* In Liu et al. (2022), Eq. (12) is derived for symmetric $\beta_0 \ll 1$ reconnection by equating $\oint \mathbf{H}_i \cdot d\mathbf{A} \simeq \frac{3}{2}\Delta P_{izz}^{\rm IDR} V_{iz}\ell$ with the magnetic work $\frac{B_{xi}^2-B_{xe}^2}{2\mu_0} V_{iz}\ell$ under incompressible flow ($V_{iz}\ell = \text{const}$), negligible $\Delta P_{ezz}^{\rm IDR}$, and symmetric counter-streaming ballistic ion beams accelerated by Hall $E_z$. In an asymmetric pressure-balanced sheet with $b \ll 1$, Eq. (1) forces $\beta_{i1} \sim f_{i1} b^{-2} \gg 1$, so the incoming Side-1 ion enthalpy flux $H_{iz}(z_{i1}) = \mathcal{O}(\beta_{i1})(B_{xi1}^2/2\mu_0)V_{iz}$ exceeds the magnetic work by $\mathcal{O}(\beta_{i1})$. Consequently, any $\mathcal{O}(\beta_{i1}^{-1})$ departure from stream-tube incompressibility, ion heat-flux divergence $\nabla\cdot\mathbf{Q}_i$, electron pressure variation $\Delta P_{ezz,1}^{\rm IDR}$, 3D pressure redistribution ($\Delta P_{ixx}, \Delta P_{iyy}$), or finite-Larmor-radius mixing ($\rho_{i1}/d_{i1} \sim \sqrt{\beta_{i1}} \gg 1$) enters Eq. (12) at $\mathcal{O}(1)$. Moreover, in asymmetric sheets the Hall $E_z$ is strongly skewed/unipolar toward Side 2 and the ion stagnation point is offset from $z_X$, breaking symmetric counter-streaming acceleration. Thus Eq. (12) cannot be derived from first principles for $\beta_1 \gg 1$.
2. *Exact validity limits of arguments against strong-side selection ($S_2 = S_{\rm Hall}$):* If instead one applied Eq. (12) to Side 2 ($S_2 = S_{\rm Hall}$), then flux conservation (6) gives $S_1 = S_{\rm Hall}/b_i$ and Side-1 IDR force balance yields
   $$\frac{\Delta P_{zz,1}^{\rm IDR}}{(B_{xi1}^2 - B_{xe1}^2)/(2\mu_0)} = 1 - \frac{1}{3}\left(\frac{S_1}{S_{\rm Hall}}\right)^2 = 1 - \frac{1}{3 b_i^2}.$$
   Therefore:
   - The geometric breakdown $S_1 > 1$ occurs **only** for $b_i < S_{\rm Hall}$ ($b_i < 0.4950$ at $m_i/m_e = 1836$; $b_i < 0.3568$ at $m_i/m_e = 25$).
   - A negative Side-1 IDR pressure buildup ($\Delta P_{zz,1}^{\rm IDR} < 0$) occurs **only** for $b_i < 1/\sqrt{3} = 0.5774$ (independent of $m_i/m_e$).
   - For moderate asymmetry ($b_i \in [1/\sqrt{3}, 1]$), **neither** criterion rules out $S_2 = S_{\rm Hall}$ (or an intermediate two-sided closure). Indeed, `verify.py` [2] explicitly finds feasible Side-2 roots with $S_1 < 1$, $\varepsilon_{1,m} > 0$, and $\Delta P_{zz,1}^{\rm IDR} > 0$ at $m_i/m_e = 25, \beta_2 = 0.1$ for $b \in [0.70, 0.95]$ ($S_1 \in [0.382, 0.613]$) and at $m_i/m_e = 1836, \beta_2 = 0.5$ for $b = 0.95$ ($S_1 = 0.549$).

Accordingly, Eq. (13) is adopted strictly as a **single-branch modeling closure** chosen for continuity across the entire interval $b \in (0, 1]$ (avoiding the unphysical $b_i < 1/\sqrt{3}$ breakdown of Side-2 selection) and exact recovery of Liu et al. (2022) at $b = 1$, to be tested directly against asymmetric kinetic simulations (Section 6).

### 5. Mesoscale Inflow, Exhaust Force Balance, Model II (Primary Prediction), and Model I (Diagnostic Baseline)

#### 5.1 Model II (Primary Asymmetric Prediction: Pressure-Balanced Kinetic Hall Model)

Enforcing Eq. (1) ($\beta_1 = (1+\beta_2)/b^2 - 1$), we apply Li & Liu (2021, Eqs. 5 and 7) to each magnetized mesoscale inflow side $j \in \{1, 2\}$ independently ($C_j = 1/(\sqrt{2\beta_{ij}}+1)$, $\bar{B}_j \equiv B_{xij}/B_j$, $\bar{B}_{j,{\rm mid}} = (1+\bar{B}_j)/2$):
$$(1 - \bar{B}_j^2) + \left[\beta_j + \beta_{ij}\left(\sqrt{2\beta_{ij}} + \bar{B}_j\right)\right] C_j (1 - \bar{B}_j) = \varepsilon_j(\bar{B}_{j,{\rm mid}})\, S_j^2 (1 + \bar{B}_j)^2, \tag{14}$$
$$\varepsilon_j(\bar{B}) = 1 + \frac{\beta_{ij}}{2}\left(\frac{1}{\bar{B}} - \frac{1}{\bar{B}^2}\right)\left[1 - C_j(1 - \bar{B})\right]. \tag{15}$$
Given $S_1$ from Eq. (13), Eq. (14) determines $\bar{B}_1$, $B_{xi1} = b\bar{B}_1 B_2$, and $B_{zm,i} = B_{xi1} S_1$; then $S_2$ is the ascending-branch root of $\bar{B}_2(S_2) S_2 = B_{zm,i}/B_2$ (for $\beta_2 \ge 0.0420$ at $m_i/m_e = 1836$, the peak $s_{\rm peak}(\beta_2) > S_1 = 0.4950$ guarantees a unique smooth branch connecting to $S_2(1) = S_1$; at $\beta_2 = 0$, $s_{\rm peak}(0) = \sqrt{\sqrt{5}-2} = 0.4859$ introduces a minor fold only for $m_i/m_e > 1174.5$ and $\beta_2 < 0.0420$).

**Exact high-$\beta$ mesoscale asymptotics:** Writing $\bar{B}_1 = 1 - \eta/\beta_{i1}$ as $\beta_{i1} \to \infty$ in Eqs. (14)–(15) gives $\eta = 4 S_1^2 (1 - \eta/4) \implies \eta = 4 S_1^2/(1 + S_1^2)$, hence
$$\lim_{\beta_{i1}\to\infty} \bar{B}_1 = 1, \qquad \lim_{\beta_{i1}\to\infty} \varepsilon_{1,{\rm mid}} = \frac{1}{1 + S_1^2}, \qquad \lim_{\beta_{i1}\to\infty} \varepsilon_{1,m} = \frac{1 - S_1^2}{1 + S_1^2} > 0. \tag{16}$$
Thus Side 1 remains firehose-stable ($\varepsilon_{1,m} > 0$) for all $S_1 < 1$. Because we enforce straight separatrices ($S_{2,{\rm meso}} = S_2$), $\mathcal{T}_1/\mathcal{T}_2$ in Model II is not identically $1$, lying in $[0.853, 1.069]$ across $(b, \nu) \in [10^{-3}, 1] \times [10^{-2}, 10^2]$ (the residual $\le 15\%$ deficit as $b \to 0$ reflects $\varepsilon_{1,{\rm mid}} \to (1+S_1^2)^{-1} = 0.803$ under strictly straight separatrices, equivalent to an $\sim 8\%$ mesoscale bending of $S_{2,{\rm meso}}$).

Integrating the $x$-momentum equation $\frac{1}{2}\rho\partial_x V_x^2 + \partial_x(B^2/2\mu_0 + P_{ixx}) = \partial_z(\varepsilon B_z B_x/\mu_0)$ over $[0, L] \times [-\delta_1, \delta_2]$ using Eq. (6) and the exact Cassak–Shay inflow volume-flux mixing weights $w_1 = V_{{\rm in},1}/(V_{{\rm in},1}+V_{{\rm in},2}) = B_{xi2}/(B_{xi1}+B_{xi2})$, $w_2 = B_{xi1}/(B_{xi1}+B_{xi2})$ (which recover $w_1 n_1 + w_2 n_2 = n_{*i}$ identically in the incompressible limit) yields the **asymmetric two-population ion-Fermi exhaust momentum balance**:
$$\frac{n_{\rm mid} m_i V_{{\rm out},i}^2}{2} + w_1 \Delta P_{ixx,1}(V_{{\rm out},i}) + w_2 \Delta P_{ixx,2}(V_{{\rm out},i}) + \frac{B_{zm,i}^2}{2\mu_0} = \frac{B_{xi1} B_{xi2}}{2\mu_0}\left(\frac{\varepsilon_{1,m} B_{xi1} + \varepsilon_{2,m} B_{xi2}}{B_{xi1} + B_{xi2}}\right), \tag{17}$$
where $v_{thi,j}^2 = P_{ij}/(m_i n_j) = f_{ij}\beta_j B_j^2/(2\mu_0 m_i n_j)$, $n_{\rm mid} = \frac{1}{2}[w_1 n_1(2 + \mathrm{erf}\,\xi_1) + w_2 n_2(2 + \mathrm{erf}\,\xi_2)]$, $\xi_j \equiv V_{{\rm out},i}/(\sqrt{2}v_{thi,j})$, and (Li & Liu 2021, Eq. 8)
$$\Delta P_{ixx,j}(V) = n_j m_i \left[V^2 + \left(V^2 + v_{thi,j}^2\right)\mathrm{erf}\,\xi_j + V\sqrt{\frac{2}{\pi}}\,v_{thi,j}\,e^{-\xi_j^2}\right]. \tag{18}$$
The predicted normalized reconnection rate of **Model II** is then $R^{(II)} \equiv B_{zm,i} V_{{\rm out},i} / (B_* V_*)$. Equation (17) reproduces Li & Liu (2021, Eq. 12) identically for $b = 1, \nu = 1$ and Liu et al. (2018, Eq. 7) when $\Delta P_{ixx} = 0, \varepsilon_m = 1$.

**Exact asymptotic limits of Model II:**
1. *Symmetric low-$\beta$ ($\beta_0 \to 0, b = 1, \nu = 1$):* As $v_{thi} \to 0$, $\mathrm{erf}\,\xi \to 1$, giving $n_{\rm mid} \to \frac{3}{2} n_0$ and $\Delta P_{ixx} \to 2 n_0 m_i V^2$ (counter-streaming cold reflected ion beams). Hence $\frac{11}{4} n_0 m_i V^2 = \frac{B_{xi}^2}{2\mu_0}(1 - S_1^2)$, reducing $V_{{\rm out},i}$ and $R^{(II)}$ relative to the cold-fluid Model I rate by the exact factor $\sqrt{2/11} = 0.4264$ ($R^{(II)} = 0.0674$ vs $R^{(I)} = 0.1582$ at $m_i/m_e = 1836$; $0.0738$ vs $0.1730$ at $m_i/m_e = 400$).
2. *Symmetric high-$\beta$ ($b=1, \nu=1, \beta_{i0} \gg 1$):* Eq. (16) and the $\xi \ll 1$ expansion $\Delta P_{ixx} \simeq \frac{2\sqrt{2}}{\sqrt{\pi}} n_0 m_i v_{thi0} V$ in Eq. (17) give
   $$R^{(II)} \simeq \frac{\sqrt{\pi}}{4} S_1 \left(\frac{1 - 2S_1^2 - S_1^4}{1 + S_1^2}\right)\frac{1}{\sqrt{\beta_{i0}}}, \tag{19}$$
   which vanishes at the exact firehose cutoff $S_c = \sqrt{\sqrt{2}-1} = 0.64359$ ($2\theta_c = 65.53^\circ$); since $S_1 \le 1/\sqrt{3} = 0.57735 < S_c$ for all $m_i/m_e \ge 1$, the closure never hits the firehose cutoff.
3. *Extreme magnetic asymmetry ($b \to 0, \nu \gg b$):* Here $w_1 \to 1$, $\bar{B}_1, \bar{B}_2, \varepsilon_{\rm eff} \to 1$, $v_{thi1}^2 \simeq f_{i1}(1+\beta_2) B_2^2/(2\mu_0 m_i n_1)$, and equating $w_1\Delta P_{ixx,1}(V) \simeq B_1 B_2/(2\mu_0)$ gives $V_{{\rm out},i} \simeq \frac{\sqrt{\pi}}{4\sqrt{f_{i1}(1+\beta_2)}} V_{A1}$, hence
   $$R^{(II)}(b \to 0,\; \nu \gg b) \simeq \frac{\sqrt{\pi}}{8}\frac{S_1}{\sqrt{f_{i1}(1+\beta_2)}}\sqrt{b}, \qquad E_X \simeq \frac{\sqrt{\pi}}{4}\frac{S_1}{\sqrt{f_{i1}(1+\beta_2)}} B_1 V_{A1}. \tag{20}$$
4. *Inflow Alfvén Mach estimate for $f_{i1} = \mathcal{O}(1)$:* From Eq. (20), as $b \to 0$,
   $$M_{Ai1} \equiv \frac{V_{i1}}{V_{Ai1}} = S_1\frac{V_{{\rm out},i}}{V_{Ai1}} \to \frac{\sqrt{\pi}}{4\sqrt{f_{i1}(1+\beta_2)}} S_1 \le \frac{\sqrt{\pi}}{4\sqrt{f_{i1}}} S_1 \quad (= 0.3102 \text{ for } m_i/m_e=1836, f_{i1}=0.5). \tag{21}$$
   Over the grid $(b, \nu) \in [10^{-3}, 1] \times [10^{-2}, 10^2]$ ($\beta_2=0.05, f_i=0.5, m_i/m_e=1836$), `verify.py` [6] finds $\max M_{Ai1} = 0.3025 < 0.3102$, keeping inflow ram pressure $\le 9.6\%$ of $B_{xi1}^2/(2\mu_0)$ and self-consistently justifying its omission in Eq. (1) whenever $f_{i1}$ is not tiny (note that Eq. (21) scales as $f_{i1}^{-1/2}$ because electron exhaust pressure $\Delta P_{exx}$ is omitted; in the unphysical pure-electron-pressure limit $f_{i1} \to 0$, electron back-pressure would be required).
5. *High-$\beta$ pure density asymmetry ($b = 1, \nu \neq 1, \beta_1=\beta_2=\beta \gg 1$):* Since $P_{i1} = P_{i2} = P_{i0}$, $\Delta P_{ixx} \propto (\sqrt{n_1} + \sqrt{n_2})\sqrt{P_{i0}}\,V$, whereas $V_* \propto n_*^{-1/2} = [(n_1+n_2)/2]^{-1/2}$, yielding the exact Cauchy–Schwarz enhancement
   $$\frac{R^{(II)}(b=1,\nu,\beta\gg 1)}{R^{(II)}(b=1,\nu=1,\beta\gg 1)} = \frac{\sqrt{2(\nu+1)}}{\sqrt{\nu}+1} \in [1, \sqrt{2}]. \tag{22}$$

#### 5.2 Model I (Zero-$\beta$ / Cold-Outflow Diagnostic Baseline — Not Our Asymmetric Prediction)

To illustrate what fails when upstream pressure balance (1) and exhaust Fermi back-pressure (18) are dropped, setting $\beta_1 = \beta_2 = 0$, $\Delta P_{ixx} = 0$, and $\varepsilon_m = 1$ gives $\bar{B}_j = (1 - S_j^2)/(1 + S_j^2)$, $V_{{\rm out},i}^{(I)} = \sqrt{(B_{xi1}B_{xi2} - B_{zm,i}^2)/(\mu_0 m_i n_{*i})}$, and the closed form
$$R^{(I)} = \frac{1 + b}{2}\,\bar{B}_1^{3/2}\bar{B}_2^{1/2}\sqrt{\frac{n_*}{n_{*i}}}\,S_1\sqrt{1 - b\frac{\bar{B}_1}{\bar{B}_2}S_1^2}. \tag{23}$$
At $b = 1, \nu = 1$, Eq. (23) recovers Liu et al. (2022) identically ($R^{(I)} = 0.1582$ for $m_i/m_e=1836$, $0.1730$ for $m_i/m_e=400$); as $b \to 0$, $R^{(I)} \to \frac{1}{2} S_1 \bar{B}_1^{3/2} = 0.11688$ ($\nu \gg b$, vs the closed-form Liu et al. 2018 maximum $R_{\max}(b\to 0) = 0.12325$ at $S_{1,\max} = \sqrt{\sqrt{10}-3} = 0.40284$) and $R^{(I)} \to \frac{1}{2} S_1 \bar{B}_1 = 0.15008$ ($\nu \ll b$). However, Model I (and Liu et al. 2018) suffers three severe deficiencies in asymmetric reconnection: (i) up to a $75\%$ mesoscale tension imbalance ($\mathcal{T}_{{\rm meso},1}/\mathcal{T}_{{\rm meso},2} \to 1.754$, total $\mathcal{T}_1/\mathcal{T}_2 \to 1.564$); (ii) super-Alfvénic weak-field inflow $M_{Ai1} > 1$ for $b < 0.4511$ (Model I) or $b < 0.2309$ (Liu 2018 max) at $\nu = 10$; and (iii) $3.2\text{–}6.0\times$ overprediction of published antiparallel asymmetric full-PIC rates (Section 6).

### 6. Direct Comparison of Model II Against Published Zero-Guide-Field Asymmetric Full-PIC Simulations

We compare **Model II's own predicted rate $R^{(II)} = E_X/(B_* V_*)$** against five published 2D antiparallel ($B_g = 0$, zero shear flow, exact upstream total pressure balance) asymmetric full-PIC simulations from four independent groups (all at $m_i/m_e = 25$), plus one secondary higher-mass-ratio ($m_i/m_e = 100$) cross-check. Every run's upstream pressure balance $P_1 + B_1^2/2 = P_2 + B_2^2/2$ and conversion to exact Cassak–Shay normalization $E_X/(B_* V_*)$ is verified in `verify.py` [4]:

| Published 2D Full-PIC Run ($B_g=0$, $v_{\rm shear}=0$, $m_i/m_e=25$) | Box ($d_{i0}$) | $b$ | $\nu$ | $\beta_2$ | $\beta_1$ | $f_i$ | $R_{\rm PIC} = E_X/(B_*V_*)$ | **Model II $R^{(II)}$ (E1 / E2)** | Model II Error (E1) | Model I $R^{(I)}$ | Liu 2018 $R_{\max}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Doss et al. (2016) Set $n$** (Table II, sheets $E_T, E_B$) | $102.4\times 51.2$ | $1.000$ | $3.0$ | $2.400$ | $2.40$ | $2/3$ | **$0.0626$** ($0.0613\text{–}0.0632$) | **$0.0597$** / $0.0596$ | **$-4.6\%$** | $0.1998$ ($3.19\times$) | $0.2012$ |
| **Doss et al. (2016) Set $B$** (Table II, sheets $E_T, E_B$) | $204.8\times 102.4$ | $1/3$ | $1.0$ | $0.356$ | $11.20$ | $2/3$ | **$0.0413$** ($0.0372\text{–}0.0448$) | **$0.0510$** / $0.0510$ | **$+23.4\%$** | $0.1579$ ($3.82\times$) | $0.1595$ |
| **Aunai et al. (2013) Run FC** (vector EPS Fig. 4, plateau / peak) | $64.0\times 25.6$ | $1/3$ | $3.0$ | $0.444$ | $12.00$ | $5/6$ | **$0.0402$** ($0.0402\text{–}0.0420$) | **$0.0454$** / $0.0445$ | **$+13.0\%$** ($+8.0\%$ pk) | $0.1553$ ($3.87\times$) | $0.1564$ |
| **Zenitani et al. (2017)** (vector PDF Fig. 2b, spatial mean / X-line) | $128.0\times 25.6$ | $1/3$ | $3.0$ | $0.444$ | $12.00$ | $5/6$ | **$0.0417$** ($0.0417\text{–}0.0435$) | **$0.0454$** / $0.0445$ | **$+8.8\%$** ($+4.2\%$ X) | $0.1553$ ($3.72\times$) | $0.1564$ |
| **Liang et al. (2024) $M_A=0$** (Sec. 3.1 steady / Fig. 3b peak) | $51.2\times 25.6$ | $1/3$ | $2.0$ | $0.889$ | $16.00$ | $2/3$ | **$0.0260$** ($0.0260\text{–}0.0310$) | **$0.0438$** / $0.0432$ | **$+68.6\%$** ($+41.4\%$ pk) | $0.1560$ ($6.00\times$) | $0.1573$ |

**Honest assessment of agreement and discrepancy:**
- *What Model II gets right:* Across all five runs, enforcing upstream pressure balance and two-population ion-Fermi back-pressure brings the predicted rate into the right physical regime ($0.0438\text{–}0.0597$ vs PIC $0.0260\text{–}0.0626$), eliminating the $3.2\text{–}6.0\times$ overprediction of Model I and Liu et al. (2018), and agreeing to within $-4.6\%$ to $+23.4\%$ on the four larger-box runs (Doss Set $n$, Doss Set $B$, Aunai Run FC, Zenitani 2017). Model II also reproduces the qualitative drop from pure density asymmetry ($b=1$, $R_{\rm PIC}=0.0626$) to magnetic asymmetry ($b=1/3$, $R_{\rm PIC}=0.040\text{–}0.042$). On the secondary higher-mass-ratio cross-check of **Hesse et al. (2021)** ($m_i/m_e=100, B_g=0, b=5/7, \nu=52/3, \beta_2=0.1469, \beta_1=1.248, f_i=5/6$, box $102.4\times 51.2\,d_i$), Model II predicts $R^{(II)} = 0.0722$ ($E_y = 0.0954$), consistent with raster Fig. 4b ($E_y \approx 0.10\text{–}0.12$, $R \approx 0.08\text{–}0.09$), whereas Model I predicts $R^{(I)} = 0.1820$ ($E_y = 0.2404$).
- *Systematic positive bias at high $\beta_1$ ($b = 1/3, \beta_1 = 11.2\text{–}16.0$) and its physical origin:* Model II overpredicts **every** $b=1/3$ run ($+8.8\%$ to $+68.6\%$, worst at $\beta_1 = 16.0$ in Liang et al. 2024). Three factors account for this bias:
  1. **Breakdown of the low-$\beta$ weak-side slope closure $S_1 = S_{\rm Hall}$ at $\beta_1 \gg 1$:** Liang et al. (2024, Sec. 3.2) directly measure the IDR aspect ratio $\delta/L \approx 0.10$, less than half of Model II's $S_{\rm eff} = 0.2372$ (from $S_1 = S_{\rm Hall}(25) = 0.3568$). Evaluating Model II's asymmetric inflow + Fermi exhaust equations (14)–(18) at the measured $S_{\rm eff} = 0.10$ ($S_1 = 0.1501, S_2 = 0.0499$) yields $R = \mathbf{0.0209}$ ($-19.6\%$ relative to $R_{\rm PIC} = 0.026$, closely matching the $-4\%$ to $-20\%$ offset seen in Li & Liu 2021's symmetric finite-$\beta$ VPIC benchmarks!). This isolates the $+68.6\%$ overshoot specifically to the unproved $S_1 = S_{\rm Hall}$ slope ansatz at high $\beta_1$.
  2. **Omitted electron exhaust heating $\Delta P_{exx}$:** Adding $\Delta P_{exx} > 0$ (observed in asymmetric antiparallel PIC, e.g. Abova-Volkova et al. 2026) to Eq. (17) further slows $V_{{\rm out},i}$ and lowers $R^{(II)}$.
  3. **Finite periodic-box flux depletion in Liang et al. (2024):** Their $51.2 \times 25.6\,d_{i0}$ box shows $\sim 10\%$ upstream asymptotic magnetic-field depletion by $t=50\text{--}70$ (Fig. 6f), lowering $E_X$ normalized to initial $B_{*0} V_{*0}$ relative to instantaneous upstream parameters.
- *Why guide-field runs (Genestreti et al. 2020 Run 2) and MMS observations (Heuer et al. 2025) are excluded as validation:* In Aunai et al. (2013, Fig. 4, vector EPS `all.eps`), adding a guide field $B_{gf} = 1.0$ (Run FG) to the exact same $b=1/3, \nu=3$ equilibrium raises $R_{\rm PIC}$ from $0.0402 \to 0.0699$ ($+74.2\%$, plateau) and $0.0420 \to 0.0728$ ($+73.2\%$, peak), reflecting guide-field suppression of exhaust firehose/Fermi outflow reduction (Haggerty et al. 2018). Because Genestreti et al. (2020) Run 2 includes a strong guide field $B_M = -B_1$ (Heuer et al. 2025, Appendix A)—and because comparing Heuer et al.'s symmetric eigenvalue proxy $\mathcal{R}_{\rm sym}(S_X) = 0.1821$ rather than Model II's own rate $R^{(II)} = 0.0493$ is invalid—Run 2 is **excluded** as support for Model II. Likewise, Model II's predicted plateau at $m_i/m_e = 1836$ ($R^{(II)} = 0.0711 \pm 5.4\%$ for $f_i = 0.5$) is **not** claimed to explain Heuer et al. (2025)'s MMS null correlation, since MMS magnetopause events generally carry finite guide fields and are diagnosed with $\mathcal{R}_{\rm sym}(S_X)$.

## Verification

All analytical limits, closure-assumption bounds, symmetric VPIC comparisons, five-run zero-guide-field asymmetric full-PIC benchmarks, guide-field exclusion diagnostics, and parameter sweeps are reproduced by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network, root tolerances $10^{-13}$, runtime $0.70\text{ s}$, exit status `0`). Verbatim execution output:

```text
================================================================================
VERIFICATION SUITE FOR PC-002646 (REVISED): ASYMMETRIC COLLISIONLESS RECONNECTION
================================================================================

[1] Exact Closed-Form Extrema, Firehose Cutoff & Fold Thresholds
  Liu 2017 sym exact max:    S* = 0.329386 (18.231 deg), R_max = 0.201162
  Liu 2018 b->0 exact max:   S1* = 0.402837 (21.941 deg), R_max = 0.123249, Tmeso1/Tmeso2 = 1.4250
  Liu 2018 (b=0.3, nu=10):   S1* = 0.3873, S2* = 0.0872, R_max = 0.1520
  Li & Liu 2021 low-b max:   R_max(beta0=0.001) = 0.0858 at S = 0.3294
  Zero-beta flux peak:       s_pk = 0.485868, (m_i/m_e)_fold = 1174.47, beta2_fold(1836) = 0.04195
  High-beta firehose cutoff: S_c = 0.643594 (2*theta_c = 65.53 deg) > 1/sqrt(3) = 0.577350

[2] Side-2 Selection (S_2 = S_Hall) Feasibility Audit (Closure Assumption Bounds)
  Exact algebraic bounds for S_2 = S_Hall:
    S_1 = S_Hall/b_i > 1              iff b_i < S_Hall = 0.4950 (mi/me=1836) or 0.3568 (mi/me=25)
    Delta P_zz,1^(IDR) < 0            iff b_i < 1/sqrt(3) = 0.5774 (independent of mi/me)
    mi/me=  25.0, beta2=0.10, b=0.9500: FEASIBLE S1=0.3822<1, b_i=0.9337, eps1_m=+0.9825, dP1_IDR/dPm1=+0.6176
    mi/me=  25.0, beta2=0.10, b=0.8500: FEASIBLE S1=0.4478<1, b_i=0.7968, eps1_m=+0.9467, dP1_IDR/dPm1=+0.4750
    mi/me=  25.0, beta2=0.10, b=0.7500: FEASIBLE S1=0.5449<1, b_i=0.6548, eps1_m=+0.8669, dP1_IDR/dPm1=+0.2227
    mi/me=  25.0, beta2=0.10, b=0.7000: FEASIBLE S1=0.6129<1, b_i=0.5822, eps1_m=+0.7902, dP1_IDR/dPm1=+0.0166
    mi/me=  25.0, beta2=0.10, b=0.6000: FEASIBLE S1=0.7937<1, b_i=0.4496, eps1_m=+0.4963, dP1_IDR/dPm1=-0.6491
    mi/me=  25.0, beta2=0.10, b=0.3333: no root S1 in (0, 1)
    mi/me=1836.0, beta2=0.50, b=0.9500: FEASIBLE S1=0.5490<1, b_i=0.9015, eps1_m=+0.8912, dP1_IDR/dPm1=+0.5899
    mi/me=1836.0, beta2=0.10, b=0.7000: no root S1 in (0, 1)

[3] Symmetric Limits: Liu et al. (2022) & Li & Liu (2021) VPIC (m_i/m_e=400, f_i=0.5)
  Sym beta=0, mi/me=1836.0: eps_e=0.1528, S=0.4950 (26.33 deg), dP_X/Pm0=0.2459, R_I=0.1582, R_II=0.0674 (ratio=sqrt(2/11)=0.4264)
  Sym beta=0, mi/me= 400.0: eps_e=0.2236, S=0.4599 (24.70 deg), dP_X/Pm0=0.2850, R_I=0.1730, R_II=0.0738 (ratio=sqrt(2/11)=0.4264)
  Sym beta=0, mi/me=  75.0: eps_e=0.3398, S=0.4053 (22.06 deg), dP_X/Pm0=0.3536, R_I=0.1909, R_II=0.0814 (ratio=sqrt(2/11)=0.4264)
  Sym beta=0, mi/me=  25.0: eps_e=0.4472, S=0.3568 (19.64 deg), dP_X/Pm0=0.4242, R_I=0.1998, R_II=0.0852 (ratio=sqrt(2/11)=0.4264)
  beta0= 0.01: R_II=0.0737 (matches Liu 2022 Li-Liu estimate ~0.075; Fig. 1c VPIC Ey ~0.090)
  beta0= 0.25: Bxi/Bx0=0.6941, eps_m=0.9684, Vout/VA=0.2227, R_II=0.0711 vs VPIC=0.0823 [0.0653,0.1054] (-13.6%)
  beta0= 1.00: Bxi/Bx0=0.7651, eps_m=0.9115, Vout/VA=0.1851, R_II=0.0651 vs VPIC=0.0719 [0.0606,0.0813] ( -9.4%)
  beta0=10.00: Bxi/Bx0=0.9239, eps_m=0.7811, Vout/VA=0.0913, R_II=0.0388 vs VPIC=0.0405 [0.0369,0.0446] ( -4.2%)
  beta0=40.00: Bxi/Bx0=0.9739, eps_m=0.7259, Vout/VA=0.0477, R_II=0.0213 vs VPIC=0.0267 [0.0166,0.0381] (-20.0%)
  Exact high-beta symmetric law: R_II = 0.0793/sqrt(beta_i0) (1836), 0.0895/sqrt(beta_i0) (400); at beta0=1e6 ratio=1.001741

[4] Direct Benchmark: Model II Own Rate E_X/(B*V*) vs Published Zero-Guide-Field Asymmetric Full-PIC
  Run                      |   b   nu  beta2  beta1  f_i  | R_PIC (range)        | R_II(E1) R_II(E2) err(E1) |  R_I   R_L18  R_I/PIC
  -------------------------------------------------------------------------------------------------------------------------------
  Doss16 Set n (Table II)  | 1.000  3.0 2.400   2.40 0.67 | 0.0626 (0.061-0.063) |  0.0597   0.0596    -4.6% | 0.1998 0.2012   3.19x
  Doss16 Set B (Table II)  | 0.333  1.0 0.356  11.20 0.67 | 0.0413 (0.037-0.045) |  0.0510   0.0510   +23.4% | 0.1579 0.1595   3.82x
  Aunai13 Run FC (EPS F4)  | 0.333  3.0 0.444  12.00 0.83 | 0.0402 (0.040-0.042) |  0.0454   0.0445   +13.0% | 0.1553 0.1564   3.87x
  Zenitani17 (PDF Fig 2b)  | 0.333  3.0 0.444  12.00 0.83 | 0.0417 (0.042-0.044) |  0.0454   0.0445    +8.8% | 0.1553 0.1564   3.72x
  Liang24 MA=0 (Sec 3.1)   | 0.333  2.0 0.889  16.00 0.67 | 0.0260 (0.026-0.031) |  0.0438   0.0432   +68.6% | 0.1560 0.1573   6.00x
  Liang24 geometry check: Model II S_eff=0.2372 -> R=0.0438 (+68.6%); at measured delta/L=0.10 (S1=0.1501, S2=0.0499) -> R=0.0209 (-19.6% vs PIC 0.026)
  Secondary cross-check Hesse21 (mi/me=100, Bg=0, b=5/7, nu=52/3, beta2=0.1469, beta1=1.248): R_II=0.0722/0.0724 (Ey=0.0954) vs R_I=0.1820 (Ey=0.2404); raster Fig. 4b Ey~0.10-0.12 (R~0.08-0.09)
  Guide-field contrast Aunai13 FC (Bg=0) -> FG (Bg=1): plateau R=0.0402 -> 0.0699 (+74.2%), peak R=0.0420 -> 0.0728 (+73.2%)
  EXCLUDED guide-field Run 2 (Genestreti20, BM=-B1, mi/me=75): Model II own R=0.0493 != proxy R_sym(S_X)=0.1821 (not used for validation)

[5] Theoretical Sweep at m_i/m_e=1836 (nu=10, beta2=0.1, f_i=0.5; Untested in PIC)
    b    beta1  |  R_L18   R_I    R_II  | B1i/B1  S2     S_eff   S_X  | T1/T2(I) T1/T2(II) | M_Ai1(I) M_Ai1(II)
   1.00    0.10 | 0.2012 0.1582 0.0669 | 0.6288 0.4950 0.4950 0.4950 |  1.000     1.000   |   0.580    0.228
   0.70    1.24 | 0.1849 0.1664 0.0745 | 0.7521 0.3134 0.4042 0.3938 |  1.435     1.053   |   0.802    0.234
   0.50    3.40 | 0.1695 0.1553 0.0742 | 0.8361 0.2282 0.3616 0.3361 |  1.506     1.003   |   0.952    0.239
   0.40    5.87 | 0.1610 0.1486 0.0721 | 0.8788 0.1856 0.3403 0.3031 |  1.528     0.973   |   1.059    0.245
   0.30   11.22 | 0.1520 0.1413 0.0677 | 0.9205 0.1420 0.3185 0.2651 |  1.544     0.941   |   1.213    0.252
   0.20   26.50 | 0.1428 0.1336 0.0596 | 0.9585 0.0966 0.2958 0.2186 |  1.555     0.909   |   1.468    0.262
   0.15   47.89 | 0.1380 0.1296 0.0534 | 0.9747 0.0731 0.2840 0.1902 |  1.559     0.894   |   1.684    0.268
   0.10  109.00 | 0.1332 0.1254 0.0449 | 0.9878 0.0491 0.2720 0.1559 |  1.562     0.879   |   2.047    0.276
   0.05  439.00 | 0.1282 0.1212 0.0325 | 0.9967 0.0247 0.2598 0.1106 |  1.563     0.865   |   2.869    0.285
   0.01 10999.00 | 0.1243 0.1177 0.0147 | 0.9999 0.0049 0.2500 0.0495 |  1.564     0.855   |   6.368    0.293
  Sensitivity f_i=0.500 (b in [0.3,1.0]): mean R_II=0.0711 +/- 5.4%
  Sensitivity f_i=0.667 (b in [0.3,1.0]): mean R_II=0.0676 +/- 6.5%
  Sensitivity f_i=0.833 (b in [0.3,1.0]): mean R_II=0.0647 +/- 7.7%
  Mixing-weight sensitivity (b=0.3, nu=10, beta2=0.1): volume-flux R=0.0677 vs equal-weight R=0.0908 (+34.1%)
  Asymptotics (mi/me=1836): Model I b->0 (nu>>b)=0.11688, (nu<<b)=0.15008
  Model II b->0 (nu>>b, f_i1=0.5): R_II = 0.15508*sqrt(b/(1+beta2)) (at b=1e-4, beta2=0: num=0.001551, asymp=0.001551)
  High-beta density asymmetry (b=1, beta=1e3): nu=100 ratio=1.2917 (exact=1.2921), nu=1e5=1.4091 (limit sqrt(2)=1.4142)

[6] Inflow Alfvén Mach Check, Tension Balance Residual & Parameter Scaling
  Grid check (b in [1e-3,1], nu in [1e-2,1e2], beta2=0.05, f_i=0.5, mi/me=1836):
    Model II max M_Ai1 = 0.3025 <= b->0 estimate 0.3102 (scales as f_i1^(-1/2))
    Model I  max M_Ai1 = 20.10; super-Alfvenic threshold (nu=10): b_sonic(Model I)=0.4511, b_sonic(Liu18)=0.2309
    Tension ratio T1/T2: Model I up to 1.564 (meso 1.754) vs Model II in [0.853, 1.069]
    Model II (nu=10, beta2=0.1, f_i=0.5): peak R=0.0749 at b=0.610, 50% crossover at b_1/2=0.0674
    High-beta1 closure depletion (b->0): Delta P_dep/(B1^2/2mu0) = 1.1184 (asymp 1.1184)
    Birn et al. (2010) compressible factor r (gamma=5/3, beta2=0.1): b=1.00->r=2.200, b=0.50->r=1.375, b=0.30->r=1.196, b=0.10->r=1.058, b=0.01->r=1.005
  Mass-ratio scaling (b=0.3, nu=3, beta2=0.1, f_i=0.5):
    mi/me=  25.0: eps_e=0.4472, S1=0.3568, S2=0.1043, R_I=0.1521, R_II=0.0562
    mi/me=  75.0: eps_e=0.3398, S1=0.4053, S2=0.1177, R_I=0.1530, R_II=0.0611
    mi/me= 100.0: eps_e=0.3162, S1=0.4161, S2=0.1207, R_I=0.1526, R_II=0.0621
    mi/me= 400.0: eps_e=0.2236, S1=0.4599, S2=0.1326, R_I=0.1486, R_II=0.0657
    mi/me=1836.0: eps_e=0.1528, S1=0.4950, S2=0.1420, R_I=0.1431, R_II=0.0681
  Density sweep at b=0.3, beta2=0.1, mi/me=1836, f_i=0.5 (E1 vs E2):
    nu= 0.01: R_II(E1)=0.0986, R_II(E2)=0.0944, Vout/V*=0.3330, M_Ai1=0.0669
    nu= 0.10: R_II(E1)=0.0829, R_II(E2)=0.0804, Vout/V*=0.2800, M_Ai1=0.1567
    nu= 0.30: R_II(E1)=0.0752, R_II(E2)=0.0757, Vout/V*=0.2538, M_Ai1=0.2009
    nu= 1.00: R_II(E1)=0.0699, R_II(E2)=0.0699, Vout/V*=0.2362, M_Ai1=0.2318
    nu= 3.00: R_II(E1)=0.0681, R_II(E2)=0.0679, Vout/V*=0.2299, M_Ai1=0.2454
    nu=10.00: R_II(E1)=0.0677, R_II(E2)=0.0674, Vout/V*=0.2285, M_Ai1=0.2520
    nu=50.00: R_II(E1)=0.0678, R_II(E2)=0.0675, Vout/V*=0.2289, M_Ai1=0.2555

================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 0.70 s.
================================================================================
```

## Sources

Every source listed below was downloaded to the working directory, read directly (LaTeX source, vector figures, and/or PDF), and verified against its arXiv source page and published DOI metadata:

1. **Liu, Y.-H., Hesse, M., Genestreti, K., Nakamura, R., Burch, J. L., Cassak, P. A., Bessho, N., Eastwood, J. P., Phan, T., Swisdak, M., Toledo-Redondo, S., Hoshino, M., Norgren, C., Ji, H., & Nakamura, T. K. M. (2025)**, *Ohm's Law, the Reconnection Rate, and Energy Conversion in Collisionless Magnetic Reconnection*, Space Science Reviews 221, 16, DOI: `10.1007/s11214-025-01142-0`, [arXiv:2406.00875](https://arxiv.org/abs/2406.00875) (Secs. 3.1–3.2; also summarizes Cassak & Shay 2007, 2008, 2009 and Birn et al. 2010).
2. **Heuer, S. V., Genestreti, K. J., Liu, Y.-H., Shuster, J. R., Li, X., Torbert, R. B., & Burch, J. L. (2025)**, *Investigating the Dependence of Normalized Reconnection Rate on Upstream Plasma Parameters*, Geophysical Research Letters 52, e2025GL118895, DOI: `10.1029/2025GL118895`, [arXiv:2503.07905](https://arxiv.org/abs/2503.07905) (main text, Eq. 1, and Appendix A detailing Genestreti et al. 2020 Run 2's guide field $B_M = -B_1$).
3. **Liu, Y.-H., Hesse, M., Guo, F., Daughton, W., Li, H., Cassak, P. A., & Shay, M. A. (2017)**, *Why does Steady-State Magnetic Reconnection have a Maximum Local Rate of Order 0.1?*, Phys. Rev. Lett. 118, 085101, DOI: `10.1103/PhysRevLett.118.085101`, [arXiv:1611.07859](https://arxiv.org/abs/1611.07859).
4. **Liu, Y.-H., Hesse, M., Cassak, P. A., Shay, M. A., Wang, S., & Chen, L.-J. (2018)**, *On the Collisionless Asymmetric Magnetic Reconnection Rate*, Geophys. Res. Lett. 45, 3311–3318, DOI: `10.1002/2017GL076460`, [arXiv:1711.06708](https://arxiv.org/abs/1711.06708).
5. **Li, X., & Liu, Y.-H. (2021)**, *The Effect of Thermal Pressure on Collisionless Magnetic Reconnection Rate*, Astrophys. J. 912, 152, DOI: `10.3847/1538-4357/abf48c`, [arXiv:2104.00173](https://arxiv.org/abs/2104.00173) (Secs. 1–5 and vector Fig. 5 `model3.pdf`).
6. **Liu, Y.-H., Cassak, P., Li, X., Hesse, M., Lin, S.-C., & Genestreti, K. (2022)**, *First-principles theory of the rate of magnetic reconnection in magnetospheric and solar plasmas*, Communications Physics 5, 97, DOI: `10.1038/s42005-022-00854-x`, [arXiv:2203.14268](https://arxiv.org/abs/2203.14268) (full text and Fig. 1 `Hall.pdf`).
7. **Cassak, P. A., Liu, Y.-H., & Shay, M. A. (2017)**, *A review of the 0.1 reconnection rate problem*, J. Plasma Phys. 83, 715830501, DOI: `10.1017/S0022377817000666`, [arXiv:1708.03449](https://arxiv.org/abs/1708.03449).
8. **Malakit, K., Shay, M. A., Cassak, P. A., & Ruffolo, D. (2013)**, *New Electric Field in Asymmetric Magnetic Reconnection*, Phys. Rev. Lett. 111, 135001, DOI: `10.1103/PhysRevLett.111.135001`, [arXiv:1309.3008](https://arxiv.org/abs/1309.3008) (arXiv preprint title: *A New Electric Field in Asymmetric Magnetic Reconnection*).
9. **Haggerty, C. C., Shay, M. A., Chasapis, A., Phan, T. D., Drake, J. F., Malakit, K., Cassak, P. A., & Kieokaew, R. (2018)**, *The reduction of magnetic reconnection outflow jets to sub-Alfvénic speeds*, Phys. Plasmas 25, 102120, DOI: `10.1063/1.5050530`, [arXiv:1804.09805](https://arxiv.org/abs/1804.09805).
10. **Doss, C. E., Cassak, P. A., & Swisdak, M. (2016)**, *Particle-in-cell simulation study of the scaling of asymmetric magnetic reconnection with in-plane flow shear*, Phys. Plasmas 23, 082107, DOI: `10.1063/1.4960324`, [arXiv:1607.05611](https://arxiv.org/abs/1607.05611) (Tables I–II, Set $n$ and Set $B$ zero-shear-flow benchmarks).
11. **Aunai, N., Hesse, M., Zenitani, S., Kuznetsova, M., Black, C., Evans, R., & Smets, R. (2013)**, *Comparison between hybrid and fully kinetic models of asymmetric magnetic reconnection: Coplanar and guide field configurations*, Phys. Plasmas 20, 022902, DOI: `10.1063/1.4792250`, [arXiv:1302.0506](https://arxiv.org/abs/1302.0506) (Run FC coplanar benchmark and Run FG guide-field contrast extracted from vector EPS `all.eps`, Fig. 4).
12. **Zenitani, S., Hasegawa, H., & Nagai, T. (2017)**, *Electron dynamics surrounding the X line in asymmetric magnetic reconnection*, J. Geophys. Res. Space Physics 122, 7396–7413, DOI: `10.1002/2017JA023969`, [arXiv:1702.07244](https://arxiv.org/abs/1702.07244) (Pritchett 2008 equilibrium in $128\times 25.6\,d_i$ box, $E_y(z)$ extracted from vector PDF `fig2_ohm.pdf`, Fig. 2b).
13. **Liang, H., Chen, L.-J., Bessho, N., & Ng, J. (2024)**, *Impact of the Out-of-Plane Flow Shear on Magnetic Reconnection at the Flanks of Earth's Magnetopause*, J. Geophys. Res. Space Physics 129, e2024JA033154, DOI: `10.1029/2024JA033154`, [arXiv:2409.16575](https://arxiv.org/abs/2409.16575) (Secs. 2, 3.1, 3.2, Figs. 3b and 6f, $M_A = 0$ zero-out-of-plane-flow-shear baseline rate and measured IDR aspect ratio $\delta/L \approx 0.10$).
14. **Hesse, M., Norgren, C., Tenfjord, P., Burch, J. L., Liu, Y.-H., Bessho, N., Chen, L.-J., Wang, S., Kolstø, H., Spinnangr, S. F., Ergun, R. E., Moretto, T., & Kwagala, N. K. (2021)**, *A New Look at the Electron Diffusion Region in Asymmetric Magnetic Reconnection*, J. Geophys. Res. Space Physics 126, e2020JA028456, DOI: `10.1029/2020JA028456`, [arXiv:2007.03379](https://arxiv.org/abs/2007.03379) (Sec. 2 Eqs. 1–3 and Fig. 4b, secondary $m_i/m_e = 100$ cross-check).
15. **Shay, M. A., Phan, T. D., Haggerty, C. C., Fujimoto, M., Drake, J. F., Malakit, K., Cassak, P. A., & Swisdak, M. (2016)**, *Kinetic signatures of the region surrounding the X line in asymmetric (magnetopause) reconnection*, Geophys. Res. Lett. 43, 4145–4154, DOI: `10.1002/2016GL069034`, [arXiv:1602.00779](https://arxiv.org/abs/1602.00779).
16. **Abova-Volkova, A., Cassak, P. A., Haggerty, C. C., & Shay, M. A. (2026)**, *Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection*, Phys. Plasmas 33, 122111, DOI: `10.1063/5.0354821`, [arXiv:2612.00889](https://arxiv.org/abs/2612.00889).

## Comparison with known results

**Earlier Physics Commons submissions:** None (0 earlier issues found on `OpenRSI-Foundation/physics-commons` matching `PC-2646` or `PC-002646` other than issue `#11409` itself, which this submission revises).

| Model / Study | Selects $(S_1, S_2)$? | Enforces $\beta_1 = (1+\beta_2)/b^2 - 1$? | Symmetric limit ($b=1, \beta_2 \to 0$) | Five zero-$B_g$ asymmetric PIC runs ($m_i/m_e=25$, $R_{\rm PIC}=0.026\text{–}0.063$) | Extreme asymmetry ($b \to 0, \nu \gg b$) | Global $\mathcal{T}_1/\mathcal{T}_2$ & inflow $M_{Ai1}$ |
|---|---|---|---|---|---|---|
| **Cassak & Shay (2007)** (via arXiv:2406.00875) | No ($\delta/L$ free) | No (incompressible) | $R = \delta/L$ | Requires empirical $\delta/L$ | $R = \delta/L$ (constant) | Not constrained |
| **Birn et al. (2010)** (via arXiv:2406.00875) | No ($\delta/L$ free) | Yes (fluid enthalpy $r$) | $r = 2.200$ ($\beta_2=0.1, \gamma=5/3$) | Fluid enthalpy only (no Fermi drag) | $r \to 1.000$ | Fluid enthalpy only |
| **Liu et al. (2018)** (arXiv:1711.06708) | No (ad-hoc $\max_{S_1} E_y$) | No ($\beta_1 = \beta_2 = 0$) | $R_{\max} = 0.2012$ ($S^*=0.3294$) | $0.156\text{–}0.201$ ($3.2\text{–}6.0\times$ too high) | $R_{\max} \to 0.12325$ ($S_1^*=0.40284$) | $\mathcal{T}_{{\rm meso},1}/\mathcal{T}_{{\rm meso},2} \to 1.425$; $M_{Ai1} > 1$ for $b < 0.231$ |
| **Li & Liu (2021)** (arXiv:2104.00173) | No (ad-hoc $\max_\theta E_R$) | Symmetric only ($b=1$) | $R_{\max} = 0.0858$ ($\beta_0=0.001$), $0.1/\sqrt{\beta_{i0}}$ | Not applicable ($b=1$ only) | Not applicable | Symmetric only |
| **Liu et al. (2022)** (arXiv:2203.14268) | Yes (symmetric low-$\beta$ Hall) | Symmetric low-$\beta$ only | $R = 0.1582$ ($1836$), $0.1730$ ($400$) | Not applicable ($b=1$ only) | Not applicable | Symmetric only |
| **Heuer et al. (2025)** (arXiv:2503.07905) | Empirical MMS gradients | Empirical (finite $B_g$) | $\mathcal{R}_{\rm sym}(S_X) \in [0.15, 0.20]$ | Not directly comparable (Run 2 has $B_M=-B_1$ & uses proxy) | Untested ($b \ge 0.15$ in MMS) | Uses $\mathcal{R}_{\rm sym}(S_X)$ proxy |
| **Model I (Diagnostic zero-$\beta$ baseline)** | Assumed weak-side $S_1 = S_{\rm Hall}$ | No (omits pressure balance) | Exact Liu 2022 ($0.1582$ / $0.1730$) | $0.1553\text{–}0.1998$ ($3.19\text{–}6.00\times$ too high) | $R^{(I)} \to 0.11688$ ($\nu \gg b$); $0.15008$ ($\nu \ll b$) | $\mathcal{T}_1/\mathcal{T}_2 \le 1.564$; $M_{Ai1} > 1$ for $b < 0.451$ |
| **Model II (Primary asymmetric prediction)** | Assumed weak-side $S_1 = S_{\rm Hall}$ | **Yes** (inflow & ion-Fermi outflow) | $R^{(II)} = 0.0674$ ($1836$), $0.0738$ ($400$); matches Li & Liu VPIC ranges | **$0.0438\text{–}0.0597$** ($-4.6\%$ to $+23.4\%$ on 4 larger-box runs; $+68.6\%$ on Liang 2024) | $R^{(II)} \simeq 0.1551\sqrt{b/(1+\beta_2)}$ ($f_{i1}=0.5$, untested) | $\mathcal{T}_1/\mathcal{T}_2 \in [0.853, 1.069]$; $M_{Ai1} \le 0.3102$ ($f_{i1}=0.5$) |

### Summary of Quantitative Comparisons

1. **Symmetric limit ($b = 1, \nu = 1$):** Model I reproduces Liu et al. (2022) identically ($R = 0.1582$ at $m_i/m_e=1836$; $0.1730$ at $400$). Model II reduces the low-$\beta$ rate by the exact cold-Fermi factor $\sqrt{2/11} = 0.4264$ ($0.0737$ at $m_i/m_e=400, \beta_0=0.01$, matching Liu et al. 2022's Li-&-Liu-based estimate of $\sim 0.075$, while sitting $\sim 18\%$ below the Fig. 1c VPIC curve $E_y \approx 0.090$). Across all four symmetric finite-$\beta$ VPIC runs of Li & Liu (2021, Fig. 5d, $m_i/m_e=400, f_i=0.5$), Model II predicts $0.0711, 0.0651, 0.0388, 0.0213$ at $\beta_0 = 0.25, 1, 10, 40$, all lying within the published VPIC min–max time-averaging bars ($0.0823\,[0.0653\text{–}0.1054]$, $0.0719\,[0.0606\text{–}0.0813]$, $0.0405\,[0.0369\text{–}0.0446]$, $0.0267\,[0.0166\text{–}0.0381]$, $-4.2\%$ to $-20.0\%$ relative to the time means) without maximizing over opening angle.
2. **Asymmetric antiparallel ($B_g = 0$, zero shear flow) full-PIC benchmarks:** Model II is directly tested in $E_X/(B_* V_*)$ units against five published $m_i/m_e = 25$ full-PIC simulations (Doss et al. 2016 Set $n$ and Set $B$, Aunai et al. 2013 Run FC, Zenitani et al. 2017, Liang et al. 2024 $M_A = 0$) and one secondary $m_i/m_e = 100$ raster cross-check (Hesse et al. 2021). Model II improves dramatically over zero-$\beta$ models (cutting $3.2\text{–}6.0\times$ errors to $-4.6\%$ to $+23.4\%$ on the four larger-box $m_i/m_e=25$ runs), while revealing a clear systematic positive bias ($+8.8\%$ to $+68.6\%$) on high-$\beta_1$ ($b=1/3, \beta_1=11\text{–}16$) runs traceable primarily to the unproved weak-side low-$\beta$ slope closure $S_1 = S_{\rm Hall}$ (Section 6).
3. **Untested predictions distinguishing Model II from fluid/zero-$\beta$ models:** At $b \lesssim 0.1$ ($\nu \gg b$), Model II predicts suppression $R^{(II)} \propto f_{i1}^{-1/2}\sqrt{b/(1+\beta_2)}$ (dropping $50\%$ below peak at $b_{1/2} = 0.0674$ for $\nu=10, \beta_2=0.1, f_i=0.5, m_i/m_e=1836$), whereas Cassak–Shay (2007), Birn et al. (2010, $r \to 1$), and Liu et al. (2018) predict a finite $b \to 0$ limit; and at $b = 1, \beta \gg 1$, Model II predicts a two-population kinetic enhancement $\sqrt{2(\nu+1)}/(\sqrt{\nu}+1) \to \sqrt{2}$ with density asymmetry. Both remain untested by antiparallel asymmetric PIC simulations.

## Reproduce

`python3 -I verify.py` (Python 3 standard library, `numpy`, and `scipy` only; no network; runtime `< 1 s`, exit status `0`).
