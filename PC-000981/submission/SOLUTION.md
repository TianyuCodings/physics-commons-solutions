## Result

We prove a purely analytical, computer-assistance-free nonlinear scattering and accretion theorem (**Theorem 1**) for the exact four-dimensional spherically symmetric Einstein–massless-scalar equations ($R_{\mu\nu} = 2\partial_\mu\phi\,\partial_\nu\phi$, $\Box_g\phi = 0$, units $4\pi G = 1$) when an **arbitrarily strong** smooth dispersive exterior scalar wave impinges on a tiny Schwarzschild vacuum seed black hole of mass $M_0 \downarrow 0$, together with a rigorous **late-outgoing-cone gluing corollary** (**Corollary 2**) extending this $O(M_0^2)$ accretion law to dynamical core-formed Choptuik black holes from `#8444` when the exterior pulse is superposed on a sufficiently late ($p$-dependent) outgoing null cone:

1. **Exact Nonlinear $O(M_0^2)$ Accretion Law on Exact Vacuum Seeds for Arbitrarily Strong Dispersive Exteriors (Theorem 1):**
   Let an exterior scalar wave—prescribed either as smooth compactly supported incoming radiation $c(v) \in C_c^\infty((v_1, v_2))$ from past null infinity $\mathcal{I}^-$ impinging on an exact Schwarzschild vacuum seed black hole of mass $M_0 > 0$ on $v \le v_1$, or equivalently as smooth compactly supported characteristic data $\phi_{\mathrm{ext}} \in C_c^\infty((R_1, R_2))$ ($0 < R_1 < R_2 < \infty$) on an initial outgoing null cone $u = u_0$ outside a vacuum seed black hole ($m = M_0$, $\phi = 0$ on $r \le R_1$)—satisfy the **Dispersive Exterior Hypothesis ($\mathcal{D}$)**: its regular-center ($M_0 = 0$) nonlinear Einstein–scalar evolution $(\phi_0, g_0, m_0)$ is globally smooth on $J^+(u_0)$ (no trapped surfaces, $y_0 > 0$) and enters the analytical small-data dispersal regime $\sup_r (r + L_0)|h_{0,r}^{\mathrm{out}}(U_0, r)| \le \frac{1}{4}$, $\sup_r (r + L_0)^2 |h_{0,r}^{\mathrm{out}}(U_0, r)| < \infty$ at some finite retarded time $U_0$. Notice that ($\mathcal{D}$) places **no smallness restriction** on the exterior pulse during its strong-field evolution ($r|h_r|$ may exceed `#8444`'s weak-exterior ceiling $0.18$ by orders of magnitude, $\max(2m_0/r) \in (0, 1)$ may be arbitrarily close to $1$, and the central gravitational redshift $g_0(v, 0) \in (0, 1]$ may be arbitrarily deep).

   Then for all sufficiently small $M_0 > 0$, the maximal development has a complete future null infinity $\mathcal{I}^+$, a non-empty event horizon $\mathcal{H}^+$, and final Bondi mass $M_f(M_0) = \lim_{u \to u_+} m(u, \infty)$ obeying the exact asymptotic law
   $$M_f(M_0) = M_0 + 4 I_{\mathrm{ext}}\, M_0^2 + o(M_0^2) \qquad (M_0 \downarrow 0),$$
   where the **exact nonlinear accretion coefficient** is
   $$I_{\mathrm{ext}} := \int_{-\infty}^{\infty} \big(\partial_t \phi_0(t, 0)\big)^2\,dt = \int_{v_1}^{\infty} \frac{\big(\partial_v \phi_0(v, 0)\big)^2}{g_0(v, 0)}\,dv \in (0, \infty),$$
   evaluated in the central proper time $t$ ($dt = g_0(v, 0)\,dv$) of the **exact nonlinear** $M_0 = 0$ dispersive spacetime (with exact cancellation of the central redshift factor $g_0(v, 0)$ between $dM_{\mathrm{AH}}/dv = 4 M_{\mathrm{AH}}^2 (\partial_v\phi)^2 / g$ and $dt = g_0\,dv$).

2. **Sharp Inner-Region Horizon Evolution & Universal Logarithmic Horizon Shift (Theorem 1(b)):**
   On every compact advanced-time interval $[v_1, V_1]$ in horizon-penetrating ingoing Eddington–Finkelstein coordinates $ds^2 = -g^2 y\,dv^2 + 2g\,dv\,dr + r^2 d\Omega^2$ ($y = 1 - 2m/r$),
   $$M_{\mathrm{AH}}(v) = M_0 + 4 M_0^2 \int_{v_1}^v \frac{\big(\partial_v \phi_0(v', 0)\big)^2}{g_0(v', 0)}\,dv' + O_{V_1}\!\big(M_0^{5/2}\big),$$
   and the horizon scalar field exhibits the universal logarithmic Shapiro-matching shift
   $$\phi\big(v, r_{\mathrm{AH}}(v)\big) = \phi_0(v, 0) + 2 M_0 \dot{a}(v) \ln\!\left(\frac{1}{M_0}\right) + O_{V_1}(M_0), \qquad \dot{a}(v) := \frac{\partial_v \phi_0(v, 0)}{g_0(v, 0)} = \partial_t \phi_0(t, 0).$$
   The matched inner profile also predicts $\tilde{\Psi}(v, r_{\mathrm{AH}}(v)) = r\partial_r\phi|_v = -4 M_0 \dot{a}(v) + o(M_0)$ (derived in the quasi-static boundary layer and numerically verified to $< 0.2\%$ at $M_0 = 10^{-4}$).

3. **Late-Outgoing-Cone Gluing onto Dynamical Choptuik Core Black Holes (Corollary 2, Repaired on a Domain-of-Dependence Characteristic Hypersurface):**
   Let $p \mapsto D_p \in \mathcal{D}$ be any $C^1$ one-parameter family of smooth, spherically symmetric, compactly supported (Schwarzschild outside a ball $B_R$) Cauchy data crossing the Choptuik threshold transversally at $p_*$ as in `#8444` Corollary 8 and Theorem 9, whose supercritical members ($p > p_*$) form black holes $\mathcal{M}_{\mathrm{core}}(p)$ with final Bondi mass $M_0(p) \downarrow 0$ obeying $\ln M_0(p) = \gamma \ln|p - p_*| + c + \varpi_f(\ln|p - p_*| + c') + o(1)$. Fix any smooth compactly supported dispersive exterior profile $\phi_{\mathrm{ext}} \in C_c^\infty((R_1, R_2))$ satisfying ($\mathcal{D}$) and set $r_* := R_1/2$.

   For each $p > p_*$ sufficiently close to $p_*$, choose a sufficiently late **$p$-dependent** advanced time $v_1(p)$ and the unique outgoing null cone $\mathcal{C}_{u_T(p)} = \{u = u_T(p),\, r \ge r_*\}$ of $\mathcal{M}_{\mathrm{core}}(p)$ passing through $(v_1(p), r_*)$ (so $u_T(p) \uparrow u_+^{\mathrm{core}}(p)$ as $v_1(p) \to \infty$), and form the characteristic initial hypersurface
   $$\Sigma_{u_T(p), v_1(p)} := \mathcal{N}_{\mathrm{in}}(p) \cup \mathcal{C}_{u_T(p)}, \qquad \mathcal{N}_{\mathrm{in}}(p) := \big\{v = v_1(p),\; r \in [r_{\mathcal{H}^+_{\mathrm{core}}}(v_1(p)),\, r_*]\big\}.$$
   Superposing $\phi_{\mathrm{ext}}(r)$ onto $\mathcal{C}_{u_T(p)}$ while leaving the compact inner segment $\mathcal{N}_{\mathrm{in}}(p)$ unchanged ($\phi|_{\mathcal{N}_{\mathrm{in}}} = \phi_{\mathrm{core}}(v_1(p), r)$, $\phi|_{\mathcal{C}_{u_T}} = \phi_{\mathrm{core}}(u_T(p), r) + \phi_{\mathrm{ext}}(r)$)—so that, by domain of dependence, all early outgoing radiation emitted by the core at $u < u_T(p)$ lies strictly outside $D^+(\Sigma_{u_T(p), v_1(p)})$—yields a maximal future development in $D^+(\Sigma_{u_T(p), v_1(p)})$ with complete $\mathcal{I}^+$, an event horizon $\mathcal{H}^+$, and final Bondi mass $M_f(p)$ satisfying
   $$M_f(p) = M_0(p) + 4 I_{\mathrm{ext}}\, M_0(p)^2 + o\!\big(M_0(p)^2\big) \qquad (p \downarrow p_*),$$
   and hence
   $$\ln M_f(p) = \gamma \ln|p - p_*| + c + \varpi_f\!\big(\ln|p - p_*| + c'\big) + 4 I_{\mathrm{ext}} M_0(p) + o\!\big(M_0(p)\big) + o(1).$$
   In this $p$-dependent late-cone sequence, $M_f(p) \to 0$, $(\gamma, \varpi_f)$ are unchanged, and the $4 I_{\mathrm{ext}} M_0(p) = O(|p - p_*|^\gamma)$ ($\gamma \approx 0.374$) accretion correction is strictly subdominant to `#8444` Theorem 10's interior Floquet correction $O(|p - p_*|^\beta)$ ($\beta \approx 0.335$).

4. **Explicit Scope Limitation & Distinction Between Proved Theorems and Numerical Evidence:**
   - **What is NOT proved here:** Theorem 1 assumes a fixed wave impinging on an exact Schwarzschild vacuum seed with $M_0 \downarrow 0$, and Corollary 2 requires a $p$-dependent late-cone gluing time $v_1(p)$ (equivalently $u_T(p) \uparrow u_+^{\mathrm{core}}(p)$), so **neither Theorem 1 nor Corollary 2 covers a fixed one-parameter family of global initial data with a fixed pulse delay**. Accordingly, this work does **not** prove the absence of a Bondi mass gap for fixed one-parameter families with strong exteriors ($r|h_r| \ge 0.18$) and does **not** resolve the fixed-family mass-gap / Fig. 5 question of Gundlach–Hilditch–Martín-García (`arXiv:2507.07636`, Sec. III.D) and Pürrer–Husa–Aichelburg (`gr-qc/0411078`).
   - **Heuristic nonlinear amplification scale & numerical evidence:** In the vacuum-seed problem of Theorem 1, the leading horizon ODE $dM/dt \approx 4(\partial_t\phi_0)^2 M^2$ identifies a finite-$M_0$ Riccati amplification scale $M_{\mathrm{cat}} := (4 I_{\mathrm{ext}})^{-1}$ separating strong finite-$M_0$ amplification ($M_0 \gtrsim M_{\mathrm{cat}}$) from the proved asymptotic $O(M_0^2)$ regime ($M_0 \ll M_{\mathrm{cat}}$). In `verify.py`, Suites 1–2 verify all exact PDE identities (including the Corollary 2 outgoing-cone generalizations) and all purely analytical contraction constants; Suites 3–4 numerically confirm Theorem 1 across three strongly nonlinear vacuum-seed families ($r|h_r| \in [12.4, 17.4]$, $4 I_{\mathrm{ext}}/4 I_{\mathrm{lin}} \in [4.2\times, 10.6\times]$); Suite 5A directly contrasts the persistent $O(1)$ outgoing radiation on the full slice $v = v_1$ against the rapid decay on the compact segment $\mathcal{N}_{\mathrm{in}}$ of Corollary 2; and Suite 5B provides **numerical evidence only** for one fixed-delay two-pulse Choptuik family, reporting the **finite-time apparent-horizon mass $M_{\mathrm{AH}}(v = 4)$** on $r \le 3.2$ (not the final Bondi mass).

## Claim

partial result

## Which open part

This work establishes a rigorous analytical partial result on **strong-exterior nonlinear accretion onto tiny black holes** motivated by the open strong-exterior regime flagged in both the 2025 Living Review (`arXiv:2507.07636`, Sec. III.D & Fig. 5) and accepted Physics Commons solution `#8444` (Theorem 9, Remark 2):

- **What `#8444` established and left open:** Closed accepted submission `#8444` proved local Choptuik threshold universality, single-mode instability, naked singularities on the threshold, and the universal final Bondi mass law $\ln M_f(p) = \gamma\ln|p - p_*| + c + \varpi_f(\ln|p-p_*|+c') + o(1)$ (with no Bondi mass gap) for the weak-exterior open class $\mathcal{U}_{\mathrm{AF}}$ satisfying the global exterior bound $r|h_r| < 0.18$ for all $r \ge x_b$. In Theorem 9, Remark 2 (`proof.md`, §9.7), `#8444` explicitly notes:
  > *"For data which do not satisfy $r|h_r|<0.18$ outside, e.g. with a second, strong ingoing pulse, a mass gap is of course not excluded."*
- **What `arXiv:2507.07636` & `gr-qc/0411078` highlighted:** Sec. III.D and Fig. 5 of Gundlach–Hilditch–Martín-García (`arXiv:2507.07636`), following Pürrer–Husa–Aichelburg (`gr-qc/0411078`), discuss whether secondary exterior scalar radiation falling onto a tiny near-critical black hole produces an approximately $p$-independent final Bondi mass $m_2$ (in contrast to the numerical observations of Crespo–de Oliveira–Winicour, `arXiv:1910.03439`).
- **What is proved here (and what remains open):**
  1. **Theorem 1** proves **purely analytically** (without computer-assisted bounds) the exact nonlinear $O(M_0^2)$ final Bondi mass accretion law $M_f(M_0) = M_0 + 4 I_{\mathrm{ext}} M_0^2 + o(M_0^2)$ and near-horizon $2 M_0 \dot{a}\ln(1/M_0)$ scalar shift when an **arbitrarily strong** dispersive exterior wave (satisfying ($\mathcal{D}$), violating $r|h_r| < 0.18$ by arbitrary factors, with arbitrary $\max(2m_0/r) \in (0, 1)$ and central redshift $g_0(v, 0) \in (0, 1]$) scatters off an **exact Schwarzschild vacuum seed** of mass $M_0 \downarrow 0$.
  2. **Corollary 2** rigorously extends this exact $O(M_0^2)$ accretion law from vacuum seeds to dynamical core-formed Choptuik black holes of `#8444` Corollary 8 & Theorem 9 by posing the glued exterior pulse on a **late outgoing null cone $\mathcal{C}_{u_T(p)}$** joined to a compact ingoing segment $\mathcal{N}_{\mathrm{in}}(p) = \{v = v_1(p),\, r \in [r_{\mathcal{H}^+_{\mathrm{core}}}(v_1(p)),\, r_*]\}$—strictly excluding earlier core outgoing radiation by domain of dependence—for a **$p$-dependent** gluing time $v_1(p)$ ($u_T(p) \uparrow u_+^{\mathrm{core}}(p)$).
  3. **What remains open:** Because Theorem 1 uses exact vacuum seeds and Corollary 2 requires a $p$-dependent late-cone gluing time $v_1(p)$, establishing the final Bondi mass asymptotics (and proving or disproving a Bondi mass gap) for a **fixed one-parameter family** of initial data with a strong exterior ($r|h_r| \ge 0.18$, e.g. a strong second pulse at fixed delay) remains an open problem. Our two-pulse evolutions in Suite 5B provide finite-time numerical evidence ($M_{\mathrm{AH}}(v = 4)$) only, not a proof for fixed one-parameter families.

## Derivation

### 1. Exact 4D Einstein–Scalar Equations and Core Identities `(I1)`–`(I5)`

We work in four-dimensional spherically symmetric spacetime with horizon-penetrating ingoing Eddington–Finkelstein coordinates $(v, r, \theta, \varphi)$ and units $4\pi G = 1$:
$$ds^2 = -g(v, r)^2 y(v, r)\, dv^2 + 2 g(v, r)\, dv\, dr + r^2 (d\theta^2 + \sin^2\theta\, d\varphi^2), \qquad y := 1 - \frac{2m(v, r)}{r},$$
where $m(v, r)$ is the Hawking mass and $g > 0$. The outer boundary is $r = r_{\mathrm{init}}(v)$:
- In the **$\mathcal{I}^-$ scattering formulation**, $r_{\mathrm{init}}(v) = \infty$, $g(v, \infty) \equiv 1$, and incoming radiation is prescribed by $c(v) = \lim_{r\to\infty} r\phi(v, r) \in C_c^\infty((v_1, v_2))$.
- In the **outgoing-cone characteristic formulation** on an initial outgoing null cone $u = u_0$ (or a late outgoing cone $\mathcal{C}_{u_T}$ in Corollary 2), $r = r_{\mathrm{init}}(v)$ satisfies $\dot{r}_{\mathrm{init}}(v) = \frac{1}{2} g(v, r_{\mathrm{init}}(v))\, y(v, r_{\mathrm{init}}(v))$. Parametrizing $v$ along the cone by $dv|_{u_0} = \frac{2\,dr}{y_0(u_0, r)}$ (where $y_0$ is the $M_0 = 0$ background) makes $r_{\mathrm{init}}(v) \equiv r_{\mathrm{init},0}(v)$ identical for all $M_0 \ge 0$, with boundary gauge value $g(v, r_{\mathrm{init}}(v)) = y_0(u_0, r_{\mathrm{init}}(v)) / y(u_0, r_{\mathrm{init}}(v))$.

Define the areal scalar variable $w := r\phi$ and the dimensionless ingoing radial derivative $\tilde{\Psi} := r\partial_r\phi|_v = w_r - \frac{w}{r}$. Direct computation of the 4D Ricci tensor and d'Alembertian (verified from the 4D metric tensor to $3.3\times 10^{-16}$ in Suite 1 `(I1)`) shows that $R_{\mu\nu} = 2\partial_\mu\phi\,\partial_\nu\phi$ and $\Box_g\phi = 0$ are equivalent to:
$$\text{(I1)} \qquad \begin{aligned}
\partial_r \ln g &= \frac{\tilde{\Psi}^2}{r}, \qquad \partial_r(2m) = y\tilde{\Psi}^2 \iff \partial_r(g\cdot 2m) = g\tilde{\Psi}^2, \qquad \partial_r(g y) = \frac{2gm}{r^2}, \\
\partial_v(2m) &= \frac{2}{g} w_v^2 + 2 y \tilde{\Psi} w_v, \\
\mathcal{L}[w] &:= \partial_r\!\left(w_v + \frac{1}{2} g y w_r\right) - \frac{gm}{r^3} w = 0, \qquad \text{with } g r^2 \Box_g \psi = 2 r\,\mathcal{L}[r\psi].
\end{aligned}$$

**Immediate Exact Horizon & Outgoing-Cone Mass-Growth Laws:**
- Along the apparent horizon $r = r_{\mathrm{AH}}(v)$ where $y(v, r_{\mathrm{AH}}(v)) = 0$ ($r_{\mathrm{AH}} = 2 M_{\mathrm{AH}}$), we have $\partial_r(2m) = y\tilde{\Psi}^2 = 0$, so
  $$\frac{d M_{\mathrm{AH}}}{dv} = \frac{1}{2}\partial_v(2m)\Big|_{r = r_{\mathrm{AH}}} = \frac{w_v(v, r_{\mathrm{AH}})^2}{g(v, r_{\mathrm{AH}})} = \frac{4 M_{\mathrm{AH}}(v)^2}{g(v, r_{\mathrm{AH}})}\,\phi_v\big(v, r_{\mathrm{AH}}(v)\big)^2.$$
- Along any **outgoing null cone** $u = u_{\mathrm{in}}$ with $\dot{r}_{\mathrm{in}}(v) = \frac{1}{2} g y$, combining $\partial_v(2m)$ and $\partial_r(2m)$ yields the exact perfect-square mass-growth identity and radius-mass gap law ($\Delta := r_{\mathrm{in}} - 2 M_{\mathrm{in}} = r_{\mathrm{in}} y$, verified to 2nd-order convergence in Suite 1):
  $$\text{(I1c)} \qquad \frac{d M_{\mathrm{in}}}{dv}\Big|_{u_{\mathrm{in}}} = \frac{1}{g}\!\left(w_v + \frac{1}{2} g y\,\tilde{\Psi}\right)^2, \qquad \frac{d\Delta}{dv}\Big|_{u_{\mathrm{in}}} = \frac{g}{2 r_{\mathrm{in}}}\,\Delta - \frac{2}{g}\!\left(w_v + \frac{1}{2} g y\,\tilde{\Psi}\right)^2.$$
  Notice that when $y = 0$, `(I1c)` reduces continuously and identically to the apparent-horizon law above. Moreover, in the central proper time $dt = g_0(v, 0)\,dv$ of the $M_0 = 0$ background, $g(v, r_{\mathrm{AH}}) \approx g_0(v, 0)$ and $\phi_v(v, r_{\mathrm{AH}}) \approx g_0(v, 0)\,\partial_t\phi_0(t, 0)$, so the two factors of $g_0(v, 0)$ cancel identically: $dM_{\mathrm{AH}}/dt \approx 4 M_{\mathrm{AH}}^2 (\partial_t\phi_0(t, 0))^2$.

We next record four exact differential/integral identities valid on any domain $[r_{\mathrm{low}}(v), r_{\mathrm{init}}(v)]$ (all verified in Suite 1):

- **Identity (I2) (Exact 3-line Kodama Energy Identity):** For **any** smooth functions $(g, y, \psi)$ (without imposing Einstein's equations),
  $$\partial_v\!\left(\frac{1}{2} g y (r\psi_r)^2\right) - \partial_r\!\left((r\psi_v)^2 + g y (r\psi_v)(r\psi_r)\right) = -g r^2 \psi_v \Box_g\psi + \frac{1}{2}(g y)_v (r\psi_r)^2.$$
  For $u = r\psi$ solving $\mathcal{L}[u] = F$ ($\delta\Psi := r\psi_r = u_r - u/r$), integrating over $[r_{\mathrm{low}}(v), r_{\mathrm{init}}(v)]$ yields $-2 u_v F$ for the bulk forcing, and exact perfect-square boundary fluxes:
  - at the lower boundary $r = r_{\mathrm{low}}(v)$: if $r_{\mathrm{low}}(v) = r_{\mathrm{AH}}(v)$ ($y = 0$), the flux on the left-hand side is $+u_v(v, r_{\mathrm{AH}})^2 \ge 0$; if $r_{\mathrm{low}}(v) = r_{\mathrm{in}}(v)$ is an outgoing null cone ($\dot{r}_{\mathrm{in}} = \frac{1}{2} g y$), the flux on the left-hand side is $+\big(u_v + \frac{1}{2} g y\,\delta\Psi\big)^2\big|_{r_{\mathrm{in}}} \ge 0$ (matching the exact square in `(I1c)` and reducing continuously to $+u_v^2$ when $y = 0$);
  - at the upper boundary $r = r_{\mathrm{init}}(v)$ (an outgoing null cone $\dot{r}_{\mathrm{init}} = \frac{1}{2} g y$, or $r_{\mathrm{init}} = \infty$): the flux on the right-hand side is $+\big(u_v + \frac{1}{2} g y\,\delta\Psi\big)^2\big|_{r_{\mathrm{init}}} = \big(\frac{1}{2} g y\,\delta\Psi^{\mathrm{out}}\big)^2\big|_{r_{\mathrm{init}}}$, which vanishes identically when $\delta\Psi^{\mathrm{out}}|_{u_0} = 0$ (Theorem 1) and integrates over $v$ to $\int \frac{1}{2} g y (\delta\Psi^{\mathrm{out}})^2 dr$ along $\mathcal{C}_{u_T}$ (Corollary 2).

- **Identity (I3) (Exact $w_v$ Representation and Exact $O(1/r)$ Cancellation in $(gy)_v$):** Integrating $\mathcal{L}[w] = 0$ from $r$ to $r_{\mathrm{init}}(v)$ using $\frac{gm}{r^3} w = \partial_r(\frac{1}{2} gy \phi) - \frac{1}{2} gy \frac{\tilde{\Psi}}{r}$ yields:
  $$\text{(I3a)} \qquad w_v = -\frac{1}{2} g y \tilde{\Psi} + \widetilde{\mathcal{R}}, \qquad \widetilde{\mathcal{R}}(v, r) := \tilde{c}(v) + \frac{1}{2}\int_r^{r_{\mathrm{init}}(v)} g y \frac{\tilde{\Psi}}{r'}\,dr',$$
  where $\tilde{c}(v) := \big(w_v + \frac{1}{2} g y\,\tilde{\Psi}\big)\big|_{r_{\mathrm{init}}(v)}$ equals $c'(v)$ in the $\mathcal{I}^-$ formulation or $\frac{1}{2} g y\,\Psi^{\mathrm{out}}|_{u_0}$ on an outgoing cone $u = u_0$. Substituting `(I3a)` into $g y_v = -\frac{2}{r} w_v^2 - \frac{2gy}{r}\tilde{\Psi} w_v$ gives $g y_v = -\frac{2}{r}\widetilde{\mathcal{R}}^2 + \frac{1}{2r}(gy)^2\tilde{\Psi}^2$. Differentiating $\ln g(v, r) = \ln g(v, r_{\mathrm{init}}(v)) - \int_r^{r_{\mathrm{init}}(v)} \tilde{\Psi}^2\,dr'/r'$ via `(I4)` below and integrating $-\frac{1}{2} g y\,\tilde{\Psi}_{r'}$ by parts cancels both the upper moving-boundary term (since $\dot{r}_{\mathrm{init}} = \frac{1}{2} gy$) and the lower $+\frac{1}{2r}(gy)^2\tilde{\Psi}^2$ term identically, leaving:
  $$\text{(I3b)} \qquad (g y)_v = -\frac{2}{r}\widetilde{\mathcal{R}}^2 + g y \left[\partial_v \ln g\big(v, r_{\mathrm{init}}(v)\big) + \int_r^{r_{\mathrm{init}}(v)} \frac{\frac{1}{2} g \tilde{\Psi}^2 + 2\tilde{\Psi}\widetilde{\mathcal{R}}}{r'^2}\,dr'\right],$$
  where $\partial_v \ln g(v, r_{\mathrm{init}}(v)) \equiv 0$ in the $\mathcal{I}^-$ gauge ($g(v, \infty) \equiv 1$) and is smooth and $O_{V_1}(M_0)$ in the matched outgoing-cone gauge. The only non-integrable $O(1/r)$ term is $-\frac{2}{r}\widetilde{\mathcal{R}}^2 \le 0$, which has the favorable damping sign in `(I2)`.

- **Identity (I4) (Exact $\tilde{\Psi}$-Transport Equation):** Differentiating $\phi_v = \frac{w_v}{r}$ with respect to $r$ and multiplying by $r$ cancels $\pm\frac{1}{2r} g y\,\tilde{\Psi}$ identically, giving for $\mathcal{L}[w] = 0$:
  $$\tilde{\Psi}_v + \frac{1}{2} g y\,\tilde{\Psi}_r + \frac{g m}{r^2}\,\tilde{\Psi} = -\frac{\widetilde{\mathcal{R}}}{r}.$$
  More generally, for any perturbation $u$ solving $\mathcal{L}[u] = F$ with $\delta\Psi = u_r - u/r$ and upper boundary flux $\tilde{c}_{\mathrm{err}}(v) := \big(u_v + \frac{1}{2} gy\,\delta\Psi\big)\big|_{r_{\mathrm{init}}(v)}$,
  $$\text{(I4)} \qquad \partial_v(\delta\Psi) + \frac{1}{2} g y\,\partial_r(\delta\Psi) + \frac{g m}{r^2}\,\delta\Psi = -\frac{\tilde{c}_{\mathrm{err}}(v)}{r} - \frac{1}{2r}\int_r^{r_{\mathrm{init}}(v)} g y \frac{\delta\Psi}{r'}\,dr' + \frac{1}{r}\int_r^{r_{\mathrm{init}}(v)} F\,dr' + F(v, r),$$
  with positive red-shift damping $+\frac{gm}{r^2}\delta\Psi \ge \frac{c_0}{8 M_0}\delta\Psi$ near $r \approx 2 M_0$.

- **Identity (I5) (Exact Zero-Derivative Formula for Outgoing Bondi Variables $\Psi^{\mathrm{out}}, n^{\mathrm{out}}$):** Along outgoing null cones $u = \mathrm{const}$, $\partial_r|_u = \partial_r|_v + \frac{2}{gy}\partial_v|_r$, so `(I3a)` gives
  $$\Psi^{\mathrm{out}} := r\partial_r\phi\Big|_u = \tilde{\Psi} + \frac{2}{gy} w_v = \frac{2\widetilde{\mathcal{R}}}{gy}.$$
  Computing $n^{\mathrm{out}} := r\partial_r h^{\mathrm{out}}|_u = \Psi^{\mathrm{out}} + r\partial_r\Psi^{\mathrm{out}}|_v + \frac{2r}{gy}\partial_v\Psi^{\mathrm{out}}|_r$, substituting `(I4)` inside $\partial_v\widetilde{\mathcal{R}}$, and integrating $-\frac{1}{2}\frac{(gy)^2}{r'}\tilde{\Psi}_{r'}$ by parts cancels both $-\tilde{\Psi}$ and the upper moving-boundary term identically (since $\dot{r}_{\mathrm{init}} = \frac{1}{2} gy$), yielding (for arbitrary $\tilde{c}(v)$ and $g(v, r_{\mathrm{init}}(v))$, verified to 2nd-order convergence in Suite 1):
  $$\text{(I5)} \qquad n^{\mathrm{out}} = \frac{4r}{(gy)^2}\,\tilde{c}'(v) + \left(1 - \frac{2m}{r y} - \frac{2r(gy)_v}{(gy)^2}\right)\Psi^{\mathrm{out}} + \frac{2r}{(gy)^2}\int_r^{r_{\mathrm{init}}(v)} \left[\frac{(gy)_v}{r'}\tilde{\Psi} + \frac{g m (g y)}{r'^3}\tilde{\Psi} - \frac{(gy)^2}{2r'^2}(\tilde{\Psi} + \Psi^{\mathrm{out}})\right]dr'.$$
  In Theorem 1, $\tilde{c}(v) \equiv 0$ for $v \ge v_2$, so the leading term $\frac{4r}{(gy)^2}\tilde{c}'(v)$ vanishes identically; in Corollary 2, $\tilde{c}(v) = \frac{1}{2} g y\,\Psi_{\mathrm{core}}^{\mathrm{out}}(u_T, r_{\mathrm{init}}(v))$ gives $|\tilde{c}'(v)| \le C(|n_{\mathrm{core}}^{\mathrm{out}}| + |\Psi_{\mathrm{core}}^{\mathrm{out}}|)$ along $\mathcal{C}_{u_T}$.

---

### 2. Lemma 2.1: Dispersive Background Decay from Hypothesis ($\mathcal{D}$)

**Lemma 2.1 (Purely Analytical Small-Data Dispersal for the $M_0 = 0$ Background).**
*Suppose the regular-center ($M_0 = 0$) solution $(\phi_0, g_0, m_0)$ satisfies Hypothesis ($\mathcal{D}$): on a complete outgoing cone $u = U_0$ there exists $L_0 > 0$ such that $N_0 := \sup_r (r + L_0)|h_{0,r}^{\mathrm{out}}(U_0, r)| \le \frac{1}{4}$ and $C_2 := \sup_r (r + L_0)^2 |h_{0,r}^{\mathrm{out}}(U_0, r)| < \infty$. Then with $L(u) := L_0 + (u - U_0)/2$, for all $u \ge U_0$ and $r \ge 0$:*
$$\sup_{r \ge 0} (r + L(u))|h_{0,r}^{\mathrm{out}}(u, r)| \le \frac{1}{3}, \qquad \sup_{r \ge 0} (r + L(u))^2 |h_{0,r}^{\mathrm{out}}(u, r)| \le 1.21\, C_2,$$
*and consequently $|n_0^{\mathrm{out}}(u, r)| \le \frac{1.21 C_2 r}{(r + L(u))^2}$, $|\Psi_0^{\mathrm{out}}(u, r)| \le \frac{1.21 C_2}{r}\ell(r/L(u))$ (where $\ell(z) = \ln(1+z) - \frac{z}{1+z}$), $|\partial_t\phi_0(t(u), 0)| = \frac{1}{2}|h_{0,r}^{\mathrm{out}}(u, 0)| \le \frac{0.61 C_2}{L(u)^2}$, $2m_0(u, \infty) \le \frac{C_3}{L(u)}$, and $I_{\mathrm{ext}} = \int_{-\infty}^\infty (\partial_t\phi_0(t,0))^2 dt < \infty$ with tail $\int_{U_1}^\infty (\partial_t\phi_0)^2 dt \le \frac{C_4}{L(U_1)^3}$.*

*Proof.* Following Christodoulou's outgoing Bondi formulation (also `#8444` Lemma 9.2), let $z = r/L(u)$, $\psi_1(z) = 1 - \ln(1+z)/z \le z/(1+z)$, $\psi_2(z) = z^{-1}\int_0^z \psi_1^2$, and $\hat{n} = (r + L)|h_{0,r}^{\mathrm{out}}|$. Under the bootstrap $\hat{n} \le N_m = \frac{1}{3}$, we have $|\Psi_0^{\mathrm{out}}| \le N_m\psi_1(z)$, $\mathfrak{m} = 2m_0/r \le N_m^2\psi_2(z)$, $\bar{g} \le g_{\mathrm{out}} \le G(z) := (1+z)^{N_m^2}$, and along ingoing rays $d(-\ln z) = (1 + z/\bar{g}) d\rho$ with $r + L$ non-increasing. Integrating $d\hat{n}/d(-\ln z) \le a\hat{n} + s$ with $a = \frac{2\mathfrak{m}/y}{1 + z/G}$ and $s = \frac{1+z}{z}\frac{N_m\psi_1}{y}\frac{\max(N_m^2\psi_1^2, 3\mathfrak{m})}{1+z/G}$ yields $A(\infty) = \int_0^\infty a\,d\ln z \le 0.0422$ and
$$\sup \hat{n} \le N_0 e^{A(\infty)} + \int_0^\infty s e^{A(z)} d\ln z \le 0.2782 < \frac{1}{3} = N_m$$
(verified in Suite 2). Thus the bootstrap closes strictly. Repeating with $\hat{n}_2 = (r+L)^2 |h_{0,r}^{\mathrm{out}}|$ gives $|\Psi_0^{\mathrm{out}}| \le (\sup \hat{n}_2 / r)\ell(z)$ and $\sup \hat{n}_2 \le e^{A(\infty)} C_2 + I_2 \sup \hat{n}_2$ with $I_2 \le 0.1299 < 1$, whence $\sup \hat{n}_2 \le \frac{e^{0.0422}}{1 - 0.1299} C_2 \le 1.21 C_2$. Evaluating at $r = 0$ gives $|\partial_t\phi_0| = \frac{1}{2}|h_{0,r}^{\mathrm{out}}(u, 0)| \le 0.61 C_2 / L(u)^2$, whose square integrates on $[U_1, \infty)$ to $O(L(U_1)^{-3})$. $\square$

---

### 3. Proof of Theorem 1 — Part I: Nonlinear Matched Bootstrap on Any Finite $[v_1, V_1]$

Fix any arbitrarily large $V_1 > v_2$. We establish sharp $M_0$-dependent control of the nonlinear black-hole solution $(w, g, m)$ on $[v_1, V_1] \times [r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]$ for all $M_0 \le M_*(V_1)$.

#### Step I.1: Exact Matched Ansatz $w_{\mathrm{app}} = w_0 + M_0 w_1 + M_0^2 w_2^{\mathrm{sing}}$

Near the regular center $r = 0$ of the smooth $M_0 = 0$ background $(w_0, g_0, m_0)$, expanding $\partial_r(w_{0,v} + \frac{1}{2}g_0 y_0 w_{0,r}) = \frac{g_0 m_0}{r^3} w_0 = O(r)$ fixes
$$w_0(v, r) = a(v) r - \dot{a}(v) r^2 + O(r^3), \qquad a(v) := \phi_0(v, 0), \qquad \dot{a}(v) := \frac{a'(v)}{g_0(v, 0)} = \partial_t\phi_0(t, 0),$$
so $w_{0,rr}(v, r) = -2\dot{a}(v) + O(r)$ and $\tilde{\Psi}_0(v, r) = w_{0,r} - w_0/r = -\dot{a}(v) r + O(r^2)$.

Fix a smooth cutoff $\chi \in C_c^\infty([0, r_{\chi}))$ with $r_{\chi} := \frac{1}{2}\min(1, r_*)$ ($r_* = R_1/2$ in the outgoing-cone formulation, $r_* = 1$ in the $\mathcal{I}^-$ formulation) and $\chi \equiv 1$ on $[0, r_{\chi}/2]$, so that $w_1^{\mathrm{sing}}$ and $w_2^{\mathrm{sing}}$ vanish identically near $r = r_{\mathrm{init}}(v)$. Decompose the exact $O(M_0)$ linearized perturbation $(w_1, g_1, m_1)$ around $(w_0, g_0, m_0)$ with central mass seed $m_1(v, 0) = 1$ as
$$w_1(v, r) := w_1^{\mathrm{sing}}(v, r) + \tilde{w}_1(v, r), \qquad w_1^{\mathrm{sing}}(v, r) := -2\dot{a}(v)\, r \ln r \cdot \chi(r),$$
with $\tilde{w}_1(v, 0) = 0$, $\tilde{w}_1(v_1, \cdot) = 0$, and $\tilde{w}_1(v, r_{\mathrm{init}}(v)) = 0$. The linearized metric coefficients are
$$(g m)_1(v, r) = g_0(v, 0) + \int_0^r \!\left(g_0\tilde{\Psi}_0\tilde{\Psi}_1 + \frac{1}{2}g_1\tilde{\Psi}_0^2\right)dr', \qquad \frac{g_1(v, r)}{g_0(v, r)} = \frac{g_1(v, r_{\mathrm{init}}(v))}{g_0(v, r_{\mathrm{init}}(v))} - \int_r^{r_{\mathrm{init}}(v)} \frac{2\tilde{\Psi}_0\tilde{\Psi}_1}{r'}\,dr',$$
where $g_1(v, \infty) = 0$ in the $\mathcal{I}^-$ gauge and $g_1(v, r_{\mathrm{init}}(v)) = \frac{2 m_1^{\mathrm{cone}}(r_{\mathrm{init}}(v))}{r_{\mathrm{init}}(v)\, y_0(u_0, r_{\mathrm{init}}(v))}$ (with $m_1^{\mathrm{cone}}(r) = \exp(-\int_{r_*}^r (\Psi_{\mathrm{ext}}^{\mathrm{out}})^2 dr'/r')$) is smooth and $O(1)$ in the matched outgoing-cone gauge, and $(gy)_1 = g_1 - \frac{2(gm)_1}{r}$.

**Key Algebraic Cancellation (Both $O(M_0/r)$ and $O(M_0^2/r^2)$ Vanish Identically):**
Using $(gy)_r = \frac{2gm}{r^2}$ and $y + \frac{2m}{r} \equiv 1$, for **any** $(g, m)$ on $r \le r_\chi / 2$ where $\chi \equiv 1$, $w_1^{\mathrm{sing}} = -2\dot{a} r \ln r$ satisfies $w_{1,rr}^{\mathrm{sing}} = -\frac{2\dot{a}}{r}$ and $\tilde{\Psi}_1^{\mathrm{sing}} = -2\dot{a}$, hence
$$\partial_r\!\left(\frac{1}{2} g y w_{1,r}^{\mathrm{sing}}\right) - \frac{gm}{r^3} w_1^{\mathrm{sing}} = \frac{1}{2} g y\!\left(-\frac{2\dot{a}}{r}\right) + \frac{gm}{r^2}(-2\dot{a}) = -\frac{g\dot{a}}{r}\!\left(y + \frac{2m}{r}\right) = -\frac{g\dot{a}}{r}.$$
Meanwhile, the background metric forcing is
$$\partial_r\!\left(\frac{1}{2}(gy - g_0 y_0) w_{0,r}\right) - \frac{gm - g_0 m_0}{r^3} w_0 = \frac{1}{2}(gy - g_0 y_0) w_{0,rr} + \frac{gm - g_0 m_0}{r^2}\tilde{\Psi}_0.$$
At $O(M_0)$, $(gy)_1 = -\frac{2 g_0(v,0)}{r} + O(1)$ and $(gm)_1 = g_0(v,0) + O(r^2)$, so
$$\frac{1}{2}(gy)_1 w_{0,rr} + \frac{(gm)_1}{r^2}\tilde{\Psi}_0 = \frac{1}{2}\!\left(-\frac{2 g_0(v,0)}{r}\right)(-2\dot{a}) + \frac{g_0(v,0)}{r^2}(-\dot{a} r) + O(1) = +\frac{g_0(v,0)\dot{a}(v)}{r} + O(1).$$
Adding $\mathcal{L}_0[w_1^{\mathrm{sing}}]$ cancels the $1/r$ singularity **identically**, leaving for $\tilde{w}_1$:
$$\mathcal{L}_0[\tilde{w}_1] = 2(\partial_v \dot{a}(v))(\ln r + 1)\chi(r) + \mathcal{R}_1[\tilde{\Psi}_1^{\mathrm{reg}}] + S_0(v, r),$$
where $S_0 \in C^\infty([v_1, V_1]\times[0, r_{\mathrm{init}}])$ and $\mathcal{R}_1$ is a bounded linear integral operator from $L^2$ to $L^\infty$ (since $\delta(gm)_1[\tilde{\Psi}_1] = O(r^{3/2}\|\tilde{\Psi}_1\|_{L^2})$ and $\tilde{\Psi}_0 = O(r)$, all $1/r$ factors cancel). Standard linear wave-equation well-posedness with Dirichlet condition $\tilde{w}_1(v, 0) = 0$ on the smooth regular-center background ($g_0, y_0 \ge c_0(V_1) > 0$) yields a unique solution $(\tilde{w}_1, g_1, m_1)$ on $[v_1, V_1]$ with $g_1 \in C^1$ down to $r = 0$ and near-center asymptotics
$$\tilde{w}_1(v, r) = a_1(v) r + \frac{2\partial_v\dot{a}(v)}{g_0(v,0)} r^2 \ln r + O(r^2), \qquad \tilde{\Psi}_1^{\mathrm{reg}}(v, r) = \frac{2\partial_v\dot{a}(v)}{g_0(v,0)} r\ln r + O(r), \qquad \tilde{w}_{1,rr}(v, r) = \frac{4\partial_v\dot{a}(v)}{g_0(v,0)}\ln r + O(1).$$

Finally, to eliminate the $O(M_0^2 \frac{\ln r}{r})$ residual arising from $\frac{1}{2} M_0(gy - g_0 y_0)\tilde{w}_{1,rr} + M_0\frac{gm - g_0 m_0}{r^2}\tilde{\Psi}_1^{\mathrm{reg}} = -\frac{2 M_0^2 (\partial_v\dot{a})\ln r}{r} + O(M_0^2/r)$, we include the explicit local $O(M_0^2)$ term
$$w_2^{\mathrm{sing}}(v, r) := \frac{2\partial_v\dot{a}(v)}{g_0(v, 0)}\, r (\ln r)^2 \chi(r), \qquad w_{\mathrm{app}} := w_0 + M_0 w_1 + M_0^2 w_2^{\mathrm{sing}}.$$
Using $f_2(r) = r(\ln r)^2 \implies \frac{1}{2} g y f_2'' + \frac{gm}{r^2}(f_2' - f_2/r) = \frac{g\ln r}{r}(y + \frac{2m}{r}) + \frac{gy}{r} = \frac{g\ln r}{r} + \frac{gy}{r}$, the term $\mathcal{L}[M_0^2 w_2^{\mathrm{sing}}]$ cancels $-\frac{2 M_0^2 (\partial_v\dot{a})\ln r}{r}$ **identically**, eliminating all $\ln(1/M_0)$ losses in Part I.

#### Step I.2: Exact Residual Decomposition and Closed Bootstrap on $[v_1, V_1]$

Set $u := w - w_{\mathrm{app}}$, $\psi := u/r$, $\delta\Psi := u_r - u/r$, $\delta g := g - (g_0 + M_0 g_1)$, $\delta(gm) := gm - (g_0 m_0 + M_0(gm)_1)$, and define on $[r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]$:
$$\mathcal{E}(v) := \int_{r_{\mathrm{AH}}(v)}^{r_{\mathrm{init}}(v)} \frac{1}{2} g y (\delta\Psi)^2\,dr, \qquad D(v) := \sup_{r \in [r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]} |\delta\Psi(v, r)|.$$
Make the bootstrap assumptions on $[v_1, V]$ ($V \le V_1$) for constants $B_1, B_2, B_3$ (independent of $M_0$, depending only on the background on $[v_1, V_1]$):
$$\mathcal{E}(v)^{1/2} \le B_1 M_0^{3/2}, \qquad D(v) \le B_2 M_0, \qquad |M_{\mathrm{AH}}(v) - M_0| \le B_3 M_0^2.$$
These hold trivially at $v = v_1$ where $u \equiv 0$ and $M_{\mathrm{AH}}(v_1) = M_0$ (in the outgoing-cone formulation, $\mathrm{supp}\,\phi_{\mathrm{ext}} \subset (R_1, R_2)$ and $r_* = R_1/2 < R_1$ ensure $w_0(v_1, \cdot) = w_1(v_1, \cdot) = w_2^{\mathrm{sing}}(v_1, \cdot) \equiv 0$ on $[2M_0, r_*]$).

1. **Metric Differences $\delta g, \delta(gm)$:** Splitting every radial integral at $r = 4 M_0$ (using $|\delta\Psi| \le D$ on $[r_{\mathrm{AH}}, 4M_0]$ and $y \ge \frac{1}{2}$ with Cauchy–Schwarz on $[4M_0, r_{\mathrm{init}}]$), uniformly for $r \in [r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]$:
   $$|\delta g(v, r)| \le C \mathcal{E}^{1/2} + C(B_2) M_0^2 \ln(1/M_0),$$
   $$|\delta(gm)(v, r)| \le C(B_3) M_0^2 + C M_0 |\delta g(v, r_{\mathrm{AH}})| + C r^{3/2} \mathcal{E}^{1/2} + C M_0 r^{1/2} \mathcal{E}^{1/2} + C \mathcal{E} + C M_0 D^2 + C M_0^2 D.$$

2. **Three Norms of $F := \mathcal{L}[u] = -\mathcal{L}[w_{\mathrm{app}}]$:** By Step I.1, all $O(1)$, $O(M_0)$, $O(M_0/r)$, $O(M_0^2/r^2)$, and $O(M_0^2 \ln r / r)$ terms cancel identically in $F$, leaving
   $$|F(v, r)| \le \frac{C_*(V_1) M_0^2}{r} + C_*(V_1) M_0^2 (1 + \ln^2 r) + C \mathcal{E}^{1/2} \!\left(1 + \frac{M_0}{r^{1/2}}\right) + \frac{C(B_1, B_2) M_0^{5/2}}{r}.$$
   Evaluating the three forcing norms on $[r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]$ (using $r_{\mathrm{AH}} \ge M_0$):
   $$\begin{aligned}
   \|(gy)^{1/2} F\|_{L^2} &\le C_0 M_0^{3/2} + C \mathcal{E}^{1/2} + C(B_1, B_2) M_0^2, \\
   \|r^{-1/2} F\|_{L^1} &\le C_0 M_0^{3/2} + C \mathcal{E}^{1/2} + C(B_1, B_2) M_0^2, \\
   \|F\|_{L^1} &\le C_0 M_0^2 \ln(1/M_0) + C \mathcal{E}^{1/2}.
   \end{aligned}$$

3. **Uniform $O(1)$ Bound on the Kodama Coefficient $\frac{1}{2}(gy)_v$:** By `(I3b)`, dropping the favorable negative term $-\frac{2}{r}\widetilde{\mathcal{R}}^2 \le 0$ in `(I2)`, the remaining factor multiplying $\frac{1}{2} gy (\delta\Psi)^2$ satisfies (using $|\partial_v\ln g(v, r_{\mathrm{init}}(v))| \le C(V_1) M_0$, $|\tilde{\Psi}(v, r')| \le C(r' + M_0)$, and $|\widetilde{\mathcal{R}}(v, r')| \le C(r' + M_0 + \mathcal{E}^{1/2} r'^{-1/2})$ on $[r_{\mathrm{AH}}, 1]$):
   $$\left|\partial_v\ln g\big(v, r_{\mathrm{init}}(v)\big)\right| + \int_{r_{\mathrm{AH}}}^{r_{\mathrm{init}}} \frac{\frac{1}{2} g \tilde{\Psi}^2 + 2|\tilde{\Psi}||\widetilde{\mathcal{R}}|}{r'^2}\,dr' \le C_1(V_1) + C(B_1, B_2) M_0 \ln(1/M_0) \le 2 C_1(V_1),$$
   with **zero** $\ln(1/M_0)$ growth in the Gronwall exponent.

4. **Kodama Energy + Horizon Flux Inequality:** Integrating `(I2)` over $[r_{\mathrm{AH}}(v), r_{\mathrm{init}}(v)]$ (with zero upper boundary flux since $\delta\Psi^{\mathrm{out}}|_{u_0} = 0$) and substituting $u_v = -\frac{1}{2}gy\,\delta\Psi + \frac{1}{2}\int_r^{r_{\mathrm{init}}} gy\frac{\delta\Psi}{r'}dr' - \int_r^{r_{\mathrm{init}}} F\,dr'$ into $-2 u_v F$ yields
   $$\frac{d\mathcal{E}}{dv} + u_v\big(v, r_{\mathrm{AH}}(v)\big)^2 \le C_2(V_1)\mathcal{E}(v) + (2\mathcal{E})^{1/2}\!\left(\|(gy)^{1/2} F\|_{L^2} + \|r^{-1/2} F\|_{L^1}\right) + \|F\|_{L^1}^2.$$
   By Gronwall's inequality on $[v_1, V]$ (for $M_0$ sufficiently small so $C(B_1, B_2) M_0^{1/2} \le 1$),
   $$\mathcal{E}(v) + \int_{v_1}^v u_v\big(v', r_{\mathrm{AH}}(v')\big)^2\,dv' \le C_3(V_1)^2 M_0^3.$$
   Choosing $B_1 := 2 C_3(V_1)$ strictly improves the first bootstrap bound.

5. **Red-Shift Transport Improvement of $D(v)$:** Integrating `(I4)` (with $\tilde{c}_{\mathrm{err}} \equiv 0$) along outgoing characteristics $\frac{dr}{dv} = \frac{1}{2} g y \ge 0$ with damping factor $e^{-\int_{v'}^v \frac{gm}{r^2} ds}$:
   - on $[r_{\mathrm{AH}}, 4 M_0]$, $\frac{gm}{r^2} \ge \frac{c_0}{8 M_0}$, so integrating $e^{-\frac{c_0}{8M_0}(v - v')}$ multiplies by $O(M_0)$ and maps $\frac{\mathcal{E}^{1/2}}{r^{3/2}} \le \frac{\mathcal{E}^{1/2}}{M_0^{3/2}}$ to $C \frac{\mathcal{E}^{1/2}}{M_0^{1/2}}$;
   - on $r \ge 4 M_0$, $\frac{dr}{dv} \ge c_1 > 0$, so integrating $\frac{\mathcal{E}^{1/2}}{r^{3/2}}\,dr$ from $4 M_0$ to $r_{\mathrm{init}}$ again gives $C \frac{\mathcal{E}^{1/2}}{M_0^{1/2}}$;
   - the $F$ and $\frac{1}{r}\int F$ terms integrate to $O(M_0^{3/2}\ln(1/M_0))$.
   Hence $D(v) \le C_4(V_1)\frac{\sup\mathcal{E}^{1/2}}{M_0^{1/2}} + O(M_0^{3/2}\ln(1/M_0)) \le C_4(V_1) C_3(V_1) M_0$. Choosing $B_2 := 2 C_4(V_1) C_3(V_1)$ strictly improves the second bootstrap bound.

6. **Exact Apparent Horizon Mass Law and Universal Logarithmic Shift:**
   At $r = r_{\mathrm{AH}}(v) = 2 M_0 + O(M_0^2)$, we have $w_{\mathrm{app}, v}(v, r_{\mathrm{AH}}) = 2 M_0 a'(v) + O(M_0^2\ln(1/M_0))$ and $g(v, r_{\mathrm{AH}}) = g_0(v, 0) + O(M_0)$. Combining $w_v(v, r_{\mathrm{AH}}) = w_{\mathrm{app},v}(v, r_{\mathrm{AH}}) + u_v(v, r_{\mathrm{AH}})$ with $\int_{v_1}^v u_v(v', r_{\mathrm{AH}})^2 dv' \le C_3(V_1)^2 M_0^3$ and Cauchy–Schwarz yields
   $$M_{\mathrm{AH}}(v) = M_0 + \int_{v_1}^v \frac{w_v(v', r_{\mathrm{AH}})^2}{g(v', r_{\mathrm{AH}})}\,dv' = M_0 + 4 M_0^2 \int_{v_1}^v \frac{a'(v')^2}{g_0(v', 0)}\,dv' + O_{V_1}\!\big(M_0^{5/2}\big).$$
   Choosing $B_3 := 8 I_{\mathrm{ext}} + 1$ closes the third bootstrap bound strictly. Integrating $\psi_r = \delta\Psi/r$ from $r_{\mathrm{AH}}$ to $r_{\mathrm{init}}$ (splitting at $4 M_0$) gives $|\psi(v, r_{\mathrm{AH}})| \le D\ln 2 + C\mathcal{E}^{1/2} M_0^{-1/2} = O_{V_1}(M_0)$, while $\phi_{\mathrm{app}}(v, r_{\mathrm{AH}}) = \phi_0(v, 0) - 2 M_0 \dot{a}(v) \ln(2 M_0) + O_{V_1}(M_0)$, proving
   $$\phi\big(v, r_{\mathrm{AH}}(v)\big) = \phi_0(v, 0) + 2 M_0 \dot{a}(v) \ln\!\left(\frac{1}{M_0}\right) + O_{V_1}(M_0).$$

*(Remark on the inner $\tilde{\Psi}(v, r_{\mathrm{AH}}) \approx -4 M_0 \dot{a}(v)$ matching: in the quasi-static boundary layer $r = O(M_0)$, integrating $\partial_r(a' r + \frac{1}{2}g_0(1 - \frac{2M_0}{r}) w_r) = \frac{g_0 M_0}{r^3}(a r - \dot{a} r^2)$ and fixing the integration constant by regularity at $r = 2 M_0$ yields $w_r(v, r) = a - 2\dot{a} r - 2 M_0 \dot{a}\big[\frac{r\ln(r/(2M_0))}{r - 2M_0} - \ln\frac{1}{2M_0}\big]$, matching $-2 M_0 \dot{a}\ln r$ for $r \gg 2 M_0$ and predicting $\tilde{\Psi}(2M_0) = w_r(2M_0) - \phi(2M_0) = -4 M_0 \dot{a}(v)$, verified to $0.18\%$ in Suite 4.)*

---

### 4. Proof of Theorem 1 — Part II: Purely Analytical Global Late-Time Closure ($u \ge U_1$, $v \to \infty$)

Fix any arbitrarily large retarded time $U_1 > \max(U_0, v_2)$ (to be sent to $\infty$ **after** $M_0 \downarrow 0$). Let $M_1 := M_{\mathrm{AH}}(U_1)$ and consider the complete outgoing null cone $\mathcal{C}_{U_1} = \{u = U_1, r \ge 4 M_1\}$ passing through $(v = U_1, r = 4 M_1)$ (where $y \ge \frac{1}{2} - O(M_0)$).

#### Step II.1: Data Estimates on the Complete Outgoing Cone $\mathcal{C}_{U_1}$

Choose a large cutoff radius $R_* = R_*(U_1) \gg \max(R_2, L(U_1)^2)$ (independent of $M_0$) and pick $V_1 = V_1(U_1, R_*)$ large enough that $\mathcal{C}_{U_1} \cap \{r \in [4 M_1, R_*]\}$ lies entirely inside the Part I strip $[v_1, V_1]$.

1. **On $r \in [4 M_1, R_*]$:** Substituting the Part I bounds ($\mathcal{E}^{1/2} \le C M_0^{3/2}$, $D \le C M_0$) directly into the exact zero-derivative identity `(I5)` (where $\tilde{c}(v) \equiv 0$ for $v \ge v_2$, $y \ge \frac{1}{4}$ along $\mathcal{C}_{U_1}$, $|\Psi^{\mathrm{out}}| \le C(r/L(U_1)^2 + M_0\ln(1/M_0))$, and every $1/r'^2$ integral multiplies by $r$) gives uniformly for all $r \in [4 M_1, R_*]$:
   $$|\delta n^{\mathrm{out}}(U_1, r)| := |n^{\mathrm{out}}(U_1, r) - n_0^{\mathrm{out}}(U_1, r)| \le C(U_1, R_*)\, M_0 \ln(1/M_0).$$
   Moreover, integrating $\partial_r(g\cdot 2m) = g\tilde{\Psi}^2$ along $v = U_1$ from $r_{\mathrm{AH}}(U_1)$ to $4 M_1$ and $\partial_r(2m)|_u = y(\Psi^{\mathrm{out}})^2$ along $\mathcal{C}_{U_1}$ from $4 M_1$ to $R := \tilde{R} M_1$ (with fixed $\tilde{R} := 2000$) gives
   $$0 \le 2m(U_1, R) - 2 M_1 \le C(U_1) M_1^3 \ln^2(1/M_1), \qquad R\, \Psi^{\mathrm{out}}(U_1, R)^2 \le C(U_1) M_1^3 \ln^2(1/M_1).$$
2. **On $r \ge R_*$:** Because the initial data at $u = u_0$ (or on $\mathcal{I}^-$ for $v \ge v_2$) has zero incoming radiation beyond $R_2 < R_*/4$, $2m \le 2 M_{\mathrm{ADM}} \le \mu_0$ globally, and $u$ spans only the finite interval $[u_0, U_1]$ (so ingoing rays starting at $r \ge R_*/2$ experience $\Delta\rho = \int_{u_0}^{U_1} \frac{\bar{g}}{2r} du \le C_3(U_1)/r$), integrating Christodoulou's ingoing transport equation $d n^{\mathrm{out}}/d\rho = -(1 - \frac{2m}{ry})n^{\mathrm{out}} + \frac{\Psi^{\mathrm{out}}}{y}((\Psi^{\mathrm{out}})^2 - \frac{3m}{r})$ from $u = u_0$ (where $n^{\mathrm{out}} = 0$) closes $|n^{\mathrm{out}}(u, r)| \le B/r^2$ and yields $|n^{\mathrm{out}}(U_1, r)| \le C_1(U_1)/r^3$ for all $r \ge R_*$ (uniformly in $M_0 \in [0, 1]$). Choose $R_* = R_*(U_1)$ large enough that $C_1(U_1)/R_* \le C_0$, so $|n^{\mathrm{out}}(U_1, r)| \le \frac{C_0 r}{(r + L(U_1))^2}$ holds on $[R_*, \infty)$ as well.

#### Step II.2: Scale-Invariant Rescaling by $M_1$ and Elementary Closed-Form Contraction at $\tilde{R} = 2000$

Rescale all dimensional quantities on $u \ge U_1$ by $M_1$: $\tilde{r} = r/M_1$, $\tilde{m} = m/M_1$, $\tilde{t} = \hat{t}/M_1$, $\tilde{L} = L/M_1$, leaving $\phi, \Psi^{\mathrm{out}}, f, n^{\mathrm{out}}, \tilde{n}, g_{\mathrm{out}}, y$ invariant. Fix the purely analytical parameters:
$$\rho := 1.9, \qquad \mu := 3.0, \qquad \tilde{r}_1 := 10, \qquad \tilde{R} := 2000, \qquad N_0 := 0.01, \qquad N_1 := 0.03, \qquad \delta_1 := 0.01, \qquad \beta := 0.05.$$
By Lemma 2.1 and Step II.1, choosing $U_1$ sufficiently large ensures $\frac{1.21 C_2}{L(U_1)} \le \frac{1}{2} N_0 = 0.005$ and $\tilde{L}(U_1) = L(U_1)/M_1 \gg \tilde{R}$; then for all sufficiently small $M_0 \le M_*(U_1)$, on $u = U_1$ we have $2\tilde{m}(U_1, \tilde{R}) \le 2.01$, $|\Psi^{\mathrm{out}}(U_1, \tilde{R})| \le \frac{1}{2}\delta_1$, and $n^{\mathrm{out}}(U_1, \cdot) = n_a(U_1, \cdot) + n_b(U_1, \cdot)$ on $\tilde{r} \ge \tilde{R}$ where
$$|n_a(U_1, \tilde{r})| \le \frac{C_5 M_1 \tilde{r}}{(M_1 \tilde{r} + L(U_1))^2} \le N_0 \frac{\tilde{r}}{\tilde{r} + \tilde{L}(U_1)}, \qquad |n_b(U_1, \tilde{r})| \le \delta_* \mathbf{1}_{[\tilde{R}, R_*/M_1]}, \qquad \delta_* := C(U_1, R_*) M_1 \ln(1/M_1).$$
Let $\tilde{\xi} := \sup_{U_1 \le u \le u_1} 2\tilde{m}(u, \tilde{R}) - 2\tilde{m}(U_1, \tilde{R}) \ge 0$ and $\eta_1 := 2\tilde{m}(U_1, \tilde{R}) - 2 \le C(U_1) M_1^2 \ln^2(1/M_1)$, and bootstrap $2\tilde{m}(u, \tilde{R}) \le \mu = 3.0$, $|\Psi^{\mathrm{out}}(u, \tilde{R})| \le \delta_1 = 0.01$, and $\sup_{\tilde{r}\ge \tilde{R}} \bar{g}(u, \tilde{r})/\bar{g}(u, \tilde{R}) \le 1.05$ on $[U_1, u_1]$ ($u_1 < u_+$):

1. **Middle Region ($\tilde{r} \in [10, 2000]$) in One Direct Step:**
   By the Morawetz energy identity (`#8444` eq. (9.8), Lemma 9.6) at $\tilde{r}_1 = 10$ ($y \ge y_1 = 0.7$, $\kappa_1 = 1.1/7 < 0.158$, $e^{\kappa_1/2} < 1.082$, $e^{\kappa_1} < 1.171$), $10 a(10) \le 75.19\,(\tilde{\xi} + \eta_1)^{1/2}$ where $a(\tilde{r}) := \|\Psi^{\mathrm{out}}\|_{\tilde{r}}$. Setting $A_* := \sup_{\tilde{r}\in[10,2000]} \tilde{r} a(\tilde{r})$ and substituting $j(\tilde{r}) \le \frac{\mu}{1.4} A_*/\tilde{r}^2$ into `#8444` Lemma 9.7 yields a coefficient $0.67789 < 1$ on $A_*$, giving
   $$a(\tilde{R}) \le 0.12625\,(\tilde{\xi} + \eta_1)^{1/2} + 2.5949\,\|\tilde{n}\|_{\tilde{R}} + C_6(U_1)\,M_1\ln(1/M_1).$$

2. **Far Region ($\tilde{r} \ge 2000$) by Elementary Calculus:**
   Splitting $n^{\mathrm{out}} = n_a + n_b + n_2$ on $\tilde{r} \ge \tilde{R}$ ($n_2 = 0$ on $u = U_1$) with $x = \tilde{r}/\tilde{R} \ge 1$, the elementary bounds $P(x) \le 1.0667 x^{-1/4}$, $Q(x) \le Q_c x^{-1/4}$ ($Q_c = 0.000754$), $\mathfrak{m}_2 \le 0.002505$, $\hat{\mathfrak{m}} \le 0.003405$, $\hat{y} \ge 0.996595$, $\hat{W} \le 0.010215$ give (verified in Suite 2):
   $$D_1 \ge 1.2295 > 1, \qquad D_2 \ge 1.2287 > 1, \qquad \frac{\hat{W}}{\hat{y} D_1} \le 0.00834 < \beta = 0.05, \qquad \beta_2 \le 0.00835, \qquad k(\tilde{R}) = 0.001502.$$
   Hence $\|n_2\|_{\tilde{R}} \le 0.00835\, a(\tilde{R})$ (`#8444` Lemma 9.8(b)), $F(\infty) \le 1.0292 < 1.05$, and $I_2^{\mathrm{far}} \le 0.2989 < 1$, whence $\sup_{\tilde{r}\ge \tilde{R}} (\tilde{r} + \tilde{L})^2 |n_a|/\tilde{r} \le 1.5 C_5/M_1$ and $\int_{\tilde{R}}^\infty \Psi^2 d\tilde{r}'/\tilde{r}' \le 0.012$, strictly improving $\bar{g}(u, \tilde{r})/\bar{g}(u, \tilde{R}) \le 1.014 < 1.05$ uniformly for all $\tilde{r} \ge \tilde{R}$.

3. **Exact $M_1^2 / L(U_1)^3$ Exterior Flux Norm and Final Contraction:**
   Since $\bar{g}(u, \tilde{r})/\bar{g}(u, \tilde{R}) \le 1.05$, every ingoing ray from $\tilde{r}_0$ reaches $\tilde{R}$ with $s = \tilde{R} + \tilde{L}_{\mathrm{ray}} \ge \tilde{r}_0 / 1.05$, giving
   $$\|n_a\|_{\tilde{R}}^2 \le \frac{C_8 \tilde{R}^2}{3} \cdot \frac{M_1}{L(U_1)^3}, \qquad \|n_b\|_{\tilde{R}}^2 = O_{U_1, R_*}\!\big(M_1^2 \ln^2(1/M_1)\big).$$
   Eliminating $\|\tilde{n}\|_{\tilde{R}} \le (\beta_2 + k(\tilde{R})) a(\tilde{R}) + \|n_a\|_{\tilde{R}} + \|n_b\|_{\tilde{R}}$ gives $c_E = 0.12956$ and plugs into `#8444` eq. (9.9) with contraction factor
   $$c_E^2\big[2(\beta_2 + k(\tilde{R})) + \delta_1^2\big] = 0.000332 \ll 1,$$
   yielding $\tilde{\xi} \le \frac{C_9 M_1}{L(U_1)^3} + O_{U_1, R_*}(M_1^2 \ln^2(1/M_1))$, strictly closing all bootstrap bounds. By `#8444` Theorem 9 Steps 2–3 (and Dafermos `gr-qc/0403032`, Theorem 1), $\mathcal{I}^+$ is complete, an event horizon $u = u_+$ forms, and $\lim_{u\to u_+} 2m(u, \infty) = \lim_{u\to u_+} 2m(u, R) = 2 M_f$.

#### Step II.3: Concluding the Exact $O(M_0^2)$ Limit

Multiplying $\tilde{\xi}$ by $M_1 = M_{\mathrm{AH}}(U_1)$ and combining with Part I yields, for every fixed sufficiently large $U_1$:
$$0 \le M_f(M_0) - M_{\mathrm{AH}}(U_1) \le \frac{C_9 M_1^2}{2 L(U_1)^3} + O_{U_1, R_*}\!\big(M_0^3 \ln^2(1/M_0)\big).$$
Dividing $M_f(M_0) - M_0$ by $M_0^2$, taking $\limsup_{M_0\downarrow 0}$ and $\liminf_{M_0\downarrow 0}$ at fixed $U_1$, and using Lemma 2.1 ($\int_{U_1}^\infty (\partial_t\phi_0)^2 dt \le C_4 / L(U_1)^3$) gives
$$4 I_{\mathrm{ext}} - \frac{4 C_4}{L(U_1)^3} \le \liminf_{M_0\downarrow 0} \frac{M_f(M_0) - M_0}{M_0^2} \le \limsup_{M_0\downarrow 0} \frac{M_f(M_0) - M_0}{M_0^2} \le 4 I_{\mathrm{ext}} + \frac{C_9}{2 L(U_1)^3}.$$
Letting $U_1 \to \infty$ (so $L(U_1) \to \infty$) proves $\lim_{M_0\downarrow 0} \frac{M_f(M_0) - M_0}{M_0^2} = 4 I_{\mathrm{ext}}$. $\square$

---

### 5. Proof of Repaired Corollary 2 (Late-Outgoing-Cone Gluing onto Dynamical Core Black Holes)

**Why a whole ingoing slice $v = v_1$ out to $r = \infty$ fails, and how the late-outgoing-cone domain repairs it:**
In a dynamical core black hole $\mathcal{M}_{\mathrm{core}}(p)$ formed by smooth asymptotically flat data, the outgoing scalar radiation emitted by the core during collapse carries $O(1)$ energy ($E_{\mathrm{rad}} = M_{\mathrm{ADM,core}} - M_0(p)$) and crosses every ingoing null slice $\{v = v_1,\, r \in [r_{\mathrm{AH}}(v_1), \infty)\}$ at large radius $r \approx \frac{1}{2}(v_1 - u_{\mathrm{emit}})$ with a flux that does **not** decrease as $v_1 \to \infty$ (illustrated numerically in Suite 5A). Hence smallness conditions over the entire ingoing slice $v = v_1$ never hold merely by delaying $v_1$. By contrast, on the characteristic corner hypersurface $\Sigma_{u_T, v_1} = \mathcal{N}_{\mathrm{in}} \cup \mathcal{C}_{u_T}$ below, **all** early outgoing radiation emitted at $u < u_T$ lies strictly outside the future domain of dependence $D^+(\Sigma_{u_T, v_1})$ by causality, while the core's leftover tail decays uniformly on both the compact ingoing segment $\mathcal{N}_{\mathrm{in}}$ (by Dafermos–Rodnianski `gr-qc/0309115`) and the late outgoing cone $\mathcal{C}_{u_T}$ (by `#8444` Theorem 9 Steps 1–3).

#### Step C.1: Core-Tail Decay Estimates on $\Sigma_{u_T, v_1} = \mathcal{N}_{\mathrm{in}} \cup \mathcal{C}_{u_T}$

Let $p \mapsto D_p \in \mathcal{D}$ be a $C^1$ family of smooth, compactly supported (Schwarzschild outside $B_R$) Cauchy data crossing the Choptuik threshold transversally at $p_*$ (`#8444` Corollary 8 and Theorem 9 Remark 1). Fix $\phi_{\mathrm{ext}} \in C_c^\infty((R_1, R_2))$ satisfying ($\mathcal{D}$) and set $r_* := R_1 / 2$. For each $p > p_*$ close enough to $p_*$ that $2 M_0(p) < r_*/2$ and $R_{\mathrm{core}}(p) := 200.3\, r_b(u_0(p)) < r_*$ (possible since $r_b(u_0(p)) \asymp M_0(p) \downarrow 0$ by `#8444` Theorem 9), the core spacetime $\mathcal{M}_{\mathrm{core}}(p)$ satisfies **both** `#8444` Theorem 9 and Dafermos–Rodnianski (`gr-qc/0309115`, Theorem 1.1, with $e = 0$ and $\phi_{\mathrm{core}} \to 0$ at infinity):

1. **Convergence $u_T(p, v_1) \uparrow u_+^{\mathrm{core}}(p)$ as $v_1 \to \infty$:** Let $u_T = u_T(p, v_1) < u_+^{\mathrm{core}}(p)$ be the unique outgoing null cone of $\mathcal{M}_{\mathrm{core}}(p)$ passing through $(v = v_1, r = r_*)$ (in Dafermos–Rodnianski's regular double-null coordinates covering $J^-(\mathcal{I}^+_{\mathrm{core}}) \cup \mathcal{H}^+_{\mathrm{core}}$). If $u_T(p, v_1)$ stayed bounded below $U_* < u_+^{\mathrm{core}}(p)$ along a sequence $v_1 \to \infty$, then completeness of $\mathcal{I}^+_{\mathrm{core}}$ (`#8444` Theorem 9 Step 2) would imply $r(U_*, v_1) \to \infty$, while $r_u < 0$ gives $r_* = r(u_T, v_1) \ge r(U_*, v_1) \to \infty$, a contradiction. Thus $u_T(p, v_1) \uparrow u_+^{\mathrm{core}}(p)$ as $v_1 \to \infty$.

2. **Decay on the compact ingoing segment $\mathcal{N}_{\mathrm{in}} = \{v = v_1,\, r \in [r_{\mathcal{H}^+_{\mathrm{core}}}(v_1),\, r_*]\}$:** Applying Dafermos–Rodnianski (`gr-qc/0309115`, Theorem 9.4 and the interior bound on $\mathcal{Y}_i = \{r \le R\}$ via Propositions 7.1 & 8.1 with $R \ge \max(r_*, 8 M_0(p))$), for any $\epsilon \in (0, 1)$ and all sufficiently large $v_1$,
   $$|\phi_{\mathrm{core}}(v_1, r)| + |\tilde{\Psi}_{\mathrm{core}}(v_1, r)| \le C_\epsilon(p, r_*)\, v_1^{-3+\epsilon} \qquad \forall r \in [r_{\mathcal{H}^+_{\mathrm{core}}}(v_1),\, r_*],$$
   and along $\mathcal{H}^+_{\mathrm{core}}$, using $2 m_{\mathrm{core}}|_{\mathcal{H}^+_{\mathrm{core}}}(v_1) \le r_{\mathcal{H}^+_{\mathrm{core}}}(v_1) \le 2 M_0(p)$ (Penrose inequality, Dafermos `gr-qc/0403032` Theorem 1 & `#8444` Theorem 9 Step 5(i)) together with $M_0(p) - m_{\mathrm{core}}|_{\mathcal{H}^+_{\mathrm{core}}}(v_1) \le C_\epsilon(p)\, v_1^{-5+\epsilon}$ (`gr-qc/0309115`, Theorem 9.3/Section 9):
   $$0 \le \Delta(v_1) := r_{\mathcal{H}^+_{\mathrm{core}}}(v_1) - 2 m_{\mathrm{core}}\big|_{\mathcal{H}^+_{\mathrm{core}}}(v_1) \le 2\big(M_0(p) - m_{\mathrm{core}}\big|_{\mathcal{H}^+_{\mathrm{core}}}(v_1)\big) \le C_\epsilon(p)\, v_1^{-5+\epsilon}.$$

3. **Uniform $r^{-5/8}$ decay on the complete late outgoing cone $\mathcal{C}_{u_T} = \{u = u_T,\, r \in [r_*,\, \infty)\}$:** Since $r_* > R_{\mathrm{core}}(p)$, `#8444` Theorem 9 Steps 1–3 and Lemma 9.8(d) decompose $n_{\mathrm{core}}^{\mathrm{out}}(u_T, r) = n_{1,\mathrm{core}}(u_T, r) + n_{2,\mathrm{core}}(u_T, r)$ on $r \ge r_*$ with:
   - $|n_{1,\mathrm{core}}(u_T, r)| \le \frac{C_1(p)\, r}{(r + L_{\mathrm{core}}(u_T))^2}$ where $L_{\mathrm{core}}(u_T) \to \infty$ as $u_T \uparrow u_+^{\mathrm{core}}$, whence
     $$\sup_{r \ge r_*} r^{5/8}|n_{1,\mathrm{core}}(u_T, r)| \le C_1(p)\sup_{r > 0} \frac{r^{13/8}}{(r + L_{\mathrm{core}}(u_T))^2} \le \frac{C_1(p)}{L_{\mathrm{core}}(u_T)^{3/8}} \longrightarrow 0;$$
   - $|n_{2,\mathrm{core}}(u_T, r)| \le C_2'(p)\, r^{-3/4}$ uniformly for $r \ge r_*$, and $n_{2,\mathrm{core}}(u_T, r) \to 0$ uniformly on every compact interval $[r_*, R_{\mathrm{cut}}]$ as $u_T \uparrow u_+^{\mathrm{core}}$ (`#8444` Theorem 9 Step 3), whence splitting at arbitrarily large $R_{\mathrm{cut}}$ (where $r^{5/8} r^{-3/4} = r^{-1/8} \le R_{\mathrm{cut}}^{-1/8}$) yields $\sup_{r \ge r_*} r^{5/8}|n_{2,\mathrm{core}}(u_T, r)| \to 0$.

   Adding the two pieces and integrating $r\Psi_{\mathrm{core}}^{\mathrm{out}}(u_T, r) = R_{\mathrm{core}}\Psi_{\mathrm{core}}^{\mathrm{out}}(u_T, R_{\mathrm{core}}) + \int_{R_{\mathrm{core}}}^r n_{\mathrm{core}}^{\mathrm{out}}(u_T, r')\,dr'$ (with $\Psi_{\mathrm{core}}^{\mathrm{out}}(u_T, R_{\mathrm{core}}) \to 0$ and $m_{\mathrm{core}}(u_T, \infty) - m_{\mathrm{core}}(u_T, r_*) \to 0$ by `#8444` Theorem 9 Step 3), we obtain as $v_1 \to \infty$ (at fixed $p$):
   $$\varepsilon_{\mathrm{far}}(p; v_1) := \sup_{r \ge r_*} r^{5/8}\!\left(|n_{\mathrm{core}}^{\mathrm{out}}(u_T, r)| + |\Psi_{\mathrm{core}}^{\mathrm{out}}(u_T, r)|\right) \longrightarrow 0, \qquad m_{\mathrm{core}}(u_T, \infty) - m_{\mathrm{core}}(u_T, r_*) \longrightarrow 0,$$
   and $\sup_{r \ge r_*} |\phi_{\mathrm{core}}(u_T, r)| \to 0$ (by Dafermos–Rodnianski Theorems 9.4–9.5).

#### Step C.2: Glued Characteristic Data, Lower Outgoing-Cone Boundary, and Part I Closure

Prescribe smooth characteristic data on $\Sigma_{u_T, v_1} = \mathcal{N}_{\mathrm{in}} \cup \mathcal{C}_{u_T}$ by keeping $\phi|_{\mathcal{N}_{\mathrm{in}}} = \phi_{\mathrm{core}}(v_1, r)$ and setting $\phi|_{\mathcal{C}_{u_T}} = \phi_{\mathrm{core}}(u_T, r) + \phi_{\mathrm{ext}}(r)$ ($r \ge r_*$). Since $\mathrm{supp}\,\phi_{\mathrm{ext}} \subset (R_1, R_2)$ and $r_* = R_1/2 < R_1$, the glued data are smooth across the corner $(u_T, v_1)$. Translate advanced time by $\hat{v} := v - v_1 \in [0, T_1]$ (where $T_1 = V_1 - v_1 = T_1(U_1, R_*)$ depends only on $(\phi_{\mathrm{ext}}, U_1, R_*)$, independent of $v_1$ and $p$).

Define the lower boundary $r_{\mathrm{low}}(\hat{v})$ of the Part I strip as follows: start at $(v_1, r_{\mathcal{H}^+_{\mathrm{core}}}(v_1))$ and follow the outgoing null cone $u = u_{\mathrm{in}}$ of the perturbed spacetime ($\dot{r}_{\mathrm{in}} = \frac{1}{2} g y$) for as long as $\Delta(\hat{v}) := r_{\mathrm{in}}(\hat{v}) - 2 M_{\mathrm{in}}(\hat{v}) > 0$; once $\Delta$ first hits $0$ at some $\hat{v}_*$, switch continuously to the apparent horizon $r_{\mathrm{AH}}(\hat{v})$ (where $y = 0$, $r\partial_r y|_v = 1 > 0$, and $\dot{r}_{\mathrm{AH}} = \frac{2 w_v^2}{g} \ge 0$, so $du_{\mathrm{AH}}/dv \le 0$ and $r_{\mathrm{AH}}(\hat{v})$ stays inside $D^+(\Sigma_{u_T, v_1})$ with $u_{\mathrm{AH}}(\hat{v}) \le u_{\mathrm{in}}$, strictly $< u_{\mathrm{in}}$ whenever $w_v \ne 0$).

1. **Exactness of Part I with $r_{\mathrm{low}}(\hat{v})$ and nonzero core tail:**
   - By `(I1c)`, on $\hat{v} \in [0, \hat{v}_*]$, setting $A(\hat{v}) := \int_0^{\hat{v}} \frac{g}{2 r_{\mathrm{in}}}\,d\hat{v}' \le \frac{T_1}{M_0(p)}$ (since $g \le 2$ and $r_{\mathrm{in}} \ge M_0(p)$):
     $$\Delta(\hat{v}) = e^{A(\hat{v})}\!\left[\Delta(0) - \int_0^{\hat{v}} e^{-A(\hat{v}')}\,\frac{2}{g}\!\left(w_v + \frac{1}{2} g y\,\tilde{\Psi}\right)^2 d\hat{v}'\right].$$
     Thus while $\Delta \ge 0$, $0 \le \Delta(\hat{v}) \le e^{T_1/M_0(p)}\Delta(0)$. Choosing $v_1(p)$ large enough (using $\Delta(v_1) \le 2(M_0(p) - m_{\mathrm{core}}|_{\mathcal{H}^+_{\mathrm{core}}}(v_1)) \le C_\epsilon(p) v_1^{-5+\epsilon}$ from Step C.1) that
     $$2\,e^{\frac{T_1}{M_0(p)}}\!\left(M_0(p) - m_{\mathrm{core}}\big|_{\mathcal{H}^+_{\mathrm{core}}}(v_1(p))\right) \le \min\!\Big(M_0(p)^4,\; 2 I_{\mathrm{ext}}\, M_0(p)^2\, e^{-\frac{T_1}{M_0(p)}}\Big),$$
     we simultaneously obtain $0 \le M_0(p) - M_{\mathrm{low}}(0) \le \frac{1}{2} M_0(p)^4 \ll M_0(p)^{5/2}$, $e^{T_1/M_0(p)}\Delta(v_1(p)) \le \min\!\big(M_0(p)^4,\, 2 I_{\mathrm{ext}} M_0(p)^2 e^{-T_1/M_0(p)}\big)$, and $0 \le y(\hat{v}, r_{\mathrm{low}}(\hat{v})) \le M_0(p)^3$ on $[0, \hat{v}_*]$.
   - Along $r_{\mathrm{low}}(\hat{v})$, the Kodama lower flux in `(I2)` is $+\big(u_v + \frac{1}{2} gy\,\delta\Psi\big)^2 \ge 0$ on $[0, \hat{v}_*]$ and $+u_v^2 \ge 0$ on $[\hat{v}_*, T_1]$ (continuous at $\hat{v}_*$ where $y = 0$), matching the exact mass-growth square in `(I1c)`.
   - On the upper boundary $\mathcal{C}_{u_T}$ ($\hat{v} \in [0, T_1]$), the nonzero core tail adds:
     - to the RHS of `(I2)`: the positive incoming flux $\int_0^{T_1} \big(\frac{1}{2} gy\,\Psi_{\mathrm{core}}^{\mathrm{out}}\big)^2 d\hat{v} = \int_{r_*}^{r_{\mathrm{init}}(T_1)} \frac{1}{2} g y (\Psi_{\mathrm{core}}^{\mathrm{out}})^2 dr \le C\big(m_{\mathrm{core}}(u_T, \infty) - m_{\mathrm{core}}(u_T, r_*)\big)$ plus $2|\tilde{c}_{\mathrm{err}}|\|F\|_{L^1} \le |\tilde{c}_{\mathrm{err}}|^2 + \|F\|_{L^1}^2$;
     - to `(I4)`: $-\tilde{c}_{\mathrm{err}}(\hat{v})/r$ with $|\tilde{c}_{\mathrm{err}}(\hat{v})| \le C \varepsilon_{\mathrm{far}}(p; v_1)$, contributing at most $C(T_1)\varepsilon_{\mathrm{far}}(p; v_1)\ln(1/M_0(p))$ to $D(\hat{v})$;
     - to $\delta g(\hat{v}, r_{\mathrm{init}}(\hat{v}))$ and $\partial_v\ln g(\hat{v}, r_{\mathrm{init}}(\hat{v}))$ in `(I3b)`: $O_{T_1}(\varepsilon_{\mathrm{far}}(p; v_1))$.
   - Choosing $v_1(p)$ sufficiently large (depending on $p$ and $T_1$) ensures $\mathcal{E}(0) \le M_0(p)^4$ (so $\mathcal{E}(0)^{1/2} \le M_0(p)^2 \ll M_0(p)^{3/2}$), $D(0) \le M_0(p)^2 \ll M_0(p)$, $m_{\mathrm{core}}(u_T, \infty) - m_{\mathrm{core}}(u_T, r_*) \le M_0(p)^4$ (so the incoming upper-boundary flux in `(I2)` is $\le C M_0(p)^4 \ll M_0(p)^3$), and $\varepsilon_{\mathrm{far}}(p; v_1)\ln(1/M_0(p)) \le M_0(p)^2$ (so $|\tilde{c}_{\mathrm{err}}|^2 \le C M_0(p)^4 \ll M_0(p)^3$ in `(I2)`, the `(I4)` contribution to $D(\hat{v})$ is $O_{T_1}(M_0(p)^2) \ll M_0(p)$, and the `(I3b)`/$\delta g$ boundary contributions are $O_{T_1}(M_0(p)^2)$). Together with $|M_{\mathrm{low}}(0) - M_0(p)| \le \frac{1}{2} M_0(p)^4$, the Part I bootstrap closes verbatim on $[0, T_1]$, giving
     $$M_{\mathrm{low}}(\hat{v}) = M_{\mathrm{low}}(0) + \int_0^{\hat{v}} \frac{1}{g}\!\left(w_v + \frac{1}{2}gy\tilde{\Psi}\right)^2 dv' = M_0(p) + 4 M_0(p)^2 \int_0^{\hat{v}} \frac{a'(v')^2}{g_0(v', 0)}\,dv' + O_{T_1}\!\big(M_0(p)^{5/2}\big).$$
   - **Guaranteed marginally trapped sphere formation ($\hat{v}_* < U_1 - v_1$):** Since $\int_0^{U_1 - v_1} \frac{a'^2}{g_0} dv' \ge \frac{1}{2} I_{\mathrm{ext}} > 0$, if $\Delta$ remained positive on $[0, U_1 - v_1]$, the formula above would give $\int_0^{U_1 - v_1} e^{-A} \frac{2}{g}(w_v + \frac{1}{2}gy\tilde{\Psi})^2 dv' \ge \big(4 I_{\mathrm{ext}} M_0(p)^2 - O_{T_1}(M_0(p)^{5/2})\big) e^{-T_1/M_0(p)} > 2 I_{\mathrm{ext}} M_0(p)^2 e^{-T_1/M_0(p)} \ge \Delta(0)$ (for all sufficiently small $M_0(p)$), forcing $\Delta(U_1 - v_1) < 0$, a contradiction. Hence a genuine marginally trapped sphere forms at $\hat{v}_* < U_1 - v_1$ inside $D^+(\Sigma_{u_T, v_1})$, and at $U_1$ we are on the apparent horizon $r_{\mathrm{AH}}(U_1)$ with mass $M_1 = M_{\mathrm{AH}}(U_1)$.

#### Step C.3: Part II Closure with the $r^{-5/8}$ Core Far Tail and Diagonalization in $p$

1. **On $\mathcal{C}_{U_1} \cap \{r \in [4 M_1, R_*]\}$:** Applying the generalized `(I5)` (which includes $\frac{4r}{(gy)^2}\tilde{c}'(\hat{v})$ with $|\tilde{c}'(\hat{v})| \le C\varepsilon_{\mathrm{far}}(p; v_1)$) yields $|\delta n^{\mathrm{out}}(U_1, r)| \le C(U_1, R_*) M_0 \ln(1/M_0) + C(U_1, R_*)\varepsilon_{\mathrm{far}}(p; v_1)$.
2. **On $[u_T, U_1] \times \{r \ge R_*\}$:** Split $n^{\mathrm{out}} = n^{\mathrm{pulse}} + n^{\mathrm{tail}}$ into two linear transport solutions with $n^{\mathrm{pulse}}(u_T, \cdot) = 0$ and $n^{\mathrm{tail}}(u_T, \cdot) = n_{\mathrm{core}}^{\mathrm{out}}(u_T, \cdot)$ (satisfying $|n^{\mathrm{tail}}(u_T, r)| \le \varepsilon_{\mathrm{far}} r^{-5/8}$). Bootstrapping $|n^{\mathrm{pulse}}| \le B_p r^{-2}$ and $|n^{\mathrm{tail}}| \le 2\varepsilon_{\mathrm{far}} r^{-5/8}$ over the finite interval $[u_T, U_1]$ ($\Delta\rho \le C_3(U_1)/r$, $2\mathfrak{m}/y < \frac{1}{2}$ for $R_* > 5\mu_0$):
   $$\frac{d}{d\rho}\big(r^{5/8}|n^{\mathrm{tail}}|\big) \le -\!\left(\frac{13}{8} - \frac{2\mathfrak{m}}{y}\right) r^{5/8}|n^{\mathrm{tail}}| + \frac{16}{3}\varepsilon_{\mathrm{far}}\frac{C_0}{r},$$
   which integrates over $\Delta\rho \le C_3(U_1)/r$ to $r^{5/8}|n^{\mathrm{tail}}| \le \varepsilon_{\mathrm{far}}(1 + \frac{16 C_0 C_3(U_1)}{3 R_*^2}) \le \frac{3}{2}\varepsilon_{\mathrm{far}} < 2\varepsilon_{\mathrm{far}}$ for $R_*$ large enough, while $|n^{\mathrm{pulse}}(U_1, r)| \le C_1(U_1)/r^3$ exactly as in Theorem 1 Step II.1(2).
3. **Global far-region closure on $u \ge U_1$, $\tilde{r} \ge \tilde{R} = 2000$:** Include $n^{\mathrm{tail}}(U_1, \cdot)\mathbf{1}_{r \ge R_*}$ as a linear far-region piece $n_c$ satisfying $|n_c(U_1, \tilde{r})| \le \tilde{\varepsilon}\, x^{-5/8}$ ($x = \tilde{r}/\tilde{R} \ge 1$), where $\tilde{\varepsilon} := 2\varepsilon_{\mathrm{far}}(p; v_1) R^{-5/8}$. Choosing $v_1(p)$ large enough so $\tilde{\varepsilon} \le \min(10^{-6}, M_0(p)^2)$ adds at most $Q_{\mathrm{tail}} \le 10^{-5}$ to $Q_c$ in Step II.2 (verified in Suite 2: $D_1 = 1.22942$, $D_2 = 1.22859$, $F(\infty) = 1.02942 < 1.05$, $I_2^{\mathrm{far}} \le 0.30232 < 1$, contraction $= 0.000333 \ll 1$). For $n_c$, $|n_c| \le K_c x^{-5/8} \implies |\Psi_c| \le \frac{8}{3} K_c x^{-5/8}$, and along ingoing rays ($d(x^{5/8})/d\rho = -\frac{5}{8} x^{5/8}$):
   $$\frac{d}{d\rho}\big(|n_c| x^{5/8}\big) \le -\!\left(\frac{13}{8} - \frac{2\hat{\mathfrak{m}}}{\hat{y}}\right)|n_c| x^{5/8} + \frac{8\hat{W}}{3\hat{y}} K_c \implies \text{damping } D_c := \frac{13}{8} - \frac{2\hat{\mathfrak{m}}}{\hat{y}} - \frac{8\hat{W}}{3\hat{y}} \ge 1.59070 > 0$$
   (verified in Suite 2). By the maximum principle, $|n_c(u, \tilde{r})| \le \tilde{\varepsilon}\, x^{-5/8}$ and $|\Psi_c(u, \tilde{r})| \le \frac{8}{3}\tilde{\varepsilon}\, x^{-5/8}$ hold for all $u \ge U_1$ and $x \ge 1$. This immediately gives $\int_{\tilde{R}}^\infty \Psi_c^2 d\tilde{r}/\tilde{r} \le \frac{256}{45}\tilde{\varepsilon}^2 \ll 10^{-10}$ and (by `#8444` Lemma 9.8(c)) $\|n_c\|_{\tilde{R}} \le F(\infty)\tilde{\varepsilon}(\tilde{R}/y_{\tilde{R}})^{1/2} = O(M_0(p)^2) \ll M_0(p)^{1/2}$, closing Step II.2 strictly.
4. **Vanishing of $\int_R^\infty y \Psi_c(u, r)^2 dr$ as $u \uparrow u_+$:** Let $q_c(r) := \limsup_{u\uparrow u_+, r'\to r} |n_c(u, r')|$ and $K := \sup_{r\ge R} q_c(r) x^{5/8} \le \tilde{\varepsilon}$. Since $L(u) \to \infty$ as $u \uparrow u_+$, every ingoing ray reaching $(u, r)$ started on $u = U_1$ at $x_0 \to \infty$, so its initial term vanishes as $(x/x_0)^{13/8 - 0.01} \to 0$, and integrating the transport equation as in `#8444` Theorem 9 Step 3 yields
   $$q_c(r) x^{5/8} \le K \int_x^\infty \exp\!\left(-\int_x^{x'}\!\left(\frac{13}{8} - \frac{2\hat{\mathfrak{m}}}{\hat{y}}\right)\frac{dx''}{x''}\right)\frac{8\hat{W}}{3\hat{y}}\frac{dx'}{x'} \le K\!\left(1 - \frac{8}{13}\inf D_c\right) \le 0.0212\, K$$
   (verified in Suite 2: $1 - \frac{8}{13} D_c = 0.02111 < 1$). Hence $K = 0$, so $n_c, \Psi_c \to 0$ uniformly on compact $r$-intervals as $u \uparrow u_+$. Because $\Psi_c(u, r)^2 \le \frac{64}{9}\tilde{\varepsilon}^2 x^{-5/4} \in L^1([1, \infty), dx)$, dominated convergence yields $\lim_{u\uparrow u_+} \int_R^\infty y \Psi_c^2 dr = 0$, and therefore $\lim_{u\uparrow u_+} 2m(u, \infty) = \lim_{u\uparrow u_+} 2m(u, R) = 2 M_f(p)$.
5. **Diagonal choice of $p \mapsto v_1(p)$:** For each $k \in \mathbb{N}$, pick $U_1^{(k)} \uparrow \infty$ such that $\frac{4 C_4}{L(U_1^{(k)})^3} + \frac{C_9}{2 L(U_1^{(k)})^3} < \frac{1}{k}$; this fixes $R_*^{(k)}, T_1^{(k)}$ and a threshold $p_k \downarrow p_*$ such that for all $p \in (p_*, p_k]$, Theorem 1's $O_{U_1^{(k)}, R_*^{(k)}}(M_0(p)^{1/2})$ remainder in $\frac{M_f - M_0}{M_0^2}$ is $< \frac{1}{k}$ (and $R_{\mathrm{core}}(p) < r_*$, $2 M_0(p) < r_*/2$). For each $p \in (p_{k+1}, p_k]$, choose $v_1(p)$ sufficiently large so that all core-tail bounds above hold for $(U_1^{(k)}, R_*^{(k)}, T_1^{(k)})$. Then $\big|\frac{M_f(p) - M_0(p)}{M_0(p)^2} - 4 I_{\mathrm{ext}}\big| \le \frac{2}{k}$ for all $p \in (p_{k+1}, p_k]$, proving
   $$M_f(p) = M_0(p) + 4 I_{\mathrm{ext}}\, M_0(p)^2 + o\!\big(M_0(p)^2\big) \qquad (p \downarrow p_*).$$
   Taking logarithms and substituting `#8444` Theorem 9 ($\ln M_0(p) = \gamma\ln|p - p_*| + c + \varpi_f(\ln|p - p_*| + c') + o(1)$) yields $\ln M_f(p) = \gamma\ln|p - p_*| + c + \varpi_f(\ln|p - p_*| + c') + 4 I_{\mathrm{ext}} M_0(p) + o(M_0(p)) + o(1)$. Since $\gamma \approx 0.374 > \beta = -\gamma\operatorname{Re}\lambda_2 \approx 0.335$ (`#8444` Theorem 10), $4 I_{\mathrm{ext}} M_0(p) = O(|p - p_*|^\gamma)$ is strictly subdominant to the interior Floquet correction $O(|p - p_*|^\beta)$. *(Explicit scope note: because $v_1(p)$ depends on $p$, this establishes the result along a $p$-dependent late-cone sequence, not for a fixed one-parameter family of global initial data.)* $\square$

## Verification

The self-contained Python 3 verification script [verify.py](verify.py) (using only stdlib, `numpy`, and `scipy`, zero network access) runs end-to-end in `106.8s` with exit code `0` across all five suites:

1. **Suite 1 (Exact 4D Identities `(I1)`–`(I5)` & Corollary 2 Outgoing-Cone Laws):** Verifies $R_{\mu\nu} - 2\partial_\mu\phi\partial_\nu\phi = 0$ (`3.331e-16`) and $\Box_g\phi = 0$ (`5.551e-17`) directly from the 4D metric; verifies the Kodama identity `(I2)` for arbitrary non-solution $(g, y, \psi)$ (`2.878e-13`); verifies post-pulse `(I3a)`, `(I3b)`, `(I4)`, `(I5)` on an evolved nonlinear black hole at two resolutions (`3.96x`, `4.06x`, `4.06x`, `4.21x` 2nd-order convergence); and verifies the Corollary 2 generalizations—`(I3b)` and `(I5)` on a finite moving outgoing cone with nonzero $\tilde{c}(v)$, $\tilde{c}'(v)$, and $\partial_v\ln g(v, r_{\mathrm{init}}(v))$, plus the lower outgoing-cone mass-growth and $\Delta = r - 2m$ laws `(I1c)`—obtaining clean 2nd-order convergence (`4.03x`, `3.84x`, `4.01x`, `4.02x`).
2. **Suite 2 (Purely Analytical Constants for Lemma 2.1, Theorem 1 Part II, & Corollary 2):** Independently checks Lemma 2.1 (`RHS = 0.27812 < 1/3`, `I2 = 0.12983 < 1`), Theorem 1 Part II (`A_* coeff = 0.67789 < 1`, `c_E = 0.12956`, `D1 = 1.22950`, `beta2 = 0.00834`, `F(inf) = 1.02914 < 1.05`, `I2_far <= 0.29887 < 1`, contraction `0.000332 << 1`), and Corollary 2 with far-tail budget $Q_{\mathrm{tail}} = 10^{-5}$ (`F(inf) = 1.02942 < 1.05`, `I2_far <= 0.30232 < 1`, contraction `0.000333 << 1`, $x^{-5/8}$ damping `D_c = 1.59070 > 0`, dominated-convergence factor `1 - (8/13) D_c = 0.02111 < 1`).
3. **Suite 3 (Theorem 1 Exact Vacuum-Seed Nonlinear Scattering Across 3 Families + Grid Convergence):** Confirms Theorem 1 on a weak linear baseline (`ratio = 1.0059`) and three strongly nonlinear dispersive families (`sin6`, `osc`, `bump`; $\max(r|h_r|) \in [12.42, 17.35] = 69\times$–$96\times$ `#8444`'s $0.18$ ceiling, $4 I_{\mathrm{ext}}/4 I_{\mathrm{lin}} \in [4.23\times, 10.63\times]$), measuring $M_{\mathrm{AH}}(v = 2.1)$ after pulse passage and showing both strong finite-$M_0$ amplification near $0.4 M_{\mathrm{cat}}$ (`5.68x`–`19.91x`) and asymptotic convergence of $(M_{\mathrm{AH}} - M_0)/M_0^2$ to $4 I_{\mathrm{ext}}$ (`ratios 1.0252–1.0344` at $M_0 \sim 0.01 M_{\mathrm{cat}}$), plus 3-level grid/timestep convergence and global ADM energy conservation (`|dE|/E_in = 2.32e-2 -> 1.01e-2 -> 4.76e-3`).
4. **Suite 4 (Theorem 1(b) Near-Horizon Matched Asymptotics):** Verifies at peak $|\dot{a}|$ (`sin6`, `amp = 0.05`) that $\phi(v, r_{\mathrm{AH}}) - \phi_0(v, 0) \sim 2 M_0 \dot{a}\ln(1/M_0)$ (3-parameter fit log-slope `s = 1.9548` vs `+2.0000`, `|a_fit - a| = 7.56e-5`) and $\tilde{\Psi}(v, r_{\mathrm{AH}})/(-4 M_0 \dot{a}) = 0.9982$ at $M_0 = 10^{-4}$.
5. **Suite 5 (Corollary 2 Domain Comparison & Fixed-Delay Two-Pulse Numerical Evidence):**
   - **5A (Domain Check):** Evolves a supercritical core ($p = p_* + 10^{-3}$) on $r \le 5.5$ up to $v_1 = 4.0$, directly showing that on the **full** slice $[r_{\mathrm{AH}}(v_1), 5.5]$ the core's outgoing radiation energy stays $O(1)$ (`1.841e-2 -> 1.931e-2`, $\max|\tilde{\Psi}| = 0.513 \to 0.474$) as its peak moves outward ($r_{\mathrm{pk}} = 0.21 \to 1.34$), whereas on the **compact** inner segment $\mathcal{N}_{\mathrm{in}} = [r_{\mathrm{AH}}(v_1), 0.5]$ of $\Sigma_{u_T, v_1}$, the leftover core energy drops by $> 4.6 \times 10^6$ (`1.758e-2 -> 3.800e-9`) and $\max|\tilde{\Psi}|$ drops to `2.863e-4`.
   - **5B (Illustrative Fixed-Delay Two-Pulse Runs — Numerical Evidence Only):** Evolves $c(v) = p c_{\mathrm{core}}(v) + A_{\mathrm{ext}} c_{\mathrm{ext}}(v)$ ($v_{\mathrm{ext}} \in [2, 3]$) on $r \le 3.2$ with dynamical apparent-horizon excision, reporting **finite-time apparent-horizon masses $M_{\mathrm{AH}}(v = 4)$** (not final Bondi masses). At $A_{\mathrm{ext}} = 0.060$ ($\max(r|h_r|) = 11.7$, subcritical core $p_* - 10^{-6}$ disperses, whereas $A_{\mathrm{ext}} = 0.065$ forms a secondary black hole with $M_{\mathrm{AH}}(v=4) = 2.3246\times 10^{-2}$), the ratio $M_{\mathrm{AH,two}}(v=4)/M_{\mathrm{AH,core}}(v=2.2)$ peaks at `9.25x` ($\Delta p = 10^{-6}$) and drops to `1.1281x` ($\Delta p = 10^{-8}$, with relative change `1.33e-8` between $v = 4.0$ and $v = 4.5$). This is numerical evidence only for finite-time apparent-horizon masses in one family and does not prove absence of a Bondi mass gap for fixed one-parameter families.

Exact verbatim output of `python3 verify.py`:

```text
=== SUITE 1: Exact 4D Einstein-Scalar PDE Identities (I1)-(I5) & Outgoing-Cone Laws ===
  (I1) max|R_ab - 2 d_a phi d_b phi| = 3.331e-16, |Box_g phi| = 5.551e-17
  (I2) Kodama identity error (arbitrary g, y, psi) = 2.878e-13 (LHS=7.832589)
  (I3-I5) scale=1: I3a(w_v)=1.365e-03, I3b(gy_v)=1.062e-02, I4(Psi_v)=4.996e-04, I5(n_out)=6.110e-02
  (Cor.2 cone) scale=1: I3b_gen=1.166e-04, I5_gen=2.449e-05, d2m_cone=9.904e-04, dDelta_cone=9.927e-05
  (I3-I5) scale=2: I3a(w_v)=3.443e-04, I3b(gy_v)=2.613e-03, I4(Psi_v)=1.230e-04, I5(n_out)=1.452e-02
  (Cor.2 cone) scale=2: I3b_gen=2.895e-05, I5_gen=6.373e-06, d2m_cone=2.470e-04, dDelta_cone=2.472e-05
  2nd-order ratios (post-pulse): I3a=3.96x, I3b=4.06x, I4=4.06x, I5=4.21x
  2nd-order ratios (Cor.2 cone): I3b_gen=4.03x, I5_gen=3.84x, d2m_cone=4.01x, dDelta_cone=4.02x

=== SUITE 2: Purely Analytical Constants (Lemma 2.1, Theorem 1 Part II, & Corollary 2) ===
  Lemma 2.1 (N0=1/4, Nm=1/3): A(inf)=0.04219, RHS=0.27812 < 0.33333, I2=0.12983 < 1
  [Theorem 1 Part II] A_* coeff=0.67789, c_E=0.12956, D1=1.22950, D2=1.22867, W/(yD1)=0.00834 < 0.05
    beta2=0.00834, k(R~)=0.001502, F(inf)=1.02914 < 1.05, I2_far<=0.29887 < 1, xi_contr=0.000332 << 1
  [Corollary 2 (+far tail)] A_* coeff=0.67789, c_E=0.12957, D1=1.22942, D2=1.22859, W/(yD1)=0.00837 < 0.05
    beta2=0.00838, k(R~)=0.001502, F(inf)=1.02942 < 1.05, I2_far<=0.30232 < 1, xi_contr=0.000333 << 1
    Cor. 2 x^(-5/8) far-tail damping: D_c=1.59070 > 0, dominated-convergence factor 1-(8/13)D_c=0.02111 < 1

=== SUITE 3: Theorem 1 Vacuum-Seed Nonlinear O(M_0^2) Accretion Across 3 Families ===
  [Baseline linear] sin6 amp=0.001: 4*I_ext=1.07441e-02, 4*I_lin=1.07378e-02 (ratio=1.0006)
    M0=1.0e-03: M_AH(v=2.1)/M0=1.0000116, (M_AH-M0)/M0^2=1.16443e-02 (ratio=1.0838)
    M0=2.0e-04: M_AH(v=2.1)/M0=1.0000022, (M_AH-M0)/M0^2=1.08921e-02 (ratio=1.0138)
    M0=1.0e-04: M_AH(v=2.1)/M0=1.0000011, (M_AH-M0)/M0^2=1.08071e-02 (ratio=1.0059)
  [Strong nonlinear] sin6 amp=0.068: max(2m/r)=0.3935, min(g0)=0.2495, max(r|h_r|)=15.82 (88x #8444), 4*I_ext=527.81 vs 4*I_lin=49.65 (10.63x), M_cat=1.895e-03
    M0/M_cat=0.400 (M0=7.578e-04): M_AH(v=2.1)/M0= 19.9113, (M_AH-M0)/M0^2= 24953.87 (ratio to 4*I_ext = 47.2781)
    M0/M_cat=0.150 (M0=2.842e-04): M_AH(v=2.1)/M0=  2.4053, (M_AH-M0)/M0^2=  4944.77 (ratio to 4*I_ext = 9.3685)
    M0/M_cat=0.040 (M0=7.578e-05): M_AH(v=2.1)/M0=  1.0475, (M_AH-M0)/M0^2=   626.23 (ratio to 4*I_ext = 1.1865)
    M0/M_cat=0.012 (M0=2.274e-05): M_AH(v=2.1)/M0=  1.0124, (M_AH-M0)/M0^2=   545.96 (ratio to 4*I_ext = 1.0344)
  [Strong nonlinear] osc  amp=0.050: max(2m/r)=0.3348, min(g0)=0.3927, max(r|h_r|)=17.35 (96x #8444), 4*I_ext=339.94 vs 4*I_lin=60.44 (5.62x), M_cat=2.942e-03
    M0/M_cat=0.400 (M0=1.177e-03): M_AH(v=2.1)/M0=  9.9570, (M_AH-M0)/M0^2=  7611.97 (ratio to 4*I_ext = 22.3924)
    M0/M_cat=0.120 (M0=3.530e-04): M_AH(v=2.1)/M0=  1.2111, (M_AH-M0)/M0^2=   598.11 (ratio to 4*I_ext = 1.7595)
    M0/M_cat=0.030 (M0=8.825e-05): M_AH(v=2.1)/M0=  1.0331, (M_AH-M0)/M0^2=   375.03 (ratio to 4*I_ext = 1.1032)
    M0/M_cat=0.010 (M0=2.942e-05): M_AH(v=2.1)/M0=  1.0103, (M_AH-M0)/M0^2=   348.49 (ratio to 4*I_ext = 1.0252)
  [Strong nonlinear] bump amp=0.075: max(2m/r)=0.2956, min(g0)=0.4459, max(r|h_r|)=12.42 (69x #8444), 4*I_ext=162.15 vs 4*I_lin=38.31 (4.23x), M_cat=6.167e-03
    M0/M_cat=0.400 (M0=2.467e-03): M_AH(v=2.1)/M0=  5.6831, (M_AH-M0)/M0^2=  1898.35 (ratio to 4*I_ext = 11.7076)
    M0/M_cat=0.120 (M0=7.401e-04): M_AH(v=2.1)/M0=  1.2134, (M_AH-M0)/M0^2=   288.32 (ratio to 4*I_ext = 1.7782)
    M0/M_cat=0.030 (M0=1.850e-04): M_AH(v=2.1)/M0=  1.0332, (M_AH-M0)/M0^2=   179.20 (ratio to 4*I_ext = 1.1052)
    M0/M_cat=0.010 (M0=6.167e-05): M_AH(v=2.1)/M0=  1.0103, (M_AH-M0)/M0^2=   166.55 (ratio to 4*I_ext = 1.0271)
  [Grid/timestep convergence] sin6 amp=0.065 (M0=0 and M0=1e-4):
    coarse (N= 500, dv=0.0020): 4*I_ext=214.6763, (M_AH-M0)/M0^2=227.8723 (ratio=1.0615), |dE|/E_in=2.32e-02
    medium (N= 760, dv=0.0012): 4*I_ext=214.3464, (M_AH-M0)/M0^2=229.2610 (ratio=1.0696), |dE|/E_in=1.01e-02
    fine   (N=1120, dv=0.0008): 4*I_ext=214.2206, (M_AH-M0)/M0^2=229.8060 (ratio=1.0728), |dE|/E_in=4.76e-03

=== SUITE 4: Theorem 1(b) Near-Horizon Matched Asymptotics (sin6, amp=0.05, at peak |a_dot|) ===
  Background peak |a_dot| at v_pk=0.5230: a=-0.178263, g0(0)=0.871332, a_dot=-7.791223
  M0=4.0e-04: r_AH=8.07511e-04, (phi(r_AH)-a)/(M0*a_dot)=+6.9217, Psi(r_AH)/(-4*M0*a_dot)=1.0333
  M0=2.0e-04: r_AH=4.01817e-04, (phi(r_AH)-a)/(M0*a_dot)=+8.2518, Psi(r_AH)/(-4*M0*a_dot)=1.0125
  M0=1.0e-04: r_AH=2.00446e-04, (phi(r_AH)-a)/(M0*a_dot)=+9.5604, Psi(r_AH)/(-4*M0*a_dot)=0.9982
  M0=5.0e-05: r_AH=1.00110e-04, (phi(r_AH)-a)/(M0*a_dot)=+10.8151, Psi(r_AH)/(-4*M0*a_dot)=0.9809
  Raw pairwise slopes: [1.919, 1.8878, 1.8102]; 3-param fit: a_fit=-0.178187 (|a_fit-a|=7.56e-05), log-slope s=1.9548 (pred +2.0000)

=== SUITE 5: Corollary 2 Domain Check & Fixed-Delay Two-Pulse Numerical Evidence ===
  [5A: Full v=v1 slice vs. compact inner segment N_in = [r_AH(v1), r_*=0.5] for core p=p_*+1e-3]
    v1=1.5: FULL [r_AH,5.5] E=1.8410e-02, max|Psi|=5.1328e-01 (r_pk=0.21) | COMPACT [r_AH,0.5] E=1.7579e-02, max|Psi|=5.1328e-01
    v1=2.0: FULL [r_AH,5.5] E=1.8831e-02, max|Psi|=4.9095e-01 (r_pk=0.42) | COMPACT [r_AH,0.5] E=1.0754e-02, max|Psi|=4.9095e-01
    v1=2.5: FULL [r_AH,5.5] E=1.9054e-02, max|Psi|=4.8336e-01 (r_pk=0.64) | COMPACT [r_AH,0.5] E=5.6994e-04, max|Psi|=1.3227e-01
    v1=3.0: FULL [r_AH,5.5] E=1.9178e-02, max|Psi|=4.7927e-01 (r_pk=0.86) | COMPACT [r_AH,0.5] E=4.8652e-07, max|Psi|=4.0885e-03
    v1=3.5: FULL [r_AH,5.5] E=1.9256e-02, max|Psi|=4.7643e-01 (r_pk=1.10) | COMPACT [r_AH,0.5] E=3.8968e-08, max|Psi|=1.1087e-03
    v1=4.0: FULL [r_AH,5.5] E=1.9308e-02, max|Psi|=4.7415e-01 (r_pk=1.34) | COMPACT [r_AH,0.5] E=3.7997e-09, max|Psi|=2.8625e-04
  [5B: Fixed-delay two-pulse Choptuik runs — NUMERICAL EVIDENCE ONLY, reporting M_AH(v=4) on r<=3.2, NOT final Bondi mass]
    Subcritical core (p_*-1e-6): pure bh=False, +A_ext=0.060 bh=False, +A_ext=0.065 bh=True (secondary BH M_AH(v=4)=2.3246e-02)
    Supercritical sweep p = p_* + dp (M_AH_core at v=2.2 vs M_AH_twopulse at v=4.0, A_ext=0.060, r|h_r|=11.7):
      dp=1e-03: M_AH_core(v=2.2)=1.5888e-02, M_AH_two(v=4.0)=4.2601e-02, ratio= 2.6814
      dp=1e-04: M_AH_core(v=2.2)=5.9326e-03, M_AH_two(v=4.0)=3.0707e-02, ratio= 5.1760
      dp=1e-05: M_AH_core(v=2.2)=2.5419e-03, M_AH_two(v=4.0)=2.1969e-02, ratio= 8.6429
      dp=1e-06: M_AH_core(v=2.2)=7.7894e-04, M_AH_two(v=4.0)=7.2031e-03, ratio= 9.2473
      dp=1e-07: M_AH_core(v=2.2)=3.8962e-04, M_AH_two(v=4.0)=4.9450e-04, ratio= 1.2692
      dp=1e-08: M_AH_core(v=2.2)=2.5707e-04, M_AH_two(v=4.0)=2.9000e-04, ratio= 1.1281
    Finite-v check at dp=1e-8: M_AH_two(v=4.5)=2.9000e-04 (rel. change from v=4.0: 1.33e-08)
    Pure-core slope gamma_eff (dp in [1e-3,1e-7]) = 0.4103
    Finite-time M_AH(v=4) amplification peaks at 9.25x (dp=1e-6) and drops to 1.1281x (dp=1e-8)

ALL 5 VERIFICATION SUITES PASSED in 106.8s!
```

## Sources

Directly opened primary sources, preprints, and prior Physics Commons submissions:

1. M. Reiterer and E. Trubowitz, *Choptuik's critical spacetime exists*, Commun. Math. Phys. 368, 143–186 (2019), <https://arxiv.org/abs/1203.3766> (opened TeX source `choptuik.tex`).
2. C. Gundlach, D. Hilditch, and J. M. Martín-García, *Critical phenomena in gravitational collapse*, Living Reviews in Relativity (2025), <https://arxiv.org/abs/2507.07636> (opened full TeX source `critphen_lrr_maintext.tex`; Secs. III.D & Fig. 5, VII.4–VII.8).
3. C. Kehle and R. Unger, *Extremal black hole formation as a critical phenomenon*, <https://arxiv.org/abs/2402.10190> (opened full TeX source `main.tex`; Sec. 1.2, Remarks 1.4–1.5).
4. M. Pürrer, S. Husa, and P. C. Aichelburg, *News from critical collapse: Bondi mass, tails and quasinormal modes*, Phys. Rev. D 71, 104005 (2005), <https://arxiv.org/abs/gr-qc/0411078> (opened full TeX source `ccnews.tex`).
5. J. A. Crespo, H. P. de Oliveira, and J. Winicour, *The affine-null formulation of the gravitational equations: spherical case*, Phys. Rev. D 100, 104017 (2019), <https://arxiv.org/abs/1910.03439> (opened full TeX source `affine_spherical.tex`).
6. M. Dafermos, *Spherically symmetric spacetimes with a trapped surface*, Class. Quant. Grav. 22, 2221–2232 (2005), <https://arxiv.org/abs/gr-qc/0403032> (opened full TeX source `trapped.tex`).
7. M. Dafermos and I. Rodnianski, *A proof of Price's law for the collapse of a self-gravitating scalar field*, Invent. Math. 162, 381–457 (2005), <https://arxiv.org/abs/gr-qc/0309115> (opened full TeX source `pricelaw3.tex`; Theorem 1.1, Propositions 6.3, 7.1, 8.1, and Section 9 Theorems 9.1–9.5).
8. Physics Commons accepted solution issue `#8444` (*[PC-981] Solution: Local computer-assisted proof of Choptuik threshold universality, with the sharp attraction rate, the final Bondi mass law and naked singularities on the threshold*), <https://github.com/OpenRSI-Foundation/physics-commons/issues/8444>, and its repository commit `8906b85c322eb57a72a5bcb8cdd543aaf75f6861` (<https://raw.githubusercontent.com/nikkilkuang/physics-commons-solutions/8906b85c322eb57a72a5bcb8cdd543aaf75f6861/PC-981/proof.md>; opened full `proof.md`, especially §8–§9.7 Theorem 9 Steps 1–7, Remarks 1–2, and Theorem 10, and its bibliographic summary of late-2026 computer-assisted preprints by Gonçalves, Sun, Neko2333OWO, Hernanz, and Matuzas).
9. Physics Commons issue `#11890` (prior submission and Revision 1 reviewer comments), <https://github.com/OpenRSI-Foundation/physics-commons/issues/11890>.

## Comparison with known results

| Work | Setting / exterior regime | Method | Final Bondi mass & scope |
|---|---|---|---|
| **Pürrer–Husa–Aichelburg (2005)** (`gr-qc/0411078`) | Fixed one-parameter families with back-scattered exterior | Characteristic numerical evolution | Left Bondi mass gap open; conjectured non-vanishing minimum final Bondi mass from backscattered radiation |
| **Crespo–de Oliveira–Winicour (2019)** (`1910.03439`) | Fixed one-parameter families (affine-null) | Numerical evolution | Observed no numerical evidence for a Bondi mass gap over 3–4 decades; no analytic accretion law |
| **Gundlach–Hilditch–Martín-García (2025)** (`2507.07636`, Sec. III.D & Fig. 5) | Two-pulse exterior-infall review | Survey / heuristic | Discusses secondary radiation falling onto a small black hole potentially yielding an approximately $p$-independent final Bondi mass $m_2$ |
| **Physics Commons `#8444` (2026, accepted)** | Fixed one-parameter families in **weak-exterior class** $\mathcal{U}_{\mathrm{AF}}$ ($r|h_r| < 0.18$ for $r \ge x_b$) | Computer-assisted proof | Proves universal final Bondi mass law & no Bondi mass gap in $\mathcal{U}_{\mathrm{AF}}$ (`Thm 9`); explicitly leaves strong exteriors ($r|h_r| \ge 0.18$, e.g. strong second pulse) open in **Thm 9 Remark 2** |
| **This submission (PC-000981, Revision 1)** | **Arbitrarily strong dispersive exteriors** ($\mathcal{D}$, arbitrary $r|h_r| \gg 0.18$) impinging on **(a) exact vacuum seeds** $M_0 \downarrow 0$ (Thm. 1) or **(b) `#8444` core black holes via $p$-dependent late-outgoing-cone gluing** on $\Sigma_{u_T(p), v_1(p)}$ (Cor. 2) | **Purely analytical proof** (zero computer-assisted constants) + PDE verification & finite-time two-pulse numerics | Proves exact nonlinear accretion law $M_f = M_0 + 4 I_{\mathrm{ext}} M_0^2 + o(M_0^2)$ with $I_{\mathrm{ext}} = \int (\partial_t\phi_0(t,0))^2 dt$ and $2 M_0\dot{a}\ln(1/M_0)$ horizon shift in settings (a)–(b). **Does not cover fixed one-parameter families with strong exteriors** (fixed-delay mass-gap / Fig. 5 question remains open analytically; Suite 5B reports finite-time $M_{\mathrm{AH}}(v = 4)$ as numerical evidence only). |
