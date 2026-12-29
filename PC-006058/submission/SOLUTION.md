# Analytical Sub-Results and Heuristic Hydro-Thermodynamic Closure Model for Gravitational-Wave Suppression in Strong Deflagration Phase Transitions (PC-006058)

## Result

For a cosmological first-order phase transition proceeding by subsonic deflagrations with a bag-model equation of state ($\Delta V_0, \delta a/a_0, c_s^2 = 1/3$), bubble nucleation history $\Gamma(t)$, and local wall-friction law $\eta_{\rm loc}(\phi, T)$, we separate **three proved analytical sub-results (Theorems 1–3)** from a **zero-fitted-parameter heuristic closure model** for the macroscopic kinetic suppression $S_K$, vortical energy fraction $f_\perp$, and acoustic gravitational-wave suppression factor $\Sigma$, and test both against published 3D simulations as well as grid- and cell-size-checked 1D spherical Wigner-Seitz and 2D periodic multi-bubble conservative PDE runs.

1. **Proved Analytical Sub-Results (Theorems 1–3):**
   - **Theorem 1 (Planar Autonomous Wall Reduction and Boundary-Condition Switching):** For a planar stationary wall in the $c_s^2 = 1/3$ bag model, conservation of $T^{z0} = -k_2$ and $T^{zz} = k_1$ eliminates the fluid profile algebraically via the subsonic branch $v(\phi, y) = (2B - \sqrt{4B^2 - 3})/3$, $B = (k_1 + V_0(\phi) - y)/k_2$, reducing the coupled scalar-fluid wall system identically to a first-order autonomous boundary-value problem for $y(\phi) = \frac{1}{2}(\phi')^2$ on $[0, \phi_b]$. In the strong-supercooling regime $\chi \equiv \delta a\,T_0^4 / \Delta V_0 = (T_0/T_c)^4 = \frac{\delta a/a_0}{3\alpha_N}(T_0/T_n)^4 \ll 1$ (e.g., $\chi = 7.8803\times 10^{-3}$ at $v_w=0.24, \alpha_N=0.34$), global reheating changes the integrated thermal driving force by less than $0.8\%$, yet shock confinement reduces the lab-frame wall speed by up to $5\times$ by switching the hydrodynamic boundary condition from *fluid at rest behind the expanding wall* ($\xi_w = v_-^{\rm exp}$) to *fluid at rest ahead of the shrinking droplet wall* ($|\xi_d| = v_+^{\rm drop} \approx v_+^{\rm exp} = (\xi_w - v_{\rm wall})/(1 - \xi_w v_{\rm wall})$).
   - **Theorem 2 (Palm-Slivnyak Shock-Overlap Distribution and Nucleation-History Invariance):** For any $d$-dimensional homogeneous space-time Poisson nucleation process with arbitrary rate $\Gamma(t)$ (including simultaneous nucleation $n_b\delta(t)$ and exponential nucleation $\Gamma_* e^{\beta t}$), the ballistic shock-cone and bubble-cone intensities satisfy $I_{\rm sh}(t) = q_d^{-1} I_b(t)$ identically with $q_d \equiv (\xi_w/\xi_{\rm sh})^d$. By the Palm-Slivnyak theorem, the number $N_{\rm sh}$ of neighboring shocks sweeping a point before bubble-wall arrival follows the exact geometric distribution $P(N_{\rm sh} = k) = q_d(1 - q_d)^k$, $\mathbb{E}[N_{\rm sh}] = q_d^{-1} - 1$, with unshocked conversion fraction $f_{\rm unsh} = q_d$ independent of $\Gamma(t)$. Under mean-field thermal nucleation shutoff inside shocked plasma ($\Gamma_{\rm eff}(t) = \Gamma(t) e^{-I_{\rm sh}(t)}$), $f_{\rm unsh} = q_3$ remains invariant while exponential-nucleation bubble spacing shifts universally by $R_*^{\rm eff}/R_*^{(0)} = C_{\rm Volterra}^{-1/3}(\xi_{\rm sh}/\xi_w) = 0.95979\,(\xi_{\rm sh}/\xi_w)$, where $C_{\rm Volterra} = 1.131017$.
   - **Theorem 3 (Relativistic Rankine-Hugoniot Head-On Shell-Collision Dissipation):** In a symmetric head-on collision of two planar $c_s^2 = 1/3$ radiation shells moving at lab speed $v$, Taub's adiabat $u_1 u_2 = 1/3$ yields the reflected shock speed $v_{\rm rsh} = (\sqrt{v^2 + 3} - v)/3$ and the closed-form available acoustic energy retention fraction
     $$\eta_{\rm ret}(v) = \frac{(4\gamma^2 - 1) - 3(\gamma S_{\rm out}/S_{\rm in})^{4/3}}{(4\gamma^2 - 1) - 3\gamma^{4/3}} = 1 - \frac{2\sqrt{3}}{9}\,v + \mathcal{O}(v^2).$$
2. **Heuristic Closure Model for $(S_K, f_\perp, \Sigma, \Sigma_\infty)$ Benchmarked Against Published 3D Data:**
   Combining Theorems 1–3 with three explicit phenomenological closure ansätze—not derived from the 3D PDEs—yields a zero-fitted-parameter heuristic model:
   $$S_K = \left[q_d + (1 - q_d)\,\frac{\kappa_d(\xi_d, \alpha_N)}{\kappa_v(\xi_w, \alpha_N)}\right] \eta_{\rm ret}(v_{\rm wall}), \qquad S_\parallel \equiv 1 - f_\perp = \left(1 + \frac{c_d (1 - q_d)^2 A_w^2}{S_K}\right)^{-1},$$
   with Atwood contrast $A_w = (w_+ - w_-)/(w_+ + w_-)$ and geometric projection ansatz $c_d = (d-1)/(2d)$ ($c_3 = 1/3$, $c_2 = 1/4$; setting $\kappa_d/\kappa_v = 1$ when no subsonic droplet exists).
   - **Finite-time interval (benchmarked against all 23 deflagrations of Cutting et al. 2020 Table I, spanning 2.64 decades / $435\times$ range in $\Sigma$):** $\Sigma(t_{\rm fin}) = S_K^2 S_\parallel^2 S_{\rm dec}(x; \zeta)$ with $S_{\rm dec}(x; \zeta) = [1 - (1 + x)^{1 - 2\zeta}]/[(2\zeta - 1)x]$, $x = (t_{\rm eval} - t_{\rm on})/t_{\rm sh}$, $t_{\rm on} = R_{\rm cell}/\xi_{\rm sh}$, $t_{\rm sh} = R_*/\bar U_{\parallel,\max}$. With zero fitted parameters and no 3D input, the closure gives RMS error **`0.170 dex` (factor `1.48`, max `2.09x`)** using the causal acoustic index $\zeta = 10/7$ and **`0.140 dex` (factor `1.38`, max `2.52x`)** using Correia et al.'s deflagration index $\zeta = 0.86$, compared with `0.898 dex` (max `521.74x`) for the isolated-bubble baseline and `0.282 dex` (max `4.23x`) for the empirical 3D $(\bar U_{\rm f,max}/\bar U_{\rm f,exp})^4$ scaling. At $(v_w=0.24, \alpha_N=0.34)$, it gives $S_K = 0.110$ (3D: $0.11$), $f_\perp = 0.591$ (3D: $0.659$), and $\Sigma = 0.00131$ / $0.00155$ (3D: $0.00192$).
   - **Asymptotic shock-decay-limited regime ($H_n t_{\rm sh} \ll 1$, benchmarked against Correia et al. 2025 $4096^3$):** Because suppressing $\bar U_{\parallel,\max}$ lengthens $t_{\rm sh} = R_*/\bar U_{\parallel,\max}$, the closure yields $\Sigma_\infty = (K_{\parallel,\max}^2/\bar U_{\parallel,\max}) / (K_{\rm exp}^2/\bar U_{\rm f,exp}) \approx (S_K S_\parallel)^{3/2}$. At $(v_w=0.44, \alpha_N=0.50)$, it gives $\bar U_\parallel = 0.1993$ (pub: $0.21$), $\bar U_\perp = 0.0984$ (pub: $0.09$), $|\xi_d| = 0.0632$ (pub: $0.068$), $t_{\rm sh}/R_* = 5.02$ (pub: $4.84$), $\Sigma_\infty = 0.1619$, and $\Omega_{\rm gw,0}/(H_n R_*)^2 = 1.11\times 10^{-8}$ (pub: $(1.3 \pm 0.2)\times 10^{-8}$).
3. **Scope and Limitations Found in Converged 1D Wigner-Seitz and 2D Multi-Bubble PDE Tests:**
   - **1D spherical Wigner-Seitz (WS) PDEs do *not* reproduce the 3D kinetic deficit and do *not* overturn Cutting et al. (2022):** At the 3D simulations' matched bubble separation $R_* = 480\,T_c^{-1}$ ($v_w = 0.24$, $\alpha_N = 0.05, 0.16, 0.34$), grid-converged 1D WS runs give $K_{\rm WS}/K_{\rm exp}(\infty) = 0.3935, 0.1542, 0.0495$—and even normalized by finite-radius isolated-bubble kinetic energy $K_b(R_*/2 = 240)$ ($K_b(240)/K_{\rm exp}(\infty) = 0.8461, 0.8112, 0.7009$), they give $K_{\rm WS}/K_b(R_*/2) = 0.465, 0.190, 0.071$, systematically **$1.6\text{--}2.4\times$ below** Cutting et al. (2022) Table IV's 3D ratios (`0.91, 0.46, 0.11`). Moreover, at $(0.24, 0.34)$, $K_{\rm WS}/K_{\rm exp}$ grows monotonically with cell size ($0.0495 \to 0.0653 \to 0.1002 \to 0.1418$ across $R_* = 480 \to 3840$) due to physical finite-$l_w/R_*$ curvature retardation near $\alpha_{\max}(v_w)$, while at $\alpha_N = 0.05, 0.16$ it converges to $0.4062, 0.1190$—still $2.2\text{--}3.9\times$ below 3D because $4\pi$-coherent spherical shock reflection arrests the entire bubble wall simultaneously.
   - **Grid-converged equal-$R_*$, equal-$l_w$ EOS and friction tests in 1D WS:** Eliminating the thin-wall thickness confound ($l_w = 5.217 \to 2.873$) present in Bhusal et al.'s `sm_like` potential (which produced an apparent $+106.5\%$ shift at coarse $\Delta r=1.0$ and $+77.5\%$ in $K_{\rm tr}$ at $\Delta r=0.50$ at equal $R_*=480$) via Cutting et al. (2022) Appendix B's fixed-$(M^2, l_w)$ scaling (`sm_fixed_lw`, exact $10\times$ larger $\delta a/a_0 = 5.9627\times 10^{-2}$ at identical $l_w = 5.217$) shows that at equal $R_*$ and converged resolution, the pure EOS shift in $K_{\rm WS}/K_{\rm exp}$ is within $\pm 4.5\%$ at strong supercooling ($\chi \ll 1$: $(0.24, 0.34)$ and $(0.44, 0.50)$ across $R_* = 480\text{--}1920$) and $-16.6\%$ ($R_*=480$) to $-25.2\%$ ($R_*=1920$) at moderate $\alpha_N = 0.05$ ($\chi = 0.444$). Under field-dependent friction $\eta_{\rm loc} = \tilde\eta \phi^2/T$, severe slowdown persists ($v_{w,\rm WS} = 0.1479, 0.0460$ vs ODE $0.1398, 0.0431$ at $\alpha_N = 0.16, 0.34$), with $< 2\%$ grid convergence at $\alpha_N = 0.16$, strong time-step sensitivity at $\alpha_N = 0.34$, and small-$T$ stiffness ($T_{\min} = 0.0145\,T_c, \eta_{\max} = 1268.5$) at $(0.44, 0.50)$.
   - **2D periodic multi-bubble PDEs ($N_b = 4$, $96^2$ and $128^2$) do *not* quantitatively verify the $d = 2$ closure:** While they qualitatively display strong kinetic suppression, majority-vortical flow at $(0.24, 0.34)$, and approximate nucleation-history insensitivity (simultaneous vs exponential $K_{\max}$ differ by $5.1\%$ at $(0.24, 0.34)$ and $1.7\%$ at $(0.44, 0.50)$), they disagree quantitatively with the $d = 2$ heuristic closure by factors of $1.6\text{--}4\times$ at both $96^2$ and $128^2$ (e.g., $K_{\rm sim}/K_{\rm exp}^{\rm 2D} = 0.209$ at $96^2$ and $0.193$ at $128^2$ vs $S_K^{\rm 2D} = 0.425$ at $(0.44, 0.50)$; $f_\perp = 0.570 \to 0.616$ vs $0.281$ at $(0.24, 0.34)$; $f_\perp = 0.088 \to 0.108$ vs $0.028$ at $(0.24, 0.16)$), confirming that the closure is a phenomenological approximation rather than a $d$-dimensional derivation.

## Claim

partial result

## Which open part

The problem asks, for a specified equation of state, bubble nucleation history, and wall-friction law, to derive a predictive model for the acoustic gravitational-wave suppression factor $\Sigma$ from nonlinear fluid and wall dynamics and test it against simulations that resolve shocks and droplets.

We contribute a **partial result** toward the macroscopic bridge explicitly left open by Cutting et al. (2020), Cutting et al. (2022) Sec. V, Correia et al. (2025) Sec. V.B & Sec. VI, and Bhusal et al. (2026) Sec. 6.2 & Sec. 7:
- Three proved analytical sub-results for the constituent mechanisms: planar autonomous wall-frame reduction and boundary-condition switching (Theorem 1), ballistic Palm-Slivnyak shock-overlap statistics and nucleation-history invariance (Theorem 2), and planar relativistic Rankine-Hugoniot head-on shell-collision dissipation (Theorem 3);
- A zero-fitted-parameter heuristic closure model connecting isolated-bubble and shrinking-droplet hydrodynamics to $(S_K, f_\perp, \Sigma(t_{\rm fin}), \Sigma_\infty)$, benchmarked quantitatively against all 23 deflagrations (and 17 control detonations) of Cutting et al. (2020), Table IV of Cutting et al. (2022), and the $4096^3$ strong deflagration of Correia et al. (2025);
- Grid- and cell-size-audited 1D spherical Wigner-Seitz PDE tests isolating the clean equal-$R_*$, equal-$l_w$ dependence on $\delta a/a_0$ and $\eta_{\rm loc} = \tilde\eta \phi^2/T$, plus 2D multi-bubble diagnostics characterizing where the heuristic closure succeeds qualitatively and fails quantitatively.

**What remains open (justifying `partial result` rather than `full solution`):**
1. **No first-principles derivation of $\Sigma$:** Assembling $(S_K, f_\perp, S_{\rm dec}, \Sigma_\infty)$ from Theorems 1–3 relies on three unproved heuristic closures (two-stage linear kinetic mixing, Atwood-number baroclinic vorticity scaling with geometric coefficient $c_d$, and power-law acoustic decay averaging), not a derivation from the 3D coupled scalar-fluid PDEs.
2. **Quantitative failure of the $d = 2$ heuristic closure in 2D multi-bubble PDEs:** At both $96^2$ and $128^2$, 2D periodic simulations disagree with $S_K^{\rm 2D}$ and $f_\perp^{\rm 2D}$ by factors of $1.6\text{--}4\times$ (and show substantial $N_b=4$ realization variance in $f_\perp$), demonstrating that the heuristic formulas are not universally accurate across spatial dimensions or small-$N_b$ geometries.
3. **Failure of 1D spherical Wigner-Seitz geometry as a 3D surrogate:** Reflective 1D spherical cells systematically underpredict 3D kinetic efficiency at matched $R_* = 480\,T_c^{-1}$ ($K_{\rm WS}/K_b(R_*/2) = 0.465, 0.190, 0.071$ vs 3D $0.91, 0.46, 0.11$) and exhibit slow $R_*/l_w$ convergence near $\alpha_{\max}(v_w)$; quantitative validation of EOS and friction-law predictions in multi-bubble dynamics still requires 3D lattice simulations.
4. **Weak-deflagration vorticity, GW spectrum, anomalous decay index, and non-bag EOS:** The baroclinic closure underpredicts $f_\perp$ in weak slow deflagrations ($v_w = 0.24, \alpha_N \le 0.11$), where wall-merger cusps contribute; the model does not predict the frequency-resolved GW spectrum $\mathcal{P}_{\rm gw}(k,t)$, does not derive Correia et al.'s anomalous deflagration decay index $\zeta = 0.86 \pm 0.04$, and assumes a bag EOS ($c_s^2 = 1/3$ in both phases) without Boltzmann wall friction.

## Derivation

### 1. Coupled Field-Fluid System and Bag-Model Equation of State

Following Cutting et al. (2020), Cutting et al. (2022), Correia et al. (2025), and Bhusal et al. (2026), we consider the coupled relativistic scalar-fluid energy-momentum tensor $T^{\mu\nu} = T^{\mu\nu}_\phi + T^{\mu\nu}_{\rm f}$ with local dissipative coupling
$$\partial_\mu T^{\mu\nu}_\phi = -\partial_\mu T^{\mu\nu}_{\rm f} = \eta_{\rm loc}(\phi, T)\, u^\mu \partial_\mu \phi\,\partial^\nu \phi,$$
where $u^\mu = \gamma(1, \mathbf{v})$ is the fluid four-velocity and the bag-model equation of state has speed of sound $c_s^2 = 1/3$ in both phases:
$$\epsilon(\phi, T) = 3 a(\phi) T^4 + V_0(\phi), \qquad p(\phi, T) = a(\phi) T^4 - V_0(\phi), \qquad w = \epsilon + p = 4 a(\phi) T^4,$$
with zero-temperature potential $V_0(\phi) = \frac{1}{2}M^2\phi^2 - \frac{1}{3}\mu\phi^3 + \frac{1}{4}\lambda\phi^4 + \Delta V_0$ normalized to $V_0(\phi_b) = 0$ at $\phi_b = (\mu + \sqrt{\mu^2 - 4 M^2\lambda})/(2\lambda)$, and interpolated relativistic degrees of freedom
$$a(\phi) = a_0 - \delta a\left[3\left(\frac{\phi}{\phi_b}\right)^2 - 2\left(\frac{\phi}{\phi_b}\right)^3\right], \qquad a_0 = \frac{\pi^2}{90}g_*, \qquad \delta a = \frac{\Delta V_0}{T_c^4}.$$
At nucleation temperature $T_n$, $\alpha_N \equiv \Delta V_0 / (3 a_0 T_n^4) = \frac{1}{3}(\delta a / a_0)(T_c/T_n)^4$. We study three parameter sets (all with $g_* = 106.75$):
1. **Cutting/Correia benchmark (`cutting`):** $M^2/T_c^2 = 0.0427, \mu/T_c = 0.168, \lambda = 0.0732 \Rightarrow \delta a/a_0 = 5.9627\times 10^{-3}$, thin-wall thickness $l_w(T_c) \equiv 2/\sqrt{V''(\phi_b, T_c)} = 5.217\,T_c^{-1}$.
2. **Fixed-$l_w$ $10\times$-$\delta a$ model (`sm_fixed_lw`, following Cutting et al. 2022 Appendix B):** Rescaling $\mu \to \mu/\sqrt{10}, \lambda \to \lambda/10$ at fixed $M^2/T_c^2 = 0.0427$ yields $\phi_b \to \sqrt{10}\phi_b$, $\Delta V_0 \to 10\Delta V_0$, **exact** $10\times$ larger $\delta a/a_0 = 5.9627\times 10^{-2}$, and **identical** thin-wall thickness $l_w(T_c) = 5.217\,T_c^{-1}$ (matching `cutting` to machine precision, $< 10^{-12}$), eliminating finite-$l_w/R_*$ confounds when comparing EOS shifts at equal $R_*$.
3. **Bhusal et al. (2026) Sec. 3.2 SM-like set (`sm_like`):** $M^2/T_c^2 = 0.1662, \mu/T_c = 0.312, \lambda = 0.0732 \Rightarrow \delta a/a_0 = 5.9978\times 10^{-2}$, which also shrinks $l_w(T_c)$ nearly in half to $2.873\,T_c^{-1}$ (a $1.82\times$ increase in $R_*/l_w$ at fixed $R_*$).

In $d \in \{2, 3\}$ spatial dimensions, self-similar spherical/cylindrical ideal hydrodynamics ($\xi = r/t$, $\mu(\xi, v) = (\xi - v)/(1 - \xi v)$) obeys
$$\frac{d\xi}{ds} = -\xi\big[(\xi - v)^2 - c_s^2(1 - \xi v)^2\big], \qquad \frac{dv}{ds} = -(d - 1) v c_s^2(1 - v^2)(1 - \xi v), \qquad \frac{d\ln w}{ds} = \frac{4\mu(\xi, v)}{1 - v^2}\frac{dv}{ds}.$$
For an isolated expanding deflagration ($\xi_w < c_s$), $v_-^{\rm exp} = \xi_w$, $v_+^{\rm exp} = (\xi_w - v_{\rm wall})/(1 - \xi_w v_{\rm wall})$, and the shock front at $\xi_{\rm sh} > c_s$ satisfies $\mu(\xi_{\rm sh}, v_{\rm sh})\xi_{\rm sh} = c_s^2$. The isolated-bubble kinetic efficiency and kinetic energy fraction in $d$ dimensions are
$$\kappa_v(\xi_w, \alpha_N) = \frac{4 d}{3\alpha_N \xi_w^d}\int_{\xi_w}^{\xi_{\rm sh}} \frac{w(\xi)}{w_n}\gamma^2 v^2 \xi^{d-1}\,d\xi, \qquad K_{\rm exp} = \frac{\kappa_v \alpha_N}{1 + \alpha_N}.$$

### 2. Theorem 1: Planar Autonomous Wall-Frame Reduction and Boundary-Condition Switching (Proved)

**Statement.** For a planar stationary wall in the wall rest frame ($z$ normal to the wall; fluid entering from $z \to +\infty$ in the symmetric phase $\phi = 0$ with speed $v_+$ and enthalpy $w_+$, exiting to $z \to -\infty$ in the broken phase $\phi = \phi_b$ with $(v_-, w_-)$), energy-momentum conservation $\partial_z T^{z0} = 0$, $\partial_z T^{zz} = 0$ yields two exact first integrals:
$$k_2 \equiv w \gamma^2 v = w_+ \gamma_+^2 v_+ = w_- \gamma_-^2 v_-, \qquad k_1 \equiv w \gamma^2 v^2 + \frac{w}{4} - V_0(\phi) + \frac{1}{2}(\phi')^2 = w_+ \gamma_+^2 v_+^2 + \frac{w_+}{4} - \Delta V_0.$$
Defining $y(\phi) \equiv \frac{1}{2}(\phi')^2 \ge 0$ and $B(\phi, y) \equiv (k_1 + V_0(\phi) - y)/k_2$, the identity $w\gamma^2 v^2 + w/4 = k_2[v + (1 - v^2)/(4v)]$ produces $3v^2 - 4 B v + 1 = 0$. On the subsonic deflagration branch ($v < c_s$, requiring $B > \sqrt{3}/2$), the fluid velocity and temperature are determined algebraically by $(\phi, y)$:
$$v(\phi, y) = \frac{2B - \sqrt{4B^2 - 3}}{3}, \qquad w(\phi, y) = k_2\frac{1 - v^2}{v}, \qquad T^4(\phi, y) = \frac{w(\phi, y)}{4 a(\phi)}.$$
Substituting into the stationary scalar equation $\phi'' - V_0'(\phi) + a'(\phi) T^4 = -\eta_{\rm loc}(\phi, T)\gamma v \phi'$ (with $\phi' = -\sqrt{2y} < 0$) and using $\phi'' = dy/d\phi$ reduces the coupled second-order wall system **identically** to the first-order autonomous boundary-value problem on $[0, \phi_b]$:
$$\frac{dy}{d\phi} = V_0'(\phi) - a'(\phi) T^4(\phi, y) + \eta_{\rm loc}(\phi, T)\,\gamma v\sqrt{2y}, \qquad y(0) = y(\phi_b) = 0.$$

**Corollary (Boundary-Condition Switching Mechanism of Wall Slowdown).** Integrating over $\phi \in [0, \phi_b]$ with $y(0) = y(\phi_b) = 0$ and $V_0(0) - V_0(\phi_b) = \Delta V_0$ gives the integrated pressure balance (cf. Bhusal et al. 2026 Sec. 5.3):
$$\Delta V_0 - \delta a\,T_*^4 = \int_0^{\phi_b} \eta_{\rm loc}(\phi, T)\,\gamma v\,\sqrt{2y}\,d\phi,$$
where $T_* \in [\min T, \max T]$ by the mean-value theorem. Defining the reheating parameter $\chi \equiv \delta a\,T_0^4 / \Delta V_0 = (T_0/T_c)^4 = \frac{\delta a/a_0}{3\alpha_N}(1+\alpha_N)/(1-\delta a/a_0)$ using the globally reheated broken-phase enthalpy $w_0 = w_n(1 + \alpha_N)$ (Bhusal et al. 2026 Sec. 6.1):
- When $\chi \ll 1$ (e.g., Cutting at $v_w=0.24, \alpha_N=0.34$: $T_n/T_c = 0.2765, T_0/T_c = 0.2979, \chi = 7.8803\times 10^{-3}$; `sm_fixed_lw` at $\alpha_N=0.34$: $\chi = 0.0833$), global reheating alters the left-hand driving force by only $\mathcal{O}(\chi)$, so constant-$\eta$ wall balance keeps the incoming wall-frame speed nearly unchanged: $v_+^{\rm drop} \approx v_+^{\rm exp}$.
- Nevertheless, shock confinement switches the hydrodynamic boundary condition from *fluid at rest behind the expanding wall* ($\xi_w = v_-^{\rm exp}$, with $v_+^{\rm exp} = (\xi_w - v_{\rm wall})/(1 - \xi_w v_{\rm wall}) \ll \xi_w$) to *fluid at rest inside the shrinking droplet ahead of the wall* ($|\xi_d| = v_+^{\rm drop} \approx v_+^{\rm exp}$), collapsing the lab-frame wall speed by $|\xi_d|/\xi_w \approx v_+^{\rm exp}/\xi_w$ (e.g., $0.170$ vs $0.154$ at $v_w=0.24, \alpha_N=0.34$). Because exterior enthalpy rises to $w_0 = (1+\alpha_N)w_n$, the enthalpy jump $r^{\rm drop} = w_+^{\rm drop}/w_-^{\rm drop}$ drops toward unity, suppressing the self-similar instantaneous droplet kinetic efficiency
$$\kappa_d(\xi_d, \alpha_N) = \frac{4 d}{3\alpha_N |\xi_d|^d}\int_{|\xi_d|}^{c_s}\frac{w(\xi)}{w_n}\gamma^2 v^2 \xi^{d-1}\,d\xi \ll \kappa_v(\xi_w, \alpha_N).$$
- Conversely, when $\chi \sim \mathcal{O}(1)$ (e.g., `sm_fixed_lw` at $\alpha_N = 0.05$, $\chi = 0.444$), the thermal back-pressure $\delta a\,T_*^4$ directly reduces the driving force, predicting a genuine $\mathcal{O}(20\text{--}30\%)$ EOS enhancement of kinetic suppression.

### 3. Theorem 2: Palm-Slivnyak Shock-Overlap Distribution and Nucleation-History Invariance (Proved)

**Statement.** Consider bubbles nucleating in $\mathbb{R}^d$ as a spatially homogeneous Poisson point process with arbitrary time-dependent rate $\Gamma(t) \ge 0$ (including simultaneous $\Gamma(t) = n_b\delta(t)$ and exponential $\Gamma(t) = \Gamma_* e^{\beta t}$). In the ballistic pre-collision approximation, each bubble nucleated at $(\mathbf{x}_i, t_i)$ carries a spherical wall of radius $\xi_w(t - t_i)$ and a precursor shock of radius $\xi_{\rm sh}(t - t_i)$ ($\xi_{\rm sh} > \xi_w$). The expected numbers of covering walls and shocks at a fixed point $\mathbf{x}$ by time $t$ are
$$I_b(t) = \omega_d \xi_w^d \int_{-\infty}^t \Gamma(t')(t - t')^d\,dt', \qquad I_{\rm sh}(t) = \omega_d \xi_{\rm sh}^d \int_{-\infty}^t \Gamma(t')(t - t')^d\,dt' = q_d^{-1} I_b(t),$$
where $\omega_d = \pi^{d/2}/\Gamma(d/2 + 1)$ and $q_d \equiv (\xi_w/\xi_{\rm sh})^d$. Let $T_{\rm arr}$ be the first bubble-wall arrival time at $\mathbf{x}$. Then $P(T_{\rm arr} > t) = e^{-I_b(t)}$, so $U \equiv I_b(T_{\rm arr}) \sim \mathrm{Exp}(1)$. Conditioned on $T_{\rm arr} = t$, the Palm-Slivnyak theorem states that remaining nucleation sites form an independent Poisson process outside the bubble past cone $\{|\mathbf{x}'-\mathbf{x}| \le \xi_w(t-t')\}$; sites whose shocks reached $\mathbf{x}$ before $t$ have Poisson intensity $I_{\rm sh}(t) - I_b(t) = (q_d^{-1} - 1)U$. Integrating over $U \sim \mathrm{Exp}(1)$ gives the exact marginal distribution of the number $N_{\rm sh}$ of neighboring shocks sweeping $\mathbf{x}$ before wall arrival:
$$P(N_{\rm sh} = k) = \int_0^\infty e^{-u}\,\frac{[(q_d^{-1}-1)u]^k}{k!}\,e^{-(q_d^{-1}-1)u}\,du = q_d(1 - q_d)^k \qquad (k = 0, 1, 2, \dots).$$
Hence the unshocked conversion fraction $f_{\rm unsh} \equiv P(N_{\rm sh} = 0) = q_d$ and mean shock multiplicity $\mathbb{E}[N_{\rm sh}] = q_d^{-1} - 1$ are **strictly independent of $\Gamma(t)$** in the ballistic Poisson limit.

**Extension to Mean-Field Thermal Nucleation Shutoff.** If shock heating suppresses nucleation inside shocked regions so that $\Gamma_{\rm eff}(t) = \Gamma(t)e^{-I_{\rm sh}(t)}$, then $I_b(t) = q_d I_{\rm sh}(t)$ still holds identically, preserving $f_{\rm unsh} = \int_{-\infty}^\infty e^{-I_{\rm sh}}(dI_b/dt)\,dt = q_d$. For exponential nucleation $\Gamma(t) = \Gamma_* e^{\beta t}$ in $d = 3$, substituting $s = \beta t + \ln(8\pi \Gamma_* \xi_{\rm sh}^3 / \beta^4)$ reduces $I_{\rm sh}(t) = J(s)$ to the parameter-free Volterra equation
$$J(s) = \int_{-\infty}^s \frac{(s - u)^3}{6}\,e^{u - J(u)}\,du, \qquad C_{\rm Volterra} \equiv \int_{-\infty}^\infty e^{s - J(s)}\,ds = 1.131017.$$
Relative to the uninhibited Avrami baseline $n_{b,0} = \beta^3/(8\pi\xi_w^3)$, $R_*^{(0)} = (8\pi)^{1/3}\xi_w/\beta$, total bubble density is suppressed by $n_{b,\rm supp}/n_{b,0} = C_{\rm Volterra}\,q_3$, shifting the mean bubble spacing universally to $R_*^{\rm eff}/R_*^{(0)} = C_{\rm Volterra}^{-1/3}(\xi_{\rm sh}/\xi_w) = 0.95979\,(\xi_{\rm sh}/\xi_w)$.

### 4. Theorem 3: Relativistic Rankine-Hugoniot Head-On Shell-Collision Dissipation (Proved)

**Statement.** Consider two identical planar $c_s^2 = 1/3$ radiation shells colliding symmetrically head-on at lab velocities $\pm v$ ($\gamma = (1 - v^2)^{-1/2}$), rest pressure $p_1$, lab energy density $e_1 = (4\gamma^2 - 1)p_1$, and lab entropy density $S_1 = \gamma s_1 \propto \gamma p_1^{3/4}$. Upon collision at $x = 0$, symmetric reflected shocks propagate outward at lab speed $\pm v_{\rm rsh}$, bringing the fluid behind them to rest ($v_2 = 0$, pressure $p_2$, energy density $e_2 = 3p_2$).

In the shock rest frame, $u_2 = v_{\rm rsh}$ and $u_1 = (v + v_{\rm rsh})/(1 + v v_{\rm rsh})$. Taub's adiabat for $c_s^2 = 1/3$ reduces to $u_1 u_2 = 1/3$, giving the exact reflected shock speed
$$v_{\rm rsh} = \frac{\sqrt{v^2 + 3} - v}{3}.$$
Conservation of shock-frame fluxes gives the pressure jump, while slab compression $L_2/L_1 = v_{\rm rsh}/(v_{\rm rsh} + v) = \gamma(\gamma_2 u_2)/(\gamma_1 u_1)$ yields the entropy amplification per conserved fluid element:
$$\frac{p_2}{p_1} = \frac{\gamma_1^2 u_1}{\gamma_2^2 u_2} = \frac{(4\gamma^2 - 1)v_{\rm rsh} + 4\gamma^2 v}{3 v_{\rm rsh}}, \qquad \frac{S_{\rm out}}{S_{\rm in}} = \left(\frac{p_2}{p_1}\right)^{3/4}\frac{\gamma_2 u_2}{\gamma_1 u_1} \ge 1.$$
At fixed comoving volume and conserved energy $e_1$, the equilibrium thermal energy at entropy $S$ is $e_{\rm eq}(S) = 3p_1(S/s_1)^{4/3}$, so the available acoustic energy before and after collision is $E_{\rm av}^{\rm in} = p_1[(4\gamma^2 - 1) - 3\gamma^{4/3}]$ and $E_{\rm av}^{\rm out} = p_1[(4\gamma^2 - 1) - 3(\gamma S_{\rm out}/S_{\rm in})^{4/3}]$, giving the closed-form single-collision acoustic retention factor
$$\eta_{\rm ret}(v) = \frac{(4\gamma^2 - 1) - 3(\gamma S_{\rm out}/S_{\rm in})^{4/3}}{(4\gamma^2 - 1) - 3\gamma^{4/3}} = 1 - \frac{2\sqrt{3}}{9}\,v + \mathcal{O}(v^2), \qquad \frac{2\sqrt{3}}{9} \approx 0.384900.$$

### 5. Heuristic Hydro-Thermodynamic Closure Model for $S_K$, $f_\perp$, and $\Sigma$ (Unproved Phenomenological Ansätze)

Unlike Theorems 1–3, bridging from single-wall/single-collision ingredients to the macroscopic multi-bubble kinetic energy, vorticity, and GW suppression factor requires **three unproved phenomenological closure ansätze**. We state each explicitly as a heuristic model (with zero fitted parameters) to be judged by empirical comparison against 3D data and tested diagnostically in 2D:

1. **Closure Ansatz 1 (Two-Stage Kinetic Budget $S_K$):** Motivated by Theorem 2's ballistic partition $q_d = (\xi_w/\xi_{\rm sh})^d$, we model the peak multi-bubble kinetic energy fraction relative to the isolated-bubble expectation as a linear combination of unshocked conversion (efficiency $\kappa_v$) and shocked/droplet conversion (efficiency $\kappa_d$ from Theorem 1 + the $d$-dimensional shrinking droplet ODE; setting $\kappa_d/\kappa_v = 1$ when no subsonic droplet solution exists), attenuated by a single head-on shell collision at peak wall velocity $v_{\rm wall}$ (Theorem 3):
   $$S_K \equiv \frac{K_{\max}}{K_{\rm exp}} \approx \left[q_d + (1 - q_d)\,\frac{\kappa_d(\xi_d, \alpha_N)}{\kappa_v(\xi_w, \alpha_N)}\right]\eta_{\rm ret}(v_{\rm wall}).$$
   *(For weak detonations, $q_d = 1$ and $S_K = \eta_{\rm ret}(v_{\rm wall})$.)*
   *Approximations omitted by Ansatz 1:* Ballistic $q_d$ neglects wall deceleration during overlap, assumes instantaneous switching from $\kappa_v$ to $\kappa_d$, and approximates multi-shock oblique collisions by a single planar head-on factor $\eta_{\rm ret}(v_{\rm wall})$.
2. **Closure Ansatz 2 (Baroclinic Vorticity Partition $S_\parallel = 1 - f_\perp$):** Oblique crossings of neighboring shocks across bubble walls generate baroclinic vorticity $\partial_t\boldsymbol{\omega} \sim (\nabla w \times \nabla p)/w^2$ scaling with the wall enthalpy Atwood contrast $A_w \equiv (w_+ - w_-)/(w_+ + w_-) = (r - 1)/(r + 1)$ and the shocked fraction $(1 - q_d)$. Estimating the orientation-averaged shear projection by $c_d = (d - 1)/(2d)$ ($c_3 = 1/3$ in $d = 3$, $c_2 = 1/4$ in $d = 2$) relative to the surviving kinetic budget $S_K$, we adopt the phenomenological partition
   $$R_\perp \equiv \frac{\bar U_\perp^2}{\bar U_\parallel^2} \approx \frac{c_d(1 - q_d)^2 A_w^2}{S_K}, \qquad f_\perp = \frac{R_\perp}{1 + R_\perp}, \qquad S_\parallel = 1 - f_\perp = \frac{1}{1 + R_\perp}.$$
   *Known limitations:* $c_d = (d - 1)/(2d)$ is an $\mathcal{O}(1)$ geometric estimate, not a theorem; we test $\pm 50\%$ variation in $c_3$ below. It neglects non-baroclinic vortex rings shed at wall-merger cusps (underpredicting $f_\perp$ at small $\alpha_N$ in 3D) and does not account for 2D enstrophy conservation / inverse cascade (which amplifies $f_\perp$ in 2D multi-bubble runs, Part 4 of Verification).
3. **Closure Ansatz 3 (Compressional GW Sourcing and Shock-Decay Averaging $S_{\rm dec}, \Sigma_\infty$):** Using Correia et al. (2025) Sec. V.B's finding that resonant GW emission is dominated by the compressional convolution $C_\Delta[U_\parallel, U_\parallel] \propto K_\parallel^2$ with $K_\parallel = K_{\rm exp} S_K S_\parallel$ and $\bar U_{\parallel,\max} = \sqrt{\frac{3}{4}K_\parallel/(1 - K_\parallel)}$:
   - **Finite-time interval (Cutting et al. 2020):** Assuming GW sourcing turns on at shock collision $t_{\rm on} = R_{\rm cell}/\xi_{\rm sh}$ ($R_{\rm cell} = (3/4\pi)^{1/3}R_*$) and $K_\parallel(t) = K_{\parallel,\max}[1 + (t - t_{\rm on})/t_{\rm sh}]^{-\zeta}$ on the shock timescale $t_{\rm sh} = R_*/\bar U_{\parallel,\max}$, averaging $K_\parallel(t)^2$ over $[t_{\rm on}, t_{\rm eval}]$ ($t_{\rm eval} = t_{\rm fin} - R_*$, midpoint of Cutting et al.'s final $\Delta t = 2 R_*$ window) gives
     $$S_{\rm dec}(x; \zeta) = \frac{1 - (1 + x)^{1 - 2\zeta}}{(2\zeta - 1)x}, \qquad x = \frac{t_{\rm eval} - t_{\rm on}}{t_{\rm sh}}, \qquad \Sigma(t_{\rm fin}) = S_K^2\,S_\parallel^2\,S_{\rm dec}(x; \zeta).$$
     We report results for both the theoretical causal acoustic-turbulence index $\zeta = 10/7$ and Correia et al.'s measured deflagration index $\zeta = 0.86$ (and test $t_{\rm on} = R_{\rm cell}/\xi_w$ for sensitivity).
   - **Asymptotic shock-decay-limited regime ($H_n t_{\rm sh} \ll 1$, Correia et al. 2025):** From Correia et al. Eq. (76) and Table IX, $\Omega_{\rm gw}^\infty = (H_n t_{\rm sh})(H_n R_*) K_{\parallel,\max}^2\cdot 3\tilde\Omega_{\rm gw}^\infty$ with $t_{\rm sh} = R_*/\bar U_{\parallel,\max}$ and $\tilde\Omega_{\rm gw}^\infty \simeq 0.017$, yielding
     $$\Sigma_\infty \equiv \frac{\Omega_{\rm gw}^\infty}{\Omega_{\rm gw,exp}^\infty} = \frac{K_{\parallel,\max}^2/\bar U_{\parallel,\max}}{K_{\rm exp}^2/\bar U_{\rm f,exp}} \approx (S_K S_\parallel)^{3/2}.$$

## Verification

All analytical theorems, 3D published-benchmark comparisons, 35 conservative 1D spherical Wigner-Seitz PDE runs, 4 isolated 1D expanding-bubble runs, and 12 conservative 2D periodic multi-bubble PDE runs are reproduced from scratch by `verify.py` (Python 3, stdlib, `numpy`, `scipy` only; no network access; ran cleanly from `/tmp` under `python3 -W error` with exit code `0` and all assertions passing in **75.1 s** wall time, `1m15.5s` real / `10m36.3s` user across 10 workers).

### 1. Verification of Proved Analytical Sub-Results (Theorems 1–3)

- **Theorem 1 (Autonomous Wall ODE):** Across all 23 Cutting et al. (2020) Table I deflagrations, the first-order wall BVP reproduces published $\eta/T_c$ with **median relative difference `0.76%`** (max `13.73%` at the near-critical point $v_w=0.24, \alpha_N=0.34$ where $\eta$ rises steeply near $\alpha_{\max}(v_w)$ and Table I rounds $v_w, \alpha$ to 2 digits). The coupled droplet ODE reproduces Cutting et al. (2022) Table IV 1D droplet contraction speeds to $1\text{--}9\%$ across all 6 points (`0.2016, 0.1864, 0.1636, 0.1349, 0.0972, 0.0409` vs `0.200, 0.190, 0.160, 0.140, 0.099, 0.045`) and Correia et al. (2025) Fig. 2 (`0.0632` vs `0.068`). Model parameters verified: `cutting` ($\delta a/a_0 = 5.9627\times 10^{-3}, l_w = 5.217$), `sm_fixed_lw` ($\delta a/a_0 = 5.9627\times 10^{-2}, l_w = 5.217$ to $< 10^{-12}$), `sm_like` ($\delta a/a_0 = 5.9978\times 10^{-2}, l_w = 2.873$); reheating parameter $\chi = 7.8803\times 10^{-3}$ for `cutting` at $(0.24, 0.34)$, vs `sm_fixed_lw` $\chi(\alpha=0.05) = 0.444$ and $\chi(\alpha=0.34) = 0.0833$.
- **Theorem 2 (Palm-Slivnyak & Volterra):** Direct 3D Monte Carlo ($N = 10^5$ samples at $v_w = 0.24, \xi_{\rm sh} = 0.5778$) matches exact $q_3 = 0.07166$ (`0.07252` sim, `0.07137` exp) and $\mathbb{E}[N_{\rm sh}] = 12.954$ (`12.933` sim, `12.941` exp). Numerical integration of the Volterra shutoff equation gives $C_{\rm Volterra} = 1.131017$ and $R_*^{\rm eff}/R_*^{(0)} = 0.95979\,(\xi_{\rm sh}/\xi_w)$.
- **Theorem 3 (Relativistic RH Head-On Collision):** Lab energy conservation matches Taub's shock jump to $|p_2/p_1 - (p_2/p_1)_{\rm lab}| \le 1.78\times 10^{-15}$ across $v \in [0.01, 0.64]$ ($S_{\rm out}/S_{\rm in} \ge 1$ everywhere), yielding $\eta_{\rm ret}(0.20) = 0.92294$, $\eta_{\rm ret}(0.40) = 0.84465$, $\eta_{\rm ret}(0.50) = 0.80396$, $\eta_{\rm ret}(0.64) = 0.74289$, with small-$v$ slope $(1-\eta_{\rm ret})/v = 0.384581$ at $v = 10^{-4}$ vs exact $2\sqrt{3}/9 = 0.384900$.

### 2. Heuristic Closure Model Benchmarked Against Published 3D Data

**Cutting et al. (2022) Table IV ($v_w = 0.24$, 3D multi-bubble vs isolated 1D droplets):**

| $\alpha_N$ | $\lvert\xi_d\rvert$ ODE | 1D sim | 3D sim | $v_+^{\rm exp}/\xi_w$ | $\lvert\xi_d\rvert/\xi_w$ | $S_K$ (closure) | $K_{\rm 3D}/K_{b,\rm ref}$ | $K_{\rm 1D}/K_{b,\rm ref}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.050 | 0.2016 | 0.200 | 0.220 | 0.840 | 0.840 | 0.800 | 0.91 | 1.30 |
| 0.073 | 0.1864 | 0.190 | 0.200 | 0.773 | 0.777 | 0.717 | 0.81 | 1.20 |
| 0.110 | 0.1636 | 0.160 | 0.180 | 0.671 | 0.681 | 0.595 | 0.63 | 1.10 |
| 0.160 | 0.1349 | 0.140 | 0.150 | 0.545 | 0.562 | 0.449 | 0.46 | 1.00 |
| 0.230 | 0.0972 | 0.099 | 0.110 | 0.382 | 0.405 | 0.282 | 0.26 | 0.91 |
| 0.340 | 0.0409 | 0.045 | 0.051 | 0.154 | 0.170 | 0.110 | 0.11 | 0.76 |

**All 23 Cutting et al. (2020) Table I deflagrations (2.64 decades, $435\times$ dynamic range in $\Sigma$):**

| Model | Free params | Uses 3D input? | RMS $\log_{10}$ error | Factor | Median pred/3D | Max error |
|---|---:|---:|---:|---:|---:|---:|
| Isolated-bubble baseline ($\Sigma = 1$) | 0 | No | `0.898 dex` | `7.91x` | `2.61` | `521.74x` |
| Empirical 3D $(\bar U_{\rm f,max}/\bar U_{\rm f,exp})^4$ | 0 | **Yes** | `0.282 dex` | `1.92x` | `1.67` | `4.23x` |
| Algebraic small-$\chi$ closure ($\zeta=10/7$) | 0 | No | `0.281 dex` | `1.91x` | `0.56` | `2.99x` |
| Closure $S_K^2 S_\parallel^2$ (no decay) | 0 | No | `0.226 dex` | `1.68x` | `1.33` | `3.82x` |
| **Closure full ($t_{\rm on}=R_{\rm cell}/\xi_{\rm sh}$, $\zeta=10/7$)** | **0** | **No** | **`0.170 dex`** | **`1.48x`** | **`0.81`** | **`2.09x`** |
| **Closure full ($t_{\rm on}=R_{\rm cell}/\xi_w$, $\zeta=10/7$)** | **0** | **No** | **`0.167 dex`** | **`1.47x`** | **`0.84`** | **`2.18x`** |
| **Closure full ($t_{\rm on}=R_{\rm cell}/\xi_{\rm sh}$, $\zeta=0.86$)** | **0** | **No** | **`0.140 dex`** | **`1.38x`** | **`0.90`** | **`2.52x`** |

Representative extreme deflagrations ($\zeta = 10/7$ / $\zeta = 0.86$ vs 3D):
- $(v_w=0.24, \alpha_N=0.34)$: $q_3 = 0.072$, $S_K = 0.110$, $f_\perp = 0.591$ (3D $0.659$), $\Sigma = 0.00131$ / $0.00155$ (3D $0.00192$).
- $(v_w=0.44, \alpha_N=0.50)$: $q_3 = 0.370$, $S_K = 0.352$, $f_\perp = 0.196$ (3D $0.200$), $\Sigma = 0.04204$ / $0.05339$ (3D $0.04833$).
- $(v_w=0.56, \alpha_N=0.67)$: $q_3 = 0.574$, $S_K = 0.494$, $f_\perp = 0.078$ (3D $0.122$), $\Sigma = 0.06885$ / $0.10126$ (3D $0.08108$).

**Sensitivity to baroclinic closure factor $c_3$ (varied by $\pm 50\%$ around fiducial $c_3 = 1/3$ across all 23 deflagrations):**

| Case | $\zeta = 10/7$ RMS | Max err ($\zeta = 10/7$) | $\zeta = 0.86$ RMS | Max err ($\zeta = 0.86$) | $f_\perp(0.24, 0.34)$ |
|---|---:|---:|---:|---:|---:|
| $c_3 = 0$ (no vorticity) | `0.207 dex` (`1.61x`) | `3.38x` | `0.215 dex` (`1.64x`) | `4.28x` | `0.000` |
| $c_3 = 1/6$ ($-50\%$) | `0.170 dex` (`1.48x`) | `2.33x` | `0.157 dex` (`1.44x`) | `3.00x` | `0.420` |
| **$c_3 = 1/3$ (fiducial)** | **`0.170 dex` (`1.48x`)** | **`2.09x`** | **`0.140 dex` (`1.38x`)** | **`2.52x`** | **`0.591`** |
| $c_3 = 1/2$ ($+50\%$) | `0.185 dex` (`1.53x`) | `2.34x` | `0.144 dex` (`1.39x`) | `2.15x` | `0.685` |

**Control check on 17 Cutting et al. (2020) detonations ($q_3 = 1$, no precursor shock/droplets):** $\Omega_{\rm gw,exp}/[3\times 10^{-2}(4/3)^2 \bar U_{\rm f,exp}^4] \in [0.919, 1.125]$; at $v_w = 0.92$, $\Sigma_{\rm 3D}$ drops $2.7\times$ from $\alpha=0.005$ ($0.556$) to $\alpha=0.67$ ($0.205$, $\max f_\perp = 0.0142$), while $\eta_{\rm ret}^2 S_{\rm dec}$ gives $0.967 \to 0.182$ (ratio $0.89$ at $\alpha = 0.67$).

**Correia et al. (2025) $4096^3$ strong deflagration ($v_w=0.44, \alpha_N=0.50, R_*=1024$):** Closure gives $\bar U_\parallel = 0.1993$ (pub: $0.21$), $\bar U_\perp = 0.0984$ (pub: $0.09$), $f_\perp = 0.196$ (Correia: $0.155$, Cutting: $0.200$), $|\xi_d| = 0.0632$ (pub: $0.068$), $t_{\rm sh}/R_* = 5.02$ (pub: $4958/1024 = 4.84$), $S_K = 0.352$ (Fig. 8: $\approx 0.31$), $\Sigma_\infty = 0.1619$ ($(S_K S_\parallel)^{3/2} = 0.1506$), and $\Omega_{\rm gw,0}/(H_n R_*)^2 = 1.11\times 10^{-8}$ via Correia Eq. (76) (verified on published inputs: $4.86\times 10^{-8}$ vs $4.8\times 10^{-8}$ detonation, $1.33\times 10^{-8}$ vs $1.3\times 10^{-8}$ deflagration), within $1\sigma$ of $(1.3 \pm 0.2)\times 10^{-8}$.

### 3. Conservative 1D Spherical Wigner-Seitz PDEs: Convergence, Matched-$R_*$ Comparison, EOS, and Friction

We use a conservative finite-volume MUSCL-MinMod + Rusanov + SSPRK2 solver with Strang-split exact exponential damping in a spherical cell of radius $R_{\rm cell} = (3/4\pi)^{1/3} R_*$ with reflective boundary at $r = R_{\rm cell}$ (all 35 runs complete to $f_b > 0.99$ with total energy conservation $\Delta E/E \le 4.0\times 10^{-5}$). To diagnose peak-switching artifacts cleanly, we record three kinetic observables: full-run peak $K_{\rm all} \equiv \max_t K(t)$ (with peak time $t_{\rm all}/R_*$ and broken fraction $f_{b,\rm all}$), **pre-completion peak** $K_{\rm tr} \equiv \max_{f_b < 0.99} K(t)$, and **post-completion acoustic mean** $K_{\rm post} \equiv \langle K(t)\rangle_{f_b > 0.999}$ (when the post-completion span exceeds $2 R_{\rm cell}/c_s$).

#### 3A. Grid-Spacing and Time-Step Convergence at $(v_w = 0.24, \alpha_N = 0.34)$

| Run | $R_*$ | $\Delta r$ | $\Delta t$ | $K_{\rm all}/K_{\rm exp}$ | $t_{\rm all}/R_*$ | $f_{b,\rm all}$ | $K_{\rm tr}/K_{\rm exp}$ | $K_{\rm post}/K_{\rm exp}$ | $v_{w,\rm lt}$ | $\Delta E/E$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `G480 dr=1.00` | 480 | 1.00 | 0.140 | 0.0403 | 2.06 | 0.125 | 0.0403 | 0.0209 | 0.0475 | $2.3\times 10^{-5}$ |
| `G480 dr=0.50` | 480 | 0.50 | 0.070 | 0.0507 | 8.24 | 1.000 | 0.0365 | 0.0278 | 0.0452 | $6.4\times 10^{-6}$ |
| `G480 dr=0.25` | 480 | 0.25 | 0.035 | 0.0495 | 8.29 | 1.000 | 0.0358 | 0.0284 | 0.0447 | $1.7\times 10^{-6}$ |
| `G960 dr=1.50` | 960 | 1.50 | 0.200 | 0.0873 | 5.57 | 0.877 | 0.0873 | — | 0.0510 | $2.3\times 10^{-5}$ |
| `G960 dr=1.00` | 960 | 1.00 | 0.140 | 0.0735 | 5.66 | 0.821 | 0.0735 | — | 0.0489 | $8.4\times 10^{-6}$ |
| `G960 dr=0.50` | 960 | 0.50 | 0.070 | 0.0653 | 1.91 | 0.141 | 0.0653 | — | 0.0468 | $2.7\times 10^{-6}$ |

**Diagnosis of the $0.0403 \to 0.0507$ jump upon halving $(\Delta r, \Delta t)$ at $R_* = 480$:** Two distinct peaks compete in a closed reflective spherical cavity: (i) the pre-completion peak $K_{\rm tr}$ at first shock return ($t/R_* \approx 2.06, f_b \approx 0.125$), which converges **monotonically downward** (`0.0403 -> 0.0365 -> 0.0358`, `1.8%` change from $\Delta r = 0.50$ to $0.25$), and (ii) a post-completion radial cavity-sloshing resonance at $t/R_* \approx 8.24\text{--}8.29$ ($f_b = 1.000$). At coarse $\Delta r = 1.00$, numerical dissipation damps this post-completion peak slightly below $K_{\rm tr}$, so $\max_t K(t)$ selects the early peak (`0.0403`). Halving $(\Delta r, \Delta t)$ to $(0.50, 0.070)$ reduces dissipation so the cavity peak rises to `0.0507` and overtakes $K_{\rm tr}$; halving again to $(0.25, 0.035)$ confirms clean convergence: `Kall` shifts by `2.6%` (`0.0507 -> 0.0495`), `Ktr` by `1.8%`, `Kpost` by `2.2%` (`0.0209 -> 0.0278 -> 0.0284`), `vw_lt` by `1.1%` (`0.0475 -> 0.0452 -> 0.0447`), and $\Delta E/E$ scales as $\mathcal{O}(\Delta r^2)$ (`2.3e-5 -> 6.4e-6 -> 1.7e-6`). Meanwhile, at $R_* = 960$, the coarse `dr=1.50` value `0.0873` used in the previous submission was unconverged (`25%` high), dropping through `0.0735` (`dr=1.00`) to `0.0653` (`dr=0.50`).

#### 3B. Isolated 1D Expanding-Bubble Finite-Radius Diagnostic ($\Delta r = 0.50, \Delta t = 0.10$)

| Model | $l_w(T_c)$ | $R_b = 105$: $v_w$ / $K_b/K_{\rm exp}(\infty)$ | $R_b = 160$: $v_w$ / $K_b/K_{\rm exp}(\infty)$ | $R_b = 240$: $v_w$ / $K_b/K_{\rm exp}(\infty)$ |
|---|---:|---:|---:|---:|
| `Cut 0.24 a=0.05` | 5.22 | 0.2181 / 0.6934 | 0.2255 / 0.7850 | 0.2300 / 0.8461 |
| `Cut 0.24 a=0.16` | 5.22 | 0.2044 / 0.6448 | 0.2151 / 0.7394 | 0.2226 / 0.8112 |
| `Cut 0.24 a=0.34` | 5.22 | 0.1621 / 0.4776 | 0.1840 / 0.6016 | 0.2000 / 0.7009 |
| `SMb 0.24 a=0.34` | 2.87 | 0.1968 / 0.6708 | 0.2116 / 0.7643 | 0.2225 / 0.8407 |

At $(v_w=0.24, \alpha_N=0.34)$, finite wall thickness $l_w = 5.22$ and surface-tension curvature retardation ($2\sigma/R_b$) strongly slow an isolated expanding bubble near $\alpha_{\max}(0.24)$: at $R_b = 240 = R_*/2$, it reaches only $v_w = 0.2000$ and $K_b/K_{\rm exp}(\infty) = 0.7009$ (consistent with Cutting et al. 2020 Supplemental Material Fig. `Ubar_f_conv.pdf`). By contrast, Bhusal et al.'s thinner-walled `sm_like` potential ($l_w = 2.87$) accelerates much faster, reaching $v_w = 0.2225$ and $K_b/K_{\rm exp}(\infty) = 0.8407$ at $R_b = 240$.

#### 3C. Cell-Size ($R_*$) Convergence and Matched-$R_* = 480$ Comparison vs 3D Cutting et al. (2020, 2022)

| Run | $R_*$ | $R_*/l_w$ | $\Delta r$ | $v_{w,\rm early}$ | $v_{w,\rm lt}$ | $K_{\rm all}/K_{\rm exp}$ | $K_{\rm tr}/K_{\rm exp}$ | $K_{\rm post}/K_{\rm exp}$ | $\bar U_{\rm WS}$ | $\bar U_{\rm 3D}$ | $\Delta E/E$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R480 24/.05 d.5` | 480 | 92 | 0.50 | 0.2180 | 0.2026 | 0.3935 | 0.3119 | — | 0.0258 | 0.036 | $1.9\times 10^{-6}$ |
| `R1920 24/.05 d1` | 1920 | 368 | 1.00 | 0.2345 | 0.2072 | 0.4062 | 0.3815 | — | 0.0262 | 0.036 | $2.1\times 10^{-6}$ |
| `R480 24/.16 d.5` | 480 | 92 | 0.50 | 0.2036 | 0.1418 | 0.1542 | 0.1016 | — | 0.0466 | 0.074 | $4.5\times 10^{-6}$ |
| `R960 24/.16 d.5` | 960 | 184 | 0.50 | 0.2202 | 0.1441 | 0.1296 | 0.1004 | — | 0.0427 | 0.074 | $2.2\times 10^{-6}$ |
| `R1920 24/.16 d1` | 1920 | 368 | 1.00 | 0.2312 | 0.1462 | 0.1190 | 0.1190 | — | 0.0423 | 0.074 | $3.1\times 10^{-6}$ |
| `G480 dr=0.25` | 480 | 92 | 0.25 | 0.1594 | 0.0447 | 0.0495 | 0.0358 | 0.0284 | 0.0487 | 0.066 | $1.7\times 10^{-6}$ |
| `G960 dr=0.50` | 960 | 184 | 0.50 | 0.1938 | 0.0468 | 0.0653 | 0.0653 | — | 0.0634 | 0.066 | $2.7\times 10^{-6}$ |
| `R1920 24/.34 d1` | 1920 | 368 | 1.00 | 0.2204 | 0.0493 | 0.1082 | 0.1082 | — | 0.0768 | 0.066 | $8.8\times 10^{-6}$ |
| `R1920 24/.34 d.5` | 1920 | 368 | 0.50 | 0.2162 | 0.0483 | 0.1002 | 0.1002 | — | 0.0747 | 0.066 | $3.3\times 10^{-6}$ |
| `R3840 24/.34 d1` | 3840 | 736 | 1.00 | 0.2376 | 0.0502 | 0.1418 | 0.1418 | — | 0.0859 | 0.066 | $2.5\times 10^{-5}$ |
| `R480 44/.05 d.5` | 480 | 92 | 0.50 | 0.3902 | 0.3719 | 1.0201 | 0.5757 | — | 0.0706 | 0.066 | $2.4\times 10^{-6}$ |
| `R480 44/.16 d.5` | 480 | 92 | 0.50 | 0.3651 | 0.2542 | 0.7483 | 0.5722 | — | 0.1540 | 0.150 | $5.2\times 10^{-6}$ |
| `R480 44/.34 d.5` | 480 | 92 | 0.50 | 0.3431 | 0.1177 | 0.3387 | 0.3387 | 0.1628 | 0.1805 | 0.180 | $7.0\times 10^{-6}$ |
| `R480 44/.50 d.5` | 480 | 92 | 0.50 | 0.3402 | 0.0793 | 0.2992 | 0.2978 | — | 0.2070 | 0.190 | $6.7\times 10^{-6}$ |
| `R960 44/.50 d.5` | 960 | 184 | 0.50 | 0.3865 | 0.0765 | 0.4003 | 0.3791 | — | 0.2397 | 0.210 | $2.9\times 10^{-6}$ |
| `R480 56/.67 d.5` | 480 | 92 | 0.50 | 0.4580 | 0.0837 | 0.4191 | 0.4191 | — | 0.3453 | 0.300 | $2.3\times 10^{-5}$ |

**Two key conclusions from Table 3C:**
1. **1D WS does *not* reproduce 3D Cutting et al. (2020, 2022) at matched $R_* = 480$:** For $v_w = 0.24$, $\alpha_N = 0.05, 0.16, 0.34$, grid-converged 1D WS gives $K_{\rm WS}/K_{\rm exp}(\infty) = 0.3935, 0.1542, 0.0495$, and normalized to finite-radius $K_b(R_*/2 = 240)$ (as in Cutting et al. 2022 Table IV) it gives $K_{\rm WS}/K_b(R_*/2) = 0.465, 0.190, 0.071$, systematically **$1.6\text{--}2.4\times$ below** the 3D values `0.91, 0.46, 0.11`. Increasing $R_*$ to $1920$ keeps $\alpha_N = 0.05, 0.16$ at `0.4062, 0.1190` ($2.2\text{--}3.9\times$ below 3D). Thus reflective 1D spherical WS cells bracket the 3D kinetic deficit from **below** (due to $4\pi$-coherent simultaneous shock reflection halting the entire bubble wall at $R_{\rm bounce} < R_{\rm cell}/2$), opposite to Cutting et al. (2022)'s isolated droplets from rest which bracket it from **above** (`1.30, 1.00, 0.76`).
2. **Physical $R_*$ non-convergence near $\alpha_{\max}(v_w)$:** At $(0.24, 0.34)$, $K_{\rm all}/K_{\rm exp}$ grows steadily from `0.0495` ($R_* = 480$) $\to$ `0.0653` ($R_* = 960$) $\to$ `0.1002` ($R_* = 1920, \Delta r=0.50$; `0.1082` at $\Delta r=1.00$) $\to$ `0.1418` ($R_* = 3840, \Delta r=1.00$) as pre-reflection wall speed rises $v_{w,\rm early}: 0.1594 \to 0.1938 \to 0.2162 \to 0.2376$ (confirming Table 3B's finite-$l_w/R_*$ curvature retardation). Consequently, $K_{\rm WS}/K_{\rm exp}$ at $(0.24, 0.34)$ is not yet asymptotically $R_*$-converged even at $R_* = 3840$, and any apparent proximity to 3D `0.11` at $R_* = 960\text{--}1920$ is coincidental cancellation of geometry and finite-$R_*/l_w$ effects. By contrast, late-time wall speed $v_{w,\rm lt}$ (`0.0447 -> 0.0502`) is robust across an $8\times$ range in $R_*$.

#### 3D. Clean EOS Sensitivity ($10\times$ $\delta a/a_0$) at Equal $R_*$ and Equal $l_w$ vs Bhusal `sm_like`

| Pair | Cut $K_{\rm all}/K_{\rm exp}$ | SM $K_{\rm all}/K_{\rm exp}$ | Shift | Cut $K_{\rm tr}/K_{\rm exp}$ | SM $K_{\rm tr}/K_{\rm exp}$ | Shift | Cut $v_{w,\rm lt}$ | SM $v_{w,\rm lt}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `24/.34 R=480 eq-lw d=.50` | 0.0507 | 0.0502 | $-1.0\%$ | 0.0365 | 0.0380 | $+4.2\%$ | 0.0452 | 0.0435 |
| `24/.34 R=960 eq-lw d=.50` | 0.0653 | 0.0669 | $+2.5\%$ | 0.0653 | 0.0669 | $+2.5\%$ | 0.0468 | 0.0451 |
| `24/.34 R=1920 eq-lw d=1.0` | 0.1082 | 0.1043 | $-3.6\%$ | 0.1082 | 0.1043 | $-3.6\%$ | 0.0493 | 0.0475 |
| `44/.50 R=480 eq-lw d=.50` | 0.2992 | 0.2937 | $-1.8\%$ | 0.2978 | 0.2937 | $-1.4\%$ | 0.0793 | 0.0778 |
| `44/.50 R=960 eq-lw d=.50` | 0.4003 | 0.3824 | $-4.5\%$ | 0.3791 | 0.3823 | $+0.8\%$ | 0.0765 | 0.0726 |
| `24/.05 R=480 eq-lw d=.50` | 0.3935 | 0.3282 | $-16.6\%$ | 0.3119 | 0.2252 | $-27.8\%$ | 0.2026 | 0.1847 |
| `24/.05 R=1920 eq-lw d=1.0` | 0.4062 | 0.3039 | $-25.2\%$ | 0.3815 | 0.2791 | $-26.8\%$ | 0.2072 | 0.1906 |
| `24/.34 R=480 Bhusal d=1.0` | 0.0403 | 0.0833 | $+106.5\%$ | 0.0403 | 0.0833 | $+106.5\%$ | 0.0475 | 0.0505 |
| `24/.34 R=480 Bhusal d=.50` | 0.0507 | 0.0647 | $+27.5\%$ | 0.0365 | 0.0647 | $+77.5\%$ | 0.0452 | 0.0463 |
| `24/.34 match-R*/lw Bhusal` | 0.0653 | 0.0647 | $-0.9\%$ | 0.0653 | 0.0647 | $-0.9\%$ | 0.0468 | 0.0463 |

This resolves the apparent contradiction at equal $R_* = 480$: Bhusal et al.'s `sm_like` potential shrinks $l_w$ from $5.217$ to $2.873$, confounding $\delta a/a_0$ with a $1.82\times$ larger $R_*/l_w$ and producing $+106.5\%$ (`dr=1.0`) / $+77.5\%$ in $K_{\rm tr}$ (`dr=0.50`) at equal $R_* = 480$ (collapsing to $-0.9\%$ once $R_*/l_w$ is matched against `G960 dr=0.50`). Holding **both $R_*$ and $l_w = 5.217$ strictly equal** via `sm_fixed_lw` isolates the pure $10\times$ $\delta a/a_0$ effect cleanly at every $R_* \in \{480, 960, 1920\}$: **$\le 4.5\%$** across all strong-supercooling pairs ($\chi \ll 1$), versus **$-16.6\%$ to $-25.2\%$** (and $-26.8\%$ to $-27.8\%$ in $K_{\rm tr}$) at moderate $\alpha_N = 0.05$ ($\chi = 0.444$), confirming Theorem 1's $\chi$ scaling and Cutting et al. (2022) Appendix B.

#### 3E. Field-Dependent Friction $\eta_{\rm loc} = \tilde\eta \phi^2/T$ ($R_* = 480$, Convergence & Small-$T$ Stiffness)

| Run | $\Delta r$ | $\Delta t$ | $\lvert\xi_d\rvert$ ODE | $v_{w,\rm lt}$ | $K_{\rm all}/K_{\rm exp}$ | $K_{\rm tr}/K_{\rm exp}$ | $T_{\min}/T_c$ | $\eta_{\max}/T_c$ | $\Delta E/E$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `phi2 24/.16 d1` | 1.00 | 0.060 | 0.1398 | 0.1474 | 0.1173 | 0.0879 | 0.2773 | 34.9 | $2.1\times 10^{-6}$ |
| `phi2 24/.16 d.5` | 0.50 | 0.035 | 0.1398 | 0.1479 | 0.1155 | 0.0829 | 0.2697 | 35.9 | $4.7\times 10^{-7}$ |
| `phi2 24/.34 d1` | 1.00 | 0.120 | 0.0431 | 0.0494 | 0.0324 | 0.0236 | 0.1321 | 222.6 | $2.4\times 10^{-5}$ |
| `phi2 24/.34 dt.03` | 1.00 | 0.030 | 0.0431 | 0.0460 | 0.0126 | 0.0126 | 0.1007 | 290.8 | $1.2\times 10^{-6}$ |
| `phi2 44/.50 d1` | 1.00 | 0.120 | 0.0655 | 0.0772 | 0.2126 | 0.2126 | 0.0237 | 780.9 | $4.0\times 10^{-5}$ |
| `phi2 44/.50 d.5` | 0.50 | 0.060 | 0.0655 | 0.0725 | 0.2304 | 0.2304 | 0.0145 | 1268.5 | $9.0\times 10^{-6}$ |

At moderate $\alpha_N = 0.16$ ($T_{\min} \approx 0.27\,T_c$), `phi2` converges to `< 2%` (`0.1173 -> 0.1155`). At strong $\alpha_N = 0.34$, $T_{\min}$ drops to $0.10\,T_c$ ($\eta_{\max} \approx 291$), so the previous coarse `dt=0.120` run (`0.0324`) had stiff splitting error; reducing `dt = 0.030` drops $K_{\rm all}/K_{\rm exp}$ to `0.0126` while confirming severe late-time slowdown ($v_{w,\rm lt} = 0.0460$ vs ODE `0.0431`). At $(0.44, 0.50)$, $T_{\min}$ plunges to `0.0145` ($\eta_{\max} = 1268.5$, `0.2126 -> 0.2304`, an `8.4%` shift), directly illustrating Cutting et al. (2020)'s caveat regarding numerical stiffness of $\phi^2/T$ friction at very low $T$.

### 4. Conservative 2D Periodic Multi-Bubble PDEs ($d = 2, N_b = 4, L = 240$) — Diagnostic Comparison

Twelve periodic 2D runs ($96^2$ at $\Delta x = 2.5, \Delta t = 0.35$ and $128^2$ at $\Delta x = 1.875, \Delta t = 0.26$; simultaneous & exponential nucleation; two random seeds `42` and `43`; all completing to $f_b > 0.99$ with $\Delta E/E \le 2.8\times 10^{-4}$) test the $d = 2$ heuristic closure directly:

| 2D Run ($N_b = 4, L = 240$) | $N$ | Seed | $v_w^{\rm 2D}$ | $\lvert\xi_d\rvert^{\rm 2D}$ | $v_{w,\rm lt}$ | $K_{\rm sim}/K_{\rm exp}^{\rm 2D}$ | $S_K^{\rm 2D}$ (cl.) | Ratio | $f_\perp^{\rm 2D}$ | $f_\perp^{\rm cl}$ | Ratio | $\Delta E/E$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `vw=0.24 a=0.05 sim` | 96 | 42 | 0.242 | 0.2033 | 0.244 | 1.099 | 0.854 | 1.29 | 0.023 | 0.002 | 12.96 | $4.0\times 10^{-5}$ |
| `vw=0.24 a=0.16 sim` | 96 | 42 | 0.235 | 0.1342 | 0.166 | 0.576 | 0.564 | 1.02 | 0.088 | 0.028 | 3.17 | $1.0\times 10^{-4}$ |
| `vw=0.24 a=0.34 sim` | 96 | 42 | 0.229 | 0.0465 | 0.069 | 0.139 | 0.225 | 0.62 | 0.570 | 0.281 | 2.03 | $1.6\times 10^{-4}$ |
| `vw=0.44 a=0.23 sim` | 96 | 42 | 0.420 | 0.1936 | 0.289 | 0.715 | 0.692 | 1.03 | 0.013 | 0.020 | 0.65 | $1.5\times 10^{-4}$ |
| `vw=0.44 a=0.50 sim` | 96 | 42 | 0.413 | 0.0663 | 0.103 | 0.209 | 0.425 | 0.49 | 0.182 | 0.106 | 1.71 | $2.8\times 10^{-4}$ |
| `vw=0.24 a=0.34 exp` | 96 | 42 | 0.229 | 0.0465 | 0.069 | 0.146 | 0.225 | 0.65 | 0.546 | 0.281 | 1.94 | $1.6\times 10^{-4}$ |
| `vw=0.44 a=0.50 exp` | 96 | 42 | 0.413 | 0.0663 | 0.117 | 0.213 | 0.425 | 0.50 | 0.242 | 0.106 | 2.28 | $2.8\times 10^{-4}$ |
| `128 0.24 a=0.16` | 128 | 42 | 0.235 | 0.1342 | 0.165 | 0.577 | 0.564 | 1.02 | 0.108 | 0.028 | 3.91 | $5.8\times 10^{-5}$ |
| `128 0.24 a=0.34` | 128 | 42 | 0.229 | 0.0465 | 0.074 | 0.147 | 0.225 | 0.66 | 0.616 | 0.281 | 2.19 | $8.6\times 10^{-5}$ |
| `128 0.44 a=0.50` | 128 | 42 | 0.413 | 0.0663 | 0.108 | 0.193 | 0.425 | 0.45 | 0.217 | 0.106 | 2.04 | $1.5\times 10^{-4}$ |
| `s43 0.24 a=0.34` | 96 | 43 | 0.229 | 0.0465 | 0.064 | 0.150 | 0.225 | 0.67 | 0.337 | 0.281 | 1.20 | $1.4\times 10^{-4}$ |
| `s43 0.44 a=0.50` | 96 | 43 | 0.413 | 0.0663 | 0.122 | 0.174 | 0.425 | 0.41 | 0.178 | 0.106 | 1.67 | $2.8\times 10^{-4}$ |

**Honest diagnostic assessment (withdrawing any claim of direct $d = 2$ verification):**
- **Quantitative mismatches persist and widen under grid refinement ($96^2 \to 128^2$):**
  - At $(0.44, 0.50)$, $K_{\rm sim}/K_{\rm exp}^{\rm 2D} = 0.209$ ($96^2$), $0.193$ ($128^2$), and $0.174$ (`s43`)—roughly **half** of $S_K^{\rm 2D} = 0.425$ (ratios `0.41–0.49`)—while $f_\perp = 0.182 \to 0.217$ is **$1.7\text{--}2.0\times$ larger** than $0.106$.
  - At $(0.24, 0.34)$, $K_{\rm sim}/K_{\rm exp}^{\rm 2D} = 0.139 \to 0.147$ vs $0.225$ (ratios `0.62–0.66`), and $f_\perp = 0.570 \to 0.616$ on seed 42 (**$2.0\text{--}2.2\times$ larger** than $0.281$), while seed 43 gives $0.337$—showing substantial $N_b = 4$ realization variance in vorticity.
  - At $(0.24, 0.16)$, $f_\perp = 0.088 \to 0.108$ is **$3.2\text{--}3.9\times$ larger** than $0.028$ (and at $(0.24, 0.05)$, $0.023$ vs $0.002$).
- **What the 2D runs do support (qualitative checks only):** Strong kinetic suppression ($6\text{--}7\times$ at $(0.24, 0.34)$), majority-vortical late flow at $(0.24, 0.34)$, monotonic scaling of $K_{\rm sim}/K_{\rm exp}^{\rm 2D}$ and $f_\perp$ with $\alpha_N$, and approximate nucleation-history insensitivity (simultaneous vs exponential $K_{\max}$ differ by `5.1%` at $(0.24, 0.34)$ and `1.7%` at $(0.44, 0.50)$). They do **not** quantitatively verify the $d = 2$ heuristic closure, reinforcing that $\Sigma, S_K, f_\perp$ should be treated as a phenomenological 3D-benchmarked closure model rather than an exact $d$-dimensional derivation.

## Sources

Only sources directly downloaded and inspected in full (arXiv LaTeX sources and PDF figures) are listed:

1. D. Cutting, M. Hindmarsh, and D. J. Weir, *Vorticity, kinetic energy, and suppressed gravitational wave production in strong first order phase transitions*, Phys. Rev. Lett. **125**, 021302 (2020), [arXiv:1906.00480](https://arxiv.org/abs/1906.00480), DOI: `10.1103/PhysRevLett.125.021302`.
2. D. Cutting, E. Vilhonen, and D. J. Weir, *Droplet collapse during strongly supercooled transitions*, Phys. Rev. D **106**, 103524 (2022), [arXiv:2204.03396](https://arxiv.org/abs/2204.03396), DOI: `10.1103/PhysRevD.106.103524`.
3. J. Correia, M. Hindmarsh, K. Rummukainen, and D. J. Weir, *Gravitational waves from strong first-order phase transitions*, Phys. Rev. D **112**, 123546 (2025), [arXiv:2505.17824](https://arxiv.org/abs/2505.17824), DOI: `10.1103/8wmq-f635`.
4. N. Bhusal, S. Blasi, T. Konstandin, E. Perboni, and J. van de Vis, *Slow-down of expanding bubbles in the early Universe*, DESY-26-040 / CERN-TH-2026-058 (JCAP, 2026), [arXiv:2603.22397](https://arxiv.org/abs/2603.22397).
5. C. Gowling and M. Hindmarsh, *Observational prospects for phase transitions at LISA: Fisher matrix analysis*, JCAP **10**, 039 (2021), [arXiv:2106.05984](https://arxiv.org/abs/2106.05984), DOI: `10.1088/1475-7516/2021/10/039`.
6. C. Caprini, R. Jinno, T. Konstandin, A. Roper Pol, H. Rubira, and I. Stomberg, *Gravitational waves from first-order phase transitions: from weak to strong*, JHEP **07**, 217 (2025), [arXiv:2409.03651](https://arxiv.org/abs/2409.03651).
7. J. R. Espinosa, T. Konstandin, J. M. No, and G. Servant, *Energy budget of cosmological first-order phase transitions*, JCAP **06**, 028 (2010), [arXiv:1004.4187](https://arxiv.org/abs/1004.4187), DOI: `10.1088/1475-7516/2010/06/028`.

## Comparison with known results

### Earlier Physics Commons Submissions

GitHub issue search on `OpenRSI-Foundation/physics-commons` for `"[PC-6058]" in:title` returned **1 prior submission**, issue `#11829` (the previous version of this submission, labeled `needs-changes`). No other Physics Commons submissions exist for PC-6058. Compared with `#11829`, this revision withdraws the incorrect claims that 1D Wigner-Seitz PDEs reproduce the 3D kinetic deficit / overturn Cutting et al. (2022) and that 2D multi-bubble PDEs directly verify the $d = 2$ theory, adds full 1D grid-spacing, time-step, and $R_*$-convergence studies plus a clean equal-$R_*$, equal-$l_w$ EOS comparison, and reframes $\Sigma$ transparently as a heuristic closure model benchmarked against 3D data rather than a derivation.

### Comparison with Published Literature

- **Cutting, Hindmarsh, Weir (2020) [1]:** Measured $\Sigma$ down to $1.92\times 10^{-3}$ at $(v_w=0.24, \alpha_N=0.34)$ across 23 deflagrations (and 17 detonations), noting that even using 3D-measured $\bar U_{\rm f,max}$, $(\bar U_{\rm f,max}/\bar U_{\rm f,exp})^4 \approx 8.1\times 10^{-3}$ has RMS `0.282 dex` (max `4.23x`). **Advance:** Without 3D inputs or fitted parameters, our heuristic closure achieves `0.170 dex` ($\zeta = 10/7$) or `0.140 dex` ($\zeta = 0.86$) across all 23 deflagrations by combining $S_K$, baroclinic vorticity $S_\parallel$, and finite-time acoustic decay $S_{\rm dec}$.
- **Gowling & Hindmarsh (2021) [5] (Appendix A):** Provided an empirical interpolation table of $\Sigma(v_w, \alpha)$ directly from Cutting et al. (2020) without analytical structure, EOS/friction dependence, or shock-decay-limited extrapolation. **Advance:** Our closure expresses the suppression in terms of explicit hydro-thermodynamic quantities ($\xi_w, \xi_{\rm sh}, \kappa_v, \kappa_d, v_{\rm wall}, A_w$) and separates finite-time $\Sigma \propto (S_K S_\parallel)^2 S_{\rm dec}$ from shock-limited $\Sigma_\infty \approx (S_K S_\parallel)^{3/2}$.
- **Cutting, Vilhonen, Weir (2022) [2]:** Showed that isolated 1D spherical droplets from rest reproduce late-time wall contraction speeds ($0.045$ vs 3D $0.051$ at $\alpha_N = 0.34$) but overpredict 3D kinetic efficiency ($K_{\rm 1D}/K_{b,\rm ref} = 1.30, 1.00, 0.76$ vs 3D $0.91, 0.46, 0.11$), concluding that 1D spherical models cannot quantitatively reproduce the 3D kinetic deficit; Appendix B also tested $\Delta a/a_0$ at fixed $(M^2, l_w)$. **Relation to our results:** Our grid- and $R_*$-checked 1D spherical Wigner-Seitz PDEs **confirm rather than overturn** Cutting et al. (2022)'s geometric conclusion: reflective 1D spherical cells systematically *underpredict* 3D at matched $R_* = 480$ ($K_{\rm WS}/K_b(R_*/2) = 0.465, 0.190, 0.071$ vs 3D $0.91, 0.46, 0.11$), bracketing the 3D kinetic deficit from the opposite side, while our heuristic closure $S_K$ (`0.800, 0.717, 0.595, 0.449, 0.282, 0.110`) closely tracks 3D Table IV. Adopting their Appendix B fixed-$(M^2, l_w)$ scaling cleanly isolates the pure $\delta a/a_0$ shift in 1D WS.
- **Caprini et al. (2025) [6]:** Performed 3D Higgsless simulations with fixed constant wall speeds, excluding wall deceleration and reheated droplets. **Advance:** Separating $[q_d + (1 - q_d)\kappa_d/\kappa_v]$ from $\eta_{\rm ret}(v_{\rm wall})$ and $S_{\rm dec}$ clarifies why fixed-wall Higgsless runs capture only modest hydrodynamic collision/decay suppression rather than the $10^{-2}\text{--}10^{-3}$ slow-deflagration deficit.
- **Correia et al. (2025) [3]:** Established at $4096^3$ that GW sourcing is compressional-dominated with universal $\tilde\Omega_{\rm gw}^\infty \simeq 0.017$ when normalized by $\bar U_{\parallel,\max}$, while stating in Sec. V.B that *"we do not have new physical insight into its origin"*. **Advance:** Our heuristic closure reproduces their measured $\bar U_{\parallel,\max}$, $\bar U_{\perp,\max}$, $|\xi_d|$, $t_{\rm sh}/R_*$, and $\Omega_{\rm gw,0}/(H_n R_*)^2$ ($1.11\times 10^{-8}$ vs $(1.3\pm 0.2)\times 10^{-8}$) with zero fitted parameters and motivates the $(S_K S_\parallel)^{3/2}$ shock-limited scaling, while leaving their measured deflagration decay index $\zeta = 0.86 \pm 0.04$ unexplained.
- **Bhusal et al. (2026) [4]:** Derived shrinking-droplet speeds $|\xi_d|$ from global energy conservation and noted in Fig. 14 that $\Sigma$ correlates with both $|\xi_d|/\xi_w$ and shock width $\xi_{\rm sh} - \xi_w$, leaving droplet volume fraction, macroscopic GW suppression, and multi-bubble $\delta a/a_0$ sensitivity open (Sec. 6.2 & Sec. 7). **Advance:** Theorem 1 explains the small-$\chi$ boundary-condition-switching origin of $|\xi_d|/\xi_w \approx v_+^{\rm exp}/\xi_w$; Theorem 2 proves the ballistic unshocked fraction $q_d = (\xi_w/\xi_{\rm sh})^d$ (explaining the shock-width correlation and nucleation-history invariance); our heuristic closure bridges $|\xi_d|$ to $(S_K, f_\perp, \Sigma)$ against 3D benchmarks; and our fixed-$l_w$ 1D WS study isolates the pure $\delta a/a_0$ dependence ($\le 4.5\%$ at strong $\alpha_N$ where $\chi \ll 1$, vs $-16.6\%$ to $-25.2\%$ at $\alpha_N = 0.05$ where $\chi = 0.444$) while showing that Bhusal et al.'s Sec. 3.2 `sm_like` parameters confound $\delta a/a_0$ with a $1.82\times$ wall-thickness reduction.
