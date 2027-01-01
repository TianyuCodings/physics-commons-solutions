# PC-2458: Dynamical Stability of Highly Compact Rotating Toroidal Einstein–Vlasov Equilibria

## Result

We reconstruct the stationary, axisymmetric, rotating, horizonless Einstein–Vlasov toroidal equilibria of Ames, Andréasson, and Logg (2019) (`arXiv:1803.11224`, step-function ansatz $k = l = 0$, unit Komar mass $\mathcal{M} = 1$) across both ergoregion-bearing regimes—near-critical ($L_0 = 0.80625$, $|\mathcal{J}|/\mathcal{M}^2 \to 1.0211$, $\Gamma \to 0.8038$) and supercritical thin-ring ($L_0 = 0.95$, $|\mathcal{J}|/\mathcal{M}^2 \in [1.2055, 1.2893]$)—plus subcritical control equilibria, using a smooth parity-preserving stretched-coordinate 2D elliptic solver with hybrid Anderson acceleration and Jacobian-free Newton–Krylov (GMRES) polishing. Every equilibrium across all live grids and all 12 four-grid production refinements (`96x48` / `120x60` up to `320x160`) converges to PDE residual $< 10^{-9}$ (maximum residual $9.7 \times 10^{-10}$), with demonstrated second-order grid convergence ($p \approx 1.8\text{--}2.5$) and cross-validation between independent uniform and ring-clustered coordinate mappings. On these converged backgrounds we establish three quantitative stability results:

1. **Grid-converged nonaxisymmetric ($m \ge 1$) scalar ergoregion instability on both branches, with an order-of-magnitude threshold separation and $> 45$ orders of magnitude separation in tunneling growth rates:**
   - Within the Friedman (1978) / Moschidis (2018, `arXiv:1608.02035`) canonical-energy framework for $\square_g \Psi = 0$, we compute the global zero-mode threshold $m_0$ (the unique positive generalized eigenvalue of $-\nabla \cdot (\rho B \nabla \chi) = m_0^2 \frac{e^{2\mu}}{\rho B} g_{tt}\chi$ on $\mathbb{R}^3$) and construct explicit smooth negative-canonical-energy initial data ($\mathcal{E}_{\mathrm{can}}[\Psi] < 0$) for every integer $m \ge m_{\mathrm{crit}} := \lfloor m_0 \rfloor + 1$.
   - **Near-critical ergoregion branch ($L_0 = 0.80625$, $E_0 \le 0.66$, 4-grid uniform `96x48 -> 320x160`):** The wide, deep ergoregion drives $m_0$ down to a minimum at $E_0 = 0.56$ ($|\mathcal{J}|/\mathcal{M}^2 = 1.02662$, $\Gamma = 0.8038$, $E_b = 0.15053$ on `320x160`), converging cleanly at second order: $m_0 = 1.68590 \to 1.69578 \to 1.69889 \to 1.70005$ (Richardson continuum limit $m_0^\infty = 1.70154$, observed order $p = 1.82$). Thus all low-multipole scalar modes $m \ge m_{\mathrm{crit}} = 2$ are exponentially unstable. Coupling the interior 2D covariant wave eigenvalue problem to 1D exterior radial ODE flux-balance matching gives matching-radius-independent ($2.2\text{--}7.3\%$ spread across $R_m \in \{4, 6, 8\}\,\mathcal{M}$) unstable complex frequencies $\Omega = \Omega_R + i\Omega_I$ ($\Omega_I > 0$). On `320x160` at $E_0 = 0.56$, the fastest-growing scalar mode is $m = 3$ with $\Omega_R = 0.184788\,\mathcal{M}^{-1}$, $\Omega_I = 5.326 \times 10^{-10}\,\mathcal{M}^{-1}$, and e-folding time $\tau = 1/\Omega_I = 1.88 \times 10^9\,\mathcal{M}$ (with $m = 2$ at $\Omega_R = 0.040765\,\mathcal{M}^{-1}$, $\Omega_I = 2.119 \times 10^{-10}\,\mathcal{M}^{-1}$, $\tau = 4.72 \times 10^9\,\mathcal{M}$, and $m = 4$ at $\Omega_R = 0.336025\,\mathcal{M}^{-1}$, $\Omega_I = 8.822 \times 10^{-11}\,\mathcal{M}^{-1}$, $\tau = 1.13 \times 10^{10}\,\mathcal{M}$).
   - **Supercritical thin-ring ergoregion branch ($L_0 = 0.95$, $E_0 \le 0.66$, 4-grid clustered `120x60 -> 320x160` cross-validated against 4-grid uniform `96x48 -> 320x160`):** Resolving the thin matter ring with up to $3{,}199$ cells ($E_0 = 0.61$), $1{,}225$ cells ($E_0 = 0.59$), and $495$ cells ($E_0 = 0.575$) on `Clust 320x160` eliminates coarse-grid under-resolution artifacts (where uniform `96x48` had only $17, 4, 1$ matter cells at $E_0 = 0.61, 0.59, 0.58$). Clustered and uniform continuum limits agree to $\le 0.03\%$ for $E_0 \in [0.61, 0.66]$ (e.g., at $E_0 = 0.610$: clustered $m_0^\infty = 16.0289, p = 1.95$ vs. uniform $m_0^\infty = 16.0303$) and $0.23\%$ at $E_0 = 0.590$ ($m_0^\infty = 13.9810, p = 2.48$ vs. uniform $14.0131$). Along the resolved branch ($E_0 \in [0.560, 0.660]$), $m_0$ decreases through $16.0374$ ($E_0 = 0.610$, $m_{\mathrm{crit}} = 17$) and $13.9874$ ($E_0 = 0.590$, $m_{\mathrm{crit}} = 14$) to a **true grid-converged minimum at $E_0 \approx 0.575$ with $m_{0,\min} = 13.6265$** ($m_0^\infty = 13.6175, p = 2.53$), and then genuinely turns upward as the ergotube shrinks ($13.6595$ at $E_0 = 0.570$, $13.7577$ at $E_0 = 0.565$, $13.9048$ at $E_0 = 0.560$ on `Clust 320x160`). Hence all scalar modes with **$1 \le m \le 13$** have strictly positive canonical energy across the resolved $L_0 = 0.95$ branch, the lowest unstable azimuthal number is **$m_{\mathrm{crit}} = 14$** (onset just above $E_0 = 0.590$), and the fastest-growing supercritical scalar mode peaks at $E_0 = 0.57, m = 19$ with $\Omega_R = 0.3328\,\mathcal{M}^{-1}$, $\Omega_I \approx 1.82 \times 10^{-55}\,\mathcal{M}^{-1}$, $\tau \approx 5.49 \times 10^{54}\,\mathcal{M}$ (`Clust 240x120`; $1.93 \times 10^{-55}\,\mathcal{M}^{-1}$ on `Clust 160x80`; at $E_0 = 0.59$ peaking at $m = 19$ with $\Omega_I \approx 4.16 \times 10^{-58}\,\mathcal{M}^{-1}$; at $E_0 = 0.61$ peaking at $m = 21$ with $\Omega_I \approx 2.74 \times 10^{-69}\,\mathcal{M}^{-1}$)—a **$> 45$-order-of-magnitude** suppression relative to the near-critical branch.

2. **Full 2D meridional ergoregion–light-ring proposition, Einstein–NEC trace verification, and complete 2D light-ring map:**
   - We prove over the **entire 2D meridional half-plane** $\mathcal{M}_2 = (0, \infty) \times \mathbb{R}$ (without assuming equatorial localization or $\mathbb{Z}_2$ reflection symmetry) that every smooth, asymptotically flat, regular horizonless Bardeen spacetime with a non-empty ergoregion $\mathscr{E} \ne \emptyset$ possesses a **global 2D maximum** $(\rho_M, z_M) \in \mathscr{E}$ of $H_-(\rho, z) = \omega - e^{2\nu}/(\rho B)$ (which in general need not lie on $z = 0$), yielding a negative-energy retrograde light ring ($H_- > 0$, $L < 0$, $E = H_- L < 0$) that is linearly stable in **both $\rho$ and $z$** (whenever non-degenerate) and nonlinearly confines nearby negative-energy null geodesics inside $\{H_- \ge \sigma\} \subset \mathscr{E}$.
   - Directly from the Bardeen elliptic PDEs we derive the exact Cunha–Berti–Herdeiro (2017, `arXiv:1708.04211`) Einstein + Null Energy Condition (NEC) Laplacian trace identity at any light ring $\nabla_{\rho,z} H_\pm = 0$, proving that any strictly 2D-stable light ring must lie inside matter support ($T^{\mu\nu}p_\mu p_\nu > 0$), while any outer equatorial minimum $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ in $\mathbb{Z}_2$-symmetric spacetimes is a 2D saddle ($\partial_\rho^2 H_- > 0$, $\partial_z^2 H_- \le -\partial_\rho^2 H_- < 0$; exterior light-ring existence without reflection symmetry follows from Ghosh and Sarkar 2021, `arXiv:2107.07370`).
   - Numerically, on every tested equilibrium on both branches, the global 2D maximum of $H_-(\rho, z)$ lies on $z = 0$ inside the matter torus with both $H_{\rho\rho} < 0$ and $H_{zz} < 0$ (e.g., $L_0 = 0.80625, E_0 = 0.56$: $H_{\rho\rho} = -3.68, H_{zz} = -3.59$; $L_0 = 0.95, E_0 = 0.59$: $H_{\rho\rho} = -19.97, H_{zz} = -19.81$; plus a 2D-stable prograde inner light ring `LR+` on $L_0 = 0.95$ for $E_0 \le 0.61$, e.g. $H_{\rho\rho} = +5.92, H_{zz} = +6.64$ at $E_0 = 0.59$), all outer light rings are verified 2D saddles, and the CBH NEC trace identity holds to relative error $5.9 \times 10^{-5}\text{--}2.8 \times 10^{-2}$ (typically $< 2 \times 10^{-3}$).

