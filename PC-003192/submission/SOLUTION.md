## Result

We establish two cleanly separated tiers of results for symmetric relativistic collisionless electron–positron ($e^\pm$) magnetic reconnection across arbitrary hot magnetization $\sigma_h \equiv B_0^2/(4\pi w_0)$, upstream specific enthalpy $h_0(\theta_0) = K_3(\theta_0^{-1})/K_2(\theta_0^{-1})$, and out-of-plane guide field $b_g \equiv B_g/B_0$:

- **Part I — Exact Fluid-Level RMHD Conservation Laws and Zero-Free-Parameter Analytical Bounds:** exact covariant relativistic guide-field Petschek (Rotational Discontinuity + Slow Shock) jump solutions and asymptotic theorems (including an exact $11/6$ correction to Lyubarsky 2005 Eq. A33 and a general-$\Gamma_{\rm ad}$ strong-guide-field theorem), a warm-upstream extension of Goodbred & Liu (2022) and zero-free-parameter local reconnection-rate ceiling $R_{\rm max}(\sigma_h, b_g)$, exact parametric open-exhaust conservation bounds, and an exact one-to-one mapping between Maxwell–Jüttner+power-law and relativistic-$\kappa$ spectral diagnostics.
- **Part II — Calibrated Phenomenological 3D Closure Model:** an explicitly calibrated open-exhaust and spectral model built on top of Part I's conservation laws using clearly enumerated empirical/assumed closure inputs ($\eta_{\rm 3D}$, $f_{xy}^{\rm 2D}$, $\eta_{\rm mom}$, $e(b_g)$ with $e_0$, $b_{g,\rm KS}$, $\Lambda_{\rm kink}$, and a calibrated constant-capture-probability ansatz for $p_>$), with single-anchor calibration separated from out-of-sample PIC comparisons and explicit disclosure of discrepancies (notably at $b_g = 2$).

### Part I: Exact Fluid-Level Results and Analytical Bounds (Zero Free Parameters)

1. **Exact Covariant Relativistic Guide-Field Petschek (RD + Slow Shock) Solution, Correction to Lyubarsky (2005) Eq. (A33), and General-$\Gamma_{\rm ad}$ Strong-Guide-Field Theorem:**
   Solving the full coupled covariant $8$-equation Rotational Discontinuity (RD) and $8$-equation Slow Shock (SS) Rankine–Hugoniot system with no small-angle, ultrarelativistic, or cold-upstream approximations (verified across both $\Gamma_{\rm ad}=4/3$ and exact Synge Maxwell–Jüttner EOS, with all 16 jump residuals $\le 3.7\times 10^{-10}$, global wedge conservation $\le 10^{-8}$, and Lichnerowicz slow-shock evolutionary inequalities satisfied at every point):
   - Across all $(\sigma_h, b_g) \in [1, 2.5\times 10^6] \times [10^{-3}, 4]$, the post-slow-shock midplane outflow Lorentz factor obeys $\Gamma_3(\sigma_h, b_g) = \Gamma_{Ax} \equiv \sqrt{1 + \sigma_h/(1 + \sigma_h b_g^2)}$ to $O(v_{\rm in}^2)$, while the unshocked RD sheath (Region 2) accelerates to $\Gamma_2 \to 1/(2 b_g^2)$ in $\sigma_h^{-1/2} \ll b_g \ll 1$, producing a non-monotonic mass-weighted Lorentz factor $\bar{\Gamma}_{\rm mass}$ peaking above $\sqrt{\sigma_h}$ around $b_g \approx 0.5\sigma_h^{-1/2}$ (e.g., $\bar{\Gamma}_{\rm mass} = 17.65 > \sqrt{\sigma_h}=10$ at $\sigma_h=100, b_g=0.05$).
   - **Exact correction to Lyubarsky (2005) Eq. (A33):** In the intermediate regime $\sigma_h^{-1/2} \ll b_g \ll 1$ ($X \equiv b_g^2\sigma_h \gg 1$), the exact fraction of incoming reversing-field Poynting flux $S_{B0} = v_{\rm in} B_0^2/(4\pi)$ converted into net plasma energy flux is
     $$f_{\rm mat, Petschek} = \underbrace{\frac{4}{9\,b_g^2\sigma_h}}_{\text{Region 3 (hot SS, } m_3 = 2/3\text{)}} + \underbrace{\frac{1}{6\,b_g^2\sigma_h}}_{\text{Region 2 (cold RD, } 1 - m_3 = 1/3\text{)}} = \frac{11}{18\,b_g^2\sigma_h} \approx \frac{0.61111}{b_g^2\sigma_h},$$
     which is **$11/6 \approx 1.8333\times$ larger** than Lyubarsky (2005) Eq. (A33) ($1/(3 b_g^2\sigma_h)$), correcting both an arithmetic error in Region 3 ($4 \times \frac{1}{12\pi} \times \frac{1}{3} \div \frac{1}{4\pi} = \frac{4}{9}$, not $\frac{1}{3}$) and the omission of the Region-2 cold RD kinetic energy flux ($1/(6 b_g^2\sigma_h)$). Richardson extrapolation of the exact solver ($b_g \to 0$ at $X=1000$) gives $X f_2 = 0.16646$ ($1/6 = 0.16667$), $X f_3 = 0.44388$ ($4/9 = 0.44444$), and $X f_{\rm tot} = 0.61034$ ($11/18 = 0.61111$).
   - **Exact strong-guide-field general-$\Gamma_{\rm ad}$ theorem ($b_g \gg 1$, $X \gg 1$, cold upstream):** Because the post-slow-shock temperature drops as $\theta_3 = p_3/\rho_3 \propto b_g^{-4} \ll 1$, the slow shock becomes a strong non-relativistic shock in the frame moving at $v_{x3} \simeq 1/b_g$ with adiabatic index $\Gamma_{\rm ad}$ ($\Gamma_{\rm ad} = 4/3$ for a fixed ultrarelativistic EOS; $\Gamma_{\rm ad} \to 5/3$ for the exact Synge EOS), yielding exact EOS-dependent shock geometry and a universal EOS-independent energy conversion fraction:
     $$\frac{\rho_3}{\rho_1} \to \frac{\Gamma_{\rm ad}+1}{\Gamma_{\rm ad}-1}, \quad \frac{\psi_s}{\psi_r} \to \frac{\Gamma_{\rm ad}-1}{4\,b_g^2}, \quad m_3 \to \frac{\Gamma_{\rm ad}+1}{4\,b_g^2}, \quad \theta_3 \to \frac{\Gamma_{\rm ad}-1}{8\,b_g^4}, \quad \frac{B_{z3}}{B_g} \to 1 + \frac{1}{b_g^2}, \quad f_{\rm mat, Petschek} \to \frac{1}{2\,b_g^2\sigma_h}.$$
     Richardson extrapolation ($b_g = 3, 4 \to \infty$ at $\sigma_h = 20$) confirms every coefficient to $<0.5\%$ for both $\Gamma_{\rm ad} = 4/3$ ($\rho_3/\rho_1 \to 7$, $b_g^2 \psi_s/\psi_r = 0.08332$ vs $1/12$, $b_g^2 m_3 = 0.58085$ vs $7/12$, $b_g^4\theta_3 = 0.04156$ vs $1/24$, $X f_{\rm tot} = 0.49953$ vs $1/2$) and exact Synge EOS ($\rho_3/\rho_1 \to 4$, $b_g^2 \psi_s/\psi_r = 0.16672$ vs $1/6$, $b_g^2 m_3 = 0.66389$ vs $2/3$, $b_g^4\theta_3 = 0.08317$ vs $1/12$, $X f_{\rm tot} = 0.49936$ vs $1/2$).
   - **Exact ideal-RMHD benchmark vs Zenitani, Hesse & Klimas (2009) ($\sigma_{x,\rm in} = 4$):** Reproduces $v_{x3} = 0.815c$ and $B_{z3}/B_g = 3.37$ at $b_g = 0.5$ (Run 3b: $v_x \sim 0.8c$, $B_z/B_g \sim 3$) and provides the ideal upper bound $\sigma_{y,\rm out} = [0.00, 0.55, 1.67, 5.25, 10.53]$ above the two-fluid values $[0.00, 0.32, 1.21, 4.29, 8.99]$ (non-ideal heating reduces $\sigma_{y,\rm out}$ slightly toward $\sigma_{y,\rm in}$).

2. **Warm-Upstream Extension of Goodbred & Liu (2022) and Zero-Free-Parameter Local Rate Ceiling $R_{\rm max}(\sigma_h, b_g)$:**
   - Generalizing Goodbred & Liu (2022) to arbitrary upstream specific enthalpy $h_0(\theta_0)$ preserves exact $\sigma_h$-invariance of the X-line current-carrier Lorentz factor $\Gamma_z = \sqrt{1 + \sigma_{h,m}(n_1'/n_3')}$ and yields both the warm 1D Jensen upper bound and a $4\times$ tighter 3D isotropic Synge pressure ratio $8\pi P_{yy}|_{\rm xline}/B_{xm}^2 = \frac{2}{\sigma_{h,m}}\frac{n_3'}{n_1'}\frac{\theta_3(h_3)}{h_0}$ satisfying $\Delta P_{yy} \to 0$ as $\sigma_{h,m} \to 0$.
   - Combining Liu et al. (2017)'s upstream mesoscale field reduction $B_{xm}/B_0 = (1-S^2)/(1+S^2)$ with uniform guide field $B_g$ gives **microscale guide-field amplification** $b_{g,m}(S) = B_g/B_{xm} = b_g (1+S^2)/(1-S^2) > b_g$ and a zero-free-parameter local rate ceiling:
     $$R_{\rm max}(\sigma_h, b_g) = \max_{S\in(0,1)} \left[ S\frac{1-S^2}{1+S^2}\sqrt{\frac{(1-S^2)\sigma_{h,m}(S)}{1 + \sigma_{h,m}(S)\left[1 - S^2 + b_{g,m}(S)^2\right]}} \right].$$
     In the high-$\sigma_h$ limit, upstream density compressibility ($n_1'/n_0' = (1-S^2)/(1+S^2)$ vs $n_1'/n_0' = 1$) cancels identically (and differs by $\le 3.72\%$ at $\sigma_h = 10$ and $\le 1.71\%$ at $\sigma_h = 30$), yielding exact closed-form algebraic asymptotes: $S_0 = \sqrt{\sqrt{5}-2} = 0.485868$, $R_{\rm max}(\infty, 0) = 0.300283$; and $S_\infty = \sqrt{(\sqrt{89}-9)/4} = 0.329386$, $b_g R_{\rm max}(\infty, b_g \gg 1) = 0.201162 = 0.669909\,R_{\rm max}(\infty, 0)$ — a **$33.01\%$ steeper strong-$b_g$ suppression** than naive $1/\sqrt{1+b_g^2}$ Alfvénic scaling. Out-of-sample tests of the zero-parameter ratio $R_{\rm max}(\sigma_h, b_g)/R_{\rm max}(\sigma_h, b_{g,\rm ref})$ substantially outperform naive $v_{Ax}$ scaling against both Zenitani et al. (2009) Table 1 ($\sigma_x = 4, b_g \in [0, 1.5]$) and Comisso & Jiang (2023) Fig. 1b ($\sigma_0 = 16, b_g \in [1/8, 8]$).

