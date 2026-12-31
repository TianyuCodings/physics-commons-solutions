# Changes Addressing Reviewer Requests on Issue #14843 (PC-001344)

**Recommended Issue #14843 Title (optional minor precision update):**
- Old: `[PC-1344] Solution: Matched hard-sphere simulation: R_g exponent b rises by +0.029 +/- 0.003 over phi 0.495-0.540 on fixed n in [2,7]; window cutoffs inflate it`
- New (unchanged to 3 decimals, or `+0.030 +/- 0.003`): `[PC-1344] Solution: Matched hard-sphere simulation: R_g exponent b rises by +0.030 +/- 0.003 over phi 0.495-0.540 on fixed n in [2,7]; window cutoffs inflate it` (exact regenerated value: `+0.0295 +/- 0.0026` true SANN-raw, `+0.0321 +/- 0.0055` error-matched).

---

## Point 1
> *1. Please add the production simulation code and raw output behind Section 4 of verify.py (run_campaign.py, ecmc_engine.py, analyze_campaign.py, campaign_N4000_data.npz or per-configuration clusters) and state the initial configurations and equilibration and sampling lengths in Section 2 of SOLUTION.md, so that the embedded per-replica sums can be regenerated.*

### What Changed
1. **Added complete production simulation, analysis, and raw per-configuration cluster data** in `/workspace/submission/PC-001344/`:
   - `ecmc_engine.py`: Complete 3D straight Event-Chain Monte Carlo + Metropolis Diameter Swap simulator (`ECMCSimulator`), 5-stage Barker–Henderson-matched harmonic Langevin initializer (`random_bh_init_hs`), exact overlap checker (`count_overlaps_exact`), and exact SANN + ten Wolde $q_6$ cluster/morphology analyzer (`sann_q6_clusters_numpy`, computing both SANN-raw `tr` and SANN-union `tu`). Numba `@njit` accelerates production runs and is verified bit-for-bit (`0.00e+00` diff) against the pure-NumPy fallback; `verify.py` sets `ECMC_DISABLE_NUMBA=1` and asserts `"numba" not in sys.modules`.
   - `run_campaign.py`: Deterministic driver that regenerated the full 80-replica $N=4{,}000$ campaign across all 10 packing fractions $\phi \in \{0.495, 0.500, \dots, 0.540\}$ with fixed seeds (`seed = 100000 + 1000*phi_idx + rep`, `obs_seed = 900000 + 1000*phi_idx + rep`) and strict uniform sampling effort ($250$ snapshots/replica $= 2{,}000$ snapshots/$\phi = 8.0 \times 10^6$ particle-samples/$\phi$; $8.00 \times 10^7$ particle-samples total, up from $6.59 \times 10^7$ in the prior submission). Also supports `--smoke-test`.
   - `campaign_N4000_data.npz` ($3.40\text{ MB}$ compressed): Raw per-configuration individual cluster arrays (`tr_clusters`: $77{,}455 \times 10$ including `(phi_idx, rep, snap, n, Rg, z_int, r_nn, kap2, xi_xt, xi_fl)`; `tu_clusters`: $77{,}161 \times 5$; `ob_clusters`: $39{,}449 \times 5$), plus per-snapshot (`snap_meta`: $10 \times 8 \times 250 \times 10$) and per-replica (`rep_meta`: $10 \times 8 \times 21$) thermodynamic, overlap, and autocorrelation metadata.
   - `analyze_campaign.py`: Pure-NumPy/SciPy analysis script that loads `campaign_N4000_data.npz`, reduces raw clusters to per-replica sufficient statistics (explicitly verifying $\max|\text{raw OLS} - \text{SS fit}| = 9.74 \times 10^{-8}$), and computes all jackknife WLS fits, paired window-bias decompositions, and morphology trends.
