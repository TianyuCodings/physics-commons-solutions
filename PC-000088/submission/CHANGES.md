# Revision Summary for Physics Commons PC-88 (Issue #11417)

This revision completely addresses all three reviewer requests from Issue `#11417` (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py` accordingly, and corrects bibliographic metadata verified directly from primary arXiv LaTeX sources.

---

## Response to Reviewer Request 1: Withdrawal of Nonparametric $(\Omega_p(R), \gamma(R))$ Recovery & Restriction to Stated Parametric Assumptions

> **Reviewer Request 1:** *Please withdraw the claim (Theorem 2b and the comparison section) that $\Omega_p(R)$ and $\gamma(R)$ can both be recovered from one snapshot, and limit identifiability to stated parametric assumptions such as constant values: for a single $m=2$ mode the slit data depend only on $\Omega_p(R)\sin\psi(R) + (\gamma(R)/2)\cos\psi(R)$, so adding $f(R)\cos\psi$ to $\Omega_p$ and $-2 f(R)\sin\psi$ to $\gamma$, for any $f$, leaves every slit unchanged, and the reported profile accuracy therefore rests on the smoothing regulariser.*

### Changes Made
1. **Withdrawn Claims (Result, Theorem 2b, Verification, Comparison):**
   - Completely withdrew the claim that nonparametric radial profiles $\Omega_p(R)$ and $\gamma(R)$ can both be recovered from a single snapshot.
   - Completely removed the regularized 2-field Volterra performance claim ("reducing $\Omega_p(R)$ RMS error by $9.3\text{–}32.5\times$ over stationary 1-field TWR": `6.749 -> 0.724` and `6.069 -> 0.187`) from `Result`, `Derivation`, `Verification`, and `Comparison with known results`.
2. **New Theorem 2a — Single-Mode Nonparametric Gauge Non-Identifiability & Abel Invertibility of $J_m(R)$:**
   - **Old equation / claim:** Asserted in Theorem 2 that wound spirals ($\psi'(R) \neq 0$) enable "regularized 2-field Volterra $(\Omega_p(R), \gamma(R))$ inversion."
   - **New derivation:** Proved explicitly from Theorem 1 that for any single $m$-armed mode $\delta\Sigma = A(R)\cos(m\phi+\psi(R))$ (with $u_{R,\rm eff} = 0$), every slit integral $W(y)$ depends on $(\Omega_p(R), \gamma(R))$ **exclusively through a single scalar radial function** $J_m(R)$:
     - Even $m$: $W(y) = -2\int_{|y|}^\infty A(R) J_m(R)\sin(m\arcsin(y/R)) R\,dR$ (odd in $y$), with $J_m(R) \equiv \Omega_p(R)\sin\psi(R) + \frac{\gamma(R)}{m}\cos\psi(R)$; for $m=2$,
       $$W(y) = -4y\int_{|y|}^{\infty} A(R)\,J_2(R)\,\frac{\sqrt{R^2-y^2}}{R}\,dR, \qquad J_2(R) = \Omega_p(R)\sin\psi(R) + \frac{1}{2}\gamma(R)\cos\psi(R).$$
     - Odd $m$: $W(y) = +2\int_{|y|}^\infty A(R) J_m(R)\cos(m\arcsin(y/R)) R\,dR$ (even in $y$), with $J_m(R) \equiv \Omega_p(R)\cos\psi(R) - \frac{\gamma(R)}{m}\sin\psi(R)$.
   - **Infinite-dimensional gauge nullspace:** Proved that $(\Omega_p, \gamma) \mapsto (\Omega_p + f(R)\cos\psi, \gamma - m f(R)\sin\psi)$ (even $m$) and $(\Omega_p + f(R)\sin\psi, \gamma + m f(R)\cos\psi)$ (odd $m$) satisfy $\Delta J_m(R) \equiv 0$ and leave $W(y)$ identically invariant for all $y \in \mathbb{R}$ and arbitrary $f(R)$.
   - **What IS nonparametrically identifiable:** Proved the closed-form Abel inverse for $m=2$:
     $$A(R)J_2(R) = -\frac{2R}{\pi}\frac{d}{dR}\int_R^\infty \frac{y\,h(y)}{\sqrt{y^2-R^2}}\,dy, \qquad h(y) \equiv \frac{1}{4y}\frac{d}{dy}\!\left(\frac{W(y)}{y}\right),$$
     showing $J_2(R)$ alone is uniquely identifiable while the complementary gauge combination $K_2(R) = \Omega_p\cos\psi - \frac{1}{2}\gamma\sin\psi$ is completely unconstrained.
3. **New Theorem 2b — Parametric Identifiability Dichotomy:**
   - Restricted simultaneous $(\Omega_p, \gamma)$ identifiability strictly to stated finite-dimensional parametric families $\mathcal{V}_\Omega \times \mathcal{V}_\gamma$ whose intersection with the gauge nullspace is $\{0\}$: straight bars ($\psi = \mathrm{const}$) remain unidentifiable even for constant $(\Omega_p, \gamma)$ ($|\rho_{PQ}| = 1$ at generic angles $\sin(2m\phi_b)\neq 0$, $Q\equiv 0$ at $\phi_b=45^\circ$ for $m=2$; $\Omega_p^{\rm TW} = \Omega_p - \frac{\gamma}{m}\cot(m\phi_b)$), whereas wound spirals ($\psi'(R) \neq 0$) are uniquely identifiable without regularization for constant $(\Omega_p, \gamma)$ and low-order polynomial models spanning sufficient winding phase.
4. **Verification Numbers (`verify.py` Check 2):**
   - Gauge invariance with $f(R) = 15 + 5 e^{-(R-4)^2/4}$: $\max|W_{\rm shift} - W|/\max|W| = 2.122\times 10^{-15}$ ($m=2$) and $4.436\times 10^{-15}$ ($m=3$).
   - $J_2(R)$ Volterra identity: relative error `2.299e-15`; direct closed-form Abel inversion of $J_2(R)$ on $[1.5, 7.5]$ kpc (no regularizer): RMS relative error `1.383e-03`.
   - Half-rank deficiency of the unregularized 2-field quadrature operator $K_2 = [K_p, K_q]$ ($40\times 52$, $N_r = 26$): $\sigma_{N_r+1}/\sigma_1 = 8.848\times 10^{-17}$.
   - Direct demonstration of smoothing-regularizer blindness: adding a gauge mode $f = 15\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ to the previous linear-$\Omega_p$/constant-$\gamma$ benchmark leaves $W(y)$ unchanged (`rel_diff = 1.14e-14`) and yields the identical regularized solution (`max diff = 2.02e-09`), causing the true RMS errors to jump from `(0.187, 0.335)` to `(9.896, 22.552)` — proving the prior profile accuracy rested strictly on the regularizer.
   - Unregularized parametric OLS recovery ($m=2, \alpha=20^\circ$): constant $(\Omega_p, \gamma)$ ($p=2$, $\kappa_F = 1.07$, resid `3.95e-15`), linear $\Omega_p(R)$ + constant $\gamma$ ($p=3$, $\kappa_F = 3.01$, resid `5.57e-15`), and linear $\Omega_p(R)$ + linear $\gamma(R)$ ($p=4$, $\kappa_F = 3.61$, resid `4.22e-15`), all with max parameter error $\le 7.46\times 10^{-14}$.

---

## Response to Reviewer Request 2: Correction of Axisymmetric Radial Mass Drift $u_R(R)$ Parity, Bias, and Bounds

> **Reviewer Request 2:** *Please correct the statement that axisymmetric radial mass drift does not affect the fit: a radial velocity $u_R(R)$ adds $u_R y/R$ to $v_y$, so its contribution to $W(y)$ is odd in $y$, the same parity as $P$ and $Q$ for $m=2$, and it can bias both $\Omega_p$ and $\gamma$ unless it is modelled or bounded.*

### Changes Made
1. **Withdrawn Incorrect Statement:**
   - Removed the erroneous parenthetical on line 54 of the previous `SOLUTION.md`: *"(assuming $\partial_t\Sigma_0 = 0$; any axisymmetric radial mass drift adds an even-in-$x$ term that integrates to zero in $P, Q$ and shifts only the even-in-$y$ flux)"*.
2. **Generalized Theorem 1 & New Corollary 2:**
   - Incorporated the axisymmetric radial mass-flux term $\langle\Sigma v_R\rangle_\phi \equiv \Sigma_0(R)u_{R,\rm eff}(R)$ ($\partial_t\Sigma_0 = -\frac{1}{R}\partial_R(R\Sigma_0 u_{R,\rm eff})$) directly into Theorem 1:
     $$W(y) = \int_{|y|}^{\infty}\Big[\Omega_p(R)\,\Delta_x\Sigma - \gamma(R)\,\Delta_x\mathcal{J}_\phi[\delta\Sigma]\Big]R\,dR + W_{\rm drift}(y), \qquad W_{\rm drift}(y) = y\int_{-\infty}^{\infty}\frac{\Sigma_0(R)\,u_{R,\rm eff}(R)}{R}\,dx = 2y\int_{|y|}^{\infty}\frac{\Sigma_0(R)\,u_{R,\rm eff}(R)}{\sqrt{R^2-y^2}}\,dR.$$
   - Proved explicitly in Corollary 2 that adding $u_R(R)$ to $v_R$ adds $u_R(R) y/R$ to $v_y$ and injects $\Delta W_{\rm drift}(y) = W_{\rm drift,0}(y) + \delta W_{\rm drift,1}(y)$, where **both** terms are strictly **odd in $y$** — the **same parity** as $P(y)$ and $Q(y)$ for $m=2$ (and all even $m$).
   - Derived the bias laws:
     - Nonparametric Abel shift: $\Delta J_2(R) = \frac{R}{2 A(R)}\frac{d}{dR}\!\left(\frac{\Sigma_0 u_{R,\rm eff}}{R}\right)$.
     - Radial-advection equivalence for the cross term $\delta W_{\rm drift,1}(y)$: $\Delta\Omega_{p,\rm adv} = +u_R\psi'/m$, $\Delta\gamma_{\rm adv} = -\frac{1}{RA}(R u_R A)'$.
     - Parametric OLS bias $(\Delta\Omega_p, \Delta\gamma)^T = (\mathbf{X}^+ W_{\rm drift,0})_{\Omega,\gamma}$ and $L^\infty$ sensitivity-kernel upper bounds $|\Delta\Omega_p| \le u_{\max}\int |g_\Omega(R)|\,dR$, $|\Delta\gamma| \le u_{\max}\int |g_\gamma(R)|\,dR$.
   - Identified the near-collinearity between the PA-error template $S_{\rm PA}(y) = -y\int\Sigma_0(R)\frac{V_c(R)}{R}\,dx$ and uniform radial-drift template $S_{\rm drift}(y) = y\int\Sigma_0(R)\frac{dx}{R}$ ($\rho = -0.991197$): the 3-parameter estimator $W = \Omega_p P + \gamma Q + \beta_{\rm axi} S_{\rm PA}$ absorbs PA error and proportional radial drift $u_R \propto V_c$ simultaneously (with $\beta_{\rm axi} \approx \sin\delta\mathrm{PA} - u_R/V_c$), whereas general radially varying $u_R(R)$ still biases both $\Omega_p$ and $\gamma$ unless modeled or bounded (e.g., old stellar tracers with $|u_{R,\rm eff}| \lesssim 0.2\ \mathrm{km\,s^{-1}}$ vs. gas tracers with multi-$\mathrm{km\,s^{-1}}$ inflows).
3. **Verification Numbers (`verify.py` Checks 1 & 3):**
   - Theorem 1 grid convergence WITH nonzero $u_R(R)$ ($N_x = 201 \to 16001$): `9.472e-04` $\to$ `6.301e-08` $\to$ `4.709e-14` $\to$ `6.143e-15`.
   - Odd-in-$y$ parity check for $W_{\rm drift,0}$ and $\delta W_{\rm drift,1}$: $\le 1.3\times 10^{-16}$.
   - Abel $\Delta J_2(R)$ identity error: `5.40e-13` (constant $u_R$), `5.76e-13` (tanh $u_R$), `2.86e-16` (peaked $u_R$); advection identity for $\delta W_{\rm drift,1}$: `3.207e-16`.
   - Concrete bias for $u_R = -5\ \mathrm{km\,s^{-1}}$ ($W_{\rm drift,0}$ alone; and with $\delta W_{\rm drift,1}$ in brackets):
     - Constant $u_R = -5$: 2p $(\Delta\Omega_p, \Delta\gamma) = (-2.551, +38.795)$ `[(-5.201, +38.463)]`; 3p($S_{\rm PA}$) $= (-1.123, -3.068)$ `[(-3.792, -2.832)]`; 3p($S_{\rm drift}$) $= (0.000, 0.000)$.
     - Proportional $u_R = -5\tanh(R/1.5)$: 2p $= (-1.297, +38.006)$ `[(-3.904, +37.607)]`; 3p($S_{\rm PA}$) $= (0.000, 0.000)$ ($\beta_{\rm axi} = +1.302^\circ$).
     - Peaked $u_R = -5(R/3)e^{1-R/3}$: 2p $= (-4.257, +34.242)$ `[(-6.759, +34.037)]`; 3p($S_{\rm PA}$) $= (-3.214, +3.655)$ `[(-5.730, +3.885)]`.
   - Piecewise singularity-eliminated quadrature $L^\infty$ sensitivity-kernel bounds ($W_{\rm drift,0}$, per $\mathrm{km\,s^{-1}}$, fiducial $m=2, \alpha=20^\circ$ benchmark disk): 2p (`cond = 1.07`) $|\Delta\Omega_p| \le 4.435$, $|\Delta\gamma| \le 7.801$ (const $u_R$: `+0.510, -7.759`); 3p (`cond = 2.17`) $|\Delta\Omega_p| \le 4.441$, $|\Delta\gamma| \le 9.360$ (const $u_R$: `+0.225, +0.614`); 4p `[P, Q, S_PA, S_drift]` condition number `18.40`.

---

## Response to Reviewer Request 3: Withdrawal / Conjecture Labeling for Fedorov et al. (2026) Eq. 16 and Du et al. (2026) TNG50 Super-Rotating Spirals

> **Reviewer Request 3:** *Please withdraw or label as conjecture two explanations of published results: Fedorov et al.'s radial-amplitude equation (their Eq. 16) contains only $F_1$ and an assumed potential amplitude, so the $F_2 = 0$ pole does not show why that solution differs from the amplitude-ratio one, and the super-rotating spirals of Du et al. are in TNG50 galaxies, so statistics of FIRE-2 mode pairs do not show that beating explains them.*

### Changes Made
1. **Fedorov et al. (2026, `arXiv:2611.20973`) Eq. 16 vs. Eq. 11:**
   - **Old overclaim:** Claimed Theorem 5 *"proves why their radial-amplitude solution ($|\nu| = 0.7687$) disagreed by $10\times$"* via the $F_2 = 0$ pole at $|\nu_*| = 0.6504$.
   - **Primary-source verification & revised statement:** Verified directly from `2611.20973/main_eng.tex` that Fedorov et al.'s radial-amplitude equation (their **Eq. 16**) is $f_R = \left|\frac{kA}{\kappa}\frac{\nu}{1-\nu^2}F_1(\nu,x)\right|$ with assumed $A = 112.4\ (\mathrm{km\,s^{-1}})^2$, containing **only $F_1$ and $A$** (no $F_2$ or $f_\Theta$), while their amplitude-ratio equation is **Eq. 11** ($q = \frac{2\Omega}{\kappa}|\nu F_1/F_2|$, Table 4 / Sec. 4.3 & Sec. 7.2).
   - **Withdrawn & reframed:** Explicitly withdrew the claim that the $F_2 = 0$ pole explains why Eq. 16 differs from Eq. 11. Scoped Theorem 5's rigorous results for RGB Strips ($\overline{R}=9.1$ kpc, $x_{\rm RGB}=5.510$) strictly to: (i) warm-disk ill-conditioning of Eq. 11 ($F_1(0)/F_2(0) = 8.956$, $F_2 = 0$ pole at $|\nu_*| = 0.6504$, mapping $q = 0.95$ to $|\nu| = 0.0715 \implies \Omega_p^\mp = 24.41/25.63\ \mathrm{km\,s^{-1}\,kpc^{-1}}$), and (ii) mutual incompatibility of steady LSK Eqs. 11 and 16 at fixed $A = 112.4$ (at $|\nu| = 0.0715$, Eq. 16 predicts $f_R = 0.073\ \mathrm{km\,s^{-1}}$ vs. observed $1.261\ \mathrm{km\,s^{-1}}$, requiring $A = 1949.3\ (\mathrm{km\,s^{-1}})^2$, $17.3\times$ larger; at $|\nu| = 0.7687$, Eq. 11 predicts $q = 16.47$ vs. observed $0.95$). Explicitly labeled the physical cause of the RGB Eq. 16 vs. Eq. 11 discrepancy (potential normalization $A$ vs. azimuthal contamination vs. warm-disk $F_2$ pathology vs. breakdown of steady single-mode Lin–Shu theory) as an **open conjecture**.
2. **Du et al. (2026, `arXiv:2603.05287`) TNG50 Super-Rotating Spirals vs. FIRE-2 Mode Pairs:**
   - **Old overclaim:** Claimed that 33/83 (39.8%) super-rotating FIRE-2 $m=2$ mode pairs (16.5% mean duty cycle) *"explains the 'super-rotating spirals' reported by Du et al. (2026) under stationary Local TW."*
   - **Primary-source verification & revised statement:** Verified directly from `2603.05287/sample701.tex` that Du et al. (2026) analyze **IllustrisTNG TNG50-1** galaxies — specifically $m=3$-dominated ID 477328 (Fig. 3c / Sec. 3.2) and tidally disturbed, $m=1$-dominated flyby galaxy ID 117254 (Fig. 4a / Sec. 3.3, which Du et al. attribute to a tidally stripped stream).
   - **Withdrawn & reframed:** Explicitly withdrew the claim that FIRE-2 mode-pair statistics explain Du et al.'s TNG50 super-rotating spirals. Scoped the FIRE-2 statistics strictly to **FIRE-2 $m=2$ disks** (Quinn et al. 2026, Table 2) and further decomposed the 33/83 (39.8%, mean duty cycle 16.5%) pairs with $\Omega_p^{\rm eff} > \Omega_c(R_{\rm mid})$ into 25/83 where the faster constituent mode is already outside its own corotation at $R_{\rm mid}$ versus 8/83 (9.6%) purely beating-induced super-rotating pairs (1.55% overall / 16.1% conditional duty cycle; alongside 32/83 = 38.6% purely beating-induced retrograde pairs at 3.8% mean duty cycle). Explicitly labeled the hypothesis that multi-mode beating could contribute to non-tidal super-rotating spirals in TNG50 (such as ID 477328) as an **untested conjecture** requiring direct multi-snapshot Fourier mode decomposition of TNG50.

---

## Additional Primary-Source Accuracy, Math & Hygiene Fixes
- Corrected bibliographic metadata verified directly from arXiv abstract pages, DOIs, and LaTeX sources: Du et al. (2026) actual title (*The Local Tremaine-Weinberg Method for Galactic Pattern Speed: Theory and its Application to IllustrisTNG*, replacing the commented-out working title), Fedorov et al. (2026) Table 4 / Sec. 4.3 & Sec. 7.2 reference (and Table 11 / Table 16 bootstrap intervals), Querejeta et al. (2025) Table A.1 reference, Debattista et al. (2025) published page range (`MNRAS 537, 1620–1645`), verified DOIs for 10 published papers, and verified author lists across all 15 sources.
- Restored the normalization factor $|k_R\hat\Psi/(\sigma^2+\kappa^2)|^2$ in Theorem 4's $|Z_1|^2 - |Z_3|^2$ identity, stated the $(\nu_r, \nu_i) \leftrightarrow (-\nu_r, -\nu_i)$ sign symmetry in the O–B complex-$\nu$ fit, stated explicit NGC 6754 inversion assumptions ($|\Delta\psi| \le 25^\circ$, fiducial $|g_Z|, |u_R|$), removed non-portable filesystem paths, and restricted the word "exact" strictly to proved mathematical identities.
- Explicitly referenced Issue `#11417` in `## Sources` and `## Comparison with known results`, noting that zero other `[PC-88]` submissions exist on GitHub.
