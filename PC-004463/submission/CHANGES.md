# Changes in Revision of PC-004463 (Issue #14954)

This document summarizes every change made in response to the two reviewer requests on Physics Commons Issue `#14954`. Because the raw per-configuration files from the earlier submission were not shipped in the previous submission archive, we built and ran a complete, deterministic, seed-tracked production campaign from scratch (`production_sim.py`), archived all per-configuration data in compressed `.npz` format (`data/`), replaced the opaque base64 summary bundle in `verify.py` with direct per-configuration computation (`analyze_gaps.py`) plus live bit-for-bit seed replay, and updated `SOLUTION.md` so that every count, exponent, uncertainty, force exponent, and IPR value matches the shipped data and `verify.py` output verbatim.

---

## Response to Reviewer Request 1: Reconcile Control-Ensemble and Total Packing Counts

> **Reviewer Request 1:** *Please reconcile the control-ensemble counts in Result item 5: the write-up gives 1,991 (10%), 1,985 (30%) and 3,082 (bidisperse) packings and a total of 20,284, but the data embedded in `submission/verify.py`, from which the quoted exponents are computed, has `n_ok` sums of 2,191, 2,185 and 2,093, giving a total of 19,695 with the 13,226 primary packings. Correct the numbers or supply the data that yields them.*

### How it was addressed
- **Root cause eliminated:** The previous submission reported inconsistent manually copied counts in `SOLUTION.md` (`1,991 / 1,985 / 3,082`, total `20,284`) versus the embedded summary dictionary in `verify.py` (`2,191 / 2,185 / 2,093`, total `19,695`). We eliminated all hardcoded summary counts by generating a fresh, fully archived 4-ensemble campaign and having `analyze_gaps.py` / `verify.py` sum `n_ok` and `n_tot` directly from the 19 shipped per-configuration `.npz` files in `data/` (with SHA-256 verification against `data/manifest.json`).
- **Reconciled counts (100% identical across `SOLUTION.md`, `CHANGES.md`, `verify.py` output, `data/manifest.json`, and the 19 `data/*.npz` files):**

| Ensemble | System sizes | Previous `SOLUTION.md` | Previous `verify.py` bundle | **Revised campaign (`n_ok / n_tot`, shipped in `data/*.npz`)** |
|---|---|---:|---:|---:|
| Primary 20% log-normal | $N \in \{32,64,128,256,512,1024,2048\}$ | 13,226 | 13,226 | **13,044 / 13,388** (`3954, 3947, 2457, 1534, 754, 311, 87`) |
| Control 10% log-normal | $N \in \{64,128,256,512\}$ | 1,991 *(mismatched)* | 2,191 | **2,129 / 2,200** (`979, 579, 378, 193`) |
| Control 30% log-normal | $N \in \{64,128,256,512\}$ | 1,985 *(mismatched)* | 2,185 | **2,140 / 2,200** (`988, 585, 384, 183`) |
| Control 50:50 bidisperse 1.4:1 | $N \in \{64,128,256,512\}$ | 3,082 *(mismatched)* | 2,093 | **2,079 / 2,200** (`977, 574, 362, 166`) |
| **Grand Total** | All 4 ensembles (19 datasets) | **20,284** *(mismatched)* | **19,695** | **19,392 / 19,988** (`13,044 + 2,129 + 2,140 + 2,079 = 19,392`) |

- **Files/sections updated:** `SOLUTION.md` (`## Result` intro, item 2, item 5; `## Verification` summary and verbatim output; `## Comparison with known results`), `data/manifest.json`, and `verify.py`.

---

## Response to Reviewer Request 2: Ship Production Simulation & Analysis Code, Seeds, Per-Configuration Data, and Code/Output for Derivation §4 (Forces & IPR)

> **Reviewer Request 2:** *Please add the production simulation and analysis code, seeds and per-configuration gap data that generate the summaries embedded in `verify.py`, since `verify.py` simulates only $N=32$ and $64$ and Part 3 reads precomputed values. Please also include the code and output behind the inverse-participation-ratio and force-exponent values in Derivation section 4, or remove those statements.*

