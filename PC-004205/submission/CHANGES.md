# PC-004205 Revision 1 — Summary of Changes Addressing Issue `#11774` Reviewer Requests

This revision addresses all three reviewer points raised on Physics Commons issue `#11774` (2026-12-29) across `/workspace/submission/PC-004205/SOLUTION.md` and `/workspace/submission/PC-004205/verify.py`.

---

## Reviewer Request 1: Withdraw or Re-Derive Ultrarelativistic Proton–Electron Slope Equality (`E_x, E_y != 0` Breaks Lorentz Symmetry)

**Reviewer critique:** The 3D relativistic Lorentz force is not invariant under $(q, z, p_z) \to (-q, -z, -p_z)$ at fixed nonzero $E_x$ or $E_y$, because $q E_x$ and $q E_y$ change sign; the previous `verify.py` set $E_x = E_y = 0$, whereas adding a constant $E_x = 0.05$ gives an order-one mismatch.

**Changes made:**
- **Withdrew the universal claim $p_{p,\rm UR}(\sigma_i) = p_{e,\rm UR}(\sigma_i)$** everywhere in `SOLUTION.md` (`## Result`, `## Claim`, `## Derivation` Section 2 & Section 4.1). Removed the false claim in Section 4.1 that the Master F1 scaling $p_{\rm UR} = \delta_0 + \lambda_{\rm bal}(\sigma_i)$ is "required by Theorem 2's charge-conjugation symmetry."
- **Corrected Theorem 2 (`## Derivation`, Section 2):** Derived component-by-component that $(q, z, p_z) \mapsto (-q, -z, -p_z)$ is an exact symmetry of the Lorentz equations **if and only if $E_x = E_y = B_z = 0$**, while nonzero $E_x$, $E_y$, and Hall $B_z$ flip sign relative to $(B_x, B_y, E_z)$. Stated explicitly that because real 2D antiparallel electron–proton reconnection produces nonzero in-plane Hall, ambipolar/charge-separation, and motional electric fields, single-particle Lorentz symmetry does not establish $p_{p,\rm UR} = p_{e,\rm UR}$.
- **Added explicit symmetry-breaking counterexamples in `verify.py` (Section 2.2):** Retained the idealized $E_x = E_y = 0$ case alongside two nonzero in-plane electric-field cases at $E_0 = 20\,m_p c^2$:

| Case in `verify.py` Section 2.2 | Old submission | Revised submission (verified) |
|---|---|---|
| $E_x = 0.00, E_y = 0.00$ | Presented as general 2D reconnection symmetry (`0.000e+00`, `rel_E = 5.868e-07`) | Explicitly restricted to idealized $E_x = E_y = B_z = 0$ special case (`max\|diff\| = 0.000e+00`, `\|E_p - E_e\|/E_p = 5.868e-07`) |
| $E_x = 0.05, E_y = 0.00$ | *Not tested* | `same-mass max\|diff\| = 2.071e+00`; $E_+ = 21.28809$ ($\Delta E = +1.28809$) vs. $E_- = 20.37499$ ($\Delta E = +0.37499$), **`70.9%` energy-gain mismatch**; $E_e = 20.38243$ (`\|E_p - E_e\|/E_p = 4.254e-02`, **`70.3%` energy-gain mismatch**) |
| $E_x = 0.00, E_y = 0.05$ | *Not tested* | `same-mass max\|diff\| = 1.729e+00`; $E_+ = 20.25180$ ($\Delta E = +0.25180$) vs. $E_- = 21.40354$ ($\Delta E = +1.40354$), **`82.1%` energy-gain mismatch**; $E_e = 21.40815$ (`\|E_p - E_e\|/E_p = 5.710e-02`, **`82.1%` energy-gain mismatch**) |

---

## Reviewer Request 2: Limit Steepening Claims to Actual Assumptions, Report F1+F2 Hardening, and Flag `p_UR < 2` Solutions as Energetically Inadmissible

