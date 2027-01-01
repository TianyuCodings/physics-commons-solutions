# Changes Addressing Reviewers' Requests on Issue #13022 (PC-007100 / PC-7100)

This revision directly addresses all three reviewer requests from GitHub Issue `#13022` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/13022>). All calculations are self-contained inside `verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network access, runtime **`54.5 s`** at default `workers=10` and **`121.1 s`** at `PC7100_WORKERS=4`, exit code `0`).

---

## Request 1: Chawla-like Offset-Preference Ablation (`CHECK 6`)

> **Reviewer Request 1:** *"Please redo or withdraw the claim that the RM and stability ceiling removes the Chawla-like offset preference: Step 2 of CHECK 6 imposes no ceiling but swaps in all parameters fitted to the full data at f_off=0, and using the sets fitted at f_off=0.03 or 0.06 instead (similar total log posterior) gives a preference for offsets again (Delta lnL about 16 and 70), so change one ingredient at a time with an explicit ceiling and refit the other parameters at each f_off."*

### Changes Made
1. **Previous claim explicitly withdrawn:** `SOLUTION.md` withdraws the previous claim that imposing the RM and stability ceiling on CHIME-only eliminates the Chawla-like offset preference ($\Delta\ln\mathcal{L} = 0.0$).
2. **True one-ingredient-at-a-time profiled ablation implemented in `verify.py` (`CHECK 6`, $N_{\rm pool} = 20{,}000$):** Replaced the fixed-parameter swap with `_eval_ablation_chime` and `_worker_ablation_pt`, which change one physical ingredient at a time and freely refit and cross-polish all active nuisance parameters at **every** $f_{\rm off} \in \{0.00, 0.02, 0.05, 0.10, 0.25\}$ (with final log-likelihoods and $G^2$ evaluated in full `float64`).
3. **Explicit RM and local-DM ceiling enforced:** Steps `2` and `3b` enforce $\mathrm{DM}_{\rm loc} \le 50\,\mathrm{pc\,cm^{-3}}$ and a smooth quadratic penalty whenever the DSA-weighted 90th percentile of $|\mathrm{RM}_{\rm host}|$ exceeds the observed Verdi et al. (2026) value $q_{90}|\mathrm{RM}_{\rm host}| = 1{,}128.1\,\mathrm{rad\,m^{-2}}$.
4. **Updated physical conclusion in `SOLUTION.md`:** Imposing the explicit RM/stability ceiling on CHIME-only does **not** eliminate the offset preference: at static $\beta_z = 0$ (Step 2) it increases $\Delta\ln\mathcal{L}$ to $+12.42$ ($G^2 = 106.2 \to 81.4$), and even with evolving host ISM ($\beta_z$ free, Step 3b) a mild CHIME-only preference of $\Delta\ln\mathcal{L} = +4.05$ ($f_{\rm off}=0.02, f_{\rm CH}=0.09, G^2 = 48.3 \to 40.2$) persists. It is the **joint addition of localized CRAFT and DSA-110 host constraints** (Step 4, Mode I: $\ln B_{10} = -3.44$, 95% UB $f_{\rm off}^{\rm intr} \le 2.8\%$), together with weak CGM and evolving hosts, that removes the statistical preference for an offset population.

### Old vs. New Numbers (Request 1 — `CHECK 6`)

| Step / Model | Old `verify.py` (`#13022`, fixed params) | New `verify.py` (fully refitted at every $f_{\rm off}$) |
|---|---|---|
| Chawla-like strong CGM + pulsar local gas + $\beta_z=0$ (CHIME-only) | Step 0: $f_{\rm intr}=0.08, f_{\rm CH}=0.38, \Delta\ln\mathcal{L}=+117.4$ | **Step 0a:** best $f_{\rm off}=0.10$ ($f_{\rm CH}=0.35$), $\Delta\ln\mathcal{L}=+10.83$ ($\Delta\ln\mathrm{Post}=+10.95$), $G^2=142.7 \to 121.0$ |
| Strong CGM + free local gas + free $\beta_z$ (CHIME-only) | *(not separated)* | **Step 0b:** best $f_{\rm off}=0.25$ ($f_{\rm CH}=0.70$), $\Delta\ln\mathcal{L}=+23.74$ ($\Delta\ln\mathrm{Post}=+24.53$), $G^2=119.9 \to 72.4$ |
| Weak CGM + pulsar local gas ($\mathrm{DM}_{\rm loc}\ge 100$) + $\beta_z=0$ (CHIME-only) | Step 1: $f_{\rm intr}=0.01, f_{\rm CH}=0.10, \Delta\ln\mathcal{L}=+8.6$ | **Step 1:** best $f_{\rm off}=0.02$ ($f_{\rm CH}=0.16$), $\Delta\ln\mathcal{L}=+0.27$ ($\Delta\ln\mathrm{Post}=+0.39$), $G^2=95.2 \to 94.6$ |
| Weak CGM + explicit ceiling ($\mathrm{DM}\le 50, q_{90}\lvert\mathrm{RM}\rvert\le 1128.1$) + $\beta_z=0$ (CHIME-only) | Step 2 *(no ceiling; swapped full-data `a0`)*: $\Delta\ln\mathcal{L}=0.0$ *(withdrawn)* | **Step 2:** best $f_{\rm off}=0.05$ ($f_{\rm CH}=0.24$), $\Delta\ln\mathcal{L}=+12.42$ ($\Delta\ln\mathrm{Post}=+11.94$), $G^2=106.2 \to 81.4$ |
| Weak CGM + free local gas + free $\beta_z$ (CHIME-only) | *(not separated)* | **Step 3a:** best $f_{\rm off}=0.05$ ($f_{\rm CH}=0.22$), $\Delta\ln\mathcal{L}=+6.14$ ($\Delta\ln\mathrm{Post}=+6.46$), $G^2=54.5 \to 42.2$ |
| Weak CGM + explicit ceiling ($\mathrm{DM}\le 50, q_{90}\lvert\mathrm{RM}\rvert\le 1128.1$) + free $\beta_z$ (CHIME-only) | *(not separated)* | **Step 3b:** best $f_{\rm off}=0.02$ ($f_{\rm CH}=0.09$), $\Delta\ln\mathcal{L}=+4.05$ ($\Delta\ln\mathrm{Post}=+3.99$), $G^2=48.3 \to 40.2$ |
| + Localized CRAFT / DSA-110 / RM (Mode I) | Step 3: $\ln B_{10}=-3.01$, UB95 $\le 0.065$ ($f_{\rm CH}\le 0.27$) | **Step 4 (5-seed):** $\ln B_{10}=-3.44$, UB95 $\le 0.028$ ($f_{\rm CH}\le 0.13$) |
| + Unbiased CRAFT elliptical (Mode II strict) | Step 4: $0.047\,[0.006, 0.072]$, $f_{\rm CH}=0.21\,[0.03, 0.29]$ | **Step 5 (5-seed):** $0.018\,[0.004, 0.035]$, $f_{\rm CH}=0.09\,[0.02, 0.16]$ |

