# PC-000055: Universal Stokes Flux–Polarization–Dilution Trade-Off Theorem and Conditional Constraints on Precessing-Flow Models of Type-C QPOs in Black-Hole X-Ray Binaries

## Result

We establish four analytical and nonlinear-numerical theorems governing the joint flux and linear-polarization modulation of any rigidly precessing axisymmetric inner accretion flow/corona superposed with an arbitrary stationary background, a fixed-PA co-modulated component, or a general phase-dependent polarized reflector. We then apply these bounds conditionally across six literature and exact Schwarzschild ray-traced angular laws to confront the 2024–2026 observational and theoretical tension among IXPE phase-resolved polarimetry of Swift J1727.8–1613 (Zhao et al. 2024), jet-inclination QPO rms scaling (Vincentelli et al. 2026), GRMC tilted-disc + spherical-corona + misaligned-outer-disc simulations (Chatterjee & Bhattacharya 2026), and non-precessing radiative-feedback models (Mastichiadis 2026).

### Theorem 1 (Universal Stokes Flux–Polarization–Dilution Trade-Off Bound)
Consider any axisymmetric emitter whose symmetry axis $\hat{\mathbf{n}}(\phi)$ precesses rigidly on a circular cone of half-opening angle $\beta \in (0,\pi/2)$ about a precession axis $\hat{\mathbf{J}}$ viewed at inclination $i \in (0,\pi/2)$ ($\mu_0 \equiv \cos i$), with mean flux fraction $f_p \in (0,1]$, local angular flux logarithmic slope $s_I \equiv \left.\frac{d\ln F_p}{d\mu}\right|_{\mu_0} \neq 0$, intrinsic linear polarization $p_p(\mu)$ (positive when parallel to $\hat{\mathbf{n}}$, negative when perpendicular) with slope $\kappa \equiv -\left.\frac{d\ln |p_p|}{d\mu}\right|_{\mu_0}$ (understood via the scaling family $p_p(\mu) = p_0\,g_p(\mu)$ with $g_p(\mu_0) = 1$, $g_p'(\mu_0) = -\kappa$ so $p_p'(\mu_0) = -\kappa p_0$ at $p_0 = 0$), and arbitrary $\mu$-dependent relativistic polarization-angle rotation $\alpha_{\text{rel}}(\mu)$ (exact by rotational symmetry in Schwarzschild spacetime; Kerr frame-dragging breaks mirror symmetry at $O(a/r^{3/2})$), superposed with **any** stationary (phase-independent) background $(I_s, Q_s, U_s)$ of arbitrary flux, polarization degree, and polarization angle.

Let $\overline{P} > 0$ be the time-averaged linear polarization degree, $a_I = \sqrt{2}\,\sigma_I$ the fundamental sinusoidal flux modulation semi-amplitude, $A_{\text{PD}}$ and $A_{\text{PA}}$ the fundamental semi-amplitudes of polarization degree and polarization angle, and $A_{\text{pol}} \equiv \sqrt{A_{\text{PD}}^2 + (2\overline{P}\,A_{\text{PA}})^2}$ the combined linear-polarization modulation semi-amplitude in normalized Stokes space. Define
$$x \equiv \frac{p_p(\mu_0)}{\overline{P}}, \qquad \alpha' \equiv \left.\frac{d\alpha_{\text{rel}}}{d\mu}\right|_{\mu_0}, \qquad \tilde{\chi} \equiv \overline{\chi} - \alpha_{\text{rel}}(\mu_0),$$
and the dimensionless transfer coefficients (independent of $f_p$ and $\beta$)
$$c \equiv 1 - \frac{\kappa}{s_I}, \qquad c_\alpha \equiv \frac{2\alpha'}{s_I}, \qquad d \equiv \frac{2}{s_I\sin^2 i}, \qquad A \equiv c^2 + c_\alpha^2 + d^2 > 0, \qquad B \equiv c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi}.$$
To leading order in $\beta$, **both $f_p$ and $\beta$ cancel identically** from $A_{\text{PD}}/(\overline{P}\,a_I)$, $A_{\text{PA}}/a_I$, and $A_{\text{pol}}/(\overline{P}\,a_I)$, yielding the exact identities:
$$A_{\text{PD}}^2 = (\overline{P}\,a_I)^2\Big[(B x - 1)^2 + (d\sin 2\tilde{\chi})^2 x^2\Big],$$
$$(2\overline{P}\,A_{\text{PA}})^2 = (\overline{P}\,a_I)^2\,x^2\Big[(c_\alpha\cos 2\tilde{\chi} - c\sin 2\tilde{\chi})^2 + (d\cos 2\tilde{\chi})^2\Big],$$
$$\frac{A_{\text{pol}}^2}{(\overline{P}\,a_I)^2} = \left(c x - \cos 2\tilde{\chi}\right)^2 + \left(c_\alpha x - \sin 2\tilde{\chi}\right)^2 + d^2 x^2 = A x^2 - 2 B x + 1.$$

From this quadratic form follow three exact consequences:
1. **Unconstrained dilution-invariant floor ($x \in \mathbb{R}$, $\tilde{\chi} \in [0,\pi)$):** Minimizing over all $(x, \tilde{\chi})$ yields
   $$A_{\text{pol}} \ge \mathcal{B}_{\text{GR}}(i, s_I, \kappa, \alpha')\,\overline{P}\,a_I, \qquad \mathcal{B}_{\text{GR}} \equiv \frac{|d|}{\sqrt{A}} = \frac{2}{\sqrt{\big[(s_I - \kappa)^2 + (2\alpha')^2\big]\sin^4 i + 4}},$$
   saturated at $2\tilde{\chi}_* = \operatorname{atan2}(c_\alpha, c)$ and $x_* = \sqrt{c^2 + c_\alpha^2}/A$ (and equivalently at the sign–PA gauge partner $(-x_*, \tilde{\chi}_* + \pi/2 \bmod \pi)$ when $(c, c_\alpha) \neq (0, 0)$, or at $x_* = 0$ for arbitrary $\tilde{\chi}$ when $c = c_\alpha = 0$).
2. **Exact $x \ge 0$ minimum and sharp condition for $A_{\text{pol}} \ge \overline{P}\,a_I$:** Minimizing over $x \ge 0$ at fixed $\tilde{\chi}$ gives
   $$\min_{x \ge 0} \frac{A_{\text{pol}}^2}{(\overline{P}\,a_I)^2} = 1 - \frac{[\max(0, B)]^2}{A} \ge \mathcal{B}_{\text{GR}}^2, \qquad \text{attained at } x_+ = \frac{\max(0, B)}{A}.$$
   Consequently, the sharper floor $A_{\text{pol}} \ge \overline{P}\,a_I$ holds for all $x \ge 0$ **if and only if $B \le 0$**, i.e.
   $$\left(1 - \frac{\kappa}{s_I}\right)\cos 2\tilde{\chi} + \frac{2\alpha'}{s_I}\sin 2\tilde{\chi} \le 0.$$
   In particular, for $p_p(\mu_0) \ge 0$, $\cos 2\tilde{\chi} \ge 0$, and $\kappa \ge s_I > 0$, the floor $A_{\text{pol}} \ge \overline{P}\,a_I$ holds whenever **additionally $\alpha' = 0$** (or $\tilde{\chi} = 0$, or more generally $\alpha'\sin 2\tilde{\chi} \le \frac{1}{2}(\kappa - s_I)\cos 2\tilde{\chi}$), and is then saturated only at $p_p(\mu_0) = 0$. When $\alpha' \neq 0$ and $\sin 2\tilde{\chi} \neq 0$ allow $B > 0$ (or when $s_I < 0, \kappa > 0$ makes $c > 1 > 0$), $A_{\text{pol}}$ can dip below $\overline{P}\,a_I$ down to $\sqrt{1 - B^2/A}\,\overline{P}\,a_I \ge \mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$. For example, at $s_I = \kappa = 1.5$, $\alpha' = 1$, $i = 48^\circ$, $2\tilde{\chi} = 45^\circ$, and $x = 0.124$, one has $B = 0.9428 > 0$ and $A_{\text{pol}}/(\overline{P}\,a_I) = 0.9398 < 1$ (above $\mathcal{B}_{\text{GR}} = 0.8754$), whereas setting $\alpha' = 0$ gives $B = 0$ and $A_{\text{pol}}/(\overline{P}\,a_I) = 1.0439 \ge 1$.
3. **Exact stationary-dilution amplification of $A_{\text{PA}}$ vs. $A_{\text{pol}}$:** No stationary background $(I_s, Q_s, U_s)$ can simultaneously preserve $(a_I, \overline{P})$ while reducing $A_{\text{pol}}$ below $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$. For an unpolarized ($p_s = 0$) or perpendicularly polarized ($p_{s,\parallel} \le 0$ along $\overline{\chi}$, e.g. a Chandrasekhar electron-scattering thermal outer disc with $\cos 2\tilde{\chi} > 0$) stationary background, flux-weighted Stokes addition forces $x \ge 1/f_p \ge 1$ (with equality $x = 1/f_p$ when $p_s = 0$ and $\tilde{\chi} = 0$). Because
   $$A_{\text{PA}}(x) = |x|\,A_{\text{PA}}(1)$$
   identically, unpolarized or perpendicular stationary dilution **amplifies $A_{\text{PA}}$ by at least $1/f_p$** (exactly $1/f_p$ when $p_s = 0$ and $A_{\text{PA}}(1) > 0$). By contrast, writing $g(x) \equiv A_{\text{pol}}(x)/(\overline{P}\,a_I)$, the exact identity
   $$g(x)^2 - x^2 g(1)^2 = (x - 1)\big[(2B - 1)x - 1\big]$$
   proves that whenever $x > 1$ and $B < \frac{1}{2}(1 + 1/x)$—in particular, **for all $B \le 0$ and all $x > 1$**—the ratio $A_{\text{pol}}(x)/A_{\text{pol}}(1)$ is **strictly less than $x = 1/f_p$** (because the $+1$ flux-dilution term in $A x^2 - 2Bx + 1$ does not grow with $x$; conversely, $A_{\text{pol}}(x)/A_{\text{pol}}(1) > x$ when $B > \frac{1}{2}(1 + 1/x)$, e.g. $s_I < 0, \kappa > 0$ at $\tilde{\chi} = 0$). For $B \le 0$ and $x \ge 1/f_p > 1$, $A_{\text{pol}}$ is strictly amplified (monotonic in $x$) and obeys the exact two-sided bound
   $$\max\!\left(1,\; x\sqrt{\frac{A}{A + 2|B| + 1}}\right) < \frac{A_{\text{pol}}(x)}{A_{\text{pol}}(1)} = \sqrt{\frac{A x^2 + 2|B| x + 1}{A + 2|B| + 1}} < x, \qquad A_{\text{pol}}(x) > \frac{\sqrt{A}}{f_p}\,\overline{P}\,a_I \ge \frac{2}{|s_I|\sin^2 i}\,\frac{\overline{P}\,a_I}{f_p}.$$
   For instance, at $s_I = 0.85$, $\kappa = 2.42$, $i = 48^\circ$, $\alpha' = \tilde{\chi} = 0$, $p_s = 0$, and $f_p = 0.25$ ($x = 4$), $A_{\text{pol}}(4)/A_{\text{pol}}(1) = 3.7068 < 4$ (strictly inside $[3.6249,\, 4]$), while $A_{\text{PA}}(4)/A_{\text{PA}}(1) = 4.0000 = 1/f_p$.

### Theorem 2 (Nonlinear All-Orders and Conditional Finite-$\beta$ Closure)
1. **Closed-form nonlinear floor at $p_p = 0$ (exact for any unpolarized flux waveform at fixed $a_I, \overline{P}$):** For any unpolarized precessing flow producing sinusoidal flux $I(\phi) = \overline{I}(1 + a_I\cos\phi)$ ($0 < a_I < 1$) superposed with any constant polarized background $\sqrt{Q_s^2 + U_s^2} = \overline{P}\,\overline{I}$—where $\overline{P} \equiv \sqrt{\overline{Q}^2 + \overline{U}^2}/\overline{I}$ is the flux-weighted time-averaged polarization degree measured by summing IXPE Stokes counts, distinct from $\mathbb{E}[P(\phi)] = \overline{P}/\sqrt{1 - a_I^2}$—the fundamental PD semi-amplitude and total PD RMS obey the exact all-orders identities
   $$A_{\text{PD},1} = \frac{2\overline{P}}{a_I}\left(\frac{1}{\sqrt{1 - a_I^2}} - 1\right) > \overline{P}\,a_I, \qquad \sigma_P = \overline{P}\sqrt{\frac{1 - \sqrt{1 - a_I^2}}{(1 - a_I^2)^{3/2}}} > \overline{P}\,\sigma_I.$$
   For any positive non-constant periodic flux waveform $I(\phi) = \overline{I}\,X(\phi)$ with arbitrary harmonics, $\sigma_P \ge (\overline{P}\,\sigma_I / X_{\max})\,\mathbb{E}[1/X] > \overline{P}\,\sigma_I / X_{\max}$. For Swift J1727.8–1613 ($a_I = 17.3948\%$, $\overline{P} = 4.28\%$), nonlinearity raises the $p_p = 0$ floor by $+2.33\%$ to $A_{\text{PD},1} = 0.7618\%$ (5-bin averaged: $A_{\text{PD},5} = 0.7110\%$ vs. linear $0.6965\%$).
2. **Conditional nonlinear finite-$\beta$ global optimization ($\beta \in [2^\circ, 82^\circ]$) across six literature and ray-traced angular laws:** Replacing the mislabeled optical-synchrotron law of our original draft, we evaluate six exact literature and Schwarzschild null-geodesic ray-traced angular models on Swift J1727.8–1613 ($i \in \{38^\circ, 48^\circ, 60^\circ\}$, $\sigma_I = 12.3\%$, $\overline{P} = 4.28\%$) over $\beta \in [2^\circ, 82^\circ]$ ($1^\circ$ step, 81 points), $f_p \in (0,1]$, $p_0 \in [-25\%, +25\%]$ (26 points), $2\overline{\chi} \in [0, 2\pi)$ (16 points), and 5 bin phase offsets:
   - **`ing15_I_raw`** (Ingram et al. 2015, Sec. 3.1 raw specific intensity $I_{\text{ST85}}(\mu) = 1 + 1.1(1-\mu) - 1.4(1-\mu)^2$, $p_{\text{ST85}}(\mu)$): **$s_I$ is negative at $38^\circ$ ($-0.433$) and $48^\circ$ ($-0.143$)**; at **$i = 48^\circ$ it is flux-infeasible for every $\beta \in [2^\circ, 82^\circ]$** (maximum fundamental flux RMS at $f_p = 1$ is $11.31\% < 12.30\%$), and at $i = 38^\circ$ it is flux-infeasible in the non-wrapping regime (max $4.87\%$) while giving $A_{\text{pol,tot},5} \ge 4.149\%$ globally ($0.977\%$ at $60^\circ$).
   - **Five flux-feasible slab / GR ray-traced laws**—Newtonian projected `ing15_muI_newt` ($\mu\,I_{\text{ST85}}(\mu)$), exact Schwarzschild ray-traced `ing15_ST85_GR` ($r = 6\text{--}20\,R_g, \Gamma = 2.0$), exact Schwarzschild ray-traced `vpi13_Compton_GR` (Veledina, Poutanen & Ingram 2013 / Vincentelli et al. 2026, $R = 3\text{--}30\,R_S, I'(\mu') \propto 1 - 0.7\mu', \Gamma = 1.7$), Newtonian Lambertian `lambert_newt` ($F_p = \mu$), and exact Chandrasekhar (1960) electron-scattering atmosphere `chandra_exact` ($F_{\text{Ch}}, p_{\text{Ch}}$):
     - In the non-wrapping one-sided regime $\beta \le \min(i, 90^\circ - i) - 1^\circ$: `vpi13_Compton_GR` is flux-infeasible at $i = 38^\circ$ (max RMS $7.55\%$), and every flux-feasible model yields $\min A_{\text{pol},5} \in [0.588\%, 1.506\%]$ ($0.644\%\text{--}0.961\%$ at $i = 48^\circ$).
     - Across the full domain $\beta \in [2^\circ, 82^\circ]$ (including wrapping $\beta > i$, where $m=1$ cancellation pushes power into $m=2$), the all-harmonics 5-bin Parseval minimum obeys $A_{\text{pol,tot},5} \in [0.552\%, 0.815\%]$ (continuous all-harmonics equivalent $[0.640\%, 1.169\%]$), compared with Zhao et al. (2024)'s constant-fit Parseval amplitude $A_{\text{pol,tot,obs}} \approx 0.454\%$.

