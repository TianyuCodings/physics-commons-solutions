# PC-24: Validity of the Bartnik static extension and mass-minimizer conjectures

## Result

We prove that every 3-dimensional asymptotically flat spatial Schwarzschild static vacuum manifold $(M_{r_0}, g_m, u_m)$—across the **entire** parameter space $m \in \mathbb{R}$ and $r_0 > 2\max(0, m)$, where
$$M_{r_0} := [r_0, \infty) \times S^2, \qquad g_m := N(r)^{-1} dr^2 + r^2 \gamma_{S^2}, \qquad u_m(r) := N(r)^{1/2}, \qquad N(r) := 1 - \frac{2m}{r},$$
—is a **strictly stable** critical point of the Regge–Teitelboim functional $\mathcal{F}_{u_m}$ on the scalar-flat Bartnik constraint manifold $\mathscr{C}_{g_m}(M_{r_0})$ in the sense of An–Huang (arXiv:2609.28101, Definition 1), with explicit closed-form coercivity constants and sharp horizon scaling.

### Theorem 1 (Strict Stability of 3D Spatial Schwarzschild)

Fix $q \in (\frac{1}{2}, 1)$ and $\alpha \in (0, 1)$. For every $m \in \mathbb{R}$ and every $r_0 > 2\max(0, m)$, let $\mathscr{C}_{g_m}(M_{r_0})$ be the scalar-flat Bartnik constraint set and let
$$\|[h]\|_E := \inf \bigl\{ \|\nabla_{g_m}(h + \mathcal{L}_X g_m)\|_{L^2(M_{r_0}, g_m)} : X \in \mathcal{X}(M_{r_0}) \bigr\}$$
be the gauge-quotient energy norm on $T_{g_m}\mathscr{C}_{g_m}(M_{r_0})$ (An–Huang 2026, Section 1). Then for every $h \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0})$,
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h, h) \ge \lambda(m, r_0)\, \|[h]\|_E^2,$$
with the following explicit lower bounds:

1. **Positive and zero mass ($m \ge 0$, all $r_0 > 2m$):**
   $$\lambda(m, r_0) \ge \frac{2}{13}\sqrt{1 - \frac{2m}{r_0}} = \frac{2}{13}\, u_m(r_0).$$
   Moreover, on the even-parity sector, the stronger horizon-uniform weighted bound holds for an explicit algebraic gauge representative $\tilde h_{\mathrm{even}} = h_{\mathrm{even}} + \mathcal{L}_X g_m$ ($X \in \mathcal{X}(M_{r_0})$):
   $$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) \ge \frac{1}{4}\int_{M_{r_0}} u_m \bigl|\nabla_{g_m}\tilde h_{\mathrm{even}}\bigr|_{g_m}^2 d\mu_{g_m} \ge \frac{1}{4}\sqrt{1 - \frac{2m}{r_0}}\, \|[h_{\mathrm{even}}]\|_E^2.$$
2. **Negative mass ($m < 0$, all $r_0 > 0$):** Setting $N_0 := 1 + \frac{2|m|}{r_0} > 1$,
   $$\lambda(m, r_0) \ge \begin{cases} \dfrac{1}{13} & \text{if } r_0 \ge 3|m|, \\[8pt] \dfrac{1}{350\, N_0^3} & \text{if } 0 < r_0 < 3|m|. \end{cases}$$
3. **Sharp upper bound on the optimal coercivity constant $\lambda_{\mathrm{sharp}}(m, r_0)$:** For every $m \in \mathbb{R}$ and $r_0 > 2\max(0, m)$,
   $$\lambda_{\mathrm{sharp}}(m, r_0) := \inf_{\substack{h \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \\ [h] \ne 0}} \frac{\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h, h)}{\|[h]\|_E^2} \le \frac{1}{2}\min\left(1, \sqrt{1 - \frac{2m}{r_0}}\right).$$
   In particular, for $m \ge 0$ and all $r_0 > 2m$,
   $$\frac{2}{13}\sqrt{1 - \frac{2m}{r_0}} \le \lambda_{\mathrm{sharp}}(m, r_0) \le \frac{1}{2}\sqrt{1 - \frac{2m}{r_0}},$$
   establishing the precise $O(\sqrt{1 - 2m/r_0})$ degeneration rate of the coercivity constant as $r_0 \to 2m^+$ (with no critical radius such as the photon sphere $r_0 = 3m$).

### Corollary 2 (Local Validity of Both Bartnik Conjectures on Arbitrary Schwarzschild Exteriors)

Combining Theorem 1 with Theorems 1, 2, and 3 of An–Huang (arXiv:2609.28101), let $m \in \mathbb{R}$, $m_0 := \max(0, m)$, and let $\hat M \subset (2m_0, \infty) \times S^2$ be **any** exterior domain containing the asymptotically flat end with smooth, connected, compact boundary $\hat\Sigma := \partial \hat M$ separating $\{r = 2m_0\}$ from infinity (equivalently, $\hat\Sigma$ encloses a coordinate sphere $S_{r_0}$ for some $r_0 \in (2m_0, \min_{\hat\Sigma} r)$ so that $\overline{M_{r_0}\setminus \hat M}$ is connected; no roundness, symmetry, star-shapedness, analyticity, genericity, or small-mass hypothesis is required, and $\hat\Sigma$ need not even be topological $S^2$). Then:

1. **Strict stability inheritance:** $(\hat M, g_m, u_m)$ is strictly stable in the sense of An–Huang (2026, Definition 1), and the linearized Bartnik boundary operator $\left.D\mathcal{T}\right|_{(g_m, u_m)}$ on $\hat M$ has trivial (pure-gauge) kernel.
2. **Local Static Vacuum Extension Conjecture:** There exist $\epsilon, C > 0$ such that for every boundary datum $(\tau, \phi)$ on $\hat\Sigma$ satisfying $\|\tau - g_m^\intercal\|_{C^{2,\alpha}(\hat\Sigma)} + \|\phi - H_{g_m}\|_{C^{1,\alpha}(\hat\Sigma)} \le \epsilon$, there exists a static vacuum pair $(g, u)$ on $\hat M$ with $(g^\intercal, H_g) = (\tau, \phi)$ and $\|(g - g_m, u - u_m)\|_{C^{2,\alpha}_{-q}(\hat M)} \le C\bigl(\|\tau - g_m^\intercal\|_{C^{2,\alpha}(\hat\Sigma)} + \|\phi - H_{g_m}\|_{C^{1,\alpha}(\hat\Sigma)}\bigr)$, smoothly dependent on $(\tau, \phi)$ in an elliptic gauge, geometrically unique modulo $\mathscr{D}(\hat M)$, and itself strictly stable.
3. **Local Bartnik Mass Minimizer Conjecture far from Euclidean space:** For $(\hat M, g_m, u_m)$ and for every sufficiently nearby static vacuum extension $(g, u)$ on $\hat M$ from (2), there exists a $C^{2,\alpha}_{-q}(\hat M)$-neighborhood $\mathcal{V}$ of $g$ such that
   $$m_{\mathrm{ADM}}(g_1) \ge m_{\mathrm{ADM}}(g)$$
   for every $g_1 \in \mathcal{V}$ with $R_{g_1} \ge 0$, $R_{g_1} \in L^1(\hat M)$, $g_1^\intercal = g^\intercal$, and $H_{g_1} \le H_g$ on $\hat\Sigma$, with equality if and only if $g_1 \in \mathscr{D}(\hat M) \cdot g$. Moreover, because the coordinate spheres $S_r$ in $(M_{r_0}, g_m)$ satisfy $r H_{g_m}(S_r) = 2\sqrt{1 - 2m/r} \ge 2\min(1, \sqrt{1 - 2m/r_0}) > 0$ uniformly, they remain strictly mean-convex for all $g_1$ in a sufficiently small $C^{2,\alpha}_{-q}(\hat M)$-neighborhood of $g_m$; by the maximum principle, no such $g_1$ contains any closed minimal surface (apparent horizon). Thus every such static vacuum extension $(g, u)$—including non-round, large-mass, non-Schwarzschild exteriors—is a strict local Bartnik mass minimizer.

## Claim

improvement of the published record

## Which open part

This addresses the central open gap left by the latest progress paper on PC-24, An–Huang (Sep 2026, arXiv:2609.28101), together with Anderson (2024, arXiv:2308.01202) and Alexakis–An–Ellithy–Huang (2026, arXiv:2411.02802).

In arXiv:2609.28101, An and Huang introduced strict stability of the ADM mass and proved Theorems 1–3 reducing both local Bartnik mass minimization and local static vacuum extension existence/uniqueness on arbitrary exterior subdomains $\hat M \subset M$ to verifying strict stability of a background static vacuum triple $(M, \bar g, \bar u)$. However, they established strict stability **only for Euclidean space** $(\mathbb{R}^n, g_{\mathbb{E}}, 1)$ (via Choquet-Bruhat–Marsden 1976, as cited in arXiv:2609.28101, Lemma 2.7), leaving open whether any non-Euclidean static vacuum manifold—in particular, the 3D spatial Schwarzschild family of nonzero mass—is strictly stable.

Simultaneously, Alexakis–An–Ellithy–Huang (2026, arXiv:2411.02802) and Ellithy (2026, as cited in arXiv:2609.28101 and arXiv:2411.02802) proved trivial linearized Bartnik kernel (local existence/uniqueness of static vacuum extensions) only for **round spheres of symmetry** $S_{r_0}$ in Schwarzschild, without addressing non-round boundaries or local Bartnik mass minimization, while An–Huang (2024, arXiv:2206.00079) covered only **generic** analytic foliations without identifying explicit non-round surfaces or establishing mass minimization.

Our Theorem 1 resolves the strict stability question for the entire 3D spatial Schwarzschild family ($m \in \mathbb{R}$, $r_0 > 2\max(0, m)$), thereby expanding the rigorously confirmed domain of validity of **both** Bartnik conjectures from near-Euclidean exteriors (small mass) to **all** smooth exterior domains of Schwarzschild of arbitrary positive or negative mass and their non-Schwarzschild static vacuum perturbations. Determining the full global boundary of validity of the two conjectures far from both Euclidean and Schwarzschild metrics—including explicit quantitative non-existence thresholds in Anderson's Theorem 3.5 and global fold/non-uniqueness loci—remains open.

## Derivation

### 1. Setup, $O(3)$-Decomposition, and Smooth Density

Fix $m \in \mathbb{R}$, $r_0 > 2\max(0, m)$, $q \in (\frac{1}{2}, 1)$, and $\alpha \in (0, 1)$. On $M_{r_0} = [r_0, \infty) \times S^2$ with $g_m = N^{-1} dr^2 + r^2 \gamma_{S^2}$, $N(r) = 1 - \frac{2m}{r}$, and $u_m(r) = N(r)^{1/2}$, note that $g_m - g_{\mathbb{E}} \in C^\infty_{-q}(M_{r_0})$, $u_m - 1 \in C^\infty_{-q}(M_{r_0})$, and $u_m d\mu_{g_m} = r^2 dr\, d\sigma_{S^2}$.

