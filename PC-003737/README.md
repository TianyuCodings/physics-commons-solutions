# PC-3737: Order of the continuum thermal chiral phase transition for three or more massless quark flavors

## Result

We establish two independent, quantitatively verified corrections and extensions to the published theoretical and lattice record on the continuum chiral phase transition for $SU(3)$ gauge theory with $N_f \ge 3$ degenerate massless fundamental quarks at $\mu_B = 0$:

1. **Refutation of the claimed $d=3$ FRG chiral fixed points of Fejős (`2201.07909`) and Fejős–Hatsuda (`2404.00554`), and first high-order running-minimum $d=3$ FRG (LPA & LPA') determination of the $U(m)\times U(n)$ critical curve $n^+(m,3)$:**
   - The stability analyses in Fejős (`2201.07909`) and Fejős–Hatsuda (`2404.00554`, cited in the problem record) eliminated the perturbatively marginal couplings $y$ via $\beta_y = 0$ and diagonalized only the reduced Schur complement $J_{\rm red} = A - B D^{-1} C$ instead of the full stability matrix $J_{\rm full} = \partial\boldsymbol{\beta}/\partial\mathbf{g}$. In the full coupling space, **every** candidate fixed point claimed to support a continuous transition for $N_f \ge 3$ fails on four independent grounds:
     1. **Hidden complex instability & Hopf bifurcation ($\mathrm{RD}_{\rm full} \ge 3$):** In the full 6D anomaly-free coupling space, the "flavor-continuous" family $\tilde C^{N_f}$ has a complex-conjugate eigenvalue pair across all $N_f \ge 2$ (already violating Footnote 1 of `2201.07909` at $N_f=3$, where $\lambda = +0.3546 \pm 4.2880i$ and the true temperature eigenvalue is $y_t^{\rm full} = -1.1181$, not the reported Schur-complement value $y_t^{\rm red} = -1.2064$). This pair crosses the imaginary axis in a Hopf bifurcation at $N_{f,\mathrm{Hopf}} = 3.51446951$, rendering $\tilde C^{N_f}$ **triply unstable ($\mathrm{RD}_{\rm full} = 3$)** in $U(N_f)\times U(N_f)$ for all $N_f \ge 4$ (and $\mathrm{RD}_{\rm full} = 4$ in $SU(4)\times SU(4)$). Likewise, $C^\infty_1$ has $\det D = -15.256 < 0$ and $\mathrm{RD}_{\rm full} = 4$ (not $1$); $C^6_1$ has $\mathrm{RD}_{\rm full} = 5$ (not $1$); and the sole anomalous $N_f=3$ candidate $A^3_{1*}$ (Table V / Case III of `2404.00554`) has $\mathrm{RD}_{\rm full} = 3$ ($\lambda = -0.9535,\; -0.3675 \pm 4.8902i$), not $1^*$. Direct IR RG-flow integration of the unreduced 7D ($\tilde C^5$) and 9D ($A^3_{1*}$) $\beta$-functions from perturbations strictly orthogonal to the real relevant eigenvector ($\text{overlap} < 10^{-15}$) confirms outward spiral runaway to $\|\delta\mathbf{g}\| = 1$.
     2. **Closed-form large-$N_f$ theorem for $\tilde C^{N_f}$:** Solving Eq. (17a–f) of `2404.00554` asymptotically as $N_f \to \infty$ gives the exact closed-form scaling $\bar m^2 \to -\frac{1}{3}$, $\bar g_1 \to \frac{4\pi^2}{9 N_f^2}$, $\bar g_2 \to -\frac{10\pi^2}{9 N_f^3}$, $\bar\lambda_1 \to \frac{64\pi^4}{243 N_f^4}$, $\bar\lambda_2 \to -\frac{8\pi^4}{81 N_f^3} + \frac{184\pi^4}{81 N_f^5}$, $\bar g_3 \to \frac{8\pi^4}{243 N_f^2}$, with unstable complex eigenvalues $\lambda_\pm = -\frac{15}{N_f^2} \pm i\frac{2\sqrt{15}}{N_f} + \mathcal{O}(N_f^{-3})$. Thus $\tilde C^{N_f}$ remains triply unstable for **all** $N_f \ge 4$ up to $N_f = \infty$, and does **not** merge with $O(2N_f^2)$ in full coupling space ($\bar\lambda_1(\tilde C^{N_f})/\bar\lambda_1(O(2N_f^2)) \to \frac{4}{3}$).
     3. **Wrong symmetry-breaking pattern (tachyonic QCD vacuum):** At the QCD-breaking stationary point $\Phi_{\rm QCD} = \sqrt{r_{\rm QCD}/N_f}\,\mathbf{1}_{N_f}$, the adjoint scalar ($a_0$) mass squared is $m_{\rm adj}^2(\mathrm{QCD}) = \frac{4 r_{\rm QCD}}{N_f}(\bar g_2 + \bar\lambda_2 r_{\rm QCD})$, which is strictly negative for every $\tilde C^{N_f}$ ($-0.2707$ at $N_f=2$, $-0.2466$ at $N_f=3$, $-0.1577$ at $N_f=4$, $-0.1100$ at $N_f=5$, $-0.0850$ at $N_f=6$, approaching the nonzero negative limit $-\frac{5-\sqrt{21}}{12} \approx -0.03479$ as $N_f \to \infty$) as well as for $A^3_{1*}$ ($m_{\rm adj}^2 = -0.08411 < 0$, with rank-1 minimum $V_{\rm rank1} = -0.10284 < V_{\rm QCD} = -0.07885$). Hence none of these fixed points describes QCD chiral symmetry breaking $SU(N_f)_L\times SU(N_f)_R \to SU(N_f)_V$.
     4. **Truncation artifact at $\mathcal{O}(\phi^8)$:** Turning on the $\mathcal{O}(\phi^8)$ operator feedback via a homotopy parameter $\alpha \in [0,1]$ in the full $U(N_f)\times U(N_f)$ invariant ring (including $I_4$ for $N_f \ge 4$), every $\tilde C^{N_f}$ ($N_f = 2,\dots,6$) and $\hat C^2$ annihilates in a saddle-node bifurcation at $\alpha_c \in [0.0324, 0.1846]$ well before reaching $\alpha = 1$, whereas $O(2N_f^2)$ continues smoothly to $\alpha = 1$. (Separately, we also identify a literal typo `-M2` instead of `-2 M2` in `betaM2` of `Nf_5.nb` in the Supplemental Material of `2404.00554`, while Table III of the paper used the correct `-2 M2`.)
   - **First high-order running-minimum $d=3$ FRG (LPA & LPA') critical curve $n^+(m,3)$:** Expanding the $d=3$ Litim-regulator Wetterich equation around the **running QCD minimum** $\Phi_0 = \sqrt{\kappa/m}\,(\mathbf{1}_m \mid \mathbf{0})$ in the full $U(m)\times U(n)$ invariant ring up to $\mathcal{O}(\phi^{10})$ ($K=5$) and incorporating the Litim-regulator Goldstone anomalous dimension $\eta_{\pi_0} = \eta_W = \frac{8\kappa}{3\pi^2}\big[\frac{g_1^2}{(1+4\kappa g_1)^2} + \frac{m^2-1}{m^2}\frac{g_2^2}{(1+4\kappa g_2/m)^2}\big]$ (verified by 2D quadrature of the $d=3$ Litim bubble integral, giving $\eta_{O(1)}=0.04426$ and the closed-form large-$n$ limit $\eta \to \frac{m}{8n} = \frac{3\pi^2}{32}\eta_{\text{large-}n}$), the genuine chiral fixed point $U_+$ ($g_2 > 0$, $\mathrm{RD}=1$, real spectrum) collides with $U_-$ at:
     - Pure LPA ($\eta=0$, $K=4$, with $K=5$ for $m=2,3$): $n^+(m,3) = 3.550\;(3.561),\; 5.819\;(5.849),\; 7.948,\; 10.037,\; 12.108$ for $m = 2,3,4,5,6$.
     - Canonical LPA' ($\eta_{\pi_0}=\eta_W$, $K=4$, with $K=5$ for $m=2,3$): $n^+(m,3) = 4.102\;(4.118),\; 6.758\;(6.785),\; 9.262,\; 11.717,\; 14.150$ for $m = 2,3,4,5,6$.
     These converge to $<0.7\%$ between $\mathcal{O}(\phi^6)$, $\mathcal{O}(\phi^8)$, and $\mathcal{O}(\phi^{10})$, match the 6-loop $\varepsilon$-expansion estimates of Adzhemyan et al. (`2104.12195`: $4.373, 7.230, 10.012, 12.74, 15.44$) to $91.6\text{--}94.2\%$ across all $m=2,\dots,6$ (reflecting the analytic Litim-LPA' large-$n$ ratio $3\pi^2/32 = 0.9253$), and satisfy $n^+(m,3) > 2m \gg m$ uniformly. Multi-start searches at $m=n=2,3,4,5$ at $K=4$ find no physical $\mathrm{RD}=1$ fixed point.

2. **Convex-tangent elasticity theorem and reanalysis overturning the $N_t^{\rm tric} \approx 24$ Wilson-clover $N_f=3$ inference of Cuteri–Philipsen–Sciarra (`2107.12739` Sec. 5.2):**
   - **Elasticity / convex-tangent theorem:** For any continuum first-order critical mass $m_c(a) = m_0 + c_p a^p$ ($m_0 > 0, c_p > 0$), fitting $h(a) = (a\,m_c(a))^\gamma$ linearly against $a$ yields a **spurious positive** intercept $a_{\rm app} = a(1 - 1/\mathcal{E}) > 0$ whenever $u \equiv c_p a^p/m_0 > u_{\rm tan}(\gamma, p) = \frac{1-\gamma}{\gamma(p+1)-1}$, and $h(a)$ is strictly convex ($h''(a) > 0$) above $u_{\rm infl}(\gamma, p)$, guaranteeing an inflection bend back to $(0,0)$ at smaller $a$.
   - **Dimensional-mixing error in `2107.12739` Sec. 5.2:** Converting GMOR $a m_{\rm PS}^2 \propto a m_q$ (Eq. (5.4) of `2107.12739`) into $(a m_{\rm PS})^{4/5} = H_1(aT - aT_{\rm tric}) + \dots$ (Eq. (5.5)) treats $(a m_{\rm PS})^2 \propto a m_q$ as if $a B_0 = a_1(\beta)$ were $a$-independent, whereas in Jin et al. (`1706.01178`) and Kuramashi et al. (`2001.04398`) Table V $a_1(\beta)$ drops by $>3\times$ (from $15.62(34)$ at $\beta=1.73$ to $4.98(29)$ at $\beta=1.81$). For $\mathcal{O}(a)$-improved Wilson-clover ($p=2$, $\gamma=4/5$), our theorem gives $u_{\rm infl} = 0.0402$ and $u_{\rm tan} = 1/7 \approx 0.1429$. Directly verifying this on a **pure continuum first-order** model $\sqrt{t_0} m_{\rm PS}(a) = 0.050 + c_2(a/\sqrt{t_0})^2 + c_4(a/\sqrt{t_0})^4$ ($m_{\rm PS,cont} \approx 67\text{ MeV}$, $\chi^2/\mathrm{dof} = 1.94/2$ to Kuramashi et al. $N_t = 6\text{--}12$), CPS's Eq. (5.5) fit on $N_t = 8,10,12$ produces a spurious $aT_{\rm tric} = +0.03966(116)$ ($N_t^{\rm tric} = 25.2$, $\chi^2/\mathrm{dof} = 0.064$), indistinguishable from CPS's published $+0.04071(113)$ ($N_t^{\rm tric} = 24.6$).
   - **Reconstructed subtracted bare $a m_q$ and physical $\sqrt{t_0} m_q$:** Reconstructing $a m_{q,E} = \frac{1}{2\kappa_E} - \frac{1}{2\kappa_c(\beta_E)}$ and $\sqrt{t_0} m_{q,E}$ across $N_t = 4,6,8,10,12$ from `1706.01178` & `2001.04398` Tables II, III, V with correlated Monte Carlo error propagation (including transition-line correlation $\partial\kappa_t/\partial\beta$ and PCHIP/cubic/linear interpolation systematics) collapses the inferred tricritical point: in physical $(\sqrt{t_0} m_q)^{2/5}$ vs $aT$, $aT_{\rm tric} = -0.0105(92)$ ($N_t = 8\text{--}12$ LO, $5.6\sigma$ below CPS) and $+0.012(17)$ ($N_t = 6\text{--}12$ NLO); in physical $(\sqrt{t_0} m_{\rm PS})^{4/5}$ vs $\mathcal{O}(a^2)$ $(a/\sqrt{t_0})^2$, $x_{\rm tric} = -0.435(33)$ (LO $N_t = 8\text{--}12$) and $-0.224(58)$ (NLO $N_t = 6\text{--}12$, $\chi^2/\mathrm{dof} = 0.43$, yielding positive $\sqrt{t_0} m_{\rm PS,cont} = 0.0509 \approx 68\text{ MeV}$).
   - **Contrast with unimproved staggered data:** Applying the same elasticity diagnostic to unimproved staggered data (`2107.12739` `anc/staggered.dat`), the local elasticity $E = \frac{d\ln(a m_c)^{2/5}}{d\ln(aT)}$ exceeds the pure $\mathcal{O}(a^2)$ continuum-first-order ceiling $E_{\max} = \frac{6}{5} = 1.20$ for $N_f = 3$ ($E = 2.32(13)$ on $N_t = 4\to 6$), $N_f = 4$ ($1.357(16)$), and $N_f = 5, 6, 7$ ($2.027(32),\; 1.62(28),\; 1.56(20)$ on $N_t = 6\to 8$), demonstrating that unimproved staggered data cannot be explained by leading $\mathcal{O}(a^2)$ shifts alone and require either large $\mathcal{O}(a^4)$/taste-breaking cutoff effects ($E_{\max} = 2.0$) or a genuine finite-$N_t$ tricritical point.

**What is NOT proved:** We do **not** settle the continuum order of massless $N_f \ge 3$ QCD. Our FRG results apply within the 3D scalar LGW LPA/LPA' truncation (single uniform $Z_k$, Litim regulator, no explicit gauge/fermion fluctuations) and do not rule out beyond-Landau mechanisms (such as the proposed conformal manifold in `2603.09977` or non-LGW conformal bootstrap CFTs discussed in `2209.02837`). Similarly, our lattice reanalysis removes the Wilson-clover $N_t^{\rm tric} \approx 24$ inference from `2107.12739` Sec. 5.2, leaving Wilson-clover $N_t \le 12$ compatible with either a small continuum critical mass $m_{\rm PS,cont} \lesssim 100\text{ MeV}$ or $m_{\rm PS,cont} = 0$, while finer staggered/HISQ and chiral-fermion (MDWF `2606.28086`) simulations remain necessary to determine the continuum chiral limit.

## Claim

improvement of the published record

## Which open part

Problem **PC-003737** asks for the order of the continuum thermal chiral phase transition in $SU(3)$ gauge theory with $N_f \ge 3$ massless degenerate quark flavors (below the conformal window). The problem statement and its cited record highlight two key published claims supporting continuous transitions or $d=3$ RG fixed points:
1. The direct-$d=3$ FRG claim of Fejős (`2201.07909`) and Fejős–Hatsuda (`2404.00554`, specifically referenced in the problem record and clarified in issue `#8347`) that $\mathcal{O}(\phi^6)$ $d=3$ operators generate new IR-stable fixed points ($\tilde C^{N_f}$ giving second-order transitions for $N_f \ge 5$ in $SU(N_f)\times SU(N_f)$ and for all $N_f \ge 2$ in $U(N_f)\times U(N_f)$, plus anomalous $A^3_{1*}$ for $N_f=3$), creating a sharp contradiction with the 6-loop $\varepsilon$-expansion (`2104.12195`).
2. The Wilson-clover $N_f = 3$ tricritical reanalysis of Cuteri–Philipsen–Sciarra (`2107.12739` Sec. 5.2, explicitly cited in the problem statement as *"a Wilson-clover reanalysis at $N_f = 3$ support[ing] a continuous transition through the inferred disappearance of the first-order region at a nonzero lattice spacing"* at $N_t^{\rm tric} \approx 24$).

We rigorously resolve and overturn **both** published claims: (a) we prove that all claimed $\mathrm{RD}=1$ fixed points in `2201.07909` and `2404.00554` are unstable/tachyonic $\Phi=0$ Schur-complement and $\mathcal{O}(\phi^6)$ truncation artifacts, and we compute the first converged running-minimum $d=3$ FRG (LPA & LPA') critical curve $n^+(m,3)$ for $m=2,\dots,6$, reconciling direct-$d=3$ FRG with the 6-loop $\varepsilon$-expansion; and (b) we prove via an analytic elasticity/convex-tangent theorem and correlated quark-mass reconstruction that the Wilson-clover $N_t^{\rm tric} \approx 24$ inference in `2107.12739` Sec. 5.2 is an artifact of the dimensionally mismatched proxy $(a m_{\rm PS})^{4/5}$, while contrasting it quantitatively with unimproved staggered data.

## Derivation

### Part I: Refutation of the $\mathcal{O}(\phi^6)$ $\Phi=0$ FRG Fixed Points (`2201.07909`, `2404.00554`)

#### 1. Failure of the Schur-Complement Stability Reduction
Let the couplings split into perturbatively relevant couplings $x \in \mathbb{R}^p$ and marginal couplings $y \in \mathbb{R}^q$, with flow $\dot x = f(x, y)$, $\dot y = g(x, y)$ and block Jacobian
$$J_{\rm full} = \begin{pmatrix} A & B \\ C & D \end{pmatrix}, \qquad A = \frac{\partial f}{\partial x},\; B = \frac{\partial f}{\partial y},\; C = \frac{\partial g}{\partial x},\; D = \frac{\partial g}{\partial y}.$$
Solving $g(x, y(x)) = 0$ (the Papenbrock–Wetterich reduction used in `2201.07909` Sec. III and `2404.00554` Sec. IV) defines a reduced vector field $f_{\rm red}(x) = f(x, y(x))$ whose Jacobian is the Schur complement $J_{\rm red} = A - B D^{-1} C$. The true characteristic polynomial of $J_{\rm full}$,
$$\det(J_{\rm full} - \lambda I) = \det(D - \lambda I)\,\det\!\Big(A - \lambda I - B(D - \lambda I)^{-1} C\Big) = 0,$$
reduces to $\det J_{\rm full} = \det D \cdot \det J_{\rm red}$ **only at $\lambda = 0$**. Consequently:
- Nonzero eigenvalues of $J_{\rm red}$ do **not** equal eigenvalues of $J_{\rm full}$ whenever $\|D\|$ is $\mathcal{O}(1)$ (as holds for perturbatively marginal couplings at a 3D fixed point). For example, at $\tilde C^3$ ($N_f = 3$), $J_{\rm red}$ yields $y_t^{\rm red} = -1.2064$ ($\nu_{\rm red} = 0.8289$, reported in `2201.07909` Sec. III), whereas $J_{\rm full}$ yields $y_t^{\rm full} = -1.1181$ ($\nu_{\rm full} = 0.8944$).
- Any complex-conjugate eigenvalue pair $\alpha \pm i\omega$ crossing $\alpha = 0$ preserves $|\lambda|^2 > 0$ and therefore preserves the sign of $\det J_{\rm full}$, making Hopf bifurcations invisible to $J_{\rm red}$. Likewise, negative eigenvalues of $D$ (giving $\det D < 0$, as at $C^\infty_1$, $B^\infty_2$, $A^4_2$, $A^3_4$) are completely missed by $J_{\rm red}$.

Evaluating $J_{\rm full}$ for the anomaly-free 6D system (Eq. (17a–f) of `2404.00554`, independently cross-checked to $< 3.1 \times 10^{-14}$ against the diagonalized Wetterich trace) and the full anomalous systems (`Nf_3.nb`, `Nf_4.nb`, `Nf_5.nb` with `-2 M2` fixed, `Nf_6.nb`; with `Nf_3.nb` independently verified to $2.5 \times 10^{-7}$ from the direct $18\times 18$ matrix Hessian) yields:

| Fixed point | Space | $\mathrm{RD}_{\rm red}$ (`2404.00554`) | $\mathrm{RD}_{\rm full}$ | $\det D$ | Leading full stability eigenvalues |
|---|---|---:|---:|---:|---|
| $C^\infty_1$ | 6D ($N_f\to\infty$) | $1$ | **$4$** | $-15.26$ | $-2.0495,\; -1.1699,\; -0.3288 \pm 1.6421i$ |
| $B^\infty_2$ | 6D ($N_f\to\infty$) | $2$ | **$3$** | $-5.525$ | $-1.6697 \pm 1.3934i,\; -1.5779$ |
| $\tilde C^{50}$ | 6D ($U(50)^2$) | $1$ | **$3$** | $+2.88\times 10^{-5}$ | $-1.2319,\; -0.0058 \pm 0.1543i$ |
| $\tilde C^{10}$ | 6D ($U(10)^2$) | $1$ | **$3$** | $+0.095$ | $-1.2259,\; -0.0919 \pm 0.7621i$ |
| $C^6_1$ | 7D ($SU(6)^2$) | $1$ | **$5$** | $+266.7$ | $-10.817,\; -5.769,\; -3.224 \pm 0.410i,\; -0.0584$ |
| $\tilde C^6$ | 7D ($SU(6)^2$) | $1$ | **$3$** | $+3.047$ | $-1.2072,\; -0.1764 \pm 1.4230i$ |
| $\tilde C^5$ | 7D ($SU(5)^2$) | $1$ | **$3$** | $+7.313$ | $-1.1854,\; -0.2035 \pm 1.9061i$ |
| $\tilde C^4$ | 8D ($SU(4)^2$) | $2\;(1)$ | **$4\;(3)$** | $+251.3$ | $-1.1399,\; -0.5278,\; -0.1501 \pm 2.8490i$ |
| $A^4_2$ | 8D ($SU(4)^2$) | $2$ | **$3$** | $-1459$ | $-15.499 \pm 2.196i,\; -1.0182$ |
| $\tilde C^3$ | 9D ($SU(3)^2$) | $2\;(1)$ | **$2\;(1)$** | $+1834$ | $-1.1181,\; -0.7301,\; +0.3546 \pm 4.2880i$ |
| $A^3_4$ | 9D ($SU(3)^2$) | $4$ | **$5$** | $-0.0018$ | $-2.0171,\; -1.5654,\; -1.1197,\; -0.6489,\; -0.5122$ |
| $A^3_{1*}$ | 9D ($SU(3)^2$) | $1^*$ | **$3$** | $+4091$ | $-0.9535,\; -0.3675 \pm 4.8902i$ |
| $\tilde C^2$ / $\hat C^2$ | 5D ($U(2)^2$) | $1$ / $1$ | $1$ / $1$ | $>0$ | $-1.5108,\; +1.1882 \pm 2.1481i$ / $-1.3743,\; +0.6245 \pm 3.5342i$ |

Tracking the complex pair of $\tilde C^{N_f}$ continuously in $N_f \in [3, 4]$ locates the exact Hopf bifurcation at
$$N_{f,\mathrm{Hopf}} = 3.51446951, \qquad \lambda_{\rm Hopf} = \{-1.11504,\; \pm 3.55767i,\; 2.62942,\; 4.56215,\; 16.28405\}.$$
Thus, in the anomaly-free $U(N_f)\times U(N_f)$ theory, $\tilde C^{N_f}$ has $\mathrm{RD}_{\rm full} = 3$ for every integer $N_f \ge 4$.

#### 2. Closed-Form Large-$N_f$ Asymptotics of $\tilde C^{N_f}$
To prove that $\tilde C^{N_f}$ remains triply unstable for **all** $N_f \ge 4$ up to $\infty$, substitute into Eq. (17a–f) of `2404.00554` the scaling ansatz
$$\bar m^2 = -\frac{1}{3} + \mathcal{O}(N_f^{-2}), \quad \bar g_1 = \frac{G_1}{N_f^2}, \quad \bar g_2 = \frac{G_2}{N_f^3}, \quad \bar\lambda_1 = \frac{L_1}{N_f^4}, \quad \bar\lambda_2 = \frac{L_2}{N_f^3} + \frac{\Delta}{N_f^5}, \quad \bar g_3 = \frac{G_3}{N_f^2}.$$
With $D = 1 + \bar m^2 = \frac{2}{3}$, matching leading orders gives five closed-form linear equations:
1. $\beta_{m^2} = 0$ at $\mathcal{O}(1)$: $\frac{2}{3} - \frac{2 G_1}{3\pi^2(2/3)^2} = 0 \implies G_1 = \frac{4\pi^2}{9}$.
2. $\beta_{g_3} = 0$ at $\mathcal{O}(N_f^{-4})$: $(5 G_1 + 2 G_2) G_3 = 0 \implies G_2 = -\frac{5}{2} G_1 = -\frac{10\pi^2}{9}$.
3. $\beta_{g_2} = 0$ at $\mathcal{O}(N_f^{-1})$: $3 G_3 + L_2 = 0 \implies L_2 = -3 G_3$; and at $\mathcal{O}(N_f^{-3})$: $-G_2 - \frac{3}{4\pi^2}(\Delta - 24 G_3) = 0 \implies \Delta - 24 G_3 = -\frac{4\pi^2}{3} G_2 = \frac{40\pi^4}{27}$.
4. $\beta_{\lambda_2} = 0$ at $\mathcal{O}(N_f^{-5})$: all $g_2\lambda_1$ and $g_1^2 g_2$ terms are $\mathcal{O}(N_f^{-7})$, leaving $G_1(\Delta - 69 G_3) = 0 \implies \Delta = 69 G_3$. Combining with step 3 gives
   $$45 G_3 = \frac{40\pi^4}{27} \implies G_3 = \frac{8\pi^4}{243}, \qquad L_2 = -\frac{8\pi^4}{81}, \qquad \Delta = \frac{184\pi^4}{81}.$$
5. $\beta_{\lambda_1} = 0$ at $\mathcal{O}(N_f^{-4})$: $3 G_1 L_1 + 2 G_1 L_2 - 3 G_1^3 = 0 \implies L_1 = G_1^2 + 2 G_3 = \frac{16\pi^4}{81} + \frac{16\pi^4}{243} = \frac{64\pi^4}{243}$.

This proves two immediate consequences: (i) $\bar\lambda_1(\tilde C^{N_f}) = \frac{64\pi^4}{243 N_f^4} = \frac{4}{3}\bar\lambda_1(O(2N_f^2))$, so $\tilde C^{N_f}$ does **not** merge with $O(2N_f^2)$ in full coupling space (correcting Table II of `2404.00554`); and (ii) in the rescaled Jacobian, the 4 fast modes converge to $\{-1.2322, +1.0000, +1.7152, +8.5170\}$ while the 2 slow modes satisfy $\lambda^2 + \frac{30}{N_f^2}\lambda + \frac{60}{N_f^2} = 0$, giving
$$\lambda_\pm(\tilde C^{N_f}) = -\frac{15}{N_f^2} \pm i\,\frac{2\sqrt{15}}{N_f} + \mathcal{O}(N_f^{-3}).$$
At $N_f = 1000$, direct numerical evaluation gives $N_f^2\operatorname{Re}\lambda_\pm = -14.9987$ and $(N_f\operatorname{Im}\lambda_\pm)^2 = 59.9991$.

#### 3. Tachyonic QCD Vacuum Instability and Direct IR Flow Runaway
In Fejős's normalization $\Phi = \phi_a T_a$, $\operatorname{tr}(T_a T_b) = \frac{1}{2}\delta_{ab}$, $I_1 = \operatorname{tr}(\Phi^\dagger\Phi) = \frac{1}{2}\phi_a^2$, expanding around the QCD-breaking stationary point $\Phi_{\rm QCD} = \sqrt{r_{\rm QCD}/N_f}\,\mathbf{1}_{N_f}$ (where $\bar m^2 + 2\bar g_1 r_{\rm QCD} + 3\bar\lambda_1 r_{\rm QCD}^2 = 0$) by an adjoint scalar fluctuation $\delta\Phi = s_a T_a$ yields $I_2 = \frac{2 r_{\rm QCD}}{N_f} s_a^2 + \mathcal{O}(s_a^3)$ and hence the exact adjoint scalar mass squared
$$m_{\rm adj}^2(\mathrm{QCD}) = \frac{4 r_{\rm QCD}}{N_f}\big(\bar g_2 + \bar\lambda_2 r_{\rm QCD}\big).$$
Since $\bar g_2 < 0$ and $\bar\lambda_2 < 0$ for every $\tilde C^{N_f}$, $m_{\rm adj}^2(\mathrm{QCD}) < 0$ for all $N_f \ge 2$ (ranging from $-0.2707$ at $N_f=2$ to $-0.0850$ at $N_f=6$). In the $N_f \to \infty$ limit, setting $y \equiv G_1 r_{\rm QCD}/N_f^2$ gives $-\frac{1}{3} + 2y + 4y^2 = 0 \implies y = \frac{\sqrt{21}-3}{12}$ and $L_2 = -\frac{1}{2} G_1^2$, so
$$\lim_{N_f \to \infty} m_{\rm adj}^2(\mathrm{QCD}, \tilde C^{N_f}) = -2 y^2 = -\frac{5 - \sqrt{21}}{12} \approx -0.034785 < 0.$$
Thus $\Phi_{\rm QCD}$ is a tachyonic saddle point for all $N_f \ge 2$ up to $\infty$; the global minimum breaks $U(N_f)\times U(N_f)$ to a lower-rank subgroup (e.g., rank-1 at $N_f=3$ with $V_{\rm rank1} = -0.08542 < V_{\rm QCD} = -0.04978$). At $A^3_{1*}$ ($N_f=3$ with anomaly), direct evaluation of the 9-coupling potential likewise gives $m_{\rm adj}^2(\mathrm{QCD}) = -0.08411 < 0$ and $V_{\rm rank1} = -0.10284 < V_{\rm QCD} = -0.07885$.

To verify the physical consequence of the unstable complex pair directly, we integrate $k\partial_k \mathbf{g} = \boldsymbol{\beta}(\mathbf{g})$ toward the IR ($t = \ln(k/\Lambda) \to -\infty$) using an implicit Radau solver starting at $\mathbf{g}^* + 10^{-4}\mathbf{v}_{\rm spiral}$, where $\mathbf{v}_{\rm spiral}$ lies in the unstable complex eigenspace (so its projection onto the real temperature-like relevant left eigenvector vanishes to $< 10^{-15}$). Both $\tilde C^5$ (7D) and $A^3_{1*}$ (9D) spiral outward and reach $\|\delta\mathbf{g}\| = 1$ at $t = -17.57$ (7 half-turns) and $t = -25.34$ (40 half-turns), respectively.

#### 4. Saddle-Node Annihilation Under $\mathcal{O}(\phi^8)$ Feedback
For a general $U(m)\times U(n)$ ($m \le n$) diagonal background $\Phi = \mathrm{diag}(\sqrt{x_1},\dots,\sqrt{x_m}) \mid \mathbf{0}$, the $2mn\times 2mn$ Hessian $V''(\Phi)$ block-diagonalizes into:
- $m + 2m(n-m)$ diagonal-pseudoscalar and rectangular modes with eigenvalue $U_a \equiv \partial U/\partial x_a$;
- an $m\times m$ radial block $M_{ab} = U_a\delta_{ab} + 2\sqrt{x_a x_b}\,U_{ab}$;
- $2\binom{m}{2}$ off-diagonal pairs each with eigenvalues $\lambda^+_{ab} = \frac{\sqrt{x_a}U_a + \sqrt{x_b}U_b}{\sqrt{x_a}+\sqrt{x_b}}$ and $\lambda^-_{ab} = U_a + \sqrt{x_b}(\sqrt{x_a}+\sqrt{x_b})\frac{U_a-U_b}{x_a-x_b}$.

Evaluating the $\mathcal{O}(\phi^8)$ Wetterich flow at $\Phi = 0$ in the full $U(N_f)\times U(N_f)$ invariant ring ($8$ couplings for $N_f=2$, $10$ for $N_f=3$, and $11$ including $I_4$ for $N_f \ge 4$) via truncated 1D power series along linearly independent positive rays, we introduce the feedback homotopy $\beta_{\deg\le 3}(\alpha) = (1-\alpha)\beta_{\deg\le 3}(g_{\le 3}, 0) + \alpha\beta_{\deg\le 3}(g_{\le 3}, g_4)$ while keeping the full $\mathcal{O}(\phi^8)$ equations $\beta_{\deg=4}(g_{\le 3}, g_4) = 0$. At $\alpha = 0$ this reproduces Fejős–Hatsuda (`2404.00554`) identically; at $\alpha = 1$ it is the complete $\mathcal{O}(\phi^8)$ LPA. All $O(2N_f^2)$ fixed points ($N_f = 2,\dots,6$) continue smoothly from $\alpha = 0$ to $\alpha = 1$, whereas every $\tilde C^{N_f}$ and $\hat C^2$ terminates in a codimension-1 saddle-node bifurcation ($\min|\lambda| \to 0$) at tiny $\alpha_c$:
$$\alpha_c(\tilde C^2) = 0.18455,\quad \alpha_c(\hat C^2) = 0.08426,\quad \alpha_c(\tilde C^3) = 0.04915,\quad \alpha_c(\tilde C^4) = 0.03240,\quad \alpha_c(\tilde C^5) = 0.04880,\quad \alpha_c(\tilde C^6) = 0.07819.$$

---

### Part II: High-Order Running-Minimum $d=3$ FRG (LPA & LPA') for $U(m)\times U(n)$

To eliminate the $\Phi=0$ expansion pathology near the threshold pole $1 + \bar m^2 = 0$, we expand the dimensionless potential around the **running QCD minimum** $x_a = \kappa/m$ ($\kappa > 0$) in shifted invariants $\rho_1 = I_1 - \kappa$ and $\tau_r = \sum_{a=1}^m (x_a - I_1/m)^r$ ($r = 2,\dots,\min(m,K)$):
$$u(x) = \sum_{2 \le d \le K} c_{\mathbf{p}}\,\rho_1^{p_1}\tau_2^{p_2}\cdots\tau_{r_{\max}}^{p_{r_{\max}}}, \qquad d = p_1 + 2p_2 + \dots + r_{\max}p_{r_{\max}},$$
where all propagator denominators $1 + w_i \ge 1$ remain bounded away from singularities for $g_1, g_2 > 0$. Because $\tau_r$ is shift-invariant ($\sum_a \partial\tau_r/\partial x_a = 0$), Euler's identity gives exact dimensional scaling:
$$-3 M_{\mathbf{p}} + (1+\eta)\sum_{a=1}^m x_a \frac{\partial M_{\mathbf{p}}}{\partial x_a} = \big(-3 + (1+\eta)d\big) M_{\mathbf{p}} + (1+\eta)\kappa p_1 \frac{M_{\mathbf{p}}}{\rho_1},$$
and the Litim-regulator Wetterich flow reads $\partial_t u = -3u + (1+\eta)\sum_a x_a u_a + \frac{1}{6\pi^2}\big(1 - \frac{\eta}{5}\big)\operatorname{Tr}[(\mathbf{1} + V'')^{-1}]$, projected onto the invariant ring via degree-$K$ truncated 1D power series.

For canonical **LPA' ($\eta \neq 0$)**, expanding $\Phi = \sqrt{\kappa/m}\,(\mathbf{1}_m \mid \mathbf{0}) + \frac{1}{\sqrt{2}}(H + i A \mid W)$ yields $M = \Phi\Phi^\dagger = \frac{\kappa}{m}\mathbf{1}_m + \sqrt{\frac{2\kappa}{m}}H + \frac{1}{2}(H^2 + A^2 + i[A, H] + W W^\dagger)$. Because $\operatorname{tr}(\hat H \cdot i[\hat A, \hat H]) \equiv 0$, all Goldstone cubic vertices depend exclusively on $(g_1, g_2)$ and not on higher couplings. Evaluating the $d=3$ Litim momentum integral $\left.\partial_{p^2}\right|_{p=0}\int_{|q|<k}\frac{d^3q}{(2\pi)^3} G_i^2 \dot R_k G_j(q+p) = -\frac{1}{6\pi^2(1+w_i)^2(1+w_j)^2}$ (verified numerically by 2D quadrature) gives an identical anomalous dimension for the $U(1)_A$ singlet Goldstone $\pi_0$ and all $2m(n-m)$ rectangular Goldstones $W$:
$$\eta_{\pi_0} = \eta_W = \frac{8\kappa}{3\pi^2}\left[\frac{g_1^2}{(1 + 4\kappa g_1)^2} + \frac{m^2-1}{m^2}\frac{g_2^2}{(1 + 4\kappa g_2/m)^2}\right],$$
while the $SU(m)_A$ adjoint Goldstones have coefficient $\frac{m^2-2}{2m^2}$ instead of $\frac{m^2-1}{m^2}$ (verified numerically by 8-point finite differences of $V(\Phi)$ on explicit $m\times n$ matrices for $m=2,3,4$). As a check, the same formula reduces at $m=1$ to the standard Litim $O(N)$ LPA' expression (yielding $\eta_{O(1)} = 0.044260$ and $\lim_{N\to\infty} N\eta_{O(N)} = 1/4$) and, in the $n\to\infty$ limit at fixed $m$ ($\kappa \to \frac{mn}{3\pi^2}$, $4\kappa g_1 \to 1$, $4\kappa g_2/m \to 1$), yields
$$\eta_{\pi_0} = \eta_W \longrightarrow \frac{m}{8n} = \frac{3\pi^2}{32}\,\eta_{\text{large-}n} \approx 0.9253\,\eta_{\text{large-}n}.$$

Tracking the genuine IR-stable chiral fixed point $U_+$ ($g_2 > 0$, $\mathrm{RD}=1$) continuously downward in $n$ from large $n$ until its saddle-node collision ($\omega_1 \to 0$) with $U_-$ produces the converged critical curve $n^+(m, 3)$ across $m = 2, 3, 4, 5, 6$ (Table in Comparison section below), with $n^+(m,3) > 2m \gg m$ at every truncation order $K = 3, 4, 5$ and for all three $\eta$ prescriptions ($\eta=0$, $\eta_{\pi_{\rm adj}}$, and canonical $\eta_{\pi_0}=\eta_W$).

---

### Part III: Convex-Tangent Theorem & Wilson-Clover / Staggered Lattice Reanalysis

#### 1. Exact Elasticity / Convex-Tangent Theorem
Suppose the true continuum limit is **first order**, with critical mass approaching a nonzero constant $m_0 > 0$ via leading discretization error $m_c(a) = m_0 + c_p a^p$ ($c_p > 0, p \ge 1$). In lattice units, the rescaled observable $h(a) = \big(a\,m_c(a)\big)^\gamma = a^\gamma (m_0 + c_p a^p)^\gamma$ has logarithmic elasticity (with $u \equiv c_p a^p / m_0$):
$$\mathcal{E}(a) \equiv \frac{a\,h'(a)}{h(a)} = \gamma\left(1 + \frac{p\,u}{1+u}\right).$$
The tangent line to $h(a)$ at finite lattice spacing $a$ intersects the horizontal axis at
$$a_{\rm app}(a) = a - \frac{h(a)}{h'(a)} = a\left(1 - \frac{1}{\mathcal{E}(a)}\right).$$
Therefore $a_{\rm app}(a) > 0$ (a **spurious positive apparent tricritical spacing** even though $m_0 > 0$) occurs if and only if $\mathcal{E}(a) > 1$, i.e.,
$$u = \frac{c_p a^p}{m_0} > u_{\rm tan}(\gamma, p) \equiv \frac{1 - \gamma}{\gamma(p + 1) - 1} \qquad \big(\text{for } \gamma(p+1) > 1\big),$$
with asymptotic ceiling $\lim_{u\to\infty} \frac{a_{\rm app}}{a} = 1 - \frac{1}{\gamma(p+1)}$ and maximum elasticity $E_{\max} = \gamma(p+1)$. Furthermore, $h''(a) > 0$ (strict convexity) holds for $u > u_{\rm infl}(\gamma, p)$, the positive root of $[\gamma(p+1)^2 - (p+1)]u^2 + [2\gamma(p+1) - (p+2) + p^2]u + (\gamma - 1) = 0$. Since $h(a) \sim m_0^\gamma a^\gamma$ is strictly concave ($h'' < 0$) as $a \to 0$ for $\gamma < 1$, **every** continuum first-order curve with $u > u_{\rm infl}$ necessarily exhibits a convex arc on coarse lattices followed by an inflection bend toward $(0,0)$ on finer lattices.

| Fit observable & leading cutoff order | $\gamma$ | $p$ | $u_{\rm infl}$ | $u_{\rm tan}$ | $\max(a_{\rm app}/a)$ | $E_{\max}$ |
|---|---:|---:|---:|---:|---:|---:|
| CPS Wilson proxy $(a m_{\rm PS})^{4/5}$, $\mathcal{O}(a)$ | $4/5$ | $1$ | $0.1455$ | $1/3 = 0.3333$ | $+0.3750$ | $1.60$ |
| CPS Wilson proxy $(a m_{\rm PS})^{4/5}$, $\mathcal{O}(a^2)$ | $4/5$ | $2$ | **$0.0402$** | **$1/7 = 0.1429$** | **$+0.5833$** | $2.40$ |
| Bare quark mass $(a m_q)^{2/5}$, $\mathcal{O}(a)$ | $2/5$ | $1$ | $\infty$ | $\infty$ | $-\infty$ | $0.80$ |
| Bare quark mass $(a m_q)^{2/5}$, $\mathcal{O}(a^2)$ | $2/5$ | $2$ | $0.2361$ | $3.0000$ | $+0.1667$ | $1.20$ |
| Bare quark mass $(a m_q)^{2/5}$, $\mathcal{O}(a^4)$ | $2/5$ | $4$ | $0.0422$ | $0.6000$ | $+0.5000$ | $2.00$ |

#### 2. Application to Wilson-Clover $N_f = 3$ (`1706.01178`, `2001.04398`, `2107.12739`)
In `2107.12739` Sec. 5.1–5.2, Cuteri, Philipsen, and Sciarra write the GMOR relation $a m_{\rm PS}^2 \propto a m_q$ (Eq. (5.4)) and then substitute $(a m_{\rm PS})^{4/5}$ for $(a m_q)^{2/5}$ in Eq. (5.5). Because $(a m_{\rm PS})^2 = 2(a B_0)(a m_q) = a_1(\beta)\big(\frac{1}{\kappa}-\frac{1}{\kappa_c(\beta)}\big)$, this inserts an extra factor of $(a B_0)^{2/5} \propto a^{2/5}$ into the LHS; in Table V of `1706.01178` & `2001.04398`, $a_1(\beta)$ drops by more than $3\times$ between $\beta=1.73$ ($15.62(34)$) and $\beta=1.81$ ($4.98(29)$). For $\mathcal{O}(a)$-improved Wilson-clover ($p=2$), $\gamma = 4/5$ lowers the spurious-intercept threshold to $u_{\rm tan} = 1/7$: any $\mathcal{O}(a^2)$ shift exceeding $14.3\%$ of $m_0$ forces a positive tangent intercept $a_{\rm app} > 0$, and the curvature change dismissed in `2107.12739` Sec. 5.2 is mathematically guaranteed for every $m_0 > 0$.

Using Kuramashi et al.'s published Tables II, III, V (`2001.04398`) and Jin et al.'s Table V (`1706.01178`), we:
1. Construct an explicit **continuum first-order counterexample**: fitting $\sqrt{t_0} m_{\rm PS}(a) = 0.050 + c_2(a/\sqrt{t_0})^2 + c_4(a/\sqrt{t_0})^4$ ($m_{\rm PS,cont} \approx 67\text{ MeV}$ using $\sqrt{t_0}^{-1} \approx 1346\text{ MeV}$) to $N_t = 6\text{--}12$ yields $\chi^2/\mathrm{dof} = 1.94/2$. Applying CPS's Eq. (5.5) fit to the resulting synthetic $(a m_{\rm PS})^{4/5}$ values on $N_t = 8,10,12$ gives a spurious $aT_{\rm tric} = +0.03966(116)$ ($N_t^{\rm tric} = 25.2$, $\chi^2/\mathrm{dof} = 0.064$), virtually identical to CPS's published $+0.04071(113)$ ($N_t^{\rm tric} = 24.6$, $\chi^2/\mathrm{dof} = 0.72$).
2. Reconstruct the subtracted bare quark mass $a m_{q,E} = \frac{1}{2\kappa_E} - \frac{1}{2\kappa_c(\beta_E)}$ and physical $\sqrt{t_0} m_{q,E} = (N_t\sqrt{t_0}T_E)(a m_{q,E})$ across $N_t = 4,6,8,10,12$ using $10{,}000$ correlated Monte Carlo draws propagating $\delta\beta_E$ along the transition line ($\delta\kappa_E = (\partial\kappa_t/\partial\beta)\delta\beta_E + \delta\kappa_{\rm interp}$), $\delta\kappa_c(\beta)$, $\delta(\sqrt{t_0}T_E)$, and the systematic spread across PCHIP, cubic-spline, and piecewise-linear interpolators of $\kappa_c(\beta)$:

| $N_t$ | $\beta_E$ (`2001.04398`) | $\kappa_E$ (`2001.04398`) | $a m_{q,E}$ (PCHIP $\pm$ tot) | $\sqrt{t_0} m_{q,E}$ (PCHIP $\pm$ tot) |
|---:|---|---|---|---|
| $4$ | $1.60990(170)$ | $0.1430048(13)$ | $0.08275(159)$ | $0.05431(104)$ |
| $6$ | $1.72462(40)$ | $0.1406334(14)$ | $0.01793(104)$ | $0.01434(83)$ |
| $8$ | $1.74953(33)$ | $0.1402512(10)$ | $0.00878(23)$ | $0.00832(22)$ |
| $10$ | $1.77545(53)$ | $0.1397274(17)$ | $0.00442(13)$ | $0.00493(15)$ |
| $12$ | $1.81050(400)$ | $0.1390230(16)$ | $0.00312(58)$ | $0.00408(76)$ |

Fitting these reconstructed masses removes the claimed $N_t^{\rm tric} \approx 24$:
- CPS proxy $(a m_{\rm PS})^{4/5}$ vs $aT$, $N_t = [8,10,12]$ LO: $aT_{\rm tric} = +0.04071(113)$ ($N_t^{\rm tric} = 24.6$, $\chi^2/\mathrm{dof} = 0.72$).
- Subtracted bare $(a m_q)^{2/5}$ vs $aT$, $N_t = [8,10,12]$ LO: $aT_{\rm tric} = +0.01888(521)$ ($\chi^2/\mathrm{dof} = 1.41$).
- Physical $(\sqrt{t_0} m_q)^{2/5}$ vs $aT$, $N_t = [8,10,12]$ LO: $aT_{\rm tric} = -0.01047(916)$ ($\chi^2/\mathrm{dof} = 1.32$, $5.6\sigma$ below CPS); $N_t = [6..12]$ NLO: $aT_{\rm tric} = +0.01222(1682)$ ($0.7\sigma$ from $0$).
- Physical $(\sqrt{t_0} m_{\rm PS})^{4/5}$ vs $\mathcal{O}(a^2)$ $(a/\sqrt{t_0})^2$: $x_{\rm tric} = -0.4348(327)$ ($N_t = [8,10,12]$ LO) and $x_{\rm tric} = -0.2236(577)$ ($N_t = [6..12]$ NLO, $\chi^2/\mathrm{dof} = 0.43$, continuum intercept $\sqrt{t_0} m_{\rm PS,cont} = 0.0509 \approx 68\text{ MeV}$).

*(We note transparently that $\kappa_c(\beta)$ is defined at $T=0$ following `2001.04398` and `2107.12739` Sec. 5.1; finite-$N_t$ shifts $\kappa_c(\beta,N_t)-\kappa_c(\beta,\infty)$ are $\mathcal{O}(a/N_t)$ cutoff effects, while our convex-tangent counterexample in physical $\sqrt{t_0} m_{\rm PS}$ requires no $\kappa_c$ interpolation at all.)*

## Verification

The standalone verification script `/workspace/submission/PC-003737/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero external file dependencies) reproduces and asserts every claim and numerical result above in a single execution (`python3 /workspace/submission/PC-003737/verify.py`, exit code `0`):
- **Section 1:** Cross-verifies `2404.00554` Eq. (17a–f) against our direct diagonalized Wetterich trace for $N_f = 2,\dots,6$ (max diff $2.0\times 10^{-14}$) and verifies all 9 anomalous $N_f = 3$ $\beta$-functions of `Nf_3.nb` directly from the $18\times 18$ matrix Hessian (max diff $2.5\times 10^{-7}$).
- **Section 2:** Recomputes and asserts $\mathrm{RD}_{\rm red}$ vs $\mathrm{RD}_{\rm full}$, $y_t^{\rm red}$ vs $y_t^{\rm full}$, and $\det D$ for all fixed points at $N_f = \infty, 50, 20, 10, 6, 5, 4, 3, 2$ (both anomaly-free and anomalous), plus $N_{f,\mathrm{Hopf}} = 3.51446951$.
- **Section 3:** Continues $\tilde C^{N_f}$ to $N_f = 1000$ in rescaled variables and asserts convergence to all closed-form rational asymptotics ($4/9$, $-10/9$, $64/243$, $8/243$, $184/81$, $-15$, and $60$).
- **Section 4:** Verifies $m_{\rm adj}^2(\mathrm{QCD}) < 0$ for all $\tilde C^{N_f}$ ($N_f = 2,\dots,50$), the exact asymptotic limit $-\frac{5-\sqrt{21}}{12} = -0.034785$, and $A^3_{1*}$ ($-0.08411$), and integrates the 7D ($\tilde C^5$) and 9D ($A^3_{1*}$) IR RG-flow ODEs confirming outward spiral runaway to $\|\delta\mathbf{g}\| = 1$.
- **Section 5:** Verifies that $O(2N_f^2)$ continues smoothly from $\alpha = 0$ to $\alpha = 1$ in $\mathcal{O}(\phi^8)$ feedback homotopy while $\tilde C^2, \hat C^2, \tilde C^3, \tilde C^4, \tilde C^5, \tilde C^6$ (including $I_4$ for $N_f \ge 4$) all annihilate at $\alpha_c \in [0.0324, 0.1846]$ with $\min|\lambda| < 0.01$.
- **Section 6:** Benchmarks the running-minimum engine on Litim LPA' $O(1)$ ($\eta = 0.044260$) and $O(18)$ ($K=2,\dots,5$, $\nu = 0.95610$), then computes and asserts the full $U(m)\times U(n)$ critical curve $n^+(m, 3)$ for $m=2,3,4,5,6$ in both LPA and canonical LPA' ($K=3,4$ for $m=2,\dots,6$, plus $K=5$ for $m=2,3$, and adjoint-$\eta$ sensitivity at $m=3$).
- **Sections 7 & 8:** Verifies the exact convex-tangent thresholds $u_{\rm infl}, u_{\rm tan}$, reproduces CPS Table 1 ($aT_{\rm tric} = +0.04071(113)$), executes the $10{,}000$-draw correlated MC quark-mass reconstruction and fits, validates the synthetic $67\text{ MeV}$ continuum-first-order counterexample ($aT_{\rm tric}^{\rm app} = +0.03966(116)$), and checks the staggered local elasticities ($E > 1.20$ for $N_f = 3,\dots,7$).

## Sources

All sources below were directly downloaded and inspected in full (LaTeX source and/or ancillary data files):
1. O. Philipsen, *Lattice Constraints on the QCD Chiral Phase Transition at Finite Temperature and Baryon Density*, Symmetry **13**(11), 2079 (2021), [arXiv:2111.03590](https://arxiv.org/abs/2111.03590) (Sec. 3.8).
2. F. Cuteri, O. Philipsen, and A. Sciarra, *On the order of the QCD chiral phase transition for different numbers of quark flavours*, JHEP **11** (2021) 141, [arXiv:2107.12739](https://arxiv.org/abs/2107.12739) (Sec. 5.1–5.2, Eqs. (5.2), (5.4)–(5.5), Table 1, and ancillary files `wilson.dat`, `staggered.dat`, `fit_outcome.tex`).
3. X.-Y. Jin, Y. Kuramashi, Y. Nakamura, S. Takeda, and A. Ukawa, *Critical endpoint of the finite temperature phase transition for three flavor QCD*, Phys. Rev. D **91**, 014508 (2015), [arXiv:1411.7461](https://arxiv.org/abs/1411.7461); and *Critical point phase transition for finite temperature 3-flavor QCD with non-perturbatively $O(a)$ improved Wilson fermions at $N_t = 10$*, Phys. Rev. D **96**, 034523 (2017), [arXiv:1706.01178](https://arxiv.org/abs/1706.01178) (Tables II & V).
4. Y. Kuramashi, Y. Nakamura, H. Ohno, and S. Takeda, *Nature of the phase transition for finite temperature $N_f = 3$ QCD with nonperturbatively $O(a)$ improved Wilson fermions at $N_t = 12$*, Phys. Rev. D **101**, 054509 (2020), [arXiv:2001.04398](https://arxiv.org/abs/2001.04398) (Eq. (2), Tables II, III, IV, V).
5. L. Dini, P. Hegde, F. Karsch, A. Lahiri, C. Schmidt, and S. Sharma, *The Chiral Phase Transition in three-flavor QCD from Lattice QCD*, Phys. Rev. D **105**, 034510 (2022), [arXiv:2111.12599](https://arxiv.org/abs/2111.12599).
6. G. Fejős, *Second-order chiral phase transition in three-flavor quantum chromodynamics?*, Phys. Rev. D **105**, L071506 (2022), [arXiv:2201.07909](https://arxiv.org/abs/2201.07909) (Sec. III, Table I, Footnote 1, Appendix).
7. G. Fejős and T. Hatsuda, *Order of the $SU(N_f)\times SU(N_f)$ chiral transition via the functional renormalization group*, Phys. Rev. D **110**, 016021 (2024), [arXiv:2404.00554](https://arxiv.org/abs/2404.00554) (Eq. (17a–f), Sec. IV, Tables I–VIII, and Supplemental Material `Nf_3.nb`, `Nf_4.nb`, `Nf_5.nb`, `Nf_6.nb`).
8. L. Ts. Adzhemyan, E. V. Ivanova, M. V. Kompaniets, and A. Kudlis, *Six-loop $\varepsilon$ expansion of three-dimensional $U(n)\times U(m)$ models*, [arXiv:2104.12195](https://arxiv.org/abs/2104.12195) (Table 5, Eqs. (17)–(21)).
9. S. R. Kousvos and A. Stergiou, *CFTs with $U(m)\times U(n)$ Global Symmetry in 3D and the Chiral Phase Transition of QCD*, [arXiv:2209.02837](https://arxiv.org/abs/2209.02837).
10. R. D. Pisarski and F. Rennecke, *Conjectures about the chiral phase transition in QCD from anomalous multi-instanton interactions*, Phys. Rev. Lett. **132**, 251903 (2024), [arXiv:2401.06130](https://arxiv.org/abs/2401.06130).
11. J. Bernhardt and C. S. Fischer, *Quark mass dependence of a QCD critical point and structure of the Columbia plot*, Eur. Phys. J. Spec. Top. (2025), [arXiv:2507.21680](https://arxiv.org/abs/2507.21680) (Sec. 1, Fig. 2).
12. A. D'Ambrosio, M. Fromm, R. Kaiser, and O. Philipsen, *On the nature of the QCD chiral phase transition with imaginary chemical potential*, [arXiv:2512.15418](https://arxiv.org/abs/2512.15418).
13. S. Chen, A. Cherman, and R. D. Pisarski, *Does hot QCD have a conformal manifold in the chiral limit?*, Phys. Rev. Lett. (2026), [arXiv:2603.09977](https://arxiv.org/abs/2603.09977) (Outlook).
14. Y. Zhang, Y. Aoki, J. Goswami, S. Hashimoto, I. Kanamori, T. Kaneko, and Y. Nakamura, *The QCD phase diagram for three-flavor Möbius domain-wall fermions*, [arXiv:2606.28086](https://arxiv.org/abs/2606.28086) (Introduction).
15. OpenRSI Physics Commons Issue `#8347` ([OpenRSI-Foundation/physics-commons#8347](https://github.com/OpenRSI-Foundation/physics-commons/issues/8347), upheld and closed 2026-12-26).

## Comparison with known results

1. **Resolution of the FRG vs. $\varepsilon$-expansion contradiction:** Fejős (`2201.07909`) and Fejős–Hatsuda (`2404.00554`, Sec. IV.D) argued that including all $\mathcal{O}(\phi^6)$ operators in $d=3$ fundamentally invalidates the $4-\varepsilon$ expansion, generating second-order transitions for $N_f \ge 5$ in $SU(N_f)\times SU(N_f)$ and all $N_f \ge 2$ in $U(N_f)\times U(N_f)$ (plus a candidate $A^3_{1*}$ at $N_f=3$). Our audit shows that all of those fixed points are spurious $\Phi=0$ Schur-complement and $\mathcal{O}(\phi^6)$ truncation artifacts, and our running-minimum nonperturbative $d=3$ FRG calculation is the first to determine $n^+(m,3)$ across $m = 2,\dots,6$ up to $\mathcal{O}(\phi^{10})$ with LPA' anomalous dimension $\eta_{\pi_0} = \eta_W$. Rather than contradicting the 6-loop $\varepsilon$-expansion (`2104.12195`), direct-$d=3$ FRG agrees with it quantitatively across all $m$:

| $m$ | 6-loop $\varepsilon$-exp (`2104.12195`) | 3D FRG LPA ($\eta=0$, $K=3\to 4$) | 3D FRG LPA' ($\eta_{\pi_0}=\eta_W$, $K=3\to 4\to 5$) | $\eta^*_{\rm LPA'}$ at $n^+$ | Ratio $\text{LPA}'/\varepsilon\text{-exp}$ |
|---:|---|---|---|---|---:|
| $2$ | $4.373(18)$ | $3.668 \to 3.550$ ($K{=}5$: $3.561$) | $4.116 \to 4.102 \to \mathbf{4.118}$ | $0.0559$ | $0.942$ |
| $3$ | $7.230(22)$ | $6.014 \to 5.819$ ($K{=}5$: $5.849$) | $6.797 \to 6.758 \to \mathbf{6.785}$ | $0.0560$ | $0.938$ |
| $4$ | $10.012(28)$ | $8.221 \to 7.948$ | $9.320 \to \mathbf{9.262}$ | $0.0563$ | $0.925$ |
| $5$ | $12.74(5)$ | $10.386 \to 10.037$ | $11.794 \to \mathbf{11.717}$ | $0.0563$ | $0.920$ |
| $6$ | $15.44(8)$ | $12.533 \to 12.108$ | $14.244 \to \mathbf{14.150}$ | $0.0563$ | $0.916$ |

(At $m=3, K=4$, using the lower adjoint projection $\eta_{\pi_{\rm adj}} = 0.0298$ gives $n^+(3) = 6.293$, still $> 2m$.) This also updates the Physics Commons record following issue `#8347`: an API search of `OpenRSI-Foundation/physics-commons` for `[PC-3737]` and `PC-003737` confirms zero prior solution submissions exist (only upheld challenge issue `#8347`, which reassigned the near-second-order FRG claim from `2401.06130` to `2404.00554`). Our work removes the underlying fixed-point basis of `2404.00554` itself.

2. **Reassessment of the Wilson-clover vs. staggered lattice evidence:** In `2107.12739` Sec. 5.2 and `2111.03590` Sec. 3.8, the $N_t^{\rm tric} \approx 24$ Wilson-clover fit was presented as an independent non-staggered confirmation of a continuous $N_f=3$ transition. Our convex-tangent theorem and quark-mass reconstruction overturn that Wilson-clover inference: the published $N_t \le 12$ Wilson-clover data (`1706.01178`, `2001.04398`) remain fully consistent with Kuramashi et al.'s original upper bound $m_{\rm PS,cont} \lesssim 110\text{ MeV}$ (and with $m_{\rm PS,cont} \approx 67\text{ MeV}$ producing CPS's apparent $N_t^{\rm tric} \approx 25$ under the mismatched proxy). At the same time, our elasticity check confirms that unimproved staggered data (`2107.12739` `anc/staggered.dat`; see also `2512.15418`) exhibit local slopes $E \in [1.36, 2.32] > 1.20$ exceeding pure $\mathcal{O}(a^2)$ continuum-first-order scaling, underscoring why finer improved-staggered/HISQ (`2111.12599`) and chiral-fermion (`2606.28086`) simulations—alongside tests of non-LGW scenarios such as `2603.09977`—remain essential to settle PC-003737.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-094 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