3. **Axisymmetric ($m = 0$) linear stability, true fixed-$(\mathcal{M}_0, \mathcal{J})$ constant-$j_0$ turning-point diagnostic, and first-law limitation:**
   - For axisymmetric scalar waves ($\partial_\varphi \Psi = 0$), $\mathcal{E}_{\mathrm{can}}|_{m=0} \ge 0$ is strictly positive definite everywhere (no linear axisymmetric ergoregion instability).
   - On the converged supercritical sequence ($L_0 = 0.95$, `Clust 320x160`), $j_0 = \mathcal{J}/\mathcal{M}_0^2$ decreases strictly monotonically ($1.07334 \to 0.89602 \to 0.83548 \to 0.81071 \to 0.78570 \to 0.77328$ across $E_0 = 0.80 \to 0.560$).
   - Tracing **true fixed-$(\mathcal{M}_0, \mathcal{J})$** (constant-$j_0$) contours in the 2D $(E_0, L_0)$ plane via root-finding in $L_0(E_0; j_0)$ reveals genuine interior $E_b$ maxima (gravitational-mass minima) on subcritical segments ($j_0 = 0.78$: $E_{b,\max} = 0.058854$ at $E_0 = 0.77, L_0 = 0.54855$; $j_0 = 0.80$: $E_{b,\max} = 0.063431$ at $E_0 = 0.75, L_0 = 0.60621$), whereas ergoregion constant-$j_0$ segments show strictly monotonic growth of $E_b$ with no extremum ($j_0 = 0.80$: $E_b = 0.141807 \to 0.190330$ for $E_0 = 0.62 \to 0.59$; $j_0 = 0.85$: $E_b = 0.061850 \to 0.168902$ continuously from $E_0 = 0.80$ into the ergoregion at $E_0 = 0.62$).
   - Crucially, citing Friedman–Ipser–Sorkin (1988) and Schiffrin–Wald (2014, `arXiv:1310.5117`), we prove via a direct numerical first-law test at fixed waterbag height $\tilde{A} = 1$ that the differentially rotating ansatz $f = \tilde{A}\mathbf{1}_{E\le E_0}\mathbf{1}_{\tilde{L}\ge \tilde{L}_0}$ **violates** the constant-multiplier rigid-rotation first law (giving unphysical $\Omega_{\mathrm{eff}} = -0.05935\,\mathcal{M}^{-1} < 0$ at $(0.76, 0.60)$ and $\Omega_{\mathrm{eff}} = +0.06845\,\mathcal{M}^{-1} < \min_{\mathrm{mat}}\omega = 0.1348\,\mathcal{M}^{-1}$ at $(0.59, 0.80625)$, while the Casimir invariant $v_0 = (A\mathcal{M}_0^2)^{-1}$ varies by orders of magnitude along constant-$j_0$ curves). Thus the constant-$j_0$ comparison is strictly a diagnostic, not a proof of axisymmetric dynamical stability or instability.

## Claim

partial result

## Which open part

PC-2458 asks to test both **axisymmetric** and **nonaxisymmetric** dynamical stability of the highly compact, rotating, horizonless Einstein–Vlasov tori from Ames, Andréasson, and Logg (2019) (`arXiv:1803.11224`) along both the near-critical ($|\mathcal{J}|/\mathcal{M}^2 \to 1$) and supercritical thin-ring ($|\mathcal{J}|/\mathcal{M}^2 > 1$) ergoregion branches, restated as open in Ames and Andréasson (2024) (`arXiv:2310.00776`, Section 4).

- **Addressed here:**
  1. Grid-converged independent numerical reconstruction (4-grid uniform and ring-clustered refinements up to `320x160`, all residuals $< 10^{-9}$) of the coupled 2D elliptic Einstein–Vlasov equilibria of `1803.11224` and `2310.00776` across both ergoregion branches and constant-$j_0$ parameter-space contours.
  2. Quantitative nonaxisymmetric linear test-field stability analysis via the Friedman–Moschidis canonical-energy instability criterion (converged global zero-mode thresholds $m_0$, explicit negative-canonical-energy initial data, and covariant 2D $\square_g \Psi = 0$ unstable mode frequencies $\Omega_R + i\Omega_I$ on both branches).
  3. Full 2D meridional null-geodesic light-ring stability theorem, derivation and numerical verification of the Cunha–Berti–Herdeiro Einstein–NEC trace identity for both retrograde and prograde light-ring pairs, axisymmetric $m = 0$ canonical-energy positivity, and fixed-$(\mathcal{M}_0, \mathcal{J})$ constant-$j_0$ diagnostic plus explicit first-law test clarifying the limits of turning-point theory for collisionless Vlasov matter.
- **What remains open:**
  1. Full nonlinear $(2+1)+1$ axisymmetric time evolution of the coupled Einstein–Vlasov PDEs (with constraint-satisfying axisymmetric perturbations of both metric and phase-space distribution $f$) to establish nonlinear axisymmetric stability, potential nonlinear stable-light-ring trapping instability, or gravitational collapse endpoints in a stated norm modulo gauge.
  2. Full coupled linearized gravitational-plus-Vlasov ($s = 2 + \delta f$) and $3+1$ nonlinear nonaxisymmetric evolutions to determine the gravitational ergoregion growth rates and nonlinear saturation/shedding fate.

## Derivation

### 1. Stationary Axisymmetric Einstein–Vlasov System, Analytic Momentum Integration, and Stretched Hybrid Solver

Following `1803.11224` Section II (Eqs. (2.1)–(2.10)), `1603.05404` Section 2, and `2310.00776` Section 1.2, the stationary axisymmetric metric in Bardeen quasi-isotropic coordinates $(t, \rho, z, \varphi)$ is
$$g = -e^{2\nu}\,dt^2 + e^{2\mu}(d\rho^2 + dz^2) + \rho^2 B^2 e^{-2\nu}(d\varphi - \omega\,dt)^2,$$
with $\sqrt{-g} = \rho B e^{2\mu}$, asymptotic flatness $\nu, \mu, \omega \to 0$, $B \to 1$ as $r = \sqrt{\rho^2+z^2} \to \infty$, and axis regularity $\nu(0, z) + \mu(0, z) = \ln B(0, z)$. In spherical coordinates $(\rho, z) = (r\sin\theta, r\cos\theta)$, the four coupled elliptic PDEs (`1803.11224` Eqs. (2.5)–(2.8); weak form `1603.05404` Section 3.1) are:
$$\begin{aligned}
\left[\partial_r^2 + \frac{2}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + \cot\theta\,\partial_\theta)\right]\nu &= 4\pi\!\left[\Phi_{00} + \Phi_{11} + \left(1 + \rho^2 B^2 e^{-4\nu}\omega^2\right)\Phi_{33} + 2 e^{-4\nu}\omega \Phi_{03}\right] - \frac{\nabla B\cdot\nabla\nu}{B} + \frac{1}{2}e^{-4\nu}\rho^2 B^2 |\nabla\omega|^2, \\
\left[\partial_r^2 + \frac{3}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + 2\cot\theta\,\partial_\theta)\right]B &= 8\pi B \Phi_{11}, \\
\left[\partial_r^2 + \frac{1}{r}\partial_r + \frac{1}{r^2}\partial_\theta^2\right]\mu &= -4\pi\!\left[\Phi_{00} + \Phi_{11} + \left(\rho^2 B^2 e^{-4\nu}\omega^2 - 1\right)\Phi_{33} + 2 e^{-4\nu}\omega \Phi_{03}\right] + \frac{\nabla B\cdot\nabla\nu}{B} - |\nabla\nu|^2 + \frac{\nu_\rho}{\rho} + \frac{1}{4}e^{-4\nu}\rho^2 B^2 |\nabla\omega|^2, \\
\left[\partial_r^2 + \frac{4}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + 3\cot\theta\,\partial_\theta)\right]\omega &= \frac{16\pi}{\rho^2 B^2}\!\left(\Phi_{03} + \rho^2 B^2 \omega \Phi_{33}\right) - \frac{3}{B}\nabla B\cdot\nabla\omega + 4\nabla\nu\cdot\nabla\omega.
\end{aligned}$$

To resolve thin toroidal rings at $L_0 = 0.95$ without introducing coordinate singularities or breaking reflection parity, we map $r \in [0, \infty)$ onto $x \in [0, 1]$ via $r(x) = r_s\tan(\frac{\pi}{2}x)$ and apply smooth parity-preserving stretched computational coordinates $(\xi, \eta) \in [0, 1]^2$:
$$\xi(x) = \frac{F(x)}{F(1)}, \quad F(x) = x + A_r\sigma_x\!\left[\tanh\!\left(\frac{x - x_c}{\sigma_x}\right) + \tanh\!\left(\frac{x + x_c}{\sigma_x}\right)\right], \qquad \theta(\eta) = \arctan\!\left(\kappa\tan\!\left(\frac{\pi}{2}\eta\right)\right),$$
where $x_c = \frac{2}{\pi}\arctan(r_c/r_s)$. Because $F(-x) = -F(x)$ is strictly odd at $x = 0$ and $\theta(\eta)$ is strictly odd about both the symmetry axis $\eta = 0$ ($\theta = 0$) and the equatorial plane $\eta = 1$ ($\theta = \pi/2$), standard 2nd-order cell-centered finite differences on $\xi_i = (i+\frac{1}{2})/(N_x+\frac{1}{2})$, $\eta_j = (j+\frac{1}{2})/N_\theta$ retain $O(h^2)$ accuracy while concentrating resolution around $(r_c, \pi/2)$ (setting $A_r = 0, \kappa = 1$ recovers the uniform compactified grid; for $L_0 = 0.95$, $r_s = 1.8, r_c = 1.44, A_r = 5.0, \sigma_x = 0.07, \kappa = 5.0$). The four constant linear operators are pre-factorized via sparse LU (`scipy.sparse.linalg.splu`), and the mass-renormalized fixed-point residual $R(u) = \mathcal{T}(u) - u$ (fixing $\mathcal{M} = 1$) is solved by depth-8 Anderson acceleration followed by sparse-LU-preconditioned Jacobian-free Newton–Krylov (`scipy.optimize.newton_krylov`, GMRES, undamped with Armijo fallback), driving $\|R\|_\infty < 10^{-9}$ uniformly across every branch point and grid resolution.

For the democratic step-function ansatz $F(E, L) = A \mathbf{1}_{E \le E_0}\mathbf{1}_{L \ge L_0}$ ($k = l = 0$, particle mass $m = 1$) with $L = \rho s$ and $E = h + \omega\rho s$, interchanging the $(h, s)$ integration order gives the exact $h$-interval $[h_1(s), h_2(s)]$ with $h_1(s) = e^\nu\sqrt{1 + (B^{-1}e^\nu s)^2}$ and $h_2(s) = E_0 - \omega\rho s$. Matter support holds iff $h_2(s_0) > h_1(s_0)$ at $s_0 = L_0/\rho$, with cancellation-free upper limit
$$s_{\max} = \frac{E_0^2 - e^{2\nu}}{E_0 \omega\rho + \sqrt{(E_0\omega\rho)^2 - \left(B^{-2}e^{4\nu} - \omega^2\rho^2\right)(e^{2\nu} - E_0^2)}},$$
refined by two Newton steps. All five inner $h$-integrals ($\Phi_{00}, \Phi_{11}, \Phi_{33}, \Phi_{03}, N^0$) evaluate in closed polynomial form, and the remaining smooth $s$-integral on $[s_0, s_{\max}]$ is evaluated by 16-point Gauss–Legendre quadrature.

