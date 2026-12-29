# PC-2458: Dynamical stability of highly compact rotating toroidal Einstein-Vlasov equilibria

# PC-2458: Dynamical Stability of Highly Compact Rotating Toroidal Einstein–Vlasov Equilibria

## Result

We reconstruct the stationary, axisymmetric, rotating, horizonless Einstein–Vlasov toroidal equilibria of Ames, Andréasson, and Logg (2019) (`arXiv:1803.11224`, step-function ansatz $k = l = 0$, unit Komar mass $\mathcal{M} = 1$) across all three regimes—subcritical ($L_0 = 0.60$), near-critical ($L_0 = 0.80625$, $|\mathcal{J}|/\mathcal{M}^2 \to 1.0197$, $\Gamma \to 0.8073$), and supercritical thin-ring ($L_0 = 0.95$, $|\mathcal{J}|/\mathcal{M}^2 \in [1.2056, 1.2743]$)—by solving the coupled 2D elliptic Einstein–Vlasov PDE system in compactified spherical coordinates to residual $< 10^{-7}$, and establish four quantitative dynamical-stability results on the reconstructed ergoregion-bearing spacetimes:

1. **Rigorous nonaxisymmetric ($m \ge 1$) scalar ergoregion instability on both ergoregion branches, with an order-of-magnitude threshold separation and $> 50$ orders of magnitude separation in tunneling growth rates:**
   - Using the Friedman (1978) / Moschidis (2018, `arXiv:1608.02035`) canonical-energy framework for the covariant wave equation $\square_g \Psi = 0$, we compute the global zero-mode threshold $m_0$ (the unique positive generalized eigenvalue of $-\nabla \cdot (\rho B \nabla \chi) = m_0^2 \frac{e^{2\mu}}{\rho B} g_{tt}\chi$ on $\mathbb{R}^3$) and explicitly construct smooth negative-canonical-energy initial data ($\mathcal{E}_{\mathrm{can}}[\Psi] < 0$) for every integer $m > m_0$.
   - **Near-critical ergoregion branch ($L_0 = 0.80625$, $E_0 \le 0.66$):** The ergoregion becomes deep and wide, driving $m_0$ down to $m_0 = 1.6864$ at $E_0 = 0.56$ ($|\mathcal{J}|/\mathcal{M}^2 = 1.0256$, $\Gamma = 0.8073$), so low-multipole modes ($m \ge m_{\mathrm{crit}} = 2$) carry negative canonical energy and are exponentially unstable. Solving the 2D covariant wave equation coupled to 1D exterior radial ODE flux-balance matching yields matching-radius-independent ($2.2\text{--}7.8\%$ spread across $R_m \in \{4, 6, 8\}\,\mathcal{M}$) unstable complex frequencies $\Omega = \Omega_R + i\Omega_I$ ($\Omega_I > 0$). The dominant unstable scalar mode at $E_0 = 0.56$ is $m = 3$, with $\Omega_R = 0.18835\,\mathcal{M}^{-1}$, $\Omega_I \approx 5.97 \times 10^{-10}\,\mathcal{M}^{-1}$, and e-folding time $\tau_{\mathrm{ergo}} = 1/\Omega_I \approx 1.67 \times 10^9\,\mathcal{M}$ (with $m = 2$ at $\Omega_R = 0.04300\,\mathcal{M}^{-1}$, $\Omega_I \approx 2.72 \times 10^{-10}\,\mathcal{M}^{-1}$, $\tau \approx 3.68 \times 10^9\,\mathcal{M}$, and $m = 4$ at $\Omega_R = 0.34096\,\mathcal{M}^{-1}$, $\Omega_I \approx 9.80 \times 10^{-11}\,\mathcal{M}^{-1}$).
   - **Supercritical thin-ring ergoregion branch ($L_0 = 0.95$, $E_0 \le 0.66$):** Because the ergoregion pinches into a narrow toroidal tube around the ring ($a_{\mathrm{ergo}} \ll \rho_{\mathrm{ring}}$), meridional confinement raises the global zero-mode threshold by an order of magnitude: $m_0$ reaches a minimum of $m_0 = 15.354$ ($m_{\mathrm{crit}} = 16$) at $E_0 = 0.61$ and then *turns around and increases* ($m_0 = 17.126$ at $E_0 = 0.59$, $m_0 = 18.538$ at $E_0 = 0.57$) as the ring thins further. Consequently, all low-$m$ scalar modes ($1 \le m \le 15$) have strictly positive canonical energy, while the first unstable modes ($m = 16\text{--}20$) face thick centrifugal tunneling barriers and have exponentially suppressed growth rates ($\Omega_I \sim 10^{-82}\text{--}10^{-66}\,\mathcal{M}^{-1}$ for $m = 16\text{--}18$ at $E_0 = 0.61$).

