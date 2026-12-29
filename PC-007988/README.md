# PC-7988: Round four-sphere saddle action in minimal type-A de Sitter higher-spin gravity

# Resolution of the $O(N^0)$ Round Four-Sphere Saddle Action in Minimal Type-A $\mathrm{dS}_4$ Higher-Spin Gravity (PC-7988)

## Result

With $N \in 2\mathbb{Z}_+$ defined directly as the rank of the dual $\mathrm{Sp}(N)$ vector model of $N$ free anticommuting conformally coupled real scalars on $S^3$, and **without assuming either AdS-to-dS analytic continuation** ($S_{\mathrm{dS}}(N) = 2S_{\mathrm{AdS}}(-N)$ of Anninos–Baracco–Letsios–Mühlmann or $I_E = -2I_{\mathrm{AdS}}$ at fixed $G_N \propto (N-1)^{-1}$ of Giombi–Sun):

1. **Decision on the $O(N^0)$ offset ($2(N+1)F_s$ vs. $2(N-1)F_s$):** In the standard flat-measure (measureless) quantization scheme matching the 4D bulk Fronsdal / Harish-Chandra character one-loop determinant $\log\mathcal{Z}_{\mathrm{h.s.}}^{(1)}[S^4] = -2F_s + \frac{\zeta(3)}{8\pi^2}$, the classical on-shell action of the round $S^4$ saddle in minimal type-A $\mathrm{dS}_4$ higher-spin gravity is **uniquely**
   $$-S_{\mathrm{dS}}(N) = 2(N + 1) F_s = 2(N + 1)\left(\frac{\log 2}{8} - \frac{3\zeta(3)}{16\pi^2}\right) \approx 0.127614109552396\,(N + 1),$$
   with bulk coupling $G_{\mathrm{dS}}^{-1} \propto (N + 1)$ (offset $b_{\mathrm{dS}} = +1$), where $F_s = \frac{\log 2}{8} - \frac{3\zeta(3)}{16\pi^2} \approx 0.063807054776198$. Combined with the one-loop determinant $-2F_s + \frac{\zeta(3)}{8\pi^2}$, this cancels the $\pm 2F_s$ terms to yield $\log\mathcal{Z}_{\mathrm{h.s.}}[S^4] = 2N F_s + \frac{\zeta(3)}{8\pi^2}$ (up to the phase $(-i)^{\mathcal{P}}$, higher-spin group volume $\mathrm{vol}_N \mathcal{G}_{\mathrm{HS}}$, and 3D local UV counterterms).
2. **Exact measure-splitting classification (ruling out $2(N-1)F_s$ in all consistent schemes):** From the exact finite-$K$ Grassmann Schwinger–Dyson equations and matrix Hankel / Ingham–Siegel contour representation of the $\mathrm{Sp}(N)$-singlet bilocal collective field $Y = -G$, the split $-S_{\mathrm{dS}}^{(b)} = 2(N + b)F_s$ depends on how the $\mathrm{GL}(K)$-invariant congruence measure $(\det Y)^{-(K+1)/2}$ is partitioned between classical action and measure:
   - **Flat / Fronsdal measure** ($\mu_{\mathrm{flat}}(Y) = (\det Y)^{-K/2} \to 1$ in zeta regularization $K = \zeta_{D_{S^3}}(0) = 0$): **$b = +1$**, giving $-S_{\mathrm{dS}} = 2(N+1)F_s$, one-loop fluctuation determinant $-2F_s + \frac{\zeta(3)}{8\pi^2}$, exact cancellation of all $M$-dependent higher-loop ($L \ge 2$) diagrams, and exact agreement with the 1-loop Möbius-strip (non-planar) tadpole and 2-point shifts $(N+1) \to N$.
   - **$\mathrm{GL}(K)$-invariant Haar measure** ($[d\mu_{\mathrm{GL}}(Y)] = (\det Y)^{-(K+1)/2}[dY]$): **$b = 0$**, giving $-S_{\mathrm{dS}}^{\mathrm{GL}} = 2N F_s$, while the one-loop fluctuation determinant ($-2F_s$) and one-loop measure ($+2F_s$) cancel identically already at finite $K$, leaving $\log\mathcal{Z}_{\mathrm{GL}}^{(1)}[S^4] = +\frac{\zeta(3)}{8\pi^2}$.
   - **Giombi–Sun's $2(N-1)F_s$ ($b = -1$) does not occur in any consistent scheme:** in the flat/Fronsdal scheme it leaves an uncanceled $-4F_s$ in $\log\mathcal{Z}[S^4] = 2(N-2)F_s + \frac{\zeta(3)}{8\pi^2}$ and produces wrong 1-loop 1-point and 2-point correlators ($(N-2)/2$ instead of $N/2$). Its origin is pinpointed: continuing from AdS$_4$ to dS$_4$ flips the sign of the classical bulk action relative to $G_N > 0$ ($-\frac{1}{G_{\mathrm{AdS}}}\mathcal{I} \to +\frac{1}{G_{\mathrm{dS}}}\mathcal{I}$), whereas the steepest-descent one-loop determinant $-\frac{1}{2}\mathrm{Tr}\log\mathcal{I}''$ keeps the **same** sign; thus the universal flat-measure renormalization $\kappa_{\mathrm{eff}} = \kappa_{\mathrm{bare}} - 1$ gives $G_{\mathrm{AdS}}^{-1} = N - 1$ ($\kappa_{\mathrm{eff}} = -N$) in AdS$_4$ versus $G_{\mathrm{dS}}^{-1} = N + 1$ ($\kappa_{\mathrm{eff}} = +N$) in dS$_4$.
3. **Independent non-$S^4$ confirmation (1-loop 4-point double-cut):** Extending Ponomarev–Sezgin–Skvortsov (arXiv:1904.01042) directly to anticommuting $\mathrm{Sp}(N)$ scalars via explicit 3D free-field Wick contractions on $\mathbb{R}^3$ (independent of $S^3/S^4$ partition functions and gluing) solves an overdetermined 4-equation system uniquely with $(\alpha, \beta) = (2, -1)$, yielding $b_{\mathrm{dS}} = -\beta = +1 \implies G_{\mathrm{dS}}^{-1} \propto (N + 1)$, whereas $b = -1$ violates crossing symmetrization by a factor of $3$.
4. **Unified Dyson–statistics theorem & new predictions:** Across all six free-vector/higher-spin dualities parameterized by statistics $\sigma \in \{+1\text{ (bosonic/AdS)}, -1\text{ (Grassmann/dS)}\}$ and Dyson index $\beta_D \in \{1, 2, 4\}$ (with $m_{\mathbb{R}} = 1, 2, 2$ real fields per color index), the exact flat-measure shift is
   $$b(\sigma, \beta_D) = -\sigma\,\frac{2 - \beta_D}{m_{\mathbb{R}}}.$$
   In particular, this yields a new prediction for the dS$_4$ $husp(2;0|4)$ higher-spin theory (dual to Grassmann $O(N)\times Sp(2)$, $\beta_D = 4$, $\sigma = -1$): $b = -1$, $-S_{\mathrm{dS}}^{husp}(N) = 4(N - 1)F_s$, which we confirm directly from the 4D $S^4$ Harish-Chandra character sum $\log\mathcal{Z}_{husp}^{(1)}[S^4] = +4F_s + \frac{\zeta(3)}{8\pi^2}$. Extending to arbitrary odd boundary dimension $d \ge 3$ ($S^{d+1}$), where $K(S^d) = \zeta_{D_{S^d}}(0) = 0$ identically and positive de Sitter entropy selects $\sigma_d = (-1)^{(d-1)/2}$, gives $b_{\min}(\mathrm{dS}_{d+1}) = (-1)^{(d+1)/2}$ and $-S_{\mathrm{dS}_{d+1}}(N) = 2\big(N + (-1)^{(d+1)/2}\big)\tilde{F}_{\mathrm{conf}}^{(d)}$—explaining why $2(N-1)\tilde{F}_{\mathrm{conf}}^{(d)}$ holds for $d \equiv 1 \pmod 4$ (e.g., $\mathrm{dS}_6$, bosonic $O(N)$ dual) while $2(N+1)\tilde{F}_{\mathrm{conf}}^{(d)}$ holds for $d \equiv 3 \pmod 4$ (including $\mathrm{dS}_4$, Grassmann $\mathrm{Sp}(N)$ dual).

## Claim

partial result

## Which open part

PC-7988 asks to derive the classical on-shell action $-S_{\mathrm{dS}}(N)$ of the round $S^4$ saddle of minimal type-A $\mathrm{dS}_4$ higher-spin gravity from first principles—without assuming either the Anninos–Baracco–Letsios–Mühlmann analytic continuation $S_{\mathrm{dS}}(N) = 2S_{\mathrm{AdS}}(-N)$ or the Giombi–Sun fixed-$G_N$ continuation $I_E = -2I_{\mathrm{AdS}}$—and to decide whether $-S_{\mathrm{dS}}(N) = 2(N + 1)F_s$ holds at order $N^0$.

