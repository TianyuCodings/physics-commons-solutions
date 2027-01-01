# Revision Summary — PC-004015 (Issue #12878, Revision 1)

This document provides a point-by-point response to all three reviewer requests on issue `#12878`, listing old vs. new numbers, root-cause diagnostics, code additions, and revised scientific claims.

---

## Response to Request 1 — Like-for-Like Tests Against `MW8_GS`, Per-Bin Benchmark Gaps, and Revised Claims on Cores & FIRE-2

### What Changed
1. **Primary hypothesis tests (Table 3 & `verify.py` Check 6) redone like-for-like against `MW8_GS`:**
   - **Old:** Table 3 tested all simulated pools against the published Júlio et al. (2025) `Obs8` targets (`Mid sig=0.221, med=-10.878 | High sig=0.135, med=-10.843`) using $N_{\rm MC}=1{,}500$.
   - **New:** Table 3 tests all simulated pools like-for-like against our pipeline's own fits to the same 8 classical MW dSphs (`MW8_GS`: `Mid sig=0.202, med=-10.791 | High sig=0.157, med=-10.776`, which are `+0.087 dex` higher in Mid median and `+0.067 dex` higher in High median than `Obs8`), with `Obs8` retained alongside purely as an external methodological cross-check. Tested with $N_{\rm MC}=3{,}000$ in `verify.py`, verified against $N_{\rm MC}=10{,}000$ and 12 independent seeds (`seeds = 107, 207, ..., 1207`, $N_{\rm MC}=2{,}000$ each).

| Model Pool | Old $p_2$ vs `Obs8` (`1500x`: Mid $\sigma$, Mid med, Hi $\sigma$, Hi med) | **New like-for-like $p_2$ vs `MW8_GS`** (`3000x` / `10000x`) | 12-Seed Range on Limiting Metric (`MW8_GS`) |
|---|---|---|---|
| `T2_R0_EDGE6` | `0.000, 0.000, 0.000, 0.000` | **`0.000, 0.000, 0.000, 0.000`** / `0.000, 0.000, 0.000, 0.000` | `0.000` |
| `T2_R1_BroadMpeak` | `0.000, 0.000, 0.162, 0.000` | **`0.000, 0.006, 0.071, 0.000`** / `0.000, 0.007, 0.069, 0.000` | `0.000` |
| `T2_R2_c200+Quench` | `0.095, 0.000, 0.754, 0.000` | **`0.150, 0.000, 0.370, 0.000`** / `0.146, 0.001, 0.365, 0.000` | `0.000` (Mid med `[0.000, 0.003]`) |
| `T2_R3_Tides_Cuspy` | `0.095, 0.487, 0.998, 0.037` | **`0.217, 0.767, 0.697, 0.079`** / `0.213, 0.766, 0.678, 0.074` | Hi med: `[0.064, 0.092]` |
| `T2_R4_Full_Hybrid` | `0.206, 0.811, 0.761, 0.208` | **`0.367, 0.413, 0.944, 0.461`** / `0.342, 0.419, 0.945, 0.456` | Mid $\sigma$: `[0.305, 0.389]`, Hi med: `[0.408, 0.475]` |
| `T2_R4L_Full_Laz20` | `0.113, 0.526, 0.912, 0.107` | **`0.229, 0.745, 0.762, 0.346`** / `0.236, 0.766, 0.761, 0.344` | Mid $\sigma$: `[0.221, 0.266]`, Hi med: `[0.317, 0.360]` |
| `T1_FIRE2_HiRes` | `0.581, 0.494, 0.242, 0.000` | **`0.820, 0.076, 0.049, 0.000`** / `0.844, 0.078, 0.051, 0.000` | Mid med: `[0.064, 0.102]` |
| `T1_FIRE2_AllWk` | `1.000, 0.392, 0.451, 0.086` | **`0.772, 0.063, 0.199, 0.000`** / `0.781, 0.055, 0.188, 0.000` | Mid med: `[0.039, 0.079]` |

