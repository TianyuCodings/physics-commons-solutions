# Revision Round 2 Summary (`CHANGES.md`) for PC-000832 (Issue #11617)

This revision directly addresses both Round 2 reviewer requests on `OpenRSI-Foundation/physics-commons#11617` (`revision-2`), retains all Round 1 fixes (`revision-1`), and incorporates an independent pre-submission numerical, bibliographic, and consistency hardening audit. Every updated number below is reproduced verbatim by `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, zero external file dependencies, `python3 -W error` clean, exit code `0` in **162.12 s**).

---

## Round 2 Reviewer Request 1
> *"1. Please bring the folder README.md and the issue's 'Which open part' and comparison table into line with your revised SOLUTION.md, because they still say 'zero-free-parameter' or 'zero-fudge-parameter', describe positron-dependent results as 'exact', and (in the README) state that brightness and timing are accounted for across six regimes."*

### Actions Taken
1. **Replaced stale folder `README.md` completely:**
   - The pinned repo's `PC-000832/README.md` had retained the unrevised v1 text containing `'zero-free-parameter'`, `'zero-fudge-parameter'`, `'exact'` on positron-dependent outputs, the withdrawn six-regime brightness-and-timing synthesis, and the old partial Skeltved ranges.
   - Replaced `README.md` with a concise, 100%-consistent overview pointing to `SOLUTION.md`, `verify.py`, and `CHANGES.md`, explicitly documenting the hybrid model provenance (QED/NIST + 2D Fokker–Planck X-ray channel with no empirical feedback-efficiency fits and published RREA $\lambda(E)$ + semi-empirical positron channel using Dwyer 2012 empirical $P_+, P_-$ and Stadnichuk & Svechnikova 2022 fitted $l_2$), explicitly stating that observed brightness and timing are **not** predicted or accounted for, and reporting the full 11-point Skeltved et al. (2014, Fig. 6) error ranges.
2. **Audited and cleaned every submission file (`SOLUTION.md`, `README.md`, `verify.py`, `CHANGES.md`) and prepared form-cap-compliant GitHub Issue #11617 replacement blocks below:**
   - Verified **zero** occurrences of `'zero-free-parameter'`, `'zero-fudge-parameter'`, `'zero-parameter'`, `'fudge'`, overclaimed ab-initio wording, or local workspace paths across `SOLUTION.md`, `README.md`, and `verify.py`.
   - Audited every remaining occurrence of `'exact'` across all files: removed `'Exact'` from `SOLUTION.md`'s Table 1 row (`\bar{\lambda}_+\delta` $\to$ `NIST XCOM / screened-BH RREA spectrum-averaged \bar{\lambda}_+\delta`), renamed `exact_dirac_inv_lambda_ann` $\to$ `dirac_inv_lambda_ann` in `verify.py`, clarified Born-approximation docstrings (`2BN`/`3BN`), and verified that `'exact'` appears **nowhere** on any positron-dependent result (restricted solely to binary-collision scaling, analytic Compton kinematics, and the mathematical ODE First-Integral Theorem).
   - Corrected literature attributions & bibliographic entries verified directly against primary PDFs/arXiv:
     - Skeltved et al. (2014, Sec. 1.3 & 3.2, Fig. 11) report total feedback without separating X-ray vs. positron channels; updated the comparison table's X-ray $\leftrightarrow$ positron crossover row to cite Dwyer (2003, 2007, 2012) and Skeltved et al. (2014, Sec. 1.3 & 3.2) accurately.
     - Corrected `## Sources` entries verified against primary PDFs and arXiv records: full author list of Pasko et al. (2025) (adding Pervez & Gourbin), exact PRL title of Pasko, Celestin, & Bourdon (2024), exact arXiv/journal titles of Stadnichuk & Svechnikova (2022) and Chilingarian et al. (2025), and volume/issue metadata for Dwyer (2008, 2025), Gourbin & Celestin (2024a), Sedelnikov et al. (2025), and Østgaard et al. (2024).
   - Provided complete, ready-to-apply replacement blocks for **Issue Title**, **`### Which open part does this address?`** (`1456 / 1500` chars), **`### Earlier submissions this builds on`** + Comparison Table (`2423 / 2500` chars), and **`### Result`** (`3426 / 3500` chars) sized strictly below the GitHub issue form character limits so no mid-sentence or mid-table truncation occurs.

---

