# Summary of Revisions Addressing Issue #12765 Reviewer Requests (PC-2461 / PC-002461)

This revision directly and completely addresses all three numbered reviewer requests on GitHub Issue `#12765`, updating `SOLUTION.md`, `verify.py`, and `ringdown_data.npz`, and adding the complete preprocessing and dataset-generation pipeline (`full_bms_preprocess.py`, `build_submission_dataset.py`).

---

## Reviewer Request 1: Credit Mitman et al. (`arXiv:2503.09678`, Appendix B), Reframe `SXS:BBH:2423` $n=4$, and Separate Published vs. New Results

### What changed
1. **Explicit credit to Mitman et al. (`arXiv:2503.09678v2`):**
   - Credited **Appendix B (`Fig. 12`)** of Mitman *et al.* (*Probing the ringdown perturbation in binary black hole coalescences with an improved quasi-normal mode extraction algorithm*, `arXiv:2503.09678v2`), who already ran their `VarPro` reverse-search algorithm (`qnmfinder`, tolerance $\sigma^{\max} = 0.20$ over decay windows $\Delta t_{\rm QNM} = \max(-\ln(100)/\mathrm{Im}[\omega], 4M)$ without mode dropping) on the $(2,\pm 2)$ modes of `SXS:BBH:2423` and recovered $(2,2,n\le 4,+)$, $(3,2,0,+)$, and $[(2,-2,0,+),(4,4,0,+)]$.
   - Also credited **Sec. III.B** (analysis of the public EXT-CCE $q=4$ precessing binary `bbh_q4_precessing` over $S^2$ at $\sigma^{\max}=0.20$, extracting $(2,2,0,-)$ and $(2,2,1,+)$) and **Sec. III.C** (~400 non-precessing CCE simulations) of Mitman *et al.* (`arXiv:2503.09678v2`).
2. **Reframing and withdrawal of `SXS:BBH:2423` $n=4$:**
   - Removed all claims that `SXS:BBH:2423` $n=4$ is a "new recovery." Presented `SXS:BBH:2423` explicitly as a **re-analysis and falsification audit** of Giesler *et al.* (`2411.11269`) and Mitman *et al.* (`2503.09678`, Appendix B) under a stricter numerical-error-tied + shifted-frequency rejection protocol. Under this criterion (see Request 2 below), `SXS:BBH:2423` $n=4$ is **withdrawn** (verified ceiling: $n_{\max} = 3$).
3. **Removed overstatement and separated published vs. genuinely new results:**
   - Removed the statement claiming the overtone work is "untouched by both the 2025–2026 literature and accepted submission `#9936`."
   - Added an explicit comparison separating prior literature (`2411.11269`, `2503.09678`, `2502.15921`, `2510.13954`, `#9936`) from the genuinely new contributions of this work: (i) exact closed-form Hardy-space Blaschke-product identifiability Theorems 1–5, (ii) colored-noise numerical-error-tied stability gating + $\pm 10\%$ shifted-frequency falsification across all 14 binaries, (iii) diagnosis of the $t > 110M$ CCE boundary reflection on `SXS:BBH:2420` (yielding zero-floor $3\sigma_{\rm num}^{\rm corr}$ recovery of $n=1,2$), (iv) the open 10-parameter BMS preprocessing pipeline, exact `#9936` Wigner-$D$ sign-bug proof, and BMS ablations, (v) the superkick $+10.00M$ hemispheric clock-shift law ($e^{10.00/\tau_1}=13.440\times$), and (vi) the multi-resolution SXS v3 ultra-high-spin (`SXS:BBH:0178`) and 6-binary iso-$\chi_f$ eccentricity ladder ($e=0.181\to 0.799$).
4. **Exact arXiv metadata audit in `## Sources`:**
   - Verified every cited title and author list directly against the arXiv API, correcting paraphrased or mismatched titles from v1 (including `arXiv:2601.05734` *A nonlinear voice from GW250114 ringdown*, `arXiv:2604.00972` *Nonlinearities in Gravity: Gravitational Wave Ringdown*, `arXiv:2503.09678`, `arXiv:2502.15921`, `arXiv:2510.11783`, `arXiv:2510.13954`, `arXiv:2406.17018`, `arXiv:2402.02819`, `arXiv:2610.20547`, and `arXiv:2612.07949`).

