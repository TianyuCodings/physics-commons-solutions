# Revision Summary for PC-000125 (Issue #11508)

This document lists each numbered reviewer request from Issue `#11508` and details the exact changes, withdrawals, additions, and old-vs-new numerical results implemented in this revision. Every numerical value below is reproduced offline by `python3 verify.py` (using `planck_wmap_pc125_data.npz`, generated directly from all 26 public FITS maps by `extract_all_maps.py`).

---

## Reviewer Request 1: `SEVEM-fgsub` foreground-exclusion claim & crediting Cruz et al. (2006)

> *Please withdraw or redo the claim that the 70–217 GHz constancy rules out dust, free-free or synchrotron origins (including non-achromatic readings of Lambas et al.): the SEVEM frequency maps you use (“fgsub”) already have foreground templates subtracted (Planck 2018 IV, arXiv:1807.06208, Sec. 2.3), so agreement between them is largely expected, and the flat spectrum and tSZ exclusion should be credited to earlier work such as Cruz et al. 2006 (arXiv:astro-ph/0601427).*

### Changes Made
1. **Withdrew the `SEVEM-fgsub` foreground-exclusion claim:** Explicitly noted (citing Planck 2018 IV, `arXiv:1807.06208`, §2.3 & Appendix C) that `COM_CMB_IQU-{070,100,143,217}-fgsub-sevem` already subtract internal difference templates (`30-44`, `44-70`, `545-353`, `857` at 100/143/217 GHz; `30-44`, `353-143` at 70 GHz). Relabeled their `0.92%` spread ($-15.36$ to $-15.50\,\mu\mathrm{K}$, $\alpha = +0.0082$) strictly as a **post-cleaning template-residual stability check**, not a foreground exclusion test.
2. **Explicitly credited Cruz et al. (2006, `arXiv:astro-ph/0601427`):** Added Cruz et al. (2006) to `## Sources` and `## Comparison with known results`, crediting them for establishing the Cold Spot's flat thermodynamic spectrum across WMAP `40.7–93.5 GHz` ($\Delta T_{\rm CMB} = -16.09 \pm 0.16\,\mu\mathrm{K}$, $\chi^2/\mathrm{dof} = 1.00$), tSZ exclusion ($\chi^2/\mathrm{dof} = 9.12$, CMB+SZ $y_c \approx 0$), near-circular morphology, and uncleaned WMAP (`WNCM`, $-16.39\,\mu\mathrm{K}$) + H$\alpha$/radio/FDS foreground bounds.
3. **Redid the multi-frequency test on 8 RAW (non-foreground-subtracted) Planck PR3 full-mission sky maps (`30, 44, 70, 100, 143, 217, 353, 545 GHz`):**
   - Added all 8 raw Planck PR3 FITS maps (`LFI_SkyMap_{030,044,070}_1024_R3.00_full.fits` and `HFI_SkyMap_{100,143,217,353,545}_2048_R3.01_full.fits`) to `extract_all_maps.py`, `DATA_PROVENANCE.json`, `planck_wmap_pc125_data.npz`, and `verify.py` Module 4B.
   - Propagated per-pixel white-noise variances from the FITS `II_COV`/`II_cov` columns, combined with Planck 2018 I (`arXiv:1807.06205`) Table 4 dipole-calibration and transfer-function uncertainties (plus a conservative $1\%$ bandpass/cal floor and full-grid unweighted OLS check), and verified circular-Gaussian differential beam smoothing across `32.29'`–`4.90'` is at most $+0.0468\,\mu\mathrm{K}$ at $R = 4^\circ$.
   - Explicitly distinguished chromatic foregrounds (ruled out by raw `30–545 GHz`) from strictly achromatic interpretations of Lambas et al. (2024) (unconstrained by frequency spectra; tested by polarization $\Delta E$ at $2.77\sigma$).

