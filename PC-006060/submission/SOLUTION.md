# First-Principles Turnover of the Binary Hardening Rate $H_1(v; q)$ and Mass-Ratio Dependence of $v_{1/\sqrt{2}}(q)$

## Result

For an isolated circular Newtonian binary of point masses $m_1 \ge m_2$ ($M_{12} = m_1 + m_2$, $\mu = m_1 m_2 / M_{12}$, $q = m_2/m_1 \in (0, 1]$, $x \equiv m_2/M_{12} = q/(1+q)$, semimajor axis $a$, orbital speed $V_{\rm bin} = \sqrt{G M_{12}/a}$, secondary velocity scale $v_2 \equiv \sqrt{G m_2/a} = \sqrt{x}\,V_{\rm bin}$, and rescaled incident speed $\tilde{v} \equiv v / v_2$) scattering an isotropic uniform bath of light perturbers ($m_3/m_2 \to 0$) of density $\rho$ and fixed speed $v$ at infinity, we derive the analytical scattering structure and exact asymptotic regimes of the dimensionless hardening rate $H_1(v; q)$ (defined by $d(1/a)/dt = (G\rho/v) H_1(v; q)$) and determine the mass-ratio dependence of the model-independent turnover speed $v_{1/\sqrt{2}}(q)$ where $H_1(v; q)$ first falls to $H_0(q)/\sqrt{2}$:

1. **Analytical Scattering Structure and Exact Asymptotics of the Crossover:**
   - **Exact Liouville / Time-Reversal Sum Rule (all $q \in (0, 1]$, all $E_c > 0$):**
     $$\int_0^{E_c} H_1(E; q)\,dE = \frac{4}{G^2 \mu M_{12}} \int_0^{E_c} dE_i \int_{E_c}^\infty dE_f\,(E_f - E_i)\,\Phi(E_i, E_f; q) > 0,$$
     where $\Phi(E_i, E_f; q) = E_i\,d\sigma(E_i \to E_f)/dE_f = \Phi(E_f, E_i; q)$ is symmetric by Liouville's theorem and time reversal. This proves cumulative positivity for every $E_c > 0$ and isolates the escape boundary at $E = 0$ as the sole driver of net hardening at $q \ll 1$.
   - **Exact All-$h$ Renewal Identity and Wiener–Hopf Overshoot Theorem ($\mathcal{R}_{\rm WH} \equiv 2$):** For any symmetric finite-variance single-pass jump distribution $p(x)$ ($\mathbb{E}[X] = 0$, $\mathrm{Var}[X] = \sigma^2 < \infty$), letting $H_+$ denote the ascending ladder height ($\mathbb{E}[H_+] = \sigma/\sqrt{2}$), the capture-rectified expected energy gain $G(h) = \mathbb{E}[\varepsilon_\tau - h]$ starting from $\varepsilon_0 = h \ge 0$ satisfies for **all $h \ge 0$** the exact identity
     $$G(h) = \mathbb{E}[H_+]\,\mathbb{P}(H_+ > h) = \frac{\sigma}{\sqrt{2}}\,\mathbb{P}(H_+ > h), \qquad G'(h) = -\mathbb{E}[H_+]\,f_{H_+}(h).$$
     Integrating over $h \in (0, \infty)$ immediately gives $\int_0^\infty G(h)\,dh = (\mathbb{E}[H_+])^2 = \sigma^2/2 = 2\int_0^\infty G_1(h)\,dh$, proving that multi-pass escape overshoot universally doubles the integrated single-pass capture-truncation kernel ($\mathcal{R}_{\rm WH} \equiv 2$).
   - **Frozen-Orbit Melnikov–Wiener–Hopf (MWH) Approximation for $q \to 0$:** Taking $q \to 0$ at fixed $\tilde{v} = v/\sqrt{Gm_2/a}$ ($\varepsilon_0 = \frac{1}{2}\tilde{v}^2$) with frozen parabolic orbital elements $(Q, \cos i, \omega)$, single-pass energy kicks are governed by the exact zero-mean Melnikov integral $u(Q, i, \omega, \Omega) = \partial_\Omega W$ (satisfying $u(Q, i, -\omega, -\Omega) = -u(Q, i, \omega, \Omega)$ and the close-crossing dipole form $u_{\rm close} = v_{\rm rel}^{-1}\partial_\Omega \ln b_\perp^2$). Averaging the Wiener–Hopf escape process over $(Q, \cos i, \omega)$ yields a parameter-free, rigorously $L^1$-finite curve $\mathcal{H}_{\rm MWH}(\tilde{v})$ satisfying $\mathcal{H}_{\rm MWH}(0) \ge \mathcal{H}_{\rm Spitzer}(0) = 4\pi\int dQ\,\langle\sigma/\sqrt{2}\rangle$. High-precision aliasing-free Barker-subdivided quadrature with a deterministic stretched-grid Wiener–Hopf linear solver (`mwh_exact.py`, $100{,}000$ orbits, $M = 256$, Spitzer exact checksum median relative error $7.06\times 10^{-4}$) yields:
     - $\mathcal{H}_{\rm MWH}(0) = 22.124 \pm 0.125$, $\mathcal{H}_{\rm Spitzer}(0) = 21.757 \pm 0.123$,
     - Exact direct-escape component $\mathcal{H}_{\rm dir}^{\rm MWH}(0) = 10.086 \pm 0.025$ (matching full small-$q$ R3BP direct escape $H_{\rm dir}(0) = 10.141, 10.050, 10.048$ at $q = 1/64, 1/256, 1/1024$ to $0.4\text{--}0.6\%$),
     - Frozen-orbit MWH crossover speed $\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912 \pm 0.0021$ (50-block correlated jackknife), compared with the single-pass capture-truncation curve turnover $\tilde{v}_{1/\sqrt{2}}(\mathcal{H}_{G_1}) = 0.8132$ (`CubicSpline` root; local quadratic fit in `mwh_summary.json` gives $0.8127$),
     - **Exact Intermediate $v^{-2}$ Asymptote and Overshoot Bump:** Combining $\mathcal{R}_{\rm WH} = 2$ with the exact Legendre quarter-sphere velocity integral proves
       $$\mathcal{H}_{\rm MWH}(\tilde{v}) \xrightarrow{\tilde{v} \gg 1} \frac{16\pi}{3\tilde{v}^2} \approx \frac{16.7552}{\tilde{v}^2} \quad\Longleftrightarrow\quad H_1(v; q) \simeq \frac{16\pi}{3}\frac{G m_2}{a v^2} \qquad \left(\sqrt{\frac{G m_2}{a}} \ll v \ll V_{\rm bin}\right),$$
       which is **exactly half** of Gould's (1991) $v \gg V_{\rm bin}$ impulsive asymptote $\frac{32\pi}{3}\frac{G\mu}{a v^2}$. Both $\mathcal{H}_{\rm MWH}(\tilde{v})$ and small-$q$ R3BP display a $+25\%$ overshoot bump ($\mathcal{H}_{\rm MWH}\tilde{v}^2$ peaks at $20.977 \pm 0.204$ at $\tilde{v} = 1.75$, $+25.19\%$ above $16\pi/3$, descending to $17.69 \pm 0.60$ at $\tilde{v} = 6.0$; R3BP gives $H_1\tilde{v}^2 = 22.19 \pm 0.79$ at $q = 1/256$ and $21.53 \pm 0.71$ at $q = 1/1024$ at $\tilde{v} = 1.75$).
     - **Parametric Velocity Scale $w_{\rm match}$ vs. Actual Crossover $v_{1/\sqrt{2}}$:** Equating the plateau $H_0$ to the intermediate $v^{-2}$ asymptote $\frac{16\pi}{3\tilde{v}^2}$ defines the **asymptote-intersection scale**
       $$w_{\rm match} \equiv \sqrt{\frac{16\pi}{3 H_0}}\sqrt{\frac{G m_2}{a}} \qquad \left(w_{\rm match}^{\rm MWH} = 0.8702\sqrt{\frac{G m_2}{a}}\right).$$
       This establishes from first principles the parametric scaling $v_{1/\sqrt{2}} = \Theta(\sqrt{Gm_2/a})$ and its order-unity scale, **not** an analytical derivation of the $H_0/\sqrt{2}$ root itself: at $\tilde{v} = w_{\rm match}^{\rm MWH} = 0.8702$, the intermediate tail equals $\mathcal{H}_{\rm MWH}(0) = 22.124$ (not $H_0/\sqrt{2} = 15.644$), while the actual curve $\mathcal{H}_{\rm MWH}(0.8702) = 15.868 = 0.7172\,\mathcal{H}_{\rm MWH}(0)$ lies $28.3\%$ below the tail (and at $\tilde{v} = 0.85$, $\mathcal{H}_{\rm MWH}(0.85) = 16.086$ lies $30.6\%$ below the tail $23.191$). The actual $H_0/\sqrt{2}$ root requires solving the full crossover integral, giving $\Phi_{\rm MWH} \equiv \tilde{v}_{1/\sqrt{2}}^{\rm MWH}/w_{\rm match}^{\rm MWH} = 1.0240$.
   - **Corrected Small-$v$ Non-Analytic Shoulder (Refuting Quinlan's $v^4$ Ansatz):** From the exact Spitzer–Baxter Laplace transform of the Arcsine walk ($\hat{p}(t) = J_0(t)$) at distant adiabatic pericenters $Q \gg 1$ ($u(\Omega) \simeq A_1(Q, i, \omega)\cos(\Omega - \phi_1) + A_2(Q, i, \omega)\cos(2\Omega - \phi_2) + \cdots$ for $q < 1$, with $A_m \propto Q^{\alpha_m} e^{-\beta_m Q^{3/2}}$, $\beta_m = \frac{2\sqrt{2}\,m}{3}$; $m = 2$ lowest for $q = 1$), we obtain $g(0) - g(\eta) = \frac{1}{4\pi^2}\eta\ln(1/\eta) + c_{\rm arc}\eta + o(\eta)$ with $c_{\rm arc} = 0.58235$. Integrating over $Q \in [0, Q_{\rm cap}(\tilde{v})]$ proves that in the **frozen-orbit MWH limit** ($q \to 0$ taken before $\tilde{v} \to 0^+$):
     $$\mathcal{H}_{\rm MWH}(0) - \mathcal{H}_{\rm MWH}(\tilde{v}) = C_{5/3}^{\rm MWH}\,\tilde{v}^2[\ln(1/\tilde{v})]^{5/3} + \mathcal{O}\!\left(\tilde{v}^2[\ln(1/\tilde{v})]^{2/3}\ln\ln(1/\tilde{v})\right) + C_{2/3}\,\tilde{v}^2[\ln(1/\tilde{v})]^{2/3} + \cdots,$$
     where the **$[\ln(1/\tilde{v})]^{5/3}$ term is strictly leading** as $\tilde{v} \to 0^+$. In a pure symmetric single-harmonic ($m=1$) Arcsine model ($u_+ + u_- = 0$), its universal coefficient is $C_{5/3}^{\rm pure} = \frac{3^{5/3}}{5\pi\,2^{1/3}} = 0.315311$; in the **full frozen-orbit Melnikov integral**, the $m = 2$ quadrupole harmonic breaks extremum symmetry ($\Delta u \equiv u_+ + u_- \simeq 2 A_2\cos(2\phi_1 - \phi_2) \propto e^{-2\beta_1 Q^{3/2}}$ for generic $\omega$), regulating the $n=2$ self-convolution caustic $\frac{1}{2}f_{S_2}(0)$ on $Q < 2^{-2/3} Q_{\rm cap}$ via $\int_0^1 \min(u^{3/2}, 1 - u^{3/2})\,du = \frac{3}{5}(1 - 2^{-2/3})$ and yielding the exact full MWH coefficient $C_{5/3}^{\rm MWH} = (1 - 2^{-2/3})\,C_{5/3}^{\rm pure} = \frac{3^{5/3}(2^{2/3}-1)}{10\pi} = 0.116677$. Because the sub-leading $2/3$ Arcsine constant term has a much larger prefactor ($C_{2/3}^{\rm arc} = 2\pi c_{\rm arc}(2/\beta_1)^{2/3} = 6.0409$), it dominates numerically at accessible speeds ($\tilde{v} \gtrsim 10^{-2}$; at $\tilde{v} = 0.02$ the leading $5/3$ piece accounts for $5.3\%$ of $\Delta\mathcal{H}_{\rm MWH}$, or $14.3\%$ in the pure $m=1$ estimate, overtaking $C_{2/3}^{\rm arc}$ below $\tilde{v}_*^{\rm MWH} = 3.27\times 10^{-23}$ / $\tilde{v}_*^{\rm pure} = 4.78\times 10^{-9}$). At **fixed finite $q > 0$ as $v \to 0^+$**, secular $m=0$ quadrupole precession $\Delta\omega \sim \mu/Q^2$ per passage smears the $\omega$-dependent amplitude $A_1(Q, i, \omega)$, cutting off the Arcsine $\ln(1/\eta)$ caustic at $\ln(Q^2/\mu) \sim \ln\ln(1/v)$ and reducing the finite-$q$ departure to $\mathcal{O}(v^2[\ln(1/v)]^{2/3}\ln\ln(1/v))$. In both orders of limits $H_1(v; q)$ is strictly non-analytic at $v = 0$, refuting the $H_0 - \mathcal{O}(v^4)$ behavior forced by Quinlan's fit $H_0/[1+(v/w)^4]^{1/2}$ (which fails across all 8 mass ratios with $\chi^2_Q/\mathrm{dof} = 4.2\text{--}32.2$).
   - **Closure of the MWH-vs-R3BP Gap (Non-Perturbative Deep-Capture Channel):** Because frozen-orbit MWH omits secular orbital evolution and strong scattering inside the bound chaotic sea $E \sim -\mathcal{O}(1)$, it is an **approximation** to the full $q \to 0$ restricted 3-body limit, not the exact $q \to 0$ theory. By gambler's ruin, a fraction $P_{\rm deep} \sim \mathcal{O}(q)$ of captured orbits diffuse to $E \sim -\mathcal{O}(1)$, where diffusive escape and hard Rutherford ejection off $m_2$ ($b \sim b_{90,2} \sim q$, $\Delta E_f \sim \mathcal{O}(1)$) share the exact same $\mathcal{O}(q^{-2})$ orbit timescale, producing a surviving $\mathcal{O}(1)$ residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ exclusively inside $H_{\rm cap}$. Direct R3BP decomposition confirms this quantitatively:
     - Direct escape $H_{\rm dir}(\tilde{v})$ matches $\mathcal{H}_{\rm dir}^{\rm MWH}(\tilde{v})$ to $0.4\text{--}0.6\%$ at plateau ($10.141, 10.050, 10.048$ vs. $10.086$) and within $< 1.9\%$ (median $0.5\text{--}0.7\%$, consistent with Monte Carlo scatter) across the entire crossover ($\tilde{v} \in [0.02, 1.75]$).
     - The entire plateau excess $H_0(q) - \mathcal{H}_{\rm MWH}(0)$ ($+1.46$ at $q = 1/64$, $+2.72$ at $1/256$, $+2.86$ at $1/1024$) resides inside $H_{\rm cap}$ in the hard-ejection channel ($H_{\rm cap,hard} [\Delta E/\mu > 20] = 3.47, 5.37, 5.75$; $H_{\rm deep,ej} [\Delta E > 0.25] = 3.84, 3.27, 2.21$).
     - Because gambler's-ruin entry probability scales with initial capture depth $\mathbb{E}[\max(0, -u_1 - \varepsilon_0)] = G_1(\varepsilon_0)$, the residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ tracks $\mathcal{H}_{G_1}(\tilde{v})$ (whose turnover is $0.8132 < 0.8912$). Adding $\alpha\mathcal{H}_{G_1}(\tilde{v})$ to $\mathcal{H}_{\rm MWH}(\tilde{v})$ to match $H_0 = 24.85$ ($q = 1/256$) or $26.18$ ($q \to 0$ Hill extrapolation) shifts the turnover down from $0.8912$ to $0.8821$ and $0.8784$, explaining both the sign and bulk of the $-0.020$ gap between MWH ($0.8912 \pm 0.0021$) and full small-$q$ R3BP ($0.8713 \pm 0.0057$).
   - **Exact Single-Pass Hard Drag and $q = 1$ High-$v$ Dip:** Exact single-pass Chandrasekhar/Rutherford scattering off $m_2$ in the $m_1$-focused flow ($v_0 = \sqrt{v^2 + 2 V_{\rm bin}^2} > V_2$) exhibits exact $\ln b_{\max}$ cancellation and yields
     $$H_{1,\text{star } 2}^{\rm 1pass}(v; q \ll 1) = 2\pi q\,v_0\left[4\ln\!\left(\frac{v_0 + 1}{v_0 - 1}\right) - \frac{8}{v_0}\right],$$
     giving $12.3880\,q$ as $v \to 0$ (matching R3BP $H_{\rm 1pass} = 0.792 \pm 0.082$ vs. $0.774$ at $q = 1/16$, $0.124 \pm 0.053$ vs. $0.194$ at $q = 1/64$, and $0.069 \pm 0.063$ vs. $0.048$ at $q = 1/256$) and $\frac{16\pi}{3}q/v^2$ at $v \gg V_{\rm bin}$ (where $m_1$ adds the second $\frac{16\pi}{3}\frac{G\mu}{a v^2}$ to recover Gould's $\frac{32\pi}{3}\frac{G\mu}{a v^2}$). Single-pass capture terminates kinematically at $v_{\rm cap,\max} = \sqrt{4 + 4\sqrt{2}}\,V_{\rm bin} = 3.10755\,V_{\rm bin}$ ($q \to 0$, exact) and $\sqrt{5}\,V_{\rm bin} = 2.23607\,V_{\rm bin}$ ($q = 1$, Pineault & Duquet 1993 Eq. A3 COM-focused slingshot bound), producing a **non-monotonic high-$v$ dip** at $q = 1$: $H_1(v)(v/V_{\rm bin})^2$ peaks at $6.285 \pm 0.106$ ($v = 0.884\,V_{\rm bin}$), drops to $4.454 \pm 0.288$ at $v = 2.0\,V_{\rm bin}$ (**$13.6\sigma$ below Gould's $8\pi/3 = 8.378$**), and rises monotonically back through $4.82 \pm 0.53$ ($2.5\,V_{\rm bin}$), $5.29 \pm 0.89$ ($3.0\,V_{\rm bin}$), and $6.09 \pm 1.94$ ($4.0\,V_{\rm bin}$), resolving Quinlan's (1996) discrepancy between $H_0 w^2 = 5.79$ and Gould's $8.38$.

2. **Reproducible 8-Mass-Ratio Benchmark ($q \in [1/1024, 1]$) and Mass-Ratio Dependence of $v_{1/\sqrt{2}}(q)$:**
   From $21{,}830{,}000$ unsoftened, antithetically paired adaptive DOPRI5 restricted 3-body trajectories across 8 mass ratios (`r3bp_survey.py` + `r3bp_smallq_boost.py`, 170 raw runs merged into 159 $(q, \tilde{v})$ points saved in `data/r3bp_all_raw_H1.csv`, with two-stage continuation up to $8\text{--}12\times 10^6$ steps at $q \le 1/256$ eliminating the $10^6$-step truncation bias seen in Quinlan 1996 and issue #12950), deterministic extraction (`extract_turnover.py`, local unweighted quadratic crossing fit, with 10,000-draw parametric Monte Carlo statistical uncertainties propagating both $H_0$ and crossover-window errors alongside an explicit local-estimator method-spread column comparing weighted quadratic and unweighted cubic fits) yields:

   | $q = m_2/m_1$ | $x = m_2/M_{12}$ | $H_0(q)$ | $v_{1/\sqrt{2}} / \sqrt{G m_2/a}$ | Method spread | $v_{1/\sqrt{2}} / V_{\rm bin}$ | $v_{1/\sqrt{2}} / \sqrt{G\mu/a}$ | Global Quinlan $w_Q / \sqrt{G m_2/a}$ | Quinlan $\chi^2_Q/\mathrm{dof}$ |
   |---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | $1$ | $0.5000$ | $18.185 \pm 0.054$ | $0.8080 \pm 0.0058$ | $0.0007$ | $0.5714 \pm 0.0041$ | $1.1427 \pm 0.0081$ | $0.8287$ | $676.3/21$ |
   | $1/2$ | $0.3333$ | $19.076 \pm 0.059$ | $0.8894 \pm 0.0061$ | $0.0014$ | $0.5135 \pm 0.0035$ | $1.0893 \pm 0.0075$ | $0.9169$ | $582.9/19$ |
   | $1/4$ | $0.2000$ | $20.406 \pm 0.069$ | $0.8978 \pm 0.0068$ | $0.0002$ | $0.4015 \pm 0.0030$ | $1.0038 \pm 0.0076$ | $0.9437$ | $538.3/19$ |
   | $1/8$ | $0.1111$ | $21.334 \pm 0.081$ | $0.8865 \pm 0.0075$ | $0.0004$ | $0.2955 \pm 0.0025$ | $0.9403 \pm 0.0080$ | $0.9428$ | $587.6/19$ |
   | $1/16$ | $0.0588$ | $22.230 \pm 0.101$ | $0.8713 \pm 0.0083$ | $0.0021$ | $0.2113 \pm 0.0020$ | $0.8981 \pm 0.0086$ | $0.9318$ | $402.5/19$ |
   | $1/64$ | $0.0154$ | $23.583 \pm 0.103$ | $0.8706 \pm 0.0086$ | $0.0043$ | $0.1080 \pm 0.0011$ | $0.8774 \pm 0.0087$ | $0.9262$ | $405.4/19$ |
   | $1/256$ | $0.0039$ | $24.846 \pm 0.271$ | $0.8739 \pm 0.0201$ | $0.0108$ | $0.0545 \pm 0.0013$ | $0.8756 \pm 0.0201$ | $0.9387$ | $89.4/15$ |
   | $1/1024$ | $0.0010$ | $24.981 \pm 0.489$ | $0.8788 \pm 0.0603$ | $0.0110$ | $0.0274 \pm 0.0019$ | $0.8792 \pm 0.0604$ | $0.9680$ | $38.0/9$ |
   | Frozen MWH ($q\to 0$ approx.) | $0$ | $22.124 \pm 0.125$ | $0.8912 \pm 0.0021$ | — | — | $0.8912 \pm 0.0021$ | — | — |

   - **Strict Monotonicity and Hill-Radius Scaling of $H_0(q)$:** With deep two-stage continuation eliminating the premature step-truncation drop at $q = 1/256$, $H_0(q)$ rises **strictly monotonically** across all 8 mass ratios ($18.185 < 19.076 < \cdots < 24.846 < 24.981$) and is well described by **Hill-radius scaling** $x^{1/3} = (m_2/M_{12})^{1/3}$:
     $$H_0(x) = (26.177 \pm 0.104) - (10.095 \pm 0.164)\,x^{1/3} \qquad (\chi^2 = 8.59/6,\; p = 0.198),$$
     consistent with a free power-law fit $H_0(x) = (25.995 \pm 0.391) - (9.971 \pm 0.301)\,x^{0.346 \pm 0.028}$ ($\chi^2 = 8.37/5, p = 0.137$), whereas the older $\sqrt{x}$ fit is strongly rejected ($\chi^2 = 33.96/6, p = 6.84\times 10^{-6}$).
   - **Non-Monotonic Mass-Ratio Dependence of $v_{1/\sqrt{2}}(q)/\sqrt{Gm_2/a}$ and Clean Small-$q$ Consensus:**
     - Both Quinlan's constant $0.85$ ($\chi^2 = 181.93/8, p = 4.04\times 10^{-35}$, $>12\sigma$) and *any* constant ratio ($0.8668 \pm 0.0028$, $\chi^2 = 146.16/7, p = 2.60\times 10^{-28}$, $>11\sigma$) are ruled out.
     - $v_{1/\sqrt{2}}/v_2$ rises sharply by $+0.0898 \pm 0.0089$ ($+10.07\sigma$, $+11.1\%$) from $0.8080 \pm 0.0058$ at $q = 1$ to a peak $0.8978 \pm 0.0068$ near $q = 1/4$, then relaxes gently by $-0.0266 \pm 0.0089$ ($-3.00\sigma$) to a statistically flat small-$q$ plateau across all four mass ratios $q \in \{1/16, 1/64, 1/256, 1/1024\}$ with weighted mean
       $$\left.\frac{v_{1/\sqrt{2}}}{\sqrt{G m_2/a}}\right|_{q \le 1/16} = 0.8713 \pm 0.0057 \qquad (\chi^2 = 0.04/3,\; p = 0.998).$$
     - In reduced-mass units, $v_{1/\sqrt{2}}/\sqrt{G\mu/a}$ increases monotonically (within small-$q$ statistical uncertainty) by $+30.5\text{--}31.2\%$ from $\approx 0.871\text{--}0.876$ ($q \ll 1$) to $1.1427 \pm 0.0081$ ($q = 1$).
     - **Empirical Interpolation Formula (explicitly empirical, not a first-principles derivation):** Across all 8 mass ratios ($x = m_2/M_{12} \in [0.001, 0.5]$), the three-parameter cubic polynomial in $x$ reproduces every measured turnover within $0.6\sigma$:
       $$\frac{v_{1/\sqrt{2}}(x)}{\sqrt{G m_2/a}} = (0.8731 \pm 0.0049) + (1.0344 \pm 0.1988)\,x^2 - (2.5937 \pm 0.3851)\,x^3 \qquad (\chi^2 = 1.32/5,\; p = 0.933),$$
       with $v(0) = 0.8731 \pm 0.0049$ matching the small-$q$ R3BP consensus $0.8713 \pm 0.0057$ to $0.3\sigma$. (For completeness, we also audit the legacy 1-parameter MWH-anchored ansatz from issue #12950 on the converged dataset: it yields $\chi^2 = 8.63/7, p = 0.280$ with the rejected $\sqrt{x}$ $H_0$ fit and $\chi^2 = 12.72/7, p = 0.079$ with the Hill $x^{1/3}$ $H_0$ fit, systematically underpredicting $v(0)$ at $0.819\text{--}0.846$ because inserting the full R3BP $H_0$—which includes deep-capture ejections—into the MWH-only $\sqrt{16\pi/(3H_0)}$ factor omits the corresponding change in $\Phi$.)

## Claim

partial result

## Which open part

Physics Commons problem PC-6060 (posed by Quinlan 1996, restated as open by Bhalla et al. 2026, and left unresolved by Caputo, Tomaselli & Hamilton 2026's adiabatic/impulsive Fokker–Planck analysis) asks to: (1) derive the crossover of $H_1(v)$ between the slow-encounter plateau $H_0$ and the high-$v$ $v^{-2}$ falloff from the scattering dynamics, and (2) determine the mass-ratio dependence of the speed $v_{1/\sqrt{2}}(q)$ where $H_1(v)$ first falls to $H_0/\sqrt{2}$.

- **Resolved here:**
  1. First-principles analytical derivation of the exact Liouville sum rule, the exact all-$h$ renewal identity $G(h) = \mathbb{E}[H_+]\mathbb{P}(H_+ > h)$, the exact Wiener–Hopf overshoot theorem ($\mathcal{R}_{\rm WH} = 2$), the frozen-orbit MWH crossover approximation $\mathcal{H}_{\rm MWH}(\tilde{v})$ and its exact intermediate asymptote $\frac{16\pi}{3}\frac{Gm_2}{av^2}$ (giving the parametric plateau-to-tail matching scale $w_{\rm match} = \sqrt{16\pi/(3H_0)}\sqrt{Gm_2/a}$), the corrected small-$v$ non-analytic shoulder ($\tilde{v}^2[\ln(1/\tilde{v})]^{5/3}$ leading in frozen-orbit $q \to 0$ with exact universal coefficient $C_{5/3}^{\rm MWH} = \frac{3^{5/3}(2^{2/3}-1)}{10\pi} = 0.116677$ once $m=2$ extremum asymmetry is included, vs. $0.315311$ in the pure $m=1$ harmonic model, and regulated to $\mathcal{O}(v^2[\ln(1/v)]^{2/3}\ln\ln(1/v))$ at fixed finite $q > 0$), the exact single-pass Chandrasekhar hard-scattering drag $12.3880\,q$, and the physical explanation of both the $+25\%$ small-$q$ overshoot bump and the $13.6\sigma$ $q = 1$ dip at $v = 2\,V_{\rm bin}$.
  2. Quantitative decomposition and physical reconciliation of the gap between frozen-orbit MWH ($\mathcal{H}_{\rm MWH}(0) = 22.124 \pm 0.125$, $\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912 \pm 0.0021$) and full small-$q$ R3BP ($H_0 \to 24.85\text{--}26.18$, $v_{1/\sqrt{2}}/v_2 = 0.8713 \pm 0.0057$ for $q \le 1/16$) via the non-perturbative gambler's-ruin deep-capture / hard-ejection channel inside $H_{\rm cap}$.
  3. Complete, reproducible 8-mass-ratio determination of $H_0(q)$ and $v_{1/\sqrt{2}}(q)$ across three decades ($q \in [1/1024, 1]$, $21.83\times 10^6$ R3BP orbits + $100{,}000$ MWH orbits) with all production scripts, raw $H_1(v)$ tables, 5-parameter convergence audits, and independent verification from raw data, ruling out constant $v_{1/\sqrt{2}}/v_2$ at $>11\sigma$ and Quinlan's $0.85$ at $>12\sigma$.
- **Still open (why this is classified honestly as `partial result`):**
  1. An analytical closed-form calculation of the non-perturbative $\mathcal{O}(1)$ gambler's-ruin deep-capture residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ ($\sim 11\text{--}15\%$ of $H_0$ as $q \to 0$), which requires solving the coupled 3D secular/chaotic diffusion-plus-hard-ejection transport equation inside the bound chaotic sea $E \sim -\mathcal{O}(1)$.
  2. A purely analytical (non-empirical) derivation of the full finite-$q$ crossover curve $H_1(v; q)$ and the $q = 1 \to 1/4$ peak in $v_{1/\sqrt{2}}/v_2$, where strong three-body chaos and overlapping velocity scales ($v_2 \sim V_{\rm bin}$) preclude perturbative timescale separation.
  3. Because the gambler's-ruin deep-capture variance grows as $\mathrm{Var}[H_1] \propto q^{-1}$ while deep-sea residence times grow as $N_{\rm esc} \sim q^{-2}$, direct R3BP uncertainties at $q = 1/1024$ remain $\pm 6.9\%$ on $v_{1/\sqrt{2}}$ and $\pm 2.0\%$ on $H_0$ (with residual deep-abandonment fraction $8.0\times 10^{-4}$ at $12\times 10^6$ steps), leaving sub-percent direct R3BP verification of the extrapolated Hill intercept $H_0(0) \approx 26.18$ at $q \le 10^{-4}$ open.

## Derivation

We work in binary units $G = M_{12} = a = 1$ (so $V_{\rm bin} = 1$, $m_1 = (1+q)^{-1}$, $m_2 = x = q(1+q)^{-1}$, $\mu = m_1 m_2$, and $v_2 = \sqrt{m_2} = \sqrt{x}$). The circular binary orbits at $\mathbf{r}_1(t) = -m_2(\cos t, \sin t, 0)$ and $\mathbf{r}_2(t) = m_1(\cos t, \sin t, 0)$, conserving the Jacobi integral $J_C = E - L_z$ along every test-particle trajectory. The dimensionless hardening rate is
$$H_1(v; q) = \frac{2 v^2}{\mu} \int_0^\infty 2\pi b\,\langle \Delta E_3 \rangle(b; v)\,db = \frac{4 E_i}{\mu} \int_0^\infty (E_f - E_i)\,\frac{d\sigma(E_i \to E_f)}{dE_f}\,dE_f, \qquad E_i = \frac{1}{2} v^2.$$

### 1. Exact Liouville / Time-Reversal Sum Rule
By Liouville's theorem and time-reversal invariance $(t, \mathbf{r}, \mathbf{v}) \mapsto (-t, \mathbf{r}, -\mathbf{v})$ (coupled with reflecting the binary orbital phase), the energy-weighted differential scattering kernel $\Phi(E_i, E_f; q) \equiv E_i\,\frac{d\sigma(E_i \to E_f)}{dE_f} \ge 0$ is strictly symmetric: $\Phi(E_i, E_f; q) = \Phi(E_f, E_i; q)$ for all $E_i, E_f > 0$ and all $q \in (0, 1]$. Integrating $H_1(E; q) = \frac{4}{\mu}\int_0^\infty (E_f - E)\Phi(E, E_f; q)\,dE_f$ over $E \in [0, E_c]$, the symmetric square $[0, E_c]^2$ cancels identically by antisymmetry of $(E_f - E)\Phi(E, E_f)$, leaving
$$\int_0^{E_c} H_1(E; q)\,dE = \frac{4}{\mu} \int_0^{E_c} dE_i \int_{E_c}^\infty dE_f\,(E_f - E_i)\,\Phi(E_i, E_f; q) > 0 \qquad \forall\, E_c > 0.$$
This rules out net cumulative softening over any interval $[0, E_c]$ and shows that at $E_i \ll 1$, net hardening is driven by the escape boundary at $E = 0$: particles scattered to $E < 0$ are temporarily captured and must eventually re-emerge at $E_f > 0$.

### 2. Frozen-Orbit Melnikov–Wiener–Hopf (MWH) Approximation for $q \to 0$
Take $q \to 0$ at fixed rescaled incident speed $\tilde{v} = v/\sqrt{Gm_2/a} = v/\sqrt{q}$ ($\varepsilon_0 \equiv E_i/q = \frac{1}{2}\tilde{v}^2 = \mathcal{O}(1)$). Because $v = \mathcal{O}(q^{1/2}) \ll 1$, incoming trajectories approach $m_1$ on parabolic Kepler orbits $\mathbf{r}_0(t)$ parameterized by perihelion $Q = r_p \in (0, \infty)$ (with uniform impact-parameter measure $2\pi b\,db = (4\pi/v^2)\,dQ$, so $H_1 = 4\pi \int_0^\infty \langle \Delta E/q \rangle\,dQ$), inclination $\cos i \in [-1, 1]$, argument of perihelion $\omega \in [0, 2\pi)$, and binary phase $\Omega \in [0, 2\pi)$ at perihelion passage.

Evaluating $\dot{E} = -\mathbf{v}_0 \cdot \nabla\Phi_2$ along the unperturbed parabolic orbit (with Barker parameter $\eta = \tan(f/2)$, $r_0 = Q(1+\eta^2)$, $t = \sqrt{2 Q^3}(\eta + \eta^3/3)$) yields the exact first-order rescaled energy kick $u \equiv \Delta E^{(1)}/q$:
$$u(Q, i, \omega, \Omega) = \frac{\partial W}{\partial \Omega} = \int_{-\infty}^\infty \left[\mathbf{r}_0(t) \cdot \mathbf{v}_2(t + \Omega)\right]\left(\frac{1}{r_0(t)^3} - \frac{1}{|\mathbf{r}_0(t) - \mathbf{r}_2(t + \Omega)|^3}\right)dt,$$
where $W(Q, i, \omega, \Omega) = \int_{-\infty}^\infty (|\mathbf{r}_0 - \mathbf{r}_2|^{-1} - \mathbf{r}_0\cdot\mathbf{r}_2/r_0^3)\,dt$ is the $2\pi$-periodic Melnikov potential. Two exact identities follow immediately:
1. **Zero single-pass mean:** $\int_0^{2\pi} u(Q, i, \omega, \Omega)\,d\Omega = W(2\pi) - W(0) \equiv 0$, proving that first-order direct scattering produces zero net hardening.
2. **Time-reversal antisymmetry:** Under $(\omega, \Omega) \mapsto (-\omega, -\Omega)$ and $t \mapsto -t$, $u(Q, i, -\omega, -\Omega) \equiv -u(Q, i, \omega, \Omega)$.

When an orbit is captured ($\varepsilon_1 = \varepsilon_0 + u(\Omega_1) \le 0$), its bound Keplerian period scales as $T_{\rm orb} = 2\pi(2|\varepsilon_1|q)^{-3/2} = \mathcal{O}(q^{-3/2}) \gg 2\pi$ (Tomaselli & Spieksma 2026), randomizing successive phases $\Omega_2, \Omega_3, \dots \stackrel{\rm i.i.d.}{\sim} \mathrm{Unif}[0, 2\pi)$. Under the **frozen-orbit approximation**—holding $(Q, i, \omega)$ fixed across successive returns and neglecting secular evolution and non-perturbative close encounters inside $E \sim -\mathcal{O}(1)$—the rescaled energy executes a zero-mean renewal random walk $\varepsilon_{k+1} = \varepsilon_k + u(\Omega_{k+1})$ with escape stopping time $\tau = \inf\{k \ge 1 : \varepsilon_k > 0\}$. Averaging over $(Q, \cos i, \omega)$ defines the parameter-free MWH approximation:
$$\mathcal{H}_{\rm MWH}(\tilde{v}) = 4\pi \int_0^\infty dQ\,\left\langle G_{Q,i,\omega}\!\left(\tfrac{1}{2}\tilde{v}^2\right) \right\rangle_{\cos i, \omega}, \qquad G(\varepsilon_0) \equiv \mathbb{E}[\varepsilon_\tau - \varepsilon_0].$$
As shown in Section 5 below, $\mathcal{H}_{\rm MWH}(\tilde{v})$ is exact for single-pass direct escape $\mathcal{H}_{\rm dir}^{\rm MWH}(\tilde{v})$ and perturbative multi-pass diffusion, but omits the $\mathcal{O}(1)$ non-perturbative deep-capture / hard-ejection residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$, so it must be treated as a first-principles *approximation* rather than the exact $q \to 0$ theory.

#### Close-Crossing Dipole Exactness and $L^1$-Integrability
For $Q < 1$, the parabolic orbit crosses the unit sphere $r_0 = 1$ twice at $\eta_\pm = \pm\sqrt{1/Q - 1}$ with height $z_* = \sin i\sin(\omega \pm f_*)$ ($\cos f_* = 2Q - 1$) and local speed $v_0 = \sqrt{2}$ (hence $v_{\rm rel} = |\mathbf{v}_0 - \mathbf{v}_2| \ge \sqrt{2} - 1 > 0$ strictly everywhere). Shifting the planet phase by $\delta\Omega$ around the crossing shifts $\mathbf{d} = (0, -\delta\Omega, z_*)$, giving perpendicular impact parameter
$$b_\perp^2(\delta\Omega) = b_{\min}^2 + \frac{v_r^2 + v_z^2}{v_{\rm rel}^2}(\delta\Omega - \delta\Omega_0)^2, \qquad b_{\min} = \frac{|v_r|}{\sqrt{v_r^2 + v_z^2}}\,|z_*|, \qquad \delta\Omega_0 = -\frac{v_z(v_\phi - 1)}{v_r^2 + v_z^2}\,z_*.$$
Because $\mathbf{v}_2 \cdot \mathbf{b}_\perp \equiv -\frac{1}{2}\partial_{\delta\Omega}(b_\perp^2)$, the close-crossing kick is purely antisymmetric around $\delta\Omega_0$:
$$u_{\rm close}(\delta\Omega) = \frac{2 w s / v_{\rm rel}}{b_{\min}^2 + s^2}, \qquad s = w(\delta\Omega - \delta\Omega_0), \qquad w = \frac{\sqrt{v_r^2 + v_z^2}}{v_{\rm rel}}, \qquad u_{\max} = \frac{v_r^2 + v_z^2}{v_{\rm rel}^2 |v_r|\,|z_*|}.$$
As $b_{\min} \to 0$, $u(\Omega)$ approaches the exact symmetric truncated-Cauchy distribution $P(|u| > U) = \frac{2}{\pi v_{\rm rel} U}\sqrt{1 - (U/u_{\max})^2}$ ($1 \ll U \le u_{\max}$) with variance $\sigma^2 \propto b_{\min}^{-1}$. Pairing $(Q, i, \omega)$ with $(Q, i, -\omega)$ (which exchanges ascending and descending ladder heights $H_+ \leftrightarrow H_-$) via Spitzer's exact identity $\mathbb{E}[H_+]\mathbb{E}[H_-] = \sigma^2/2$ yields
$$\frac{1}{2}\big(G_{Q,i,\omega}(0) + G_{Q,i,-\omega}(0)\big) = \frac{1}{2}\big(\mathbb{E}[H_+] + \mathbb{E}[H_-]\big) \ge \frac{\sigma}{\sqrt{2}},$$
establishing both the exact lower bound $\mathcal{H}_{\rm MWH}(0) \ge \mathcal{H}_{\rm Spitzer}(0)$ and strict $L^1$-finiteness without softening, since $\sigma \propto b_{\min}^{-1/2} \propto (1 - Q)^{-1/4}|z_*|^{-1/2}$ is integrable over $Q \in (0, 1)$ and $z_*$.

### 3. Exact All-$h$ Renewal Identity, Wiener–Hopf Overshoot Theorem ($\mathcal{R}_{\rm WH} \equiv 2$), and the $\frac{16\pi}{3}\frac{Gm_2}{av^2}$ Intermediate Tail
Let $p(x) = p(-x)$ be any symmetric finite-variance jump density ($\sigma^2 = \int_{-\infty}^\infty x^2 p(x)\,dx < \infty$), and let $u(a)$ ($a \ge 0$) denote the expected overshoot above $0$ for a walk starting at depth $-a$, satisfying the Wiener–Hopf integral equation
$$u(a) = \int_{-\infty}^a u(a - x)\,p(x)\,dx + \int_a^\infty (x - a)\,p(x)\,dx \qquad (a \ge 0).$$
By Wald's identity for the renewal function $U_+(s) = \sum_{n=0}^\infty \mathbb{P}(S_n^+ \le s)$ of the strictly ascending ladder process ($S_n^+$ with increments $H_+$, $\mathbb{E}[H_+] = \sigma/\sqrt{2}$), the expected first-passage position above level $s$ is $s + u(s) = \mathbb{E}[H_+]\,U_+(s)$. Substituting this into the capture-rectified hardening kernel $G(h) = \int_0^\infty (s + u(s))p(s + h)\,ds$ (using $\int_{-\infty}^\infty x p(x)\,dx = 0$ so $\int_{-h}^\infty x p(x)\,dx = \int_h^\infty x p(x)\,dx$) and integrating by parts using duality for the ascending ladder density $f_{H_+}(y) = \int_{[0,\infty)} p(s + y)\,dU_-(s)$ (with $U_- = U_+$ by symmetry):
$$G(h) = \mathbb{E}[H_+]\int_0^\infty U_+(s)\,p(s + h)\,ds = \mathbb{E}[H_+]\int_h^\infty dy \int_{[0,\infty)} p(s + y)\,dU_-(s) = \mathbb{E}[H_+]\,\mathbb{P}(H_+ > h) = \frac{\sigma}{\sqrt{2}}\,\mathbb{P}(H_+ > h)$$
for **all $h \ge 0$**. Two immediate corollaries follow:
1. **Exact All-$h$ Derivative:** $G'(h) = -\mathbb{E}[H_+]\,f_{H_+}(h)$ for all $h > 0$, generalizing the $h \to 0^+$ Spitzer–Baxter slope $G'(0^+) = -\mathbb{E}[H_+]\,f_{H_+}(0^+) = \frac{\mathbb{E}[H_+]}{\pi}\int_0^\infty \ln(1 - \hat{p}(t))\,dt$.
2. **One-Line Proof of the Wiener–Hopf Overshoot Theorem ($\mathcal{R}_{\rm WH} \equiv 2$):** Integrating $G(h)$ over $h \in (0, \infty)$ gives $\int_0^\infty G(h)\,dh = \mathbb{E}[H_+]\int_0^\infty \mathbb{P}(H_+ > h)\,dh = (\mathbb{E}[H_+])^2 = \frac{\sigma^2}{2}$, whereas the single-pass capture-truncation integral is $\int_0^\infty G_1(h)\,dh = \int_0^\infty dh \int_h^\infty (x - h)p(x)\,dx = \int_0^\infty \frac{x^2}{2}p(x)\,dx = \frac{\sigma^2}{4}$. Therefore, for *every* symmetric finite-variance jump measure,
   $$\mathcal{R}_{\rm WH} \equiv \frac{\int_0^\infty G(h)\,dh}{\int_0^\infty G_1(h)\,dh} \equiv 2.$$

For $\tilde{v} \gg 1$ ($\varepsilon_0 \gg 1$), only close-crossing orbits with $u_{\max} > \varepsilon_0$ contribute. Averaging over $\omega$ near the zeros of $z_* = \sin i\sin(\omega \pm f_*)$ integrates over $|z_*|$ with flat measure $d|z_*| = (c/\varepsilon_0)\,dr$ (with $|\sin i|^{-1}$ canceling $d(\cos i) = -\sin i\,di$). Summing 2 crossings $\times$ 2 zeros $\times$ 2 signs with $\int_0^1 \sqrt{1 - t^2}\,dt = \pi/4$ and $\mathcal{R}_{\rm WH} = 2$ gives
$$\mathcal{H}_{\rm MWH}(\varepsilon_0) \sim \frac{4}{\varepsilon_0}\int_0^1 dQ \int_0^\pi di\,\frac{2(1 - Q) + 2 Q\sin^2 i}{\sqrt{2(1 - Q)}\,(3 - 2\sqrt{2 Q}\cos i)^{3/2}}.$$
Setting $u = \sqrt{2 Q} \in [0, \sqrt{2}]$, $(u, i)$ covers the quarter-sphere $(v_r > 0, v_z > 0)$ of velocity radius $v_0 = \sqrt{2}$, reducing the integral identically to the Legendre identity $\int_{-1}^1 \frac{1 - c^2}{(v_0^2 + 1 - 2 v_0 c)^{3/2}}\,dc = \frac{4}{3 v_0^3}$ ($v_0 > 1$):
$$\mathcal{H}_{\rm MWH}(\varepsilon_0) \sim \frac{4\sqrt{2}}{\varepsilon_0}\cdot\frac{\pi}{2}\cdot v_0^2\cdot\frac{4}{3 v_0^3} = \frac{8\pi}{3\varepsilon_0} = \frac{16\pi}{3\tilde{v}^2} \qquad (\tilde{v} \gg 1).$$
Equating the slow plateau $H_0$ to this intermediate asymptote defines the **plateau-to-tail asymptote-matching scale**:
$$w_{\rm match} \equiv \sqrt{\frac{16\pi}{3 H_0}}\sqrt{\frac{G m_2}{a}}.$$
This identifies the parametric turnover scaling $\Theta(\sqrt{Gm_2/a})$ and order-unity numerical scale ($w_{\rm match}^{\rm MWH} = 0.8702\sqrt{Gm_2/a}$ for $\mathcal{H}_{\rm MWH}(0) = 22.124$), but is **not** a derivation of the $H_0/\sqrt{2}$ crossing speed: at $\tilde{v} = w_{\rm match}^{\rm MWH}$, the tail $\frac{16\pi}{3\tilde{v}^2}$ equals $H_0$ (not $H_0/\sqrt{2}$), whereas the actual curve $\mathcal{H}_{\rm MWH}(0.8702) = 15.868$ sits $28.3\%$ below the tail. Finding the $H_0/\sqrt{2}$ root requires evaluating the full crossover curve, which yields $\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912 \pm 0.0021$ ($\Phi_{\rm MWH} = 1.0240$).

### 4. Corrected Small-$v$ Non-Analytic Shoulder ($v \to 0^+$)
For distant adiabatic encounters ($Q \gg 1$), the single-pass Melnikov kick reduces to its lowest oscillating multipole harmonic $u(\Omega) \simeq A(Q, i, \omega)\cos(m\Omega - \phi)$ ($m = 1$ from the $\ell = 3$ octupole for $q < 1$; $m = 2$ from the $\ell = 2$ quadrupole for $q = 1$, where odd $\ell$ vanish by $\mathbb{Z}_2$ symmetry). By steepest descent around the Barker branch points $\eta = \pm i$, $A(Q, i, \omega) \simeq A_0(i, \omega)\,Q^\alpha e^{-\beta_m Q^{3/2}}$ with $\beta_m = \frac{2\sqrt{2}\,m}{3}$ ($\beta_1 = 0.9428$, $\beta_2 = 1.8856$).

For the unit-amplitude Arcsine jump distribution $u = \cos\theta$ ($\hat{p}(t) = J_0(t)$, $\sigma^2 = 1/2$, $\mathbb{E}[H_+] = 1/2$), the exact Spitzer–Baxter Laplace transform of $H_+$ is
$$1 - \mathbb{E}\!\left[e^{-s H_+}\right] = \exp\!\left(\frac{s}{\pi}\int_0^\infty \frac{\ln(1 - J_0(t))}{s^2 + t^2}\,dt\right) \qquad (s > 0).$$
Because $J_0(t) \sim \sqrt{2/(\pi t)}\cos(t - \pi/4)$, the non-oscillating part of $\ln(1 - J_0(t)) = -J_0(t) - \frac{1}{2}J_0(t)^2 - \cdots$ decays as $-1/(2\pi t)$. Splitting $\ln(1 - J_0(t)) = -\frac{t}{2\pi(1+t^2)} + r(t)$ gives as $s \to \infty$:
$$\mathbb{E}\!\left[e^{-s H_+}\right] = \frac{\frac{1}{2\pi^2}\ln s + C_L + o(1)}{s}, \qquad C_L = \frac{1}{\pi} - \frac{1}{\pi}\int_0^\infty \!\left[\ln(1 - J_0(t)) + J_0(t) + \frac{t}{2\pi(1+t^2)}\right]dt = 1.14329.$$
Inverting the Laplace transform yields $f_{H_+}^{\rm arc}(x) = \frac{1}{2\pi^2}\ln(1/x) + (C_L - \frac{\gamma_E}{2\pi^2}) + o(1)$ as $x \to 0^+$. Applying our exact identity $g(0) - g(\eta) = \mathbb{E}[H_+]\int_0^\eta f_{H_+}^{\rm arc}(x)\,dx$ with $\mathbb{E}[H_+] = \frac{1}{2}$ yields
$$g(0) - g(\eta) = \frac{1}{4\pi^2}\,\eta\ln(1/\eta) + c_{\rm arc}\,\eta + o(\eta), \qquad c_{\rm arc} = \frac{1}{2}\!\left(C_L + \frac{1 - \gamma_E}{2\pi^2}\right) = 0.58235.$$

Now integrate $4\pi\int_0^{Q_{\rm cap}} \langle A_1\,[g(0) - g(\varepsilon_0/A_1)]\rangle\,dQ$ over $Q \in [0, Q_{\rm cap}(\varepsilon_0)]$ where $\varepsilon_0 = \frac{1}{2}\tilde{v}^2$ and $Q_{\rm cap} = \beta_1^{-2/3}[\ln(1/\varepsilon_0)]^{2/3}\,(1 + o(1))$:
- **Frozen-orbit MWH limit ($q \to 0$ taken before $\tilde{v} \to 0^+$):** In a pure symmetric single-harmonic ($m=1$) Arcsine walk $u(\Omega) = A_1\cos(\Omega - \phi_1)$ ($u_+ + u_- \equiv 0$), the $\frac{1}{2\pi^2}\ln(1/\eta)$ caustic in $f_{H_+}^{\rm arc}(\eta)$ arises from the $n = 2$ self-convolution $\frac{1}{2}f_{S_2}(\eta) = \frac{1}{2}\int p(x)\,p(\eta - x)\,dx$ of the matching endpoint singularities $u_+ = -u_-$. Substituting $\ln(A_1/\varepsilon_0) = \ln(1/\varepsilon_0) - \beta_1 Q^{3/2} + \alpha_1\ln Q + \ln A_0$ and $\int_0^1 (1 - u^{3/2})\,du = \frac{3}{5}$ yields the pure-$m=1$ coefficient
  $$C_{5/3}^{\rm pure} = \frac{3\cdot 2^{2/3}}{5\pi\,\beta_1^{2/3}} = \frac{3^{5/3}}{5\pi\,2^{1/3}} = 0.315311.$$
  In the **full frozen-orbit Melnikov integral**, however, the second harmonic $A_2\cos(2\Omega - \phi_2)$ ($A_2 \propto e^{-2\beta_1 Q^{3/2}}$) breaks extremum symmetry generically: $\Delta u \equiv u_+ + u_- \simeq 2 A_2\cos(2\phi_1 - \phi_2) \neq 0$ for $\omega \notin \{0, \pi/2, \pi, 3\pi/2\}$ (with the integrable $\ln|\sin 2\omega|$ zeros contributing only $\mathcal{O}(1)$). Because the $n=2$ self-convolution endpoints are separated by $|\Delta u|$, $f_{H_\pm}(0^+)$ saturates at $\frac{1}{2\pi^2 A_1}\ln(A_1/|\Delta u|) + \mathcal{O}(A_1^{-1})$ whenever $\varepsilon_0 \ll |\Delta u| \sim e^{-2\beta_1 Q^{3/2}}$ (i.e., $Q < 2^{-2/3} Q_{\rm cap}$), where $\ln(A_1/|\Delta u|) \simeq \beta_1 Q^{3/2} = \ln(1/\varepsilon_0)\,u^{3/2}$, while retaining $\ln(A_1/\varepsilon_0) \simeq \ln(1/\varepsilon_0)(1 - u^{3/2})$ for $2^{-2/3} Q_{\rm cap} < Q < Q_{\rm cap}$. Integrating $\int_0^1 \min(u^{3/2}, 1 - u^{3/2})\,du = \frac{3}{5}(1 - 2^{-2/3})$ preserves the exact $\tilde{v}^2[\ln(1/\tilde{v})]^{5/3}$ leading scaling while giving the exact full frozen-orbit MWH expansion
  $$\mathcal{H}_{\rm MWH}(0) - \mathcal{H}_{\rm MWH}(\tilde{v}) = C_{5/3}^{\rm MWH}\,\tilde{v}^2[\ln(1/\tilde{v})]^{5/3} + \mathcal{O}\!\left(\tilde{v}^2[\ln(1/\tilde{v})]^{2/3}\ln\ln(1/\tilde{v})\right) + C_{2/3}\,\tilde{v}^2[\ln(1/\tilde{v})]^{2/3} + \cdots,$$
  with **exact universal leading coefficient**
  $$C_{5/3}^{\rm MWH} = (1 - 2^{-2/3})\,C_{5/3}^{\rm pure} = \frac{3^{5/3}\left(2^{2/3} - 1\right)}{10\pi} = 0.116677.$$
  Because $[\ln(1/\tilde{v})]^{5/3} / [\ln(1/\tilde{v})]^{2/3} = \ln(1/\tilde{v}) \to +\infty$ as $\tilde{v} \to 0^+$, the **$5/3$ term is strictly leading** (correcting the erroneous statement in issue #12950 that called it sub-leading). Numerically, however, the sub-leading Arcsine constant term $C_{2/3}^{\rm arc} = 2\pi c_{\rm arc}(2/\beta_1)^{2/3} = 6.0409$ has a $51.8\times$ larger prefactor ($19.2\times$ in the pure $m=1$ model), so it dominates at practical speeds ($\tilde{v} \gtrsim 10^{-2}$; at $\tilde{v} = 0.02$ the leading $5/3$ term contributes $5.3\%$ of $\Delta\mathcal{H}_{\rm MWH}$, or $14.3\%$ in the pure $m=1$ estimate) and is overtaken by the $5/3$ term only below $\tilde{v}_*^{\rm MWH} = \exp(-C_{2/3}^{\rm arc}/C_{5/3}^{\rm MWH}) = 3.27\times 10^{-23}$ ($\tilde{v}_*^{\rm pure} = 4.78\times 10^{-9}$).
- **Fixed finite $q > 0$ as $v \to 0^+$ (opposite order of limits):** At fixed $q > 0$, secular $m=0$ quadrupole precession shifts $\omega$ by $\Delta\omega \sim \mu/Q^2$ on every pericenter passage. Because $A_1(Q, i, \omega)$ varies smoothly with $\omega$ (verified directly at $Q = 3, \cos i = 0$: $11.4\%$ modulation between $\omega = 0$ and $\pi/2$), precession smears the sharp Arcsine turning points over fractional width $\delta\eta \sim \mu/Q^2 \gg e^{-\beta_1 Q^{3/2}}$ for all large $Q$. This cuts off the $\ln(1/\eta)$ caustic singularity at $\ln(Q^2/\mu) \sim \ln\ln(1/v)$, reducing the leading finite-$q$ scaling to $\mathcal{O}(v^2[\ln(1/v)]^{2/3}\ln\ln(1/v))$ (with $m = 1$ for $q < 1$ and $m = 2$ for $q = 1$). Both limits are strictly non-analytic at $v = 0$, explaining why Quinlan's analytic $H_0 - \mathcal{O}(v^4)$ fit fails systematically across the shoulder ($\chi^2_Q/\mathrm{dof} = 4.2\text{--}32.2$).

### 5. Non-Perturbative Deep-Capture Channel, Single-Pass Hard Drag, and $q = 1$ Dip
- **Gambler's-Ruin Deep-Capture Residual and Turnover Shift:** In full Newtonian R3BP at $q \ll 1$, a captured orbit starting at $E_1 = -|u_1|q$ has gambler's-ruin probability $P_{\rm deep} \sim |u_1|q / |E_{\rm deep}| = \mathcal{O}(q)$ of diffusing down to the tightly bound chaotic sea $E \sim -\mathcal{O}(1)$ before escaping. Inside that sea, diffusive escape back to $E = 0$ takes $N_{\rm diff} \sim q^{-2}$ binary orbits, while a single hard Rutherford deflection off $m_2$ ($b \sim b_{90,2} \sim q$, ejecting the particle with $E_f = \mathcal{O}(1)$, i.e. $\Delta E/\mu = \mathcal{O}(1/q)$) occurs at rate $\sim q^2$ per orbit ($N_{\rm hard} \sim q^{-2}$). Because $N_{\rm diff} \sim N_{\rm hard}$, hard ejections contribute an $\mathcal{O}(q)\times\mathcal{O}(1/q) = \mathcal{O}(1)$ residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ inside $H_{\rm cap}$ that survives as $q \to 0$, accompanied by heavy-tail Monte Carlo variance $\mathrm{Var}[H_1] \propto q^{-1}$ and long escape times requiring step budgets $N_{\max} \gg 10^6$ at $q \le 1/256$. Furthermore, since entry into the chaotic sea scales with the initial capture depth $\mathbb{E}[(-u_1 - \varepsilon_0)_+] = G_1(\varepsilon_0)$, the residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ decays with $\tilde{v}$ like $\mathcal{H}_{G_1}(\tilde{v})$ (turnover $0.8132 < 0.8912$), pulling the full small-$q$ R3BP turnover downward from $\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912$ toward $0.8713 \pm 0.0057$.
- **Exact Single-Pass Hard Scattering off $m_2$ ($v_0 = \sqrt{v^2 + 2 V_{\rm bin}^2} > V_2$):** Integrating the exact all-order Rutherford energy transfer $\langle \Delta E_3 \rangle_\phi = \frac{2 b_{90,2}^2}{b^2 + b_{90,2}^2}(V_2^2 - v_0 V_2 c)$ over $2\pi b\,db$ and $c \in [-1, 1]$ with $m_1$-focused density $\rho_{\rm loc} = \rho\,v_0/v$, the $\ln(b_{\max})$ term vanishes identically ($\int_{-1}^1 (V_2^2 - v_0 V_2 c)/s^3\,dc \equiv 0$ for all $v_0 > V_2$), leaving
  $$H_{1,\text{star } 2}^{\rm 1pass}(v; q \ll 1) = 2\pi q\,v_0\left[4\ln\!\left(\frac{v_0 + 1}{v_0 - 1}\right) - \frac{8}{v_0}\right],$$
  which evaluates to $12.3880\,q$ as $v \to 0$ and $\frac{16\pi}{3}q/v^2$ as $v \to \infty$ (where $m_1$ adds the second $\frac{16\pi}{3}\frac{G\mu}{a v^2}$ to recover Gould's $\frac{32\pi}{3}\frac{G\mu}{a v^2}$).
- **Kinematic Capture Ceiling and $q = 1$ Dip:** A single $180^\circ$ slingshot off $m_2$ reduces local speed by at most $2 V_2$, terminating single-pass capture at $v_{\rm cap,\max} = \sqrt{4 + 4\sqrt{2}}\,V_{\rm bin} = 3.10755\,V_{\rm bin}$ ($q \to 0$, exact) and $\sqrt{5}\,V_{\rm bin} = 2.23607\,V_{\rm bin}$ ($q = 1$, Pineault & Duquet 1993 Eq. A3 COM-focused slingshot bound). At $q = 1$, $v_2 = V_{\rm bin}/\sqrt{2}$ overlaps $V_{\rm bin}$, extinguishing capture by $v \approx 1.5\text{--}2.0\,V_{\rm bin}$ before the impulsive $b_{90} \ll a/2$ regime is reached and producing the $13.6\sigma$ dip to $H_1(2 V_{\rm bin})\cdot 4 = 4.454 \pm 0.288$ below Gould's $8\pi/3 = 8.378$.

### 6. Production Programs, Raw Data Inventory, and Convergence Audit
All production programs and raw data files are included in `/workspace/submission/PC-006060/`:
- `mwh_exact.py` $\to$ `data/mwh_exact_curve.csv`, `data/mwh_summary.json`, `data/mwh_jackknife_blocks.npz`: Aliasing-free Barker-subdivided 12-point Gauss–Legendre Melnikov quadrature (`dt_max = 2.8 rad`, `r_target = max(60, 12Q)`) on adaptive $\sinh$-clustered phase grids, $\sqrt{|1 - Q|}$ importance sampling across $Q = 1$, deterministic stretched-grid Wiener–Hopf linear solver ($M = 256$, zero random-walk noise/truncation bias, Spitzer exact checksum `med_rel_err = 7.06e-4`), $100{,}000$ orbits, 50-block correlated jackknife.
- `r3bp_survey.py` $\to$ `data/r3bp_survey_raw.csv` (131 raw points across $q \in \{1, 1/2, 1/4, 1/8, 1/16, 1/64\}$) and `r3bp_smallq_boost.py` $\to$ `data/r3bp_smallq_boost_raw.csv` (39 raw points across $q \in \{1/64\text{ boost}, 1/256, 1/1024\}$, independent seeds): Unsoftened adaptive DOPRI5 (`rtol = 1e-10, atol = 1e-12`), exact Keplerian apocenter jumping outside $r_{\rm jump}(q) = \max(5.0, 22(4\mu)^{1/3})$ ($\mu/r_{\rm jump}^3 \le 2.35\times 10^{-5}$ uniformly across $q$), two-stage exact-state continuation ($250\mathrm{k}$ Stage 1 + $2\text{--}12\times 10^6$ Stage 2), exact antithetic pairing $(\omega, \Omega) \leftrightarrow (-\omega, -\Omega)$, full decomposition (`H1, H_dir, H_cap, H_1pass, H_cap_hard, H_deep_ej`), median $|\Delta J_C| \sim 4.8\times 10^{-10}\text{--}4.5\times 10^{-8}$.
- `extract_turnover.py` $\to$ `data/r3bp_all_raw_H1.csv`, `data/summary_8q.json`: Pure stdlib + `numpy` + `scipy` pipeline merging overlapping raw runs via orbit-count weighting (unbiased theoretical inverse-variance weighting under $\mathrm{Var} \propto 1/N$, immune to heavy-tail $1/s^2$ variance-correlation bias) and extracting every plateau, turnover, uncertainty, fit, and decomposition directly from the raw CSVs.
- `r3bp_convergence.py` $\to$ `data/r3bp_convergence.csv`: Matched-seed 5-parameter audit ($r_{p,\max} \in \{5, 8\}$, $r_{\rm sph} \in \{50, 80\}$, $r_{\rm jump}$, $\mathrm{rtol} \in \{10^{-10}, 10^{-12}\}$, $N_{\max}$) across 20 cases ($40{,}000$ orbits/case). At $q = 1$, all variations shift $H_1$ by $< 0.27\%$ (well below the $0.8\text{--}1.3\%$ statistical uncertainty). At $q = 1/64$, varying $r_{p,\max}$ or extending $N_{\max}$ from $6.25\times 10^6$ to $15.25\times 10^6$ shifts $H_0$ by $\le 0.02\%$ ($+0.005$ and $+0.003$), while varying $r_{\rm sph}, r_{\rm jump}, \mathrm{rtol}$ re-randomizes individual chaotic deep-capture orbits (shifting `H_cap_hard` within $1\text{--}1.6\sigma$ realization scatter at $40{,}000$ orbits while leaving the non-hard component $H_1 - H_{\rm cap,hard}$ invariant within $\le 0.45\%$, `20.09–20.26`). At $q = 1/256$ on the exact same $40{,}000$ orbits, varying $N_{\max}$ directly exposes the historical truncation artifact: $1\mathrm{M}$ steps gives $23.913$ (`ab_deep = 3.32e-3`) $\to$ $4\mathrm{M}$ gives $25.834$ (`ab_deep = 6.00e-4`) $\to$ $12\mathrm{M}$ gives $28.266$ (`ab_deep = 2.00e-4`) $\to$ $25\mathrm{M}$ gives $28.286$ (`ab_deep = 2.50e-5`, $+0.07\%$ shift), proving convergence by $\sim 10^7$ steps and explaining why Quinlan (1996) and issue #12950 saw a spurious drop in $H_0$ at $q = 1/256$.

## Verification

The self-contained verification script `/workspace/submission/PC-006060/verify.py` uses **only** Python standard library, `numpy`, and `scipy` (no `numba`, no network calls), locates `./data/` relative to itself, and independently verifies every headline claim, table entry, and numerical integration in four parts (`env -u PYTHONPATH python3 -B -W error /workspace/submission/PC-006060/verify.py` from `/tmp`, exit code 0, zero warnings, runtime `129.23s`):

1. **Part 1 (Exact Analytical Theorems & Corrected Derivations):** Verifies $G(h) = \mathbb{E}[H_+]\mathbb{P}(H_+ > h)$ (to $2.22\times 10^{-16}$ on Exponential), $\mathcal{R}_{\rm WH} = 2.00000$, and Spitzer–Baxter $G'(0^+)$ on Exponential, Gaussian, and Uniform; verifies the exact Arcsine $J_0$ caustic $1/(4\pi^2) = 0.025330$, Laplace constant $c_{\rm arc} = 0.58235$, leading $C_{5/3}^{\rm MWH} = 0.116677$ (and pure $m=1$ single-harmonic $C_{5/3}^{\rm pure} = 0.315311$) dominating sub-leading $C_{2/3}^{\rm arc} = 6.0409$, adiabatic $m=1, 2$ exponents, $m=2$ extremum asymmetry $|u_+ + u_-|/A_1$ decay, and $\omega$-modulation; verifies Legendre $4/(3 v_0^3)$, $\ln b_{\max}$ cancellation, $16\pi/3$ tail, Chandrasekhar $12.387952\,q$ drag, capture ceilings, and the Request 2(b) check (`Tail(w_match) = H_0`, actual curve $-28.3\%$ below tail).
2. **Part 2 (Complete Reproduction Directly from Raw Data Files):** Imports `extract_turnover.py` and recomputes the entire 8-mass-ratio table, MWH jackknife turnover, Hill $x^{1/3}$ vs. $\sqrt{x}$ fits, $>11\sigma$ non-constancy tests, small-$q$ weighted mean $0.8713 \pm 0.0057$, 3-parameter empirical interpolation ($\chi^2 = 1.32/5, p = 0.933$), MWH-vs-R3BP decomposition, $q = 1$ dip ($13.6\sigma$ below Gould), and `data/r3bp_convergence.csv` audit directly from the raw CSVs (zero hardcoded benchmark arrays).
3. **Part 3 (Live Pure-NumPy Spot-Check of Aliasing-Free MWH Solver):** Cross-checks the Barker-subdivided Melnikov quadrature against `scipy.integrate.quad` ($1.4\times 10^{-5}\text{--}4.5\times 10^{-9}$) and runs $3{,}200$ live deterministic stretched-grid Wiener–Hopf orbits (Spitzer checksum `med_rel_err = 1.19e-3`), agreeing with `data/mwh_exact_curve.csv` within $|z| \le 0.94$.
4. **Part 4 (Live Pure-NumPy Vectorized DOPRI5 R3BP Spot-Checks):** Integrates 7 independent Newtonian R3BP points across $q \in \{1, 1/4, 1/16, 1/64\}$ (plateau, crossover, $q = 1$ dip, and $q = 1/64$ deep-capture split), agreeing with `data/r3bp_all_raw_H1.csv` within $|z| \le 1.02$ with $\mathrm{med}|\Delta J_C| \le 1.4\times 10^{-7}$.

Exact output of `env -u PYTHONPATH python3 -B -W error /workspace/submission/PC-006060/verify.py`:

```text
====================================================================================
PART 1: EXACT ANALYTICAL THEOREMS & CORRECTED DERIVATIONS
====================================================================================

[1a] All-h Renewal Identity G(h)=E[H_+]P(H_+>h), Wiener-Hopf R_WH=2 & Spitzer-Baxter G'(0+):
  Exponential | R_WH=2.00000 (exact 2) | G(0)=1.00000 (exact 1.00000) | int(G/G0)=1.00009 (rel=9.22e-05) | -G'(0+)=0.99964 (exact 1.00000) | max|G(h)-e^-h|=2.22e-16
  Gaussian    | R_WH=2.00000 (exact 2) | G(0)=0.70712 (exact 0.70711) | int(G/G0)=0.70714 (rel=4.79e-05) | -G'(0+)=0.73697 (exact 0.73694)
  Uniform     | R_WH=2.00000 (exact 2) | G(0)=0.40825 (exact 0.40825) | int(G/G0)=0.40826 (rel=2.15e-05) | -G'(0+)=0.65376 (exact 0.65405)

[1b] Corrected Small-v Asymptotics (Request 2a: 5/3 term is LEADING in frozen-orbit q->0):
  Arcsine J_0 caustic coeff: num=0.025415, exact 1/(4*pi^2)=0.025330
  Arcsine Laplace constant:  C_L=1.14329, c_arc=0.58235
  Full frozen-orbit MWH:     LEADING C_{5/3}^MWH = (1-2^(-2/3))*3^(5/3)/(5*pi*2^(1/3)) = 0.116677 (v^2 [ln(1/v)]^(5/3))
                             Pure m=1 single-harmonic C_{5/3}^pure = 0.315311 (m=2 asymmetry factor 1-2^(-2/3) = 0.370039)
                             SUB-LEADING C_{2/3}^arc = 2*pi*c_arc*(2/beta_1)^(2/3) = 6.0409 (v^2 [ln(1/v)]^(2/3))
                             Dominance check: [ln(1/v)]^(5/3) / [ln(1/v)]^(2/3) = ln(1/v) -> +inf as v -> 0+
                             Numeric crossover C_{5/3}*ln(1/v) = C_{2/3}^arc at v_tilde*^MWH = 3.27e-23 (pure m=1: 4.78e-09)
  Adiabatic Melnikov m=1 (Q=2.5..4.5): ['3.512e-02', '1.535e-02', '5.648e-03', '1.805e-03', '5.110e-04'] -> fitted beta_1=0.9805 (exact 0.9428, alpha=+2.13)
  Adiabatic Melnikov m=2 (Q=2.5..4.0): ['1.294e-02', '1.615e-03', '1.605e-04', '1.298e-05'] -> fitted beta_2=1.8301 (exact 1.8856, alpha=+1.07)
  m=2 extremum asymmetry |u_+ + u_-|/A_1 (Q=3.0..4.0): ['1.546e-01', '5.069e-02', '1.400e-02'] -> eff beta=0.8565 (exact beta_1=0.9428)
  omega-modulation at Q=3.0, cos_i=0 (finite-q precession smearing): max|u(0)|=1.3981e-02 vs max|u(pi/2)|=1.2380e-02 (11.4% spread)

[1c] Legendre Identity, 16*pi/3 Tail, w_match Clarification (Request 2b) & Chandrasekhar Drag:
  v0=1.4142 | Legendre int=0.471404520791 (exact 4/(3v0^3)=0.471404520791, err=9.4e-16) | ln(b_max) cancel=+1.7e-16
  v0=2.0000 | Legendre int=0.166666666667 (exact 4/(3v0^3)=0.166666666667, err=0.0e+00) | ln(b_max) cancel=+2.4e-17
  v0=5.0000 | Legendre int=0.010666666667 (exact 4/(3v0^3)=0.010666666667, err=1.7e-18) | ln(b_max) cancel=-1.5e-18
  2D Melnikov tail coeff of 1/vt^2 = 16.7551608191 (exact 16*pi/3 = 16.7551608191, err=2.0e-12)
  1-pass hard drag (v->0):   exact=12.387952*q, direct quad=12.387952*q (err=3.6e-15)
  1-pass hard drag (v->inf): v^2*H_1p/q=16.755137 (exact 16*pi/3=16.755161, half of Gould 32*pi/3)
  Kinematic 1-pass capture ceiling: q->0: 3.10755 V_bin | q=1: 2.23607 V_bin
  [Request 2b check] w_match^MWH = sqrt(16*pi/(3*H_MWH(0))) = 0.8702:
    Tail(w_match) = 22.124 (= H_0, NOT H_0/sqrt(2)=15.644); actual H_MWH(w_match) = 15.868 (0.7172*H_0, -28.3% below tail)
    At vt=0.85: Tail(0.85) = 23.191 vs actual H_MWH(0.85) = 16.086 (-30.6% below tail)
Part 1 PASSED in 0.83s.

====================================================================================
PART 2: FULL REPRODUCTION FROM RAW H1(v) DATA FILES (ZERO HARDCODED BENCHMARKS)
====================================================================================
======================================================================================================
TURNOVER EXTRACTION FROM RAW H1(v) DATA
======================================================================================================
     q | x=m2/M |            H0 |      v_rt2/v2 |   sprd |    v_rt2/Vbin |    v_rt2/v_mu | w_Q/v2 |    chi2_Q |  ab_max
------------------------------------------------------------------------------------------------------
     1 | 0.5000 | 18.185+/-0.054 | 0.8080+/-0.0058 | 0.0007 | 0.5714+/-0.0041 | 1.1427+/-0.0081 | 0.8287 | 676.3/21 | 4.8e-04
   1/2 | 0.3333 | 19.076+/-0.059 | 0.8894+/-0.0061 | 0.0014 | 0.5135+/-0.0035 | 1.0893+/-0.0075 | 0.9169 | 582.9/19 | 9.1e-04
   1/4 | 0.2000 | 20.406+/-0.069 | 0.8978+/-0.0068 | 0.0002 | 0.4015+/-0.0030 | 1.0038+/-0.0076 | 0.9437 | 538.3/19 | 7.8e-04
   1/8 | 0.1111 | 21.334+/-0.081 | 0.8865+/-0.0075 | 0.0004 | 0.2955+/-0.0025 | 0.9403+/-0.0080 | 0.9428 | 587.6/19 | 4.1e-04
  1/16 | 0.0588 | 22.230+/-0.101 | 0.8713+/-0.0083 | 0.0021 | 0.2113+/-0.0020 | 0.8981+/-0.0086 | 0.9318 | 402.5/19 | 4.6e-04
  1/64 | 0.0154 | 23.583+/-0.103 | 0.8706+/-0.0086 | 0.0043 | 0.1080+/-0.0011 | 0.8774+/-0.0087 | 0.9262 | 405.4/19 | 5.0e-04
 1/256 | 0.0039 | 24.846+/-0.271 | 0.8739+/-0.0201 | 0.0108 | 0.0545+/-0.0013 | 0.8756+/-0.0201 | 0.9387 |  89.4/15 | 8.4e-04
1/1024 | 0.0010 | 24.981+/-0.489 | 0.8788+/-0.0603 | 0.0110 | 0.0274+/-0.0019 | 0.8792+/-0.0604 | 0.9680 |  38.0/ 9 | 1.7e-03
------------------------------------------------------------------------------------------------------
MWH    | 0.0000 | 22.124+/-0.125 | 0.8912+/-0.0021 (jackknife)

H0(x) [Hill x^(1/3)]: (26.177+/-0.104) - (10.095+/-0.164)*x^(1/3) | chi2=8.59/6 (p=0.198)
H0(x) [free x^p]:     (25.995+/-0.391) - (9.971+/-0.301)*x^(0.346+/-0.028) | chi2=8.37/5 (p=0.137)
H0(x) [old sqrt(x)]:  (24.549+/-0.079) - (9.208+/-0.150)*sqrt(x) | chi2=33.96/6 (p=6.84e-06)
Constant v_rt2/v2 (0.8668+/-0.0028): chi2=146.16/7 (p=2.60e-28)
Quinlan 0.85: chi2=181.93/8 (p=4.04e-35)
Rise q=1 -> q=1/4:         +0.0898 +/- 0.0089 (+10.07 sigma)
Relaxation q=1/4 -> q<=1/16: -0.0266 +/- 0.0089 (-3.00 sigma)
Small-q (q<=1/16) weighted mean: 0.8713 +/- 0.0057 (chi2=0.04/3, p=0.998)
Empirical 3-param fit v0 + c2*x^2 - c3*x^3: (0.8731+/-0.0049) + (1.0344+/-0.1988)*x^2 - (2.5937+/-0.3851)*x^3 | chi2=1.32/5 (p=0.933)
Legacy 1-param MWH-anchored (sqrt H0): c_ov=0.7306+/-0.0220 | v(0)=0.8460 | chi2=8.63/7 (p=0.280)
Legacy 1-param MWH-anchored (cbrt H0): c_ov=0.7240+/-0.0220 | v(0)=0.8193 | chi2=12.72/7 (p=0.079)

Raw dataset inventory: 131 survey rows + 39 small-q boost rows -> 159 merged (q, v_tilde) points, 21,830,000 R3BP orbits + 100,000 MWH orbits.
Monotonicity check: H_0(q) rises strictly across all 8 mass ratios: 18.18 < 19.08 < 20.41 < 21.33 < 22.23 < 23.58 < 24.85 < 24.98

MWH overshoot peak: vt=1.75, H_MWH*vt^2 = 20.977 +/- 0.204 (+25.19% above 16*pi/3=16.755); at vt=6.0: 17.69 +/- 0.60
MWH small-v check at vt=0.02: dH=0.008587, leading C_{5/3}^MWH piece = 5.3% (pure m=1: 14.3%) of dH

MWH-vs-R3BP Gap Closure Audit (Request 3):
  v_rt2(H_MWH) = 0.8912 +/- 0.0021 | v_rt2(H_G1) = 0.8132
  Plateau q=  1/64: H_0=23.583 (gap vs MWH +1.460) | H_dir=10.141 vs MWH 10.086 (+0.55%) | H_cap_hard=3.468 | H_deep_ej=3.839
  Plateau q= 1/256: H_0=24.846 (gap vs MWH +2.722) | H_dir=10.050 vs MWH 10.086 (-0.36%) | H_cap_hard=5.374 | H_deep_ej=3.267
  Plateau q=1/1024: H_0=24.981 (gap vs MWH +2.858) | H_dir=10.048 vs MWH 10.086 (-0.38%) | H_cap_hard=5.754 | H_deep_ej=2.205
  Deep-capture model H_MWH + 0.270*H_G1 (q=1/256 (24.85)) -> predicted v_rt2 = 0.8821 (shift -0.0091)
  Deep-capture model H_MWH + 0.402*H_G1 (q->0 Hill (26.18)) -> predicted v_rt2 = 0.8784 (shift -0.0128)

Single-pass drag H_1pass(v->0) vs exact Chandrasekhar 12.3880*q:
  q=  1/16: H_1pass = +0.7915 +/- 0.0823 | exact 12.388*q = 0.7742
  q=  1/64: H_1pass = +0.1235 +/- 0.0528 | exact 12.388*q = 0.1936
  q= 1/256: H_1pass = +0.0694 +/- 0.0626 | exact 12.388*q = 0.0484
  q=1/1024: H_1pass = -0.1355 +/- 0.0581 | exact 12.388*q = 0.0121

q = 1 High-v Dip Audit (Gould 1991 asymptote: 8*pi/3 = 8.3776):
  v/Vbin=0.884 | H1= 8.0446+/-0.1353 | H1*(v/Vbin)^2= 6.285+/-0.106 | H_dir= 8.249
  v/Vbin=1.061 | H1= 5.1499+/-0.1390 | H1*(v/Vbin)^2= 5.794+/-0.156 | H_dir= 5.793
  v/Vbin=1.237 | H1= 3.8930+/-0.1584 | H1*(v/Vbin)^2= 5.961+/-0.243 | H_dir= 4.350
  v/Vbin=1.414 | H1= 2.6327+/-0.0578 | H1*(v/Vbin)^2= 5.265+/-0.116 | H_dir= 3.033
  v/Vbin=1.500 | H1= 2.2892+/-0.0600 | H1*(v/Vbin)^2= 5.151+/-0.135 | H_dir= 2.593
  v/Vbin=1.768 | H1= 1.4527+/-0.0663 | H1*(v/Vbin)^2= 4.540+/-0.207 | H_dir= 1.537
  v/Vbin=2.000 | H1= 1.1136+/-0.0720 | H1*(v/Vbin)^2= 4.454+/-0.288 | H_dir= 1.070
  v/Vbin=2.121 | H1= 0.9915+/-0.0762 | H1*(v/Vbin)^2= 4.462+/-0.343 | H_dir= 0.936
  v/Vbin=2.500 | H1= 0.7706+/-0.0851 | H1*(v/Vbin)^2= 4.816+/-0.532 | H_dir= 0.769
  v/Vbin=3.000 | H1= 0.5877+/-0.0986 | H1*(v/Vbin)^2= 5.289+/-0.888 | H_dir= 0.562
  v/Vbin=4.000 | H1= 0.3807+/-0.1214 | H1*(v/Vbin)^2= 6.090+/-1.942 | H_dir= 0.451
  Dip significance at v=2.0 V_bin: 4.454+/-0.288 is 13.6 sigma below Gould 8*pi/3 = 8.378!

5-Parameter Convergence Audit (from data/r3bp_convergence.csv):
  q1_plateau_baseline    | H1= 18.184+/-0.145 | Hhard= 0.00 | ab=1.75e-04 (deep=5.00e-05) | dJc=5.9e-10
  q1_plateau_rpmax8      | H1= 18.184+/-0.145 | Hhard= 0.00 | ab=1.50e-04 (deep=5.00e-05) | dJc=5.9e-10
  q1_plateau_rsph80      | H1= 18.138+/-0.145 | Hhard= 0.00 | ab=1.75e-04 (deep=5.00e-05) | dJc=1.0e-09
  q1_plateau_rjump33     | H1= 18.212+/-0.145 | Hhard= 0.00 | ab=2.50e-04 (deep=7.50e-05) | dJc=6.8e-10
  q1_plateau_rtol1e-12   | H1= 18.194+/-0.145 | Hhard= 0.00 | ab=5.50e-04 (deep=2.25e-04) | dJc=2.5e-12
  q1_plateau_ms5M        | H1= 18.184+/-0.145 | Hhard= 0.00 | ab=5.00e-05 (deep=2.50e-05) | dJc=5.9e-10
  q1_cross_baseline      | H1= 12.548+/-0.164 | Hhard= 0.00 | ab=0.00e+00 (deep=0.00e+00) | dJc=5.6e-10
  q1_cross_rpmax8        | H1= 12.549+/-0.164 | Hhard= 0.00 | ab=0.00e+00 (deep=0.00e+00) | dJc=5.5e-10
  q1_cross_rsph80        | H1= 12.555+/-0.164 | Hhard= 0.00 | ab=0.00e+00 (deep=0.00e+00) | dJc=1.6e-09
  q1_cross_rtol1e-12     | H1= 12.515+/-0.164 | Hhard= 0.00 | ab=0.00e+00 (deep=0.00e+00) | dJc=2.7e-12
  q64_plateau_baseline   | H1= 23.434+/-0.421 | Hhard= 3.26 | ab=5.25e-04 (deep=3.25e-04) | dJc=2.9e-09
  q64_plateau_rpmax8     | H1= 23.439+/-0.422 | Hhard= 3.26 | ab=5.25e-04 (deep=3.25e-04) | dJc=2.6e-09
  q64_plateau_rsph80     | H1= 23.696+/-0.413 | Hhard= 3.44 | ab=2.25e-04 (deep=7.50e-05) | dJc=7.8e-09
  q64_plateau_rjump16    | H1= 22.577+/-0.345 | Hhard= 2.46 | ab=4.75e-04 (deep=1.75e-04) | dJc=2.8e-09
  q64_plateau_rtol1e-12  | H1= 22.968+/-0.373 | Hhard= 2.88 | ab=8.00e-04 (deep=4.50e-04) | dJc=6.5e-12
  q64_plateau_ms15M      | H1= 23.437+/-0.421 | Hhard= 3.26 | ab=1.75e-04 (deep=1.25e-04) | dJc=2.9e-09
  q256_plateau_ms1M      | H1= 23.913+/-0.585 | Hhard= 4.41 | ab=5.77e-03 (deep=3.32e-03) | dJc=5.8e-09
  q256_plateau_ms4M      | H1= 25.834+/-1.080 | Hhard= 6.21 | ab=9.75e-04 (deep=6.00e-04) | dJc=5.9e-09
  q256_plateau_ms12M     | H1= 28.266+/-2.592 | Hhard= 8.64 | ab=3.50e-04 (deep=2.00e-04) | dJc=5.9e-09
  q256_plateau_ms25M     | H1= 28.286+/-2.592 | Hhard= 8.66 | ab=1.25e-04 (deep=2.50e-05) | dJc=5.9e-09
Part 2 PASSED in 0.07s.

====================================================================================
PART 3: LIVE PURE-NUMPY SPOT-CHECK OF ALIASING-FREE MWH QUADRATURE & SOLVER
====================================================================================
  Exact Melnikov antisymmetry max|u(w,O)+u(-w,-O)| = 9.44e-16
  Aliasing-free Barker vs scipy.quad (Q=2.0): Barker=-4.4085237e-02, quad=-4.4085842e-02, rel_err=1.37e-05
  Aliasing-free Barker vs scipy.quad (Q=3.0): Barker=-1.5894253e-02, quad=-1.5894255e-02, rel_err=1.36e-07
  Aliasing-free Barker vs scipy.quad (Q=4.0): Barker=-1.7539816e-03, quad=-1.7539816e-03, rel_err=4.45e-09
  Live deterministic-WH Spitzer checksum u+(0)*u-(0)=sig^2/2: med_rel_err = 1.19e-03
    vt=0.00 | live H_MWH= 21.916+/-0.536 | saved= 22.124+/-0.125 (z=-0.38s) | live H_dir= 9.927 (saved 10.086)
    vt=0.50 | live H_MWH= 19.342+/-0.510 | saved= 19.504+/-0.118 (z=-0.31s) | live H_dir= 9.612 (saved  9.762)
    vt=0.89 | live H_MWH= 15.543+/-0.458 | saved= 15.656+/-0.106 (z=-0.24s) | live H_dir= 8.923 (saved  9.066)
    vt=1.75 | live H_MWH=  6.828+/-0.288 | saved=  6.849+/-0.066 (z=-0.07s) | live H_dir= 5.587 (saved  5.645)
    vt=4.00 | live H_MWH=  1.236+/-0.120 | saved=  1.120+/-0.027 (z=+0.94s) | live H_dir= 1.126 (saved  1.037)
  Live H_Spitzer(0) = 22.062 +/- 0.634 | Live H_dir(0) = 9.927 +/- 0.136
Part 3 PASSED in 3.60s.

====================================================================================
PART 4: LIVE PURE-NUMPY VECTORIZED DOPRI5 R3BP SPOT-CHECKS VS SAVED RAW CSV
====================================================================================
  q=1 plateau        | live H= 18.083+/-0.442 | saved= 18.172+/-0.077 (z=-0.20s) | Hdir=11.04 H1p=+1.19 Hhard=0.00 | dJc=2.6e-08 ab=3.0e-03
  q=1 crossover      | live H= 12.960+/-0.484 | saved= 12.603+/-0.097 (z=+0.72s) | Hdir=10.88 H1p=+1.48 Hhard=0.00 | dJc=2.5e-08 ab=0.0e+00
  q=1 dip v=2 V_bin  | live H=  1.093+/-0.241 | saved=  1.114+/-0.072 (z=-0.08s) | Hdir= 1.14 H1p=+0.69 Hhard=0.00 | dJc=1.3e-08 ab=0.0e+00
    -> Live q=1 dip check: H*(v/V_bin)^2 = 4.370 +/- 0.964 (Gould 8*pi/3 = 8.378)
  q=1/4 plateau      | live H= 20.833+/-0.581 | saved= 20.381+/-0.098 (z=+0.77s) | Hdir=10.79 H1p=+0.80 Hhard=0.00 | dJc=5.0e-08 ab=3.1e-03
  q=1/4 crossover    | live H= 14.390+/-0.531 | saved= 14.300+/-0.107 (z=+0.17s) | Hdir=10.18 H1p=+2.21 Hhard=0.00 | dJc=4.4e-08 ab=0.0e+00
  q=1/16 plateau     | live H= 23.228+/-1.106 | saved= 22.090+/-0.141 (z=+1.02s) | Hdir=11.23 H1p=+1.73 Hhard=1.96 | dJc=1.4e-07 ab=3.3e-03
  q=1/64 crossover   | live H= 17.605+/-1.196 | saved= 16.622+/-0.133 (z=+0.82s) | Hdir= 8.93 H1p=+0.29 Hhard=3.51 | dJc=3.1e-08 ab=8.3e-04
Part 4 PASSED in 124.74s.

====================================================================================
ALL VERIFICATION CHECKS PASSED (exit 0) in 129.23s.
====================================================================================
```

## Sources

All 11 sources below were downloaded, opened, and audited directly:

1. G. D. Quinlan, *The dynamical evolution of massive black hole binaries — I. Hardening in a fixed stellar background*, New Astron. 1, 35–56 (1996). `arXiv:astro-ph/9601092`, DOI `10.1016/S1384-1076(96)00003-6`, <https://arxiv.org/abs/astro-ph/9601092>.
2. B. Bhalla, B. V. Lehmann, K. Sinha, and T. Xu, *Fast and Fewrious: Stochastic binary perturbations from fast compact objects*, Phys. Rev. D 113, 043040 (2026). `arXiv:2507.16894`, DOI `10.1103/k56g-tf9j`, <https://arxiv.org/abs/2507.16894>.
3. A. Caputo, G. M. Tomaselli, and C. Hamilton, *Evolution of Binaries Under Stochastic Perturbations* (2026). `arXiv:2607.12011`, <https://arxiv.org/abs/2607.12011>.
4. A. Gould, *Binaries in a medium of fast low-mass objects*, ApJ 379, 280–284 (1991). DOI `10.1086/170502`, <https://articles.adsabs.harvard.edu/pdf/1991ApJ...379..280G>.
5. S. Mikkola and M. J. Valtonen, *Evolution of binaries in the field of light particles and the problem of two black holes*, MNRAS 259, 115–120 (1992). <https://articles.adsabs.harvard.edu/pdf/1992MNRAS.259..115M>.
6. J. G. Hills, *The effect of low-velocity, low-mass intruders (collisionless gas) on the dynamical evolution of a binary system*, AJ 88, 1269–1283 (1983a). <https://articles.adsabs.harvard.edu/pdf/1983AJ.....88.1269H>.
7. J. G. Hills, *Encounters between single and binary stars: the effect of intruder mass on the maximum impact velocity for which the mean change in binding energy is positive*, AJ 99, 979–982 (1990). <https://articles.adsabs.harvard.edu/pdf/1990AJ.....99..979H>.
8. E. Everhart, *Change in total energy of comets passing through the solar system*, AJ 73, 1039–1052 (1968). <https://articles.adsabs.harvard.edu/pdf/1968AJ.....73.1039E>.
9. S. Pineault and J.-R. Duquet, *Binary capture of small bodies by three-body interactions and impact on to compact objects*, MNRAS 261, 246–262 (1993). <https://articles.adsabs.harvard.edu/pdf/1993MNRAS.261..246P>.
10. A. Sesana, F. Haardt, and P. Madau, *Interaction of massive black hole binaries with their stellar environment — I. Ejection of hypervelocity stars*, ApJ 651, 392–400 (2006). `arXiv:astro-ph/0604299`, DOI `10.1086/507596`, <https://arxiv.org/abs/astro-ph/0604299>.
11. G. M. Tomaselli and T. F. M. Spieksma, *Self-acceleration of Hardening Binaries* (2026). `arXiv:2605.00976`, <https://arxiv.org/abs/2605.00976>.

## Comparison with known results

- **Earlier Physics Commons submissions:** A GitHub API search of `OpenRSI-Foundation/physics-commons` for `"[PC-6060]"` returned **1 earlier submission**—issue `#12950` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/12950>), which this submission directly revises (see `CHANGES.md` for a full point-by-point response to all three reviewer requests).
- **Quinlan (1996, `astro-ph/9601092`, Table 1):**
  - Published empirical fit $H_1(v) = H_0/[1+(v/w)^4]^{1/2}$ with $w \approx 0.85\sqrt{Gm_2/a}$ across 5 mass ratios ($m_1/m_2 \in \{1, 4, 16, 64, 256\}$): $(H_0, w/\sqrt{Gm_2/a}) = (17.97, 0.8026)$, $(20.54, 0.9532)$, $(21.87, 0.9186)$, $(22.78, 0.8409)$, $(22.57, 0.9186)$, with no error bars on $w$, shoulder points down-weighted, and a $10^6$-step abandonment cap.
  - **What is new here:** (1) We establish from first principles the exact Liouville sum rule, all-$h$ renewal identity, Wiener–Hopf overshoot theorem ($\mathcal{R}_{\rm WH} = 2$), intermediate $\frac{16\pi}{3}\frac{Gm_2}{av^2}$ tail (explaining the parametric $\sqrt{Gm_2/a}$ scaling via $w_{\rm match} = \sqrt{16\pi/(3H_0)}\sqrt{Gm_2/a}$), and non-analytic small-$v$ shoulder (showing why Quinlan's $v^4$ fit fails with $\chi^2_Q/\mathrm{dof} = 4.2\text{--}32.2$ and biases $w_Q$ high by $3\text{--}10\%$ relative to $v_{1/\sqrt{2}}$); (2) with deep two-stage continuation up to $8\text{--}12\times 10^6$ steps we resolve the $10^6$-step truncation artifact that caused Quinlan's $H_0$ to drop from $22.78$ ($q=1/64$) to $22.57$ ($q=1/256$), establishing strict monotonicity up to $24.85 \pm 0.27$ ($1/256$) and $24.98 \pm 0.49$ ($1/1024$) and Hill $x^{1/3}$ scaling ($\chi^2 = 8.59/6$); (3) across 8 mass ratios ($q \in [1/1024, 1]$) with full error bars and raw data, we rule out Quinlan's constant $0.85$ at $>12\sigma$ and measure the non-monotonic rise from $0.8080 \pm 0.0058$ ($q=1$) to $0.8978 \pm 0.0068$ ($q=1/4$) followed by relaxation to the flat small-$q$ plateau $0.8713 \pm 0.0057$ ($q \le 1/16$); (4) we resolve Quinlan's unexplained $H_0(w/V_{\rm bin})^2 = 5.79$ vs. Gould's $8.38$ discrepancy at $q = 1$ via the $13.6\sigma$ dip to $H_1(v)(v/V_{\rm bin})^2 = 4.454 \pm 0.288$ at $v = 2\,V_{\rm bin}$.
- **Gould (1991, ApJ 379, 280):** Derived the $v \gg V_{\rm bin}$ impulsive Rutherford asymptote $H_1^{\rm Gould}(v) = \frac{32\pi}{3}\frac{G\mu}{a v^2}$ and noted qualitative $m_1$-focusing and captured orbits at $q \ll 1$. We connect Gould's asymptote to the slow plateau through the intermediate $\frac{16\pi}{3}\frac{Gm_2}{av^2}$ regime (exactly half of Gould's value), the exact single-pass drag $H_{1,\text{star } 2}^{\rm 1pass}(v)$, and the $v \sim 2\,V_{\rm bin}$ capture-shutdown dip.
- **Mikkola & Valtonen (1992, MNRAS 259, 115):** Obtained $q = 1$ slow-limit $H_1 = 18.16 \pm 0.47$ ($e_b = 0.1, v_\infty/W = 0.01$) and $18.38 \pm 0.35$ ($v_\infty/W = 0.1$), consistent with our $H_0(1) = 18.185 \pm 0.054$; their empirical fit $R_a = -6.5/[1 + 2.44(v_\infty/W)^2]$ placed the $1/\sqrt{2}$ point at $0.412\,V_{\rm bin}$, far below the true circular $q = 1$ value $0.5714 \pm 0.0041\,V_{\rm bin}$.
- **Sesana, Haardt & Madau (2006, `astro-ph/0604299`, Table 1):** Reported Maxwellian-averaged slow-limit $A = H(\sigma \to 0) = \sqrt{2/\pi}\,H_0$ from $14.55$ ($q=1 \leftrightarrow H_0 = 18.24$) to $19.16$ ($q=1/243 \leftrightarrow H_0 = 24.01$), consistent with our $H_0(1) = 18.185 \pm 0.054$ and showing the same rising $H_0(q)$ trend (slightly lower at $q = 1/243$ than our $24.85 \pm 0.27$ at $q = 1/256$ due to shorter integration horizons).
- **Everhart (1968, AJ 73, 1039) & Pineault & Duquet (1993, MNRAS 261, 246):** Established the circular-orbit single-pass antisymmetry and $|U|^{-3}$ heavy tail (Everhart) and the single-pass kinematic capture ceilings $\sqrt{4 + 4\sqrt{2}}\,V_{\rm bin}$ ($q \to 0$) and $\sqrt{5}\,V_{\rm bin}$ ($q = 1$) (Pineault & Duquet). We extend Everhart's single-pass kernel via the exact all-$h$ renewal / Wiener–Hopf formalism to derive $\mathcal{H}_{\rm MWH}(\tilde{v})$ and its $\frac{16\pi}{3}\tilde{v}^{-2}$ tail, and connect Pineault & Duquet's kinematic cutoff to the $q = 1$ dip at $v = 2\,V_{\rm bin}$.
- **Hills (1983a, AJ 88, 1269; 1990, AJ 99, 979) & Tomaselli & Spieksma (2026, `2605.00976`):** Hills (1983a) identified severe long-term capture at small $q$, while Hills (1990) conjectured softening for fast light intruders ($v > V_{\rm orb}$) from zero-impact-parameter ($b = 0$) encounters—ruled out globally after impact-parameter averaging by Gould (1991) and our exact Liouville sum rule. Tomaselli & Spieksma (2026) derived the $T_\star/T \sim q^{-3/2}$ period scaling and demonstrated $\mathcal{O}(10\%)$ truncation bias at insufficient step horizons. Our matched-seed $q = 1/256$ horizon audit ($1\mathrm{M} \to 4\mathrm{M} \to 12\mathrm{M} \to 25\mathrm{M}$ steps) confirms and quantifies this mechanism directly in $H_0(q)$ and $v_{1/\sqrt{2}}(q)$.
- **Bhalla, Lehmann, Sinha & Xu (2026, `2507.16894`) & Caputo, Tomaselli & Hamilton (2026, `2607.12011`):** Bhalla et al. highlighted that Quinlan's $0.85$ prefactor and mass-ratio scaling remained purely empirical; Caputo et al. solved the adiabatic tidal and impulsive Fokker–Planck regimes while leaving the intermediate resonant/capture crossover open. Our MWH analysis, deep-capture gap decomposition, and reproducible 8-mass-ratio R3BP dataset directly bridge that intermediate capture-dominated crossover regime.
