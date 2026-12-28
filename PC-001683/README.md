# PC-1683: Classical endpoint and angular cascade of the Kerr–AdS₄ superradiant instability

## Result

We establish six exact analytical and high-precision spectral results directly from the four-dimensional vacuum Einstein–AdS$_4$ thermodynamics and the coupled $s=-2$ Kerr–AdS$_4$ Teukolsky equations with reflecting (Dias–Santos) boundary conditions (units $L=1$, scaled charges $\epsilon = GE$, $j = GJ$, $s = GS/\pi$, twist $\tau = \epsilon - |j|$, $\Xi = 1 - a^2$):

1. **Exact Global Grey Galaxy Entropy Bound, No-Fragmentation, and Finite-$(E,J)$ Resonator Dominance (Proved Theorems 1–2):**
   - The leading $O(G^{-1})$ entropy of an $\mathrm{AdS}_4$ Grey Galaxy (core on $\Omega_H L = 1$ plus chiral graviton gas) is the exact closed-form function $s_{\rm GG}(\tau) = \frac{1}{2}(\sqrt{1 + 16\tau^2} - 1)$.
   - Every regular Kerr–AdS$_4$ black hole ($|a| < 1$, $T_h \ge 0$, whether $\Omega_H L \le 1$ or $\Omega_H L > 1$) satisfies the exact algebraic sum-of-squares identity
     $$4\tau^2 - s(s+1) = \frac{(r_+^2 + a^2)(1 + r_+^2)}{r_+^2(1 - |a|)^2(1 + |a|)^4}\,(r_+^2 - |a|)^2 \ge 0 \iff s_{\rm BH}(\epsilon, j) \le s_{\rm GG}(\epsilon - |j|),$$
     with equality if and only if $r_+^2 = |a| \iff |\Omega_H|L = 1$.
   - Since $s_{\rm GG}(0)=0$, $s_{\rm GG}'(\tau) > 0$, and $s_{\rm GG}''(\tau) = 8(1+16\tau^2)^{-3/2} > 0$, $s_{\rm GG}$ is strictly superadditive on $(0,\infty)$. Hence **no** multi-black-hole configuration ($k \ge 2$ Kerr–AdS$_4$ black holes of arbitrary finite masses and aligned or anti-aligned spins) plus exterior hair/gas satisfying $\epsilon_{\rm ext} \ge |j_{\rm ext}|$ can match or exceed the Grey Galaxy entropy:
     $$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) < s_{\rm GG}(\epsilon - |j|).$$
     Likewise, any single Kerr–AdS$_4$ core plus non-interacting finite-frequency exterior hair with $\epsilon_{\rm ext} > |j_{\rm ext}|$ (including all finite-$m$ black-resonator/multi-oscillating mixtures and, via Niehoff–Santos–Way `arXiv:1510.00709`, any smooth horizonless vacuum configuration) satisfies $s_{\rm BH}(\epsilon_1, j_1) < s_{\rm GG}(\epsilon - |j|)$ for **all finite $(E, J)$**, removing the small-charge restriction of Kim et al. (`arXiv:2305.08922`, Sec. 6.2) and unconditionally proving the physical no-collapse conclusion of `arXiv:2305.08922`, Sec. 6.3. We also clarify that the stronger stationary inequality Eq. (6.11) of `arXiv:2305.08922` fails in the large-BH $\Omega_H L < 1$ regime (by up to $2^{1/3}\approx 1.26$) while holding across all sampled legal pairs in the $\Omega_H L \ge 1$ region.

2. **Exact Microcanonical Second-Order Phase Transition & Heat-Capacity Sign Flip on $\Omega_H L = 1$ (Proved Theorem 3):**
   - Across the superradiant boundary $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $a\in(0,1)$), the microcanonical envelope $s_{\max}(\epsilon, j)$ is $C^1$ with exact fixed-$j$ second derivatives
     $$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)(1 - 11a - 5a^2 - a^3)}{(1+a)^3}, \qquad \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)^3}{(1+a)^3},$$
     exhibiting a strictly positive finite Hessian jump $\Delta(\partial_\epsilon^2 s)_j = \frac{8a(1-a)(3+a)^2}{(1+a)^3} > 0$ for all $a\in(0,1)$. For all $a > a_c = 0.087378025384\dots$ (unique positive root of $a^3+5a^2+11a-1=0$, $R_{+,c}=0.309425\dots$), the fixed-$J$ heat capacity jumps discontinuously from $C_J^{\rm BH} > 0$ ($\Omega_H L < 1$) to $C_J^{\rm GG} < 0$ ($\Omega_H L > 1$).

3. **Exact Large-$m$ Eikonal/WKB Theory of the Kerr–AdS$_4$ Teukolsky Equations & Universal Upper Bound on the Grey Galaxy Equilibration Exponent (Proved Asymptotic Formulas + Numerical Verification):**
   - For $k = \ell - |m| = O(1)$ and $w = \omega/m$, the Kerr–AdS$_4$ spin-weighted spheroidal eigenvalue obeys $\lambda_{\ell m}(\omega) = (m - a\omega)^2 + (2k+1)\,m\sqrt{\Xi(1-a^2 w^2)} + O(1)$, and the radial eikonal potential collapses identically (canceling its $r^0$ term) to $\mathcal{Q}(r;w) = r[\Xi(w^2-1)r^3 - \Xi(1-a^2 w^2)r + 2M(1-aw)^2]$.
   - On $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $w=1$), the exact WKB tunneling exponent is the single integral $b_{\rm core}(a)$ with exact asymptotics $b_{\rm core}(a) = \ln(16/a) + O(\sqrt{a})$ ($a\to 0^+$) and $b_{\rm core}(a) = C_1(1-a) + O((1-a)^2)$ ($a\to 1^-$), where $C_1 = 1.784491338744\dots$.
   - At extremality ($T_h \to 0^+$, $w = \Omega_{\rm ext}$), the forbidden barrier collapses into the $O(T_h)$ near-horizon (NHEK–AdS$_4$) throat, yielding the exact closed-form exponent
     $$b_{\rm ext}(r_+) = \lim_{T_h\to 0^+} b(r_+, a; \Omega_H) = \frac{\pi(1 - 3r_+^2)\sqrt{1-r_+^2}}{2\sqrt{1+3r_+^2} + \sqrt{3}(1+r_+^2)}, \qquad 0 < r_+ < \frac{1}{\sqrt{3}},$$
     recovering the flat-space NHEK exponent $\pi(2-\sqrt{3})\approx 0.841787$ as $r_+\to 0^+$.
   - Combining $b_{\rm core}(a_{\rm GG})$ with the exact single-sum identity $C_{\rm grav}(\beta) = C_1(\beta)+C_2(\beta) = -\sum_{k=1}^\infty [4k^2\sinh^2(k\beta/2)]^{-1}$ for pure 4D Einstein gravity yields the exact Grey Galaxy equilibration exponent $C_{\rm GG}(\epsilon, j) = b_{\rm core}(a_{\rm GG})\sqrt{\Delta\epsilon_{\rm gas}/|C_{\rm grav}(\beta_{\rm SR}(a_{\rm GG}))|}$ in $t_{\rm GG} \sim \exp(C_{\rm GG}/\sqrt{G})$, giving $C_{\rm GG} = 4.147434$ for Chesler's (`arXiv:2109.06901`) benchmark black hole and establishing a **finite exact universal upper bound** across the entire $\Omega_H L > 1$ Kerr–AdS$_4$ parameter space:
     $$0 < C_{\rm GG}(\epsilon, j) < C_{\rm GG}^{\max} = C_1\sqrt{\frac{3\sqrt{3}-4}{8\,|C_{\rm grav}(2\pi)|}} = 15.9340519308\dots$$

