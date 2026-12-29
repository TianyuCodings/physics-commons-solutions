## Result

We establish six analytical and high-precision spectral results directly from the coupled $s=-2$ Kerr–AdS$_4$ Teukolsky equations with reflecting (Dias–Santos) boundary conditions and four-dimensional vacuum Einstein–AdS$_4$ thermodynamics (units $L=1$, scaled charges $\epsilon = GE$, $j = GJ$, $s = GS/\pi$, twist $\tau = \epsilon - |j|$, $\Xi = 1 - a^2$):

1. **Exact Large-$m$ Eikonal/WKB Theory of the Coupled $s=-2$ Kerr–AdS$_4$ Teukolsky Equations (Proved Asymptotic Formulas + Numerical Verification):**
   - For $k = \ell - |m| = O(1)$ and $w = \omega/m$, the Kerr–AdS$_4$ spin-weighted spheroidal eigenvalue obeys $\lambda_{\ell m}(\omega) = (m - a\omega)^2 + (2k+1)\,m\sqrt{\Xi(1-a^2 w^2)} + O(1)$, and the radial eikonal potential collapses identically (canceling its $r^0$ term) to $\mathcal{Q}(r;w) = r[\Xi(w^2-1)r^3 - \Xi(1-a^2 w^2)r + 2M(1-aw)^2]$.
   - On $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $w=1$), the exact WKB tunneling exponent is the single integral $b_{\rm core}(a)$ with exact asymptotics $b_{\rm core}(a) = \ln(16/a) + O(\sqrt{a})$ ($a\to 0^+$) and $b_{\rm core}(a) = C_1(1-a) + O((1-a)^2)$ ($a\to 1^-$), where $C_1 = 1.784491338744\dots$.
   - At extremality ($T_h \to 0^+$, $w = \Omega_{\rm ext}$), the forbidden barrier collapses into the $O(T_h)$ near-horizon (NHEK–AdS$_4$) throat, yielding the exact closed-form exponent
     $$b_{\rm ext}(r_+) = \lim_{T_h\to 0^+} b(r_+, a; \Omega_H) = \frac{\pi(1 - 3r_+^2)\sqrt{1-r_+^2}}{2\sqrt{1+3r_+^2} + \sqrt{3}(1+r_+^2)}, \qquad 0 < r_+ < \frac{1}{\sqrt{3}},$$
     recovering the flat-space NHEK exponent $\pi(2-\sqrt{3})\approx 0.841787$ as $r_+\to 0^+$.

2. **Radial-Overtone Exponential Dominance at Fixed $\Omega_H L > 1$ (Analytical Prediction + Exact $s=-2$ Teukolsky Verification):**
   - Because $b(r_+, a; w)$ is strictly decreasing in $w \in [1, \Omega_H]$, at fixed $\Omega_H L > 1$ and large $m$ the fastest-growing superradiant mode at azimuthal number $m$ is **not** the $p=0$ fundamental mode ($\operatorname{Im}\omega_{m,0} \sim e^{-m b(r_+,a;1)}$), but a high radial overtone $p_*(m)\propto m$ near $w \to \Omega_H^-$ decaying with the strictly smaller exponent $b(r_+,a;\Omega_H) < b(r_+,a;1)$. Verified via exact $s=-2$ Teukolsky calculations at $(r_+=0.45, a=0.55)$ up to $m=20$ (with $N_z=60,80,100$ grid convergence): at $m=20$, $p_*=5$ grows $32{,}399\times$ faster than $p=0$, and its empirical decay slope tracks $b(\Omega_H)=0.3908$ rather than $b(1)=1.0947$. As $\Omega_H \to 1^+$ late in the cascade, the overtone window closes and $p=0$ governs the linear-WKB cascade rate $m_{\max}(t) \simeq b_{\rm core}^{-1}(a_{\rm GG})\ln t$.

3. **Exact Mapping of the Large-BH Spectral Instability Gap $m_{\rm gap}(R_+)$ Across Both Sectors and Super-Exponential Metastability (Exact $s=-2$ Teukolsky Spectrum + Asymptotic Scaling):**
   - Extending Cardoso et al. (`arXiv:1312.5323`) beyond $m\le 5$ up to $m=22$ (scalar), $m=37$ (vector), and $R_+/L = 5.0$, we locate the exact $m=2/3$ scalar onset crossing at $(R_+/L = 0.456051, \Omega_H L = 1.231951)$ and establish that the $m=2$ scalar onset obeys $\Omega_h^{\rm OC}(R_+, 2) - 1 \simeq c_2(1-a)^3 \simeq c_2 R_+^{-6}$ ($c_2 \approx 0.375$, with converged $d/(1-a)^3 = 0.37694$ at $R_+=5.0$), while intermediate $m$ rise before approaching $1 + 1/m + O(m^{-3/2})$ at large $m$.
   - This creates a **wide completely damped spectral gap across both gravitational sectors** separating the unstable $m=2$ scalar mode from the high-$m$ superradiant band—verified directly at $(R_+=1.00, \Omega_H=1.050)$ where scalar $m=2$ is unstable ($+5.398\times 10^{-4}i$), all 15 scalar modes $m=3,\dots,17$ are damped before scalar instability resumes at $m=18$ ($+2.761\times 10^{-11}i$, peaking at $m=19$ with $+3.913\times 10^{-11}i$), and all vector $p=0$ modes through $m=36$ are also damped (crossing vector onset only at $m=37$). At $\Omega_H = \Omega_h^{\rm OC}(R_+, 2)$, exact scalar gap edges are $m_{\rm gap} = 5, 10, 20$ at $R_+ = 0.6, 0.8, 1.0$, scaling asymptotically as $m_{\rm gap}(R_+) \simeq c_2^{-1} R_+^6$ and $m_{\rm gap}(R_+)\,b_{\rm core}(R_+) \simeq (C_1/c_2) R_+^4 \approx 4.76\,R_+^4$, so large black holes near $\Omega_h^{\rm OC}(R_+, 2)$ lock into super-exponentially metastable ($\tau_{\rm gap} \sim \exp(O(R_+^4))$) $m=2$ black resonators unless seeds directly excite $m \ge m_{\rm gap}$.

4. **Analytic Multi-Black-Hole No-Fragmentation Inequality, Finite-$(E,J)$ Non-Interacting Hair Dominance, and Exact Microcanonical Hessian Jump / $C_J$ Sign Flip (Proved Theorems 1–2, Building on a Closed-Form Reformulation of Kim et al. `arXiv:2305.08922` Sec. 3.2):**
   - Eliminating $a$ from the $\Omega_H L = 1$ relations of Kim et al. (`arXiv:2305.08922`, Sec. 2.7 & Sec. 3.2) yields an explicit closed-form version of their microcanonical entropy maximization (Proposition 1): $s_{\rm GG}(\tau) = \frac{1}{2}(\sqrt{1 + 16\tau^2} - 1)$ satisfies the elementary sum-of-squares identity
     $$4\tau^2 - s(s+1) = \frac{(r_+^2 + a^2)(1 + r_+^2)}{r_+^2(1 - |a|)^2(1 + |a|)^4}\,(r_+^2 - |a|)^2 \ge 0 \iff s_{\rm BH}(\epsilon, j) \le s_{\rm GG}(\epsilon - |j|),$$
     with equality iff $|\Omega_H|L = 1$, while a physical Grey Galaxy with positive gas energy $\Delta\epsilon_{\rm gas} = \epsilon - \epsilon_{\rm SR}(a_{\rm GG}(\tau)) > 0$ exists iff $|j| < \epsilon < \epsilon_{\rm SR}(|j|)$ (i.e., $\Omega_H L > 1$ or the sub-extremal Kerr-less wedge).
   - **Theorem 1 (Analytic Multi-Black-Hole No-Fragmentation & Finite-$(E,J)$ Non-Interacting Hair Dominance):** Because $s_{\rm GG}(0)=0$, $s_{\rm GG}'(\tau) > 0$, and $s_{\rm GG}''(\tau) = 8(1+16\tau^2)^{-3/2} > 0$, $s_{\rm GG}$ is strictly superadditive on $(0,\infty)$. Hence, within the leading-$O(G^{-1})$ non-interacting mixture approximation, **no** multi-black-hole configuration ($k \ge 2$ Kerr–AdS$_4$ black holes of arbitrary finite masses and aligned or anti-aligned spins) plus exterior hair/gas satisfying $\epsilon_{\rm ext} \ge |j_{\rm ext}|$ can match or exceed the Grey Galaxy entropy:
     $$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) < s_{\rm GG}(\epsilon - |j|).$$
     Likewise, any single Kerr–AdS$_4$ core plus non-interacting exterior hair with strict $\epsilon_{\rm ext} > |j_{\rm ext}|$ (including finite-$m$ non-interacting black-resonator/multi-oscillating mixtures and, via Niehoff–Santos–Way `arXiv:1510.00709`, any smooth horizonless vacuum configuration) satisfies $s_{\rm BH}(\epsilon_1, j_1) < s_{\rm GG}(\epsilon - |j|)$ for **all finite $(E, J)$** (including the sub-extremal wedge), extending the small-charge ($a\ll 1$) check of `arXiv:2305.08922` Sec. 6.2 and replacing the sampled grid check of Sec. 6.3 with an unconditional analytic proof. We also show that the stronger stationary inequality Eq. (6.11) of `arXiv:2305.08922` fails in the large-BH $\Omega_H L < 1$ regime (by up to $2^{1/3}\approx 1.26$) while holding across all $6{,}567$ sampled legal pairs in the $\Omega_H L \ge 1$ region.
   - **Theorem 2 (Exact Microcanonical Second-Order Phase Transition & Heat-Capacity Sign Flip on $\Omega_H L = 1$):** Across $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $a\in(0,1)$), the microcanonical envelope $s_{\max}(\epsilon, j)$ is $C^1$ with exact fixed-$j$ second derivatives
     $$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)(1 - 11a - 5a^2 - a^3)}{(1+a)^3}, \qquad \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)^3}{(1+a)^3},$$
     exhibiting a strictly positive finite jump $\Delta(\partial_\epsilon^2 s)_j = \frac{8a(1-a)(3+a)^2}{(1+a)^3} > 0$ for all $a\in(0,1)$. For all $a > a_c = 0.087378025384\dots$ (unique positive root of $a^3+5a^2+11a-1=0$, $R_{+,c}=0.309425\dots$), the fixed-$J$ specific heat jumps discontinuously from $C_J^{\rm BH} > 0$ ($\Omega_H L < 1$) to $C_J^{\rm GG} < 0$ ($\Omega_H L > 1$).

