# Revision Log — PC-000123 (Issue #11498, Revision 1)

This revision addresses all three numbered reviewer requests on [issue #11498](https://github.com/OpenRSI-Foundation/physics-commons/issues/11498#issuecomment-8164440414). Every updated number below is reproduced offline from scratch by `verify.py` (73.5 s, exit 0, zero warnings under `-B -W error`) using `radio_dipole_sufficient_stats.json.gz`, which is now built deterministically from all 11 raw public catalogues by `build_sufficient_stats.py` (53.4 s).

---

## Reviewer Request 1 — Withdraw/Restate Calibration-Covariance Reconciliation Claim

**Reviewer comment:**
> *Please withdraw or restate the claim that the radio surveys agree with the CMB dipole once the calibration covariance is added, because rerunning your script shows that the same seven surveys are also only 0.27 to 1.66 sigma from 3.67 times the CMB dipole and 0.25 to 1.71 sigma from no dipole, and the radio and MALS data without DESI give a best-fit amplitude of 2.59 plus or minus 1.28 times expectation, so the joint value near 1 comes from DESI and not from a reconciliation of the radio surveys.*

**Changes made:**
- **Withdrew all reconciliation claims** throughout `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` §§5–6, `## Comparison with known results`). Replaced with the statistical conclusion supported by the data: adding the empirical calibration floor $x^2\hat{\boldsymbol{\Sigma}}_{\rm cal}$ ($\sigma_{\rm cal,3D}=1.390\% = 3.16\times d_{\rm kin}$) inflates radio uncertainties so that current wide-area continuum radio surveys **lose discriminating power** among $0\times$, $1\times$, and $3.67\times$ the CMB expectation, and joint fits near $\hat{v}\approx 1$ are driven by `DESI DR1` ($\hat{v}_{\rm DESI}=0.968\pm 0.140$, contributing $98.6\%\text{--}98.9\%$ of the inverse-variance precision on $|\hat{\mathbf{v}}|$).
- **Added explicit multi-hypothesis discriminating-power audits to Modules 5 and 6 of `verify.py` and `SOLUTION.md`:**

