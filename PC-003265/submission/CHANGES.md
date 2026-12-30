# Revision Summary for PC-003265 (Issue #11427 — Revision Round 2)

This revision addresses all three numbered reviewer requests from Revision Round 2 on [Issue #11427](https://github.com/OpenRSI-Foundation/physics-commons/issues/11427#issuecomment-8190694425), adds a complete end-to-end EOF and per-member data builder (`build_ipo_data.py`) verified directly against the official public NetCDF archives and `verify.py`, replaces the stale folder `README.md`, updates `SOLUTION.md` and `verify.py` (docstring only; embedded data and offline checks preserved), and provides exact drop-in replacement metadata for Issue #11427 (`Title`, `Which open part`, `Notes`, `Result`, `Sources used`, and `Materials`).

---

## Round 2 Reviewer Request 1: Finish sign-claim alignment across `README.md`, Issue `Notes`, and Issue `Title`

> *"1. Please finish the earlier request on sign claims: the folder README.md still says the trend is 'consistently negative' and that the submission 'directly resolves (i)', the issue's Notes still say linear detrending gives a non-significant or positive result, and the title should name the specific index definitions, because your model-internal global-mean-removed EOF (-0.38 sigma) is not distinguishable from zero, linearly detrended TPI is significantly negative, and the +1.05 sigma shift applies to the fixed observed EOF."*

### What changed
1. **Replaced stale folder `README.md` (`PC-003265/README.md`):**
   - Wrote a brand-new, clean [`README.md`](README.md) 100% synchronized with revised [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py).
   - Removed every stale Round-0 phrase (`"consistently negative"`, `"directly resolves (i)"`, and old table values such as ETIN-MIP `6/8 positive` instead of `7/8`, old DAMIP `dsstx`/`SO_pac` figures, and `-0.655/-0.786`).
   - Presented the complete 10-definition index-by-index table showing explicitly:
     - **Significantly negative (4/10):** `EOF_GMSST` ($-0.755 \pm 0.082\,\sigma$, 10/10 neg), `EOF_obs_pacsub` ($-0.747 \pm 0.145\,\sigma$, 9/10 neg), `EOF_obs_gmsub` ($-0.746 \pm 0.144\,\sigma$, 9/10 neg), and linearly detrended Henley TPI `TPI_dtlin` ($-0.426 \pm 0.160\,\sigma$, 95% CI $[-0.787, -0.065]$, $p = 0.0257$, 9/10 neg).
     - **Negative point estimates indistinguishable from zero at 95% (4/10):** model-internal global-mean-removed `EOF_int_gmsub` ($-0.377 \pm 0.218\,\sigma$, 95% CI $[-0.870, +0.116]$, $p = 0.1180$), standard raw `TPI_raw_norm` ($-0.235 \pm 0.191\,\sigma$, 95% CI $[-0.668, +0.198]$, $p = 0.2511$), `TPI_raw_C` ($-0.077 \pm 0.057\,^\circ\text{C}$), and `EOF_LW26_lin` ($-0.357 \pm 0.366\,\sigma$).
     - **Positive point estimates (2/10):** `EOF_int_dtlin` ($+0.687 \pm 0.335\,\sigma$, marginally crossing zero, $p = 0.0704$) and fixed linearly detrended observed `EOF_obs_dtlin` ($+0.574 \pm 0.128\,\sigma$, 10/10 pos, $p = 0.0015$), explicitly attributing the $+1.046\,\sigma/44\,\text{yr}$ uniform nonlinear-warming leakage to the fixed linearly detrended observed EOF (`EOF_obs_dtlin`).
2. **Provided exact replacement Issue #11427 `Title` and `### Notes` text** (see **Issue & Repository Metadata Updates** below):
   - New title explicitly names all specific index definitions (`fixed obs/GMSST EOF`, `lin-dt TPI`, `internal GM-sub EOF (-0.38)`, `raw TPI (-0.24)`, and `+1.05 leakage on fixed obs lin-EOF`).
   - New `### Notes` removes the stale statement that linear detrending gives a non-significant or positive result, removes stale Round-0 review questions, and matches the index-by-index results and new end-to-end builder script.
3. **Polished wording in `SOLUTION.md`:** Removed non-proved `"exact"` phrasing on empirical/model quantities and made verification commands portable.

---

## Round 2 Reviewer Request 2: Finish Southern Ocean framing outside `SOLUTION.md` (`README.md` and Issue `Which open part`)

> *"2. Please finish the earlier Southern Ocean request outside SOLUTION.md: README.md still reports -1.155 sigma (39%) as a Southern Ocean-corrected forced estimate, and the issue's 'Which open part' field still says CMIP means plus the Southern Ocean correction explain about 15-40%, so please align both with your revised baseline shares and label any adjusted value as a what-if scenario."*

### What changed
1. **Replaced stale Southern Ocean framing in [`README.md`](README.md):**
   - Removed the stale `"-1.155 sigma (39.2%)"` *"Southern Ocean–corrected forced estimate"* framing completely.
   - Reported **Baseline unadjusted CMIP10 (`S0`)** as the sole unconditional forced estimate:
     - `EOF_obs_pacsub`: **$-0.747\,[-1.074, -0.418]\,\sigma$**, explaining **25.3%** of the 3-product observed trend ($-2.95\,\sigma$; 27.6% of 4-obs), leaving **74.7%** unexplained.
     - `TPI_raw_norm`: **$-0.235\,[-0.667, +0.199]\,\sigma$** (indistinguishable from zero), explaining **8.5%** of the 3-product observed trend ($-2.76\,\sigma$; 8.7% of 4-obs), leaving **91.5%** unexplained.
   - Included the full `S0`/`S1a`/`S1b`/`S1c`/`S2` table showing the ~36–41% internal-IPO share of the $-0.342\,\text{K}$ Southern Ocean gap and labeling all Southern Ocean adjustments strictly as **conditional what-if scenarios** (`S1a`/`S1b`: $-0.89$ to $-1.01\,\sigma$ [30.1–34.1%] on `EOF_obs_pacsub`, $-0.30$ to $-0.35\,\sigma$ [10.8–12.5%] on `TPI_raw_norm`, still leaving 65.9–89.2% unexplained; `S2`: $-1.154\,\sigma$ [39.1%] / $-0.392\,\sigma$ [14.2%] explicitly demoted as an upper-bound what-if illustration ignoring internal-IPO SO cooling).
2. **Provided exact replacement Issue #11427 `### Which open part does this address?` text** (see **Issue & Repository Metadata Updates** below):
   - Replaced the stale `"about 15-40%"` statement with the baseline CMIP10 shares (`25.3%` on fixed observed EOF1 / `8.5%` on raw TPI; `74.7–91.5%` unexplained), followed by the clearly labeled conditional Southern Ocean what-if scenario (`33–34%` / `12–13%` after removing the ~36–41% internal-IPO SO share + $1.70\times$ ITCZ factor; `39%` / `14%` upper-bound illustration ignoring internal-IPO SO cooling).

---

## Round 2 Reviewer Request 3: Add reproducible script(s) building all EOF patterns and embedded per-member series from public source files

> *"3. Please add the script or scripts that build the EOF patterns and the per-member series embedded in verify.py from the public source files, since verify.py starts from those precomputed numbers and the EOF-based results cannot currently be checked from the materials (the raw tripole trends for GISS-E2-1-G did reproduce from the Zenodo file)."*

### What was added & verified
1. **Added [`build_ipo_data.py`](build_ipo_data.py)** (Python 3 stdlib, `numpy`, `scipy`, `netCDF4`), while preserving [`verify.py`](verify.py) as 100% offline (stdlib + `numpy` + `scipy` only, zero network calls, ~1.5 s).
2. **`build_ipo_data.py` reconstructs every EOF pattern and every array embedded in `verify.py` directly from official public NetCDF archives:**
   - **10 CMIP5/CMIP6 LEs (481 members) & 3 preprocessed obs datasets:** Zenodo `10.5281/zenodo.20074749` (`NCOMMS-25-54711-T_DATA.zip`). Built-in `--download` implements a ZIP64 HTTP Range central-directory reader so any subset of models (e.g., `--models GISS-E2-1-G,MIROC6`) can be fetched and verified in seconds without downloading the entire 10.7 GB archive. All 13 extracted NetCDFs matched `verify.py`'s embedded SHA-256 hashes bit-for-bit.
   - **Extended monthly NOAA ERSSTv5 (1854–2026):** NOAA PSL `https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v5/sst.mnmean.nc`.
   - **Kaplan Extended SST v3 (1856–2026):** Columbia IRI/LDEO `https://iridl.ldeo.columbia.edu/SOURCES/.KAPLAN/.EXTENDED/.v3/.ssta/data.nc` (bit-for-bit SHA-256 match).
   - **ETIN-MIP (9 coupled GCMs):** Zenodo `10.5281/zenodo.3362615` (`ETIMMIP_long_term_mean.zip`).
   - **Dong et al. (2026) CESM1-SOM (6 runs):** Zenodo `10.5281/zenodo.19055349` (all 6 files bit-for-bit SHA-256 match).
   - **CMIP6 DAMIP (`hist-GHG`, `hist-aer`, `hist-nat`, `ssp245-GHG`, `ssp245-aer`, `hist-stratO3`) & historical `Amon/ts` validation (429 NetCDF files, 255 realizations across 9 models):** ESGF ORNL/Globus bridge `https://esgf-node.ornl.gov/esgf-1-5-bridge/`.
3. **Full end-to-end parity verification (`python3 -W error build_ipo_data.py --data-dir <data> --components all --verify-against verify.py --save-eofs <eofs.npz> --out-json <out.json> --unified-obs-eof-audit`):**
   - Completed in **231.5 s** with **exit code 0 and zero warnings** under `-W error`, verifying all **21 local Zenodo & observational source archive SHA-256 hashes bit-for-bit**, saving all **75 EOF spatial pattern / projection weight / variance fraction / ocean-mask arrays** to `.npz`, and matching every component embedded in `verify.py`:

| Rebuilt Component (from public NetCDFs) | Scope Verified Against `verify.py` `DATA_B64` | Max Abs Error | Status |
|---|---|---|---|
| Source archive SHA-256 provenance | 21 local Zenodo (`20074749`, `19055349`) & obs source files | Bit-for-bit | PASS |
| Observed ERSSTv5 EOF1 scalars & LP series | `ersst_tpi_sd_C`, `alpha_unif_obs_{gm,lin}`, `spatial_mean_obs_{gm,lin}`, 104-yr LP TPI | `0.000100` (1 ULP of 4-dec storage) | PASS |
| Pooled internal SO SD (`so_int_sd_pooled`) | 10-model RMS across 481 members (`0.1623` vs. `0.1623 K`) | `0.000000` | PASS |
| 4 Observational SST products (`obs_4`) | `ERSSTv5` (`3.15e-6`), `HadISST1` (`2.10e-6`), `COBE-SST2` (`3.03e-6`), `Kaplan-v3` (`3.77e-15`) | `<= 3.15e-6` | PASS |
| Extended ERSSTv5 5-window trends (1979–2020..2025) | `C` (`0.0000`) & `sig` (`0.000`) | `0.0000 °C` / `0.000 σ` | PASS |
| **10 CMIP5/CMIP6 LEs (all EOFs & member trends)** | **10 models, 481 members, 5,291 trends across 11 definitions** (`TPI_*`, `EOF_LW26_lin`, `EOF_GMSST`, `EOF_int_*`, `EOF_obs_*`), all 30 model EOFs, `gen`, `tpi_raw_sd_tot`, mode index (`m=1/2`), ens-mean series, internal slopes, remote trends, algebraic leakage terms, ANOVA % | **`0.000100`** (trends & metadata, 1 ULP of 4-dec rounding) | PASS |
| ETIN-MIP (9 coupled GCMs) | `pr_star_ctl`, `stoa`/`ntoa` responses, all 5 `gamma` slopes | `5.33e-14` | PASS |
| Dong et al. (2026) CESM1-SOM (6 runs) | `pr_star_ctl`, `sep_box_C`, responses, all 3 `gamma` slopes | `5.37e-09` | PASS |
| Historical `Amon/ts` vs. Zenodo SST validation | `CanESM5` & `IPSL-CM6A-LR` (`best_match_member`, `annual_tpi_r`, `annual_tpi_rmse_K`) | `6.75e-16` | PASS |
| CMIP6 DAMIP (9 models, incl. `pf` & `ssp245` ext.) | **222 realizations** $\times$ 7 annual series (`tpi`, `proj_pac`, `r1`, `r2`, `r3`, `so_pac`, `dsstx`) | **`0.000000`** | PASS |
| CMIP6 `hist-stratO3` (4 models, incl. `pf`) | **33 realizations** $\times$ 4 annual series (`tpi`, `proj_pac`, `so_pac`, `dsstx`) | **`0.000000`** | PASS |

4. **Transparent ERSSTv5 low-pass window audit (`--unified-obs-eof-audit`):**
   - Rebuilding from source revealed that `EOF_obs_pacsub`, `alpha_unif_obs_{gm,lin}`, `algebraic`, and global-`ts` archives (`DAMIP`, `ETIN-MIP`, `Dong2026`) used Zenodo's pre-filtered (1854–2023) `ersst_lowpass[1920:2023]` for ERSSTv5 EOF1, whereas `EOF_obs_gmsub`, `EOF_obs_dtlin`, `ensmean_obs_gmsub`, and `obs_4` used Zenodo's `ersst_annual[1920:2023]` Butterworth-filtered on 1920–2023.
   - Because unifying both onto the 1854–2023 pre-filtered ERSSTv5 EOF1 shifts the 10-LE MMM by only **`+0.0073 sigma`** (`EOF_obs_gmsub`: `-0.7386` vs. `-0.7459`) and **`-0.0194 sigma`** (`EOF_obs_dtlin`: `+0.5547` vs. `+0.5741`)—leaving every classification and rounded headline completely unchanged—we kept `verify.py` bit-for-bit aligned with Round 1 reviewed figures and added `--unified-obs-eof-audit` to report this sensitivity transparently.
5. **Fast spot-check & fresh HTTP Range download verified:**
   - Local 2-model spot-check (`--components obs,le10 --models GISS-E2-1-G,MIROC6 --verify-against verify.py --unified-obs-eof-audit`) passes in **11.6 s** (`trends max_err = 0.000100`, `meta/alg/slopes max_err = 0.000000`, 0 warnings under `-W error`).
   - Fresh empty-directory `--download --components le10 --models GISS-E2-1-G --verify-against verify.py` verified end-to-end via HTTP Range extraction from Zenodo `20074749` (CRC32 + parity verified, exit 0).
   - Offline `cd /tmp && python3 -I -W error verify.py` passes in **~1.5 s** (0 warnings, exit 0).

---

## Issue & Repository Metadata Updates (Exact Replacement Text for Issue #11427)

Before posting `/recheck` on Issue #11427, apply the following synchronized updates to the repository and the GitHub issue body/title:

### 1. Repository Files (`TianyuCodings/physics-commons-solutions/PC-003265/`)
- Replace the stale folder `PC-003265/README.md` with the revised [`README.md`](README.md).
- Update `PC-003265/submission/` (or folder root, matching repo layout) with [`SOLUTION.md`](SOLUTION.md), [`CHANGES.md`](CHANGES.md), [`verify.py`](verify.py), and the newly added [`build_ipo_data.py`](build_ipo_data.py).
- Update `### Materials` on Issue #11427 to the newly committed SHA permalink.

### 2. Replacement Issue #11427 Title
```text
[PC-3265] Solution: 1979-2022 forced IPO in 10 CMIP LEs: -0.75 sigma (fixed obs/GMSST EOF), -0.43 (lin-dt TPI), not sig. on internal GM-sub EOF (-0.38) & raw TPI (-0.24); +1.05 leakage on fixed obs lin-EOF
```

### 3. Replacement `### Which open part does this address?`
```markdown
The real-world forced 1979–2022 IPO trend remains open, and even within CMIP5/CMIP6 its sign and statistical distinguishability from zero depend on the index definition (model-internal global-mean-removed EOF1 at -0.38 sigma and standard raw TPI at -0.24 sigma are indistinguishable from zero, whereas fixed observed/GMSST-regressed EOF1 at -0.75 sigma and linearly detrended TPI at -0.43 sigma are significantly negative). Against 3-product observations (-2.76 to -2.95 sigma), baseline unadjusted CMIP10 forced means explain only 25.3% (fixed observed EOF1, -0.75 sigma) or 8.5% (raw TPI, -0.24 sigma), leaving 74.7–91.5% unexplained; even under a labeled conditional Southern Ocean what-if scenario after removing the ~36–41% internal-IPO share of the Southern Ocean gap and applying Dong et al. (2026)'s 1.70x ITCZ factor (33–34% on fixed observed EOF1, 12–13% on raw TPI), 66–88% remains unexplained (and even an upper-bound what-if illustration ignoring internal-IPO Southern Ocean cooling at 39% / 14% still leaves 61–86% unexplained). Post-1979 CMIP6 DAMIP aerosol IPO responses also diverge in sign across models (-1.19 to +1.46 sigma).
```

### 4. Replacement `### Notes`
```markdown
Every sign and magnitude must be stated index by index across the 10 definitions audited over 1979–2022:
- **Significantly negative (4/10):** gridpoint GMSST-regressed EOF (`EOF_GMSST` = -0.755 ± 0.082 sigma, 10/10 negative), fixed observed ERSSTv5 EOF1 (`EOF_obs_pacsub` = -0.747 sigma, `EOF_obs_gmsub` = -0.746 sigma, 9/10 negative), and 1920–2023 linearly detrended Henley TPI (`TPI_dtlin` = -0.426 ± 0.160 sigma, p = 0.0257, 9/10 negative — linear detrending does not make TPI non-significant or positive because zero-sum TPI has zero uniform warming leakage and instead removes a positive 104-yr secular TPI drift).
- **Not distinguishable from zero at 95% (5/10):** model-internal global-mean-removed EOF1 (`EOF_int_gmsub` = -0.377 ± 0.218 sigma, 95% CI [-0.870, +0.116]), standard raw TPI (`TPI_raw_norm` = -0.235 ± 0.191 sigma, 95% CI [-0.668, +0.198]; `TPI_raw_C` = -0.077 °C), Lin & Watanabe concatenated linearly detrended EOF (`EOF_LW26_lin` = -0.357 ± 0.366 sigma), and linearly detrended model-internal EOF1 (`EOF_int_dtlin` = +0.687 ± 0.335 sigma, 95% CI [-0.070, +1.443]).
- **Significantly positive (1/10):** fixed linearly detrended observed ERSSTv5 EOF1 (`EOF_obs_dtlin` = +0.574 ± 0.128 sigma, 10/10 positive), driven by +1.046 sigma/44 yr of uniform concave-up global-warming leakage into that specific non-zero-mean observed EOF pattern.

Baseline unadjusted CMIP10 forced means (25.3% of 3-obs on `EOF_obs_pacsub`, 8.5% on `TPI_raw_norm`; 74.7–91.5% unexplained) are the only unconditional model-forced estimates reported. Because inverting our 10-LE internal covariance shows that a negative internal IPO realization alone accounts for ~36–41% of the -0.342 K observed-minus-CMIP Southern Ocean gap (30.5–36.8% on TPI; cross-estimator sensitivity 11–41% on `EOF_obs_pacsub` and 6–37% on `TPI_raw_norm`), and transferring equilibrium TOA ETIN-MIP sensitivities and Dong et al. (2026)'s 1.70x equatorial ITCZ factor linearly to IPO indices is an assumption, all Southern Ocean-adjusted figures (`S1a`/`S1b`/`S1c`/`S2`) are strictly labeled conditional what-if scenarios (`S2` at -1.154 sigma / 39.1% is an upper-bound illustration ignoring internal-IPO Southern Ocean cooling).

The DAMIP single-forcing numbers rest on 3–15 realizations per model across 9 models (3 models for 1979–2022 `hist+ssp245`), with single-forcing sums differing from `ALL` by 0.14–1.08 sigma in finite ensembles.

**End-to-end reproducibility:** The materials now include both `build_ipo_data.py` (stdlib, `numpy`, `scipy`, `netCDF4`), which downloads (including HTTP Range single-model extraction from Zenodo `10.5281/zenodo.20074749`) and builds all observed/per-model EOF spatial patterns and every per-member series/trend array directly from the public Zenodo, NOAA PSL, Columbia IRI/LDEO, and ESGF ORNL/Globus NetCDF files (`--verify-against verify.py` confirms bit-for-bit SHA-256 provenance across 21 local files plus parity across all 4 obs products to <= 3.15e-6, 10 LEs / 5,291 member trends to <= 0.0001, ETIN-MIP to 5.33e-14, Dong2026 to 5.37e-9, and all 255 DAMIP + `hist-stratO3` realizations to 0.000000; `--unified-obs-eof-audit` reports the +0.0073 / -0.0194 sigma sensitivity to unifying the two ERSSTv5 low-pass windows), and the standalone offline `verify.py` (stdlib, `numpy`, `scipy` only; zero network; ~1.5 s). The full write-up is in `SOLUTION.md`, synchronized with the folder `README.md`.
```

### 5. Replacement `### Result` (3,436 chars < 3,500-char issue limit; replaces truncated live block)
```markdown
Across 10 CMIP5/CMIP6 LEs (481 members, 1920–2023; `10.5281/zenodo.20074749`), 9 CMIP6 DAMIP models (255 members: 222 `hist-GHG`/`hist-aer`/`hist-nat` + `ssp245`, 33 `hist-stratO3`), 9 ETIN-MIP GCMs (`10.5281/zenodo.3362615`), 6 CESM1-SOM runs (`10.5281/zenodo.19055349`), and 4 obs SST products (ERSSTv5, HadISST1, COBE-SST2, Kaplan v3), we establish four results for the 1979–2022 forced IPO trend (positive with Henley et al. 2015 TPI, 10-yr Butterworth LP; units $\sigma/44\,\text{yr}$ unless noted):

1. **Index-by-index 10-LE forced trend (no single definition-independent sign holds):**
   - **Sig. negative (4/10, $p \le 0.026$, 9–10/10 neg):** `EOF_GMSST` **$-0.755\pm0.082$** (95% CI $[-0.941,-0.570]$, 10/10, $\hat\tau=0.207$); fixed obs `EOF_obs_pacsub` **$-0.747\pm0.145$** ($[-1.075,-0.419]$, 9/10) and `EOF_obs_gmsub` **$-0.746\pm0.144$** (9/10); lin.-detrended `TPI_dtlin` **$-0.426\pm0.160$** ($[-0.787,-0.065]$, $p=0.0257$, 9/10 — zero-sum TPI has zero uniform leakage and removes $+0.160$ secular drift).
   - **Indistinguishable from 0 at 95% (5/10):** internal GM-removed `EOF_int_gmsub` **$-0.377\pm0.218$** ($[-0.870,+0.116]$, $p=0.118$, 8/10 neg); raw `TPI_raw_norm` **$-0.235\pm0.191$** ($[-0.668,+0.198]$, 6/10; `TPI_raw_C` $-0.077\,^\circ\text{C}$); `EOF_LW26_lin` **$-0.357\pm0.366$** ($\hat\tau=1.158$); `EOF_int_dtlin` **$+0.687\pm0.335$** ($[-0.070,+1.443]$).
   - **Sig. positive (1/10):** fixed obs lin.-detrended `EOF_obs_dtlin` **$+0.574\pm0.128$** ($[+0.285,+0.864]$, 10/10 pos), from $+1.046$ uniform warming leakage ($+2.533\,\sigma/\text{K} \times +0.413\,\text{K}$).

2. **CMIP6 DAMIP attribution (9 models, 255 members):** `hist-GHG` weakens $\Delta\text{SST}_x$ ($-0.118\,^\circ\text{C}$ 1979–2014, 9/9; $-0.107\,^\circ\text{C}$ 1979–2020, 8/9) and warms `SO_pac` ($+0.629\,\text{K}$, 9/9), with lobe cancellation giving null TPI ($+0.165\pm0.159$) and non-sig. `ObsProj_pacsub` ($-0.192\pm0.152$). `hist-aer` reverses from positive 1950–1979 (`ObsProj_pacsub` $+0.442\pm0.122/30\,\text{yr}$, $p=0.0068$, 8/9) to near-zero post-1979 (`TPI` $+0.105\pm0.263$) with sign divergence ($-1.19$ to $+1.46$), driving **73.3%** of combined TPI variance ($r=+0.865$ vs. `ALL`, 5 LEs). `hist-nat` is near zero; `hist-stratO3` cools `SO_pac` ($-0.080\,\text{K}$) with non-sig. IPO ($-0.29$ to $-0.31$).

3. **Causal teleconnections & internal-IPO SO share:** ETIN-MIP ($n=8$) gives causal SO$\to$IPO slopes $\gamma_{\text{Proj}}=+0.700\pm0.068$ (8/8) and $\gamma_{\text{TPI}}=+0.270\pm0.090\,\sigma/\text{K}$ (7/8), $2.8\text{--}5.7\times$ below confounded 10-LE slopes; CESM1-SOM fixes amplify responses $1.64\text{--}4.10\times$. Inverting 10-LE covariance ($\sigma_{\text{SO}}=0.1623\,\text{K}$) shows negative internal IPO accounts for **36.4–41.3%** of the $-0.342\,\text{K}$ `SO_pac` gap on `EOF_obs_pacsub` (30.5–36.8% on TPI; estimator range 11–41% / 6–37%).

4. **Baseline vs. conditional what-if scenarios (vs. 3-obs $-2.95$ / $-2.76$):** **Baseline CMIP10 (`S0`)** explains **25.3%** (`EOF_obs_pacsub` $-0.747$) or **8.5%** (`TPI_raw_norm` $-0.235$), leaving **74.7–91.5%** unexplained. **Conditional what-if `S1b`** (int-IPO SO removed + $1.70\times$ ITCZ) gives $-1.005$ (**34.1%**, 65.9% unexpl.) / $-0.345$ (**12.5%**, crosses 0, 87.5% unexpl.); upper-bound illustration `S2` (100% SO forced, ignoring int-IPO cooling) gives $-1.154$ (39.1%) / $-0.392$ (14.2%). Full tables in `SOLUTION.md`.
```

### 6. Replacement `### Sources used` (2,537 chars < 3,000-char issue limit; replaces 8-item excerpt)
```markdown
1. Lin, Y.-C., & Watanabe, M. (2026). *Nat. Commun.*, 17, 6930. `https://doi.org/10.1038/s41467-026-73763-0` (PMC13389187; Zenodo `10.5281/zenodo.20074749`).
2. Heede, U. K., & Fedorov, A. V. (2023). *GRL*, 50, e2022GL101020. `https://doi.org/10.1029/2022GL101020`.
3. Dittus, A. J., et al. (2021). *Earth's Future*, 9, e2021EF002249. `https://doi.org/10.1029/2021EF002249`.
4. Watanabe, M., et al. (2024). *Nature*, 630, 315–324. `https://doi.org/10.1038/s41586-024-07452-7`.
5. Dong, Y., et al. (2024). *GRL*, 51, e2024GL112020. `https://doi.org/10.1029/2024GL112020` (PMC11583549).
6. Dong, Y., et al. (2026). *Sci. Adv.*, 12, eaed1936. `https://doi.org/10.1126/sciadv.aed1936` (PMC13240171; Zenodo `10.5281/zenodo.19055349`).
7. Kang, S. M., et al. (2020). *Sci. Adv.*, 6, eabd3021. `https://doi.org/10.1126/sciadv.abd3021` (PMC7679156; Zenodo `10.5281/zenodo.3362615`).
8. Kang, S. M., et al. (2023). *PNAS*, 120, e2300881120. `https://doi.org/10.1073/pnas.2300881120` (PMC10372617).
9. Kang, S. M., et al. (2026). *PNAS*, 123, e2522161123. `https://doi.org/10.1073/pnas.2522161123` (PMC12933147).
10. Roach, L. A., et al. (2023). *GRL*, 50, e2023GL105948. `https://doi.org/10.1029/2023GL105948`.
11. Schmidt, G. A., et al. (2023). *GRL*, 50, e2023GL106530. `https://doi.org/10.1029/2023GL106530`.
12. Rye, C. D., et al. (2020). *GRL*, 47, e2019GL086892. `https://doi.org/10.1029/2019GL086892`.
13. Dong, Y., et al. (2022). *GRL*, 49, e2022GL101249. `https://doi.org/10.1029/2022GL101249`.
14. Swart, N. C., et al. (2023). *GMD*, 16, 7289–7309. `https://doi.org/10.5194/gmd-16-7289-2023`.
15. Wills, R. C. J., et al. (2022). *GRL*, 49, e2022GL100011. `https://doi.org/10.1029/2022GL100011`.
16. Henley, B. J., et al. (2015). *Clim. Dyn.*, 45, 3077–3090. `https://doi.org/10.1007/s00382-015-2525-1`.
17. Bonfils, C., & Santer, B. D. (2011). *Clim. Dyn.*, 37, 1457–1468. `https://doi.org/10.1007/s00382-010-0920-1`.
18. Frankignoul, C., Gastineau, G., & Kwon, Y.-O. (2017). *J. Clim.*, 30(24), 9871–9895. `https://doi.org/10.1175/JCLI-D-17-0009.1`.
19. **Public Data Archives (`build_ipo_data.py`):** Zenodo `https://doi.org/10.5281/zenodo.20074749`, `https://doi.org/10.5281/zenodo.3362615`, `https://doi.org/10.5281/zenodo.19055349`; NOAA PSL ERSSTv5 (`https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v5/sst.mnmean.nc`); Kaplan v3 (`https://iridl.ldeo.columbia.edu/SOURCES/.KAPLAN/.EXTENDED/.v3/.ssta/data.nc`); ESGF ORNL DAMIP (`https://esgf-node.ornl.gov/esgf-1-5-bridge/`).

Full citations and access details in `SOLUTION.md`.
```
