# Summary of Revisions to PC-005341 (Issue #14984)

This revision addresses all three numbered reviewer requests on GitHub issue #14984 (`OpenRSI-Foundation/physics-commons`). Every revised calculation, sensitivity check, and predictive-interval validation is independently recomputed and asserted in `verify.py` and reflected consistently throughout `SOLUTION.md`.

---

## Reviewer Request 1: $|\beta_2|$ Dominance Claim vs Shell-Structure Baselines & Non-Causal Inter-EDF Comparison

> *"1. In Result 1 and Section 4, please withdraw the statement that $|\beta_2|$ is the dominant control on $\lambda_{\rm FF}/\lambda_\beta$, or show that it survives a baseline able to describe shell effects: adding distances to $N=126/184$ and $Z=82/126$ to linear $Z, N, Q_\beta$ and parity terms raises $R^2$ without $|\beta_2|$ to about $0.36/0.45/0.72$ (DD-PC1/DD-PCX/SkO'), and $|\beta_2|$ then adds only about $0.16/0.16/0.13$. Comparing two different functionals at the same $(Z,N)$ also changes the interaction and $Q_\beta$, so it does not establish a causal effect of deformation."*

### Changes Made
1. **Withdrew the dominance claim** everywhere (Result 1, Section 4, Which open part, Comparison with known results). Replaced with the accurate finding that shell position and quadrupole deformation are tightly coupled ($R^2(|\beta_2|\sim\text{shell}) = 0.587\text{–}0.652$) and jointly shape $\lambda_{\rm FF}/\lambda_\beta$, with $|\beta_2|$ acting as a statistically robust **secondary modulating factor** rather than the dominant independent control.
2. **Added nested shell-structure baselines and communality variance partitioning** in `verify.py` (`[4]`) and Section 4 of `SOLUTION.md`, explicitly reproducing the reviewer's shell-distance test alongside a 4-distance shell baseline, a degree-4 2D $(Z,N)$ polynomial surface, and a within-mid-shell ($140 \le N \le 170$) stratified check.
3. **Withdrew the "causal natural experiment" claim** from inter-EDF comparisons at fixed $(Z,N)$. Re-labeled those comparisons explicitly as **non-causal associative inter-EDF consistency checks** (also controlling linearly for $\Delta Q_\beta$), noting that switching functionals simultaneously alters the effective interaction, single-particle spectra, pairing, and $Q_\beta$, and flagging constrained spherical-vs-deformed calculations within a *single* EDF as open future work in `## Which open part`.

### Old vs New Numbers (Heavy $r$-Process Band, $n = 1{,}590$)

