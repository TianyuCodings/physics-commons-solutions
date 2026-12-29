# Revision Summary for PC-004850 (Issue #11790)

This revision addresses all three reviewer requests on issue `#11790`, expands the verification suite from 32 to **71 charge-conserving 1D3V PIC simulations** (33 distinct physical/control configurations plus 38 independent-seed replicates across all 18 nonthermal-control regimes; `verify.py` runtime `240.3s`, exit code `0`), replaces the uncalibrated global tail-noise floor with a per-snapshot matched-cell Monte Carlo calibration of `analyze_snapshot`, withdraws claims not supported after bias correction or multi-seed scatter analysis, and removes all claims that 1D3V Riemann convergence at $b_g = 2.0$ resolves `#7368`'s 2D periodic double-Harris-sheet result.

---

## Response to Reviewer Request 1: Multi-Seed Ensembles, Seed-to-Seed Scatter, and Retained vs. Narrowed Nonthermal Claims

> **Request 1:** Repeat the runs behind the nonthermal claims with several seeds, report the scatter, and keep only the peak and parameter rankings that exceed it.

### What changed
1. **Multi-seed ensembles across all 18 nonthermal-control regimes (`verify.py` `build_cases`):**
   - `A1_bg03`, `A1_bg058`: $N = 5$ independent seeds (`[42, 1, 2, 3, 4]`).
   - `A1_bg00`: $N = 4$ seeds (`[42, 1, 2, 3]`).
   - `A1_bg01`, `A1_bg10`, `B1_bg03_b004`, `B1_bg00_b004`, `B1_bg10_b004`, `B1_bg03_b050`, `B1_bg03_b100`, `B2_TeTi02`, `B2_TeTi50`, `C_ABn3_bg0`, `C_ABT3_bg0`, `D_lb_AnT4_bg03`: $N = 3$ seeds (`[42, 1, 2]`).
   - Suppressed endpoints `A1_bg20` (`[42, 99]` plus fine control `E_bg20_fine`), `B1_bg03_b200` (`[42, 1]` plus `E_b200_cr12`), `D_AnT4_bg0` (`[42, 1]`): $N = 2$ baseline seeds.
   - Our raw seed ranges at $\beta_r = 0.20$ match the reviewer's independent reruns: `A1_bg00` `[+1.4%, +4.1%]` (reviewer `1.6–4.2%`), `A1_bg03` `[+5.3%, +8.5%]` (reviewer `5.2–8.9%`), `A1_bg058` `[+3.4%, +5.7%]` (reviewer `3.4–5.7%`), and `f_NT,i` at `A1_bg03` `[0.95%, 2.23%]` (reviewer `0.7–2.5%`).
2. **Statistical significance testing:** Added pairwise two-sided Welch $t$-tests on the bias-corrected Level-3 ion tail excess $\Delta f_{4,i}^{\rm BM,sep,corr}$ in `verify.py`, retaining only peaks and rankings exceeding seed scatter at $p < 0.02$.

### Old (single seed, uncalibrated) vs. New (multi-seed, bias-calibrated) Ion Nonthermal Summary