Let $\mathcal{F}_{u_m}(g) = 16\pi m_{\mathrm{ADM}}(g) - \int_{M_{r_0}} u_m R_g\, d\mu_g + 2\int_{S_{r_0}} u_m H_g\, d\sigma_\gamma$, and let $T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) = \{h \in C^{2,\alpha}_{-q}(M_{r_0}) : R'_{g_m}(h) = 0 \text{ in } M_{r_0},\; h^\intercal = 0,\; H'_{g_m}(h) = 0 \text{ on } S_{r_0}\}$. By An–Huang (2026, Lemma 2.6 and Lemma 3.2), $\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h, h) = Q_{g_m, u_m}(h, h)$ is continuous in the energy norm $\|\nabla_{g_m} h\|_{L^2}$ among tensors with $h^\intercal = 0$.

#### Lemma 1 (Smooth Finite-Harmonic Density)
The subspace of smooth finite-spherical-harmonic tensors in $T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \cap C^\infty_{-q}(M_{r_0})$ is dense in $T_{g_m}\mathscr{C}_{g_m}(M_{r_0})$ with respect to $\|\nabla_{g_m}(\cdot)\|_{L^2(M_{r_0})}$.

*Proof.* Let $h \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \subset C^{2,\alpha}_{-q}(M_{r_0})$. Using a smooth radial cutoff $\chi_R$ supported in $[r_0, 2R]$ ($\chi_R \equiv 1$ on $[r_0, R]$) and $|\nabla h| = O(r^{-q-1})$, $|h| = O(r^{-q})$ with $q > \frac{1}{2}$, we have $\|\nabla(\chi_R h - h)\|_{L^2}^2 = O(R^{1-2q}) \to 0$. On $[r_0, 2R] \times S^2$, since $h_{AB} \in C^{2,\alpha}$ vanishes on $S_{r_0}$, we can write $h_{AB}(r, \omega) = (r - r_0) f_{AB}(r, \omega)$ with $f_{AB} \in C^{1,\alpha}$; mollifying $f_{AB}$ and the remaining components yields $h^{(j)} \in C^\infty_c(\overline{M_{r_0}})$ with $(h^{(j)})^\intercal = 0$ on $S_{r_0}$ and $\|\nabla(h^{(j)} - h)\|_{L^2} \to 0$. By An–Huang (2026, Proposition 4.1, Lemma 4.2, and Theorem 3.1), there exist unique $(k^{(j)}, v^{(j)}) \in C^\infty_{-q}(M_{r_0})$ (smooth by elliptic regularity of the complementing elliptic boundary value problem with smooth compactly supported data) solving $R'_{g_m}(k^{(j)}) = R'_{g_m}(h^{(j)})$, $\Delta_{g_m} k^{(j)} + L_{g_m}^* v^{(j)} = 0$ in $M_{r_0}$, and $k^{(j)} = 0$, $H'_{g_m}(k^{(j)}) = H'_{g_m}(h^{(j)})$ on $S_{r_0}$. Since $R'_{g_m}(h) = 0$, $H'_{g_m}(h) = 0$, and $(h^{(j)} - h)^\intercal = 0$, applying An–Huang (2026, eq. (2.5), (3.1), (3.2), and the $H^{1/2}(S_{r_0})$–$H^{-1/2}(S_{r_0})$ trace duality estimate (3.4) together with the weighted Poincaré inequality, Lemma 2.1) gives
$$\|\nabla k^{(j)}\|_{L^2}^2 = \int_{M_{r_0}} v^{(j)} R'_{g_m}(h^{(j)} - h)\, d\mu_{g_m} - 2\int_{S_{r_0}} v^{(j)} H'_{g_m}(h^{(j)} - h)\, d\sigma \le C \|\nabla v^{(j)}\|_{L^2} \|\nabla(h^{(j)} - h)\|_{L^2} \le C' \|\nabla k^{(j)}\|_{L^2} \|\nabla(h^{(j)} - h)\|_{L^2},$$
so $\|\nabla k^{(j)}\|_{L^2} \to 0$. Thus $\hat h^{(j)} := h^{(j)} - k^{(j)} \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \cap C^\infty_{-q}(M_{r_0})$ satisfies $\|\nabla(\hat h^{(j)} - h)\|_{L^2} \to 0$. By $O(3)$-invariance of $(g_m, u_m)$, truncating $\hat h^{(j)}$ to spherical harmonics of degree $\ell \le L_0$ preserves $T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \cap C^\infty_{-q}(M_{r_0})$ and converges to $\hat h^{(j)}$ in $\|\nabla(\cdot)\|_{L^2}$ as $L_0 \to \infty$. $\square$

Since the quotient seminorm satisfies $\bigl|\|[h_1]\|_E - \|[h_2]\|_E\bigr| \le \|\nabla(h_1 - h_2)\|_{L^2}$ and $Q_{g_m, u_m}$ is continuous in $\|\nabla(\cdot)\|_{L^2}$ when $h^\intercal = 0$, it suffices to prove $\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h, h) \ge \lambda(m, r_0) \|\nabla(h + \mathcal{L}_X g_m)\|_{L^2}^2$ mode by mode for smooth tensors $h \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \cap C^\infty_{-q}(M_{r_0})$ with an explicit $X \in \mathcal{X}(M_{r_0})$ in the same harmonic sector, and sum finitely and orthogonally over $(\ell, m_{\mathrm{az}}, \pm)$ with $\ell \le L_0$.

#### Spherical Harmonic Basis and $S^2$ Identities
Let $\{Y_{\ell, m_{\mathrm{az}}}\}$ be real $L^2(S^2)$-orthonormal spherical harmonics with $\Delta_{S^2} Y = -L Y$, $L := \ell(\ell+1)$, and for $\ell \ge 2$ define $\lambda_\ell := \frac{L - 2}{2} = \frac{(\ell-1)(\ell+2)}{2} \ge 2$ (abbreviated $\lambda$ below when unambiguous). Define the traceless Hessian $\mathring H_{AB} := \nabla_{S^2,A} \nabla_{S^2,B} Y + \frac{L}{2} Y \gamma_{AB}$ (for $\ell \ge 2$), the normalized odd-parity vector harmonic $V_A := L^{-1/2} \epsilon_A{}^B \nabla_{S^2,B} Y$ (for $\ell \ge 1$), and $T_{AB} := \nabla_{S^2,A} V_B + \nabla_{S^2,B} V_A$ (for $\ell \ge 2$). On the unit sphere $(S^2, \gamma_{S^2})$ (Gauss curvature $K \equiv 1$), integration by parts and the Bochner identity give:
$$\int_{S^2} Y^2 = 1, \quad \int_{S^2} |\nabla_{S^2} Y|^2 = L, \quad \int_{S^2} |\mathring H|^2 = \lambda L, \quad \int_{S^2} |\nabla_{S^2} \mathring H|^2 = \lambda L(L-4), \quad \nabla_{S^2}^B \mathring H_{AB} = -\lambda \nabla_{S^2,A} Y,$$
$$\int_{S^2} |V|^2 = 1, \quad \int_{S^2} |\nabla_{S^2} V|^2 = L-1, \quad \int_{S^2} |T|^2 = 4\lambda, \quad \int_{S^2} |\nabla_{S^2} T|^2 = 4\lambda(L-4), \quad \nabla_{S^2}^B T_{AB} = -2\lambda V_A.$$
Every symmetric $(0,2)$-tensor $h$ decomposes $O(3)$-orthogonally into:
- **Even parity ($\ell \ge 0$):** $h_{rr} = \frac{A(r)}{N(r)} Y$, $h_{rA} = B(r)\nabla_{S^2,A} Y$, $h_{AB} = r^2 K(r) \gamma_{AB} Y + r^2 G(r) \mathring H_{AB}$ (with $B=G=0$ for $\ell=0$, $G=0$ for $\ell=1$). Under an even-parity gauge $X = \alpha(r) Y \partial_r + \beta(r) \nabla_{S^2}^A Y \partial_A$ ($\alpha(r_0) = \beta(r_0) = 0$):
  $$\delta A = 2\alpha' - \frac{N'}{N}\alpha, \qquad \delta B = \frac{\alpha}{N} + r^2\beta', \qquad \delta K = \frac{2\alpha}{r} - L\beta, \qquad \delta G = 2\beta.$$
- **Odd parity ($\ell \ge 1$):** $h_{rr} = 0$, $h_{rA} = h_1(r) V_A$, $h_{AB} = h_2(r) T_{AB}$ (with $h_2 = 0$ for $\ell=1$). Under an odd-parity gauge $X^r = 0$, $X_A = \xi(r) V_A$ ($\xi(r_0) = 0$):
  $$\delta h_1 = r^2\left(\frac{\xi}{r^2}\right)', \qquad \delta h_2 = \xi.$$

For $h \in C^\infty_{-q}(M_{r_0})$ with $q \in (\frac{1}{2}, 1)$, the orthonormal fall-off rates are $A, K, G = O(r^{-q})$, $B, h_1 = O(r^{1-q})$, $h_2 = O(r^{2-q})$, with each radial derivative adding one power of $r^{-1}$.

---

### 2. Exact Radial ADM Reduction of $\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h, h)$