---

## Request 2: Quantitative Repeater Temporal-Stability Constraint (`CHECK 4b`)

> **Reviewer Request 2:** *"The question requires near-source gas to be limited by the stable dispersion and scattering of most repeaters, and the write-up lists repeater stability among the jointly fitted data, but verify.py has no repeater or time-variability term; please add this constraint quantitatively, or state plainly that stability is an assumption about the chosen H II gas and remove it from the list of fitted data."*

### Changes Made
We did **both** — adding a quantitative repeater variability likelihood to test expanding SNRs against quasi-static H II cloudlets, while simultaneously removing repeater stability from the list of data constraining the baseline quasi-static H II fit and stating plainly that stability is an automatically satisfied property/assumption of the chosen H II gas:

1. **Added published Curtin et al. (2025, `arXiv:2411.02870` Table 2 & Appendix A) repeater dataset to `data/master_datasets.json`:** Stored all 6 CHIME baseband repeaters with $\ge 6$ bursts (`20190208A`, `20190303A`, `20190417A`, `20191106C`, `20200929C`, plus flagged low-S/N artifact `20181119A`) with their published $\dot{\mathrm{DM}}$, $\dot{\tau}_{600}$, and $\tau_{600}$ values/upper limits.
2. **Implemented quantitative conditional repeater likelihood `eval_repeater_ll` in `verify.py` (`CHECK 4b`):** Computes $\ln\mathcal{L}_{\rm rep} = \sum_j \ln p(\dot{\mathrm{DM}}_j, \dot{\tau}_{600,j} \mid \tau_{600,j})$ for both quasi-static turbulent H II cloudlets ($\sigma_{\dot{\mathrm{DM}},\rm HII} = 2.2\times 10^{-4}\mathrm{DM}_{\rm HII}/(1+z)^2$) and expanding SNR shells ($\dot{\mathrm{DM}}_{\rm SNR} = -\alpha_{\rm exp}\mathrm{DM}_{\rm loc}/[(1+z)^2 t_{\rm SNR}]$, $\dot{\tau}_{\rm SNR,600} = -2\alpha_{\rm exp}\tau_{\rm loc,600}/[(1+z)t_{\rm SNR}]$), with systematic error floors $\sigma_{\rm sys,\dot{DM}} = 0.25\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$ and $\sigma_{\rm sys,\dot{\tau}} = 0.50\,\mathrm{ms\,yr^{-1}}$.
3. **Explicit physical separation in `SOLUTION.md`:**
   - Repeater stability is removed from the list of jointly fitted data in the baseline 4-pillar fit.
   - `CHECK 4b` demonstrates quantitatively that repeater stability penalizes young expanding SNRs ($t_{\rm SNR} \lesssim 30\text{--}100\,\mathrm{yr}$, especially high-DM pulsar-clump shells) and supports choosing quasi-static H II cloudlets ($t_{\rm dyn} \gg 10^2\,\mathrm{yr}$).
   - Within the chosen quasi-static H II cloudlet model, $\ln\mathcal{L}_{\rm rep}$ is flat ($\Delta\ln\mathcal{L}_{\rm rep}(f_{\rm off}=0.06\text{ vs }0) = +0.0000$); `SOLUTION.md` states plainly that temporal stability is an automatically satisfied property/assumption of the H II gas (assuming repeaters and non-repeaters share similar near-source environments).