| Regime | Old raw `I_sep%` (1 seed) | Old `f_NT,i%` (1 seed) | New $N$ | New raw range | Matched bias | New `I_sep_corr%` (`mean ± sd [min, max]`) | Mean $z_I$ | New `f_NT,i%` (`mean ± sd [min, max]`) |
|---|---:|---:|---:|---|---:|---|---:|---|
| `A1_bg00` | `+3.62%` | `0.7%` | 4 | `[+1.4, +4.1]` | `-1.03%` | `+4.31 ± 1.27 [+2.4, +5.2]` | `+5.2` | `0.67 ± 0.45 [0.00, 1.01]` |
| `A1_bg01` | `+5.30%` | `1.4%` | 3 | `[+3.8, +5.8]` | `-1.02%` | `+5.99 ± 1.06 [+4.8, +6.9]` | `+7.4` | `1.17 ± 0.39 [0.73, 1.46]` |
| `A1_bg03` | `+7.76%` | `2.0%` | 5 | `[+5.3, +8.5]` | `-1.01%` | `+8.53 ± 1.30 [+6.3, +9.5]` | `+11.0` | `1.85 ± 0.53 [0.95, 2.23]` |
| `A1_bg058` | `+3.99%` | `0.4%` | 5 | `[+3.4, +5.7]` | `-0.95%` | `+5.46 ± 0.92 [+4.3, +6.7]` | `+6.5` | `1.00 ± 0.35 [0.56, 1.31]` |
| `A1_bg10` | `-2.43%` | `0.0%` | 3 | `[-2.4, -0.1]` | `-0.89%` | `-0.12 ± 1.30 [-1.6, +0.8]` | `-0.2` | `0.00 ± 0.00 [0.00, 0.00]` |
| `A1_bg20` | `-0.27%` | `0.0%` | 2 | `[-0.6, -0.3]` | `-0.79%` | `+0.35 ± 0.20 [+0.2, +0.5]` | `+0.4` | `0.00 ± 0.00 [0.00, 0.00]` |
| `B1_bg03_b004` | `+15.47%` | `1.6%` | 3 | `[+15.6, +17.2]` | `-0.86%` | `+17.32 ± 0.76 [+16.5, +18.0]` | `+19.5` | `1.96 ± 0.33 [1.61, 2.27]` |
| `B1_bg03_b050` | `+2.25%` | `0.0%` | 3 | `[+0.9, +2.3]` | `-1.12%` | `+2.73 ± 0.63 [+2.1, +3.3]` | `+3.6` | `0.98 ± 0.97 [0.00, 1.94]` |
| `B1_bg03_b100` | `-0.87%` | `0.0%` | 3 | `[-2.1, -0.8]` | `-1.17%` | `-0.07 ± 0.71 [-0.9, +0.4]` | `-0.1` | `0.00 ± 0.00 [0.00, 0.00]` |
| `B1_bg03_b200` | `-2.16%` | `0.0%` | 2 | `[-2.6, -1.7]` | `-1.27%` | `-0.90 ± 0.62 [-1.3, -0.5]` | `-1.3` | `0.00 ± 0.00 [0.00, 0.00]` |
| `B1_bg00_b004` | `+7.91%` | `0.7%` | 3 | `[+4.0, +8.2]` | `-0.81%` | `+7.34 ± 2.30 [+4.7, +9.0]` | `+8.3` | `0.84 ± 0.39 [0.44, 1.22]` |
| `B1_bg10_b004` | `+1.18%` | `0.0%` | 3 | `[+1.2, +5.6]` | `-0.79%` | `+3.87 ± 2.30 [+2.0, +6.4]` | `+3.9` | `0.26 ± 0.39 [0.00, 0.70]` |
| `B2_TeTi02` | `+3.73%` | `0.7%` | 3 | `[+3.5, +3.7]` | `-1.08%` | `+4.69 ± 0.13 [+4.5, +4.8]` | `+6.0` | `1.05 ± 0.15 [0.94, 1.22]` |
| `B2_TeTi50` | `+14.94%` | `2.1%` | 3 | `[+14.9, +18.3]` | `-0.92%` | `+17.65 ± 1.75 [+15.7, +19.2]` | `+23.5` | `2.17 ± 0.25 [1.96, 2.45]` |
| `C_ABn3_bg0` | `+1.31%` | `0.0%` | 3 | `[+0.8, +1.5]` | `-1.26%` | `+2.40 ± 0.27 [+2.2, +2.7]` | `+2.7` | `0.51 ± 0.89 [0.00, 1.54]` |
| `C_ABT3_bg0` | `-0.13%` | `0.0%` | 3 | `[-0.6, +1.3]` | `-1.31%` | `+1.33 ± 1.03 [+0.7, +2.5]` | `+1.7` | `2.02 ± 3.50 [0.00, 6.07]` |
| `D_AnT4_bg0` | `-0.01%` | `0.0%` | 2 | `[-0.0, +0.0]` | `-1.11%` | `+1.11 ± 0.07 [+1.1, +1.2]` | `+1.2` | `0.00 ± 0.00 [0.00, 0.00]` |
| `D_lb_AnT4_bg03` | `+0.70%` | `0.0%` | 3 | `[+0.7, +1.1]` | `-1.18%` | `+1.99 ± 0.29 [+1.7, +2.3]` | `+1.7` | `0.00 ± 0.00 [0.00, 0.00]` |

