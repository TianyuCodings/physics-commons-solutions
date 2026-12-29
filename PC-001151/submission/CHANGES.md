# Summary of Revisions Addressing Reviewer Requests on Issue #11641 (PC-001151)

**Suggested revised submission title** (adjusting prior issue `#11641` title `[PC-1151] Solution: Reduced electromagnetic multiscale gyrokinetic criteria for tokamak electron heat flux, including a dual-sign delta-B-parallel effect` to remove the withdrawn dual-sign $\delta B_\parallel$ claim and reflect the partial result accurately):

> `[PC-1151] Partial Result: Reduced electromagnetic Miller ETG dispersion model, perturbative delta-B-parallel shift, and retrospective multiscale comparisons`

Every numerical claim below is verified end-to-end by `/workspace/submission/PC-001151/verify.py` (Python 3 + `numpy` + `scipy` only, zero network calls, zero warnings, exit code 0, runtime 83.9 s).

---

## Reviewer Request 1: Withdraw or correct the sign criterion of Theorem 1 and adjust the title

### What was wrong previously
- Prior `SOLUTION.md` Theorem 1 claimed that $-\operatorname{sgn}\operatorname{Re}(\Delta\tau_{\mathrm{eff}}^{\delta B_\parallel}) = -\operatorname{sgn}\operatorname{Re}(R_{01}^2 / M_{11})$ determines whether $\delta B_\parallel$ stabilizes or destabilizes ETG, and advertised a "dual-sign $\delta B_\parallel$ effect" in the submission title.
- Running the prior solver across all 21 tabulated MAST-U surfaces (Patel et al. 2026 Tables A1, A3, A4) at $k_y\rho_s \in \{20, 30, 40\}$ reproduces the reviewer's exact countercheck: $-\operatorname{sgn}\operatorname{Re}(\Delta\tau)$ matches the direction of $\gamma_{\mathrm{3F}} - \gamma_{\mathrm{2F}}$ in only **16/38** unstable 3F cases (**16/42** after fixing the root finder). In the reviewer's counterexample (H-mode `#48657` $t=0.53\,\mathrm{s}, \psi_N=0.30, k_y\rho_s=30$), $\operatorname{Re}(\Delta\tau) = -0.63$, yet growth falls from $\gamma_{\mathrm{2F}} = 2.58$ to $\gamma_{\mathrm{3F}} = 1.54\,c_s/a$ ($\Delta\gamma = -1.04$).

### Changes made
1. **Withdrew the $\operatorname{Re}(\Delta\tau)$ sign criterion completely** and **adjusted the title** of `SOLUTION.md` (and recommended submission title above) to remove all mention of a dual-sign $\delta B_\parallel$ criterion.
2. **Proved the exact $A_\parallel$-dressed $3\times 3$ Schur identity (Theorem 1A):**
   $$\det\mathbf{M}(\omega) \equiv D_2(\omega)\big(M_{AA} M_{11} - R_{1A}^2\big) + M_{AA}(R_{01}^{\mathrm{eff}})^2, \qquad \Delta D_{\delta B_\parallel}(\omega) \equiv \frac{(R_{01}^{\mathrm{eff}})^2}{M_{11}^{\mathrm{eff}}},$$
   with $R_{01}^{\mathrm{eff}} = R_{01} - (R_{0A}/M_{AA}) R_{1A}$ and $M_{11}^{\mathrm{eff}} = M_{11} - R_{1A}^2 / M_{AA}$, verified to max relative residual **$5.71\times 10^{-16}$** across all 42 unstable modes.
