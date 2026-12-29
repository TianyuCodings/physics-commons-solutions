# Summary of Changes — PC-000438 (Revision of Issue #11860)

This revision directly addresses both reviewer requests on Physics Commons issue #11860, corrects all equation/section citations and experimental benchmark numbers against directly opened primary sources, and updates `verify.py` so every claim and number is independently reproduced without warnings or network access.

---

## Reviewer Request 1

> *Please withdraw, or prove for the targeted models, the exclusion of featureless bad metallicity and the explanation of the J=0 termination and J=0.4 residual resistivity in arXiv:2412.04322: that paper finds T-linear resistivity at J=0 with slope close to 1 down to about 0.1t (ended by Nagaoka ferromagnetism), far below your T_min of 1.19t, so the premise of the bound (phi_sym at least 1 up to 2t) cannot hold there, and your J=0.4 lower limit of 0.0245t on T0 is much smaller than the 0.15t it is said to explain.*

### How Addressed

1. **Explicit withdrawals**:
   - **Withdrawn** the unconditional/blanket claim excluding "featureless bad metallicity" as a general paradigm.
   - **Withdrawn** the claim that $T_{\min}^{(\mathrm{sym})} = 1.19\,t$ ($5510\text{ K}$) explains the low-$T$ termination of $T$-linear resistivity at $J = 0$ in `arXiv:2412.04322` (which ends at $T_{\mathrm{FM}} \approx 0.1\,t$ due to Nagaoka ferromagnetism, confirming that the premise $\phi_{\mathrm{sym}} \ge 1$ up to $2t$ does not hold there).
   - **Withdrawn** the claim that the $f$-sum-rule lower limit $T_{0,\min}^{(\mathrm{sym})} = 0.0245\,t$ at $T = 0.01\,t$ explains `arXiv:2412.04322`'s $J = 0.4$ residual intercept $\rho_0 \approx 0.15\bar\rho$ ($T_0 \approx 0.15\,t$, which `2412.04322` attributes to slow spin fluctuations). Instead, we note factually that $T_0 \approx 0.15\,t$ reduces $C_+(0, T) \propto T/(T+T_0)$ by $16\times$ at $T = 0.01\,t$ (consistent with Fig. 3B of `2412.04322`), which reconciles the numerical $J=0.4$ spectrum with the $f$-sum rule while departing from a $T$-independent $C_0$ below $T_0$.

2. **New direct, premise-free proof for the $J=0$ 2D $t$-$J$ model of `arXiv:2412.04322`**:
   - Using the exact single-hole operator bound $K(T) = \frac{1}{2N_s}\langle -H_{\mathrm{kin}}\rangle \le 2tp$ at all $T \ge 0$ together with `2412.04322`'s reported $\alpha = 1.003$ and $\rho_0 \approx 0$ down to $T = 0.1\,t$, the exact Kubo–$f$-sum-rule identity Eq. (1) yields the premise-free integral ceiling $\frac{\pi}{2}\alpha_{\mathrm{bare}}(T) \le 1.575509$.
   - This **proves directly for the targeted $J=0$ $t$-$J$ model** that its current-current correlator cannot be flat on the hopping scale $t$:
     - Any plateau $\phi_{\mathrm{sym}} \ge 1$ must terminate at $\Omega_0^{(\mathrm{sym})} \le 1.6906\,k_B T$ ($0.1691\,t$ at $T=0.1\,t$); for $\phi_+ \ge 1$, $\Omega_0^{(+)} \le 2.6593\,k_B T$ ($0.2659\,t$).
     - Any half-height plateau $\phi_{\mathrm{sym}} \ge 1/2$ obeys $\Omega_{1/2}^{(\mathrm{sym})} \le 4.2387\,k_B T$ ($0.4239\,t$ at $T=0.1\,t$); for $\phi_+ \ge 1/2$, $\Omega_{1/2}^{(+)} \le 13.1156\,k_B T$ ($1.3116\,t$).
     - Even a single decade $[k_B T, 10\,k_B T]$ cannot sustain $\phi \ge 1$ ($I_{\mathrm{sym}}(10) - I_{\mathrm{sym}}(1) = 3.8827 > 1.5755$; $I_+(10) - I_+(1) = 2.0832 > 1.5755$).
   - Independently confirmed in `verify.py` by 10-site tilted-square-lattice exact diagonalization ($J=0$, 1 hole, $S_z=1/2$, $\langle H^2\rangle = 4t^2$, $\langle J_x^2\rangle = 2t^2$, $K/p = 1.8061\,t < 2t$ at $T = 0.15\,t$, $\phi_{\mathrm{sym}}(0, 0.2t, 0.5t, 1.2t) = (1.00, 0.50, 0.07, 0.19)$).