### Rankings retained (all exceed scatter at Welch $p < 0.02$)
- **Primary control #1 ($\beta_i$ decoupled from $\beta_r$ and $\beta_e$):** `B2_TeTi50 > A1_bg03` ($+9.12 \pm 1.17\%$, $t = +7.83, p = 0.0029$) and `A1_bg03 > B2_TeTi02` ($+3.84 \pm 0.59\%$, $t = +6.57, p = 0.0025$); and across $\beta_r$ at $b_g = 0.30$: `0.04 > 0.20` ($+8.79 \pm 0.73\%$, $p < 10^{-4}$), `0.20 > 0.50` ($+5.81 \pm 0.69\%$, $p = 0.0002$), `0.50 > 1.00` ($+2.80 \pm 0.55\%$, $p = 0.0072$).
- **Primary control #2 (non-monotonic weak guide-field peak window):** At $\beta_r = 0.04$, `b_g = 0.30 > 0.00` ($+9.98 \pm 1.40\%$, $p = 0.0110$) and `0.30 > 1.00` ($+13.46 \pm 1.40\%$, $p = 0.0054$). At $\beta_r = 0.20$, `b_g = 0.30 > 0.00` ($+4.22 \pm 0.86\%$, $p = 0.0020$), `0.30 > 0.58` ($+3.07 \pm 0.71\%$, $p = 0.0033$), and `0.30 > 1.00` ($+8.65 \pm 0.95\%$, $p = 0.0005$).
- **Interpenetration-artifact collapse in density–temperature asymmetry:** `D_AnT4_bg0` (`L2 +16.24% -> L3 +1.11 ± 0.07%`) and `D_lb_AnT4_bg03` (`L2 +13.68% -> L3 +1.99 ± 0.29%`, below matched-$\beta_r$ symmetric `A1_bg03` by $-6.54 \pm 0.60\%$, $p = 0.0002$, with $f_{{\rm NT},i} = 0.00\% \pm 0.00\%$ across all seeds).

### Claims explicitly narrowed based on multi-seed scatter
1. **Peak at $b_g = 0.30$ vs. $0.10$ narrowed to a broad weak-guide-field window $b_g \approx 0.1\text{--}0.3$:** At $\beta_r = 0.20$, `A1_bg01` (`+5.99 ± 1.06%`, `[+4.8, +6.9]`) overlaps `A1_bg03` (`+8.53 ± 1.30%`, `[+6.3, +9.5]`; Welch $t = +3.02, p = 0.0284 > 0.02$), so we no longer claim a resolved single-point ordering between $b_g = 0.10$ and $b_g = 0.30$.
2. **$f_{{\rm NT},i}$ rise with decreasing $\beta_i$ narrowed to a $\sim 1.9\text{--}2.2\%$ plateau:** While $\Delta f_{4,i}^{\rm BM,sep,corr}$ rises sharply at every $\beta_i$ step, $f_{{\rm NT},i}$ plateaus within scatter across `A1_bg03` (`1.85 ± 0.53%`), `B1_bg03_b004` (`1.96 ± 0.33%`), and `B2_TeTi50` (`2.17 ± 0.25%`) because lower $\beta_i$ simultaneously reduces the ion internal-energy share $f_{{\rm int},i}$.
3. **High-$\beta$ asymmetric `C_ABn3_bg0` / `C_ABT3_bg0` $f_{{\rm NT},i}$ scatter:** Multi-seed means are consistent with zero within $1\sigma$ (`0.51 ± 0.89%` and `2.02 ± 3.50%`), showing that single seeds crossing the $3\sigma$ gate at $\beta_{\rm asym} = 1.77$ amplify into multi-percent single-seed scatter because $U_{\rm ex}/E_{\rm f\to p} \sim 2.5\text{--}3$.

---

## Response to Reviewer Request 2: Matched-Cell Calibration of `analyze_snapshot`, Threshold Update, and Electron Re-Assessment

> **Request 2:** Calibrate the same `analyze_snapshot` estimator at the per-origin particle counts of the exhaust, correct the excesses and the $f_{\rm NT}$ threshold, and re-assess the statement that electrons are sub-Maxwellian in every run.