3. **Derived and verified the exact first-order perturbative shift (Theorem 1B):**
   $$\delta\omega_{\delta B_\parallel}^{(1)} = -\frac{\Delta D_{\delta B_\parallel}(\omega_2)}{\partial_\omega D_2(\omega_2)}, \qquad \delta\gamma_{\delta B_\parallel}^{(1)} = -\frac{|\Delta D_{\delta B_\parallel}(\omega_2)|}{|\partial_\omega D_2(\omega_2)|}\,\sin\!\big(\arg\Delta D_{\delta B_\parallel}(\omega_2) - \arg\partial_\omega D_2(\omega_2)\big).$$
   - Diagnosed the exact cause of the `16/38` failure: the withdrawn criterion assumed $\arg(\partial_\omega D_2) = -\pi/2$ and $R_{1A}=0$. At H-mode $t=0.53\,\mathrm{s}, \psi_N=0.30, k_y\rho_s=30$, $\arg(\partial_\omega D_2) = -30.7^\circ$ and $\Delta D_{\delta B_\parallel} = -0.147 + 0.633i$, giving $\delta\gamma_{\delta B_\parallel}^{(1)} = -0.77\,c_s/a < 0$ (matching the direction of $\Delta\gamma = -1.04$).
   - **Fixed a root-finder bug** discovered during the 21-surface sweep: prior `verify.py` searched only positive $\omega_{r0} \in \{0.12, 0.45, 0.90\}\,\omega_{\mathrm{sc}}$, missing 4 unstable 3F modes and several shifted/negative-$\omega_r$ 2F modes under strong $\beta'$ drift reversal. Adding signed seeds ($\omega_{r0} \in \{-0.08, 0.03, 0.25, 0.70\}\,\omega_{\mathrm{sc}}$) and bidirectional 2F$\leftrightarrow$3F cross-seeding finds **42** unstable 3F modes (**41** jointly unstable with 2F, **40** at the same trial width $w_\theta$).
   - **Before vs. after accuracy on all 21 MAST-U surfaces ($k_y\rho_s \in \{20, 30, 40\}$):**
     - Withdrawn $-\operatorname{sgn}\operatorname{Re}(\Delta\tau)$: **16/38** (prev solver) / **16/42** (fixed solver).
     - Corrected Theorem 1B at 2F root: **40/40** on same-$w_\theta$ jointly unstable pairs (**40/41** on all jointly unstable pairs; sole miss is a $w_\theta = 0.35 \to 0.65$ width switch at H-mode $t=0.80\,\mathrm{s}, \psi_N=0.70, k_y\rho_s=20$; the 42nd case is 2F-stable$\to$3F-unstable at $t=0.53\,\mathrm{s}, \psi_N=0.70, k_y\rho_s=30$ with backward 3F derivative $+1.41$).
     - Quantified $A_\parallel$ cross-coupling dressing separately: up to **6.8%** (at H-mode $t=0.80\,\mathrm{s}, \psi_N=0.30, k_y\rho_s=20$), showing $\arg(\partial_\omega D_2)$ is the dominant factor at $k_y\rho_s \ge 20$.
   - **Explicitly stated finite-$\beta_e$ non-monotonicity caveat:** Traced homotopy $\lambda \in [0, 1]$ on the subdominant $w_\theta = 1.00$ branch at H-mode $t=0.53\,\mathrm{s}, \psi_N=0.75, k_y\rho_s=40$, showing $\gamma(\lambda) = 0.613 \to 0.514 \to 0.478 \to 0.498 \to 0.560 \to 0.650\,c_s/a$ (non-monotonic despite exact tangent at $\lambda=0$).

---

## Reviewer Request 2: Reconcile Theorem 4 with `verify.py`, reframe Theorems 3 & 4 as retrospective comparisons, note `14/14` from $\mathcal{S}_{\mathrm{nl}}$ alone and in-sample $C_{\mathrm{ETG}}$ fit, and provide complete provenance

### What was wrong previously
- Prior `SOLUTION.md` Theorem 4 wrote $[\max(0, V_{\mathrm{ETG}} - V_{E,\mathrm{IS}}^{\mathrm{eff}})]^2$, whereas `verify.py` omitted the subtraction of $V_{E,\mathrm{IS}}^{\mathrm{eff}}$; applying it yielded zero flux for C-Mod base (`0.37`), DIII-D (`0.70`), and CBC ES (`3.99`).
- Prior Theorems 3 and 4 were presented as predictive theorems without noting that (a) $\mathcal{S}_{\mathrm{nl}}$ alone already scores `14/14` on the prior compilation, (b) $C_{\mathrm{ETG}}$ is fitted in-sample to the cases it is scored on, (c) several benchmark rows were single-scale-only runs (not multiscale simulations) or lacked exact table/figure/page provenance (and NSTX `#132588` is a pedestal case, while MAST-U L-mode $\psi_N=0.75$ had estimated ion-scale parameters not present in Patel et al. 2026).

