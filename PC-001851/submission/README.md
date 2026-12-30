# PC-001851: Front-Pinning/Melting Dichotomy in Postulated Bounded Monotone Quenched-Disorder MCT and Hard-Sphere Benchmark of a Chong-Type MCT+ECNLE Hopping Closure

## Result

We establish two strictly scoped results for 3D hard spheres (PY/VW $S(k)$, $\sigma=1$, $\tau_0=1$):

1. **Pinning vs. Melting Dichotomy in Postulated Bounded Monotone Spatially Coupled MCT (Quenched Disorder, $t\to\infty$):**
   Unlike the $\beta$-regime SBR equation of Laudicina, Janssen, & Szamel (arXiv:2512.13082, 2512.13092; unbounded $g\in(-\infty,\infty)$), we analyze a **postulated bounded model** ($0\le\phi_k(\mathbf{x},t)\le 1$) with quenched disorder $s(\mathbf{x})$ and symmetric normalized kernel $K\ge 0$ as $t\to\infty$:
   - **Theorems 1A–1B:** $\lim_{t\to\infty}\phi_k(\mathbf{x},t)=f_k^{\max}(\mathbf{x})$. Across a planar interface ($f\equiv 0$ on $x\le 0$), let $p_{++}^\ge[K]\equiv\iint_{u,v\ge 0} K\,du\,dv$. If $p_{++}^\ge>0$, a step sub-solution proves finite, $\ell$-independent pinning ($v_{\rm pin}\le 4/p_{++}^\ge$ in $F_2$; all bivariate Gaussians $K_\alpha$, $\alpha\in(-1,1]$). If $p_{++}^\ge=0$ (incl. $\alpha=-1$, $v=-u$), **the glass melts for all finite couplings** on a 1D lattice and continuum (Volterra–Gronwall; grid threshold $4\sqrt{2\pi}\,\ell/\Delta x\to\infty$). The $F_2$ gradient ODE converges iff $\alpha>-1/2$, while nonlocal $K_\alpha$ pins on $(-1,1]$ ($v_{\rm pin}^{\rm Gauss}=4.204\text{--}11.245$ on $\alpha=+1\to -0.90$; $\infty$ at $-1$).
   - **3D Hard Spheres ($M=100$) & Scope:** Tested $\alpha\in[0,1]$ kernels pin within $\sigma_{\rm pin}<0.48\,\Delta\sigma$ ($\Delta\sigma=0.06708$): PY ($\phi_c=0.515912$) $[0.51869,0.52663]$; VW ($\phi_c=0.525155$) $[0.52788,0.53591]$. Negative $\alpha\in[-0.90,-0.25]$ widens PY $\phi_{\rm pin}$ to $0.53256\text{--}0.59512$ ($0.74\text{--}3.53\,\Delta\sigma$), melting at $\alpha=-1$. 3D cavities obey Gibbs–Thomson ($A_{\rm GT}\approx 0.046$) and 30,720-mode 3D quenched-disorder PY runs ($\alpha=0$) re-arrest by $\phi=0.525\text{--}0.526$. Explicit witnesses prove the microscopic vertex (arXiv:2512.13092, Eq. 597) is **not** monotone (sign flip $-36.5135<0$; Bochner $1.5301>1$), confining Result 1 to this model.

2. **Phenomenological Chong-Type MCT + ECNLE Closure, $1/f_q^s$ Audit & Benchmarks:**
   We use S.-H. Chong's continued-fraction kernel (*PRE* **78**, 041501, 2008, arXiv:0807.4274, Eqs. 3b, 14, 15), $\hat{m}_k^{\rm eff}=\hat{m}_k/(1+\delta_k\hat{m}_k)$ with $\delta_k\propto[1-\sin(ka)/(ka)]/(f_k^s S_k)$, taking $\Gamma_{\rm hop}$ and $\Delta r$ from ECNLE (Mirigian & Schweizer 2014), omitting $1/f_k^s$ in the baseline and testing restored $1/f_k^s$. **Theorem 2:** Any $\delta_k>0$ ensures Stieltjes monotonicity, $O(t^2)/O(t^4)$ sum rules, $k\to 0$ conservation, ergodicity by construction, and Newtonian–Brownian equivalence ($\tau^{\rm N}/\tau^{\rm B}=1.000003$ at $0.58$). Vs. Brambilla et al. (2009) Exp/MC on $[0.50,0.595]$, unshifted log$_{10}$ RMS is $0.878/0.775$ dec (PY base), $0.953/0.852$ (PY+$1/f_k^s$), $0.740/0.625$ (VW), vs. $0.238/0.177$ (MS-ECNLE); shifted RMS is $0.505\text{--}0.524$/$0.395\text{--}0.410$. Restoring $1/f_k^s$ cuts $\tau(\phi_c)$ $35\%$ ($5.22\to 3.42\,\tau_0$; $0.947\times$ at $0.58$). Steepness ($45.9\times$/$46.6\times$ vs. $255\text{--}565\times$) and Weysser $F(7.4,t)$ (RMS $=0.115$, $\beta_K\approx 0.985$ vs. $0.638$) reveal fragility/stretching deficits; 9 ansätze separate sensitive $\phi_{{\rm act},50}\in[<0.440,0.503]$ from invariant $\phi_{{\rm el},50}\approx 0.546$, $\phi_c^{\rm app}\approx 0.570$.

## Claim

partial result

## Which open part

PC-1851 asks for a microscopic dynamical theory, from interactions and equilibrium structure, predicting $F(k,t)$ and $\tau_\alpha$ through the crossover from MCT caging near $T_c$ ($\phi_c$) to thermally activated relaxation under Newtonian or Brownian dynamics, and quantifying where activated rearrangements become important.

Following Laudicina, Janssen, & Szamel (arXiv:2512.13082, 2512.13092)—retagged as `progress` in Issue #545 for $\beta$-regime rounding while leaving $\alpha$-regime relaxation, deep supercooling, and activation open—two sub-questions remain:
1. In postulated bounded ($0 \le \phi_k \le 1$) spatially coupled quenched-disorder MCT as $t \to \infty$, which spatial kernels pin fronts versus melt completely, and is the microscopic hard-sphere vertex (arXiv:2512.13092, Eq. 597) monotone?
2. How does an ECNLE-parametrized Chong-type (arXiv:0807.4274) continued-fraction hopping closure perform against published hard-sphere data—omitting versus restoring Chong's $1/f_q^s$—and which milestones are barrier-driven versus ansatz-dependent?

This `partial result` resolves (1) in the postulated monotone class (proving the $p_{++}^\ge$ dichotomy and non-monotonicity of Eq. 597, leaving a controlled long-time theory open) and benchmarks (2) across 9 ansätze, quantifying its intermediate-$\phi$, fragility, and stretching discrepancies.

## Derivation

### 1. Microscopic 3D Hard-Sphere Structure Factors and Ideal MCT Critical Manifold

For 3D monodisperse hard spheres of diameter $\sigma = 1$ at packing fraction $\phi$ and number density $\rho = 6\phi/\pi$, the Wertheim–Thiele Percus–Yevick (PY) direct correlation function is $c(r) = -\lambda_1 - 6\phi\lambda_2 r - \frac{1}{2}\phi\lambda_1 r^3$ for $0 \le r \le 1$ and $0$ for $r > 1$, with $\lambda_1 = (1+2\phi)^2/(1-\phi)^4$ and $\lambda_2 = -(1+\phi/2)^2/(1-\phi)^4$. Exact 3D Fourier transformation yields
$$\rho c(k) = -24\phi \left[ \lambda_1 \frac{I_1(k)}{k} + 6\phi \lambda_2 \frac{I_2(k)}{k} + \frac{1}{2}\phi \lambda_1 \frac{I_4(k)}{k} \right], \qquad S(k) = \frac{1}{1 - \rho c(k)},$$
where $I_n(k) = \int_0^1 r^n \sin(kr)\,dr$. To assess sensitivity to static liquid-state input, we also implement the Verlet–Weis (VW) hard-sphere structure factor with effective packing fraction $\phi_w = \phi - \phi^2/16$, rescaled diameter $d_w = (\phi_w/\phi)^{1/3}$, Carnahan–Starling contact matching $A = g_{\text{CS}}(1) - g_{\text{PY}}(1/d_w; \phi_w)$, exact excluded-shell subtraction on $r \in [d_w, 1]$, and decay parameter $\mu = A / [2\int_{d_w}^1 r^2 g_{\text{PY}}(r/d_w; \phi_w)\,dr]$.

In bipolar coordinates ($p = |\mathbf{q}|$, $q = |\mathbf{k}-\mathbf{q}|$), the 3D microscopic collective MCT memory functional for $\phi_k(t) = F(k,t)/S(k)$ is
$$m_k[\phi] = \frac{\rho S(k)}{32\pi^2 k^5} \int_0^\infty dp\, p \int_{|k-p|}^{k+p} dq\, q \, \Big[ (k^2 + p^2 - q^2) c(p) + (k^2 + q^2 - p^2) c(q) \Big]^2 S(p) S(q) \phi_p \phi_q.$$
Discretizing on $k_i = (i + \tfrac{1}{2})\Delta k$ ($M = 100$, $\Delta k = 0.4$, $k_{\max} = 40$) gives the non-negative symmetric bilinear tensor $W_{ijl}(\phi) \ge 0$ with $m_i[\phi] = \sum_{j,l} W_{ijl}(\phi)\phi_j\phi_l$. Solving the $(2M+1)$-dimensional fold system
$$\frac{f_i}{1 - f_i} - m_i[f;\phi] = 0, \qquad \left[\operatorname{diag}\!\left(\frac{1}{(1-f)^2}\right) - \frac{\partial m}{\partial f}(f;\phi)\right] v = 0, \qquad \sum_i v_i = 1$$
by Newton's method to residual $< 10^{-13}$ yields $(\phi_c, \lambda, a, b, \gamma, C_{\text{sep}})$ for both PY ($0.51591213, 0.735202, 0.3116, 0.5825, 2.4631, 1.5432$; self-localization length $r_s = 0.07460$) and VW ($0.52515463, 0.761616, 0.2990, 0.5391, 2.5996, 1.4435$).