This work resolves the $O(N^0)$ discrepancy in favor of $-S_{\mathrm{dS}}(N) = 2(N + 1)F_s$ (in the flat/Fronsdal measure scheme) and classifies the exact scheme/measure dependence via two independent, non-analytic-continuation derivations: (i) an exact finite-$K$ off-shell nonlinear bilocal collective-field action derived directly from the $\mathrm{Sp}(N)$ Grassmann path integral (via exact Schwinger–Dyson equations and the matrix Hankel / Ingham–Siegel representation), coupled to the equatorial $S^3$ gluing integral, and (ii) an independent 1-loop 4-point unitarity double-cut calculation on $\mathbb{R}^3$.

We classify this as a **partial result** (rather than a full solution) for two transparent reasons:
1. No intrinsic covariant 4D bulk Lagrangian for parity-invariant nonlinear Vasiliev higher-spin gravity in terms of Fronsdal/unfolded master fields is constructed here (existing covariant Hamiltonian / Frobenius–Chern–Simons proposals such as arXiv:1102.2219 and arXiv:1505.04957 vanish on-shell up to arbitrary topological boundary invariants and do not reduce to quadratic Fronsdal actions around $(A)dS_4$, while Fronsdal-frame quartic vertices are necessarily nonlocal).
2. Route 1 derives the exact off-shell bilocal action for the hemisphere wavefunctional $\Psi_{\mathrm{HH}}[\mathcal{B}] = Z_{\mathrm{Sp}(N)}[\mathcal{B}]$ and lifts it to $S^4$ via the gluing formula $\mathcal{Z}_{\mathrm{h.s.}}[S^4] \propto \int [\mathcal{D}\mathcal{B}]\,|Z_{\mathrm{Sp}(N)}[\mathcal{B}]|^2$ of arXiv:2602.19812 (which is tested to one-loop order, not proved non-perturbatively from a 4D Vasiliev bulk action), and Route 2 relies on the single-cut and crossing-symmetrization assumptions of arXiv:1904.01042.

## Derivation

### 1. Exact Finite-$K$ Bilocal Collective Action for the $\mathrm{Sp}(N)$ Model (No Analytic Continuation)

Consider $N = 2n \in 2\mathbb{Z}_+$ real anticommuting (Grassmann) conformally coupled scalars $\chi^I(x)$ ($I = 1, \dots, N$) on a closed Riemannian 3-manifold $\mathcal{M}_3$ (primarily the unit round three-sphere $S^3$, where the conformal Laplacian $D = -\nabla_{S^3}^2 + \frac{R}{8} = -\nabla_{S^3}^2 + \frac{3}{4}$ has eigenvalues $\lambda_l = (l + \frac{1}{2})(l + \frac{3}{2})$ with degeneracies $d_l = (l + 1)^2$, $l \ge 0$). Truncate to a finite orthonormal basis of $K$ real eigenmodes $e_a(x)$ ($a = 1, \dots, K$), and couple to an arbitrary real symmetric bilocal source matrix $\mathcal{B}_{ab} = \mathcal{B}_{ba}$ such that $M \equiv D + \mathcal{B} \in \mathrm{Sym}_K^+(\mathbb{R})$ is symmetric positive definite.

Writing $\chi^I_a = (\theta^\alpha_a, \bar\theta^\alpha_a)$ ($\alpha = 1, \dots, n$) with canonical symplectic form $\Omega = \begin{pmatrix} 0 & \mathbf{1}_n \\ -\mathbf{1}_n & 0 \end{pmatrix}$, define the $\mathrm{Sp}(N)$-singlet Grassmann-even bilocal matrix:
$$G_{ab} \equiv \frac{1}{2}\sum_{I,J=1}^N \Omega_{IJ}\chi^I_a \chi^J_b = \frac{1}{2}\sum_{\alpha=1}^n \left(\theta^\alpha_a \bar\theta^\alpha_b + \theta^\alpha_b \bar\theta^\alpha_a\right) = G_{ba}.$$
Because $\Omega_{IJ}$ is antisymmetric and $\chi^I_a, \chi^J_b$ anticommute, $G_{ab}$ is **symmetric** ($G \in \mathrm{Sym}_K$), placing it in the same Dyson class ($\beta_D = 1$) as the bosonic $O(N)$ bilocal $\frac{1}{2}\phi^I_a\phi^I_b$. The action is $S_{\mathrm{Sp}(N)}[\chi; M] = \sum_{a,b} M_{ab} G_{ab} = \mathrm{Tr}(M G)$, and Berezin integration yields exactly
$$Z_{\mathrm{Sp}(N)}[M] = \int \left(\prod_{a=1}^K \prod_{\alpha=1}^n d\theta^\alpha_a d\bar\theta^\alpha_a\right) e^{-\mathrm{Tr}(M G(\chi))} = (\det M)^{N/2}.$$
At $\mathcal{B} = 0$ on unit $S^3$, spectral zeta regularization gives $\frac{1}{2}\mathrm{Tr}\log D = +F_s = \frac{\log 2}{8} - \frac{3\zeta(3)}{16\pi^2}$, hence $\log Z_{\mathrm{Sp}(N)}[S^3; 0] = +N F_s$.

#### 1.1 Exact Grassmann Schwinger–Dyson Equation for the Bilocal Jacobian

Let $F(G)$ be any smooth function of the symmetric matrix $G$ (understood via its terminating Taylor series on the nilpotent matrix $G(\chi)$), and define the symmetric matrix derivative $\frac{\delta G_{pq}}{\delta G_{ab}} = \frac{1}{2}(\delta_{ap}\delta_{bq} + \delta_{aq}\delta_{bp})$. For any $c, d \in \{1, \dots, K\}$, Berezin integration of a total left derivative vanishes identically:
$$0 = \int d\chi \sum_{\alpha=1}^n \left[\frac{\partial_L}{\partial\theta^\alpha_c}\big(\theta^\alpha_d F(G)\big) + \frac{\partial_L}{\partial\bar\theta^\alpha_c}\big(\bar\theta^\alpha_d F(G)\big)\right].$$
Applying the graded Leibniz rule and the chain rule (noting that $G_{ab}$ is Grassmann-even, while passing $\partial_L/\partial\theta^\alpha_c$ past $\theta^\alpha_d$ and $\partial_L/\partial\bar\theta^\alpha_c$ past $\theta^\alpha_a$ each introduce a minus sign):
$$\sum_{\alpha=1}^n \frac{\partial_L}{\partial\theta^\alpha_c}\big(\theta^\alpha_d F\big) = n\delta_{cd}F - \sum_{\alpha,b} \theta^\alpha_d\bar\theta^\alpha_b\frac{\delta F}{\delta G_{cb}},$$
$$\sum_{\alpha=1}^n \frac{\partial_L}{\partial\bar\theta^\alpha_c}\big(\bar\theta^\alpha_d F\big) = n\delta_{cd}F + \sum_{\alpha,b} \bar\theta^\alpha_d\theta^\alpha_b\frac{\delta F}{\delta G_{cb}} = n\delta_{cd}F - \sum_{\alpha,b} \theta^\alpha_b\bar\theta^\alpha_d\frac{\delta F}{\delta G_{cb}}.$$
Summing the two equations yields the **exact finite-$(K, N)$ Grassmann Schwinger–Dyson identity**:
$$\int d\chi \left[ N\delta_{cd} F(G) - 2\sum_{b=1}^K G_{db}\frac{\delta F}{\delta G_{cb}} \right] = 0 \qquad (\forall\, c, d \in \{1,\dots,K\}).$$
Compare with the bosonic $O(N)$ identity $\int d\phi \,[N\delta_{cd} F + 2\sum_b G_{db}\frac{\delta F}{\delta G_{cb}}] = 0$: the single sign flip comes strictly from Grassmann anticommutation.

Passing to an effective integration weight $J(G)$ on $\mathrm{Sym}_K$ (with flat measure $[dG] = \prod_{a=1}^K dG_{aa} \prod_{a<b} dG_{ab}$) via integration by parts requires
$$\sum_{b=1}^K \frac{\delta G_{db}}{\delta G_{cb}} = \frac{1}{2}\sum_{b=1}^K (\delta_{cd}\delta_{bb} + \delta_{cb}\delta_{bd}) = \frac{K + 1}{2}\delta_{cd},$$
which converts the Schwinger–Dyson equation into
$$N\delta_{cd} J + 2\left(\frac{K + 1}{2}\delta_{cd} J + \sum_{b=1}^K G_{db}\frac{\delta J}{\delta G_{cb}}\right) = 0 \implies \frac{\delta\log J_{\mathrm{Sp}(N)}}{\delta G_{cb}} = -\frac{N + K + 1}{2}(G^{-1})_{bc}.$$
Thus the unique $\mathrm{GL}(K)$-covariant solution is
$$J_{\mathrm{Sp}(N)}(G) \propto (\det G)^{-\frac{N + K + 1}{2}}, \qquad \text{compared to}\quad J_{O(N)}(G) \propto (\det G)^{+\frac{N - K - 1}{2}}.$$