2. **Quantitative explanation of the `+0.087 / +0.067` dex median offsets and per-bin benchmark gaps (including `0.245` vs `0.112` dex at `-12.00`):**
   - **Bin `-12.00` (`0.245` vs `0.112` dex):** Directly dissected in `verify.py` Check 2 and `SOLUTION.md` Derivation Sect. 1. `Obs8` (`0.112` dex, $n=3$) contains ONLY tightly constrained outer branches of Fornax (`-10.914 ± 0.036`), Leo I (`-10.782 ± 0.044`), and Sculptor (`-10.701 ± 0.038`). In `MW8_GS`, the **outer-branch-only** scatter at `-12.00` is **`0.092` dex**, closely matching `Obs8`. The jump to `0.245` dex comes from equal-count $N_{\rm bin}=30\text{–}50$ binning placing `r_kin[0]` deep in the core (`0.042 kpc` = $0.06\,R_{1/2}$ for Fornax, `0.020 kpc` = $0.08\,R_{1/2}$ for Sculptor), bringing broad-uncertainty inner downward-hook crossings of Fornax (`r=0.052 kpc`, `-11.074 ± 0.296`) and Sculptor (`r=0.035 kpc`, `-10.907 ± 0.315`) into `-12.00` while Fornax's outer `r_kin[-1]=1.678 kpc` ends at `-11.775` and Leo II enters `-12.00` (`lgbar_max = -11.908` vs `-12.002` in `Obs8`).
   - **Bin `-11.50` (`0.092` vs `0.172` dex, `dMed = +0.185` dex):** `Obs8` has Fornax alone ($n=1$, `-10.950`) because Leo I peaks at `-11.521`, whereas `MW8_GS` has Fornax + Leo I ($n=2$, `-10.765`). Since `-12.00` (`+0.011`) and `-11.75` (`+0.004`) medians agree tightly, `-11.50` drives virtually the entire `+0.067` dex High-regime median offset.
   - **Bin `-13.50` (`0.203` vs `0.063` dex):** `Obs8` has Sextans alone ($n=1$), whereas `MW8_GS` has Draco, Ursa Minor, and Sextans ($n=3$).
   - **Empirical root-cause verification (`generate_mw8_benchmark.py --sensitivity` from raw `Walker_dwarfs`):** Omitting public `binulator_velfuncs.py`'s Milky Way foreground Gaussian component leaves high-weight ($w > 0.5$) tail stars (up to `62.9 km/s` in Fornax, `37.2 km/s` in Sculptor), inflating `binulate_catalog` bin-mean $\sigma_{\rm LOS}$ by `+0.003` to `+0.078` dex in $2\log_{10}(\bar\sigma_{\rm unclip}/\bar\sigma_{3\sigma})$ (and embedded `mw_binned` bin-means by `+0.050` to `+0.121` dex), while using wide flat priors ($\tilde\beta_0, \tilde\beta_\infty \in [-0.95, 0.95]$) vs public `gravsphere_initialise_*.py`'s near-isotropic center ($\tilde\beta_0 \in [-0.01, 0.01]$) raises inferred inner masses. Running our raw-catalog sensitivity sweep confirms:
     - Baseline (`wide`, unclipped): Mid `sig=0.199, med=-10.827` | High `sig=0.147, med=-10.740` | `-12.00 = 0.150`
     - $+3\sigma$ clipping: Mid `sig=0.203, med=-10.899` (`-0.072 dex`, matching `Obs8 = -10.878`) | High `sig=0.144, med=-10.768` | `-12.00 = 0.134`
     - $+3\sigma$ clipping + `read19_iso`: Mid `sig=0.202, med=-10.904` | High `sig=0.145, med=-10.795` | **`-12.00 = 0.116`** (matching `Obs8 = 0.112`).

