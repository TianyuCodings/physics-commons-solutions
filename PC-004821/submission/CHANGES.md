# Revision Changes for PC-004821 (Issue #14969)

This document summarizes how each of the three reviewers' requests on issue `#14969` has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct Theorem B double-counting & state sign assumptions (`Derivation` Sec. 3, `Result` item 1, `Verification`)

**Reviewer request:**
> "Please correct Theorem B in Derivation section 3: `P_top(L_e)` already contains `-B_y(L_e,L_y)^2/2`, so the extra `+B_y(L_e,L_y)^2/2` is counted twice; also state the assumptions under which the right-hand side is negative, since `rho v_y d_x v_x` is positive for converging inflow."

### Exact changes made
1. **Removed the double-counted $+\frac{1}{2}B_y(L_e, L_y)^2$ term** in both `Result` item 1 and `Derivation` Sec. 3:
   - *Old (buggy) formula:*
     $$p(0, 0) - p(L_e, 0) = [P_{\rm top}(0) - P_{\rm top}(L_e)] + \int_0^{L_y}(\rho v_y \partial_x v_x - B_x \partial_x B_y)_{x=0}dy - \frac{1}{2}\!\left(B_y(L_e, 0)^2 - B_y(L_e, L_y)^2\right).$$
   - *New (corrected) general inviscid ($\nu = 0$) steady identity:*
     $$p(0, 0) - p(L_e, 0) = [P_{\rm top}(0) - P_{\rm top}(L_e)] + \int_0^{L_y}(\rho v_y \partial_x v_x - B_x \partial_x B_y)_{x=0}dy - \left.\frac{d}{dx}\int_0^{L_y}(\rho v_x v_y - B_x B_y)\,dy\right|_{x=L_e} - \frac{1}{2}B_y(L_e, 0)^2,$$
     where $P_{\rm top}(x) \equiv [\rho v_y^2 + p + \frac{1}{2}(B_x^2 - B_y^2)]_{y=L_y}$ already contains $-\frac{1}{2}B_y(L_e, L_y)^2$, and the outflow shear-derivative term vanishes for exact zero-gradient outflow $\partial_x(\rho, v_x, v_y, B_x, B_y)|_{x=L_e} = 0$.
   - We also display the equivalent split form using $\tilde{P}_{\rm top}(x) \equiv [\rho v_y^2 + p + \frac{1}{2}B_x^2]_{y=L_y}$ (for which $P_{\rm top}(0) - P_{\rm top}(L_e) = \tilde{P}_{\rm top}(0) - \tilde{P}_{\rm top}(L_e) + \frac{1}{2}B_y(L_e, L_y)^2$), making the role of $B_y(L_e, L_y)^2/2$ transparent without double-counting.
2. **Corrected the sign analysis of $\rho v_y \partial_x v_x$ and stated explicit sufficient hypotheses for RHS $< 0$:**
   - Explicitly noted that since $v_y(0, y) < 0$ in the inflow, $\rho v_y \partial_x v_x|_{x=0} > 0$ pointwise wherever the inflow is converging ($\partial_x v_x < 0$) and $< 0$ inside the diverging inner stagnation/diffusion layer ($\partial_x v_x > 0$).
   - Derived the exact steady-continuity rewrite along $x = 0$ ($\rho \partial_x v_x = -\partial_y(\rho v_y)$):
     $$\int_0^{L_y}(\rho v_y \partial_x v_x)_{x=0}dy = -\frac{1}{2}\rho(0, L_y)v_y(0, L_y)^2 - \frac{1}{2}\int_0^{L_y} v_y(0, y)^2 \partial_y\rho(0, y)\,dy,$$
     showing that in the incompressible limit ($\partial_y\rho = 0$) the *integrated* inertial term is strictly $-\frac{1}{2}\rho_0 v_y(0, L_y)^2 \le 0$ even when outer inflow is converging, whereas in compressible flow $\partial_y\rho < 0$ across a denser sheet gives a positive $O(M_i^2 (\Delta\rho/\rho) B_i^2)$ contribution.
   - Stated explicit sufficient hypotheses for $p(0, 0) < p(L_e, 0)$ under zero-gradient inviscid outflow: (1) $P_{\rm top}(0) \le P_{\rm top}(L_e)$ (or $\tilde{P}_{\rm top}(0) \le \tilde{P}_{\rm top}(L_e)$ with $|B_y(L_e, 0)| \ge |B_y(L_e, L_y)|$), and (2) $\int_0^{L_y}(B_x\partial_x B_y - \rho v_y \partial_x v_x)_{x=0}dy > 0$ (which holds automatically in incompressible flow whenever $\int_0^{L_y}(B_x\partial_x B_y)_{x=0}dy > 0$, or in slow compressible flow $M_i^2 \ll 1$ when tension dominates inertia, or for globally diverging inflow with positive tension integral). Also added the physical caveat that $p(0,0) < p(L_e, 0)$ does not prohibit slow-shock tension-driven exhaust (as in Petschek 3A).