#### Proposition 1 (Exact Nonlinear ADM Identity on Fixed Spherical Slices)
Let $g = (\alpha^2 + |\beta|_\gamma^2) dr^2 + 2\beta_A dr\, dx^A + \gamma_{AB} dx^A dx^B$ be any smooth Riemannian metric on $[r_0, R] \times S^2$ with fixed spherical slices $\gamma_{AB} = r^2 (\gamma_{S^2})_{AB}$, outward unit normal $\nu = \alpha^{-1}(\partial_r - \beta^A \partial_A)$, second fundamental form $K_{AB} = \frac{1}{2\alpha}(\partial_r \gamma_{AB} - \nabla_{\gamma,A} \beta_B - \nabla_{\gamma,B} \beta_A)$, and mean curvature $H = \gamma^{AB} K_{AB}$. Then for any radial function $u = u(r)$,
$$-\int_{[r_0, R]\times S^2} u R_g\, d\mu_g + 2\int_{S_{r_0}} u H\, d\sigma_\gamma = 2\int_{S_R} u H\, d\sigma_\gamma + \int_{r_0}^R \int_{S_r} \Bigl[u\alpha\bigl(|K|_\gamma^2 - H^2 - R_\gamma\bigr) - 2 u' H\Bigr] d\sigma_\gamma\, dr.$$

*Proof.* In Riemannian signature, the traced Gauss equation $R_g - 2\operatorname{Ric}_g(\nu, \nu) = R_\gamma - H^2 + |K|_\gamma^2$ and the Riccati equation $\nu(H) = -\alpha^{-1}\Delta_\gamma \alpha - |K|_\gamma^2 - \operatorname{Ric}_g(\nu, \nu)$ (using $\nabla_\nu \nu = -\nabla_\gamma \ln \alpha$) combine to give the exact identity
$$R_g = R_\gamma - |K|_\gamma^2 - H^2 - 2\alpha^{-1}\bigl(\partial_r H - \beta^A \nabla_{\gamma,A} H + \Delta_\gamma \alpha\bigr).$$
Multiplying by $u(r)\, d\mu_g = u(r)\alpha \sqrt{\det\gamma}\, dr\, d^2x$: the term $\int_{S_r} u \Delta_\gamma \alpha\, d\sigma_\gamma$ vanishes identically; integrating $\partial_r H$ by parts in $r$ and $\beta^A \nabla_{\gamma,A} H$ by parts on $S_r$, and using $\partial_r \sqrt{\det\gamma} = (\alpha H + \operatorname{div}_\gamma \beta)\sqrt{\det\gamma}$, the $\operatorname{div}_\gamma \beta$ terms cancel and the $r = r_0$ boundary term $+2\int_{S_{r_0}} u H\, d\sigma_\gamma$ cancels the Gibbons–Hawking–York term identically. $\square$

Along a 1-parameter family $g_\varepsilon = g_m + \varepsilon h$ with $h \in C^\infty_{-q}(M_{r_0})$ and $h_{AB} \equiv 0$ everywhere: the ADM flux integral in $\mathcal{F}_{u_m}(g_\varepsilon)$ is linear in $\varepsilon$ (zero second derivative), and $\left.\frac{d^2}{d\varepsilon^2}\right|_{\varepsilon=0}\left(2\int_{S_R} u_m(R) H_{g_\varepsilon}\, d\sigma_\gamma\right) = O(R^{1-2q}) \to 0$ as $R \to \infty$ because $q > \frac{1}{2}$. Setting $\alpha_0 := N^{-1/2} = u_m^{-1}$ and using the Schwarzschild identity $\frac{4 u_m'}{r} = \frac{2 u_m}{r^2}(\alpha_0^2 - 1)$, direct expansion to $O(\varepsilon^2)$ yields:

1. **Odd parity ($\ell \ge 1$) in Regge–Wheeler gauge ($h_2 \equiv 0$, $h_{rA} = h_1(r) V_A$):** Here $\alpha = \alpha_0 + O(\varepsilon^2)$ (contributing zero at $O(\varepsilon^2)$ because $\partial_\alpha(\alpha + \alpha_0^2 \alpha^{-1})|_{\alpha_0} = 0$), $H = \frac{2}{r\alpha}$, and $\mathring K_{AB} = -\frac{\varepsilon}{2\alpha} h_1 T_{AB}$. Hence
   $$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{odd}}, h_{\mathrm{odd}}) = (L - 2)\int_{r_0}^\infty \frac{N(r)}{r^2}\, Q_{\mathrm{odd}}(r)^2 \, dr = 2\lambda \int_{r_0}^\infty N(r) r^2 q(r)^2 \, dr,$$
   where $Q_{\mathrm{odd}} := h_1 - r^2(h_2/r^2)'$ and $q(r) := r^{-2} Q_{\mathrm{odd}}(r)$ are gauge invariant.
2. **Even parity ($\ell \ge 2$) in GK-gauge ($K \equiv 0, G \equiv 0$, $h_{rr} = \frac{A}{N} Y$, $h_{rA} = B\nabla_{S^2,A} Y$):** Here $\alpha = \alpha_0(1 + \frac{1}{2}\varepsilon A Y + O(\varepsilon^2))$, $H = \frac{2}{r\alpha}(1 + \varepsilon \frac{L B Y}{2r})$, and $\mathring K_{AB} = -\frac{\varepsilon}{\alpha} B \mathring H_{AB}$. Expanding $u_m \alpha(|\mathring K|^2 - \frac{1}{2} H^2 - \frac{2}{r^2}) - 2 u_m' H$ to $O(\varepsilon^2)$ and integrating over $S^2$ (using $\int |\mathring H|^2 = \frac{1}{2} L(L-2)$, where the $\frac{L^2 N}{r^2} B^2$ terms cancel identically!) gives the exact closed form
   $$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) = \int_{r_0}^\infty \left[ -A(r)^2 + \frac{L(1 + N(r))}{r}\, A(r) B(r) - \frac{2 L N(r)}{r^2}\, B(r)^2 \right] dr.$$

---

### 3. Low Multipoles ($\ell = 0$ and $\ell = 1$): Pure Gauge

For every $m \in \mathbb{R}$ and $r_0 > 2\max(0, m)$, every smooth mode of degree $\ell = 0$ or $\ell = 1$ in $T_{g_m}\mathscr{C}_{g_m}(M_{r_0})$ is identically pure gauge ($h = -\mathcal{L}_X g_m$ for an explicit $X \in \mathcal{X}(M_{r_0})$):