**Reviewer critique:**
1. Proposition 1.1 gives only $\delta_u > 2$ (so $\Delta p > 1/2$ for constant $\delta_u$, not monotonicity or $\Delta p \ge 1$, which require $\delta_u \ge 3$).
2. Proposition 1.2 gives $p_{\rm NR} > 2$ only for an extended nonrelativistic tail with $x_{\rm top} \gg x_{\rm inj}$.
3. The coupled F1+F2 table ($c_{\rm F1} = c_{\rm F2}$) hardens rather than steepens at $\sigma_i = 0.1$ to $3$.
4. Solutions with $p_{\rm UR} < 2$ (`1.81` at $\sigma_i = 0.3$ in the Class I-b jump model; `1.57` and `1.26` at $\sigma_i = 1, 3$ in F1+F2) contradict Theorem 1 as large-$L$ persistent spectra and must be excluded or marked as energetically inadmissible.

**Changes made:**
- **Fixed Proposition 1.1 & Theorem 2 monotonicity/steepening (`## Result`, `## Claim`, `## Derivation` Secs. 1–2, `verify.py` Sec. 2.1):**
  - Removed the false claim that Theorem 1 automatically implies $\delta_u \ge 3$, $\Delta p \ge 1$, and monotonicity.
  - Stated explicitly that Proposition 1.1 yields only $p_{\rm UR} > 2$, hence for constant $\delta_u$ only $\delta_u > 2 \implies p_{\rm NR} > 3/2$ and $\Delta p > 1/2$; strict monotonicity ($dp/dx > 0\;\forall x > 0$) and $\Delta p \ge 1$ hold **iff $\delta_u \ge 3$ ($p_{\rm NR} \ge 2$)**.
  - Extended `verify.py` Section 2.1 to test $2 < \delta_u < 3$ ($\delta_u = 2.10, 2.50, 2.80$), verifying the exact non-monotonic low-$x$ dip at $x_{\min}(\delta_u) = [\sqrt{1+\delta_u} - (\delta_u-1)]/\delta_u$ (e.g., $\delta_u = 2.10$: $\Delta p = +0.55$, dip `-0.0286` at $x_{\min} = 0.315$; $\delta_u = 2.50$: $\Delta p = +0.75$, dip `-0.0083` at $x_{\min} = 0.148$; $\delta_u = 2.80$: $\Delta p = +0.90$, dip `-0.0013` at $x_{\min} = 0.053$).
- **Scoped Proposition 1.2 to extended nonrelativistic tails $x_{\rm top} \gg x_{\rm inj}$ (`## Result`, `## Derivation` Sec. 1, `verify.py` Sec. 1.2):**
  - Derived the exact finite-span bound $p_{\rm NR,\min}(R_{\rm NR})$ for $R_{\rm NR} = x_{\rm top}/x_{\rm inj}$ and critical span $R_{\rm crit}$ solving $\ln R_{\rm crit}/(1 - R_{\rm crit}^{-1}) = \eta_p/(\phi_{\rm nt}\kappa_{\rm inj})$.
  - Verified explicitly in `verify.py` Section 1.2 that for $\eta_p = 0.40, \phi_{\rm nt} = 0.20, \kappa_{\rm inj} = 0.50$ ($R_{\rm crit} = 50.44$): finite spans $R_{\rm NR} = 10, 20, 50$ give $p_{\rm NR,\min}(R_{\rm NR}) = 0.943, 1.655, 1.998 \le 2$ (admitting $p_{\rm NR} \le 2$), and **only extended tails $R_{\rm NR} > R_{\rm crit}$** force $p_{\rm NR} > 2$ ($2.117$ at $R_{\rm NR} = 100$, $2.266$ at $1000$, $2.333$ as $R_{\rm NR} \to \infty$).
- **Explicitly reported hardening in F1+F2 ($c_{\rm F1} = c_{\rm F2} = 0.25, \eta_{\rm adv} = 1.0$) and flagged all $p_{\rm UR} < 2$ solutions as energetically inadmissible (`## Result`, `## Claim`, `## Derivation` Secs. 3–4, `verify.py` Secs. 3.5 & 5):**