5. **Exact Pure-Gravity Chiral Gas Distribution $F_\beta(\alpha)$ and Heuristic, Convention-Dependent Grey Galaxy Timescale Estimates:**
   - For pure 4D Einstein gravity (`arXiv:2305.08922`, Sec. 3.1, Eqs. 3.9 & 3.11), the graviton partition constant simplifies identically to $C_{\rm grav}(\beta) = C_1(\beta)+C_2(\beta) = -\sum_{k=1}^\infty [4k^2\sinh^2(k\beta/2)]^{-1}$, and the exact cumulative fraction of equilibrium gas energy carried by modes $\ell \le \alpha\,\ell_*$ (where $\ell_* = [\beta(1-\omega)]^{-1} = G^{-1/2}\sqrt{\Delta\epsilon_{\rm gas}/|C_{\rm grav}(\beta_{\rm SR})|}$) is
     $$F_\beta(\alpha) = 1 - \frac{1}{|C_{\rm grav}(\beta)|}\sum_{k=1}^\infty \frac{e^{-k\beta}(1+k\alpha)e^{-k\alpha}}{k^2(1-e^{-k\beta})^2}.$$
   - Because the energy per mode behaves roughly as $u e^{-u}$ ($u = \ell/\ell_*$), **only $F_{2\pi}(1) = 26.44\%$** ($26.57\%$ for Chesler's BH; $1-2e^{-1} = 26.42\%$ for the leading $k=1$ term) of the gas energy resides at $\ell \le \ell_*$. Under the idealized linear-WKB tunneling heuristic $t(\ell)\sim \exp(b_{\rm core}(a_{\rm GG})\,\ell)$, the timescale to populate a gas energy fraction $q \in (0, 1)$ is the **heuristic, convention-dependent estimate** $t_q \sim \exp(\alpha_q(\beta_{\rm SR})\,C_{\rm GG}^{(1)}(\epsilon,j)/\sqrt{G})$ where $C_{\rm GG}^{(1)}(\epsilon,j) \equiv b_{\rm core}(a_{\rm GG})\sqrt{\Delta\epsilon_{\rm gas}/|C_{\rm grav}(\beta_{\rm SR})|}$ is the unit-scale ($\alpha=1$) exponent ($4.147434$ for Chesler's BH; finite Kerr–AdS$_4$ parameter-space supremum $C_{\rm GG}^{(1),\rm sup} = C_1\sqrt{(3\sqrt{3}-4)/(8|C_{\rm grav}(2\pi)|)} = 15.9340519308\dots$ along the extremal curve as $a_{\rm ext}\to 1^-$). Requiring $q = 50\%, 90\%, 99\%$ of the gas energy multiplies the exponent by $\alpha_q(2\pi) = 1.6778, 3.8892, 6.6378$ (giving $6.940, 16.110, 27.511$ for Chesler's BH and Kerr–AdS$_4$ suprema $26.735, 61.970, 105.767$), diverging as $\ln\frac{1}{1-q}$ as $q\to 1^-$. We emphasize that these are heuristic, convention-dependent scaling estimates—not an exact equilibration exponent or a universal upper bound on dynamical equilibration time.

6. **Effective-Core $s=-2$ Teukolsky Modeling of Chesler's (`arXiv:2109.06901`) Apparent Plateau (Plausible Qualitative Explanation Only):**
   - Conserving $\epsilon - \Omega_{\rm hair} j$ from Chesler's initial Kerr–AdS$_4$ black hole ($M=0.2375, a=0.2177$):
     - At Stage 1/2 ($\Omega_{222} = 1.68 \pm 0.005$), the non-interacting effective core $(r_+=0.294504, a=0.189732)$ gives linear scalar $(1,2,2)$ mode $\omega_{122} = 2.562937 + 2.255\times 10^{-3}i$ (rounding band $[2.236, 2.274]\times 10^{-3}$), compatible with Chesler's secondary growth $\sim e^{0.0022v}$.
     - At Stage 2/3 ($\Omega_{122} = 1.29 \pm 0.005$), the effective core $(r_+=0.331052, a=0.155540)$ gives a horizon area increase of $+11.05\%$ (band $[+10.94\%, +11.17\%]$, consistent with Chesler's $+11\%$ at $v=3000$), damps all vector modes $m=2,\dots,6$ (first unstable vector mode is $m=7$, $\operatorname{Im}\omega = +1.60\times 10^{-10}$), and leaves **scalar $(1,3,3)$** as the fastest remaining linear instability of the core: $\omega_{133} = 3.770722 + 1.062\times 10^{-5}i$ (band $[9.16\times 10^{-6}, 1.20\times 10^{-5}]$ across $\Omega_{122} = 1.29 \pm 0.005$, e-folding time $\tau_{133} \in [8.30\times 10^4 L, 1.09\times 10^5 L] \approx 27.1\text{--}35.7\,v_{\max}$).
   - **Explicit caveats (why this is only a plausible explanation, not a quantitative resolution):** Chesler (`arXiv:2109.06901`, Sec. IV) explicitly notes that his observed late-time drift $\partial_v\log|\mathcal{F}^{133}| \sim +7\times 10^{-6}$ (at two-digit $\Omega_{133}=1.27$) and hair decay $\sim -1.9\times 10^{-5}$ *"lie at the threshold of fidelity of our current numerical simulations"* and *"change significantly"* at $15\%$ reduced resolution. Furthermore, a naive linear-shift rescaling $\operatorname{Im}\omega \propto \Omega_H - \Omega_{133}$ depends on a small difference of two-digit frequencies: varying $\Omega_{133} = 1.27 \pm 0.005$ at fixed $\Omega_{122}=1.29$ spreads the rescaled rate $6.42\times 10^{-6}$ over $[4.82\times 10^{-6}, 8.03\times 10^{-6}]$, and varying both $\Omega_{122}=1.29\pm 0.005$ and $\Omega_{133}=1.27\pm 0.005$ spreads it over $[3.26\times 10^{-6}, 9.48\times 10^{-6}]$ (in addition to neglected nonlinear resonator backreaction). Thus our effective-core spectrum offers a **possible qualitative / order-of-magnitude explanation** of the $v=3060L$ plateau as a finite-time timescale bottleneck rather than a confirmed quantitative match.

## Claim

partial result

## Which open part

PC-001683 asks for the nonlinear late-time behavior of perturbed $\Omega_H L > 1$ Kerr–AdS$_4$ black holes in 4D vacuum Einstein gravity with reflecting boundary conditions, whether successive stages of superradiant growth excite unbounded azimuthal numbers $m$ (as diagnosed by boundary stress tensor harmonics), and how the behavior depends on the initial black hole and seed perturbations.

**What we settle or advance quantitatively:**
1. **Exact large-$m$ superradiant WKB spectrum and radial-overtone hierarchy** (open in `arXiv:1208.5772`, `arXiv:2305.08922` Sec. 1.5 fn. 14, and `arXiv:2502.01723` Sec. 2.1): We derive the exact large-$m$ eikonal/WKB tunneling exponents $b(r_+,a;w)$, $b_{\rm core}(a)$, and closed-form extremal NHEK–AdS$_4$ limit $b_{\rm ext}(r_+)$ for the coupled $s=-2$ Kerr–AdS$_4$ Teukolsky equations, establish and verify radial-overtone exponential dominance ($p_*(m)\propto m$ beating $p=0$ by $>3\times 10^4$ at $m=20$) whenever $\Omega_H L > 1$ is fixed, compute the exact cumulative pure-gravity chiral gas distribution $F_\beta(\alpha)$, and give explicit quantile-parameterized heuristic linear-WKB timescale estimates for Grey Galaxy formation.
2. **Dependence on initial black hole $(R_+/L, \Omega_H L)$ and seed perturbations, plus effective-core modeling of Chesler's (`arXiv:2109.06901`) apparent plateau:** Extending `arXiv:1312.5323` up to $m=22$ (scalar), $m=37$ (vector), and $R_+/L=5.0$, we uncover the sharp qualitative dichotomy between small black holes ($R_+ < 0.456 L$, adjacent step-by-step cascade $m=2\to 3\to 4\dots$) and large black holes ($R_+ > 0.456 L$, wide damped spectral gap $3\le m < m_{\rm gap}(R_+)$ in both scalar and vector sectors, scaling as $m_{\rm gap}\simeq c_2^{-1} R_+^6$ with quartic tunneling action $m_{\rm gap} b_{\rm core} \approx 4.76\,R_+^4$, producing super-exponentially long-lived metastable $m=2$ black resonators unless seeds populate $m \ge m_{\rm gap}$). We also show via effective-core Teukolsky modeling that a slow linear Stage-3 scalar $(1,3,3)$ instability ($\tau_{133} \sim 10^5 L \approx 27\text{--}36\,v_{\max}$, with all vector modes $m \le 6$ damped) provides a plausible qualitative explanation for the apparent $v=3060L$ plateau in Chesler (`arXiv:2109.06901`).
3. **Thermodynamic phase space & multi-black-hole / phase-transition structure** (open in `arXiv:1505.04793` Outlook and `arXiv:2305.08922` Secs. 6.2–6.3): Building on an explicit closed-form algebraic reformulation of the microcanonical entropy maximization of Kim et al. (`arXiv:2305.08922`, Sec. 3.2), we rigorously prove within the leading-$O(G^{-1})$ non-interacting mixture model that no multi-black-hole configuration ($k \ge 2$) of arbitrary finite masses/spins plus exterior hair/gas can match or exceed the Grey Galaxy entropy $s_{\rm GG}(\epsilon - |j|)$ (and extend the non-interacting single-BH plus strict hair inequality globally to all finite $(E, J)$), audit Eq. (6.11) of `arXiv:2305.08922`, and derive the exact microcanonical second-order phase transition Hessian jump and $C_J$ sign flip on $\Omega_H L = 1$.

**What remains genuinely open:** A rigorous global-in-time PDE theorem for the full nonlinear 3+1D vacuum Einstein–AdS$_4$ equations proving whether generic classical small perturbations cascade indefinitely to $m\to\infty$ as $t\to\infty$ (rather than arresting nonlinearly via mode coupling or forming a singular horizon/naked singularity), as well as a dynamical first-principles derivation (including nonlinear mode-mode scattering in the exterior disk) of the Grey Galaxy equilibration time and definitive high-resolution long-time numerical tests of Chesler's late-time plateau. Our dynamical results rely on linear $s=-2$ Teukolsky perturbation theory around Kerr–AdS$_4$, WKB asymptotics, and non-interacting effective-core thermodynamics, not a nonlinear global existence proof.

## Derivation

### 1. Coupled $s=-2$ Kerr–AdS$_4$ Teukolsky Equations and Exact Large-$m$ Eikonal/WKB Theory

In $L=1$ units with $a\in(-1,1)$, $\Xi = 1 - a^2$, outer horizon $r_+ > 0$, mass parameter $2M = (r_+^2+a^2)(1+r_+^2)/r_+$, and $\Delta_r(r) = (r^2+a^2)(1+r^2) - 2Mr$, linear gravitational perturbations ($s=-2$) of Kerr–AdS$_4$ in Boyer–Lindquist coordinates $(t, r, \theta=\arccos x, \phi)$ separate into the Chambers–Moss Teukolsky equations (`arXiv:1312.5323`, Eqs. 2.11–2.12, written in terms of the non-rotating boundary-frame frequency $\omega = \Xi\tilde\omega + ma$ and rescaled radial variable $R(r) = \Delta_r(r)\,R_{\tilde\omega\ell m}^{(-2)}(r)$):
$$\frac{\mathrm{d}}{\mathrm{d}x}\!\left(\Delta_x\frac{\mathrm{d}S}{\mathrm{d}x}\right) + \left[-\frac{(m-2x)^2 F}{1-x^2} - \frac{a^2(\omega+2ax)^2(1-x^2)}{F} + 2a(m-2x)(\omega+2ax) + 8a(\omega-ma)x + 6a^2 x^2 + \Delta_x'' + \lambda\right]S = 0, \tag{1}$$
$$\Delta_r^2\frac{\mathrm{d}}{\mathrm{d}r}\!\left(\Delta_r^{-1}\frac{\mathrm{d}R}{\mathrm{d}r}\right) + \left[\frac{K_r^2 - 2i\Delta_r' K_r}{\Delta_r} + 8i(ma-\omega)r + 6r^2 - \lambda\right]R = 0, \tag{2}$$
where $F = 1 - a^2 x^2$, $\Delta_x = (1-x^2)F$, and $K_r(r) = (ma-\omega)r^2 + a(m-a\omega) = -[(r^2+a^2)\omega - a(1+r^2)m]$. Reflecting global AdS$_4$ boundary conditions at $r\to\infty$ impose the two exact Dias–Santos Robin conditions (`arXiv:1302.1580`, `arXiv:1312.5323` Eqs. 2.20–2.22) parametrized by $\beta_{\rm s}$ (scalar/polar) and $\beta_{\rm v}$ (vector/axial).

#### Exact Equatorial Spin-Weighted Spheroidal Eigenvalue at Large $m$
Set $\omega = m w$ with $w = O(1)$ and $k = \ell - |m| = O(1)$ ($m \gg 1$). In (1), the $O(m^2)$ effective angular potential is
$$U_{\rm ang}(x) = \frac{F(x)}{1-x^2} + \frac{a^2 w^2(1-x^2)}{F(x)} - 2aw = \frac{[F(x) - aw(1-x^2)]^2}{\Delta_x(x)}.$$
At the equator $x=0$, $U_{\rm ang}(0) = (1-aw)^2$, $U_{\rm ang}'(0) = 0$, and expanding to $O(x^2)$ yields
$$U_{\rm ang}(x) = (1-aw)^2 + \Xi(1 - a^2 w^2)\,x^2 + O(x^4).$$
Provided $a^2 w^2 < 1$ (which holds throughout the entire superradiant band $1 \le w \le \Omega_H$ since $a\Omega_H = \frac{a^2(1+r_+^2)}{r_+^2+a^2} < 1$ for every $|a| < 1$), the equatorial minimum $x=0$ is strictly confining, and rescaling $x = \xi/\sqrt{m}$ reduces (1) to a harmonic oscillator of frequency $\sqrt{\Xi(1-a^2 w^2)}$:
$$\lambda_{\ell m}(\omega) = (m - a\omega)^2 + (2k+1)\,m\sqrt{\Xi(1-a^2 w^2)} + O(1), \qquad k = \ell - |m| = 0, 1, 2, \dots \tag{3}$$

#### Exact Collapsed Radial Eikonal Potential and WKB Tunneling Exponents
Inserting $\lambda_{\ell m} = m^2(1-aw)^2 + O(m)$ into the $O(m^2)$ radial potential of (2), the $r^0$ terms $a^2(1-aw)^2$ cancel identically:
$$\mathcal{Q}(r; w) \equiv \frac{K_r(r)^2}{m^2} - (1-aw)^2\Delta_r(r) = r\Big[\Xi(w^2 - 1)\,r^3 - \Xi(1 - a^2 w^2)\,r + 2M(1-aw)^2\Big]. \tag{4}$$
For $1 \le w \le \Omega_H$, $\mathcal{Q}(r;w) < 0$ defines the classically forbidden centrifugal barrier $r \in (r_B(w), r_A(w))$ separating the horizon/ergoregion from the asymptotic AdS$_4$ well ($r > r_A(w)$), with WKB tunneling exponent
$$b(r_+, a; w) = 2\int_{r_B(w)}^{r_A(w)} \frac{\sqrt{-\mathcal{Q}(r;w)}}{\Delta_r(r)}\,\mathrm{d}r, \qquad |\operatorname{Im}\omega_{\ell m p}| \sim \exp\!\big(-m\,b(r_+, a; w)\big). \tag{5}$$
Two exact analytical reductions follow directly from (4)–(5):

1. **Exact $w=1$ Turning Point and $\Omega_H L = 1$ Core Exponent $b_{\rm core}(a)$:**
   At $w = 1$, $\mathcal{Q}(r;1) = \Xi^2 r(r_B(1) - r)$ with $r_A(1) = \infty$ and inner turning point $r_B(1) = \frac{2M}{(1+a)^2}$, which obeys
   $$r_B(1) - r_+ = \frac{(r_+^2 - a)^2}{r_+(1+a)^2} \ge 0,$$
   touching the horizon $r_B(1) = r_+$ iff $\Omega_H L = 1$. On the $\Omega_H L = 1$ locus ($r_+ = \sqrt{a}$), $\Delta_r(r) = (r - \sqrt{a})[r^3 + \sqrt{a}\,r^2 + (1+a+a^2)r - a^{3/2}]$, so substituting $r = \sqrt{a} + t^2$ removes the integrable horizon square-root singularity and yields the exact single integral
   $$b_{\rm core}(a) = 4\Xi\int_0^\infty \frac{\sqrt{\sqrt{a} + t^2}}{(\sqrt{a}+t^2)^3 + \sqrt{a}(\sqrt{a}+t^2)^2 + (1+a+a^2)(\sqrt{a}+t^2) - a^{3/2}}\,\mathrm{d}t. \tag{6}$$
   - As $a\to 0^+$, splitting the integral at $a^{1/4} \ll t \ll 1$ gives $b_{\rm core}(a) = \ln(16/a) + O(\sqrt{a})$.
   - As $a\to 1^-$, $\Xi = 2(1-a) + O((1-a)^2)$ and the integrand approaches a finite limit at $a=1$, giving
     $$b_{\rm core}(a) = C_1(1-a) + O((1-a)^2), \qquad C_1 = 8\int_0^\infty \frac{\sqrt{1+t^2}}{t^6 + 4t^4 + 8t^2 + 4}\,\mathrm{d}t = 1.784491338744\dots \tag{7}$$

2. **Exact Closed-Form Extremal NHEK–AdS$_4$ Exponent $b_{\rm ext}(r_+)$:**
   At $w = \Omega_H$, $r_B(\Omega_H) = r_+$ identically because $K_r(r_+; \Omega_H) = \Delta_r(r_+) = 0$. Writing $r = r_+ + u$, $\mathcal{Q}(r; \Omega_H) = r\,c_3 u(u-u_A)(u-u_{\rm neg})$ with $c_3 = \Xi(\Omega_H^2-1)$ and $u_A = \frac{(1-a\Omega_H)^2}{3r_+^2 c_3}\Delta_r'(r_+) + O(\Delta_r'(r_+)^2) \to 0^+$ as $T_h\to 0^+$, while $\Delta_r(r_+ + u) = u[\Delta_r'(r_+) + (6r_+^2+1+a^2)u + O(u^2)]$. Thus the entire tunneling barrier collapses into the $O(T_h)$ near-horizon throat. Substituting $u = u_A\sin^2\theta$ and taking $\Delta_r'(r_+) \to 0^+$ yields the elementary integral $\int_0^{\pi/2}\frac{\cos^2\theta\,\mathrm{d}\theta}{1+\alpha\sin^2\theta} = \frac{\pi}{2}\frac{\sqrt{1+\alpha}-1}{\alpha}$ with $\alpha = \frac{(6r_+^2+1+a^2)(1-a\Omega_{\rm ext})^2}{3r_+^2 c_3} = \frac{1+6r_+^2-3r_+^4}{3(1+r_+^2)^2}$, whence $\sqrt{1+\alpha} = \frac{2\sqrt{1+3r_+^2}}{\sqrt{3}(1+r_+^2)}$. Simplifying via the extremality relation $a^2 = r_+^2\frac{1+3r_+^2}{1-r_+^2}$ gives the exact closed-form result
   $$b_{\rm ext}(r_+) \equiv \lim_{T_h\to 0^+} b(r_+, a; \Omega_H) = \frac{\pi(1 - 3r_+^2)\sqrt{1-r_+^2}}{2\sqrt{1+3r_+^2} + \sqrt{3}(1+r_+^2)}, \qquad 0 < r_+ < \frac{1}{\sqrt{3}}. \tag{8}$$
   As $r_+\to 0^+$, $b_{\rm ext}(0^+) = \pi(2-\sqrt{3}) \approx 0.8417872145$, reproducing the flat-space NHEK eikonal exponent; as $r_+\to (1/\sqrt{3})^-$ ($a_{\rm ext}\to 1^-$), $b_{\rm ext} = \frac{\pi(\sqrt{3}-\sqrt{2})}{2}(1-a_{\rm ext}) + O((1-a_{\rm ext})^2)$.

---

### 2. Radial-Overtone Dominance, Large-BH Spectral Gap, and Effective-Core Solver

#### Radial-Overtone Exponential Dominance
Differentiating $\mathcal{Q}(r;w)$ in (4) shows $\partial_w \mathcal{Q}(r;w) = 2\Xi w r^2(r^2+a^2) - 4Ma(1-aw)r > 0$ on $(r_B, r_A)$ for $w \in [1, \Omega_H]$, so the barrier integral $b(r_+,a;w)$ is **strictly decreasing** in $w \in [1, \Omega_H]$. Because radial overtones $p \ge 0$ have asymptotic AdS$_4$ frequencies $\omega_{m,p} \simeq m + \Delta_0 + 2p$, at any fixed $\Omega_H L > 1$ there are $O(m(\Omega_H-1))$ superradiant radial overtones with $1 < w_{m,p} < \Omega_H$. The dominant linear instability at fixed large $m$ therefore lies near the upper edge of the superradiant band ($p_*(m)\propto m$, $w_{m,p_*}\to\Omega_H^-$), decaying with exponent $b(r_+,a;\Omega_H)$ rather than $b(r_+,a;1)$ (which is $2.801\times$ larger at $(r_+=0.45, a=0.55)$). As the core spins down toward $\Omega_H L \to 1^+$ late in the cascade, the overtone band closes and only $p=0$ remains, giving linear-WKB cascade progression $m_{\max}(t)\simeq b_{\rm core}^{-1}(a_{\rm GG})\ln t$.

#### Pole-Cancelled Spectral Teukolsky Solver
We solve (1)–(2) with the exact Dias–Santos Robin conditions via pole-cancelled Chebyshev–Gauss–Lobatto collocation on $x\in[-1,1]$ and $z = r_+/r \in [0,1]$, writing $R(r) = (\Delta_r(r)/r)(1-z)^{1-i\varpi} q(z)$ with $\varpi = (\omega - m\Omega_H)/(4\pi T_h)$, performing exact analytic synthetic division of the $(1-z)$ horizon pole, and normalizing at the AdS boundary $q(0)=1$ to eliminate exponential barrier ill-conditioning at high $m$.

#### Large-BH Spectral Instability Gap $m_{\rm gap}(R_+)$ Across Both Sectors
Parametrizing Kerr–AdS$_4$ by horizon areal radius $R_+ = \sqrt{(r_+^2+a^2)/\Xi}$ and $\Omega_H$, the exact identity $a = R_+^2\Omega_H/(1+R_+^2)$ implies $1 - a \simeq (1+R_+^2)^{-1} \simeq R_+^{-2}$ as $\Omega_H \to 1^+$. Direct continuation of the exact $s=-2$ scalar onset curve $\Omega_h^{\rm OC}(R_+, m)$ locates the exact $m=2/3$ crossing at $R_+ = 0.456051$, $\Omega_H = 1.231951$, and extending to $R_+ = 5.0$ demonstrates that while $\Omega_h^{\rm OC}(R_+, m) - 1 \simeq 1/m + O(m^{-3/2})$ at large $m$, the $m=2$ hydrodynamic sound-mode onset drops much faster:
$$\Omega_h^{\rm OC}(R_+, m=2) - 1 = c_2(1-a)^3\big[1 + O(1-a)\big] \simeq c_2 R_+^{-6}, \qquad c_2 \approx 0.375. \tag{9}$$
For $R_+ > 0.456 L$, this creates a completely damped spectral gap $3 \le m < m_{\rm gap}(R_+)$ in the scalar sector right at $\Omega_H = \Omega_h^{\rm OC}(R_+, 2)$, with asymptotic gap width $m_{\rm gap}(R_+) \simeq c_2^{-1} R_+^6$ and tunneling action
$$m_{\rm gap}(R_+)\,b_{\rm core}(R_+) \simeq \frac{C_1}{c_2}\,R_+^4 \approx 4.76\,R_+^4 \qquad (R_+ \gg 1). \tag{10}$$
Moreover, because vector modes start at the higher AdS$_4$ normal-mode frequency $\omega_{\rm v}^{\rm AdS} = m + 2$ (onset $1 + 2/m$ as $R_+\to 0$) and their onset curves never cross (`arXiv:1312.5323`, Sec. 4), the vector sector is **also completely damped** throughout the scalar gap (verified directly at $R_+=1.00, \Omega_H=1.050$, where all $p=0$ vector modes $m=2,\dots,36$ have $\operatorname{Re}\omega/m > 1.050$ and only cross superradiant onset at $m=37$, where $\operatorname{Im}\omega \sim e^{-37 b} \sim 10^{-19}$ lies below double-precision noise).

---

### 3. Thermodynamics: Closed-Form Reformulation of Kim et al. Sec. 3.2 and Analytic Theorems 1–2

In scaled variables (`arXiv:2305.08922`, Sec. 2), a regular Kerr–AdS$_4$ black hole ($|a| < 1$, $r_+ > 0$, $T_h \ge 0$) has
$$\epsilon = GE = \frac{M}{\Xi^2}, \qquad j = GJ = \frac{Ma}{\Xi^2} = a\epsilon, \qquad s = \frac{GS}{\pi} = \frac{r_+^2 + a^2}{\Xi}, \qquad \Omega_H = \frac{a(1+r_+^2)}{r_+^2+a^2},$$
with $T_h = \frac{3r_+^4 + (1+a^2)r_+^2 - a^2}{4\pi r_+(r_+^2+a^2)} \ge 0$, first law $\pi\,\mathrm{d}s = \beta(\mathrm{d}\epsilon - \Omega_H\,\mathrm{d}j)$ ($\beta = 1/T_h$), and twist $\tau \equiv \epsilon - |j| = \frac{M}{(1-|a|)(1+|a|)^2} > 0$.

#### Proposition 1 (Explicit Closed-Form Reformulation of Kim et al. `arXiv:2305.08922`, Sec. 3.2)
Kim et al. (`arXiv:2305.08922`, Sec. 3.2, Eqs. 3.12–3.17) proved via the first law that at fixed $(E, J)$ a black hole plus chiral gas mixture maximizes its leading $O(G^{-1})$ entropy when the core has $|\Omega_H|L = 1$ ($r_+^2 = |a|$), where `arXiv:2305.08922` Eq. (2.26) gives $\epsilon_{\rm SR} = \frac{\sqrt{|a|}}{2(1-|a|)^2}$, $|j_{\rm SR}| = \frac{|a|^{3/2}}{2(1-|a|)^2}$, $s_{\rm SR} = \frac{|a|}{1-|a|}$, and $\tau = \frac{\sqrt{|a|}}{2(1-|a|)}$. Eliminating $|a|$ gives the explicit closed-form Grey Galaxy entropy
$$s_{\rm GG}(\tau) \equiv \frac{\sqrt{1 + 16\tau^2} - 1}{2}, \tag{11}$$
and every regular Kerr–AdS$_4$ black hole satisfies the elementary algebraic sum-of-squares identity
$$4\tau^2 - s(s+1) = \frac{(r_+^2 + a^2)(1 + r_+^2)}{r_+^2(1-|a|)^2(1+|a|)^4}\,(r_+^2 - |a|)^2 \ge 0 \iff s_{\rm BH}(\epsilon, j) \le s_{\rm GG}(\tau), \tag{12}$$
with equality iff $r_+^2 = |a| \iff |\Omega_H|L = 1$.

*Verification & physical domain.* Setting $a \ge 0$ without loss of generality, $4\tau^2 = \frac{(r_+^2+a^2)^2(1+r_+^2)^2}{r_+^2(1-a)^2(1+a)^4}$ and $s(s+1) = \frac{(r_+^2+a^2)(r_+^2+1)}{(1-a)^2(1+a)^2}$; factoring out $\frac{(r_+^2+a^2)(1+r_+^2)}{r_+^2(1-a)^2(1+a)^4}$ leaves $(r_+^2+a^2)(1+r_+^2) - r_+^2(1+a)^2 = (r_+^2 - a)^2 \ge 0$, giving (12). Physically, a Grey Galaxy with non-negative gas energy $\Delta\epsilon_{\rm gas} = \epsilon - \epsilon_{\rm SR}(a_{\rm GG}(\tau)) = |j| - j_{\rm SR}(a_{\rm GG}(\tau)) \ge 0$ exists **if and only if** $|j| < \epsilon \le \epsilon_{\rm SR}(|j|)$ (the superradiant $\Omega_H L \ge 1$ region and the sub-extremal Kerr-less wedge); for $\Omega_H L < 1$ ($\epsilon > \epsilon_{\rm SR}(|j|)$), $\Delta\epsilon_{\rm gas} < 0$, so no physical Grey Galaxy exists at $(\epsilon, j)$ and (12) is simply the algebraic envelope along the constant-$\tau$ line. $\square$

We now state our two genuinely new thermodynamic theorems derived from this closed form:

#### Theorem 1 (Analytic Multi-Black-Hole No-Fragmentation and Finite-$(E,J)$ Non-Interacting Hair Dominance)
*Within the leading-$O(G^{-1})$ non-interacting mixture model, let $(\epsilon, j) = \sum_{i=1}^k (\epsilon_i, j_i) + (\epsilon_{\rm ext}, j_{\rm ext})$ decompose the total charges into $k \ge 1$ regular Kerr–AdS$_4$ black holes (arbitrary finite masses, aligned or anti-aligned spins) plus exterior matter/radiation/hair satisfying $\epsilon_{\rm ext} \ge |j_{\rm ext}|$. Then:*
1. *For any $k \ge 2$ black holes (even with $\epsilon_{\rm ext} = |j_{\rm ext}|$, e.g., arbitrary chiral gas or boosted revolving black holes as in `arXiv:2305.08922` Sec. 6.3),*
   $$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) < s_{\rm GG}(\epsilon - |j|). \tag{13}$$
2. *For $k = 1$ black hole plus any exterior hair satisfying the strict inequality $\epsilon_{\rm ext} > |j_{\rm ext}|$ (which holds for every non-interacting finite-$m$ black-resonator/multi-oscillating hair component with $\Omega_{\rm hair} L > 1$, and by `arXiv:1510.00709` for every nontrivial smooth asymptotically global AdS$_4$ vacuum configuration),*
   $$s_{\rm BH}(\epsilon_1, j_1) < s_{\rm GG}(\epsilon - |j|). \tag{14}$$

*Proof.* On $(0,\infty)$, $s_{\rm GG}(0) = 0$, $s_{\rm GG}'(\tau) = \frac{8\tau}{\sqrt{1+16\tau^2}} > 0$, and $s_{\rm GG}''(\tau) = \frac{8}{(1+16\tau^2)^{3/2}} > 0$. Every strictly convex function vanishing at $0$ is strictly superadditive on $(0,\infty)$: for $\tau_1, \tau_2 > 0$,
$$s_{\rm GG}(\tau_1 + \tau_2) - s_{\rm GG}(\tau_1) - s_{\rm GG}(\tau_2) = \int_0^{\tau_2} \big[s_{\rm GG}'(\tau_1 + u) - s_{\rm GG}'(u)\big]\,\mathrm{d}u > 0,$$
and by induction $\sum_{i=1}^k s_{\rm GG}(\tau_i) < s_{\rm GG}(\sum_{i=1}^k \tau_i)$ for all $k \ge 2$. By the triangle inequality and $\tau_{\rm ext} \equiv \epsilon_{\rm ext} - |j_{\rm ext}| \ge 0$,
$$\tau \equiv \epsilon - |j| = \sum_{i=1}^k \epsilon_i + \epsilon_{\rm ext} - \left|\sum_{i=1}^k j_i + j_{\rm ext}\right| \ge \sum_{i=1}^k (\epsilon_i - |j_i|) + \tau_{\rm ext} = \sum_{i=1}^k \tau_i + \tau_{\rm ext} \ge \sum_{i=1}^k \tau_i.$$
Combining (12), strict superadditivity, and monotonicity of $s_{\rm GG}$ gives (13) for all $k \ge 2$:
$$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) \le \sum_{i=1}^k s_{\rm GG}(\tau_i) < s_{\rm GG}\!\left(\sum_{i=1}^k \tau_i\right) \le s_{\rm GG}(\tau).$$
For $k=1$ with $\tau_{\rm ext} > 0$, $\tau \ge \tau_1 + \tau_{\rm ext} > \tau_1$, so $s_{\rm BH}(\epsilon_1, j_1) \le s_{\rm GG}(\tau_1) < s_{\rm GG}(\tau)$, proving (14) globally at all finite $(E, J)$ (including the sub-extremal wedge below the Kerr–AdS$_4$ extremality curve). $\square$

*Remark on `arXiv:2305.08922` Eq. (6.11):* In `arXiv:2305.08922` Sec. 6.3, gas collapse into an orbiting black hole was tested against the stronger stationary Kerr–AdS$_4$ inequality $s_{\rm BH}(\epsilon_1, j_1) + s_{\rm BH}(\epsilon_2, j_2) < s_{\rm BH}(\epsilon_1+\epsilon_2, j_1+j_2)$ on a finite sample grid. For $\Omega_{H,12} < 1$ (large slowly rotating black holes where $s_{\rm BH}\sim (2\epsilon)^{2/3}$ is concave), Eq. (6.11) is violated by up to $2^{1/3}\approx 1.2599$ (e.g., $2s_{\rm BH}/s_{\rm BH}(2\epsilon,2j) = 1.257795$ at $r_+=12, a=0.15$). In the superradiant region $\Omega_{H,12}\ge 1$, our sampling finds zero violations across $6{,}567$ legal pairs (`verify.py` Sec. 1c). Crucially, comparing multi-BH configurations against the Grey Galaxy state in the $|j| < \epsilon \le \epsilon_{\rm SR}(|j|)$ phase requires inequality (13), which Theorem 1 proves analytically for all $k \ge 2$.

#### Theorem 2 (Exact Microcanonical Hessian Jump and Fixed-$J$ Specific-Heat Sign Flip on $\Omega_H L = 1$)
*Along the superradiant transition curve $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $a\in(0,1)$, $\tau = \frac{\sqrt{a}}{2(1-a)}$), the microcanonical envelope $s_{\max}(\epsilon, j)$ (equal to $s_{\rm BH}$ for $\epsilon \ge \epsilon_{\rm SR}(|j|)$ and $s_{\rm GG}$ for $|j| < \epsilon < \epsilon_{\rm SR}(|j|)$) is $C^1$ with exact fixed-$j$ second derivatives*
$$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)(1 - 11a - 5a^2 - a^3)}{(1+a)^3}, \qquad \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)^3}{(1+a)^3} > 0, \tag{15}$$
*and strictly positive finite jump*
$$\Delta\!\left(\frac{\partial^2 s}{\partial\epsilon^2}\right)_j \equiv \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_j - \left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_j = \frac{8a(1-a)(3+a)^2}{(1+a)^3} > 0 \qquad \forall\,a\in(0,1). \tag{16}$$

