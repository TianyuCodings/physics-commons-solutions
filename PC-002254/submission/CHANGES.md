# Revision Summary for Physics Commons PC-002254 (Issue #11407)

This revision directly addresses both reviewer requests on [OpenRSI-Foundation/physics-commons#11407](https://github.com/OpenRSI-Foundation/physics-commons/issues/11407) while preserving the exact deterministic Monte Carlo simulations of the previous `verify.py` (identical RNG seeds, lattices, and sweeps) so that every diagnostic check reported by the reviewers is reproduced identically.

---

## Reviewer Request 1 — Symmetric Treatment of the Boundary Shift $\delta$ for Both $\theta = 2$ and $\theta = 3/2$, Physical Acceptability of $\delta < 0$, and Revision of Headline, Result, and Theorem 1

### What was wrong in the previous submission
- The previous `SOLUTION.md` and `verify.py` applied the boundary-layer shift $\delta$ only to $\theta = 2$ ($\propto (R - \delta)^{-1}$) while setting $\delta = 0$ in every $\theta = 3/2$ fit ($\propto R^{-3/2}$), even though the derived Gibbs–Thomson identity $\varepsilon_c - \varepsilon^*(R) \propto (R_{\mathrm{eq}} - \delta)^{-(3-\theta)}$ shifts both exponents identically.
- Likewise, the previous Theorem 1 compared only shifted $\theta = 2$ against unshifted $\theta = 3/2$, concluding that $d=3$ cavities at $R \le 6.5$ exhibit a universal $4.24\%\text{--}7.40\%$ degeneracy between the two exponents.

### Changes made in `SOLUTION.md` and `verify.py`

1. **Full symmetric model comparisons added across all datasets (`verify.py` `fit_gt_models`, `fit_gt_gls`, `jackknife_gt`, Suites 3 & 5; `SOLUTION.md` `## Result` & `## Derivation` Sec. 4):**
   Both $\theta = 2$ and $\theta = 3/2$ are now evaluated identically under **four symmetric shift treatments**—(i) unshifted ($\delta = 0$), (ii) fixed common shift ($\delta = \delta_{\mathrm{sph}}$), (iii) unconstrained free $\delta \in (-10, R_{\min} - 0.15)$, and (iv) physically constrained non-negative $\delta \ge 0$—plus coherent bulk-$\varepsilon_c$ error propagation (GLS) and free-$\varepsilon_c$ sensitivity checks:

   | Dataset | Treatment (Symmetric) | Old $\theta = 2$ | Old $\theta = 3/2$ | **New $\theta = 2$** | **New $\theta = 3/2$** |
   |---|---|---:|---:|---:|---:|
   | **NHB-3D** $T=0.31\text{--}0.38$, $R \in [2,5]$ ($\varepsilon_c$ fixed) | Unshifted ($\delta = 0$) | $41.28/24$ | $23.56/24$ | $41.28/24$ ($p=0.0155$) | $23.56/24$ ($p=0.487$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}(R=5)$** | *not reported* | *not reported* | **$44.59/24$** ($p=6.51\times 10^{-3}$) | **$368.79/24$** ($p=1.85\times 10^{-63}$) |
   | | **Free $\delta$ (unconstrained)** | $14.91/20$ ($\delta_2 \in [+0.42, +0.87]$) | *not reported* | **$14.91/20$** ($\delta_2 \in [+0.421, +0.871]$) | **$17.97/20$** (**$\delta_{3/2} \in [-0.939, -0.145]$**) |
   | | **Constrained $\delta \ge 0$** | *not reported* | *not reported* | **$14.91/20$** (interior $\delta_2 > 0$) | **$23.56/20$** (pinned $\delta_{3/2} = 0$) |
   | | $R \in [2.5, 5.0]$, fixed $\delta_{\mathrm{sph}}(5)$ | *not reported* | *not reported* | **$22.14/20$** ($p=0.333$) | **$122.64/20$** ($p=9.24\times 10^{-17}$) |
   | **NHB-3D** $T=0.35, 0.38$, $R \in [2, 6.5]$ ($\varepsilon_c$ fixed) | Unshifted ($\delta = 0$) | $37.06/18$ | $15.13/18$ | $37.06/18$ ($p=5.15\times 10^{-3}$) | $15.13/18$ ($p=0.653$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}(5.5\text{--}6.5)$** | *not reported* | *not reported* | **$21.00/18$** ($p=0.280$) | **$140.21/18$** ($p=5.82\times 10^{-21}$) |
   | | **Free $\delta$ (unconstrained)** | $15.73/16$ ($\delta_2 = +0.69, +0.93$) | *not reported* | **$15.73/16$** ($\delta_2 = +0.695, +0.933$) | **$13.15/16$** (**$\delta_{3/2} = -0.602, -0.061$**) |
   | | **Constrained $\delta \ge 0$** | *not reported* | *not reported* | **$15.73/16$** (interior) | **$15.13/16$** (pinned $\delta_{3/2} = 0$) |
   | **`t154` all 3 densities**, $R \in [2,5]$ ($\varepsilon_c$ fixed) | Unshifted ($\delta = 0$) | $37.72/18$ | $18.29/18$ | $37.72/18$ ($p=4.22\times 10^{-3}$) | $18.29/18$ ($p=0.437$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}[R \ge 3]$** | $19.32/18$ | *not reported* | **$19.32/18$** ($p=0.372$) | **$33.46/18$** ($p=1.47\times 10^{-2}$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}(R=5)$** | *not reported* | *not reported* | **$18.57/18$** ($p=0.419$) | **$39.13/18$** ($p=2.74\times 10^{-3}$) |
   | | **Free $\delta$ (unconstrained)** | $17.77/15$ | *not reported* | **$17.77/15$** ($\delta_2 = +1.07, +1.20, +0.92$) | **$14.84/15$** ($\delta_{3/2} = +0.22, +0.62, -0.02$) |
   | **`t154` excl. $\rho = 0.5357$**, $R \in [2,5]$ ($\varepsilon_c$ fixed) | Unshifted ($\delta = 0$) | *not reported* | *not reported* | **$10.04/12$** ($p=0.613$) | **$3.46/12$** ($p=0.991$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}[R \ge 3]$** | *not reported* | *not reported* | **$3.33/12$** ($p=0.993$) | **$17.48/12$** ($p=0.132$) |
   | | **Fixed $\delta = \delta_{\mathrm{sph}}(R=5)$** | *not reported* | *not reported* | **$3.43/12$** ($p=0.992$) | **$14.98/12$** ($p=0.243$) |
   | | **Free $\delta$ (unconstrained)** | *not reported* | *not reported* | **$2.63/10$** ($\delta_2 = +1.067, +0.916$) | **$3.25/10$** ($\delta_{3/2} = +0.221, -0.021$) |

   Every number matches the reviewers' rerun (`368.79/24` $\approx 369/24$, `44.59/24` $\approx 45/24$, `17.97/20` $\approx 18/20$, `14.91/20` $\approx 15/20$, $\delta_{3/2} \in [-0.939, -0.145]$). GLS coherent $\sigma_{\varepsilon_c}$ propagation and local-$R_{\mathrm{eff}}(R)$ diagnostics confirm the same qualitative conclusions (`fix15` = $271.32/24$ vs. `fix2` = $39.21/24$ in NHB-3D $[2,5]$ GLS; `reff15` = $177.16/24$ vs. `reff2` = $46.54/24$).

2. **Theorem 1 revised and generalized (`SOLUTION.md` `## Result` & `## Derivation` Sec. 2; `verify.py` Suite 1):**
   - **Old Theorem 1:** Compared only shifted $(R - \delta)^{-1}$ against unshifted $R^{-3/2}$, claiming a $4.24\%$ ($[2\delta, 5\delta]$) / $7.40\%$ ($[2\delta, 6.5\delta]$) degeneracy.
   - **New Theorem 1 (Parts B1 & B2):**
     - **Part B1 (Symmetric shift $\delta_2 = \delta_{3/2} = \delta$):** Proves that $h(R; \delta) = (R - \delta)^{-1/2}$ is strictly monotonic with exact minimax separation $\epsilon_{\mathrm{minimax}}^{\mathrm{sym}}([R_{\min}, R_{\max}]; \delta) = \frac{\sqrt{R_{\max}-\delta}-\sqrt{R_{\min}-\delta}}{\sqrt{R_{\max}-\delta}+\sqrt{R_{\min}-\delta}}$, which **increases** with $\delta > 0$: $22.51\%$ ($\delta = 0$) and $33.33\%$ ($\delta = 1.0$) on $[2, 5]$, **$31.74\%\text{--}38.19\%$** ($\delta_{\mathrm{sph}} \in [0.895, 1.244]$) on exact $R_{\mathrm{eq}} \in [1.990, 4.972]$, and **$42.26\%\text{--}43.17\%$** ($\delta_{\mathrm{sph}} \in [1.086, 1.133]$) on exact $R_{\mathrm{eq}} \in [1.990, 6.572]$—matching the reviewers' $30\text{--}45\%$ separation!
     - **Part B2 (Independent / asymmetric shifts $\delta_2 > \delta_{3/2}$):** Generalizes the $u^* = 3$ degeneracy to arbitrary shift pairs via $G(R; \delta_2, \delta_{3/2}) = (\Delta\delta)^{1/2} g(u)$ with $\Delta\delta = \delta_2 - \delta_{3/2} > 0$, $u = (R - \delta_{3/2})/\Delta\delta$, stationary point $R^* = 3\delta_2 - 2\delta_{3/2}$, and exact shift-offset relation $\delta_{3/2} = (3\delta_2 - R^*)/2$. This explains algebraically why unconstrained free-$\delta$ fits remain nearly degenerate ($4.2449\%$ on $u \in [2, 5]$) **specifically by forcing $\delta_{3/2} < 0$ whenever $\delta_2 < R^*/3$** (verified directly in every NHB-3D and `t154` fit, where $R^* = 3\delta_2 - 2\delta_{3/2} \in [2.76, 3.21]$).

3. **Explicit physical analysis of negative $\delta$ (`SOLUTION.md` `## Result` & `## Derivation` Sec. 2):**
   - Establishes that **as a geometric wall-penetration depth, $\delta < 0$ is physically unacceptable** because frozen exterior sites enforce the hard-wall wetting constraint $h(\mathbf{x}) \ge 0$ (Biroli & Cammarota, PRX 2017, `1411.4566`) and directly measured radial overlap profiles yield $V_{\mathrm{wall}} > 0$ ($\delta_{\mathrm{sph}} \approx +0.90\text{--}1.24 > 0$, $R_{\mathrm{eff}} < R_{\mathrm{eq}}$).
   - Establishes that **as a phenomenological effective shift**, $\delta_{3/2} < 0$ is only admissible if strong negative non-geometric corrections to $\Delta F_{\mathrm{intr}}(R_{\mathrm{eff}})$ (such as Tolman curvature $\Upsilon(R_{\mathrm{eff}}) = \Upsilon_\infty/(1 + 2\delta_{\mathrm{Tol}}/R_{\mathrm{eff}})$ with $\delta_{\mathrm{Tol}} > 0$) not only cancel $100\%$ of the measured positive geometric wall shift $+\delta_{\mathrm{sph}}$, but overshoot it by an additional $0.14\text{--}0.94$ lattice spacings ($\frac{4}{3}\delta_{\mathrm{Tol}} = \delta_{\mathrm{wall}} - \delta_{3/2} \approx 1.2\text{--}2.2$).
   - **Revised headline & Result:** Reframed to state directly that at $R \le 6.5$, discrimination between $\theta = 2$ and $\theta = 3/2$ hinges on how $\delta$ is constrained: fixing $\delta = \delta_{\mathrm{sph}}$ symmetrically strongly rejects shifted $\theta = 3/2$ in favor of shifted $\theta = 2$, imposing $\delta \ge 0$ pins $\theta = 3/2$ to $\delta = 0$, and only unconstrained shifts allowing negative $\delta_{3/2}$ (or asymmetric $\Delta\delta > 0$) restore the minimax degeneracy.

---

## Reviewer Request 2 — Withdrawal of Unqualified Bare-$\theta = 2$ Rejection in Both Models, Explicit `t154` $\rho = 0.5357$ Analysis, and Removal of Unincluded Companion-Run Values

### What was wrong in the previous submission
- The previous `SOLUTION.md` claimed that "bare unshifted $\theta = 2$ ($\delta = 0$) is rejected in both $d=3$ models," citing `t154` $\chi^2 = 37.72/18$ ($p = 4.22 \times 10^{-3}$) without disclosing that this depended entirely on $\rho = 0.5357$ where $\varepsilon_c - \varepsilon^*(5.0) < 0$ and all models fit poorly.
- The previous `SOLUTION.md` also quoted unincluded companion-run numbers from external `.npy` files (`p = 6.6e-19`, `p = 4.7e-13`, `chi2 = 142.96/24`, `116.12/27`, `15.66/18`, `15.76/18`, `28.77/18`, `theta_ind = 1.922`).

### Changes made in `SOLUTION.md` and `verify.py`

1. **Withdrawn claim of bare-$\theta = 2$ rejection in both models:**
   - **Old claim:** "Rules out bare unshifted $\theta = 2$ ($\delta = 0$) in both $d=3$ models" (`t154` $\chi^2 = 37.72/18$, $p = 4.22 \times 10^{-3}$).
   - **New statement:** In `t154`, bare $\theta = 2$ is **not reliably rejected**. We explicitly report per-radius $\varepsilon_c - \varepsilon^*(R)$ for all three densities, highlighting $\varepsilon_c - \varepsilon^*(5.0) = -0.056(147) < 0$ at $\rho = 0.5357$ (where every tested model gives a poor/marginal fit, $\chi^2 \in [11.59, 27.68]$), and report pooled fits **excluding $\rho = 0.5357$** where bare $\theta = 2$ yields **$\chi^2 = 10.04/12$ ($p = 0.613$; GLS $8.85/12$, $p = 0.716$)**—consistent with the data.
   - In NHB-3D, we likewise state transparently that while bare $\theta = 2$ is disfavored in pooled fixed-$\varepsilon_c$ fits on $R \in [2.0, 5.0]$ ($41.28/24$, $p = 0.0155$) and $R \in [2.0, 6.5]$ ($37.06/18$, $p = 5.15 \times 10^{-3}$), it is not rejected individually at $T = 0.35$ ($3.53/6$) or $T = 0.42$ ($3.89/6$), nor on $R \in [2.5, 5.0]$ ($21.26/20$, $p = 0.382$), nor when $\varepsilon_c$ is floated freely ($20.88/20$, $p = 0.404$).
   - Updated `verify.py` Suite 5 assertions to verify that `t154` bare $\theta = 2$ excluding $\rho = 0.5357$ is *not* rejected ($p > 0.05$) and that fixed-$\delta$ $\theta = 2$ beats fixed-$\delta$ $\theta = 3/2$ in both the 3-density and 2-density subsets.

2. **All companion-run values completely removed:**
   - Deleted every reference to external `.npy` companion files and every companion-run statistic (`p = 6.6e-19`, `p = 4.7e-13`, `142.96/24`, `116.12/27`, `15.66/18`, `15.76/18`, `28.77/18`, `theta_ind = 1.922`, and the old "Transparency note" paragraph in `## Verification`).
   - Every single numerical value in `SOLUTION.md` and `CHANGES.md` is now reproduced deterministically from scratch by `verify.py` alone (runtime `139.9 s = 2.33 min < 5 min`, exit code `0`).

---

## Additional Rigor & Transparency Improvements

- **Jackknife lower bound for $\delta$:** Widened the nonlinear least-squares lower bound on $\delta$ in `verify.py` from `-1.0` to `-10.0` so that leave-one-out jackknife subsets for $\delta_{3/2}$ at $T = 0.35, 0.42$ are never clipped at `-1.00`.
- **Equilibration and bulk-$L=7$ caveats stated explicitly:** Reported all cavity dual-start discrepancies ($\max \Delta Q_0$ up to $0.079$ at NHB-3D $T=0.31$ and $0.071$ at `t154` $\rho=0.5386$), noted incomplete canonical dual-start convergence at $R = 3.0$ in Suite 4 ($\Delta q_{\mathrm{dual}} = 0.367$), and explained the $L=7$ non-monotonicity of bulk $s_c^{\mathrm{FP}}(T)$ while clarifying that $R^*_{\mathrm{core}}(T)$ is independent of $s_c^{\mathrm{FP}}(T)$.
- **Removed overstated universality claims & tightened literature comparison:** Replaced "universal wall-penetration thickness / cross-model universality" with "comparable wall-penetration depth across both 3D lattice models," and corrected the summary of Cammarota et al. (JCP 2009, `0906.3868`) to reflect that it studied both finite-$T$ short-time patch-swap excess potential energy ($\theta = 2$) and inherent-structure excess energy ($\theta = 2.08(4)$, $\gamma = 0.62(1)$).