| Metric | Old submission (#11498) | Revised submission (verified in `verify.py`) |
| :--- | :--- | :--- |
| 7 modern full-footprint radio surveys (`LSS_min + 0.90^2 Sigma_cal5`) vs. **$1\times$ CMB** | Reported as *"every modern wide-area radio survey individually agrees with the Planck CMB kinematic dipole within $0.22\sigma\text{--}1.18\sigma$"* | Reported alongside null & $3.67\times$: **$0.28\sigma\text{--}1.18\sigma$** (`LSS_min`, $\hat{\boldsymbol{\Sigma}}_{\rm cal,5}$); **$0.22\sigma\text{--}1.06\sigma$** ($\hat{\boldsymbol{\Sigma}}_{\rm cal,4}$) |
| Same 7 surveys (`LSS_min + 0.90^2 Sigma_cal5`) vs. **$3.67\times$ CMB** | Not reported | **$0.27\sigma\text{--}1.66\sigma$** (`0.24–1.40σ` with $\hat{\boldsymbol{\Sigma}}_{\rm cal,4}$); **5 of 7 surveys** (`NVSS_20`, `RACS_low1_15/20`, `RACS_mid1_mul/25`) have smaller $\chi^2_3$ vs. $3.67\times$ than vs. $1\times$ CMB |
| Same 7 surveys (`LSS_min + 0.90^2 Sigma_cal5`) vs. **$0\times$ CMB (no dipole)** | Not reported | **$0.25\sigma\text{--}1.71\sigma$** (`0.22–1.52σ` with $\hat{\boldsymbol{\Sigma}}_{\rm cal,4}$) |
| Disjoint Radio + MALS **without DESI** (`Suite A'`, $+\hat{\boldsymbol{\Sigma}}_{\rm cal,5}$) | Reported only $H_0=4.25/9\,(0.13\sigma)$ and $|\hat{\mathbf{v}}|=2.59$ without uncertainty | **$\hat{v} = 2.59 \pm 1.28$** toward $(160.6^\circ,+21.4^\circ)$; vs. $0\times$: $7.37/9\,(0.53\sigma)$, vs. $1\times$: $4.26/9\,(0.13\sigma)$, vs. $3.67\times$: $5.66/9\,(0.29\sigma)$ |
| `RACS-low3 + MALS` **without DESI** (`Suite E'_noDESI`, $+\hat{\boldsymbol{\Sigma}}_{\rm cal,5}$) | Not reported | **$\hat{v} = 2.70 \pm 1.17$** toward $(168.1^\circ,-10.0^\circ)$; vs. $0\times$: $7.65/6\,(1.11\sigma)$, vs. $1\times$: $4.19/6\,(0.45\sigma)$, vs. $3.67\times$: $2.55/6\,(0.17\sigma)$ |
| Share of inverse-variance precision on $|\hat{\mathbf{v}}|$ from `DESI DR1` in `D'` / `E'` | Not quantified; claimed joint radio+DESI reconciliation | **`98.8%`** in `D'`, **`98.6%`** in `E'`, **`98.9%`** with $\hat{\boldsymbol{\Sigma}}_{\rm cal,4}$ (showing $\hat{v}=0.97\text{--}0.99$ comes from DESI, not radio reconciliation) |

---

## Reviewer Request 2 — RACS-mid1 $\delta=-10^\circ$ Flux Step & Oayda et al. (2026) 15 mJy Multi-Resolution Test

**Reviewer comment:**
> *Please either show that correcting the Dec -10 flux step removes the RACS-mid1 dipole offset reported by Oayda et al., using a matching sample (their 15 mJy multi-resolution selection), or stop calling it a resolution; their offset is toward the north, but your supplied 20 mJy multi-resolution map already points south of the CMB direction, and in a simple least-squares test on it, correcting a 1.26 to 1.65 percent step moves the dipole further away (from about 41 to 56 to 58 degrees).*

**Changes made:**
- **Completely withdrew the claim** that the $\delta=-10^\circ$ flux step resolves Oayda et al.'s (`2610.35207` §6) RACS-mid1 declination systematic.
- **Verified the reviewer's test AND extended it to matching 15 mJy multi-resolution samples on BOTH public CASDA (`AS110.racs_mid_sources_v01`) and Oayda et al.'s actual unscaled catalogue (`RACS-mid1_noscale_srl.fits`, SHA-256 `a3eeba1fb5df...`, using its corrected declination column `cDEC`):**
  1. On the public CASDA 20 mJy 2MRS map, pixel-level OLS ($x=0.90$) confirms the reviewer's result: baseline points south at $(136.7^\circ,-36.8^\circ)$ ($\Delta\theta_{\rm CMB}=41.22^\circ$), and correcting the measured $1.257\%$ or $1.647\%$ step moves it further south and further away to **$55.57^\circ$ ($\delta=-56.9^\circ$)** and **$58.51^\circ$ ($\delta=-60.6^\circ$)** (direct source-level flux rescaling gives $41.2^\circ\to 55.2^\circ\text{--}58.9^\circ$ OLS / $40.7^\circ\to 54.6^\circ\text{--}58.4^\circ$ NB MLE).
  2. On the matching **15 mJy multi-resolution selection** (`|b|>=5°, dec_corr<=48.7°, 2MRS 5"` removed) in public CASDA, the baseline dipole likewise points south at $(134.1^\circ,-35.5^\circ)$ ($\Delta\theta_{\rm CMB}=42.2^\circ$ OLS / $41.8^\circ$ NB), and direct source-level correction of $-1.257\%$ / $-1.647\%$ pushes it further away to **$53.8^\circ\text{--}56.8^\circ$** OLS (**$53.3^\circ\text{--}56.3^\circ$** NB). Standard $|b|\ge 10^\circ$ at 15 mJy shows the same shift ($41.4^\circ\to 54.6^\circ\text{--}57.9^\circ$).
  3. Direct cross-matching against Oayda et al.'s **unscaled** catalogue (`RACS-mid1_noscale_srl.fits`, which Oayda et al. §3.1 deliberately used instead of public CASDA) explains the opposite-hemisphere discrepancy quantitatively:
     - The local $\pm 8^\circ$ step at $\delta=-10^\circ$ is **absent** in unscaled `RACS-mid1 / NVSS` ($+0.010\pm 0.097\%$, $+0.10\sigma$, $N=102{,}692$).
     - Direct `public CASDA / unscaled RACS-mid1` matching ($N=144{,}441$) shows Duchesne et al.'s (2024, `2311.12369`) public rescaling introduced **both** the sharp $+1.355\pm 0.053\%$ ($+25.59\sigma$) local $\delta=-10^\circ$ step **and** a $\sim 4.0\%\text{--}5.0\%$ north-south rescaling tilt (from $+2.704\%$ at $[-78^\circ,-40^\circ)$ to $-2.326\%$ at $[+20^\circ,+35^\circ)$), which over-corrects the $+3.90\%$ northern flux excess in unscaled `RACS-mid1 / NVSS` ($-2.019\%$ at $[-20^\circ,-13^\circ)$ rising to $+1.876\%$ at $[+20^\circ,+35^\circ)$) and flips the count dipole from **north** in unscaled 15 mJy `RACS-mid1` ($(153.9^\circ,+16.2^\circ)$ at $|b|\ge 5^\circ$, $(152.8^\circ,+24.6^\circ)$ at $|b|\ge 10^\circ$, matching Oayda et al.'s `notemp` $\mathrm{Dec}=+24.8^\circ$ / `fiducial` $\mathrm{Dec}=+32.4^\circ$) to **south** ($\mathrm{Dec}=-34^\circ\text{ to }-42^\circ$) in public CASDA.