| Quantity | Previous Submission (#14984) | Revised Submission |
|---|---|---|
| No-$|\beta_2|$ baseline $R^2$ (DD-PC1 / DD-PCX / SkO') | Linear $(Z,N,Q_\beta,\text{parity})$ only: **$0.077 / 0.123 / 0.549$** | **2-dist shell** ($\min\|N-126\|,\|N-184\|$; $\min\|Z-82\|,\|Z-126\|$): **$0.356 / 0.425 / 0.720$**<br>**4-dist shell** ($+\|N-184\|,\|Z-82\|$): **$0.483 / 0.448 / 0.782$**<br>**Deg-4 $(Z,N)$ poly**: **$0.523 / 0.495 / 0.831$** |
| Incremental $\Delta R^2$ from adding $|\beta_2|$ | Over linear baseline ($+\text{obl}$): **$+0.448 / +0.464 / +0.287$** ($|\beta_2|$ alone: $+0.424/+0.456/+0.287$) | Over **2-dist shell**: **$+0.158 / +0.166 / +0.116$** (total $R^2 = 0.515/0.591/0.836$)<br>Over **4-dist shell**: **$+0.082 / +0.143 / +0.093$** (total $R^2 = 0.564/0.591/0.875$)<br>Over **Deg-4 poly** ($+\text{obl}$): **$+0.152 / +0.202 / +0.106$** |
| Partial $r(|\beta_2|, f_{\rm FF})$ & slope | $-0.678 / -0.721 / -0.797$; $-55.2 / -59.4 / -71.9\text{ pp}$ | 2-dist shell: **$-0.496 / -0.537 / -0.644$**; **$-43.8 / -49.3 / -69.8\text{ pp}$**<br>4-dist shell: **$-0.397 / -0.509 / -0.654$**; **$-35.1 / -49.2 / -64.9\text{ pp}$**<br>Within mid-shell ($140 \le N \le 170$): **$-0.631 / -0.620 / -0.837$** |
| Variance partitioning (4-dist shell vs $|\beta_2|$) | Not reported | Collinearity $R^2(|\beta_2|\sim\text{shell}) = \mathbf{0.596 / 0.587 / 0.652}$; unique shell $= \mathbf{0.176 / 0.082 / 0.598}$, shared $= \mathbf{0.306 / 0.366 / 0.184}$, unique $|\beta_2| = \mathbf{0.082 / 0.143 / 0.093}$ |
| Inter-EDF shape-divergent test ($|\Delta|\beta_2||>0.05$) | Labeled "causal natural experiment" | Relabeled **non-causal associative check**; controlling linearly for $\Delta Q_\beta$ gives slopes **$-59.6 / -47.9 / -45.1\text{ pp}$** ($\rho = -0.766, -0.254, -0.366$) |

---

## Reviewer Request 2: Effective-Energy Dependence of $Q_\beta$ Rescaling & "Universal QRPA Slowness"

> *"2. In Section 2, the 'universal +0.25–0.41 dex intrinsic QRPA slowness' and the clean split of the SkO' bias rescale each rate with $f_1$ at the total $Q_\beta$, although decays also feed excited states at lower energy; using $Q_\beta-2\text{ MeV}$ as effective energy with the same $\Delta Q$ gives mean corrected residuals of about $+0.52$, $+0.68$ and $-0.10\text{ dex}$ (DD-PC1, DD-PCX without 217Bi, SkO'), and using $0.6\,Q_\beta$ gives about $+0.34$, $+0.49$ and $+0.06$. Please redo the correction with state-resolved or otherwise justified effective energies, or withdraw the universality claim and its use as support for the QVC shift."*

### Changes Made
1. **Withdrew** the claim of a "universal $+0.25\text{–}0.41\text{ dex}$ intrinsic QRPA slowness", the claim of a "clean split of the SkO' bias", and all references using $Q_\beta$-rescaled NUBASE2026 residuals as independent empirical support for the RQTBA QVC shift (removed from Result 3, Section 2, Section 5, and Comparison with known results).
2. **Checked available strength-function data and confirmed non-identifiability:** Neither the global QRPA tables (`data_DDPC1.txt`, `data_DDPCX.txt`, `supplementary_halflives.txt`, `supplementary_bgt.txt`) nor ENSDF provides complete state-resolved GT+FF strength spectra across the 40 short-lived $N>126$ emitters. Meanwhile, discrete RQTBA partial-rate spectra (`2403.17115`) show rate-weighted effective decay energies well below $Q_{\rm max}$: $\langle E_{\rm eff}\rangle/Q_{\rm max} = 0.55$ in $^{280}\text{Cm}$ ($3.40/6.23\text{ MeV}$) and $0.40$ in $^{264}\text{Hg}$ ($8.27/20.79\text{ MeV}$).
3. **Replaced** the single-energy $f_1(Q_\beta)$ claim with an explicit **Effective Endpoint-Energy Sensitivity Analysis** in `verify.py` (`[2]`) and Section 2 of `SOLUTION.md` across $E_{\rm eff} = Q_\beta$, $0.6\,Q_\beta$, $\max(0.30, Q_\beta - 2\text{ MeV})$, and a floor-free common high-$Q$ subset ($n=32, Q > 2.5\text{ MeV}$), directly reproducing the reviewer's numbers and proving that the 3-EDF spread in $\bar{r}^Q$ diverges from $0.090\text{ dex}$ to $0.779\text{ dex}$ once excited-state feeding is represented.

### Old vs New Numbers ($T_\beta \le 100\text{ s}$, $n=40$, AME2026 $Q_\beta$)

| Effective Energy Prescription | DD-PC1 | DD-PCX (excl. $^{217}\text{Bi}$, $n=39$) | SkO' | 3-EDF Spread | Interpretation |
|---|---:|---:|---:|---:|---|
| Previous (#14984): $E_{\rm eff} = Q_\beta$ only | $+0.246$ | $+0.336$ (all 40: $+0.412$) | $+0.310$ | $0.090\text{ dex}$ | Previously over-claimed as "universal slowness" |
| Revised: $E_{\rm eff} = 0.6\,Q_\beta$ (same $\Delta Q$, floor $0.05\text{ MeV}$) | **$+0.336$** | **$+0.485$** | **$+0.060$** ($+0.049$ floor-free $n=39$) | **$0.425\text{ dex}$** | Models diverge strongly |
| Revised: $E_{\rm eff} = \max(0.30, Q_\beta - 2\text{ MeV})$ (same $\Delta Q$, $E_{\rm th} \ge 0.05$) | **$+0.523$** | **$+0.682$** | **$-0.096$** | **$0.779\text{ dex}$** | SkO' reverses sign; universality refuted |
| Revised: Floor-free $Q > 2.5\text{ MeV}$ subset ($n=32$), $E_{\rm eff} = Q_\beta - 2\text{ MeV}$ | **$+0.221$** | **$+0.389$** ($n=31$) | **$+0.076$** | **$0.313\text{ dex}$** | Spread persists with zero energy flooring |

*(Also added explicit printout and assertion of $\log_{10}\text{BF}_{66}(\text{D3C}^*/\text{DD-PC1}) = -27.20$ at $T_\beta \le 1000\text{ s}$ in `verify.py` so every reported Bayes factor is reproduced on stdout.)*

---

## Reviewer Request 3: Unifying Validated 90% Intervals with the Waiting-Point Table & Dropping Circular RQTBA Validation

> *"3. The 90% intervals in the waiting-point table are not those tested in Section 6: `verify.py` builds them with a shifted lower side and hand-set $0.15$ and $0.18\text{ dex}$ terms, while Protocols A–C test an unshifted 3-EDF median with a different fitted $\sigma$. Please validate the tabulated interval itself or label it as an unvalidated heuristic envelope, and drop the RQTBA-inside-the-interval check as support, since the shift was derived from RQTBA."*

### Changes Made
1. **Unified Section 6 and the waiting-point table onto the exact same purely theoretical-input predictive interval formula** (`extract_3edf_features`, `fit_het_uq_unified`, `eval_sigma_unified` in `verify.py`):
   $$\hat{y}_i = \text{med}_{3,i} - b_0, \qquad \sigma_{\rm pred}^2 = \sigma_0^2 + \left[\frac{f_r^{\rm rel}(Z+1, A, Q_{\rm med})}{\ln 10}\max(\sigma_Q, \sigma_{Q,\text{mod}})\right]^2 + \sigma_{\rm EDF}^2,$$
   using zero experimental $Q_\beta$ inputs at prediction time and zero hand-set terms. The exact tabulated column **`90% PI (validated, s)`** is now the exact interval validated out-of-sample by Protocols A, B, and C.
2. **Separated and explicitly labeled the unvalidated beyond-QRPA sensitivity scenario:** Moved the QVC-shifted estimate ($T_{1/2}^{\rm QVC*} = 10^{\log_{10} T_{1/2}^{\rm EDF} - 0.29}$, $\text{FF}_{\rm QVC*} = \text{FF}_{\rm EDF} - 13.8\text{ pp}$) and asymmetric heuristic envelope (appending the non-empirical $0.15$ and $0.18\text{ dex}$ sensitivity widths on the fast side) into separate starred columns explicitly labeled as **unvalidated model-based heuristic sensitivity estimates**, not empirically calibrated 90% confidence intervals.
3. **Dropped the circular "RQTBA inside the 90% CI" validation claim and assertion everywhere** (`SOLUTION.md` and `verify.py`). Replaced with an honest, non-circular comparison of the **unshifted validated 3-EDF 90% PI** against direct $N=184$ RQTBA values (`2403.17115`), showing that $1/3$ ($^{276}\text{U}$) falls near the lower edge while $2/3$ ($^{278}\text{Pu}$: $-12.1\%$, $^{280}\text{Cm}$: $-41.6\%$) lie below the QRPA-calibrated lower 90% bound—demonstrating non-circularly the systematic effect of unmodeled beyond-mean-field correlations, while D3C\* remains $3.8\times\text{–}185\times$ below the validated lower 90% bound ($5.0\times\text{–}185\times$ at $N=184$).

### Old vs New Numbers (UQ Fit, Out-of-Sample Coverage, and $N=184$ Waiting Points)

| Metric | Previous Submission (#14984) | Revised Submission (Unified Validated Model) |
|---|---|---|
| UQ inputs & spread estimator | `mad3` + `fr_exact(Q_exp)` in Sec. 6 vs `std3` + `fr_exact(Q_med)` + `max(sq, sQ_mod)` + `-0.29` + `0.15/0.18` in Table (mismatched!) | **Identical formula in Sec. 6 and Table:** `std3` + `fr_exact(Q_med)` + `max(sQ, sQ_mod)` + calibrated `s0`, zero hand-set terms |
| Full-sample fit ($n=66$) | $b_0=-0.034$, $\sigma_0 \approx 0$, $\sigma_Q=1.056\text{ MeV}$ | **$b_0=-0.008\text{ dex}$, $\sigma_0=0.187\text{ dex}$, $\sigma_Q=0.540\text{ MeV}$** (excl. $^{216,217}\text{Bi}$, $n=64$: $-0.011, 0.189, 0.538$) |
| Protocol A (LOO-$Z$, $n=66$) | 90% cov $= 92.4\%$, 95% cov $= 93.9\%$ (for Sec. 6 formula only) | **Exact tabulated PI:** 90% cov $= \mathbf{89.4\%}$ ($59/66$), 95% cov $= \mathbf{92.4\%}$ |
| Protocol B (Low-$Q \to$ High-$Q$, $n=35$) | RMS $= 0.428\text{ dex}$, 90% cov $= 91.4\%$ (for Sec. 6 formula only) | **Exact tabulated PI:** RMS $= \mathbf{0.448\text{ dex}}$, 90% cov $= \mathbf{88.6\%}$, 95% cov $= \mathbf{91.4\%}$ ($Q_{\rm med}$ split $n=33$: 90% cov $= \mathbf{87.9\%}$) |
| Protocol C (Blind 2020$\to$2026, $n=7$) | RMS $= 0.504\text{ dex}$, $1\sigma=85.7\%$, 95%$=100.0\%$ | **Exact tabulated PI:** RMS $= \mathbf{0.504\text{ dex}}$, $1\sigma/\text{90\%}/\text{95\%} = \mathbf{100.0\%}$ ($7/7$) |
| $^{276}\text{U}$ ($N=184$, $T_{\rm RQTBA}=0.0392\text{ s}$) | Unvalidated shifted CI $[0.0147, 0.2760]\text{ s}$ (circularly asserted RQTBA inside) | **Validated 90% PI:** **$[0.0347, 0.3363]\text{ s}$** (RQTBA inside lower edge); separate unvalidated heuristic env.\*: $[0.0129, 0.3363]\text{ s}$ |
| $^{278}\text{Pu}$ ($N=184$, $T_{\rm RQTBA}=0.0745\text{ s}$) | Unvalidated shifted CI $[0.0326, 0.6957]\text{ s}$ (circularly asserted RQTBA inside) | **Validated 90% PI:** **$[0.0847, 0.7549]\text{ s}$** (RQTBA $-12.1\%$ below QRPA lower bound); separate unvalidated heuristic env.\*: $[0.0311, 0.7549]\text{ s}$ |
| $^{280}\text{Cm}$ ($N=184$, $T_{\rm RQTBA}=0.1120\text{ s}$) | Unvalidated shifted CI $[0.0692, 1.7449]\text{ s}$ (circularly asserted RQTBA inside) | **Validated 90% PI:** **$[0.1917, 1.7357]\text{ s}$** (RQTBA $-41.6\%$ below QRPA lower bound); separate unvalidated heuristic env.\*: $[0.0705, 1.7357]\text{ s}$ |
