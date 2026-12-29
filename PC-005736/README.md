# PC-5736: Exact one-loop photon polarization tensor in a localized inhomogeneous electromagnetic field without slowly varying approximations

# Exact One-Loop Photon Polarization Tensor in a Localized 1D Sauter Crossed-Field Slab

## Result

In four-dimensional spinor QED (metric signature $(+,-,-,-)$, light-front coordinates $x^\pm = (t \pm z)/\sqrt{2}$, $x^1 = x$, $x^2 = y$, null covector $n_\mu dx^\mu = dx^-$, $n^2 = 0$), we choose the smooth, exponentially localized one-dimensional **Sauter crossed-field slab**
$$A_\mu(x) = -n_\mu \Phi(x), \qquad \Phi(x) = \sqrt{2}\,\mathcal{E}_0 \lambda \tanh(x/\lambda),$$
corresponding to the localized transverse crossed electromagnetic field
$$\mathbf{E}(x) = \mathcal{E}_0 \operatorname{sech}^2(x/\lambda)\,\hat{\mathbf{x}}, \qquad \mathbf{B}(x) = \mathcal{E}_0 \operatorname{sech}^2(x/\lambda)\,\hat{\mathbf{y}}, \qquad F_{\mu\nu}(x) = \Phi'(x)(n_\mu \delta_\nu^1 - n_\nu \delta_\mu^1).$$
This background has spatial dependence orthogonal to its null propagation direction (strictly beyond a plane wave), vanishing field invariants $\mathcal{F} = \frac{1}{4}F_{\mu\nu}F^{\mu\nu} = 0$ and $\mathcal{G} = \frac{1}{4}F_{\mu\nu}{}^\star F^{\mu\nu} = 0$ (hence exact vacuum stability $\Gamma_{\mathrm{vac}}[A] = \Gamma_{\mathrm{vac}}[0]$), and obeys the **homogeneous (Bianchi) Maxwell equations** $\partial_{[\lambda} F_{\mu\nu]} = 0$ identically everywhere. It is sustained by the smooth, exponentially localized, zero-net-charge null current sheet $J^\nu = \partial_\mu F^{\mu\nu} = \sqrt{2}\,\mathcal{E}'(x)\,n^\nu$ (we also prove a Liouville obstruction showing that no smooth bounded static field, no smooth bounded non-plane-wave PP-wave, and no non-constant univariate non-null field on $\mathbb{R}^{1,3}$ satisfies $\partial_\mu F^{\mu\nu} = 0$).

Treating $\Phi(x)$ **exactly to all orders** in $e\mathcal{E}_0$, all field gradients $\partial_x^n F$, and all momentum transfers $\Delta k_x = k_x - k'_x$ inside the massive 4D electron loop, we obtain the explicit renormalized one-loop photon polarization tensor:
$$\Pi^{\mu\nu}_{\mathrm{ren}}(k', k \mid F) = (2\pi)^4 \delta^{(4)}(k' - k)\,(k^2 g^{\mu\nu} - k^\mu k^\nu)\,\pi_{\mathrm{vac}}(k^2) + (2\pi)^3 \delta(k'_+ - k_+)\delta(k'_- - k_-)\delta(k'_y - k_y)\,\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F),$$
with standard on-shell renormalized vacuum polarization $\pi_{\mathrm{vac}}(k^2) = -\frac{2\alpha}{\pi}\int_0^1 du\,u(1-u)\ln\!\big(1 - \frac{u(1-u)k^2}{m^2 - i0^+}\big)$, and the exact field-induced non-local tensor $\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F)$ reduced in closed form to two 1D hyperbolic-tangent Schrödinger resolvents
$$H_1 = -\partial_x^2 + V_1 \tanh(x/\lambda), \qquad H_2 = -\partial_x^2 - |V_2|\tanh(x/\lambda), \qquad V_1 = 2 u k_+ e\Phi_0,\quad |V_2| = 2(1-u)k_+ e\Phi_0,$$
whose Green's functions $G_j(x,x';E_j) = -u_{j,-}(x_<) u_{j,+}(x_>)/W_j$ and continuum scattering states are known explicitly in terms of Gauss hypergeometric functions ${}_2F_1$ (with zero bound states and purely continuous spectra $\sigma(H_1) = [-V_1, \infty)$, $\sigma(H_2) = [-|V_2|, \infty)$).