*Proof.* Along $r_+ = \sqrt{a}$, $\sqrt{1+16\tau^2} = (1+a)/(1-a)$, so $s_{\rm GG}''(\tau) = 8(1-a)^3/(1+a)^3$. From the first law, $(\partial s_{\rm BH}/\partial\epsilon)_j = B(r_+,a) \equiv \beta/\pi = \frac{4r_+(r_+^2+a^2)}{3r_+^4+(1+a^2)r_+^2-a^2}$, which at $r_+=\sqrt{a}$ equals $B_{\rm SR}(a) = \frac{4\sqrt{a}}{1+a} = s_{\rm GG}'(\tau)$, confirming $C^1$ continuity (and $(\partial s_{\rm BH}/\partial j)_\epsilon = -\Omega_H B = -B_{\rm SR} = (\partial s_{\rm GG}/\partial j)_\epsilon$). Differentiating $B(r_+, a)$ at fixed $j = a\epsilon$ gives $(\partial a/\partial\epsilon)_j = -a/\epsilon = -2\sqrt{a}(1-a)^2$ on $r_+=\sqrt{a}$. From $\epsilon = F(r_+, a) \equiv M(r_+,a)/\Xi^2$, partial derivatives at $r_+ = \sqrt{a}$ evaluate to $F_{r_+} = \frac{1}{2(1-a)^2}$ and $F_a = \frac{\sqrt{a}}{(1-a)^3}$, whence $(\partial r_+/\partial\epsilon)_j = (1 + (a/\epsilon)F_a)/F_{r_+} = 2(1-a^2)$. Since $B_{r_+} = \frac{4(1-8a-a^2)}{(1+a)^3}$ and $B_a = \frac{16\sqrt{a}}{(1+a)^3}$ on $r_+=\sqrt{a}$,
$$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = B_{r_+}\left(\frac{\partial r_+}{\partial\epsilon}\right)_j + B_a\left(\frac{\partial a}{\partial\epsilon}\right)_j = \frac{8(1-a)}{(1+a)^3}\big[(1-8a-a^2)(1+a) - 4a(1-a)\big] = \frac{8(1-a)(1-11a-5a^2-a^3)}{(1+a)^3}.$$
Subtracting from $8(1-a)^3/(1+a)^3$ gives (16). Since $(\partial^2 s/\partial\epsilon^2)_j = -(\pi T_h^2 G C_J)^{-1}$ where $C_J = (\partial E/\partial T_h)_J$, the Grey Galaxy has $C_J^{\rm GG} < 0$ everywhere, whereas $C_J^{\rm BH}$ on $\Omega_H L \to 1^-$ changes sign across the unique positive root $a_c = 0.087378025384\dots$ ($R_{+,c} = \sqrt{a_c/(1-a_c)} = 0.3094251799\dots$) of $a^3+5a^2+11a-1=0$. $\square$