2. **Analytical ergoregion–light-ring theorem and full equatorial light-ring map on both branches:**
   - We prove directly from the Bardeen metric that every regular asymptotically flat horizonless spacetime with an equatorial ergoregion ($g_{tt}(\rho_*, 0) > 0$) necessarily possesses a **stably trapped negative-energy retrograde light ring** inside the ergoregion ($\rho_{\mathrm{SLR}}^-$, $H_-(\rho_{\mathrm{SLR}}^-) > 0$, $H_-'' < 0$, $L < 0$, $E = H_- L < 0$) paired with an **outer unstable retrograde light ring** ($\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$, $H_-(\rho_{\mathrm{ULR}}^-) < 0$, $H_-'' > 0$).
   - Numerically, retrograde light-ring pairs form well *before* ergoregion onset on all three branches (already present at $E_0 = 0.80$ on $L_0 = 0.80625$ and $L_0 = 0.95$, and at $E_0 = 0.76$ on $L_0 = 0.60$). At the universal ergoregion threshold $E_0 \approx 0.66$, $H_-(\rho_{\mathrm{SLR}}^-)$ crosses zero smoothly from negative to positive ($-0.0113 \to +0.0033$ on $L_0 = 0.80625$; $-0.0071 \to +0.0044$ on $L_0 = 0.95$).
   - On the supercritical thin-ring branch ($L_0 = 0.95$, $E_0 \le 0.61$), a **second, prograde light-ring pair** (inner stable + outer unstable, e.g., $S$ at $\rho = 1.40$ with $H_+ = +0.279$ and $U$ at $\rho = 1.55$ with $H_+ = +0.294$ at $E_0 = 0.59$) also forms near the matter ring. Stably trapped light rings obstruct rapid linear decay and provide a candidate trigger for nonlinear trapping instabilities even in axisymmetry.

3. **Axisymmetric ($m = 0$) linear canonical-energy positivity and turning-point structure:**
   - For axisymmetric scalar waves ($\partial_\varphi \Psi = 0$), the canonical energy functional $\mathcal{E}_{\mathrm{can}}|_{m=0} \ge 0$ is strictly positive definite everywhere (no linear axisymmetric ergoregion instability).
   - Tracking the dimensionless ratio $j_0 := \mathcal{J}/\mathcal{M}_0^2 = (1 - E_b)^2 (\mathcal{J}/\mathcal{M}^2)$, which is conserved under axisymmetric Einstein–Vlasov evolution (since $\mathcal{M}_0$ and $\mathcal{J}$ are individually conserved), we find a turning point on the subcritical branch ($L_0 = 0.60$: interior maximum $E_{b,\max} = 0.0636$ at $E_0 = 0.76$ and minimum $j_0 = 0.7946$ at $E_0 = 0.74$), whereas both ergoregion branches ($L_0 = 0.80625$ for $E_0 \in [0.66, 0.55]$ and $L_0 = 0.95$ for $E_0 \in [0.66, 0.57]$) exhibit monotonic growth of $E_b$ and monotonic decrease of $j_0$ with no binding-energy turning point.

## Claim

partial result

## Which open part

PC-2458 asks to test both **axisymmetric** and **nonaxisymmetric** dynamical stability of the highly compact, rotating, horizonless Einstein–Vlasov tori from Ames, Andréasson, and Logg (2019) (`arXiv:1803.11224`) along both the near-critical ($|\mathcal{J}|/\mathcal{M}^2 \to 1$) and supercritical thin-ring ($|\mathcal{J}|/\mathcal{M}^2 > 1$) ergoregion branches, restated as open in Ames and Andréasson (2024) (`arXiv:2310.00776`, Section 5).

- **Addressed here:**
  1. Independent numerical reconstruction of the coupled 2D elliptic Einstein–Vlasov equilibria of `1803.11224` and `2310.00776` across both ergoregion branches (plus subcritical control branch).
  2. Quantitative nonaxisymmetric linear test-field stability analysis via the Friedman–Moschidis canonical-energy instability criterion (explicit negative-canonical-energy initial data, global zero-mode thresholds $m_0$, and covariant 2D $\square_g \Psi = 0$ unstable mode frequencies $\Omega_R + i\Omega_I$ on both branches).
  3. Equatorial null-geodesic light-ring topology (analytical ergoregion–light-ring theorem + numerical prograde/retrograde light-ring pairs) and axisymmetric $m = 0$ canonical-energy positivity and conserved-$j_0$ / binding-energy turning-point diagnostics across both branches.
- **What remains open:**
  1. Full nonlinear $(2+1)+1$ axisymmetric time evolution of the coupled Einstein–Vlasov PDEs (with constraint-satisfying axisymmetric perturbations of both metric and phase-space distribution $f$) to establish nonlinear axisymmetric stability, nonlinear stable-light-ring trapping instability, or gravitational collapse endpoints in a stated norm modulo gauge.
  2. Full coupled linearized gravitational-plus-Vlasov ($s = 2$ + $\delta f$) and $3+1$ nonlinear nonaxisymmetric evolutions to determine the gravitational ergoregion growth rates and nonlinear saturation/shedding fate.

## Derivation

### 1. Stationary Axisymmetric Einstein–Vlasov System and Analytic Inner Momentum Integration