2. **Removed hardcoded production tables from `verify.py`**: Deleted all ~3,200 lines of hardcoded `CAMPAIGN_META`, `CAMPAIGN_TR_SS`, `CAMPAIGN_TU_SS`, `CAMPAIGN_OB_SS`, and `CAMPAIGN_TR_MORPH` arrays from `verify.py`. Section 4 of `verify.py` now loads `campaign_N4000_data.npz` directly via `analyze_campaign.py`, and Section 1 directly tests `ecmc_engine.ECMCSimulator(..., use_numba=False)`.
3. **Explicitly documented initialization, equilibration, and sampling protocol in Section 2 of `SOLUTION.md`**:
   - **Initial configurations**: Deterministic 4% Gaussian diameters randomly permuted per replica; uniform random gas in $[0, L)^3$; 5-stage Barker–Henderson harmonic Langevin relaxation (`k = 100, 600, 3000, 18000, 60000`; `dt = 0.015, 0.007, 0.0032, 0.0012, 0.00065`; `80, 100, 100, 80, 60` steps) + exact hard-sphere overlap projection (`nov_init = 0` in all 80 replicas).
   - **Equilibration length**: $400$ ECMC+Swap sweeps/replica ($160$ chains/axis $\times$ 3 axes, $\ell_{\text{chain}} = 0.5\,L \implies 240\,L/\text{sweep} = 96{,}000\,L$ total displacement, delivering $6{,}737\text{--}9{,}474$ collisions/particle) interleaved with $N = 4{,}000$ swap proposals/sweep ($400$ swap proposals/particle; `nov_eq = 0`).
   - **Sampling length**: $250$ configurations/replica ($2{,}000$ snapshots/$\phi$, $20{,}000$ total $= 8.00 \times 10^7$ particle-samples), spaced by $3$ ECMC+Swap sweeps ($720\,L$ displacement, $50.4\text{--}68.8$ collisions/particle, $3N$ swap proposals between snapshots; total production $750$ sweeps $= 180{,}000\,L$, $12{,}597\text{--}17{,}209$ collisions/particle; `nov_end = 0`, $|\Delta Z_{\text{h2}-\text{h1}}| \le 0.33\%$, $\text{AC1}(n_1) = 0.080\text{--}0.171$, `max_n_tr <= 58`).

### Old vs New Production Campaign Numbers (Matched `[2, 7]`, unbinned)
| Quantity | Old (hardcoded, $6.59\times 10^7$ samples) | New (`campaign_N4000_data.npz`, $8.00\times 10^7$ samples) |
| :--- | :---: | :---: |
| Total clusters (`tr` / `ob`) | $54{,}698$ / $27{,}432$ | $77{,}455$ / $39{,}449$ (plus $77{,}161$ `tu`) |
| `tr` $[2,7]$ $\Delta b$ ($z$) | $+0.0288 \pm 0.0026$ ($+11.2$) | $+0.0295 \pm 0.0026$ ($+11.51$) |
| `tr` $[2,7]$ $\Delta a$ ($z$) | $-0.0129 \pm 0.0008$ ($-16.0$) | $-0.0128 \pm 0.0008$ ($-15.8$) |
| `tu` $[2,7]$ $\Delta b$ ($z$) | $+0.0296 \pm 0.0035$ ($+8.5$) | $+0.0271 \pm 0.0022$ ($+12.32$) |
| `ob` $[2,7]$ $\Delta b$ ($z$) | $+0.0290 \pm 0.0045$ ($+6.5$) | $+0.0321 \pm 0.0055$ ($+5.86$) |
| `ob` $[2,7]$ $\Delta a$ ($z$) | $-0.0110 \pm 0.0011$ ($-9.8$) | $-0.0125 \pm 0.0010$ ($-12.2$) |
| Pooled `tr` ($a, b$) | $0.5466, 0.3635$ | $0.5469, 0.3630$ (Kürten Fig. 4B: $0.550, 0.363$) |
| Lag-1 AC1 across snapshots | $0.144\text{--}0.569$ | $0.080\text{--}0.171$ |

---

## Point 2
> *2. Please report in SOLUTION.md all the matched [2,7] experimental weightings that verify.py prints (Delta b from about +0.016 to +0.080 for stored labels, with z up to 4.55), justify the preferred one, and revise the statements on agreement and on needing 3.4 times more data accordingly.*