#### 1.2 Airtight Finite-$K$ Representation via the Matrix Hankel / Ingham–Siegel Contour Integral

Because $G(\chi)$ is nilpotent, the pushforward distribution $\rho_{N,K}(G) = \int d\chi\,\delta(G - G(\chi)) = \det(-\frac{\delta}{\delta G})^{N/2}\delta(G)$ is a compactly supported distribution at $G = 0$, and the naive Hubbard–Stratonovich integral $\int d\Sigma\, e^{i\mathrm{Tr}(\Sigma G)}(\det\Sigma)^{N/2}$ is distributional rather than an ordinary function. To obtain a completely rigorous, smooth, finite-$K$ path integral over bilocal fields, we invert the classical multivariate Gamma (Siegel) Laplace transform on the symmetric positive-definite cone $\Omega_K = \mathrm{Sym}_K^+(\mathbb{R})$.

For any complex symmetric matrix $Y$ with $\Re(Y) \in \Omega_K$ and $\Re(s) > \frac{K-1}{2}$, substituting $\Sigma = Y^{-1/2}\tilde\Sigma Y^{-1/2}$ (with symmetric congruence Jacobian $[d\Sigma] = (\det Y)^{-(K+1)/2}[d\tilde\Sigma]$) and Cholesky factorizing $\tilde\Sigma = T T^T$ gives
$$\int_{\Omega_K} [d\Sigma]\,(\det\Sigma)^{s - \frac{K+1}{2}} e^{-\mathrm{Tr}(Y\Sigma)} = \Gamma_K(s)\,(\det Y)^{-s}, \qquad \Gamma_K(s) \equiv \pi^{\frac{K(K-1)}{4}}\prod_{j=0}^{K-1}\Gamma\!\left(s - \frac{j}{2}\right).$$
Setting $s = p \equiv \frac{N + K + 1}{2}$ makes $s - \frac{K+1}{2} = \frac{N}{2} = n \in \mathbb{Z}_+$ (and $p > \frac{K-1}{2}$ holds for every $N \ge 0$, $K \ge 1$). Inverting the Laplace transform with respect to the inner product $\mathrm{Tr}(M Y) = \sum_a M_{aa} Y_{aa} + 2\sum_{a<b} M_{ab} Y_{ab}$ (dual Plancherel measure $\frac{2^{K(K-1)/2}}{(2\pi i)^{K(K+1)/2}}[dY]$) yields for every $M \in \Omega_K$ (absolutely convergent on $\Re(Y) = Y_0 > 0$ for $N \ge K$, and for **every** $K \ge 1$ and **every** even $N \ge 2$ on the deformed matrix Hankel contour $\mathcal{H}_K$ below):
$$Z_{\mathrm{Sp}(N)}[M] = (\det M)^{N/2} = \Gamma_K(p)\,\frac{2^{\frac{K(K-1)}{2}}}{(2\pi i)^{\frac{K(K+1)}{2}}} \int_{\mathcal{H}_K} [dY]\,(\det Y)^{-p}\, e^{+\mathrm{Tr}(M Y)}, \qquad p \equiv \frac{N + K + 1}{2}.$$
Here $Y = -G$ (matching the negative saddle point of Das–Das–Jevicki–Ye, arXiv:1205.5776), and $\mathcal{H}_K$ is the globally singularity-free, super-exponentially convergent matrix Hankel contour
$$Y(A) = Y_*^{1/2}\big(\mathbf{1}_K + i A - \alpha A^2\big) Y_*^{1/2}, \qquad A \in \mathrm{Sym}_K(\mathbb{R}), \quad Y_* = p M^{-1}, \quad \alpha > 0.$$
Indeed, if $A$ has real eigenvalues $\lambda_1, \dots, \lambda_K$, then $\det(\mathbf{1}_K + i A - \alpha A^2) = \prod_{j=1}^K(1 - \alpha\lambda_j^2 + i\lambda_j)$ never vanishes on $\mathrm{Sym}_K(\mathbb{R})$ (since $\Im = 0 \implies \lambda_j = 0 \implies \Re = 1$), while $\Re\mathrm{Tr}(M Y(A)) = p K - p\alpha\mathrm{Tr}(A^2)$ gives Gaussian damping $e^{-p\alpha\mathrm{Tr}(A^2)}$ for all $K \ge 1$ and all even $N \ge 2$. At $K = 1$, this reduces to Cauchy's integral formula $(-\partial_G)^n e^{-m G}|_{G=0} = \frac{n!}{2\pi i}\oint dY\, Y^{-(n+1)} e^{m Y} = m^n$.

### 2. Saddle-Point Expansion, Measure Splitting, and the $S^4$ Gluing Action

#### 2.1 Single-Hemisphere Expansion for Arbitrary Splitting $b$

Partition the exact exponent $p = \frac{N + K + 1}{2}$ arbitrarily into a classical action coupling $p_{\mathrm{cl}} \equiv \frac{N + b}{2}$ and a path-integral measure $\mu_b(Y) \equiv (\det Y)^{-c_\mu}$ with $c_\mu \equiv \frac{K + 1 - b}{2}$:
$$Z_{\mathrm{Sp}(N)}[M] = \Gamma_K(p)\,\frac{2^{\frac{K(K-1)}{2}}}{(2\pi i)^{\frac{K(K+1)}{2}}} \int_{\mathcal{H}_K} [dY]\,\mu_b(Y)\,e^{-S_{\mathrm{cl}}^{(b)}[Y; M]}, \qquad S_{\mathrm{cl}}^{(b)}[Y; M] = -\mathrm{Tr}(M Y) + \frac{N + b}{2}\mathrm{Tr}\log Y.$$
The stationary point of $S_{\mathrm{cl}}^{(b)}$ is real positive definite:
$$Y_*^{(b)} = p_{\mathrm{cl}} M^{-1} = \frac{N + b}{2} M^{-1}.$$
Shifting the steepest-descent contour through the saddle via $Y = Y_*^{(b)} + i X$ ($X \in \mathrm{Sym}_K(\mathbb{R})$, so $[dY] = i^{K(K+1)/2}[dX]$ cancels the $i^{-K(K+1)/2}$ prefactor leaving a real positive integral) and setting $\tilde X \equiv (Y_*^{(b)})^{-1/2} X (Y_*^{(b)})^{-1/2} = \frac{1}{\sqrt{p_{\mathrm{cl}}}}\eta$:
1. **Classical on-shell action (hemisphere):**
   $$-S_{\mathrm{cl}}^{(b)}[Y_*^{(b)}; M] = p_{\mathrm{cl}}\mathrm{Tr}\log M + p_{\mathrm{cl}} K(1 - \log p_{\mathrm{cl}}) \;\xrightarrow[\mathcal{B}=0,\, K=0]{S^3}\; +(N + b) F_s.$$
2. **One-loop fluctuation determinant (strictly independent of $b$!):**
   Expanding $S_{\mathrm{cl}}^{(b)}[Y_*^{(b)} + i X]$ to quadratic order gives a strictly positive-definite Gaussian $S_{\mathrm{cl}}^{(2)}[X] = +\frac{1}{2 p_{\mathrm{cl}}}\mathrm{Tr}(M X M X) = +\frac{1}{2}\mathrm{Tr}(\eta^2)$. Diagonalizing $M = \mathrm{diag}(\lambda_1,\dots,\lambda_K)$, the Jacobian $[dX] = p_{\mathrm{cl}}^{\frac{K(K+1)}{4}}(\det M)^{-\frac{K+1}{2}}[d\eta]$ produces the exact one-loop fluctuation factor
   $$\log Z_{\mathrm{1-loop, fluc}}[M] = -\frac{K + 1}{2}\mathrm{Tr}\log M + (\text{indep.\ of } M) \;\xrightarrow[\mathcal{B}=0,\, K=0]{S^3}\; -F_s.$$
   Crucially, **on any closed 3-manifold $\mathcal{M}_3$ without boundary**, the Seeley–DeWitt coefficient $a_3(\mathcal{M}_3)$ vanishes identically, so $K(\mathcal{M}_3) = \zeta_{D_{\mathcal{M}_3}}(0) = 0$ (on round $S^3$, $K = \sum_{l=0}^\infty (l+1)^2 = \zeta(-2) = 0$).
3. **One-loop measure contribution:**
   $$\log\mu_b(Y_*^{(b)}) = -\frac{K + 1 - b}{2}\mathrm{Tr}\log(p_{\mathrm{cl}} M^{-1}) = +\frac{K + 1 - b}{2}\mathrm{Tr}\log M + (\text{indep.\ of } M) \;\xrightarrow[\mathcal{B}=0,\, K=0]{S^3}\; +(1 - b) F_s.$$