---

### 4. Exact Pure-Gravity Chiral Gas Distribution $F_\beta(\alpha)$ and Heuristic, Convention-Dependent Timescale Estimates

In pure 4D Einstein gravity (`arXiv:2305.08922`, Sec. 3.1, Eqs. 3.7, 3.9, 3.11), the chiral graviton gas is a short spin-2 representation with partition constant $C_{\rm grav}(\beta) = C_1(\beta) + C_2(\beta)$, where $C_\Delta(\beta) = -\sum_{n,a\ge 0}\operatorname{Li}_2(e^{-\beta(\Delta+2n+a)})$. Using $\sum_{n,a\ge 0} x^{\Delta+2n+a} = \frac{x^\Delta}{(1-x)(1-x^2)}$ and $\frac{x+x^2}{(1-x)(1-x^2)} = \frac{x}{(1-x)^2}$, $C_{\rm grav}(\beta)$ simplifies identically to
$$C_{\rm grav}(\beta) = -\sum_{k=1}^\infty \frac{e^{-k\beta}}{k^2(1-e^{-k\beta})^2} = -\sum_{k=1}^\infty \frac{1}{4k^2\sinh^2(k\beta/2)}. \tag{17}$$
In the $\omega \to 1^-$ scaling limit, introducing the characteristic mode scale $\ell_* \equiv [\beta(1-\omega)]^{-1} = \sqrt{J_{\rm gas}/|C_{\rm grav}(\beta)|} = G^{-1/2}\sqrt{\Delta\epsilon_{\rm gas}/|C_{\rm grav}(\beta_{\rm SR}(a_{\rm GG}))|}$ (`arXiv:2305.08922` Eq. 3.11) and scaled mode number $u = \ell / \ell_*$, the gas angular momentum (and leading energy $E_{\rm gas} = J_{\rm gas}$) carried by modes $\ell \le \alpha\,\ell_*$ is
$$E_{\rm gas}(\ell \le \alpha\,\ell_*) = \ell_*^2 \int_0^\alpha u\,\rho_\beta(u)\,\mathrm{d}u, \qquad \rho_\beta(u) = \sum_{\Delta\in\{1,2\}}\sum_{n,a=0}^\infty \frac{1}{e^{\beta(\Delta+2n+a)+u}-1} = \sum_{k=1}^\infty \frac{e^{-k\beta}}{(1-e^{-k\beta})^2}\,e^{-ku}. \tag{18}$$
Evaluating the elementary integral $\int_0^\alpha u\,e^{-ku}\,\mathrm{d}u = [1 - (1+k\alpha)e^{-k\alpha}]/k^2$ yields the **exact** cumulative gas energy fraction
$$F_\beta(\alpha) \equiv \frac{E_{\rm gas}(\ell \le \alpha\,\ell_*)}{E_{\rm gas}} = 1 - \frac{1}{|C_{\rm grav}(\beta)|}\sum_{k=1}^\infty \frac{e^{-k\beta}(1+k\alpha)e^{-k\alpha}}{k^2(1-e^{-k\beta})^2}. \tag{19}$$
At $\beta_{\rm SR} \to 2\pi$ (large-BH limit on $\Omega_H L = 1$), $e^{-2\pi} \approx 1.87\times 10^{-3}$, so the $k=1$ Gamma(2,1) density $u\,e^{-u}$ dominates to $<0.1\%$ accuracy:
- Only $F_{2\pi}(1) = 0.264395$ ($\approx 26.4\%$; pure $k=1$: $1 - 2e^{-1} = 0.264241$; Chesler's BH at $\beta_{\rm SR}=3.981054$: $F(1) = 0.265738$; high-temperature limit $\beta\to 0^+$: $F_{0^+}(1) = 0.294079$) of the gas energy lies at $\ell \le \ell_*$, while the mean mode number is $\langle \ell\rangle/\ell_* = 1.999535$ at $\beta=2\pi$.
- Solving $F_\beta(\alpha_q) = q$ yields the exact quantile multipliers at $\beta = 2\pi$: $\alpha_{0.50} = 1.677830$, $\alpha_{0.90} = 3.889157$, $\alpha_{0.95} = 4.743310$, $\alpha_{0.99} = 6.637818$, with $\alpha_q \sim \ln\frac{1}{1-q} \to \infty$ as $q\to 1^-$.

**Heuristic, convention-dependent timescale estimate:** If one heuristically estimates the time to populate modes up to a chosen cutoff $\ell = \alpha\,\ell_*$ via linear WKB tunneling around the final $\Omega_H L = 1$ core, $t_\alpha \sim \exp(b_{\rm core}(a_{\rm GG})\,\alpha\,\ell_*) = \exp(\alpha\,C_{\rm GG}^{(1)}(\epsilon,j)/\sqrt{G})$, the unit-scale ($\alpha = 1$, hosting $\approx 26.4\%$ of gas energy) heuristic coefficient is
$$C_{\rm GG}^{(1)}(\epsilon, j) \equiv b_{\rm core}(a_{\rm GG})\sqrt{\frac{\Delta\epsilon_{\rm gas}}{|C_{\rm grav}(\beta_{\rm SR}(a_{\rm GG}))|}}, \tag{20}$$
and requiring an energy fraction $q \in (0, 1)$ gives the convention-dependent exponent $C_{\rm GG}^{(q)}(\epsilon, j) \equiv \alpha_q(\beta_{\rm SR}(a_{\rm GG}))\,C_{\rm GG}^{(1)}(\epsilon, j)$. Restricting the initial state to a regular $\Omega_H L > 1$ Kerr–AdS$_4$ black hole, $\Delta\epsilon_{\rm gas}$ at fixed $\tau$ is maximized on the extremal curve; as $a_{\rm ext} = 1 - \delta \to 1^-$, $r_+^2 = \frac{1}{3} - \frac{1}{3}\delta + O(\delta^2)$, $\tau = \frac{2}{3\sqrt{3}\delta} + O(1)$, $1 - a_{\rm GG} = \frac{3\sqrt{3}}{4}\delta + O(\delta^2)$, $\epsilon_{\rm GG}/\epsilon_{\rm ext} \to \frac{4}{3\sqrt{3}}$ (max gas fraction $1 - \frac{4}{3\sqrt{3}} \approx 23.02\%$), $\Delta\epsilon_{\rm gas} = \frac{3\sqrt{3}-4}{8(1-a_{\rm GG})^2}[1+O(1-a_{\rm GG})]$, and $\beta_{\rm SR} \to 2\pi$. The factors of $(1-a_{\rm GG})$ cancel identically, yielding a finite Kerr–AdS$_4$ parameter-space supremum at each fixed quantile $q < 1$:
$$C_{\rm GG}^{(1),\rm sup} = C_1\sqrt{\frac{3\sqrt{3}-4}{8\,|C_{\rm grav}(2\pi)|}} = 15.9340519308\dots, \qquad C_{\rm GG}^{(q),\rm sup} = \alpha_q(2\pi)\,C_{\rm GG}^{(1),\rm sup}. \tag{21}$$
Because $C_{\rm GG}^{(q)}$ scales linearly with the arbitrary criterion factor $\alpha_q$ (diverging as $q\to 1^-$), assumes pure 4D Einstein gravity and linear WKB tunneling around an $\Omega_H L = 1$ core (ignoring nonlinear mode-mode gravitational scattering in the exterior disk and early-time radial overtones), and restricts initial charges to the regular Kerr–AdS$_4$ wedge (arbitrary sub-extremal initial data can have unbounded $\Delta\epsilon_{\rm gas}$ at fixed $\tau$), $C_{\rm GG}^{(1)}$ and $C_{\rm GG}^{(1),\rm sup}$ are strictly **heuristic, convention-dependent scaling estimates**, not an exact equilibration exponent or a universal dynamical upper bound.

---

### 5. Effective-Core Modeling of Chesler (`arXiv:2109.06901`) and Uncertainty Analysis

In the non-interacting effective-core approximation, a Kerr–AdS$_4$ black hole shedding energy and angular momentum into a dominant coherent hair mode of angular velocity $\Omega_{\rm hair}$ conserves $\epsilon - \Omega_{\rm hair} j$ until the core reaches $\Omega_H(r_+, a) = \Omega_{\rm hair}$. Applying this to Chesler's initial black hole ($M=0.2375, a=0.2177$):
- At Stage 1/2 ($\Omega_{222} = 1.68 \pm 0.005$), the core $(r_+=0.294504, a=0.189732)$ predicts linear scalar $(1,2,2)$ growth $\operatorname{Im}\omega_{122} = 2.255\times 10^{-3}$ (band $[2.236, 2.274]\times 10^{-3}$), close to Chesler's observed secondary rate $\sim 0.0022$.
- At Stage 2/3 ($\Omega_{122} = 1.29 \pm 0.005$; note Chesler's Fig. 5 caption also quotes $2\Omega_{122} = 2.59$), the core $(r_+=0.331052, a=0.155540)$ has area increase $+11.05\%$ (band $[+10.94\%, +11.17\%]$, consistent with Chesler's $+11\%$ at $v=3000$), damps all vector modes $m=2,\dots,6$, and leaves scalar $(1,3,3)$ as the fastest remaining linear instability with $\operatorname{Im}\omega_{133} = 1.062\times 10^{-5}$ (band $[9.16\times 10^{-6}, 1.20\times 10^{-5}]$, e-folding time $\tau_{133} \in [8.30\times 10^4 L, 1.09\times 10^5 L] \approx 27.1\text{--}35.7\,v_{\max}$).

**Why this is a possible explanation rather than a quantitative resolution:**
1. Chesler (`arXiv:2109.06901`, Sec. IV) explicitly warns that both the slow late-time hair decay ($\partial_v\log|\mathcal{F}^{s\ell m}| \sim -1.9\times 10^{-5}$) and the tiny $(1,3,3)$ drift ($\partial_v\log|\mathcal{F}^{133}| \sim +7\times 10^{-6}$ at $\Omega_{133}=1.27$) *"lie at the threshold of fidelity of our current numerical simulations"* and that short runs at $15\%$ reduced resolution *"found these rates to change significantly."*
2. Rescaling the linear core rate $1.062\times 10^{-5}$ via $\operatorname{Im}\omega \propto \Omega_H - \Omega_{133}$ using two-digit reported frequencies ($\Omega_{122}=1.29, \Omega_{133}=1.27$) gives $6.42\times 10^{-6}$ only at the central rounded values; varying $\Omega_{133}$ by $\pm 0.005$ alone shifts this across $[4.82\times 10^{-6}, 8.03\times 10^{-6}]$, and varying both $\Omega_{122} = 1.29 \pm 0.005$ and $\Omega_{133} = 1.27 \pm 0.005$ shifts it across $[3.26\times 10^{-6}, 9.48\times 10^{-6}]$.
3. The effective-core model replaces a finite-amplitude, non-axisymmetric hairy black resonator ($|\mathcal{F}^{122}| \approx 0.70$) by a stationary Kerr–AdS$_4$ core, omitting nonlinear resonator metric backreaction. Consequently, the agreement in order of magnitude ($\tau_{133} \sim 10^5 L \gg v_{\max}$) supports a finite-time timescale bottleneck as a **possible explanation** of Chesler's plateau, pending higher-resolution, longer-duration 3+1D simulations or direct perturbation spectra of the black resonator background.

## Verification

All analytical identities, inequalities, asymptotic limits, raw Chambers–Moss ODE residuals, literature benchmarks, exact chiral-gas quantiles, grid-convergence tests ($N_z = 60, 80, 100$), Chesler effective-core uncertainty bands, and large-$R_+$ scalar/vector gap spectra are reproduced and asserted by the self-contained script `verify.py` (Python 3 + `numpy` + `scipy` only, zero network, runtime 5.6 s, exit code 0). Exact verbatim output of `python3 verify.py`:

```text
==============================================================================
PC-001683 VERIFICATION SUITE: Kerr-AdS4 Superradiant Instability & Cascade
==============================================================================

[1] THERMODYNAMICS: KIM ET AL. REFORMULATION & ANALYTIC THEOREMS 1-2
  1a. Closed-form algebraic reformulation of Kim et al. (2305.08922, Sec. 3.2):
      50,000 random BHs (26979 with |Om|>1, 23021 with |Om|<1): max rel err = 1.28e-12, max s_BH/s_GG = 0.999999999056
      Physical GG domain check (Delta eps_gas > 0 iff |Om_H| > 1): 0 violations
  1b. Theorem 1 (Analytic multi-BH no-fragmentation & non-interacting hair dominance):
      10,000 multi-BH trials (k=2..4 + hair): max (sum s_BH)/s_GG = 0.9955377865 < 1 (0 violations)
      5,000 single-BH + strict hair trials (3084 in sub-extremal wedge): max s_BH/s_GG = 0.9981662347 < 1
  1c. Audit of 2305.08922 Eq. (6.11):
      Large-BH regime (Om12=0.1506<1): 2*s_BH/s_BH(2e,2j) = 1.257795 > 1 (violated, approaches 2^(1/3)=1.2599)
      Superradiant regime (Om12>=1, 6567 legal pairs): max (s1+s2)/s12 = 0.99957154 < 1 (0 violations)
  1d. Theorem 2 (Exact microcanonical Hessian jump across Omega_H L = 1): max rel err = 7.00e-09
      C_J^BH sign-flip point on Omega_H=1: a_c = 0.087378025384, R_+c = 0.3094251799

[2] EXACT s=-2 KERR-AdS4 TEUKOLSKY SOLVER: ODE RESIDUALS & BENCHMARKS
  2a. Direct raw Chambers-Moss ODE check (rp=0.445, a=0.589, l=m=2 scalar):
      omega = 2.08558334+0.02025981i | ang_err = 4.90e-13 | rad_err = 5.38e-16
  2b. Small-BH AdS4 limit (rp=0.05, l=2): scalar = 2.949411 (AdS: 3), vector = 3.928812 (AdS: 4)
      Schw-AdS4 (rp=1, l=2 scalar): 2.15571516-0.28549650i (Michalogiorgakis-Pufu 0612065 Table 1: 2.156-0.285i)
      Schw-AdS4 (rp=1, l=2 vector): 3.03311419-2.40423430i (Cardoso-Lemos 0105103 Table 3: 3.033-2.404i)
  2c. Cardoso et al. (1312.5323, Eqs. 4.7 & 4.10) peaks (boundary omega vs rotating tilde_omega):
      Scalar (0.445,0.589): omega=2.08558+0.02026i | tilde_omega=1.38970+0.03102i (pub ~1.397+0.032i)
      Vector (0.325,0.386): omega=3.04176+0.04945i | tilde_omega=2.66716+0.05811i (pub ~2.667+0.058i)
  2d. Chesler-Lowe (1801.09711) Table I (rp=0.276216, a=0.228171):
      F122: calc = 2.520174+0.0042230i | pub = 2.52+0.0042400i | res=4.9e-13
      F222: calc = 3.382409+0.0221830i | pub = 3.38+0.0225000i | res=1.2e-13
      F133: calc = 3.737192+0.0002167i | pub = 3.74+0.0002180i | res=1.1e-13
      F233: calc = 4.548825+0.0013432i | pub = 4.55+0.0013600i | res=5.4e-13
      F144: calc = 4.827826+0.0000107i | pub = 4.83+0.0000108i | res=8.0e-13
      F244: calc = 5.642974+0.0000702i | pub = 5.64+0.0000710i | res=2.4e-13
      Chesler (2109.06901) F222: calc = 3.413541+0.020255i | pub = 3.41+0.020i | res=2.6e-13

[3] EXACT LARGE-m EIKONAL/WKB THEORY, CHIRAL GAS DISTRIBUTION & HEURISTIC ESTIMATES
  3a. Equatorial spheroidal eigenvalue lam - [(m-a*om)^2 + (2k+1)m*sqrt(Xi(1-a^2 w^2))] (a=0.6, w=1.15):
      m=16: k=0 res= -8.96742 (res/m=-0.5605) | k=1 res= -3.63752 | (lam1-lam0)/(2m)=0.74561 (asy 0.57905)
      m=32: k=0 res= -9.85544 (res/m=-0.3080) | k=1 res= -4.99235 | (lam1-lam0)/(2m)=0.65503 (asy 0.57905)
      m=48: k=0 res=-10.21976 (res/m=-0.2129) | k=1 res= -5.67059 | (lam1-lam0)/(2m)=0.62643 (asy 0.57905)
      m=64: k=0 res=-10.41686 (res/m=-0.1628) | k=1 res= -6.07711 | (lam1-lam0)/(2m)=0.61295 (asy 0.57905)
  3b. Exact b_core(a) asymptotics:
      a=1e-6: b_core=16.58493446 vs ln(16/a)=16.58809928 (diff=-3.16e-03)
      a=1-1e-4: b_core/(1-a)=1.78458057 vs C1=1.78449134 (rel err=5.00e-05)
  3c. Closed-form extremal b_ext(r_+) vs numerical NHEK limit (T_h->0+):
      intermediate alpha identity max err = 1.98e-14, b_ext max rel err = 4.07e-09
      b_ext(0+) = pi(2-sqrt(3)) = 0.8417872145, b_ext(0.3) = 0.5282045187
  3d. Exact pure-gravity chiral gas distribution F_beta(alpha) & heuristic WKB exponents:
      C1 = 1.784491338744, |C_grav(2*pi)| = 1.875309568449e-03
      Gas energy fraction at l <= l_* (alpha=1): F_(2pi)(1) = 0.264395 (pure k=1: 0.264241),
        F_Chesler(1) = 0.265738 (beta_SR=3.981054), F_(beta->0)(1) = 0.294079; <l>/l_* = 1.999535 at 2pi
      Quantile multipliers at beta=2*pi: alpha_50=1.677830, alpha_90=3.889157, alpha_95=4.743310, alpha_99=6.637818
      Unit-scale (alpha=1, ~26.4% gas) heuristic exponent: Chesler=4.147434, Kerr-AdS4 sup=15.9340519308 (max gas frac=0.230200)
      50%-energy quantile heuristic exponent: Chesler=6.939969, Kerr-AdS4 sup=26.734627
      90%-energy quantile heuristic exponent: Chesler=16.109630, Kerr-AdS4 sup=61.970023
      99%-energy quantile heuristic exponent: Chesler=27.510585, Kerr-AdS4 sup=105.767335
      Extremal curve strict-monotonicity check (98 pts up to a_ext=0.9999): C_scale=15.9340518193 < sup

[4] RADIAL-OVERTONE EXPONENTIAL DOMINANCE AT rp=0.45, a=0.55 (Omega_H=1.309653)
  Exact WKB exponents: b(w=1) = 1.094657, b(w=Om_H) = 0.390826 (ratio 2.801x)
  m=10: p=0: 10.805363+1.0679e-05i (w=1.0805) | p*=2: 12.836400+7.1594e-04i (w=1.2836) | gain=    67.0x
  m=14: p=0: 14.872249+1.1105e-07i (w=1.0623) | p*=3: 18.062745+8.0045e-05i (w=1.2902) | gain=   720.8x
  m=16: p=0: 16.890846+1.1679e-08i (w=1.0557) | p*=4: 20.915634+2.4053e-05i (w=1.3072) | gain=  2059.5x
  m=18: p=0: 18.904467+1.2472e-09i (w=1.0502) | p*=4: 23.266134+1.0399e-05i (w=1.2926) | gain=  8338.3x
  m=20: p=0: 20.914822+1.3478e-10i (w=1.0457) | p*=5: 26.117155+4.3668e-06i (w=1.3059) | gain= 32399.2x
  Empirical decay slopes: p=0 (m=18->20) = 1.1125 (WKB b(1)=1.0947) | p_* (m=16->20) = 0.4266 (WKB b(Om_H)=0.3908)
  Grid convergence check (Nz=60, 80, 100):
    m=16, p=0: Nz=60:+1.167886e-08 | Nz=80:+1.167891e-08 | Nz=100:+1.167899e-08 | rel_diff(80,100)=6.95e-06
    m=16, p=4: Nz=60:+2.405259e-05 | Nz=80:+2.405259e-05 | Nz=100:+2.405259e-05 | rel_diff(80,100)=1.64e-09
    m=20, p=0: Nz=60:+1.347480e-10 | Nz=80:+1.347650e-10 | Nz=100:+1.348700e-10 | rel_diff(80,100)=7.78e-04
    m=20, p=5: Nz=60:+4.366806e-06 | Nz=80:+4.366806e-06 | Nz=100:+4.366807e-06 | rel_diff(80,100)=1.64e-07

[5] EFFECTIVE-CORE MODEL OF CHESLER (2109.06901) & UNCERTAINTY PROPAGATION
  Initial BH: rp0=0.264980, a0=0.217700, Om0=1.981038, s0=0.123459
  Stage-1/2 core (Om_222=1.68+/-0.005): rp=0.294504, a=0.189732, dA/A0=+3.12%
    Linear (1,2,2): omega = 2.562937+2.254996e-03i (band [2.236e-03, 2.274e-03]; Chesler NR ~2.2e-3)
  Stage-2/3 core (Om_122=1.29+/-0.005): rp=0.331052, a=0.155540, dA/A0=+11.05% (band [+10.94%, +11.17%]; Chesler NR +11%)
    (sca, m=2): omega = 2.570084+4.974449e-05i | Re/m=1.28504 | UNSTABLE | res=1.5e-12
    (vec, m=2): omega = 3.299340-7.286428e-02i | Re/m=1.64967 | DAMPED   | res=5.1e-13
    (sca, m=3): omega = 3.770722+1.062499e-05i | Re/m=1.25691 | UNSTABLE | res=3.5e-12
    (vec, m=3): omega = 4.536925-2.634395e-03i | Re/m=1.51231 | DAMPED   | res=6.3e-13
    (sca, m=4): omega = 4.848875+6.092083e-07i | Re/m=1.21222 | UNSTABLE | res=3.2e-13
    (vec, m=4): omega = 5.650185-3.716822e-05i | Re/m=1.41255 | DAMPED   | res=5.4e-13
    (vec, m=5): omega = 6.713275-3.703590e-07i | Re/m=1.34265 | DAMPED   | res=3.2e-13
    (vec, m=6): omega = 7.754224-4.055335e-10i | Re/m=1.29237 | DAMPED   | res=3.8e-13
    (vec, m=7): omega = 8.783118+1.598726e-10i | Re/m=1.25473 | UNSTABLE | res=8.1e-14
  Stage-3 scalar (1,3,3) uncertainty propagation (plausible qualitative explanation only):
    Linear Kerr-AdS4 core rate (Om_122=1.29+/-0.005): 1.062e-05 (band [9.163e-06, 1.204e-05])
    Linear e-folding time tau_133 = 9.41e+04 L (band [8.30e+04, 1.09e+05] L = 27.1-35.7x v_max)
    Heuristic rescaling by Om_133=1.27+/-0.005 (fixed Om_122=1.29): 6.42e-06 (band [4.82e-06, 8.03e-06])
    Joint two-digit rounding band (Om_122=1.29+/-0.005, Om_133=1.27+/-0.005): [3.26e-06, 9.48e-06]

[6] LARGE-BH SPECTRAL INSTABILITY GAP m_gap(R_+) (BOTH SECTORS) & R+^-6 SCALING
  6a. Exact scalar m=2 / m=3 onset crossing: R_+ = 0.456051, Omega_H = 1.231951
  6b. Direct exact spectrum at R+=1.00, Omega_H=1.050 (rp=0.669888, a=0.525000):
      sca m= 2: omega= 2.093295+5.3977e-04i | Re/m=1.046647 | UNSTABLE | res=6.4e-13
      sca m= 3: omega= 3.231539-6.4158e-03i | Re/m=1.077180 | DAMPED   | res=2.9e-13
      sca m= 5: omega= 5.486509-6.0692e-03i | Re/m=1.097302 | DAMPED   | res=3.4e-13
      sca m=10: omega=10.778484-2.8578e-05i | Re/m=1.077848 | DAMPED   | res=2.0e-12
      sca m=15: omega=15.864709-1.6182e-08i | Re/m=1.057647 | DAMPED   | res=1.8e-13
      sca m=17: omega=17.882573-3.2551e-10i | Re/m=1.051916 | DAMPED   | res=7.7e-13
      sca m=18: omega=18.889717+2.7610e-11i | Re/m=1.049429 | UNSTABLE | res=3.2e-12
      sca m=19: omega=19.895959+3.9131e-11i | Re/m=1.047156 | UNSTABLE | res=1.1e-12
      sca m=20: omega=20.901455+1.9395e-11i | Re/m=1.045073 | UNSTABLE | res=5.1e-13
      sca m=22: omega=22.910678+2.8210e-12i | Re/m=1.041394 | UNSTABLE | res=9.9e-13
      Confirmed scalar damped gap: m = 3..17 (15 consecutive modes), resumes at m=18!
      vec m= 2: omega= 2.639510-6.6152e-01i | Re/m=1.319755 | DAMPED   | res=9.2e-13
      vec m= 3: omega= 3.713770-5.0033e-01i | Re/m=1.237923 | DAMPED   | res=8.5e-13
      vec m= 5: omega= 5.940668-2.2062e-01i | Re/m=1.188134 | DAMPED   | res=5.2e-13
      vec m=10: omega=11.403121-9.8610e-03i | Re/m=1.140312 | DAMPED   | res=6.6e-13
      vec m=17: omega=18.640343-2.5457e-06i | Re/m=1.096491 | DAMPED   | res=8.5e-13
      vec m=20: omega=21.686796-4.5319e-08i | Re/m=1.084340 | DAMPED   | res=2.4e-12
      vec m=36: omega=37.801114-5.6633e-14i | Re/m=1.050031 | DAMPED   | res=1.0e-11
      vec m=37: omega=38.804981-4.9096e-14i | Re/m=1.048783 | SUPER-ONSET (Re/m<Om_H) | res=2.8e-13
  6c. Converged exact m=2 scalar onset curve Omega_h^OC(R_+, 2) & large-R+ (1-a)^3 scaling:
      R+=0.6: Om_OC(2)-1=1.563618e-01 | d/(1-a)^3=0.46798 | m_gap~     6.4 | m_gap*b_core~   14.9
      R+=0.8: Om_OC(2)-1=8.611302e-02 | d/(1-a)^3=0.45026 | m_gap~    11.6 | m_gap*b_core~   19.3
      R+=1.0: Om_OC(2)-1=4.683203e-02 | d/(1-a)^3=0.43264 | m_gap~    21.4 | m_gap*b_core~   26.3
      R+=1.2: Om_OC(2)-1=2.573102e-02 | d/(1-a)^3=0.41862 | m_gap~    38.9 | m_gap*b_core~   36.5
      R+=1.5: Om_OC(2)-1=1.092410e-02 | d/(1-a)^3=0.40407 | m_gap~    91.5 | m_gap*b_core~   60.0
      R+=2.0: Om_OC(2)-1=3.015369e-03 | d/(1-a)^3=0.39090 | m_gap~   331.6 | m_gap*b_core~  132.0
      R+=3.0: Om_OC(2)-1=3.773959e-04 | d/(1-a)^3=0.38127 | m_gap~  2649.7 | m_gap*b_core~  498.1
      R+=4.0: Om_OC(2)-1=7.670011e-05 | d/(1-a)^3=0.37822 | m_gap~ 13037.8 | m_gap*b_core~ 1410.4
      R+=5.0: Om_OC(2)-1=2.141211e-05 | d/(1-a)^3=0.37694 | m_gap~ 46702.6 | m_gap*b_core~ 3268.6
  6d. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2):
      R+=0.6 (Om_OC=1.156362): m= 4 Re/m=1.174128 (DAMPED) -> m_gap= 5 Re/m=1.155068 (UNSTABLE), m_gap*b_core=11.64
      R+=0.8 (Om_OC=1.086113): m= 9 Re/m=1.092301 (DAMPED) -> m_gap=10 Re/m=1.085110 (UNSTABLE), m_gap*b_core=16.63
      R+=1.0 (Om_OC=1.046832): m=19 Re/m=1.047157 (DAMPED) -> m_gap=20 Re/m=1.045073 (UNSTABLE), m_gap*b_core=24.61

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 5.6s
==============================================================================
```

## Sources

All sources below were directly inspected from their arXiv LaTeX sources (and ar5iv HTML for exact equation numbering):

1. V. Cardoso and J. P. S. Lemos, *Quasinormal modes of Schwarzschild anti-de Sitter black holes: Electromagnetic and gravitational perturbations*, Phys. Rev. D **64** (2001) 084017, https://arxiv.org/abs/gr-qc/0105103
2. G. Michalogiorgakis and S. S. Pufu, *Low-lying gravitational modes in the scalar sector of the global AdS$_4$ black hole*, JHEP **02** (2007) 023, https://arxiv.org/abs/hep-th/0612065
3. O. J. C. Dias, G. T. Horowitz, D. Marolf, and J. E. Santos, *On the Nonlinear Stability of Asymptotically Anti-de Sitter Solutions*, Class. Quant. Grav. **29** (2012) 235019, https://arxiv.org/abs/1208.5772
4. O. J. C. Dias and J. E. Santos, *Boundary Conditions for Kerr-AdS Perturbations*, JHEP **10** (2013) 156, https://arxiv.org/abs/1302.1580
5. V. Cardoso, O. J. C. Dias, G. S. Hartnett, L. Lehner, and J. E. Santos, *Holographic thermalization, quasinormal modes and superradiance in Kerr-AdS*, JHEP **04** (2014) 183, https://arxiv.org/abs/1312.5323
6. O. J. C. Dias, J. E. Santos, and B. Way, *Black holes with a single Killing vector field: black resonators*, JHEP **12** (2015) 171, https://arxiv.org/abs/1505.04793
7. B. E. Niehoff, J. E. Santos, and B. Way, *Towards a violation of cosmic censorship*, Class. Quant. Grav. **33** (2016) 185012, https://arxiv.org/abs/1510.00709
8. S. R. Green, S. Hollands, A. Ishibashi, and R. M. Wald, *Superradiant instabilities of asymptotically anti–de Sitter black holes*, Class. Quant. Grav. **33** (2016) 125022, https://arxiv.org/abs/1512.02644
9. P. M. Chesler and D. A. Lowe, *Nonlinear Evolution of the AdS$_4$ Superradiant Instability*, Phys. Rev. Lett. **122** (2019) 181101, https://arxiv.org/abs/1801.09711
10. P. M. Chesler, *Hairy black resonators and the AdS$_4$ superradiant instability*, Phys. Rev. D **105** (2022) 024026, https://arxiv.org/abs/2109.06901
11. S. Kim, S. Kundu, E. Lee, J. Lee, S. Minwalla, and C. Patel, *‘Grey Galaxies’ as an endpoint of the Kerr-AdS superradiant instability*, JHEP **11** (2023) 024, https://arxiv.org/abs/2305.08922
12. Å. Folkestad, *Holographic Time Crystals vs Penrose*, JHEP (2025), https://arxiv.org/abs/2502.01723

## Comparison with known results

- **Prior submissions audit:** Searching `OpenRSI-Foundation/physics-commons` for `[PC-1683]` returns only closed metadata challenge `#8339` (correcting a link to `arXiv:1512.02644`) and our previous submission `#11896`, which this revision directly updates to address all three reviewer points.
- **Relative to Dias et al. (`arXiv:1208.5772`) and Cardoso et al. (`arXiv:1312.5323`):**
  - `arXiv:1208.5772` performed large-$\ell$ WKB analysis for Schwarzschild–AdS$_d$ and equal-spin Myers–Perry–AdS$_{2N+3}$, explicitly omitting Kerr–AdS$_4$ because its spheroidal eigenvalues lack a closed form. Our Eqs. (3)–(8) fill this gap analytically (yielding the exact $\Omega_H L = 1$ tunneling integral $b_{\rm core}(a)$ and closed-form extremal NHEK–AdS$_4$ exponent $b_{\rm ext}(r_+)$) and reveal radial-overtone exponential dominance ($p_*(m)\propto m$ beating $p=0$ by $>3\times 10^4$ at $m=20$) whenever $\Omega_H L > 1$ is fixed.
  - `arXiv:1312.5323` mapped Kerr–AdS$_4$ gravitational onset curves only for $m \le 5$ and growth rates only for $m=2$, noting that scalar onset curves cross around $R_+/L \sim 0.45$. Extending exact $s=-2$ spectra to $m=22$ (scalar), $m=37$ (vector), and $R_+/L=5.0$ pinpoints the exact $m=2/3$ crossing at $(R_+/L=0.456051, \Omega_H L=1.231951)$, uncovers the full completely damped spectral gap across **both** scalar and vector sectors, establishes the $\Omega_h^{\rm OC}(R_+, 2)-1 \simeq 0.375\,R_+^{-6}$ law, and yields the quartic $m_{\rm gap} b_{\rm core}\approx 4.76\,R_+^4$ super-exponential metastability of large-$R_+$ black resonators. We also note that `arXiv:1312.5323` Eqs. (4.7) and (4.10) report rotating-frame frequencies $\tilde\omega = (\omega - ma)/\Xi$.
- **Relative to Kim et al. (`arXiv:2305.08922`) and Folkestad (`arXiv:2502.01723`):**
  - `arXiv:2305.08922` Sec. 3.2 already established that at fixed $(E, J)$ the black hole plus chiral gas mixture maximizes its leading $O(G^{-1})$ entropy when the core has $\Omega_H L = 1$. Our Proposition 1 gives an explicit closed-form algebraic reformulation of that result ($s_{\rm GG}(\tau) = \frac{1}{2}(\sqrt{1+16\tau^2}-1)$ and the sum-of-squares identity (12)). Building on strict convexity of $s_{\rm GG}(\tau)$, our genuinely new **Theorem 1** replaces both the small-charge ($a\ll 1$) black-resonator comparison of Sec. 6.2 and the small-grid numerical check of Eq. (6.11) in Sec. 6.3 with unconditional finite-$(E, J)$ analytic proofs within the non-interacting mixture model (covering arbitrary $k \ge 2$ black holes and all strict $\epsilon_{\rm ext} > |j_{\rm ext}|$ hair mixtures), while also proving that Eq. (6.11) fails in the large-BH $\Omega_H L < 1$ domain. **Theorem 2** complements Kim et al.'s fixed-$\omega=1$ specific heat (Sec. 2.7) by deriving the exact microcanonical fixed-$J$ Hessian jump and $C_J$ sign flip across $\Omega_H L = 1$.
  - `arXiv:2305.08922` Sec. 1.5 (fn. 14) gave only a rough estimate $b\sim\ln[(1+r_0^2)/r_0^2]$ and left the prefactor `#` in $t_{\rm GG}\sim e^{\#/\sqrt{G}}$ (also noted in `arXiv:2502.01723` Sec. 2.1) uncomputed. We supply the exact pure-gravity single-sum constant $C_{\rm grav}(\beta)$, exact cumulative gas energy distribution $F_\beta(\alpha)$ (showing only $\approx 26.4\%$ of the gas energy lies at $\ell \le \ell_*$), and quantile-parameterized heuristic linear-WKB timescale estimates (explicitly distinguishing these convention-dependent estimates from an exact dynamical equilibration law).
- **Relative to Chesler–Lowe (`arXiv:1801.09711`) and Chesler (`arXiv:2109.06901`):**
  - Our solver reproduces all six modes of `arXiv:1801.09711` Table I and the initial $(2,2,2)$ mode of `arXiv:2109.06901` (as well as Schwarzschild–AdS$_4$ benchmarks from `gr-qc/0105103` Table 3 and `hep-th/0612065` Table 1). Applying the non-interacting effective-core approximation to `arXiv:2109.06901` yields Stage-1/2 secondary $(1,2,2)$ growth ($\sim 2.26\times 10^{-3}$ vs NR $\sim 2.2\times 10^{-3}$), Stage-2/3 horizon area growth ($+11.05\%$ vs NR $+11\%$), damping of all vector modes $m \le 6$, and a slow linear scalar $(1,3,3)$ mode ($\tau_{133} \in [8.30\times 10^4 L, 1.09\times 10^5 L] \approx 27\text{--}36\,v_{\max}$). Because Chesler flags his $+7\times 10^{-6}$ drift as lying at the numerical fidelity threshold (changing significantly at $15\%$ lower resolution) and two-digit frequency rounding spreads heuristic rescalings across $[3.26, 9.48]\times 10^{-6}$, we present this strictly as a plausible qualitative explanation of the plateau rather than a quantitative resolution.