3. **Added direct numerical verification of Theorem B in `verify.py` (`MHD2DFV.theorem_B_balance()`):**
   - **Converging-inflow Petschek (`3A`, 23/32 cells with $\partial_x v_x < 0$):** $\text{LHS} = -0.30294$ vs corrected $\text{RHS} = -0.30256$ (diff $3.87\times 10^{-4}$); explicitly confirms $I_{\rm inert}(\text{conv}) = +3.72\times 10^{-3} > 0$, $I_{\rm inert}(\text{div}) = -7.67\times 10^{-3} < 0$, $I_{\rm inert}(\text{tot}) = -3.95\times 10^{-3} < 0$, $I_{\rm mag} = -0.29855$, whereas the erroneous $+\frac{1}{2}B_y(L_e, L_y)^2 = +4.54\times 10^{-3}$ is $12\times$ larger than the exact residual.
   - **Regime A $64^2$ isothermal $\beta = 2$ (`4A-2`):** $\text{LHS} = +0.014961$ vs corrected $\text{RHS}_{\rm disc} = +0.014960$ (diff $1.08\times 10^{-6}$) and $\text{RHS}_{\rm prim} = +0.014953$ (diff $7.87\times 10^{-6}$), vs old double-counted $\text{RHS}_{\rm old} = +0.017834$ (erroneous $+0.00288$, a $19\%$ error).
   - **Regime A $64^2$ adiabatic $\gamma = 5/3, \beta = 1$ (`4C-1`):** $\text{LHS} = +0.014412$ vs corrected $\text{RHS}_{\rm disc} = +0.014408$ (diff $3.38\times 10^{-6}$) and $\text{RHS}_{\rm prim} = +0.014403$ (diff $8.38\times 10^{-6}$), vs old double-counted $\text{RHS}_{\rm old} = +0.017197$ (erroneous $+0.00279$, a $19\%$ error).

---

## Request 2: Restrict or retract Theorem A (`Result` item 3, `Which open part`, `Derivation` Sec. 3, `Comparison`, `verify.py` Part 1d)

**Reviewer request:**
> "Please restrict or retract Theorem A's conclusion that diverging inflow or pile-up requires reverse current: it assumes `d_x B_y(0,y)>0` for all `y`, and for example `B_x = 1 - 0.1 cos x cosh y - 0.02 cos 8x exp(-8y)`, `B_y = -0.1 sin x sinh y + 0.02 sin 8x exp(-8y)` is current-free and has positive normal field on the sheet `y=0` near `x=0`, yet (at leading order in `M_e`) has diverging, piling-up inflow farther out."

### Exact changes made
1. **Retracted the false general claim** that diverging inflow or flux pile-up universally requires reverse current $J_z > 0$ everywhere across `Result`, `Which open part`, `Derivation` Sec. 3, and `Comparison with known results`.
2. **Verified and presented the reviewer's current-free counterexample explicitly** in both `SOLUTION.md` and `verify.py` (Part 1d):
   - $\max|\nabla\cdot\mathbf{B}| = 0.0$, $\max|J_z| = 0.0$ identically; $B_y(x, 0) = 0.02\sin(8x) > 0$ on $(0, \pi/8)$ with $\partial_x B_y(0, 0) = +0.16 > 0$.
   - Along $x = 0$, $\partial_x B_y(0, y) = \partial_y B_x(0, y)$ crosses zero at $y_* = 0.237354$, giving inward flux pile-up ($B_x(0, 1) = 0.845685 < B_x(0, 0) = 0.880000 < B_x(0, y_*) = 0.894175$) and diverging leading-order $O(M_e)$ ideal flow ($(\partial_x v_x/E_0)_{x=0} = -0.206612$ at $y=0$, $+0.062526$ at $y=0.5$, $+0.164247$ at $y=1.0$).