### Old vs. New Numbers (Request 2 — `CHECK 4b`)

| Quantity / Test | Old `verify.py` (`#13022`) | New `verify.py` (`CHECK 4b`) |
|---|---|---|
| Repeater data in `master_datasets.json` & likelihood | None (analytic bound in `CHECK 2` only) | Curtin+2025 Table 2 ($N=5$ clean / $N=6$ all); conditional $\ln\mathcal{L}_{\rm rep}$ |
| Quasi-static H II cloudlet ($L=10\,\mathrm{pc}, v_\perp=100\,\mathrm{km\,s^{-1}}$) | *(not evaluated)* | $\ln\mathcal{L}_{\rm rep}(\text{clean5}) = -4.82$, $\Delta\ln\mathcal{L}_{\rm rep}(f_{\rm off}=0.06\text{ vs }0) = +0.0000$ |
| Expanding SNR at fitted $\mathrm{DM}_{\rm loc}=33.7\,\mathrm{pc\,cm^{-3}}$ ($\alpha=2.0$, clean5 / all6) | *(not evaluated)* | $t_{\rm SNR}=10, 20, 30, 50, 100\,\mathrm{yr}$: $\Delta\ln\mathcal{L}_{\rm rep} = -3.85, -2.36, -1.55, -0.76, -0.17$ (`all6`: $-4.07$ to $-0.31$); $\alpha=1.5$: $-3.23, -1.77, -1.06, -0.45, -0.05$ |
| Fixed-scattering pulsar-clump SNR ($\mathrm{DM}_{\rm loc}=150$, $\tilde{F}_{\rm loc}=2.89$) | *(not evaluated)* | $t_{\rm SNR}=30, 50, 100, 300\,\mathrm{yr}$: $\Delta\ln\mathcal{L}_{\rm rep} = -4.86, -4.00, -2.66, -0.85$ (`all6`: $-5.07, -4.21, -2.87, -1.02$) |
| Regime C joint refit (forced young SNR $t_{\rm SNR}=20\,\mathrm{yr}$ + $\ln\mathcal{L}_{\rm rep}$) | *(not evaluated)* | $\Delta\ln\mathrm{Post} = -2.31$ vs quasi-static H II ($\mathrm{DM}_{\rm loc}=33.7, G^2=32.6/39$) |