3. **Retained and strengthened model-specific results**:
   - Retained the exact digamma $f$-sum-rule violation proof for Fratini *PRL* 2026 Eq. (6) (`arXiv:2508.02221`): $R_f(x) > 1$ for all $x > x_c = 1.35113851$, reaching $6.023655\times$ at Fig. 1(e) ($x = 100$).
   - Restated the clean-cuprate flat-plateau ceiling explicitly as a conditional bound (premise $\phi_{\mathrm{sym}} \ge 1$ on $[0, \Omega_0]$ at $T_0 = 0$): for LSCO $p = 0.24$ ($\alpha_{\mathrm{bare}} = 5.6849$), $\Omega_0^{(\mathrm{sym})} \le 66.05\text{ meV}$ at $T = 10\text{ K}$ (equivalently $T_{\min}^{(\mathrm{sym})} = 60.56\text{ K}$ for $\Omega_0 = 0.4\text{ eV}$, $151.39\text{ K}$ for $1.0\text{ eV}$).
   - Extended the $\omega \to 0$ Kramers–Kronig mass-divergence proof from $C_+(\omega) = C_0$ (`2412.04322` Eq. 3) to `2412.04322` Methods' low-frequency fit $C_+(\omega) = C_0/(1 + C_1|\omega|)$, proving that the cusp strengthens the divergence slope from $1/\pi$ to $(1 + 2 C_1 k_B T/\hbar)/\pi$ (verified to `0.63662 = 2/pi` at $C_1 T = 0.5$).

### Old vs. New Numbers (Request 1)