3. **Added Counterexample 2** in `SOLUTION.md` and `verify.py` (Part 1d) showing that even with strictly uniform top field $B_x(x, 1) \equiv 1$ and $\partial_x B_y(1, y) \equiv 0$, a current-free field with sign-changing $B_y(x, 0)$ still flips $\partial_x B_y(0, y)$ negative at $y_* = 0.122962$ ($\partial_x B_y(0, 0) = +0.078540 > 0 \to \partial_x B_y(0, 1) = -0.058369 < 0$, $B_x(0, y_*) = 1.045995 > 1$).
4. **Proved and numerically verified the strictly restricted global sufficient condition (Hopf-lemma corollary):**
   - Kept the exact pointwise axis identity $\partial_x v_x(0, y) = \frac{E_0}{B_x^2}(J_z(0, y) - \partial_x B_y(0, y))$.
   - Proved via the strong maximum principle and Hopf boundary-point lemma for the harmonic function $B_y$ ($\nabla^2 B_y = \partial_x J_z = 0$) that potential inflow ($J_z \equiv 0$) guarantees $\partial_x B_y(0, y) > 0$ (hence converging, field-weakening inflow) for **all** $y \in (y_0, L_y]$ when **all three** global boundary conditions hold simultaneously: (1) uniform top tangential field $B_x(x, L_y) = B_e$, (2) globally non-negative normal field $B_y(x, y_0) \ge 0$ ($\not\equiv 0$) across $[0, L_e]$, and (3) $B_y(L_e, y) \ge 0$ or $\partial_x B_y(L_e, y) = 0$ on $x = L_e$. Verified numerically in `verify.py` Part 1d via 2D Laplace solves across three non-negative sheet profiles (all giving strictly positive $\min_{y>0}\partial_x B_y(0, y) \in [9.8\times 10^{-3}, 6.3\times 10^{-1}]$).

---

## Request 3: Restate steady $L < L_e$ non-existence honestly, report quantitative decay depth, and run all $64^2$–$97^2$ rows in `verify.py`

**Reviewer request:**
> "Please either give a proof that no steady `L<L_e` layer exists or restate it (Result item 1 and 'What this submission resolves') as a numerical observation for the tested boundary conditions, saying how far the runs actually decayed, and include the code for the `64^2-97^2` rows of Tables 2 and 3, which `verify.py` does not run."

### Exact changes made
1. **Honest restatement (no non-existence proof claimed):**
   - Rewrote `Result` item 1, `Which open part` ("What this submission resolves" and "What remains open"), and `Comparison with known results` to state explicitly that the failure to sustain a steady $L < L_e$ layer is a **numerical observation for the tested uniform-field open boundary conditions and initial states**, not a full 2D nonlinear PDE non-existence proof.
   - Reframed the 1D nozzle curvature condition ($B_a''(0) < 0$) and corrected Theorem B as supporting reduced/integral diagnostics, and reframed Part 2's sparse-Jacobian Newton solver as exact verification of the 1D diffusive-slab steady branch and its local attraction from tested 2D X-point guesses (not a global uniqueness proof).
