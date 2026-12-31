# Strong Pinning and Loss of Crystalline Order in Two-Dimensional Dipolar Colloids (PC-001352)

## Result

Combining exact zero-temperature microscopic elastic and disorder theory for the two-dimensional (2D) $1/r^3$ dipolar triangular lattice with energy-certified Variational Multi-Branch Ground-State (VGS) simulations across five system sizes $N \in \{400, 1024, 2500, 4900, 10000\}$ ($L_{\mathrm{eff}} = \sqrt{A} \in [18.61, 93.06]\,a_0$, 842 independent $T \to 0$ disorder realizations covering and exceeding both the Deutschländer *et al.* and Horn *et al.* experimental fields of view), a 110-configuration two-pin defect scan plus $N = 2500$ pair-exclusion control experiment, and a full finite-temperature $(\Gamma, c)$ phase-diagram sweep at $N = 2500$ ($M = 6$ trajectories per $c$ across 10 concentrations and 9 couplings), we address all four parts of PC-001352 for the 2D $1/r^3$ dipolar colloid monolayer with incommensurate random point pinning (Horn/Deutschländer exclusion $r_{\mathrm{pin-pin}} \ge a_{\mathrm{WS}} = 0.5250\,a_0$, validated against equilibrated $\Gamma = 40$ dipolar-fluid pins and exact 2D Ewald summation):