- **Odd $\ell = 1$:** $h_2 \equiv 0$. Set $\xi(r) := -r^2 \int_{r_0}^r \frac{h_1(s)}{s^2} ds$. Then $\xi(r_0) = 0$, $h_1 + r^2(\xi/r^2)' = 0$, and since $h_1(s)/s^2 = O(s^{-1-q})$ is integrable, $X^A = r^{-2}\xi(r) V^A = (-c + O(r^{-q})) V^A$ approaches a Euclidean rotational Killing field $Z \in \mathcal{Z}$ with $X - Z \in C^\infty_{1-q}(M_{r_0})$, so $X \in \mathcal{X}(M_{r_0})$.
- **Even $\ell = 0$:** Linearizing the spherically symmetric scalar curvature $R = \frac{2}{\tilde r^2}\frac{d}{d\tilde r}(\tilde r(1 - \tilde N))$ gives $R'_{g_m}(h) = 0 \iff \frac{d}{dr}[r N(r K' + K - A) - m K] = 0$. Since $h^\intercal = 0 \implies K(r_0) = 0$ and $H'_{g_m}(h) = 0 \implies r_0 K'(r_0) - A(r_0) = 0$, the integration constant vanishes: $A = r K' + \frac{r-3m}{r-2m} K$. Setting $\alpha(r) := -\frac{1}{2} r K(r)$ gives $\alpha(r_0) = 0$, $X = \alpha \partial_r \in C^\infty_{1-q}(M_{r_0}) \subset \mathcal{X}(M_{r_0})$, and $h + \mathcal{L}_X g_m \equiv 0$.
- **Even $\ell = 1$:** Here $G \equiv 0$, $K(r_0) = 0$, and $H'(h) = 0 \iff r_0 K'(r_0) + \frac{2}{r_0} B(r_0) - A(r_0) = 0$. Define
  $$\beta(r) := \frac{1}{r - 2m} \int_{r_0}^r \frac{s - 2m}{s^2}\left(\frac{s}{2 N(s)} K(s) - B(s)\right) ds, \qquad \alpha(r) := r\beta(r) - \frac{1}{2} r K(r).$$
  Then $\alpha(r_0) = \beta(r_0) = 0$; since $K(s) = O(s^{-q})$ and $B(s) = O(s^{1-q})$, the integrand is $O(s^{-q})$ with $q \in (\frac{1}{2}, 1)$, so its integral is $O(r^{1-q})$, giving $\beta(r) = O(r^{-q})$, $r\beta(r) = O(r^{1-q})$, and $\alpha(r) = O(r^{1-q})$ (with each radial derivative adding one power of $r^{-1}$). Hence $|X|_{g_m} = O(r^{1-q})$ and $X \in C^\infty_{1-q}(M_{r_0}) \subset \mathcal{X}(M_{r_0})$. The transformed tensor $\tilde h = h + \mathcal{L}_X g_m$ satisfies $\tilde K \equiv 0$, $\tilde B \equiv 0$, $\tilde A(r_0) = 0$ (from $H'(\tilde h) = 0$), and $R'(\tilde h) = \left(\frac{2N}{r}\tilde A' + \frac{4}{r^2}\tilde A\right) Y = 0$, forcing $\tilde A \equiv 0$.

---

### 4. Exact 1D Gradient Energy Formulas

Computing all covariant derivatives $\nabla_k h_{ij}$ from the Christoffel symbols $\Gamma^r_{rr} = -\frac{N'}{2N}$, $\Gamma^r_{AB} = -rN\gamma_{AB}$, $\Gamma^A_{rB} = \frac{1}{r}\delta^A_B$ and integrating over $S^2$ yields two exact 1D identities (verified to $< 1.3 \times 10^{-14}$ against direct 3D Christoffel computation in `verify.py` Test 3):

- **Odd parity** ($\tilde h_{rA} = r^2 p(r) V_A$, $\tilde h_{AB} = r^2 w(r) T_{AB}$, $\ell \ge 2$):
  $$\bigl\|\nabla_{g_m}\tilde h_{\mathrm{odd}}\bigr\|_{L^2}^2 = \int_{r_0}^\infty N^{-1/2}\Biggl\{ 2 N r^2\bigl[(r N^{1/2} p)'\bigr]^2 + 4\lambda N r^2 (w')^2 + 4\lambda(2\lambda - 2 + 2N) w^2 + \bigl(10 N^2 + (4\lambda + 2) N\bigr) r^2 p^2 - 16\lambda N r p w \Biggr\} dr.$$
- **Even parity** ($\tilde h = (\tilde A, \tilde B, \tilde K, \tilde G)$, $\ell \ge 2$):
  $$\begin{aligned}
  \bigl\|\nabla_{g_m}\tilde h_{\mathrm{even}}\bigr\|_{L^2}^2 &= \int_{r_0}^\infty N^{-1/2}\Biggl\{ N r^2 (\tilde A')^2 + L\left(\tilde A - \frac{2N\tilde B}{r}\right)^2 + 2 L N r^2\left[\left(\frac{N^{1/2}\tilde B}{r}\right)'\right]^2 \\
  &\quad + \frac{2N}{r^2}\left[\lambda L(\tilde B - r\tilde G)^2 + 2\left(r\tilde A - \frac{L}{2}\tilde B - r\tilde K\right)^2\right] + N r^2\bigl(2(\tilde K')^2 + \lambda L (\tilde G')^2\bigr) \\
  &\quad + 2 L \tilde K^2 + \lambda L(L-4)\tilde G^2 + \frac{6 L N^2}{r^2}\tilde B^2 + \frac{4 L N}{r}\tilde K\tilde B - \frac{4\lambda L N}{r}\tilde G\tilde B \Biggr\} dr.
  \end{aligned}$$

---

### 5. Proof of Strict Stability in the Odd-Parity Sector ($\ell \ge 2$, All $m \in \mathbb{R}$)

Given a smooth odd-parity mode $(h_1, h_2)$ with $h_2(r_0) = 0$, let $q = r^{-2}(h_1 - r^2(h_2/r^2)') = O(r^{-1-q})$. Let $w$ be the unique smooth minimizer of $\int_{r_0}^\infty \left[\frac{1}{2} N^{1/2} r^2 (q + w')^2 + \lambda N^{-1/2} w^2\right] dr$ over $w(r_0) = 0$, $w(\infty) = 0$, solving the Euler–Lagrange ODE
$$\bigl(r^2 N^{1/2} p\bigr)' = 2\lambda N^{-1/2} w, \qquad p := q + w'.$$
At large $r$, the homogeneous equation $-(r^2 w')' + 2\lambda w = 0$ has characteristic roots $\gamma_\pm = \frac{-1 \pm \sqrt{1 + 8\lambda}}{2}$ ($\gamma_+ > 1$, $\gamma_- < -2$), while the right-hand side $(r^2 N^{1/2} q)' = O(r^{-q})$, so $w \in C^\infty_{-q}(M_{r_0})$. Thus $\xi := r^2 w - h_2$ vanishes at $r_0$ and generates an admissible gauge $X \in \mathcal{X}(M_{r_0})$ with $\tilde h_{\mathrm{odd}} = h_{\mathrm{odd}} + \mathcal{L}_X g_m = (r^2 p, r^2 w)$.

Integrating $-2\int_{r_0}^\infty (N^{1/2} r^2 p) w'\, dr = +4\lambda \int_{r_0}^\infty N^{-1/2} w^2\, dr$ by parts (zero boundary terms at $r_0$ by $w(r_0) = 0$ and at $\infty$ since $r^2 N^{1/2} p w = O(r^{1-2q}) \to 0$) yields the exact Pythagorean identity
$$\int_{r_0}^\infty N^{1/2} r^2 q^2\, dr = \int_{r_0}^\infty N^{1/2} r^2 p^2\, dr + \int_{r_0}^\infty N^{1/2} r^2 (w')^2\, dr + 4\lambda \int_{r_0}^\infty N^{-1/2} w^2\, dr.$$
Using the ODE to eliminate the derivative $(r N^{1/2} p)' = \frac{2\lambda}{r N^{1/2}} w - N^{1/2} p$ in the 1D gradient norm gives
$$\bigl\|\nabla_{g_m}\tilde h_{\mathrm{odd}}\bigr\|_{L^2}^2 = \int_{r_0}^\infty \Bigl\{ 4\lambda N^{1/2} r^2 (w')^2 + \bigl(16\lambda^2 - 8\lambda(1-N)\bigr) N^{-1/2} w^2 + \bigl(4\lambda + 2 + 12N\bigr) N^{1/2} r^2 p^2 - 24\lambda N^{1/2} r p w \Bigr\} dr.$$
Writing $\tilde X := \sqrt{2\lambda}\, N^{1/4} r p$ and $\tilde Y := \sqrt{8}\lambda\, N^{-1/4} w$, the non-derivative integrand equals $(\tilde X, \tilde Y) M_{2\times 2} (\tilde X, \tilde Y)^T$ where
$$M_{2\times 2} = \begin{pmatrix} 2 + \dfrac{1 + 6N}{\lambda} & -\dfrac{3\sqrt{N}}{\sqrt{\lambda}} \\[8pt] -\dfrac{3\sqrt{N}}{\sqrt{\lambda}} & 2 - \dfrac{1 - N}{\lambda} \end{pmatrix}.$$

- **Case $m \ge 0$ ($0 < N \le 1$, $\lambda \ge 2$):** Every diagonal entry and off-diagonal magnitude is bounded above by its value at $(N = 1, \lambda = 2)$, where $M_{2\times 2} = \begin{pmatrix} 11/2 & -3/\sqrt{2} \\ -3/\sqrt{2} & 2 \end{pmatrix}$ has trace $\frac{15}{2}$, determinant $\frac{13}{2}$, and top eigenvalue **exactly** $\frac{13}{2}$. Since $4\lambda = 2 \cdot (2\lambda) \le \frac{13}{2}(2\lambda)$ on the $(w')^2$ term and $N(r) \ge u_m(r_0) N(r)^{1/2}$ on $[r_0, \infty)$,
  $$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{odd}}, h_{\mathrm{odd}}) = 2\lambda \int_{r_0}^\infty N r^2 q^2\, dr \ge \frac{2}{13}\sqrt{1 - \frac{2m}{r_0}}\, \bigl\|\nabla_{g_m}\tilde h_{\mathrm{odd}}\bigr\|_{L^2}^2 \ge \frac{2}{13}\sqrt{1 - \frac{2m}{r_0}}\, \|[h_{\mathrm{odd}}]\|_E^2.$$
- **Case $m < 0$ ($1 \le N \le N_0 = 1 + 2|m|/r_0$, $\lambda \ge 2$):** Since $M_{2\times 2}$ is positive definite, $\lambda_{\max}(M_{2\times 2}) \le \operatorname{tr}(M_{2\times 2}) = 4 + \frac{7N}{\lambda} \le 4 + \frac{7}{2} N_0$. Since $N(r) \ge N(r)^{1/2}$ for $m < 0$,
  $$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{odd}}, h_{\mathrm{odd}}) \ge \frac{2}{8 + 7 N_0}\, \bigl\|\nabla_{g_m}\tilde h_{\mathrm{odd}}\bigr\|_{L^2}^2 \ge \frac{2}{8 + 7 N_0}\, \|[h_{\mathrm{odd}}]\|_E^2.$$

---

### 6. Proof of Strict Stability in the Even-Parity Sector ($\ell \ge 2$, $m \ge 0$)

Given a smooth even-parity mode $(A, B, K, G) \in T_{g_m}\mathscr{C}_{g_m}(M_{r_0}) \cap C^\infty_{-q}(M_{r_0})$, first apply the algebraic GK-gauge transformation $\beta_1 = -\frac{1}{2} G$, $\alpha_1 = -\frac{1}{2} r(K + \frac{L}{2} G)$ (both vanish at $r_0$ since $K(r_0) = G(r_0) = 0$, and $X_1 \in C^\infty_{1-q}(M_{r_0}) \subset \mathcal{X}(M_{r_0})$) to set $K \equiv G \equiv 0$.

In GK-gauge, the boundary condition $H'(h) = 0$ on $S_{r_0}$ and the interior constraint $R'(h) = 0$ take the exact form
$$W(r_0) = 0, \qquad W(r) := r A(r) - L B(r),$$
$$N W' + \left(\lambda + 2 - N\right)\frac{W}{r} = -\frac{L \Lambda(r)}{r^2}\, B(r), \qquad \Lambda(r) := \lambda r + 3m.$$

#### Step 6.1: Exact Reduction to the Zerilli Functional with Zero Boundary Term
For $m \ge 0$ and $r \ge r_0 > 2m$, $\Lambda(r) = \lambda r + 3m > 0$ never vanishes. Define the Zerilli–Moncrief master variable
$$\Psi(r) := \frac{r N(r)}{\Lambda(r)}\, W(r) \implies \Psi(r_0) = 0, \quad \Psi = O(r^{1-q}), \quad \Psi' = O(r^{-q}).$$
Solving the constraint algebraically for $(A, B)$ in terms of $(\Psi, \Psi')$ yields
$$B(r) = -\frac{r}{L}\Psi' - \frac{1}{L}\left(\frac{\lambda+1}{N} - \frac{3m}{\Lambda}\right)\Psi, \qquad A(r) = -\Psi' + \left(\frac{3m - r}{r^2 N} + \frac{3m}{r\Lambda}\right)\Psi.$$
Substituting $A = \frac{W + LB}{r}$ and the expression for $B$ into the GK-gauge functional from Section 2 gives
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) = \int_{r_0}^\infty \left[\frac{2\lambda}{L} N \left(\frac{LB}{r}\right)^2 - \frac{2m}{r^2} W \frac{LB}{r} - \frac{W^2}{r^2}\right] dr = \int_{r_0}^\infty \bigl[P(W')^2 + 2 Q W' W + R_0 W^2\bigr] dr.$$
Integrating $2 Q W' W = Q(W^2)'$ by parts (zero boundary term at $r_0$ since $W(r_0) = 0$, and at $\infty$ since $Q W^2 = O(r^{1-2q}) \to 0$) and then substituting $W = \frac{\Lambda}{rN}\Psi$ and integrating the $\Psi \Psi'$ cross term by parts (again zero boundary term at $r_0$ since $\Psi(r_0) = 0$, and at $\infty$ since $P\mu\mu'\Psi^2 = O(r^{-2q}) \to 0$) yields the exact Zerilli identity with **zero boundary term**:
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) = \frac{2\lambda}{L} \int_{r_0}^\infty \left[ N(r)\, (\Psi')^2 + \frac{V_Z(r)}{N(r)}\, \Psi^2 \right] dr,$$
where
$$\frac{V_Z(r)}{N(r)} = \frac{2}{r^3 \Lambda(r)^2}\Bigl(\lambda^2(\lambda + 1) r^3 + 3m\lambda^2 r^2 + 9m^2\lambda r + 9m^3\Bigr) > 0.$$

#### Step 6.2: The Algebraic Horizon-Regular Gauge Representative $\tilde h_{\mathrm{even}}$
Now apply a second explicit gauge transformation $X_2 \in \mathcal{X}(M_{r_0})$ defined by
$$\alpha_2(r) := \frac{1}{2}\Psi(r), \qquad \beta_2(r) := \frac{1}{L r}\Psi(r).$$
Since $\Psi(r_0) = 0$ and $\Psi \in C^\infty_{1-q}(M_{r_0})$, $X_2$ vanishes identically on $S_{r_0}$ and lies in $\mathcal{X}(M_{r_0})$. Remarkably, in $\tilde h_{\mathrm{even}} := h_{\mathrm{GK}} + \mathcal{L}_{X_2} g_m$, **both $\Psi'(r)$ and every $N(r)^{-1}$ horizon factor cancel identically**, and $\tilde K \equiv 0$:
$$\tilde A(r) = -\frac{\lambda}{\Lambda(r)}\Psi(r), \qquad \tilde B(r) = -\frac{\lambda r}{L\Lambda(r)}\Psi(r), \qquad \tilde K(r) \equiv 0, \qquad \tilde G(r) = \frac{2}{L r}\Psi(r).$$

#### Step 6.3: Exact Rational Weighted Energy Identity and Nonnegative-Coefficient Proof
Compute the $u_m$-weighted Dirichlet energy $\int_{M_{r_0}} u_m |\nabla_{g_m}\tilde h_{\mathrm{even}}|^2 d\mu_{g_m}$ by multiplying the 1D integrand in Section 4 by $u_m = N^{1/2}$ (which removes all square roots of $N$!). Integrating the three $\Psi\Psi'$ cross terms $2 M_w(r)\Psi\Psi' = M_w(\Psi^2)'$ by parts (zero boundary terms since $\Psi(r_0) = 0$ and $M_w \Psi^2 = O(r^{1-2q}) \to 0$) produces the exact purely rational expression
$$\int_{M_{r_0}} u_m \bigl|\nabla_{g_m}\tilde h_{\mathrm{even}}\bigr|_{g_m}^2 d\mu_{g_m} = \int_{r_0}^\infty \Bigl[ P_w(r)\,(\Psi')^2 + Q_w(r)\,\Psi^2 \Bigr] dr,$$
where:
1. **Derivative coefficient $P_w(r)$:**
   $$P_w(r) = N(r)\left[\left(\frac{\lambda r}{\Lambda(r)}\right)^2\left(1 + \frac{2N(r)}{L}\right) + \frac{4\lambda}{L}\right] \le N(r)\left(1 + \frac{2}{L} + \frac{4\lambda}{L}\right) = \frac{3\lambda + 2}{\lambda} \cdot \frac{2\lambda}{L}\, N(r),$$
   since $\frac{\lambda r}{\Lambda} \le 1$ and $N \le 1$ for $m \ge 0$.
2. **Zeroth-order coefficient $Q_w(r)$:** Writing $s := r - 2m > 0$ and $\mu := \lambda - 2 \ge 0$, exact rational algebra (verified over $\mathbb{Q}$ in `verify.py` Test 4A) gives the exact polynomial identity
   $$\begin{aligned}
   (\lambda + 1) r^3 \Lambda(r)^4 \left[\frac{3\lambda + 2}{\lambda + 1}\frac{V_Z(r)}{N(r)} - Q_w(r)\right]
   &= m^5\bigl(60032 + 91002\mu + 54238\mu^2 + 15880\mu^3 + 2280\mu^4 + 128\mu^5\bigr) \\
   &\quad + m^4 s\bigl(63684 + 109480\mu + 73811\mu^2 + 24432\mu^3 + 3980\mu^4 + 256\mu^5\bigr) \\
   &\quad + m^3 s^2\bigl(23016 + 45168\mu + 35034\mu^2 + 13434\mu^3 + 2550\mu^4 + 192\mu^5\bigr) \\
   &\quad + m^2 s^3\bigl(2848 + 6840\mu + 6500\mu^2 + 3050\mu^3 + 705\mu^4 + 64\mu^5\bigr) \\
   &\quad + m s^4\bigl(176\mu + 328\mu^2 + 228\mu^3 + 70\mu^4 + 8\mu^5\bigr) \;\ge\; 0.
   \end{aligned}$$
   Every one of the 30 integer coefficients is nonnegative! Hence $Q_w(r) \le \frac{3\lambda + 2}{\lambda}\cdot\frac{2\lambda}{L}\frac{V_Z(r)}{N(r)}$ pointwise for all $r > 2m$, all $m \ge 0$, and all $\lambda \ge 2$.

Combining both bounds and using $\frac{\lambda}{3\lambda + 2} \ge \frac{1}{4}$ for $\lambda \ge 2$ and $u_m(r) \ge u_m(r_0)$ on $[r_0, \infty)$ yields
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) \ge \frac{\lambda}{3\lambda + 2}\int_{M_{r_0}} u_m \bigl|\nabla_{g_m}\tilde h_{\mathrm{even}}\bigr|_{g_m}^2 d\mu_{g_m} \ge \frac{1}{4}\sqrt{1 - \frac{2m}{r_0}}\, \|[h_{\mathrm{even}}]\|_E^2.$$
Taking $\min(\frac{2}{13}, \frac{1}{4}) = \frac{2}{13}$ proves Theorem 1(1).

---

### 7. Proof of Strict Stability in the Even-Parity Sector for Negative Mass ($m < 0$, All $r_0 > 0$)

Let $M := -m = |m| > 0$, so $N(r) = 1 + \frac{2M}{r} \in (1, N_0]$ with $N_0 := 1 + \frac{2M}{r_0}$ and $u_m(r) = N(r)^{1/2} > 1$ everywhere on $M_{r_0}$. In particular, $\|\nabla_{g_m}\tilde h\|_{L^2}^2 \le \int_{M_{r_0}} u_m |\nabla_{g_m}\tilde h|^2 d\mu_{g_m}$.

#### Case 7A: High Modes $\lambda \ge \max(2, 6M/r_0)$ (All Modes when $r_0 \ge 3M$)
For $\lambda \ge \max(2, 6M/r_0)$, we have $\lambda r \ge 6M$ on $[r_0, \infty)$, so $\Lambda(r) = \lambda r - 3M \ge \frac{1}{2}\lambda r > 0$ has no zero, and our Zerilli reduction and algebraic gauge representative $\tilde h_{\mathrm{even}}$ apply verbatim. Setting $x := \frac{3M}{\lambda r} \in (0, \frac{1}{2}]$, we have $\frac{\lambda r}{\Lambda} = \frac{1}{1-x} \le 2$ and $\frac{2N(r)}{L} = \frac{1 + 2M/r}{\lambda + 1} \le \frac{1 + \lambda/3}{\lambda + 1} < \frac{2}{3}$, so
$$P_w(r) = N(r)\left[\frac{1}{(1-x)^2}\left(1 + \frac{2N(r)}{L}\right) + \frac{4\lambda}{L}\right] \le N(r)\left(4\cdot\frac{5}{3} + 2\right) = \frac{26}{3} N(r) \le 13\cdot\frac{2\lambda}{L}\, N(r).$$
For $Q_w(r)$, writing $t := \lambda r - 6M \ge 0$ and $\mu := \lambda - 2 \ge 0$, exact rational algebra (verified over $\mathbb{Q}$ in `verify.py` Test 4B) gives
$$\begin{aligned}
\lambda^3(\lambda+1) r^3 \Lambda(r)^4 \left[4\frac{\lambda}{\lambda+1}\frac{V_Z(r)}{N(r)} - Q_w(r)\right]
&= M^5\bigl(311904 + 517536\mu + 316224\mu^2 + 84024\mu^3 + 8154\mu^4\bigr) \\
&\quad + M^4 t\bigl(188496 + 327744\mu + 210168\mu^2 + 58608\mu^3 + 5949\mu^4\bigr) \\
&\quad + M^3 t^2\bigl(39408 + 76728\mu + 54468\mu^2 + 16626\mu^3 + 1824\mu^4\bigr) \\
&\quad + M^2 t^3\bigl(2848 + 8000\mu + 7116\mu^2 + 2540\mu^3 + 313\mu^4\bigr) \\
&\quad + M t^4\bigl(440\mu + 576\mu^2 + 246\mu^3 + 34\mu^4\bigr) \\
&\quad + t^5\bigl(24\mu + 32\mu^2 + 14\mu^3 + 2\mu^4\bigr) \;\ge\; 0.
\end{aligned}$$
All 30 integer coefficients are nonnegative! Hence $Q_w(r) \le 4\cdot\frac{2\lambda}{L}\frac{V_Z}{N} \le 13\cdot\frac{2\lambda}{L}\frac{V_Z}{N}$, yielding
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) \ge \frac{1}{13}\int_{M_{r_0}} u_m \bigl|\nabla_{g_m}\tilde h_{\mathrm{even}}\bigr|_{g_m}^2 d\mu_{g_m} \ge \frac{1}{13}\|[h_{\mathrm{even}}]\|_E^2.$$
When $r_0 \ge 3M$, there are no low modes and $\frac{2}{8 + 7N_0} \ge \frac{6}{59} > \frac{1}{13}$, proving $\lambda(m, r_0) \ge \frac{1}{13}$.

#### Case 7B: Low Modes $2 \le \lambda < 6M/r_0$ (Only when $0 < r_0 < 3M$, i.e., $N_0 > \frac{5}{3}$)
For these finitely many modes, $\Lambda(r) = \lambda r - 3M$ vanishes at $r_* = 3M/\lambda \in (r_0, \infty)$, so we bypass $\Psi$ completely using an exact pole-free sum-of-squares identity in $(A, Z)$, where $Z(r) := r N(r)^{1/2} B(r)$.

In GK-gauge, $R'(h) = 0$ reads $r N A' + k A - \frac{L N^{1/2}}{r} Z' = 0$ with $k := \frac{L+2}{2} = \lambda + 2 \ge 4$, and $H'(h) = 0$ on $S_{r_0}$ reads $A(r_0) = \frac{L}{r_0^2 N_0^{1/2}} Z(r_0)$. For any smooth function $\gamma(r) = O(r^{-1})$, multiplying the constraint by $\left(-\frac{r\gamma}{L N^{1/2}} A + \frac{\gamma}{r N} Z\right)$ and integrating by parts on $[r_0, \infty)$ yields a **vanishing boundary term at $r_0$** (the coefficient of $\gamma(r_0) Z(r_0)^2$ is $-\frac{1}{2} + 1 - \frac{1}{2} = 0$ identically!) and vanishing boundary terms at $\infty$ ($O(r^{1-2q}) \to 0$). Adding this zero identity to $D^2\mathcal{F}_{u_m}$ gives
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) = \int_{r_0}^\infty \Bigl[ C_{AA}^{\mathrm{tot}} A^2 + C_{AZ}^{\mathrm{tot}} A Z + C_{ZZ}^{\mathrm{tot}} Z^2 \Bigr] dr,$$
where $C_{AZ}^{\mathrm{tot}} = -\gamma' + \frac{k}{r N}\gamma + \frac{L(1+N)}{r^2 N^{1/2}}$. Choose the unique decaying solution of $C_{AZ}^{\mathrm{tot}} \equiv 0$, written in $y := \frac{2M}{r} > 0$ as $\gamma(r) = -\frac{L}{r}(1+y)^{1/2} h_k(y)$, where $h_k$ satisfies the linear first-order ODE
$$y h_k'(y) = \frac{2k + 2 + 3y}{2(1+y)}\bigl(B_k(y) - h_k(y)\bigr), \qquad B_k(y) := \frac{4 + 2y}{2k + 2 + 3y}, \qquad h_k(0) = \frac{2}{k+1}.$$
Since $B_k'(y) = \frac{4(k-2)}{(2k+2+3y)^2} > 0$ for $k \ge 4$, $d(y) := B_k(y) - h_k(y)$ satisfies $y d' + \frac{2k+2+3y}{2(1+y)} d = y B_k'(y) > 0$ with $d(0) = 0$, whence $d(y) > 0$ for all $y > 0$. Immediately from the ODE, $h_k'(y) > 0$ for all $y > 0$, proving the two-sided bound
$$\frac{2}{k+1} < h_k(y) < \frac{4 + 2y}{2k + 2 + 3y} < \frac{2}{3} \qquad \forall\, y > 0,\; k \ge 4.$$
Substituting $y h_k'(y)$ algebraically into $C_{AA}^{\mathrm{tot}}$ and $C_{ZZ}^{\mathrm{tot}}$ yields
$$C_{AA}^{\mathrm{tot}}(y) = \frac{y}{2} + \frac{2k - 4 - 3y}{4}\, h_k(y), \qquad \frac{r^4}{L} C_{ZZ}^{\mathrm{tot}}(y) = \frac{2k - 4 + (k-3)y}{1+y} - \frac{(k-1)(2k - 4 - 3y)}{2(1+y)}\, h_k(y).$$
- For $C_{AA}^{\mathrm{tot}}$: if $3y \le 2k - 4$, $h_k > \frac{2}{k+1}$ gives $C_{AA}^{\mathrm{tot}} > \frac{k-2}{k+1} + \frac{(k-2)y}{2(k+1)} > \frac{k-2}{k+1}$; if $3y > 2k - 4$, $h_k < \frac{2}{3}$ gives $C_{AA}^{\mathrm{tot}} > \frac{k-2}{3} > \frac{k-2}{k+1}$.
- For $C_{ZZ}^{\mathrm{tot}}$: if $3y < 2k - 4$, $h_k < B_k(y)$ gives $\frac{r^4}{L} C_{ZZ}^{\mathrm{tot}} > \frac{2(k-2)(1+y)(4+3y)}{(1+y)(2k+2+3y)} = \frac{2(k-2)(4+3y)}{2k+2+3y} \ge \frac{4(k-2)}{k+1}$; if $3y \ge 2k - 4$, $h_k > \frac{2}{k+1}$ gives $\frac{r^4}{L} C_{ZZ}^{\mathrm{tot}} > \frac{4(k-2) + (k-2)(k+3)y}{(1+y)(k+1)} \ge \frac{4(k-2)}{k+1}$.

Since $\frac{k-2}{k+1} = \frac{L-2}{L+4} \ge \frac{2}{5}$ and $\frac{Z^2}{r^4} = \frac{N}{r^2} B^2$, we obtain the pole-free coercive bound
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) \ge \frac{2}{5}\left(I_A + 4 I_B\right), \qquad I_A := \int_{r_0}^\infty A^2 dr, \quad I_B := \int_{r_0}^\infty \frac{L N}{r^2} B^2 dr.$$

Finally, construct an admissible gauge $(\alpha_2, \beta_2)$ with $\alpha_2(r_0) = \beta_2(r_0) = 0$ via two decoupled 1D Dirichlet BVPs on $[r_0, \infty)$:
1. Solve $-\bigl(2N^{1/2}(2N^{1/2} u' + A)\bigr)' + \frac{8}{r^2} u = 0$, $u(r_0) = u(\infty) = 0$, and set $\alpha_2 := N^{1/2} u$, $\tilde A := 2N^{1/2} u' + A$. (Characteristic exponents at $\infty$ are $+2, -1$, so $u, \alpha_2 \in C^\infty_{1-q}$.) Testing with $u$ and using $2N^{1/2} u' = \tilde A - A$ yields the exact Pythagorean identity
   $$\int_{r_0}^\infty A^2 dr = \int_{r_0}^\infty \tilde A^2 dr + 4\int_{r_0}^\infty N(u')^2 dr + 16\int_{r_0}^\infty \frac{u^2}{r^2} dr,$$
   whence $\int \tilde A^2 \le I_A$, $\int N(u')^2 \le \frac{1}{4} I_A$, $\int \frac{u^2}{r^2} \le \frac{1}{16} I_A$, $\int (\alpha_2')^2 \le (\frac{1}{2} + \frac{N_0}{32}) I_A$, and from the ODE $(2N^{1/2}\tilde A)' = \frac{8u}{r^2}$ (using $|r N'| = N - 1 < N$), $\int N r^2 (\tilde A')^2 \le (2 + \frac{N_0}{2}) I_A$.
2. Set $B_1 := B + N^{-1}\alpha_2$, $q_1 := r^{-2} B_1$, so $J_1 := \int N r^2 q_1^2 dr \le \frac{1}{8} I_A + \frac{1}{2L}(4 I_B)$. Solve $\bigl(r^2 N^{1/2}(q_1 + \beta_2')\bigr)' = 4 N^{-1/2}\beta_2$, $\beta_2(r_0) = \beta_2(\infty) = 0$, and set $p_1 := q_1 + \beta_2'$, $\tilde B := r^2 p_1$. (Characteristic exponents at $\infty$ are $\frac{-1 \pm \sqrt{17}}{2}$, so $r\beta_2 \in C^\infty_{1-q}$.) The Pythagorean identity gives $\int N^{1/2} r^2 p_1^2 + \int N^{1/2} r^2 (\beta_2')^2 + 8\int N^{-1/2}\beta_2^2 \le J_1$ and $\int N^{1/2} r^2 ((N^{1/2}\tilde B/r)')^2 \le (4 + 2N_0) J_1$.

With $\tilde K = \frac{2\alpha_2}{r} - L\beta_2$ and $\tilde G = 2\beta_2$, bounding the cross terms in Section 4 via $4L N^{1/2}|\tilde K(r p_1)| \le 2L N^{-1/2}\tilde K^2 + 2L N^{3/2} r^2 p_1^2$ and $8\lambda L N^{1/2}|\beta_2(r p_1)| \le 4\lambda L N^{1/2} r^2 p_1^2 + 4\lambda L N^{1/2}\beta_2^2$ gives $\|\nabla_{g_m}\tilde h_{\mathrm{even}}\|_{L^2}^2 \le c_A I_A + c_J J_1$, where
$$c_A \le 2 + \tfrac{1}{2}N_0 + 2L + 24N_0^{1/2} + \tfrac{33}{4}N_0^{3/2} + 2L N_0^{1/2}, \qquad c_J \le L^3 + \tfrac{1}{2}\lambda L^2 + 3N_0 L^2 + \tfrac{5}{2}\lambda L N_0 + 9L^2 + 12\lambda L + 20L N_0 + 8L.$$
Using $\lambda < \frac{L}{2}$, $L < 6N_0$, and $N_0 > \frac{5}{3}$ yields $c_A < 26 N_0^3$, $\frac{c_J}{8} < 105 N_0^3$, and $\frac{c_J}{2L} < 42 N_0^3$, so $\|\nabla_{g_m}\tilde h_{\mathrm{even}}\|_{L^2}^2 \le 140 N_0^3 (I_A + 4 I_B)$ (verified in `verify.py` Test 6C). Hence
$$\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{even}}, h_{\mathrm{even}}) \ge \frac{2/5}{140 N_0^3} \|[h_{\mathrm{even}}]\|_E^2 = \frac{1}{350\, N_0^3} \|[h_{\mathrm{even}}]\|_E^2.$$
Since $\frac{1}{350 N_0^3} < \min\bigl(\frac{1}{13}, \frac{2}{8 + 7N_0}\bigr)$ for all $N_0 > \frac{5}{3}$, this completes Theorem 1(2).

---

### 8. Proof of the Sharp Upper Bound (Theorem 1(3))

Fix $\ell \ge 3$ (so $\lambda \ge 5$). In the exact 1D odd-parity gradient norm from Section 4, apply Cauchy–Schwarz to the cross term:
$$16\lambda N^{1/2} |r p w| \le 8\lambda(\lambda - 1) N^{-1/2} w^2 + \frac{8\lambda}{\lambda - 1} N^{3/2} r^2 p^2.$$
Since $\lambda \ge 5 \implies 10 - \frac{8\lambda}{\lambda - 1} \ge 0$, for **every** admissible gauge $w$ ($w(r_0) = 0$) and $p = q + w'$,
$$\|\nabla_{g_m}\tilde h_{\mathrm{odd}}\|_{L^2}^2 \ge \int_{r_0}^\infty \Bigl\{ 2 N^{1/2} r^2 \bigl[(r N^{1/2} p)'\bigr]^2 + 4\lambda N^{1/2} r^2 (w')^2 + 4\lambda N^{1/2} r^2 p^2 \Bigr\} dr.$$
Fix a nonzero envelope $\eta \in C^\infty_c((a, b))$ (with $(a, b) = (r_0 + \delta, r_0 + 2\delta)$ for $m \ge 0$, or $(R, 2R)$ for $m < 0$), set $w_0(r) := \eta(r)\sin(\omega r) \in C^\infty_c((a, b))$, and choose the odd-parity perturbation with $q := -w_0'$, so $w' = w_0' + p$. Substituting $w' = w_0' + p$ and integrating $8\lambda\int_a^b (r w_0')(r N^{1/2} p)\, dr = -8\lambda\int_a^b r w_0 (r N^{1/2} p)' dr - 8\lambda\int_a^b w_0 (r N^{1/2} p)\, dr$ by parts (zero boundary terms since $w_0 \in C^\infty_c((a, b))$), Cauchy–Schwarz yields
$$8\lambda r w_0 (r N^{1/2} p)' \le 2 N^{1/2} r^2 \bigl[(r N^{1/2} p)'\bigr]^2 + 8\lambda^2 N^{-1/2} w_0^2, \qquad 8\lambda w_0 (r N^{1/2} p) \le 8\lambda N^{1/2} r^2 p^2 + 2\lambda N^{1/2} w_0^2.$$
Both $p$-dependent terms cancel completely, giving the gauge-independent lower bound
$$\|[h_{\mathrm{odd}}]\|_E^2 = \inf_w \|\nabla_{g_m}\tilde h_{\mathrm{odd}}\|_{L^2}^2 \ge 4\lambda \int_a^b N^{1/2} r^2 (w_0')^2 dr - \int_a^b \bigl(8\lambda^2 N^{-1/2} + 2\lambda N^{1/2}\bigr) w_0^2 dr.$$
Since $\int_a^b N^{1/2} r^2 (w_0')^2 dr = \frac{\omega^2}{2}\int_a^b N^{1/2} r^2 \eta^2 dr + O(\omega)$ while the second integral is $O(1)$ as $\omega \to \infty$, dividing $\left.D^2\mathcal{F}_{u_m}\right|_{g_m}(h_{\mathrm{odd}}, h_{\mathrm{odd}}) = 2\lambda \int_a^b N r^2 (w_0')^2 dr \le 2\lambda (\sup_{[a, b]} u_m)\int_a^b N^{1/2} r^2 (w_0')^2 dr$ by $\|[h_{\mathrm{odd}}]\|_E^2$ and letting $\omega \to \infty$ gives $\lambda_{\mathrm{sharp}}(m, r_0) \le \frac{1}{2}\sup_{r \in [a, b]} u_m(r)$. Sending $\delta \to 0^+$ (for $m \ge 0$) or $R \to \infty$ (for $m < 0$) establishes $\lambda_{\mathrm{sharp}}(m, r_0) \le \frac{1}{2}\min\bigl(1, \sqrt{1 - 2m/r_0}\bigr)$.

---

### 9. Proof of Corollary 2

Let $\hat M \subset (2m_0, \infty) \times S^2$ have smooth connected compact boundary $\hat\Sigma$ enclosing $\{r = 2m_0\}$. Since $\hat\Sigma$ is compact, $\min_{\hat\Sigma} r > 2m_0$; pick $r_0 \in (2m_0, \min_{\hat\Sigma} r)$. Then $\hat M \subset M_{r_0}$, $\overline{M_{r_0}\setminus \hat M}$ is connected, $u_m > 0$ on $\hat M$, and $(M_{r_0}, g_m, u_m)$ is strictly stable by Theorem 1. Parts (1)–(3) follow directly by invoking Theorems 1, 2, and 3 of An–Huang (arXiv:2609.28101) (with the harmonic-orthogonal elliptic gauge projection on asymptotically flat manifolds with compact boundary from An–Huang 2024, Section 2 / 2026, Example 2.3). For the no-horizon condition in (3): on $M_{r_0}$, $H_{g_m}(S_r) = \frac{2}{r}\sqrt{1 - 2m/r} \ge \frac{2}{r}\min(1, \sqrt{1-2m/r_0}) > 0$; for any metric $g_1$ with $\|g_1 - g_m\|_{C^{2,\alpha}_{-q}(\hat M)} < \eta$, $H_{g_1}(S_r) = H_{g_m}(S_r) + O(\eta r^{-1-q}) > 0$ for all $r \ge r_0$ when $\eta$ is sufficiently small. By the maximum principle applied at the maximum of $r$ on any closed surface in $\hat M$, no closed minimal surface exists in $(\hat M, g_1)$. $\square$

## Verification

The standalone verification script `verify.py` (Python 3 with only stdlib, `numpy`, and `scipy`) independently checks all 8 components of the proof:

1. **Test 1:** 3D static vacuum equations $u\operatorname{Ric}_g - \nabla^2_g u = 0$, $\Delta_g u = 0$, $R_g = 0$ from full Christoffel symbols ($m \in \{+1, 0, -1\}$).
2. **Test 2:** Full 3D nonlinear second variation $\left.\frac{d^2}{d\varepsilon^2}\right|_{\varepsilon=0}\mathcal{F}_{u_m}(g_m + \varepsilon h)$ via 4th-order central finite differences against our odd-parity, even-parity $(A, B)$, and Zerilli formulas—including a full 3D $(r,\theta,\phi)$ non-axisymmetric $(\ell=2, m_{\mathrm{az}}=1)$ check and pure-gauge verification for $\ell=0, 1$.
3. **Test 3:** Exact 1D gradient energy formulas $\|\nabla_{g_m} h\|_{L^2}^2$ (odd and general even with $K \ne 0$) against direct 3D Christoffel covariant derivatives (agreement to $5.7\times 10^{-16}$–$1.3\times 10^{-14}$).
4. **Test 4:** Exact rational (`fractions.Fraction`) verification over $\mathbb{Q}$ of both 30-term nonnegative-coefficient polynomial identities ($m \ge 0$ and $m < 0$ high modes), plus end-to-end verification of $\tilde h_{\mathrm{even}} = h_{\mathrm{GK}} + \mathcal{L}_{X_2} g_m$ and $\int u_m |\nabla_{g_m}\tilde h_{\mathrm{even}}|^2 d\mu = \int (P_w(\Psi')^2 + Q_w \Psi^2) dr$ to $10^{-15}$.
5. **Test 5:** Odd-parity $2\times 2$ matrix bound ($\lambda_{\max} = \frac{13}{2} = 6.5$ exact) and finite-volume BVP solver verifying the Pythagorean identity ($< 2\times 10^{-14}$) and lower bounds.
6. **Test 6:** Negative-mass $h_k(y)$ ODE comparison bounds across $k \in [4, 100]$, zero-identity sum-of-squares across the Zerilli pole $r_* = 1.5$ ($m=-1, r_0=0.5, \ell=2$, agreement to $3.7\times 10^{-15}$), and explicit solution of both decoupled low-mode BVPs including the BVP 1 Pythagorean identity ($2.65\times 10^{-14}$).
7. **Test 7:** Schur-complement computation of the sharp coercivity constants across $(m, r_0)$ and localized high-frequency wavepacket check verifying the universal gauge-independent upper bound $\frac{1}{2}\min(1, u_m(r_0))$ (note that at very small $r_0 - 2m = 0.01$, a smooth global 18-polynomial basis cannot resolve boundary layers of thickness $\delta \ll 0.01$, which are instead captured directly by the localized wavepacket test).
8. **Test 8:** Uniform mean-convexity $r H_{g_m}(S_r) > 0$ of the coordinate sphere foliation for $m \in \{+1, 0, -1\}$.

### Actual Output of `python3 verify.py`

```text
PC-000024 Verification Suite: Strict Stability of 3D Spatial Schwarzschild

============================================================================
TEST 1: 3D Static Vacuum Equations (u Ric = Hess u, Delta u = 0, R = 0)
============================================================================
  m=+1.0, r0=2.05: |u Ric - Hess u|=1.27e-14, |Delta u|=3.12e-17, |R|=2.93e-15
  m=+1.0, r0=3.00: |u Ric - Hess u|=1.07e-14, |Delta u|=1.39e-17, |R|=1.41e-15
  m=+0.0, r0=1.00: |u Ric - Hess u|=1.07e-14, |Delta u|=0.00e+00, |R|=7.38e-15
  m=-1.0, r0=0.20: |u Ric - Hess u|=3.55e-14, |Delta u|=1.71e-13, |R|=2.98e-13
  m=-1.0, r0=2.50: |u Ric - Hess u|=1.34e-14, |Delta u|=4.16e-17, |R|=1.58e-15
  PASS (max residual = 2.98e-13)

============================================================================
TEST 2: Exact 3D Nonlinear Second Variation vs Closed-Form 1D Formulas
============================================================================
  [2A] Odd-parity (Regge-Wheeler gauge h2=0) vs (L-2) int (N/r^2) h1^2 dr:
    m=+1.0, r0=2.50, l=1: 3D=+0.0000000069, 1D=+0.0000000000, err=6.88e-09
    m=+1.0, r0=2.50, l=2: 3D=+0.4368101728, 1D=+0.4368101601, err=1.27e-08
    m=+1.0, r0=2.50, l=3: 3D=+1.0920254094, 1D=+1.0920254001, err=8.43e-09
    m=+1.0, r0=2.05, l=2: 3D=+0.4294651014, 1D=+0.4294651096, err=8.15e-09
    m=+0.0, r0=1.00, l=2: 3D=+3.7688361139, 1D=+3.7688361013, err=3.33e-09
    m=-1.0, r0=0.50, l=2: 3D=+29.0632219550, 1D=+29.0632219257, err=1.01e-09
  [2B] Even-parity (GK-gauge) vs AB-formula and Zerilli master formula:
    m=+1.0, r0=2.50, l=2: 3D=0.3683647262, AB=0.3683647235, Zerilli=0.3683647235 (err=7.27e-09, 3.13e-14)
    m=+1.0, r0=2.50, l=3: 3D=0.8941053840, AB=0.8941053817, Zerilli=0.8941053817 (err=2.61e-09, 3.53e-14)
    m=+1.0, r0=2.05, l=2: 3D=0.3836815966, AB=0.3836815962, Zerilli=0.3836815962 (err=1.11e-09, 1.57e-11)
    m=+0.0, r0=1.00, l=2: 3D=1.1771649941, AB=1.1771649855, Zerilli=1.1771649855 (err=7.35e-09, 1.45e-14)
    m=-1.0, r0=2.00, l=2: 3D=1.7294740296, AB=1.7294740194, Zerilli=1.7294740194 (err=5.94e-09, 6.29e-15)
  [2C] Non-axisymmetric 3D check (l=2, m_az=1, full (r, theta, phi) grid):
    l=2, m_az=1: 3D=0.3683647193, Zerilli=0.3683647235, rel_err=1.13e-08
  [2D] Low-multipole pure-gauge check (even l=0, even l=1, odd l=1):
    m=+1.0, r0=2.50: l=0 res=(4.4e-16, 1.1e-16), l=1 even res=(1.7e-16, 1.1e-15), odd l=1 res=7.8e-11
    m=-1.0, r0=0.50: l=0 res=(2.2e-16, 1.1e-16), l=1 even res=(4.4e-16, 8.9e-16), odd l=1 res=2.8e-10
  PASS (odd max err=1.27e-08, even max err=7.35e-09, m_az=1 err=1.13e-08)

============================================================================
TEST 3: Exact 1D Gradient Energy ||nabla_g h||^2 vs 3D Christoffel Norm
============================================================================
  l=2: odd rel_err=6.11e-15, even (K!=0) rel_err=5.67e-16
  l=3: odd rel_err=9.80e-15, even (K!=0) rel_err=2.54e-15
  l=5: odd rel_err=1.27e-14, even (K!=0) rel_err=2.14e-15
  PASS (max rel_err = 1.27e-14)

============================================================================
TEST 4: Exact Rational (Fraction) Polynomial Identities for Miracle Gauge
============================================================================
  [4A] m >= 0: Exact identity (lam+1) r^3 Lam^4 [((3lam+2)/(lam+1)) V_Z/N - Q_w] = P_+(s, mu)
       Verified over Q on 49 grid/out-of-sample points; ALL 30 integer coefficients >= 0!
  [4B] m < 0 (lam*r >= 6|m|): Exact identity lam^3(lam+1)r^3 Lam^4 [4(lam/(lam+1))V_Z/N - Q_w] = P_-(t, mu)
       Verified over Q on 42 grid/out-of-sample points; ALL 30 integer coefficients >= 0!
  [4C] End-to-end miracle gauge (m=+1.0, r0=2.50, l=2): gauge_err=2.22e-16, Pw/Qw_err=1.17e-15
  [4C] End-to-end miracle gauge (m=-1.0, r0=3.50, l=2): gauge_err=1.42e-16, Pw/Qw_err=3.09e-15
  PASS

============================================================================
TEST 5: Odd-Parity Explicit BVP Gauge, Pythagorean Identity & Matrix Bound
============================================================================
  [5A] max eigenvalue of M_{2x2} on (0,1] x [2,inf) = 6.500000000000 (exact 13/2 = 6.5)
  [5B] m=+1.0, r0=2.05, l=2: pyth_err=1.82e-14, D2F/||grad h~||^2=0.19753 >= lb=0.02403
  [5B] m=+1.0, r0=2.50, l=2: pyth_err=1.65e-14, D2F/||grad h~||^2=0.18492 >= lb=0.06880
  [5B] m=+1.0, r0=2.50, l=5: pyth_err=3.52e-16, D2F/||grad h~||^2=0.31368 >= lb=0.06880
  [5B] m=+0.0, r0=1.00, l=2: pyth_err=1.49e-14, D2F/||grad h~||^2=0.18533 >= lb=0.15385
  [5B] m=-1.0, r0=0.50, l=2: pyth_err=3.07e-15, D2F/||grad h~||^2=0.14612 >= lb=0.04651
  PASS

============================================================================
TEST 6: Negative-Mass ODE Bounds, Zero-Identity Across Pole, Low-Mode BVPs
============================================================================
  [6A] h_k(y) ODE & bounds verified for k in [4..100], y in [1e-3, 1e3] (max ODE res=3.32e-10)
  [6B] Zero-identity across pole r_*=1.5 (m=-1, r0=0.5, l=2): D2F=160.5310353971, sum-of-squares=160.5310353971 (rel_err=3.72e-15), lb=95.5261134455
  [6C] Low-mode decoupled BVPs (m=-1, r0=0.5, l=2, N0=5): bvp1_pyth=2.65e-14, D2F/||grad h~||^2=2.253058e-01 >= 1/(350 N0^3)=2.285714e-05
  PASS

============================================================================
TEST 7: Sharp Coercivity Constants vs Analytical Lower & Upper Bounds
============================================================================
     m    r0     u0 |  lb_odd  odd l=2  odd l=5 |  lb_evn  evn l=2  evn l=5 | ub=u0/2
  ------------------------------------------------------------------------
   0.0  1.00 1.0000 |  0.1538   0.1667   0.3478 |  0.2500   0.3415   0.4590 |  0.5000
   1.0  2.01 0.0705 |  0.0109   0.0439   0.0475 |  0.0176   0.0708   0.0752 |  0.0353
   1.0  2.05 0.1562 |  0.0240   0.0744   0.0816 |  0.0390   0.0968   0.1006 |  0.0781
   1.0  2.20 0.3015 |  0.0464   0.1122   0.1441 |  0.0754   0.1597   0.1616 |  0.1508
   1.0  2.50 0.4472 |  0.0688   0.1352   0.1995 |  0.1118   0.2287   0.2298 |  0.2236
   1.0  3.00 0.5774 |  0.0888   0.1486   0.2421 |  0.1443   0.2915   0.2925 |  0.2887
   1.0  5.00 0.7746 |  0.1192   0.1606   0.2970 |  0.1936   0.3318   0.3887 |  0.3873
   1.0 10.00 0.8944 |  0.1376   0.1646   0.3255 |  0.2236   0.3388   0.4392 |  0.4472
  -1.0  2.00 1.4142 |  0.0909   0.1666   0.4150 |  0.0004   0.3337   0.4911 |  0.5000
  -1.0  5.00 1.1832 |  0.1124   0.1679   0.3813 |  0.0769   0.3408   0.4778 |  0.5000

  High-frequency localized wavepacket upper-bound check (l=3, lam=5, all gauges):
    m=+1.0, [a,a+d]=[2.01,2.0102]: D2F/E_lb = 0.035442 vs target = 0.035267 (rel diff = 4.96e-03)
    m=+1.0, [a,a+d]=[2.05,2.0505]: D2F/E_lb = 0.078277 vs target = 0.078087 (rel diff = 2.44e-03)
    m=+1.0, [a,a+d]=[3.00,3.0010]: D2F/E_lb = 0.288723 vs target = 0.288675 (rel diff = 1.67e-04)
    m=-1.0, [a,a+d]=[500.00,501.0000]: D2F/E_lb = 0.500998 vs target = 0.500000 (rel diff = 2.00e-03)
  PASS

============================================================================
TEST 8: Strict Mean-Convexity of Coordinate Foliation S_r (No Horizons)
============================================================================
  m=+1.0, r0=2.01: inf_{r>=r0} (r * H(S_r)) = 0.141069 > 0 (no closed minimal surfaces)
  m=+1.0, r0=3.00: inf_{r>=r0} (r * H(S_r)) = 1.154701 > 0 (no closed minimal surfaces)
  m=+0.0, r0=1.00: inf_{r>=r0} (r * H(S_r)) = 2.000000 > 0 (no closed minimal surfaces)
  m=-1.0, r0=0.05: inf_{r>=r0} (r * H(S_r)) = 2.003996 > 0 (no closed minimal surfaces)
  PASS

============================================================================
ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in 4.83s!
============================================================================
```

## Sources

All sources listed below were directly downloaded and read in full:

1. Z. An and L.-H. Huang, *Strict Stability of the ADM Mass and Static Vacuum Extensions*, arXiv:2609.28101 (2026), <https://arxiv.org/abs/2609.28101>.
2. M. T. Anderson, *The Bartnik quasi-local mass conjectures*, Beijing J. Pure Appl. Math. **1** (2024), no. 2, 405–454, arXiv:2308.01202, <https://arxiv.org/abs/2308.01202>.
3. S. Alexakis, Z. An, A. Ellithy, and L.-H. Huang, *Existence of static vacuum extensions for Bartnik boundary data near Schwarzschild spheres*, Comm. Anal. Geom. **34** (2026), no. 2, 423–446, arXiv:2411.02802, <https://arxiv.org/abs/2411.02802>.
4. Z. An and L.-H. Huang, *Static vacuum extensions with prescribed Bartnik boundary data near a general static vacuum metric*, Ann. PDE **10** (2024), no. 1, Paper No. 6, arXiv:2206.00079, <https://arxiv.org/abs/2206.00079>.
5. M. T. Anderson and J. L. Jauregui, *Embeddings, immersions and the Bartnik quasi-local mass conjectures*, Ann. Henri Poincaré **20** (2019), no. 5, 1651–1698, arXiv:1611.08755, <https://arxiv.org/abs/1611.08755>.
6. M. Dahl and K. Kröncke, *Local and global scalar curvature rigidity of Einstein manifolds*, Math. Ann. **388** (2024), no. 1, 453–510, arXiv:2109.09556, <https://arxiv.org/abs/2109.09556>.

## Comparison with known results

**Earlier Physics Commons submissions:** There are 0 earlier Physics Commons submissions for PC-24 / PC-000024 (verified via the Physics Commons GitHub issues record).

| Result / Reference | Background Static Metric | Allowed Boundaries $\hat\Sigma$ | Strict Stability ($D^2\mathcal{F}_u \ge \lambda \|[\cdot]\|_E^2$) | Local Static Vacuum Extension | Local Bartnik Mass Minimizer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Miao (2003), Anderson (2015), An–Huang (2022) (as cited in `2609.28101`) | Euclidean $(\mathbb{R}^3, g_{\mathbb{E}}, 1)$ | Round sphere, star-shaped, generic | Not proved | Yes | No |
| An–Huang (2024, `2206.00079`) | General static vacuum (incl. Schwarzschild) | Generic (open dense) analytic foliations only | Not proved | Yes (generic analytic only) | No |
| Alexakis–An–Ellithy–Huang (2026, `2411.02802`), Ellithy (2026, as cited in `2609.28101`, `2411.02802`) | 3D Schwarzschild ($m \in \mathbb{R}$) | Round spheres of symmetry $S_{r_0}$ only | Not proved | Yes (round spheres only) | No |
| An–Huang (Sep 2026, `2609.28101`) | Euclidean $(\mathbb{R}^n, g_{\mathbb{E}}, 1)$ only | Any smooth connected $\partial\Omega \subset \mathbb{R}^n$ | Proved for Euclidean only (non-explicit $C_G$ on $\mathbb{R}^n\setminus\Omega$) | Yes (near Euclidean only) | Yes (near Euclidean only) |
| **This work (Theorem 1 & Corollary 2)** | **3D Schwarzschild ($m \in \mathbb{R}$, all $r_0 > 2\max(0, m)$)** | **Every smooth connected enclosing $\hat\Sigma \subset (2\max(0,m), \infty)\times S^2$** | **Proved across full $(m, r_0)$ space with explicit $\lambda(m, r_0)$ & sharp $O(\sqrt{1-2m/r_0})$ rate** | **Yes (every enclosing $\hat\Sigma$, arbitrary mass)** | **Yes (every enclosing $\hat\Sigma$ and all nearby non-Schwarzschild static extensions)** |

Key contrasts with the surrounding literature:

1. **Versus Huisken–Ilmanen (2001, as cited in Anderson, `2308.01202`):** Weak inverse mean curvature flow implies that a *round* Schwarzschild sphere $S_{r_0}$ is a global outer-minimizing Bartnik mass minimizer (hence weakly stable, $D^2\mathcal{F}_{u_m} \ge 0$), but yields neither strict $H^1$ coercivity ($\lambda > 0$), nor minimization for non-round spheres $\hat\Sigma \subset M_{\mathrm{Sch}}$, nor minimization for nearby non-Schwarzschild static vacuum extensions. Theorem 1 upgrades weak stability to quantitative strict stability, unlocking An–Huang (2026, `2609.28101`) Theorems 1–3 for arbitrary enclosing boundaries and non-Schwarzschild perturbations.
2. **Versus Dahl–Kröncke (2024, `2109.09556`):** The 4D ALF Riemannian Schwarzschild instanton $S^1 \times (2m, \infty) \times S^2$ has the Gross–Perry–Yaffe $\ell = 0$ negative mode and admits scalar-flat mass-decreasing perturbations. Our proof shows why the 3D time-symmetric spatial Schwarzschild slice behaves completely differently: the 3D scalar-flat constraint $R'(h) = 0$ together with the Bartnik boundary data $(h^\intercal = 0, H'(h) = 0)$ forces all $\ell = 0$ and $\ell = 1$ modes to be identically pure gauge, leaving only strictly stable $\ell \ge 2$ modes.
3. **Versus Anderson (2024, `2308.01202`, Theorem 3.5):** Anderson showed that non-round metrics $\gamma$ (with Morse Gauss curvature on $\{K_\gamma > 0\}$) admit no static vacuum extension when $0 < H < H_0(\gamma)$ is sufficiently small. Our sharp scaling $\lambda_{\mathrm{sharp}}(m, r_0) \asymp \sqrt{1 - 2m/r_0} \propto r_0 H_{r_0}$ illuminates the perturbative side of this boundary: as $r_0 \to 2m^+$ ($H_{r_0} \to 0$), strict stability holds for every fixed $r_0 > 2m$, but the coercivity constant degenerates linearly in $u_m(r_0) = \frac{1}{2} r_0 H_{r_0}$, shrinking the perturbative neighborhood around round spheres to zero in the horizon limit.
4. **Versus classical Schwarzschild Regge–Wheeler/Zerilli perturbation theory:** Standard linearized perturbation theory on the full exterior $(2m, \infty) \times S^2$ isolates gauge-invariant master variables for the linearized Einstein equations without Bartnik boundary constraints at $r = r_0$, without negative-mass Zerilli-pole elimination, and without quotient $H^1$-energy coercivity bounds. Our radial ADM identity in GK-gauge shows that the Bartnik condition $H'(h) = 0$ enforces $\Psi(r_0) = 0$ (making all boundary integration-by-parts terms vanish identically), while our algebraic horizon-regular gauge $\tilde h_{\mathrm{even}}$ and odd-parity BVP gauge convert master-variable positivity into explicit $H^1$-quotient coercivity across all $m \in \mathbb{R}$ and $r_0 > 2\max(0, m)$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-025 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
