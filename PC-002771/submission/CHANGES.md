# Revision Summary for PC-002771 (GitHub Issue #11724)

This revision addresses all three numbered reviewer requests posted on issue `#11724` (`#issuecomment-8169071276`). All updated calculations run completely offline in `verify.py` (using only Python 3 stdlib, `numpy`, and `scipy`) on the unmodified data bundle `pc2771_data.npz` (`SHA-256: 8fe1b9ab9d58cd8945bdbef42b6a1776add18622d4003975475df89c2adf6f57`) and `DATA_PROVENANCE.json`.

---

## Request 1: Recomputing the Headline Look-Elsewhere Probability

> 1. Please recompute the headline look-elsewhere probability, because r*=3.37 is lower than the maxima your own PR3 maps reach (R=3.46-3.56 for l=2-64 and 3.69-3.82 for l=2-67): when we ran your Section 2 code with 480 masked isotropic simulations and scanned l_max using simulation-based local p-values, we obtained scan probabilities of about 5-7% up to l_max=132 and 4-7% up to 384 for the Commander, SMICA, SEVEM and NILC maps, compared with the 14-15% quoted for l_max=132 and the headline range of 11-28%, so the overall verdict and the related summary statements need to be updated.

### What changed and why
- **Root cause identified:** The previous submission plugged Planck's published QML peak threshold $r_* = 3.37$ into our full-sky analytical Bessel–OU formula (`10.41%` on $[10,64]$, `14.47%` on $[10,132]$, `22.17%` on $[10,512]$, `28.09%` on $[10,1500]$) and presented `11–28%` as the headline 1D look-elsewhere probability, without directly scanning $\ell_{\max}$ on our own cut-sky PR3 BipoSH maps against masked isotropic simulations.
- **Direct masked-simulation 1D $\ell_{\max}$-scans implemented (`verify.py` Section 2A):** Upgraded Section 2A from 120 to **1,000 masked isotropic Gaussian simulations** (plus $60\times 3$ response-calibration skies at $N_{\rm side}=256, \ell_{\max}=384$, using unbiased leave-one-out mean-field subtraction `loo_fac = 1000/999` and unbiased empirical ranking `(count+1)/(N_sim+1)`). We directly scan $\ell_{\max} \in [10, 64]$, $[10, 132]$, and $[10, 384]$ (with fixed $\ell_{\min}=2$) on all 8 PR3 maps using:
  1. Simulation-based empirical local $p$-values of the Euclidean dipole amplitude, $\min_{\ell_{\max}} p_{\rm sim}(|\hat{\mathbf{A}}(\ell_{\max})|)$ (matching the reviewers' procedure);
  2. Tie-free continuous RMS-normalized maxima $\max_{\ell_{\max}} R_{\rm rms}(\ell_{\max})$; and
  3. Anisotropic-covariance-whitened Mahalanobis maxima $\max_{\ell_{\max}} R_{\rm mah}(\ell_{\max}) = \max_{\ell_{\max}}\sqrt{\hat{\mathbf{A}}^T \mathbf{\Sigma}_{\rm sim}^{-1} \hat{\mathbf{A}}}$ (accounting for cut-sky directional variance anisotropy, analogous to Planck 2015 XVI §6.3's component inverse-variance weighting).
- **Updated full-sky Bessel–OU benchmark (`verify.py` Section 1):** Retained Theorem 2 explicitly labeled as an *isotropic full-sky analytical benchmark*, added the $\ell_{\max}\in[10,384]$ block, and tabulated higher thresholds $r_* = 3.50$ and $3.70$ (`DiscCK = 10.39%–5.96%` on $[10,132]$ and `14.98%–8.77%` on $[10,384]$) alongside $r_* = 3.37$.

### Old vs. new numbers (core PR3: Commander, SMICA, SEVEM, NILC)

| Quantity | Previous submission | Revised submission ($N_{\rm sim}=1000$ LOO) |
| :--- | :--- | :--- |
| Headline 1D $\ell_{\max}$-scan PTE | `11–28%` (`14–15%` on $[10,132]$ from full-sky $r_*=3.37$) | Direct masked-sim `min p_sim(|A|)`: **`5.39%–6.09%`** ($[10,64]$), **`6.69%–8.39%`** ($[10,132]$), **`6.09%–9.09%`** ($[10,384]$; `SMICA-noSZ`: `4.20%`) |
| Continuous `max R_rms` masked-sim scan PTE | Not computed | **`6.39%–7.89%`** ($[10,64]$), **`8.49%–9.99%`** ($[10,132]$), **`7.19%–10.99%`** ($[10,384]$) |
| Covariance-whitened `max R_mah` masked-sim scan PTE | Not computed | **`10.39%–12.39%`** ($[10,64]$), **`11.09%–13.79%`** ($[10,132]$, `max R_mah = 3.34–3.40` at $\ell_{\max}=66\text{--}68$), **`12.09%–17.08%`** ($[10,384]$, `max R_mah = 3.36–3.51`) |
| Overall temperature verdict | "no statistically compelling evidence (`1D` scan `11–28%`, `2D` scan `39–52%`)" | "**mild ($\lesssim 2\sigma$) global tension rather than compelling ($\ge 3\sigma$) evidence** against an isotropic Gaussian $\Lambda$CDM realization" (`5.4%–9.1%` Euclidean / `10.4%–17.1%` Mahalanobis across $[10,64]$, $[10,132]$, $[10,384]$) |

- **Updated sections in `SOLUTION.md`:** H1 title, `## Result` (items 1, 2, and Overall physical verdict), `## Which open part` (item 1), `## Derivation` (§2 cut-sky anisotropy subsection), `## Verification` (Sections 1 & 2A), and `## Comparison with known results`.

---

## Request 2: Simulation-Calibrated Local $p$-Values & Reconciliation with Planck QML Amplitudes

> 2. Please calibrate the reported local p-values against your masked simulations and reconcile the amplitudes with Planck: with 600 simulations from your code, the Commander, SMICA, SEVEM and NILC local p-values are about 1.3-2.5% for l=2-64 and 1.0-1.3% for l=2-67 rather than 0.61-0.75% and 0.27-0.35%, and your A=0.079-0.081 is about 25-30% above the Planck 2015 QML values of 0.062-0.064 (Planck 2015 XVI, Table 23), a difference the write-up should explain or state as a limitation of your estimator.

### Part A — Simulation-calibrated local $p$-values
- **Diagnosis:** On the apodized PR3 Galactic mask (`fsky_w2 = 0.6962`), removing the Galactic plane breaks rotational invariance of the dipole covariance: on $\ell\in[2,64]$, the 1,000 masked simulations yield anisotropic per-axis dispersions $\mathrm{std}(A_x, A_y, A_z) = (0.0274, 0.0248, 0.0197)$ versus the naive isotropic $f_{\rm sky}$-scaled $\sigma_{\rm th} = 0.0228$ (in-plane variance inflated by $1.44\times$, polar variance reduced by $0.75\times$; similarly $(0.0264, 0.0238, 0.0188)$ vs. $0.0217$ on $\ell\in[2,67]$). Because the CMB dipole modulation points near the Galactic plane ($b \approx -19^\circ$), evaluating uncalibrated $R_{\rm th} = |\hat{\mathbf{A}}|/\sigma_{\rm th}$ against the full-sky $\chi_3$ distribution underestimated local $p$-values by a factor of $2\text{--}3\times$.
- **Fix (`verify.py` Section 2A):** Replaced uncalibrated analytical $\chi_3$ local $p$-values across all windows ($\ell\in[2,64]$, $[2,67]$, $[65,128]$, $[129,256]$, $[257,384]$, $[65,384]$, $[2,384]$) with direct masked-simulation-calibrated `p_sim(|A|)` and Mahalanobis-whitened `R_mah` / `p_sim(R_mah)` / `p_MB(R_mah)` (with unbiased LOO mean field).

### Old vs. new local $p$-values (core PR3: Commander, SMICA, SEVEM, NILC)

| Multipole Window | Previous (uncalibrated $\chi_3$ from $\sigma_{\rm th}$) | Revised ($N_{\rm sim}=1000$ LOO: `p_sim(|A|)` / Mahalanobis `R_mah`, `p_sim(R_mah)`) |
| :--- | :--- | :--- |
| $\ell\in[2,64]$ | $R = 3.46\text{--}3.52$, $p = 0.61\%\text{--}0.75\%$ | $A = 0.0782\text{--}0.0797$, **`p_sim(|A|) = 1.20%–1.40%`**, **`R_mah = 3.07–3.13` (`p_sim = 1.90%–2.20%`, `p_MB = 2.04%–2.41%`)** |
| $\ell\in[2,67]$ | $R = 3.69\text{--}3.76$, $p = 0.27\%\text{--}0.35\%$ | $A = 0.0797\text{--}0.0813$, **`p_sim(|A|) = 0.70%–1.10%`**, **`R_mah = 3.26–3.33` (`p_sim = 0.90%–1.30%`, `p_MB = 1.14%–1.40%`)** |
| $\ell\in[65,128]$ | $p = 48.7\%\text{--}52.8\%$ | `p_sim(|A|) = 41.7%–46.9%` / `p_sim(R_mah) = 46.9%–49.8%` |
| $\ell\in[129,256]$ | $p = 7.5\%\text{--}12.2\%$ | `p_sim(|A|) = 10.4%–16.1%` / `p_sim(R_mah) = 15.6%–22.6%` |
| $\ell\in[257,384]$ | $p = 92.5\%\text{--}96.3\%$ | `p_sim(|A|) = 85.8%–90.5%` / `p_sim(R_mah) = 85.8%–90.9%` |
| $\ell\in[65,384]$ | $p = 27.2\%\text{--}46.8\%$ | `p_sim(|A|) = 31.0%–50.6%` / `p_sim(R_mah) = 37.8%–58.3%` |

*(Note: Both `p_sim(|A|) = 1.2%–1.4%` / `p_sim(R_mah) = 1.9%–2.2%` for $\ell\in[2,64]$ and `0.7%–1.1%` / `0.9%–1.3%` for $\ell\in[2,67]$ match the reviewers' 600-simulation numbers `1.3–2.5%` and `1.0–1.3%`.)*

### Part B — Quantitative reconciliation of $A = 0.078\text{--}0.080$ with Planck 2015 XVI Table 23 QML (`0.062–0.064`)
- **New CG-inverted $C^{-1}$ QML vs. Cut-Sky Pseudo-BipoSH module (`verify.py` Section 2B):** Implemented a Jacobi-preconditioned batched conjugate-gradient $C^{-1}$-filtered QML estimator alongside our cut-sky pseudo-$a_{\ell m}$ BipoSH estimator at $N_{\rm side}=64, \ell_{\max}=96$ ($N_{\rm sim}=160$ paired isotropic skies + $30\times 3$ calibration + 30 synthetic modulation injections) on **both** the binary PR3 common mask ($f_{\rm sky}=0.785$) and the apodized mask $w_{\rm ap}$ ($f_{\rm sky,w^2}=0.697$).
- **Synthetic unbiasedness test:** On 30 masked synthetic skies with injected $A_{\rm true} = 0.0630$ toward $(225^\circ, -20^\circ)$, **both** estimators are unbiased to `<0.5%`: QML recovers `0.0633` (binary) / `0.0632` (apodized) and pseudo-BipoSH recovers `0.0632` (both masks), ruling out any normalization bug.
- **Complete three-part decomposition of the $+0.016\text{--}0.018$ (`+25–30%`) difference on $\ell\in[2,64]$:**
  1. **PR2 (`UT78`) $\to$ PR3 (`common mask`) shift (`+0.007`, `+8–13%`):** Planck's own published QML amplitude rises from `0.062–0.064` in Planck 2015 XVI Table 23 (`1506.07135`, PR2 `UT78`) to **`0.069–0.070`** in Planck 2018 VII Table 24 (`1906.02552`, PR3 common mask). Our CG-inverted $C^{-1}$ QML on the binary PR3 mask directly reproduces Planck 2018 VII: **`0.0700` (Commander), `0.0722` (SMICA), `0.0717` (SEVEM), `0.0712` (NILC)** at $(213.6^\circ\text{--}215.3^\circ, -21.4^\circ\text{ to }-23.3^\circ)$ (and `0.0645` on WMAP-9 ILC).
  2. **Mask apodization (`+0.003`, `+3–5%`):** Replacing the binary PR3 mask ($f_{\rm sky}=0.785$) with our $1.5^\circ$-FWHM Gaussian-apodized mask $w_{\rm ap}$ ($f_{\rm sky,w^2}=0.697$) raises CG-inverted $C^{-1}$ QML to **`0.0736–0.0749`**.
  3. **Sub-optimal cut-sky pseudo-$a_{\ell m}$ estimator limitation (`+0.005–0.008`, `+6–10%`):** Without full cut-sky $C^{-1}$ inverse-covariance filtering, pseudo-$a_{\ell m}$ BipoSH has higher in-plane variance (`std_x = 0.0268` vs. QML `0.0238` on $w_{\rm ap}$; `0.0255` vs. `0.0228` on binary PR3), creating a paired-sky realization scatter $|\hat{\mathbf{A}}_{\rm pseudo}| - |\hat{\mathbf{A}}_{\rm QML}| = +0.0027 \pm 0.0081$ (including a positive Rayleigh noise-rectification shift), raising the same-sky amplitude by `+0.005–0.008` (`0.0765–0.0776` binary, `0.0808–0.0824` apodized $N_{64}$, `0.0782–0.0797` apodized $N_{256}$) and shifting longitude by $\sim 10^\circ$ to $l \approx 224^\circ\text{--}228^\circ$ (matching Planck 2015 XVI Table 24's BipoSH longitude $228^\circ\text{--}230^\circ$).
- **Explicit limitation added:** Stated clearly in `## Result` (item 2), `## Derivation` (§2), `## Verification` (Section 2B and `Scope, Caveats, and Limitations`), and `## Comparison with known results`.

---

## Request 3: Revising the Polarization Verdict & Accounting for PR4 `143A×143B`

> 3. Please revise the polarization part of the overall verdict, which cites only PR4 100Ax100B as showing no BB excess, although your PR4 143Ax143B split keeps BB=0.0127-0.0135 (3.1-3.3 sigma), close to the PR3 values; unless you can show why 143Ax143B should be discounted, please withdraw or qualify the conclusion that the excess is specific to PR3 and explains the E-mode coherence.

### What changed and why
- **Expanded forensic audit of PR4 splits (`verify.py` Sections 5A & 5D):**
  - Added zero-shared-HFI-detector cross-frequency splits **`PR4 100A×143B`** and **`PR4 100B×143A`** (both `353A/B+030` and strictly zero-shared-detector `353A/B only`), plus auto-Knox, inhomogeneous Ecliptic-noise MC (`n_mc_bb = 100`), and legacy diff-Knox uncertainties for every split.
  - Added full Galactic (`|b|>30°`, `|b|>40°`), Ecliptic (`|b_E|<30°`, `|b_E|>30°`), unsmoothed (`RAW N64`), and $4^\circ$-apodized mask ablations for **both** `PR4 143A×143B` and `PR4 100A×100B` (alongside `PR3 Commander`), and added `PR4_143AB` to Section 5D's parity-odd $\Delta\ell=0$ $EB$ check (`0.379 ± 0.186`, `SNR=2.04`).
- **Key empirical result:** `PR4 143A×143B` **cannot** be discounted as simple Galactic dust leakage or beam/mask ringing:
  - While `PR4 100A×100B` (`+0.0004 ± 0.0055`, `+0.1σ`; `+0.0022` with `353A/B` only) and `PR4 100A×143B` (`+0.0032 ± 0.0053`, `+0.6σ`) are null, **`PR4 143A×143B` retains $D_{BB}^{\rm x} = +0.0135 \pm 0.0045\,\mu{\rm K}^2$ (`+3.0σ` auto-Knox, `+3.1σ` Ecliptic-noise MC, `+3.3σ` diff-Knox; `+0.0127 ± 0.0045`, `+2.8σ`/`+3.1σ` with `353A/B` only)**, and **`PR4 100B×143A` likewise shows $+0.0141 \pm 0.0047\,\mu{\rm K}^2$ (`+3.0σ` auto, `+2.9σ` MC, `+3.3σ` diff; `+0.0144` with `353A/B` only)**.
  - `PR4 143A×143B` `BB` survives unsmoothed maps (`+0.0139`), $4^\circ$-apodized masks (`+0.0130`), and high Galactic latitudes (`|b|>30°`: `+0.0126`, `|b|>40°`: `+0.0184`), while concentrating strongly along the Ecliptic equator (`|b_E|<30°`: `+0.0241 ± 0.0078` [`+3.1σ`] vs. poles `|b_E|>30°`: `+0.0038 ± 0.0050` [`+0.8σ`]), paralleling PR3 Commander (`+0.0228` vs. `+0.0174`).
- **Conclusion withdrawn and qualified:**
  - **Old overall verdict:** Cited only `PR4 100A×100B` (`PR3 E-mode coherence confounded by shared +4.4σ to +5.7σ BB systematics absent in PR4 100A×100B`) and treated the `BB` excess as PR3-specific.
  - **Revised overall verdict & Result item 4:** Prominently cites **both** `PR4 100A×100B`/`100A×143B` (null) **and** `PR4 143A×143B` (`+0.0127–0.0135`, `2.8–3.3σ`) / `100B×143A` (`+0.0141–0.0144`, `2.9–3.3σ`). **Explicitly withdraws** the conclusion that the `BB` excess is specific to PR3 or that PR3-specific systematics alone explain the $E$-mode directional coherence of `2607.28774`, qualifying the polarization verdict as noise-limited for $A\approx 0.07$ and systematically mixed/confounded (together with `flat_Cl` `42.84%` $E\to B$ leakage, Commander-specific 353 GHz residuals, widened FFP10-free `HM1↔HM2` scatter, and null $T_{\rm obs}$-conditioned $\ell\in[2,64]$ `EE`).
- **Updated sections in `SOLUTION.md`:** `## Result` (item 4 and Overall physical verdict), `## Which open part` (item 3), `## Verification` (Section 5A, 5D, and `Scope, Caveats, and Limitations`), and `## Comparison with known results`.

---

## Performance Optimization & Offline Reproducibility Check

To accommodate 1,000 masked simulations in Section 2A, the new CG-inverted $C^{-1}$ QML vs. pseudo-BipoSH module in Section 2B, and the expanded PR4 polarization audit in Section 5A while keeping total offline verification time well under 5 minutes:
- Flushed subnormal polar Legendre entries (`|P_lm| < 1e-150 -> 0.0` in `float64`, and `< 1e-30 -> 0.0` before casting to `float32`, eliminating 566,709 `float32` subnormals) to prevent x86 OpenBLAS microcode traps in SHT matrix products, switched SHT projections to contiguous real/imag BLAS DGEMM, vectorized `biposh_dipole_scores_per_l_batch`, used `float32` SHT projections (`2.7e-7` relative precision, matching the bundled `complex64` harmonic inputs) solely for non-iterative MC ensembles in Sections 2A & 3 while keeping full `float64` precision in Section 2B's CG QML solver and all real-data/Section 5 calculations, and parallelized independent MC waves across up to 8 forked workers (`OPENBLAS_NUM_THREADS=1` per worker) preserving exact deterministic RNG streams. Also fixed `f2**4 -> f2**2` in the Section 4 $\Delta\ell=1$ $EE$ Fisher information sum and included $\ell=64$ in the $\Delta\ell=0$ $EB$ sums (updating Table 6 and Section 5D `EB` values accordingly).
- Verified offline with zero warnings under `-W error`:
  - `python3 -W error verify.py`: **exit code 0**, **`~1–2.5 min`** wall-clock (`60.6–101.3s` standalone, depending on host load), and every number matches `SOLUTION.md` and `CHANGES.md`.