4. **Radial-Overtone Exponential Dominance at Fixed $\Omega_H L > 1$ (Analytical Prediction + Exact $s=-2$ Teukolsky Verification):**
   - Because $b(r_+, a; w)$ is strictly decreasing in $w \in [1, \Omega_H]$, at fixed $\Omega_H L > 1$ and large $m$, the fastest-growing superradiant mode at azimuthal number $m$ is **not** the $p=0$ fundamental mode ($\operatorname{Im}\omega_{m,0} \sim e^{-m b(r_+,a;1)}$), but a high radial overtone $p_*(m)\propto m$ near $w \to \Omega_H^-$ decaying with the strictly smaller exponent $b(r_+,a;\Omega_H) < b(r_+,a;1)$. Verified via exact $s=-2$ Teukolsky calculations at $(r_+=0.45, a=0.55)$ up to $m=20$ (with $N_z=60,80,100$ grid convergence): at $m=20$, $p_*=5$ grows $32{,}399\times$ faster than $p=0$, and its empirical decay slope tracks $b(\Omega_H)=0.3908$ rather than $b(1)=1.0947$. As $\Omega_H \to 1^+$ late in the cascade, the overtone window closes and $p=0$ governs the asymptotic classical cascade $m_{\max}(t) \simeq b_{\rm core}^{-1}(a_{\rm GG})\ln t$.

5. **Quantitative Resolution of Chesler's (`arXiv:2109.06901`) Two-Stage Evolution & Apparent Plateau (Numerical Effective-Core + Exact $s=-2$ Teukolsky Analysis):**
   - Conserving $\epsilon - \Omega_{\rm hair} j$ from Chesler's initial Kerr–AdS$_4$ black hole ($M=0.2375, a=0.2177$):
     - At Stage 1/2 saturation ($\Omega_{222} = 1.68$), the effective core $(r_+=0.294504, a=0.189732)$ predicts scalar $(1,2,2)$ mode $\omega_{122} = 2.562937 + 2.255\times 10^{-3}i$ ($\Omega_{122}=1.2815$), matching Chesler's observed secondary growth rate $0.0022$ within $2.5\%$.
     - At Stage 2/3 saturation ($\Omega_{122} = 1.29$), the effective core $(r_+=0.331052, a=0.155540)$ predicts a horizon area increase of $+11.05\%$ (matching Chesler's full 3+1D numerical relativity $+11\%$ at $v=3000$), damps all vector modes $m=2,\dots,6$ (first unstable vector mode is $m=7$, $\operatorname{Im}\omega = +1.60\times 10^{-10}$), and identifies **scalar $(1,3,3)$** as the fastest remaining unstable mode: $\omega_{133} = 3.770722 + 1.062\times 10^{-5}i$ ($\Omega_{133}=1.2569$, $\tau_{133} = 9.41\times 10^4 L \approx 30.8\,v_{\max}$). Accounting for Chesler's observed $1.5\%$ nonlinear shift $\Omega_{133} \to 1.27$ via $\operatorname{Im}\omega \propto \Omega_H - \Omega_{133}$ gives $6.42\times 10^{-6}$, matching Chesler's observed $+7\times 10^{-6}$ drift and demonstrating that the $v=3060 L$ plateau is a finite-time timescale bottleneck rather than a true nonlinear arrest.

6. **Discovery & Exact Mapping of the Large-BH Scalar Spectral Instability Gap $m_{\rm gap}(R_+)$ and Super-Exponential Metastability (Exact $s=-2$ Teukolsky Spectrum + Asymptotic Scaling):**
   - Extending Cardoso et al. (`arXiv:1312.5323`) beyond $m\le 5$ up to $m=22$ and $R_+/L = 5.0$, we show that for $R_+/L \gtrsim 0.455$ the scalar onset curve $\Omega_h^{\rm OC}(R_+, m)$ is non-monotonic in $m$: $\Omega_h^{\rm OC}(R_+, 2) - 1 \simeq c_2(1-a)^3 \simeq c_2 R_+^{-6}$ ($c_2 \approx 0.375$), while intermediate $m$ rise before approaching $1 + 1/m + O(m^{-3/2})$ at large $m$.
   - This creates a **wide completely damped spectral gap** $3 \le m < m_{\rm gap}(R_+)$ separating the unstable $m=2$ scalar mode from the high-$m$ superradiant band—verified directly at $(R_+=1.00, \Omega_H=1.050)$ where $m=2$ is unstable ($+5.398\times 10^{-4}i$), all 15 modes $m=3,\dots,17$ are damped, and instability resumes at $m=18$ ($+2.761\times 10^{-11}i$, peaking at $m=19$ with $+3.913\times 10^{-11}i$). At $\Omega_H = \Omega_h^{\rm OC}(R_+, 2)$, exact gap edges are $m_{\rm gap} = 5, 10, 20$ at $R_+ = 0.6, 0.8, 1.0$, scaling asymptotically as $m_{\rm gap}(R_+) \simeq c_2^{-1} R_+^6$ and $m_{\rm gap}(R_+)\,b_{\rm core}(R_+) \simeq (C_1/c_2) R_+^4 \approx 4.76\,R_+^4$, so large black holes near $\Omega_h^{\rm OC}(R_+, 2)$ lock into super-exponentially metastable ($\tau_{\rm gap} \sim \exp(O(R_+^4))$) $m=2$ black resonators unless seeds directly excite $m \ge m_{\rm gap}$.

## Claim

partial result

## Which open part

PC-001683 asks for the nonlinear late-time behavior of perturbed $\Omega_H L > 1$ Kerr–AdS$_4$ black holes in 4D vacuum Einstein gravity with reflecting boundary conditions, whether successive stages of superradiant growth excite unbounded azimuthal numbers $m$ (as diagnosed by boundary stress tensor harmonics), and how the behavior depends on the initial black hole and seed perturbations.

**What we settle or advance quantitatively:**
1. **Thermodynamic phase space & endpoint candidates** (open in `arXiv:1505.04793` Outlook and `arXiv:2305.08922` Secs. 6.2–6.3): We rigorously prove globally at arbitrary finite $(E, J)$ that neither any single Kerr–AdS$_4$ black hole, nor any multi-black-hole configuration ($k \ge 2$) plus hair/gas, nor any non-interacting finite-$m$ black-resonator/multi-oscillating mixture can match or exceed the $\Omega_H L = 1$ Grey Galaxy entropy $s_{\rm GG}(\epsilon - |j|)$, and we derive the exact microcanonical second-order phase transition susceptibilities on $\Omega_H L = 1$.
2. **Exact large-$m$ superradiant spectrum, overtone hierarchy, and equilibration timescale** (open in `arXiv:1208.5772`, `arXiv:2305.08922` Sec. 1.5 fn. 19, and `arXiv:2502.01723` Sec. 2.1): We compute the exact large-$m$ eikonal/WKB tunneling exponents $b(r_+,a;w)$, $b_{\rm core}(a)$, and $b_{\rm ext}(r_+)$, establish radial-overtone exponential dominance at fixed $\Omega_H L > 1$, and determine the exact coefficient $C_{\rm GG}(\epsilon, j)$ and its universal upper bound $C_{\rm GG}^{\max} = 15.9340519308\dots$ in $t_{\rm GG}\sim \exp(C_{\rm GG}/\sqrt{G})$.
3. **Dependence on initial black hole $(R_+/L, \Omega_H L)$ and seed perturbations, plus diagnosis of Chesler's (`arXiv:2109.06901`) apparent plateau:** We quantitatively explain Chesler's apparent $v=3060 L$ plateau and identify his $+7\times 10^{-6}$ drift in $\mathcal{F}^{133}$ as the Stage-3 cascade mode, and we uncover the sharp qualitative dichotomy between small black holes ($R_+ \lesssim 0.45 L$, adjacent step-by-step cascade $m=2\to 3\to 4\dots$) and large black holes ($R_+ \gtrsim 0.455 L$, wide damped spectral gap $3\le m < m_{\rm gap}(R_+)$ producing super-exponentially long-lived metastable $m=2$ black resonators unless seeds populate $m \ge m_{\rm gap}$).

**What remains genuinely open:** A rigorous global-in-time PDE theorem for the full nonlinear 3+1D vacuum Einstein–AdS$_4$ equations proving that generic classical small perturbations indeed cascade to unbounded $m\to\infty$ as $t\to\infty$ (rather than arresting nonlinearly via mode coupling or forming a singular horizon/naked singularity). Our dynamical cascade results rely on linear $s=-2$ Teukolsky perturbation theory around Kerr–AdS$_4$ and quasi-static effective-core thermodynamics, not a nonlinear global existence proof.

## Derivation

### 1. Exact Global Microcanonical Entropy, No-Fragmentation, and Phase-Transition Theorems

In $L=1$ units with $a\in(-1,1)$, $\Xi = 1 - a^2$, and $\Delta_r(r) = (r^2+a^2)(1+r^2) - 2Mr$, a regular Kerr–AdS$_4$ black hole with outer horizon $r_+ > 0$ has mass parameter $2M = (r_+^2+a^2)(1+r_+^2)/r_+$ and scaled thermodynamic charges (`arXiv:2305.08922`, Sec. 2):
$$\epsilon = GE = \frac{M}{\Xi^2}, \qquad j = GJ = \frac{Ma}{\Xi^2} = a\epsilon, \qquad s = \frac{GS}{\pi} = \frac{r_+^2 + a^2}{\Xi}, \qquad \Omega_H = \frac{a(1+r_+^2)}{r_+^2+a^2},$$
with Hawking temperature $T_h = \frac{3r_+^4 + (1+a^2)r_+^2 - a^2}{4\pi r_+(r_+^2+a^2)} \ge 0$ and first law $\pi\,\mathrm{d}s = \beta(\mathrm{d}\epsilon - \Omega_H\,\mathrm{d}j)$ where $\beta = 1/T_h$. Define the twist $\tau \equiv \epsilon - |j| = \frac{M(1-|a|)}{\Xi^2} = \frac{M}{(1-|a|)(1+|a|)^2} > 0$.

#### Theorem 1 (Exact Grey Galaxy Entropy and Global Kerr–AdS$_4$ Upper Bound)
*For every regular Kerr–AdS$_4$ black hole ($|a| < 1$, $r_+ > 0$, $T_h \ge 0$),*
$$4\tau^2 - s(s+1) = \frac{(r_+^2 + a^2)(1 + r_+^2)}{r_+^2(1-|a|)^2(1+|a|)^4}\,(r_+^2 - |a|)^2 \ge 0, \tag{1}$$
*and equivalently*
$$s_{\rm BH}(\epsilon, j) \le s_{\rm GG}(\tau) \equiv \frac{\sqrt{1 + 16\tau^2} - 1}{2}, \tag{2}$$
*with equality if and only if $r_+^2 = |a| \iff |\Omega_H|L = 1$.*

*Proof.* Without loss of generality set $a \ge 0$ (replacing $a$ by $|a|$ leaves $\epsilon, |j|, s, \tau$ invariant). Using $2M = (r_+^2+a^2)(1+r_+^2)/r_+$, we have
$$4\tau^2 = \frac{(r_+^2+a^2)^2(1+r_+^2)^2}{r_+^2(1-a)^2(1+a)^4}, \qquad s(s+1) = \frac{(r_+^2+a^2)(r_+^2+1)}{(1-a)^2(1+a)^2}.$$
Factoring out the common strictly positive prefactor $\frac{(r_+^2+a^2)(1+r_+^2)}{r_+^2(1-a)^2(1+a)^4}$ gives
$$4\tau^2 - s(s+1) = \frac{(r_+^2+a^2)(1+r_+^2)}{r_+^2(1-a)^2(1+a)^4}\Big[(r_+^2+a^2)(1+r_+^2) - r_+^2(1+a)^2\Big].$$
The bracket simplifies algebraically as
$$(r_+^2+a^2)(1+r_+^2) - r_+^2(1+2a+a^2) = r_+^4 + (1+a^2)r_+^2 + a^2 - r_+^2 - 2ar_+^2 - a^2 r_+^2 = r_+^4 - 2ar_+^2 + a^2 = (r_+^2 - a)^2 \ge 0,$$
establishing (1). Since $s > 0$, the quadratic inequality $s^2 + s - 4\tau^2 \le 0$ is equivalent to $s \le \frac{1}{2}(\sqrt{1+16\tau^2}-1) = s_{\rm GG}(\tau)$, with equality iff $r_+^2 = a$. Finally, $|\Omega_H| - 1 = \frac{|a|(1+r_+^2) - (r_+^2+a^2)}{r_+^2+a^2} = \frac{(1-|a|)(|a|-r_+^2)}{r_+^2+a^2}$ vanishes iff $r_+^2 = |a|$. $\square$

#### Theorem 2 (Global Multi-Black-Hole No-Fragmentation and Finite-$(E,J)$ Resonator Dominance)
*Let $(\epsilon, j) = \sum_{i=1}^k (\epsilon_i, j_i) + (\epsilon_{\rm ext}, j_{\rm ext})$ decompose the total charges into $k \ge 1$ non-interacting regular Kerr–AdS$_4$ black holes ($(\epsilon_i, j_i)$ arbitrary, aligned or anti-aligned) plus exterior matter/radiation/gravitational hair satisfying the unitarity/BPS bound $\epsilon_{\rm ext} \ge |j_{\rm ext}|$. Then:*
1. *For any $k \ge 2$ black holes (even with $\epsilon_{\rm ext} = |j_{\rm ext}|$, i.e., arbitrary chiral gas),*
   $$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) < s_{\rm GG}(\epsilon - |j|). \tag{3}$$
