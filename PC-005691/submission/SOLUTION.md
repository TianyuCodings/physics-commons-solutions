# PC-5691: Critical Temperature $T_{\mathrm{SEB}}$ and Conditional Strong Long-Term Memory in the Spherical $(3+4)$-Spin Glass

## Result

For the spherical $(3+4)$-spin glass with Hamiltonian covariance $N f(\boldsymbol{\sigma}\cdot\boldsymbol{\sigma}'/N)$, $f(q) = (q^3 + q^4)/2$, initialized in equilibrium at temperature $T = 1/\beta$ and quenched to $T_f = 0$ ($N \to \infty$ taken before $t \to \infty$), where $T_{\mathrm{MCT}} = 21/(2\sqrt{37\sqrt{37}-55}) \approx 0.8051659215$ and the 1-RSB threshold energy is $E_{\mathrm{th}} = -71/42 \approx -1.6904761905$:

1. **Critical Temperature Estimate from a Stated 17-Estimator Combination Rule (with Conditional Lower Evidence and Finite-Window Upper Indicators):**
   - **Combined critical-regime estimate:**
     $$T_{\mathrm{SEB}} / T_{\mathrm{MCT}} = 1.03695 \pm 0.00064 \qquad \bigl(\text{unrounded envelope } [1.036317,\, 1.037581],\; T_{\mathrm{SEB}} = 0.83492 \pm 0.00052\bigr).$$
     This interval is obtained by a single deterministic combination rule over all 17 critical-regime fits reported in Section 5D of `verify.py` (five finite-time energy-crossing extrapolations $T_{\mathrm{cross}}(t \ge t_{\min})$ for $t_{\min} \in \{10^3, 3\times 10^3, 10^4, 3\times 10^4, 10^5\}$ up to $t = 10^6$, plus twelve strong-side power-law fits of $q_0(T)$ and $E_{\mathrm{th}} - E_\infty(T)$ over $[T_{\mathrm{lo}}, 1.0355]$ with $T_{\mathrm{lo}} \in \{1.020, 1.025, 1.030\}$ for both $[10^5, 10^6]$ and $[2\times 10^5, 10^6]$ plateau extrapolations): taking the full envelope $[\min_k(T_k - \sigma_k) - \delta T_{\mathrm{num}},\; \max_k(T_k + \sigma_k) + \delta T_{\mathrm{num}}]$ with conservative empirical discretization budget $\delta T_{\mathrm{num}} = 5.0\times 10^{-5}\,T_{\mathrm{MCT}}$ (propagated from our multi-knob convergence audit at $T = 1.0355\,T_{\mathrm{MCT}}$). Every single reported critical fit and its formal $1\sigma$ bar lies strictly inside this interval.
   - **Conditional numerical evidence for a lower threshold ($T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$ and $T_{\mathrm{SEB}} > 1.0360\,T_{\mathrm{MCT}}$):**
     For $T_f = 0$ gradient flow, $\mathrm{d}E/\mathrm{d}t \le 0$ holds identically. Numerically, $E(t; T)$ crosses below $E_{\mathrm{th}} = -71/42$ at $T_{\mathrm{cross}}(10^6) = 1.036003\,T_{\mathrm{MCT}}$. At $T = 1.0355\,T_{\mathrm{MCT}}$, a dedicated 7-configuration discretization audit ($L \in \{192, 256, 320\}$, $s \in \{6, 8\}$, $h_{\ln} \in \{0.015, 0.030\}$, $t_{\max,g} \in \{5.6\times 10^5, 2\times 10^6, 4\times 10^6\}$) yields:
     - at $t = 2.8\times 10^5$: $E - E_{\mathrm{th}} = -2.059\times 10^{-6}$ at the finest configuration ($L=320, h_{\ln}=0.015$), with full 7-configuration spread $1.09\times 10^{-7}$ ($18.9\times$ smaller than the margin);
     - at $t = 1.0\times 10^6$: $E - E_{\mathrm{th}} = -1.338\times 10^{-5}$ ($L=320, h_{\ln}=0.015$), with full 6-configuration spread $7.12\times 10^{-7}$ ($18.8\times$ smaller than the margin), deepening further to $-1.488\times 10^{-5}$ at $t = 2.0\times 10^6$ ($L=320$).
     - At $T = 1.0360\,T_{\mathrm{MCT}}$, $t = 2.0\times 10^6$, a dedicated 5-configuration discretization audit ($L \in \{320, 384\}$, $s \in \{6, 8\}$, $t_{\max,g} \in \{4\times 10^6, 8\times 10^6\}$, $h_{\ln} \in \{0.025, 0.030\}$) yields $E - E_{\mathrm{th}} = -3.312\times 10^{-6}$ at the finest configuration ($L=384, h_{\ln}=0.025$) and $-2.569\times 10^{-6}$ at the baseline ($L=320, h_{\ln}=0.030$), spanning $[-3.312\times 10^{-6}, -2.527\times 10^{-6}]$ with full 5-configuration spread $7.85\times 10^{-7}$ ($4.22\times$ smaller than the finest reference margin and $3.22\times$ smaller than the least-negative configuration margin); refining $L$, $h_{\ln}$, and $t_{\max,g}$ all shift $E - E_{\mathrm{th}}$ deeper negative.
     We present $T_{\mathrm{SEB}} > 1.0355\,T_{\mathrm{MCT}}$ (and $> 1.0360\,T_{\mathrm{MCT}}$) strictly as **numerical evidence conditional on two explicit assumptions**: *(A1)* that every weak-ergodicity-breaking ($\lim_{t\to\infty} C(t,0) = 0$) trajectory initialized at finite equilibrium temperature $T$ relaxes asymptotically to $E_\infty = E_{\mathrm{th}} = -71/42$ (whereas Lang, Citro, Leuzzi & Ricci-Tersenghi, arXiv:2608.20623, establish $E_\infty = -71/42$ only for $T_0 = \infty$ random initial conditions under ultrametricity, local equilibration, and maximum-energy selection, and explicitly leave finite-$T$ initial states open), and *(A2)* that empirical multi-knob convergence checks control the discretization error rather than a certified interval-arithmetic bound.
   - **Finite-window upper indicators and qualified analysis of $T = 1.0400\,T_{\mathrm{MCT}}$ and $T = 1.0377\,T_{\mathrm{MCT}}$:**
     The zero-curvature log-slope indicator $T_{\mathrm{sep}}$ (where $\mathrm{d}\alpha_C/\mathrm{d}\ln t = 0$, $\alpha_C(t) = -\mathrm{d}\ln C(t,0)/\mathrm{d}\ln t$) shifts steadily downward across finite time windows from $1.04313\,T_{\mathrm{MCT}}$ on $[10^3, 10^4]$ to $1.03955\,T_{\mathrm{MCT}}$ on $[5\times 10^4, 2\times 10^5]$ and $1.03790\,T_{\mathrm{MCT}}$ on $[2\times 10^5, 10^6]$. At $T = 1.0377\,T_{\mathrm{MCT}}$ ($L=320, t \le 2\times 10^6$), $\alpha_C(t)$ passes through a minimum $0.11915$ at $t_{\min} = 6.09\times 10^5$ and rises to $0.12184$ at $t = 1.59\times 10^6$ with $E(2\times 10^6) - E_{\mathrm{th}} = +3.022\times 10^{-5} > 0$. At $T = 1.0400\,T_{\mathrm{MCT}}$ ($L=384, t \le 2\times 10^6$, strictly monotone energy), $\alpha_C(t)$ reaches a minimum $0.14538$ at $t_{\min} = 7.46\times 10^4$ and surges to $0.18454$ at $t = 1.59\times 10^6$. On $[10^3, 10^6]$ (matching Citro & Ricci-Tersenghi, PRL 135, 247102, App. B), a free power-law fit $C(t,0) = q_0 + A t^{-a}$ reproduces their published intercept ($q_0 = +0.01236 \pm 0.00140$, $a = 0.15640$; fixed $B = 0.155$ gives $q_0 = +0.01000$, vs. their $0.0114(18)$). Extending to $[10^3, 2\times 10^6]$ ($3.30$ decades) drops $q_0$ to $-0.00157 \pm 0.00204$, and all five post-turnaround windows spanning $1.0$ to $2.0$ full decades ($[10^4, 10^6]$, $[5\times 10^4, 10^6]$, $[10^5, 10^6]$, $[10^5, 2\times 10^6]$, $[2\times 10^5, 2\times 10^6]$) yield strongly negative intercepts ($-0.0234$ to $-0.4121$). Both $T_{\mathrm{sep}}$ and these turnarounds are presented as **finite-window indicators** and strong finite-time numerical evidence of accelerating decay rather than mathematical upper bounds proving $\lim_{t\to\infty} C(t,0) = 0$.

2. **Exact Volterra Identities and Conditional Strong Long-Term Memory Conclusion:**
   - **Theorem 1 (Exact Green's and Orthogonal-Covariance Identities):** For any spherical spin glass $f(q)$ quenched from equilibrium at $T = 1/\beta$ to $T_f = 0$, the exact DMFE satisfy for all $t, t' \ge 0$:
     $$C(t,0) = R(t,0) + \beta \int_0^t \mathrm{d}s\, R(t,s)\, f'(C(s,0)) \equiv T_1(t) + T_2(t) + T_3(t) \qquad \text{(ID-1)},$$
     $$C(t,t') - C(t,0) C(t',0) = \int_0^t \mathrm{d}u \int_0^{t'} \mathrm{d}s\, R(t,u)\, f'(C(u,s))\, R(t',s) \qquad \text{(ID-2)},$$
     where (ID-1) was previously stated in Folena, Franz & Ricci-Tersenghi (PRX 10, 031045, 2020, App. C) and both (ID-1) and (ID-2) follow here from a single Volterra resolvent lemma. Setting $t' = t$ in (ID-2) yields $\chi_{\mathrm{tot}}(t) \ge \sqrt{(1 - C(t,0)^2)/f'(1)}$ whenever $R \ge 0$ and $|C| \le 1$.
   - **Theorem 2 (WLTM Forbidden-Gap Theorem and Conditional SLTM Application):** For $f(q) = \sum_{p\ge 3} c_p q^p$ ($c_p \ge 0$), under Weak Long-Term Memory ($\lim_{t\to\infty} R(t,0) = 0$ and $\lim_{t\to\infty}\int_0^{t_0} |R(t,s)|\,\mathrm{d}s = 0$ for all fixed $t_0$) together with bounded total response $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max}$ and existence of $\chi_\infty = \lim_{t\to\infty}\chi_{\mathrm{tot}}(t)$, identity (ID-1) forces $q_0 = \beta f'(q_0)\chi_\infty$, strictly excluding nonzero WLTM plateaus in $(0, q_{\min}(T, \chi_{\max}))$. At any continuous SEB transition ($q_0(T) \to 0^+$ with bounded $\chi_\infty$), 100% of $q_0$ must come from Strong Long-Term Memory (SLTM). Theorem 2 does **not** by itself exclude all weak-memory closures (for instance, a hypothetical WLTM closure with a discontinuous jump $q_0 \ge q_{\min}$ or unbounded $\chi_\infty$). Applied at $T = 1.0350$ and $1.0355\,T_{\mathrm{MCT}}$, our finite-time runs at $t = 10^6$ give $C(10^6,0) = 0.217995$ ($\chi_{\mathrm{tot}} = 0.70928$) and $C(10^6,0) = 0.211339$ ($\chi_{\mathrm{tot}} = 0.71366$), both well below $q_{\min}(T, 6/7) \approx 0.4167$–$0.4168$ (and remaining below $q_{\min}(T, \chi_{\max})$ for all $\chi_{\max} < \chi_{\mathrm{crit}} = 1.975$ and $2.052$, i.e., $2.30\times$–$2.39\times$ above $6/7$). We state the inference of asymptotic SLTM at $1.0350$–$1.0355\,T_{\mathrm{MCT}}$ strictly as **conditional** on: *(C1)* $q_0 = \lim_{t\to\infty} C(t,0) > 0$, *(C2)* $q_0 \le C(10^6,0)$ (treating the monotonically decreasing finite-time value as an upper proxy for the limit), and *(C3)* $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max} < \chi_{\mathrm{crit}}$ (in particular $\chi_\infty \le 6/7$).

3. **Zero-Cancellation Hybrid Implicit DMFE Solver:** We construct a pure Python + NumPy + SciPy hybrid Volterra DMFE integrator combining zero-cancellation $(\theta, 1-\theta)$ Lambert-$W$ coordinates, analytic-Jacobian index-space quintic quadrature, fixed-$\theta$ BDF3 for $C$, and a 6th-order subinterval-integral Right-Dyson discretization for $R$ with an exact analytical sparse-adjoint Jacobian. It integrates 35 trajectories up to $t = 10^6$–$2\times 10^6$ (with $L$ up to $384$) in $\approx 95\,\mathrm{s}$ while satisfying (ID-1) to $\le 6.3\times 10^{-7}$ across the entire $(3+4)$ sweep.

## Claim

partial result

## Which open part

PC-5691 asks for the critical initial temperature ratio $T_{\mathrm{SEB}} / T_{\mathrm{MCT}}$ of the spherical $(3+4)$-spin glass with controlled asymptotic errors capable of distinguishing a small true plateau from long transients, addressing the published $1.0377(2)\,T_{\mathrm{MCT}}$ estimate (Lang, Sachdev & Diehl, PRL 135, 247101, 2025), the finite-time positive intercept $C(\infty,0) = 0.0114(18)$ fitted at $1.04\,T_{\mathrm{MCT}}$ (Citro & Ricci-Tersenghi, PRL 135, 247102, 2025, App. B), and the earlier $\approx 1.13\,T_{\mathrm{MCT}}$ approximate closure (Folena, Franz & Ricci-Tersenghi, PRX 10, 031045, 2020).

This submission contributes three specific advances while keeping all numerical and analytical caveats explicit:
1. **Controlled critical estimate via a stated multi-estimator rule and dedicated discretization audits:** Using pure-Python/NumPy/SciPy implicit integration to $t = 10^6$–$2\times 10^6$, we obtain $T_{\mathrm{SEB}}/T_{\mathrm{MCT}} = 1.03695 \pm 0.00064$ ($[1.036317, 1.037581]$) from an explicit envelope rule over 17 critical-region fits plus an empirical discretization budget from dedicated multi-knob convergence audits at both $T = 1.0355\,T_{\mathrm{MCT}}$ (7 configurations) and $T = 1.0360\,T_{\mathrm{MCT}}, t = 2\times 10^6$ (5 configurations), alongside conditional lower numerical evidence past $1.0355$–$1.0360\,T_{\mathrm{MCT}}$ and finite-window turnaround indicators at $1.0377$ and $1.0400\,T_{\mathrm{MCT}}$.
2. **Direct reproduction and $>1$-decade post-turnaround audit of $T = 1.0400\,T_{\mathrm{MCT}}$:** Integrating $T = 1.0400\,T_{\mathrm{MCT}}$ to $t = 2\times 10^6$ ($L = 384$) directly reproduces Citro & Ricci-Tersenghi's $[10^3, 10^6]$ intercept ($+0.0124(14)$ free, $+0.0100$ at $B = 0.155$, vs. $0.0114(18)$) and shows that the intercept turns strongly negative across five $\ge 1$-decade post-turnaround windows, providing quantitative finite-time evidence (though not a proof of $q_0 = 0$) that the $[10^3, 10^6]$ intercept reflects a pre-turnaround transient around $t_{\min} = 7.46\times 10^4$.
3. **Exact Volterra identities and conditional SLTM gap analysis:** Theorems 1 and 2 give a unified Volterra resolvent proof of (ID-1) and (ID-2), prove the exact WLTM forbidden gap $(0, q_{\min}(T, \chi_{\max}))$ for small plateaus and continuous transitions, and quantify the conditional $\chi_{\max}$ sensitivity for SLTM at $1.0350$–$1.0355\,T_{\mathrm{MCT}}$.

What remains open for a complete analytical resolution is (i) proving whether every finite-$T$ weak-ergodicity-breaking trajectory of the $(3+4)$ DMFE relaxes to $E_{\mathrm{th}} = -71/42$ (left open by arXiv:2608.20623), (ii) solving the coupled SLTM asymptotic equations analytically, and (iii) obtaining a certified bound on $T_{\mathrm{SEB}}$ free of finite-time extrapolation assumptions (noting that an independent accepted Physics Commons submission, Issue #12925, has already pushed C++ integration to $t = 3.2\times 10^7$ at $L = 513$, narrowing the numerical band to $1.03645 \pm 0.00025$).

## Derivation

### 1. DMFE Equations and Exact Analytical Constants

On the $N$-spin sphere $\sum_{i=1}^N \sigma_i^2 = N$ with centered Gaussian Hamiltonian covariance $\overline{\mathcal{H}(\boldsymbol{\sigma})\mathcal{H}(\boldsymbol{\sigma}')} = N f(\boldsymbol{\sigma}\cdot\boldsymbol{\sigma}'/N)$, $f(q) = (q^3+q^4)/2$, we have $f(1) = 1$, $f'(1) = 7/2$, $f''(1) = 9$, and $f'''(1) = 15$. Starting in equilibrium at temperature $T = 1/\beta$ (above $T_K$) and quenching to $T_f = 0$, the $N \to \infty$ DMFE for $C(t,t')$ and $R(t,t')$ ($t \ge t' \ge 0$, $C(t,t)=1$, $R(t,t^-)=1$, $R(t,t')=0$ for $t < t'$) are (Folena et al., PRX 2020; Lang et al., PRL 2025; Citro & Ricci-Tersenghi, PRL 2025):
$$\begin{aligned}
\partial_t C(t,t') &= -\mu(t) C(t,t') + \int_0^t \mathrm{d}s\, f''(C(t,s)) R(t,s) C(s,t') + \int_0^{t'} \mathrm{d}s\, f'(C(t,s)) R(t',s) + \beta f'(C(t,0)) C(t',0), \\
\partial_t R(t,t') &= -\mu(t) R(t,t') + \int_{t'}^t \mathrm{d}s\, f''(C(t,s)) R(t,s) R(s,t'), \\
\mu(t) &= \int_0^t \mathrm{d}s\, \bigl[f''(C(t,s)) C(t,s) + f'(C(t,s))\bigr] R(t,s) + \beta f'(C(t,0)) C(t,0), \\
E(t) &= -\int_0^t \mathrm{d}s\, f'(C(t,s)) R(t,s) - \beta f(C(t,0)).
\end{aligned}$$
The equilibrium MCT conditions $\beta^2 f'(q_1)(1-q_1) = q_1$ and $\beta^2 f''(q_1)(1-q_1)^2 = 1$ reduce to $6q_1^2 - q_1 - 3/2 = 0$, yielding the exact values
$$q_1 = \frac{1+\sqrt{37}}{12} \approx 0.5902302109, \qquad T_{\mathrm{MCT}} = \sqrt{f''(q_1)}(1 - q_1) = \frac{21}{2\sqrt{37\sqrt{37}-55}} \approx 0.8051659215.$$
For the marginal 1-RSB weak-glass asymptote at $T_f = 0$: $\mu_{\mathrm{mg}} = 2\sqrt{f''(1)} = 6$, $\chi_{\mathrm{mg}} = 1/\sqrt{f''(1)} = 1/3$, $y_0 = \sqrt{f''(1)}/f'(1) - 1/\sqrt{f''(1)} = 11/21$, total 1-RSB susceptibility $\chi_{\max,\text{1-RSB}} = \chi_{\mathrm{mg}} + y_0 = 6/7$, and threshold energy $E_{\mathrm{th}} = -\chi_{\mathrm{mg}} f'(1) - y_0 f(1) = -71/42 \approx -1.6904761905$. The state-following lower threshold is $q_{12,\mathrm{SF}} = \sqrt{1 - f'(1)/f''(1)} = \sqrt{11/18} \approx 0.7817359600$, $T_{\mathrm{SF}} = f'(q_{12,\mathrm{SF}})/(q_{12,\mathrm{SF}}\sqrt{f''(1)}) \approx 0.7982753874 = 0.9914420942\,T_{\mathrm{MCT}}$, $E_{\mathrm{SF}} \approx -1.6998061914$. Folena et al.'s semi-empirical App. E closure gives $T_{\mathrm{onset}} = q_{12,\mathrm{SF}}^3 / y_0 = 7\sqrt{22}/36 \approx 0.912025 \approx 1.132717\,T_{\mathrm{MCT}}$, whereas their App. D exact 1-RSB Franz–Parisi memorious aging equations lose solutions above $T_0 \approx 0.8031557 \approx 0.99750\,T_{\mathrm{MCT}} < T_{\mathrm{MCT}}$.

### 2. Proof of Theorem 1 (Exact Green's Identity ID-1 and Orthogonal-Covariance Identity ID-2)

Define the linear causal Volterra integro-differential operator $\mathcal{L}$ on $C^1([0,\infty))$ by
$$(\mathcal{L} g)(t) \equiv \partial_t g(t) + \mu(t) g(t) - \int_0^t \mathrm{d}s\, f''(C(t,s)) R(t,s) g(s).$$

**Lemma (Exact Volterra Resolvent):** For any continuous forcing $h(t)$ and initial condition $g(0)$, the unique solution of $(\mathcal{L} g)(t) = h(t)$ is
$$g(t) = R(t,0) g(0) + \int_0^t \mathrm{d}s\, R(t,s) h(s).$$
*Proof:* Let $\tilde{g}(t) = R(t,0) g(0) + \int_0^t \mathrm{d}s\, R(t,s) h(s)$. At $t = 0$, $\tilde{g}(0) = R(0,0^-) g(0) = g(0)$. Differentiating via Leibniz's rule using $R(t,t^-) = 1$ and the $R$-DMFE gives
$$\partial_t \tilde{g}(t) = h(t) - \mu(t)\tilde{g}(t) + \int_0^t \mathrm{d}u\, f''(C(t,u)) R(t,u) R(u,0) g(0) + \int_0^t \mathrm{d}s \int_s^t \mathrm{d}u\, f''(C(t,u)) R(t,u) R(u,s) h(s).$$
Applying Fubini's theorem on $0 \le s \le u \le t$ turns the double integral into $\int_0^t \mathrm{d}u\, f''(C(t,u)) R(t,u) \int_0^u \mathrm{d}s\, R(u,s) h(s)$, so $(\mathcal{L}\tilde{g})(t) = h(t)$. Uniqueness follows from Gronwall's inequality on $g - \tilde{g}$ with $(g - \tilde{g})(0) = 0$. $\square$

**Proof of (ID-1):** Setting $t' = 0$ in the $C$-DMFE gives $(\mathcal{L} C(\cdot,0))(t) = \beta f'(C(t,0))$ with $C(0,0) = 1$. The Lemma immediately recovers the identity stated in Folena et al. (PRX 10, 031045, 2020, App. C):
$$C(t,0) = R(t,0) + \beta \int_0^t \mathrm{d}s\, R(t,s)\, f'(C(s,0)) = T_1(t) + T_2(t) + T_3(t),$$
with $T_1(t) = R(t,0)$, $T_2(t) = \beta \int_0^t \mathrm{d}s\, R(t,s)[f'(C(s,0)) - f'(C(t,0))]$, and $T_3(t) = \beta f'(C(t,0))\chi_{\mathrm{tot}}(t)$, where $\chi_{\mathrm{tot}}(t) = \int_0^t \mathrm{d}s\, R(t,s)$. $\square$

**Proof of (ID-2):** Fix $t' \ge 0$ and define $D_{t'}(t) \equiv C(t,t') - C(t,0) C(t',0)$. By symmetry $C(0,t') = C(t',0)$ and $C(0,0) = 1$, we have $D_{t'}(0) = 0$. Applying $\mathcal{L}$ in $t$, the initial-condition forcing cancels identically:
$$(\mathcal{L} D_{t'})(t) = (\mathcal{L} C(\cdot,t'))(t) - (\mathcal{L} C(\cdot,0))(t) C(t',0) = \int_0^{t'} \mathrm{d}s\, f'(C(t,s)) R(t',s).$$
Applying the Lemma with $D_{t'}(0) = 0$ gives, for all $t, t' \ge 0$,
$$C(t,t') - C(t,0) C(t',0) = \int_0^t \mathrm{d}u \int_0^{t'} \mathrm{d}s\, R(t,u)\, f'(C(u,s))\, R(t',s).$$
Setting $t' = t$ yields $1 - C(t,0)^2 = \int_0^t \mathrm{d}u \int_0^t \mathrm{d}s\, R(t,u) f'(C(u,s)) R(t,s)$. Whenever $R \ge 0$ and $|C| \le 1$, since $f'(q) \le f'(1)$ on $[-1,1]$, this gives $\chi_{\mathrm{tot}}(t) \ge \sqrt{(1 - C(t,0)^2)/f'(1)}$. $\square$

### 3. Proof of Theorem 2 (WLTM Forbidden-Gap Theorem) and Exact Scope

Let $f(q) = \sum_{p\ge 3} c_p q^p$ with $c_p \ge 0$ (so $f'(0) = f''(0) = 0$ and $f'(q)/q$ is strictly increasing on $(0,1]$). Suppose $\lim_{t\to\infty} C(t,0) = q_0 \in [0,1]$, $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max} < \infty$ with $\chi_\infty = \lim_{t\to\infty}\chi_{\mathrm{tot}}(t)$, and Weak Long-Term Memory (WLTM) holds:
$$\lim_{t\to\infty} R(t,0) = 0 \qquad \text{and} \qquad \lim_{t\to\infty} \int_0^{t_0} |R(t,s)|\,\mathrm{d}s = 0 \quad \forall\, t_0 \in (0,\infty).$$
Given any $\varepsilon > 0$, by continuity of $f'$ choose $t_0$ so that $|f'(C(s,0)) - f'(q_0)| < \varepsilon/(2\beta\chi_{\max})$ for all $s \ge t_0$. Splitting $T_2(t)$ at $t_0$,
$$|T_2(t)| \le 2\beta f'(1) \int_0^{t_0} |R(t,s)|\,\mathrm{d}s + \frac{\varepsilon}{2\chi_{\max}} \int_{t_0}^t |R(t,s)|\,\mathrm{d}s,$$
and taking $\limsup_{t\to\infty}$ yields $\limsup_{t\to\infty}|T_2(t)| \le \varepsilon/2 < \varepsilon$. Since $\varepsilon > 0$ is arbitrary, $\lim_{t\to\infty} T_2(t) = 0$ and $\lim_{t\to\infty} T_1(t) = 0$. Passing to $t \to \infty$ in (ID-1) forces
$$q_0 = \beta f'(q_0) \chi_\infty.$$
Therefore either $q_0 = 0$, or $f'(q_0)/q_0 = T/\chi_\infty \ge T/\chi_{\max}$. For $f(q) = (q^3 + q^4)/2$, $f'(q)/q = \frac{3}{2}q + 2q^2$, so any nonzero WLTM plateau must satisfy
$$q_0 \ge q_{\min}(T, \chi_{\max}) = \frac{-3 + \sqrt{9 + 32\,T/\chi_{\max}}}{8}.$$
Equivalently, a nonzero WLTM plateau at value $q_0 > 0$ requires $\chi_\infty = \chi_{\mathrm{crit}}(T, q_0) \equiv T q_0 / f'(q_0)$. Moreover, at any continuous SEB transition ($q_0(T) \to 0^+$ as $T \to T_{\mathrm{SEB}}^-$ with bounded $\chi_\infty$), $T_3(\infty)/q_0 = \beta (f'(q_0)/q_0)\chi_\infty = O(q_0) \to 0$, so (ID-1) forces $\lim_{T\to T_{\mathrm{SEB}}^-} [R_\infty(0) + T_2(\infty)]/q_0(T) = 1$. $\square$

**Explicit scope and conditional nature of finite-time applications:**
- Theorem 2 mathematically excludes only WLTM plateaus in $(0, q_{\min}(T, \chi_{\max}))$ (including any continuous transition $q_0 \to 0^+$ with bounded $\chi_\infty$). It does **not** by itself prove that all weak-memory closures fail, because a WLTM closure could in principle exhibit a discontinuous jump $q_0 \ge q_{\min}(T, \chi_{\max})$ or unbounded $\chi_\infty$.
- For the specific coupled 1-RSB($y_0$) WLTM system ($q_0 = \beta f'(q_0)\chi$, $q_{\mathrm{in}} - q_0^2 = \chi^2 f'(q_{\mathrm{in}})$, $\chi = \chi_{\mathrm{mg}} + y_0(1 - q_{\mathrm{in}})$), a direct numerical scan in `verify.py` confirms solutions exist at $0.991$–$0.995\,T_{\mathrm{MCT}}$ but vanish by $1.001\,T_{\mathrm{MCT}}$ (matching the disappearance of Folena et al.'s App. D exact 1-RSB Franz–Parisi solutions above $0.9975\,T_{\mathrm{MCT}}$).
- Applying Theorem 2 to finite-time numerical trajectories at $T = 1.0350$ or $1.0355\,T_{\mathrm{MCT}}$ yields a **conditional** SLTM conclusion resting on three hypotheses: *(C1)* $q_0 = \lim_{t\to\infty} C(t,0) > 0$, *(C2)* $q_0 \le C(t_{\max},0)$ (treating the monotonically decreasing finite-time value as an upper proxy for the infinite-time limit), and *(C3)* $\limsup_{t\to\infty}\int_0^t |R(t,s)|\,\mathrm{d}s \le \chi_{\max} < \chi_{\mathrm{crit}}(T, C(t_{\max},0))$. In Section 4 of `verify.py`, we tabulate $q_{\min}(T, \chi_{\max})$ across $\chi_{\max} \in \{6/7, 1.0, 1.2, 1.5, 2.0\}$ and compute $\chi_{\mathrm{crit}}$ directly.

### 4. Gradient-Flow Energy Monotonicity and Conditional Interpretation of Energy Crossings

For $T_f = 0$ overdamped spherical gradient flow $\dot{\sigma}_i = -\mu(t)\sigma_i - \partial_{\sigma_i}\mathcal{H}$ on $\sum_i \sigma_i^2 = N$, orthogonality $\sum_i \sigma_i \dot{\sigma}_i = 0$ implies identically
$$\frac{\mathrm{d}E}{\mathrm{d}t} = \frac{1}{N}\sum_{i=1}^N \overline{\left\langle \frac{\partial \mathcal{H}}{\partial \sigma_i} \dot{\sigma}_i \right\rangle} = -\frac{1}{N}\sum_{i=1}^N \overline{\langle \dot{\sigma}_i^2 \rangle} \le 0,$$
so $E_\infty(T) \le E(t; T)$ for every $t \ge 0$ along the exact DMFE solution.

Inferring $T < T_{\mathrm{SEB}}$ from numerically observing $E(t; T) < E_{\mathrm{th}} = -71/42$ at finite $t$ is **not** a mathematical proof and relies on two explicit assumptions:
- **Assumption (A1):** Every weak-ergodicity-breaking ($\lim_{t\to\infty} C(t,0) = 0$) trajectory initialized in equilibrium at finite $T$ relaxes asymptotically to $E_\infty = E_{\mathrm{th}} = -71/42$. In `arXiv:2608.20623`, Lang, Citro, Leuzzi & Ricci-Tersenghi solve the asymptotic Cugliandolo–Kurchan equations for **random ($T_0 = \infty$) initial conditions** assuming ultrametricity, local equilibration, and maximum-energy selection, showing that $(3+s)$ mixtures with $s < 10$ (including $(3+4)$) admit only the 1-RSB solution with $E_\infty = -71/42$ within that ansatz, while explicitly noting that finite-temperature initial conditions remain open.
- **Assumption (A2):** Empirical grid, stencil, stretching, and step-size convergence audits accurately estimate the discretization error in $E(t; T) - E_{\mathrm{th}}$ (rather than a certified interval-arithmetic enclosure).

Under (A1)–(A2), the crossing temperature $T_{\mathrm{cross}}(t)$ defined by $E(t; T_{\mathrm{cross}}(t)) = E_{\mathrm{th}}$ provides a monotonically increasing sequence of conditional finite-time lower thresholds approaching $T_{\mathrm{SEB}}$ from below.

### 5. Zero-Cancellation Hybrid Implicit Volterra DMFE Solver

To eliminate the quadrature cancellation and step-size oscillation observed in our earlier BDF4 solver, we reformulate the $\theta$-ray DMFE ($t' = \theta t$, $\theta \in [0,1]$) as a seam-free hybrid implicit Volterra system:
1. **Zero-cancellation $(\theta, 1-\theta)$ grid and analytic-Jacobian quadrature:** On the Lambert-$W$ grid $\gamma = -W_{-1}(-1/t_{\max,g})$, $y_j = (2j - (L-1))/(L-1)$, both $\theta_j$ and $1 - \theta_j$ are evaluated analytically from $\arctan(e^{\pm \gamma y_j})$ without subtracting near $1$. Index-space quintic spline quadrature weights $w_j^{\mathrm{unif}}$ on $u \in [0, L-1]$ are multiplied by the exact Jacobian $\theta'(u_j) = \frac{\gamma}{(L-1)D}\operatorname{sech}(\gamma y_j)$ to form $\nu_j = w_j^{\mathrm{unif}}\theta'(u_j)$, avoiding direct spline differentiation on exponentially stretched $\theta$ nodes and reducing TTI susceptibility quadrature error at $L = 128, t = 10^6$ from $\sim 3.5\times 10^{-6}$ to $< 10^{-8}$.
2. **Seam-free hybrid equations:** For $C(t_n, \theta_j t_n)$ ($j = 0, \dots, L-2$), we integrate the fixed-$\theta$ ray equation $\frac{\mathrm{d}}{\mathrm{d}t} C(t, \theta_j t) = \partial_1 C + \theta_j \partial_2 C$ using fixed-log-step BDF3 ($t_{n+1} = e^{h_{\ln}} t_n$ for $t \ge 1$). For $R(t_n, \theta_j t_n)$ ($j = 0, \dots, L-2$), we replace time-stepping in $R$ with the 6th-order subinterval-integral Right-Dyson Volterra equation
   $$R(t_n, \theta_j t_n) - R(t_n, \theta_{j+1} t_n) + \int_{u_j}^{u_{j+1}} t_n \theta'(u)\, \partial_2 R(t_n, \theta(u) t_n)\,\mathrm{d}u = 0,$$
   anchored at $R(t_n, t_n^-) = 1$ and $\partial_2 R(t_n, t_n^-) = \mu(t_n)$. Because $\partial_2 R = +\mu(t')R - \int_{t'}^t \mathrm{d}s\, R(t,s) f''(C(s,t')) R(s,t')$ decays exponentially as $t'$ moves leftward from $t_n$, this eliminates $O(t)$ BDF drift in $R$ and enables stable integration to $t = 10^6$–$2\times 10^6$ in $\sim 560$–$590$ steps.
3. **Analytical sparse-adjoint Jacobian and past-slice caching:** History evaluations use 4-point cubic Lagrange interpolation in $t$ and $s$-point ($s=6$ or $8$) index-space Lagrange interpolation along $\phi^{(1)}_{ji} = \theta_i\theta_j$, $\phi^{(2)}_{ji} = \theta_j + (1-\theta_j)\theta_i$, and $\psi^{(2)}_{ji} = \theta_j/\phi^{(2)}_{ji}$. Past-slice kernel evaluations are precomputed once per step so Chord-Newton iterations update only the current-step boundary slices, using an exact analytical $2(L-1)\times 2(L-1)$ Jacobian verified against finite differences to $\sim 10^{-9}$.

## Verification

Every analytical constant, theorem scan, benchmark, 2D identity check, convergence run, trajectory table, Citro & Ricci-Tersenghi window fit, and combined 17-estimator envelope below is reproduced from scratch by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; no `numba`, no network; verified under `python3 -I -B -W error verify.py`, passing all assertions with zero warnings in $95.2\,\mathrm{s}$, exit code $0$).

### 1. Analytical Benchmarks and Direct 2D Identity (ID-2) Checks
- **Pure $p = 2$ quench ($f(q) = q^2/2, T_0 = \infty, T_f = 0, L = 128, t = 10^6, h_{\ln} = 0.030$):** Compared against the exact closed-form Bessel solution $E_{\mathrm{ex}}(t) = -I_2(4t)/I_1(4t)$ and $C_{\mathrm{ex}}(t,0) = [I_1(2t)/t]/\sqrt{I_1(4t)/(2t)}$, the solver achieves $|C(10^6,0) - C_{\mathrm{ex}}| = 2.86\times 10^{-8}$ and $|E(10^6) - E_{\mathrm{ex}}| = 3.22\times 10^{-7}$. At $t = 100$ ($L = 96$), direct 2D quadrature of exact identity (ID-2) agrees to $6.65\times 10^{-8}$.
- **Equilibrium FDT benchmark ($(3+4)$-spin, $T = T_f = 1.10\,T_{\mathrm{MCT}}, L = 128, t = 10^3$):** $\max_{t \le 10^3} |E(t) - E_{\mathrm{eq}}| = 2.97\times 10^{-6}$ ($E_{\mathrm{eq}} = -\beta$) and $\max |\mathrm{ID\text{-}1}| = 2.04\times 10^{-6}$.
- **$(3+4)$-spin 2D identity (ID-2) check ($T = 1.04\,T_{\mathrm{MCT}}, T_f = 0, t = 100, L = 96$):** $1 - C(100,0)^2 = 0.59987044$ vs. double integral $0.59987039$ (error $5.11\times 10^{-8}$; ID-1 error $2.25\times 10^{-8}$).

### 2. Dedicated Multi-Knob Discretization Audits at $T = 1.0355\,T_{\mathrm{MCT}}$ and $T = 1.0360\,T_{\mathrm{MCT}}$

**Audit A: $T = 1.0355\,T_{\mathrm{MCT}}$ (7 configurations at $t = 2.8\times 10^5$, 6 configurations at $t = 10^6$):**

| Configuration ($L$, $t_{\max,g}$, $h_{\ln}$, $s$) | $C(2.8\times 10^5, 0)$ | $E(2.8\times 10^5) - E_{\mathrm{th}}$ | $C(10^6, 0)$ | $E(10^6) - E_{\mathrm{th}}$ | $\max |\mathrm{ID\text{-}1}|$ | $\min \Delta_\theta C$ |
|---|---:|---:|---:|---:|---:|---:|
| $L=192,\, t_{\max,g}=5.6\times 10^5,\, h_{\ln}=0.030,\, s=6$ | 0.235136 | $-2.08470\times 10^{-6}$ | — | — | $5.59\times 10^{-7}$ | $-5.3\times 10^{-8}$ |
| $L=256,\, t_{\max,g}=2.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.235108 | $-2.01246\times 10^{-6}$ | 0.211308 | $-1.28718\times 10^{-5}$ | $5.87\times 10^{-7}$ | $-4.5\times 10^{-8}$ |
| $L=256,\, t_{\max,g}=2.0\times 10^6,\, h_{\ln}=0.030,\, s=8$ | 0.235102 | $-1.97599\times 10^{-6}$ | 0.211298 | $-1.28289\times 10^{-5}$ | $5.93\times 10^{-7}$ | $-4.7\times 10^{-8}$ |
| $L=256,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.235111 | $-2.00754\times 10^{-6}$ | 0.211318 | $-1.26656\times 10^{-5}$ | $5.77\times 10^{-7}$ | $-1.9\times 10^{-8}$ |
| $L=320,\, t_{\max,g}=2.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.235123 | $-2.02560\times 10^{-6}$ | 0.211339 | $-1.28951\times 10^{-5}$ | $5.91\times 10^{-7}$ | $-2.2\times 10^{-8}$ |
| $L=320,\, t_{\max,g}=2.0\times 10^6,\, h_{\ln}=0.015,\, s=6$ | 0.235447 | $-2.05942\times 10^{-6}$ | 0.212080 | $-1.33778\times 10^{-5}$ | $3.09\times 10^{-7}$ | $-1.8\times 10^{-7}$ |
| $L=320,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.030,\, t_{\max}=2\times 10^6$ | 0.235110 | $-1.98006\times 10^{-6}$ | 0.211316 | $-1.29183\times 10^{-5}$ | $5.97\times 10^{-7}$ | $-1.0\times 10^{-7}$ |

- At $t = 2.8\times 10^5$, the full 7-configuration spread in $E - E_{\mathrm{th}}$ is $1.09\times 10^{-7}$ ($18.9\times$ smaller than the $-2.059\times 10^{-6}$ reference margin), reducing the earlier solver's $\sim 6\times 10^{-7}$ spread by over $5\times$.
- At $t = 1.0\times 10^6$, the full 6-configuration spread is $7.12\times 10^{-7}$ ($18.8\times$ smaller than the $-1.338\times 10^{-5}$ reference margin), and halving the log-time step from $h_{\ln} = 0.030$ to $0.015$ pushes $E(10^6; 1.0355) - E_{\mathrm{th}}$ further negative ($-1.290\times 10^{-5} \to -1.338\times 10^{-5}$). Using local slope $\partial E/\partial T|_{T=1.0355, t=10^6} = 0.02705$, this full energy spread corresponds to a propagated temperature discretization uncertainty $\delta T_{\mathrm{num,prop}} = 2.63\times 10^{-5}\,T_{\mathrm{MCT}}$; we adopt a conservative budget $\delta T_{\mathrm{num}} = 5.0\times 10^{-5}\,T_{\mathrm{MCT}}$.

**Audit B: $T = 1.0360\,T_{\mathrm{MCT}}$, $t = 2.0\times 10^6$ (5 configurations varying $L$, $s$, $t_{\max,g}$, and $h_{\ln}$):**

| Configuration ($L$, $t_{\max,g}$, $h_{\ln}$, $s$) | $C(2\times 10^6, 0)$ | $E(2\times 10^6) - E_{\mathrm{th}}$ | $\max |\mathrm{ID\text{-}1}|$ | $\min \Delta_\theta C$ | $\max \Delta E_{\mathrm{step}}$ |
|---|---:|---:|---:|---:|---:|
| $L=320,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.193626 | $-2.56924\times 10^{-6}$ | $5.96\times 10^{-7}$ | $-4.4\times 10^{-8}$ | $+3.66\times 10^{-7}$ |
| $L=320,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.030,\, s=8$ | 0.193620 | $-2.52686\times 10^{-6}$ | $5.98\times 10^{-7}$ | $-4.8\times 10^{-8}$ | $+4.28\times 10^{-7}$ |
| $L=320,\, t_{\max,g}=8.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.193618 | $-2.98087\times 10^{-6}$ | $5.93\times 10^{-7}$ | $-3.9\times 10^{-8}$ | $+1.12\times 10^{-7}$ |
| $L=384,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.030,\, s=6$ | 0.193590 | $-2.86225\times 10^{-6}$ | $5.94\times 10^{-7}$ | $-1.0\times 10^{-7}$ | $-1.48\times 10^{-7}$ |
| $L=384,\, t_{\max,g}=4.0\times 10^6,\, h_{\ln}=0.025,\, s=6$ | 0.194311 | $-3.31206\times 10^{-6}$ | $1.96\times 10^{-7}$ | $-4.0\times 10^{-9}$ | $+1.80\times 10^{-7}$ |

- Directly at $T = 1.0360\,T_{\mathrm{MCT}}, t = 2.0\times 10^6$, where $L \ge 320$ is required to resolve the late-time Right-Dyson boundary layer without instability, every one of the 5 configurations satisfies $E(2\times 10^6) - E_{\mathrm{th}} < -2.52\times 10^{-6}$, $\max|\mathrm{ID\text{-}1}| < 6.0\times 10^{-7}$ (dropping to $1.96\times 10^{-7}$ at $L=384, h_{\ln}=0.025$), $|\min \Delta_\theta C| \le 1.0\times 10^{-7}$ ($4.0\times 10^{-9}$ at $L=384, h_{\ln}=0.025$), and $\max \Delta E_{\mathrm{step}} \le +4.28\times 10^{-7}$ (strictly monotone $-1.48\times 10^{-7}$ at $L=384, h_{\ln}=0.030$).
- The full 5-configuration spread is $7.85\times 10^{-7}$ (virtually identical to the $7.12\times 10^{-7}$ spread at $T = 1.0355, t = 10^6$), which is **$4.22\times$ smaller** than the finest-reference margin ($-3.31206\times 10^{-6}$ at $L=384, h_{\ln}=0.025$) and **$3.22\times$ smaller** than the least-negative configuration margin ($-2.52686\times 10^{-6}$ at $L=320, s=8$). Moreover, refining $L$ ($320 \to 384$), refining $h_{\ln}$ ($0.030 \to 0.025$ at $L=384$), and widening $t_{\max,g}$ ($4\times 10^6 \to 8\times 10^6$) all move $E(2\times 10^6; 1.0360) - E_{\mathrm{th}}$ further negative (from $-2.569\times 10^{-6}$ to $-2.862\times 10^{-6}$, $-2.981\times 10^{-6}$, and $-3.312\times 10^{-6}$), while raising the stencil order $s: 6 \to 8$ shifts it by only $+4.24\times 10^{-8}$.

### 3. 18-Temperature $(3+4)$ DMFE Sweep ($t = 10^6$) and Ultra-Late $t = 2\times 10^6$ Trajectories

| $T / T_{\mathrm{MCT}}$ | $t_{\max}$ | $C(t_{\max},0)$ | $R(t_{\max},0)$ | $R/C$ | $T_2(t_{\max})$ | $\chi_{\mathrm{tot}}(t_{\max})$ | $E(t_{\max}) - E_{\mathrm{th}}$ | $\max |\mathrm{ID\text{-}1}|$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.0010 | $10^6$ | 0.658934 | $8.510\times 10^{-5}$ | $1.291\times 10^{-4}$ | 0.025944 | 0.41692 | $-5.2272\times 10^{-3}$ | $6.3\times 10^{-7}$ |
| 1.0100 | $10^6$ | 0.546276 | $2.397\times 10^{-4}$ | $4.387\times 10^{-4}$ | 0.077384 | 0.49261 | $-2.7454\times 10^{-3}$ | $6.2\times 10^{-7}$ |
| 1.0200 | $10^6$ | 0.420750 | $4.023\times 10^{-4}$ | $9.560\times 10^{-4}$ | 0.129695 | 0.57586 | $-1.0808\times 10^{-3}$ | $6.1\times 10^{-7}$ |
| 1.0250 | $10^6$ | 0.355888 | $4.541\times 10^{-4}$ | $1.276\times 10^{-3}$ | 0.145461 | 0.61859 | $-5.7143\times 10^{-4}$ | $6.0\times 10^{-7}$ |
| 1.0300 | $10^6$ | 0.287841 | $4.701\times 10^{-4}$ | $1.633\times 10^{-3}$ | 0.149811 | 0.66336 | $-2.2986\times 10^{-4}$ | $5.9\times 10^{-7}$ |
| 1.0320 | $10^6$ | 0.259714 | $4.640\times 10^{-4}$ | $1.787\times 10^{-3}$ | 0.147474 | 0.68186 | $-1.3356\times 10^{-4}$ | $5.9\times 10^{-7}$ |
| 1.0340 | $10^6$ | 0.231673 | $4.508\times 10^{-4}$ | $1.946\times 10^{-3}$ | 0.142584 | 0.70029 | $-5.7453\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0350 | $10^6$ | 0.217995 | $4.420\times 10^{-4}$ | $2.028\times 10^{-3}$ | 0.139248 | 0.70928 | $-2.6706\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0355 | $10^6$ | 0.211308 | $4.372\times 10^{-4}$ | $2.069\times 10^{-3}$ | 0.137387 | 0.71368 | $-1.2872\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0358 | $10^6$ | 0.207358 | $4.343\times 10^{-4}$ | $2.094\times 10^{-3}$ | 0.136217 | 0.71627 | $-5.0693\times 10^{-6}$ | $5.9\times 10^{-7}$ |
| 1.0360 | $10^6$ | 0.204752 | $4.322\times 10^{-4}$ | $2.111\times 10^{-3}$ | 0.135415 | 0.71798 | $-6.9105\times 10^{-8}$ | $5.9\times 10^{-7}$ |
| 1.0365 | $10^6$ | 0.198347 | $4.271\times 10^{-4}$ | $2.153\times 10^{-3}$ | 0.133348 | 0.72219 | $+1.1028\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0370 | $10^6$ | 0.192107 | $4.219\times 10^{-4}$ | $2.196\times 10^{-3}$ | 0.131198 | 0.72628 | $+2.1762\times 10^{-5}$ | $5.8\times 10^{-7}$ |
| 1.0377 | $10^6$ | 0.183682 | $4.145\times 10^{-4}$ | $2.257\times 10^{-3}$ | 0.128085 | 0.73181 | $+3.5295\times 10^{-5}$ | $5.8\times 10^{-7}$ |
| 1.0390 ($L=320$) | $10^6$ | 0.169148 | $4.011\times 10^{-4}$ | $2.371\times 10^{-3}$ | 0.122139 | 0.74133 | $+5.7552\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0400 ($L=320$) | $10^6$ | 0.158950 | $3.912\times 10^{-4}$ | $2.461\times 10^{-3}$ | 0.117531 | 0.74801 | $+7.0705\times 10^{-5}$ | $5.9\times 10^{-7}$ |
| 1.0420 ($L=192$) | $2\times 10^5$ | 0.190293 | $5.065\times 10^{-4}$ | $2.662\times 10^{-3}$ | 0.130846 | 0.72616 | $+1.4244\times 10^{-4}$ | $5.6\times 10^{-7}$ |
| 1.0450 ($L=192$) | $2\times 10^5$ | 0.172265 | $5.087\times 10^{-4}$ | $2.953\times 10^{-3}$ | 0.123762 | 0.73776 | $+1.7806\times 10^{-4}$ | $5.6\times 10^{-7}$ |

Global checks across all 18 sweep trajectories ($L = 256$ for $T \le 1.0377$, $L = 320$ for $1.0390$–$1.0400$, $L = 192$ for $1.0420$–$1.0450$): $\max \Delta E_{\mathrm{step}} = +4.06\times 10^{-7}$, $\max |\mathrm{ID\text{-}1}| = 6.27\times 10^{-7}$, and $\min(\chi_{\mathrm{tot}} - \sqrt{(1-C_0^2)/3.5}) = +6.826\times 10^{-4} > 0$.

**Ultra-late $t = 2.0\times 10^6$ trajectories ($t_{\max,g} = 4\times 10^6, h_{\ln} = 0.030$):**
- $T = 1.0355$ ($L=320$): $C(2\times 10^6, 0) = 0.201277$, $E - E_{\mathrm{th}} = -1.48766\times 10^{-5}$, $\alpha_C(t)$ monotonically decreasing down to $0.06858$ at $t = 1.59\times 10^6$.
- $T = 1.0360$ ($L=320$ baseline): $C(2\times 10^6, 0) = 0.193626$, $E - E_{\mathrm{th}} = -2.56924\times 10^{-6} < 0$ (finest $L=384, h_{\ln}=0.025$ reference: $C(2\times 10^6, 0) = 0.194311$, $E - E_{\mathrm{th}} = -3.31206\times 10^{-6}$; full 5-config spread $7.85\times 10^{-7}$, see Sec. 2), $\alpha_C(t)$ monotonically decreasing down to $0.07938$.
- $T = 1.0377$ ($L=320$): $C(2\times 10^6, 0) = 0.168895$, $E - E_{\mathrm{th}} = +3.02169\times 10^{-5} > 0$, $\alpha_C(t)$ passes through a minimum $0.11915$ at $t_{\min} = 6.09\times 10^5$ and turns upward to $0.12184$ at $t = 1.59\times 10^6$.
- $T = 1.0400$ ($L=384$): $C(2\times 10^6, 0) = 0.140185$, $E - E_{\mathrm{th}} = +6.07906\times 10^{-5} > 0$, strictly monotone energy ($\max \Delta E_{\mathrm{step}} = -6.21\times 10^{-7} < 0$), $\alpha_C(t)$ passes through a minimum $0.14538$ at $t_{\min} = 7.46\times 10^4$ and surges to $0.18454$ at $t = 1.59\times 10^6$. At $t = 10^6$, comparing $L = 320$ and $L = 384$ gives $|\Delta C_0| = 5.27\times 10^{-5}$ and $|\Delta E| = 1.78\times 10^{-8}$.

### 4. Conditional Theorem 2 SLTM Sensitivity Table

At $t = 10^6$, treating $C(10^6, 0)$ as an upper proxy for a presumed positive plateau $q_0 > 0$:
- At $T = 1.0350\,T_{\mathrm{MCT}}$ ($C(10^6,0) = 0.217995$, $\chi_{\mathrm{tot}}(10^6) = 0.70928$, $E - E_{\mathrm{th}} = -2.671\times 10^{-5}$): $\chi_{\mathrm{crit}}(C_0) = 1.9746$ ($2.30\times$ above $6/7$); $q_{\min}(\chi_{\max}) = 0.416672, 0.371524, 0.323465, 0.271844, 0.215730$ for $\chi_{\max} = 6/7, 1.0, 1.2, 1.5, 2.0$.
- At $T = 1.0355\,T_{\mathrm{MCT}}$ ($L=320$, $C(10^6,0) = 0.211339$, $\chi_{\mathrm{tot}}(10^6) = 0.71366$, $E - E_{\mathrm{th}} = -1.290\times 10^{-5}$): $\chi_{\mathrm{crit}}(C_0) = 2.0519$ ($2.39\times$ above $6/7$); $q_{\min}(\chi_{\max}) = 0.416820, 0.371659, 0.323585, 0.271948, 0.215815$ for $\chi_{\max} = 6/7, 1.0, 1.2, 1.5, 2.0$.

Under the explicit conditions (C1)–(C3) ($\chi_\infty \le \chi_{\max} < \chi_{\mathrm{crit}}$, and in particular under the 1-RSB benchmark $\chi_\infty \le 6/7$), WLTM is excluded and SLTM is required.

### 5. Energy-Crossing Curve, Finite-Window Indicators, Citro $1.04$ Audit, and 17-Estimator Ensemble

- **Energy-crossing curve $T_{\mathrm{cross}}(t)$:** $1.011274$ ($10^2$), $1.021888$ ($10^3$), $1.030932$ ($10^4$), $1.033310$ ($3\times 10^4$), $1.034850$ ($10^5$), $1.035379$ ($2\times 10^5$), $1.035814$ ($5\times 10^5$), $1.036003\,T_{\mathrm{MCT}}$ ($10^6$).
- **Zero-curvature finite-window indicator $T_{\mathrm{sep}}$ ($\mathrm{d}\alpha_C/\mathrm{d}\ln t = 0$):** $1.043129$ ($[10^3, 10^4]$), $1.041267$ ($[10^4, 10^5]$), $1.039553$ ($[5\times 10^4, 2\times 10^5]$), $1.038604$ ($[10^5, 5\times 10^5]$), $1.037902\,T_{\mathrm{MCT}}$ ($[2\times 10^5, 10^6]$).
- **Sliding-window power-law audit at $T = 1.0400\,T_{\mathrm{MCT}}$ ($L = 384$, $t \le 2\times 10^6$, $C(t,0) = q_0 + A t^{-a}$):**

| Window $[t_1, t_2]$ | Width (decades) | $q_0$ (free fit) | $a$ | Notes |
|---|---:|---:|---:|---|
| $[10^3, 10^4]$ | 1.00 | $+0.030180 \pm 0.000776$ | 0.16654 | Entirely pre-turnaround ($t < t_{\min} = 7.46\times 10^4$) |
| $[10^3, 2\times 10^5]$ | 2.30 | $+0.030992 \pm 0.000486$ | 0.16658 | Explains our previous $t_{\max}=2\times 10^5$ intercept ($\approx 0.031$) |
| $[10^3, 10^6]$ | 3.00 | $+0.012360 \pm 0.001402$ | 0.15640 | Fixed $B=0.155$: $+0.009996$ ($L=320$ free: $+0.011659 \pm 0.001431$); matches Citro & RT $0.0114(18)$ |
| $[10^3, 2\times 10^6]$ | 3.30 | $-0.001572 \pm 0.002038$ | 0.14917 | Consistent with zero even when anchored at $t_1 = 10^3$ |
| $[10^4, 10^6]$ | 2.00 | $-0.023410 \pm 0.002690$ | 0.13413 | Turns clearly negative |
| $[5\times 10^4, 10^6]$ | 1.30 | $-0.087768 \pm 0.004671$ | 0.10436 | $> 1$ decade, strongly negative |
| $[10^5, 10^6]$ | 1.00 | $-0.136633 \pm 0.006284$ | 0.08868 | Full decade strictly past $t_{\min}$ |
| $[10^5, 2\times 10^6]$ | 1.30 | $-0.232799 \pm 0.012754$ | 0.06870 | $1.30$ decades strictly past $t_{\min}$ |
| $[2\times 10^5, 2\times 10^6]$ | 1.00 | $-0.412103 \pm 0.024758$ | 0.04749 | Full decade well past $t_{\min}$ |

- **Complete 17-estimator critical-regime ensemble ($t \le 10^6$, upper cutoff $T_{\max} = 1.0355\,T_{\mathrm{MCT}}$):**
  Extrapolated $[10^5, 10^6]$ plateaus: $(T, q_0, E_{\mathrm{th}} - E_\infty) =$ $(1.001, 0.65867, 5.227\times 10^{-3})$, $(1.010, 0.54602, 2.746\times 10^{-3})$, $(1.020, 0.41969, 1.081\times 10^{-3})$, $(1.025, 0.35332, 5.722\times 10^{-4})$, $(1.030, 0.27947, 2.327\times 10^{-4})$, $(1.032, 0.24219, 1.381\times 10^{-4})$, $(1.034, 0.19397, 6.125\times 10^{-5})$, $(1.035, 0.16261, 3.105\times 10^{-5})$, $(1.0355, 0.14430, 1.828\times 10^{-5})$.

| # | Estimator | $T_{\mathrm{SEB}} / T_{\mathrm{MCT}}$ | Formal $1\sigma$ | Exponent |
|---:|---|---:|---:|---:|
| 1 | $T_{\mathrm{cross}}(t \ge 10^3)$ | 1.037256 | 0.000138 | $\psi = 2.53$ |
| 2 | $T_{\mathrm{cross}}(t \ge 3\times 10^3)$ | 1.036839 | 0.000064 | $\psi = 2.21$ |
| 3 | $T_{\mathrm{cross}}(t \ge 10^4)$ | 1.036590 | 0.000029 | $\psi = 1.96$ |
| 4 | $T_{\mathrm{cross}}(t \ge 3\times 10^4)$ | 1.036457 | 0.000013 | $\psi = 1.77$ |
| 5 | $T_{\mathrm{cross}}(t \ge 10^5)$ | 1.036373 | 0.000006 | $\psi = 1.61$ |
| 6 | $q_0([1.020, 1.0355],\, t \ge 10^5)$ | 1.037260 | 0.000149 | $\eta = 0.464$ |
| 7 | $\Delta E([1.020, 1.0355],\, t \ge 10^5)$ | 1.036973 | 0.000128 | $\nu = 1.644$ |
| 8 | $q_0([1.025, 1.0355],\, t \ge 10^5)$ | 1.037027 | 0.000028 | $\eta = 0.435$ |
| 9 | $\Delta E([1.025, 1.0355],\, t \ge 10^5)$ | 1.036815 | 0.000093 | $\nu = 1.555$ |
| 10 | $q_0([1.030, 1.0355],\, t \ge 10^5)$ | 1.037017 | 0.000061 | $\eta = 0.433$ |
| 11 | $\Delta E([1.030, 1.0355],\, t \ge 10^5)$ | 1.036644 | 0.000022 | $\nu = 1.444$ |
| 12 | $q_0([1.020, 1.0355],\, t \ge 2\times 10^5)$ | 1.037232 | 0.000187 | $\eta = 0.453$ |
| 13 | $\Delta E([1.020, 1.0355],\, t \ge 2\times 10^5)$ | 1.037381 | 0.000150 | $\nu = 1.735$ |
| 14 | $q_0([1.025, 1.0355],\, t \ge 2\times 10^5)$ | 1.036945 | 0.000044 | $\eta = 0.417$ |
| 15 | $\Delta E([1.025, 1.0355],\, t \ge 2\times 10^5)$ | 1.037201 | 0.000132 | $\nu = 1.646$ |
| 16 | $q_0([1.030, 1.0355],\, t \ge 2\times 10^5)$ | 1.036853 | 0.000041 | $\eta = 0.404$ |
| 17 | $\Delta E([1.030, 1.0355],\, t \ge 2\times 10^5)$ | 1.036952 | 0.000088 | $\nu = 1.506$ |

- **Stated combination rule:** Applying $T_{\mathrm{lo}} = \min_{k=1}^{17}(T_k - \sigma_k) - \delta T_{\mathrm{num}}$ and $T_{\mathrm{hi}} = \max_{k=1}^{17}(T_k + \sigma_k) + \delta T_{\mathrm{num}}$ with $\delta T_{\mathrm{num}} = 5.0\times 10^{-5}$ gives $[T_{\mathrm{lo}}, T_{\mathrm{hi}}] = [1.036317, 1.037581]$, i.e., midpoint $1.036949 \pm 0.000632$ (rounded outward to $1.03695 \pm 0.00064$).
- **Pre-asymptotic window bias diagnostic:** Fitting instead far below criticality on $[1.010, 1.032]$ (the pre-asymptotic window used in our earlier $t \le 2\times 10^5$ submission, excluded here by the critical-regime criterion $T_{\max} \ge 1.035$) yields $1.04176 \pm 0.00110$ ($\eta = 0.682$) for $q_0$ and $1.04005 \pm 0.00047$ ($\nu = 2.260$) for $\Delta E$, illustrating why omitting $T \in [1.034, 1.0355]$ systematically biases single-power-law fits upward past $1.0400\,T_{\mathrm{MCT}}$.

## Sources

All sources below were downloaded and inspected directly:
1. G. Folena, S. Franz, and F. Ricci-Tersenghi, *Rethinking mean-field glassy dynamics and its relation with the energy landscape: the awkward case of the spherical mixed $p$-spin model*, Phys. Rev. X **10**, 031045 (2020), [arXiv:1903.01421](https://arxiv.org/abs/1903.01421), DOI: `10.1103/PhysRevX.10.031045` — exact model constants, Appendix C statement of (ID-1), Appendix D 1-RSB Franz–Parisi equations ($T_0 \approx 0.9975\,T_{\mathrm{MCT}}$), and Appendix E semi-empirical closure $T_{\mathrm{onset}} = 7\sqrt{22}/36 \approx 1.132717\,T_{\mathrm{MCT}}$.
2. G. Folena and F. Zamponi, *On weak ergodicity breaking in mean-field spin glasses*, SciPost Phys. **15**, 109 (2023), [arXiv:2303.00026](https://arxiv.org/abs/2303.00026), DOI: `10.21468/SciPostPhys.15.3.109` — $T_0 = \infty$ quench aging dynamics across $(2+s)$ and $(3+s)$ mixtures.
3. J. Lang, S. Sachdev, and S. Diehl, *Numerical renormalization of glassy dynamics*, Phys. Rev. Lett. **135**, 247101 (2025), [arXiv:2504.06849](https://arxiv.org/abs/2504.06849), DOI: `10.1103/z64g-nqs6` — explicit SSPRK(10,4) $\theta$-ray DMFE integration to $t = 10^6$, reporting $T_{\mathrm{SEB}} = 1.0377(2)\,T_{\mathrm{MCT}}$, $\eta = 0.49(2)$, and $\nu = 1.95(5)$.
4. V. Citro and F. Ricci-Tersenghi, *Strong ergodicity breaking in dynamical mean-field equations for mixed $p$-spin glasses*, Phys. Rev. Lett. **135**, 247102 (2025), [arXiv:2504.12367](https://arxiv.org/abs/2504.12367), DOI: `10.1103/lvmp-pydk` — integrated-response DMFE solver to $t \sim 10^6$, $T = 1.001\,T_{\mathrm{MCT}}$ SEB ($C(\infty,0) \approx 0.658$, $R(t,0) \approx 10^{-4}$), and Appendix B $T = 1.04\,T_{\mathrm{MCT}}$ fit $C(\infty,0) = 0.0114(18)$ ($B = 0.155$, $t \ge 10^3$).
5. J. Lang, V. Citro, L. Leuzzi, and F. Ricci-Tersenghi, *DYNAMITE: A high-performance framework for solving Dynamical Mean-Field Equations*, [arXiv:2604.06309](https://arxiv.org/abs/2604.06309) (2026) — CPU/GPU explicit $\theta$-ray solver benchmarks up to $t = O(10^7)$ without extracting $T_{\mathrm{SEB}}$.
6. J. Lang, V. Citro, L. Leuzzi, and F. Ricci-Tersenghi, *Aging Phase Diagram and Exact Asymptotic Energies of Mixed Spherical Spin Glasses*, [arXiv:2608.20623](https://arxiv.org/abs/2608.20623) (2026) — classifies $T_0 = \infty$ asymptotic aging energies under ultrametricity, local equilibration, and maximum-energy selection (1-RSB $E_\infty = -71/42$ for $(3+4)$) and explicitly notes that finite-temperature initial conditions remain open.
7. QingyunQian, *Solution: Critical temperature $T_{\mathrm{SEB}}/T_{\mathrm{MCT}} = 1.03645 \pm 0.00025$ in the spherical $(3+4)$-spin glass*, Physics Commons [Issue #12925](https://github.com/OpenRSI-Foundation/physics-commons/issues/12925) (accepted 2026-12-30) — prior accepted C++17 implicit BDF2 submission ($L = 513$, $t \le 3.195\times 10^7$).

## Comparison with known results

| Study / Submission | $T_{\mathrm{SEB}} / T_{\mathrm{MCT}}$ | Comparison with This Work |
|---|---|---|
| Folena, Franz & Ricci-Tersenghi (PRX 2020, `1903.01421`, App. E) | $\approx 1.1327$ | Semi-empirical 1-RSB closure. Ruled out numerically by both our $t \le 2\times 10^6$ DMFE trajectories and our 17-estimator estimate; their exact App. D 1-RSB Franz–Parisi equations already lose solutions above $0.9975\,T_{\mathrm{MCT}}$. |
| Lang, Sachdev & Diehl (PRL 2025, `2504.06849`) | $1.0377 \pm 0.0002$ | Explicit SSPRK(10,4) to $t = 10^6$. Lies just above our entire 17-estimator envelope $[1.036317, 1.037581]$, and our $L = 320, t = 2\times 10^6$ run directly at $T = 1.0377\,T_{\mathrm{MCT}}$ shows $\alpha_C(t)$ turning upward past $t_{\min} = 6.09\times 10^5$ ($0.11915 \to 0.12184$) with $E(2\times 10^6) - E_{\mathrm{th}} = +3.02\times 10^{-5}$, indicating that their $t = 10^6$ extrapolation overestimated $T_{\mathrm{SEB}}$ and underestimated systematic drift. |
| Citro & Ricci-Tersenghi (PRL 2025, `2504.12367`, App. B) | $C(\infty,0) = 0.0114(18)$ at $1.04$ | Our $1.001\,T_{\mathrm{MCT}}$ plateau ($0.6587$, $R_0 \approx 8.5\times 10^{-5}$) matches theirs ($0.658$, $\approx 10^{-4}$). At $1.0400\,T_{\mathrm{MCT}}$, our $[10^3, 10^6]$ fit ($+0.0124(14)$ free, $+0.0100$ at $B=0.155$) directly reproduces theirs, while five $\ge 1$-decade post-turnaround windows ($t_{\min} = 7.46\times 10^4$, $t \le 2\times 10^6$) yield strongly negative intercepts ($-0.023$ to $-0.412$), providing finite-time numerical evidence (not a proof) that the $[10^3, 10^6]$ intercept is a pre-turnaround transient. |
| Lang, Citro, Leuzzi & Ricci-Tersenghi (`2604.06309`, `2608.20623`) | No $T_{\mathrm{SEB}}$ extracted | `2604.06309` benchmarks explicit GPU solvers; `2608.20623` establishes $E_\infty = -71/42$ for $T_0 = \infty$ under ansatz assumptions and leaves finite-$T$ initial states open (the exact reason our energy-crossing lower threshold is stated conditionally on Assumption A1). |
| Physics Commons Issue #12925 (`QingyunQian`, accepted 2026-12-30) | $1.03645 \pm 0.00025$ ($[1.03620, 1.03670]$) | Custom C++17 implicit BDF2 solver ($L = 513$, $t \le 3.195\times 10^7$). Fully consistent with our pure-Python/NumPy/SciPy envelope $[1.036317, 1.037581]$; our latest-time estimators $T_{\mathrm{cross}}(t \ge 10^5) = 1.036373(6)$ and $\Delta E([1.030, 1.0355], t \ge 10^5) = 1.036644(22)$, our audited $T = 1.0360$ crossing ($-2.57\times 10^{-6}$ baseline / $-3.31\times 10^{-6}$ finest reference at $2\times 10^6$, 5-config spread $7.85\times 10^{-7}$), and our $T = 1.0377$ and $1.0400$ turnarounds independently corroborate #12925 with a completely different pure-Python BDF3 + Right-Dyson solver. |
| **This work (PC-005691, revised)** | **$1.03695 \pm 0.00064$ ($[1.036317, 1.037581]$)** | Pure-Python/NumPy/SciPy hybrid BDF3 + Right-Dyson solver reaching $t = 10^6$–$2\times 10^6$ ($L \le 384$) in $95.2\,\mathrm{s}$; dedicated multi-knob convergence audits at both $1.0355$ (7-config) and $1.0360, t = 2\times 10^6$ (5-config); explicit 17-estimator envelope rule; direct reproduction and $>1$-decade post-turnaround audit of Citro & RT at $1.0400$; exact Volterra proof of (ID-1)/(ID-2) and conditional SLTM gap analysis with $\chi_{\max}$ sensitivity. |
