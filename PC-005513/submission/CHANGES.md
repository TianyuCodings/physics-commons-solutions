# Revision Log for PC-005513 (Revision of Issue #11810)

All three reviewer requests on Physics Commons Issue `#11810` have been fully addressed across `submission/PC-005513/verify.py` and `submission/PC-005513/SOLUTION.md`. Every updated number below is reproduced deterministically by `verify.py` (`python3 -W error verify.py`, exit code `0`, zero warnings).

---

## 1. LMC Halo-Wake Description, Timestep Convergence, Multi-Seed Uncertainties, and Combined LMC + Sgr Summary

**Reviewer Request 1:**
> Please correct the description and error budget of the LMC result: the halo wake is a test-particle response (the halo particles have no mutual gravity), not live N-body; the stated timestep convergence below 0.2 km/s disagrees with your section 1.7 output (up to 0.75 km/s); and the shifts need uncertainties, since changing only the disk random seed in the no-wake L1 case gave anticentre shifts of 5.8 to 9.6 km/s at 26 kpc in six runs (the sign stayed positive). Please also state in the summary that your combined LMC plus Sagittarius run gives about zero anticentre shift at 26 kpc and a steeper slope (change in gamma of -0.118).

**Changes Made:**
1. **Corrected halo-wake terminology throughout (`SOLUTION.md` & `verify.py`):**
   - **Old (`#11810`):** Described the $N_{\rm halo}=24{,}000$ dark-halo quadrupole wake as `"live N-body dark-halo quadrupole wake"` / `"live halo wake"` (and once in Part IV as `"analytic Garavito-Camargo dipole/quadrupole halo wake"`).
   - **New:** Replaced every occurrence with **matched-control test-particle dark-halo quadrupole wake**, explicitly stating in `## Result`, `## Derivation` (Sec. I.2), `## Verification`, and Part IV (Scope & Limitations) that the $24{,}000$ NFW halo particles evolve as **non-self-gravitating test particles** in the analytic MW+LMC potential without mutual particle-particle gravity.

2. **Corrected and expanded timestep convergence audit (`verify.py` Sec. 1.7; `SOLUTION.md` Sec. I.3 & Verification):**
   - **Old (`#11810`):** Claimed `"verified converged against dt=2 Myr to <0.2 km/s"`, citing only $\Delta V_{c,360}(25.7)$ (`+7.99` vs. `+7.97`, $|\Delta|=0.02\;\mathrm{km\,s^{-1}}$) on the 60k subset while omitting $\Delta V_{c,\rm AC}(20)$ (`+3.55` vs. `+4.30`, $|\Delta|=0.74\text{–}0.75\;\mathrm{km\,s^{-1}}$).
   - **New:** Removed the inaccurate blanket `< 0.2 km/s` claim. Section 1.7 of `verify.py` now explicitly reports BOTH:
     - **60k subset (`#11810` reproduction, $\Delta t=8,4,2\;\mathrm{Myr}$):** $\max|\Delta V_{c,360}| = 0.24\;\mathrm{km\,s^{-1}}$ and $\max|\Delta V_{c,\rm AC}(20\text{–}26)| = \mathbf{0.74\;\mathrm{km\,s^{-1}}}$ (`+3.55` vs. `+4.30` at $20\;\mathrm{kpc}$, rounding to $0.75\;\mathrm{km\,s^{-1}}$), diagnosing it as discrete bin-edge jitter in the low-$N_{\rm eff}$ anticentre wedge.
     - **Full 180k disk (`seed=42`, $\Delta t = 8, 4, 2, 1\;\mathrm{Myr}$):** $\Delta t = 4\to 2\;\mathrm{Myr}$ gives $\max|\Delta V_{c,360}| = 0.07\;\mathrm{km\,s^{-1}}$ and $\max|\Delta V_{c,\rm AC}| = 0.20\;\mathrm{km\,s^{-1}}$ ($|\Delta\gamma_{\rm AC}| = 0.0008$); $\Delta t = 2\to 1\;\mathrm{Myr}$ gives $\max|\Delta V_{c,360}| = 0.03\;\mathrm{km\,s^{-1}}$ and $\max|\Delta V_{c,\rm AC}| = 0.24\;\mathrm{km\,s^{-1}}$ (confirming residual $\sim 0.2\;\mathrm{km\,s^{-1}}$ AC variations are random-sign bin-edge crossings, not systematic integrator drift).

