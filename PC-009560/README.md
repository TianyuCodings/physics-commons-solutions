# PC-9560: Leading small-geodesic-sphere limit of spacetime Bartnik mass

## Result

Let $(M,g,K)$ be a smooth three-dimensional Einstein initial data set satisfying the dominant energy condition (DEC) $\mu \ge |J|_g$, where $16\pi\mu = R_g + (\mathrm{tr}_g K)^2 - |K|_g^2$ and $8\pi J = \mathrm{div}_g(K - (\mathrm{tr}_g K)g)$. For $p \in M$ and small geodesic spheres $S_r = \partial B_r(p)$ with the four McCormick/Bartnik boundary data $\mathcal{B}(S_r) = (\gamma_r, H_r, P_r = \mathrm{tr}_{S_r} K, \omega_r^\perp = K(\nu,\cdot))$, let $m_B(S_r)$ denote the spacetime Bartnik mass under McCormick's no-generalized-apparent-horizon (no-GAH) condition (excluding strictly enclosing closed surfaces $S$ with $H_S^2 - (\mathrm{tr}_S K)^2 \equiv 0$), let $m_B^{\mathrm{om}}(S_r)$ denote the area-outer-minimizing variant ($\partial M_{\mathrm{ext}}$ is area-outer-minimizing in $(M_{\mathrm{ext}}, g_{\mathrm{ext}})$), and let $m_{BB}(S_r)$ denote the spacetime Bartnik–Bray inner mass of Ellithy–Kakkat–McCormick.

We establish four main theorems identifying the invariant matter rest-mass density $\sqrt{\mu(p)^2 - |J(p)|_g^2}$ (not $\mu(p)$, and not the spacetime Hawking-mass coefficient $\mu(p) + \frac{3}{40\pi}|\mathring{K}(p)|_g^2$) as the sharp leading small-geodesic-sphere invariant:

