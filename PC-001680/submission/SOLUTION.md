# Absence of zero-energy null orbits on 5D Myers–Perry black holes and 0 <= d <= 1 balanced Pomeransky–Sen'kov rings, 2D (d, t) null-orbit phase diagram, and field-specific stationary zero-mode exclusions

## Result

We establish two exact-algebra theorems—augmented by exact Sturm positivity certificates and Cartan-frame curvature checks—characterizing (i) the existence and non-existence of stationary zero-energy $Z$-orthogonal null orbits across **all 5D Myers–Perry black holes** and the **full two-parameter $(d, t)$ family of balanced Pomeransky–Sen'kov (and Emparan–Reall) black rings** (together with the boosted 4D Kerr black string origin of the thin-ring null orbit), and (ii) **field-specific** exclusions of regular, finite-energy stationary $\mathbb{R}\times U(1)_Z$-invariant linear zero modes (labelled explicitly by field type—massless scalar, Maxwell 1-form, or transverse-traceless linearized vacuum gravitational perturbation—background, harmonic range, and analytic vs. numerical status).

### Scope Summary (What Is Proved vs. Open)

| Sector / Claim | Background | Result & Harmonic Range | Status |
|---|---|---|---|
| **No zero-energy null orbits** ($P = g^{-1}(k,k) > 0$ globally) | All 5D Myers–Perry ($r_+^2 \ge |ab|$, non-extremal & extremal) | Globally on exterior & horizon (fails in $D=6$) | Purely analytic (exact algebra) |
| **No zero-energy null orbits** ($V_x + V_y > 0$ globally) | All balanced PS rings with **$0 \le d \le 1$** (all $t \in [0, 1)$, incl. Emparan–Reall $d = 0$) | Globally on exterior & horizon for all $t \in [0, 1)$ | Purely analytic (exact algebra) |
| **2D $(d, t)$ null-orbit phase boundary** | Balanced PS rings with **$d > 1$** | **Depends on $t$**: $V_x + V_y > 0$ (no null orbit) for $0 < t < t_*(d)$, unique null orbit at $t = t_*(d) \in (0.937564897\dots, 1)$, $V_x + V_y < 0$ region for $t > t_*(d)$ | Exact Sturm certs at $(1/4,1/2),(1/2,1/2)$; analytic $t\to 0^+$ & $t=1$ proof of existence of $t_*(d)\in(0,1)$; exact $d\to 1^+, \infty$ asymptotics; numerical $t_*(d)$ curve |
| **Massless scalar zero modes** ($s=0$, $\Box_g\Phi=0$) | All 5D MP (rational $\Omega_2/\Omega_1$) & balanced PS rings (rational $d$) with $P > 0$ globally | Excluded for **all $N \ge 1$** (all $0 \le d \le 1$, and $d > 1$ with $0 < t < t_*(d)$) | Purely analytic (where $P > 0$ proved); exact/numerical for $d > 1, t < t_*(d)$ |
| **Maxwell 1-form zero modes** ($s=1$, $-\Box_g v = 0$) | Singly spinning 5D MP ($0 \le \eta < 1$) | Excluded for **$N \ge 3$** ($N_*(1) \le 2.893$), uniform in spin | Purely analytic |
| **Maxwell 1-form zero modes** ($s=1$, $-\Box_g v = 0$) | Emparan–Reall rings ($d=0$, $\lambda \in (0, 1)$) | Finite $N_*(1;\lambda) < \infty$ analytically; **$N \ge 3$** ($N_*(1) \le 2.285$) numerically on $\lambda \in [0.001, 0.99]$ | Analytic finiteness; numerical uniform bound |
| **TT linearized gravitational zero modes** ($s=2$, $W_2 h = 0$) | Singly spinning 5D MP ($0 \le \eta < 1$) | Excluded for **$N \ge 8$** ($N_*(2) \le 7.595$) analytically; **$N \ge 7$** ($N_*(2) \le 6.909$) numerically on $a/r_+ \in [0, 1000]$ | Purely analytic ($N \ge 8$); numerical grid ($N \ge 7$) |
| **TT linearized gravitational zero modes** ($s=2$, $W_2 h = 0$) | Emparan–Reall rings ($d=0$, $\lambda \in (0, 1)$) | Finite $N_*(2;\lambda) < \infty$ analytically; **$N \ge 6$** ($N_*(2) \le 5.577$) numerically on $\lambda \in [0.001, 0.99]$ | Analytic finiteness; numerical Cartan-ADM grid |
| **Maxwell ($s=1$) & TT gravitational ($s=2$) zero modes** | Doubly spinning non-extremal 5D MP & sub-critical balanced PS rings (rational $\Omega$-ratio, $P > 0$) | Finite $N_*(s) < \infty$ analytically; representative grid bounds: MP $N_*(1)\in[2.04,2.47]$, $N_*(2)\in[4.48,5.94]$; PS $d=1,t=0.5$: $N_*(1)\approx 2.52, N_*(2)\approx 6.15$; PS $d=2,t=0.5$: $N_*(1)\approx 2.77, N_*(2)\approx 6.91$ | Analytic finiteness; representative grid bounds |