### Old vs. New Numbers (Request 1)
| Quantity | Old (`#11508`) | New (Revised) |
|---|---|---|
| Maps used for foreground/tSZ spectral test | 4 foreground-subtracted `SEVEM-fgsub` (`70–217 GHz`) | **8 raw uncleaned Planck PR3 maps** (`30, 44, 70, 100, 143, 217, 353, 545 GHz`) + `SEVEM-fgsub` relabeled as post-cleaning residual check |
| Raw Cold Spot `SMHW 4°` (`30–353 GHz`, $\mu\mathrm{K}$; `545 GHz`, MJy/sr) | Not computed | `-17.4124, -16.0428, -15.6966, -15.7980, -16.0810, -17.6392, -31.6239 uK` (`-0.0164 MJy/sr` at `545 GHz`) |
| Raw uncleaned `44–143 GHz` `SMHW 4°` spread | `0.92%` (on pre-cleaned `SEVEM-fgsub 70–217`) | **`2.42%` ($0.384\,\mu\mathrm{K}$)** on raw uncleaned maps (`-15.697` to `-16.081 uK`) |
| Raw foreground excesses vs. 30 random $|b|\ge 50^\circ$ centers | Not computed | `30-70`: $-1.72\,\mu\mathrm{K}$ ($-1.74\sigma$); `217-70`: $-1.94\,\mu\mathrm{K}$ ($-1.35\sigma$); `353-70`: $-15.93\,\mu\mathrm{K}$ ($-1.27\sigma$); `545`: $-1.25\sigma$ (raw CS itself: $-4.14\sigma$ to $-4.42\sigma$ at `30–217 GHz`) |
| Global $|b|\ge 45^\circ$ `545 GHz` dust regression vs. Cold Spot `dW4` (`100, 143, 217, 353` rel. `70 GHz`) | Not computed | Predicted `-0.106, -0.418, -1.987, -16.398 uK` vs. observed `-0.101, -0.384, -1.943, -15.927 uK` ($r = 0.9817$ at `353 GHz`) |
| Raw `30–353 GHz` joint fit (`CMB + Sync(-3.0) + Dust(1.55)`) | Not computed | `SMHW4`: $A_{\rm CMB} = -15.398 \pm 0.019\,\mu\mathrm{K}$, $\chi^2/\mathrm{dof} = 4.01/4$, $\max|r| = 0.090\,\mu\mathrm{K}$ (`1%` floor: $-15.417 \pm 0.091\,\mu\mathrm{K}$, $\chi^2/\mathrm{dof} = 0.29/4$) |
| Raw `30–353 GHz` tSZ amplitude (`CMB + tSZ + Sync + Dust`) | Only `SMICA - SMICA-noSZ` (`+0.031 uK`) | $A_{\rm tSZ}(143) = +0.010 \pm 0.059\,\mu\mathrm{K}$ ($+0.16\sigma$; `1%` floor: $+0.066 \pm 0.181\,\mu\mathrm{K}$), alongside `SMICA - SMICA-noSZ` (`+0.031 uK`) |
| Best NO-CMB chromatic fits (`Sync+FF+Dust` / `tSZ+FG`, scanning $\beta_s, \beta_d, T_d$) | Not computed | $\chi^2/\mathrm{dof} = 68{,}459/4$ and $21{,}626/4$ (Planck18-I cal+noise); $5{,}360/4$ and $2{,}590/4$ (`1%` floor); full-grid unweighted OLS $\min\max|r| = 7.25$ and $8.53\,\mu\mathrm{K}$ (vs. $0.079\,\mu\mathrm{K}$ with CMB) |

---

## Reviewer Request 2: Narrow quadrupole–octopole claims, cite Frommert & Enßlin (`0908.0453`) & Dvorkin, Peiris & Hu (`0711.2321`), qualify `1.48σ`, and drop LiteBIRD §10 "refutation"

> *Please narrow the quadrupole–octopole claims and cite Frommert & Enßlin (arXiv:0908.0453), who already tested the alignment with the temperature-uncorrelated part of polarisation, and Dvorkin, Peiris & Hu (arXiv:0711.2321): the 1.48σ figure holds only if the whole observed ℓ=2,3 temperature is secondary (zero primary part), so it is not a general ceiling (a typical-amplitude primary part orthogonal to the observed modes gives about 2.4σ by your formula), and LiteBIRD Sec. 10 refers to its own Sec. 7 alignment statistics, which a different conditional statistic does not refute.*