---

## Reviewer Request 2: Numerical-Error-Tied Overtone Criterion, Shifted-Frequency Falsification, and Withdrawal of `SXS:BBH:2423` $n=4$ & `SXS:BBH:2420` $n=3$

### Reproduction of reviewer's finding on v1's ungrounded 10% gate
Running v1's fractional-only 10% gate (`find_complex_plateau(..., tol_frac=0.10)`) while shifting only the target overtone's damping rate by $-10\%$ ($\mathrm{Im}\,\omega_n \to 0.90\,\mathrm{Im}\,\omega_n$) directly reproduces the reviewer's counterexample inside `verify.py`:
- `SXS:BBH:2423` $n=4$ (`im-10%`): passes ungrounded `flat10` at **`N = [9, 10]`** (matching the exact Kerr orders!).
- `SXS:BBH:2420` $n=3$ (`im-10%`, `t_end=150M`): passes ungrounded `flat10` at **`N = [5, 6, 7, 8, 9, 10]`** (6 orders—more than exact Kerr's `N = [8, 9, 10]`!).

### New numerical-error-tied criterion (`strict3sig_err` and `err_hyb05`)
1. **Correlated late-time noise covariance propagation:** Signal-free late-time News (`p2_*_n22_late`, $N_{\rm late}=321$ samples at $\Delta t = 0.1M$) is strongly time-correlated rather than white: normalized autocorrelation $|\rho(0.1M)| = 0.987$ (`2423`) / $0.996$ (`2420`) and $|\rho(1.0M)| = 0.530$ (`2423`) / $0.844$ (`2420`), enhancing the prograde in-band ($[-1.0, -0.4]\,M^{-1}$) noise PSD by **$28.6\times$** (`2423`) and **$13.6\times$** (`2420`) over white noise. We compute the exact Hann-windowed Parseval stationary PSD $S_{\rm noise}(\omega_k)$ and propagate it through the exact SVD least-squares estimator rows $L_n(t_0)$ to obtain the numerical standard error $\sigma_{\rm num}^{\rm corr}(\hat{C}_{22n}; t_0)$.
2. **Goodness-of-fit floor & SNR cap:** Every passing window $[t_{\min}, t_{\max}]$ of duration $\ge \max(2M, 2\tau_n)$ must simultaneously satisfy:
   - Residual consistency with the numerical floor: $\mathrm{RMS}_{\rm res}(t_0) \le 2\,\sigma_{\rm floor}$ (where $\sigma_{\rm floor} = \max(\sigma_{\rm late}, \sigma_{\rm mid}[25,95M])$, equal to $3.131\times 10^{-8}$ on `2423` and $7.355\times 10^{-9}$ on `2420`),
   - Propagated numerical uncertainty cap: $\sigma_{\rm num}^{\rm corr}(t_0) \le 0.10\,|\bar{C}|$,
   - Simultaneous start-time constancy and $N\to N+1$ invariance under:
     - **`strict3sig_err`** (zero arbitrary fractional floor): $\mathrm{tol}(t_0) = 3\,\sigma_{\rm num}^{\rm corr}(t_0)$,
     - **`err_hyb05`**: $\mathrm{tol}(t_0) = \max\big(2\,\sigma_{\rm num}^{\rm corr}(t_0),\, 0.05\,|\bar{C}|\big)$.
3. **Diagnosis of $t > 110M$ CCE boundary reflection on `SXS:BBH:2420`:** Fitting `2420` to `t_end=150M` included a late boundary artifact (`RMS = 8.65e-8`, `mm(8M, N=9) = 1.69e-12`). Truncating to the clean pre-reflection window `t_end=100M` reduces the $N=9, t_0=8M$ mismatch **$380\times$** to **`4.44e-15`** (`RMS = 5.66e-9 < sigma_late = 7.35e-9`).

### Before / After Summary Table (Pillar II & Pillar III/IV Falsification)

| Binary / Mode | v1 Claim (Ungrounded `flat10` / `hyb10`) | Revised Result (`strict3sig_err` / `err_hyb05` / `hyb05`) | $\pm 10\%$ Shifted-Freq. Leaks | Status |
|---|---|---|---|---|
| `SXS:BBH:2423` $n=1$ | PASS (`5%`, $N{=}2\text{–}10$) | **PASS `strict3sig_err`** ($N{=}7\text{–}10$) & **`err_hyb05`** ($N{=}2\text{–}10$, $t_{\min}=5.0M$) | **0/16** (`strict3sig` & `err_hyb05`) | **Confirmed** |
| `SXS:BBH:2423` $n=2$ | PASS (`5%`, $N{=}4\text{–}10$) | **PASS `err_hyb05`** ($N{=}4\text{–}10$, $t_{\min}=5.0M$, $\sigma_{\rm num}^{\rm corr}\le 1.25\%$) | **0/16** (`strict3sig` & `err_hyb05`) | **Confirmed** |
| `SXS:BBH:2423` $n=3$ | PASS (`5%`, $N{=}8\text{–}10$) | **PASS `err_hyb05`** ($N{=}9,10$, $t_{\min}=6.5, 5.0M$, $\|C\|=361.9\text{–}363.1$, $\sigma_{\rm num}^{\rm corr}\le 0.76\%$) | **0/16** (`strict3sig` & `err_hyb05`) | **Confirmed** |
| **`SXS:BBH:2423` $n=4$** | PASS (`flat10`, $N{=}9,10$) | **FAIL both `strict3sig_err` & `err_hyb05`** (drift $5.4\%\text{–}6.9\%$ [$52\times\text{–}90\times$] & $N{\to}N{+}1$ jump $9.2\%\text{–}9.5\%$ [$84\times\text{–}123\times$] above $\sigma_{\rm num}^{\rm corr}=0.08\%\text{–}1.28\%$) | **0/16** (v1 `flat10` leaked `im-10%` at $N{=}9,10$) | **WITHDRAWN** ($n_{\max}=3$) |
| `SXS:BBH:2420` $n=1$ | PASS (`5%`, $N{=}1\text{–}10$) | **PASS `strict3sig_err`** ($N{=}1\text{–}10$, $1.0M$) & **`err_hyb05`** ($N{=}1\text{–}10$, $0.5M$) | **0/16** (`strict3sig` & `err_hyb05`) | **Confirmed** |
| `SXS:BBH:2420` $n=2$ | PASS (`5%`, $N{=}5\text{–}10$) | **PASS `strict3sig_err`** ($N{=}5\text{–}10$, $1.5M$) & **`err_hyb05`** ($N{=}5\text{–}10$, $0.5M$) | **0/16** (`strict3sig` & `err_hyb05`) | **Confirmed** |
| **`SXS:BBH:2420` $n=3$** | PASS (`flat10`, $N{=}8\text{–}10$) | **FAIL both `strict3sig_err` & `err_hyb05`** (early $\mathrm{RMS}_{\rm res}>2\sigma_{\rm floor}$ at $t_0\le 2M$; $\sigma_{\rm num}^{\rm corr}$ exceeds $10\%$ by $t_0=5\text{–}6M$ before $2\tau_3=3.33M$ completes) | **0/16** (v1 `flat10` leaked `im-10%` at $N{=}5\text{–}10$) | **WITHDRAWN** ($n_{\max}=2$) |
| Pillar III primary modes (`q4_prec` ret0, `q1_prec` $n=1$, `q4_anti` $n=1$, `q1_sk` $n=1$, `q1_al` $n=2$) | `hyb10` / `strict2x` | **PASS `hyb05`** (and `strict2x` on `q1_prec`, `q4_anti`, `q1_sk`, `q1_al`) | **0/4** each under `hyb05` | **Confirmed** (`q4_anti n=2` demoted to provisional `hyb10`-only) |
| Pillar IV (`0178` $n=1$, `2527` $n=1$) | `hyb10` | **PASS `hyb05` & `strict2x`** | **0/4** each under `hyb05` & `strict2x` | **Confirmed** (`0178 n=2` demoted to provisional `hyb10`-only; `hyb10` leaks `im+10%`) |

---

## Reviewer Request 3: Open Preprocessing Pipeline (`full_bms_preprocess.py`, `build_submission_dataset.py`), `#9936` Wigner-$D$ Audit, Rebuilt `ringdown_data.npz`, and `1e-9` Assertion Fix

### 1. Published end-to-end preprocessing & dataset-building code
- Added [`full_bms_preprocess.py`](./full_bms_preprocess.py) and [`build_submission_dataset.py`](./build_submission_dataset.py) directly to the submission package.
- Re-downloaded all 34 public CaltechDATA HDF5 files (5 multi-`Lev`/multi-radius CCE binaries from `10.22002/D1.20236`, 4 fields each: `rhOverM`, `r2News`, `r3Psi2OverM`, `r4Psi1OverM2`; plus 7 multi-`Lev` SXS v3.0.0 binaries `Strain_N2.h5`), verified **34/34 exact SHA-256 checksum matches**, and regenerated [`ringdown_data.npz`](./ringdown_data.npz) (`110` arrays, `2.84 MB`, SHA-256 `4c5327d4d30fd746ccb623337fe52b2c2d03c5824ab45a2554b0cab0c5876563`) from scratch.
- *Zenodo disclosure:* `build_submission_dataset.py` includes complete Zenodo HDF5 reading (`read_zenodo_superrest_h22`, supporting both `Y_l2_m2.dat` and RPXMB) for `10.5281/zenodo.15086488` (`SXS_BBH_2423_rhOverM_BondiCce_R0219_superrest_mass_aspect_contribution.h5`, `SXS_BBH_2420_rhOverM_BondiCce_R0207_superrest_mass_aspect_contribution.h5`). Because Zenodo's edge firewall returned HTTP 403/429 rate-limiting from this IP during rebuild, `--pillar2-fallback-npz` preserved the two SHA-256-verified Pillar II arrays while rebuilding all 12 CaltechDATA/SXS v3 binaries completely from raw HDF5.

### 2. Direct proof of the `#9936` Wigner-$D$ sign bug & bonus fix to $\Psi_1$ CoM transformation
- **Exact `#9936` Wigner-$D$ audit (`audit_9936_wigner_d_bug`):** Verified directly on raw `bbh_q4_precessing/Lev5/bondi_cce/rhOverM_BondiCce_R0237.h5` and `r2News_BondiCce_R0237.h5` that `#9936` `bms_preprocess.py` line 102 (`Ra, Rb = w - 1j*z, -y - 1j*x`) flips the sign of the $x$ quaternion component relative to the exact conjugate spinor `Rb = -y + 1j*x`. Hidden on `#9936`'s non-precessing binaries ($\beta=0$), on precessing `bbh_q4_precessing` it produces $\|\dot{h}-N\|/\|N\| = 0.6075$ (**`60.8%`**), whereas our exact quaternion Wigner-$D$ transform (after filtering near-duplicate adaptive CCE timesteps $\Delta t \le 10^{-5}$) achieves **`2.44e-06`** (**`249,035x`** improvement).
- **Exact $\Psi_1$ boost+supertranslation CoM fix (transparent numerical update from v1):** Rebuilding `full_bms_preprocess.py` directly from the raw CCE fields verified on raw CCE data that $d\mathbf{G}/du = +\mathbf{P}_{\rm Bondi}$ to $10^{-6}$ and that the exact coefficient in $\Psi_1' = \Psi_1 e^{i\lambda}/k^3 + c[(u'/k)\eth'\ln k - \eth'\alpha]\Psi_2'$ is **$c = 3/2$**, yielding boost-invariance drift $|\mathbf{G}'(200)-\mathbf{G}'(150)| = 2.6\times 10^{-9}\text{–}1.14\times 10^{-6}$ and iterated post-BMS $|\mathbf{G}'_{\rm after}| = 3.4\times 10^{-18}\text{–}2.8\times 10^{-17}$ across all 5 CCE binaries. Fixing an inaccurate boost-time coefficient in v1's unpublished script updated the merger-centered CoM offsets and `nocom`/`ah1` ablations honestly:
  - `|dx_CoM|`: `q4_prec` $0.0677M \to \mathbf{0.00671M}$; `q1_prec` $0.2809M \to \mathbf{0.03318M}$; `q4_anti` $0.0286M \to \mathbf{0.01010M}$; `q1_sk` $0.5834M \to \mathbf{0.07544M}$; `q1_al` $0.0001M \to \mathbf{0.00006M}$.
  - Spin-tilt (`notilt`) ablations remain massive and decisive (`q4_prec`: `66.13x` mismatch degradation, $402\%/1432\%$ $C_{221}$ bias at $10/20M$; `q1_prec`: $13.31\%/32.38\%/65.86\%$ at $10/15/20M$), while true physical `nocom` biases on stable $n=1$ modes drop to sub-percent ($0.05\%\text{–}0.57\%$ on `q1_prec`, $0.11\%\text{–}0.29\%$ on `q1_sk`) and `ah1` gives $0.43\%\text{–}2.35\%$ (`q1_prec`) and $0.18\%\text{–}0.74\%$ (`q1_sk`), establishing the true BMS error hierarchy: **spin-axis tilt $\gg$ single-step boost (`ah1`) $>$ merger-centered CoM (`nocom`)**.
  - On `bbh_q1_superkick`, the exact hemispheric peak-time shift is **`+10.00M`** (`|h_{l=2}|` vs `|h22|`, `|h_{2,-2}|` at `+12.90M`, `|N_{l=2}|` at `+16.00M`), with exact exponential shift factor $e^{10.00/\tau_1} = \mathbf{13.440}$ (vs v1's $+10.40M / 14.912$).
  - On Pillar IV SXS v3 extrapolated waveforms, subtracting the late-time static DC offset on $[u_0+140, u_0+175]M$ before cubic-spline peak-finding places $t=0$ within $\pm 0.0007M$ of $\max|h_{22}|$ on every `Lev`, yielding `|C220|` $+5.09\%$ ($0.9739\to 1.0235$) and `|C221|` $+12.09\%$ ($4.110\to 4.607$) across $e = 0.181\to 0.799$.

### 3. Diagnosis and fix of the `1e-9` assertion in `verify.py` (which failed at `1.14e-9`)
- **Root cause:** Line 538 of v1's `verify.py` checked `rel_thm4 < 1e-9` against `c_inv = np.linalg.solve(G, b_vec)` on the unnormalized $6\times 6$ Cauchy-Gram matrix `G`, whose 2-norm condition number is $\kappa_2(G) = \mathbf{1.202 \times 10^{7}}$. Standard backward-stable IEEE-754 LU roundoff has expected relative error $\sim \kappa_2(G)\epsilon_{\rm mach} = \mathbf{2.67 \times 10^{-9}}$, so BLAS/LAPACK instruction ordering easily varies between $3.86\times 10^{-10}$ (our previous host) and $1.14\times 10^{-9}$ (reviewer's host).
- **Fix in `verify.py`:**
  1. Added a **condition-number-free direct linear residual test** $\|G\,c_{\rm thm} - b\|_2 / \|b\|_2 = \mathbf{7.561 \times 10^{-16}} < 10^{-13}$, directly verifying Theorem 4 to machine precision independent of LU conditioning.
  2. Replaced the unnormalized `G` comparison with the column-normalized system $\tilde{G}$ ($\kappa_2(\tilde{G}) = \mathbf{4.851 \times 10^6}$, relative diff **`5.867e-10`**) checked against the mathematically justified IEEE-754 bound `50 * cond(Gt) * eps_mach` ($\approx 5.39 \times 10^{-8}$).
  3. Also updated Schwarzschild $n=6, 7$ reference values in Part 0 from rounded 10-digit values to published 16-digit Berti *et al.* `s2l2.dat`, reducing Part 0 max error across $n=0\dots 7$ from $6.14\times 10^{-10}$ to **`1.762e-15`**.
  4. Optimized `fit_sweep_batch` via uniform-grid exponential reuse and thin-QR + small-$R$ SVD (mathematically identical to $10^{-15}$), achieving an offline verification runtime of **~2–3 minutes** (well under 5 minutes) using only Python 3 stdlib, `numpy`, and `scipy`.