### Theorem 3 (Conditional Constraints on Swift J1727.8–1613 and Joint Tension with Vincentelli et al. 2026)
All quantitative exclusions for Swift J1727.8–1613 (Zhao et al. 2024, 2–8 keV IXPE HIMS: $\nu_{\text{QPO}} \approx 1.34\text{ Hz}$, $\sigma_I = 12.3\%$, $\overline{P} = 4.28 \pm 0.20\%$, $\overline{\chi} = 1.9^\circ \pm 1.4^\circ$, 5-bin sine fits $A_{\text{PD}} = 0.20 \pm 0.20\%$, $A_{\text{PA}} = 1.4^{+1.6}_{-1.0}\,\text{deg}$, $A_{\text{pol,obs}} = 0.2894\%$, 5-bin attenuation $\operatorname{sinc}(1/5) = 0.935489$) are **explicitly conditional** on the assumed axisymmetric rigid-precession geometry, viewing inclination $i$, and local angular-law slopes $(s_I, \kappa, \alpha')$:

1. **Explicit parametric dependence on $|s_I|$:** In the jet-aligned small-$\beta$ regime with $x \ge 1$ ($p_s \le 0$) and $\alpha' = 0$ at $i = 48^\circ$, Theorem 1 yields
   $$A_{\text{PA},5} \ge \frac{a_I\operatorname{sinc}(1/5)}{|s_I|\sin^2(48^\circ)} = \frac{16.88^\circ}{|s_I|}.$$
   Reconciling $p_s \le 0$ rigid precession with the $+1\sigma$ PA amplitude of Zhao et al. (2024) ($A_{\text{PA},5} \le 3.0^\circ$) therefore requires an angular intensity slope $|s_I| \ge 5.63$ at $i = 48^\circ$ (far steeper than any standard Compton-slab, Lambertian, or Chandrasekhar law, where $|s_I| \le 2.30$ at $48^\circ$). Conversely, when $|s_I|$ is small (entries where $\beta_{\text{eff}} = a_I/(|s_I|\sin i) > 0.5\text{ rad}$), linear perturbation theory breaks down and the exact nonlinear finite-$\beta$ results of Theorem 2b and item 4 below govern.
2. **Conditional exclusions for unpolarized/thermal stationary backgrounds ($p_s \le 0 \implies x \ge 1$, jet-aligned PA) at moderate inclinations $i = 38^\circ\text{--}48^\circ$:**
   - **Exact Schwarzschild ray-traced Compton flows (`ing15_ST85_GR`, `vpi13_Compton_GR`):** Because relativistic light bending flattens $F_p(\mu)$ at moderate inclinations ($s_I = -0.074$ to $+0.223$ for `ing15_ST85_GR`, $-0.600$ to $-0.369$ for `vpi13_Compton_GR` at $38^\circ\text{--}48^\circ$), linearized amplitudes exceed $A_{\text{PA},5} \ge 41^\circ$, and exact nonlinear evaluation confirms they are **flux-infeasible for all $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$** at $i = 38^\circ\text{--}48^\circ$ (`vpi13_Compton_GR` even at $60^\circ$). At $i = 60^\circ$, `ing15_ST85_GR` ($s_I = +0.905$) gives $A_{\text{PA},5} \ge 13.88^\circ, A_{\text{pol},5} \ge 2.513\%$ ($9.64\sigma$).
   - **Newtonian flat-slab laws (linearized valid regime at $i = 38^\circ\text{--}48^\circ$):**
     - Projected Ingram et al. (2015) $\mu\,I_{\text{ST85}}(\mu)$ (`ing15_muI_newt`): $A_{\text{PA},5} \ge 29.41^\circ\text{--}12.50^\circ$, $A_{\text{pol},5} \ge 5.506\%\text{--}2.196\%$ ($\Delta\chi^2 = 549.4\text{--}71.0$, $23.3\sigma\text{--}8.14\sigma$ for 2 d.o.f.; $2.16\sigma$ at $60^\circ$).
     - Lambertian flat slab (`lambert_newt`): $A_{\text{PA},5} \ge 19.38^\circ\text{--}11.30^\circ$, $A_{\text{pol},5} \ge 3.687\%\text{--}2.031\%$ ($\Delta\chi^2 = 234.7\text{--}59.8$, $15.1\sigma\text{--}7.44\sigma$; $2.84\sigma$ at $60^\circ$).
     - Exact Chandrasekhar atmosphere (`chandra_exact`): $A_{\text{PA},5} \ge 12.30^\circ\text{--}7.34^\circ$, $A_{\text{pol},5} \ge 2.662\%\text{--}1.617\%$ ($\Delta\chi^2 = 120.8\text{--}38.2$, $10.8\sigma\text{--}5.85\sigma$; $2.73\sigma$ at $60^\circ$).
   - At very high inclination ($i = 74^\circ$, the dynamical upper limit compiled in Marcel et al. 2026 SSRv Table 1 from Mata Sánchez et al. 2025; cf. the jet limit $i_{\text{jet}} < 67^\circ$ in Vincentelli et al. 2026 Table 1), $p_s \le 0$ tension drops below $1.1\sigma$ for `ing15_muI_newt`, `ing15_ST85_GR`, `lambert_newt`, and `chandra_exact` (though remaining $3.02\sigma$ for `vpi13_Compton_GR` and $6.01\sigma$ for `ing15_I_raw`), illustrating the strong inclination dependence.
3. **Stationary polarized-flux budget $q_{s,\max} = (1 - f_p)p_{s,\max}/\overline{P}$ at $i = 48^\circ$:** Even when a stationary background supplies $q_{s,\max} = 75\%$ of the observed $4.28\%$ polarization ($x \ge 0.25$), all six tested laws remain excluded in the linearized limit at $2.65\sigma\text{--}20.0\sigma$ (`chandra_exact` $2.65\sigma$, `lambert_newt` $2.70\sigma$, `ing15_muI_newt` $2.79\sigma$, `vpi13_Compton_GR` $6.57\sigma$, `ing15_ST85_GR` $17.5\sigma$, `ing15_I_raw` $20.0\sigma$). At $q_{s,\max} = 100\%$ ($p_0 \ge 0$), all four $s_I > 0, \kappa \ge s_I$ laws hit the $p_0 = 0$ floor $A_{\text{PD},5} = 0.6965\%$ (nonlinear $0.7110\%$, $\Delta\chi^2 = 6.16$, $2.48\sigma$ on PD alone / $2.00\sigma$ for 2 d.o.f.); for the two $s_I < 0$ laws (`ing15_I_raw`, `vpi13_Compton_GR`), $c > 1 > 0$ allows partial linearized PD cancellation at $x_{\chi^2} = 0.024\text{--}0.059$ ($\Delta\chi^2 = 1.98, 1.23$, requiring $q_s \ge 94\%\text{--}98\%$), **but** exact nonlinear finite-$\beta$ transfer (Theorem 2b) overrides this small-$\beta$ artifact, proving `ing15_I_raw` is flux-infeasible at $48^\circ$ and `vpi13_Compton_GR` enforces $A_{\text{pol},5} \ge 0.961\%$ (non-wrapping) and $A_{\text{pol,tot},5} \ge 0.805\%$ (all $\beta$).
4. **Conditional tension with Vincentelli et al. (2026) ($\beta \in \{10^\circ, 15^\circ, 20^\circ\}$):** Across all six tested models at $i = 38^\circ\text{--}48^\circ$:
   - `ing15_I_raw`, `ing15_ST85_GR`, and `vpi13_Compton_GR` are **strictly flux-infeasible** for all $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ (e.g., at $i = 48^\circ, \beta = 10^\circ$, maximum flux RMS at $f_p = 1$ is $1.10\%$, $2.50\%$, and $3.02\%$, respectively, vs. $12.30\%$ observed—quantitatively reproducing Ingram et al. 2015 Fig. 9).
   - For the flux-feasible Newtonian flat-slab laws at $i = 48^\circ, \beta = 10^\circ$: `ing15_muI_newt` requires $f_p = 0.969$, making $p_0 = 0$ mathematically impossible ($p_{s,\text{req}} = 137.0\% > 100\%$), while $p_s = 0$ forces $A_{\text{PA},5} = 12.73^\circ$ (`lambert_newt`: $12.71^\circ$; `chandra_exact`: $12.70^\circ$); at $\beta = 15^\circ$, $p_s = 0$ forces $A_{\text{PA},5} = 19.29^\circ\text{--}19.40^\circ$.

### Theorem 4 (Co-Modulated Fixed-PA Reflection, General Phase-Dependent Reflection, and Hybrid Intrinsic Modulation)

#### Theorem 4a (Restricted Master Phasor Theorem — Constant-PD, Fixed-PA Co-Modulated Component)
Suppose a rigidly precessing axisymmetric flow is superposed with an arbitrary stationary background $(I_s, Q_s, U_s)$ **and** a co-modulated component having **constant** polarization degree $p_m \in \mathbb{R}$ and **fixed** polarization angle aligned with $\overline{\chi}$ (flux modulation fraction $\alpha_m \equiv a_m/a_I \ge 0$, phase lag $\psi_m$ behind total flux, with $(\alpha_m, \psi_m) \neq (1, 0)$ so $\mathbf{a}_p \neq \mathbf{0}$). In the jet-aligned frame ($\tilde{\chi} = 0$, arbitrary $\alpha'$), minimizing over $p_0 \in \mathbb{R}$, $f_p \in (0,1]$, $\beta$, and stationary $(I_s, Q_s, U_s)$ yields the exact identity
$$\min_{p_0 \in \mathbb{R}} A_{\text{pol}}^2 = (\overline{P}\,a_I)^2\left[\mathcal{B}_{\text{algn}}^2\left(1 - 2y_m\cos\psi_m + y_m^2\right) + \left(1 - \mathcal{B}_{\text{algn}}^2\right)\frac{\alpha_m^2(p_m/\overline{P} - 1)^2\sin^2\psi_m}{1 - 2\alpha_m\cos\psi_m + \alpha_m^2}\right],$$
where $y_m \equiv \alpha_m p_m/\overline{P}$ and $\mathcal{B}_{\text{algn}} \equiv \sqrt{\frac{c_\alpha^2 + d^2}{c^2 + c_\alpha^2 + d^2}} \ge \mathcal{B}_{\text{GR}}$. This yields the sharp necessary conditions:
- **Unconstrained $p_0 \in \mathbb{R}$ (or $c > 0$):** $A_{\text{pol}} \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I\,\max\big(|\sin\psi_m|,\; 1 - |y_m|\big)$ for all $\alpha_m \ge 0$ and $p_m \in \mathbb{R}$.
- **Physical sign $p_0 \ge 0$ when $c \le 0$ ($\kappa \ge s_I > 0$, $\tilde{\chi} = 0$, arbitrary $\alpha'$):**
  - The phase-lag floor $A_{\text{pol}} \ge \overline{P}\,a_I\,|\sin\psi_m|$ holds unconditionally for **all** $\alpha_m \ge 0$ and **all** $p_m \in \mathbb{R}$ (proved via an exact algebraic factorization of $\mathbf{a}_p\cdot\mathbf{r}$ in the Derivation).
  - The flux-fraction floor $A_{\text{pol}} \ge \overline{P}\,a_I\,(1 - y_m)$ holds rigorously whenever $p_m \ge \overline{P}$ (for all $\alpha_m \ge 0$, covering co-modulated aligned reflection $p_r = 20\% > \overline{P}$ and constant-PD intrinsic modulation $p_m = \overline{P}$), or more generally whenever $p_m \ge 0$ and $0 \le \alpha_m \le 1$.

Conditioned on this constant-PD, fixed-PA assumption for Swift J1727.8–1613 at $i = 48^\circ$ (with $p_r = 20\%$):
1. **Fixed-PA co-modulated reflection:** Must be in phase within $|\psi_r| \le 24.55^\circ$ (for the four $c \le 0$ laws at $p_0 \ge 0$; $\le 25.34^\circ\text{--}33.16^\circ$ across all six laws with free $p_0$) and carry $\alpha_r \ge 12.51\%$ ($9.69\%\text{--}12.24\%$ free $p_0$; $21.40\%$ for complete cancellation at $\psi_r = p_0 = 0$) of the 2–8 keV QPO flux modulation.
2. **Hybrid precession + fixed-axis intrinsic modulation:** If the corona carries the observed polarization ($p_0 \ge \overline{P}$), the PA channel alone forces a minimum intrinsic flux-modulation fraction $\eta_{\text{int}} \equiv a_{I,\text{int}}/a_I$ at $i = 48^\circ$ of $\ge 80.9\%\text{--}88.8\%$ across the Newtonian slab/atmosphere laws (`chandra_exact` $80.9\%$, `lambert_newt` $87.6\%$, `ing15_muI_newt` $88.8\%$; and $\ge 59.1\%\text{--}76.0\%$ at $+1\sigma$ PA), rising to $\ge 96.9\%\text{--}98.8\%$ in the small-$|s_I|$ linearized GR/raw laws (which are already flux-infeasible at $\beta \le 20^\circ$). Allowing an unconstrained stationary polarized background ($p_0 \ge 0$, constant-PD intrinsic mode $p_m = \overline{P}$ at arbitrary phase lag $\psi_{\text{int}}$) still forces $\eta_{\text{int}} \ge 58.4\%$ for the four $c \le 0$ laws ($45.3\%\text{--}50.2\%$ for the two $s_I < 0$ laws) at $i = 48^\circ$.

#### Theorem 4b (General Phase-Dependent Polarized Reflection off a Misaligned Disc)
Now drop the constant-PD and fixed-PA restrictions completely, allowing a reflected component with **arbitrary phase-dependent Stokes parameters** $(Q_r(\phi), U_r(\phi))$ and arbitrary reflected flux modulation $\delta I_r(\phi)$ (as produced when a precessing inner source illuminates a stationary misaligned outer disc, e.g. Chatterjee & Bhattacharya 2026). Let $\mathbf{w}_r = (w_{r,c}, w_{r,s}) \in \mathbb{C}^2$ be the fundamental Fourier phasor of $e^{-2i\overline{\chi}}\,\delta\mathcal{P}_r(\phi)/\overline{I}$, with rotation-invariant polarized-flux modulation semi-amplitude $A_{\text{pflux},r} \equiv \sqrt{A_{Q_r}^2 + A_{U_r}^2}/\overline{I} = \|\mathbf{w}_r\|$ and cross-Stokes semi-amplitude $A_{\tilde{U}_r}/\overline{I} \equiv \sqrt{(\operatorname{Im} w_{r,c})^2 + (\operatorname{Im} w_{r,s})^2}$. Then:
1. **Exact cancellation is mathematically achievable:** Setting $\mathbf{w}_r = -p_0\,\mathbf{v}(\mathbf{a}_p) + (\overline{P}\,a_I, 0)$ yields $A_{\text{pol}} = 0$ identically, so phase-dependent misaligned-disc reflection constitutes a **third** mathematically viable cancellation channel beyond intrinsic modulation and fixed-PA in-phase reflection.
2. **Exact reflected polarized-flux budget lower bound:** In the jet-aligned frame ($\tilde{\chi} = 0$, arbitrary $\alpha'$ and arbitrary reflected flux phasor $\mathbf{a}_r$), the reverse triangle inequality in $\mathbb{C}^2$ enforces
   $$A_{\text{pflux},r} \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I - A_{\text{pol}} \ge \mathcal{B}_{\text{GR}}\,\overline{P}\,a_I - A_{\text{pol}},$$
   and in the cross-Stokes ($\tilde{U}$) channel,
   $$\frac{A_{\tilde{U}_r}}{\overline{I}} \ge \sqrt{c_\alpha^2 + d^2}\,|p_0|\,\|\mathbf{a}_p\| - 2\overline{P}\,A_{\text{PA}}.$$
   For Swift J1727.8–1613 at $i = 48^\circ$ (5-bin attenuated), any phase-dependent reflector cancelling the signal must modulate its 2–8 keV polarized flux by at least $A_{\text{pflux},r,5} \ge 0.240\%\text{--}0.387\%$ of the total 2–8 keV flux across the six tested models ($\ge 0.407\%$ if the precessing corona is unpolarized/depolarized, $p_0 = 0$). Moreover, if the precessing corona itself carries $p_0 = \overline{P}$ and drives the flux QPO ($\|\mathbf{a}_p\| = a_I$), the reflected cross-Stokes modulation must reach $A_{\tilde{U}_r,5}/\overline{I} \ge 0.888\%\text{--}1.658\%$ of total 2–8 keV flux for the Newtonian slab/atmosphere models (and $6.6\%\text{--}17.4\%$ in the small-$|s_I|$ linearized GR/raw models) to cancel the corona's PA swing—tightly constraining reflection models in the 2–8 keV band.

### Conditional Falsifiable Prediction for IGR J17091–3624
For the high-polarization hard-state BHXRB IGR J17091–3624 ($\overline{P} = 9.1 \pm 1.6\%$, $0.2\text{ Hz}$ Type-C QPO, weak reflection $\sim 10\%\text{--}20\%$; Ewing et al. 2025, `arXiv:2503.22665`), conditioned on pure rigid precession across our five slab and Schwarzschild ray-traced angular laws (`ing15_ST85_GR`, `vpi13_Compton_GR`, `ing15_muI_newt`, `lambert_newt`, `chandra_exact`) at $i = 60^\circ\text{--}70^\circ$ with $\sigma_I = 10\%\text{--}15\%$:
- For $p_s \le 0$ ($x = 1$): $A_{\text{PA}} \ge 2.26^\circ\text{--}18.10^\circ$ (up to strongly nonlinear swings for `vpi13_Compton_GR` near its $i = 60^\circ$ dip) and $A_{\text{pol}} \ge 0.81\%\text{--}6.97\%$ (specifically $1.62\%\text{--}6.97\%$ for Schwarzschild ray-traced `ing15_ST85_GR`, $1.05\%\text{--}2.88\%$ for `lambert_newt`, and $1.16\%\text{--}2.67\%$ for `chandra_exact`).
- Even with an arbitrary stationary polarized background ($\mathcal{B}_{\text{GR}}$ floor): $A_{\text{pol}} \ge 0.70\%\text{--}1.93\%$ across all five models ($1.15\%\text{--}1.80\%$ for `ing15_ST85_GR`, $1.13\%\text{--}1.91\%$ for `vpi13_Compton_GR`).

## Claim

partial result

## Which open part

PC-000055 asks whether frame dragging by the spinning black hole causes a tilted inner accretion flow to precess and produce Type-C QPOs, or whether other accretion-flow dynamics set the modulation, accounting for viewing-angle dependence and spectral evolution.

This result rigorously resolves a central quantitative sub-question opened by 2024–2026 observations and simulations: **under what exact conditions can rigid Lense–Thirring precession of an axisymmetric inner flow be reconciled with IXPE's null phase-resolved polarization modulation in Swift J1727.8–1613 (Zhao et al. 2024), and what are the exact mathematical limits of stationary dilution versus coronal depolarization, phase-dependent misaligned-disc reflection (Chatterjee & Bhattacharya 2026), and non-precessing intrinsic modulation (Mastichiadis 2026), while respecting the jet-inclination scaling of Vincentelli et al. (2026)?**

Specifically, we prove:
1. **Dilution-invariance theorem for axisymmetric rigid precession (Theorems 1 & 2a):** For any axisymmetric rigidly precessing emitter with local angular slopes $(s_I, \kappa, \alpha')$, no stationary (phase-independent) background of any brightness, PD, or PA can preserve $(a_I, \overline{P})$ while lowering $A_{\text{pol}}$ below $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ (or below the sharper $A_{\text{pol}} \ge \overline{P}\,a_I$ on $x \ge 0$ iff $B \le 0$, e.g. $\kappa \ge s_I > 0, \cos 2\tilde{\chi} \ge 0, \alpha' = 0$; nonlinear floor $A_{\text{PD},5} = 0.7110\%$ at $p_0 = 0$). Unpolarized or perpendicular thermal outer-disc dilution ($p_{s,\parallel} \le 0$) amplifies $A_{\text{PA}}$ by at least $1/f_p$ and strictly increases $A_{\text{pol}}$ (by a factor strictly less than $1/f_p$ whenever $B \le 0$).
2. **Conditional constraints on Swift J1727.8–1613 (Theorems 2b & 3):** Conditioned on axisymmetric rigid precession and six literature and exact Schwarzschild ray-traced angular laws at $i = 38^\circ\text{--}48^\circ$, pure rigid precession with $p_s \le 0$ is excluded at $5.85\sigma\text{--}23.3\sigma$ for the valid linearized Newtonian slab/atmosphere laws (`chandra_exact`, `lambert_newt`, `ing15_muI_newt`), while raw Ingram et al. (2015) $I_{\text{ST85}}(\mu)$ and both Schwarzschild ray-traced Compton flows (`ing15_ST85_GR`, `vpi13_Compton_GR`) are strictly flux-infeasible for all $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ (with raw $I_{\text{ST85}}$ flux-infeasible at $48^\circ$ for all $\beta \in [2^\circ, 82^\circ]$). Across the five flux-feasible laws, full-domain $\beta \in [2^\circ, 82^\circ]$ all-harmonics Parseval minima satisfy $A_{\text{pol,tot},5} \in [0.552\%, 0.815\%]$ (continuous $[0.640\%, 1.169\%]$). Staying within $+1\sigma$ of Zhao et al. (2024)'s PA bound at $i = 48^\circ$ with $p_s \le 0$ requires $|s_I| \ge 5.63$ (far steeper than standard Compton/electron-scattering laws, $|s_I| \le 2.30$).
3. **Three-channel classification of surviving mechanisms (Theorems 4a & 4b):** Within the axisymmetric-precession + stationary/reflected/intrinsic decomposition at $i \sim 38^\circ\text{--}48^\circ$, reconciling Swift J1727.8–1613 requires at least one of **three** channels:
   - **(i) Dominant non-precessing intrinsic modulation** (e.g., radiative feedback, Mastichiadis 2026; or variable Comptonization `vKompth`, Marcel et al. 2026 SSRv), carrying $\eta_{\text{int}} \ge 80.9\%\text{--}88.8\%$ for Newtonian slabs when $p_0 \ge \overline{P}$ at $48^\circ$ ($\ge 59.1\%\text{--}76.0\%$ at $+1\sigma$ PA; $\ge 45.3\%\text{--}58.4\%$ for arbitrary stationary backgrounds);
   - **(ii) Strongly in-phase fixed-PA co-modulated reflection** ($|\psi_r| \le 24.55^\circ\text{--}33.16^\circ$, $\alpha_r \ge 9.69\%\text{--}12.51\%$ at $p_r = 20\%$) around a weakly polarized/depolarized precessing corona (Theorem 4a); or
   - **(iii) Phase-dependent polarized reflection off a misaligned outer disc** (modeled alongside coronal multiple-scattering depolarization and steady outer-disc dilution in Chatterjee & Bhattacharya 2026), carrying at least $A_{\text{pflux},r,5} \ge 0.240\%\text{--}0.387\%$ of total 2–8 keV flux ($\ge 0.407\%$ if $p_0 = 0$)—and $A_{\tilde{U}_r,5}/\overline{I} \ge 0.888\%\text{--}1.658\%$ in the cross-Stokes channel if the precessing corona carries $p_0 = \overline{P}$ and drives the flux QPO (Theorem 4b).
   Outside this decomposition, non-axisymmetric/warped precessing structures, steeper beaming ($|s_I| \gtrsim 5.6$), or a substantially higher inclination ($i \gtrsim 70^\circ$) would also relax the conditional Swift J1727.8–1613 exclusions.

What remains open for a full resolution of PC-000055 is: (i) 3D Kerr GRRMHD + polarized Monte Carlo radiative transfer specifically band-matched to Swift J1727.8–1613's 2–8 keV jet-aligned HIMS to test whether phase-dependent misaligned-disc reflection or non-axisymmetric warping can meet Theorem 4b's Stokes budget without violating the weak reflection spectrum; (ii) how a hybrid intrinsic + geometric mechanism simultaneously reproduces the linear jet-inclination rms scaling (Vincentelli et al. 2026), inclination-dependent phase lags, and iron-line centroid rocking (Ingram & Motta 2020); and (iii) phase-resolved IXPE/eXTP polarimetry of high-PD, weak-reflection BHXRBs such as IGR J17091–3624.

## Derivation

### 1. Precession Kinematics and Sky-Plane Stokes Rotation
Adopt the standard rigid-precession geometry of Veledina, Poutanen & Ingram (2013, `arXiv:1310.3821`) and Ingram et al. (2015, `arXiv:1505.00015`). Let the fixed precession axis $\hat{\mathbf{J}}$ (the black-hole spin axis, or any fixed torque-tilted precession axis) define $\hat{\mathbf{z}} = (0,0,1)$, and place the observer unit vector in the $xz$-plane at inclination $i \in (0,\pi/2)$:
$$\hat{\mathbf{o}} = (\sin i,\; 0,\; \cos i), \qquad \mu_0 \equiv \cos i.$$
Construct the right-handed orthonormal sky-plane basis perpendicular to $\hat{\mathbf{o}}$:
$$\hat{\mathbf{e}}_N = (-\cos i,\; 0,\; \sin i), \qquad \hat{\mathbf{e}}_E = (0,\; 1,\; 0),$$
so $\hat{\mathbf{e}}_N$ lies along the sky projection of $\hat{\mathbf{J}}$. As the symmetry axis $\hat{\mathbf{n}}(\phi)$ of an axisymmetric inner flow precesses on a circular cone of half-opening angle $\beta \in (0,\pi/2)$ about $\hat{\mathbf{J}}$,
$$\hat{\mathbf{n}}(\phi) = (\sin\beta\cos\phi,\; \sin\beta\sin\phi,\; \cos\beta), \qquad \phi \in [0, 2\pi).$$
The instantaneous viewing cosine $\mu(\phi) = \hat{\mathbf{n}}(\phi)\cdot\hat{\mathbf{o}}$ and sky-plane projections $(n_N, n_E) = (\hat{\mathbf{n}}\cdot\hat{\mathbf{e}}_N,\; \hat{\mathbf{n}}\cdot\hat{\mathbf{e}}_E)$ are
$$\mu(\phi) = \cos i\cos\beta + \sin i\sin\beta\cos\phi,$$
$$n_N(\phi) = \sin i\cos\beta - \cos i\sin\beta\cos\phi, \qquad n_E(\phi) = \sin\beta\sin\phi,$$
satisfying $n_N(\phi)^2 + n_E(\phi)^2 + \mu(\phi)^2 = 1$ identically. The sky-plane position angle $\psi(\phi)$ of $\hat{\mathbf{n}}(\phi)$ measured from $\hat{\mathbf{e}}_N$ satisfies
$$\tan\psi(\phi) = \frac{n_E(\phi)}{n_N(\phi)}, \qquad \cos 2\psi(\phi) = \frac{n_N(\phi)^2 - n_E(\phi)^2}{1 - \mu(\phi)^2}, \qquad \sin 2\psi(\phi) = \frac{2\,n_N(\phi)\,n_E(\phi)}{1 - \mu(\phi)^2}.$$

### 2. General Multi-Component Stokes System
Consider an axisymmetric precessing inner flow whose emergent flux and signed linear polarization degree in the flow's instantaneous meridian frame depend only on $\mu(\phi)$: $I_p(\phi) = F_p(\mu(\phi))$ and $p_p(\mu(\phi)) = p_0\,g_p(\mu(\phi))$ (with $g_p(\mu_0) = 1$, $g_p'(\mu_0) = -\kappa$; positive for polarization parallel to $\hat{\mathbf{n}}$, negative for perpendicular), together with an arbitrary $\mu$-dependent relativistic polarization-angle rotation $\alpha_{\text{rel}}(\mu)$ (exact in Schwarzschild spacetime by spherical symmetry, and valid in Kerr spacetime up to $O(a/r^{3/2})$ frame-dragging mirror-symmetry breaking). Defining the complex linear Stokes parameter $\mathcal{P} \equiv Q + i U$, the precessing component contributes
$$\mathcal{P}_p(\phi) = F_p(\mu(\phi))\,p_p(\mu(\phi))\,e^{2i[\psi(\phi) + \alpha_{\text{rel}}(\mu(\phi))]}.$$
Now superpose:
1. An **arbitrary stationary background** $(I_s, \mathcal{P}_s)$ with $I_s \ge 0$ and $|\mathcal{P}_s| \le I_s$.
2. Optionally:
   - *(Theorem 4a, restricted fixed-PA co-modulated component):* $\delta I_m(\phi)/\overline{I} = \alpha_m a_I\cos(\phi - \psi_m)$ and $\delta\mathcal{P}_m(\phi)/\overline{I} = p_m e^{2i\overline{\chi}}\,\delta I_m(\phi)/\overline{I}$ with constant effective polarization $p_m \in \mathbb{R}$ and fixed PA aligned with $\overline{\chi}$; or
   - *(Theorem 4b, general phase-dependent reflection):* an arbitrary periodic reflected flux perturbation $\delta I_r(\phi)/\overline{I}$ (fundamental phasor $\mathbf{a}_r = (a_{r,c}, a_{r,s})$) and completely arbitrary phase-dependent reflected Stokes perturbation $e^{-2i\overline{\chi}}\,\delta\mathcal{P}_r(\phi)/\overline{I}$ with fundamental Fourier phasor $\mathbf{w}_r = (w_{r,c}, w_{r,s}) \in \mathbb{C}^2$.

Normalize mean total flux to $\overline{I} = 1$, choose $\phi = 0$ at the fundamental peak of total flux ($\delta I(\phi)/\overline{I} = a_I\cos\phi$), write $\overline{\mathcal{P}} = \overline{P}\,e^{2i\overline{\chi}}$ with $\overline{P} > 0$, and let $f_p \equiv \overline{I_p}/\overline{I} \in (0, 1]$.

### 3. Proof of Theorem 1 (Including Exact $A_{\text{PD}}, A_{\text{PA}}$, the $B \le 0$ Floor Condition, and Dilution Amplification)
Let the precessing component have phase $\phi_{\text{pr}} = \phi - \phi_p$. Expanding $\mu(\phi_{\text{pr}})$ and $\psi(\phi_{\text{pr}})$ to first order in $\beta \ll 1$:
$$\delta\mu(\phi_{\text{pr}}) = \sin i\,\beta\cos\phi_{\text{pr}}, \qquad \delta\psi(\phi_{\text{pr}}) = \frac{\beta}{\sin i}\sin\phi_{\text{pr}}.$$
Writing $s_I \equiv \left.\frac{d\ln F_p}{d\mu}\right|_{\mu_0} \neq 0$, $p_0 \equiv p_p(\mu_0)$, $p_p'(\mu_0) = -\kappa p_0$, $\alpha_0 \equiv \alpha_{\text{rel}}(\mu_0)$, and $\alpha' \equiv \left.\frac{d\alpha_{\text{rel}}}{d\mu}\right|_{\mu_0}$, the precessing flux perturbation is $\delta I_p(\phi)/\overline{I} = a_p\cos\phi_{\text{pr}}$ with $a_p \equiv f_p s_I \sin i\,\beta$. Both $\delta\mu$ and $\delta\psi$ are proportional to $a_p/(f_p s_I)$:
$$f_p\,\delta\mu = \frac{a_p}{s_I}\cos\phi_{\text{pr}}, \qquad f_p\,\delta\psi = \frac{a_p}{s_I\sin^2 i}\sin\phi_{\text{pr}}.$$
Differentiating $\mathcal{P}_p(\phi) = F_p(\mu)\,p_p(\mu)\,e^{2i[\psi + \alpha_{\text{rel}}(\mu)]}$ at $\beta = 0$ eliminates **both $f_p$ and $\beta$ identically**:
$$\frac{\delta\mathcal{P}_p(\phi)}{\overline{I}} = e^{2i\alpha_0}\,p_0\,a_p\Big[(c + i c_\alpha)\cos\phi_{\text{pr}} + i d\sin\phi_{\text{pr}}\Big], \qquad c \equiv 1 - \frac{\kappa}{s_I},\quad c_\alpha \equiv \frac{2\alpha'}{s_I},\quad d \equiv \frac{2}{s_I\sin^2 i}.$$

Rotate into the sky frame of $\overline{\chi}$ via $\delta\tilde{w}(\phi) \equiv \delta\tilde{q}(\phi) + i\,\delta\tilde{u}(\phi) = \delta\!\left(e^{-2i\overline{\chi}}\mathcal{P}/I\right) = \big(e^{-2i\overline{\chi}}\delta\mathcal{P} - \overline{P}\,\delta I\big)/\overline{I}$. First-order polar calculus gives $\delta\tilde{q} = \delta P$ and $\delta\tilde{u} = 2\overline{P}\,\delta\chi$, so for any fundamental Fourier mode $\delta\tilde{w}(\phi) = z_c\cos\phi + z_s\sin\phi$ ($z_c, z_s \in \mathbb{C}$),
$$A_{\text{PD}}^2 = (\operatorname{Re} z_c)^2 + (\operatorname{Re} z_s)^2, \qquad (2\overline{P}\,A_{\text{PA}})^2 = (\operatorname{Im} z_c)^2 + (\operatorname{Im} z_s)^2, \qquad A_{\text{pol}}^2 = |z_c|^2 + |z_s|^2.$$

For pure precession + arbitrary stationary background ($\alpha_m = 0$, $\mathbf{w}_r = \mathbf{0}$), matching total flux fixes $\mathbf{a}_p = (a_I, 0)$ (so $a_p\cos\phi_{\text{pr}} = a_I\cos\phi$ and $a_p\sin\phi_{\text{pr}} = a_I\sin\phi$ for either sign of $s_I$). With $\tilde{\chi} \equiv \overline{\chi} - \alpha_0$ and $x \equiv p_0/\overline{P}$,
$$z_c = \overline{P}\,a_I\Big[e^{-2i\tilde{\chi}}(c + i c_\alpha)x - 1\Big], \qquad z_s = \overline{P}\,a_I\Big[e^{-2i\tilde{\chi}}(i d)x\Big].$$
Taking real and imaginary parts directly yields:
$$\operatorname{Re} z_c = \overline{P}\,a_I(B x - 1), \qquad \operatorname{Re} z_s = \overline{P}\,a_I(d\sin 2\tilde{\chi}\,x),$$
$$\operatorname{Im} z_c = \overline{P}\,a_I(c_\alpha\cos 2\tilde{\chi} - c\sin 2\tilde{\chi})x, \qquad \operatorname{Im} z_s = \overline{P}\,a_I(d\cos 2\tilde{\chi}\,x),$$
where $B \equiv c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi}$. Squaring and summing gives the exact formulas for $A_{\text{PD}}^2$, $(2\overline{P}\,A_{\text{PA}})^2$, and $A_{\text{pol}}^2/(\overline{P}\,a_I)^2 = A x^2 - 2 B x + 1$ with $A \equiv c^2 + c_\alpha^2 + d^2 > 0$.

1. **Global minimum over $(x, \tilde{\chi}) \in \mathbb{R} \times [0,\pi)$:** Since $B^2 \le c^2 + c_\alpha^2$ (attained at $2\tilde{\chi}_* = \operatorname{atan2}(c_\alpha, c)$ and its $\pi$-shifted partner $2\tilde{\chi}_* + \pi$), completing the square gives
   $$\min_{x \in \mathbb{R},\,\tilde{\chi}} (A x^2 - 2 B x + 1) = 1 - \frac{c^2 + c_\alpha^2}{A} = \frac{d^2}{A} = \frac{4}{\big[(s_I - \kappa)^2 + (2\alpha')^2\big]\sin^4 i + 4} \equiv \mathcal{B}_{\text{GR}}^2,$$
   saturated at $(x_*, \tilde{\chi}_*)$ with $x_* = \sqrt{c^2 + c_\alpha^2}/A$ and equivalently at $(-x_*, \tilde{\chi}_* + \pi/2 \bmod \pi)$ (or at $x_* = 0$ for arbitrary $\tilde{\chi}$ when $c = c_\alpha = 0$).
2. **Exact minimum over $x \ge 0$ and necessity/sufficiency of $B \le 0$:** The parabola $q(x) = A x^2 - 2 B x + 1$ ($A > 0$) has vertex at $x_v = B/A$. Therefore its minimum on $x \ge 0$ occurs at $x_+ = \max(0, B)/A$, with value
   $$\min_{x \ge 0} q(x) = 1 - \frac{[\max(0, B)]^2}{A} \ge 1 - \frac{c^2 + c_\alpha^2}{A} = \mathcal{B}_{\text{GR}}^2.$$
   Hence $q(x) \ge 1$ for all $x \ge 0$ **if and only if $B \le 0$**. In particular, if $c = 1 - \kappa/s_I \le 0$ ($\kappa \ge s_I > 0$) and $\cos 2\tilde{\chi} \ge 0$, requiring additionally $\alpha' = 0$ (or $\tilde{\chi} = 0$, or $\alpha'\sin 2\tilde{\chi} \le \frac{1}{2}(\kappa - s_I)\cos 2\tilde{\chi}$) guarantees $B \le 0$, so $A_{\text{pol}} \ge \overline{P}\,a_I$ on $x \ge 0$ with equality only at $x = 0$. When $\alpha' \neq 0$ produces $B > 0$, the floor $A_{\text{pol}} \ge \overline{P}\,a_I$ fails on $0 < x < 2B/A$: for $s_I = \kappa = 1.5, \alpha' = 1, i = 48^\circ, 2\tilde{\chi} = 45^\circ$, one gets $c = 0, c_\alpha = 4/3, d = 2.4143, A = 7.6066, B = 0.9428 > 0$, so at $x = 0.124 \approx x_+ = 0.1239$, $\sqrt{q(x)} = 0.939757 < 1$ (while remaining above $\mathcal{B}_{\text{GR}} = 0.875378$).
3. **Exact stationary-dilution amplification law for $A_{\text{PA}}$ vs. $A_{\text{pol}}$:** Flux-weighted Stokes addition along the mean polarization axis reads $\overline{P} = f_p p_0\cos 2\tilde{\chi} + (1 - f_p)p_{s,\parallel}$. When $p_{s,\parallel} \le 0$ and $\cos 2\tilde{\chi} > 0$ (e.g., an unpolarized or perpendicularly polarized thermal disc), $x = p_0/\overline{P} \ge 1/(f_p\cos 2\tilde{\chi}) \ge 1/f_p \ge 1$.
   - For $A_{\text{PA}}$, $\operatorname{Im} z_c$ and $\operatorname{Im} z_s$ are purely linear in $x$ with zero constant term, so $A_{\text{PA}}(x) = |x|\,A_{\text{PA}}(1)$ identically—giving exact amplification by $\ge 1/f_p$ (strictly $1/f_p$ when $p_s = 0, \tilde{\chi} = 0, A_{\text{PA}}(1) > 0$).
   - For $A_{\text{pol}}$, writing $g(x) \equiv \sqrt{A x^2 - 2 B x + 1}$, direct expansion gives the exact identity
     $$g(x)^2 - x^2 g(1)^2 = (A x^2 - 2 B x + 1) - x^2(A - 2 B + 1) = (x - 1)\big[(2B - 1)x - 1\big].$$
     Whenever $x > 1$ and $B < \frac{1}{2}(1 + 1/x)$—in particular for **every $B \le 0$ and every $x > 1$**—the right-hand side is strictly negative, proving $g(x)/g(1) < x$. Furthermore, when $B \le 0$ and $x > 1$, $A x^2 + 2|B|x + 1 > A x^2$ and $g(x)$ is strictly increasing on $x \ge 0$, immediately yielding the exact two-sided bound
     $$\max\!\left(1,\; x\sqrt{\frac{A}{A + 2|B| + 1}}\right) < \frac{A_{\text{pol}}(x)}{A_{\text{pol}}(1)} < x, \qquad A_{\text{pol}}(x) > \sqrt{A}\,x\,\overline{P}\,a_I \ge \frac{|d|}{f_p}\,\overline{P}\,a_I.$$
     For $s_I = 0.85, \kappa = 2.42, i = 48^\circ, \alpha' = \tilde{\chi} = 0, p_s = 0, f_p = 0.25$ ($x = 4$), we have $c = B = -1.8471, d = 4.2605, A = 21.5637$, giving $g(1) = 5.1242, g(4) = 18.9947$, hence $A_{\text{pol}}(4)/A_{\text{pol}}(1) = 3.7068 \in (3.6249,\, 4)$, while $A_{\text{PA}}(4)/A_{\text{PA}}(1) = 4.0000$.

### 4. Proof of Theorems 4a and 4b (Fixed-PA Master Phasor vs. General Phase-Dependent Reflection)
Let the total fundamental flux phasor match $(a_I, 0) = \mathbf{a}_p + \mathbf{a}_m$ (with $\mathbf{a}_p = (a_{p,c}, a_{p,s})$). Using $a_p\cos(\phi - \phi_p) = a_{p,c}\cos\phi + a_{p,s}\sin\phi$ and $a_p\sin(\phi - \phi_p) = -a_{p,s}\cos\phi + a_{p,c}\sin\phi$ (valid for either sign of $a_p$), the precessing corona's rotated Stokes phasor is $p_0\,\mathbf{v}(\mathbf{a}_p) = p_0(v_c, v_s)$ with
$$v_c = e^{-2i\tilde{\chi}}\big[(c + i c_\alpha)a_{p,c} - i d a_{p,s}\big], \qquad v_s = e^{-2i\tilde{\chi}}\big[(c + i c_\alpha)a_{p,s} + i d a_{p,c}\big].$$
Direct expansion cancels the $c_\alpha d$ cross terms identically:
$$\|\mathbf{v}\|^2 = |v_c|^2 + |v_s|^2 = (c^2 + c_\alpha^2 + d^2)\|\mathbf{a}_p\|^2 = A\|\mathbf{a}_p\|^2.$$

#### Proof of Theorem 4a (Restricted Constant-PD, Fixed-PA Co-Modulated Component)
Here $\mathbf{a}_p = a_I(1 - \alpha_m\cos\psi_m,\; -\alpha_m\sin\psi_m)$ (nonzero for $(\alpha_m, \psi_m) \neq (1, 0)$), and the fixed-axis residual phasor $\mathbf{r} = (r_c, r_s) \in \mathbb{R}^2$ is real:
$$r_c = a_I(\alpha_m p_m\cos\psi_m - \overline{P}), \qquad r_s = a_I\alpha_m p_m\sin\psi_m, \qquad \|\mathbf{r}\|^2 = (\overline{P}\,a_I)^2(1 - 2y_m\cos\psi_m + y_m^2),$$
with $y_m \equiv \alpha_m p_m/\overline{P}$. The combined Stokes perturbation is $\mathbf{z} = p_0\,\mathbf{v} + \mathbf{r}$, with
$$\operatorname{Re}(\langle\mathbf{v}, \mathbf{r}\rangle) = (c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi})(\mathbf{a}_p\cdot\mathbf{r}) + (d\sin 2\tilde{\chi})(\mathbf{a}_p\times\mathbf{r}),$$
where $\mathbf{a}_p\times\mathbf{r} \equiv a_{p,c} r_s - a_{p,s} r_c = a_I^2\,\alpha_m(p_m - \overline{P})\sin\psi_m$ (the $\alpha_m^2\cos\psi_m\sin\psi_m$ terms cancel). Decomposing $\mathbf{r}$ into components $r_\parallel = (\mathbf{a}_p\cdot\mathbf{r})/\|\mathbf{a}_p\|$ and $r_\perp = (\mathbf{a}_p\times\mathbf{r})/\|\mathbf{a}_p\|$ ($r_\parallel^2 + r_\perp^2 = \|\mathbf{r}\|^2$), minimizing $A_{\text{pol}}^2(p_0) = A\|\mathbf{a}_p\|^2 p_0^2 + 2\operatorname{Re}(\langle\mathbf{v}, \mathbf{r}\rangle)p_0 + \|\mathbf{r}\|^2$ over $p_0 \in \mathbb{R}$ at $\tilde{\chi} = 0$ (where $\sin 2\tilde{\chi} = 0$, valid for **arbitrary** $\alpha'$) yields
$$\min_{p_0 \in \mathbb{R}} A_{\text{pol}}^2 = \|\mathbf{r}\|^2 - \frac{c^2}{A}\,r_\parallel^2 = \mathcal{B}_{\text{algn}}^2\,r_\parallel^2 + r_\perp^2 = \mathcal{B}_{\text{algn}}^2\|\mathbf{r}\|^2 + (1 - \mathcal{B}_{\text{algn}}^2)r_\perp^2, \qquad \mathcal{B}_{\text{algn}} \equiv \sqrt{\frac{c_\alpha^2 + d^2}{A}}.$$
Dropping the non-negative $(1 - \mathcal{B}_{\text{algn}}^2)r_\perp^2$ term and using $1 - 2y_m\cos\psi_m + y_m^2 = (y_m - \cos\psi_m)^2 + \sin^2\psi_m \ge \sin^2\psi_m$ together with $1 - 2y_m\cos\psi_m + y_m^2 \ge (1 - |y_m|)^2$ gives
$$A_{\text{pol}} \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I\sqrt{1 - 2y_m\cos\psi_m + y_m^2} \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I\,\max\!\big(|\sin\psi_m|,\; 1 - |y_m|\big)$$
for all $p_0 \in \mathbb{R}$, $\alpha_m \ge 0$, and $p_m \in \mathbb{R}$.

**Exact proof of the sharper $p_0 \ge 0$ phase-lag and flux-fraction floors when $c \le 0$ ($\tilde{\chi} = 0$, arbitrary $\alpha'$):**
At $\tilde{\chi} = 0$, the linear term in $A_{\text{pol}}^2(p_0)$ is $2 c\,(\mathbf{a}_p\cdot\mathbf{r})\,p_0$. Writing $\rho \equiv p_m/\overline{P}$ and normalizing $\overline{P} = a_I = 1$, direct expansion gives two exact algebraic identities:
$$\mathbf{a}_p\cdot\mathbf{r} = (\alpha_m\rho - \cos\psi_m)(\cos\psi_m - \alpha_m) - \sin^2\psi_m = (1 - \alpha_m\cos\psi_m)(y_m\cos\psi_m - 1) - \alpha_m y_m\sin^2\psi_m,$$
$$\alpha_m^2(\rho - 1)^2 - \|\mathbf{a}_p\|^2 = \mathbf{a}_p\cdot\mathbf{r} + \alpha_m(\rho - 1)(\alpha_m\rho - \cos\psi_m).$$
1. *Unconditional phase-lag floor $A_{\text{pol}} \ge \overline{P}\,a_I\,|\sin\psi_m|$ for all $\alpha_m \ge 0, p_m \in \mathbb{R}$:*
   - If $\mathbf{a}_p\cdot\mathbf{r} \le 0$: since $c \le 0$ and $p_0 \ge 0$, $2c(\mathbf{a}_p\cdot\mathbf{r})p_0 \ge 0$, so $A_{\text{pol}}(p_0) \ge A_{\text{pol}}(0) = \|\mathbf{r}\| \ge \overline{P}\,a_I\,|\sin\psi_m|$.
   - If $\mathbf{a}_p\cdot\mathbf{r} > 0$: the first identity forces $(\alpha_m\rho - \cos\psi_m)(\cos\psi_m - \alpha_m) > \sin^2\psi_m \ge 0$ (and $\alpha_m > 0$), so both factors share the same strict sign. Whether both are positive ($\alpha_m\rho > \cos\psi_m > \alpha_m \implies \rho > 1$) or both are negative ($\alpha_m\rho < \cos\psi_m < \alpha_m \implies \rho < 1$), the product $\alpha_m(\rho - 1)(\alpha_m\rho - \cos\psi_m) > 0$. The second identity then gives $\alpha_m^2(\rho - 1)^2 > \|\mathbf{a}_p\|^2$, i.e. $|r_\perp| > \overline{P}\,a_I\,|\sin\psi_m|$, hence $A_{\text{pol}}(p_0) \ge \sqrt{\mathcal{B}_{\text{algn}}^2 r_\parallel^2 + r_\perp^2} \ge |r_\perp| > \overline{P}\,a_I\,|\sin\psi_m|$.
2. *Sharp flux-fraction floor $A_{\text{pol}} \ge \overline{P}\,a_I\,(1 - y_m)$ when $p_m \ge \overline{P}$ (all $\alpha_m \ge 0$) or when $p_m \ge 0$ and $0 \le \alpha_m \le 1$:*
   - If $y_m > 1$, then $1 - y_m < 0 \le A_{\text{pol}}/(\overline{P}a_I)$ holds trivially.
   - If $0 \le y_m \le 1$: whenever $p_m \ge \overline{P}$ we automatically have $\alpha_m = y_m\,\overline{P}/p_m \le y_m \le 1$, so in both stated regimes $0 \le \alpha_m \le 1$ and $0 \le y_m \le 1$. Then $1 - \alpha_m\cos\psi_m \ge 0$, $y_m\cos\psi_m - 1 \le 0$, and $-\alpha_m y_m\sin^2\psi_m \le 0$, proving $\mathbf{a}_p\cdot\mathbf{r} \le 0$. Since $c \le 0$ and $p_0 \ge 0$, $A_{\text{pol}}(p_0) \ge A_{\text{pol}}(0) = \|\mathbf{r}\| \ge \overline{P}\,a_I\,(1 - y_m)$, yielding $\alpha_r \ge \frac{\overline{P}}{p_r}\big(1 - A_{\text{pol}}/(\overline{P}a_I)\big)$ for aligned reflection with $p_r \ge \overline{P}$.

**Hybrid precession + intrinsic modulation ($\eta_{\text{int}}$):**
1. *Corona carrying observed PD ($p_0 \ge \overline{P}$, $\tilde{\chi} = 0$):* Since $\operatorname{Im} \mathbf{r} = \mathbf{0}$, $2\overline{P}\,A_{\text{PA}} = \|\operatorname{Im}(p_0\mathbf{v})\| = \sqrt{c_\alpha^2 + d^2}\,|p_0|\,\|\mathbf{a}_p\|$, hence $\|\mathbf{a}_p\| \le \frac{2 A_{\text{PA}}}{\sqrt{c_\alpha^2 + d^2}}$, and the triangle inequality $\mathbf{a}_I = \mathbf{a}_p + \mathbf{a}_{\text{int}}$ gives $\eta_{\text{int}} = \|\mathbf{a}_{\text{int}}\|/a_I \ge 1 - \frac{2 A_{\text{PA}}}{\sqrt{c_\alpha^2 + d^2}\,a_I}$ (using de-binned $A_{\text{PA},5}/\operatorname{sinc}(1/5)$).
2. *Arbitrary stationary polarized background ($p_0 \ge 0$, constant-PD intrinsic mode $p_m = \overline{P}$):* Setting $p_m = \overline{P}$ gives $\mathbf{r} = -\overline{P}\,\mathbf{a}_p$ identically for all $\psi_{\text{int}}$, so $r_\perp = 0$, $\mathbf{a}_p\cdot\mathbf{r} = -\overline{P}\|\mathbf{a}_p\|^2 \le 0$, and $A_{\text{pol}} \ge \mathcal{B}_+\,\overline{P}\|\mathbf{a}_p\| \ge \mathcal{B}_+\,\overline{P}\,a_I(1 - \eta_{\text{int}})$ (with $\mathcal{B}_+ = 1$ for $c \le 0$ and $\mathcal{B}_+ = \mathcal{B}_{\text{algn}}$ for $c > 0$), giving $\eta_{\text{int}} \ge 1 - A_{\text{pol}}/(\mathcal{B}_+\,\overline{P}\,a_I)$ independently of $\psi_{\text{int}}$.

#### Proof of Theorem 4b (General Phase-Dependent Polarized Reflection)
For an arbitrary phase-dependent reflected Stokes perturbation with fundamental phasor $\mathbf{w}_r = (w_{r,c}, w_{r,s}) \in \mathbb{C}^2$ and arbitrary reflected flux phasor $\mathbf{a}_r$ (so $\mathbf{a}_p = (a_I, 0) - \mathbf{a}_r$), the total fundamental rotated Stokes perturbation is
$$\mathbf{z} = \mathbf{z}_p + \mathbf{w}_r, \qquad \mathbf{z}_p \equiv p_0\,\mathbf{v}(\mathbf{a}_p) - (\overline{P}\,a_I,\; 0).$$
Clearly $\mathbf{w}_r = -\mathbf{z}_p$ achieves $\mathbf{z} = \mathbf{0}$ ($A_{\text{pol}} = 0$). In the jet-aligned frame ($\tilde{\chi} = 0$),
$$\|\mathbf{z}_p\|^2 = A\|\mathbf{a}_p\|^2 p_0^2 - 2 c\,a_{p,c}\,(\overline{P}\,a_I)\,p_0 + (\overline{P}\,a_I)^2.$$
Minimizing over $p_0 \in \mathbb{R}$ and using $a_{p,c}^2/\|\mathbf{a}_p\|^2 \le 1$ (with $\|\mathbf{z}_p\| = \overline{P}\,a_I$ trivially if $\mathbf{a}_p = \mathbf{0}$) yields
$$\|\mathbf{z}_p\|^2 \ge (\overline{P}\,a_I)^2\left(1 - \frac{c^2}{A}\frac{a_{p,c}^2}{\|\mathbf{a}_p\|^2}\right) \ge (\overline{P}\,a_I)^2\left(1 - \frac{c^2}{A}\right) = \mathcal{B}_{\text{algn}}^2\,(\overline{P}\,a_I)^2 \ge \mathcal{B}_{\text{GR}}^2\,(\overline{P}\,a_I)^2.$$
By the reverse triangle inequality in $\mathbb{C}^2$, $A_{\text{pol}} = \|\mathbf{z}_p + \mathbf{w}_r\| \ge \|\mathbf{z}_p\| - \|\mathbf{w}_r\|$, yielding $A_{\text{pflux},r} = \|\mathbf{w}_r\| \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I - A_{\text{pol}}$ (and $\ge \overline{P}\,a_I - A_{\text{pol}}$ when $p_0 = 0$). Applying the reverse triangle inequality to the imaginary part $\operatorname{Im}\mathbf{z} = \operatorname{Im}(p_0\mathbf{v}) + \operatorname{Im}\mathbf{w}_r$ gives
$$2\overline{P}\,A_{\text{PA}} = \|\operatorname{Im}\mathbf{z}\| \ge \|\operatorname{Im}(p_0\mathbf{v})\| - \|\operatorname{Im}\mathbf{w}_r\| = \sqrt{c_\alpha^2 + d^2}\,|p_0|\,\|\mathbf{a}_p\| - \frac{A_{\tilde{U}_r}}{\overline{I}},$$
proving $\frac{A_{\tilde{U}_r}}{\overline{I}} \ge \sqrt{c_\alpha^2 + d^2}\,|p_0|\,\|\mathbf{a}_p\| - 2\overline{P}\,A_{\text{PA}}$.

### 5. Proof of Exact Nonlinear All-Orders Identities at $p_p = 0$ (Theorem 2a)
When $p_p \equiv 0$ and $(Q_s, U_s)$ is constant with $\sqrt{Q_s^2 + U_s^2} = \overline{P}\,\overline{I}$, $P(\phi) = \overline{P}/X(\phi)$ with $X(\phi) = I(\phi)/\overline{I} > 0$, $\mathbb{E}[X] = 1$, and $\operatorname{Var}(X) = \sigma_I^2$.
- **Sinusoidal $X(\phi) = 1 + a_I\cos\phi$ ($0 < a_I < 1$):** From $\frac{1}{2\pi}\int_0^{2\pi}(1 + a\cos\phi)^{-1}\,d\phi = (1 - a^2)^{-1/2}$ and $\frac{1}{2\pi}\int_0^{2\pi}(1 + a\cos\phi)^{-2}\,d\phi = (1 - a^2)^{-3/2}$,
  $$\mathbb{E}[P] = \frac{\overline{P}}{\sqrt{1 - a_I^2}}, \qquad \sigma_P = \overline{P}\sqrt{\frac{1 - \sqrt{1 - a_I^2}}{(1 - a_I^2)^{3/2}}} > \overline{P}\,\sigma_I,$$
  $$A_{\text{PD},1} = \left|\frac{1}{\pi}\int_0^{2\pi}\frac{\overline{P}\cos\phi}{1 + a_I\cos\phi}\,d\phi\right| = \frac{2\overline{P}}{a_I}\left(\frac{1}{\sqrt{1 - a_I^2}} - 1\right) = \overline{P}\,a_I\left(1 + \frac{3}{4}a_I^2 + \frac{5}{8}a_I^4 + \cdots\right) > \overline{P}\,a_I.$$
- **Arbitrary positive non-constant periodic $X(\phi) \in (0, X_{\max}]$:** Writing $\mu_{1/X} \equiv \mathbb{E}[1/X] > 1$ (strict Jensen's inequality for non-constant $X$),
  $$\operatorname{Var}\!\left(\frac{1}{X}\right) = \mathbb{E}\!\left[\frac{(1 - \mu_{1/X} X)^2}{X^2}\right] \ge \frac{1}{X_{\max}^2}\mathbb{E}\!\left[(1 - \mu_{1/X} X)^2\right] = \frac{\mu_{1/X}^2\sigma_I^2 + (\mu_{1/X} - 1)^2}{X_{\max}^2} \ge \frac{\mu_{1/X}^2\sigma_I^2}{X_{\max}^2},$$
  giving $\sigma_P \ge (\overline{P}\,\sigma_I/X_{\max})\,\mathbb{E}[1/X] > \overline{P}\,\sigma_I/X_{\max}$.

### 6. Exact Schwarzschild Geodesic Ray-Tracing, Literature Angular Laws, and Statistical Metric
To eliminate reliance on uncalibrated or mislabeled analytical proxies, we evaluate six well-documented literature and relativistic models:
1. **`ing15_I_raw` (Ingram et al. 2015, Sec. 3.1 raw angular intensity):**
   $$I_{\text{ST85}}(\mu) = 1 + 1.1(1 - \mu) - 1.4(1 - \mu)^2, \qquad p_{\text{ST85}}(\mu) = 50\%(1 - \mu) - 23\%\left[\exp\big((1 - \mu)^{1.6}\big) - 1\right],$$
   representing the Sunyaev & Titarchuk (1985) $\tau = 1$ slab specific intensity and polarization. Because $I_{\text{ST85}}(\mu)$ peaks at $\mu = 0.6071$ ($i = 52.6^\circ$), $s_I < 0$ at $38^\circ$ ($-0.433$) and $48^\circ$ ($-0.143$).
2. **`ing15_muI_newt` (Newtonian flat-slab projected Ingram et al. 2015):** $F_p(\mu) = \mu\,I_{\text{ST85}}(\mu)$ with $p_{\text{ST85}}(\mu)$, adding the flat-space projected area factor $\mu$.
3. **`ing15_ST85_GR` (Exact Schwarzschild ray-traced Ingram et al. 2015 $\tau = 1$ flow):** Exact null-geodesic light bending in the Schwarzschild metric ($u \equiv R_S/R$, impact parameter $b = R\sin\alpha/\sqrt{1 - u}$, bending integral $\psi(\alpha, u)$ integrated via 48-point Gauss–Legendre quadrature with exact turning-point substitution for $\alpha > \pi/2$, lensing Jacobian $J = (1 - u)^{-3/2}\cos\zeta\,(\sin\alpha/\sin\psi)(d\alpha/d\psi)$ verified numerically against finite-differenced $b\,db$ to $8.44 \times 10^{-8}$), Keplerian orbital velocity $v = \sqrt{u/[2(1-u)]}$, Doppler factor $\delta = [\gamma(1 - \mathbf{v}\cdot\hat{\mathbf{k}}_0)]^{-1}$, gravitational redshift $g = \sqrt{1-u}\,\delta$, local emission cosine $\mu_e = \delta\cos\zeta$, exact parallel-transported polarization 4-vector along the geodesic plane (following the standard Schwarzschild formalism cited in Veledina, Poutanen & Ingram 2013 and Ingram et al. 2015, e.g. Poutanen & Gierliński 2003; Viironen & Poutanen 2004; Poutanen & Beloborodov 2006), $dF = g^{2+\Gamma} I_{\text{ST85}}(\mu_e)\,J$, radially integrated over $r \in [6, 20]\,R_g$ ($3\text{--}10\,R_S$) with $q(r) \propto r^{-3}(1 - \sqrt{r_{\text{in}}/r})$ and $\Gamma = 2.0$, yielding $(F_{\text{GR}}(\mu), p_{\text{GR}}(\mu), \alpha_{\text{rel}}(\mu))$. When a precessing slab tilts past edge-on ($\mu_{\text{raw}} < 0$), viewing its underside reverses the apparent sense of Keplerian rotation, flipping the sign of $\alpha_{\text{rel}}(|\mu_{\text{raw}}|)$.
4. **`vpi13_Compton_GR` (Exact Schwarzschild ray-traced Veledina, Poutanen & Ingram 2013 / Vincentelli et al. 2026 Comptonizing slab):** Same exact Schwarzschild ray-tracing and parallel-transport solver with $I'(\mu_e) = 1 - 0.7\mu_e$ (VPI13 Eq. 8), $p_{\text{ST85}}(\mu_e)$, $R \in [3, 30]\,R_S$, $q(R) \propto R^{-3}\sqrt{1 - R_{\text{in}}/R}$, and $\Gamma = 1.7$. Light bending shifts the flux peak to $i \approx 58^\circ$, producing $s_I < 0$ at $38^\circ$ ($-0.600$) and $48^\circ$ ($-0.369$) and a near-zero $s_I = +0.122$ at $60^\circ$ (the harmonic-dominated QPO dip of VPI13 and Vincentelli et al. 2026).
5. **`lambert_newt` (Newtonian flat Lambertian slab):** $F_p(\mu) = \mu$, $p_p(\mu) \propto 1 - \mu^2$.
6. **`chandra_exact` (Exact Chandrasekhar 1960 electron-scattering atmosphere):** Exact $F_{\text{Ch}}(\mu) = \mu(I_l + I_r)$ and $p_{\text{Ch}}(\mu) = (I_r - I_l)/(I_r + I_l)$ obtained by solving Chandrasekhar's coupled $H_l(\mu), H_r(\mu)$ integral equations via 128-point Gauss–Legendre quadrature ($q = 0.689891$, $c = 0.872941$, $P(\mu=0) = 11.7127\%$).

*(Note: The function $F_p(\mu) \propto \mu(1 - e^{-1/\mu})$ used in our initial draft was Veledina, Poutanen & Ingram 2013 Eq. 9's partially self-absorbed optical synchrotron law rather than Ingram et al. 2015's $\tau = 1$ Compton slab, and has been removed.)*

For finite 5-bin folding (Zhao et al. 2024, Table 2), averaging a pure fundamental sinusoid over $N = 5$ equal bins attenuates its amplitude by $\operatorname{sinc}(1/5) = \sin(\pi/5)/(\pi/5) = 0.935489$, while discrete Parseval's theorem on $\mathbb{Z}_5$ gives $A_{\text{tot},5} \equiv \sqrt{2}\,\operatorname{std}(y_k) = \sqrt{A_1^2 + A_2^2}$ and $\chi^2_{\text{const}} = (A_1^2 + A_2^2)/(2\sigma_{\bar{y}}^2)$, yielding $A_{\text{pol,tot,obs}} \approx 0.454\%$ from Zhao et al.'s $\chi^2_{\text{const}} = (2.06, 0.47)$. Statistical tensions are computed conservatively via the one-sided excess $\chi^2$:
$$\Delta\chi^2 = \left[\max\!\left(0,\; \frac{A_{\text{PD},5} - A_{\text{PD,obs}}}{\sigma_{\text{PD}}}\right)\right]^2 + \left[\max\!\left(0,\; \frac{A_{\text{PA},5} - A_{\text{PA,obs}}}{\sigma_{\text{PA},+}}\right)\right]^2,$$
mapped to a 2-d.o.f. $p$-value and two-sided equivalent Gaussian $\sigma$.

## Verification

`verify.py` (`submission/verify.py`; Python 3 stdlib, `numpy`, and `scipy` only; no network; runtime ~6.3 s under `python3 -I`) independently verifies every analytical identity, both Round-1 reviewer counterexamples, both radiative-transfer solvers, and every table entry:
- **[0]** Verifies all Swift J1727.8–1613 observational inputs (Zhao et al. 2024), $\operatorname{sinc}(1/5) = 0.935489$, $\overline{P}\,a_I = 0.7445\%$, and the 5-bin Parseval total amplitude $A_{\text{pol,tot,obs}} \approx 0.454\%$.
- **[1]** Solves Chandrasekhar (1960)'s $H_l, H_r$ integral equations ($P(0) = 11.7127\%$) and runs exact Schwarzschild null-geodesic ray-tracing + parallel-transported Stokes integration for `ing15_ST85_GR` and `vpi13_Compton_GR`, checking the lensing Jacobian to $8.444 \times 10^{-8}$.
- **[2]** Verifies Theorems 1, 4a, and 4b across 100 random 3D spherical Stokes-quadrature trials at $\beta = 10^{-6}$ (agreement to $7.887 \times 10^{-10}$ on $A_{\text{pol}}$, $8.223 \times 10^{-10}$ on $A_{\text{PD}}$ and $A_{\text{PA}}$, exact saturation of $\mathcal{B}_{\text{GR}}$ to $3.378 \times 10^{-16}$, exact Theorem 4b reverse-triangle bounds and cancellation to $0.000$), plus a 100,000-trial check of all Theorem 4a bounds (`free`, `sin`, and `1 - y_m` under its exact domain).
- **[3]** Explicitly reproduces both Round-1 Reviewer Point 1 counterexamples: (3a) $A_{\text{pol}}/(\overline{P}\,a_I) = 0.939757 < 1$ when $\alpha' = 1$ vs. $1.043851 \ge 1$ when $\alpha' = 0$; (3b) $A_{\text{pol}}(4)/A_{\text{pol}}(1) = 3.706820 < 4$ (within $[3.624870, 4]$) while $A_{\text{PA}}(4)/A_{\text{PA}}(1) = 4.000000 = 1/f_p$.
- **[4]** Verifies Theorem 2a's exact nonlinear $p_p = 0$ identities to $< 10^{-13}$ and computes 5-bin nonlinear $A_{\text{PD},5} = 0.7110\%$.
- **[5]** Evaluates Theorem 1 & 3a conditional linearized bounds across all six angular laws for $i \in \{38^\circ, 48^\circ, 60^\circ, 74^\circ\}$ and $q_{s,\max} \in [0, 1]$, flagging entries with $\beta_{\text{eff}} > 0.5\text{ rad}$ and printing the parametric threshold $|s_I| \ge 5.63$ at $i = 48^\circ$.
- **[6]** Runs vectorized nonlinear finite-$\beta$ global optimization over 81 $\beta$-grid points in $[2^\circ, 82^\circ]$, 26 $p_0$ values, 16 $2\overline{\chi}$ values, and 5 bin phase offsets across all six laws, explicitly verifying flux-infeasibility of `ing15_I_raw` at $i = 48^\circ$ (`max sig1 = 11.31% < 12.30%`).
- **[7]** Evaluates the finite-$\beta$ Vincentelli et al. (2026) $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ test across all six laws.
- **[8]** Evaluates Theorems 4a and 4b necessary conditions (fixed-PA reflection, general phase-dependent misaligned-disc reflection $A_{\text{pflux},r}$ and $A_{\tilde{U}_r}/\overline{I}$, and hybrid intrinsic modulation $\eta_{\text{int}}$).
- **[9]** Evaluates conditional falsifiable predictions for IGR J17091–3624 across five slab and Schwarzschild ray-traced laws.

Exact verbatim output of `python3 -I verify.py`:

```text
=========================================================================
PC-000055 VERIFICATION SUITE (REVISION ROUND 2)
=========================================================================
[0] Swift J1727.8-1613 published inputs (Zhao et al. 2024, arXiv:2401.08970):
    P_bar = 4.28 +/- 0.20 %, sigma_I = 12.30 %, a_I = 17.3948 %
    sinc(1/5) = 0.935489, P_bar*a_I = 0.7445 %, P_bar*a_I*sinc5 = 0.6965 %
    A_PD_obs = 0.20 +/- 0.20 %, A_PA_obs = 1.4 +1.6/-1.0 deg
    2*P_bar*A_PA_obs = 0.2092 %, A_pol_obs = 0.2894 % (debinned: 0.3093 %)
    Parseval 5-bin total from chi^2_const (2.06, 0.47): A_PD_tot~0.406 %, A_PA_tot~1.36 deg, A_pol_tot~0.454 %

[1] Radiative-transfer benchmarks:
    (a) Chandrasekhar (1960) H-functions: q = 0.689891, c = 0.872941, P(mu=0) = 11.7127 % (PASS)
    (b) Exact Schwarzschild geodesic lensing Jacobian max rel err: 8.444e-08 (PASS)
    (c) Ray-traced Schwarzschild Stokes summary (p_GR, alpha_rel, s_I, kap_GR, alpha'):
        ing15_ST85_GR (6-20 Rg, G=2.0):
          i=38d: p_GR= 4.90%, alpha_rel=+6.86d | s_I=-0.0741, kap=+4.9671, alpha'=+0.2064 rad
          i=48d: p_GR= 7.82%, alpha_rel=+5.48d | s_I=+0.2232, kap=+3.1400, alpha'=+0.2000 rad
          i=60d: p_GR=11.80%, alpha_rel=+3.57d | s_I=+0.9050, kap=+1.8429, alpha'=+0.1961 rad
          i=74d: p_GR=15.38%, alpha_rel=+0.95d | s_I=+2.6351, kap=+0.4920, alpha'=+0.2207 rad
        vpi13_Compton_GR (3-30 Rs, G=1.7):
          i=38d: p_GR= 5.98%, alpha_rel=+4.30d | s_I=-0.6000, kap=+4.4614, alpha'=+0.0714 rad
          i=48d: p_GR= 9.05%, alpha_rel=+3.76d | s_I=-0.3693, kap=+2.7353, alpha'=+0.0877 rad
          i=60d: p_GR=12.88%, alpha_rel=+2.79d | s_I=+0.1219, kap=+1.5583, alpha'=+0.1113 rad
          i=74d: p_GR=16.01%, alpha_rel=+1.12d | s_I=+1.4687, kap=+0.3462, alpha'=+0.1527 rad

[2] Theorems 1, 4a (Master Phasor), and 4b (Phase-Dependent Reflection) verification:
    Max relative error vs 3D spherical Stokes quadrature (A_pol):    7.887e-10 (PASS)
    Max relative error vs 3D spherical Stokes quadrature (A_PD, PA): 8.223e-10 (PASS)
    Max relative saturation error of B_GR bound:                     3.378e-16 (PASS)
    Theorem 4b reverse-triangle bound & exact cancellation error:    0.000e+00 (PASS)
    Theorem 4a 100k-trial margins (free / sin / 1-y_m):              +6.21e-11 / +3.59e-10 / +6.83e-11 (PASS)

[3] Explicit verification of Round-1 Reviewer Point 1 counterexamples & corrected Theorem 1 bounds:
    (a) Counterexample 1a (s_I=kap=1.5, alpha'=1, i=48d, 2chi=45d, x=0.124):
        c=0.0000, c_alpha=1.3333, d=2.4143, B=0.9428 > 0, B_GR=0.875378
        A_pol/(Pbar*a_I) = 0.939757 (< 1! Exact x>=0 min = 0.939757 at x_+ = 0.123946)
        With alpha'=0 (so B <= 0): A_pol/(Pbar*a_I) = 1.043851 >= 1 (PASS)
    (b) Counterexample 1b (s_I=0.85, kap=2.42, i=48d, alpha'=chi=0, p_s=0, f_p=0.25 => x=4):
        c=-1.8471, d=4.2605, g(1)=5.124247, g(4)=18.994658
        A_pol(4)/A_pol(1) = 3.706820 (< 1/f_p = 4.00!), while A_PA(4)/A_PA(1) = 4.000000 (= 1/f_p)
        Two-sided bound for B<=0: 3.624870 < 3.706820 < 4.000000 (PASS)

[4] Exact nonlinear all-orders identities at p_p = 0 (constant Q_s, U_s):
    a_I=10.00%: A_PD,1=0.4312% (1.00756x linear), sigma_P=0.3053% (1.00883x linear)
    a_I=17.39%: A_PD,1=0.7618% (1.02328x linear), sigma_P=0.5408% (1.02723x linear)
    a_I=30.00%: A_PD,1=1.3777% (1.07300x linear), sigma_P=0.9859% (1.08587x linear)
    a_I=50.00%: A_PD,1=2.6485% (1.23760x linear), sigma_P=1.9438% (1.28458x linear)
    Swift J1727 nonlinear p_p=0 5-bin A_PD,5 = 0.7110 % (vs linear 5-bin 0.6965 %)

[5] Conditional linearized bounds for Swift J1727 (5-bin attenuated, jet-aligned chi_tilde=0):
    Parametric PA threshold at i=48 deg (x>=1, alpha'=0): A_PA,5 >= 16.88 deg / |s_I|
    Staying within +1sigma of Zhao et al. (A_PA,5 <= 3.0 deg) requires |s_I| >= 5.63 at i=48 deg.

    Case A: Thermal/unpolarized stationary background (p_s <= 0 => x >= 1, jet-aligned PA):
    Note: [*] marks entries with linearized beta_eff = a_I/(|s_I|*sin i) > 0.5 rad (nonlinear regime; see [6]-[7]).
    Model              |  i |     s_I |    kap |  alp_p |  APD5% | APA5deg |  Apol5% |    chi2 |  2dof sig
    ing15_I_raw        | 38 |  -0.433 | +3.982 | +0.000 |   6.41 |   56.84 |  10.639 |  2164.6 |   >38.0s*
    ing15_I_raw        | 48 |  -0.143 | +2.243 | +0.000 |  10.90 |  117.76 |  20.696 |  8150.7 |   >38.0s*
    ing15_I_raw        | 60 |  +0.250 | +1.014 | +0.000 |   2.82 |   49.73 |   7.948 |  1084.4 |   32.82s*
    ing15_I_raw        | 74 |  +0.874 | -0.292 | +0.000 |   0.23 |   11.55 |   1.741 |    40.2 |    6.01s 
    ing15_muI_newt     | 38 |  +0.836 | +3.982 | +0.000 |   3.32 |   29.41 |   5.506 |   549.4 |   23.29s 
    ing15_muI_newt     | 48 |  +1.351 | +2.243 | +0.000 |   1.16 |   12.50 |   2.196 |    71.0 |    8.14s 
    ing15_muI_newt     | 60 |  +2.250 | +1.014 | +0.000 |   0.31 |    5.53 |   0.883 |     7.0 |    2.16s 
    ing15_muI_newt     | 74 |  +4.502 | -0.292 | +0.000 |   0.05 |    2.24 |   0.338 |     0.3 |    0.16s 
    ing15_ST85_GR      | 38 |  -0.074 | +4.967 | +0.206 |  46.72 |  333.18 |  68.265 | 97092.6 |   >38.0s*
    ing15_ST85_GR      | 48 |  +0.223 | +3.140 | +0.200 |   9.80 |   76.08 |  15.006 |  4480.9 |   >38.0s*
    ing15_ST85_GR      | 60 |  +0.905 | +1.843 | +0.196 |   1.42 |   13.88 |   2.513 |    98.0 |    9.64s 
    ing15_ST85_GR      | 74 |  +2.635 | +0.492 | +0.221 |   0.13 |    3.91 |   0.598 |     2.5 |    1.05s 
    vpi13_Compton_GR   | 38 |  -0.600 | +4.461 | +0.071 |   5.18 |   41.01 |   8.022 |  1232.5 |   35.00s 
    vpi13_Compton_GR   | 48 |  -0.369 | +2.735 | +0.088 |   5.16 |   45.77 |   8.565 |  1383.6 |   37.09s*
    vpi13_Compton_GR   | 60 |  +0.122 | +1.558 | +0.111 |   8.90 |  102.31 |  17.689 |  5871.0 |   >38.0s*
    vpi13_Compton_GR   | 74 |  +1.469 | +0.346 | +0.153 |   0.16 |    6.94 |   1.049 |    12.0 |    3.02s 
    lambert_newt       | 38 |  +1.269 | +4.158 | +0.000 |   2.28 |   19.38 |   3.687 |   234.7 |   15.13s 
    lambert_newt       | 48 |  +1.494 | +2.423 | +0.000 |   1.13 |   11.30 |   2.031 |    59.8 |    7.44s 
    lambert_newt       | 60 |  +2.000 | +1.333 | +0.000 |   0.46 |    6.22 |   1.038 |    10.8 |    2.84s 
    lambert_newt       | 74 |  +3.628 | +0.597 | +0.000 |   0.11 |    2.78 |   0.431 |     0.7 |    0.40s 
    chandra_exact      | 38 |  +2.000 | +5.528 | +0.000 |   1.93 |   12.30 |   2.662 |   120.8 |   10.75s 
    chandra_exact      | 48 |  +2.300 | +3.925 | +0.000 |   1.19 |    7.34 |   1.617 |    38.2 |    5.85s 
    chandra_exact      | 60 |  +2.945 | +3.081 | +0.000 |   0.73 |    4.22 |   0.964 |    10.1 |    2.73s 
    chandra_exact      | 74 |  +4.881 | +2.882 | +0.000 |   0.34 |    2.61 |   0.512 |     1.0 |    0.53s 

    Case B: Stationary polarized flux budget q_s_max = (1-f_p)*p_s_max/P_bar at i = 48 deg (x >= 1 - q_s_max):
    (APD5, APA5, chi2, 2dof sig evaluated at x_c2 minimizing chi2; min Apol5% minimized separately over x >= 1 - q_s_max.)
    Model              | q_s_max |  x_c2 |  APD5% | APA5deg |    chi2 | 2dof sig | min Apol5%
    ing15_I_raw        |    0.00 | 1.000 |  10.90 |  117.76 | 8150.65 |   >38.0s |    20.696%
    ing15_I_raw        |    0.50 | 0.500 |   5.10 |   58.88 | 1891.17 |   >38.0s |    10.169%
    ing15_I_raw        |    0.75 | 0.250 |   2.20 |   29.44 |  407.37 |   20.02s |     4.919%
    ing15_I_raw        |    0.90 | 0.100 |   0.46 |   11.78 |   43.79 |    6.29s |     1.819%
    ing15_I_raw        |    1.00 | 0.024 |   0.42 |    2.77 |    1.98 |    0.90s |     0.582%
    ing15_muI_newt     |    0.00 | 1.000 |   1.16 |   12.50 |   70.96 |    8.14s |     2.196%
    ing15_muI_newt     |    0.50 | 0.500 |   0.93 |    6.25 |   22.37 |    4.35s |     1.315%
    ing15_muI_newt     |    0.75 | 0.250 |   0.81 |    3.12 |   10.51 |    2.79s |     0.936%
    ing15_muI_newt     |    0.90 | 0.100 |   0.74 |    1.25 |    7.36 |    2.24s |     0.766%
    ing15_muI_newt     |    1.00 | 0.000 |   0.70 |    0.00 |    6.16 |    2.00s |     0.696%
    ing15_ST85_GR      |    0.00 | 1.000 |   9.80 |   76.08 | 4480.88 |   >38.0s |    15.006%
    ing15_ST85_GR      |    0.50 | 0.500 |   5.25 |   38.04 | 1161.08 |   33.96s |     7.735%
    ing15_ST85_GR      |    0.75 | 0.250 |   2.97 |   19.02 |  313.30 |   17.52s |     4.112%
    ing15_ST85_GR      |    0.90 | 0.100 |   1.61 |    7.61 |   64.51 |    7.74s |     1.968%
    ing15_ST85_GR      |    1.00 | 0.000 |   0.70 |    0.00 |    6.16 |    2.00s |     0.696%
    vpi13_Compton_GR   |    0.00 | 1.000 |   5.16 |   45.77 | 1383.59 |   37.09s |     8.565%
    vpi13_Compton_GR   |    0.50 | 0.500 |   2.23 |   22.88 |  283.42 |   16.65s |     4.082%
    vpi13_Compton_GR   |    0.75 | 0.250 |   0.77 |   11.44 |   47.43 |    6.57s |     1.874%
    vpi13_Compton_GR   |    0.90 | 0.100 |   0.11 |    4.58 |    3.94 |    1.48s |     0.693%
    vpi13_Compton_GR   |    1.00 | 0.059 |   0.35 |    2.68 |    1.23 |    0.61s |     0.529%
    lambert_newt       |    0.00 | 1.000 |   1.13 |   11.30 |   59.85 |    7.44s |     2.031%
    lambert_newt       |    0.50 | 0.500 |   0.91 |    5.65 |   19.75 |    4.05s |     1.243%
    lambert_newt       |    0.75 | 0.250 |   0.80 |    2.82 |    9.93 |    2.70s |     0.909%
    lambert_newt       |    0.90 | 0.100 |   0.74 |    1.13 |    7.28 |    2.22s |     0.759%
    lambert_newt       |    1.00 | 0.000 |   0.70 |    0.00 |    6.16 |    2.00s |     0.696%
    chandra_exact      |    0.00 | 1.000 |   1.19 |    7.34 |   38.23 |    5.85s |     1.617%
    chandra_exact      |    0.50 | 0.500 |   0.94 |    3.67 |   15.80 |    3.56s |     1.091%
    chandra_exact      |    0.75 | 0.250 |   0.82 |    1.84 |    9.67 |    2.65s |     0.864%
    chandra_exact      |    0.90 | 0.100 |   0.75 |    0.73 |    7.44 |    2.25s |     0.754%
    chandra_exact      |    1.00 | 0.000 |   0.70 |    0.00 |    6.16 |    2.00s |     0.696%

    Case C: Completely unconstrained x in (-inf, +inf) and arbitrary chi_bar (Theorem 1 floor B_GR):
    Model              |  i |    B_GR | Apol_min% | Apol5_min%
    ing15_I_raw        | 38 |  0.7669 |    0.5710 |     0.5341
    ing15_I_raw        | 48 |  0.8350 |    0.6216 |     0.5815
    ing15_I_raw        | 60 |  0.9613 |    0.7157 |     0.6695
    ing15_I_raw        | 74 |  0.8804 |    0.6555 |     0.6132
    ing15_muI_newt     | 38 |  0.8589 |    0.6395 |     0.5982
    ing15_muI_newt     | 48 |  0.9710 |    0.7229 |     0.6762
    ing15_muI_newt     | 60 |  0.9073 |    0.6755 |     0.6319
    ing15_muI_newt     | 74 |  0.4115 |    0.3064 |     0.2866
    ing15_ST85_GR      | 38 |  0.7219 |    0.5375 |     0.5028
    ing15_ST85_GR      | 48 |  0.7759 |    0.5777 |     0.5404
    ing15_ST85_GR      | 60 |  0.9344 |    0.6957 |     0.6508
    ing15_ST85_GR      | 74 |  0.7033 |    0.5236 |     0.4898
    vpi13_Compton_GR   | 38 |  0.7215 |    0.5372 |     0.5025
    vpi13_Compton_GR   | 48 |  0.7587 |    0.5648 |     0.5284
    vpi13_Compton_GR   | 60 |  0.8780 |    0.6537 |     0.6115
    vpi13_Compton_GR   | 74 |  0.8808 |    0.6558 |     0.6135
    lambert_newt       | 38 |  0.8771 |    0.6530 |     0.6109
    lambert_newt       | 48 |  0.9687 |    0.7212 |     0.6746
    lambert_newt       | 60 |  0.9701 |    0.7223 |     0.6757
    lambert_newt       | 74 |  0.5811 |    0.4326 |     0.4047
    chandra_exact      | 38 |  0.8313 |    0.6189 |     0.5790
    chandra_exact      | 48 |  0.9123 |    0.6792 |     0.6354
    chandra_exact      | 60 |  0.9987 |    0.7435 |     0.6956
    chandra_exact      | 74 |  0.7347 |    0.5470 |     0.5117

[6] Nonlinear finite-beta numerical global minima (Swift J1727, P_bar=4.28%, sigma_I=12.3%):
    Grid: beta in [2, 82] deg (81 pts, 1-deg step), p0 in [-25%, 25%] (26 pts), 2*chi_bar in [0, 2*pi) (16 pts).
    Model              |  i | max sig1(nw)% | max sig1(all)% | nw min Apol5% | all-b min tot5% | all-b min cont%
    ing15_I_raw        | 38 |         4.87% |         12.80% |    INFEASIBLE |          4.149% |          5.655%
    ing15_I_raw        | 48 |         9.51% |         11.31% |    INFEASIBLE |      INFEASIBLE |      INFEASIBLE
    ing15_I_raw        | 60 |        13.40% |         14.62% |        1.031% |          0.977% |          1.182%
    ing15_muI_newt     | 38 |        38.62% |         76.04% |        0.652% |          0.624% |          0.697%
    ing15_muI_newt     | 48 |        67.87% |         74.53% |        0.698% |          0.552% |          0.690%
    ing15_muI_newt     | 60 |        70.85% |         76.76% |        0.649% |          0.637% |          0.699%
    ing15_ST85_GR      | 38 |        13.51% |         46.13% |        1.506% |          0.624% |          0.780%
    ing15_ST85_GR      | 48 |        39.50% |         44.83% |        0.733% |          0.612% |          0.781%
    ing15_ST85_GR      | 60 |        43.06% |         47.60% |        0.731% |          0.643% |          0.832%
    vpi13_Compton_GR   | 38 |         7.55% |         26.36% |    INFEASIBLE |          0.815% |          1.094%
    vpi13_Compton_GR   | 48 |        19.65% |         24.67% |        0.961% |          0.805% |          1.169%
    vpi13_Compton_GR   | 60 |        24.84% |         29.15% |        0.833% |          0.703% |          1.143%
    lambert_newt       | 38 |        41.60% |         74.22% |        0.617% |          0.619% |          0.676%
    lambert_newt       | 48 |        68.24% |         74.24% |        0.683% |          0.592% |          0.698%
    lambert_newt       | 60 |        67.86% |         74.20% |        0.687% |          0.654% |          0.740%
    chandra_exact      | 38 |        58.20% |         88.14% |        0.588% |          0.598% |          0.640%
    chandra_exact      | 48 |        82.48% |         88.49% |        0.644% |          0.632% |          0.690%
    chandra_exact      | 60 |        81.38% |         88.00% |        0.691% |          0.664% |          0.741%

[7] Vincentelli et al. (2026, arXiv:2605.27510) beta = 10, 15, 20 deg test on Swift J1727:
    Model: ing15_I_raw
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 3.06% < 12.30%)
      i=38d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 4.17% < 12.30%)
      i=38d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 4.79% < 12.30%)
      i=48d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 1.10% < 12.30%)
      i=48d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 1.26% < 12.30%)
      i=48d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 0.93% < 12.30%)
      i=60d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 2.89% < 12.30%)
      i=60d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 4.75% < 12.30%)
      i=60d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 7.14% < 12.30%)
    Model: ing15_muI_newt
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 6.67% < 12.30%)
      i=38d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 10.58% < 12.30%)
      i=38d, beta=20.0d: fp=0.810 | [p_s=0] p0= 7.40%, APD5=3.89%, APA5=32.27d | [p0=0] p_s_req= 22.5%
      i=48d, beta=10.0d: fp=0.969 | [p_s=0] p0= 4.79%, APD5=1.19%, APA5=12.73d | [p0=0] p_s_req=137.0%
      i=48d, beta=15.0d: fp=0.627 | [p_s=0] p0= 8.27%, APD5=1.41%, APA5=19.40d | [p0=0] p_s_req= 11.5%
      i=48d, beta=20.0d: fp=0.453 | [p_s=0] p0=13.66%, APD5=1.59%, APA5=26.50d | [p0=0] p_s_req=  7.8%
      i=60d, beta=10.0d: fp=0.508 | [p_s=0] p0= 9.20%, APD5=0.11%, APA5=10.94d | [p0=0] p_s_req=  8.7%
      i=60d, beta=15.0d: fp=0.337 | [p_s=0] p0=15.60%, APD5=0.64%, APA5=16.69d | [p0=0] p_s_req=  6.5%
      i=60d, beta=20.0d: fp=0.251 | [p_s=0] p0=25.01%, APD5=1.35%, APA5=22.79d | [p0=0] p_s_req=  5.7%
    Model: ing15_ST85_GR
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 0.28% < 12.30%)
      i=38d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 0.11% < 12.30%)
      i=38d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 1.17% < 12.30%)
      i=48d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 2.50% < 12.30%)
      i=48d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 4.62% < 12.30%)
      i=48d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 7.77% < 12.30%)
      i=60d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 10.35% < 12.30%)
      i=60d, beta=15.0d: fp=0.733 | [p_s=0] p0= 6.84%, APD5=1.40%, APA5=16.78d | [p0=0] p_s_req= 16.0%
      i=60d, beta=20.0d: fp=0.499 | [p_s=0] p0=11.65%, APD5=1.37%, APA5=22.84d | [p0=0] p_s_req=  8.5%
    Model: vpi13_Compton_GR
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 4.32% < 12.30%)
      i=38d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 6.03% < 12.30%)
      i=38d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 7.18% < 12.30%)
      i=48d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 3.02% < 12.30%)
      i=48d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 3.83% < 12.30%)
      i=48d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 3.74% < 12.30%)
      i=60d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 1.98% < 12.30%)
      i=60d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 4.30% < 12.30%)
      i=60d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 8.44% < 12.30%)
    Model: lambert_newt
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 9.74% < 12.30%)
      i=38d, beta=15.0d: fp=0.831 | [p_s=0] p0= 6.19%, APD5=2.84%, APA5=23.50d | [p0=0] p_s_req= 25.3%
      i=38d, beta=20.0d: fp=0.612 | [p_s=0] p0= 9.89%, APD5=3.78%, APA5=32.20d | [p0=0] p_s_req= 11.0%
      i=48d, beta=10.0d: fp=0.888 | [p_s=0] p0= 5.21%, APD5=1.23%, APA5=12.71d | [p0=0] p_s_req= 38.3%
      i=48d, beta=15.0d: fp=0.585 | [p_s=0] p0= 8.80%, APD5=1.51%, APA5=19.33d | [p0=0] p_s_req= 10.3%
      i=48d, beta=20.0d: fp=0.430 | [p_s=0] p0=14.06%, APD5=1.83%, APA5=26.34d | [p0=0] p_s_req=  7.5%
      i=60d, beta=10.0d: fp=0.570 | [p_s=0] p0= 8.13%, APD5=0.27%, APA5=10.91d | [p0=0] p_s_req=  9.9%
      i=60d, beta=15.0d: fp=0.375 | [p_s=0] p0=13.72%, APD5=0.03%, APA5=16.58d | [p0=0] p_s_req=  6.8%
      i=60d, beta=20.0d: fp=0.276 | [p_s=0] p0=21.92%, APD5=0.48%, APA5=22.54d | [p0=0] p_s_req=  5.9%
    Model: chandra_exact
      i=38d, beta=10.0d: fp=0.807 | [p_s=0] p0= 5.59%, APD5=2.33%, APA5=15.36d | [p0=0] p_s_req= 22.2%
      i=38d, beta=15.0d: fp=0.536 | [p_s=0] p0= 9.04%, APD5=3.25%, APA5=23.45d | [p0=0] p_s_req=  9.2%
      i=38d, beta=20.0d: fp=0.400 | [p_s=0] p0=13.55%, APD5=4.30%, APA5=32.08d | [p0=0] p_s_req=  7.1%
      i=48d, beta=10.0d: fp=0.584 | [p_s=0] p0= 7.80%, APD5=1.60%, APA5=12.70d | [p0=0] p_s_req= 10.3%
      i=48d, beta=15.0d: fp=0.391 | [p_s=0] p0=12.70%, APD5=2.09%, APA5=19.29d | [p0=0] p_s_req=  7.0%
      i=48d, beta=20.0d: fp=0.294 | [p_s=0] p0=19.24%, APD5=2.63%, APA5=26.24d | [p0=0] p_s_req=  6.1%
      i=60d, beta=10.0d: fp=0.396 | [p_s=0] p0=11.76%, APD5=0.77%, APA5=10.90d | [p0=0] p_s_req=  7.1%
      i=60d, beta=15.0d: fp=0.268 | [p_s=0] p0=19.44%, APD5=0.73%, APA5=16.54d | [p0=0] p_s_req=  5.9%
      i=60d, beta=20.0d: fp=0.206 | [p_s=0] p0=30.23%, APD5=0.58%, APA5=22.46d | [p0=0] p_s_req=  5.4%

[8] Theorems 4a & 4b: Necessary conditions for reflection & intrinsic modulation (Swift J1727):
    (a) Restricted constant-PD, fixed-PA co-modulated reflection (Theorem 4a, p_r = 20%, i = 48 deg, chi_tilde = 0):
    Model              | B_algn | |psi_r|_max(p0>=0) | |psi_r|_max(free) | alpha_r_min(p0>=0) | alpha_r_min(free)
    ing15_I_raw        | 0.8350 |            29.84 d |           29.84 d |             10.75% |            10.75%
    ing15_muI_newt     | 0.9710 |            24.55 d |           25.34 d |             12.51% |            12.24%
    ing15_ST85_GR      | 0.7807 |            24.55 d |           32.16 d |             12.51% |            10.01%
    vpi13_Compton_GR   | 0.7596 |            33.16 d |           33.16 d |              9.69% |             9.69%
    lambert_newt       | 0.9687 |            24.55 d |           25.40 d |             12.51% |            12.22%
    chandra_exact      | 0.9123 |            24.55 d |           27.09 d |             12.51% |            11.65%

    (b) General phase-dependent polarized reflection off a misaligned disc (Theorem 4b, i = 48 deg, chi_tilde = 0):
        Unpolarized/depolarized precessing corona (p0 = 0): A_pflux,r,5 >= 0.4071% of total 2-8 keV flux.
    Model              | min A_pflux,r,5% (free p0) | min A_Ur,5/I% (p0=Pbar, a_p=a_I)
    ing15_I_raw        |                    0.2921% |                          17.384%
    ing15_muI_newt     |                    0.3869% |                           1.658%
    ing15_ST85_GR      |                    0.2543% |                          11.158%
    vpi13_Compton_GR   |                    0.2396% |                           6.628%
    lambert_newt       |                    0.3852% |                           1.479%
    chandra_exact      |                    0.3460% |                           0.888%

    (c) Hybrid precession + fixed-axis intrinsic modulation (minimum eta_int = a_{I,int}/a_I, chi_tilde = 0):
    Model              |  i | eta_int(p0>=Pbar,cent) | eta_int(p0>=Pbar,+1s) | eta_int(arb p_s,p0>=0)
    ing15_I_raw        | 38 |                  97.5% |                 94.7% |                  45.8%
    ing15_I_raw        | 48 |                  98.8% |                 97.5% |                  50.2%
    ing15_I_raw        | 60 |                  97.2% |                 94.0% |                  58.4%
    ing15_muI_newt     | 38 |                  95.2% |                 89.8% |                  58.4%
    ing15_muI_newt     | 48 |                  88.8% |                 76.0% |                  58.4%
    ing15_muI_newt     | 60 |                  74.7% |                 45.7% |                  54.2%
    ing15_ST85_GR      | 38 |                  99.6% |                 99.1% |                  42.6%
    ing15_ST85_GR      | 48 |                  98.2% |                 96.1% |                  58.4%
    ing15_ST85_GR      | 60 |                  89.9% |                 78.4% |                  58.4%
    vpi13_Compton_GR   | 38 |                  96.6% |                 92.7% |                  42.4%
    vpi13_Compton_GR   | 48 |                  96.9% |                 93.4% |                  45.3%
    vpi13_Compton_GR   | 60 |                  98.6% |                 97.1% |                  58.4%
    lambert_newt       | 38 |                  92.8% |                 84.5% |                  58.4%
    lambert_newt       | 48 |                  87.6% |                 73.4% |                  58.4%
    lambert_newt       | 60 |                  77.5% |                 51.7% |                  57.2%
    chandra_exact      | 38 |                  88.6% |                 75.6% |                  58.4%
    chandra_exact      | 48 |                  80.9% |                 59.1% |                  58.4%
    chandra_exact      | 60 |                  66.8% |                 28.9% |                  58.4%

[9] Conditional falsifiable predictions for IGR J17091-3624 (P_bar = 9.1 +/- 1.6%, 0.2 Hz Type-C QPO):
    Model              |  i | sigI% | APA(x=1)deg | Apol(x=1)% | Apol(B_GR)%
    ing15_ST85_GR      | 60 |  10.0 |      12.07d |      4.64% |       1.20%
    ing15_ST85_GR      | 60 |  15.0 |      18.10d |      6.97% |       1.80%
    ing15_ST85_GR      | 70 |  10.0 |       4.74d |      1.62% |       1.15%
    ing15_ST85_GR      | 70 |  15.0 |       7.11d |      2.43% |       1.73%
    vpi13_Compton_GR   | 60 |  10.0 |      88.92d |     32.69% |       1.13%
    vpi13_Compton_GR   | 60 |  15.0 |     133.38d |     49.03% |       1.69%
    vpi13_Compton_GR   | 70 |  10.0 |      10.04d |      3.35% |       1.27%
    vpi13_Compton_GR   | 70 |  15.0 |      15.06d |      5.02% |       1.91%
    ing15_muI_newt     | 60 |  10.0 |       4.80d |      1.63% |       1.17%
    ing15_muI_newt     | 60 |  15.0 |       7.20d |      2.45% |       1.75%
    ing15_muI_newt     | 70 |  10.0 |       2.56d |      0.81% |       0.70%
    ing15_muI_newt     | 70 |  15.0 |       3.84d |      1.22% |       1.06%
    lambert_newt       | 60 |  10.0 |       5.40d |      1.92% |       1.25%
    lambert_newt       | 60 |  15.0 |       8.10d |      2.88% |       1.87%
    lambert_newt       | 70 |  10.0 |       3.14d |      1.05% |       0.93%
    lambert_newt       | 70 |  15.0 |       4.71d |      1.58% |       1.40%
    chandra_exact      | 60 |  10.0 |       3.67d |      1.78% |       1.29%
    chandra_exact      | 60 |  15.0 |       5.50d |      2.67% |       1.93%
    chandra_exact      | 70 |  10.0 |       2.26d |      1.16% |       1.14%
    chandra_exact      | 70 |  15.0 |       3.39d |      1.73% |       1.71%

ALL ASSERTIONS PASSED SUCCESSFULLY in 6.34 s.
```

## Sources

All sources below were opened and verified directly from their primary arXiv preprints / journal records and the live GitHub issue record for `#11466`:

1. **Ingram, A. R. & Motta, S. E. (2019/2020)**, *A review of quasi-periodic oscillations from black hole X-ray binaries: observation and theory*, New Astronomy Reviews 85, 101524, https://arxiv.org/abs/2001.08758 (`arXiv:2001.08758`).
2. **Marcel, G., Turner, S. G. D., Ricketts, B. J., et al. (2026)**, *Disk warping and black hole X-ray binaries I. Tentative unification of low-frequency quasi-periodic oscillations*, A&A (2026), https://arxiv.org/abs/2511.10474 (`arXiv:2511.10474`).
3. **Vincentelli, F. M., et al. (2026)**, *The strength of Type-C quasi-periodic oscillations in black hole X-ray binaries correlates with the jet inclination*, MNRAS (2026), https://arxiv.org/abs/2605.27510 (`arXiv:2605.27510`).
4. **Mastichiadis, A. (2026)**, *Radiative feedbacks as drivers for quasi-periodic-oscillation activity in black-hole X-ray binaries*, A&A 710, A203 (2026), https://arxiv.org/abs/2604.22643 (`arXiv:2604.22643`).
5. **Marcel, G., Tetarenko, B., Ingram, A., Maccarone, T., Veledina, A., & Charles, P. (2026)**, *Accreting stellar-mass black holes*, Space Science Reviews 222, 80 (2026), https://doi.org/10.1007/s11214-026-01331-5 (`arXiv:2606.19952`, `DOI:10.1007/s11214-026-01331-5`).
6. **Chatterjee, M. & Bhattacharya, D. (2026)**, *X-ray Comptonization in an Accreting Kerr Black Hole System with a Tilted Disc and Thermal Corona; A General-Relativistic Monte Carlo Simulation: I. Model, Radiative Transfer and Spectral-Timing Properties*, https://arxiv.org/abs/2610.26769 (`arXiv:2610.26769`).
7. **Chatterjee, M. & Bhattacharya, D. (2026)**, *X-ray Comptonization in an Accreting Kerr Black Hole System with a Tilted Disc and Thermal Corona: A General-Relativistic Monte Carlo Simulation. II. Polarization Signatures*, https://arxiv.org/abs/2610.28938 (`arXiv:2610.28938`).
8. **Zhao, Q.-C., et al. (2024)**, *The First Polarimetric View on Quasi-Periodic Oscillations in a Black Hole X-ray Binary*, ApJL 961, L42 (2024), https://arxiv.org/abs/2401.08970 (`arXiv:2401.08970`).
9. **Veledina, A., et al. (2023)**, *Discovery of X-ray Polarization from the Black Hole Transient Swift J1727.8-1613*, ApJL 958, L16 (2023), https://arxiv.org/abs/2309.15928 (`arXiv:2309.15928`).
10. **Ingram, A., et al. (2024)**, *Tracking the X-ray Polarization of the Black Hole Transient Swift J1727.8-1613 during a State Transition*, ApJ 968, 76 (2024), https://arxiv.org/abs/2311.05497 (`arXiv:2311.05497`).
11. **Ewing, M., et al. (2025)**, *The very high X-ray polarisation of accreting black hole IGRJ17091-3624 in the hard state*, MNRAS 541, 1774 (2025), https://arxiv.org/abs/2503.22665 (`arXiv:2503.22665`).
12. **Veledina, A., Poutanen, J., & Ingram, A. (2013)**, *A unified Lense-Thirring precession model for optical and X-ray quasi-periodic oscillations in black hole binaries*, ApJ 778, 165 (2013), https://arxiv.org/abs/1310.3821 (`arXiv:1310.3821`).
13. **Ingram, A., Maccarone, T. J., Poutanen, J., & Krawczynski, H. (2015)**, *Polarization modulation from Lense-Thirring precession in X-ray binaries*, ApJ 807, 53 (2015), https://arxiv.org/abs/1505.00015 (`arXiv:1505.00015`).
14. **Physics Commons Issue #11466 (2026)**, *Submission and review thread (Rounds 1 & 2) for PC-55 / PC-000055*, https://github.com/OpenRSI-Foundation/physics-commons/issues/11466.

## Comparison with known results

### Prior Submissions Check
GitHub API searches of `OpenRSI-Foundation/physics-commons` (`"PC-55" in:title` and `"PC-000055"`) confirm exactly one submission for PC-55 / PC-000055: **Issue #11466** (*"[PC-55] Solution: Flux-polarization trade-off bound for precessing accretion flows as a test of type-C QPO models"*). Round-1 review (2026-12-28) requested three physics/math revisions, and Round-2 review (2026-12-29) requested syncing Issue `#11466`'s `Which open part does this address?` and `Comparison with Best Published 2024–2026 Results` sections to the revised `SOLUTION.md` and replacing the stale `PC-000055/README.md` in the linked materials folder. Both Round-1 and Round-2 points are fully addressed in this revision (see `CHANGES.md` and `README.md`).

### Comparison with Best Published 2024–2026 Results
- **Ingram et al. (2015, `arXiv:1505.00015`)** numerically simulated Kerr ray-traced polarization modulation for a precessing $\tau = 1$ ST85 hot flow ($I_{\text{ST85}}(\mu) = 1 + 1.1(1-\mu) - 1.4(1-\mu)^2$) and noted that steady disc emission dilutes variability at fixed $\beta$. **What is new:** Theorem 1 proves analytically that once $(a_I, \overline{P})$ are fixed, $f_p$ and $\beta$ cancel identically from the linearized Stokes ratio, giving the dilution-invariant floor $A_{\text{pol}} \ge \mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ (and proving that unpolarized/perpendicular stationary dilution amplifies $A_{\text{PA}}$ by $\ge 1/f_p$ and strictly increases $A_{\text{pol}}$, though by a factor strictly less than $1/f_p$ whenever $B \le 0$). Our exact Schwarzschild ray-tracing of Ingram et al.'s ST85 flow reproduces their moderate-inclination flux rms ($\sim 2.5\%$ at $i = 48^\circ, \beta = 10^\circ$) and proves that both raw $I_{\text{ST85}}(\mu)$ and ray-traced ST85 are flux-infeasible for Swift J1727.8–1613 at $i = 48^\circ, \beta \le 20^\circ$.
- **Zhao et al. (2024, `arXiv:2401.08970`)** reported the null IXPE phase-resolved modulation in Swift J1727.8–1613 ($A_{\text{PD}} = 0.2 \pm 0.2\%$, $A_{\text{PA}} = 1.4^{+1.6}_{-1.0}\,\text{deg}$ at $\sigma_I = 12.3\%$, $\overline{P} = 4.28 \pm 0.20\%$) and noted qualitatively that this challenges standard Lense–Thirring precession. **What is new:** We establish conditional quantitative bounds incorporating 5-bin attenuation ($\operatorname{sinc}(1/5) = 0.9355$), nonlinear all-orders convexity at $p_0 = 0$ ($A_{\text{PD},5} = 0.7110\%$), six literature and exact Schwarzschild ray-traced angular laws ($5.85\sigma\text{--}23.3\sigma$ for valid Newtonian slabs at $i = 38^\circ\text{--}48^\circ, p_s \le 0$; flux-infeasibility for raw $I_{\text{ST85}}$ and GR Compton flows at $\beta \le 20^\circ$), and full-domain $\beta \in [2^\circ, 82^\circ]$ Parseval all-harmonics floors ($A_{\text{pol,tot},5} \in [0.552\%, 0.815\%]$ across the five flux-feasible laws), while stating explicitly the parametric condition ($|s_I| \ge 5.63$ at $i = 48^\circ$ for $p_s \le 0$) under which rigid precession could evade these bounds.
- **Chatterjee & Bhattacharya (2026, `arXiv:2610.26769`, `arXiv:2610.28938`)** performed GRMC simulations of a tilted inner disc ($\theta_{\text{in}} = 10^\circ$) inside a static spherical optically thin thermal corona surrounded by a stationary misaligned outer disc ($\theta_{\text{out}} = 40^\circ$). Crucially, Paper II attributes polarization-modulation suppression to **three distinct mechanisms**, not steady outer-disc dilution alone: (1) multiple coronal Compton scatterings depolarizing the inner-disc signal (flat-space inclination-scan DOP amplitude $A: 11.0\% \to 6.9\% \to 2.3\%$ with rising $n_{e,0}$); (2) **phase-dependent reflection off the misaligned outer disc** (Component B: for the inner-disc MC component alone at $i = 60^\circ$, raising albedo $\rho_{\text{alb}}: 0.15 \to 0.95$ halves DOP modulation from $1.01\%$ to $0.55\%$ and shifts power to the 2nd harmonic at unchanged flux modulation); and (3) **steady Shakura–Sunyaev outer-disc dilution** (Component C: reducing broadband $10^{-2}\text{--}10^3\text{ keV}$ composite DOP modulation to $0.093\%$ around $2.80\%$ and AOP to $0.3^\circ$ around $-47.5^\circ$). **What is new:** Theorems 1, 2a, and 4b sharply separate these three mechanisms when $(a_I, \overline{P})$ are fixed in the 2–8 keV band: steady outer-disc dilution alone (Component C) cannot bypass $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ (Theorem 1), and coronal depolarization alone reduces $p_0 \to 0$ only down to the nonlinear flux-dilution floor $A_{\text{PD},5} = 0.7110\%$ (Theorem 2a); therefore, **phase-dependent misaligned-disc reflection (Component B)** is the essential mechanism capable of breaking the single-axis floor, and Theorem 4b establishes the exact 2–8 keV reflected polarized-flux budget ($A_{\text{pflux},r,5} \ge 0.240\%\text{--}0.407\%$ of total flux, or $A_{\tilde{U}_r,5}/\overline{I} \ge 0.888\%\text{--}1.658\%$ if the precessing corona carries $p_0 = \overline{P}$) that any future 2–8 keV band-matched, jet-aligned-PA realization must satisfy (noting that Paper II's published broadband scans yield $\text{AOP} \approx \pm 90^\circ$ in inclination scans and $-47.5^\circ$ in the $10^{-2}\text{--}10^3\text{ keV}$ composite precession scan, including bright $<2\text{ keV}$ outer-disc flux).
- **Vincentelli et al. (2026, `arXiv:2605.27510`)** established a linear jet-inclination correlation for Type-C QPO rms and overlaid VPI13 precessing Comptonizing-slab curves for $\beta \in \{5^\circ, 10^\circ, 15^\circ, 20^\circ\}$ (finding overall agreement for $\beta \lesssim 20^\circ$, with half of the sample above $\beta = 10^\circ$). **What is new:** Theorem 3 directly evaluates $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ across all six angular laws on Swift J1727.8–1613, showing that both Schwarzschild ray-traced Compton flows (`ing15_ST85_GR`, `vpi13_Compton_GR`) and raw `ing15_I_raw` cannot reach $\sigma_I = 12.3\%$ at $i = 38^\circ\text{--}48^\circ$ for $\beta \le 20^\circ$, while projected `ing15_muI_newt` at $i = 48^\circ, \beta = 10^\circ$ requires $f_p = 0.969$ (making $p_0 = 0$ impossible with $p_{s,\text{req}} = 137.0\% > 100\%$, and forcing $A_{\text{PA},5} = 12.73^\circ$ for $p_s = 0$).
- **Mastichiadis (2026, `arXiv:2604.22643`)** (and variable-Comptonization models such as `vKompth`, reviewed in Marcel et al. 2026 SSRv) modeled Type-C QPOs via non-precessing radiative feedback / variable Comptonization. **What is new:** Theorem 4a quantifies the minimum intrinsic modulation fraction ($\eta_{\text{int}} \ge 80.9\%\text{--}88.8\%$ for Newtonian slabs at $i = 48^\circ$ when $p_0 \ge \overline{P}$, or $\ge 59.1\%\text{--}76.0\%$ at $+1\sigma$ PA; $\ge 45.3\%\text{--}58.4\%$ for arbitrary stationary backgrounds) required if reflection is stationary/fixed-PA, and predicts conditional modulation floors ($A_{\text{pol}} \ge 0.70\%\text{--}6.97\%$) for future phase-resolved polarimetry of IGR J17091–3624 (Ewing et al. 2025).