| Model & Parameter Point | Old status | Revised exact result & Theorem 1 admissibility status |
|---|---|---|
| F1+F2 ($c_{\rm F1}=c_{\rm F2}=0.25, \eta_{\rm adv}=1.0$): crossover & admissibility | Claimed only $\sigma_i \gtrsim O(1)$ can invert to $p_{\rm UR} < p_{\rm NR}$; no admissibility flag | Steepens only for $\sigma_i < \sigma_{i,\rm cross} = 0.04314$; **hardens for all $\sigma_i \in [0.10, 3.00]$**; exact Theorem 1 admissibility ($\varepsilon > a + 4d_0$) requires $\sigma_i < 1/3$ |
| F1+F2 $\sigma_i = 0.10, 0.30$ | Listed without regime label | $\Delta p = -0.282, -0.493$: explicitly marked **`HARDEN | ADMISSIBLE`** ($p_{\rm UR} = 2.536, 2.045 > 2$) |
| F1+F2 $\sigma_i = 1.00, 3.00$ | Listed as valid PDE table rows (`1.568`, `1.261`) | $\Delta p = -0.432, -0.239$, $p_{\rm UR} = 1.568, 1.261$ (PDE `1.562, 1.256`): explicitly marked **`HARDEN | INADMISSIBLE (p_UR < 2)`** under Theorem 1 |
| Class I-b jump model ($\eta_{\rm esc} = 2.0$), $\sigma_i = 0.30$ | Reported `1.809` (MC `1.751`) without inadmissibility flag | Exact admissibility threshold $\eta_{\rm esc,\min}(0.30) = 2.716$; $\eta_{\rm esc} = 2.0$ ($\delta_{\rm UR} = 1.809$, MC `1.751`) explicitly marked **`INADMISSIBLE (p_UR < 2)`**; added admissible control $\eta_{\rm esc} = 4.0$ ($\delta_{\rm UR} = 2.278$, MC `2.232`, **`ADMISSIBLE`**) |
| Class II-a / Class II-b / Master F1 | No admissibility inequality stated | Explicit $L \to \infty$ admissibility inequalities stated ($\kappa_1/\beta_A > 2$; $\nu > 3 \Leftrightarrow c_{\rm tr}/(c_D\sigma_i) > 8$; $\delta_0 + \lambda_{\rm bal} > 2$) |

---

## Reviewer Request 3: Report Class II-b (`M3`) Winning 8 of 9 Benchmark Runs and Revise Conclusions

**Reviewer critique:** State explicitly in `## Result` and `## Claim` that in our own benchmark table, Class II-b (`M3`, which has no power law below $m_p c^2$) has the lowest RMSE in 8 of 9 runs (all except `B18_s0.3`), and revise the conclusions so it is clear that neither a persistent proton power law below $m_p c^2$ nor the dependence of $\Delta p$ on $\sigma_i$ is established.

**Changes made:**
- **Explicitly reported `M3` winning 8 of 9 runs** prominently in `## Result` (item 4), `## Claim` (both "What is established" and "What is explicitly NOT established"), `## Which open part`, `## Derivation` (Section 5), `## Verification` (Section 7), and `## Comparison with known results`.
- **Revised overall conclusions throughout `SOLUTION.md`:** Made unambiguous in `## Result` and `## Claim` that **neither a persistent proton power law below $m_p c^2$ nor the dependence of $\Delta p$ on $\sigma_i$ is established** by current 2D PIC simulations or reduced transport models.
- **Updated `verify.py` Section 7:** Added explicit `Best` and `MJ/B` columns (correcting the `MJ/best` range from the previous `3.7x–21.7x` [which mixed `M3` and `M1`] to the exact `3.7x–35.1x` across all 9 runs), printed fitted `nu3`, and added explicit assertions `assert m3_wins == 8 and m1_wins == 1` (confirming `M3` is lowest RMSE on `W18_s0.03`, `W18_s0.1`, `W18_s0.3`, `W18_s1.0`, `W18_s3.0`, `W18_s10`, `W18_s30`, and `P19_s1.0`, while `M1` is lowest only on `B18_s0.3`: `0.0376` vs. `0.0626` for `M3`).