3. **Exact Parametric Open-Exhaust Conservation Bounds and Exact Diagnostic A $\leftrightarrow$ B Mapping:**
   - Under uniform external normal pressure $P_{\rm up}$ on an exhaust plasmoid boundary, the exact $y$-component tensor virial theorem gives $\bar{P}'_{\rm ds} + \bar{u}'_{B,z} + \xi_{\rm anis}\bar{u}'_{B,\perp} = P_{\rm up}$, where $\xi_{\rm anis} \equiv (\overline{B_x^2}-\overline{B_y^2})/(\overline{B_x^2}+\overline{B_y^2})$. For any self-similar nested elliptical flux function $A_z = A_z(x^2/e^2 + y^2)$, we prove $\overline{B_x^2}/\overline{B_y^2} = e^2$ and $\xi_{\rm anis} = (e^2 - 1)/(e^2 + 1)$ identically (verified numerically to $10^{-10}$).
   - Coupling exact energy-flux conservation, transverse virial balance, and bulk $x$-momentum balance for arbitrary parametric $(f_{xy}, \eta_{\rm mom}, \xi_{\rm anis})$ yields the exact strong-guide-field ($b_g \gg 1, \sigma_h \gg 1$) conservation asymptote:
     $$f_{\rm pl} \longrightarrow \frac{2}{3}\Big[(1 - \eta_{\rm mom})f_{xy} - (1 - \xi_{\rm anis})(1 - f_{xy})\Big], \qquad f_{\Delta S_g} \longrightarrow \frac{1 + 2\eta_{\rm mom}}{3}f_{xy} + \frac{2}{3}(1 - \xi_{\rm anis})(1 - f_{xy}).$$
     This proves two model-independent structural constraints: (i) finite plasma heating at $b_g \gg 1$ requires momentum thermalization ($\eta_{\rm mom} < 1$, recovering the Petschek $f_{\rm pl} \to 0$ limit continuously as $\eta_{\rm mom} \to 1, \xi_{\rm anis} \to 1$), and (ii) positivity $f_{\rm pl} > 0$ enforces the lower bound $\xi_{\rm anis} > 1 - \frac{(1-\eta_{\rm mom})f_{xy}}{1-f_{xy}}$, showing that circular Shafranov flux ropes ($\xi_{\rm anis} = 0$) are inconsistent with positive heating whenever $f_{xy} < 1/(2-\eta_{\rm mom})$.
   - **Exact Diagnostic A $\leftrightarrow$ B mapping:** For identical $(\langle\gamma'\rangle_{\rm ds}, p_>, \gamma_{\rm cut})$, solving exact particle-number and energy conservation under Diagnostic A ($C^1$-tangent-matched Maxwell–Jüttner core + kinetic-energy power-law tail, threshold vs MJ-excess split) and Diagnostic B (Hoshino 2023/2024 relativistic $\kappa$-distribution with $\kappa = p_> + 1$ and matched low-energy MJ subtraction) proves that Diagnostic B assigns $1.41\times$ to $8.61\times$ higher nonthermal energy fractions than MJ-excess Diagnostic A as $p_>$ steepens from $2.0$ to $4.0$ (at $\langle\gamma'\rangle_{\rm ds}=15, \gamma_{\rm cut}=400$), showing that much of the apparent strong-$b_g$ disagreement between Hoshino (2024) and French et al. (2023) stems from diagnostic definition.

### Part II: Calibrated Phenomenological 3D Closure Model

Building on Part I's conservation laws with explicitly calibrated/assumed closure inputs (Section 2.4 and Table in Derivation):

1. **Single-Anchor Calibrated 3D Reconnection Rate:** Anchoring $\eta_{\rm 3D} = 0.063/R_{\rm max}(30, 0.1) = 0.2202$ solely on Zhang et al. (2023)'s $\sigma = 30, b_g = 0.1$ 3D PIC run gives out-of-sample predictions $\beta_{\rm rec, 3D} = 0.0596$ vs $0.058$ at $\sigma = 10$ ($+2.8\%$) and $0.0512$ vs $0.040$ at $\sigma = 3$ ($+28\%$, reflecting incomplete X-line pressure depletion at low $\sigma$). Against Karavola, Sironi & Petropoulou (2026)'s **linear fit Eq. (4)** $\langle\beta_{\rm rec}\rangle \simeq (-0.025 \pm 0.009)b_g + (0.057 \pm 0.004)$ at $\sigma = 10$ (where $\pm 0.004$ is the intercept uncertainty and $\pm 0.009$ the slope uncertainty, not per-run PIC error bars), out-of-sample $\beta_{\rm rec, 3D}$ gives $0.0603$ at $b_g=0$ (vs intercept $0.0570 \pm 0.0040$) and $0.0348$ at $b_g=1$ (vs fit $0.0320 \pm 0.0098$ propagated), with ratio $R_{\rm max}(10,1)/R_{\rm max}(10,0) = 0.577$ vs Eq. (4)'s $0.561$ (while individual curves in Karavola Fig. 3 give a steeper direct ratio $\sim 0.40\text{--}0.45$ because the $b_g=0$ curve hovers near $\sim 0.07$).
2. **Calibrated 3D Outflow Hierarchy and Energy-Flux Partition:** Using calibrated inputs $f_{xy}^{\rm 2D} = 0.55$, $\eta_{\rm mom} = 0.35$, $e_0 = 1.5$ with assumed stiffening $e^2(b_g) = e_0^2(1+b_g^2)$, $b_{g,\rm KS} = 0.50$, and $\Lambda_{\rm kink} = 0.75$, the calibrated model distinguishes three outflow scales ($\Gamma_{\rm jet} = \Gamma_{Ax}$, size-integrated plasmoid chain $\bar{\Gamma}_{\rm hier}$, and thermalized bulk $\bar{\Gamma}_{\rm out} \approx 1.04\text{--}1.08$ dropping as $1 + \eta_{\rm mom} f_{xy}/(2b_g^2)$), improves substantially over Sironi et al. (2015)'s compression-free parameterization of $f_{\rm rec}(b_g)$ for $b_g \ge 0.3$ (while reporting unweighted $\bar{u}_e/(\bar{u}_e+\bar{u}_B)$ directly without any empirical $1.3$ factor), and satisfies exact $\sum f_i = 1$ flux conservation and approximate $\sigma_h$-invariance ($\le 4\%$ drift across $\theta_0 \in [0, 10]$ at $\sigma_h = 10$). Sensitivity bands across $\eta_{\rm mom} \in [0.25, 0.50]$, $\Lambda_{\rm kink} \in [0.4, 1.2]$, and turning $e(b_g)$ stiffening on/off show that $f_{\rm pl}$ at $b_g = 2$ spans $[0.050, 0.259]$, demonstrating strong sensitivity to the assumed elongation law at large $b_g$.
3. **Calibrated 3D Spectral Index Ansatz $p_>(\sigma_h, b_g)$ and Coupled Downstream Spectra:** Extending Zhang et al. (2023)'s free–trapped kinetic equation under the **assumed constant capture probability** $P_{\rm cap} = \pi\beta_z \beta_{\rm rec, 3D}(\infty, 0)$ (calibrated so $p_>(\infty, 0) = 2$ by construction) gives $p_>(\sigma_h, b_g) = 1 + R_{\rm max}(\infty, 0)/R_{\rm max}(\sigma_h, b_g)$. This tracks 3D PIC slopes for $b_g \le 1$ (Zhang et al. 2023; Werner & Uzdensky 2017; French et al. 2023), **but overpredicts Werner & Uzdensky (2017) Table 1 at $b_g = 2$ ($4.20$ vs $3.3 \pm 0.3$, a $+3.0\sigma$ discrepancy)**, indicating breakdown of the constant-$P_{\rm cap}$ assumption above $b_g \gtrsim 1$ (consistent with rising field alignment and Karavola et al. 2026's order-of-magnitude drop in fast-accelerating particle fraction by $b_g = 1$). For $\sigma_h = 30, L/r_{L0} = 300$, Diagnostic A released-plasma fractions $(\tilde{f}_{\rm bulk}, \tilde{f}_{\rm th}, \tilde{f}_{\rm nt})$ shift from $(7.0\%, 17.7\%, 75.3\%)$ at $b_g=0$ through $(5.4\%, 49.2\%, 45.4\%)$ at $b_g=1.0$ to $(2.3\%, 80.3\%, 17.5\%)$ at $b_g=2.0$ using $p_> = 4.20$ (or $(2.3\%, 64.1\%, 33.7\%)$ if the empirical Werner & Uzdensky 2017 slope $p_> = 3.30$ is substituted).

---

## Claim

improvement of the published record

## Which open part

We address specific parts of the open theoretical problems posed in Uzdensky (2011, Sec. 1) and restated as open in Guo et al. (2024, Sec. 4.3.2) and Sironi, Uzdensky & Giannios (2025, Sec. 4.2.1–4.2.2) following Goodbred & Liu (2022):

1. **Exact fluid-level guide-field jump conditions (solved rigorously in ideal RMHD):** Extending Lyubarsky (2005)'s intermediate-regime $\sigma_h^{-1/2} \ll b_g \ll 1$ Petschek analysis to the full exact covariant RD + Slow Shock solution across all $(\sigma_h, b_g, \theta_0, v_{\rm in})$, proving the exact $11/18$ correction to Lyubarsky Eq. (A33) and the exact general-$\Gamma_{\rm ad}$ strong-guide-field ($b_g \gg 1$) theorem, and explaining Zenitani, Hesse & Klimas (2009)'s $\sigma_{y,\rm out} \gtrsim \sigma_{y,\rm in}$ relation.
2. **Warm-upstream and guide-field local reconnection-rate ceiling (derived analytically without free parameters):** Extending Goodbred & Liu (2022) to arbitrary upstream enthalpy $h_0(\theta_0)$ and 3D pressure isotropization, and extending Liu et al. (2017)'s upstream embedding analysis to arbitrary guide field $b_g$ via microscale guide-field amplification $b_{g,m}(S) = b_g(1+S^2)/(1-S^2)$.
3. **Open-exhaust conservation constraints and calibrated 3D macroscopic/spectral closure (partially addressed via calibrated phenomenology):** Proving the exact parametric strong-$b_g$ conservation theorem and flux-rope elongation positivity bound, mapping Diagnostic A vs Diagnostic B (Hoshino) quantitatively to resolve apparent strong-$b_g$ discrepancies, and providing an explicitly calibrated, conservation-consistent 3D macroscopic + spectral closure across $(\sigma_h, b_g)$ with transparent sensitivity bands.

**Explicitly remaining open (not solved from first principles):** (i) First-principles kinetic derivation of the calibrated closure parameters ($\eta_{\rm 3D} \simeq 0.220$, $f_{xy}^{\rm 2D} \simeq 0.55$, $\eta_{\rm mom} \simeq 0.35$, $e(b_g)$ with $e_0 \simeq 1.5$, $b_{g,\rm KS} \simeq 0.50$, $\Lambda_{\rm kink} \simeq 0.75$) and the spatial inhomogeneity weighting factor entering Sironi et al. (2015)'s $U_e$-weighted equipartition diagnostic; (ii) a first-principles derivation of the 3D flux-rope capture probability $P_{\rm cap}(\sigma_h, b_g)$ and strong-guide-field ($b_g \gtrsim 1$) particle acceleration physics needed to resolve the $b_g = 2$ spectral-index discrepancy ($4.20$ vs $3.3 \pm 0.3$ in Werner & Uzdensky 2017); (iii) secondary 3D oblique-tearing turbulent re-acceleration at $b_g \ge 2$ (Hoshino 2024); and (iv) kinetic pressure-anisotropy backreaction and radiative cooling.

---

## Derivation

### Conventions and Exact Symmetry