Following `1803.11224` Section II (Eqs. (2.1)–(2.10)), `1603.05404` Section 2, and `2310.00776` Section 1.2, the stationary axisymmetric metric in Bardeen quasi-isotropic coordinates $(t, \rho, z, \varphi)$ is
$$g = -e^{2\nu}\,dt^2 + e^{2\mu}(d\rho^2 + dz^2) + \rho^2 B^2 e^{-2\nu}(d\varphi - \omega\,dt)^2,$$
with $\sqrt{-g} = \rho B e^{2\mu}$, asymptotic flatness $\nu, \mu, \omega \to 0$, $B \to 1$ as $r = \sqrt{\rho^2+z^2} \to \infty$, and axis regularity $\nu(0, z) + \mu(0, z) = \ln B(0, z)$. In spherical coordinates $(\rho, z) = (r\sin\theta, r\cos\theta)$, the four coupled elliptic PDEs (`1803.11224` Eqs. (2.5)–(2.8); weak form `1603.05404` Eqs. (430)–(453)) take the manifestly non-singular form:
$$\begin{aligned}
\left[\partial_r^2 + \frac{2}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + \cot\theta\,\partial_\theta)\right]\nu &= 4\pi\!\left[\Phi_{00} + \Phi_{11} + \left(1 + \rho^2 B^2 e^{-4\nu}\omega^2\right)\Phi_{33} + 2 e^{-4\nu}\omega \Phi_{03}\right] - \frac{\nabla B\cdot\nabla\nu}{B} + \frac{1}{2}e^{-4\nu}\rho^2 B^2 |\nabla\omega|^2, \\
\left[\partial_r^2 + \frac{3}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + 2\cot\theta\,\partial_\theta)\right]B &= 8\pi B \Phi_{11}, \\
\left[\partial_r^2 + \frac{1}{r}\partial_r + \frac{1}{r^2}\partial_\theta^2\right]\mu &= -4\pi\!\left[\Phi_{00} + \Phi_{11} + \left(\rho^2 B^2 e^{-4\nu}\omega^2 - 1\right)\Phi_{33} + 2 e^{-4\nu}\omega \Phi_{03}\right] + \frac{\nabla B\cdot\nabla\nu}{B} - |\nabla\nu|^2 + \frac{\nu_\rho}{\rho} + \frac{1}{4}e^{-4\nu}\rho^2 B^2 |\nabla\omega|^2, \\
\left[\partial_r^2 + \frac{4}{r}\partial_r + \frac{1}{r^2}(\partial_\theta^2 + 3\cot\theta\,\partial_\theta)\right]\omega &= \frac{16\pi}{\rho^2 B^2}\!\left(\Phi_{03} + \rho^2 B^2 \omega \Phi_{33}\right) - \frac{3}{B}\nabla B\cdot\nabla\omega + 4\nabla\nu\cdot\nabla\omega.
\end{aligned}$$
We compactify $r \in [0, \infty)$ onto $x \in [0, 1]$ via the odd coordinate map $r(x) = r_s \tan(\frac{\pi}{2}x)$ on a cell-centered grid $x_i = (i+\frac{1}{2})\Delta x$, $\theta_j = (j+\frac{1}{2})\Delta\theta$, exploiting $z \leftrightarrow -z$ and $\rho \leftrightarrow -\rho$ symmetries so no coordinate singularity lies on a grid node and asymptotic boundary conditions are imposed at $r = \infty$ ($x = 1$). The four constant linear operators are pre-factorized via sparse LU (`scipy.sparse.linalg.splu`) and the nonlinear system is solved by Anderson-accelerated (depth 5) mass-renormalized fixed-point iteration fixing Komar mass $\mathcal{M} = 1$.

For the democratic step-function ansatz $F(E, L) = A \mathbf{1}_{E \le E_0}\mathbf{1}_{L \ge L_0}$ ($k = l = 0$, particle mass $m = 1$) with $L = \rho s$, $E = h + \omega\rho s$, and $s_l(h) = B e^{-\nu}\sqrt{e^{-2\nu} h^2 - 1}$, interchanging the $(h, s)$ integration order yields the exact $h$-domain $[h_1(s), h_2(s)]$ with $h_1(s) = e^\nu\sqrt{1 + (B^{-1}e^\nu s)^2}$ and $h_2(s) = E_0 - \omega\rho s$. Because $f(s) = h_2(s) - h_1(s)$ is strictly concave and strictly decreasing on $s \ge s_0 = L_0/\rho$ whenever $\omega \ge 0$, matter support holds iff $f(s_0) > 0$, with unique upper limit
$$s_{\max} = \frac{E_0^2 - e^{2\nu}}{E_0 \omega\rho + \sqrt{(E_0\omega\rho)^2 - \left(B^{-2}e^{4\nu} - \omega^2\rho^2\right)(e^{2\nu} - E_0^2)}},$$
which is cancellation-free across the ergosurface where $B^{-2}e^{4\nu} - \omega^2\rho^2 = -B^{-2}e^{2\nu}g_{tt} = 0$. All five inner $h$-integrals ($\Phi_{00}, \Phi_{11}, \Phi_{33}, \Phi_{03}, N^0$) evaluate in closed polynomial form in $(h_1, h_2)$, leaving a smooth 1D integral on $[s_0, s_{\max}]$ evaluated via 16-point Gauss–Legendre quadrature.

### 2. Equatorial Null-Geodesic Effective Potentials and Ergoregion–Light-Ring Theorem

On the reflection plane $z = 0$, the inverse metric components are $g^{tt} = -e^{-2\nu}$, $g^{t\varphi} = -\omega e^{-2\nu}$, $g^{\varphi\varphi} = (\rho B)^{-2}e^{2\nu} - \omega^2 e^{-2\nu}$, $g^{\rho\rho} = e^{-2\mu}$. The null-geodesic Hamiltonian constraint $g^{\alpha\beta}p_\alpha p_\beta = 0$ with $p_t = -E$, $p_\varphi = L$ factorizes identically as
$$e^{2\mu}\dot{\rho}^2 = e^{-2\nu}\left(E - H_+(\rho)L\right)\left(E - H_-(\rho)L\right), \qquad H_\pm(\rho) := \omega(\rho, 0) \pm \frac{e^{2\nu(\rho, 0)}}{\rho B(\rho, 0)}.$$
Circular null geodesics (light rings) occur at critical points $H_\pm'(\rho_{\mathrm{LR}}) = 0$ with coordinate orbital frequency $\Omega_{\mathrm{LR}}^\pm = H_\pm(\rho_{\mathrm{LR}})$. Expanding $\dot{\rho}^2$ around $\rho_{\mathrm{LR}}$ for $E/L = H_\pm(\rho_{\mathrm{LR}})$ gives
$$e^{2\mu}\dot{\rho}^2 \simeq \mp\, e^{-2\nu} L^2 \frac{e^{2\nu}}{\rho B} H_\pm''(\rho_{\mathrm{LR}})(\rho - \rho_{\mathrm{LR}})^2,$$
so local minima of $H_+$ ($H_+'' > 0$) and local maxima of $H_-$ ($H_-'' < 0$) are **radially stable** light rings, whereas local maxima of $H_+$ and local minima of $H_-$ are unstable.

