# Revision Summary for PC-7101 (PC-007101, Issue #13026)

This revision directly addresses both numbered reviewer requests on [Issue #13026](https://github.com/OpenRSI-Foundation/physics-commons/issues/13026). All updated computations are reproduced end-to-end by `verify.py` (verified from `/tmp`, exit code `0` in `116.5s`, zero warnings, `61` converged Bayesian models with full-vector `max split-Rhat = 1.087` across all parameters [`dm0 max = 1.071`], `27/27` checks passed).

---

## Request 1: Headline Sightline-Scatter Sensitivity (`S2_surv_M0_scat`) & Marginalization over $\sigma_{\rm halo}$

**Reviewer request:**
> *1. Please report in the headline result (SOLUTION.md, Result section 1) that your own model with sightline scatter, S2_surv_M0_scat, gives `<DM_halo> = 33.0 (+34.5/-19.6) pc cm^-3`, 95% `[3.3, 91.0]`, at `ln B = -0.18` against the 14.6 model, and either marginalise the headline value over `sigma_halo` or explain why `sigma_halo = 0` should be preferred.*

**What changed:**
- **Withdrew the implicit preference for $\sigma_{\rm halo} = 0$:** Explicitly stated in `Result` section 1 and `Which open part` that `S2_surv_M0` ($\sigma_{\rm halo} = 0$) and `S2_surv_M0_scat` ($\sigma_{\rm halo} \sim \mathcal{U}(0, 60)\,\mathrm{pc\,cm^{-3}}$) are statistically indistinguishable by Bayesian evidence ($\ln\mathcal{B} = -0.18 \pm 0.10$, equal-prior posterior weights $0.545$ vs. $0.455$), and that because astrophysical CGM halos are expected to exhibit non-zero sightline scatter ($\sigma_{\rm halo} \sim 15\text{–}35\,\mathrm{pc\,cm^{-3}}$), $\sigma_{\rm halo} = 0$ is neither statistically nor physically preferred.
- **Promoted the $\sigma_{\rm halo}$-marginalized headline constraints into `Result` section 1** alongside the equal-prior Bayesian Model Average (BMA), fixed moderate-scatter ($\sigma_{\rm halo} = 15\,\mathrm{pc\,cm^{-3}}$) Gaussian and non-negative log-normal benchmarks, and the $\sigma_{\rm halo} = 0$ uniform-halo limit:

| Localized-FRB Model (`Sec130`, `NE2025`, Per-Survey Host) | Previous `Result` §1 | Revised `Result` §1 (`verify.py` rev 2) | $\ln\mathcal{B}$ vs. `S2_surv_M0` |
| :--- | :--- | :--- | :---: |
| **Continuous $\sigma_{\rm halo}$-marginalized (`S2_surv_M0_scat`)** | Omitted from §1 (only $\sigma_{\rm halo}$ listed in §2 table) | **$33.0^{+34.5}_{-19.6}$** (`95%` $[3.3, 91.0]$; $\sigma_{\rm halo}=24.7$, `95%<54.2`, $\rho=+0.751$, mean $P(\mathrm{DM}_i<0)=10.3\%$) | **$-0.18 \pm 0.10$** |
| **Bayesian Model Average (`S2_surv_M0` [0.545] + `S2_surv_M0_scat` [0.455])** | Not computed | **$20.1^{+24.2}_{-12.6}$** (`95%` $[1.2, 81.9]$) | — |
| **Fixed $\sigma_{\rm halo}=15$ Gaussian (`S2_surv_M0_s15_G`)** | Not computed | **$20.8^{+15.2}_{-12.7}$** (`95%` $[1.8, 48.6]$) | $+0.08 \pm 0.07$ |
| **Fixed $\sigma_{\rm halo}=15$ positive Log-Normal (`S2_surv_M0_s15_LN`)** | Not computed | **$19.5^{+16.3}_{-13.2}$** (`95%` $[1.1, 49.0]$) | $+0.24 \pm 0.07$ |
| **Zero-scatter uniform-halo limit (`S2_surv_M0`, $\sigma_{\rm halo}=0$)** | Presented as sole headline ($14.6^{+11.4}_{-9.7}$, $[1.0, 36.8]$) | Explicitly labeled as **zero-scatter limit**: **$14.6^{+11.4}_{-9.7}$** (`95%` $[1.0, 36.8]$) | $0.00$ (ref) |

- Updated the systematic error budget and `Comparison with known results` (Hoffmann et al. 2026, Lei et al. 2026, ENGAWA) to note that the $\langle\mathrm{DM}_{\rm halo}\rangle$–$\sigma_{\rm halo}$ covariance is the dominant uncertainty for localized FRBs alone and that the tighter M53+LMC joint limits assume a smooth $\beta$-profile.

---

## Request 2: Direct Full-Sample Replication of Liu et al. (2026) (`92 + 574`) & Honest Scoping of the 62-Burst Subsample and CHIME Test

**Reviewer request:**
> *2. Please either repeat the dipole fit on Liu et al.'s full sample (92 localized and 574 unlocalized FRBs) or limit the statements that you explain and refute their dipole (Which open part, Result sections 2-3) to a non-detection in your samples: on your 62-burst subsample the amplitude stays at 43-46 pc cm^-3 under all host treatments, and the CHIME test (-35.2 +/- 34.8, p = 0.159) cannot exclude an excess of the claimed size.*

**What changed:**
1. **Repeated the dipole and quadrupole fits directly on Liu et al.'s (2026) full sample** by compiling `gao25_ht` host types for all 115 Gao et al. (2025) FRBs (yielding their **92** $|b|>15^\circ$ localized bursts) and curating `data/blinkverse_unloc_pre_cat2.csv` directly from Blinkverse's public REST API (pre-CHIME-Cat-2 non-repeaters at $|b|>15^\circ$: $N = 564$ currently with `has_host=0`, $N = 573$ for `data_id <= 898`, matching Liu et al.'s 574 to within 1 burst; the 10-burst difference from 574 reflects 15 retroactive host-ID assignments on `data_id <= 898` and 6 newer unlocalized MeerKAT entries) with `mwprop` v2.0.5 `NE2001` and `NE2025` columns:
   - **Direct Table 1 reproduction** (`L_box_withY`, $N = 92 + 564$, `NE2001`, fixed Zhang+2020 host DMs, $\mathrm{DM}_{\rm halo}\ge 0$ on sightlines): reproduces Liu et al.'s Table 1 across $\ell_{\max}=0, 1, 2$ ($a_{0,0}=126.0/132.3/147.6$ vs. $122/126/142$; dipole $a_{1,0}=+1.9, a_{1,1}=+39.5, a_{1,-1}=-41.8$ toward $(133^\circ, +2^\circ)$ vs. $+5, +35, -42$ toward $(130^\circ, +5^\circ)$; $\Delta(-2\ln\mathcal{L}) = -16.4$ vs. $-16$; $\ln\mathcal{B}=+1.79$ vs. $+2.0$; quadrupole $a_{2,0}=+55.9\pm 18.8$ vs. $+52^{+20}_{-16}$, $\ln\mathcal{B}=-3.25$ vs. $-3.4$). Under the analytically normalized physical unit-ball dipole prior on $92 + 573$ (`L573_Z20_withY_M1`): $|\vec{D}|=29.5\,\mathrm{pc\,cm^{-3}}$ toward $(130^\circ, +5^\circ)$, $\Delta(-2\ln\mathcal{L})=-15.9$, $\ln\mathcal{B}=+4.38\pm 0.06$.
   - **Root-cause identification (Yang et al. 2021 Parkes archival candidates + fixed Zhang et al. 2020 host DMs):** Discovered that all 23 lowest-$\mathrm{DM}_{\rm exc,NE2001}$ `has_host=0` entries in pre-Cat-2 Blinkverse at $|b|>15^\circ$ ($\mathrm{DM}_{\rm exc} < 78.8\,\mathrm{pc\,cm^{-3}}$, including 6 with $\mathrm{DM}_{\rm obs} < \mathrm{DM}_{\rm NE2001}$ down to $-29.3\,\mathrm{pc\,cm^{-3}}$) come from **Yang et al. (2021, MNRAS 507, 3238, `arXiv:2108.00609`)** — 57 unconfirmed low-S/N ($7.1\text{–}8.2 < 10$) single-beam Parkes archival ML candidates (`YMW16`-selected, all with `data_id <= 709` and `has_host = 0`) clustered at $l \approx 250^\circ\text{–}360^\circ, |b|\approx 15^\circ\text{–}30^\circ$ (directly on Liu et al.'s dipole trough $(310^\circ, -5^\circ)$ and low-$|b|$ quadrupole trough, and directly visible in Liu et al.'s Fig. 3).

| Liu et al. (2026) Full-Sample & Localized Ablation (`NE2001`) | Sample ($N_{\rm loc} + N_{\rm unloc}$) | $\langle\mathrm{DM}_{\rm halo}\rangle$ (iso $\to$ dip) | Dipole $\lvert\vec{D}\rvert$ / Dir | $\Delta(-2\ln\mathcal{L})$ | $\ln\mathcal{B}_{\rm dip/iso}$ | $a_{2,0}$ ($\ell_{\max}=2$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Liu et al. (2026) Table 1 (published)** | $92 + 574$ | $34.4 \to 35.6$ | $26.8$, $(130^\circ, +5^\circ)$ | $-16$ | $+2.0$ | $+52^{+20}_{-16}$ |
| **Direct box-prior repro (`L_box_withY`)** | $92 + 564$ | $35.7 \to 37.3$ | $31.7$, $(133^\circ, +2^\circ)$ | $-16.4$ | **$+1.79 \pm 0.06$** | **$+55.9 \pm 18.8$** |
| **Remove ONLY 57 Yang+2021 (`L_box_noY`, fixed Z20)** | $92 + 507$ | $59.6 \to 58.6$ | $21.3$, $(271^\circ, +45^\circ)$ | **$-0.5$** | **$-4.34 \pm 0.04$** | **$+11.5 \pm 25.2$** |
| **Unit-ball `M1`, fixed Z20 + Yang+2021 (`L573_Z20_withY`)** | $92 + 573$ | $35.7 \to 34.4$ | $29.5$, $(130^\circ, +5^\circ)$ | $-15.9$ | **$+4.38 \pm 0.06$** | — |
| **Unit-ball `M1`, remove ONLY Yang+2021 (`L573_Z20_noY`)** | $92 + 516$ | $59.2 \to 53.2$ | $22.0$, $(335^\circ, +75^\circ)$ | **$-0.5$** | **$-2.86 \pm 0.05$** | — |
| **Unit-ball `M1`, free host WITH Yang+2021 (`L573_free_withY`)** | $92 + 573$ | $2.8 \to 3.0$ | **$2.2$** (`95%<9.2`) | **$-0.1$** | **$+0.12 \pm 0.08$** | — |
| **Unit-ball `M1`, clean + free host (`L573_free_noY`)** | $92 + 516$ | $12.8 \to 9.6$ | **$6.6$** (`95%<18.7`) | **$-0.5$** | **$-0.27 \pm 0.07$** | — |
| **Unit-ball `M1`, clean + per-survey host (`L573_surv_noY`)** | $92 + 516$ | $13.9 \to 9.3$ | **$6.5$** (`95%<19.2`) | $+0.1$ | **$-0.37 \pm 0.11$** | — |
| **`Gao92` localized-only, fixed Z20 / per-survey (`G92_*`)** | $92 + 0$ | $61.6 / 15.8 \to 56.7 / 10.0$ | $22.3$ / **$7.0$** (`95%<19.2`) | $-0.8$ / $+0.7$ | **$-2.86$ / $-0.41$** | — |

2. **Explicitly reported the 62-burst subsample behavior (`S4_liu62_*`):** Retained the $N=62$ diagnostics and transparently stated that on those isolated 62 bursts, unconstrained $|\vec{D}|$ remains $42.9\text{–}45.9\,\mathrm{pc\,cm^{-3}}$ toward $(152^\circ\text{–}153^\circ, +43^\circ\text{–}+45^\circ)$ across all three host treatments ($\ln\mathcal{B} = +3.24 \to +2.20 \to +1.17$), tracing it to the $166.6^\circ$-antipodal DSA-110 vs. ASKAP footprints and their $+43\,\mathrm{pc\,cm^{-3}}$ `p10` lower-tail offset (`+97.1` vs. `+54.1`) when CHIME is excluded, while showing that restoring Northern CHIME (`p10 = +43.8` in `Sec130`, `+42.3` in `Gao92`) immediately removes the dipole even on the 92 localized FRBs alone (`G92_Z20_M1`: $\ln\mathcal{B} = -2.86$; `G92_surv_M1`: $\ln\mathcal{B} = -0.41$, $95\%$ $|\vec{D}| < 19.2\,\mathrm{pc\,cm^{-3}}$).
3. **Rescoped the CHIME Catalog 2 declination-matched test (`Result` §2):** Replaced *"Direct refutation of Liu et al. (2026) dipole peak"* with an explicit **null detection** reporting full bootstrap 95% CIs ($\Delta p_{05} = -35.2 \pm 31.3\,\mathrm{pc\,cm^{-3}}$, $95\%$ $[-99.5, +24.3]$, $p = 0.173$, $\delta$-matched; $\Delta p_{05} = -7.6 \pm 31.5\,\mathrm{pc\,cm^{-3}}$, $95\%$ $[-97.1, +28.2]$, $p = 0.911$, $\delta+|b|$-matched) and explicitly noting that this percentile test alone cannot exclude a $\sim 20\text{–}30\,\mathrm{pc\,cm^{-3}}$ excess.

---

## Code, Convergence & Citation Fixes (`verify.py`, `SOLUTION.md`)

- **Full-vector MCMC convergence:** Fixed `verify.py` so Gelman–Rubin split-$\hat{R}$ is checked across **every parameter** (including hierarchical hyperparameters and radial CGM parameters), not just parameter 0, and added detailed-balance-preserving Metropolis-within-Gibbs sub-steps + automatic convergence refinement so every parameter of all 61 models achieves $\hat{R} \le 1.087$ (`max dm0 = 1.071`) with an 8-slot `_PDF_CACHE` running in `116.5s`.
- **Path portability & numerical stability:** Switched data directory lookup to `Path(__file__).resolve().parent / "data"`, folded $\ln A$ directly into the Macquart exponent (eliminating `float32` overflow warnings at `z = 0.0008`), vectorized `dec_matched_test`, and verified clean execution from `/tmp`.
- **Bibliographic & factual audit:** Fixed Das et al. (2021) journal/vol/page (`ApJ 918, 83` $\to$ `MNRAS 500, 655`), Gao et al. (2025) title verbatim, Lei et al. (2026) table reference (`Table 2` $\to$ `Table A.1`), removed unverified journal tags on preprints (Hoffmann+2026, Lei+2026), fixed Yang+2021 lowest-excess count (`21` $\to$ `23`), ASKAP–DSA-110 separation ($164^\circ \to 166.6^\circ$), pulsar count breakdown (`488` $|b|\ge 20^\circ$ [312 at $|b|\ge 30^\circ$] summing to `650`), and removed all loose uses of `exact` and superlative buzzwords.