3. **Revised scientific claims on feedback cores and FIRE-2:**
   - **Feedback cores (`R3` vs `R4`/`R4L`):** Withdrawn the claim that *"only the full cored model passes"* at 5%. Under like-for-like `MW8_GS` targets, cuspy tidally stripped halos (`R3`) pass all four tests at $p_2 > 0.05$ (`p_2 >= 0.074`, failing only a stricter `0.10` threshold on the High median; and passing even at $p_2 > 0.20$ in our independent fresh 318-run Track 2 re-execution). Feedback cores (`R4`/`R4L`) are now presented accurately as **improving** the High-regime zero-point match (`-10.590 -> -10.675 / -10.652`, raising $p_2$ from `0.079` to `0.461 / 0.346`, and removing the High-median tension against `Obs8` too), rather than required at 5% under `MW8_GS`.
   - **Direct FIRE-2 (`T1_FIRE2_HiRes` / `T1_FIRE2_AllWk`):** Revised to state clearly that while `T1_FIRE2_HiRes` still matches Mid-regime scatter well ($p_2 = 0.820$ / `0.844`), its Mid-regime median (`-10.956` dex) drops from $p_2 = 0.494$ (vs `Obs8`) to a **marginal low-density tension of $p_2 = 0.076$ (`10,000x`: `0.078`, 12-seed `[0.064, 0.102]`)** against like-for-like `MW8_GS` (`-10.791` dex; `T1_FIRE2_AllWk`: `0.063` / `0.055`, 12-seed `[0.039, 0.079]`), consistent with numerical stellar-size puffing already softening the Mid-regime acceleration slightly before severely biasing the High regime (`p_2 = 0.000`).

---

## Response to Request 2 — Full Generation Code, Input References, Implementation Disclosure, and Verification Accuracy