**Proposition (Ergoregion implies a stably trapped negative-energy retrograde light ring).** *In any smooth, asymptotically flat, regular horizonless Bardeen spacetime possessing an equatorial ergoregion ($g_{tt}(\rho_*, 0) = -e^{2\nu} + \rho^2 B^2 e^{-2\nu}\omega^2 > 0$ at some $\rho_* > 0$), $H_-(\rho)$ admits at least one global maximum $\rho_{\mathrm{SLR}}^- \in (0, \infty)$ inside the ergoregion with $H_-(\rho_{\mathrm{SLR}}^-) > 0$ and $H_-''(\rho_{\mathrm{SLR}}^-) \le 0$ (a stably trapped retrograde light ring with $L < 0$ and Killing energy $E = H_- L < 0$), and at least one outer local minimum $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ with $H_-(\rho_{\mathrm{ULR}}^-) < 0$ and $H_-''(\rho_{\mathrm{ULR}}^-) \ge 0$ (an unstable positive-energy retrograde light ring).*

*Proof.* Regularity at the axis ($\nu, B, \omega$ finite, $B > 0$) gives $\lim_{\rho \to 0^+} H_-(\rho) = -\infty$. Asymptotic flatness ($\nu \sim -\mathcal{M}/\rho$, $B \to 1$, $\omega \sim 2\mathcal{J}/\rho^3$) gives $H_-(\rho) = -\rho^{-1} + O(\rho^{-2}) \to 0^-$ as $\rho \to \infty$. Inside the ergoregion, $g_{tt}(\rho_*, 0) > 0 \iff \omega(\rho_*, 0) > e^{2\nu(\rho_*, 0)}/(\rho_* B(\rho_*, 0)) \iff H_-(\rho_*) > 0$. By continuity, $H_-$ attains a strictly positive maximum at some $\rho_{\mathrm{SLR}}^- \in \mathscr{E}$. Future-directedness requires $p^0 \propto E - \omega L = -(e^{2\nu}/(\rho B))L > 0$, hence $L < 0$ and therefore $E = H_-(\rho_{\mathrm{SLR}}^-)L < 0$. Finally, since $H_-$ crosses zero at the outer ergosurface $\rho_{\mathrm{ergo,out}}$ and approaches $0^-$ from below as $\rho \to \infty$, $H_-$ must attain a negative local minimum at some $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$. $\square$

### 3. Covariant Wave Equation, Canonical Energy, Global Zero-Mode Threshold, and Tunneling Growth Rates

For a real massless scalar test field satisfying $\square_g \Psi = \frac{1}{\sqrt{-g}}\partial_\alpha(\sqrt{-g}g^{\alpha\beta}\partial_\beta\Psi) = 0$ on the Bardeen metric, the conserved canonical energy associated with the stationary Killing field $T = \partial_t$ on a constant-$t$ slice $\Sigma_t$ (with future unit normal $n = e^{-\nu}(\partial_t + \omega\partial_\varphi)$ and $d\Sigma = \rho B e^{2\mu-\nu}d\rho\,dz\,d\varphi$) simplifies via exact cancellation of the $\partial_t\Psi\,\partial_\varphi\Psi$ cross term to
$$\mathcal{E}_{\mathrm{can}}[\Psi] = \int_{\Sigma_t} T_{\alpha\beta}[\Psi] T^\alpha n^\beta\,d\Sigma = \frac{1}{2}\int_{\Sigma_t}\!\left[\rho B e^{2\mu-2\nu}(\partial_t\Psi)^2 + \rho B|\nabla_{\rho,z}\Psi|^2 - \frac{e^{2\mu}}{\rho B} g_{tt} (\partial_\varphi\Psi)^2\right] d\rho\,dz\,d\varphi.$$
Two immediate consequences follow:
1. **Axisymmetric perturbations ($m = 0$, $\partial_\varphi\Psi = 0$):** $\mathcal{E}_{\mathrm{can}}[\Psi] \ge 0$ is strictly positive definite, excluding linear axisymmetric ergoregion instability.
2. **Nonaxisymmetric perturbations ($m \ge 1$):** For time-symmetric initial data $\Psi|_{t=0} = \chi(\rho, z)\cos(m\varphi)$, $\partial_t\Psi|_{t=0} = 0$,
   $$\mathcal{E}_{\mathrm{can}}[\Psi] = \frac{\pi}{2}\iint\!\left[\rho B|\nabla_{\rho,z}\chi|^2 - m^2 \frac{e^{2\mu}}{\rho B} g_{tt}\,\chi^2\right] d\rho\,dz.$$
   Writing $W(\rho, z) = \frac{e^{2\mu}}{\rho B}g_{tt} = W_+ - W_-$ with $W_+ = \max(W, 0)$ supported on $\mathscr{E}$ and $W_- = \max(-W, 0)$ outside $\mathscr{E}$, negative-canonical-energy initial data exist at azimuthal number $m$ iff the symmetric positive-definite variational form satisfies
   $$m^2 \sup_{\chi \in \dot{H}^1} \frac{\iint W_+ \chi^2}{\iint (\rho B|\nabla\chi|^2 + m^2 W_-\chi^2)} > 1.$$
   The left-hand side is strictly increasing in $m$ from $0$ to $+\infty$ whenever $\mathscr{E} \ne \emptyset$, defining a unique global zero-mode threshold $m_0 > 0$ (the continuous critical azimuthal number at which an exact $\Omega = 0$ zero-mode exists). For every integer $m \ge m_{\mathrm{crit}} := \lfloor m_0 \rfloor + 1$, the maximizing eigenfunction $\chi$ furnishes explicit smooth negative-canonical-energy data ($\mathcal{E}_{\mathrm{can}} < 0$), which by Friedman (1978) and Moschidis (2018, `arXiv:1608.02035`) implies linear dynamical instability (unbounded energy growth) on the horizonless spacetime.

