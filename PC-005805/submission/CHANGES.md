# Revision Summary for Physics Commons PC-5805 (Issue #12945)

This revision directly addresses both numbered reviewer requests on `OpenRSI-Foundation/physics-commons#12945` by shipping the complete open end-to-end simulation-to-cube-to-catalog codebase (with offline sample regeneration and full raw-data regeneration commands) and by introducing 1-to-1 matched thick-disc and thin-disc dynamical-equilibrium controls processed through the exact same **blind** tilted-ring + asymmetric-drift pipeline and quality cuts.

---

## Response to Reviewer Request 1: Open End-to-End Code, Inputs, Seeds, and Regeneration Command

**Reviewer request:**
> *Please add the code that produces the numbers, not only the table they are summarised in: FIRE-2 halo selection and particle extraction, mock-cube generation, masking, tilted-ring and asymmetric-drift fitting, the disequilibrium and cube-statistics measurements and the THINGS benchmark (your trace mentions scripts such as `extract_fire2_dwarfs.py`, `mock_hi_generator.py` and `hi_cube_pipeline.py`), with the input snapshots, random seeds and a short command that regenerates at least a few galaxies' rows, because `verify.py` currently takes the mock results from an embedded per-cube table.*

**What was added and changed:**
1. **Complete open codebase added to the submission directory (`PC-005805/`):**
   - `extract_fire2_dwarfs.py`: Downloads/reads public FIRE-2 DR2 `halo_600.hdf5` catalogs and `snapshot_600` (plus `snapshot_599` for 5 `m11` dwarfs) from `https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/` (11 `VL-11` volumes + 6 `M11_BASE` dwarfs, 82 HDF5 files), enforces strict distinct field-halo selection, streams particles in $2\times 10^6$-particle chunks, measures $v_{\mathrm{ref}}(r)$, $v_{c,\mathrm{mid}}(r)$, $(c/a)_{\mathrm{HI}}$, local $0.35\,\mathrm{kpc}$-patch dispersion $\sigma_{\mathrm{1D,loc}}(R)$, and 1-snapshot / 2-snapshot Eulerian disequilibrium ($\varepsilon_{\mathrm{steady}}$ and $\varepsilon_{\partial t}$), and writes per-galaxy `.npz` files.
   - `mock_hi_generator.py` (stdlib + `numpy` + `scipy` only): Deterministic SHA-256-seeded (`stable_seed(...)`) stratified isotropic viewing geometry generator with random sky PA (`sample_survey_geometries`), matched equilibrium control builders (`EQ_Matched` and `EQ_Thin` via `generate_matched_equilibrium_galaxy`), analytical thin benchmark disc (`generate_null_thin_disc`), and noisy beam-convolved 3D 21 cm cube synthesizer (`generate_mock_cube`).
   - `hi_cube_pipeline.py` (stdlib + `numpy` + `scipy` only): Full blind 3D smooth-and-clip masking (`build_3d_mask`), Moments 0/1/2 and morphology (`compute_moments_and_morphology`), blind pseudo-Huber MAP kinematic geometry fitter (`fit_global_kinematics`), 2D tilted-ring and $m'=1,2,3$ harmonic decomposition, 3D self-adjoint beam-smeared forward-model fitter (`fit_3d_adjoint_cube`), Iorio et al. (2017) regularized ADC solver (`fit_adc_iorio17`), quality-cut tiers (`pass_tier`), and bias calibration (`analyze_hi_cube`).
   - `things_benchmark.py` (stdlib + `numpy` + `scipy` only; pure-Python FITS cube reader): Downloads/analyzes all 14 real VLA THINGS FITS cubes from `https://things.www3.mpia.de/Data_files/` and validates against `SPARC_Lelli2016c.mrt` and `Rotmod_LTG.zip` from `https://astroweb.cwru.edu/SPARC/`.
   - `run_survey.py` (stdlib + `numpy` + `scipy` only): Executes the full 3-survey $\times$ 3-suite mock survey (7,920 noisy 3D cubes across 110 galaxies) and supports fast zero-network regeneration from a bundled particle archive.
