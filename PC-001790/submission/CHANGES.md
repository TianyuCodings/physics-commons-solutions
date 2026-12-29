# Revision Summary for PC-001790 (Addressing Review on Issue #11672)

This document lists each numbered reviewer request from issue #11672 (`revision-1`), the specific changes made to `SOLUTION.md`, `verify.py`, and the new companion script `build_arrays.py`, old vs. new numbers, and remaining limitations stated plainly.

---

## Request 1: Withdraw or weaken the claim that the $\ell \in [1600, 2000)$ excess lies in the true sky rather than a Planck systematic

- **Reviewer's critique:** `HiLLiPoP PR4` gives $A_L = 1.028 \pm 0.083$ in $[1600, 2000)$ (no significant excess, so not all large-area spectra agree), and the correlated `Planck − ACT` errors ($0.12$–$0.14$) are too large to exclude a Planck-only systematic of $\sim 0.17$–$0.20$.
- **How addressed:**
  - **Withdrew** the previous claim that *"all large-area spectra exhibit a consistent excess"* and that *"the $[1600, 2000)$ component of Planck's TT excess resides in the true large-area CMB sky rather than in a Planck instrumental systematic."*
  - Added **Audit 3B4** in `verify.py` computing:
    1. Individual `HiLLiPoP PR4` per-frequency TT $A_L$ values on native $[1600, 2000)$ bins, confirming that `HiLLiPoP` shows no significant excess in any frequency: at the T24 Table A.1 FG/cal baseline, `143×143` $= 0.996 \pm 0.123$ ($-0.04\sigma$), `143×217` $= 1.031 \pm 0.089$ ($+0.35\sigma$), `217×217` $= 1.043 \pm 0.110$ ($+0.39\sigma$), and coadded `HiLLiPoP` $= 1.033 \pm 0.083$ ($+0.40\sigma$; $1.029$ on matched ACT windows). Even at the MAP FG/cal baseline, all three frequencies stay below $1\sigma$ ($1.058$, $1.075$, $1.103$).
    2. Explicit 95% one-sided / two-sided upper limits and pulls for a hypothetical Planck-only systematic $\Delta A_L^{\rm sys} = +0.18$ in $[1600, 2000]$ at $r_{\rm ov}=0.95$:
       - `Plik − ACT`: $+0.038 \pm 0.145$ $\implies$ 95% upper limits $+0.276 / +0.322$; a $+0.18$ Planck-only effect is only $0.98\sigma$ away.
       - `CamSpec − ACT`: $+0.024 \pm 0.132$ $\implies$ 95% upper limits $+0.240 / +0.282$; $+0.18$ is only $1.19\sigma$ away.
       - `HiLLiPoP − ACT`: $-0.050 \pm 0.124$ $\implies$ 95% upper limits $+0.154 / +0.193$; $+0.18$ is $1.86\sigma$ away.
  - Revised `SOLUTION.md` (`Result`, `Which open part`, `Verification`, and `Comparison with known results`) to state plainly that $[1600, 2000)$ is **inconclusive** between a shared sky fluctuation and a $\sim 0.17$–$0.20$ Planck-only effect in `Plik`/`CamSpec`.
- **Old vs. new numbers (tiny $\le 0.005$ shifts reflect rebuilding CAMB fiducial/derivatives cleanly from scratch in `build_arrays.py`):**
  - Native $[1600, 2000)$: `Plik` $1.205 \to 1.207 \pm 0.123$; `CamSpec` $1.164 \to 1.166 \pm 0.095$; `HiLLiPoP` $1.028 \to 1.033 \pm 0.083$; `ACT DR6` $1.183 \to 1.187 \pm 0.111$; `SPT-3G D1` $0.608 \to 0.610 \pm 0.251$.
  - Matched `Planck − ACT` $[1600, 2000]$ ($r_{\rm ov}=0.95$): `Plik` $+0.039 \pm 0.144 \to +0.038 \pm 0.145$; `CamSpec` $+0.024 \pm 0.132 \to +0.024 \pm 0.132$; `HiLLiPoP` $-0.049 \pm 0.123 \to -0.050 \pm 0.124$.

---

## Request 2: Revise the claim that `Plik`, `CamSpec`, and `HiLLiPoP` differences are resolved or cleanly decomposed; test swapping only TE and EE (or state as a hypothesis)

