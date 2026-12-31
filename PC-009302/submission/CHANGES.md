# Revision Log for PC-009302 (Issue #15201)

This document details every change made to `SOLUTION.md` and `verify.py` in direct response to the three reviewer requests on Issue `#15201`.

---

## Reviewer Request #1: Withdraw or Rederive the $O(\delta)$ Thermo-Vortical AVE Source

> *"1. Please withdraw or rederive the `O(delta)` thermo-vortical AVE source: in your Eq. (5), the linearized radiation Euler equation (`d_tau v = -grad Theta / Theta`) makes `Theta^2 omega . d_tau v` cancel `Theta grad(Theta) . omega` at leading order, and the match in Suite 6c arises because `verify.py` omits the `d_tau(Theta^2 omega . v)` term and the `v x d_tau v` flux of your Eq. (4); with both restored, the quarter-period `mu5` drops to about 6%, 3% and 1.6% of the claimed value at `eps = 0.05, 0.025` and `0.0125` (`v0 = 0.05`)."*

### Diagnosis and Analytical Resolution
- **Withdrawn claim:** The previously claimed $O(\delta^1)$ ideal thermo-vortical AVE pumping source $-\frac{2\alpha}{\pi\bar{k}_\mu}\Theta(\nabla\Theta)\cdot\boldsymbol{\omega}'$ (previous `SOLUTION.md` Result item 1, Eq. (5), Suite 6c, and Comparison item 1) has been **withdrawn**.
- **Exact Covariant Barotropic AVE Cancellation Theorem (new Theorem 1, Eqs. (9)–(11)):** Defining the thermal velocity covector $V_\beta \equiv \Theta u_\beta$ and thermal-vorticity 2-form $\Omega_{\alpha\beta} \equiv \partial_\alpha V_\beta - \partial_\beta V_\alpha$, the leading covariant AVE four-current $\Theta^2\omega^\alpha = -\epsilon^{\alpha\beta\gamma\delta}V_\beta\partial_\gamma V_\delta$ satisfies the exact all-orders identity
  $$\partial_\alpha(\Theta^2\omega^\alpha) = -\frac{1}{4}\epsilon^{\alpha\beta\gamma\delta}\Omega_{\alpha\beta}\Omega_{\gamma\delta} = \frac{3\Theta^2}{2\tilde{\rho}_{\rm fl}}\,\omega^\nu\!\left(F'_{\nu\alpha}J^{\prime\alpha} + \partial_\mu\Pi^\mu_{\ \nu}\right) - \frac{\Theta^2}{2}\,\omega^\nu\partial_\nu\ln\!\big[1+\chi_2(\bar{\mu}^2+\bar{\mu}_5^2)\big].$$
  For an ideal barotropic radiation fluid ($a_\nu^{\rm non\text{-}baro} = 0$), the relativistic Carter–Lichnerowicz equation $u^\mu\Omega_{\mu\nu} = 0$ forces $\partial_\alpha(\Theta^2\omega^\alpha) \equiv 0$ **identically to all orders** in $\delta$ and $\mathbf{v}$ (not merely at leading $O(\delta v)$ order via $\partial_\tau\mathbf{v} = -\nabla\Theta/\Theta$).
- **Origin of the reviewer's ~6%, 3%, 1.6% scaling:** When $\partial_\tau(\Theta^2\boldsymbol{\omega}\cdot\mathbf{v})$ and $\mathbf{v}\times\partial_\tau\mathbf{v}$ are restored *without* the covariant $\gamma^2$ factor in $\omega^\alpha = \gamma^2(\boldsymbol{\omega}\cdot\mathbf{v}, \boldsymbol{\omega}+\mathbf{v}\times\partial_\tau\mathbf{v})$, the ideal cancellation leaves a spurious $O(\delta^2 v)$ truncation remainder $-\Theta^2\omega_{\rm sub}^\alpha\partial_\alpha(\ln\gamma^2) \approx -\Theta^2\omega_z\partial_z(v_z^2)$, whose quarter-period integral is $\frac{3\pi}{8}\epsilon \approx 1.18\,\epsilon$ times the withdrawn $O(\delta)$ estimate ($\approx 5.9\%, 2.9\%, 1.5\%$ at $\epsilon = 0.05, 0.025, 0.0125$).
- **True leading physical AVE sources (new Eqs. (11)–(12)):** Only non-ideal or non-barotropic forces drive chirality through the leading AVE term:
  1. **Shear viscosity:** $\Delta\bar{\mu}_5^{\rm visc}(T_{\rm ac}/4) = \frac{2\alpha}{\pi\bar{k}_\mu}\,3\nu q_z\,\epsilon q_x v_0$, suppressed by $\sqrt{3}\nu q_z = 0.3464\%$ (at $\nu = 10^{-3}, q_z = 2$) relative to the withdrawn claim.
  2. **Lorentz force ($\mathbf{J}'\times\mathbf{B}' \parallel \boldsymbol{\omega}$, $\mathbf{E}'\cdot\mathbf{B}' = 0$):** $\partial_\tau q_{5,\rm flow} = -\frac{2\alpha}{\pi\bar{k}_\mu}\frac{3\Theta^2}{4\tilde{\rho}_{\rm fl}}\gamma^2\boldsymbol{\omega}'\cdot(\mathbf{J}'\times\mathbf{B}')$, conserving global $\langle q_5^{\rm tot}\rangle$.

### Old vs. New Verification (Suite 6c, EW $g_* = 106.75$, $q_x = 1, q_z = 2, v_0 = 0.05$)

| Test Case | Previous Submission | Revised Submission (`verify.py`) | Analytic Theory |
|---|---:|---:|---:|
| Ideal AVE pumping claim ($\epsilon=0.05$) | $\max|\bar{\mu}_5| = 1.9887\times 10^{-6}$ (omitted $\partial_\tau(\Theta^2\boldsymbol{\omega}\cdot\mathbf{v})$ & $\mathbf{v}\times\partial_\tau\mathbf{v}$) | **Withdrawn** | $0$ identically (Eq. (11)) |
| Restored Eq. (4) **without** $\gamma^2$, $\nu=10^{-3}, D_5=10^{-4}, N=24$ ($\epsilon=0.05, 0.025, 0.0125$) | *(not tested)* | `1.1503e-07` (**`5.7180%`**), `2.9693e-08` (**`2.9521%`**), `8.0306e-09` (**`1.5968%`**) | Reproduces reviewer's ~6%, 3%, 1.6% ($\approx \frac{3\pi}{8}\epsilon$) |
| Full covariant $\gamma^2$, **ideal** ($\nu=0, D_5=0, N=48$) ($\epsilon=0.05, 0.025, 0.0125$) | *(not tested)* | `2.2339e-15`, `4.9914e-18`, `3.2265e-19` (**`0.0000%`**) | Exact all-orders zero |
| Full covariant $\gamma^2$, **viscous** ($\nu=10^{-3}, D_5=10^{-4}, N=24$) ($\epsilon=0.05, 0.025, 0.0125$) | *(not tested)* | `6.8302e-09` (`0.3395%`), `3.4566e-09` (`0.3437%`), `1.7366e-09` (`0.3453%`) | Eq. (12): `6.9685e-09`, `3.4842e-09`, `1.7421e-09` (`0.3464%`) |
| Magnetized **Lorentz-force AVE** ($\mathbf{B}'=(0,0.02\cos(q_z z),0)$, $\mathbf{E}'\cdot\mathbf{B}'=0$) | *(not tested)* | $\max|\partial_\tau q_5| = 6.032970\times 10^{-9}$ | Eq. (11): `6.032975e-09` (`rel_err = 2.85e-04`) |
| Thermo-C-flow & thermo-CVE induction batteries ($\epsilon=0.05$) | C-flow `err=6.10e-19`, CVE `err=1.25e-23` | C-flow `max|dBx|=7.351311e-05` (`err=2.63e-13`), CVE `max|dBy|=6.574496e-10` (`err=7.86e-14`) | Eq. (5) exact |

---

## Reviewer Request #2: Rederive $O(\sigma^2)$ Growth-Rate Shifts Keeping Every $O(v^2)$ Term

> *"2. Please rederive the `O(sigma^2)` growth-rate shifts keeping every `O(v^2)` term, since `v^2` is of order `eps^2`: Eqs. (12)-(18) and the Floquet check drop the charge-flow term of your own Eq. (1) and the relativistic factors in Ohm's law and the CME current; adding these (with the Gauss-law charge) to your Floquet solver changes the isotropic peak shift from `3.75` to about `2.50 sigma^2` (Prescription A) and from `5.25` to about `4.00 sigma^2` (Prescription B)."*

### Analytical Rederivation
- Starting directly from the full covariant electric four-current of Lark & Schober (`arXiv:2607.22816` Eq. (24); new Eqs. (1)–(3)), we retain **all** Lorentz factors $\gamma = (1-v^2)^{-1/2}$, the relativistic CME electric-drift term $-\gamma\bar{k}_\mu\Theta\bar{\mu}_5(\mathbf{v}\times\mathbf{E}')$, and the covariant charge-flow current $\gamma\rho'_{\rm el}\mathbf{v}$ with exact Lorentz identity $\rho'_{\rm el} = \gamma(J^{\prime 0} - \mathbf{v}\cdot\mathbf{J}')$ and Gauss's law $J^{\prime 0} = \nabla\cdot\mathbf{E}'$.
- For irrotational acoustic waves ($\boldsymbol{\omega} = 0$) in quasi-static MHD ($\mathbf{J}' = \nabla\times\mathbf{B}'$), the exact covariant electric field to $O(\bar{\eta})$ and all orders in $v$ is (new Eq. (6)):
  $$\mathbf{E}' + \mathbf{v}\times\mathbf{B}' = \frac{\bar{\eta}}{\gamma\Theta}\mathbf{J}' - \bar{\eta}\bar{k}_\mu\bar{\mu}_5\!\left(\frac{1}{\gamma^2}\mathbf{B}'_\perp + \mathbf{B}'_\parallel\right) + O(\bar{\eta}^2).$$
  - Along $\mathbf{v}$, the Gauss-law charge-flow term $J^{\prime 0}\mathbf{v} = (\mathbf{v}\cdot\mathbf{J}')\mathbf{v} + O(\bar{\eta} v)$ combines with $\gamma$ in Ohm's law to turn $J'_\parallel - J^{\prime 0}v = \gamma^{-2}J'_\parallel$, yielding the **exact same** $\gamma^{-1}$ resistivity factor along $\mathbf{v}$ as perpendicular to $\mathbf{v}$ (while the proper thermo-resistive charge $\rho'_{{\rm el},1} = -\bar{\eta}(\nabla\delta_1)\cdot\mathbf{J}'_0$ is $90^\circ$ out of phase with $v_1$ and averages to zero).
  - Perpendicular to $\mathbf{v}$, substituting $\mathbf{E}'_\perp = -\mathbf{v}\times\mathbf{B}'_\perp + O(\bar{\eta})$ into $\mathbf{B}'_\perp - \mathbf{v}\times\mathbf{E}'_\perp$ yields $\gamma^{-2}\mathbf{B}'_\perp$ (with frequency weighting $w = \Omega^2/(1+\Omega^2)$ at finite $\Omega$).
- **Exact `-1.25 sigma^2` peak-shift breakdown (fast-acoustic standing wave, $\langle v^2\rangle = \frac{3}{2}\sigma_{T,0}^2$):**
  - Ohm's-law Lorentz time dilation ($\gamma^{-1} = 1 - \frac{1}{2}v^2$): **$+\frac{3}{4}\sigma_{T,0}^2$** (`+0.75 sigma^2`).
  - Relativistic CME electric drift ($-\mathbf{v}\times\mathbf{E}'$): **$-2\sigma_{T,0}^2$** (`-2.00 sigma^2`).
  - Covariant Gauss-law charge-flow term (with $\gamma\rho'_{\rm el} = \gamma^2(J^{\prime 0} - \mathbf{v}\cdot\mathbf{J}')$): **$0$** net residual at $O(\bar{\eta})$ (already unified into the isotropic $\gamma^{-1}$ resistivity factor).
  - **Total covariant shift:** $+0.75 - 2.00 = \mathbf{-1.25\,\sigma_{T,0}^2}$, moving Prescription A from **`+3.75`** to **`+2.50 sigma^2`** and Prescription B from **`+5.25`** to **`+4.00 sigma^2`**!
- **Added Scope Remark (new Sec. 2.4) & Narrowed Claim:** Narrowed `## Claim` from `full solution` to `partial result` (since full 3D turbulent broadband simulations and full Maxwell transverse displacement current $\partial_\tau\mathbf{E}'_{\rm T}$ / two-fluid coupling lie outside the quasi-static/Darwin closures simulated here). Explicitly quantified the displacement-current effect for relativistic acoustic speed $c_s = 1/\sqrt{3}$: Darwin longitudinal $\partial_\tau\mathbf{E}'_{\rm L}$ shifts $\theta=90^\circ$ by $+\frac{1}{4}\bar{\eta}k^2\frac{q^2}{k^2+q^2}\sin^2\theta\,\sigma_{T,0}^2$ ($+0.0625$ as $q\gg k$, $+0.0500$ in finite-$q$ linear RS at $q=2k$), while full Maxwell $\partial_\tau\mathbf{E}'_{\rm T}$ cancels the $\sin^2\theta$ shift and adds $+\frac{3}{2}\bar{\eta}k^2\cos^2\theta\,\sigma_{T,0}^2$ ($+0.50\,\sigma_{T,0}^2\gamma_{\max,0}$ isotropically).

### Old vs. New Equations and Numbers (Suites 3 & 4)

| Quantity | Previous (Non-Relativistic Truncation) | Revised (Full Covariant $O(v^2)$) | `verify.py` Verification |
|---|---|---|---|
| **Universal 3D $(\Omega,\theta,k)$ law** ($\delta\gamma/(\bar{\eta}\sigma_{\rm rms}^2)$) | $\frac{3}{2}(1+\cos^2\theta)w(4w-1)k_{\rm CPI}k + [-\frac{1}{2}\sin^2\theta + \frac{5}{2}(1+\cos^2\theta)w - 24\cos^2\theta w^2]k^2$ (old Eq. (13)) | $3(1+\cos^2\theta)w(2w-1)k_{\rm CPI}k + [\frac{3}{2}-\frac{1}{2}\sin^2\theta + \frac{5}{2}(1+\cos^2\theta)w - 24\cos^2\theta w^2]k^2$ (new Eq. (19)) | Suite 3: RS err `2.496e-09` (160 pts); $14\times 14$ Bloch err `2.642e-04` |
| **Isotropic kernel $F_{\rm iso}(w)$** | $2w^2 - \frac{1}{6}w - \frac{1}{12}$ (sign change at $\Omega_c = c_s$) | $2w^2 - \frac{7}{6}w + \frac{7}{24} \ge \frac{35}{288} > 0$ (sign reversal via viscous $\mathbf{v}$-damping below $T_{\rm ac,damp} = 17.69\text{ GeV}$) | Suite 3b exact |
| **Fast-acoustic Pres A 3D law** | $\frac{9}{4}(1+\cos^2\theta)k_{\rm CPI}k + (\frac{5}{4}-\frac{21}{2}\cos^2\theta)k^2$ (old Eq. (17)) | $\frac{3}{2}(1+\cos^2\theta)k_{\rm CPI}k + (2-\frac{21}{2}\cos^2\theta)k^2$ (new Eq. (23)) | Suite 4 exact $\mathsf{M}_E$ monodromy: max err `6.31e-05` |
| **Pres A angles** ($\theta = 0^\circ, 45^\circ, 90^\circ$ at $k=0.5$) | `-0.0625`, `+0.6875`, `+1.4375` | **`-0.6250`, `+0.3125`, `+1.2500`** | Measured: `-0.62505, +0.31245, +1.24994` |
| **Pres A isotropic peak shift** $\delta\gamma_{\max,\rm A}^{\rm iso}/\gamma_{\max,0}$ | **`+3.75 sigma^2`** (`+3.7497`) | **`+2.50 sigma^2`** (exact $+\frac{5}{2}\sigma_{T,0}^2$) | Measured: **`+2.4998 sigma^2`** |
| **Fast-acoustic Pres B 3D law** | $(\frac{15}{4}+\frac{9}{4}\cos^2\theta)k_{\rm CPI}k - (\frac{1}{4}+\frac{21}{2}\cos^2\theta)k^2$ (old Eq. (18)) | $(3+\frac{3}{2}\cos^2\theta)k_{\rm CPI}k + (\frac{1}{2}-\frac{21}{2}\cos^2\theta)k^2$ (new Eq. (24)) | Suite 4 exact $\mathsf{M}_E$ monodromy: max err `6.18e-05` |
| **Pres B angles** ($\theta = 0^\circ, 45^\circ, 90^\circ$ at $k=0.5$) | `+0.3125`, `+1.0625`, `+1.8125` | **`-0.2500` (sign-flipped!), `+0.6875`, `+1.6250`** | Measured: `-0.25005, +0.68744, +1.62494` |
| **Pres B isotropic peak shift** $\delta\gamma_{\max,\rm B}^{\rm iso}/\gamma_{\max,0}$ | **`+5.25 sigma^2`** (`+5.2497`) | **`+4.00 sigma^2`** (exact $+4\sigma_{T,0}^2$) | Measured: **`+3.9998 sigma^2`** |
| **Peak wavenumber shifts** (iso / collinear) | $+\frac{3}{4}\sigma_{T,0}^2$ / $-\frac{19}{4}\sigma_{T,0}^2$ | **$+\frac{1}{2}\sigma_{T,0}^2$ / $-\frac{11}{2}\sigma_{T,0}^2$** | Confirmed analytically & in Suite 5c |
| **Angular split** $(\gamma(90^\circ)-\gamma(0^\circ))/\gamma_{\max,0}$ | $+6.00\,\sigma_{T,0}^2$ | **$+7.50\,\sigma_{T,0}^2$** (exact $+\frac{15}{2}\sigma_{T,0}^2$) | Confirmed in Suite 4 & Suite 6a–b |

---

## Reviewer Request #3: Rerun Nonlinear Saturation with Full Corrected Equations Including Ohmic Current in Eq. (3)

> *"3. Please then rerun the nonlinear saturation results with solvers that implement the corrected equations in full, including the ohmic current in the electric-charge equation (Eq. (3)), which the 2.5D code currently omits."*

### Solver Upgrades Implemented in `verify.py`
1. **1D Exact Covariant Nonlinear Solver (Suites 5a, 5b, 5c):**
   - Replaced the non-relativistic Ohm+CME expression with the exact all-orders covariant 1D inversion $E = \frac{-ivb + \bar{\eta}[J/(\gamma\Theta) - \bar{k}_\mu\bar{\mu}_5 b]}{1 - i\bar{\eta}\bar{k}_\mu\bar{\mu}_5 v}$.
   - Upgraded Suite 5c from the previous under-resolved 9-mode setup (`q = 20*k_base, N = 96`, where 2/3-dealiasing clipped the $2q$ acoustic harmonic and left $\Delta\mathcal{Q} = 1.2\times 10^{-7}$) to a fully resolved, grid-converged ($N = 64 \to 96$) covariant 4-mode CPI benchmark ($k \in \{0.2, 0.4, 0.6, 0.8\}$, $q = 1.0$, $\eta = 0.06, \nu = 0.003, D_5 = 0.001$), tightening conservation by 6 orders of magnitude to $\Delta\mathcal{E} \le 8.3\times 10^{-13}$, $\Delta\mathcal{Q} \le 4.8\times 10^{-13}$.
2. **2.5D Full 6-Current Covariant Darwin/Helmholtz Solver (Suites 6a, 6b, 6c):**
   - **Full Ohmic current in Eq. (3)/(7) (zero ad-hoc `gamma_screen`):** Removed the previous ad-hoc `gamma_screen` relaxation and implemented the conservative Darwin/Helmholtz decomposition $\mathbf{E}' = \mathbf{E}'_{\rm T} + \mathbf{E}'_{\rm L}$ where $-\nabla^2\phi = J^{\prime 0} - \langle J^{\prime 0}\rangle = \frac{\bar{k}_\mu}{C_5}(q_{\rm el}^{\rm tot} - \langle q_{\rm el}^{\rm tot}\rangle)$ fixes $\mathbf{E}'_{\rm L} = -\nabla\phi$, $\mathcal{P}_{\rm T}[\mathbf{J}'(\mathbf{E}'_{\rm T}+\mathbf{E}'_{\rm L})] = \nabla\times\mathbf{B}'$ fixes $\mathbf{E}'_{\rm T}$ iteratively via exact Eq. (3) (with Nyquist-mode zeroing on `rfft2` grids), and the resulting full current $\mathbf{J}' = \mathbf{J}'_{\rm T} + \mathbf{J}'_{\rm L}$ (containing the full Ohmic current $\frac{\Theta}{\bar{\eta}}\gamma\mathbf{E}'_{\rm L}$ plus motional, CME, C-flow, and CVE divergences) drives $\partial_\tau q_{\rm el}^{\rm tot} + \nabla\cdot(\frac{C_5}{\bar{k}_\mu}\mathbf{J}' - \bar{D}_{\rm el}\Theta^2\nabla\bar{\mu}) = 0$ directly.
   - **Full covariant terms everywhere:** Restored $\gamma$, $-\mathbf{v}\times\mathbf{E}'$, exact $\rho'_{\rm el} = \gamma(J^{\prime 0}-\mathbf{v}\cdot\mathbf{J}')$, exact $J^{\prime 0}\mathbf{E}'$ in momentum conservation, and exact covariant $\omega^\alpha = \gamma^2(\boldsymbol{\omega}\cdot\mathbf{v}, \boldsymbol{\omega}+\mathbf{v}\times\partial_\tau\mathbf{v})$ (evolving $q_5^{\rm tot}$ conservatively with $\partial_\tau\mathbf{v}$ computed from the relativistic momentum equation and fixed-point inversion of $\bar{\mu}_5$ from $q_5^{\rm tot}$).
   - **Exact conservation laws verified:** Conserves total energy $\mathcal{E} = \langle e + \frac{1}{2}|\mathbf{B}'|^2 + \frac{1}{2}|\mathbf{E}'_{\rm L}|^2\rangle$ to $\le 2.1\times 10^{-10}$, $\mathcal{Q} = \langle q_5^{\rm tot} + \Lambda_H\mathbf{A}'\cdot\mathbf{B}'\rangle$ to $\le 4.3\times 10^{-10}$, global electric charge $\langle q_{\rm el}^{\rm tot}\rangle$ to $\le 8.5\times 10^{-24}$, and $\nabla\cdot\mathbf{B}'$ to $\le 6.9\times 10^{-17}$.
   - **Direct Ohmic Eq. (7) diagnostic added to Suite 6c:** Verified static relaxation to $\delta\bar{\mu}_{\rm Gauss} = -\frac{C_5\bar{\eta}}{\bar{k}_\mu}\Theta^{-5}(\nabla\Theta)\cdot\mathbf{J}'$ (`2.181814e-11` vs `2.181806e-11`, `rel_err = 3.65e-06`), and discovered/verified that in a freely oscillating ideal acoustic wave ($\partial_\tau\mathbf{v} = -\nabla\Theta/\Theta$), the Ohmic lag of $\mathbf{v}\cdot\mathbf{J}'$ cancels the $O(\bar{\eta}\delta)$ proper thermo-resistive space charge (`ratio = 0.1042` at $\delta = 0.02$).

### Old vs. New Nonlinear Saturation Results (Suites 5 & 6)

| Suite & Benchmark | Previous Result | Revised Full-Covariant Result | Conservation / Convergence |
|---|---|---|---|
| **Suite 5a** (1D Single-mode ALSS QED, $\bar{\mu}_{5,0}=0.05$) | $\epsilon=0$: $B'_f=0.01517363$, $\Delta\Theta=+1.0073\times 10^{-4}$; Pres A $\epsilon=0.05$: $B'_f=0.01520209$ | Identical thermodynamic endpoints ($B'_f=0.01517363$, Pres A $0.01520209$, Incomplete EOS $\Delta\Theta=-2.879\times 10^{-5}, \Delta\tilde{S}=-4.61\times 10^{-4}$) | $|\Delta B'_f|_{32\to 48}=7.25\times 10^{-12}$, $\Delta\mathcal{E}\le 3.5\times 10^{-14}$, $\Delta\mathcal{Q}\le 2.0\times 10^{-15}$ |
| **Suite 5b** (1D Equipartitioned Bath, $\kappa=0.50, 0.85, 0.90, 0.95$) | `+2.00174, +0.82978, -0.00802, -2.52478` | `+2.00174, +0.82978, -0.00802, -2.52478` | Sign reversal at $\kappa = 9/10$ confirmed |
| **Suite 5c** (1D Multi-mode Pres B, matched $(\mathcal{E},\mathcal{Q})$) | Under-resolved 9-mode ($N=96$, $\Delta\mathcal{Q}=1.2\times 10^{-7}$): $B_{\rm pk}: 0.0138464\to 0.0139162$ | **Resolved covariant 4-mode** ($N=64\to 96$, $\epsilon=0, 0.06, 0.10$): $B'_f: 0.0135842\to 0.0136090\to 0.0136268$ (`+0.31%`), $k_{\rm eff}: 0.396522\to 0.396212\to 0.395966$, $H_f: 4.654\to 4.674\to 4.690\times 10^{-4}$ (`+0.77%`), $E(0.4)/E(0.6): 7.7127\to 7.9274\to 8.0812$ (`+4.78%`) | $|\Delta B'_f|_{64\to 96}=4.38\times 10^{-6}$, $\Delta\mathcal{E}\le 8.3\times 10^{-13}$, $\Delta\mathcal{Q}\le 4.8\times 10^{-13}$ |
| **Suite 6a** (2.5D Linear Growth, Pres B, $q=2k$: $\theta=0^\circ$, `iso2d`, $90^\circ$) | `+0.32324, +1.07017, +1.79968` | **`-0.25489, +0.69806, +1.64745`** (directly confirms $\theta=0^\circ$ sign-flip & Darwin $\sin^2\theta$ shift) | Additivity err `0.00177` |
| **Suite 6b** (2.5D 6-Current Competing-Angle Saturation, Pres B, $\epsilon=0.00, N=24$) | $B'_f=0.014249$, $E_\perp/E_\parallel=1.000000$ | $B'_f=0.014249$, $E_\perp/E_\parallel=1.000000$ | $\Delta\mathcal{E}=1.6\times 10^{-10}$, $\Delta\mathcal{Q}=2.8\times 10^{-16}$, $\Delta Q_{\rm el}=4.8\times 10^{-24}$ |
| **Suite 6b** ($\epsilon=0.06, N=24 \to 32$) | $E_\perp/E_\parallel = 1.055081 \to 1.057055$ ($B'_f=0.014253$) | **$E_\perp/E_\parallel = 1.074176 \to 1.074971$** ($B'_f=0.014253$; stronger anisotropy from $+7.50\sigma^2\gamma_{\max,0}$ split) | $|\Delta(E_\perp/E_\parallel)|_{24\to 32}=7.95\times 10^{-4}$, $\Delta\mathcal{E}\le 2.0\times 10^{-10}$, $\Delta\mathcal{Q}\le 2.1\times 10^{-10}$, $\Delta Q_{\rm el}\le 8.5\times 10^{-24}$ |
| **Suite 6b** ($\epsilon=0.10, N=24$) | $E_\perp/E_\parallel = 1.107581$ ($B'_f=0.014261$) | **$E_\perp/E_\parallel = 1.152276$** ($B'_f=0.014260$) | $\Delta\mathcal{E}=2.1\times 10^{-10}$, $\Delta\mathcal{Q}=4.3\times 10^{-10}$, $\Delta Q_{\rm el}=5.0\times 10^{-24}$, $\nabla\cdot\mathbf{B}'=4.9\times 10^{-17}$ |

---

## Verification Summary
- `verify.py` uses Python 3 standard library, `numpy`, and `scipy` only (zero network calls, deterministic, capped at $\le 4$ worker processes with `OMP_NUM_THREADS=1`).
- Executes all 6 assertion-checked suites under `python3 -B -W error` cleanly with exit status `0` in under 5 minutes.