2. **Offline particle sample bundle (`sample_galaxies.npz`, 2.7 MB) & exact live regeneration:**
   - Bundles 4 real extracted FIRE-2 cosmological dwarfs spanning low to extreme inner disequilibrium (`m12c_res7100__h32307`, `m12c_res7100__h91163`, `m12w_res7100__h31552`, `m12_elvis_ThelmaLouise_res4000__h77357`; SHA-256 `9184b51a2f5e5323822e032067499dfb79528d3d98e6dc444ae48c771099d673`).
   - **Live inside `verify.py` (PASS 5):** Re-synthesizes and blindly fits 12 noisy 3D cubes across all 4 bundled FIRE-2 galaxies $\times$ 3 suites (`FIRE2`, `EQ_Matched`, `EQ_Thin`) directly from `sample_galaxies.npz` and asserts **exact row-for-row equality** with the full 7,920-cube survey catalog (`catalog_data.json.gz`, SHA-256 `ab1ca561f6ef8f3733238f3ff1271fd386c9eb184dfec3908446e30ef6b1fc02`).
   - **Short CLI regeneration command** (run from `PC-005805/`; verified row-for-row across all 144 cubes of all 4 bundled galaxies):
     ```bash
     python3 run_survey.py \
       --sample-bundle sample_galaxies.npz \
       --galaxies m12c_res7100__h32307 m12w_res7100__h31552 \
       --surveys S1_LV --no-kin-blind --workers 4 --out-json /tmp/regen_sample.json
     ```
   - **Full raw-data regeneration** (all 82 public FIRE-2 HDF5 snapshots ~220 GB + 14 THINGS FITS cubes + SPARC): executed end-to-end to produce `catalog_data.json.gz` from scratch; CLI commands with `--download` are documented in `SOLUTION.md` and script headers. Because raw FIRE-2 HDF5 snapshots are ~220 GB, `verify.py` stays zero-network and `< 5` minutes by regenerating live from the 2.7 MB real-particle `sample_galaxies.npz` and validating the full 7,920-cube output in `catalog_data.json.gz`.

---

## Response to Reviewer Request 2: Separating Non-Equilibrium Contamination from Other Recovery Error

**Reviewer request:**
> *Please separate the non-equilibrium part that the problem asks for from other recovery error: `f_contam` counts every inner error, and your own table still gives `f_contam(20%)` of about 30% for accepted cubes of galaxies with median inner disequilibrium `|eps_steady|` below 0.2 (9 galaxies, 37 cubes) and 50% where the stored intrinsic 3D asymmetric-drift error is below 5% (6 galaxies, 32 cubes). For that separation, one option is to run the same blind fit and quality cuts on equilibrium controls matched to your galaxies (mass profile, gas distribution, thickness, dispersion, resolution and noise) and report the non-equilibrium fraction versus epsilon; the present thin null disc is fitted with the true centre, inclination and position angle, so it does not support 'zero spurious pipeline bias', and if the parts cannot be separated, please present the curve as total rotation-curve error instead.*

**What was added and changed:**
1. **Removed the non-blind "zero spurious pipeline bias" claim and upgraded the thin null-disc benchmark to fully blind:**
   - The analytical thin equilibrium disc in `verify.py` (PASS 4) is now generated at non-zero random sky position angles ($\mathrm{PA} = 37^\circ, 143^\circ$) and fitted **blindly** in `opt_blind` (blind PA, inclination, $v_{\mathrm{sys}}$, $V_0$, $R_t$) and `kin_blind` (also blind center $(x_c, y_c)$), passing `T1_Standard` with **2.91%** ($i=45^\circ$) and **2.10%** ($i=65^\circ$) inner bias (`kin_blind`: **2.90%**, **2.10%**; `opt_true_i`: **1.47%**, **1.33%**). All claims of "zero spurious pipeline bias" have been removed.