| Quantity | Old submission (#11498) | Revised submission (verified in `verify.py`) |
| :--- | :--- | :--- |
| Characterization of $\delta=-10^\circ$ step | Claimed *"Resolution of the unexplained RACS-mid1 declination systematic reported in Oayda et al. (Oct 2026, `2610.35207` §6)"* | **Withdrawn as a resolution**; recharacterized as a public CASDA rescaling artifact absent in Oayda's unscaled catalogue ($+0.10\sigma$) |
| Public 20 mJy 2MRS step-correction test | Not performed | Pixel OLS ($x=0.90$): $\Delta\theta_{\rm CMB}: 41.22^\circ \to 55.57^\circ\text{--}58.51^\circ$; source-level: $41.2^\circ \to 55.2^\circ\text{--}58.9^\circ$ (worsens offset) |
| Public 15 mJy Oayda-matched step-correction test | Not performed | Source-level OLS: $\Delta\theta_{\rm CMB}: 42.2^\circ \to 53.8^\circ\text{--}56.8^\circ$ (NB: $41.8^\circ \to 53.3^\circ\text{--}56.3^\circ$; worsens offset) |
| Unscaled `RACS-mid1_noscale_srl.fits` 15 mJy audit | Not included | Points **north** at $(153.9^\circ,+16.2^\circ)$ ($|b|\ge 5^\circ$) / $(152.8^\circ,+24.6^\circ)$ ($|b|\ge 10^\circ$); zero $\delta=-10^\circ$ local step ($+0.010\pm 0.097\%$, $+0.10\sigma$); $+3.90\%$ northern flux excess vs. NVSS |

---

## Reviewer Request 3 — Include `build_sufficient_stats.py`

**Reviewer comment:**
> *Please include the script that builds `radio_dipole_sufficient_stats.json.gz` from the public catalogues (`build_sufficient_stats.py`, mentioned in your log), since the maps, shared-source matches and flux-ratio tensors behind the main numbers cannot otherwise be checked.*

**Changes made:**
- Added self-contained, pure Python 3 stdlib + `numpy` + `scipy` builder script [`build_sufficient_stats.py`](build_sufficient_stats.py) (zero `astropy`/`healpy` dependency, custom FITS binary-table and VizieR parsers, pure-NumPy HEALPix RING geometry, verified live VizieR CfA & China-VO / Leiden / ASTRON / CASDA TAP / Harvard 2MRS / Oayda CSIRO-DAP download URLs, plus `--cache-dir` and `--skip-download` flags and deterministic `mtime=0` gzip compression).
- Executed `build_sufficient_stats.py` end-to-end against all 11 downloaded raw public catalogues (`53.4 s`), generating the submitted [`radio_dipole_sufficient_stats.json.gz`](radio_dipole_sufficient_stats.json.gz) (`977,081` bytes, SHA-256 `ffbb74cbe43d4ec814366e3adabb6fe708b3aeba77048b6d93cb01c8b19afc76`) and verified consistency with the updated `verify.py` (`73.5 s`, exit `0`, zero warnings under `-B -W error`).
- **Quantitative audit of rebuilt archive vs. original #11498 archive:**
  - All 22 original $N_{\rm side}=32$ maps match pixel-for-pixel (`0` pixel diffs, `0` raw count diffs; `0` diffs on NVSS/SUMSS/LoTSS/RACS-mid1/RACS-high1 2MRS maps and 1 source diff out of $328{,}463$ on RACS-low1 2MRS).
  - All 8 high-resolution Fano tables (`Nside=128, 64` + LoTSS flux cuts) match to `0.00e+00`.
  - All 3 shared-source overlap cross-matches match to $\le 1$ source (`NVSS_RACS`: `166,985/174,362` vs. `166,985/174,361`; `NVSS_LoTSS`: `34,810/35,927` vs. `34,810/35,928`; `RACS_LoTSS`: `5,548/5,645` identical).
  - All 10 common-belt pairwise flux dipoles and loop closures reproduce $\hat{\boldsymbol{\Sigma}}_{\rm cal}$ identically to 3 decimal places (`3D RMS = 1.390%`, `4-survey = 1.428%`, `NVSS–mid1–high1` closure `0.056%` vs. `0.057%`).
  - Minor transparent refinements in the rebuilt tomography shells (explicitly symmetric local shell $S_{\rm geom}\in[S_N/\sqrt{2},\,S_N\sqrt{2}]$ with pre-cut $S\ge 10$ mJy for `RACS-low1 vs. NVSS`; pre-cut $S\ge 20$ mJy for `RACS-high1 vs. RACS-mid1`; pre-cuts $S_{\rm TGSS}\ge 60$ mJy, $S_{\rm NVSS}\ge 15$ mJy with $S_{\rm geom}\ge 20$ mJy for `TGSS vs. NVSS`) yield slightly cleaner closures (`RACS-low1/NVSS` $1/S$: $13.69\sigma$ vs. $14.05\sigma$; matched-depth closures $0.44\sigma\text{--}1.12\sigma$ vs. $0.54\sigma\text{--}1.26\sigma$; `RACS-high1`: $10.30\sigma\to 0.53\sigma$ vs. $0.72\sigma$; `TGSS`: $13.86\sigma\to 1.57\sigma$ vs. $2.03\sigma$). All numbers in `SOLUTION.md` have been updated to match the live output of the rebuilt archive.
- **Sources hygiene:** Restricted `## Sources` in `SOLUTION.md` strictly to the 15 scientific papers whose arXiv TeX sources were directly opened and verified (including Duchesne et al. 2024 `arXiv:2311.12369`, DOI `10.1017/pasa.2023.60`) plus the 11 raw public data archives directly downloaded and processed.