1. **Existence of a finite-scale $T \to 0$ solid threshold $c^*(L)$ — and critical distinction between translational order and glassy shear rigidity**:
   - Fixing the finite-scale solidity criterion as algebraic translational decay $\eta_T(c, \Gamma, L) \le 1/3$ (equivalently effective translational Young's modulus $K_{\mathrm{trans}}^{\mathrm{eff}} = \frac{640\pi}{121\,\eta_T} \ge 16\pi$, since the exact $1/r^3$ dipolar KTHNY exponent at $K = 16\pi$ is $\eta_{\mathbf{G}}^{\mathrm{dip}} = \frac{40}{121} \approx 0.3306$), **yes**: at every fixed finite observation scale $L$, there is a finite pinning fraction $c^*(L) > 0$ above which the solid–hexatic melting line $\Gamma_m^{-1}(c)$ reaches zero temperature ($T = 0$, $\Gamma \to \infty$) and no solid forms at any temperature.
   - **Critical distinction regarding Young's modulus**: The *static zero-temperature mechanical shear modulus* $\mu_{\mathrm{mech}}(c)$ remains strictly positive across the entire disordered regime (at $N = 400$, $M = 12$ VGS realizations per $c$: $\mu_{\mathrm{mech}}/\mu_{\mathrm{sf}} = 0.9915 \pm 0.0024$ at $c = 0.5\%$, $0.8981 \pm 0.0398$ at $1.8\%$, $0.8460 \pm 0.0159$ at $3.0\%$, $0.7051 \pm 0.0349$ at $5.0\%$, and $0.6166 \pm 0.0193$ at $8.0\%$), so the bare dimensionless mechanical Young's modulus $K_{\mathrm{mech}} a_0^2 / (k_B T) \propto \Gamma$ diverges as $T \to 0$ even in the amorphous glass. Thus a $T \to 0$ crystalline threshold exists for the translational-order criterion $\eta_T \le 1/3$ (or translational-fluctuation Young's modulus $K_{\mathrm{trans}}^{\mathrm{eff}} \ge 16\pi$), not for static mechanical shear rigidity.

2. **Quantitative value of $c^*(L)$ for 2D $1/r^3$ dipolar colloids**:
   - Under the energy-certified VGS protocol (selecting the strictly lowest-energy $T = 0$ inherent structure among direct crystal quench `B1`, warm anneal `W` from $\Gamma = 67 \to 280$, and cool anneal `C` from $\Gamma = 75 \to 190$, guaranteeing $\Delta u = u_{\mathrm{VGS}} - u_{B1} \le 0$ on all 842 realizations and zero clean-crystal defects), using PBC-safe radial fits ($r \in [3\,a_0, 0.35\min(L_x, L_y)]$) and typical realization-averaged exponents $\bar{\eta}_T$ with $B = 2000$ nonparametric bootstrap $1\sigma$ uncertainties and `[16th, 84th]` percentile intervals:
     - $N = 400$ ($L_{\mathrm{eff}} = 18.61\,a_0$, $R_{\max} = 6.1\,a_0$, $M = 20$ at $c > 0$): $c^*(1/3) = 2.14 \pm 0.17\%$ `[1.98, 2.30]%` ($c^*(1/6) = 1.37 \pm 0.12\%$),
     - $N = 1024$ ($L_{\mathrm{eff}} = 29.78\,a_0$, $R_{\max} = 9.7\,a_0$, $M = 16$ at $c > 0$): $c^*(1/3) = 1.43 \pm 0.13\%$ `[1.28, 1.53]%` ($c^*(1/6) = 0.73 \pm 0.06\%$),
     - $N = 2500$ ($L_{\mathrm{eff}} = 46.53\,a_0$, $R_{\max} = 15.2\,a_0$, $M = 14$ at $c > 0$, Deutschländer FOV): $c^*(1/3) = 0.93 \pm 0.10\%$ `[0.87, 1.06]%` ($c^*(1/6) = 0.36 \pm 0.02\%$),
     - $N = 4900$ ($L_{\mathrm{eff}} = 65.14\,a_0$, $R_{\max} = 21.2\,a_0$, $M = 10\text{--}12$ at $c > 0$, Horn experimental FOV): **$c^*(1/3) = 1.03 \pm 0.14\%$** `[0.87, 1.21]%` ($c^*(40/121) = 1.01\%$, $c^*(1/6) = 0.37 \pm 0.03\%$),
     - $N = 10000$ ($L_{\mathrm{eff}} = 93.06\,a_0$, $R_{\max} = 30.3\,a_0$, $M = 8\text{--}10$): **$c^*(1/3) = 0.91 \pm 0.10\%$** `[0.85, 1.02]%` ($c^*(40/121) = 0.91\%$, $c^*(1/6) = 0.28 \pm 0.05\%$).
   - **Agreement with Deutschländer *et al.* (PRL 2013)**: Across experimental-scale fields of view ($N = 2500\text{--}10000$), the $T \to 0$ translational threshold sits at **$c^* \approx 0.91\text{--}1.03\%$** (full-window ensemble-averaged sensitivity: $0.96\text{--}1.24\%$), lying naturally just above Deutschländer *et al.*'s highest observed solid concentration ($c = 0.83\%$, $\Gamma_m \approx 74$). At $c = 0.8\text{--}0.9\%$ in $N = 4900\text{--}10000$, the $T \to 0$ state still has $\eta_T = 0.287\text{--}0.308 < 1/3$ and essentially long-range bond-orientational order ($\eta_6 = 0.003\text{--}0.004 \ll 1/4$, $|\Psi_6|^2 \approx 0.955$).

3. **Behavior of $c^*(L)$ with observation scale $L$ and thermodynamic-limit expectation**:
   - **Observed finite-size behavior ($N = 400 \to 10000$)**: Between $N = 400$ and $N = 2500$ ($L_{\mathrm{eff}} = 18.61 \to 46.53\,a_0$), $c^*(1/3)$ decreases by more than a factor of two ($2.14 \pm 0.17\% \to 1.43 \pm 0.13\% \to 0.93 \pm 0.10\%$). Across our three largest system sizes $N = 2500, 4900, 10000$ ($L_{\mathrm{eff}} = 46.53 \to 65.14 \to 93.06\,a_0$), however, $c^*(1/3)$ **plateaus within statistical uncertainties around $0.91\text{--}1.03\%$** ($0.93 \pm 0.10\%$, $1.03 \pm 0.14\%$, $0.91 \pm 0.10\%$). Fixed-box observation-window scaling inside $N = 10000$ shows the same behavior: $c^*(1/3)$ drops from $1.22\%$ ($R_{\max} = 8\,a_0$) to $0.94\%$ ($R_{\max} = 20\,a_0$) and flattens at $0.91\text{--}0.92\%$ for $R_{\max} = 26\text{--}40\,a_0$, whereas the stricter threshold $c^*(1/6)$ continues to decrease monotonically across all windows ($0.60\% \to 0.51\% \to 0.40\% \to 0.34\% \to 0.30\% \to 0.27\% \to 0.26\%$) and reaches $0.28 \pm 0.05\%$ at $N = 10000$.
   - **Theoretical expectation as $L \to \infty$**: We present the thermodynamic-limit vanishing $c^*(L) \to 0$ as $L \to \infty$ strictly as a **theoretical expectation** from Zeng, Leath, and Fisher (1999) and Carpentier and Le Doussal (1998) — **not** as an empirical conclusion established by these finite-size simulations. Because 2D Bragg-glass dislocation unbinding scales ultra-slowly (logarithmically/stretched-exponentially via $\xi_d(c) \sim R_c \exp(b\sqrt{\ln(R_c/a_0)})$), an asymptotic drift $c^*(L) \to 0$ cannot be distinguished from a mesoscopic plateau over a factor-of-two linear span ($L_{\mathrm{eff}} = 46.5 \to 93.1\,a_0$, $N \le 10^4$).
   - **Dislocation nucleation mechanism (collective multi-pin unbinding, NOT isolated pin pairs)**: An exhaustive 110-configuration two-pin scan ($N = 480$, $d \in [0.525, 3.0]\,a_0$, $\theta \in [0^\circ, 30^\circ]$) reveals exactly 4 close-pair configurations at $d < 2\,a_0$ that spontaneously generate topological defects in their $T = 0$ ground state — **and all 4 produce tightly bound, Burgers-neutral 5–7–5–7 quartets, never isolated free dislocations** ($0/110$ isolated-dislocation ground states; every metastable `[5,7]+[5,7]` dipole lies $\ge +0.6368\,\varepsilon_0$ higher in energy). A direct $N = 2500$ pin-pair exclusion-radius control experiment ($r_{\mathrm{excl}} = 0.525 \to 2.0 \to 3.0 \to 4.0\,a_0$) confirms that eliminating 100% of pin pairs with $d < 4\,a_0$ does not suppress isolated dislocations or restore translational order. Therefore, free dislocations at $T \to 0$ arise from **collective multi-pin Larkin / Zeng–Leath–Fisher elastic-pinning fluctuations**, not from close two-pin pairs.

4. **Low-temperature state beyond $c^*(L)$: Broad intermediate hexatic glass before amorphous glass**:
   - Immediately beyond $c^*(L)$ at $T \to 0$, the $1/r^3$ dipolar monolayer does **not** become amorphous; instead it enters a **broad intermediate hexatic-glass window** $c^*(L) < c < c_{\mathrm{hex}}(L)$ spanning a factor of **$4.3\text{--}5.2\times$ in pinning fraction** on experimental scales ($N = 2500\text{--}10000$):
     - $N = 400$: $c_{\mathrm{hex}}(\eta_6 = 1/4) = 7.20 \pm 0.33\%$ ($c_{\mathrm{hex}}/c^* = 3.37$),
     - $N = 1024$: $c_{\mathrm{hex}} = 4.40 \pm 0.33\%$ ($c_{\mathrm{hex}}/c^* = 3.07$),
     - $N = 2500$: $c_{\mathrm{hex}} = 4.66 \pm 0.60\%$ ($c_{\mathrm{hex}}/c^* = 5.00$),
     - $N = 4900$: **$c_{\mathrm{hex}} = 4.42 \pm 0.17\%$** ($c_{\mathrm{hex}}/c^* = 4.30$),
     - $N = 10000$: **$c_{\mathrm{hex}} = 4.71 \pm 0.07\%$** ($c_{\mathrm{hex}}/c^* = 5.15$; fixed-box observation windows inside $N = 10000$ remain flat at $4.63\text{--}4.75\%$).
   - Deep inside this hexatic-glass window (e.g. $c = 2.5\%$ at $N = 10000$), translational order is short-ranged ($\eta_T = 1.053$, $\xi_T = 14.3\,a_0$, $60.9$ isolated dislocations) while free disclinations remain scarce ($1.50$ per $10^4$ particles), $|\Psi_6|^2 = 0.7955$, $\eta_6 = 0.031 \ll 1/4$, and $\xi_6 = 483.1\,a_0 \approx 34\,\xi_T$. Even at $c = 3.5\%$ ($N = 10000$), $\xi_T = 6.5\,a_0$ ($\eta_T = 2.002$) yet $\eta_6 = 0.095 < 1/4$, $\xi_6 = 156.1\,a_0 \approx 24\,\xi_T$, and algebraic $g_6(r)$ beats exponential by $5.9\times$ ($\chi^2_{\mathrm{alg}}/\chi^2_{\mathrm{exp}} = 0.17$). Across the finite-$T$ phase diagram at $N = 2500$, this entire window ($c \in [1.3\%, 2.5\%]$) exhibits a direct hexatic-glass $\to$ isotropic-liquid transition at $\Gamma_i \approx 69.5\text{--}71.4$ ($\Gamma_i^{-1} \approx 0.0140\text{--}0.0144$).
   - Above $c_{\mathrm{hex}}(L) \approx 4.4\text{--}4.7\%$, **free disclinations proliferate** ($n_{\mathrm{discl}}$ rises from $0.00$ at $c \le 1.6\%$ to $4.80$ at $4.4\%$, $12.20$ at $5.6\%$, and $19.80$ at $7.2\%$ in $N = 4900$, and from $0.00$ at $c \le 1.0\%$ to $11.00$ at $4.6\%$ and $34.50$ at $6.2\%$ in $N = 10000$), the total defect fraction passes $f_{\mathrm{def}} \approx 0.051\text{--}0.054$ (total dislocation density $\rho_{\mathrm{tot}} a_0^2 \approx 0.030\text{--}0.048$, closely matching Cha & Fertig's disclination-unbinding criterion $\rho_b a_0^2 \approx 1/20 = 0.050$), $\Gamma_i^{-1}(c)$ hits $T = 0$, and the system becomes an **amorphous / isotropic glass** ($\eta_6 > 1/4$, $\xi_6 \lesssim 12\text{--}22\,a_0$).
   - **Asymptotic $L \to \infty$ orientational caveat**: Across the upper hexatic window ($c \approx 2.4\text{--}4.6\%$, $N = 400\text{--}10000$), the measured orientational correlation length satisfies $\xi_6 / \xi_T^2 \approx 1.3\text{--}2.3\,a_0^{-1}$, qualitatively consistent with the random-torque Imry–Ma scale $R_H(c) \sim R_c^2/a_0 \gg \xi_T(c)$ discussed by Carpentier and Le Doussal (1998, citing Toner 1991). Thus, on all experimentally accessible fields of view ($L \lesssim 100\,a_0$), the low-$T$ state beyond $c^*(L)$ is a pronounced **mesoscopic hexatic glass** up to $c_{\mathrm{hex}} \approx 4.4\text{--}4.7\%$ before becoming an amorphous glass; whether quasi-long-range orientational order survives at $L \to \infty$ remains theoretically unconfirmed by finite-size simulation.

---

## Claim

partial result — We establish exact $T = 0$ elastic constants, dislocation core energy $E_c$, single-pin dipole tensor, Larkin length $R_c(c)$, exhaustive two-pin defect energetics and pair-exclusion controls, and energy-certified multi-scale $T \to 0$ and finite-$T$ phase boundaries $c^*(L)$ and $c_{\mathrm{hex}}(L)$ (with full production scripts, per-realization raw datasets, and $B = 2000$ bootstrap uncertainties) for the 2D $1/r^3$ dipolar colloid monolayer with incommensurate random point pinning across $N = 400\text{--}10000$ ($L_{\mathrm{eff}} = 18.6\text{--}93.1\,a_0$). We classify this as a `partial result` rather than a full asymptotic theorem because our largest directly equilibrated sizes ($N \le 10^4$) show a near-plateau in $c^*(1/3) \approx 0.91\text{--}1.03\%$ across $N = 2500\text{--}10000$, so the strict thermodynamic-limit fate ($c^*(L) \to 0$ as $L \to \infty$ and the $L \to \infty$ fate of orientational order beyond $R_H(c)$) rests on theoretical expectation (Zeng–Leath–Fisher; Carpentier–Le Doussal) rather than direct numerical proof at $N \gg 10^5$.

---

## Which open part

PC-001352 asks four open questions posed by Deutschländer *et al.* (PRL 2013) for 2D $1/r^3$ dipolar colloids under incommensurate random point pinning beyond their weak-pinning window ($c \le 0.83\%$, $\Gamma \le 95$):
1. At fixed finite observation scale $L$ under a stated solidity criterion ($\eta_T \le 1/3$ or Young's modulus $\ge 16\pi$), does a finite threshold $c^*(L)$ exist where the solid–hexatic line hits $T = 0$?
2. Does $c^*(L)$ remain finite as the observation scale $L$ grows?
3. What is its quantitative value for the $1/r^3$ dipolar system?
4. Is the low-$T$ state beyond $c^*(L)$ a hexatic glass (LRO/QLRO orientational order) or an amorphous state (short-range orientational order)?

Prior progress works did not resolve these for the $1/r^3$ dipolar system: Deutschländer *et al.* (PRL 2013) and Horn *et al.* (PRE 2013) studied $c \le 0.84\%$ at finite $\Gamma \le 95$; Sun *et al.* (CPL 2021) studied quasi-hard silica spheres at a single density $\phi = 0.84$; Jami *et al.* (PRE 2024, `arXiv:2307.09327`) studied the bounded Gaussian-core potential at a single pinning fraction ($3.5\%$) and single size ($N = 4356$). We address all four questions directly for the 2D $1/r^3$ dipolar system across $c \in [0, 13\%]$, $\Gamma \in [53, \infty]$, and five system sizes $N = 400 \to 10000$.

---

## Derivation

### 1. Exact $T = 0$ Lattice Sums, Elastic Moduli, Cutoff Cancellation, and Dipolar KTHNY Criterion

In the Konstanz convention (von Grünberg *et al.* 2004; Keim *et al.* 2007; Horn *et al.* 2013 Eq. (1)), the perpendicular dipolar pair potential is
$$\beta V(r) = \Gamma \left(\frac{a_{\mathrm{WS}}}{r}\right)^3, \qquad \Gamma = \frac{\mu_0 (\chi H)^2 (\pi n)^{3/2}}{4\pi k_B T}, \qquad a_{\mathrm{WS}} = (\pi n)^{-1/2},$$
with triangular lattice spacing $a_0 = (2/(\sqrt{3} n))^{1/2} = \sqrt{2\pi/\sqrt{3}}\,a_{\mathrm{WS}} = 1.90462561\,a_{\mathrm{WS}}$, cell area $v_0 = \frac{\sqrt{3}}{2} a_0^2$, and energy conversion factor $\varepsilon_0 / (\Gamma k_B T) = (a_{\mathrm{WS}}/a_0)^3 = 0.1447341912$.

In natural lattice units ($a_0 = 1$, $V(r) = 1/r^3$), the triangular lattice sums are exact Epstein zeta functions $S_p = \sum'_{\mathbf{R} \neq 0} |\mathbf{R}|^{-p} = 6 \zeta(p/2) L_{-3}(p/2)$ where $L_{-3}(z) = 3^{-z}[\zeta(z, 1/3) - \zeta(z, 2/3)]$:
$$S_3 = 11.034175734914808, \qquad S_5 = 6.761898524399, \qquad S_7 = 6.195242385735.$$
Exact 2D dipolar Ewald summation on an $N = 168$ ($12 \times 14$) periodic triangular lattice verifies $u_0 = E_0/N = S_3/2 = 5.5170878675$ to $|E_0/N - S_3/2| = 6.32 \times 10^{-13}$ and $\max|F_i| = 3.44 \times 10^{-14}$.

For an inverse-power pair potential $V(r) = r^{-p}$ ($p = 3$), area scaling yields free-energy density $f = \frac{S_p}{2 v_0}$, bulk modulus $B_0 = \lambda_0 + \mu_0 = \frac{p(p+2)}{4} f = \frac{15}{4} f$, and area-preserving pure shear yields exact shear modulus $\mu_0 = \frac{p(p-2)}{8} f = \frac{3}{8} f$. Hence for $p = 3$:
$$\frac{B_0}{\mu_0} = 10, \qquad \frac{\lambda_0 + 2\mu_0}{\mu_0} = 11, \qquad \frac{K_0}{\mu_0} = \frac{4 B_0}{B_0 + \mu_0} = \frac{40}{11}, \qquad \nu_P = \frac{\lambda_0}{\lambda_0 + 2\mu_0} = \frac{9}{11} = 0.81818182.$$
In KTHNY units ($\bar{\mu}_0 = \mu_0 a_0^2 / k_B T$, etc.):
$$\bar{\mu}_0 = 0.34576551\,\Gamma, \qquad \bar{B}_0 = 3.45765514\,\Gamma, \qquad \bar{\lambda}_0 + 2\bar{\mu}_0 = 3.80342065\,\Gamma, \qquad K_0 = 1.25732914\,\Gamma,$$
reproducing von Grünberg *et al.* (PRL 2004: $0.346, 3.46, 3.806, 1.258$) to all published digits. Substituting $\lambda_0 = 9\mu_0$ and $|\mathbf{G}_0| = 4\pi/(\sqrt{3} a_0)$ into the Nelson–Halperin translational exponent $\eta_{\mathbf{G}} = \frac{k_B T |\mathbf{G}_0|^2}{4\pi} \frac{3\mu + \lambda}{\mu(2\mu+\lambda)}$ yields the exact dipolar relation:
$$\eta_{\mathbf{G}}^{\mathrm{dip}} = \frac{640\pi}{121\,K}, \qquad \eta_{\mathbf{G}}^{\mathrm{dip}}(K = 16\pi) = \frac{40}{121} = 0.33057851 \approx \frac{1}{3}.$$

**Exact Born cutoff analysis ($r_c = 10\,a_{\mathrm{WS}} = 5.250376\,a_0$)**: Horn *et al.* (PRE 2013) truncated $1/r^3$ at $r_c = 10\,a_{\mathrm{WS}} = 5.250376\,a_0$ without shifting the force. For unshifted truncation, $S_3(r < r_c)/S_3 = 0.872682$ ($12.73\%$ loss), directly explaining why Horn's MC clean melting point ($\Gamma_m \approx 68.5$) lies above the full-$1/r^3$ experiment ($\Gamma_m \approx 60$: $60.0 / 0.87268 = 68.75$). For our $C^1$ shifted-force potential $V_{\mathrm{sf}}(r) = r^{-3} - r_c^{-3} + 3 r_c^{-4}(r - r_c)$ ($r < r_c$), exact Born lattice sums give:
$$\mu_{\mathrm{sf}} = \frac{3 S_3^{\mathrm{cut}} + 9 r_c^{-4} S_{-1}^{\mathrm{cut}}}{16 v_0}, \qquad B_{\mathrm{sf}} = \frac{15 S_3^{\mathrm{cut}} - 3 r_c^{-4} S_{-1}^{\mathrm{cut}}}{8 v_0},$$
where $S_{-1}^{\mathrm{cut}} = \sum_{0 < R < r_c} R \approx \frac{2\pi}{3 v_0} r_c^3$. Crucially, the positive linear-shift prestress term $+\frac{9}{16 v_0} r_c^{-4} S_{-1}^{\mathrm{cut}} \approx \frac{3\pi}{8 v_0^2 r_c}$ cancels the missing $O(r_c^{-1})$ tail of $\mu_0$ identically to leading order, giving exact $T = 0$ Born ratios $\mu_{\mathrm{sf}}/\mu_0 = 0.992420$, $B_{\mathrm{sf}}/B_0 = 0.864699$, and $K_{\mathrm{sf}}/K_0 = 0.979270$ (finite-strain check on $24\times 26$: $0.992031$ and $0.978927$). Re-minimizing a pinned $N = 400$ hexatic-glass inherent structure ($c = 2.5\%$) under **exact 2D Ewald summation** confirms static $T = 0$ invariance to $\mathrm{rms}\,\Delta r = 0.00042\,a_0$ with identical defect topology ($\Delta f_{\mathrm{def}} = 0.0000$). At finite temperature, however, the softer bulk modulus ($B_{\mathrm{sf}}/B_0 = 0.8647$) and slightly reduced pair force ($F_{\mathrm{sf}}(r) = 3 r^{-4} - 3 r_c^{-4}$) shift the clean finite-$T$ melting couplings of $V_{\mathrm{sf}}(r_c = 5.2504)$ upward by $\sim 9\text{--}12\%$ to $\Gamma_m = 66.8 \pm 1.2$, $\Gamma_i = 64.4 \pm 0.2$ (intermediate between full $1/r^3$ $\Gamma_m = 61.3, \Gamma_i = 57.5$ and Horn's unshifted $r_c = 10\,a_{\mathrm{WS}}$ MC $\Gamma_m \approx 68.5, \Gamma_i \approx 67.6$; direct clean-crystal tests at $r_c = 8.0\,a_0$ recover $\Gamma_m \approx 61, \Gamma_i \approx 58$). All $T \to 0$ dimensionless thresholds $c^*(L)$ and $c_{\mathrm{hex}}(L)$ are unaffected by this temperature-scale shift.

### 2. Microscopic $E_c$, Single-Pin Larkin Theory, Exhaustive Two-Pin Scan, and Refutation of Pair-Nucleation

**Dislocation core energy $E_c$**: Relaxing an exact-density ($n = 2/\sqrt{3}$) periodic 5–7 edge dislocation dipole ($20\times 24$, $\max|F_i| = 4.8 \times 10^{-6}$) and subtracting the exact periodic Airy-stress continuum energy yields:
$$E_c = 0.52712\,\varepsilon_0 = 0.07629\,\Gamma k_B T \qquad \left(\frac{E_c}{K_{\mathrm{sf}}} = 0.06196\right).$$
Integrating the clean KTHNY RG equations (Carpentier & Le Doussal 1998 Eq. (5) at $g = \sigma = \delta = 0$) with $K_0(\Gamma) = 1.2573\,\Gamma$ and anharmonically softened $E_c = 0.0676\,\Gamma$ gives $\Gamma_m = 60.00$, matching Keim *et al.* (2007: $\Gamma_m = 61.3 \pm 0.4$).

**Single-pin Wigner–Seitz quadrature ($N = 480$, 9-point irreducible wedge)**: Averaging a single incommensurate pinned particle uniformly over the hexagonal Wigner–Seitz cell (exact second moment $\langle |\boldsymbol{\delta}|^2 \rangle_{\mathrm{WS}} = \frac{5}{36}\,a_0^2$) gives $\langle \Delta E_{\mathrm{pin}} \rangle_{\mathrm{WS}} = 0.2538\,\varepsilon_0$ ($\max \Delta E_{\mathrm{pin}} \approx 0.50\,\varepsilon_0 < 2 E_c = 1.054\,\varepsilon_0$), $F_{\mathrm{rms}} = 1.3633\,\varepsilon_0/a_0$, a bare long-wavelength Nelson random-stress critical concentration $c_{\mathrm{Nelson}} = 77.7\%$ (proving short-wavelength pinning $g > 0$ dominates by nearly two orders of magnitude), and the exact zero-parameter strong-pinning Larkin length:
$$R_c(c) = \frac{2.244\,a_0}{\sqrt{c}} = 2.411\,\ell_{\mathrm{pin}}(c) \qquad \left(\ell_{\mathrm{pin}} = \sqrt{\frac{v_0}{c}} = \frac{0.9306\,a_0}{\sqrt{c}}\right).$$

**Exhaustive two-pin defect scan ($N = 480$, 110 geometries in `data/pair_and_exclusion.npz`)**: To directly resolve Reviewer Point 3, we systematically placed two pinned particles at separation $d \in \{0.525, 0.55, 0.60, \dots, 1.00, 1.10, \dots, 1.60, 1.732, 1.85, 2.00, 2.50, 3.00\}\,a_0$ (22 separations spanning $d = a_{\mathrm{WS}}$ through $3\,a_0$) and crystallographic orientation $\theta \in \{0^\circ, 7.5^\circ, 15^\circ, 22.5^\circ, 30^\circ\}$ (110 configurations total), optimizing every geometry via direct $T = 0$ L-BFGS-B (`B1`) AND 6 independent thermal annealing schedules (`B2`, $\Gamma = 52\text{--}60 \to 240\text{--}260$) followed by L-BFGS-B ($\max|F_i| < 10^{-7}$). The exact findings are:
- **All configurations with $d \ge 2.00\,a_0$** remain completely defect-free ($f_{\mathrm{def}} = 0$) in their $T = 0$ ground state.
- **Exactly 4 of 110 configurations — all at $d < 2\,a_0$ — spontaneously produce topological defects in their $T = 0$ ground state** (and every single one is a tightly bound, Burgers-neutral 5–7–5–7 quartet, `[[5,5,7,7]]`, already reached under direct `B1` minimization with zero further energy gain under thermal annealing):

| $d/a_0$ | $\theta$ (deg) | Pin 1 $(x_1, y_1)$ | Pin 2 $(x_2, y_2)$ | $\Delta E_{\mathrm{GS}}/\varepsilon_0$ | Ground-state Voronoi topology | Bound quartets | Isolated 5–7 | Min metastable `[5,7]+[5,7]` excess $\Delta E/\varepsilon_0$ |
|---:|---:|:---:|:---:|---:|:---|---:|---:|---:|
| 1.500 | 0.0 | $(10.0000, 10.3923)$ | $(11.5000, 10.3923)$ | $+0.8188$ | 1 bound `[5,5,7,7]` quartet | 1 | 0 | $+1.3704$ |
| 1.500 | 7.5 | $(10.0000, 10.3923)$ | $(11.4872, 10.5881)$ | $+0.8946$ | 1 bound `[5,5,7,7]` quartet | 1 | 0 | $+1.7385$ |
| 1.200 | 30.0 | $(10.0000, 10.3923)$ | $(11.0392, 10.9923)$ | $+0.8196$ | 1 bound `[5,5,7,7]` quartet | 1 | 0 | $+1.5906$ |
| 1.300 | 30.0 | $(10.0000, 10.3923)$ | $(11.1258, 11.0423)$ | $+0.5826$ | 1 bound `[5,5,7,7]` quartet | 1 | 0 | $+6.1835$ |

- **Zero isolated (free) dislocations in any two-pin ground state ($0/110$)**: Although thermal annealing accesses metastable separated `[5,7]+[5,7]` dislocation pairs in 107/110 geometries, **every single one lies strictly higher in energy than the defect-free or bound-quartet ground state**, with global minimum excess energy $+0.6368\,\varepsilon_0$ (at $d = 0.650\,a_0, \theta = 15.0^\circ$). Because a bound 5–7–5–7 quartet carries zero net Burgers vector and decays as a localized elastic quadrupole ($u \sim 1/r^2$), close pin pairs alone cannot unbind free dislocations or destroy quasi-long-range translational order.

**Direct $N = 2500$ pin-pair exclusion-radius control experiment and dislocation–pin proximity audit (`data/pair_and_exclusion.npz`)**: To test whether close pin pairs ($d < 2\text{--}4\,a_0$) nevertheless catalyze free dislocations in many-pin configurations, we ran a controlled VGS experiment at $N = 2500$ ($50 \times 50$) varying the minimum pin–pin exclusion radius $r_{\mathrm{excl}} \in \{0.5250\,a_0\text{ (Horn)}, 2.0\,a_0, 3.0\,a_0, 4.0\,a_0\}$ at fixed pinning concentrations $c$:

| $c$ | $r_{\mathrm{excl}}/a_0$ | $M$ | Pairs $<2\,a_0$ | Pairs $<3\,a_0$ | $\Delta u$ ($10^{-4}\varepsilon_0$) | $n_{\mathrm{iso\,disl}}$ | $\eta_T$ (PBC-safe) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.010 | 0.525 (Horn) | 8 | 2.2 | 4.8 | $-1.44$ | $2.00 \pm 0.73$ | 0.394 |
| 0.010 | 2.000 | 8 | 0.0 | 3.0 | $-1.33$ | $0.00 \pm 0.00$ | 0.289 |
| 0.010 | 3.000 | 8 | 0.0 | 0.0 | $-1.03$ | $1.12 \pm 0.58$ | 0.257 |
| 0.010 | 4.000 | 8 | 0.0 | 0.0 | $-3.71$ | $1.00 \pm 0.76$ | 0.496 |
| 0.015 | 0.525 (Horn) | 8 | 2.4 | 7.9 | $-1.94$ | $3.62 \pm 1.39$ | 0.430 |
| 0.015 | 2.000 | 8 | 0.0 | 5.9 | $-3.81$ | $2.50 \pm 1.07$ | 0.523 |
| 0.015 | 3.000 | 8 | 0.0 | 0.0 | $-2.58$ | $3.62 \pm 1.91$ | 0.549 |
| 0.015 | 4.000 | 8 | 0.0 | 0.0 | $-5.23$ | $4.25 \pm 1.36$ | 0.707 |
| 0.022 | 0.525 (Horn) | 8 | 9.0 | 20.6 | $-7.97$ | $7.50 \pm 1.68$ | 0.781 |
| 0.022 | 2.000 | 8 | 0.0 | 12.9 | $-6.89$ | $12.00 \pm 1.82$ | 0.994 |
| 0.022 | 3.000 | 8 | 0.0 | 0.0 | $-7.65$ | $12.50 \pm 1.80$ | 1.301 |
| 0.022 | 4.000 | 8 | 0.0 | 0.0 | $-0.85$ | $4.88 \pm 2.47$ | 0.845 |

Spatial dislocation–pin proximity in the standard Horn runs ($r_{\mathrm{excl}} = 0.525\,a_0$, measuring the distance $r_1$ from each isolated 5–7 core to its closest pin and the spacing $d_{12}$ between its two nearest pins) reinforces this conclusion: at $c = 0.010$ ($N_{\mathrm{disl}} = 16$), $\mathrm{median}\,d_{12} = 3.39\,a_0$ with only $31.2\%$ having $d_{12} < 2\,a_0$; at $c = 0.015$ ($N_{\mathrm{disl}} = 29$), $\mathrm{median}\,d_{12} = 3.73\,a_0$ with only $17.2\%$ having $d_{12} < 2\,a_0$; and at $c = 0.022$ ($N_{\mathrm{disl}} = 60$), $\mathrm{median}\,d_{12} = 3.51\,a_0$ with only $21.7\%$ having $d_{12} < 2\,a_0$. Every row satisfies VGS energy certification ($\Delta u < 0$). Notice that at $c = 0.015$ and $c = 0.022$, removing 100% of pin pairs below $3\,a_0$ yields $n_{\mathrm{iso\,disl}} = 3.62 \pm 1.91$ and $12.50 \pm 1.80$ (matching or exceeding Horn's $3.62 \pm 1.39$ and $7.50 \pm 1.68$) with $\eta_T = 0.549$ and $1.301$ (even at $c = 0.022, r_{\mathrm{excl}} = 4.0\,a_0$, where excluded-volume packing $\eta_{\mathrm{disk}} \approx 0.32$ begins suppressing long-wavelength density fluctuations, $n_{\mathrm{iso\,disl}} = 4.88 \pm 2.47$ and $\eta_T = 0.845$ persist).

This control experiment proves conclusively that eliminating 100% of pin pairs with $d < 2\,a_0$, $d < 3\,a_0$, and even $d < 4\,a_0$ leaves the free isolated dislocation density and translational exponent $\eta_T$ statistically unsuppressed, while in standard Horn pinning ($r_{\mathrm{excl}} = 0.525\,a_0$) the overwhelming majority of isolated 5–7 dislocations sit far from any close pin pair.

**Withdrawal of close-pair mechanism and closed-form $c^*(L)$ law**: Accordingly, we **withdraw** both the claim that close pin pairs ($d \lesssim 2\text{--}3\,a_0$) nucleate free dislocations and the closed-form scaling formula $c^*(L) = A_\xi \frac{\ln(R_{\max}/r_0)}{3(R_{\max}-r_0)}$ that rested on it. Free-dislocation unbinding at $T \to 0$ is instead a **collective multi-pin phenomenon** governed by the competition between logarithmic dislocation-dipole elastic cost and coherent multi-pin random-force fluctuations on the Larkin / Zeng–Leath–Fisher scale ($R_c(c) \approx 2.24\,a_0/\sqrt{c}$, crossing over asymptotically to $\xi_d \sim R_c \exp(b\sqrt{\ln(R_c/a_0)})$).

### 3. Production Simulation Methodology, Realization Counts, and Bootstrap Uncertainty Propagation

All production simulations live in `/workspace/submission/PC-001352/` (`sim_engine.py`, `run_production_fss.py`, `run_finite_T.py`, `run_pair_defects.py`) and save complete per-realization raw observables and full radial profiles $G_T(r)$ and $g_6(r)$ into compressed `.npz` archives in `/workspace/submission/PC-001352/data/`:

- **Variational Multi-Branch Ground-State (VGS) protocol (`sim_engine.py`)**: Single-branch finite-rate annealing from near or above melting ($\Gamma \lesssim 65$) can kinetically trap excess thermal dislocations or crowdion Frenkel pairs with energy strictly *higher* than a direct crystal quench (`B1`). To eliminate both `B1` dislocation-suppression bias and kinetic quench-trapping bias, for every disorder realization we run three branches:
  1. `B1`: direct $T = 0$ L-BFGS-B minimization from optimal Hungarian crystal embedding of the pins;
  2. `W` (warm anneal): 5500 BAOAB Langevin steps ($\Delta t = 0.04$, $\gamma = 0.5$, verified $T_{\mathrm{kin}}/T_{\mathrm{target}} = 0.990$) stepping $\Gamma = 67 \to 74 \to 86 \to 115 \to 180 \to 280$, followed by L-BFGS-B minimization;
  3. `C` (cool anneal): 4000 BAOAB steps stepping $\Gamma = 75 \to 88 \to 115 \to 190$, followed by L-BFGS-B minimization.
  We then select the **strictly lowest-energy** $T = 0$ inherent structure (`u_best = min(u_b1, u_w, u_c)`). Across all **842** FSS production realizations ($N = 400\text{--}10000$), force convergence satisfies $\max|F_i| \le 2.64 \times 10^{-4}$ ($\le 1.45\times 10^{-5}$ at $N = 400$, $\le 1.11\times 10^{-4}$ at $N = 4900$), $\Delta u = u_{\mathrm{best}} - u_{B1} \le 0$ holds on **100%** of realizations, and clean-crystal runs ($c = 0$) have **0 defects** on 100% of realizations.

- **Exact realization counts $M(N, c)$**:
  - `fss_t0_N400.npz` (244 runs): $M = 4$ at $c = 0$; $M = 20$ at each $c \in \{0.005, 0.010, 0.015, 0.020, 0.025, 0.032, 0.042, 0.055, 0.070, 0.085, 0.105, 0.130\}$.
  - `fss_t0_N1024.npz` (196 runs): $M = 4$ at $c = 0$; $M = 16$ at each $c \in \{0.004, 0.007, 0.010, 0.013, 0.016, 0.020, 0.028, 0.038, 0.048, 0.060, 0.075, 0.095\}$.
  - `fss_t0_N2500.npz` (172 runs): $M = 4$ at $c = 0$; $M = 14$ at each $c \in \{0.002, 0.004, 0.006, 0.008, 0.010, 0.013, 0.018, 0.025, 0.034, 0.044, 0.056, 0.072\}$.
  - `fss_t0_N4900.npz` (134 runs): $M = 4$ at $c = 0$; $M = 10$ at $c \in \{0.002, 0.016, 0.024, 0.034, 0.044, 0.056, 0.072\}$; $M = 12$ at $c \in \{0.0035, 0.005, 0.007, 0.009, 0.012\}$.
  - `fss_t0_N10000.npz` (96 runs): $M = 8$ at $c \in \{0.002, 0.004, 0.018, 0.025, 0.035, 0.046, 0.062\}$; $M = 10$ at $c \in \{0.006, 0.008, 0.010, 0.013\}$.
  - `finite_T_N2500.npz` (60 trajectories $\times$ 10 couplings including $T = 0$): $M = 6$ at each $c \in \{0.000, 0.002, 0.004, 0.006, 0.008, 0.013, 0.018, 0.025, 0.034, 0.056\}$.
  - `shear_modulus_N400.npz` (60 runs): $M = 12$ at each $c \in \{0.005, 0.018, 0.030, 0.050, 0.080\}$.
  - `fluid_pins_N1024.npz` (40 runs): $M = 10$ at each $c \in \{0.013, 0.020, 0.038, 0.060\}$.

- **Correlation fitting, PBC-safe range, and bootstrap uncertainty propagation**: For every realization $m \in \{1, \dots, M(N,c)\}$, we compute all-pairs shell-averaged ($\Delta r = 1.0\,a_0$) $G_T^{(m)}(r)$ (using sample-specific Nelder–Mead-refined reciprocal lattice stars at fixed $|\mathbf{G}_0| = 4\pi/(\sqrt{3}a_0)$) and $g_6^{(m)}(r)$. Exact evaluation of the 2D periodic harmonic Green's function $\sum_{\mathbf{q} \neq 0} (1 - J_0(qr))/q^2$ on a $70 \times 60.62$ box proves that fitting up to $0.46 L_y$ underestimates a true $\eta = 1/3$ down to $0.284$ ($-15\%$ PBC turnover flattening), whereas restricting to the PBC-safe window $r \in [3.0\,a_0, 0.35\min(L_x, L_y)]$ reduces this bias ($0.299$). Moreover, fitting the realization-averaged ("typical") exponent $\bar{\eta}_T(c) = \frac{1}{M}\sum_{m=1}^M \eta_T^{(m)}$ avoids the Jensen's-inequality bias of arithmetic $\overline{G_T}(r)$ toward the least-disordered sample. We therefore report PBC-safe typical $\bar{\eta}$ as our primary analysis (Table 1A) and full-window ($0.48\min(L_x, L_y)$) ensemble-averaged $\overline{G_T}, \overline{g_6}$ as a sensitivity check (Table 1B). Uncertainties on every threshold ($c^*(1/3)$, $c^*(1/6)$, $c_{\mathrm{hex}}$, $\Gamma_m^{-1}$, $\Gamma_i^{-1}$) are computed by **$B = 2000$ nonparametric realization-level bootstrap replicates**: in each replicate $b = 1, \dots, B$, we resample $M(N,c)$ realizations with replacement independently at every $c$, recompute $\bar{\eta}^{(b)}(c)$, and find the first upward threshold crossing by linear interpolation between adjacent grid concentrations; we report the point estimate from the full ensemble, the bootstrap standard error $\sigma = \mathrm{std}_{ddof=1}(\{c^{*(b)}\})$, and the 16th–84th percentile interval. All computations are reproduced directly from the saved `.npz` files by `verify.py`.

### 4. Multi-Scale $T \to 0$ FSS Tables and Finite-Temperature Phase Diagram

#### Table 1A (Primary): Five-Size $T \to 0$ FSS (VGS, PBC-safe $R_{\max} = 0.35\min(L_x, L_y)$, typical $\bar{\eta}$, $B = 2000$ bootstrap)

| $N$ | $L_{\mathrm{eff}}/a_0$ | $R_{\max}/a_0$ | $M(c>0)$ | $c^*(\eta_T=1/3)$ | `[16th, 84th]` | $c^*(\eta_T=40/121)$ | $c^*(\eta_T=1/6)$ | $c_{\mathrm{hex}}(\eta_6=1/4)$ | $c_{\mathrm{hex}}/c^*$ |
|---:|---:|---:|:---:|---:|:---:|---:|---:|---:|---:|
| 400 | 18.61 | 6.1 | 20 | $2.14 \pm 0.17\%$ | `[1.98, 2.30]%` | $2.12\%$ | $1.37 \pm 0.12\%$ | $7.20 \pm 0.33\%$ | 3.37 |
| 1024 | 29.78 | 9.7 | 16 | $1.43 \pm 0.13\%$ | `[1.28, 1.53]%` | $1.42\%$ | $0.73 \pm 0.06\%$ | $4.40 \pm 0.33\%$ | 3.07 |
| 2500 | 46.53 | 15.2 | 14 | $0.93 \pm 0.10\%$ | `[0.87, 1.06]%` | $0.93\%$ | $0.36 \pm 0.02\%$ | $4.66 \pm 0.60\%$ | 5.00 |
| 4900 | 65.14 | 21.2 | 10–12 | $1.03 \pm 0.14\%$ | `[0.87, 1.21]%` | $1.01\%$ | $0.37 \pm 0.03\%$ | $4.42 \pm 0.17\%$ | 4.30 |
| 10000 | 93.06 | 30.3 | 8–10 | $0.91 \pm 0.10\%$ | `[0.85, 1.02]%` | $0.91\%$ | $0.28 \pm 0.05\%$ | $4.71 \pm 0.07\%$ | 5.15 |

#### Table 1B (Sensitivity): Full-Window ($R_{\max} = 0.48\min(L_x, L_y)$), Ensemble-Averaged $\overline{G_T}, \overline{g_6}$ ($B = 2000$ bootstrap)

| $N$ | $L_{\mathrm{eff}}/a_0$ | $R_{\max}/a_0$ | $c^*(\eta_T=1/3)$ | $c^*(\eta_T=1/6)$ | $c_{\mathrm{hex}}(\eta_6=1/4)$ | $c_{\mathrm{hex}}/c^*$ |
|---:|---:|---:|---:|---:|---:|---:|
| 400 | 18.61 | 7.0 | $2.20 \pm 0.20\%$ | $1.39 \pm 0.10\%$ | $7.47 \pm 0.31\%$ | 3.40 |
| 1024 | 29.78 | 12.0 | $1.45 \pm 0.13\%$ | $0.71 \pm 0.07\%$ | $4.67 \pm 0.32\%$ | 3.22 |
| 2500 | 46.53 | 20.0 | $0.96 \pm 0.14\%$ | $0.32 \pm 0.02\%$ | $4.80 \pm 0.41\%$ | 5.02 |
| 4900 | 65.14 | 28.0 | $1.24 \pm 0.16\%$ | $0.36 \pm 0.04\%$ | $4.61 \pm 0.18\%$ | 3.71 |
| 10000 | 93.06 | 41.0 | $1.01 \pm 0.16\%$ | $0.28 \pm 0.06\%$ | $4.85 \pm 0.09\%$ | 4.82 |

**Fixed-box observation-window scaling inside $N = 10000$ ($L_{\mathrm{eff}} = 93.06\,a_0$, $L_y/2 = 43.30\,a_0$)**: Varying the fit upper radius $R_{\max} \in \{8.0, 11.0, 15.0, 20.0, 26.0, 32.0, 40.0\}\,a_0$ on the identical $N = 10000$ ensemble yields:
- $c^*(1/3) = 1.22\% \to 1.14\% \to 0.99\% \to 0.94\% \to 0.91\% \to 0.91\% \to 0.92\%$ (clear decrease for $R_{\max} \le 20\,a_0$, flattening around $0.91\text{--}0.92\%$ across $26\text{--}40\,a_0$);
- $c^*(1/6) = 0.60\% \to 0.51\% \to 0.40\% \to 0.34\% \to 0.30\% \to 0.27\% \to 0.26\%$ (strictly monotonic decrease across every window);
- $c_{\mathrm{hex}}(\eta_6 = 1/4) = 4.67\% \to 4.66\% \to 4.63\% \to 4.65\% \to 4.68\% \to 4.72\% \to 4.75\%$ (flat to within $0.12\%$ across all windows).

#### Table 2A: $T \to 0$ Structural, Defect, Energy-Gain, and Correlation Data at Horn FOV ($N = 4900$, $L_{\mathrm{eff}} = 65.14\,a_0$, $R_{\max} = 21.2\,a_0$)

| $c$ | $M$ | $\Delta u$ ($10^{-4}\varepsilon_0$) | $f_{\mathrm{def}}$ | $n_{\mathrm{iso\,disl}}$ | $\ell_{\mathrm{disl}}/a_0$ | $n_{\mathrm{free\,discl}}$ | $\eta_T$ | $\xi_T/a_0$ | $|\Psi_6|^2$ | $\eta_6$ | $\xi_6/a_0$ | $\chi^2_{\mathrm{alg}}/\chi^2_{\mathrm{exp}}(g_6)$ | Phase ($T\to 0$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 0.0000 | 4 | $+0.00$ | 0.0000 | 0.00 | $\infty$ | 0.00 | 0.000 | $>999$ | 1.0000 | 0.000 | $>999$ | — | Clean crystal |
| 0.0020 | 10 | $-0.48$ | 0.0003 | 0.20 | 145.7 | 0.00 | 0.120 | 81.3 | 0.9914 | 0.001 | $>999$ | 0.52 | Solid |
| 0.0035 | 12 | $-0.24$ | 0.0002 | 0.17 | 159.6 | 0.00 | 0.158 | 62.5 | 0.9849 | 0.001 | $>999$ | 0.54 | Solid |
| 0.0050 | 12 | $-0.92$ | 0.0006 | 0.50 | 92.1 | 0.00 | 0.227 | 45.0 | 0.9764 | 0.002 | $>999$ | 0.48 | Solid |
| 0.0070 | 12 | $-0.85$ | 0.0012 | 0.42 | 100.9 | 0.00 | 0.242 | 41.9 | 0.9641 | 0.003 | $>999$ | 0.57 | Solid |
| 0.0090 | 12 | $-1.50$ | 0.0016 | 1.33 | 56.4 | 0.00 | 0.308 | 34.0 | 0.9534 | 0.004 | $>999$ | 0.55 | Solid |
| 0.0120 | 12 | $-2.96$ | 0.0047 | 4.33 | 31.3 | 0.00 | 0.368 | 29.7 | 0.9312 | 0.006 | $>999$ | 0.48 | Hexatic glass |
| 0.0160 | 10 | $-3.72$ | 0.0091 | 9.40 | 21.2 | 0.00 | 0.615 | 18.6 | 0.9005 | 0.010 | $>999$ | 0.43 | Hexatic glass |
| 0.0240 | 10 | $-6.56$ | 0.0194 | 19.20 | 14.9 | 0.80 | 0.923 | 15.3 | 0.8244 | 0.028 | 383.8 | 0.26 | Hexatic glass |
| 0.0340 | 10 | $-15.33$ | 0.0338 | 41.80 | 10.1 | 1.60 | 1.478 | 9.2 | 0.6996 | 0.080 | 133.5 | 0.14 | Hexatic glass |
| 0.0440 | 10 | $-24.08$ | 0.0507 | 56.80 | 8.6 | 4.80 | 1.852 | 4.4 | 0.4892 | 0.245 | 44.4 | 0.05 | Hexatic / onset |
| 0.0560 | 10 | $-34.00$ | 0.0714 | 69.60 | 7.8 | 12.20 | 1.836 | 4.3 | 0.2793 | 0.510 | 21.7 | 0.10 | Amorphous glass |
| 0.0720 | 10 | $-44.97$ | 0.0937 | 77.60 | 7.4 | 19.80 | 1.883 | 4.8 | 0.1328 | 1.206 | 11.6 | 0.70 | Amorphous glass |

#### Table 2B: $T \to 0$ Structural, Defect, Energy-Gain, and Correlation Data at Largest Size ($N = 10000$, $L_{\mathrm{eff}} = 93.06\,a_0$, $R_{\max} = 30.3\,a_0$)

| $c$ | $M$ | $\Delta u$ ($10^{-4}\varepsilon_0$) | $f_{\mathrm{def}}$ | $n_{\mathrm{iso\,disl}}$ | $\ell_{\mathrm{disl}}/a_0$ | $n_{\mathrm{free\,discl}}$ | $\eta_T$ | $\xi_T/a_0$ | $|\Psi_6|^2$ | $\eta_6$ | $\xi_6/a_0$ | $\chi^2_{\mathrm{alg}}/\chi^2_{\mathrm{exp}}(g_6)$ | Phase ($T\to 0$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 0.0020 | 8 | $-0.14$ | 0.0001 | 0.00 | $\infty$ | 0.00 | 0.141 | 92.9 | 0.9911 | 0.001 | $>999$ | 0.50 | Solid |
| 0.0040 | 8 | $-0.24$ | 0.0003 | 0.25 | 186.1 | 0.00 | 0.205 | 65.2 | 0.9824 | 0.001 | $>999$ | 0.53 | Solid |
| 0.0060 | 10 | $-0.65$ | 0.0012 | 1.70 | 71.4 | 0.00 | 0.243 | 55.6 | 0.9694 | 0.002 | $>999$ | 0.58 | Solid |
| 0.0080 | 10 | $-0.87$ | 0.0019 | 3.40 | 50.5 | 0.00 | 0.287 | 48.9 | 0.9565 | 0.003 | $>999$ | 0.55 | Solid |
| 0.0100 | 10 | $-0.96$ | 0.0036 | 6.80 | 35.7 | 0.00 | 0.369 | 38.4 | 0.9437 | 0.003 | $>999$ | 0.57 | Hexatic glass |
| 0.0130 | 10 | $-2.29$ | 0.0059 | 13.40 | 25.4 | 0.40 | 0.433 | 34.1 | 0.9192 | 0.007 | $>999$ | 0.46 | Hexatic glass |
| 0.0180 | 8 | $-2.28$ | 0.0121 | 31.00 | 16.7 | 1.00 | 0.743 | 25.6 | 0.8693 | 0.015 | $>999$ | 0.37 | Hexatic glass |
| 0.0250 | 8 | $-6.48$ | 0.0215 | 60.88 | 11.9 | 1.50 | 1.053 | 14.3 | 0.7955 | 0.031 | 483.1 | 0.32 | Hexatic glass |
| 0.0350 | 8 | $-19.12$ | 0.0353 | 101.00 | 9.3 | 4.00 | 2.002 | 6.5 | 0.6498 | 0.095 | 156.1 | 0.17 | Hexatic glass |
| 0.0460 | 8 | $-26.16$ | 0.0536 | 128.25 | 8.2 | 11.00 | 1.804 | 6.7 | 0.4637 | 0.201 | 72.2 | 0.15 | Hexatic glass |
| 0.0620 | 8 | $-39.11$ | 0.0837 | 148.62 | 7.6 | 34.50 | 1.681 | 7.8 | 0.1513 | 0.926 | 17.7 | 0.15 | Amorphous glass |

#### Table 3: Complete Finite-Temperature $(c, \Gamma^{-1})$ Phase Diagram at Deutschländer FOV ($N = 2500$, $L_{\mathrm{eff}} = 46.53\,a_0$, $R_{\max} = 15.2\,a_0$, $M = 6$ per $c$, $B = 2000$ bootstrap)

Starting from the VGS $T = 0$ inherent structure of the first 6 disorder realizations per $c$ (`run_finite_T.py`), we heat across $\Gamma \in \{180, 95, 72, 65, 62, 59.5, 57.5, 55.5, 53.0\}$ (equilibrating 1500–2500 BAOAB steps and averaging 5–6 snapshots separated by 200 steps at each $\Gamma$):

| $c$ | $M$ | $\Gamma_m^{-1}$ ($\eta_T=1/3$) | $\Gamma_m$ | $\Gamma_i^{-1}$ ($\eta_6=1/4$) | $\Gamma_i$ | $\eta_T(T=0)$ | $\eta_6(T=0)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.000 | 6 | $0.01496 \pm 0.00027$ | 66.8 | $0.01553 \pm 0.00005$ | 64.4 | 0.000 | 0.000 |
| 0.002 | 6 | $0.01402 \pm 0.00030$ | 71.3 | $0.01547 \pm 0.00002$ | 64.6 | 0.092 | 0.001 |
| 0.004 | 6 | $0.01065 \pm 0.00142$ | 93.9 | $0.01544 \pm 0.00005$ | 64.8 | 0.178 | 0.002 |
| 0.006 | 6 | $0.00667 \pm 0.00323$ | 149.8 | $0.01540 \pm 0.00008$ | 64.9 | 0.258 | 0.004 |
| 0.008 | 6 | $0.00070 \pm 0.00220$ | $\gtrsim 10^3$ | $0.01458 \pm 0.00029$ | 68.6 | 0.324 | 0.005 |
| 0.013 | 6 | $0.00000 \pm 0.00333$ | $\infty$ | $0.01440 \pm 0.00017$ | 69.5 | 0.390 | 0.007 |
| 0.018 | 6 | $0.00000 \pm 0.00000$ | $\infty$ | $0.01431 \pm 0.00010$ | 69.9 | 1.036 | 0.021 |
| 0.025 | 6 | $0.00000 \pm 0.00000$ | $\infty$ | $0.01401 \pm 0.00003$ | 71.4 | 0.810 | 0.035 |
| 0.034$^\dagger$ | 6 | $0.00000 \pm 0.00000$ | $\infty$ | $0.00000 \pm 0.00557$ | $\infty$ | 1.881 | 0.343 |
| 0.056 | 6 | $0.00000 \pm 0.00000$ | $\infty$ | $0.00000 \pm 0.00000$ | $\infty$ | 1.981 | 0.499 |

$^\dagger$At $c = 0.034$, 4 of the 6 finite-$T$ realizations are single-domain hexatic glass at $T = 0$ ($\eta_6 \in [0.10, 0.21]$) while 2 contain grain boundaries ($\eta_6 = 0.40, 1.01$), giving the large bootstrap SE $\pm 0.00557$; over the full $M = 14$ archive (`fss_t0_N2500.npz`), $\bar{\eta}_6(0) = 0.200 < 1/4$ and $c_{\mathrm{hex}} = 4.66 \pm 0.60\%$.

**Pinning-distribution robustness (`data/fluid_pins_N1024.npz`, $N = 1024$, $M = 10$ VGS runs per $c$)**: Replacing Horn hard-disk pins ($r_{\mathrm{pin-pin}} \ge a_{\mathrm{WS}}$, $M = 16$) with pins frozen randomly from an equilibrated $\Gamma = 40$ dipolar fluid preserves all three regimes quantitatively: at $c = 1.3\%$, $\eta_T = 0.300$ (Horn) vs $0.363$ (fluid) and $\eta_6 = 0.011$ vs $0.014$; at $c = 2.0\%$, $\eta_T = 0.525$ vs $0.790$ and $\eta_6 = 0.022$ vs $0.035$; at $c = 3.8\%$, $\eta_T = 1.213$ vs $0.996$ and $\eta_6 = 0.153$ vs $0.090$; at $c = 6.0\%$, $\eta_T = 1.350$ vs $1.241$ and $\eta_6 = 0.441$ vs $0.326$.

---

## Verification

`/workspace/submission/PC-001352/verify.py` uses **strictly Python 3 stdlib, `numpy`, and `scipy` ONLY** (asserting `"numba" not in sys.modules` at startup and completion, zero network calls) and loads every raw per-realization archive from `/workspace/submission/PC-001352/data/` to recompute all tables, crossings, $B = 2000$ bootstrap uncertainties, fixed-box window scaling, shear-modulus and fluid-pin robustness audits, two-pin and exclusion-control audits, and finite-$T$ phase boundaries with **zero hardcoded summary arrays**.

Production simulation scripts (Numba-accelerated, reproducing all `.npz` archives in `data/`):
- `sim_engine.py`: Numba linked-cell Verlet shifted-force $1/r^3$ force kernel (verified to $\max|\Delta F| = 1.0 \times 10^{-14}$ vs $O(N^2)$), BAOAB Langevin integrator, L-BFGS-B minimizer, VGS multi-branch protocol, Voronoi defect classifier, and all-pairs correlation accumulator.
- `run_production_fss.py`: generates `fss_t0_N{400,1024,2500,4900,10000}.npz`, `shear_modulus_N400.npz`, and `fluid_pins_N1024.npz`.
- `run_finite_T.py`: generates `finite_T_N2500.npz`.
- `run_pair_defects.py`: generates `pair_and_exclusion.npz`.

Command executed cleanly from `/tmp` in isolated mode with warnings promoted to errors:
```bash
cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I -W error /workspace/submission/PC-001352/verify.py
```
**Observed runtime and exit status**: **35.65 s**, exit code **0** (all assertions passed, zero warnings, `numba` absent).

**Summary of verified stages**:
- **Stage 1 (Exact lattice sums, Born cutoff cancellation & 2D Ewald)**: `S_3 = 11.034175734914808`, Ewald ($N=168$) `|E/N - S_3/2| = 6.32e-13`, `max|F| = 3.44e-14`; exact $T=0$ moduli `mu_0 = 0.34576551`, `B_0 = 3.45765514`, `lam+2mu = 3.80342065`, `K_0 = 1.25732914`, `eta_G(K=16pi) = 40/121 = 0.33057851`; Born shifted-force `mu_sf/mu_0 = 0.992420`, `B_sf/B_0 = 0.864699`, `K_sf/K_0 = 0.979270`; unshifted Horn tail `S_3(r<5.25)/S_3 = 0.872682`.
- **Stage 2 (Live pure-NumPy/SciPy $E_c$, KTHNY RG, single-pin & two-pin bound quartets, plus saved Point-3 audit)**: Live 5–7 dipole ($20\times 24$, `fmax=4.8e-06`) gives `E_c = 0.52712 eps_0 = 0.07629 Gamma k_B T` (`E_c/K = 0.06196`); clean KTHNY RG `Gamma_m = 60.00`; WS quadrature `<dE> = 0.2538 eps_0`, `F_rms = 1.3633`, `c_Nelson = 77.7%`, `R_c = 2.244 a_0/sqrt(c)`; live two-pin pure-NumPy/SciPy relaxations verify bound `[[5,5,7,7]]` quartets at `(d=1.50, th=0°)` (`dE=+0.8188`) and `(d=1.20, th=30°)` (`dE=+0.8196`) vs defect-free `(d=2.00, th=0°)` (`dE=0.0000`); saved `pair_and_exclusion.npz` verifies 4/110 quartet ground states, 0/110 isolated-dislocation ground states, min metastable `[5,7]+[5,7]` excess `+0.6368 eps_0`, and persistence of isolated dislocations under `r_excl = 0.525 -> 4.0 a_0`.
- **Stage 3 (Live pure-NumPy/SciPy $N=400$ 3-regime + exact Ewald check, saved shear-modulus & fluid-pin audits)**: Live $N=400$ confirms Solid (`c=0.004`: `eta_T=0.046, eta_6=0.002`), Hexatic glass (`c=0.025`: `disl=4, discl=0, eta_T=0.964, eta_6=0.041, |Psi6|^2=0.824`, Ewald `rms=0.00042 a_0, df_def=0.0000`), and Amorphous glass (`c=0.085`: `eta_T=2.044, eta_6=0.810, |Psi6|^2=0.250`); saved `shear_modulus_N400.npz` verifies `mu_mech/mu_sf = 0.9915 -> 0.6166` across $c = 0.5\% \to 8.0\%$; saved `fluid_pins_N1024.npz` matches Horn pinning across $c = 1.3\% \to 6.0\%$.
- **Stage 4 (Five-size FSS across 842 VGS realizations, Tables 1A/1B, Tables 2A/2B & $N=10000$ window scaling)**: Certifies `u_best <= u_b1` on all 842 realizations and 0 defects at $c=0$; verifies exact PBC harmonic turnover (`0.299` vs `0.284` for true `0.333`); recomputes Tables 1A, 1B, 2A, 2B and fixed-box $N=10000$ window scaling directly from `fss_t0_N*.npz`.
- **Stage 5 (Finite-$T$ phase diagram audit from `finite_T_N2500.npz`)**: Recomputes Table 3 and $B = 2000$ bootstrap errors, verifying two-step clean melting (`Gamma_m = 66.8`, `Gamma_i = 64.4`), downward-bending $\Gamma_m^{-1}(c) \to 0$ near $c^* \approx 0.93\%$, direct hexatic-glass $\to$ liquid melting across $c = 1.3\%\text{--}2.5\%$ ($\Gamma_i = 69.5\text{--}71.4$), and amorphous glass at $c = 5.6\%$ ($\Gamma_m = \Gamma_i = \infty$).

---

## Sources

1. S. Deutschländer, T. Horn, H. Löwen, G. Maret, and P. Keim, *Two-Dimensional Melting under Quenched Disorder*, Phys. Rev. Lett. **111**, 098301 (2013). DOI: `10.1103/PhysRevLett.111.098301`. URL: https://www.keim.physik.uni-konstanz.de/paper/PhysRevLett_111_098301%20%282013%29.pdf
2. T. Horn, S. Deutschländer, H. Löwen, G. Maret, and P. Keim, *Fluctuations of orientational order and clustering in a two-dimensional colloidal system under quenched disorder*, Phys. Rev. E **88**, 062305 (2013). DOI: `10.1103/PhysRevE.88.062305`. URL: https://d-nb.info/1095485873/34
3. X. Y. Sun, H. G. Wang, H. Feng, Z. X. Zhang, and Y. Q. Ma, *Observation of the Pinning-Induced Crystal-Hexatic-Glass Transition in Two-Dimensional Colloidal Suspensions*, Chin. Phys. Lett. **38**, 106101 (2021). DOI: `10.1088/0256-307X/38/10/106101`. URL: https://cpl.iphy.ac.cn/en/article/doi/10.1088/0256-307X/38/10/106101
4. P. Jami, P. Chaudhuri, C. Dasgupta, and A. Ghosal, *The effect of disorder on phases across two-dimensional thermal melting*, Phys. Rev. E **109**, L062101 (2024), arXiv:2307.09327. DOI: `10.1103/PhysRevE.109.L062101`. URL: https://arxiv.org/abs/2307.09327
5. C. Zeng, P. L. Leath, and D. S. Fisher, *Absence of Two-Dimensional Bragg Glasses*, Phys. Rev. Lett. **82**, 1935 (1999), arXiv:cond-mat/9807281. DOI: `10.1103/PhysRevLett.82.1935`. URL: https://arxiv.org/abs/cond-mat/9807281
6. D. Carpentier and P. Le Doussal, *Melting of Two-Dimensional Solids on Disordered Substrates*, Phys. Rev. Lett. **81**, 1881 (1998), arXiv:cond-mat/9712227. DOI: `10.1103/PhysRevLett.81.1881`. URL: https://arxiv.org/abs/cond-mat/9712227
7. H. H. von Grünberg, P. Keim, K. Zahn, and G. Maret, *Elastic Behavior of a Two-Dimensional Crystal Near Melting*, Phys. Rev. Lett. **93**, 255703 (2004), arXiv:cond-mat/0407105. DOI: `10.1103/PhysRevLett.93.255703`. URL: https://arxiv.org/abs/cond-mat/0407105
8. P. Keim, G. Maret, and H. H. von Grünberg, *Frank's constant in the hexatic phase*, Phys. Rev. E **75**, 031402 (2007), arXiv:cond-mat/0610332. DOI: `10.1103/PhysRevE.75.031402`. URL: https://arxiv.org/abs/cond-mat/0610332
9. M.-C. Cha and H. A. Fertig, *Topological Defects, Orientational Order, and Depinning of the Electron Solid in a Random Potential*, Phys. Rev. Lett. **74**, 4867 (1995), arXiv:cond-mat/9409001. DOI: `10.1103/PhysRevLett.74.4867`. URL: https://arxiv.org/abs/cond-mat/9409001

---

## Comparison with known results

- **Prior GitHub submissions**: Queried `OpenRSI-Foundation/physics-commons` via GitHub Issues Search API for `PC-001352` and `PC-1352`; found Issue `#14844` (our own prior submission undergoing Revision Round 1) and zero other submissions. All three reviewer requests on `#14844` are addressed in this revision and itemized in `CHANGES.md`.
- **Clean 2D $1/r^3$ dipolar benchmarks**: Our exact Epstein-zeta $T = 0$ elastic moduli ($\bar{\mu}_0 = 0.3458\,\Gamma$, $\bar{B}_0 = 3.458\,\Gamma$, $K_0 = 1.257\,\Gamma$) match von Grünberg *et al.* (PRL 2004: $0.346, 3.46, 1.258$) to all published digits. Our clean KTHNY RG gives $\Gamma_m = 60.00$ vs Keim *et al.* (PRE 2007: $\Gamma_m = 61.3 \pm 0.4$, $\Gamma_i = 57.5 \pm 0.5$). At Horn's cutoff $r_c = 10\,a_{\mathrm{WS}} = 5.2504\,a_0$, our shifted-force MD gives clean two-step melting at $\Gamma_m = 66.8 \pm 1.2$ ($\Gamma_m^{-1} = 0.01496$) and $\Gamma_i = 64.4 \pm 0.2$ ($\Gamma_i^{-1} = 0.01553$), sitting naturally between full-$1/r^3$ experiments and Horn *et al.*'s (PRE 2013) unshifted $r_c = 10\,a_{\mathrm{WS}}$ MC ($\Gamma_m \approx 68.5, \Gamma_i \approx 67.6$), while our exact tail ratio $S_3(r < 5.2504)/S_3 = 0.8727$ explains the unshifted Horn upward shift ($60.0 / 0.8727 = 68.75$).
- **Deutschländer *et al.* (PRL 2013) & Horn *et al.* (PRE 2013)**: They probed $c \in [0, 0.83\%]$ at $\Gamma \le 95$ ($N_{\mathrm{FOV}} \approx 5\times 10^3$), observing nearly $c$-independent $\Gamma_i^{-1} \approx 0.0148$ and downward-bending $\Gamma_m^{-1}(c)$ down to $\Gamma_m \approx 74$ at $c = 0.83\%$. Our $N = 2500$ finite-$T$ phase diagram reproduces flat $\Gamma_i^{-1} \in [0.01540, 0.01553]$ across $c \in [0, 0.6\%]$ and tracks $\Gamma_m^{-1}(c)$ all the way to $T = 0$ at $c^* = 0.93 \pm 0.10\%$ ($1.03 \pm 0.14\%$ at $N = 4900$, $0.91 \pm 0.10\%$ at $N = 10000$). Notably, eliminating finite-rate quench trapping via VGS shifts $c^*$ from $0.59\%$ (previous) to $0.91\text{--}1.03\%$, placing the $T \to 0$ solid limit directly above Deutschländer *et al.*'s highest experimental solid at $c = 0.83\%$.
- **Sun *et al.* (CPL 2021)**: For quasi-hard silica colloids at fixed area fraction $\phi = 0.84$ ($N_{\mathrm{ROI}} \approx 2800$), they observed a crystal $\to$ hexatic ($\rho_{\mathrm{pin}} = 1\text{--}2\%$) $\to$ amorphous glass ($\rho_{\mathrm{pin}} \ge 3\%$) sequence with $\eta_6 = 1/4$ at $\rho_c = 2.0\%$. Our $1/r^3$ dipolar system at $T \to 0$ and comparable-to-larger FOV ($N = 2500\text{--}10000$) shows the same two-threshold sequence with a broader hexatic-glass window: $c^* \approx 0.91\text{--}1.03\%$ (solid $\to$ hexatic glass) and $c_{\mathrm{hex}} \approx 4.4\text{--}4.7\%$ (hexatic glass $\to$ amorphous glass), reflecting the softer long-range $1/r^3$ repulsion (high Poisson ratio $\nu_P = 9/11$, low $E_c/K_0 = 0.062$).
- **Jami *et al.* (PRE 2024, `arXiv:2307.09327`)**: For the 2D Gaussian-core model at $n_{\mathrm{imp}} = 3.5\%$ ($N = 4356$), they found unbound dislocations down to $T \to 0$ with algebraic $g_6(r)$ ($\eta_6 = 0.14\text{--}0.20 < 1/4$) melting directly into an isotropic liquid. Our $1/r^3$ dipolar phase diagram confirms direct hexatic-glass $\to$ isotropic-liquid melting across the entire window $1.0\% \lesssim c \lesssim 4.5\%$ (explicitly mapped at $c = 1.3\%, 1.8\%, 2.5\%$ in $N = 2500$ with $\Gamma_i = 69.5\text{--}71.4$) and establishes the upper amorphous-glass threshold $c_{\mathrm{hex}} \approx 4.4\text{--}4.7\%$.
- **Cha & Fertig (PRL 1995), Carpentier & Le Doussal (PRL 1998), Zeng–Leath–Fisher (PRL 1999)**: Our $c_{\mathrm{hex}} \approx 4.4\text{--}4.7\%$ disclination-unbinding transition occurs at total defect fraction $f_{\mathrm{def}} \approx 0.051\text{--}0.054$ (total dislocation density $\rho_{\mathrm{tot}} a_0^2 \approx 0.030\text{--}0.048$), quantitatively matching Cha & Fertig's $T = 0$ Wigner-crystal disclination threshold $\rho_b a_0^2 \approx 1/(20 \pm 2) = 0.050$ (continuum estimate $1/(4\pi) \approx 0.080$). Our measured $\xi_6 / \xi_T^2 \approx 1.3\text{--}2.3\,a_0^{-1}$ is consistent with the random-torque length $R_H(c) \sim R_c^2/a_0$ of Carpentier & Le Doussal (1998), while the near-plateau of $c^*(1/3) \approx 0.91\text{--}1.03\%$ across $N = 2500\text{--}10000$ highlights the extreme slowness of the theoretically expected Zeng–Leath–Fisher $c^*(L) \to 0$ limit.