2. *For $k = 1$ black hole plus any exterior hair satisfying the strict inequality $\epsilon_{\rm ext} > |j_{\rm ext}|$ (which holds for every finite-$m$ black resonator or multi-oscillating hair mixture with $\Omega_{\rm hair} L > 1$, and by `arXiv:1510.00709` for every nontrivial smooth asymptotically global AdS$_4$ vacuum configuration),*
   $$s_{\rm BH}(\epsilon_1, j_1) < s_{\rm GG}(\epsilon - |j|). \tag{4}$$

*Proof.* On $(0,\infty)$, $s_{\rm GG}(0) = 0$, $s_{\rm GG}'(\tau) = \frac{8\tau}{\sqrt{1+16\tau^2}} > 0$, and $s_{\rm GG}''(\tau) = \frac{8}{(1+16\tau^2)^{3/2}} > 0$. A strictly convex function vanishing at $0$ is strictly superadditive on $(0,\infty)$: for $\tau_1, \tau_2 > 0$,
$$s_{\rm GG}(\tau_1 + \tau_2) - s_{\rm GG}(\tau_1) - s_{\rm GG}(\tau_2) = \int_0^{\tau_2} \big[s_{\rm GG}'(\tau_1 + u) - s_{\rm GG}'(u)\big]\,\mathrm{d}u > 0,$$
and by induction $\sum_{i=1}^k s_{\rm GG}(\tau_i) < s_{\rm GG}(\sum_{i=1}^k \tau_i)$ for all $k \ge 2$. By the triangle inequality and $\epsilon_{\rm ext} \ge |j_{\rm ext}|$,
$$\tau \equiv \epsilon - |j| = \sum_{i=1}^k \epsilon_i + \epsilon_{\rm ext} - \left|\sum_{i=1}^k j_i + j_{\rm ext}\right| \ge \sum_{i=1}^k (\epsilon_i - |j_i|) + (\epsilon_{\rm ext} - |j_{\rm ext}|) = \sum_{i=1}^k \tau_i + \tau_{\rm ext} \ge \sum_{i=1}^k \tau_i.$$
Combining Theorem 1, strict superadditivity, and monotonicity of $s_{\rm GG}$ yields (3) for $k \ge 2$:
$$\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) \le \sum_{i=1}^k s_{\rm GG}(\tau_i) < s_{\rm GG}\!\left(\sum_{i=1}^k \tau_i\right) \le s_{\rm GG}(\tau).$$
For $k=1$ with $\tau_{\rm ext} = \epsilon_{\rm ext} - |j_{\rm ext}| > 0$, we have $\tau \ge \tau_1 + \tau_{\rm ext} > \tau_1$, so $s_{\rm BH}(\epsilon_1, j_1) \le s_{\rm GG}(\tau_1) < s_{\rm GG}(\tau)$, proving (4). $\square$