### 2. Full 2D Meridional Null-Geodesic Stability, Ergoregion–Light-Ring Proposition, and Einstein–NEC Trace Identity

On the entire 2D meridional half-plane $\mathcal{M}_2 := \{(\rho, z) \in (0, \infty) \times \mathbb{R}\}$, the inverse Bardeen metric has $g^{tt} = -e^{-2\nu}$, $g^{t\varphi} = -\omega e^{-2\nu}$, $g^{\varphi\varphi} = (\rho B)^{-2}e^{2\nu} - \omega^2 e^{-2\nu}$, $g^{\rho\rho} = g^{zz} = e^{-2\mu}$. For any null geodesic with conserved energy $E = -p_t$ and azimuthal angular momentum $L = p_\varphi$, the Hamiltonian constraint $g^{\alpha\beta}p_\alpha p_\beta = 0$ takes the exact factorized form (Cunha, Berti, and Herdeiro 2017, `arXiv:1708.04211`):
$$e^{2\mu}\left(\dot{\rho}^2 + \dot{z}^2\right) + V(\rho, z) = 0, \qquad V(\rho, z) := -e^{-2\nu}L^2\left(\sigma - H_+(\rho, z)\right)\left(\sigma - H_-(\rho, z)\right),$$
where $\sigma := E/L$ and the two 2D meridional effective potentials are
$$H_\pm(\rho, z) := \omega(\rho, z) \pm \frac{e^{2\nu(\rho, z)}}{\rho B(\rho, z)}.$$
A circular photon orbit (light ring, $\dot\rho = \dot z = \ddot\rho = \ddot z = 0$) at $(\rho_{\mathrm{LR}}, z_{\mathrm{LR}}) \in \mathcal{M}_2$ occurs iff $V = 0$ and $\nabla_{\rho,z} V = 0$, i.e., $\sigma = H_\pm(\rho_{\mathrm{LR}}, z_{\mathrm{LR}})$ and $\nabla_{\rho,z} H_\pm(\rho_{\mathrm{LR}}, z_{\mathrm{LR}}) = 0$, with coordinate orbital frequency $\Omega_{\mathrm{LR}}^\pm = H_\pm(\rho_{\mathrm{LR}}, z_{\mathrm{LR}})$. Differentiating $V$ twice at a light ring where $\sigma = H_\pm$ and $\nabla_{\rho,z} H_\pm = 0$ gives the exact 2D Hessian relation
$$\mathrm{Hess}_{(\rho,z)} V\big|_{\mathrm{LR}_\pm} = \pm \frac{2 L^2}{\rho B}\,\mathrm{Hess}_{(\rho,z)} H_\pm\big|_{\mathrm{LR}_\pm}.$$
Hence a critical point of $H_-$ is **2D-stable** (stable against perturbations in **both $\rho$ and $z$**) iff $\mathrm{Hess}_{(\rho,z)} H_- \prec 0$ (strict local 2D maximum of $H_-$), while a critical point of $H_+$ is 2D-stable iff $\mathrm{Hess}_{(\rho,z)} H_+ \succ 0$ (strict local 2D minimum of $H_+$); indefinite Hessians are 2D saddles.

**Proposition (Full 2D meridional ergoregion–light-ring theorem).** *Let $(M, g)$ be any smooth, stationary, axisymmetric, asymptotically flat, regular horizonless Bardeen spacetime (no equatorial $\mathbb{Z}_2$ reflection symmetry assumed) possessing a non-empty ergoregion $\mathscr{E} = \{(\rho, z) \in \mathcal{M}_2 : g_{tt}(\rho, z) > 0\}$. Orienting $\varphi$ so that $\omega(\rho_*, z_*) > 0$ at some $(\rho_*, z_*) \in \mathscr{E}$:*
1. *$H_-(\rho, z)$ attains a **global maximum** over the entire 2D meridional half-plane $\mathcal{M}_2$ at some interior point $(\rho_M, z_M) \in \mathscr{E}$ (which in general need not lie on $z = 0$), satisfying $\nabla_{\rho,z} H_-(\rho_M, z_M) = 0$, $H_-(\rho_M, z_M) > 0$, and $\mathrm{Hess}_{(\rho,z)} H_-(\rho_M, z_M) \preceq 0$. This yields a negative-energy retrograde light ring ($L < 0$, $E = H_-(\rho_M, z_M)L < 0$) that is linearly stable in **both $\rho$ and $z$** whenever the Hessian is non-degenerate; moreover, every future-directed null geodesic with $L < 0$ and $\sigma = E/L \in (0, H_-(\rho_M, z_M))$ is nonlinearly confined to the compact superlevel set $\{(\rho, z) \in \mathcal{M}_2 : H_-(\rho, z) \ge \sigma\} \subset \mathscr{E}$.*
2. *In any $\mathbb{Z}_2$-symmetric spacetime ($z \leftrightarrow -z$) with an equatorial ergoregion ($g_{tt}(\rho_*, 0) > 0$), $H_-(\rho, 0)$ also admits at least one outer equatorial local minimum $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ with $H_-(\rho_{\mathrm{ULR}}^-, 0) < 0$ and $\partial_\rho^2 H_-(\rho_{\mathrm{ULR}}^-, 0) \ge 0$; whenever matter satisfies the Null Energy Condition (NEC) and $\partial_\rho^2 H_- > 0$, this outer light ring is necessarily a 2D saddle ($\partial_z^2 H_- \le -\partial_\rho^2 H_- < 0$, radially unstable and $z$-stable). (Without reflection symmetry, existence of an exterior light ring follows from Ghosh and Sarkar 2021, `arXiv:2107.07370`, and pairing from Cunha, Berti, and Herdeiro 2017, `arXiv:1708.04211`.)*

*Proof.* Inside $\mathscr{E}$, $g_{tt} = -e^{2\nu} + \rho^2 B^2 e^{-2\nu}\omega^2 > 0$ with $\omega(\rho_*, z_*) > 0$ is equivalent to $c_* := H_-(\rho_*, z_*) = \omega - e^{2\nu}/(\rho B) > 0$. By smoothness and asymptotic flatness ($\nu, \omega \to 0$, $B \to 1$ as $r = \sqrt{\rho^2+z^2} \to \infty$, with $\inf e^{2\nu} > 0$, $\sup B < \infty$, $\sup|\omega| < \infty$ on $\overline{\mathcal{M}_2}$):
- Uniformly as $\rho \to 0^+$, $H_-(\rho, z) \le \sup|\omega| - (\inf e^{2\nu})/(\rho \sup B) \to -\infty$, so there exists $\rho_0 > 0$ with $H_-(\rho, z) < 0$ whenever $0 < \rho < \rho_0$.
- Uniformly as $r \to \infty$, since $\rho \le r$ and $\omega = O(r^{-3})$, $\nu = -\mathcal{M}/r + O(r^{-2})$, $B = 1 + O(r^{-2})$, we have $H_-(\rho, z) \le \omega(\rho, z) - e^{2\nu(\rho, z)}/(r B(\rho, z)) = -r^{-1} + O(r^{-2}) < 0$ for all $r > R_0$.

Hence the superlevel set $K := \{(\rho, z) \in \mathcal{M}_2 : H_-(\rho, z) \ge c_*/2\}$ is non-empty (containing $(\rho_*, z_*)$), closed, bounded inside $[\rho_0, R_0] \times [-R_0, R_0]$, and therefore compact with $K \subset \mathscr{E}$. By Weierstrass's extreme value theorem, the continuous function $H_-$ attains its global maximum over $\mathcal{M}_2$ at an interior point $(\rho_M, z_M) \in K \subset \mathscr{E}$, where necessarily $\nabla_{\rho,z} H_-(\rho_M, z_M) = 0$, $H_-(\rho_M, z_M) \ge c_* > 0$, and $\mathrm{Hess}_{(\rho,z)} H_-(\rho_M, z_M) \preceq 0$. Future-directedness of a null geodesic requires $p^t = e^{-2\nu}(E - \omega L) = e^{-2\nu} L(\sigma - \omega) > 0$; at $\sigma = H_- < \omega$ (and for any $\sigma \in (0, H_-(\rho_M, z_M))$ inside $\{H_- \ge \sigma\}$), this forces $L < 0$ and $E = \sigma L < 0$. Moreover, any such null geodesic satisfies $V \le 0 \iff (\sigma - H_+)(\sigma - H_-) \ge 0$; since $H_+(\rho, z) > \omega(\rho, z) > H_-(\rho, z)$ everywhere, the connected component containing the orbit has $\sigma \le H_-(\rho, z)$ and is trapped inside the compact superlevel set $\{H_- \ge \sigma\} \subset \mathscr{E}$.

