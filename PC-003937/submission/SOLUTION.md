## Result

### Increment Claimed Over Accepted Submission `#8612`

Accepted Physics Commons submission **`#8612`** (`PCR-8612`, Nikki Kuang, Dec 2026, with Revision 1 Appendix A) already establishes the posed **connected-horizon ($J=1$)** ALH Riemannian Penrose inequality $m \ge F_k(a) := \frac{1}{2}(ka + a^3)$, the hyperbolic bound $a > 1/\sqrt{3}$ and $m > -1/(3\sqrt{3})$ for $k=-1$, and Kottler equality rigidity for $k\in\{0,-1\}$ on smooth complete ALH 3-manifolds $(M^3,g)$ under decay $\alpha > 3/2$, scalar curvature $R_g \ge -6$, weighted scalar integrability, genus matching $\operatorname{genus}(\Sigma) = \operatorname{genus}(N)$, and strong outermostness (together with a conditional Statement D for orientable connected-horizon $k=1$ exteriors relying on Theorem 1.3 of the unrefereed OpenAI preprint of October 5, 2026). We do **not** re-claim the one-horizon ($J=1$) inequality or Kottler rigidity for $k\in\{0,-1\}$.

This submission claims **strictly the following increment over `#8612`**, divided into (A) rigorous written completions of sketched steps within the posed connected-horizon problem `PC-003937`, and (B) extensions and sharpness results **outside** the posed connected-outermost case:

#### (A) Within the posed connected-horizon case ($J=1$) of `PC-003937`
1. **Complete proofs of analytic steps left sketched or terse in `#8612` (flagged in `#8612` §I.3, Revision 1 Appendix A, and Comment 5):**
   - **Lemma 2.1 (Multi-face, mixed-phase, non-orientable local minimal-obstacle contact alternative):** Writes out the local extension of Räde (2023, Proposition 4.6) to multiple minimal or strictly mean-convex faces, mixed prescribed collar phases, non-orientable ambient manifolds, and finite covers (`#8612` only argued this in a few sentences).
   - **Lemmas 4.1–4.2 (Weighted $W^{2,q}/C^1$ existence, decay, and $t$-differentiability for the static potential PDE (16) and scalar-corrected variation PDE (17) at decay $\alpha > 3/2$):** Supplies the complete proofs left sketched in `#8612` §4 (Eqs. (15)–(16)), omitted from `#8612` Revision 1 Appendix A, and flagged in `#8612` Comment 5, giving a self-contained $W^{2,q}/C^{1,\mu}$ argument (including the difference-quotient PDE, $w_t\in H^1(X)$ decay, and Neumann boundary lift) without needing pointwise Hessian or Schauder bounds on $u_t$.
   - **Lemma 4.3 (Slice mass identity (19) and pointwise linearized slice flux identity (20) at slow decay $\alpha \in (3/2,2)$):** Writes out in full the cancellation $2V_b - H_b\partial_{\nu_b}V_b \equiv 0$, the exact pointwise linearized slice flux identity (20) including its tangential divergence term, and the $O(T^{3-2\beta})$ remainder estimates (noted as terse in `#8612` §I.3).
2. **Corollary 4 (Conditional extension of `#8612` Statement D to non-orientable $k=1$ exteriors at decay $\alpha > 3/2$):** Conditionally on Theorem 1.3 of the unrefereed OpenAI preprint (October 5, 2026), extends `#8612` Statement D (which assumed orientable $M$ and $J=1$) to possibly non-orientable connected-horizon ($J=1$) outermost ALH exteriors at decay $\alpha > 3/2$ (and likewise to multi-component $J\ge 2$ exteriors as an extension outside the posed $J=1$ case), with equality $m = F_1(\sqrt{|\partial_1 M|_g/w})$ if and only if $J=1$ and $(M,g)$ is isometric to Schwarzschild–AdS, backed by the complete PDE proofs of Lemmas 4.1–4.3.

#### (B) Extensions and sharpness results outside the posed connected-outermost case
Throughout, let $(M^3,g)$ be a smooth complete ALH 3-manifold (not assumed orientable) with one ALH end of constant-curvature conformal infinity $(N,\hat g)$ ($k\in\{-1,0,1\}$, area $w = |N|_{\hat g}$), decay
$$
|g-b|_b + |\nabla^b(g-b)|_b + |(\nabla^b)^2(g-b)|_b = O(\rho^{-\alpha}), \qquad \alpha > \frac{3}{2},
$$
$R_g \ge -6$, $\int_{\mathrm{end}}\sqrt{\rho^2+k}\,|R_g+6|\,dV_g < \infty$, and compact minimal boundary $\partial M = \bigsqcup_{i=1}^J \partial_i M$ ($J\ge 1$). Write $F_k(a) := \frac{1}{2}(ka + a^3)$ and $a_i := (|\partial_i M|_g/w)^{1/2}$.