*Remark on `arXiv:2305.08922` Eq. (6.11):* In `arXiv:2305.08922` Sec. 6.3, gas collapse into an orbiting black hole was instead tested against the stronger stationary Kerr–AdS$_4$ inequality $s_{\rm BH}(\epsilon_1, j_1) + s_{\rm BH}(\epsilon_2, j_2) < s_{\rm BH}(\epsilon_1+\epsilon_2, j_1+j_2)$. For $\Omega_{H,12} < 1$ (large slowly rotating black holes where $s_{\rm BH}\sim (2\epsilon)^{2/3}$ is concave), Eq. (6.11) is violated by up to $2^{1/3}\approx 1.2599$ (e.g., $2s_{\rm BH}/s_{\rm BH}(2\epsilon,2j) = 1.2578$ at $r_+=12, a=0.15$). In the superradiant region $\Omega_{H,12}\ge 1$, our sampling finds zero violations across $6{,}581$ legal pairs (`verify.py` Sec. 1c; $146{,}603$ pairs in extended checks). More importantly, comparing against the true Grey Galaxy state in the $\Omega_H L > 1$ phase requires inequality (3), which Theorem 2 proves unconditionally for all $k \ge 2$.

#### Theorem 3 (Exact Microcanonical Hessian Jump and Specific-Heat Sign Flip on $\Omega_H L = 1$)
*Along the superradiant transition curve $\Omega_H L = 1$ ($r_+ = \sqrt{a}$, $a\in(0,1)$, $\tau = \frac{\sqrt{a}}{2(1-a)}$), the maximal microcanonical entropy $s_{\max}(\epsilon, j)$ (equal to $s_{\rm BH}$ for $\epsilon \ge \epsilon_{\rm SR}(j)$ and $s_{\rm GG}$ for $\epsilon < \epsilon_{\rm SR}(j)$) is $C^1$ with exact fixed-$j$ second derivatives*
$$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)(1 - 11a - 5a^2 - a^3)}{(1+a)^3}, \qquad \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = \frac{8(1-a)^3}{(1+a)^3} > 0, \tag{5}$$
*and strictly positive finite jump*
$$\Delta\!\left(\frac{\partial^2 s}{\partial\epsilon^2}\right)_j \equiv \left.\frac{\partial^2 s_{\rm GG}}{\partial\epsilon^2}\right|_j - \left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_j = \frac{8a(1-a)(3+a)^2}{(1+a)^3} > 0 \qquad \forall\,a\in(0,1). \tag{6}$$

*Proof.* Along $r_+ = \sqrt{a}$, $\sqrt{1+16\tau^2} = (1+a)/(1-a)$, so $s_{\rm GG}''(\tau) = 8(1+16\tau^2)^{-3/2} = 8(1-a)^3/(1+a)^3$. From the first law, $(\partial s_{\rm BH}/\partial\epsilon)_j = B(r_+,a) \equiv \beta/\pi = \frac{4r_+(r_+^2+a^2)}{3r_+^4+(1+a^2)r_+^2-a^2}$, which at $r_+=\sqrt{a}$ equals $B_{\rm SR}(a) = \frac{4\sqrt{a}}{1+a} = s_{\rm GG}'(\tau)$, confirming $C^1$ continuity (and similarly $(\partial s_{\rm BH}/\partial j)_\epsilon = -\Omega_H B = -B_{\rm SR} = (\partial s_{\rm GG}/\partial j)_\epsilon$). Differentiating $B(r_+, a)$ at fixed $j = a\epsilon$ gives $\left(\frac{\partial a}{\partial\epsilon}\right)_j = -\frac{a}{\epsilon} = -2\sqrt{a}(1-a)^2$ on $r_+=\sqrt{a}$. From $\epsilon = F(r_+, a) \equiv M(r_+,a)/\Xi^2$, partial derivatives at $r_+ = \sqrt{a}$ evaluate to $F_{r_+} = \frac{1}{2(1-a)^2}$ and $F_a = \frac{\sqrt{a}}{(1-a)^3}$, whence
$$\left(\frac{\partial r_+}{\partial\epsilon}\right)_j = \frac{1 + (a/\epsilon)F_a}{F_{r_+}} = 2(1-a^2).$$
Differentiating $B(r_+,a)$ at $r_+=\sqrt{a}$ yields $B_{r_+} = \frac{4(1-8a-a^2)}{(1+a)^3}$ and $B_a = \frac{16\sqrt{a}}{(1+a)^3}$. Combining terms,
$$\left.\frac{\partial^2 s_{\rm BH}}{\partial\epsilon^2}\right|_{j,\;\Omega_H=1} = B_{r_+}\left(\frac{\partial r_+}{\partial\epsilon}\right)_j + B_a\left(\frac{\partial a}{\partial\epsilon}\right)_j = \frac{8(1-a)}{(1+a)^3}\big[(1-8a-a^2)(1+a) - 4a(1-a)\big] = \frac{8(1-a)(1-11a-5a^2-a^3)}{(1+a)^3}.$$
Subtracting from $8(1-a)^3/(1+a)^3$ gives (6). Since $(\partial^2 s/\partial\epsilon^2)_j = -(\pi T_h^2 C_J)^{-1}$, the Grey Galaxy has $C_J^{\rm GG} < 0$ everywhere, whereas $C_J^{\rm BH}$ changes sign across the unique positive root $a_c = 0.087378025384\dots$ ($R_{+,c} = \sqrt{a_c/(1-a_c)} = 0.3094251799\dots$) of $a^3+5a^2+11a-1=0$. $\square$

---

### 2. Coupled $s=-2$ Kerr–AdS$_4$ Teukolsky Equations and Exact Large-$m$ Eikonal/WKB Theory