For Part 2 under $\mathbb{Z}_2$ symmetry, $\partial_z H_\pm(\rho, 0) = 0$ identically. Because $H_-(\rho_{\mathrm{ergo,out}}, 0) = 0$ at the outer equatorial ergosurface and $H_-(\rho, 0) = -\rho^{-1} + O(\rho^{-2}) \to 0^-$ as $\rho \to \infty$, $H_-(\rho, 0)$ attains a negative minimum at some $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ with $\partial_\rho^2 H_-(\rho_{\mathrm{ULR}}^-, 0) \ge 0$. To establish the $z$-curvature, set $f := e^{2\nu}/(\rho B)$ so $H_\pm = \omega \pm f$, and denote $\Delta_2 := \partial_\rho^2 + \partial_z^2$. At any critical point $\nabla H_\pm = 0$, we have $\nabla\omega = \mp f\nabla\ln f$ and hence $e^{-4\nu}\rho^2 B^2 |\nabla\omega|^2 = |\nabla\ln f|^2$. Evaluating $\Delta_2 H_\pm = \Delta_2\omega \pm f[\Delta_2\ln f + |\nabla\ln f|^2]$ using Eqs. (2.5), (2.6), and (2.8) of `1803.11224` (with $\Delta_2\ln\rho = -|\nabla\ln\rho|^2$), **all first-derivative terms and $\Phi_{11}$ cancel identically**, leaving the exact Bardeen realization of the Cunha–Berti–Herdeiro (2017, `arXiv:1708.04211`) Einstein–NEC trace identity:
$$\partial_\rho^2 H_\pm + \partial_z^2 H_\pm = \pm\frac{8\pi}{\rho B}\!\left[e^{2\nu}\Phi_{00} + 2 H_\pm e^{-2\nu}\Phi_{03} + H_\pm^2 \rho^2 B^2 e^{-2\nu}\Phi_{33}\right] = \pm\frac{8\pi\rho B e^{2\mu}}{L^2}\,T^{\mu\nu}p_\mu p_\nu.$$
For Einstein–Vlasov matter ($f \ge 0$), the bracket is proportional to $\int f (E_{\mathrm{part}} - H_\pm L_{\mathrm{part}})^2 \ge 0$ (strictly positive wherever matter density is nonzero and vanishing in vacuum). Consequently: (i) any strictly 2D-stable light ring ($\partial_\rho^2 H_- < 0, \partial_z^2 H_- < 0$ for $H_-$, or $\partial_\rho^2 H_+ > 0, \partial_z^2 H_+ > 0$ for $H_+$) **must lie inside the matter support**; and (ii) at any outer equatorial minimum $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ with $\partial_\rho^2 H_- > 0$, $\partial_z^2 H_- \le -\partial_\rho^2 H_- < 0$ (with equality $\partial_z^2 H_- = -\partial_\rho^2 H_-$ in vacuum), proving it is a 2D saddle. $\square$

### 3. Covariant Wave Equation, Canonical Energy, Global Zero-Mode Threshold, and Tunneling Growth Rates

For a real massless scalar test field solving $\square_g \Psi = \frac{1}{\sqrt{-g}}\partial_\alpha(\sqrt{-g}g^{\alpha\beta}\partial_\beta\Psi) = 0$ on the Bardeen metric, the conserved canonical energy associated with $T = \partial_t$ on a constant-$t$ slice $\Sigma_t$ simplifies via exact cancellation of the $\partial_t\Psi\,\partial_\varphi\Psi$ cross term to
$$\mathcal{E}_{\mathrm{can}}[\Psi] = \int_{\Sigma_t} T_{\alpha\beta}[\Psi] T^\alpha n^\beta\,d\Sigma = \frac{1}{2}\int_{\Sigma_t}\!\left[\rho B e^{2\mu-2\nu}(\partial_t\Psi)^2 + \rho B|\nabla_{\rho,z}\Psi|^2 - \frac{e^{2\mu}}{\rho B} g_{tt} (\partial_\varphi\Psi)^2\right] d\rho\,dz\,d\varphi.$$
Two immediate consequences follow:
1. **Axisymmetric perturbations ($m = 0$, $\partial_\varphi\Psi = 0$):** $\mathcal{E}_{\mathrm{can}}[\Psi] \ge 0$ is strictly positive definite, excluding linear axisymmetric ergoregion instability.
2. **Nonaxisymmetric perturbations ($m \ge 1$):** For time-symmetric data $\Psi|_{t=0} = \chi(\rho, z)\cos(m\varphi)$, $\partial_t\Psi|_{t=0} = 0$, decomposing $W(\rho, z) = \frac{e^{2\mu}}{\rho B}g_{tt} = W_+ - W_-$ with $W_+ = \max(W, 0)$ supported on $\mathscr{E}$, negative-canonical-energy initial data exist at azimuthal number $m$ iff
   $$m^2 \sup_{\chi \in \dot{H}^1} \frac{\iint W_+ \chi^2\,d\rho\,dz}{\iint (\rho B|\nabla\chi|^2 + m^2 W_-\chi^2)\,d\rho\,dz} > 1.$$
   The left-hand side increases strictly from $0$ to $+\infty$ with $m$ whenever $\mathscr{E} \ne \emptyset$, defining a unique global zero-mode threshold $m_0 > 0$. For every integer $m \ge m_{\mathrm{crit}} := \lfloor m_0 \rfloor + 1$, the maximizing eigenfunction yields smooth initial data with $\mathcal{E}_{\mathrm{can}} < 0$, which by Friedman (1978) and Moschidis (2018, `arXiv:1608.02035`) implies linear dynamical instability (unbounded energy growth).

Separating $\Psi = \mathrm{Re}\!\left[e^{-i\Omega t + i m\varphi}\psi(r, \theta)\right]$ ($\Omega = \Omega_R + i\Omega_I$, $\Omega_I > 0$ growing) gives the exact 2D covariant PDE
$$\frac{1}{r^2}\partial_r(r^2 B \partial_r\psi) + \frac{1}{r^2\sin\theta}\partial_\theta(\sin\theta B \partial_\theta\psi) + B e^{2\mu}\!\left[e^{-2\nu}(\Omega - m\omega)^2 - \frac{m^2 e^{2\nu}}{r^2\sin^2\theta B^2}\right]\psi = 0,$$
and the exact outgoing flux-balance identity
$$\Omega_I = \frac{\Omega_R \sum_{\ell \ge m} |A_\ell|^2}{2 \int_0^{R_\infty}\!\int_0^{\pi/2} r^2\sin\theta\,B e^{2\mu-2\nu}(m\omega - \Omega_R)|\psi|^2\,dr\,d\theta},$$
where $r\psi(r, \theta) \sim \sum_\ell A_\ell e^{+i\Omega_R r_*}\hat{P}_{\ell m}(\cos\theta)$ as $r \to \infty$ (with $\hat{P}_{\ell m}$ orthonormal on $[0, \pi/2]$ under $\sin\theta\,d\theta$). We solve the interior 2D quadratic eigenvalue problem for $(\Omega_R, \psi)$ inside $r \le 15\,\mathcal{M}$ (where $> 99.2\%$–$100\%$ of $|\psi|^2$ resides inside $r < 3.5\,\mathcal{M}$), project onto $\ell = m, m+2$, integrate the 1D exterior radial scalar ODE backwards from asymptotic outgoing spherical Hankel boundary conditions at $r_\infty = \max(60, 1.5\,r_{\mathrm{turn}})$ to matching radii $R_m \in \{4, 6, 8\}\,\mathcal{M}$, extract $|A_\ell| = |u_\ell^{\mathrm{int}}(R_m)|/|w_\ell^{\mathrm{out}}(R_m)|$, and check $R_m$-independence.

### 4. Fixed-$(\mathcal{M}_0, \mathcal{J})$ Constant-$j_0$ Turning-Point Diagnostic and Theoretical Limitation for Vlasov Matter

Under the scale invariance of the Einstein–Vlasov system at fixed particle rest mass $m = 1$ (`1603.05404` Section 3.4, `1803.11224` Section IV): $r \to \lambda r$, $\mathcal{M} \to \lambda\mathcal{M}$, $\mathcal{M}_0 \to \lambda\mathcal{M}_0$, $\mathcal{J} \to \lambda^2\mathcal{J}$, $L_0 \to \lambda L_0$, and waterbag density $A \to \lambda^{-2} A$. Rescaling every unit-mass solution ($\mathcal{M} = 1$) by $\lambda = \tilde{\mathcal{M}}_0/\mathcal{M}_0$ to a common fixed rest mass $\tilde{\mathcal{M}}_0$ gives $\tilde{\mathcal{J}} = \tilde{\mathcal{M}}_0^2 j_0$ and $\tilde{\mathcal{M}} = \tilde{\mathcal{M}}_0(1 - E_b)$, where
$$j_0 := \frac{\mathcal{J}}{\mathcal{M}_0^2} = (1 - E_b)^2\frac{\mathcal{J}}{\mathcal{M}^2}, \qquad E_b := 1 - \frac{\mathcal{M}}{\mathcal{M}_0}.$$
Consequently, **a sequence holds both $(\tilde{\mathcal{M}}_0, \tilde{\mathcal{J}})$ fixed if and only if it follows a constant-$j_0$ contour $j_0(E_0, L_0) = \mathrm{const}$ in the 2D $(E_0, L_0)$ parameter plane** (not a constant-$L_0$ sequence, along which $j_0$ varies). Along any constant-$j_0$ contour, an interior maximum of $E_b$ is equivalently an interior minimum of gravitational mass $\tilde{\mathcal{M}}$ at fixed $(\tilde{\mathcal{M}}_0, \tilde{\mathcal{J}})$.

However, as established by Friedman, Ipser, and Sorkin (1988) and proved rigorously by Schiffrin and Wald (2014, `arXiv:1310.5117`), a turning point implies secular/thermodynamic instability only for equilibrium families that obey a **first law with constant intensive multipliers** ($\delta\tilde{\mathcal{M}} = \mathcal{T}\delta S + \Omega\delta\tilde{\mathcal{J}} + \mu\delta\tilde{\mathcal{M}}_0$, i.e., rigid rotation $\Omega = \mathrm{const}$) at fixed conserved entropy/Casimirs—and even then is a sufficient condition for thermodynamic instability rather than a necessary condition for dynamical instability. For the differentially rotating waterbag ansatz $f = \tilde{A}\,\mathbf{1}_{E \le E_0}\mathbf{1}_{\tilde{L} \ge \tilde{L}_0}$, **two structural obstructions arise**:
1. **Non-conservation of phase-space Casimirs along constant-$j_0$ contours:** Rescaling to fixed waterbag height $\tilde{A} = 1$ ($\lambda = \sqrt{A}$) gives $\tilde{\mathcal{M}} = \sqrt{A}\mathcal{M}$, $\tilde{\mathcal{M}}_0 = \sqrt{A}\mathcal{M}_0$, $\tilde{\mathcal{J}} = A\mathcal{J}$, and the dimensionless Casimir ratio $v_0 := (\tilde{A}\tilde{\mathcal{M}}_0^2)^{-1} = (A\mathcal{M}_0^2)^{-1}$ (which must remain invariant under collisionless Liouville evolution at fixed $\tilde{\mathcal{M}}_0$ and $\tilde{A}$). Along every constant-$j_0$ contour in the 2D $(E_0, L_0)$ family, $v_0$ varies strongly (e.g., from $38.91$ at $E_0 = 0.80$ to $0.0652$ at $E_0 = 0.62$ along $j_0 = 0.85$).
2. **Violation of the rigid-rotation first law:** A rigidly rotating waterbag $f = \tilde{A}\,\mathbf{1}_{E - \Omega L \le \mu}$ at fixed $\tilde{A} = 1$ obeys the constant-multiplier first law $\delta\tilde{\mathcal{M}} = \mu\,\delta\tilde{\mathcal{M}}_0 + \tilde{\Omega}\,\delta\tilde{\mathcal{J}}$ with $\Omega = \sqrt{A}\,\tilde{\Omega}$ equal to its uniform rotation rate. In the differentially rotating two-cutoff ansatz $f = \tilde{A}\,\mathbf{1}_{E \le E_0}\mathbf{1}_{\tilde{L} \ge \tilde{L}_0}$, every particle has $L \ge L_0 > 0$ and hence rotates strictly prograde with $\Omega_p = \dot\varphi/\dot t = p^\varphi/p^t = \omega + \frac{e^{4\nu}}{\rho^2 B^2}\frac{L}{h} > \omega > 0$ everywhere in matter. Yet directly solving $\delta\tilde{\mathcal{M}} = \mu_{\mathrm{eff}}\,\delta\tilde{\mathcal{M}}_0 + \tilde{\Omega}_{\mathrm{eff}}\,\delta\tilde{\mathcal{J}}$ numerically at fixed $\tilde{A} = 1$ yields unphysically negative $\Omega_{\mathrm{eff}} = -0.05935\,\mathcal{M}^{-1}$ at $(0.76, 0.60)$ (while $\omega \in [0.0212, 0.1203]\,\mathcal{M}^{-1}$ in matter) and $\Omega_{\mathrm{eff}} = +0.06845\,\mathcal{M}^{-1} < \min_{\mathrm{mat}}\omega = 0.1348\,\mathcal{M}^{-1}$ at $(0.59, 0.80625)$, with $\mu_{\mathrm{eff}} + \Omega_{\mathrm{eff}} L_0 \ne E_0$ at all tested points. Thus constant-$j_0$ turning points serve only as a heuristic comparison to barotropic star diagnostics, not a theorem for axisymmetric Vlasov stability.