### How it was addressed
1. **Added complete standalone production simulation code (`production_sim.py`):**
   - Clean, deterministic, seed-tracked 2D over-compressed ($\phi_0 = 1.02$) harmonic FIRE 2.0 + sparse $(2N_s - 1)\times(2N_s - 1)$ Newton-Raphson $p = 0^+$ isostatic solver with recursive half-plane rattler stripping.
   - Explicit deterministic seed table (`CAMPAIGN_SPEC`) covering all 19 datasets: primary `lognormal20` (`seed_base = 1e6..7e6`), `lognormal10` (`11e6..14e6`), `lognormal30` (`21e6..24e6`), and `bidisperse14` (`31e6..34e6`).
   - Supports both pure-NumPy/SciPy (`backend="numpy"`, default for $N \le 64$, zero `numba` dependency) and $O(N)$ cell-list `numba` (`backend="numba"`, default for $N \ge 128$, mathematically identical physics).
2. **Added complete standalone analysis and PDF-calibration code (`analyze_gaps.py`, `extract_charbonneau_curves.py`):**
   - `analyze_gaps.py` (Python 3 stdlib + `numpy` + `scipy` ONLY) loads all 19 per-configuration `.npz` archives, checks SHA-256 digests against `data/manifest.json` and per-configuration structural invariants (`max_cerr < 1e-13`, `max_fberr < 1e-9`, `min_f > 0`, `h_(1) > 0`, histogram conservation, `n_fe + n_fl == 2*Ns - 1`), and recomputes every summary statistic, 20-block jackknife CDF standard error, 4,000-resample bootstrap uncertainty, WLS exponent, global collapse $\chi^2$/BIC, rolling-window drift, internal extrapolation, Charbonneau Fig. 4(a) zero-shot OOS RMS, 4-ensemble universality check, 3D control, contact-force exponents, and contact-opening floppy-mode IPR scaling directly from per-configuration arrays.
   - `extract_charbonneau_curves.py` (stdlib + `numpy`) documents and reproduces the vector-path extraction and tick-mark calibration of `data/charbonneau_curves.json` from the arXiv:2011.10899v3 PDF figures (matching Issue `#12064`'s baseline RMS values `0.085911`, `0.017274`, and `0.015650` dex to all 6 decimal places).
3. **Shipped all seeds and per-configuration data (`data/`, `7.11 MiB` across 19 `.npz` files, plus `manifest.json` and `charbonneau_curves.json`, `7.19 MiB` total):**
   - Every `.npz` file stores `seeds_all`, `ok_mask`, `seed_ok`, `Ns`, `n_buck`, `phi_J`, `max_cerr`, `max_fberr`, `min_f`, `n_gaps_ss`, `n_gaps_bulk`, `n_gaps_buck`, the 10 smallest gaps `h_top_ss`, 5 smallest bulk/buckler gaps `h_top_bulk` & `h_top_buck`, and lossless `uint16` per-configuration 0.025-dex gap histograms `hist_ss` (361 bins on $\log_{10} h \in [-9, 0]$ plus underflow); the 7 primary `.npz` files additionally store `hist_bulk`, `hist_buck`, per-configuration 0.05-dex force histograms `hist_fe` and `hist_fl` (162 bins on $\log_{10} f \in [-7, 1]$), and per-configuration contact-opening floppy-mode IPR and median displacement diagnostics.
   - Removed `_EMBEDDED_DATA_B64` completely from `verify.py`: Part 2 now replays 45 actual archived seeds (`25` at primary $N=32$, `15` at primary $N=64$, `5` at bidisperse $N=64$) in pure NumPy+SciPy and asserts **0.0e+00 bit-for-bit agreement** in $\phi_J$, $N_s$, $n_{\mathrm{buck}}$, $h_{(1)}\dots h_{(10)}$, gap/force histograms, and IPR against the shipped `.npz` files (plus 4 live pure-NumPy $N=128$ packings); Part 3 computes every statistic directly from `data/*.npz` via `analyze_gaps.py`.
4. **Added full code, per-configuration data, and verified output for Derivation §4 (force exponents and contact-opening floppy-mode IPR):**
   - Implemented contact-force histogramming (`f_e` vs. `f_l`) and contact-opening floppy-mode solves $J\mathbf{w}^{(e)} = \mathbf{e}_e$ (using the factorized sparse LU of $J = [\mathcal{S} \mid -\boldsymbol{\sigma}]$ for up to 32 strided extended contacts and 32 all-type contacts per configuration across all $13{,}044$ primary packings from $N=32$ to $N=2048$) directly in `production_sim.py`, analyzed in `analyze_gaps.py` (Parts 3h–3i), and asserted in `verify.py`.

---

## Old vs. New Numerical Comparison (All Key Observables)

| Observable | Previous Submission (opaque embedded bundle) | **Revised Submission (recomputed live from shipped `data/*.npz`)** |
|---|---:|---:|
| Total machine-precision isostatic packings (Primary + 3 Controls) | 20,284 *(text)* / 19,695 *(bundle)* | **19,392** (`13,044 + 2,129 + 2,140 + 2,079`) |
| $\gamma_{\mathrm{eff}}$ from $\mathrm{gmean}(h_{(1)})$ ($N=32\text{--}2048$) | $0.3535 \pm 0.0050$ ($+13.1\sigma$) | **$0.3560 \pm 0.0051$** ($+12.3\sigma$, $\chi^2/5 = 2.50$) |
| $\gamma_{\mathrm{eff}}$ from $\mathrm{med}(h_{(1)})$ ($N=32\text{--}2048$) | $0.3559 \pm 0.0051$ ($+12.3\sigma$) | **$0.3556 \pm 0.0057$** ($+11.1\sigma$, $\chi^2/5 = 4.43$) |
| $\gamma_{\mathrm{eff}}$ from $\mathrm{gmean}(h_{(5)})$ ($N=32\text{--}2048$) | $0.3616 \pm 0.0020$ ($+27.9\sigma$) | **$0.3605 \pm 0.0020$** ($+27.9\sigma$, $\chi^2/5 = 6.21$) |
| $\gamma_{\mathrm{eff}}$ from $g_0(N)$ ($N=32\text{--}2048$) | $0.3532 \pm 0.0051$ ($-12.8\sigma$) | **$0.3533 \pm 0.0057$** ($-11.4\sigma$, $\chi^2/5 = 4.57$) |
| Bulk ($z\ge 4$) vs. buckler ($z=3$) $\gamma_{\mathrm{eff}}$ | $0.3806 \pm 0.0052$ vs. $0.3483 \pm 0.0051$ ($+4.42\sigma$) | **$0.3846 \pm 0.0054$** vs. **$0.3494 \pm 0.0052$** (**$+4.68\sigma$**) |
| Direct PDF $\gamma_{\mathrm{PDF}}$ ($N=512, 1024, 2048$) | $0.3699, 0.3695, 0.3635$ | **$0.3743 \pm 0.0051$, $0.3651 \pm 0.0041$, $0.3706 \pm 0.0049$** |
| Global M4 CDF collapse ($N=32\text{--}2048$) | $\gamma_{\mathrm{eff}} = 0.3557$, $\chi^2/\mathrm{dof} = 447.6/262 = 1.71$ | **$\gamma_{\mathrm{eff}} = 0.3573$, $\chi^2/\mathrm{dof} = 438.6/262 = 1.67$** |
| Global model $\Delta\mathrm{BIC}$ vs. M4 (M1 / M3 / M2) | $+287.6$ / $+2803.3$ / $+3572.6$ | **$+270.9$ / $+2875.6$ / $+3620.0$** |
| Rolling-window $\xi_{\mathrm{Eq12}}$ ($[32..128] \to [512..2048]$) | $-1.393 \to -1.827 \to -1.962 \to -2.307 \to -2.890$ | **$-1.253 \to -1.809 \to -2.097 \to -2.004 \to -2.804$** |
| Zero-shot OOS on Charb Fig. 4(a) $[0.5, 2]$ | $0.007537\;\mathrm{dex}$ ($2.29\times$ below Eq. (12)) | **$0.007550\;\mathrm{dex}$** ($2.29\times$ below Eq. (12), $2.07\times$ below `#12064`) |
| Internal extrap ($32\text{--}512 \to 1024, 2048$) $\chi^2/n$ | $1.57$ (M4) vs. $4.60$ (M1), $21.28$ (M3), $27.55$ (M2) | **$2.11$ (M4)** vs. $4.77$ (M1), $25.63$ (M3), $27.89$ (M2) |
| 10% / 30% / bidisperse $\gamma_{\mathrm{eff}}(h_{(5)})$ | $0.3522$ / $0.3432$ / $0.3641$ (81 deg. kisses) | **$0.3493 \pm 0.0069$ / $0.3536 \pm 0.0068$ / $0.3777 \pm 0.0073$** (91 deg. kisses) |
| Extended forces $1+\theta_e$ ($N=256\text{--}2048$) | $\approx 1.42$ at $N=1024$ *(no shipped code/output)* | **$1.4251, 1.4079, 1.4310, 1.4345$** (verified in `verify.py` Part 3h) |
| Localized forces $\theta_\ell$ ($N=256\text{--}2048$) | $\approx 0.17\text{--}0.18$ *(no shipped code/output)* | **$0.213, 0.248, 0.173 \pm 0.013$ ($N=1024$), $0.094 \pm 0.021$ ($N=2048$)** (Part 3h) |
| Floppy-mode $\mathrm{med}(N_s\cdot\mathrm{IPR})$ (ext., $N=32\text{--}2048$) | $2.32 \to 4.15$ ($N=32\text{--}512$, *no shipped code/output*) | **$2.088 \to 2.429 \to 2.827 \to 3.235 \to 3.619 \to 4.065 \to 4.673$** ($+88.2\sigma$, Part 3i) |
| Floppy-mode $\mathrm{med}_i(\lvert u_i\rvert)$ (raw / RMS-norm., $N=32\text{--}2048$) | $0.359 \to 0.249$ ($N=32\text{--}512$, *no shipped code/output*) | **$0.3717 \to 0.2724$** (raw) / **$0.7913 \to 0.6806$** ($\lvert u\rvert/u_{\mathrm{rms}}$) (Part 3i) |

---

## Additional Refinements and Scope Clarifications
- **Tightened wording & honest reporting:**
  - Reported the full $N=256, 512, 1024, 2048$ force-exponent table transparently, explicitly noting both the close agreement of $\theta_\ell(N=1024) = 0.173 \pm 0.013$ with published $\theta_\ell \simeq 0.1746$ and the finite-size/small-sample tail scatter across $N=256, 512, 2048$.
  - Replaced "drifts monotonically" for the rolling-window $\xi_{\mathrm{Eq12}}$ trend with "drifts strongly downward from $-1.253$ to $-2.804$" to accurately reflect the small statistical wiggle between $[128, 256, 512]$ ($-2.097$) and $[256, 512, 1024]$ ($-2.004$).
  - Replaced the previous `## Verification` prose summary with the complete, verbatim stdout of `verify.py` (which passed in **29.93 s** with exit code 0 under `-W error`, and **30.90 s** from `/tmp` with `numba` explicitly blocked).
- **Sources hygiene (`## Sources`):** Retained only sources directly downloaded, opened, and verified in our literature review notes (removed unopened references `arXiv:1902.00630`, `arXiv:2006.09592`, `arXiv:2002.07557`, `arXiv:2508.09284`, and `arXiv:2611.22209`, and added directly opened primary references Wyart 2012 `arXiv:1202.0259` and Lerner, Düring & Wyart 2013 `arXiv:1302.3990`).