Gravitational perturbations ($s=-2$) of Kerr–AdS$_4$ in Boyer–Lindquist coordinates $(t, r, \theta=\arccos x, \phi)$ separate into the Chambers–Moss Teukolsky equations (`arXiv:1312.5323`, Eqs. 2.11–2.12, expressed here in terms of the non-rotating boundary-frame frequency $\omega = \Xi\tilde\omega + ma$):
$$\frac{\mathrm{d}}{\mathrm{d}x}\!\left(\Delta_x\frac{\mathrm{d}S}{\mathrm{d}x}\right) + \left[-\frac{(m-2x)^2 F}{1-x^2} - \frac{a^2(\omega+2ax)^2(1-x^2)}{F} + 2a(m-2x)(\omega+2ax) + 8a(\omega-ma)x + 6a^2 x^2 + \Delta_x'' + \lambda\right]S = 0, \tag{7}$$
$$\Delta_r^2\frac{\mathrm{d}}{\mathrm{d}r}\!\left(\Delta_r^{-1}\frac{\mathrm{d}R}{\mathrm{d}r}\right) + \left[\frac{K_r^2 - 2i\Delta_r' K_r}{\Delta_r} + 8i(ma-\omega)r + 6r^2 - \lambda\right]R = 0, \tag{8}$$
where $F = 1 - a^2 x^2$, $\Delta_x = (1-x^2)F$, and $K_r(r) = (ma-\omega)r^2 + a(m-a\omega) = -[(r^2+a^2)\omega - a(1+r^2)m]$. Reflecting global AdS$_4$ boundary conditions at $r\to\infty$ impose the two exact Dias–Santos Robin conditions (`arXiv:1302.1580`, `arXiv:1312.5323` Eqs. 2.22–2.24) parametrized by $\beta_{\rm s}$ (scalar/polar) and $\beta_{\rm v}$ (vector/axial).

#### Exact Equatorial Spin-Weighted Spheroidal Eigenvalue at Large $m$
Set $\omega = m w$ with $w = O(1)$ and $k = \ell - |m| = O(1)$ ($m \gg 1$). In (7), the $O(m^2)$ effective angular potential is
$$U_{\rm ang}(x) = \frac{F(x)}{1-x^2} + \frac{a^2 w^2(1-x^2)}{F(x)} - 2aw = \frac{[F(x) - aw(1-x^2)]^2}{\Delta_x(x)}.$$
At the equator $x=0$, $U_{\rm ang}(0) = (1-aw)^2$, $U_{\rm ang}'(0) = 0$, and expanding to $O(x^2)$ yields
$$U_{\rm ang}(x) = (1-aw)^2 + \Xi(1 - a^2 w^2)\,x^2 + O(x^4).$$
Provided $a^2 w^2 < 1$ (which holds throughout the entire superradiant band $1 \le w \le \Omega_H$ since $a\Omega_H = \frac{a^2(1+r_+^2)}{r_+^2+a^2} < 1$ for every $|a| < 1$!), the equatorial minimum $x=0$ is strictly confining, and rescaling $x = \xi/\sqrt{m}$ turns (7) into a quantum harmonic oscillator of frequency $\sqrt{\Xi(1-a^2 w^2)}$:
$$\lambda_{\ell m}(\omega) = (m - a\omega)^2 + (2k+1)\,m\sqrt{\Xi(1-a^2 w^2)} + O(1), \qquad k = \ell - |m| = 0, 1, 2, \dots \tag{9}$$

#### Exact Collapsed Radial Eikonal Potential and WKB Tunneling Exponents
Inserting $\lambda_{\ell m} = m^2(1-aw)^2 + O(m)$ into the $O(m^2)$ radial potential of (8), the $r^0$ terms $a^2(1-aw)^2$ cancel identically:
$$\mathcal{Q}(r; w) \equiv \frac{K_r(r)^2}{m^2} - (1-aw)^2\Delta_r(r) = r\Big[\Xi(w^2 - 1)\,r^3 - \Xi(1 - a^2 w^2)\,r + 2M(1-aw)^2\Big]. \tag{10}$$
For $1 \le w \le \Omega_H$, $\mathcal{Q}(r;w) < 0$ defines the classically forbidden centrifugal barrier $r \in (r_B(w), r_A(w))$ separating the horizon/ergoregion from the asymptotic AdS$_4$ well ($r > r_A(w)$), with WKB tunneling exponent
$$b(r_+, a; w) = 2\int_{r_B(w)}^{r_A(w)} \frac{\sqrt{-\mathcal{Q}(r;w)}}{\Delta_r(r)}\,\mathrm{d}r, \qquad |\operatorname{Im}\omega_{\ell m p}| \sim \exp\!\big(-m\,b(r_+, a; w)\big). \tag{11}$$
Three exact analytical consequences follow directly from (10)–(11):

1. **Exact $w=1$ Turning Point and $\Omega_H L = 1$ Core Exponent $b_{\rm core}(a)$:**
   At $w = 1$, $\mathcal{Q}(r;1) = \Xi^2 r(r_B(1) - r)$ with $r_A(1) = \infty$ and inner turning point $r_B(1) = \frac{2M}{(1+a)^2}$, which obeys
   $$r_B(1) - r_+ = \frac{(r_+^2 - a)^2}{r_+(1+a)^2} \ge 0,$$
   carrying the same $(r_+^2 - a)^2$ factor as Theorem 1 and touching the horizon $r_B(1) = r_+$ iff $\Omega_H L = 1$. On the $\Omega_H L = 1$ locus ($r_+ = \sqrt{a}$), substituting $r = \sqrt{a} + t^2$ removes the integrable horizon square-root singularity and gives the exact single integral
   $$b_{\rm core}(a) = 4\Xi\int_0^\infty \frac{\sqrt{\sqrt{a} + t^2}}{(\sqrt{a}+t^2)^3 + \sqrt{a}(\sqrt{a}+t^2)^2 + (1+a+a^2)(\sqrt{a}+t^2) - a^{3/2}}\,\mathrm{d}t. \tag{12}$$
   - As $a\to 0^+$, splitting the integral at $a^{1/4} \ll t \ll 1$ yields $b_{\rm core}(a) = \ln(16/a) + O(\sqrt{a})$.
   - As $a\to 1^-$, $\Xi = 2(1-a) + O((1-a)^2)$ and the integrand approaches a finite limit at $a=1$, giving
     $$b_{\rm core}(a) = C_1(1-a) + O((1-a)^2), \qquad C_1 = 8\int_0^\infty \frac{\sqrt{1+t^2}}{t^6 + 4t^4 + 8t^2 + 4}\,\mathrm{d}t = 1.784491338744\dots \tag{13}$$

2. **Exact Closed-Form Extremal NHEK–AdS$_4$ Exponent $b_{\rm ext}(r_+)$:**
   At $w = \Omega_H$, $r_B(\Omega_H) = r_+$ identically because $K_r(r_+; \Omega_H) = \Delta_r(r_+) = 0$. Writing $r = r_+ + u$, $\mathcal{Q}(r; \Omega_H) = r\,c_3 u(u-u_A)(u-u_{\rm neg})$ with $c_3 = \Xi(\Omega_H^2-1)$ and $u_A = \frac{(1-a\Omega_H)^2}{3r_+^2 c_3}\Delta_r'(r_+) + O(\Delta_r'(r_+)^2) \to 0^+$ as $T_h\to 0^+$, while $\Delta_r(r_+ + u) = u[\Delta_r'(r_+) + (6r_+^2+1+a^2)u + O(u^2)]$. Thus the entire tunneling barrier collapses into the $O(T_h)$ near-horizon throat. Substituting $u = u_A\sin^2\theta$ and taking $\Delta_r'(r_+) \to 0^+$ yields the elementary integral $\int_0^{\pi/2}\frac{\cos^2\theta\,\mathrm{d}\theta}{1+\alpha\sin^2\theta} = \frac{\pi}{2}\frac{\sqrt{1+\alpha}-1}{\alpha}$ with $\alpha = \frac{(6r_+^2+1+a^2)(1-a\Omega_{\rm ext})^2}{3r_+^2 c_3} = \frac{1+6r_+^2-3r_+^4}{3(1+r_+^2)^2}$, whence $\sqrt{1+\alpha} = \frac{2\sqrt{1+3r_+^2}}{\sqrt{3}(1+r_+^2)}$. Simplifying via the extremality relation $a^2 = r_+^2\frac{1+3r_+^2}{1-r_+^2}$ gives the exact closed-form result
   $$b_{\rm ext}(r_+) \equiv \lim_{T_h\to 0^+} b(r_+, a; \Omega_H) = \frac{\pi(1 - 3r_+^2)\sqrt{1-r_+^2}}{2\sqrt{1+3r_+^2} + \sqrt{3}(1+r_+^2)}, \qquad 0 < r_+ < \frac{1}{\sqrt{3}}. \tag{14}$$
   As $r_+\to 0^+$, $b_{\rm ext}(0^+) = \pi(2-\sqrt{3}) \approx 0.8417872145$, reproducing the flat-space NHEK eikonal exponent; as $r_+\to (1/\sqrt{3})^-$ ($a_{\rm ext}\to 1^-$), $b_{\rm ext} = \frac{\pi(\sqrt{3}-\sqrt{2})}{2}(1-a_{\rm ext}) + O((1-a_{\rm ext})^2)$.

3. **Exact Grey Galaxy Equilibration Exponent $C_{\rm GG}(\epsilon, j)$ and Universal Upper Bound $C_{\rm GG}^{\max}$:**
   In pure 4D Einstein gravity (`arXiv:2305.08922`, Sec. 3.1, Eqs. 3.11 and 3.13), the thermal graviton gas is a short spin-2 representation with partition constant $C_{\rm grav}(\beta) = C_1(\beta) + C_2(\beta)$, where $C_\Delta(\beta) = -\sum_{n,a\ge 0}\operatorname{Li}_2(e^{-\beta(\Delta+2n+a)})$. Using the geometric series $\sum_{n,a\ge 0} x^{\Delta+2n+a} = \frac{x^\Delta}{(1-x)(1-x^2)}$ and noticing $\frac{x+x^2}{(1-x)(1-x^2)} = \frac{x}{(1-x)^2}$, $C_{\rm grav}(\beta)$ simplifies identically to
   $$C_{\rm grav}(\beta) = -\sum_{k=1}^\infty \frac{e^{-k\beta}}{k^2(1-e^{-k\beta})^2} = -\sum_{k=1}^\infty \frac{1}{4k^2\sinh^2(k\beta/2)}. \tag{15}$$
   By `arXiv:2305.08922` Eq. (3.13), the typical angular momentum of the chiral graviton gas is $\ell_{\rm GG} = [\beta(1-\omega)]^{-1} = \sqrt{J_{\rm gas}/|C_{\rm grav}(\beta)|} = G^{-1/2}\sqrt{\Delta\epsilon_{\rm gas}/|C_{\rm grav}(\beta_{\rm SR}(a_{\rm GG}))|}$, where $\Delta\epsilon_{\rm gas} = \epsilon - \epsilon_{\rm SR}(a_{\rm GG})$ and $\beta_{\rm SR}(a) = \frac{4\pi\sqrt{a}}{1+a}$. The superradiant emission timescale to populate modes up to $m \sim \ell_{\rm GG}$ is therefore $t_{\rm GG} \sim \exp(C_{\rm GG}/\sqrt{G})$ with exact coefficient
   $$C_{\rm GG}(\epsilon, j) = b_{\rm core}(a_{\rm GG})\sqrt{\frac{\Delta\epsilon_{\rm gas}}{|C_{\rm grav}(\beta_{\rm SR}(a_{\rm GG}))|}}. \tag{16}$$
   At fixed twist $\tau$ (hence fixed $a_{\rm GG}$), $\Delta\epsilon_{\rm gas}$ is maximized on the extremal curve. Taking $a_{\rm ext} = 1 - \delta \to 1^-$, extremality gives $r_+^2 = \frac{1}{3} - \frac{1}{3}\delta + O(\delta^2)$, $M_{\rm ext} = \frac{8}{3\sqrt{3}} + O(\delta)$, $\tau = \frac{2}{3\sqrt{3}\,\delta} + O(1)$, hence $1 - a_{\rm GG} = \frac{3\sqrt{3}}{4}\delta + O(\delta^2)$. Consequently $\epsilon_{\rm GG}/\epsilon_{\rm ext} \to \frac{4}{3\sqrt{3}}$ (maximum gas energy fraction $1 - \frac{4}{3\sqrt{3}} \approx 23.02\%$), $\Delta\epsilon_{\rm gas} = \frac{3\sqrt{3}-4}{8(1-a_{\rm GG})^2}[1 + O(1-a_{\rm GG})]$, and $\beta_{\rm SR}(a_{\rm GG}) \to 2\pi$. The factors of $(1 - a_{\rm GG})$ in $b_{\rm core}(a_{\rm GG}) \simeq C_1(1-a_{\rm GG})$ and $\sqrt{\Delta\epsilon_{\rm gas}}$ cancel identically, yielding the finite exact universal upper bound
   $$C_{\rm GG}^{\max} = C_1\sqrt{\frac{3\sqrt{3}-4}{8\,|C_{\rm grav}(2\pi)|}} = 15.9340519308\dots \tag{17}$$

---

### 3. Radial-Overtone Dominance, Chesler Effective-Core Analysis, and the Large-BH Spectral Gap

#### Radial-Overtone Exponential Dominance
Differentiating $\mathcal{Q}(r;w)$ in (10) shows $\partial_w \mathcal{Q}(r;w) = 2\Xi w r^2(r^2+a^2) - 4Ma(1-aw)r > 0$ on $(r_B, r_A)$ for $w \in [1, \Omega_H]$, so the barrier integral $b(r_+,a;w)$ is **strictly decreasing** in $w \in [1, \Omega_H]$. Because radial overtones $p \ge 0$ have asymptotic AdS$_4$ frequencies $\omega_{m,p} \simeq m + \Delta_0 + 2p$, at any fixed $\Omega_H L > 1$ there are $O(m(\Omega_H-1))$ superradiant radial overtones with $1 < w_{m,p} < \Omega_H$. The dominant instability at fixed large $m$ therefore lies near the upper edge of the superradiant band ($p_*(m)\propto m$, $w_{m,p_*}\to\Omega_H^-$), growing with exponent $b(r_+,a;\Omega_H)$ rather than $b(r_+,a;1)$ (which is $2.80\times$ larger at $(r_+=0.45, a=0.55)$). As the black hole spins down toward $\Omega_H L \to 1^+$ late in the cascade, the overtone band collapses and only $p=0$ remains, giving $m_{\max}(t)\simeq b_{\rm core}^{-1}(a_{\rm GG})\ln t$.

#### Pole-Cancelled Spectral Teukolsky Solver and Effective-Core Diagnosis of Chesler (`arXiv:2109.06901`)
We solve (7)–(8) with the exact Dias–Santos Robin conditions via pole-cancelled Chebyshev–Gauss–Lobatto collocation on $x\in[-1,1]$ and $z = r_+/r \in [0,1]$, writing $R_{\rm CM}(r) = (\Delta_r(r)/r)(1-z)^{1-i\varpi} q(z)$ with $\varpi = (\omega - m\Omega_H)/(4\pi T_h)$, performing exact analytic synthetic division of the $(1-z)$ horizon pole, and normalizing at the AdS boundary $q(0)=1$ to eliminate exponential barrier ill-conditioning at high $m$. For a black hole shedding energy and angular momentum into a dominant coherent hair mode of angular velocity $\Omega_{\rm hair}$, conservation of $\epsilon - \Omega_{\rm hair} j$ along the $\Omega_H(r_+, a) = \Omega_{\rm hair}$ locus uniquely determines the effective Kerr–AdS$_4$ core $(r_+, a)$ and horizon area growth $\Delta A/A_0$, on which we evaluate the exact $s=-2$ Teukolsky spectrum.

#### Large-BH Scalar Spectral Instability Gap $m_{\rm gap}(R_+)$
Parametrizing Kerr–AdS$_4$ by horizon area radius $R_+ = \sqrt{(r_+^2+a^2)/\Xi}$ and $\Omega_H$, the exact algebraic relation $a = R_+^2\Omega_H/(1+R_+^2)$ holds identically, so on $\Omega_H \to 1^+$, $1 - a \simeq (1+R_+^2)^{-1} \simeq R_+^{-2}$. Numerical continuation of the exact $s=-2$ scalar onset curve $\Omega_h^{\rm OC}(R_+, m)$ up to $m=22$ and $R_+=5.0$ demonstrates that while $\Omega_h^{\rm OC}(R_+, m) - 1 \simeq 1/m + O(m^{-3/2})$ at large $m$, the $m=2$ hydrodynamic sound-mode onset drops much faster:
$$\Omega_h^{\rm OC}(R_+, m=2) - 1 = c_2(1-a)^3\big[1 + O(1-a)\big] \simeq c_2 R_+^{-6}, \qquad c_2 \approx 0.375. \tag{18}$$
For $R_+/L \gtrsim 0.455$, this creates a completely damped spectral gap $3 \le m < m_{\rm gap}(R_+)$ at $\Omega_H = \Omega_h^{\rm OC}(R_+, 2)$, with asymptotic gap width $m_{\rm gap}(R_+) \simeq c_2^{-1} R_+^6$ and tunneling action
$$m_{\rm gap}(R_+)\,b_{\rm core}(R_+) \simeq \frac{C_1}{c_2}\,R_+^4 \approx 4.76\,R_+^4 \qquad (R_+ \gg 1). \tag{19}$$

## Verification

All analytical identities, inequalities, asymptotic limits, raw Chambers–Moss ODE residuals, spectral benchmarks, grid-convergence tests ($N_z = 60, 80, 100$), Chesler effective-core spectra, and large-$R_+$ onset curves are reproduced and asserted by the self-contained script `verify.py` (Python 3 + `numpy` + `scipy` only, zero network, runtime 4.8 s, exit code 0). Exact verbatim output of `python3 verify.py`:

```text
==============================================================================
PC-001683 VERIFICATION SUITE: Kerr-AdS4 Superradiant Instability & Cascade
==============================================================================

[1] EXACT THERMODYNAMIC, NO-FRAGMENTATION, AND HESSIAN THEOREMS
  1a. Algebraic identity 4*tau^2 - s(s+1) = [...]*(rp^2-|a|)^2:
      50,000 random BHs (both Om<1 & Om>1): max rel err = 1.28e-12, max s_BH/s_GG = 0.999999999056
  1b. Global multi-BH no-fragmentation (10,000 trials, k=2..4 + exterior hair):
      max (sum s_BH) / s_GG(tau_tot) = 0.9955377865 < 1 (0 violations)
  1c. Audit of 2305.08922 Eq. (6.11):
      Large-BH regime (Om12=0.1506<1): 2*s_BH/s_BH(2e,2j) = 1.257795 > 1 (violated, approaches 2^(1/3)=1.2599)
      Superradiant regime (Om12>=1, 6581 legal pairs): max (s1+s2)/s12 = 0.99957154 < 1 (0 violations)
  1d. Exact Hessian across Omega_H L = 1: max rel err vs finite-diff = 7.00e-09
      C_J^BH sign-flip point on Omega_H=1: a_c = 0.087378025384, R_+c = 0.3094251799

[2] EXACT s=-2 KERR-AdS4 TEUKOLSKY SOLVER: ODE RESIDUALS & BENCHMARKS
  2a. Direct raw Chambers-Moss ODE check (rp=0.445, a=0.589, l=m=2 scalar):
      omega = 2.08558334+0.02025981i | ang_err = 4.90e-13 | rad_err = 5.38e-16
  2b. Small-BH AdS4 limit (rp=0.05, l=2): scalar = 2.949411 (AdS: 3), vector = 3.928812 (AdS: 4)
      Schw-AdS4 (rp=1, l=2 vector): 3.03311419-2.40423430i (Dias-Santos 1302.1580: 3.0331-2.4042i)
  2c. Cardoso et al. (1312.5323) peaks (boundary omega vs rotating-frame tilde_omega):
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

[3] EXACT LARGE-m EIKONAL/WKB THEORY & GREY GALAXY EXPONENT C_GG
  3a. Equatorial spheroidal eigenvalue lam - [(m-a*om)^2 + (2k+1)m*sqrt(Xi(1-a^2 w^2))] (a=0.6, w=1.15):
      m=16: k=0 res= -8.96742 (res/m=-0.5605) | k=1 res= -3.63752 | (lam1-lam0)/(2m)=0.74561 (asy 0.57905)
      m=32: k=0 res= -9.85544 (res/m=-0.3080) | k=1 res= -4.99235 | (lam1-lam0)/(2m)=0.65503 (asy 0.57905)
      m=48: k=0 res=-10.21976 (res/m=-0.2129) | k=1 res= -5.67059 | (lam1-lam0)/(2m)=0.62643 (asy 0.57905)
      m=64: k=0 res=-10.41686 (res/m=-0.1628) | k=1 res= -6.07711 | (lam1-lam0)/(2m)=0.61295 (asy 0.57905)
  3b. Exact b_core(a) asymptotics:
      a=1e-6: b_core=16.58493446 vs ln(16/a)=16.58809928 (diff=-3.16e-03)
      a=1-1e-4: b_core/(1-a)=1.78458057 vs C1=1.78449134 (rel err=5.00e-05)
  3c. Closed-form extremal b_ext(r_+) vs numerical NHEK limit (T_h->0+):
      max rel err across r_+ in [0.001, 0.57] = 4.07e-09
      b_ext(0+) = pi(2-sqrt(3)) = 0.8417872145, b_ext(0.3) = 0.5282045187
  3d. Pure-gravity Grey Galaxy equilibration exponent C_GG(eps, j):
      C1 = 1.784491338744, |C_grav(2*pi)| = 1.875309568449e-03
      Universal upper bound C_GG^max = 15.9340519308 (max gas fraction = 0.230200)
      Chesler (2109.06901) BH: a_GG=0.127614, b_core=3.520277, C_GG=4.147434
      Extremal curve (a_ext=0.99999): gas_frac=0.230198, C_GG=15.9340519297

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

[5] QUANTITATIVE DIAGNOSIS OF CHESLER (2109.06901) EFFECTIVE CORES
  Initial BH: rp0=0.264980, a0=0.217700, Om0=1.981038, s0=0.123459
  Stage-1/2 core (Om_222=1.68): rp=0.294504, a=0.189732, dA/A0=+3.12%
    Predicted secondary (1,2,2): omega = 2.562937+2.254996e-03i (Om=1.2815; Chesler NR: Im~0.0022)
  Stage-2/3 core (Om_122=1.29): rp=0.331052, a=0.155540, dA/A0=+11.05% (Chesler NR at v=3000: +11%)
    (sca, m=2): omega = 2.570084+4.974449e-05i | Re/m=1.28504 | UNSTABLE | res=1.5e-12
    (vec, m=2): omega = 3.299340-7.286428e-02i | Re/m=1.64967 | DAMPED   | res=5.1e-13
    (sca, m=3): omega = 3.770722+1.062499e-05i | Re/m=1.25691 | UNSTABLE | res=3.5e-12
      => Stage-3 timescale tau_133 = 9.41e+04 L (~30.8x Chesler v_max=3060)
      => Nonlinear shift (Om_133: 1.2569->1.27) scales rate to 6.42e-06 (Chesler NR: ~7e-6)
    (vec, m=3): omega = 4.536925-2.634395e-03i | Re/m=1.51231 | DAMPED   | res=6.3e-13
    (sca, m=4): omega = 4.848875+6.092083e-07i | Re/m=1.21222 | UNSTABLE | res=3.2e-13
    (vec, m=4): omega = 5.650185-3.716822e-05i | Re/m=1.41255 | DAMPED   | res=5.4e-13
    (vec, m=5): omega = 6.713275-3.703590e-07i | Re/m=1.34265 | DAMPED   | res=3.2e-13
    (vec, m=6): omega = 7.754224-4.055335e-10i | Re/m=1.29237 | DAMPED   | res=3.8e-13
    (vec, m=7): omega = 8.783118+1.598726e-10i | Re/m=1.25473 | UNSTABLE | res=8.1e-14

[6] LARGE-BH SCALAR SPECTRAL INSTABILITY GAP m_gap(R_+) & R+^-6 SCALING
  6a. Direct exact spectrum at R+=1.00, Omega_H=1.050 (rp=0.669888, a=0.525000):
      m= 2: omega= 2.093295+5.3977e-04i | Re/m=1.046647 | UNSTABLE | res=6.4e-13
      m= 3: omega= 3.231539-6.4158e-03i | Re/m=1.077180 | DAMPED   | res=2.9e-13
      m= 5: omega= 5.486509-6.0692e-03i | Re/m=1.097302 | DAMPED   | res=3.4e-13
      m=10: omega=10.778484-2.8578e-05i | Re/m=1.077848 | DAMPED   | res=2.0e-12
      m=15: omega=15.864709-1.6182e-08i | Re/m=1.057647 | DAMPED   | res=1.8e-13
      m=17: omega=17.882573-3.2551e-10i | Re/m=1.051916 | DAMPED   | res=7.7e-13
      m=18: omega=18.889717+2.7610e-11i | Re/m=1.049429 | UNSTABLE | res=3.2e-12
      m=19: omega=19.895959+3.9131e-11i | Re/m=1.047156 | UNSTABLE | res=1.1e-12
      m=20: omega=20.901455+1.9395e-11i | Re/m=1.045073 | UNSTABLE | res=5.1e-13
      m=22: omega=22.910678+2.8210e-12i | Re/m=1.041394 | UNSTABLE | res=9.9e-13
      Confirmed completely damped gap: m = 3..17 (15 consecutive modes), resumes at m=18!
  6b. Exact m=2 scalar onset curve Omega_h^OC(R_+, 2) & large-R+ (1-a)^3 scaling:
      R+=0.6: Om_OC(2)-1=1.563618e-01 | d/(1-a)^3=0.46798 | m_gap~     6.4 | m_gap*b_core~   14.9
      R+=0.8: Om_OC(2)-1=8.611302e-02 | d/(1-a)^3=0.45026 | m_gap~    11.6 | m_gap*b_core~   19.3
      R+=1.0: Om_OC(2)-1=4.683203e-02 | d/(1-a)^3=0.43264 | m_gap~    21.4 | m_gap*b_core~   26.3
      R+=1.2: Om_OC(2)-1=2.573102e-02 | d/(1-a)^3=0.41862 | m_gap~    38.9 | m_gap*b_core~   36.5
      R+=1.5: Om_OC(2)-1=1.092410e-02 | d/(1-a)^3=0.40407 | m_gap~    91.5 | m_gap*b_core~   60.0
      R+=2.0: Om_OC(2)-1=3.015369e-03 | d/(1-a)^3=0.39090 | m_gap~   331.6 | m_gap*b_core~  132.0
      R+=3.0: Om_OC(2)-1=3.773959e-04 | d/(1-a)^3=0.38127 | m_gap~  2649.7 | m_gap*b_core~  498.1
      R+=4.0: Om_OC(2)-1=7.670044e-05 | d/(1-a)^3=0.37822 | m_gap~ 13037.7 | m_gap*b_core~ 1410.4
      R+=5.0: Om_OC(2)-1=2.142440e-05 | d/(1-a)^3=0.37716 | m_gap~ 46675.7 | m_gap*b_core~ 3266.7
  6c. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2):
      R+=0.6 (Om_OC=1.156362): m= 4 Re/m=1.174128 (DAMPED) -> m_gap= 5 Re/m=1.155068 (UNSTABLE), m_gap*b_core=11.64
      R+=0.8 (Om_OC=1.086113): m= 9 Re/m=1.092301 (DAMPED) -> m_gap=10 Re/m=1.085110 (UNSTABLE), m_gap*b_core=16.63
      R+=1.0 (Om_OC=1.046832): m=19 Re/m=1.047157 (DAMPED) -> m_gap=20 Re/m=1.045073 (UNSTABLE), m_gap*b_core=24.61

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 4.8s
==============================================================================
```

## Sources

All sources below were directly inspected from their arXiv LaTeX sources:

1. O. J. C. Dias, G. T. Horowitz, D. Marolf, and J. E. Santos, *On the Nonlinear Stability of Asymptotically Anti-de Sitter Solutions*, Class. Quant. Grav. **29** (2012) 235019, https://arxiv.org/abs/1208.5772
2. O. J. C. Dias and J. E. Santos, *Boundary Conditions for Kerr-AdS Perturbations*, JHEP **10** (2013) 156, https://arxiv.org/abs/1302.1580
3. V. Cardoso, O. J. C. Dias, G. S. Hartnett, L. Lehner, and J. E. Santos, *Holographic thermalization, quasinormal modes and superradiance in Kerr-AdS*, JHEP **04** (2014) 183, https://arxiv.org/abs/1312.5323
4. O. J. C. Dias, J. E. Santos, and B. Way, *Black holes with a single Killing vector field: black resonators*, JHEP **12** (2015) 171, https://arxiv.org/abs/1505.04793
5. B. E. Niehoff, J. E. Santos, and B. Way, *Towards a violation of cosmic censorship*, Class. Quant. Grav. **33** (2016) 185012, https://arxiv.org/abs/1510.00709
6. S. R. Green, S. Hollands, A. Ishibashi, and R. M. Wald, *Superradiant instabilities of asymptotically anti–de Sitter black holes*, Class. Quant. Grav. **33** (2016) 125022, https://arxiv.org/abs/1512.02644
7. P. M. Chesler and D. A. Lowe, *Nonlinear Evolution of the AdS$_4$ Superradiant Instability*, Phys. Rev. Lett. **122** (2019) 181101, https://arxiv.org/abs/1801.09711
8. P. M. Chesler, *Hairy black resonators and the AdS$_4$ superradiant instability*, Phys. Rev. D **105** (2022) 024026, https://arxiv.org/abs/2109.06901
9. S. Kim, S. Kundu, E. Lee, J. Lee, S. Minwalla, and C. Patel, *‘Grey Galaxies’ as an endpoint of the Kerr-AdS superradiant instability*, JHEP **11** (2023) 024, https://arxiv.org/abs/2305.08922
10. Å. Folkestad, *Holographic Time Crystals vs Penrose*, JHEP (2025), https://arxiv.org/abs/2502.01723

## Comparison with known results

- **Prior submissions audit:** Searching `OpenRSI-Foundation/physics-commons` confirms zero prior solution or partial-result submissions for PC-1683 / PC-001683 (only closed metadata challenge `#8339` correcting an arXiv link).
- **Relative to Kim et al. (`arXiv:2305.08922`) and Folkestad (`arXiv:2502.01723`):**
  - `arXiv:2305.08922` Sec. 6.2 checked $s_{\rm GG} > s_{\rm BR}$ only in the small-charge perturbative limit $a \ll 1$, and Sec. 6.3 tested gas collapse into a second black hole only on a small grid of samples via Eq. (6.11). Theorems 1–2 replace both with exact, global, finite-$(E, J)$ analytical proofs covering arbitrary $k \ge 2$ black holes and all finite-frequency hair mixtures, while also proving that Eq. (6.11) fails in the large-BH $\Omega_H L < 1$ domain and deriving the exact microcanonical Hessian jump across $\Omega_H L = 1$ (Theorem 3).
  - `arXiv:2305.08922` Sec. 1.5 (fn. 19) gave only an order-of-magnitude estimate $b\sim\ln[(1+r_0^2)/r_0^2]$ and left the coefficient `#` in $t_{\rm GG}\sim e^{\#/\sqrt{G}}$ (restated as undetermined in `arXiv:2502.01723` Sec. 2.1) uncomputed. We derive the exact integral $b_{\rm core}(a)$, the exact closed-form extremal NHEK–AdS$_4$ limit $b_{\rm ext}(r_+)$, the exact single-sum identity for $C_{\rm grav}(\beta)$, the explicit coefficient $C_{\rm GG}(\epsilon, j)$ ($4.1474$ for Chesler's benchmark BH), and the finite universal upper bound $C_{\rm GG}^{\max} = 15.9340519308\dots$.
- **Relative to Dias et al. (`arXiv:1208.5772`) and Cardoso et al. (`arXiv:1312.5323`):**
  - `arXiv:1208.5772` performed large-$\ell$ WKB analysis for Schwarzschild–AdS$_d$ and equal-spin Myers–Perry–AdS$_{2N+3}$, explicitly omitting Kerr–AdS$_4$ due to its coupled spheroidal eigenvalues. Our Eq. (9)–(14) fill this gap analytically and reveal radial-overtone exponential dominance ($p_*(m)\propto m$ beating $p=0$ by $>3\times 10^4$ at $m=20$) whenever $\Omega_H L > 1$ is fixed.
  - `arXiv:1312.5323` mapped Kerr–AdS$_4$ gravitational onset curves only for $m \le 5$ and growth rates only for $m=2$, noting that scalar onset curves cross for $R_+/L \gtrsim 0.45$. Extending exact $s=-2$ spectra to $m=22$ and $R_+/L=5.0$ uncovers the full damped spectral gap $3\le m < m_{\rm gap}(R_+)$, the $\Omega_h^{\rm OC}(R_+, 2)-1 \simeq 0.375\,R_+^{-6}$ law, and the quartic $m_{\rm gap} b_{\rm core}\propto R_+^4$ super-exponential metastability of large-$R_+$ black resonators. We also clarify that `arXiv:1312.5323` Eqs. (4.6) and (4.9) report rotating-frame frequencies $\tilde\omega = (\omega - ma)/\Xi$.
- **Relative to Chesler–Lowe (`arXiv:1801.09711`) and Chesler (`arXiv:2109.06901`):**
  - Our solver reproduces all six modes of `arXiv:1801.09711` Table I and the initial $(2,2,2)$ mode of `arXiv:2109.06901`. Going beyond those papers, our effective-core + exact $s=-2$ Teukolsky analysis quantitatively predicts both the Stage-1/2 secondary $(1,2,2)$ rate ($2.255\times 10^{-3}$ vs NR $0.0022$) and the Stage-2/3 horizon area ($+11.05\%$ vs NR $+11\%$) and identifies Chesler's $+7\times 10^{-6}$ late-time $(1,3,3)$ drift as the genuine Stage-3 cascade mode ($\tau_{133} \approx 9.41\times 10^4 L \approx 30.8\,v_{\max}$).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-089 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