We adopt Gaussian units (setting $c = 1$ and absorbing $4\pi$ into $B$ in intermediate RMHD algebra) with coordinate axes: $x$ along the outflow (reversing field $\mathbf{B}_x = \pm B_0\hat{x}$ for $y \gtrless 0$), $y$ along the inflow ($\mathbf{v}_1 = (0, -v_{\rm in}, 0)$ for $y > 0$), and $z$ along the sheet current and uniform guide field $\mathbf{B}_g = b_g B_0\hat{z}$. Let $n_0' = n_{+,0}' + n_{-,0}' = 2 n_{e,0}'$ be the total upstream pair proper number density, $\theta_0 = k_B T_0/(mc^2)$ the equal $e^\pm$ dimensionless upstream temperature, $h_0 = K_3(\theta_0^{-1})/K_2(\theta_0^{-1})$ the exact relativistic Maxwell–Jüttner (Synge) specific enthalpy, and $w_0 = n_0' h_0 m c^2$ the total upstream enthalpy density. Then
$$\sigma_h \equiv \frac{B_0^2}{4\pi w_0}, \qquad \sigma_c \equiv \frac{B_0^2}{4\pi n_0' m c^2} = h_0 \sigma_h, \qquad \sigma_{h,\rm eff} \equiv \frac{\sigma_h}{1 + \sigma_h b_g^2}, \qquad u_{Ax} = \sqrt{\sigma_{h,\rm eff}}, \qquad \Gamma_{Ax} = \sqrt{1 + \sigma_{h,\rm eff}}.$$
(Note: Goodbred & Liu 2022 define $\sigma_0 \equiv B_{x0}^2/(4\pi n_{e0} m c^2)$ using single-species density, so $\sigma_c = \sigma_0/2$.)

In a neutral $e^\pm$ plasma with equal temperatures and $m_+ = m_-$, the Vlasov–Maxwell and ideal RMHD equations with uniform guide field $B_g\hat{z}$ obey exact discrete charge-conjugation $\times$ $y$-reflection symmetry ($C P_y$):
$$(v_x, v_y, v_z)(x,-y) = (+v_x, -v_y, -v_z), \quad (B_x, B_y, B_z)(x,-y) = (-B_x, +B_y, +B_z), \quad (E_x, E_y, E_z)(x,-y) = (-E_x, +E_y, +E_z).$$
Odd components vanish identically on the midplane $y = 0$: $v_{y3} = v_{z3} = B_{x3} = E_{x3} = 0$, while $v_{x3} > 0$, $B_{y3} > 0$, $B_{z3} > 0$, $E_{y3} = +v_{x3} B_{z3}$, and $E_{z3} = -v_{x3} B_{y3} = -v_{\rm in} B_0$ are continuous across $y=0$.

---

### PART I: Exact Fluid-Level RMHD Theory and Zero-Free-Parameter Analytical Results

#### 1.1 Exact Covariant Relativistic Guide-Field Petschek (RD + Slow Shock) System

In the quadrant $x > 0, y > 0$, a stationary Petschek exhaust consists of an outer Rotational Discontinuity (RD) at angle $\psi_r$ ($\hat{\mathbf{n}}_r = (-\sin\psi_r, \cos\psi_r, 0)$, $\hat{\mathbf{t}}_r = (\cos\psi_r, \sin\psi_r, 0)$) separating Region 1 (upstream) from Region 2 (unshocked, $w_2 = w_1, \rho_2 = \rho_1, p_2 = p_1$), and an inner Slow Shock (SS) at angle $\psi_s < \psi_r$ ($\hat{\mathbf{n}}_s = (-\sin\psi_s, \cos\psi_s, 0)$) separating Region 2 from Region 3 (midplane outflow).

Writing the covariant stress-energy tensor $T^{\mu\nu} = (w + b^2)u^\mu u^\nu + (p + \frac{1}{2}b^2)\eta^{\mu\nu} - b^\mu b^\nu$ with magnetic 4-vector $b^\mu = (\Gamma(\mathbf{v}\cdot\mathbf{B}),\, \mathbf{B}/\Gamma + \Gamma(\mathbf{v}\cdot\mathbf{B})\mathbf{v})$ and manifestly positive invariant $b^2 = |\mathbf{B}|^2/\Gamma^2 + (\mathbf{v}\cdot\mathbf{B})^2$, an Alfvénic RD leaves $\rho, p, w, b^2, u^n, b^n$ continuous. Combining $[T^{\mu n}] = 0$ and $[^\star F^{\mu n}] = [b^n u^\mu - u^n b^\mu] = 0$ forces $b^n = -\sqrt{w_1 + b_1^2}\,u^n$ (matching $u^n < 0, b^n > 0$) and implies exact invariance of the timelike 4-vector
$$q^\mu \equiv u^\mu + \frac{b^\mu}{\sqrt{w_1 + b_1^2}}, \qquad q_\mu q^\mu = -\frac{w_1}{w_1 + b_1^2} < 0, \qquad q_n \equiv \mathbf{q}\cdot\hat{\mathbf{n}}_r = 0.$$
The Alfvén condition $q_n = 0$ is a quadratic equation for the upstream normal field $B_{y1}(\psi_r)$:
$$(K^2 - C^2) B_{y1}^2 - 2 K A B_{y1} + (A^2 - C^2 W_0) = 0,$$
where $A = (B_0/\Gamma_1)\sin\psi_r$, $K = \Gamma_1\cos\psi_r$, $C = \Gamma_1 v_{\rm in}\cos\psi_r$, and $W_0 = w_1 + (B_0^2 + B_g^2)/\Gamma_1^2$. Boosting into the de Hoffmann–Teller rest frame defined by $U^\mu = q^\mu/\sqrt{w_1/(w_1+b_1^2)}$ (which satisfies $\mathbf{U}\cdot\hat{\mathbf{n}}_r = 0$, so the RD remains stationary), the RD is an exact pure rotation of $(b'_t, b'_z)$ by angle $\phi_{\rm rot}$ preserving $b'^0$ and $b'^n$. Boosting back recovers State 2 satisfying all 8 RD jump conditions identically.

State 3 has 5 unknowns $(\rho_3, p_3, v_{x3}, B_{y3}, B_{z3})$, yielding 8 total unknowns $(\psi_r, \phi_{\rm rot}, \psi_s, \rho_3, p_3, v_{x3}, B_{y3}, B_{z3})$ governed by 8 exact jump conditions across $\hat{\mathbf{n}}_s$: $[B_n]_2^3 = 0$, $[E_z]_2^3 = 0$, $[E_t]_2^3 = 0$, $[\rho u_n]_2^3 = 0$, and $[T^{\mu n}]_2^3 = 0$ ($\mu = 0, n, t, z$). The first four eliminate $(B_{y3}, v_{x3}, B_{z3}, \rho_3)$ algebraically:
$$B_{y3} = \frac{\mathbf{B}_2\cdot\hat{\mathbf{n}}_s}{\cos\psi_s}, \qquad v_{x3} = \frac{v_{\rm in} B_0}{B_{y3}}, \qquad B_{z3} = \frac{\mathbf{E}_2\cdot\hat{\mathbf{t}}_s}{v_{x3}\sin\psi_s}, \qquad \rho_3 = \frac{\rho_1 (\mathbf{u}_2\cdot\hat{\mathbf{n}}_s)}{-\Gamma_3 v_{x3}\sin\psi_s}.$$
The remaining 4 equations $[T^{\mu n}]_2^3 = 0$ form a closed $4\times 4$ system in $(\psi_r, \phi_{\rm rot}, \psi_s, p_3)$, solved with continuation in $b_g$ and verified independently against all 8 RD jump conditions, all 8 SS jump conditions, global wedge conservation laws
$$T_3^{0x}\tan\psi_s + T_2^{0x}(\tan\psi_r - \tan\psi_s) = -T_1^{0y} + T_1^{0x}\tan\psi_r, \qquad E_{y3}\tan\psi_s + E_{y2}(\tan\psi_r - \tan\psi_s) = v_{\rm in} B_g,$$
and the exact covariant Lichnerowicz slow-shock evolutionary inequalities: with $a \equiv u_\mu n^\mu$, $B_n \equiv b_\mu n^\mu$, $a_A^2 = B_n^2/(w + b^2)$, and $a_s^2$ the smaller root of $w(1-c_s^2)X^2 - (w c_s^2 + b^2)X + c_s^2 B_n^2 = 0$ (where $c_s^2 = (\partial p/\partial e)_s$), every computed solution satisfies $a_{s2}^2 < a_2^2 < a_{A2}^2$ upstream and $a_3^2 < a_{s3}^2$ downstream of the slow shock.

#### 1.2 Proof of the Exact $11/18$ Theorem Correcting Lyubarsky (2005) Eq. (A33)

In the intermediate asymptotic strip $\sigma_h^{-1/2} \ll b_g \ll 1$ ($X \equiv b_g^2\sigma_h \gg 1$, cold upstream $\rho_1 = w_1$, $\Gamma_{\rm ad}=4/3$), the leading-order RD+SS relations (Lyubarsky 2005, Eqs. A15–A32, with $\alpha \equiv b_g$) are $\psi_r = v_{\rm in} b_g^2$, $\psi_s = \frac{1}{3} v_{\rm in} b_g^2$, $\Gamma_2 = 1/(2 b_g^2)$, $\Gamma_3 = 1/b_g$, $B_{z2} \simeq B_{z3} \simeq B_0/b_g$, $\rho_3 = 2\rho_1/b_g$, and $p_3 = B_0^2/(12\pi b_g^2\sigma_h)$. Evaluating the outgoing net plasma energy fluxes across **both** exhaust regions per unit incoming reversing-field Poynting flux $S_{B0} = v_{\rm in} B_0^2/(4\pi) = v_{\rm in}\rho_1\sigma_h$:
1. **Region 3 (post-slow-shock hot exhaust, angular width $\psi_s = \frac{1}{3}\psi_r$, mass fraction $m_3 = \frac{\rho_3 \Gamma_3 \psi_s}{\rho_1 v_{\rm in}} = \frac{2}{3}$):**
   $$f_3 = \frac{4 p_3 \Gamma_3^2 \psi_s}{v_{\rm in} B_0^2/(4\pi)} = \frac{4 \cdot \frac{B_0^2}{12\pi b_g^2\sigma_h} \cdot \frac{1}{b_g^2} \cdot \frac{1}{3} v_{\rm in} b_g^2}{v_{\rm in} B_0^2/(4\pi)} = \frac{4}{9\,b_g^2\sigma_h}.$$
   In Lyubarsky (2005) Eq. (A33), substituting his own Eqs. (A28), (A30), (A32), and (33) into $\frac{4p\gamma_{\rm out}^2\psi_s}{B_z^2\psi_r/(4\pi)}$ gives $\frac{4}{9 b_g^2\sigma_h}$, which was mis-simplified to $\frac{1}{3 b_g^2\sigma_h}$ (a factor of $4/3$).
2. **Region 2 (cold RD-accelerated sheath, width $\psi_r - \psi_s = \frac{2}{3}\psi_r$, mass fraction $1 - m_3 = \frac{1}{3}$, moving at $\Gamma_2 = 1/(2b_g^2) \gg \Gamma_3$):**
   $$f_2 = \frac{\rho_1 \Gamma_2 (\Gamma_2 - 1) v_{x2} (\psi_r - \psi_s)}{v_{\rm in} \rho_1 \sigma_h} \simeq \frac{\left(\frac{1}{2 b_g^2}\right)^2 \cdot \frac{2}{3} v_{\rm in} b_g^2}{v_{\rm in}\sigma_h} = \frac{1}{6\,b_g^2\sigma_h}.$$
Summing both exhaust channels yields the exact total intermediate-regime plasma energy conversion fraction:
$$f_{\rm mat, Petschek} = f_3 + f_2 = \frac{4}{9\,b_g^2\sigma_h} + \frac{1}{6\,b_g^2\sigma_h} = \frac{11}{18\,b_g^2\sigma_h} \approx \frac{0.61111}{b_g^2\sigma_h},$$
which is $11/6 \approx 1.8333\times$ larger than Lyubarsky (2005) Eq. (A33).

#### 1.3 Proof of the Exact General-$\Gamma_{\rm ad}$ Strong-Guide-Field Theorem ($b_g \gg 1$, $X \gg 1$)

In the strong-guide-field cold-upstream limit ($b_g \gg 1$, $X = b_g^2\sigma_h \gg 1$, $p_1 = 0$), the RD Alfvén jump $\Delta\mathbf{v} \simeq -\Delta\mathbf{B}/B_1$ with $B_1 = B_0\sqrt{1+b_g^2} \simeq b_g B_0$ rotates $\mathbf{B}$ from $(B_0, B_{y1}, b_g B_0)$ to $(0, B_{y2}, B_0\sqrt{1+b_g^2})$ in the outflow rest frame, yielding
$$v_{x2} \simeq v_{x3} \simeq \frac{1}{b_g}, \qquad v_{z2} \simeq -\frac{1}{2 b_g^2}, \qquad \frac{B_{z3}}{B_g} \simeq \Gamma_3\sqrt{1 + b_g^{-2}} \simeq 1 + \frac{1}{b_g^2}, \qquad \psi_r \simeq v_{\rm in} b_g, \qquad \varphi_2 \equiv \frac{B_y}{B_z} \simeq v_{\rm in}.$$
In the frame moving along $x$ at $v_{x3} \simeq 1/b_g \ll 1$, the RD and SS advance upward at non-relativistic speeds $V_r = v_{x3}\psi_r \simeq v_{\rm in}$ and $V_s = v_{x3}\psi_s$, while Region 2 plasma approaches the slow shock with tangential speed $|v'_{t2}| \simeq 1/(2b_g^2) \ll 1$. Because $p_3 \ll B'^2/(8\pi)$ ($X \gg 1$), $\varphi_3 \simeq \varphi_2$, and continuity of $E_t$ across the slow shock gives $|v'_{n2}| - |v'_{n3}| = |v'_{t2}|\varphi_2 = v_{\rm in}/(2b_g^2)$ with $|v'_{n3}| = V_s$. Because the upstream gas is cold ($c_{s2} = 0$, Mach number $\infty$), the strong non-relativistic shock compression ratio is $\rho_3/\rho_1 = |v'_{n2}|/|v'_{n3}| = (\Gamma_{\rm ad}+1)/(\Gamma_{\rm ad}-1)$. Eliminating $|v'_{n2}|$ yields immediately:
$$\frac{\psi_s}{\psi_r} = \frac{V_s}{V_r} \longrightarrow \frac{\Gamma_{\rm ad}-1}{4\,b_g^2}, \qquad m_3 = \frac{\rho_3 V_s}{\rho_1 V_r} \longrightarrow \frac{\Gamma_{\rm ad}+1}{4\,b_g^2}, \qquad \frac{\rho_3}{\rho_1} \longrightarrow \frac{\Gamma_{\rm ad}+1}{\Gamma_{\rm ad}-1}.$$
Rankine–Hugoniot thermalization of $v'_{t2} = -1/(2b_g^2)$ sets the specific internal energy $\frac{p_3}{(\Gamma_{\rm ad}-1)\rho_3} = \frac{1}{2}(v'_{t2})^2 = \frac{1}{8b_g^4}$, so $\theta_3 = p_3/\rho_3 \to (\Gamma_{\rm ad}-1)/(8b_g^4) \ll 1$. Consequently, for the exact Synge EOS the post-shock gas becomes non-relativistic ($\Gamma_{\rm ad} \to 5/3$), reducing compression from $7$ to $4$ and doubling the slow-shock width from $1/(12b_g^2)$ to $1/(6b_g^2)$ (with $m_3 \to 2/(3b_g^2)$ instead of $7/(12b_g^2)$). Because the shock enthalpy contribution scales as $m_3 \theta_3/\sigma_h = O(b_g^{-6}\sigma_h^{-1})$, the total plasma energy conversion is carried by bulk kinetic energy $\frac{1}{2} v_x^2/\sigma_h$ and converges **universally (EOS-independently)** to $f_{\rm mat, Petschek} \to 1/(2b_g^2\sigma_h)$.

