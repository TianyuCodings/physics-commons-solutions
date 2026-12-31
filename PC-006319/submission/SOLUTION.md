## Result

We investigate when sling (caustic) trajectory crossings make an appreciable contribution to the contact inward radial relative speed $S_{-\parallel}^p(R) = \frac{1}{2}\langle |w_r|\rangle$ of settling warm-cloud droplets ($r_1, r_2 \in [10, 40]\,\mu\mathrm{m}$, $\epsilon \in [10, 1000]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $Re_\lambda \in [400, 10^4]$), separating slings from ordinary smooth local shear, differential gravitational settling, and gravity-enhanced *non-caustic* smooth differential acceleration.

Our contribution separates strictly into two tiers:
1. **Part 1 — Three Proved Mathematical Theorems (Zero Fitted Parameters):** deductive kinematic and asymptotic results governing the four-way decomposition, the corrected fast-settling smooth baseline, the fast-settling 2D caustic action, and the localized strain-sheet gravitational cutoff.
2. **Part 2 — Band-Audited *Untested Model Estimates* for the Warm-Rain Settling Sling Share:** combining Theorems 1–3 with a fully audited closure calibrated to six indirect/non-settling DNS benchmarks. **Crucial caveat:** An exhaustive check of 21 opened primary DNS, theoretical, and experimental papers confirms that **no published DNS or experimental dataset directly measures the isolated sling share $f_{\mathrm{sling}} \equiv \Delta S_{-\parallel}^{\mathrm{sling}} / S_{-\parallel}^{\mathrm{total}}$ of the contact inward relative speed for settling droplets**, and the six comparisons in `verify.py` test other quantities (acceleration variances, strain timescales, total $S_{-\parallel}^p$, non-settling 1D sling rates, moderate-gravity single-particle blowup ratios, and non-settling/total collision kernels). Accordingly, **all settling sling-share numbers and regime boundaries in Part 2 are explicitly labeled as untested model estimates**, and we distinguish strictly between conclusions that hold across the **entire low–high parameter band** and windows that hold **only for particular parameter choices**.

---

### 1. Proved Mathematical Theorems (Zero Fitted Parameters)

1. **Theorem 1 (Four-Way Contact-Speed Decomposition, Axisymmetric Spherical Flux Integral, Exact $k_3=0$ Correction to Fouxon et al. 2022, & Universal Strain-Timescale Ratios):**
   - From point-particle Stokes drag with gravity, the contact radial relative velocity $w_r = \bm w\cdot\hat{\bm r}$ decomposes identically into four channels: (i) smooth local shear, (ii) differential gravitational settling $-\Delta W\cos\theta$ ($\Delta W = |\tau_1-\tau_2|g$), (iii) *non-caustic* smooth differential acceleration (nonzero only for $r_1\neq r_2$, enhanced by gravity via crossing trajectories without trajectory crossings), and (iv) true sling/caustic multivalued branches.
   - For any axisymmetric smooth Gaussian fluctuation $\bm w_{\mathrm{sm}} \sim \mathcal N(\bm 0, \mathrm{diag}(\sigma_\perp^2, \sigma_\perp^2, \sigma_\parallel^2))$ plus vertical settling $-\Delta W\hat{\bm e}_3$ under uniform angular contact distribution, the exact non-sling inward flux speed is given by a closed-form 1D polar integral (with an exact closed-form isotropic special case verified to $4.44\times 10^{-16}$ and an exact oblate closed form verified to $0.00\times 10^0$), and the conditional-measure partition over smooth vs. folded contact pairs yields the exact sling-excess identity $\Delta S_{-\parallel}^{\mathrm{sling}} = p_{\mathrm{sl}}(S_{-\parallel}^{\mathrm{pair\mid sl}} - S_{-\parallel}^{\mathrm{non\text{-}sl}})$, which automatically encodes both differential-settling masking and smooth-acceleration masking.
   - **Exact Correction to Fouxon, Lee & Lee (2022, *Phys. Rev. Fluids* 7, 124301, Eq. 70 & Appendix `gradients`):** From the exact $k_3=0$ Fourier projection of the 3D isotropic incompressible velocity-gradient spectral tensor $\Phi_{A_{ij}A_{kl}}(\bm k) = k_j k_l \frac{E(k)}{4\pi k^2}(\delta_{ik}-k_ik_k/k^2)$ (standard normalization $\int_0^\infty E(k)\,dk = \frac{1}{2}\langle u_i u_i\rangle$), all vertical-derivative white-noise entries vanish identically ($\kappa_{i3kl} = \kappa_{ijk3} \equiv 0$), **but** the horizontal gradients of vertical velocity do *not* vanish:
     $$\kappa_{zxzx} = \kappa_{zyzy} = \frac{4 c_0 Fr}{\tau} = 4\,\kappa_{xxxx} \neq 0, \qquad c_0 \equiv \frac{\pi\nu^{1/4}\int_0^\infty k E(k)\,dk}{8\epsilon^{3/4}}.$$
     While $\nabla_\perp v_z$ drops out of Lyapunov exponents and clustering because $\nabla\bm v$ is block lower-triangular, it enters $w_r = \hat{\bm r}\cdot(\nabla\bm v)\cdot\bm r$ directly, replacing $\sin^2\theta$ in Fouxon et al. (2022) Eq. (70) by $\sin\theta\sqrt{1+3\cos^2\theta}$. This boosts the spherically averaged fast-settling smooth contact speed by the exact factor $I_{\mathrm{exact}}/I_{\mathrm{Foux}} = \frac{3}{2}\int_0^1\sqrt{(1-\mu^2)(1+3\mu^2)}\,d\mu = \mathbf{1.526209}$ ($+52.62\%$), shifts the peak contact speed from the equator to mid-latitude bands at $\theta_* = \arccos(1/\sqrt{3}) = \mathbf{54.74^\circ}$ ($f/I = 1.1349$ vs. equator $0.9828$, directly visible in Ireland et al. 2016 Fig. 11 at $St=3$), fixes the orthonormal quadrupole spherical-harmonic ratio from Fouxon's $-0.44721$ to $C_2^0/C_0^0 = \mathbf{-0.10687}$ (Ireland et al. 2016 Fig. 12a DNS at $St=3, Fr=0.052$: $-0.100$), and predicts a nonzero negative hexadecapole ratio $C_4^0/C_0^0 = \mathbf{-0.13420}$ vs. Fouxon's exact $0$ (Ireland et al. 2016 Fig. 12b DNS at $St=3$: $-0.065$ to $-0.085$).
   - The same $k_3=0$ projection proves the exact universal Eulerian-sweeping strain-timescale ratios
     $$L^{(3)}_{\mathcal S_{33}\mathcal S_{33}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{33}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{11}} : L^{(3)}_{\mathcal S_{12}\mathcal S_{12}} : L^{(3)}_{\mathcal S_{13}\mathcal S_{13}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{22}} = 0 : 0 : 1 : \tfrac{4}{3} : \tfrac{4}{3} : 2, \qquad \frac{L^{(3)}_{SS}}{\eta} = 8 c_0,$$
     and reduces the bidisperse linear-filter crossing-trajectories double integral for $\langle w_{\mathrm{acc},k}^2\rangle$ identically to a single 1D integral, matching all 14 $St\in[0.05, 3.0]$ horizontal and vertical acceleration variances of Ireland et al. (2016) at $Fr=0.052$ to $5.7\%$ MAE with zero free parameters.

2. **Theorem 2 (Exact 3D-to-2D Fast-Settling Caustic Reduction & Exact 2D Instanton Action $S_{\mathrm{2D}} = \frac{1}{3}$):**
   - Because $\kappa_{i3k3} \equiv 0$, the nonlinear 3D matrix Riccati equation $\tau(\dot{\bm P}+\bm P^2)=\bm A-\bm P$ becomes **strictly block lower-triangular** at leading order in the fast-settling white-noise limit ($Sv \gg 1$, $St^2/Fr \gg 1$), decoupling 3D caustics identically into the 2D incompressible horizontal Riccati system for $\tilde{\bm P}_\perp = \tau\bm P_\perp$ driven by traceless 2D white noise of exact intensity $D_{\mathrm{2D}} = c_0 Fr$ (independent of $St$).
   - By Freidlin–Wentzell variational analysis (combined with Cauchy–Schwarz on the radial strain forcing and positivity of the stabilizing $+2\zeta^2$ vorticity term), the unique minimum instanton action of the full 4-variable horizontal system $(\kappa, x, y, \zeta)$ lies on the zero-vorticity, fixed-angle invariant submanifold $\zeta = y = 0$ and equals **$S_{\mathrm{2D}} = \frac{1}{3}$** (cubic potential barrier $\Delta U = \frac{1}{6}$), while $SO(2)$ rotational symmetry produces a $D_{\mathrm{2D}}^{-1/2}$ Goldstone prefactor enhancement over the 1D Wilkinson–Mehlig Airy rate $J_{\mathrm{1D}}(D_{\mathrm{2D}})$:
     $$J_{\mathrm{2D}}\tau = \Phi_{\mathrm{2D}}(c_0 Fr) \;\sim\; C_{\mathrm{rot}}\,(c_0 Fr)^{-1/2}\,J_{\mathrm{1D}}(c_0 Fr) \;\sim\; \frac{C_{\mathrm{rot}}}{2\pi\sqrt{c_0 Fr}}\exp\!\left(-\frac{1}{3 c_0 Fr}\right) \qquad (c_0 Fr \ll 1),$$
     with $C_{\mathrm{rot}} \approx 0.76$ and measured action $S_{\mathrm{2D}} = 0.3452$ confirmed by positive-determinant QR-stabilized SDE integration. Thus $J_{\mathrm{2D}}\tau_\eta = \Phi_{\mathrm{2D}}(c_0 Fr)/St$ explains both the large-$St$ gravity suppression plateau at $Fr = 0.4$ in Falkovich & Pumir (2007) and the exponential shutdown of large-$St$ caustics for $Fr \lesssim 0.05$ in Ireland et al. (2016) and Bec et al. (2014).