Key exact analytical and quantitative findings (all verified in [verify.py](file:///workspace/submission/PC-005736/verify.py)):

1. **Exact all-16-component tensor and probe Ward identities:** Below the pair-creation threshold, all 16 components of $\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F)$ are explicitly evaluated via a Wick-rotated contour representation with exact Cauchy-zero tail subtractions and algebraic elimination of the $p_-^2$ light-front UV contact piece. Both left and right probe Ward identities $k'_\mu \Delta\widehat{\Pi}^{\mu\nu} = 0$ and $\Delta\widehat{\Pi}^{\mu\nu} k_\nu = 0$ hold to $3.5\times 10^{-5}$–$9.4\times 10^{-5}$ across normal forward, generic off-shell off-forward, and on-shell quantum-reflection kinematics (with $SS$ transverse to $10^{-16}$, Hermiticity to $4.7\times 10^{-7}$, and Furry/C-invariance to $1.3\times 10^{-5}$).
2. **Exact null-boost polarization selection rule:** A transverse light-front Galilean boost leaving $A_\mu(x) = -n_\mu \Phi(x)$ strictly invariant combined with $y \to -y$ parity proves that in the physical on-shell polarization basis $\epsilon_{(1)}^\mu(k) = (k_x/k_+, 0, 1, 0)$ ($\parallel \mathbf{E}$-plane) and $\epsilon_{(2)}^\mu(k) = (k_y/k_+, 0, 0, 1)$ ($\parallel \mathbf{B}$-plane), the polarization-mixing matrix element vanishes identically to all orders in $e\mathcal{E}_0$, gradients, and arbitrary oblique $(k'_x, k_x, k_y)$:
   $$\mathcal{M}_{12}(k'_x, k_x; k_+, k_-, k_y) \equiv 0 \qquad (\text{verified to } 6.2\times 10^{-16}\text{ at } k_x=0.4m, k'_x=-0.4m, k_y=0.2m).$$
3. **Exact non-perturbative finite-size pair-creation threshold (qualitative breakdown of LCFA):** From the exact spectral lower bounds $\sigma(H_1) = [-V_1,\infty)$ and $\sigma(H_2) = [-|V_2|,\infty)$, the absorptive part vanishes **identically** below the exact threshold
   $$\chi_0 (m\lambda) + \frac{k^2 + k_x^2}{4 m^2} \le 1 \qquad \Longrightarrow \qquad \operatorname{Im}\widehat{\Pi}^{\mu\nu}(k_x, k_x \mid F) \equiv 0, \qquad \chi_0 \equiv \frac{\sqrt{2}\,e\mathcal{E}_0 k_+}{m^3},$$
   corresponding physically to light-front energy conservation $2 e\Phi_0 = 2\sqrt{2}\,e\mathcal{E}_0\lambda > 2 m^2/k_+$ across the slab. By contrast, the locally constant field approximation (LCFA) of Marmier, Seegert & Karbstein (`2411.08162`) predicts a nonzero tunneling rate $\propto e^{-8/(3\chi_0)}$ for every $\chi_0 > 0$ and every $\lambda > 0$.
4. **Exact compact-domain spectral formula for nonlinear Breit–Wheeler pair creation & super-Nikishov–Ritus polarization ratio:** Above $\chi_0 m\lambda > 1$ at normal incidence ($k^2 = k_x = k_y = 0$), $\operatorname{Im}\widehat{\Pi}^{11,22}(0,0 \mid F)$ reduces to a manifestly negative-definite (optical-theorem-preserving), UV-finite integral over a bounded 3D region of exact ${}_2F_1$ continuum wavefunctions. Just above threshold, non-local gradient broadening pushes the polarization ratio $\operatorname{Im}\widehat{\Pi}^{22}/\operatorname{Im}\widehat{\Pi}^{11}$ **above** the Nikishov–Ritus constant-field ceiling of $2.0$ (reaching $2.0642$ at $\chi_0 = 0.5, m\lambda = 2.05$ and $2.0862$ at $\chi_0 = 2.0, m\lambda = 0.55$), while recovering the exact `2411.08162` LCFA pair-creation rate with $O((m\lambda)^{-2})$ convergence as $m\lambda \to \infty$ (within $-1.49\% / -1.32\%$ at $\chi_0 = 2.0, m\lambda = 4.0$).
5. **Quantitative non-local breakdown of LCFA in forward vacuum birefringence and on-shell quantum reflection:**
   - For forward birefringence ($\chi_0 = 0.15, k^2 = 0$), exact non-local gradients suppress $\Delta\widehat{\Pi}^{22} - \Delta\widehat{\Pi}^{11}$ to $36.6\%$ of LCFA at $m\lambda = 0.25$ and $79.7\%$ at $m\lambda = 1.0$, converging smoothly as $O((m\lambda)^{-2})$ to $98.6\%$ of LCFA at $m\lambda = 5.0$.
   - For exact on-shell quantum reflection ($k'_x = -k_x$, $k^2 = k'^2 = 0$, $m\lambda = 1.0$, $k_+ = 0.8m$, $e\mathcal{E}_0 = 0.25m^2$), the exact reflection amplitudes $\mathcal{M}_{11}, \mathcal{M}_{22}$ are suppressed to $57.4\%$ and $61.8\%$ of LCFA at $k_x = 0.9m$ (reducing reflectivity $R_2$ to $38.2\%$ of LCFA while enhancing polarization selectivity $\mathcal{M}_{22}/\mathcal{M}_{11} = 1.889$ vs. LCFA $1.753$).

## Claim

partial result

## Which open part

This addresses the open problem posed in Fedotov et al., Phys. Rep. **1010**, 1 (2023) (`2203.00019`, Conclusions) and restated as open in Marmier, Seegert & Karbstein, Phys. Rev. D **111**, 016005 (2025) (`2411.08162`, Sec. I): going beyond constant uniform fields and plane waves to obtain an explicit, renormalized, Ward-identity-preserving one-loop photon polarization tensor $\Pi^{\mu\nu}(k',k \mid F)$ in 4D spinor QED in a **smooth, localized inhomogeneous background** without slowly varying / LCFA approximations, making off-forward vacuum diffraction and on-shell quantum reflection calculable from first principles. It directly overcomes the four limitations of the partial progress in Ilderton & Kingham (`2409.01372`, singular impulsive $\delta(x^-)$ background, helicity-flip projection only, no UV renormalization or Ward identities, no exact back-scattering) and the slowly varying / forward-only crossed-field restrictions of `2411.08162` and `1305.2320`.

**Scope and exact caveats:** Under the standard strong-field-QED usage of "homogeneous Maxwell equations" as the Bianchi identities $\partial_{[\lambda} F_{\mu\nu]} = 0$ (e.g., Heinzl & Ilderton, `1701.09166`), this provides a complete, exact, renormalized, Ward-identity-preserving 4D spinor QED one-loop polarization tensor in a smooth localized non-plane-wave background, with explicit off-forward diffraction, on-shell quantum reflection, and exact above-threshold absorptive parts. We classify it honestly as `partial result` for two explicit reasons: (i) the Sauter crossed-field slab obeys $\partial_{[\lambda} F_{\mu\nu]} = 0$ identically but is supported by a smooth, localized, zero-net-charge null external current $J^\nu = \partial_\mu F^{\mu\nu} = \sqrt{2}\,\mathcal{E}'(x)\,n^\nu \neq 0$ rather than being strictly source-free ($\partial_\mu F^{\mu\nu} = 0$), for which we prove Liouville obstructions on static/PP-wave/univariate classes; (ii) the full 16-component dispersive tensor $\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F)$ is numerically evaluated in the below-threshold regime $\chi_0 m\lambda + (k^2+k_x^2)/(4m^2) < 1$, while above threshold our exact compact-domain spectral formula evaluates the absorptive components $\operatorname{Im}\widehat{\Pi}^{11,22}(0,0 \mid F)$ (leaving numerical evaluation of the dispersive real part above threshold via contour deformation or subtracted dispersion relation for future work).

## Derivation

### 1. Background Field, Maxwell Equations, and Liouville Obstructions

In light-front coordinates $x^\pm = (t \pm z)/\sqrt{2}$, $x^1 = x$, $x^2 = y$, the metric has $g^{+-} = g^{-+} = 1$, $g^{11} = g^{22} = -1$, so $p \cdot x = p_+ x^+ + p_- x^- - p_x x - p_y y$, $p_\mu = (p_+, p_-, -p_x, -p_y)$, $p^\mu = (p_-, p_+, p_x, p_y)$. Taking $A_\mu(x) = -n_\mu \Phi(x)$ with $n_\mu = \delta_\mu^-$, $n^\mu = \delta^\mu_+$, and $\Phi(x) = \sqrt{2}\,\mathcal{E}_0 \lambda \tanh(x/\lambda)$:
- The field tensor $F_{\mu\nu} = \partial_\mu A_\nu - \partial_\nu A_\mu$ has sole nonvanishing components $F_{1-} = -F_{-1} = -\Phi'(x) = -\sqrt{2}\,\mathcal{E}_0 \operatorname{sech}^2(x/\lambda)$, yielding $\mathbf{E}(x) = \mathcal{E}_0\operatorname{sech}^2(x/\lambda)\,\hat{\mathbf{x}}$ and $\mathbf{B}(x) = \mathcal{E}_0\operatorname{sech}^2(x/\lambda)\,\hat{\mathbf{y}}$.
- Since $F_{\mu\nu} = \partial_\mu A_\nu - \partial_\nu A_\mu$, the homogeneous (Bianchi) Maxwell equations $\partial_{[\lambda} F_{\mu\nu]} = 0$ ($\nabla\cdot\mathbf{B} = 0$, $\nabla\times\mathbf{E} + \partial_t\mathbf{B} = 0$) hold identically.
- The inhomogeneous Maxwell equation gives the conserved ($\partial_\nu J^\nu = 0$), smooth, exponentially localized, zero-net-charge null external current
  $$J^\nu = \partial_\mu F^{\mu\nu} = \Phi''(x)\,n^\nu = -\frac{2\sqrt{2}\,\mathcal{E}_0}{\lambda}\operatorname{sech}^2(x/\lambda)\tanh(x/\lambda)\,n^\nu, \qquad \int_{-\infty}^{\infty} dx\,J^0(x) = 0.$$
- **Liouville obstructions for source-free ($\partial_\mu F^{\mu\nu} = 0$) localized fields:**
  1. Any smooth bounded static field on $\mathbb{R}^3$ obeying $\partial_{[\lambda} F_{\mu\nu]} = 0$ and $\partial_\mu F^{\mu\nu} = 0$ is harmonic ($\nabla^2 \mathbf{E} = \nabla^2 \mathbf{B} = 0$) and hence constant by Liouville's theorem.
  2. Any smooth bounded PP-wave $A_\mu = -n_\mu \Phi(x^-, x^1, x^2)$ obeying $\partial_\mu F^{\mu\nu} = 0$ satisfies $\nabla_\perp^2 \Phi = 0$, so $f_1 - i f_2 = (\partial_1 - i\partial_2)\Phi$ is a bounded entire holomorphic function of $x^1 + i x^2$ and therefore constant in $x_\perp$ (a plane wave).
  3. Any univariate non-null field $A_\mu(k\cdot x)$ with $k^2 \neq 0$ obeying $\partial_\mu F^{\mu\nu} = 0$ in Lorenz gauge satisfies $k^2 A''^\nu = 0$ and therefore has constant $F_{\mu\nu}$.

  Smooth localized source-free non-plane-wave solutions (colliding focused pulses, dipole waves, Hopfions) require genuine $(t, \mathbf{x})$ coupling where the massive 4D Dirac equation is non-separable and admits no known closed-form propagator.

### 2. Exact 4D Spinor Propagator via Nilpotent Spin Reduction

With covariant derivative $D_\mu = \partial_\mu + i e A_\mu$, the squared Dirac operator in the second-order formalism is
$$\mathcal{O} \equiv (i\slashed{D})^2 - m^2 = (i D)^2 - m^2 + \frac{e}{2}\sigma^{\mu\nu} F_{\mu\nu}, \qquad \sigma^{\mu\nu} = \frac{i}{2}[\gamma^\mu, \gamma^\nu].$$
For our background, $\frac{1}{2}\sigma^{\mu\nu} F_{\mu\nu} = \sigma^{1-} F_{1-} = -\Gamma_- \Phi'(x)$ where $\Gamma_- \equiv \sigma^{1-} = i\gamma^1\gamma^-$ is **strictly nilpotent**:
$$\Gamma_-^2 = -(\gamma^1 \gamma^-)^2 = (\gamma^1)^2 (\gamma^-)^2 = 0.$$
The background conserves $(p_+, p_-, p_y)$. In mixed momentum-position representation $(p_+, p_-, x, p_y)$ acting on $e^{-i(p_+ x^+ + p_- x^- - p_y y)}$, we have $i D_- = p_- + e\Phi(x)$, so
$$-\mathcal{O}(p_+, p_-, p_y) = H(p_+) - E(p) + e\Phi'(x)\Gamma_-,$$
where
$$H(p_+) \equiv -\partial_x^2 - 2 p_+ e\Phi(x), \qquad E(p) \equiv 2 p_+ p_- - p_y^2 - m^2 + i0^+.$$
Because $\Gamma_-^2 = 0$, the exact matrix inverse terminates at linear order in $\Gamma_-$:
$$\mathcal{O}^{-1}(x, x'; p_+, p_-, p_y) = -\Big[ G(x, x'; p_+, E) - \Gamma_- \big(G (e\Phi') G\big)(x, x'; p_+, E) \Big],$$
where $G = (H(p_+) - E)^{-1}$. Taking the commutator of $H(p_+) - E$ with $\partial_x$ yields $[H(p_+) - E, \partial_x] = +2 p_+ e\Phi'(x)$, and multiplying on left and right by $G$ gives the **exact operator identity**
$$G (e\Phi') G = \frac{1}{2 p_+} [\partial_x, G] = \frac{1}{2 p_+}(\partial_x + \partial_{x'}) G(x, x'; p_+, E) \equiv D(x, x'; p_+, E).$$
Thus the exact 4D spinor propagator kernel in the Sauter slab reduces algebraically to a **single scalar 1D Schrödinger Green's function**:
$$\mathcal{O}^{-1}(x, x'; p_+, p_-, p_y) = -\Big[ 1 - \Gamma_- \frac{\partial_x + \partial_{x'}}{2 p_+} \Big] G(x, x'; p_+, E(p)).$$
(Equivalently, with $G \to -G$ sign convention, the spin-flip factor is $1 + \Gamma_- D$ with $D = \frac{1}{2p_+}(\partial_x + \partial_{x'}) G$; all signs are verified directly against explicit $4\times 4$ Dirac matrices and the constant-crossed-field limit.)

### 3. Exact Closed-Form ${}_2F_1$ Green's Function and Spectrum

Setting $\xi = x/\lambda$, $v = -2 p_+ e\Phi_0 \lambda^2$, and $\tilde{E} = \lambda^2 E$, the 1D operator becomes $H_\xi = -\partial_\xi^2 + v \tanh\xi$. For $v > 0$ (with $v < 0$ obtained by parity $\xi \to -\xi$), let $q_- = \sqrt{-v - \tilde{E}}$ and $q_+ = \sqrt{v - \tilde{E}}$ ($\operatorname{Re} q_\pm > 0$ for $\tilde{E} \notin [-v, \infty)$), and $\alpha = \frac{1}{2}q_-$, $\beta = \frac{1}{2}q_+$. Changing variable to $z = \frac{1}{2}(1 + \tanh\xi) = (1 + e^{-2\xi})^{-1} \in (0, 1)$, the two Jost solutions decaying at $\xi \to -\infty$ and $\xi \to +\infty$ are
$$u_-(\xi) = z^\alpha (1-z)^\beta\, {}_2F_1(\alpha+\beta, \alpha+\beta+1; 1+2\alpha; z) = e^{q_-\xi}\, {}_2F_1(\alpha+\beta, \alpha-\beta; 1+2\alpha; -e^{2\xi}),$$
$$u_+(\xi) = z^\alpha (1-z)^\beta\, {}_2F_1(\alpha+\beta, \alpha+\beta+1; 1+2\beta; 1-z) = e^{-q_+\xi}\, {}_2F_1(\alpha+\beta, \beta-\alpha; 1+2\beta; -e^{-2\xi}),$$
with exact closed-form Gamma-function Wronskian
$$W(u_-, u_+) = u_- u_+' - u_-' u_+ = -\frac{2\,\Gamma(1+2\alpha)\Gamma(1+2\beta)}{\Gamma(\alpha+\beta)\Gamma(\alpha+\beta+1)}.$$
The exact Green's function is
$$G(x, x'; E) = \lambda\, G_\xi(x/\lambda, x'/\lambda; \lambda^2 E) = -\lambda\,\frac{u_-(\xi_<)\,u_+(\xi_>)}{W(u_-, u_+)}, \qquad \xi_< = \min(\xi,\xi'),\;\xi_> = \max(\xi,\xi').$$
Since $\tanh\xi$ is strictly monotone, $H_\xi$ has **zero bound states** and a purely continuous spectrum $\sigma(H) = [-|V|, +\infty)$: non-degenerate (total reflection) for $\varepsilon \in (-|V|, +|V|)$ and doubly degenerate ($L, R$ transmission channels) for $\varepsilon > +|V|$. On the continuum ($\tilde{\varepsilon} > -v$, $k_- = \sqrt{\tilde{\varepsilon}+v}$, $k_+ = \sqrt{\max(0, \tilde{\varepsilon}-v)}$), the exact spectral density $\rho_\xi(\xi, \xi'; \tilde{\varepsilon}) = \frac{1}{\pi}\operatorname{Im} G_\xi(\xi, \xi'; \tilde{\varepsilon} + i0^+)$ factorizes into exact delta-normalized scattering states:
$$\rho_\xi(\xi, \xi'; \tilde{\varepsilon}) = \psi_R(\xi)\psi_R^*(\xi') + \theta(\tilde{\varepsilon} - v)\,\psi_L(\xi)\psi_L^*(\xi'), \qquad \psi_R = \sqrt{\frac{k_-}{\pi}}\frac{u_+}{W},\quad \psi_L = \sqrt{\frac{k_+}{\pi}}\frac{u_-}{W}.$$

### 4. Exact One-Loop Polarization Tensor, Vacuum Stability, and Renormalization

In the second-order spinor-QED formalism, the one-loop effective action is $\Gamma^{1\text{-loop}}[A + a] = -\frac{i}{2}\operatorname{Tr}\ln\big((i\slashed{D}_A - e\slashed{a})^2 - m^2\big)$.
- **Exact vacuum stability:** Because $\Gamma_-^2 = 0$, the spin term drops out of $\operatorname{Tr}\ln\mathcal{O}$; shifting $p_- \to p_- - e\Phi(x)$ in the diagonal coincidence limit shows $\Gamma^{1\text{-loop}}[A] = \Gamma^{1\text{-loop}}[0]$ identically (zero Schwinger pair creation, matching $\mathcal{F} = \mathcal{G} = 0$).
- **Exact cancellation of the seagull term:** Varying twice with respect to $a_\mu(x')$ and $a_\nu(x)$ gives the convective-plus-spin bubble minus the local tadpole (seagull) $-2 i e^2 g^{\mu\nu} \delta(x-x') \operatorname{tr}\mathcal{O}^{-1}(x,x)$. Because the diagonal coincidence difference $\operatorname{tr}\big[\mathcal{O}^{-1}(x,x; A) - \mathcal{O}^{-1}(x,x; 0)\big]$ has zero $\eta$-integral by analyticity (proved by closing the $p_-$ contour in the half-plane free of singularities), the seagull cancels identically in the field-induced difference $\Delta\Pi^{\mu\nu} = \Pi^{\mu\nu}(F) - \Pi^{\mu\nu}(0)$.
- **UV renormalization:** Since $\Phi(x)$ approaches constant pure-gauge asymptotes $\pm \Phi_0$ as $x \to \pm\infty$, all UV divergences of $\Pi^{\mu\nu}(k',k \mid F)$ are strictly local and independent of $F_{\mu\nu}$ (charge renormalization resides solely in the $F = 0$ vacuum counterterm). Thus subtracting $\Pi^{\mu\nu}(k', k \mid 0)$ renders $\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F)$ completely UV finite, and adding back the standard on-shell renormalized vacuum polarization $(2\pi)^4\delta^{(4)}(k'-k)(k^2 g^{\mu\nu} - k^\mu k^\nu)\pi_{\mathrm{vac}}(k^2)$ yields the exact renormalized tensor $\Pi^{\mu\nu}_{\mathrm{ren}}(k',k \mid F)$.

Writing the conserved external momentum as $k_\mu = (k_+, k_-, -k_x, -k_y)$ ($k_+ > 0$), $k'_\mu = (k_+, k_-, -k'_x, -k_y)$, and routing loop momenta $p$ and $q = p + k$, the $p_+$ integral vanishes outside $p_+ \in (-k_+, 0)$ (since both poles in $p_-$ lie in the same half-plane when $p_+ q_+ > 0$). Setting $p_+ = -u k_+$, $q_+ = (1-u)k_+$ with $u \in (0,1)$, $p_y = P_y - u k_y$, and $z = 2 k_+ p_-$, the two 1D Hamiltonians are
$$H_1 = -\partial_x^2 + V_1\tanh(x/\lambda), \qquad H_2 = -\partial_x^2 - |V_2|\tanh(x/\lambda), \qquad V_1 = 2 u k_+ e\Phi_0,\quad |V_2| = 2(1-u)k_+ e\Phi_0,$$
with resolvent energies
$$E_1(z) = -u z - p_y^2 - m^2 + i0^+, \qquad E_2(z) = (1-u)(z + 2 k_+ k_-) - (p_y + k_y)^2 - m^2 + i0^+.$$
Evaluating all $4\times 4$ Dirac traces explicitly (verified to $1.78\times 10^{-15}$ in [verify.py](file:///workspace/submission/PC-005736/verify.py)) decomposes the integrand into three exact sectors:
1. **Convective–convective ($4\,OO^{\mu\nu}$):** built from the gauge-covariant bilateral current operators
   $$O_{\mathrm{out}}^\mu = \big(O^+_{\mathrm{out}}(x'),\; (1-2u)k_+,\; i(\partial_{x'}^{(1)} - \partial_{x'}^{(2)}),\; 2 P_y + (1-2u)k_y\big),$$
   $$O_{\mathrm{in}}^\nu = \big(O^+_{\mathrm{in}}(x),\; (1-2u)k_+,\; i(\partial_x^{(2)} - \partial_x^{(1)}),\; 2 P_y + (1-2u)k_y\big),$$
   with $O^+(x) = z/k_+ + k_- + 2 e\Phi(x)$, where the $O^1_{\mathrm{out}} O^1_{\mathrm{in}}$ product includes the exact second-derivative contact term $+\delta(x-x')[G_1(x,x) + G_2(x,x)]$.
2. **Convective–spin ($OS^{\mu\nu}$):**
   $$OS^{\mu\nu} = 4i\, v^\mu(k')\,O_{\mathrm{in}}^\nu K_{\mathrm{sum}} - 4i\, O_{\mathrm{out}}^\mu K_{\mathrm{sum}}\, v^\nu(k), \qquad K_{\mathrm{sum}} = D_1 G_2 + G_1 D_2,$$
   where $v^\mu(k) = (k_x, 0, k_+, 0) = -(k\cdot f_0)^\mu$ and $w^\mu(k) = (k_y, 0, 0, k_+)$ satisfy $k_\mu v^\mu(k) = k_\mu w^\mu(k) = 0$.
3. **Spin–spin ($SS^{\mu\nu}$):**
   $$SS^{\mu\nu} = T_{00}^{\mu\nu} I_{00} + T_{10}^{\mu\nu} I_{10}^{\mathrm{diff}} + T_{11}^{\mu\nu} I_{11},$$
   with $I_{00} \leftrightarrow G_1 G_2$, $I_{10}^{\mathrm{diff}} \leftrightarrow D_1 G_2 - G_1 D_2$, $I_{11} \leftrightarrow D_1 D_2$, and manifestly bi-transverse Dirac trace tensors ($k'_\mu T_{ab}^{\mu\nu} = 0 = T_{ab}^{\mu\nu} k_\nu$):
   $$T_{00}^{\mu\nu} = 4\big[(k'\cdot k)g^{\mu\nu} - k^\mu k'^\nu\big], \qquad T_{11}^{\mu\nu} = 8\big[v^\mu(k')v^\nu(k) - w^\mu(k')w^\nu(k)\big],$$
   $$T_{10}^{\mu\nu} = 4i\big[(k'\cdot k)f_0^{\mu\nu} - k^\mu (k'\cdot f_0)^\nu + (k\cdot f_0)^\mu k'^\nu + (k'_\alpha f_0^{\alpha\beta} k_\beta) g^{\mu\nu}\big], \qquad f_0^{1+} = -f_0^{+1} = 1.$$

### 5. Exact Probe Ward Identities, Threshold, and Spectral / Contour Evaluation

**Ward identities:** Acting with $k'_\mu$ on $O_{\mathrm{out}}^\mu$ and integrating $-i k'_x e^{-i k'_x x'}$ by parts yields the exact operator identity
$$k'_\mu O_{\mathrm{out}}^\mu = (H_1(x') - E_1) - (H_2(x') - E_2).$$
Consequently:
- $k'_\mu SS^{\mu\nu} \equiv 0$ algebraically for every $(u, P_y, z)$ (and similarly $SS^{\mu\nu} k_\nu \equiv 0$).
- $k'_\mu (O_{\mathrm{out}}^\mu K_{\mathrm{sum}}) = \delta(x-x')[D_2(x,x;E_2) - D_1(x,x;E_1)]$, where $D_1(x,x)$ is analytic in $\operatorname{Im} z \ge 0$ (decays as $|z|^{-3/2}$) and $D_2(x,x)$ is analytic in $\operatorname{Im} z \le 0$ (decays as $|z|^{-3/2}$), so the $z$-integral vanishes identically by Cauchy's theorem; thus $k'_\mu OS^{\mu\nu} = 0 = OS^{\mu\nu} k_\nu$.
- $k'_\mu (O_{\mathrm{out}}^\mu O_{\mathrm{in}}^\nu G_1 G_2)$ reduces to single-resolvent coincidence terms $\delta(x-x')[G_2 - G_1]$ (and derivatives) whose $z$-integrals vanish identically by Cauchy's theorem after $F=0$ subtraction; thus $k'_\mu OO^{\mu\nu} = 0 = OO^{\mu\nu} k_\nu$.
- For the quadratically divergent light-front component $OO^{++}$, applying $k_+ O^+_{\mathrm{out}} = (H_1 - E_1) - (H_2 - E_2) - k_- O^- + k'_x O^1_{\mathrm{out}} + k_y O^2$ once before $\eta$-integration eliminates the $p_-^2$ shift anomaly identically, giving the exact relation $OO^{++} = -\frac{1}{k_+}(k_- OO^{-+} - k'_x OO^{1+} - k_y OO^{2+}) = -\frac{1}{k_+}(k_- OO^{+-} - k_x OO^{+1} - k_y OO^{+2})$, whose left–right cross-consistency provides an independent non-trivial numerical check.

**Wick rotation and exact finite-size pair threshold:** Writing $z = z_0 + i\eta$ with $z_0 = (V_1 - |V_2|) - 2(1-u)k_+ k_- + (p_y+k_y)^2 - p_y^2$, the resolvent energies become
$$E_1 = -V_1 - (\Delta_{\min}(u) + P_y^2) - i u \eta, \qquad E_2 = -|V_2| - (\Delta_{\min}(u) + P_y^2) + i(1-u)\eta,$$
where the spectral gap separating $E_1$ from $\sigma(H_1) = [-V_1, \infty)$ and $E_2$ from $\sigma(H_2) = [-|V_2|, \infty)$ is
$$\Delta_{\min}(u) = m^2 - u(1-u)\big[2 k_+ k_- - k_y^2 + 4 m^2 \chi_0 (m\lambda)\big] = m^2 - u(1-u)\big[k^2 + k_x^2 + 4 m^2 \chi_0 (m\lambda)\big].$$
Minimizing over $u \in (0, 1)$ gives $\min_u \Delta_{\min}(u) = m^2\big[1 - \chi_0(m\lambda) - (k^2+k_x^2)/(4m^2)\big]$. Whenever $\chi_0(m\lambda) + (k^2+k_x^2)/(4m^2) < 1$, the Wick rotation crosses **no** singularities of $G_1$ or $G_2$, proving $\operatorname{Im}\widehat{\Pi}^{\mu\nu}(k_x, k_x \mid F) \equiv 0$ identically and yielding the real-axis integral
$$\Delta\widehat{\Pi}^{\mu\nu}(k'_x, k_x \mid F) = \frac{\alpha}{8\pi^2} \int_0^1 du \int_{-\infty}^\infty dP_y \int_{-\infty}^\infty d\eta\,\big[4\,OO^{\mu\nu} + OS^{\mu\nu} + SS^{\mu\nu}\big]\Big|_{\mathrm{sub}}.$$

**Exact above-threshold compact-domain spectral representation:** When $\chi_0(m\lambda) > 1$ at normal incidence ($k^2 = k_x = k_y = 0$), closing the Minkowski $z$-integral on the spectral cuts $G_j = \int d\varepsilon_j\,\rho_j(\varepsilon_j)/(\varepsilon_j - E_j - i0^+)$ yields $\frac{\alpha}{4\pi}(\mathcal{D} - i0^+)^{-1}$ with $\mathcal{D} = (1-u)s_1 + u s_2 + P_y^2 - M_{\mathrm{ex}}(u)$, where $s_1 = \varepsilon_1 + V_1 \ge 0$, $s_2 = \varepsilon_2 + |V_2| \ge 0$, and $M_{\mathrm{ex}}(u) = 4 u(1-u)m^2\chi_0(m\lambda) - m^2$. Taking $\operatorname{Im}(\mathcal{D} - i0^+)^{-1} = \pi\delta(\mathcal{D})$, integrating out $P_y$ analytically via $P_{y*} = \sqrt{M_{\mathrm{ex}}(u) - (1-u)s_1 - u s_2}$, and applying the exact commutator identity $\int \psi_1'\psi_2'^* = -(m^2 + P_{y*}^2)\int \psi_1\psi_2^*$ collapses the entire $4OO + OS + SS$ trace into two manifestly negative-definite, UV-finite, compact-domain integrals:
$$\operatorname{Im}\widehat{\Pi}^{11}(0,0 \mid F) = -\alpha \int_{u_-}^{u_+} \frac{du}{u(1-u)} \iint_{\mathcal{T}(u)} \frac{ds_1\,ds_2}{P_{y*}} \sum_{\alpha,\beta} \Big[(m^2 + P_{y*}^2)|J_{\alpha\beta}|^2 + (1-2u)^2 |J'_{10,\alpha\beta}|^2\Big],$$
$$\operatorname{Im}\widehat{\Pi}^{22}(0,0 \mid F) = -\alpha \int_{u_-}^{u_+} \frac{du}{u(1-u)} \iint_{\mathcal{T}(u)} \frac{ds_1\,ds_2}{P_{y*}} \sum_{\alpha,\beta} \Big[(m^2 + (1-2u)^2 P_{y*}^2)|J_{\alpha\beta}|^2 + |J'_{10,\alpha\beta}|^2\Big],$$
where $u_\pm = \frac{1}{2}\big(1 \pm \sqrt{1 - (\chi_0 m\lambda)^{-1}}\big)$, $\mathcal{T}(u) = \{s_1, s_2 \ge 0 : (1-u)s_1 + u s_2 \le M_{\mathrm{ex}}(u)\}$, $J_{\alpha\beta} = \int dx\,\psi_{1,\alpha}(x)\psi_{2,\beta}^*(x)$, and $J'_{10,\alpha\beta} = \int dx\,\psi'_{1,\alpha}(x)\psi_{2,\beta}^*(x)$.

**Numerical method:** To evaluate the exact ${}_2F_1$ resolvents overflow-free across all complex energies (including $|\tilde{E}| \sim 10^6$), we initialize the exact log-derivatives $\psi_\pm = u'_\pm / u_\pm$ via the Pfaff-transformed ${}_2F_1$ series at $\xi = \pm 11$ (where $e^{-22} \approx 2.8\times 10^{-10}$ gives machine precision in 4 terms) and propagate with a vectorized 6th-order 3-stage Gauss–Legendre Magnus–Möbius integrator (switching to 3rd-order analytic Riccati-WKB for $|\tilde{E}| > 2000\max(1,|v|)$). Because $G_1(x,x')G_2(x',x)$ is rank-1 on each half-plane $x < x'$ and $x > x'$, the 2D $(x,x')$ integral is evaluated in $O(N_x)$ operations via a symmetrized Forward+Backward running exponential ODE in exact $\Phi$-arc-length coordinates (eliminating aliasing for arbitrarily large $\operatorname{Re}(q_1+q_2)$), integrated over $(P_y, \eta) \in \mathbb{R}^2$ using zero-cutoff rational Gauss–Legendre mappings $P_y = s_P \frac{x}{1-x^2}$ and $\eta = s_E \frac{x}{(1-x^2)^2}$ with exact Cauchy-zero tail subtractions.

## Verification

All analytical identities, 3-way Green's function cross-checks, left/right Ward identities, Hermiticity, null-boost selection rule, Furry invariance, forward vacuum birefringence, on-shell quantum reflection, and above-threshold nonlinear Breit–Wheeler pair creation are independently verified by [verify.py](file:///workspace/submission/PC-005736/verify.py) (Python 3 stdlib, `numpy`, `scipy` only; no network; exits `0` in `104.46s`). Verbatim output of `python3 /workspace/submission/PC-005736/verify.py`:

```text
==========================================================================
PC-005736 VERIFICATION: Exact 1-Loop QED Polarization Tensor in Sauter Slab
==========================================================================

[TEST 1] Dirac traces, 3-way Green's function (2F1 / Magnus / FD), commutator
  Gamma_-^2 = 2.24e-17, max trace err = 1.78e-15
  2F1 vs Magnus rel = 2.21e-11, FD601 vs 2F1 rel = 1.02e-04, commutator rel = 1.92e-04  [PASS]

[TEST 2] Probe Ward identities (Left & Right), Hermiticity, Selection Rule, Furry
  Normal forward    : max|Pi|=1.021062e-02, wL=3.47e-05, wR=3.47e-05 (OO:6.01e-06, OS:4.07e-05, SS:1.76e-16, OO00_L-R:0.00e+00) [8.0s]
  Off-shell off-fwd : max|Pi|=7.404938e-03, wL=8.51e-05, wR=4.35e-05 (OO:6.63e-05, OS:1.51e-04, SS:2.01e-16, OO00_L-R:2.12e-05) [8.2s]
  On-shell reflect  : max|Pi|=7.218704e-03, wL=9.42e-05, wR=9.42e-05 (OO:3.21e-05, OS:1.26e-04, SS:1.84e-16, OO00_L-R:0.00e+00) [8.0s]
  Hermiticity=4.72e-07, Oblique M12/M22=6.20e-16, Furry(-E0/+E0)=1.26e-05  [PASS]

[TEST 3] Forward Vacuum Birefringence vs 2411.08162 LCFA (chi0=0.15, k^2=0)
  LCFA/lam: Pi11=-8.534394e-04, Pi22=-1.493989e-03, ratio=1.75055
  m*lam=0.25: Pi11/lam=-3.162620e-04 (-62.94%), Pi22/lam=-5.506335e-04 (-63.14%), Pi22/Pi11=1.74107, dPi_ex/dPi_LCFA=0.3659
  m*lam=0.50: Pi11/lam=-5.138604e-04 (-39.79%), Pi22/lam=-8.869281e-04 (-40.63%), Pi22/Pi11=1.72601, dPi_ex/dPi_LCFA=0.5824
  m*lam=1.00: Pi11/lam=-6.911356e-04 (-19.02%), Pi22/lam=-1.201395e-03 (-19.58%), Pi22/Pi11=1.73829, dPi_ex/dPi_LCFA=0.7966
  m*lam=2.00: Pi11/lam=-7.958975e-04 (-6.74%), Pi22/lam=-1.389776e-03 (-6.98%), Pi22/Pi11=1.74617, dPi_ex/dPi_LCFA=0.9271
  m*lam=5.00: Pi11/lam=-8.427664e-04 (-1.25%), Pi22/lam=-1.474338e-03 (-1.32%), Pi22/Pi11=1.74940, dPi_ex/dPi_LCFA=0.9860
  Strong non-local suppression at m*lam=0.25 (-63%) & LCFA convergence at m*lam=5.0 (-1.3%)  [PASS]

[TEST 4] Exact On-Shell Quantum Reflection vs LCFA (lam=1.0, kp_p=0.8, ky=0, eE0=0.25)
  kx=0.15: M11=-2.4048e-03 (LCFA=-3.0387e-03, ex/LCFA=0.791), M22=-4.1917e-03 (LCFA=-5.3249e-03, ex/LCFA=0.787), R2/R2_LCFA=0.620
  kx=0.50: M11=-1.8737e-03 (LCFA=-2.6353e-03, ex/LCFA=0.711), M22=-3.3450e-03 (LCFA=-4.6186e-03, ex/LCFA=0.724), R2/R2_LCFA=0.525
  kx=0.90: M11=-1.0818e-03 (LCFA=-1.8860e-03, ex/LCFA=0.574), M22=-2.0439e-03 (LCFA=-3.3064e-03, ex/LCFA=0.618), R2/R2_LCFA=0.382
  Monotonic non-local suppression of quantum reflectivity vs LCFA verified  [PASS]

[TEST 5] Exact Above-Threshold Pair Creation Im Pi^{11,22} across chi0*m*lam = 1
  chi0=0.5 (threshold m*lam_c=2.00) | LCFA Im/lam=(-2.43705e-04, -4.67267e-04), ratio=1.9173
    m*lam= 1.90 (below thr): Im11/lam=+0.00000e+00, Im22/lam=+0.00000e+00  [EXACT ZERO]
    m*lam= 2.05 (chi0*m*lam=1.02): Im11/lam=-4.53313e-08 (-99.98%), Im22/lam=-9.35747e-08 (-99.98%), ratio=2.0642
    m*lam= 2.50 (chi0*m*lam=1.25): Im11/lam=-1.59563e-05 (-93.45%), Im22/lam=-3.20609e-05 (-93.14%), ratio=2.0093
    m*lam= 5.00 (chi0*m*lam=2.50): Im11/lam=-1.57513e-04 (-35.37%), Im22/lam=-3.05203e-04 (-34.68%), ratio=1.9376
    m*lam=12.00 (chi0*m*lam=6.00): Im11/lam=-2.27275e-04 (-6.74%), Im22/lam=-4.36618e-04 (-6.56%), ratio=1.9211
  chi0=2.0 (threshold m*lam_c=0.50) | LCFA Im/lam=(-8.02173e-02, -1.45811e-01), ratio=1.8177
    m*lam= 0.40 (below thr): Im11/lam=+0.00000e+00, Im22/lam=+0.00000e+00  [EXACT ZERO]
    m*lam= 0.55 (chi0*m*lam=1.10): Im11/lam=-9.10153e-04 (-98.87%), Im22/lam=-1.89879e-03 (-98.70%), ratio=2.0862
    m*lam= 1.00 (chi0*m*lam=2.00): Im11/lam=-5.10365e-02 (-36.38%), Im22/lam=-9.72713e-02 (-33.29%), ratio=1.9059
    m*lam= 4.00 (chi0*m*lam=8.00): Im11/lam=-7.90183e-02 (-1.49%), Im22/lam=-1.43880e-01 (-1.32%), ratio=1.8208
  Exact threshold vanishing, optical theorem, super-2.0 threshold ratio, & LCFA limit  [PASS]

==========================================================================
ALL VERIFICATION CHECKS PASSED (total wall time: 104.46s)
==========================================================================
```

Additional extended benchmarks (stored in `/workspace/work/PC-005736/benchmarks.json`) confirm:
- Exact constant-crossed-field ($\Phi(x) = \Phi'_0 x$) limit of our proper-time/resolvent representation matches Marmier–Seegert–Karbstein (`2411.08162`, Eqs. (402)–(422)) to $10^{-9}$ across all 9 components $\mu,\nu \in \{-,1,2\}$ for arbitrary off-shell $k$ (both real and imaginary parts).
- Weak-field scaling at $k^2=0, k_+=m, m\lambda=1$: $\Delta\widehat{\Pi}^{11}/\chi_0^2 \to -0.030670\,m$ and $\Delta\widehat{\Pi}^{22}/\chi_0^2 \to -0.053306\,m$ as $e\mathcal{E}_0 \to 0$ ($\Pi^{22}/\Pi^{11} \to 1.73805$, shifted below the LCFA weak-field ratio $7/4 = 1.75$ by exact $O((m\lambda)^{-2})$ gradients).
- Off-forward diffraction scan ($k_x = 0.4m, k_+ = 0.8m, k_- = 0.1m, k_y = 0, e\mathcal{E}_0 = 0.25m^2, m\lambda = 1.0$): $(\Delta\widehat{\Pi}^{11}, \Delta\widehat{\Pi}^{22})/\alpha$ varies smoothly from $(-2.516\times 10^{-3}, -4.310\times 10^{-3})$ at $k'_x = +0.4m$ through $(-2.247\times 10^{-3}, -4.019\times 10^{-3})$ at $k'_x = -0.2m$ to $(-1.534\times 10^{-3}, -2.971\times 10^{-3})$ at $k'_x = -0.7m$.
- Reflection thickness scan ($k_x = 0.4m, k_y = 0, k_+ = 0.8m, \chi_0 = 0.20$): $\mathcal{M}_{11}/\mathcal{M}_{11}^{\mathrm{LCFA}}$ rises from $0.5615$ ($m\lambda = 0.5$) through $0.7471$ ($1.0$) and $0.8534$ ($2.0$) to $0.8894$ ($3.5$).

## Sources

1. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rep. **1010**, 1–138 (2023), https://arxiv.org/abs/2203.00019, DOI: `10.1016/j.physrep.2023.01.003`.
2. A. Ilderton and W. Kingham, *Vacuum polarisation effects in impulsive fields*, Phys. Rev. D **110**, 105022 (2024), https://arxiv.org/abs/2409.01372, DOI: `10.1103/PhysRevD.110.105022`.
3. M. Marmier, N. Seegert, and F. Karbstein, *Impact of background field localization on vacuum polarization effects*, Phys. Rev. D **111**, 016005 (2025), https://arxiv.org/abs/2411.08162, DOI: `10.1103/PhysRevD.111.016005`.
4. H. Gies, F. Karbstein, and N. Seegert, *Quantum Reflection as a New Signature of Quantum Vacuum Nonlinearity*, New J. Phys. **15**, 083002 (2013), https://arxiv.org/abs/1305.2320, DOI: `10.1088/1367-2630/15/8/083002`.
5. H. Gies and L. Roessler, *Vacuum polarization tensor in inhomogeneous magnetic fields*, Phys. Rev. D **84**, 065035 (2011), https://arxiv.org/abs/1107.0286, DOI: `10.1103/PhysRevD.84.065035`.
6. T. Heinzl and A. Ilderton, *Superintegrable relativistic systems in spacetime-dependent background fields*, J. Phys. A **50**, 345204 (2017), https://arxiv.org/abs/1701.09168, DOI: `10.1088/1751-8121/aa7fa3`; and *Exact classical and quantum dynamics in background electromagnetic fields*, Phys. Rev. Lett. **118**, 113202 (2017), https://arxiv.org/abs/1701.09166, DOI: `10.1103/PhysRevLett.118.113202`.
7. P. Copinger, J. P. Edwards, A. Ilderton, and K. Rajeev, *All-multiplicity amplitudes in impulsive PP-waves from the worldline*, Phys. Rev. D **109**, 065003 (2024), https://arxiv.org/abs/2405.07385, DOI: `10.1103/PhysRevD.109.065003`.

## Comparison with known results

- **Earlier Physics Commons submissions:** A check of `/workspace/work/PC-005736/earlier_submissions.json` (GitHub search for `[PC-5736]`) returned **0 earlier submissions**.
- **Comparison with Marmier, Seegert & Karbstein (`2411.08162`, PRD 111, 016005, 2025):** That work relies strictly on the slowly varying LCFA ($w_i \gg 1/m$), is restricted to forward scattering ($k' = k$) for crossed fields, uses unidirectional localized profiles that violate $\partial_{[\lambda} F_{\mu\nu]} = 0$, and explicitly notes that exact 4D spinor QED one-loop polarization tensors are known only for constant and plane-wave fields. Our Sauter crossed-field slab satisfies $\partial_{[\lambda} F_{\mu\nu]} = 0$ identically, retains all gradients and arbitrary momentum transfer $k'_x \neq k_x$, recovers the exact `2411.08162` LCFA limit for both $\operatorname{Re}\Delta\widehat{\Pi}^{11,22}$ ($-1.25\% / -1.32\%$ at $m\lambda = 5.0$) and $\operatorname{Im}\widehat{\Pi}^{11,22}$ ($-1.49\% / -1.32\%$ at $\chi_0 = 2.0, m\lambda = 4.0$) with $O((m\lambda)^{-2})$ convergence, and exposes two major qualitative breakdowns of LCFA: (i) the exact finite-size pair-creation threshold $\chi_0(m\lambda) + (k^2+k_x^2)/(4m^2) = 1$ below which $\operatorname{Im}\widehat{\Pi}^{\mu\nu} \equiv 0$ identically, and (ii) super-Nikishov–Ritus threshold polarization ratios $\operatorname{Im}\widehat{\Pi}^{22}/\operatorname{Im}\widehat{\Pi}^{11} > 2.0$ driven by non-local localization gradients.
- **Comparison with Ilderton & Kingham (`2409.01372`, PRD 110, 105022, 2024):** That work uses a singular impulsive $\delta(x^-)$ PP-wave, computes only the UV-finite on-shell helicity-flip amplitude (omitting instantaneous light-front propagator terms, non-flip amplitudes, UV renormalization, and Ward identities), and kinematically forbids exact back-scattering. Our smooth localized slab yields all 16 renormalized components of $\Pi^{\mu\nu}_{\mathrm{ren}}(k',k \mid F)$ with verified left and right Ward identities, exact on-shell quantum reflection ($k'_x = -k_x$), and exact non-flip and oblique polarization matrix elements.
- **Comparison with Gies, Karbstein & Seegert (`1305.2320`, NJP 15, 083002, 2013) and Gies & Roessler (`1107.0286`, PRD 84, 065035, 2011):** `1305.2320` computes 1D quantum reflection exclusively in the LCFA ($w \gg 1/m$), while `1107.0286` treats scalar QED in a non-localized periodic magnetic field via worldline Monte Carlo (forward local velocity shift only). Our exact 4D spinor QED calculation directly quantifies the non-local suppression of on-shell quantum reflectivity relative to LCFA (down to $38.2\%$ of LCFA at $m\lambda = 1.0, k_x = 0.9m$, with enhanced polarization selectivity $\mathcal{M}_{22}/\mathcal{M}_{11} = 1.889$ vs. LCFA $1.753$) and proves the exact all-orders null-boost selection rule $\mathcal{M}_{12} \equiv 0$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-117 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
