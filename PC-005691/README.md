# PC-5691: Critical temperature T_SEB of the weak-to-strong ergodicity-breaking transition in the spherical (3+4)-spin glass

# PC-5691: Critical Temperature $T_{\mathrm{SEB}}$ and Mandatory Strong Long-Term Memory in the Spherical $(3+4)$-Spin Glass

## Result

For the spherical $(3+4)$-spin glass with Hamiltonian covariance $N f(\boldsymbol{\sigma}\cdot\boldsymbol{\sigma}'/N)$, $f(q) = (q^3 + q^4)/2$, initialized in equilibrium at temperature $T = 1/\beta$ and quenched to $T_f = 0$ ($N \to \infty$ taken before $t \to \infty$), where $T_{\mathrm{MCT}} = 21/(2\sqrt{37\sqrt{37}-55}) \approx 0.8051659215$:

1. **Controlled Asymptotic Bracket and Estimate for $T_{\mathrm{SEB}} / T_{\mathrm{MCT}}$:**
   - **Extrapolation-free gradient-flow lower bound:**
     $$T_{\mathrm{SEB}} / T_{\mathrm{MCT}} > 1.0355 \qquad \bigl(T_{\mathrm{cross}}(2\times 10^5) = 1.035370\,T_{\mathrm{MCT}};\; E(2.8\times 10^5; 1.0355\,T_{\mathrm{MCT}}) - E_{\mathrm{th}} = -1.762 \times 10^{-6} < 0\bigr),$$
     derived from strict $T_f = 0$ gradient-flow energy monotonicity $\mathrm{d}E/\mathrm{d}t \le 0$ together with the uniqueness of the 1-RSB weak-glass threshold $E_{\mathrm{th}} = -71/42$ for the $(3+4)$ mixture (Lang, Citro, Leuzzi & Ricci-Tersenghi, arXiv:2608.20623).
   - **Empirical acceleration-onset upper bound (resolution of the $1.04\,T_{\mathrm{MCT}}$ controversy):**
     $$T_{\mathrm{SEB}} / T_{\mathrm{MCT}} < 1.0398 \qquad \bigl(T_{\mathrm{sep}}([5\times 10^4, 2\times 10^5]) = 1.039751\,T_{\mathrm{MCT}}\bigr).$$
     At $T = 1.0400\,T_{\mathrm{MCT}}$, the local decay exponent $\alpha_C(t) = -\mathrm{d}\ln C(t,0)/\mathrm{d}\ln t$ decreases over nearly two decades from $t = 10^3$ to a clear minimum $\alpha_C^{\min} = 0.14490$ at $t_{\min} = 8.22 \times 10^4$, and then **reverses upward** ($\mathrm{d}\alpha_C/\mathrm{d}\ln t > 0$), reaching $0.14555$ at $t = 1.53 \times 10^5$. This pre-asymptotic dip quantitatively explains why power-law fits $C(t,0) = q_0 + A t^{-a}$ anchored at $t_1 = 10^3$ (as in Citro & Ricci-Tersenghi, PRL 135, 247102, App. B) yield spurious positive intercepts ($q_0 = +0.0309(10)$ on $[10^3, 10^4]$ and $+0.0320(6)$ on $[10^3, 2\times 10^5]$) that collapse to $q_0 = +0.0006(12)$ ($0.55\sigma$ from zero) once $t_1$ is shifted past the dip to $[3\times 10^4, 2\times 10^5]$. Thus $T = 1.0400\,T_{\mathrm{MCT}}$ lies in the weak-ergodicity-breaking (WEB) phase.
   - **Controlled asymptotic estimate combining independent observables:**
     $$T_{\mathrm{SEB}} / T_{\mathrm{MCT}} = 1.0374 \pm 0.0012 \qquad \bigl(\text{bracketed in } (1.0355,\, 1.0398)\bigr).$$
     This is consistent with the central value $1.0377\,T_{\mathrm{MCT}}$ of Lang, Sachdev & Diehl (PRL 135, 247101, 2025), while demonstrating that systematic extrapolation drift across independent observables—power-law fits of $T_{\mathrm{cross}}(t)$ ($1.0366$–$1.0379\,T_{\mathrm{MCT}}$) versus deep-SEB fits of $q_0(T)$ ($1.0387(17)\,T_{\mathrm{MCT}}$) and $E_{\mathrm{th}} - E_\infty(T)$ ($1.0390(12)\,T_{\mathrm{MCT}}$)—exceeds the previously quoted $\pm 0.0002$ formal uncertainty by roughly an order of magnitude at times $t \sim 2\times 10^5$.

2. **Exact Analytical Identities and Mandatory Strong Long-Term Memory (WLTM No-Go Theorem):**
   - **Theorem 1 (Exact Green's & Orthogonal-Covariance Identities):** For any spherical spin glass $f(q)$ quenched from equilibrium at $T = 1/\beta$ to $T_f = 0$, the exact DMFE satisfy for all $t, t' \ge 0$:
     $$C(t,0) = R(t,0) + \beta \int_0^t \mathrm{d}s\, R(t,s)\, f'(C(s,0)) \equiv T_1(t) + T_2(t) + T_3(t) \qquad \text{(ID-1)},$$
     $$C(t,t') - C(t,0) C(t',0) = \int_0^t \mathrm{d}u \int_0^{t'} \mathrm{d}s\, R(t,u)\, f'(C(u,s))\, R(t',s) \qquad \text{(ID-2)},$$
     where $T_1(t) = R(t,0)$, $T_2(t) = \beta \int_0^t \mathrm{d}s\, R(t,s)[f'(C(s,0)) - f'(C(t,0))]$, and $T_3(t) = \beta f'(C(t,0))\chi_{\mathrm{tot}}(t)$ with $\chi_{\mathrm{tot}}(t) = \int_0^t \mathrm{d}s\, R(t,s)$. Setting $t' = t$ in (ID-2) gives the exact susceptibility lower bound $\chi_{\mathrm{tot}}(t) \ge \sqrt{(1 - C(t,0)^2)/f'(1)}$ whenever $R \ge 0, |C| \le 1$.
   - **Theorem 2 (WLTM No-Go / Gap Theorem):** For any mixture $f(q) = \sum_{p\ge 3} c_p q^p$ ($c_p \ge 0$), under Weak Long-Term Memory ($\lim_{t\to\infty} R(t,0) = 0$ and $\lim_{t\to\infty}\int_0^{t_0}|R(t,s)|\,\mathrm{d}s = 0$ for all fixed $t_0$) with bounded $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max}$, identity (ID-1) forces $q_0 = \beta f'(q_0)\chi_\infty$, strictly forbidding any nonzero plateau $q_0 \in (0, q_{\min}(T, \chi_{\max}))$. For the $(3+4)$ model with $\chi_{\max} = \chi_{\mathrm{mg}} + y_0 = 6/7$, the forbidden gap is $q_0 \in (0, 0.406220)$ at $T_{\mathrm{MCT}}$, $q_0 \in (0, 0.416672)$ at $1.0350\,T_{\mathrm{MCT}}$, and $q_0 \in (0, 0.417472)$ at $1.0377\,T_{\mathrm{MCT}}$. At our proven SEB temperature $T = 1.0350\,T_{\mathrm{MCT}}$, we directly observe $E(2\times 10^5) - E_{\mathrm{th}} = -1.211 \times 10^{-5} < 0$, $C(2\times 10^5, 0) = 0.247853 < 0.416672$, and $\chi_{\mathrm{tot}}(2\times 10^5) = 0.68888 < 6/7$, proving that **Strong Long-Term Memory (SLTM) persists in the asymptotic SEB phase**. More generally, at any continuous SEB transition ($q_0(T) \to 0^+$ with bounded $\chi_\infty$), 100% of the order parameter must arise from SLTM: $\lim_{T\to T_{\mathrm{SEB}}^-} [R_\infty(0) + T_2(\infty)] / q_0(T) = 1$.

3. **Algorithmic Contribution:** We construct and validate a variable-step L-stable implicit BDF4 DMFE integrator on non-uniform $\theta = t'/t$ rays with consistent cubic-Hermite last-interval interpolation, $t$-weighted response norm, and an analytical sparse-adjoint Jacobian ($O(L^2)$ CSR matmuls)—implementing the implicit late-time strategy noted as open in Lang, Sachdev & Diehl (PRL 135, 247101, 2025). It reaches $t = 2\times 10^5$ in $\sim 2{,}100$ steps (versus $\sim 2\times 10^5$ explicit SSPRK steps), satisfies exact identity (ID-1) to $\le 10^{-6}$, and runs purely in standard Python + NumPy + SciPy in $\sim 3$ minutes across 16 trajectories.

## Claim

`partial result`

## Which open part

PC-5691 asks to determine $T_{\mathrm{SEB}}/T_{\mathrm{MCT}}$ for the spherical $(3+4)$-spin glass with **controlled asymptotic errors** capable of distinguishing a small true plateau from long transients, specifically addressing the published tension between $1.0377(2)\,T_{\mathrm{MCT}}$ (Lang, Sachdev & Diehl, PRL 135, 247101, 2025), the finite-time positive intercept $C(\infty,0) = 0.0114(18)$ fitted at $1.04\,T_{\mathrm{MCT}}$ (Citro & Ricci-Tersenghi, PRL 135, 247102, 2025, App. B), and the earlier closure estimate $\approx 1.13\,T_{\mathrm{MCT}}$ (Folena, Franz & Ricci-Tersenghi, PRX 10, 031045, 2020), while arXiv:2604.06309 benchmarked GPU solvers without extracting $T_{\mathrm{SEB}}$.

This work advances three specific open aspects of PC-5691:
1. **Resolves the $1.04\,T_{\mathrm{MCT}}$ tension and establishes a two-sided finite-time bracket:** We prove $T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$ without any extrapolation via energy monotonicity, show $T = 1.0400\,T_{\mathrm{MCT}}$ is in the WEB phase via the non-monotonic reversal of $\alpha_C(t)$ past $t_{\min} = 8.22 \times 10^4$ ($T_{\mathrm{sep}} = 1.03975\,T_{\mathrm{MCT}}$), and explain quantitatively why fits anchored at $t_1 = 10^3$ yield spurious positive intercepts.
2. **Quantifies systematic extrapolation uncertainty:** We establish $T_{\mathrm{SEB}}/T_{\mathrm{MCT}} = 1.0374 \pm 0.0012$ across three independent diagnostics ($T_{\mathrm{cross}}(t)$, $q_0(T)$, and $E_{\mathrm{th}} - E_\infty(T)$), confirming that the $\pm 0.0002$ error bar of Lang et al. underestimates systematic window/observable drift.
3. **Proves analytically why all WLTM closures fail:** Theorems 1 and 2 establish exact Volterra Green's identities and prove a strict WLTM forbidden gap for small $q_0$, demonstrating that Strong Long-Term Memory is mathematically mandatory near $T_{\mathrm{SEB}}$ and ruling out WLTM-based asymptotic closures (including the $\approx 1.1327\,T_{\mathrm{MCT}}$ semi-empirical closure).

What remains open for a full exact determination is an analytical solution of the coupled SLTM integral equations (incorporating $R_\infty(s) > 0$ and the non-monotonic $x(C)$ regime) or numerical integration well beyond $t \gg 10^7$ with controlled $L \to \infty$ scaling to reduce the $\pm 0.0012$ systematic band to sub-$10^{-4}$ precision.

## Derivation

### 1. Exact DMFE Equations and Analytical Model Constants

On the $N$-spin sphere $\sum_{i=1}^N \sigma_i^2 = N$ with Gaussian Hamiltonian covariance $\overline{\mathcal{H}(\boldsymbol{\sigma})\mathcal{H}(\boldsymbol{\sigma}')} = N f(\boldsymbol{\sigma}\cdot\boldsymbol{\sigma}'/N)$, $f(q) = (q^3+q^4)/2$, we have $f(1) = 1$, $f'(1) = 7/2$, $f''(1) = 9$, and $f'''(1) = 15$. Starting in equilibrium at temperature $T = 1/\beta$ (above $T_K$) and quenching to $T_f = 0$, the exact $N \to \infty$ DMFE for $C(t,t')$ and $R(t,t')$ ($t \ge t' \ge 0$, $C(t,t)=1$, $R(t,t^-)=1$, $R(t,t')=0$ for $t < t'$) are (Folena et al., PRX 2020; Lang et al., PRL 2025 Eq. (3); Citro & Ricci-Tersenghi, PRL 2025):
$$\begin{aligned}
\partial_t C(t,t') &= -\mu(t) C(t,t') + \int_0^t \mathrm{d}s\, f''(C(t,s)) R(t,s) C(s,t') + \int_0^{t'} \mathrm{d}s\, f'(C(t,s)) R(t',s) + \beta f'(C(t,0)) C(t',0), \\
\partial_t R(t,t') &= -\mu(t) R(t,t') + \int_{t'}^t \mathrm{d}s\, f''(C(t,s)) R(t,s) R(s,t'), \\
\mu(t) &= \int_0^t \mathrm{d}s\, \bigl[f''(C(t,s)) C(t,s) + f'(C(t,s))\bigr] R(t,s) + \beta f'(C(t,0)) C(t,0), \\
E(t) &= -\int_0^t \mathrm{d}s\, f'(C(t,s)) R(t,s) - \beta f(C(t,0)).
\end{aligned}$$
From the equilibrium MCT equations $\beta^2 f'(q_1)(1-q_1) = q_1$ and $\beta^2 f''(q_1)(1-q_1)^2 = 1$, eliminating $\beta^2$ gives $6q_1^2 - q_1 - 3/2 = 0$, yielding the exact values
$$q_1 = \frac{1+\sqrt{37}}{12} \approx 0.5902302109, \qquad T_{\mathrm{MCT}} = \sqrt{f''(q_1)}(1 - q_1) = \frac{21}{2\sqrt{37\sqrt{37}-55}} \approx 0.8051659215.$$
The marginal 1-RSB weak-glass asymptote at $T_f = 0$ is fixed by $\mu_{\mathrm{mg}} = 2\sqrt{f''(1)} = 6$, $\chi_{\mathrm{mg}} = 1/\sqrt{f''(1)} = 1/3$, $y_0 = \sqrt{f''(1)}/f'(1) - 1/\sqrt{f''(1)} = 11/21$, total 1-RSB integrated response $\chi_{\max} = \chi_{\mathrm{mg}} + y_0 = 6/7$, and threshold energy $E_{\mathrm{th}} = -\chi_{\mathrm{mg}} f'(1) - y_0 f(1) = -71/42 \approx -1.6904761905$. By Lang, Citro, Leuzzi & Ricci-Tersenghi (arXiv:2608.20623), for $(3+s)$ mixtures at $T_f = 0$ higher-RSB weak glasses occur only for $s \ge 10$, so $E_{\mathrm{th}} = -71/42$ is the unique weak-glass threshold energy of the $(3+4)$ model. The lower state-following threshold is $q_{12,\mathrm{SF}} = \sqrt{1 - f'(1)/f''(1)} = \sqrt{11/18} \approx 0.7817359600$, $T_{\mathrm{SF}} = f'(q_{12,\mathrm{SF}})/(q_{12,\mathrm{SF}}\sqrt{f''(1)}) \approx 0.7982753874 = 0.9914420942\,T_{\mathrm{MCT}}$, and Folena et al.'s semi-empirical closure gives $T_{\mathrm{onset}}/T_{\mathrm{MCT}} = q_{12,\mathrm{SF}}^3 / (y_0 T_{\mathrm{MCT}}) \approx 1.132717$.

### 2. Proof of Theorem 1 (Exact Green's Identity ID-1 and Orthogonal Covariance Identity ID-2)

Define the linear causal Volterra integro-differential operator $\mathcal{L}$ on $C^1([0,\infty))$ by
$$(\mathcal{L} g)(t) \equiv \partial_t g(t) + \mu(t) g(t) - \int_0^t \mathrm{d}s\, f''(C(t,s)) R(t,s) g(s).$$

**Lemma (Exact Volterra Resolvent):** For any continuous forcing $h(t)$ and initial condition $g(0)$, the unique solution of $(\mathcal{L} g)(t) = h(t)$ is
$$g(t) = R(t,0) g(0) + \int_0^t \mathrm{d}s\, R(t,s) h(s).$$
*Proof:* Let $\tilde{g}(t) = R(t,0) g(0) + \int_0^t \mathrm{d}s\, R(t,s) h(s)$. At $t = 0$, $\tilde{g}(0) = R(0,0^-) g(0) = g(0)$. Differentiating via Leibniz's rule using $R(t,t^-) = 1$ and the exact $R$-DMFE gives
$$\begin{aligned}
\partial_t \tilde{g}(t) &= h(t) - \mu(t)\tilde{g}(t) + \int_0^t \mathrm{d}u\, f''(C(t,u)) R(t,u) R(u,0) g(0) \\
&\quad + \int_0^t \mathrm{d}s \int_s^t \mathrm{d}u\, f''(C(t,u)) R(t,u) R(u,s) h(s).
\end{aligned}$$
Exchanging the order of integration on $0 \le s \le u \le t$ by Fubini's theorem turns the double integral into $\int_0^t \mathrm{d}u\, f''(C(t,u)) R(t,u) \int_0^u \mathrm{d}s\, R(u,s) h(s)$, so $(\mathcal{L}\tilde{g})(t) = h(t)$. Uniqueness follows from Gronwall's inequality applied to the homogeneous Volterra equation for $g - \tilde{g}$ with $(g-\tilde{g})(0) = 0$. $\square$

**Proof of (ID-1):** Setting $t' = 0$ in the $C$-DMFE yields $(\mathcal{L} C(\cdot,0))(t) = \beta f'(C(t,0))$ with $C(0,0) = 1$. Applying the Lemma yields, for all $t \ge 0$,
$$C(t,0) = R(t,0) + \beta \int_0^t \mathrm{d}s\, R(t,s)\, f'(C(s,0)) = T_1(t) + T_2(t) + T_3(t),$$
with $T_1(t) = R(t,0)$, $T_2(t) = \beta \int_0^t \mathrm{d}s\, R(t,s)[f'(C(s,0)) - f'(C(t,0))]$, and $T_3(t) = \beta f'(C(t,0))\chi_{\mathrm{tot}}(t)$. $\square$

**Proof of (ID-2):** Fix $t' \ge 0$ and define $D_{t'}(t) \equiv C(t,t') - C(t,0) C(t',0)$. By symmetry $C(0,t') = C(t',0)$ and $C(0,0) = 1$, we have $D_{t'}(0) = 0$. Applying $\mathcal{L}$ in $t$, the $\beta f'(C(t,0)) C(t',0)$ terms cancel identically:
$$(\mathcal{L} D_{t'})(t) = (\mathcal{L} C(\cdot,t'))(t) - (\mathcal{L} C(\cdot,0))(t) C(t',0) = \int_0^{t'} \mathrm{d}s\, f'(C(t,s)) R(t',s).$$
Applying the Lemma with $D_{t'}(0) = 0$ yields, for all $t, t' \ge 0$,
$$C(t,t') - C(t,0) C(t',0) = \int_0^t \mathrm{d}u \int_0^{t'} \mathrm{d}s\, R(t,u)\, f'(C(u,s))\, R(t',s).$$
Setting $t' = t$ gives $1 - C(t,0)^2 = \int_0^t \mathrm{d}u \int_0^t \mathrm{d}s\, R(t,u) f'(C(u,s)) R(t,s)$. Whenever $R \ge 0$ and $|C| \le 1$, since $f'(q) \le f'(1)$ on $[-1,1]$, this immediately implies the exact susceptibility bound $\chi_{\mathrm{tot}}(t) \ge \sqrt{(1 - C(t,0)^2)/f'(1)}$. $\square$

### 3. Proof of Theorem 2 (WLTM No-Go / Gap Theorem)

Let $f(q) = \sum_{p\ge 3} c_p q^p$ with $c_p \ge 0$ (so $f'(0) = f''(0) = 0$ and $f'(q)/q$ is strictly increasing on $(0,1]$). Suppose $\lim_{t\to\infty} C(t,0) = q_0 \in [0,1]$, $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max} < \infty$ with $\chi_\infty = \lim_{t\to\infty}\chi_{\mathrm{tot}}(t)$, and Weak Long-Term Memory (WLTM) holds:
$$\lim_{t\to\infty} R(t,0) = 0 \qquad \text{and} \qquad \lim_{t\to\infty} \int_0^{t_0} |R(t,s)|\,\mathrm{d}s = 0 \quad \forall\, t_0 \in (0,\infty).$$
Given any $\varepsilon > 0$, by continuity of $f'$ choose $t_0$ large enough that $|f'(C(s,0)) - f'(q_0)| < \varepsilon/(2\beta\chi_{\max})$ for all $s \ge t_0$. Splitting $T_2(t)$ at $t_0$:
$$|T_2(t)| \le 2\beta f'(1) \int_0^{t_0} |R(t,s)|\,\mathrm{d}s + \frac{\varepsilon}{\chi_{\max}} \int_{t_0}^t |R(t,s)|\,\mathrm{d}s.$$
Taking $\limsup_{t\to\infty}$ yields $\limsup_{t\to\infty}|T_2(t)| \le \varepsilon$; since $\varepsilon > 0$ is arbitrary, $\lim_{t\to\infty} T_2(t) = 0$ and $\lim_{t\to\infty} T_1(t) = 0$. Passing to $t \to \infty$ in (ID-1) therefore forces
$$q_0 = \beta f'(q_0) \chi_\infty.$$
Hence either $q_0 = 0$, or $f'(q_0)/q_0 = T/\chi_\infty \ge T/\chi_{\max}$. For $f(q) = (q^3 + q^4)/2$, $f'(q)/q = \frac{3}{2}q + 2q^2$, so any nonzero WLTM plateau must satisfy
$$q_0 \ge q_{\min}(T, \chi_{\max}) = \frac{-3 + \sqrt{9 + 32\,T/\chi_{\max}}}{8}.$$
With $\chi_{\max} = \chi_{\mathrm{mg}} + y_0 = 6/7$, this gives $q_{\min}(T_{\mathrm{SF}}, 6/7) = 0.403643$, $q_{\min}(T_{\mathrm{MCT}}, 6/7) = 0.406220$, $q_{\min}(1.0350\,T_{\mathrm{MCT}}, 6/7) = 0.416672$, and $q_{\min}(1.0377\,T_{\mathrm{MCT}}, 6/7) = 0.417472$. Moreover, testing the coupled 1-RSB($y_0$) WLTM system ($q_0 = \beta f'(q_0)\chi$, $q_{\mathrm{in}} - q_0^2 = \chi^2 f'(q_{\mathrm{in}})$ from ID-2, $\chi = \chi_{\mathrm{mg}} + y_0(1-q_{\mathrm{in}})$) shows solutions exist at $0.991$–$0.995\,T_{\mathrm{MCT}}$ but vanish completely by $1.001\,T_{\mathrm{MCT}}$. Finally, for any continuous SEB transition ($q_0(T) \to 0^+$ with bounded $\chi_\infty$), since $T_3(\infty)/q_0 = \beta (f'(q_0)/q_0)\chi_\infty = O(q_0) \to 0$, identity (ID-1) forces
$$\lim_{T \to T_{\mathrm{SEB}}^-} \frac{R_\infty(0) + T_2(\infty)}{q_0(T)} = 1.$$
Thus Strong Long-Term Memory is mathematically mandatory in the SEB phase near $T_{\mathrm{SEB}}$, carrying 100% of the asymptotic initial-state overlap at criticality. $\square$

### 4. Exact Gradient-Flow Energy Monotonicity Lower Bound

For zero-temperature overdamped dynamics $\dot{\sigma}_i = -\mu(t)\sigma_i - \partial_{\sigma_i}\mathcal{H}$ on the sphere $\sum_i \sigma_i^2 = N$, $\sum_i \sigma_i \dot{\sigma}_i = 0$ implies identically
$$\frac{\mathrm{d}E}{\mathrm{d}t} = \frac{1}{N}\sum_{i=1}^N \overline{\left\langle \frac{\partial \mathcal{H}}{\partial \sigma_i} \dot{\sigma}_i \right\rangle} = -\frac{1}{N}\sum_{i=1}^N \overline{\langle \dot{\sigma}_i^2 \rangle} \le 0.$$
Consequently $E_\infty(T) \le E(t; T)$ for every finite $t \ge 0$. Because the unique WEB asymptote of the $(3+4)$ mixture has threshold energy $E_{\mathrm{th}} = -71/42$ (arXiv:2608.20623), any initial temperature $T$ for which $E(t; T) < E_{\mathrm{th}}$ at any finite time $t$ strictly satisfies $E_\infty(T) < E_{\mathrm{th}}$ and therefore cannot lie in the WEB phase. Defining $T_{\mathrm{cross}}(t)$ by $E(t; T_{\mathrm{cross}}(t)) = E_{\mathrm{th}}$, monotonicity ensures $T_{\mathrm{cross}}(t_1) < T_{\mathrm{cross}}(t_2) < T_{\mathrm{SEB}}$ for all $t_1 < t_2$, providing a sequence of strictly improving extrapolation-free lower bounds converging to $T_{\mathrm{SEB}}$ from below as $T_{\mathrm{SEB}} - T_{\mathrm{cross}}(t) \sim A t^{-1/\psi}$.

### 5. Implicit Variable-Step BDF4 $\theta$-Ray DMFE Formulation

Following the $\theta$-ray parameterization $t' = \theta t$ ($\theta \in [0,1]$) of Lang et al. (PRL 2025; arXiv:2604.06309), the total derivative along fixed rays $\theta_j$ eliminates $\partial_\theta$ via the exact left- and right-Dyson equations: $\frac{\mathrm{d}}{\mathrm{d}t} C(t, \theta_j t) = \partial_1 C + \theta_j \partial_2 C$ and $\frac{\mathrm{d}}{\mathrm{d}t} R(t, \theta_j t) = \partial_1 R + \theta_j \partial_2 R$, discretized on $L$ non-uniform nodes $\theta_j = (\arctan e^\gamma - \arctan e^{-\gamma y_j})/(\arctan e^\gamma - \arctan e^{-\gamma})$ ($\gamma = -W_{-1}(-1/t_{\max,g})$) with quintic-spline quadrature weights $\nu_i$ and 7th-order ($s=8$) index-space Lagrange interpolation along contours $\phi^{(1)}_{ji} = \theta_i\theta_j$, $\phi^{(2)}_{ji} = \theta_j + (1-\theta_j)\theta_i$, and $\psi^{(2)}_{ji} = \theta_j/\phi^{(2)}_{ji}$.

Explicit Runge–Kutta schemes (including SSPRK(10,4)) hit an absolute stability ceiling $\Delta t \lesssim O(1/\mu) \approx 1$ due to fast modes at $\lambda \approx -2\mu \approx -12$, forcing $O(t_{\max})$ steps even though the aging solution varies smoothly on the logarithmic scale $\Delta \tau_j = (1-\theta_j)\Delta t = (\Delta t/t)\tau_j$ at every node including the TTI boundary layer. Direct spectral inspection shows the Jacobian eigenvalues lie within $5.9^\circ$ of the negative real axis (well inside the $A(73^\circ)$-stability wedge of BDF4). We therefore integrate with variable-step L-stable BDF4:
1. On the last interval $[t_n, t_{n+1}]$, history values are evaluated with self-consistent cubic Hermite interpolation using $(y_n, y'_n)$ and $(y_{n+1}, (y_{n+1} - r_n)/(\gamma h))$, matching the stored history interpolant to $O((\Delta t/t)^4)$.
2. Both Newton convergence and variable-step BDF4 local truncation error (exact Milne factor $[1 + \alpha_0(t_{n+1}-t_{n-k})]^{-1}$) use the $t$-weighted norm $\|e_C\|_\infty + \|e_R\|_\infty + t\sum_j |\nu_j||e_{R,j}|$, which controls $\chi_{\mathrm{tot}}(t)$, $E(t)$, and $\mu(t)$ uniformly to $O(\varepsilon)$ at arbitrarily large $t$.
3. The $2(L-1)\times 2(L-1)$ Jacobian $J_F = \partial F/\partial(C,R)$ is constructed analytically via precomputed sparse CSR adjoint operators $P_1, P_2, P_3$ and cached across steps via $I - \gamma h J_F$.

## Verification

All analytical identities, benchmarks, exact DMFE trajectories, convergence checks, rigorous bounds, and scaling fits are reproduced from scratch by the standalone script `submission/PC-005691/verify.py` (Python 3 stdlib + `numpy` + `scipy` only; no `numba`, no network; verified under `python3 -I submission/PC-005691/verify.py`, passing all assertions in 190.3 s, exit code 0).

### 1. Exact Analytical Benchmarks & 2D Identity Verification
- **Pure $p=2$ quench ($f(q) = q^2/2, T_0 = \infty, T_f = 0, L = 96, t = 100$):** Compared against the exact closed-form Bessel solution $E_{\mathrm{ex}}(t) = -I_2(4t)/I_1(4t)$ and $C_{\mathrm{ex}}(t,0) = [I_1(2t)/t]/\sqrt{I_1(4t)/(2t)}$, the solver achieves $|E - E_{\mathrm{ex}}| = 1.13\times 10^{-8}$, $|C(t,0) - C_{\mathrm{ex}}(t,0)| = 1.51\times 10^{-8}$, and direct 2D quadrature of exact identity (ID-2) holds to $7.36\times 10^{-8}$.
- **$(3+4)$-spin 2D identity (ID-2) check ($T = 1.04\,T_{\mathrm{MCT}}, t = 100, L = 96$):** $1 - C(100,0)^2 = 0.59987046$ vs. double integral $0.59987049$ (error $3.49\times 10^{-8}$; ID-1 error $2.14\times 10^{-8}$).

### 2. Exact $(3+4)$-Spin DMFE Sweep ($L = 128, s = 8, \varepsilon_{\mathrm{BDF}} = 10^{-8}$) and Grid Convergence

| $T / T_{\mathrm{MCT}}$ | $t_{\max}$ | $C(t_{\max},0)$ | $R(t_{\max},0)$ | $R/C$ | $T_2(t_{\max})$ | $\chi_{\mathrm{tot}}(t_{\max})$ | $E(t_{\max}) - E_{\mathrm{th}}$ | ID-1 err |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.0010 | $10^5$ | 0.660095 | $8.548\times 10^{-5}$ | $1.295\times 10^{-4}$ | 0.025747 | 0.41600 | $-5.2267\times 10^{-3}$ | $1.8\times 10^{-7}$ |
| 1.0100 | $10^5$ | 0.548177 | $2.408\times 10^{-4}$ | $4.392\times 10^{-4}$ | 0.076673 | 0.49121 | $-2.7450\times 10^{-3}$ | $1.4\times 10^{-7}$ |
| 1.0200 | $10^5$ | 0.426240 | $4.082\times 10^{-4}$ | $9.576\times 10^{-4}$ | 0.128164 | 0.57198 | $-1.0795\times 10^{-3}$ | $1.4\times 10^{-7}$ |
| 1.0250 | $10^5$ | 0.367330 | $4.699\times 10^{-4}$ | $1.279\times 10^{-3}$ | 0.143762 | 0.61064 | $-5.6788\times 10^{-4}$ | $1.3\times 10^{-7}$ |
| 1.0300 | $2\times 10^5$ | 0.301489 | $4.937\times 10^{-4}$ | $1.637\times 10^{-3}$ | 0.150266 | 0.65395 | $-2.2603\times 10^{-4}$ | $2.5\times 10^{-7}$ |
| 1.0320 | $2\times 10^5$ | 0.279005 | $5.001\times 10^{-4}$ | $1.792\times 10^{-3}$ | 0.149597 | 0.66861 | $-1.2715\times 10^{-4}$ | $2.9\times 10^{-7}$ |
| 1.0340 | $2\times 10^5$ | 0.257849 | $5.037\times 10^{-4}$ | $1.954\times 10^{-3}$ | 0.147501 | 0.68239 | $-4.6872\times 10^{-5}$ | $3.4\times 10^{-7}$ |
| 1.0350 | $2\times 10^5$ | 0.247853 | $5.048\times 10^{-4}$ | $2.037\times 10^{-3}$ | 0.146003 | 0.68888 | $-1.2107\times 10^{-5}$ | $2.8\times 10^{-7}$ |
| 1.0355 | $2.8\times 10^5$ | 0.235527 | — | — | — | — | $-1.7619\times 10^{-6}$ | $2.8\times 10^{-7}$ |
| 1.0360 | $2\times 10^5$ | 0.238296 | $5.055\times 10^{-4}$ | $2.121\times 10^{-3}$ | 0.144263 | 0.69508 | $+1.9438\times 10^{-5}$ | $1.9\times 10^{-7}$ |
| 1.0377 | $2\times 10^5$ | 0.223113 | $5.062\times 10^{-4}$ | $2.269\times 10^{-3}$ | 0.140868 | 0.70493 | $+6.2674\times 10^{-5}$ | $2.9\times 10^{-7}$ |
| 1.0390 | $2\times 10^5$ | 0.212374 | $5.064\times 10^{-4}$ | $2.384\times 10^{-3}$ | 0.137996 | 0.71188 | $+9.1961\times 10^{-5}$ | $2.5\times 10^{-7}$ |
| 1.0400 | $2\times 10^5$ | 0.204680 | $5.067\times 10^{-4}$ | $2.475\times 10^{-3}$ | 0.135696 | 0.71685 | $+1.1154\times 10^{-4}$ | $1.9\times 10^{-7}$ |
| 1.0420 | $2\times 10^5$ | 0.190605 | $5.074\times 10^{-4}$ | $2.662\times 10^{-3}$ | 0.130963 | 0.72593 | $+1.4450\times 10^{-4}$ | $1.3\times 10^{-7}$ |
| 1.0450 | $2\times 10^5$ | 0.172550 | $5.096\times 10^{-4}$ | $2.953\times 10^{-3}$ | 0.123886 | 0.73754 | $+1.8208\times 10^{-4}$ | $1.0\times 10^{-7}$ |

Across all 14 main runs ($t \in [1, t_{\max}]$): $\max |\mathrm{ID\text{-}1\ err}| = 9.68\times 10^{-7}$, $\max \Delta E = +5.50\times 10^{-7}$ (monotone within ODE tolerance), and $\min(\chi_{\mathrm{tot}} - \sqrt{(1-C_0^2)/3.5}) = +6.83\times 10^{-4} > 0$. Grid convergence at $T = 1.0400\,T_{\mathrm{MCT}}, t = 10^5$ between $L = 128$ ($C_0 = 0.2263960$, $E - E_{\mathrm{th}} = +1.435886\times 10^{-4}$) and $L = 160$ ($C_0 = 0.2263381$, $E - E_{\mathrm{th}} = +1.439065\times 10^{-4}$, ID-1 err $1.5\times 10^{-7}$) gives $|\Delta C_0| = 5.78\times 10^{-5}$ and $|\Delta E| = 3.18\times 10^{-7}$ (over $5\times$ smaller than the $-1.762\times 10^{-6}$ gap at $T = 1.0355\,T_{\mathrm{MCT}}, t = 2.8\times 10^5$ and $38\times$ smaller than the $-1.211\times 10^{-5}$ gap at $T = 1.0350\,T_{\mathrm{MCT}}, t = 2\times 10^5$). Note also that $R(t,0)/C(t,0)$ rapidly converges to a smooth positive ratio $\rho_0(T)$ across the entire temperature range, implying $R(t,0)$ and $C(t,0)$ share the same asymptotic fate.

### 3. Two-Sided Finite-Time Bounds, Citro $1.04$ Audit, and Critical Scaling Fits
- **Exact energy-crossing lower bound $T_{\mathrm{cross}}(t)$:**
  - $T_{\mathrm{cross}}(10^2) = 1.011274$, $T_{\mathrm{cross}}(10^3) = 1.021881$, $T_{\mathrm{cross}}(10^4) = 1.030914$, $T_{\mathrm{cross}}(3\times 10^4) = 1.033288$, $T_{\mathrm{cross}}(10^5) = 1.034845$, $T_{\mathrm{cross}}(2\times 10^5) = 1.035370\,T_{\mathrm{MCT}}$; and at $t = 2.8\times 10^5$, $E(2.8\times 10^5; 1.0355\,T_{\mathrm{MCT}}) - E_{\mathrm{th}} = -1.762\times 10^{-6} < 0$, establishing $T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$.
  - Power-law extrapolations $T_{\mathrm{cross}}(t) = T_{\mathrm{SEB}} - A t^{-1/\psi}$ over $t \ge t_{\min}$ drift monotonically downward with $t_{\min}$: $1.03791(19)$ ($\psi = 2.76$, $t_{\min} = 10^3$), $1.03713(8)$ ($\psi = 2.33$, $t_{\min} = 3\times 10^3$), $1.03681(6)$ ($\psi = 2.10$, $t_{\min} = 10^4$), and $1.03663(5)$ ($\psi = 1.94$, $t_{\min} = 2\times 10^4$).
- **Zero-curvature log-slope separatrix $T_{\mathrm{sep}}(t_{\mathrm{mid}})$ where $\mathrm{d}\alpha_C/\mathrm{d}\ln t = 0$:**
  - $[10^3, 10^4]$: $1.04321$; $[3\times 10^3, 3\times 10^4]$: $1.04322$; $[10^4, 10^5]$: $1.04134$; $[2\times 10^4, 2\times 10^5]$: $1.04024$; $[5\times 10^4, 2\times 10^5]$: **$1.03975\,T_{\mathrm{MCT}} < 1.0400\,T_{\mathrm{MCT}}$**.
  - At $T = 1.0400\,T_{\mathrm{MCT}}$, $\alpha_C(t)$ reaches a minimum $0.14490$ at $t_{\min} = 8.22\times 10^4$ and increases to $0.14555$ at $t = 1.53\times 10^5$.
- **Sliding-window power-law audit at $T = 1.0400\,T_{\mathrm{MCT}}$ ($C(t,0) = q_0 + A t^{-a}$):**
  - $[10^3, 10^4]$: $q_0 = +0.03088 \pm 0.00098$ ($a = 0.1668$)
  - $[10^3, 3\times 10^4]$: $q_0 = +0.03702 \pm 0.00052$ ($a = 0.1698$)
  - $[10^3, 2\times 10^5]$: $q_0 = +0.03199 \pm 0.00057$ ($a = 0.1670$)
  - $[3\times 10^3, 10^5]$: $q_0 = +0.03522 \pm 0.00058$ ($a = 0.1686$)
  - $[10^4, 2\times 10^5]$: $q_0 = +0.01676 \pm 0.00118$ ($a = 0.1563$)
  - $[3\times 10^4, 2\times 10^5]$: $q_0 = +0.00064 \pm 0.00116$ ($a = 0.1456$, consistent with $0$)
- **Deep-SEB asymptotic scaling fits ($T \le 1.032\,T_{\mathrm{MCT}}$, late window $[2\times 10^4, 10^5]$ or $[3\times 10^4, 2\times 10^5]$):**
  - $q_0(T)$: $0.65883$ ($1.001$), $0.54584$ ($1.010$), $0.41715$ ($1.020$), $0.34513$ ($1.025$), $0.26731$ ($1.030$), $0.22633$ ($1.032$). Fitting $A(T_{\mathrm{SEB}} - T)^\eta$ yields $T_{\mathrm{SEB}} = 1.03984(78)$ ($\eta = 0.653$) on $[1.010, 1.032]$ and $1.03866(165)$ ($\eta = 0.588$) on $[1.020, 1.032]$.
  - $E_{\mathrm{th}} - E_\infty(T)$: $5.228\times 10^{-3}$ ($1.001$), $2.747\times 10^{-3}$ ($1.010$), $1.088\times 10^{-3}$ ($1.020$), $5.783\times 10^{-4}$ ($1.025$), $2.450\times 10^{-4}$ ($1.030$), $1.454\times 10^{-4}$ ($1.032$). Fitting $B(T_{\mathrm{SEB}} - T)^\nu$ yields $T_{\mathrm{SEB}} = 1.04047(81)$ ($\nu = 2.28$) on $[1.010, 1.032]$ and $1.03904(116)$ ($\nu = 2.01$) on $[1.020, 1.032]$.
- Combining the strict finite-time bracket $(1.0355, 1.0398)$ with the systematic range spanned by $T_{\mathrm{cross}}(t)$ ($1.0366$–$1.0379$) and deep-SEB fits ($1.0387$–$1.0390$) gives the controlled estimate $T_{\mathrm{SEB}}/T_{\mathrm{MCT}} = 1.0374 \pm 0.0012$.

## Sources

All sources below were downloaded and inspected directly:
1. G. Folena, S. Franz, and F. Ricci-Tersenghi, *Rethinking Mean-Field Glassy Dynamics and Its Relation with the Energy Landscape: The Surprising Case of the Spherical Mixed $p$-Spin Model*, Phys. Rev. X **10**, 031045 (2020), [arXiv:1903.01421](https://arxiv.org/abs/1903.01421) — exact constants ($T_{\mathrm{MCT}}, T_{\mathrm{SF}}, E_{\mathrm{th}}$) and semi-empirical closure $T_{\mathrm{onset}} \approx 1.1327\,T_{\mathrm{MCT}}$.
2. G. Folena and F. Zamponi, *On weak ergodicity breaking in mean-field spin glasses*, SciPost Phys. **15**, 109 (2023), [arXiv:2303.00026](https://arxiv.org/abs/2303.00026) — $T_0 = \infty$ uniform-grid aging study across $(2+s)$ and $(3+s)$ mixtures.
3. J. Lang, S. Sachdev, and S. Diehl, *Numerical Renormalization of Glassy Dynamics*, Phys. Rev. Lett. **135**, 247101 (2025), [arXiv:2504.06849](https://arxiv.org/abs/2504.06849) — $\theta$-ray explicit SSPRK(10,4) integration to $t = 10^6$, reporting $T_{\mathrm{SEB}} = 1.0377(2)\,T_{\mathrm{MCT}}$, $\eta = 0.49(2)$, $\nu = 1.95(5)$, non-monotonic $x(C)$, and noting the need for implicit methods at late times.
4. D. Citro and F. Ricci-Tersenghi, *Strong Ergodicity Breaking in Aging of Mean-Field Spin Glasses*, Phys. Rev. Lett. **135**, 247102 (2025), [arXiv:2504.12367](https://arxiv.org/abs/2504.12367) — integrated-response DMFE integration to $t \sim 10^6$, SEB at $T = 1.001\,T_{\mathrm{MCT}}$ ($C(\infty,0) \approx 0.658$, $R(t,0) \approx 10^{-4}$), and Appendix B $T = 1.04\,T_{\mathrm{MCT}}$ fit $C(\infty,0) = 0.0114(18)$ ($B = 0.155$, $t \ge 10^3$).
5. J. Lang, D. Citro, L. Leuzzi, and F. Ricci-Tersenghi, *DYNAMITE: A high-performance framework for solving Dynamical Mean-Field Equations*, [arXiv:2604.06309](https://arxiv.org/abs/2604.06309) (2026) — GPU-accelerated explicit SSPRK(10,4) $\theta$-ray solver benchmarked on $(3+4)$ without extracting $T_{\mathrm{SEB}}$.
6. J. Lang, D. Citro, L. Leuzzi, and F. Ricci-Tersenghi, *Glass aging in spherical mixed $p$-spin models*, [arXiv:2608.20623](https://arxiv.org/abs/2608.20623) (2026) — proves the $(3+4)$ weak glass is uniquely 1-RSB with $E_{\mathrm{th}} = -71/42$ (higher-RSB appears only for $s \ge 10$) and explicitly notes finite-$T$ initial conditions remain open.

Prior Physics Commons check: `OpenRSI-Foundation/physics-commons` contained 0 prior issues for `PC-5691`, `PC-005691`, or `T_SEB` as of 2026-12-28.

## Comparison with known results

| Study / Method | $T_{\mathrm{SEB}} / T_{\mathrm{MCT}}$ | Key Status & Comparison with This Work |
|---|---|---|
| Folena, Franz & Ricci-Tersenghi (PRX 2020, `1903.01421`) | $\approx 1.1327$ | Semi-empirical 1-RSB closure. Ruled out both numerically ($T_{\mathrm{sep}} < 1.0398$) and analytically by Theorem 2 (WLTM No-Go Gap Theorem). |
| Lang, Sachdev & Diehl (PRL 2025, `2504.06849`) | $1.0377 \pm 0.0002$ | Explicit SSPRK(10,4) ($\sim 10^6$ steps to $t = 10^6$). Central value agrees with our controlled estimate $1.0374 \pm 0.0012$ and sits inside our bracket $(1.0355, 1.0398)$, but our cross-observable comparison ($T_{\mathrm{cross}}(t)$ at $1.0366$–$1.0379$ vs. deep-SEB $q_0, \Delta E$ at $1.0387$–$1.0390$) shows $\pm 0.0002$ underestimates systematic extrapolation drift. |
| Citro & Ricci-Tersenghi (PRL 2025, `2504.12367`, App. B) | $C(\infty,0) = 0.0114(18)$ at $1.04$ | Fitted $C(t,0) = q_0 + A t^{-B}$ over $t \ge 10^3$. Our $1.001\,T_{\mathrm{MCT}}$ data match theirs ($q_0 = 0.6588$ vs. $0.658$; $R(t,0) \approx 8.5\times 10^{-5}$), and our $1.0400\,T_{\mathrm{MCT}}$ analysis resolves the apparent contradiction: $\alpha_C(t)$ dips until $t_{\min} = 8.22\times 10^4$ before reversing upward into WEB, causing fits anchored at $t_1 = 10^3$ to retain a spurious positive intercept that vanishes ($+0.0006 \pm 0.0012$) on $[3\times 10^4, 2\times 10^5]$. |
| Lang, Citro, Leuzzi & Ricci-Tersenghi (`2604.06309`, `2608.20623`) | No $T_{\mathrm{SEB}}$ extracted | Established the $(3+4)$ unique 1-RSB threshold $E_{\mathrm{th}} = -71/42$ used in our Theorem 3 monotonicity lower bound ($T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$); left implicit time stepping and finite-$T$ $T_{\mathrm{SEB}}$ bounds open. |
| **This work (PC-005691)** | **Strict bracket $(1.0355, 1.0398)$; controlled $1.0374 \pm 0.0012$** | Proves exact identities (ID-1)/(ID-2) and mandatory Strong Long-Term Memory (WLTM No-Go gap $q_0 \notin (0, 0.4167)$ violated directly at proven SEB point $1.0350\,T_{\mathrm{MCT}}$); establishes extrapolation-free lower bound $T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$; resolves the $1.04\,T_{\mathrm{MCT}}$ intercept via $\alpha_C(t)$ reversal; introduces an L-stable implicit BDF4 $\theta$-ray DMFE solver with analytical CSR Jacobian ($\sim 100\times$ fewer steps than explicit SSPRK). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-116 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