3. **Theorem 3 (Tilted Localized Viscous Strain-Sheet Gravitational Cutoff, Exact Ballistic No-Caustic Theorem, & Equatorial Orientation-Cone Selection):**
   - For a localized viscous straining sheet of compressive rate $-|a|$, viscous thickness $\ell_s(|a|) = c_\ell\sqrt{\nu/|a|}$, and sheet normal $\hat{\bm n}$ at polar angle $\psi$ to $\hat{\bm e}_g$, the normal droplet trajectory and Jacobian ODEs depend solely on $\alpha = |a|\tau$ and $\beta_\psi = F_p\cos^2\psi / c_\ell^2$, where $F_p \equiv \tau^3 g^2/\nu = St\,Sv^2 \propto r^6$ is independent of $\epsilon$.
   - **Exact Ballistic No-Caustic Theorem ($\alpha\to\infty$):** For any localized odd inflow profile $\phi(\xi)$ with $\phi(\pm\infty)=0$, $\phi(\xi)\ge 0$ for $\xi\ge 0$, and integrable attractive potential $V(\xi) = \beta_\psi^{-1}\int_{-\infty}^\xi\phi(\eta)\,d\eta \le 0$ (e.g., $\phi(\xi)=\xi e^{-\xi^2/2}$), rescaling time to $u = \sqrt{\alpha\beta_\psi}\,s$ eliminates $\alpha$ identically as $\alpha\to\infty$, yielding $\xi'' = -\beta_\psi^{-1}\phi(\xi)$ whose unique Wronskian Jacobian solution for upstream-arriving droplets is **$J(u) \equiv \xi'(u) = \sqrt{1 - 2V(\xi(u))} \ge 1 > 0$ for all $u \in \mathbb R$**. Thus ballistic transit at arbitrarily intense strain $|a|\tau\to\infty$ can *never* form a caustic.
   - **Bounded Caustic Island & Equatorial Cone:** Including finite-$\alpha$ Stokes drag for the Gaussian sheet $\phi(\xi)=\xi e^{-\xi^2/2}$, upstream caustics exist only inside a bounded interval $\alpha \in [\alpha_{\min}(\beta_\psi), \alpha_{\max}(\beta_\psi)]$ that pinches off via a saddle-node bifurcation at $\beta_{\mathrm{crit}} \approx 0.531$ (and for sudden center release $\xi_0=0$, $J(u)\equiv\xi'(u)>0$ above the exact undamped ceiling $\beta_{\max} = 2\int_0^\infty\phi(\eta)\,d\eta = 2$). For $F_p > \beta_{\mathrm{crit}} c_\ell^2$, single-sheet slings survive only inside the equatorial orientation cone $|\cos\psi| < c_\ell\sqrt{\beta_{\mathrm{crit}}/F_p}$ (solid-angle fraction $\propto F_p^{-1/2} \propto r^{-3}$, independent of $\epsilon$).

---

### 2. Warm-Rain Onset Regime Boundaries (**Untested Model Estimates** at $Re_\lambda = 10^4$, Reconciled Strictly with the Full Low–High Parameter Band in Table 5)

> **Status Warning (Untested Model Estimates):** Every settling sling-share value $f_{\mathrm{sling}} = \Delta S_{-\parallel}^{\mathrm{sling}} / S_{-\parallel}^{\mathrm{total}}$ and derived regime boundary below is an **untested model estimate** combining Theorems 1–3 with a closure calibrated only to non-settling or total-speed/single-particle DNS benchmarks (Part B, Tables B1–B2). No direct settling sling-share DNS or experimental data currently exist to test these numbers.

The uncertainty envelope `[Low, Base, High]` in `verify.py` (Tables 2–6) propagates simultaneous variations across the five dominant closure inputs:
- **Low:** $C_{\mathrm{sl}} = 3.2$, $c_\ell = 2.8$, $\Lambda = 3.0$, $\Delta_{\mathrm{int}} = 0.10$, Bätge et al. (2023) fit parameters at $-1\sigma$,
- **Base:** $C_{\mathrm{sl}} = 4.2$, $c_\ell = 3.8$, $\Lambda = 4.0$, $\Delta_{\mathrm{int}} = 0.00$, Bätge et al. (2023) central values,
- **High:** $C_{\mathrm{sl}} = 5.2$, $c_\ell = 4.8$, $\Lambda = 6.0$, $\Delta_{\mathrm{int}} = 0.00$, Bätge et al. (2023) fit parameters at $+1\sigma$.

(Including Bätge et al.'s remaining two error bars $b=2.55\pm 0.04, \gamma=8.8\pm 1.2$ shifts `[Low, High]` by $\le 0.9$ percentage points; individual sensitivities to all 16 primary and secondary closure parameters are audited in `verify.py` Table 7.)

#### 2A. Model Conclusions That Hold Across the ENTIRE Low–High Parameter Band ($Re_\lambda = 10^4$)

1. **Very Quiet / Stratocumulus Turbulence ($\epsilon \le 17.0\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $Fr \le 0.013$): Slings stay below $10\%$ at every radius $r \in [10, 40]\,\mu\mathrm{m}$ across the entire band.** At $\epsilon = 10\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.009$), even the `High` edge peaks at only $4.9\%$ ($r = 40\,\mu\mathrm{m}$; `Base` $\le 0.4\%$, `Low` $= 0.0\%$). The `High` edge first crosses $10\%$ anywhere in $[10, 40]\,\mu\mathrm{m}$ at $\epsilon = 17.0\,\mathrm{cm}^2\,\mathrm{s}^{-3}$.
2. **Small Droplets Remain Shear-Dominated Across the Entire Band:**
   - At $r = 10\,\mu\mathrm{m}$, even the `High` edge stays strictly below $10\%$ for all $\epsilon \le 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($\epsilon_{10}(10\,\mu\mathrm{m}) = [1017.0, 1663.5, 3524.3]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ for `[High, Base, Low]`; `High` $= 9.7\%$ at $\epsilon = 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$).
   - At each dissipation level, even the `High` edge stays $< 10\%$ for all $r < 22.6\,\mu\mathrm{m}$ at $\epsilon = 50$, $r < 18.3\,\mu\mathrm{m}$ at $\epsilon = 100$, $r < 15.1\,\mu\mathrm{m}$ at $\epsilon = 200$, and $r < 12.7\,\mu\mathrm{m}$ at $\epsilon = 400\,\mathrm{cm}^2\,\mathrm{s}^{-3}$.
3. **Strong Bidisperse Suppression at Moderate Cumulus Dissipation ($\epsilon \le 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $Fr \le 0.051$):**
   - Across all $r_1 \in [10, 38]\,\mu\mathrm{m}$ at $\epsilon = 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, even the `High` edge yields $|\Delta r|_{\mathrm{crit}}(10\%) \le 0.44\,\mu\mathrm{m}$ (`[Low, Base, High]` at $r_1 = 25\,\mu\mathrm{m}$: $[0.00, 0.09, 0.39]\,\mu\mathrm{m}$; at $r_1 = 20\,\mu\mathrm{m}$: $[0.00, 0.00, 0.14]\,\mu\mathrm{m}$; at $r_1 = 15\,\mu\mathrm{m}$: $[0.00, 0.00, 0.00]\,\mu\mathrm{m}$).
   - Consequently, for **every bidisperse pair with $|\Delta r| \ge 0.5\,\mu\mathrm{m}$ at $\epsilon \le 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$**, $f_{\mathrm{sling}} < 10\%$ across the entire band. At $|\Delta r| = 2\,\mu\mathrm{m}$ and $\epsilon = 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, even the `High` edge stays $\le 3.7\%$ globally across $r_1 \in [10, 38]\,\mu\mathrm{m}$ ($[0.2, 1.2, 3.5]\%$ at $r_1 = 25\,\mu\mathrm{m}$, $[0.1, 0.7, 1.8]\%$ at $r_1 = 20\,\mu\mathrm{m}$), and K62 parcel-intermittent flux shares remain $\le 5.7\%$ even at the `High` edge for $|\Delta r| \ge 1\,\mu\mathrm{m}$ (Table 6). Differential settling and smooth differential acceleration dominate across the whole band.
4. **Vigorous Cumulus Turbulence Where Even the `Low` Edge Exceeds $10\%$ ($\epsilon \ge 318.2\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $Fr \ge 0.121$):**
   - The `Low` edge first reaches $f_{\mathrm{sling}} = 10\%$ at $\epsilon = 318.2\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.121$).
   - At **$\epsilon = 400\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.144$)**, $f_{\mathrm{sling}} \ge 10\%$ holds across the **entire band** for monodisperse droplets inside $r \in [18.7, 25.7]\,\mu\mathrm{m}$ (`Low` peaks at $12.2\%$ at $21.8\,\mu\mathrm{m}$; Table 5 gives $[11.4, 29.8, 46.7]\%$ at $r = 20\,\mu\mathrm{m}$ and $[10.6, 31.0, 48.8]\%$ at $r = 25\,\mu\mathrm{m}$), and for nearly monodisperse pairs with $|\Delta r| \le 0.15\,\mu\mathrm{m}$ ($r_1 = 20\,\mu\mathrm{m}$) or $|\Delta r| \le 0.10\,\mu\mathrm{m}$ ($r_1 = 25\,\mu\mathrm{m}$).
   - At **$\epsilon = 700\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.219$)**, $f_{\mathrm{sling}} \ge 10\%$ holds across the **entire band** in two intervals — $r \in [15.4, 28.7]\,\mu\mathrm{m}$ (single-sheet channel) and $r \in [37.3, 40.0]\,\mu\mathrm{m}$ (emerging 2D horizontal channel of Theorem 2).
   - At **$\epsilon = 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.287$)**, $f_{\mathrm{sling}} \ge 10\%$ holds across the **entire band** throughout $r \in [13.9, 40.0]\,\mu\mathrm{m}$ (Table 5: $[13.4, 30.4, 46.0]\%$ at $15\,\mu\mathrm{m}$, $[20.7, 40.1, 54.4]\%$ at $20\,\mu\mathrm{m}$, $[16.8, 36.2, 50.5]\%$ at $25\,\mu\mathrm{m}$, $[12.0, 34.6, 51.2]\%$ at $30\,\mu\mathrm{m}$, $[23.3, 46.2, 63.4]\%$ at $40\,\mu\mathrm{m}$), as well as for bidisperse pairs with $|\Delta r| \le 1.49\,\mu\mathrm{m}$ at $r_1 = 20\,\mu\mathrm{m}$ (and $|\Delta r| \le 0.61\,\mu\mathrm{m}$ at $r_1 = 25\,\mu\mathrm{m}$).
   - Across the entire band, guaranteed $f_{\mathrm{sling}} \ge 25\%$ (`Low >= 25%`) is **not** reached until $\epsilon \ge 1073.3\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr \ge 0.302$), because at $\epsilon = 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ the `Low` edge peaks at $23.3\%$ ($r = 40\,\mu\mathrm{m}$).
   - Scale-separated K62 parcel intermittency ($\sigma_{\ln\epsilon}^2 = 1.28$, $Re_{\lambda,\mathrm{parcel}} = 400$, Table 6) preserves both the vigorous-cumulus monodisperse band ($\bar\epsilon = 400\,\mathrm{cm}^2\,\mathrm{s}^{-3}$: K62 speed $[11.3, 22.5, 35.0]\%$ and flux $[19.2, 32.8, 45.6]\%$ at $r = 20\,\mu\mathrm{m}$) and the moderate-cumulus bidisperse suppression ($\bar\epsilon \le 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}, |\Delta r| \ge 1\,\mu\mathrm{m}$: K62 speed $\le 2.5\%$ and flux $\le 5.7\%$ even at the `High` edge).

#### 2B. Parameter-Band Conditional Regimes (Hold ONLY for Particular Closure Constants, NOT Across the Entire Band)

The intermediate dissipation range $\epsilon \in (17.0, 318.2)\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr \in (0.013, 0.121)$) **straddles the $10\%$ threshold across the `[Low, High]` uncertainty band** for monodisperse droplets ($r \gtrsim 15$–$23\,\mu\mathrm{m}$):
- **At $\epsilon = 50\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.030$):** `Low` ($\le 0.7\%$) and `Base` ($\le 6.6\%$) stay below $10\%$ at every radius, **but** the `High` edge already exceeds $10\%$ over $r \in [22.6, 40.0^+]\,\mu\mathrm{m}$ (peak $23.2\%$ at $r = 35.4\,\mu\mathrm{m}$; Table 5: $[0.5, 6.6, 21.3]\%$ at $r = 30\,\mu\mathrm{m}$, $[0.0, 2.6, 21.9]\%$ at $r = 40\,\mu\mathrm{m}$). Hence "slings negligible everywhere at $\epsilon = 50\,\mathrm{cm}^2\,\mathrm{s}^{-3}$" is a `Low`/`Base` conclusion only, not a band-wide conclusion.
- **At $\epsilon = 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.051$):** The `Low` edge stays **strictly below $10\%$ at every radius** in $[10, 40]\,\mu\mathrm{m}$, peaking at only **$2.4\%$** ($r = 24.8\,\mu\mathrm{m}$; Table 5: $[0.2, 0.8, 2.4]\%$ at $15\,\mu\mathrm{m}$, $[1.5, 6.6, 15.8]\%$ at $20\,\mu\mathrm{m}$, $[2.4, 12.9, 29.3]\%$ at $25\,\mu\mathrm{m}$, $[1.5, 12.8, 32.3]\%$ at $30\,\mu\mathrm{m}$, $[0.0, 4.6, 26.0]\%$ at $40\,\mu\mathrm{m}$). Therefore, the bounded monodisperse window **$r \in [22.2, 34.1]\,\mu\mathrm{m}$** (peak $13.6\%$ at $27.2\,\mu\mathrm{m}$) exists **only for central closure constants**; the `Low` edge has **no** $\ge 10\%$ window anywhere, whereas the `High` edge gives an open window $r \in [18.3, 40.0^+]\,\mu\mathrm{m}$ (peak $32.4\%$ at $29.2\,\mu\mathrm{m}$).
- **At $\epsilon = 200\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.086$):** The `Low` edge **still stays strictly below $10\%$ at every radius** (peak **$6.1\%$** at $r = 23.4\,\mu\mathrm{m}$; Table 5: $[4.9, 17.0, 32.3]\%$ at $20\,\mu\mathrm{m}$, $[5.9, 22.9, 41.9]\%$ at $25\,\mu\mathrm{m}$, $[3.2, 18.9, 39.1]\%$ at $30\,\mu\mathrm{m}$). Again, the bounded window **$r \in [17.5, 37.4]\,\mu\mathrm{m}$** (peak $22.9\%$ at $24.8\,\mu\mathrm{m}$) is specific to the central parameter choice, while `High` gives $r \in [15.1, 40.0^+]\,\mu\mathrm{m}$ (peak $42.0\%$).
- **Monodisperse critical dissipation $\epsilon_{10}(r)$ at $Re_\lambda = 10^4$ (Table 3):** Across $r \in [20, 35]\,\mu\mathrm{m}$, the central curve gives $\epsilon_{10}^{\mathrm{Base}} \in [74.1, 131.1]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ (roughly $2\times$ below the $Re_\lambda = 400$ baseline $[151.7, 264.8]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$), **but** the full `[High-edge min, Base, Low-edge max]` uncertainty spans an order of magnitude for larger droplets: e.g., $[73.1, 131.1, 350.7]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ at $r = 20\,\mu\mathrm{m}$, $[37.7, 80.6, 365.2]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ at $r = 25\,\mu\mathrm{m}$, and $[24.7, 74.1, 819.8]\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ at $r = 30\,\mu\mathrm{m}$.
- **Bidisperse $|\Delta r| = 2\,\mu\mathrm{m}$ pairs at vigorous dissipation ($\epsilon = 400$–$1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, Table 4):** The $10\%$ threshold is straddled across the band: at $\epsilon = 400\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $f_{\mathrm{sling}}(|\Delta r| = 2\,\mu\mathrm{m}) = [2.9, 9.1, 17.2]\%$ ($r_1 = 20\,\mu\mathrm{m}$, $|\Delta r|_{\mathrm{crit}}(10\%) = [0.15, 1.66, 4.87]\,\mu\mathrm{m}$) and $[2.2, 8.4, 16.5]\%$ ($r_1 = 25\,\mu\mathrm{m}$, $|\Delta r|_{\mathrm{crit}}(10\%) = [0.10, 1.39, 4.28]\,\mu\mathrm{m}$); at $\epsilon = 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, $f_{\mathrm{sling}}(|\Delta r| = 2\,\mu\mathrm{m}) = [8.9, 20.1, 30.9]\%$ ($r_1 = 20\,\mu\mathrm{m}$, $|\Delta r|_{\mathrm{crit}}(10\%) = [1.49, 5.99, 12.27]\,\mu\mathrm{m}$) and $[5.9, 15.7, 25.4]\%$ ($r_1 = 25\,\mu\mathrm{m}$, $|\Delta r|_{\mathrm{crit}}(10\%) = [0.61, 4.73, 10.44]\,\mu\mathrm{m}$). Across all $|\Delta r| = 2\,\mu\mathrm{m}$ pairs at $\epsilon \le 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$, differential settling ($0.18$–$0.41\,\mathrm{cm}\,\mathrm{s}^{-1}$) and non-caustic smooth differential acceleration ($0.031$–$0.220\,\mathrm{cm}\,\mathrm{s}^{-1}$) remain the primary contributors to $S_{-\parallel}^{\mathrm{total}}$.

---

## Claim

partial result

---

## Which open part

Physics Commons problem **PC-6319** (`PC-006319`), originally posed in Grabowski & Wang (2013) and explicitly restated as open in Bätge, Fouxon & Wilczek (2023, *Phys. Rev. Lett.* **131**, 054001: *"Future studies are to include gravity computationally and provide the full formula for the collision kernel of the cloud droplets theoretically"*) and Codispoti, Meyer & Jenny (2026, *Phys. Rev. Fluids* **11**, 064601, `10.1103/kxxm-ghty`), asks: for droplet sizes and turbulence intensities typical of warm-rain onset, when do sling/caustic events make an appreciable contribution to the inward relative speed at contact along the line of centers, including gravity and distinguishing slings from ordinary shear and differential settling?