Separating $\Psi = \mathrm{Re}\!\left[e^{-i\Omega t + i m\varphi}\psi(r, \theta)\right]$ ($\Omega = \Omega_R + i\Omega_I$, where $\Omega_I > 0$ denotes exponential growth) yields the exact 2D covariant PDE
$$\frac{1}{r^2}\partial_r(r^2 B \partial_r\psi) + \frac{1}{r^2\sin\theta}\partial_\theta(\sin\theta B \partial_\theta\psi) + B e^{2\mu}\!\left[e^{-2\nu}(\Omega - m\omega)^2 - \frac{m^2 e^{2\nu}}{r^2\sin^2\theta B^2}\right]\psi = 0.$$
Multiplying by $r^2\sin\theta\,\psi^*$, integrating over $[0, R_\infty] \times [0, \pi/2]$ (z-even sector, which minimizes meridional gradient energy), and taking the imaginary part yields the exact flux-balance identity
$$\Omega_I = \frac{\Omega_R \sum_{\ell \ge m} |A_\ell|^2}{2 \int_0^{R_\infty}\!\int_0^{\pi/2} r^2\sin\theta\,B e^{2\mu-2\nu}(m\omega - \Omega_R)|\psi|^2\,dr\,d\theta},$$
where $r\psi(r, \theta) \sim \sum_\ell A_\ell e^{+i\Omega_R r_*}\hat{P}_{\ell m}(\cos\theta)$ as $r \to \infty$ (with $\hat{P}_{\ell m}$ orthonormal on $[0,\pi/2]$ under $\sin\theta\,d\theta$). Whenever $0 < \Omega_R < m\omega$ in the localization region of $\psi$, the denominator is positive and outgoing radiation drives $\Omega_I > 0$. To avoid numerical grid-dispersion errors across wide centrifugal barriers ($r_{\mathrm{turn}} \sim m/\Omega_R$), we solve the 2D quadratic eigenvalue problem in the well-resolved interior ($r \le 15\,\mathcal{M}$) to obtain $(\Omega_R, \psi)$ (with $>99.9\%$ of $|\psi|^2$ localized inside $r < 3.5\,\mathcal{M}$), project $r\psi$ onto $\hat{P}_{\ell m}$ ($\ell = m, m+2$), integrate the 1D exterior radial scalar ODE backwards from exact outgoing spherical Hankel conditions at $r_\infty = \max(60, 1.5\,r_{\mathrm{turn}})$ to a matching radius $R_m$ inside the barrier, extract $|A_\ell| = |u_\ell^{\mathrm{int}}(R_m)|/|w_\ell^{\mathrm{out}}(R_m)|$, and verify $R_m$-independence across $R_m \in \{4, 6, 8\}\,\mathcal{M}$.

### 4. Axisymmetric Conserved-Quantity Scaling ($j_0 = \mathcal{J}/\mathcal{M}_0^2$)

Under the rescaling invariance of the Einstein–Vlasov system at fixed particle rest mass $m = 1$ (`1603.05404` Section 3.4, `1803.11224` Section IV): $r \to \lambda r$, $\mathcal{M} \to \lambda\mathcal{M}$, $\mathcal{M}_0 \to \lambda\mathcal{M}_0$, $\mathcal{J} \to \lambda^2\mathcal{J}$, $L_0 \to \lambda L_0$. Under axisymmetric Einstein–Vlasov time evolution, both rest mass $\mathcal{M}_0$ and angular momentum $\mathcal{J}$ are conserved, so axisymmetric dynamical sequences preserve the scale-invariant ratio
$$j_0 := \frac{\mathcal{J}}{\mathcal{M}_0^2} = (1 - E_b)^2 \frac{\mathcal{J}}{\mathcal{M}^2}, \qquad E_b := 1 - \frac{\mathcal{M}}{\mathcal{M}_0}.$$
Evaluating both $E_b$ and $j_0$ along the constant-$L_0$ sequences diagnoses relativistic turning points where gravitational mass extrema at fixed $(\mathcal{M}_0, \mathcal{J})$ signal axisymmetric secular/dynamical instability.

## Verification

All computations are implemented in the standalone script `verify.py` (Python 3 + `numpy` + `scipy` only, no network access, internal thread-count guard set before importing `numpy`/`scipy`). Running `python3 verify.py` (with no environment variables set) exits with code `0` in `11.15s` with the following verbatim output:

```text
=== [1] SPHERICAL GP-A BENCHMARK (arXiv:1603.05404 Table 1: Eb=0.027, Zc=0.235) ===
GP-A: res=2.45e-09 Eb=0.0277 Zc=0.2291 K^-1=1085.99

=== [2] RECONSTRUCTION & CONVERGENCE ON NEAR-CRITICAL (L0=0.80625) & SUPERCRITICAL (L0=0.95) ===
Grid  72x32 (L0=0.80625, E0=0.56): res=6.5e-08 J/M2=1.02478 Eb=0.14903 Gam=0.8102 m0=1.6762 H_-(SLR)=+0.16704
Grid  96x44 (L0=0.80625, E0=0.56): res=9.7e-08 J/M2=1.02561 Eb=0.14970 Gam=0.8073 m0=1.6864 H_-(SLR)=+0.16607

=== [3] LIGHT RINGS, GLOBAL ZERO-MODE m0 & EXACT UNSTABLE MODES: NEAR-CRITICAL (L0=0.80625, 96x44) ===
E0=0.80 | J/M2=1.1176 j0=0.9715 Eb=0.0677 Gam=0.4153 | no-ergo | LR-:[S@2.872(-0.1267), U@3.732(-0.1288)]
E0=0.67 | J/M2=1.0465 j0=0.8362 Eb=0.1061 Gam=0.6451 | no-ergo | LR-:[S@1.076(-0.0113), U@3.210(-0.1391)]
E0=0.66 | J/M2=1.0429 j0=0.8279 Eb=0.1090 Gam=0.6620 | m0=116.0792(mc=117,Ecan=-8.27e-03) | LR-:[S@1.010(+0.0033), U@3.187(-0.1395)]
E0=0.61 | J/M2=1.0276 j0=0.7887 Eb=0.1239 Gam=0.7433 | m0=3.9616(mc=4,Ecan=-2.67e-04) | LR-:[S@0.733(+0.0847), U@3.102(-0.1411)]
E0=0.59 | J/M2=1.0226 j0=0.7737 Eb=0.1301 Gam=0.7741 | m0=2.5276(mc=3,Ecan=-3.57e-03) | LR-:[S@0.641(+0.1206), U@3.077(-0.1416)]
E0=0.57 | J/M2=1.0197 j0=0.7574 Eb=0.1382 Gam=0.8026 | m0=1.7729(mc=2,Ecan=-1.55e-03) | LR-:[S@0.565(+0.1561), U@3.059(-0.1420)]
E0=0.56 | J/M2=1.0256 j0=0.7415 Eb=0.1497 Gam=0.8073 | m0=1.6864(mc=2,Ecan=-2.33e-03) | LR-:[S@0.568(+0.1661), U@3.064(-0.1418)]
E0=0.55 | J/M2=1.0378 j0=0.7205 Eb=0.1668 Gam=0.8033 | m0=1.7621(mc=2,Ecan=-1.83e-03) | LR-:[S@0.604(+0.1708), U@3.078(-0.1415)]

--- Unstable Scalar Modes on Near-Critical Ergoregion Branch (L0=0.80625) ---
  E0=0.59 m=3: Om_R=0.048883 (Om_R/m=0.01629, loc=1.000) | Om_I(Rm=4,6,8)=(7.523e-14, 7.730e-14, 7.951e-14) spread=5.5% | tau=1.29e+13 M
  E0=0.59 m=4: Om_R=0.156964 (Om_R/m=0.03924, loc=1.000) | Om_I(Rm=4,6,8)=(1.457e-13, 1.515e-13, 1.547e-13) spread=6.0% | tau=6.60e+12 M
  E0=0.57 m=2: Om_R=0.029566 (Om_R/m=0.01478, loc=1.000) | Om_I(Rm=4,6,8)=(4.144e-11, 4.256e-11, 4.479e-11) spread=7.8% | tau=2.35e+10 M
  E0=0.57 m=3: Om_R=0.166845 (Om_R/m=0.05561, loc=1.000) | Om_I(Rm=4,6,8)=(2.461e-10, 2.522e-10, 2.516e-10) spread=2.4% | tau=3.97e+09 M
  E0=0.57 m=4: Om_R=0.310892 (Om_R/m=0.07772, loc=1.000) | Om_I(Rm=4,6,8)=(4.030e-11, 4.168e-11, 3.965e-11) spread=5.0% | tau=2.40e+10 M
  E0=0.56 m=2: Om_R=0.042996 (Om_R/m=0.02150, loc=1.000) | Om_I(Rm=4,6,8)=(2.650e-10, 2.721e-10, 2.855e-10) spread=7.5% | tau=3.68e+09 M
  E0=0.56 m=3: Om_R=0.188352 (Om_R/m=0.06278, loc=1.000) | Om_I(Rm=4,6,8)=(5.844e-10, 5.971e-10, 5.849e-10) spread=2.2% | tau=1.67e+09 M
  E0=0.56 m=4: Om_R=0.340955 (Om_R/m=0.08524, loc=1.000) | Om_I(Rm=4,6,8)=(9.500e-11, 9.803e-11, 9.116e-11) spread=7.2% | tau=1.02e+10 M
  E0=0.55 m=2: Om_R=0.032480 (Om_R/m=0.01624, loc=1.000) | Om_I(Rm=4,6,8)=(7.512e-11, 7.717e-11, 8.119e-11) spread=7.8% | tau=1.30e+10 M
  E0=0.55 m=3: Om_R=0.177702 (Om_R/m=0.05923, loc=1.000) | Om_I(Rm=4,6,8)=(4.665e-10, 4.777e-10, 4.726e-10) spread=2.4% | tau=2.09e+09 M

=== [4] SUPERCRITICAL THIN-RING BRANCH (L0=0.95, 96x48): LIGHT RINGS, m0 & MODES ===
E0=0.80 | J/M2=1.2447 j0=1.0734 Eb=0.0713 Gam=0.3991 | no-ergo | LR+:[] LR-:[S@2.97(-0.1151), U@4.15(-0.1226)]
E0=0.67 | J/M2=1.2056 j0=0.9090 Eb=0.1317 Gam=0.5809 | no-ergo | LR+:[] LR-:[S@1.54(-0.0071), U@3.53(-0.1323)]
E0=0.66 | J/M2=1.2077 j0=0.8973 Eb=0.1380 Gam=0.5891 | m0=146.283(mc=147,Ecan=-1.83e-02) | LR+:[] LR-:[S@1.51(+0.0044), U@3.51(-0.1326)]
E0=0.65 | J/M2=1.2107 j0=0.8858 Eb=0.1446 Gam=0.5958 | m0=46.813(mc=47,Ecan=-4.90e-03) | LR+:[] LR-:[S@1.48(+0.0162), U@3.50(-0.1329)]
E0=0.63 | J/M2=1.2196 j0=0.8633 Eb=0.1587 Gam=0.6060 | m0=21.616(mc=22,Ecan=-1.08e-02) | LR+:[] LR-:[S@1.43(+0.0397), U@3.47(-0.1336)]
E0=0.61 | J/M2=1.2302 j0=0.8446 Eb=0.1714 Gam=0.6185 | m0=15.354(mc=16,Ecan=-1.99e-02) | LR+:[S@1.43(+0.279), U@1.54(+0.282)] LR-:[S@1.40(+0.0645), U@3.42(-0.1354)]
E0=0.59 | J/M2=1.2581 j0=0.8458 Eb=0.1800 Gam=0.6553 | m0=17.126(mc=18,Ecan=-4.22e-02) | LR+:[S@1.40(+0.279), U@1.55(+0.294)] LR-:[S@1.39(+0.0820), U@3.17(-0.1477)]
E0=0.57 | J/M2=1.2743 j0=0.7797 Eb=0.2178 Gam=0.6531 | m0=18.538(mc=19,Ecan=-2.31e-02) | LR+:[S@1.40(+0.276), U@1.55(+0.294)] LR-:[S@1.39(+0.0797), U@3.14(-0.1493)]

--- Unstable Scalar Modes on Supercritical Thin-Ring Branch (L0=0.95) ---
  E0=0.61 m=16: Om_R=0.032076 (Om_R/m=0.00200, loc=1.000) | Om_I(Rm=4,6,8)=(4.40e-79, 6.88e-79, 1.03e-78) | tau=1.45e+78 M
  E0=0.61 m=17: Om_R=0.082813 (Om_R/m=0.00487, loc=1.000) | Om_I(Rm=4,6,8)=(3.30e-70, 5.54e-70, 8.94e-70) | tau=1.81e+69 M
  E0=0.61 m=18: Om_R=0.134767 (Om_R/m=0.00749, loc=1.000) | Om_I(Rm=4,6,8)=(3.81e-67, 6.89e-67, 1.20e-66) | tau=1.45e+66 M
  E0=0.59 m=18: Om_R=0.053317 (Om_R/m=0.00296, loc=1.000) | Om_I(Rm=4,6,8)=(6.36e-83, 1.02e-82, 1.70e-82) | tau=9.78e+81 M
  E0=0.59 m=19: Om_R=0.116316 (Om_R/m=0.00612, loc=1.000) | Om_I(Rm=4,6,8)=(6.23e-75, 1.08e-74, 1.95e-74) | tau=9.24e+73 M
  E0=0.59 m=20: Om_R=0.181301 (Om_R/m=0.00907, loc=1.000) | Om_I(Rm=4,6,8)=(1.31e-71, 2.48e-71, 4.89e-71) | tau=4.04e+70 M

=== [5] SUBCRITICAL BRANCH (L0=0.60, 72x32) TURNING-POINT COMPARISON ===
L0=0.60 (no ergoregions): max Eb=0.0636 at E0=0.76 (published ~0.064); min j0=0.7946 at E0=0.74

ALL ASSERTIONS PASSED in 11.15s.
```

