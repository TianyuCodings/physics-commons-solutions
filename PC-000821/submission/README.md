# PC-000821: Forcing Conditions and Early-Warning Indicators for AMOC Collapse

**Claim:** Partial result (analytical, information-theoretic, and computational bounds within published low-order ocean box models and the 1D saddle-node normal form).

This directory contains the revised submission for Physics Commons problem **PC-000821** (Issue #11613). Full proofs, derivations, verification output, literature comparison, and sources are in [`SOLUTION.md`](./SOLUTION.md).

## Overview of Results

Within Wood et al. (2019)'s calibrated 5-box `FAMOUS_B (1×CO2)` model ($C = 4.4463040260\times 10^{16}\ \mathrm{m}^3$), a strictly monostable parameterization ($K_N = K_S = 27.0\ \mathrm{Sv}$, motivated by Zimmerman et al. 2025), an OSNAP-partitioned 6-box two-convection-site extension (Li et al. 2021: $w_W = 0.13402$, $w_E = 0.86598$; $K_{WE}\in[0, 4]\ \mathrm{Sv}$), Cessi (1994)'s nondimensional Stommel model, and the linearized 1D saddle-node normal form with AMV red noise and observational error, we establish five quantitative results:

1. **Advective Slowing Down & Monostable False Alarms (Theorem 1):**
   Weakening $q(H)$ lowers advective flushing $(q+K)/V$, driving $\lambda_1(H) < 0$ monotonically toward a strictly negative ceiling without any bifurcation ($\lambda_{\max} = -(1-\mu^2/3)$ in Cessi; $\lambda_{\max} = -0.002160\ \mathrm{yr}^{-1}$ at $K = 27.0\ \mathrm{Sv}$ in Wood, producing $65\text{--}88\%$ false alarms even for exact restoring-rate estimators under exact ensemble detrending). Root-finding establishes the exact structural ordering $K_{F_{\mathrm{ovS}}} = 15.4280 < K_{\mathrm{cusp}} = 21.4561 < K_{\mathrm{osc}} = 24.0663 < 27.0\ \mathrm{Sv}$.

2. **Exact-IC Continuous-Time Girsanov CRLB, Nested Nuisance Decomposition & $R_{\mathrm{mean}}$ Sensitivity (Theorem 2):**
   For $dX_t = -\alpha_0\sqrt{1-(t-t_0)/\Delta t_c}\,X_t\,dt + \sigma\,dW_t$ with stationary $X_{t_0}\sim\mathcal{N}(0,\sigma^2/(2\alpha_0))$ observed continuously on $[t_0, t_0+T]$ ($u = T/\Delta t_c \in (0, 1)$), retaining the exact initial-condition Fisher information $\frac{1}{2\alpha_0^2}$ and proving $v(t) < v_{\mathrm{ad}}(t) \implies 0 \prec \mathcal{I}^{\mathrm{exact}} \prec \mathcal{I}^{\mathrm{ad}}$ yields the unconditional, $\sigma$-independent strict lower bound
   $$\frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{exact}}(\hat{t}_c)}{\Delta t_c} \;>\; \frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{ad}}(\hat{t}_c)}{\Delta t_c} \;=\; \frac{2\sqrt{2}}{\sqrt{(\alpha_0 \Delta t_c)\!\left[G(u) - \dfrac{H(u)^2}{K(u) + (\alpha_0 \Delta t_c)^{-1}}\right]}}.$$
   At $T = 96\ \mathrm{yr}, \Delta t_c = 133\ \mathrm{yr}$ ($u = 96/133$), the exact-IC adiabatic lower bound spans $34.6\text{--}206.0\ \mathrm{yr}$ versus the exact non-adiabatic ODE CRLB $34.6\text{--}211.8\ \mathrm{yr}$ across $\tau_0 \in [0.25, 10]\ \mathrm{yr}$ ($0.09\text{--}2.74\%$ gap). In the discrete mean+covariance FIM ($\tau_0 = 0.5\ \mathrm{yr}$, illustrative $R_{\mathrm{mean}} = 3.0$, clean), freeing only $(m, \Delta\mu)$ raises $\mathrm{SD}(\hat{t}_c)$ from the conditional pinned value $18.2\ \mathrm{yr}$ (varying over $34.3\text{--}10.3\ \mathrm{yr}$ across $R_{\mathrm{mean}} \in [0, 6]$) to $34.1\ \mathrm{yr}$ ($1.87\times$); additionally freeing $\alpha_0$ reaches $49.4\ \mathrm{yr}$ ($2.71\times$; $69.4\text{--}155.7\ \mathrm{yr}$ under AMV+HadISST noise), nearly invariant across $R_{\mathrm{mean}} \in [0, 6]$. Improving historical coverage ($dv_\varepsilon/dt < 0$) satisfies $\partial\rho_{\mathrm{eff}}/\partial v_\varepsilon < 0$ with opposite-sign variance decline.