### What changed
1. **Analytical diagnosis & direct calibration of `analyze_snapshot` (`verify.py` `matched_cell_null_mc` & Part 1):**
   - Identified the mathematical mechanism of the negative finite-sample bias: self-normalizing $n_c$ Gaussian particles per cell by their cell sample mean $\hat{\mathbf{V}}_c$ and sample temperatures $(\hat{T}_{\parallel,c}, \hat{T}_{\perp,c})$ produces bounded Beta-distributed coordinates ($\xi_\parallel = \frac{n_c}{2}\mathrm{Beta}(\frac12, \frac{n_c-2}{2})$, $\xi_\perp = n_c\,\mathrm{Beta}(1, n_c-2)$), which are strictly platykurtic relative to Gamma tails, creating an $O(1/n_c)$ negative bias ($\approx -0.60/n_c$) and smaller variance than the unwhitened global $0.660/\sqrt{N}$ scaling.
   - Calibrated the **same** `analyze_snapshot` estimator on 80 pure-Maxwellian trials (2 origin tags) at each particle count:
     - `unif_ppc80` (`ppc = 80`, ~40/origin): raw `-1.50 ± 0.68%` $\to$ corrected `-0.157 ± 0.69% (SE 0.08%)`, `sd_MC = 0.75%`, `std(z) = 0.91`, `FP@3sd = 0/80`.
     - `unif_ppc40` (`ppc = 40`, ~20/origin): raw `-2.85 ± 1.12%` $\to$ corrected `-0.009 ± 1.13% (SE 0.13%)`, `sd_MC = 1.08%`, `std(z) = 1.04`, `FP@3sd = 0/80`.
     - `unif_ppc20` (`ppc = 20`, ~10/origin): raw `-6.38 ± 1.51%` $\to$ corrected `-0.300 ± 1.53% (SE 0.17%)`, `sd_MC = 1.46%`, `std(z) = 1.05`, `FP@3sd = 0/80`.
     - `seg_ppc80` (linearly segregated 0.95 $\to$ 0.05, `ppc = 80`): raw `-1.34 ± 0.67%` $\to$ corrected `+0.010 ± 0.68% (SE 0.08%)`, `sd_MC = 0.76%`, `std(z) = 0.89`, `FP@3sd = 0/80`.
   - For every PIC snapshot (`t1` and `t2`) and subset (`inf`, `s1`, `s2`), `matched_cell_null_mc` runs $M = 250$ pure bi-Maxwellian draws placed in the identical exhaust cells with the observed per-origin cell counts, weights, and Bessel-adjusted cell temperatures to compute $(\mu_{\rm null}, \sigma_{\rm null})$.
   - Replaced the uncalibrated global `2.5 * 0.660 / sqrt(N)` $f_{\rm NT}$ threshold with the matched-cell Level-3 gate $\Delta f_{4,s}^{\rm BM,sep,corr} > 3.0\,\sigma_{\rm null,sep}$ (`0/320` false positives across all pure-Maxwellian trials).
   - Fixed the exhaust-window selector in `analyze_snapshot` from `[ex_idx[0], ex_idx[-1]]` (which allowed noisy high-$\beta$ inflow cells at $t_1$ to span the entire CV) to the contiguous span of 3-cell-smoothed $|V_x| > 0.20\max|V_x|$ around the exhaust peak.
2. **Electron re-assessment (universal sub-Maxwellian claim withdrawn + relativistic $|v|<c$ compression audit):**
   - **Withdrawn:** The earlier statement that origin-separated exhaust electrons are strictly sub-Maxwellian in every run (`max = -1.47% < 0`).
   - **Old vs. New electron numbers:** After removing the matched-cell null bias (`-0.98%` to `-2.03%`), `max Ev_corr = +0.37%` across all 71 runs, and low-$\beta$ / strong-$b_g$ regimes are statistically consistent with Maxwellian (`B1_bg10_b004`: old `-1.47%` $\to$ new `-0.74 ± 0.79% [-1.6%, +0.0%]`; `B2_TeTi02`: old `-3.37%` $\to$ new `-1.91 ± 2.32% [-4.3%, +0.4%]`; `A1_bg20`: old `-2.40%` $\to$ new `-1.60 ± 1.40% [-2.6%, -0.6%]`; `B1_bg03_b004`: old `-1.75%` $\to$ new `-1.72 ± 0.46%`).
   - **Kinematic $|v|<c$ compression vs. physical flat-top trapping:** Added a relativistic $|v|<c$ audit (Part 1), matched-cell 4-velocity ($\mathbf{u} = \gamma\mathbf{v}$) excesses `Eu_corr`, kurtoses $(K_{\parallel,u}, K_{\perp,u})$, and two $c/v_{A0} = 12$ controls (`E_bg03_cr12`, `E_b200_cr12`). At $m_i/m_e = 25, c/v_{A0} = 7$ ($m_e c^2 = 1.96$), hot electrons ($\theta_e = T_e/(m_e c^2) \approx 0.08\text{--}0.11$) suffer kinematic $|v|<c$ compression that depresses 3-velocity $\Delta f_4(v)$ by `-5.85%` to `-13.84%` even on thermal gases; raising $c/v_{A0}: 7 \to 12$ on `B1_bg03_b200` cuts `Ev_corr` nearly in half (`-10.58% -> -5.94%`, `Kp_u = 3.30, Kt_u = 2.01`), and its `Eu_corr = +4.56%` (`f_NT,e^(u) = 5.12%`) at $\theta_e = 0.110$ matches the pure thermal Maxwell–Jüttner momentum tail (`+4.66%` at $\theta = 0.10$). In contrast, moderate-$\beta$ weak-guide-field runs (`A1_bg01`–`A1_bg058`, `B2_TeTi50`) display genuine parallel-potential flat-top electrons (`Kp_u = 2.21–2.43 < 3`, `Eu_corr = -2.4% to -3.4%`, persisting at $c/v_{A0}=12$ with `Kp_u = 2.19`). Across all 71 runs, `max f_NT,e^(v) = 0.00%` (no power-law electron tail forms).

