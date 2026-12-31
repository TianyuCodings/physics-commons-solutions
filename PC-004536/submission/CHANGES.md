# Changes Made in Revision 1 for PC-004536 (Issue #14957)

This revision addresses both reviewer requests on Physics Commons issue #14957 in full, recomputes all affected statistics in `verify.py`, narrows all unsupported claims in `SOLUTION.md`, and fixes two secondary technical issues uncovered during self-audit.

---

## Reviewer Request 1: Matched-background model comparison with $r_\phi$ alongside colored extracavity terms + bin-to-bin and run-to-run correlations

> *"Please redo the model comparison (SOLUTION.md, Result item 1 and 'Comparison with known results'; verify.py Section 3) with r_phi included alongside the colored extracavity terms: M_A has r_phi but no colored terms and M_B and M_C have colored terms but no r_phi, so no comparison tests s_phi = 0 with the same background terms. Adding r_phi with your data and residuals gives r_phi of about 0.14 and lowers BIC by about 112 for M_B and 24 for M_C, so please withdraw or revise the statements that s_phi = 0 is overwhelmingly preferred and that the published 0.21 ratio is an artifact, or support them with a test that accounts for this (including bin-to-bin and run-to-run correlations)."*

### Exact changes implemented
1. **Withdrew unsupported claims in `SOLUTION.md`** (Result item 1, Claim honesty note, Derivation Sec. 2, Verification, and Comparison with known results):
   - **Old claims withdrawn:**
     - *"No mirror-generated thermal rotation component is resolved in the PVLAS-FE multi-finesse data, and the published ratio fit $s_\phi/s_\psi = 0.21 \pm 0.01$ (`arXiv:1805.03198`) is an artifact of fixing a constant white rotation background."*
     - *"demonstrates that $s_\phi \equiv 0$ with per-run white and colored extracavity backgrounds is overwhelmingly preferred ($\Delta\mathrm{BIC} = -464.3$)"* (which compared unmatched backgrounds `M_C` vs `M_A`).
   - **Revised candid conclusion:** Constant white $S_r$ is decisively ruled out ($\chi^2 = 479.7/5\;\mathrm{dof}$ at $69\text{--}89\;\mathrm{Hz}$), and adding colored extracavity terms lowers the fitted ratio from `arXiv:1805.03198`'s $0.21 \pm 0.01$ to $\hat r_\phi \approx 0.142\text{--}0.145$ in `M_B`/`M_C` (and $0.000$ in `M_D`). Once bin-to-bin and cross-run correlations are accounted for, the six-finesse data over $20.5\text{--}89.0\;\mathrm{Hz}$ **neither resolve an intrinsic rotation noise signal nor prove $s_\phi = 0$**: the preference for $r_\phi \approx 0.14$ in `M_C` drops to marginal/inconclusive under GLS, fails leave-one-run-out stability, is matched by a common static PDH lock offset ($\Delta f_{\mathrm{lock}} = -1.65\;\mathrm{Hz}$), and vanishes identically when per-run colored slopes $\gamma_i$ are allowed (`M_D0`, which beats `M_C1` even under GLS BIC). Combining with Theorem 1, any residual at the $10^{-13}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$ level is $\gtrsim 3\times 10^3$ above reciprocal mirror thermal rotation noise ($\le 3.3\times 10^{-17}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$) and must therefore be technical/systematic rather than coating thermal rotation.