### What Changed
1. **Added complete, modular, seeded generation & extraction scripts alongside `SOLUTION.md` and `verify.py`:**
   - `gravsphere_engine.py`: Shared pure-NumPy/SciPy custom `Binulator` + `GravSphere` engine, Track 2 forward-model physics, discrete Plummer+Jeans equilibrium mock generator, and statistical routines.
   - `generate_mw8_benchmark.py`: Fetches/reads the 8 raw `Walker_dwarfs` star catalogs (`https://github.com/justinread/gravsphere/tree/master/Data/Walker_dwarfs/{car,dra,for,leo1,leo2,scl,sex,umi}_justin1_{phot,spec}.dat`, distances & $M_\star$ from Júlio+25 Table 1), runs custom `Binulator` + `GravSphere` with deterministic seeds (`base_seed=1000`: `1100+k` for `Binulator` and `1200+k` for MCMC, $k=0\dots 7$), and provides `--sensitivity` diagnostics. Tested live (exit 0).
   - `generate_track1_fire2.py`: Full 3-stage pipeline (`--stage catalog`, `extract`, `fit`) with Flatiron FIRE-2 public data release URLs (`https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/`, Wetzel et al. 2023, ApJS 265, 44, `arXiv:2202.06969`) for all 11 MW/LG simulations (`halo_600.hdf5`, `star_600.hdf5`, `snapshot_times.txt`) and all 7 MW-host + 2 `res30` snapshot directories (`output/snapdir_600/snapshot_600.*.hdf5`), extracting 3D profiles, 6D bound star cutouts, random-LOS + 3-orthogonal-LOS mocks ($\sigma_v = 2\,\mathrm{km\,s^{-1}}$, $N_{\rm kin} \le 1000$), and fitting all 323 runs with deterministic SHA-256-derived per-run seeds. Tested live: `--stage catalog` reproduced **444/444** identical `(sim, idx)` dwarfs (`max rel Mstar diff = 4.59e-5`, `z_peak` diff `0.0000` on all 10 non-`m12i` sims, while fixing `m12i_res7100`'s `z_peak=0.0` placeholder in the original embedded catalog); `--stage extract` + `--stage fit` on `m12i_res7100` (all 4 snapshot files, 7.7 GB, 12 halos / 36 fits) succeeded with interpolated median true 3D $\log_{10} g_{\rm obs}(r_{50})$ error `+0.0001 dex` (max `0.005 dex`, $n=9$ matched random-LOS halos).
   - `generate_track2_ablation.py`: Pure stdlib + `numpy` + `scipy` (zero network) pipeline generating all **318 Track 2 ablation runs** (`R0_EDGE6` 18 + `R1`–`R4L` $5\times 60$) from `cat_14host.json` (exportable directly via `python3 verify.py --dump-cat cat_14host.json --dump-ids track2_60_ids.json`) with deterministic seeds (`base_seed=202500`: `202500+j` for `R0`, `202500+1000*r+k` for rungs $r=1\dots 5$, with `+10000`/`+20000` offsets for `Binulator`/MCMC). Executed live end-to-end across all 318 runs (`157.0 s` on 8 cores, exit 0), confirming every qualitative and quantitative Track 2 result.
2. **Explicit `Binulator` / `GravSphere` implementation disclosure:**
   - Clearly stated in `SOLUTION.md` (Result, Which open part, Derivation Sect. 1, Verification), `gravsphere_engine.py`, and `verify.py` that all runs used **our own pure-NumPy/SciPy re-implementation**, NOT the external public `binulator.py`/`gravsphere.py` scripts, with an explicit itemized comparison of every difference (verified to `<0.3%` in Jeans+VSP forward evaluation against a direct Simpson-rule replica of public `functions.py:sigp_vs` in `verify.py` Check 1).
3. **Corrected verification claim & strengthened live checks in `verify.py`:**
   - Replaced the inaccurate statement *"All numerical claims... are independently verified by verify.py"* with an explicit separation between:
     - **(A) Live computation in `verify.py`:** Jeans+VSP quadrature convergence vs $140\times 100$ and Simpson replica of `functions.py:sigp_vs`; live custom `GravSphere` MCMC on all 8 pre-binned MW dSphs; Errani+20 calibration against 3D FIRE-2 `RomeoJuliet` profiles; verification of Track 2 analytic 3D forward models across all 60 subhaloes (`≤ 0.0025 dex`); live end-to-end discrete Plummer+Jeans mock $\to$ custom `Binulator` $\to$ custom `GravSphere` MCMC recovery on representative cuspy (`R3 #20`, `+0.033 dex`) and cored (`R4 #57`, `-0.102 dex`) halos; and all statistical recomputations (Tables 1–4, fixed-$g_{\rm bar}$ drivers, and sample-variance tests).
     - **(B) Stored posterior summaries re-analyzed by `verify.py`:** the 323 Track 1 FIRE-2 runs and 318 Track 2 ablation runs produced offline by the included generation scripts.

---

## Response to Request 3 — Driver Analysis Redone at Fixed $g_{\rm bar}$ & Revised Reading of $R^2 = 0.832$

### What Changed
1. **Confounding diagnosed explicitly (`verify.py` Check 4B & `SOLUTION.md` Table 4):**
   - Across the $N=79$ weak-tide FIRE-2 satellites at $R_{1/2}$, $\log_{10} g_{\rm obs}$ is nearly flat with $\log_{10} g_{\rm bar}$ (OLS slope `+0.025`, Spearman $r = +0.056$, $R^2 = 0.004$, total std `0.218` dex), whereas the extrapolated McGaugh+16 RAR rises with slope $\sim 0.5$ (`std = 0.286` dex).
   - Subtracting $\log_{10} g_{\rm RAR}(g_{\rm bar})$ therefore injected a large spurious negative $\log_{10} g_{\rm bar}$ slope (`Spearman r(lgb, Delta g_obs) = -0.744`, `Pearson = -0.782`; **`log10 g_bar` alone explains $R^2 = 0.611$** of the variance of $\Delta\log_{10} g_{\rm obs}$, dropping std from `0.348` to `0.217` dex). Because $M_\star/M_{\rm peak}$ correlates strongly with $\log_{10} g_{\rm bar}$ ($r = +0.784$), its marginal correlation with $\Delta\log_{10} g_{\rm obs}$ was artificially inflated to `-0.827` (vs only `-0.363` with $\log_{10} g_{\rm obs}$).

2. **Old vs. New correlation & variance-decomposition numbers ($N=79$ weak-tide FIRE-2 satellites):**

| Quantity | Old (unconditioned $\Delta\log_{10} g_{\rm obs}$) | **New (conditioned at fixed $\log_{10} g_{\rm bar}$)** |
|---|---|---|
| $M_\star/M_{\rm peak}$ (quenching/SHMR) | $r = -0.827$ ($p = 5.96\times 10^{-21}$) | **$r_{\rm part}(\log g_{\rm obs}\mid\log g_{\rm bar}) = -0.656$** ($p = 7.06\times 10^{-11}$; true 3D `-0.676`; doubly cond. `-0.525`; partial Pearson `-0.609`; cubic-$\log g_{\rm bar}$ `-0.633` / rank `-0.649`) |
| $V_{\max}/V_{\rm peak}$ (tidal stripping) | $r = +0.363$ ($p = 1.02\times 10^{-3}$) | **$r_{\rm part}(\log g_{\rm obs}\mid\log g_{\rm bar}) = +0.659$** ($p = 5.45\times 10^{-11}$; true 3D `+0.670`; doubly cond. `+0.530`; partial Pearson `+0.680`; cubic-$\log g_{\rm bar}$ `+0.710` / rank `+0.661`) |
| $M_{\rm bound}/M_{\rm peak}$ | $r = +0.147$ ($p = 0.197$) | **$r_{\rm part} = +0.542$** ($p = 3.04\times 10^{-7}$) |
| $r_{50}$ (stellar half-mass radius) | $r = -0.683$ ($p = 4.05\times 10^{-12}$) | **$r_{\rm part} = -0.603$** ($p = 5.02\times 10^{-9}$) |
| $M_{\rm peak}$ (pre-infall halo mass) | $r = -0.507$ ($p = 1.88\times 10^{-6}$) | **`+0.105`** ($p = 0.362$, **not significant**) |
| $\gamma_{\rm DM}(0.3\text{–}1.0\,\mathrm{kpc})$ | $r = -0.542$ ($p = 2.43\times 10^{-7}$) | **`-0.093`** ($p = 0.418$, **not significant**) |
| $t_{90}$ (quenching epoch) | $r = -0.507$ ($p = 1.88\times 10^{-6}$) | **`+0.009`** ($p = 0.938$, **not significant**) |
| Direct radial-profile slices at fixed $\log g_{\rm bar}$ | *(not previously computed)* | **`-13.25` ($N=45$):** `-0.709` vs `+0.715`; **`-13.00` ($N=35$):** `-0.662` vs `+0.702`; **`-12.75` ($N=26$):** `-0.672` vs `+0.559` |
| Variance explained ($R^2$) | $R^2 = 0.832$ on $\Delta\log_{10} g_{\rm obs}$ (`0.348 -> 0.143` dex) | **$\Delta\log g_{\rm obs} \sim \log g_{\rm bar}$ alone: $R^2 = 0.611$** (`0.348 -> 0.217` dex). **Conditional on $\log g_{\rm bar}$ (`std = 0.217` dex):** `M*/Mpk` $R^2_{\rm cond} = 0.371$, `Vmax/Vpk` $R^2_{\rm cond} = 0.462$, **both jointly $R^2_{\rm cond} = 0.586$** (`0.140` dex), **full 6-predictor model $R^2 = 0.787$ ($R^2_{\rm cond} = 0.786$, residual std `0.101` dex)** |

3. **Revised claim:** Explicitly withdrew the claim that the quenching channel ($M_\star/M_{\rm peak}$) is stronger than tidal stripping ($V_{\max}/V_{\rm peak}$). Both at $R_{1/2}$ (controlling for $\log_{10} g_{\rm bar}$, singly and doubly conditioned, in both `N=79` and HiRes `N=60`) and directly along the radial profiles at fixed $\log_{10} g_{\rm bar}$, **quenching/SHMR scatter and tidal stripping are comparable, independent, co-dominant physical drivers** of satellite RAR scatter.