2. **Ran 1-to-1 matched equilibrium control suites (`EQ_Matched` and `EQ_Thin`) across all 110 galaxies and all 3 surveys (5,280 additional noisy 3D cubes):**
   - `EQ_Matched` matches each galaxy's $v_{\mathrm{ref}}(r)$, smooth $\Sigma_{\mathrm{HI}}(R)$, $M_{\mathrm{HI}}$, local ($0.35\,\mathrm{kpc}$-patch) ISM dispersion $\sigma_{\mathrm{1D,loc}}(R)$, matched 3D flattening $(c/a)_{\mathrm{HI}}$ (population median **0.545** vs FIRE-2 **0.547**), stellar center offset (median **0.097 kpc**), viewing angles, beam, and noise under axisymmetric 3D cylindrical radial Jeans equilibrium.
   - `EQ_Thin` matches everything except $h_z = 0.15\,\mathrm{kpc}$ (median $(c/a)_{\mathrm{HI}} = 0.113$) and zero center offset, measuring the genuine blind thin-disc pipeline baseline (**4.7%** median error, $f_{\mathrm{eq,T}}(20\%) = \mathbf{7.1\%}$).
3. **Explicitly separated total error, equilibrium baseline, and non-equilibrium excess across all thresholds $\epsilon \in [5\%, 50\%]$:**
   - `SOLUTION.md` now reports $f_{\mathrm{tot}}(\epsilon)$ (`FIRE2`), $f_{\mathrm{eq,M}}(\epsilon)$ (`EQ_Matched`), $f_{\mathrm{eq,T}}(\epsilon)$ (`EQ_Thin`), excess non-equilibrium contamination $\Delta f_{\mathrm{noneq}}(\epsilon) = f_{\mathrm{tot}}(\epsilon) - f_{\mathrm{eq,M}}(\epsilon)$ with galaxy-clustered 95% CIs, attributable fraction $\Delta f_{\mathrm{noneq}}/f_{\mathrm{tot}}$, false-core sign separation (`FIRE2` **40.7%** vs `EQ_Matched` **3.5%** $\implies \mathbf{+37.2\,\mathrm{pp}}$, AF = **91%**), and exact paired cube-by-cube separation ($N=302$, **70.9% vs 13.6%**, $\Delta = \mathbf{+57.3\,\mathrm{pp}}$, Wilcoxon $p = 1.26\times 10^{-41}$).
   - At low thresholds ($\epsilon \le 10\%$), we explicitly state that blind thick-disc equilibrium recovery error ($f_{\mathrm{eq,M}} = 56.8\%\text{--}84.8\%$) accounts for the majority of inner errors; for $\epsilon \ge 15\text{--}20\%$, non-equilibrium gas motions dominate (AF = **57%–96%**; at $\epsilon=20\%$, $\Delta f_{\mathrm{noneq}} = \mathbf{+48.8\,\mathrm{pp}}$ [+39.4, +57.7], AF = **68%**).
4. **Directly resolved the low-`med|eps|_in` (`< 0.20`) and low-3D-ADC (`< 5%`) subsamples:**
   - Comparing FIRE-2 against its matched equilibrium controls inside those exact bins shows `EQ_Matched` blind error is only **5.1%** (paired **2.9%**) for `med|eps|_in < 0.20` (8 galaxies) and **1.9%** (paired **0.0%**) for `3D v_ADC err < 5%` (6 galaxies), whereas `FIRE2` remains **64.6%** (paired **54.3%**) and **63.6%** (paired **66.7%**).
   - Per-galaxy inspection shows why: even when the midplane *median* `|eps_steady|` dips just below $0.20$ or positive/negative regions cancel in the azimuthally averaged 1D `v_ADC,3D`, **41.0%** and **57.8%** of inner HI mass still has local $|\varepsilon_{\mathrm{steady}}| > 0.2$, generating non-axisymmetric $m=1,2$ streaming ($A_{\mathrm{NCM}}/V = 0.16\text{--}0.45$). On the single genuinely near-equilibrium inner-disc galaxy in the volume (`m12c_res7100__h61475`, $\operatorname{med}|\varepsilon|_{\mathrm{in}}=0.100$, $f_{\varepsilon,\mathrm{in}}=10.9\%$), FIRE-2 median `opt_true_i` inner error (**36.6%**) closely matches its thick-disc control (`EQ_Matched` **32.9%**).