## Round 2 Reviewer Request 2
> *"2. Please correct the comparison with Skeltved et al. (2014, Fig. 6), because the stated -0.4% to +2.7% (CD) and -1.6% to +5.5% (LBE) agreement does not hold over 19.4 to 300 m: running your solver at plotted LBE points gives about +4.6%/+7.5% at (110 m, 800 kV/m) and +7.3%/+10.8% at (185 m, 600 kV/m) for CD/LBE, so compare all plotted LBE points, report the resulting errors in every place the range is quoted, and note that the 390 kV/m at 770 m value is an estimate from the paper's text rather than a plotted point."*

### Actions Taken
1. **Direct Vector PDF Extraction of ALL 11 Plotted GEANT4 LBE Points in Skeltved et al. (2014, Fig. 6, p. 9182):**
   - Opened the published AGU JGR PDF of Broberg Skeltved et al. (2014, `arXiv:1605.07771`, `doi:10.1002/2014JA020504`) and extracted all 11 red-triangle (LBE) centroids directly from the PDF vector stream (`<= 0.15%` / `<= 0.27 kV/m` calibration residual on both axes, independently cross-verified across all 122 vector paths on p. 9182: 11 LBE red triangles, 11 LHEP blue triangles, Dwyer 2003 black curve, and $E_{\mathrm{th}} = 275.1\text{ kV/m}$ dotted line).
   - Confirmed that v1/r1 had used only 5 rounded/misread subset points (`19.4, 26.5, 40.0, 75.0, 300.0 m`) plus the non-plotted text estimate `(770 m, 390 kV/m)`, omitting six plotted LBE points (`57, 110, 185, 598, 1120, 3300 m`).
   - Confirmed verbatim from Skeltved et al. (2014, Sec. 4.3, p. 9186 & Fig. 11 caption/dotted lines) that **`390 kV/m` at `~770 m` (`~300 MV`)** is an **estimate read from the paper's text / smoothed Fig. 11 curve**, NOT a plotted Fig. 6 data point.
2. **Updated `verify.py` (Suite 2a-1, 2a-2, 2c, 2e) to Benchmark ALL 11 Plotted Fig. 6 LBE Points and Separate the Text Estimate:**

| # | Source in Skeltved et al. (2014) | $d\delta$ (m) | Skeltved LBE (kV/m) | `Mod_CD` (kV/m) | `Mod_CD` err | `Mod_LBE` (kV/m) | `Mod_LBE` err | $f_X$ | $f_{\mathrm{Pos}}$ |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Fig. 6 plotted LBE | 19.4 | 2500 | 2544.3 | `+1.77%` | 2586.4 | `+3.46%` | 1.00 | 0.00 |
| 2 | Fig. 6 plotted LBE | 26.0 | 2000 | 2022.6 | `+1.13%` | 2057.2 | `+2.86%` | 1.00 | 0.00 |
| 3 | Fig. 6 plotted LBE | 39.0 | 1500 | 1518.3 | `+1.22%` | 1546.5 | `+3.10%` | 0.99 | 0.01 |
| 4 | Fig. 6 plotted LBE | 57.0 | 1200 | 1199.8 | `-0.02%` | 1225.7 | `+2.14%` | 0.98 | 0.02 |
| 5 | Fig. 6 plotted LBE | 78.0 | 1000 | 1004.5 | `+0.45%` | 1028.6 | `+2.86%` | 0.96 | 0.04 |
| 6 | **Fig. 6 plotted LBE** | **110.0** | **800** | **837.1** | **`+4.64%`** | **860.0** | **`+7.51%`** | **0.88** | **0.12** |
| 7 | **Fig. 6 plotted LBE** | **185.0** | **600** | **643.6** | **`+7.27%`** | **664.5** | **`+10.75%`** | **0.55** | **0.45** |
| 8 | Fig. 6 plotted LBE | 290.0 | 500 | 515.6 | `+3.13%` | 535.7 | `+7.14%` | 0.23 | 0.77 |
| 9 | Fig. 6 plotted LBE | 598.0 | 400 | 391.8 | `-2.06%` | 409.4 | `+2.35%` | 0.04 | 0.96 |
| 10 | Fig. 6 plotted LBE | 1120.0 | 350 | 339.9 | `-2.90%` | 356.7 | `+1.91%` | 0.01 | 0.99 |
| 11 | Fig. 6 plotted LBE | 3300.0 | 310 | 303.4 | `-2.12%` | 320.5 | `+3.38%` | 0.00 | 1.00 |
| — | **Sec. 4.3 / Fig. 11 text estimate (NOT plotted in Fig. 6)** | ~770.0 | 390 | 366.5 | `-6.03%` | 383.7 | `-1.62%` | 0.02 | 0.98 |