---

## Response to Reviewer Request 3: Withdrawing Claim of Resolving `#7368`'s `guide = 2.0` Partition

> **Request 3:** Withdraw or reword the statement that your runs resolve the unconverged `guide = 2.0` partition of `#7368`.

### What changed
1. **Withdrawn across all deliverables (`SOLUTION.md` and `verify.py`):** Removed all statements claiming that convergence of our 1D3V force-free kinetic Riemann runs at $b_g = 2.0$ resolves or settles `#7368`'s unconverged `guide = 2.0` partition (`ki/ke = 0.95–5.12`).
2. **Explicit model separation (`SOLUTION.md` `## Result`, `## Which open part`, `## Comparison with known results`):** Reworded every discussion of $b_g = 2.0$ to state explicitly that our `(Ny, ppc, seed)` convergence ($W_i = 89.6\text{--}90.8\%$, $f_{K,i} = 87.2\text{--}88.2\%$, $W_i/W_e = 8.40\text{--}9.60$, $f_{{\rm th},e} = 6.5\text{--}7.5\%$ vs. $f_{{\rm th},i} = 2.0\text{--}2.6\%$) is a property of our **1D3V force-free kinetic Riemann exhaust model** with a charge-conserving TSC-Esirkepov solver over $[8, 28]\,\Omega_{ci}^{-1}$, and does **not** settle `#7368`'s 2D periodic double-Harris-sheet spectral-Maxwell model over $[0, 16]\,\Omega_{ci}^{-1}$. Joint `(dx, ppc)` convergence of `#7368`'s 2D periodic model at $b_g = 2.0$ is now explicitly listed as remaining open in `## Which open part`.
3. **Suggested revised issue title (for coordinator submission):**
   `[PC-4850] Closed Control-Volume Energy Partition and Multi-Seed, Bias-Calibrated Nonthermal Controls in 1D3V Asymmetric Guide-Field Collisionless Reconnection`

---

## Additional Verification & Primary-Source Citation Audit Updates

- **Conservation audit across all 71 runs:** Max Gauss error `7.08e-11` (`< 1e-10`), max Poynting vs. $\int\mathbf{J}\cdot\mathbf{E}$ relative error `1.17e-04` (`< 2e-4`), max Boris-work vs. grid $\mathbf{J}\cdot\mathbf{E}$ relative error `5.14e-02` (`< 6e-2`, up from `3.96e-02` in the 32-run suite on `C_ABn3_bg0_s1`, updated honestly), max telescoping error `4.82e-15` (ions) and `1.53e-15` (electrons), max six-channel vs. Boris-work sum error `1.30e-02` (`< 3e-2`).
- **Primary-source bibliography cleanup (`## Sources`):** Verified all cited arXiv papers directly from primary sources downloaded in this revision; removed 5 papers that were neither opened nor cited in the revised analysis (`2406.00875`, `2104.00173`, `1901.05438`, `1706.00481`, `1406.0831`), corrected the author list of Giai et al. (`2408.14761`) to its actual 4 authors (`C. A. Giai, C. C. Haggerty, M. A. Shay, and P. A. Cassak`), noted both published GRL and arXiv titles of Haggerty et al. (`1504.02110`), and clarified that Abova-Volkova et al. (`2612.00889`) retained $\mathbf{S}_{\rm out}$ and $\mathbf{Q}_\sigma$ in its formal steady-state equations while evaluating only $\Delta\mathsf{H}_{\sigma,\rm asym}$ numerically.
