# PC-43: Covariant equilibrium for systems with a fluctuating gravitational field

## Result

We establish a mathematically consistent, diffeomorphism-invariant operator-algebraic framework for equilibrium statistical states of coupled four-dimensional Einstein–matter degrees of freedom (including linearized gravitons and a gravitating quantum clock/observer) on spatially compact manifolds in the perturbative quantum-gravity regime, together with a complete characterization of their equilibrium selection principle, Connes–Rovelli modular (thermal-time) flow, and fluctuating-metric deviations from Tolman's local temperature redshift law. Our main results comprise four proved theorems:

1. **Theorem 1 (Obstructions to Off-Shell Momentum-Map and Horizonless Compact-Manifold Gibbs States):**
   - **(1a) Empty convergence domain of off-shell covariant momentum-map Gibbs states:** In the off-shell covariant momentum-map thermodynamics of Chirco–Laudato–Mele (`arXiv:1911.06224`), the partition function $Z(\xi, b) = \int_\Upsilon \mathcal{D}[\varphi,\Pi,\tau,P]\exp\bigl(-b\int_\Sigma d^n x\,\xi^\mu(\tau)(\mathcal{H}_\mu^{(\varphi)} + P_\mu)\bigr)$ diverges identically for every nonzero $b\xi^\mu$ (and at $b=0$) because the embedding momenta $P_\mu(\vec{x})\in\mathbb{R}^{n+1}$ enter strictly linearly over unbounded cotangent fibers; hence the convergence domain $\Omega\subset\mathbb{R}$ assumed non-empty in Sec. 4.4 of `1911.06224` is strictly empty ($\Omega = \emptyset$).
   - **(1b) 4D ADM DeWitt-supermetric and Taub-charge obstructions on horizonless compact manifolds:** On a globally hyperbolic 4D Einstein–matter spacetime with compact boundaryless Cauchy surface $\Sigma$ and an everywhere timelike Killing vector $\xi$: (i) the DeWitt supermetric $G_{ijkl}$ has Lorentzian signature $(-,+,+,+,+,+)$; (ii) around flat $\mathbb{R}\times T^3$ ($\Lambda=0$), the second-order Taub charge (linearization-stability constraint) on the linearized constraint surface reads
     $$Q_{\partial_t}^{(2)} = \int_{T^3}\!\left[16\pi G_N (\pi_{ij}^{\mathrm{TT}})^2 + \frac{1}{64\pi G_N}(\partial_k \gamma_{ij}^{\mathrm{TT}})^2 + \mathcal{H}_{\mathrm{mat}}\right]\!d^3x + 16\pi G_N V_0 (\pi_{ij}^{\mathrm{hom,TF}})^2 - \frac{8\pi G_N}{3} V_0 \pi_0^2 = 0,$$
     forcing trivial vacuum ($h^{\mathrm{TT}}=0, \mathcal{H}_{\mathrm{mat}}=0$) if static ($\pi_0=0$) and a non-compact infinite-volume constraint surface if $\pi_0\neq 0$; (iii) around the Einstein Static Universe $\mathbb{R}\times S^3$ ($\Lambda>0$ with barotropic matter $P=w\rho$, $1+3w>0$), the homogeneous conformal breathing mode has tachyonic growth rate $\lambda = \sqrt{1+3w}/a_0 > 0$ (Eddington instability), obstructing any static global Gibbs equilibrium. Non-trivial compact-manifold equilibrium therefore requires a bifurcate Killing horizon (such as the static patch of $\mathrm{dS}_4$ on $\Sigma\simeq S^3$, where $\xi$ reverses causal orientation across the horizon) coupled via the second-order Taub-charge constraint $\hat{C} = H_\xi + \hat{q} = 0$ to a gravitating clock quantum reference frame (QRF), producing the Type $\mathrm{II}_\infty$ crossed-product factor $\widehat{\mathcal{A}}_\infty = \mathcal{M}_{\mathcal{U}}\rtimes_{\sigma^\Psi}\mathbb{R}$ or its bounded-energy Type $\mathrm{II}_1$ compression $\widehat{\mathcal{A}}_1 = \Pi \widehat{\mathcal{A}}_\infty \Pi$ ($\Pi = \Theta(\hat{q})$).

2. **Theorem 2 (Exact Equilibrium Classification, Selection Principle, and Existence Threshold on Gravitational Type II Factors):**
   Let $\tilde{\alpha}_t(\hat{x}) \equiv e^{-it\hat{q}}\hat{x}e^{it\hat{q}}$ be the strongly continuous one-parameter group of inner automorphisms of $\widehat{\mathcal{A}}_1$ (or $\widehat{\mathcal{A}}_\infty$) implementing geometric Killing time translation on dressed local matter–graviton observables $\hat{a}_1 = \Pi e^{i\hat{p} H_\xi} a e^{-i\hat{p} H_\xi}\Pi$.
   - **Four-Way Equivalence on $\widehat{\mathcal{A}}_1$:** For any faithful normal state $\widehat{\omega}_\rho(\hat{x}) = \mathrm{Tr}(\rho\hat{x})$ on the Type $\mathrm{II}_1$ factor $\widehat{\mathcal{A}}_1$ (normalized trace $\mathrm{Tr}(\Pi)=1$) and any $\beta_{\mathrm{eff}}\in\mathbb{R}$, the following are equivalent:
     1. $\widehat{\omega}_\rho$ is a $\beta_{\mathrm{eff}}$-KMS state with respect to $\tilde{\alpha}_t$;
     2. Its Connes–Rovelli modular (thermal-time) flow coincides with geometric Killing flow at rate $\beta_{\mathrm{eff}}$: $\sigma_s^\rho = \tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$;
     3. $\beta_{\mathrm{eff}} < \beta_0$ and $\rho$ is the unique maximizer of the Type $\mathrm{II}_1$ von Neumann entropy $S_{\mathrm{vN}}(\rho) = -\mathrm{Tr}(\rho\ln\rho)$ subject to fixed mean clock/horizon charge $\mathrm{Tr}(\rho\hat{q}) = \bar{q} = (\beta_0 - \beta_{\mathrm{eff}})^{-1}\in(0,\infty)$;
     4. $\beta_{\mathrm{eff}} < \beta_0$ and $\rho = \rho_{\beta_{\mathrm{eff}}} = \frac{\beta_0 - \beta_{\mathrm{eff}}}{\beta_0}\,e^{+\beta_{\mathrm{eff}}\hat{q}}\Pi$, purified by $|\Psi, f_\gamma\rangle = |\Psi\rangle\otimes\sqrt{\gamma}\,e^{-\gamma q/2}\Theta(q)$ with $\gamma = \beta_0 - \beta_{\mathrm{eff}} > 0$.
   - **Exact Type $\mathrm{II}_1$ Thermodynamics and Three-Way Temperature Agreement:** For $\rho_{\beta_{\mathrm{eff}}}$, the renormalized entropy is strictly concave,
     $$S_{\mathrm{vN}}(\bar{q}) = 1 - \beta_0\bar{q} + \ln(\beta_0\bar{q}) \le 0,$$
     and three independent inverse temperatures agree identically: (i) Clausius thermodynamic $\partial S_{\mathrm{vN}}/\partial(-\bar{q}) = \beta_0 - \gamma = \beta_{\mathrm{eff}}$, (ii) modular thermal-time speed $\sigma_s^{\rho_\gamma} = \tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$, and (iii) operational Unruh–DeWitt detailed-balance ratio $\tilde{G}_-(\omega)/\tilde{G}_+(\omega) = e^{-\beta_0\omega}/\mathbb{P}(q\ge\omega) = e^{-\beta_{\mathrm{eff}}\omega}$.
   - **Critical Thresholds and No-Normal-KMS Theorem:**
     - On $\widehat{\mathcal{A}}_1$ ($\hat{q}\ge 0$), no faithful normal $\beta_{\mathrm{eff}}$-KMS state exists for $\beta_{\mathrm{eff}}\ge\beta_0$ (the background horizon temperature $T_0 = \beta_0^{-1}$ is a strict lower bound on positive equilibrium temperatures). Unconstrained maximum entropy selects the tracial state $\rho_{\max}=\Pi$ ($\gamma = \beta_0$, $\beta_{\mathrm{eff}}=0$), where thermal time **freezes identically** ($\sigma_s^{\max} = \mathrm{id}$); cold clocks ($\gamma > \beta_0$) produce negative effective temperature $\beta_{\mathrm{eff}} < 0$ (non-passive population inversion) and **reverse thermal time**. By contrast, a finite-band clock $q\in[0, E_{\max}]$ admits normal $\beta_{\mathrm{eff}}$-KMS states for all $\beta_{\mathrm{eff}}\in\mathbb{R}$ (cooling below $T_0$ via inverted clock states $\gamma < 0$).
     - On the uncompressed Type $\mathrm{II}_\infty$ factor $\widehat{\mathcal{A}}_\infty$, **no** faithful normal $\beta_{\mathrm{eff}}$-KMS state exists for any $\beta_{\mathrm{eff}}\in\mathbb{R}$ (only semifinite KMS weights). For a general compactly stabilized QRF with energy spectral multiplicity $m_{U_R}(E)$ (`arXiv:2403.11973`), normal $\beta_{\mathrm{eff}}$-KMS states exist if and only if $\int_{\mathbb{R}} e^{-(\beta_0 - \beta_{\mathrm{eff}})E} m_{U_R}(E)\,dE < \infty$.

