# PC-3265 (PC-003265): Sign, magnitude, and external drivers of the forced Interdecadal Pacific Oscillation response

> **Note:** This folder `README.md` is synchronized with the revised [`submission/SOLUTION.md`](submission/SOLUTION.md), [`submission/verify.py`](submission/verify.py), [`submission/build_ipo_data.py`](submission/build_ipo_data.py), and [`submission/CHANGES.md`](submission/CHANGES.md) for Physics Commons Issue #11427 (Revision Round 2). It supersedes the earlier pre-revision folder README.

## Contents

- [`submission/SOLUTION.md`](submission/SOLUTION.md) — Complete write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`).
- [`submission/verify.py`](submission/verify.py) — Standalone **offline** verification script (Python 3 standard library, `numpy`, `scipy` only; zero network calls; ~1.5 s). Recomputes every statistic, 10-index classification, DerSimonian–Laird + HKSJ meta-analysis, algebraic detrending-leakage closure, live 10-yr Butterworth filtering of 255 CMIP6 DAMIP realizations, causal vs. internal teleconnection ratios, bivariate internal SO–IPO separation, and 100,000-draw Monte Carlo baseline vs. labeled conditional what-if scenarios.
- [`submission/build_ipo_data.py`](submission/build_ipo_data.py) — End-to-end reproducible **EOF & data builder** (Python 3 standard library, `numpy`, `scipy`, `netCDF4`). Reconstructs all observed and per-model EOF spatial patterns and all per-member series / trend arrays embedded in `submission/verify.py` directly from the public Zenodo, NOAA PSL, Columbia IRI/LDEO, and ESGF ORNL/Globus NetCDF archives, with built-in `--download` (including HTTP Range selective extraction of individual models from the 10.7 GB Zenodo archive) and `--verify-against submission/verify.py` parity + SHA-256 provenance checking.
- [`submission/CHANGES.md`](submission/CHANGES.md) — Point-by-point response to all reviewer requests on Issue #11427, end-to-end builder parity verification summary, and synchronized replacement metadata for the GitHub issue.

---

## Result (Index-by-Index Summary)

Across 10 CMIP5/CMIP6 Large Ensembles (**481 realizations**, 1920–2023; Zenodo `10.5281/zenodo.20074749`), 9 CMIP6 DAMIP single-forcing models (**255 realizations**: 222 `hist-GHG`/`hist-aer`/`hist-nat` plus 33 `hist-stratO3`, including continuous `ssp245-GHG`/`ssp245-aer` extensions through 2023), 9 coupled ETIN-MIP GCMs (`10.5281/zenodo.3362615`), 6 CESM1 slab-ocean perturbation runs (`10.5281/zenodo.19055349`), and 4 official observational SST datasets (ERSSTv5, HadISST1, COBE-SST2, Kaplan v3), we establish four quantitative results for the 1979–2022 externally forced Interdecadal Pacific Oscillation (IPO) trend (oriented positive with the Henley et al. 2015 Tripole Index, TPI, 10-yr Butterworth low-pass filtered):

### 1. Index-by-index sign, magnitude, and detrending/pattern dependence across 10 CMIP LEs (481 members)

No single definition-independent sign or magnitude holds across all common IPO operators:

| IPO Definition (1979–2022, $\sigma/44\,\text{yr}$ unless noted) | Class (95% CI) | 10-LE MMM $\pm$ SE | 95% CI ($t_9$) | $p_{\text{MMM}}$ | DL-RE (HKSJ 95% CI) | $\hat\tau$ | $I^2$ | Neg / 10 | CMIP5 / CMIP6 |
|---|---|---:|---|---:|---|---:|---:|---:|---:|
| `EOF_GMSST` (GMSST-reg. model EOF) | **Sig. neg.** | $-0.755 \pm 0.082$ | $[-0.941, -0.570]$ | $<0.0001$ | $-0.758\,[-0.944, -0.572]$ | $0.207$ | $70.1\%$ | **10/10** | $-0.607 / -0.819$ |
| `EOF_obs_pacsub` (fixed ERSSTv5 EOF1, Pac-sub) | **Sig. neg.** | $-0.747 \pm 0.145$ | $[-1.075, -0.419]$ | $0.0006$ | $-0.738\,[-1.064, -0.412]$ | $0.411$ | $91.5\%$ | **9/10** | $-0.654 / -0.787$ |
| `EOF_obs_gmsub` (fixed ERSSTv5 EOF1, GM-sub) | **Sig. neg.** | $-0.746 \pm 0.144$ | $[-1.071, -0.421]$ | $0.0006$ | $-0.737\,[-1.060, -0.414]$ | $0.404$ | $91.1\%$ | **9/10** | $-0.655 / -0.785$ |
| `TPI_dtlin` (Henley TPI, 1920–2023 lin. detrended) | **Sig. neg.** | $-0.426 \pm 0.160$ | $[-0.787, -0.065]$ | $0.0257$ | $-0.419\,[-0.777, -0.061]$ | $0.397$ | $88.7\%$ | **9/10** | $-0.293 / -0.483$ |
| `EOF_int_gmsub` (model-internal EOF1, GM-sub) | Indist. from 0 | $-0.377 \pm 0.218$ | $[-0.870, +0.116]$ | $0.1180$ | $-0.347\,[-0.832, +0.138]$ | $0.601$ | $94.3\%$ | 8/10 | $-0.376 / -0.377$ |
| `TPI_raw_norm` (standard Henley TPI, raw norm.) | Indist. from 0 | $-0.235 \pm 0.191$ | $[-0.668, +0.198]$ | $0.2511$ | $-0.233\,[-0.668, +0.202]$ | $0.526$ | $93.8\%$ | 6/10 | $-0.173 / -0.261$ |
| `TPI_raw_C` (standard Henley TPI, $^\circ\text{C}/44\,\text{yr}$) | Indist. from 0 | $-0.077 \pm 0.057$ | $[-0.205, +0.051]$ | $0.2062$ | $-0.076\,[-0.205, +0.052]$ | $0.164$ | $94.4\%$ | 6/10 | $-0.064 / -0.083$ |
| `EOF_LW26_lin` (LW26 concatenated lin.-dt EOF) | Indist. from 0 | $-0.357 \pm 0.366$ | $[-1.185, +0.471]$ | $0.3545$ | $-0.376\,[-1.219, +0.466]$ | $1.158$ | $98.3\%$ | 7/10 | $-0.487 / -0.302$ |
| `EOF_int_dtlin` (model-internal EOF1, lin. dt.) | Indist. from 0 | $+0.687 \pm 0.335$ | $[-0.070, +1.443]$ | $0.0704$ | $+0.715\,[-0.015, +1.445]$ | $0.791$ | $96.4\%$ | 2/10 | $+0.483 / +0.774$ |
| `EOF_obs_dtlin` (fixed ERSSTv5 EOF1, lin. dt.) | **Sig. pos.** | $+0.574 \pm 0.128$ | $[+0.285, +0.864]$ | $0.0015$ | $+0.579\,[+0.290, +0.868]$ | $0.360$ | $88.3\%$ | **0/10** | $+0.513 / +0.600$ |

Key algebraic mechanisms separating these 10 definitions:
- **Fixed observed EOF (`EOF_obs_dtlin`) uniform nonlinear-warming leakage:** The linearly detrended ERSSTv5 EOF1 has non-zero spatial mean ($\alpha_{\text{unif,lin}} = +2.533\,\sigma/\text{K}$ vs. $+0.435\,\sigma/\text{K}$ for GMSST-regressed ERSSTv5 EOF1). Multiplying by the $+0.413\,\text{K}/44\,\text{yr}$ concave-up 1979–2022 global-mean SST residual left by 1920–2023 linear detrending injects **$+1.046\,\sigma/44\,\text{yr}$** of uniform warming leakage ($+1.320\,\sigma$ total shift vs. `EOF_obs_gmsub`), flipping all 10/10 models positive on `EOF_obs_dtlin` ($+0.574 \pm 0.128\,\sigma$). In `EOF_LW26_lin`, the 3 non-swapped ($m=1$) models shift by $+1.374\,\sigma$ relative to `EOF_GMSST` (flipping MIROC6 from $-0.80\,\sigma$ to $+1.63\,\sigma$ and MPI-ESM-LR from $-0.65\,\sigma$ to $+0.71\,\sigma$), while mode-swapping ($m=2$) in the remaining 7 models inflates structural heterogeneity $\hat\tau$ by $5.6\times$ ($1.158$ vs. $0.207$).
- **Linearly detrended TPI (`TPI_dtlin`) is significantly negative ($-0.426\,\sigma$, 9/10 negative, $p = 0.0257$):** Linear detrending does *not* make TPI non-significant or positive. Because TPI is a zero-sum spatial contrast ($\alpha_{\text{unif,TPI}} \equiv 0$), linear detrending injects zero uniform warming leakage and instead removes each model's positive 104-year secular TPI drift ($+0.160 \pm 0.064\,\sigma/44\,\text{yr}$, positive in 8/10 models), shifting 8/10 models more negative (mean $-0.191 \pm 0.055\,\sigma$).
- **Model-internal global-mean-removed EOF1 (`EOF_int_gmsub`) is indistinguishable from zero ($-0.377 \pm 0.218\,\sigma$, 95% CI $[-0.870, +0.116]$, $p = 0.1180$):** Replacing the fixed observed ERSSTv5 pattern with each model's own internal EOF1 shifts 9/10 models positively relative to `EOF_obs_gmsub` (mean $+0.369 \pm 0.097\,\sigma$, $r = +0.906$ with `TPI_raw_norm`) and expands inter-model heterogeneity ($\hat\tau = 0.601$ vs. $0.404$).

### 2. Single-forcing attribution (CMIP6 DAMIP, 9 models, 255 realizations)

- **GHG (`hist-GHG`, $k=9$):** Weakens equatorial $\Delta\text{SST}_x$ ($-0.118 \pm 0.030\,^\circ\text{C}/44\,\text{yr}$ over 1979–2014, 9/9 negative, $p=0.0045$; $-0.107 \pm 0.032\,^\circ\text{C}$ over 1979–2020, 8/9 negative, $p=0.0101$) and warms the Pacific-sector Southern Ocean ($+0.629 \pm 0.093\,\text{K}$, 9/9 positive, $p=0.0001$). Because $R_1 (+0.866\,^\circ\text{C}) > R_2 (+0.841\,^\circ\text{C}) > R_3 (+0.721\,^\circ\text{C})$, opposite extratropical lobes nearly cancel on TPI ($+0.165 \pm 0.159\,\sigma$, 5/9 positive) and lean non-significantly negative on `ObsProj_pacsub` ($-0.192 \pm 0.152\,\sigma$, 7/9 negative; $-0.479 \pm 0.324\,\sigma$, 3/3 negative over 1979–2022 `hist+ssp245`).
- **Aerosols (`hist-aer`, $k=9$):** Strong epoch reversal from significantly **positive** IPO during 1950–1979 (`ObsProj_pacsub` $+0.442 \pm 0.122\,\sigma/30\,\text{yr}$, $p=0.0068$, 8/9 positive; `TPI` $+0.289 \pm 0.134\,\sigma$) to a near-zero multi-model mean after 1979 (`TPI` $+0.105 \pm 0.263\,\sigma$; `ObsProj_pacsub` $+0.081 \pm 0.218\,\sigma$; $\Delta\text{SST}_x = -0.021 \pm 0.028\,^\circ\text{C}$) with wide inter-model sign divergence ($-1.19\,\sigma$ in MIROC6 to $+1.46\,\sigma$ in BCC-CSM2-MR). Aerosols account for **73.3%** of combined (`GHG`+`AER`) inter-model TPI variance ($\text{SD}_{\text{AER}} = 0.789\,\sigma$ vs. $\text{SD}_{\text{GHG}} = 0.476\,\sigma$, $r = -0.120$), and `GHG + AER` correlates with independent `ALL`-forcing TPI across 5 overlapping LEs at $r = +0.865$.
- **Natural (`hist-nat`, $k=8$) and stratospheric ozone (`hist-stratO3`, $k=4$, 33 members):** Over 1979–2020, `hist-nat` is near zero (`TPI` $-0.064 \pm 0.139\,\sigma$, `ObsProj_pacsub` $-0.092 \pm 0.108\,\sigma$, $\Delta\text{SST}_x = +0.042 \pm 0.013\,^\circ\text{C}$, `SO_pac` $= +0.147 \pm 0.059\,\text{K}$); `hist-stratO3` cools `SO_pac` ($-0.080 \pm 0.036\,\text{K}$, 3/4 cooling) with non-significant negative IPO tendencies (`TPI` $-0.291 \pm 0.256\,\sigma$, `ObsProj_pacsub` $-0.309 \pm 0.204\,\sigma$).

### 3. Remote ocean teleconnections, two-way confounding, and internal-IPO Southern Ocean share

- **One-way causal sensitivities (ETIN-MIP, $n=8$ models with $\Delta T_{\text{SO,Pac}} < -0.5\,\text{K}$):** Southern Ocean cooling forces a negative IPO at $\gamma_{\text{Proj}} = +0.700 \pm 0.068\,\sigma/\text{K}$ (**8/8 positive**) and $\gamma_{\text{TPI}} = +0.270 \pm 0.090\,\sigma/\text{K}$ (**7/8 positive**; $2.6\times$ weaker due to $R_3$ self-cancellation). Northern extratropical cooling (`ntoa`, 8/8 models) forces a strongly positive IPO ($+1.06 \pm 0.14\,\sigma$ TPI, $+1.07 \pm 0.15\,\sigma$ `ObsProj_pacsub`).
- **Two-way internal confounding:** Within-LE internal SO$\to$IPO regressions ($+1.946 \pm 0.564\,\sigma/\text{K}$ on `ObsProj_pacsub`, $+1.529 \pm 0.589\,\sigma/\text{K}$ on `TPI`) are **$2.78\times$ and $5.66\times$ larger** than causal ETIN-MIP slopes due to tropical-to-SO Rossby-wave confounding.
- **Mean-state bias suppression (Dong et al. 2026 CESM1-SOM):** Removing the double-ITCZ bias (`flux-adjust`) amplifies the IPO response to identical SEP q-flux cooling by **$1.64\times$ (`ObsProj_pacsub`) / $2.53\times$ (`TPI`)** ($1.18\times / 1.81\times$ per K of `SO_pac` cooling); strengthening subtropical low-cloud feedback (`cloud-adjust`) amplifies it by **$2.33\times$ / $4.10\times$**.
- **Internal-IPO share of the observed-minus-CMIP Southern Ocean gap:** Across the 3 full-SO obs products (ERSSTv5, HadISST1, COBE-SST2), the 1979–2022 `SO_pac` trend is $-0.059 \pm 0.058\,\text{K}$ vs. $+0.283 \pm 0.049\,\text{K}$ in the 10-LE forced mean (gap **$-0.342\,\text{K}$**). Inverting the 10-LE internal covariance ($\sigma_{\text{SO}} = 0.1623\,\text{K}$, $\beta_{\text{SO}|\text{Proj}}^{\text{int}} = +0.0640 \pm 0.0186\,\text{K}/\sigma$, $\beta_{\text{SO}|\text{TPI}}^{\text{int}} = +0.0431 \pm 0.0166\,\text{K}/\sigma$) shows that conditioning on the observed negative internal IPO phase alone accounts for **36.4–41.3%** ($-0.124$ to $-0.141\,\text{K}$) of the $-0.342\,\text{K}$ SO gap on `EOF_obs_pacsub` (and **30.5–36.8%** on `TPI_raw_norm`; cross-estimator sensitivity $11\text{--}41\%$ on `EOF_obs_pacsub` and $6\text{--}37\%$ on `TPI_raw_norm`). Treating 100% of the $-0.342\,\text{K}$ gap as forced is therefore invalid.

### 4. Baseline CMIP10 explained shares vs. labeled conditional Southern Ocean what-if scenarios

Observed 1979–2022 IPO trends average $-2.95\,\sigma$ (`EOF_obs_pacsub`) / $-2.76\,\sigma$ (`TPI_raw_norm`) across the 3 full-SO products (4-product mean including Kaplan v3: $-2.70\,\sigma$ / $-2.69\,\sigma$). **Baseline unadjusted CMIP10 (`S0`) is the only unconditional forced estimate reported here.** Because propagating conditional non-IPO internal SO variability ($\sigma_{\text{SO}|\text{IPO}} = 0.152\,\text{K}$) yields a residual SO gap of $-0.216\,[-0.589, +0.162]\,\text{K}$ ($|z| = 1.13$, crossing zero) and linearly transferring equilibrium TOA ETIN-MIP sensitivities and Dong et al. (2026)'s $1.70\times$ equatorial ITCZ factor to IPO indices is an assumption, **all Southern Ocean-adjusted figures (`S1a`/`S1b`/`S1c`/`S2`) are strictly labeled conditional what-if scenarios**:

| Scenario (100,000 MC draws, 3-obs full-SO unless noted) | `EOF_obs_pacsub` ($\sigma/44\,\text{yr}$) [95% CI] | Share of 3-obs ($-2.95\,\sigma$) / Unexpl. | 4-obs Exc. | `TPI_raw_norm` ($\sigma/44\,\text{yr}$) [95% CI] | Share of 3-obs ($-2.76\,\sigma$) / Unexpl. | 4-obs Exc. |
|---|---:|---:|---:|---:|---:|---:|
| **S0. Baseline CMIP10 forced (unadjusted, unconditional)** | **$-0.747\,[-1.074, -0.418]$** | **25.3% / 74.7%** | 1.6% | **$-0.235\,[-0.667, +0.199]$** | **8.5% / 91.5%** | 0.7% |
| **S1a. What-if (1-step int-IPO rem., ETIN only)** | $-0.888\,[-1.310, -0.466]$ | 30.1% / 69.9% | 2.5% | $-0.298\,[-0.753, +0.154]$ | 10.8% / 89.2% | 0.8% |
| **S1a. What-if (1-step int-IPO rem., $+1.70\times$ ITCZ)** | $-0.986\,[-1.557, -0.440]$ | 33.4% / 66.6% | 3.4% | $-0.342\,[-0.836, +0.136]$ | 12.4% / 87.6% | 0.9% |
| **S1b. What-if (Simult. int-IPO rem., ETIN only)** | $-0.894\,[-1.322, -0.465]$ | 30.3% / 69.7% | 2.5% | $-0.299\,[-0.755, +0.154]$ | 10.8% / 89.2% | 0.8% |
| **S1b. What-if (Simult. int-IPO rem., $+1.70\times$ ITCZ)** | **$-1.005\,[-1.610, -0.430]$** | **34.1% / 65.9%** | 3.6% | **$-0.345\,[-0.841, +0.136]$** | **12.5% / 87.5%** | 0.9% |
| *S1b sensitivity (ERSSTv5 SO only, $+1.70\times$ ITCZ)* | $-1.109\,[-1.712, -0.549]$ | 37.6% / 62.4% | 4.5% | $-0.388\,[-0.897, +0.094]$ | 14.0% / 86.0% | 1.1% |
| *S1c sensitivity (Structural $\lambda_{\text{IPO}\to\text{SO}}$, $+1.70\times$)* | $-1.056\,[-1.654, -0.497]$ | 35.8% / 64.2% | 4.0% | $-0.354\,[-0.853, +0.127]$ | 12.8% / 87.2% | 1.0% |
| **S2. Upper-bound what-if (100% SO forced, ETIN only)** | $-0.987\,[-1.407, -0.573]$ | 33.5% / 66.5% | 3.1% | $-0.327\,[-0.777, +0.122]$ | 11.8% / 88.2% | 0.9% |
| **S2. Upper-bound what-if (100% SO forced, $+1.70\times$; ignores int-IPO SO cooling, illustration only)** | $-1.154\,[-1.742, -0.617]$ | 39.1% / 60.9% | 5.0% | $-0.392\,[-0.887, +0.086]$ | 14.2% / 85.8% | 1.1% |

---

## Claim & Which Open Part

- **Claim:** `partial result`
- **Addressed:** Provides an **index-by-index quantification** of the 1979–2022 forced IPO trend across 10 CMIP5/CMIP6 large ensembles (481 members) showing that sign and distinguishability from zero depend on index operator and detrending (4 operators significantly negative, 4 negative but indistinguishable from zero including `EOF_int_gmsub = -0.377 sigma` and standard `TPI_raw_norm = -0.235 sigma`, 1 positive crossing zero, and 1 significantly positive `EOF_obs_dtlin = +0.574 sigma`); constrains aerosol, GHG, natural, and stratospheric-ozone forcing across 9 CMIP6 DAMIP models (255 realizations); and quantifies causal vs. internally confounded SO$\to$IPO teleconnections plus the ~36–41% internal-IPO share of the observed-minus-CMIP Southern Ocean gap.
- **Still open:** Even within CMIP5/CMIP6, the forced sign and magnitude remain index-dependent (`EOF_int_gmsub` and `TPI_raw_norm` cannot be distinguished from zero). Against observations ($-2.76$ to $-2.95\,\sigma$), **baseline unadjusted CMIP10 forced means explain only 25.3% (`EOF_obs_pacsub`) or 8.5% (`TPI_raw_norm`)**, leaving **74.7–91.5%** unexplained; even under the conditional internal-IPO-removed + $1.70\times$ ITCZ Southern Ocean what-if scenario (`S1b`: 34.1% / 12.5%), **65.9–87.5%** remains unexplained (and even the upper-bound `S2` illustration ignoring internal-IPO SO cooling at 39.1% / 14.2% still leaves **60.9–85.8%** unexplained). Post-1979 DAMIP aerosol responses diverge in sign across models ($-1.19$ to $+1.46\,\sigma$), and eddy-resolving, meltwater-forced, flux-adjusted large ensembles do not yet exist in sufficient size to settle the real-world forced trend.

---

## Reproduce

### 1. Offline statistical verification (`verify.py`)

Requires only Python 3 standard library, `numpy`, and `scipy` (zero network calls; completes in ~1.5 s):

```bash
cd /tmp && python3 -I -W error /path/to/PC-003265/submission/verify.py
```

### 2. End-to-end EOF & per-member data reconstruction from public archives (`submission/build_ipo_data.py`)

Requires Python 3 standard library, `numpy`, `scipy`, and `netCDF4`.

**Fast spot-check of individual models (e.g., `GISS-E2-1-G` and `MIROC6`, downloading only ERSSTv5 + requested models via HTTP Range from Zenodo `10.5281/zenodo.20074749`):**

```bash
python3 submission/build_ipo_data.py \
  --data-dir ./pc3265_data \
  --download \
  --components obs,le10 \
  --models GISS-E2-1-G,MIROC6 \
  --save-eofs ./eofs_check.npz \
  --verify-against submission/verify.py \
  --unified-obs-eof-audit
```

**Full end-to-end rebuild & parity check across all components (all 10 CMIP LEs / 481 members, 4 obs products, 9 ETIN-MIP GCMs, 6 Dong et al. 2026 CESM1-SOM runs, 255 CMIP6 DAMIP + `hist-stratO3` realizations, and 2 historical `ts`-vs-SST validations):**

```bash
python3 submission/build_ipo_data.py \
  --data-dir ./pc3265_data \
  --download \
  --components all \
  --save-eofs ./eofs_all.npz \
  --out-json ./rebuilt_data.json \
  --verify-against submission/verify.py \
  --unified-obs-eof-audit
```

See [`submission/SOLUTION.md`](submission/SOLUTION.md) for the complete derivation, full source list, and literature comparison, and [`submission/CHANGES.md`](submission/CHANGES.md) for the full parity audit table and Round 2 revision checklist.