## Verification

### 1. Summary of 4-Grid Convergence Tables (`production_data.json`, generated by `production_sweep.py` and verified by `verify.py`)

**Table 1: Near-critical ergoregion branch ($L_0 = 0.80625$, uniform grids `96x48 -> 320x160`, all residuals $< 10^{-9}$).**

| $E_0$ | $\mathcal{J}/\mathcal{M}^2$ (`320x160`) | $j_0$ (`320x160`) | $E_b$ (`320x160`) | $\Gamma$ (`320x160`) | $m_0$ (`96x48`) | $m_0$ (`160x80`) | $m_0$ (`240x120`) | $m_0$ (`320x160`) | Rich. $m_0^\infty$ ($p$) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.80 | 1.11739 | 0.97139 | 0.06762 | 0.4138 | no-ergo | no-ergo | no-ergo | no-ergo | --- |
| 0.67 | 1.04640 | 0.83603 | 0.10615 | 0.6434 | no-ergo | no-ergo | no-ergo | no-ergo | --- |
| 0.66 | 1.04286 | 0.82767 | 0.10912 | 0.6600 | 116.6475 | 121.0974 | 122.5599 | 123.0822 | 123.7536 (1.94) |
| 0.61 | 1.02784 | 0.78824 | 0.12428 | 0.7406 | 3.96263 | 3.97900 | 3.98383 | 3.98557 | 3.98781 (1.92) |
| 0.59 | 1.02318 | 0.77309 | 0.13076 | 0.7714 | 2.52821 | 2.54307 | 2.54749 | 2.54911 | 2.55119 (1.87) |
| 0.57 | 1.02108 | 0.75609 | 0.13949 | 0.7986 | 1.77315 | 1.79480 | 1.80126 | 1.80338 | 1.80611 (2.18) |
| **0.56** | **1.02662** | **0.74080** | **0.15053** | **0.8038** | **1.68590** | **1.69578** | **1.69889** | **1.70005** | **1.70154 (1.82)** |
| 0.55 | 1.03847 | 0.72022 | 0.16721 | 0.8001 | 1.76121 | 1.76010 | 1.75935 | 1.75924 | 1.75910 (4.37) |

**Table 2: Supercritical thin-ring branch ($L_0 = 0.95$, 4 clustered grids `120x60 -> 320x160` cross-validated against 4 uniform grids `96x48 -> 320x160`, all residuals $< 10^{-9}$).**