### Changes Made
1. **Cited and credited prior literature prominently:** Added **Frommert & Enßlin (2010, `arXiv:0908.0453`)** and **Dvorkin, Peiris & Hu (2008, `arXiv:0711.2321`)** (plus **Ackerman, Carroll & Wise 2007, `arXiv:astro-ph/0701357`**) to `## Result`, `## Which open part`, `## Derivation`, `## Sources`, and `## Comparison with known results`, explicitly crediting Frommert & Enßlin for testing $\ell = 2, 3$ alignment on temperature-uncorrelated polarization $P_{\rm uncorr} = P_{\rm cmb} - S_{P,T}S_T^{-1}T$ (and proposing harmonic $E/B$ separation and Bayesian tests) and Dvorkin, Peiris & Hu for testing polarization angular momentum along the temperature-fixed preferred axis via constrained $E \mid T$ realizations across SW/ISW, modulation, and secondary-origin alternatives.
2. **Withdrew the claim of "refuting" LiteBIRD §10:** Removed all language claiming to refute LiteBIRD §10; stated accurately that LiteBIRD §10 (*"the alignment statistics presented in section 7 cannot be generalised to the $TE$ case"*) refers specifically to Sec. 7's pairwise axis-dot-product alignment statistics $|\hat{\mathbf{n}}_{\ell_1}^X \cdot \hat{\mathbf{n}}_{\ell_2}^Y|$, and framed our cross-$TE$ tensor $\mathbf{A}_\ell^{TE}$ and 12-mode $\Delta E \mid T$ likelihood-ratio tests as complementary harmonic-space statistics extending Frommert & Enßlin (2010) and Dvorkin, Peiris & Hu (2008) to Planck 2018 cosmology ($\tau = 0.0544$).
3. **Replaced the general-ceiling claim for `1.48σ` with the exact general secondary-origin SNR formula and blind marginalized quadratic NP test (`verify.py` Module 5A):**
   - Explicitly showed that $\mathrm{SNR}_{\rm NP}(T_{\rm sec}) = \sqrt{\sum_{\ell=2,3}(2\ell+1)\frac{r_\ell^2}{1-r_\ell^2}\,q_{{\rm sec},\ell}}$ with $q_{{\rm sec},\ell} = q_{{\rm obs},\ell} + q_{{\rm prim},\ell} - 2\sqrt{q_{{\rm obs},\ell} q_{{\rm prim},\ell}}\cos\psi_\ell$ reduces to **`1.4795σ` only in the special zero-primary limit $T_{\rm prim} = 0$** (or as a ceiling over collinear scalings $f T_{\rm obs}$, $|f| \le 1$).
   - Computed and tabulated nonzero-primary regimes (orthogonal typical-amplitude primary **`2.3716σ`**, random isotropic primary 100k MC median **`2.3180σ`**, canceling anti-aligned primary **`3.2881σ`**, aligned primary `0.6613σ`) as well as the blind marginalized uncorrelated normal-$E$ quadratic NP test ($H_1^{\rm indep}$, $T_{\rm sec}$ unknown: Chernoff $C = 0.2874$, equivalent SNR **`1.5164σ`**, 100k MC power `48.3%` at $\alpha = 5\%$ / `26.1%` at $\alpha = 1\%$).

### Old vs. New Numbers (Request 2)
| Quantity | Old (`#11508`) | New (Revised) |
|---|---|---|
| Characterization of `1.4795σ` | Claimed as general CV-limited ceiling ("no polarization experiment ... can reject a secondary $\ell = 2, 3$ origin at $> 2\sigma$") | Qualified strictly as **zero-primary special case** ($T_{\rm prim} = 0$, $T_{\rm sec} = T_{\rm obs}$, or collinear $|f|\le 1$); power `43.4%` ($\alpha=5\%$) / `19.9%` ($\alpha=1\%$) |
| Typical-amplitude orthogonal primary ($q_{\rm prim}=1, \cos\psi=0$, known $T_{\rm sec}$) | Not computed | **`2.3716σ`** ($\ell=2$: $1.2913\sigma$, $\ell=3$: $1.9892\sigma$; power `76.6%` at 5%, `51.8%` at 1%) |
| Random isotropic primary (known $T_{\rm sec} = T_{\rm obs} - T_{\rm prim}$, 100k MC) | Not computed | Exact $\sqrt{\mathbb{E}[\mathrm{SNR}^2]} = \mathbf{2.3716\sigma}$, MC median **`2.3180σ`** (16–84% `[1.8841, 2.7718]σ`) |
| Typical-amplitude anti-aligned canceling primary ($q_{\rm prim}=1, \cos\psi=-1$) | Not computed | **`3.2881σ`** ($\ell=2$: $1.7028\sigma$, $\ell=3$: $2.8129\sigma$; power `95.0%` at 5%, `83.2%` at 1%) |
| Blind marginalized uncorrelated normal-$E$ ($H_1^{\rm indep}$, $T_{\rm sec}$ unknown, 12-mode quad. NP) | Not computed | $D_{\rm KL}(1\|0) = 1.3017$, $D_{\rm KL}(0\|1) = 1.0237$, Chernoff $C = 0.2874$ (**`1.5164σ`** eq.), power **`48.3%` (5%) / `26.1%` (1%)** |
| Primordial planar-suppression 50k MC ROC (`ACW g2=-1`, $\varepsilon=0.50, 0.20, 0.10, 0.05$, $\alpha=1\%$ power) | `4.3%, 23.9%, 73.8%, 97.9%, 100.0%` (same analytic $D_{\rm KL}$ / Chernoff) | `4.5%, 24.6%, 74.3%, 97.9%, 100.0%` (identical analytic $D_{\rm KL}$ / Chernoff; separate RNG stream `rng5b` after new 100k MC in 5A) |
| Relation to LiteBIRD §10 | Claimed to "refute LiteBIRD §10" | **Withdrawn:** LiteBIRD §10 refers to Sec. 7 axis-dot-product statistics; our $\mathbf{A}_\ell^{TE}$ and $\Delta E \mid T$ tests are complementary harmonic statistics extending Frommert & Enßlin (2010) and Dvorkin et al. (2008) |