2. **Quantitative decay diagnostics for EVERY decaying run (`Result` item 1 & Table 2):**
   - Replaced vague decay entries ("decays", `-> 0.296`) with full peak-to-final metrics: time interval $t_{\rm pk} \to t_{\rm end}$, $C_E(t_{\rm pk}) \to C_E(t_{\rm end})$ (percent of peak, comparison to 1D pure-diffusion scaling $C_{E,\text{1D}}(t) = (\pi t)^{-1/2}$, and exact multiple of the 1D diffusive-slab floor $C_{E,\text{slab}} = \Gamma^{-1} R^{-1/2}$), $v_o(t_{\rm pk}) \to v_o(t_{\rm end})$, $\Phi_{B_y}(t_{\rm pk}) \to \Phi_{B_y}(t_{\rm end})$, $\delta_J(t_{\rm pk}) \to \delta_J(t_{\rm end})$, $\max(L_J/L_e, L_{\rm diff}/L_e)$, and $B_e(t_{\rm end})$.
   - Clarified the two-timescale physics: Alfvénic exhaust stalls ($v_o \to 0$) and positive reconnected flux exits ($\Phi_{B_y} \le 0$) within $20\text{–}40\,\tau_A$, after which $C_E(t)$ decays along the 1D resistive diffusion curve $C_{E,\text{1D}}(t) \sim (\pi t)^{-1/2}$ toward the exact 1D slab floor $C_{E,\text{slab}} = 0.03162$ on the resistive box timescale $\tau_\eta = R\Gamma^2 = 1000\,\tau_A$.
   - Also corrected the characterization of `4D-1` (switching `zero_grad -> open_ptot` while retaining driven `ve_prof = 0.06`): longer integration ($t = 22 \to 62$, verified up to $t = 92$) revealed that rather than decaying permanently to zero, it drops sharply to a trough $C_E = 0.175, v_o = 0.113$ and enters a shortened ($L_J/L_e \approx 0.51\text{–}0.59$), unsteady, strongly suppressed ($C_E \approx 0.17\text{–}0.32$) regime — still a dramatic $O(1)$ qualitative outflow-BC shift (whereas undriven `open_riemann/open_ptot` `3C-ii` decays to $C_E = 0.059, v_o = 0.001$).
3. **Executable code for ALL $32^2$–$97^2$ rows of Tables 2 and 3 directly inside `verify.py`:**
   - Optimized `MHD2DFV` (packed zero-copy ghost buffers, branchless HLL weights) and `MHD2DFDImpedance` (combined $d_1/d_2$ stencils, SSP-RK3 `cfl=0.55` verified to $\sim 2\times 10^{-6}$ against `cfl=0.48`, plus full Table 3 diagnostics `L_diff`, `L_u`, `Bi(3*delta_J)/Be`, and 5-point final-window averaging `[t_end - 10, t_end]`) and scheduled all 23 Table 2 & Table 3 simulations concurrently across a bounded `ProcessPoolExecutor` ($\le 8$ workers, 1 BLAS/OMP thread per worker).
   - **Old vs New reproduced numbers (every row now executed directly by `verify.py`, exit code `0` in `267.15 s` wall time):**

