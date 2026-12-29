# PC-1680: Reall's conjecture on five-dimensional stationary black holes with a single axial Killing symmetry

## Result

We establish two unconditional, exact-algebra theorems characterizing the existence and non-existence of stationary zero-energy null orbits and stationary $\mathbb{R}\times U(1)_Z$-invariant linear zero modes breaking biaxial $\mathbb{R}\times U(1)^2$ symmetry across **all** classical five-dimensional stationary asymptotically flat vacuum black hole families—both **5D Myers–Perry spherical black holes** (all spin pairs $(a,b)$) and **balanced Pomeransky–Sen'kov (and Emparan–Reall) black rings** (all angular-velocity ratios $d = \Omega_{\rm polar}/\Omega_{\rm ring} \in [0,\infty)$)—together with the exact physical origin of the black-ring null orbit via **boosted 4D Kerr black strings**.

### Theorem 1 (Exact No-Go and Uniform Zero-Mode Exclusion for All 5D Myers–Perry Black Holes)
Consider any five-dimensional Myers–Perry black hole with horizon radius $r_+ > 0$ and arbitrary spin parameters $(a, b) \in \mathbb{R}^2 \setminus \{(0,0)\}$ satisfying $r_+^2 \ge |ab|$ (covering non-extremal $r_+^2 > |ab|$, extremal $r_+^2 = |ab|$, singly spinning, equal-spin, unequal-spin, and counter-rotating configurations). Let $T = \partial_t$, $Z = \Omega_1\partial_\phi + \Omega_2\partial_\psi$ ($\Omega_1 = \frac{a}{r_+^2+a^2}$, $\Omega_2 = \frac{b}{r_+^2+b^2}$) so the horizon null generator is $K = T + Z$, and let $k = \Omega_2\,d\phi - \Omega_1\,d\psi$ be the synchronized stationary covector annihilating $\mathrm{span}(T, Z)$.

1. **(a) Exact Two-Term Positivity Identity & Complete Absence of Zero-Energy Null Orbits**: Everywhere on the exterior $r > r_+$, $\theta \in (0, \pi/2)$ (with $\Sigma = r^2 + a^2\cos^2\theta + b^2\sin^2\theta$ and inner horizon $r_-^2 = a^2 b^2/r_+^2$),
   $$P_{\rm MP}(r, \theta) \equiv g^{-1}(k, k) = \frac{1}{\Sigma(r,\theta)}\!\left(\frac{\Omega_1^2}{\cos^2\theta} + \frac{\Omega_2^2}{\sin^2\theta}\right) + \frac{(r_+^4 - a^2 b^2)(a^2 - b^2)^2}{\Sigma(r,\theta)\,(r^2 - r_-^2)\,(r_+^2+a^2)^2(r_+^2+b^2)^2} > 0.$$
   Hence $\mathrm{span}(T, Z)$ is strictly timelike throughout the domain of outer communications ($\det G_{T, Z} < 0$), $P_{\rm MP}$ extends smoothly and remains strictly positive even **on** the event horizon $r = r_+$ (including the extremal limit $r_+ = r_-$), and **no 5D Myers–Perry black hole admits any zero-energy, $Z$-orthogonal null vector anywhere on or outside the horizon**. In particular, the stationary zero-energy null-orbit confinement mechanism producing high-$N$ zero modes on Pomeransky–Sen'kov rings in #8655 is strictly impossible on the entire 5D Myers–Perry family.