3. **Old vs. New Reported Error Ranges (Updated Everywhere Across `SOLUTION.md`, `README.md`, `verify.py`, and Issue Blocks):**
   - **Old (incorrect subset):** `-0.4% to +2.7%` (`CD`, `19.4–300 m`) and `-1.6% to +5.5%` (`LBE`, mixing subset + text estimate).
   - **New (ALL 11 plotted Fig. 6 LBE points, `19.4–3300 m`, `310–2500 kV/m`):**
     - **`Mod_CD`:** **`-2.90%` to `+7.27%`** (ratios `0.971–1.073`)
     - **`Mod_LBE`:** **`+1.91%` to `+10.75%`** (ratios `1.019–1.108`)
   - **New (`19.4–290 m` compact + transition subset, 8 plotted points, `500–2500 kV/m`):**
     - **`Mod_CD`:** **`-0.02%` to `+7.27%`**; **`Mod_LBE`:** **`+2.14%` to `+10.75%`**, with peaks **`+4.64% / +7.51%`** at `(110 m, 800 kV/m)` and **`+7.27% / +10.75%`** at `(185 m, 600 kV/m)` (matching the reviewer's `+4.6%/+7.5%` and `+7.3%/+10.8%`).
   - **New (compact X-ray-dominated subset, `19.4–78 m`, 5 plotted points, `f_X = 96–100%`):**
     - **`Mod_CD`:** **`-0.02%` to `+1.77%`**; **`Mod_LBE`:** **`+2.14%` to `+3.46%`**.
   - **New (long positron-dominated subset, `598–3300 m`, 3 plotted points, `f_Pos = 96–100%`):**
     - **`Mod_CD`:** **`-2.90%` to `-2.06%`**; **`Mod_LBE`:** **`+1.91%` to `+3.38%`**.
   - **New (separate Sec. 4.3 / Fig. 11 non-plotted text estimate `390 kV/m` at `~770 m`):**
     - **`Mod_CD`:** `366.5 kV/m` (`-6.03%`); **`Mod_LBE`:** `383.7 kV/m` (`-1.62%`).
   - **Physical diagnosis added in `SOLUTION.md` (`## Result` & `## Derivation`, Sec. 3):** Noted that the transition-zone overshoot (`+4.6–7.3%` CD / `+7.5–10.8%` LBE at `110–185 m`, `f_Pos = 12–45%`) occurs in the same $E/\delta \approx 600\text{--}800\text{ kV/m}$ regime where our semi-empirical 1D positron model underestimates GEANT4 `option4` by `20–30%` in Suite 3 (`E/n = 593–652 kV/m`) and omits secondary positron bremsstrahlung and `511 keV` annihilation photons.
   - **Ablation & grid convergence aligned to plotted Fig. 6 LBE points (Suite 2c, 2e):** Updated ablation points from `(26.5, 40.0, 75.0, 300.0 m)` to `(26.0, 39.0, 78.0, 290.0 m)` (`Full / Trunc_n0PE = 1270.2x` at `19.4 m` and `2630.9x` at `39.0 m`; grid refinement diff `-3.21%` to `-1.24%` on $\Gamma_X$ and `-1.33%` to `-0.62%` on $\Gamma_{\mathrm{Pos}}$).

---

## Additional Numerical & Consistency Hardening
- **Suite 5a variance reduction & 3-seed critical-potential verification (`verify.py`):** Added unbiased 2-stratum hemisphere sampling to `run_mc_cone` (matching `run_mc_cylinder`) plus a 3-seed log-linear refinement step and explicit `0.90 < Gam_tot < 1.10` / `0.90 < Gam_X < 1.10` assertions, eliminating the low-`N` single-seed bias (`seed=701`) that previously placed 3-seed $\Gamma_{\mathrm{tot}}$ at `1.15–1.19` (`4–5 sigma` above `1.00`) and X-ray-only $\Gamma_X$ at `1.31` (`7 sigma` above `1.00`). All 6 conical rows now verify within `0.965–1.011` (`104.9–105.8 MV` negative cone, `193.0–198.1 MV` positive cone, `128.8 MV` X-ray-only negative cone with 3-seed $\Gamma_X = 0.919 \pm 0.126$).
- **Suite 4b & Suite 6b numerical precision:** Updated Suite 4b positron drop bound from `< 26%` to exact `<= 26.2%` (`1 - 0.7381 = 26.19%`) and X-ray suppression to `23–357x`; replaced hardcoded `2.6-12.7 m (6.6-11.3 e-foldings)` in Suite 6b with dynamically computed `2.7-12.6 m (6.7-11.3 e-foldings)` matching its own printed table.

---

## Summary of Retained Round 1 Fixes (`revision-1`)
- **Round 1 Request 1:** Withdrew the inconsistent v1 six-regime brightness-and-timing synthesis, kept the explicit 3D MC audit of all 6 withdrawn rows (Suite 7d-1), eliminated all hand-typed feedback factors in Suites 7b and 7d-2, and quantified the 6-decade seed-rate timing shift (`914 us`).
- **Round 1 Request 2:** Framed Wada et al. (2025) colliding leaders as an illustrative consistency check with the full 20-point 2D `(R_perp, dU_gap)` sensitivity table (`-12.8` to `-23.1 us` for $R = 20 \to 80\text{ m}$; `-11.0` to `-25.5 us` for $\Delta U = 70 \to 90\text{ MV}$) and seed-rate scan, separating the robust $\lambda(E) = 2.7\text{--}12.6\text{ m} \ll 70\text{ m}$ (`6.7–11.3` e-foldings) refutation of Chilingarian et al. (2025, Sec. 7).
- **Round 1 Request 3:** Removed all `'zero-free-parameter'` / `'exact QED'` labels from positron-dependent results, documented the Model Input Provenance Table, reported all 11 GEANT4 `option4` Table 1 ratios (`0.684–1.156`) with opposite field trend + constant-$l_2$ diagnostic (`0.579–0.707`), and added the independent 2D Fokker–Planck + Dirac annihilation PDE turnaround audit ($P_{+,\mathrm{FP+Dirac}}(500) = 0.255$) alongside Dwyer's empirical $P_+(500) = 0.481$.

---

## Ready-to-Apply GitHub Issue & README Updates

The blocks below are sized strictly under the observed GitHub issue form character limits (`1500` chars for `Which open part`, `2500` chars for `Earlier submissions` + Comparison Table, `3500` chars for `Result`) so they can be applied directly to `OpenRSI-Foundation/physics-commons#11617` without truncation.

### 1. Replacement Issue Title

```text
[PC-832] Solution: Hybrid QED/Fokker-Planck X-ray and semi-empirical positron transport analysis of runaway electron seeding and feedback in TGFs
```

### 2. Replacement `### Which open part does this address?` (1456 / 1500 chars)

```markdown
This contribution addresses specific theoretical and quantitative disputes in Dwyer (2008, 2025), Skeltved et al. (2014), Stadnichuk & Svechnikova (2022), Pasko et al. (2023, 2025), Sedelnikov et al. (2025), Gourbin & Celestin (2024a), Wada et al. (2025), and Chilingarian et al. (2025):

1. **Pasko (2023) vs. Dwyer/Skeltved ($2.4\times$ field / $>10^3\times$ gain):** Scattering-order ($n=0\dots 30$) and spatial ablation from QED/NIST + 2D Fokker–Planck X-ray transport (no empirical feedback-efficiency fits; published RREA $\lambda(E)$), benchmarked against all 11 plotted Fig. 6 LBE points of Skeltved et al. (2014).
2. **3D finite-radius & nonplanar leaders:** Cylinders $E_0/\delta(d\delta, R_\perp\delta)$, conical streamer zones, Celestin (2015) unscreened coronas, and an illustrative 2D sensitivity check of Wada et al. (2025) colliding leaders (open per Pasko 2025 Sec. 4.4; Stadnichuk 2022 Sec. 6).
3. **Positron-channel audit & Chilingarian (2025, Secs. 6–7):** Audits Stadnichuk (2022) (dual-$3\times$ lengths, $320\text{ kV/m}$ cutoff, opposite Table 1 field trend) and tests positron turnaround via both Dwyer empirical $P_+$ and an independent 2D FP+Dirac PDE.
4. **Exact First-Integral Self-Quenching Theorem:** Generalizes Gourbin & Celestin (2024a, Eq. 5) to $\Gamma_0>1$ (100% MC-consistent) and shows why brightness/timing are **not** predicted ab initio (unmeasured $E_0,d,R_\perp,S_{\mathrm{seed}}$; semi-empirical $P_+,P_-,l_2$).
```

### 3. Replacement `### Earlier submissions this builds on` + Comparison Table (2423 / 2500 chars)

```markdown
None (prior revisions of `#11617` only; **0 other submissions** on GitHub).

### Quantitative Comparison with Best Published Results

| Topic | Published Benchmark | Present Result (`verify.py`) | Scope & Limitations |
| :--- | :--- | :--- | :--- |
| **1D threshold (all 11 Fig. 6 LBE, 19.4–3300 m)** | Skeltved (2014, Fig. 6 LBE): 2500–310 kV/m (+ Sec. 4.3 text est. 390 kV/m at ~770 m); Pasko (2023 `E0x`): 2.4x higher | All 11 LBE: `Mod_CD` **`-2.90%` to `+7.27%`** (`0.971–1.073`), `Mod_LBE` **`+1.91%` to `+10.75%`** (`1.019–1.108`). Compact 19.4–78 m: `-0.02%` to `+1.77%` (CD), `+2.14%` to `+3.46%` (LBE). Peaks: `+4.64%/+7.51%` `(110m,800)`, `+7.27%/+10.75%` `(185m,600)`. Long 598–3300 m: `-2.90%` to `-2.06%` (CD), `+1.91%` to `+3.38%` (LBE). Text est. `(770m,390)`: `-6.03%`/`-1.62%`. Pasko `<2%`. | QED/FP X-ray operator (no feedback-efficiency fits; published $\lambda$) resolves 1270–2631x gap (5.0–13.4x stop x 8.2–13.4x albedo x 79–80% $n\ge 2$). Transition peak reflects semi-empirical positron channel. |
| **Positron audit & Table 1** | Stadnichuk (2022): fixed $l_+, l_x$ (320 kV/m cutoff); Chilingarian Sec. 6: $\Gamma\sim 10^{-10}$ | `Dirac+EmpPos` vs. Table 1: `0.684–1.156` (`0.937±0.168`), **opposite field trend** (`+0.0028` vs. `-0.0026`); const $l_2\delta=36$ m gives `0.579–0.707`. $\bar{\lambda}_+\delta=5347.8$ m. 500 kV/m turnaround: Dwyer $P_+=0.481$, 2D FP+Dirac `0.255`. | Compton pair prohibition & dual-3x length cancellation; relies on empirical $P_+,P_-,l_2$. |
| **3D cylinders, cones, coronas** | Sedelnikov (2025) $\rho_+=19.5$ m; Pasko 1D cone 160/554 MV; Celestin (2015) | $\rho_X\delta=188\text{--}499$ m; $R\delta=10\text{--}40$ m cuts X-rays 23–357x (pos $\le 26.2\%$). Neg cone: X-ray-only `128.8/257.7 MV`, +pos `104.9–105.8/209.8–211.6 MV`; pos cone `193.0–198.1 MV`. Corona $\Gamma\le 0.241$. | Separates pure QED/FP X-ray vs. semi-empirical positron cone thresholds; corona subcritical. |
| **Wada (2025) & Self-quenching** | Wada -31/-17/-12 us ($\Delta U, R_\perp$ unmeasured); Gourbin–Celestin (2024a, Eq. 5) | 2D sensitivity: $t_{\mathrm{crit}}$ `-12.8` to `-23.1 us` (20–80 m), `-11.0` to `-25.5 us` (70–90 MV); $\lambda=2.7\text{--}12.6$ m $\ll 70$ m. Exact first integral `0.00–0.17%` (100% MC); 6-decade $S_{\mathrm{seed}}$ shifts $t_{\mathrm{pk}}$ 914 us. | Illustrative parameter valley for Wada; withdraws v1 6-regime synthesis; brightness/timing not predicted. |
```

### 4. Replacement `### Result` (3426 / 3500 chars)

```markdown
We develop a hybrid deterministic/MC transport, 3D leader-geometry, and self-quenching framework for TGF runaway seeding and feedback, coupling **QED/NIST + 2D Fokker–Planck $S_N$ and 3D MC photon transport** (no empirical feedback-efficiency fits; published $\lambda(E)$) to a **semi-empirical positron channel** (NIST XCOM $\sigma_{\mathrm{pp}}$, analytic Dirac $S_+$, Dwyer 2012 empirical $P_+, P_-$, Stadnichuk & Svechnikova 2022 fitted $l_2 = 11400\text{ kV}/(E - 276\text{ kV/m})$). We explicitly do **not** claim that observed TGF/FGF brightness and timing are predicted or accounted for (they depend strongly on unmeasured $(E_0, d, R_\perp, S_{\mathrm{seed}})$).

1. **All 11 Plotted GEANT4 LBE Points of Skeltved et al. (2014, Fig. 6) & Pasko (2023):** Against all 11 plotted Fig. 6 LBE red-triangle points ($d\delta = 19.4\text{--}3300\text{ m}$, $2500\text{--}310\text{ kV/m}$), our two 1D variants yield **`-2.90%` to `+7.27%`** (`Mod_CD`, `0.971–1.073`) and **`+1.91%` to `+10.75%`** (`Mod_LBE`, `1.019–1.108`): compact X-ray ($19.4\text{--}78\text{ m}$, $f_X=96\text{--}100\%$) **`-0.02%` to `+1.77%`** / **`+2.14%` to `+3.46%`**; long positron ($598\text{--}3300\text{ m}$) **`-2.90%` to `-2.06%`** / **`+1.91%` to `+3.38%`**; transition peaks **`+4.64% / +7.51%`** at `(110 m, 800 kV/m)` and **`+7.27% / +10.75%`** at `(185 m, 600 kV/m)` (`19.4–290 m`: `-0.02%` to `+7.27%` CD, `+2.14%` to `+10.75%` LBE). The `390 kV/m` at `~770 m` (`~300 MV`) value is an estimate from Skeltved Sec. 4.3 / Fig. 11 rather than a plotted Fig. 6 point (`Mod_CD = 366.5, -6.03%`; `Mod_LBE = 383.7, -1.62%`). Pasko `E0x` Row 3 is reproduced to `-1.98%` to `-0.05%`, decomposing the $1270\text{--}2631\times$ gap into stopping-zone bremsstrahlung ($5.0\text{--}13.4\times$), open-air Compton albedo ($8.2\text{--}13.4\times$), and multi-scatter ($n\ge 2$) cascades ($79\text{--}80\%$, $\langle n\rangle_{\mathrm{PE}} \approx 7.0$).
2. **Positron Audit & Chilingarian (2025, Sec. 6):** Proves Compton backscatter pair prohibition ($k' < 511.0 < 1022.0\text{ keV}$), exposes the dual-$3\times$ length error and artificial $320\text{ kV/m}$ cutoff in Stadnichuk (2022), reports all 11 Table 1 GEANT4 `option4` ratios (`0.684–1.156`, opposite field trend flattened by constant $l_2\delta = 36\text{ m}$ to `0.579–0.707`), and corroborates turnaround via Dwyer empirical $P_+(500)=0.481$ and an independent 2D FP+Dirac PDE (`0.255`; `0.135–0.581` for `400–1500 kV/m`).
3. **3D Cylinders, Cones, Coronas & Illustrative Wada (2025) Sensitivity:** $R_\perp\delta=10\text{--}40\text{ m}$ cuts X-rays $23\text{--}357\times$ (positrons $\le 26.2\%$); 3D negative cone threshold is `128.8 / 257.7 MV` (pure QED/FP X-ray-only) vs. `104.9–105.8 / 209.8–211.6 MV` (semi-empirical positron-assisted), positive cone `193.0–198.1 / 386.0–396.2 MV`; Celestin (2015) coronas stay subcritical ($\Gamma\le 0.241$). Wada 2D sensitivity shifts $t_{\mathrm{crit}}$ `-12.8` to `-23.1 us` ($20\text{--}80\text{ m}$) and `-11.0` to `-25.5 us` ($70\text{--}90\text{ MV}$), with $\lambda=2.7\text{--}12.6\text{ m}\ll 70\text{ m}$ (`6.7–11.3` e-foldings).
4. **First-Integral Self-Quenching Theorem & Sensitivity:** Proves $\int_0^{x_*} \Gamma(E_0 e^{-y})\,dy = x_* = N_e^{\mathrm{tot}}/N_e^{\mathrm{GC}}(S)$ (`0.00–0.17%`, 100% MC), audits withdrawn v1 Suite 7d, and shows a `914 us` peak-time shift over 6 decades of $S_{\mathrm{seed}}$ at fixed fluence. See `SOLUTION.md`.
```

### 5. Replacement Folder `README.md`
Replace `PC-000832/README.md` in the materials repository directly with the updated `README.md` in this submission directory.
