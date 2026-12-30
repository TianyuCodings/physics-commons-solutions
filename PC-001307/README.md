# PC-1307: How do diamagnetic drifts change the global reconnection rate?

## Result

We extend the mesoscale inflow/outflow force-balance reconnection rate theory of Liu et al. (2017, 2018) to collisionless asymmetric current sheets with a guide field and cross-sheet pressure gradient, where diamagnetic drifts advect the X-line along the sheet and break left–right symmetry between the leading ($+$) and trailing ($-$) exhausts.

Let side $1$ be the weaker reconnecting-field side ($b \equiv B_{x1}/B_{x2} \le 1$, $r \equiv \rho_1/\rho_2$), with Cassak–Shay hybrid quantities $B_{\rm hyb} = 2 B_{x1} B_{x2}/(B_{x1}+B_{x2})$, $\bar{\rho} = (B_{x1}\rho_2 + B_{x2}\rho_1)/(B_{x1}+B_{x2})$, and $V_{A,\rm asym} = \sqrt{B_{x1} B_{x2}/(4\pi\bar{\rho})}$, and let $M_* \equiv V_*/V_{A,\rm asym}$ denote the dimensionless relative ion–electron diamagnetic drift Mach number, where $V_* = |V_{*i,x} - V_{*e,x}|$. In the steady co-moving X-line frame, left–right asymmetric separatrix slopes $S_{j,+} = \tan\theta_{j,+}$ (leading) and $S_{j,-} = \tan\theta_{j,-}$ (trailing) obey $S_{j,+}/S_{j,-} = B_{zm,+}/B_{zm,-} = L_-/L_+ \equiv q \ge 1$ and geometric-mean slopes $S_j \equiv \sqrt{S_{j,+} S_{j,-}} \in (0,1)$, yielding a closed, parameter-free system:

1. **Left–right asymmetric upstream force balance and microscale fields:**
   $$\frac{B_{xmj}}{B_{xj}} = \frac{1 - S_{j,+} S_{j,-}}{1 + S_{j,+} S_{j,-}} = \frac{1 - S_j^2}{1 + S_j^2} = \frac{\cos(\theta_{j,+} + \theta_{j,-})}{\cos(\theta_{j,+} - \theta_{j,-})}, \qquad j \in \{1, 2\},$$
   with $B_{zm} \equiv \sqrt{B_{zm,+} B_{zm,-}} = B_{xm1} S_1 = B_{xm2} S_2$, where $S_2(S_1)$ solves the Liu et al. (2018) cubic $S_2^3 + (B_{zm}/B_{x2}) S_2^2 - S_2 + B_{zm}/B_{x2} = 0$, and microscale hybrid Alfvén speed $V_{Am} = \sqrt{B_{xm1} B_{xm2}/(4\pi\bar{\rho}_m)}$, $\bar{\rho}_m = (B_{xm1}\rho_2 + B_{xm2}\rho_1)/(B_{xm1}+B_{xm2})$.

2. **Two-sided asymmetric Walén outflow speeds and Faraday closure:**
   With $\eta_m^2 \equiv B_{zm}^2/(B_{xm1} B_{xm2}) = S_1 S_2$ and $\mu \equiv V_*/V_{Am}$, the leading and trailing outflow speeds in the X-line frame are
   $$U_+ = V_{Am}\sqrt{1 - q\,\eta_m^2} - V_*, \qquad U_- = V_{Am}\sqrt{1 - \eta_m^2/q} + V_*,$$
   coupled by uniform steady reconnection electric field $c E_R = B_{zm,+} U_+ = B_{zm,-} U_-$:
   $$q\left(\sqrt{1 - q\,\eta_m^2} - \mu\right) - \left(\sqrt{1 - \eta_m^2/q} + \mu\right) = 0, \qquad R_{\rm CS}(S_1; b, r, M_*) = \frac{B_{zm}\sqrt{U_+ U_-}}{B_{\rm hyb} V_{A,\rm asym}}.$$
   Maximizing $R_{\rm CS}$ over feasible $S_1 \in (0, 1)$ gives the predicted normalized global rate $R_{\rm CS,\max}(b, r, M_*)$.

3. **Principal quantitative predictions derived from this system:**
   - **Zero-drift limits:** At $M_* = 0$ ($q=1$), the theory recovers Liu et al. (2017) identically for $b=1$ ($S_0 = 0.329386$, $\theta_0 = 18.2312^\circ$, $R_{\rm CS}(0) = 0.201162$) and Liu et al. (2018) identically for all $(b, r)$ (e.g., $\theta_1 \to 21.93^\circ$, $\theta_2 \to 0.17^\circ$ at $b = 0.01, r = 1$).
   - **Small-drift quadratic rolloff:** By the envelope theorem and an algebraic cancellation in $U_+ U_-$,
     $$\frac{R_{\rm CS,\max}(M_*)}{R_{\rm CS,\max}(0)} = 1 - c_2(b, r)\,M_*^2 + O(M_*^4), \qquad c_2(b, r) = \frac{1}{2(1 - \eta_0^2)(1 - 2\eta_0^2)^2(V_{Am,0}/V_{A,\rm asym})^2}.$$
     For symmetric reconnecting field ($b = 1$, arbitrary $r$), $c_2 = 1.414271$ (41.4% steeper than Cassak & Otto 2011 bulk flow shear, $c_2 = 1.0000$). Field asymmetry lowers $c_2$ ($0.970199$ at $(b,r)=(0.5,1)$; $0.861254$ at $(0.3,10)$; $0.746411$ at $(0.1,10)$), mitigating diamagnetic rate reduction at fixed $M_*$.
   - **Closed-form approximation for $b = 1$ (arbitrary density ratio $r$):** $R_{\rm CS,\max}(M_*)/R_{\rm CS,\max}(0)$ is rigorously independent of $r$ when $b=1$ and lies within maximum absolute error $0.00926$ of $(1 - M_*^2)^{3/2}$ across all $M_* \in [0, 1]$.
   - **Near-threshold scaling ($M_* \to 1^-$) and extreme-asymmetry crossover:** For $1 - M_* \ll b \le 1$, leading-exhaust magnetic pressure choking produces a $3/2$-power rolloff:
     $$R_{\rm CS,\max}(M_*) \sim \frac{1 + b}{2\sqrt{b}}\,\frac{2\sqrt{6}}{9}\,(1 - M_*)^{3/2} \approx 0.544331\,\frac{1 + b}{2\sqrt{b}}\,(1 - M_*)^{3/2}, \qquad q \sim \frac{3}{1 - M_*},$$
     while for extreme asymmetry $b \ll 1 - M_* \ll 1$, weak-side upstream indentation dominates and the scaling crosses over to linear: $R_{\rm CS,\max}(M_*) \sim \frac{1}{2\sqrt{2}}(1 - M_*) \approx 0.353553\,(1 - M_*)$.
   - **Non-monotonic leading-exhaust widening vs. trailing-exhaust elongation:** For $b = 1$, the leading opening angle $\theta_{1,+}$ widens non-monotonically from $18.23^\circ$ ($M_*=0$) to a peak of $24.30^\circ$ ($M_* = 0.400$) before narrowing as $(1 - M_*)^{1/2}$, whereas the trailing angle $\theta_{1,-}$ narrows monotonically ($18.23^\circ \to 7.83^\circ \to 1.37^\circ$ at $M_* = 0, 0.4, 0.8$) and the trailing exhaust elongates as $L_-/\delta \propto (1 - M_*)^{-3/2}$.
   - **Saddle-node bifurcation at fixed slope or finite system length $L_{\max}$:** Steady solutions terminate at a saddle-node bifurcation $\mu_c(\eta_m) = 1 - 2\eta_m + O(\eta_m^2) < 1$ if $\eta_m$ is held fixed (e.g., $M_{*,c} = 0.32676$ at $S_0 = 0.3294$). Constraining the trailing exhaust by a finite system half-length $L_- \le L_{\max}$ produces an abrupt shutoff below $M_* = 1$ with a discontinuous jump from finite rate to zero:
     $$1 - M_{*,c}(b, L_{\max}/\delta) \simeq 3\left(\frac{2b}{(1+b)^2}\right)^{1/3}\left(\frac{\delta}{L_{\max}}\right)^{2/3}, \qquad R_{{\rm CS,jump}} \simeq 2\,\frac{\delta}{L_{\max}} \quad (L_{\max} \gg \delta).$$
   - **Finite-$\beta$ perpendicular drift $M_*$, generalized suppression threshold, and obliquity theorem:** From 1D cross-sheet pressure balance $P + B^2/(8\pi) = \text{const}$ and the perpendicular diamagnetic drift (excluding force-free $J_\parallel$),
     $$M_* = \frac{\bar{d}_i}{2\delta}\frac{\left|\int_{-\delta}^{+\delta}(B_y/B)\,dB\right|}{\sqrt{B_{x1} B_{x2}}} = \kappa_{\rm prof}\,\frac{\bar{d}_i}{2\delta}\,\mathcal{G}(\theta, \Delta\phi)\left|\left(\frac{1+\beta_1}{1+\beta_2}\right)^{1/4} - \left(\frac{1+\beta_2}{1+\beta_1}\right)^{1/4}\right|,$$
     where $\bar{d}_i = c/\sqrt{4\pi\bar{n}e^2/m_i}$, $2\delta$ is the full cross-sheet transition width, $\theta = \phi_1 + \phi_2$ is the shear angle, $\Delta\phi = \phi_1 - \phi_2$ is the X-line obliquity offset from bisection, $\mathcal{G}(\theta, \Delta\phi) = \cos(\theta/2)/\sqrt{1 - \cos^2(\theta/2)\sec^2(\Delta\phi/2)} \ge \cot(\theta/2)$ is strictly minimized at bisection ($\Delta\phi = 0$), and the profile factor obeys $1 \le \kappa_{\rm prof} \le \sec(\theta/2)$ at bisection. Setting $M_* = 1$ recovers Swisdak et al. (2010)'s $|\beta_1 - \beta_2| > (2 L_{\rm full}/\bar{d}_i)\tan(\theta/2)$ in the $\beta_1, \beta_2 \ll 1$, $\kappa_{\rm prof} = 1$, $\Delta\phi = 0$ limit, while reducing $M_*$ by up to $6.74\times$ at $\beta_1 = 23, \beta_2 = 0.1$ (Liu & Hesse 2016).
   - **Gyrotropic electron-flux slippage identity:** Along $B_x = 0$ in 2D ($\partial_y = 0$), the divergence of the gyrotropic electron pressure tensor obeys the vector identity $(\nabla\cdot\mathbf{P}_{eg})_y|_{B_x=0} = B_z \partial_z[(P_{e\parallel}-P_{e\perp})B_y/B^2]$, so $B_z$ cancels identically in Liu & Hesse (2016)'s flux-transport velocity $U_\psi = V_{ex} - c(\nabla\cdot\mathbf{P}_e)_y/(en B_z)$, yielding a finite slippage velocity $V_{\rm slip} = -\frac{c}{en}\partial_z[(P_{e\parallel}-P_{e\perp})B_y/B^2]$ that shifts the effective choking drift in the leading exhaust to $V_{*,\rm eff} = V_* - V_{{\rm slip},+}$.

