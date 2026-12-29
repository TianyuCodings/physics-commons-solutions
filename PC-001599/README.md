# PC-1599: Finiteness of the Hofer-Zehnder capacity for unit disk cotangent bundles of closed orientable hyperbolic surfaces

# PC-001599 (`PC-1599`): Uniform Punctured Displacement-Energy Bounds and Refutation of the Hyperbolic-Billiards Infiniteness Strategy

## Result

The full finiteness question for $c_{\mathrm{HZ}}(D^*N, d\lambda)$ on closed, connected, orientable hyperbolic surfaces $(N, g)$ of genus $g \ge 2$ remains **open**. We establish three rigorous partial and negative structural results that sharply localize the problem to single cotangent fibers and settle in the negative the hyperbolic-billiards infiniteness strategy posed as an open question by J. Bimmermann in `arXiv:2602.12896` (Feb 2026):

1. **Theorem 1 (Radial-Stretch Exact Symplectic Embedding & Uniform Punctured Capacity Bound).** Let $(N, g)$ be any closed connected Riemannian manifold of non-positive sectional curvature ($K_g \le 0$) and dimension $n \ge 2$ (in particular, any closed orientable hyperbolic surface $(N, g)$ of genus $g \ge 2$, for which $\mathrm{inj}(N, g) = \frac{1}{2}\mathrm{sys}(N, g)$). For every point $x \in N$, every $0 < \varepsilon < r_0 < R < \mathrm{inj}(N, g)$, and every $\delta > 0$, there exists a global exact symplectomorphism $\Phi_\varepsilon \in \mathrm{Symp}_{\mathrm{ex}}(T^*N, d\lambda)$, isotopic to the identity, such that
   $$\Phi_\varepsilon\!\Big(D^*_1\big(N \setminus B_\varepsilon(x)\big)\Big) \;\subset\; D^*_{\frac{R - \varepsilon}{R - r_0} + \delta}\!\big(N \setminus B_{r_0}(x)\big).$$
   Consequently, there exists a finite constant $C(N, g) < \infty$, **independent of both $x \in N$ and $\varepsilon > 0$**, such that for every point $x \in N$ and every proper open subset $\Omega \subsetneq N$,
   $$c_{\mathrm{HZ}}(D^*\Omega, d\lambda) \;\le\; c_{\mathrm{HZ}}^\circ(D^*\Omega, T^*N) \;\le\; c_{\mathrm{HZ}}^\circ\!\big(D^*(N \setminus \{x\}),\, T^*N\big) \;\le\; e\!\big(D^*(N \setminus \{x\}),\, T^*N\big) \;\le\; C(N, g) < \infty,$$
   and for every monotone, conformal symplectic invariant $c$ continuous from inside (including $c_{\mathrm{HZ}}$, $c_{\mathrm{HZ}}^\circ(\cdot, T^*N)$, and $e(\cdot, T^*N)$), the sharp two-sided continuity squeeze holds for all $r_0 \in (0, \mathrm{inj}(N, g))$:
   $$\left(1 - \frac{r_0}{\mathrm{inj}(N, g)}\right) c\!\big(D^*_1(N \setminus \{x\})\big) \;\le\; c\!\big(D^*_1(N \setminus B_{r_0}(x))\big) \;\le\; c\!\big(D^*_1(N \setminus \{x\})\big).$$