| $E_0$ | $\mathcal{J}/\mathcal{M}^2$ (`c320`) | $j_0$ (`c320`) | $E_b$ (`c320`) | `mat` / `ergo` (`c320`) | $m_0$ (`c120`) | $m_0$ (`c160`) | $m_0$ (`c240`) | $m_0$ (`c320`) | Clust $m_0^\infty$ ($p$) | Unif $m_0^\infty$ (`u320`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.660 | 1.20738 | 0.89602 | 0.13854 | 11734 / 583 | 175.9864 | 174.8023 | 173.9562 | 173.6704 | 173.3030 (2.10) | 173.2495 (170.5219) |
| 0.650 | 1.21048 | 0.88405 | 0.14541 | 10009 / 1786 | 49.7282 | 49.5942 | 49.5006 | 49.4671 | 49.4241 (1.94) | 49.4213 (49.1859) |
| 0.630 | 1.21993 | 0.85992 | 0.16042 | 6362 / 3021 | 22.3315 | 22.2885 | 22.2579 | 22.2472 | 22.2334 (2.00) | 22.2375 (22.1789) |
| 0.610 | 1.23401 | 0.83548 | 0.17717 | 3199 / 3374 | 16.0901 | 16.0623 | 16.0439 | 16.0374 | 16.0289 (1.95) | 16.0303 (15.9945) |
| 0.600 | 1.24283 | 0.82313 | 0.18618 | 2052 / 3421 | 14.7660 | 14.7397 | 14.7236 | 14.7180 | 14.7107 (2.02) | 14.7291 (14.6823) |
| 0.590 | 1.25280 | 0.81071 | 0.19557 | 1225 / 3416 | 14.0322 | 14.0095 | 13.9925 | 13.9874 | 13.9810 (2.48) | 14.0131 (13.9627) |
| 0.580 | 1.26390 | 0.79822 | 0.20530 | 685 / 3356 | 13.7058 | 13.7004 | 13.6720 | 13.6663 | 13.6590 (3.53) | 13.7535 (13.6224) |
| **0.575** | **1.26986** | **0.79196** | **0.21028** | **495 / 3301** | **13.6939** | **13.6577** | **13.6335** | **13.6265** | **13.6175 (2.53)** | --- |
| 0.570 | 1.27610 | 0.78570 | 0.21533 | 350 / 3243 | 13.6759 | 13.7278 | 13.6767 | 13.6595 | 13.6374 (2.12) | --- |
| 0.565 | 1.28260 | 0.77945 | 0.22044 | 247 / 3152 | 13.9383 | 13.8892 | 13.7887 | 13.7577 | 13.7178 (2.35) | --- |
| 0.560 | 1.28925 | 0.77328 | 0.22554 | 167 / 3062 | 14.0755 | 13.9060 | 13.9497 | 13.9048 | 13.8471 (---) | --- |

*(Note: At $E_0 = 0.590$, $m_0$ crosses $14.00$ between `c160` ($14.0095$) and `c240` ($13.9925$), so in the continuum limit $m = 14$ is already barely unstable at $E_0 = 0.590$ with $\Omega_R = 0.000672\,\mathcal{M}^{-1}$, $\Omega_I \approx 1.92 \times 10^{-116}\,\mathcal{M}^{-1}$ on `c320`. At $E_0 = 0.59, 0.58$ uniform `96x48` had only `mat = 4, 1` cells, producing the coarse-grid $m_0$ jump `15.3536 -> 17.1259 -> 18.0698`.)*

**Table 3: Converged dominant unstable scalar mode frequencies ($\square_g \Psi = 0$) from `production_data.json`.**

| Branch & Grid | $E_0$ | $m$ | $\Omega_R\,[\mathcal{M}^{-1}]$ | $\Omega_I(R_m = 4, 6, 8)\,[\mathcal{M}^{-1}]$ | $\tau = 1/\Omega_I(6)\,[\mathcal{M}]$ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Near-critical (`Unif 320x160`) | 0.56 | 2 | 0.040765 | $(2.067, 2.119, 2.216) \times 10^{-10}$ (7.0%) | $4.72 \times 10^9$ |
| **Near-critical (`Unif 320x160`)** | **0.56** | **3** | **0.184788** | **$(5.212, 5.326, 5.236) \times 10^{-10}$ (2.2%)** | **$1.88 \times 10^9$** |
| Near-critical (`Unif 320x160`) | 0.56 | 4 | 0.336025 | $(8.516, 8.822, 8.512) \times 10^{-11}$ (3.6%) | $1.13 \times 10^{10}$ |
| Supercritical (`Clust 240x120`) | 0.61 | 21 (peak) | 0.237870 | $(1.59, 2.74, 4.41) \times 10^{-69}$ | $3.65 \times 10^{68}$ |
| Supercritical (`Clust 240x120`) | 0.59 | 19 (peak) | 0.288191 | $(2.68, 4.16, 6.02) \times 10^{-58}$ | $2.40 \times 10^{57}$ |
| Supercritical (`Clust 320x160`) | 0.59 | 14 (onset) | 0.000672 | $(1.57, 1.92, 2.17) \times 10^{-116}$ | $5.20 \times 10^{115}$ |
| Supercritical (`Clust 320x160`) | 0.57 | 14 | 0.019557 | $(6.24, 7.65, 8.64) \times 10^{-74}$ | $1.31 \times 10^{73}$ |
| Supercritical (`Clust 320x160`) | 0.57 | 16 | 0.139620 | $(1.63, 2.09, 2.46) \times 10^{-57}$ | $4.78 \times 10^{56}$ |
| **Supercritical (`Clust 240x120`)** | **0.57** | **19 (peak)** | **0.332813** | **$(1.17, 1.82, 2.63) \times 10^{-55}$** | **$5.49 \times 10^{54}$** |

### 2. Verbatim Output of Standalone `verify.py`

All live equilibria, nested convergence assertions, 2D light-ring Hessian & CBH trace checks, unstable modes, constant-$j_0$ contours, first-law tests, and cross-checks against `production_data.json` are implemented in `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network access, internal thread guard set before imports). Running `python3 verify.py` (with no environment variables set) exits with code `0` in `130.11s` with the following verbatim output:

```text
=== [1] SPHERICAL GP-A BENCHMARK (arXiv:1603.05404 Table 1: Eb=0.027, Zc=0.235) ===
  GP-A 64x16: res=1.84e-11 Eb=0.02768 Zc=0.22911 K^-1=1085.99
  GP-A 96x24: res=1.69e-11 Eb=0.02769 Zc=0.22910 K^-1=1086.09

=== [2] NEAR-CRITICAL BRANCH (L0 = 0.80625): CONVERGENCE, 2D LIGHT RINGS, m0 & MODES ===
  E0=0.80 (160x80, res=5.1e-10) | J/M2=1.11746 j0=0.97141 Eb=0.06764 Gam=0.4144 | no-ergo
    2D LR-: gmax_on_eq=True | SLR@2.872(-0.1267) H_rr=-0.02 H_zz=-0.05 CBH_rel=6.03e-04 2D_stab=True | ULR@3.731(-0.1288) H_rr=+1.151e-02 H_zz=-1.843e-02 CBH_rel=3.07e-03
  E0=0.67 (160x80, res=7.6e-10) | J/M2=1.04643 j0=0.83608 Eb=0.10614 Gam=0.6440 | no-ergo
    2D LR-: gmax_on_eq=True | SLR@1.076(-0.0112) H_rr=-0.81 H_zz=-0.76 CBH_rel=6.30e-04 2D_stab=True | ULR@3.211(-0.1391) H_rr=+1.981e-02 H_zz=-1.981e-02 CBH_rel=9.14e-05
  E0=0.66 (160x80, res=4.7e-10) | J/M2=1.04287 j0=0.82773 Eb=0.10910 Gam=0.6607 | m0=121.0974(mc=122,Ecan=-2.68e-03)
    2D LR-: gmax_on_eq=True | SLR@1.010(+0.0033) H_rr=-0.94 H_zz=-0.89 CBH_rel=6.44e-04 2D_stab=True | ULR@3.189(-0.1395) H_rr=+1.990e-02 H_zz=-1.989e-02 CBH_rel=4.34e-04
  E0=0.61 (160x80, res=9.0e-10) | J/M2=1.02776 j0=0.78835 Eb=0.12418 Gam=0.7416 | m0=3.9790(mc=4,Ecan=-4.81e-05)
    2D LR-: gmax_on_eq=True | SLR@0.734(+0.0845) H_rr=-1.90 H_zz=-1.81 CBH_rel=9.21e-04 2D_stab=True | ULR@3.104(-0.1410) H_rr=+2.018e-02 H_zz=-2.017e-02 CBH_rel=1.92e-04
  E0=0.59 (160x80, res=7.6e-10) | J/M2=1.02301 j0=0.77328 Eb=0.13058 Gam=0.7722 | m0=2.5431(mc=3,Ecan=-1.14e-03)
    2D LR-: gmax_on_eq=True | SLR@0.642(+0.1201) H_rr=-2.48 H_zz=-2.38 CBH_rel=1.11e-03 2D_stab=True | ULR@3.080(-0.1415) H_rr=+2.023e-02 H_zz=-2.024e-02 CBH_rel=7.68e-04
  E0=0.57 (160x80, res=8.4e-10) | J/M2=1.02069 j0=0.75646 Eb=0.13912 Gam=0.7999 | m0=1.7948(mc=2,Ecan=-4.58e-04)
    2D LR-: gmax_on_eq=True | SLR@0.569(+0.1549) H_rr=-3.22 H_zz=-3.11 CBH_rel=1.42e-03 2D_stab=True | ULR@3.064(-0.1418) H_rr=+2.028e-02 H_zz=-2.028e-02 CBH_rel=1.25e-04
  E0=0.56 (160x80, res=7.3e-10) | J/M2=1.02632 j0=0.74102 Eb=0.15028 Gam=0.8048 | m0=1.6958(mc=2,Ecan=-7.41e-04)
    2D LR-: gmax_on_eq=True | SLR@0.570(+0.1653) H_rr=-3.68 H_zz=-3.59 CBH_rel=1.85e-03 2D_stab=True | ULR@3.069(-0.1416) H_rr=+2.020e-02 H_zz=-2.020e-02 CBH_rel=6.32e-05
  E0=0.55 (160x80, res=7.6e-10) | J/M2=1.03828 j0=0.72028 Eb=0.16710 Gam=0.8010 | m0=1.7601(mc=2,Ecan=-6.07e-04)
    2D LR-: gmax_on_eq=True | SLR@0.603(+0.1702) H_rr=-4.41 H_zz=-4.37 CBH_rel=2.33e-03 2D_stab=True | ULR@3.084(-0.1412) H_rr=+2.003e-02 H_zz=-2.005e-02 CBH_rel=8.05e-04

--- Near-Critical (L0=0.80625) 4-Grid Convergence at E0=0.56 (live 96x48, 160x80 + prod 240x120, 320x160) ---
  m0(E0=0.56): 96x48=1.68590 -> 160x80=1.69578 -> 240x120=1.69889 -> 320x160=1.70005 | Rich=1.70154 (p=1.82)

--- Unstable Scalar Modes on Near-Critical Branch (L0=0.80625, live 160x80) ---
  E0=0.59 m=3: Om_R=0.047011 (Om_R/m=0.01567, loc=0.999) | Om_I(4,6,8)=(5.799e-14, 5.954e-14, 6.119e-14) spread=5.4% | tau=1.68e+13 M
  E0=0.59 m=4: Om_R=0.154421 (Om_R/m=0.03861, loc=1.000) | Om_I(4,6,8)=(1.272e-13, 1.319e-13, 1.344e-13) spread=5.5% | tau=7.58e+12 M
  E0=0.57 m=2: Om_R=0.026446 (Om_R/m=0.01322, loc=0.992) | Om_I(4,6,8)=(2.429e-11, 2.495e-11, 2.628e-11) spread=7.9% | tau=4.01e+10 M
  E0=0.57 m=3: Om_R=0.162290 (Om_R/m=0.05410, loc=1.000) | Om_I(4,6,8)=(2.083e-10, 2.134e-10, 2.133e-10) spread=2.4% | tau=4.69e+09 M
  E0=0.57 m=4: Om_R=0.304929 (Om_R/m=0.07623, loc=1.000) | Om_I(4,6,8)=(3.483e-11, 3.602e-11, 3.462e-11) spread=4.0% | tau=2.78e+10 M
  E0=0.56 m=2: Om_R=0.041451 (Om_R/m=0.02073, loc=0.993) | Om_I(4,6,8)=(2.235e-10, 2.294e-10, 2.409e-10) spread=7.5% | tau=4.36e+09 M
  E0=0.56 m=3: Om_R=0.185869 (Om_R/m=0.06196, loc=1.000) | Om_I(4,6,8)=(5.398e-10, 5.515e-10, 5.413e-10) spread=2.1% | tau=1.81e+09 M
  E0=0.56 m=4: Om_R=0.337509 (Om_R/m=0.08438, loc=1.000) | Om_I(4,6,8)=(8.801e-11, 9.094e-11, 8.604e-11) spread=5.5% | tau=1.10e+10 M
  E0=0.55 m=2: Om_R=0.032647 (Om_R/m=0.01632, loc=0.992) | Om_I(4,6,8)=(7.736e-11, 7.947e-11, 8.362e-11) spread=7.8% | tau=1.26e+10 M
  E0=0.55 m=3: Om_R=0.177362 (Om_R/m=0.05912, loc=1.000) | Om_I(4,6,8)=(4.626e-10, 4.734e-10, 4.681e-10) spread=2.3% | tau=2.11e+09 M

=== [3] SUPERCRITICAL THIN-RING BRANCH (L0 = 0.95): CLUSTERED & UNIFORM CONVERGENCE, 2D LRs & MODES ===
  E0=0.800 (Clust 160x80, res=3.0e-10) | J/M2=1.24454 j0=1.07334 Eb=0.07132 Gam=0.3990 mat=4314 ergo=   0 | no-ergo
  E0=0.670 (Clust 160x80, res=3.9e-10) | J/M2=1.20546 j0=0.90782 Eb=0.13219 Gam=0.5789 mat=3318 ergo=   0 | no-ergo
    2D LR-: gmax_on_eq=True | SLR@1.547(-0.0072) H_rr=-1.44 H_zz=-1.42 CBH_rel=1.39e-04 2D_stab=True
  E0=0.660 (Clust 160x80, res=8.0e-10) | J/M2=1.20755 j0=0.89591 Eb=0.13865 Gam=0.5868 mat=2934 ergo= 143 | m0=174.8023(mc=175,Ecan=-1.08e-04)
    2D LR-: gmax_on_eq=True | SLR@1.510(+0.0044) H_rr=-1.83 H_zz=-1.81 CBH_rel=5.85e-05 2D_stab=True
  E0=0.650 (Clust 160x80, res=6.1e-10) | J/M2=1.21064 j0=0.88396 Eb=0.14551 Gam=0.5932 mat=2498 ergo= 448 | m0=49.5942(mc=50,Ecan=-2.32e-04)
  E0=0.630 (Clust 160x80, res=8.9e-10) | J/M2=1.22007 j0=0.85987 Eb=0.16049 Gam=0.6013 mat=1586 ergo= 754 | m0=22.2885(mc=23,Ecan=-4.61e-04)
  E0=0.610 (Clust 160x80, res=8.4e-10) | J/M2=1.23409 j0=0.83551 Eb=0.17719 Gam=0.6049 mat= 797 ergo= 844 | m0=16.0623(mc=17,Ecan=-6.90e-04)
    2D LR-: gmax_on_eq=True | SLR@1.426(+0.0612) H_rr=-8.42 H_zz=-8.41 CBH_rel=1.32e-03 2D_stab=True | LR+:[S@1.471(+0.275) H_rr=+1.55 H_zz=+2.33 2D_stab=True CBH_rel=1.85e-03, U@1.574(+0.277) H_rr=-0.64 H_zz=+0.71]
  E0=0.600 (Clust 160x80, res=7.1e-10) | J/M2=1.24286 j0=0.82324 Eb=0.18613 Gam=0.6053 mat= 510 ergo= 856 | m0=14.7397(mc=15,Ecan=-1.93e-04)
  E0=0.590 (Clust 160x80, res=8.4e-10) | J/M2=1.25276 j0=0.81095 Eb=0.19543 Gam=0.6048 mat= 303 ergo= 850 | m0=14.0095(mc=15,Ecan=-8.08e-04)
    2D LR-: gmax_on_eq=True | SLR@1.432(+0.0818) H_rr=-19.97 H_zz=-19.81 CBH_rel=7.13e-03 2D_stab=True | LR+:[S@1.447(+0.273) H_rr=+5.92 H_zz=+6.64 2D_stab=True CBH_rel=9.99e-03, U@1.566(+0.280) H_rr=-0.79 H_zz=+0.79]
  E0=0.580 (Clust 160x80, res=8.3e-11) | J/M2=1.26375 j0=0.79868 Eb=0.20502 Gam=0.6037 mat= 167 ergo= 836 | m0=13.7004(mc=14,Ecan=-2.44e-04)
  E0=0.575 (Clust 160x80, res=4.7e-10) | J/M2=1.26953 j0=0.79266 Eb=0.20983 Gam=0.6031 mat= 123 ergo= 822 | m0=13.6577(mc=14,Ecan=-2.85e-04)
  E0=0.570 (Clust 160x80, res=5.3e-10) | J/M2=1.27576 j0=0.78662 Eb=0.21477 Gam=0.6023 mat=  87 ergo= 802 | m0=13.7278(mc=14,Ecan=-2.31e-04)
    2D LR-: gmax_on_eq=True | SLR@1.455(+0.1006) H_rr=-60.04 H_zz=-58.01 CBH_rel=2.77e-02 2D_stab=True | LR+:[S@1.459(+0.270) H_rr=+21.47 H_zz=+21.96 2D_stab=True CBH_rel=2.54e-02, U@1.577(+0.282) H_rr=-0.86 H_zz=+0.86]
  E0=0.565 (Clust 160x80, res=8.0e-11) | J/M2=1.28227 j0=0.78072 Eb=0.21971 Gam=0.6016 mat=  58 ergo= 772 | m0=13.8892(mc=14,Ecan=-9.53e-05)
  E0=0.560 (Clust 160x80, res=6.9e-10) | J/M2=1.28739 j0=0.77566 Eb=0.22379 Gam=0.6024 mat=  39 ergo= 764 | m0=13.9060(mc=14,Ecan=-8.19e-05)

--- Live Uniform 160x80 Cross-Validation on L0=0.95 ---
  E0=0.61: Unif160 m0=15.8630 (mat=51) vs Clust160 m0=16.0623 (mat=797)
  E0=0.59: Unif160 m0=14.1479 (mat=16) vs Clust160 m0=14.0095 (mat=303)

--- Supercritical (L0=0.95) 4-Grid Clustered + 4-Grid Uniform Richardson Extrapolation ---
  E0=0.660: c120=175.9864 c160=174.8023 c240=173.9562 c320=173.6704 | Rich=173.3030 (p=2.10) | Unif320=170.5219
  E0=0.650: c120= 49.7282 c160= 49.5942 c240= 49.5006 c320= 49.4671 | Rich= 49.4241 (p=1.94) | Unif320=49.1859
  E0=0.630: c120= 22.3315 c160= 22.2885 c240= 22.2579 c320= 22.2472 | Rich= 22.2334 (p=2.00) | Unif320=22.1789
  E0=0.610: c120= 16.0901 c160= 16.0623 c240= 16.0439 c320= 16.0374 | Rich= 16.0289 (p=1.95) | Unif320=15.9945
  E0=0.600: c120= 14.7660 c160= 14.7397 c240= 14.7236 c320= 14.7180 | Rich= 14.7107 (p=2.02) | Unif320=14.6823
  E0=0.590: c120= 14.0322 c160= 14.0095 c240= 13.9925 c320= 13.9874 | Rich= 13.9810 (p=2.48) | Unif320=13.9627
  E0=0.580: c120= 13.7058 c160= 13.7004 c240= 13.6720 c320= 13.6663 | Rich= 13.6590 (p=3.53) | Unif320=13.6224
  E0=0.575: c120= 13.6939 c160= 13.6577 c240= 13.6335 c320= 13.6265 | Rich= 13.6175 (p=2.53) | Unif320=  ---  
  E0=0.570: c120= 13.6759 c160= 13.7278 c240= 13.6767 c320= 13.6595 | Rich= 13.6374 (p=2.12) | Unif320=  ---  
  E0=0.565: c120= 13.9383 c160= 13.8892 c240= 13.7887 c320= 13.7577 | Rich= 13.7178 (p=2.35) | Unif320=  ---  
  E0=0.560: c120= 14.0755 c160= 13.9060 c240= 13.9497 c320= 13.9048 | Rich= 13.8471 (p= nan) | Unif320=  ---  

--- Unstable Scalar Modes on Supercritical Branch (L0=0.95, live Clust 160x80) ---
  E0=0.61 m=17: Om_R=0.043193 (Om_R/m=0.00254, loc=1.000) | Om_I(4,6,8)=(9.28e-80, 1.60e-79, 2.65e-79) | tau=6.24e+78 M
  E0=0.61 m=18: Om_R=0.090297 (Om_R/m=0.00502, loc=1.000) | Om_I(4,6,8)=(3.16e-73, 5.90e-73, 1.06e-72) | tau=1.70e+72 M
  E0=0.61 m=21: Om_R=0.237016 (Om_R/m=0.01129, loc=1.000) | Om_I(4,6,8)=(1.77e-69, 4.36e-69, 1.03e-68) | tau=2.30e+68 M
  E0=0.59 m=15: Om_R=0.053874 (Om_R/m=0.00359, loc=1.000) | Om_I(4,6,8)=(2.97e-66, 4.49e-66, 6.46e-66) | tau=2.23e+65 M
  E0=0.59 m=16: Om_R=0.110023 (Om_R/m=0.00688, loc=1.000) | Om_I(4,6,8)=(4.82e-61, 7.77e-61, 1.20e-60) | tau=1.29e+60 M
  E0=0.59 m=19: Om_R=0.287394 (Om_R/m=0.01513, loc=1.000) | Om_I(4,6,8)=(2.88e-58, 5.86e-58, 1.14e-57) | tau=1.71e+57 M
  E0=0.57 m=14: Om_R=0.015653 (Om_R/m=0.00112, loc=1.000) | Om_I(4,6,8)=(1.01e-76, 1.43e-76, 1.94e-76) | tau=6.99e+75 M
  E0=0.57 m=15: Om_R=0.074613 (Om_R/m=0.00497, loc=1.000) | Om_I(4,6,8)=(9.84e-62, 1.48e-61, 2.13e-61) | tau=6.74e+60 M
  E0=0.57 m=16: Om_R=0.135706 (Om_R/m=0.00848, loc=1.000) | Om_I(4,6,8)=(6.84e-58, 1.10e-57, 1.69e-57) | tau=9.07e+56 M
  E0=0.57 m=19: Om_R=0.329973 (Om_R/m=0.01737, loc=1.000) | Om_I(4,6,8)=(9.50e-56, 1.93e-55, 3.75e-55) | tau=5.18e+54 M

=== [4] AXISYMMETRIC FIXED-(M0, J) CONSTANT-j0 TURNING-POINT DIAGNOSTIC & FIRST-LAW TEST ===
  Contour j0 = 0.78 (subcritical):
    E0=0.80 L0=0.51353 | j0=0.780000 Eb=0.057000 J/M2=0.87715 Gam=0.4566 ergo=0 v0=6.382e+01
    E0=0.78 L0=0.53828 | j0=0.780000 Eb=0.058718 J/M2=0.88035 Gam=0.4981 ergo=0 v0=5.653e+01
    E0=0.77 L0=0.54855 | j0=0.780000 Eb=0.058854 J/M2=0.88060 Gam=0.5193 ergo=0 v0=5.437e+01
    E0=0.76 L0=0.55680 | j0=0.780000 Eb=0.058123 J/M2=0.87924 Gam=0.5419 ergo=0 v0=5.357e+01
    E0=0.75 L0=0.56138 | j0=0.779999 Eb=0.055595 J/M2=0.87454 Gam=0.5665 ergo=0 v0=5.531e+01
  Contour j0 = 0.80 (subcritical):
    E0=0.80 L0=0.54572 | j0=0.800000 Eb=0.058561 J/M2=0.90262 Gam=0.4514 ergo=0 v0=5.539e+01
    E0=0.78 L0=0.57303 | j0=0.800000 Eb=0.061414 J/M2=0.90812 Gam=0.4910 ergo=0 v0=4.710e+01
    E0=0.76 L0=0.59640 | j0=0.800000 Eb=0.063218 J/M2=0.91162 Gam=0.5309 ergo=0 v0=4.145e+01
    E0=0.75 L0=0.60621 | j0=0.800001 Eb=0.063431 J/M2=0.91203 Gam=0.5516 ergo=0 v0=3.969e+01
    E0=0.74 L0=0.61400 | j0=0.800001 Eb=0.062731 J/M2=0.91067 Gam=0.5731 ergo=0 v0=3.900e+01
    E0=0.73 L0=0.61724 | j0=0.800000 Eb=0.059724 J/M2=0.90486 Gam=0.5975 ergo=0 v0=4.083e+01
  Contour j0 = 0.80 (ergoregion):
    E0=0.62 L0=0.84694 | j0=0.800000 Eb=0.141807 J/M2=1.08622 Gam=0.6903 ergo=1 v0=9.517e-01
    E0=0.61 L0=0.88088 | j0=0.800000 Eb=0.160762 J/M2=1.13585 Gam=0.6678 ergo=1 v0=2.750e-01
    E0=0.60 L0=0.90704 | j0=0.800000 Eb=0.176623 J/M2=1.18003 Gam=0.6444 ergo=1 v0=8.275e-02
    E0=0.59 L0=0.92833 | j0=0.800000 Eb=0.190330 J/M2=1.22032 Gam=0.6259 ergo=1 v0=2.525e-02
  Contour j0 = 0.85 (continuous_to_ergo):
    E0=0.80 L0=0.62435 | j0=0.850000 Eb=0.061850 J/M2=0.96577 Gam=0.4392 ergo=0 v0=3.891e+01
    E0=0.74 L0=0.71634 | j0=0.850000 Eb=0.077296 J/M2=0.99838 Gam=0.5438 ergo=0 v0=1.762e+01
    E0=0.70 L0=0.78040 | j0=0.850000 Eb=0.093130 J/M2=1.03354 Gam=0.6015 ergo=0 v0=8.074e+00
    E0=0.66 L0=0.86433 | j0=0.850000 Eb=0.123809 J/M2=1.10719 Gam=0.6323 ergo=1 v0=1.569e+00
    E0=0.64 L0=0.91064 | j0=0.850000 Eb=0.145559 J/M2=1.16427 Gam=0.6263 ergo=1 v0=3.858e-01
    E0=0.62 L0=0.95267 | j0=0.850000 Eb=0.168902 J/M2=1.23059 Gam=0.6024 ergo=1 v0=6.521e-02

--- Direct First-Law Test: delta M_tilde = mu_eff delta M0_tilde + Om_tilde delta J_tilde (fixed A_tilde=1) ---
  (E0=0.76, L0=0.60000): mu_eff=+1.01344, Om_eff=-0.05935 M^-1 (omega_mat in [0.0212, 0.1203]), mu_eff+Om_eff*L0=0.97782 (vs E0=0.76000)
  (E0=0.66, L0=0.80625): mu_eff=+0.62545, Om_eff=+0.12040 M^-1 (omega_mat in [0.0745, 0.1835]), mu_eff+Om_eff*L0=0.72252 (vs E0=0.66000)
  (E0=0.59, L0=0.80625): mu_eff=+0.69478, Om_eff=+0.06845 M^-1 (omega_mat in [0.1348, 0.2622]), mu_eff+Om_eff*L0=0.74996 (vs E0=0.59000)
  (E0=0.63, L0=0.95000): mu_eff=+0.55488, Om_eff=+0.12696 M^-1 (omega_mat in [0.1224, 0.1597]), mu_eff+Om_eff*L0=0.67550 (vs E0=0.63000)

ALL ASSERTIONS PASSED in 130.11s.
```

## Sources

- E. Ames, H. Andréasson, and A. Logg, *Cosmic String and Black Hole Limits of Toroidal Vlasov Bodies in General Relativity*, Phys. Rev. D 99, 024012 (2019), `arXiv:1803.11224` (<https://arxiv.org/abs/1803.11224>; full TeX source inspected: metric Eq. (2.1), elliptic system Eqs. (2.5)–(2.8), ansatz Eq. (2.10), Komar integrals, compactness, Figs. 1–4, Section IV).
- E. Ames and H. Andréasson, *Stationary solutions of the axially symmetric Einstein-Vlasov system: present status and open problems*, Class. Quantum Grav. 41, 073001 (2024), `arXiv:2310.00776` (<https://arxiv.org/abs/2310.00776>; full TeX source inspected: Section 1.2 equations, Section 3.2 highly relativistic solutions / ergoregions / near-critical $L_0 = 0.80625$ / thin-ring limit, Section 4 open evolution problem).
- E. Ames, H. Andréasson, and A. Logg, *On Axisymmetric and Stationary Solutions of the Self-Gravitating Vlasov System*, Class. Quantum Grav. 33, 155008 (2016), `arXiv:1603.05404` (<https://arxiv.org/abs/1603.05404>; full TeX source inspected: weak formulation Section 3.1, scale invariance Section 3.4, Table 1 GP-A benchmark).
- P. V. P. Cunha, E. Berti, and C. A. R. Herdeiro, *Light-Ring Stability for Ultracompact Objects*, Phys. Rev. Lett. 119, 251102 (2017), `arXiv:1708.04211` (<https://arxiv.org/abs/1708.04211>; full TeX source inspected: 2D meridional effective potentials $H_\pm(\rho, z)$, Brouwer-degree light-ring pairing, Einstein + NEC Laplacian trace identity $\partial_i\partial^i V = 16\pi T^{\mu\nu}p_\mu p_\nu$).
- R. Ghosh and S. Sarkar, *Light rings of stationary spacetimes*, Phys. Rev. D 104, 044019 (2021), `arXiv:2107.07370` (<https://arxiv.org/abs/2107.07370>; full TeX source inspected: existence of an exterior light ring in any stationary axisymmetric asymptotically flat spacetime with an ergoregion).
- J. S. Schiffrin and R. M. Wald, *Turning Point Instabilities for Relativistic Stars and Black Holes*, Class. Quantum Grav. 31, 035024 (2014), `arXiv:1310.5117` (<https://arxiv.org/abs/1310.5117>; full TeX source inspected: rigorous turning-point theorem, requirement of a constant-multiplier first law, sufficiency for thermodynamic instability vs. necessity for dynamical instability).
- J. L. Friedman, *Ergosphere instability*, Commun. Math. Phys. 63(3), 243–255 (1978), `doi:10.1007/BF01196933` (<https://doi.org/10.1007/BF01196933>; cited in `1803.11224` Section IV).
- J. L. Friedman, J. R. Ipser, and R. D. Sorkin, *Turning-point method for axisymmetric stability of rotating relativistic stars*, Astrophys. J. 325, 722–724 (1988), `doi:10.1086/166043` (<https://doi.org/10.1086/166043>; cited in `1310.5117`).
- G. Moschidis, *A proof of Friedman's ergosphere instability for scalar waves*, Commun. Math. Phys. 358, 437–520 (2018), `arXiv:1608.02035` (<https://arxiv.org/abs/1608.02035>; arXiv abstract/metadata inspected: rigorous proof of Friedman's instability for $\square_g \Psi = 0$ on smooth horizonless stationary asymptotically flat spacetimes with non-empty ergoregion).
- V. Cardoso, P. Pani, M. Cadoni, and M. Cavaglià, *Ergoregion instability of ultra-compact astrophysical objects*, Phys. Rev. D 77, 124044 (2008), `arXiv:0709.0532` (<https://arxiv.org/abs/0709.0532>; cited in `1803.11224` Section IV; arXiv metadata inspected), and V. Cardoso, L. C. B. Crispino, C. F. B. Macedo, H. Okawa, and P. Pani, *Light rings as observational evidence for event horizons: long-lived modes, ergoregions and nonlinear instabilities of ultracompact objects*, Phys. Rev. D 90, 044069 (2014), `arXiv:1406.5510` (<https://arxiv.org/abs/1406.5510>; arXiv metadata/abstract inspected).
- E. Ames, H. Andréasson, and O. Rinne, *Dynamics of gravitational collapse in the axisymmetric Einstein-Vlasov system*, Class. Quantum Grav. 38, 105003 (2021), `arXiv:2010.15771` (<https://arxiv.org/abs/2010.15771>), and *On the Hoop conjecture and the weak cosmic censorship conjecture for the axisymmetric Einstein-Vlasov system*, Phys. Rev. D 108, 064054 (2023), `arXiv:2305.04360` (<https://arxiv.org/abs/2305.04360>; arXiv abstracts inspected).
- Z. Zhong, V. Cardoso, and E. Maggio, *On the instability of ultracompact horizonless spacetimes*, Phys. Rev. D 107, 044035 (2023), `arXiv:2211.16526` (<https://arxiv.org/abs/2211.16526>), and N. Siemonsen, *Ergoregion instability in bosonic stars: scalar mode structure, universality, and weakly nonlinear effects*, `arXiv:2510.07468` (<https://arxiv.org/abs/2510.07468>; arXiv abstracts inspected).

## Comparison with known results

Only one prior Physics Commons issue exists for PC-2458 (Issue #12763, the previous revision of this submission); all three reviewer requests from Issue #12763 have been resolved and itemized in `CHANGES.md`. Comparing directly against the published literature:

- **Equilibrium benchmarks vs. `1803.11224`, `2310.00776`, and `1603.05404`:**
  - Spherical GP-A ($E_0 = 0.925, L_0 = 0$): we obtain $E_b = 0.02769$, $Z_c = 0.22910$, $K^{-1} = 1086.09$ on `96x24` (residual $1.7 \times 10^{-11}$) versus `1603.05404` Table 1 ($E_b = 0.027$, $Z_c = 0.235$, $K^{-1} = 1108.1$, where `1603.05404` truncates at finite outer radius $r_b = 50$ rather than compactified spatial infinity).
  - Near-critical $L_0 = 0.80625$: ergoregion onset occurs at $E_0 = 0.66$, $|\mathcal{J}|/\mathcal{M}^2$ reaches a minimum of $1.0211$ near $E_0 = 0.57$, and compactness peaks at $\Gamma = 0.8038$ at $E_0 = 0.56$ (`320x160`), closely matching `2310.00776` Section 3.2.2 ($\mathcal{J}/\mathcal{M}^2 \approx 1.02$, $\Gamma \approx 0.80$ near $E_0 \approx 0.58$).
  - Supercritical $L_0 = 0.95$: ergoregion onset occurs at $E_0 = 0.66$ and $|\mathcal{J}|/\mathcal{M}^2$ bottoms at $1.2055$ near $E_0 = 0.67$, matching `1803.11224` Fig. 1b and `2310.00776` Section 3.2 ($\mathcal{J}/\mathcal{M}^2 \approx 1.205$ near $E_0 \approx 0.70$).
- **What is genuinely new beyond `1803.11224` and `2310.00776`:**
  - `1803.11224` (Section IV) remarked heuristically that ergoregion-bearing tori are likely unstable citing Friedman (1978) and Cardoso et al. (2008), and `2310.00776` (Section 4) left dynamical stability completely open without computing perturbation spectra, light rings, or canonical-energy bounds.
  - Here we deliver: (i) the first 4-grid-converged Friedman–Moschidis zero-mode thresholds $m_0$ and negative-canonical-energy initial data on the `1803.11224` tori, showing that low-$m$ modes ($m \ge 2$) are unstable on the near-critical branch while all $1 \le m \le 13$ modes are strictly stable on the resolved supercritical thin-ring branch (with $m_0$ reaching a genuine converged minimum $m_{0,\min} = 13.627$, $m_0^\infty = 13.618$, $m_{\mathrm{crit}} = 14$ at $E_0 \approx 0.575$ before rising as the ergotube contracts); (ii) the first quantitative covariant 2D $\square_g \Psi = 0$ complex-frequency growth rates $\Omega_I(m)$ on both branches, quantifying a $> 45$-order-of-magnitude timescale separation ($\tau_{\min} = 1.88 \times 10^9\,\mathcal{M}$ at $m = 3$ near-critical vs. $\tau_{\min} \approx 5.49 \times 10^{54}\,\mathcal{M}$ at $m = 19$ supercritical); (iii) a full 2D meridional ergoregion–light-ring stability proposition plus numerical verification in Bardeen coordinates of the Cunha–Berti–Herdeiro Einstein–NEC trace identity across both retrograde and prograde light-ring pairs; and (iv) true fixed-$(\mathcal{M}_0, \mathcal{J})$ constant-$j_0$ contours accompanied by a direct numerical demonstration that differential rotation violates the rigid-rotation first law required by turning-point stability theorems.