3. **Theorem 3 (Exact Modular Flow, Non-Local Dispersive Breakdown, and Universal Fisher–Cramér–Rao Semiclassical Criteria):**
   For any classical-quantum state $|\Psi, f\rangle$ on $\widehat{\mathcal{A}}_1$ (or $\widehat{\mathcal{A}}_\infty$) with smooth positive clock energy density $P(q) = |f(q)|^2$ and log-potential $\Phi_P(q) = -\ln P(q)$, the exact density operator is $\rho_{\Psi,f} = \beta_0^{-1} e^{\beta_0\hat{q}} P(\hat{q})\Pi$, its exact shifted modular generator on dressed local observables $\hat{a}_1 = \Pi e^{i\hat{p}H_\xi} a e^{-i\hat{p}H_\xi}\Pi$ is
   $$\Delta K_P(\hat{q}; H_\xi) = \beta_0 H_\xi + \Phi_P(\hat{q} - H_\xi) - \Phi_P(\hat{q}) = \bigl(\beta_0 - \Phi_P'(\hat{q})\bigr)H_\xi + \frac{1}{2}\Phi_P''(\hat{q}) H_\xi^2 - \cdots,$$
   and its exact modular two-point correlation function is governed by the spectral kernel
   $$K_P^{(1)}(s, \omega) = \int_{\max(0,\omega)}^\infty dq\, P(q)^{1-is} P(q-\omega)^{is}, \qquad \langle\Psi,f|\hat{b}_1\sigma_s^{\Psi,f}(\hat{a}_1)|\Psi,f\rangle = \int_{-\infty}^\infty d\omega\,\rho_{ba}(\omega)\,e^{-is\beta_0\omega} K_P^{(1)}(s,\omega).$$
   - **Geometric Modular Rigidity:** $\sigma_s^{\Psi,f}$ generates a local geometric Killing flow if and only if $\Phi_P'' \equiv 0$ (the exponential Gibbs family of Theorem 2). Any non-exponential fluctuation ($\Phi_P'' \neq 0$) generates bilinear non-local operators $\frac{1}{2}\Phi_P''(\hat{q}) H_\xi^2$ and causes modular dephasing and frequency dispersion.
   - **Exact Closed-Form Kernels:** For a Gaussian clock ($P(q) = (2\pi\sigma_E^2)^{-1/2} e^{-(q-q_0)^2/(2\sigma_E^2)}$), $K_{\mathrm{Gauss}}(s,\omega) = \exp\!\bigl(-\frac{\omega^2}{2\sigma_E^2} s(s+i)\bigr)$ (satisfying exact KMS at $s=-i$ while exhibiting Gaussian dephasing $e^{-\omega^2 s^2/(2\sigma_E^2)}$ and quadratic dispersion $\delta\Omega_{\mathrm{mod}} = +\frac{\omega^2}{2\sigma_E^2}$). For the Type $\mathrm{II}_1$ Gamma family $P_{\alpha,\gamma}(q) = \frac{\gamma^\alpha}{\Gamma(\alpha)} q^{\alpha-1} e^{-\gamma q}\Theta(q)$, $K_{P_{\alpha,\gamma}}^{(1)}(s,\omega)$ evaluates in closed form via Tricomi's confluent hypergeometric function $U(a,b,z)$, interpolating analytically between the exact geometric Gibbs state ($\alpha=1$) and the Gaussian limit ($\alpha\to\infty$).
   - **Universal Fisher–Cramér–Rao Semiclassical Bounds:** For any smooth $P(q)$ vanishing at boundaries,
     $$K_P(s,\omega) = 1 - \frac{I_F[P]}{2}\,\omega^2\, s(s+i) + O(\omega^3), \qquad \frac{1}{\sigma_E^2} \le I_F[P] \le 4(\Delta t_{\mathrm{clock}})^2,$$
     where $I_F[P] = \int P(\partial_q \ln P)^2 dq$ is the classical Fisher information (both bounds saturated if and only if $f$ is a minimum-uncertainty Gaussian). Hence $\beta_0\sigma_E \gg 1$ is strictly **necessary** and $\Delta t_{\mathrm{clock}} \ll \beta_0$ is **sufficient** for modular thermal time to reproduce geometric Killing flow and Tolman's law $T_{\mathrm{loc}}(x)\sqrt{-g_{00}(x)} = \beta_0^{-1}$. For distributions with a nonzero boundary value $P(0^+) > 0$ on $[0,\infty)$, the leading linear modular-speed shift is universally $\delta\beta_{\mathrm{eff}} = -P(0^+)$.

4. **Theorem 4 (4D Schwarzschild–de Sitter Metric Backreaction and the Semiclassical Tolman Window):**
   Retaining the exact 4D Einstein backreaction of the fluctuating gravitating clock mass $M = q \in [0, M_{\mathrm{Nariai}})$ via the 4D Schwarzschild–de Sitter (Kottler) metric $f(r;M) = 1 - \frac{2G_N M}{r} - \frac{r^2}{\ell^2}$ and cosmological horizon temperature $T_c(M) = \kappa_c(M)/(2\pi)$ (obeying the exact First Law $dS_c/dM = -\beta_c(M)$):
   - For a local Unruh–DeWitt thermometer at fixed areal radius $r$ probing a conformal scalar field across a mass distribution $P(M)$ (mean $\bar{M}$, variance $\sigma_M^2$), the operational detailed-balance temperature $T_{\mathrm{op}}(r;\Omega_{\mathrm{loc}}) = -\Omega_{\mathrm{loc}} / \ln[\mathcal{F}_r(+\Omega_{\mathrm{loc}})/\mathcal{F}_r(-\Omega_{\mathrm{loc}})]$ satisfies the **exact non-perturbative zero-frequency identity** $T_{\mathrm{op}}(r;0^+) = \langle T_{\mathrm{loc}}(r;M)\rangle$, reconciling operational thermometry with the mean-geometry Tolman product $\mathcal{T}_{\bar{g}}(r) \equiv \langle T_{\mathrm{loc}}(r;M)\rangle\sqrt{-\bar{g}_{00}(r)}$ ($\bar{g}_{00}(r) = -f_0(r) = -f(r;\bar{M})$).
   - Both $\mathcal{T}_{\bar{g}}(r)$ and the mean-lapse product $\mathcal{T}_{\langle N\rangle}(r) \equiv \langle T_{\mathrm{loc}}\rangle\langle\sqrt{f}\rangle$ exhibit a **spatially varying $O(G_N^2\sigma_M^2)$ violation of Tolman's law**:
     $$\frac{\mathcal{T}_{\bar{g}}(r)}{T_c(\bar{M})} - 1 = \left[\frac{T_c''(\bar{M})}{2 T_c(\bar{M})} + \frac{T_c'(\bar{M})}{T_c(\bar{M})}\frac{G_N}{r f_0(r)} + \frac{3}{2}\frac{G_N^2}{r^2 f_0(r)^2}\right]\sigma_M^2 + O(\sigma_M^3),$$
     $$\frac{\mathcal{T}_{\langle N\rangle}(r) - \langle T_c(M)\rangle}{T_c(\bar{M})} = \frac{-\mathrm{Cov}(T_{\mathrm{loc}},\sqrt{f})}{T_c(\bar{M})} = \left[\frac{T_c'(\bar{M})}{T_c(\bar{M})}\frac{G_N}{r f_0(r)} + \frac{G_N^2}{r^2 f_0(r)^2}\right]\sigma_M^2 + O(\sigma_M^3).$$
     For $\bar{M}\ll M_{\mathrm{Nariai}}$, both spatially varying deviations are strictly positive everywhere on $0 < r < \ell$ (with $\mathcal{T}_{\bar{g}}(r) > T_c(\bar{M})$ everywhere, minimized at $r_* = \ell/\sqrt{3}$ with coefficient $\frac{53}{8} - 3\sqrt{3} \approx 1.4288$). Moreover, at finite probe frequency $\Omega_{\mathrm{loc}} > 0$, gravitational fluctuations break Planckian detailed balance with a strictly negative inverse-temperature shift $\beta_{\mathrm{op}}(r;\Omega_{\mathrm{loc}}) - \beta_{\mathrm{op}}(r;0^+) = -\bigl[\frac{\Omega_{\mathrm{loc}}}{2}\coth(\frac{\bar{\beta}_{\mathrm{loc}}\Omega_{\mathrm{loc}}}{2}) - \bar{\beta}_{\mathrm{loc}}^{-1}\bigr]\mathrm{Var}_M(\beta_{\mathrm{loc}}) + O(\sigma_M^3) < 0$.
   - **Semiclassical Tolman Window and Quantum-Gravitational Floor:** Combining the lower modular-locality bound of Theorem 3 ($\sigma_E \gg \hbar/(2\pi\ell)$) with the upper metric-backreaction bound of Theorem 4 ($\sigma_E \ll r f_0(r)/G_N$) establishes the exact two-sided semiclassical window
     $$\frac{\hbar}{2\pi\ell} \;\ll\; \sigma_E \;\ll\; \frac{r\,f_0(r)}{G_N},$$
     which opens if and only if $S_{\mathrm{dS}} = \frac{\pi\ell^2}{G_N\hbar} \gg \frac{\ell}{r f_0(r)}$, imposing an irreducible quantum-gravitational floor on the fractional Tolman-law error of $\varepsilon_{\mathrm{Tolman,min}}(r) = \frac{\sqrt{3}}{2}\frac{\ell}{r f_0(r)}\,S_{\mathrm{dS}}^{-1}$ (attaining $\frac{9}{4}S_{\mathrm{dS}}^{-1}$ at $r_* = \ell/\sqrt{3}$).

## Claim

partial result

## Which open part

Problem PC-000043 asks to: (1) formulate a mathematically consistent, diffeomorphism-invariant framework for equilibrium statistical states of coupled 4D Einstein–matter degrees of freedom on a spatially compact manifold accounting for UV/measure subtleties; (2) identify a physical selection principle singling out equilibrium states among general statistical states; and (3) determine under what semiclassical conditions their modular or thermal-time flow reproduces geometric proper-time flow and Tolman's local temperature redshift law.

We resolve all three clauses rigorously in the **perturbative quantum-gravity / semiclassical backreaction regime** on spatially compact 4D manifolds (specifically proving obstructions to off-shell and horizonless compact-manifold constructions, establishing the Type $\mathrm{II}_1$/$\mathrm{II}_\infty$ crossed-product equilibrium classification and selection principle on compact spacetimes with bifurcate Killing horizons such as $\mathrm{dS}_4$, proving exact modular-flow rigidity and universal Fisher–Cramér–Rao semiclassical criteria, and deriving exact $O(G_N^2\sigma_M^2)$ 4D Schwarzschild–de Sitter metric-backreaction deviations and the two-sided semiclassical Tolman window). The **full non-perturbative, background-independent** formulation of statistical equilibrium at Planckian curvature fluctuations ($G_N\hbar/\ell^2 \sim O(1)$) and on generic compact manifolds without Killing horizons remains open, which is why our claim is strictly `partial result`.

## Derivation

Throughout we set $c = k_B = 1$ and restore $\hbar$ explicitly where quantum-gravitational scales appear.

### 1. Proof of Theorem 1 (Classical and 4D ADM Compact-Manifold Obstructions)

#### 1.1 Empty Convergence Domain of Off-Shell Covariant Momentum-Map Gibbs States

In Chirco–Laudato–Mele (`arXiv:1911.06224`, Secs. 4.2–4.4), a first-order field theory on a fixed background $(\tilde{\mathcal{X}}, g)$ is parametrized via covariance fields $\eta:\mathcal{X}\to\tilde{\mathcal{X}}$, inducing canonical embedding variables $\tau^\mu(\vec{x})\in\mathsf{Emb}_G(\Sigma,\mathcal{X})$ and conjugate momenta $P_\mu(\vec{x})\in T^*_\tau\mathsf{Emb}_G(\Sigma,\mathcal{X})$ on the extended phase space $\Upsilon = T^*\mathscr{Y}_\tau\times T^*\mathsf{Emb}_G(\Sigma,\mathcal{X})$. The $\mathsf{diff}(\mathcal{X})$-equivariant co-momentum map (Eq. (4.24) of `1911.06224`) is
$$H(\xi)(\varphi,\Pi,\tau,P) = \int_\Sigma d^n x\,\xi^\mu(\tau(\vec{x}))\bigl(\mathcal{H}_\mu^{(\varphi)}(\varphi,\Pi,\tau;\vec{x}) + P_\mu(\vec{x})\bigr),$$
and the off-shell partition function (Eq. (4.35) of `1911.06224`) is defined by
$$Z(\xi, b) = \int_\Upsilon \mathcal{D}[\varphi,\Pi,\tau,P]\,\exp\bigl(-b\, H(\xi)(\varphi,\Pi,\tau,P)\bigr).$$

**Proof that $\Omega \equiv \{b\in\mathbb{R} : Z(\xi,b) < \infty\} = \emptyset$:** Fix any point $(\varphi,\Pi,\tau)$ in the base manifold of the cotangent bundle $T^*\mathsf{Emb}_G(\Sigma,\mathcal{X})$ and choose any finite-dimensional cylindrical/mode truncation $P_\mu(\vec{x}) = \sum_{I=1}^M P_{\mu,I}\psi_I(\vec{x})$ (or, already for $n=0$, a single parametrized mechanical system on $T^*\mathbb{R}\times\Gamma_0$ with constraint $C = p_t + H(q,p)$). Since $\mathcal{H}_\mu^{(\varphi)}(\varphi,\Pi,\tau;\vec{x})$ and $\xi^\mu(\tau(\vec{x}))$ are strictly independent of $P_\mu$, the cotangent fiber is a real vector space $\mathbb{R}^{(n+1)M}$ equipped with translation-invariant Liouville measure $\prod_{\mu,I} dP_{\mu,I}$. By Tonelli's theorem (the integrand is strictly positive),
$$Z_M(\xi, b) = \int \mathcal{D}[\varphi,\Pi,\tau]\,e^{-b\int_\Sigma \xi^\mu(\tau)\mathcal{H}_\mu^{(\varphi)}} \prod_{\mu,I} \int_{-\infty}^{+\infty} dP_{\mu,I}\,\exp\bigl(-b\,\xi^\mu_I(\tau)\, P_{\mu,I}\bigr),$$
where $\xi^\mu_I(\tau) = \int_\Sigma d^n x\,\xi^\mu(\tau(\vec{x}))\psi_I(\vec{x})$. For every mode with $\xi^\mu_I(\tau) \neq 0$, the symmetric cutoff integral is $\int_{-L}^{L} dP\,e^{-b\xi P} = \frac{2}{b\xi}\sinh(b\xi L) \to +\infty$ as $L\to\infty$ for every $b\neq 0$, while for $b=0$ it diverges as $2L\to+\infty$. Hence $Z(\xi,b) = +\infty$ identically for all $b\in\mathbb{R}$ and any nonzero $\xi\in\mathsf{diff}(\mathcal{X})$, so $\Omega = \emptyset$. Restricting $P_\mu$ to a half-space or compact ball explicitly breaks $\mathsf{Diff}(\mathcal{X})$ invariance (since diffeomorphisms rescale and mix components of $P_\mu$). Thus a normalizable covariant equilibrium state cannot live off-shell on $\Upsilon$; one must pass to the constrained gauge-invariant algebra.

#### 1.2 4D ADM DeWitt Supermetric, Flat-Torus Taub Charge, and Einstein Static Universe Instability

In the ADM formulation of 4D general relativity coupled to matter on a compact boundaryless 3-manifold $\Sigma$, the Hamiltonian constraint density is
$$\mathcal{H} = \frac{16\pi G_N}{\sqrt{q}}\, G_{ijkl}\,\pi^{ij}\pi^{kl} - \frac{\sqrt{q}}{16\pi G_N}\bigl(R^{(3)} - 2\Lambda\bigr) + \mathcal{H}_{\mathrm{mat}} = 0,$$
where $G_{ijkl} = \frac{1}{2}(q_{ik}q_{jl} + q_{il}q_{jk} - q_{ij}q_{kl})$. Decomposing $\pi^{ij} = \tilde{\pi}^{ij} + \frac{1}{3} q^{ij}\pi$ into its trace-free part ($q_{ij}\tilde{\pi}^{ij}=0$) and trace $\pi = q_{ij}\pi^{ij}$ yields
$$G_{ijkl}\pi^{ij}\pi^{kl} = \tilde{\pi}_{ij}\tilde{\pi}^{ij} - \frac{1}{6}\pi^2,$$
establishing the exact Lorentzian signature $(-,+,+,+,+,+)$ of $G_{ijkl}$ at every point of $\Sigma$ (one negative conformal/trace eigenvalue, five positive trace-free eigenvalues).

Now let $(\mathcal{M}, g_0)$ be a static globally hyperbolic solution with compact boundaryless $\Sigma$ and an everywhere timelike Killing vector $\xi = \partial_t$:

1. **Vacuum ($\Lambda = 0$) static background:** By Lichnerowicz's theorem, any globally static compact vacuum solution is flat, so $\Sigma$ is a flat 3-torus $T^3$ (or compact flat quotient) of volume $V_0$. Perturbing $q_{ij} = \delta_{ij} + \gamma_{ij}$, $\pi^{ij} = \delta\pi^{ij}$ and expanding $\int_{T^3}\mathcal{H}\,d^3x$ around $\delta_{ij}$:
   - The linearized constraints $\mathcal{H}^{(1)} = -\frac{1}{16\pi G_N}(\partial_i\partial_j\gamma_{ij} - \Delta\gamma) = 0$ and $\mathcal{H}_i^{(1)} = -2\partial_j\pi^{ij} = 0$ force all inhomogeneous conformal metric modes $\psi_{\mathbf{k}\neq 0}$ in the York decomposition to vanish on the linearized constraint surface, while in constant-mean-curvature (CMC) slicing ($\pi = \pi_0(t)$ homogeneous) the momentum decomposes orthogonally into $\pi^{ij} = \pi^{ij,\mathrm{TT}} + \pi_0^{ij,\mathrm{hom,TF}} + \frac{1}{3}\delta^{ij}\pi_0$.
   - For a pure conformal deformation $q_{ij} = \phi^4\delta_{ij}$, $R^{(3)} = -8\phi^{-5}\Delta\phi$ gives $-\frac{1}{16\pi G_N}\int_{T^3}\sqrt{q}R^{(3)}d^3x = -\frac{1}{2\pi G_N}\int_{T^3}|\nabla\phi|^2 d^3x \le 0$ (manifesting the off-shell conformal-factor negativity). By contrast, on the linearized constraint surface, the transverse-traceless metric perturbation $\gamma_{ij}^{\mathrm{TT}}$ satisfies $-\frac{1}{16\pi G_N}\int_{T^3}\delta^{(2)}(\sqrt{q}R^{(3)})d^3x = +\frac{1}{64\pi G_N}\int_{T^3}(\partial_k\gamma_{ij}^{\mathrm{TT}})^2 d^3x \ge 0$.
   - By Fischer–Marsden–Moncrief–Arms linearization stability (proved covariantly in `arXiv:2411.19931`), a linearized perturbation integrates to an exact solution of the nonlinear Einstein–matter equations if and only if the second-order Taub charge vanishes:
     $$Q_{\partial_t}^{(2)} = \int_{T^3}\!\left[16\pi G_N (\pi_{ij}^{\mathrm{TT}})^2 + \frac{1}{64\pi G_N}(\partial_k \gamma_{ij}^{\mathrm{TT}})^2 + \mathcal{H}_{\mathrm{mat}}\right]\!d^3x + 16\pi G_N V_0 (\pi_{ij}^{\mathrm{hom,TF}})^2 - \frac{8\pi G_N}{3} V_0 \pi_0^2 = 0.$$
     For matter obeying the weak energy condition ($\mathcal{H}_{\mathrm{mat}}\ge 0$), demanding staticity ($\pi_0 = 0$) forces $\pi_{ij}^{\mathrm{TT}} = \partial_k\gamma_{ij}^{\mathrm{TT}} = \pi_{ij}^{\mathrm{hom,TF}} = \mathcal{H}_{\mathrm{mat}} = 0$ (no non-trivial thermal state exists). Conversely, allowing $\pi_0\neq 0$ leaves a non-compact hyperbolic constraint surface $\frac{8\pi G_N}{3}V_0\pi_0^2 = H_{\mathrm{TT+shear+mat}} \in [0,\infty)$ of infinite Liouville volume, obstructing any normalizable microcanonical or canonical Gibbs measure.

2. **Non-vacuum ($\Lambda > 0$) static background (Einstein Static Universe $\mathbb{R}\times S^3$):** For a homogeneous isotropic $k=+1$ metric with scale factor $a(t)$ and barotropic matter $P = w\rho$ ($1+w>0$, $1+3w>0$; e.g. radiation $w=1/3$ or dust $w=0$), the Friedmann equations
   $$\frac{\dot{a}^2}{a^2} = \frac{8\pi G_N}{3}\rho + \frac{\Lambda}{3} - \frac{1}{a^2}, \qquad \frac{\ddot{a}}{a} = -\frac{4\pi G_N}{3}(1+3w)\rho + \frac{\Lambda}{3}$$
   admit a static solution $a = a_0$ at $4\pi G_N(1+w)\rho_0 = a_0^{-2}$ and $\Lambda = 4\pi G_N(1+3w)\rho_0$. Perturbing $a(t) = a_0(1+\delta(t))$ with adiabatic conservation $\rho(a) = \rho_0(a/a_0)^{-3(1+w)}$ yields
   $$\ddot{\delta} = \left.\frac{d}{da}\left[-\frac{4\pi G_N}{3}(1+3w)\rho_0 a_0^{3+3w} a^{-2-3w} + \frac{\Lambda}{3}a\right]\right|_{a=a_0}\delta = 4\pi G_N(1+3w)(1+w)\rho_0\,\delta = +\frac{1+3w}{a_0^2}\,\delta.$$
   Thus every SEC-satisfying fluid has a real exponential instability $\lambda = \sqrt{1+3w}/a_0 > 0$ ($\lambda = 1/a_0$ for dust, $\lambda = \sqrt{2}/a_0$ for thermal radiation), whose quadratic ADM Hamiltonian is an inverted oscillator, obstructing any global static Gibbs state.

**Resolution on spatially compact manifolds:** When the Killing vector $\xi$ reverses orientation across a **bifurcate Killing horizon** $\mathcal{B}$ (as in 4D de Sitter space with compact $\Sigma\simeq S^3$), the bulk Taub charge splits indefinitely between the causal patch $\mathcal{U}$ and its complement $\mathcal{U}'$: $H_\xi = H_\xi^{\mathcal{U}} - H_\xi^{\mathcal{U}'}$. Quantizing coupled matter and linearized gravitons in the GNS representation of the $\beta_0$-KMS state $|\Psi\rangle$ (e.g., Bunch–Davies, $\beta_0 = 2\pi\ell$) on the Type $\mathrm{III}_1$ local algebra $\mathcal{M}_{\mathcal{U}}$ ($\Delta_\Psi = e^{-\beta_0 H_\xi}$, $H_\xi|\Psi\rangle = 0$) and imposing the exact second-order linearization-stability constraint (`arXiv:2411.19931`)
$$\hat{C} = H_\xi + \hat{q} = 0$$
with a gravitating clock/observer QRF ($\hat{q} = H_{\mathrm{obs}}$, $[\hat{q},\hat{p}] = i$) produces the diffeomorphism-invariant Type $\mathrm{II}_\infty$ crossed-product factor (`arXiv:2112.12828`, `arXiv:2206.10780`, `arXiv:2306.01837`)
$$\widehat{\mathcal{A}}_\infty = \mathcal{M}_{\mathcal{U}}\rtimes_{\sigma^\Psi}\mathbb{R} = \bigl\{ e^{i\hat{p}H_\xi} a e^{-i\hat{p}H_\xi},\; g(\hat{q}) \;\big|\; a\in\mathcal{M}_{\mathcal{U}},\; g\in L^\infty(\mathbb{R}) \bigr\}''$$
acting on $\mathcal{H}_{\mathrm{QFT}}\otimes L^2(\mathbb{R})$, and—upon imposing observer energy positivity $\hat{q}\ge 0$ via $\Pi = \Theta(\hat{q})\in\widehat{\mathcal{A}}_\infty$—the compressed **Type $\mathrm{II}_1$ factor** $\widehat{\mathcal{A}}_1 = \Pi \widehat{\mathcal{A}}_\infty \Pi$. Its canonical semifinite trace (normalized so $\mathrm{Tr}(\Pi) = 1$) is (`arXiv:2306.01837`, Eq. (4.24))
$$\mathrm{Tr}(\hat{x}) = 2\pi\beta_0 \langle\Psi, p=0|\, e^{-\beta_0\hat{q}/2}\,\hat{x}\,e^{-\beta_0\hat{q}/2}\,|\Psi, p=0\rangle.$$

---

### 2. Proof of Theorem 2 (Exact Equilibrium Classification and Selection Principle on Gravitational Type II Factors)

#### 2.1 Dressed Killing-Time Automorphism Group

Define the strongly continuous one-parameter unitary group $u(t) = e^{-it\hat{q}}\Pi \in \widehat{\mathcal{A}}_1$ (or $e^{-it\hat{q}}\in\widehat{\mathcal{A}}_\infty$) and its inner automorphism group $\tilde{\alpha}_t(\hat{x}) \equiv u(t)\hat{x} u(t)^*$. Using $[\hat{q},\hat{p}] = i \implies e^{-i\hat{p}H_\xi}\hat{q}e^{i\hat{p}H_\xi} = \hat{q} - H_\xi$, we compute on any compressed dressed observable $\hat{a}_1 = \Pi e^{i\hat{p}H_\xi} a e^{-i\hat{p}H_\xi}\Pi$:
$$\tilde{\alpha}_t(\hat{a}_1) = \Pi e^{-it\hat{q}} e^{i\hat{p}H_\xi} a e^{-i\hat{p}H_\xi} e^{it\hat{q}}\Pi = \Pi e^{i\hat{p}H_\xi} e^{-it(\hat{q}-H_\xi)} a e^{it(\hat{q}-H_\xi)} e^{-i\hat{p}H_\xi}\Pi = \Pi e^{i\hat{p}H_\xi}\bigl(e^{it H_\xi} a e^{-it H_\xi}\bigr) e^{-i\hat{p}H_\xi}\Pi = \Pi\,\widehat{\alpha_t(a)}\,\Pi,$$
while $\tilde{\alpha}_t(g(\hat{q})\Pi) = g(\hat{q})\Pi$. Thus $\tilde{\alpha}_t$ acts identically as the geometric Killing time translation $\alpha_t(a) = e^{it H_\xi} a e^{-it H_\xi}$ on dressed local fields while conserving the clock/horizon charge $\hat{q}$.

#### 2.2 Proof of the Four-Way Equivalence on $\widehat{\mathcal{A}}_1$ and No-KMS Theorem on $\widehat{\mathcal{A}}_\infty$

Let $\widehat{\mathcal{A}}$ denote either $\widehat{\mathcal{A}}_1$ (with identity $\mathbf{1}_{\widehat{\mathcal{A}}} = \Pi$) or $\widehat{\mathcal{A}}_\infty$ (with identity $\mathbf{1}$). By Takesaki duality, since $\mathcal{M}_{\mathcal{U}}$ is a Type $\mathrm{III}_1$ factor, $\widehat{\mathcal{A}}_\infty$ is a Type $\mathrm{II}_\infty$ factor and $\widehat{\mathcal{A}}_1 = \Pi\widehat{\mathcal{A}}_\infty\Pi$ is a Type $\mathrm{II}_1$ factor; in both cases the center is trivial: $\mathcal{Z}(\widehat{\mathcal{A}}) = \mathbb{C}\mathbf{1}_{\widehat{\mathcal{A}}}$.

**(i) $\Longleftrightarrow$ (ii):** Any faithful normal state $\widehat{\omega}_\rho(\hat{x}) = \mathrm{Tr}(\rho\hat{x})$ on a semifinite factor has modular automorphism group $\sigma_s^\rho(\hat{x}) = \rho^{is}\hat{x}\rho^{-is}$, which is the unique strongly continuous one-parameter automorphism group satisfying the $(-1)$-KMS condition $\widehat{\omega}_\rho(\hat{y}\sigma_{-i}^\rho(\hat{x})) = \widehat{\omega}_\rho(\hat{x}\hat{y})$ (Tomita–Takesaki uniqueness). On the other hand, $\widehat{\omega}_\rho$ is $\beta_{\mathrm{eff}}$-KMS with respect to $\tilde{\alpha}_t$ if and only if $t\mapsto\widehat{\omega}_\rho(\hat{y}\tilde{\alpha}_t(\hat{x}))$ extends analytically to the strip between $\mathrm{Im}\, z = 0$ and $\mathrm{Im}\, z = \beta_{\mathrm{eff}}$ with boundary value $\widehat{\omega}_\rho(\hat{y}\tilde{\alpha}_{t+i\beta_{\mathrm{eff}}}(\hat{x})) = \widehat{\omega}_\rho(\tilde{\alpha}_t(\hat{x})\hat{y})$. Rescaling $z = -\beta_{\mathrm{eff}} s$ identifies this directly with the $(-1)$-KMS condition for $s\mapsto\tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$, which by uniqueness holds if and only if $\sigma_s^\rho = \tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$ for all $s\in\mathbb{R}$.

**(ii) $\Longrightarrow$ (iv) and Type $\mathrm{II}_\infty$ obstruction:** Suppose $\rho^{is}\hat{x}\rho^{-is} = e^{+is\beta_{\mathrm{eff}}\hat{q}}\hat{x}e^{-is\beta_{\mathrm{eff}}\hat{q}}$ for all $\hat{x}\in\widehat{\mathcal{A}}$ and $s\in\mathbb{R}$. Then $v(s) \equiv e^{-is\beta_{\mathrm{eff}}\hat{q}}\rho^{is} \in \widehat{\mathcal{A}}\cap\widehat{\mathcal{A}}' = \mathbb{C}\mathbf{1}_{\widehat{\mathcal{A}}}$ is a strongly continuous unitary character of $\mathbb{R}$, so $v(s) = e^{ics}\mathbf{1}_{\widehat{\mathcal{A}}}$ for some $c\in\mathbb{R}$. By Stone's theorem, $\rho = e^c e^{+\beta_{\mathrm{eff}}\hat{q}}\mathbf{1}_{\widehat{\mathcal{A}}}$. Evaluating the trace gives
$$\mathrm{Tr}\bigl(e^{+\beta_{\mathrm{eff}}\hat{q}}\mathbf{1}_{\widehat{\mathcal{A}}}\bigr) = \beta_0 \int_{\mathrm{spec}(\hat{q})} dq\, e^{-(\beta_0 - \beta_{\mathrm{eff}})q}.$$
- On $\widehat{\mathcal{A}}_\infty$, $\mathrm{spec}(\hat{q}) = \mathbb{R}$, so the integral is $+\infty$ for **every** $\beta_{\mathrm{eff}}\in\mathbb{R}$: **no faithful normal $\beta_{\mathrm{eff}}$-KMS state exists on $\widehat{\mathcal{A}}_\infty$** (only semifinite KMS weights $\varphi_{\beta_{\mathrm{eff}}}(\hat{x}) = \mathrm{Tr}(e^{\beta_{\mathrm{eff}}\hat{q}}\hat{x})$).
- On $\widehat{\mathcal{A}}_1$, $\mathrm{spec}(\hat{q}\Pi) = [0,\infty)$, so $\mathrm{Tr}(e^{\beta_{\mathrm{eff}}\hat{q}}\Pi) = \frac{\beta_0}{\beta_0 - \beta_{\mathrm{eff}}} < \infty$ **if and only if** $\beta_{\mathrm{eff}} < \beta_0$, uniquely fixing $e^c = \frac{\beta_0 - \beta_{\mathrm{eff}}}{\beta_0}$ and $\rho = \rho_{\beta_{\mathrm{eff}}} = \frac{\beta_0 - \beta_{\mathrm{eff}}}{\beta_0} e^{\beta_{\mathrm{eff}}\hat{q}}\Pi$.
- More generally, for a compactly stabilized QRF with spectral multiplicity $m_{U_R}(E)$ (`arXiv:2403.11973`, Thm. 5.9), $\mathrm{Tr}(e^{\beta_{\mathrm{eff}}\hat{q}}) = \beta_0\int_{\mathbb{R}} e^{-(\beta_0-\beta_{\mathrm{eff}})E} m_{U_R}(E)\,dE$, so a normal $\beta_{\mathrm{eff}}$-KMS state exists if and only if this shifted Laplace transform converges (generalizing the $\beta_{\mathrm{eff}}=0$ finiteness criterion of `2403.11973`). For a bounded-band clock $m_{U_R}(E) = \mathbf{1}_{[0,E_{\max}]}(E)$, convergence holds for all $\beta_{\mathrm{eff}}\in\mathbb{R}$.

**(iv) $\Longrightarrow$ (i) (Strip Analyticity via Noncommutative Hölder Inequality):** Set $\rho = Z^{-1} e^{\beta_{\mathrm{eff}}\hat{q}}\Pi$ with $\beta_{\mathrm{eff}} < \beta_0$ and $Z = \frac{\beta_0}{\beta_0 - \beta_{\mathrm{eff}}}$. For $\beta_{\mathrm{eff}} > 0$ and any $z = t + iy$ with $y\in[0,\beta_{\mathrm{eff}}]$, cyclicity of $\mathrm{Tr}$ gives
$$F_{\hat{y}\hat{x}}(t+iy) = Z^{-1}\mathrm{Tr}\Bigl(\bigl(e^{(\beta_{\mathrm{eff}}-y)\hat{q}/2}\hat{y}e^{y\hat{q}/2}\bigr)\bigl(e^{y\hat{q}/2}\tilde{\alpha}_t(\hat{x})e^{(\beta_{\mathrm{eff}}-y)\hat{q}/2}\bigr)\Bigr).$$
Applying the noncommutative Hölder inequality in $L^p(\widehat{\mathcal{A}}_1,\mathrm{Tr})$ with conjugate exponents $p_1 = \frac{\beta_{\mathrm{eff}}}{\beta_{\mathrm{eff}}-y}$, $p_2 = \frac{\beta_{\mathrm{eff}}}{y}$ ($\frac{1}{p_1}+\frac{1}{p_2}=1$) yields $\|e^{(\beta_{\mathrm{eff}}-y)\hat{q}}\|_{p_1} = Z^{1/p_1}$, $\|e^{y\hat{q}}\|_{p_2} = Z^{1/p_2}$, and therefore the uniform strip bound
$$\bigl|F_{\hat{y}\hat{x}}(t+iy)\bigr| \le Z^{-1}\|\hat{y}\|_\infty \|\hat{x}\|_\infty Z^{1/p_1 + 1/p_2} = \|\hat{x}\|_\infty\|\hat{y}\|_\infty < \infty \qquad \forall\, y\in[0,\beta_{\mathrm{eff}}].$$
At $y = \beta_{\mathrm{eff}}$, $e^{-i(t+i\beta_{\mathrm{eff}})\hat{q}} = e^{-it\hat{q}}e^{\beta_{\mathrm{eff}}\hat{q}}$ and $e^{+i(t+i\beta_{\mathrm{eff}})\hat{q}} = e^{it\hat{q}}e^{-\beta_{\mathrm{eff}}\hat{q}}$, so cyclicity cancels $e^{\pm\beta_{\mathrm{eff}}\hat{q}}$ and yields $F_{\hat{y}\hat{x}}(t+i\beta_{\mathrm{eff}}) = \widehat{\omega}_\rho(\tilde{\alpha}_t(\hat{x})\hat{y})$. The same proof applies to $\beta_{\mathrm{eff}} < 0$ on the lower strip $[\beta_{\mathrm{eff}}, 0]$, while $\beta_{\mathrm{eff}} = 0$ is the tracial state $\rho_{\max}=\Pi$.

**(iii) $\Longleftrightarrow$ (iv) (Variational Constrained Maximum Entropy via Relative Entropy):** Let $\rho\in L^1_+(\widehat{\mathcal{A}}_1,\mathrm{Tr})$ be any density operator with $\mathrm{Tr}(\rho)=1$ and fixed finite expectation $\mathrm{Tr}(\rho\hat{q}) = \bar{q}\in(0,\infty)$. Choose the unique canonical Gibbs operator $\rho_* = \frac{\gamma}{\beta_0} e^{(\beta_0-\gamma)\hat{q}}\Pi$ with $\gamma = \bar{q}^{-1} > 0$, which satisfies $\mathrm{Tr}(\rho_*\hat{q}) = \gamma\int_0^\infty q e^{-\gamma q} dq = \bar{q}$. By strict positivity of the Umegaki/Araki relative entropy on the Type $\mathrm{II}_1$ factor $\widehat{\mathcal{A}}_1$,
$$0 \le S(\rho\|\rho_*) = \mathrm{Tr}\bigl(\rho(\ln\rho - \ln\rho_*)\bigr) = -S_{\mathrm{vN}}(\rho) - \ln(\gamma/\beta_0) - (\beta_0 - \gamma)\bar{q} = S_{\mathrm{vN}}(\rho_*) - S_{\mathrm{vN}}(\rho),$$
with equality **if and only if** $\rho = \rho_*$. Evaluating $S_{\mathrm{vN}}(\rho_*)$ directly gives
$$S_{\mathrm{vN}}(\bar{q}) = -\mathrm{Tr}(\rho_*\ln\rho_*) = 1 - \beta_0\bar{q} + \ln(\beta_0\bar{q}) \le 0,$$
with unique global maximum $S_{\mathrm{vN}} = 0$ at $\bar{q} = \beta_0^{-1}$ ($\gamma = \beta_0$, $\beta_{\mathrm{eff}} = 0$, $\rho_{\max} = \Pi$).

#### 2.3 Three-Way Temperature Agreement and Operational Detailed Balance

For the purification $|\Psi, f\rangle = |\Psi\rangle\otimes f(q)$ with $P(q) = |f(q)|^2$ supported on $[0,\infty)$, we verify directly from $\mathrm{Tr}(\rho_{\Psi,f}\hat{a}_1\hat{b}_1) = \langle\Psi,f|\hat{a}_1\hat{b}_1|\Psi,f\rangle$ (using $H_\xi|\Psi\rangle = 0$ and $\Pi|\Psi,f\rangle = |\Psi,f\rangle$) that
$$\rho_{\Psi,f} = \frac{1}{\beta_0} e^{\beta_0\hat{q}} P(\hat{q})\Pi \in \widehat{\mathcal{A}}_1$$
is exact (cf. `arXiv:2306.01837`, Eq. (4.18) at $|\Phi\rangle = |\Psi\rangle$). Under Killing evolution $\tilde{\alpha}_t(\hat{a}_1) = \Pi e^{i\hat{p}H_\xi}\alpha_t(a)e^{-i\hat{p}H_\xi}\Pi$, the forward and backward dressed two-point functions are:
$$G_+(t) = \langle\Psi,f|\hat{a}_1^\dagger \tilde{\alpha}_t(\hat{a}_1)|\Psi,f\rangle = \int_0^\infty dq\, P(q)\,\langle\Psi| a^\dagger \Theta(q - H_\xi) e^{it H_\xi} a |\Psi\rangle = \int_{-\infty}^\infty d\omega\,\rho_{a^\dagger a}(\omega)\,e^{it\omega}\,\mathbb{P}(q\ge\omega),$$
$$G_-(t) = \langle\Psi,f|\tilde{\alpha}_t(\hat{a}_1)\hat{a}_1^\dagger|\Psi,f\rangle = \int_0^\infty dq\, P(q)\,\langle\Psi| e^{it H_\xi} a e^{-it H_\xi} \Theta(q - H_\xi) a^\dagger |\Psi\rangle = \int_{-\infty}^\infty d\omega\,\rho_{a^\dagger a}(\omega)\,e^{-\beta_0\omega} e^{it\omega}\,\mathbb{P}(q\ge -\omega),$$
where in $G_-(t)$ we used the exact modular conjugation identity $\langle\Psi| x F(H_\xi) y |\Psi\rangle = \langle\Psi| y\,\Delta_\Psi F(-H_\xi) x |\Psi\rangle$ ($J_\Psi H_\xi J_\Psi = -H_\xi$). Taking Fourier transforms gives, for every $\omega > 0$ (since $q\ge 0 \implies \mathbb{P}(q\ge -\omega) = 1$),
$$\frac{\tilde{G}_-(\omega)}{\tilde{G}_+(\omega)} = \frac{e^{-\beta_0\omega}}{\mathbb{P}(q\ge\omega)}.$$
For the exponential Gibbs clock $P_\gamma(q) = \gamma e^{-\gamma q}\Theta(q)$, $\mathbb{P}(q\ge\omega) = e^{-\gamma\omega}$, so $\tilde{G}_-(\omega)/\tilde{G}_+(\omega) = e^{-(\beta_0 - \gamma)\omega} = e^{-\beta_{\mathrm{eff}}\omega}$, matching both the modular flow rate $\beta_{\mathrm{eff}} = \beta_0 - \gamma$ and the Clausius temperature $\frac{\partial S_{\mathrm{vN}}}{\partial(-\bar{q})} = \beta_0 - \bar{q}^{-1} = \beta_0 - \gamma$ identically. For a finite-band clock $P_\gamma(q) \propto e^{-\gamma q}\mathbf{1}_{[0,E_{\max}]}(q)$ ($\gamma\in\mathbb{R}$), the upper cutoff replaces $\mathbb{P}(q\ge -\omega)/\mathbb{P}(q\ge\omega)$ with $\mathbb{P}(q\in[0,E_{\max}-\omega])/\mathbb{P}(q\in[\omega,E_{\max}]) = e^{+\gamma\omega}$ for all $0 < \omega < E_{\max}$ and all $\gamma\in\mathbb{R}$, yielding $\tilde{G}_-(\omega)/\tilde{G}_+(\omega) = e^{-(\beta_0-\gamma)\omega}$ even for $\gamma < 0$ ($\beta_{\mathrm{eff}} > \beta_0$, cooling below $T_0$).

---

### 3. Proof of Theorem 3 (Exact Modular Flow, Non-Locality, and Fisher–Cramér–Rao Semiclassical Criteria)

#### 3.1 Shifted Modular Generator and Rigidity of Geometric Modular Flow

Let $|\Psi,f\rangle$ have positive smooth density $P(q) = |f(q)|^2$ on $\mathrm{supp}(P) = [0,\infty)$ (Type $\mathrm{II}_1$) or $\mathbb{R}$ (Type $\mathrm{II}_\infty$), and write $\Phi_P(q) \equiv -\ln P(q)$ and $K_P(q) \equiv -\ln\rho_{\Psi,f}(q) = -\beta_0 q + \Phi_P(q) + \ln\beta_0$. Since $\Pi = \Theta(\hat{q})$ commutes with $e^{\pm is K_P(\hat{q})}$, the exact modular flow on any dressed observable $\hat{a}_1 = \Pi e^{i\hat{p}H_\xi} a e^{-i\hat{p}H_\xi}\Pi$ is
$$\sigma_s^{\Psi,f}(\hat{a}_1) = e^{-is K_P(\hat{q})} \hat{a}_1 e^{+is K_P(\hat{q})} = \Pi\, e^{i\hat{p}H_\xi}\,\Bigl[e^{-is \Delta K_P(\hat{q}; H_\xi)}\, a\, e^{+is \Delta K_P(\hat{q}; H_\xi)}\Bigr]\, e^{-i\hat{p}H_\xi}\,\Pi,$$
where, because $[\hat{q}, H_\xi] = [\hat{q}, a] = 0$, we have subtracted $K_P(\hat{q})$ inside the exponent to define the **shifted modular generator**
$$\Delta K_P(\hat{q}; H_\xi) \equiv K_P(\hat{q} - H_\xi) - K_P(\hat{q}) = \beta_0 H_\xi + \Phi_P(\hat{q} - H_\xi) - \Phi_P(\hat{q}).$$
Expanding in powers of $H_\xi$ gives
$$\Delta K_P(\hat{q}; H_\xi) = \bigl(\beta_0 - \Phi_P'(\hat{q})\bigr) H_\xi + \frac{1}{2}\Phi_P''(\hat{q}) H_\xi^2 - \frac{1}{6}\Phi_P'''(\hat{q}) H_\xi^3 + \cdots.$$
Therefore, $\sigma_s^{\Psi,f}$ acts as a state-independent geometric Killing flow $\tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$ if and only if $\Phi_P(q-\omega) - \Phi_P(q) = (\beta_{\mathrm{eff}} - \beta_0)\omega$ for all admissible $q,\omega$, i.e. $\Phi_P'' \equiv 0$, uniquely selecting the exponential family $P_\gamma(q) = \gamma e^{-\gamma q}\Theta(q)$. Whenever $\Phi_P'' \neq 0$, the quadratic term $\frac{1}{2}\Phi_P''(\hat{q}) H_\xi^2$ produces a non-local bilinear stress-energy operator: on a local field $\phi(x)$ with $[\phi(x), H_\xi] = i\mathcal{L}_\xi\phi(x)$, the infinitesimal modular derivation contains $\frac{1}{2}\Phi_P''(\hat{q})\{H_\xi, \mathcal{L}_\xi\phi(x)\}_+$, delocalizing $\phi(x)$ across the entire Cauchy slice $\Sigma$.

#### 3.2 Exact Modular Correlation Kernel, Gaussian Solution, and Type $\mathrm{II}_1$ Gamma/Tricomi Solution

Evaluating $\langle\Psi,f|\hat{b}_1\sigma_s^{\Psi,f}(\hat{a}_1)|\Psi,f\rangle$ using $\langle\Psi|H_\xi = 0$, $H_\xi|\Psi\rangle = 0$, and $e^{-i\hat{p}H_\xi}\Pi(e^{\beta_0\hat{q}}P(\hat{q}))^{is}e^{i\hat{p}H_\xi} = \Theta(\hat{q}-H_\xi) e^{is\beta_0(\hat{q}-H_\xi)} P(\hat{q}-H_\xi)^{is}$ yields
$$\langle\Psi,f|\hat{b}_1\sigma_s^{\Psi,f}(\hat{a}_1)|\Psi,f\rangle = \int_0^\infty dq\, P(q)^{1-is} \langle\Psi| b\,\Theta(q - H_\xi)\, e^{-is\beta_0 H_\xi}\, P(q - H_\xi)^{is}\, a |\Psi\rangle = \int_{-\infty}^\infty d\omega\,\rho_{ba}(\omega)\, e^{-is\beta_0\omega} K_P^{(1)}(s,\omega),$$
where $\rho_{ba}(\omega) = \langle\Psi| b\,dE_{H_\xi}(\omega)\, a |\Psi\rangle$ is the spectral measure of $H_\xi$ and
$$K_P^{(1)}(s,\omega) \equiv \int_{\max(0,\omega)}^\infty dq\, P(q)^{1-is} P(q-\omega)^{is}$$
(with lower limit $-\infty$ in Type $\mathrm{II}_\infty$). At the KMS boundary $s = -i$, $K_P^{(1)}(-i,\omega) = \int_{\max(0,\omega)}^\infty P(q-\omega)\,dq = \int_{\max(0,-\omega)}^\infty P(u)\,du = \mathbb{P}(q\ge -\omega)$, reproducing the exact KMS identity $\langle\Psi,f|\hat{b}_1\sigma_{-i}^{\Psi,f}(\hat{a}_1)|\Psi,f\rangle = \langle\Psi,f|\hat{a}_1\hat{b}_1|\Psi,f\rangle$ for arbitrary $P$.

1. **Closed-form Gaussian kernel:** For $P(q) = (2\pi\sigma_E^2)^{-1/2} \exp\bigl(-(q-q_0)^2/(2\sigma_E^2)\bigr)$ on $\mathbb{R}$,
   $$\frac{P(q-\omega)}{P(q)} = \exp\!\left(\frac{(q-q_0)\omega}{\sigma_E^2} - \frac{\omega^2}{2\sigma_E^2}\right) \implies K_{\mathrm{Gauss}}(s,\omega) = \exp\!\left(-\frac{\omega^2}{2\sigma_E^2}\, s(s+i)\right).$$
   For real thermal time $s\in\mathbb{R}$, $|K_{\mathrm{Gauss}}(s,\omega)| = e^{-\omega^2 s^2/(2\sigma_E^2)} < 1$ causes Gaussian dephasing on thermal-time scale $s_{\mathrm{dec}} \sim \sigma_E/|\omega|$, while the phase $e^{-is(\beta_0\omega + \omega^2/(2\sigma_E^2))}$ shifts creation ($\omega > 0$) and annihilation ($\omega < 0$) modular frequencies asymmetrically.
2. **Closed-form Type $\mathrm{II}_1$ Gamma/Tricomi kernel:** For $P_{\alpha,\gamma}(q) = \frac{\gamma^\alpha}{\Gamma(\alpha)} q^{\alpha-1} e^{-\gamma q}\Theta(q)$ ($\alpha,\gamma > 0$), substituting $q = \omega(1+u)$ for $\omega > 0$ and invoking the integral representation $\Gamma(a) U(a,b,z) = \int_0^\infty e^{-zu} u^{a-1}(1+u)^{b-a-1}du$ of Tricomi's confluent hypergeometric function gives
   $$K_{P_{\alpha,\gamma}}^{(1)}(s,\omega) = \frac{\Gamma\bigl(1 + i(\alpha-1)s\bigr)}{\Gamma(\alpha)}\,(\gamma\omega)^\alpha\, e^{-\gamma\omega(1-is)}\, U\bigl(1 + i(\alpha-1)s,\;\alpha+1,\;\gamma\omega\bigr) \qquad (\omega > 0),$$
   and similarly for $\omega < 0$ ($q = |\omega|u$):
   $$K_{P_{\alpha,\gamma}}^{(1)}(s,-|\omega|) = \frac{\Gamma\bigl(\alpha - i(\alpha-1)s\bigr)}{\Gamma(\alpha)}\,(\gamma|\omega|)^\alpha\, e^{-is\gamma|\omega|}\, U\bigl(\alpha - i(\alpha-1)s,\;\alpha+1,\;\gamma|\omega|\bigr).$$
   At $\alpha = 1$, $U(1,2,z) = z^{-1}$ recovers the exact geometric Gibbs kernel $e^{-\gamma\max(0,\omega)} e^{+is\gamma\omega}$; at $s = -i$ (all $\alpha > 0, \omega > 0$), $U(\alpha,\alpha+1,z) = z^{-\alpha}$ yields $K_{P_{\alpha,\gamma}}^{(1)}(-i,\omega) = 1$ identically; for $\alpha > 2$, its Fisher information is $I_F[P_{\alpha,\gamma}] = \frac{\gamma^2}{\alpha - 2} = \frac{\alpha}{\alpha-2}\sigma_E^{-2} > \sigma_E^{-2}$, approaching $\sigma_E^{-2}$ in the Gaussian limit $\alpha\to\infty$.

#### 3.3 Universal Fisher–Cramér–Rao Semiclassical Bounds

Expanding $\ln[P(q-\omega)/P(q)] = \omega\Phi_P'(q) - \frac{1}{2}\omega^2\Phi_P''(q) + O(\omega^3)$ inside $K_P(s,\omega) = \int dq\,P(q)\exp\bigl(is\ln[P(q-\omega)/P(q)]\bigr)$ gives:
- At $O(\omega)$: $is\omega\int P\Phi_P'\,dq = -is\omega\int P'\,dq = +is\omega P(0^+)$ (on $[0,\infty)$) or $0$ (if $P$ vanishes at boundaries). Hence a nonzero boundary density $P(0^+) > 0$ universally induces a leading linear modular-speed renormalization $\delta\beta_{\mathrm{eff}} = -P(0^+)$.
- For smooth $P$ vanishing with $P'$ at the boundaries, integration by parts gives $\int P\Phi_P'\,dq = 0$ and $\int P\Phi_P''\,dq = \int P(\Phi_P')^2\,dq = I_F[P]$, yielding the universal expansion
  $$K_P(s,\omega) = 1 - \frac{I_F[P]}{2}\,\omega^2\, s(s+i) + O(\omega^3).$$
Writing $f(q) = \sqrt{P(q)} e^{i\theta(q)}$, the clock-time variance $\mathrm{Var}_f(\hat{p}) = (\Delta t_{\mathrm{clock}})^2$ satisfies
$$(\Delta t_{\mathrm{clock}})^2 = \int |f'(q)|^2 dq - \left(\int P(q)\theta'(q)\,dq\right)^2 = \frac{1}{4} I_F[P] + \mathrm{Var}_P(\theta') \ge \frac{1}{4} I_F[P],$$
while the classical Cramér–Rao inequality gives $I_F[P] \ge \sigma_E^{-2}$. Combining both inequalities yields the universal double bound
$$\frac{1}{\sigma_E^2} \;\le\; I_F[P] \;\le\; 4(\Delta t_{\mathrm{clock}})^2,$$
with both inequalities simultaneously saturated if and only if $P$ is Gaussian and $\theta'(q) = \text{const}$ (minimum-uncertainty clock state). For typical thermal excitations $\omega \sim \beta_0^{-1}$, the dimensionless modular non-locality parameter $\varepsilon_{\mathrm{mod}} = \frac{I_F[P]}{2\beta_0^2}$ obeys
$$\frac{1}{2(\beta_0\sigma_E)^2} \;\le\; \varepsilon_{\mathrm{mod}} \;\le\; 2\left(\frac{\Delta t_{\mathrm{clock}}}{\beta_0}\right)^2.$$
Thus $\beta_0\sigma_E \gg 1$ is strictly necessary and $\Delta t_{\mathrm{clock}} \ll \beta_0$ is sufficient for $\sigma_s^{\Psi,f}$ to reproduce geometric Killing flow $\tilde{\alpha}_{-\beta_0 s}$, proper-time speed $ds_{\mathrm{prop}}/ds_{\mathrm{th}} = \beta_0\sqrt{-g_{00}(x)}$, and Tolman's law $T_{\mathrm{loc}}(x)\sqrt{-g_{00}(x)} = \beta_0^{-1}$.

---

### 4. Proof of Theorem 4 (4D Schwarzschild–de Sitter Backreaction and the Semiclassical Tolman Window)

#### 4.1 Exact 4D Schwarzschild–de Sitter Backreaction Geometry

When the gravitating clock mass-energy $M = q \in [0, M_{\mathrm{Nariai}})$ ($M_{\mathrm{Nariai}} = \frac{\ell}{3\sqrt{3} G_N}$) backreacts on the 4D de Sitter static patch ($\Lambda = 3/\ell^2$), each mass sector $|M\rangle$ is governed by the exact 4D Schwarzschild–de Sitter (Kottler) metric
$$ds^2 = -f(r;M)\,dt^2 + \frac{dr^2}{f(r;M)} + r^2 d\Omega_2^2, \qquad f(r;M) = 1 - \frac{2G_N M}{r} - \frac{r^2}{\ell^2},$$
where $r$ is the diffeomorphism-invariant areal radius ($A(r) = 4\pi r^2$). Expanding the cosmological horizon root $f(r_c;M)=0$ in $\mu \equiv G_N M/\ell \ll 1$ gives
$$r_c(M) = \ell\left(1 - \mu - \frac{3}{2}\mu^2 - 4\mu^3 - \frac{105}{8}\mu^4 + O(\mu^5)\right),$$
$$S_c(M) = \frac{\pi r_c(M)^2}{G_N} = \frac{\pi\ell^2}{G_N}\left(1 - 2\mu - 2\mu^2 - 5\mu^3 - 16\mu^4 + O(\mu^5)\right),$$
$$\kappa_c(M) = \frac{r_c}{\ell^2} - \frac{G_N M}{r_c^2} = \frac{1}{\ell}\left(1 - 2\mu - \frac{7}{2}\mu^2 - 12\mu^3 + O(\mu^4)\right),$$
$$\beta_c(M) = \frac{2\pi}{\kappa_c(M)} = 2\pi\ell\left(1 + 2\mu + \frac{15}{2}\mu^2 + 32\mu^3 + O(\mu^4)\right),$$
which satisfies the exact First Law $\frac{dS_c}{dM} = -\beta_c(M)$ for all $M\in[0, M_{\mathrm{Nariai}})$ (verified by differentiating $r_c^3 - \ell^2 r_c + 2G_N M\ell^2 = 0 \implies \frac{dr_c}{dM} = -\frac{2G_N \ell^2}{3r_c^2 - \ell^2} = -\frac{G_N}{\kappa_c r_c}$, hence $\frac{dS_c}{dM} = \frac{2\pi r_c}{G_N}\frac{dr_c}{dM} = -\frac{2\pi}{\kappa_c} = -\beta_c(M)$).

#### 4.2 Ensemble Tolman Products and Operational Unruh–DeWitt Thermometry

Consider a fluctuating mass ensemble $P(M)$ with mean $\bar{M}$, variance $\sigma_M^2$, and $f_0(r) \equiv f(r;\bar{M})$. Because $f(r;M) = f_0(r) - \frac{2G_N \delta M}{r}$ is linear in $M$, the mean metric satisfies $\bar{g}_{00}(r) = \langle g_{00}(r;M)\rangle = -f_0(r)$ identically. In each sector $M$, the local Tolman temperature is $T_{\mathrm{loc}}(r;M) = T_c(M)/\sqrt{f(r;M)}$ ($\beta_{\mathrm{loc}}(r;M) = T_{\mathrm{loc}}^{-1}$). Expanding $f(r;M)^{-1/2} = f_0(r)^{-1/2}\bigl(1 + \frac{G_N\delta M}{r f_0} + \frac{3}{2}\frac{G_N^2(\delta M)^2}{r^2 f_0^2} + O(\delta M^3)\bigr)$ and $f(r;M)^{1/2} = f_0(r)^{1/2}\bigl(1 - \frac{G_N\delta M}{r f_0} - \frac{1}{2}\frac{G_N^2(\delta M)^2}{r^2 f_0^2} + O(\delta M^3)\bigr)$ yields:

1. **Mean-geometry Tolman product** $\mathcal{T}_{\bar{g}}(r) \equiv \langle T_{\mathrm{loc}}(r;M)\rangle\sqrt{-\bar{g}_{00}(r)}$:
   $$\frac{\mathcal{T}_{\bar{g}}(r)}{T_c(\bar{M})} - 1 = \left[\frac{T_c''(\bar{M})}{2 T_c(\bar{M})} + \frac{T_c'(\bar{M})}{T_c(\bar{M})}\frac{G_N}{r f_0(r)} + \frac{3}{2}\frac{G_N^2}{r^2 f_0(r)^2}\right]\sigma_M^2 + O(\sigma_M^3).$$
2. **Mean-lapse Tolman product** $\mathcal{T}_{\langle N\rangle}(r) \equiv \langle T_{\mathrm{loc}}(r;M)\rangle\langle\sqrt{f(r;M)}\rangle$: Since $\langle T_{\mathrm{loc}}\sqrt{f}\rangle = \langle T_c(M)\rangle$, we have the exact non-perturbative covariance identity
   $$\mathcal{T}_{\langle N\rangle}(r) - \langle T_c(M)\rangle = -\mathrm{Cov}\bigl(T_{\mathrm{loc}}(r;M),\,\sqrt{f(r;M)}\bigr) = T_c(\bar{M})\left[\frac{T_c'(\bar{M})}{T_c(\bar{M})}\frac{G_N}{r f_0(r)} + \frac{G_N^2}{r^2 f_0(r)^2}\right]\sigma_M^2 + O(\sigma_M^3).$$
   At $\bar{M}=0$, $T_c'(0)/T_c(0) = -2G_N/\ell$ and $T_c''(0)/(2T_c(0)) = -7G_N^2/(2\ell^2)$. Setting $u = r/\ell \in (0,1)$, the function $u(1-u^2)$ attains its unique maximum $\frac{2}{3\sqrt{3}}$ at $u_* = 1/\sqrt{3}$. Hence for every $u\in(0,1)$:
   - $\frac{\mathcal{T}_{\bar{g}}(r) - \langle T_c\rangle}{T_0} = \frac{3 - 4u(1-u^2)}{2 u^2(1-u^2)^2}\left(\frac{G_N\sigma_M}{\ell}\right)^2 + O(\sigma_M^3) > 0$, with minimum coefficient $C_{r,\min} = \frac{81}{8} - 3\sqrt{3} \approx 4.9288$ at $u_* = 1/\sqrt{3}$;
   - Including the constant shift $-\frac{7}{2}$, $\frac{\mathcal{T}_{\bar{g}}(r)}{T_0} - 1$ has minimum coefficient $C_{\mathrm{tot},\min} = \frac{53}{8} - 3\sqrt{3} \approx 1.4288 > 0$, so $\mathcal{T}_{\bar{g}}(r) > T_0$ **everywhere** in the static patch;
   - $\frac{\mathcal{T}_{\langle N\rangle}(r) - \langle T_c\rangle}{T_0} = \frac{1 - 2u(1-u^2)}{u^2(1-u^2)^2}\left(\frac{G_N\sigma_M}{\ell}\right)^2 + O(\sigma_M^3) > 0$ everywhere (since $2u(1-u^2) \le \frac{4}{3\sqrt{3}} < 1$).

3. **Operational Unruh–DeWitt thermometer:** For a local detector at areal radius $r$ with proper energy gap $\Omega_{\mathrm{loc}} > 0$ coupled to a 4D conformal scalar field, the sector-$M$ response functions are $\mathcal{F}_{r,M}(+\Omega_{\mathrm{loc}}) = \frac{\Omega_{\mathrm{loc}}}{2\pi}(e^{\beta_{\mathrm{loc}}\Omega_{\mathrm{loc}}}-1)^{-1}$ and $\mathcal{F}_{r,M}(-\Omega_{\mathrm{loc}}) = \frac{\Omega_{\mathrm{loc}}}{2\pi}(1-e^{-\beta_{\mathrm{loc}}\Omega_{\mathrm{loc}}})^{-1}$. Averaging over $M$ yields the operational detailed-balance inverse temperature $\beta_{\mathrm{op}}(r;\Omega_{\mathrm{loc}}) \equiv -\Omega_{\mathrm{loc}}^{-1}\ln[\langle\mathcal{F}_{r,M}(+\Omega_{\mathrm{loc}})\rangle/\langle\mathcal{F}_{r,M}(-\Omega_{\mathrm{loc}})\rangle]$.
   - **Exact zero-frequency limit:** As $\Omega_{\mathrm{loc}}\to 0^+$, $(e^{b\Omega}-1)^{-1} = \frac{1}{b\Omega} - \frac{1}{2} + O(\Omega)$ and $(1-e^{-b\Omega})^{-1} = \frac{1}{b\Omega} + \frac{1}{2} + O(\Omega)$, giving the exact non-perturbative identity
     $$\beta_{\mathrm{op}}(r;0^+) = \lim_{\Omega\to 0^+}\frac{-1}{\Omega}\ln\frac{\langle 1/b\rangle - \frac{\Omega}{2}}{\langle 1/b\rangle + \frac{\Omega}{2}} = \frac{1}{\langle 1/b\rangle} = \frac{1}{\langle T_{\mathrm{loc}}(r;M)\rangle} \implies T_{\mathrm{op}}(r;0^+) = \langle T_{\mathrm{loc}}(r;M)\rangle.$$
   - **Finite-frequency non-Planckian distortion:** Writing $A_+(b) = e^{-b\Omega}A(b)$ and $A_-(b) = A(b) = (1-e^{-b\Omega})^{-1}$, expanding $\langle A_\pm(b)\rangle = A_\pm(\bar{b}) + \frac{1}{2}A_\pm''(\bar{b})\sigma_b^2 + O(\sigma_b^3)$ uses $\frac{A_+''}{A_+} - \frac{A_-''}{A_-} = \Omega^2 - 2\Omega\frac{A'}{A} = \Omega^2\coth(\frac{\bar{b}\Omega}{2})$ to obtain
     $$\beta_{\mathrm{op}}(r;\Omega_{\mathrm{loc}}) = \langle\beta_{\mathrm{loc}}(r;M)\rangle - \frac{\Omega_{\mathrm{loc}}}{2}\coth\!\left(\frac{\bar{\beta}_{\mathrm{loc}}\Omega_{\mathrm{loc}}}{2}\right)\mathrm{Var}_M\bigl(\beta_{\mathrm{loc}}(r;M)\bigr) + O(\sigma_M^3).$$
     Subtracting $\beta_{\mathrm{op}}(r;0^+) = \langle\beta_{\mathrm{loc}}\rangle - \bar{\beta}_{\mathrm{loc}}^{-1}\mathrm{Var}_M(\beta_{\mathrm{loc}}) + O(\sigma_M^3)$ yields
     $$\beta_{\mathrm{op}}(r;\Omega_{\mathrm{loc}}) - \beta_{\mathrm{op}}(r;0^+) = -\left[\frac{\Omega_{\mathrm{loc}}}{2}\coth\!\left(\frac{\bar{\beta}_{\mathrm{loc}}\Omega_{\mathrm{loc}}}{2}\right) - \frac{1}{\bar{\beta}_{\mathrm{loc}}}\right]\mathrm{Var}_M\bigl(\beta_{\mathrm{loc}}(r;M)\bigr) + O(\sigma_M^3) < 0,$$
     showing that metric fluctuations systematically increase the apparent detector temperature with probe frequency.

#### 4.3 Semiclassical Tolman Window and Quantum-Gravitational Floor

At areal radius $r\in(0,\ell)$ with $\bar{M}\ll M_{\mathrm{Nariai}}$, the modular non-locality deviation (Theorem 3, Cramér–Rao lower bound for $\omega\sim\beta_0^{-1}$) is $\varepsilon_{\mathrm{mod}}(\sigma_E) \ge \frac{1}{2(\beta_0\sigma_E)^2} = \frac{\hbar^2}{8\pi^2\ell^2\sigma_E^2}$, while the leading spatially varying metric-backreaction violation of Tolman's law (Theorem 4) is $\varepsilon_{\mathrm{back}}(\sigma_E) \simeq \frac{3}{2}\left(\frac{G_N\sigma_E}{r f_0(r)}\right)^2$. Both deviations are simultaneously $\ll 1$ if and only if
$$\frac{\hbar}{2\pi\ell} \;\ll\; \sigma_E \;\ll\; \frac{r\,f_0(r)}{G_N}.$$
Minimizing the combined leading deviation $\varepsilon_{\mathrm{tot}}(\sigma_E) = \frac{1}{2(\beta_0\sigma_E)^2} + \frac{3}{2}\left(\frac{G_N\sigma_E}{r f_0(r)}\right)^2$ over $\sigma_E > 0$ gives the optimal clock energy spread and irreducible Tolman-law floor
$$\sigma_{E,\mathrm{opt}}(r) = \left(\frac{r^2 f_0(r)^2}{3\,\beta_0^2 G_N^2}\right)^{1/4}, \qquad \varepsilon_{\mathrm{Tolman,min}}(r) = \frac{\sqrt{3}\,G_N}{\beta_0\, r f_0(r)} = \frac{\sqrt{3}}{2}\frac{\ell}{r f_0(r)}\,\frac{1}{S_{\mathrm{dS}}},$$
where $S_{\mathrm{dS}} = \frac{\pi\ell^2}{G_N\hbar}$ is the Gibbons–Hawking de Sitter entropy. At the optimal radius $r_* = \ell/\sqrt{3}$ ($u_*(1-u_*^2) = \frac{2}{3\sqrt{3}}$), this attains its global minimum $\varepsilon_{\mathrm{Tolman,min}}(r_*) = \frac{9}{4} S_{\mathrm{dS}}^{-1}$.

## Verification

All four theorems are verified independently in `verify.py` (Python 3 using only standard library, `numpy`, and `scipy`; runs in `< 10 s` with zero warnings under `python3 -W error verify.py`):

- **Suite 1 (Theorem 1):** Numerical verification of off-shell cotangent divergence (`1911.06224`), exact $(-,+,+,+,+,+)$ eigenvalue signature of the 4D ADM DeWitt supermetric across 20 random 3-metrics, spectral Fourier computation of the exact second variation of $-\int_{T^3}\sqrt{q}R^{(3)}d^3x$ for both TT graviton modes (matching $+\frac{1}{4}\int(\partial_k\gamma^{\mathrm{TT}})^2$ to $1.25\times 10^{-9}$) and conformal modes (matching $-8\int|\nabla\delta\phi|^2$ to $3.72\times 10^{-13}$), and nonlinear ODE integration of the 4D Einstein–Friedmann equations on $\mathbb{R}\times S^3$ verifying the exact Eddington growth rates $\lambda = 1/a_0$ (dust) and $\lambda = \sqrt{2}/a_0$ (radiation) to $<4\times 10^{-6}$.
- **Suite 2 (Theorem 2):** Concrete matrix realization of the compressed Type $\mathrm{II}_1$ crossed-product algebra (thermofield-double KMS sector $\times$ discretized clock on $[0, Q_{\max}]$), verifying trace cyclicity ($1.20\times 10^{-15}$), exact density operator $\rho_{\Psi,f}$ ($<10^{-13}$), exact operator modular flow $\sigma_s^{\rho_\gamma} = \tilde{\alpha}_{-(\beta_0-\gamma)s}$ across normal ($0<\gamma<\beta_0$), frozen ($\gamma=\beta_0$), and reversed ($\gamma>\beta_0$) regimes ($8.88\times 10^{-16}$ to $3.44\times 10^{-14}$), exact operational detailed-balance ratios ($<3\times 10^{-16}$), finite-band cooling below $T_0$ ($2.62\times 10^{-16}$), continuum entropy $S_{\mathrm{vN}}(\bar{q}) = 1-\beta_0\bar{q}+\ln(\beta_0\bar{q})$, and noncommutative Umegaki relative entropy / constrained max-entropy uniqueness across 15 random entangled non-commuting states ($|\Delta S - S(\rho\|\rho_*)| = 6.66\times 10^{-16}$, $\min(S_* - S) = 9.92\times 10^{-2} > 0$).
- **Suite 3 (Theorem 3):** Exact Type $\mathrm{II}_1$ KMS identity ($8.88\times 10^{-16}$) and dispersive Gaussian modular correlator ($9.69\times 10^{-10}$, $|K| = 0.962893 < 1$) on the matrix realization; numerical quadrature verification of $K_{\mathrm{Gauss}}(s,\omega)$ ($<10^{-11}$), the Type $\mathrm{II}_1$ Gamma/Tricomi $U$ kernel along the KMS strip ($1.44\times 10^{-15}$), universal Fisher asymptotics ($5.02\times 10^{-4}$), boundary-kink modular shift $\delta\beta_{\mathrm{eff}} = -P(0^+)$ ($8.56\times 10^{-6}$), and the double bound $\sigma_E^{-2} \le I_F[P] \le 4(\Delta t_{\mathrm{clock}})^2$ across four wavefunction families.
- **Suite 4 (Theorem 4):** Machine-precision 4D Schwarzschild–de Sitter horizon root-finding verifying the $O(\mu^4)$ series and exact First Law $dS_c/dM = -\beta_c(M)$ ($2.91\times 10^{-10}$), Gauss–Hermite quadrature verification of $\mathcal{T}_{\bar{g}}(r)$, $\mathcal{T}_{\langle N\rangle}(r)$, exact covariance identity ($1.83\times 10^{-17}$), exact zero-frequency operational thermometer reconciliation $T_{\mathrm{op}}(r;0^+) = \langle T_{\mathrm{loc}}\rangle$ ($4.15\times 10^{-11}$), finite-frequency non-Planckian distortion ($3.39\times 10^{-4}$), spatial profile minimum at $u_* = 1/\sqrt{3}$ ($C_{r,\min}=4.9288$, $C_{\mathrm{tot},\min}=1.4288$), and the semiclassical Tolman window optimal floor $\varepsilon_{\mathrm{min}} = \frac{9}{4}S_{\mathrm{dS}}^{-1}$.

Verbatim output of `python3 -W error verify.py`:

```text
========================================================================
SUITE 1: Classical & 4D ADM Compact-Manifold Obstructions (Theorem 1)
========================================================================
[PASS] 1a: Off-shell cotangent fiber integral diverges monotonically for all b in R
[PASS] 1b-i: 4D ADM DeWitt supermetric G_{ijkl} has exact signature (-,+,+,+,+,+) across 20 random 3-metrics
[PASS] 1b-ii: T^3 2nd variation: TT = +248.050214 (rel_err=1.25e-09), Conformal = -3968.803415 (rel_err=3.72e-13)
[PASS] 1b-iii: ESU (dust, w=0.000) growth rate lam=1.000000, delta(3.0) rel_err=5.94e-07
[PASS] 1b-iii: ESU (radiation, w=0.333) growth rate lam=1.414214, delta(3.0) rel_err=3.38e-06

========================================================================
SUITE 2: Type II_1 / II_inf Equilibrium Classification (Theorem 2)
========================================================================
[PASS] 2a: Type II_1 trace cyclicity |Tr(A1 B1) - Tr(B1 A1)| = 1.20e-15
[PASS] 2b (normal (0 < gamma < beta0)): beta_eff=+0.75, flow_err=3.44e-14, detailed_balance_err=0.00e+00
[PASS] 2b (FREEZE (gamma = beta0)): beta_eff=+0.00, flow_err=8.88e-16, detailed_balance_err=2.22e-16
[PASS] 2b (REVERSAL (gamma > beta0)): beta_eff=-0.70, flow_err=2.90e-14, detailed_balance_err=2.21e-16
[PASS] 2b-extra: Non-exponential Gaussian clock KMS_err=8.88e-16, dispersive correlator err=9.69e-10, |K|=0.962893 < 1
[PASS] 2c: Finite-band clock [0, E_max] cools below T_0 (beta_eff=1.55 > beta0=1.20), rel_err=2.62e-16
[PASS] 2d-i: Continuum Type II_1 entropy S_vN(qbar) = 1 - beta0*qbar + ln(beta0*qbar) <= 0 verified
[PASS] 2d-ii: Noncommutative Type II_1 max-entropy across 15 entangled states: min(S_*-S)=9.9222e-02 > 0, |Delta S - S(rho||rho_*)|=6.66e-16

========================================================================
SUITE 3: Modular Kernel, Non-Locality & Fisher-Cramer-Rao Bounds (Theorem 3)
========================================================================
[PASS] 3a: Exact Gaussian modular kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i)) verified to <1e-11
[PASS] 3b: Type II_1 Gamma/Tricomi U modular kernel along KMS strip s=-i*tau (max_err=1.44e-15)
[PASS] 3c-i: Universal Fisher asymptotics 1 - (I_F/2) w^2 s(s+i) (Gamma alpha=8, rel_err=5.02e-04)
[PASS] 3c-ii: Boundary-kink modular-speed shift delta_beta = -P(0^+) (half-Gaussian, rel_err=8.56e-06)
  Min-uncertainty Gaussian    : 1/sig_E^2=0.444444 <= I_F=0.444444 <= 4(Dt)^2=0.444444
  Chirped Gaussian            : 1/sig_E^2=0.444444 <= I_F=0.444444 <= 4(Dt)^2=3.684444
  Real Gamma (alpha=6)        : 1/sig_E^2=0.106667 <= I_F=0.160000 <= 4(Dt)^2=0.160000
  Bimodal chirped state       : 1/sig_E^2=0.222923 <= I_F=0.937215 <= 4(Dt)^2=2.552122
[PASS] 3d: Double-sided universal Fisher-Cramer-Rao bound verified across all 4 clock families

========================================================================
SUITE 4: 4D Schwarzschild-de Sitter Backreaction & Tolman Window (Theorem 4)
========================================================================
[PASS] 4a: 4D SdS series expansions & exact First Law dS_c/dM = -beta_c(M) (max_rel_err=2.91e-10)
[PASS] 4b-i: SdS Tolman deviations: T_gbar rel_err=4.05e-04, T_<N> rel_err=4.97e-04, cov_err=1.83e-17
[PASS] 4b-ii: Operational UDW thermometer: T_op(0^+)=<T_loc> err=4.15e-11, finite-Om shift err=3.39e-04
[PASS] 4c: Spatial Tolman violation strictly positive on (0, ell), min at u=0.5770 (1/sqrt(3)=0.5774), C_r,min=4.9288, C_tot,min=1.4288
[PASS] 4d: Semiclassical Tolman window at r=ell/sqrt(3), S_dS=1e+08: sigE_opt=1061.033, eps_min=2.2500e-08 == (9/4)/S_dS

========================================================================
ALL 4 VERIFICATION SUITES PASSED IN 6.86 s
========================================================================
```

## Sources

1. A. Connes and C. Rovelli, *Von Neumann algebra automorphisms and time-thermodynamics relation in general covariant quantum theories*, Class. Quant. Grav. **11** (1994) 2899–2918, `arXiv:gr-qc/9406019`, https://arxiv.org/abs/gr-qc/9406019
2. C. Rovelli and M. Smerlak, *Thermal time and the Tolman-Ehrenfest effect: temperature as the "speed of time"*, Class. Quant. Grav. **28** (2011) 075007, `arXiv:1005.2985`, https://arxiv.org/abs/1005.2985
3. C. Rovelli, *General relativistic statistical mechanics*, Phys. Rev. D **87** (2013) 084055, `arXiv:1209.0065`, https://arxiv.org/abs/1209.0065
4. H. M. Haggard and C. Rovelli, *Death and resurrection of the zeroth principle of thermodynamics*, Phys. Rev. D **87** (2013) 084001, `arXiv:1302.0724`, https://arxiv.org/abs/1302.0724
5. G. Chirco, H. M. Haggard, and C. Rovelli, *Coupling and thermal equilibrium in general-covariant systems*, Phys. Rev. D **88** (2013) 084027, `arXiv:1309.0777`, https://arxiv.org/abs/1309.0777
6. G. Chirco, T. Josset, and C. Rovelli, *Statistical mechanics of reparametrization-invariant systems. It takes three to tango*, Class. Quant. Grav. **33** (2016) 045005, `arXiv:1503.08725`, https://arxiv.org/abs/1503.08725
7. G. Chirco and T. Josset, *Statistical mechanics of covariant systems with multi-fingered time*, Class. Quant. Grav. **34** (2017) 035011, `arXiv:1606.04444`, https://arxiv.org/abs/1606.04444
8. I. Kotecha and D. Oriti, *Statistical Equilibrium in Quantum Gravity: Gibbs states in Group Field Theory*, New J. Phys. **20** (2018) 073009, `arXiv:1801.09964`, https://arxiv.org/abs/1801.09964
9. G. Chirco, M. Laudato, and F. M. Mele, *Covariant Momentum Map Thermodynamics for Parametrized Field Theories*, `arXiv:1911.06224`, https://arxiv.org/abs/1911.06224
10. I. Kotecha, *On Generalised Statistical Equilibrium and Discrete Quantum Gravity*, `arXiv:2010.15445`, https://arxiv.org/abs/2010.15445
11. E. Witten, *Gravity and the Crossed Product*, JHEP **10** (2022) 008, `arXiv:2112.12828`, https://arxiv.org/abs/2112.12828
12. V. Chandrasekaran, R. Longo, G. Penington, and E. Witten, *An Algebra of Observables for de Sitter Space*, JHEP **02** (2023) 082, `arXiv:2206.10780`, https://arxiv.org/abs/2206.10780
13. K. Jensen, J. Sorce, and A. J. Speranza, *Generalized entropy for general subregions in quantum gravity*, JHEP **12** (2023) 020, `arXiv:2306.01837`, https://arxiv.org/abs/2306.01837
14. J. Kudler-Flam, S. Leutheusser, and G. Satishchandran, *Generalized Black Hole Entropy is von Neumann Entropy*, `arXiv:2309.15897`, https://arxiv.org/abs/2309.15897
15. C. J. Fewster, D. W. Janssen, L. D. Loveridge, K. Rejzner, and J. Waldron, *Quantum reference frames, measurement schemes and the type of local algebras in quantum field theory*, `arXiv:2403.11973`, https://arxiv.org/abs/2403.11973
16. J. De Vuyst, S. Eccles, P. A. Höhn, and J. Kirklin, *Gravitational entropy is observer-dependent*, `arXiv:2405.00114`, https://arxiv.org/abs/2405.00114
17. T. Faulkner and A. J. Speranza, *Gravitational algebras and the generalized second law*, `arXiv:2405.00847`, https://arxiv.org/abs/2405.00847
18. F. Vidotto, *Thermodynamics without Time*, `arXiv:2409.19098`, https://arxiv.org/abs/2409.19098
19. J. De Vuyst, S. Eccles, P. A. Höhn, and J. Kirklin, *Linearization (in)stabilities and crossed products*, `arXiv:2411.19931`, https://arxiv.org/abs/2411.19931
20. A. J. Speranza, *An intrinsic cosmological observer*, `arXiv:2504.07630`, https://arxiv.org/abs/2504.07630
21. P. Braccia, M. Chernodub, and A. Palermo, *Exploring the anomalous Tolman-Ehrenfest law in 1+1 dimensional spin system*, `arXiv:2612.13507`, https://arxiv.org/abs/2612.13507

## Comparison with known results

There are **0 earlier Physics Commons submissions** for PC-000043.

Our results bridge two previously disconnected bodies of literature—covariant thermal-time statistical mechanics (`gr-qc/9406019`, `1005.2985`, `1209.0065`, `1503.08725`, `1606.04444`, `1911.06224`, `2409.19098`) and perturbative quantum-gravity crossed-product von Neumann algebras (`2112.12828`, `2206.10780`, `2306.01837`, `2309.15897`, `2403.11973`, `2405.00114`, `2405.00847`, `2411.19931`, `2504.07630`)—advancing beyond each published work in four concrete respects:

1. **Beyond Connes–Rovelli (`gr-qc/9406019`), Rovelli–Smerlak (`1005.2985`), and Rovelli (`1209.0065`):**
   - `gr-qc/9406019` left open what physical principle singles out equilibrium states among arbitrary faithful states on a diffeomorphism-invariant observable algebra, and `1209.0065` disregarded field-theoretic measure/Type $\mathrm{III}_1$ obstructions (claiming in Footnote 11 that compactness of $\Sigma$ eliminates AQFT thermal-state difficulties) and assumed a stationary mean geometry with geometric thermal time.
   - Theorem 1 proves why compactness of $\Sigma$ does not eliminate UV/Type $\mathrm{III}_1$ or ADM conformal-mode/Taub-charge obstructions on horizonless manifolds. Theorem 2 supplies an exact four-way equilibrium selection principle on the gravitational Type $\mathrm{II}_1$ factor (constrained maximum entropy $\iff$ KMS wrt $\tilde{\alpha}_t$ $\iff$ geometric modular flow $\iff$ canonical Gibbs operator), resolving the paradox left open in `gr-qc/9406019` Sec. 5 that unconstrained maximum entropy yields a tracial state with frozen thermal time ($\sigma_s^{\max}=\mathrm{id}$). Theorem 3 gives exact necessary and sufficient conditions for modular flow to be geometric rather than non-local.

2. **Correction and extension of Chirco–Laudato–Mele (`1911.06224`) and Vidotto (`2409.19098`):**
   - `1911.06224` worked only on fixed-background parametrized field theories and assumed a non-empty convergence domain $\Omega\subset\mathbb{R}$ for its off-shell momentum-map partition function. Theorem 1(a) proves that $\Omega=\emptyset$ identically due to linearity in unbounded embedding momenta $P_\mu$.
   - `2409.19098` explicitly restated covariant equilibrium for a fluctuating gravitational field—and especially its quantum extension—as completely open (pp. 4, 13), relying on finite-dimensional classical tripartite splits (`1503.08725`, `1606.04444`). Our Theorems 2–4 provide a full continuum quantum-field-theoretic realization in 4D perturbative Einstein–matter gravity (where the static patch, its complement across the bifurcate horizon, and the gravitating clock QRF realize a rigorous quantum field-theoretic tripartite split).

3. **Beyond the gravitational crossed-product & QRF literature (`2112.12828`, `2206.10780`, `2306.01837`, `2309.15897`, `2403.11973`, `2405.00114`, `2405.00847`, `2411.19931`, `2504.07630`):**
   - These works constructed Type $\mathrm{II}_1$/$\mathrm{II}_\infty$ algebras, generalized entropies, QRF finiteness criteria, and linearization-stability justifications (`2411.19931`), but did not analyze the Connes–Rovelli modular automorphism group $\sigma_s^{\Psi,f}$ on dressed local observables, the classification of KMS equilibrium states wrt $\tilde{\alpha}_t$, or Tolman's redshift law under metric fluctuations.
   - Theorem 2 generalizes Fewster et al.'s Type $\mathrm{II}_1$ finiteness criterion (`2403.11973`, Thm. 5.9, corresponding to $\beta_{\mathrm{eff}}=0$) to arbitrary $\beta_{\mathrm{eff}}$-KMS states ($\int e^{-(\beta_0-\beta_{\mathrm{eff}})E} m_{U_R}(E)\,dE < \infty$), proves non-existence of normal KMS states on Type $\mathrm{II}_\infty$ $\widehat{\mathcal{A}}_\infty$, derives the exact temperature threshold $\beta_{\mathrm{eff}} < \beta_0$ and thermal-time freezing/reversal on $\widehat{\mathcal{A}}_1$, and proves three-way equality of Clausius, modular, and operational Unruh–DeWitt temperatures.
   - Theorem 3 computes the exact modular kernel $K_P^{(1)}(s,\omega)$ (including exact Gaussian and Gamma/Tricomi $U$ formulas) and proves the universal Fisher–Cramér–Rao double bound $\sigma_E^{-2}\le I_F[P]\le 4(\Delta t_{\mathrm{clock}})^2$, rigorously quantifying the CLPW (`2206.10780`) semiclassical clock regime $\epsilon \ll \beta_{\mathrm{dS}}$ and the antisemiclassical breakdown of `2405.00114`.

4. **Beyond curved-spacetime Tolman-law anomaly studies (`2612.13507`):**
   - Recent studies such as `2612.13507` analyze conformal/trace-anomaly deviations from Tolman–Ehrenfest thermodynamics on *fixed* static curved metrics. Theorem 4 derives the genuinely gravitational $O(G_N^2\sigma_M^2)$ spatially varying violation of Tolman's law and frequency-dependent non-Planckian Unruh–DeWitt distortion caused by *fluctuating 4D Einstein geometry* (Schwarzschild–de Sitter backreaction), and combines Theorems 3 and 4 to identify the two-sided semiclassical Tolman window $\frac{\hbar}{2\pi\ell}\ll\sigma_E\ll\frac{r f_0(r)}{G_N}$ and its irreducible $\frac{9}{4}S_{\mathrm{dS}}^{-1}$ quantum-gravitational floor.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-025 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