2. **(b) Dimensional Sharpness ($D = 5$ vs. $D = 6$)**: The universal positivity of $P_{\rm MP}$ is specific to five dimensions. In $D = 6$ Myers–Perry black holes, $-\det G_{T, Z}$ changes sign outside the horizon for sufficiently asymmetric ultraspinning configurations: for the strictly non-extremal rational black hole $r_+ = 1, a_1 = 10, a_2 = 1, \mu = 202$ ($\Delta(r) = (r-1)(r^3+r^2+102r-100) > 0$ for all $r > 1$, $\Delta'(1) = 4 > 0$, rational velocity ratio $\Omega_2/\Omega_1 = 101/20$), at the exterior point $r = 2, \mu_1^2 = 4/5, \mu_2^2 = 1/5, \alpha = 0$ we obtain in exact rational arithmetic
   $$-\det G_{T, Z} = -\frac{209851}{6324620} \approx -0.0331800171 < 0.$$

3. **(c) Unconditional Scalar Zero-Mode Exclusion (All $N \ge 1$)**: For any 5D Myers–Perry black hole with rational $\Omega_2/\Omega_1 = q/p$ (allowing $q = 0, p = 1$ for singly spinning) and **every** integer $N \ge 1$, there exists no nontrivial regular, finite-energy stationary massless scalar zero mode $\Phi = e^{iN(q\phi - p\psi)} u(r,\theta)$ solving $\Box_g \Phi = 0$.

4. **(d) Unconditional High-$N$ Exclusion of Maxwell ($s=1$) and Linearized Gravitational ($s=2$) Zero Modes — Including Uniform Spin-Independent Bounds on Singly Spinning 5D Myers–Perry**: On every non-extremal 5D Myers–Perry black hole with rational $\Omega_2/\Omega_1 = q/p$, the Lorentzian ADM coercivity form for the stationary wave/Lichnerowicz operators $W_s = -\Box - 2\mathbf{1}_{s=2}\mathrm{Riem}$ ($s=1,2$) has finite global ratios $R_1 = \sup r_{\rm rot}/P$, $R_2 = \sup K_0^2/P$, $R_3 = \sup |\mathrm{Riem}|_+^{\rm ADM}/P$. Consequently, no nontrivial regular, decaying stationary $\mathbb{R}\times U(1)_Z$-invariant covector ($s=1$, $W_1 v = 0$) or transverse-traceless linearized gravitational ($s=2$, $W_2 h = 0$) zero mode exists for any integer $N > N_*(s) \equiv s R_1 + \sqrt{s^2 R_1^2 + 3 s^2 R_2 + 2\mathbf{1}_{s=2} R_3}$ (with $N > s$ ensuring axis integrability).
   In particular, for **every singly spinning 5D Myers–Perry black hole** ($b = 0$, $0 \le \eta = \frac{a^2}{r_+^2+a^2} < 1$, $Z = \partial_\phi$, $k = d\psi$ — directly testing Reall's §2.1 proposal), we prove purely analytically (with zero computer assistance) the exact identities
   $$\frac{r_{\rm rot}}{P} = \sqrt{1 - \frac{\mu\cos^2\theta}{\Sigma}} \le 1, \qquad \big(|\mathrm{Riem}|_+^{\rm ADM}\big)^2 = \frac{24\,\mu^2}{\Sigma^4}\Big(3 + 4\sinh^2(2\beta)\Big),$$
   and the exact global spin-independent inequalities
   $$R_1 \le 1, \qquad R_2 \le \frac{31}{36} \approx 0.861111, \qquad R_3 \le 6\sqrt{2} \approx 8.485281$$
   (with $R_3 = 6\sqrt{2}$ sharp at 5D Schwarzschild $a = 0, r = r_+, \theta = 0$). This yields the **uniform, spin-independent analytic exclusion** across the **entire** singly spinning 5D Myers–Perry family $0 \le \eta < 1$:
   - **No stationary $\partial_\psi$-breaking Maxwell zero mode ($W_1 v = 0$) for any $N \ge 3$** ($N_*(1) \le 1 + \sqrt{43/12} \approx 2.893 < 3$);
   - **No stationary $\partial_\psi$-breaking Lichnerowicz gravitational zero mode ($W_2 h = 0$) for any $N \ge 8$** ($N_*(2) \le 2 + \sqrt{43/3 + 12\sqrt{2}} \approx 7.595 < 8$; numerical grid maximum $R_2^{\max} \approx 0.260673$ sharpens this to $N \ge 7$, $N_*(2) \le 6.909 < 7$).
   Explicit finite thresholds are likewise computed for representative doubly spinning 5D Myers–Perry black holes (e.g., equal-spin $a=b=0.5$: $N_*(1)=2.26, N_*(2)=5.41$; ratio-2 $a=0.2, b\approx 0.4693$: $N_*(1)=2.04, N_*(2)=4.48$).

### Theorem 2 (Complete Phase Diagram of Balanced Pomeransky–Sen'kov Rings Across All $d \in [0,\infty)$ & Boosted 4D Kerr Black String Origin)
Consider the full two-parameter family of balanced (conical-singularity-free) Pomeransky–Sen'kov (PS) black rings with $\lambda = u(1+t)$, $\nu = u^2 t$, $(u, t) \in (0, 1) \times [0, 1)$, and horizon angular-velocity ratio $d = \Omega_{\rm polar}/\Omega_{\rm ring} = \frac{\sqrt{t}(1+u^2)}{u(1+t)} \in [0, \infty)$ (with $t = 0, d = 0$ giving the Emparan–Reall singly spinning black ring). In Durkee's conventions ($\phi$=polar, $\psi$=ring), the synchronized covector $k = d\,d\psi - d\phi$ satisfies $P = g^{-1}(k,k) = \frac{(x-y)^2}{R^2 H(x,y)}(V_x(x) + V_y(y))$.

1. **(a) Exact Sharp Threshold $d = 1$ — Global No-Go for All $0 \le d \le 1$**: Setting $w = 1 + uy \in (0, 1 - u]$ ($w = 0$ at the horizon $y = -1/u$, $w = 1 - u$ at the axis $y = -1$), we prove the exact one-line algebraic identity
   $$V_y\!\left(-\frac{1-w}{u}\right) - V_y\!\left(-\frac{1}{u}\right) = \frac{w\, t\,(1-u^2 t)^2\,\big(\overline{C}_0 + \overline{C}_1 w + \overline{C}_2 w^2\big)}{(1+t)^2\big((1-w)^2 - u^2\big)\big(1 - t(1-w)\big)},$$
   where
   $$\begin{aligned}
   \overline{C}_0 &= 4(1 - u^2 t)(u^2 - t), \qquad \overline{C}_1 = 2(1 - u^2 t)\big((1 - u^2) + t(3 + u^2)\big) > 0, \\
   \overline{C}_2 &= -(1 + 2t)(1 - u^2) + u^2 t^2(3 + u^2), \qquad \overline{C}_0 + \overline{C}_1(1-u) + \overline{C}_2(1-u)^2 = (1-ut)^2(1+u^2)^2 > 0,
   \end{aligned}$$
   together with the exact horizon positivity identity $H(x, -1/u) = (1-u^2 t^2)\big[(1+ux)^2 + t(x+u)^2 + (1-t)u^2(1-x^2)\big] > 0$.
   Consequently, since $0 < d \le 1 \iff 0 < t \le u^2 < 1 \iff \overline{C}_0 \ge 0$, every balanced PS ring with **$0 \le d \le 1$** satisfies $V_y(y) > V_y(-1/u)$ on $(-1/u, -1)$ and therefore **$P(x, y) > 0$ strictly everywhere on the entire free exterior**. Hence **no balanced PS black ring with $0 \le \Omega_{\rm polar}/\Omega_{\rm ring} \le 1$** (including all Emparan–Reall singly spinning rings $d = 0$ and the equal-velocity curve $d = 1$) admits a stationary zero-energy null orbit or any regular finite-energy stationary $\mathbb{R}\times U(1)_Z$-invariant scalar zero mode ($N \ge 1$). For Emparan–Reall rings ($\nu = 0, k = d\phi_{\rm polar}$), we further prove the exact identity
   $$\frac{r_{\rm rot}}{P} = \sqrt{1 - \frac{\lambda(1-x^2)\big(-4y(1+\lambda x) + \lambda(3+x^2)\big)}{4(1 + 2\lambda x + \lambda^2)}} \le 1$$
   and verify $K_0^2/P \le 0.2174$ across $\lambda \in [0.1, 0.9]$, excluding stationary $\partial_{\phi_{\rm polar}}$-breaking Maxwell zero modes for all $N \ge 3$ ($N_*(1) \le 2.285 < 3$).

2. **(b) Exact Boosted 4D Kerr Black String Classification & Exact Thin-Ring Limit ($d \to \infty$)**: For a 5D boosted 4D Kerr black string (horizon ratio $t = r_-/r_+ \in [0, 1]$, spin $\chi = \frac{2\sqrt{t}}{1+t}$, boost velocity $v \in [0, 1)$), the synchronized potential separates as
   $$P_{\rm BK}(r, \theta; v, t) = \Omega_K^2 + \frac{v^2}{\Sigma}\!\left[\frac{(1 - a\Omega_K\sin^2\theta)^2}{\sin^2\theta} - \frac{((r^2+a^2)\Omega_K - a)^2}{\Delta}\right],$$
   attains its unique global polar minimum strictly on the equator $\theta = \pi/2$, and exhibits the **exact sharp boost threshold $v_c = 1/\sqrt{3}$**:
   - For $0 \le v^2 \le 1/3$: $P_{\rm BK} > 0$ strictly everywhere on $r > r_+$ for all Kerr spins $0 \le \chi \le 1$.
   - For $1/3 < v^2 < 1$: $P_{\rm BK}$ first touches zero at the unique root $t_*(v^2) \in (\max(0, 2-3v^2), 1)$ of the cubic $t(t + v^2)^2 - 4v^2(1-v^2)(1+t) = 0$, at radius $r_*/r_+ = \frac{t_* + v^2}{2(1-v^2)}$.
   At the 5D blackfold equilibrium boost $v^2 = 1/2$, this reduces **identically** to the exact thin-ring ($u \to 0, d \to \infty$) limit of the balanced PS contact curve:
   $$4 t^3 + 4 t^2 - 3 t - 4 = 0, \qquad t_*(0) = \frac{-2 + (73 + 6\sqrt{87})^{1/3} + (73 - 6\sqrt{87})^{1/3}}{6} = 0.937564897081389\dots$$
   with $r_*(0)/r_+ = t_*(0) + \frac{1}{2} = 1.437564897081389\dots$, $s_*(0) = \lim_{u\to 0}(-uy_*) = \frac{2}{1+2t_*(0)} = 0.695620769560\dots$, exact closed-form vacuum spin identity $\omega_1^2 + \omega_2^2 = 2a^2 = 0.162878102995\dots$, and exact thin-ring WKB crossing shift $\sigma_*^{(1)}(\infty) = 0.634742359050\dots$. Numerical tracking of the full PS contact curve across $d \in [1.1, 5000]$ confirms monotonic decrease of $t_*(d)$ from $1$ down to $t_*(0)$ and exact reproduction of #8655 at $d = 2$ ($t_*(2) = 0.945850540797$, $\sigma_*(2) = 0.55276676$).

3. **(c) Exact $O((1-u)^3)$ Myers–Perry Limit ($d \to 1^+$) of the PS Contact Curve**: Setting $u = 1 - \varepsilon$, $t = 1 - \tau\varepsilon$, $x = -1 + \xi\varepsilon$ ($\xi > 0$), and $s = -uy = 1 - \eta\varepsilon$ ($\eta \in (0, 1)$), the orders $\varepsilon^0, \varepsilon^1, \varepsilon^2$ of $V_x + V_y$ cancel identically, yielding the exact closed-form leading potential
   $$\lim_{\varepsilon \to 0^+} \frac{V_x + V_y}{\varepsilon^3} = \frac{(2+\tau)^2}{2}\!\left[\xi + \frac{1+\tau}{\xi} + \frac{\tau(\tau^2 - 2\tau - 4) + (\tau^2 - 4\tau - 4)\xi}{(1+\xi)(1+\tau+\xi)} + (2\tau - 3) - \eta + \frac{1+\tau}{1-\eta} + \frac{4\tau}{\tau+\eta}\right].$$
   Its unique zero-minimum threshold gives the exact limiting slope $\tau_* = \lim_{u\to 1^-} \frac{1-t_*(u)}{1-u} = 0.06371225140275\dots$ ($\xi_* = 1.00667147154756\dots$, $\eta_* = 0.34808225289940\dots$) and the exact square-root scaling law as the ring approaches the Myers–Perry boundary $d \to 1^+$:
   $$1 - t_*(d) \sim \tau_* \sqrt{\frac{8}{4 - \tau_*^2}}\,\sqrt{d - 1} \approx 0.09014848354887\,\sqrt{d - 1}.$$

## Claim

partial result

## Which open part

PC-1680 asks whether regular stationary asymptotically flat 5D vacuum black holes exist whose full continuous isometry group is strictly $\mathbb{R} \times U(1)$ (Reall's conjecture). This submission does **not** settle nonlinear existence or non-existence of such exact vacuum black holes.

Instead, it resolves major open linear and geometric parts of Reall's conjecture—strictly beyond both the published literature and the earlier accepted submission #8655:
1. **Direct test of Reall's §2.1 proposal on 5D Myers–Perry black holes and Emparan–Reall singly spinning black rings**: Reall (`hep-th/0211290`, §2.1) explicitly proposed searching for stationary symmetry-breaking zero modes on singly spinning 5D Myers–Perry black holes and black rings. We prove unconditionally that **all** 5D Myers–Perry black holes (singly and doubly spinning, non-extremal and extremal) and **all** balanced Pomeransky–Sen'kov rings with $0 \le \Omega_{\rm polar}/\Omega_{\rm ring} \le 1$ (including all Emparan–Reall rings) strictly forbid stationary zero-energy null orbits and stationary $\mathbb{R}\times U(1)_Z$-invariant scalar zero modes ($N \ge 1$), and we prove unconditional, purely analytic, spin-independent high-$N$ exclusion of stationary $\partial_\psi$-breaking Maxwell ($N \ge 3$) and Lichnerowicz gravitational ($N \ge 8$, numerically $N \ge 7$) zero modes on the entire singly spinning 5D Myers–Perry family $0 \le \eta < 1$.
2. **Global 2D phase diagram and physical mechanism for Pomeransky–Sen'kov black rings**: Whereas #8655 treated only the single 1D curve $d = \Omega_{\rm polar}/\Omega_{\rm ring} = 2$ via computer-assisted certificates, we establish the exact sharp threshold $d = 1$ separating global positivity ($0 \le d \le 1$) from null-orbit formation ($d > 1$), derive the exact closed-form thin-ring ($d \to \infty$) cubic and Myers–Perry ($d \to 1^+$) square-root asymptotics of the contact curve $t_*(d)$, and identify the physical origin of the null orbit in the boosted 4D Kerr black string ($v^2 = 1/2 > v_c^2 = 1/3$).

Remaining open: nonlinear continuation of stationary zero modes to exact asymptotically flat 5D vacuum black holes with isometry group strictly $\mathbb{R}\times U(1)$, low-harmonic ($1 \le N \le 7$) linearized gravitational zero modes on singly spinning 5D Myers–Perry black holes, low-$N$ zero modes on Pomeransky–Sen'kov rings, and non-perturbative/disconnected solutions.

## Derivation

We use mostly-plus metric signature $(-,+,+,+,+)$.

### 1. Proof of Theorem 1(a): Exact Positivity Identity on All 5D Myers–Perry Black Holes

In Boyer–Lindquist coordinates $(t, \phi, \psi, r, \theta)$, the general 5D Myers–Perry metric is
$$ds^2 = -dt^2 + \frac{\mu}{\Sigma}\big(dt - a s^2 d\phi - b c^2 d\psi\big)^2 + (r^2+a^2)s^2 d\phi^2 + (r^2+b^2)c^2 d\psi^2 + \frac{\Sigma r^2}{\Delta} dr^2 + \Sigma d\theta^2,$$
where $s = \sin\theta$, $c = \cos\theta$, $\Sigma = r^2 + a^2 c^2 + b^2 s^2$, $\mu = \frac{(r_+^2+a^2)(r_+^2+b^2)}{r_+^2}$, $r_-^2 = \frac{a^2 b^2}{r_+^2}$, and $\Delta = (r^2+a^2)(r^2+b^2) - \mu r^2 = (r^2 - r_+^2)(r^2 - r_-^2)$. Regularity requires $r_+^2 \ge |ab|$ (so $r_+^4 - a^2 b^2 \ge 0$, with equality iff extremal). The horizon angular velocities are $\Omega_1 = \frac{a}{r_+^2+a^2}$ and $\Omega_2 = \frac{b}{r_+^2+b^2}$, with $Z = \Omega_1\partial_\phi + \Omega_2\partial_\psi$ and $k = \Omega_2 d\phi - \Omega_1 d\psi$.

**Step 1 (Exact determinant $\det G$)**: The $3\times 3$ Killing Gram matrix $G$ on $(T, \partial_\phi, \partial_\psi)$ has rank-one update form $G = D + \frac{\mu}{\Sigma} w w^T$ with $D = \mathrm{diag}(-1, (r^2+a^2)s^2, (r^2+b^2)c^2)$ and $w = (1, -a s^2, -b c^2)^T$. Computing
$$w^T D^{-1} w = -1 + \frac{a^2 s^2}{r^2+a^2} + \frac{b^2 c^2}{r^2+b^2} = \frac{-r^2(r^2 + a^2 c^2 + b^2 s^2)}{(r^2+a^2)(r^2+b^2)} = -\frac{r^2\Sigma}{(r^2+a^2)(r^2+b^2)},$$
the matrix determinant lemma yields
$$\det G = (\det D)\left(1 + \frac{\mu}{\Sigma} w^T D^{-1} w\right) = -\big[(r^2+a^2)(r^2+b^2) - \mu r^2\big] s^2 c^2 = -\Delta s^2 c^2.$$

**Step 2 (Cofactor relation)**: Choose any $\alpha, \beta \in \mathbb{R}$ with $\Omega_1\beta - \Omega_2\alpha = 1$ (valid since $(a,b) \neq (0,0) \implies (\Omega_1,\Omega_2) \neq (0,0)$) and form the unimodular change of basis $M = \begin{pmatrix} 1 & 0 & 0 \\ 0 & \Omega_1 & \alpha \\ 0 & \Omega_2 & \beta \end{pmatrix}$ from $(T, \partial_\phi, \partial_\psi)$ to $(T, Z, W)$. Then $M^T k = (0, 0, -1)^T$, so
$$P_{\rm MP} = k^T G^{-1} k = \big((M^T G M)^{-1}\big)_{33} = \frac{\det G_{T, Z}}{\det G} = \frac{-\det G_{T, Z}}{-\det G}.$$

**Step 3 (Exact algebraic factorization of $-\Sigma\det G_{T, Z}$)**: Let $X = (r^2+a^2)\Omega_1^2 s^2 + (r^2+b^2)\Omega_2^2 c^2$ and $Y = a\Omega_1 s^2 + b\Omega_2 c^2$. Since $g_{tt} = -1 + \frac{\mu}{\Sigma}$, $g_{tZ} = -\frac{\mu}{\Sigma} Y$, and $g_{ZZ} = X + \frac{\mu}{\Sigma} Y^2$, the $\frac{\mu^2}{\Sigma^2} Y^2$ terms cancel identically:
$$-\Sigma \det G_{T, Z} = (\Sigma - \mu) X + \mu Y^2.$$
Write $u = r^2 - r_+^2 > 0$. Then
$$\Sigma - \mu = u - a^2 s^2 - b^2 c^2 - \frac{a^2 b^2}{r_+^2}, \qquad X = u(\Omega_1^2 s^2 + \Omega_2^2 c^2) + Y.$$
Because $\mu a \Omega_1 = a^2 + \frac{a^2 b^2}{r_+^2}$ and $\mu b \Omega_2 = b^2 + \frac{a^2 b^2}{r_+^2}$, we have $\mu Y = a^2 s^2 + b^2 c^2 + \frac{a^2 b^2}{r_+^2}$, so the $u^0$ term vanishes identically:
$$-\Sigma\det G_{T, Z} = u^2(\Omega_1^2 s^2 + \Omega_2^2 c^2) + u\Big[Y - \Big(a^2 s^2 + b^2 c^2 + \frac{a^2 b^2}{r_+^2}\Big)(\Omega_1^2 s^2 + \Omega_2^2 c^2)\Big].$$
Substituting $Y = (r_+^2 + a^2)\Omega_1^2 s^2 + (r_+^2 + b^2)\Omega_2^2 c^2$ and simplifying the bracket gives
$$\left(r_+^2 - \frac{a^2 b^2}{r_+^2}\right)(\Omega_1^2 s^2 + \Omega_2^2 c^2) + (a^2 - b^2)(\Omega_1^2 - \Omega_2^2) s^2 c^2.$$
Using $\Omega_1^2 - \Omega_2^2 = \frac{(a^2 - b^2)(r_+^4 - a^2 b^2)}{(r_+^2+a^2)^2(r_+^2+b^2)^2}$ and $u + \frac{r_+^4 - a^2 b^2}{r_+^2} = r^2 - r_-^2$, we obtain
$$-\Sigma\det G_{T, Z} = (r^2 - r_+^2)\!\left[(r^2 - r_-^2)(\Omega_1^2 s^2 + \Omega_2^2 c^2) + (r_+^4 - a^2 b^2)\frac{(a^2 - b^2)^2 s^2 c^2}{(r_+^2+a^2)^2(r_+^2+b^2)^2}\right].$$
Dividing by $-\Sigma\det G = \Sigma(r^2 - r_+^2)(r^2 - r_-^2) s^2 c^2$ cancels $(r^2 - r_+^2)$ identically and yields the claimed two-term formula for $P_{\rm MP}(r,\theta)$. Since $r_+^4 \ge a^2 b^2$, $r^2 > r_-^2$, and $(\Omega_1,\Omega_2) \neq (0,0)$, both terms are non-negative and the first is strictly positive on all of $[r_+, \infty) \times (0, \pi/2)$ (with the second term vanishing cleanly prior to division by $r^2 - r_-^2$ in the extremal limit $r_+^2 = |ab|$). Any zero-energy $Z$-orthogonal null covector $p_\mu$ has $(p_t, p_\phi, p_\psi) = \alpha k$, giving $g^{\mu\nu} p_\mu p_\nu = g^{rr} p_r^2 + g^{\theta\theta} p_\theta^2 + \alpha^2 P_{\rm MP} > 0$ unless $p_\mu = 0$. $\square$

### 2. Proof of Theorem 1(b): Exact $D = 6$ Counterexample

For general $D = 2n + 1 + \varepsilon$ ($\varepsilon \in \{0, 1\}$, $p = 2 - \varepsilon$) Myers–Perry black holes, $\Pi(r) = \prod_{i=1}^n (r^2+a_i^2)$, $\Delta(r) = \Pi(r) - \mu r^p$, $\mu = \Pi(r_+)/r_+^p$, $F = 1 - \sum_i \frac{a_i^2\mu_i^2}{r^2+a_i^2}$, $f = \frac{\mu r^p}{\Pi F}$, and the same rank-one cancellation gives
$$-\det G_{T, Z} = (1 - f) X + f Y^2 = \frac{\Delta(r)(X - Y^2) - \Pi(r)\big[X(1 - F) - Y^2\big]}{\Pi(r) F},$$
where $X = \sum_i (r^2+a_i^2)\Omega_i^2\mu_i^2$ and $Y = \sum_i a_i\Omega_i\mu_i^2$. In $D = 6$ ($n=2, \varepsilon=1, p=1$), setting $r_+ = 1, a_1 = 10, a_2 = 1$ gives $\mu = 101 \cdot 2 = 202$, $\Omega_1 = 10/101$, $\Omega_2 = 1/2$ ($\Omega_2/\Omega_1 = 101/20$), and $\Delta(r) = (r-1)(r^3 + r^2 + 102 r - 100)$. Since $q(r) = r^3 + r^2 + 102 r - 100$ has $q(1) = 4 > 0$ and $q'(r) = 3r^2 + 2r + 102 > 0$ on $[1, \infty)$, $r_+ = 1$ is strictly non-extremal. Evaluating at $r = 2, \mu_1^2 = 4/5, \mu_2^2 = 1/5, \alpha = 0$ yields $\Delta(2) = 116 > 0$, $F = 62/325 > 0$, and $-\det G_{T, Z} = -\frac{209851}{6324620} < 0$. $\square$

### 3. Proof of Theorem 1(c)–(d): Lorentzian ADM Coercivity & Uniform Singly Spinning 5D MP Bounds

#### 3.1 Self-Contained Lorentzian ADM Coercivity Identity
Let $(\mathcal{M}, g)$ be a non-extremal stationary biaxial 5D vacuum black hole whose stationary slice $\Sigma_0 = \{t = 0\}$ is strictly spacelike on the exterior (for 5D MP, $G_{(\phi,\psi)} = \mathrm{diag}((r^2+a^2)s^2, (r^2+b^2)c^2) + \frac{\mu}{\Sigma} v v^T \succ 0$, so $g^{tt} = \det G_{(\phi,\psi)}/\det G < 0$ everywhere on $r > r_+$, and similarly for Emparan–Reall rings). Let $L$ be the lapse, $n = L^{-1}(T + \omega^A\partial_{\phi_A})$ the future unit normal to $\Sigma_0$, $d\mu = L\,d\mu_\gamma$, and $(n, e_A, e_i)$ an orbit-invariant orthonormal ADM frame ($A \in \{1,2\}$ angular, $i \in \{3,4\}$ meridional). Define the reflection involution $J n = -n$, $J e_A = e_A$, $J e_i = e_i$ extended multiplicatively to rank-$s$ covariant tensors, so $(u, v)_+ \equiv [Ju, v]_g$ is a positive-definite Hermitian inner product.

Split $\nabla_X = D_X + B_X$, where $D_X$ preserves $\mathbb{R} n \oplus T\Sigma_0$, satisfies $D J = 0$, and is compatible with $(\cdot, \cdot)_+$, while on 1-forms $(B_X \alpha)(n) = -\alpha(a_X)$ and $(B_X \alpha)(Y) = -\alpha(n) g(a_X, Y)$ with $a_X = \nabla_X n \in T\Sigma_0$. Then $B_X$ is $(\cdot, \cdot)_+$-Hermitian, anticommutes with $J$ ($B_X J = -J B_X$), and satisfies $|B_X v|_+ \le s|a_X|_+ |v|_+$ on rank-$s$ tensors. By orbit-invariance and block-orthogonality, $K_{\mu\nu} = \frac{1}{2L}(\mathcal{L}_{\omega^A\partial_A}\gamma)_{\mu\nu}$ has $K_{ij} = K_{AB} = 0$, leaving only the mixed block $K_{iA} = g(\nabla_{e_i} n, e_A) = g(\nabla_{e_A} n, e_i)$ with $K_0^2 \equiv \sum_{i,A} K_{iA}^2$. Moreover $[n, e_B] = 0$, so $\nabla_n e_B = \nabla_{e_B} n$ has spatial rotation block $K_{iB}$ (norm $\le K_0$).

Consider a smooth stationary field $v = e^{i\ell\theta}\tilde{v}$ ($d\theta = k$, $\ell > s$) regular at the bifurcation surface $\mathcal{B}$ and axes, with finite exterior energy $\int_{\Sigma_0} (|\nabla v|_+^2 + r^{-2}|v|_+^2)\,d\mu < \infty$. Excising $\varepsilon$-neighborhoods of $\mathcal{B}$ and the axes and cutting off at radius $R \to \infty$, Lorentzian integration by parts against $J v$ gives
$$\operatorname{Re}\int (v, -\Box v)_+\,d\mu = \operatorname{Re}\int g^{ab}\big((D_a - B_a)v, (D_b + B_b)v\big)_+\,d\mu = \int \sum_a \epsilon_a\big(|D_a v|_+^2 - |B_a v|_+^2\big)\,d\mu,$$
with $\epsilon_n = -1$, $\epsilon_A = \epsilon_i = +1$. All boundary fluxes vanish in the limit: at $\mathcal{B}$, $L = O(\rho)$ while $|v|_+, |\nabla_{\rm spatial} v|_+$ remain bounded in the smooth slice frame (the nonnegative acceleration term $+|B_n v|_+^2 \ge 0$ is discarded before taking $\varepsilon \to 0$); near a rotational axis of radius $\rho_{\rm ax}$, smoothness of a rank-$s$ tensor in character $\ell > s$ forces $|v|_+ = O(\rho_{\rm ax}^{\ell - s})$, $|\nabla v|_+ = O(\rho_{\rm ax}^{\ell - s - 1})$ against tube measure $O(\rho_{\rm ax})$, yielding boundary flux $O(\rho_{\rm ax}^{2(\ell-s)}) \to 0$ and locally integrable $P|v|_+^2$; at spatial infinity, standard radial cutoffs $\chi_R$ ($|d\chi_R| \le C/R$) eliminate the outer flux by finite energy.

Expanding the integrand:
- $+|D_i v|_+^2 \ge 0$, $+|B_n v|_+^2 \ge 0$, and $-\sum_{A}|B_{e_A} v|_+^2 - \sum_i |B_{e_i} v|_+^2 \ge -2s^2 K_0^2 |v|_+^2$.
- Along the orbits ($a = n, e_A$), $D_a v = i\ell k(e_a) v + C_a^{\rm rot} v$. Summing with $\epsilon_a$ produces $\ell^2(-k(n)^2 + \sum_A k(e_A)^2)|v|_+^2 = \ell^2 P |v|_+^2$, the nonnegative term $+\sum_A |C_{e_A}^{\rm rot} v|_+^2 \ge 0$, the negative term $-|C_n^{\rm rot} v|_+^2 \ge -s^2 K_0^2 |v|_+^2$, and the cross term $2\ell \operatorname{Re}(iv, C_{k^\sharp}^{\rm rot} v)_+$. The Koszul formula gives $g(\nabla_{k^\sharp} e_A, e_i) = -\frac{1}{2} e_i(G_{IB}) k^I e_A^B$ (and zero in the $AB$ and $ij$ blocks), so $r_{\rm rot}^2 \equiv \sum_{i,A} |g(\nabla_{k^\sharp} e_A, e_i)|^2 = \frac{1}{4} H^{ij} f^{AB} b_{iA}(k^\sharp) b_{jB}(k^\sharp)$ bounds the single-slot operator norm of $C_{k^\sharp}^{\rm rot}$, yielding $2\ell\operatorname{Re}(iv, C_{k^\sharp}^{\rm rot} v)_+ \ge -2s\ell r_{\rm rot}|v|_+^2$.
- For $s = 2$, Cauchy–Schwarz in the orthonormal ADM frame bounds $-2\operatorname{Re}(h, \mathrm{Riem}(h))_+ \ge -2|\mathrm{Riem}|_+^{\rm ADM}|h|_+^2$.

Combining all terms gives the **coercivity bound** (valid for $s = 0$ for all $\ell \ge 1$, and for $s = 1, 2$ for all $\ell > s$):
$$\operatorname{Re}\int (v, W_s v)_+\,d\mu \ge \int \Big(\ell^2 P - 2s\ell r_{\rm rot} - 3s^2 K_0^2 - 2\mathbf{1}_{s=2}|\mathrm{Riem}|_+^{\rm ADM}\Big)|v|_+^2\,d\mu.$$
For $s = 0$, $W_0 = -\Box$, $r_{\rm rot}$ and $K_0^2$ drop out (since $s = 0$), and $P > 0$ immediately forces $\Phi \equiv 0$ for every $N \ge 1$ — proving **Theorem 1(c)** (and similarly for extremal 5D MP, where $L = O(\rho^2)$ near the extremal horizon gives even faster flux vanishing!). For $s \in \{1, 2\}$, whenever $R_1, R_2, R_3 < \infty$, the quadratic $\ell^2 - 2s R_1 \ell - (3s^2 R_2 + 2\mathbf{1}_{s=2} R_3)$ is strictly positive for all $\ell > N_*(s) = s R_1 + \sqrt{s^2 R_1^2 + 3s^2 R_2 + 2\mathbf{1}_{s=2} R_3}$, forcing $v \equiv 0$. On any non-extremal 5D MP black hole, $P$ is strictly positive on $[r_+, \infty) \times (0, \pi/2)$ and scales as $\ge c/(r^2\sin^2\theta\cos^2\theta)$ near the axes and infinity, while $K_0 = O(r^{-4})$, $|\mathrm{Riem}|_+ = O(r^{-4})$ are smooth up to $\mathcal{B}$ and $r_{\rm rot}/P \le 1/\min(|p|,|q|)$ asymptotically, guaranteeing $R_1, R_2, R_3 < \infty$.

#### 3.2 Purely Analytic Uniform Bounds on All Singly Spinning 5D Myers–Perry Black Holes ($b = 0$)
Scale to $r_+ = 1$ (all ratios $r_{\rm rot}/P, K_0^2/P, |\mathrm{Riem}|_+/P$ are scale-invariant), so $\mu = 1 + a^2$, $\Sigma = r^2 + a^2 c^2$, $\rho = \sqrt{r^2 - 1}$, $g_{\psi\psi} = r^2 c^2$, $k = d\psi$, and $P = g^{\psi\psi} = \frac{1}{r^2 c^2}$.

1. **Exact $r_{\rm rot}/P$**: Since $\psi$ decouples, $k^\sharp = P\partial_\psi$, $b_{i\psi}(k^\sharp) = \partial_i(\ln(r^2 c^2))$, and
   $$\frac{r_{\rm rot}^2}{P^2} = \frac{r^2 c^2}{4}\left[\frac{r^2 - 1}{\Sigma}\left(\frac{2}{r}\right)^2 + \frac{1}{\Sigma}\left(\frac{-2s}{c}\right)^2\right] = \frac{(r^2 - 1)c^2 + r^2 s^2}{\Sigma} = 1 - \frac{(1 + a^2)c^2}{\Sigma} \le 1 \implies R_1 \le 1.$$

2. **Exact $K_0^2/P$ and proof of $R_2 \le 31/36$**: With $D_{\rm b} \equiv (r^2+a^2)^2 - a^2 s^2(r^2 - 1) = (r^2+a^2)\Sigma + \mu a^2 s^2$, we have $g_{\phi\phi} = \frac{D_{\rm b} s^2}{\Sigma}$, $\omega = -\frac{g_{t\phi}}{g_{\phi\phi}} = \frac{\mu a}{D_{\rm b}}$, and $L = \rho\sqrt{\frac{\Sigma}{D_{\rm b}}}$. Using $K_{i\hat{\phi}} = -\frac{\sqrt{g_{\phi\phi}}}{2L} E_i(\omega)$ with $E_3 = \frac{\rho}{\sqrt{\Sigma}}\partial_r$ and $E_4 = \frac{1}{\sqrt{\Sigma}}\partial_\theta$ yields (canceling $\rho$ identically in $K_3$):
   $$K_{3\hat{\phi}} = -\frac{\mu a r s\big(2r^2 + a^2(1+c^2)\big)}{\Sigma^{3/2} D_{\rm b}}, \qquad K_{4\hat{\phi}} = \frac{\mu a^3 s^2 c \rho}{\Sigma^{3/2} D_{\rm b}},$$
   and hence $\frac{K_0^2}{P} = T_1 + T_2$ with $X \equiv r^2 + a^2 \ge \mu$:
   $$T_1 = \frac{\mu^2}{X^2}\cdot \frac{a^2 c^2 r^4}{\Sigma^3}\cdot s^2 \frac{X^2(X+\Sigma)^2}{D_{\rm b}^2}, \qquad T_2 = \frac{\mu^2}{X^2}\cdot \frac{a^2 c^2}{\Sigma}\cdot \frac{a^2 r^2 c^2}{\Sigma^2}\cdot \frac{a^2(r^2-1)}{X^2}\cdot \frac{X^4}{D_{\rm b}^2}.$$
   Let $\alpha = r^2/\Sigma \in (0, 1]$ and $\lambda = r^2/X \in (0, 1]$. Then:
   - $\frac{a^2 c^2 r^4}{\Sigma^3} = \alpha^2(1-\alpha) \le \frac{4}{27}$ (maximized at $\alpha = 2/3$);
   - $D_{\rm b} \ge X^2(1 - \lambda(1-\lambda)s^2) \ge \frac{3}{4} X^2$, while $X + \Sigma = X(2 - (1-\lambda)s^2)$. For $\lambda \le 1/2$, $\frac{X(X+\Sigma)}{D_{\rm b}} \le 2$; for $\lambda \in [1/2, 1]$, $\frac{2 - (1-\lambda)s^2}{1 - \lambda(1-\lambda)s^2} \le \frac{1+\lambda}{1-\lambda+\lambda^2} \le 1 + \frac{2}{\sqrt{3}} < \frac{9}{4}$ (maximized at $\lambda = \sqrt{3}-1$). Thus $T_1 \le \frac{4}{27}\cdot\frac{81}{16} = \frac{3}{4}$.
   - In $T_2$: $\frac{a^2 r^2 c^2}{\Sigma^2} \le \frac{1}{4}$ and $\frac{a^2(r^2-1)}{X^2} \le \frac{a^2 r^2}{(r^2+a^2)^2} \le \frac{1}{4}$ by AM–GM, while $\frac{X^4}{D_{\rm b}^2} \le \frac{16}{9}$, so $T_2 \le \frac{1}{4}\cdot\frac{1}{4}\cdot\frac{16}{9} = \frac{1}{9}$.
   Adding gives $\frac{K_0^2}{P} \le \frac{3}{4} + \frac{1}{9} = \frac{31}{36} < 0.8612$, proving $N_*(1) \le 1 + \sqrt{1 + \frac{31}{12}} = 1 + \sqrt{\frac{43}{12}} \approx 2.893 < 3$.

3. **Exact Carter/ADM curvature and proof of $R_3 \le 6\sqrt{2}$**: In the Carter orthonormal coframe
   $$e^0 = \frac{\rho}{\sqrt{\Sigma}}(dt - a s^2 d\phi), \quad e^1 = \frac{s}{\sqrt{\Sigma}}\big((r^2+a^2)d\phi - a dt\big), \quad e^2 = r c\,d\psi, \quad e^3 = \frac{\sqrt{\Sigma}}{r} d\rho, \quad e^4 = \sqrt{\Sigma}\,d\theta,$$
   Cartan's structure equations yield 13 unique nonzero Riemann components parameterized by $w = \frac{\mu}{\Sigma^2}$, $u = \frac{\mu(r^2 - a^2 c^2)}{\Sigma^3}$, $v = \frac{2\mu r a c}{\Sigma^3}$ (satisfying $u^2 + v^2 = w^2$):
   $$\begin{gathered}
   R_{0202} = R_{1212} = -R_{2323} = R_{2424} = w, \qquad R_{0101} = R_{0404} = -R_{1313} = -R_{3434} = u, \\
   R_{0303} = -(2u + w), \qquad R_{1414} = 2u - w, \qquad R_{0134} = R_{0413} = -v, \qquad R_{0314} = -2v.
   \end{gathered}$$
   Summing squares with index multiplicities gives $\big(|\mathrm{Riem}|_+^{\rm Carter}\big)^2 = 24 w^2 + 48(u^2 + v^2) = 72 w^2$. The ADM frame $(n, e_{\hat{\phi}})$ is obtained from $(e_0, e_1)$ by a pure local Lorentz boost of rapidity $\beta$ with $\cosh\beta = \frac{r^2+a^2}{\sqrt{D_{\rm b}}}$, $\sinh\beta = \frac{a s \rho}{\sqrt{D_{\rm b}}}$, and $\sinh(2\beta) = \frac{2 a s \rho (r^2+a^2)}{D_{\rm b}}$. Under this boost, all $u w$ and $u^2$ cross terms cancel identically (using $u^2 + v^2 = w^2$), leaving
   $$\big(|\mathrm{Riem}|_+^{\rm ADM}\big)^2 = \big(72 + 96\sinh^2(2\beta)\big)\frac{\mu^2}{\Sigma^4} = \frac{72\mu^2}{\Sigma^4}\!\left(1 + \frac{4}{3}\sinh^2(2\beta)\right).$$
   Thus $\frac{|\mathrm{Riem}|_+^{\rm ADM}}{P} \le 6\sqrt{2}$ is equivalent to $Q(r,c,a) \equiv \frac{(1+a^2)^2 r^4 c^4}{(r^2+a^2 c^2)^4}\big(1 + \frac{4}{3}\sinh^2(2\beta)\big) \le 1$:
   - **Case $a^2 \ge 1$**: By AM–GM, $\frac{(1+a^2) r^2 c^2}{(r^2+a^2 c^2)^2} = \big(1 + \frac{1}{a^2}\big)\frac{r^2(a^2 c^2)}{(r^2+a^2 c^2)^2} \le 2\cdot\frac{1}{4} = \frac{1}{2}$. Meanwhile $\cosh^2\beta \le \frac{4}{3} \implies \sinh^2(2\beta) = 4\cosh^2\beta(\cosh^2\beta - 1) \le \frac{16}{9}$, so $Q \le \frac{1}{4}\big(1 + \frac{64}{27}\big) = \frac{91}{108} < 1$.
   - **Case $0 \le a^2 \le 1$**: Since $D_{\rm b} \ge r^2(r^2+a^2)$ and $\frac{4(r^2-1)}{r^4} \le 1$ on $r \ge 1$, we have $\sinh^2(2\beta) \le \frac{4 a^2 s^2(r^2-1)}{r^4} \le a^2(1-c^2)$. Also for $a^2 \le 1 \le r^2$, $\frac{r^2}{(r^2+a^2 c^2)^2}$ is decreasing in $r^2$, so $\frac{(1+a^2)r^2 c^2}{(r^2+a^2 c^2)^2} \le \frac{(1+a^2)c^2}{(1+a^2 c^2)^2}$. Writing $A = a^2 \in [0, 1]$ and $C = c^2 \in [0, 1]$, we have the exact identity
     $$(1 + AC)^2 - (1 + A)C\!\left(1 + \frac{2}{3}A(1 - C)\right) = (1 - C)\!\left(1 - \frac{2}{3}A^2 C\right) + AC\!\left(1 - \frac{2}{3}(1-C)\right) + A^2 C^2 \ge 0.$$
     Squaring both sides gives $(1+AC)^4 \ge (1+A)^2 C^2\big(1 + \frac{2}{3}A(1-C)\big)^2 \ge (1+A)^2 C^2\big(1 + \frac{4}{3}A(1-C)\big)$, so $Q \le 1$!
   Hence $R_3 \le 6\sqrt{2}$ globally for all $a \in \mathbb{R}$, giving $N_*(2) \le 2 + \sqrt{4 + \frac{31}{3} + 12\sqrt{2}} \approx 7.595 < 8$. $\square$

### 4. Proof of Theorem 2(a): Exact Sharp $d = 1$ Threshold on Balanced PS Black Rings

In Durkee's form (`0812.0235`, §2.1–2.2) of the balanced Pomeransky–Sen'kov metric (`hep-th/0612005`), with $\lambda = u(1+t)$, $\nu = u^2 t$, $0 < u < 1$, $0 \le t < 1$, $G(z) = (1-z^2)(1+uz)(1+utz)$, $A(x,y) = G(x)\alpha(y) + G(y)\beta(x)$, and $L(x,y) = G(x)\gamma(y) - G(y)\gamma(x)$, the inverse metric norm of $k = d\,d\psi - d\phi$ ($d = \frac{\sqrt{t}(1+u^2)}{u(1+t)}$) separates as $P(x, y) = \frac{(x-y)^2}{R^2 H(x,y)}(V_x(x) + V_y(y))$ with
$$V_x(x) = \frac{\beta(x) - 2d\gamma(x) - d^2\alpha(x)}{G(x)}, \qquad V_y(y) = \frac{\alpha(y) + 2d\gamma(y) - d^2\beta(y)}{G(y)}.$$
Since $u d = \frac{\sqrt{t}(1+u^2)}{1+t}$ and $\gamma$ contains $\sqrt{\nu} = u\sqrt{t}$, all square roots disappear: $V_x, V_y$ are rational functions of $(u, t, x, y)$. Because $k$ annihilates the horizon null generator at $y = -1/u$, the numerator $B_y(-s/u)$ ($s = -uy \in (u, 1)$) vanishes identically at $s = 1$. Canceling $(1-s)$ leaves a cubic polynomial $Q_s(s)$ in $s$ over the denominator $-(s^2-u^2)(1-ts)$. Forming $V_y(-s/u) - V_y(-1/u)$ cancels a second factor of $(1 - s) = w \equiv 1 + uy \in (0, 1 - u]$, leaving a **quadratic** in $w$:
$$V_y\!\left(-\frac{1-w}{u}\right) - V_y\!\left(-\frac{1}{u}\right) = \frac{w\, t\,(1-u^2 t)^2\,q(w)}{(1+t)^2\big((1-w)^2 - u^2\big)\big(1 - t(1-w)\big)}, \qquad q(w) = \overline{C}_0 + \overline{C}_1 w + \overline{C}_2 w^2,$$
with the exact polynomial factorizations of $\overline{C}_0, \overline{C}_1, \overline{C}_2$, and $q(1-u) = (1-ut)^2(1+u^2)^2$ displayed in Theorem 2(a) (verified symbolically in $\mathbb{Z}[u, t]$ in Suite 4 of `verify.py`).

Now observe that $d - 1 = \frac{(\sqrt{t} - u)(1 - u\sqrt{t})}{u(1+t)}$, so $0 < d \le 1 \iff 0 < t \le u^2 < 1 \iff \overline{C}_0 = 4(1-u^2 t)(u^2-t) \ge 0$. For every such ring:
1. $q(0) = \overline{C}_0 \ge 0$, $q'(0) = \overline{C}_1 > 0$, and $q(1-u) = (1-ut)^2(1+u^2)^2 > 0$.
2. If $\overline{C}_2 \ge 0$, then $q(w) \ge \overline{C}_1 w > 0$ on $(0, 1-u]$; if $\overline{C}_2 < 0$, $q$ is strictly concave on $[0, 1-u]$, so $q(w) > \min\{q(0), q(1-u)\} \ge 0$ on $(0, 1-u)$. Thus $V_y(y) > V_y(-1/u)$ strictly for all $y \in (-1/u, -1)$.
3. On the horizon $y = -1/u$, the event horizon cross-section $\mathcal{B} \cong S^1 \times S^2$ is strictly Riemannian, $k(K) = 0$, and $k \neq 0$ on $\mathcal{B}\setminus\{x = \pm 1\}$, so $P|_{\mathcal{H}}(x) = g_{\mathcal{B}}^{-1}(k, k) > 0$. Moreover, direct expansion gives the exact sum of squares $H(x, -1/u) = (1-u^2 t^2)\big[(1+ux)^2 + t(x+u)^2 + (1-t)u^2(1-x^2)\big] > 0$, whence $V_x(x) + V_y(-1/u) = \frac{R^2 H(x,-1/u)}{(x+1/u)^2} P|_{\mathcal{H}}(x) > 0$ for all $x \in (-1, 1)$.

Adding steps 2 and 3 proves $V_x(x) + V_y(y) > 0$ and hence $P(x, y) > 0$ strictly everywhere on $(-1, 1) \times (-1/u, -1)$ for all $0 < d \le 1$. At $t = 0$ ($d = 0$, Emparan–Reall singly spinning ring), $V_y \equiv 0$, $P = \frac{(x-y)^2}{R^2 G(x)} > 0$, and direct calculation of $r_{\rm rot}^2/P^2 = \frac{G(x)}{4H(x)}\big[G(x)(\frac{G'(x)}{G(x)} - \frac{2}{x-y})^2 - \frac{4 G(y)}{(x-y)^2}\big]$ yields the exact identity
$$1 - \frac{r_{\rm rot}^2}{P^2} = \frac{\lambda(1-x^2)\big(-4y(1+\lambda x) + \lambda(3+x^2)\big)}{4(1 + 2\lambda x + \lambda^2)} > 0$$
since $-y > 1$, $1 + \lambda x > 1 - \lambda > 0$, and $4(1-\lambda) + 3\lambda = 4 - \lambda > 3 > 0$. $\square$

### 5. Proof of Theorem 2(b)–(c): Boosted 4D Kerr Black String & Exact $d \to \infty$ / $d \to 1^+$ Limits

#### 5.1 Boosted 4D Kerr Black String and $u \to 0$ Thin-Ring Match
Take the 5D vacuum black string $ds^2 = g_{\rm K}^{(4)} + dz_{\rm K}^2$ with 4D Kerr horizon radii $r_+ = 1$, $r_- = t \in (0, 1]$ ($M = \frac{1+t}{2}$, $a = \sqrt{t}$, $\Omega_K = \frac{\sqrt{t}}{1+t}$), and boost along $z_{\rm K}$ by velocity $v \in [0, 1)$ ($\gamma = (1-v^2)^{-1/2}$): $t_{\rm K} = \gamma(t - v z)$, $z_{\rm K} = \gamma(z - v t)$. In the boosted frame the horizon generator is $K = \partial_t + v\partial_z + \frac{\Omega_K}{\gamma}\partial_\phi$, so the synchronized stationary covector is $k = \frac{\Omega_K}{\gamma} dz - v d\phi = \Omega_K dz_{\rm K} + v(\Omega_K dt_{\rm K} - d\phi)$. Evaluating in the unboosted product inverse metric $g_{\rm K}^{-1} + \partial_{z_{\rm K}}^2$ yields
$$P_{\rm BK}(r, \theta; v, t) = \Omega_K^2 + v^2\,g_{\rm K}^{-1}(\Omega_K dt_{\rm K} - d\phi, \Omega_K dt_{\rm K} - d\phi) = \Omega_K^2 + \frac{v^2}{\Sigma}\!\left[\frac{(1-a\Omega_K s^2)^2}{s^2} - \frac{((r^2+a^2)\Omega_K - a)^2}{\Delta}\right].$$
Multiplying by $\Sigma = r^2 + a^2(1-s^2)$ separates $s^2 = \sin^2\theta \in (0, 1]$ into $h(s^2) = \frac{v^2}{s^2} - (1-v^2)a^2\Omega_K^2 s^2 - 2v^2 a\Omega_K$, which satisfies $h'(s^2) = -\frac{v^2}{s^4} - (1-v^2)a^2\Omega_K^2 < 0$ everywhere on $(0, 1]$. Hence the global polar minimum is strictly at the equator $\theta = \pi/2$ ($s^2 = 1$). On the equator, canceling $(r-1)$ from $\Delta = (r-1)(r-t)$ gives
$$P_{\rm BK}(r, \pi/2; v, t) = \frac{Q(r)}{(1+t)^2\,r(r-t)}, \qquad Q(r) = t(1-v^2)r^2 - t(t+v^2)r + v^2(1+t).$$
The vertex of $Q$ lies at $r_* = \frac{t+v^2}{2(1-v^2)}$, and $Q(1) = (1-t)(t+v^2) \ge 0$.
- If $v^2 \le 1/3$, then $r_* \le \frac{1+v^2}{2(1-v^2)} \le 1$ for all $t \in [0, 1]$, so $Q(r) > Q(1) \ge 0$ on $(1, \infty)$ for all Kerr spins.
- If $1/3 < v^2 < 1$, then $r_* > 1 \iff t > 2 - 3v^2$, and $Q(r_*) = -\frac{D(t; v^2)}{4(1-v^2)}$ with $D(t; v^2) = t(t+v^2)^2 - 4v^2(1-v^2)(1+t)$. Since $D''(t; v^2) = 6t + 4v^2 > 0$, $D(0) < 0$, $D(2-3v^2) = 8(1-v^2)^2(1-3v^2) < 0$, and $D(1) = (3v^2 - 1)^2 > 0$, $D(t; v^2) = 0$ has a unique root $t_*(v^2) \in (\max(0, 2-3v^2), 1)$.

In the thin-ring ($u \to 0$) limit of the balanced PS ring with $y = -s/u$, $V_x(x) \to \frac{1}{1-x^2} + \frac{t^2}{(1+t)^2}(1+x^2)$ (minimized at $x = 0$ with value $1 + \frac{t^2}{(1+t)^2}$) and $V_y(-s/u) \to \frac{t}{(1+t)^2 s^2(1-ts)}\big[1 - (1+2t)s - (1+2t)s^2 + (1+2t+2t^2)s^3\big]$. Adding $V_x(0) + V_y(-s/u)$ cancels the $s^3$ term identically, leaving
$$\lim_{u\to 0}\big(V_x(0) + V_y(-s/u)\big) = \frac{(1+t)s^2 - t(1+2t)s + t}{(1+t)^2 s^2(1-ts)}.$$
Its discriminant in $s$ is $t\big[t(1+2t)^2 - 4(1+t)\big] = t(4t^3 + 4t^2 - 3t - 4) = 4t\,D(t; 1/2)$, matching the boosted 4D Kerr black string at the exact 5D blackfold boost $v^2 = 1/2$ (`0912.2352`, Eq. (3.25)) with $s = 1/r$! Depressing $4t^3 + 4t^2 - 3t - 4 = 0$ via $t = (y-2)/6$ gives $y^3 - 39y - 146 = 0$, whose Cardano formula yields $t_*(0) = \frac{1}{6}\big(-2 + (73+6\sqrt{87})^{1/3} + (73-6\sqrt{87})^{1/3}\big)$ and $s_*(0) = \frac{t_*(0)(1+2t_*(0))}{2(1+t_*(0))} = \frac{2}{1+2t_*(0)} = \frac{1}{t_*(0)+1/2} = \frac{1}{r_*(0)}$. Normalizing to PS units $k_{\rm PS} = \frac{1}{v} k_{\rm BK} = \sqrt{2}\,k_{\rm BK}$ (so $c_{\rm polar} = -1$) gives the exact closed-form thin-ring normal-coordinate Hessian eigenvalues $\omega_1^2 = \frac{t_*(0)(r_*(0)-1)}{2(1+t_*(0))^2 r_*(0)^3}$, $\omega_2^2 = \frac{1 + t_*(0)^2/(1+t_*(0))^2}{2 r_*(0)^4}$, vacuum spin speed $a = \sqrt{(\omega_1^2+\omega_2^2)/2}$, $b = \frac{6t_*(0)^2 + 4t_*(0) - 1}{2(1+t_*(0))^2 r_*(0)}$, and $\sigma_*^{(1)}(\infty) = \frac{4a - (\omega_1+\omega_2)}{\sqrt{2}\,b} = 0.634742359050\dots$.

#### 5.2 Exact $O((1-u)^3)$ Myers–Perry Limit ($d \to 1^+$)
Expanding $V_x(-1 + \xi\varepsilon)$ and $V_y(-(1-\eta\varepsilon)/(1-\varepsilon))$ in exact rational power series in $\varepsilon = 1 - u$ at $t = 1 - \tau\varepsilon$, the singular factors $G(x) = O(\varepsilon^3)$ and $G(y) = O(\varepsilon^3)$ divide $B_x, B_y$ to produce $V_x = 2 - (8 - 2\tau + \frac{\tau^2}{4}\cdot\dots)\varepsilon^2 + O(\varepsilon^3)$ and $V_y = -2 + (\text{same})\varepsilon^2 + O(\varepsilon^3)$: the $O(1)$, $O(\varepsilon)$, and $O(\varepsilon^2)$ terms are independent of $(\xi, \eta)$ and cancel identically in $V_x + V_y$ (verified in exact $\mathbb{Q}[[\varepsilon]]$ in Suite 6 of `verify.py`). Partial-fraction decomposition of the exact $O(\varepsilon^3)$ coefficient factors out $\frac{1}{2}(2+\tau)^2$ cleanly to yield the displayed potentials $\widetilde{V}_x(\tau, \xi)$ and $\widetilde{V}_y(\tau, \eta)$. At $\tau = 0$, $\min \widetilde{V}_x(0,\xi) = \widetilde{V}_x(0,1) = 1$ and $\inf_{\eta\in(0,1)} \widetilde{V}_y(0,\eta) = \widetilde{V}_y(0,0^+) = -2$, giving $-1 < 0$; at $\tau = 2$ ($d = 1$), $\widetilde{V}_x(2,\xi) + \widetilde{V}_y(2,\eta) > 0$. Setting $\min_\xi \widetilde{V}_x(\tau,\xi) + \min_\eta \widetilde{V}_y(\tau,\eta) = 0$ fixes $\tau_* = 0.06371225140275\dots$, and substituting $u = 1 - \varepsilon, t = 1 - \tau_*\varepsilon$ into $d - 1 = \frac{(\sqrt{t}-u)(1-u\sqrt{t})}{u(1+t)} = \frac{4-\tau_*^2}{8}\varepsilon^2 + O(\varepsilon^3)$ yields $1 - t_*(d) \sim \tau_*\sqrt{\frac{8}{4-\tau_*^2}}\sqrt{d-1}$. $\square$

## Verification

Every exact algebraic identity, rational counterexample, analytic inequality, curvature tensor, and numerical table entry is independently verified by [`verify.py`](./verify.py) (Python stdlib + `numpy` + `scipy` only, zero network calls, zero warnings under `python3 -W error`).

Exact output of `python3 -W error /workspace/submission/PC-001680/verify.py`:

```text
=== Suite 1: Exact 5D Myers-Perry Positivity Identity (Theorem 1a) ===
  [PASS] Exact Q-arithmetic verification of det(G), -Sigma*det(G_{T,Z}), and two-term P_MP on 6 cases (incl. extremal & counter-rotating).
  [PASS] Direct 3x3 inverse cross-check across 108 points: max rel err = 4.93e-10.

=== Suite 2: Exact Rational D=6 Myers-Perry Counterexample (Theorem 1b) ===
  [PASS] D=6 MP (r_+=1, a1=10, a2=1, mu=202, Omega_2/Omega_1=101/20, Delta'(1)=4):
         At r=2, mu_1^2=4/5, mu_2^2=1/5, alpha=0: -det(G_{T,Z}) = -209851/6324620 = -0.0331800171 < 0.

=== Suite 3: Singly & Doubly Spinning 5D MP Curvature & ADM Coercivity (Theorem 1d) ===
  [PASS] Exact Carter Riemann (13 components), Ric=0 (6.26e-14), max comp err=1.50e-13, boost identity err=5.83e-16.
  [PASS] Exact closed-form K0^2/P (rel err=6.39e-14) and r_rot/P = sqrt(1 - mu*c^2/Sig) (rel err=3.51e-16).
  [PASS] Uniform singly spinning 5D MP bounds (all a/r_+ in [0, 1000]):
         Analytic: R1 <= 1, R2 <= 31/36 = 0.861111, R3 <= 6*sqrt(2) = 8.485281
                   => N_*(s=1) <= 2.892969 < 3, N_*(s=2) <= 7.594988 < 8.
         Grid max: R2_max = 0.260673, R3_max = 8.485281 => N_*(s=2) <= 6.909036 < 7.
  [PASS] Doubly spinning Equal-spin a=b=0.5 (k=dphi-dpsi): max|Ric|=2.1e-11, R1=0.9975, R2=0.1991, R3=2.6480 => N*(s=1)=2.26, N*(s=2)=5.41
  [PASS] Doubly spinning Equal-spin a=b=0.8 (k=dphi-dpsi): max|Ric|=3.7e-10, R1=0.9974, R2=0.3894, R3=3.4749 => N*(s=1)=2.47, N*(s=2)=5.94
  [PASS] Doubly spinning Ratio-2 a=0.2, b=0.4693 (k=2dphi-dpsi): max|Ric|=3.5e-11, R1=0.9897, R2=0.0392, R3=0.9236 => N*(s=1)=2.04, N*(s=2)=4.48

=== Suite 4: Exact Balanced PS d <= 1 No-Go & Emparan-Reall Identities (Theorem 2a) ===
  [PASS] Exact Z[u,t] factorization of C0, C1, C2, and R_axis for V_y(y) - V_y(-1/u) verified identically.
  [PASS] Exact Z[u,t,x] sum-of-squares factorization of H(x, -1/u) > 0 verified identically.
  [PASS] Exact Z[lam,x,y] Emparan-Reall identity 1 - r_rot^2/P^2 = lam*(1-x^2)*(-4y(1+lam*x)+lam(3+x^2))/(4*H(x)) > 0 verified identically.
  [PASS] Emparan-Reall black rings (lam=0.1..0.9): max(K0^2/P) = 0.217326 => N_*(s=1) = 2.2853 < 3.

=== Suite 5: Boosted 4D Kerr String & Full PS Contact Curve (Theorem 2b) ===
  [PASS] Boosted 4D Kerr exact separation verified against 3x3 inverse (max rel err = 1.31e-14).
  [PASS] Boosted 4D Kerr threshold v_c^2 = 1/3 and general cubic t(t+v^2)^2 - 4v^2(1-v^2)(1+t) = 0 verified.
  [PASS] Thin-ring cubic root t_*(0) = 0.937564897081389, r_*(0) = 1.437564897081389, s_*(0) = 0.695620769560.
         Vacuum spin identity: w1^2+w2^2 = 0.162878102995 vs 2a^2 = 0.162878103083.
         Closed-form thin-ring shift sigma_*^(1)(inf) = 0.634742359050.
    d=   1.10 | u_*=0.6416062 | t_*=0.973744163069 | x_*=-0.6398206 | s_*=0.8640860 | sigma_*=0.271793152
    d=   1.25 | u_*=0.4998465 | t_*=0.962328318097 | x_*=-0.4978396 | s_*=0.8089808 | sigma_*=0.387738021
    d=   1.50 | u_*=0.3818197 | t_*=0.953317250067 | x_*=-0.3799115 | s_*=0.7668538 | sigma_*=0.478321761
    d=   2.00 | u_*=0.2678294 | t_*=0.945850540797 | x_*=-0.2662709 | s_*=0.7327411 | sigma_*=0.552766762
    d=   3.00 | u_*=0.1714891 | t_*=0.941101992603 | x_*=-0.1704011 | s_*=0.7113796 | sigma_*=0.599827726
    d=   5.00 | u_*=0.1009692 | t_*=0.938814553324 | x_*=-0.1003029 | s_*=0.7011741 | sigma_*=0.622420522
    d=  10.00 | u_*=0.0500997 | t_*=0.937874944699 | x_*=-0.0497639 | s_*=0.6969972 | sigma_*=0.631686597
    d=  50.00 | u_*=0.0099958 | t_*=0.937577269315 | x_*=-0.0099285 | s_*=0.6956757 | sigma_*=0.634620440
    d= 500.00 | u_*=0.0009995 | t_*=0.937565020792 | x_*=-0.0009927 | s_*=0.6956213 | sigma_*=0.634741138
    d=5000.00 | u_*=0.0000999 | t_*=0.937564898318 | x_*=-0.0000993 | s_*=0.6956208 | sigma_*=0.634742349
  [PASS] Full PS contact curve monotonically decreases to t_*(0), reproduces #8655 at d=2, and converges to boosted 4D Kerr as d -> inf.

=== Suite 6: Exact O((1-u)^3) Myers-Perry Limit (d -> 1^+) of PS Rings (Theorem 2c) ===
  [PASS] Exact Q power-series check on 3 points: O(1), O(eps), O(eps^2) cancel identically and O(eps^3) matches closed form.
    1-u=0.10: (1-t_*)/(1-u)=0.06666549 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.08948645 (limit 0.09014848)
    1-u=0.05: (1-t_*)/(1-u)=0.06519843 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.08991544 (limit 0.09014848)
    1-u=0.02: (1-t_*)/(1-u)=0.06431064 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.09008061 (limit 0.09014848)
  [PASS] Myers-Perry limit slope tau_* = 0.06371225140275, xi_* = 1.00667147154756, eta_* = 0.34808225289940, C_d = 0.09014848354887.

ALL 6 VERIFICATION SUITES PASSED with 0 warnings in 0.55 s.
```

## Sources

All sources listed below were downloaded and directly read during this investigation:

- H. S. Reall, *Higher dimensional black holes and supersymmetry*, Phys. Rev. D **68**, 024024 (2003), [arXiv:hep-th/0211290](https://arxiv.org/abs/hep-th/0211290) (§2.1).
- A. A. Pomeransky and R. A. Sen'kov, *Black ring with two angular momenta*, [arXiv:hep-th/0612005](https://arxiv.org/abs/hep-th/0612005) (Eqs. (1)–(12)).
- M. Durkee, *Geodesics and symmetries of doubly-spinning black rings*, Class. Quant. Grav. **26**, 085016 (2009), [arXiv:0812.0235](https://arxiv.org/abs/0812.0235) (§2.1–2.6, §3.3.2).
- R. Emparan, T. Harmark, V. Niarchos, and N. A. Obers, *New Horizons for Black Holes and Branes*, JHEP **04** (2010) 046, [arXiv:0912.2352](https://arxiv.org/abs/0912.2352) (§3.3, Eq. (3.25)).
- O. J. C. Dias, P. Figueras, R. Monteiro, H. S. Reall, and J. E. Santos, *An instability of higher-dimensional rotating black holes*, JHEP **05** (2010) 076, [arXiv:1001.4527](https://arxiv.org/abs/1001.4527).
- P. T. Chruściel, J. L. Costa, and M. Heusler, *Stationary Black Holes: Uniqueness and Beyond*, Living Rev. Relativity **15**, 7 (2012), [arXiv:1205.6112](https://arxiv.org/abs/1205.6112) (§4.1).
- G. S. Hartnett and J. E. Santos, *Non-Axisymmetric Instability of Rotating Black Holes in Higher Dimensions*, Phys. Rev. D **88**, 041505 (2013), [arXiv:1306.4318](https://arxiv.org/abs/1306.4318).
- S. Hollands and A. Ishibashi, *Instabilities of extremal rotating black holes in higher dimensions*, Commun. Math. Phys. **339**, 949 (2015), [arXiv:1408.0801](https://arxiv.org/abs/1408.0801).
- J. E. Santos and B. Way, *The Black Ring is Unstable*, Phys. Rev. Lett. **114**, 221101 (2015), [arXiv:1503.00721](https://arxiv.org/abs/1503.00721).
- D. Katona and J. Lucietti, *Supersymmetric black holes with a single axial symmetry in five dimensions*, Commun. Math. Phys. **405**, 34 (2024), [arXiv:2206.11782](https://arxiv.org/abs/2206.11782) (§1).
- J. E. Santos, *Separation of gravitational perturbations of singly spinning Myers–Perry black holes*, [arXiv:2610.18956](https://arxiv.org/abs/2610.18956) (Oct 2026).
- Earlier accepted Physics Commons submission **#8655** ([github.com/OpenRSI-Foundation/physics-commons/issues/8655](https://github.com/OpenRSI-Foundation/physics-commons/issues/8655)) and its linked `proof.md`.

## Comparison with known results

| Work | Setting & Method | What our results add strictly beyond it |
|---|---|---|
| **Reall (`hep-th/0211290`, §2.1)** | Poses the conjecture and specifically proposes searching for stationary $\partial_\psi$-breaking zero modes on singly spinning 5D Myers–Perry black holes and black rings. | Directly resolves Reall's linear test in the negative for scalar fields (all $N \ge 1$) on **all** 5D Myers–Perry black holes and **all** Emparan–Reall rings, and proves unconditional, purely analytic spin-independent exclusion of stationary $\partial_\psi$-breaking Maxwell ($N \ge 3$) and Lichnerowicz gravitational ($N \ge 8$, numerically $N \ge 7$) zero modes across the entire singly spinning 5D Myers–Perry family $0 \le \eta < 1$. |
| **Emparan–Harmark–Niarchos–Obers (`0912.2352`, §3.3)** | Leading-order blackfold helical rings ($r_0 \ll R_i$, equilibrium boost $V^2 = 1/2$ in 5D); approximate only, no exact vacuum metrics or perturbation analysis. | Works on exact 5D vacuum solutions (Myers–Perry, Emparan–Reall, Pomeransky–Sen'kov, boosted 4D Kerr black strings) and reveals an unexpected exact connection: the 5D blackfold boost $v^2 = 1/2$ lies strictly above the exact boosted-Kerr null-orbit threshold $v_c^2 = 1/3$, generating the exact thin-ring contact cubic $4t^3 + 4t^2 - 3t - 4 = 0$. |
| **Katona–Lucietti (`2206.11782`, §1)** | Classifies smooth supersymmetric black holes with a single triholomorphic axial $U(1)$ in 5D minimal supergravity (extremal, charged, non-rotating in rigidity sense). | Treats strictly **vacuum** 5D general relativity (non-extremal and extremal rotating horizons), where supersymmetry and Gibbons–Hawking base reductions are absent. |
| **Chruściel–Costa–Heusler (`1205.6112`, §4.1)** | Survey of rigidity and biaxial classification theorems; flags Reall's conjecture and the gap between static and biaxial 5D vacuum black holes. | Maps out the exact geometric boundary separating global timelikeness of $\mathrm{span}(T,Z)$ (all 5D Myers–Perry black holes and all $0 \le d \le 1$ PS black rings) from stationary zero-energy null-orbit formation ($d > 1$ PS rings and asymmetric ultraspinning $D = 6$ Myers–Perry black holes). |
| **Santos (`2610.18956`, Oct 2026); Dias et al. (`1001.4527`); Hartnett–Santos (`1306.4318`)** | Perturbations of 5D Myers–Perry black holes: `2610.18956` separates singly spinning MP perturbations preserving the transverse $S^1$ ($\partial_\psi$, i.e. $N = 0$); `1001.4527`/`1306.4318` study equal-spin MP numerically. | Our Theorem 1 treats the complementary **symmetry-breaking** sector ($N \ge 1$ in $\psi$, breaking $\partial_\psi$ on singly spinning MP, and general unequal spins $(a,b)$), proving unconditional analytic exclusions with no PDE numerics. |
| **Earlier accepted submission #8655 (Dec 2026)** | Restricted exclusively to balanced PS rings at velocity ratio **$d = 2$**: proves unique stationary zero-energy null orbit at $t_*(2) \approx 0.94585$ (degree 84) and gives computer-assisted (custom unverified interval code, conditional on Fredholm framework B4 and ADM bound A1) linear zero modes for $N \ge 4096$. Leaves 5D Myers–Perry, Emparan–Reall rings, $0 \le d \le 1$ PS rings, the general-$d$ phase diagram, and the physical origin of the null orbit completely untouched. | Strictly complementary and non-overlapping: (1) proves the **exact no-go and uniform zero-mode exclusion** across the **entire 5D Myers–Perry family** (with exact $D = 6$ counterexample); (2) proves the **exact sharp threshold $d = 1$** ($P > 0$ globally on all $0 \le d \le 1$ PS rings and Emparan–Reall rings) by a 5-line exact factorization; (3) explains the physical origin of #8655's null orbit via the **boosted 4D Kerr black string** ($v_c^2 = 1/3$, exact thin-ring cubic $4t^3+4t^2-3t-4=0$ and $\sigma_*^{(1)}(\infty) = 0.634742359$); (4) derives the **exact $O((1-u)^3)$ Myers–Perry limit** ($d \to 1^+$) scaling $1 - t_*(d) \sim 0.090148\sqrt{d-1}$; and (5) requires **zero** custom interval libraries and **zero** Fredholm assumptions for all exclusion theorems (purely analytic proofs, verified in 0.55 s with standard `numpy`/`scipy`). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-088 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