4. **All higher loops ($L \ge 2$):**
   For $b = +1$ (equivalently keeping the full exponent $p = p_{\mathrm{cl}} + K/2$ in the action), the change of variables $Y = M^{-1/2}\tilde Y M^{-1/2}$ factors out the entire $M$-dependence at tree + one-loop order; every $L \ge 2$ vacuum diagram is strictly $M$-independent and cancels the Stirling expansion of $\log\Gamma_K(p)$ order by order (at two loops, $\Delta F_{\mathrm{vac}}^{(2)} = -\frac{K(2K^2 + 3K - 1)}{48 p}$, which is divisible by $K$ and vanishes identically at $K = 0$).

#### 2.2 Perturbative 1-Loop Tadpole and 2-Point Function (The Möbius-Strip Shift)

Expanding the full exponent around $Y_*^{(b)}$ in the orthonormal symmetric basis $\{E_\alpha\}$ ($\mathrm{Tr}(E_\alpha E_\beta) = \delta_{\alpha\beta}$, $\eta = \sum_\alpha u_\alpha E_\alpha$, $\langle u_\alpha u_\beta \rangle = \delta_{\alpha\beta}$) yields
$$-S_{\mathrm{eff}}[u] = -\frac{1}{2} u_\alpha^2 + \frac{i}{3\sqrt{p_{\mathrm{cl}}}} t_{\alpha\beta\gamma} u_\alpha u_\beta u_\gamma + \frac{1}{4 p_{\mathrm{cl}}} t_{\alpha\beta\gamma\delta} u_\alpha u_\beta u_\gamma u_\delta + \dots - \frac{i c_\mu}{\sqrt{p_{\mathrm{cl}}}} t_\alpha u_\alpha - \frac{c_\mu}{2 p_{\mathrm{cl}}} u_\alpha^2 + \dots,$$
where $t_\alpha = \mathrm{Tr}(E_\alpha)$, $t_{\alpha\beta\gamma} = \mathrm{Tr}(E_\alpha E_\beta E_\gamma)$, and $t_{\alpha\beta\gamma\delta}$ is totally symmetrized $\mathrm{Tr}(E_\alpha E_\beta E_\gamma E_\delta)$. Explicit tensor contraction on $\mathrm{Sym}_K$ (verified in Suite 4 for $K = 1, 2, 3, 4$) yields:
- **Pure 1-loop cubic tadpole** (planar $K$ + non-planar/Möbius-strip $1$):
  $$\langle u_\alpha \rangle_{\mathrm{cubic}} = +\frac{i}{\sqrt{p_{\mathrm{cl}}}}\frac{K + 1}{2} t_\alpha.$$
- **Pure 1-loop connected 2-point function** (quartic tadpole + cubic sunset + cubic lollipop):
  $$\langle u_\alpha u_\beta \rangle_{\mathrm{pure\,1-loop}} = -\frac{K + 1}{2 p_{\mathrm{cl}}}\delta_{\alpha\beta}.$$
- **Measure counterterms** ($-i\frac{c_\mu}{\sqrt{p_{\mathrm{cl}}}}t_\alpha u_\alpha$ and $-\frac{c_\mu}{2 p_{\mathrm{cl}}}u_\alpha^2$): contribute $-\frac{i c_\mu}{\sqrt{p_{\mathrm{cl}}}}t_\alpha$ to the tadpole and $+\frac{c_\mu}{p_{\mathrm{cl}}}\delta_{\alpha\beta}$ to the 2-point function.

Combining tree and 1-loop gives $\langle Y \rangle = \left(p_{\mathrm{cl}} - \frac{K+1}{2} + c_\mu\right) M^{-1}$ and $\langle Y_{ab} Y_{cd} \rangle_c = -\frac{1}{2}\left(p_{\mathrm{cl}} - \frac{K+1}{2} + c_\mu\right)(M^{-1}_{ac} M^{-1}_{bd} + M^{-1}_{ad} M^{-1}_{bc})$.
- In the **measureless / flat-measure quantization** (where zeta regularization sets $K = 0$, leaving ONLY the UV counterterm $c_\mu = K/2 \to 0$ and **no** finite measure factor), the non-planar Möbius-strip loop shifts $p_{\mathrm{cl}} \to p_{\mathrm{cl}} - \frac{1}{2}$. Matching the exact $\mathrm{Sp}(N)$ expectation values $\langle Y \rangle = \frac{N}{2} M^{-1}$ and $\langle Y Y \rangle_c = -\frac{N}{4}(M^{-1} M^{-1} + \text{sym})$ **uniquely fixes $p_{\mathrm{cl}} = \frac{N + 1}{2}$, i.e. $b = +1$**!
- By contrast, in bosonic $O(N)$, the steepest-descent contour is real ($G = G_* + \delta G$, no factor of $i$), so the Möbius-strip loop has the **opposite** sign ($p_{\mathrm{cl}} \to p_{\mathrm{cl}} + \frac{1}{2}$), uniquely fixing $b_{O(N)} = -1$.
- Setting $b = -1$ (Giombi–Sun) in flat-measure $\mathrm{Sp}(N)$ gives $p_{\mathrm{cl}} - \frac{1}{2} = \frac{N - 2}{2} \neq \frac{N}{2}$—failing at 1-loop by a full unit in **every** observable!

#### 2.3 Glued Two-Hemisphere $S^4$ Action

Inserting the exact Ingham–Siegel bilocal representation for both hemispheres ($Y_1$ northern, $Y_2$ southern) into the equatorial $S^3$ gluing integral of Anninos–Baracco–Letsios–Mühlmann (arXiv:2602.19812, Eq. (3.10)),
$$\mathcal{Z}_{\mathrm{h.s.}}^{(N)}[S^4] = \frac{(-i)^{\mathcal{P}}}{\mathrm{vol}\,\mathcal{G}_{\mathrm{HS}}}\int [\mathcal{D}\mathcal{B}]\,\left|Z_{\mathrm{Sp}(N)}[D + \mathcal{B}]\right|^2,$$
produces the exact off-shell glued bilocal action
$$S_{\mathrm{glue}}[Y_1, Y_2, \mathcal{B}] = -\mathrm{Tr}\!\big((D + \mathcal{B})(Y_1 + Y_2)\big) + p\big(\mathrm{Tr}\log Y_1 + \mathrm{Tr}\log Y_2\big), \qquad p = \frac{N + K + 1}{2},$$
where $\mathcal{B}$ runs over the local conformal higher-spin sources $\{b, b_{ij}, b_{ijkl}, \dots\}$ modulo $\mathcal{G}_{\mathrm{HS}}$.

Expanding around the round $S^4$ saddle $(Y_{1*}, Y_{2*}, \mathcal{B}_*) = (p D^{-1}, p D^{-1}, 0)$ with $Y_\alpha = Y_* + i X_\alpha$:
1. **Classical on-shell action (flat/Fronsdal measure, $K = 0 \implies p = \frac{N+1}{2}$):**
   $$-S_{\mathrm{dS}}(N) = -S_{\mathrm{glue}}[Y_{1*}, Y_{2*}, 0] = 2 p\,\mathrm{Tr}\log D = 2(N + 1) F_s.$$
2. **One-loop fluctuations of $(X_1, X_2, \delta\mathcal{B})$:**
   The quadratic action is $S_{\mathrm{glue}}^{(2)} = \frac{1}{2p}\mathrm{Tr}(D X_1 D X_1) + \frac{1}{2p}\mathrm{Tr}(D X_2 D X_2) - i\mathrm{Tr}(\delta\mathcal{B}(X_1 + X_2))$. Completing the square in $X_1, X_2$ gives:
   - Two bulk bilocal fluctuation determinants: $\log Z_{\mathrm{1-loop}}^{X_1, X_2} = -2 \cdot \frac{K+1}{2}\mathrm{Tr}\log D \xrightarrow{K=0} -2 F_s$.
   - Induced quadratic action for the equatorial conformal higher-spin glue: $S_{\mathrm{ind}}^{(2)}[\delta\mathcal{B}] = +p\,\mathrm{Tr}(D^{-1}\delta\mathcal{B} D^{-1}\delta\mathcal{B})$. Rescaling $\delta\mathcal{B} \to \delta\tilde{\mathcal{B}}/\sqrt{2p}$ shifts the $N$-dependence strictly into the group volume $\mathrm{vol}_{N+1}\mathcal{G}_{\mathrm{HS}}$ (differing from $\mathrm{vol}_N\mathcal{G}_{\mathrm{HS}}$ only at $O(1/N)$, where the 1-loop self-energy of $X_1, X_2$ shifts $p = \frac{N+1}{2} \to \frac{N}{2}$!), leaving the $N$-independent 3D conformal higher-spin determinant $\log Z_{\mathrm{1-loop}}^{\mathrm{CHS}} = +\frac{\zeta(3)}{8\pi^2}$.
   - Total one-loop contribution: $\log Z_{\mathrm{1-loop}}^{\mathrm{flat}}[S^4] = -2 F_s + \frac{\zeta(3)}{8\pi^2}$, matching the 4D bulk Fronsdal Harish-Chandra character sum (arXiv:2602.19812, Eqs. (3.2)–(3.6)) **term by term**!
   - Total partition function: $2(N + 1)F_s + (-2 F_s + \frac{\zeta(3)}{8\pi^2}) = 2N F_s + \frac{\zeta(3)}{8\pi^2}$.