3. **Added full 8-seed independent `(disk_seed, halo_seed)` ensemble uncertainties & variance decomposition (`verify.py` Sec. 1.2, 1.4–1.6; `SOLUTION.md` Result, Sec. I.2–I.3, Verification, Comparison):**
   - **Old (`#11810`):** Reported point estimates from a single realization (`disk_seed=42, halo_seed=77`) with no seed uncertainties.
   - **New:** Runs 8 independent `(disk_seed, halo_seed)` realizations (`disk_seeds = [42, 101, 202, 303, 404, 505, 606, 707]`, `halo_seeds = [77, 177, ..., 777]`, $N=180{,}000$ per disk) for every perturbation model, reporting ensemble `mean +/- 1-realization SD`, `SEM = SD/sqrt(8)`, `[min, max]` range, and the `seed=42/77` reference value, plus a separate fixed-disk 8-halo-seed decomposition (Sec. 1.6) and outer-bin $N_{\rm eff}$ diagnostic (Sec. 1.4: $N_{\rm eff} = 395$ at $26\;\mathrm{kpc}$ in the AC wedge):
     - `L1` (no-wake): $\Delta V_{c,\rm AC}(26) = +8.97\pm 0.85\;\mathrm{km\,s^{-1}}$ (SEM $\pm 0.30$, 8-seed range $[+7.85, +10.45]$, 8/8 positive; old single-seed: $+8.69$); $\Delta\gamma_{\rm AC} = +0.056\pm 0.009$ (old: $+0.066$).
     - `L1` + test-particle wake: $\Delta V_{c,\rm AC}(20,23,26) = (+5.97\pm 1.20,\; +7.45\pm 1.41,\; +9.07\pm 1.07)\;\mathrm{km\,s^{-1}}$ (SEM at $26\;\mathrm{kpc} = \pm 0.38$, range $[+7.16, +10.16]$, 8/8 positive; old single-seed: $+5.58, +7.18, +9.29$); $\Delta\gamma_{\rm AC} = +0.057\pm 0.010$ (old: $+0.068$). Halo-seed-only SD on fixed disk `seed=42` is $(0.45, 0.60, 0.38, 0.52)\;\mathrm{km\,s^{-1}}$ in AC (`0.13–0.40 km/s` in `360`), subdominant to disk-seed scatter.
     - `L2` + test-particle wake: $\Delta V_{c,\rm AC}(26) = +9.09\pm 1.76\;\mathrm{km\,s^{-1}}$ (range $[+5.65, +11.54]$; old: $+8.00$), $\Delta\gamma_{\rm AC} = +0.062\pm 0.012$ (old: $+0.060$).
     - Cold Cepheid disk (`L1`): $\Delta V_{c,\rm AC}(26) = +7.32\pm 0.55\;\mathrm{km\,s^{-1}}$ (range $[+6.56, +8.27]$; old: $+7.45$), $\Delta\gamma_{\rm AC} = +0.039\pm 0.005$.
     - Real-Orbit Sgr ONLY ($M_{\rm init} = 1, 2, 3\times 10^{10}\,M_\odot$): $\Delta V_{c,\rm AC}(26) = -3.65\pm 1.57,\; -5.76\pm 2.27,\; -7.60\pm 3.21\;\mathrm{km\,s^{-1}}$ (old: $-3.35, -7.69, -8.87$); $\Delta\gamma_{\rm AC} = -0.061\pm 0.017,\; -0.115\pm 0.023,\; -0.182\pm 0.031$ (old: $-0.079, -0.148, -0.230$; 8/8 negative for all three masses).

4. **Prominent summary statement of Combined LMC + Sgr result (`SOLUTION.md` `## Result`, `## Derivation`, `## Comparison with known results`):**
   - **Old (`#11810`):** Included the combined run only in the Derivation table (`dVc_AC(26) = +0.04 km/s`, `d_gam_AC = -0.118`), omitting it from `## Result`.
   - **New:** Explicitly reported in the headline and body of `## Result` (and Comparison table): combined `L1` + test-particle wake + real-orbit Sgr ($2\times 10^{10}\,M_\odot$) yields **near-zero anticentre shift at $26\;\mathrm{kpc}$** ($\Delta V_{c,\rm AC}(26) = +0.71\pm 2.10\;\mathrm{km\,s^{-1}}$, SEM $\pm 0.74$, range $[-2.52, +3.08]\;\mathrm{km\,s^{-1}}$; $+0.04\;\mathrm{km\,s^{-1}}$ in the baseline `seed=42/77` realization) combined with a strong positive bump at $17\text{–}23\;\mathrm{kpc}$ ($+8.86$ to $+15.59\;\mathrm{km\,s^{-1}}$), yielding a **steeper declining anticentre slope** $\Delta\gamma_{\rm AC} = -0.084\pm 0.035$ (SEM $\pm 0.012$, range $[-0.120, -0.016]$, 8/8 negative; $-0.118$ in the baseline `seed=42/77` realization).