2. **Rebuilt `verify.py` Section 3 with matched-background nested pairs and correlation-aware GLS:**
   - **Reproduced reviewer's exact naive i.i.d. diagnostics** ($\sigma_{\mathrm{bin}} = 4.31\%$, $N = 660$, with physical floor $S_{r,i} \ge S_{\mathrm{quad}} = 1.6\times 10^{-8}\;\mathrm{Hz}^{-1/2}$):
     - `M_A` vs `M_0` ($6\,S_{r,i}$): $\hat r_\phi = 0.1942$, $\Delta\chi^2 = -1927.91$, $\Delta\mathrm{BIC} = -1921.42$.
     - `M_B1` vs `M_B0` ($+1$ shared colored term): $\hat r_\phi = 0.1420$, $\Delta\chi^2 = -118.06$, $\Delta\mathrm{BIC} = -111.57$ (matching reviewer's `0.14` and `-112`).
     - `M_C1` vs `M_C0` ($+6$ per-run colored amplitudes, shared $\gamma$): $\hat r_\phi = 0.1423$, $\Delta\chi^2 = -30.38$, $\Delta\mathrm{BIC} = -23.89$ (matching reviewer's `0.14` and `-24`).
     - `M_D1` vs `M_D0` ($+6$ per-run colored amplitudes + $6$ per-run exponents $\gamma_i$): $\hat r_\phi = 0.0000$, $\Delta\chi^2 = 0.00$, $\Delta\mathrm{BIC} = +6.49$; and `M_D0` beats `M_C1` by $\Delta\chi^2 = -119.5$, $\Delta\mathrm{BIC} = -93.5$.
   - **Measured residual correlations** (Section 3b): lag-$(1,2,3)$ bin-to-bin autocorrelations of $(+0.525, +0.395, +0.389)$ in `M_B1`, $(+0.410, +0.252, +0.248)$ in `M_C1`, and $(+0.331, +0.152, +0.152)$ in `M_D0`; cross-run correlations at matched frequencies averaging $+0.240$ (`M_B1`), $+0.335$ (`M_C1`), and $+0.392$ (`M_D0`, max $+0.693$).
   - **Performed unified correlation-aware GLS nested tests** (Section 3c–3e) with separable covariance $\Sigma = \Sigma_{\mathrm{run}} \otimes K_{\mathrm{freq}}$ (`AR(1)+xrun`, $\rho_1 = 0.405$, $N_{\mathrm{eff}} = 290.0$; `Bartlett(L=6)+xrun`, $N_{\mathrm{eff}} = 281.6$) and coarse $\sim 4\;\mathrm{Hz}$ block averages ($13\times 6 = 78$ points, block lag-1 $= +0.12$):
     - `M_C0` vs `M_B1`: $\Delta\chi^2_{\mathrm{GLS}} = -153.94$ ($\Delta\mathrm{BIC} = -127.97$), decisively rejecting shared-amplitude `M_B`.
     - `M_C1` vs `M_C0`: drops from naive $\Delta\chi^2 = -30.38$ ($\Delta\mathrm{BIC} = -23.89$) to $\Delta\chi^2_{\mathrm{GLS}} = -7.17$, $\Delta\mathrm{BIC}(660) = -0.67$, $\Delta\mathrm{BIC}_{\mathrm{eff}} = -1.50$ ($p_{1\text{-sided}} = 0.0037$) under `AR(1)+xrun`, and $\Delta\chi^2_{\mathrm{GLS}} = -7.03$, $\Delta\mathrm{BIC}(660) = -0.53$ under `Bartlett(L=6)+xrun`.
     - `M_D0` vs `M_C1`: $\Delta\chi^2_{\mathrm{GLS}} = -32.65$, $\Delta\mathrm{BIC}(660) = -6.68$, $\Delta\mathrm{BIC}_{\mathrm{eff}} = -9.97$ (`AR(1)+xrun`); and `M_D1` vs `M_D0`: $\hat r_\phi = 0.0000$, $\Delta\chi^2_{\mathrm{GLS}} = 0.00$, $\Delta\mathrm{BIC} = +6.49$ (also confirmed on 4 Hz block averages).
     - **Leave-one-run-out & $k=14$ degeneracy checks:** Dropping $F_2$, $F_3$, or $F_6$ under GLS `AR(1)+xrun` gives $\Delta\chi^2_{\mathrm{GLS}} = -1.19, -6.24, -3.12$ (all $\Delta\mathrm{BIC}(550) > 0$); under naive i.i.d., dropping $F_6$ alone drops `M_C1` vs `M_C0` to $\Delta\chi^2 = -1.22$ ($\Delta\mathrm{BIC} = +5.09$). Under GLS `AR(1)+xrun`, a common static PDH lock offset $\Delta f_{\mathrm{lock}} = -1.65\;\mathrm{Hz}$ (`M_Cpdh`, $k=14$, $s_\phi\equiv 0$) yields $\Delta\chi^2_{\mathrm{GLS}} = -7.68$ (slightly better than `M_C1`'s $-7.17$), and white $s_{\phi 0} = 1.12\times 10^{-13}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$ (`M_Cw`) yields $\Delta\chi^2_{\mathrm{GLS}} = -18.31$.

---

## Reviewer Request 2: Withdraw or re-derive upper limits below 20 Hz (negative leakage-subtracted residuals)

> *"Please withdraw or re-derive the upper limits below 20 Hz (rows 1.5-7, 8-12 and 11.5-17.5 Hz of the bounds table, including the quoted limits near 10 Hz): there the leakage-subtracted rotation power is negative in the highest-finesse runs (and the six-finesse fit gives t = -7.0 at 1.5-7 Hz), so the model does not describe the data, and the Feldman-Cousins limits come out tighter because of this deficit (in the F1 limit at 1.5-7 Hz the 95% limit on s_phi^2 is 0.58 sigma, against 1.96 sigma for a zero residual)."*

### Exact changes implemented
1. **Explicitly withdrew all leakage-subtracted Feldman–Cousins and Bayesian upper limits below $20\;\mathrm{Hz}$** (`1.5-7.0 Hz`, `8-12 Hz`, and `11.5-17.5 Hz`, including all previously quoted $10\;\mathrm{Hz}$ leakage-subtracted bounds):
   - **Old invalid bounds withdrawn:**
     - `1.5-7.0 Hz`: `F1_FC95 = 4.71e-13`, `6F_FC95 = 1.20e-12`, `Bayes(s) = 1.07e-12`, `Bayes(s^2) = 1.49e-12` $\mathrm{rad}/\sqrt{\mathrm{Hz}}$.
     - `8-12 Hz` (near $10\;\mathrm{Hz}$): `F1_FC95 = 2.49e-13` ($8.44\times 10^{-20}\;\mathrm{m}/\sqrt{\mathrm{Hz}}$), `6F_FC95 = 4.74e-13` ($1.61\times 10^{-19}\;\mathrm{m}/\sqrt{\mathrm{Hz}}$), `Bayes(s) = 4.24e-13`, `Bayes(s^2) = 5.83e-13` $\mathrm{rad}/\sqrt{\mathrm{Hz}}$.
     - `11.5-17.5 Hz`: `F1_FC95 = 2.46e-13`, `6F_FC95 = 3.24e-13`, `Bayes(s) = 2.90e-13`, `Bayes(s^2) = 3.97e-13` $\mathrm{rad}/\sqrt{\mathrm{Hz}}$.
   - **Reproduced reviewer's exact model-breakdown diagnostics in `verify.py` Section 4a:**
     - `1.5-7.0 Hz`: $y_{F_1} = -9.22\times 10^{-14}$, $z_1 = -2.13$, Gaussian FC 95% upper limit $= 0.583\sigma$ (vs $1.960\sigma$ at $z_1 = 0$), 6-finesse $t_4 = -7.00$ ($p_{2\text{-sided}} = 0.0022$).
     - `8-12 Hz*`: $y_{F_1} = -0.84\times 10^{-14}$, $z_1 = -1.18$, FC $= 0.985\sigma$, $t_4 = -3.24$ ($p_{2\text{-sided}} = 0.0317$).
     - `11.5-17.5 Hz`: $y_{F_1} = -0.15\times 10^{-14}$, $z_1 = -0.39$, FC $= 1.589\sigma$, $t_4 = -2.82$ ($p_{2\text{-sided}} = 0.0480$).
   - **Added physical diagnosis of the $<20\;\mathrm{Hz}$ deficit:** Confirmed directly in `arXiv:1805.03198` Fig. 15 (`ell_rot_f1..f3.pdf`) while $8\;\mathrm{Hz}$ and $10\;\mathrm{Hz}$ Cotton–Mouton peaks match $R_{\mathrm{cross}}$ to $\le 2.02\%$; regressing $S_{\Psi^{\mathrm{meas}}}^2$ vs $G_{\mathrm{dir}}^2$ across the six runs reveals an apparent $N$-independent low-frequency ellipticity excess $S_e = 5.14\times 10^{-7}$ ($1.5\text{--}7.0\;\mathrm{Hz}$), $2.18\times 10^{-7}$ ($8\text{--}12\;\mathrm{Hz}$), and $1.32\times 10^{-7}\;\mathrm{Hz}^{-1/2}$ ($11.5\text{--}17.5\;\mathrm{Hz}$), generating the negative $-R_{\mathrm{cross},i}^2 S_{e,i}^2 \propto -N_i^2$ term in $y_i$. Cited Feldman & Cousins (`arXiv:physics/9711021`, Sec. VI) and Cowan et al. (`arXiv:1105.3166`, PCL) explaining why neither FC nor PCL rescues systematic background-model breakdown.
2. **Restricted calibrated leakage-subtracted 95% C.L. upper-bounds table strictly to the five well-modeled bands $\ge 20.5\;\mathrm{Hz}$** (`verify.py` Section 4b), asserting $y_i > 0$ across all six finesses in every retained band and reporting the point estimate $\hat s_\phi$ alongside the 95% bounds.
3. **Reported a clearly separated, conservative NO-SUBTRACTION raw total rotation ceiling below $20\;\mathrm{Hz}$** ($s_\phi \le S_{\Phi^{\mathrm{meas}}}/G_{\mathrm{dir}}$ under incoherent addition, with AR(1)-corrected bin SE plus $1\%$ finesse and $\alpha_{\mathrm{EQ}}$ propagation at 95% C.L., plus the worst-case coherent triangle-inequality ceiling):
   - `1.5-7.0 Hz`: $1.37\times 10^{-12}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$ ($F_3$; coherent triangle ceiling $2.68\times 10^{-12}$).
   - `8-12 Hz*` (near $10\;\mathrm{Hz}$): $6.25\times 10^{-13}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$ ($F_5$, equivalent to $S_{\Delta\mathcal{A}} < 2.12\times 10^{-19}\;\mathrm{m}/\sqrt{\mathrm{Hz}}$; coherent triangle ceiling $1.03\times 10^{-12}$).
   - `11.5-17.5 Hz`: $4.92\times 10^{-13}\;\mathrm{rad}/\sqrt{\mathrm{Hz}}$ ($F_5$; coherent triangle ceiling $7.96\times 10^{-13}$).

---

## Secondary Technical Fixes Found During Self-Audit

1. **Fixed upper-grid truncation bug in `fc_upper_gauss` (`verify.py`):** Previously `x_grid` ended at $+16.0$, which truncated the integral when $z_1 = +28.96$ in the $69.0\text{--}89.0\;\mathrm{Hz}$ band (returning $28.96\sigma$ instead of $30.92\sigma$). Extending `x_grid` dynamically to $[\min(-10, z_{\mathrm{obs}}-10), \max(16, z_{\mathrm{obs}}+14)]$ updates `69.0-89.0 Hz` `F1_FC95` from `1.760e-13` to **`1.819e-13` $\mathrm{rad}/\sqrt{\mathrm{Hz}}$** (all other retained bands unchanged to 4 significant digits). Also widened `fc_upper_t`'s dynamic grid and bisection depth (`36` iterations), refining `30.5-45.0 Hz` `dN6` from `-0.68%` to `-0.64%`.
2. **Corrected arXiv v1 equation, figure, and table numbers & cleaned `## Sources`:**
   - `arXiv:1805.03198` (verified directly from arXiv v1 PDF): updated Eqs. (12)–(13) $\to$ **Eqs. (17)–(18)**, added **Eqs. (23)–(24)**, and updated Figs. 9 & 15 / Fig. 16 $\to$ **Figs. 9 & 14 / Fig. 15**.
   - `arXiv:2005.12913` (verified directly from arXiv v1 PDF): updated Eq. (115) $\to$ **Sec. 6.3.5, Eq. (188)**, Eq. (128) $\to$ **Sec. 6.3.8, Eq. (209)**, and Table 2 $\to$ **Table 5** (2015 Run 6).
   - Removed four uncited entries from `## Sources` (`1812.10409`, `2110.03943`, `2308.00150`, `2610.06043`) and added the two newly opened and cited statistical references (`arXiv:physics/9711021` and `arXiv:1105.3166`).
3. **Exact analytical gradients in `verify.py` Section 3:** Added exact analytical gradients (verified by finite differences to $<10^{-6}$) and precomputed block-averaging matrix so the expanded GLS + LOO + block-averaging verification runs rapidly and reliably even under high host CPU load.