3. **Differential-Convection Symmetry Breaking & Rank-1 Blindness in the 6-Box OSNAP Model (Theorem 3):**
   On the symmetric manifold $S_W = S_E$, the 5D Jacobian decouples an exact 1D differential mode $\lambda_{\mathrm{diff}}(H; K_{WE})$ (verified to $3.47\times 10^{-18}\ \mathrm{yr}^{-1}$). For lateral exchange $K_{WE} < K_{WE}^{\mathrm{crit}} = 0.8059\ \mathrm{Sv}$, even uniform basin hosing triggers partial symmetry breaking ($H_{\mathrm{diff}}(0) = 0.175102\ \mathrm{Sv}$) prior to $H_{\mathrm{Hopf}} = 0.21899\ \mathrm{Sv}$. On $v_{\mathrm{diff}}$, total RAPID overturning and $F_{\mathrm{ovS}}$ vanish identically while $|\delta T_W/\delta T_E| = w_E/w_W = 6.4615$.

4. **Oblique MVDR Deflation Filter & 4-Hypothesis Neyman–Pearson Horizons (Theorem 4):**
   On a matched $\operatorname{Re}\lambda_1 = -0.00250\ \mathrm{yr}^{-1}$ benchmark ($K_{WE} = 1.5\ \mathrm{Sv}$), the closed-form oblique MVDR filter on $[q_W, q_E, F_{\mathrm{ovS}}]$ achieves exact null-space leakage ($1.49\times 10^{-18}$), suppressing partial-SPG variance to $1.46\times$ (vs. $10.80\times$ in $q_W$) while amplifying all three full-collapse pathways by $7.38\text{--}8.21\times$. Under AMV + array noise, the joint $[q_W, q_E, F_{\mathrm{ovS}}]$ Neyman–Pearson detector achieves $\mathrm{AUC} \ge 0.90$ within $T_{\min} \approx 15\ \mathrm{yr}$ (vs. partial SPG), $30\ \mathrm{yr}$ (vs. stationary AMV), and $65\text{--}70\ \mathrm{yr}$ (vs. monostable weakening).

5. **Rate-Induced $F_{\mathrm{ovS}}^{\min}$ Reversal, Thermal Disappearance & Known-Threshold Budget Monitoring (Theorem 5):**
   In `FAMOUS_B`, threshold-free $F_{\mathrm{ovS}}^{\min}$ reverses to post-commitment above $r_{F_{\mathrm{ovS}}}^* = 0.4460\ \mathrm{mSv\ yr}^{-1}$ (and under pure R-tipping) and vanishes under pure thermal warming ($\chi < \chi^* = 0.00528\ \mathrm{Sv}\ ^\circ\mathrm{C}^{-1}$) or combined Clausius–Clapeyron warming faster than $r_T^{\mathrm{no-min}} = 0.0178^\circ\mathrm{C/decade}$. Summing the $N+T$ salt budgets reconstructs applied forcing $(H(t), \Delta T_{\mathrm{PA}}(t))$ with zero dynamic lag, while monitoring $\mathcal{B}_{\mathrm{step}}(t)$ at $80\%$ is strictly **known-threshold forcing monitoring** against pre-calibrated model thresholds $(H_{\mathrm{step}}, \Delta T_{\mathrm{step}})$, not unknown-threshold early warning (overestimating thresholds by $+30\%$ makes the causal 10-yr monitor late on 8 of 10 pathways).

## Files & Reproduction

- [`SOLUTION.md`](./SOLUTION.md): Complete derivations, theorems, verification output, sources, and literature comparison.
- [`verify.py`](./verify.py): Standalone Python 3 verification script (standard library, `numpy`, and `scipy` only; zero network calls).
- [`CHANGES.md`](./CHANGES.md): Complete point-by-point response to Issue #11613 Revision Round 2 (plus Round 1 archive) and ready-to-apply GitHub issue replacement blocks.

Run verification:
```bash
python3 -W error verify.py
```
Exits with status `0` and zero warnings in ~49 s (`48.75 s` on reference run).