| Quantity | Previous submission (#11860) | Revised submission |
|---|---|---|
| $J=0$ $t$-$J$ claim (`2412.04322`) | $T_{\min}^{(\mathrm{sym})} = 1.19\,t$ ($5510\text{ K}$) claimed to explain $J=0$ termination | **Withdrawn**; replaced by exact premise-free spectral-width bounds $\Omega_0^{(\mathrm{sym})} \le 1.6906\,k_B T$ ($0.1691\,t$), $\Omega_{1/2}^{(\mathrm{sym})} \le 4.2387\,k_B T$ ($0.4239\,t$) at $T=0.1\,t$, confirmed by 10-site ED ($\phi_{\mathrm{sym}}(0.5t) = 0.07$) |
| $J=0.4$ $t$-$J$ intercept (`2412.04322`) | $T_{0,\min}^{(\mathrm{sym})} = 0.0245\,t$ claimed to explain $\rho_0 \approx 0.15\bar\rho$ ($T_0 = 0.15\,t$) | **Withdrawn** as an explanation; replaced by factual note that $T_0 \approx 0.15\,t$ implies a $16\times$ collapse of $C_+(0, T)$ by $T = 0.01\,t$ |
| `2508.02221` Eq. (6) $f$-sum rule | $x_c = 1.35113851$, $R_f(100) = 6.023655$ | Unchanged (exact theorem) |
| `2412.04322` Methods fit $C_0/(1+C_1|\omega|)$ | Not analyzed | New exact proof: $m^*_{\mathrm{opt}}(\omega\to 0)/m \sim \frac{\alpha_{\mathrm{bare}}}{\pi}(1+2 C_1 k_B T/\hbar)\ln(k_B T/\hbar\omega) \to +\infty$ |

---

## Reviewer Request 2

> *Please limit the Guo-Gu-Sachdev conclusions to the Delta_f = Delta_b = 1/4 solution, or extend the analysis to the critical phase with 1/4 < Delta_f < 1/2: arXiv:2004.05182 explicitly does not treat that phase, and arXiv:2203.16548 finds it at large doping with linear-in-T resistivity from the same time-reparameterization mechanism, so your doping ceiling and universal-ratio comparison do not rule out this mechanism for cuprates.*

### How Addressed

We **both** explicitly separate the $\Delta_f = \Delta_b = 1/4$ critical point (`arXiv:2004.05182`) from the overdoped $1/4 < \Delta_f < 1/2$ critical phase (`arXiv:2203.16548`) **and** carry out the **full exact extension** of the conformal resonance, stability, operator-dimension, and universal-ratio analysis across the entire $1/4 < \Delta_f < 1/2$ critical phase of `arXiv:2203.16548`, independently verified by full finite-$T$ Matsubara Schwinger–Dyson numerics:

1. **Branch (i) ($\Delta_f = \Delta_b = 1/4$, `2004.05182`)**: Explicitly restricted to this branch ($p_{\max}^{\mathrm{Lutt}} = 0.05262842$, correcting `$p < 0.526$` in Sec. 4.5 of `2004.05182`; physical $k=1/2$ stability ceiling $p_{\max}^{(A)}(1/2) = 0.04261430$; $g_{\mathrm{I}}(1/2, p) \in [1.738395, 1.981082]$).
2. **New exact extension to Branch (iii) ($1/4 < \Delta_f < 1/2$, $\Delta_b = 1/2 - \Delta_f$, `2203.16548`)**:
   - **Global conformal stability**: Constructing the $4\times 4$ IR conformal kernel $K_G(h) = W_\Sigma(h) W_G$ proves zero real resonances in $(1/2, 2)\setminus\{1\}$ and no principal-series ($h=1/2+is$) instability across the entire doping interval $p \in (0, 1)$, establishing explicitly that `2004.05182`'s doping ceiling does **not** restrict Phase (iii) (which is bounded below instead by `2203.16548`'s finite-$M$ spin-glass instability $p_c \approx 0.25$–$0.33$).
   - **New exchange-operator sublinear crossover at $p_{3/8} = 0.30332588$**: The omitted $-J^2 G_f(\tau)^2 G_f(-\tau)$ self-energy term has conformal scaling dimension $h_J(p) = 8\Delta_f(p) - 1$, crossing $h = 2$ at $\Delta_f = 3/8$, $p_{3/8} = 0.30332588$ ($g_{\mathrm{III}} = 0.628313$). Across $p_{3/8}$, $\det(1 - K_G(h_J))$ changes sign (`-0.98357` at $p=0.25 \to +0.56327$ at $p=0.35$). For all $p < p_{3/8}$ (including cuprate strange-metal dopings $p \lesssim 0.30$ and `2203.16548`'s $J=0.5t$ critical window $0.25 < p < 0.3033$), $h_J < 2$ is more relevant than the $h=2$ Schwarzian mode at finite $J$, generating a nonzero symmetric electron correction ($\delta G_{c,S}^{(J)}/(J^2 C_f^4) = -0.38314$ at $p=0.25$, $T^{0.91504}$) and a power-law diverging $C_v/T \propto T^{8\Delta_f - 3}$ (confirmed directly in Matsubara SD at $p=0.15, h_J=1.771$: cooling $\beta: 32 \to 192$ raises $\gamma(T)$ by $2.16\times$ at $J=1$ vs $1.45\times$ at $J=0$).
   - **New exact closed-form universal ratio $g_{\mathrm{III}}(p)$**: Derived from the exact $h=2$ left/right eigenvectors $v_2^R, v_2^L$ and the exact UV-source cancellation $v_2^L W_\Sigma(2) = \frac{1}{16(\frac{1}{2}-\Delta_b^2-\Delta_f^2)}(\Delta_b,\Delta_b,\Delta_f,\Delta_f)$ combined with $\mathcal{A}(\Delta_f,\theta_f) + k\mathcal{A}(\Delta_b,\theta_b) = 0$. Matches `2004.05182` identically (`< 1e-12`) on the $J \to 0$ boundary and is independently confirmed to `-0.22%` to `+2.94%` by full finite-$T$ Matsubara Schwinger–Dyson solutions of `2203.16548` Eqs. (5)–(8) at $p = 0.24, 0.50, 0.70$ and $J = 0, 0.5, 1.0$. At physical $k=1/2$, $g_{\mathrm{III}}(p)$ is even **smaller** than Branch (i)'s $g_{\mathrm{I}}$ across virtually all dopings: $g_{\mathrm{III}}(0^+) = 1.221015$, $g_{\mathrm{III}}(0.24) = 0.739251$, $g_{\mathrm{III}}(1/3) = 0.585802$, $g_{\mathrm{III}}(0.40) = 0.510405$, global minimum $0.377642$ at $p = 0.7000$, $g_{\mathrm{III}}(p) \le 1.2210$ for all $p \le 0.9794$ ($\le 1.9811$ for $p \le 0.9905$), diverging as $\Delta_b g_{\mathrm{III}} \to 3/(4\pi^4) = 0.0076995$ only as $p \to 1^-$ (reaching LSCO's $59.7$ only at $p = 0.999945$).
   - **Explicit large-$M$ scope boundary**: Following Sec. 7 of `2004.05182`, we explicitly state that this universal-ratio exclusion applies strictly to the **large-$M$ saddle-point** (local-$G_c$) time-reparameterization theory across both branches, whereas finite-$M$ dispersive corrections in $G_c(\mathbf{k}, i\omega_n)$ break the universality of $g$ and are not ruled out by the large-$M$ ratio alone.