### What Changed
1. **Reported ALL seven matched-$[2,7]$ experimental weightings in `SOLUTION.md` (Result item 4 and Table 2)** and in `verify.py` Section 2 & 4 (also directly re-verified `ZENODO_GT_SS` to $5 \times 10^{-9}$ from all 28 raw `movie.xyz` files downloaded from Zenodo `18317644`):
   - Stored labels (`gt_clean_nopbc`, 4-movie jackknife WLS, plus unweighted OLS across the 7 $\phi$ points):
     - `binned_sem` ($C_n \ge 3$): $\Delta b = +0.0157 \pm 0.0154$ ($z = +1.02$; OLS $+0.0206 \pm 0.0225, z = +0.91$)
     - `binned_pooled_sem` (Gauss–Markov $\sigma_{\text{pool}}(n)/\sqrt{C_n}$, no bin drop): $\Delta b = +0.0273 \pm 0.0154$ ($z = +1.77$; OLS $+0.0272 \pm 0.0189, z = +1.44$)
     - `unbinned` (preferred): $\Delta b = +0.0294 \pm 0.0177$ ($z = +1.66$; OLS $+0.0308 \pm 0.0214, z = +1.44$)
     - `fixed_weight` ($\phi$-independent $w_n$): $\Delta b = +0.0480 \pm 0.0189$ ($z = +2.54$; OLS $+0.0442 \pm 0.0220, z = +2.01$)
     - `log_binned_unw`: $\Delta b = +0.0625 \pm 0.0182$ ($z = +3.43$; OLS $+0.0576 \pm 0.0234, z = +2.46$)
     - `binned_unw`: $\Delta b = +0.0797 \pm 0.0175$ ($z = +4.55$; OLS $+0.0662 \pm 0.0260, z = +2.55$)
     - `binned_rms_unw`: $\Delta b = +0.0852 \pm 0.0188$ ($z = +4.54$; OLS $+0.0723 \pm 0.0278, z = +2.60$)
   - Recomputed SANN (`sann_raw_nopbc`, WLS): spans $+0.0255 \pm 0.0179$ ($z = +1.43$, `fixed_weight`) through $+0.0320$ (`binned_pooled_sem`), $+0.0371$ (`unbinned`), $+0.0375$ (`log_binned_unw`), $+0.0479$ (`binned_unw`), $+0.0503$ (`binned_sem`), to $+0.0547 \pm 0.0176$ ($z = +3.11$, `binned_rms_unw`).
2. **Added rigorous justification of the preferred weighting (`unbinned`, confirmed by `binned_pooled_sem`)**:
   - Showed that `binned_sem` ($C_n \ge 3$) drops high-$n$ bins at $\phi \le 0.505$ (shrinking $\phi = 0.495$ to $[2,4]$ because $C_5=2, C_6=0, C_7=1$) and relies on noisy per-bin sample variances $s_n^2$.
   - Diagnosed the double small-sample artifact behind unweighted bin-mean fits (`binned_unw` $z = +4.55$, `log_binned_unw` $z = +3.43$, `binned_rms_unw` $z = +4.54$): at $\phi = 0.495$, giving equal weight to $C_2 = 76$ dimers and the single $C_7 = 1$ heptamer ($R_g = 0.9359$, in movie 2) drags $b(0.495)$ down to $0.2798$ (matching Kürten et al.'s Fig. 4D value $0.2786$), while 3 of 4 leave-one-movie-out jackknife folds retain the identical $n=7$ datum (`[0.2767, 0.2795, 0.2983, 0.2878]`), collapsing the jackknife SE to $0.0146$ and awarding $\phi = 0.495$ $22.8\%$ of total WLS weight (exceeding $\phi = 0.540$'s $20.1\%$ despite $6.5\times$ fewer clusters). Unweighted OLS across the 7 $\phi$ points drops `binned_unw` from $z=+4.55$ to $z=+2.55$.