---

## Old-vs-New Summary of Key Numbers

*(Note: Small shifts in sample size and baseline percentages arise from re-running the entire pipeline openly from scratch with strict distinct halo selection across all 11 `VL-11` volumes, random sky PA in mock cubes, and exact unified `pass_tier` thresholds across mocks and THINGS.)*

| Quantity | Previous Submission (`#12945`) | Revised Submission (Open Pipeline + Matched Controls) |
|---|---|---|
| Open end-to-end scripts shipped | None (embedded summary table in `verify.py`) | 5 pipeline scripts + `verify.py` + `sample_galaxies.npz` (2.7 MB) + `catalog_data.json.gz` |
| Total mock cubes generated & analyzed | 2,904 (`FIRE2` only) | **7,920** (`FIRE2` + `EQ_Matched` + `EQ_Thin`, 110 galaxies $\times$ 3 surveys $\times$ 3 suites) |
| `VL-11` clean distinct halos / HI $\ge 5\times 10^5\,M_\odot$ | 190 / 112 (58.9%) | **172 / 104** (60.5%; 87 $\ge 10^7$, 47 $\ge 10^8\,M_\odot$) |
| 2-snap vs 1-snap Eulerian (`5 m11`) | 71.6% vs 70.9% (inner 79.0% vs 79.8%) | **67.6% vs 68.9%** (inner 77.2% vs 81.2%, pixel $r=+0.554\text{..}+0.721$) |
| Analytical thin null disc benchmark | 1.80%–1.91% (fixed true center, $i$, PA) | **2.10%–2.91% BLIND** (`opt_blind`/`kin_blind`, random sky PA; `opt_true_i`: 1.33%–1.47%) |
| Real THINGS (`N=14`) tier acceptance | T1=8, T2=6, T3=5 (included face-on NGC 4214) | **T1=8, T2=5, T3=3** (face-on NGC 4214 blind $i=12.0^\circ$ auto-rejected) |
| Real THINGS vs SPARC `rotmod` agreement | 3.5%–6.4% (4 clean dwarfs) | **4.2%–7.8%** at $i_{\mathrm{SPARC}}$ (**4.0%–12.2%** blind; 5 overlap dwarfs incl. NGC 2366) |
| `S1_LV T1_Standard` accepted cubes (`opt_blind`) | 435 (91 gals, `FIRE2` only) | `FIRE2`: **366** (79g) \| `EQ_Matched`: **706** (90g) \| `EQ_Thin`: **763** (90g) |
| `S1_LV T1` median inner bias (signed) | 32.2% (-16.8%) | `FIRE2`: **31.9%** (-9.8%) \| `EQ_Matched`: **11.3%** (+4.3%) \| `EQ_Thin`: **4.7%** (+0.3%) |
| `S1_LV T1` `opt_true_i` median bias (signed) | 34.3% (-20.1%) | `FIRE2`: **38.7%** (-18.5%) \| `EQ_Matched`: **15.6%** (-12.1%) \| `EQ_Thin`: **4.7%** (-1.1%) |
| Error rate at $\epsilon = 5\%$ (`opt_blind`) | 99.3% (unseparated) | $f_{\mathrm{tot}}=\mathbf{98.1\%}$, $f_{\mathrm{eq,M}}=\mathbf{84.8\%}$, $f_{\mathrm{eq,T}}=\mathbf{46.5\%}$, **$\Delta f=+13.2\,\mathrm{pp}$** (AF 14%) |
| Error rate at $\epsilon = 10\%$ (`opt_blind`) | 92.4% (unseparated) | $f_{\mathrm{tot}}=\mathbf{89.6\%}$, $f_{\mathrm{eq,M}}=\mathbf{56.8\%}$, $f_{\mathrm{eq,T}}=\mathbf{19.1\%}$, **$\Delta f=+32.8\,\mathrm{pp}$** (AF 37%) |
| Error rate at $\epsilon = 20\%$ (`opt_blind`) | 71.3% [64.3–77.5%] (unseparated) | $f_{\mathrm{tot}}=\mathbf{71.9\%}$ [65.0–78.3%], $f_{\mathrm{eq,M}}=\mathbf{23.1\%}$ [16.8–29.9%], $f_{\mathrm{eq,T}}=\mathbf{7.1\%}$, **$\Delta f=+48.8\,\mathrm{pp}$** [+39.4, +57.7] (AF **68%**) |
| Error rate at $\epsilon = 20\%$ (`opt_true_i`) | 75.4% (unseparated) | `FIRE2`: **79.4%** vs `EQ_Matched`: **33.0%** (**$\Delta f=+46.4\,\mathrm{pp}$**) |
| False-core rate ($v_{\mathrm{RC}} < 0.8 v_{\mathrm{ref}}$, `opt_blind`) | 45.7% (unseparated) | `FIRE2`: **40.7%** vs `EQ_Matched`: **3.5%** (`EQ_Thin`: **2.1%**) $\implies$ **+37.2 pp** (AF **91%**) |
| Exact paired cube-by-cube at $\epsilon = 20\%$ | Not computed | **$N=302$ (69g): 70.9% vs 13.6%** ($\Delta=+57.3\,\mathrm{pp}$, Wilcoxon $p=1.26\times 10^{-41}$) |
| Error rate at $\epsilon = 30\%$ / $50\%$ (`opt_blind`) | 53.8% / 26.2% (unseparated) | **51.9% vs 10.2%** ($\Delta=+41.7\,\mathrm{pp}$, AF 80%) / **26.0% vs 1.0%** ($\Delta=+25.0\,\mathrm{pp}$, AF 96%) |
| Tier sweep (`T0 -> T1 -> T2 -> T3`, $\epsilon = 20\%$) | `77.7 -> 71.3 -> 73.1 -> 68.2%` | `FIRE2`: **81.7 $\to$ 71.9 $\to$ 72.1 $\to$ 70.0%** \| `EQ_M`: **29.5 $\to$ 23.1 $\to$ 20.2 $\to$ 13.0%** ($\Delta$: **+52.2 $\to$ +48.8 $\to$ +51.9 $\to$ +57.0 pp**) |
| $\mathrm{med}\lvert\varepsilon\rvert_{\mathrm{in}} < 0.20$ subsample ($\epsilon=20\%$) | ~30% (9g, 37 cubes, unseparated) | `FIRE2`: **64.6%** (8g, 48 cubes) vs `EQ_M`: **5.1%** (paired **54.3% vs 2.9%**; mean $f_{\varepsilon,\mathrm{in}}=41.0\%$) |
| `3D v_ADC err < 5%` subsample ($\epsilon=20\%$) | ~50% (6g, 32 cubes, unseparated) | `FIRE2`: **63.6%** (6g, 33 cubes) vs `EQ_M`: **1.9%** (paired **66.7% vs 0.0%**; mean $f_{\varepsilon,\mathrm{in}}=57.8\%$) |
| Causal correlation $\rho(\mathrm{med}\lvert\varepsilon\rvert_{\mathrm{in}}, \delta^{\mathrm{true\,i}})$ | `+0.700` (T0), `+0.569` (T1), `+0.693` (T2) | Bias: **`+0.681` (T0), `+0.514` (T1), `+0.722` (T2)**; Paired excess: **`+0.682`, `+0.619`, `+0.582`** ($p\le 3.6\times 10^{-3}$) |
| 4D KDE `THINGS-T1`-matched ($\epsilon=20\%$) | 71.9% [60.4–81.2%] (`FIRE2` only) | `FIRE2` all T1: **73.5%** [67.3–79.2%]; Paired weighted: **71.7% vs 12.1%** ($\Delta=+59.5\,\mathrm{pp}$) |
| Claim status | `partial result` | `partial result` (retained; cube-statistics tests still fail vs THINGS/LITTLE THINGS, and $\epsilon \le 10\%$ is thick-disc baseline dominated) |