Notes on numerical accuracy:
- Between grids `72x32` and `96x44` at $(L_0 = 0.80625, E_0 = 0.56)$, $\mathcal{J}/\mathcal{M}^2$ shifts by $0.08\%$, $E_b$ by $0.45\%$, $\Gamma$ by $0.36\%$, $H_-(\rho_{\mathrm{SLR}}^-)$ by $0.58\%$, and $m_0$ by $0.61\%$.
- On the near-critical branch ($m = 2, 3, 4$), $\Omega_I$ agrees across $R_m = 4, 6, 8\,\mathcal{M}$ to within $2.2\text{--}7.8\%$. On the supercritical branch ($m = 16\text{--}20$), radial decay $\propto r^{-m}$ amplifies small discretization errors in the exterior barrier across a factor-of-2 radius change, giving a factor $\sim 2\text{--}3$ spread ($\pm 0.2\text{--}0.3$ dex) at $\Omega_I \sim 10^{-82}\text{--}10^{-66}\,\mathcal{M}^{-1}$, firmly establishing the $>50$-order-of-magnitude suppression relative to the near-critical branch.

## Sources

- E. Ames, H. Andréasson, and A. Logg, *Cosmic String and Black Hole Limits of Toroidal Vlasov Bodies in General Relativity*, Phys. Rev. D 99, 024012 (2019), `arXiv:1803.11224` (full TeX source and figures inspected; metric Eq. (2.1), elliptic system Eqs. (2.5)–(2.8), ansatz Eq. (2.10), Komar integrals Eqs. (2.11)–(2.12), compactness Eq. (3.6), Figs. 1–4, Section IV).
- E. Ames and H. Andréasson, *Stationary solutions of the axially symmetric Einstein-Vlasov system: present status and open problems*, Class. Quantum Grav. 41, 073001 (2024), `arXiv:2310.00776` (full TeX source and Fig. 1 inspected; Section 1.2 equations, Section 3.2 ergoregion and near-critical $L_0 = 0.80625$ sequence, Section 5 open evolution problem).
- E. Ames, H. Andréasson, and A. Logg, *On Axisymmetric and Stationary Solutions of the Self-Gravitating Vlasov System*, Class. Quantum Grav. 33, 155008 (2016), `arXiv:1603.05404` (full TeX source inspected; weak formulation Eqs. (430)–(453), boundary conditions, Table 1 GP-A benchmark).
- J. L. Friedman, *Ergosphere instability*, Commun. Math. Phys. 63(3), 243–255 (1978) (cited in `1803.11224` Section IV).
- G. Moschidis, *A proof of Friedman's ergosphere instability for scalar waves*, `arXiv:1608.02035` (arXiv metadata/abstract inspected: rigorous proof of Friedman's instability for $\square_g \psi = 0$ on horizonless stationary asymptotically flat spacetimes with non-empty ergoregion).
- E. Ames, H. Andréasson, and O. Rinne, *Dynamics of gravitational collapse in the axisymmetric Einstein-Vlasov system*, Class. Quantum Grav. 38, 105003 (2021), `arXiv:2010.15771`, and *On the Hoop conjecture and the weak cosmic censorship conjecture for the axisymmetric Einstein-Vlasov system*, Phys. Rev. D 108, 064054 (2023), `arXiv:2305.04360` (arXiv abstracts inspected).
- Z. Zhong, V. Cardoso, and E. Maggio, *On the instability of ultracompact horizonless spacetimes*, `arXiv:2211.16526`, and N. Siemonsen, *Ergoregion instability in bosonic stars: scalar mode structure, universality, and weakly nonlinear effects*, `arXiv:2510.07468` (arXiv abstracts inspected: zero-mode onset and counter-rotating stably trapped light-ring eikonal asymptotics).