---

## 2. Halo-Fit Consistency & Single Explicit Acceptance Threshold (Sec. 2.7–2.9)

**Reviewer Request 2:**
> Please make the halo-fit statements match your section 2.7 to 2.9 output: McMillan17 oNFW has p = 0.042, outside the quoted 0.12 to 0.34, and the slope range -0.157 to -0.087 takes one end from a rejected fit (p = 0.002) while leaving out an acceptable one (Cautun20 Burkert, -0.169, p = 0.20). State one acceptance threshold and recompute the slope and mass ranges with it.

**Changes Made:**
1. **Complete reporting of all 12 Section 2.7 fits and all 3 baryonic models in Section 2.8 (`SOLUTION.md` Sec. II.3 & `verify.py` Sec. 2.7–2.8):**
   - **Old (`#11810`):** Claimed `"p = 0.12-0.34 across oNFW, oEinasto, oBurkert"`, omitting `McMillan17 oNFW` ($p=0.0419$), `Khoperskov26 ocNFW` ($p=0.0206$), and `McMillan17 ocNFW` ($p=0.0020$) from the table in `SOLUTION.md`.
   - **New:** Every single one of the 12 Section 2.7 fits is printed in both `verify.py` and the `SOLUTION.md` table with its exact `[ACCEPT]`/`[REJECT]` tag. We state explicitly that across all 9 `oNFW`/`oEinasto`/`oBurkert` models, $p$ spans **$0.042\text{–}0.341$** (**8 of 9 pass $p \ge 0.05$** with $p = 0.118\text{–}0.341$, while `McMillan17 oNFW` sits just below at $p = 0.0419$), plus `Cautun20 ocNFW` passes at $p = 0.0704$ (`Khoperskov26 ocNFW` $p=0.0206$ and `McMillan17 ocNFW` $p=0.0020$ are rejected). Section 2.8 now also reports the oblate-vs-spherical test for all three baryonic models (`McMillan17`: $3.45\sigma$, `Cautun20`: $2.34\sigma$ lifting $p$ from $0.0324\to 0.1107/0.1379$, `Khoperskov26`: $1.79\sigma$ lifting $p$ from $0.0252\to 0.0669$ with Palau prior).

2. **Single explicit acceptance threshold ($p \ge 0.05$) and programmatic range recomputation (`verify.py` Sec. 2.10; `SOLUTION.md` Result, Which open part, Sec. II.4, Verification, Comparison):**
   - **Old (`#11810`):** Quoted $M_{200,\rm tot} \in [6.2, 10.6]\times 10^{11}\,M_\odot$ and $\gamma \in [-0.157, -0.087]$, which erroneously took $-0.157$ from rejected `McMillan17 ocNFW` ($p = 0.0020$) while excluding acceptable `Cautun20 oBurkert` ($\gamma = -0.169$, $p = 0.2021$), and mixed marginal fits ($p=0.017\text{–}0.042$) without a stated threshold.
   - **New:** Adopted **one primary acceptance threshold: $p \ge 0.05$**, programmatically enforced in `verify.py` Section 2.10 across **all 25 fits** in Sections 2.7–2.9 (13/25 accepted, $p \in [0.067, 0.341]$):
     - **Primary accepted range ($p \ge 0.05$):** **$M_{200,\rm tot} \in [6.19, 8.81]\times 10^{11}\,M_\odot$** (`Cautun20 oBurkert` $p=0.2021$ to `Cautun20 ocNFW` $p=0.0704$) and **$\gamma(19\text{–}26.5\;\mathrm{kpc}) \in [-0.169, -0.110]$** (`Cautun20 oBurkert` $p=0.2021$ to `Khoperskov26 oEinasto` $p=0.1175$). Rejected fits (`McMillan17 ocNFW` $p=0.0020$, `McMillan17 oNFW` $p=0.0419$, `Khoperskov26 ocNFW` $p=0.0206$, Stress A `Brooks+26` $p=0.0005$, Stress C $p=0.0167$, Stress D $p=0.0416$, etc.) are strictly excluded.
     - **Sensitivity note ($p \ge 0.01$):** Also programmatically reported in Sec. 2.10 (22/25 accepted, still rejecting `McMillan17 ocNFW` $p=0.0020$, spherical `McMillan17` Sec. 2.8 $p=0.0008$, and `Brooks+26` $p=0.0005$): $M_{200,\rm tot} \in [6.19, 10.63]\times 10^{11}\,M_\odot$ and $\gamma(19\text{–}26.5\;\mathrm{kpc}) \in [-0.169, -0.087]$ (with Stress D `Erkal+26 + Kravtsov`, $p=0.0416$, setting the upper/shallow end and accepted `Cautun20 oBurkert`, $p=0.2021$, setting the lower/steep end under both thresholds).