For the tagged-particle (incoherent) nonergodicity parameter / Lamb–Mössbauer factor $f_k^s(\phi)$ entering S.-H. Chong's (2008) hopping kernel below, the 3D self-MCT fixed-point equation is
$$\frac{f_k^s}{1 - f_k^s} = m_k^s[f, f^s] = \frac{\rho}{16\pi^2 k^5} \int_0^\infty dp\, p\, c(p)^2 S(p) f_p \int_{|k-p|}^{k+p} dq\, q\, (k^2 + p^2 - q^2)^2 f_q^s.$$
Using the exact analytic sub-cell antiderivative $\int_a^b q(A - q^2)^2\,dq = [(A - a^2)^3 - (A - b^2)^3]/6$ ($A = k^2 + p^2$) on each grid bin intersected with $[|k-p|, k+p]$ eliminates the small-$k$ midpoint discretization error at $k_0 = \Delta k/2$, reproducing the exact small-$k$ expansion $f_k^s = 1 - k^2 r_s^2 + O(k^4)$ ($f_{0.2}^{s,c} = 0.999778$ vs. $e^{-k_0^2 r_s^2} = 0.999777$ at $\phi_c$, and $f_{7.0}^{s,c} = 0.7608$, rising to $f_{7.0}^s(0.58) = 0.9694$ and $f_{7.0}^s(0.60) = 0.9792$).

### 2. Exact Front-Pinning vs. Total-Melting Dichotomy for Postulated Bounded Monotone Spatially Coupled MCT