| Quantity / Table Row | Previous submission (`SOLUTION.md`) | Previous `verify.py` grid | Revised `verify.py` & `SOLUTION.md` |
| :--- | :---: | :---: | :---: |
| Table 2 `3C-i` free `open/zero_grad` | `28^2`, `C_E -> 0.296`, `vo -> 0.039` | `28^2` | `48^2` ($\nu=0$, $t=5\to 40$): `C_E=0.860->0.083` (`9.6%`, `2.6x` slab), `vo=0.606->-0.001`, `Phi=+0.027->-0.124` |
| Table 2 `3C-hi` free `open/zero_grad` | `96^2`, `C_E: 0.557 -> 0.100` (not in `verify.py`) | *not run* | `96^2` ($\mathrm{Pm}=0.1$, $t=5\to 26$): `C_E=0.869->0.193` (`22.2%`, `6.1x` slab), `vo=0.612->-0.000`, `Phi=+0.026->-0.024` |
| Table 2 `4A-2` Regime A high-res | `64^2`: `C_E=0.6532, C_v=0.6671, vo=0.358, 10.4c` | `36^2` only | `64^2`: `C_E=0.6526, C_v=0.6676, vo=0.358, del=0.0425 (10.4c)` |
| Table 2 `4B-1` Regime A $R=2000$ | `64x80`: `C_E=0.6596, C_v=0.6674, del=0.0299 (11.3c)` | `28x36` only | `64x80`: `C_E=0.6587, C_v=0.6690, del=0.0299 (10.5c)`, ratio `0.7020` |
| Table 2 `4C-1` Regime A adiabatic | `64^2`: `C_E=0.5588, C_v=0.5772, vo=0.389, 12.3c` | `28^2` only | `64^2`: `C_E=0.5577, C_v=0.5780, vo=0.389, del=0.0504 (12.3c)` |
| Table 2 `4D-1` `zg -> open_ptot` | `48^2`: `0.461 -> 0.057, vo -> 0.004` ("collapses") | `28^2` only | `48^2` ($t=22\to 62$): `C_E=0.658->0.175->0.275`, `vo=0.345->0.113->0.161`, `L_J=1.000->0.509` (unsteady shortened low-rate oscillation) |
| Table 3 `5A` Baseline ($65^2$) | `C_E=0.580, L_J=0.674, L_df=0.671, vo=0.347` | `37^2` only | `65^2` ($t\in[50,65]$): `C_E=0.6024+/-0.0115, L_J=0.672, L_df=0.673, L_u=0.719, vo=0.343, Bi(3d)/Be=0.896` |
| Table 3 `5B` High-res ($97^2$) | `C_E=0.589, L_J=0.695, L_df=0.688, vo=0.356` | *not run* | `97^2` ($t\in[48,58]$): `C_E=0.6166+/-0.0175, L_J=0.690, L_df=0.692, L_u=0.729, vo=0.351, Bi(3d)/Be=0.905, 11.0c` |
| Table 3 `5C` $\mathrm{Pm}=0.03$ ($65^2$) | `C_E=0.586, L_J=0.645, L_df=0.644, vo=0.366` | *not run* | `65^2`: `C_E=0.5794+/-0.0071, L_J=0.639, L_df=0.639, L_u=0.716, vo=0.370, Bi(3d)/Be=0.879` |
| Table 3 `5D` $R=2000$ ($65^2$) | `C_E=0.563, L_J=0.701, L_df=0.704, vo=0.33` | *not run* | `65^2`: `C_E=0.5472+/-0.0271, L_J=0.703, L_df=0.703, L_u=0.728, vo=0.322, Bi(3d)/Be=0.908` |
| Table 3 `5E` No-backflow ($49^2$) | `C_E=0.580, L_J=0.833, L_df=0.835, vo=0.311` | `37^2` only | `49^2`: `C_E=0.5893+/-0.0055, L_J=0.832, L_df=0.833, L_u=0.833, vo=0.311, Bi(3d)/Be=0.972` |
| Table 3 `5F` Flat box $\Gamma=0.5$ ($65^2$) | `C_E=0.687, L_J=0.742, L_df=0.751, vo=0.391` | `37^2` only | `65^2`: `C_E=0.6679+/-0.0136, L_J=0.733, L_df=0.732, L_u=0.781, vo=0.401, Bi(3d)/Be=0.944` |
| Table 3 `5G` Tall box $\Gamma=2.0$ ($65^2$) | `C_E=0.549, L_J=0.650, L_df=0.652, vo=0.316` | `37^2` only | `65^2`: `C_E=0.5645+/-0.0066, L_J=0.639, L_df=0.638, L_u=0.688, vo=0.321, Bi(3d)/Be=0.875` |

---

## Additional Minor Fixes (Literature Audit)
- Corrected three paper titles/details in `## Sources` and `## Comparison with known results` after directly opening all 7 primary sources locally:
  - Nitta (2007, `arXiv:astro-ph/0703008`): exact title *Continuous transition from fast magnetic reconnection to slow reconnection and change of the reconnection system structure*.
  - García Morillo & Alexakis (2025, `arXiv:2406.08951`): exact title *Magnetic reconnection, plasmoids and numerical resolution*.
  - Vicentin, Kowal, de Gouveia Dal Pino & Lazarian (2025/2026, `arXiv:2510.01060`): exact title *Do plasmoids induce fast magnetic reconnection in well-resolved current sheets in 2D MHD simulations?* and exact thresholds ($S_c \approx 10^4$, linear tearing-mediated $S^{-1/3}$ for $2\times 10^4 \le S \le 2\times 10^5$, nonlinear plasmoid saturation $\sim 0.01$ only for $S > 2\times 10^5$).
- Updated `## Comparison with known results` to note issue `#14969` as the prior version of this submission being revised here (with no independent prior submission by other authors).