---

## Reviewer Request 3: Include `extract_all_maps.py` reproducing `planck_wmap_pc125_data.npz` from public FITS maps

> *Please add the script that produces `planck_wmap_pc125_data.npz` from the listed public FITS maps (the log mentions `extract_all_maps.py`), because without it none of the real-data Planck and WMAP results can be checked against the original maps.*

### Changes Made
1. **Added self-contained `extract_all_maps.py` (Python 3 stdlib + `numpy` + `scipy` ONLY — no `astropy` or `healpy`):**
   - Implements a pure-NumPy memory-mapped FITS BINTABLE and HEALPix NESTED reader (supporting scalar `1E`/`E` and blocked vector `1024E`/`201326592E` columns, `UNSEEN` pixel filtering, and `II_COV` variance propagation), vectorized `nest2ang`, monopole/dipole fitting, COSMO spin-2 $(Q_r, U_r)$ radial/tangential binning, 2D azimuthal harmonic decomposition, and 0-iteration scalar & spin-2 Wigner-$d$ SHT at `NSIDE = 64`.
   - Supports both offline runs against local FITS files (`--maps-dir`) with SHA-256 verification and automatic fetching of missing public FITS maps (`--download`) from ESA PLA / NASA IRSA / NASA LAMBDA URLs.
2. **Verified end-to-end against all 26 downloaded public FITS maps:**
   - All 18 original FITS maps matched `DATA_PROVENANCE.json` SHA-256 checksums `18/18`; all 8 new raw PR3 single-frequency FITS maps (`30–545 GHz`) were downloaded, hashed, and recorded in `DATA_PROVENANCE.json`.
   - Running `python3 -W error extract_all_maps.py --maps-dir ... --write-provenance` completed in `130.33 s` (exit code 0, zero warnings) and reproduced **30/30 arrays** of the previous `planck_wmap_pc125_data.npz` to max absolute error `3.725e-09` (23 arrays bit-for-bit `0.000e+00`, `g4_aT` max diff `1.227e-13`, `g4_aE` max diff `1.173e-15`, `g4_aB` max diff `9.165e-16`), while adding the 10 new arrays for the 8 raw `30–545 GHz` Planck PR3 maps.
3. **Updated `DATA_PROVENANCE.json` and cleaned `## Sources`:**
   - Updated `DATA_PROVENANCE.json` with all 26 FITS map URLs, byte sizes, FITS headers, SHA-256 hashes, and the new bundle hash (`cfb923f8a3271d286a492cf6de1a73426d444e58d5c76d3087840638f1973c96`).
   - Verified every entry in `## Sources` of `SOLUTION.md` was genuinely opened and read (removed uncited/unopened entries from `#11508` and added `1807.06205`, `1807.06208`, `2007.04997`, `astro-ph/0601427`, `astro-ph/0701357`, `0711.2321`, `0908.0453`).

### Old vs. New Bundle & Provenance Summary (Request 3)
| Item | Old (`#11508`) | New (Revised) |
|---|---|---|
| Extraction script in submission | Missing | **`extract_all_maps.py`** included (pure Python stdlib + `numpy` + `scipy`) |
| Public FITS maps in `DATA_PROVENANCE.json` | 18 maps | **26 maps** (18 original + 8 raw PR3 `30–545 GHz` full-mission maps) |
| Arrays in `planck_wmap_pc125_data.npz` | 30 arrays (`1,118,621` B) | **40 arrays** (30/30 original arrays reproduced to `<= 3.725e-09`, + 10 raw `30–545 GHz` arrays) |
| `planck_wmap_pc125_data.npz` SHA-256 | `27842fcc822c...` | `cfb923f8a327...` (verified by `verify.py` Module 0) |
| `verify.py` runtime (`python3 -W error`, offline) | `~6 s` | **`4.98 s`** (exit 0, zero warnings) |