#### 2.1 Postulated Model and Exact Scope Relative to Laudicina, Janssen, & Szamel (`2512.13082`, `2512.13092`)
In Laudicina, Janssen, & Szamel (arXiv:2512.13082, Eqs. 5–6; arXiv:2512.13092, Eqs. 574–600), resummation of leading divergent rainbow-dressed susceptibility diagrams near $\phi_c$ maps onto an off-diagonal stochastic MCT-like equation for $F_u(\mathbf{k}_+, \mathbf{k}_-; t, 0)$ driven by **time-dependent** colored Gaussian auxiliary fields $u_{\mathbf{q}}^\pm(t)$ with causal correlator $\llbracket u_{\mathbf{q}}^+(t) u_{\mathbf{q}'}^-(t') \rrbracket = F_{\mathrm{MCT}}(q, t-t')(2\pi)^d\delta(\mathbf{q}-\mathbf{q}')\Theta(t-t')$. Only in the asymptotic $\beta$-regime ($|\varepsilon| \ll 1$, $q \ll 1$), where $F_{\mathrm{MCT}}(q, t-t') \approx F_c(q)$ is approximately constant on the $\beta$-timescale, does the linear combination $u_{\mathbf{q}}(t) = u_{\mathbf{q}}^+(t) + n_c u_{\mathbf{q}}^-(t)$ become effectively quenched, yielding Rizzo's SBR equation for the unbounded $\beta$-scaling field $g(\mathbf{x}, t) \in (-\infty, \infty)$:
$$\sigma + s(\mathbf{x}) + \Gamma \nabla^2 g(\mathbf{x}, t) + \lambda g^2(\mathbf{x}, t) - \frac{d}{dt}\int_0^t g(\mathbf{x}, t - t') g(\mathbf{x}, t') \, dt' = 0, \qquad \langle s(\mathbf{x}) s(\mathbf{x}') \rangle = \Delta\sigma^2 \delta^{(3)}(\mathbf{x}-\mathbf{x}'),$$
with microscopic 3D PY constants $\lambda = 0.735$, $\Gamma = 0.0708\,\sigma^2$, and $\Delta\sigma^2 = 0.0045$. The authors state explicitly in PRL (`2512.13082`, Discussion) that their scheme is controllable in the $\beta$-regime asymptotically close to the avoided dynamical transition, that access to $\alpha$-regime predictions is only indirect, and that deep supercooling lies outside its scope (and similarly in PRE `2512.13092`, Discussion).

To test what happens if one **postulates** a bounded, monotone, spatially nonlocal MCT extension with **time-independent (quenched)** local disorder $s(\mathbf{x})$ extrapolated all the way to $t \to \infty$, we study the model family
$$\tau_k \partial_t \phi_k(\mathbf{x}, t) + \phi_k(\mathbf{x}, t) + \int_0^t \mathcal{M}_k[\phi(\cdot, t-t')](\mathbf{x})\,\partial_{t'}\phi_k(\mathbf{x}, t')\,dt' = 0, \qquad \phi_k(\mathbf{x}, 0) = 1,$$
$$\mathcal{M}_k[\phi](\mathbf{x}) = \sum_{p, r} W_{kpr}\big(\phi_{\text{loc}}(\mathbf{x})\big) \iint K(\mathbf{u}, \mathbf{v})\, \phi_p(\mathbf{x}+\mathbf{u})\, \phi_r(\mathbf{x}+\mathbf{v})\,d\mathbf{u}\,d\mathbf{v},$$
where $K(\mathbf{u}, \mathbf{v}) \ge 0$ is symmetric under $(\mathbf{u}, \mathbf{v}) \leftrightarrow (\mathbf{v}, \mathbf{u})$ and $(\mathbf{u}, \mathbf{v}) \leftrightarrow (-\mathbf{u}, -\mathbf{v})$, and normalized ($\iint K = 1$). Because $\phi_k \in [0, 1]$, liquid regions cannot diverge to $-\infty$ as in unbounded SBR; their maximum liquidizing pull is bounded by the liquid fixed point $\phi_k = 0$.

**Theorem 1A (Dynamical-to-Static Maximality for Postulated Monotone Bounded MCT).**
*On any finite or countable spatial discretization with composite index $\alpha = (\mathbf{x}, k)$, because $\mathcal{M}_\alpha[\phi] = \sum_{\beta,\gamma} \widetilde{W}_{\alpha\beta\gamma}\phi_\beta\phi_\gamma$ has non-negative coefficients $\widetilde{W}_{\alpha\beta\gamma} \ge 0$, the Götze–Sjögren monotonicity and maximum principle applies verbatim: the monotone map $T_\alpha[f] = \mathcal{M}_\alpha[f]/(1 + \mathcal{M}_\alpha[f])$ iterated from $f^{(0)} \equiv 1$ decreases monotonically to the unique maximal fixed point $f_\alpha^{\max} \in [0, 1]$, and $\lim_{t\to\infty} \phi_\alpha(t) = f_\alpha^{\max}$. In particular, $f_\alpha^{\max} \ge f_\alpha^*$ for any sub-solution satisfying $0 \le f_\alpha^* \le T_\alpha[f^*]$.*

#### 2.2 Theorem 1B: Exact First-Quadrant Dichotomy Across $\alpha \in [-1, 1]$ (Pinning vs. Total Melting)
Theorem 1A alone does not supply a strictly positive sub-solution $f^* > 0$. Consider a 1D planar liquid/glass interface where the left half-space $x \le 0$ is held completely liquid ($f(x) \equiv 0$ for $x \le 0$) and the right half-space $x > 0$ has uniform bulk coupling $v$ (in $F_2$) or $W(\phi)$ (in $M$-mode hard spheres). Projecting $K$ onto the normal coordinate $x$ gives a symmetric normalized non-negative 1D kernel $K(u, v) \ge 0$ with leg variance $\ell^2 = \langle u^2 \rangle > 0$ and leg correlation $\alpha = \langle uv \rangle / \ell^2 \in [-1, 1]$. Define its **first-quadrant mass**:
$$p_{++}^\ge[K] \equiv \iint_{u \ge 0,\; v \ge 0} K(u, v)\,du\,dv \in [0, 1].$$

**Theorem 1B (Exact First-Quadrant Pinning/Melting Dichotomy).**
*Consider the half-space fixed-point equation $f(x) = T[f](x)$ for $x > 0$ with liquid boundary $f(x) \equiv 0$ for $x \le 0$.*
1. **Strict Pinning when $p_{++}^\ge[K] > 0$:**
   - *Scalar $F_2$:* Let $v \ge 4 / p_{++}^\ge[K]$, and define the step function $f^*(x) = c\,\mathbf{1}_{x > 0}$ with $c = f_+(v\,p_{++}^\ge) \equiv \frac{1}{2}\big(1 + \sqrt{1 - 4/(v\,p_{++}^\ge)}\big) > 0$. For every $x > 0$, since $x + u > 0$ and $x + v > 0$ whenever $u \ge 0, v \ge 0$,
     $$\mathcal{M}[f^*](x) = v c^2 \iint_{x+u>0,\; x+v>0} K(u, v)\,du\,dv \ge v c^2 \iint_{u \ge 0,\; v \ge 0} K(u, v)\,du\,dv = v\,p_{++}^\ge\, c^2 = \frac{c}{1 - c}.$$
     Hence $T[f^*](x) \ge c = f^*(x)$ for all $x > 0$: $f^*$ is a strictly positive sub-solution. By Theorem 1A, $f^{\max}(x) \ge f_+(v\,p_{++}^\ge) > 0$ for all $x > 0$, proving the finite, $\ell$-independent upper bound
     $$4 \le v_{\text{pin}}[K] \le \frac{4}{p_{++}^\ge[K]} < \infty.$$
   - *$M$-mode hard spheres:* Identically, whenever the uniformly rescaled kernel $p_{++}^\ge[K]\,W(\phi)$ admits a nonzero homogeneous glass fixed point $f_k^{\text{bulk}}(p_{++}^\ge W(\phi)) > 0$, the step profile $f_k^*(x) = f_k^{\text{bulk}}(p_{++}^\ge W(\phi))\mathbf{1}_{x > 0}$ satisfies $\mathcal{M}_k[f^*](x) \ge p_{++}^\ge m_k[f^{\text{bulk}}] = f_k^{\text{bulk}}/(1-f_k^{\text{bulk}})$, proving permanent pinning at finite $\phi_{\text{pin}}[K] < 1$ whenever $p_{++}^\ge[K] > 0$ and the bulk kernel grows unboundedly with $\phi$.
   - *Bivariate Gaussian family $K_\alpha$:* Parameterizing $(u, v) = (a Z_1 + b Z_2, a Z_1 - b Z_2)\ell$ with independent $Z_1, Z_2 \sim \mathcal{N}(0, 1)$, $a = \sqrt{(1+\alpha)/2}$, $b = \sqrt{(1-\alpha)/2}$, Sheppard's orthant identity gives
     $$p_{++}(\alpha) = \mathbb{P}(u \ge 0, v \ge 0) = \frac{1}{4} + \frac{1}{2\pi}\arcsin(\alpha) > 0 \quad \forall \alpha \in (-1, 1],$$
     and factorizes the 2D convolution into two exact 1D operations $\mathcal{M}[f] = v\,(K_a * g_b)$, where $g_b(y) = \mathbb{E}_{Z_2}[f(y + b\ell Z_2)f(y - b\ell Z_2)]$ vanishes identically for $y \le 0$. Thus every bivariate Gaussian with $\alpha \in (-1, 1]$ pins at a finite $v_{\text{pin}}(\alpha) \le 4/p_{++}(\alpha)$.

2. **Total Melting for ALL Finite Couplings when $p_{++}^\ge[K] = 0$ (Including the $\alpha = -1$, $v = -u$ Counterexample):**
   - *1D Lattice ($M_i = v f_{i-1} f_{i+1}$, $f_0 = 0$, $i \ge 1$):* Here $K$ puts weight $\tfrac{1}{2}$ on $(+1, -1)$ and $(-1, +1)$, so $p_{++}^\ge = 0$. At site $i = 1$, $M_1 = v f_0 f_2 = 0 \implies f_1 = 0$. Inductively, if $f_{i-1} = 0$ then $M_i = v f_{i-1} f_{i+1} = 0 \implies f_i = 0$ for all $i \ge 1$ and all $v > 0$.
   - *Continuum Volterra–Gronwall Proof:* Suppose $K(u, v) \ge 0$ is supported in $\{uv \le 0\}$ with $p_{++}^\ge[K] = 0$ (in particular $\alpha = -1$: $K(u, v) = k(u)\delta(u + v)$ with continuous symmetric density $k$) and bounded marginal $C_{\text{marg}} \equiv \sup_{s > 0}\int_0^\infty K(u, -s)\,du < \infty$ (for $K_{-1}$ Gaussian of width $\ell$, $C_{\text{marg}} = k(0) = 1/(\sqrt{2\pi}\ell)$). For any fixed point $f \in [0, 1]$ and any $x > 0$, every pair $(u, v)$ in the support has one non-positive coordinate; by symmetry between $(u, v)$ and $(v, u)$ and $0 \le f \le 1$,
     $$f(x) = \frac{\mathcal{M}[f](x)}{1 + \mathcal{M}[f](x)} \le \mathcal{M}[f](x) \le 2 v \int_{u \ge 0}\int_{-x < v \le 0} K(u, v)\,f(x + v)\,dv\,du \le 2 v C_{\text{marg}} \int_0^x f(y)\,dy.$$
     Iterating this linear Volterra inequality starting from $f(y) \le 1$ yields by induction
     $$0 \le f(x) \le \frac{(2 v C_{\text{marg}} x)^n}{n!} \xrightarrow[n\to\infty]{} 0 \qquad \forall x > 0, \; \forall v \in (0, \infty).$$
     Hence $f^{\max}(x) \equiv 0$: the entire glass melts for **every finite $v > 0$**. For full $M$-mode hard spheres, letting $F(x) \equiv \max_k f_k(x)$ and $\|W(\phi)\|_1 \equiv \max_k \sum_{p,r} W_{kpr}(\phi) < \infty$ gives $F(x) \le 2 C_{\text{marg}} \|W(\phi)\|_1 \int_0^x F(y)\,dy \implies F(x) \equiv 0$ for all $\phi < 1$.
   - *Exact Resolution of the Discrete-Grid Self-Term Effect:* On a finite spatial grid $x_i = (i + \tfrac{1}{2})\Delta x$ ($i \ge 0$), discretizing $K_{-1}(u, v) = k(u)\delta(u+v)$ introduces a discrete atom $k_0(\Delta x) = 1/\sum_{m\in\mathbb{Z}} e^{-m^2\Delta x^2/(2\ell^2)} = \frac{\Delta x}{\sqrt{2\pi}\ell}[1 + O(e^{-2\pi^2\ell^2/\Delta x^2})]$ at $m = 0$, which lives in $\{u \ge 0, v \ge 0\}$. At the boundary site $i = 0$, all $m \ne 0$ vanish so $M_0 = v k_0(\Delta x) f_0^2$. If $v < 4/k_0(\Delta x)$, then $f_0 = 0$, and strong induction on $i$ yields $M_i = v k_0(\Delta x) f_i^2 \implies f_i = 0$ for all $i \ge 0$; if $v \ge 4/k_0(\Delta x)$, site $0$ self-pins. Thus the discrete-grid threshold is **exactly**
     $$v_{\text{pin}}^{\text{grid}}(-1; \Delta x) = \frac{4}{k_0(\Delta x)} = 4\sqrt{2\pi}\,\frac{\ell}{\Delta x} \xrightarrow[\Delta x \to 0]{} \infty,$$
     explaining both why numerical Gaussian iteration melts completely across $v = 4.3\text{--}50$ at $\ell/\Delta x = 8$ and why a finite grid threshold appears only at $40.11, 80.21, 160.42$ for $\ell/\Delta x = 4, 8, 16$.

#### 2.3 Gradient-ODE First Integral ($\alpha > -1/2$) vs. Nonlocal Continuum Bivariate Gaussian ($\alpha > -1$)
Expanding a symmetric normalized non-negative kernel $K(u, v)$ to $O(\ell^2 \nabla^2)$ gives
$$\iint K(u, v) f(x+u) f(x+v)\,du\,dv = f^2 + \ell^2\big[f f'' + \alpha (f')^2\big] + O(\ell^4 \nabla^4), \qquad \alpha = \frac{\langle uv\rangle}{\ell^2} \in [-1, 1].$$
For $F_2$, the 2nd-order gradient ODE $v\ell^2(f f'' + \alpha (f')^2) = \frac{f}{1-f} - vf^2$ with continuous boundary condition $f(0) = 0$ has exact integrating factor $f^{2\alpha - 1} f'$, giving
$$\frac{d}{dx}\!\left[\frac{v\ell^2}{2} f^{2\alpha}(f')^2\right] = f^{2\alpha - 1}\!\left(\frac{f}{1-f} - vf^2\right) f', \qquad I_\alpha(v) \equiv \int_0^{f_+(v)} f^{2\alpha - 1}\!\left(\frac{f}{1-f} - vf^2\right) df \le 0.$$
Near $f \to 0^+$, the integrand behaves as $f^{2\alpha}$, so $I_\alpha(v)$ **converges if and only if $\alpha > -1/2$** (under $u = f^{2\alpha+1}$, $I_\alpha(v) = \frac{1}{2\alpha+1}\int_0^{f_+^{2\alpha+1}} [(1-u^{1/(2\alpha+1)})^{-1} - v u^{1/(2\alpha+1)}]\,du$), and $v_{\text{coex}}^{\text{ODE}}(\alpha) \sim (2\alpha + 1)^{-1} \to \infty$ as $\alpha \to -1/2^+$. For $\alpha \le -1/2$, no continuous ODE front with $f(0) = 0$ exists. However, the **true nonlocal integral equation** does not enforce continuity at $x = 0$: whenever $p_{++}(\alpha) > 0$, a jump discontinuity $f(0^+) > 0$ forms at the liquid wall, allowing permanent pinning throughout $(-1, -1/2]$ as well, with $v_{\text{pin}}^{\text{Gauss}}(\alpha)$ diverging only at $\alpha \to -1^+$ where $p_{++}(\alpha) \to 0$. For full $M = 100$ 3D PY hard spheres, this widens $\phi_{\text{pin}}(\alpha)$ from the narrow $[0.51869, 0.52663]$ band ($\sigma_{\text{pin}}/\Delta\sigma \in [0.124, 0.478]$) for the tested $\alpha \in [0, 1]$ kernels up to $0.54332$ ($\alpha = -0.50$, $1.222\,\Delta\sigma$), $0.56587$ ($\alpha = -0.75$, $2.228\,\Delta\sigma$), $0.59512$ ($\alpha = -0.90$, $3.532\,\Delta\sigma$), and total melting at $\alpha = -1.00$.

#### 2.4 Non-Monotonicity of the Microscopic Inhomogeneous Hard-Sphere MCT Vertex (`2512.13092` Eq. 597)
Does the microscopic hard-sphere dynamics select a monotone kernel $K \ge 0$ in our postulated class? In Laudicina, Janssen, & Szamel (arXiv:2512.13092, Eq. 597), the off-diagonal irreducible memory kernel couples wavevector pairs $(\mathbf{k}_+, \mathbf{k}_-) = (\bar{\mathbf{k}} \pm \tfrac{1}{2}\mathbf{q})$ via
$$M_u^{\mathrm{irr}}(\mathbf{k}_+, \mathbf{k}_-) = \frac{n D_0}{2}\iint \frac{d\mathbf{p}_+\,d\mathbf{p}_-}{(2\pi)^{2d}}\, \tilde{v}_{\mathbf{k}_+}(\mathbf{p}_+, \mathbf{k}_+ - \mathbf{p}_+)\,\tilde{v}_{\mathbf{k}_-}(\mathbf{p}_-, \mathbf{k}_- - \mathbf{p}_-)\, F_u(\mathbf{p}_+, \mathbf{p}_-)\, F_u(\mathbf{k}_+ - \mathbf{p}_+, \mathbf{k}_- - \mathbf{p}_-),$$
where $\tilde{v}_{\mathbf{k}}(\mathbf{p}, \mathbf{r}) = [\mathbf{k}\cdot\mathbf{p}\,c(p) + \mathbf{k}\cdot\mathbf{r}\,c(r)]/k^2$. Setting $\mathbf{q}_1 = \mathbf{p}_+ - \mathbf{p}_-$ and $\mathbf{q}_2 = (\mathbf{k}_+ - \mathbf{p}_+) - (\mathbf{k}_- - \mathbf{p}_-)$, the spatial Fourier transform of the real-space kernel at fixed internal wavevectors $(\bar{\mathbf{k}}, \bar{\mathbf{p}})$ is $W(\mathbf{q}_1, \mathbf{q}_2) = \tilde{v}_{\mathbf{k}_+}(\mathbf{p}_+, \mathbf{r}_+)\,\tilde{v}_{\mathbf{k}_-}(\mathbf{p}_-, \mathbf{r}_-)$. If the corresponding real-space kernel $K(\mathbf{u}, \mathbf{v})$ were non-negative, Bochner's theorem and the triangle inequality would force $|W(\mathbf{q}_1, \mathbf{q}_2)| \le W(\mathbf{0}, \mathbf{0})$ for all $(\mathbf{q}_1, \mathbf{q}_2)$. Direct evaluation with PY $c(k)$ at $\phi_c = 0.515912$ provides two explicit witnesses:
1. *Direct sign flip:* at $\bar{\mathbf{k}} = (0,0,5)$, $\bar{\mathbf{p}} = (0,0,5.5)$, $\mathbf{q}_1 = (0,0,2)$, $\mathbf{q}_2 = \mathbf{0}$, $\tilde{v}_+\tilde{v}_- = -36.5135 < 0$.
2. *Strict Bochner / non-negativity violation:* at $\bar{\mathbf{k}} = (0,0,7)$, $\bar{\mathbf{p}} = (0,0,6)$, $\mathbf{q}_1 = (0,0,3)$, $\mathbf{q}_2 = \mathbf{0}$, $|W(\mathbf{q}_1, \mathbf{0})|/W(\mathbf{0}, \mathbf{0}) = 1.5301 > 1$.

Therefore, the microscopic inhomogeneous hard-sphere MCT vertex is **not** a non-negative spatial kernel, so Theorems 1A–1B do not directly apply to the microscopic off-diagonal kernel of arXiv:2512.13092. Establishing or refuting long-time re-arrest in physical hard spheres would require a controlled $\alpha$-regime microscopic derivation retaining the sign-indefinite vertex, time-dependent auxiliary-field correlations $F(q, t-t')$, and higher-order multi-point fluctuations.

#### 2.5 3D Spherical Cavity Pinning & 3D Quenched-Disorder Simulations (Within the Postulated $\alpha = 0$ Model)
Within the postulated $\alpha = 0$ (Case 3, $M[K * f]$) model, a 3D spherical liquid cavity $f_k(r) \equiv 0$ for $r \le R$ adds radial curvature $+\frac{2}{r}f'$ (exact 3D Gaussian kernel $(K_{3\text{D}} * f)(r) = \frac{1}{\sqrt{2\pi}\ell r}\int_R^\infty r'[e^{-(r-r')^2/(2\ell^2)} - e^{-(r+r')^2/(2\ell^2)}] f(r')\,dr'$), yielding $\phi_c < \phi_{\text{pin}}^{(3\text{D})}(R) < \phi_{\text{pin}}^{(1\text{D})}$ and the Gibbs–Thomson scaling $\phi_{\text{pin}}^{(1\text{D})} - \phi_{\text{pin}}^{(3\text{D})}(R) \simeq A_{\text{GT}}/(R/\ell)$ ($A_{\text{GT}} \approx 0.046$ for PY $M = 80$). Within this postulated static-disorder bounded model, direct 3D quenched-disorder simulations ($L = 8$, $M = 60$, $a = 1.0\,\sigma$, $\Gamma = 0.0708$, $\Delta\sigma^2 = 0.0045$, Case 3) transition from ergodic relaxation at $\phi = 0.5200 > \phi_c = 0.51884$ to global re-arrest by $\phi = 0.5250\text{--}0.5260$ ($\langle f(k^*, \infty)\rangle = 0.882\text{--}0.900$ across three independent seeds, despite $36\text{--}41\%$ locally liquid sites).

### 3. Phenomenological Chong-Type Conserved Collective MCT + ECNLE Closure, $1/f_q^s$ Audit, and Benchmarks

#### 3.1 Continued-Fraction Closure (Chong 2008, Eq. 3b) and Theorem 2 (Exact Properties by Construction)
To couple the full $k$-dependent collective MCT memory functional $m_k[\phi](t)$ to activated cage escape, we use the Mori–Zwanzig / Dyson continued-fraction parallel channel formulated by **S.-H. Chong** (*Phys. Rev. E* **78**, 041501, 2008; `arXiv:0807.4274`, **Eq. (3b)**):
$$m_q^C(z) = \frac{m_q^{\mathrm{id},C}(z)}{1 - \delta_q^C(z)\, m_q^{\mathrm{id},C}(z)} \qquad \Big(f^C(z) = i\int_0^\infty dt\,e^{izt} f(t),\;\; \delta_q^C(z) = i\delta_q\Big),$$
which under the standard real-Laplace variable $s = -iz$ ($\hat{f}(s) = \int_0^\infty e^{-st} f(t)\,dt = -i f^C(is)$) is algebraically identical to
$$\hat{m}_k^{\text{eff}}(s) = \frac{\hat{m}_k[\phi](s)}{1 + \delta_k(\phi)\,\hat{m}_k[\phi](s)},$$
entering Brownian ($\tau_k = S(k)/(D_0 k^2)$) and Newtonian ($\Omega_k^2 = k_B T k^2/(m S(k))$) correlators symmetrically:
$$\tau_k \dot{\phi}_k(t) + \phi_k(t) + (1 + \delta_k \tau_k) \int_0^t m_k[\phi(t-t')] \dot{\phi}_k(t')\,dt' + \delta_k \int_0^t m_k[\phi(t-t')] \phi_k(t')\,dt' = 0 \quad \text{(Brownian)},$$
$$\Omega_k^{-2} \left[\ddot{\phi}_k(t) + \delta_k \frac{d}{dt}\int_0^t m_k[\phi(t-t')]\dot{\phi}_k(t')\,dt'\right] + \phi_k(t) + \int_0^t m_k[\phi(t-t')]\dot{\phi}_k(t')\,dt' + \delta_k \int_0^t m_k[\phi(t-t')]\phi_k(t')\,dt' = 0 \quad \text{(Newtonian)}.$$

**Theorem 2 (Exact Structural Properties of the Continued-Fraction Closure).**
*For any non-negative rate spectrum $\delta_k \ge 0$:*
1. *Stieltjes complete monotonicity:* If $\hat{m}_k(s)$ is Stieltjes ($\operatorname{Im}\hat{m}_k(s) < 0$ for $\operatorname{Im}s > 0$, $\hat{m}_k(x) > 0$ for $x > 0$), then $\operatorname{Im}\hat{m}_k^{\text{eff}}(s) = \operatorname{Im}\hat{m}_k(s)/|1 + \delta_k\hat{m}_k(s)|^2 < 0$ and $\hat{m}_k^{\text{eff}}(x) > 0$, preserving strict positivity and complete monotonicity of $m_k^{\text{eff}}(t)$ and Brownian $\phi_k(t)$ (avoiding the positivity-violating subtraction of Götze–Sjögren 1987, as Chong 2008 also motivates).
2. *Short-time sum rules:* Because $\hat{m}_k^{\text{eff}}(s) = \hat{m}_k(s) + O(s^{-2})$ as $s \to \infty$, exact short-time expansions hold to $O(t^2)$ (Brownian) and $O(t^4)$ (Newtonian).
3. *Ergodicity restoration by construction & deep-caging asymptotics:* Any $\delta_k > 0$ eliminates all nonzero arrested plateaus $f_k > 0$ by construction (since $\delta_k \int_0^t m_k(t-t')\phi_k(t')\,dt' \sim \delta_k m_k^\infty f_k t \to \infty$). In the deep-caging regime ($\phi > \phi_c$, small $\delta_k$), $\hat{m}_k(s) \approx m_k^\infty/s$ yields $\hat{\phi}_k(s) \approx f_k / (s + \delta_k f_k)$ identically for Newtonian and Brownian dynamics, proving long-time Newtonian–Brownian equivalence and explaining analytically why any spatially homogeneous $\delta_k$ drives $\beta_K \to 1$ at large $\phi$ (consistent with Chong 2008, Sec. IV, where homogeneous $\delta_q$ yields non-enhanced low-$T$ stretching $\beta_q \approx 0.76\text{--}0.80$).

#### 3.2 Exact Relationship to Chong (`arXiv:0807.4274`, Eqs. 14–15) and ECNLE Parametrization of $\delta_k(\phi)$
In **Chong (2008, `arXiv:0807.4274`)**, the hopping kernel is derived by matching the small-$z$ plateau-decay pole of the tagged-particle correlator, $\phi_q^s(z) = -f_q^s / [z + f_q^s \delta_q^s(z)]$ (Eq. 7), to a random-jump master equation for the van Hove self correlation function $G_s(\mathbf{r}, t)$ with jumps of weighted first-shell interparticle distance $a = \int_0^{r_{\min}} r [N(r)/N_c]\,dr$ to $N_c = \int_0^{r_{\min}} 4\pi r^2 \rho g(r)\,dr$ neighbors (Eqs. 9–13). Matching the poles forces division by the incoherent Lamb–Mössbauer factor $f_q^s$ (**Eq. 14**), and neglecting correlated distinct jumps in $\delta_q(z) = \delta_q^s(z)/S_q + \delta_q^{\mathrm{dist}}(z)$ yields (**Eq. 15**):
$$\delta_q^{s,\text{Chong}}(z) = i\,w_{\mathrm{hop}} N_c \frac{1 - \sin(qa)/(qa)}{f_q^s}, \qquad \delta_q^{\text{Chong}}(z) = \frac{\delta_q^{s,\text{Chong}}(z)}{S_q} = i\,w_{\mathrm{hop}} N_c \frac{1 - \sin(qa)/(qa)}{f_q^s S_q},$$
where Chong obtains $w_{\mathrm{hop}} = (2\pi)^{-1}\sqrt{3/5}\,\omega_D \exp[-3 M_L \Delta^2 / (2\rho k_B T)]$ (Eq. 6) from Flynn's crystal phonon-assisted jump theory using the MCT-renormalized longitudinal elastic modulus $M_L = M_L^0 + \delta M_L[f_k]$ (Eqs. 5a–5c) and an empirical Lindemann-scale parameter $\Delta^2 = 0.10$, evaluated for a Newtonian Lennard-Jones fluid near $T_c$.

Our phenomenological hard-sphere closure **reuses Chong's Eq. (3b) continued-fraction kernel and Eq. (14)–(15) Chudley–Elliott / de Gennes wavenumber structure**, differing in **three explicit respects**:
1. **ECNLE hopping rate and jump length instead of Flynn/crystal-phonon inputs:** We take $\Gamma_{\text{hop}}(\phi)$ and jump length $\Delta r(\phi) = r_B(\phi) - r_L(\phi)$ from **Mirigian & Schweizer's (2014, `arXiv:1402.5124`) ECNLE** barriers computed from $S(k)$ and $c(k)$:
   - Local dynamic free energy $\beta F_{\text{dyn}}(r) = -3\ln r - \frac{\rho}{2\pi^2}\int_0^\infty dk\,\frac{k^2 c(k)^2 S(k)}{1 + S(k)^{-1}} e^{-k^2 r^2(1+S(k)^{-1})/6}$, giving barrier onset $\phi_c^{\text{NLE}} = 0.43154$ (PY) / $0.43825$ (VW), cage minimum $r_L$, barrier top $r_B$, $\Delta r = r_B - r_L$, and $\beta F_B = \beta[F_{\text{dyn}}(r_B) - F_{\text{dyn}}(r_L)]$.
   - Collective elastic barrier $\beta F_{\text{el}}(\phi) = 12\phi\,r_{\text{cage}}^3 (3/r_L^2)\Delta r_{\text{eff}}^2$ with $\Delta r_{\text{eff}} = \frac{3}{32 r_{\text{cage}}}\Delta r^2$ and $r_{\text{cage}}(\phi)$ the first minimum of $g(r)$ (Mirigian & Schweizer 2014 Appendix A note alternative angular averaging shifts $\Delta r_{\text{eff}}$ by $8/3$).
   - 1D Kramers MFPT over the local well multiplied by $e^{\beta F_{\text{el}}}$ and Carnahan–Starling collisional factor $g_{\text{CS}}(1) = (1 - \phi/2)/(1-\phi)^3$:
     $$\tau_{\text{hop}}(\phi) = g_{\text{CS}}(1)\,e^{\beta F_{\text{el}}(\phi)} \cdot 2\int_{r_L}^{r_B} dr\,e^{\beta F_{\text{dyn}}(r)}\int_0^r dr'\,e^{-\beta F_{\text{dyn}}(r')}, \qquad \Gamma_{\text{hop}}(\phi) = \tau_{\text{hop}}^{-1}(\phi).$$
2. **Omission vs. restoration of Chong's $1/f_k^s$ factor:** Our baseline closure omits $1/f_k^s$,
   $$\delta_k^{\text{base}}(\phi) = \frac{A_{\text{hop}}\,\Gamma_{\text{hop}}(\phi)}{S(k)}\Big[1 - j_0\big(k\Delta r(\phi)\big)\Big], \qquad j_0(x) = \frac{\sin x}{x}, \quad A_{\text{hop}} = 1,$$
   keeping $\delta_k(\phi)$ smooth across $\phi < \phi_c^{\text{MCT}}$ where ideal-MCT $f_k^s$ vanishes. To quantify the exact impact of this difference, we also test **restoring Chong's $1/f_k^s$ factor**:
   $$\delta_k^{\text{Chong-}f^s}(\phi) = \frac{\Gamma_{\text{hop}}(\phi)}{f_k^s(\phi)\,S(k)}\Big[1 - j_0\big(k\Delta r(\phi)\big)\Big],$$
   using the exact sub-cell self-MCT Lamb–Mössbauer factor $f_k^s(\phi)$ for $\phi > \phi_c^{\text{MCT}}$ and its critical plateau $f_k^{s,c}$ for $\phi \le \phi_c^{\text{MCT}}$ (preserving exact $k \to 0$ conservation since $\lim_{k\to 0} f_k^s = 1$).
3. **Hard-sphere dynamics (Brownian & Newtonian, PY & VW):** Rather than Newtonian Lennard-Jones near $T_c$, we solve full $M = 100$ ($\Delta k = 0.4$) Brownian and Newtonian 3D hard-sphere equations via exact moment-preserving Fuchs–Götze decimation ($H = 48$, $\Delta t_0 = 10^{-4}$ Brownian / $5\times 10^{-4}$ Newtonian, per-step fixed point converged to $< 10^{-12}$).

We explicitly treat this closure as **phenomenological** with four modeling choices: (i) the continued-fraction parallel coupling (Chong Eq. 3b), (ii) the ECNLE barrier/jump parametrization and prefactor $A_{\text{hop}} = 1$ with $g_{\text{CS}}(1)$ (rather than Mirigian–Schweizer's additive BCMF short-time $\tau_s$), (iii) the Chudley–Elliott / de Gennes wavenumber factor $[1 - j_0(k\Delta r)]/S(k)$ neglecting $\delta_q^{\text{dist}}$, and (iv) omitting versus retaining Chong's $1/f_k^s$ factor.

#### 3.3 Quantitative Benchmark Against Published Hard-Sphere Data, Chong $1/f_k^s$ Comparison & Sensitivity Audit
We benchmark both variants against published hard-sphere crossover data extracted from arXiv vector EPS figures and verified against published fits of **Brambilla et al.** (*PRL* **102**, 085703, 2009, `0809.3401`), **El Masri et al.** (*JSTAT* **2009**, P07015, `0903.1933`), **Berthier & Witten** (*PRE* **80**, 021502, 2009, `0903.1934`), **Weysser et al.** (*PRE* **82**, 011504, 2010, `1003.3786`), and **Mirigian & Schweizer** (*JCP* **140**, 194506, 2014, `1402.5124`, pure single-particle ECNLE $\tau_{\text{MS}} = \tau_s^{\text{BCMF}}(1 + \tau_{\text{local}} e^{\beta F_{\text{el}}})$).

Five quantitative conclusions follow directly from `verify.py` §3A–3C:
1. **Effect of restoring Chong's $1/f_k^s$ factor:** Because $0 < f_k^s(\phi) < 1$ (and $f_k^s$ decays strongly at high $k$, down to $1.3\times 10^{-3}$ at $k = 39.8$ at $\phi_c$), restoring $1/f_k^s$ accelerates relaxation most strongly near $\phi_c^{\text{MCT}}$ ($\tau_{\text{Chong}-f^s}/\tau_{\text{base}} = 0.6545$ at $\phi_c$, cutting $\tau_{\text{full}}(\phi_c)$ from $5.22$ to $3.42\,\tau_0$, even below $f_{7.0}^{s,c} = 0.7608$ via high-$k$ feedback into $m_k[\phi]$). As cages tighten at high $\phi$, $f_{7.0}^s(\phi) \to 0.9792$ and the ratio approaches unity ($0.8618$ at $0.54$, $0.9466$ at $0.58$, $0.9649$ at $0.60$). Because the reference point $\phi = 0.50$ speeds up more ($0.7321\times$) than $\phi = 0.58\text{--}0.595$ ($0.947\text{--}0.961\times$), normalized growth $g(0.58)$ rises from $5.39\times 10^3$ to $6.97\times 10^3$, increasing unshifted Brambilla log$_{10}$ RMS slightly ($0.878/0.775 \to 0.953/0.852$ dec vs. Exp/MC) while slightly improving optimally shifted RMS ($0.524/0.410 \to 0.505/0.395$ dec at $\Delta\phi = +0.0225/+0.0210$). The square-root fold cusp of $f_k^s(\phi)$ above $\phi_c$ mildly lowers linear rectification $R^2$ ($0.96215 \to 0.94771$, $\phi_c^{\text{app}} = 0.5695 \to 0.5680$), while $\phi_{\text{el},50} = 0.5456$ is unchanged to four decimals and high-$q$ modes speed up selectively ($\tau_{18.2}/\tau_{7.4} = 0.0816 \to 0.0708$).
2. **Intermediate-$\phi$ overshoot vs. pure MS-ECNLE:** Both PY base ($0.878/0.775$ dec unshifted RMS) and PY+$1/f_k^s$ ($0.953/0.852$ dec), as well as VW base ($0.740/0.625$ dec), overshoot Brambilla Exp/MC in $\phi \in [0.54, 0.59]$ relative to pure MS-ECNLE ($0.238/0.177$ dec) because MCT+ECNLE inherits PY/VW MCT's premature caging onset without MS-ECNLE's additive BCMF floor $\tau_s^{\text{BCMF}}$. A single linear packing-fraction shift $\phi_{\text{model}} = \phi_{\text{data}} - \Delta\phi$ ($\Delta\phi \approx 0.014\text{--}0.0225$, matching $\phi_c^{\text{data}} - \phi_c^{\text{app}} \approx 0.02$) reduces RMS to $0.505\text{--}0.524$ (Exp) / $0.395\text{--}0.410$ (MC).
3. **High-$\phi$ fragility deficit:** Across $\phi \in [0.580, 0.595]$, $\tau(0.595)/\tau(0.580)$ is $45.9\times$ (PY base), $46.6\times$ (PY+$1/f_k^s$), $27.2\times$ (VW), and $69.0\times$ (pure MS-ECNLE), all weaker than Brambilla MC ($255\times$) and Exp ($565\times$), reflecting smooth PY/VW $S(k)$ input lacking a jamming divergence (as Mirigian & Schweizer 2014 noted).
4. **Collective $F(k_p, t)$ shape and dispersion vs. Weysser et al. (2010) at $\phi = 0.585$:** On $t/\tau_{1/e} \in [0.1, 3.0]$, RMS error of $F(7.4, t/\tau_{1/e})$ is $0.0220$ for ideal PY MCT ($\phi = 0.512$, $\beta_K = 0.862$), $0.0695$ for base MCT+ECNLE at $\phi = 0.516$ ($\beta_K = 0.909$), $0.1151$ at $\phi = 0.585$ ($\beta_K = 0.986$), and $0.1145$ with Chong's $1/f_k^s$ ($\beta_K = 0.984$ vs. Weysser $0.638$), confirming that $1/f_k^s$ does not resolve the $\Delta\beta_K \approx 0.35$ stretching deficit of homogeneous $\delta_k$. The $1/S(k)$ factor reproduces de Gennes narrowing at $kd = 7.4$ and secondary oscillations ($kd = 12.6, 15.4, 18.2$), while monodisperse PY $S(k)$ over-sharpens peak-to-dip contrast ($\tau_{5.0}/\tau_{7.4} = 0.0164\text{--}0.0167$ vs. Weysser $0.1075$) and lacks polydisperse small-$q$ interdiffusion slowing ($0.0252\text{--}0.0257$ vs. $6.2888$ at $kd = 1.4$).
5. **9-ansatz sensitivity audit (`verify.py` §3C):** Sweeping $A_{\text{hop}} \in [0.1, 10]$, Chong's $1/f_k^s$, and four wavenumber forms confirms that $\phi_{\text{act},50} \in [<0.4400, 0.5029]$ ($0.4836$ base, $0.4761$ with $1/f_k^s$), $\tau_{\text{full}}(\phi_c^{\text{MCT}})$ ($35.6 \to 0.846\,\tau_0$), $g(0.58)$, and peak/low-$k$ contrast ($\tau(7.4)/\tau(4.2) = 76.0 \to 1.5$ without $1/S(k)$; $\tau(0.6)/\tau(4.2) = 5.31 \to 0.79$ without $k^2$) are ansatz-sensitive outputs, whereas $\phi_{\text{el},50} = 0.5454\text{--}0.5464$ and $\phi_c^{\text{app}} = 0.5666\text{--}0.5731$ are barrier-driven invariants (since prefactors cancel in $\chi_{\text{el}} \approx 1 - e^{-\beta F_{\text{el}}}$).

## Verification

All analytical identities, fold-Newton critical points, $\alpha \in [-1, 1]$ gradient-ODE vs. bivariate-Gaussian pinning certificates, the $\alpha = -1$ lattice and continuum melting counterexamples (including exact discrete-grid $4\sqrt{2\pi}\,\ell/\Delta x$ scaling), microscopic inhomogeneous hard-sphere vertex non-monotonicity witnesses, full $M = 100$ PY & VW half-space and 3D cavity/disordered certificates, PY & VW conserved MCT+ECNLE crossover tables, direct comparison of omitting vs. restoring S.-H. Chong's (`arXiv:0807.4274`, Eqs. 14–15) $1/f_k^s$ factor, quantitative benchmarks against Brambilla et al. (2009), Weysser et al. (2010), and Mirigian & Schweizer (2014), the 9-ansatz $\delta_k$ sensitivity sweep, and Newtonian–Brownian equivalence checks are reproduced by the standalone script `verify.py` (Python 3 standard library, `numpy`, and `scipy` ONLY; no `numba`, no network, no external file reads).

Command executed from `/tmp`:
```bash
cd /tmp && python3 -W error -u /workspace/submission/PC-001851/verify.py
```
Result: **exit code 0** under `-W error` (zero warnings), elapsed wall time **102.46s** (323 CPU-s total across 10 workers; ~35–45s on an unloaded 10-vCPU host).

Verbatim output of `cd /tmp && python3 -W error -u /workspace/submission/PC-001851/verify.py`:
```text
====================================================================================
VERIFICATION SUITE FOR PC-001851 (Revision 2: Bounded Dichotomy & Chong/ECNLE Audit)
====================================================================================

[SECTION 1] 3D Hard-Sphere Structure Factors & Ideal MCT Critical Manifold (M=100, dk=0.4)
  PY c(k) verified to < 1e-12 against direct numerical quadrature.
  [PY] phi_c = 0.51591213, E0 = 1.0000000000, lam = 0.735202, a = 0.3116, b = 0.5825, gamma = 2.4631, C_sep = 1.5432, r_s = 0.07460
  [VW] phi_c = 0.52515463, E0 = 1.0000000000, lam = 0.761616, a = 0.2990, b = 0.5391, gamma = 2.5996, C_sep = 1.4435

[SECTION 2] Postulated Bounded Spatially Coupled Monotone MCT (Quenched Disorder, t -> inf)
  2A. F2 Gradient ODE (converges iff alpha > -0.5) vs Nonlocal Bivariate Gaussian K_alpha (pins iff p_++ > 0):
    alpha=+1.00: p_++=0.5000, 4/p_++=  8.00, v_coex_ODE= 4.20512, v_pin_Gauss=4.20425 +/- 0.005 (f_hi=0.6114)
    alpha=+0.50: p_++=0.3333, 4/p_++= 12.00, v_coex_ODE= 4.36733, v_pin_Gauss=4.36581 +/- 0.005 (f_hi=0.6456)
    alpha=+0.00: p_++=0.2500, 4/p_++= 16.00, v_coex_ODE= 4.91081, v_pin_Gauss=4.72787 +/- 0.005 (f_hi=0.6967)
    alpha=-0.25: p_++=0.2098, 4/p_++= 19.07, v_coex_ODE= 6.05099, v_pin_Gauss=5.09381 +/- 0.010 (f_hi=0.7325)
    alpha=-0.50: p_++=0.1667, 4/p_++= 24.00, v_coex_ODE=diverges, v_pin_Gauss=5.78390 +/- 0.020 (f_hi=0.7788)
    alpha=-0.75: p_++=0.1150, 4/p_++= 34.77, v_coex_ODE=diverges, v_pin_Gauss=7.52234 +/- 0.050 (f_hi=0.8434)
    alpha=-0.90: p_++=0.0718, 4/p_++= 55.72, v_coex_ODE=diverges, v_pin_Gauss=11.24487 +/- 0.100 (f_hi=0.9023)
    alpha=-0.45: exact ODE root v_coex_ODE = 14.82100 (diverges as 1/(2*alpha+1) -> inf at alpha -> -0.5+)
    Case 3 ODE (M = v(f + D f'')^2): v_coex = 4.73089889 (+18.272%)
  2B. Exact alpha = -1 (v = -u, p_++ = 0) Total-Melting Counterexample:
    1D lattice (M_i = v f_{i-1} f_{i+1}, f_0=0): exact total melting (f_i == 0) verified at v = 5, 20, 1000.
    Gaussian alpha=-1 (v=-u, ell/dx=8): total melting verified for v = 4.3, 5, 10, 20, 50;
    exact discrete-grid self-term threshold 4/k_0(dx) = 4*sqrt(2*pi)*ell/dx verified at ell/dx=4 (40.11), 8 (80.21), 16 (160.42) -> inf.
  2C. Time-dep spatial F2 (t=1.03e+09): v=4.30 < v_pin => phi(x=5)=0.00000 (MELTED); v=4.75 > v_pin => phi(x=1)=0.12654, phi(x=5)=0.69477, f+=0.69868 (PINNED)
  2D. Microscopic inhomogeneous HS MCT vertex (arXiv:2512.13092 Eq. 597) non-monotonicity witnesses:
      Sign flip: k=(0,0,5), p=(0,0,5.5), q1=(0,0,2) => v+*v- = -36.5135 < 0
      Bochner violation: k=(0,0,7), p=(0,0,6), q1=(0,0,3) => |W(q1,0)|/W(0,0) = 1.5301 > 1 (K not >= 0)
  2E. Full M=100 Continuum Half-Space Pinning Certificates (LJS 2026 Delta_sigma = 0.06708):
    [PY] alpha=1 (K*M[f])  : phi_pin = 0.518688 +/- 0.0005 (Delta_phi=0.002776, +0.538%, sigma_pin=0.00830, sigma_pin/Delta_sigma=0.124)
    [PY] alpha=0.5 (blend) : phi_pin = 0.520944 +/- 0.0005 (Delta_phi=0.005032, +0.975%, sigma_pin=0.01505, sigma_pin/Delta_sigma=0.224)
    [PY] alpha=0 (M[K*f])  : phi_pin = 0.526630 +/- 0.0005 (Delta_phi=0.010718, +2.077%, sigma_pin=0.03206, sigma_pin/Delta_sigma=0.478)
    [VW] alpha=1 (K*M[f])  : phi_pin = 0.527878 +/- 0.0005 (Delta_phi=0.002723, +0.519%, sigma_pin=0.00749, sigma_pin/Delta_sigma=0.112)
    [VW] alpha=0.5 (blend) : phi_pin = 0.530139 +/- 0.0005 (Delta_phi=0.004984, +0.949%, sigma_pin=0.01370, sigma_pin/Delta_sigma=0.204)
    [VW] alpha=0 (M[K*f])  : phi_pin = 0.535908 +/- 0.0005 (Delta_phi=0.010753, +2.048%, sigma_pin=0.02956, sigma_pin/Delta_sigma=0.441)
    [PY] Bivariate Gaussian K_alpha Negative-alpha Certificates (M=100, dk=0.4, ell/dx=4, L=14):
    [PY] biv alpha=+0.50 (p_++=0.3333): phi_pin = 0.521180 +/- 0.0010 (+ 1.02%, sigma_pin=0.01576, sigma_pin/Delta_sigma=0.235)
    [PY] biv alpha=-0.25 (p_++=0.2098): phi_pin = 0.532555 +/- 0.0010 (+ 3.23%, sigma_pin=0.04978, sigma_pin/Delta_sigma=0.742)
    [PY] biv alpha=-0.50 (p_++=0.1667): phi_pin = 0.543320 +/- 0.0010 (+ 5.31%, sigma_pin=0.08198, sigma_pin/Delta_sigma=1.222)
    [PY] biv alpha=-0.75 (p_++=0.1150): phi_pin = 0.565867 +/- 0.0020 (+ 9.68%, sigma_pin=0.14943, sigma_pin/Delta_sigma=2.228)
    [PY] biv alpha=-0.90 (p_++=0.0718): phi_pin = 0.595117 +/- 0.0030 (+15.35%, sigma_pin=0.23692, sigma_pin/Delta_sigma=3.532)
    [PY] biv alpha=-1.00 (p_++=0.0000): TOTAL MELTING verified at phi = 0.55, 0.60, 0.65 (f_end < 1e-3).
  2F. 3D Spherical Liquid Cavity Pinning Certificates (PY, M=80, dk=0.5, phi_c=0.516747, Case 3):
    R/ell =   1.0: phi_pin^(3D) = 0.516797 +/- 0.00004 (Delta_phi = 0.000050, R*(phi_1D - phi_3D) = 0.0102)
    R/ell =   2.0: phi_pin^(3D) = 0.517559 +/- 0.00040 (Delta_phi = 0.000812, R*(phi_1D - phi_3D) = 0.0188)
    R/ell =   4.0: phi_pin^(3D) = 0.519609 +/- 0.00040 (Delta_phi = 0.002862, R*(phi_1D - phi_3D) = 0.0294)
    R/ell =   8.0: phi_pin^(3D) = 0.522110 +/- 0.00040 (Delta_phi = 0.005363, R*(phi_1D - phi_3D) = 0.0387)
    R/ell =  16.0: phi_pin^(3D) = 0.524177 +/- 0.00040 (Delta_phi = 0.007430, R*(phi_1D - phi_3D) = 0.0444)
    R/ell =  64.0: phi_pin^(3D) = 0.526232 +/- 0.00040 (Delta_phi = 0.009485, R*(phi_1D - phi_3D) = 0.0460)
  2G. Direct Full-k 3D Quenched-Disorder Bounded PY HS (L=8, M=60, Gamma=0.0708, Delta_sigma^2=0.0045, Case 3):
    seed=123, phi=0.5160 (phi_c=0.51884, p_loc_liq=0.535): <f(k*, inf)>=0.00000, frac_arrest=0.0000
    seed=123, phi=0.5200 (phi_c=0.51884, p_loc_liq=0.477): <f(k*, inf)>=0.00000, frac_arrest=0.0000
    seed=123, phi=0.5250 (phi_c=0.51884, p_loc_liq=0.406): <f(k*, inf)>=0.88163, frac_arrest=1.0000
    seed=123, phi=0.5350 (phi_c=0.51884, p_loc_liq=0.254): <f(k*, inf)>=0.92144, frac_arrest=1.0000
    seed=456, phi=0.5260 (p_loc_liq=0.361): <f(k*, inf)>=0.90011, frac_arrest=1.0000
    seed=789, phi=0.5260 (p_loc_liq=0.377): <f(k*, inf)>=0.88349, frac_arrest=1.0000

[SECTION 3] Phenomenological Conserved Collective MCT + ECNLE Closure, Chong 1/f_k^s & Benchmarks
  3A. Microscopic NLE barrier onset: phi_c^NLE(PY) = 0.43154, phi_c^NLE(VW) = 0.43825

  [PY] Baseline MCT+ECNLE (no 1/f_k^s) vs Chong (2008, Eq. 14-15) 1/f_k^s Crossover Table (M=100, dk=0.4, k*=7.00):
       phi |    F_B   F_el     dr |   tau_MCT   tau_NLE  tau_full beta_K | chi_act  chi_el | fs(k*)  tau_Chfs Ch/base
   0.44000 |  0.052  0.001 0.0840 |  2.39e-01  2.16e-01  2.16e-01  0.915 |  0.0967  0.0000 | 0.7608  2.04e-01  0.9441
   0.46000 |  0.351  0.009 0.1457 |  4.62e-01  3.52e-01  3.53e-01  0.927 |  0.2363  0.0018 | 0.7608  3.14e-01  0.8897
   0.48000 |  0.852  0.034 0.1811 |  1.26e+00  6.91e-01  7.00e-01  0.933 |  0.4447  0.0123 | 0.7608  5.76e-01  0.8228
   0.49000 |  1.182  0.060 0.1948 |  2.71e+00  1.06e+00  1.09e+00  0.937 |  0.5983  0.0276 | 0.7608  8.48e-01  0.7803
   0.50000 |  1.572  0.099 0.2070 |  8.71e+00  1.74e+00  1.84e+00  0.940 |  0.7887  0.0573 | 0.7608  1.35e+00  0.7321
   0.51000 |  2.026  0.157 0.2183 |  9.87e+01  3.06e+00  3.44e+00  0.942 |  0.9652  0.1093 | 0.7608  2.34e+00  0.6819
   0.51591 |  2.329  0.203 0.2249 |       inf  4.42e+00  5.22e+00  0.944 |  1.0000  0.1533 | 0.7608  3.42e+00  0.6545
   0.52500 |  2.846  0.299 0.2349 |       inf  8.04e+00  1.06e+01  0.949 |  1.0000  0.2390 | 0.8727  8.38e+00  0.7926
   0.54000 |  3.855  0.554 0.2523 |       inf  2.31e+01  3.99e+01  0.957 |  1.0000  0.4207 | 0.9220  3.44e+01  0.8618
   0.55000 |  4.650  0.830 0.2651 |       inf  4.90e+01  1.12e+02  0.961 |  1.0000  0.5627 | 0.9401  1.00e+02  0.8927
   0.56000 |  5.556  1.247 0.2793 |       inf  1.10e+02  3.82e+02  0.961 |  1.0000  0.7123 | 0.9529  3.50e+02  0.9158
   0.57000 |  6.587  1.748 0.2949 |       inf  2.67e+02  1.54e+03  0.960 |  1.0000  0.8258 | 0.9623  1.43e+03  0.9332
   0.58000 |  7.759  2.624 0.3117 |       inf  7.20e+02  9.92e+03  0.959 |  1.0000  0.9275 | 0.9694  9.39e+03  0.9466
   0.58500 |  8.402  3.199 0.3204 |       inf  1.24e+03  3.03e+04  0.960 |  1.0000  0.9592 | 0.9723  2.88e+04  0.9521
   0.59000 |  9.088  3.895 0.3291 |       inf  2.20e+03  1.08e+05  0.961 |  1.0000  0.9797 | 0.9749  1.03e+05  0.9570
   0.59500 |  9.818  4.723 0.3378 |       inf  4.05e+03  4.55e+05  0.963 |  1.0000  0.9911 | 0.9772  4.38e+05  0.9612
   0.60000 | 10.595  5.698 0.3464 |       inf  7.78e+03  2.32e+06  0.966 |  1.0000  0.9966 | 0.9792  2.24e+06  0.9649

  Rectified apparent MCT extrapolation (gamma=2.4631, phi in [0.51, 0.57]):
    Base (no 1/f_k^s): phi_c^app = 0.5695 (R^2 = 0.96215) | Chong 1/f_k^s: phi_c^app = 0.5680 (R^2 = 0.94771)

  [VW] Verlet-Weis Crossover Check (M=100, dk=0.4, k*=7.00):
       phi |    F_B   F_el |   tau_MCT   tau_NLE  tau_full beta_K | chi_act  chi_el
   0.48000 |  0.679  0.029 |  9.25e-01  5.64e-01  5.70e-01  0.938 |  0.3842  0.0093
   0.51000 |  1.784  0.164 |  1.32e+01  2.02e+00  2.24e+00  0.943 |  0.8301  0.0984
   0.52516 |  2.575  0.318 |       inf  4.90e+00  6.39e+00  0.946 |  1.0000  0.2321
   0.55000 |  4.273  0.823 |       inf  2.83e+01  6.40e+01  0.958 |  1.0000  0.5576
   0.58000 |  7.138  2.313 |       inf  3.64e+02  3.68e+03  0.964 |  1.0000  0.9011
   0.60000 |  9.671  4.874 |       inf  3.16e+03  4.14e+05  0.969 |  1.0000  0.9924

  3B. Quantitative Benchmark Against Published Hard-Sphere Data (Brambilla 2009, Weysser 2010, MS-ECNLE 2014):
       phi |   PY_base   PY_Chfs   VW_base  MS_ECNLE | Bramb_Exp  Bramb_MC   Weysser | PY/Exp Ch/Exp
     0.500 |  1.00e+00  1.00e+00  1.00e+00  1.00e+00 |  1.00e+00  1.00e+00  1.00e+00 |   1.00   1.00
     0.510 |  1.87e+00  1.74e+00  1.72e+00  1.17e+00 |  1.12e+00  1.41e+00  1.36e+00 |   1.67   1.55
     0.525 |  5.74e+00  6.22e+00  4.87e+00  1.64e+00 |  2.02e+00  2.45e+00  2.15e+00 |   2.84   3.08
     0.540 |  2.17e+01  2.55e+01  1.80e+01  3.07e+00 |  2.87e+00  4.32e+00  3.75e+00 |   7.55   8.88
     0.550 |  6.09e+01  7.42e+01  4.93e+01  6.53e+00 |  5.26e+00  9.51e+00  5.62e+00 |  11.58  14.12
     0.560 |  2.08e+02  2.60e+02  1.57e+02  2.08e+01 |  2.25e+01  2.09e+01  1.24e+01 |   9.21  11.53
     0.570 |  8.34e+02  1.06e+03  5.50e+02  9.28e+01 |  3.82e+01  5.89e+01  2.73e+01 |  21.84  27.84
     0.580 |  5.39e+03  6.97e+03  2.84e+03  7.37e+02 |  2.56e+02  3.45e+02  1.45e+02 |  21.03  27.19
     0.585 |  1.65e+04  2.14e+04  7.44e+03  2.55e+03 |  1.42e+03  1.30e+03  4.51e+02 |  11.56  15.04
     0.590 |  5.86e+04  7.67e+04  2.22e+04  1.04e+04 |  7.77e+03  8.58e+03       --- |   7.55   9.86
     0.595 |  2.47e+05  3.25e+05  7.71e+04  5.09e+04 |  1.45e+05  8.78e+04       --- |   1.71   2.24
    Log10 RMS errors on phi in [0.50, 0.595] (unshifted vs optimal linear shift phi_model = phi_data - dphi):
      PY MCT+ECNLE (base): unshifted RMS vs Exp=0.878 dec, MC=0.775 dec | shifted vs Exp: dphi=+0.0215 (RMS=0.524), MC: dphi=+0.0190 (RMS=0.410)
      PY MCT+ECNLE (1/fs): unshifted RMS vs Exp=0.953 dec, MC=0.852 dec | shifted vs Exp: dphi=+0.0225 (RMS=0.505), MC: dphi=+0.0210 (RMS=0.395)
      VW MCT+ECNLE (base): unshifted RMS vs Exp=0.740 dec, MC=0.625 dec | shifted vs Exp: dphi=+0.0160 (RMS=0.512), MC: dphi=+0.0140 (RMS=0.399)
      Pure MS-ECNLE (PY) : unshifted RMS vs Exp=0.238 dec, MC=0.177 dec | shifted vs Exp: dphi=+0.0015 (RMS=0.218), MC: dphi=+0.0010 (RMS=0.169)
    High-phi steepness tau(0.595)/tau(0.580): PY_base=45.9x, PY_1/fs=46.6x, VW=27.2x, MS-ECNLE=69.0x vs Brambilla Exp=565x, MC=255x
    Collective F(k_p=7.4, t/tau_1/e) vs Weysser (phi=0.585, beta_K=0.638) RMS on t/tau in [0.1, 3.0]:
      Ideal PY MCT (0.512, beta_K=0.862): RMS=0.0220 | MCT+ECNLE base (0.516, beta_K=0.909): RMS=0.0695
      MCT+ECNLE base (0.585, beta_K=0.986): RMS=0.1151 | MCT+ECNLE 1/f_k^s (0.585, beta_K=0.984): RMS=0.1145
    Collective Wavenumber Dispersion at phi = 0.585 (Base vs Chong 1/f_k^s vs Weysser et al. 2010):
      kd= 1.40: Base= 0.0252 (b=0.959) | 1/fs= 0.0257 (b=0.949) | Weysser=6.2888 (b=0.751)
      kd= 2.60: Base= 0.0117 (b=0.979) | 1/fs= 0.0121 (b=0.976) | Weysser=1.6848 (b=0.723)
      kd= 3.80: Base= 0.0105 (b=0.976) | 1/fs= 0.0108 (b=0.974) | Weysser=0.4797 (b=0.500)
      kd= 5.00: Base= 0.0164 (b=0.964) | 1/fs= 0.0167 (b=0.962) | Weysser=0.1075 (b=0.422)
      kd= 6.20: Base= 0.0573 (b=0.955) | 1/fs= 0.0574 (b=0.947) | Weysser=0.2532 (b=0.483)
      kd= 7.40: Base= 1.0000 (b=0.986) | 1/fs= 1.0000 (b=0.984) | Weysser=1.0000 (b=0.627)
      kd= 9.00: Base= 0.0599 (b=0.945) | 1/fs= 0.0590 (b=0.939) | Weysser=0.2499 (b=0.506)
      kd=12.60: Base= 0.1503 (b=0.912) | 1/fs= 0.1416 (b=0.898) | Weysser=0.2798 (b=0.522)
      kd=15.40: Base= 0.0553 (b=0.911) | 1/fs= 0.0500 (b=0.908) | Weysser=0.0839 (b=0.404)
      kd=18.20: Base= 0.0816 (b=0.900) | 1/fs= 0.0708 (b=0.891) | Weysser=0.1257 (b=0.467)

  3C. Sensitivity Analysis of Phenomenological delta_k Closure (PY, M=100, k*=7.00):
    Ansatz               | phi_act50   tau(pc) phi_el50  pc_app |  g(0.58) | t74/t42 t06/t42 beta58
    CE/dG  A=0.1         |    0.5029  3.56e+01   0.5454  0.5666 | 1.80e+04 |    76.0    5.31  0.959
    CE/dG  A=0.3         |    0.4960  1.41e+01   0.5455  0.5680 | 9.35e+03 |    76.0    5.31  0.959
    CE/dG  A=1.0 (base)  |    0.4836  5.22e+00   0.5456  0.5695 | 5.39e+03 |    76.0    5.31  0.959
    CE/dG + Chong 1/fs   |    0.4761  3.42e+00   0.5456  0.5680 | 6.97e+03 |    74.1    5.03  0.952
    CE/dG  A=3.0         |    0.4664  2.15e+00   0.5459  0.5710 | 3.55e+03 |    76.0    5.31  0.959
    CE/dG  A=10.0        |    0.4478  8.46e-01   0.5464  0.5731 | 2.28e+03 |    76.0    5.32  0.959
    Fick/dG A=1.0        |    0.4819  4.36e+00   0.5457  0.5705 | 4.01e+03 |    66.2    3.74  0.911
    CE no-1/S(k) A=1.0   |    0.4771  3.15e+00   0.5455  0.5718 | 3.68e+03 |     1.5    0.91  0.998
    Const delta_k A=1.0  |   <0.4400  1.40e+00   0.5456  0.5707 | 5.11e+03 |     1.9    0.79  0.999

  3D. Newtonian vs Brownian Dynamics Equivalence (PY, M=100, dk=0.4, k*=7.00):
    phi=0.55: Brownian tau_a=1.12044e+02 (beta=0.9606) | Newtonian tau_a=1.12866e+02 (beta=0.9609) | ratio N/B = 1.007342
    phi=0.58: Brownian tau_a=9.92288e+03 (beta=0.9593) | Newtonian tau_a=9.92291e+03 (beta=0.9593) | ratio N/B = 1.000003

====================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 102.46s!
====================================================================================
```

## Sources

1. S.-H. Chong, *Connections of activated hopping processes with the breakdown of the Stokes-Einstein relation and with aspects of dynamical heterogeneities*, Phys. Rev. E **78**, 041501 (2008), arXiv:0807.4274, `10.1103/PhysRevE.78.041501`.
2. L. Berthier & G. Biroli, *Theoretical perspective on the glass transition and amorphous materials*, Rev. Mod. Phys. **83**, 587 (2011), arXiv:1011.2578, `10.1103/RevModPhys.83.587`.
3. L. M. C. Janssen, *Mode-Coupling Theory of the Glass Transition: A Primer*, Front. Phys. **6**, 97 (2018), arXiv:1806.01369, `10.3389/fphy.2018.00097`.
4. I. Pihlajamaa et al., *Unveiling the anatomy of mode-coupling theory*, SciPost Phys. **15**, 217 (2023), arXiv:2307.03443, `10.21468/SciPostPhys.15.5.217`.
5. C. C. L. Laudicina, L. M. C. Janssen, & G. Szamel, *Microscopic Theory of a Fluctuation-Induced Dynamical Crossover in Supercooled Liquids*, Phys. Rev. Lett. **137**, 118201 (2026), arXiv:2512.13082, `10.1103/8lw2-352q`.
6. C. C. L. Laudicina, L. M. C. Janssen, & G. Szamel, *Theory of the $\beta$-Relaxation Beyond Mode-Coupling Theory: A Microscopic Treatment*, Phys. Rev. E **114**, 035411 (2026), arXiv:2512.13092, `10.1103/57qw-rtrw`.
7. G. Brambilla et al., *Probing the equilibrium dynamics of colloidal hard spheres above the mode-coupling glass transition*, Phys. Rev. Lett. **102**, 085703 (2009), arXiv:0809.3401, `10.1103/PhysRevLett.102.085703`.
8. D. El Masri et al., *Dynamic light scattering measurements in the activated regime of dense colloidal hard spheres*, J. Stat. Mech. **2009**, P07015 (2009), arXiv:0903.1933, `10.1088/1742-5468/2009/07/P07015`.
9. L. Berthier & T. A. Witten, *The glass transition of dense fluids of hard and compressible spheres*, Phys. Rev. E **80**, 021502 (2009), arXiv:0903.1934, `10.1103/PhysRevE.80.021502`.
10. F. Weysser et al., *Structural relaxation of polydisperse hard spheres: comparison of the mode-coupling theory to a Langevin dynamics simulation*, Phys. Rev. E **82**, 011504 (2010), arXiv:1003.3786, `10.1103/PhysRevE.82.011504`.
11. S. Mirigian & K. S. Schweizer, *Elastically Cooperative Activated Barrier Hopping Theory of Relaxation in Viscous Fluids. I. General Formulation and Application to Hard Sphere Fluids*, J. Chem. Phys. **140**, 194506 (2014), arXiv:1402.5124, `10.1063/1.4874842`.
12. OpenRSI Physics Commons Issues #545 and #11680 (all 11 arXiv sources and both issues opened directly).

## Comparison with known results

- **Issues #545 & #11680:** Issue #545 retagged Laudicina, Janssen, & Szamel (arXiv:2512.13082) as `progress` for $\beta$-regime rounding while keeping PC-1851 open for activation and the $\alpha$-regime. Revision 2 aligns `SOLUTION.md`, `README.md`, `CHANGES.md`, and issue metadata, narrows the title, and cites S.-H. Chong (arXiv:0807.4274).
- **Laudicina, Janssen, & Szamel (2026, arXiv:2512.13082, 2512.13092):** Their resummation derives SBR in the asymptotic $\beta$-regime (effectively quenched auxiliary fields; controllable there, indirect $\alpha$-access, deep supercooling outside scope). Theorems 1A–1B instead characterize a **postulated** bounded ($0 \le \phi_k \le 1$) monotone quenched-disorder MCT model as $t \to \infty$: pinning holds iff $p_{++}^\ge > 0$ ($\sigma_{\text{pin}} < 0.48\,\Delta\sigma$ for tested $\alpha \in [0,1]$, widening for $\alpha < 0$), while $p_{++}^\ge = 0$ ($\alpha = -1$, $v = -u$) melts completely. Sign-flip ($-36.5135 < 0$) and Bochner ($1.5301 > 1$) witnesses prove Eq. 597 is non-monotone, so Result 1 does not settle real hard spheres.
- **S.-H. Chong (2008, arXiv:0807.4274, PRE 78, 041501):** Chong's Eqs. (3b), (14), (15) already use the same continued-fraction kernel with collective $\delta_q \propto [1 - \sin(qa)/(qa)]/(f_q^s S_q)$, taking $w_{\text{hop}}$ from Flynn's phonon rate via $M_L[f_k]$ and $\Delta^2 = 0.10$ with first-shell spacing $a$ (Newtonian LJ), and noting non-enhanced low-$T$ stretching. Our closure takes rate/jump length from ECNLE (arXiv:1402.5124) for Brownian/Newtonian hard spheres and omits $1/f_q^s$ in the baseline; restoring $1/f_k^s$ cuts $\tau(\phi_c)$ by $35\%$ ($5.22 \to 3.42\,\tau_0$, $0.947\times$ at $0.58$), shifts Brambilla RMS $0.878/0.775 \to 0.953/0.852$ dec unshifted ($0.524/0.410 \to 0.505/0.395$ shifted), and leaves $\phi_{\text{el},50} = 0.5456$ invariant.
- **Hard-Sphere Data & Pure ECNLE (arXiv:0809.3401, 0903.1933, 0903.1934, 1003.3786, 1402.5124):** Against Brambilla Exp/MC, Weysser MD, and pure MS-ECNLE ($0.238/0.177$ dec RMS), our closure reproduces de Gennes narrowing and $\phi_c^{\text{app}} = 0.568\text{--}0.570$ but exhibits intermediate-$\phi$ overshoot, weaker steepness ($27\text{--}47\times$ vs. $255\text{--}565\times$), and near-Debye decay ($\beta_K \approx 0.985$ vs. $0.638$, RMS $= 0.115$).

## Reproduce

Run the standalone verification script (Python 3 standard library, `numpy`, and `scipy` only; no network, no external file reads):

```bash
python3 -W error verify.py
```

### Submission Files

- `SOLUTION.md` — full Revision 2 write-up (100% synced with this `README.md`).
- `verify.py` — standalone verification script reproducing all theorems, counterexamples, Chong (2008, arXiv:0807.4274) $1/f_k^s$ comparisons, published hard-sphere benchmarks, and 9-ansatz sensitivity sweep (`exit 0` under `python3 -W error`).
- `CHANGES.md` — Revision 2 changelog addressing both review requests on Issue #11680, including `## Updated Public Issue Metadata`.