3. **Revised statements on simulation–experiment agreement**:
   - Old: blanket claim of $0.02\sigma$ slope agreement and $0.02\sigma\text{--}0.72\sigma$ per-$\phi$ agreement without weighting qualification.
   - New: explicitly states that agreement is **weighting-dependent** on the sparse 28-movie dataset—close agreement holds under variance-aware full-window estimators (`unbinned`: slope diff $0.15\sigma$, per-$\phi$ $0.06\sigma\text{--}0.75\sigma$; `binned_pooled_sem`: slope diff $0.32\sigma$, max per-$\phi$ $0.69\sigma$; `binned_sem`: $0.98\sigma$), whereas unweighted bin-mean fits (`binned_unw`, `binned_rms_unw`) exhibit **$2.51\sigma$ slope tension** ($2.61\sigma\text{--}2.62\sigma$ at $\phi = 0.495$) against `Sim(ob)` ($\Delta b_{\text{ob}} = +0.0266 \pm 0.0119$ for `binned_unw`). Also transparently notes the $1.9\sigma$ difference in $\Delta a$ (`-0.0040 +/- 0.0043` vs `-0.0125 +/- 0.0010`).
4. **Revised statements on needing "$3.4\times$ more data"**:
   - Old: unqualified statement that detecting $\Delta b \approx +0.029$ at $3\sigma$ requires $\sim 3.4\times$ ($\approx 13$ movies/$\phi$).
   - New: explicitly scoped to well-calibrated variance-aware full-window estimators: under preferred `unbinned` ($\text{SE} = 0.0177$), detecting $\Delta b_{\text{ob}} = +0.0321$ at $3\sigma$ (resp. $5\sigma$) requires **$2.7\times$ ($\approx 11$ movies/$\phi$)** [resp. $7.6\times$, $\approx 30$ movies/$\phi$] (or $3.2\times / 13$ movies/$\phi$ against $\Delta b_{\text{tr}} = +0.0295$); under `binned_pooled_sem` ($\text{SE} = 0.0154$, target $\Delta b_{\text{ob}} = +0.0324$), $3\sigma$ requires **$2.0\times$ ($\approx 8$ movies/$\phi$)** [resp. $5.7\times$, $\approx 23$ movies/$\phi$]. Explicitly notes that unweighted bin-mean fits nominally exceed $3\sigma$ on the archived 28 movies only because of the $\phi=0.495, C_7=1$ leverage artifact, and in well-sampled simulations actually have $2.2\times\text{--}2.4\times$ *worse* SE than `unbinned`.

---

## Point 3
> *3. Please explain the source of the list kurten_nmax_10 in verify.py (it covers ten packing fractions, while the published fits cover seven) or replace it, and revise the 36-43% window-bias share: your all-n fits (0.0453 true, 0.0406 error-matched) give roughly 36% and 29%.*

### What Changed
1. **Explained and completely removed `kurten_nmax_10`**:
   - Origin of the previous list: `kurten_nmax_10 = [7, 8, 10, 12, 13, 14, 17, 20, 23, 28]` in the previous `verify.py` approximated the upper cluster sizes of the 7 experimental/SI barrier curves in Kürten et al. (`sFigIndividualBarriers.pdf` / Zenodo) and linearly interpolated 3 intermediate packing fractions ($\phi = 0.510, 0.515, 0.525$) not present in the 7-state-point Zenodo archive.
   - Replacement: `kurten_nmax_10` has been **completely deleted** from `verify.py` and `analyze_campaign.py` and replaced with two strictly sourced, zero-interpolation decompositions (Table 4 in `SOLUTION.md`):
     1. **10-$\phi$ uniform-sampling-effort all-$n$ fits** ($8.0 \times 10^6$ particle-samples at every $\phi$, no artificial truncation).
     2. **Exact 7-$\phi$ Zenodo-observed cutoffs** $n_{\max}^{\text{Zenodo}}(\phi) = [7, 8, 10, 11, 21, 19, 23]$ at $\phi \in \{0.495, 0.500, 0.505, 0.520, 0.530, 0.535, 0.540\}$, computed and asserted directly against `ZENODO_GT_SS` inside `verify.py` (also noting in `SOLUTION.md` Comparison that `sFigPowerLaw.pdf` itself actually contains 11 experimental and 19 simulation state points across $[0.495, 0.540]$, all of which are now audited in `verify.py` Section 2).