### Changes made
1. **Reconciled former Theorem 4 with `verify.py` (now Retrospective Comparison 2):**
   - Removed the contradicted subtraction of $V_{E,\mathrm{IS}}^{\mathrm{eff}}$ from the stated formula so `SOLUTION.md` and `verify.py` implement the **exact same single-scale electron-scale flux scaling** $Q_e^{\mathrm{ETG,SS}}/Q_{\mathrm{gB},a} = C_{\mathrm{ETG}}(R/L_{T_e}) V_{\mathrm{ETG}}^2 / [1 + (|\gamma_{E\times B}|/V_{\mathrm{ETG}})^2]^2$.
   - Explicitly reproduced the reviewer's countercheck in `verify.py` (Section 5a), printing strictly **0.000** flux when subtracting $V_{E,\mathrm{IS}}^{\mathrm{eff}}$ on C-Mod base ($0.089 < 0.116$, vs. $0.374$ [prior $0.37$]), DIII-D IBS ($0.064 < 0.090$, vs. $0.600$ [prior $0.70$]), and CBC ES ($0.258 < 1.930$, vs. $3.988$ [prior $3.99$]), and explained why raw velocity subtraction is invalid for single-scale targets.
   - Separated the **9 pure single-scale active ETG simulations** from the **DIII-D IBS multiscale high-$k$ target** (Holland 2017 Fig. 8b, $0.600\,Q_{\mathrm{gB}}$, now evaluated out-of-sample as $0.202\,Q_{\mathrm{gB}}$, ratio $0.34$), fixed CBC Run #1/#3 inputs to exact Tirkas et al. (2025) Eqs. (17)–(19) & Table 1 ($a/L_T=2.505, a/L_n=0.803, q=1.41, \hat{s}=0.837$, Run #3 $\beta=10^{-2}, \beta'=-0.066$), and updated MAST-U L-mode $\psi_N=0.75$ baseline from visual $30.0$ to Patel et al. (2026) Fig. 13(a) $26.0 \pm 4\,Q_{\mathrm{gB}}$ and C-Mod Fig. 5 to exact $0.04/0.107=0.374$ and $0.10/0.107=0.935\,Q_{\mathrm{gB}}$.
   - Explicitly noted that **$C_{\mathrm{ETG}} = 8.053$ is fitted in-sample** to the 9 active single-scale cases on which the in-sample RMSE is reported (**Before:** $N=10$ mixed SS+MS fit, $C_{\mathrm{ETG}}=10.537$, in-sample `0.280 dex` [$1.91\times$], LOMO-CV `0.319 dex` [$2.08\times$]; **After:** $N=9$ pure SS fit, $C_{\mathrm{ETG}}=8.053$, per-case $C_i \in [3.76, 24.91]$, in-sample `0.216 dex` [$1.64\times$], 4-machine LOMO-CV `0.236 dex` [$1.72\times$], $r_{\log}=0.9694$; also reported the $N=10$ audited fit $C_{\mathrm{ETG}}=8.981$, `0.249 dex` / `0.274 dex` LOMO-CV, plus an exploratory smooth multiscale attenuation check).
2. **Reframed both former Theorems 3 and 4 as Retrospective Comparisons (1 and 2)** and added explicit **component ablation** in `SOLUTION.md` and `verify.py` (Section 4):
   - Prior 14-case compilation: $\mathcal{S}_{\mathrm{nl}} < 1$ alone scores **14/14** (identical to $\max(\mathcal{S}_{\mathrm{lin}}, \mathcal{S}_{\mathrm{nl}})$ = **14/14**; $\mathcal{S}_{\mathrm{lin}}$ alone = **12/14**).
   - Strictly paper-audited dataset (separating **8 true published multiscale simulations** from **5 published single-scale reference pairs**, removing unbacked MAST-U L-mode ion-scale estimates, fixing Giacomin 2023 Fig. 24 linear values, and flagging NSTX `#132588` as a pedestal case): $\mathcal{S}_{\mathrm{nl}} < 1$ alone scores **7/8** on true multiscale cases and **12/13** combined — again identical to $\max(\mathcal{S}_{\mathrm{lin}}, \mathcal{S}_{\mathrm{nl}})$ = **7/8 (12/13)**, demonstrating zero incremental accuracy from $\mathcal{S}_{\mathrm{lin}}$.
3. **Provided complete provenance tables** in `SOLUTION.md` (Verification Sections 4 and 5) citing the exact **paper, table, figure, or page** for every input parameter and label, explicitly noting where un-tabulated shaping derivatives were estimated (MAST `#22769`).