3. **Correction of experimental cuprate benchmarks to directly verified opened sources**:
   - Replaced the previous submission's unverified Bi-2201 $\rho_0 = 2$ and $10\,\mu\Omega\text{ cm}$ values (which gave $R_{\mathrm{GGS}} = 149.7$–$748.3$) with directly verified numbers from opened sources: LSCO $p=0.24$ (`2205.04030`: $R_{\mathrm{GGS}} = 59.7$), Bi-2212 $p=0.23$ (`1805.02512` Fig. 2b, S3b, Tables 2–3: $\rho_0 \approx 22\,\mu\Omega\text{ cm}, A_1 = 0.62, \gamma = 12 \implies R_{\mathrm{GGS}} = 39.1$), Nd-LSCO $p=0.24$ (`1805.02512` Fig. 1a, Tables 2–3: $\rho_0 \approx 22, A_1 = 0.49, \gamma = 17 \implies R_{\mathrm{GGS}} = 21.8$), and Bi-2201 $p \approx 0.40$ (`1805.02512` SI Sec. 10: $A_1 = 0.90, \gamma = 10$ + `2107.07802` Fig. 2 / Martin 1990 curve: $\rho_0 \approx 80\,\mu\Omega\text{ cm} \implies R_{\mathrm{GGS}} = 18.7$).

### Old vs. New Numbers (Request 2)

| Quantity | Previous submission (#11860) | Revised submission |
|---|---|---|
| Phase (iii) ($1/4 < \Delta_f < 1/2$, `2203.16548`) doping stability | Not treated; Branch (i) ceiling $p_{\max}^{(A)} = 0.04261$ over-generalized | Proved globally UV/complex stable for all $p \in (0, 1)$; Branch (i) ceiling restricted to $\Delta_f = \Delta_b = 1/4$ |
| Phase (iii) $J^2$ sublinear crossover | Not treated | New exact threshold $p_{3/8} = 0.30332588$ ($h_J = 8\Delta_f - 1 = 2$); $h_J < 2$ dominates at finite $J$ for all $p < 0.3033$ |
| Phase (iii) universal ratio $g_{\mathrm{III}}(p)$ ($k=1/2$) | Not computed | New exact closed form: $g_{\mathrm{III}}(0^+) = 1.221015$, $g_{\mathrm{III}}(0.24) = 0.739251$, $g_{\mathrm{III}}(0.40) = 0.510405$, min $0.377642$ at $p=0.7000$; SD-verified to `-0.22%` to `+2.94%` |
| Cuprate $R_{\mathrm{GGS}}$ benchmarks | LSCO `59.7` ($30.1\times > g_{\mathrm{I}}$); unverified Bi-2201 `149.7–748.3` | Directly verified: LSCO `59.7` (**$80.7\times > g_{\mathrm{III}}$**), Bi-2212 `39.1` (**$51.4\times$**), Nd-LSCO `21.8` (**$29.5\times$**), Bi-2201 `18.7` (**$36.7\times$**); scope restricted to large-$M$ saddle point |

---

## Minor Precision & Citation Corrections

- Corrected `arXiv:2004.05182` section reference for the `$p < 0.526$` typo from `Sec. 5.5` to `Sec. 4.5` (matching the downloaded arXiv TeX source `betaJ4.tex`).
- Corrected `arXiv:2406.07608` equation reference for the fixed-length bosonic criticality constraint from `Eq. A7e` to `Eq. 7f / SI Eq. S1` (matching `main_let5.tex` and `supp5.aux`).
- Updated Grissonnanche et al. (`arXiv:2011.13054`) Table 2 input rates from rounded 3-digit values (`9.63, 10.66, 11.94, 12.60`, `63.7`) to exact printed Table 2 digits (`9.628, 10.663, 11.937, 12.595`, `63.729`), shifting $\alpha: 1.20 \to 1.198$, $R_{\mathrm{el}}: 8.294 \to 8.296$, $\xi_v/a: 1.6982 \to 1.6985$, $R^2: 0.98116 \to 0.98117$, and $p_{\mathrm{best}}: 11.61 \to 11.62$ (all conclusions unchanged).
- Added `arXiv:2203.16548` to `## Sources` (19 directly opened sources total).