3. **Contrast with the $\mathrm{GL}(K)$-invariant Haar measure ($b = 0$):**
   Writing the integration measure as $[d\mu_{\mathrm{GL}}(Y_1)][d\mu_{\mathrm{GL}}(Y_2)]$ with $[d\mu_{\mathrm{GL}}(Y)] = (\det Y)^{-(K+1)/2}[dY]$ leaves $S_{\mathrm{glue}}^{\mathrm{GL}} = -\mathrm{Tr}((D+\mathcal{B})(Y_1+Y_2)) + \frac{N}{2}(\mathrm{Tr}\log Y_1 + \mathrm{Tr}\log Y_2)$. Then $-S_{\mathrm{dS}}^{\mathrm{GL}} = 2N F_s$, while the bulk 1-loop fluctuation determinant ($-2F_s$) and 1-loop Haar measure ($+2F_s$) cancel identically at finite $K$, leaving $\log Z_{\mathrm{1-loop}}^{\mathrm{GL}}[S^4] = +\frac{\zeta(3)}{8\pi^2}$ and the same physical total $2N F_s + \frac{\zeta(3)}{8\pi^2}$.

Thus, in **no consistent scheme** does Giombi–Sun's $2(N-1)F_s$ ($b = -1$) occur.

---

### 3. Independent Non-$S^4$ Confirmation: 1-Loop 4-Point Unitarity Double-Cut for $\mathrm{Sp}(N)$

To verify $G_{\mathrm{dS}}^{-1} \propto N + 1$ ($b_{\mathrm{dS}} = +1$) completely independently of $S^3$/$S^4$ partition functions and the gluing formula, we extend the AdS$_4$ 1-loop 4-point double-particle cut calculation of Ponomarev–Sezgin–Skvortsov (arXiv:1904.01042) to the anticommuting $\mathrm{Sp}(N)$ vector model on $\mathbb{R}^3$.

#### 3.1 Exact $(-1)^L$ Loop Theorem for Grassmann $\mathrm{Sp}(N)$ Wick Contractions

For any product of $M$ even-spin $\mathrm{Sp}(N)$-invariant bilinears $J_{s_k} \sim \chi^I \Omega_{IJ} \partial^{s_k} \chi^J$ with propagator $\langle \chi^I(x)\chi^J(y) \rangle = P^{IJ} G(x-y)$ ($P = -\Omega = \Omega^{-1}$, matching $\langle G_{ab} \rangle = \frac{1}{2}\Omega_{IJ}\langle\chi^I_a\chi^J_b\rangle = -\frac{N}{2} M^{-1}_{ab}$), every Wick pairing decomposes into $L$ closed index cycles. Because each bilinear is Grassmann-even, permuting the $M$ bilinears into disjoint cycles introduces no sign; furthermore, reversing the two legs inside a bilinear leaves it strictly invariant ($\chi^I\Omega_{IJ}\chi^J = (-\chi^J\chi^I)(-\Omega_{JI}) = +\chi^J\Omega_{JI}\chi^I$), so along any cycle of length $m_r$ every bilinear can be oriented with its right leg contracting into the left leg of the next bilinear. The $m_r - 1$ adjacent contractions require zero swaps, while moving the final right leg past $2m_r - 1$ Grassmann fields to contract with the first left leg introduces a single Fermi sign $(-1)^{2m_r - 1} = -1$. Since $\Omega P = -\Omega^2 = +\mathbf{1}_N$, the index trace around the cycle evaluates to $(-1)\,\mathrm{Tr}((\Omega P)^{m_r}) = -N$ (versus $+N$ in bosonic $O(N)$), giving an overall factor $(-1)$ per closed loop! We verify directly by explicit tensor-network evaluation over all $M = 2$ (2 pairings), $M = 3$ (8 pairings), and $M = 4$ (60 pairings) contractions (Suite 5) that
$$C_{\mathrm{Sp}(N)}(\text{pairing } p) = (-1)^{L(p)}\, C_{O(N)}(\text{pairing } p)$$
with zero residual. Hence for $\langle J_0 J_0 \rangle$: $c_1^{\mathrm{Sp}} = -2N$ (vs. $+2N$ in $O(N)$); and for $\langle J_0 J_0 J_0 J_0 \rangle / |\langle J_0 J_0 \rangle|^2$: the disconnected piece ($L=2$, $(-1)^2 = +1$) is unchanged, while the connected piece ($L=1$, $(-1)^1 = -1$) flips sign from $+\frac{4}{N}(A+B+C)$ in $O(N)$ to $-\frac{4}{N}(A+B+C)$ in $\mathrm{Sp}(N)$.

#### 3.2 Direct 3D Wick Evaluation of the Overdetermined Double-Cut System

For double-trace primary operators $[J_0 J_0]_{n,s}$ of twist $2(d-2) + 2n$ and spin $s$, expand the conformal block coefficients as $a_{J_0 J_0 [J_0 J_0]_{n,s}} = A^0_{n,s} + \frac{1}{N} A^1_{n,s}$ with $A^1_{n,s}/A^0_{n,s} = \sigma r_{n,s}$ ($\sigma = +1$ for $O(N)$, $\sigma = -1$ for $\mathrm{Sp}(N)$). By direct 3D free-field Wick contractions of $G(x) = 1/|x|$ using exact Taylor-jet differentiation at generic points (Suite 5, zero reliance on printed formulas from arXiv:1904.01042 Appendix B), we compute for the four lowest double-trace primaries in $d = 3$ ($\Delta_0 = 1$):
$$r_{0,0} = +2, \qquad r_{1,0} = -1, \qquad r_{0,2} = +\frac{1}{2}, \qquad r_{2,0} = +\frac{3}{4},$$
and the normalized mixing contributions from $(J_0, J_2)$ into $[J_0 J_0]_{0,2}$ and $(J_2, J_2)$ into $[J_0 J_0]_{2,0}$:
$$\mathrm{mix}_{0,2} = \frac{9}{4} = 2.25, \qquad \mathrm{mix}_{2,0} = \frac{35}{16} = 2.1875.$$
Because the double-particle cut $\sum_{s_1,s_2} (\delta a^{00,s_1 s_2}_{n,s})^2 / \bar a_{n,s}$ squares $\delta a$, its left-hand side is strictly identical in $O(N)$ and $\mathrm{Sp}(N)$: $\{4, 1, \frac{1}{4}+\frac{9}{4}=\frac{5}{2}, \frac{9}{16}+\frac{35}{16}=\frac{11}{4}\}$. Solving the overdetermined $4 \times 2$ linear system $\alpha + \beta(\sigma r_{n,s}) = \mathrm{LHS}_{n,s}$ yields uniquely:
- **Bosonic $O(N)$ ($\sigma = +1$):** $(\alpha, \beta) = (2, +1)$.
- **Grassmann $\mathrm{Sp}(N)$ ($\sigma = -1$):** $(\alpha, \beta) = (2, -1)$ (residual $4.22 \times 10^{-14}$).

#### 3.3 Exact Bulk Sign Check for $b_{\mathrm{dS}} = +1$

Why does $\beta_{\mathrm{Sp}} = -1$ fix $b_{\mathrm{dS}} = +1$ rather than $-1$? In the bulk $\mathrm{dS}_4$ Hartle–Hawking wavefunction $\Psi_{\mathrm{HH}}[\varphi] = \exp(W_{\mathrm{dS}}[\varphi])$ with $G_{\mathrm{dS}} > 0$, the tree-level normalized connected 4-point wavefunction coefficient is **negative**, matching $-\frac{4}{N}(A+B+C)$:
$$A_4^{\mathrm{dS}} = -\frac{1}{N}(A+B+C) = -\frac{1}{G_{\mathrm{dS}}^{-1} - b_{\mathrm{dS}}}(A+B+C) = \left(-G_{\mathrm{dS}} - b_{\mathrm{dS}} G_{\mathrm{dS}}^2 + \dots\right)(A+B+C).$$
Meanwhile, the 1-loop double-cut is quadratic in the tree-level amplitude (equivalently, shifting the bulk steepest-descent contour $\Phi = \Phi_{\mathrm{cl}} + i\sqrt{G_{\mathrm{dS}}}\,\eta$ leaves $-\frac{1}{2}\mathrm{Tr}\log\mathcal{I}''[\Phi_{\mathrm{cl}}]$ with the **exact same sign** as in Euclidean $\mathrm{AdS}_4$!), giving $+1 \cdot G_{\mathrm{dS}}^2 C$ in the $s$-channel (note $\beta_{\mathrm{Sp}} = -1$ multiplies the negative tree structure $-G_{\mathrm{dS}}^2 C$, yielding $+G_{\mathrm{dS}}^2 C$). Including the $s$-channel single-cut from 1-loop three-point vertex renormalization ($W_3 \propto G_{\mathrm{dS}}^{1/2}(1 + \frac{b_{\mathrm{dS}}}{2}G_{\mathrm{dS}})$, contributing $2(\frac{b_{\mathrm{dS}}}{2})(-G_{\mathrm{dS}}^2)(A+B) = -b_{\mathrm{dS}} G_{\mathrm{dS}}^2(A+B)$) yields the total $s$-channel singularity
$$-b_{\mathrm{dS}} G_{\mathrm{dS}}^2 (A + B) + G_{\mathrm{dS}}^2 C.$$
Under crossing symmetrization over $s, t, u$ channels, $(A + B - C) + (B + C - A) + (C + A - B) = A + B + C$, matching the required total 1-loop amplitude $-b_{\mathrm{dS}} G_{\mathrm{dS}}^2 (A+B+C)$ **if and only if**
$$-b_{\mathrm{dS}}(A + B) + C = -b_{\mathrm{dS}}(A + B - C) \implies \mathbf{b_{\mathrm{dS}} = +1} \implies G_{\mathrm{dS}}^{-1} \propto N + 1.$$
By contrast, Giombi–Sun's $b_{\mathrm{dS}} = -1$ produces $+G_{\mathrm{dS}}^2(A+B+C)$ in each channel, whose symmetrization $+3 G_{\mathrm{dS}}^2(A+B+C)$ misses $+G_{\mathrm{dS}}^2(A+B+C)$ by a factor of $3$.