This submission delivers a **partial result** comprising two clearly separated pieces:
1. **Solved analytical sub-problems (Part A, zero fitted parameters):**
   - **Fast-settling smooth baseline correction (Theorem 1B):** Identifies and corrects a concrete omission in Fouxon, Lee & Lee (2022, Eq. 70 & Appendix `gradients`), where assuming $\kappa_{ikpr} = 0$ whenever any index equals $z$ omitted $\kappa_{3\alpha 3\beta} = 4 c_0 Fr/\tau\,\delta_{\alpha\beta}$. Restoring $\nabla_\perp v_z$ boosts the smooth-flow contact speed by $+52.62\%$, fixes $C_2^0/C_0^0$ from $-0.44721$ to $-0.10687$ (matching Ireland et al. 2016 DNS $-0.100$ at $St=3$), explains the negative hexadecapole $C_4^0/C_0^0$ and mid-latitude angular peak bands at $\theta = 54.74^\circ$, and sharpens Ireland et al.'s qualitative strain-timescale ordering (Eq. 3.3) to exact rational ratios $0:0:1:\frac{4}{3}:\frac{4}{3}:2$ and $L^{(3)}_{SS} = 8 c_0 \eta$.
   - **Separation of non-caustic bidisperse differential acceleration (Theorems 1A & 1C):** Proves the exact 1D structure-function reduction for smooth differential acceleration variances (matching Ireland et al. 2016 $Fr=0.052$ acceleration variances to $5.7\%$ MAE with zero free parameters) and the exact Gaussian + settling spherical flux integral and conditional sling-excess masking identity.
   - **Gravitational suppression mechanisms for slings (Theorems 2 & 3):** Proves the exact 3D-to-2D fast-settling Riccati caustic reduction with instanton action $S_{\mathrm{2D}} = \frac{1}{3}$ (Theorem 2) and the exact ballistic no-caustic theorem ($J(u)\equiv\xi'(u)\ge 1>0$ as $|a|\tau\to\infty$) plus equatorial orientation-cone selection $|\cos\psi| < c_\ell\sqrt{\beta_{\mathrm{crit}}/F_p}$ for tilted localized viscous strain sheets (Theorem 3).
2. **Remaining open empirical gap (why this is a `partial result`, not a full solution):**
   - Across all 21 opened primary sources, **no DNS or experimental study directly measures the isolated sling/caustic share $f_{\mathrm{sling}}$ of contact inward relative speed for settling droplets**.
   - Bridging Theorems 1–3 to quantitative warm-rain onset sling shares at $Re_\lambda = 10^4$ therefore requires a phenomenological closure with fitted/assumed constants calibrated only against indirect, non-settling, or total-speed DNS benchmarks (`[DNS-1]`–`[DNS-6]`). All predicted settling sling-share numbers in Part B and Result section 2 are accordingly labeled as **untested model estimates**, whose band-wide conclusions are strictly separated from parameter-conditional windows (especially at $\epsilon = 50$–$200\,\mathrm{cm}^2\,\mathrm{s}^{-3}$). Direct settling-droplet DNS separating folded/caustic contact pairs from smooth-branch pairs across $Fr \in [0.03, 0.3]$ and $Re_\lambda \gtrsim 500$–$1000$ — as well as hydrodynamic droplet–droplet interactions (collision efficiencies) — remain open.

---

## Derivation

We maintain a strict separation between **Part A (Mathematically Proved Theorems)**, which follow deductively from the governing equations with zero fitted parameters, and **Part B (Closure Synthesis, Complete Constant Audit, Benchmark Scope, & Untested Model Estimates)**, where every fitted or assumed constant is cataloged with how it was chosen and audited for sensitivity.

### Part A: Mathematically Proved Theorems

#### 1. Governing Equations and Four-Way Kinematical Decomposition (Theorem 1A)

Consider two spherical droplets ($i = 1, 2$, radii $r_i \ll \eta$, contact separation $R = r_1 + r_2$, density ratio $\rho_p/\rho_f \gg 1$) obeying point-particle Stokes drag in incompressible homogeneous isotropic turbulence (HIT) with gravity $\bm g = -g\hat{\bm e}_3$:
$$\dot{\bm x}_i = \bm v_i, \qquad \dot{\bm v}_i = \frac{\bm u(\bm x_i, t) - \bm v_i}{\tau_i} + \bm g, \qquad \tau_i = \frac{2}{9}\frac{\rho_p}{\rho_f}\frac{r_i^2}{\nu}.$$
In Kolmogorov units ($\eta = (\nu^3/\epsilon)^{1/4}$, $\tau_\eta = (\nu/\epsilon)^{1/2}$, $u_\eta = (\nu\epsilon)^{1/4}$, $a_\eta = (\epsilon^3/\nu)^{1/4}$), the dimensionless groups are $St_i = \tau_i/\tau_\eta$, $Fr = a_\eta/g$, $Sv_i = \tau_i g/u_\eta = St_i/Fr$, and Grabowski & Wang's (2013) turbulence-independent droplet gravity parameter
$$F_{p,i} \equiv \frac{\tau_i^3 g^2}{\nu} = St_i\,Sv_i^2 = \frac{St_i^3}{Fr^2} = \left(\frac{2\rho_p}{9\rho_f}\right)^3 \frac{g^2}{\nu^4}\,r_i^6.$$
With $\bm r = \bm x_2 - \bm x_1 = R\hat{\bm r}$, $\mu = \hat{\bm r}\cdot\hat{\bm e}_3 = \cos\theta$, and $\bm w = \bm v_2 - \bm v_1$, subtracting the two Stokes-drag equations gives $\dot{\bm w} + \bm w/\tau_2 = \Delta\bm u/\tau_2 + \frac{\tau_1-\tau_2}{\tau_2}(\bm a^{(1)} - \bm g)$, whose exact integral from $-\infty$ to $t$ is (Dhariwal & Bragg 2018, Eqs. 2.4–2.7):
$$\bm w(t) = \underbrace{\frac{1}{\tau_2}\int_{-\infty}^t e^{-(t-s)/\tau_2}\Delta\bm u(\bm x_1(s), \bm r(s), s)\,ds}_{\text{(i) smooth shear } + \text{ (iv) same-size slings}} \;-\; \underbrace{(\tau_1 - \tau_2)\bm g}_{\text{(ii) diff. settling}} \;+\; \underbrace{\frac{\tau_1 - \tau_2}{\tau_2}\int_{-\infty}^t e^{-(t-s)/\tau_2}\bm a^{(1)}(s)\,ds}_{\text{(iii) bidisperse diff. acceleration}},$$
where $\Delta\bm u(\bm x_1, \bm r, s) = \bm u(\bm x_1 + \bm r, s) - \bm u(\bm x_1, s)$ and $\bm a^{(1)} = \dot{\bm v}_1$.

In statistically stationary turbulence with zero net radial mass flux across the contact sphere $\partial B_R$, the inward flux-velocity entering the geometric collision kernel $K(R) = 4\pi R^2 g(R) S_{-\parallel}^p(R)$ satisfies the exact continuity identity $S_{-\parallel}^p(R) = \frac{1}{2}\langle |w_r|\rangle_{\mathrm{pair}}(R)$ (Ireland et al. 2016, Appendix A; Fouxon et al. 2022, Eq. 66).

**Proposition 1A (Exact Axisymmetric Gaussian + Settling Spherical Flux Integral & Conditional Sling-Excess Identity).**
1. Suppose the non-sling relative velocity $\bm w_{\mathrm{non\text{-}sl}} = \bm w_{\mathrm{sm}} - \Delta W\hat{\bm e}_3$ ($\Delta W = |\tau_1 - \tau_2|g$, invariant under sign flip by $\theta\leftrightarrow\pi-\theta$ symmetry) has axisymmetric zero-mean Gaussian fluctuation $\bm w_{\mathrm{sm}} \sim \mathcal N(\bm 0, \mathrm{diag}(\sigma_\perp^2, \sigma_\perp^2, \sigma_\parallel^2))$ and uniform angular contact distribution. Then at polar cosine $\mu = \cos\theta$, $w_r \sim \mathcal N(-\Delta W\mu, \sigma(\mu)^2)$ with $\sigma(\mu) = \sqrt{\sigma_\perp^2(1-\mu^2)+\sigma_\parallel^2\mu^2}$, and the exact spherical average is
   $$S_{-\parallel}^{\mathrm{non\text{-}sl}} = \frac{1}{2}\int_0^1 \left[\sqrt{\frac{2}{\pi}}\,\sigma(\mu)\,\exp\!\left(-\frac{\Delta W^2\mu^2}{2\sigma(\mu)^2}\right) + |\Delta W|\,\mu\,\mathrm{erf}\!\left(\frac{|\Delta W|\mu}{\sqrt{2}\,\sigma(\mu)}\right)\right] d\mu.$$
2. In the isotropic special case $\sigma_\perp = \sigma_\parallel = \sigma$, evaluating both elementary integrals with $a \equiv |\Delta W|/(\sqrt{2}\sigma)$ yields the exact closed form
   $$S_{-\parallel}^{\mathrm{iso}}(\sigma, \Delta W) = \frac{\sigma}{\sqrt{2}}\left[\left(\frac{a}{2} + \frac{1}{4a}\right)\mathrm{erf}(a) + \frac{e^{-a^2}}{2\sqrt{\pi}}\right],$$
   with exact asymptotics $S_{-\parallel}^{\mathrm{iso}} = \frac{\sigma}{\sqrt{2\pi}}\bigl(1 + \frac{\Delta W^2}{6\sigma^2} + O((\Delta W/\sigma)^4)\bigr)$ as $\Delta W/\sigma \to 0$ and $S_{-\parallel}^{\mathrm{iso}} = \frac{|\Delta W|}{4} + \frac{\sigma^2}{4|\Delta W|} + O(e^{-a^2})$ as $|\Delta W|/\sigma \to \infty$. For pure axisymmetric fluctuations ($\Delta W = 0$, oblate $\sigma_\perp > \sigma_\parallel$, $k = \sqrt{1 - \sigma_\parallel^2/\sigma_\perp^2}$), $S_{-\parallel}^{\mathrm{oblate}} = \frac{\sigma_\perp}{2\sqrt{2\pi}}(\sqrt{1-k^2} + k^{-1}\arcsin k)$.
3. Partitioning the contact-pair probability measure into smooth single-valued pairs (weight $1 - p_{\mathrm{sl}}$) and folded sling/caustic pairs (weight $p_{\mathrm{sl}}$) yields the exact identity
   $$S_{-\parallel}^{\mathrm{total}} = (1 - p_{\mathrm{sl}})\,S_{-\parallel}^{\mathrm{non\text{-}sl}} + p_{\mathrm{sl}}\,S_{-\parallel}^{\mathrm{pair\mid sl}} = S_{-\parallel}^{\mathrm{non\text{-}sl}} + \Delta S_{-\parallel}^{\mathrm{sling}}, \qquad \Delta S_{-\parallel}^{\mathrm{sling}} \equiv p_{\mathrm{sl}}\bigl(S_{-\parallel}^{\mathrm{pair\mid sl}} - S_{-\parallel}^{\mathrm{non\text{-}sl}}\bigr),$$
   defining the excess sling fraction $f_{\mathrm{sling}} \equiv \Delta S_{-\parallel}^{\mathrm{sling}} / S_{-\parallel}^{\mathrm{total}} \in [0, 1)$. Whenever $|\Delta W|$ or $\sigma_{\mathrm{acc}}$ greatly exceeds the sling velocity scale $\sigma_{\mathrm{sl}}$, $S_{-\parallel}^{\mathrm{pair\mid sl}} - S_{-\parallel}^{\mathrm{non\text{-}sl}} = O(\sigma_{\mathrm{sl}}^2 / |\Delta W|)$ vanishes quadratically (drift/acceleration masking) even if $p_{\mathrm{sl}} > 0$.

#### 2. Exact $k_3 = 0$ Spectral Projection, Correction to Fouxon et al. (2022), & Universal Strain-Timescale Ratios (Theorem 1B)

In the fast-settling limit $v_g = g\tau \gg u_\eta$ ($Sv \gg 1$), a droplet traverses the Eulerian velocity-gradient field $A_{ij}(\bm x) = \partial_j u_i(\bm x)$ along $\bm x(t) \approx \bm x_0 + v_g t\,\hat{\bm e}_3$. The integrated white-noise covariance tensor along the trajectory is
$$\kappa_{ijkl} \equiv \int_{-\infty}^\infty \langle A_{ij}(\bm 0)\,A_{kl}(v_g t\,\hat{\bm e}_3)\rangle\,dt = \frac{1}{v_g}\int_{-\infty}^\infty \langle A_{ij}(\bm 0)\,A_{kl}(r\hat{\bm e}_3)\rangle\,dr.$$
Using the standard 3D isotropic incompressible velocity spectrum $\langle \hat u_i(\bm k)\hat u_k^*(\bm k')\rangle = \Phi_{ik}(\bm k)\delta^{(3)}(\bm k-\bm k')$ with $\Phi_{ik}(\bm k) = \frac{E(k)}{4\pi k^2}(\delta_{ik}-k_i k_k/k^2)$ (normalized so $\int_0^\infty E(k)\,dk = \frac{1}{2}\langle u_i u_i\rangle$ and $2\int_0^\infty k^2 E(k)\,dk = \epsilon/\nu$) and $\int_{-\infty}^\infty e^{ik_3 r}\,dr = 2\pi\delta(k_3)$, we obtain identically:
$$\kappa_{ijkl} = \frac{2\pi}{v_g}\int_{\mathbb R^2} k_j k_l\,\Phi_{ik}(k_1, k_2, 0)\,dk_1\,dk_2 = \frac{\pi\int_0^\infty k E(k)\,dk}{v_g}\,T_{ijkl} = \frac{8 c_0 Fr}{\tau}\,T_{ijkl},$$
where $c_0 \equiv \frac{\pi\nu^{1/4}\int_0^\infty k E(k)\,dk}{8\epsilon^{3/4}}$ and the exact dimensionless angular tensor on the $k_3=0$ plane ($\hat{\bm n} = (\cos\phi, \sin\phi, 0)$) is
$$T_{ijkl} \equiv \frac{1}{2\pi}\int_0^{2\pi} n_j n_l\bigl(\delta_{ik} - n_i n_k\bigr)\,d\phi.$$

**Theorem 1B (Exact $k_3 = 0$ Tensor Structure, Correction to Fouxon et al. 2022, & Universal Strain Ratios).**
Evaluating $T_{ijkl}$ analytically yields three exact consequences valid for *any* 3D homogeneous isotropic incompressible energy spectrum $E(k)$:
1. **Exact vanishing of vertical-derivative entries & non-vanishing of $\nabla_\perp u_3$:** Because $n_3 \equiv 0$, $T_{i3kl} = T_{ijk3} \equiv 0$ identically (all vertical derivatives $\partial_3 u_i$ have zero zero-frequency spectral density, reflecting that $\partial_3\bm u = v_g^{-1}d\bm u/dt$ is an exact total time derivative along the settling path). For purely horizontal indices $\alpha,\beta,\gamma,\delta \in \{1, 2\}$, $8 T_{\alpha\beta\gamma\delta} = 3\delta_{\alpha\gamma}\delta_{\beta\delta} - \delta_{\alpha\beta}\delta_{\gamma\delta} - \delta_{\alpha\delta}\delta_{\beta\gamma}$, recovering Fouxon et al. (2015, 2022). **However**, for $i=k=3$ and $j,l \in \{1,2\}$, $\delta_{33} - n_3^2 = 1$, giving
   $$8\,T_{3\alpha 3\beta} = 8\cdot\frac{1}{2\pi}\int_0^{2\pi} n_\alpha n_\beta\,d\phi = 4\,\delta_{\alpha\beta} \implies \kappa_{3\alpha 3\beta} = \frac{4 c_0 Fr}{\tau}\,\delta_{\alpha\beta} \neq 0,$$
   while cross-terms vanish ($T_{\alpha\beta 3\gamma} = 0$). This directly corrects the statement in Fouxon, Lee & Lee (2022, Appendix `gradients`, L1568) that $\kappa_{ikpr} = 0$ whenever any index equals $z$.
2. **Exact smooth-flow contact speed & spherical-harmonic anisotropy at $Fr \ll 1$:** For linear-OU smooth particle gradients $\bm\sigma_l(t) = \tau^{-1}\int_{-\infty}^t e^{-(t-s)/\tau}\bm A(s)\,ds$, the stationary covariance is $\langle \sigma_{l,ij}\sigma_{l,kl}\rangle = \frac{1}{2\tau}\kappa_{ijkl}$. Thus $\langle(\partial_1 v_1)^2\rangle = \frac{c_0 Fr}{2\tau^2}$, $\langle(\partial_1 v_3)^2\rangle = \frac{2 c_0 Fr}{\tau^2}$ ($4\times$ larger), and $\partial_3 v_i = 0$. Projecting $w_r = R\,\hat{\bm r}\cdot\bm\sigma_l\cdot\hat{\bm r} = R[\sin^2\theta\,(\hat{\bm e}_h^T\nabla_h\bm v_h\hat{\bm e}_h) + \sin\theta\cos\theta\,(\hat{\bm e}_h\cdot\nabla_h v_3)]$ yields the exact polar-angle variance and mean absolute contact speed:
   $$\mathrm{Var}(w_r\mid\theta) = \frac{c_0 Fr}{2\tau^2}\,R^2\sin^2\theta(1 + 3\cos^2\theta), \qquad \delta v_{11}^{\mathrm{exact}}(\theta) = R\sqrt{\frac{c_0 Fr}{\pi\tau^2}}\,\sin\theta\sqrt{1 + 3\cos^2\theta}.$$
   Compared against Fouxon et al. (2022) Eq. (70) ($\propto \sin^2\theta$), retaining $\nabla_\perp v_3$ (i) raises the spherically averaged smooth inward speed by the exact factor
   $$\frac{S_{-\parallel}^{\mathrm{smooth,exact}}}{S_{-\parallel}^{\mathrm{smooth,Fouxon}}} = \frac{I_{\mathrm{exact}}}{2/3} = \frac{3}{2}\int_0^1 \sqrt{(1-\mu^2)(1+3\mu^2)}\,d\mu = 1.52620917\ldots \quad (+52.62\%),$$
   (ii) shifts the maximum of $\delta v_{11}(\theta)$ from the equator to mid-latitudes $\theta_* = \arccos(1/\sqrt{3}) = 54.74^\circ$ (and $125.26^\circ$, where $f(\theta_*)/I_{\mathrm{exact}} = 1.1349$ vs. $0.9828$ at the equator), (iii) fixes the orthonormal spherical-harmonic quadrupole ratio $C_{2\ell}^0/C_0^0 = \sqrt{4\ell+1}\,\frac{\int_0^1 P_{2\ell}(\mu)f(\mu)\,d\mu}{\int_0^1 f(\mu)\,d\mu}$ from Fouxon's $-1/\sqrt{5} = -0.44721$ to **$C_2^0/C_0^0 = -0.10687$** (Ireland et al. 2016 Fig. 12a DNS at $St=3, Fr=0.052$: $-0.100$), and (iv) predicts a negative hexadecapole ratio **$C_4^0/C_0^0 = -0.13420$** vs. Fouxon's exact $0$ (Ireland et al. 2016 Fig. 12b DNS at $St=3$: $-0.065$ to $-0.085$).
3. **Exact universal Eulerian-sweeping strain-timescale ratios:** Symmetrizing $T_{ijkl}$ to obtain $T^{(S)}_{ijkl}$ and dividing by the isotropic 3D strain covariances ($\langle S_{11}^2\rangle = \langle S_{33}^2\rangle = \frac{1}{15}\tau_\eta^{-2}$, $\langle S_{12}^2\rangle = \langle S_{13}^2\rangle = \frac{1}{20}\tau_\eta^{-2}$, $\langle S_{11}S_{22}\rangle = \langle S_{11}S_{33}\rangle = -\frac{1}{30}\tau_\eta^{-2}$, $\langle S_{ij}S_{ij}\rangle = \frac{1}{2}\tau_\eta^{-2}$, using one-sided integral lengthscale $L^{(3)} = \frac{1}{2}\int_{-\infty}^\infty R(r\hat{\bm e}_3)\,dr$) proves the exact ratios
   $$L^{(3)}_{\mathcal S_{33}\mathcal S_{33}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{33}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{11}} : L^{(3)}_{\mathcal S_{12}\mathcal S_{12}} : L^{(3)}_{\mathcal S_{13}\mathcal S_{13}} : L^{(3)}_{\mathcal S_{11}\mathcal S_{22}} = 0 : 0 : 1 : \frac{4}{3} : \frac{4}{3} : 2, \qquad \frac{L^{(3)}_{SS}}{\eta} = 8 c_0,$$
   sharpening the qualitative inequality of Ireland et al. (2016, Eq. 3.3) to exact rational numbers and explaining both the collapse of $T^p_{\mathcal S_{33}\mathcal S_{33}} = T^p_{\mathcal S_{11}\mathcal S_{33}} \to 0$ and the factor-of-2 ratio $T^p_{\mathcal S_{11}\mathcal S_{22}} \approx 2 T^p_{\mathcal S_{11}\mathcal S_{11}}$ in their Fig. 4.

#### 3. Exact 1D Structure-Function Reduction for Non-Caustic Bidisperse Differential Acceleration (Theorem 1C)

For two smooth (non-caustic) droplets driven by the same stationary velocity increment process $\bm u(s)$ with component structure function $D_k(\Delta s) = \langle [u_k(s) - u_k(s')]^2\rangle$, the smooth differential acceleration velocity $\bm w_{\mathrm{acc}}(t) = \int_0^\infty K_{12}(s)\bm u(t-s)\,ds$ with zero-mean kernel $K_{12}(s) = \tau_2^{-1}e^{-s/\tau_2} - \tau_1^{-1}e^{-s/\tau_1}$ has variance $\langle w_{\mathrm{acc},k}^2\rangle = -\frac{1}{2}\int_0^\infty\!\!\int_0^\infty K_{12}(s)K_{12}(s') D_k(|s-s'|)\,ds\,ds'$. Changing variables to $u = |s-s'|$ and $v = s+s'$ and integrating $v \in [u, \infty)$ analytically reduces the double integral identically to:
$$\langle w_{\mathrm{acc},k}^2\rangle = \frac{\tau_1 - \tau_2}{2(\tau_1 + \tau_2)}\int_0^\infty e^{-x}\Bigl[D_k(\tau_1 x) - D_k(\tau_2 x)\Bigr]\,dx.$$
For single-particle acceleration $\bm a^p(t) = \tau^{-2}\int_0^\infty e^{-s/\tau}[\bm u(t) - \bm u(t-s)]\,ds$, the same change of variables proves $\langle (a_k^p)^2\rangle = \frac{1}{2\tau^2}\int_0^\infty e^{-x} D_k(\tau x)\,dx$. Applying this to Batchelor's incompressible spatial structure functions along the vertical fall path $r = v_g s$, $D_{LL}(r) = \frac{(r/\eta)^2}{15}[1 + (r/r_*)^2]^{-2/3}$ ($r_* = (15 C_2)^{3/4} \approx 13.385$, $C_2 = 2.13$) and $D_{NN}(r) = D_{LL}(r) + \frac{r}{2}D_{LL}'(r)$, immediately reproduces $\langle a_1^2\rangle^p/a_\eta^2 \to \frac{2}{15}Sv^2$ (horizontal) and $\frac{1}{15}Sv^2$ (vertical) at $St\,Sv \ll r_*$, peaks near $St \approx 0.7$, and decays in the K41 inertial range as $\frac{1}{2}\Gamma(5/3) C_2 (Fr\,St)^{-2/3}$ (with $4/3$ horizontal-to-vertical ratio), matching Ireland et al. (2016) $Fr=0.052$ DNS to $5.7\%$ MAE with zero free parameters.

#### 4. Exact 3D-to-2D Fast-Settling Caustic Reduction & Exact 2D Instanton Action $S_{\mathrm{2D}} = \frac{1}{3}$ (Theorem 2)

Along a settling droplet trajectory, the particle velocity-gradient matrix $\bm P(t) = \nabla\bm v(\bm x(t), t)$ satisfies the nonlinear 3D matrix Riccati equation $\tau(\dot{\bm P} + \bm P^2) = \bm A(t) - \bm P$, with caustics corresponding to finite-time blowups $\mathrm{tr}\,\bm P \to -\infty$. Rescaling $s = t/\tau$, $\tilde{\bm P} = \tau\bm P$, $\tilde{\bm A} = \tau\bm A$:
$$\frac{d\tilde{\bm P}}{ds} + \tilde{\bm P}^2 + \tilde{\bm P} = \tilde{\bm A}(s).$$

**Theorem 2 (Exact 3D-to-2D Fast-Settling Reduction & Freidlin–Wentzell Caustic Action).**
In the fast-settling white-noise limit ($Sv \gg 1$, $St^2/Fr = g\tau^2/\eta \gg 1$):
1. By Theorem 1B, the entire third column of $\tilde{\bm A}$ has zero white-noise intensity ($\kappa_{i3k3} \equiv 0$). Therefore, the third column of $\tilde{\bm P}$ decays exponentially to zero, leaving $\tilde{\bm P}$ **strictly block lower-triangular**:
   $$\tilde{\bm P} = \begin{pmatrix} \tilde{\bm P}_\perp & \bm 0 \\ \tilde{\bm p}_{3\perp}^T & 0 \end{pmatrix}, \qquad \det(\lambda\bm I_3 - \tilde{\bm P}) = \lambda\det(\lambda\bm I_2 - \tilde{\bm P}_\perp).$$
   Despite $\tilde{\bm a}_{3\perp} \neq \bm 0$, the slave vector $\tilde{\bm p}_{3\perp}$ never feeds back into $\tilde{\bm P}_\perp$. Hence 3D caustic blowups occur if and only if the $2\times 2$ horizontal Jacobian $\tilde{\bm P}_\perp$ blows up, governed by the closed 2D incompressible Riccati SDE driven by traceless white noise $\tilde{\bm A}_\perp = \begin{pmatrix} a & b+w \\ b-w & -a\end{pmatrix}$ with independent components $\langle a(s)a(s')\rangle = \langle b(s)b(s')\rangle = D_{\mathrm{2D}}\delta(s-s')$, $\langle w(s)w(s')\rangle = 2 D_{\mathrm{2D}}\delta(s-s')$, where **$D_{\mathrm{2D}} \equiv c_0 Fr$ is strictly independent of $St$**.
2. Writing $\tilde{\bm P}_\perp = \begin{pmatrix} \frac{1}{2}\kappa + x & y+\zeta \\ y-\zeta & \frac{1}{2}\kappa - x \end{pmatrix}$ yields the exact 4-variable horizontal system
   $$\dot\kappa = -\kappa - \frac{1}{2}\kappa^2 - 2(x^2 + y^2 - \zeta^2), \qquad \dot x = -(1+\kappa)x + a(s), \qquad \dot y = -(1+\kappa)y + b(s), \qquad \dot\zeta = -(1+\kappa)\zeta + w(s).$$
   The Freidlin–Wentzell action functional is $\mathcal I = \frac{1}{2 D_{\mathrm{2D}}}\int_{-\infty}^\infty (a^2 + b^2 + \frac{1}{2}w^2)\,ds$. Writing $r = \sqrt{x^2+y^2}$ gives $\dot r = -(1+\kappa)r + \xi_r$ where $\xi_r = (xa+yb)/r$ satisfies $\xi_r^2 \le a^2+b^2$ by Cauchy–Schwarz (equality iff $(a, b)$ is parallel to $(x, y)$, i.e., fixed angle). Moreover, $\zeta^2 \ge 0$ enters $\dot\kappa$ with a strictly stabilizing positive sign ($+2\zeta^2$) and $\zeta \equiv 0$ is an invariant hyperplane achievable at zero noise cost ($w \equiv 0$). Replacing any blowing-up realization $(a, b, w)$ by $(a', b', w') = (\xi_r, 0, 0)$ strictly cannot increase $\mathcal I$ while producing an equal or more negative $\kappa(s)$. Hence the minimizing instanton has $\zeta \equiv 0$ and fixed angle ($y \equiv 0, b \equiv 0$), whereupon the eigenvalues $\lambda_\pm = \frac{1}{2}\kappa \pm x$ decouple identically into
   $$\dot\lambda_- = -(\lambda_-^2 + \lambda_-) - a(s) = -U'(\lambda_-) - a(s), \qquad U(z) = \frac{1}{3}z^3 + \frac{1}{2}z^2.$$
   Escaping from $z=0$ ($U(0)=0$) across the saddle $z=-1$ ($U(-1)=\frac{1}{6}$) to $-\infty$ satisfies the exact lower bound
   $$\frac{1}{2}\int_{-\infty}^\infty (\dot z + U'(z))^2\,ds = \frac{1}{2}\int_{-\infty}^\infty (\dot z - U'(z))^2\,ds + 2\bigl[U(-1) - U(0)\bigr] \ge 2\cdot\frac{1}{6} = \frac{1}{3},$$
   attained along $\dot z = +U'(z)$. Hence the exact minimum caustic action is **$S_{\mathrm{2D}} = \frac{1}{3}$**.
3. Integrating over the $SO(2)$ Goldstone rotational zero mode of $(x, y)$ contributes a $D_{\mathrm{2D}}^{-1/2}$ fluctuation prefactor relative to the exact 1D Halperin / Wilkinson–Mehlig Airy rate $J_{\mathrm{1D}}(D) = \bigl[\sqrt{2\pi/D}\int_0^\infty u^{-1/2}e^{(u/2-u^3/6)/D}\,du\bigr]^{-1} \sim \frac{1}{2\pi}e^{-1/(3D)}$:
   $$J_{\mathrm{2D}}\tau = \Phi_{\mathrm{2D}}(c_0 Fr) \;\sim\; \frac{C_{\mathrm{rot}}}{\sqrt{c_0 Fr}}\,J_{\mathrm{1D}}(c_0 Fr) \;\sim\; \frac{C_{\mathrm{rot}}}{2\pi\sqrt{c_0 Fr}}\exp\!\left(-\frac{1}{3 c_0 Fr}\right) \qquad (c_0 Fr \ll 1).$$
   Positive-determinant QR-stabilized SDE integration of the linearized $2\times 2$ tangent system ($\dot{\bm X}=\bm V$, $\dot{\bm V}=-\bm V+\tilde{\bm A}\bm X$) across $D_{\mathrm{2D}} \in [0.10, 2.0]$ measures $S_{\mathrm{2D}} = 0.3452$ (vs. exact $1/3$), $C_{\mathrm{rot}} \approx 0.76$, and confirms that vorticity suppresses only the prefactor ($2.64\times$ at $D_{\mathrm{2D}}=0.20$) without altering $S_{\mathrm{2D}}$. Over $D \in [0.10, 2.0]$, the numerical SDE table is represented within $3.64\%$ by the smooth fit $\Phi_{\mathrm{2D}}(D) \approx [1.45^{3.5} + (0.74/\sqrt{D})^{3.5}]^{1/3.5}\,J_{\mathrm{1D}}(D)$.

#### 5. Tilted Viscous Strain-Sheet Gravitational Cutoff & Exact Ballistic No-Caustic Theorem (Theorem 3)

At small-to-moderate $St$ ($St \lesssim 0.7$) and high $Re_\lambda$, caustics in zero-gravity turbulence form during single intense straining excursions along thin Vieillefosse strain sheets (Bätge et al. 2023; Codispoti et al. 2025) of compressive rate $-|a|$ and viscous thickness $\ell_s(|a|) = c_\ell\sqrt{\nu/|a|}$ (sheet normal $\hat{\bm n}$ tilted at angle $\psi$ to $\hat{\bm e}_g$). Along the sheet normal $x_n$, the fluid inflow profile is $u_n(x_n) = -|a|\ell_s\phi(x_n/\ell_s)$ ($\phi'(0) = 1$, $\phi$ odd). Rescaling $\xi = x_n/\ell_s$ and $s = t/\tau$, the normal droplet trajectory and normal Jacobian $J = \partial x_n(s)/\partial x_n(0)$ obey
$$\ddot\xi + \dot\xi = -\alpha\,\phi(\xi) + \alpha\,G_\psi, \qquad \ddot J + \dot J = -\alpha\,\phi'(\xi(s))\,J,$$
governed by exactly two dimensionless combinations:
$$\alpha \equiv |a|\tau, \qquad G_\psi \equiv \frac{\tau g |\cos\psi|}{|a|\ell_s} = \sqrt{\frac{\beta_\psi}{\alpha}}, \qquad \beta_\psi \equiv \frac{F_p \cos^2\psi}{c_\ell^2}.$$

**Theorem 3 (Stagnation Cutoff, Exact Ballistic No-Caustic Theorem, & Equatorial Orientation Cone).**
1. *Monotonic Burgers layer ($\phi(\xi)=\tanh\xi$):* A stagnation equilibrium $\xi_* = \mathrm{arctanh}(G_\psi)$ exists iff $G_\psi < 1$, where the local strain drops to $\phi'(\xi_*) = 1 - G_\psi^2 = 1 - \beta_\psi/\alpha$. Linear caustic formation ($\alpha\phi'(\xi_*) > \frac{1}{4}$) therefore requires the exact closed-form threshold
   $$\alpha > \frac{1}{4} + \beta_\psi \iff |a|\tau_\eta > \frac{1}{4St} + \frac{Sv^2\cos^2\psi}{c_\ell^2}.$$
2. *Exact Ballistic No-Caustic Theorem for localized strain sheets ($\phi(\pm\infty)=0$, $\phi$ odd with $\phi(\xi)\ge 0$ for $\xi\ge 0$, $V(\xi) = \beta_\psi^{-1}\int_{-\infty}^\xi\phi(\eta)\,d\eta \le 0$, e.g., $\phi(\xi) = \xi e^{-\xi^2/2}$):* A droplet arriving from upstream ($\xi\to -\infty$) enters at terminal speed $\dot\xi(-\infty) = \alpha G_\psi = \sqrt{\alpha\beta_\psi}$. Rescaling time to sheet-crossing units $u = \sqrt{\alpha\beta_\psi}\,s$ yields
   $$\frac{d^2\xi}{du^2} + \frac{1}{\sqrt{\alpha\beta_\psi}}\frac{d\xi}{du} = -\frac{1}{\beta_\psi}\phi(\xi) + \frac{1}{\sqrt{\alpha\beta_\psi}}, \qquad \frac{d^2 J}{du^2} + \frac{1}{\sqrt{\alpha\beta_\psi}}\frac{dJ}{du} + \frac{1}{\beta_\psi}\phi'(\xi(u))\,J = 0.$$
   In the extreme-strain limit $\alpha = |a|\tau \to \infty$ at fixed $\beta_\psi > 0$, $\alpha$ **cancels identically**, leaving the conservative Hamiltonian system $\xi'' = -\beta_\psi^{-1}\phi(\xi)$ with unit incoming kinetic energy ($\xi'(-\infty) = 1$) and conserved energy $\frac{1}{2}(\xi')^2 + V(\xi) = \frac{1}{2}$. Because $V(\xi) \le 0$, $\xi'(u) = \sqrt{1 - 2V(\xi(u))} \ge 1 > 0$ everywhere. Differentiating $\xi'' = -\beta_\psi^{-1}\phi(\xi)$ shows that $J_1(u) \equiv \xi'(u)$ satisfies the exact linearized Jacobian ODE $J'' + \beta_\psi^{-1}\phi'(\xi)J = 0$ with $J_1(-\infty)=1$, $J_1'(-\infty)=0$. By ODE uniqueness,
   $$J(u) \equiv \xi'(u) = \sqrt{1 - 2V(\xi(u))} \ge 1 > 0 \qquad \forall\, u \in (-\infty, +\infty).$$
   Thus, **no matter how extreme the turbulent strain ($|a|\tau\to\infty$), a settling droplet traversing a localized strain sheet ballistically from upstream can never form a caustic**.
3. *Bounded caustic island & equatorial orientation cone:* With finite-$\alpha$ Stokes drag for the Gaussian profile $\phi(\xi)=\xi e^{-\xi^2/2}$, upstream droplets form caustics only inside a bounded interval $\alpha \in [\alpha_{\min}(\beta_\psi), \alpha_{\max}(\beta_\psi)]$ closing via a saddle-node bifurcation at $\beta_{\mathrm{crit}} \approx 0.531$ (verified numerically in `verify.py`: $\alpha\in[0.329, >50]$ at $\beta=0.05$, $[1.265, 47.69]$ at $\beta=0.40$, $[3.210, 10.20]$ at $\beta=0.52$, and zero caustics for $\beta \ge 0.55$). Even for sudden release at the sheet center ($\xi_0 = 0$, $\xi'(0)=1$, where $\xi''(0)=0$ since $\phi$ is odd, so again $J(u)\equiv\xi'(u)$), the undamped escape energy $\frac{1}{2} > \Delta V = \beta_\psi^{-1}\int_0^\infty\phi(\eta)\,d\eta$ imposes an exact ceiling $\beta_{\max} = 2\int_0^\infty\phi(\eta)\,d\eta$ ($= 2$ for $\phi(\xi)=\xi e^{-\xi^2/2}$). Consequently, once $F_p > \beta_{\mathrm{crit}} c_\ell^2$, single-sheet slings survive only in nearly vertical sheets inside the equatorial cone $|\cos\psi| < c_\ell\sqrt{\beta_{\mathrm{crit}}/F_p}$ (solid-angle fraction $\propto F_p^{-1/2} \propto r^{-3}$, independent of $\epsilon$).

---

### Part B: Closure Synthesis, Complete Parameter Audit, & Benchmark Scope (**Untested Model Estimates** for Settling Sling Share)

To produce warm-rain estimates of $S_{-\parallel}^p(r_1, r_2, \epsilon, Re_\lambda)$ at $Re_\lambda \in [400, 10^4]$, we embed Theorems 1–3 in a four-way closure implemented in `verify.py` (assuming uniform angular contact distribution inside Proposition 1A's spherical flux integral). Because no published DNS directly isolates $f_{\mathrm{sling}}$ for settling droplets, every constant in the closure is cataloged below with its origin, calibration target, and sensitivity.

#### B.1 Summary of Closure Equations
1. **Smooth local shear (`sigma_shear_sq`):** Componentwise Padé interpolation matching isotropic Saffman–Turner ($\frac{1}{15}(R/\tau_\eta)^2$ at $Fr=\infty$) and exact Theorem 1B ($\frac{c_0 Fr}{2 St_1 St_2}(R/\tau_\eta)^2(1-\mu^2)(1+3\mu^2)$ at $Fr \ll 1$), with vertical-derivative decay scale $Sv_0 = 7.0$:
   $$\sigma_{\mathrm{shear}}^2(\mu) = \frac{(R/\eta)^2}{15}\left[\frac{\mu^4}{1 + (Sv_g/7.0)^2} + \frac{(1-\mu^2)^2}{1 + \frac{2 St_1 St_2}{15 c_0 Fr}} + \frac{2\mu^2(1-\mu^2)}{1 + \frac{St_1 St_2}{15 c_0 Fr}}\right].$$
2. **Smooth non-caustic differential acceleration (`sigma_acc_sq`):** Exact Theorem 1C 1D integral combining a two-timescale Lagrangian structure function $D_{\mathrm{Lag}}(t) = a_0 t^2/(1 + (a_0/C_0)t)$ (weighted by $w_t = 1/(1 + L_g/r_*)$) with the zero-free-parameter Batchelor–K41 spatial structure functions $D_{LL}, D_{NN}$ along $r = Sv_{\mathrm{avg}} St\,x$.
3. **Gravity-modified sling rate (`F_sling_channels`):** Combines (a) Bätge et al. (2023) Eq. (S22) multiplied by the 3D-to-1D factor $F_{\mathrm{3D}}(St) = 1 + 0.55 St^{1.15}/(1 + 0.12 St^{1.15})$, integrated over isotropic sheet orientations $\mu = |\cos\psi| \in [0, 1]$ with Theorem 3's Gaussian-sheet threshold $\alpha_{\min}(\beta_{\mathrm{eff}})$ and finite sheet aspect ratio $\Lambda = L_\parallel/\ell_s$ ($\beta_{\mathrm{eff}} = F_p[\mu^2 + (1-\mu^2)/\Lambda^2]/c_\ell^2 < \beta_{\mathrm{crit}}$), and (b) Theorem 2's fast-settling 2D horizontal rate $w_{\mathrm{fast}}\,\Phi_{\mathrm{2D}}(D_{\mathrm{eff}})/St$, where $w_{\mathrm{fast}} = r_g^2/(r_g^2 + 16)$ ($r_g = St^2/Fr$) and $D_{\mathrm{eff}} = c_0 Fr\,St^2/(St^2 + \frac{15}{2} c_0 Fr)$ is the exact harmonic-mean matching between small-$St$ HIT gradient variance ($St^2/15$) and fast-settling Theorem 1B variance ($c_0 Fr/2$).
4. **Sling contact-flux bridge & conditional masking (`sling_flux_single`, `decompose_speed`):** Following Voßkuhle et al. (2014) and Bätge et al. (2023, Eq. S24), $\mathcal F_{\mathrm{sl}}(St) = C_{\mathrm{sl}}[F_{\mathrm{sh}}\ell_{\mathrm{sh}} g_{\mathrm{sh}} + F_{\mathrm{2D}}\ell_{\mathrm{2D}}]$, where $\ell_{\mathrm{sh}}/\eta = St^{1/2}\sqrt{1 + 1.2 St^2}(Re_\lambda/400)^{-\Delta_{\mathrm{int}}}$, $g_{\mathrm{sh}} = \max(1, (\eta/\ell_{\mathrm{sh}})^{c_1})$, and $\ell_{\mathrm{2D}}/\eta = \sqrt{1 + 2 c_0\min(Fr, 2.0)St}$. Dividing $\frac{1}{2}[\mathcal F_{\mathrm{sl}}(St_1) + \mathcal F_{\mathrm{sl}}(St_2)]$ by the contact RDF $g_{12}(R)$ (`rdf_c1_c0`, `rdf_monodisperse`, `rdf_bidisperse`) and applying Theorem 1A's conditional-measure masking with polarized sling variance $\sigma_{\mathrm{sl}}^2/u_\eta^2 = 2.0 + 1.5\max(St_1, St_2)$ yields $\Delta S_{-\parallel}^{\mathrm{sling}}$.

#### B.2 Complete Parameter Audit Table (Every Constant in `verify.py`)

Every numerical constant appearing in Parts II–III of `verify.py` is listed below with how it was chosen and whether it was calibrated to settling or non-settling data:

| Group | Constant(s) in `verify.py` | Baseline value (band / test range) | Role / formula location | How chosen / calibration target | Calibrated to settling sling share? |
|---|---|---|---|---|---|
| **A. Physical & K41** | $\nu, \rho_p/\rho_f, g$ | $1.6\times 10^{-5}\,\mathrm{m}^2/\mathrm{s}$, $833$, $9.81\,\mathrm{m}/\mathrm{s}^2$ | `NU_AIR`, `RHO_RATIO`, `G_ACC` | Warm-cloud air/water properties ($\sim 10^\circ\mathrm{C}$, Grabowski & Wang 2013) | N/A (physical constants) |
| **A. Physical & K41** | $C_2$, $r_*$ | $2.13$, $(15 C_2)^{3/4} = 13.385$ | `C2_KOLM`, `R_STAR` in `D_LL_batch`, `w_t` | Standard K41 / Batchelor structure-function crossover; zero free params on `[DNS-1]` | No (fluid turbulence constant) |
| **B. Numerical fits to Proved Theorems** | $1.45, 0.74, 3.5$ | Fixed | `Phi_2D_approx(D)` | Fitted to our own QR-SDE solution of Theorem 2 ($D\in[0.10, 2.0]$, max err $3.64\%$) | N/A (numerical representation of Thm. 2) |
| **B. Numerical fits to Proved Theorems** | $\beta_{\mathrm{crit}}$, endpoint $\alpha_{\min}$ | $0.531$, $5.50$ (8 interior knots from ODE) | `BETA_CRIT`, `AMIN_GRID` | Bisection of Theorem 3 Gaussian strain-sheet ODE $\phi(\xi)=\xi e^{-\xi^2/2}$ | N/A (depends on assumed Gaussian profile) |
| **C. Imported Published DNS Fits** | $b, \mu_0, H'', a_0, \beta, \delta, \gamma$ | $2.55\!\pm\!0.04$, $-0.006\!\pm\!0.005$, $18.6\!\pm\!0.8$, $0.41\!\pm\!0.01$, $0.022\!\pm\!0.003$, $1.30\!\pm\!0.05$, $8.8\!\pm\!1.2$ | `F_bfw_1d` (Eq. S22) | Imported verbatim from Bätge, Fouxon & Wilczek (2023, SI §S3, $Re_\lambda\in[193,470]$, $Fr=\infty$). `Low`/`High` vary 5 primary params ($\pm 1\sigma$); Table 7 confirms varying all 7 shifts `[Low, High]` by $\le 0.9$ pp. | **No** ($Fr=\infty$, 1D single-particle rate) |
| **C. Imported Published DNS Fits** | $0.77, 27.9, 1.96, 4.67$ | Fixed | `rdf_bidisperse` ($\rho(\theta)$) | Imported verbatim from Codispoti, Meyer & Jenny (2026, Eq. `rho_theta`, $Re_\lambda=179,418$, $Fr=\infty$) | **No** ($Fr=\infty$ bidisperse RDF) |
| **C. Imported Published DNS Fits** | $c_0$ (`c0_spec`) | $1.55$ (Table 7 audit: $[1.35, 1.75]$) | Theorem 1B/2 spectral constant | Fouxon et al. (2015, 2022) measured $c_0\approx 1.5$ at $Re_\lambda=70$; refined to $1.55$ against Ireland et al. (2016) `tauS.pdf` via exact $L^{(3)}_{SS}=8c_0\eta$ (`[DNS-2]`). Sensitivity $\le 0.8$ pp. | **No** (settling strain timescale, not slings) |
| **D. Sling-Rate Closure (This Work)** | $0.55, 1.15, 0.12$ | `f3d_A` audited $[0.35, 0.75]$ | `F_3d_corr(St)` | Heuristic 3D-to-1D multiplier giving $F_{\mathrm{3D}}/F_{\mathrm{1D}}=1.24$ at $St=0.5$ (Bätge et al. L185: 1D captures $\sim 80\%$ of 3D blowups) and saturating vs. Falkovich & Pumir (2007) $Fr=5$ / Ireland $Fr=\infty$. Sensitivity $\le 1.1$ pp. | **No** (non-settling 3D vs. 1D blowups) |
| **D. Sling-Rate Closure (This Work)** | $c_\ell$ | $3.8$ (band $[2.8, 4.8]$) | `F_sling_channels` ($\ell_s=c_\ell\sqrt{\nu/|a|}$) | Physical sheet half-thickness $\sim 3$–$4\eta_{\mathrm{loc}}$ (Codispoti et al. 2025), tuned against Falkovich & Pumir (2007) $f_{bu}(0.4)/f_{bu}(5)$ (`[DNS-5]`) & Ireland $Fr=0.052$ total $S_{-\parallel}^p$ (`[DNS-3]`). **Major driver** (Table 7). | **No** (indirect blowup ratio & total speed) |
| **D. Sling-Rate Closure (This Work)** | $\Lambda$ | $4.0$ (band $[3.0, 6.0]$) | `F_sling_channels` (aspect ratio $L_\parallel/\ell_s$) | Sheet aspect ratio in HIT; tuned with $c_\ell$ on `[DNS-5]`. Sensitivity $1$–$13$ pp (strongest at $r=40\,\mu\mathrm{m}$). | **No** (indirect blowup ratio) |
| **D. Sling-Rate Closure (This Work)** | $r_{g,0}=4.0$ (`16.0` $=4^2$) | Audited $[2.0, 6.0]$ | `w_fast` in `F_sling_channels` | Phenomenological Padé switch activating Theorem 2 at $St^2/Fr \gtrsim 4$, tuned on Falkovich & Pumir (2007) $Fr=0.4$ large-$St$ plateau (`[DNS-5]`). Sensitivity $0$ pp at $r\le 25\,\mu\mathrm{m}$, $\pm 2.5$ pp at $(1000,40)$. | **No** (single-particle blowup plateau) |
| **D. Sling-Rate Closure (This Work)** | $k_D = 7.5$ (`= 15/2`) | Audited $[4.0, 12.0]$ | `D_eff` in `F_sling_channels` | Exact harmonic-mean coefficient $15/2$ matching small-$St$ HIT $\langle(\tau\partial_1 v_1)^2\rangle = St^2/15$ to Theorem 1B $c_0 Fr/2$ (Padé form phenomenological). Sensitivity $0$ pp at $r\le 25\,\mu\mathrm{m}$, $\pm 5.5$ pp at $(1000,40)$. | **No** (linear-gradient variance match) |
| **E. Sling-Flux & Masking Closure (This Work)** | $C_{\mathrm{sl}}$ | $4.2$ (band $[3.2, 5.2]$) | `sling_flux_single` prefactor | Calibrated to **non-settling** ($Fr=\infty$) Voßkuhle et al. (2014) $St=0.30$ ($\Gamma=1.30$) and Ireland et al. (2016) $Fr=\infty$ total $S_{-\parallel}^p$ (`[DNS-3]`, `[DNS-6]`). **Major driver** (Table 7). | **No** (non-settling $Fr=\infty$ only) |
| **E. Sling-Flux & Masking Closure (This Work)** | $k_{\ell,\mathrm{sh}} = 1.2$, $Re_{\lambda,\mathrm{ref}}=400$ | Audited $k_{\ell,\mathrm{sh}} \in [0.5, 2.0]$ | `ell_sh` in `sling_flux_single` | $1.2$ calibrated to Ireland et al. (2016) $Fr=\infty$ $S_{-\parallel}^p$ growth over $St\in[0.5, 3.0]$; $Re_{\lambda,\mathrm{ref}}=400$ matches Ireland ($398$) / Codispoti ($418$). Sensitivity $\le 3.1$ pp. | **No** (non-settling $Fr=\infty$ only) |
| **E. Sling-Flux & Masking Closure (This Work)** | $\Delta_{\mathrm{int}}$ | $0.00$ (band $[0.00, 0.10]$) | `ell_sh` Reynolds scaling | Bätge et al. (2023) SI §S4 K41 baseline ($\Delta=0$); $0.10$ probes high-$Re_\lambda$ vortex shrinkage (`Low` edge). **Uncalibrated extrapolation.** | **No** (untested high-$Re_\lambda$ exponent) |
| **E. Sling-Flux & Masking Closure (This Work)** | $k_{\ell,\mathrm{2D}}=2.0$, $Fr_{\mathrm{cap}}=2.0$ | Audited $k_{\ell,\mathrm{2D}}\in[1.0, 3.0]$ | `ell_2d` in `sling_flux_single` | Heuristic horizontal smoothness-scale estimate $\sqrt{1 + 2 c_0\min(Fr,2)St}$ (cap prevents divergence at $Fr=5$). **Uncalibrated.** Sensitivity $0$ pp at $r\le 25\,\mu\mathrm{m}$, $\pm 1.7$ pp at $(1000,40)$. | **No** (heuristic, uncalibrated) |
| **E. Sling-Flux & Masking Closure (This Work)** | $\sigma_{\mathrm{sl}}^2/u_\eta^2 = 2.0 + 1.5\max(St_1,St_2)$ | Audited `2.0`$\in[1,4]$, `1.5`$\in[0.75,3]$ | `sig2` in `decompose_speed` | Heuristic order-unity conditional sling variance entering Proposition 1A masking. Table 7 confirms sensitivity $< 0.6$ pp everywhere. | **No** (heuristic, low sensitivity) |
| **F. Smooth Baseline & RDF Submodels** | $Sv_0 = 7.0$ (and exact `2/15`, `1/15`) | Audited $[4.0, 12.0]$ | `sigma_shear_sq` | `2/15`, `1/15` match exact Theorem 1B & Saffman–Turner limits; $Sv_0=7.0$ tuned to Ireland $Fr=0.052$ total $S_{-\parallel}^p$ (`[DNS-3]`). Sensitivity $\le 1.0$ pp. | **No** (smooth baseline) |
| **F. Smooth Baseline & RDF Submodels** | $0.82$, $(11, 7, 205)$, $6.2$, $25.0$ | Fixed | `sigma_acc_sq` ($a_0, C_0$) | Hill/Sawford $(11+7Re_\lambda)/(205+Re_\lambda)$ scaled by $0.82$ and $C_0(Re_\lambda)=6.2/(1+25Re_\lambda^{-1/2})$ calibrated to Ireland $Fr=\infty$ `ire_a_nog` & Codispoti Table II (`Fr=\infty`). | **No** (smooth non-caustic accel) |
| **F. Smooth Baseline & RDF Submodels** | $c_1(Fr=\infty)$: `2.65, 1.35, 2.75, 2.15`; $c_0^{\mathrm{RDF}}(Fr=\infty)$: `11.5, 1.35, 0.85, 2.05`; outer decay `3.0` | Audited via `rdf_scale` $\in [0.6, 1.5]$ | `rdf_c1_c0`, `rdf_monodisperse` | Empirical fits to non-settling RDFs of Ireland et al. (2016), Voßkuhle et al. (2014), & Codispoti et al. (2026). **Significant indirect driver** via $\Delta S_{\mathrm{raw}}\propto 1/g_{12}$ (Table 7). | **No** ($Fr=\infty$ RDF) |
| **F. Smooth Baseline & RDF Submodels** | Settling RDF: `12.0` (Fouxon $Fr\to 0$ asymptotic $\alpha=12c_0Fr$), `0.9`, `64.0` ($8^2$), `0.68`, `8.0`, `0.6` | Audited via `rdf_scale` $\in [0.6, 1.5]$ | `rdf_c1_c0` ($Fr<\infty$) | Fouxon et al. (2022) Eq. `eq:alpha` ($\alpha=12c_0Fr$) with empirical saturation (`0.9, 0.68`), crossover ($Sv=8$), and prefactor (`8.0, 0.6`) fitted to Ireland $Fr=0.052$ & Bec et al. (2014) RDF trends. | **No** (settling RDF, not sling share) |
| **G. K62 & Benchmark Only** | $\mu_{\mathrm{int}}=0.25$, $L/\ell_p=170$, $Re_{\lambda,\mathrm{parcel}}=400$; `R_ire`$=0.3427\eta$ | Fixed | Table 6 K62; `[DNS-3]` bin radius | Standard K62 intermittency exponent ($\sigma_{\ln\epsilon}^2=1.284$); `R_ire`$=0.0353\sqrt{30\pi}$ matches Ireland's $[0, 0.5\eta]$ bin-averaged $St\to 0$ tracer value $0.0353$. | **No** (intermittency / bin geometry) |

#### B.3 What Each of the Six DNS Benchmarks in `verify.py` Actually Tests (and Does NOT Test)

| Benchmark | Published dataset & conditions | Quantity compared | Model error | What it tests | Why it does NOT validate settling $f_{\mathrm{sling}}$ |
|---|---|---|---|---|---|
| **`[DNS-1]`** | Ireland et al. (2016), $R_\lambda=398, Fr=0.052$ (14 $St$) | Single-particle acceleration variances $\langle a_1^2\rangle^p, \langle a_3^2\rangle^p$ | $5.7\%$ / $5.7\%$ MAE (0 free params) | Theorem 1C + Batchelor sweeping | Measures single-particle acceleration, not two-particle slings |
| **`[DNS-2]`** | Ireland et al. (2016), $R_\lambda=398, Fr=0.052$ (14 $St$) | Lagrangian strain timescale $T^p_{SS}/\tau_\eta$ | $11.6\%$ all / $7.7\%$ ($St\ge 1$) | Theorem 1B ($L^{(3)}_{SS}=8c_0\eta$), constrains $c_0\approx 1.55$ | Measures single-particle fluid strain timescale, not slings |
| **`[DNS-3]`** | Ireland et al. (2016), $R_\lambda=398$, $Fr=\infty$ & $0.052$ | **Total** monodisperse $S_{-\parallel}^p(0.25\eta\text{ bin})$ | $13.3\%$ ($Fr=\infty$), $10.8\%$ ($Fr=0.052$) | Total speed; validates Theorem 1B smooth baseline at $Fr=0.052$ & $C_{\mathrm{sl}}, k_{\ell,\mathrm{sh}}$ at $Fr=\infty$ | At $Fr=0.052$, model $f_{\mathrm{sling}}\le 2.8\%$ for $St\le 1$ ($10.4\%$ at $St=3$), smaller than/comparable to the $10.8\%$ total-speed MAE; DNS did not isolate slings |
| **`[DNS-4]`** | Bätge et al. (2023), $Re_\lambda=271, Fr=\infty$ | Single-particle 1D sling frequency $F\tau_K$ | $5.4\%$ MAE ($St=0.1$–$0.5$) | Faithfulness of imported Bätge et al. Eq. (S22) | Zero gravity ($Fr=\infty$); single-particle rate, not contact speed share |
| **`[DNS-5]`** | Falkovich & Pumir (2007), $R_\lambda=105$, $Fr=0.4$ vs. $5$ | Single-particle blowup ratio $f_{bu}(0.4)/f_{bu}(5)$ | $17.5\%$ MAE ($St=0.4$–$7$) | Moderate-gravity blowup suppression & large-$St$ plateau (`c_ell, Lambda, rg_cross`) | Moderate gravity ($Fr=0.4$), low $R_\lambda=105$, single-particle blowups — not two-particle contact speed share |
| **`[DNS-6]`** | Voßkuhle et al. (2014) ($Fr=\infty$); Codispoti et al. (2026) ($Fr=\infty$ Table II & $Fr=0.173$ Fig. 10a) | Total $\Gamma/(u_\eta R^2)$ ($Fr=\infty$); qualitative sign of $\Gamma(0.173)/\Gamma(\infty)$ | $1.5\%$ (Voßkuhle), $14.9\%$ (7 bidisp pairs); diag $0.42<1$, off-diag $2.79>1$ | Non-settling total kernels & qualitative gravity contrast (diagonal suppression vs. off-diagonal enhancement) | Quantitative checks are $Fr=\infty$ only; $Fr=0.173$ check is total kernel ratio direction only, not isolated settling sling share |

---

## Verification

All proved theorems (Part I), indirect/ancillary DNS comparisons (Part II), untested warm-rain model estimates with full `[Low, Base, High]` uncertainty bands across all regime boundaries (Tables 1–6), and one-at-a-time sensitivity audit of all 16 primary and secondary closure parameters (Table 7) are independently reproduced by `/workspace/submission/PC-006319/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; zero external files). Running from `/tmp` with warnings promoted to errors (`cd /tmp && python3 -W error /workspace/submission/PC-006319/verify.py`) exits with code `0` in `99.61 s` with the following verbatim output:

```text
==============================================================================
PART I: VERIFICATION OF MATHEMATICALLY PROVED THEOREMS
==============================================================================

[Theorem 1A] Closed-form isotropic & axisymmetric Gaussian+settling flux:
  Max quadrature-vs-closed-form error (6 isotropic cases): 4.44e-16
  Oblate closed-form (sig_perp=2, sig_par=1, dW=0): 0.681871976573 (err 0.00e+00)
  Large-drift expansion error at dW/sig=25: 2.22e-16

[Theorem 1B] Exact k_3=0 spectral projection, Fouxon (2022) Eq. (70) correction, & strain ratios:
  Vertical-derivative diffusion max|T_i3kl, T_ijk3| = 0.00e+00 (exact 0)
  Horizontal-gradient vertical-velocity 8*T_3131 = 4.000000 (exact 4; 4x larger than 8*T_1111=1)
  Exact strain-timescale ratios: S33=0.0, S11S33=-0.0, S11=1.0, S12=1.3333, S13=1.3333, S11S22=2.0
  Exact total scalar strain lengthscale: L^(3)_SS / eta = 8.000000 * c_0
  Exact smooth-flow boost over Fouxon (2022) Eq. (70): I_exact/I_foux = 1.526209 (+52.62%)
  Exact quadrupole C_2^0/C_0^0: exact k3=0 = -0.10687 vs Fouxon = -0.44721 [Ireland DNS St=3: -0.100]
  Exact hexadecapole C_4^0/C_0^0: exact k3=0 = -0.13420 vs Fouxon = +0.00000 [Ireland DNS St=3: -0.065..-0.085]
  Exact angular peak at theta = 54.74 deg (f/I = 1.1349 vs equator 0.9828)

[Theorem 1C] Exact 1D reduction of bidisperse linear-filter structure-function double integral:
  2D double integral = 0.131407003, exact 1D reduction = 0.131407028 (rel diff 1.89e-07)

[Theorem 2] 3D-to-2D Fast-Settling Caustic Reduction & 2D Horizontal Riccati Rate:
  Exact 3x3 block lower-triangular eigenvalue decoupling residual: 5.55e-17
  QR-stabilized 2D horizontal Riccati SDE (47.6s):
  D=c0*Fr | Phi_2D(SDE)   +/-err | J_1D_exact | Phi/J_1D | sqrt(D)*Phi/J1D | Fit_err
     0.10 |  1.2202e-02  4.0e-04 | 5.0235e-03 |    2.429 |          0.7681 |  +1.18%
     0.12 |  1.8884e-02  4.3e-04 | 8.5542e-03 |    2.208 |          0.7647 |  +3.32%
     0.15 |  3.0402e-02  6.6e-04 | 1.4529e-02 |    2.093 |          0.8104 |  +0.13%
     0.20 |  4.8274e-02  7.2e-04 | 2.4745e-02 |    1.951 |          0.8724 |  -2.47%
     0.40 |  9.6890e-02  9.3e-04 | 5.8009e-02 |    1.670 |          1.0564 |  -3.05%
     0.60 |  1.2993e-01  1.1e-03 | 8.1342e-02 |    1.597 |          1.2372 |  -3.64%
     1.00 |  1.7315e-01  1.1e-03 | 1.1398e-01 |    1.519 |          1.5192 |  -2.05%
     2.00 |  2.4198e-01  1.4e-03 | 1.6452e-01 |    1.471 |          2.0800 |  -0.63%
  Measured small-D instanton action S_2D (with Goldstone sqrt(D)): 0.3452 [exact theorem: 1/3 = 0.3333]
  Vorticity ablation at D=0.20: full (w=1) = 4.8274e-02, zero-vorticity (w=0) = 1.2732e-01 (2.64x)

[Theorem 3] Tilted Localized Viscous Strain-Sheet Caustic Cutoff & Ballistic Theorem:
  Ballistic Jacobian convergence to sqrt(1+(2/beta)e^(-xi^2/2)) at beta=1 (alpha=100,400,1600): 1.658e-01 -> 9.010e-02 -> 4.710e-02 (ratio 1.84, 1.91; exact 2.00)
  Localized Gaussian strain sheet caustic windows [alpha_min, alpha_max] vs beta = F_p cos^2(psi) / c_l^2:
    beta=0.05: alpha_min= 0.329, alpha_max= >50.0
    beta=0.10: alpha_min= 0.402, alpha_max= >50.0
    beta=0.20: alpha_min= 0.572, alpha_max= >50.0
    beta=0.30: alpha_min= 0.821, alpha_max= >50.0
    beta=0.40: alpha_min= 1.265, alpha_max= 47.69
    beta=0.45: alpha_min= 1.674, alpha_max= 27.41
    beta=0.50: alpha_min= 2.490, alpha_max= 14.41
    beta=0.52: alpha_min= 3.210, alpha_max= 10.20
  Verified NO caustic at any alpha in [0.5, 100] for beta in {0.55, 0.70, 1.00, 2.00} (saddle-node cutoff beta_crit ~ 0.531).
  Verified NO caustic for sudden in-sheet release above exact undamped ceiling beta_max = 2.0.

==============================================================================
PART II: SIX INDIRECT/ANCILLARY DNS BENCHMARKS (NOT SETTLING SLING SHARE)
==============================================================================

[DNS-1] Ireland et al. (2016) R_l=398, Fr=0.052 single-particle acceleration variances (0 free params):
        MAE horiz = 5.7%, vert = 5.7% (14 St points) [tests smooth accel; NOT slings]
[DNS-2] Ireland et al. (2016) R_l=398, Fr=0.052 strain timescale T_SS^p (L=8*c0*eta, c0=1.55):
        MAE(all 14) = 11.6%, MAE(St>=1) = 7.7% [constrains c0; NOT slings]
[DNS-3] Ireland et al. (2016) R_l=398 TOTAL S_-par(0.25 eta bin, R_eff=0.3427 eta):
        MAE(Fr=inf) = 13.3%, MAE(Fr=0.052) = 10.8%
        Model f_sling at Fr=0.052 is only 2.8% max for St<=1 (10.4% at St=3),
        smaller than/comparable to the 10.8% total-speed MAE -> tests smooth baseline, NOT settling sling share.
[DNS-4] Batge et al. (2023) Re_l=271, Fr=inf 1D sling rate F*tau_K: MAE = 5.4% (St=0.1..0.5) [zero gravity]
[DNS-5] Falkovich & Pumir (2007) R_l=105 single-particle blowup gravity ratio f_bu(0.4)/f_bu(5):
        DNS=0.84->0.55, Mod=0.84->0.41 (MAE=17.5%) [moderate Fr=0.4, NOT contact speed share]
[DNS-6] Vosskuhle (2014) St=0.30, Fr=inf: Gamma/(u_eta R^2) = 1.32 [DNS: 1.30] (model f_sling=30.7% at Fr=inf)
        Codispoti (2026) Table II (7 bidisp pairs, Fr=inf, rho_p/rho_f=800): MAE = 14.9%
        Codispoti Fr=0.173/Fr=inf total kernel ratio (qualitative direction check): diag(1,1)=0.42 (<1), off(0.3,1)=2.79 (>1)

==============================================================================
PART III: UNTESTED MODEL ESTIMATES FOR SETTLING SLING SHARE (Re_l = 10^4)
==============================================================================

[Table 1] Baseline (untested model estimate) monodisperse f_sling at Re_lambda = 10^4:
    eps     Fr | 10um  12um  15um  18um  20um  22um  25um  30um  35um  40um 
     10  0.009 |  0.0%  0.0%  0.0%  0.0%  0.0%  0.1%  0.1%  0.4%  0.4%  0.2%
     50  0.030 |  0.0%  0.0%  0.1%  0.8%  1.7%  3.0%  5.0%  6.6%  5.4%  2.6%
    100  0.051 |  0.0%  0.1%  0.8%  3.6%  6.6%  9.7% 12.9% 12.8%  9.3%  4.6%
    200  0.086 |  0.1%  0.6%  3.9% 11.5% 17.0% 20.9% 22.9% 18.9% 12.8%  7.2%
    400  0.144 |  0.5%  2.8% 12.4% 24.6% 29.8% 32.0% 31.0% 23.9% 18.3% 17.9%
    700  0.219 |  2.0%  8.0% 23.3% 34.5% 37.4% 37.4% 34.7% 28.4% 29.5% 34.6%
   1000  0.287 |  4.1% 13.5% 30.4% 39.0% 40.1% 39.1% 36.2% 34.6% 39.7% 46.2%
   2000  0.482 | 13.0% 27.4% 40.5% 42.9% 41.9% 40.6% 43.2% 51.8% 60.5% 66.1%

[Table 2] Full Low / Base / High monodisperse >=10% radius windows inside [10, 40] um (Re_l = 10^4):
  eps=  10 cm^2/s^3 (Fr=0.009):
    Low : peak= 0.0% at r=27.8um | f_sling>=10%: NONE (<10% everywhere)
    Base: peak= 0.4% at r=33.4um | f_sling>=10%: NONE (<10% everywhere)
    High: peak= 4.9% at r=40.0um | f_sling>=10%: NONE (<10% everywhere)
  eps=  50 cm^2/s^3 (Fr=0.030):
    Low : peak= 0.7% at r=26.0um | f_sling>=10%: NONE (<10% everywhere)
    Base: peak= 6.6% at r=30.0um | f_sling>=10%: NONE (<10% everywhere)
    High: peak=23.2% at r=35.4um | f_sling>=10%: [22.6, 40.0+] um
  eps= 100 cm^2/s^3 (Fr=0.051):
    Low : peak= 2.4% at r=24.8um | f_sling>=10%: NONE (<10% everywhere)
    Base: peak=13.6% at r=27.2um | f_sling>=10%: [22.2, 34.1] um (bounded)
    High: peak=32.4% at r=29.2um | f_sling>=10%: [18.3, 40.0+] um
  eps= 200 cm^2/s^3 (Fr=0.086):
    Low : peak= 6.1% at r=23.4um | f_sling>=10%: NONE (<10% everywhere)
    Base: peak=22.9% at r=24.8um | f_sling>=10%: [17.5, 37.4] um (bounded)
    High: peak=42.0% at r=25.8um | f_sling>=10%: [15.1, 40.0+] um
  eps= 400 cm^2/s^3 (Fr=0.144):
    Low : peak=12.2% at r=21.8um | f_sling>=10%: [18.7, 25.7] um (bounded)
    Base: peak=32.2% at r=22.8um | f_sling>=10%: [14.4, 40.0+] um
    High: peak=49.6% at r=23.0um | f_sling>=10%: [12.7, 40.0+] um
  eps= 700 cm^2/s^3 (Fr=0.219):
    Low : peak=17.5% at r=20.8um | f_sling>=10%: [15.4, 28.7] U [37.3, 40.0+] um
    Base: peak=37.7% at r=21.0um | f_sling>=10%: [12.5, 40.0+] um
    High: peak=54.3% at r=40.0um | f_sling>=10%: [11.0, 40.0+] um
  eps=1000 cm^2/s^3 (Fr=0.287):
    Low : peak=23.3% at r=40.0um | f_sling>=10%: [13.9, 40.0+] um
    Base: peak=46.2% at r=40.0um | f_sling>=10%: [11.4, 40.0+] um
    High: peak=63.4% at r=40.0um | f_sling>=10%: [10.0, 40.0+] um

  Global monodisperse onset dissipation over r in [10, 40] um (Re_l = 10^4):
    Entire band stays <10% everywhere for eps <=   17.0 cm^2/s^3 (Fr = 0.013) [High edge hits 10%]
    Base case first reaches 10% at        eps =    72.8 cm^2/s^3 (Fr = 0.040)
    Entire band reaches >=10% (Low>=10%)  eps >=  318.2 cm^2/s^3 (Fr = 0.121)
    Entire band reaches >=25% (Low>=25%)  eps >= 1073.3 cm^2/s^3 (Fr = 0.302)

[Table 3] Monodisperse critical dissipation eps_crit [cm^2/s^3] (Re_l=400 Base vs Re_l=10^4 [High-edge, Base, Low-edge]):
  r[um]     Fp | eps10(400) eps25(400) |     eps10(1e4) [Hi, Base, Lo] | eps25(1e4) eps50(1e4)
     10  0.009 |     3367.0     6856.8 | [  1017.0,   1663.5,   3524.3] |     3657.0     >31600
     12  0.028 |     1637.3     3338.8 | [   493.4,    809.4,   1729.2] |     1781.4     >31600
     15  0.106 |      694.4     1425.2 | [   207.0,    343.8,    760.6] |      761.3    19408.3
     18  0.317 |      365.0      763.9 | [   105.2,    181.1,    436.8] |      409.1     9421.8
     20  0.596 |      264.8      569.8 | [    73.1,    131.1,    350.7] |      306.0     6290.7
     25  2.274 |      163.9      426.4 | [    37.7,     80.6,    365.2] |      234.4     2910.7
     30  6.790 |      151.7      607.4 | [    24.7,     74.1,    819.8] |      475.9     1872.9
     35 17.122 |      220.4      596.9 | [    18.8,    114.7,    793.8] |      579.5     1399.7
     40 38.152 |      300.8      534.3 | [    17.0,    264.1,    556.6] |      517.7     1130.5

[Table 4] Bidisperse 4-way speed breakdown & critical size mismatch |Delta r|_crit [Low, Base, High] (Re_l=10^4):
   r1  eps    Fr |  f_mono[Lo,Ba,Hi] |   dr_10 [Lo, Ba, Hi] um | dr25(Ba) |  At dr=2um [cm/s] Ba(sh/set/acc/sl) & f_sl[Lo,Ba,Hi]
   15  100 0.051 | [ 0.2, 0.8, 2.4]% | [ 0.00,  0.00,  0.00] um |     ---  | 0.008/0.18/0.031/0.000 [ 0.0, 0.1, 0.3]%
   15  400 0.144 | [ 3.9,12.4,24.3]% | [ 0.00,  0.21,  1.06] um |     ---  | 0.016/0.18/0.077/0.008 [ 1.1, 3.7, 7.8]%
   15 1000 0.287 | [13.4,30.4,46.0]% | [ 0.52,  6.59, 14.00] um |   0.43um | 0.026/0.18/0.137/0.041 [ 6.4,15.6,25.8]%
   20  100 0.051 | [ 1.5, 6.6,15.8]% | [ 0.00,  0.00,  0.14] um |     ---  | 0.011/0.24/0.039/0.002 [ 0.1, 0.7, 1.8]%
   20  400 0.144 | [11.4,29.8,46.7]% | [ 0.15,  1.66,  4.87] um |   0.20um | 0.021/0.24/0.092/0.025 [ 2.9, 9.1,17.2]%
   20 1000 0.287 | [20.7,40.1,54.4]% | [ 1.49,  5.99, 12.27] um |   1.02um | 0.034/0.24/0.158/0.071 [ 8.9,20.1,30.9]%
   25  100 0.051 | [ 2.4,12.9,29.3]% | [ 0.00,  0.09,  0.39] um |     ---  | 0.013/0.30/0.050/0.004 [ 0.2, 1.2, 3.5]%
   25  400 0.144 | [10.6,31.0,48.8]% | [ 0.10,  1.39,  4.28] um |   0.20um | 0.026/0.30/0.109/0.029 [ 2.2, 8.4,16.5]%
   25 1000 0.287 | [16.8,36.2,50.5]% | [ 0.61,  4.73, 10.44] um |   0.56um | 0.040/0.30/0.180/0.064 [ 5.9,15.7,25.4]%
   30  400 0.144 | [ 5.8,23.9,42.8]% | [ 0.00,  0.60,  2.66] um |     ---  | 0.029/0.35/0.129/0.020 [ 0.9, 5.1,11.6]%
   30 1000 0.287 | [12.0,34.6,51.2]% | [ 0.25,  4.21, 10.07] um |   0.43um | 0.046/0.35/0.203/0.064 [ 3.8,13.6,24.1]%
   35 1000 0.287 | [15.1,39.7,56.6]% | [ 0.39,  4.71, 10.29] um |   0.56um | 0.051/0.41/0.220/0.079 [ 4.6,14.6,25.3]%
  Global High-edge worst case at eps=100 over r1 in [10,38]um: max |dr|_crit(10%) = 0.44 um, max f_sling(dr=2um) = 3.7%

[Table 5] Full Monodisperse Uncertainty Bands [Low, Base, High] at Re_lambda = 10^4:
  eps=  10: r=15:[ 0.0, 0.0, 0.0]%  r=20:[ 0.0, 0.0, 0.1]%  r=25:[ 0.0, 0.1, 0.7]%  r=30:[ 0.0, 0.4, 2.1]%  r=40:[ 0.0, 0.2, 4.9]%
  eps=  50: r=15:[ 0.0, 0.1, 0.4]%  r=20:[ 0.3, 1.7, 5.1]%  r=25:[ 0.7, 5.0,14.8]%  r=30:[ 0.5, 6.6,21.3]%  r=40:[ 0.0, 2.6,21.9]%
  eps= 100: r=15:[ 0.2, 0.8, 2.4]%  r=20:[ 1.5, 6.6,15.8]%  r=25:[ 2.4,12.9,29.3]%  r=30:[ 1.5,12.8,32.3]%  r=40:[ 0.0, 4.6,26.0]%
  eps= 200: r=15:[ 1.0, 3.9, 9.4]%  r=20:[ 4.9,17.0,32.3]%  r=25:[ 5.9,22.9,41.9]%  r=30:[ 3.2,18.9,39.1]%  r=40:[ 0.2, 7.2,27.8]%
  eps= 400: r=15:[ 3.9,12.4,24.3]%  r=20:[11.4,29.8,46.7]%  r=25:[10.6,31.0,48.8]%  r=30:[ 5.8,23.9,42.8]%  r=40:[ 4.5,17.9,39.7]%
  eps=1000: r=15:[13.4,30.4,46.0]%  r=20:[20.7,40.1,54.4]%  r=25:[16.8,36.2,50.5]%  r=30:[12.0,34.6,51.2]%  r=40:[23.3,46.2,63.4]%

[Table 6] Scale-Separated K62 Log-Normal Cloud-Parcel Intermittency [Low, Base, High] (ZERO double-counting):
  Mean eps_bar =  50 cm^2/s^3 (outer sigma^2=1.28, inner Re_l,parcel=400):
    r1=20um, dr=0.0um: hom=[ 0.3, 1.7, 5.1]% | K62 speed=[ 0.9, 2.7, 6.0]% | K62 flux=[ 2.8, 7.1,13.9]%
    r1=25um, dr=0.0um: hom=[ 0.7, 5.0,14.8]% | K62 speed=[ 1.2, 4.9,11.8]% | K62 flux=[ 3.5,11.5,23.2]%
    r1=20um, dr=1.0um: hom=[ 0.0, 0.2, 0.5]% | K62 speed=[ 0.1, 0.3, 0.7]% | K62 flux=[ 0.3, 0.8, 1.7]%
    r1=20um, dr=2.0um: hom=[ 0.0, 0.1, 0.3]% | K62 speed=[ 0.1, 0.2, 0.5]% | K62 flux=[ 0.2, 0.5, 1.0]%
    r1=25um, dr=2.0um: hom=[ 0.0, 0.3, 0.9]% | K62 speed=[ 0.1, 0.3, 0.8]% | K62 flux=[ 0.2, 0.8, 2.0]%
  Mean eps_bar = 100 cm^2/s^3 (outer sigma^2=1.28, inner Re_l,parcel=400):
    r1=20um, dr=0.0um: hom=[ 1.5, 6.6,15.8]% | K62 speed=[ 2.6, 6.7,13.4]% | K62 flux=[ 6.8,15.1,25.9]%
    r1=25um, dr=0.0um: hom=[ 2.4,12.9,29.3]% | K62 speed=[ 3.0,10.3,21.3]% | K62 flux=[ 7.0,19.2,33.6]%
    r1=20um, dr=1.0um: hom=[ 0.2, 1.0, 2.7]% | K62 speed=[ 0.4, 1.1, 2.4]% | K62 flux=[ 1.2, 3.0, 5.7]%
    r1=20um, dr=2.0um: hom=[ 0.1, 0.7, 1.8]% | K62 speed=[ 0.3, 0.9, 1.8]% | K62 flux=[ 0.7, 1.9, 3.7]%
    r1=25um, dr=2.0um: hom=[ 0.2, 1.2, 3.5]% | K62 speed=[ 0.3, 1.1, 2.5]% | K62 flux=[ 0.8, 2.5, 5.3]%
  Mean eps_bar = 400 cm^2/s^3 (outer sigma^2=1.28, inner Re_l,parcel=400):
    r1=20um, dr=0.0um: hom=[11.4,29.8,46.7]% | K62 speed=[11.3,22.5,35.0]% | K62 flux=[19.2,32.8,45.6]%
    r1=25um, dr=0.0um: hom=[10.6,31.0,48.8]% | K62 speed=[12.8,27.6,42.1]% | K62 flux=[18.2,34.9,49.0]%
    r1=20um, dr=1.0um: hom=[ 4.1,12.4,22.7]% | K62 speed=[ 3.9, 8.5,14.6]% | K62 flux=[ 8.7,16.6,25.4]%
    r1=20um, dr=2.0um: hom=[ 2.9, 9.1,17.2]% | K62 speed=[ 3.1, 6.7,11.6]% | K62 flux=[ 6.2,12.3,19.4]%
    r1=25um, dr=2.0um: hom=[ 2.2, 8.4,16.5]% | K62 speed=[ 2.9, 7.2,12.8]% | K62 flux=[ 5.1,11.7,19.3]%

[Table 7] One-at-a-Time Sensitivity Audit of ALL Secondary & Primary Closure Constants (Re_l = 10^4):
  Baseline: A:(100,25,25)=12.9%  B:(400,20,20)=29.8%  C:(1000,40,40)=46.2%  D:(400,20,22)= 9.1%  E:(1000,20,22)=20.1%
  Perturbation               | A:(100,25,25)  | B:(400,20,20)  | C:(1000,40,40) | D:(400,20,22)  | E:(1000,20,22)
  C_sl [3.2, 5.2]            | [10.1, 15.4]%  | [24.4, 34.4]%  | [39.5, 51.5]%  | [ 7.1, 11.1]%  | [16.1, 23.8]% 
  c_ell [2.8, 4.8]           | [ 8.7, 16.0]%  | [26.2, 31.7]%  | [35.0, 53.2]%  | [ 7.5, 10.1]%  | [17.7, 21.4]% 
  Lambda [3.0, 6.0]          | [11.5, 13.9]%  | [29.3, 30.2]%  | [38.0, 50.7]%  | [ 8.9,  9.4]%  | [19.8, 20.4]% 
  Delta_int [0.10, 0.00]     | [10.5, 12.9]%  | [25.6, 29.8]%  | [42.2, 46.2]%  | [ 7.6,  9.1]%  | [18.0, 20.1]% 
  BFW 5-param [-1, +1]sig    | [ 7.7, 20.0]%  | [21.1, 39.2]%  | [43.4, 49.0]%  | [ 6.1, 13.0]%  | [15.5, 25.1]% 
  BFW all 7-param [-1,+1]s   | [ 7.5, 20.4]%  | [20.5, 40.1]%  | [42.6, 50.0]%  | [ 5.9, 13.5]%  | [14.8, 26.1]% 
  c0_spec [1.35, 1.75]       | [13.1, 12.7]%  | [29.8, 29.7]%  | [45.4, 46.9]%  | [ 9.2,  9.1]%  | [20.1, 20.1]% 
  F_3d_A [0.35, 0.75]        | [12.6, 13.1]%  | [29.1, 30.4]%  | [45.1, 47.2]%  | [ 8.9,  9.4]%  | [19.3, 20.9]% 
  rg_cross [6.0, 2.0]        | [12.9, 12.9]%  | [29.8, 29.8]%  | [43.5, 48.4]%  | [ 9.1,  9.1]%  | [20.1, 20.1]% 
  d_eff_k [12.0, 4.0]        | [12.9, 12.9]%  | [29.8, 29.8]%  | [40.7, 51.7]%  | [ 9.1,  9.1]%  | [20.1, 20.1]% 
  ell_sh_k [0.5, 2.0]        | [12.8, 13.0]%  | [29.5, 30.1]%  | [42.8, 48.9]%  | [ 9.0,  9.3]%  | [19.8, 20.5]% 
  ell_2d_k [1.0, 3.0]        | [12.9, 12.9]%  | [29.8, 29.8]%  | [44.3, 47.6]%  | [ 9.1,  9.1]%  | [20.1, 20.1]% 
  sig2_a [1.0, 4.0]          | [12.8, 12.9]%  | [29.7, 29.9]%  | [46.1, 46.2]%  | [ 8.8,  9.5]%  | [19.6, 20.6]% 
  sig2_b [0.75, 3.0]         | [12.9, 12.9]%  | [29.8, 29.8]%  | [46.1, 46.2]%  | [ 9.1,  9.2]%  | [20.0, 20.3]% 
  shear_Sv0 [4.0, 12.0]      | [13.2, 12.7]%  | [30.0, 29.7]%  | [47.3, 45.5]%  | [ 9.1,  9.1]%  | [20.1, 20.1]% 
  RDF (g-1)x[1.5, 0.6]       | [ 9.6, 17.7]%  | [23.0, 39.0]%  | [36.7, 58.1]%  | [ 7.2, 11.7]%  | [15.4, 26.6]% 
  Full band including BFW b+/-0.04 & gamma+/-1.2: A(100,25)=[2.3,29.9]%, B(400,20)=[11.1,47.6]%

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 99.61 s.
==============================================================================
```

---

## Sources

Every source listed below was directly opened and inspected from its primary arXiv LaTeX/figure source or PDF:

1. W. W. Grabowski and L.-P. Wang (2013), *Growth of Cloud Droplets in a Turbulent Environment*, Annu. Rev. Fluid Mech. **45**, 293–324. DOI: `10.1146/annurev-fluid-011212-140750`, URL: <https://research.me.udel.edu/lwang/reprints/Grabowski_Wang_ARFM_2013.pdf>
2. T. Bätge, I. Fouxon, and M. Wilczek (2023), *Quantitative prediction of sling events in turbulence at high Reynolds numbers*, Phys. Rev. Lett. **131**, 054001. DOI: `10.1103/physrevlett.131.054001`, arXiv: `2208.05384`, URL: <https://arxiv.org/abs/2208.05384>
3. M. Voßkuhle, A. Pumir, E. Lévêque, and M. Wilkinson (2014), *Prevalence of the sling effect for enhancing collision rates in turbulent suspensions*, J. Fluid Mech. **749**, 841–852. arXiv: `1307.6853`, URL: <https://arxiv.org/abs/1307.6853>
4. P. J. Ireland, A. D. Bragg, and L. R. Collins (2016), *The effect of Reynolds number on inertial particle dynamics in isotropic turbulence. Part II: Simulations with gravitational effects*, J. Fluid Mech. **796**, 659–711. arXiv: `1507.07022`, URL: <https://arxiv.org/abs/1507.07022>
5. L. A. Codispoti, D. W. Meyer, and P. Jenny (2025), *Dissecting inertial clustering and sling dynamics in high-Reynolds number particle-laden turbulence*, Phys. Fluids. arXiv: `2410.14549`, URL: <https://arxiv.org/abs/2410.14549>
6. L. A. Codispoti, D. W. Meyer, and P. Jenny (2026), *Polydisperse collision kernels in droplet-laden turbulence with implications for rain formation*, Phys. Rev. Fluids **11**, 064601. DOI: `10.1103/kxxm-ghty`, arXiv: `2507.15326`, URL: <https://arxiv.org/abs/2507.15326>
7. G. Falkovich and A. Pumir (2007), *Sling effect in collisions of water droplets in turbulent clouds*, J. Atmos. Sci. **64**, 4497–4505. arXiv: `nlin/0605040`, URL: <https://arxiv.org/abs/nlin/0605040>
8. G. P. Bewley, E.-W. Saw, and E. Bodenschatz (2013), *Observation of the sling effect*, New J. Phys. **15**, 083051. arXiv: `1312.2901`, URL: <https://arxiv.org/abs/1312.2901>
9. I. Fouxon, Y. Park, R. Harduf, and C. Lee (2015), *Inhomogeneous distribution of droplets in cloud turbulence*, Phys. Rev. Lett. **114**, 114501. arXiv: `1409.6819`, URL: <https://arxiv.org/abs/1409.6819>
10. I. Fouxon, S. Lee, and C. Lee (2022), *Intermittency and collisions of fast sedimenting droplets in turbulence*, Phys. Rev. Fluids **7**, 124301. arXiv: `2205.06972`, URL: <https://arxiv.org/abs/2205.06972>
11. J. Bec, H. Homann, and S. S. Ray (2014), *Gravity-driven enhancement of heavy particle clustering in turbulent flow*, Phys. Rev. Lett. **112**, 184501. arXiv: `1401.1306`, URL: <https://arxiv.org/abs/1401.1306>
12. K. Gustavsson, S. Vajedi, and B. Mehlig (2014), *Clustering of particles falling in a turbulent flow*, Phys. Rev. Lett. **112**, 214501. arXiv: `1401.0513`, URL: <https://arxiv.org/abs/1401.0513>
13. R. Dhariwal and A. D. Bragg (2018), *Small-scale dynamics of settling, bidisperse particles in turbulence*, J. Fluid Mech. **839**, 594–620. arXiv: `1709.00511`, URL: <https://arxiv.org/abs/1709.00511>
14. M. Momenifar, R. Dhariwal, and A. D. Bragg (2019), *The influence of Reynolds and Froude number on the motion of settling, bidisperse inertial particles in turbulence*, J. Fluid Mech. **878**, 592–617. arXiv: `1808.01537`, URL: <https://arxiv.org/abs/1808.01537>
15. A. Bhatnagar (2020), *Statistics of relative velocity for particles settling under gravity in a turbulent flow*, Phys. Rev. E **101**, 053103. arXiv: `2001.02724`, URL: <https://arxiv.org/abs/2001.02724>
16. A. Bhatnagar, V. Pandey, P. Perlekar, and D. Mitra (2022), *Rate of formation of caustics in heavy particles advected by turbulence*, Phil. Trans. R. Soc. A **380**, 20210086. arXiv: `2110.02568`, URL: <https://arxiv.org/abs/2110.02568>
17. J. Meibohm, K. Gustavsson, and B. Mehlig (2023), *Caustics in turbulent aerosols form along the Vieillefosse line at weak particle inertia*. arXiv: `2207.14190`, URL: <https://arxiv.org/abs/2207.14190>
18. J. Meibohm, L. Sundberg, B. Mehlig, and K. Gustavsson (2024), *Caustic formation in a non-Gaussian model for turbulent aerosols*. arXiv: `2307.10689`, URL: <https://arxiv.org/abs/2307.10689>
19. M. Wilkinson, B. Mehlig, and V. Bezuglyy (2006), *Caustic activation of rain showers*, Phys. Rev. Lett. **97**, 048501. arXiv: `cond-mat/0604166`, URL: <https://arxiv.org/abs/cond-mat/0604166>
20. A. Pumir and M. Wilkinson (2016), *Collisional Aggregation due to Turbulence*. arXiv: `1508.01538`, URL: <https://arxiv.org/abs/1508.01538>
21. J. Bec, K. Gustavsson, and B. Mehlig (2024), *Statistical models for the dynamics of heavy particles in turbulence*. arXiv: `2304.01312`, URL: <https://arxiv.org/abs/2304.01312>

---

## Comparison with known results

1. **Fouxon, Park, Harduf & Lee (2015, `1409.6819`) and Fouxon, Lee & Lee (2022, `2205.06972`):** Theorem 1B directly corrects a mathematical omission in Fouxon et al. (2022) Eq. (70) and Appendix `gradients` (L1568): retaining the non-vanishing horizontal gradient of vertical velocity ($\kappa_{zxzx} = \kappa_{zyzy} = 4 c_0 Fr/\tau$) boosts the fast-settling smooth contact speed by $+52.62\%$, moves the angular maximum to mid-latitude bands at $\theta = 54.74^\circ$, corrects the quadrupole spherical-harmonic ratio $C_2^0/C_0^0$ from $-0.44721$ to $-0.10687$ (matching Ireland et al. 2016 Fig. 12a DNS $-0.100$ at $St=3$), and predicts a negative hexadecapole $C_4^0/C_0^0 = -0.13420$ vs. Fouxon's $0$ (consistent with Ireland et al. Fig. 12b: $-0.065$ to $-0.085$). Theorem 2 extends the $k_3=0$ reduction to the nonlinear 2D horizontal Riccati caustic regime, proving the instanton action $S_{\mathrm{2D}} = \frac{1}{3}$ and $SO(2)$ Goldstone prefactor $D_{\mathrm{2D}}^{-1/2}$.
2. **Ireland, Bragg & Collins (2016, `1507.07022`), Bec, Homann & Ray (2014, `1401.1306`), and Falkovich & Pumir (2007, `nlin/0605040`):** Theorem 1B upgrades Ireland et al.'s qualitative strain-timescale ordering (Eq. 3.3) to exact rational ratios $0:0:1:\frac{4}{3}:\frac{4}{3}:2$ and $L^{(3)}_{SS}=8c_0\eta$ (`[DNS-2]`: $7.7\%$ MAE for $St\ge 1$), while Theorem 1C reproduces their horizontal and vertical $Fr=0.052$ acceleration variances to $5.7\%$ MAE with zero free parameters (`[DNS-1]`). Together, Theorems 2 and 3 provide the mechanism unifying Falkovich & Pumir's large-$St$ suppression plateau at $Fr = 0.4$ (`[DNS-5]`), the suppression of caustics at $Fr = 0.01$–$0.05$ in Ireland et al. and Bec et al., and the large-$St$ re-emergence of horizontal 2D caustics at $Fr \approx 0.3$. Crucially, however, neither Ireland et al. nor Bec et al. decomposed settling $S_{-\parallel}^p$ into sling vs. smooth shares (and Falkovich & Pumir's $K_{\mathrm{sling}}$ was explicitly defined only up to an unknown constant), so our settling $f_{\mathrm{sling}}$ predictions remain untested against direct settling sling-share DNS.
3. **Bätge, Fouxon & Wilczek (2023, `2208.05384`):** Our closure reduces to Bätge et al.'s Eq. (S22) as $Fr \to \infty$ (`[DNS-4]`: $5.4\%$ MAE at $Re_\lambda = 271$) and introduces gravitational suppression analytically via Theorems 2 and 3. Whereas Bätge et al.'s zero-gravity SI §S4 estimated that high $Re_\lambda = 10^4$ could make slings important even at $St = 0.15$, our untested model estimates with gravity indicate that at $\epsilon = 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr = 0.051$) the monodisperse $10\%$ threshold is parameter-band conditional (`Low` stays $\le 2.4\%$ everywhere, `Base` yields $r \in [22.2, 34.1]\,\mu\mathrm{m}$, `High` yields $[18.3, 40.0^+]\,\mu\mathrm{m}$) and disappears across the entire band for $|\Delta r| \ge 0.5\,\mu\mathrm{m}$; guaranteed $\ge 10\%$ monodisperse sling shares across the entire low–high band require $\epsilon \ge 318.2\,\mathrm{cm}^2\,\mathrm{s}^{-3}$ ($Fr \ge 0.121$).
4. **Voßkuhle et al. (2014, `1307.6853`), Codispoti et al. (2025, `2410.14549`; 2026, `2507.15326`), and Bewley, Saw & Bodenschatz (2013, `1312.2901`):** At zero gravity ($Fr = \infty$), our closure matches Voßkuhle et al.'s normalized total collision kernel at $St=0.30$ ($1.32$ vs. DNS $1.30$, with model non-settling $f_{\mathrm{sling}}=30.7\%$) and Codispoti et al.'s Table II bidisperse map at $Re_\lambda = 418$ to $14.9\%$ MAE (`[DNS-6]`), while matching the qualitative direction of Codispoti et al.'s single gravity run ($Fr = 0.173$, Fig. 10a: diagonal attenuation $0.42 < 1$ vs. off-diagonal enhancement $2.79 > 1$). Because Voßkuhle et al. and Codispoti et al. (2025) are strictly non-settling, Codispoti et al. (2026) reports only total kernel ratios at $Fr = 0.173$, and Bewley et al.'s experiment measures negative-gradient tail probabilities rather than contact-speed shares, direct validation of the settling sling share $f_{\mathrm{sling}}$ remains open.
5. **Dhariwal & Bragg (2018, `1709.00511`), Momenifar, Dhariwal & Bragg (2019, `1808.01537`), and Bhatnagar (2020, `2001.02724`):** Our untested model estimates for bidisperse critical mismatches $|\Delta r|_{\mathrm{crit}}(10\%)$ are qualitatively consistent with their total-velocity DNS dichotomy: at $Fr = 0.052$ ($\epsilon \approx 100\,\mathrm{cm}^2\,\mathrm{s}^{-3}$), differential settling dominates across the entire parameter band once $|\Delta r| \ge 0.5\,\mu\mathrm{m}$ (even at the `High` edge, $|\Delta r|_{\mathrm{crit}}(10\%) \le 0.44\,\mu\mathrm{m}$), whereas at $Fr \approx 0.29$ ($\epsilon = 1000\,\mathrm{cm}^2\,\mathrm{s}^{-3}$), both slings and gravity-enhanced non-caustic smooth differential accelerations remain active across microns of size mismatch (`[Low, Base, High]` $|\Delta r|_{\mathrm{crit}}(10\%) = [1.49, 5.99, 12.27]\,\mu\mathrm{m}$ at $r_1 = 20\,\mu\mathrm{m}$), with the smooth differential-acceleration piece now separated cleanly from the sling piece by Theorems 1A and 1C.
