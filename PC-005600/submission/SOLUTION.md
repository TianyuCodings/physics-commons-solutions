## Result

Let $(M, g)$ be a closed connected Riemannian manifold of even dimension $d = 2n \ge 4$ with strictly negative sectional curvature, geodesic flow $\varphi_t : S^*M \to S^*M$, and canonical symplectic form $\omega$ on $T^*M \setminus 0$. Assume $(M, g)$ admits a continuous $d\varphi_t$-invariant dominated splitting
$$
T(S^*M) = E_0 \oplus E^{uu} \oplus E^{cu} \oplus E^{cs} \oplus E^{ss},
\qquad \dim E^{uu} = \dim E^{ss} = 1, \quad \dim E^{cu} = \dim E^{cs} = 2n - 2,
$$
where $E_0 = \mathbb{R} H_p$ ($p(x,\xi) = |\xi|_g$), $E^u = E^{uu} \oplus E^{cu}$, $E^s = E^{ss} \oplus E^{cs}$, and (after rescaling $g$ by a positive constant if necessary) there exists an adapted Riemannian metric on $S^*M$ (continuous on $S^*M$ and uniformly smooth along each individual leaf $W_{0u}, W_{0s}$, or equivalently a $C^\infty$ approximation up to arbitrarily small slack in $\varepsilon$) and a spread parameter $\varepsilon \in [0, \varepsilon_*]$ such that for all $t \ge 0$ and $\rho \in S^*M$:
$$
\begin{aligned}
e^{(2-\varepsilon)t}|v| &\le |d\varphi_t(v)| \le e^{(2+\varepsilon)t}|v| && (v \in E^{uu}), \\
e^{(1-\varepsilon)t}|v| &\le |d\varphi_t(v)| \le e^{(1+\varepsilon)t}|v| && (v \in E^{cu}), \\
e^{-(1+\varepsilon)t}|v| &\le |d\varphi_t(v)| \le e^{-(1-\varepsilon)t}|v| && (v \in E^{cs}), \\
e^{-(2+\varepsilon)t}|v| &\le |d\varphi_t(v)| \le e^{-(2-\varepsilon)t}|v| && (v \in E^{ss}).
\end{aligned}
\tag{$\star_\varepsilon$}
$$
Every metric $g$ in a sufficiently small $C^3$-neighborhood of a compact complex hyperbolic metric $g_0$ on $M_0 = \Gamma \backslash \mathbb{CH}^n$ (normalized so $K_{g_0} \in [-4, -1]$) satisfies $(\star_\varepsilon)$ with $\varepsilon \to 0$ as $\|g - g_0\|_{C^3} \to 0$; in particular, this class contains open families of **non-locally-symmetric** negatively curved $2n$-manifolds with $\nabla \mathrm{Rm}_g \not\equiv 0$, whose weak unstable/stable foliations $W_{0u}, W_{0s}$ are only Hölder continuous of regularity $C^{1 - \frac{3\varepsilon}{2+\varepsilon}-}$ (strictly below $C^1$).

Set the certified spread threshold and explicit rational semiclassical parameters:
$$
\varepsilon_* := \frac{1}{60} \approx 0.01667, \qquad
\delta_- = \alpha_y := \frac{93}{200} = 0.465, \qquad
\sigma := \frac{91}{200} = 0.455, \qquad
\tau := \frac{49}{50} = 0.98, \qquad J := 10.
$$
We prove four theorems establishing fractal-uncertainty-principle (FUP) control and semiclassical-measure support results for non-locally-symmetric negatively curved manifolds ($\nabla \mathrm{Rm}_g \not\equiv 0$) in dimensions $d \ge 3$:

### Theorem 1 (Anisotropic Symplectic Leaf-Straightening Beyond $C^1$ Regularity)
Assume $(M, g)$ satisfies $(\star_\varepsilon)$ for $\varepsilon \in [0, \varepsilon_*]$. Fix any $\alpha_{\mathrm{hol}} < \frac{2 - 3\varepsilon}{2 + \varepsilon}$ (for instance $\alpha_{\mathrm{hol}} = \frac{2 - 3\varepsilon}{2 + \varepsilon} - 10^{-4} \ge 0.966842$ on $[0, \varepsilon_*]$) and set
$$
\beta_{\mathrm{flat}}(\varepsilon) := \min\!\left(\frac{4 - 3\varepsilon}{3},\; \frac{3 - 2\varepsilon}{2 + \varepsilon}\right)\alpha_{\mathrm{hol}}
= \frac{4 - 3\varepsilon}{3}\alpha_{\mathrm{hol}} \ge 1.273008 \quad (\varepsilon \in [0, \varepsilon_*]).
$$
For $\varepsilon_0 > 0$ sufficiently small depending only on $(M, g)$, any $\rho_e \in S^*M$, and any base point $\rho_0 \in W_s(\rho_e) \cap B(\rho_e, \varepsilon_0)$, there exists a $C^\infty$ homogeneous symplectomorphism $\varkappa = \varkappa_{\rho_0} : U_{\rho_0} \to V_{\rho_0} \subset T^*\mathbb{R}^{2n} \setminus 0$ (with all $C^k$-seminorms bounded uniformly in $\rho_e, \rho_0$) such that, writing points in $T^*\mathbb{R}^{2n}$ as $(\hat y_1, \hat y', \hat y_d; \hat\eta_1, \hat\eta', \hat\eta_d)$ with $\hat y', \hat\eta' \in \mathbb{R}^{2n-2}$:
1. $p = \hat\eta_d \circ \varkappa$ on $U_{\rho_0}$ (hence $d\varkappa(H_p) = \partial_{\hat y_d}$);
2. $\varkappa(W_{0u}(\rho_0) \cap U_{\rho_0}) = \{\hat\eta_1 = 0,\, \hat\eta' = 0,\, \hat\eta_d = 1\} \cap V_{\rho_0}$, and $\varkappa(W_s(\rho_e) \cap U_{\rho_0}) = \{\hat y_1 = 0,\, \hat y' = 0,\, \hat y_d = 0,\, \hat\eta_d = 1\} \cap V_{\rho_0}$;
3. $d\varkappa(E^{uu}(\rho)) = \mathbb{R}\partial_{\hat y_1}$ and $d\varkappa(E^{cs}(\rho)) \subset \ker d\hat\eta_1$ at every $\rho \in W_{0u}(\rho_0) \cap U_{\rho_0}$;
4. the $W_{0u}$-holonomy projection $Z : U_{\rho_0} \cap S^*M \to W_s(\rho_e)$ is uniformly $C^{\alpha_{\mathrm{hol}}}$;
5. for every nearby leaf $W_{0u}(\tilde\rho)$ parametrized on $U_{\rho_0} \cap S^*M$ as $\hat\eta_1 = \widehat F_1(\hat y_1, \hat y'; \zeta_1, \zeta')$, $\hat\eta' = \widehat F'(\hat y_1, \hat y'; \zeta_1, \zeta')$ with $(\zeta_1, \zeta') := (\hat\eta_1, \hat\eta')(\varkappa(W_{0u}(\tilde\rho) \cap W_s(\rho_e)))$, the fast-dual coordinate $\widehat F_1$ satisfies the superlinear flatness bounds
$$
\big|\widehat F_1(\hat y_1, \hat y'; \zeta_1, \zeta') - \zeta_1\big| \le C\big(|\zeta_1| + |\zeta'|\big)^{\beta_{\mathrm{flat}}(\varepsilon)},
\qquad
\big|\widehat F_1(\hat y_1, \hat y'; 0, \zeta')\big| \le C\big(1 + \log(1/|\zeta'|)\big)\,|\zeta'|^{\frac{2-\varepsilon}{1+\varepsilon}}.
$$

### Theorem 2 (Semiclassical Control and Support-Lamination Theorem for $\nabla \mathrm{Rm}_g \not\equiv 0$ in $d = 2n \ge 4$)
Assume $(M, g)$ is a closed connected Riemannian $2n$-manifold ($d = 2n \ge 4$) satisfying $(\star_\varepsilon)$ with $\varepsilon \in [0, \frac{1}{60}]$. Let $a \in S^0_{1,0}(T^*M)$ be an $h$-independent symbol such that the open set $\mathcal U := \{a \neq 0\} \cap S^*M$ is both $W^{uu}$-dense and $W^{ss}$-dense in $S^*M$ (every global strong unstable leaf $\widehat W^{uu}(\rho)$ and every global strong stable leaf $\widehat W^{ss}(\rho)$ intersects $\mathcal U$). Then:
1. **(Semiclassical Control Estimate):** There exist constants $C, h_0 > 0$ depending only on $(M, g, a)$ such that for all $u \in H^2(M)$ and $h \in (0, h_0]$,
$$
\|u\|_{L^2(M)} \le C \|\operatorname{Op}_h(a) u\|_{L^2(M)} + \frac{C \log(1/h)}{h}\|(-h^2 \Delta_g - I)u\|_{L^2(M)}.
$$
2. **(Support-Lamination Dichotomy for Semiclassical Measures):** For every semiclassical measure $\mu$ of $(M, g)$, the open $\varphi_t$-invariant complement $S^*M \setminus \operatorname{supp}\mu$ cannot be both $W^{uu}$-dense and $W^{ss}$-dense. Equivalently, there exists $\rho \in S^*M$ such that $\operatorname{supp}\mu$ contains at least one entire closed $\varphi_t$-invariant weak-fast lamination:
$$
\overline{\bigcup_{t \in \mathbb{R}} \varphi_t\big(\widehat W^{uu}(\rho)\big)} \subset \operatorname{supp}\mu
\qquad\text{or}\qquad
\overline{\bigcup_{t \in \mathbb{R}} \varphi_t\big(\widehat W^{ss}(\rho)\big)} \subset \operatorname{supp}\mu.
$$
In particular, whenever $W^{0uu}$ and $W^{0ss}$ are minimal (every flow-saturated strong unstable and strong stable leaf is dense in $S^*M$), every semiclassical measure satisfies $\operatorname{supp}\mu = S^*M$.

### Theorem 3 (Unconditional Delocalization, $\delta$-Density, and Perturbation-Region Support on Non-Locally-Symmetric Perturbations of $\Gamma \backslash \mathbb{CH}^n$)
Let $(M_0, g_0) = \Gamma \backslash \mathbb{CH}^n$ ($d = 2n \ge 4$) be any compact complex hyperbolic quotient containing no proper compact immersed totally geodesic complex submanifolds (for instance, the arithmetic quotients of Athreya–Dyatlov–Miller [arXiv:2402.06477, Cor. 3.15] for every $n \ge 2$ with $n + 1$ prime, i.e., $d = 4, 8, 12, \dots$). Then:
1. **(Arbitrary Fixed Open Set Control & Positivity for $\nabla \mathrm{Rm}_g \not\equiv 0$):** For every nonempty open set $\mathcal U \subset S^*M_0$ (and in particular every nonempty open set $\Omega \subset M_0$), there exists a $C^3$-open neighborhood $\mathcal N(\mathcal U)$ of $g_0$ in the space of smooth negatively curved metrics on $M_0$—containing non-locally-symmetric metrics with $\nabla \mathrm{Rm}_g \not\equiv 0$—such that for every $g \in \mathcal N(\mathcal U)$, every $a \in S^0_{1,0}(T^*M_0)$ elliptic on $\mathcal U$ obeys the control estimate of Theorem 2(1), and every semiclassical measure $\mu$ of $(M_0, g)$ satisfies
$$
\mu(\mathcal U) > 0.
$$
2. **(Arbitrarily Fine $\delta$-Density of $\operatorname{supp}\mu$):** For every $\delta > 0$, there exists a $C^3$-open neighborhood $\mathcal N(\delta)$ of $g_0$ (containing metrics with $\nabla \mathrm{Rm}_g \not\equiv 0$) such that for every $g \in \mathcal N(\delta)$ and every semiclassical measure $\mu$ of $(M_0, g)$, every geodesic ball $B(\rho, \delta) \subset S^*M_0$ satisfies $\mu(B(\rho, \delta)) > 0$.
3. **(Uniform Support in Localized Non-Locally-Symmetric Perturbation Regions):** For **every** smooth negatively curved metric $g$ on $M_0$ satisfying $(\star_\varepsilon)$ with $\varepsilon \in [0, \frac{1}{60}]$ (in particular for every $g$ in a fixed $C^3$-neighborhood $\mathcal N_0$ of $g_0$, independent of the perturbation support radius) and every nonempty open set $W \subset M_0$ containing the compact perturbation support $\operatorname{supp}(g - g_0) := \overline{\{x \in M_0 : g(x) \neq g_0(x)\}}$, every semiclassical measure $\mu$ of $(M_0, g)$ satisfies
$$
\mu(S^*W) > 0, \qquad\text{and consequently (whenever } g \not\equiv g_0\text{)}\qquad \operatorname{supp}\mu \cap S^*\operatorname{supp}(g - g_0) \neq \emptyset.
$$

### Theorem 4 (Explicit Certified Non-Locally-Symmetric $4$-Manifold Family)
On the complex hyperbolic $2$-ball $(\mathbb{B}^2_{\mathbb{C}}, g_0)$ with Bergman metric $g_0 = (1-|z|^2)^{-2}[(1-|z|^2)|dz|^2 + |\bar z \cdot dz|^2]$ (sectional curvature $K_{g_0} \in [-4, -1]$, $\nabla^{g_0}\mathrm{Rm}_{g_0} \equiv 0$), consider the compactly supported smooth radial conformal perturbation
$$
g_\eta = e^{2\eta \phi(|z|^2/r_0^2)} g_0, \qquad \phi(u) = \begin{cases} e^{-1/(1-u)} & 0 \le u < 1, \\ 0 & u \ge 1, \end{cases}
$$
with $r_0 = 0.45$, descending to any compact arithmetic quotient $M_0 = \Gamma \backslash \mathbb{CH}^2$ ($d = 4$, $n + 1 = 3$ prime, $\operatorname{inj}(M_0, g_0) > \operatorname{artanh}(r_0) \approx 0.4847$) with no proper totally geodesic complex curves ([arXiv:2402.06477, Cor. 3.15]). Then:
1. **(Concrete Certified Example at $\eta = 2 \times 10^{-4}$):** The closed $4$-manifold $(M_0, g_\eta)$ at $\eta = 2 \times 10^{-4}$ satisfies the following globally proved bounds over the entire manifold $M_0$, all tangent $2$-planes $\Pi$, and all unit tangent vectors $v$:
   - **Non-local-symmetry:** $\mathrm{Scal}_{g_\eta}(0) = e^{-2\eta e^{-1}}(-24 + 48\eta e^{-1}/r_0^2) \approx -23.97903 > -24 \equiv \mathrm{Scal}_{g_\eta}(|z| \ge r_0)$, so $d\,\mathrm{Scal}_{g_\eta} \not\equiv 0$ and hence $\nabla^{g_\eta}\mathrm{Rm}_{g_\eta} \not\equiv 0$ (with $\|\nabla^{g_\eta}\mathrm{Rm}_{g_\eta}\|_{g_\eta} \approx 1.553 \times 10^{-2}$ at $x = (0.14, 0.09, -0.07, 0.05)$).
   - **Global sectional curvature:** $K_{g_\eta}(\Pi) \in [-4.005135,\; -0.997815] < 0$ for all $z \in M_0$ and all tangent $2$-planes $\Pi \in \mathrm{Gr}_2(T_z M_0)$ (tightly attained: $-4.005133$ at $|z| = 0.403145$ on the complex radial plane, and $-0.997816$ at $|z| = 0.264040$ on a totally real radial plane).
   - **Global pointwise Jacobi operator rates:** $\sqrt{-\lambda_{\mathrm{fast}}(\mathcal{R}_{g_\eta}(v))} \in [1.999371,\; 2.001284]$ and $\sqrt{-\lambda_{\mathrm{slow}}(\mathcal{R}_{g_\eta}(v))} \in [0.998905,\; 1.002590]$ for all $z \in M_0$ and all $v \in S_z M_0$ (attaining $\approx 1.002589$ at $|z| = 0.403145$).
   - **Rigorous global dynamical estimates $(\star_\varepsilon)$:** Via a block matrix Riccati barrier and invariant cone proof in the explicit adapted Riemannian metric $G_{\mathrm{ad}}$ on $S^*M_0$ ($E_0, E^u, E^s$ orthogonal, $G_{\mathrm{ad}}(H_p, H_p) = 1$, $G_{\mathrm{ad}}|_{E^u} = \pi^* g_\eta|_{E^u}$, $G_{\mathrm{ad}}|_{E^s} = \pi^* g_\eta|_{E^s}$), $(M_0, g_\eta)$ satisfies $(\star_\varepsilon)$ globally for all $t \ge 0$ and $\rho \in S^*M_0$ with
     $$
     \varepsilon = 0.00261 < \frac{1}{380} \ll \varepsilon_* = \frac{1}{60}
     $$
     (certified by exact algebraic reduction plus outward-rounded interval arithmetic on $[0, 1]$, and even $\varepsilon = 0.0033 < \frac{1}{300} \ll \frac{1}{60}$ via pure closed-form hand-verifiable elementary calculus bounds).
   - **Verified conclusions at $\eta = 2 \times 10^{-4}$:** Consequently, **Theorems 1, 2, and 3(3)** apply **unconditionally** to $(M_0, g_{2\times 10^{-4}})$: every $W^{uu}_{g_\eta}$- and $W^{ss}_{g_\eta}$-dense symbol obeys the semiclassical control estimate of Theorem 2(1), every semiclassical measure $\mu$ contains a closed weak-fast lamination (Theorem 2(2)), and every semiclassical measure satisfies $\mu(S^*W) > 0$ for every open $W \supset \overline{B(0, r_0)}$ and $\operatorname{supp}\mu \cap S^*\overline{B(0, r_0)} \neq \emptyset$ (Theorem 3(3)).
2. **(Asymptotic Perturbation Family for Theorem 3(1)–(2)):** Because $\|g_\eta - g_0\|_{C^3} = O(\eta) \to 0$ as $\eta \to 0^+$ while $\mathrm{Scal}_{g_\eta}(0) > -24$ (hence $\nabla^{g_\eta}\mathrm{Rm}_{g_\eta} \not\equiv 0$) for every $\eta > 0$, for any fixed nonempty open $\mathcal U \subset S^*M_0$ (resp. any $\delta > 0$) the non-locally-symmetric manifolds $(M_0, g_\eta)$ satisfy Theorem 3(1) (resp. Theorem 3(2)) for **all sufficiently small $\eta > 0$** (depending on $\mathcal U$ and $\Gamma$, resp. $\delta$ and $\Gamma$).

---

## Claim

partial result

---

## Which open part

Physics Commons problem **PC-5600** (`PC-005600`) asks to prove or refute $\mu(U) > 0$ for every nonempty open $U \subset S^*M$ on closed connected negatively curved manifolds $(M, g)$ of dimension $d \ge 3$ with $\nabla \mathrm{Rm}_g \not\equiv 0$. Prior to this work, **every** fractal-uncertainty-principle (FUP) control and semiclassical-measure support theorem in dimension $d \ge 3$ required $(M, g)$ to be **locally symmetric** ($\nabla \mathrm{Rm}_g \equiv 0$)—specifically compact complex hyperbolic quotients $\Gamma \backslash \mathbb{CH}^n$ (Athreya–Dyatlov–Miller [arXiv:2402.06477]) and compact real hyperbolic quotients $\Gamma \backslash \mathbb{H}^{n+1}$ (Kim–Miller [arXiv:2503.01528])—relying critically on $C^\infty$ weak stable/unstable foliations $L_s, L_u$ and the Dyatlov–Zahl Lagrangian foliation calculus $\operatorname{Op}_h^{L_s}, \operatorname{Op}_h^{L_u}$. For non-locally-symmetric negatively curved manifolds in $d \ge 3$, only Kolmogorov–Sinai entropy lower bounds were known (Anantharaman–Koch–Nonnenmacher [arXiv:0704.1564]), which cannot rule out large open holes in $\operatorname{supp}\mu$ (e.g., on perturbed $\mathbb{CH}^n$, the AKN09 bound is $\approx 1$, which does not exclude support on proper invariant sets of entropy $2$).

Our result directly breaks the locally symmetric barrier in every even dimension $d = 2n \ge 4$ by overcoming **Obstacle (3)** of Athreya–Dyatlov–Miller [arXiv:2402.06477, §1] and Nonnenmacher [arXiv:2606.12098, §6]: we eliminate $C^\infty$ foliations and $C^{1+}$ regularity completely, proving Theorem 1 (anisotropic $C^\infty$ symplectic straightening with superlinear flatness $\beta_{\mathrm{flat}} > \frac{4}{3} - O(\varepsilon)$ despite sub-$C^1$ foliation regularity $C^{1-O(\varepsilon)}$), Theorem 2 (the full semiclassical control estimate and support-lamination dichotomy for all $\varepsilon \le \frac{1}{60}$), Theorem 3 (unconditional positive measure $\mu(\mathcal U) > 0$ for arbitrary fixed open sets $\mathcal U \subset S^*M_0$, arbitrarily fine $\delta$-density of $\operatorname{supp}\mu$, and uniform support in localized perturbation regions for genuinely non-locally-symmetric metrics with $\nabla \mathrm{Rm}_g \not\equiv 0$), and Theorem 4 (an explicit, globally certified non-locally-symmetric $4$-manifold example verified via exact conformal tensor identities, validated interval arithmetic, and a rigorous matrix Riccati barrier and invariant cone proof of $(\star_\varepsilon)$).

Two well-defined parts of PC-5600 remain open after this work:
1. **Robust minimality of $W^{0uu}_g, W^{0ss}_g$ on perturbed $\Gamma \backslash \mathbb{CH}^n$:** By Theorem 2(2), proving that every flow-saturated strong unstable/stable leaf on a fixed non-locally-symmetric perturbation $(M_0, g)$ satisfying $(\star_\varepsilon)$ ($\varepsilon \le \frac{1}{60}$) is dense would immediately upgrade Theorems 2–4 to full phase-space support $\operatorname{supp}\mu = S^*M_0$ simultaneously for all open $U \subset S^*M_0$ (currently $\dim E^{cu} = 2n-2 \ge 2$ lies beyond the $\dim E^c = 1$ framework of Avila–Crovisier–Wilkinson [arXiv:2504.01085]).
2. **Non-locally-symmetric perturbations of real hyperbolic manifolds $\Gamma \backslash \mathbb{H}^d$ ($d \ge 3$, including odd dimensions $d = 3, 5, \dots$):** Because no non-locally-symmetric negatively curved manifold in $d \ge 3$ has uniformly quasiconformal geodesic flow on $E^u$, pulled-back holes have diverging aspect ratios that obstruct Cohen's isotropic line porosity [arXiv:2305.05022; arXiv:2606.23160, Appendix C]; resolving this case requires an anisotropic higher-dimensional FUP.

---

## Derivation

We organize the complete proof into six self-contained steps: (1) symplectic orthogonality and smooth bundle regularity along a single leaf $W_{0u}(\rho_0)$, (2) self-contained proofs of $C^{\alpha_{\mathrm{hol}}}$ holonomy and Theorem 1 (anisotropic leaf flatness beyond $C^1$), (3) cluster decomposition and isotropic non-stationary phase almost-orthogonality, (4) block-by-block anisotropic Fourier localization and slow-position Cotlar–Stein localization, (5) $W^{ss}$ and $W^{uu}$ porosity and 1D Bourgain–Dyatlov FUP decay for long words, and (6) controlled-words reduction and complete proofs of Theorems 2, 3, and 4 (including the self-contained global conformal curvature, matrix Riccati barrier, and invariant cone proof of $(\star_\varepsilon)$ for $g_\eta$).

---

### Step 1: Symplectic Orthogonality and Smoothness of $E^{uu}|_{W_{0u}(\rho_0)}$

Let $(M, g)$ satisfy $(\star_\varepsilon)$ with $\varepsilon \in [0, \frac{1}{60}]$. Because $\varphi_t$ is the Hamiltonian flow of $p(x, \xi) = |\xi|_g$, it preserves the canonical 1-form $\alpha = \xi \cdot dx$ on $S^*M = \{p = 1\}$ and the symplectic 2-form $\omega = d\alpha$.

**Lemma 1.1 (Symplectic splitting).** At every $\rho \in S^*M$:
1. $E^u(\rho) \oplus E^s(\rho) = \ker \alpha_\rho \cap T_\rho(S^*M)$, and $\omega|_{E^{0u} \times E^{0u}} \equiv 0$, $\omega|_{E^{0s} \times E^{0s}} \equiv 0$ (where $E^{0u} = E_0 \oplus E^u$, $E^{0s} = E_0 \oplus E^s$).
2. $\omega(E^{uu}(\rho), E^{cs}(\rho)) = 0$ and $\omega(E^{cu}(\rho), E^{ss}(\rho)) = 0$.
3. $\omega$ is nondegenerate on $E^{uu}(\rho) \oplus E^{ss}(\rho)$ and on $E^{cu}(\rho) \oplus E^{cs}(\rho)$.

*Proof.* Since $\varphi_t^*\alpha = \alpha$, for $v \in E^u(\rho)$ we have $|\alpha(v)| = |\alpha(d\varphi_{-t} v)| \le C e^{-(1-\varepsilon)t}|v| \to 0$ as $t \to \infty$, and symmetrically for $v \in E^s(\rho)$ as $t \to +\infty$; dimension count gives $E^u \oplus E^s = \ker\alpha \cap T(S^*M)$. Since $d\varphi_t$ preserves $\omega$, for $v \in E^{uu}(\rho)$ and $w \in E^{cs}(\rho)$ we evaluate at negative time $-t$ ($t > 0$):
$$
|\omega(v, w)| = |\omega(d\varphi_{-t} v, d\varphi_{-t} w)| \le C |d\varphi_{-t} v|\,|d\varphi_{-t} w| \le C e^{-(2-\varepsilon)t} e^{(1+\varepsilon)t}|v|\,|w| = C e^{-(1-2\varepsilon)t}|v|\,|w| \xrightarrow{t\to\infty} 0,
$$
since $1 - 2\varepsilon > 0$. Likewise, for $v \in E^{cu}(\rho)$ and $w \in E^{ss}(\rho)$, evaluating at positive time $+t$ gives $|\omega(v, w)| \le C e^{(1+\varepsilon)t} e^{-(2-\varepsilon)t}|v|\,|w| = C e^{-(1-2\varepsilon)t}|v|\,|w| \to 0$. The same argument as $t \to \mp\infty$ proves $\omega|_{E^u \times E^u} = 0$ and $\omega|_{E^s \times E^s} = 0$, while $\iota_{H_p}\omega|_{T(S^*M)} = -dp|_{T(S^*M)} = 0$ gives $\omega(E_0, T(S^*M)) = 0$, whence $\omega|_{E^{0u} \times E^{0u}} = 0$ and $\omega|_{E^{0s} \times E^{0s}} = 0$; nondegeneracy on $E^u \oplus E^s = \ker\alpha \cap T(S^*M)$ forces nondegeneracy on each orthogonal summand. $\square$

**Lemma 1.2 (Leafwise $C^\infty$ regularity of $E^{uu}|_{W_{0u}(\rho_0)}$).** For every $\rho_0 \in S^*M$, the weak unstable leaf $W_{0u}(\rho_0)$ is an immersed $C^\infty$ Lagrangian submanifold of $T^*M$ contained in $S^*M$, and the restriction $E^{uu}|_{W_{0u}(\rho_0)}$ is $C^\infty$ (with all $C^k$-seminorms uniformly bounded in $\rho_0$).

*Proof.* Smoothness of individual leaves $W_{0u}(\rho_0)$ is standard unstable-manifold theory for $C^\infty$ Anosov flows (see [arXiv:1906.08923, §2.1]). Inside the $C^\infty$ manifold $W_{0u}(\rho_0)$, the subbundle $E^{uu}$ is attracting under the forward differential $d\varphi_t|_{TW_{0u}}$: representing $E^{uu}$ as the graph of a slope $L : E^{uu} \to E^{cu} \oplus E_0$, the graph transform pulls back by the backward flow $\rho \mapsto \varphi_{-t}(\rho)$ on $W_{0u}(\rho_0)$. Along $W_{0u}(\rho_0)$, $d\varphi_{-t}$ is isometric on $E_0$ and exponentially contracting on $E^u$, so $\sup_{t \ge 0}\|d\varphi_{-t}|_{TW_{0u}}\| \le C$ in any equivalent smooth metric on $S^*M$, whereas the fiber contraction factor is $\|d\varphi_t|_{E^{cu}\oplus E_0}\|\,\|(d\varphi_t|_{E^{uu}})^{-1}\| \le C e^{(1+\varepsilon)t} e^{-(2-\varepsilon)t} = C e^{-(1-2\varepsilon)t}$. Hence for every integer $k \ge 1$, the $C^k$ fiber-contraction factor $\le C_k e^{-(1-2\varepsilon)t}$ is strictly less than $1$ for sufficiently large $t$, so $E^{uu}|_{W_{0u}(\rho_0)} \in C^\infty$ uniformly in $\rho_0$. (Equivalently, $W^{uu}$ is the unique strong unstable subfoliation inside the $C^\infty$ weak unstable manifold $W_{0u}(\rho_0)$.) $\square$

---

### Step 2: Construction of $\varkappa = \Psi_1 \circ \varkappa_0$, $C^{\alpha_{\mathrm{hol}}}$ Holonomy, and Proof of Theorem 1

Fix $\rho_e \in S^*M$ and $\rho_0 \in W_s(\rho_e) \cap B(\rho_e, \varepsilon_0)$. Both $W_u(\rho_0)$ and $W_s(\rho_e)$ are $C^\infty$ $(2n-1)$-dimensional submanifolds of $S^*M$ intersecting transversely at $\rho_0$ and everywhere tangent to $\ker\alpha \cap T(S^*M)$ (hence transverse to $H_p$).

#### 2.1. Initial $C^\infty$ homogeneous symplectic coordinates $\varkappa_0$
Choose a $C^\infty$ $(4n-2)$-dimensional hypersurface $\mathcal S \subset S^*M$ transverse to $H_p$ containing both $W_u(\rho_0)$ and $W_s(\rho_e)$ locally near $\rho_0$ (explicitly, in local flow-box coordinates $(a, b, c) \in \mathbb{R}^{2n-1} \times \mathbb{R}^{2n-1} \times \mathbb{R}$ with $H_p = \partial_c$, $W_u(\rho_0) = \{b = 0, c = \gamma_u(a)\}$, and $W_s(\rho_e) = \{a = 0, c = \gamma_s(b)\}$ with $\gamma_u(0) = \gamma_s(0) = 0$, take $\mathcal S = \{c = \gamma_u(a) + \gamma_s(b)\}$). Then $(\mathcal S, \omega|_{\mathcal S})$ is a $C^\infty$ symplectic manifold in which $W_u(\rho_0)$ and $W_s(\rho_e)$ are transverse $C^\infty$ Lagrangian submanifolds. By Lemma 1.2, $E^{uu}|_{W_u(\rho_0)}$ is a $C^\infty$ 1D foliation inside $W_u(\rho_0)$, so we choose $C^\infty$ coordinates $(y_1, y') \in \mathbb{R} \times \mathbb{R}^{2n-2}$ on $W_u(\rho_0)$ vanishing at $\rho_0$ such that $E^{uu}|_{W_u(\rho_0)} = \mathbb{R}\partial_{y_1}$.

By the Darboux–Weinstein theorem on $(\mathcal S, \omega|_{\mathcal S})$, extend $(y_1, y')$ to $C^\infty$ symplectic coordinates $(y_1, y', \tilde\eta_1, \tilde\eta')$ near $\rho_0$ in $\mathcal S$ with $W_u(\rho_0) = \{\tilde\eta_1 = 0,\, \tilde\eta' = 0\}$. Since $W_s(\rho_e)$ is Lagrangian and transverse to $W_u(\rho_0)$ at $\rho_0$, locally $W_s(\rho_e) = \{y = \nabla_{\tilde\eta} G(\tilde\eta)\}$ for a $C^\infty$ function $G$ with $G(0) = 0, \nabla G(0) = 0$. Composing with the symplectic shear $(y, \tilde\eta) \mapsto (y - \nabla_{\tilde\eta} G(\tilde\eta), \tilde\eta)$ fixes $W_u(\rho_0) = \{\tilde\eta = 0\}$ pointwise—hence preserves $(y_1, y')$ and $E^{uu}|_{W_u(\rho_0)} = \mathbb{R}\partial_{y_1}$—while sending $W_s(\rho_e)$ to $\{y_1 = 0,\, y' = 0\}$.

Extend $(y_1, y', \eta_1, \eta')$ from $\mathcal S$ to a neighborhood of $\rho_0$ in $S^*M$ by $\varphi_t$-invariance, and let $y_d$ be the flow time from $\mathcal S$ (so $H_p(y_d) = 1$, $H_p(y_1) = H_p(y') = H_p(\eta_1) = H_p(\eta') = 0$). Since $d(\alpha|_{\mathcal S} - \eta_1 dy_1 - \eta'\cdot dy') = \omega|_{\mathcal S} - \omega|_{\mathcal S} = 0$, there is a unique $f \in C^\infty(\mathcal S)$ with $f(\rho_0) = 0$ satisfying $\alpha|_{\mathcal S} = \eta_1 dy_1 + \eta'\cdot dy' + df$. Because $\alpha|_{W_u(\rho_0)} \equiv 0$ and $\alpha|_{W_s(\rho_e)} \equiv 0$, we have $df|_{W_u(\rho_0)} \equiv 0$ and $df|_{W_s(\rho_e)} \equiv 0$, hence $f \equiv 0$ on both $W_u(\rho_0)$ and $W_s(\rho_e)$. Setting $\tilde y_d := y_d + f(y_1, y', \eta_1, \eta')$ and extending homogeneously to $T^*M \setminus 0$ via $\eta_d := p$, $\eta_1^{\mathrm{hom}} := p\eta_1$, $\eta'^{\mathrm{hom}} := p\eta'$ produces a $C^\infty$ homogeneous symplectomorphism $\varkappa_0 : U_{\rho_0} \to V_{\rho_0} \subset T^*\mathbb{R}^{2n} \setminus 0$ satisfying:
- $\varkappa_0^*(\eta \cdot dy) = \alpha$ and $p = \eta_d \circ \varkappa_0$ (so $d\varkappa_0(H_p) = \partial_{\tilde y_d}$),
- $\varkappa_0(W_{0u}(\rho_0)) = \{\eta_1 = 0,\, \eta' = 0,\, \eta_d = 1\}$ with $d\varkappa_0(E^{uu}|_{W_{0u}(\rho_0)}) = \mathbb{R}\partial_{y_1}$ everywhere (since $\varphi_t$ preserves $W^{uu}$),
- $\varkappa_0(W_s(\rho_e)) = \{y_1 = 0,\, y' = 0,\, \tilde y_d = 0,\, \eta_d = 1\}$.

#### 2.2. Smooth cocycle normalization $\Psi_1$
Along $W_{0u}(\rho_0)$, let $u_1(q) := |\partial_{y_1}(q)|^{-1}\partial_{y_1}(q) \in E^{uu}(q)$ be the $C^\infty$ unit vector field tangent to $E^{uu}$ (with respect to the leafwise-smooth adapted norm $|\cdot|$), and let $\lambda_f(q) := -\frac{d}{dt}\big|_{t=0} \log |d\varphi_{-t}(u_1(q))| \in [2-\varepsilon, 2+\varepsilon]$ be its instantaneous backward contraction rate. Writing $q_0(y) := \varkappa_0^{-1}(y_1, y', 0;\, 0, 0, 1) \in W_u(\rho_0)$, we have $d(\varphi_{-\tau}(q_0(y)), \varphi_{-\tau}(\rho_0)) \le C e^{-(1-\varepsilon)\tau}|y|$ (with $k$-th $y$-derivatives contracting as $e^{-(1-\varepsilon)k\tau}$), so the cocycle ratio
$$
M_{11}(y_1, y') := \frac{|\partial_{y_1}(q_0(y))|}{|\partial_{y_1}(\rho_0)|} \exp\!\left(\int_0^\infty \big[\lambda_f(\varphi_{-\tau}(\rho_0)) - \lambda_f(\varphi_{-\tau}(q_0(y)))\big]\,d\tau\right) > 0
$$
converges uniformly in $C^\infty$ (with all derivatives uniformly bounded in $\rho_0$) and satisfies $M_{11}(0, 0) = 1$. Define the $C^\infty$ diffeomorphism $\psi(y_1, y', \tilde y_d) := (\psi_1(y_1, y'), y', \tilde y_d)$ with
$$
\psi_1(y_1, y') := \int_0^{y_1} M_{11}(s, y')\,ds,
$$
and let $\Psi_1$ be its homogeneous cotangent lift:
$$
\hat y_1 = \psi_1(y_1, y'), \quad \hat y' = y', \quad \hat y_d = \tilde y_d, \qquad
\hat\eta_1 = \frac{\eta_1}{M_{11}(y_1, y')}, \quad \hat\eta' = \eta' - \hat\eta_1 \nabla_{y'}\psi_1(y_1, y'), \quad \hat\eta_d = \eta_d.
$$
Set $\varkappa := \Psi_1 \circ \varkappa_0$. Since $\psi_1(0, y') \equiv 0$ (hence $\nabla_{y'}\psi_1(0, 0) = 0$) and $\partial_{y_1}\psi_1(0, 0) = M_{11}(0, 0) = 1$, $\Psi_1$ fixes $\{y = 0\} = \varkappa_0(W_s(\rho_e))$ pointwise, commutes with $\partial_{\tilde y_d}$, preserves $W_{0u}(\rho_0) = \{\hat\eta_1 = 0, \hat\eta' = 0, \hat\eta_d = 1\}$, and satisfies $\partial_{\hat y_1}(q_0(y)) = M_{11}(y_1, y')^{-1}\partial_{y_1}(q_0(y))$. Consequently, for every $T \ge 0$,
$$
\frac{|d\varphi_{-T}(\partial_{\hat y_1}(q_0(y)))|}{|d\varphi_{-T}(\partial_{\hat y_1}(\rho_0))|}
= \frac{1}{M_{11}(y_1, y')} \frac{|\partial_{y_1}(q_0(y))|}{|\partial_{y_1}(\rho_0)|}
\exp\!\left(\int_0^T \big[\lambda_f(\varphi_{-\tau}(\rho_0)) - \lambda_f(\varphi_{-\tau}(q_0(y)))\big]\,d\tau\right)
= \exp\!\left(-\int_T^\infty \big[\lambda_f(\varphi_{-\tau}(\rho_0)) - \lambda_f(\varphi_{-\tau}(q_0(y)))\big]\,d\tau\right)
= 1 + O\big(e^{-(1-\varepsilon)T}\big),
$$
normalizing the asymptotic fast cocycle ratio to $1$ everywhere on $W_u(\rho_0) = W_{0u}(\rho_0) \cap \{\hat y_d = 0\}$. Moreover, by Lemma 1.1(2), at every $q \in W_{0u}(\rho_0)$,
$$
E^{cs}(q) \subset (E^{uu}(q))^\omega \cap T_q(S^*M) = \ker(d\hat\eta_1).
$$
Properties (1)–(3) of Theorem 1 are thus established.

#### 2.3. Self-contained ODE proof of $C^{\alpha_{\mathrm{hol}}}$ holonomy and Theorem 1(4)–(5)
Let $\tilde\rho = \varkappa^{-1}(0, 0, 0;\, \zeta_1, \zeta', 1) \in W_s(\rho_e)$ with $r := (|\zeta_1|^2 + |\zeta'|^2)^{1/2} \le r_0 \ll \varepsilon_0$. Since $W_{0u}(\tilde\rho) = \bigcup_{\tau \in \mathbb{R}} \varphi_\tau(W_u(\tilde\rho))$ and $d\varkappa(H_p) = \partial_{\hat y_d}$, the functions $\widehat F_1(\hat y_1, \hat y'; \zeta), \widehat F'(\hat y_1, \hat y'; \zeta)$ are independent of $\hat y_d$ and agree identically with those of the strong unstable leaf $W_u(\tilde\rho)$, which is parametrized over $|\hat y| \le \varepsilon_0$ as $q = \varkappa^{-1}(\hat y_1, \hat y', \widehat Y_d(\hat y; \zeta);\, \widehat F_1(\hat y; \zeta), \widehat F'(\hat y; \zeta), 1) \in W_u(\tilde\rho)$ (with $\widehat Y_d(0, 0; \zeta) = 0$). Set $q_0 := \varkappa^{-1}(\hat y_1, \hat y', 0;\, 0, 0, 1) \in W_u(\rho_0)$. Because $W_u(\tilde\rho)$ is Legendrian ($\alpha = d\hat y_d + \hat\eta_1 d\hat y_1 + \hat\eta'\cdot d\hat y' = 0$ on $W_u(\tilde\rho)$), $d_{\hat y}\widehat Y_d = -\widehat F_1\,d\hat y_1 - \widehat F'\cdot d\hat y'$, and integrating radially from $0$ to $\hat y$ yields
$$
|\widehat Y_d(\hat y; \zeta)| \le |\hat y|\sup_{s \in [0, 1]} \big(|\widehat F_1(s\hat y; \zeta)| + |\widehat F'(s\hat y; \zeta)|\big).
\tag{2.0}
$$
Denote the backward orbits for $t \ge 0$ by
$$
\gamma_0(t) := \varphi_{-t}(\rho_0), \quad \tilde\gamma_0(t) := \varphi_{-t}(\tilde\rho), \quad \gamma_y(t) := \varphi_{-t}(q_0), \quad \tilde\gamma_y(t) := \varphi_{-t}(q).
$$
Set the general backward escape time $T_r := \frac{1}{2+\varepsilon}\log(\varepsilon_0 / r)$. Along $\gamma_0(t)$, because $\tilde\rho \in W_s(\rho_e)$ has $E^{ss}(\rho_0)$-component $O(|\zeta_1| + |\zeta'|^2)$ and $E^{cs}(\rho_0)$-component $O(|\zeta'| + |\zeta_1|)$, we have $d(\tilde\gamma_0(t), \gamma_0(t)) \le C r e^{(2+\varepsilon)t} \le C\varepsilon_0$ for all $0 \le t \le T_r$. Because $q_0 \in W_u(\rho_0)$ and $q \in W_u(\tilde\rho)$ lie on strong unstable leaves at distance $\le C\varepsilon_0$ from $\rho_0, \tilde\rho$, we have unconditionally $d(\gamma_y(t), \gamma_0(t)) \le C\varepsilon_0 e^{-(1-\varepsilon)t}$ and $d(\tilde\gamma_y(t), \tilde\gamma_0(t)) \le C\varepsilon_0 e^{-(1-\varepsilon)t}$ for all $t \ge 0$, hence $d(\tilde\gamma_y(t), \gamma_y(t)) \le 2C\varepsilon_0$ for all $0 \le t \le T_r$.

Along any backward orbit $\gamma(t)$ on $W_u(\rho_0)$, choose a $C^\infty$ symplectic Darboux frame $(u_1(t), u'(t);\, s_1(t), s'(t))$ in $\ker\alpha \cap T(S^*M)$ adapted to the $C^\infty$ subbundles $E^{uu} \subset E^u$ (with $u_1(t) := |d\varphi_{-t}(\partial_{\hat y_1})|^{-1} d\varphi_{-t}(\partial_{\hat y_1}) \in E^{uu}(\gamma(t))$, $\operatorname{span}(u_1, u') = E^u$, and $\omega(u_1, s_1) = 1$, $\omega(u', s') = I_{2n-2}$). Because $E^{uu}$ and $E^u$ are $d\varphi_{-t}$-invariant and $\varphi_{-t}$ preserves $\alpha$ and $H_p$, the linearized backward flow generator on $E_0 \oplus E^u \oplus \operatorname{span}(s_1, s')$ is $0$ on $E_0$, block upper-triangular on $E^u$, and block lower-triangular on $(s_1, s')$ (with a bounded coupling block $B_0(t)$ from $(s_1, s')$ into $E^u$, and zero linear coupling from $E^u$ or $E_0$ into $(s_1, s')$):
$$
A_0(t) = \begin{pmatrix} -\lambda_f(t) & \alpha(t) \\ 0 & -A_{''}(t) \end{pmatrix}, \qquad
-A_0(t)^T = \begin{pmatrix} \lambda_f(t) & 0 \\ -\alpha(t)^T & A_{''}(t)^T \end{pmatrix}.
$$
In local $C^\infty$ exponential coordinates $\Delta(t) = (\Delta_0(t), \Delta_u(t), \Delta_{cs}(t), \Delta_{ss}(t))$ centered along $\gamma(t)$ (where $\Delta_{ss} = \omega(\cdot, u_1)$ has zero linear coupling to $\Delta_{cs}, \Delta_u, \Delta_0$ because $E^{0u} \oplus E^{cs} = (E^{uu})^\omega \cap T(S^*M)$ is invariant), the finite displacement $\Delta(t) = \exp_{\gamma(t)}^{-1}(\tilde\gamma(t))$ satisfies
$$
\begin{aligned}
\frac{d\Delta_{ss}}{dt} &= \lambda_f(\gamma(t))\,\Delta_{ss} + f_{ss}(\gamma(t), \Delta), \\
\frac{d\Delta_{cs}}{dt} &= A_{''}(\gamma(t))^T \Delta_{cs} - \alpha(\gamma(t))^T \Delta_{ss} + f_{cs}(\gamma(t), \Delta), \\
\frac{d\Delta_u}{dt} &= A_0(\gamma(t))\Delta_u + B_0(\gamma(t))\Delta_s + f_u(\gamma(t), \Delta), \qquad
\frac{d\Delta_0}{dt} = f_0(\gamma(t), \Delta),
\end{aligned}
\tag{2.1}
$$
where $\Delta_s = (\Delta_{ss}, \Delta_{cs})^T$ and $f_{ss}, f_{cs}, f_u, f_0 = O(|\Delta|^2)$ are $C^\infty$ with $\partial_p f = O(|\Delta|^2)$ and $\partial_\Delta f = O(|\Delta|)$. Choosing local exponential coordinates at $t=0$ matching $\varkappa$ gives $\Delta_u^{(y)}(0) = \Delta_u^{(0)}(0) = 0$, $\Delta_0^{(0)}(0) = 0$, $\Delta_0^{(y)}(0) = \widehat Y_d(\hat y; \zeta)$, $\widehat F_1(\hat y; \zeta) = |\partial_{\hat y_1}(q_0)|\,\Delta^{(y)}_{ss}(0)$, and $\zeta_1 = |\partial_{\hat y_1}(\rho_0)|\,\Delta^{(0)}_{ss}(0)$.

**Step 2.3a (Self-contained $C^{\alpha_{\mathrm{hol}}}$ holonomy bound, Theorem 1(4)).** Let $\Phi_{cs}(t, s)$ be the fundamental matrix of $\partial_t \Phi_{cs} = A_{''}(\gamma(t))^T \Phi_{cs}$ (so $\|\Phi_{cs}(t, s)\| \le C e^{(1+\varepsilon)(t-s)}$ and $\|\Phi_{cs}(s, t)\| \le C e^{-(1-\varepsilon)(t-s)}$ for $t \ge s$), and set $\tilde\mu(t) := \exp(\int_0^t \lambda_f(\gamma(\tau))\,d\tau) \in [e^{(2-\varepsilon)t}, e^{(2+\varepsilon)t}]$. Define the $E^{ss}$-slope matrix along $\gamma(t)$ by the convergent integral
$$
\Gamma(\gamma(t)) := -\int_{-\infty}^t \Phi_{cs}(t, s)\,\alpha(\gamma(s))^T \frac{\tilde\mu(s)}{\tilde\mu(t)}\,ds
= -\int_0^\infty \Phi_{cs}(t, t-u)\,\alpha(\varphi_u(\gamma(t)))^T \frac{\tilde\mu(t-u)}{\tilde\mu(t)}\,du.
$$
Because $\|\Phi_{cs}(t, t-u)\|\frac{\tilde\mu(t-u)}{\tilde\mu(t)} \le C e^{(1+\varepsilon)u} e^{-(2-\varepsilon)u} = C e^{-(1-2\varepsilon)u}$, the integral converges absolutely and satisfies $\frac{d}{dt}\Gamma(\gamma(t)) = A_{''}^T\Gamma - \lambda_f\Gamma - \alpha^T$. Comparing $\Gamma(\gamma_y(t))$ and $\Gamma(\gamma_0(t))$: for $0 \le u \le t$, $\varphi_u(\gamma_y(t)) = \gamma_y(t-u)$ and $\varphi_u(\gamma_0(t)) = \gamma_0(t-u)$ satisfy $d(\gamma_y(t-u), \gamma_0(t-u)) \le C e^{-(1-\varepsilon)(t-u)}$, and Duhamel's formula on $[t-u, t]$ gives $\|\Phi^{(y)}_{cs}(t, t-u) - \Phi^{(0)}_{cs}(t, t-u)\| \le C e^{(1+\varepsilon)u} e^{-(1-\varepsilon)(t-u)}$. Splitting the integral at $u = t$ gives, uniformly for all $\varepsilon \in [0, \varepsilon_*]$ (including $\varepsilon = 0$),
$$
|\Gamma(\gamma_y(t)) - \Gamma(\gamma_0(t))| \le C\int_0^t e^{-(1-2\varepsilon)u} e^{-(1-\varepsilon)(t-u)}\,du + C\int_t^\infty e^{-(1-2\varepsilon)u}\,du \le C(1 + t) e^{-(1-2\varepsilon)t}.
\tag{2.2}
$$
Now set $\widetilde\Delta_{cs}(t) := \Delta_{cs}(t) - \Gamma(\gamma(t))\Delta_{ss}(t)$. By (2.1), the $-\alpha^T \Delta_{ss}$ coupling cancels identically:
$$
\frac{d}{dt}\widetilde\Delta_{cs} = A_{''}(\gamma(t))^T \widetilde\Delta_{cs} + g_{cs}(\gamma(t), \Delta), \qquad g_{cs} := f_{cs} - \Gamma f_{ss} = O(|\Delta|^2).
$$
Set $D_s(t) := |\Delta^{(y)}_{ss}(t) - \Delta^{(0)}_{ss}(t)| + |\widetilde\Delta^{(y)}_{cs}(t) - \widetilde\Delta^{(0)}_{cs}(t)|$, $D_u(t) := |\Delta^{(y)}_u(t) - \Delta^{(0)}_u(t)|$, and $D_0(t) := |\Delta^{(y)}_0(t) - \Delta^{(0)}_0(t)|$. Since $d(\gamma_y(t), \gamma_0(t)) \le C\varepsilon_0 e^{-(1-\varepsilon)t}$ and $d(\tilde\gamma_y(t), \tilde\gamma_0(t)) \le C\varepsilon_0 e^{-(1-\varepsilon)t}$ for all $t \ge 0$, the raw displacement difference obeys the unconditional geometric bound $|\Delta^{(y)}(t) - \Delta^{(0)}(t)| \le C_0\varepsilon_0 e^{-(1-\varepsilon)t}$ on $[0, T_r]$, while $|\Delta^{(0)}(t)| \le C r e^{(2+\varepsilon)t} \le C\varepsilon_0$ on $[0, T_r]$. Fix any $\alpha_{\mathrm{hol}} < \frac{2-3\varepsilon}{2+\varepsilon}$ (so $\alpha_{\mathrm{hol}}(2+\varepsilon) < 2 - 3\varepsilon \le 2(1-\varepsilon)$ strictly for all $\varepsilon \in [0, \varepsilon_*]$), and define the crossover time $s_1 \in (0, T_r)$ by $e^{-(1-\varepsilon)s_1} = r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)s_1}$ (i.e. $s_1 = \frac{\alpha_{\mathrm{hol}}}{2(1-\varepsilon)}\log(1/r) < T_r$ for small $r$).

Subtracting the $(\Delta_{ss}, \widetilde\Delta_{cs})$-equations for $\gamma_y$ and $\gamma_0$ and integrating backward from $T_r$ to any $t \in [0, s_1]$ yields four forcing contributions driven by $\Delta^{(0)}$, $|\Delta^{(y)} - \Delta^{(0)}|$ on $[s_1, T_r]$, and $\Gamma(\gamma_y) - \Gamma(\gamma_0)$:
1. Boundary term at $T_r$: $\|\Phi_{cs}(T_r, t)^{-1}\|(|\Delta^{(y)}(T_r) - \Delta^{(0)}(T_r)| + |\Gamma(\gamma_y(T_r)) - \Gamma(\gamma_0(T_r))|\,|\Delta^{(0)}(T_r)|) \le C (1 + T_r) e^{-(1-\varepsilon)(T_r - t)} e^{-(1-2\varepsilon)T_r} = C(1+T_r) e^{-(2-3\varepsilon)T_r} e^{(1-\varepsilon)t} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}$ (and strictly smaller for $\Delta_{ss}$).
2. Linear drift term: $e^{(1-\varepsilon)t}\int_t^{T_r} e^{-(1-\varepsilon)s} \cdot C\varepsilon_0 e^{-(1-\varepsilon)s} \cdot r e^{(2+\varepsilon)s}\,ds \le C r (1+T_r) e^{3\varepsilon T_r} e^{(1-\varepsilon)t} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}$ (since $1 - \frac{3\varepsilon}{2+\varepsilon} = \frac{2-2\varepsilon}{2+\varepsilon} > \alpha_{\mathrm{hol}}$).
3. Nonlinear $\Gamma$-difference term: $e^{(1-\varepsilon)t}\int_t^{T_r} e^{-(1-\varepsilon)s} \cdot C(1+s) e^{-(1-2\varepsilon)s} \cdot r^2 e^{(4+2\varepsilon)s}\,ds \le C r^2 (1+T_r) e^{(2+5\varepsilon)T_r} e^{(1-\varepsilon)t} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}$ (since $2 - \frac{2+5\varepsilon}{2+\varepsilon} = \frac{2-3\varepsilon}{2+\varepsilon} > \alpha_{\mathrm{hol}}$).
4. Self-coupling on $[s_1, T_r]$ (where $|\Delta^{(y)}(s) - \Delta^{(0)}(s)| \le C_0 \varepsilon_0 e^{-(1-\varepsilon)s}$): $e^{(1-\varepsilon)t}\int_{s_1}^{T_r} e^{-(1-\varepsilon)s}(r e^{(2+\varepsilon)s} + e^{-(1-\varepsilon)s}) e^{-(1-\varepsilon)s}\,ds \le C (r (1+T_r) e^{3\varepsilon T_r} + e^{-3(1-\varepsilon)s_1}) e^{(1-\varepsilon)t} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}$ (since $3(1-\varepsilon)s_1 = \frac{3}{2}\alpha_{\mathrm{hol}}\log(1/r) > \alpha_{\mathrm{hol}}\log(1/r)$).

On $[0, s_1]$, define the uniform suprema over all $|\hat y| \le \varepsilon_0$:
$$
M_*^{(s)} := \sup_{|\hat y|\le\varepsilon_0}\sup_{s \in [0, s_1]} e^{-(1-\varepsilon)s} D_s(s), \qquad
M_*^{(u)} := \sup_{|\hat y|\le\varepsilon_0}\sup_{s \in [0, s_1]} e^{-(1-\varepsilon)s} D_u(s), \qquad
M_*^{(0)} := \sup_{|\hat y|\le\varepsilon_0}\sup_{s \in [0, s_1]} e^{-(1-\varepsilon)s} D_0(s).
$$
Since $|\Gamma(\gamma_y(s)) - \Gamma(\gamma_0(s))|\,|\Delta^{(0)}_{ss}(s)| \le C(1+s) r e^{(1+3\varepsilon)s} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)s}$ (as $1 - \frac{4\varepsilon}{2+\varepsilon} = \frac{2-3\varepsilon}{2+\varepsilon} > \alpha_{\mathrm{hol}}$), we have $|\Delta^{(y)}(s) - \Delta^{(0)}(s)| \le C(D_s(s) + D_u(s) + D_0(s) + r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)s})$. Integrating the $\Delta_u$-equation forward from $0$ to $t \in [0, s_1]$ (with $\Delta_u(0) = 0$ and fundamental matrix $\|\Phi_u(t, s)\| \le C e^{-(1-\varepsilon)(t-s)}$) gives
$$
M_*^{(u)} \le C_1\big(r^{\alpha_{\mathrm{hol}}} + \|B_0\|_\infty M_*^{(s)} + \varepsilon_0(M_*^{(u)} + M_*^{(0)})\big).
$$
Integrating the $\Delta_0$-equation forward from $0$ to $t \in [0, s_1]$, using (2.0) to bound $|\Delta_0^{(y)}(0)| = |\widehat Y_d(\hat y; \zeta)| \le C\varepsilon_0(r + M_*^{(s)})$ and noting $r^2 \int_0^t e^{(3+3\varepsilon)s}\,ds \le C r^2 e^{(3+3\varepsilon)t} \le C r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}$ on $[0, s_1]$ (since $2 - \frac{2+\varepsilon}{1-\varepsilon}\alpha_{\mathrm{hol}} > 0$ for $\alpha_{\mathrm{hol}} < \frac{2-3\varepsilon}{2+\varepsilon}$) and $\int_0^t e^{-(1-\varepsilon)s} e^{(1-\varepsilon)s}\,ds = t \le (1-\varepsilon)^{-1} e^{(1-\varepsilon)t}$, gives
$$
M_*^{(0)} \le C_1\big(r^{\alpha_{\mathrm{hol}}} + \varepsilon_0(M_*^{(s)} + M_*^{(u)} + M_*^{(0)})\big).
$$
Meanwhile, because $\Delta_u$ and $\Delta_0$ enter the $(\Delta_{ss}, \widetilde\Delta_{cs})$-equations ONLY quadratically (multiplied by $O(|\Delta|) \le C(r e^{(2+\varepsilon)s} + \varepsilon_0 e^{-(1-\varepsilon)s})$), the self-coupling integrals on $[t, s_1]$ satisfy (using $r e^{(2+\varepsilon)s_1} \le r e^{(2+\varepsilon)T_r} = \varepsilon_0$)
$$
M_*^{(s)} \le C_2 r^{\alpha_{\mathrm{hol}}} + C_2 \varepsilon_0\big(M_*^{(s)} + M_*^{(u)} + M_*^{(0)}\big).
$$
Choosing $\varepsilon_0$ small enough that $C_1 \varepsilon_0 \le \frac{1}{4}$ yields $M_*^{(u)} + M_*^{(0)} \le C_3(r^{\alpha_{\mathrm{hol}}} + (1 + \|B_0\|_\infty) M_*^{(s)})$; substituting into the $M_*^{(s)}$-bound and taking $C_2(1 + C_3(1 + \|B_0\|_\infty))\varepsilon_0 \le \frac{1}{2}$ closes the bootstrap $M_*^{(s)} + M_*^{(u)} + M_*^{(0)} \le C r^{\alpha_{\mathrm{hol}}}$. Hence $|\Delta^{(y)}(t) - \Delta^{(0)}(t)| \le C \min(r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t},\, e^{-(1-\varepsilon)t})$ for all $t \in [0, T_r]$. Evaluating at $t = 0$ gives $|\Delta^{(y)}(0) - \Delta^{(0)}(0)| \le C r^{\alpha_{\mathrm{hol}}}$, proving that the holonomy map $Z : U_{\rho_0} \cap S^*M \to W_s(\rho_e)$ (and symmetrically its inverse along any transverse slice) is uniformly $C^{\alpha_{\mathrm{hol}}}$ for every $\alpha_{\mathrm{hol}} < \frac{2-3\varepsilon}{2+\varepsilon}$. This establishes Theorem 1(4).

**Step 2.3b (Pure slow bound when $\zeta_1 = 0$).** When $\zeta_1 = 0$, define the resonant-safe escape time $T_0 > 0$ by $(1 + T_0)|\zeta'| e^{(1+\varepsilon)T_0} = \varepsilon_0$ (so $T_0 \le C(1 + \log(1/|\zeta'|))$ and $e^{-(1+\varepsilon)T_0} = \varepsilon_0^{-1}(1 + T_0)|\zeta'|$). Because the $E^{ss}(\rho_0)$-component of $\tilde\rho$ is $O(|\zeta'|^2)$, integrating the $(\Delta^{(0)}_{ss}, \widetilde\Delta^{(0)}_{cs})$-equations forward on $[0, T_0]$ gives
$$
|\Delta^{(0)}_{ss}(t)| \le C|\zeta'|^2 e^{(2+\varepsilon)t} + C|\zeta'|^2 e^{(2+\varepsilon)t}\int_0^t e^{\varepsilon s}\,ds \le C|\zeta'|^2(1+t)e^{(2+2\varepsilon)t} \le C\varepsilon_0 |\zeta'| e^{(1+\varepsilon)t}
$$
uniformly for all $\varepsilon \in [0, \varepsilon_*]$ (including the 2:1 resonant limit $\varepsilon = 0$), closing the forward estimate $|\Delta^{(0)}(t)| \le C|\zeta'| e^{(1+\varepsilon)t} \le C\varepsilon_0/(1+T_0)$ on $[0, T_0]$. Repeating the exact bootstrap of Step 2.3a on $[0, T_0]$ with crossover time $s_1' = \frac{1}{2(1-\varepsilon)}\log(1/|\zeta'|) < T_0$ replaces every $r e^{(2+\varepsilon)s}$ factor by $|\zeta'| e^{(1+\varepsilon)s}$, yielding forcing bounds $O(|\zeta'| e^{(1-\varepsilon)t})$ (since $\frac{2-3\varepsilon}{1+\varepsilon} > 1$ and $\int_t^{T_0} e^{-(1-3\varepsilon)s}\,ds \le C$), so $|\Delta^{(y)}(t) - \Delta^{(0)}(t)| \le C |\zeta'| e^{(1-\varepsilon)t}$ and hence $|\Delta^{(y)}(t)| \le C |\zeta'| e^{(1+\varepsilon)t}$ for all $t \in [0, T_0]$. Integrating the $\Delta_{ss}$-equation of (2.1) backward from $T_0$ to $0$ yields, uniformly in $\varepsilon \in [0, \varepsilon_*]$,
$$
|\widehat F_1(\hat y; 0, \zeta')| = |\partial_{\hat y_1}(q_0)|\,|\Delta^{(y)}_{ss}(0)|
\le \frac{C|\Delta^{(y)}_{ss}(T_0)|}{\tilde\mu_y(T_0)} + C \int_0^{T_0} e^{-(2-\varepsilon)t}|\zeta'|^2 e^{(2+2\varepsilon)t}\,dt
\le \frac{C\varepsilon_0}{1+T_0} e^{-(2-\varepsilon)T_0} + C|\zeta'|^2 (1+T_0) e^{3\varepsilon T_0}
\le C\big(1 + \log(1/|\zeta'|)\big)\,|\zeta'|^{\frac{2-\varepsilon}{1+\varepsilon}},
$$
which proves the second inequality in Theorem 1(5).

**Step 2.3c (Superlinear fast-dual leaf flatness, Theorem 1(5)).** Set $\mu_y(t) := |\partial_{\hat y_1}(q_0)|^{-1}\tilde\mu_y(t) = |d\varphi_{-t}(\partial_{\hat y_1}(q_0))|^{-1}$ and $\mu_0(t) := |\partial_{\hat y_1}(\rho_0)|^{-1}\tilde\mu_0(t) = |d\varphi_{-t}(\partial_{\hat y_1}(\rho_0))|^{-1}$. Integrating the first equation of (2.1) from $0$ to $T_r = \frac{1}{2+\varepsilon}\log(\varepsilon_0/r)$ along $\gamma_0$ and $\gamma_y$, multiplying by $|\partial_{\hat y_1}(\rho_0)|$ and $|\partial_{\hat y_1}(q_0)|$ respectively, and subtracting gives
$$
\widehat F_1(\hat y; \zeta) - \zeta_1 = \underbrace{\left(\frac{\Delta^{(y)}_{ss}(T_r)}{\mu_y(T_r)} - \frac{\Delta^{(0)}_{ss}(T_r)}{\mu_0(T_r)}\right)}_{\mathrm{I}}
+ \underbrace{\int_0^{T_r} \left(\frac{f_{ss}(\gamma_0(t), \Delta^{(0)}(t))}{\mu_0(t)} - \frac{f_{ss}(\gamma_y(t), \Delta^{(y)}(t))}{\mu_y(t)}\right) dt}_{\mathrm{II}}.
$$
- **Bound on Term I:** By the $\Psi_1$ cocycle normalization in §2.2, $\frac{\mu_0(T_r)}{\mu_y(T_r)} = \frac{|d\varphi_{-T_r}(\partial_{\hat y_1}(q_0))|}{|d\varphi_{-T_r}(\partial_{\hat y_1}(\rho_0))|} = 1 + O(e^{-(1-\varepsilon)T_r})$. Since $d(\gamma_y(T_r), \gamma_0(T_r)) \le C e^{-(1-\varepsilon)T_r}$ and $d(\tilde\gamma_y(T_r), \tilde\gamma_0(T_r)) \le C e^{-(1-\varepsilon)T_r}$, we get $|\Delta^{(y)}_{ss}(T_r) - \Delta^{(0)}_{ss}(T_r)| \le C e^{-(1-\varepsilon)T_r}$, and dividing by $\mu_0(T_r) \ge c e^{(2-\varepsilon)T_r}$ yields
$$
|\mathrm{I}| \le C e^{-(3 - 2\varepsilon)T_r} \le C r^{\frac{3 - 2\varepsilon}{2 + \varepsilon}}.
$$
- **Bound on Term II:** By Step 2.3a, $|\Delta^{(y)}(t) - \Delta^{(0)}(t)| \le C\min(r^{\alpha_{\mathrm{hol}}} e^{(1-\varepsilon)t}, e^{-(1-\varepsilon)t})$ on $[0, T_r]$, which implies $|\Delta^{(0)}(t)|, |\Delta^{(y)}(t)| \le C \min(\varepsilon_0,\, r^{\alpha_{\mathrm{hol}}} e^{(2+\varepsilon)t})$ and $|\Delta^{(y)}(t) - \Delta^{(0)}(t)| \le C \min(|\Delta(t)|,\, e^{-(1-\varepsilon)t})$ for all $t \in [0, T_r]$. Split the difference of integrands into three pieces:
  1. Base-point and $\mu^{-1}$ differences ($O(e^{-(1-\varepsilon)t}|\Delta(t)|^2 / e^{(2-\varepsilon)t}) = O(e^{-(3-2\varepsilon)t}|\Delta(t)|^2)$): letting $t_1 < T_r$ solve $r^{\alpha_{\mathrm{hol}}} e^{(2+\varepsilon)t_1} = \varepsilon_0$,
  $$
  \int_0^{T_r} e^{-(3-2\varepsilon)t}\min\!\big(\varepsilon_0^2,\, r^{2\alpha_{\mathrm{hol}}} e^{(4+2\varepsilon)t}\big)\,dt
  \le C r^{2\alpha_{\mathrm{hol}}} e^{(1+4\varepsilon)t_1} + C e^{-(3-2\varepsilon)t_1}
  \le C r^{\frac{3 - 2\varepsilon}{2 + \varepsilon}\alpha_{\mathrm{hol}}}.
  $$
  2. Quadratic $\Delta$-difference ($O(e^{-(2-\varepsilon)t} |\Delta(t)| \cdot \min(|\Delta(t)|,\, e^{-(1-\varepsilon)t}))$): letting $t_* < T_r$ solve $r^{\alpha_{\mathrm{hol}}} e^{(2+\varepsilon)t_*} = e^{-(1-\varepsilon)t_*}$, i.e. $e^{t_*} = r^{-\alpha_{\mathrm{hol}}/3}$,
  $$
  \int_0^{t_*} r^{2\alpha_{\mathrm{hol}}} e^{(2+3\varepsilon)t}\,dt + \int_{t_*}^{T_r} r^{\alpha_{\mathrm{hol}}} e^{-(1-3\varepsilon)t}\,dt
  \le C r^{2\alpha_{\mathrm{hol}} - \frac{2+3\varepsilon}{3}\alpha_{\mathrm{hol}}} + C r^{\alpha_{\mathrm{hol}} + \frac{1-3\varepsilon}{3}\alpha_{\mathrm{hol}}}
  = C r^{\frac{4 - 3\varepsilon}{3}\alpha_{\mathrm{hol}}}.
  $$
  3. Cubic and higher $\Delta$-terms ($O(e^{-(2-\varepsilon)t}|\Delta(t)|^2 \min(|\Delta(t)|, e^{-(1-\varepsilon)t}))$): bounded by the same integral on $[0, t_*]$ (since $|\Delta(t_*)| \le C r^{\alpha_{\mathrm{hol}}/3} \ll 1$) and by Piece 1 on $[t_*, T_r]$ (since $|\Delta(t)| \le C\varepsilon_0$).

Hence $|\widehat F_1(\hat y; \zeta) - \zeta_1| \le C r^{\beta_{\mathrm{flat}}(\varepsilon)}$ with $\beta_{\mathrm{flat}}(\varepsilon) = \min\!\big(\frac{4-3\varepsilon}{3}, \frac{3-2\varepsilon}{2+\varepsilon}\big)\alpha_{\mathrm{hol}} = \frac{4-3\varepsilon}{3}\alpha_{\mathrm{hol}}$, completing the proof of Theorem 1. $\square$

---

### Step 3: Refined Microlocal Partition, Cluster Decomposition, and Isotropic Almost-Orthogonality

Let $\mathcal U = \{a \neq 0\} \cap S^*M$ be both $W^{uu}$-dense and $W^{ss}$-dense. Exactly as in [arXiv:2402.06477, Lemmas 3.1, 3.2, 4.4], we construct a microlocal partition of unity $I = A_0 + A_1 + A_2$ where $A_0 = \psi_0(-h^2\Delta_g)$ vanishes near $S^*M$, $A_\ell = \operatorname{Op}_h(a_\ell) + O(h)$ ($\ell = 1, 2$) satisfy $\operatorname{supp} a_\ell \subset \mathcal V_\ell \cap \{\frac{1}{4} < |\xi|_g < 4\}$ for closed conic sets $\mathcal V_1, \mathcal V_2$ whose complements $S^*M \setminus \mathcal V_\ell$ are both $W^{uu}$-dense and $W^{ss}$-dense, and $\operatorname{supp} a_1 \cap S^*M \subset \{a \neq 0\}$. Further refine $A_2 = A_2' + \dots + A_Q'$ into a fine alphabet $\mathscr A = \{1, \dots, Q\}$ (with $A_1' = A_1$) such that each $\mathcal V_q \cap S^*M$ has diameter $< \varepsilon_0$ small enough for Theorem 1 and the Nonnenmacher–Zworski hyperbolic parametrix ([arXiv:1906.08923, Prop. 4.8]).

Fix the explicit rational parameters from the Result section:
$$
\delta_- = \frac{93}{200}, \qquad \sigma = \frac{91}{200}, \qquad \tau = \frac{49}{50}, \qquad \alpha_y = \frac{93}{200}, \qquad J = 10,
$$
and define the two propagation times
$$
N_0 := \left\lfloor \frac{\delta_-}{2 + \varepsilon}\log(1/h) \right\rfloor, \qquad
N_1 := \left\lfloor \frac{\tau}{2 + \varepsilon}\log(1/h) \right\rfloor.
$$
For $\mathbf v \in \{1, 2\}^{N_0}$ and $\mathbf w \in \{1, 2\}^{N_1}$, consider the forward/backward word operators
$$
A^-_{\mathbf v} := A_{v_{N_0-1}}(N_0 - 1)\cdots A_{v_0}(0), \qquad
A^+_{\mathbf w} := A_{w_1}(-1)\cdots A_{w_{N_1}}(-N_1),
$$
where $A(t) := U(-t) A U(t)$ and $U(t) = e^{-itP/h}$, $P = \psi_P(-h^2\Delta_g)$ as in [arXiv:1906.08923, §2.2].

**Key Estimate (Proposition 3.1).** There exist $\beta > 0$ and $C > 0$ independent of $h, \mathbf v, \mathbf w$ such that
$$
\|A^-_{\mathbf v} A^+_{\mathbf w}\|_{L^2(M) \to L^2(M)} \le C h^\beta.
$$

*Proof of Proposition 3.1 (Steps 3–5).* First, by global Egorov's theorem in the standard isotropic mildly exotic calculus $\Psi^{\mathrm{comp}}_{\delta_- + 0}(M)$ (since $\delta_- = \frac{93}{200} < \frac{1}{2}$ by Margin $\mathrm{I}_1 = +0.035$, and $\sup \|d\varphi_t\| \le C e^{(2+\varepsilon)|t|} \le C h^{-\delta_-}$ for $|t| \le N_0$; see [arXiv:1906.08923, Lemma 2.5 & Prop. 4.2]), we have modulo $O(h^\infty)_{L^2 \to L^2}$:
$$
A^-_{\mathbf v} = \operatorname{Op}_h(a^{\flat-}_{\mathbf v}) + O(h^\infty)_{L^2\to L^2}, \qquad
a^{\flat-}_{\mathbf v} \in S^{\mathrm{comp}}_{\delta_- + 0}(T^*M), \qquad
a^{\flat-}_{\mathbf v} = a^-_{\mathbf v} + O(h^{1 - 2\delta_- -})_{S^{\mathrm{comp}}_{\delta_-}},
\tag{3.1}
$$
with $\operatorname{supp} a^{\flat-}_{\mathbf v} \subset \mathcal V^-_{\mathbf v} \cap \{\frac{1}{4} \le |\xi|_g \le 4\}$.

Second, expand $A^+_{\mathbf w} = \sum_{e \in \mathscr A} A^+_{\mathcal Q'(\mathbf w, e)} + O(h^\infty)$ over refined words $\mathbf q = q_1 \dots q_{N_1} \in \mathscr A^{N_1}$ with $q_1 = e$, $\mathbf q \lesssim \mathbf w$, and $\mathcal V^+_{\mathbf q} \neq \emptyset$ (empty words contribute $O(h^\infty)$ by splitting at $\lfloor N_1/2 \rfloor$ since $\tau/2 = 0.49 < \frac{1}{2}$, cf. [arXiv:1906.08923, Lemma 4.3]). Fix $e \in \mathscr A$ and $\rho_e \in \mathcal V^+_e \cap S^*M$, and let $Z : \mathcal V^+_e \cap S^*M \to W_s(\rho_e) \subset \mathbb{R}^{2n-1}$ be the $C^{\alpha_{\mathrm{hol}}}$ holonomy projection of Theorem 1(4).

For each $\mathbf q \in \mathcal Q'(\mathbf w, e)$, fix $\rho_{\mathbf q} \in \mathcal V^+_{\mathbf q} \cap S^*M$ and $z_{\mathbf q} := Z(\rho_{\mathbf q})$. Because $\mathcal V^+_{\mathbf q} \cap S^*M$ lies in a $C e^{-(1-\varepsilon)N_1} \le C h^{\frac{1-\varepsilon}{2+\varepsilon}\tau}$-neighborhood of $W_{0u}(\rho_{\mathbf q})$, Theorem 1(4) gives
$$
Z(\mathcal V^+_{\mathbf q} \cap S^*M) \subset B\!\left(z_{\mathbf q},\; C h^{\alpha_{\mathrm{hol}}\frac{1-\varepsilon}{2+\varepsilon}\tau}\right).
$$
By Margin $\mathrm{I}_3$, $\alpha_{\mathrm{hol}}\frac{1-\varepsilon}{2+\varepsilon}\tau - \sigma \ge +0.007006 > 0$ on all of $[0, \varepsilon_*]$, so $Z(\mathcal V^+_{\mathbf q} \cap S^*M) \subset B(z_{\mathbf q}, h^\sigma)$ for small $h$. Pick a maximal $h^\sigma$-separated subset $\{z_1, \dots, z_R\} \subset \{z_{\mathbf q}\}$ in $W_s(\rho_e) \cong \mathbb{R}^{2n-1}$ ($R \le C h^{-(2n-1)\sigma}$), and partition $\mathcal Q'(\mathbf w, e) = \bigsqcup_{r=1}^R \mathcal Q_r$ so that $|z_{\mathbf q} - z_r| \le h^\sigma$ for $\mathbf q \in \mathcal Q_r$. Call clusters $r, \tilde r$ *disjoint* if $|z_r - z_{\tilde r}| > 10 h^\sigma$; by volume comparison in $\mathbb{R}^{2n-1}$, each cluster fails to be disjoint from at most $C(n) = 21^{2n-1}$ others.

**Lemma 3.2 (Isotropic Non-Stationary Phase Almost-Orthogonality).** If clusters $r, \tilde r$ are disjoint, then for every $\mathbf q \in \mathcal Q_r$ and $\tilde{\mathbf q} \in \mathcal Q_{\tilde r}$,
$$
\|(A^-_{\mathbf v} A^+_{\mathbf q})^* A^-_{\mathbf v} A^+_{\tilde{\mathbf q}}\|_{L^2 \to L^2} = O(h^\infty), \qquad
\|A^-_{\mathbf v} A^+_{\tilde{\mathbf q}} (A^-_{\mathbf v} A^+_{\mathbf q})^*\|_{L^2 \to L^2} = O(h^\infty).
$$

*Proof.* For every $\rho_1 \in \mathcal V^+_{\mathbf q} \cap S^*M$ and $\rho_2 \in \mathcal V^+_{\tilde{\mathbf q}} \cap S^*M$, $|Z(\rho_1) - Z(\rho_2)| \ge 10 h^\sigma - 4 h^\sigma = 6 h^\sigma$. Since $Z$ is $C^{\alpha_{\mathrm{hol}}}$,
$$
\operatorname{dist}\big(\mathcal V^+_{\mathbf q} \cap S^*M,\; \mathcal V^+_{\tilde{\mathbf q}} \cap S^*M\big) \ge c h^{\sigma_{\mathrm{sep}}}, \qquad \sigma_{\mathrm{sep}} := \frac{\sigma}{\alpha_{\mathrm{hol}}}.
$$
By Margin $\mathrm{I}_4$, $\frac{1}{2} - \sigma_{\mathrm{sep}} \ge +0.029395 > 0$ for all $\varepsilon \in [0, \varepsilon_*]$.
- *Second bound:* Since $\mathcal V^+_{\mathbf q} \cap \mathcal V^+_{\tilde{\mathbf q}} = \emptyset$ and $N_1 = \lfloor \frac{\tau}{2+\varepsilon}\log(1/h) \rfloor$ with $\frac{\tau}{2} = 0.49 < \frac{1}{2}$, splitting $\mathbf q, \tilde{\mathbf q}$ at $\lfloor N_1/2 \rfloor$ and applying global Egorov in $\Psi^{\mathrm{comp}}_{0.49+}(M)$ (exactly as in [arXiv:1906.08923, Lemma 4.3], valid in all dimensions $d \ge 2$) gives $\|A^+_{\tilde{\mathbf q}}(A^+_{\mathbf q})^*\|_{L^2\to L^2} = O(h^\infty)$.
- *First bound:* Construct smooth cutoffs $\chi_{\mathbf q}, \chi_{\tilde{\mathbf q}} \in S^{\mathrm{comp}}_{\sigma_{\mathrm{sep}}}(T^*M)$ equal to $1$ on the $\frac{c}{4} h^{\sigma_{\mathrm{sep}}}$-neighborhoods of $\mathcal V^+_{\mathbf q}, \mathcal V^+_{\tilde{\mathbf q}}$ (in $\{\frac{1}{4} \le |\xi|_g \le 4\}$) and supported in their $\frac{c}{3} h^{\sigma_{\mathrm{sep}}}$-neighborhoods. Then $\operatorname{supp}\chi_{\mathbf q} \cap \operatorname{supp}\chi_{\tilde{\mathbf q}} = \emptyset$, and since $\max(\delta_-, \sigma_{\mathrm{sep}}) \le 0.4706 < \frac{1}{2}$, the standard isotropic symbolic calculus $\Psi^{\mathrm{comp}}_{0.471+}(M)$ yields
$$
\operatorname{Op}_h(\chi_{\mathbf q})^* (A^-_{\mathbf v})^* A^-_{\mathbf v} \operatorname{Op}_h(\chi_{\tilde{\mathbf q}}) = O(h^\infty)_{L^2 \to L^2}.
$$
It remains only to show $\|(I - \operatorname{Op}_h(\chi_{\mathbf q})) A^+_{\mathbf q}\|_{L^2\to L^2} = O(h^\infty)$. By the Nonnenmacher–Zworski hyperbolic parametrix in dimension $d = 2n$ ([arXiv:1906.08923, Prop. 4.8], valid for any $N_1 \le C \log(1/h)$), decomposing any $f \in L^2$ via Fourier inversion reduces this to showing $\|\operatorname{Op}_h(1 - \chi_{\mathbf q})(e^{i\widetilde\Phi_{\mathbf q,\theta}/h} \tilde a_{\mathbf q,\theta,\mathbf N})\|_{L^2} = O(h^{\mathbf N})$, where $\widetilde{\mathscr L}_{\mathbf q,\theta} = \{(y, d\widetilde\Phi(y))\} \subset \mathcal V^+_{\mathbf q}$ and $\widetilde\Phi, \tilde a$ have uniformly $O(1)$ derivatives of all orders. In the oscillatory integral
$$
\operatorname{Op}_h(b)(e^{i\widetilde\Phi/h}\tilde a)(y) = (2\pi h)^{-2n} \iint e^{\frac{i}{h}(\langle y - y', \eta\rangle + \widetilde\Phi(y'))} b(y, \eta)\tilde a(y')\,dy'\,d\eta \qquad (b = 1 - \chi_{\mathbf q}),
$$
the phase $\Psi(y', \eta; y) = \langle y - y', \eta \rangle + \widetilde\Phi(y')$ satisfies $|\nabla_{y',\eta}\Psi| = (|d\widetilde\Phi(y') - \eta|^2 + |y - y'|^2)^{1/2} \ge c' h^{\sigma_{\mathrm{sep}}}$ everywhere on $\operatorname{supp}(b\tilde a)$, while $|\partial^\beta \Psi| = O(1)$ for $|\beta| \ge 2$ and $|\partial^\beta b| \le C_\beta h^{-\sigma_{\mathrm{sep}}|\beta|}$. Integrating by parts $N$ times with $L = |\nabla\Psi|^{-2}\nabla\Psi \cdot \nabla$ gains $h \cdot (h^{-\sigma_{\mathrm{sep}}})^2 = h^{1 - 2\sigma_{\mathrm{sep}}} \le h^{+0.05879}$ per step, yielding $O(h^{\mathbf N})$ for arbitrarily large $\mathbf N$. $\square$

By Lemma 3.2 and the Cotlar–Stein theorem (summing $O(h^\infty)$ over polynomially many clusters $R \le C h^{-(2n-1)\sigma}$ and words $Q^{N_1} \le C h^{-C_Q}$), Proposition 3.1 reduces to proving, for a single cluster $\mathcal Q = \mathcal Q_r$ centered at $\rho_0 := z_r \in W_s(\rho_e)$:
$$
\|A^-_{\mathbf v} A^+_{\mathcal Q}\|_{L^2(M) \to L^2(M)} \le C h^\beta.
\tag{3.2}
$$
We also note that $\|A^+_{\mathcal Q}\|_{L^2 \to L^2} \le C \log^3(1/h)$ by [arXiv:1906.08923, Lemma 4.5] (whose proof relies only on global Egorov up to $\tau/2 < \frac{1}{2}$ and the partition of unity $a_1 + \dots + a_Q \le 1$, valid in every dimension $d \ge 2$).

---

### Step 4: Block-by-Block Anisotropic Fourier Localization and Slow-Position Cotlar–Stein

Let $\varkappa = \varkappa_{\rho_0} : U_{\rho_0} \to V_{\rho_0} \subset T^*\mathbb{R}^{2n} \setminus 0$ be the $C^\infty$ homogeneous symplectomorphism of Theorem 1, and let $\mathcal B \in I^{\mathrm{comp}}_h(\varkappa)$, $\mathcal B' \in I^{\mathrm{comp}}_h(\varkappa^{-1})$ quantize $\varkappa$ near $\mathcal V^+_e \cap \{\frac{1}{4} \le |\xi|_g \le 4\}$. Set $Z_e \in \Psi^0_h(M)$ with $\operatorname{WF}_h(Z_e) \subset \mathcal V^+_e \cap \{\frac{1}{4} < |\xi|_g < 4\}$ and $A^+_{\mathcal Q} = Z_e A^+_{\mathcal Q} + O(h^\infty)$, so $A^-_{\mathbf v} A^+_{\mathcal Q} = A^-_{\mathbf v} Z_e \mathcal B' \mathcal B A^+_{\mathcal Q} + O(h^\infty)$.

Define the fast-dual cluster projection $\Omega^+ := \hat\eta_1(\varkappa(\mathcal V^+_{\mathcal Q} \cap S^*M))$ and set
$$
\gamma_{\mathrm{flat}} := \beta_{\mathrm{flat}}(\varepsilon)\,\sigma \ge 0.579219, \qquad r_k := \alpha_{\mathrm{hol}}\,\sigma \ge 0.439913.
$$
By Theorem 1(4)–(5), since $|Z(\tilde\rho) - z_r| \le 2 h^\sigma$ for all $\tilde\rho \in \mathcal V^+_{\mathcal Q} \cap S^*M$:
- $|\hat\eta'(\varkappa(\tilde\rho))| \le C_1 h^{r_k}$ and $|\hat\eta_1(\varkappa(\tilde\rho))| \le C_1 h^{r_k}$ for all $\tilde\rho \in \mathcal V^+_{\mathcal Q} \cap S^*M$;
- for each individual word $\mathbf q \in \mathcal Q$, let $\rho_{\mathbf q} \in \mathcal V^+_{\mathbf q} \cap S^*M$, $z_{\mathbf q} := Z(\rho_{\mathbf q}) \in W_s(\rho_e)$, and for any $\rho \in \mathcal V^+_{\mathbf q} \cap S^*M$ set $z := Z(\rho) \in W_s(\rho_e)$. By Theorem 1(5) centered at $z_r$, $|\hat\eta_1(\varkappa(\rho)) - \hat\eta_1(\varkappa(z))| \le C h^{\gamma_{\mathrm{flat}}}$ and $|\hat\eta_1(\varkappa(\rho_{\mathbf q})) - \hat\eta_1(\varkappa(z_{\mathbf q}))| \le C h^{\gamma_{\mathrm{flat}}}$. Moreover, in the Theorem 1 chart $\tilde\varkappa = \varkappa_{z_{\mathbf q}}$ centered at $z_{\mathbf q}$, $\mathcal V^+_{\mathbf q} \cap S^*M$ has $E^{ss}$-distance $O(e^{-(2-\varepsilon)N_1})$ and $E^{cs}$-distance $O(e^{-(1-\varepsilon)N_1})$ from $W_{0u}(z_{\mathbf q})$ (with $E^{cs} \subset \ker d\tilde\eta_1$ along $W_{0u}(z_{\mathbf q})$), giving $|\tilde\eta_1(\tilde\varkappa(\rho))| \le C h^{\frac{2-2\varepsilon}{2+\varepsilon}\tau} \ll h^{\gamma_{\mathrm{flat}}}$ and hence (by Theorem 1(5) for $\tilde\varkappa$, since $|z - z_{\mathbf q}| \le h^\sigma$) $|\tilde\eta_1(\tilde\varkappa(z))| \le C h^{\gamma_{\mathrm{flat}}}$. On the smooth leaf $W_s(\rho_e)$, the bundle $E^{cs} = (E^{uu})^\omega \cap TW_s$ is uniformly $C^{\alpha_{uu}}$ for every $\alpha_{uu} < \frac{1-2\varepsilon}{2+\varepsilon}$ (standard $C^\alpha$-section theorem: fiber contraction $e^{-(1-2\varepsilon)t}$ against backward base expansion $e^{(2+\varepsilon)t}$), so the angle between $\ker(d\tilde\eta_1|_{W_s}) = E^{cs}(z_{\mathbf q})$ and $\ker(d\hat\eta_1|_{W_s}) = E^{cs}(z_r)$ is $O(|z_{\mathbf q} - z_r|^{\alpha_{uu}}) = O(h^{\alpha_{uu}\sigma})$. Consequently $|\hat\eta_1(\varkappa(z)) - \hat\eta_1(\varkappa(z_{\mathbf q}))| \le C|\tilde\eta_1(\tilde\varkappa(z))| + C h^{\alpha_{uu}\sigma}|z - z_{\mathbf q}| + C|z - z_{\mathbf q}|^2 \le C h^{\gamma_{\mathrm{flat}}} + C h^{(1+\alpha_{uu})\sigma} \le C h^{\gamma_{\mathrm{flat}}}$ (since $1 + \frac{1-2\varepsilon}{2+\varepsilon} = \frac{3-\varepsilon}{2+\varepsilon} > \frac{4-3\varepsilon}{3} > \beta_{\mathrm{flat}}(\varepsilon)$ on $[0, \varepsilon_*]$); hence $\operatorname{diam} \Omega^+_{\mathbf q} \le C h^{\gamma_{\mathrm{flat}}}$.

Define the anisotropic frequency box
$$
\Upsilon^+ := \left\{(\hat\eta_1, \hat\eta', \hat\eta_d) \in \mathbb{R}^{2n} \;\middle|\; \frac{1}{4} \le \hat\eta_d \le 4,\; \frac{|\hat\eta'|}{\hat\eta_d} \le 2 C_1 h^{r_k},\; \frac{\hat\eta_1}{\hat\eta_d} \in \Omega^+(h^{\gamma_{\mathrm{flat}}})\right\}.
$$

**Lemma 4.1 (Block-by-Block Anisotropic Fourier Localization).**
$$
\mathcal B A^+_{\mathcal Q} = \mathbf{1}_{\Upsilon^+}(h D_{\hat y}) \mathcal B A^+_{\mathcal Q} + O(h^\infty)_{L^2(M) \to L^2(\mathbb{R}^{2n})}.
$$

*Proof.* Just as in [arXiv:1906.08923, Lemma 4.25], using the Nonnenmacher–Zworski parametrix ([arXiv:1906.08923, Prop. 4.8]), it suffices to show that for every $\mathbf q \in \mathcal Q$ and $\theta \in \operatorname{supp}\chi$ ($\theta_d \in [\frac{1}{4}, 4]$), the propagated Lagrangian state $u(\hat y) = e^{i\widetilde\Phi(\hat y)/h}\tilde a(\hat y)$ (with $\widetilde{\mathscr L}_{\mathbf q,\theta} = \{(\hat y, d\widetilde\Phi(\hat y))\} \subset \varkappa(\mathcal V^+_{\mathbf q} \cap p^{-1}(\theta_d))$ and $O(1)$ derivatives of all orders) satisfies
$$
\|\mathbf{1}_{\mathbb{R}^{2n} \setminus \Upsilon^+_{\mathbf q}}(h D_{\hat y}) u\|_{L^2(\mathbb{R}^{2n})} = O(h^{\mathbf N}).
$$
Because $\mathbf{1}_{\mathbb{R}^{2n} \setminus (I_1 \times I' \times I_d)} \le \mathbf{1}_{\mathbb{R} \setminus I_1}(hD_{\hat y_1}) + \mathbf{1}_{\mathbb{R}^{2n-2} \setminus I'}(hD_{\hat y'}) + \mathbf{1}_{\mathbb{R} \setminus I_d}(hD_{\hat y_d})$, we estimate each block separately using Fubini–Plancherel:
1. **$\hat y_d$-block (1D):** Since $\partial_{\hat y_d}\widetilde\Phi \equiv \theta_d \in [\frac{1}{4}, 4]$ is constant, [arXiv:1906.08923, Prop. 2.7] localizes $hD_{\hat y_d}$ to $|\hat\eta_d - \theta_d| \le c_0 h^{\gamma_{\mathrm{flat}}}$ up to $O(h^{\mathbf N})$.
2. **$\hat y_1$-block (1D):** Fix $(\hat y', \hat y_d)$ and set $u_{\hat y', \hat y_d}(\hat y_1) := e^{i\widetilde\Phi(\hat y_1, \hat y', \hat y_d)/h} \tilde a(\hat y_1, \hat y', \hat y_d)$. Its 1D frequency image $\{\partial_{\hat y_1}\widetilde\Phi\} \subset \theta_d \Omega^+_{\mathbf q}$ has diameter $\le C h^{\gamma_{\mathrm{flat}}}$ ($\gamma_{\mathrm{flat}} < 1$), independent of the wider spread in $\nabla_{\hat y'}\widetilde\Phi$ (by Landau–Kolmogorov interpolation against $O(1)$ derivatives of all orders, $|\partial_{\hat y_1}^{k+1}\widetilde\Phi| \le C_{k,\delta} h^{\gamma_{\mathrm{flat}} - \delta}$ for every $k \ge 1, \delta > 0$, which is why [arXiv:1906.08923, Prop. 2.7] applies for all $\gamma_{\mathrm{flat}} \in (0, 1)$, including $\gamma_{\mathrm{flat}} > \frac{1}{2}$). Applying [arXiv:1906.08923, Prop. 2.7] uniformly in $(\hat y', \hat y_d)$ and integrating over $(\hat y', \hat y_d)$ localizes $\hat\eta_1$ to $\theta_d \Omega^+_{\mathbf q}(\frac{1}{2}h^{\gamma_{\mathrm{flat}}})$ up to $O(h^{\mathbf N})$; combined with $|\hat\eta_d - \theta_d| \le c_0 h^{\gamma_{\mathrm{flat}}}$ and $|\Omega^+_{\mathbf q}| \le C h^{r_k} \ll 1$, this implies $\hat\eta_1 / \hat\eta_d \in \Omega^+_{\mathbf q}(h^{\gamma_{\mathrm{flat}}})$.
3. **$\hat y'$-block ($(2n-2)$D):** Fix $(\hat y_1, \hat y_d)$. The gradient image $\{\nabla_{\hat y'}\widetilde\Phi\}$ lies in $B(0, C_1 \theta_d h^{r_k})$ ($r_k < 1$). Applying [arXiv:1906.08923, Prop. 2.7] in $\mathbb{R}^{2n-2}_{\hat y'}$ and integrating over $(\hat y_1, \hat y_d)$ localizes $|\hat\eta'|/\hat\eta_d \le 2C_1 h^{r_k}$ up to $O(h^{\mathbf N})$. $\square$

Next, conjugate $A^-_{\mathbf v} Z_e$ by $\mathcal B, \mathcal B'$: by Egorov for FIOs on $\Psi^{\mathrm{comp}}_{\delta_- + 0}$,
$$
\mathcal B A^-_{\mathbf v} Z_e \mathcal B' = \operatorname{Op}_h(\tilde a^-_{\mathbf v}) + O(h^{1 - 2\delta_- -})_{L^2(\mathbb{R}^{2n}) \to L^2(\mathbb{R}^{2n})}, \qquad \tilde a^-_{\mathbf v} := (a^-_{\mathbf v} \sigma_h(Z_e)) \circ \varkappa^{-1} \in S^{\mathrm{comp}}_{\delta_- + 0}(T^*\mathbb{R}^{2n}).
$$
Write $\mathbf{1}_{\Upsilon^+}(hD_{\hat y}) = \chi_+^{\mathrm{fast}}(hD_{\hat y_1}, hD_{\hat y_d}) \chi_+^{\mathrm{slow}}(hD_{\hat y'}, hD_{\hat y_d}) \mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d}) \mathbf{1}_{\Upsilon^+}(hD_{\hat y})$, where:
- $\Upsilon^+_1 := \{(\hat\eta_1, \hat\eta_d) : \frac{1}{4} \le \hat\eta_d \le 4,\, \hat\eta_1/\hat\eta_d \in \Omega^+(h^{\gamma_{\mathrm{flat}}})\}$,
- $\chi_+^{\mathrm{slow}} \in S^{\mathrm{comp}}_{r_k}(\mathbb{R}^{2n-1})$ equals $1$ on $\{\frac{1}{4} \le \hat\eta_d \le 4,\, |\hat\eta'/\hat\eta_d| \le 2C_1 h^{r_k}\}$ and is supported in $\{\frac{1}{5} \le \hat\eta_d \le 5,\, |\hat\eta'/\hat\eta_d| \le 3C_1 h^{r_k}\}$,
- $\chi_+^{\mathrm{fast}} \in S^{\mathrm{comp}}_{r_k}(\mathbb{R}^2)$ equals $1$ on $\{\frac{1}{4} \le \hat\eta_d \le 4,\, |\hat\eta_1/\hat\eta_d| \le 2C_1 h^{r_k}\}$ and is supported in $\{\frac{1}{5} \le \hat\eta_d \le 5,\, |\hat\eta_1/\hat\eta_d| \le 3C_1 h^{r_k}\}$.

Since $\|A^+_{\mathcal Q}\| \le C\log^3(1/h)$ and $1 - 2\delta_- = 0.07 > 0$, proving (3.2) reduces to bounding $\|T\|_{L^2(\mathbb{R}^{2n}) \to L^2(\mathbb{R}^{2n})} \le C h^\beta$, where
$$
T := \operatorname{Op}_h(\tilde a^-_{\mathbf v})\,\chi_+^{\mathrm{fast}}(hD_{\hat y_1}, hD_{\hat y_d})\,\chi_+^{\mathrm{slow}}(hD_{\hat y'}, hD_{\hat y_d})\,\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d}).
$$

**Slow-position partition of unity in $\hat y'$ at scale $h^{\alpha_y}$ ($\alpha_y = \frac{93}{200} = 0.465 < \frac{1}{2}$):** Choose a smooth partition $\sum_{m=1}^M \psi_m(\hat y')^2 = 1$ on an $h^{\alpha_y}$-neighborhood of the $\hat y'$-projection of $\operatorname{supp} \tilde a^-_{\mathbf v}$ (so $T = \sum_{m=1}^M T_m + O(h^\infty)$) with $\operatorname{supp}\psi_m \subset B(\hat y'_m, 2h^{\alpha_y}) \subset \mathbb{R}^{2n-2}$, $|\partial^\beta_{\hat y'}\psi_m| \le C_\beta h^{-\alpha_y|\beta|}$, bounded overlap $\le C(n)$, and $M \le C h^{-(2n-2)\alpha_y}$. Put
$$
T_m := \operatorname{Op}_h(\tilde a^-_{\mathbf v})\,\psi_m(\hat y')^2\,\chi_+^{\mathrm{fast}}(hD_{\hat y_1}, hD_{\hat y_d})\,\chi_+^{\mathrm{slow}}(hD_{\hat y'}, hD_{\hat y_d})\,\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d}).
$$
Check Cotlar–Stein whenever $\operatorname{supp}\psi_m \cap \operatorname{supp}\psi_{m'} = \emptyset$:
1. $T_m^* T_{m'}$ contains $\psi_m(\hat y')^2 \operatorname{Op}_h(\tilde a^-_{\mathbf v})^* \operatorname{Op}_h(\tilde a^-_{\mathbf v}) \psi_{m'}(\hat y')^2$. Since $\tilde a^-_{\mathbf v} \in S^{\mathrm{comp}}_{\delta_- + 0}$ and $\psi_m \in S^{\mathrm{comp}}_{\alpha_y}$ both lie in the single isotropic calculus $S^{\mathrm{comp}}_{0.466}(\mathbb{R}^{2n})$ ($\max(\delta_-, \alpha_y) = 0.465 < \frac{1}{2}$ by Margins $\mathrm{I}_1, \mathrm{I}_{6a}$), disjoint supports give $T_m^* T_{m'} = O(h^\infty)$.
2. In $T_m T_{m'}^*$, the Fourier multipliers $\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d})$ and $\chi_+^{\mathrm{fast}}(hD_{\hat y_1}, hD_{\hat y_d})$ depend only on $(hD_{\hat y_1}, hD_{\hat y_d})$ and **commute identically** with $\psi_m(\hat y')^2$, $\psi_{m'}(\hat y')^2$, and $\chi_+^{\mathrm{slow}}(hD_{\hat y'}, hD_{\hat y_d})$. Pulling $\mathbf{1}_{\Upsilon^+_1}(\chi_+^{\mathrm{fast}})^2$ outside leaves $\psi_m(\hat y')^2 (\chi_+^{\mathrm{slow}}(hD_{\hat y'}, hD_{\hat y_d}))^2 \psi_{m'}(\hat y')^2$, where $\psi_m \in S^{\mathrm{comp}}_{\alpha_y}$ and $\chi_+^{\mathrm{slow}} \in S^{\mathrm{comp}}_{r_k}$ again lie in the single isotropic calculus $S^{\mathrm{comp}}_{0.466}(\mathbb{R}^{2n})$ ($r_k \le 0.455 < \frac{1}{2}$). Disjoint supports give $T_m T_{m'}^* = O(h^\infty)$.

By Cotlar–Stein, $\|T\|_{L^2\to L^2} \le C \max_m \|T_m\|_{L^2\to L^2} + O(h^\infty)$.

---

### Step 5: $W^{ss}$ and $W^{uu}$ Porosity and 1D Bourgain–Dyatlov FUP

Fix $m \in \{1, \dots, M\}$. Let $\mathcal V_1^\sharp, \mathcal V_2^\sharp$ be slight open conic fattenings of $\mathcal V_1, \mathcal V_2$ (at distance $C_1^{-1}$) whose complements in $S^*M$ remain $W^{uu}$-dense and $W^{ss}$-dense. By compactness of $S^*M$, there exist $L_0 \ge 1$ and $\delta_0 > 0$ such that every $W^{uu}$-segment and every $W^{ss}$-segment of length $L_0$ contains a subsegment of length $\delta_0$ disjoint from $\mathcal V_\ell^\sharp$ ($\ell = 1, 2$).

#### 5.1. Porosity of $\Omega^+$ along $W^{ss}$
Cover $W_{0u}(\rho_0) \cap \mathcal V^+_e$ by finitely many balls of radius $\frac{\varepsilon_1}{C_2}$ centered at $\rho_1, \dots, \rho_R \in W_{0u}(\rho_0)$ ($R = O(1)$ independent of $h$), and set $\Sigma^+_k := \{\rho \in \mathcal V^+_{\mathcal Q} \cap S^*M : d(\rho, \rho_k) \le \frac{\varepsilon_1}{C_2}\}$ so $\Omega^+ \subset \bigcup_{k=1}^R \Omega^+_k$ with $\Omega^+_k := \hat\eta_1(\varkappa(\Sigma^+_k))$.

For any $\rho \in \Sigma^+_k$, local product structure yields $\rho' \in W_{0u}(\rho) \cap W_s(\rho_k)$ with $d(\rho, \rho') \le \varepsilon_1$, so $\rho' \in \mathcal V^{\sharp+}_{\mathbf w}$ for all $1 \le j \le N_1$, $|\hat\eta_1(\varkappa(\rho)) - \hat\eta_1(\varkappa(\rho'))| \le C h^{\gamma_{\mathrm{flat}}}$ by Theorem 1(5), and $d(\rho', \rho_k) \le C |Z(\rho) - z_r|^{\alpha_{\mathrm{hol}}} \le C h^{r_k}$ by Theorem 1(4).

Inside the $C^\infty$ stable leaf $W_s(\rho_k)$, the 1D strong stable curve $\gamma^{ss}_k := W^{ss}(\rho_k)$ is $C^\infty$ and transverse to $E^{cs}(\rho_k) = T_{\rho_k}W_s(\rho_k) \cap \ker d\hat\eta_1$ (by Theorem 1(3)). Let $\rho'' \in \gamma^{ss}_k$ be the unique point with $\hat\eta_1(\varkappa(\rho'')) = \hat\eta_1(\varkappa(\rho'))$. Because both $\rho'$ and $\rho''$ lie in $W_s(\rho_k)$ within distance $C h^{r_k}$ of $\rho_k$ and satisfy $\hat\eta_1(\rho') - \hat\eta_1(\rho'') = 0$, the displacement $\rho' - \rho''$ lies in $E^{cs}(\rho_k) + O(h^{2r_k})$. Set
$$
N_1^{\mathrm{poro}} := \left\lfloor \frac{4}{5}\, r_k \log(1/h) \right\rfloor.
$$
By Margins $\mathrm{I}_{5a}, \mathrm{I}_{5b}, \mathrm{I}_{5c}$ (all strictly positive for all $\varepsilon \in [0, \varepsilon_*]$):
- $N_1^{\mathrm{poro}} < N_1$ (Margin $\mathrm{I}_{5a} \ge +0.1219$ globally);
- $E^{cs}$-growth over $1 \le j \le N_1^{\mathrm{poro}}$: $C h^{r_k} e^{(1+\varepsilon)N_1^{\mathrm{poro}}} \le C h^{\mathrm{I}_{5b}} \ll C_1^{-1}$ (Margin $\mathrm{I}_{5b} \ge +0.0821$);
- $E^{ss}$-growth including nonlinear quadratic $O(|\delta_{cs}|^2)$ forcing inside $W_s(\rho_k)$: $C h^{2r_k} e^{(2+4\varepsilon)N_1^{\mathrm{poro}}} \le C h^{\mathrm{I}_{5c}} \ll C_1^{-1}$ (Margin $\mathrm{I}_{5c} \ge +0.1525$).

Therefore $d(\varphi_{-j}(\rho'), \varphi_{-j}(\rho'')) \le C_1^{-1}$ for all $1 \le j \le N_1^{\mathrm{poro}}$, so $\rho'' \in \gamma^{ss}_k \cap \bigcap_{j=1}^{N_1^{\mathrm{poro}}} \varphi_j(\mathcal V^\sharp_{w_j})$. Since $\varphi_{-j}$ expands $W^{ss}$-segments at rate $\ge e^{(2-\varepsilon)j}$ (with bounded $C^2$ distortion along the $C^\infty$ 1D curve $\gamma^{ss}_k$), the image $\widetilde\Omega^+_k := \hat\eta_1(\varkappa(\gamma^{ss}_k \cap \bigcap_{j=1}^{N_1^{\mathrm{poro}}} \varphi_j(\mathcal V^\sharp_{w_j})))$ is $\frac{\nu}{2}$-porous on scales $C e^{-(2-\varepsilon)N_1^{\mathrm{poro}}} = C h^{\gamma_{\mathrm{poro}, +}}$ to $C^{-1}$, where $\gamma_{\mathrm{poro}, +} = \frac{4}{5}(2-\varepsilon)r_k \ge 0.6979 > \gamma_{\mathrm{flat}}$. Since $\Omega^+_k \subset \widetilde\Omega^+_k + [-C h^{\gamma_{\mathrm{flat}}}, C h^{\gamma_{\mathrm{flat}}}]$, Lemma 2.11 of [arXiv:1906.08923] implies that $\Omega^+_k(h^{\gamma_{\mathrm{flat}}})$ is $\frac{\nu}{6}$-porous on scales $C h^{\gamma_0^+}$ to $C^{-1}$ with
$$
\gamma_0^+ := \min(\gamma_{\mathrm{poro}, +},\, \gamma_{\mathrm{flat}}) = \gamma_{\mathrm{flat}} \ge 0.579219 \qquad (\varepsilon \in [0, \varepsilon_*]).
$$

#### 5.2. Porosity of $\Omega^-_m$ along $W^{uu}$ and insertion of $\chi_{-,m}(\hat y_1)$
Set $s_{\mathrm{cut}} := \min(\alpha_y, r_k) = r_k \ge 0.439913$, and let
$$
\widetilde\Upsilon^-_m := \hat y_1\!\left(\operatorname{supp}(\tilde a^-_{\mathbf v}) \cap \left\{|\hat y' - \hat y'_m| \le 2 h^{\alpha_y},\; \frac{|\hat\eta_1|}{\hat\eta_d} \le 3 C_1 h^{r_k},\; \frac{|\hat\eta'|}{\hat\eta_d} \le 3 C_1 h^{r_k},\; \frac{1}{5} \le \hat\eta_d \le 5\right\}\right).
$$
Cover $W_{0u}(\rho_0) \cap \mathcal V^+_e$ in $(\hat y_1, \hat y_d)$ by a finite $h$-independent net $\{(\hat y_{1,\ell}, \hat y_{d,\ell})\}_{\ell=1}^R$ of mesh $\frac{\varepsilon_1}{C_2}$, and set $\rho_{m,\ell} := \varkappa^{-1}(\hat y_{1,\ell}, \hat y'_m, \hat y_{d,\ell};\, 0, 0, 1) \in W_{0u}(\rho_0)$. By Theorem 1(3), the 1D $C^\infty$ fast unstable leaf $\gamma^{uu}_{m,\ell} := W^{uu}(\rho_{m,\ell}) \subset W_{0u}(\rho_0)$ is mapped by $\varkappa$ onto the straight line $\{(\hat y_1, \hat y'_m, \hat y_{d,\ell};\, 0, 0, 1)\}$.

For any $\rho \in \mathcal V^-_{\mathbf v} \cap \mathcal V^+_e \cap S^*M$ with $|\hat y'(\rho) - \hat y'_m| \le 2h^{\alpha_y}$ and $|\hat\eta(\rho)| \le 3C_1 h^{r_k}$:
1. Choose $\ell$ with $|\hat y_1(\rho) - \hat y_{1,\ell}| + |\hat y_d(\rho) - \hat y_{d,\ell}| \le \frac{\varepsilon_1}{C_2}$. Let $\rho' := W_s(\rho) \cap W_{0u}(\rho_0)$; then $d(\rho, \rho') \le C h^{r_k}$ and $d(\varphi_j(\rho), \varphi_j(\rho')) \le C h^{r_k} e^{-(1-\varepsilon)j} \ll C_1^{-1}$ for all $j \ge 0$, while $|\hat y'(\rho') - \hat y'_m| \le C h^{s_{\mathrm{cut}}}$.
2. Slide $\rho'$ along the flow by $|r_{\mathrm{flow}}| \le \frac{\varepsilon_1}{C_2}$ to $\rho_{\mathrm{proj}} \in W_{0u}(\rho_0) \cap \{\hat y_d = \hat y_{d,\ell}\}$, and choose $\rho'' \in \gamma^{uu}_{m,\ell}$ so that $\rho_{\mathrm{proj}} - \rho''$ lies in a smooth $(2n-2)$-disk tangent to $E^{cu}(\rho'')$ at $\rho''$. Then $d(\rho_{\mathrm{proj}}, \rho'') \le C h^{s_{\mathrm{cut}}}$ (so $|\hat y_1(\rho) - \hat y_1(\rho'')| \le C h^{s_{\mathrm{cut}}}$), and the $E^{uu}(\rho'')$-component of $\rho_{\mathrm{proj}} - \rho''$ is $O(h^{2 s_{\mathrm{cut}}})$.
3. Under forward flow $\varphi_j$ for $0 \le j \le N_0 - 1$ ($N_0 = \lfloor \frac{\delta_-}{2+\varepsilon}\log(1/h) \rfloor$):
   - $E^{cu}$-component grows by $\le C h^{s_{\mathrm{cut}}} e^{(1+\varepsilon)N_0} \le C h^{\mathrm{I}_{6b}} \ll C_1^{-1}$ (Margin $\mathrm{I}_{6b} \ge +0.2054$);
   - $E^{uu}$-component (including nonlinear quadratic $O(|\delta_{cu}|^2)$ forcing inside $W_{0u}(\rho_0)$) grows by $\le C h^{2 s_{\mathrm{cut}}} e^{(2+4\varepsilon)N_0} \le C h^{\mathrm{I}_{6c}} \ll C_1^{-1}$ (Margin $\mathrm{I}_{6c} \ge +0.4032$).

Thus $d(\varphi_j(\rho), \varphi_j(\rho'')) \le C_1^{-1}$ for all $0 \le j \le N_0 - 1$, so $\rho'' \in \gamma^{uu}_{m,\ell} \cap \mathcal V^{\sharp-}_{\mathbf v}$. Hence $\widetilde\Upsilon^-_m \subset \bigcup_{\ell=1}^R (\widetilde\Omega^-_{m,\ell} + [-C h^{s_{\mathrm{cut}}}, C h^{s_{\mathrm{cut}}}])$, where each $\widetilde\Omega^-_{m,\ell}$ is $\frac{\nu}{2}$-porous on scales $C e^{-(2-\varepsilon)N_0} = C h^{\gamma_{\mathrm{poro}, -}}$ to $C^{-1}$ ($\gamma_{\mathrm{poro}, -} = \frac{2-\varepsilon}{2+\varepsilon}\delta_- \ge 0.4573$). Setting $\Omega^-_{m,\ell} := \widetilde\Omega^-_{m,\ell}(2C h^{s_{\mathrm{cut}}})$ and $\Omega^-_m := \bigcup_{\ell=1}^R \Omega^-_{m,\ell}$, each of the $R = O(1)$ pieces $\Omega^-_{m,\ell}$ is $\frac{\nu}{6}$-porous on scales $C h^{\gamma_0^-}$ to $C^{-1}$ with
$$
\gamma_0^- := \min(\gamma_{\mathrm{poro}, -},\, s_{\mathrm{cut}}) = r_k \ge 0.439913 \qquad (\varepsilon \in [0, \varepsilon_*]).
$$
Choose $\chi_{-,m}(\hat y_1) \in S^{\mathrm{comp}}_{s_{\mathrm{cut}}}(\mathbb{R}; [0, 1])$ with $\chi_{-,m} = 1$ on $\widetilde\Upsilon^-_m$ (in fact on its $\frac{C}{2}h^{s_{\mathrm{cut}}}$-neighborhood) and $\operatorname{supp} \chi_{-,m} \subset \Omega^-_m$. Insert $1 = (1 - \chi_{-,m}(\hat y_1)) + \chi_{-,m}(\hat y_1)$ immediately to the left of $\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d})$ in $T_m$: since $\tilde a^-_{\mathbf v}, \psi_m^2, \chi_+^{\mathrm{fast}}, \chi_+^{\mathrm{slow}}, 1 - \chi_{-,m}$ all belong to $S^{\mathrm{comp}}_{0.466}(\mathbb{R}^{2n})$ and their symbol product vanishes identically, the $(1 - \chi_{-,m})$ term is $O(h^\infty)_{L^2\to L^2}$, leaving
$$
\|T_m\|_{L^2(\mathbb{R}^{2n}) \to L^2(\mathbb{R}^{2n})} \le C \|\chi_{-,m}(\hat y_1) \mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d})\|_{L^2(\mathbb{R}^{2n}) \to L^2(\mathbb{R}^{2n})} + O(h^\infty).
$$

#### 5.3. 1D Bourgain–Dyatlov FUP with strictly positive scale overlap
Conjugating by the partial Fourier transform in $(\hat y_1, \hat y_d)$ and taking the supremum over $\hat\eta_d \in [\frac{1}{4}, 4]$ (integrating $L^2$-norms over the unaffected $(\hat y', \hat\eta_d)$ variables, exactly as in [arXiv:1906.08923, Lemma 4.24] and [arXiv:2402.06477, Prop. 5.4]) gives
$$
\|\chi_{-,m}(\hat y_1)\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d})\|_{L^2(\mathbb{R}^{2n}) \to L^2(\mathbb{R}^{2n})}
\le \sum_{k, \ell = 1}^R \sup_{\hat\eta_d \in [\frac{1}{4}, 4]} \|\mathbf{1}_{\Omega^-_{m,\ell}} \mathcal F_h \mathbf{1}_{-\hat\eta_d \Omega^+_k(h^{\gamma_{\mathrm{flat}}})}\|_{L^2(\mathbb{R}) \to L^2(\mathbb{R})}.
$$
By Margin $\mathrm{I}_7$, for **every** $\varepsilon \in [0, \frac{1}{60}]$, the scale overlap is strictly positive:
$$
\gamma := \gamma_0^- + \gamma_0^+ - 1 \ge 0.439913 + 0.579219 - 1 = +0.019132 > 0.
$$
Applying the 1D Bourgain–Dyatlov fractal uncertainty principle on asymmetric scales [arXiv:1906.08923, Prop. 2.10] (with $\gamma_1^\pm = \frac{1}{4}\gamma$) yields an explicit polynomial decay $C h^{\frac{1}{2}\gamma \beta_0(\nu/6)}$ uniformly in $m, k, \ell$. Substituting back through Cotlar–Stein completes the proof of Proposition 3.1. $\square$

---

### Step 6: Controlled Words and Proofs of Theorems 2, 3, and 4

#### 6.1. Proof of Theorem 2 (Controlled vs. Uncontrolled Words)
Put $N_{\mathrm{tot}} := N_0 + N_1 = \lfloor \frac{\delta_- + \tau}{2+\varepsilon}\log(1/h) \rfloor$ and split $\mathcal W(N_{\mathrm{tot}}) = \{1, 2\}^{N_{\mathrm{tot}}}$ into $J = 10$ blocks of length $N_{\mathrm{sh}} \approx \frac{1}{10} N_{\mathrm{tot}} \approx \frac{\rho_{\mathrm{sh}}}{2+\varepsilon}\log(1/h)$ with $\rho_{\mathrm{sh}} = \frac{\delta_- + \tau}{10} = 0.1445$. Following [arXiv:2402.06477, §4.4] and [arXiv:1906.08923, §3.3], let $\mathcal Z := \{\mathbf w \in \{1, 2\}^{N_{\mathrm{sh}}} : F(\mathbf w) \ge \alpha_0\}$ be the controlled short words (where $F(\mathbf w)$ is the fraction of digits equal to $1$), let $\mathcal X$ be words of length $N_{\mathrm{tot}}$ with no block in $\mathcal Z$, and $\mathcal Y := \mathcal W(N_{\mathrm{tot}}) \setminus \mathcal X$.
- **Uncontrolled words $\mathcal X$:** For $\alpha_0 > 0$ small enough depending on $\beta$ in Proposition 3.1, Stirling's formula gives $\#\mathcal X \le C h^{-\beta/2}$, so $\|A_{\mathcal X}\|_{L^2 \to L^2} \le C h^{\beta/2}$.
- **Controlled words $\mathcal Y$:** For any $c : \{1, 2\}^{N_{\mathrm{sh}}} \to \mathbb{C}$ with $|c| \le 1$, there are $2^{N_{\mathrm{sh}}} \le h^{-\frac{\ln 2}{2+\varepsilon}\rho_{\mathrm{sh}}}$ summands, each in $S^{\mathrm{comp}}_{\rho_{\mathrm{sh}} + 0}(T^*M)$. By Margin $\mathrm{I}_8$, the effective symbol exponent satisfies $\rho_{\mathrm{sh,eff}} := \rho_{\mathrm{sh}}(1 + \frac{\ln 2}{2+\varepsilon}) \le 0.1951 < \frac{1}{2}$ (margin $+0.3049$). Hence $A_c = \operatorname{Op}_h(a_c) + O(h^{1 - 2\rho_{\mathrm{sh,eff}}-})$ lies in the standard isotropic calculus $\Psi^{\mathrm{comp}}_{0.196}(M)$ (requiring zero foliation regularity), and the sharp Gårding inequality [arXiv:1906.08923, §2.2] gives $\|A_{\mathcal Z} u\|_{L^2} \le \alpha_0^{-1}\|A_F u\|_{L^2} + C h^{0.30}\|u\|_{L^2}$. Combining with elliptic control of $A_1$ by $\operatorname{Op}_h(a)$ and $\|A(t)u\|_{L^2} \le \|Au\|_{L^2} + C|t|h^{-1}\|(-h^2\Delta_g - I)u\|_{L^2}$ yields the control estimate of Theorem 2(1).
- **Support-lamination dichotomy (Theorem 2(2)):** If $\mu$ is a semiclassical measure and $\mathcal U := S^*M \setminus \operatorname{supp}\mu$ were both $W^{uu}$-dense and $W^{ss}$-dense, then picking $a \in C_c^\infty(T^*M)$ with $\operatorname{supp} a \cap S^*M \subset \mathcal U$ and $\{a \neq 0\} \cap S^*M$ both $W^{uu}$- and $W^{ss}$-dense (as in [arXiv:2402.06477, §4.3]) would give $1 = \|u_j\|_{L^2} \le C\|\operatorname{Op}_{h_j}(a)u_j\|_{L^2} \to C(\int |a|^2 d\mu)^{1/2} = 0$, contradiction. Since $\operatorname{supp}\mu$ is closed and $\varphi_t$-invariant, failure of $W^{uu}$- or $W^{ss}$-density of $S^*M \setminus \operatorname{supp}\mu$ means some leaf $\widehat W^{uu}(\rho)$ or $\widehat W^{ss}(\rho)$ is disjoint from $S^*M \setminus \operatorname{supp}\mu$, hence $\overline{\bigcup_{t\in\mathbb{R}}\varphi_t(\widehat W^{uu}(\rho))} \subset \operatorname{supp}\mu$ or $\overline{\bigcup_{t\in\mathbb{R}}\varphi_t(\widehat W^{ss}(\rho))} \subset \operatorname{supp}\mu$. $\square$

#### 6.2. Proof of Theorem 3
Let $(M_0, g_0) = \Gamma \backslash \mathbb{CH}^n$ have no proper compact immersed totally geodesic complex submanifolds. By Ratner's theorem for $U^\pm$-orbits on $\Gamma \backslash \mathrm{SU}(n, 1)$ ([arXiv:2402.06477, Theorem 3.8 & Lemma 3.9]), for every $x_0 = \pi_\Gamma(g_0) \in \Gamma \backslash G$ we have $\overline{x_0 U^+} = x_0 L$ where $W_\ell \subset L' := (ur)^{-1}L(ur) \subset N_G(W_\ell) = W_\ell C_G(W_\ell)$ for some $1 \le \ell \le n$ and $u \in N^+, r \in R$. Right-multiplying the closed (hence compact) orbit $x_0 L$ by $ur$ gives the compact orbit $(x_0 ur) L'$ in $\Gamma \backslash G$ with uniform lattice $\Gamma \cap (g_0 ur)L'(g_0 ur)^{-1}$; because $C_G(W_\ell) \subset K$, we have $L' K = W_\ell K$, so its projection $\Sigma := \pi_K((x_0 L)(ur)) = \pi_K((x_0 ur) L') = \pi_K((x_0 ur) W_\ell)$ is a compact immersed totally geodesic complex submanifold of $M_0$ of complex dimension $\ell$ (cf. [arXiv:2402.06477, §3.3.2]). Having no proper such submanifolds forces $\ell = n$, i.e. $L = G$, so **every** global leaf $\widehat W^{uu}_{g_0}(\rho)$ and $\widehat W^{ss}_{g_0}(\rho)$ is dense in $S^*M_0$.

1. **Part (1):** Fix any nonempty open $\mathcal U \subset S^*M_0$. Choose a nonempty open subset $\mathcal U_1 \Subset \mathcal U$ at distance $\delta_1 > 0$ from $S^*M_0 \setminus \mathcal U$. By minimality of $W^{uu}_{g_0}, W^{ss}_{g_0}$ and compactness of $S^*M_0$, there exists $T(\mathcal U) < \infty$ such that every $W^{uu}_{g_0}$- and $W^{ss}_{g_0}$-segment of length $T(\mathcal U)$ intersects $\mathcal U_1$. By continuous dependence of strong unstable/stable manifolds on compact intervals of length $T(\mathcal U)$ under $C^3$ metric perturbations (Hirsch–Pugh–Shub) and persistence of the dominated splitting $(\star_\varepsilon)$ with $\varepsilon \le \frac{1}{60}$ on a $C^3$-neighborhood $\mathcal N_0$ of $g_0$, there is a $C^3$-open neighborhood $\mathcal N(\mathcal U) \subset \mathcal N_0$ of $g_0$ on which every $W^{uu}_g$- and $W^{ss}_g$-segment of length $T(\mathcal U)$ stays within $\delta_1/2$ of the corresponding $g_0$-segment, hence intersects $\mathcal U$. Thus $\mathcal U$ is both $W^{uu}_g$-dense and $W^{ss}_g$-dense, so Theorem 2(1) yields the control estimate and $\mu(\mathcal U) > 0$.
2. **Part (2):** Cover $S^*M_0$ by finitely many balls $B_1, \dots, B_K$ of radius $\delta/2$ and set $\mathcal N(\delta) := \bigcap_{j=1}^K \mathcal N(B_j)$, which is $C^3$-open around $g_0$. Every $\delta$-ball in $S^*M_0$ contains some $B_j$, hence has $\mu$-measure $> 0$.
3. **Part (3):** Let $g$ be **any** smooth negatively curved metric on $M_0$ satisfying $(\star_\varepsilon)$ with $\varepsilon \in [0, \frac{1}{60}]$ (in particular any $g \in \mathcal N_0$). Set $K := \operatorname{supp}(g - g_0) = \overline{\{x \in M_0 : g(x) \neq g_0(x)\}}$, let $W \subset M_0$ be any nonempty open set containing $K$, and suppose for contradiction that some semiclassical measure $\mu$ of $(M_0, g)$ satisfies $\mu(S^*W) = 0$. Since $S^*W$ is open, $\operatorname{supp}\mu \subset S^*(M_0 \setminus W)$. By Theorem 2(2), $\operatorname{supp}\mu$ contains a closed $\varphi_t^g$-invariant subset $\Lambda$ containing an entire global strong unstable leaf $\widehat W^{uu}_g(\rho_0)$ (or strong stable leaf $\widehat W^{ss}_g(\rho_0)$). Because $M_0 \setminus W$ lies inside the open set $M_0 \setminus K$ on which $g \equiv g_0$ identically, the unit cosphere bundles and geodesic vector fields $H_{p_g} = H_{p_{g_0}}$ agree identically on the open neighborhood $S^*(M_0 \setminus K) \supset \Lambda$. For every $q \in \widehat W^{uu}_g(\rho_0) \subset \Lambda$, $\varphi_t^g$-invariance of $\Lambda$ keeps both $\varphi_t^g(q)$ and $\varphi_t^g(\rho_0)$ inside $S^*(M_0 \setminus K)$ for all $t \in \mathbb{R}$, so $\varphi_t^{g_0}(q) = \varphi_t^g(q)$ and $\varphi_t^{g_0}(\rho_0) = \varphi_t^g(\rho_0)$ for all $t \in \mathbb{R}$. Because $g \equiv g_0$ on the open neighborhood $S^*(M_0 \setminus K)$ of the compact set $\Lambda$ (so $d_{g_0}$ and $d_g$ agree for sufficiently close points of $\Lambda$),
$$
\limsup_{t\to-\infty} \frac{1}{|t|}\log d_{g_0}\big(\varphi_t^{g_0}(q),\, \varphi_t^{g_0}(\rho_0)\big) \le -(2-\varepsilon) < -1.
$$
On the complex hyperbolic quotient $(M_0, g_0)$ (where lifting a local unstable horosphere to $\mathrm{Heis}^{2n-1} \cong \mathbb{C}^{n-1} \times \mathbb{R}$ shows $\varphi_{-s}^{g_0}(z', \tau) = (e^{-s}z', e^{-2s}\tau)$, so any nonzero $E^{cu}_{g_0}$-component decays only at rate $e^{-|t|}$), this forces $q \in \widehat W^{uu}_{g_0}(\rho_0)$, hence $\widehat W^{uu}_g(\rho_0) \subset \widehat W^{uu}_{g_0}(\rho_0)$. Since $\widehat W^{uu}_g(\rho_0)$ is a complete connected immersed $1$-manifold of infinite $g$-arclength ($= g_0$-arclength on $S^*(M_0 \setminus K)$) in both directions inside the $1$-manifold $\widehat W^{uu}_{g_0}(\rho_0) \cong \mathbb{R}$, we get $\widehat W^{uu}_g(\rho_0) = \widehat W^{uu}_{g_0}(\rho_0) \subset \Lambda \subset S^*(M_0 \setminus W)$, contradicting the density of $\widehat W^{uu}_{g_0}(\rho_0)$ in $S^*M_0$. (The $\widehat W^{ss}_g$ case is identical upon reversing time.) Finally, whenever $g \not\equiv g_0$ (so $K \neq \emptyset$), taking a decreasing sequence of open neighborhoods $W_k \downarrow K$ yields nonempty nested compact sets $\operatorname{supp}\mu \cap S^*\overline{W_k}$, whose intersection $\operatorname{supp}\mu \cap S^*K$ is therefore nonempty. $\square$

---

#### 6.3. Complete Proof of Theorem 4 (Exact Conformal Reduction, Matrix Riccati Barrier, and Invariant Cones)

We prove Theorem 4 in five self-contained steps, avoiding all random sampling and never equating pointwise Jacobi eigenvalues with dynamical expansion rates.

##### 6.3.1. Exact conformal curvature, scalar curvature, and 2-plane reduction
On $(\mathbb{B}^2_{\mathbb{C}}, g_0)$, the Bergman metric $g_0 = (1-r^2)^{-2}[(1-r^2)|dz|^2 + |\bar z \cdot dz|^2]$ ($r = |z| \in [0, 1)$) is $\mathrm{U}(2)$-invariant and Kähler with complex structure $J_0$ ($\nabla^{g_0} J_0 = 0$) and constant holomorphic sectional curvature $-4$. Along a radial ray, $d\rho = (1-r^2)^{-1}dr$, so the $g_0$-geodesic distance from $0$ is $\rho = \operatorname{artanh}(r)$ ($r = \tanh\rho$). At any $z \neq 0$, let $\{E_1, E_2, E_3, E_4\}$ be the $g_0$-orthonormal frame with $E_1 = \nabla^{g_0}\rho$ (radial), $E_2 = J_0 E_1$ (Hopf), and $E_3, E_4 = J_0 E_3 \in (\mathbb{C} E_1)^\perp$. In $\mathbb{CH}^2$ ($K_{g_0} \in [-4, -1]$), the shape operator of the geodesic sphere of radius $\rho$ is exact and diagonal:
$$
\nabla^{g_0, 2}\rho = \operatorname{diag}\big(0,\; 2\coth(2\rho),\; \coth(\rho),\; \coth(\rho)\big)
= \operatorname{diag}\!\left(0,\; \frac{1+r^2}{r},\; \frac{1}{r},\; \frac{1}{r}\right).
$$
For $g_\eta = e^{2f} g_0$ with radial $f(r) = F(\rho) = \eta \phi(u)$ ($u = r^2/r_0^2 \in [0, 1)$, $\phi(u) = e^{-1/(1-u)}$), the chain rule with $\frac{dr}{d\rho} = 1 - r^2$ gives
$$
\frac{du}{d\rho} = \frac{2r(1-r^2)}{r_0^2}, \qquad
\frac{d^2 u}{d\rho^2} = \frac{2(1-3r^2)(1-r^2)}{r_0^2}, \qquad
F'(\rho) = \eta \phi'(u)\frac{du}{d\rho}, \qquad
F''(\rho) = \eta\!\left(\phi''(u)\left(\frac{du}{d\rho}\right)^2 + \phi'(u)\frac{d^2 u}{d\rho^2}\right).
$$
Hence the $g_0$-symmetric endomorphism $A_f$ associated to $T_f := -\nabla^{g_0, 2} f + df \otimes df$ is **exactly diagonal** in $\{E_1, E_2, E_3, E_4\}$:
$$
A_f = \operatorname{diag}\big(\lambda_1(r),\; \lambda_2(r),\; \lambda_3(r),\; \lambda_3(r)\big),
$$
where (setting $\frac{F'(\rho)}{r} = \frac{2\eta(1-r^2)}{r_0^2}\phi'(u)$, regular at $r = 0$):
$$
\lambda_1(r) := -F''(\rho) + F'(\rho)^2, \qquad
\lambda_2(r) := -(1 + r^2)\frac{F'(\rho)}{r} \ge 0, \qquad
\lambda_3(r) := -\frac{F'(\rho)}{r} \ge 0.
\tag{6.1}
$$

By the standard conformal curvature transformation law for $g_\eta = e^{2f} g_0$, for **every** $g_0$-orthonormal pair $\{v, w\}$ spanning a $2$-plane $\Pi = v \wedge w \subset T_z \mathbb{B}^2_{\mathbb{C}}$:
$$
K_{g_\eta}(\Pi) = e^{-2f(r)} \Big(-1 - 3\langle w, J_0 v\rangle^2 + \langle v, A_f v\rangle + \langle w, A_f w\rangle - F'(\rho)^2\Big),
\tag{6.2}
$$
and summing (6.2) over ordered basis pairs yields the exact scalar curvature
$$
\mathrm{Scal}_{g_\eta}(r) = e^{-2f(r)}\Big(-24 - 6\big(F''(\rho) + (3 + r^2)\frac{F'(\rho)}{r}\big) - 6 F'(\rho)^2\Big).
$$
At $r = 0$, $F'(0) = 0$ and $F''(0) = \lim_{r\to 0}\frac{F'(\rho)}{r} = -\frac{2\eta e^{-1}}{r_0^2}$, so for every $\eta > 0$,
$$
\mathrm{Scal}_{g_\eta}(0) = e^{-2\eta e^{-1}}\!\left(-24 + \frac{48\eta e^{-1}}{r_0^2}\right) > -24 \equiv \mathrm{Scal}_{g_\eta}(r \ge r_0),
$$
which proves analytically that $d\,\mathrm{Scal}_{g_\eta} \not\equiv 0$ and hence $\nabla^{g_\eta}\mathrm{Rm}_{g_\eta} \not\equiv 0$ for every $\eta > 0$ (at $\eta = 2\times 10^{-4}$, $\mathrm{Scal}_{g_\eta}(0) \approx -23.97903 > -24$).

To maximize and minimize (6.2) over **all** tangent $2$-planes $\Pi \in \mathrm{Gr}_2(T_z \mathbb{B}^2_{\mathbb{C}})$ at fixed $r$, split $\Lambda^2 \mathbb{R}^4 = \Lambda^2_+ \oplus \Lambda^2_-$ into self-dual and anti-self-dual subspaces with orthonormal bases $e^\pm_1 = \frac{1}{\sqrt{2}}(E_1\wedge E_2 \pm E_3\wedge E_4)$, $e^\pm_2 = \frac{1}{\sqrt{2}}(E_1\wedge E_3 \mp E_2\wedge E_4)$, $e^\pm_3 = \frac{1}{\sqrt{2}}(E_1\wedge E_4 \pm E_2\wedge E_3)$. Every unit simple bivector $v \wedge w$ decomposes uniquely as $\frac{1}{\sqrt{2}}\sum_{a=1}^3 x_a e^+_a + \frac{1}{\sqrt{2}}\sum_{a=1}^3 y_a e^-_a$ with independent unit vectors $x, y \in S^2 \subset \mathbb{R}^3$, where $\langle w, J_0 v\rangle = x_1$ and
$$
\langle v, A_f v\rangle + \langle w, A_f w\rangle
= \frac{\lambda_1 + \lambda_2 + 2\lambda_3}{2} + d_1 x_1 y_1 + d_2 (x_2 y_2 + x_3 y_3),
\qquad d_1 := \frac{\lambda_1 + \lambda_2 - 2\lambda_3}{2}, \quad d_2 := \frac{\lambda_1 - \lambda_2}{2}.
$$
Maximizing/minimizing over $y \in S^2$ via Cauchy–Schwarz yields, with $t := x_1^2 \in [0, 1]$ and $c_0(r) := -1 + \frac{\lambda_1 + \lambda_2 + 2\lambda_3}{2} - F'(\rho)^2$:
$$
\begin{aligned}
K_{\min}(r) &= e^{-2f(r)} \min_{t\in[0,1]} \Big(c_0(r) - 3t - \sqrt{d_1^2 t + d_2^2(1-t)}\Big) \ge e^{-2f(r)}\!\left(c_0(r) - 3 - |d_1| - \frac{d_2^2}{12}\right), \\
K_{\max}(r) &= e^{-2f(r)} \max_{t\in[0,1]} \Big(c_0(r) - 3t + \sqrt{d_1^2 t + d_2^2(1-t)}\Big) \le e^{-2f(r)}\!\left(c_0(r) + |d_2| + \frac{d_1^2}{12}\right),
\end{aligned}
\tag{6.3}
$$
where the two universal inequalities follow immediately from $\sqrt{d_1^2 t + d_2^2(1-t)} \le |d_1|\sqrt{t} + |d_2|\sqrt{1-t}$ and $\max_{s\in[0,1]}(|d| s - 3s^2) \le d^2/12$.

##### 6.3.2. Exact moving-frame Jacobi operator blocks and covariant rotation rate
Because $g_\eta = e^{2f} g_0$ is conformal to $g_0$ and $\Gamma \subset \mathrm{SU}(2, 1)$ acts holomorphically, the complex structure $J_0$ descends globally to $M_0$ and remains **$g_\eta$-orthogonal**: $g_\eta(J_0 X, J_0 Y) = g_\eta(X, Y)$. Along any unit-speed $g_\eta$-geodesic $\gamma : \mathbb{R} \to M_0$, decompose the normal bundle $N_\gamma(t) = \dot\gamma(t)^{\perp_{g_\eta}}$ orthogonally as
$$
N_\gamma(t) = L_1(t) \oplus L_2(t), \qquad L_1(t) := \mathbb{R}\, e_1(t), \quad e_1(t) := J_0\dot\gamma(t), \quad L_2(t) := (\mathbb{C}\dot\gamma(t))^\perp,
$$
and transport a $g_\eta$-orthonormal basis $\{e_2(t), e_3(t)\}$ of $L_2(t)$ via the induced connection on $L_2(t)$ ($P_{L_2}(\nabla^{g_\eta}_{\dot\gamma} e_a) = 0$).

By the conformal Levi-Civita formula $\nabla^{g_\eta}_X Y - \nabla^{g_0}_X Y = (Xf)Y + (Yf)X - g_0(X, Y)\nabla^{g_0} f$, since $\nabla^{g_\eta}_{\dot\gamma}\dot\gamma = 0$, $\nabla^{g_0} J_0 = 0$, $g_0(\dot\gamma, J_0\dot\gamma) = 0$, and $g_0(\dot\gamma, \dot\gamma)\nabla^{g_0} f = e^{-2f}\nabla^{g_0} f = \nabla^{g_\eta} f$, we compute **exactly**:
$$
\nabla^{g_\eta}_{\dot\gamma}(J_0\dot\gamma)
= J_0\big(-2(\dot\gamma f)\dot\gamma + \nabla^{g_\eta} f\big) + (\dot\gamma f)J_0\dot\gamma + ((J_0\dot\gamma)f)\dot\gamma
= J_0\nabla^{g_\eta} f - g_\eta(J_0\nabla^{g_\eta} f, J_0\dot\gamma)J_0\dot\gamma - g_\eta(J_0\nabla^{g_\eta} f, \dot\gamma)\dot\gamma
= P_{L_2(t)}\big(J_0 \nabla^{g_\eta} f\big).
\tag{6.4}
$$
Hence the antisymmetric moving-frame connection matrix $\Omega(t)$ (satisfying $\nabla^{g_\eta}_{\dot\gamma} e_j = \sum_i \Omega_{ij} e_i$) has exact block form
$$
\Omega(t) = \begin{pmatrix} 0 & -\vec\omega(t)^T \\ \vec\omega(t) & 0 \end{pmatrix}, \qquad
|\vec\omega(t)| = \|P_{L_2(t)}(J_0\nabla^{g_\eta} f)\|_{g_\eta} \le \|\nabla^{g_\eta} f\|_{g_\eta} = e^{-f(r)}|F'(\rho)| \le \omega_{\max}.
$$

Polarizing (6.2) gives the exact symmetric positive-definite Jacobi curvature operator $K(t) := -\mathcal{R}_{g_\eta}(\dot\gamma(t))$ in $\{e_1(t), e_2(t), e_3(t)\}$: writing $v = e^f \dot\gamma = (v_1, v_2, v_3, v_4)$ in the $g_0$-orthonormal frame $\{E_1, E_2, E_3, E_4\}$ ($|v| = 1$, $q := v_1^2 + v_2^2 \in [0, 1]$), $e_1^{\mathrm{unit}} = J_0 v = (-v_2, v_1, -v_4, v_3)$, and choosing the explicit orthonormal basis $e_2^{\mathrm{unit}} = (-v_3, v_4, v_1, -v_2)$, $e_3^{\mathrm{unit}} = J_0 e_2^{\mathrm{unit}} = (-v_4, -v_3, v_2, v_1)$ of $(\mathbb{C} v)^\perp$, writing $A_f = \lambda_3 I_4 + \operatorname{diag}(\mu_1, \mu_2, 0, 0)$ ($\mu_1 = \lambda_1 - \lambda_3$, $\mu_2 = \lambda_2 - \lambda_3$) gives the **exact closed-form blocks** of $K(r, v) = \begin{pmatrix} k_{11} & b^T \\ b & K_{22} \end{pmatrix}$:
1. $k_{11}(r, v) = e^{-2f(r)}\big(4 + F'(\rho)^2 - 2\lambda_3 - (\lambda_1 + \lambda_2 - 2\lambda_3)q\big)$, linear in $q \in [0, 1]$, hence maximized/minimized over **all** $v \in S^3$ at $q \in \{0, 1\}$;
2. $\|b(r, v)\|_2 = e^{-2f(r)}\sqrt{(1 - q)(\mu_1^2 v_2^2 + \mu_2^2 v_1^2)}$, whose exact maximum over **all** $v \in S^3$ is $\frac{1}{2} e^{-2f(r)}\max(|\lambda_1 - \lambda_3|, |\lambda_2 - \lambda_3|)$ (attained at $q = \frac{1}{2}$);
3. Since the first two rows of $[e_2^{\mathrm{unit}}, e_3^{\mathrm{unit}}]$ are orthogonal of norm $\sqrt{1-q}$, the $2 \times 2$ block $K_{22}(r, v)$ has exact eigenvalues
   $$
   \kappa_1(r, v) = e^{-2f(r)}\big(1 + F'(\rho)^2 - \lambda_1 - \lambda_3 + (\lambda_1 - \lambda_2)v_2^2\big), \qquad
   \kappa_2(r, v) = e^{-2f(r)}\big(1 + F'(\rho)^2 - \lambda_2 - \lambda_3 + (\lambda_2 - \lambda_1)v_1^2\big),
   $$
   whose exact range over **all** $v \in S^3$ is $[\kappa_{\min}(r), \kappa_{\max}(r)]$ with $\kappa_{\min/\max}(r) = e^{-2f(r)}(1 + F'(\rho)^2 - \lambda_3 - \max/\min(\lambda_1, \lambda_2))$.
4. Letting $\kappa_- := \min(\kappa_1, \kappa_2) \le \kappa_+ := \max(\kappa_1, \kappa_2)$ be the ordered eigenvalues of $K_{22}(r, v)$ (with $k_{11} > \kappa_+$), Schur-complement eigenvalue interlacing for $K = \begin{pmatrix} k_{11} & b^T \\ b & K_{22} \end{pmatrix}$ implies that the three eigenvalues $\mu_{\mathrm{slow}, 1} \le \mu_{\mathrm{slow}, 2} < \mu_{\mathrm{fast}}$ of $K(r, v)$ satisfy globally
   $$
   k_{11} \le \mu_{\mathrm{fast}} \le k_{11} + \frac{\|b\|_2^2}{k_{11} - \kappa_+}, \qquad
   \kappa_- - \frac{\|b\|_2^2}{k_{11} - \kappa_+} \le \mu_{\mathrm{slow}, 1} \le \kappa_- \le \mu_{\mathrm{slow}, 2} \le \kappa_+.
   \tag{6.5}
   $$

##### 6.3.3. Global 1D bounds on $u \in [0, 1]$ (both hand-verifiable and interval-certified)
Substituting $s := (1 - u)^{-1} \in [1, \infty)$ gives $\phi(u) = e^{-s} \le e^{-1}$, $-\phi'(u) = s^2 e^{-s} \in [0, 4e^{-2}]$ (unique max at $s = 2$), and $\phi''(u) = (s^4 - 2s^3)e^{-s}$ (exact extrema at $s_\pm = 3 \pm \sqrt{3}$: $\phi'' \in [-0.41994, 2.54997]$). On $r \in [0, r_0]$ ($r_0 = 0.45 < 1/\sqrt{3}$), $0 \le \frac{du}{d\rho} \le \frac{2(1-r_0^2)}{r_0} = \frac{319}{90}$ and $0 < \frac{d^2 u}{d\rho^2} \le \frac{2}{r_0^2} = \frac{800}{81}$. At $\eta = 2 \times 10^{-4}$, these elementary calculus bounds yield immediately by hand (zero grid needed):
$$
\delta_1 := \sup |k_{11} - 4| \le 0.006408, \quad \delta_b := \sup \|b\|_2 \le 0.003739, \quad
\delta_2 := \sup \|K_{22} - I_2\|_{\mathrm{op}} \le 0.006408, \quad \omega_{\max} \le 0.000384.
$$
Sharper global bounds over the entire continuum $u \in [0, 1]$ are certified in `verify.py` Suite 3C using outward-rounded IEEE-754 interval arithmetic on $N = 20{,}000$ subintervals covering $[0, 0.99]$ combined with the exact monotonicity tail bound on $[0.99, 1]$ ($s \ge 100 \implies \phi \le e^{-100} < 4\times 10^{-44}$, $|\phi'| \le 10^4 e^{-100}$, $0 \le \phi'' \le 10^8 e^{-100} < 4\times 10^{-36}$, so all metric perturbations on $[0.99, 1]$ are $< 10^{-30}$):
$$
\begin{gathered}
K_{g_\eta}(\Pi) \in [-4.005135,\; -0.997815], \qquad
\sqrt{\mu_{\mathrm{fast}}} \in [1.999371,\; 2.001284], \qquad
\sqrt{\mu_{\mathrm{slow}}} \in [0.998905,\; 1.002590], \\
\delta_1 \le 5.13373 \times 10^{-3}, \quad \delta_b \le 2.88570 \times 10^{-3}, \quad
\delta_2 \le 5.18514 \times 10^{-3}, \quad \omega_{\max} \le 3.13885 \times 10^{-4}.
\end{gathered}
\tag{6.6}
$$

##### 6.3.4. Self-contained Matrix Riccati Barrier Lemma
In the moving frame $\{e_1(t), e_2(t), e_3(t)\}$, writing a perpendicular Jacobi field as $J(t) = x(t)\cdot e(t)$ and $\nabla^{g_\eta}_{\dot\gamma} J(t) = y(t)\cdot e(t)$ converts $\nabla^{g_\eta}_{\dot\gamma}\nabla^{g_\eta}_{\dot\gamma} J = K(t) J$ to $\dot x + \Omega x = y$, $\dot y + \Omega y = K x$. Hence the symmetric unstable Riccati operator $U(t)$ ($y = U x$) satisfies the exact block matrix Riccati ODE
$$
\dot U + U^2 + [\Omega, U] = K(t), \qquad [\Omega, U] = \Omega U - U \Omega.
\tag{6.7}
$$
Writing $U = \begin{pmatrix} 2 + \alpha & w^T \\ w & I_2 + E \end{pmatrix}$ and $K = \begin{pmatrix} 4 + \Delta_1 & b^T \\ b & I_2 + \Delta_2 \end{pmatrix}$ expands (6.7) into the exact block system:
$$
\begin{aligned}
\dot\alpha &= -4\alpha - \alpha^2 + \Delta_1 - |w|^2 + 2\vec\omega^T w, \\
\dot w     &= -(3 + \alpha) w - E w + b - (1 + \alpha)\vec\omega + E\vec\omega, \\
\dot E     &= -2 E - E^2 + \Delta_2 - w w^T - (\vec\omega w^T + w\vec\omega^T).
\end{aligned}
\tag{6.8}
$$

**Lemma 6.1 (Global Matrix Riccati Barrier).** Let $a_1, a_2 \in (0, 1)$ and $c > 0$ satisfy $a_2 + c < 1$ and the three strict barrier inequalities
$$
4 a_1 - a_1^2 > \delta_1 + c^2 + 2\omega_{\max} c, \qquad
(3 - a_1 - a_2) c > \delta_b + (1 + a_1 + a_2)\omega_{\max}, \qquad
2 a_2 - a_2^2 > \delta_2 + c^2 + 2\omega_{\max} c.
\tag{6.9}
$$
Then on every unit-speed $g_\eta$-geodesic $\gamma$, the unstable Riccati operator $U_{\mathrm{inst}}(t)$ lies in the compact convex box $\mathcal B(a_1, a_2, c) := \{|\alpha| \le a_1,\; |w| \le c,\; \|E\|_{\mathrm{op}} \le a_2\}$ for all $t \in \mathbb{R}$.

*Proof.* Fix $T > 0$ and let $U_T(t)$ solve (6.7) on $[-T, \infty)$ with $U_T(-T) = \operatorname{diag}(2, 1, 1) \in \operatorname{int}(\mathcal B)$. Suppose $U_T$ had a first exit time $t_1 > -T$ at which $U_T(t) \in \mathcal B$ on $[-T, t_1]$ and $U_T(t_1) \in \partial\mathcal B$:
- If $\alpha(t_1) = +a_1$, then $\dot\alpha(t_1) \ge 0$, contradicting (6.8)–(6.9): $\dot\alpha(t_1) \le -4 a_1 - a_1^2 + \delta_1 + 2\omega_{\max} c < 0$.
- If $\alpha(t_1) = -a_1$, then $\dot\alpha(t_1) \le 0$, contradicting $\dot\alpha(t_1) \ge 4 a_1 - a_1^2 - \delta_1 - c^2 - 2\omega_{\max} c > 0$.
- If $|w(t_1)| = c$, then $\langle w, \dot w\rangle|_{t_1} \ge 0$, contradicting $\langle w, \dot w\rangle|_{t_1} \le -(3 - a_1 - a_2)c^2 + (\delta_b + (1 + a_1 + a_2)\omega_{\max})c < 0$.
- If $\mu_{\max}(E(t_1)) = +a_2$, fix a unit eigenvector $v \in \mathbb{R}^2$ with $E(t_1) v = a_2 v$; then $g_v(t) := \langle v, E(t) v\rangle$ is smooth and satisfies $g_v(t) \le a_2 = g_v(t_1)$ on $[-T, t_1]$, forcing $\dot g_v(t_1) \ge 0$, contradicting $\dot g_v(t_1) = \langle v, \dot E(t_1) v\rangle \le -2a_2 - a_2^2 + \delta_2 + 2\omega_{\max} c < 0$.
- If $\mu_{\min}(E(t_1)) = -a_2$, picking $v$ with $E(t_1) v = -a_2 v$ gives $\dot g_v(t_1) \le 0$, contradicting $\dot g_v(t_1) \ge 2a_2 - a_2^2 - \delta_2 - c^2 - 2\omega_{\max} c > 0$.

Hence $U_T(t) \in \operatorname{int}(\mathcal B)$ for all $t \ge -T$. Moreover, every $U \in \mathcal B$ satisfies $\lambda_{\min}(U) \ge 1 - a_2 - c > 0$. For any $v_0 \in N_\gamma(0)$, let $Y_T(t)$ be the Jacobi field with $Y_T(0) = v_0$, $\nabla_{\dot\gamma} Y_T(0) = U_T(0) v_0$, and let $J_u(t)$ be the unstable Jacobi field with $J_u(0) = v_0$ ($\|J_u(-T)\|_{g_\eta} \to 0$). Since $\nabla_{\dot\gamma} Y_T = U_T Y_T$ on $[-T, 0]$, $\frac{d}{dt}\|Y_T\|_{g_\eta}^2 \ge 2(1 - a_2 - c)\|Y_T\|_{g_\eta}^2$ yields $\|Y_T(-T)\|_{g_\eta} \le e^{-(1 - a_2 - c)T}\|v_0\|_{g_\eta} \to 0$. The difference $Z_T := Y_T - J_u$ satisfies $Z_T(0) = 0$ and $\nabla_{\dot\gamma} Z_T(0) = (U_T(0) - U_{\mathrm{inst}}(0)) v_0$. Because $K_{g_\eta} \le -k_{\min} < 0$ ($k_{\min} = 0.9978$), $f(s) := \|Z_T(-s)\|_{g_\eta}$ obeys $f''(s) \ge k_{\min} f(s)$ whenever $f(s) > 0$, whence
$$
\frac{\sinh(\sqrt{k_{\min}}\,T)}{\sqrt{k_{\min}}}\|(U_T(0) - U_{\mathrm{inst}}(0)) v_0\|_{g_\eta}
\le \|Z_T(-T)\|_{g_\eta} \le \|Y_T(-T)\|_{g_\eta} + \|J_u(-T)\|_{g_\eta} \xrightarrow{T\to\infty} 0.
$$
Thus $U_T(0) \to U_{\mathrm{inst}}(0)$, and since $\mathcal B$ is closed, $U_{\mathrm{inst}}(0) \in \mathcal B$. $\square$

##### 6.3.5. Invariant Cones and Proof of $(\star_\varepsilon)$
**Lemma 6.2 (Invariant Cones & Global $(\star_\varepsilon)$ Estimate).** Under the hypotheses of Lemma 6.1, put $A := c + \omega_{\max}$ and $B := 1 - a_1 - a_2$, and suppose $\theta \in (0, 1)$ satisfies
$$
A\theta^2 - B\theta + A < 0 \qquad \text{and} \qquad B - 2A\theta > 0.
\tag{6.10}
$$
Then $(M_0, g_\eta)$ admits a unique continuous $d\varphi_t$-invariant dominated splitting $T(S^*M_0) = E_0 \oplus E^{uu} \oplus E^{cu} \oplus E^{cs} \oplus E^{ss}$ ($\dim E^{uu} = \dim E^{ss} = 1$, $\dim E^{cu} = \dim E^{cs} = 2$), and in the explicit adapted Riemannian metric $G_{\mathrm{ad}}$ on $S^*M_0$ (declaring $E_0, E^u, E^s$ orthogonal with $G_{\mathrm{ad}}(H_p, H_p) = 1$, $G_{\mathrm{ad}}|_{E^u} = \pi^* g_\eta|_{E^u}$, $G_{\mathrm{ad}}|_{E^s} = \pi^* g_\eta|_{E^s}$), $(\star_\varepsilon)$ holds globally for all $t \ge 0$ and $\rho \in S^*M_0$ with
$$
\varepsilon := \max\big(\varepsilon_{\mathrm{fast}},\, \varepsilon_{\mathrm{slow}}\big), \qquad
\varepsilon_{\mathrm{fast}} := a_1 + (1 + a_2)\theta^2 + 2c\,\theta, \qquad
\varepsilon_{\mathrm{slow}} := a_2 + (1 + a_1)\theta^2 + 2c\,\theta.
\tag{6.11}
$$

*Proof.* Every unstable Jacobi field $J(t) = (x_1(t), x'(t)) \cdot e(t)$ solves the first-order ODE $\dot x = (U_{\mathrm{inst}} - \Omega) x$:
$$
\dot x_1 = (2 + \alpha) x_1 + (w + \vec\omega)^T x', \qquad
\dot x'  = (w - \vec\omega) x_1 + (I_2 + E) x'.
$$
For the fast cone $\mathcal C^{uu}_\theta := \{|x'| \le \theta |x_1|\}$, on the boundary $|x'| = \theta|x_1| > 0$ the smooth quadratic form $\Phi_+ := |x'|^2 - \theta^2 x_1^2$ satisfies
$$
\frac{1}{2}\dot\Phi_+ \le \theta(A\theta^2 - B\theta + A) x_1^2 < 0,
$$
proving strict forward invariance of $\mathcal C^{uu}_\theta$. Any two projective slopes $p(t), q(t) \in \mathbb{R}^2$ ($p = x'/x_1$, $|p|, |q| \le \theta$) solve $\dot p = (w - \vec\omega) + (-(1+\alpha)I_2 + E)p - \langle w + \vec\omega, p\rangle p$, so $z := p - q$ satisfies $\frac{1}{2}\frac{d}{dt}|z|^2 \le -(B - 2A\theta)|z|^2$, contracting exponentially at uniform rate $\ge B - 2A\theta > 0$. Thus $E^{uu}(\rho) := \bigcap_{t \ge 0} d\varphi_t(\mathcal C^{uu}_\theta(\varphi_{-t}(\rho))) \subset \mathcal C^{uu}_\theta(\rho)$ is a unique, continuous, $d\varphi_t$-invariant 1D subbundle of $E^u$.

Symmetrically, on the boundary $|x_1| = \theta|x'| > 0$ of $\mathcal C^{cu}_\theta := \{|x_1| \le \theta |x'|\}$, $\Phi_- := x_1^2 - \theta^2 |x'|^2$ satisfies $\frac{1}{2}\dot\Phi_- \ge -\theta(A\theta^2 - B\theta + A)|x'|^2 > 0$, proving strict backward invariance of $\mathcal C^{cu}_\theta$. Two 2-plane graph slopes $\ell_1(s), \ell_2(s) \in \mathbb{R}^2$ ($x_1 = \langle\ell, x'\rangle$, $|\ell_i| \le \theta$) in backward time $s = -t$ satisfy $\frac{1}{2}\frac{d}{ds}|\ell_1 - \ell_2|^2 \le -(B - 2A\theta)|\ell_1 - \ell_2|^2$, yielding a unique, continuous, $d\varphi_t$-invariant 2D subbundle $E^{cu}(\rho) \subset \mathcal C^{cu}_\theta(\rho)$ with $E^u = E^{uu} \oplus E^{cu}$.

In the adapted metric $G_{\mathrm{ad}}$ (globally continuous on $S^*M_0$ since $d\pi|_{E^u}, d\pi|_{E^s}$ are isomorphisms in negative curvature, and uniformly $C^\infty$ along each leaf $W_{0u}, W_{0s}$ because $\pi$ and $g_\eta$ are $C^\infty$ on compact $S^*M_0$; moreover, for any $\delta > 0$, either the globally $C^\infty$ rescaled Sasaki metric $G_\kappa(v, v) = \|d\pi(v)\|_{g_\eta}^2 + \kappa \|K_{\mathrm{conn}}(v)\|_{g_\eta}^2$ as $\kappa \to 0^+$ or flow-mollification $G_{\mathrm{sm}} = \int_0^1 \chi(s)\varphi_s^* G_0\,ds$ of a $C^0$-close smooth metric yields a globally $C^\infty$ adapted metric satisfying $(\star_{\varepsilon + \delta})$), any nonzero $v \in E^{uu}(\rho)$ satisfies $\frac{d}{dt}\log|d\varphi_t(v)|_{G_{\mathrm{ad}}} = \frac{d}{dt}\log\|J(t)\|_{g_\eta} = \langle\hat x, U_{\mathrm{inst}} \hat x\rangle$ with $\hat x = (\cos\psi, \sin\psi\,\hat u)$, $|\tan\psi| \le \theta$:
$$
\big|\langle\hat x, U_{\mathrm{inst}}\hat x\rangle - 2\big|
= \big|\alpha\cos^2\psi - (1 - \langle\hat u, E\hat u\rangle)\sin^2\psi + \sin(2\psi)\langle w, \hat u\rangle\big|
\le a_1 + (1 + a_2)\theta^2 + 2c\,\theta = \varepsilon_{\mathrm{fast}}.
$$
Likewise, any nonzero $v \in E^{cu}(\rho)$ has $\hat x = (\sin\psi, \cos\psi\,\hat u)$, $|\tan\psi| \le \theta$, giving
$$
\big|\langle\hat x, U_{\mathrm{inst}}\hat x\rangle - 1\big|
= \big|\cos^2\psi\langle\hat u, E\hat u\rangle + (1 + \alpha)\sin^2\psi + \sin(2\psi)\langle w, \hat u\rangle\big|
\le a_2 + (1 + a_1)\theta^2 + 2c\,\theta = \varepsilon_{\mathrm{slow}}.
$$
Integrating from $0$ to $t \ge 0$ gives the $E^{uu}$ and $E^{cu}$ bounds in $(\star_\varepsilon)$. Finally, the smooth time-reversal involution $\tau(x, \xi) = (x, -\xi)$ satisfies $\tau \circ \varphi_t = \varphi_{-t} \circ \tau$, $d\tau(E^u) = E^s$, and preserves $G_{\mathrm{ad}}$ identically; setting $E^{ss} := d\tau(E^{uu})$ and $E^{cs} := d\tau(E^{cu})$ immediately yields the $E^{ss}$ and $E^{cs}$ contraction bounds in $(\star_\varepsilon)$ with the exact same $\varepsilon$. $\square$

##### 6.3.6. Completing the proof of Theorem 4
Applying Lemmas 6.1–6.2 to $(M_0, g_\eta)$ at $\eta = 2 \times 10^{-4}$, $r_0 = 0.45$:
- With the validated interval-arithmetic bounds (6.6), the explicit rational parameters $(a_1, a_2, c, \theta) = (0.00129,\; 0.00260,\; 0.00107,\; 0.00140)$ satisfy $a_2 + c = 0.00367 < 1$, all three barrier inequalities (6.9), and both cone conditions (6.10) with strictly positive certified margins (minimum margin $\ge +5.03 \times 10^{-6}$, cone contraction rate $B - 2A\theta \ge 0.9961$), yielding $\varepsilon_{\mathrm{fast}} \le 0.001295$, $\varepsilon_{\mathrm{slow}} \le 0.002605$, hence $(\star_\varepsilon)$ holds globally with **$\varepsilon = 0.00261 < \frac{1}{380} \ll \varepsilon_* = \frac{1}{60}$**.
- Even with the pure hand-verifiable elementary calculus bounds from §6.3.3 (no computer grid; also certifying $K_{g_\eta} \le -(1 - \delta_2 - \delta_b) < -0.98 < 0$), $(a_1, a_2, c, \theta) = (0.00161,\; 0.00322,\; 0.00138,\; 0.00180)$ satisfies $a_2 + c = 0.00460 < 1$ and (6.9)–(6.10) with margin $\ge +9.53 \times 10^{-6}$, proving $(\star_\varepsilon)$ globally with **$\varepsilon = 0.0033 < \frac{1}{300} \ll \frac{1}{60}$**.

Because $g_\eta \equiv g_0$ outside $|z| \le r_0$, choosing any compact arithmetic quotient $M_0 = \Gamma \backslash \mathbb{CH}^2$ without proper totally geodesic complex curves ([arXiv:2402.06477, Cor. 3.15], passing to a finite-index torsion-free subgroup if needed so that $\operatorname{inj}(M_0, g_0) > \operatorname{artanh}(r_0) \approx 0.4847$) yields a closed non-locally-symmetric negatively curved $4$-manifold $(M_0, g_\eta)$ whose hypotheses for **Theorems 1, 2, and 3(3)** are completely verified at $\eta = 2 \times 10^{-4}$. Finally, since $\|g_\eta - g_0\|_{C^3} = O(\eta) \to 0$ as $\eta \to 0^+$ while $\mathrm{Scal}_{g_\eta}(0) > -24$ for every $\eta > 0$, $(M_0, g_\eta)$ enters the neighborhoods $\mathcal N(\mathcal U)$ and $\mathcal N(\delta)$ of Theorem 3(1)–(2) for all sufficiently small $\eta > 0$. $\square$

---

## Verification

All analytical inequalities, symplectic/dynamical scaling laws, exact conformal tensor identities, global interval-arithmetic curvature/Jacobi/Riccati/cone bounds, direct 4D geodesic+Riccati ODE integrations, 1D FUP norms, and microlocal localization estimates in `SOLUTION.md` are independently verified by `verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; zero network calls; exit code **0**):

- **Suite 1 (Exact rational verification of all 12 margins on $\varepsilon \in [0, \frac{1}{60}]$):** Uses Python's `fractions.Fraction` across 101 rational points in $[0, \frac{1}{60}]$ plus algebraic monotonicity endpoint checks to verify strict positivity of $\mathrm{I}_1, \mathrm{I}_2, \mathrm{I}_3, \mathrm{I}_4, \mathrm{I}_{5a}, \mathrm{I}_{5b}, \mathrm{I}_{5c}, \mathrm{I}_{6a}, \mathrm{I}_{6b}, \mathrm{I}_{6c}, \mathrm{I}_7, \mathrm{I}_8$ (including the nonlinear quadratic-forcing factors $e^{(2+4\varepsilon)j}$ in $\mathrm{I}_{5c}$ and $\mathrm{I}_{6c}$) for $(\delta_-, \sigma, \tau, \alpha_y, J) = (\frac{93}{200}, \frac{91}{200}, \frac{49}{50}, \frac{93}{200}, 10)$.
- **Suite 2 (4D non-locally-symmetric symplectic Anosov test of Theorem 1):** Constructs a nonlinearly perturbed $\mathrm{Sp}(4, \mathbb{Z})$ map on $\mathbb{T}^4$ with 2:1 rate ratio, checks symplecticity ($2.12 \times 10^{-15}$), Lagrangian symmetry ($< 10^{-18}$), symplectic orthogonality ($|\omega(E^{uu}, E^{cs})| = 2.89 \times 10^{-18}$, $|\omega(E^{cu}, E^{ss})| = 1.38 \times 10^{-17}$), constructs the cocycle-normalized $\widehat\eta_1$ coordinate, and fits the empirical exponents of $|\widehat F_1(0, \zeta')|$ (`2.0507` vs theory $\approx 2$), $|\widehat F_1(\zeta_1, 0) - \zeta_1|$ (`1.5626` vs theory $\ge \frac{4}{3}$), mixed $|\widehat F_1(\zeta, \zeta) - \zeta|$ (`1.6379` vs theory $\ge \frac{4}{3}$), and holonomy regularity (`0.9997` vs theory $1 - O(\varepsilon)$).
- **Suite 3 (Rigorous global certification of Theorem 4 for $g_\eta$ on $\mathbb{B}^2_{\mathbb{C}} \to \Gamma \backslash \mathbb{CH}^2$):**
  - *Part 3A:* Independently cross-checks the exact closed-form conformal Jacobi operator against 4D finite-difference Riemann curvature tensors at $r = 0.264040, 0.403145$ (max error $1.93 \times 10^{-12}$), the Plücker 2-plane and Jacobi block algebraic identities over 2,000 random 2-planes/unit vectors (max error $1.78 \times 10^{-15}$), the exact covariant rotation identity $\nabla^{g_\eta}_{\dot\gamma}(J_0\dot\gamma) = P_{L_2}(J_0\nabla^{g_\eta} f)$ against 4D Christoffel symbols (error $7.24 \times 10^{-17}$), the analytic scalar curvature proof $\mathrm{Scal}_{g_\eta}(0) = -23.97903097 > -24$, and converged 4D FD $\|\nabla^{g_\eta}\mathrm{Rm}_{g_\eta}\|_{g_\eta} = 1.5532 \times 10^{-2}$ at $h = 2\times 10^{-3}$ and $h = 1\times 10^{-3}$.
  - *Part 3B:* Certifies the pure hand-verifiable elementary calculus bounds on $s = (1-u)^{-1} \ge 1$ (no grid), proving $(\star_\varepsilon)$ with $\varepsilon \le 0.003229 < 0.0033 \ll \frac{1}{60}$.
  - *Part 3C:* Runs outward-rounded IEEE-754 interval arithmetic (`math.nextafter` / `np.nextafter` with conservative ULP margins) over $N = 20{,}000$ subintervals covering $u \in [0, 0.99]$ merged directly with an explicit outward-rounded `IV` monotonicity tail enclosure on $[0.99, 1]$ and the exterior $u \ge 1$, certifying globally over ALL $z \in M_0$, ALL tangent 2-planes $\Pi$, and ALL unit vectors $v$: $K_{g_\eta} \in [-4.005135, -0.997815]$, fast Jacobi rates in $[1.999371, 2.001284]$, slow Jacobi rates in $[0.998905, 1.002590]$, and the Riccati barrier $(a_1, a_2, c, \theta) = (0.00129, 0.00260, 0.00107, 0.00140)$ proving $(\star_\varepsilon)$ with $\varepsilon \le 0.002605 < 0.00261 \ll \frac{1}{60}$.
  - *Part 3D:* Integrates actual 4D $g_\eta$-geodesics (via `DOP853`, `rtol=1e-11, atol=1e-13`) slicing through $r = 0.000, 0.264, 0.403$ along with the moving frame, the $3\times 3$ matrix Riccati ODE $\dot U + U^2 + [\Omega, U] = K(t)$, and the projective $E^{uu}$ slope ODE, confirming all trajectories stay strictly inside the proven Riccati box and invariant cone.
  - *Part 3E:* Computes the AKN09 entropy comparison using the rigorously certified $\varepsilon = 0.00261$.
- **Suite 4 (Direct 1D Bourgain–Dyatlov FUP SVD norms):** Computes singular values via direct SVD of $\mathbf{1}_{C_r} \mathcal F_{3^{-r}} \mathbf{1}_{C_r}$ ($r = 2, \dots, 7$) confirming polynomial decay ($\beta_0 \approx 0.08600 > 0$) and contrasts supercritical ($\gamma_- + \gamma_+ > 1$) against subcritical ($\gamma_- + \gamma_+ \le 1$) scales at $h = 3^{-7}$.
- **Suite 5 (Block-by-block anisotropic Fourier localization, Lemma 4.1):** Tests 1D partial FFT localization of a 2D curved Lagrangian state with $|\partial_{\hat y_1}\widetilde\Phi| \le 0.7 h^{0.58}$ and wider $|\partial_{\hat y_2}\widetilde\Phi| \sim h^{0.44}$, confirming accelerating super-polynomial decay (`p = 2.13 -> 2.52 -> 3.20`) down to $1.07 \times 10^{-9}$.
- **Suite 6 (Sharp $\sigma_{\mathrm{sep}} < \frac{1}{2}$ non-stationary phase test, Lemma 3.2):** Confirms accelerating super-polynomial decay of $\|\operatorname{Op}_h(1 - \chi_{\mathbf q})u\|_{L^2}$ for $\sigma_{\mathrm{sep}} = 0.35, 0.40 < \frac{1}{2}$ and breakdown (growth) for $\sigma_{\mathrm{sep}} = 0.55 > \frac{1}{2}$.

Actual output of `python3 -I -B -W error verify.py` (total runtime **1.23s**, exit code **0**, zero warnings):
```text
==============================================================================
SUITE 1: Exact rational verification of all proof inequalities
==============================================================================

--- eps = 0 (unperturbed CH^n limit) ---
  alpha_hol       = 0.999900  (9999/10000)
  beta_flat       = 1.333200
  gamma_flat      = 0.606606,  gamma_poro+ = 0.727927  =>  gamma_0+ = 0.606606
  gamma_poro-     = 0.465000,  s_cut       = 0.454954  =>  gamma_0- = 0.454954
  FUP sum         = 1.061560  (overlap = +0.061560)
  I1_exotic_Av (1/2 - delta_-)                : +0.035000
  I2_NZ09_parametrix (1 - tau)                : +0.020000
  I3_tube_in_cluster                          : +0.034951
  I4_faror_IBP (1/2 - sigma/alpha_hol)        : +0.044954
  I5a_poro_plus_time (N1 - N1_poro)           : +0.126036
  I5b_poro_plus_cs (r_k - (1+eps)*N1_poro)    : +0.090991
  I5c_poro_plus_ss_nl (2r_k-(2+4e)N1_poro)    : +0.181982
  I6a_ay_calculus (1/2 - alpha_y)             : +0.035000
  I6b_poro_minus_cu                           : +0.222454
  I6c_poro_minus_uu_nl                        : +0.444909
  I7_FUP_overlap (gamma_0^- + gamma_0^+ - 1)  : +0.061560
  I8_controlled_Garding (1/2 - rho_sh_eff)    : +0.304925

--- eps = 1/100 = 0.01 ---
  alpha_hol       = 0.980000  (1969799/2010000)
  beta_flat       = 1.296866
  gamma_flat      = 0.590074,  gamma_poro+ = 0.709872  =>  gamma_0+ = 0.590074
  gamma_poro-     = 0.460373,  s_cut       = 0.445900  =>  gamma_0- = 0.445900
  FUP sum         = 1.035974  (overlap = +0.035974)
  I1_exotic_Av (1/2 - delta_-)                : +0.035000
  I2_NZ09_parametrix (1 - tau)                : +0.020000
  I3_tube_in_cluster                          : +0.018033
  I4_faror_IBP (1/2 - sigma/alpha_hol)        : +0.035714
  I5a_poro_plus_time (N1 - N1_poro)           : +0.130842
  I5b_poro_plus_cs (r_k - (1+eps)*N1_poro)    : +0.085613
  I5c_poro_plus_ss_nl (2r_k-(2+4e)N1_poro)    : +0.164091
  I6a_ay_calculus (1/2 - alpha_y)             : +0.035000
  I6b_poro_minus_cu                           : +0.212243
  I6c_poro_minus_uu_nl                        : +0.419859
  I7_FUP_overlap (gamma_0^- + gamma_0^+ - 1)  : +0.035974
  I8_controlled_Garding (1/2 - rho_sh_eff)    : +0.305177

--- eps = 1/60 ~= 0.01667 (certified threshold eps_*) ---
  alpha_hol       = 0.966842  (1169879/1210000)
  beta_flat       = 1.273009
  gamma_flat      = 0.579219,  gamma_poro+ = 0.697996  =>  gamma_0+ = 0.579219
  gamma_poro-     = 0.457314,  s_cut       = 0.439913  =>  gamma_0- = 0.439913
  FUP sum         = 1.019132  (overlap = +0.019132)
  I1_exotic_Av (1/2 - delta_-)                : +0.035000
  I2_NZ09_parametrix (1 - tau)                : +0.020000
  I3_tube_in_cluster                          : +0.007007
  I4_faror_IBP (1/2 - sigma/alpha_hol)        : +0.029396
  I5a_poro_plus_time (N1 - N1_poro)           : +0.134020
  I5b_poro_plus_cs (r_k - (1+eps)*N1_poro)    : +0.082117
  I5c_poro_plus_ss_nl (2r_k-(2+4e)N1_poro)    : +0.152503
  I6a_ay_calculus (1/2 - alpha_y)             : +0.035000
  I6b_poro_minus_cu                           : +0.205492
  I6c_poro_minus_uu_nl                        : +0.403297
  I7_FUP_overlap (gamma_0^- + gamma_0^+ - 1)  : +0.019132
  I8_controlled_Garding (1/2 - rho_sh_eff)    : +0.305343

[PASS] Suite 1: All 12 exact rational margins > 0 on ALL eps in [0, 1/60] (worst margin = +0.007007, I5a global LB = +0.121987).

==============================================================================
SUITE 2: 4D non-locally-symmetric symplectic Anosov verification (Theorem 1)
==============================================================================
  Symplecticity error ||J^T Omega J - Omega|| = 2.120e-15
  Non-constancy ||DT(x0) - DT(x1)||           = 7.6589e-01 (variable cocycle)
  Lagrangian check |omega(E^u,E^u)|=0.00e+00, |omega(E^s,E^s)|=8.67e-19
  Invariance err: E^cu=1.14e-16, E^cs(exact orbit)=7.12e-16 (indep T^-1: 2.11e-10)
  Symplectic orthogonality |omega(E^uu,E^cs)|=2.89e-18, |omega(E^cu,E^ss)|=1.38e-17
  W^u convergence min dist at K=12: 1.367e-06, cocycle c_scale = 0.9837462236
  Pure slow |hat_F1(0, z2)|       : values=['5.32e-06', '6.91e-07', '4.94e-08', '5.23e-09', '4.58e-10'], fitted exp = 2.0507 (theory ~ 2.0)
  Pure fast |hat_F1(z1, 0) - z1|  : values=['4.48e-05', '2.14e-05', '4.95e-06', '7.81e-07', '9.28e-08'], fitted exp = 1.5626 (theory >= 4/3 = 1.333)
  Mixed     |hat_F1(z, z) - z|    : values=['1.02e-04', '2.95e-05', '5.85e-06', '8.63e-07', '9.78e-08'], fitted exp = 1.6379 (theory >= 4/3 = 1.333)
  Holonomy  ||Z_y(z1,0) - q0||    : fitted Holder exp = 0.9997 (theory ~ 1 - O(eps))
[PASS] Suite 2: 4D symplectic Anosov model confirms Theorem 1 & holonomy regularity.

==============================================================================
SUITE 3: Rigorous global certification of 4D perturbed CH^2 metric g_eta
==============================================================================

--- Part 3A: Cross-check exact conformal formulas vs 4D FD tensors ---
  Unperturbed CH^2 (eta=0) at x=[ 0.14  0.09 -0.07  0.05]: Jacobi eigs=[-4. -1. -1.  0.], ||nabla Rm||=3.75e-09
  Analytic non-symmetry: Scal(0) = -23.97903097 > -24 = Scal(r_0) => d(Scal) != 0 => nabla Rm != 0
  4D FD ||nabla Rm||_g at x=[ 0.14  0.09 -0.07  0.05]: 1.553219e-02 (h=2e-3) vs 1.553218e-02 (h=1e-3)
  Exact Jacobi formula vs 4D FD max err    : 1.93e-12
  Exact Plucker/block algebraic max err    : 1.78e-15
  Exact rotation formula vs 4D Christoffel : 7.24e-17

--- Part 3B: Pure closed-form elementary hand-verifiable bounds (no grid) ---
  Hand inputs : d1 <= 0.006408, db <= 0.003739, d2 <= 0.006408, omega <= 0.000384
  Hand barrier: a1=0.00161, a2=0.00322, c=0.00138, theta=0.00180 (min margin >= +9.53e-06 > 0)
  Hand PROVEN (*_eps): eps <= 0.003229 < 0.0033 << eps_* = 1/60 = 0.016667

--- Part 3C: Validated outward-rounded interval certification on u in [0, 1] ---
  Global K_g (ALL z, ALL 2-planes) : [-4.005135, -0.997815]  (raw: [-4.00513462, -0.99781594])
    extremal witnesses             : K = -4.00513301 at r=0.403145 (E1^E2), K = -0.99781609 at r=0.264040 (E1^E3)
  Global fast Jacobi sqrt(-lambda) : [1.999371, 2.001284]  (raw: [1.99937163, 2.00128371])
  Global slow Jacobi sqrt(-lambda) : [0.998905, 1.002590]  (raw: [0.99890599, 1.00258922]; witness max: 1.00258870 at r=0.403145)
  Global block bounds              : delta_1<=5.133722e-03, delta_b<=2.885694e-03, delta_2<=5.185139e-03, omega<=3.138848e-04
  Certified Riccati barrier        : a1=0.00129, a2=0.00260, c=0.00107, theta=0.00140
  Strict barrier/cone margins      : m1=+2.28e-05, m2=+5.04e-06, m3=+6.28e-06, cone=+1.07e-05, contract>=0.9961
  PROVEN GLOBAL (*_eps)            : eps_fast<=0.001295, eps_slow<=0.002605 => eps <= 0.002605 < 0.00261 << 1/60 = 0.016667

--- Part 3D: Direct 4D geodesic + matrix Riccati + Jacobi cone ODE integration ---
  Through r=0.000 : min|z|=0.0000 | |alpha|<=0.000520, |w|<=0.000000, ||E||<=0.000642, |p|<=0.000000, |rate_uu-2|<=0.000520
  Tangent r=0.264 : min|z|=0.2640 | |alpha|<=0.000434, |w|<=0.000093, ||E||<=0.000550, |p|<=0.000114, |rate_uu-2|<=0.000434
  Tangent r=0.403 : min|z|=0.4031 | |alpha|<=0.000297, |w|<=0.000432, ||E||<=0.000528, |p|<=0.000124, |rate_uu-2|<=0.000297

--- Part 3E: Comparison with AKN09 entropy bound (using certified eps = 0.00261) ---
  n=2 (d= 4, n+1=3 prime): AKN09 bound >= 0.9883 (unpert=1.0); cannot exclude open holes (e.g. closed CH^1 has h_top=2 > 0.99)
  n=4 (d= 8, n+1=5 prime): AKN09 bound >= 0.9726 (unpert=1.0); cannot exclude open holes (e.g. closed CH^1 has h_top=2 > 0.97)
  n=6 (d=12, n+1=7 prime): AKN09 bound >= 0.9569 (unpert=1.0); cannot exclude open holes (e.g. closed CH^1 has h_top=2 > 0.96)
[PASS] Suite 3: Global curvature, Jacobi rates, and Riccati/cone (*_eps) certified.

==============================================================================
SUITE 4: Direct 1D Bourgain-Dyatlov FUP decay & Prop. 2.10 rescaling
==============================================================================
  r=2 (h_tilde = 3^-2 = 0.111111, |C_r|=  4/   9): ||1_C F_{h_tilde} 1_C|| = 0.886645
  r=3 (h_tilde = 3^-3 = 0.037037, |C_r|=  8/  27): ||1_C F_{h_tilde} 1_C|| = 0.812040
  r=4 (h_tilde = 3^-4 = 0.012346, |C_r|= 16/  81): ||1_C F_{h_tilde} 1_C|| = 0.737060
  r=5 (h_tilde = 3^-5 = 0.004115, |C_r|= 32/ 243): ||1_C F_{h_tilde} 1_C|| = 0.670444
  r=6 (h_tilde = 3^-6 = 0.001372, |C_r|= 64/ 729): ||1_C F_{h_tilde} 1_C|| = 0.609422
  r=7 (h_tilde = 3^-7 = 0.000457, |C_r|=128/2187): ||1_C F_{h_tilde} 1_C|| = 0.554030
  Fitted FUP exponent beta_0 = 0.08600 > 0 (effective theorem exponent at eps_*=1/60: gamma*beta_0 = 0.00165)
  Fixed h = 3^-7, gamma_- = 3/7 (0.429): subcrit(sum=6/7)=1.00000, crit(sum=1)=1.00000, super(sum=9/7)=0.88445, super(sum=10/7)=0.81003
[PASS] Suite 4: 1D Bourgain-Dyatlov FUP decay & supercritical/subcritical transition confirmed.

==============================================================================
SUITE 5: Block-by-block anisotropic Fourier localization (Lemma 4.1)
==============================================================================
  h = 1/  64: h^0.58 = 0.08962, h^0.44 = 0.16043, ||1_{|eta1|>3 h^0.58}(hD_y1) u||_L2 = 5.719e-05
  h = 1/ 256: h^0.58 = 0.04011, h^0.44 = 0.08717, ||1_{|eta1|>3 h^0.58}(hD_y1) u||_L2 = 2.977e-06
  h = 1/1024: h^0.58 = 0.01795, h^0.44 = 0.04737, ||1_{|eta1|>3 h^0.58}(hD_y1) u||_L2 = 9.099e-08
  h = 1/4096: h^0.58 = 0.00803, h^0.44 = 0.02574, ||1_{|eta1|>3 h^0.58}(hD_y1) u||_L2 = 1.071e-09
  Local decay orders (h^p): p = 2.13 -> 2.52 -> 3.20 (accelerating => O(h^infty))
[PASS] Suite 5: Anisotropic 1D partial-FT localization achieves rapid super-polynomial decay.

==============================================================================
SUITE 6: Non-stationary phase decay for cluster separation h^{sigma_sep} < h^{1/2}
==============================================================================
  -- sigma_sep = 0.35 (1 - 2*sigma_sep = +0.30) --
    h = 1/  64: h^0.35 = 0.23326, ||Op_h(1-chi_q) u||_L2 = 6.358e-05
    h = 1/ 256: h^0.35 = 0.14359, ||Op_h(1-chi_q) u||_L2 = 6.872e-06
    h = 1/1024: h^0.35 = 0.08839, ||Op_h(1-chi_q) u||_L2 = 4.899e-07
    h = 1/4096: h^0.35 = 0.05441, ||Op_h(1-chi_q) u||_L2 = 1.791e-08
  -- sigma_sep = 0.40 (1 - 2*sigma_sep = +0.20) --
    h = 1/  64: h^0.40 = 0.18946, ||Op_h(1-chi_q) u||_L2 = 4.707e-04
    h = 1/ 256: h^0.40 = 0.10882, ||Op_h(1-chi_q) u||_L2 = 1.478e-04
    h = 1/1024: h^0.40 = 0.06250, ||Op_h(1-chi_q) u||_L2 = 3.993e-05
    h = 1/4096: h^0.40 = 0.03590, ||Op_h(1-chi_q) u||_L2 = 8.396e-06
  -- sigma_sep = 0.55 (1 - 2*sigma_sep = -0.10) --
    h = 1/  64: h^0.55 = 0.10153, ||Op_h(1-chi_q) u||_L2 = 1.738e-02
    h = 1/ 256: h^0.55 = 0.04737, ||Op_h(1-chi_q) u||_L2 = 2.767e-02
    h = 1/1024: h^0.55 = 0.02210, ||Op_h(1-chi_q) u||_L2 = 5.053e-02
    h = 1/4096: h^0.55 = 0.01031, ||Op_h(1-chi_q) u||_L2 = 8.020e-02
  sigma_sep = 0.35: local decay orders p = 1.60 -> 1.91 -> 2.39 (accelerating)
  sigma_sep = 0.40: local decay orders p = 0.84 -> 0.94 -> 1.12 (accelerating)
[PASS] Suite 6: Sharp sigma_sep < 1/2 threshold for Lemma 3.2 non-stationary phase confirmed.

==============================================================================
ALL 6 VERIFICATION SUITES PASSED in 1.23s (exit code 0).
==============================================================================
```

---

## Sources

Every source listed below was directly downloaded and opened during this work:

1. S. Dyatlov, *Macroscopic limits of chaotic eigenfunctions*, Proc. ICM 2022, [arXiv:2109.09053](https://arxiv.org/abs/2109.09053) (Sec. 4.2, Conjecture 4.5).
2. S. Dyatlov, L. Jin, S. Nonnenmacher, *Control of eigenfunctions on surfaces of variable curvature*, J. Amer. Math. Soc. 35 (2022), 361–465, [arXiv:1906.08923](https://arxiv.org/abs/1906.08923).
3. J. Athreya, S. Dyatlov, N. Miller, *Semiclassical measures for complex hyperbolic quotients*, [arXiv:2402.06477](https://arxiv.org/abs/2402.06477).
4. E. Kim, N. Miller, *Semiclassical Measures on Hyperbolic Manifolds*, [arXiv:2503.01528](https://arxiv.org/abs/2503.01528).
5. L. Jin, A. Zhang, H. Zhang, *Quantitative FUP and spectral gap for quasi-Fuchsian group*, [arXiv:2601.19663](https://arxiv.org/abs/2601.19663).
6. S. Nonnenmacher, *Quantum ergodicity and semiclassical measures: mathematical results*, [arXiv:2606.12098](https://arxiv.org/abs/2606.12098) (Sec. 5–6).
7. L. Jin, A. Zhang, H. Zhang, *Anisotropic 2D FUP and quantum open baker's map*, [arXiv:2606.23160](https://arxiv.org/abs/2606.23160) (Appendix C).
8. N. Anantharaman, H. Koch, S. Nonnenmacher, *Entropy of eigenfunctions*, [arXiv:0704.1564](https://arxiv.org/abs/0704.1564).
9. A. Cohen, *Fractal uncertainty in higher dimensions*, [arXiv:2305.05022](https://arxiv.org/abs/2305.05022).
10. A. Avila, S. Crovisier, A. Wilkinson, *Minimality of Strong Foliations of Anosov and Partially Hyperbolic Diffeomorphisms*, [arXiv:2504.01085](https://arxiv.org/abs/2504.01085).

---

## Comparison with known results

- **Earlier Physics Commons submissions:** GitHub issue search on `OpenRSI-Foundation/physics-commons` for `"[PC-5600]" in:title` returned issue **#12931** (the previous version of this submission); search for `PC-005600 in:title` returned 0 issues. This revised submission resolves both reviewer requests on issue `#12931` (replacing sampled curvature/Jacobi bounds with globally proved analytical + outward-rounded interval bounds over the entire support and all tangent 2-planes, proving $(\star_\varepsilon)$ rigorously via a self-contained matrix Riccati barrier and invariant cone argument, and separating conclusions explicitly verified at concrete $\eta = 2\times 10^{-4}$ from those holding for all sufficiently small $\eta > 0$).
- **Comparison with published literature:**

| Reference | Dimension $d$ | Curvature / Symmetry | Foliation regularity needed | Main support / control result |
| :--- | :--- | :--- | :--- | :--- |
| Dyatlov–Jin–Nonnenmacher [arXiv:1906.08923] | $d = 2$ | Variable negative curvature ($\nabla\mathrm{Rm} \not\equiv 0$) | $C^{1+\gamma}$ ($C^{3/2}$ via Hurder–Katok) | Control estimate & $\operatorname{supp}\mu = S^*M$ for all Anosov surfaces |
| Anantharaman–Koch–Nonnenmacher [arXiv:0704.1564] | All $d \ge 2$ | General negative curvature ($\nabla\mathrm{Rm} \not\equiv 0$) | None | $h_{\mathrm{KS}}(\mu) \ge |\int\log J^u\,d\mu| - \frac{d-1}{2}\lambda_{\max}$ ($\approx 1$ on perturbed $\mathbb{CH}^n$; cannot exclude open holes in $S^*M$) |
| Athreya–Dyatlov–Miller [arXiv:2402.06477] | $d = 2n \ge 4$ | **Locally symmetric** $\Gamma\backslash\mathbb{CH}^n$ ($\nabla\mathrm{Rm} \equiv 0$) | **$C^\infty$** ($L_s, L_u$ Lagrangian calculus $\operatorname{Op}_h^{L_s}, \operatorname{Op}_h^{L_u}$) | Control estimate for $V^\pm$-dense $a$; $\operatorname{supp}\mu \supset S^*\Sigma$ (complex totally geodesic); $\operatorname{supp}\mu = S^*M$ when none exist |
| Kim–Miller [arXiv:2503.01528] | $d \ge 3$ | **Locally symmetric** $\Gamma\backslash\mathbb{H}^d$ ($\nabla\mathrm{Rm} \equiv 0$) | **$C^\infty$** ($L_s, L_u$ Lagrangian calculus + Cohen FUP) | $\operatorname{supp}\mu \supset S^*\Sigma$ ($\dim\Sigma \ge 2$ totally geodesic); $\operatorname{supp}\mu = S^*M$ for $d=3$ without totally geodesic surfaces |
| Jin–Zhang–Zhang [arXiv:2601.19663] | $d \ge 3$ | Quantitative Cohen FUP / locally symmetric $\mathbb{H}^3$ | **$C^\infty$** (isotropic line porosity) | Explicit FUP exponents & quasi-Fuchsian spectral gap; restates higher-dimensional full support as open |
| **This work (Theorems 1–4)** | **$d = 2n \ge 4$** | **Non-locally-symmetric** ($\nabla\mathrm{Rm}_g \not\equiv 0$), $\varepsilon \in [0, \frac{1}{60}]$ around $\Gamma\backslash\mathbb{CH}^n$ | **Only Hölder $C^{1 - \frac{3\varepsilon}{2+\varepsilon}-} < C^1$** (no $C^\infty$ foliation calculus) | **First** FUP control estimate for $\nabla\mathrm{Rm}_g \not\equiv 0$ in $d \ge 3$; support contains a closed $W^{0uu}$ or $W^{0ss}$ lamination; unconditional $\mu(\mathcal U) > 0$ on arbitrary fixed open $\mathcal U \subset S^*M_0$, $\delta$-density of $\operatorname{supp}\mu$, $\mu(S^*W) > 0$ on any localized perturbation $W$, and a globally Riccati/cone-certified explicit $4$-manifold example |

**Precisely what is new:**
1. **Breaking the $C^{1+}$ barrier via anisotropic symplectic straightening (Theorem 1):** Whereas DJN22 [arXiv:1906.08923] required $C^{1+\gamma}$ regularity of $E^u$ (holding only in $d=2$ or under strict $1/4$-pinching), we exploit symplectic orthogonality $\omega(E^{uu}, E^{cs}) = 0$ and leafwise $C^\infty$ smoothness of $E^{uu}|_{W_{0u}(\rho_0)}$ to prove that a single $C^\infty$ cotangent lift $\Psi_1$ produces superlinear flatness $|\widehat F_1 - \zeta_1| \le C(|\zeta_1| + |\zeta'|)^{\beta_{\mathrm{flat}}(\varepsilon)}$ with $\beta_{\mathrm{flat}} \ge 1.273 > 1$ even though the full foliation $W_{0u}$ is only $C^{1 - \frac{3\varepsilon}{2+\varepsilon}-}$ (strictly below $C^1$).
2. **Eliminating the $C^\infty$ Lagrangian foliation calculus of ADM24 [arXiv:2402.06477]:** By combining standard isotropic mildly exotic calculus $\Psi^{\mathrm{comp}}_{\delta_- + 0}$ ($\delta_- = 0.465$), isotropic non-stationary phase almost-orthogonality at separation $\sigma_{\mathrm{sep}} \le 0.4706 < \frac{1}{2}$ (Lemma 3.2), Nonnenmacher–Zworski's hyperbolic parametrix up to $\tau = 0.98 < 1$, block-by-block anisotropic Fourier localization in $\hat y_1$ alone (Lemma 4.1), and a slow-position Cotlar–Stein partition $\psi_m(\hat y')$ at scale $h^{0.465}$ that commutes identically with $\mathbf{1}_{\Upsilon^+_1}(hD_{\hat y_1}, hD_{\hat y_d})$, we establish the semiclassical control estimate (Theorem 2) for all $\varepsilon \in [0, \frac{1}{60}]$ using only the 1D Bourgain–Dyatlov FUP with certified scale overlap $\gamma \ge +0.01913$.
3. **First open-set control, perturbation-region support, and globally certified non-locally-symmetric example in $d \ge 3$ (Theorems 3–4):** Using Ratner minimality of $W^{uu}_{g_0}, W^{ss}_{g_0}$ on arithmetic quotients $\Gamma \backslash \mathbb{CH}^n$ without proper totally geodesic complex submanifolds ($n + 1$ prime, $d = 4, 8, 12, \dots$), we obtain the first non-locally-symmetric closed negatively curved manifolds in dimensions $d \ge 4$ with open-set control, $\delta$-density, and perturbation-region support, together with an explicit $4$-manifold $(M_0, g_\eta)$ whose global sectional curvature, Jacobi bounds, and dynamical $(\star_\varepsilon)$ property ($\varepsilon \le 0.00261 \ll \frac{1}{60}$) are proved rigorously via exact conformal reduction, outward-rounded interval arithmetic, and a self-contained matrix Riccati barrier and invariant cone argument.