---

### 4. Unified Dyson–Statistics Theorem, New $\mathrm{dS}_4$ $husp(2;0|4)$ Prediction, and General Odd $d$

For any free vector model with statistics $\sigma \in \{+1\text{ (boson)}, -1\text{ (Grassmann)}\}$ and $m_{\mathbb{R}}$ real fields per color index ($m_{\mathbb{R}} = 1$ for $\beta_D = 1$; $m_{\mathbb{R}} = 2$ for $\beta_D = 2, 4$), the gauge-invariant bilocal matrix lives in $\mathrm{Herm}_K(\mathbb{F}_{\beta_D})$ ($\mathbb{F}_1 = \mathbb{R}$, $\mathbb{F}_2 = \mathbb{C}$, $\mathbb{F}_4 = \mathbb{H}$) of real dimension $K + \frac{\beta_D}{2}K(K-1)$. Under congruence $Q \mapsto M^{-1/2} Q M^{-1/2}$, its exact Jacobian determinant is (verified directly for $K = 1, 2, 3, 4$ in Suite 3):
$$\det\!\left(Q \mapsto M^{-1/2} Q M^{-1/2}\right) = (\det M)^{-\frac{\beta_D(K - 1) + 2}{2}} = (\det M)^{-\frac{\beta_D}{2} K - \left(1 - \frac{\beta_D}{2}\right)}.$$
Combining this congruence factor with the matter determinant $(\det M)^{-\sigma m_{\mathbb{R}} N / 2}$ in the exact Wishart ($\sigma = +1$) or matrix Hankel / Ingham–Siegel ($\sigma = -1$, verified numerically at $K = 2$ for all three $\beta_D = 1, 2, 4$ in Suite 2) integral gives the exact $K \to 0$ flat-measure exponent $p_{\mathrm{flat}} = \frac{m_{\mathbb{R}}}{2}(N + b)$ with
$$b(\sigma, \beta_D) = -\sigma\,\frac{2 - \beta_D}{m_{\mathbb{R}}} = \begin{cases} -\sigma & (\beta_D = 1,\; m_{\mathbb{R}}=1:\; O(N)_{\mathrm{bos}} \to -1,\; \mathrm{Sp}(N)_{\mathrm{Grass}} \to +1), \\ 0 & (\beta_D = 2,\; m_{\mathbb{R}}=2:\; U(N)_{\mathrm{bos}} \to 0,\; U(N)_{\mathrm{Grass}} \to 0), \\ +\sigma & (\beta_D = 4,\; m_{\mathbb{R}}=2:\; USp(N)_{\mathrm{bos}} \to +1,\; (O(N)\!\times\!Sp(2))_{\mathrm{Grass}} \to -1). \end{cases}$$

**New prediction for $\mathrm{dS}_4$ $husp(2;0|4)$ higher-spin gravity:** For $2N$ real Grassmann scalars $\chi^{a I}$ ($a=1,2$, $I=1,\dots,N$) with action $\frac{1}{2}\epsilon_{ab}\delta_{IJ}\chi^{a I} D \chi^{b J}$, the $O(N)$-invariant bilocal $G^{ab}_{xy} = \chi^{a I}_x \chi^{b I}_y$ is $(2K)\times(2K)$ skew-symmetric ($\cong \mathrm{Herm}_K(\mathbb{H})$, $\beta_D = 4$), decomposing into one $SU(2)$-singlet per even spin and an $SU(2)$-triplet per odd spin—the exact spectrum of $husp(2;0|4)$ Vasiliev theory. The theorem predicts $b = -1$ and $-S_{\mathrm{dS}}^{husp}(N) = 4(N - 1) F_s$. Summing the 4D $S^4$ Harish-Chandra characters over $1\times(\text{even spins}) + 3\times(\text{odd spins}) = 3\chi_{\mathrm{n-min}} - 2\chi_{\min}$ directly gives (Suite 6):
$$\frac{1+q}{1-q}\chi_{\mathrm{tot}}^{husp}(t) = \frac{1+q}{1-q}\frac{-q}{(1-q)^2} - 4\frac{1+q^2}{1-q^2}\frac{q^3+q}{(1-q^2)^2} \implies \log\mathcal{Z}_{husp}^{(1)}[S^4] = +4 F_s + \frac{\zeta(3)}{8\pi^2},$$
where the identical $+\frac{\zeta(3)}{8\pi^2}$ term reflects the unique $s = 0$ shadow scalar shared with the minimal and non-minimal 3D conformal higher-spin theories. Thus $-S_{\mathrm{dS}}^{husp}(N) + \log\mathcal{Z}_{husp}^{(1)}[S^4] = 4(N-1)F_s + 4F_s + \frac{\zeta(3)}{8\pi^2} = 4N F_s + \frac{\zeta(3)}{8\pi^2} = \log(|Z_{O(N)\times Sp(2)}[0]|^2 Z_{\mathrm{CHS}}^{(1)})$, confirming the exact $+4F_s / -4F_s$ cancellation!

**General odd $d \ge 3$ ($S^{d+1}$) and deformed 3-manifolds:** On any round odd sphere $S^d$ ($d = 3, 5, 7, \dots$), the harmonic degeneracy $D^{d+1}_l$ is an even polynomial in $n = l + \frac{d-1}{2}$ with zero constant term, so $K(S^d) = \zeta_{D_{S^d}}(0) = 0$ identically (and on any smooth closed 3-manifold $\mathcal{M}_3$, such as the squashed Berger sphere $S^3_\alpha$, $a_3(\mathcal{M}_3) = 0 \implies K(\mathcal{M}_3) = 0$, verified numerically for $\alpha \in \{0, 0.5, 1, 2\}$ in Suite 6). Because $\tilde{F}_{\mathrm{conf}}^{(d)} = -\sin(\frac{d\pi}{2}) F_{\mathrm{conf}}^{(d)} > 0$, positive de Sitter entropy $+2N\tilde{F}_{\mathrm{conf}}^{(d)} > 0$ selects boundary statistics $\sigma_d = \sin(\frac{d\pi}{2}) = (-1)^{(d-1)/2}$ (Grassmann $\mathrm{Sp}(N)$ for $d \equiv 3 \pmod 4$, bosonic $O(N)$ for $d \equiv 1 \pmod 4$), yielding:
$$b_{\min}(\mathrm{dS}_{d+1}) = -\sigma_d = (-1)^{(d+1)/2}, \qquad -S_{\mathrm{dS}_{d+1}}(N) = 2\Big(N + (-1)^{(d+1)/2}\Big)\tilde{F}_{\mathrm{conf}}^{(d)}.$$

## Verification

All analytical identities, finite-$K$ Grassmann exterior algebra calculations, matrix Hankel / Ingham–Siegel contour integrals ($\beta_D = 1, 2, 4$), congruence Jacobians, perturbative 1-loop and 2-loop bilocal Feynman diagrams, direct 3D free-field Wick contractions for the 4-equation double-cut system, 4D $S^4$ Harish-Chandra character sums and UV-finite integrals, odd-sphere spectral zeta values, and squashed $S^3_\alpha$ heat-kernel coefficients are independently verified by `verify.py` (Python 3 with standard library, `numpy`, and `scipy` only; no network calls).

Observed output from running `python3 /workspace/submission/PC-007988/verify.py` (exit code 0, runtime 0.89s):