#### 1.4 Warm-Upstream Goodbred & Liu (2022) Generalization and Microscale Guide-Field Rate Ceiling $R_{\rm max}(\sigma_h, b_g)$

In the relativistic Eckart-frame Ohm's law (Goodbred & Liu 2022 Appendix), the bulk inertia term carries the total upstream relativistic enthalpy density $w_1 = n_1' h_0 m c^2$ (since $\mathcal{E} U^i U^j + P^{ij} = w' U^i U^j + P'\delta^{ij}$). Evaluating Ohm's law at the upstream edge of the diffusion region gives $\delta = \sqrt{h_0 m c^2/(4\pi n_3' e^2)}$ (reducing identically to Goodbred & Liu Eq. 4 at $h_0 = 1$, $n_3' = 2 n_{e3}'$). Ampère's law $|J_z| = B_{xm}/(4\pi\delta) = e n_3'\sqrt{\Gamma_z^2 - 1}$ then yields an $h_0$-invariant current-carrier Lorentz factor:
$$\Gamma_z = \sqrt{1 + \sigma_{h,m}\frac{n_1'}{n_3'}}, \qquad \sigma_{h,m} \equiv \frac{B_{xm}^2}{4\pi n_1' h_0 m c^2}.$$
Diffusion-region energy and particle-flux conservation yields $\langle\gamma\rangle_3 = h_0(1 + \sigma_{h,m})$ in the 1D thermal-spread model (giving the exact warm generalization of Goodbred & Liu Eq. 14 via Jensen's inequality $\langle 1/\gamma\rangle \ge 1/\langle\gamma\rangle$), and comoving enthalpy $h_3 = h_0(1 + \sigma_{h,m})/\Gamma_z$ when 3D collisionless scattering isotropizes the comoving pressure ($P'_{xx}=P'_{yy}=P'_{zz} = n_3'\theta_3(h_3)mc^2$):
$$\left.\frac{8\pi P_{yy}\big|_{\rm xline}}{B_{xm}^2}\right|_{\rm 1D} \le \frac{2}{\sigma_{h,m}}\frac{n_3'}{n_1'}\left[\frac{1 + \sigma_{h,m}}{\Gamma_z} - \frac{\Gamma_z}{h_0^2(1 + \sigma_{h,m})}\right], \qquad \left.\frac{8\pi P_{yy}\big|_{\rm xline}}{B_{xm}^2}\right|_{\rm 3D\ iso} = \frac{2}{\sigma_{h,m}}\frac{n_3'}{n_1'}\frac{\theta_3(h_3)}{h_0}.$$
At $\sigma_{h,m} \gg 1$, the 3D isotropic ratio is tighter by a factor of $4$ ($h_3 \approx 4\theta_3$), and as $\sigma_{h,m} \to 0$ it satisfies exact pressure continuity $\Delta P_{yy} = P_{yy}|_{\rm xline} - P_{\rm up,1} \to 0$.

For the local reconnection-rate ceiling with an out-of-plane guide field, upstream mesoscale force balance (Liu et al. 2017) relates the exhaust opening slope $S \equiv B_{ym}/B_{xm}$ to the reduced microscale reversing field $B_{xm}/B_0 = f_B(S) \equiv (1-S^2)/(1+S^2)$. Because the uniform guide field $B_g$ is not weakened by in-plane field-line bending, the local microscale guide-field ratio is **amplified**:
$$b_{g,m}(S) \equiv \frac{B_g}{B_{xm}} = \frac{b_g}{f_B(S)} = b_g\frac{1 + S^2}{1 - S^2} > b_g.$$
With outflow $x$-momentum balance at the diffusion-region exit (combining Liu et al. 2017's $1 - S^2$ magnetic-pressure opposition with Liu et al. 2015 / Peery et al. 2024's guide-field magnetic inertia $\sigma_{g,m} = \sigma_{h,m} b_{g,m}^2$),
$$\beta_{{\rm out},m}(S) = \sqrt{\frac{(1 - S^2)\sigma_{h,m}(S)}{1 + \sigma_{h,m}(S)\left[1 - S^2 + b_{g,m}(S)^2\right]}}, \qquad R_{\rm max}(\sigma_h, b_g) = \max_{S\in(0,1)} \Big[S\, f_B(S)\,\beta_{{\rm out},m}(S)\Big].$$
Crucially, the upstream density ratio $n_1'/n_0'$ cancels identically out of $b_{g,m}(S) = \sqrt{\sigma_{g,m}/\sigma_{h,m}}$ and out of the high-$\sigma_h$ asymptote: whether one uses Goodbred & Liu (2022)'s compressible flux-tube expansion $n_1'/n_0' = f_B(S)$ or Liu et al. (2017)'s incompressible limit $n_1'/n_0' = 1$ (exact for frozen-in uniform $B_z = B_g$), $R_{\rm max}(\sigma_h, b_g)$ differs by at most $3.72\%$ at $\sigma_h = 10$, $1.71\%$ at $\sigma_h = 30$, and $0.065\%$ at $\sigma_h = 1000$. Setting $d\ln[S f_B \beta_{{\rm out},m}]/dS = 0$ at $\sigma_h \to \infty$ gives exact closed-form algebraic optima:
- $b_g = 0$: $S^4 + 4 S^2 - 1 = 0 \implies S_0 = \sqrt{\sqrt{5}-2} = 0.485868$, $R_{\rm max}(\infty, 0) = 0.300283$.
- $b_g \gg 1$: $S f_B \beta_{{\rm out},m} \to b_g^{-1} S (1-S^2)^{5/2}/(1+S^2)^2$, maximized at $2 S^4 + 9 S^2 - 1 = 0 \implies S_\infty = \sqrt{(\sqrt{89}-9)/4} = 0.329386$, $b_g R_{\rm max}(\infty, b_g) \to 0.201162 = 0.669909\,R_{\rm max}(\infty, 0)$ ($33.01\%$ steeper suppression than naive $1/\sqrt{1+b_g^2}$).

#### 1.5 Exact Parametric Open-Exhaust Conservation Laws, Elliptical Virial Identity, and Diagnostic A $\leftrightarrow$ B Mapping

In a tearing/plasmoid-inflated open exhaust of aspect ratio $\delta_{\rm ex}/L$, integrating exact particle conservation $\partial_\mu(n' u^\mu) = 0$, Faraday's law $\oint\mathbf{E}\cdot d\mathbf{l} = 0$, and energy flux conservation $\partial_\mu T^{0\mu} = 0$ gives the exact frozen-in compression identity $\bar{B}'_{z,\rm ds}/B_g = \bar{n}'_{\rm ds}/n_0' \equiv r_{\rm comp}$ ($\bar{B}_{z,\rm ds} = \bar{\Gamma}_{\rm out} r_{\rm comp} B_g$) and the exact energy-flux partition identity:
$$1 = \underbrace{(1 - f_{xy})}_{f_{S_\perp}} + \underbrace{(\bar{\Gamma}_{\rm out} r_{\rm comp} - 1)b_g^2}_{f_{\Delta S_g}} + \underbrace{\frac{(\bar{\Gamma}_{\rm out} - 1)\bar{h}_{\rm ds}}{h_0 \sigma_h}}_{f_{\rm bulk}^{\rm (cov)}} + \underbrace{\frac{\bar{h}_{\rm ds} - h_0}{h_0 \sigma_h}}_{f_{\rm int}^{\rm (cov)}},$$
where $f_{xy} \equiv 1 - S_{\perp,\rm out}/S_{B0}$ is the fraction of incoming reversing-field Poynting flux not exiting in residual in-plane/flux-rope field $B_\perp$, and $f_{\rm pl} \equiv f_{\rm bulk}^{\rm (cov)} + f_{\rm int}^{\rm (cov)} = (\bar{\Gamma}_{\rm out}\bar{h}_{\rm ds}/h_0 - 1)/\sigma_h$.

For transverse pressure balance across a 2D magnetostatic plasmoid $\partial_j T_{yj} = 0$ with $T_{yy} = P' + (B_z^2 + B_x^2 - B_y^2)/(8\pi)$, multiplying by $y$ and integrating over the plasmoid cross-section $A$ yields (under the simplifying boundary approximation of uniform external normal traction $T_{yj} n_j|_{\partial A} = P_{\rm up} n_y$; note that real elongated plasmoids experience anisotropic $x$ vs $y$ stresses from adjacent X-points and inflows):
$$\bar{P}'_{\rm ds} + \bar{u}'_{B,z} + \xi_{\rm anis}\,\bar{u}'_{B,\perp} = P_{\rm up}, \qquad \xi_{\rm anis} \equiv \frac{\overline{B_x^2} - \overline{B_y^2}}{\overline{B_x^2} + \overline{B_y^2}} \in [-1, 1].$$
**Exact elliptical flux-surface identity:** For any self-similar family of nested elliptical flux surfaces $A_z = A_z(u)$ with $u = x^2/e^2 + y^2$ ($B_x = 2y A_z'(u)$, $B_y = -(2x/e^2) A_z'(u)$), transforming to $(x, y) = (e r\cos\phi, r\sin\phi)$ yields $\overline{B_x^2}/\overline{B_y^2} = e^2$ identically for **every** profile $A_z(u)$, hence $\xi_{\rm anis} = (e^2 - 1)/(e^2 + 1)$ (exact $0$ for circular Shafranov pinches $e=1$; exact $1$ for 1D slabs $e\to\infty$).

Closing the open-exhaust system parametrically with transverse virial balance and bulk $x$-momentum balance parametrized by coherent momentum fraction $\eta_{\rm mom} \in [0, 1]$:
$$2 r_{\rm comp}\frac{\bar{\theta}_{\rm ds}(\bar{h}_{\rm ds})}{h_0} + r_{\rm comp}^2\sigma_h b_g^2 = \sigma_h\big[1 - \xi_{\rm anis}(1 - f_{xy}) + b_g^2\big] + \frac{2\theta_0}{h_0}, \qquad \left(r_{\rm comp}\frac{\bar{h}_{\rm ds}}{h_0} + r_{\rm comp}^2\sigma_h b_g^2\right)(\bar{\Gamma}_{\rm out}^2 - 1) = \eta_{\rm mom} f_{xy}\sigma_h,$$
expanding $r_{\rm comp} = 1 + c_r/b_g^2$ and $\bar{\Gamma}_{\rm out} = 1 + c_G/b_g^2$ in the strong-guide-field limit ($b_g \gg 1, \sigma_h \gg 1$, $\bar{h}_{\rm ds} \simeq 4\bar{\theta}_{\rm ds}$) yields the **exact parametric strong-$b_g$ conservation theorem**:
$$c_G = \frac{\eta_{\rm mom} f_{xy}}{2}, \qquad f_{\rm pl} \longrightarrow \frac{2}{3}\Big[(1 - \eta_{\rm mom})f_{xy} - (1 - \xi_{\rm anis})(1 - f_{xy})\Big], \qquad f_{\Delta S_g} \longrightarrow \frac{1 + 2\eta_{\rm mom}}{3}f_{xy} + \frac{2}{3}(1 - \xi_{\rm anis})(1 - f_{xy}).$$
This exact relation proves two general physical constraints independent of parameter choices:
1. Setting $\eta_{\rm mom} \to 1$ and $\xi_{\rm anis} \to 1$ recovers the ideal Petschek vanishing-heating limit $f_{\rm pl} \to 0$, confirming that momentum thermalization ($\eta_{\rm mom} < 1$) is required for $O(1)$ plasma heating at $b_g \gg 1$.
2. Physical positivity ($f_{\rm pl} > 0$) requires $\xi_{\rm anis} > 1 - \frac{(1-\eta_{\rm mom})f_{xy}}{1-f_{xy}}$; in particular, circular flux ropes ($\xi_{\rm anis} = 0$) violate $f_{\rm pl} > 0$ at $b_g \gg 1$ whenever $f_{xy} < 1/(2 - \eta_{\rm mom})$ (for $f_{xy} = 0.55, \eta_{\rm mom} = 0.35$, positivity requires $\xi_{\rm anis} > 0.2056$, i.e. $e > 1.232$, while $\xi_{\rm anis} = 0$ yields an unphysical $f_{\rm pl} = -0.0617$).

Finally, for any specified downstream comoving mean energy $\langle\gamma'\rangle_{\rm ds}$, high-energy power-law index $p_>$, and cutoff $\gamma_{\rm cut}$, enforcing exact particle-number conservation $\int_0^\infty f_{\rm ds}(x)\,dx = 1$ and exact energy conservation $\int_0^\infty x\,f_{\rm ds}(x)\,dx = \langle\gamma'\rangle_{\rm ds} - 1$ ($x \equiv \gamma - 1$) defines a zero-extra-parameter one-to-one mapping between two widely used thermal/nonthermal diagnostics:
1. **Diagnostic A ($C^1$-tangent-matched Maxwell–Jüttner core + exponential-cutoff kinetic-energy power-law tail):**
   $$f_{\rm ds}(x) = C \begin{cases} (1+x)\sqrt{x(x+2)}\,e^{-x/\theta_{\rm th}}, & 0 \le x \le x_{\rm inj}, \\ (1+x_{\rm inj})\sqrt{x_{\rm inj}(x_{\rm inj}+2)}\,e^{-x_{\rm inj}/\theta_{\rm th}}\left(\frac{x}{x_{\rm inj}}\right)^{-p_>} e^{-(x - x_{\rm inj})/x_{\rm cut}}, & x > x_{\rm inj}, \end{cases}$$
   with $x_{\rm inj}(\theta_{\rm th})$ uniquely fixed by exact $C^1$ logarithmic-derivative matching $\frac{x_{\rm inj}}{1+x_{\rm inj}} + \frac{1}{2} + \frac{x_{\rm inj}}{2(x_{\rm inj}+2)} + p_> = x_{\rm inj}(\theta_{\rm th}^{-1} - x_{\rm cut}^{-1})$ and $\theta_{\rm th}$ uniquely fixed by $\langle 1+x\rangle = \langle\gamma'\rangle_{\rm ds}$. We evaluate both the French et al. (2023) threshold split ($\eta_{N,\rm thr}, \eta_{E,\rm thr}$ for $x > x_{\rm inj}$) and the extrapolated-MJ-subtracted excess ($\eta_{N,\rm exc}, \eta_{E,\rm exc}$).
2. **Diagnostic B (Hoshino 2023/2024 relativistic $\kappa$-distribution with $\kappa = p_> + 1$ and matched low-energy MJ subtraction):**
   $$f_\kappa(x; \theta_\kappa, \kappa) = \mathcal{N}_\kappa(1+x)\sqrt{x(x+2)}\left(1 + \frac{x}{\kappa\theta_\kappa}\right)^{-(\kappa+1)} e^{-(1+x)/\gamma_{\rm cut}}, \qquad \varepsilon_{\rm ene} = 1 - \frac{\int x f_{\rm MJ}^{(\kappa)} dx}{\int x f_\kappa dx},$$
   with $\theta_\kappa$ uniquely fixed by $\langle 1+x\rangle = \langle\gamma'\rangle_{\rm ds}$.

---

### PART II: Calibrated Phenomenological 3D Closure Model

To generate quantitative 3D outflow, energy-partition, and spectral predictions beyond Part I's fluid theorems and parametric bounds, we adopt an explicitly calibrated phenomenological closure. **Every assumed closure law and calibrated constant is itemized below (none of these are claimed to be derived from first principles):**

| Closure Input | Baseline Value | Physical Role | Status / Source |
|---|---|---|---|
| $\eta_{\rm 3D}$ | $0.2202$ | Global 3D active-area efficiency in $\beta_{\rm rec, 3D} = \eta_{\rm 3D} R_{\rm max}$ | Single-anchor calibration on Zhang et al. (2023) $\sigma=30, b_g=0.1$ ($\beta_{\rm rec}=0.063$) |
| $f_{xy}^{\rm 2D}$ | $0.55$ | 2D reversing-field dissipation fraction ($1 - \alpha_{\perp,\rm 2D}$) | Calibrated to Sironi, Petropoulou & Giannios (2015) 2D PIC at $b_g=0$ |
| $\eta_{\rm mom}$ | $0.35$ (band $[0.25, 0.50]$) | Coherent bulk $x$-momentum retention vs merger thermalization | Assumed phenomenological parameter |
| $e^2(b_g) = e_0^2(1+b_g^2)$ | $e_0 = 1.5$ | Plasmoid elongation law setting $\xi_{\rm el} = (e^2-1)/(e^2+1)$ | $e_0$ from Sironi et al. (2016) at $b_g=0$; $(1+b_g^2)$ stiffening is an assumed ansatz (sensitivity tested with $e = e_0$ constant) |
| $b_{g,\rm KS}$, $\Lambda_{\rm kink}$ | $0.50$, $0.75$ (band $[0.4, 1.2]$) | 3D kink stabilization threshold and open-exhaust kink-relaxation factor | $b_{g,\rm KS}$ from Werner & Uzdensky (2017); $\Lambda_{\rm kink}$ assumed phenomenological parameter |
| $P_{\rm cap}$ | $\pi\beta_z\beta_{\rm rec, 3D}(\infty,0)$ | Constant flux-rope capture probability per Speiser half-bounce | Calibrated assumption fixing $p_>(\infty,0) = 2$ by construction (breaks down by $b_g = 2$) |
| $\kappa_{\rm pl}$ | $1.0$ (3D), $1.2$ (2D) | Plasmoid acceleration prefactor in Sironi et al. (2016) chain integral | Adopted from Sironi et al. (2016) |

#### 2.1 Single-Anchor Calibrated 3D Reconnection Rate

Setting $\beta_{\rm rec, 3D}(\sigma_h, b_g) = \eta_{\rm 3D} R_{\rm max}(\sigma_h, b_g)$ with $\eta_{\rm 3D} \equiv 0.063/R_{\rm max}(30, 0.1) = 0.2202$ uses **only one simulation point** (Zhang et al. 2023, $\sigma=30, b_g=0.1$) for normalization. All other Zhang et al. (2023) magnetizations ($\sigma=3, 10$) and all Karavola, Sironi & Petropoulou (2026) guide-field runs ($\sigma=10, b_g \in [0, 1]$) are strictly **out-of-sample** comparisons.

#### 2.2 Calibrated 3D Helicity-Constrained Flux-Rope Relaxation and Outflow Hierarchy

For $0 \le b_g < b_{g,\rm KS}$, we model 3D kink decay of Z-pinch/screw-pinch flux ropes (Werner & Uzdensky 2017, 2021) phenomenologically via
$$f_{xy}^{\rm 3D}(b_g) = f_{xy}^{\rm 2D} + (1 - f_{xy}^{\rm 2D})\,q_{\rm exc}\left[1 - \exp\!\left(-\Lambda_{\rm kink}\sqrt{q_{\rm exc}}\right)\right]\Theta(b_{g,\rm KS} - b_g), \qquad q_{\rm exc} \equiv 1 - \left(\frac{b_g}{b_{g,\rm KS}}\right)^2,$$
returning to $f_{xy}^{\rm 2D} = 0.55$ for $b_g \ge b_{g,\rm KS} = 0.50$. Inserting $f_{xy}^{\rm 3D}(b_g)$, $\eta_{\rm mom} = 0.35$, and $\xi_{\rm el}(b_g) = [e^2(b_g)-1]/[e^2(b_g)+1]$ with $e^2(b_g) = e_0^2(1+b_g^2)$ into the exact 3-equation open-exhaust solver of Section 1.5 yields the thermalized bulk exhaust state $(\bar{\Gamma}_{\rm out}, r_{\rm comp}, \bar{\theta}_{\rm ds})$ and opening aspect ratio $\delta_{\rm ex}/L = \beta_{\rm rec, 3D}/(\bar{\Gamma}_{\rm out}\bar{\beta}_{\rm out} r_{\rm comp})$, alongside the inter-plasmoid jet speed $\Gamma_{\rm jet} = \Gamma_{Ax}$ and the size-integrated $dN/dw \propto w^{-2}$ plasmoid-chain mean $\bar{\Gamma}_{\rm hier} = \int_0^1 \sqrt{1 + u_{Ax}^2\tanh^2(\kappa_{\rm pl}/(u_{Ax}\xi))}\,d\xi$ (Sironi et al. 2016). Under the baseline $e^2(b_g) = e_0^2(1+b_g^2)$ stiffening ansatz ($\xi_{\rm el} \to 1$), Part I's strong-$b_g$ asymptote evaluates to $f_{S_\perp} = 0.450$, $f_{\Delta S_g} \to 0.312$, $f_{\rm pl} \to 0.238$; if $e = e_0 = 1.5$ is held constant ($\xi_{\rm el} = 5/13 = 0.3846$), $f_{\rm pl}$ drops to $0.054$ at $b_g \gg 1$, highlighting the genuine closure sensitivity to $e(b_g)$ quantified in Section 7b of `verify.py`.

For a **closed periodic box** (Werner & Uzdensky 2017 Table 1), a radial cylindrical Bennett-pinch equilibrium $P(r) + B_z(r)^2/(8\pi) = B_{ze}^2/(8\pi) + (B_{\phi 0}^2/4\pi)(1 - r^2/a^2)$ takes **two external inputs** — the PIC-measured dissipated fraction $f_{xy}(b_g)$ and an assumed reconnected flux fraction $\lambda(b_g)$ (tested with $\lambda = \min(0.85, 2 f_{xy})$) — and qualitatively reproduces the non-monotonic rise-and-fall of $+\Delta U_{B,z}/U_{B0}$ peaking at $b_g = 0.50$ ($0.034$ vs PIC $0.060$, roughly half the PIC magnitude because a single parabolic pinch underestimates central $B_z$ compression).

#### 2.3 Calibrated 3D Spectral Index Ansatz $p_>(\sigma_h, b_g)$ and Coupled Downstream Spectra

In Zhang et al. (2023)'s 3D free–trapped steady-state kinetic equation, free particles meandering across the current layer accelerate at $\dot{\gamma}_{\rm free} \simeq \beta_z \beta_{\rm rec, 3D}(\sigma_h, b_g)\,\omega_{c0}$ ($t_{\rm acc} = \gamma/(\beta_z \beta_{\rm rec, 3D}\omega_{c0})$) and are captured by downstream flux ropes on timescale $t_{\rm esc} = t_{\rm bounce}/P_{\rm cap} = \pi\gamma/(P_{\rm cap}\omega_{c0})$, giving $p_> = 1 + t_{\rm acc}/t_{\rm esc}$. If — as a **calibrated phenomenological ansatz** — one assumes that $P_{\rm cap}/\beta_z$ is independent of $(\sigma_h, b_g)$ and calibrates it to Zhang et al. (2023)'s weak-$b_g$, high-$\sigma$ asymptotic value $p_>(\infty, 0) = 2$ (fixing $P_{\rm cap} = \pi\beta_z\beta_{\rm rec, 3D}(\infty,0)$ by construction), then
$$p_>(\sigma_h, b_g) = 1 + \frac{\beta_{\rm rec, 3D}(\infty, 0)}{\beta_{\rm rec, 3D}(\sigma_h, b_g)} = 1 + \frac{R_{\rm max}(\infty, 0)}{R_{\rm max}(\sigma_h, b_g)},$$
with system-size cutoff $\gamma_{\rm cut}(\sigma_h, b_g; L) = \langle\gamma'\rangle_{\rm ds} + \beta_{\rm rec, 3D}(\sigma_h, b_g)(L/r_{L0})\sigma_c$ ($r_{L0} \equiv \sigma_c c/\omega_{c0}$). Because $P_{\rm cap}/\beta_z = \text{const}$ is an unproved assumption (and ignores both increasing field alignment $\beta_z \to 1$ and the steep decline in the fast-accelerating particle fraction from $\simeq 0.07$ at $b_g=0$ to $\simeq 0.005$ at $b_g=1$ reported by Karavola et al. 2026), its breakdown at strong guide field ($b_g = 2$, where it predicts $4.20$ vs $3.3 \pm 0.3$ in Werner & Uzdensky 2017) is explicitly tracked in our benchmark and sensitivity tables.

*(Note: The test-particle Boris orbit spectral-index verification claimed in an earlier version has been completely withdrawn, as the fixed-time, prescribed-field orbit run produced a peaked non-power-law distribution rising up to $\gamma \approx 30\text{--}35$ inside the fit window rather than a steady-state power law.)*

---

## Verification

All Part I exact theorems, 16-equation RD+SS jump and Lichnerowicz evolutionary checks, strong-$b_g$ Richardson extrapolations, zero-parameter rate-ceiling tests, elliptical virial integrals, Diagnostic A $\leftrightarrow$ B mappings, and Part II calibrated model benchmarks, master tables, and sensitivity bands are reproduced deterministically by [verify.py](file:///workspace/submission/PC-003192/verify.py) (pure Python 3 + `numpy` + `scipy`, zero network access, runtime **9.09 s**, exit code 0, all assertions passed).

### Key Output from `python3 /workspace/submission/PC-003192/verify.py`

```text
# PART I: EXACT FLUID-LEVEL CONSERVATION LAWS & ANALYTICAL BOUNDS (ZERO FREE PARAMETERS)

[1] EXACT COVARIANT RELATIVISTIC GUIDE-FIELD PETSCHEK (RD + SLOW SHOCK)

--- 1a. Exact 11/18 Theorem Correcting Lyubarsky (2005) Eq. (A33) (sigma_h^-1/2 << b_g << 1) ---
  sigma_h    b_g       X     RD_8     SS_8   ev |     X*f2     X*f3   X*ftot |   ps/pr      m3  G3/GAx
   100000  0.050   250.0  8.3e-12  9.9e-12   OK |  0.17426  0.42196  0.59621 | 0.30221 0.65044 1.00000
   400000  0.050  1000.0  6.5e-11  7.3e-11   OK |  0.17484  0.42273  0.59757 | 0.30177 0.65007 1.00000
   250000  0.020   100.0  3.2e-10  3.7e-10   OK |  0.16811  0.43304  0.60115 | 0.32184 0.66127 1.00000
  2500000  0.020  1000.0  1.1e-10  1.6e-10   OK |  0.16981  0.43542  0.60523 | 0.32042 0.66012 1.00000
    Richardson b_g->0 at X=1000: X*f2=0.16646 (1/6=0.16667), X*f3=0.44388 (4/9=0.44444), X*ftot=0.61034 (11/18=0.61111)

--- 1b. Exact Strong-Guide-Field General-Gamma_ad Theorem (b_g >> 1, X >> 1; sigma_h=20, v_in=0.005) ---
  Gamma_ad = 4/3:
     b_g     X     SS_8  ev | rho3/1 bg2*ps/pr   bg2*m3  bg4*th3   X*ftot   Bz3/Bg
     1.0    20  6.4e-14  OK |  7.223   0.05765  0.29453  0.01950  0.48707  1.96909
     2.0    80  4.5e-12  OK |  7.024   0.07438  0.46727  0.03288  0.49517  1.24830
     3.0   180  5.7e-12  OK |  7.005   0.07906  0.52545  0.03733  0.49746  1.11081
     4.0   320  4.3e-11  OK |  7.002   0.08092  0.54968  0.03918  0.49836  1.06242
    Richardson (3,4->inf): bg2*ps/pr=0.08332 (0.08333), bg2*m3=0.58085 (0.58333), bg4*th3=0.04156 (0.04167), X*ft=0.49953 (0.50000)
  Synge EOS (Gamma_ad -> 5/3 as th3->0):
     b_g     X     SS_8  ev | rho3/1 bg2*ps/pr   bg2*m3  bg4*th3   X*ftot   Bz3/Bg
     1.0    20  1.6e-13  OK |  4.278   0.11028  0.33376  0.03730  0.49642  1.96816
     2.0    80  7.1e-13  OK |  4.030   0.14800  0.53351  0.06542  0.49653  1.24827
     3.0   180  1.2e-12  OK |  4.007   0.15795  0.60038  0.07456  0.49779  1.11081
     4.0   320  1.4e-11  OK |  4.002   0.16179  0.62817  0.07833  0.49848  1.06242
    Richardson (3,4->inf): bg2*ps/pr=0.16672 (0.16667), bg2*m3=0.66389 (0.66667), bg4*th3=0.08317 (0.08333), X*ft=0.49936 (0.50000)

[2] WARM-UPSTREAM GOODBRED-LIU EXTENSION & LOCAL RATE CEILING R_max(sigma_h, b_g)
    Exact algebraic asymptotes (ZERO free parameters, independent of n_1'/n_0' at sigma_h>>1):
      b_g = 0:    S_0   = 0.485868, R_max(inf, 0)         = 0.300283 (num 0.300283)
      b_g >> 1:   S_inf = 0.329386, b_g*R_max(inf, b_g)   = 0.201162 (num 0.201157)
      Ratio to naive 1/b_g Alfvénic scaling: 0.669909 (33.01% steeper suppression)
    Max relative diff (compressible vs incompressible) at sigma_h=  10.0: 3.718%
    Max relative diff (compressible vs incompressible) at sigma_h=  30.0: 1.710%
    Max relative diff (compressible vs incompressible) at sigma_h=1000.0: 0.065%

[3] EXACT PARAMETRIC OPEN-EXHAUST CONSERVATION THEOREMS & DIAGNOSTIC A <-> B MAPPING
    Minimum anisotropy for f_pl>0 at (f_xy=0.55, eta_mom=0.35): xi_min = 0.2056 (e_min = 1.232); xi=0 gives unphysical f_pl = -0.0617
    Diagnostic A vs B (<g_c>=15, g_cut=400):
      p=2.00 (kappa=3.0): A:eE_T=0.810, A:eE_E=0.673, B:eene=0.952 (B/A_exc=1.41)
      p=3.30 (kappa=4.3): A:eE_T=0.354, A:eE_E=0.181, B:eene=0.823 (B/A_exc=4.55)
      p=4.00 (kappa=5.0): A:eE_T=0.215, A:eE_E=0.088, B:eene=0.753 (B/A_exc=8.61)

# PART II: CALIBRATED PHENOMENOLOGICAL 3D CLOSURE MODEL (EXPLICITLY CALIBRATED INPUTS)

[4] SINGLE-ANCHOR 3D RECONNECTION RATE (eta_3D = 0.2202 on Zhang+2023 sigma=30, b_g=0.1)
  4a. Zhang et al. (2023) (3D, b_g=0.1):
    sigma= 3.0 | PIC=0.0400 | Model=0.0512 (diff=+0.0112) [OUT-OF-SAMPLE]
    sigma=10.0 | PIC=0.0580 | Model=0.0596 (diff=+0.0016) [OUT-OF-SAMPLE]
    sigma=30.0 | PIC=0.0630 | Model=0.0630 (diff=+0.0000) [CALIBRATION ANCHOR]
  4b. Karavola+2026 Eq. (4) linear fit (-0.025+-0.009)*b_g + (0.057+-0.004) [OUT-OF-SAMPLE]:
    b_g=0.00 | Karavola Eq.4 fit=0.0570 (+-0.0040) | Model=0.0603 (diff=+0.0033) | Rm/Rm0=1.000
    b_g=0.10 | Karavola Eq.4 fit=0.0545 (+-0.0041) | Model=0.0596 (diff=+0.0051) | Rm/Rm0=0.988
    b_g=0.30 | Karavola Eq.4 fit=0.0495 (+-0.0048) | Model=0.0548 (diff=+0.0053) | Rm/Rm0=0.909
    b_g=0.50 | Karavola Eq.4 fit=0.0445 (+-0.0060) | Model=0.0485 (diff=+0.0040) | Rm/Rm0=0.804
    b_g=1.00 | Karavola Eq.4 fit=0.0320 (+-0.0098) | Model=0.0348 (diff=+0.0028) | Rm/Rm0=0.577

[6] CALIBRATED 3D CLOSURE TABLES (Cold Upstream theta_0=0, L/r_L0=300, eta_3D=0.2202)
=== Calibrated 3D Closure: sigma_h =  10.0 ===
 b_g  b_rec    d/L | G_jet  G_hr  G_bk  r_c |  f_Sp f_dSg  f_bk f_thA f_ntA |   ~bk  ~thA  ~ntA |   p_>  g_inj   g_cut  B:nt
 0.0 0.0603 0.0693 |  3.32  2.23  1.07 2.28 | 0.213 0.000 0.059 0.171 0.558 | 0.074 0.217 0.709 |  2.10   4.83   187.1 0.918
 0.1 0.0596 0.0696 |  3.18  2.18  1.07 2.23 | 0.225 0.014 0.057 0.168 0.536 | 0.075 0.221 0.704 |  2.11   4.76   184.7 0.916
 0.3 0.0548 0.0719 |  2.50  1.95  1.07 1.98 | 0.320 0.101 0.045 0.148 0.386 | 0.078 0.255 0.667 |  2.21   4.21   169.3 0.896
 0.5 0.0485 0.0782 |  1.96  1.70  1.07 1.69 | 0.450 0.199 0.028 0.110 0.213 | 0.079 0.315 0.606 |  2.36   3.32   148.6 0.854
 1.0 0.0348 0.0894 |  1.38  1.34  1.05 1.24 | 0.450 0.298 0.016 0.131 0.104 | 0.064 0.521 0.415 |  2.90   3.60   107.0 0.762
 2.0 0.0205 0.0973 |  1.12  1.11  1.02 1.06 | 0.450 0.314 0.007 0.193 0.036 | 0.028 0.818 0.154 |  4.22   5.03    64.2 0.607

=== Calibrated 3D Closure: sigma_h =  30.0 ===
 b_g  b_rec    d/L | G_jet  G_hr  G_bk  r_c |  f_Sp f_dSg  f_bk f_thA f_ntA |   ~bk  ~thA  ~ntA |   p_>  g_inj   g_cut  B:nt
 0.0 0.0639 0.0687 |  5.57  2.74  1.07 2.41 | 0.213 0.000 0.055 0.139 0.593 | 0.070 0.177 0.753 |  2.03  10.60   592.6 0.955
 0.1 0.0630 0.0688 |  4.91  2.61  1.07 2.36 | 0.225 0.015 0.054 0.138 0.568 | 0.071 0.182 0.747 |  2.05  10.47   583.7 0.953
 0.3 0.0573 0.0708 |  3.02  2.13  1.07 2.06 | 0.320 0.109 0.042 0.124 0.405 | 0.073 0.217 0.709 |  2.15   9.21   528.2 0.940
 0.5 0.0501 0.0768 |  2.13  1.79  1.07 1.72 | 0.450 0.210 0.024 0.095 0.221 | 0.071 0.279 0.650 |  2.32   7.01   458.6 0.913
 1.0 0.0354 0.0886 |  1.40  1.36  1.05 1.25 | 0.450 0.310 0.013 0.118 0.109 | 0.054 0.492 0.454 |  2.87   7.91   324.1 0.839
 2.0 0.0207 0.0970 |  1.12  1.12  1.02 1.06 | 0.450 0.324 0.005 0.181 0.039 | 0.023 0.803 0.175 |  4.20  11.70   191.8 0.693

=== Calibrated 3D Closure: sigma_h = 100.0 ===
 b_g  b_rec    d/L | G_jet  G_hr  G_bk  r_c |  f_Sp f_dSg  f_bk f_thA f_ntA |   ~bk  ~thA  ~ntA |   p_>  g_inj   g_cut  B:nt
 0.0 0.0654 0.0684 | 10.05  3.33  1.07 2.47 | 0.213 0.000 0.054 0.125 0.608 | 0.068 0.159 0.773 |  2.01  30.01  2018.5 0.971
 0.1 0.0644 0.0685 |  7.14  2.99  1.07 2.41 | 0.225 0.016 0.052 0.125 0.582 | 0.069 0.164 0.767 |  2.03  29.67  1985.6 0.970
 0.3 0.0582 0.0703 |  3.32  2.23  1.08 2.09 | 0.320 0.113 0.041 0.113 0.414 | 0.071 0.199 0.729 |  2.14  25.94  1787.5 0.961
 0.5 0.0507 0.0762 |  2.20  1.82  1.07 1.74 | 0.450 0.216 0.023 0.086 0.225 | 0.068 0.258 0.674 |  2.30  19.11  1544.6 0.944
 1.0 0.0356 0.0883 |  1.41  1.36  1.05 1.25 | 0.450 0.316 0.012 0.111 0.112 | 0.050 0.472 0.478 |  2.86  22.04  1084.3 0.883
 2.0 0.0207 0.0969 |  1.12  1.12  1.02 1.06 | 0.450 0.330 0.005 0.174 0.041 | 0.021 0.792 0.188 |  4.19  33.83   638.2 0.745

[7] SENSITIVITY & CLOSURE UNCERTAINTY ANALYSIS (sigma_h = 30)
  7b. Closure parameter band (eta_mom in [0.25,0.50], lam_kink in [0.4,1.2], e(b_g) stiffening on/off):
    b_g=0.0: f_pl in [0.698, 0.864], dSg = 0.000,          G_out in [1.048, 1.108], bulk/pl in [0.048, 0.101]
    b_g=0.5: f_pl in [0.309, 0.352], dSg in [0.198, 0.241], G_out in [1.048, 1.099], bulk/pl in [0.050, 0.099]
    b_g=1.0: f_pl in [0.148, 0.265], dSg in [0.285, 0.402], G_out in [1.034, 1.071], bulk/pl in [0.038, 0.078]
    b_g=2.0: f_pl in [0.050, 0.259], dSg in [0.291, 0.500], G_out in [1.014, 1.029], bulk/pl in [0.016, 0.045]
  7c. Spectral-index sensitivity at b_g = 2.0 (sigma_h = 30, L/r_L0 = 300):
    Const-cap ansatz (p=4.20): g_inj=11.70, th=1.76, (~bk,~thA,~ntA)=(0.023,0.803,0.175), A:exc=0.069, B:nt=0.693
    WU17 3D PIC     (p=3.30): g_inj= 9.29, th=1.61, (~bk,~thA,~ntA)=(0.023,0.641,0.337), A:exc=0.177, B:nt=0.783
  7d. Warm upstream invariance at sigma_h=10 (theta_0=0..10, h_0=1.00..40.05):
    b_g=0.0: G_out=1.071..1.069, r=2.28..2.33, <g_c>/h0=6.27..6.23 (<1% drift), f_pl=0.787
    b_g=0.5: G_out=1.065..1.065, r=1.69..1.71, <g_c>/h0=3.27..3.14 (<=4% drift), f_pl=0.351..0.346

ALL ASSERTIONS PASSED. Verification completed in 9.09 s.
```

---

## Sources

All sources listed below were downloaded directly from arXiv (LaTeX source or PDF) and inspected verbatim:

1. D. A. Uzdensky (2011), *Magnetic Reconnection in Extreme Astrophysical Environments*, Space Sci. Rev. 160, 45 — `arXiv:1101.2472`, https://arxiv.org/abs/1101.2472
2. M. Goodbred & Y.-H. Liu (2022), *First-Principles Theory of the Relativistic Magnetic Reconnection Rate in Astrophysical Pair Plasmas*, Phys. Rev. Lett. 129, 265101 — `arXiv:2301.12111`, https://arxiv.org/abs/2301.12111
3. F. Guo, Y.-H. Liu, S. Zenitani & M. Hoshino (2024), *Magnetic Reconnection and Associated Particle Acceleration in High-energy Astrophysics*, Space Sci. Rev. 220, 43 — `arXiv:2309.13382`, https://arxiv.org/abs/2309.13382
4. L. Sironi, D. A. Uzdensky & D. Giannios (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, Annu. Rev. Astron. Astrophys. — `arXiv:2506.02101`, https://arxiv.org/abs/2506.02101
5. Y. E. Lyubarsky (2005), *On the relativistic magnetic reconnection*, MNRAS 358, 113 (DOI: 10.1111/j.1365-2966.2005.08767.x) — `arXiv:astro-ph/0501392`, https://arxiv.org/abs/astro-ph/0501392
6. S. Zenitani, M. Hesse & A. Klimas (2009), *Two-Fluid Magnetohydrodynamic Simulations of Relativistic Magnetic Reconnection*, ApJ 705, 907 — `arXiv:0909.1955`, https://arxiv.org/abs/0909.1955
7. Y.-H. Liu, F. Guo, W. Daughton, H. Li & M. Hesse (2015), *Scaling of Magnetic Reconnection in Relativistic Collisionless Pair Plasmas*, Phys. Rev. Lett. 114, 095002 — `arXiv:1410.3178`, https://arxiv.org/abs/1410.3178
8. Y.-H. Liu, M. Hesse, F. Guo, W. Daughton, H. Li, P. A. Cassak & M. A. Shay (2017), *Why does Steady-State Magnetic Reconnection have a Maximum Local Rate of Order 0.1?*, Phys. Rev. Lett. 118, 085101 — `arXiv:1611.07859`, https://arxiv.org/abs/1611.07859
9. Y.-H. Liu, S.-C. Lin, M. Hesse, F. Guo, X. Li, H. Zhang & S. Peery (2020), *The Critical Role of Collisionless Plasma Energization on the Structure of Relativistic Magnetic Reconnection*, ApJL 892, L13 — `arXiv:1910.08988`, https://arxiv.org/abs/1910.08988
10. S. Peery, Y.-H. Liu & X. Li (2024), *Conditions for Relativistic Magnetic Reconnection under the Presence of Shear Flow and Guide Field*, ApJ 964, 144 (DOI: 10.3847/1538-4357/ad24e8) — `arXiv:2403.18595`, https://arxiv.org/abs/2403.18595
11. L. Sironi, M. Petropoulou & D. Giannios (2015), *Relativistic jets shine through shocks or magnetic reconnection?*, MNRAS 450, 183 — `arXiv:1502.01021`, https://arxiv.org/abs/1502.01021
12. L. Sironi, D. Giannios & M. Petropoulou (2016), *Plasmoids in relativistic reconnection, from birth to adulthood: first they grow, then they go*, MNRAS 462, 48 — `arXiv:1605.02071`, https://arxiv.org/abs/1605.02071
13. G. R. Werner & D. A. Uzdensky (2017), *Nonthermal Particle Acceleration in 3D Relativistic Magnetic Reconnection in Pair Plasma*, ApJL 843, L27 — `arXiv:1705.05507`, https://arxiv.org/abs/1705.05507
14. G. R. Werner & D. A. Uzdensky (2021), *Reconnection and particle acceleration in three-dimensional current sheet evolution in moderately magnetized astrophysical pair plasma*, J. Plasma Phys. 87, 905870613 — `arXiv:2106.02790`, https://arxiv.org/abs/2106.02790
15. D. A. Uzdensky (2022), *Relativistic non-thermal particle acceleration in two-dimensional collisionless magnetic reconnection*, J. Plasma Phys. 88, 905880114 — `arXiv:2007.09533`, https://arxiv.org/abs/2007.09533
16. O. French, F. Guo, Q. Zhang & D. A. Uzdensky (2023), *Particle Injection and Nonthermal Particle Acceleration in Relativistic Magnetic Reconnection*, ApJ 948, 19 — `arXiv:2210.08358`, https://arxiv.org/abs/2210.08358
17. H. Zhang, L. Sironi, D. Giannios & M. Petropoulou (2023), *The Origin of Power-law Spectra in Relativistic Magnetic Reconnection*, ApJL 956, L36 — `arXiv:2302.12269`, https://arxiv.org/abs/2302.12269
18. M. Hoshino (2023), *Energy Partition of Thermal and Nonthermal Particles in Magnetic Reconnection*, ApJ 946, 77 — `arXiv:2302.13517`, https://arxiv.org/abs/2302.13517
19. M. Hoshino (2024), *Energy partitioning in three-dimensional magnetic reconnection with a guide magnetic field*, Phys. Plasmas 31, 082902 — `arXiv:2404.15662`, https://arxiv.org/abs/2404.15662
20. L. Comisso & B. Jiang (2023), *Pitch-angle Anisotropy Imprinted by Relativistic Magnetic Reconnection*, ApJ 959, 137 — `arXiv:2310.17560`, https://arxiv.org/abs/2310.17560
21. D. Karavola, L. Sironi & M. Petropoulou (2026), *Guide field effects on particle acceleration in three-dimensional relativistic magnetic reconnection* — `arXiv:2610.03427`, https://arxiv.org/abs/2610.03427

---

## Comparison with known results

### Part I Comparisons (Exact Fluid / Zero-Free-Parameter Benchmarks)

| Benchmark / Published Record | Published Result | Present Part I Result (`verify.py`) | Assessment |
|---|---|---|---|
| **Lyubarsky (2005) Eq. (A33)** ($\sigma_h^{-1/2} \ll b_g \ll 1$) | $f_{\rm mat} = \frac{1}{3 b_g^2\sigma_h}$, $\Gamma_3 = 1/b_g$ (asymptotic strip only) | Exact 16-eq RD+SS solver for all $(\sigma_h, b_g, \theta_0)$ with Lichnerowicz evolutionary verification; $f_{\rm mat} = \frac{4}{9} + \frac{1}{6} = \frac{11}{18 b_g^2\sigma_h}$ ($1.833\times$ higher); new general-$\Gamma_{\rm ad}$ strong-$b_g$ theorem ($\frac{\psi_s}{\psi_r}\to\frac{\Gamma_{\rm ad}-1}{4b_g^2}$, $m_3\to\frac{\Gamma_{\rm ad}+1}{4b_g^2}$, $f_{\rm mat}\to\frac{1}{2b_g^2\sigma_h}$) | **Exact analytical & numerical correction** to Eq. (A33) plus global & strong-$b_g$ extension |
| **Zenitani, Hesse & Klimas (2009)** (2D two-fluid, $\sigma_{x,\rm in}=4$) | Run 3b ($b_g=0.5$): $v_x \sim 0.8c$, $B_z/B_g \sim 3$; $\sigma_{y,\rm out} = [0, 0.32, 1.21, 4.29, 8.99]$; $\mathcal{R}/\mathcal{R}_0 = [1.000, 0.887, 0.718, 0.521, 0.387]$ | Exact RD+SS ($b_g=0.5$): $v_{x3} = 0.815c$, $B_{z3}/B_g = 3.37$; ideal upper bound $\sigma_{y,\rm out} = [0, 0.55, 1.67, 5.25, 10.53]$; zero-parameter $R_{\rm max}/R_{\rm max,0} = [1.000, 0.948, 0.837, 0.620, 0.471]$ (vs naive $v_{Ax}$: $[1.000, 0.976, 0.913, 0.745, 0.598]$) | Exact RMHD upper bound for $\sigma_{y,\rm out}$; $R_{\rm max}$ halves the naive-$v_{Ax}$ overshoot on rate suppression |
| **Goodbred & Liu (2022)** & **Liu et al. (2017)** | Cold $h_0=1, b_g=0$ 1D Jensen bound and $R_{\rm max}(\infty,0) \approx 0.3$ | Warm $h_0(\theta_0)$ generalization, $4\times$ tighter 3D isotropic Synge bound, and zero-parameter $R_{\rm max}(\sigma_h, b_g)$ with exact $0.6699/b_g$ asymptote | Extends local ceiling to finite $\theta_0$, arbitrary $b_g$, and 3D isotropy |
| **Comisso & Jiang (2023)** Fig. 1b (2D PIC, $\sigma_0=16, b_g \in [1/8, 8]$) | $\langle v_{\rm out}\rangle/c \approx [1+b_g^2]^{-1/2}$, while $\langle R_{\rm rec}\rangle/\langle R_{\rm rec}(1/8)\rangle \approx [1.00, 0.94, 0.73, 0.51, 0.29, 0.18, 0.09]$ (read from Fig. 1b) | Zero-parameter $R_{\rm max}/R_{\rm max,ref} = [1.000, 0.947, 0.810, 0.576, 0.338, 0.178, 0.090]$ (vs naive $[1+b_g^2]^{-1/2}$: $[1.000, 0.978, 0.901, 0.713, 0.451, 0.244, 0.125]$) | Out-of-sample confirmation of the $\sim 33\%$ steeper strong-$b_g$ suppression across two decades of $b_g$ |

### Part II Comparisons (Calibrated 3D Closure Model — Calibration Anchors vs Out-of-Sample Benchmarks)

| Benchmark / Published Record | Published Result | Present Part II Model (`verify.py`) | Honest Assessment / Discrepancies |
|---|---|---|---|
| **Zhang et al. (2023)** (3D PIC, $b_g=0.1, \sigma = 3, 10, 30$) | $\beta_{\rm rec} = [0.040, 0.058, 0.063]$; $p_> = [2.40, 2.10, 2.00]$ | $\beta_{\rm rec, 3D} = [0.0512, 0.0596, 0.0630]$ ($\sigma=30$ is the single calibration anchor $\eta_{\rm 3D}=0.2202$); calibrated ansatz $p_> = [2.29, 2.11, 2.05]$ | Out-of-sample $\sigma=10$ agrees ($+2.8\%$); $\sigma=3$ rate is overpredicted ($+28\%$) because $R_{\rm max}$ neglects finite X-line pressure at low $\sigma$ |
| **Karavola, Sironi & Petropoulou (2026)** (3D PIC, $\sigma=10, b_g \in [0, 1]$) | **Linear fit Eq. (4)** over $t \ge 3 L/c$: $\langle\beta_{\rm rec}\rangle \simeq (-0.025 \pm 0.009)b_g + (0.057 \pm 0.004)$ (evaluates to $[0.0570, 0.0545, 0.0495, 0.0445, 0.0320]$; $\pm 0.004$ is intercept uncertainty only); Fig. 3 top-right shows $b_g=0$ near $\sim 0.07$ and $b_g=1$ near $\sim 0.03$ (direct ratio $\sim 0.40\text{--}0.45$) | Out-of-sample $\beta_{\rm rec, 3D} = [0.0603, 0.0596, 0.0548, 0.0485, 0.0348]$; relative ratio $R_{\rm max}(10,1)/R_{\rm max}(10,0) = 0.577$ | Within the Eq. (4) intercept/slope uncertainty band at $b_g=0, 0.5, 1.0$ (slightly above the linear fit at $b_g=0.1, 0.3$); less steep than the direct $b_g=1/b_g=0$ curve ratio in Fig. 3 |
| **Sironi, Petropoulou & Giannios (2015)** Table 2 (2D PIC, $\sigma=50, b_g=0\text{--}3$) | $f_{\rm rec} = [0.52, 0.50, 0.35, 0.25, 0.14, 0.04]$; $U_e$-weighted $\langle U_e/(U_e+U_B)\rangle = [0.70, 0.63, 0.49, 0.35, 0.21, 0.05]$ | Calibrated 2D exhaust ($f_{xy}^{\rm 2D}=0.55$ at $b_g=0$): $f_{\rm rec} = [0.529, 0.504, 0.378, 0.217, 0.116, 0.023]$ (vs SPG15's compression-free fit $[0.529, 0.524, 0.487, 0.393, 0.270, 0.055]$); **unweighted** $\bar{u}_e/(\bar{u}_e+\bar{u}_B) = [0.550, 0.524, 0.392, 0.224, 0.119, 0.023]$ | Including guide-field compression $f_{\Delta S_g}$ substantially improves $f_{\rm rec}(b_g)$ over SPG15's fit for $b_g \ge 0.3$; unweighted equipartition is $1.20\text{--}2.17\times$ below SPG15's $U_e$-weighted diagnostic (no ad-hoc $1.3$ factor applied) |
| **Werner & Uzdensky (2017)** Table 1 (3D periodic PIC, $\sigma_h=25, b_g=0\text{--}2$) | $p_{\rm 3D} = [2.0\pm0.1, 2.1\pm0.1, 2.2\pm0.1, 2.7\pm0.2, 3.3\pm0.3]$; $+\Delta U_{B,z}/U_{B0} = [0, 0.04, 0.06, 0.04, 0.01]$; 3D exceeds 2D dissipation only at $b_g < 0.5$ | Constant-$P_{\rm cap}$ ansatz $p_> = [2.04, 2.13, 2.32, 2.87, 4.20]$; closed-box pinch (with external $f_{xy}$ and $\lambda=\min(0.85, 2 f_{xy})$) gives $\Delta U_{B,z}/U_{B0} = [0, 0.017, 0.034, 0.024, 0.006]$ | Matches $p_{\rm 3D}$ for $b_g \le 1$, **but overpredicts $b_g=2$ by $+0.90$ ($+3.0\sigma$)** (2D Comisso & Jiang 2023 Fig. 4b similarly has $p_> \approx 3.0\text{--}3.5$ at $\sigma_0=32\text{--}64, b_g=2$), showing breakdown of constant $P_{\rm cap}$ at $b_g \gtrsim 1$; pinch qualitatively reproduces the $b_g=0.5$ peak at $\sim 0.5\times$ amplitude |
| **French et al. (2023)** Appendix B (2D PIC, $\sigma_c=50, \theta_0=0.25 \implies \sigma_h=29.11, b_g=0.1\text{--}1.0$) | $p = [1.88, 1.91, 2.18, 2.69]$; $\gamma_{\rm inj} = [9.0, 7.7, 9.8, 14.5]$; $\eta_N \approx [0.35, 0.35, 0.27, 0.15]$; $\eta_E \approx [0.90, 0.90, 0.80, 0.60]$ | Calibrated 2D exhaust + Diagnostic A: $p_> = [2.05, 2.15, 2.32, 2.87]$; $\gamma_{\rm inj} = [12.26, 12.14, 11.72, 13.10]$; $\eta_{N,\rm thr} = [0.370, 0.334, 0.289, 0.178]$; $\eta_{E,\rm thr} = [0.808, 0.754, 0.687, 0.469]$ | Reproduces the dip-and-rise of $\gamma_{\rm inj}(b_g)$ and simultaneous decline of $(\eta_N, \eta_E)$ (slightly steeper $p_>$ by $\sim 0.15\text{--}0.24$, lowering $\eta_E$ by $\sim 0.09\text{--}0.15$) |
| **Hoshino (2023, 2024)** (2D vs 3D, $T_0/mc^2=1, \sigma=2, b_g \in [0, 2.5]$) | $\varepsilon_{\rm ene} \approx 0.90$ ($b_g < 0.25$), dropping at $b_g=2.5$ to $0.27$ (2D) vs $0.60$ (3D, $\kappa \approx 3\text{--}4$) | Exact Diagnostic B ($\kappa = p_>+1$) vs Diagnostic A mapping: $\varepsilon_{\rm ene} = 0.952$ ($p=2.0$) and $0.823$ ($p=3.3$, vs $0.181$ MJ-excess Diagnostic A at $\langle\gamma'\rangle=15$; $0.607$ at $\sigma_h=10, b_g=2.0$) | Quantitatively explains much of the strong-$b_g$ gap between $\kappa$-distribution and MJ+power-law diagnostics |

**Earlier Physics Commons submissions:** Builds on and revises Issue `#11906` in `OpenRSI-Foundation/physics-commons` in response to reviewer requests 1–3 (no other earlier submissions exist for `PC-3192`).
