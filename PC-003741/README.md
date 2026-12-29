# PC-3741: Persistence of any continuum first-order chiral phase transition at nonzero chemical potential

## Result

We establish four analytical and quantitative results constraining the persistence of a continuum first-order chiral phase transition at nonzero chemical potential $\mu = \mu_B/3$ in three-color $(2+1)$-flavor QCD (PC-003741), spanning imaginary chemical potential ($\mu_i = 0.27\pi T$), the Roberge-Weiss (RW) plane ($\mu = i\pi T/3$), and real chemical potential ($\mu^2 > 0$):

1. **Theorem 1 — Fixed-$N_\tau$ Lattice-Spacing-Drift Curvature Theorem and Unified Resolution of the Staggered/Wilson Sign Contradiction.**
   On any lattice discretization at fixed temporal extent $N_\tau$, the implicit constraint $a\,T_c(a, m_c(a,\hat\mu^2), \hat\mu^2) = N_\tau^{-1}$ ($\hat\mu \equiv \mu/T$) forces the fixed-$N_\tau$ curvature $c_1^{(N_\tau)} \equiv d\ln m_c/d\hat\mu^2|_{N_\tau}$ to differ from the fixed-$a$ curvature $c_1^{(a)} \equiv \partial\ln m_c/\partial\hat\mu^2|_a$ by a universal lattice-spacing-drift term:
   $$c_1^{(N_\tau)} = c_1^{(a)} + \eta_a \left.\frac{d\ln a}{d\hat\mu^2}\right|_{N_\tau} = \frac{(1+\delta_a)c_1^{(a)} + 9\kappa_2 \eta_a}{1 + \delta_a + \gamma_m \eta_a}, \qquad c_{1,\mathrm{bare}}^{(N_\tau)} \equiv \left.\frac{d\ln(am_c)}{d\hat\mu^2}\right|_{N_\tau} = \frac{1+\delta_a-\gamma_m}{1+\delta_a+\gamma_m\eta_a}\,c_1^{(a)} + 9\kappa_2\,\mathcal{E}_{N_\tau},$$
   where $\eta_a \equiv \partial\ln m_c/\partial\ln a|_{\hat\mu^2}$, $\delta_a \equiv \partial\ln T_c/\partial\ln a|_{m,\hat\mu^2}$, $\gamma_m \equiv \partial\ln T_c/\partial\ln m|_{a,\hat\mu^2}$, $-9\kappa_2 \equiv \partial\ln T_c/\partial\hat\mu^2|_{a,m}$ ($\kappa_2 > 0$), and $\mathcal{E}_{N_\tau} \equiv d\ln(am_c)/d\ln(1/N_\tau)|_{\hat\mu^2}$. Whenever a cutoff-induced critical mass vanishes at a finite tricritical lattice spacing $a_{\mathrm{tric}} > 0$ via $m_c \propto (a - a_{\mathrm{tric}})^{5/2}$, $\eta_a \sim \frac{5}{2} a/(a - a_{\mathrm{tric}}) \to +\infty$ as $a \to a_{\mathrm{tric}}^+$; consequently, **even a purely $\mu$-independent UV cutoff artifact ($a_{\mathrm{tric}}' = 0$, zero continuum first-order region) necessarily produces a diverging positive fixed-$N_\tau$ curvature** as $N_\tau \to (N_\tau^{\mathrm{tric}})^-$.
   - *Unimproved staggered QCD (`2512.15418` vs `2107.12739`)*: Across all 13 overlapping $(N_\tau, N_f)$ points, $am_c(\mu_i)/am_c(0)$ reverses from $>1$ on $N_\tau=4$ ($+3.8\%$ to $+131\%$, $c_{1,\log} < 0$) to strictly $<1$ on every $N_\tau=6, 8$ point (up to $-20.2(1.0)\%$, $-19.3\sigma$ at $N_\tau=6, N_f=6$; $c_{1,\log} = +0.28\text{ to }+0.43$). Subtracting the mass-induced shift $(\partial\beta_{\mathrm{pc}}/\partial am)\Delta(am_c)$ extracted from the Appendix tables of `2512.15418` exposes a flavor-independent positive fixed-$am$ shift $\Delta\beta_{\mathrm{fixed}\,am} = +0.03985(211)$ ($N_\tau=4$), $+0.01856(28)$ ($N_\tau=6$, across 5 flavors), and $+0.01452(72)$ ($N_\tau=8$, across 3 flavors), explaining the apparent $\beta_c(\mu_i) < \beta_c(0)$ at $N_\tau=6, 8$. A scale-setting-free non-linear matched-$a$ comparison against $am_c(N_\tau^{\mathrm{eff}}, 0)$ at $N_\tau^{\mathrm{eff}} = N_\tau[1 + 9\kappa_2 (0.27\pi)^2] = 1.0971\,N_\tau$ ($\kappa_2 = 0.015$) **completely removes the sign flip across all 9 $(N_f, N_\tau)$ points**, giving matched-$a$ ratios strictly $>1$ ($1.11\text{--}3.07$) and consistently negative fixed-$a$ curvatures $c_{1,\mathrm{res}} \in [-1.04, -0.15]$.
   - *$O(a)$-improved Wilson QCD (`1504.00113` + `1411.7461` + `2001.04398`)*: From Kuramashi et al. (`2001.04398`, Table IV), $\eta_a^{(M^2)} = \partial\ln(t_0 m_{\mathrm{PS,E}}^2)/\partial\ln a$ increases monotonically from $2.171$ ($N_\tau=4\to 6$) to $3.503$ ($N_\tau=10\to 12$), with $N_\tau=6$ value $2.803(43)$ (3-point Lagrange) / $2.673(27)$ (global quadratic). Combining this with the raw $T=0$ scale tables of `1411.7461` along the $N_\tau=6$ critical line of `1504.00113` gives a pure lattice-spacing drift $+1.06\text{ to }+1.22$ (**55.2%–63.4%** of the published $\alpha_1 = +1.924(60)$ at $y=0.55$) and $+0.83\text{ to }+0.95$ (**38.4%–44.2%** of $+2.148(39)$ at $y=0.65$). Thus the fixed-$N_\tau=6$ Wilson positive curvature is heavily contaminated by lattice-spacing drift and cannot be read as a continuum positive curvature.

2. **Symanzik and Self-Consistency Audit of `2512.15418` at $\mu_i = 0.27\pi T$.**
   - Because $am_c(\mu_i) - am_c(0)$ changes sign between $N_\tau=4$ and $N_\tau=6, 8$, the 3-point tricritical interpolation $aT(am) = aT_{\mathrm{tric}} + E_1(am)^{2/5} + E_2(am)^{4/5}$ used in `2512.15418` produces a **$-6.37\sigma$ internal contradiction at $N_f=5$** ($aT_{\mathrm{tric}}(\mu_i) = 0.0765(28) < aT_{\mathrm{tric}}(0) = 0.0994(23)$, despite $am_c(\mu_i) < am_c(0)$ at both $N_\tau=6, 8$) and $-2.21\sigma$ at $N_f=4$. Dropping the sign-reversed $N_\tau=4$ coarse lattice eliminates the contradiction ($-0.75\sigma, -0.67\sigma, +0.65\sigma$ for $N_f=4, 5, 6$).
   - Replacing the Symanzik-forbidden $\mathcal{O}(a)$ polynomial ansätze of `2512.15418` Table 3 by Symanzik-allowed staggered even-power scaling $am_c = \tilde F_1 aT + \tilde F_3 (aT)^3$ improves $\chi^2/\mathrm{dof}$ by an order of magnitude at $N_f=4$ ($76.43 \to 7.66$) and $N_f=5$ ($63.13 \to 5.52$), yet **still yields strictly negative continuum $(m_c/T)_{\mathrm{cont}}$**: $-0.0650(28), -0.0628(23), -0.0546(25)$ on $N_\tau=4,6,8$, and $-0.0523(54), -0.0694(36), -0.0863(44)$ ($>9.7\sigma$ negative) from $(N_\tau=6, 8)$ alone. Even pure $\mathcal{O}(a^4)$ extrapolation on $(N_\tau=6, 8)$ gives $c_0 = -0.0104(32)$ ($-3.2\sigma$) at $N_f=4$ and $c_0 = +0.0006(21)$ ($m_c/T < 0.0048$ at 95% CL) at $N_f=5$, while 1-loop mass renormalization $Z_m(\beta_8)/Z_m(\beta_6)$ varies by $<0.7\%$.

3. **Theorems 2, 3, and 4 — 3D RG Classification and Chiral-Parity Scaling of the Coupled Chiral + Roberge-Weiss ($\mathbb{Z}_2$) Multicritical Endpoint at $\mu = i\pi T/3$.**
   - **Theorem 2 (1-Loop No-Rescue Theorem for $U(N_f)\times U(N_f) \oplus \mathbb{Z}_2$ in $d = 4-\varepsilon$):** Exact 4-coupling 1-loop RG $\beta$-functions show the biquadratic chiral–RW coupling $w$ does not enter $\beta_{u_2}$, giving the closed-form discriminant for real $u_2 \neq 0$ fixed points
     $$\Delta(N_f, w) = \frac{2}{9}\Bigl[(3 - N_f^2)\,\varepsilon^2 - \bigl((N_f^2 - 4)^2 + 11\bigr)\,w^2\Bigr].$$
     Because $(N_f^2-4)^2+11 \ge 11 > 0$, coupling to the RW $\mathbb{Z}_2$ mode strictly decreases $\Delta$ and cannot rescue a Pisarski–Wilczek runaway for $N_f > \sqrt{3}$ ($N_f=2$ with restored $U(1)_A$, or $N_f=3$ at $m_s=0$) in the $\varepsilon$-expansion; all $u_2=0$ fixed points are strictly IR-unstable in $u_2$ ($\omega_{u_2} = -0.2500, -0.2941$ for $N_f=2$; $-0.5385, -0.5556$ for $N_f=3$).
   - **Theorem 3 (Non-Perturbative 3D Stability Dichotomy and Staggered–Continuum Universality Mismatch):** For any 3D chiral CFT coupled to the 3D Ising RW order parameter via $w\,\epsilon_{\mathrm{ch}}\,\epsilon_{\mathbb{Z}_2}$, the decoupled fixed point is IR-stable if and only if $y_w^{\mathrm{dec}} = 1/\nu_{\mathrm{ch}} + 1/\nu_{\mathbb{Z}_2} - 3 < 0$, i.e. $\nu_{\mathrm{ch}} > \nu_{\mathrm{crit}} = 1/\Delta_\epsilon^{\mathbb{Z}_2} = 0.707902(5)$ (`1603.04436`).
     - In **continuum $(2+1)$-flavor QCD with broken $U(1)_A$** ($O(4)\oplus\mathbb{Z}_2$, $\nu_{O(4)} = 0.74817(20)$ from `2112.03783`), $y_w^{\mathrm{dec}} = -0.07603(36) < 0$ (**IR-stable**). This yields a sharp dynamical dichotomy separated by the isotropic $O(5)$ separatrix at $w > 0$: weak repulsive coupling ($0 < w < w_{\mathrm{sep}}$) flows to a **second-order decoupled tetracritical point** (no continuum first-order chiral region at $m_l > 0$), whereas strong repulsive coupling ($w > w_{\mathrm{sep}}$) triggers a **fluctuation-induced first-order transition**, generating a finite continuum first-order chiral region $0 \le m_l < m_l^{\mathrm{tric}}(i\pi T/3)$ even if $\mu = 0$ is second order.
     - On **finite-$a$ staggered lattices** ($O(2)\oplus\mathbb{Z}_2$, $\nu_{O(2)} = 0.67169(7)$ from `1912.03324`), $y_w^{\mathrm{dec}} = +0.07616(16) > 0$ (**IR-unstable**), and the isotropic $O(3)$ fixed point is also IR-unstable ($\Delta_{t_4}^{O(3)} < 2.99056 \implies y_{t_4}^{O(3)} > 0.00944 > 0$, `2011.14647`), leaving the 3D biconical fixed point ($\nu_{\mathrm{bi}} = 0.70(3)$, `cond-mat/0209580`) as the unique stable candidate. Hence taking $m_l \to 0$ at fixed $a$ with staggered fermions (`1807.02106`, `2205.12707`) probes the **opposite RG stability sign and wrong multicritical universality class** relative to continuum QCD.
   - **Theorem 4 (Chiral-Parity Scaling Test of $T_{\mathrm{RW}}(H)$ on HISQ Data `2205.12707`):** Exact chiral parity ($m_l \to -m_l$ at fixed $\operatorname{Im} L$) forces $T_{\mathrm{RW}}(H)$ to be even in $H = m_l/m_s$.
     - If $T_{\mathrm{RW}}(0) > T_\chi(0)$ (gapped chiral sector): $T_{\mathrm{RW}}(H) = T_{\mathrm{RW}}(0) + c_2 H^2 + \mathcal{O}(H^4)$ ($p=2$), which is **rejected at $5.5\sigma$** ($\chi^2 = 30.36$, $\mathrm{dof}=1$, $p_{\mathrm{val}} = 3.60 \times 10^{-8}$) by the HISQ data of `2205.12707`.
     - If $T_{\mathrm{RW}}(0) < T_\chi(0)$ (broken chiral phase): an exact 3D $O(N)$ Ward-identity cancellation removes the $|H|^{1/2}$ Goldstone singularity from $\bar\phi^2 + \langle\vec\pi^2\rangle = \partial f/\partial r_\phi$, leaving a linear $|H|^1$ cusp ($p=1$), which is **disfavored at $2.6\sigma$** ($\chi^2 = 6.57$, $p_{\mathrm{val}} = 1.03 \times 10^{-2}$).
     - If $T_{\mathrm{RW}}(0) = T_\chi(0)$ (coinciding multicritical point): the singular chiral energy density shifts $T_{\mathrm{RW}}$ as $|H|^{(1-\alpha_{\mathrm{ch}})/(\beta\delta)_{\mathrm{ch}}}$, giving $p = 0.6091$ for $O(2)\times\mathbb{Z}_2$ ($\chi^2 = 0.0002$, $T_{\mathrm{RW}}(0) = 194.69(10)\text{ MeV}$) and $p = 0.6702$ for $O(4)\times\mathbb{Z}_2$ ($\chi^2 = 0.23$, $T_{\mathrm{RW}}(0) = 195.02(10)\text{ MeV}$), matching the free-exponent fit $p = 0.606^{+0.131}_{-0.118}$, $T_{\mathrm{RW}}(0) = 194.67^{+0.65}_{-0.92}\text{ MeV}$.

4. **Real-$\mu$ Tricritical-Scaling Audit of `2507.21680` (DSE CEP Data).**
   Via the Gell-Mann–Oakes–Renner relation ($m_l \propto m_\pi^2$), mean-field tricritical scaling predicts $\mu_B^{\mathrm{CEP}}(m_\pi) = \mu_B^{\mathrm{tri}} + A'\,m_\pi^{4/5} + B'\,m_\pi^{8/5}$, not linear scaling in $m_\pi$. Reanalyzing the four $N_f=2+1$ DSE points ($m_\pi \in \{55, 80, 110, 140\}\text{ MeV}$) of `2507.21680` shows that leading-order tricritical scaling ($m_\pi^{4/5}$) worsens the RMS residual relative to a linear fit ($4.87\text{ MeV}$ vs $4.08\text{ MeV}$, $\mu_B^{\mathrm{tri}} = 439.8$ vs $465.5\text{ MeV}$), whereas NLO tricritical scaling ($2.81\text{ MeV}$, $\mu_B^{\mathrm{tri}} = 506.0\text{ MeV}$) and analytic-in-$m_l$ scaling $\propto m_\pi^2$ ($3.41\text{ MeV}$, $\mu_B^{\mathrm{tri}} = 516.7\text{ MeV}$) both outperform LO scaling. Consequently, $m_\pi \in [55, 140]\text{ MeV}$ is not yet in the asymptotic leading-order tricritical scaling window, leaving a $>75\text{ MeV}$ systematic spread on $\mu_B^{\mathrm{tri}}$.

**What is proved and what remains open:** Theorems 1–4 and the statistical/Symanzik audits are rigorously proved within their stated mathematical and effective-field-theory hypotheses (implicit differentiation, 1-loop $4-\varepsilon$ RG, non-perturbative 3D CFT operator dimensions, and Ward-identity scaling). They do **not** settle PC-003741 completely: determining the actual non-perturbative sign and strength of the continuum chiral–RW coupling $w$ relative to $w_{\mathrm{sep}}$ at $\mu = i\pi T/3$, controlling $N_\tau > 8$ chirally symmetric lattice extrapolations at imaginary $\mu$, and proving or disproving a real-$\mu$ continuum CEP / chiral-limit tricritical point remain open.

## Claim

partial result

## Which open part

PC-003741 asks whether any continuum first-order chiral phase transition survives in $(2+1)$-flavor QCD at nonzero real $\mu$ or imaginary $\mu$ ($|\operatorname{Im}\mu|/T \le \pi/3$), and in which $(\mu, m_l, m_s)$ range. That full continuum question remains open. Our four results provide a rigorous partial resolution addressing four explicit open sub-questions of PC-003741 and its three listed sources:

1. **Curvature sign of the chiral critical surface around $\mu = 0$ and cutoff-vs-density mixing (`2111.03590` Sec. 4.2; `2512.15418` Sec. 4–5):** Philipsen (`2111.03590` Sec. 4.2) highlighted the conflicting signs of the chiral critical surface curvature between coarse staggered ($c_1 < 0$) and $N_\tau=6$ clover Wilson ($\alpha_1 > 0$, `1504.00113`), while `2512.15418` observed a sign flip between $N_\tau=4$ and $N_\tau=6, 8$ in unimproved staggered QCD without quantifying it. Theorem 1 proves this sign reversal is a universal consequence of fixed-$N_\tau$ lattice-spacing drift whenever $\eta_a$ grows near a finite-$a$ tricritical point, and quantitatively reconciles both staggered and Wilson datasets.
2. **Reliability of the imaginary-$\mu$ continuum extrapolation (`2512.15418` Sec. 4–5):** `2512.15418` used 3-point $(N_\tau=4,6,8)$ tricritical interpolations and $\mathcal{O}(a)$-containing polynomial fits (Table 3) to conclude the first-order region at $\mu_i = 0.27\pi T$ vanishes before the continuum. Our Symanzik and self-consistency audit exposes a $-6.37\sigma$ bias caused by including the sign-reversed $N_\tau=4$ point, verifies that Symanzik-allowed $\mathcal{O}(a^2)$ scaling on $(N_\tau=6, 8)$ still excludes a positive continuum mass by $>9.7\sigma$, and derives explicit $\mathcal{O}(a^4)$ upper bounds.
3. **Nature, stability, and universality class of the chiral + Roberge-Weiss junction at $\mu = i\pi T/3$ (`2111.03590` Sec. 4.2; `2205.12707` Sec. IV):** Both Philipsen (`2111.03590`) and Cuteri et al. (`2205.12707`) left open whether $T_{\mathrm{RW}} = T_\chi$ at $m_l = 0, \mu = i\pi T/3$ yields a continuum second-order multicritical point or a first-order chiral region, and which universality class governs it. Theorems 2–4 supply the exact $4-\varepsilon$ no-rescue theorem for $U(N_f)\times U(N_f)\oplus\mathbb{Z}_2$, the exact non-perturbative 3D decoupled-FP stability dichotomy showing opposite stability signs for continuum $O(4)\oplus\mathbb{Z}_2$ vs finite-$a$ staggered $O(2)\oplus\mathbb{Z}_2$, and a $5.5\sigma$ chiral-parity scaling exclusion of $T_{\mathrm{RW}}(0) > T_\chi(0)$ on the HISQ data of `2205.12707`.
4. **Extrapolation of the real-$\mu$ CEP to the chiral-limit tricritical point (`2507.21680` Sec. 3–4):** Bernhardt & Fischer (`2507.21680`) noted that their linear-in-$m_\pi$ extrapolation to $(T^{\mathrm{tri}}, \mu_B^{\mathrm{tri}})$ was tentative. Our tricritical-scaling audit tests the exact $m_\pi^{4/5}$ and $m_\pi^{8/5}$ GMOR forms against their published points and quantifies the systematic uncertainty from non-asymptotic pion masses.

## Derivation

### 1. Theorem 1: Exact Fixed-$N_\tau$ Lattice-Spacing-Drift Curvature Theorem

Consider a lattice regularization of $(2+1)$- or $N_f$-flavor QCD with bare lattice spacing $a$ (defined along a line of constant physics or scale $t_0, r_1$), renormalized critical quark mass $m_c(a, \hat\mu^2)$ bounding the chiral first-order region at dimensionless chemical potential $\hat\mu \equiv \mu/T$ (with $\hat\mu^2 = \mu_B^2/(9T^2)$), and transition temperature $T_c(a, m, \hat\mu^2)$ evaluated on the critical surface. Define the four local logarithmic partial derivatives at $\hat\mu^2$:
$$\eta_a \equiv \left.\frac{\partial\ln m_c}{\partial\ln a}\right|_{\hat\mu^2}, \qquad c_1^{(a)} \equiv \left.\frac{\partial\ln m_c}{\partial\hat\mu^2}\right|_{a}, \qquad \delta_a \equiv \left.\frac{\partial\ln T_c}{\partial\ln a}\right|_{m,\hat\mu^2}, \qquad \gamma_m \equiv \left.\frac{\partial\ln T_c}{\partial\ln m}\right|_{a,\hat\mu^2},$$
and the standard transition-temperature curvature $\kappa_2$ via $\partial\ln T_c/\partial(\mu_B/T)^2|_{a,m} = -\kappa_2$, so $\partial\ln T_c/\partial\hat\mu^2|_{a,m} = -9\kappa_2$.

Along any fixed-$N_\tau$ slice, the critical locus satisfies the implicit identity
$$\ln a + \ln T_c\bigl(a, m_c(a, \hat\mu^2), \hat\mu^2\bigr) = -\ln N_\tau = \text{const.}$$
Differentiating totally with respect to $\hat\mu^2$ at fixed $N_\tau$ gives
$$\left(1 + \delta_a + \gamma_m \eta_a\right)\left.\frac{d\ln a}{d\hat\mu^2}\right|_{N_\tau} + \gamma_m c_1^{(a)} - 9\kappa_2 = 0 \implies \left.\frac{d\ln a}{d\hat\mu^2}\right|_{N_\tau} = \frac{9\kappa_2 - \gamma_m c_1^{(a)}}{1 + \delta_a + \gamma_m \eta_a}.$$
Substituting this into $c_1^{(N_\tau)} \equiv d\ln m_c/d\hat\mu^2|_{N_\tau} = c_1^{(a)} + \eta_a\,(d\ln a/d\hat\mu^2|_{N_\tau})$ yields the exact physical-mass curvature relation:
$$c_1^{(N_\tau)} = \frac{(1 + \delta_a)\,c_1^{(a)} + 9\kappa_2\,\eta_a}{1 + \delta_a + \gamma_m\,\eta_a}. \tag{1}$$
For bare lattice masses $am_c$ (neglecting weak anomalous-dimension running $\partial\ln Z_m/\partial\ln a$, verified to be $<0.7\%$ between $N_\tau=6$ and $8$ below), differentiating $\ln(am_c)$ along fixed $\hat\mu^2$ with respect to $\ln(1/N_\tau)$ yields the directly measurable $N_\tau$-elasticity
$$\mathcal{E}_{N_\tau} \equiv \left.\frac{d\ln(am_c)}{d\ln(1/N_\tau)}\right|_{\hat\mu^2} = \frac{1 + \eta_a}{1 + \delta_a + \gamma_m \eta_a},$$
and adding $d\ln a/d\hat\mu^2|_{N_\tau}$ to Eq. (1) gives the exact bare-mass fixed-$N_\tau$ curvature identity:
$$c_{1,\mathrm{bare}}^{(N_\tau)} \equiv \left.\frac{d\ln(am_c)}{d\hat\mu^2}\right|_{N_\tau} = \frac{1 + \delta_a - \gamma_m}{1 + \delta_a + \gamma_m \eta_a}\,c_1^{(a)} + 9\kappa_2\,\mathcal{E}_{N_\tau}. \tag{2}$$

**Corollary (Tricritical Curvature-Sign Divergence):** Suppose the finite-$a$ first-order chiral region terminates at a nonzero tricritical lattice spacing $a_{\mathrm{tric}}(\hat\mu^2) > 0$, obeying mean-field tricritical scaling $m_c(a,\hat\mu^2) = A(\hat\mu^2)\,[a - a_{\mathrm{tric}}(\hat\mu^2)]^{5/2}\bigl[1 + \mathcal{O}(a - a_{\mathrm{tric}})\bigr]$ for $a \to a_{\mathrm{tric}}^+$. Then
$$\eta_a = \frac{5}{2}\frac{a}{a - a_{\mathrm{tric}}} + \mathcal{O}(1), \qquad c_1^{(a)} = -\frac{5}{2}\frac{a_{\mathrm{tric}}'}{a - a_{\mathrm{tric}}} + \mathcal{O}(1),$$
where $a_{\mathrm{tric}}' \equiv da_{\mathrm{tric}}/d\hat\mu^2$. Because $T_c(a, m_c(a,\hat\mu^2), \hat\mu^2) = T_{\mathrm{tric}}(a,\hat\mu^2) + \mathcal{O}(m_c^{2/5})$ has finite derivative $d\ln(aT_E)/d\ln a = 1 + \delta_a + \gamma_m\eta_a = \mathcal{O}(1)$ as $a \to a_{\mathrm{tric}}^+$ (since $\gamma_m \propto m_c \partial T_c/\partial m_c \propto (a-a_{\mathrm{tric}})^{3/2}\cdot(a-a_{\mathrm{tric}})^{-3/2}$ stays finite or vanishes if $T_E$ is smooth in $a$), substituting into Eq. (1) yields the singular leading divergence:
$$c_1^{(N_\tau)} \underset{a \to a_{\mathrm{tric}}^+}{\sim} \frac{5}{2}\,\frac{a_{\mathrm{tric}}}{a - a_{\mathrm{tric}}}\,\frac{1}{1 + \delta_a + \gamma_m\eta_a}\left(\frac{9\kappa_2}{1+\delta_a} - \frac{a_{\mathrm{tric}}'}{a_{\mathrm{tric}}}\right)(1+\delta_a) = \frac{5}{2}\,\frac{a_{\mathrm{tric}}}{a - a_{\mathrm{tric}}}\,\frac{d\ln N_\tau^{\mathrm{tric}}}{d\hat\mu^2}. \tag{3}$$
In particular, even if the cutoff artifact is completely $\mu$-independent ($a_{\mathrm{tric}}' = 0$, no continuum first-order region at any $\mu$), since $\kappa_2 > 0$ and $1+\delta_a > 0$, $c_1^{(N_\tau)}$ **necessarily diverges to $+\infty$** as $a \to a_{\mathrm{tric}}^+$, flipping sign from negative on coarse lattices (small $\eta_a$, where negative $c_1^{(a)}$ can dominate) to strongly positive on finer lattices (large $\eta_a$, where $9\kappa_2\eta_a$ dominates).

#### Application 1A: Unimproved Staggered QCD (`2512.15418` vs `2107.12739`)

Using the verbatim ancillary files `anc/data.dat` ($\mu_i = 0.27\pi T$, $\hat\mu^2 = -(0.27\pi)^2 = -0.719494$) and `anc/data_mui0.dat` ($\mu_i = 0$) of `2512.15418`, there are 13 matched $(N_\tau, N_f)$ pairs. On every $N_\tau = 4$ pair ($N_f \in \{2.1, 2.2, 4, 5, 6\}$), $am_c(\mu_i) > am_c(0)$ (effective log curvature $c_{1,\log} \equiv \ln[am_c(\mu_i)/am_c(0)]/\hat\mu^2 < 0$, from $-0.052(17)$ at $N_f=6$ to $-1.164(119)$ at $N_f=2.1$). On every $N_\tau = 6$ and $N_\tau = 8$ pair, the sign reverses completely ($am_c(\mu_i) < am_c(0)$, $c_{1,\log} > 0$), reaching $-15.8\sigma$ at $(N_\tau=6, N_f=5)$, $-19.3\sigma$ at $(N_\tau=6, N_f=6)$, and $-5.6\sigma$ at $(N_\tau=8, N_f=5)$.

To confirm that this sign reversal is driven by the thermal shift $T_c(\mu_i) > T_c(0)$ forcing a finer lattice spacing $a(\mu_i) < a(0)$ at fixed $N_\tau$, we perform two independent tests:

1. **Direct $\Delta\beta_c$ thermal-shift decomposition (zero scale-setting model):** From the Appendix tables (`nt4/nt6/nt8-statistsics-table.tex`) of `2512.15418`, we extract the local slope $\partial\beta_{\mathrm{pc}}/\partial(am)$ at the largest simulated aspect ratio for each $(N_\tau, N_f)$ and decompose $\Delta\beta_c = \beta_c(\mu_i) - \beta_c(0)$ into mass-shift and fixed-$am$ thermal pieces:
   $$\Delta\beta_{\mathrm{fixed}\,am} = \Delta\beta_c - \left.\frac{\partial\beta_{\mathrm{pc}}}{\partial(am)}\right|_{N_\tau,\mu_i}\bigl[am_c(\mu_i) - am_c(0)\bigr].$$
   Even where raw $\Delta\beta_c < 0$ (e.g. $-0.00181$ at $N_\tau=6, N_f=5$; $-0.01212$ at $N_\tau=6, N_f=6$; $-0.00807$ at $N_\tau=8, N_f=6$), subtracting the large negative mass shift reveals a strictly positive, flavor-independent thermal shift:
   - $N_\tau = 4$: $\Delta\beta_{\mathrm{fixed}\,am} = +0.03985 \pm 0.00211$ (across $N_f=4,5,6$),
   - $N_\tau = 6$: $\Delta\beta_{\mathrm{fixed}\,am} = +0.01856 \pm 0.00028$ (across $N_f=3.0,3.6,4,5,6$),
   - $N_\tau = 8$: $\Delta\beta_{\mathrm{fixed}\,am} = +0.01452 \pm 0.00072$ (across $N_f=4,5,6$).
   With the non-perturbative unimproved-staggered $\beta$-function $d\ln(1/a)/d\beta \approx 5.4$ at $\beta \approx 5.1$ (`1909.12253`), $\Delta\beta_{\mathrm{fixed}\,am} \approx 0.0186$ corresponds directly to $\Delta\ln T_c \approx +0.10$, matching $9\kappa_2(0.27\pi)^2 = +0.0971$ for $\kappa_2 = 0.015$.

2. **Scale-setting-free non-linear matched-$a$ test and linearized drift subtraction:** Because unimproved staggered lattices at $N_f \ge 4$ exhibit strong sea-quark-mass dependence in $a(\beta, am)$ (`2501.19251`), converting bare $am_c$ via a $m$-independent 2-loop $\beta$-function is unreliable across varying $am$. Instead, since $a(\mu_i) = [N_\tau T_c(\mu_i)]^{-1}$ while $a(0) = [N_\tau^{\mathrm{eff}} T_c(0)]^{-1}$, matching $a(\mu_i) = a(0)$ corresponds directly to comparing $am_c(N_\tau, \mu_i)$ against $am_c(N_\tau^{\mathrm{eff}}, 0)$ at $N_\tau^{\mathrm{eff}} = N_\tau\,[1 + 9\kappa_2 (0.27\pi)^2] = 1.0971\,N_\tau$ ($\kappa_2 = 0.015$), using smooth 3-point $(N_\tau=4,6,8)$ interpolations of $am_c(N_\tau, 0)$ (both tricritical $(am_c)^{2/5}(1/N_\tau)$ and log-quadratic $\ln(am_c)(\ln(1/N_\tau))$).

| $N_f$ | $N_\tau$ | Raw $\frac{am_c(\mu_i)}{am_c(0)}$ | Matched-$a$ ratio (tric / log) | $\mathcal{E}_{N_\tau}$ | Raw $c_{1,\log}$ | Drift $9\kappa_2\mathcal{E}_{N_\tau}$ | Residual $c_{1,\mathrm{res}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | $1.083$ | $1.348$ / $1.270$ | $1.22$ | $-0.111$ | $+0.164$ | $-0.276$ |
| 4 | 6 | $0.766$ | $1.271$ / $1.344$ | $5.57$ | $+0.370$ | $+0.751$ | $-0.381$ |
| 4 | 8 | $0.910$ | $3.068$ / $2.125$ | $8.65$ | $+0.131$ | $+1.168$ | $-1.037$ |
| 5 | 4 | $1.063$ | $1.283$ / $1.257$ | $1.51$ | $-0.085$ | $+0.203$ | $-0.288$ |
| 5 | 6 | $0.797$ | $1.178$ / $1.202$ | $4.13$ | $+0.316$ | $+0.558$ | $-0.242$ |
| 5 | 8 | $0.820$ | $1.633$ / $1.471$ | $6.00$ | $+0.275$ | $+0.810$ | $-0.535$ |
| 6 | 4 | $1.038$ | $1.218$ / $1.209$ | $1.41$ | $-0.052$ | $+0.190$ | $-0.242$ |
| 6 | 6 | $0.798$ | $1.114$ / $1.124$ | $3.47$ | $+0.314$ | $+0.468$ | $-0.154$ |
| 6 | 8 | $0.732$ | $1.241$ / $1.181$ | $4.93$ | $+0.433$ | $+0.665$ | $-0.232$ |

Across all 9 points, the matched-$a$ ratio is strictly $> 1$ (no sign flip anywhere!) and the drift-subtracted curvature $c_{1,\mathrm{res}} = c_{1,\log} - 9\kappa_2\mathcal{E}_{N_\tau}$ is uniformly negative. Thus the apparent positive curvature at $N_\tau = 6, 8$ in `2512.15418` is an exact manifestation of Eq. (2) as $\mathcal{E}_{N_\tau}$ climbs from $1.2\text{--}1.5$ ($N_\tau=4$) to $4.9\text{--}8.7$ ($N_\tau=8$).

#### Application 1B: $O(a)$-Improved Wilson QCD (`1504.00113` + `1411.7461` + `2001.04398`)

Jin et al. (`1504.00113`) measured $(m_{\mathrm{PS,E}}(\mu)/m_{\mathrm{PS,E}}(0))^2 = 1 + \alpha_1(\mu/\pi T_E(0))^2 + \alpha_2(\mu/\pi T_E(0))^4$ on fixed $N_\tau=6$ for $N_f=3$ clover Wilson fermions, finding positive $\alpha_1 = +1.924(60)$ (LCP $y \equiv \sqrt{t_0}m_{\mathrm{PS}} = 0.55$) and $+2.148(39)$ ($y = 0.65$). Applying Eq. (1) directly in physical flow units $t_0$:
$$\alpha_1^{(N_\tau=6)} = \alpha_1^{(a)} + \eta_a^{(M^2)} \left.\frac{d\ln a_{\mathrm{LCP}}}{d(\mu/\pi T_E(0))^2}\right|_{N_\tau=6}, \qquad \eta_a^{(M^2)} \equiv \left.\frac{\partial\ln(t_0 m_{\mathrm{PS,E}}^2)}{\partial\ln a}\right|_{\mu=0}.$$
From the five $N_\tau \in \{4, 6, 8, 10, 12\}$ endpoints of Kuramashi et al. (`2001.04398`, Table IV), where $a/\sqrt{t_0} = (N_\tau \sqrt{t_0} T_E)^{-1}$, the secant slopes of $\ln(t_0 m_{\mathrm{PS,E}}^2)$ vs $\ln(a/\sqrt{t_0})$ rise monotonically: $2.171$ ($4\to 6$), $3.344$ ($6\to 8$), $3.365$ ($8\to 10$), and $3.503$ ($10\to 12$), giving at $N_\tau=6$: $\eta_a^{(M^2)} = 2.803(43)$ (3-point Lagrange) or $2.673(27)$ (global weighted quadratic). From Table I of `1504.00113` ($\beta_E(a\mu)$ drops from $1.72470$ at $a\mu=0$ to $1.70950$ at $a\mu=0.19$) combined directly with the raw $T=0$ $(\kappa, \sqrt{t_0}/a, am_{\mathrm{PS}})$ scale tables at $\beta \in \{1.70, 1.73, 1.75\}$ in Appendix A of `1411.7461` (avoiding the poorly fitted $\beta=1.73$ polynomial $\chi^2/\mathrm{dof}=31.94$ in `1411.7461`), the lattice spacing increases along the real-$\mu$ critical line at rate:
- $y = 0.55$: $d\ln a_{\mathrm{LCP}}/d(\mu/\pi T_E(0))^2 = 0.397$ (raw linear $[1.70, 1.73]$) to $0.435$ (raw quadratic $[1.70, 1.75]$) $\implies$ pure drift $= +1.062\text{ to }+1.220$ (**55.2%–63.4%** of $+1.924(60)$);
- $y = 0.65$: $d\ln a_{\mathrm{LCP}}/d(\mu/\pi T_E(0))^2 = 0.309$ to $0.339$ $\implies$ pure drift $= +0.825\text{ to }+0.949$ (**38.4%–44.2%** of $+2.148(39)$).

Furthermore, because $\eta_a^{(M^2)}$ grows from $2.8$ ($N_\tau=6$) to $3.5$ ($N_\tau=10\to 12$) as $N_\tau$ increases toward the putative finite-$a$ endpoint, fixed-$N_\tau$ Wilson measurements of $\alpha_1$ are systematically inflated by drift and do not establish a continuum positive curvature.

---

### 2. Statistical, Symanzik, and Self-Consistency Audit of `2512.15418`

#### 2A. $N_\tau = 4$ Contamination of 3-Point Tricritical Extrapolations

In `2512.15418`, the continuum fate at $\mu_i = 0.27\pi T$ was tested by solving the exact 3-point ($N_\tau=4,6,8$) tricritical interpolation $aT(am) = aT_{\mathrm{tric}} + E_1 (am)^{2/5} + E_2 (am)^{4/5}$ (form `E`). Monte Carlo propagation of the published ancillary uncertainties (`anc/data.dat` vs `anc/data_mui0.dat`) exposes a sharp internal contradiction caused by the sign-reversed $N_\tau=4$ datum:

| $N_f$ | Fit form | $aT_{\mathrm{tric}}(\mu=0)$ | $aT_{\mathrm{tric}}(\mu_i)$ | Difference $\Delta(aT_{\mathrm{tric}})$ | Tension |
|---:|:---|---:|---:|---:|---:|
| 4 | 3-pt `E` ($N_\tau=4,6,8$) | $0.1053(42)$ | $0.0889(61)$ | $-0.0164(74)$ | $-2.21\sigma$ |
| 4 | 2-pt LO ($N_\tau=6,8$) | $0.0921(39)$ | $0.0876(46)$ | $-0.0045(61)$ | $-0.75\sigma$ |
| 5 | 3-pt `E` ($N_\tau=4,6,8$) | $0.0994(23)$ | $0.0765(28)$ | $-0.0229(36)$ | **$-6.37\sigma$** |
| 5 | 2-pt LO ($N_\tau=6,8$) | $0.0723(11)$ | $0.0709(18)$ | $-0.0014(21)$ | $-0.67\sigma$ |
| 6 | 3-pt `E` ($N_\tau=4,6,8$) | $0.1014(118)$ | $0.0777(28)$ | $-0.0236(122)$ | $-1.94\sigma$ |
| 6 | 2-pt LO ($N_\tau=6,8$) | $0.0576(89)$ | $0.0635(15)$ | $+0.0059(90)$ | $+0.65\sigma$ |

Because $am_c(\mu_i) > am_c(0)$ at $N_\tau=4$ whereas $am_c(\mu_i) < am_c(0)$ at both $N_\tau=6, 8$, the curvature $E_2$ of the 3-point curve is artificially forced negative at $\mu_i$, dragging $aT_{\mathrm{tric}}(\mu_i)$ well below $aT_{\mathrm{tric}}(0)$ ($-6.37\sigma$ at $N_f=5$) even though the finer lattices have strictly smaller $am_c(\mu_i)$. Excluding the coarse $N_\tau=4$ slice removes this artifact completely across all three flavors ($|\Delta| < 0.8\sigma$).

#### 2B. Symanzik-Allowed Even-Power Continuum Fits and Renormalization Check

Unimproved staggered fermions have exact remnant chiral symmetry $U(1)_\epsilon$ preventing additive mass renormalization and forbidding $\mathcal{O}(a)$ discretization artifacts; therefore $m_c/T = (m_c/T)_{\mathrm{cont}} + c_2 (aT)^2 + c_4 (aT)^4 + \dots$, i.e., $am_c = \tilde F_1\,aT + \tilde F_3\,(aT)^3 + \tilde F_5\,(aT)^5 + \dots$. Table 3 of `2512.15418` instead fitted Symanzik-forbidden $\mathcal{O}(a)$ combinations $\tilde F_1 aT + \tilde F_2 (aT)^2$ and $\tilde F_2 (aT)^2 + \tilde F_3 (aT)^3$. Re-fitting the published `2512.15418` data with Symanzik-allowed scaling gives:

| $N_f$ ($\mu_i$) | Table 3 $\chi^2$ (LO+NLO / NLO+NNLO) | Symanzik $\tilde F_1 aT + \tilde F_3(aT)^3$: $\tilde F_1$ ($\chi^2$) | $(N_\tau=6,8)$ $\mathcal{O}(a^2)$: $c_0$ | $(N_\tau=6,8)$ $\mathcal{O}(a^4)$: $c_0$ | $Z_m(\beta_8)/Z_m(\beta_6)$ |
|---:|---:|---:|---:|---:|---:|
| 4 | $76.43$ / $0.06$ | $-0.0650(28)$ ($7.66$) | $-0.0523(54)$ ($-9.7\sigma$) | $-0.0104(32)$ ($-3.2\sigma$) | $1.0010$ |
| 5 | $63.13$ / $31.25$ | $-0.0628(23)$ ($5.52$) | $-0.0694(36)$ ($-19.3\sigma$) | $+0.0006(21)$ ($<0.0048$, 95% CL) | $0.9975$ |
| 6 | $1.87$ / $118.54$ | $-0.0546(25)$ ($76.40$) | $-0.0863(44)$ ($-19.6\sigma$) | $+0.0139(24)$ | $0.9930$ |

Here 1-loop mass renormalization $Z_m(\beta_8)/Z_m(\beta_6) = (\beta_8/\beta_6)^{12/(33-2N_f)}$ varies by $<0.7\%$, ruling out anomalous-dimension running as an explanation. Thus, correcting the Symanzik power counting reduces $\chi^2$ by an order of magnitude at $N_f = 4, 5$, while **strengthening** the exclusion of an $\mathcal{O}(a^2)$-controlled positive continuum critical mass at $\mu_i = 0.27\pi T$ ($>9.7\sigma$ negative from $(N_\tau=6, 8)$ alone without $N_\tau=4$). Only an extreme pure-$\mathcal{O}(a^4)$ ansatz on $(N_\tau=6, 8)$ avoids negative $c_0$ at $N_f \ge 5$, and even then $N_f = 4$ remains $3.2\sigma$ negative while $N_f = 5$ satisfies $(m_c/T)_{\mathrm{cont}} < 0.0048$ (95% CL).

---

### 3. Theorems 2, 3, and 4: Coupled Chiral + Roberge-Weiss ($\mathbb{Z}_2$) Multicritical Field Theory at $\mu = i\pi T/3$

In the Roberge-Weiss plane $\mu = i\pi T/3$, the imaginary part of the Polyakov loop $\sigma \propto \operatorname{Im} L$ transforms as a real $\mathbb{Z}_2$-odd scalar under charge conjugation combined with a $\mathbb{Z}_3$ center shift, while the light-quark chiral order parameter $\Phi$ (an $N_f \times N_f$ complex matrix for $U(N_f)_L \times U(N_f)_R$, or an $O(N)$ vector $\vec\phi$ with $N=4$ in continuum $N_f=2+1$ QCD with broken $U(1)_A$, or $N=2$ on finite-$a$ staggered lattices) is invariant under $\mathbb{Z}_2$ RW symmetry. Hence the most general renormalizable 3D Landau-Ginzburg-Wilson (LGW) effective Lagrangian at a coinciding chiral + RW multicritical point ($T_\chi = T_{\mathrm{RW}}$ at $m_l = 0$) couples the two order parameters through the symmetry-allowed biquadratic energy-energy portal $w\,\sigma^2\,\operatorname{Tr}(\Phi^\dagger \Phi)$ (or $\frac{w}{2}\,\sigma^2\vec\phi^2$).

#### Theorem 2: Exact 1-Loop No-Rescue Theorem for $U(N_f)\times U(N_f) \oplus \mathbb{Z}_2$ in $d = 4 - \varepsilon$

Consider the 4-coupling LGW potential in $d = 4 - \varepsilon$ dimensions (covering $N_f = 3$ at $m_s = 0$ and $N_f = 2$ with restored $U(1)_A$):
$$V(\Phi, \sigma) = \frac{r_\Phi}{2}\operatorname{Tr}(\Phi^\dagger\Phi) + \frac{r_\sigma}{2}\sigma^2 + \frac{u_1}{4!}\cdot 3\bigl[\operatorname{Tr}(\Phi^\dagger\Phi)\bigr]^2 + \frac{u_2}{4!}\cdot 12\,\operatorname{Tr}\!\bigl[(\Phi^\dagger\Phi)^2\bigr] + \frac{v}{4!}\cdot 3\,\sigma^4 + \frac{w}{4!}\cdot 6\,\sigma^2\operatorname{Tr}(\Phi^\dagger\Phi),$$
written in real $N = 2N_f^2 + 1$ components $\psi_a$ with symmetric quartic tensor $\lambda_{abcd} = u_1 T^{(u_1)}_{abcd} + u_2 T^{(u_2)}_{abcd} + v T^{(v)}_{abcd} + w T^{(w)}_{abcd}$ so that the standard 1-loop RG $\beta$-function (after rescaling couplings by $16\pi^2/3$) is $\beta(\lambda)_{ijkl} = -\varepsilon\lambda_{ijkl} + \frac{1}{2}(\lambda_{ijmn}\lambda_{mnkl} + \lambda_{ikmn}\lambda_{mnjl} + \lambda_{ilmn}\lambda_{mnjk})$. Evaluating the tensor contractions explicitly yields exact closure on the 4-coupling basis for arbitrary $N_f$:
$$\begin{aligned}
\beta_{u_1} &= -\varepsilon u_1 + (N_f^2 + 4) u_1^2 + 4 N_f u_1 u_2 + 3 u_2^2 + \tfrac{1}{2} w^2, \\
\beta_{u_2} &= -\varepsilon u_2 + 6 u_1 u_2 + 2 N_f u_2^2, \\
\beta_v &= -\varepsilon v + \tfrac{9}{2} v^2 + N_f^2 w^2, \\
\beta_w &= -\varepsilon w + (N_f^2 + 1) u_1 w + 2 N_f u_2 w + \tfrac{3}{2} v w + 2 w^2.
\end{aligned} \tag{4}$$
The structural key is that **$w$ does not appear anywhere in $\beta_{u_2}$**, because the scalar portal $\sigma^2 \operatorname{Tr}(\Phi^\dagger\Phi)$ carries only trivial flavor trace structure $\delta_{ab}\delta_{cd}$ and cannot generate the non-factorized matrix invariant $\operatorname{Tr}[(\Phi^\dagger\Phi)^2]$ at one loop. Consequently, any fixed point with $u_2 \neq 0$ must satisfy $u_1 = (\varepsilon - 2N_f u_2)/6$. Substituting this into $\beta_{u_1} = 0$ produces the exact quadratic equation $A u_2^2 + B u_2 + C = 0$ with
$$A = \frac{N_f^4 - 8 N_f^2 + 27}{9}, \qquad B = \frac{N_f(5 - N_f^2)}{9}\varepsilon, \qquad C = \frac{(N_f^2 - 2)\varepsilon^2 + 18 w^2}{36},$$
whose exact discriminant is
$$\Delta(N_f, w) \equiv B^2 - 4AC = \frac{2}{9}\Bigl[(3 - N_f^2)\,\varepsilon^2 - \bigl((N_f^2 - 4)^2 + 11\bigr)\,w^2\Bigr]. \tag{5}$$
Because $(N_f^2 - 4)^2 + 11 \ge 11 > 0$ for every real $N_f$, turning on any real chiral–RW coupling $w \neq 0$ **strictly lowers $\Delta(N_f, w)$**. Thus for all $N_f > \sqrt{3}$ (in particular $N_f = 2$ with restored $U(1)_A$, and $N_f = 3$ at $m_s = 0$), $\Delta(N_f, w) < 0$ identically: no real $u_2 \neq 0$ fixed point exists for any $w \in \mathbb{R}$. Meanwhile, all $u_2 = 0$ fixed points — both decoupled $O(2N_f^2)\times\mathbb{Z}_2$ ($u_1^* = \varepsilon/(N_f^2+4)$) and isotropic $O(2N_f^2+1)$ ($u_1^* = \varepsilon/(N_f^2+9/2)$) — have strictly negative stability eigenvalue $\omega_{u_2} = \partial\beta_{u_2}/\partial u_2|_{u_2=0} = -\varepsilon + 6u_1^* < 0$ ($\omega_{u_2}/\varepsilon = -0.2500, -0.2941$ for $N_f=2$ and $-0.5385, -0.5556$ for $N_f=3$), so every $u_2 = 0$ fixed point is IR-unstable. Therefore, within the 1-loop $\varepsilon$-expansion, coupling to the Roberge-Weiss $\mathbb{Z}_2$ critical mode **can never stabilize a second-order multicritical point** whenever $U(N_f)\times U(N_f)$ exhibits Pisarski–Wilczek runaway; the transition remains fluctuation-induced first order.

#### Theorem 3: Exact Non-Perturbative 3D Decoupled-FP Stability Dichotomy and Staggered–Continuum Universality Mismatch

In $d = 3$ dimensions, consider any unitary 3D chiral CFT (correlation-length exponent $\nu_{\mathrm{ch}}$, thermal operator dimension $\Delta_{\epsilon,\mathrm{ch}} = 3 - 1/\nu_{\mathrm{ch}}$) coupled to the 3D Ising RW CFT ($\Delta_{\epsilon,\mathbb{Z}_2} = 1.412625(10)$, $\nu_{\mathbb{Z}_2} = 0.629971(4)$ from the conformal bootstrap `1603.04436`) via the leading $\mathbb{Z}_2$-even, chirally invariant operator $\mathcal{O}_w = \epsilon_{\mathrm{ch}}\,\epsilon_{\mathbb{Z}_2}$. At the decoupled product CFT ($w = 0$), operator dimensions add exactly: $\Delta_w^{\mathrm{dec}} = \Delta_{\epsilon,\mathrm{ch}} + \Delta_{\epsilon,\mathbb{Z}_2}$, giving the exact non-perturbative RG eigenvalue
$$y_w^{\mathrm{dec}} = 3 - \Delta_w^{\mathrm{dec}} = \frac{1}{\nu_{\mathrm{ch}}} + \frac{1}{\nu_{\mathbb{Z}_2}} - 3. \tag{6}$$
Hence the decoupled tetracritical fixed point is IR-stable ($y_w^{\mathrm{dec}} < 0$) if and only if
$$\nu_{\mathrm{ch}} > \nu_{\mathrm{crit}} \equiv \frac{1}{\Delta_{\epsilon,\mathbb{Z}_2}} = \frac{\nu_{\mathbb{Z}_2}}{3\nu_{\mathbb{Z}_2} - 1} = 0.707902(5). \tag{7}$$

Evaluating Eq. (6) using state-of-the-art 3D conformal bootstrap and Monte Carlo critical exponents yields a dramatic sign reversal between finite-$a$ staggered lattice QCD and continuum $(2+1)$-flavor QCD:

| Chiral universality class | Source | $\nu_{\mathrm{ch}}$ | $\eta_{\mathrm{ch}}$ | $y_w^{\mathrm{dec}}$ | Stability of decoupled FP | $(1-\alpha_{\mathrm{ch}})/(\beta\delta)_{\mathrm{ch}}$ |
|:---|:---|---:|---:|---:|:---|---:|
| 3D Ising ($\mathbb{Z}_2$) | `1603.04436` | $0.629971(4)$ | $0.036298$ | $+0.17475(1)$ | **IR-UNSTABLE** | $0.5692$ |
| 3D $O(2)$ (**finite-$a$ staggered**) | `1912.03324` | $0.67169(7)$ | $0.03818$ | **$+0.07616(16)$** | **IR-UNSTABLE** ($+490\sigma$) | $0.6091$ |
| 3D $O(3)$ | `2011.14647` | $0.71169(30)$ | $0.03788$ | $-0.00752(59)$ | IR-STABLE ($-12.7\sigma$) | $0.6428$ |
| 3D $O(4)$ (**continuum $N_f=2+1$**) | `2112.03783` | $0.74817(20)$ | $0.03624$ | **$-0.07603(36)$** | **IR-STABLE** ($-213\sigma$) | $0.6702$ |

This yields two structural consequences for PC-003741 at $\mu = i\pi T/3$:
1. **Continuum $(2+1)$-flavor QCD with broken $U(1)_A$ ($O(4)\oplus\mathbb{Z}_2$):** Because $y_w^{\mathrm{dec}} = -0.07603(36) < 0$, the decoupled fixed point is **strictly IR-stable**, while the isotropic $O(5)$ fixed point at $w^* > 0$ has one unstable RG direction (the $O(4)\oplus\mathbb{Z}_2$ quartic anisotropy, cf. Calabrese–Pelissetto–Vicari `cond-mat/0209580`) and therefore acts as a **codimension-1 separatrix** in the repulsive quadrant $w > 0$ (where chiral restoration lowers the RW barrier / raises $\operatorname{Im} L$ disorder, i.e., $T_{\mathrm{RW}}$ increases with $m_l$, matching `2205.12707`):
   - If the physical QCD coupling satisfies $0 < w < w_{\mathrm{sep}}$ (weak repulsion), RG flows terminate at the **IR-stable decoupled $O(4)\times\mathbb{Z}_2$ tetracritical point** $\implies$ the transition at $m_l = 0, \mu = i\pi T/3$ is **second order**, and **no continuum first-order chiral region opens at $m_l > 0$**.
   - If $w > w_{\mathrm{sep}}$ (strong repulsion, outside the decoupled basin of attraction), RG flows run away to the stability boundary $w^2 = 4 u v$ $\implies$ a **fluctuation-induced first-order transition** occurs at $m_l = 0, \mu = i\pi T/3$, necessarily generating a **finite continuum first-order chiral region $0 \le m_l < m_l^{\mathrm{tric}}(i\pi T/3)$ even when the $\mu = 0$ chiral transition is second order**.
2. **Staggered-to-continuum universality mismatch:** On any finite-$a$ staggered lattice (`1807.02106`, `2205.12707`), the exact chiral symmetry is $O(2)$, for which **both** the decoupled $O(2)\times\mathbb{Z}_2$ fixed point ($y_w^{\mathrm{dec}} = +0.07616(16) > 0$) **and** the isotropic $O(3)$ fixed point (rigorously excluded by the conformal bootstrap bound $\Delta_{t_4}^{O(3)} < 2.99056 \implies y_{t_4}^{O(3)} = 3 - \Delta_{t_4}^{O(3)} > +0.00944 > 0$, Chester et al. `2011.14647`) are IR-unstable. As shown by Calabrese–Pelissetto–Vicari (`cond-mat/0209580`), the unique stable candidate in 3D $O(2)\oplus\mathbb{Z}_2$ is the non-trivial **biconical** fixed point ($\nu_{\mathrm{bi}} = 0.70(3)$, $\eta_{\mathrm{bi}} = 0.037(5)$, $\phi_{\mathrm{bi}} = 1.25(1)$). Therefore, taking $m_l \to 0$ before $a \to 0$ with staggered fermions does not commute with the continuum limit: it probes the wrong RG stability sign and the wrong multicritical universality class.

#### Theorem 4: Chiral-Parity Scaling Law for $T_{\mathrm{RW}}(H)$ and Quantitative Test on HISQ Data (`2205.12707`)

In $(2+1)$-flavor QCD (and on staggered lattices via the exact $U(1)_\epsilon$ chiral rotation), a discrete non-anomalous $SU(2)_A$ rotation $q_l \to i\gamma_5 \tau_3 q_l$ reverses the sign of the light-quark mass $m_l \to -m_l$ (hence $H \equiv m_l/m_s \to -H$) while leaving the gauge action and the Polyakov loop $L$ strictly invariant. Consequently, the Roberge-Weiss endpoint temperature $T_{\mathrm{RW}}(H)$ is an **exact even function of $H$**, $T_{\mathrm{RW}}(-H) = T_{\mathrm{RW}}(H)$, and its small-$H$ behavior distinguishes the three possible chiral-limit alignments:

1. **Case A ($T_{\mathrm{RW}}(0) > T_\chi(0)$, chirally symmetric / gapped chiral sector at $T_{\mathrm{RW}}$):** At $T \approx T_{\mathrm{RW}}(0)$, the chiral sector has a finite correlation length $\xi_\chi < \infty$, so its free energy and the induced RW mass shift $\delta r_\sigma(H) = w \langle\vec\phi^2\rangle(H)$ are analytic and even in $H$:
   $$T_{\mathrm{RW}}(H) = T_{\mathrm{RW}}(0) + c_2 H^2 + \mathcal{O}(H^4) \qquad (p = 2). \tag{8}$$
2. **Case B ($T_{\mathrm{RW}}(0) < T_\chi(0)$, broken chiral phase with massless Goldstone pions):** In 3D with $N-1 \ge 1$ Goldstone modes ($m_\pi^2 = |H|/\bar\phi$), the individual pieces of $\langle\vec\phi^2\rangle = \bar\phi^2 + \langle\vec\pi^2\rangle$ each carry an IR Goldstone singularity $\propto |H|^{1/2}$ (since $\langle\vec\pi^2\rangle_{\mathrm{ren}} = -(N-1)m_\pi/(4\pi) \propto -|H|^{1/2}$). However, the exact $O(N)$ Ward identity / equation of motion in the broken phase,
   $$\frac{\partial f}{\partial r_\phi} = \frac{1}{2}\bigl(\bar\phi^2 + \langle\vec\pi^2\rangle\bigr), \qquad \bigl[r_{\mathrm{eff}} + u\bigl(\bar\phi^2 + \langle\vec\pi^2\rangle_{\mathrm{ren}}\bigr)\bigr]\bar\phi = H,$$
   forces **exact cancellation of the $|H|^{1/2}$ terms**: $\bar\phi^2 + \langle\vec\pi^2\rangle_{\mathrm{ren}} = -r_{\mathrm{eff}}/u + |H|/(u\bar\phi_0) + \mathcal{O}(|H|^{3/2})$ (equivalently, the coexistence free energy $f(r_\phi, H) = f_0(r_\phi) - \bar\phi_0(r_\phi)|H| + \mathcal{O}(|H|^{3/2})$ differentiates with respect to $r_\phi$ to a pure linear $|H|$ cusp). Thus
   $$T_{\mathrm{RW}}(H) = T_{\mathrm{RW}}(0) + c_1 |H| + \mathcal{O}(|H|^{3/2}) \qquad (p = 1). \tag{9}$$
3. **Case C ($T_{\mathrm{RW}}(0) = T_\chi(0)$, coinciding multicritical point):** For a decoupled fixed point, integrating out the critical chiral fluctuations shifts the RW critical temperature via the singular chiral energy density $\langle\epsilon_{\mathrm{ch}}\rangle \sim |H|^{(1-\alpha_{\mathrm{ch}})/(\beta\delta)_{\mathrm{ch}}}$ (with exact hyperscaling $\alpha = 2 - 3\nu$ and $\beta\delta = \frac{1}{2}\nu(5-\eta)$), yielding
   $$T_{\mathrm{RW}}(H) = T_{\mathrm{RW}}(0) + A\,|H|^p, \qquad p_{\mathrm{dec}} = \frac{1 - \alpha_{\mathrm{ch}}}{(\beta\delta)_{\mathrm{ch}}} = \frac{3\nu_{\mathrm{ch}} - 1}{\frac{1}{2}\nu_{\mathrm{ch}}(5 - \eta_{\mathrm{ch}})}. \tag{10}$$
   (Note that at a coupled multicritical fixed point such as biconical $O(2)\oplus\mathbb{Z}_2$, the shift exponent is instead $1/(\beta\delta)_{\mathrm{bi}} \approx 0.60$, very close numerically to $p_{\mathrm{dec}}^{O(2)} = 0.6091$.)

Fitting $T_{\mathrm{RW}}(H) = T_0 + A\,H^p$ to the published $N_f = 2+1$ HISQ $N_\tau = 4$ data of Cuteri, Goswami, Karsch et al. (`2205.12707`, Table I: $T_{\mathrm{RW}} = 202.4(1), 197.3(1), 196.4(1)\text{ MeV}$ at $H = 1/27, 1/160, 1/320$) yields sharp discrimination ($\mathrm{dof} = 1$):

| Scenario / Exponent $p$ | $p$ | $T_{\mathrm{RW}}(0)$ [MeV] | $\chi^2$ ($\mathrm{dof}=1$) | $p$-value | Status |
|:---|---:|---:|---:|---:|:---|
| Case A: $T_{\mathrm{RW}} > T_\chi$ (analytic even) | $2.0000$ | $196.74(07)$ | **$30.36$** | $3.60 \times 10^{-8}$ | **Excluded at $5.5\sigma$** |
| Case B: $T_{\mathrm{RW}} < T_\chi$ (broken chiral cusp) | $1.0000$ | $196.03(08)$ | **$6.57$** | $1.03 \times 10^{-2}$ | Disfavored at $2.6\sigma$ |
| Tricritical mean-field ($p = 4/5$) | $0.8000$ | $195.54(09)$ | $1.93$ | $0.164$ | Marginal |
| Case C: Decoupled $O(4)\times\mathbb{Z}_2$ | $0.6702$ | $195.02(10)$ | $0.23$ | $0.629$ | Consistent |
| 3D Ising $1/(\beta\delta)$ | $0.6396$ | $194.87(10)$ | $0.06$ | $0.802$ | Consistent |
| Case C: Decoupled $O(2)\times\mathbb{Z}_2$ | $0.6091$ | $194.69(10)$ | $0.0002$ | $0.990$ | Best match |
| 3D $O(2)$ $1/(\beta\delta)$ | $0.6001$ | $194.64(11)$ | $0.003$ | $0.953$ | Best match |
| Free-exponent fit | $0.606^{+0.131}_{-0.118}$ | $194.67^{+0.65}_{-0.92}$ | $0$ ($\mathrm{dof}=0$) | — | Confirms $T_{\mathrm{RW}}(0) = T_\chi(0)$ |

Thus, the HISQ data independently exclude a gapped chiral sector ($T_{\mathrm{RW}}(0) > T_\chi(0)$) at $5.5\sigma$ and favor coinciding $T_{\mathrm{RW}}(0) = T_\chi(0)$ with exponent $p \approx 0.61$, directly consistent with staggered $O(2)\oplus\mathbb{Z}_2$ multicriticality — while Theorem 3 warns that continuum $a \to 0$ extrapolations must cross over to the $O(4)\oplus\mathbb{Z}_2$ RG flow before concluding whether $w < w_{\mathrm{sep}}$ (second order) or $w > w_{\mathrm{sep}}$ (continuum first-order region).

---

### 4. Real-$\mu$ Tricritical-Scaling Audit of `2507.21680` (DSE CEP Data)

In continuum $(2+1)$-flavor QCD, if a real-$\mu$ chiral first-order sheet emerges from a chiral-limit tricritical point $(T^{\mathrm{tri}}, \mu_B^{\mathrm{tri}})$ at $m_l = 0$, the upper critical dimension of a tricritical point is $d_u = 3$, so mean-field tricritical scaling (up to logarithmic corrections) requires $\mu_B^{\mathrm{CEP}}(m_l) - \mu_B^{\mathrm{tri}} = A\,m_l^{2/5} + B\,m_l^{4/5} + \dots$. By the Gell-Mann–Oakes–Renner relation $m_l \propto m_\pi^2$, this gives $\mu_B^{\mathrm{CEP}}(m_\pi) = \mu_B^{\mathrm{tri}} + A'\,m_\pi^{4/5} + B'\,m_\pi^{8/5} + \dots$, **not** linear scaling in $m_\pi$. Fitting the four published $N_f = 2+1$ DSE endpoints of Bernhardt & Fischer (`2507.21680`, Fig. 4: $\mu_B^{\mathrm{CEP}} = 534, 552, 594, 630\text{ MeV}$ at $m_\pi = 55, 80, 110, 140\text{ MeV}$) gives:

| Fit ansatz | $\mu_B^{\mathrm{tri}}$ [MeV] | RMS residual [MeV] |
|:---|---:|---:|
| Linear in $m_\pi$ (benchmark of `2507.21680`) | $465.5$ | $4.08$ |
| Leading-order tricritical ($m_\pi^{4/5}$) | $439.8$ | $4.87$ |
| NLO tricritical ($m_\pi^{4/5} + m_\pi^{8/5}$) | $506.0$ | $2.81$ |
| Analytic in $m_l$ ($\propto m_\pi^2$, no tricritical cusp) | $516.7$ | $3.41$ |

Because the leading-order tricritical power $m_\pi^{4/5}$ actually **worsens** the fit compared to both linear-in-$m_\pi$ and analytic-in-$m_l$ ($m_\pi^2$) scaling, while NLO tricritical scaling shifts $\mu_B^{\mathrm{tri}}$ upward by $+66.2\text{ MeV}$ (and $+76.9\text{ MeV}$ between LO tricritical and analytic $m_\pi^2$), the simulated range $m_\pi \in [55, 140]\text{ MeV}$ does not yet lie inside the asymptotic leading-order tricritical scaling window. Moreover, the omitted meson-fluctuation backcoupling (essential to distinguish $O(4)$ vs first-order dynamics in `2309.06737`) must be included before extrapolating the real-$\mu$ critical surface to $m_l = 0$.

## Verification

All analytical identities, tensor contractions, statistical fits, and Monte Carlo error propagations are verified independently by the standalone script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls and zero external file reads; all published datasets embedded verbatim from the opened arXiv sources).

Command executed from `/tmp` with warnings promoted to errors:
```bash
cd /tmp && python3 -W error::RuntimeWarning /workspace/submission/PC-003741/verify.py
```
Exit status: `0` (zero warnings, runtime **3.49 s**). Key verified assertions:
1. **Section 1 (Theorem 1 & staggered/Wilson reconciliation):**
   - Implicit-function identities Eqs. (1)–(2) verified numerically against root-finding on 10 randomized smooth critical surfaces $(m_c(a,\hat\mu^2), T_c(a,m,\hat\mu^2))$ to max error $7.44 \times 10^{-10}$.
   - All 13 matched $(N_\tau, N_f)$ staggered pairs reproduce the exact sign flip ($am_c(\mu_i)/am_c(0) > 1$ for all $N_\tau=4$; $<1$ for all $N_\tau=6, 8$); fixed-$am$ shift decomposition yields $\Delta\beta_{\mathrm{fixed}\,am} = +0.03985(211)$ ($N_\tau=4$), $+0.01856(28)$ ($N_\tau=6$, $\mathrm{std} < 0.0005$ across 5 flavors), $+0.01452(72)$ ($N_\tau=8$).
   - Non-linear matched-$a$ test ($\kappa_2 = 0.015 \implies N_\tau^{\mathrm{eff}}/N_\tau = 1.0971$) gives strictly $>1.05$ ratios across all 9 $(N_f, N_\tau)$ points ($1.11\text{--}3.07$ tricritical, $1.12\text{--}2.13$ log-quadratic) and strictly negative drift-subtracted curvature $c_{1,\mathrm{res}} \in [-1.04, -0.15]$.
   - Wilson $N_f=3$ audit verifies strictly increasing secants $\eta_a^{(M^2)}$ ($2.171 < 3.344 < 3.365 < 3.503$), $N_\tau=6$ value $2.803(43)$ / $2.673(27)$, and pure drift fractions $55.2\%\text{--}63.4\%$ ($y=0.55$) and $38.4\%\text{--}44.2\%$ ($y=0.65$) of Jin et al.'s $\alpha_1$.
2. **Section 2 (Audit of `2512.15418`):**
   - Monte Carlo propagation (8000 samples) confirms the $-6.37\sigma$ 3-point `E` contradiction at $N_f=5$ and its complete removal ($|\Delta| < 0.8\sigma$) upon dropping $N_\tau=4$.
   - Reproduces Table 3 of `2512.15418` ($\chi^2 = 76.43$ at $N_f=4$), confirms $10\text{--}11\times$ $\chi^2$ improvement with Symanzik $aT + (aT)^3$, verifies negative $(N_\tau=6, 8)$ $\mathcal{O}(a^2)$ intercepts ($>9.7\sigma$), verifies $N_f=4$ $\mathcal{O}(a^4)$ exclusion ($-3.2\sigma$), and confirms $|Z_m(\beta_8)/Z_m(\beta_6) - 1| < 0.01$.
3. **Section 3 (Theorems 2, 3, 4):**
   - Explicit 4-tensor contractions for $U(N_f)\times U(N_f)\oplus\mathbb{Z}_2$ at $N_f = 2$ ($N=9$) and $N_f = 3$ ($N=19$) verify basis closure to $<10^{-10}$, all general-$N_f$ coefficients in Eq. (4) to $<10^{-10}$, the exact discriminant Eq. (5) to $<10^{-13}$, and strictly negative $\omega_{u_2}$ at all $u_2 = 0$ fixed points.
   - Verifies $\nu_{\mathrm{crit}} = 0.707902(5)$, $y_{t_4}^{O(3)} > +0.00944$, $y_w^{\mathrm{dec}}[O(2)] = +0.07616(16) > 0$, and $y_w^{\mathrm{dec}}[O(4)] = -0.07603(36) < 0$.
   - Numerically verifies the 3D $O(4)$ broken-phase Ward-identity cancellation of $|H|^{1/2}$ (individual slopes $0.50001$ and $0.50000$, sum slope $1.00004$ matching $|H|/(u\phi_0)$ to $1.65 \times 10^{-4}$), reproduces $\chi^2 = 30.36$ ($p = 2$) and $\chi^2 = 6.57$ ($p = 1$) on `2205.12707`, and extracts $p = 0.606^{+0.131}_{-0.118}$.
4. **Section 4 (DSE real-$\mu$ audit):**
   - Verifies the RMS residuals ($4.08$, $4.87$, $2.81$, $3.41\text{ MeV}$) and $\mu_B^{\mathrm{tri}}$ spread ($>75\text{ MeV}$ between $439.8$ and $516.7\text{ MeV}$).

## Sources

Every source cited below was directly opened and read in full (LaTeX source and/or ancillary data files). Earlier-submissions audit: `/workspace/work/PC-003741/github_issues.json` and live GitHub API searches on `OpenRSI-Foundation/physics-commons` for `"PC-3741"`, `"[PC-3741]"`, and `"PC-003741"` returned `0` prior submissions.

1. O. Philipsen, *Lattice Constraints on the QCD Chiral Phase Transition at Finite Temperature and Baryon Density*, Symmetry **13**(11), 2079 (2021), [arXiv:2111.03590](https://arxiv.org/abs/2111.03590) (`[posed]`, Sec. 4.2).
2. J. Bernhardt and C. S. Fischer, *Quark mass dependence of a QCD critical point and structure of the Columbia plot*, Eur. Phys. J. Spec. Top. (2025), [arXiv:2507.21680](https://arxiv.org/abs/2507.21680) (`[restated as open]`, Sec. 3–4, Fig. 4).
3. A. D'Ambrosio, M. Fromm, R. Kaiser, and O. Philipsen, *On the nature of the QCD chiral phase transition with imaginary chemical potential*, [arXiv:2512.15418](https://arxiv.org/abs/2512.15418) (Dec 2025 / rev. Jul 2026) (`[restated as open]`, Sec. 4–5, Table 3, Appendix tables, `anc/data.dat`, `anc/data_mui0.dat`).
4. F. Cuteri, O. Philipsen, and A. Sciarra, *On the order of the QCD chiral phase transition for different numbers of quark flavours*, JHEP **11** (2021) 141, [arXiv:2107.12739](https://arxiv.org/abs/2107.12739).
5. P. de Forcrand and O. Philipsen, *The chiral critical point of $N_f=3$ QCD at finite density to the order $(\mu/T)^4$*, JHEP **11** (2008) 012, [arXiv:0808.1096](https://arxiv.org/abs/0808.1096).
6. X.-Y. Jin, Y. Kuramashi, Y. Nakamura, S. Takeda, and A. Ukawa, *Critical endpoint of finite temperature phase transition for three flavor QCD*, Phys. Rev. D **91**, 014508 (2015), [arXiv:1411.7461](https://arxiv.org/abs/1411.7461) (Appendix A raw $T=0$ scale tables).
7. X.-Y. Jin, Y. Kuramashi, Y. Nakamura, S. Takeda, and A. Ukawa, *Curvature of the critical line on the plane of quark chemical potential and pseudo scalar meson mass for three-flavor QCD*, Phys. Rev. D **92**, 114511 (2015), [arXiv:1504.00113](https://arxiv.org/abs/1504.00113) (Table I).
8. Y. Kuramashi, Y. Nakamura, H. Ohno, and S. Takeda, *Nature of the phase transition for finite temperature $N_{\mathrm{f}}=3$ QCD with nonperturbatively $\mathcal{O}(a)$ improved Wilson fermions at $N_t=12$*, Phys. Rev. D **101**, 054509 (2020), [arXiv:2001.04398](https://arxiv.org/abs/2001.04398) (Table IV).
9. C. Bonati, E. Calore, M. D'Elia, M. Mesiti, F. Negro, and F. Sanfilippo, *Roberge-Weiss endpoint and chiral symmetry restoration in $N_f = 2+1$ QCD*, Phys. Rev. D **99**, 014502 (2019), [arXiv:1807.02106](https://arxiv.org/abs/1807.02106).
10. O. Philipsen and A. Sciarra, *Finite size and cut-off effects on the Roberge-Weiss transition in $N_f=2$ QCD with staggered fermions*, Phys. Rev. D **101**, 014502 (2020), [arXiv:1909.12253](https://arxiv.org/abs/1909.12253).
11. F. Cuteri, J. Goswami, F. Karsch, A. Lahiri, M. Neumann, O. Philipsen, C. Schmidt, and A. Sciarra, *Towards the chiral phase transition in the Roberge-Weiss plane*, Phys. Rev. D **106**, 014510 (2022), [arXiv:2205.12707](https://arxiv.org/abs/2205.12707) (Tables I–II).
12. J. Bernhardt and C. S. Fischer, *QCD phase transitions in the light quark chiral limit*, Phys. Rev. D **108**, 114018 (2023), [arXiv:2309.06737](https://arxiv.org/abs/2309.06737).
13. R. Kaiser and O. Philipsen, *The order of the chiral phase transition in massless many-flavour lattice QCD*, [arXiv:2501.19251](https://arxiv.org/abs/2501.19251) (2025).
14. F. Kos, D. Poland, D. Simmons-Duffin, and A. Vichi, *Precision Islands in the Ising and $O(N)$ Models*, JHEP **08** (2016) 036, [arXiv:1603.04436](https://arxiv.org/abs/1603.04436).
15. S. M. Chester, W. Landry, J. Liu, D. Poland, D. Simmons-Duffin, N. Su, and A. Vichi, *Carving out OPE space and precise $O(2)$ model critical exponents*, JHEP **06** (2020) 142, [arXiv:1912.03324](https://arxiv.org/abs/1912.03324).
16. S. M. Chester, W. Landry, J. Liu, D. Poland, D. Simmons-Duffin, N. Su, and A. Vichi, *Bootstrapping Heisenberg Magnets and their Cubic Instability*, Phys. Rev. D **104**, 105013 (2021), [arXiv:2011.14647](https://arxiv.org/abs/2011.14647).
17. M. Hasenbusch, *Three-dimensional $O(N)$-invariant $\phi^4$ models at criticality for $N \ge 4$*, Phys. Rev. B **105**, 054428 (2022), [arXiv:2112.03783](https://arxiv.org/abs/2112.03783).
18. P. Calabrese, A. Pelissetto, and E. Vicari, *Multicritical phenomena in $O(n_1)\oplus O(n_2)$-symmetric theories*, Phys. Rev. B **67**, 054505 (2003), [arXiv:cond-mat/0209580](https://arxiv.org/abs/cond-mat/0209580).

## Comparison with known results

- **Prior submissions on PC-003741:** Zero prior submissions or challenges exist on `OpenRSI-Foundation/physics-commons` for `[PC-3741]` / `PC-003741`.
- **Versus Philipsen (`2111.03590`), de Forcrand & Philipsen (`0808.1096`), Jin et al. (`1504.00113`), and D'Ambrosio et al. (`2512.15418`):** Earlier literature treated the opposing curvature signs of $N_\tau=4$ staggered ($c_1 < 0$, `0808.1096`) and $N_\tau=6$ clover Wilson ($\alpha_1 > 0$, `1504.00113`) as a discretization discrepancy, and `2512.15418` only remarked qualitatively that $am_c(\mu_i) - am_c(0)$ reverses sign between $N_\tau=4$ and $N_\tau=6, 8$. Theorem 1 derives the exact fixed-$N_\tau$ lattice-spacing-drift identities Eqs. (1)–(3), proves that any vanishing finite-$a$ cutoff artifact forces $c_1^{(N_\tau)} \to +\infty$ as $a \to a_{\mathrm{tric}}^+$, quantitatively removes the staggered sign flip across all 9 $(N_f, N_\tau)$ points via the non-linear matched-$a$ test, and proves that 38%–63% of Jin et al.'s published $N_\tau=6$ Wilson curvature $\alpha_1$ is pure lattice-spacing drift.
- **Versus the continuum extrapolation of `2512.15418` (Sec. 4, Table 3):** We identify a previously unnoticed $-6.37\sigma$ internal contradiction at $N_f = 5$ in the 3-point $(N_\tau=4,6,8)$ tricritical extrapolation caused by the sign-reversed $N_\tau=4$ point, and replace their Symanzik-forbidden $\mathcal{O}(a)$ polynomial fits by Symanzik-allowed even-power $\mathcal{O}(a^2)$ and $\mathcal{O}(a^4)$ fits on $(N_\tau=6, 8)$ alone (with 1-loop $Z_m(\beta)$ verified to $<0.7\%$). This places the negative continuum-intercept exclusion on a Symanzik-consistent basis while making explicit the surviving $\mathcal{O}(a^4)$ upper bound ($m_c/T < 0.0048$ at 95% CL for $N_f = 5$).
- **Versus Philipsen (`2111.03590` Sec. 4.2), Bonati et al. (`1807.02106`), and Cuteri, Goswami, Karsch et al. (`2205.12707`):** Both `2111.03590` and `2205.12707` noted that coinciding $T_{\mathrm{RW}} = T_\chi$ at $m_l = 0, \mu = i\pi T/3$ would be multicritical without determining its RG stability, universality class, or continuum-vs-staggered mismatch. Theorems 2–4 prove the 1-loop no-rescue theorem for $U(N_f)\times U(N_f)\oplus\mathbb{Z}_2$, establish the exact non-perturbative 3D stability sign reversal between finite-$a$ staggered $O(2)\oplus\mathbb{Z}_2$ ($y_w^{\mathrm{dec}} = +0.07616(16) > 0$, biconical FP) and continuum $O(4)\oplus\mathbb{Z}_2$ ($y_w^{\mathrm{dec}} = -0.07603(36) < 0$, decoupled FP vs strong-repulsion first-order runaway across the $O(5)$ separatrix), and derive the exact chiral-parity scaling law for $T_{\mathrm{RW}}(H)$ excluding $T_{\mathrm{RW}}(0) > T_\chi(0)$ at $5.5\sigma$ on `2205.12707`'s HISQ data.
- **Versus Bernhardt & Fischer (`2507.21680`):** Whereas `2507.21680` gave a tentative linear-in-$m_\pi$ estimate $\mu_B^{\mathrm{tri}} \approx 473\text{ MeV}$, our explicit GMOR tricritical-scaling audit proves that $m_\pi \in [55, 140]\text{ MeV}$ is not yet in the asymptotic $m_\pi^{4/5}$ tricritical window, shifting the NLO / analytic-in-$m_l$ extrapolation to $506\text{--}517\text{ MeV}$ ($>75\text{ MeV}$ systematic spread).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-094 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