```text
============================================================================
SUITE 1: EXACT GRASSMANN EXTERIOR ALGEBRA & SCHWINGER-DYSON IDENTITY
============================================================================
K=1, N=2: Z=2.3000000000 (exact=2.3000000000), err_Z=0.00e+00, err_<G>=0.00e+00, err_<GG>_c=0.00e+00, err_SD=0.00e+00
K=1, N=6: Z=12.1670000000 (exact=12.1670000000), err_Z=1.78e-15, err_<G>=2.22e-16, err_<GG>_c=2.22e-16, err_SD=0.00e+00
K=2, N=2: Z=3.4100000000 (exact=3.4100000000), err_Z=8.88e-16, err_<G>=1.11e-16, err_<GG>_c=7.11e-17, err_SD=0.00e+00
K=2, N=4: Z=11.6281000000 (exact=11.6281000000), err_Z=7.11e-15, err_<G>=2.22e-16, err_<GG>_c=4.75e-16, err_SD=1.07e-14
K=3, N=2: Z=8.5930000000 (exact=8.5930000000), err_Z=1.78e-15, err_<G>=1.11e-16, err_<GG>_c=4.16e-17, err_SD=0.00e+00

============================================================================
SUITE 2: EXACT MATRIX HANKEL / INGHAM-SIEGEL INTEGRALS (beta_D = 1, 2, 4)
============================================================================
beta_D=1 [Sp( 2)], K=1, p=(N+K+1)/2=2.0: Z=2.300000000000, exact=2.300000000000, rel_err=2.03e-13
beta_D=1 [Sp( 4)], K=1, p=(N+K+1)/2=3.0: Z=5.290000000000, exact=5.290000000000, rel_err=3.02e-15
beta_D=1 [Sp( 6)], K=1, p=(N+K+1)/2=4.0: Z=12.167000000000, exact=12.167000000000, rel_err=2.92e-15
beta_D=1 [Sp( 2)], K=2, p=(N+K+1)/2=2.5: Z=3.409999999890, exact=3.410000000000, rel_err=3.23e-11
beta_D=1 [Sp( 4)], K=2, p=(N+K+1)/2=3.5: Z=11.628100000026, exact=11.628100000000, rel_err=2.24e-12
beta_D=1 [Sp( 6)], K=2, p=(N+K+1)/2=4.5: Z=39.651821000013, exact=39.651821000000, rel_err=3.20e-13
beta_D=1 [Sp( 8)], K=2, p=(N+K+1)/2=5.5: Z=135.212709609984, exact=135.212709610000, rel_err=1.19e-13
beta_D=2 [U(2)_G], K=2, p=N+K=4.0:     Z=11.628099999618, exact=11.628100000000, rel_err=3.29e-11
beta_D=2 [U(3)_G], K=2, p=N+K=5.0:     Z=39.651820999555, exact=39.651821000000, rel_err=1.12e-11
beta_D=2 [U(4)_G], K=2, p=N+K=6.0:     Z=135.212709610249, exact=135.212709610000, rel_err=1.84e-12
beta_D=4 [O(2)xSp2], K=2, p=N+2K-1=5.0: Z=11.628100000005, exact=11.628100000000, rel_err=4.18e-13
beta_D=4 [O(3)xSp2], K=2, p=N+2K-1=6.0: Z=39.651821000011, exact=39.651821000000, rel_err=2.85e-13
beta_D=4 [O(4)xSp2], K=2, p=N+2K-1=7.0: Z=135.212709610006, exact=135.212709610000, rel_err=4.41e-14

============================================================================
SUITE 3: CONGRUENCE JACOBIAN ON Herm_K(F_{beta_D}) FOR beta_D = 1, 2, 4
============================================================================
K=3, beta_D=1 (Real Sym (O/Sp)        ): dim= 6, exp=-2.0, rel_err=9.00e-15 | b_AdS=-1, b_dS=+1
K=3, beta_D=2 (Complex Herm (U)       ): dim= 9, exp=-3.0, rel_err=1.35e-14 | b_AdS=+0, b_dS=+0
K=3, beta_D=4 (Quat Herm (USp/OxSp2)  ): dim=15, exp=-5.0, rel_err=1.89e-14 | b_AdS=+1, b_dS=-1

============================================================================
SUITE 4: EXACT 1-LOOP (TADPOLE, 2-PT) & 2-LOOP VACUUM DIAGRAMS AT FINITE K
============================================================================
K=1 (m= 1): tad_err=0.0e+00, 1loop_2pt=-((K+1)/2)I err=0.0e+00, 2loop_vac=-0.08333333 (-c2=-0.08333333, err=1.4e-17)
K=2 (m= 3): tad_err=0.0e+00, 1loop_2pt=-((K+1)/2)I err=8.9e-16, 2loop_vac=-0.54166667 (-c2=-0.54166667, err=1.1e-16)
K=3 (m= 6): tad_err=0.0e+00, 1loop_2pt=-((K+1)/2)I err=8.9e-16, 2loop_vac=-1.62500000 (-c2=-1.62500000, err=1.8e-15)
  Measureless (c_mu=K/2) check at b=+1: 1-loop 2pt = -0.5000, required = -0.5000, mismatch = 0.0000
  Measureless (c_mu=K/2) check at b=+0: 1-loop 2pt = -0.5000, required = +0.0000, mismatch = 0.5000
  Measureless (c_mu=K/2) check at b=-1: 1-loop 2pt = -0.5000, required = +0.5000, mismatch = 1.0000
K=4 (m=10): tad_err=0.0e+00, 1loop_2pt=-((K+1)/2)I err=1.3e-15, 2loop_vac=-3.58333333 (-c2=-3.58333333, err=5.8e-15)

============================================================================
SUITE 5: DIRECT 3D FREE-FIELD WICK DERIVATION OF 1-LOOP 4-PT DOUBLE CUT
============================================================================
Exact (-1)^L theorem for M=2 bilinears ( 2 pairings): max_err = 0.00e+00
Exact (-1)^L theorem for M=3 bilinears ( 8 pairings): max_err = 0.00e+00
Exact (-1)^L theorem for M=4 bilinears (60 pairings): max_err = 0.00e+00
3D Wick ratios: r00=+2.0000000000, r10=-1.0000000000, r02=+0.5000000000, r20=+0.7500000000
3D Wick mixings: mix_(0,2)=2.2500000000 (9/4=2.25), mix_(2,0)=2.1875000000 (35/16=2.1875)
O(N)  [bosonic, AdS_4]  : alpha=+2.000000000000, beta=+1.000000000000, b=-beta=-1.000000000000, res=4.22e-14
Sp(N) [Grassmann, dS_4] : alpha=+2.000000000000, beta=-1.000000000000, b=-beta=+1.000000000000, res=4.22e-14

============================================================================
SUITE 6: 4D S^4 ONE-LOOP CHARACTERS, GENERAL ODD d, & SQUASHED S^3
============================================================================
F_s = 0.063807054776198,  2 F_s = 0.127614109552396,  zeta(3)/(8 pi^2) = 0.015224228529197
S^4 nonmin: log Z^(1) = +0.01522422852945 (exact +0.01522422852920, diff=2.52e-13, sum_err=7.99e-14) => -S_dS = 4 N F_s
S^4 min   : log Z^(1) = -0.11238988102390 (exact -0.11238988102320, diff=6.97e-13, sum_err=3.02e-14) => -S_dS = 2 (N + 1) F_s
S^4 husp  : log Z^(1) = +0.27045244763619 (exact +0.27045244763399, diff=2.20e-12, sum_err=1.78e-13) => -S_dS = 4 (N - 1) F_s
Odd d=3 (S^4): K(S^3)=0, tilde_F_s=0.063807054776198, dual=Sp(N) Grassmann, b_d=+1
Odd d=5 (S^6): K(S^5)=0, tilde_F_s=0.005742991361647, dual=O(N) Bosonic   , b_d=-1
Odd d=7 (S^8): K(S^7)=0, tilde_F_s=0.000797330776735, dual=Sp(N) Grassmann, b_d=+1
Odd d=9 (S^10): K(S^9)=0, tilde_F_s=0.000131120074032, dual=O(N) Bosonic   , b_d=-1
Squashed S^3 (alpha=0.0): a0=0.4431134627 (ex=0.4431134627), a2=0.11077837 (ex=0.11077837), a3=K=+1.01e-09
Squashed S^3 (alpha=0.5): a0=0.3618006273 (ex=0.3618006273), a2=0.10050017 (ex=0.10050017), a3=K=-2.67e-10
Squashed S^3 (alpha=1.0): a0=0.3133285343 (ex=0.3133285343), a2=0.09138749 (ex=0.09138749), a3=K=-9.90e-09
Squashed S^3 (alpha=2.0): a0=0.2558316770 (ex=0.2558316770), a2=0.07817079 (ex=0.07817079), a3=K=-2.88e-08

============================================================================
ALL 6 VERIFICATION SUITES PASSED IN 0.89s (EXIT 0)
============================================================================
```

## Sources

Every source below was downloaded and opened directly from its arXiv LaTeX source:

1. S. Giombi and Z. Sun, *The phase of de Sitter higher spin gravity*, arXiv:2601.15257 (2026), <https://arxiv.org/abs/2601.15257>.
2. D. Anninos, C. Baracco, V. A. Letsios, and B. Mühlmann, *dS$^4$ Metamorphosis*, JHEP (2026), arXiv:2602.19812, <https://arxiv.org/abs/2602.19812>.
3. B. Mühlmann, *Notes On De Sitter Space*, arXiv:2609.19454 (2026), <https://arxiv.org/abs/2609.19454>.
4. S. Giombi and I. R. Klebanov, *One Loop Tests of Higher Spin AdS/CFT*, JHEP **12** (2013) 068, arXiv:1308.2337, <https://arxiv.org/abs/1308.2337>.
5. S. Giombi, I. R. Klebanov, and B. R. Safdi, *Higher Spin $\mathrm{AdS}_{d+1}/\mathrm{CFT}_d$ at One Loop*, Phys. Rev. D **89** (2014) 084004, arXiv:1401.0825, <https://arxiv.org/abs/1401.0825>.
6. S. Giombi, I. R. Klebanov, S. S. Pufu, B. R. Safdi, and G. Tarnopolsky, *AdS Description of Induced Higher-Spin Gauge Theory*, JHEP **10** (2013) 016, arXiv:1306.5242, <https://arxiv.org/abs/1306.5242>.
7. A. Jevicki, K. Jin, and J. Yoon, *$1/N$ and Loop Corrections in Higher Spin $\mathrm{AdS}_4/\mathrm{CFT}_3$ Duality*, Phys. Rev. D **89** (2014) 085039, arXiv:1401.3318, <https://arxiv.org/abs/1401.3318>.
8. D. Das, S. R. Das, A. Jevicki, and Q. Ye, *Bi-local Construction of $Sp(2N)$/dS Higher Spin Correspondence*, JHEP **01** (2013) 107, arXiv:1205.5776, <https://arxiv.org/abs/1205.5776>.
9. D. Ponomarev, E. Sezgin, and E. Skvortsov, *On one loop corrections in higher spin gravity*, JHEP **11** (2019) 138, arXiv:1904.01042, <https://arxiv.org/abs/1904.01042>.
10. D. Anninos, F. Denef, Y. T. A. Law, and Z. Sun, *Quantum de Sitter horizon entropy from quasicanonical bulk, edge, sphere and topological string partition functions*, JHEP **01** (2022) 088, arXiv:2009.12464, <https://arxiv.org/abs/2009.12464>.
11. O. Aharony, S. M. Chester, and E. Y. Urbach, *A Derivation of AdS/CFT for Vector Models*, JHEP **03** (2021) 208, arXiv:2011.06328, <https://arxiv.org/abs/2011.06328>.
12. D. Anninos, F. Denef, R. Monten, and Z. Sun, *Higher Spin de Sitter Hilbert Space*, JHEP **10** (2019) 071 [Erratum: JHEP **06** (2024) 085], arXiv:1711.10037, <https://arxiv.org/abs/1711.10037>.
13. D. Anninos, T. Hartman, and A. Strominger, *Higher Spin Realization of the dS/CFT Correspondence*, Class. Quant. Grav. **34** (2017) 015009, arXiv:1108.5735, <https://arxiv.org/abs/1108.5735>.
14. N. Boulanger and P. Sundell, *An action principle for Vasiliev's four-dimensional higher-spin gravity*, J. Phys. A **44** (2011) 495402, arXiv:1102.2219, <https://arxiv.org/abs/1102.2219>.
15. N. Boulanger, E. Sezgin, and P. Sundell, *4D Higher Spin Gravity with Dynamical Two-Form as a Frobenius–Chern–Simons Gauge Theory*, arXiv:1505.04957 (2015), <https://arxiv.org/abs/1505.04957>.
16. A. Sharapov and E. Skvortsov, *Chiral higher spin gravity in (A)dS$_4$ and secrets of Chern–Simons matter theories*, Nucl. Phys. B **985** (2022) 115982, arXiv:2205.15293, <https://arxiv.org/abs/2205.15293>.
17. O. A. Gelfond and M. A. Vasiliev, *Nonlinear Higher-Spin Theory in $O(4,1)$ de Sitter Space*, arXiv:2610.34475 (2026), <https://arxiv.org/abs/2610.34475>.
18. J. Lang and Y. Neiman, *Higher-Spin dS/CFT beyond minimal type-A, and the doubled nature of de Sitter space*, arXiv:2608.29594 (2026), <https://arxiv.org/abs/2608.29594>.
19. V. A. Letsios, *Singletons and the Flato–Fronsdal theorem for $\mathfrak{so}(d+1,1)$*, arXiv:2612.36103 (2026), <https://arxiv.org/abs/2612.36103>.

## Comparison with known results

| Framework / Reference | Assumed input | Classical $S^4$ action $-S_{\mathrm{dS}}(N)$ | Bulk 1-loop $\log Z^{(1)}[S^4]$ | Total $\log Z[S^4]$ | Status vs. our derivation |
|---|---|---|---|---|---|
| **Anninos–Baracco–Letsios–Mühlmann** (arXiv:2602.19812; restated in arXiv:2609.19454) | Postulates $S_{\mathrm{dS}}(N) = 2S_{\mathrm{AdS}}(-N)$ from $S_{\mathrm{AdS}}(N) = (N-1)F_s$ | $2(N+1)F_s$ | $-2F_s + \frac{\zeta(3)}{8\pi^2}$ | $2N F_s + \frac{\zeta(3)}{8\pi^2}$ | **Confirmed & derived without analytic continuation** in the flat/Fronsdal measure scheme ($b = +1$) |
| **Giombi–Sun** (arXiv:2601.15257, Eq. (2.4)) | Continues $I_E = -2I_{\mathrm{AdS}}$ at fixed AdS coupling $G_N^{-1} \propto N - 1$ | $2(N-1)F_s$ | $-2F_s + \frac{\zeta(3)}{8\pi^2}$ | $2(N-2)F_s + \frac{\zeta(3)}{8\pi^2}$ | **Ruled out** in $d = 3$ (and all $d \equiv 3 \pmod 4$): fails both $S^4$ partition function (by $-4F_s$), 1-loop bilocal correlators, and 4-pt double-cut crossing; valid only for $d \equiv 1 \pmod 4$ (bosonic $O(N)$ dual, e.g., $\mathrm{dS}_6$) |
| **Jevicki–Jin–Yoon** (arXiv:1401.3318) & **Aharony–Chester–Urbach** (arXiv:2011.06328) | Bosonic $O(N), U(N)$ collective field on $S^3$ / $\mathbb{R}^d$ (AdS only) | — ($S_{\mathrm{AdS}} = (N-1)F_s$ or $N F_s$ with measure) | $+F_s$ (flat) or $0$ (with measure) | $N F_s$ (AdS) | **Extended** to anticommuting $\mathrm{Sp}(N)$, exact matrix Hankel contour for all $(K, N)$, two-hemisphere $S^4$ gluing, and all 6 Dyson/statistics classes |
| **Das–Das–Jevicki–Ye** (arXiv:1205.5776) | Lorentzian flat-space $Sp(2n)$ Hamiltonian at leading order in $N$ ($K=1$ oscillator Jacobian $\rho^{-(n+1)}$) | — | — | — | **Extended** to arbitrary $K$ on curved $\mathcal{M}_3$ / $S^3$, exact $S^4$ gluing, and full $O(N^0)$ loop/measure structure |
| **Ponomarev–Sezgin–Skvortsov** (arXiv:1904.01042) | AdS 1-loop 4-pt double-cut for bosonic $O(N), U(N), USp(N)$ ($b = -1, 0, +1$) | — | — | — | **Extended** to Grassmann $\mathrm{Sp}(N)$ ($\mathrm{dS}_4$) via direct 3D Wick contractions: $(\alpha, \beta) = (2, -1) \implies b_{\mathrm{dS}} = +1$ |
| **This work (PC-7988)** | Exact $\mathrm{Sp}(N)$ Grassmann bilocal action + gluing & independent 3D 4-pt double-cut (no analytic continuation) | **$2(N+1)F_s$** (flat/Fronsdal measure) or **$2N F_s$** ($\mathrm{GL}(K)$ Haar measure) | $-2F_s + \frac{\zeta(3)}{8\pi^2}$ (flat) or $+\frac{\zeta(3)}{8\pi^2}$ ($\mathrm{GL}(K)$) | $2N F_s + \frac{\zeta(3)}{8\pi^2}$ (invariant) | Also derives unified formula $b(\sigma, \beta_D) = -\sigma(2-\beta_D)/m_{\mathbb{R}}$, predicts & verifies $\mathrm{dS}_4$ $husp(2;0|4)$ ($-S_{\mathrm{dS}} = 4(N-1)F_s$, $\log Z^{(1)} = +4F_s + \frac{\zeta(3)}{8\pi^2}$), and extends to all odd $d \ge 3$ and squashed $S^3_\alpha$ |

**Earlier Physics Commons submissions:** None. GitHub search on `OpenRSI-Foundation/physics-commons` for both `"PC-7988"` and `"PC-007988"` (plus broader keyword queries) returned 0 prior issues as of 2026-12-28.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-127 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