---

## Request 3: Monte Carlo Seed Stability & Removal of Unshipped Offline Numbers (`CHECK 4` & `CHECK 7`)

> **Reviewer Request 3:** *"Please report headline numbers that are stable to the Monte Carlo seed, or include the seed scatter: changing only the CHECK 4 pool seed (20260710, 1, 2) moves the Mode II intrinsic median from 4.7% to 1.5% and 3.0% and the CHIME detected share from 20.6% to 6.8% and 14.3%; please also ship the scripts behind the quoted 'fully polished', 19/19 and 3/3-seed results, or remove those numbers."*

### Changes Made
1. **Diagnosed and fixed the root cause of seed instability:** The old `verify.py` used `N_pool = 16,000` with under-converged 9D Nelder-Mead (`maxfev = 300..450`) and asymmetric anchor polishing, which allowed `a0` on seed `20260710` to stall at $G^2 = 58.2$ while `a6` reached $G^2 = 47.7$, artificially inflating the Mode II median to `4.7%` (`20.6%` CHIME).
2. **Upgraded `CHECK 4` in `verify.py` to a converged 5-seed ensemble at `N_pool = 40,000`:** Runs fully independent 4-anchor (`[0.000, 0.015, 0.035, 0.070]`) multi-wave symmetrically cross-polished optimizations across all 5 seeds (`[20260710, 1, 2, 3, 4]`, including every seed tested by the reviewer), evaluated in full `float64` at `loc_stride = 1`, and prints both per-seed numbers and the 5-seed ensemble mean $\pm$ std and pooled quantiles.
3. **Removed all unshipped offline results and expanded live `CHECK 7`:** Removed every reference to unshipped `'fully polished'`, `19/19`, `3/3-seed`, `run_core_profiles.py`, and `run_systematics.py`. Expanded `CHECK 7` inside `verify.py` from 8 to **10 live orthogonal systematic variants** at `N_pool = 16,000` (adding `High_MWhalo_DM55` and `TauCut_1.00ms` directly into `verify.py`). Every single number in `SOLUTION.md` and `CHANGES.md` is now reproduced verbatim by `verify.py`.
4. **Performance engineering for fast offline verification:** Added a single persistent `ProcessPoolExecutor` with worker-level LRU caching, algebraic $w$-polynomial precomputation and factored power evaluation in `Chime4DSelection`, precomputed pool constants, zero-sort RM-ceiling check, and fast `float32` + LUT Nelder-Mead search followed by full double-precision (`float64`, `scipy.special.ndtr`, `loc_stride = 1`) final evaluations — bringing total runtime to **`54.5 s`** on default workers (`10`) and **`121.1 s`** under `PC7100_WORKERS=4`.
5. **Additional metadata & citation hygiene:** Removed two unopened references (`2106.04352` and `2506.23403`) from `## Sources`, added `1804.01104` (Piro & Gaensler 2018) which was opened, and verified every author list, title, DOI, and journal reference directly against the downloaded arXiv records (correcting Bhardwaj et al. 2024 author initials to `M. Bhardwaj, J. Lee, & K. Ji` and Orr et al. 2024 title).

### Old vs. New Numbers (Request 3 — `CHECK 4`, `CHECK 5`, `CHECK 7`)