1. **Theorem 1(a) (Riemannian counterpart to the Galloway–Schleich–Witt–Woolgar horizon genus bound — all $k\in\{-1,0,1\}$, $J\ge 1$):**
   In the 4D spacetime setting, Galloway, Schleich, Witt, and Woolgar (*Phys. Rev. D* **60**, 104039, 1999, `arXiv:gr-qc/9902061`, Theorem 4.1) already established the horizon genus sum bound $\sum_{i=1}^J \operatorname{genus}(\Sigma_i) \le \operatorname{genus}(\Sigma_0)$ under topological censorship. Specifically, GSWW Theorem 4.1 assumes a 4D globally hyperbolic domain of outer communications $\mathcal{D}_K' = \mathcal{D}_K \cup \mathscr{I}_K$ with connected orientable timelike conformal infinity $\mathscr{I}$, the Principle of Topological Censorship (proved in GSWW Theorem 2.2 from the modified Averaged Null Energy Condition $\int_0^\infty \mathrm{Ric}(\eta',\eta')\,ds \ge 0$ along future-complete null geodesics near $\mathscr{I}$), and a Cauchy surface $V'$ whose closure $V = \overline{V'}$ meets the **event horizon** in compact 2-surfaces ("good cuts"), from which GSWW deduce surjectivity $\pi_1(\Sigma_0)\twoheadrightarrow \pi_1(V)$, orientability of $V$, and complete determination of $H_*(V;\mathbb{Z})$.

   Theorem 1(a) provides a **purely Riemannian, initial-data counterpart** to GSWW Theorem 4.1 with strictly intrinsic 3D hypotheses: assuming **no spacetime development, no global hyperbolicity, no topological censorship, no event horizon, no orientability of $M$, and no scalar, Ricci, or energy condition**, let $(M^3,g)$ be a smooth complete 3-manifold with compact minimal boundary $\partial M = \bigsqcup_{i=1}^J \partial_i M$ ($J\ge 1$) that is outermost in the strong enclosing sense (no compact smooth embedded minimal frontier in $\mathrm{int}(M)$, possibly disconnected, separates any nonempty subset of $\partial M$ from infinity) and one end admitting a closed connected oriented strictly mean-convex outer cut $B \cong N$ ($H_g(B) > 0$, automatic on ALH ends). Then (even though $M$ need not be orientable and $\pi_1(N)\to\pi_1(M)$ need not be surjective):
   - every minimal component $\partial_i M$ ($1\le i\le J$) is orientable,
   - $\displaystyle\sum_{i=1}^J \operatorname{genus}(\partial_i M) \le \operatorname{genus}(N)$, and
   - on the orientable comparison exterior $X$ of Section 2.2, every connected closed two-sided surface $S\subset\mathrm{int}(X)$ separating the end from $\{N_i : i\in I\}$ satisfies $\operatorname{genus}(S) \ge \sum_{i\in I}\operatorname{genus}(\partial_i M)$.
   In particular, if $\operatorname{genus}(\partial_1 M) = \operatorname{genus}(N)$, then every additional component $\partial_2 M,\dots,\partial_J M$ is a 2-sphere $S^2$; and for $k=1$ ($N=S^2$), every $\partial_i M \cong S^2$.

2. **Theorem 1(b)–(c) for $J \ge 2$ (Multi-horizon extension beyond the posed connected-horizon case, $k\in\{0,-1\}$):**
   Under the ALH, decay, integrability, $R_g\ge -6$, and strong outermostness hypotheses above with $J\ge 2$ horizon components and $\operatorname{genus}(\partial_1 M) = \operatorname{genus}(N)$ (which forces $\partial_2 M,\dots,\partial_J M\cong S^2$ by Theorem 1(a)), the `#8612` $P - h\,\mathrm{Vol}$ comparison and static-potential rigidity arguments extend to the multi-component comparison exterior $X$, yielding:
   - the sharp Penrose inequality $m \ge F_k(a_1) = \frac{1}{2}(ka_1 + a_1^3)$ for arbitrary mass $m\in\mathbb{R}$ (removing the $\sup\mu \le 0$ restriction of Lee–Neves 2015 for multi-component horizons), with $a_1 > 1/\sqrt{3}$ and $m > -1/(3\sqrt{3})$ when $k=-1$; and
   - **strict inequality $m > F_k(a_1)$ for every $J \ge 2$** (equality forces $J = 1$ and isometry to the Kottler exterior, where the $J=1$ rigidity itself is already in `#8612` and its sketched PDE/mass-identity steps are filled in here).

3. **Theorem 3 (Sharpness of the multi-horizon mass gap for $J \ge 2$, $k\in\{0,-1\}$ — outside the posed $J=1$ case):**
   For every $k\in\{0,-1\}$, every $J\ge 2$, and every $a_1 > \sqrt{-k/3}$, there exists a smooth one-parameter family of complete ALH 3-manifolds $(M_\varepsilon, g_\varepsilon)$ with $R_{g_\varepsilon} > -6$, $g_\varepsilon - b = O_2(\rho^{-3})$, and a strictly outermost $J$-component minimal boundary $\partial M_\varepsilon = \partial_1 M \sqcup \bigsqcup_{j=2}^J \partial_j M_\varepsilon$ ($\partial_1 M\cong N$, $\partial_j M_\varepsilon\cong S^2$ for $j\ge 2$) such that
   $$
   m(g_\varepsilon) - F_k\bigl(a_1(g_\varepsilon)\bigr) = \frac{8\pi}{w}\left(\sum_{j=2}^J c_j V_{k,m}(p_j)\right)\varepsilon + O(\varepsilon^2) \longrightarrow 0^+ \quad (\varepsilon\downarrow 0).
   $$
   Hence $\inf_{J\ge 2}(m - F_k(a_1)) = 0$ at fixed $a_1$, even though equality is never attained by Theorem 1(c).

4. **Theorem 2 (Sharpness / counterexample outside the posed outermostness hypothesis for $k=0$):**
   Building on the point blow-up of the Horowitz–Myers soliton introduced in upheld Challenge `#2090` (Qingyun Qian, Dec 2026), for $k=0$ (flat toroidal infinity $(T^2,\hat g)$) there exists an explicit smooth two-parameter family of complete ALH 3-manifolds $(M_{\varepsilon,a_0}, g_{\varepsilon,a_0})$ with $R_g > -6$ everywhere, $g-b = O_2(\rho^{-3})$, and a connected smooth totally geodesic minimal boundary $\Sigma \cong T^2$ satisfying **both** matching genus $\operatorname{genus}(\Sigma) = \operatorname{genus}(T^2) = 1$ and **strict outer-area-minimization** ($A_{\min}(\Sigma;g) = |\Sigma|_g$, uniquely realized by $\Sigma$), yet having $m(g) < 0 < F_0(a)$. Thus, outside the posed outermostness hypothesis, outermostness cannot be weakened to strict outer-area-minimization plus genus matching for $k=0$, showing a sharp structural contrast with the spherical case $k=1$ (OpenAI Oct 2026, Theorem 1.3).

## Claim

partial result

## Which open part

Problem `PC-003937` (as updated by upheld Challenge `#2090`) poses the Riemannian Penrose inequality $m \ge F_k(a)$ and Kottler rigidity for complete time-symmetric 3D ALH exteriors with $k\in\{-1,0,1\}$, decay $\alpha > 3/2$, $R_g\ge -6$, weighted scalar integrability, and a **connected** compact outermost, outer-area-minimizing minimal boundary $\Sigma$ satisfying $\operatorname{genus}(\Sigma) = \operatorname{genus}(N)$.

Prior to this submission:
- Accepted community submission **`#8612`** (`PCR-8612`) already settled the posed connected-horizon ($J=1$) inequality and Kottler rigidity for $k\in\{0,-1\}$ (plus conditional orientable $k=1$ rigidity in Statement D and §3 end-approximation estimates in Revision 1 Appendix A), while explicitly leaving several analytic steps sketched or terse (`#8612` §I.3, Appendix A, Comment 5).
- In the spacetime setting under topological censorship, **Galloway–Schleich–Witt–Woolgar (`arXiv:gr-qc/9902061`, Theorem 4.1)** already proved the multi-component horizon genus bound $\sum g_i \le g_\infty$.
- The spherical case **$k=1$** remains open unconditionally without an unrefereed GitHub preprint (OpenAI, Oct 5, 2026).

This submission addresses the following specific gaps and extensions beyond `#8612` and the published literature:
1. **Within the posed $J=1$ problem:** Supplies complete written proofs of the remaining unproved/sketched analytic steps of `#8612` — Lemma 2.1 (multi-face/mixed-phase/non-orientable local obstacle contact alternative), Lemmas 4.1–4.2 (weighted $W^{2,q}/C^1$ existence, decay, and $t$-differentiability for PDEs (16)–(17) at decay $\alpha > 3/2$, flagged in `#8612` Comment 5), and Lemma 4.3 (the slow-decay $\alpha\in(3/2,2)$ slice mass identity (19) and pointwise linearized flux identity (20)) — and extends `#8612` Conditional Statement D to non-orientable (and multi-component) $k=1$ exteriors (Corollary 4).
2. **Extensions and sharpness results outside the posed connected-outermost case:** Establishes the purely Riemannian initial-data counterpart of GSWW Theorem 4.1 without spacetime development or curvature bounds (Theorem 1(a)), extends `#8612`'s $k\in\{0,-1\}$ inequality and strictness to multi-component outermost horizons $J\ge 2$ at arbitrary mass (Theorem 1(b)–(c) for $J\ge 2$), proves sharpness of the $J\ge 2$ mass gap $\inf_{J\ge 2}(m - F_k(a_1)) = 0$ (Theorem 3), and proves indispensability of outermostness for $k=0$ even under genus matching and strict outer-area-minimization (Theorem 2, extending the Horowitz–Myers blow-up of Challenge `#2090`).
3. **Remaining open part of `PC-003937`:** An unconditional, peer-reviewed proof of the spherical ($k=1$) Riemannian Penrose inequality (without relying on the unrefereed October 2026 GitHub preprint).

## Derivation

### 1. Notation, Background Geometry, and Conventions

On the ALH end $(r_0,\infty)\times N$, the reference locally hyperbolic metric is
$$
b = \frac{d\rho^2}{\rho^2 + k} + \rho^2\hat g = ds^2 + r(s)^2\hat g, \qquad V_b(\rho) := \sqrt{\rho^2 + k}, \qquad \frac{dr}{ds} = V_b(r),
$$
where $(N,\hat g)$ is a closed oriented surface of constant Gaussian curvature $k\in\{-1,0,1\}$ and area $w = |N|_{\hat g}$, so $2\pi\chi(N) = kw$ by Gauss–Bonnet. Throughout we write $r$ and $\rho$ interchangeably for the radial coordinate, $S_T := \{r=T\}$, $e := g-b$, and norms/derivatives without subscript refer to $b$. Our convention for mean curvature of a hypersurface with unit normal $n$ is $H_n = \operatorname{div} n$ (sum of principal curvatures), and our Laplacian is $\Delta = \operatorname{div}\nabla$. Since $b$ has constant sectional curvature $-1$, $\mathrm{Ric}_b = -2b$, $R_b = -6$, $\nabla^2_b V_b = V_b\, b$, and $\Delta_b V_b = 3 V_b$. For radial functions $f(r)$,
$$
\Delta_b f = (r^2+k)f'' + \left(3r + \frac{2k}{r}\right)f', \qquad (-\Delta_b + 3)r^{-\gamma} = \left(3 + 2\gamma - \gamma^2 - \frac{k\gamma(\gamma-1)}{r^2}\right)r^{-\gamma}.
\tag{1}
$$
In particular, for every $\gamma\in(0,3)$, $3 + 2\gamma - \gamma^2 = (3-\gamma)(1+\gamma) > 0$.

The Chruściel–Herzlich time-component charge $m_0$ in the given chart (following Ge–Wang–Wu–Xia 2015, Eq. (1.6), and `#8612`, Eq. (9)) is
$$
4w\,m_0 = \lim_{T\to\infty} \int_{S_T} \mathbb{U}_b(V_b,e)(\nu_b)\,dA_b, \qquad \mathbb{U}_b(V,h) := V(\operatorname{div}_b h - d\operatorname{tr}_b h) + (\operatorname{tr}_b h)\,dV - h(\nabla^b V,\cdot),
\tag{2}
$$
which equals the normalized Kottler mass $m$ for $k\le 0$ and the time component of the mass covector $(p_0,\mathbf{p})$ for $k=1$. On $S_r$, the background second fundamental form with respect to the end-pointing normal $\nu_b = \partial_s$ is $\mathrm{II}_b = (V_b/r)\gamma_b$, mean curvature $H_b = 2V_b/r$, and normal derivative $\nu_b(V_b) = r$. Expanding $R_{b+h}+6 = (DR)_b h + Q(h)$ with $(DR)_b h = \operatorname{div}_b\operatorname{div}_b h - \Delta_b\operatorname{tr}_b h + 2\operatorname{tr}_b h$ gives the divergence identity and pointwise quadratic bound (as in `#8612`, Lemma A5(a)–(b)):
$$
\operatorname{div}_b\mathbb{U}_b(V_b,h) = V_b\,(DR)_b h, \qquad |Q(h)| \le C_Q\bigl(|h||\nabla^2 h| + |\nabla h|^2 + |h|^2\bigr) \quad (|h|\le \tfrac{1}{2}).
\tag{3}
$$

---

### 2. Local Minimal-Obstacle Contact Alternative and Multi-Component Finite-Cover Reduction (Proof of Theorem 1(a))

> **Attribution & Scope (Relation to `#8612` and GSWW `gr-qc/9902061`):**
> - **What follows `#8612`:** Section 2.2 follows the **finite-cover reduction** of accepted submission `#8612` (Part II, Appendix): the least-volume perimeter minimizers $U_\pm$ in double covers, submodularity disjointness, strong-maximum-principle sheet cancellation, orientation double cover, single finite $\mathbb{F}_2$-homology cover $G = H_1(Y;\mathbb{F}_2)/i_{B*}H_1(B;\mathbb{F}_2)$, and construction of the orientable comparison exterior $X$ with interior separation and strict joint outward minimization.
> - **What is filled in or changed here:**
>   1. **§2.1 (Lemma 2.1)** writes out in full the multi-face, mixed-phase, non-orientable local minimal-obstacle contact alternative that `#8612` (Part I §I.3 and Appendix) only argued briefly from Räde (2023, Proposition 4.6).
>   2. **§2.2 (Lemma 2.2 and construction of $X$)** extends `#8612`'s $J=1$ finite-cover construction simultaneously to arbitrary multi-component minimal boundaries $\partial M = \bigsqcup_{i=1}^J \partial_i M$ ($J\ge 1$), tracking lifts $N_1,\dots,N_J$ for all $J$ physical components alongside the auxiliary faces $F_1,\dots,F_K$.
>   3. **§2.3** reformulates the $\mathbb{F}_2$ Poincaré–Lefschetz duality step using the Lagrangian subspace $L = L^\perp \subset V_B\oplus V_N\oplus V_F$ and $L_0 = L\cap(V_B\oplus V_N\oplus 0)$, obtaining simultaneously the **Riemannian counterpart** of Galloway–Schleich–Witt–Woolgar (`arXiv:gr-qc/9902061`, Theorem 4.1) — $\sum_{i=1}^J \operatorname{genus}(\partial_i M) \le \operatorname{genus}(N)$ — and the multi-component separator genus lower bound (6) (extending `#8612` Eq. (3)).

#### 2.1. Multi-face, mixed-phase, non-orientable local contact alternative (filling in `#8612` External Input 1)

**Lemma 2.1 (Local contact alternative).** *Let $(W^3,g)$ be a smooth (possibly non-orientable) Riemannian 3-manifold with smooth compact boundary $\partial W = \bigsqcup_{\ell=1}^m F_\ell$. For each face $F_\ell$, let $\nu_{\mathrm{out}}$ denote the unit normal pointing out of $W$ (so $\nu_{\mathrm{in}} = -\nu_{\mathrm{out}}$ points into $W$), and assume the outward mean curvature $H_g(F_\ell) := \operatorname{div}_{F_\ell}\nu_{\mathrm{out}}$ satisfies either $H_g(F_\ell) \equiv 0$ (minimal face) or $H_g(F_\ell) > 0$ pointwise (strictly mean-convex face, e.g., an outer ALH slice $B = S_T$). Attach a smooth collar $F_\ell \times [-\delta,0]$ across each $F_\ell$ (with $x_3 < 0$ in the collar and $x_3 > 0$ in $W$) to form $\widetilde W$, prescribe a constant phase $c_\ell \in \{0,1\}$ on each added collar $F_\ell\times[-\delta,0]$, and let $U\subset \widetilde W$ minimize relative perimeter $\mathrm{Per}_g(U;\mathrm{int}(\widetilde W))$ subject to these collar phases. Then $\partial^* U \cap \mathrm{int}(W)$ is a smooth embedded minimal surface (using the canonical open representative of $U$), and for each face $F_\ell$:*
1. *If $H_g(F_\ell) \equiv 0$, then either $\overline{\partial^* U \cap \mathrm{int}(W)}$ is disjoint from $F_\ell$ (so $U$ has constant trace $0$ or $1$ on a full interior collar of $F_\ell$), or $\partial^* U$ coincides with the entire component $F_\ell$ (the trace of $U$ in the interior collar of $F_\ell$ is constantly $1-c_\ell$).*
2. *If $H_g(F_\ell) > 0$ everywhere on $F_\ell$, then $U$ has constant trace $c_\ell$ on a full interior collar of $F_\ell$ (contact is excluded).*

*Proof.* Everything is local, so near any point $p\in F_\ell$ work in a small geodesic Fermi coordinate ball $B_\rho(p)\subset \widetilde W$ (which is orientable even if $W$ is non-orientable) in which $g = dx_3^2 + \gamma_{x_3}$, $F_\ell\cap B_\rho(p) = \{x_3 = 0\}$, the added collar is $B^- = \{x_3 < 0\}$ (where $\mathbf{1}_U \equiv c_\ell$), the interior half is $B^+ = \{x_3 > 0\}$, $\nu_{\mathrm{in}} = \partial_{x_3}$, and $\nu_{\mathrm{out}} = -\partial_{x_3}$. By replacing $U$ with $\widetilde W\setminus U$ locally if $c_\ell = 0$, we may assume without loss of generality that $\mathbf{1}_U \equiv 1$ on $B^-$. Then in $B_\rho(p)$, $U$ minimizes perimeter among all Caccioppoli sets $E$ containing the smooth obstacle $B^-$.

By the one-sided obstacle regularity theorem for perimeter minimizers in dimension $3 < 8$ (Huisken–Ilmanen 2001 / Tamanini, as invoked in Räde 2023, Proposition 4.6), the reduced boundary $\partial^* U \cap B_{\rho/2}(p)$ is a $C^{1,1/2}$ embedded hypersurface with empty singular set, and on the interior open set $B^+ \cap B_{\rho/2}(p)$ it is a smooth minimal surface. Let $p_0 \in F_\ell \cap \overline{\partial^* U \cap B^+}$ be a contact point where $\partial^* U$ touches $F_\ell$ from the $B^+$ side. Because $\partial^* U$ is $C^{1,1/2}$ and lies in $\{x_3 \ge 0\}$, its tangent plane at $p_0$ coincides with $T_{p_0} F_\ell$, so near $p_0$ the surface $\partial^* U$ is the graph $x_3 = u(x_1,x_2)$ of a $C^{1,1/2}$ function $u\ge 0$ with $u(0)=0$, $\nabla u(0) = 0$.

In Fermi coordinates, $\partial_{x_3}\log\sqrt{\det\gamma_{x_3}} = \operatorname{div}\partial_{x_3} = \operatorname{div}\nu_{\mathrm{in}} = -H_g(\{x_3=\text{const}\})$. For any nonnegative test function $\varphi\in C^\infty_c(B_r(0))$, the competitor $u + t\varphi$ ($t\ge 0$) remains admissible ($u + t\varphi \ge 0$), so the first variation of the graph area $\int \sqrt{\det\gamma_u}\sqrt{1+|\nabla_{\gamma_u} u|^2}\,dx_1 dx_2$ yields the weak distributional inequality
$$
-\operatorname{div}_{\gamma_u}\!\left(\frac{\nabla_{\gamma_u} u}{\sqrt{1+|\nabla_{\gamma_u} u|^2}}\right) - \frac{H_g(\{x_3 = u\})}{\sqrt{1+|\nabla_{\gamma_u} u|^2}} + O(|\nabla u|^2) \ge 0,
$$
i.e., the weak outward mean curvature (toward $B^-$) satisfies $H_{\mathrm{out}}(\partial^* U) \le 0 \le H_g(F_\ell)$, while on the open set $\{u > 0\}$, $\partial^* U$ is smooth with $H_{\mathrm{out}}(\partial^* U) = 0$. In particular, for $u \ge 0$ with $u(0)=0$:
- If $H_g(F_\ell) > 0$ at $p_0$, the weak strict elliptic inequality $-\operatorname{div}_{\gamma_u}\!\bigl(\nabla_{\gamma_u} u/\sqrt{1+|\nabla_{\gamma_u}u|^2}\bigr) + O(|\nabla u|^2) \ge H_g(\{x_3=u\})/\sqrt{1+|\nabla_{\gamma_u}u|^2} > 0$ contradicts $u\ge 0$, $u(0)=0$ immediately by the weak minimum principle (and $u\equiv 0$ on all of $F_\ell$ is also ruled out because pushing the interface slightly into $W$ by distance $t > 0$ along $\nu_{\mathrm{in}}$ preserves all collar phases while changing area at initial rate $\int_{F_\ell}\operatorname{div}_{F_\ell}\nu_{\mathrm{in}}\,dA_g = -\int_{F_\ell} H_g(F_\ell)\,dA_g < 0$, contradicting minimality). Hence $H_g(F_\ell) > 0$ forces constant interior trace $c_\ell$ on a full collar of $F_\ell$.
- If $H_g(F_\ell) \equiv 0$, then by the strong maximum principle for $C^{1,1/2}$ stationary/minimizing boundaries touching a smooth minimal barrier from one side (Solomon–White / White, as applied in Räde 2023, Proposition 4.6), $u(0) = 0$ and $u \ge 0$ force $u \equiv 0$ in a neighborhood of $p_0$. Thus the contact set $F_\ell \cap \partial^* U$ is both closed and open in the connected surface $F_\ell$, so either $F_\ell \cap \partial^* U = \emptyset$ (constant interior trace $c_\ell$ on a full collar of $F_\ell$) or $F_\ell \subset \partial^* U$ (constant interior trace $1-c_\ell$ on a full collar of $F_\ell$, and no interior sheet of $\partial^* U\cap\mathrm{int}(W)$ can touch $F_\ell$). $\square$

#### 2.2. Multi-component double-cover lemma and single finite $\mathbb{F}_2$-cover (extending `#8612` Appendix to $J \ge 1$)

Fix a large coordinate slice $B := S_T$ in the end of $(M,g)$ beyond which every slice $S_r$ ($r\ge T$) has strictly positive outward mean curvature $H_g(S_r) > 0$ (for Theorem 1(a) alone, any compact truncation with closed connected oriented outer boundary $B\cong N$ having $H_g(B) > 0$ suffices; no ALH decay or scalar curvature assumption is used in Section 2). Let $Y := M \setminus \{r > T\}$ be the compact truncation with $\partial Y = B \sqcup \partial_1 M \sqcup \dots \sqcup \partial_J M$.

**Lemma 2.2 (Simultaneous double-cover triviality; multi-component extension of `#8612` Appendix).** *Let $Y$ be a compact connected smooth 3-manifold (not assumed orientable) with outer boundary $B$ ($H_g(B) > 0$ with respect to $\nu_{\mathrm{out}}$), marked minimal inner boundaries $\partial_1,\dots,\partial_J$ ($H_g \equiv 0$), and possibly additional auxiliary minimal faces $F_1,\dots,F_K$ ($H_g \equiv 0$). Assume the multi-component exclusion property: no open region $\Omega\subset Y$ with compact smooth embedded minimal frontier $\partial\Omega\cap\mathrm{int}(Y)$ misses an interior collar of $B$, has constant interior trace on every $F_\ell$, and contains an interior collar of at least one $\partial_i$. Then every connected double cover $\pi : \widehat Y \to Y$ that is trivial over $B$ is trivial over every $\partial_1,\dots,\partial_J$.*

*Proof (following `#8612` Appendix, extended simultaneously to $i=1,\dots,J$).* Let $\pi^{-1}(B) = B_+ \sqcup B_-$ and let $\tau$ be the deck involution ($\tau(B_+) = B_-$). Attach collars equivariantly to all boundary components of $\widehat Y$. Let $U_+$ be the unique least-volume minimizer of relative perimeter in $\widehat Y$ with phase $1$ on the added collar of $B_+$ and phase $0$ on all other added collars; uniqueness up to null sets follows from perimeter submodularity for the intersection and union of two minimizers. By deck symmetry, $U_- := \tau(U_+)$ is the unique least-volume minimizer for $B_-$. Applying submodularity to $U_+$ and $\widehat Y\setminus U_-$ gives
$$
\mathrm{Per}(U_+ \setminus U_-) + \mathrm{Per}(U_- \setminus U_+) \le \mathrm{Per}(U_+) + \mathrm{Per}(U_-).
$$
Since $U_+\setminus U_-$ and $U_-\setminus U_+$ still satisfy the collar conditions for $B_+$ and $B_-$ respectively, minimality and least volume force $|U_+ \cap U_-| = 0$, so the canonical open representatives of $U_+$ and $U_-$ are disjoint.

Suppose for contradiction that $\pi^{-1}(\partial_i)$ is connected for some $i\in\{1,\dots,J\}$. By Lemma 2.1(1), $\partial^* U_+$ cannot partially touch $\pi^{-1}(\partial_i)$: either $U_+$ occupies a full interior collar of $\pi^{-1}(\partial_i)$ or misses it completely. If $U_+$ occupied a full collar of $\pi^{-1}(\partial_i)$, then by deck symmetry $U_- = \tau(U_+)$ would occupy the same collar, contradicting $U_+\cap U_- = \emptyset$. Hence both $U_+$ and $U_-$ miss an interior collar of $\pi^{-1}(\partial_i)$.

At any common interior frontier point of $U_+$ and $U_-$, disjointness gives one-sided tangency of smooth minimal surfaces, so by the strong maximum principle the entire connected component coincides, with $U_+$ on one side and $U_-$ on the other. Thus in the $\tau$-invariant open set $\widetilde\Omega := \widehat Y \setminus \overline{U_+ \cup U_-}$, every shared sheet lies in $\mathrm{int}(\overline{U_+\cup U_-})$ and disappears from $\partial \widetilde\Omega \cap \mathrm{int}(\widehat Y)$, while every surviving sheet of $\partial\widetilde\Omega\cap\mathrm{int}(\widehat Y)$ has $\widetilde\Omega$ on one side and $U_+$ or $U_-$ on the other. Since $\tau(\widetilde\Omega) = \widetilde\Omega$, $\tau$ cannot reverse the two sides of any surviving sheet. Therefore $\Omega := \pi(\widetilde\Omega) \subset Y$ is an open set with smooth compact embedded minimal frontier $\partial\Omega\cap\mathrm{int}(Y)$, constant interior trace on every $F_\ell$ (by Lemma 2.1(1)), missing an interior collar of $B$ (since $U_\pm$ occupy full collars of $B_\pm$ by Lemma 2.1(2)), and containing an interior collar of $\partial_i$. This contradicts the exclusion property. $\square$

Applying Lemma 2.2 to the orientation double cover of $Y$ (when $Y$ is non-orientable) immediately shows that the orientation character $w_1(Y) \in H^1(Y;\mathbb{F}_2)$—which vanishes on the orientable outer boundary $B$—must also vanish on every $\partial_1 M,\dots,\partial_J M$. Since each $\partial_i M$ has a trivial normal bundle in $Y$ (given by the inward unit normal), $w_1(\partial_i M) = w_1(Y)|_{\partial_i M} = 0$, proving that **every boundary component $\partial_1 M,\dots,\partial_J M$ is orientable**.

Following `#8612` Appendix, now form the finite elementary abelian group
$$
G := H_1(Y;\mathbb{F}_2) / i_{B*} H_1(B;\mathbb{F}_2)
$$
and let $\pi_G : \widehat Y \to Y$ be the connected regular finite cover corresponding to $\ker(\pi_1(Y)\to G)$. Every character $\alpha\in\operatorname{Hom}(G,\mathbb{F}_2)$ pulls back trivially to $B$, hence by Lemma 2.2 pulls back trivially to every $\partial_1 M,\dots,\partial_J M$. Since characters separate elements of $G$, $B$ and every $\partial_1 M,\dots,\partial_J M$ lift trivially (each to $|G|$ disjoint isometric copies in $\widehat Y$), and $w_1(Y)$ factors through $G$, so $\widehat Y$ is orientable.

For each $g\in G$, let $U_g \subset \widehat Y$ be the unique least-volume perimeter minimizer with phase $1$ on the added collar of the lift $B_g$ and phase $0$ on all other added collars. As in `#8612` Appendix and Lemma 2.2:
- Each $U_g$ is connected (deleting any component disjoint from $B_g$ cannot increase perimeter and strictly lowers volume).
- $G$ permutes $\{U_g\}_{g\in G}$ simply transitively, and $U_{g_1}\cap U_{g_2} = \emptyset$ for $g_1\neq g_2$ (by applying submodularity to $U_{g_1}$ and $\widehat Y \setminus U_{g_2}$).
- **Multi-component tracking (extending `#8612` from $J=1$ to $J\ge 1$):** For every $i\in\{1,\dots,J\}$, each lift of $\partial_i M$ meets at most one $U_g$ (by Lemma 2.1(1) and disjointness). If one lift of $\partial_i M$ were missed by every $U_g$, then by $G$-transitivity all $|G|$ lifts of $\partial_i M$ would be missed by $\bigcup_{g\in G} U_g$, and $\widehat Y\setminus\overline{\bigcup_{g\in G} U_g}$ would descend (after cancelling shared sheets) to a smooth minimal frontier in $\mathrm{int}(Y)$ separating $\partial_i M$ from $B$, contradicting outermostness. Thus for every $i\in\{1,\dots,J\}$, each of the $|G|$ lifts of $\partial_i M$ is incident to a unique $U_g$, and by $G$-transitivity $U_1$ contains a full isometric collar of one lift $N_i \cong \partial_i M$ for **every** $i = 1,\dots,J$.

Define the **comparison exterior** $X$ by gluing the original end $\{r\ge T\}$ to $\overline{U_1 \cap \widehat Y}$ along $B_1$. Then:
1. $X$ is a connected orientable smooth ALH 3-manifold with compact minimal boundary
   $$
   \partial X = N_1 \sqcup \dots \sqcup N_J \sqcup F_1 \sqcup \dots \sqcup F_K, \qquad N_i \cong \partial_i M \quad (1\le i\le J),
   $$
   and $\mathrm{int}(X)$ embeds isometrically into $\mathrm{int}(M)$. If $K=0$, then $U_1\cap\widehat Y$ has no interior frontier in the connected cover $\widehat Y$, forcing $U_1\cap\widehat Y = \widehat Y$, $|G|=1$, and $X=M$.
2. **Separation property (as in `#8612` Appendix):** Every connected closed two-sided surface $S\subset\mathrm{int}(X)$ separates $X$. Otherwise a loop $\gamma\subset\mathrm{int}(X)$ crosses $S$ transversely once; the mod-$2$ intersection character of the embedded projection $\pi_G(S)$ vanishes on end loops (which can be pushed beyond compact sets), hence factors through $G$, hence vanishes on every loop lifting closed to $\widehat Y$, contradicting that $\gamma$ lifts closed and meets $S$ once.
3. **Inherited multi-component exclusion in $X$:** Any compact truncation $Y_X = X\setminus\{r > T'\}$ ($T'\ge T$) satisfies the exclusion hypothesis of Lemma 2.2 for $\{N_1,\dots,N_J\}$ with auxiliary faces $\{F_1,\dots,F_K\}$: extending $\widehat Y$ trivially along $\{T\le r\le T'\}$, copying a forbidden region $\Omega\subset Y_X$ $G$-equivariantly into all $U_g$, and assigning constant phase $0$ on $\widehat Y\setminus\overline{\bigcup_g U_g}$ produces a $G$-invariant open set (canonical representative) whose frontier in $\mathrm{int}(\widehat Y)$ has constant trace on each side of every auxiliary sheet; any sheet with side-reversing stabilizer in $G$ carries identical equivariant traces on both sides and cancels, so the projection to $Y_{T'}$ has smooth compact embedded minimal frontier separating a nonempty subset of $\partial M$ from $B'$, contradicting outermostness.
4. **Joint strict outward area minimization of $\partial X$ (as in `#8612` Appendix):** Capping each face $N_1,\dots,N_J,F_1,\dots,F_K$ by a smooth compact cap (union $O$), any bounded finite-perimeter enclosure $E\supset O$ has $\mathrm{Per}_g(E) \ge \mathrm{Per}_g(O) = \sum_{i=1}^J |N_i|_g + \sum_{\ell=1}^K |F_\ell|_g$, with strict inequality whenever $|E\setminus O| > 0$. Indeed, setting $Y_T := X\setminus\{r > T\}$ and truncating $E$ inside the slice $S_T$ to $E' := E\cap(Y_T\cup O)$ via the divergence theorem on $n = \nabla r / |\nabla r|$ ($\operatorname{div} n = H_g(S_r) > 0$ for all $r\ge T$) lowers perimeter strictly if $|E\setminus (Y_T\cup O)| > 0$; then inside $Y_T$, removing $E'\cap Y_T$ from $U_1$ preserves phase $1$ on the added outer collar of $B_1 = S_T$ and all other collar phases, satisfies $\mathrm{Per}_g(U_1\setminus(E'\cap Y_T)) \le \mathrm{Per}_g(U_1) + \mathrm{Per}_g(E') - \mathrm{Per}_g(O)$, and strictly decreases volume if $|E'\setminus O| > 0$, contradicting least volume of $U_1$.

#### 2.3. Symplectic Lagrangian proof of Theorem 1(a) and comparison with GSWW Theorem 4.1

**Proof of Theorem 1(a) and multi-component separator genus lower bound.** Work on a compact truncation $Y_X$ of $X$ with boundary $\partial Y_X = B \sqcup N_1 \sqcup \dots \sqcup N_J \sqcup F_1 \sqcup \dots \sqcup F_K$. Set
$$
V_B := H^1(B;\mathbb{F}_2), \qquad V_N := \bigoplus_{i=1}^J H^1(N_i;\mathbb{F}_2), \qquad V_F := \bigoplus_{\ell=1}^K H^1(F_\ell;\mathbb{F}_2),
$$
so $V := H^1(\partial Y_X;\mathbb{F}_2) = V_B \oplus V_N \oplus V_F$. Equip $V$ with the cup-product bilinear form $\omega(a,b) := \langle a\smile b, [\partial Y_X]\rangle \in \mathbb{F}_2$, which decomposes as the nondegenerate orthogonal direct sum $\omega = \omega_B \oplus \omega_N \oplus \omega_F$.

Let $L := \operatorname{im}\bigl(r : H^1(Y_X;\mathbb{F}_2) \to V\bigr)$. From the cohomology sequence $H^1(Y_X;\mathbb{F}_2) \xrightarrow{r} H^1(\partial Y_X;\mathbb{F}_2) \xrightarrow{\delta} H^2(Y_X,\partial Y_X;\mathbb{F}_2)$ (so $\operatorname{im}(r)=\ker(\delta)$), Poincaré–Lefschetz duality over $\mathbb{F}_2$, and the adjunction identity $\langle \delta a \smile x, [Y_X,\partial Y_X]\rangle = \langle a\smile r(x), [\partial Y_X]\rangle = \omega(a,r(x))$, we have $a\in\ker\delta \iff \omega(a,L)=0$, i.e., $L = L^\perp$ is Lagrangian in $(V,\omega)$.

By Property 3 above and Lemma 2.2 applied to $Y_X$, every $\alpha\in H^1(Y_X;\mathbb{F}_2)$ satisfying $r_B(\alpha) = 0$ must satisfy $r_{N_i}(\alpha) = 0$ for every $i = 1,\dots,J$. In terms of $L\subset V_B\oplus V_N\oplus V_F$, this reads
$$
L \cap (0 \oplus V_N \oplus V_F) \subseteq 0 \oplus 0 \oplus V_F.
\tag{4}
$$
Taking $\omega$-orthogonal complements in the finite-dimensional nondegenerate space $(V,\omega)$ and using $L^\perp = L$, $(A\cap B)^\perp = A^\perp + B^\perp$, $(0\oplus 0\oplus V_F)^\perp = V_B\oplus V_N\oplus 0$, and $(0\oplus V_N\oplus V_F)^\perp = V_B\oplus 0\oplus 0$, we obtain
$$
V_B \oplus V_N \oplus 0 \subseteq L + (V_B \oplus 0 \oplus 0).
\tag{5}
$$
Define $L_0 := L \cap (V_B \oplus V_N \oplus 0)$. Then:
- By (5), for every $w\in V_N$, $(0,w,0)\in L + (V_B\oplus 0\oplus 0)$, so there exists $v_B\in V_B$ with $(v_B,w,0)\in L_0$. Thus the projection $p_N : L_0 \to V_N$ is **surjective**.
- By (4), if $(0,w,0)\in L_0$, then $w=0$. Thus the projection $p_B : L_0 \to V_B$ is **injective**.

Consequently,
$$
2\sum_{i=1}^J \operatorname{genus}(\partial_i M) = \dim_{\mathbb{F}_2} V_N \le \dim_{\mathbb{F}_2} L_0 \le \dim_{\mathbb{F}_2} V_B = 2\operatorname{genus}(N),
$$
proving Theorem 1(a).

Moreover, let $S\subset\mathrm{int}(X)$ be any connected closed two-sided surface separating $B$ from a subcollection $\{N_i : i\in I\}$ together with $\{F_\ell : \ell\in L_S\}$. In $H_2(Y_X;\mathbb{F}_2)$, $[S] = \sum_{i\in I}[N_i] + \sum_{\ell\in L_S}[F_\ell]$. Take a symplectic basis of $\bigoplus_{i\in I} H^1(N_i;\mathbb{F}_2)$ (of size $2\sum_{i\in I} g_i$); by surjectivity of $p_N : L_0 \to V_N$, every basis vector extends to a class in $H^1(Y_X;\mathbb{F}_2)$ whose restriction to $N_j$ ($j\notin I$) and to every $F_\ell$ is zero. Evaluating the cup-product matrix of these extended classes on $[S]$ therefore yields the block-diagonal nonsingular symplectic matrix $\bigoplus_{i\in I} J_{g_i}$ of rank $2\sum_{i\in I} g_i$. Since this cup-product matrix factors through $H^1(S;\mathbb{F}_2)$, we obtain
$$
\operatorname{genus}(S) \ge \sum_{i\in I} \operatorname{genus}(\partial_i M).
\tag{6}
$$
In particular, whenever $1\in I$ and $\operatorname{genus}(\partial_1 M) = \operatorname{genus}(N)$, we have $\operatorname{genus}(S)\ge \operatorname{genus}(N)$ and hence $\chi(S) \le \chi(N)$. $\square$

*Comparison of hypotheses with Galloway–Schleich–Witt–Woolgar (`arXiv:gr-qc/9902061`, Theorem 4.1):* In GSWW Theorem 4.1, global hyperbolicity of $\mathcal{D}_K' = \mathcal{D}_K \cup \mathscr{I}_K$ together with the Principle of Topological Censorship (proved in GSWW Theorem 2.2 from the modified ANEC along future-complete null geodesics) yields surjectivity $i_* : \pi_1(\Sigma_0) \twoheadrightarrow \pi_1(V)$ on the Cauchy closure $V$ (GSWW Lemma 4.2), which immediately forces orientability of $V$ (GSWW Corollary 3.3), $b_1(V) \le 2g_0$, and hence $\sum g_i \le g_0$ via $\chi(V) = \frac{1}{2}\chi(\partial V)$ and $b_2(V) \ge J$ (GSWW Lemmas 4.3–4.4), as well as full determination of $H_*(V;\mathbb{Z})$ (GSWW Proposition 4.5). By contrast, Theorem 1(a) replaces all spacetime, causal, and energy hypotheses by the purely Riemannian conditions of strong outermostness of minimal $\partial M$ and an oriented strictly mean-convex outer cut $B\cong N$. In this intrinsic setting $M$ need not be orientable and $\pi_1(B)\to\pi_1(Y)$ need not be surjective (so GSWW Lemma 4.2 and Proposition 4.5 need not hold on $M$), yet the finite-cover perimeter comparison yields (4) on $Y_X$, and $\mathbb{F}_2$ Lagrangian duality recovers both orientability of each $\partial_i M$ and the same genus sum bound $\sum_{i=1}^J \operatorname{genus}(\partial_i M) \le \operatorname{genus}(N)$, plus the separator bound (6) needed below.

---

### 3. Multi-Component Penrose Inequality for $k\in\{0,-1\}$ (Proof of Theorem 1(b) for $J \ge 2$)

> **Attribution & Scope (Relation to `#8612`):**
> - **What follows `#8612`:** Both the compact **$P - h\,\mathrm{Vol}$ comparison** (§3.1) and the **conformal end repair, CMC outer cut, and $a_1 > 1/\sqrt{3}$ argument** (§3.2) directly follow accepted submission `#8612` (Part II, §§1–3, and Revision 1 Appendix A, Lemmas A1–A6). For $J=1$, this reproduces `#8612`'s already-accepted inequality and claims no new theorem.
> - **What is changed here:** We run the comparison on the multi-component comparison exterior $X$ of Section 2.2 ($\partial X = N_1\sqcup\dots\sqcup N_J\sqcup F_1\sqcup\dots\sqcup F_K$, prescribing phase $1$ on all $J+K$ inner collars and tracking the $N_1$-component $K_h$ using (6)–(7)), thereby extending `#8612`'s $k\in\{0,-1\}$ inequality beyond the posed $J=1$ case to arbitrary multi-component outermost horizons $J\ge 2$ and arbitrary mass $m\in\mathbb{R}$.

Assume $k\in\{0,-1\}$, $R_g\ge -6$, and $\operatorname{genus}(\partial_1 M) = \operatorname{genus}(N)$. On the orientable comparison exterior $X$ constructed in Section 2.2, let $\mathcal{A}(g')$ denote the infimum of $|S|_{g'}$ over all connected smooth free surfaces $S\subset X$ bounding a connected region containing $N_1$ (and possibly some subset of $N_2,\dots,N_J,F_1,\dots,F_K$). By Property 4 of Section 2.2 (joint strict outward minimization of $\partial X$), for any such $S$ enclosing $\{N_i : i\in I\}$ and $\{F_\ell : \ell\in L'\}$ with $1\in I$, adding the untouched boundary components gives
$$
|S|_g \ge \sum_{i\in I}|N_i|_g + \sum_{\ell\in L'}|F_\ell|_g \ge |N_1|_g, \qquad \text{so } \mathcal{A}(g) = |N_1|_g = |\partial_1 M|_g,
\tag{7}
$$
with strict inequality $|S|_g > |N_1|_g$ unless $S = N_1$.

#### 3.1. Compact $P - h\,\mathrm{Vol}$ comparison on $X$ (following `#8612` §2 on multi-component $X$)

Let $Y_B \subset X$ be a compact region bounded by $\partial X$ and a smooth connected outer barrier $B$ of area $w b^2$ and least outward mean curvature $H_+ > 0$. Assume $g'$ is any smooth metric on $X$ with $R_{g'}\ge -6$, minimal inner faces $N_1,\dots,N_J,F_1,\dots,F_K$, and $a_* := \sqrt{\mathcal{A}(g')/w} > 0$. Set
$$
p(h) := 1 - \frac{h^2}{4}, \qquad D(h,r) := \frac{1}{2}\bigl(kr + p(h)r^3\bigr), \qquad C(h,r) := 3p(h) + \frac{k}{r^2}.
$$
Attach fixed short collars beyond every inner face $N_1,\dots,N_J,F_1,\dots,F_K$ and beyond $B$. For each $h\in(0,\min(H_+,2))$, minimize $\mathcal{F}_h(E) := \mathrm{Per}_{g'}(E) - h\,\mathrm{Vol}_{g'}(E)$ over finite-perimeter sets $E$ with prescribed phase $1$ on every added inner collar and phase $0$ on the added outer collar. By Räde (2023, Lemma 4.2) and strict mean-curvature barrier comparison ($0 < h < H_+$), a minimizer $E_h$ exists, and its boundary $\partial E_h$ is a smooth compact embedded surface in $\mathrm{int}(Y_B)$ with constant mean curvature $H = h$ and nonnegative second variation for all normal variations.

Following `#8612` §2 verbatim on $Y_B$: if $h_1 < h_2$, testing $E_{h_1}$ with $E_{h_1}\cap E_{h_2}$ and $E_{h_2}$ with $E_{h_1}\cup E_{h_2}$ yields $(h_2-h_1)|E_{h_1}\setminus E_{h_2}| \le 0$, so $E_{h_1}\subseteq E_{h_2}$. Every complementary component of $E_h$ meets the outer collar (filling an interior complementary component lowers perimeter and increases volume), so $Y_B\setminus E_h$ is connected. Let $K_h$ be the connected component of $E_h$ containing $N_1$; then $Y_B\setminus K_h$ is also connected. Because every closed connected two-sided surface in $\mathrm{int}(X)$ separates $X$ (Section 2.2, Property 2), the free boundary $S_h := \partial K_h \cap \mathrm{int}(Y_B)$ is **connected** (otherwise joining the two sides of one component of $S_h$ inside the connected sets $K_h$ and $Y_B\setminus K_h$ produces a non-separating closed loop crossing that component once). By (6), $\chi(S_h) \le \chi(N_1) = \chi(N)$.

Write $A(h) := |S_h|_{g'} = w r(h)^2$. For any enlargement $G\supset K_h$ avoiding the outer collar, testing $E_h$ against $G\cup E_h$ and applying subadditivity to $G$ and $E_h\setminus K_h$ (whose free boundary has area $\mathrm{Per}(E_h) - A(h)$) gives
$$
\mathrm{Per}(G) - A(h) \ge h\,|G \setminus E_h|.
\tag{8}
$$
Thus $A(h)$ is nondecreasing with $w a_*^2 \le A(h) \le w b^2$. Testing stability of $S_h$ with $\varphi\equiv 1$, applying the Gauss equation $\mathrm{Ric}(\nu,\nu)+|\mathrm{II}|^2 = \frac{1}{2}R - K_{S_h} + \frac{3}{4}h^2 + \frac{1}{2}|\mathring{\mathrm{II}}|^2$, $R\ge -6$, and $2\pi\chi(S_h)\le kw$, gives
$$
0 \le \frac{Q(1,1)}{A(h)} = \frac{2\pi\chi(S_h)}{A(h)} - \frac{1}{2}\left\langle R + \frac{3}{2}h^2 + |\mathring{\mathrm{II}}|^2 \right\rangle \le C(h,r(h)).
\tag{9}
$$
Let $v > 0$ satisfy $\langle v\rangle = 1$ and $Jv = c$ constant ($0 \le c \le C(h,r(h))$ by testing stability on $1-v$; take $v = J^{-1}1 / \langle J^{-1}1\rangle$ if $\lambda_1(J) > 0$ or the positive first eigenfunction if $\lambda_1(J)=0$). For any $\epsilon > 0$ and small $\delta > 0$, outward normal graphs over $S_h$ of height $sv$ ($0\le s \le \delta/(c+\epsilon)$) have $H_s = h + sc + O(s^2) < h + \delta$ and sweep a collar disjoint from $E_h\setminus K_h$. Extending their unit normal by a cutoff vector field of norm $\le 1$ and comparing $E_{h+\delta}$ with $E_{h+\delta}\cup G_s$ via the divergence theorem forces $G_s \subset E_{h+\delta}$ up to null sets, hence $G_s\subset K_{h+\delta}$. Inserting $G = K_{h+\delta}$ in (8) gives
$$
A(h+\delta) - A(h) \ge \frac{h A(h)}{c+\epsilon}\,\delta - K_{h,\epsilon}\delta^2.
\tag{10}
$$
For any $\lambda > 0$, $f_\lambda(h) := D(h,r(h)) + \lambda r(h)$ has convex radial derivative $D_r + \lambda = r^2 C/2 + \lambda > 0$, so by (10) its lower right Dini derivative is $\ge (r^2 C/2 + \lambda)\frac{hr}{2c} - \frac{hr^3}{4} \ge 0$ (or $+\infty$ at $c=0$ or a jump), while from the left $C(h,r(h-))\ge 0$ by continuity of (9), giving $f_\lambda(h)\ge f_\lambda(h-)$. A connectedness/supremum argument on $f_\lambda(h) + \eta h$ and sending $\eta\downarrow 0$, $\lambda\downarrow 0$ yields $D(y,r(y))\ge D(x,r(x))$ for all $0 < x < y < \min(H_+,2)$. Because $k \le 0$, $C(h,r) = 3p(h) + k/r^2$ is nondecreasing in $r > 0$, so $C(h,r) \ge C(h,r(h)) \ge 0$ for all $r\in[r(h), b]$, giving $D_r(h,r) \ge 0$ on $[r(h),b]$ and hence $D(h,b) \ge D(h,r(h))$. In particular $H_+ < 2$ (otherwise $C(h,b)\to k/b^2 < 0$ for $k=-1$, or $D(h,b)\to 0 < F_0(a_*)$ for $k=0$), and taking $x\downarrow 0$, $y\uparrow H_+$ yields
$$
D(H_+,b) \ge \underline{F}_k(a_*) := \inf_{y\ge a_*} F_k(y) = F_k\!\left(\max\!\left(a_*,\sqrt{-k/3}\right)\right).
\tag{11}
$$

#### 3.2. Conformal end repair and CMC outer cut at decay $\alpha > 3/2$ (following `#8612` §3 & Revision 1 Appendix A)

Following `#8612` §3 and Revision 1 Appendix A (Lemmas A1–A6), fix $3/2 < \beta < \min(2,\alpha)$ and a smooth cutoff $\chi = \chi_0(r/L)$ with $\chi_0 = 1$ on $(0,1]$ and $\chi_0 = 0$ on $[2,\infty)$. Set $g_L := b + \chi e$ on the end ($g_L = g$ on the core) and $d_L := R_{g_L} + 6 - \chi(R_g+6)$. Since $|\nabla\chi| + |\nabla^2\chi| \le C$ uniformly in $L$ (as the annulus $\{L\le r\le 2L\}$ has $b$-width $\log 2$), the pointwise decay $|e|+|\nabla e|+|\nabla^2 e|\le C_0 r^{-\alpha}$ gives $\operatorname{supp}(d_L)\subset \{L\le r\le 2L\}$ and $|d_L|\le C_1 L^{-\alpha}$.

For $L\ge L_1$ (so $24+d_L\ge 23$), solve on $X$
$$
(-8\Delta_{g_L} + 24 + d_L)u = -d_L, \qquad \partial_\nu u = 0 \text{ on } \partial X, \qquad u\to 0 \text{ as } r\to\infty.
\tag{12}
$$
Exhausting by $\{r < \rho\}$ with $u_\rho = 0$ on $S_\rho$, the weak truncation test $(\pm u_\rho - K_L)_+$ ($K_L = \sup|d_L|/(24-\sup|d_L|)\le C L^{-\alpha}$) yields $|u_\rho|\le C L^{-\alpha}$ without requiring a Hopf lemma on $\partial X$. On $\{r\ge r_1\}$, the barrier $\psi = C_3 L^{\beta-\alpha} r^{-\beta}$ satisfies $(-8\Delta_{g_L}+24+d_L)\psi \ge c_\beta\psi \ge |d_L|$ by (1), giving $|u|\le C L^{\beta-\alpha} r^{-\beta}$. On uniform hyperbolic unit balls $B_b(p,2)\subset \{r(p)/8 < r < 8r(p)\}$ ($r(p)\ge r_2$, where $32/r_2$ is below the systole of $(N,\hat g)$), interior $W^{2,q}$ estimates ($q > 3$) use only the uniform Lipschitz bound on $g_L^{ij}$ and the $L^\infty$ bound on $d_L$ (no modulus of continuity on $\nabla^2 e$), giving
$$
\|u\|_{W^{2,q}(B_b(p,1))} + \|u\|_{C^{1,\mu}(B_b(p,1))} \le C L^{\beta-\alpha} r(p)^{-\beta} \qquad (\mu = 1 - 3/q).
\tag{13}
$$
Setting $U := 1+u$ and $\tilde g_L := U^4 g_L$ gives $U^5(R_{\tilde g_L}+6) = \chi(R_g+6)U + 6[(1+u)^5 - 1 - 5u] \ge 0$, minimal inner faces ($\partial_\nu u = 0$), $(1-\epsilon_L)g \le \tilde g_L \le (1+\epsilon_L)g$ with $\epsilon_L = O(L^{-\alpha})\to 0$, and on $\{r > 2L\}$, $(-\Delta_b+3)u = 0$. Commuting with powers of $(1-\Delta_{\hat g})$ on exterior annuli gives $O(r^{-\beta})$ decay in every angular derivative, whence $(\partial_s^2 + 2\partial_s - 3)u = O(r^{-\beta-2})$ integrates to
$$
U = 1 + f(x)r^{-3} + O(r^{-3-\eta}) \qquad (0 < \eta < \beta - 1),
\tag{14}
$$
valid with angular and $r\partial_r$ derivatives. By (3) and a bounded-overlap covering of $\{T < r < 2T\}$ by unit hyperbolic balls (volume $O(T^2)$), $\int_{r>D} V_b(|Q(e)|+|Q(\tilde e_L)|)\,dV_b \le C D^{3-2\beta}$ uniformly in $L$, while $\int_{r>D} V_b|R_{\tilde g_L}+6|\,dV_b \le C\int_{r>D} V_b|R_g+6|\,dV_g + C L^{2(\beta-\alpha)} D^{3-2\beta}$. Integrating $\operatorname{div}_b\mathbb{U}_b(V_b,\tilde e_L - e)$ over $\{D < r < T\}$, letting $T\to\infty$, then $L\to\infty$ (using $C^1$ convergence on $S_D$), and finally $D\to\infty$ yields $m_0(\tilde g_L) \to m_0(g)$.

For $\tilde g_L$ with expansion (14), $m_0(\tilde g_L) = 8\bar f$ ($\bar f := w^{-1}\int_N f\,dA_{\hat g}$), and coordinate slices have $H_{\tilde g_L} = 2 + k/r^2 - 16 f(x)/r^3 + o(r^{-3})$. For $k\le 0$, $-\Delta_{\hat g} - 2k$ is invertible on mean-zero functions on $(N,\hat g)$; solving $(-\Delta_{\hat g} - 2k)\psi = 16(f - \bar f)$ ($\bar\psi = 0$) and taking the graph $B_T := \{s = s_T + \psi(x)/T\}$ produces least outward mean curvature $H_+(T) = 2 + k/T^2 - 16\bar f/T^3 + o(T^{-3})$ and area radius $b_T = T + O(T^{-1})$ (since $\bar\psi = 0$ cancels the $O(T^{-1})$ relative area perturbation). Applying (11) to $B_T$ and letting $T\to\infty$ gives $m_0(\tilde g_L) = \lim_{T\to\infty} D(H_+(T),b_T) \ge \underline{F}_k(\sqrt{\mathcal{A}(\tilde g_L)/w})$. Letting $L\to\infty$ and using bilipschitz area comparison $(1-\epsilon_L)\mathcal{A}(g)\le \mathcal{A}(\tilde g_L)\le (1+\epsilon_L)\mathcal{A}(g)$ together with (7) gives $m \ge \underline{F}_k(a_1)$.

For $k=-1$, stability of $N_1$ gives $a_1 \ge 1/\sqrt{3}$. Moreover $a_1 = 1/\sqrt{3}$ is excluded by the one-sided CMC foliation argument of `#8612` §1 (adapting Nunes 2013): equality in stability forces $J_{N_1} = -\Delta_{N_1}$, so projecting the mean curvature of normal graphs $t + \phi$ ($\int_{N_1}\phi = 0$) produces a smooth CMC foliation $S_t$ ($t\ge 0$) with positive lapse $\rho = 1 + O(t)$, satisfying $H_t'\int_{S_t}\rho^{-1} \le 3(A_t - A_0)$ and $A_t' = H_t\int_{S_t}\rho$. By outer area minimization $B(t) := A_t - A_0 \ge 0$, whence $(H_t)_+ \le C\int_0^t B(s)\,ds$ and $\sup_{[0,t]} B \le C' t^2 \sup_{[0,t]} B$, forcing $B\equiv 0$ and $H_t \equiv 0$ for small $t > 0$, contradicting outermostness. Thus $a_1 > 1/\sqrt{3}$, $\underline{F}_k(a_1) = F_k(a_1)$, and $m > -1/(3\sqrt{3})$. This completes the proof of Theorem 1(b) (reproducing `#8612` for $J=1$ and extending it to all $J\ge 2$). $\square$

---

### 4. Static-Potential Rigidity at Decay $\alpha > 3/2$ and Strictness for $J \ge 2$ (Proof of Theorem 1(c))

> **Attribution & Scope (Relation to `#8612`):**
> - **What follows `#8612`:** The overall **static-potential rigidity argument** follows accepted submission `#8612` (Part II, §§4–6): the fixed-metric area derivative (15) (`#8612` Eq. (14)), the conformal variation with static potential $V$ and first-variation identity (18) (`#8612` Eq. (17)), the boundary variation giving $V\mathrm{II} = 0$ and the $f^{-2}g$-equidistant flow forcing $V = 0$ on all faces, the substatic Heintze–Karcher identity (21) (`#8612` Eq. (20), building on Fogagnolo–Pinamonti 2022 and Harvie–Wang 2026 §8.2), and the conformal Killing flow $Z = u\nabla V - V\nabla u$ (`#8612` §6, building on Borghini–Fogagnolo–Pinamonti 2024 Lemma 3.3). For $J=1$, the rigidity theorem itself is already claimed in `#8612`.
> - **What is filled in or changed here:**
>   1. **§4.2 (Lemmas 4.1–4.2)** supplies complete weighted $W^{2,q}/C^1$ existence, decay, and $t$-differentiability proofs for the static potential PDE (16) and variation-repair PDE (17) at decay $\alpha > 3/2$ — explicitly left sketched in `#8612` §4 (Eqs. (15)–(16)), omitted from `#8612` Revision 1 Appendix A, and flagged in `#8612` Comment 5 — providing a direct $W^{2,q}/C^{1,\mu}$ argument (including the difference-quotient PDE, $w_t\in H^1(X)$ decay, and Neumann boundary lift) without needing pointwise Hessian or Schauder estimates on $u_t$.
>   2. **§4.3** extends the unique-continuation elimination of zero-Neumann faces to all additional physical horizon components $N_2,\dots,N_J$ (where $\kappa_i = 0$), proving **strictness $m > F_k(a_1)$ for every $J\ge 2$** alongside $K = 0$.
>   3. **§4.4 (Lemma 4.3)** supplies the complete proof of the slice mass identity (19) and pointwise linearized slice flux identity (20) at slow decay $\alpha \in (3/2,2)$ (terse in `#8612` §5 Eq. (19)).

Assume equality $m = F_k(a_1)$ holds on $(M,g)$ ($k\in\{0,-1\}$) and work on the comparison exterior $X$ with boundary $\partial X = N_1\sqcup\dots\sqcup N_J\sqcup F_1\sqcup\dots\sqcup F_K$. Set $\kappa := \frac{3a_1^2+k}{2a_1} > 0$, $\kappa_1 := \kappa$, and $\kappa_i := 0$ on $N_2,\dots,N_J,F_1,\dots,F_K$.

#### 4.1. Fixed-metric area derivative on $X$ (following `#8612` §4, Eq. (14))

For any smooth metric variation $g_t = g + t\ell + o(|t|)$ (uniformly as quadratic forms relative to $g$, with bounded continuous $\ell$), we have
$$
\mathcal{A}'(0) = \frac{1}{2}\int_{N_1} \operatorname{tr}_{N_1}\ell\,dA_g.
\tag{15}
$$
*Proof.* Using the capped manifold $X\cup O$ from Section 2.2 (Property 4), any sequence of enclosures $S_n$ of $N_1$ with $|S_n|_g \to |N_1|_g$ must enclose only $N_1$ (and no $N_i$ for $i\ge 2$ or $F_\ell$) for all large $n$ by (7). Adding the remaining untouched caps gives bounded enclosures $E_n\supset O$ with $\mathrm{Per}_g(E_n) \to \mathrm{Per}_g(O)$. Integrating $\operatorname{div} n \ge 1$ on $E_n\setminus B_R$ for a fixed large slice $S_R$ gives tightness $|E_n\setminus B_R| \le \mathrm{Per}_g(E_n) - \mathrm{Per}_g(O)\to 0$. By BV compactness and uniqueness of $O$, $E_n \to O$ in $L^1$, both the vector normal measures and total perimeter measures converge to those of $\partial O$, and extending the unit normal $\nu_{\partial O}$ to a compactly supported field of norm $\le 1$ yields $L^2$ convergence of unit normals, whence $\int_{\partial^* E_n}\operatorname{tr}_{\partial^* E_n}\ell\,dA_g \to \int_{\partial O}\operatorname{tr}_{\partial O}\ell\,dA_g$. Subtracting the fixed untouched faces gives $\int_{S_n}\operatorname{tr}_{S_n}\ell\,dA_g \to \int_{N_1}\operatorname{tr}_{N_1}\ell\,dA_g$. Combining the upper bound from the fixed competitor $N_1$ with the lower bound from $o(|t|)$-near-minimizers of $\mathcal{A}(g_t)$ proves (15). $\square$

#### 4.2. Weighted $W^{2,q}/C^1$ construction of the static potential (16) and variation repair (17) (filling in `#8612` §4, Eqs. (15)–(16))

**Lemma 4.1 (Static potential at decay $\alpha > 3/2$).** *Fix $3/2 < \beta < \min(2,\alpha)$ and $q > 3$. There exists a unique smooth solution $V$ on $X$ to*
$$
(-\Delta_g + 3)V = 0 \quad\text{on } X, \qquad \partial_\nu V = \kappa_i \quad\text{on } \partial X, \qquad V - V_b = O_1(r^{1-\beta}),
\tag{16}
$$
*where $\nu$ points into $X$ and $O_1(r^{1-\beta})$ means $|V-V_b|_b + |\nabla^b(V-V_b)|_b \le C r^{1-\beta}$ on $\{r\ge r_2\}$, together with $\|V-V_b\|_{W^{2,q}(B_b(p,1))} \le C r(p)^{1-\beta}$.*

*Proof.* Choose a smooth function $V_0$ on $X$ agreeing with $V_b = \sqrt{r^2+k}$ on $\{r\ge 2r_0\}$ and satisfying $\partial_\nu V_0 = \kappa_i$ on $\partial X$ (using a smooth collar lift). Write $V = V_0 + w$; then $w$ must satisfy
$$
(-\Delta_g + 3)w = f_0 := (\Delta_g - 3)V_0, \qquad \partial_\nu w = 0 \text{ on } \partial X, \qquad w = O_1(r^{1-\beta}).
$$
On $\{r\ge 2r_0\}$, since $\Delta_b V_b = 3 V_b$, $\nabla^2_b V_b = V_b b$, and $|\nabla^b V_b| = r \le C V_b$,
$$
f_0 = (\Delta_g - \Delta_b)V_b = (g^{ij} - b^{ij})\nabla^2_{b,ij}V_b - g^{ij}(\Gamma(g)-\Gamma(b))^l_{ij}\nabla_{b,l} V_b.
$$
By $|e| + |\nabla e| \le C_0 r^{-\alpha}$, we have $|f_0| \le C_f r^{1-\alpha}$ on $\{r\ge 2r_0\}$ (and $f_0$ is smooth on the compact core). Set $\gamma := \beta - 1 \in (\frac{1}{2}, 1)$. By (1),
$$
(-\Delta_b + 3)r^{-\gamma} = \left(3 + 2\gamma - \gamma^2 - \frac{k\gamma(\gamma-1)}{r^2}\right)r^{-\gamma} \ge 3 r^{-\gamma}
$$
for $r\ge r_1$ (since $3 + 2\gamma - \gamma^2 \in (\frac{15}{4}, 4)$ on $(\frac{1}{2},1)$). Since $|(\Delta_g-\Delta_b)r^{-\gamma}|\le C r^{-\alpha-\gamma}$, we have $(-\Delta_g+3)(A r^{-\gamma}) \ge 2 A r^{-\gamma} \ge |f_0|$ on $\{r\ge r_1\}$ for sufficiently large $A$ (because $1-\alpha < 1-\beta = -\gamma$).

Solve $(-\Delta_g+3)w_\rho = f_0$ on $\Omega_\rho = X\cap\{r<\rho\}$ with $\partial_\nu w_\rho = 0$ on $\partial X$ and $w_\rho = 0$ on $S_\rho$ by coercive Lax–Milgram. Because $f_0$ is globally bounded ($1-\alpha < -1/2 < 0$), weak truncation $(\pm w_\rho - \frac{1}{3}\|f_0\|_\infty)_+$ gives $|w_\rho|\le \frac{1}{3}\|f_0\|_\infty$ uniformly in $\rho$. Comparing $w_\rho$ with $\pm A r^{-\gamma}$ on $\{r_1 < r < \rho\}$ (choosing $A \ge \frac{1}{3}\|f_0\|_\infty r_1^\gamma$ so the barrier dominates on $S_{r_1}$) via the weak test $(\pm w_\rho - A r^{-\gamma})_+$ yields $|w_\rho|\le A r^{-\gamma}$ uniformly in $\rho$. Applying interior $W^{2,q}$ estimates ($q>3$) on uniform hyperbolic unit balls $B_b(p,1)\subset B_b(p,2)$ (where $g^{ij}$ is uniformly Lipschitz and $|f_0|\le C r(p)^{1-\alpha}\le C r(p)^{-\gamma}$, requiring no Hölder bound on $\nabla^2 e$) and Neumann $W^{2,q}$ estimates on the compact core gives
$$
\|w_\rho\|_{W^{2,q}(B_b(p,1))} + \|w_\rho\|_{C^{1,\mu}(B_b(p,1))} \le C r(p)^{-\gamma} = C r(p)^{1-\beta},
$$
uniformly in $\rho$. Passing to a subsequence via compact embedding $W^{2,q}\hookrightarrow C^1$ produces a smooth solution $w$ (qualitatively smooth since $g$ is smooth), unique by the maximum principle on $\Omega_\rho$ since $w\to 0$. $\square$

**Lemma 4.2 (Scalar-corrected metric variations and $C^1$ differentiability in $t$).** *Let $g^0_t$ ($|t|\le t_0$) be a smooth one-parameter family of metrics agreeing with $g$ outside a compact subset $K_0\subset X$ and preserving $H_{g^0_t} = 0$ on $\partial X$, with $l := \dot g^0_0$ and $d_t := R_{g^0_t} - R_g$ (compactly supported in $K_0$, $d_t = t\,(DR)_g l + O_{C^\infty}(t^2)$). For all small $|t|$, the problem*
$$
(-8\Delta_{g^0_t} + 24 + d_t)u_t = -d_t \quad\text{on } X, \qquad \partial_{\nu_t} u_t = 0 \text{ on } \partial X, \qquad u_t \to 0 \text{ as } r\to\infty
\tag{17}
$$
*has a unique smooth solution $u_t$ satisfying $\|u_t\|_{W^{2,q}(B_b(p,1))} + \|u_t\|_{C^{1,\mu}(B_b(p,1))} \le C|t|\,r(p)^{-\beta}$ for $r(p)\ge r_2$, and as $t\to 0$, $u_t/t \to v$ in $C^1_{\mathrm{loc}}(X)$ (in particular in $C^1(S_{R_0})$ for any fixed slice $S_{R_0}$ outside $K_0$), where $v$ is the unique decaying solution of $(-8\Delta_g + 24)v = -(DR)_g l$, $\partial_\nu v = 0$.*

*Proof.* Since $d_t$ is supported in the fixed compact set $K_0$ and $|d_t|\le C_0 |t|$, for $|t|$ small enough $24 + d_t \ge 23$. Just as in Lemma 4.1 (using the $r^{-\beta}$ barrier outside $K_0$, where $d_t = 0$ and $g^0_t = g$), unique smooth solutions $u_t$ and $v$ exist with $|u_t| \le C|t|\,r^{-\beta}$, $|v| \le C r^{-\beta}$, and by interior $W^{2,q}$ estimates on uniform unit balls $B_b(p,1)$ and Neumann $W^{2,q}$ estimates on the compact core $K\supset K_0$,
$$
\|u_t\|_{W^{2,q}(B_b(p,1))} + \|u_t\|_{C^{1,\mu}(B_b(p,1))} \le C|t|\,r(p)^{-\beta}, \qquad \|u_t\|_{W^{2,q}(K)} + \|u_t\|_{C^{1,\mu}(K)} \le C|t|.
$$
Form the difference quotient $w_t := u_t/t - v$ ($t\neq 0$). Subtracting the equations for $u_t/t$ and $v$ yields
$$
(-8\Delta_g + 24)w_t = F_t := 8(\Delta_{g^0_t} - \Delta_g)\frac{u_t}{t} - d_t \frac{u_t}{t} - \left(\frac{d_t}{t} - (DR)_g l\right),
$$
with boundary condition $\partial_\nu w_t = (\partial_\nu - \partial_{\nu_t})(u_t/t)$ on $\partial X$. Observe that:
1. $F_t$ is supported in the fixed compact set $K_0$ (since $g^0_t = g$ and $d_t = 0$ outside $K_0$).
2. On $K_0$, the coefficients of $\Delta_{g^0_t} - \Delta_g$ are $O_{C^\infty}(|t|)$ while $\|u_t/t\|_{W^{2,q}(K)} \le C$, so $\|(\Delta_{g^0_t}-\Delta_g)(u_t/t)\|_{L^q(K_0)} \le C|t|$; similarly $\|d_t(u_t/t)\|_{L^\infty(K_0)} \le C|t|$ and $\|d_t/t - (DR)_g l\|_{L^\infty(K_0)} \le C|t|$. Hence $\|F_t\|_{L^q(X)} \le C|t|$.
3. On $\partial X$, $\nu_t - \nu = O_{C^\infty}(|t|)$ (in fact $\nu_t = \nu$ for our collar variations preserving the unit normal), so $\|\partial_\nu w_t\|_{W^{1-1/q,q}(\partial X)} \le C|t|\,\|u_t/t\|_{W^{2,q}(K)} \le C|t|$.

Since $|w_t| + |\nabla w_t| = O(r^{-\beta})$ with $2\beta > 3$ and $dV_b \sim r\,dr\,dA_{\hat g}$, we have $w_t \in H^1(X)$ and $\int_{S_R}|w_t \partial_n w_t|\,dA_g = O(R^{2-2\beta}) \to 0$ as $R\to\infty$. Subtracting a compactly supported $W^{2,q}$ Neumann lift $\tilde\phi_t$ satisfying $\partial_\nu \tilde\phi_t = \partial_\nu w_t$ on $\partial X$ and $\|\tilde\phi_t\|_{W^{2,q}(K)} \le C|t|$, the difference $\tilde w_t := w_t - \tilde\phi_t$ satisfies $(-8\Delta_g + 24)\tilde w_t = F_t - (-8\Delta_g + 24)\tilde\phi_t$ with homogeneous Neumann boundary condition $\partial_\nu \tilde w_t = 0$ on $\partial X$; testing against $\tilde w_t$ yields $\|w_t\|_{H^1(X)} \le C|t|$, and local elliptic $W^{2,q}$ estimates give $\|w_t\|_{W^{2,q}(K')} \le C(\|w_t\|_{L^2(K'')} + \|F_t\|_{L^q(K'')} + \|\tilde\phi_t\|_{W^{2,q}(K'')}) \le C|t|$ on any compact $K'\subset X$. By Morrey's embedding ($q>3$), $\|w_t\|_{C^{1,\mu}(K')} \le C|t| \to 0$. In particular, $u_t/t \to v$ in $C^1(S_{R_0})$ directly in $W^{2,q}/C^{1,\mu}$ without needing pointwise Hessian or Schauder bounds on $u_t$. $\square$

#### 4.3. Derivation of staticity and forced connectedness $J=1$, $K=0$ (following `#8612` §4, extended to $J \ge 2$)

For $g_t := (1+u_t)^4 g^0_t$, $R_{g_t} + 6 = (1+u_t)^{-5}[(R_g+6)(1+u_t) + 6((1+u_t)^5 - 1 - 5u_t)] \ge 0$, every face of $\partial X$ remains minimal, and outside $K_0$, $g_t - g = ((1+u_t)^4 - 1)g$. Writing $\tilde e_t = g_t - b = e + 4 u_t b + E_t$, the linear conformal flux satisfies the pointwise algebraic identity
$$
\mathbb{U}_b(V_b, 4u_t b)(\nu_b) = 8(u_t\,\partial_{\nu_b} V_b - V_b\,\partial_{\nu_b} u_t),
$$
while $|E_t| + |\nabla E_t| \le C|t|(|e|r^{-\beta} + |t| r^{-2\beta})$ and $|(u_t\partial_n V - V\partial_n u_t) - \frac{1}{8}\mathbb{U}_b(V_b,4u_t b)(\nu_b)| = O(|t| r^{1-\alpha-\beta}) + O(|t| r^{1-2\beta})$, whose integral over $S_R$ is $O(|t| R^{3-2\beta})\to 0$. Because both $V$ and $u_t$ solve $(-\Delta_g+3)y = 0$ on $\{r\ge R_0\}$ (choosing $S_{R_0}$ outside $K_0$), Green's identity makes $\int_{S_R} (u_t\partial_n V - V\partial_n u_t)\,dA_g$ independent of $R\ge R_0$:
$$
4w\bigl(m_0(g_t) - m_0(g)\bigr) = 8\int_{S_{R_0}} (u_t\,\partial_n V - V\,\partial_n u_t)\,dA_g.
$$
By Lemma 4.2, $u_t/t \to v$ in $C^1(S_{R_0})$, so differentiating at $t=0$ and applying Green's identity on $X\cap\{r\le R_0\}$ with (16) and $(-8\Delta_g+24)v = -(DR)_g l$, $\partial_\nu v = 0$, gives
$$
4w\,m_0'(0) = 8\int_{S_{R_0}} (v\,\partial_n V - V\,\partial_n v)\,dA_g = -\int_X V\,(DR)_g l\,dV_g + 8\kappa\int_{N_1} v\,dA_g.
$$
On the other hand, Theorem 1(b) holds for $g_t$ on the fixed topology of $X$ for both signs of $t$, giving $4w m_0(g_t) - 4w F_k(\sqrt{\mathcal{A}(g_t)/w}) \ge 0$ with equality at $t=0$. Since $\frac{d}{dA}[4w F_k(\sqrt{A/w})] = 2\kappa$ and the metric variation is $\ell = l + 4vg$ ($\operatorname{tr}_{N_1}\ell = \operatorname{tr}_{N_1} l + 8v$), (15) cancels the $8\kappa\int_{N_1} v$ term identically, leaving
$$
0 = -\int_X V\,(DR)_g l\,dV_g - \kappa\int_{N_1}\operatorname{tr}_{N_1} l\,dA_g.
\tag{18}
$$
Testing with arbitrary $l\in C^\infty_c(\mathrm{int}(X))$ gives $(DR)_g^* V = \nabla^2 V - (\Delta V)g - V\mathrm{Ric}_g = 0$; combined with $\Delta V = 3V$, this yields $\nabla^2 V = V(\mathrm{Ric}_g + 3g)$ and $R_g = -6$ wherever $V\neq 0$, hence everywhere by unique continuation along geodesics.

Following `#8612` §4, allow arbitrary tangential variations $l$ on each face $N_i$ ($i=1,\dots,J$) and $F_\ell$ ($\ell=1,\dots,K$) preserving $H_{g^0_t}=0$ (in a collar $ds^2+\gamma_s$, deform $\gamma_s\mapsto \gamma_s(\exp(tK_s)\cdot,\cdot)$ with $\partial_s\operatorname{tr} K_s|_{s=0} = 0$, which fixes $\nu$ and $H'=0$). Integration by parts of $\int_X V(DR)_g l$ on a minimal boundary with domain-outward normal $n = -\nu$ yields $\int_{\partial X}[2V H'_\nu(l) + \langle -(\partial_\nu V)\gamma + V\mathrm{II}_\nu, l^T\rangle]\,dA_g$; substituting into (18) cancels the $\kappa_i$ terms and gives $V\mathrm{II} = 0$ on every face of $\partial X$.

On every connected minimal face $S\subset \partial X$, restricting $\nabla^2 V = V(\mathrm{Ric}_g+3g)$ tangentially and using $\Delta_g V = 3V$, $H=0$ gives $J_S(V|_S) = -\Delta_S V - (\mathrm{Ric}(\nu,\nu)+|\mathrm{II}|^2)V = -|\mathrm{II}|^2 V = 0$. By stability and connectedness of $S$, either $V|_S \equiv 0$ or $V|_S$ has strict sign. If $V|_S$ had strict sign, let $f := \pm V > 0$ near $S$ and consider the outward equidistant foliation for $f^{-2}g$; its mean curvature evolves by $H' = H\partial_\nu f - |\mathrm{II}|^2 f$, so $H \le 0$ on outward leaves starting from $H=0$, contradicting joint strict outward area minimization of $\partial X$. Therefore $V \equiv 0$ on **every** face of $\partial X$.

**Multi-component strictness (extending `#8612` to $J \ge 2$):** If any additional physical horizon $N_2,\dots,N_J$ or any auxiliary face $F_1,\dots,F_K$ existed, then on that face $S$ we would have both $V=0$ and $\partial_\nu V = 0$, hence $V = 0$ and $dV = 0$ along $S$. Along normal geodesics $\gamma(s)$ leaving $S$, $v(s) = V(\gamma(s))$ solves $v''(s) = (\mathrm{Ric}(\dot\gamma,\dot\gamma)+3)v(s)$ with $v(0) = v'(0) = 0$, forcing $V\equiv 0$ on a collar and hence on all of $X$, contradicting $V\to +\infty$ at infinity. Therefore **$J = 1$ and $K = 0$** (in particular $X = M$, $M$ is orientable, and **$m > F_k(a_1)$ holds strictly whenever $J\ge 2$**). Moreover, by the strong maximum principle $V > 0$ on $\mathrm{int}(M)$, and $\nabla^2 V|_{T\Sigma\times T\Sigma} = 0$ together with $\partial_\nu V|_\Sigma = \kappa > 0$ implies $\mathrm{II}_\Sigma = 0$ (total geodesicity of $\Sigma := \partial_1 M$).

#### 4.4. Pointwise linearized slice flux and slice mass identity (19) at slow decay $\alpha \in (3/2,2)$ (filling in `#8612` §5, Eq. (19))

**Lemma 4.3 (Slice mass identity at decay $\alpha > 3/2$).** *On the static ALH exterior $(M,g,V)$ satisfying $g-b = O_2(r^{-\alpha})$ ($\alpha > 3/2$) and Lemma 4.1 ($V - V_b = O_1(r^{1-\beta})$, $3/2 < \beta < \min(2,\alpha)$),*
$$
\lim_{T\to\infty} \int_{S_T}\left(\frac{2V}{H} - \partial_n V\right)dA_g = -w\,m_0.
\tag{19}
$$

*Proof.* Set $E := \mathrm{Ric}_g + 2g$ (traceless since $R_g = -6$). On $S_T$, the static equation $\nabla^2 V = V(\mathrm{Ric}_g + 3g)$ restricted to $S_T$ gives
$$
\Delta_{S_T} V + H\,\partial_n V = \Delta_g V - \nabla^2 V(n,n) = 3V - V\bigl(\mathrm{Ric}_g(n,n) + 3\bigr) = 2V - V E(n,n),
$$
so $2V - H\partial_n V = \Delta_{S_T} V + V E(n,n)$. Since $g - b = O_2(r^{-\alpha})$, we have $H = H_b + O(T^{-\alpha}) = 2 + O(T^{-\beta})$, $E = O(T^{-\alpha}) = O(T^{-\beta})$, and $V = V_b + O(T^{1-\beta})$. Notice that in the quotient $\frac{2V}{H} - \partial_n V = \frac{\Delta_{S_T} V + V E(n,n)}{H}$, expanding $\frac{1}{H} = \frac{1}{2} + \frac{2-H}{2H}$ shows:
- $\int_{S_T} \frac{\Delta_{S_T} V}{2}\,dA_g = 0$;
- by the equation above, $|\Delta_{S_T} V| = |2V - H\partial_n V - V E(n,n)|$; since $2V_b - H_b \partial_{\nu_b} V_b = 2\sqrt{T^2+k} - \frac{2\sqrt{T^2+k}}{T}\cdot T = 0$ identically, expanding $2V - H\partial_n V$ around $(V_b, H_b, \nu_b)$ gives $|\Delta_{S_T} V| \le C T^{1-\beta}$, so $\int_{S_T} |\frac{2-H}{2H}\,\Delta_{S_T} V|\,dA_g \le C T^2 \cdot T^{-\beta}\cdot T^{1-\beta} = O(T^{3-2\beta}) \to 0$;
- similarly $\int_{S_T} \frac{V E(n,n)}{H}\,dA_g = \frac{1}{2}\int_{S_T} V_b(T)\,E(n,n)\,dA_g + O(T^{3-2\beta})$.

Next, by the Gauss equation on $S_T$ with $R_g = -6$, $E(n,n) = \mathrm{Ric}_g(n,n) + 2 = \frac{1}{4}H^2 - 1 - K_{S_T} - \frac{1}{2}|\mathring{\mathrm{II}}|^2$. Since $|\mathring{\mathrm{II}}| = O(T^{-\alpha})$ and $\int_{S_T} K_{S_T}\,dA_g = 2\pi\chi(N) = kw$, expanding $dA_g = (1 + \frac{1}{2}\operatorname{tr}_{S_T}^b e + O(T^{-2\alpha}))\,dA_b$ and $H^2/4 - 1 = (H_b^2/4 - 1) + \frac{1}{2}H_b(H-H_b) + O(T^{-2\alpha}) = \frac{k}{T^2} + \frac{1}{2}H_b(H-H_b) + O(T^{-2\alpha})$ yields (since $\int_{S_T} \frac{k}{T^2}\,dA_b = kw$ cancels $-\int_{S_T} K_{S_T}\,dA_g$):
$$
\frac{1}{2}\int_{S_T} V_b(T)\,E(n,n)\,dA_g = \frac{V_b k}{4 T^2}\int_{S_T} \operatorname{tr}_{S_T}^b e\,dA_b + \frac{V_b H_b}{4}\int_{S_T} (H - H_b)\,dA_b + O(T^{3-2\beta}).
$$
Now use the pointwise linearized slice flux identity on $S_T$ (for any symmetric $2$-tensor $e$ with $1$-jet at $S_T$, derived from $\mathrm{II}_b = (V_b/T)\gamma_b$, $\nu_b(V_b) = T$, and the first variation formula for mean curvature):
$$
\mathbb{U}_b(V_b,e)(\nu_b) = -2 V_b\, H'_b(e) - \frac{k}{T}\operatorname{tr}_{S_T}^b e - V_b\,\operatorname{div}_{S_T}\!\bigl(e(\nu_b,\cdot)^T\bigr).
\tag{20}
$$
Integrating (20) over $S_T$ eliminates the tangential divergence, while $H - H_b = H'_b(e) + O(T^{-2\alpha})$ and $V_b H_b = 2 V_b^2/T = 2T(1+k/T^2)$, $V_b/T = 1 + O(T^{-2})$. Hence
$$
\int_{S_T}\left(\frac{2V}{H} - \partial_n V\right)dA_g = -\frac{1}{4}\int_{S_T} \mathbb{U}_b(V_b,e)(\nu_b)\,dA_b + O(T^{3-2\beta}) \longrightarrow -w\,m_0
$$
as $T\to\infty$, since $3 - 2\beta < 0$. $\square$

#### 4.5. Substatic Heintze–Karcher identity, conformal Killing flow, and global Kottler isometry (following `#8612` §§5–6)

Having reduced equality to $J=1, K=0$ and established Lemma 4.3, we complete Kottler rigidity following `#8612` §§5–6 (building on Fogagnolo–Pinamonti 2022, Harvie–Wang 2026 §8.2, and Borghini–Fogagnolo–Pinamonti 2024 Lemma 3.3). Set $c := \frac{2|\Sigma|}{3(3|\Sigma|+kw)} = \frac{2}{3(3+k/a_1^2)} > 0$. On $\Omega_T := M\cap\{r<T\}$, solve $\Delta_g u_T - 3 u_T = -1$ with $u_T = c$ on $\Sigma$ and $u_T = 0$ on $S_T$. Define $T_0 := \mathrm{Ric}_g + 3g$, $B := \nabla^2 u_T - u_T T_0$, $C := B + \frac{1}{3}g$, and $W := V\nabla u_T - u_T\nabla V$. Then $\operatorname{tr}_g B = -1$, $\operatorname{tr}_g C = 0$, $\operatorname{div}_g C = 0$ (by contracted Bianchi and $R_g = -6$), $\frac{1}{2}\mathcal{L}_W g = V B$, $\operatorname{div}_g W = -V$, and $\operatorname{div}_g(C(W,\cdot)) = V|C|^2$. On $S_T$, $W = V u_n n$ and $C_{nn} = -\frac{2}{3} - H u_n$. On $\Sigma$ (outward domain normal $-\nu$), $W = -c\kappa\nu$ and $C_{\nu\nu} = -\frac{2}{3} + c(3 + K_\Sigma)$ (using $\mathrm{II}_\Sigma = 0$ and Gauss $\operatorname{tr}_\Sigma T_0 = 3 + K_\Sigma$). Our choice of $c$ makes $\int_\Sigma C_{\nu\nu}\,dA_g = 0$, while $\int_{S_T} V u_n\,dA_g = -\int_{\Omega_T} V\,dV_g - c\kappa|\Sigma|$. Integrating $\operatorname{div}_g(C(W,\cdot)) = V|C|^2$ over $\Omega_T$ and completing the square on $S_T$ yields
$$
\frac{3}{2}\left[\int_{\Omega_T} V|C|^2\,dV_g + \int_{S_T} V H\left(u_n + \frac{2}{3H}\right)^2 dA_g\right] = \frac{2}{3}\int_{S_T}\frac{V}{H}\,dA_g - \int_{\Omega_T} V\,dV_g - c\kappa|\Sigma|.
\tag{21}
$$
Since $3\int_{\Omega_T} V\,dV_g = \int_{S_T}\partial_n V\,dA_g - \kappa|\Sigma|$, Lemma 4.3 gives as $T\to\infty$:
$$
\lim_{T\to\infty}\text{RHS of (21)} = -\frac{w m_0}{3} + \left(\frac{1}{3} - c\right)\kappa|\Sigma| = -\frac{w}{3}F_k(a_1) + \frac{a_1^2 + k}{3(3a_1^2+k)}\cdot\frac{3a_1^2+k}{2a_1}\cdot w a_1^2 = \frac{w}{6}\bigl(-(k a_1 + a_1^3) + (a_1^3 + k a_1)\bigr) = 0.
$$
By the maximum principle, $0\le u_T\le\max(c,1/3)$ uniformly in $T$, so elliptic estimates give smooth subsequential convergence $u_T\to u$ on compact subsets up to $\Sigma$, with $C = \nabla^2 u - u(\mathrm{Ric}_g + 3g) + \frac{1}{3}g \equiv 0$ on $M$. Taking the tangential trace of $C=0$ on $\Sigma$ gives $c(3+K_\Sigma) = 2/3$, hence $K_\Sigma \equiv k/a_1^2$.

Define the vector field $Z := u\nabla V - V\nabla u$. Since $C=0$ and $\nabla^2 V = V(\mathrm{Ric}_g+3g)$, we have
$$
\mathcal{L}_Z g = \frac{2V}{3}\,g, \qquad Z^\flat = -V^2\,d(u/V) \quad (V > 0), \qquad Z|_\Sigma = d_0\nu \quad \left(d_0 := c\kappa = \frac{a_1}{3} > 0\right).
$$
Flowing from $\Sigma$ along $Z$ (parameter $\lambda\ge 0$) pulls the metric back to $g = E(\lambda,x)^2(d_0^2 d\lambda^2 + g_\Sigma)$ with $E(0,x) = 1$, $\partial_\lambda\log E = V/3$. From $Z^\flat = -V^2 d(u/V)$, $u/V = q(\lambda)$ depends only on $\lambda$, and $q'(\lambda) = -d_0^2 E^2/V^2$ implies $V/E$ is constant on each slice, so $\partial_\lambda(E^{-1}) = -V/(3E)$ depends only on $\lambda$, making both $E$ and $V$ radial. Setting $ds = d_0 E\,d\lambda$, $r = a_1 E$, and $h_0 = g_\Sigma / a_1^2$ gives $g = ds^2 + r^2 h_0$, $K_{h_0} = k$, $r(0) = a_1$, $r_s = V$, and $2r r_{ss} + r_s^2 = k + 3r^2$, whence $r(k + r^2 - r_s^2)/2 \equiv F_k(a_1) = m$ and $r_{ss} = r + m/r^2 > 0$. Completeness and finiteness of $\int_{a_1}^r dy/\sqrt{y^2+k-2m/y}$ and $ds/d\lambda = r/3 \ge a_1/3$ imply the flow reaches every $r\in[a_1,\infty)$ and its image is open and closed in $M$, hence all of $M$. Finally, on level sets $\{V=L\}$ ($L\to\infty$), $V = V_b + O_1(r^{1-\beta})$ implies the rescaled induced metrics $L^{-2} g|_{\{V=L\}}$ converge uniformly both to $\hat g$ (in the end chart) and to $h_0$ (in the flow coordinates), yielding inverse $1$-Lipschitz subsequential limits that form a distance isometry—hence smooth Riemannian isometry—between $(N,h_0)$ and $(N,\hat g)$. Thus $(M,g)$ is isometric to the Kottler exterior. This completes the proof of Theorem 1(c) (establishing strictness $m > F_k(a_1)$ for $J\ge 2$, and supplying complete proofs of the sketched PDE and slice-mass steps in `#8612` for $J=1$). $\square$

---

### 5. Sharpness Outside Outermostness: Explicit Toroidal Counterexample (Proof of Theorem 2)

> **Attribution & Scope (Relation to Challenge `#2090`):**
> - **Credit to Challenge `#2090`:** Region I below — the conformal Green's-function point blow-up $g_\varepsilon = (1 + \varepsilon G(\cdot, p_0))^4 g_{\mathrm{HM}}$ of the Horowitz–Myers AdS$_4$ soliton, its strict scalar-curvature excess $R_{g_\varepsilon} + 6 > 0$, the explicit supersolution $\rho^{-3}$, and the exact mass formula $m(g_\varepsilon) = -\frac{1}{4} + \frac{8\pi}{w}\varepsilon < 0$ via Green's identity with $\rho$ — is due to **Physics Commons upheld Challenge `#2090` (Qingyun Qian, December 2026)**.
> - **What is new here (outside the posed outermostness hypothesis):** Whereas `#2090` truncated the blown-up soliton at the minimal 2-sphere neck $\Sigma_\varepsilon \cong S^2$ (demonstrating failure when genus matching is omitted), Regions II–IV and the Riemannian monotonicity proof below extend past the Schwarzschild neck (so the resulting boundary is **not** outermost) and smoothly attach a toroidal horn-cap terminating at a connected, totally geodesic, **strictly outer-area-minimizing** torus $\Sigma \cong T^2$ with $\operatorname{genus}(\Sigma) = \operatorname{genus}(T^2) = 1$, $R_g > -6$, and $m < 0 < F_0(a_0)$.

We construct a smooth complete ALH 3-manifold $(M_{\varepsilon,a_0},g_{\varepsilon,a_0})$ with flat toroidal infinity $(T^2,\hat g)$ ($k=0$, $w = \frac{4\pi}{3}L$ for any fixed $L>0$), $R_g > -6$ everywhere, $g-b = O_2(\rho^{-3})$, negative mass $m < 0$, and a connected smooth totally geodesic boundary $\Sigma\cong T^2$ of area $w a_0^2$ that is **strictly outer-area-minimizing** (uniquely realizing $A_{\min}(\Sigma;g)$), via four explicit smoothly glued regions.

#### Region I: Point-blown-up Horowitz–Myers soliton (following Challenge `#2090`)

Following Challenge `#2090` (Qingyun Qian, Dec 2026), start with the smooth complete Horowitz–Myers soliton on $\mathbb{R}^2\times S^1$:
$$
g_{\mathrm{HM}} = \frac{d\rho^2}{\rho^2 - \rho^{-1}} + (\rho^2 - \rho^{-1})\,d\theta_1^2 + \rho^2\,d\theta_2^2, \qquad \rho\ge 1,\quad \theta_1\in\mathbb{R}/\tfrac{4\pi}{3}\mathbb{Z},\quad \theta_2\in\mathbb{R}/L\mathbb{Z}.
$$
It has $R_{g_{\mathrm{HM}}} \equiv -6$, flat toroidal infinity of area $w = \frac{4\pi}{3}L$, and Chruściel–Herzlich mass $m(g_{\mathrm{HM}}) = -\frac{1}{4}$. Fix a point $p_0$ on the core circle $\{\rho=1\}$. Because $g_{\mathrm{HM}}$ has $R = -6$ and $\lambda_1(-\Delta_{g_{\mathrm{HM}}}+3) \ge 3 > 0$, there is a unique positive Green's function $G(\cdot,p_0)$ solving $(-\Delta_{g_{\mathrm{HM}}}+3)G = 4\pi\delta_{p_0}$ and $G\to 0$ at infinity (with the explicit supersolution $(-\Delta_{g_{\mathrm{HM}}}+3)\rho^{-3} = 12\rho^{-6} > 0$ from `#2090`, so $G = O_2(\rho^{-3})$). For small $\varepsilon > 0$, set $u_\varepsilon := 1 + \varepsilon G$ and $g_\varepsilon := u_\varepsilon^4 g_{\mathrm{HM}}$ on $(\mathbb{R}^2\times S^1)\setminus\{p_0\}$. As shown in `#2090`:
- $R_{g_\varepsilon} + 6 = 6\bigl(1 - \frac{1 + 5\varepsilon G}{(1+\varepsilon G)^5}\bigr) > 0$ everywhere;
- Applying Green's identity to $G$ and the static function $\rho$ (which satisfies $(-\Delta_{g_{\mathrm{HM}}}+3)\rho = 0$ and $\rho(p_0) = 1$) gives $\lim_{R\to\infty}\int_{S_R} (G\partial_n\rho - \rho\partial_n G)\,dA = 4\pi\rho(p_0) = 4\pi$, hence
  $$
  m(g_\varepsilon) = -\frac{1}{4} + \frac{8\pi}{w}\varepsilon < 0 \qquad \text{for all } 0 < \varepsilon < \frac{w}{32\pi}.
  \tag{22}
  $$

#### Region II: Explicit 3D cutoff annulus to Schwarzschild (behind the minimal neck)

In geodesic normal coordinates $y = (y_1,y_2,y_3)$ for $g_{\mathrm{HM}}$ centered at $p_0$ (with $y_3$ along the core circle $\theta_2$), the curvature of $g_{\mathrm{HM}}$ at $\rho=1$ has sectional curvatures $K_{12} = 0$, $K_{13} = K_{23} = -\frac{3}{2}$, and $\mathrm{Ric}_{g_{\mathrm{HM}}}(p_0) = \operatorname{diag}(-\frac{3}{2},-\frac{3}{2},-3)$. By Gauss's lemma ($g^{ij}y_j = y^i$) and $\sqrt{\det g_{\mathrm{HM}}} = 1 - \frac{1}{6}\mathrm{Ric}_{kl}(p_0)y^k y^l + O(|y|^4)$ (the cubic term vanishes by reflection symmetry at $p_0$),
$$
(-\Delta_{g_{\mathrm{HM}}} + 3)\frac{1}{|y|} = \frac{11/3 + \frac{1}{6}(3\cos^2\theta - 1)}{|y|} + O(|y|).
$$
Since $-\Delta_{\mathrm{Euc}}|y| = -2/|y|$ and $-\Delta_{\mathrm{Euc}}(|y|(3\cos^2\theta-1)) = 4(3\cos^2\theta-1)/|y|$, the local expansion of $G$ is
$$
G(y) = \frac{1}{|y|} + A_0 + \left(\frac{11}{6} - \frac{1}{24}(3\cos^2\theta - 1)\right)|y| + O(|y|^2),
$$
with $A_0\in\mathbb{R}$ the Robin constant. Rescale $\tilde y := y/\varepsilon$, set $c_\varepsilon := 1 + \varepsilon A_0$, and compare $\tilde g_\varepsilon(\tilde y) := \varepsilon^{-2} g_\varepsilon(\varepsilon\tilde y)$ with the scalar-flat Schwarzschild metric $\tilde g_{S,\varepsilon}(\tilde y) := (c_\varepsilon + 1/|\tilde y|)^4\delta_{\mathrm{Euc}}$ on the annulus $\{r_0/2 \le |\tilde y| \le r_0\}$ ($0 < r_0 \ll 1$ fixed independently of $\varepsilon$, hence lying strictly behind the minimal Schwarzschild neck sphere $\{|\tilde y| \approx 1\}$):
$$
\tilde g_\varepsilon(\tilde y) - \tilde g_{S,\varepsilon}(\tilde y) = \varepsilon^2\left[\left(c_\varepsilon + \frac{1}{r}\right)^4 Q(\tilde y) + 4\left(c_\varepsilon + \frac{1}{r}\right)^3 h_1(\tilde y)\,\delta\right] + O(\varepsilon^3 r^{-2}),
$$
where $Q(\tilde y) = O(r^2)$ and $h_1(\tilde y) = O(r)$ ($r = |\tilde y|$). Since $\tilde g_{S,\varepsilon} \sim r_0^{-4}\delta$ and $\tilde g_{S,\varepsilon}^{-1}\sim r_0^4\delta$, the relative perturbation $\tilde g_{S,\varepsilon}^{-1}(\tilde g_\varepsilon - \tilde g_{S,\varepsilon})$ has size $O(\varepsilon^2 r_0^2)$, while $\tilde g_{S,\varepsilon}$-covariant derivatives scale as $r_0^2 \partial_{\tilde y} \sim r_0$, so linearly interpolating $\tilde g_{\mathrm{interp}} := (1-\chi)\tilde g_{S,\varepsilon} + \chi\tilde g_\varepsilon$ ($\chi = \eta((r - r_0/2)/(r_0/2))$ for a smooth step $\eta$ from $0$ to $1$) yields
$$
R(\tilde g_{\mathrm{interp}}) = R(\tilde g_{S,\varepsilon}) + O(\varepsilon^2 r_0^4) = O(\varepsilon^2 r_0^4) \implies R(g_{\mathrm{interp}}) + 6 = 6 + O(r_0^4).
$$
Fixing $r_0 > 0$ sufficiently small (e.g., $r_0 = 0.04$), we obtain $R(g_{\mathrm{interp}}) + 6 > 5.99$ throughout $\{r_0/2 \le |\tilde y| \le r_0\}$ for all sufficiently small $\varepsilon > 0$.

#### Region III: 1D warped-product bridge from Schwarzschild to Euclidean $\mathbb{R}^3$

Inside $|\tilde y| \le r_1 := r_0/2$ (going past the neck toward $|\tilde y|\downarrow 0$), the physical areal radius $\phi(r) = \varepsilon(c_\varepsilon + 1/r)^2 r = \varepsilon(c_\varepsilon^2 r + 2c_\varepsilon + 1/r)$ **increases** as $r\downarrow 0$, starting at $\phi_1 := \phi(r_1) \sim \varepsilon/r_1$. In areal coordinate $\phi\ge \phi_1$, the Schwarzschild metric $g_{S,\varepsilon}$ is
$$
g_{S,\varepsilon} = \frac{d\phi^2}{1 - 4c_\varepsilon\varepsilon/\phi} + \phi^2 g_{S^2} = \frac{d\phi^2}{1 + \phi^2 - \mu_S(\phi)/\phi} + \phi^2 g_{S^2}, \qquad \mu_S(\phi) := \phi^3 + 4c_\varepsilon\varepsilon.
$$
Set $\delta := (40 c_\varepsilon\varepsilon)^{1/3}$ (so $\phi_1 < 0.25\delta$ for small $\varepsilon$). On $[\phi_1,\delta]$, define the smooth 1D warped-product bridge
$$
g_{\mathrm{bridge}} := \frac{d\phi^2}{1 + \phi^2 - \mu(\phi)/\phi} + \phi^2 g_{S^2}, \qquad \mu(\phi) := \phi^3 + 4c_\varepsilon\varepsilon\left(1 - \eta\!\left(\frac{\phi - 0.5\delta}{0.45\delta}\right)\right).
\tag{23}
$$
At $\phi = \phi_1$ ($\phi < 0.5\delta$), $\mu = \mu_S$ identically, matching $g_{S,\varepsilon}$ smoothly. Near $\phi = \delta$ ($\phi \in [0.95\delta, \delta]$), $\mu(\phi) = \phi^3$, matching the flat Euclidean ball interior $d\phi^2 + \phi^2 g_{S^2}$ ($\phi \le \delta$) smoothly. Using $R + 6 = 2\mu'(\phi)/\phi^2$ and any smooth monotone cutoff $\eta$ with $\max|\eta'| \le 2.5$ (supported in $[0,1]$):
$$
\mu'(\phi) \ge 3\phi^2 - \frac{4 c_\varepsilon\varepsilon}{0.45\delta}\cdot 2.5 = 3\phi^2 - \frac{5}{9}\delta^2 \ge 3(0.5\delta)^2 - \frac{5}{9}\delta^2 = \frac{7}{36}\delta^2 > 0,
$$
and on $\phi \in [0.5\delta, 0.95\delta]$ directly $R + 6 = 2\mu'(\phi)/\phi^2 \ge 6 - \frac{10}{9}(\delta/\phi)^2 \ge 6 - \frac{40}{9} = \frac{14}{9} > 1.5 > 0$ (while $R + 6 = 6$ outside $[0.5\delta, 0.95\delta]$, and the explicit smooth bump in `verify.py` achieves $\min_{[\phi_1,\delta]}(R+6) \approx 4.166 > 4$), together with $1 + \phi^2 - \mu(\phi)/\phi = 1 - \frac{4c_\varepsilon\varepsilon(1-\eta)}{\phi} \ge 1 - \frac{4c_\varepsilon\varepsilon}{\phi_1} > 0.9$. Thus $g_{\mathrm{bridge}}$ is smooth with $R + 6 \ge \frac{14}{9} > 0$ everywhere on $[\phi_1,\delta]$.

#### Region IV: Smooth toroidal horn-cap with totally geodesic $\Sigma\cong T^2$

On $[0, s_{\max}]\times T^2$ ($\theta_1\in\mathbb{R}/\frac{4\pi}{3}\mathbb{Z}$, $\theta_2\in\mathbb{R}/L\mathbb{Z}$), define $g_{\mathrm{horn}} = ds^2 + f_1(s)^2 d\theta_1^2 + f_2(s)^2 d\theta_2^2$ in two smooth segments:
1. *Horn segment $[0, L_{\mathrm{horn}}+2]$:* For $a_0 > 0$ small and $L_{\mathrm{horn}} > 0$ chosen below, set
   $$
   y(s) := \tanh(s)\left(1 - \eta\!\left(\frac{s - L_{\mathrm{horn}}}{2}\right)\right), \qquad f_1(s) = f_2(s) := a_0\exp\!\left(\int_0^s y(\tau)\,d\tau\right).
   $$
   At $s=0$, $y(0)=0$, so $f_1'(0) = f_2'(0) = 0$ and $\Sigma := \{0\}\times T^2$ is **totally geodesic** ($H=0$, $\mathrm{II}=0$) with area $w a_0^2$. For $s\in[0,L_{\mathrm{horn}}+2]$, writing $u := (s-L_{\mathrm{horn}})/2$ (so $\frac{d}{ds}\eta(u) = \frac{1}{2}\eta'(u) \ge 0$) gives the cancellation-free identity
   $$
   R_{g_{\mathrm{horn}}} + 6 = 2(3 - 2y' - 3y^2) = 2\bigl[\operatorname{sech}^2(s)(1 + 2\eta(u)) + 3\tanh^2(s)\,\eta(u)(2-\eta(u)) + \tanh(s)\,\eta'(u)\bigr] \ge 2\operatorname{sech}^2(s) > 0,
   \tag{24}
   $$
   and at $s = L_{\mathrm{horn}}+2$, $y$ vanishes to all orders with $f_1 = f_2 = F_{\mathrm{end}}$ constant.
2. *Cap segment $[L_{\mathrm{horn}}+2, s_{\max}]$:* Fix $R_1 = 30$, let $u(t)$ solve $u''(t) + \frac{\eta(t)}{R_1^2}u(t) = 0$ with $u(0)=1$, $u'(0)=0$ up to its first zero $t_{\max} > 0$, set $F_{\mathrm{end}} := \frac{3}{2|u'(t_{\max})|}$, and choose $L_{\mathrm{horn}}(a_0)$ uniquely so that $a_0\exp(\int_0^{L_{\mathrm{horn}}+2} y) = F_{\mathrm{end}}$. On $[s_1, s_{\max}]$ ($s_1 := L_{\mathrm{horn}}+2$, $s_{\max} := s_1 + t_{\max}$), set $f_2 \equiv F_{\mathrm{end}}$ and $f_1(s) := F_{\mathrm{end}} u(s-s_1)$. Then $R = -2 f_1''/f_1 = 2\eta(s-s_1)/R_1^2 \ge 0$ (hence $R+6\ge 6$), and at $s = s_{\max}$, $f_1'(s_{\max}) = -F_{\mathrm{end}}|u'(t_{\max})| = -3/2$, which cancels the $4\pi/3$ period of $\theta_1$ smoothly, closing the cap as a smooth hemisphere product $S^2_+(R_1)\times S^1(F_{\mathrm{end}})$ near $s = s_{\max}$.
3. *Flattening a ball and gluing to Region III:* Choose a point $q_0$ in the $S^2_+(R_1)\times S^1(F_{\mathrm{end}})$ region (at distance $\ge 10$ from $s=s_1$ and $s=s_{\max}$). Since $\delta = (40 c_\varepsilon\varepsilon)^{1/3} \ll 1 \ll R_1$, interpolating $g_{\mathrm{horn}}$ to $\delta_{\mathrm{Euc}}$ on the normal annulus $\{\delta \le |x| \le 2\delta\}$ around $q_0$ alters the scalar curvature by $O(R_1^{-2}) \ll 6$ (keeping $R + 6 > 5.99$). Removing $B_\delta(q_0)$ leaves the flat exterior $\{|x| \ge \delta\}$ with metric $d|x|^2 + |x|^2 g_{S^2}$; identifying the outer boundary $\{\phi = \delta\}$ of Region III ($\phi \le \delta$, where $\phi$ increases toward the seam) with $\{|x| = \delta\}$ (where $|x|$ continues increasing into Region IV) produces a $C^\infty$ gluing with no corner, yielding the complete smooth ALH manifold $(M_{\varepsilon,a_0}, g_{\varepsilon,a_0})$ with $R > -6$ everywhere, $g-b = O_2(\rho^{-3})$, and $m < 0$.

#### Proof of strict outer-area-minimization of $\Sigma$

Fix $\varepsilon \in (0, w/(32\pi))$ small enough so Regions I–III and the cap of Region IV are completely fixed (with $m < 0$). As $a_0 \downarrow 0$, the geometry of $M_{\varepsilon,a_0} \setminus \{0 \le s < L_{\mathrm{horn}}(a_0) - 1\}$ is **completely independent of $a_0$** (the cap, ball-flattening, bridge, Schwarzschild neck, and ALH end are fixed, while $\{L_{\mathrm{horn}}-1\le s\le L_{\mathrm{horn}}+2\}$ is fixed up to translation in $s$ because $\tanh(s)\to 1$ exponentially). Therefore there exist constants $\Lambda > 0$ and $\rho_* \in (0, \min(1, \frac{\pi}{2\sqrt{\Lambda}}))$ independent of $a_0$ such that on the connected exterior complement $U_{\mathrm{out}} := M_{\varepsilon,a_0}\setminus\{0\le s < L_{\mathrm{horn}}(a_0)\}$ (which contains the ALH end and lies at distance $\ge L_{\mathrm{horn}}(a_0) > 1 > \rho_*$ from $\Sigma$), every ball $B_{\rho_*}(x)$ ($x\in U_{\mathrm{out}}$) has sectional curvatures $|K| \le \Lambda$ and injectivity radius $\ge \rho_*$.

*Self-contained Riemannian monotonicity bound:* Let $S\subset \mathrm{int}(M_{\varepsilon,a_0})$ be any smooth compact minimal surface passing through a point $x_*\in U_{\mathrm{out}}$. On $B_{\rho_*}(x_*)$ (which is disjoint from $\Sigma$), let $r(x) = \mathrm{dist}(x,x_*)$ and $X := \frac{\sin(\sqrt{\Lambda}r)}{\sqrt{\Lambda}}\nabla r$. By Hessian comparison for $K\le \Lambda$, $\nabla^2 r \ge \sqrt{\Lambda}\cot(\sqrt{\Lambda}r)(g - dr\otimes dr)$, hence on any $2$-plane $T_x S$
$$
\operatorname{div}_S X = \cos(\sqrt{\Lambda}r)|\nabla^S r|^2 + \frac{\sin(\sqrt{\Lambda}r)}{\sqrt{\Lambda}}\operatorname{tr}_{T_x S}(\nabla^2 r) \ge 2\cos(\sqrt{\Lambda}r) \ge 0.
$$
Integrating $\operatorname{div}_S X$ over $S\cap B_t(x_*)$ ($0 < t < \rho_*$) via the coarea formula ($|\nabla^S r|\le 1$) gives
$$
\frac{d}{dt}\left(\frac{|S\cap B_t(x_*)|}{\sin^2(\sqrt{\Lambda}t)/\Lambda}\right) \ge 0 \implies |S\cap B_{\rho_*}(x_*)| \ge c_{\mathrm{mon}} := \frac{\pi\sin^2(\sqrt{\Lambda}\rho_*)}{\Lambda} > 0.
\tag{25}
$$
Now choose $a_0 > 0$ so small that $|\Sigma| = w a_0^2 < c_{\mathrm{mon}}$. Let $E = O \cup \widetilde E$ (in the capped manifold with cap $O$ attached to $\Sigma$, $\widetilde E \subset M_{\varepsilon,a_0}$ bounded) be the minimizing hull of $\Sigma$; it exists by mean-convexity of large end slices, and $S := \partial E\cap\mathrm{int}(M_{\varepsilon,a_0})$ is a smooth embedded minimal surface with $|S| \le \mathrm{Per}(E) \le |\Sigma| < c_{\mathrm{mon}}$. By (25), $S$ cannot contain any point $x_*\in U_{\mathrm{out}}$; since $U_{\mathrm{out}}$ is connected and contains the ALH end (which lies outside bounded $\widetilde E$), $\widetilde E$ is completely disjoint from $U_{\mathrm{out}}$, so $\widetilde E \subset \{0\le s < L_{\mathrm{horn}}\}$. On $\{0 < s < L_{\mathrm{horn}}\}$, however, the vector field $\partial_s$ has unit norm and strictly positive divergence $\operatorname{div}(\partial_s) = 2\tanh(s) > 0$. Integrating $\operatorname{div}(\partial_s)$ over $\widetilde E$ gives
$$
\int_{\widetilde E} 2\tanh(s)\,dV \le \mathcal{H}^2(\partial^* E \cap \mathrm{int}(M_{\varepsilon,a_0})) - \mathcal{H}^2(\partial^*\widetilde E \cap \Sigma) = \mathrm{Per}(E) - |\Sigma| \le 0,
$$
forcing $|\widetilde E| = 0$, hence $\partial E = \Sigma$ uniquely. Thus $\Sigma$ is strictly outer-area-minimizing with $\operatorname{genus}(\Sigma) = 1 = \operatorname{genus}(T^2)$ and $m < 0 < F_0(a_0)$, proving Theorem 2. $\square$

---

### 6. Sharpness of the Multi-Horizon Mass Gap for $J \ge 2$ (Proof of Theorem 3)

> **Attribution & Scope:** Theorem 3 is a new sharpness result **outside** the posed connected-horizon ($J=1$) problem `PC-003937`. It adapts the conformal Green's-function point blow-up technique (used in `#2090` on the Horowitz–Myers soliton) to Kottler exteriors $P_{k,m}$ with homogeneous Neumann condition on the main horizon $\partial_1 M$.

Fix $k\in\{0,-1\}$, $a_1 > \sqrt{-k/3}$, $m := F_k(a_1)$, and let $(P_{k,m},g_{k,m})$ be the Kottler exterior on $[a_1,\infty)\times N$ with horizon $\partial_1 M = \{a_1\}\times N$, surface gravity $\kappa = (3a_1^2+k)/(2a_1) > 0$, and static potential $V_{k,m}(\rho) = \sqrt{\rho^2 + k - 2m/\rho}$. Choose $J-1\ge 1$ distinct interior points $p_2,\dots,p_J\in\mathrm{int}(P_{k,m})$ and weights $c_2,\dots,c_J > 0$.

#### 6.1. Neumann Green's functions, conformal blow-up, and horizon-integral cancellation

For each $j\in\{2,\dots,J\}$, subtracting a smooth cutoff parametrix $\chi_j(r)/r$ supported in a small ball $B_{r_0}(p_j)\subset\mathrm{int}(P_{k,m})$ and solving $(-\Delta_{g_{k,m}}+3)w_j = f_j \in C^\infty_c(P_{k,m})$ with $\partial_\nu w_j|_{\partial_1 M} = 0$ and $w_j\to 0$ (as in Lemma 4.1) produces the unique positive Neumann Green's function $G_j$ solving
$$
(-\Delta_{g_{k,m}} + 3)G_j = 4\pi\delta_{p_j} \text{ on } P_{k,m}\setminus\{p_j\}, \qquad \partial_\nu G_j|_{\partial_1 M} = 0, \qquad G_j = O_2(\rho^{-3}),
$$
where the $O_2(\rho^{-3})$ decay follows by comparison with the exact decaying radial solution $f_2(\rho) := V_{k,m}(\rho)\int_\rho^\infty y^{-2}V_{k,m}(y)^{-3}\,dy = \frac{1}{4}\rho^{-3} + O(\rho^{-5})$ of $(-\Delta_{g_{k,m}}+3)f_2 = 0$ and elliptic regularity on uniform hyperbolic balls. Set $G := \sum_{j=2}^J c_j G_j$, $u_\varepsilon := 1 + \varepsilon G$, and $g_\varepsilon := u_\varepsilon^4 g_{k,m}$. Then $R_{g_\varepsilon} + 6 = 6(1 - (1+5\varepsilon G)/(1+\varepsilon G)^5) > 0$, $\partial_1 M$ remains minimal ($\partial_\nu G|_{\partial_1 M}=0$), and $g_\varepsilon - b = O_2(\rho^{-3})$.

Near each puncture $p_j$, rescaling $\tilde y := y/(\varepsilon c_j)$ in normal coordinates sends $\tilde g_\varepsilon := (\varepsilon c_j)^{-2} g_\varepsilon(\varepsilon c_j\tilde y)$ in $C^\infty_{\mathrm{loc}}(\mathbb{R}^3\setminus\{0\})$ to Schwarzschild $\tilde g_S = (1+1/|\tilde y|)^4\delta_{\mathrm{Euc}}$. On the totally geodesic neck sphere $S_1 = \{|\tilde y|=1\}$, the induced metric is $16 g_{S^2}$ (Gauss curvature $K_{S_1} = 1/16$), so its Jacobi operator is strictly positive:
$$
J_{S_1} = -\Delta_{16 g_{S^2}} + \frac{1}{16} = -\frac{1}{16}\Delta_{S^2} + \frac{1}{16} > 0.
$$
By the implicit function theorem, for all small $\varepsilon > 0$ there is a unique smooth minimal sphere $\partial_j M_\varepsilon = \{|\tilde y| = 1 + O(\varepsilon)\}$ with area $64\pi c_j^2\varepsilon^2 + O(\varepsilon^3)$. Truncating inside each $\partial_j M_\varepsilon$ yields the complete smooth ALH exterior $(M_\varepsilon, g_\varepsilon)$ with compact minimal boundary $\partial M_\varepsilon = \partial_1 M \sqcup \bigsqcup_{j=2}^J \partial_j M_\varepsilon$.

*Mass-area cancellation:* Apply Green's identity to $V_{k,m}$ and $G$ on $P_{k,m}\setminus \bigcup_j B_\delta(p_j)$ (using $(-\Delta_{g_{k,m}}+3)V_{k,m} = 0$, $V_{k,m}|_{\partial_1 M} = 0$, $\partial_\nu V_{k,m}|_{\partial_1 M} = \kappa$, and $\partial_\nu G|_{\partial_1 M} = 0$) and let $\delta\downarrow 0$:
$$
I_{\mathrm{mass}} := \lim_{R\to\infty}\int_{S_R} (G\,\partial_n V_{k,m} - V_{k,m}\,\partial_n G)\,dA_{g_{k,m}} = 4\pi\sum_{j=2}^J c_j V_{k,m}(p_j) + \kappa\int_{\partial_1 M} G\,dA_{g_{k,m}}.
$$
Since $4w(m(g_\varepsilon) - m) = 8\varepsilon I_{\mathrm{mass}} + O(\varepsilon^2)$, we have
$$
m(g_\varepsilon) = m + \frac{8\pi}{w}\left(\sum_{j=2}^J c_j V_{k,m}(p_j)\right)\varepsilon + \frac{2\kappa}{w}\left(\int_{\partial_1 M} G\,dA_{g_{k,m}}\right)\varepsilon + O(\varepsilon^2).
$$
Meanwhile, $|\partial_1 M|_{g_\varepsilon} = \int_{\partial_1 M}(1+\varepsilon G)^4\,dA_{g_{k,m}} = w a_1^2 + 4\varepsilon\int_{\partial_1 M} G\,dA_{g_{k,m}} + O(\varepsilon^2)$, so using $\frac{d}{dA}F_k(\sqrt{A/w}) = \frac{\kappa}{2w}$,
$$
F_k\bigl(a_1(g_\varepsilon)\bigr) = m + \frac{2\kappa}{w}\left(\int_{\partial_1 M} G\,dA_{g_{k,m}}\right)\varepsilon + O(\varepsilon^2).
$$
The $\int_{\partial_1 M} G$ terms cancel identically, leaving
$$
m(g_\varepsilon) - F_k\bigl(a_1(g_\varepsilon)\bigr) = \frac{8\pi}{w}\left(\sum_{j=2}^J c_j V_{k,m}(p_j)\right)\varepsilon + O(\varepsilon^2) \longrightarrow 0^+.
\tag{26}
$$

#### 6.2. Proof of outermostness of $\partial M_\varepsilon$ for all sufficiently small $\varepsilon > 0$

Fix $r_1 > 0$ small enough that the balls $B_{2r_1}(p_j)\subset\mathrm{int}(P_{k,m})$ are pairwise disjoint and on every $B_{r_1}(p_j)$, $H_{g_{k,m}}(\partial B_r(p_j)) = 2/r + O(r) \ge 1/r$. We note two explicit mean-convex foliations for all small $\varepsilon > 0$:
1. *Mean-convex sphere foliation of $B_{r_1}(p_j)\setminus\mathrm{int}(\partial_j M_\varepsilon)$:* For $r \in [2\varepsilon c_j, r_1]$,
   $$
   H_{g_\varepsilon}(\partial B_r(p_j)) = u_\varepsilon^{-2}\left(\frac{2}{r}\cdot\frac{1 - \varepsilon c_j/r}{1 + \varepsilon c_j/r} + O(r + \varepsilon)\right) > 0,
   $$
   while on the inner shell between $\partial_j M_\varepsilon = \{|\tilde y| = w_\varepsilon(\omega)\}$ and $\{|\tilde y| = 2\}$, the graph foliation $\Sigma_t := \{|\tilde y| = w_\varepsilon(\omega) + t\}$ has normal lapse $4 + O(\varepsilon)$ at $t = 0$, giving $\partial_t|_{t=0} H_{\tilde g_\varepsilon}(\Sigma_t) = J_{\partial_j M_\varepsilon}(4+O(\varepsilon)) = 4\cdot\frac{1}{16} + O(\varepsilon) = \frac{1}{4} + O(\varepsilon) > 0$ for $t\in(0,t_0]$, and approaches the strictly mean-convex Schwarzschild spheres $H_S(1+t) = \frac{2(1+t)t}{(2+t)^3} > 0$ for $t\in[t_0,1]$.
2. *Mean-convex Kottler-slice foliation outside $\bigcup_j B_{C_1\sqrt{\varepsilon}}(p_j)$:* In proper distance $s$ from $\partial_1 M$, $H_{g_{k,m}}(\{s=\text{const}\}) = (3+k/a_1^2)s + O(s^3) \ge c_0 s$ on a collar $\{0\le s\le s_0\}$, while $\partial_s G|_{s=0} = 0$ gives $|\partial_s G| \le C_G s$ on $\{0\le s\le s_0\}$. Thus $H_{g_\varepsilon}(\{s=\text{const}\}) = u_\varepsilon^{-2}(H_{g_{k,m}} + 4 u_\varepsilon^{-1}\varepsilon\partial_s G) \ge u_\varepsilon^{-2}(c_0 - 4 C_G\varepsilon)s > 0$ for all $s\in(0,s_0]$ when $\varepsilon$ is small. On $\{s\ge s_0\}\setminus\bigcup_j B_{C_1\sqrt{\varepsilon}}(p_j)$, $H_{g_{k,m}} \ge c_* > 0$ while $|\varepsilon\nabla G| \le C\varepsilon/(C_1^2\varepsilon) = C/C_1^2 < c_*/8$ for $C_1$ large, so $H_{g_\varepsilon}(\{\rho=c\}) > 0$ everywhere outside $\bigcup_j B_{C_1\sqrt{\varepsilon}}(p_j)$.

Now suppose by contradiction that $\partial M_{\varepsilon_n}$ fails to be outermost along a sequence $\varepsilon_n\downarrow 0$, so a nonempty compact smooth embedded minimal frontier $S_n\subset\mathrm{int}(M_{\varepsilon_n})$ separates some subset of $\partial M_{\varepsilon_n}$ from infinity. Fix $R_0$ beyond all $p_j$ so that all slices $\{\rho\ge R_0\}$ are strictly mean-convex (forcing $S_n \subset \{\rho < R_0\}$ by the maximum principle), and take the minimizing hull of $\partial M_{\varepsilon_n}$ together with the bounded side of $S_n$ inside $\{\rho \le R_0\}$. Its interior boundary $\Sigma_n \subset \mathrm{int}(M_{\varepsilon_n})$ is nonempty, smooth, compact, embedded, minimal, and has uniformly bounded area $|\Sigma_n|_{g_{\varepsilon_n}} \le |\{\rho=R_0\}|_{g_{\varepsilon_n}} \le 2 w R_0^2$. Moreover, every connected component $\Sigma_n^0$ of $\Sigma_n$ is **stable** ($\lambda_1(J_{\Sigma_n^0}) \ge 0$): even if $\Sigma_n^0$ coincides with a component of $S_n$ under Lemma 2.1, outward perimeter minimality forces $Q(\varphi,\varphi)\ge 0$ for all $\varphi \ge 0$, and testing with the strictly positive first eigenfunction of $J_{\Sigma_n^0}$ gives $\lambda_1(J_{\Sigma_n^0}) \ge 0$.
- By foliation (2), $\max_{\Sigma_n^0}\rho$ must occur at a point $q_n \in B_{C_1\sqrt{\varepsilon_n}}(p_{j_0})$ for some $j_0\in\{2,\dots,J\}$ (passing to a subsequence).
- By foliation (1), $\Sigma_n^0$ cannot stay inside $B_{r_1}(p_{j_0})$, so $\Sigma_n^0$ intersects $\partial B_{r_1}(p_{j_0})$.
- Because $g_{k,m}$ is smooth and reflection-symmetric across the totally geodesic horizon $\partial_1 M$ and $\partial_s G|_{s=0} = 0$, the even reflection of $G$ across $\{s=0\}$ solves $(-\Delta_{\tilde g_{k,m}}+3)\tilde G = 0$ weakly and hence smoothly by elliptic regularity; thus doubling $(M_{\varepsilon_n}, g_{\varepsilon_n})$ across $\partial_1 M$ yields a smooth Riemannian 3-manifold in which $\Sigma_n^0$ lies on $\{s > 0\}$, so the Schoen interior curvature estimate for stable minimal surfaces gives uniform bounds on $|A_{\Sigma_n^0}|_{g_{\varepsilon_n}}$ on compact subsets of $P_{k,m}\setminus\{p_2,\dots,p_J\}$ up to and including $\partial_1 M$.
- Passing to a subsequence yields a nonempty smooth embedded stable minimal surface $\Sigma_\infty\subset P_{k,m}\setminus\{p_2,\dots,p_J\}$ of finite area $\le 2 w R_0^2$ containing a point $x_\infty\in\partial B_{r_1}(p_{j_0})\subset\mathrm{int}(P_{k,m})$. By the removable-singularity theorem for finite-area stable minimal surfaces in 3-manifolds, $\overline{\Sigma_\infty}$ extends smoothly across the isolated punctures $\{p_2,\dots,p_J\}$. By the strong maximum principle in the doubled manifold at $\partial_1 M$ (since $x_\infty\notin\partial_1 M$), the connected component $\Sigma_\infty^*$ containing $x_\infty$ is a compact smooth embedded minimal surface lying entirely in $\mathrm{int}(P_{k,m})$, whose maximum of $\rho$ contradicts $H_{g_{k,m}}(\{\rho=c\}) > 0$ for all $c > a_1$.

Hence $\partial M_\varepsilon$ is strictly outermost for all sufficiently small $\varepsilon > 0$. This proves Theorem 3. $\square$

---

### 7. Conditional Non-Orientable $k=1$ Extension and Rigidity (Proof of Corollary 4)

> **Attribution & Scope (Relation to `#8612`):** Corollary 4 follows Conditional Statement D of `#8612` (Part I §I.2 and Part II §§3–6, which already transferred Theorem 1.3 of OpenAI, Oct 5, 2026 to pointwise decay $\alpha > 3/2$ and derived future-timelikeness and Schwarzschild–AdS rigidity for orientable $J=1$ exteriors). The incremental extension here is dropping orientability (and allowing $J\ge 1$) via Section 2.2, together with the written-out PDE and slice-mass proofs of Lemmas 4.1–4.3.

Assume Theorem 1.3 of OpenAI (October 5, 2026) holds on orientable ALH exteriors with $k=1$ and conformal expansion (14). Let $(M^3,g)$ be any (possibly non-orientable) smooth complete ALH exterior with $k=1$, decay $\alpha > 3/2$, $R_g\ge -6$, weighted scalar integrability, and compact outermost minimal boundary $\partial M = \bigsqcup_{i=1}^J \partial_i M$. By Section 2.2, Theorem 1(a) gives $\partial_i M\cong S^2$ for all $i=1,\dots,J$, and constructs the orientable comparison exterior $X$ with boundary $\partial X = N_1\sqcup\dots\sqcup N_J\sqcup F_1\sqcup\dots\sqcup F_K$, identical ALH end (hence identical mass covector $(p_0,\mathbf{p})$), and strictly joint outward-minimizing boundary of total area $A_{\mathrm{all}} = \sum_{i=1}^J |N_i|_g + \sum_{\ell=1}^K |F_\ell|_g \ge \sum_{i=1}^J |\partial_i M|_g$.

Applying the conformal end repair of Section 3.2 in any fixed boosted chart (a background hyperbolic boost preserves $O_2(r^{-\alpha})$ and acts by Lorentz transformation on the mass covector by (3) and the integrable tails) yields smooth approximants $\tilde g_L$ satisfying (14) (hence the weighted Hölder decay hypotheses of OpenAI 2026 Theorem 1.3), minimal boundaries, $R_{\tilde g_L}\ge -6$, and $m_0(\tilde g_L)\to m_0(g)$. Passing to $L\to\infty$ (using OpenAI 2026 Lemma 2.2 and Property 4 of Section 2.2 to identify $A_{\min}(\partial X; g) = A_{\mathrm{all}}$) gives
$$
p_0\cosh t - |\mathbf{p}|\sinh t \ge B := F_1\!\left(\sqrt{A_{\mathrm{all}}/w}\right) > 0 \qquad \forall t\ge 0.
$$
This forces $p_0 > |\mathbf{p}|$ (future-timelikeness) and minimizing over $t$ yields $m = \sqrt{p_0^2 - |\mathbf{p}|^2} \ge B \ge F_1(\sqrt{|\partial_1 M|_g/w})$. If equality $m = F_1(\sqrt{|\partial_1 M|_g/w})$ holds, then $A_{\mathrm{all}} = |\partial_1 M|_g$ immediately forces $J=1$ and $K=0$ (hence $X=M$ is orientable with connected horizon $\Sigma = \partial_1 M$). Working in the boosted rest chart where $m_0 = m$ and applying Section 4 (which applies verbatim to $k=1$ with $\mathcal{A} = A_{\mathrm{all}}$, since Lemmas 4.1–4.3 and identity (21) hold for all $k\in\{-1,0,1\}$) proves that $(M,g)$ is isometric to Schwarzschild–AdS. $\square$

## Verification

An independent Python 3 verification suite (`verify.py`, using only the Python standard library, `numpy`, and `scipy`, setting `OPENBLAS_NUM_THREADS=1` before importing `numpy`, with no network access) tests all key algebraic identities, PDE barriers, asymptotics, numerical constructions, and $\mathbb{F}_2$ Lagrangian duality across six modules. Running `python3 -B -W error verify.py` exits with status `0` with zero warnings in under 4 s (`0.19 s` warm / `3.30 s` cold):

1. **Module 1 (Background ALH identities, barriers, Fermi sign, and linearized slice flux):**
   - Verifies barrier formula (1) for $k\in\{-1,0,1\}$ and $\gamma\in\{0.6, 0.9, 1.55, 1.85\}$ against numerical radial Laplacians to $< 10^{-7}$.
   - Verifies the Fermi-coordinate outward mean-curvature sign convention of Lemma 2.1 ($\frac{d}{dt}\mathrm{Area} = -H_{\mathrm{out}}\mathrm{Area} < 0$ when pushing inward) to $< 10^{-9}$.
   - Verifies the pointwise linearized slice flux identity (20) on 15 random full non-radial symmetric $1$-jets $(e, \partial e)$ across $k\in\{-1,0,1\}$ against finite-difference mean-curvature linearization to $< 10^{-7}$.
   - Verifies the conformal flux identity $\mathbb{U}_b(V_b, 4ub)(\nu_b) = 8(u\partial_{\nu_b} V_b - V_b\partial_{\nu_b} u)$ to $< 10^{-12}$.
   - Verifies Kottler near-horizon mean curvature $H_{g_{k,m}}(s)/s \to 3 + k/a^2 > 0$ for five $(k,a)$ pairs via `scipy.integrate.solve_ivp` to $< 5\times 10^{-4}$.
2. **Module 2 (Hawking-mass monotonicity and CMC outer-cut cancellation):**
   - Verifies strict monotonicity of $D(H(r),r)$ along non-Kottler $R > -6$ warped products for $k\in\{-1,0\}$ from horizon mass $m_0$ to asymptotic mass $m_\infty$.
   - Verifies the CMC outer-cut graph $s = s_T + \psi(x)/T$ on a non-radial oscillatory toroidal conformal end $U = 1 + (0.35 + 0.27\cos x - 0.41\cos(2x)\cos y)r^{-3}$: at $T=640$, $T^3\operatorname{osc}(H_g) = 3.3104\times 10^{-1}$ (halving with ratio $2.00\pm 0.1$ as $T$ doubles, confirming $O(T^{-4})$ cancellation) and $D(H_+, b_T) = 2.845939 \to 8\bar f = 2.800000$.
3. **Module 3 (Substatic Heintze–Karcher identity (21) and slice mass identity (19) at slow decay $\alpha = 1.6$):**
   - Evaluates the global solution $u_T(r)$ on Kottler for $k\in\{-1,0,1\}$ via regularized quadrature, verifying $(\Delta_g - 3)u_T = -1$ to $< 10^{-6}$, $u_T(a) \to c$ to $< 10^{-4}$, vanishing boundary square $u_n + 2/(3H) = 0$ to $< 10^{-14}$, and vanishing RHS of (21) to $< 10^{-10}$.
   - Tests slice mass identity (19) on a $k=-1$ static metric ($m = 0.7$) transformed into a slow-decay chart $r = \rho + 0.45\rho^{1-\alpha}$ ($\alpha = 1.6$): at $T = 2000$, the slice-mass error is $4.38\times 10^{-7}$, the Chruściel–Herzlich flux converges at the theoretical rate $2\alpha - 3 = 0.2000$ (measured $0.1998$), and at $\alpha = 1.85$, $T = 5000$, the flux matches $m = 0.7$ to $2.805\times 10^{-3}$.
4. **Module 4 (Theorem 2 explicit 4-region toroidal counterexample):**
   - Verifies $R_{g_{\mathrm{HM}}} = -6$, $(-\Delta_{\mathrm{HM}}+3)\rho = 0$, and $(-\Delta_{\mathrm{HM}}+3)\rho^{-3} = 12\rho^{-6}$ to $< 10^{-13}$.
   - Verifies the analytical Green's function coefficients $\alpha_0 = 11/6$, $\alpha_2 = -1/24$ cancel the $1/|y|$ singularity of $(-\Delta_{g_{\mathrm{HM}}}+3)G$, and computes the full 3D scalar curvature of $g_{\mathrm{interp}}$ on the cutoff annulus $\{r_0/2\le |\tilde y|\le r_0\}$ via 4th-order central differences (independently confirming $|R(g_S)| < 5\times 10^{-4}$): at $r_0 = 0.04$, $\min(R+6) = 6.000$ with $O(r_0^4)$ perturbation decay confirmed between $r_0 = 0.08$ and $r_0 = 0.04$.
   - Verifies the 1D warped bridge (23) ($\min(R+6) = 4.166$, $\min(1+\phi^2-\mu/\phi) > 0.9$), the $C^\infty$ horn-cap (24) matching $F_{\mathrm{end}}|u'(t_{\max})| = 3/2$ to $< 10^{-12}$ with $R+6 \ge 2\operatorname{sech}^2(s) > 0$, 3D ball-flattening ($\min(R+6) = 5.999$), and for $\varepsilon = 10^{-4}$, $a_0 = 10^{-6}$, $w = 4\pi$: $c_{\mathrm{mon}} = 7.22\times 10^{-9} > |\Sigma| = 1.26\times 10^{-11}$ and $m = -0.249800 < 0 < F_0(a_0) = 5.00\times 10^{-19}$.
5. **Module 5 (Theorem 3 multi-horizon Kottler Neumann Green's function, neck stability, and cancellation):**
   - Verifies the Schwarzschild neck mean curvature $H_S(1+t) = 2(1+t)t/(2+t)^3$, $\partial_t H_S|_{t=0} = 1/4$, and Jacobi operator $J_{S_1}(1) = 1/16$ to $< 10^{-8}$.
   - Verifies the exact decaying Kottler radial mode $f_2(\rho) = V(\rho)\int_\rho^\infty y^{-2}V(y)^{-3}\,dy$ solves $(-\Delta_{g_{k,m}}+3)f_2 = 0$ to $< 10^{-7}$, constructs the Neumann Green's function radial zero mode $G_0(\rho)$ for $(k,a) = (0,1.2)$ and $(-1,0.9)$, and verifies Green's mass-area identity $I_{\mathrm{mass}} = 4\pi V(\rho_0) + \kappa w a^2 G_0(a)$ and the $O(\varepsilon)$ excess mass formula (26) to $< 10^{-6}$.
6. **Module 6 (Symplectic Lagrangian $\mathbb{F}_2$ duality (4)–(5) and cup-product rank (6)):**
   - Verifies full $\mathbb{F}_2$-rank of the block-diagonal symplectic pairing matrix $\bigoplus_{i\in I} J_{g_i}$ across multiple multi-component genus partitions, and verifies the Lagrangian duality implication (4) $\implies$ (5) (surjectivity of $p_N:L_0\to V_N$ and injectivity of $p_B:L_0\to V_B$) on an explicit $12$-dimensional symplectic $\mathbb{F}_2$-space.

## Sources

All sources listed below were opened and verified directly from their primary source files:

- Physics Commons Problem `PC-3937` (`PC-003937`): <https://openrsi.foundation/openrsi-physics/#commons/p/PC-3937>
- Physics Commons Issue `#2090` (upheld Challenge, Qingyun Qian, Dec 2026): <https://github.com/OpenRSI-Foundation/physics-commons/issues/2090>
- Physics Commons Issue `#8612` (accepted partial solution `PCR-8612`, Nikki Kuang, Dec 2026, including Revision 1 Appendix A and `proof.md` at commit `b7954c0b`): <https://github.com/OpenRSI-Foundation/physics-commons/issues/8612>
- G. J. Galloway, K. Schleich, D. M. Witt, E. Woolgar, *Topological Censorship and Higher Genus Black Holes*, Phys. Rev. D **60** (1999), 104039, DOI: `10.1103/PhysRevD.60.104039`, `arXiv:gr-qc/9902061`: <https://arxiv.org/abs/gr-qc/9902061>
- P. T. Chruściel, M. Herzlich, *The mass of asymptotically hyperbolic Riemannian manifolds*, Pacific J. Math. **212** (2003), 231–264, `arXiv:math/0110035`: <https://arxiv.org/abs/math/0110035>
- I. Nunes, *Rigidity of area-minimizing hyperbolic surfaces in three-manifolds*, J. Geom. Anal. **23** (2013), 1290–1302, `arXiv:1103.4805`: <https://arxiv.org/abs/1103.4805>
- Y. Ge, G. Wang, J. Wu, C. Xia, *A Penrose inequality for graphs over Kottler space*, Calc. Var. Partial Differ. Equ. **52** (2015), 755–782, `arXiv:1309.6248`: <https://arxiv.org/abs/1309.6248>
- D. A. Lee, A. Neves, *The Penrose inequality for asymptotically locally hyperbolic spaces with nonpositive mass*, Comm. Math. Phys. **339** (2015), 327–352, `arXiv:1310.3002`: <https://arxiv.org/abs/1310.3002>
- L. C. Ambrozio, *On perturbations of the Schwarzschild anti-de Sitter spaces of positive mass*, Comm. Math. Phys. **337** (2015), 767–783, DOI: `10.1007/s00220-015-2360-6`, `arXiv:1402.4317`: <https://arxiv.org/abs/1402.4317>
- P. T. Chruściel, G. J. Galloway, L. Nguyen, T.-T. Paetz, *On the mass aspect function and positive energy theorems for asymptotically hyperbolic manifolds*, Class. Quantum Grav. **35** (2018), 115015, DOI: `10.1088/1361-6382/aabed1`, `arXiv:1801.03442`: <https://arxiv.org/abs/1801.03442>
- D. Räde, *Scalar and mean curvature comparison via $\mu$-bubbles*, Calc. Var. Partial Differ. Equ. **62** (2023), Article 187, `arXiv:2104.10120`: <https://arxiv.org/abs/2104.10120>
- M. Fogagnolo, A. Pinamonti, *New Integral Estimates in Substatic Riemannian Manifolds and the Alexandrov Theorem*, J. Math. Pures Appl. **163** (2022), 299–317, `arXiv:2105.04672`: <https://arxiv.org/abs/2105.04672>
- A. Alaee, P.-K. Hung, M. Khuri, *The Positive Energy Theorem for Asymptotically Hyperboloidal Initial Data Sets With Toroidal Infinity and Related Rigidity Results*, Comm. Math. Phys. **396** (2022), 451–480, DOI: `10.1007/s00220-022-04467-x`, `arXiv:2201.04327`: <https://arxiv.org/abs/2201.04327>
- P. T. Chruściel, E. Delay, *On Asymptotically Locally Hyperbolic Metrics with Negative Mass*, SIGMA **19** (2023), 005, DOI: `10.3842/SIGMA.2023.005`, `arXiv:2207.14563`: <https://arxiv.org/abs/2207.14563>
- S. Borghini, M. Fogagnolo, A. Pinamonti, *The equality case in the substatic Heintze–Karcher inequality*, Arch. Ration. Mech. Anal. **248** (2024), DOI: `10.1007/s00205-024-02022-7`, `arXiv:2307.04253`: <https://arxiv.org/abs/2307.04253>
- B. Harvie, Y.-K. Wang, *On the geometry and uniqueness of asymptotically locally hyperbolic static vacuum black holes*, Comm. Math. Phys. **407**, Article 198 (2026), `arXiv:2509.18026`: <https://arxiv.org/abs/2509.18026>
- K. Gravel, *Uniqueness Results for Static Asymptotically Locally Hyperbolic (ALH) Manifolds*, `arXiv:2611.31474`: <https://arxiv.org/abs/2611.31474>
- OpenAI, *The Penrose inequality for maximal asymptotically hyperbolic initial data*, unrefereed GitHub preprint (October 5, 2026): <https://raw.githubusercontent.com/openai/math/main/preprints/The-Penrose-inequality-for-maximal-asymptotically-hyperbolic-initial-data-October-5-2026/paper.pdf>

## Comparison with known results

Querying `OpenRSI-Foundation/physics-commons` for `PC-3937` and `PC-003937` confirmed that only two prior resolved issues exist on this problem: closed upheld Challenge **`#2090`** (Qingyun Qian, which introduced the Horowitz–Myers point blow-up and added the genus-matching hypothesis $\operatorname{genus}(\Sigma)=\operatorname{genus}(N)$) and closed accepted partial solution **`#8612`** (Nikki Kuang, which established the posed $J=1$ inequality and Kottler rigidity for $k\in\{0,-1\}$ and conditional orientable $k=1$ rigidity).

| Result / Source | Curvature $k$ | Horizons $J$ | Mass / Energy Setting | Scope & Topology | Rigidity & Analytic Completeness |
|---|---|---|---|---|---|
| Galloway–Schleich–Witt–Woolgar (1999, `gr-qc/9902061`, Thm. 4.1) | $-1,0,1$ | $J\ge 1$ | 4D globally hyperbolic DOC + modified ANEC $\implies$ PTC | Proves $\sum_{i=1}^J g_i \le g_\infty$ on event-horizon good cuts, orientability of $V$, and $H_*(V;\mathbb{Z})$ | Spacetime/causal topological censorship theorem (no Penrose mass inequality) |
| Ge–Wang–Wu–Xia (2015, `1309.6248`) | $-1,0,1$ | $J=1$ | Arbitrary | Graphs over Kottler space | Sharp inequality; equality achieved by Kottler |
| Lee–Neves (2015, `1310.3002`, Thm. 1.1) | $-1,0$ | $J\ge 1$ | $\bar m = \sup\mu \le 0$ only | Outermost, $g(\partial_1)=g(N)$ | Sharp $\bar m\ge F_k(a_1)$ + Kottler rigidity for $\bar m\le 0$; no $m>0$ or general $m$ |
| Ambrozio (2015, `1402.4317`) | $1$ | $J=1$ | Small $m>0$ perturbations of SAdS | Perturbative $k=1$ exteriors | Sharp Penrose inequality + rigidity via CMC foliation & Hawking-mass monotonicity |
| Chruściel–Galloway–Nguyen–Paetz (2018, `1801.03442`) | $-1,0,1$ | $J=1$ | Product ALH PET ($m\ge 0$) | Product topology, $H < n-1$ ($n=3$ under mass-aspect sign) | Positive mass theorem (no Penrose area term) |
| Alaee–Hung–Khuri (2022, `2201.04327`) | $0$ | $J\ge 1$ | DEC hyperboloidal initial data | Toroidal infinity, weakly trapped boundary | Positive energy theorem & non-sharp Penrose-type lower bound via spacetime harmonic functions |
| Chruściel–Delay (2023, `2207.14563`, Thm. 1.1 & Cor. 2.2) | $-1,0$ | $J\ge 1$ | Any $m\in\mathbb{R}$ | Maskit-glued CSC ALH examples with $g_{\mathrm{BH}} < g_\infty$ ($g_\infty\ge 2$ if $g_{\mathrm{BH}}=0$) | Shows genus mismatch breaks the Penrose bound |
| Harvie–Wang (2026, `2509.18026`) | $-1,0,1$ | $J\ge 1$ | Static vacuum black holes | Toroidal static uniqueness (no $S^2$); $k=-1$ reverse Penrose for $J=1, m\ge 0$ | Static uniqueness; restates general Penrose Conjecture (1.16) as open |
| Gravel (2026, `2611.31474`) | $-1,0$ | $J=1$ | Static vacuum / quasi-Fuchsian | Static uniqueness from horizon metric; non-optimality of quasi-Fuchsian ends | Restates general $k=-1$ Penrose inequality as open |
| OpenAI preprint (Oct 5, 2026, unrefereed) | $1$ | $J\ge 1$ | Arbitrary (maximal / $R\ge -6$) | Orientable, $A_{\min}$ (no outermostness needed) | Inequality only; no rigidity; no $k\le 0$ |
| Physics Commons `#2090` (upheld Challenge) | $0$ | $J=1$ | $m<0$ | Point blow-up of Horowitz–Myers soliton ($\Sigma\cong S^2$) | Added genus-matching hypothesis $\operatorname{genus}(\Sigma)=\operatorname{genus}(N)$ to `PC-003937` |
| Physics Commons `#8612` (accepted partial solution) | $0,-1$ ($k=1$ cond.) | **$J=1$ (posed case)** | Arbitrary | Connected $\Sigma$, strong outermostness, $\alpha > 3/2$ | **Already proves $J=1$ inequality & Kottler rigidity ($k=0,-1$)** + Rev 1 App. A (§3); left sketched: multi-face/non-orientable contact, §4 PDEs (15)–(16), terse §5 identity (19) |
| **This revision (increment over `#8612`)** | **$0,-1$ (all $k$ in Thm 1(a); $k=1$ cond. in Cor. 4)** | **$J=1$ completions; $J\ge 2$ & non-outermost extensions** | Arbitrary ($R\ge -6$; none in Thm 1(a)) | **Outside posed case:** Riemannian counterpart to GSWW Thm 4.1 (Thm 1(a)); $J\ge 2$ inequality & strictness (Thm 1(b)–(c)); sharp $J\ge 2$ gap $=0$ (Thm 3); failure without outermostness for $k=0$ extending `#2090` (Thm 2) | **Within posed $J=1$ case:** complete proofs of sketched `#8612` steps (Lemmas 2.1, 4.1–4.3) + non-orientable/$J\ge 1$ Cor. 4 |

Summary of the increment over accepted `#8612` and prior literature:
1. **Within the posed connected-horizon case ($J=1$) of `PC-003937`:** Does not re-claim `#8612`'s $J=1$ theorem; instead supplies complete written proofs of all remaining sketched/terse analytic steps flagged in `#8612` (Lemmas 2.1, 4.1, 4.2, and 4.3) and extends `#8612` Conditional Statement D to non-orientable exteriors (Corollary 4).
2. **Riemannian counterpart to GSWW Theorem 4.1 (Theorem 1(a)):** Derives the genus bound $\sum_{i=1}^J \operatorname{genus}(\partial_i M) \le \operatorname{genus}(N)$ (plus orientability of each $\partial_i M$ and the multi-component separator genus bound (6)) purely intrinsically from 3D Riemannian strong outermostness and end mean-convexity, without GSWW's 4D spacetime development, global hyperbolicity, ANEC, or topological censorship.
3. **Multi-horizon and non-outermost extensions/sharpness results outside the posed case:** Extends `#8612`'s $k\in\{0,-1\}$ inequality to $J\ge 2$ outermost horizons for arbitrary mass with strict inequality $m > F_k(a_1)$ (Theorem 1(b)–(c) for $J\ge 2$), proves $\inf_{J\ge 2}(m - F_k(a_1)) = 0$ is sharp (Theorem 3), and builds on `#2090`'s Horowitz–Myers blow-up to prove that outermostness cannot be weakened to strict outer-area-minimization plus genus matching for $k=0$ (Theorem 2).