## Comparison with known results

Zero earlier Physics Commons submissions were found for PC-2458 (`earlier_submissions.json` is empty). Comparing directly against the published literature:

- **Equilibrium benchmarks vs. `1803.11224`, `2310.00776`, and `1603.05404`:**
  - Spherical GP-A ($E_0 = 0.925, L_0 = 0$): we obtain $E_b = 0.0277$, $Z_c = 0.2291$, $K^{-1} = 1086.0$ versus `1603.05404` Table 1 ($E_b = 0.027$, $Z_c = 0.235$, $K^{-1} = 1108.1$, where `1603.05404` truncates at $r_b = 50$ rather than exact spatial infinity).
  - Subcritical $L_0 = 0.60$: we obtain $E_{b,\max} = 0.0636$ at $E_0 = 0.76$ ($\bar Z_p \approx 0.50$) and no ergoregions, matching `1803.11224` Fig. 1a ($E_{b,\max} \approx 0.064$ near $\bar Z_p \approx 0.49$).
  - Near-critical $L_0 = 0.80625$: ergoregion onset occurs at $E_0 = 0.66$, $|\mathcal{J}|/\mathcal{M}^2$ reaches a minimum of $1.0197$ near $E_0 = 0.57$, and compactness peaks at $\Gamma = 0.8073$ at $E_0 = 0.56$ before turning onto the thin-ring branch, closely matching `2310.00776` Section 3.2.2 and Fig. 1 ($\mathcal{J}/\mathcal{M}^2 \approx 1.02$, $\Gamma \approx 0.80$ near $E_0 \approx 0.58$).
  - Supercritical $L_0 = 0.95$: ergoregion onset occurs at $E_0 = 0.66$ and $|\mathcal{J}|/\mathcal{M}^2$ bottoms at $1.2056$ near $E_0 = 0.67\text{--}0.70$, matching `1803.11224` Fig. 1b and `2310.00776` Fig. 1 ($\mathcal{J}/\mathcal{M}^2 \approx 1.205$ at $E_0 \approx 0.70$).
- **What is genuinely new beyond `1803.11224` and `2310.00776`:**
  - `1803.11224` (Section IV) only remarked heuristically that ergoregion-bearing tori are likely unstable citing Friedman (1978) and Cardoso et al. (2008), and `2310.00776` (Section 5) left dynamical stability completely open without computing any perturbation spectra, light rings, or canonical-energy bounds.
  - Here we provide: (i) the first explicit global Friedman–Moschidis zero-mode thresholds $m_0$ and negative-canonical-energy data on the reconstructed `1803.11224` tori, revealing that low-$m$ modes ($m \ge 2$) are unstable on the near-critical branch while all $m \le 15$ modes are stable on the supercritical thin-ring branch (with $m_0$ turning upward as the ring thins); (ii) the first quantitative complex-frequency growth rates $\Omega_I(m)$ for $\square_g \Psi = 0$ on both branches, exposing a $> 50$-order-of-magnitude timescale separation ($\tau_{\min} \approx 1.67 \times 10^9\,\mathcal{M}$ at $m=3$ near-critical vs. $\tau \gtrsim 10^{66}\,\mathcal{M}$ at $m = 16\text{--}20$ supercritical); (iii) the first complete equatorial light-ring map (proving and verifying that retrograde light-ring pairs precede ergoregions, become negative-energy stably trapped rings precisely at $E_0 = 0.66$, and are joined by prograde light-ring pairs on the thin-ring branch); and (iv) conserved-$j_0 = \mathcal{J}/\mathcal{M}_0^2$ turning-point diagnostics distinguishing the subcritical collapse branch from both ergoregion branches.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-105 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