---

## 3. Ridge Density-Flattening Claim (GP-Median vs. Raw-GMM)

**Reviewer Request 3:**
> Please correct the ridge argument: h2,eff = 3.17 to 3.58 kpc and the 0.3 to 1.2 sigma agreement with 3.75 kpc hold only for the raw-GMM ridge fraction, while your GP-median case gives 2.86 to 3.19 kpc (about 1.1 to 1.8 sigma low); report both and temper the claim of a unified explanation accordingly.

**Changes Made:**
1. **Explicitly reported BOTH estimators and exact $\sigma$ offsets (`verify.py` Sec. 3.1; `SOLUTION.md` Result, Sec. III.1, Verification, Comparison):**
   - **Old (`#11810`):** Claimed `"transforming an intrinsic h_bg = 2.50-2.75 kpc disk into h2,eff = 3.17-3.58 kpc — within 0.3-1.2 sigma of Jiao+26's measured outer break h2 = 3.75 +0.56/-0.50 kpc"` as a `"unified explanation"`, quoting only the raw-GMM numbers in `## Result`, `## Verification`, and `## Comparison with known results`.
   - **New:** Prominently reports BOTH estimators everywhere for $h_{\rm bg} = 2.50\text{–}2.75\;\mathrm{kpc}$ (as well as $h_{\rm bg} = 2.35\;\mathrm{kpc}$):
     - **Raw-GMM $w_{\rm ridge}$** ($b_{\rm ridge} = +0.0842\;\mathrm{kpc}^{-1}$): $h_{2,\rm eff} = \mathbf{3.17\text{–}3.58\;\mathrm{kpc}}$, **$0.34\text{–}1.17\sigma$ below** $3.75^{+0.56}_{-0.50}\;\mathrm{kpc}$ ($63\text{–}87\%$ of the required inverse-scale-length flattening).
     - **GP-median $w_{\rm ridge}$** ($b_{\rm ridge} = +0.0498\;\mathrm{kpc}^{-1}$): $h_{2,\rm eff} = \mathbf{2.86\text{–}3.19\;\mathrm{kpc}}$, **$1.13\text{–}1.79\sigma$ below** $3.75^{+0.56}_{-0.50}\;\mathrm{kpc}$ ($37\text{–}51\%$ of the required flattening).
     - ($h_{\rm bg}=2.35\;\mathrm{kpc}$: $2.66\;\mathrm{kpc}$ / $2.18\sigma$ low for GP-median; $2.93\;\mathrm{kpc}$ / $1.64\sigma$ low for raw-GMM.)

2. **Tempered the unified-explanation claim & added self-consistent `S4_self` test (`verify.py` Sec. 3.2; `SOLUTION.md` Result, Which open part, Sec. III.1–III.2, Comparison):**
   - Replaced the `"unified explanation"` claim with the properly tempered conclusion that the rising ridge fraction produces a substantial, estimator-dependent flattening of the outer tracer density — nearly sufficient under raw-GMM ($0.34\text{–}1.17\sigma$ low) but leaving a $1.13\text{–}1.79\sigma$ shortfall under GP-median, where vertical disk flaring within $|z|<2\;\mathrm{kpc}$, survey selection gradients, or an intrinsic outer-disk density break likely contribute the remaining $\sim 0.5\text{–}0.9\;\mathrm{kpc}$.
   - Added a self-consistent Stage 3/4 check (`S4_self`) in `verify.py` Sec. 3.2 replacing Jiao+26's $h_2=3.75\;\mathrm{kpc}$ with the ridge-only $h_{2,\rm eff}$ ($2.86\;\mathrm{kpc}$ GP / $3.17\;\mathrm{kpc}$ raw GMM at $h_{\rm bg}=2.50$): the inferred slope STILL drops from $\gamma_{\rm BG} = -0.092$ to **$-0.446$ (GP)** / **$-0.474$ (raw GMM)** (vs. $-0.463 / -0.485$ using $h_2 = 3.75\;\mathrm{kpc}$), proving that the kinematic ridge admixture plus selective 2D clipping accounts for almost all of Jiao+26's apparent Keplerian decline under both ridge-fraction estimators.