- **Reviewer's critique:** (a) In marginalized TT fits with the same low-$\ell$ EE prior, dropping 100 GHz moves `HiLLiPoP` only from $1.112$ to $1.138$ against `CamSpec`'s $1.224$, leaving most of the gap unexplained; (b) attributing the TTTEEE step to PR4 polarization requires a test swapping only TE and EE (or stating it as a hypothesis).
- **How addressed:**
  1. **Explicit 3×3 `(TT_A + TE+EE_B)` polarization-swap test (`verify.py` Section 2B, using new `hlp_F_TEEE` / `hlp_g_TEEE` built from the full $4872\times 4872$ `HiLLiPoP` covariance):**
     - Constructed the full 3×3 swap matrix combining nuisance-marginalized 7-parameter Fisher/score blocks $\mathbf{F}_7^{TT}(A) + \mathbf{F}_7^{TEEE}(B)$ across `Plik PR3`, `CamSpec PR4`, and `HiLLiPoP PR4` under the same `lowT + SimAll` prior.
     - Calibrated the neglected TT$\times$(TE,EE) cross-covariance on the three diagonal entries ($A = B$, `Full − Indep`): `Plik` $-0.0081$ ($1.1600$ vs. $1.1681$), `CamSpec` $-0.0076$ ($1.0944$ vs. $1.1020$), `HiLLiPoP` $-0.0125$ ($1.0551$ vs. $1.0675$).
     - **Result for `Plik PR3 → CamSpec PR4`:** Swapping **only TE+EE** from `Plik PR3` to `CamSpec PR4` (keeping `Plik` TT fixed) drops $A_L$ from $1.1681 \to 1.1157$ ($\Delta = -0.0524$, **$79\%$** of the $-0.0661$ block-independent step), whereas swapping only TT moves it by only $-0.0039$ ($1.1681 \to 1.1642$). Separate 3-block TE-only vs. EE-only swaps on `Plik` TT ($1.1498$) show EE drives $\sim 80\%$ of the polarization step ($-0.0434$ to `CamSpec` EE; $-0.0404$ to `HiLLiPoP` EE) and TE drives $\sim 20\%$ ($-0.0106$ / $-0.0111$).
     - **Result for `CamSpec PR4 → HiLLiPoP PR4`:** Swapping **only TE+EE** from `CamSpec` to `HiLLiPoP` shifts marginalized $A_L$ *slightly upward* ($+0.0130$ on `CamSpec` TT: $1.1020 \to 1.1150$; $+0.0141$ on `HiLLiPoP` TT: $1.0534 \to 1.0675$), whereas swapping **only TT** from `CamSpec` to `HiLLiPoP` produces a $-0.0486$ drop (on `CamSpec` TE+EE) or $-0.0475$ drop (on `HiLLiPoP` TE+EE).
     - **Limitation stated plainly:** Cross-pipeline TT$\times$(TE,EE) cross-covariances are not provided by public likelihood releases and are therefore set to zero in the off-diagonal swap cells (with the diagonal calibration of $-0.008$ to $-0.013$ explicitly reported).
  2. **Honest accounting of the unexplained `CamSpec PR4` TT vs. `HiLLiPoP PR4` TT gap (`verify.py` Section 2C):**
     - **Withdrew** the previous overstatement that the pipeline cascade *"decomposes cleanly"* and that dropping 100 GHz *"closely approaches"* `CamSpec PR4` TT.
     - Explicitly report both fixed-cosmology and marginalized gaps under identical `lowT + SimAll`:
       - **Marginalized TT:** `CamSpec` $1.2241 \pm 0.0919$ vs. `HiLLiPoP` $1.1098 \pm 0.0798$ (gap $+0.1143$); removing 100 GHz moves `HiLLiPoP` only to $1.1354 \pm 0.0827$ ($+0.0256$, **$22.4\%$**), leaving **$+0.0888$ ($77.6\%$) unexplained**.
       - **Fixed cosmology:** `CamSpec` $1.1063 \pm 0.0522$ vs. `HiLLiPoP` $1.0580 \pm 0.0526$ (gap $+0.0483$); removing 100 GHz moves `HiLLiPoP` to $1.0871 \pm 0.0532$ ($+0.0292$, **$60.4\%$**), leaving $+0.0191$ ($39.6\%$).
     - Added the algebraic 7-parameter degeneracy decomposition $A_L^{\rm marg} - A_L^{\rm fix} = -\sum_{i=1}^6 (F_{A_L,i}/F_{A_L,A_L})\Delta\hat{\theta}_i$, showing the remaining $+0.0888$ marginalized gap splits into $+0.0191$ fixed-cosmology plus $+0.0696$ from different marginalized pulls along the $(A_L, \Omega_b h^2, n_s)$ degeneracy (`CamSpec` TT $A_L^{\rm marg}-A_L^{\rm fix}=+0.1178$ vs. `HiLLiPoP` TT excl. 100 GHz $+0.0482$), while fixing all 15 `HiLLiPoP` foreground/calibration nuisances shifts `HiLLiPoP` TT (excl. 100 GHz) by only $+0.0028$ ($1.1354 \to 1.1381$).
     - **Limitation stated plainly:** Isolating how sky masks, 545 GHz map-level dust cleaning vs. spectral foreground modeling, $\ell_{\min}$ cuts, and covariance construction generate this remaining $+0.089$ marginalized TT gap cannot be done from public two-point likelihoods alone and is listed explicitly as **open** in `SOLUTION.md`.