---

## Reviewer Request 3: Correct the comparison with `arXiv:2609.13451` and drop the claim of quantitative agreement

### What was wrong previously
- Prior `SOLUTION.md` claimed quantitative agreement with Patel et al. (2026, `arXiv:2609.13451`) and used incorrect figure numbers (off by 1–3 from the compiled arXiv PDF: citing Figs. 3, 5, 7b, 20, 21 instead of **Figs. 4, 8, 9(b), 23, 24**).
- At H-mode $\psi_N=0.50$ (**Fig. 24**), `arXiv:2609.13451` reports *"nearly a factor of two"* stabilization from $\delta B_\parallel$ ($\approx 1.74\text{–}1.88\times$), whereas our local model gives **1.34** ($2.42/1.81$ or $2.38/1.78$; **1.28** at $k_y\rho_s=20$).
- At higher $\beta_e$ in the consistent-$\beta'$ scan (**Fig. 8** & Sec. 2.3.1), `arXiv:2609.13451` reports only *"a slight increase in instability at higher $\beta$"* above $\gamma \approx 4.8\,c_s/a$, whereas the prior model jumped from **0.72** without to **4.11** with $\delta B_\parallel$ ($5.7\times$).

### Changes made
1. **Dropped all claims of quantitative agreement** with `arXiv:2609.13451` throughout `SOLUTION.md`, replacing them with a side-by-side comparison table explicitly separating qualitative trend agreement from quantitative discrepancies.
2. **Corrected every figure and table citation** to match the compiled `arXiv:2609.13451` PDF: **Fig. 4** (L-mode radial scan $\psi_N\in\{0.3..0.8\}$), **Fig. 6** ($\psi_N=0.75$ 3F vs. 2F), **Fig. 8** ($\beta_e$ fixed vs. consistent $\beta'$ scan), **Fig. 9(b)** ($q$-scan turnover), **Figs. 11 & 13(a)** (L-mode $\psi_N=0.75$ nonlinear flux & $a/L_{T_e}$ scan), **Fig. 15** (L-mode $\psi_N=0.50$), **Fig. 18** (zonal build-up at $t=0.6\,\mathrm{s}$), **Fig. 23** (H-mode 10-surface map), **Fig. 24** (H-mode $\psi_N=0.50$ $\delta B_\parallel$ sensitivity), **Fig. 25** (H-mode nonlinear fluxes), **Fig. A1**, and **Tables A1–A4**.
3. **Reported exact side-by-side numbers and physical diagnosis of discrepancies:**
   - **Fig. 24 ($\psi_N=0.50$):** CGYRO $\gamma_{\mathrm{2F}}/\gamma_{\mathrm{3F}} \approx 1.41/(0.75\text{–}0.81) \approx 1.74\text{–}1.88$ vs. local model **1.28** ($1.96/1.53$ at $k_y\rho_s=20$) and **1.34** ($2.38/1.78$ spectral peak; $2.42/1.81$ rounded shaping). Diagnosed that while the absolute shift $\Delta\gamma \approx -0.60\,c_s/a$ is similar to CGYRO ($\approx -0.60\text{ to }-0.66$), the collisionless single-Gaussian solver overpredicts the baseline 3F growth rate by $\sim 2.2\times$.
   - **Fig. 8 ($\beta_e = 0.027$ consistent $\beta'$):** CGYRO peaks at $\approx 4.8\,c_s/a$ with only a *"slight increase"* from $\delta B_\parallel$, vs. local model **0.72 $\to$ 4.11** ($5.71\times$, previous buggy solver) and **1.72 $\to$ 4.11** peak (**2.38×**; **1.33 $\to$ 4.11 = 3.08×** at $k_y\rho_s=20$, fixed solver). Diagnosed that pinning the trial eigenfunction to a single Gaussian around $\theta = 0$ over-accentuates local $\beta'$ drift reversal in the 2F limit and exaggerates the $\delta B_\parallel$ recovery.
   - **Fig. 23 (H-mode 10-surface stability map):** Corrected accuracy from **9/10** (artifact of missing the unstable root $\gamma = 2.15\,c_s/a$ at $t=0.53\,\mathrm{s}, \psi_N=0.70$) to **8/10** (vs. 6/10 for Jenko et al. 2001).