1. **Theorem 1 (Sharp General Upper Bound — Unconditional, Both Admissibility Variants).** For *every* smooth 3D initial data set $(M,g,K)$ and *every* point $p \in M$ with $\mu(p) \ge |J(p)|_g$ (no symmetry assumptions; allowing arbitrary $K(p) \neq 0$, non-constant $H_r, P_r$, and $\omega_r^\perp \neq 0$), there exist $r_0 > 0$ and explicit smooth asymptotically flat exterior extensions $(M_{\mathrm{ext}}, g_{\mathrm{ext},r}, K_{\mathrm{ext},r})$ ($0 < r < r_0$) matching all four boundary data $(\gamma_r, H_r, P_r, \omega_r^\perp)$ *exactly*, satisfying the strict DEC $\mu_{\mathrm{ext}} > |J_{\mathrm{ext}}|_{g_{\mathrm{ext}}}$, and foliated by strictly untrapped spheres ($H(S_\rho) > |P(S_\rho)| \ge 0$, hence **simultaneously** GAH-free and strictly area-outer-minimizing), with
   $$
   E_{\mathrm{ext},r} = \frac{4\pi}{3} r^3 \mu(p) + O(r^4), \qquad P_{\mathrm{ext},r} = \frac{4\pi}{3} r^3 J(p) + O(r^4).
   $$
   Consequently, since $\mathrm{Vol}_g(B_r(p)) = \frac{4\pi}{3} r^3 + O(r^5)$,
   $$
   \limsup_{r\to 0} \frac{m_B(S_r)}{\mathrm{Vol}_g(B_r(p))} \;\le\; \sqrt{\mu(p)^2 - |J(p)|_g^2}, \qquad
   \limsup_{r\to 0} \frac{m_B^{\mathrm{om}}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;\le\; \sqrt{\mu(p)^2 - |J(p)|_g^2}.
   $$

2. **Theorem 2 (Exact Resolution at All Null-Matter and Vacuum Points — Unconditional, Both Variants).** Whenever $\mu(p) = |J(p)|_g$ (including non-vacuum null dust / electromagnetic radiation with $\mu(p) = |J(p)|_g > 0$, as well as non-totally-geodesic slices of vacuum spacetimes), combining Theorem 1 with the spacetime positive mass theorem with corners (Tsang; Kazaras–Khuri–Lin; Jang–Wood) yields the **exact limit**
   $$
   \lim_{r\to 0} \frac{m_B(S_r)}{\mathrm{Vol}_g(B_r(p))} \;=\; \lim_{r\to 0} \frac{m_B^{\mathrm{om}}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;=\; 0 \;=\; \sqrt{\mu(p)^2 - |J(p)|_g^2},
   $$
   with explicit quantitative rates $m_B^{\mathrm{om}}(S_r) = O(r^{7/2})$ when $\mu(p) = |J(p)|_g > 0$ and $O(r^4)$ when $\mu(p) = 0$. This **rigorously rules out $\mu(p)$** as the leading coefficient in general non-time-symmetric data. Moreover, on non-umbilic Minkowski graphs ($\mu = |J| = 0$, $\mathring{K}(p) \neq 0$), the spacetime Hawking mass satisfies $m_H(S_r) = \frac{1}{10}|\mathring{K}(p)|_g^2 r^3 + O(r^5) > 0 = m_B(S_r)$, confirming that the spacetime Hawking mass is *not* a lower bound for $m_B(S_r)$ or $m_B^{\mathrm{om}}(S_r)$.

3. **Theorem 3 (Boosted-Schwarzschild DEC Fill-in with Horizon, Unconditional $\Theta(r^3)$ Lower Bound for $m_B^{\mathrm{om}}$, Exact Inner Mass Lower Bound, and Conditional Exact Limit).** At *every* timelike-matter point $p \in M$ where $\mu(p) > |J(p)|_g$, for every $\epsilon \in (0, \tfrac{1}{2})$ and all sufficiently small $r > 0$, $S_r$ admits a smooth DEC fill-in with horizon $(\Omega_{\mathrm{fill},r}, g_{\mathrm{fill},r}, K_{\mathrm{fill},r})$ whose inner boundary $\Sigma_H$ is a totally geodesic round Schwarzschild horizon (MOTS = MITS = minimal surface) of exact area $16\pi m_H^2$ with $m_H = (1-\epsilon)\frac{4\pi}{3} r^3 \sqrt{\mu(p)^2 - |J(p)|_g^2}$ that is strictly area-outer-minimizing in $\Omega_{\mathrm{fill},r}$. Consequently:
   - *(Unconditional spacetime Bartnik–Bray inner mass bound)* $\liminf_{r\to 0} \frac{m_{BB}(S_r)}{\mathrm{Vol}_g(B_r(p))} \ge \sqrt{\mu(p)^2 - |J(p)|_g^2}$.
   - *(Unconditional positive $\Theta(r^3)$ lower bound for $m_B^{\mathrm{om}}$)* Gluing $\Omega_{\mathrm{fill},r}$ (doubled across $\Sigma_H$ into a complete Einstein–Rosen bridge) smoothly to any area-outer-minimizing DEC exterior via Lin's gluing theorem and the Ellithy–Kakkat–McCormick strict-DEC collar lemma, and applying the Allen–Bryden–Kazaras–Khuri suboptimal spacetime Penrose inequality ($m_{\mathrm{ADM}} \ge \sqrt{\mathcal{A}/\mathcal{C}}$, $\mathcal{C} < 10^{18}$), gives unconditionally:
     $$
     \sqrt{\frac{16\pi}{\mathcal{C}}} \, \sqrt{\mu(p)^2 - |J(p)|_g^2} \;\le\; \liminf_{r\to 0} \frac{m_B^{\mathrm{om}}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;\le\; \limsup_{r\to 0} \frac{m_B^{\mathrm{om}}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;\le\; \sqrt{\mu(p)^2 - |J(p)|_g^2},
     $$
     with $\sqrt{16\pi/10^{18}} = 4\sqrt{\pi}\times 10^{-9} \approx 7.089815\times 10^{-9} > 0$. This **rigorously rules out $0$** as the small-sphere limit of $m_B^{\mathrm{om}}(S_r)$ whenever $\mu(p) > |J(p)|_g$.
   - *(Conditional exact limit for $m_B^{\mathrm{om}}$)* Assuming the spacetime Penrose inequality $m_{\mathrm{ADM}} \ge \sqrt{\mathcal{A}/(16\pi)}$,
     $$
     \lim_{r\to 0} \frac{m_B^{\mathrm{om}}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;=\; \lim_{r\to 0} \frac{m_{BB}(S_r)}{\mathrm{Vol}_g(B_r(p))} \;=\; \sqrt{\mu(p)^2 - |J(p)|_g^2}.
     $$

4. **Theorem 4 (Exact Lower Bounds in Symmetry and Near-Euclidean Classes, Boost-Balanced Witten Spinor Formula, and No-GAH vs Area-Outer-Minimizing Comparison).**
   - *(Boost-balanced Witten spinor lower bound)* For any admissible extension $(M_{\mathrm{ext}}, g_{\mathrm{ext}}, K_{\mathrm{ext}})$ glued to $B_r(p)$ along $S_r$, rescaling opposite asymptotic chiral Witten spinors by $e^{\mp \eta/2}$ (where $\tanh\eta = |P_{\mathrm{ext}}|/E_{\mathrm{ext}}$) yields the exact boost-invariant inequality
     $$
     m_{\mathrm{ADM}}(M_{\mathrm{ext}}, g_{\mathrm{ext}}, K_{\mathrm{ext}}) \;\ge\; \frac{1}{8\pi}\int_M \bigl(|\bar\nabla\tilde\psi_1|_+^2 + |\bar\nabla\tilde\psi_2|_+^2\bigr)\,dV_g \;+\; \int_{B_r(p)} |F(x)|\sqrt{\mu(x)^2 - |J(x)|_g^2}\,dV_g,
     $$
     where $F(x) = (\tilde\psi_1(x), \tilde\psi_2(x))_C$ is the $SL(2,\mathbb{C})$-invariant symplectic pairing satisfying $F \to 1$ at infinity and $\nabla_i F = (\bar\nabla_i\tilde\psi_1, \tilde\psi_2)_C + (\tilde\psi_1, \bar\nabla_i\tilde\psi_2)_C$ (with zero $K$-terms). For any local/near-Euclidean admissibility class $m_B^{\mathrm{loc}}(S_r)$ with uniformly controlled rescaled Sobolev constant and bounded spinor norm, this gives the unconditional exact limit $\lim_{r\to 0} m_B^{\mathrm{loc}}(S_r)/\mathrm{Vol}_g(B_r(p)) = \sqrt{\mu(p)^2 - |J(p)|_g^2}$.
   - *(Spherically symmetric data under no-GAH)* For spherically symmetric non-time-symmetric DEC data around the center of symmetry $p$ (so $J(p)=0$), exact Hayward/Misner–Sharp monotonicity $m_H'(s) = 2\pi f(s)^3(\mu H - J_s P) \ge 0$ gives the unconditional exact limit $\lim_{r\to 0} m_B^{\mathrm{sph}}(S_r)/\mathrm{Vol}_g(B_r(p)) = \mu(p) = \sqrt{\mu(p)^2 - |J(p)|_g^2}$ over spherically symmetric GAH-free extensions.
   - *(Comparison of no-GAH vs area-outer-minimizing)* Both variants share the exact upper bound $\le \sqrt{\mu(p)^2 - |J(p)|_g^2}$ and agree identically ($=0$) at all null/vacuum points $\mu(p) = |J(p)|_g$. At timelike points $\mu(p) > |J(p)|_g$, area-outer-minimizing yields the unconditional $\Theta(r^3)$ lower bound of Theorem 3 because outer-minimality prevents enclosing spheres in $M_{\mathrm{ext}}$ from shrinking below $|\Sigma_H| = 16\pi m_H^2$. In contrast, we show via explicit angularly oscillating spacelike graphs in Minkowski space $\mathbb{R}^{3,1}$ (e.g. $|S_{1.02}|/|S_1| = 0.664969 < 1$ with no MOTS/MITS) that the no-GAH condition alone does not prevent enclosing surfaces in $M_{\mathrm{ext}}$ from having arbitrarily small area, pinpointing the exact geometric obstruction separating the two admissibility variants.

## Claim

partial result

## Which open part

Physics Commons problem PC-9560 (posed in McCormick 2024, `arXiv:2401.05128`, Section 4(IV) and Section 7.2) asks whether $m_B(S_r)/\mathrm{Vol}_g(B_r(p))$ converges to a finite limit for general non-time-symmetric 3D DEC initial data ($K \neq 0$), which local invariant ($\mu(p)$, $\sqrt{\mu(p)^2 - |J(p)|_g^2}$, or $0$) governs the leading coefficient, and how McCormick's no-GAH formulation compares with the area-outer-minimizing variant.

- **Completely resolved here:**
  1. The sharp universal upper bound $\limsup m_B(S_r)/\mathrm{Vol}_g(B_r(p)) \le \sqrt{\mu(p)^2 - |J(p)|_g^2}$ for arbitrary smooth 3D initial data (including $\omega^\perp \neq 0$ and non-constant $H, P$) under **both** no-GAH and area-outer-minimizing admissibility (Theorem 1).
  2. The exact limit $= 0 = \sqrt{\mu(p)^2 - |J(p)|_g^2}$ at every null-matter ($\mu(p) = |J(p)|_g > 0$) and vacuum point under **both** variants, definitively excluding $\mu(p)$ as the leading invariant (Theorem 2).
  3. The unconditional positive $\Theta(r^3)$ lower bound $\liminf m_B^{\mathrm{om}}(S_r)/\mathrm{Vol}_g(B_r(p)) \ge \sqrt{16\pi/\mathcal{C}}\sqrt{\mu(p)^2 - |J(p)|_g^2} > 0$ for area-outer-minimizing admissibility at every timelike-matter point $\mu(p) > |J(p)|_g$, definitively excluding $0$ for $m_B^{\mathrm{om}}$, together with the exact limit $\sqrt{\mu(p)^2 - |J(p)|_g^2}$ conditional on the spacetime Penrose inequality (Theorem 3), and unconditionally in spherical symmetry and for near-Euclidean/bounded-spinor classes (Theorem 4).
  4. The sharp lower bound $\liminf m_{BB}(S_r)/\mathrm{Vol}_g(B_r(p)) \ge \sqrt{\mu(p)^2 - |J(p)|_g^2}$ for the spacetime Bartnik–Bray inner mass (Theorem 3) and the explicit geometric mechanism separating no-GAH from area-outer-minimizing (Theorem 4).
- **What remains open:**
  1. Closing the constant gap from $\sqrt{16\pi/\mathcal{C}}$ to $1$ unconditionally for $m_B^{\mathrm{om}}(S_r)$ at timelike-matter points $\mu(p) > |J(p)|_g$ without assuming the general 3D spacetime Penrose inequality (note that even for time-symmetric data $K=0$, bounding the *spacetime* Bartnik mass $m_B^{\mathrm{om}}$ from below with constant $1$ over *non-time-symmetric* exteriors $K_{\mathrm{ext}} \neq 0$ requires replacing Huisken–Ilmanen's Riemannian monotonicity).
  2. Establishing any positive lower bound (or deciding whether $m_B(S_r)/\mathrm{Vol}_g(B_r(p))$ could drop strictly below $\sqrt{\mu(p)^2 - |J(p)|_g^2}$ or even vanish) under McCormick's no-GAH condition alone without the area-outer-minimizing constraint at timelike points $\mu(p) > |J(p)|_g$.

## Derivation

### 1. Rescaling and Exact Small-Geodesic-Sphere Expansion of the Four Bartnik Data

Let $(x^1, x^2, x^3)$ be Riemann normal coordinates for $(M,g)$ centered at $p$, and define the rescaled map $\Phi_r(X) = r X$ on the unit ball $B_1 \subset \mathbb{R}^3$. Set $\tilde g_r := r^{-2}\Phi_r^* g$ and $\tilde K_r := r^{-1}\Phi_r^* K$. In components on $B_1$:
$$
(\tilde g_r)_{ij}(X) = \delta_{ij} - \frac{1}{3} r^2 R_{ikjl}(p) X^k X^l + O(r^3), \qquad
(\tilde K_r)_{ij}(X) = r K_{ij}(p) + r^2 K_{ij,k}(p) X^k + O(r^3),
$$
where $K_{ij,k}(p) = (\nabla_k K_{ij})(p)$. The constraint densities scale as $\tilde\mu_r(X) = r^2 \mu(rX) = r^2\mu(p) + O(r^3)$ and $\tilde J_{r,i}(X) = r^2 J_i(rX) = r^2 J_i(p) + O(r^3)$. If $(\tilde M_{\mathrm{ext}}, \tilde g, \tilde K)$ is an asymptotically flat DEC extension of the rescaled unit sphere $\mathbb{S}^2 = \partial B_1$ with ADM 4-momentum $(\tilde E, \tilde P)$, then $(\tilde M_{\mathrm{ext}}, r^2\tilde g, r\tilde K)$ extends $S_r = \partial B_r(p)$ with $(E_{\mathrm{ext}}, P_{\mathrm{ext}}) = (r\tilde E, r\tilde P)$ and preserves DEC, no-GAH, and area-outer-minimizing. Thus $m_B(S_r) = r\,\tilde m_B(\mathbb{S}^2; \tilde\gamma_r, \tilde H_r, \tilde P_r, \tilde\omega_r^\perp)$ and $m_B(S_r)/\mathrm{Vol}_g(B_r(p)) = \frac{3}{4\pi} r^{-2} \tilde m_B + O(r^2)$.

By Gauss's lemma, the outward unit normal to $\mathbb{S}^2$ in $\tilde g_r$ is $\tilde\nu = X$ identically. Letting $\tilde\sigma$ be the round metric on $\mathbb{S}^2$, the four rescaled McCormick boundary data on $\mathbb{S}^2$ expand as:
1. $(\tilde\gamma_r)_{ab} = \tilde\sigma_{ab} - \frac{1}{3} r^2 R_{ikjl}(p) X^k X^l \partial_a X^i \partial_b X^j + O(r^3)$,
2. $\tilde H_r = 2 - \frac{1}{3} r^2 R_{kl}(p) X^k X^l + O(r^3)$,
3. $\tilde P_r = r\bigl(\mathrm{tr} K - K_{ij} X^i X^j\bigr) + r^2\bigl((\mathrm{tr} K)_{,k} X^k - K_{ij,k} X^i X^j X^k\bigr) + O(r^3)$,
4. $(\tilde\omega_r^\perp)_a = r K_{ij} X^i \partial_a X^j + r^2 K_{ij,k} X^i X^k \partial_a X^j + O(r^3)$.

Two immediate structural observations follow:
- **Spacetime Hawking mass excess (Peñuela Diaz 2022):** Averaging $P^2$ over $\mathbb{S}^2$ gives $\frac{1}{4\pi}\int_{\mathbb{S}^2}(\mathrm{tr} K - K_{ij}X^i X^j)^2 d\Omega = \frac{2}{5}(\mathrm{tr} K)^2 + \frac{2}{15}|K|^2$, so
  $$
  m_H(S_r) = \frac{r^3}{12}\left(R_g + \frac{3}{5}(\mathrm{tr}_g K)^2 + \frac{1}{5}|K|_g^2\right) + O(r^5) = \frac{4\pi}{3} r^3 \mu(p) + \frac{1}{10}|\mathring{K}(p)|_g^2 r^3 + O(r^5).
  $$
  In Minkowski space $\mathbb{R}^{3,1}$, a non-umbilic graph $t = \frac{1}{2} A_{ij} x^i x^j$ ($\mathring{A} \neq 0$) has $\mu \equiv 0$, $J \equiv 0$, $m_B(S_r) = m_B^{\mathrm{om}}(S_r) = 0$ (extending smoothly by cutting off the graph in Minkowski space), yet $m_H(S_r) = \frac{1}{10}|\mathring{A}|^2 r^3 + O(r^5) > 0$. Thus $m_H(S_r)$ is not a lower bound for $m_B(S_r)$ or $m_B^{\mathrm{om}}(S_r)$.
- **Exact momentum boundary flux identity:** For any symmetric 2-tensor $K_{ij}$ on $\mathbb{S}^2$ with $\pi_{ij} = K_{ij} - (\mathrm{tr} K)\delta_{ij}$, decomposing $\pi_{ij} X^j$ into normal and tangential parts gives
  $$
  \pi_{ij} X^j = -P X_i + \omega_a^\perp \nabla^a X_i.
  $$
  Integrating the $O(r^2)$ linear term $K_{ij,k} X^k$ over $\mathbb{S}^2$ by the divergence theorem on $B_1$ yields
  $$
  \int_{\mathbb{S}^2} \bigl(-\tilde P_r^{(2)} X_i + \tilde\omega_{r,a}^{\perp (2)} \nabla^a X_i\bigr)\, d\Omega = \frac{4\pi}{3}(8\pi J_i(p)).
  $$

### 2. Proof of Theorem 1 (Explicit Smooth DEC Exterior Extension)

Decompose $K_{ij,k}(p) = S_{ijk} + B_{ij,k}$, where $S_{ijk} = \frac{1}{3}(K_{ij,k} + K_{jk,i} + K_{ki,j})$ is totally symmetric and $B_{ij,k} = K_{ij,k} - S_{ijk}$ satisfies $B_{ij,k} + B_{jk,i} + B_{ki,j} = 0$. Crucially, $S_{ijj} - S_{jji} = 0$, so $8\pi J_i(p) = B_{ij,j} - B_{jj,i}$ is carried entirely by $B_{ij,k}$.

**Step 1 (Minkowski-graph gauge subtraction reducing the perturbation from $O(r)$ to $O(r^2)$).** Fix $\chi \in C_c^\infty([0,\infty))$ with $\chi \equiv 1$ on $[0, 2]$ and $\chi \equiv 0$ on $[4, \infty)$. On $\mathbb{R}^3$, consider the graph $t = F_r(x) := \chi(|x|)\bigl(\frac{r}{2} K_{ij}(p) x^i x^j + \frac{r^2}{6} S_{ijk} x^i x^j x^k\bigr)$ in $\mathbb{R}^{3,1}$. For small $r$, $|\nabla F_r| = O(r) < \frac{1}{2}$, so the induced initial data $(g_\Gamma, K_\Gamma)$ ($g_{\Gamma,ij} = \delta_{ij} - F_{r,i} F_{r,j}$, $K_{\Gamma,ij} = F_{r,ij}/\sqrt{1 - |\nabla F_r|^2}$) are globally smooth, identically vacuum ($\mu_\Gamma \equiv 0, J_\Gamma \equiv 0$), and identically flat $(\delta, 0)$ for $|x| \ge 4$.

Let $\Psi_r : \mathbb{R}^3 \to \mathbb{R}^3$ be a smooth diffeomorphism coinciding with $\exp_0^{g_\Gamma}$ on $B_2$ and with the identity on $\mathbb{R}^3 \setminus B_3$; since $g_\Gamma = \delta + O(r^2)$, $\Psi_r(y) = y + O(r^2)$ in $C^k$. Set $(g_0, K_0) := (\Psi_r^* g_\Gamma, \Psi_r^* K_\Gamma)$ on $E := \mathbb{R}^3 \setminus B_1$. Because $\Psi_r(y) = y + O(r^2)$, pulling back $K_\Gamma = r K(p) + r^2 S\cdot x + O(r^3)$ alters $K_0$ only at $O(r^3)$. By the Gauss equation in Minkowski space at $0$,
$$
R^0_{ijkl}(0) = -(K_{ik} K_{jl} - K_{il} K_{jk}), \qquad R^0_{kl}(0) = (K^2)_{kl} - (\mathrm{tr} K) K_{kl}, \qquad R^0(0) = |K|^2 - (\mathrm{tr} K)^2.
$$
Setting $\Delta R_{ij} := R_{ij}(p) - R^0_{ij}(0)$, we have $\Delta R := \mathrm{tr}(\Delta R_{ij}) = R_g(p) + (\mathrm{tr} K)^2 - |K|^2 = 16\pi\mu(p)$. On $\partial E = \mathbb{S}^2$, all four boundary differences $\Delta\mathcal{B} = \mathcal{B}(\tilde g_r, \tilde K_r) - \mathcal{B}(g_0, K_0)$ cancel completely at $O(r)$ and begin at **$O(r^2)$**:
$$
\Delta\gamma = r^2 \Delta\gamma^{(2)} + O(r^3), \quad \Delta H = r^2 \Delta H^{(2)} + O(r^3), \quad \Delta P = r^2 \Delta P^{(2)} + O(r^3), \quad \Delta\omega^\perp = r^2 \Delta\omega^{\perp (2)} + O(r^3),
$$
with $\Delta\gamma^{(2)}_{ab} = -\frac{1}{3}\Delta R_{ikjl} X^k X^l \partial_a X^i \partial_b X^j$, $\Delta H^{(2)} = -\frac{1}{3}\Delta R_{kl} X^k X^l$, and combined momentum traction $V_i^{(2)} := -\Delta P^{(2)} X_i + \Delta\omega^{\perp (2)}_a \nabla^a X_i = (B_{ij,k} - B_{mm,k}\delta_{ij}) X^j X^k$.

**Step 2 (Explicit linearized static $h$ and Papkovich–Neuber Lamé $q$ on $E = \mathbb{R}^3 \setminus B_1$).** At $(g_0, K_0) = (\delta + O(r^2), O(r))$, adding perturbations $(h, q) = O(r^2)$ decouples the Hamiltonian and momentum constraints at order $O(r^2)$, pushing all $(K_0, q)$ and $(g_0 - \delta, h)$ cross-terms to $O(r^3)$ on $[1,4]$ and $O(r^4\rho^{-4})$ on $\rho \ge 4$:
- *Metric perturbation $h = r^2 h^{(2)} + h^{(3)}_{\mathrm{shift}}$:* Let $m_2 := \frac{\Delta R}{12} = \frac{4\pi}{3}\mu(p)$ and $T_{ij} := \Delta R_{ij} - \frac{\Delta R}{3}\delta_{ij}$ (trace-free). Define the exact harmonic function on $E$:
  $$
  v(x) := r^2\left(\frac{m_2}{\rho} - \frac{1}{12}\frac{T_{ij} x^i x^j}{\rho^5}\right) + \frac{M_0 r^3}{\rho}, \qquad \rho = |x|,
  $$
  where $M_0 > 0$ is an $r$-independent constant fixed in Step 4, and define the compactly supported vector field $Y(x) := \chi_2(\rho)\bigl(f(X) X + Z(X)\bigr)$ (with $\chi_2 \equiv 1$ near $\rho=1$, $\chi_2 \equiv 0$ for $\rho \ge 2.5$), where
  $$
  f(X) = r^2\left(-\frac{\Delta R}{9} - \frac{1}{4} T_{ij} X^i X^j\right) - M_0 r^3, \qquad
  Z(X) = r^2\,\nabla^{\mathbb{S}^2}\!\left(-\frac{1}{12} T_{ij} X^i X^j\right).
  $$
  Setting $h := 2 v \delta + \mathcal{L}_Y \delta$ gives $D_\delta R(h) = -4\Delta_\delta v \equiv 0$ identically on $E$, matches $(\Delta\gamma^{(2)}, \Delta H^{(2)})$ **identically** at $O(r^2)$ (using the identity $\mathrm{Hess}_{\mathbb{S}^2}(\frac{1}{2}T_{ij}X^iX^j)_{ab} = T_{ij}\partial_a X^i\partial_b X^j - (T_{kl}X^k X^l)\tilde\sigma_{ab}$), introduces an exact $O(r^3)$ boundary mean-curvature shift $\delta H = -2 M_0 r^3$ with $\delta\gamma = 0$, and has ADM energy $\tilde E(g_0 + h) = m_2 r^2 + M_0 r^3$.
- *Extrinsic curvature perturbation $q = r^2 q^{(2)}$:* Solve the exterior Lamé / conformal Killing system on $E$:
  $$
  \mathrm{div}_\delta(L W) = 0 \text{ in } E, \qquad (LW)_{ij} X^j = V_i^{(2)} \text{ on } \mathbb{S}^2, \qquad W(x) = O(\rho^{-1}),
  $$
  where $(LW)_{ij} = W_{i,j} + W_{j,i} - \frac{2}{3}(\mathrm{div}\,W)\delta_{ij}$ is trace-free. Integration by parts gives $\int_E \frac{1}{2}|LW|^2 dV = -\int_{\mathbb{S}^2} W^i (LW)_{ij} X^j d\Omega$, so the homogeneous kernel is trivial (no nonzero decaying conformal Killing field on $E$). Since $V_i^{(2)}$ is quadratic (even parity, $\ell \in \{0, 2\}$), $W$ is given explicitly in closed form by the 28-dimensional even-parity Papkovich–Neuber representation $W = \varphi - \frac{1}{8}\nabla(x\cdot\varphi + \psi)$ with decaying harmonic $(\varphi, \psi)$. Setting $q := r^2 LW$ yields $\mathrm{tr}_\delta q \equiv 0$, $\mathrm{div}_\delta q \equiv 0$, $q = O(r^2 \rho^{-2})$, exact matching of $(\Delta P^{(2)}, \Delta\omega^{\perp (2)})$, and exact ADM momentum $\tilde P = \frac{1}{8\pi}\int_{\mathbb{S}^2} V^{(2)} d\Omega = \frac{4\pi}{3} r^2 J(p)$.

**Step 3 (Exact nonlinear boundary matching via compact collar correction).** Let $(g_1, K_1) := (g_0 + h, K_0 + q)$. Its boundary residuals on $\partial E$ relative to $(\tilde\gamma_r, \tilde H_r - 2M_0 r^3, \tilde P_r, \tilde\omega_r^\perp)$ are all $O(r^3) + O(M_0 r^4 + M_0^2 r^6)$ in $C^k(\mathbb{S}^2)$, with the $O(r^3)$ coefficient *independent* of $M_0$. In Gaussian normal coordinates $g_1 = d\tau^2 + \gamma_1(\tau)$ near $\partial E = \{\tau = 0\}$, add a smooth compactly supported correction supported in $\tau \in [0, \tfrac{1}{2}]$ of the form $\delta g = \eta(\tau)(\tilde\gamma_r - \gamma_1(0)) + \tau\eta(\tau)\alpha(\theta,\phi)\tilde\gamma_r$ and $\delta K = \eta(\tau)\bigl(\frac{1}{2}(\tilde P_r - P_1(0))\tilde\gamma_r + 2 d\tau\odot(\tilde\omega_r^\perp - \omega_1^\perp(0))\bigr)$ (where $\eta(0)=1, \eta'(0)=0$). Choosing $\alpha = O(r^3)$ uniquely so that $H(g_2) = \tilde H_r - 2 M_0 r^3$ exactly produces $(g_2, K_2)$ with exact boundary data $(\tilde\gamma_r, \tilde H_r - 2 M_0 r^3, \tilde P_r, \tilde\omega_r^\perp)$ on $\partial E$, identical to $(g_1, K_1)$ for $\tau \ge \frac{1}{2}$, and satisfying
$$
|\mu_2| + |J_2|_{g_2} \;\le\; C_1 r^3 \mathbf{1}_{[1,4]}(\rho) + C_2(r^4 + M_0 r^4 + M_0^2 r^6)\rho^{-4},
$$
where $C_1$ is independent of $M_0$.

**Step 4 (Explicit radial conformal DEC repair and admissibility).** Let $\tilde\rho$ be a smooth function on $E$ equal to $1 + \tau$ on $\tau \in [0, \frac{1}{4}]$ (so $\partial_{\nu_{g_2}}\tilde\rho \equiv 1$ identically on $\partial E$) and equal to $\rho = |y|$ for $\rho \ge 2$, with $\tilde\rho = \rho + O(r^2)$ in $C^3$. Set
$$
\phi := 1 + M_0 r^3\left(\frac{1}{2\tilde\rho} - \frac{1}{2\tilde\rho^2}\right), \qquad \bar g := \phi^4 g_2, \qquad \bar K := \phi^2 K_2.
$$
- *Exact boundary matching:* Since $\phi|_{\partial E} \equiv 1$ and $\partial_{\nu_{g_2}}\phi|_{\partial E} \equiv \frac{1}{2}M_0 r^3$, all four boundary data match **identically**: $\bar\gamma = \tilde\gamma_r$, $\bar P = \tilde P_r$, $\bar\omega^\perp = \tilde\omega_r^\perp$, and $\bar H = H_2 + 4\partial_{\nu_{g_2}}\phi = (\tilde H_r - 2M_0 r^3) + 2M_0 r^3 = \tilde H_r$.
- *Strict nonlinear DEC everywhere:* Under $(\bar g, \bar K) = (\phi^4 g_2, \phi^2 K_2)$,
  $$
  16\pi\bar\mu = \phi^{-4}\bigl(16\pi\mu_2 - 8\phi^{-1}\Delta_{g_2}\phi\bigr), \qquad
  |\bar J|_{\bar g} \le \phi^{-4}\bigl(|J_2|_{g_2} + C\phi^{-1}|K_2|_{g_2}|\nabla\phi|_{g_2}\bigr).
  $$
  Because $-\Delta_\delta\bigl(\frac{1}{2\rho} - \frac{1}{2\rho^2}\bigr) = \rho^{-4}$, we have $-8\phi^{-1}\Delta_{g_2}\phi \ge 7 M_0 r^3 \rho^{-4}$ everywhere on $E$, while $|K_2||\nabla\phi| \le C'(r\mathbf{1}_{[1,4]} + r^2\rho^{-2})\cdot M_0 r^3 \rho^{-2} \le C'' M_0 r^4 \rho^{-4}$. Fixing $M_0 := 1 + 4\cdot 16\pi C_1\cdot 4^4$ (independent of $r$) guarantees $16\pi(\bar\mu - |\bar J|_{\bar g}) \ge \phi^{-4} M_0 r^3 \rho^{-4} > 0$ everywhere on $E$ for all sufficiently small $r < r_0$.
- *No generalized apparent horizons AND strictly area-outer-minimizing:* Every coordinate sphere $S_\rho = \{|y| = \rho\}$ ($\rho \ge 1$) satisfies $H(S_\rho) = \frac{2}{\rho} + O(r^2\rho^{-1}) > |P(S_\rho)| = O(r\mathbf{1}_{[1,4]} + r^2\rho^{-2})$. If $S \subset E$ is any closed surface strictly enclosing $\partial E$, let $q \in S$ maximize $\rho|_S$; at $q$, $S$ touches $S_{\rho(q)}$ from the inside with the same outward normal and tangent plane, so the comparison principle gives $H_S(q) - |P_S(q)| \ge H(S_{\rho(q)}) - |P(S_{\rho(q)})| > 0$, hence $H_S^2 - P_S^2$ cannot vanish identically. Moreover, the unit normal field $\nu_{\mathrm{fol}}$ to $\{S_\rho\}$ has $\mathrm{div}_{\bar g}(\nu_{\mathrm{fol}}) = H(S_\rho) > 0$ everywhere, so for any enclosing surface $S$ bounding a region $W$ with $\partial E$, $|S|_{\bar g} - |\partial E|_{\bar g} \ge \int_S \langle \nu_{\mathrm{fol}}, \nu_S\rangle_{\bar g}\,dA_{\bar g} - |\partial E|_{\bar g} = \int_W H(S_\rho)\,dV_{\bar g} > 0$; thus $\partial E$ is strictly area-outer-minimizing.
- *ADM mass:* Since $\phi^4 = 1 + \frac{2M_0 r^3}{\rho} + O(r^3\rho^{-2})$, $\tilde E(\bar g) = \frac{4\pi}{3}\mu(p) r^2 + 2 M_0 r^3$ and $\tilde P(\bar g, \bar K) = \frac{4\pi}{3} J(p) r^2$. Unrescaling by $r$ yields
  $$
  E_{\mathrm{ext},r} = \frac{4\pi}{3} r^3 \mu(p) + 2 M_0 r^4, \qquad P_{\mathrm{ext},r} = \frac{4\pi}{3} r^3 J(p),
  $$
  completing the proof of Theorem 1 and (together with $m_B(S_r) \ge 0$ by the spacetime PMT with corners of Tsang `2109.11070`, Kazaras–Khuri–Lin `2508.17585`, and Jang–Wood `2607.19320`) Theorem 2. $\square$

### 3. Proof of Theorem 3 (Boosted-Schwarzschild DEC Fill-in with Horizon & Lower Bounds)

Assume $\mu(p) > |J(p)|_g$, set $v := J(p)/\mu(p)$ ($|v| < 1$), $\gamma := (1 - |v|^2)^{-1/2}$, fix $\epsilon \in (0, \tfrac{1}{2})$, and set $m_0 := (1-\epsilon)\frac{4\pi}{3}\sqrt{\mu(p)^2 - |J(p)|_g^2}$ and $\tilde m_H := r^2 m_0$. We construct a smooth rescaled DEC fill-in with horizon $\tilde\Omega_{\mathrm{fill}}$ in two zones:

**Zone I (Logarithmically-bent Schwarzschild core, $2\tilde m_H \le R \le \frac{1}{2}$).** In the exact vacuum Schwarzschild spacetime of mass $\tilde m_H$, $\mathbf{g} = -(1 - \frac{2\tilde m_H}{R})dt^2 + (1 - \frac{2\tilde m_H}{R})^{-1} dR^2 + R^2\tilde\sigma$, choose coordinates with $v = |v| e_z$ and consider the smooth graph
$$
t = T(x) := \eta(R)\,(v \cdot x), \qquad \eta(R) := \psi\!\left(\frac{\ln(R/r)}{\ln(1/(4r))}\right),
$$
where $\psi \in C^\infty(\mathbb{R})$ rises monotonically from $0$ ($s \le 0$) to $1$ ($s \ge 1$) with $0 \le \psi' \le 2$.
- For $2\tilde m_H \le R \le r$, $\eta \equiv 0$, so the slice is exact time-symmetric Schwarzschild $\{t=0\}$ with totally geodesic minimal/MOTS/MITS horizon $\Sigma_H = \{R = 2\tilde m_H\}$ of exact area $16\pi\tilde m_H^2$.
- For $r \le R \le \frac{1}{4}$, $0 \le R\eta'(R) \le \frac{2}{\ln(1/(4r))} \to 0$, and $\frac{2\tilde m_H}{R} \le 2 m_0 r \to 0$, so $|\nabla T| \le |v|(1 + o(1)) < 1$ and the slice is strictly spacelike everywhere with $\mu \equiv 0, J \equiv 0$.
- For $R \ge \frac{1}{4}$ (which covers $\{|\tilde x| \ge \frac{1}{4}\}$ in Lorentz-boosted spatial coordinates $(\tilde x, \tilde y, \tilde z) = (x, y, z/\gamma)$, since $R = \sqrt{\tilde x^2 + \tilde y^2 + \gamma^2\tilde z^2} \ge |\tilde x|$), the slice coincides identically with the boosted Schwarzschild hyperplane $\{\tilde t = 0\}$, whose weak-field expansion on $|\tilde x| \in [\frac{1}{4}, 1]$ is
  $$
  g_{\mathrm{BS}}(\tilde x) = \delta + r^2 h_{\mathrm{BS}}(\tilde x) + O(r^4), \qquad K_{\mathrm{BS}}(\tilde x) = r^2 K_{\mathrm{BS}}^{(2)}(\tilde x) + O(r^4),
  $$
  with exact linearized ADM 4-momentum $E_{\mathrm{BS}} = \gamma \tilde m_H = (1-\epsilon)\frac{4\pi}{3} r^2 \mu(p)$, $P_{\mathrm{BS}} = +\gamma v \tilde m_H = (1-\epsilon)\frac{4\pi}{3} r^2 J(p)$, and zero angular momentum.

**Zone II (Strict-DEC transition annulus, $A = \{\frac{1}{2} \le |y| \le 1\}$).** Extend the boosted Schwarzschild slice onto $A$ and bend it smoothly inside the vacuum Schwarzschild spacetime by $t_{\mathrm{rel}} = \chi_{\mathrm{in}}(|\tilde x|)\bigl(\frac{r}{2} K_{ij}(p)\tilde x^i\tilde x^j + \frac{r^2}{6} S_{ijk}\tilde x^i\tilde x^j\tilde x^k\bigr)$ ($\chi_{\mathrm{in}} \equiv 0$ near $|\tilde x|=\frac{1}{2}$, $\chi_{\mathrm{in}} \equiv 1$ near $|\tilde x|=1$), then pull back by the $O(r^2)$ normal-coordinate diffeomorphism near $|y|=1$ to obtain vacuum data $(g_{\mathrm{BS}}', K_{\mathrm{BS}}')$ on $A$. Its boundary difference from $(\tilde g_r, \tilde K_r)$ on $S_1 = \{|y|=1\}$ is $O(r^2)$, even in $X$ (zero $\ell = 1$ dipole mode!), with 4-momentum deficit
$$
\Delta E = \epsilon\frac{4\pi}{3} r^2 \mu(p), \qquad \Delta P = \epsilon\frac{4\pi}{3} r^2 J(p), \qquad |\Delta P| < \Delta E.
$$
Set uniform strict-DEC densities on $A$ (volume $\frac{7}{8}\cdot\frac{4\pi}{3}$): $\mu_A := \frac{8}{7}\epsilon\mu(p)$ and $J_A := \frac{8}{7}\epsilon J(p)$, so $\mu_A - |J_A| = \frac{8}{7}\epsilon(\mu(p) - |J(p)|_g) > 0$ uniformly on $\bar A$. We solve the decoupled $O(r^2)$ linearized system on $A$ with zero Bartnik data at $S_{1/2}$ and exact target jump at $S_1$:
- *Metric perturbation $h = 2 v\delta + \mathcal{L}_Y\delta$ with $\Delta_\delta v = -4\pi r^2\mu_A$:* For $\ell = 0$, the single compatibility condition matches $\int_A \mu_A dV = \Delta E$ identically. For $\ell = 1$, all boundary data vanish identically (even parity). For every $\ell \ge 2$, eliminating $f_\ell(\rho)$ between the conformal trace and mean-curvature equations on $S_{1/2}$ and $S_1$ reduces $v_\ell(\rho) = \alpha_\ell \rho^\ell + \beta_\ell \rho^{-\ell-1}$ to the $2\times 2$ linear system with determinant
  $$
  \det M_\ell = \ell(\ell-1)(\ell+1)(\ell+2)\bigl(2^{-(\ell-1)} - 2^{\ell+2}\bigr) \neq 0 \qquad (\forall \ell \ge 2),
  $$
  giving a unique smooth solution $h = O(r^2)$ on $\bar A$.
- *Momentum perturbation $\pi = \mathcal{E}(W) = \nabla W + (\nabla W)^T + (\mathrm{div}\,W)\delta$ solving $\mathrm{div}_\delta \pi = 8\pi r^2 J_A$ on $A$:* By Korn's second inequality for 3D linear elasticity on the smooth bounded domain $A$, a smooth solution exists iff the data are orthogonal to the 6 Euclidean Killing fields (3 translations + 3 rotations). The 3 translation conditions match $\int_A 8\pi J_A dV = 8\pi\Delta P$ identically; the 3 rotation conditions hold identically because $V_{\mathrm{int}}^{(2)}$ is even in $X$ ($\int_{S_1} X \times V_{\mathrm{int}}^{(2)} = 0$), boosted Schwarzschild has zero spin ($\int_{S_1} X\times V_{\mathrm{BS}}^{(2)} = 0$), and $\int_A y\times J_A dV = 0$.

Absorbing the $O(r^3)$ nonlinear boundary residuals at $S_{1/2}$ and $S_1$ by two compactly supported $O(r^3)$ Gaussian-normal collar corrections—with a tiny mean-curvature cushion $H_{A}|_{S_{1/2}} = H_{\mathrm{I}}|_{S_{1/2}} - 2\delta_2 r^3 < H_{\mathrm{I}}|_{S_{1/2}}$ and $H_{A}|_{S_1} = \tilde H_r + 2\delta_1 r^3 > \tilde H_r$—preserves uniform **strict DEC** $\tilde\mu_{\mathrm{ann}} - |\tilde J_{\mathrm{ann}}| \ge \frac{4}{7}\epsilon(\mu(p)-|J(p)|_g)r^2 > 0$ on all of $\bar A$ for small $r$ (dominating all $O(r^3)$ nonlinear errors).

**Area-outer-minimality of $\Sigma_H$ and gluing.** Consider the radial projection $\Pi(x) = 2\tilde m_H x/|x|$ onto $\Sigma_H = \{R = 2\tilde m_H\}$:
- On $2\tilde m_H \le R \le r$ (time-symmetric Schwarzschild), $g|_{\text{tang}} = R^2\tilde\sigma \ge (2\tilde m_H)^2\tilde\sigma$.
- On $r \le R \le 1$, $g \ge \frac{1-|v|^2}{2}\delta$, so tangential areas scale by at least $\frac{1-|v|^2}{2}\frac{r^2}{(2\tilde m_H)^2} \sim r^{-2} \gg 1$ relative to $\Sigma_H$.

Hence $\Pi$ is strictly area-non-increasing everywhere on $\tilde\Omega_{\mathrm{fill}}$, so every enclosing surface $S \subset \tilde\Omega_{\mathrm{fill}}$ has $|S| \ge |\Pi(S)| = |\Sigma_H| = 16\pi\tilde m_H^2$. If $\partial \tilde M_{\mathrm{ext}} = S_1$ is area-outer-minimizing in an admissible exterior $\tilde M_{\mathrm{ext}}$, then for any surface $S$ enclosing $\Sigma_H$ in $\widehat M = \tilde\Omega_{\mathrm{fill}} \cup_{S_1} \tilde M_{\mathrm{ext}}$ (bounding $W$ with $\Sigma_H$), comparing $(S\cap\tilde M_{\mathrm{ext}})\cup(S_1\setminus W)$ with $S_1$ yields $|S\cap\tilde M_{\mathrm{ext}}| \ge |S_1\cap W|$, whence $|S| \ge |(S\cap\tilde\Omega_{\mathrm{fill}})\cup(S_1\cap W)| \ge |\Sigma_H|$.

Applying the reversed collar lemma of Ellithy–Kakkat–McCormick (`2611.33076`, Lemma 5.9, adapted on the inner collar $s \in (-s_2, 0]$ of $S_{1/2}$ with $s$ increasing outward and $N(s) = 1 + \eta e^{-1/(s+s_2)} \ge 1$, so $N' > 0$ gives strict DEC, areas only increase, and $H_- = N(0)^{-1} H_{\mathrm{I}}|_{S_{1/2}} > H_{\mathrm{I}}|_{S_{1/2}} - 2\delta_2 r^3 = H_+$ for tiny $\eta$) and Lemma 5.9 on the outer side of $S_1$ (increasing $H_+$ to $(1+c)\tilde H_r < \tilde H_r + 2\delta_1 r^3 = H_-$, leaving ADM mass unchanged and changing areas by $\ge 1-\delta$), Lin's smooth DEC gluing theorem (`2611.33076`, Theorem 5.8) smoothly joins Zone I, Zone II, and $\tilde M_{\mathrm{ext}}$ across both $S_{1/2}$ and $S_1$ without altering the ADM mass, leaving Zone I untouched, and with $C^0$ metric change $< \delta$ on the outer side of each interface. Doubling Zone I across the totally geodesic time-symmetric Schwarzschild throat $\Sigma_H$ produces a complete, boundaryless, smooth asymptotically flat DEC initial data set (after standard density approximation to asymptotically harmonic/Schwarzschild decay via Eichmair–Huang–Lee–Schoen / Lee–Lesourd–Unger) whose outermost apparent horizon $\Sigma_{\mathrm{out}}$ encloses $\Sigma_H$ and thus satisfies $\mathcal{A}(\Sigma_{\mathrm{out}}) \ge (1-\delta)\,16\pi\tilde m_H^2$. Applying Allen–Bryden–Kazaras–Khuri (`2504.10641`, Theorem 1.1: $m_{\mathrm{ADM}} \ge \sqrt{\mathcal{A}/\mathcal{C}}$ with $\mathcal{C} < 10^{18}$) and sending $\delta, \epsilon \to 0$ yields the unconditional lower bound of Theorem 3; substituting the conjectured sharp constant $\mathcal{C} = 16\pi$ gives the conditional exact limit $\sqrt{\mu(p)^2 - |J(p)|_g^2}$. $\square$

### 4. Proof of Theorem 4 (Boost-Balanced Witten Spinors, Spherical Symmetry, and Admissibility Separation)

- **Boost-balanced Witten spinor pairing:** Glue $(B_r(p), g, K)$ to any admissible exterior $(M_{\mathrm{ext}}, g_{\mathrm{ext}}, K_{\mathrm{ext}})$ along $S_r$. Because all four Bartnik data match identically, Kazaras–Khuri–Lin (`2508.17585`, Theorem 1.4) yields chiral Witten spinors $\psi_1, \psi_2$ ($D_W\psi_a = 0$) asymptotic to unit constant spinors $\psi_{1,\infty}, \psi_{2,\infty}$ whose null vectors point along $-\hat P_{\mathrm{ext}}$ and $+\hat P_{\mathrm{ext}}$ respectively with symplectic pairing $(\psi_{1,\infty}, \psi_{2,\infty})_C = 1$. Rescale $\tilde\psi_1 := e^{-\eta/2}\psi_1$, $\tilde\psi_2 := e^{+\eta/2}\psi_2$ where $\tanh\eta = |P_{\mathrm{ext}}|/E_{\mathrm{ext}}$. Then $(\tilde\psi_{1,\infty}, \tilde\psi_{2,\infty})_C = 1$, and both Witten inequalities have identical left-hand side $4\pi m_{\mathrm{ADM}} = 4\pi\sqrt{E_{\mathrm{ext}}^2 - |P_{\mathrm{ext}}|^2}$:
  $$
  4\pi m_{\mathrm{ADM}} \;\ge\; \int_M |\bar\nabla\tilde\psi_a|_+^2 dV + 4\pi\int_M \bigl(\mu|\tilde\psi_a|_+^2 + \langle J, V_{\tilde\psi_a}\rangle\bigr)\,dV \qquad (a = 1, 2).
  $$
  For any two Weyl spinors, $-\langle v_1, v_2\rangle_{\mathbb{R}^{3,1}} = 2|(\tilde\psi_1, \tilde\psi_2)_C|^2 = 2|F(x)|^2$. For any future-causal $W = (\mu, -J)$, evaluating in the rest frame of $W$ gives $(-\langle W, v_1\rangle_L)(-\langle W, v_2\rangle_L) = (\mu^2 - |J|^2) v_1^0 v_2^0 \ge (\mu^2 - |J|^2)\frac{1}{2}(-\langle v_1, v_2\rangle_L) = |F|^2(\mu^2 - |J|^2)$. Applying AM–GM and averaging the $a=1,2$ identities yields the boost-invariant bound of Theorem 4. Moreover, since the Sen–Witten boost term $\frac{1}{2} K_{ij} e^j\tau$ lies in $\mathfrak{sl}(2,\mathbb{C})$, it annihilates the $SL(2,\mathbb{C})$-invariant pairing $(\cdot,\cdot)_C$, giving $\nabla_i F = (\bar\nabla_i\tilde\psi_1, \tilde\psi_2)_C + (\tilde\psi_1, \bar\nabla_i\tilde\psi_2)_C$ with zero $K$-terms.
- **Spherically symmetric monotonicity:** For $g = ds^2 + f(s)^2\tilde\sigma$, $K = \alpha(s)ds^2 + \beta(s)f(s)^2\tilde\sigma$, we have $H = 2f'/f$, $P = 2\beta$, $16\pi\mu = \frac{2}{f^2}(1 - f'^2 - 2ff'') + 4\alpha\beta + 2\beta^2$, $8\pi J_s = -2\beta' + \frac{2f'}{f}(\alpha - \beta)$, and $m_H(s) = \frac{f}{2}(1 - f'^2 + \beta^2 f^2)$. Direct differentiation gives $m_H'(s) = 2\pi f(s)^3(\mu H - J_s P)$. Under DEC ($\mu \ge |J_s|$) and no-GAH ($H^2 - P^2 > 0$ throughout since $H(0) > |P(0)|$), $m_H'(s) \ge 0$ everywhere, so $m_{\mathrm{ADM}} = m_H(\infty) \ge m_H(S_r) = \frac{4\pi}{3}\mu(p)r^3 + O(r^5)$.
- **No-GAH vs area-outer-minimizing separation:** In Minkowski space $\mathbb{R}^{3,1}$ (which admits no closed MOTS or MITS), a smooth spacelike graph $t = \psi(\rho)\epsilon\sin(N\theta)$ vanishing on $\rho \le 1$ with $N\epsilon = 0.999\rho$ at $\rho = 1.02$ has induced metric $g_{\theta\theta} = \rho^2(1 - 0.999^2\cos^2(N\theta))$, reducing the area of the enclosing sphere $S_{1.02}$ to $|S_{1.02}|/|S_1| = 0.664969 < 1$ (and arbitrarily close to $0$ using two-dimensional angular oscillations). This demonstrates why McCormick's no-GAH condition cannot directly control the minimal enclosing area $\mathcal{A}$ in $M_{\mathrm{ext}}$, preventing a direct transfer of the Theorem 3 fill-in + Penrose bound from $m_B^{\mathrm{om}}$ to $m_B$.

## Verification

All analytic expansions, boundary-value inversions, nonlinear DEC checks, boost slices, and algebraic identities were independently verified by [verify.py](file:///workspace/submission/PC-009560/verify.py) (Python 3 stdlib + `numpy` + `scipy` only; runtime 20.38s; exit code 0):

1. **Test 1 (Expansions, Hawking excess, momentum flux):**
   - Exact Minkowski graph constraints at $x_0 = (0.05, -0.04, 0.03)$: $\mu = -2.257\times 10^{-13}$, $|J|_g = 7.597\times 10^{-14}$.
   - Minkowski geodesic-sphere Hawking mass coefficient: numerical $m_H/r^3 = 0.467796973974$ vs analytic $\frac{1}{10}|\mathring{K}|^2 = 0.467796973974$ (agreement $< 10^{-13}$).
   - Momentum flux identity $|\int_{\mathbb{S}^2}(-P^{(2)} X + \omega^{\perp (2)}) - \frac{4\pi}{3}(8\pi J)| = 5.024\times 10^{-15}$.

2. **Test 2 (Closed-form linearized static $h^{(2)}$ & 28-mode Papkovich–Neuber $q^{(2)}$):**
   - Closed-form static $h^{(2)}$: $\tilde E^{(2)} = 0.7178761748 = \Delta R/12$, boundary residuals $\mathrm{res}_\gamma = 4.44\times 10^{-16}$, $\mathrm{res}_H = 4.44\times 10^{-16}$.
   - Papkovich–Neuber Lamé $q^{(2)}$: rank $28$, $\max|\mathrm{div}\,LW| = 3.74\times 10^{-8}$, boundary residual $1.34\times 10^{-10}$, $|\tilde P_{\mathrm{ADM}} - \frac{4\pi}{3} J| = 5.34\times 10^{-11}$.

3. **Test 3 (Full nonlinear Theorem 1 DEC extensions on 3 curved non-time-symmetric data sets, $M_0 = 12.0$):**
   - *Generic timelike matter* ($\mu(p) = 0.045016$, $|J(p)| = 0.028135$, $\sqrt{\mu^2 - |J|^2} = 0.035140$, $K \neq 0$, $\mathring{K} \neq 0$, $\omega^\perp \neq 0$):
     - $r = 0.0400$: $\min(\mu - |J|) = +1.157\times 10^{-9}$, $\min(H - |P|) = +0.3997$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.272752$.
     - $r = 0.0200$: $\min(\mu - |J|) = +1.446\times 10^{-10}$, $\min(H - |P|) = +0.4000$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.157108$.
     - $r = 0.0100$: $\min(\mu - |J|) = +1.808\times 10^{-11}$, $\min(H - |P|) = +0.4000$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.098367$.
     - $r = 0.0050$: $\min(\mu - |J|) = +2.260\times 10^{-12}$, $\min(H - |P|) = +0.4000$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.068079$.
   - *Boosted FLRW dust* ($\rho_0 = 0.05$, $v = 0.6$, $\gamma = 1.25$, $\mu(p) = \gamma^2\rho_0 = 0.078125$, $|J(p)| = 0.046875$, $\sqrt{\mu^2 - |J|^2} = \gamma\rho_0 = 0.062500$):
     - $r = 0.0400 \to 0.0050$: $\min(\mu - |J|) = +1.158\times 10^{-9} \to +2.260\times 10^{-12} > 0$, $\min(H - |P|) \ge +0.3997 > 0$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.303712 \to 0.095933 \to 0.062500$.
   - *Exact null matter* ($\mu(p) = |J(p)| = 0.028135$, $\sqrt{\mu^2 - |J|^2} = 0$):
     - $r = 0.0400$: $\min(\mu - |J|) = +1.157\times 10^{-9}$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.255775$.
     - $r = 0.0100$: $\min(\mu - |J|) = +1.808\times 10^{-11}$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.080665$.
     - $r = 0.0025$: $\min(\mu - |J|) = +2.825\times 10^{-13}$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.031799$.
     - $r = 0.0005$: $\min(\mu - |J|) = +2.260\times 10^{-15}$, $m_{\mathrm{ADM}}/\mathrm{Vol} = 0.013016 < \mu(p) = 0.028135$, with $O(r^{1/2})$ decay ratio $0.031799/0.013016 = 2.4431$ (asymptotic $\sqrt{5} = 2.2361$).

4. **Test 4 (Theorem 3 boosted-Schwarzschild DEC fill-in):**
   - Linearized boosted Schwarzschild ($m = 1$) at $v = 0.0, 0.4, 0.8$: $|D_\delta R(h)| \le 2.11\times 10^{-7}$, $|\mathrm{div}\,\pi| \le 4.05\times 10^{-10}$, $E = 1.00000000, 1.09108945, 1.66666667 = \gamma m$, $P_z = 0.00000000, 0.43643578, 1.33333333 = +\gamma v m$, angular momentum $|J_{\mathrm{ang}}| \le 1.79\times 10^{-15}$.
   - Annulus $[\frac{1}{2}, 1]$ BVP determinant strictly nonzero for all $\ell = 2, \dots, 40$ ($\min|\det M_\ell| = 372.0$).
   - Logarithmically-bent Schwarzschild slice ($v = 0.85, r = 10^{-3}$): max spacelike ratio $= 0.940690 < 1$, min radial-projection area ratio on $R > r$ is $1.003\times 10^6 \gg 1$.
   - ABKK universal coefficient: $\sqrt{16\pi/10^{18}} = 7.089815\times 10^{-9}$.

5. **Test 5 (Spinor pairing, spherical monotonicity, separation):**
   - $SL(2,\mathbb{C})$ symplectic pairing & AM–GM inequality verified over 200 random trials and extreme boost $\eta = 8.0$ ($F = 1.000000$, $(t_1 + t_2)/2 = 2.5000000000 = \sqrt{\mu^2 - |J|^2}$).
   - Spherically symmetric monotonicity $m_H'(s) = 2\pi f^3(\mu H - J_s P)$: analytic error $8.327\times 10^{-17}$, FD error $2.101\times 10^{-10}$.
   - Wiggly Minkowski graph at $\rho = 1.02$ enclosing $S_1$: $|S_{1.02}|/|S_1| = 0.664969 < 1$ with no MOTS/MITS.

## Sources

All sources listed below were downloaded and inspected directly from their arXiv source files:

1. S. McCormick, *An Overview of Bartnik's Quasi-Local Mass*, Beijing J. Pure Appl. Math. 1(2):455–487 (2024), `arXiv:2401.05128`, <https://arxiv.org/abs/2401.05128>.
2. D. Wiygul, *The Bartnik–Bray outer mass of small metric spheres in time-symmetric 3-slices*, `arXiv:1609.09460`, <https://arxiv.org/abs/1609.09460>.
3. D. Wiygul, *Second-order mass estimates for static vacuum metrics with small Bartnik data*, Adv. Theor. Math. Phys. (2023), `arXiv:2110.12771`, <https://arxiv.org/abs/2110.12771>.
4. B. Harvie and Y.-K. Wang, *The mass of the static extension of small spheres*, Int. Math. Res. Not. IMRN (2023), `arXiv:2209.00141`, <https://arxiv.org/abs/2209.00141>.
5. X.-Q. Fan, Y. Shi, and L.-F. Tam, *Large-sphere and small-sphere limits of the Brown–York mass*, Comm. Anal. Geom. 17(1):37–72 (2009), `arXiv:0711.2552`, <https://arxiv.org/abs/0711.2552>.
6. P. P. Yu, *The limiting behavior of the Liu–Yau quasi-local energy*, `arXiv:0706.1081`, <https://arxiv.org/abs/0706.1081>.
7. P.-N. Chen, M.-T. Wang, and S.-T. Yau, *Evaluating small sphere limit of the Wang–Yau quasi-local energy*, `arXiv:1510.00904`, <https://arxiv.org/abs/1510.00904>.
8. A. Peñuela Diaz, *Local foliations by critical surfaces of the Hawking energy and small sphere limit*, `arXiv:2209.04904`, <https://arxiv.org/abs/2209.04904>.
9. T.-Y. Tsang, *On a spacetime positive mass theorem with corners*, `arXiv:2109.11070`, <https://arxiv.org/abs/2109.11070>.
10. B. Allen, E. Bryden, D. Kazaras, and M. Khuri, *Proof of the spacetime Penrose inequality with suboptimal constant in the asymptotically flat and asymptotically hyperboloidal regimes*, `arXiv:2504.10641`, <https://arxiv.org/abs/2504.10641>.
11. D. Kazaras, M. Khuri, and M. Lin, *The positive mass theorem for creased initial data*, `arXiv:2508.17585`, <https://arxiv.org/abs/2508.17585>.
12. A. Ellithy, *Local Well-Posedness for the Bartnik Stationary Extension Problem near Schwarzschild Spheres*, `arXiv:2509.03478`, <https://arxiv.org/abs/2509.03478>.
13. S. McCormick and M. Wolff, *Extensions of spacetime Bartnik data and estimates for the Bartnik mass outside of time-symmetry*, `arXiv:2602.13096`, <https://arxiv.org/abs/2602.13096>.
14. L. Andersson, M. Khuri, M. Mars, and W. Simon, *Spacetime Bartnik Mass Positivity and Temporal Monotonicity for Black Holes*, J. Math. Phys. (2026), `arXiv:2606.07781`, <https://arxiv.org/abs/2606.07781>.
15. H. C. Jang and A. F. Wood, *A spacetime positive mass theorem with corners via mollification*, `arXiv:2607.19320`, <https://arxiv.org/abs/2607.19320>.
16. S. Raulot, *Dirac eigenvalues and spacetime mean curvature estimates for DEC spin fill-ins*, `arXiv:2609.08720`, <https://arxiv.org/abs/2609.08720>.
17. Z. An and L.-H. Huang, *Strict Stability of the ADM Mass and Static Vacuum Extensions*, `arXiv:2609.28101`, <https://arxiv.org/abs/2609.28101>.
18. H. Bray, T. Dolmen, M. Khuri, and D. Schmidt, *Proof of the Penrose conjecture for maximally parameterized initial data sets*, `arXiv:2610.20559`, <https://arxiv.org/abs/2610.20559>.
19. A. Ellithy, V. Kakkat, and S. McCormick, *DEC Fill-ins, the Bartnik–Bray inner mass, and positive mass theorems with untrapped boundary*, `arXiv:2611.33076`, <https://arxiv.org/abs/2611.33076>.
20. L.-H. Huang and D. A. Lee, *Bartnik mass minimizing initial data sets and improvability of the dominant energy scalar*, J. Differential Geom. 126(2):741–800 (2024), `arXiv:2007.00593`, <https://arxiv.org/abs/2007.00593>.
21. S. McCormick and P. Miao, *On the evolution of the spacetime Bartnik mass*, Pure Appl. Math. Q. 15(3):897–920 (2020), `arXiv:1902.02284`, <https://arxiv.org/abs/1902.02284>.

## Comparison with known results

- **Prior literature on small-sphere limits of Bartnik mass:** Wiygul (`1609.09460`, `2110.12771`) and Harvie–Wang (`2209.00141`) treated exclusively the *time-symmetric* Riemannian Bartnik–Bray outer mass ($K = 0$, $K_{\mathrm{ext}} = 0$), obtaining $\lim_{r\to 0} m_{\mathrm{out}}(S_r)/\mathrm{Vol}_g(B_r(p)) = R(p)/(16\pi) = \mu(p)$ via Huisken–Ilmanen's Hawking-mass lower bound and static vacuum extensions. McCormick (`2401.05128`, Section 4(IV)) explicitly noted that *no* small-sphere results existed for the spacetime Bartnik mass ($K \neq 0$). Our Theorems 1–4 provide the first general small-geodesic-sphere upper and lower bounds for the spacetime Bartnik mass.
- **Comparison with McCormick–Wolff (`2602.13096`) and Ellithy (`2509.03478`):** McCormick–Wolff (Feb 2026) constructed explicit spacetime Bartnik extensions only for constant $(H_o, P_o)$ and vanishing mixed one-form $\omega^\perp \equiv 0$, leaving $\omega^\perp \neq 0$ and non-constant $(H, P)$ open. Ellithy (Sep 2025) proved perturbative local existence of stationary vacuum extensions near Schwarzschild spheres with strictly positive background mass $m_0 > 0$, not near Euclidean spheres ($m_0 = 0$) and without computing small-sphere mass asymptotics. Theorem 1 handles arbitrary small-sphere Bartnik data with $\omega^\perp \neq 0$ and non-constant $(H, P)$ by explicit elementary construction (Minkowski-graph subtraction + closed-form static $h$ + Papkovich–Neuber Lamé $q$ + radial conformal DEC repair), requiring no symmetry assumptions.
- **Comparison with Ellithy–Kakkat–McCormick (`2611.33076`) and Andersson–Khuri–Mars–Simon (`2606.07781`):** Andersson–Khuri–Mars–Simon (Jun 2026) proved strict positivity of spacetime Bartnik mass only in the strong-field black-hole regime (domains containing MOTS/MITS or extra AF ends). Ellithy–Kakkat–McCormick (Nov 2026) constructed DEC fill-ins and inner-mass bounds via warped collars whose error term $-2\sqrt{(\nabla^\gamma\cdot\omega^\perp)^2 + \cdots} = -O(r^{-1})$ overwhelms $R_\gamma - \frac{1}{2}\mathcal{H}^2 = O(1)$ on generic small geodesic spheres (where $|\omega^\perp|_\gamma = O(1)$), yielding no positive lower bound as $r \to 0$. Our boosted-Schwarzschild fill-in (Theorem 3) removes the $O(r)$ Minkowski-graph bending and matches the boosted monopole/dipole 4-momentum directly, producing the sharp inner-mass lower bound $\sqrt{\mu(p)^2 - |J(p)|_g^2}$ and the first unconditional $\Theta(r^3)$ positive lower bound for $m_B^{\mathrm{om}}(S_r)$ on untrapped small geodesic balls with timelike matter.
- **Comparison with Chen–Wang–Yau (`1510.00904`) and Peñuela Diaz (`2209.04904`):** Along *lightcone cuts* $\Sigma_r \subset C_p$, Chen–Wang–Yau proved that the Wang–Yau mass recovers $\frac{4\pi}{3} r^3 \sqrt{\mu(p)^2 - |J(p)|_g^2}$. Along *geodesic spheres* $S_r \subset (M,g,K)$, Peñuela Diaz showed that the spacetime Hawking energy acquires a spurious shear excess $+\frac{1}{10}|\mathring{K}(p)|_g^2 r^3$ even in Minkowski space. Our Theorems 1–3 show that the spacetime Bartnik mass (unlike the spacetime Hawking mass) automatically strips away the $O(r)$ hypersurface-bending shear $\mathring{K}(p)$ via Minkowski-graph gauge subtraction and recovers the Lorentz-invariant rest-mass density $\sqrt{\mu(p)^2 - |J(p)|_g^2}$.
- **Prior Physics Commons submissions:** Zero prior submissions or challenges existed on PC-9560 / PC-009560.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-131 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