2. **Revised the $36\%\text{--}43\%$ window-bias share everywhere** (Result, Claim, Which open part, Table 4, Comparison) and added **paired replica-jackknife WLS** error bars on $\Delta(b_{\text{unm}} - b_{[2,7]})$:
   - **Old (using `kurten_nmax_10`)**: $42.9\%$ (`tr`: $+0.0504$ vs $+0.0288$) and $35.7\%$ (`ob`: $+0.0451$ vs $+0.0290$), summarized as $36\%\text{--}43\%$ (while old all-$n$ gave $36.4\%$ `tr` and $28.6\%$ `ob`).
   - **New (regenerated uniform-effort $8.00 \times 10^7$-sample campaign, zero ad-hoc cutoffs)**:
     - **True SANN-raw (`tr`)**:
       - 10-$\phi$ all-$n$ (unbinned): $+0.0405 \pm 0.0033$ vs $+0.0295 \pm 0.0026 \implies$ excess $+0.0110$ (**$27.1\%$**; paired WLS $+0.0116 \pm 0.0029$, $z = +4.00\sigma$, **$28.5\%$**).
       - 7-$\phi$ exact Zenodo $n_{\max}$ (unbinned): $+0.0465 \pm 0.0039$ vs $+0.0284 \pm 0.0027 \implies$ excess $+0.0180$ (**$38.8\%$**; paired WLS $+0.0162 \pm 0.0042$, $z = +3.89\sigma$, **$34.9\%$**).
     - **True SANN-union (`tu`)**: $38.7\%$ (paired $32.8\%$, $z=+4.21\sigma$) on 10-$\phi$ all-$n$; $43.4\%$ (paired $40.2\%$, $z=+5.56\sigma$) on 7-$\phi$ Zenodo $n_{\max}$.
     - **Error-matched (`ob`)**:
       - 10-$\phi$ all-$n$ (unbinned): $+0.0335 \pm 0.0050$ vs $+0.0321 \pm 0.0055 \implies$ unpaired $+0.0014$ (**$4.1\%$**), paired WLS $+0.0065 \pm 0.0026$ ($z = +2.49\sigma$, **$19.3\%$**); under `binned_sem`, $+0.0407$ vs $+0.0316$ (**$22.5\%$**).
       - 7-$\phi$ exact Zenodo $n_{\max}$ (unbinned): $+0.0349 \pm 0.0065$ vs $+0.0316 \pm 0.0061 \implies$ unpaired $+0.0033$ (**$9.6\%$**), paired WLS $+0.0057 \pm 0.0040$ ($z = +1.43\sigma$, **$16.5\%$**).
       - Explained physically why `ob` has a smaller unbinned window-bias share at high sampling depth: localization noise and $1.5\%$ particle deletion preferentially strip ramified surface tendrils from large near-critical high-$\phi$ clusters ($n_{\text{true}} \sim 25\text{--}58$), leaving compact crystalline cores at $\phi = 0.540$.
     - **Zenodo experiment (`gt_clean`, unbinned)**: $+0.0443 \pm 0.0173$ (all-$n$) vs $+0.0294 \pm 0.0177$ ($[2,7]$), apparent share **$33.6\%$**.

---

## Verification Check
- Executed from `/tmp`: `cd /tmp && python3 -W error /workspace/submission/PC-001344/verify.py`
- Result: **Exit code `0`**, zero warnings, total wall-clock runtime **`69.5s`**, Python 3 stdlib + NumPy + SciPy only (`"numba" not in sys.modules` asserted), zero network calls, loading `campaign_N4000_data.npz` directly.
- Also tested `python3 /workspace/submission/PC-001344/analyze_campaign.py` standalone (exit code `0`) and `python3 /workspace/submission/PC-001344/run_campaign.py --smoke-test` (exit code `0` in `0.6s`).