- **Old vs. new numbers (all shifts $\le 0.003$ from fresh CAMB build in `build_arrays.py`):**
  - `Plik` TTTEEE+lowT+SimAll: $1.1595 \to 1.1600 \pm 0.0602$; `Plik` TT: $1.2203 \to 1.2173 \pm 0.0831$.
  - `CamSpec` TTTEEE+lowT+SimAll: $1.0923 \to 1.0944 \pm 0.0593$; `CamSpec` TT: $1.2240 \to 1.2241 \pm 0.0919$.
  - `HiLLiPoP` TTTEEE+lowT+LoLLiPoP: $1.0471 \to 1.0483 \pm 0.0522$; `HiLLiPoP` TT+lowT+SimAll: $1.1121 \to 1.1098 \pm 0.0798$; `HiLLiPoP` TT excl. 100 GHz: $1.1379 \to 1.1354 \pm 0.0827$.
  - `ACT DR6` TTTEEE: $1.0052 \to 1.0063 \pm 0.0593$; `SPT-3G D1` TTTEEE: $0.9638 \to 0.9645 \pm 0.0948$.

---

## Request 3: Include code building the arrays embedded in `verify.py` from named public release files

- **Reviewer's critique:** The `HiLLiPoP` $22\times 22$ Fisher matrices and score vectors, projected residuals, and covariances were embedded precomputed in `verify.py` without the script that builds them from public release files, so they could not be audited against the data.
- **How addressed:**
  - Added **`build_arrays.py`** alongside `verify.py` in `submission/PC-001790/` (including a self-contained stdlib+`numpy` FITS reader fallback so `--theory-from verify.py` audit mode runs cleanly on bare Python 3 stdlib + `numpy` + `scipy` with zero `astropy` or `camb` dependency).
  - `build_arrays.py` explicitly names and downloads (with `--download`) all five official public releases—fixing two stale GitHub URLs from the previous `SOLUTION.md` (`ACTCollaboration/act_dr6_cmbonly` $\to$ `ACTCollaboration/DR6-ACT-lite` + NASA LAMBDA `dr6_data_cmbonly.tar.gz`; `SouthPoleTelescope/candl_data` $\to$ `SouthPoleTelescope/spt_candl_data`) and pointing directly to NERSC `planck_2020_hillipop_TTTEEE_bin_v4.2.tar.gz`, GitHub release `CamSpec_NPIPE_cmb_sacc.tar.gz`, and `heatherprince/planck-lite-py`.
  - From those raw FITS/text/Fortran files and CAMB, `build_arrays.py` constructs **every single one of the 119 arrays** embedded in `verify.py` (all 15 `HiLLiPoP` $22\times 22$ Fisher matrices & score vectors from the $4872 \times 4872$ `invfll_PR4_v4.2_TTTEEE_bin.fits`, 36 `dl_PR4_v4.2_*.fits` spectra, `binning_v4.2.fits`, and foreground templates; the 725-bin inter-frequency block and MAP residuals; the 17-spectrum `[1441, 1500]` block; equal-calibration detset residuals; joint coadded TT; `HiLLiPoP` and `CamSpec` projections onto `ACT DR6` and `SPT-3G D1`; empirical PR4 noise curves; real-data theory-CV covariance swap; and all `Plik`, `CamSpec`, `ACT`, `SPT`, and CAMB arrays).
  - Executed `build_arrays.py` end-to-end against the downloaded public releases to regenerate `verify.py`'s `EMBEDDED_NPZ_B64`, and verified round-trip agreement via `build_arrays.py --data-dir ... --check-verify verify.py --tol 1e-10`:
    - Full CAMB + public-data mode: built all 119 arrays in **16.1 s**, worst maximum relative difference **`0.000e+00`** (under identical OpenBLAS threads).
    - Data-only audit mode (`--theory-from verify.py`, zero CAMB and zero `astropy` required, verified under `python3 -W error`): rebuilt and verified all 106 data/likelihood/Fisher/score/projection/covariance arrays (119 total) with worst maximum relative difference **`<= 1.1e-11`** across BLAS/threading builds (`0.000e+00` under identical threads).
  - Verified `verify.py` offline with system `python3 -W error` (Python 3 stdlib + `numpy` + `scipy` ONLY, zero network calls): **all 5 sections and assertions pass in 5.2 s**.
  - **Note on tiny numeric updates from clean rebuild:** Replacing the previous `verify.py`'s embedded bundle with the clean output of `build_arrays.py` (uniform CAMB `lmax=6500, lens_potential_accuracy=4, nnu=3.046` and clean 15-nuisance fixed-cosmology MAP residuals for `hlp_if_res_map`/`hlp_1460_res_map`) shifted summary numbers by at most $\sim 0.001$–$0.005$ in $A_L$ and $\sim 0.01$–$0.1\,\mu{\rm K}^2$ in residuals (e.g., `HiLLiPoP` `217×217 − 143×143` MAP $-16.26 \to -16.30\,\mu{\rm K}^2$; `hlp_fg_1460[5]` $93.82 \to 94.46\,\mu{\rm K}^2$ with calibrated foregrounds, giving all-FG cross-variance bound $1.760 \to 1.766\,\mu{\rm K}^2$; theory-CV `max` diagonal scale $1.105 \to 1.096$, preserving identical realized shift $\Delta A_L(\text{marg}) = +0.0048$, $\Delta A_L(\text{fix}) = +0.0003$, $\Delta n_s = +0.0015$).