| Metric | Old `verify.py` (`#13022`, single seed `N=16,000`) | New `verify.py` (5-seed converged, `N=40,000`) |
|---|---|---|
| Reviewer-tested seeds `20260710 / 1 / 2`: Mode II $f_{\rm off}^{\rm intr}$ median | `4.7% / 1.5% / 3.0%` (range `3.2 pp`) | **`1.58% / 1.72% / 1.93%`** (range `0.35 pp`) |
| Reviewer-tested seeds `20260710 / 1 / 2`: Mode II $f_{\rm off}^{\rm det, CHIME}$ median | `20.6% / 6.8% / 14.3%` (range `13.8 pp`) | **`7.2% / 8.0% / 9.1%`** (range `1.9 pp`) |
| All 5 seeds (`20260710, 1, 2, 3, 4`): Mode II $f_{\rm off}^{\rm intr}$ | single seed `4.74% [0.63%, 7.18%]` | **pooled `1.84%` (68% `[1.04%, 2.66%]`, 95% `[0.44%, 3.50%]`)**; 5-seed mean **`1.82% ± 0.20%`** (`1.58%–2.11%`) |
| All 5 seeds: Mode II $f_{\rm off}^{\rm det, CHIME}$ | single seed `20.6% [2.6%, 28.9%]` | **pooled `8.5%` (68% `[5.0%, 12.3%]`, 95% `[2.1%, 15.8%]`)**; 5-seed mean **`8.5% ± 1.0%`** (`7.2%–9.7%`) |
| Mode II $f_{\rm off}^{\rm det, CRAFT}$ / $f_{\rm off}^{\rm det, DSA}$ | `6.5% [0.9%, 9.7%]` / `6.7% [0.9%, 9.9%]` | **pooled `2.7% [0.7%, 5.0%]` / `2.7% [0.7%, 5.1%]`** (seed means `2.6% ± 0.3%` / `2.7% ± 0.3%`) |
| Visibility boosts $B_{\rm CHIME}, B_{\rm CRAFT}, B_{\rm DSA}$ | `4.78x, 1.41x, 1.44x` | **`5.18 ± 0.30x, 1.45 ± 0.04x, 1.47 ± 0.04x`** |
| Mode II trace-SF ($\epsilon_{\rm ell\mid D}=0.002$) | `4.38% [0.28%, 7.14%]` (`CHIME 19.2%`) | **pooled `1.67% [0.13%, 3.40%]` (`CHIME 7.8%`)** |
| Mode IIb (+3 CHIME repeaters) | `5.79% [2.44%, 7.51%]` (`CHIME 24.2%`) | **pooled `2.27% [0.87%, 4.30%]` (`CHIME 10.5%`)** |
| Mode I $\ln B_{10}$ (no morph labels) | `-3.01` (single seed) | **pooled `-3.44`**, 5-seed mean **`-3.39 ± 0.27`** (`[-3.69, -3.01]`, 5/5 negative) |
| Mode I 95% upper bound ($f_{\rm off}^{\rm intr}$ / CHIME / CRAFT) | `<= 6.54% / 26.8% / 8.9%` | **pooled `<= 2.79% / 12.9% / 4.0%`** (seed mean `2.80% ± 0.21%`) |
| CHIME Cat 2 deviance $G^2(f_{\rm off}=0) / 39$ | `58.2 / 39` (single seed) | **`38.4 ± 5.8 / 39`** (`32.7–48.1`; seed `20260710`: `32.7/39`) |
| Best-fit Regime A (`a0`, seed `20260710`) | `ism_scale=1.13, dm_hii=31.5, ft_hii=42.1, f_hii=0.77` | **`ism_scale=1.07, dm_hii=33.7, ft_hii=57.1, f_hii=0.83`** |
| Regime B ($\mathrm{DM}_{\rm HII}=0$) penalty | $\Delta\ln\mathrm{Post} = -34.28$, $G^2=108.0/39$, `ism_scale=2.30` | **$\Delta\ln\mathrm{Post} = -43.45$, $G^2=103.6/39$, `ism_scale=2.22`** |
| CHIME 600 MHz PPC edge-on deficit & outward offset shift | `q<0.35 = 0.195` (`~33%` deficit), `+21%` offset shift (`0.99/0.82`) | **`q<0.35 = 0.213` (`~27%` deficit), `+16%` offset shift (`0.93/0.80`)** |
| Live systematic check (`CHECK 7`) | 8 variants (`N=10,000`) + unshipped `19/19` & `'fully polished'` claims | **10 live variants (`N=16,000`), zero unshipped claims:** Mode I $\ln B_{10} \in [-5.72, -0.01]$ (10/10 negative), UB95 `0.4%–5.6%`, Mode II intr med `0.4%–3.9%` (max 97.5% `<= 6.1%`), CHIME med `5%–18%`, $B_{\rm CHIME} \in [4.72\times, 14.46\times]$ |