## Claim

partial result

## Which open part

This work addresses the core theoretical gap posed in Cassak, Liu, & Shay (2017, Sec. 4), restated as open in Liu et al. (2018, Summary & Discussion), and summarized in Liu et al. (2025, Sec. 3.8.1): extending the Liu et al. (2017, 2018) mesoscale inflow/outflow force-balance maximization theory to include cross-sheet diamagnetic drifts driven by pressure asymmetry and a guide field, predicting the normalized global reconnection rate rolloff $R(b, r, \theta, \Delta\beta, \delta/\bar{d}_i)$ below the maximum, deriving the associated left–right exhaust opening asymmetry and finite-system shutoff dynamics, recovering a generalized finite-$\beta$ suppression threshold with explicit prefactor bounds as a limiting case, and validating against published kinetic and two-fluid simulations.

It is classified as a **partial result** because four microphysical ingredients remain outside a 2D steady mesoscale + two-fluid force-balance closure: (i) the kinetic dissipation prefactor $f_{\rm kin} \approx 0.45$–$0.5$ between the MHD-scale upper bound ($R_{\rm CS}(0) \approx 0.201$) and kinetic PIC rates (analogous to Liu et al. 2022's Hall localization, which remains open for asymmetric guide-field sheets); (ii) self-consistent kinetic determination of the nonlinear cross-sheet pressure-gradient thickness $2\delta/\bar{d}_i \sim O(1)$; (iii) coupling to asymmetric finite-$\beta_i$ upstream CGL/downstream Fermi thermal back-pressure (extending Li & Liu 2021 to asymmetric guide-field sheets); and (iv) purely kinetic high-$\Delta\beta$ non-gyrotropic slippage, $\nabla n$-driven X-line swallowing ($\Delta U_e^* > V_A$ in Liu & Hesse 2016), and 3D oblique-tearing / flux-pileup dynamics (Maheshwari et al. 2022).

## Derivation

### 1. Coordinate System and Two-Fluid X-Line Rest Frame

Adopt coordinates where $x$ is along the reconnecting outflow direction, $y$ is along the out-of-plane guide field and X-line ($\partial_y = 0$), and $z$ is normal to the current sheet, with asymptotic fields $B_x(+\infty) = +B_{x1}$, $B_x(-\infty) = -B_{x2}$ ($0 < B_{x1} \le B_{x2}$, $b = B_{x1}/B_{x2} \le 1$, $r = \rho_1/\rho_2$). Across the sheet, the perpendicular diamagnetic drifts are $\mathbf{V}_{*,s} = c(\mathbf{B}\times\nabla P_s)/(q_s n B^2)$, giving outflow-aligned components
$$V_{*i,x} = +\frac{c B_y}{en B^2}\frac{\partial P_i}{\partial z}, \qquad V_{*e,x} = -\frac{c B_y}{en B^2}\frac{\partial P_e}{\partial z}, \qquad V_{*i,x} - V_{*e,x} = \frac{c B_y}{en B^2}\frac{\partial P}{\partial z},$$
where $P = P_i + P_e$. Without loss of generality orient $+x$ along the electron/X-line drift direction ($B_y \partial_z P < 0$), so $V_* \equiv |V_{*i,x} - V_{*e,x}| > 0$; then $+x$ is the **leading** exhaust (ahead of the drifting X-line) and $-x$ is the **trailing** exhaust.

Outside the electron diffusion region (neglecting electron inertia $m_e \ll m_i$ and initially neglecting $\nabla\cdot(\mathbf{P}_e - P_e\mathbf{I})$, which is restored in Sec. 6), ideal electron Ohm's law $\mathbf{E} + \mathbf{V}_e\times\mathbf{B}/c + \nabla P_e/(en) = 0$ has $y$-component $\partial_t\psi + \mathbf{V}_e\cdot\nabla\psi = 0$, so magnetic flux and the X-line convect at $V_X = V_{e\perp,x}|_X = V_{ExB,x} + V_{*e,x}$. Transforming to the steady co-moving X-line rest frame ($x' = x - V_X t$, $\partial/\partial t' = 0$), Faraday's law gives a spatially uniform reconnection electric field $E'_y = E_R = \text{const}$. Within the current layer, the ambient $\mathbf{E}\times\mathbf{B}$ drift cancels identically between species, leaving the background electron drift $V'_{e,\rm bg} = 0$ and the background ion velocity relative to the electron-anchored field lines equal to
$$V'_{i,\rm bg} = (V_{ExB,x} + V_{*i,x}) - (V_{ExB,x} + V_{*e,x}) = -V_*.$$
This cancellation makes the resulting reconnection dynamics depend only on total pressure $P = P_i + P_e$ (not $T_i/T_e$ separately) and independent of self-generated transverse electric fields $E_z$, matching the $T_i \leftrightarrow T_e$ invariance established in PIC simulations by Swisdak et al. (2003).

### 2. Left–Right Asymmetric Upstream Force Balance and Flux Continuity

Consider the mesoscale upstream region on side $j \in \{1, 2\}$, extending from the diffusion-region boundary ($z=0$, reconnecting field $B_{xmj}$) to the asymptotic boundary ($z = \Delta z_j$, field $B_{xj}$). Let the leading ($x'>0$) and trailing ($x'<0$) separatrix slopes on side $j$ be $S_{j,+} = \tan\theta_{j,+}$ and $S_{j,-} = \tan\theta_{j,-}$, respectively. At the midpoint $z_1 = \Delta z_j/2$ (with midpoint reconnecting field $B_{x1,j} = (B_{xj} + B_{xmj})/2$), the leading and trailing separatrices lie at $x'_+ = (\Delta z_j/2)/S_{j,+}$ (where $B_z = +B_{x1,j} S_{j,+}$) and $x'_- = -(\Delta z_j/2)/S_{j,-}$ (where $B_z = -B_{x1,j} S_{j,-}$). Discretizing $\partial B_z/\partial x'$ across $[x'_-, x'_+]$ produces an algebraic cancellation of $(S_{j,+} + S_{j,-})$:
$$\left.\frac{\partial B_z}{\partial x'}\right|_1 = \frac{B_{x1,j}(S_{j,+} + S_{j,-})}{\frac{\Delta z_j}{2}(S_{j,+}^{-1} + S_{j,-}^{-1})} = \frac{2 B_{x1,j}}{\Delta z_j}\,S_{j,+} S_{j,-}.$$
Substituting into low-$\beta$ normal force balance $\partial_z(B_x^2/8\pi) \simeq (B_x/4\pi)\partial_{x'} B_z$ across $[0, \Delta z_j]$ gives
$$\frac{B_{xj}^2 - B_{xmj}^2}{8\pi \Delta z_j} = \frac{B_{x1,j}}{4\pi}\left(\frac{2 B_{x1,j}}{\Delta z_j}\,S_{j,+} S_{j,-}\right) \implies \frac{B_{xmj}}{B_{xj}} = \frac{1 - S_{j,+} S_{j,-}}{1 + S_{j,+} S_{j,-}} = \frac{1 - S_j^2}{1 + S_j^2},$$
where $S_j \equiv \sqrt{S_{j,+} S_{j,-}} \in (0, 1)$ is the geometric-mean slope on side $j$. By the tangent addition identity, $(1 - S_{j,+} S_{j,-})/(1 + S_{j,+} S_{j,-}) = \cos(\theta_{j,+} + \theta_{j,-})/\cos(\theta_{j,+} - \theta_{j,-})$.

**Independent 2D harmonic-wedge check:** In a 2D current-free upstream wedge $\varphi \in [\theta_{j,+}, \pi - \theta_{j,-}]$ of opening angle $\alpha_{\rm up} = \pi - (\theta_{j,+} + \theta_{j,-})$, the lowest solution of $\nabla^2 A_y = 0$ vanishing on both separatrices is $A_y(r,\varphi) = C r^p \sin[p(\varphi - \theta_{j,+})]$ with $p = \pi/\alpha_{\rm up}$. Thus $|\mathbf{B}| \propto r^{p-1}$ depends solely on the sum $\theta_{j,+} + \theta_{j,-}$, remaining uniform ($p \to 1$) as $\theta_{j,+} + \theta_{j,-} \to 0$ and vanishing linearly as a vacuum X-point ($p = 2$, $B_{xmj} \to 0$) precisely when $\theta_{j,+} + \theta_{j,-} = \pi/2 \iff S_{j,+} S_{j,-} = 1$, even when $\theta_{j,+} > 45^\circ > \theta_{j,-}$.

Applying $\nabla\cdot\mathbf{B} = 0$ around the four triangular quadrants of the diffusion region (half-thicknesses $\delta_1, \delta_2$ with $\delta_1 + \delta_2 = 2\delta$, leading half-length $L_+$, trailing half-length $L_-$) gives
$$B_{zm,\pm} = B_{xm1} S_{1,\pm} = B_{xm2} S_{2,\pm} = B_{xm1}\frac{\delta_1}{L_\pm} = B_{xm2}\frac{\delta_2}{L_\pm} = 2\left(\frac{B_{xm1} B_{xm2}}{B_{xm1}+B_{xm2}}\right)\frac{\delta}{L_\pm}.$$
Hence the leading-to-trailing asymmetry ratio is identical on both inflow sides:
$$q \equiv \frac{S_{1,+}}{S_{1,-}} = \frac{S_{2,+}}{S_{2,-}} = \frac{B_{zm,+}}{B_{zm,-}} = \frac{L_-}{L_+} \ge 1, \qquad S_{j,+} = S_j\sqrt{q}, \qquad S_{j,-} = \frac{S_j}{\sqrt{q}},$$
and the geometric-mean reconnected field $B_{zm} \equiv \sqrt{B_{zm,+} B_{zm,-}} = B_{xm1} S_1 = B_{xm2} S_2$ couples $S_2$ to $S_1$ through the same cubic equation as in Liu et al. (2018):
$$S_2^3 + \frac{B_{zm}(S_1)}{B_{x2}} S_2^2 - S_2 + \frac{B_{zm}(S_1)}{B_{x2}} = 0, \qquad B_{zm}(S_1) = B_{x1} S_1 \frac{1 - S_1^2}{1 + S_1^2}.$$

### 3. Asymmetric Two-Sided Outflow Momentum Balance and Faraday Closure

Consider a thin slab enclosing the leading ($+$) exhaust (bounded by rotational discontinuities/separatrices on sides 1 and 2) in the steady X-line frame, where $E'_y = E_R = B_{zm,+} U_+ / c = B_{zm,-} U_- / c$, with $U_+ = +V'_{ix,+} > 0$ and $U_- = -V'_{ix,-} > 0$ denoting the outward bulk MHD exhaust speeds once ions recouple to electrons downstream of the diffusion region.

Across the leading exhaust boundaries, ideal Faraday flux transport with tangential background ion velocity $V'_{ix,\rm in} = -V_*$ gives asymmetric normal inflow speeds
$$V_{{\rm in},j}^{(+)} = \frac{c E_R + V_* B_{zm,+}}{B_{xmj}} = \frac{(U_+ + V_*) B_{zm,+}}{B_{xmj}}, \qquad j = 1, 2.$$
The total mass flux entering per unit length of the leading exhaust is therefore
$$\dot{m}_+ = \rho_1 V_{{\rm in},1}^{(+)} + \rho_2 V_{{\rm in},2}^{(+)} = \bar{\rho}_m \frac{B_{xm1} + B_{xm2}}{B_{xm1} B_{xm2}} (U_+ + V_*) B_{zm,+}, \qquad \bar{\rho}_m = \frac{B_{xm1}\rho_2 + B_{xm2}\rho_1}{B_{xm1}+B_{xm2}}.$$
Accelerating this inflow from $V'_{ix,\rm in} = -V_*$ to $V'_{ix,+} = +U_+$ requires an $x$-momentum rate $\dot{m}_+(U_+ + V_*)$, supplied by the combined magnetic tension force $(B_{xm1} + B_{xm2}) B_{zm,+}/(4\pi)$ diminished by the Liu et al. (2018) exhaust magnetic-pressure back-force $-\partial_x(B_z^2/8\pi)$ (which multiplies the net driving stress by $1 - B_{zm,+}^2/(B_{xm1} B_{xm2}) = 1 - q\eta_m^2$, where $\eta_m^2 = B_{zm}^2/(B_{xm1} B_{xm2}) = S_1 S_2$). Cancelling $(B_{xm1}+B_{xm2})B_{zm,+}$ gives
$$(U_+ + V_*)^2 = V_{Am}^2(1 - q\,\eta_m^2) \implies U_+ = V_{Am}\sqrt{1 - q\,\eta_m^2} - V_*.$$
Identical algebra on the trailing ($-$) exhaust, where $V_{{\rm in},j}^{(-)} = (U_- - V_*) B_{zm,-}/B_{xmj}$ and plasma accelerates from $-V_*$ to $-U_-$ (change $-(U_- - V_*)$), yields
$$(U_- - V_*)^2 = V_{Am}^2(1 - \eta_m^2/q) \implies U_- = V_{Am}\sqrt{1 - \eta_m^2/q} + V_*.$$
Enforcing steady-state Faraday equality $B_{zm,+} U_+ = B_{zm,-} U_-$ with $q = B_{zm,+}/B_{zm,-}$ yields the nonlinear closure equation
$$g(q; \eta_m^2, \mu) \equiv q\left(\sqrt{1 - q\,\eta_m^2} - \mu\right) - \left(\sqrt{1 - \eta_m^2/q} + \mu\right) = 0, \qquad \mu \equiv \frac{V_*}{V_{Am}}.$$
Because $g''(q) < 0$ on $q \in [1, (1-\mu^2)/\eta_m^2)$ with $g(1) = -2\mu \le 0$ and $g((1-\mu^2)/\eta_m^2) < 0$, $g$ is strictly concave: steady solutions exist if and only if $\max_q g(q) \ge 0$, in which case the physical branch continuously connected to $q = 1$ as $\mu \to 0$ is the smaller root $q \in [1, q_*]$. The reconnection electric field is then
$$c E_R(S_1) = B_{zm,+} U_+ = B_{zm,-} U_- = B_{zm}\sqrt{U_+ U_-}, \qquad R_{\rm CS}(S_1) = \frac{B_{zm}\sqrt{U_+ U_-}}{B_{\rm hyb} V_{A,\rm asym}}.$$

### 4. Analytical Asymptotics and Saddle-Node Bifurcation

1. **Small-drift expansion ($M_* \ll 1$):** Writing $q = 1 + a_1\mu + a_2\mu^2 + O(\mu^3)$ and $w = \sqrt{1 - \eta_m^2}$, expanding $g(q) = 0$ at $O(\mu)$ yields $a_1 = 2w/(1 - 2\eta_m^2)$. In the product $U_+ U_-/V_{Am}^2$, $O(\mu)$ and $a_2\mu^2$ terms cancel identically, and the remaining $O(\mu^2)$ numerator simplifies via $(w^2 + \eta_m^2)^2 = 1$:
   $$\frac{U_+ U_-}{V_{Am}^2} = (1 - \eta_m^2) - \frac{\mu^2}{(1 - 2\eta_m^2)^2} + O(\mu^4).$$
   By the envelope theorem ($\partial R_{\rm CS}/\partial S_1|_{S_{1,0}, M_*=0} = 0$), the $O(M_*^2)$ shift in optimal $S_1$ does not contribute until $O(M_*^4)$, yielding the closed-form Taylor coefficient
   $$c_2(b, r) = \frac{1}{2(1 - \eta_0^2)(1 - 2\eta_0^2)^2(V_{Am,0}/V_{A,\rm asym})^2}.$$
   For $b = 1$, $S_1 = S_2$ and $B_{xm1} = B_{xm2}$, so $\bar{\rho}_m = \bar{\rho}$ cancels completely from $R_{\rm CS}$, making $R_{\rm CS,\max}(M_*)$ strictly invariant to density ratio $r$.

2. **Near-threshold scaling ($M_* \to 1^-$) and extreme-asymmetry crossover:** Let $\epsilon \equiv 1 - M_* \ll 1$.
   - *Regime I ($\epsilon \ll b \le 1$):* Here $S_1 = O(\epsilon)$, $S_2 \simeq b S_1$, $\eta_m^2 \simeq b S_1^2$, $V_{Am} = V_{A,\rm asym}[1 + O(\epsilon^2)]$, $q = O(\epsilon^{-1})$, $U_-/V_{A,\rm asym} \simeq 2$, and $U_+/V_{A,\rm asym} \simeq \epsilon - \frac{1}{2} q\eta_m^2$. Setting $x \equiv q\eta_m^2/(2\epsilon) \in (0, 1)$ gives $U_+/V_{A,\rm asym} \simeq \epsilon(1-x)$, $q \simeq 2/[\epsilon(1-x)]$, $S_1 \simeq (\epsilon/\sqrt{b})\sqrt{x(1-x)}$, and
     $$R_{\rm CS}(x) \simeq \frac{1 + b}{2\sqrt{b}}\sqrt{2}\,\epsilon^{3/2}\,x^{1/2}(1 - x).$$
     Maximizing $x^{1/2}(1-x)$ yields $x_{\rm opt} = 1/3$, hence $S_{1,\rm opt} \simeq \frac{\sqrt{2}}{3\sqrt{b}}\epsilon$, $q_{\rm opt} \simeq 3/\epsilon$, $U_+/V_{A,\rm asym} \simeq \frac{2}{3}\epsilon$, $S_{1,+} \simeq \sqrt{2\epsilon/(3b)}$, $S_{1,-} \simeq \frac{\sqrt{6}}{9\sqrt{b}}\epsilon^{3/2}$, and
     $$R_{\rm CS,\max}(M_*) \sim \frac{1 + b}{2\sqrt{b}}\,\frac{2\sqrt{6}}{9}\,(1 - M_*)^{3/2}.$$
   - *Regime II ($b \ll \epsilon \ll 1$, fixed $r > 0$):* Here $\eta_m^2 \simeq b S_1^2 \ll S_1^2$ is negligible compared to weak-side upstream indentation $V_{Am}/V_{A,\rm asym} \simeq \sqrt{(1-S_1^2)/(1+S_1^2)} \simeq 1 - S_1^2$. Thus $U_+/V_{A,\rm asym} \simeq \epsilon - S_1^2$, $U_-/V_{A,\rm asym} \simeq 2$, $B_{zm}/B_{\rm hyb} \simeq \frac{1}{2} S_1$, and $R_{\rm CS}(S_1) \simeq \frac{1}{\sqrt{2}} S_1 \sqrt{\epsilon - S_1^2}$, which peaks at $S_{1,\rm opt} = \sqrt{\epsilon/2}$ with linear scaling $R_{\rm CS,\max}(M_*) \sim \frac{1}{2\sqrt{2}}(1 - M_*)$.

3. **Saddle-node bifurcation at fixed $\eta_m$ and finite system length $L_{\max}$:**
   At fixed $\eta_m > 0$, steady solutions disappear via a saddle-node bifurcation ($g = \partial_q g = 0$) at $\mu_c(\eta_m) = 1 - 2\eta_m + O(\eta_m^2)$ with $q_c \simeq 2/\eta_m$. More physically, imposing a finite trailing-exhaust half-length $L_- \le L_{\max}$ constrains $\delta/L_- = \frac{1}{2}(S_{1,-} + S_{2,-}) \ge \delta/L_{\max}$. For $L_{\max} \gg \delta$, writing $S_1 \simeq \frac{2}{1+b}\sqrt{q}(\delta/L_-)$ gives $q\eta_m^2 \simeq \frac{4b}{(1+b)^2} q^2 (\delta/L_-)^2 \equiv y^2$, so Faraday closure reduces to
   $$\epsilon \equiv 1 - M_* \simeq \frac{1}{2} y^2 + \frac{4\sqrt{b}}{1+b}\frac{\delta}{L_-}\frac{1}{y}.$$
   Minimizing over $y > 0$ yields $y_c = [4\sqrt{b}/(1+b)\cdot(\delta/L_{\max})]^{1/3}$ and hence the finite-system critical drift and discontinuous jump in rate:
   $$1 - M_{*,c}(b, L_{\max}/\delta) \simeq 3\left(\frac{2b}{(1+b)^2}\right)^{1/3}\left(\frac{\delta}{L_{\max}}\right)^{2/3}, \qquad R_{{\rm CS,jump}} \simeq \frac{B_{zm,-} U_-}{B_{\rm hyb} V_{A,\rm asym}} \simeq 2\,\frac{\delta}{L_{\max}}.$$

### 5. Finite-$\beta$ Perpendicular Drift $M_*$, Profile Bounds, and Obliquity Theorem

In 1D cross-sheet equilibrium, $P(z) + B(z)^2/(8\pi) = \text{const}$ implies $dP/dz = -(B/4\pi)(dB/dz)$. Substituting into the perpendicular relative drift $V_{*,x}(z) = \frac{c B_y}{en B^2}\frac{dP}{dz} = -\frac{c}{4\pi e}\frac{B_y}{n B}\frac{dB}{dz}$ (which automatically excludes force-free parallel current $J_\parallel$) and taking the density-weighted average over the full transition thickness $2\delta$ gives
$$V_* = \frac{1}{2\delta\,\bar{n}}\left|\int_{-\delta}^{+\delta} n V_{*,x}\,dz\right| = \frac{c}{4\pi e \bar{n} (2\delta)}\left|\int_{-\delta}^{+\delta}\frac{B_y}{B}\,dB\right| \implies M_* = \frac{V_*}{V_{A,\rm asym}} = \frac{\bar{d}_i}{2\delta}\frac{\left|\int_{-\delta}^{+\delta}(B_y/B)\,dB\right|}{\sqrt{B_{x1} B_{x2}}}.$$
Let $\phi_1, \phi_2$ be the angles of $\mathbf{B}_1, \mathbf{B}_2$ from the X-line ($\hat{y}$) axis, so $\phi_1 + \phi_2 = \theta$, $\Delta\phi \equiv \phi_1 - \phi_2$, $B_{xj} = B_j\sin\phi_j$, and $B_{yj} = B_j\cos\phi_j$. Using pressure balance $B_2/B_1 = \sqrt{(1+\beta_1)/(1+\beta_2)} \equiv u^2$ with $u \equiv [(1+\beta_1)/(1+\beta_2)]^{1/4}$, we obtain the algebraic identity
$$\frac{|B_2 - B_1|}{\sqrt{B_1 B_2}} = |u - u^{-1}| = \frac{|\beta_1 - \beta_2|}{\sqrt{(1+\beta_1)(1+\beta_2)}\,(u + u^{-1})}.$$
Factoring out the boundary-averaged direction cosine $\frac{1}{2}(\cos\phi_1 + \cos\phi_2)$ defines the geometric obliquity factor
$$\mathcal{G}(\theta, \Delta\phi) \equiv \frac{\frac{1}{2}(\cos\phi_1 + \cos\phi_2)}{\sqrt{\sin\phi_1 \sin\phi_2}} = \frac{\cos(\theta/2)\cos(\Delta\phi/2)}{\sqrt{\cos^2(\Delta\phi/2) - \cos^2(\theta/2)}} = \frac{\cos(\theta/2)}{\sqrt{1 - \cos^2(\theta/2)\sec^2(\Delta\phi/2)}} \ge \cot\!\left(\frac{\theta}{2}\right),$$
which attains its unique global minimum $\cot(\theta/2)$ at **bisection** ($\Delta\phi = 0$, $\phi_1 = \phi_2 = \theta/2$). Writing $\overline{(B_y/B)} \equiv \kappa_{\rm prof}\cdot\frac{1}{2}(\cos\phi_1 + \cos\phi_2)$, we obtain
$$M_* = \kappa_{\rm prof}\,\frac{\bar{d}_i}{2\delta}\,\mathcal{G}(\theta, \Delta\phi)\left|\left(\frac{1+\beta_1}{1+\beta_2}\right)^{1/4} - \left(\frac{1+\beta_2}{1+\beta_1}\right)^{1/4}\right|.$$
For any monotonic pressure-balanced planar rotation at bisection orientation ($\Delta\phi = 0$), $B_y/B$ equals $\cos(\theta/2)$ asymptotically and $1$ at $B_x = 0$, giving the rigorous profile bounds $1 \le \kappa_{\rm prof} \le \sec(\theta/2)$. Setting $M_* = 1$ gives the generalized finite-$\beta$ suppression threshold; in the low-$\beta$ limit ($\beta_1, \beta_2 \ll 1$, where $|u-u^{-1}| \to \frac{1}{2}|\beta_1 - \beta_2|$) with $\Delta\phi = 0$ and $\kappa_{\rm prof} = 1$, this reduces identically to Swisdak et al. (2010)'s $|\beta_1 - \beta_2| > (2 L_{\rm full}/\bar{d}_i)\tan(\theta/2)$ with $L_{\rm full} = 2\delta$.

### 6. 2D Gyrotropic Electron-Flux Slippage Identity

In kinetic high-$\Delta\beta$ regimes (Liu & Hesse 2016), electron pressure anisotropy $\mathbf{P}_{eg} = P_{e\perp}\mathbf{I} + (P_{e\parallel} - P_{e\perp})\mathbf{B}\mathbf{B}/B^2$ decouples magnetic flux from the electron fluid according to $U_\psi = V_{ex} - c(\nabla\cdot\mathbf{P}_e)_y/(en B_z)$ along $B_x = 0$. In 2D ($\partial_y = 0$), $\nabla\cdot\mathbf{B} = 0$ yields the vector identity along $B_x = 0$:
$$(\nabla\cdot\mathbf{P}_{eg})_y\Big|_{B_x=0} = \nabla\cdot\!\left[\frac{(P_{e\parallel} - P_{e\perp}) B_y}{B^2}\mathbf{B}\right]\Bigg|_{B_x=0} = \mathbf{B}\cdot\nabla\!\left[\frac{(P_{e\parallel} - P_{e\perp}) B_y}{B^2}\right]\Bigg|_{B_x=0} = B_z\frac{\partial}{\partial z}\!\left[\frac{(P_{e\parallel} - P_{e\perp}) B_y}{B^2}\right].$$
Substituting into $U_\psi$, $B_z$ cancels identically, yielding a non-singular gyrotropic slippage velocity
$$V_{\rm slip} = -\frac{c}{en}\frac{\partial}{\partial z}\!\left[\frac{(P_{e\parallel} - P_{e\perp}) B_y}{B^2}\right].$$
Because steady reconnection requires flux ejection $U_{\psi,+} > 0$ rather than electron ejection $V'_{ex,+} > 0$, gyrotropic slippage shifts the effective leading-exhaust choking drift to $V_{*,\rm eff} = V_* - V_{{\rm slip},+}$, permitting steady reconnection with a one-sided plasma jet ($V'_{ix,+} < 0$ while $U_{\psi,+} > 0$) as observed in the $\nabla T$ PIC run of Liu & Hesse (2016).

## Verification

All analytical identities, limiting cases, asymptotic scaling laws, bifurcation thresholds, and published kinetic simulation benchmarks are verified programmatically in `verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`, no network access; exits `0` in ~8 s with all assertions passing).

### 1. Analytical Limits, Asymptotics, and Identities

- **Zero-drift limits (Liu et al. 2017, 2018):** Symmetric ($b=1, r=1, M_*=0$) gives $S_0 = 0.329386$, $\theta_0 = 18.2312^\circ$, $R_{\rm CS} = 0.201162$, matching direct maximization of $S[(1-S^2)/(1+S^2)]^2\sqrt{1-S^2}$ to $< 10^{-11}$ in $R_{\rm CS}$ and $< 10^{-6}$ in $S_0$. Asymmetric zero-drift ($r=1$) gives $(b, \theta_1, \theta_2, R_{\rm CS}) = (0.50, 21.34^\circ, 8.54^\circ, 0.17519)$, $(0.30, 21.65^\circ, 5.03^\circ, 0.15615)$, $(0.10, 21.86^\circ, 1.66^\circ, 0.13467)$, $(0.01, 21.93^\circ, 0.17^\circ, 0.12441)$.
- **Small-$M_*$ rolloff $c_2(b, r)$:** Analytic $c_2(b,r)$ matches numerical finite differences at $M_* = 10^{-3}$ across all 6 tested $(b, r)$ pairs with relative error $\le 6.57\times 10^{-7}$:
  - $(1.0, 1.0)$ and $(1.0, 10.0)$: $R_0 = 0.201162$, $c_2 = 1.414271$ (density-ratio invariance for $b=1$ verified to $< 10^{-12}$ across 200 $M_*$ values).
  - $(0.5, 1.0)$: $c_2 = 0.970199$; $(0.5, 5.0)$: $c_2 = 0.991591$; $(0.3, 10.0)$: $c_2 = 0.861254$; $(0.1, 10.0)$: $c_2 = 0.746411$.
- **Full symmetric-$B_x$ curve ($b=1$, arbitrary $r$):** Maximum absolute deviation between $R_{\rm CS,\max}(M_*)/R_0$ and $(1 - M_*^2)^{3/2}$ over $M_* \in [0, 0.995]$ is $0.00926$ (at $M_* = 0.685$). Leading opening angle $\theta_{1,+}$ peaks at $24.30^\circ$ at $M_* = 0.400$:

| $M_*$ | $R_{\rm CS}(b=1)$ | $R/R_0$ | $(1-M_*^2)^{3/2}$ | $\theta_{1,+}$ (deg) | $\theta_{1,-}$ (deg) | $q$ | $L_-/\delta$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.201162 | 1.000000 | 1.000000 | 18.23 | 18.23 | 1.000 | 3.04 |
| 0.20 | 0.189632 | 0.942679 | 0.940604 | 22.63 | 12.88 | 1.823 | 4.37 |
| 0.40 | 0.154718 | 0.769119 | 0.769873 | 24.30 | 7.83 | 3.286 | 7.28 |
| 0.60 | 0.101348 | 0.503811 | 0.512000 | 22.80 | 3.99 | 6.026 | 14.34 |
| 0.80 | 0.041972 | 0.208647 | 0.216000 | 18.20 | 1.37 | 13.756 | 41.85 |
| 0.90 | 0.015984 | 0.079456 | 0.082819 | 13.74 | 0.49 | 28.873 | 118.12 |
| 0.95 | 0.005864 | 0.029148 | 0.030444 | 10.07 | 0.17 | 58.935 | 332.03 |

- **Field-asymmetry mitigation of rolloff $R_{\rm CS}(M_*)/R_{\rm CS}(0)$:** At $M_* = 0.6$: $0.5038$ for $(1.0,1)$, $0.5736$ for $(0.5,1)$, $0.6270$ for $(0.3,10)$, and $0.6900$ for $(0.1,10)$. At $M_* = 0.8$: $0.2086$, $0.2465$, $0.2908$, $0.3738$.
- **Near-threshold asymptotics and extreme-$b$ crossover:** At $1 - M_* = 5\times 10^{-4}$, ratios of numerical $R_{\rm CS,\max}$ to $\frac{1+b}{2\sqrt{b}}\frac{2\sqrt{6}}{9}(1 - M_*)^{3/2}$ are $0.99963$ ($b=1, r=1$), $0.99949$ ($b=0.5, r=3$), $0.99925$ ($b=0.3, r=10$), and $0.99815$ ($b=0.1, r=10$), with $q \approx 6000$. At $b = 10^{-5}, r = 10, 1 - M_* = 0.01$, $R_{\rm CS}/(1 - M_*) = 0.348835$ vs. $\frac{1}{2\sqrt{2}} = 0.353553$ (ratio $0.98666$).
- **Saddle-node bifurcation:** At fixed $S = 0.3294$, $\mu_c = 0.40630$, $M_{*,c} = 0.32676$, $q_c = 4.305$, $R_{\rm jump} = 0.14310$ (at fixed $S = 0.4830$: $M_{*,c} = 0.11759$). For finite $L_{\max}/\delta = 500$: at $(b,r)=(1,1)$, $M_{*,c} = 0.96199$, $(1-M_{*,c})(L_{\max}/\delta)^{2/3} = 2.3943$ (analytic $3\cdot 2^{-1/3} = 2.38110$), $R_{\rm jump}(L_{\max}/\delta) = 1.9610$ (analytic $2.000$); at $(b,r)=(0.3,10)$, $M_{*,c} = 0.96558$, $(1-M_{*,c})(L_{\max}/\delta)^{2/3} = 2.1683$ (analytic $2.12427$), $R_{\rm jump}(L_{\max}/\delta) = 1.9631$.
- **Finite-$\beta$, obliquity, and gyrotropic identities:** At $\beta_1 = 10^{-4}, \beta_2 = 0$, $M_{\rm fb}/M_{\rm Sw10} = 0.999950$. Obliquity bound $\mathcal{G}(\theta,\Delta\phi) \ge \cot(\theta/2)$ holds to $< 10^{-13}$. Profile factor $\kappa_{\rm prof} \in [1, \sec(\theta/2)]$ is verified for all benchmark sheets. Gyrotropic identity $(\nabla\cdot\mathbf{P}_{eg})_y|_{B_x=0} = B_z \partial_z[(P_{e\parallel}-P_{e\perp})B_y/B^2]$ is verified numerically on an arbitrary 2D solenoidal field to max error $1.25\times 10^{-11}$.

### 2. Quantitative Validation Against Published Kinetic and Two-Fluid Simulations

1. **Swisdak et al. (2003) Fig. 7 (2D PIC `p3d`, $m_i/m_e=200$, guide-field scan extracted directly from vector source `recon_rate_comp.eps`):**
   - Zero-drift reference Run 0 ($B_1=0.5, B_2=1.5, n_1=1, n_2=2/3, B_g=0$, $E_{\rm norm} = 0.6784$): linear slope on $t \in [7, 11]$ is $E_{\rm PIC} = 0.0478 \pm 0.0006$ ($R_{\rm PIC} = 0.0705$). Liu et al. (2018) gives $R_{\rm MHD} = 0.1581$, fixing the zero-drift kinetic prefactor $f_{\rm kin} = R_{\rm PIC}/R_{\rm MHD} = 0.4458$ (consistent with the standard $\sim 0.5$ factor between Liu et al. 2017/2018 and PIC).
   - Diamagnetic runs ($|B_{x1}|=|B_{x2}|=1, n_1=1, n_2=0.1, T_i=2, T_e=1, E_{\rm norm}=1.3484$): slopes on $t \in [5,9]$ are $E_{\rm PIC} = 0.0336 \pm 0.0006$ ($B_{z0}=1.5$), $0.0264 \pm 0.0009$ ($B_{z0}=1.0$), and $\approx 0$ ($-0.0022 \pm 0.0008$, $B_{z0}=0.0$). Evaluating the full perpendicular drift integral $I_\perp$ for the initial equilibrium across representative nonlinear IDR full thicknesses $2\delta = (1.5, 1.6, 2.0)\,\bar{d}_i$ yields:

| Run | $B_{z0}$ | $\theta$ (deg) | $M_*$ ($2\delta=1.5\bar{d}_i$) | $f_{\rm kin} E_{\rm MHD}$ ($1.5\bar{d}_i$) | $f_{\rm kin} E_{\rm MHD}$ ($1.6\bar{d}_i$) | $f_{\rm kin} E_{\rm MHD}$ ($2.0\bar{d}_i$) | $E_{\rm PIC}$ (Fig. 7) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.5 | 53.6 | 0.7311 | 0.0373 | 0.0456 | 0.0699 | 0.0336 |
| 2 | 1.0 | 66.6 | 0.8221 | 0.0215 | 0.0303 | 0.0580 | 0.0264 |
| 3 | 0.0 | 113.3 | 0.9064 | 0.0087 | 0.0171 | 0.0466 | $\approx 0$ |

   The theory reproduces the strict monotonic suppression with decreasing $B_{z0}$ (crucially requiring the full profile integral $I_\perp$ rather than the $\kappa_{\rm prof}=1$ lower bound, because $B_y/B \to 1$ near $B_x=0$ at $B_{z0}=0$) and matches the measured PIC magnitudes within $\sim 10$–$20\%$ at $2\delta \approx 1.5\,\bar{d}_i$ ($\delta \approx 1.01\,d_{i0}$). Moreover, the periodic-box half-length $L_{\max} = 12.8\,d_{i0}$ explains why all three drifting runs plateau once the elongating trailing exhaust hits the periodic island (Swisdak et al. 2003, Sec. 3.2 & 4).

2. **Swisdak et al. (2003) Fig. 10 (rotated planes $\alpha = 0^\circ, \pm 15^\circ$ at $B_{z0}=1.5$, extracted from `recon_rate_rot.eps`) and optimal X-line orientation:**
   - PIC slopes: $E(0^\circ) = 0.0336$, $E(\pm 15^\circ) = 0.0197$ (ratio $0.586$) and $0.0125$–$0.0169$ (ratio $0.372$–$0.503$).
   - At $2\delta = 2.0\,\bar{d}_i$, the theory predicts the observed asymmetric ordering $E(0^\circ) > E(+15^\circ) > E(-15^\circ) > 0$, with $E(+15^\circ)/E(0^\circ) = 0.660$ and $E(-15^\circ)/E(0^\circ) = 0.075$ (full-sheet $I_\perp$) or $0.266$ (reversal-local $I_{\rm loc}$, accounting for the shift of $B_L = 0$ to $u_{\rm rev} = +0.92$ into the low-density wing).
   - Maximizing $E_{\rm MHD}(\alpha)$ shifts the optimal X-line orientation smoothly from $\alpha_{\rm opt} = -0.55^\circ$ (zero drift) to $+2.26^\circ$ ($2\delta = 2.0\bar{d}_i$) and $+4.43^\circ$ ($2\delta = 1.5\bar{d}_i$), moving monotonically toward the geometric bisection angle $\alpha_{\rm bisect} = +6.91^\circ$ predicted by our obliquity theorem.

3. **Swisdak et al. (2010) Heliopause PIC (Fig. 3, $L_x = 51.2\,d_i$, initial width $2\delta = 1\,d_i$):**
   - Location 1 ($\theta = 165^\circ, \Delta\beta \approx 2, b \approx 0.592$): $M_{\rm LB} = 0.070$ ($R/R_0 = 0.995$), monotonic-$\tanh$ $M_{\tanh} = 0.424$ ($R/R_0 = 0.784$), well below the periodic-box threshold $M_{*,c} = 0.831$, consistent with steady fast reconnection ($R_{\rm PIC} \approx 0.06$).
   - Location 2 ($\theta = 130^\circ, \Delta\beta \approx 4, b \approx 0.458$): $M_{\tanh} = 0.739$ ($R/R_0 = 0.345$) and upper-bound $M_{\rm UB} = 0.883$ straddle the finite-box saddle-node threshold $M_{*,c} = 0.836$, consistent with strong suppression ($R_{\rm PIC} \approx 0$) and the highly elongated trailing exhaust visible in Fig. 3(b) of Swisdak et al. (2010).

4. **Beidler & Cassak (2011) Fig. 2 (two-fluid sawtooth shutoff, $B_z = 5, m_i/m_e = 25$, extracted from `evolution6.eps`):**
   - As the pressure gradient convects into the X-line ($t = 140 \to 195$), $E$ remains nearly flat ($0.0654 \to 0.0674$) even as $v_{*e}/v_{\rm out}$ rises rapidly from $0.121$ to $0.962$, followed by an abrupt collapse of $v_{\rm out}$ ($1.827 \to 0.026$) and $E$ at $t = 195$–$200$. This discontinuous shutoff from a finite rate qualitatively matches our fixed-slope/finite-length saddle-node bifurcation when $V_*$ ramps faster than the trailing exhaust can elongate.

5. **Liu & Hesse (2016) high-$\Delta\beta$ PIC ($\beta_1 = 23, \beta_2 = 0.1, \theta = 90.8^\circ$):**
   - 1D pressure balance reduces the drift factor $|u - u^{-1}| = 1.6986$ by a factor of $6.74\times$ relative to Swisdak's small-$\beta$ linear $\frac{1}{2}|\Delta\beta| = 11.4500$. At initial width $2\lambda = 0.74\,d_i$, $M_{\tanh} = 2.925$ (vs. naive linear $15.258$); once exhaust opening widens the sheet to $2\delta \approx 2.5\,d_i$, $M_{\tanh} = 0.866 < 1$ (and $M_{\rm LB} = 0.670$), which together with our gyrotropic slippage shift $V_* \to V_* - V_{\rm slip}$ explains why the $\nabla T$ run sustains steady reconnection at $R \sim 0.05$ with a one-sided jet, whereas the $\nabla n$ run suffers a separate X-line/stagnation-point swallowing instability ($\Delta U_e^* > V_A$) outside our steady fluid closure.

## Sources

All sources below were opened directly from local arXiv LaTeX/PDF/EPS downloads or verified via OpenAlex metadata/abstracts (explicitly noted where paywalled):

1. P. A. Cassak, Y.-H. Liu, and M. A. Shay, *A review of the 0.1 reconnection rate problem*, J. Plasma Phys. **83**, 715830501 (2017). <https://arxiv.org/abs/1708.03449>
2. Y.-H. Liu, M. Hesse, F. Guo, W. Daughton, H. Li, P. A. Cassak, and M. A. Shay, *Why does steady-state magnetic reconnection have a maximum local rate of order 0.1?*, Phys. Rev. Lett. **118**, 085101 (2017). <https://arxiv.org/abs/1611.07859>
3. Y.-H. Liu, M. Hesse, F. Guo, H. Li, and T. K. M. Nakamura, *On the collisionless asymmetric magnetic reconnection rate*, Geophys. Res. Lett. **45**, 3311–3318 (2018). <https://arxiv.org/abs/1711.06708>
4. Y.-H. Liu, M. Hesse, T. C. Li, M. Kuznetsova, A. Le, K. Tummel, J. L. Burch, S. A. Fuselier, and S. Wang, *Orientation and stability of asymmetric magnetic reconnection X line*, J. Geophys. Res. **123**, 4908–4920 (2018). <https://arxiv.org/abs/1805.07774>
5. Y.-H. Liu, M. Hesse, P. A. Cassak, M. A. Shay, S. Wang, and L.-J. Chen, *On the collisionless magnetic reconnection rate with super-Alfvénic shear flows*, Phys. Plasmas **25**, 080701 (2018). <https://arxiv.org/abs/1806.00533>
6. X. Li and Y.-H. Liu, *The effect of thermal pressure on collisionless magnetic reconnection rate*, Astrophys. J. **912**, 152 (2021). <https://arxiv.org/abs/2104.00173>
7. Y.-H. Liu, P. Cassak, X. Li, M. Hesse, S.-C. Lin, and K. Genestreti, *First-principles theory of the rate of magnetic reconnection in magnetospheric and solar plasmas*, Commun. Phys. **5**, 97 (2022). <https://arxiv.org/abs/2203.14268>
8. Y.-H. Liu et al., *Ohm's law, the reconnection rate, and energy conversion in collisionless magnetic reconnection*, Space Sci. Rev. **221**, 16 (2025). <https://arxiv.org/abs/2406.00875>
9. M. Swisdak, B. N. Rogers, J. F. Drake, and M. A. Shay, *Diamagnetic suppression of component magnetic reconnection at the magnetopause*, J. Geophys. Res. **108**(A5), 1218 (2003). <https://arxiv.org/abs/physics/0305021>
10. M. Swisdak, M. Opher, J. F. Drake, and F. Alouani Bibi, *The vector direction of the interstellar magnetic field outside the heliosphere*, Astrophys. J. **710**, 1769–1775 (2010). <https://arxiv.org/abs/1001.0589>
11. M. T. Beidler and P. A. Cassak, *Model for incomplete reconnection in sawtooth crashes*, Phys. Rev. Lett. **107**, 255002 (2011). <https://arxiv.org/abs/1111.0590>
12. C. E. Doss, C. M. Komar, P. A. Cassak, F. D. Wilder, S. Eriksson, and J. F. Drake, *Asymmetric magnetic reconnection with a flow shear and applications to the magnetopause*, J. Geophys. Res. **120**, 7748–7763 (2015). <https://arxiv.org/abs/1509.01575>
13. Y.-H. Liu and M. Hesse, *Suppression of collisionless magnetic reconnection in asymmetric current sheets*, Phys. Plasmas **23**, 060704 (2016). <https://arxiv.org/abs/1602.05118>
14. E. Tassi, F. L. Waelbroeck, and D. Grasso, *Gyrofluid simulations of collisionless reconnection with diamagnetic effects*, J. Phys. Conf. Ser. **260**, 012020 (2010). <https://arxiv.org/abs/1109.0092>
15. K. G. Tanaka, A. Retinò, Y. Asano, M. Fujimoto, I. Shinohara, A. Vaivads, Y. Khotyaintsev, M. André, M. B. Bavassano-Cattaneo, S. C. Buchert, and C. J. Owen, *Effects on magnetic reconnection of a density asymmetry across the current sheet*, Ann. Geophys. **26**, 2471–2483 (2008). <https://doi.org/10.5194/angeo-26-2471-2008>
16. A. Maheshwari et al., *Investigation of the diamagnetic drift condition for the suppression of magnetic reconnection in 3D interlinked reconnection events with magnetic flux pileup*, Astrophys. J. **940**, 177 (2022) [consulted via OpenAlex metadata/abstract]. <https://doi.org/10.3847/1538-4357/ac9405>
17. N. Aunai et al., *Statistical limitations on detecting diamagnetic suppression of reconnection at Earth's magnetopause*, Phys. Rev. Lett. **137**, 165201 (2026) [consulted via OpenAlex metadata/abstract]. <https://doi.org/10.1103/rlxh-smd1>

## Comparison with known results

| Property | Liu et al. (2017, 2018) | Swisdak et al. (2003, 2010) | Doss et al. (2015) / Cassak & Otto (2011) (flow shear) | Present work |
|---|---|---|---|---|
| **Global rate rolloff $R(M_*)$** | Zero drift ($M_*=0$) only | None (binary threshold only) | $R/R_0 = 1 - c_{2,\rm sh} M_{\rm sh}^2$ ($c_{2,\rm sh} = 1$ sym, $0.1131$ at $(0.3,10)$) | Full curve $R_{\rm CS,\max}(b,r,M_*)$; $b=1$: $\approx (1-M_*^2)^{3/2}$ within $0.00926$; $c_2(1,r) = 1.414271$ |
| **Near-threshold scaling** | N/A | Order-unity cutoff $V_* \sim V_A$ | Linear $(1 - M_{\rm sh}/M_{\rm sh,c})$ | $(1 - M_*)^{3/2}$ for $1-M_* \ll b$; crosses over to $\frac{1}{2\sqrt{2}}(1-M_*)$ for $b \ll 1-M_*$ |
| **Effect of asymmetry $(b, r)$** | $\theta_1 \in [18.2^\circ, 21.9^\circ]$, $\theta_2 \to 0^\circ$ | Uses hybrid $V_{A,\rm asym}$ only | Raises $M_{\rm sh,c} = (r+b)/(2\sqrt{rb}) = 2.9734$ at $(0.3,10)$ | Threshold stays $M_* = 1$ (infinite box), but field asymmetry ($b < 1$) mitigates rolloff ($c_2$ drops from $1.414$ to $0.746$ at $(0.1,10)$); density ratio $r$ has zero effect at $b=1$ |
| **Exhaust geometry** | Left–right symmetric ($q=1$) | Qualitative observation of wider leading exhaust | Left–right symmetric in convecting frame | Quantitative $q = L_-/L_+ = S_+/S_- \ge 1$; non-monotonic leading peak $\theta_{1,+}=24.30^\circ$ ($M_*=0.40$), trailing elongation $L_-/\delta \propto (1-M_*)^{-3/2}$ |
| **Finite-system shutoff** | Not modeled | Noted qualitatively as periodic-box artifact | Not modeled | Saddle-node bifurcation at $1-M_{*,c} \simeq 3[2b/(1+b)^2]^{1/3}(\delta/L_{\max})^{2/3}$ with abrupt jump $R_{\rm jump} \simeq 2\delta/L_{\max}$ |
| **Finite-$\beta$ & obliquity** | Low-$\beta$ (extended to sym high-$\beta$ in Li & Liu 2021) | Low-$\beta$ linear $|\Delta\beta| > (2 L_p/d_i)\tan(\theta/2)$; equal-$B_x$ heuristic for orientation | N/A | Nonlinear 1D pressure-balance factor $|u-u^{-1}|$ ($6.74\times$ smaller at $\beta_1=23$), bounds $1 \le \kappa_{\rm prof} \le \sec(\theta/2)$, proof that bisection ($\Delta\phi=0$) minimizes $\mathcal{G}(\theta,\Delta\phi)$ |
| **High-$\Delta\beta$ slippage** | Not modeled | Not modeled | Not modeled | 2D gyrotropic vector identity $V_{\rm slip} = -\frac{c}{en}\partial_z[(P_{e\parallel}-P_{e\perp})B_y/B^2]$ shifting $V_* \to V_* - V_{{\rm slip},+}$ (reconciling Liu & Hesse 2016 $\nabla T$ one-sided jet) |

**Key physical contrast with bulk flow shear (Cassak & Otto 2011; Doss et al. 2015):** Bulk in-plane flow shear opposes opposite sides symmetrically in the X-line frame, keeping left–right exhausts symmetric ($q=1$), yielding linear threshold vanishing with $c_2 = 1$ (symmetric), and pushing the critical shear Mach number above unity in asymmetric sheets ($M_{\rm sh,c} = 2.9734$ at $b=0.3, r=10$). By contrast, diamagnetic drift is unidirectional across the sheet in the X-line frame, breaking left–right exhaust symmetry ($q > 1$), amplifying initial rate loss at $b=1$ ($c_2 = 1.414271 > 1$) through upstream indentation and leading-exhaust magnetic pressure, producing a $3/2$-power threshold vanishing and finite-box saddle-node collapse, and keeping the infinite-system threshold at $M_* = 1$ while field asymmetry mitigates intermediate rolloff.

**Context relative to recent observational work (Aunai et al. 2026; Maheshwari et al. 2022):** Aunai et al. (2026) demonstrated that magnetopause statistical surveys suffer selection bias in the high-$\Delta\beta$, low-$\theta$ regime where slow jets fall below detection limits, while Maheshwari et al. (2022) showed that 3D magnetic flux pileup dynamically alters local $\Delta\beta$. By predicting the full quantitative rate rolloff $R(b, r, \theta, \Delta\beta, 2\delta/\bar{d}_i)$, asymmetric exhaust opening angles $(\theta_{j,+}, \theta_{j,-})$, and finite-length shutoff scaling directly from governing force-balance laws, the present theory supplies sharp, falsifiable predictions (such as the non-monotonic widening of $\theta_{1,+}$ to $24.30^\circ$ near $M_* = 0.40$ and the $3/2$-power rolloff) that can be directly tested in dedicated high-resolution kinetic simulations without observational detection bias.

**Earlier Physics Commons submissions:** A check of `OpenRSI-Foundation/physics-commons` (via the shared issue cache and targeted GitHub API search for `"PC-1307"`) found **zero** prior solution submissions for `PC-1307` / `PC-001307`. All results presented above are new relative to both the published literature and the Physics Commons record.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-148 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