2. **Corollary 1 (Negative Answer to Bimmermann's Hyperbolic Billiards Question in `arXiv:2602.12896`).** For every closed orientable hyperbolic surface $(N, g)$ and **every** proper open subset $\Omega \subsetneq N$ with smooth boundary (or with nonsmooth/slit boundary approximated from inside by smooth domains $\Omega_\delta \nearrow \Omega$, whether simply connected or multiply connected, including full-closure slit cuts $\overline{\Omega} = N$),
   $$\Omega\text{-}\mathrm{sys}(g) \;\le\; c_{\mathrm{HZ}}(D^*\Omega, d\lambda) \;\le\; C(N, g) < \infty.$$
   Hence **no** sequence of embedded billiard tables $\Omega_i \subset N$ can satisfy $\Omega_i\text{-}\mathrm{sys} \to \infty$. Moreover, any admissible Hamiltonian $H \in \mathcal{H}(D^*N)$ with $\max H > C(N, g)$ must have full base projection $\pi(\mathrm{supp}(H)) = N$, and the ambient $\pi_1$-sensitive capacity $c_{\mathrm{HZ}}^\circ(\cdot, T^*N)$ exhibits a discontinuous jump from $+\infty$ on $D^*N$ to $\le C(N, g) < \infty$ upon removing a single cotangent fiber $D^*_x N$.

3. **Theorem 2 (Explicit Quantitative Bounds for Regular $4g$-Gon Hyperbolic Surfaces and Universal Bolza Bound).** Let $\Sigma_g$ ($g \ge 2$) be the closed orientable hyperbolic surface obtained by opposite-side hyperbolic translation pairing of the regular hyperbolic $4g$-gon $P_{4g} \subset \mathbb{H}^2$ (inradius $R_{\mathrm{in}}(g) = \operatorname{arccosh}(\cot\frac{\pi}{4g}) = \mathrm{inj}(\Sigma_g) = \frac{1}{2}\mathrm{sys}(\Sigma_g)$, single vertex $x_v$). Using an explicit Beltrami–Klein linear function blended into Fermi normal coordinates across all $2g$ handles, we prove for every $g \ge 2$:
   $$2\,\mathrm{sys}(\Sigma_g) \;\le\; c_{\mathrm{HZ}}\!\big(D^*_1(\Sigma_g \setminus \{x_v\}),\, d\lambda\big) \;\le\; e\!\big(D^*_1(\Sigma_g \setminus \{x_v\}),\, T^*\Sigma_g\big) \;\le\; C_{\mathrm{vert}}(g),$$
   where
   $$C_{\mathrm{vert}}(g) \;:=\; \inf_{u \in (0, R_{\mathrm{in}})} \frac{4\,\tanh\!\big(\operatorname{arccosh}(\cosh R_{\mathrm{in}} \cosh u)\big)\,\cos\!\left(\frac{\pi}{4g}\right)}{\sin^2\!\left(\frac{\pi}{4g}\right)} \cdot \frac{\cosh^2 u}{u} \cdot R_{\mathrm{in}} \;<\; 8.9337\,\frac{\cos\!\left(\frac{\pi}{4g}\right)}{\sin^2\!\left(\frac{\pi}{4g}\right)}\, R_{\mathrm{in}}(g) \;=\; O(g^2 \ln g).$$
   In particular, for the **Bolza surface** $\Sigma_2$ ($\mathrm{sys}(\Sigma_2) = 2\operatorname{arccosh}(1 + \sqrt{2}) \approx 3.057142$), we obtain:
   - Lower bound: $c_{\mathrm{HZ}}(D^*_1 \Sigma_2) \ge c_{\mathrm{HZ}}(D^*_1(\Sigma_2 \setminus \{x_v\})) \ge 2\,\mathrm{sys}(\Sigma_2) \approx 6.114284$;
   - Vertex/Weierstrass puncture bound: $c_{\mathrm{HZ}}(D^*_1(\Sigma_2 \setminus \{w\})) \le e(D^*_1(\Sigma_2 \setminus \{w\}), T^*\Sigma_2) \le 81.6756$ for every Weierstrass point $w \in W$;
   - **Universal bound for every puncture $x \in \Sigma_2$ and every proper open $\Omega \subsetneq \Sigma_2$** (via the exact octahedral Weierstrass covering radius $d_{\mathrm{cov}} = \operatorname{arccosh}((1+\sqrt{2})/\sqrt{3}) \approx 0.860706 < R_{\mathrm{in}}$):
     $$\Omega\text{-}\mathrm{sys}(g) \;\le\; c_{\mathrm{HZ}}(D^*_1\Omega, d\lambda) \;\le\; e\!\big(D^*_1(\Sigma_2 \setminus \{x\}),\, T^*\Sigma_2\big) \;\le\; 324.6000.$$

## Claim

**partial result**

Specifically, this is a rigorous partial and negative structural contribution to PC-1599:
- It does **not** decide whether $c_{\mathrm{HZ}}(D^*N, d\lambda)$ is finite or infinite for closed orientable hyperbolic surfaces $(N, g)$.
- It **resolves in the negative** the open hyperbolic-billiards sub-question posed in `arXiv:2602.12896` (Bimmermann, Feb 2026) as a candidate strategy to prove $c_{\mathrm{HZ}}(D^*N, d\lambda) = \infty$.
- It **upgrades** the non-uniform finite-disk displaceability remark $c_{\mathrm{HZ}}(D^*(N \setminus D_\varepsilon)) < \infty$ ($\forall \varepsilon > 0$) of `arXiv:2602.12896` into a **uniform** exact symplectic embedding theorem and uniform punctured capacity bound $c_{\mathrm{HZ}}(D^*(N \setminus \{x\})) \le C(N, g) < \infty$ valid independently of both $\varepsilon > 0$ and $x \in N$, with explicit closed-form quantitative bounds on all regular $4g$-gon hyperbolic surfaces $\Sigma_g$ ($g \ge 2$) and a universal numerical bound $324.6000$ across all proper open subsets of the Bolza surface $\Sigma_2$.

## Which open part

In `arXiv:2602.12896` (*Open problems in billiards and quantitative symplectic geometry*, Feb 2026, contribution of Johanna Bimmermann), the open problem *"Does $c_{\mathrm{HZ}}(D^*N, d\lambda) < \infty$ hold for closed orientable hyperbolic surfaces?"* is accompanied by two specific open points directly addressed here:

1. **Bimmermann's Open Billiards Question (`arXiv:2602.12896`, Bimmermann section, p. 4):**
   > *"Is there a sequence of embedded billiard tables $\Omega_i \subset N$, $i \in \mathbb{N}$, such that $\Omega_i\text{-}\mathrm{sys} \to \infty$ as $i \to \infty$? A positive answer would, to the best of the author's knowledge, give the first example of a disk cotangent bundle with infinite Hofer–Zehnder capacity."*

   **Resolved completely (Answer: NO).** Every proper open subset $\Omega \subsetneq N$ satisfies $\Omega\text{-}\mathrm{sys}(g) \le c_{\mathrm{HZ}}(D^*\Omega, d\lambda) \le C(N, g) < \infty$ with a single constant $C(N, g)$ depending only on $(N, g)$.

2. **Uniformity as $\varepsilon \to 0$ in Punctured Displaceability (`arXiv:2602.12896`, Argument 2 for Finiteness):**
   Bimmermann observed that $c_{\mathrm{HZ}}(D^*(N \setminus D_\varepsilon), d\lambda) < \infty$ for each fixed $\varepsilon > 0$, leaving open whether the capacity diverges as $\varepsilon \to 0$ (which would have been necessary for embedded billiard tables to produce unbounded lower bounds). We prove that $e(D^*(N \setminus B_\varepsilon(x)), T^*N)$ and $c_{\mathrm{HZ}}(D^*(N \setminus B_\varepsilon(x)), d\lambda)$ remain uniformly bounded as $\varepsilon \to 0^+$, converge linearly in $r_0 / \mathrm{inj}(N, g)$ to the punctured capacity $c_{\mathrm{HZ}}(D^*(N \setminus \{x\})) \le C(N, g) < \infty$, and yield explicit numerical upper bounds on $\Sigma_g$ ($g \ge 2$).

What **remains open** is the global closed-surface question: whether filling in the final single cotangent fiber $D^*_x N$ keeps $c_{\mathrm{HZ}}(D^*N, d\lambda)$ finite or allows $c_{\mathrm{HZ}}(D^*N, d\lambda) = \infty$ (via globally supported Hamiltonians with $\pi(\mathrm{supp}(H)) = N$ whose fast orbits in all free homotopy classes are simultaneously suppressed).

## Derivation

### Conventions and Equivalence of Capacity Definitions

Let $(N, g)$ be a closed, connected, orientable smooth surface of genus $g \ge 2$ with a hyperbolic metric $g$ ($K_g \equiv -1$), canonical Liouville 1-form $\lambda = p\,dq$, symplectic form $\omega = d\lambda$ on $T^*N$, and radius-$a$ disk cotangent bundle $D^*_a N = \{(q, p) \in T^*N : \|p\|_g \le a\}$ (writing $D^*N := D^*_1 N$). For any open $U \subset T^*N$, let $\mathcal{H}(U)$ be the set of smooth functions $H \in C_c^\infty(\mathrm{int}(U), \mathbb{R}_{\ge 0})$ attaining $\max H$ on a nonempty open subset. Note two standard equivalences:
- Flipping $H \mapsto \max H - H$ reverses the Hamiltonian flow $X_{\max H - H} = -X_H$ while preserving all periods, so the compactly supported convention and the boundary-maximum convention ($H = 0$ on a nonempty open set, $H = \max H$ outside a compact subset of $\mathrm{int}(U)$) define the exact same invariant.
- Requiring no nonconstant periodic orbits of period $T < 1$ versus $T \le 1$ yields the same supremum: if $H$ has no nonconstant orbits with $T < 1$, then for every $\tau \in (0, 1)$, $\tau H$ has no nonconstant orbits with $T \le 1$, and $\tau \max H \to \max H$ as $\tau \to 1^-$.

For any subset $A \subset T^*N$, $c_{\mathrm{HZ}}(A)$ restricts to Hamiltonians with no fast nonconstant periodic orbits in any free homotopy class, while $c_{\mathrm{HZ}}^\circ(A, T^*N)$ restricts only to Hamiltonians with no fast nonconstant periodic orbits that are contractible in the ambient manifold $T^*N$. Clearly $c_{\mathrm{HZ}}(A) \le c_{\mathrm{HZ}}^\circ(A, T^*N)$. The Hofer displacement energy is $e(K, T^*N) = \inf\{\int_0^1 (\max H_t - \min H_t)\,dt : H \in C_c^\infty([0,1] \times T^*N),\; \phi_H^1(K) \cap K = \emptyset\}$ for compact $K \subset T^*N$, and $e(A, T^*N) = \sup\{e(K, T^*N) : K \subset A \text{ compact}\}$ for general $A \subset T^*N$.

Since $(T^*N, d\lambda)$ is a weakly exact (in fact exact) convex symplectic manifold exhausted by the Liouville domains $D^*_k N$ ($k \in \mathbb{N}$), the sharp $\pi_1$-sensitive energy-capacity inequality of Frauenfelder–Ginzburg–Schlenk (2005, Example 3, Remark 3, Theorem 1) and Sugimoto (2019, Theorem 2) holds without the simplicity restriction (P3):
$$c_{\mathrm{HZ}}(A) \;\le\; c_{\mathrm{HZ}}^\circ(A, T^*N) \;\le\; e(A, T^*N) \qquad \forall A \subset T^*N.$$

---

### Step 1: Proof of Theorem 1 (Radial-Stretch Exact Symplectic Embedding)

Fix a point $x \in N$, a radius $R \in (0, \mathrm{inj}(N, g))$, and $0 < \varepsilon < r_0 < R$. Because $(N, g)$ has non-positive sectional curvature ($K_g \le 0$), it has no conjugate points, so $\mathrm{inj}(N, g) = \frac{1}{2}\mathrm{sys}(N, g)$ and the exponential map $\exp_x: B_R(0) \subset T_x N \to B_R(x) \subset N$ is a diffeomorphism. In geodesic polar coordinates $(r, \theta) \in (0, R) \times S^{n-1}$ on $B_R(x) \setminus \{x\}$:
- For a hyperbolic surface ($n = 2$, $K_g \equiv -1$), $g = dr^2 + \sinh^2(r)\, d\theta^2$.
- For a general closed manifold with $K_g \le 0$ and $n \ge 2$, the Gauss lemma gives $g = dr^2 + g_r$, and by the Rauch comparison theorem the length of every Jacobi field $J$ along a radial geodesic with $J(0) = 0$ satisfies $\|J(\rho)\|_g \ge \frac{\rho}{r}\|J(r)\|_g \ge \|J(r)\|_g$ for all $\rho \ge r > 0$.

Fix any $\delta \in (0, \frac{R - r_0}{R - \varepsilon})$ and set
$$a \;:=\; \frac{R - r_0}{R - \varepsilon} - \delta \;\in\; (0, 1).$$
We explicitly construct a smooth function $u: [0, R] \to (0, \infty)$ as follows:
1. On $[\varepsilon, R]$, let $s: [\varepsilon, R] \to [0, 1]$ be a smooth non-decreasing transition function equal to $0$ on $[\varepsilon, r_1]$ and $1$ on $[r_2, R]$ (with $\varepsilon < r_1 < r_2 < R$), and set $u(r) = a + (1 - a) s(r)$. As the transition region $[r_1, r_2]$ varies within $(\varepsilon, R)$, $\int_\varepsilon^R u(r)\, dr = a(R - \varepsilon) + (1 - a)\int_\varepsilon^R s(r)\, dr$ sweeps continuously across the open interval $(a(R - \varepsilon), R - \varepsilon)$. Since $a(R - \varepsilon) = (R - r_0) - \delta(R - \varepsilon) < R - r_0 < R - \varepsilon$, by the Intermediate Value Theorem we may choose $[r_1, r_2] \subset (\varepsilon, R)$ so that $\int_\varepsilon^R u(r)\, dr = R - r_0$.
2. On $[0, \varepsilon]$, pick a smooth non-increasing bump $\tau: [0, \varepsilon] \to [0, 1]$ with $\tau \equiv 1$ on $[0, \varepsilon/4]$ and $\tau \equiv 0$ on $[3\varepsilon/4, \varepsilon]$, and set
   $$u(r) := a + (\kappa - a)\tau(r), \qquad \kappa := a + \frac{r_0 - a\varepsilon}{\int_0^\varepsilon \tau(t)\, dt}.$$
   Since $a < 1$ and $\varepsilon < r_0$, we have $r_0 - a\varepsilon > r_0 - \varepsilon > 0$, hence $\kappa > a > 0$ and $\int_0^\varepsilon u(r)\, dr = r_0$. Since $u \equiv a$ on $[3\varepsilon/4, r_1]$, $u$ is $C^\infty$ on $[0, R]$.

Define $\rho(r) := \int_0^r u(t)\, dt$ on $[0, R]$. Then:
- $\rho \in C^\infty([0, R])$ is strictly increasing with $\rho(0) = 0$, $\rho(\varepsilon) = r_0$, $\rho(R) = R$;
- $\rho(r) = \kappa r$ on $[0, \varepsilon/4]$ and $\rho(r) = r$ on $[r_2, R]$;
- For all $r \in [\varepsilon, R]$, $a \le \rho'(r) \le 1$, and consequently
  $$\rho(r) - r = \int_r^R \big(1 - \rho'(t)\big)\, dt \ge 0 \implies \rho(r) \ge r.$$

Define $\psi_\varepsilon: N \to N$ to be $\mathrm{id}_N$ outside $B_R(x)$ and $\psi_\varepsilon(r, \theta) = (\rho(r), \theta)$ on $B_R(x)$. Because $\psi_\varepsilon$ is linear ($\kappa\,\mathrm{id}$) in geodesic normal coordinates near $x$ and equals $\mathrm{id}$ on $B_R(x) \setminus B_{r_2}(x)$, $\psi_\varepsilon$ is a global $C^\infty$ diffeomorphism of $N$ smoothly isotopic to $\mathrm{id}_N$ (via convex interpolation $(1 - t)r + t\rho(r)$).

Let $\Phi_\varepsilon: T^*N \to T^*N$ be the cotangent lift of $\psi_\varepsilon$:
$$\Phi_\varepsilon(q, p) := \Big(\psi_\varepsilon(q),\; p \circ D\psi_\varepsilon(q)^{-1}\Big).$$
A direct calculation shows $\Phi_\varepsilon^*\lambda = \lambda$, so $\Phi_\varepsilon \in \mathrm{Symp}_{\mathrm{ex}}(T^*N, d\lambda)$ is a global exact symplectomorphism isotopic to the identity. Now let $(q, p) \in D^*_1(N \setminus B_\varepsilon(x))$. Then $\psi_\varepsilon(q) \in N \setminus B_{r_0}(x)$, and:
- If $q \notin B_R(x)$, $D\psi_\varepsilon(q) = \mathrm{id}$, so $\|p \circ D\psi_\varepsilon(q)^{-1}\|_g = \|p\|_g \le 1 < 1/a$.
- If $q = (r, \theta) \in B_R(x) \setminus B_\varepsilon(x)$ and $q' = (\rho(r), \theta)$, then in the radial-tangential orthogonal splitting, $D\psi_\varepsilon(q)$ multiplies the unit radial vector by $\rho'(r) \ge a$ and stretches every unit tangential vector by $\frac{\sinh \rho(r)}{\sinh r} \ge 1$ (for $K_g \equiv -1$, or $\ge \rho(r)/r \ge 1$ for general $K_g \le 0$ by Rauch comparison). Therefore the inverse differential operator norm satisfies
  $$\big\|D\psi_\varepsilon(q)^{-1}\big\|_{\mathrm{op}} = \max\!\left(\frac{1}{\rho'(r)},\; \frac{\sinh r}{\sinh \rho(r)}\right) \;\le\; \frac{1}{a},$$
  and hence
  $$\big\|p \circ D\psi_\varepsilon(q)^{-1}\big\|_{g, q'} \;\le\; \|p\|_{g, q} \cdot \big\|D\psi_\varepsilon(q)^{-1}\big\|_{\mathrm{op}} \;\le\; \frac{1}{a}.$$

Thus $\Phi_\varepsilon(D^*_1(N \setminus B_\varepsilon(x))) \subset D^*_{1/a}(N \setminus B_{r_0}(x))$. Since $1/a \to \frac{R - \varepsilon}{R - r_0}$ as $\delta \to 0^+$, this proves the exact symplectic embedding in Theorem 1.

#### Deduction of the Universal Scaling Inequality and Uniform Bound $C(N, g) < \infty$

Let $c$ be any monotone, conformal symplectic invariant ($c(D^*_\lambda U, d\lambda) = \lambda\, c(D^*_1 U, d\lambda)$ via fiber dilation $(q, p) \mapsto (q, \lambda p)$) that is continuous from inside ($c(U) = \sup_{K \subset U\text{ compact}} c(K)$). Every compact $K \subset D^*_1(N \setminus \{x\})$ has compact base projection $\pi(K) \subset N \setminus \{x\}$, so $d_g(x, \pi(K)) > 0$ and $K \subset D^*_1(N \setminus B_\varepsilon(x))$ for small $\varepsilon > 0$. Applying $\Phi_\varepsilon$, monotonicity, conformality, and letting $\delta \to 0^+$ and $R \to \mathrm{inj}(N, g)^-$ yields, for every $r_0 \in (0, \mathrm{inj}(N, g))$,
$$c\!\big(D^*_1(N \setminus \{x\}),\, d\lambda\big) \;\le\; \frac{\mathrm{inj}(N, g)}{\mathrm{inj}(N, g) - r_0}\, c\!\big(D^*_1(N \setminus B_{r_0}(x)),\, d\lambda\big),$$
which combined with the trivial inclusion $D^*_1(N \setminus B_{r_0}(x)) \subset D^*_1(N \setminus \{x\})$ gives the two-sided squeeze in Theorem 1.

To bound $e(D^*_1(N \setminus B_{r_0}(x)), T^*N)$ explicitly and uniformly in $x \in N$:
1. **Fiberwise vertical displacement lemma:** Suppose $f \in C^\infty(N)$ satisfies $\mathrm{Crit}(f) \subset B_{r_0}(x)$ with $c_0 := \min_{q \in N \setminus B_{r_0}(x)} \|df(q)\|_g > 0$. Shifting $f$ by a constant so that $\min_N f = 0$ and $\max_N f = \mathrm{osc}_N(f)$, set $\beta := (2 + \eta)/c_0$ ($\eta > 0$) and $R_{\max} := 2 + \beta \max_N \|df\|_g$. Choose a smooth cutoff $\chi: [0, \infty) \to [0, 1]$ with $\chi \equiv 1$ on $[0, R_{\max}]$ and $\chi \equiv 0$ on $[R_{\max} + 1, \infty)$, and define $K(q, p) := \chi(\|p\|_g)\,\beta\, f(q) \in C_c^\infty(T^*N)$. For every $(q, p) \in D^*_1(N \setminus B_{r_0}(x))$ and $t \in [0, 1]$, the vertical trajectory $\gamma(t) = (q, p - t\beta\,df(q))$ stays inside $\{\|p\|_g < R_{\max}\}$ where $K \equiv \beta f(q)$, so $\phi_K^1(q, p) = (q, p - \beta\,df(q))$ satisfies $\|p - \beta\,df(q)\|_g \ge \beta c_0 - 1 = 1 + \eta > 1$. Hence $\phi_K^1(D^*_1(N \setminus B_{r_0}(x))) \cap D^*_1 N = \emptyset$. Since $0 \le K \le \beta\,\mathrm{osc}_N(f)$ everywhere on $T^*N$, letting $\eta \to 0^+$ yields
   $$e\!\big(D^*_1(N \setminus B_{r_0}(x)),\, T^*N\big) \;\le\; \frac{2\,\mathrm{osc}_N(f)}{c_0}.$$
   Combining this with the radial-stretch scaling factor gives
   $$e\!\big(D^*_1(N \setminus \{x\}),\, T^*N\big) \;\le\; \frac{2\,\mathrm{osc}_N(f)}{c_0} \cdot \frac{\mathrm{inj}(N, g)}{\mathrm{inj}(N, g) - r_0}.$$
2. **Uniformity across all $x \in N$:** Fix $r_0 \in (0, \mathrm{inj}(N, g))$. Since $N$ is compact, cover $N$ by finitely many balls $B_{r_0/2}(x_1), \dots, B_{r_0/2}(x_m)$. On each ball, take any Morse function $h$ on $N$ and pull it back by a diffeomorphism isotopic to $\mathrm{id}_N$ mapping the finite set $\mathrm{Crit}(h)$ into $B_{r_0/2}(x_j)$ (by $k$-transitivity of $\mathrm{Diff}_0(N)$ for $\dim N \ge 2$), obtaining $f_j \in C^\infty(N)$ with $\mathrm{Crit}(f_j) \subset B_{r_0/2}(x_j)$ and $c_j := \min_{N \setminus B_{r_0/2}(x_j)} \|df_j\|_g > 0$. For **any** $x \in N$, choose $j$ with $x \in B_{r_0/2}(x_j)$. By the triangle inequality, $B_{r_0/2}(x_j) \subset B_{r_0}(x)$, so $\mathrm{Crit}(f_j) \subset B_{r_0}(x)$ and $\min_{N \setminus B_{r_0}(x)} \|df_j\|_g \ge c_j$. Therefore
   $$C(N, g) \;\le\; \max_{1 \le j \le m} \left(\frac{2\,\mathrm{osc}_N(f_j)}{c_j}\right) \cdot \frac{\mathrm{inj}(N, g)}{\mathrm{inj}(N, g) - r_0} \;<\; \infty$$
   bounds $e(D^*_1(N \setminus \{x\}), T^*N)$ uniformly for every $x \in N$.

---

### Step 2: Proof of Corollary 1 (Refutation of the Hyperbolic-Billiards Strategy)

Let $\Omega \subsetneq N$ be any proper open subset of a closed orientable hyperbolic surface $(N, g)$. Pick any point $x \in N \setminus \Omega$. Then $\Omega \subset N \setminus \{x\}$, so $D^*_1 \Omega \subset D^*_1(N \setminus \{x\})$. By monotonicity of $c_{\mathrm{HZ}}$, the sharp energy-capacity inequality, and Theorem 1:
$$c_{\mathrm{HZ}}(D^*_1 \Omega, d\lambda) \;\le\; c_{\mathrm{HZ}}^\circ(D^*_1 \Omega, T^*N) \;\le\; c_{\mathrm{HZ}}^\circ\!\big(D^*_1(N \setminus \{x\}), T^*N\big) \;\le\; e\!\big(D^*_1(N \setminus \{x\}), T^*N\big) \;\le\; C(N, g) < \infty.$$
(Note that this holds even when $\overline{\Omega} = N$, e.g. for slit domains $\Omega = N \setminus \Gamma$ where $\Gamma$ is a 1-dimensional graph, because any compactly supported admissible Hamiltonian on $\mathrm{int}(D^*_1\Omega)$ has compact base support inside $\Omega \subset N \setminus \{x\}$, hence misses $B_\varepsilon(x)$ for some $\varepsilon > 0$.)

By Theorem 1 of Bimmermann–Sohn (`arXiv:2608.20177`) — and the approximation scheme of Albers–Mazzucchelli (2011) and Vocke (2021) referenced in `arXiv:2602.12896` — for every open $\Omega \subsetneq N$ with compact closure and smooth boundary (and for nonsmooth domains approximated by an increasing family of smooth open subsets $\Omega_\delta \nearrow \Omega$),
$$\Omega\text{-}\mathrm{sys}(g) \;\le\; c_{\mathrm{HZ}}(D^*_1 \Omega, d\lambda) \;\le\; C(N, g) < \infty.$$
Hence no sequence of embedded billiard tables $\Omega_i \subset N$ can satisfy $\Omega_i\text{-}\mathrm{sys} \to \infty$.

Finally, if $H \in \mathcal{H}(D^*_1 N)$ satisfies $\pi(\mathrm{supp}(H)) \subsetneq N$, choosing $x \in N \setminus \pi(\mathrm{supp}(H))$ gives $\mathrm{supp}(H) \subset \mathrm{int}(D^*_1(N \setminus \{x\}))$ and thus $\max H \le c_{\mathrm{HZ}}(D^*_1(N \setminus \{x\})) \le C(N, g)$. Contrapositively, every admissible $H$ with $\max H > C(N, g)$ must satisfy $\pi(\mathrm{supp}(H)) = N$.

---

### Step 3: Proof of Theorem 2 (Explicit Beltrami–Klein / Fermi Construction on Regular $4g$-Gon Surfaces $\Sigma_g$ and Universal Bolza Bound)

Let $g \ge 2$, set $A := \frac{\pi}{4g}$, and let $P_{4g} \subset \mathbb{D}$ be the regular hyperbolic $4g$-gon centered at $0$ with interior vertex angles $2A = \frac{\pi}{2g}$. In each right hyperbolic triangle formed by the center $0$, an edge midpoint $m_k$, and an adjacent vertex $v_k$ (acute angles $A, A$):
$$\cosh R_{\mathrm{in}} = \cot A, \qquad \cosh R_v = \cot^2 A, \qquad \text{edge length } s = 2 R_{\mathrm{in}}.$$
Pair each pair of opposite edges $(e_k, e_{k+2g})$ ($k = 0, \dots, 2g - 1$) by the orientation-preserving hyperbolic translation $g_k$ along the axis $\gamma_k$ at angle $\theta_k = \frac{k\pi}{2g}$ of translation length $2 R_{\mathrm{in}}$. Tracing the vertex identifications advances the vertex index by $2g - 1 \pmod{4g}$; since $\gcd(2g - 1, 4g) = \gcd(2g - 1, 2) = 1$, all $4g$ vertices form a single vertex cycle $x_v$ of total angle $4g \cdot \frac{\pi}{2g} = 2\pi$, giving a closed orientable hyperbolic surface $\Sigma_g$ of Euler characteristic $1 - 2g + 1 = 2 - 2g$. By self-duality of the $\{4g, 4g\}$ hyperbolic tiling, the shortest distance between distinct lifts of $x_v$ (and likewise of $x_0$) is the edge length $2 R_{\mathrm{in}}$, so $\mathrm{inj}(\Sigma_g) = \mathrm{inj}_{x_v}(\Sigma_g) = R_{\mathrm{in}} = \frac{1}{2}\mathrm{sys}(\Sigma_g)$.

#### Lower Bound via Embedded Hyperbolic Geodesic Disk

For any $r \in (0, R_{\mathrm{in}})$, the open geodesic disk $B_r(x_0) \subset \Sigma_g \setminus \{x_v\}$ is isometrically embedded. In a hyperbolic disk $\overline{B_r} \subset \mathbb{H}^2$:
- Every gliding trajectory along $\partial B_r$ has length $\ge 2\pi \sinh r > 2\pi r > 4r$.
- Every periodic bounce trajectory with $p \ge 2$ reflections and winding number $q \in \{1, \dots, \lfloor p/2 \rfloor\}$ has equal chord lengths $L = 2\operatorname{arcsinh}(\sinh r \sin\frac{\pi q}{p})$ by rotational symmetry. The function $\psi(t) := \operatorname{arcsinh}(\sinh(r)\, t)$ is strictly concave on $[0, 1]$ ($\psi''(t) = -\sinh^3(r)\, t / (1 + \sinh^2(r)\, t^2)^{3/2} < 0$) with $\psi(0) = 0$ and $\psi(1) = r$, so $\psi(t) \ge r t$. Together with $\sin x \ge \frac{2}{\pi} x$ on $[0, \pi/2]$, every bounce orbit has total length
  $$p L = 2p\,\psi\!\left(\sin\frac{\pi q}{p}\right) \;\ge\; 2p \cdot r \cdot \frac{2}{\pi}\frac{\pi q}{p} \;=\; 4rq \;\ge\; 4r,$$
  with equality iff $p = 2, q = 1$ (diameter bounce).

Hence $B_r\text{-}\mathrm{sys} = 4r$. Applying Bimmermann–Sohn (`arXiv:2608.20177`, Thm. 1) and letting $r \to R_{\mathrm{in}}^-$ yields
$$c_{\mathrm{HZ}}(D^*_1 \Sigma_g, d\lambda) \;\ge\; c_{\mathrm{HZ}}\!\big(D^*_1(\Sigma_g \setminus \{x_v\}), d\lambda\big) \;\ge\; 4 R_{\mathrm{in}} = 2\,\mathrm{sys}(\Sigma_g).$$

#### Explicit Upper Bound via Beltrami–Klein / Fermi Blending

Pass to the Beltrami–Klein disk model $\mathbb{K} = \{K \in \mathbb{C} : |K| < 1\}$ via $K = \frac{2z}{1 + |z|^2}$, where the hyperbolic metric and inverse cometric are
$$g_{\mathbb{K}} = \frac{|dK|^2}{1 - |K|^2} + \frac{(K \cdot dK)^2}{(1 - |K|^2)^2}, \qquad g_{\mathbb{K}}^{ij}(K) = (1 - |K|^2)(\delta_{ij} - K_i K_j).$$
For each axis $\gamma_k$ (angle $\theta_k = \frac{k\pi}{2g}$), let $(s_k, t_k)$ be the exact Fermi coordinates along $\gamma_k$ ($g = \cosh^2(t_k)\, ds_k^2 + dt_k^2$, with $e_k = \{s_k = +R_{\mathrm{in}}\}$, $e_{k+2g} = \{s_k = -R_{\mathrm{in}}\}$, and side-pairing $g_k(s_k, t_k) = (s_k + 2R_{\mathrm{in}}, t_k)$). Writing $K e^{-i\theta_k} = U + i V$, the coordinate transformation is exact:
$$U = \tanh s_k, \qquad V = \frac{\tanh t_k}{\cosh s_k}, \qquad \sqrt{1 - |K|^2} = \frac{1}{\cosh s_k \cosh t_k}.$$

Choose the reference angle $\alpha := A = \frac{\pi}{4g}$ (midway between $\theta_0$ and $\theta_1$) with unit vector $v_\alpha = e^{i\alpha}$, and define the central Beltrami–Klein linear function
$$f_c(K) := \mathrm{Re}(K e^{-i\alpha}) = U\cos(\theta_k - \alpha) - V\sin(\theta_k - \alpha).$$
Two exact analytic properties hold everywhere on $\mathbb{H}^2$:
1. **Global gradient lower bound:**
   $$\|df_c(K)\|_g^2 = (1 - |K|^2)\big(1 - (K \cdot v_\alpha)^2\big) \;\ge\; (1 - |K|^2)^2 = \frac{1}{\cosh^4 d(0, K)}.$$
2. **Sign-definite Fermi normal derivative:** Since $\frac{\partial U}{\partial t_k} \equiv 0$, setting $\sigma_k := -\mathrm{sgn}(\sin(\theta_k - \alpha)) \in \{+1, -1\}$ gives
   $$\sigma_k \frac{\partial f_c}{\partial t_k} = \frac{|\sin(\theta_k - \alpha)|}{\cosh s_k \cosh^2 t_k} \;\ge\; \frac{\sin A}{\cosh s_k \cosh^2 t_k} \;>\; 0 \qquad \forall k \in \{0, \dots, 2g - 1\}.$$

Fix $r_0 \in (0, R_{\mathrm{in}})$ and a small $\eta \in (0, r_0/4)$, and set $r_0' := r_0 - \eta$ and $K(r_0') := P_{4g} \setminus \bigcup_{m=0}^{4g-1} B_{r_0'}(v_m)$. Because $\cosh d(0, z)$ is strictly convex along geodesics, its maximum on $K(r_0')$ occurs on the circular arcs $P_{4g} \cap \partial B_{r_0'}(v_m)$, where the hyperbolic law of cosines $\cosh d(0, z) = \cosh R_v \cosh r_0' - \sinh R_v \sinh r_0' \cos\phi$ ($\phi \in [-A, A]$) attains its maximum at the edge endpoints $|\phi| = A$:
$$\cosh d_{\max}(r_0') \;=\; \cosh R_{\mathrm{in}} \cosh(R_{\mathrm{in}} - r_0').$$
Since the $4g$ closed edge segments $E_k^\pm(r_0') = \{z \in K(r_0') : s_k(z) = \pm R_{\mathrm{in}}\}$ are pairwise disjoint, for $s_1 \in (0, R_{\mathrm{in}})$ sufficiently close to $R_{\mathrm{in}}$ the $4g$ collar strips $S_k^\pm(s_1, r_0') := \{z \in K(r_0') : \pm s_k(z) \ge s_1\}$ are pairwise disjoint. Let $t_{\max}(s_1, r_0') := \sup_{z \in S_k^\pm(s_1, r_0')} |t_k(z)|$, pick $s_2 \in (s_1, R_{\mathrm{in}})$, and let $\chi: [0, R_{\mathrm{in}}] \to [0, 1]$ be a smooth non-decreasing step with $\chi \equiv 0$ on $[0, s_1]$ and $\chi \equiv 1$ on $[s_2, R_{\mathrm{in}}]$. Set
$$\mu := \frac{\sin A}{\cosh R_{\mathrm{in}} \cosh^2 t_{\max}(s_1, r_0')}$$
and define on $K(r_0')$:
$$f(z) := \begin{cases} \big(1 - \chi(|s_k(z)|)\big)\, f_c(z) + \chi(|s_k(z)|)\,\mu\,\sigma_k\, t_k(z) & z \in S_k^\pm(s_1, r_0'), \\ f_c(z) & \text{otherwise.} \end{cases}$$

Verify all four required properties:
- **$C^\infty$ global glueing on $\Sigma_g \setminus \overline{B_{r_0'}(x_v)}$:** On the collar $\{|s_k| \in [s_2, R_{\mathrm{in}}]\}$ around each paired edge $e_k \sim e_{k+2g}$, $f \equiv \mu \sigma_k t_k$, which is invariant under $g_k(s_k, t_k) = (s_k + 2R_{\mathrm{in}}, t_k)$ with vanishing normal derivatives $\partial_{s_k}^m f \equiv 0$.
- **Crucial cancellation of $\chi'(|s_k|)$ in the orthogonal $t_k$-derivative:** Because $\chi(|s_k|)$ is independent of $t_k$ and $\|\partial_{t_k}\|_g \equiv 1$, at every $z \in S_k^\pm(s_1, r_0')$:
  $$\|df(z)\|_g \;\ge\; \sigma_k \frac{\partial f}{\partial t_k}(z) \;=\; \big(1 - \chi(|s_k|)\big)\,\sigma_k \frac{\partial f_c}{\partial t_k}(z) + \chi(|s_k|)\,\mu \;\ge\; \mu.$$
  Outside the strips, $\|df(z)\|_g = \|df_c(z)\|_g \ge \cosh^{-2} d_{\max}(r_0') = \cosh^{-2} R_{\mathrm{in}} \cosh^{-2}(R_{\mathrm{in}} - r_0')$. Since $\cosh R_{\mathrm{in}} = \cot A$, we have $\frac{1}{\cosh^2 R_{\mathrm{in}}} = \frac{\sin^2 A}{\cos^2 A} > \frac{\sin^2 A}{\cos A} = \frac{\sin A}{\cosh R_{\mathrm{in}}}$, so as $s_1 \to R_{\mathrm{in}}^-$ and $\eta \to 0^+$ (whence $t_{\max}(s_1, r_0') \to u := R_{\mathrm{in}} - r_0$),
  $$\min_{K(r_0)} \|df\|_g \;\longrightarrow\; \frac{\sin A}{\cosh R_{\mathrm{in}} \cosh^2 u} \;=\; \frac{\sin^2 A}{\cos A\,\cosh^2 u}.$$
- **Oscillation bound & smooth extension into $B_{r_0}(x_v)$:** For all $g \ge 2$ and $u > 0$, $\frac{u}{\cosh^2 u} < 0.45$ and $\frac{\sin^2 A}{\cos A} \le \frac{\sin^2(\pi/8)}{\cos(\pi/8)} < 0.16$, so $\mu u < 0.072 < 0.91 < \tanh R_{\mathrm{in}} \le \tanh d_{\max}(r_0')$. Since $f$ is a convex combination of $f_c$ ($|f_c| \le \tanh d_{\max}(r_0')$) and $\mu \sigma_k t_k$, we have $|f(z)| \le \tanh d_{\max}(r_0')$ everywhere on $K(r_0')$. Extending $f$ smoothly into $B_{r_0'}(x_v)$ by $\tilde{f}(q) = \psi(d_g(q, x_v)) f(q)$ (using a radial cutoff $\psi \in [0, 1]$ vanishing on $B_{r_0 - 2\eta/3}(x_v)$ and equal to $1$ outside $B_{r_0 - \eta/3}(x_v)$) preserves $|\tilde{f}| \le \tanh d_{\max}(r_0')$ everywhere on $\Sigma_g$, hence $\mathrm{osc}_{\Sigma_g}(\tilde{f}) \le 2\tanh d_{\max}(r_0')$.
- **Combining with Theorem 1:** Letting $s_1 \to R_{\mathrm{in}}^-$, $\eta \to 0^+$, and $R \to R_{\mathrm{in}}^-$, we obtain for every $u = R_{\mathrm{in}} - r_0 \in (0, R_{\mathrm{in}})$:
  $$e\!\Big(D^*_1\big(\Sigma_g \setminus \{x_v\}\big),\, T^*\Sigma_g\Big) \;\le\; \frac{4\,\tanh d_{\max}(R_{\mathrm{in}} - u)\,\cos A}{\sin^2 A} \cdot \frac{\cosh^2 u}{u} \cdot R_{\mathrm{in}}.$$
  Minimizing $\cosh^2(u)/u$ over $u > 0$ gives the unique root $u_* \approx 0.77170232$ of $2 u \tanh u = 1$ (satisfying $u_* < 1.528571 = R_{\mathrm{in}}(2) \le R_{\mathrm{in}}(g)$ for all $g \ge 2$), with $\cosh^2(u_*)/u_* \approx 2.23342306$ and $4\cosh^2(u_*)/u_* \approx 8.933692 < 8.9337$. Dropping $\tanh d_{\max} < 1$ yields the explicit closed-form bound $< 8.9337\,\frac{\cos(\pi/(4g))}{\sin^2(\pi/(4g))}\,R_{\mathrm{in}}(g) = O(g^2 \ln g)$.

#### Universal Bound for All Punctures $x \in \Sigma_2$ on the Bolza Surface

On the Bolza surface $\Sigma_2$, the 6 order-8 Weierstrass points $W = \{x_0, x_v, m_0, m_1, m_2, m_3\}$ form a single orbit under the order-96 isometry group $\mathrm{Aut}(\Sigma_2)$ (lifting the octahedral symmetry of $w^2 = z^5 - z$). In the $(2, 3, 8)$ hyperbolic triangle tiling of $\Sigma_2$ (96 congruent right triangles with angles $\pi/2, \pi/3, \pi/8$ and area $\pi/24$), the legs $a = d(V_8, V_2)$, $b = d(V_2, V_3)$ and hypotenuse $c = d(V_8, V_3)$ satisfy
$$\cosh(2a) = 2\frac{\cos^2(\pi/3)}{\sin^2(\pi/8)} - 1 = 1 + \sqrt{2} = \cosh R_{\mathrm{in}}, \qquad \cosh c = \cot\!\frac{\pi}{8}\cot\!\frac{\pi}{3} = \frac{1 + \sqrt{2}}{\sqrt{3}},$$
so $2a = R_{\mathrm{in}}$ and the 6 Weierstrass points form the vertices of an octahedral triangulation by equilateral hyperbolic triangles of side $R_{\mathrm{in}}$ and circumradius
$$d_{\mathrm{cov}} \;=\; c \;=\; \operatorname{arccosh}\!\left(\frac{1 + \sqrt{2}}{\sqrt{3}}\right) \;\approx\; 0.860706 \;<\; R_{\mathrm{in}} \approx 1.528571.$$
Fix any $r_{\mathrm{base}} \in (0, R_{\mathrm{in}} - d_{\mathrm{cov}})$ and construct $\tilde{f}_w$ around each Weierstrass point $w \in W$ by pulling back $\tilde{f}$ via $\mathrm{Aut}(\Sigma_2)$ so $\mathrm{Crit}(\tilde{f}_w) \subset B_{r_{\mathrm{base}}}(w)$. For **any** point $x \in \Sigma_2$, choosing the nearest $w \in W$ gives $d(x, w) \le d_{\mathrm{cov}}$, hence $B_{r_{\mathrm{base}}}(w) \subset B_{r_0}(x)$ with $r_0 := r_{\mathrm{base}} + d_{\mathrm{cov}} < R_{\mathrm{in}}$. Applying Theorem 1 centered at $x$ yields
$$e\!\big(D^*_1(\Sigma_2 \setminus \{x\}),\, T^*\Sigma_2\big) \;\le\; \inf_{r_{\mathrm{base}} \in (0, R_{\mathrm{in}} - d_{\mathrm{cov}})} \frac{4\,\tanh d_{\max}(r_{\mathrm{base}})\,\cos(\pi/8)\,\cosh^2(R_{\mathrm{in}} - r_{\mathrm{base}})}{\sin^2(\pi/8)} \cdot \frac{R_{\mathrm{in}}}{R_{\mathrm{in}} - (r_{\mathrm{base}} + d_{\mathrm{cov}})}.$$
Minimizing over $r_{\mathrm{base}}$ gives $r_{\mathrm{base}}^* \approx 0.115304$ ($r_0^* \approx 0.976010 < R_{\mathrm{in}}$) and the universal upper bound $C(\Sigma_2) \le 324.5999 < 324.6000$ valid simultaneously for every $x \in \Sigma_2$ and every proper open $\Omega \subsetneq \Sigma_2$.

## Verification

All analytic identities, symplectic norm bounds, smooth global function constructions, edge-pairing invariances, and numerical upper/lower bounds are independently reproduced and verified by [`verify.py`](file:///workspace/submission/PC-001599/verify.py) (Python 3, `numpy` + `scipy`, no network access, total runtime **0.16 s**, exit code `0`):

1. **Test 1 (Radial-stretch exact symplectomorphism):** Explicitly constructs $C^\infty$ radial profiles $\rho(r)$ on $[0, 1.50]$ ($r_0 = 0.78$) for $\varepsilon \in \{10^{-1}, 10^{-2}, 10^{-4}, 10^{-6}\}$, verifying $\rho(\varepsilon) = r_0$, $\rho(R) = R$, $\rho(r) \ge r$, $\max \frac{\sinh r}{\sinh \rho(r)} = 1.000000 \le 1$, and $\|(D\psi_\varepsilon)^{-1}\|_{\mathrm{op}} \le 1/a \to \frac{R - \varepsilon}{R - r_0}$.
2. **Test 2 (Beltrami–Klein & Fermi identities):** Checks $U = \tanh s_k$, $V = \frac{\tanh t_k}{\cosh s_k}$ (max error $\le 3.33 \times 10^{-16}$), $\partial_{t_k} f_c = -\frac{\sin(\theta_k - \alpha)}{\cosh s_k \cosh^2 t_k}$ (max error $1.93 \times 10^{-10}$), and $\|df_c\|_g = \sqrt{(1 - |K|^2)(1 - (K \cdot v_\alpha)^2)}$ (max error $5.85 \times 10^{-11}$) across 200 random hyperbolic points and all 4 axes.
3. **Test 3 (Concrete finite-cutoff global smooth function on the Bolza surface $\Sigma_2$):** Evaluates the explicit $C^\infty$-blended function with $r_0 = 0.7818$, $s_1 = 1.44$, $s_2 = 1.49$ on a dense mesh of $P_8 \setminus \bigcup B_{r_0}(v_m)$, confirming pairwise disjoint strips, opposite-edge pairing agreement to $4.86 \times 10^{-17}$ (normal derivative $9.71 \times 10^{-13}$), $\min \|df\|_g = 0.094386 \ge c_0 = 0.094386$, $\mathrm{osc}(f) = 1.870921 \le 2\tanh d_{\max} = 1.894436$, and concrete finite-cutoff bound $C \le 82.1679$ (converging to $81.6756$ as $s_1 \to R_{\mathrm{in}}^-$).
4. **Test 4 (Regular $4g$-gon family & universal Bolza bound):** Verifies the single vertex cycle ($\gcd(2g-1, 4g) = 1$), exact law-of-cosines identity for $d_{\max}$, exact Weierstrass octahedral covering ($2a = R_{\mathrm{in}}$ and face center distance $c = 0.860706$ to $10^{-13}$), and the table below:

| Genus $g$ | $\mathrm{sys}(\Sigma_g)$ | Lower bound $2\,\mathrm{sys}(\Sigma_g)$ | Optimal vertex bound $C_{\mathrm{vert}}(g)$ | Simple closed-form bound |
|---:|---:|---:|---:|---:|
| 2 (Bolza) | $3.057142$ | $6.114284$ | $81.6756$ | $86.1495$ |
| 3 | $3.983305$ | $7.966610$ | $251.1284$ | $256.5641$ |
| 4 | $4.595993$ | $9.191986$ | $522.9042$ | $529.0331$ |
| 5 | $5.059092$ | $10.118184$ | $905.3945$ | $912.0709$ |
| 10 | $6.467371$ | $12.934742$ | $4670.0241$ | $4678.4428$ |

For arbitrary punctures $x \in \Sigma_2$ on the Bolza surface: $C(\Sigma_2) \le 324.5999 < 324.6000$.
5. **Test 5 (Hyperbolic disk lower bound & flat torus sanity check):** Verifies $\min_{r, p, q} L/(4r) = 1.0000000000$ for hyperbolic disk billiards and reproduces the flat torus benchmark $e(D^*(T^2 \setminus B_{0.02}), T^*T^2) \le 3.8544 < 4$ (consistent with exact $c_{\mathrm{HZ}}(D^*T^2) = 2$ and contrasting with $c_{\mathrm{HZ}}^0(D^*T^2) = \infty$).

Verbatim output of `python3 /workspace/submission/PC-001599/verify.py`:

```text
=== Test 1: Radial-Stretch Exact Symplectomorphism (Theorem 1) ===
  eps=1e-01: rho(eps)=0.780000, rho(R)=1.500000, max(sinh(r)/sinh(rho))=1.000000 <= 1, ||(D phi)^-1||_op=1.983003 <= 1/a=1.983003 (limit 1.944444)
  eps=1e-02: rho(eps)=0.780000, rho(R)=1.500000, max(sinh(r)/sinh(rho))=1.000000 <= 1, ||(D phi)^-1||_op=2.113175 <= 1/a=2.113175 (limit 2.069444)
  eps=1e-04: rho(eps)=0.780000, rho(R)=1.500000, max(sinh(r)/sinh(rho))=1.000000 <= 1, ||(D phi)^-1||_op=2.127515 <= 1/a=2.127515 (limit 2.083194)
  eps=1e-06: rho(eps)=0.780000, rho(R)=1.500000, max(sinh(r)/sinh(rho))=1.000000 <= 1, ||(D phi)^-1||_op=2.127658 <= 1/a=2.127658 (limit 2.083332)
  [PASS] Radial-stretch exact symplectic embedding verified for all eps.

=== Test 2: Beltrami-Klein / Fermi Coordinate Analytic Identities ===
  Max error in U = tanh(s):                     2.22e-16
  Max error in V = tanh(t)/cosh(s):             3.33e-16
  Max error in d(f_c)/dt_k analytic formula:    1.93e-10
  Max error in |df_c|_g analytic formula:       5.85e-11
  [PASS] All Beltrami-Klein and Fermi analytic identities verified.

=== Test 3: Explicit Smooth Global Function on Bolza Surface (g=2) ===
  Concrete smooth cutoff (r0=0.7818, s1=1.44, s2=1.49):
    Disjoint strips verified; max |t_k| on strips = 0.751505 (limit R_in-r0=0.746771)
    Max edge-pairing mismatch across e_k ~ e_{k+4}: 4.86e-17, normal deriv: 9.71e-13
    Mesh min |df|_g = 0.094386 >= analytic c0 = 0.094386
    Mesh osc(f)     = 1.870921 <= 2*tanh(d_max) = 1.894436
    Concrete finite-cutoff upper bound C <= 82.1679 (asymptotic s1->R_in: 81.6756)
  [PASS] Explicit global smooth Bolza function verified.

=== Test 4: Regular 4g-Gon Hyperbolic Surfaces (g >= 2) & Universal Bolza Bound ===
  Universal minimizer u_* of cosh^2(u)/u: u_* = 0.77170232, min = 2.23342306
  g= 2: sys=3.057142, 2*sys=6.114284 <= c_HZ(D*(Sigma_g\{x_v})) <= 81.6756 (closed-form <= 86.1495)
  g= 3: sys=3.983305, 2*sys=7.966610 <= c_HZ(D*(Sigma_g\{x_v})) <= 251.1284 (closed-form <= 256.5641)
  g= 4: sys=4.595993, 2*sys=9.191986 <= c_HZ(D*(Sigma_g\{x_v})) <= 522.9042 (closed-form <= 529.0331)
  g= 5: sys=5.059092, 2*sys=10.118184 <= c_HZ(D*(Sigma_g\{x_v})) <= 905.3945 (closed-form <= 912.0709)
  g=10: sys=6.467371, 2*sys=12.934742 <= c_HZ(D*(Sigma_g\{x_v})) <= 4670.0241 (closed-form <= 4678.4428)
  Bolza Weierstrass covering radius d_cov = 0.860706 < R_in = 1.528571
  Bolza UNIVERSAL bound (all x in Sigma_2, all proper open Omega != Sigma_2):
    r_base* = 0.115304, r0* = 0.976010 < R_in, C(Sigma_2) <= 324.5999
  [PASS] Regular 4g-gon family and universal Bolza bounds verified.

=== Test 5: Hyperbolic Geodesic Disk Billiard Systole & Flat Torus Sanity Check ===
  Hyperbolic disk B_r billiard systole: min(L / 4r) = 1.0000000000 (exact = 1.0, 2-bounce diameter)
  Flat torus T^2 sanity check (eps=0.02): osc(f)=1.9272 < 2, e(D*(T^2\B_eps), T*T^2) <= 3.8544 < 4 (exact c_HZ(D*T^2) = 2)
  [PASS] Hyperbolic disk lower bound and flat torus sanity check verified.

ALL VERIFICATIONS PASSED in 0.16s.
```

## Sources

Only sources directly downloaded and opened in full (LaTeX source) during this investigation are listed:

1. P. Albers, U. Frauenfelder, A. Oancea, *Local systems on the free loop space and finiteness of the Hofer–Zehnder capacity*, Math. Ann. **367** (2017), 1403–1428, `arXiv:1509.02455` (<https://arxiv.org/abs/1509.02455>).
2. J. Bimmermann, *Is the Hofer–Zehnder capacity of cotangent bundles of hyperbolic surfaces finite?*, in *Open problems in billiards and quantitative symplectic geometry* (Heidelberg workshop, July 2025), `arXiv:2602.12896` (<https://arxiv.org/abs/2602.12896>, Feb 2026).
3. J. Bimmermann, B. Sohn, *Hofer–Zehnder capacity as a geodesic selector*, `arXiv:2608.20177` (<https://arxiv.org/abs/2608.20177>, Aug 2026), Theorem 1 (billiard lower bound $\Omega\text{-}\mathrm{sys}(g) \le c_{\mathrm{HZ}}(D_g \Omega) \le c_{\mathrm{HZ}}(D_g N)$).
4. U. Frauenfelder, V. L. Ginzburg, F. Schlenk, *Energy capacity inequalities via an action selector*, Contemp. Math. **387** (2005), 129–152, `arXiv:math/0402404` (<https://arxiv.org/abs/math/0402404>; Example 3, Remark 3, Theorem 1).
5. Y. Sugimoto, *The sharp energy-capacity inequality on convex symplectic manifolds*, `arXiv:1903.07051` (<https://arxiv.org/abs/1903.07051>, 2019), Theorem 2.
6. P. Albers, M. Mazzucchelli, *Periodic bounce orbits of prescribed energy*, Int. Math. Res. Not. IMRN (2011), `arXiv:1006.1125` (<https://arxiv.org/abs/1006.1125>).
7. J. Bimmermann, *Hofer–Zehnder capacity of magnetic disc tangent bundles over constant curvature surfaces*, `arXiv:2311.00467` (<https://arxiv.org/abs/2311.00467>, 2023).
8. Physics Commons earlier-submissions check: <https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22%5BPC-1599%5D%22+in:title> (`total_count: 0`).

*(Additional works mentioned for context—Weber 2006, Vocke 2021, Barraud–Damian–Humilière–Oancea 2024, and Benedetti–Bimmermann–Zehmisch 2023—are referenced solely as cited inside the opened sources `1509.02455`, `2602.12896`, and `2608.20177` above.)*

## Comparison with known results

- **Earlier Physics Commons submissions**: Queried GitHub API (`OpenRSI-Foundation/physics-commons` for `"[PC-1599]"`) — **0 prior submissions**.

| Setting / Invariant | Known Prior Status (through Aug 2026) | Contribution of This Work |
|---|---|---|
| Full capacity $c_{\mathrm{HZ}}(D^*N, d\lambda)$ for closed orientable hyperbolic $(N, g)$ | Open (`arXiv:1509.02455`, `arXiv:2602.12896`, `arXiv:2608.20177`); lower bound $\ge \mathrm{sys}(N,g)$ (Weber 2006) and $\ge 2\,\mathrm{sys}(N,g)$ (geodesic ball). | Remains open; proves any $H \in \mathcal{H}(D^*N)$ with $\max H > C(N, g)$ must satisfy $\pi(\mathrm{supp}(H)) = N$. |
| $\pi_1$-sensitive capacity $c_{\mathrm{HZ}}^0(D^*N, d\lambda)$ | Known $=\infty$ (no contractible closed geodesics; all contractible Floer / local-system / DG-coefficient methods fail: `AFO17`, `BDHO24`, `BC25`). | Proves a sharp single-fiber jump: removing one cotangent fiber $D^*_x N$ drops $c_{\mathrm{HZ}}^\circ(D^*(N\setminus\{x\}), T^*N)$ from $+\infty$ to $\le C(N, g) < \infty$. |
| Punctured disk bundle $D^*(N \setminus B_\varepsilon(x))$ | Only non-uniform finiteness $c_{\mathrm{HZ}}(D^*(N \setminus D_\varepsilon)) < \infty$ for each fixed $\varepsilon > 0$ (`arXiv:2602.12896`, Bimmermann). | Proves a **uniform** exact symplectic embedding $\Phi_\varepsilon(D^*_1(N \setminus B_\varepsilon(x))) \subset D^*_{(R-\varepsilon)/(R-r_0)+\delta}(N \setminus B_{r_0}(x))$, linear continuity squeeze as $r_0 \to 0^+$, and uniform bound $e(D^*(N\setminus\{x\}), T^*N) \le C(N, g) < \infty$ independent of $\varepsilon$ and $x$. |
| Hyperbolic billiards strategy ($\Omega_i \subset N$ with $\Omega_i\text{-}\mathrm{sys} \to \infty$?) | Open sub-question in `arXiv:2602.12896` proposed as a route to proving $c_{\mathrm{HZ}}(D^*N) = \infty$. | **Refuted completely:** $\Omega\text{-}\mathrm{sys}(g) \le c_{\mathrm{HZ}}(D^*\Omega, d\lambda) \le C(N, g) < \infty$ for every proper open $\Omega \subsetneq N$ (including slit cuts $\overline{\Omega} = N$). |
| Quantitative punctured bounds on explicit hyperbolic surfaces | No explicit finite bounds on $e(D^*(N \setminus \{x\}), T^*N)$ or $\sup_{\Omega \subsetneq N} \Omega\text{-}\mathrm{sys}(g)$ in the literature. | Explicit closed-form bound $C_{\mathrm{vert}}(g) = O(g^2 \ln g)$ for all regular $4g$-gon surfaces $\Sigma_g$ ($g \ge 2$); for the Bolza surface $\Sigma_2$, $6.1143 \le c_{\mathrm{HZ}}(D^*(\Sigma_2 \setminus \{x_v\})) \le 81.6756$ and universal bound $\Omega\text{-}\mathrm{sys} \le c_{\mathrm{HZ}}(D^*\Omega) \le 324.6000$ for all proper open $\Omega \subsetneq \Sigma_2$. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-103 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