**What is NOT proved or claimed**: Low-harmonic TT linearized vacuum gravitational zero modes ($1 \le N \le 7$ analytically / $1 \le N \le 6$ numerically on singly spinning 5D Myers–Perry; $1 \le N \le 5$ on Emparan–Reall black rings; low $N$ on doubly spinning MP and sub-critical PS rings) remain **open**. No zero-mode exclusion is proved for balanced PS rings with $d > 1$ and $t \ge t_*(d)$ (where accepted submissions #8655 and #11390 construct high-$N$ stationary gravitational zero modes and nonlinear $\mathbb{R}\times U(1)$ vacuum black holes at $d = 2, t \approx 0.9457$). Because Reall's §2.1 proposal (`hep-th/0211290`) concerns a stationary symmetry-breaking **gravitational** zero mode of the black hole itself (including low harmonics), we do **not** claim that Reall's linear test fails or is resolved, nor that no stationary gravitational zero modes exist on 5D Myers–Perry or balanced black rings.

---

### Theorem 1 (Exact Positivity, Absence of Zero-Energy Null Orbits, and Scalar, Maxwell, and High-$N$ Gravitational Zero-Mode Exclusions on 5D Myers–Perry Black Holes)

Consider any five-dimensional Myers–Perry black hole with horizon radius $r_+ > 0$ and arbitrary spin parameters $(a, b) \in \mathbb{R}^2 \setminus \{(0,0)\}$ satisfying $r_+^2 \ge |ab|$ (covering non-extremal $r_+^2 > |ab|$, extremal $r_+^2 = |ab|$, singly spinning, equal-spin, unequal-spin, and counter-rotating configurations). Let $T = \partial_t$, $Z = \Omega_1\partial_\phi + \Omega_2\partial_\psi$ ($\Omega_1 = \frac{a}{r_+^2+a^2}$, $\Omega_2 = \frac{b}{r_+^2+b^2}$) so the horizon null generator is $K = T + Z$, and let $k = \Omega_2\,d\phi - \Omega_1\,d\psi$ be the synchronized stationary covector annihilating $\mathrm{span}(T, Z)$.

1. **(a) Exact Two-Term Positivity Identity & Complete Absence of Zero-Energy Null Orbits**: Everywhere on the exterior $r > r_+$, $\theta \in (0, \pi/2)$ (with $\Sigma = r^2 + a^2\cos^2\theta + b^2\sin^2\theta$ and inner horizon $r_-^2 = a^2 b^2/r_+^2$),
   $$P_{\rm MP}(r, \theta) \equiv g^{-1}(k, k) = \frac{1}{\Sigma(r,\theta)}\!\left(\frac{\Omega_1^2}{\cos^2\theta} + \frac{\Omega_2^2}{\sin^2\theta}\right) + \frac{(r_+^4 - a^2 b^2)(a^2 - b^2)^2}{\Sigma(r,\theta)\,(r^2 - r_-^2)\,(r_+^2+a^2)^2(r_+^2+b^2)^2} > 0.$$
   Hence $\mathrm{span}(T, Z)$ is strictly timelike throughout the domain of outer communications ($\det G_{T, Z} < 0$), $P_{\rm MP}$ extends smoothly and remains strictly positive even **on** the event horizon $r = r_+$ (including the extremal limit $r_+ = r_-$), and **no 5D Myers–Perry black hole admits any zero-energy, $Z$-orthogonal null vector anywhere on or outside the horizon**. In particular, the stationary zero-energy null-orbit confinement mechanism producing high-$N$ zero modes on near-extremal $d=2$ Pomeransky–Sen'kov rings in #8655/#11390 cannot occur on any 5D Myers–Perry black hole.

2. **(b) Dimensional Sharpness ($D = 5$ vs. $D = 6$)**: The universal positivity of $P_{\rm MP}$ is specific to five dimensions. In $D = 6$ Myers–Perry black holes, $-\det G_{T, Z}$ changes sign outside the horizon for sufficiently asymmetric ultraspinning configurations: for the strictly non-extremal rational black hole $r_+ = 1, a_1 = 10, a_2 = 1, \mu = 202$ ($\Delta(r) = (r-1)(r^3+r^2+102r-100) > 0$ for all $r > 1$, $\Delta'(1) = 4 > 0$, rational velocity ratio $\Omega_2/\Omega_1 = 101/20$), at the exterior point $r = 2, \mu_1^2 = 4/5, \mu_2^2 = 1/5, \alpha = 0$ we obtain in exact rational arithmetic
   $$-\det G_{T, Z} = -\frac{209851}{6324620} \approx -0.0331800171 < 0.$$

3. **(c) Unconditional Massless Scalar ($s=0$) Zero-Mode Exclusion (All $N \ge 1$)**: For any 5D Myers–Perry black hole with rational $\Omega_2/\Omega_1 = q/p$ (allowing $q = 0, p = 1$ for singly spinning) and **every** integer $N \ge 1$, there exists no nontrivial regular, finite-energy stationary massless scalar zero mode $\Phi = e^{iN(q\phi - p\psi)} u(r,\theta)$ solving $\Box_g \Phi = 0$.

4. **(d) High-$N$ Exclusion of Maxwell ($s=1$) and Transverse-Traceless Linearized Vacuum Gravitational ($s=2$) Zero Modes**: On every non-extremal 5D Myers–Perry black hole with rational $\Omega_2/\Omega_1 = q/p$, the Lorentzian ADM coercivity form for the stationary wave/Lichnerowicz operators $W_s = -\Box_g - 2\mathbf{1}_{s=2}\mathrm{Riem}$ ($s=1,2$) has finite global ratios $R_1 = \sup r_{\rm rot}/P$, $R_2 = \sup K_0^2/P$, $R_3 = \sup |\mathrm{Riem}|_+^{\rm ADM}/P$. Consequently, no nontrivial regular, finite-energy stationary $\mathbb{R}\times U(1)_Z$-invariant Maxwell 1-form ($s=1$, $W_1 v = 0$) or transverse-traceless linearized vacuum gravitational ($s=2$, $W_2 h = 0$) zero mode exists for any integer $N > N_*(s) \equiv s R_1 + \sqrt{s^2 R_1^2 + 3 s^2 R_2 + 2\mathbf{1}_{s=2} R_3}$ (with $N > s$ ensuring axis integrability).
   In particular, for **every singly spinning 5D Myers–Perry black hole** ($b = 0$, $0 \le \eta = \frac{a^2}{r_+^2+a^2} < 1$, $Z = \partial_\phi$, $k = d\psi$), we prove purely analytically (zero computer assistance) the exact identities
   $$\frac{r_{\rm rot}}{P} = \sqrt{1 - \frac{\mu\cos^2\theta}{\Sigma}} \le 1, \qquad \big(|\mathrm{Riem}|_+^{\rm ADM}\big)^2 = \frac{24\,\mu^2}{\Sigma^4}\Big(3 + 4\sinh^2(2\beta)\Big),$$
   and the exact global spin-independent inequalities
   $$R_1 \le 1, \qquad R_2 \le \frac{31}{36} \approx 0.861111, \qquad R_3 \le 6\sqrt{2} \approx 8.485281$$
   (with $R_3 = 6\sqrt{2}$ sharp at 5D Schwarzschild $a = 0, r = r_+, \theta = 0$). This yields the **uniform, spin-independent exclusion** across the entire singly spinning 5D Myers–Perry family $0 \le \eta < 1$:
   - **Maxwell 1-form ($s=1$, $W_1 v = 0$)**: No stationary $\partial_\psi$-breaking Maxwell zero mode for any **$N \ge 3$** analytically ($N_*(1) \le 1 + \sqrt{43/12} \approx 2.893 < 3$);
   - **TT linearized vacuum gravitational ($s=2$, $W_2 h = 0$)**: No stationary $\partial_\psi$-breaking TT gravitational zero mode for any **$N \ge 8$** analytically ($N_*(2) \le 2 + \sqrt{43/3 + 12\sqrt{2}} \approx 7.595 < 8$); numerical grid evaluation over $a/r_+ \in [0, 1000]$ yields $R_2^{\max} \approx 0.260673$, sharpening this **numerically to $N \ge 7$** ($N_*(2) \le 6.909 < 7$). Low harmonics ($1 \le N \le 7$ analytically / $1 \le N \le 6$ numerically) remain open.
   - **Representative doubly spinning 5D MP numerical grid bounds**: Equal-spin $a=b=0.5$ ($k=d\phi-d\psi$): $N_*(1) = 2.26$ (Maxwell), $N_*(2) = 5.41$ (TT gravitational); equal-spin $a=b=0.8$: $N_*(1) = 2.47$, $N_*(2) = 5.94$; ratio-2 $a=0.2, b\approx 0.4693$ ($k=2d\phi-d\psi$): $N_*(1) = 2.04$, $N_*(2) = 4.48$.

---

### Theorem 2 (Exact $0 \le d \le 1$ Positivity, 2D $(d, t)$ Null-Orbit Phase Diagram, Field-Specific Ring Exclusions, and Boosted 4D Kerr Black String Origin for Balanced Pomeransky–Sen'kov Rings)

Consider the full two-parameter family of balanced (conical-singularity-free) Pomeransky–Sen'kov (PS) black rings with $\lambda = u(1+t)$, $\nu = u^2 t$, $(u, t) \in (0, 1) \times [0, 1)$, and horizon angular-velocity ratio $d = \Omega_{\rm polar}/\Omega_{\rm ring} = \frac{\sqrt{t}(1+u^2)}{u(1+t)} \in [0, \infty)$ (with $t = 0, d = 0$ giving the Emparan–Reall singly spinning black ring). In Durkee's conventions ($\phi$=polar, $\psi$=ring), the synchronized covector $k = d\,d\psi - d\phi$ satisfies $P = g^{-1}(k,k) = \frac{(x-y)^2}{R^2 H(x,y)}(V_x(x) + V_y(y))$.

1. **(a) Exact Global Positivity for All $0 \le d \le 1$, and Scalar, Maxwell, & High-$N$ Gravitational Exclusions on Emparan–Reall and Sub-Critical Balanced PS Rings**:
   Setting $w = 1 + uy \in (0, 1 - u]$ ($w = 0$ at the horizon $y = -1/u$, $w = 1 - u$ at the axis $y = -1$), we prove the exact algebraic identity
   $$V_y\!\left(-\frac{1-w}{u}\right) - V_y\!\left(-\frac{1}{u}\right) = \frac{w\, t\,(1-u^2 t)^2\,\big(\overline{C}_0 + \overline{C}_1 w + \overline{C}_2 w^2\big)}{(1+t)^2\big((1-w)^2 - u^2\big)\big(1 - t(1-w)\big)},$$
   where
   $$\begin{aligned}
   \overline{C}_0 &= 4(1 - u^2 t)(u^2 - t), \qquad \overline{C}_1 = 2(1 - u^2 t)\big((1 - u^2) + t(3 + u^2)\big) > 0, \\
   \overline{C}_2 &= -(1 + 2t)(1 - u^2) + u^2 t^2(3 + u^2), \qquad \overline{C}_0 + \overline{C}_1(1-u) + \overline{C}_2(1-u)^2 = (1-ut)^2(1+u^2)^2 > 0,
   \end{aligned}$$
   together with the exact horizon positivity identity $H(x, -1/u) = (1-u^2 t^2)\big[(1+ux)^2 + t(x+u)^2 + (1-t)u^2(1-x^2)\big] > 0$.
   Consequently, since $0 < d \le 1 \iff 0 < t \le u^2 < 1 \iff \overline{C}_0 \ge 0$, every balanced PS ring with **$0 \le d \le 1$** satisfies $V_y(y) > V_y(-1/u)$ on $(-1/u, -1)$ and therefore **$P(x, y) > 0$ strictly everywhere on the entire exterior for every $t \in [0, 1)$**. Hence **no balanced PS black ring with $0 \le \Omega_{\rm polar}/\Omega_{\rm ring} \le 1$** (including all Emparan–Reall singly spinning rings $d = 0$ and the equal-velocity curve $d = 1$) admits a stationary zero-energy null orbit.
   - **Massless scalar zero-mode exclusion ($s = 0$)**: Every balanced PS black ring with rational $d$ satisfying $P(x, y) > 0$ globally on the exterior—proved analytically for **all $0 \le d \le 1$** (all $t \in [0, 1)$, including all Emparan–Reall rings) and holding for **$d > 1$ whenever $0 < t < t_*(d)$**—admits no nontrivial regular, finite-energy stationary $\mathbb{R}\times U(1)_Z$-invariant massless scalar zero mode ($\Box_g \Phi = 0$) for any $N \ge 1$.
   - **Maxwell ($s = 1$) and high-$N$ TT linearized gravitational ($s = 2$) zero-mode exclusions**:
     * On **Emparan–Reall black rings** ($\nu = 0, d = 0, k = d\phi_{\rm polar}$), we prove purely analytically that $g_{\psi\psi} > 0 \implies g^{tt} < 0$ globally (via the exact cancellation identity $(1+\lambda)^3(1+y) + 2(1-\lambda)(1-y)(1+\lambda y) = H(y)\big[(3+\lambda)-(1-\lambda)y\big]$), that
       $$\frac{r_{\rm rot}}{P} = \sqrt{1 - \frac{\lambda(1-x^2)\big(-4y(1+\lambda x) + \lambda(3+x^2)\big)}{4(1 + 2\lambda x + \lambda^2)}} \le 1,$$
       and that $R_2(\lambda), R_3(\lambda) < \infty$ for every $\lambda \in (0, 1)$ (so finite thresholds $N_*(1;\lambda), N_*(2;\lambda) < \infty$ exist analytically for every Emparan–Reall ring). In the thin-ring limit $\lambda \to 0^+$ (boosted 4D Schwarzschild black string with $v^2 = 1/2$), $R_2 \to 1/8$ and $R_3 \to 2\sqrt{3} \approx 3.464102$ analytically; in the fat-ring limit $\lambda \to 1^-$, $(R_2, R_3)$ approach the singly spinning 5D MP $a/r_+ \to \infty$ values $(\approx 0.197, \approx 2.97)$. Direct Cartan-coframe ADM verification across $\lambda \in [0.001, 0.99]$ ($\max|\mathrm{Ric}| \le 3.7\times 10^{-6}$) gives $R_2 \le 0.2171$, $R_3 \le 3.4639$, yielding the numerical exclusions **$N \ge 3$ for Maxwell ($N_*(1) \le 2.285 < 3$)** and **$N \ge 6$ for TT linearized gravitational zero modes ($N_*(2) \le 5.577 < 6$)**. Low harmonics ($1 \le N \le 5$) remain open.
     * On any **non-extremal balanced PS ring** with rational $d = q/p$ in the global positivity region $P > 0$ (all $0 < d \le 1$, and $d > 1$ with $0 < t < t_*(d)$), stable causality $g^{tt} < 0$ (Chruściel–Szybka `1010.0213`) and smoothness/decay of $K_0, |\mathrm{Riem}|_+^{\rm ADM}$ yield finite $R_1, R_2, R_3 < \infty$ and hence finite high-$N$ exclusion thresholds $N_*(1), N_*(2) < \infty$ analytically. Representative exterior-grid evaluations give: at $d = 1, t = 0.5$ ($u = 1/\sqrt{2}$, $k = d\psi - d\phi$), $N_*(1) \approx 2.52$ (Maxwell), $N_*(2) \approx 6.15$ (TT gravitational); at $d = 2, t = 0.5 < t_*(2)$ ($k = 2d\psi - d\phi$), $N_*(1) \approx 2.77$ (Maxwell), $N_*(2) \approx 6.91$ (TT gravitational).

2. **(b) Exact 2D $(d, t)$ Null-Orbit Phase Diagram for $d > 1$ — Dependence on $t$**:
   For $d > 1$ (equivalently $u^2 < t < 1$, where $\overline{C}_0 < 0$ so $V_y(y)$ dips below its horizon value $V_y(-1/u)$), **not every $d > 1$ balanced ring has a zero-energy null orbit**: the existence of a zero-energy null orbit depends on $t$.
   - **Global positivity for small/moderate $t$ at $d > 1$**: Along every fixed $d > 1$ curve, as $t \to 0^+$ ($u \sim \sqrt{t}/d \to 0$), $V_x(x) + V_y(y) = \frac{1}{1-x^2} + O(\sqrt{t}) > 0$ strictly everywhere outside the horizon. At finite $t$ well into the $d > 1$ region, exact $\mathbb{Q}[x], \mathbb{Q}[s]$ Sturm root-counting proves:
     * At $(u, t) = (1/4, 1/2)$ ($d = \frac{17\sqrt{2}}{12} \approx 2.00346921 > 1$): $V_x(x) > \frac{113}{100}$ on $(-1, 1)$ and $V_y(y) > -\frac{21}{50}$ on $(-4, -1)$, hence **$V_x(x) + V_y(y) > \frac{71}{100} = 0.71 > 0$** everywhere outside the horizon (actual minimum $+0.72518363$ at $x \approx -0.224183, y \approx -3.009601$).
     * At $(u, t) = (1/2, 1/2)$ ($d = \frac{5\sqrt{2}}{6} \approx 1.17851130 > 1$): $V_x(x) > \frac{61}{50}$ on $(-1, 1)$ and $V_y(y) > -\frac{59}{100}$ on $(-2, -1)$, hence **$V_x(x) + V_y(y) > \frac{63}{100} = 0.63 > 0$** everywhere outside the horizon (actual minimum $+0.63840997$ at $x \approx -0.441848, y \approx -1.746012$).
   - **Exact extremal ($t = 1$) negativity identity proving existence of $t_*(d) \in (0, 1)$ for every $d > 1$**: At $t = 1$ ($\lambda = 2u, \nu = u^2, d = \frac{1+u^2}{2u} \in (1, \infty)$ for $u \in (0, 1)$), we prove identically in $\mathbb{Q}(u)$ that
     $$V_x(-u)\Big|_{t=1} = \frac{5 + 2u^2 + 5u^4 - 4u^6}{4}, \qquad \lim_{y \to -1/u^+} V_y(y)\Big|_{t=1} = \frac{-6 + u^2 - 8u^4 + 5u^6}{4},$$
     whose sum collapses to the exact negative cube
     $$V_x(-u)\Big|_{t=1} + \lim_{y \to -1/u^+} V_y(y)\Big|_{t=1} = -\frac{(1 - u^2)^3}{4} < 0 \qquad \forall\, u \in (0, 1).$$
     Hence for every fixed $d > 1$ (with $u_{\rm ext}(d) = d - \sqrt{d^2 - 1} \in (0, 1)$), there is a fixed interior exterior point $(x, y) = (-u_{\rm ext}(d), -s_0/u_{\rm ext}(d))$ ($s_0 \in (u_{\rm ext}(d), 1)$) at which $V_x + V_y < 0$ for all $t < 1$ sufficiently close to $1$. By continuity in $t$, **every constant-$d$ family with $d > 1$ admits a contact threshold $t_*(d) \in (0, 1)$**.
   - **Exact role of $d = 1$ vs. the 2D contact curve $t = t_*(d)$**: Thus $d = 1$ separates the constant-$d$ families ($0 \le d \le 1$) on which $V_x + V_y > 0$ globally for **all** $t \in [0, 1)$ (no zero-energy null orbit at any $t$) from the constant-$d$ families ($d > 1$) on which a zero-energy null orbit appears above a near-extremal threshold $t \ge t_*(d)$ (with $t_*(d)$ decreasing monotonically from $1$ as $d \to 1^+$ to $t_*(\infty) = 0.937564897081389\dots$ as $d \to \infty$). In the full 2D $(d, t)$ parameter space, the boundary separating global positivity ($V_x + V_y > 0$ everywhere outside the horizon) from null-orbit formation ($V_x + V_y \le 0$ somewhere outside the horizon) is the curve $t = t_*(d)$ ($d > 1$); in particular, numerical scanning confirms $V_x + V_y > 0$ globally on the entire region $\{0 \le d \le 1,\; 0 \le t < 1\} \cup \{d > 1,\; 0 < t < t_*(d)\}$ (including all balanced PS rings with $t < t_*(\infty) \approx 0.937565$ regardless of $d$).

3. **(c) Exact Boosted 4D Kerr Black String Classification & Exact Thin-Ring Limit ($d \to \infty$)**: For a 5D boosted 4D Kerr black string (horizon ratio $t = r_-/r_+ \in [0, 1]$, spin $\chi = \frac{2\sqrt{t}}{1+t}$, boost velocity $v \in [0, 1)$), the synchronized potential separates as
   $$P_{\rm BK}(r, \theta; v, t) = \Omega_K^2 + \frac{v^2}{\Sigma}\!\left[\frac{(1 - a\Omega_K\sin^2\theta)^2}{\sin^2\theta} - \frac{((r^2+a^2)\Omega_K - a)^2}{\Delta}\right],$$
   attains its unique global polar minimum strictly on the equator $\theta = \pi/2$, and exhibits the **exact sharp boost threshold $v_c = 1/\sqrt{3}$**:
   - For $0 \le v^2 \le 1/3$: $P_{\rm BK} > 0$ strictly everywhere on $r > r_+$ for all Kerr spins $0 \le \chi \le 1$.
   - For $1/3 < v^2 < 1$: $P_{\rm BK}$ first touches zero at the unique root $t_*(v^2) \in (\max(0, 2-3v^2), 1)$ of the cubic $t(t + v^2)^2 - 4v^2(1-v^2)(1+t) = 0$, at radius $r_*/r_+ = \frac{t_* + v^2}{2(1-v^2)}$.
   At the 5D blackfold equilibrium boost $v^2 = 1/2$, this reduces **identically** to the exact thin-ring ($u \to 0, d \to \infty$) limit of the balanced PS contact curve:
   $$4 t^3 + 4 t^2 - 3 t - 4 = 0, \qquad t_*(\infty) = \frac{-2 + (73 + 6\sqrt{87})^{1/3} + (73 - 6\sqrt{87})^{1/3}}{6} = 0.937564897081389\dots$$
   with $r_*(\infty)/r_+ = t_*(\infty) + \frac{1}{2} = 1.437564897081389\dots$, $s_*(\infty) = \lim_{u\to 0}(-uy_*) = \frac{2}{1+2t_*(\infty)} = 0.695620769560\dots$, exact closed-form vacuum spin identity $\omega_1^2 + \omega_2^2 = 2a^2 = 0.162878102995\dots$, and exact thin-ring WKB crossing shift $\sigma_*^{(1)}(\infty) = 0.634742359050\dots$. Numerical tracking of the full PS contact curve across $d \in [1.1, 5000]$ confirms monotonic decrease of $t_*(d)$ from $1$ down to $t_*(\infty)$ and exact reproduction of #8655/#11390 at $d = 2$ ($t_*(2) = 0.945850540797$, $\sigma_*(2) = 0.55276676$).

4. **(d) Exact $O((1-u)^3)$ Myers–Perry Limit ($d \to 1^+$) of the PS Contact Curve**: Setting $u = 1 - \varepsilon$, $t = 1 - \tau\varepsilon$, $x = -1 + \xi\varepsilon$ ($\xi > 0$), and $s = -uy = 1 - \eta\varepsilon$ ($\eta \in (0, 1)$), the orders $\varepsilon^0, \varepsilon^1, \varepsilon^2$ of $V_x + V_y$ cancel identically, yielding the exact closed-form leading potential
   $$\lim_{\varepsilon \to 0^+} \frac{V_x + V_y}{\varepsilon^3} = \frac{(2+\tau)^2}{2}\!\left[\xi + \frac{1+\tau}{\xi} + \frac{\tau(\tau^2 - 2\tau - 4) + (\tau^2 - 4\tau - 4)\xi}{(1+\xi)(1+\tau+\xi)} + (2\tau - 3) - \eta + \frac{1+\tau}{1-\eta} + \frac{4\tau}{\tau+\eta}\right].$$
   Its unique zero-minimum threshold gives the exact limiting slope $\tau_* = \lim_{u\to 1^-} \frac{1-t_*(u)}{1-u} = 0.06371225140275\dots$ ($\xi_* = 1.00667147154756\dots$, $\eta_* = 0.34808225289940\dots$) and the exact square-root scaling law as the ring approaches the Myers–Perry boundary $d \to 1^+$:
   $$1 - t_*(d) \sim \tau_* \sqrt{\frac{8}{4 - \tau_*^2}}\,\sqrt{d - 1} \approx 0.09014848354887\,\sqrt{d - 1}.$$

## Claim

partial result

## Which open part

PC-1680 asks whether regular stationary asymptotically flat 5D vacuum black holes exist whose full continuous isometry group is strictly $\mathbb{R} \times U(1)$ (Reall's conjecture). Earlier accepted submission #11390 (building on #8655) addresses the nonlinear existence question in the affirmative along the single 1D near-extremal Pomeransky–Sen'kov curve $d = \Omega_{\rm polar}/\Omega_{\rm ring} = 2$ near $t_*(2) \approx 0.94585$ (constructing $\mathbb{R}\times U(1)$ black holes at $N = 4096$ via computer-assisted Arb certificates and for non-effective $N \ge N_0$).

This submission does **not** settle whether low-harmonic stationary gravitational zero modes exist on 5D Myers–Perry black holes or Emparan–Reall black rings (Reall's §2.1 proposal), nor does it construct new nonlinear $\mathbb{R}\times U(1)$ vacuum black holes. Instead, it establishes complementary, strictly non-overlapping geometric and field-specific linear results across the full landscape of explicit 5D vacuum black holes:
1. **Exact null-orbit classification across all 5D Myers–Perry black holes and the full 2D $(d, t)$ Pomeransky–Sen'kov parameter space**: Proves purely analytically that zero-energy $Z$-orthogonal null orbits are strictly impossible on **all** 5D Myers–Perry black holes (specific to $D = 5$, refuted in $D = 6$ by an exact rational counterexample) and on **all** balanced PS black rings with $0 \le d \le 1$ (for every $t \in [0, 1)$, including all Emparan–Reall rings); proves analytically that for every $d > 1$, global positivity holds for small $t$ (with exact Sturm certificates at $(u,t) = (1/4,1/2)$ and $(1/2,1/2)$) while negativity occurs near $t = 1$ (via $V_x(-u)|_{t=1} + \lim_{y\to -1/u^+} V_y(y)|_{t=1} = -\frac{(1-u^2)^3}{4} < 0$), determining the exact 2D phase boundary $t = t_*(d)$ ($d > 1$) together with its exact thin-ring cubic ($d \to \infty$, matched identically to the boosted 4D Kerr black string at $v^2 = 1/2 > v_c^2 = 1/3$) and its exact $O((1-u)^3)$ Myers–Perry scaling ($d \to 1^+$).
2. **Field-specific stationary $\mathbb{R}\times U(1)_Z$-invariant linear zero-mode exclusions**: Establishes unconditional all-$N$ ($N \ge 1$) **massless scalar** exclusions wherever $P > 0$ globally (all 5D MP, all $0 \le d \le 1$ PS rings, and sub-critical $d > 1, t < t_*(d)$ PS rings); purely analytic spin-independent **Maxwell** ($N \ge 3$) and high-$N$ **TT linearized gravitational** ($N \ge 8$ analytically, $N \ge 7$ numerically) exclusions across all singly spinning 5D MP black holes; analytic finiteness of $N_*(1), N_*(2)$ plus Cartan-ADM numerical exclusions (**Maxwell $N \ge 3$**, **TT gravitational $N \ge 6$**) across Emparan–Reall black rings ($\lambda \in [0.001, 0.99]$); and analytic finiteness plus representative grid thresholds on doubly spinning 5D MP and sub-critical balanced PS rings.

Remaining open: low-harmonic stationary linearized gravitational zero modes ($1 \le N \le 7$ analytically / $1 \le N \le 6$ numerically on singly spinning 5D Myers–Perry; $1 \le N \le 5$ on Emparan–Reall rings; low $N$ on doubly spinning MP and sub-critical PS rings), nonlinear continuation along general $d > 1$ balanced PS curves beyond $d = 2$, and non-perturbative/disconnected $\mathbb{R}\times U(1)$ vacuum solutions.

## Derivation

We use mostly-plus metric signature $(-,+,+,+,+)$.

### 1. Proof of Theorem 1(a): Exact Positivity Identity on All 5D Myers–Perry Black Holes

In Boyer–Lindquist coordinates $(t, \phi, \psi, r, \theta)$, the general 5D Myers–Perry metric is
$$ds^2 = -dt^2 + \frac{\mu}{\Sigma}\big(dt - a s^2 d\phi - b c^2 d\psi\big)^2 + (r^2+a^2)s^2 d\phi^2 + (r^2+b^2)c^2 d\psi^2 + \frac{\Sigma r^2}{\Delta} dr^2 + \Sigma d\theta^2,$$
where $s = \sin\theta$, $c = \cos\theta$, $\Sigma = r^2 + a^2 c^2 + b^2 s^2$, $\mu = \frac{(r_+^2+a^2)(r_+^2+b^2)}{r_+^2}$, $r_-^2 = \frac{a^2 b^2}{r_+^2}$, and $\Delta = (r^2+a^2)(r^2+b^2) - \mu r^2 = (r^2 - r_+^2)(r^2 - r_-^2)$. Regularity requires $r_+^2 \ge |ab|$ (so $r_+^4 - a^2 b^2 \ge 0$, with equality iff extremal). The horizon angular velocities are $\Omega_1 = \frac{a}{r_+^2+a^2}$ and $\Omega_2 = \frac{b}{r_+^2+b^2}$, with $Z = \Omega_1\partial_\phi + \Omega_2\partial_\psi$ and $k = \Omega_2 d\phi - \Omega_1 d\psi$.

**Step 1 (Exact determinant $\det G$)**: The $3\times 3$ Killing Gram matrix $G$ on $(T, \partial_\phi, \partial_\psi)$ has rank-one update form $G = D + \frac{\mu}{\Sigma} w w^T$ with $D = \mathrm{diag}(-1, (r^2+a^2)s^2, (r^2+b^2)c^2)$ and $w = (1, -a s^2, -b c^2)^T$. Computing
$$w^T D^{-1} w = -1 + \frac{a^2 s^2}{r^2+a^2} + \frac{b^2 c^2}{r^2+b^2} = -\frac{r^2\Sigma}{(r^2+a^2)(r^2+b^2)},$$
the matrix determinant lemma yields $\det G = -\Delta s^2 c^2$.

**Step 2 (Cofactor relation)**: Choose $\alpha, \beta \in \mathbb{R}$ with $\Omega_1\beta - \Omega_2\alpha = 1$ (valid since $(a,b) \neq (0,0) \implies (\Omega_1,\Omega_2) \neq (0,0)$) and form the unimodular change of basis $M = \begin{pmatrix} 1 & 0 & 0 \\ 0 & \Omega_1 & \alpha \\ 0 & \Omega_2 & \beta \end{pmatrix}$ from $(T, \partial_\phi, \partial_\psi)$ to $(T, Z, W)$. Then $M^T k = (0, 0, -1)^T$, so
$$P_{\rm MP} = k^T G^{-1} k = \big((M^T G M)^{-1}\big)_{33} = \frac{\det G_{T, Z}}{\det G} = \frac{-\det G_{T, Z}}{-\det G}.$$

**Step 3 (Exact algebraic factorization of $-\Sigma\det G_{T, Z}$)**: Let $X = (r^2+a^2)\Omega_1^2 s^2 + (r^2+b^2)\Omega_2^2 c^2$ and $Y = a\Omega_1 s^2 + b\Omega_2 c^2$. Since $g_{tt} = -1 + \frac{\mu}{\Sigma}$, $g_{tZ} = -\frac{\mu}{\Sigma} Y$, and $g_{ZZ} = X + \frac{\mu}{\Sigma} Y^2$, the $\frac{\mu^2}{\Sigma^2} Y^2$ terms cancel identically: $-\Sigma \det G_{T, Z} = (\Sigma - \mu) X + \mu Y^2$. Writing $u = r^2 - r_+^2 > 0$, we have $\Sigma - \mu = u - a^2 s^2 - b^2 c^2 - \frac{a^2 b^2}{r_+^2}$, $X = u(\Omega_1^2 s^2 + \Omega_2^2 c^2) + Y$, and $\mu Y = a^2 s^2 + b^2 c^2 + \frac{a^2 b^2}{r_+^2}$, so the $u^0$ term vanishes identically:
$$-\Sigma\det G_{T, Z} = u^2(\Omega_1^2 s^2 + \Omega_2^2 c^2) + u\Big[Y - \Big(a^2 s^2 + b^2 c^2 + \frac{a^2 b^2}{r_+^2}\Big)(\Omega_1^2 s^2 + \Omega_2^2 c^2)\Big].$$
Substituting $Y = (r_+^2 + a^2)\Omega_1^2 s^2 + (r_+^2 + b^2)\Omega_2^2 c^2$, using $\Omega_1^2 - \Omega_2^2 = \frac{(a^2 - b^2)(r_+^4 - a^2 b^2)}{(r_+^2+a^2)^2(r_+^2+b^2)^2}$ and $u + \frac{r_+^4 - a^2 b^2}{r_+^2} = r^2 - r_-^2$, gives
$$-\Sigma\det G_{T, Z} = (r^2 - r_+^2)\!\left[(r^2 - r_-^2)(\Omega_1^2 s^2 + \Omega_2^2 c^2) + (r_+^4 - a^2 b^2)\frac{(a^2 - b^2)^2 s^2 c^2}{(r_+^2+a^2)^2(r_+^2+b^2)^2}\right].$$
Dividing by $-\Sigma\det G = \Sigma(r^2 - r_+^2)(r^2 - r_-^2) s^2 c^2$ cancels $(r^2 - r_+^2)$ identically and yields the two-term formula for $P_{\rm MP}(r,\theta)$. Since $r_+^4 \ge a^2 b^2$, $r^2 > r_-^2$, and $(\Omega_1,\Omega_2) \neq (0,0)$, both terms are non-negative and the first is strictly positive on $[r_+, \infty) \times (0, \pi/2)$ (with the second term vanishing prior to division by $r^2 - r_-^2$ in the extremal limit $r_+^2 = |ab|$). Any zero-energy $Z$-orthogonal null covector $p_\mu$ has $(p_t, p_\phi, p_\psi) = \alpha k$, giving $g^{\mu\nu} p_\mu p_\nu = g^{rr} p_r^2 + g^{\theta\theta} p_\theta^2 + \alpha^2 P_{\rm MP} > 0$ unless $p_\mu = 0$. $\square$

### 2. Proof of Theorem 1(b): Exact $D = 6$ Counterexample

For general $D = 2n + 1 + \varepsilon$ ($\varepsilon \in \{0, 1\}$, $p = 2 - \varepsilon$) Myers–Perry black holes, $\Pi(r) = \prod_{i=1}^n (r^2+a_i^2)$, $\Delta(r) = \Pi(r) - \mu r^p$, $\mu = \Pi(r_+)/r_+^p$, $F = 1 - \sum_i \frac{a_i^2\mu_i^2}{r^2+a_i^2}$, $f = \frac{\mu r^p}{\Pi F}$, and the same rank-one cancellation gives
$$-\det G_{T, Z} = (1 - f) X + f Y^2 = \frac{\Delta(r)(X - Y^2) - \Pi(r)\big[X(1 - F) - Y^2\big]}{\Pi(r) F},$$
where $X = \sum_i (r^2+a_i^2)\Omega_i^2\mu_i^2$ and $Y = \sum_i a_i\Omega_i\mu_i^2$. In $D = 6$ ($n=2, \varepsilon=1, p=1$), setting $r_+ = 1, a_1 = 10, a_2 = 1$ gives $\mu = 202$, $\Omega_1 = 10/101$, $\Omega_2 = 1/2$ ($\Omega_2/\Omega_1 = 101/20$), and $\Delta(r) = (r-1)(r^3 + r^2 + 102 r - 100)$. Since $q(r) = r^3 + r^2 + 102 r - 100$ has $q(1) = 4 > 0$ and $q'(r) = 3r^2 + 2r + 102 > 0$ on $[1, \infty)$, $r_+ = 1$ is strictly non-extremal. Evaluating at $r = 2, \mu_1^2 = 4/5, \mu_2^2 = 1/5, \alpha = 0$ yields $\Delta(2) = 116 > 0$, $F = 62/325 > 0$, and $-\det G_{T, Z} = -\frac{209851}{6324620} < 0$. $\square$

### 3. Proof of Theorem 1(c)–(d): Lorentzian ADM Coercivity & Uniform Singly Spinning 5D MP Bounds

#### 3.1 Self-Contained Scalar & Tensor ($s=0,1,2$) Coercivity Identity
Let $(\mathcal{M}, g)$ be a stationary biaxial 5D vacuum black hole with rational horizon angular-velocity ratio, synchronized covector $k$ ($k(T) = k(Z) = 0$), and $P = g^{-1}(k, k) > 0$ strictly on the domain of outer communications.

**Massless scalar fields ($s = 0$)**: For any smooth regular finite-energy stationary mode $\Phi = e^{iN\theta} u$ ($d\theta = k$, $N \ge 1$) solving $-\Box_g \Phi = 0$, the orbit-space reduction gives directly
$$-\Box_g \Phi = -\frac{1}{\sqrt{-g}}\partial_i\big(\sqrt{-g}\, g^{ij}\partial_j u\big) e^{iN\theta} + N^2 P\,\Phi,$$
where $g^{ij}$ ($i, j$ meridional) is strictly positive definite on the 2D orbit space $\mathcal{O}$. Multiplying by $\bar{\Phi}\sqrt{-g}$ and integrating over $\mathcal{O}$ (excising $\varepsilon$-neighborhoods of the horizon and axes and applying radial cutoffs $\chi_R$ at infinity) yields
$$0 = \int_{\mathcal{O}} \Big(g^{ij}\partial_i\bar{u}\,\partial_j u + N^2 P |u|^2\Big)\sqrt{-g}\,dx^3 dx^4,$$
because boundary fluxes vanish at the horizon (linear lapse $L = O(\rho)$ for non-extremal horizons; $L = O(\rho^2)$ for extremal horizons), at every degenerating axis ($u = O(\rho_{\rm ax}^{|m_{\rm ax}|})$ against tube area $O(\rho_{\rm ax})$), and at infinity (finite energy). Since $P > 0$ everywhere on $\mathcal{O}$ and $N \ge 1$, this forces $u \equiv 0$, proving Theorem 1(c) and the scalar part of Theorem 2(a)–(b).

**Maxwell ($s = 1$) and TT linearized gravitational ($s = 2$) fields**: Assume now that $(\mathcal{M}, g)$ is non-extremal and that $\Sigma_0 = \{t = 0\}$ is strictly spacelike on the exterior ($g^{tt} < 0$; for 5D MP, $G_{(\phi,\psi)} = \mathrm{diag}((r^2+a^2)s^2, (r^2+b^2)c^2) + \frac{\mu}{\Sigma} v v^T \succ 0 \implies g^{tt} = \det G_{(\phi,\psi)}/\det G < 0$; for Emparan–Reall rings, $g_{\psi\psi} > 0 \implies g^{tt} < 0$ is proved in §4; for general balanced PS rings, $g^{tt} < 0$ is proved by Chruściel–Szybka `1010.0213`). Let $L = (-g^{tt})^{-1/2}$ be the lapse, $n = L^{-1}(T + \omega^A\partial_{\phi_A})$ the future unit normal to $\Sigma_0$, $d\mu = L\,d\mu_\gamma$, and $(n, e_A, e_i)$ an orbit-invariant orthonormal ADM frame ($A \in \{1,2\}$ angular, $i \in \{3,4\}$ meridional). Define the reflection involution $J n = -n$, $J e_A = e_A$, $J e_i = e_i$ extended multiplicatively to rank-$s$ covariant tensors, so $(u, v)_+ \equiv [Ju, v]_g$ is the positive-definite Euclidean inner product in the ADM frame.

Split $\nabla_X = D_X + B_X$, where $D_X$ preserves $\mathbb{R} n \oplus T\Sigma_0$, satisfies $D J = 0$, and is compatible with $(\cdot, \cdot)_+$, while on 1-forms $(B_X \alpha)(n) = -\alpha(a_X)$ and $(B_X \alpha)(Y) = -\alpha(n) g(a_X, Y)$ with $a_X = \nabla_X n \in T\Sigma_0$. Then $B_X$ is $(\cdot, \cdot)_+$-Hermitian, anticommutes with $J$ ($B_X J = -J B_X$), and satisfies $|B_X v|_+ \le s|a_X|_+ |v|_+$ on rank-$s$ tensors. By orbit-invariance and block-orthogonality, the extrinsic curvature $K_{\mu\nu} = g(\nabla_\mu n, \partial_\nu)$ has $K_{ij} = K_{AB} = 0$, leaving only the mixed block $K_{iA} = g(\nabla_{e_i} n, e_A) = g(\nabla_{e_A} n, e_i)$ with $K_0^2 \equiv \sum_{i,A} K_{iA}^2$. Moreover $[n, e_B] = 0$, $[e_A, e_B] = 0$, and $[n, e_i] \in \mathrm{span}(T, \partial_1, \partial_2) \perp e_j$, so by the Koszul formula $g(\nabla_n e_B, e_C) = g(\nabla_n e_i, e_j) = 0$ and the only nonzero spatial rotation block of $\nabla_n$ is $K_{iB}$ (single-slot operator norm $\le K_0$).

Consider a smooth stationary field $v = e^{iN\theta}\tilde{v}$ ($d\theta = k$, $N > s$ ensuring $N\min(|p|,|q|) > s$ at any axis where $k$ has a nonzero component) regular at the bifurcation surface $\mathcal{B}$ and axes, with finite exterior energy $\int_{\Sigma_0} (|\nabla v|_+^2 + r^{-2}|v|_+^2)\,d\mu < \infty$. Excising $\varepsilon$-neighborhoods of $\mathcal{B}$ and the axes and cutting off at radius $R \to \infty$, Lorentzian integration by parts against $J v$ (using $\nabla_a(Jv) = J(D_a - B_a)v$ and cancellation of the purely imaginary cross terms $\operatorname{Re}[(D_a v, B_a v)_+ - (B_a v, D_a v)_+] = 0$) gives
$$\operatorname{Re}\int (v, -\Box_g v)_+\,d\mu = \int \sum_a \epsilon_a\big(|D_a v|_+^2 - |B_a v|_+^2\big)\,d\mu,$$
with $\epsilon_n = -1$, $\epsilon_A = \epsilon_i = +1$. All boundary fluxes vanish in the limit: at $\mathcal{B}$, $(n, e_\rho)$ coincides with the smooth Kruskal Cartesian frame $(\partial_{T_K}, \partial_{X_K})$ on $\Sigma_0 = \{T_K = 0, X_K = \rho > 0\}$ while $L = O(\rho)$ (the nonnegative acceleration term $+|B_n v|_+^2 \ge 0$ is discarded prior to $\varepsilon \to 0$); at any axis with nonzero azimuthal harmonic $m_{\rm ax}$ ($|m_{\rm ax}| \ge N > s$), smoothness forces $|v|_+ = O(\rho_{\rm ax}^{|m_{\rm ax}|-s})$, $|\nabla v|_+ = O(\rho_{\rm ax}^{|m_{\rm ax}|-s-1})$ against tube area $O(\rho_{\rm ax})$, yielding flux $O(\rho_{\rm ax}^{2(|m_{\rm ax}|-s)}) \to 0$ (and at an axis with $m_{\rm ax} = 0$, $P$ is finite while $|v|_+, |\nabla v|_+ = O(1)$ against tube area $O(\rho_{\rm ax}) \to 0$); at spatial infinity, standard cutoffs $\chi_R$ ($|d\chi_R| \le C/R$) eliminate the outer flux by finite energy.

Expanding the integrand:
- $+|D_i v|_+^2 \ge 0$, $+|B_n v|_+^2 \ge 0$, and $-\sum_{A}|B_{e_A} v|_+^2 - \sum_i |B_{e_i} v|_+^2 \ge -2s^2 K_0^2 |v|_+^2$.
- Along the orbits ($a = n, e_A$), $D_a v = i N k(e_a) v + C_a^{\rm rot} v$. Summing with $\epsilon_a$ produces $N^2(-k(n)^2 + \sum_A k(e_A)^2)|v|_+^2 = N^2 P |v|_+^2$, the nonnegative term $+\sum_A |C_{e_A}^{\rm rot} v|_+^2 \ge 0$, the negative term $-|C_n^{\rm rot} v|_+^2 \ge -s^2 K_0^2 |v|_+^2$, and the cross term $2N \operatorname{Re}(iv, C_{k^\sharp}^{\rm rot} v)_+$. By the Koszul formula, $g(\nabla_{k^\sharp} e_B, e_C) = g(\nabla_{k^\sharp} e_i, e_j) = 0$ and $g(\nabla_{k^\sharp} e_B, e_i) = -\frac{1}{2} k^I e_i(G_{IC}) e_B^C$, so $r_{\rm rot}^2 \equiv \sum_{i,B} |g(\nabla_{k^\sharp} e_B, e_i)|^2 = \frac{1}{4} H^{ij} f^{CD} (k^I \partial_i G_{IC})(k^J \partial_j G_{JD})$ bounds the single-slot operator norm of $C_{k^\sharp}^{\rm rot}$, yielding $2N\operatorname{Re}(iv, C_{k^\sharp}^{\rm rot} v)_+ \ge -2s N r_{\rm rot}|v|_+^2$.
- For $s = 2$ (linearized vacuum Einstein equation in TT gauge: $2\delta R_{ab} = (W_2 h)_{ab} = -\Box_g h_{ab} - 2 R_{acbd} h^{cd} = 0$), Cauchy–Schwarz in the orthonormal ADM frame gives $-2\operatorname{Re}(h, \mathrm{Riem}(h))_+ \ge -2|\mathrm{Riem}|_+^{\rm ADM}|h|_+^2$.

Combining all terms gives the **coercivity bound** (for $s = 1, 2$ and all $N > s$):
$$\operatorname{Re}\int (v, W_s v)_+\,d\mu \ge \int \Big(N^2 P - 2s N r_{\rm rot} - 3s^2 K_0^2 - 2\mathbf{1}_{s=2}|\mathrm{Riem}|_+^{\rm ADM}\Big)|v|_+^2\,d\mu.$$
Whenever $R_1, R_2, R_3 < \infty$, the quadratic $N^2 - 2s R_1 N - (3s^2 R_2 + 2\mathbf{1}_{s=2} R_3)$ is strictly positive for all $N > N_*(s) = s R_1 + \sqrt{s^2 R_1^2 + 3s^2 R_2 + 2\mathbf{1}_{s=2} R_3}$, forcing $v \equiv 0$. On any non-extremal 5D MP black hole, $P$ is strictly positive on $[r_+, \infty) \times (0, \pi/2)$ and scales as $\ge c/(r^2\sin^2\theta\cos^2\theta)$ near the axes and $\ge c/r^2$ at infinity, while $K_0 = O(r^{-4})$, $|\mathrm{Riem}|_+^{\rm ADM} = O(r^{-4})$ are smooth up to $\mathcal{B}$ and $r_{\rm rot}/P$ is bounded globally, guaranteeing $R_1, R_2, R_3 < \infty$.

#### 3.2 Purely Analytic Uniform Bounds on All Singly Spinning 5D Myers–Perry Black Holes ($b = 0$)
Scale to $r_+ = 1$ (all ratios $r_{\rm rot}/P, K_0^2/P, |\mathrm{Riem}|_+^{\rm ADM}/P$ are scale-invariant), so $\mu = 1 + a^2$, $\Sigma = r^2 + a^2 c^2$, $\rho = \sqrt{r^2 - 1}$, $g_{\psi\psi} = r^2 c^2$, $k = d\psi$, and $P = g^{\psi\psi} = \frac{1}{r^2 c^2}$.

1. **Exact $r_{\rm rot}/P$**: Since $\psi$ decouples, $k^\sharp = P\partial_\psi$, and
   $$\frac{r_{\rm rot}^2}{P^2} = \frac{r^2 c^2}{4}\left[\frac{r^2 - 1}{\Sigma}\left(\frac{2}{r}\right)^2 + \frac{1}{\Sigma}\left(\frac{-2s}{c}\right)^2\right] = 1 - \frac{(1 + a^2)c^2}{\Sigma} \le 1 \implies R_1 \le 1.$$

2. **Exact $K_0^2/P$ and proof of $R_2 \le 31/36$**: With $D_{\rm b} \equiv (r^2+a^2)^2 - a^2 s^2(r^2 - 1) = (r^2+a^2)\Sigma + \mu a^2 s^2$, we have $g_{\phi\phi} = \frac{D_{\rm b} s^2}{\Sigma}$, $\omega = -\frac{g_{t\phi}}{g_{\phi\phi}} = \frac{\mu a}{D_{\rm b}}$, and $L = \rho\sqrt{\frac{\Sigma}{D_{\rm b}}}$. Using $K_{i\hat{\phi}} = -\frac{\sqrt{g_{\phi\phi}}}{2L} E_i(\omega)$ gives
   $$K_{3\hat{\phi}} = -\frac{\mu a r s\big(2r^2 + a^2(1+c^2)\big)}{\Sigma^{3/2} D_{\rm b}}, \qquad K_{4\hat{\phi}} = \frac{\mu a^3 s^2 c \rho}{\Sigma^{3/2} D_{\rm b}},$$
   and hence $\frac{K_0^2}{P} = T_1 + T_2$ with $X \equiv r^2 + a^2 \ge \mu$:
   $$T_1 = \frac{\mu^2}{X^2}\cdot \frac{a^2 c^2 r^4}{\Sigma^3}\cdot s^2 \frac{X^2(X+\Sigma)^2}{D_{\rm b}^2}, \qquad T_2 = \frac{\mu^2}{X^2}\cdot \frac{a^2 c^2}{\Sigma}\cdot \frac{a^2 r^2 c^2}{\Sigma^2}\cdot \frac{a^2(r^2-1)}{X^2}\cdot \frac{X^4}{D_{\rm b}^2}.$$
   Setting $\alpha = r^2/\Sigma \in (0, 1]$ and $\lambda = r^2/X \in (0, 1]$: $\frac{a^2 c^2 r^4}{\Sigma^3} = \alpha^2(1-\alpha) \le \frac{4}{27}$; $D_{\rm b} \ge X^2(1 - \lambda(1-\lambda)s^2) \ge \frac{3}{4} X^2$ while $X + \Sigma = X(2 - (1-\lambda)s^2)$ yields $\frac{X(X+\Sigma)}{D_{\rm b}} \le \max\big(2, 1 + \frac{2}{\sqrt{3}}\big) < \frac{9}{4}$, so $T_1 \le \frac{4}{27}\cdot\frac{81}{16} = \frac{3}{4}$; in $T_2$, AM–GM gives $\frac{a^2 r^2 c^2}{\Sigma^2} \le \frac{1}{4}$ and $\frac{a^2(r^2-1)}{X^2} \le \frac{1}{4}$, while $\frac{X^4}{D_{\rm b}^2} \le \frac{16}{9}$, so $T_2 \le \frac{1}{9}$. Adding gives $\frac{K_0^2}{P} \le \frac{3}{4} + \frac{1}{9} = \frac{31}{36}$, proving the **Maxwell** bound $N_*(1) \le 1 + \sqrt{\frac{43}{12}} \approx 2.893 < 3$.

3. **Exact Carter/ADM curvature and proof of $R_3 \le 6\sqrt{2}$**: In the Carter orthonormal coframe
   $$e^0 = \frac{\rho}{\sqrt{\Sigma}}(dt - a s^2 d\phi), \quad e^1 = \frac{s}{\sqrt{\Sigma}}\big((r^2+a^2)d\phi - a dt\big), \quad e^2 = r c\,d\psi, \quad e^3 = \frac{\sqrt{\Sigma}}{r} d\rho, \quad e^4 = \sqrt{\Sigma}\,d\theta,$$
   Cartan's structure equations yield 13 unique nonzero Riemann components parameterized by $w = \frac{\mu}{\Sigma^2}$, $u = \frac{\mu(r^2 - a^2 c^2)}{\Sigma^3}$, $v = \frac{2\mu r a c}{\Sigma^3}$ ($u^2 + v^2 = w^2$):
   $$\begin{gathered}
   R_{0202} = R_{1212} = -R_{2323} = R_{2424} = w, \qquad R_{0101} = R_{0404} = -R_{1313} = -R_{3434} = u, \\
   R_{0303} = -(2u + w), \qquad R_{1414} = 2u - w, \qquad R_{0134} = R_{0413} = -v, \qquad R_{0314} = -2v.
   \end{gathered}$$
   Boosting $(e_0, e_1)$ to the ADM frame $(n, e_{\hat{\phi}})$ with $\cosh\beta = \frac{r^2+a^2}{\sqrt{D_{\rm b}}}$, $\sinh\beta = \frac{a s \rho}{\sqrt{D_{\rm b}}}$, and $\sinh(2\beta) = \frac{2 a s \rho (r^2+a^2)}{D_{\rm b}}$ cancels all $uw$ and $u^2$ cross terms identically, leaving
   $$\big(|\mathrm{Riem}|_+^{\rm ADM}\big)^2 = \frac{72\mu^2}{\Sigma^4}\!\left(1 + \frac{4}{3}\sinh^2(2\beta)\right).$$
   Thus $\frac{|\mathrm{Riem}|_+^{\rm ADM}}{P} \le 6\sqrt{2} \iff Q(r,c,a) \equiv \frac{(1+a^2)^2 r^4 c^4}{(r^2+a^2 c^2)^4}\big(1 + \frac{4}{3}\sinh^2(2\beta)\big) \le 1$:
   - **Case $a^2 \ge 1$**: By AM–GM, $\frac{(1+a^2) r^2 c^2}{(r^2+a^2 c^2)^2} \le \frac{1}{2}$, while $\cosh^2\beta \le \frac{4}{3} \implies \sinh^2(2\beta) \le \frac{16}{9}$, so $Q \le \frac{1}{4}\big(1 + \frac{64}{27}\big) = \frac{91}{108} < 1$.
   - **Case $0 \le a^2 \le 1$**: Since $D_{\rm b} \ge r^2(r^2+a^2)$ and $\frac{4(r^2-1)}{r^4} \le 1$, $\sinh^2(2\beta) \le a^2(1-c^2)$, and monotonicity in $r^2 \ge 1$ gives $\frac{(1+a^2)r^2 c^2}{(r^2+a^2 c^2)^2} \le \frac{(1+a^2)c^2}{(1+a^2 c^2)^2}$. With $A = a^2 \in [0, 1]$, $C = c^2 \in [0, 1]$, the exact algebraic identity
     $$(1 + AC)^2 - (1 + A)C\!\left(1 + \frac{2}{3}A(1 - C)\right) = (1 - C)\!\left(1 - \frac{2}{3}A^2 C\right) + AC\!\left(1 - \frac{2}{3}(1-C)\right) + A^2 C^2 \ge 0$$
     squares to $(1+AC)^4 \ge (1+A)^2 C^2\big(1 + \frac{4}{3}A(1-C)\big)$, giving $Q \le 1$.
   Hence $R_3 \le 6\sqrt{2}$ globally, proving the **TT linearized gravitational** bound $N_*(2) \le 2 + \sqrt{4 + \frac{31}{3} + 12\sqrt{2}} \approx 7.595 < 8$ analytically (sharpened numerically to $N_*(2) \le 6.909 < 7$). $\square$

### 4. Proof of Theorem 2(a): Exact $0 \le d \le 1$ Positivity & Emparan–Reall / PS ADM Bounds

In Durkee's form (`0812.0235`, §2.1–2.2) of the balanced Pomeransky–Sen'kov metric (`hep-th/0612005`), with $\lambda = u(1+t)$, $\nu = u^2 t$, $0 < u < 1$, $0 \le t < 1$, $G(z) = (1-z^2)(1+uz)(1+utz)$, $A(x,y) = G(x)\alpha(y) + G(y)\beta(x)$, and $L(x,y) = G(x)\gamma(y) - G(y)\gamma(x)$, the inverse metric norm of $k = d\,d\psi - d\phi$ ($d = \frac{\sqrt{t}(1+u^2)}{u(1+t)}$) separates as $P(x, y) = \frac{(x-y)^2}{R^2 H(x,y)}(V_x(x) + V_y(y))$ with
$$V_x(x) = \frac{\beta(x) - 2d\gamma(x) - d^2\alpha(x)}{G(x)}, \qquad V_y(y) = \frac{\alpha(y) + 2d\gamma(y) - d^2\beta(y)}{G(y)}.$$
Since $u d = \frac{\sqrt{t}(1+u^2)}{1+t}$ and $\gamma$ contains $\sqrt{\nu} = u\sqrt{t}$, all square roots cancel: $V_x, V_y$ are rational functions of $(u, t, x, y)$. Setting $s = -uy \in (u, 1)$ and $w = 1 - s = 1 + uy \in (0, 1 - u]$, the horizon synchronization $k(K) = 0$ cancels $(1 - s)$ from $B_y(-s/u)$ and $G(-s/u)$, and forming $V_y(-s/u) - V_y(-1/u)$ cancels a second factor of $w = 1 - s$, leaving the exact quadratic identity in Theorem 2(a) with $q(w) = \overline{C}_0 + \overline{C}_1 w + \overline{C}_2 w^2$ (verified symbolically in $\mathbb{Z}[u, t]$ in Suite 4 of `verify.py`).

Because $d - 1 = \frac{(\sqrt{t} - u)(1 - u\sqrt{t})}{u(1+t)}$, we have $0 < d \le 1 \iff 0 < t \le u^2 < 1 \iff \overline{C}_0 = 4(1-u^2 t)(u^2-t) \ge 0$. For every such ring:
1. $q(0) = \overline{C}_0 \ge 0$, $q'(0) = \overline{C}_1 > 0$, and $q(1-u) = (1-ut)^2(1+u^2)^2 > 0$.
2. Whether $\overline{C}_2 \ge 0$ (so $q(w) \ge \overline{C}_1 w > 0$) or $\overline{C}_2 < 0$ (so $q$ is strictly concave and $q(w) > \min\{q(0), q(1-u)\} \ge 0$), we obtain $V_y(y) > V_y(-1/u)$ strictly for all $y \in (-1/u, -1)$.
3. On the horizon $y = -1/u$, the event horizon cross-section $\mathcal{B} \cong S^1 \times S^2$ is strictly Riemannian and $k(K) = 0$, $k \neq 0$ on $\mathcal{B}\setminus\{x = \pm 1\}$, so $P|_{\mathcal{H}}(x) > 0$. Direct expansion gives $H(x, -1/u) = (1-u^2 t^2)\big[(1+ux)^2 + t(x+u)^2 + (1-t)u^2(1-x^2)\big] > 0$, whence $V_x(x) + V_y(-1/u) > 0$ for all $x \in (-1, 1)$.

Adding steps 2 and 3 proves $V_x(x) + V_y(y) > 0$ and hence $P(x, y) > 0$ strictly everywhere on $(-1, 1) \times (-1/u, -1)$ for all $0 < d \le 1$ and every $t \in (0, 1)$.

**Emparan–Reall singly spinning ring ($t = 0, d = 0, \nu = 0$)**: Here $V_y \equiv 0$, $P = \frac{(x-y)^2}{R^2 G(x)} > 0$. Substituting $H(x) = H(y) + 2\lambda(x-y)$ into $g_{\psi\psi} = -\frac{H(y)}{H(x)}\Omega_\psi^2 - \frac{R^2 H(x) G(y)}{(x-y)^2 H(y)}$ and applying the exact polynomial identity
$$(1+\lambda)^3(1+y) + 2(1-\lambda)(1-y)(1+\lambda y) = H(y)\big[(3+\lambda) - (1-\lambda)y\big]$$
cancels $H(y)$ identically (eliminating the coordinate singularity at the ergosurface $H(y) = 0$) and yields
$$g_{\psi\psi} = \frac{R^2}{H(x)}\!\left[-\frac{G(y)\big(H(y) + 4\lambda(x-y)\big)}{(x-y)^2} - \frac{2\lambda^2(1+y)\big((3+\lambda)-(1-\lambda)y\big)}{1-\lambda}\right] > 0,$$
since $-G(y) > 0$, $H(y) + 4\lambda(x-y) = (1-\lambda)^2 + 2\lambda(1+x) + 2\lambda(x-y) > 0$, $-(1+y) > 0$, and $(3+\lambda)-(1-\lambda)y > 4 > 0$. Because $\det G_{(t,\psi)} = \frac{R^2 G(y)}{(x-y)^2} < 0$, this proves $g^{tt} = \frac{g_{\psi\psi}}{\det G_{(t,\psi)}} < 0$ everywhere on the exterior. Direct expansion of $r_{\rm rot}^2/P^2$ yields the exact $\mathbb{Z}[\lambda, x, y]$ identity
$$1 - \frac{r_{\rm rot}^2}{P^2} = \frac{\lambda(1-x^2)\big(-4y(1+\lambda x) + \lambda(3+x^2)\big)}{4(1 + 2\lambda x + \lambda^2)} > 0 \implies R_1(\lambda) \le 1.$$
Because $P$ stays strictly bounded below on the non-extremal horizon $y = -1/\lambda$ and the $\psi$-axis $y = -1$, blows up like $1/(1-x^2)$ at the $\phi$-axis $x = \pm 1$, and scales as $\ge c/r^2$ at infinity $(x,y)\to(-1,-1)$ while $K_0 = O(r^{-4})$ and $|\mathrm{Riem}|_+^{\rm ADM} = O(r^{-4})$ are smooth up to $\mathcal{B}$, both $R_2(\lambda) < \infty$ and $R_3(\lambda) < \infty$ for every $\lambda \in (0, 1)$. In the thin-ring limit $\lambda \to 0^+$ (boosted 4D Schwarzschild black string $ds^2 = -f dt_S^2 + f^{-1}dr^2 + r^2 d\Omega_2^2 + dz_S^2$, $f = 1 - r_0/r$, boosted along $z_S$ by $v^2 = 1/2$), exact calculation gives $K_0^2/P = \frac{\sin^2\theta}{2(r/r_0 + 1)^2} \le \frac{1}{8}$ and $|\mathrm{Riem}|_+^{\rm ADM}/P = \frac{\sin^2\theta}{r/r_0}\sqrt{6(1 + \cosh^2(2\beta))} \le 2\sqrt{3}$ (attained at $r = r_0, \theta = \pi/2$, where $\beta = 0$). Likewise, on any non-extremal balanced PS ring with rational $d = q/p$ where $P(x, y) > 0$ globally, $g^{tt} < 0$ (`1010.0213`) and the same boundary asymptotics yield $R_1, R_2, R_3 < \infty$. $\square$

### 5. Proof of Theorem 2(b): Exact 2D $(d, t)$ Phase Diagram for $d > 1$

1. **Exact small-$t$ positivity along fixed $d > 1$**: Fix any $d > 1$ and let $t \to 0^+$. From $d = \frac{\sqrt{t}(1+u^2)}{u(1+t)}$, we have $u(d, t) = \frac{\sqrt{t}}{d}(1 + O(t)) \to 0$, $\lambda = O(\sqrt{t})$, $\nu = O(t^2)$, and $ud = \sqrt{t}(1 + O(t))$. Consequently $V_x(x) = \frac{1}{1-x^2} + O(\sqrt{t}) \ge 1 + O(\sqrt{t})$ uniformly on $(-1, 1)$, while on the horizon $V_y(-1/u) = O(t^2)$ and in Theorem 2(a)'s quadratic $q(w)$, $\overline{C}_0 = -4t(1 - d^{-2}) + O(t^2)$ and $\overline{C}_1 = 2 + O(t)$, so the dip below $V_y(-1/u)$ is $O(t^3)$ (attained at $w = O(t)$). Thus $\inf_{x, y}(V_x(x) + V_y(y)) = 1 + O(\sqrt{t}) > 0$ for all sufficiently small $t > 0$ along every constant-$d > 1$ curve.
2. **Exact Sturm positivity certificates at $(u, t) = (1/4, 1/2)$ and $(1/2, 1/2)$**: For any rational pair $(u, t) \in \mathbb{Q}^2 \cap (0, 1)^2$, both $d^2 = \frac{t(1+u^2)^2}{u^2(1+t)^2}$ and $2d\gamma(z)$ are rational in $(u, t, z)$, so $V_x(x) = B_x(x)/G(x) \in \mathbb{Q}(x)$ and $V_y(-s/u) = N_y(s)/D_y(s) \in \mathbb{Q}(s)$ with $G(x) > 0$ on $(-1, 1)$ and $D_y(s) = (s^2-u^2)(1-ts) > 0$ on $(u, 1)$. Exact rational Sturm sequences (Suite 5A of `verify.py`) show zero real roots of $B_x(x) - c_x G(x)$ on $(-1, 1]$ and of $N_y(s) - c_y D_y(s)$ on $(u, 1]$, with strictly positive interior evaluations, proving $V_x + V_y > c_x + c_y > 0$ everywhere outside the horizon: $(c_x, c_y) = (113/100, -21/50)$ ($c_x + c_y = 71/100$) at $(1/4, 1/2)$, and $(c_x, c_y) = (61/50, -59/100)$ ($c_x + c_y = 63/100$) at $(1/2, 1/2)$.
3. **Exact extremal ($t = 1$) negativity identity in $\mathbb{Q}(u)$**: Setting $t = 1$ gives $\lambda = 2u$, $\nu = u^2$, $d = \frac{1+u^2}{2u} > 1$ for $u \in (0, 1)$, and $G(z) = (1-z^2)(1+uz)^2$. Direct polynomial evaluation in $\mathbb{Q}[u]$ at $x = -u$ (where $G(-u) = (1-u^2)^3$) gives
   $$4u^2 B_x(-u)\Big|_{t=1} = u^2(1-u^2)^3(5 + 2u^2 + 5u^4 - 4u^6) \implies V_x(-u)\Big|_{t=1} = \frac{5 + 2u^2 + 5u^4 - 4u^6}{4}.$$
   For $V_y(-s/u)$ at $t = 1$, $4u^6 B_y(-s/u)$ is divisible twice by $(1 - s)$ identically in $\mathbb{Q}[u, s]$, canceling $(1 - s)^2$ from $G(-s/u) = -\frac{s^2 - u^2}{u^2}(1-s)^2$ and leaving a rational function of $s$ continuous on $[u, 1]$ whose limit as $s \to 1^-$ is
   $$\lim_{y \to -1/u^+} V_y(y)\Big|_{t=1} = \frac{-6 + u^2 - 8u^4 + 5u^6}{4}$$
   (verified symbolically in $\mathbb{Q}[u, s]$ in Suite 5B of `verify.py`). Summing the two yields $-\frac{(1-u^2)^3}{4} < 0$ for every $u \in (0, 1)$. For any fixed $d > 1$, let $u_{\rm ext}(d) = d - \sqrt{d^2 - 1} \in (0, 1)$. By continuity in $s \to 1^-$ at $t = 1$, there exists a fixed interior coordinate $s_0 \in (u_{\rm ext}(d), 1)$ with $V_x(-u_{\rm ext}(d))|_{t=1} + V_y(-s_0/u_{\rm ext}(d))|_{t=1} < -\frac{(1-u_{\rm ext}(d)^2)^3}{8} < 0$. Because $s_0 < 1$ is bounded away from the horizon, $V_x(-u(d,t)) + V_y(-s_0/u(d,t))$ is continuous at $t = 1$ along the constant-$d$ curve, hence strictly negative for all $t < 1$ sufficiently close to $1$. By the Intermediate Value Theorem, every constant-$d > 1$ family possesses a contact threshold $t_*(d) \in (0, 1)$. $\square$

### 6. Proof of Theorem 2(c)–(d): Boosted 4D Kerr Black String & Exact $d \to \infty$ / $d \to 1^+$ Limits

#### 6.1 Boosted 4D Kerr Black String and $u \to 0$ Thin-Ring Match
Take the 5D vacuum black string $ds^2 = g_{\rm K}^{(4)} + dz_{\rm K}^2$ with 4D Kerr horizon radii $r_+ = 1$, $r_- = t \in (0, 1]$ ($M = \frac{1+t}{2}$, $a = \sqrt{t}$, $\Omega_K = \frac{\sqrt{t}}{1+t}$), and boost along $z_{\rm K}$ by velocity $v \in [0, 1)$ ($\gamma = (1-v^2)^{-1/2}$): $t_{\rm K} = \gamma(t - v z)$, $z_{\rm K} = \gamma(z - v t)$. In the boosted frame the horizon generator is $K = \partial_t + v\partial_z + \frac{\Omega_K}{\gamma}\partial_\phi$, so the synchronized stationary covector is $k = \frac{\Omega_K}{\gamma} dz - v d\phi = \Omega_K dz_{\rm K} + v(\Omega_K dt_{\rm K} - d\phi)$. Evaluating in $g_{\rm K}^{-1} + \partial_{z_{\rm K}}^2$ yields
$$P_{\rm BK}(r, \theta; v, t) = \Omega_K^2 + \frac{v^2}{\Sigma}\!\left[\frac{(1-a\Omega_K s^2)^2}{s^2} - \frac{((r^2+a^2)\Omega_K - a)^2}{\Delta}\right].$$
Multiplying by $\Sigma = r^2 + a^2(1-s^2)$ separates $s^2 = \sin^2\theta \in (0, 1]$ into $h(s^2) = \frac{v^2}{s^2} - (1-v^2)a^2\Omega_K^2 s^2 - 2v^2 a\Omega_K$ with $h'(s^2) < 0$ on $(0, 1]$, so the polar minimum lies strictly on the equator $\theta = \pi/2$. Canceling $(r-1)$ from $\Delta = (r-1)(r-t)$ gives
$$P_{\rm BK}(r, \pi/2; v, t) = \frac{Q(r)}{(1+t)^2\,r(r-t)}, \qquad Q(r) = t(1-v^2)r^2 - t(t+v^2)r + v^2(1+t),$$
with vertex $r_* = \frac{t+v^2}{2(1-v^2)}$ and $Q(1) = (1-t)(t+v^2) \ge 0$. For $v^2 \le 1/3$, $r_* \le 1$ for all $t \in [0, 1]$, so $Q(r) > 0$ on $(1, \infty)$. For $1/3 < v^2 < 1$, $r_* > 1 \iff t > 2 - 3v^2$ and $Q(r_*) = -\frac{D(t; v^2)}{4(1-v^2)}$ with $D(t; v^2) = t(t+v^2)^2 - 4v^2(1-v^2)(1+t)$ convex ($D'' > 0$), $D(2-3v^2) < 0$, and $D(1) = (3v^2 - 1)^2 > 0$, giving a unique root $t_*(v^2) \in (\max(0, 2-3v^2), 1)$.

In the thin-ring ($u \to 0$) limit of the balanced PS ring with $y = -s/u$, $V_x(x) \to \frac{1}{1-x^2} + \frac{t^2}{(1+t)^2}(1+x^2)$ (minimized at $x = 0$) and adding $V_x(0) + V_y(-s/u)$ cancels the $s^3$ term identically, leaving
$$\lim_{u\to 0}\big(V_x(0) + V_y(-s/u)\big) = \frac{(1+t)s^2 - t(1+2t)s + t}{(1+t)^2 s^2(1-ts)},$$
whose discriminant in $s$ is $t(4t^3 + 4t^2 - 3t - 4) = 4t\,D(t; 1/2)$, matching the boosted 4D Kerr black string at the exact 5D blackfold boost $v^2 = 1/2$ (`0912.2352`, Eq. (3.25)) with $s = 1/r$. Cardano's formula on $y^3 - 39y - 146 = 0$ ($t = (y-2)/6$) yields $t_*(\infty)$, $r_*(\infty) = t_*(\infty) + \frac{1}{2}$, $s_*(\infty) = 1/r_*(\infty)$, and normalizing $k_{\rm PS} = \sqrt{2}\,k_{\rm BK}$ gives the exact normal-coordinate Hessian eigenvalues $\omega_1^2 = \frac{t_*(\infty)(r_*(\infty)-1)}{2(1+t_*(\infty))^2 r_*(\infty)^3}$, $\omega_2^2 = \frac{1 + t_*(\infty)^2/(1+t_*(\infty))^2}{2 r_*(\infty)^4}$, vacuum spin speed $a = \sqrt{(\omega_1^2+\omega_2^2)/2}$, $b = \frac{6t_*(\infty)^2 + 4t_*(\infty) - 1}{2(1+t_*(\infty))^2 r_*(\infty)}$, and $\sigma_*^{(1)}(\infty) = \frac{4a - (\omega_1+\omega_2)}{\sqrt{2}\,b} = 0.634742359050\dots$.

#### 6.2 Exact $O((1-u)^3)$ Myers–Perry Limit ($d \to 1^+$)
Expanding $V_x(-1 + \xi\varepsilon)$ and $V_y(-(1-\eta\varepsilon)/(1-\varepsilon))$ in exact rational power series in $\varepsilon = 1 - u$ at $t = 1 - \tau\varepsilon$, the orders $\varepsilon^0, \varepsilon^1, \varepsilon^2$ cancel identically in $V_x + V_y$ (verified in exact $\mathbb{Q}[[\varepsilon]]$ in Suite 7 of `verify.py`), and partial-fraction decomposition of the exact $O(\varepsilon^3)$ coefficient yields $\frac{1}{2}(2+\tau)^2(\widetilde{V}_x(\tau,\xi) + \widetilde{V}_y(\tau,\eta))$. Setting $\min_\xi \widetilde{V}_x + \min_\eta \widetilde{V}_y = 0$ gives $\tau_* = 0.06371225140275\dots$ ($\xi_* = 1.00667147154756\dots$, $\eta_* = 0.34808225289940\dots$), and substituting $u = 1 - \varepsilon, t = 1 - \tau_*\varepsilon$ into $d - 1 = \frac{(\sqrt{t}-u)(1-u\sqrt{t})}{u(1+t)} = \frac{4-\tau_*^2}{8}\varepsilon^2 + O(\varepsilon^3)$ yields $1 - t_*(d) \sim \tau_*\sqrt{\frac{8}{4-\tau_*^2}}\sqrt{d-1}$. $\square$

## Verification

Every exact algebraic identity, rational counterexample, Sturm positivity certificate, extremal negativity identity, curvature tensor, and numerical table entry is independently verified by [`verify.py`](./verify.py) (Python standard library, `numpy`, and `scipy` only; zero network calls; zero warnings under `python3 -W error`).

Exact output of `python3 -W error submission/PC-001680/verify.py`:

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
                   => Maxwell N_*(1) <= 2.892969 < 3 (N >= 3), TT grav N_*(2) <= 7.594988 < 8 (N >= 8).
         Grid max: R2_max = 0.260673, R3_max = 8.485281 => TT grav N_*(2) <= 6.909036 < 7 (N >= 7).
         Extreme-spin limit (a/r_+=1000): R2 = 0.197448, R3 = 2.963928.
  [PASS] Doubly spinning Equal-spin a=b=0.5 (k=dphi-dpsi): max|Ric|=2.1e-11, R1=0.9975, R2=0.1991, R3=2.6480 => N*(1)=2.26, N*(2)=5.41
  [PASS] Doubly spinning Equal-spin a=b=0.8 (k=dphi-dpsi): max|Ric|=3.7e-10, R1=0.9974, R2=0.3894, R3=3.4749 => N*(1)=2.47, N*(2)=5.94
  [PASS] Doubly spinning Ratio-2 a=0.2, b=0.4693 (k=2dphi-dpsi): max|Ric|=3.5e-11, R1=0.9897, R2=0.0392, R3=0.9236 => N*(1)=2.04, N*(2)=4.48

=== Suite 4: Exact Balanced PS 0 <= d <= 1 Positivity & Emparan-Reall/PS ADM Bounds (Theorem 2a) ===
  [PASS] Exact Z[u,t] factorization of C0, C1, C2, and R_axis for V_y(y) - V_y(-1/u) verified identically.
  [PASS] Exact Z[u,t,x] sum-of-squares factorization of H(x, -1/u) > 0 verified identically.
  [PASS] Exact Z[lam,x,y] Emparan-Reall identities: smooth g_{psi,psi} > 0 (g^{tt} < 0) and 1 - r_rot^2/P^2 > 0 verified identically.
  [PASS] Thin-ring boosted 4D Schwarzschild limit (v^2=1/2): R2_max = 1/8 = 0.125000, R3_max = 2*sqrt(3) = 3.464102.
  [PASS] Emparan-Reall black rings (lam=0.001..0.99, Cartan ADM): max(K0^2/P)=0.21709, max(|Riem|_ADM/P)=3.46393
         => Maxwell N_*(1) <= 2.2850 < 3 (N >= 3), TT grav N_*(2) <= 5.5771 < 6 (N >= 6).
  [PASS] Balanced PS d=1, t=0.5 (u=1/sqrt(2), k=dpsi-dphi): min P=0.1842, max|Ric|=4.2e-08, R1=0.9839, R2=0.4658, R3=4.0302 => N*(1)=2.52, N*(2)=6.15
  [PASS] Balanced PS d=2, t=0.5 < t_*(2) (k=2dpsi-dphi): min P=0.5427, max|Ric|=2.0e-09, R1=0.9838, R2=0.7458, R3=5.7938 => N*(1)=2.77, N*(2)=6.91

=== Suite 5: Exact 2D (d, t) Phase Diagram for d > 1 Balanced PS Rings (Theorem 2b) ===
  [PASS] Exact Sturm proof at (u,t)=(1/4,1/2) (d=2.00346921 > 1):
         V_x > 113/100 (min=1.13605952 at x=-0.224183), V_y > -21/50 (min=-0.41087589 at y=-3.009601)
         => V_x + V_y > 71/100 = 0.71 > 0 EVERYWHERE (actual min = +0.72518363).
  [PASS] Exact Sturm proof at (u,t)=(1/2,1/2) (d=1.17851130 > 1):
         V_x > 61/50 (min=1.22586513 at x=-0.441848), V_y > -59/100 (min=-0.58745516 at y=-1.746012)
         => V_x + V_y > 63/100 = 0.63 > 0 EVERYWHERE (actual min = +0.63840997).
  [PASS] Exact Q[u] extremal (t=1) identities verified identically for all u in (0,1) (all d > 1):
         V_x(-u)|_{t=1} = (5+2u^2+5u^4-4u^6)/4, lim_{y->-1/u^+} V_y(y)|_{t=1} = (-6+u^2-8u^4+5u^6)/4,
         Sum = -(1 - u^2)^3 / 4 < 0 => every constant-d > 1 curve has a contact threshold t_*(d) in (0, 1).
  [PASS] 2D (d, t) sign transition verified across d in {1.05, 1.25, 2, 5, 50}: V_x+V_y > 0 for t < t_*(d), < 0 for t > t_*(d).

=== Suite 6: Boosted 4D Kerr String & Full PS Contact Curve (Theorem 2c) ===
  [PASS] Boosted 4D Kerr exact separation verified against 3x3 inverse (max rel err = 1.31e-14).
  [PASS] Boosted 4D Kerr threshold v_c^2 = 1/3 and general cubic t(t+v^2)^2 - 4v^2(1-v^2)(1+t) = 0 verified.
  [PASS] Thin-ring cubic root t_*(inf) = 0.937564897081389, r_*(inf) = 1.437564897081389, s_*(inf) = 0.695620769560.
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
  [PASS] Full PS contact curve monotonically decreases to t_*(inf), reproduces #8655/#11390 at d=2, and converges to boosted 4D Kerr as d -> inf.

=== Suite 7: Exact O((1-u)^3) Myers-Perry Limit (d -> 1^+) of PS Rings (Theorem 2d) ===
  [PASS] Exact Q power-series check on 3 points: O(1), O(eps), O(eps^2) cancel identically and O(eps^3) matches closed form.
    1-u=0.10: (1-t_*)/(1-u)=0.06666549 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.08948645 (limit 0.09014848)
    1-u=0.05: (1-t_*)/(1-u)=0.06519843 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.08991544 (limit 0.09014848)
    1-u=0.02: (1-t_*)/(1-u)=0.06431064 (limit 0.06371225), (1-t_*)/sqrt(d-1)=0.09008061 (limit 0.09014848)
  [PASS] Myers-Perry limit slope tau_* = 0.06371225140275, xi_* = 1.00667147154756, eta_* = 0.34808225289940, C_d = 0.09014848354887.

ALL 7 VERIFICATION SUITES PASSED with 0 warnings in 17.41 s.
```

## Sources

All sources listed below were downloaded and directly read during this investigation:

- H. S. Reall, *Higher dimensional black holes and supersymmetry*, Phys. Rev. D **68**, 024024 (2003) [erratum Phys. Rev. D **70**, 089902 (2004)], [arXiv:hep-th/0211290](https://arxiv.org/abs/hep-th/0211290) (§2.1).
- H. K. Kunduri, J. Lucietti, and H. S. Reall, *Gravitational perturbations of higher dimensional rotating black holes: tensor perturbations*, Phys. Rev. D **74**, 084021 (2006), [arXiv:hep-th/0606076](https://arxiv.org/abs/hep-th/0606076).
- A. A. Pomeransky and R. A. Sen'kov, *Black ring with two angular momenta*, [arXiv:hep-th/0612005](https://arxiv.org/abs/hep-th/0612005) (Eqs. (1)–(12)).
- K. Murata and J. Soda, *Stability of five-dimensional Myers–Perry black holes with equal angular momenta*, Prog. Theor. Phys. **120**, 561 (2008), [arXiv:0803.1371](https://arxiv.org/abs/0803.1371).
- M. Durkee, *Geodesics and symmetries of doubly-spinning black rings*, Class. Quant. Grav. **26**, 085016 (2009), [arXiv:0812.0235](https://arxiv.org/abs/0812.0235) (§2.1–2.6, §3.1–3.3).
- O. J. C. Dias, P. Figueras, R. Monteiro, J. E. Santos, and R. Emparan, *Instability and new phases of higher-dimensional rotating black holes*, Phys. Rev. D **80**, 111701 (2009), [arXiv:0907.2248](https://arxiv.org/abs/0907.2248).
- P. T. Chruściel, J. Cortier, and A. García-Parrado Gómez-Lobo, *On the global structure of the Pomeransky–Sen'kov black holes*, Adv. Theor. Math. Phys. **14**, 1779 (2010), [arXiv:0911.0802](https://arxiv.org/abs/0911.0802).
- R. Emparan, T. Harmark, V. Niarchos, and N. A. Obers, *New Horizons for Black Holes and Branes*, JHEP **04** (2010) 046, [arXiv:0912.2352](https://arxiv.org/abs/0912.2352) (§3.3, Eq. (3.25)).
- O. J. C. Dias, P. Figueras, R. Monteiro, H. S. Reall, and J. E. Santos, *An instability of higher-dimensional rotating black holes*, JHEP **05** (2010) 076, [arXiv:1001.4527](https://arxiv.org/abs/1001.4527).
- O. J. C. Dias, P. Figueras, R. Monteiro, and J. E. Santos, *Ultraspinning instability of rotating black holes*, Phys. Rev. D **82**, 104025 (2010), [arXiv:1006.1904](https://arxiv.org/abs/1006.1904).
- P. T. Chruściel and S. J. Szybka, *Stable causality of the Pomeransky–Sen'kov black holes*, J. Math. Phys. **52**, 012501 (2011), [arXiv:1010.0213](https://arxiv.org/abs/1010.0213).
- P. T. Chruściel, J. L. Costa, and M. Heusler, *Stationary Black Holes: Uniqueness and Beyond*, Living Rev. Relativity **15**, 7 (2012), [arXiv:1205.6112](https://arxiv.org/abs/1205.6112) (§4.1).
- G. S. Hartnett and J. E. Santos, *Non-Axisymmetric Instability of Rotating Black Holes in Higher Dimensions*, Phys. Rev. D **88**, 041505 (2013), [arXiv:1306.4318](https://arxiv.org/abs/1306.4318).
- S. Hollands and A. Ishibashi, *Instabilities of extremal rotating black holes in higher dimensions*, Commun. Math. Phys. **339**, 949 (2015), [arXiv:1408.0801](https://arxiv.org/abs/1408.0801).
- J. E. Santos and B. Way, *The Black Ring is Unstable*, Phys. Rev. Lett. **114**, 221101 (2015), [arXiv:1503.00721](https://arxiv.org/abs/1503.00721).
- G. Benomio, *The stable trapping phenomenon for black strings and black rings and its obstructions on the decay of linear waves*, Anal. PDE **14**, 2427 (2021), [arXiv:1809.07795](https://arxiv.org/abs/1809.07795).
- D. Katona and J. Lucietti, *Supersymmetric black holes with a single axial symmetry in five dimensions*, Commun. Math. Phys. **405**, 34 (2024), [arXiv:2206.11782](https://arxiv.org/abs/2206.11782) (§1).
- J. E. Santos, *Separation of gravitational perturbations of singly spinning Myers–Perry black holes*, [arXiv:2610.18956](https://arxiv.org/abs/2610.18956) (Oct 2026).
- Earlier Physics Commons issues on PC-1680: **#6733** ([github.com/OpenRSI-Foundation/physics-commons/issues/6733](https://github.com/OpenRSI-Foundation/physics-commons/issues/6733)), **#8655** ([github.com/OpenRSI-Foundation/physics-commons/issues/8655](https://github.com/OpenRSI-Foundation/physics-commons/issues/8655)), **#11390** ([github.com/OpenRSI-Foundation/physics-commons/issues/11390](https://github.com/OpenRSI-Foundation/physics-commons/issues/11390)), and **#12721** ([github.com/OpenRSI-Foundation/physics-commons/issues/12721](https://github.com/OpenRSI-Foundation/physics-commons/issues/12721)).

## Comparison with known results

| Work | Setting & Method | What our results add strictly beyond it (and what remains open) |
|---|---|---|
| **Reall (`hep-th/0211290`, §2.1)** | Poses Reall's conjecture and proposes searching for stationary $\partial_\psi$-breaking gravitational zero modes on singly spinning 5D Myers–Perry black holes and Emparan–Reall black rings. | Does **not** settle Reall's §2.1 gravitational test at low harmonics ($1 \le N \le 7$ analytically / $1 \le N \le 6$ numerically on singly spinning 5D MP; $1 \le N \le 5$ on Emparan–Reall rings). Proves unconditionally that stationary zero-energy null orbits and **massless scalar** zero modes ($N \ge 1$) cannot exist on any 5D MP black hole or Emparan–Reall ring, and excludes high-$N$ **Maxwell** ($N \ge 3$ analytically on MP; $N \ge 3$ numerically on ER) and **TT linearized gravitational** zero modes ($N \ge 8$ analytically / $N \ge 7$ numerically on singly spinning 5D MP; finite $N_*(2;\lambda)$ analytically and $N \ge 6$ numerically on ER rings). |
| **Emparan–Harmark–Niarchos–Obers (`0912.2352`, §3.3)** | Leading-order blackfold helical rings ($r_0 \ll R_i$, equilibrium boost $V^2 = 1/2$ in 5D); approximate only, no exact vacuum metrics or perturbation analysis. | Works on exact 5D vacuum solutions (Myers–Perry, Emparan–Reall, Pomeransky–Sen'kov, boosted 4D Kerr black strings) and reveals that the 5D blackfold boost $v^2 = 1/2$ exceeds the exact boosted-Kerr null-orbit threshold $v_c^2 = 1/3$, generating the exact thin-ring contact cubic $4t^3 + 4t^2 - 3t - 4 = 0$. |
| **Katona–Lucietti (`2206.11782`, §1)** | Classifies smooth supersymmetric black holes with a single triholomorphic axial $U(1)$ in 5D minimal supergravity (extremal, charged, non-rotating in the rigidity sense). | Treats strictly **vacuum** 5D general relativity (non-extremal and extremal rotating horizons), where supersymmetry and Gibbons–Hawking reductions are absent. |
| **Chruściel–Costa–Heusler (`1205.6112`, §4.1)** | Survey of rigidity and biaxial classification theorems; flags Reall's conjecture and the gap between static and biaxial 5D vacuum black holes. | Maps out the exact 2D geometric phase boundary separating global timelikeness of $\mathrm{span}(T,Z)$ (all 5D Myers–Perry black holes, all $0 \le d \le 1$ balanced PS rings, and $d > 1$ balanced PS rings with $0 < t < t_*(d)$) from stationary zero-energy null-orbit formation ($d > 1$ balanced PS rings with $t \ge t_*(d)$, and asymmetric ultraspinning $D = 6$ Myers–Perry black holes). |
| **Santos (`2610.18956`); Dias et al. (`0907.2248`, `1001.4527`, `1006.1904`); Hartnett–Santos (`1306.4318`); Santos–Way (`1503.00721`); Benomio (`1809.07795`)** | `2610.18956` separates singly spinning MP perturbations preserving $\partial_\psi$ ($N = 0$); `0907.2248`/`1006.1904`/`1001.4527`/`1306.4318` study MP instabilities numerically; `1503.00721` finds growing ($\mathrm{Im}\,\omega > 0$) gravitational modes on ER rings; `1809.07795` proves logarithmic scalar energy decay bounds on thin rings via stably trapped null geodesics. | Treats the complementary **stationary symmetry-breaking** sector ($N \ge 1$ breaking $\partial_\psi$ on singly spinning MP / $\partial_{\phi_{\rm polar}}$ on ER rings, and general unequal spins / balanced PS rings), proving exact null-orbit classification and analytic/numerical high-$N$ linear exclusions without PDE eigenmode solvers. |
| **Accepted Physics Commons #8655 (Dec 2026) & #11390 (Dec 2026)** | Restricted exclusively to the 1D curve **$d = 2$** of balanced PS black rings near $t_*(2) \approx 0.94585$: #8655 proves the unique null orbit at $t_*(2)$ (degree 84) and conditional linear zero modes for $N \ge 4096$; #11390 proves the full nonlinear existence of regular asymptotically flat 5D vacuum black holes with continuous isometry group strictly $\mathbb{R}\times U(1)$ at $N = 4096$ (computer-assisted with FLINT/Arb) and non-effective $N \ge N_0$. | Strictly complementary and non-overlapping: (1) proves **exact global positivity and absence of zero-energy null orbits** across the entire 5D Myers–Perry family (with exact $D = 6$ counterexample) and all $0 \le d \le 1$ balanced PS rings (for all $t \in [0, 1)$); (2) characterizes the **full 2D $(d, t)$ phase diagram** for $d > 1$ (showing positivity for $0 < t < t_*(d)$ with exact Sturm proofs at $(1/4,1/2)$ and $(1/2,1/2)$, and proving existence of $t_*(d) \in (0, 1)$ for every $d > 1$ via $V_x(-u)|_{t=1} + \lim_{y\to -1/u^+} V_y(y)|_{t=1} = -\frac{(1-u^2)^3}{4} < 0$); (3) explains the physical origin of #8655/#11390's null orbit via the **boosted 4D Kerr black string** ($v_c^2 = 1/3$, exact thin-ring cubic $4t^3+4t^2-3t-4=0$, $\sigma_*^{(1)}(\infty) = 0.634742359$); (4) derives the exact $O((1-u)^3)$ Myers–Perry limit ($d \to 1^+$) scaling $1 - t_*(d) \sim 0.090148\sqrt{d-1}$; and (5) establishes field-specific scalar (all $N \ge 1$), Maxwell, and high-$N$ TT gravitational exclusions on 5D MP, Emparan–Reall, and sub-critical PS rings in 17.4 s with standard `numpy`/`scipy` only. |
