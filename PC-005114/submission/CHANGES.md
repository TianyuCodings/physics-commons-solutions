# Revision Summary (`CHANGES.md`) — PC-005114 (Issue #14978)

Every numbered review item from Issue #14978 (`pc-intake:revision-1`) **and** all 12 independent peer-review audit findings (CRITICAL-1..3, MAJOR-4..8, MINOR-9..12) have been rigorously resolved in `verify.py` and `SOLUTION.md`.

---

## Independent Peer-Review Audit Fixes (v3 Final Polish)

1. **[CRITICAL-1] Removed false `"AIC-gated"` label on Long Valley Caldera & added strict uniform AIC-gated pooled model:**
   - Added `rs_lrt_daic` in `verify.py` to compute and print Long Valley's 2007–2013 training nested LRT and $\Delta\mathrm{AIC} = \mathrm{LRT} - 4.0$ (`RDOM-MWTP dE`: `LRT = +2.56, Delta-AIC = -1.44 < 0`; `RDOM U`: `LRT = +1.94, Delta-AIC = -2.06 < 0`; previously `LRT = +3.01, Delta-AIC = -0.99` and `LRT = +2.16, Delta-AIC = -1.84` prior to the 400-day compensator fix).
   - Clarified everywhere that **AIC gating ($\Delta\mathrm{AIC} > 0$)** is applied to the 1-extra-parameter monotonic log-linear models in **The Geysers** ($\Delta\mathrm{AIC} = +0.34 > 0$, kept) and **BSZ** ($\Delta\mathrm{AIC} = -2.00 < 0$, gated out), whereas **Long Valley** uses a **physics-motivated** 3-parameter Dieterich Rate-and-State GNSS driver (`RDOM`–`MWTP`).
   - Added and reported **both** `M5_StrictAIC` (strict uniform AIC gate across all regions, where Long Valley & BSZ revert to `M3`: pooled `+0.0516`, count `+0.0432`, space `+0.0084`) and `M5_Fused_Hybrid` (physics-motivated Long Valley RS-GNSS + AIC-gated Geysers & BSZ: pooled `+0.0630`, count `+0.0532`, space `+0.0099`).

2. **[CRITICAL-2] Eliminated all residual telemetry causality / lookahead bugs:**
   - **(a) Long Valley `lag = 0.0 d`:** Explicitly labeled `0.0 d` in `verify.py`, `SOLUTION.md`, and `CHANGES.md` as a **non-causal same-day upper bound** (UNR `.tenv3` daily epochs average `[d 00:00, d+1 00:00 UTC)`), and noted that real-time UNR rapid/final processing adds ~1–2 d / ~14 d latency beyond `lag = 1 d`.
   - **(b) Zero backward `yg[0]` leak in `causal_locf` (`lag = 90 d, 365 d`):** Fixed `causal_locf` to return `NaN` whenever `d - lag < tg[0]` (eliminating the leak of `2006-11-05` `yg[0]` across the first 33 d at `lag = 90 d` and 308 d at `lag = 365 d`), and added `causal_diff_ema` holding increments identically at `0.0` until day `k0` when `tg[0]` has causally arrived. Printed **both** fixed `1 d` RS parameters (`+0.0323 [non-causal UB], +0.0297, +0.0270, +0.0310, +0.0263, +0.0236`) and per-lag refitted RS parameters (`+0.0254 [non-causal UB], +0.0297, +0.0314, +0.0295, +0.0327, -0.3808` where losing 308 days of 2007 training at `365 d` causes weak 3-parameter RS identifiability with `ta = 118.9 yr`).
   - **(c) The Geysers NWIS `11463000` timezone overlap:** Switched NWIS daily discharge lag from `1.0 d` to **`2.0 d`** (daily Pacific-time mean stamped `d - 2` ends at `(d - 1) 07:00/08:00 UTC`, 16–17 h before `d 00:00 UTC` — strictly zero PST/PDT–UTC overlap). Updated all Geysers (`beta = +0.062, LRT = +2.34, Delta-AIC = +0.34`, `M4a tot = +0.0092, p = 0.0005`, `M5 = +0.0134`) and pooled metrics.

3. **[CRITICAL-3] `## Sources` hygiene & reproducible data URLs:**
   - Removed uncited Sources (`Hainzl & Ogata 2005`, `Kumazawa & Ogata 2014`, `Li, Smith & Ross 2021`) and cited `Ross et al. (2020)` explicitly in System 5 Cahuilla prose, so 100% of listed sources are both opened/verified and cited.
   - Replaced stale v1 identifier `PMC12775103` with Bañales et al. (2025)'s verified DOI `10.1038/s41598-025-30205-z`.
   - Documented exact USGS ComCat FDSNWS query parameters and all 10 catalog bounding boxes/cutoffs/time spans, exact UNR station URLs (`RDOM.IGS20.tenv3`, `MWTP.IGS20.tenv3`, `P506.IGS20.tenv3`), and exact USGS NWIS query string (`parameterCd=00060&startDT=2014-01-01&endDT=2025-01-01`) in both `verify.py` and `SOLUTION.md`.

4. **[MAJOR-4 & 5] 100% uncached Part III cell-size stability + exact Gamma-Gaussian `erf` cell integration + honest Long Valley active-swarm p-values:**
   - Removed **all** caching (`cached` / `caches`) in Part III: every grid resolution in Table III.A (`12x12..36x36`) and Table III.B (`0.6x / 1.0x / 1.5x` across all 8 systems) re-fits training-only ETAS MLEs, external drivers, and temporal filters cleanly from scratch (full runtime `23.1 s`, well under 60 s).
   - Replaced cell-center evaluation (`sub=1`) throughout Parts II–III with exact analytic cell integration of the 2D isotropic power-law kernel via its 32-node Gamma$(q-1,1)$ scale mixture of 2D Gaussians (`kernel_cell_exact` using separable 1D `erf` differences: verified against 2D `dblquad` to $5.04\times 10^{-6}$ at $d=0.09\text{ km}$ on a $4\text{ km}$ cell). Added a 3-way discretization cross-check at Long Valley `24x24` showing `Exact Gamma-erf` improves `M1_StatETAS` OOS spatial LL by `+98.7 nats` over `Cell-Center 1x1` (`-10292.1` vs `-10390.8`) and matches `15x15` midpoint quadrature (`-10294.7`) to all 4 decimal places (`FULL spc M3=+0.0151, M5=+0.0183; ACT spc M3=+0.0092, M5=+0.0081/+0.0082`).
   - Explicitly printed Long Valley **active-swarm** spatial p-values (`p_spc`) across all 5 grids in Table III.A (`M3`: `0.237–0.467`; `M5`: `0.383–0.662`) and candidly noted that active-swarm spatial gains are positive across all resolutions (`+0.0050` to `+0.0092`, positive IGPA `+0.0096` to `+0.0155`) but **not individually statistically significant at $\alpha = 0.05$**. Candidly acknowledged that switching from `h = max(d0, 0.55*cw)` to `h = d0` was motivated by the revision grid-stability diagnostic rather than zero-touch pre-registration.

5. **[MAJOR-6, 7, 8] Corrected `M3` vs `M3a` claim on Systems 7–8, fixed 400-day ETAS compensator consistency, and disclosed all hyperparameters:**
   - Fixed the false v2 statement claiming 88–96% spatial rescue over `M3a` on Systems 7–8: explicitly reported in `verify.py`, `SOLUTION.md`, and below that static-space `M3a` outperforms `M3` on **2016 Bombay Beach** (`+0.0253` [spc `+0.0137`] vs `+0.0112` [spc `-0.0004`]) and **2020 Westmorland** (`+0.0023` [spc `+0.0015`] vs `-0.0001` [spc `-0.0010`]); `M3` beats `M3a` on 6/8 systems (pooled `+0.0503` vs `+0.0159`), while `M2b` improves spatial IGPE over `M2a` on all 8/8.
   - Fixed `fit_st_etas_mle` so `rem0 = np.minimum(np.maximum(T0 - t, 0.0), 400.0)` and `rem1 = np.minimum(np.maximum(T1 - t, 0.0), 400.0)` match the 400-day pair-sum horizon identically, and reparameterized directly in $(\ln n_{\mathrm{br}}, \alpha)$ so $n_{\mathrm{br}} \le 0.94$ is an exact smooth box constraint (eliminating penalty stiffness; improving Long Valley NLL by 17 nats and Geysers `M1` OOS LL by `+20.1 nats`). Reported both $n_{\mathrm{inf}}$ and 400-day effective branching ratio $n_{400} = n G(400)$ (`0.296` at The Geysers vs `0.439–0.834` in tectonic/caldera swarms).
   - Removed the `"zero per-swarm tuning / fixed universal algorithmic parameters"` overclaim, added a complete **Hyperparameter & Protocol Disclosure Table** in `SOLUTION.md` (tabulating all shared and region-specific settings), and explicitly flagged that **System 5 (Cahuilla) trains on only 23 training events (2015–2016)**.

6. **[MINOR-9, 10, 11, 12] Final hygiene fixes:**
   - Computed `count_out_of_box` strictly on the actual evaluated test window `[dte0, dte1)` with exact denominators matching `N_obs` across all 8 systems (including BSZ Systems 6–8: `2/317`, `0/139`, `0/440`), and replaced BSZ `make_grid` with `make_grid_box(-18, 18, -22, 22, ..., pad_frac=0.05)` so percentile shrinkage no longer distorts BSZ bounds (`cw = 2.00 km`).
   - Documented the `* 6.0` factor in `run_kalman_bg` (`stationary std = sqrt(6) * 0.18 = 0.441`).
   - Fixed Part I math wording: clearly separated pure renewal factor $\overline{M}_{1\mathrm{d}}^2 = 2.492\times$ from intermittency-adjusted $\overline{M}_{1\mathrm{d}}^2(\mathcal{J}_{1\mathrm{d}}/\mathcal{J}_{\mathrm{stoch}}) = 2.31\times$, and clarified that Jensen convexity makes adiabatic mean-field IGPE a *lower bound* on stochastic continuous-time IGPE.
   - Removed hardcoded local filesystem paths from `SOLUTION.md` and `CHANGES.md`, formatted `## Claim` as plain `partial result` (no bold), verified `python3 -W error verify.py` exits `0` in `23.1 s`, and embedded 100% verbatim stdout.

---

## Summary of Benchmark Evolution (v1 #14978 vs v2 vs Audited Final v3)

| Metric / Evaluation (Baseline `1.0x` Grid) | v1 (#14978) | v2 (Train Grids, `sub=1`, 1d GY, old MLE) | Final v3 (Exact `Gamma-erf`, 400d MLE, 2d GY, Uncached) |
| :--- | ---: | ---: | ---: |
| Long Valley Full `M3` (`tot` / `cnt` / `spc` / `p_spc`) | `+0.0761` / `+0.0671` / `+0.0090` / — | `+0.0818` / `+0.0626` / `+0.0192` / `0.0028` | `+0.0976` / `+0.0825` / `+0.0151` / `0.0278` |
| Long Valley Full `M4b` (`tot` / `cnt` / `spc` / `p_spc`) | `+0.0350` / `+0.0254` / `+0.0097` / — | `+0.0380` / `+0.0241` / `+0.0139` / `0.0009` | `+0.0427` / `+0.0297` / `+0.0130` / `0.0110` |
| Long Valley Full `M5` (`tot` / `cnt` / `spc` / `p_spc`) | `+0.0976` / `+0.0873` / `+0.0104` / — | `+0.1063` / `+0.0823` / `+0.0240` / `0.0041` | `+0.1229` / `+0.1046` / `+0.0183` / `0.0480` |
| Long Valley Full `M5` vs `M3` paired HAC (`dIGPE_tot`, $p$) | `+0.0215` ($0.0001$) | `+0.0244` ($<10^{-4}$) | `+0.0253` ($<10^{-4}$) |
| Long Valley Active `M3` (`tot` / `spc` / `p_spc` / `IGPA`) | `+0.1236` / `+0.0038` / — / `+0.0143` | `+0.1279` / `+0.0164` / `0.0772` / `+0.0234` | `+0.1573` / `+0.0092` / `0.3560` / `+0.0150` |
| Long Valley Active `M5` (`tot` / `spc` / `p_spc` / `IGPA`) | `+0.1393` / `+0.0029` / — / `+0.0142` | `+0.1453` / `+0.0177` / `0.0840` / `+0.0262` | `+0.1761` / `+0.0081` / `0.4728` / `+0.0148` |
| Long Valley Active `M5` vs `M3` paired HAC (`dIGPE_tot`, $p$) | `+0.0157` ($0.0055$) | `+0.0174` ($0.0006$) | `+0.0188` ($0.0026$) |
| Long Valley CSEP Calib Area $A$ (`M1` / `M3` / `M4b` / `M5`) | `0.073` / `0.077` / `0.071` / `0.075` | `0.085` / `0.079` / `0.080` / `0.076` | `0.069` / `0.057` / `0.059` / `0.050` |
| Long Valley Training RS-GNSS (`dE` LRT / $\Delta$AIC) | unreported | `+3.01` / `-0.99` (unreported) | `+2.56` / `-1.44` (printed; NOT AIC-gated) |
| The Geysers `M4a` (`tot`, $p$) / `M5` (`tot`, `spc`, $p_{\mathrm{tot}}$) | `+0.0116` ($0.0006$) / `+0.0205`, `+0.0123` ($0.062$) | `+0.0117` ($0.0006$) / `+0.0254`, `+0.0169` ($0.039$) | `+0.0092` ($0.0005$) / `+0.0134`, `+0.0076` ($0.184$) |
| 2015 San Ramon `M2b` (`tot`, `spc`) / `M3` (`tot`, `spc`) | `+0.3053`, `-0.1120` / `+0.0160`, `-0.0041` | `+0.3846`, `-0.0303` / `+0.0180`, `-0.0017` | `+0.3621`, `-0.0362` / `+0.0154`, `-0.0018` |
| 2025–2026 San Ramon `M3` (`tot`, `spc`, $p_{\mathrm{spc}}$) | `+0.0143`, `+0.0024` | `+0.0159`, `+0.0040` ($0.0177$) | `+0.0145`, `+0.0021` ($0.1018$) |
| Cahuilla 2017–2019 ($n_{\mathrm{tr}}=23$) `M2b` / `M3` (`tot`, `spc`) | `+0.2133` / `+0.0146`, `-0.0033` | `+0.2627` / `+0.0162`, `-0.0017` | `+0.3945` / `+0.0229`, `-0.0008` |
| 2012 Brawley `M3` (`tot`, `spc`) | `+0.0199`, `+0.0059` | `+0.0151`, `+0.0012` | `+0.0171`, `+0.0023` |
| 2016 Bombay Beach `M3a` vs `M3` (`tot`, `spc`) | — / `+0.0122`, `-0.0012` | `+0.0266`, `+0.0132` vs `+0.0121`, `-0.0014` | `+0.0253`, `+0.0137` vs `+0.0112`, `-0.0004` |
| 2020 Westmorland `M3a` vs `M3` (`tot`, `spc`) | — / `+0.0007`, `+0.0000` | `+0.0013`, `+0.0006` vs `-0.0008`, `-0.0015` | `+0.0023`, `+0.0015` vs `-0.0001`, `-0.0010` ($p=0.983$) |
| Pooled 8-Eval `M2a` (`tot` / `cnt` / `spc`) | `-0.2063` (0/8 pos) | `-0.2044` / `+0.0039` / `-0.2083` (0/8 pos) | `-0.2002` / `+0.0282` / `-0.2284` (0/8 pos) |
| Pooled 8-Eval `M2b` (`tot`, rescue vs `M2a`) | `-0.0068` (`+0.1995`) | `+0.0108` (`+0.2152`, 8/8 spc) | `+0.0276` (`+0.2278`, 8/8 spc) |
| Pooled 8-Eval `M3` (`tot` / `cnt` / `spc`) | `+0.0416` / `+0.0350` / `+0.0066` | `+0.0450` / `+0.0330` / `+0.0120` | `+0.0503` / `+0.0421` / `+0.0083` (7/8 pos + 1 tie) |
| Pooled 8-Eval `M5_StrictAIC` (uniform AIC gate; LV$\to$`M3`) | unreported | unreported | `+0.0516` / `+0.0432` / `+0.0084` |
| Pooled 8-Eval `M5_Fused_Hybrid` (LV phys RS + AIC GY/BSZ) | `+0.0526` | `+0.0575` / `+0.0432` / `+0.0143` | `+0.0630` / `+0.0532` / `+0.0099` (7/8 pos + 1 tie) |

---

## Original Review Items (`pc-intake:revision-1`) Recap

- **Request 1 (Training-Only Grids & Cell-Size Stability):** Eliminated all test-period geometry leakage across Systems 1–5 (training-only centers & grids, exact pre-specified regional box for BSZ), diagnosed v1's grid-coupled $0.55\,\Delta x$ floor failure, adopted grid-independent physical $h=d_0$ with exact Gamma-`erf` cell integration, and proved cell-size stability via 100% uncached refits across `12x12..36x36` (Long Valley) and `0.6x/1.0x/1.5x` (all 8 evaluations).
- **Request 2 (Theorem 2.2 & Theorem 3):** Corrected Theorem 2.2's fixed-lag Kalman–Bucy smoothing branch ($\tau_{\mathrm{lag}} < -\Delta$, verified to $4.33\times 10^{-6}$ against Toeplitz Schur complements) and restricted Theorem 3's anisotropy KL penalty strictly to a single isotropic Gaussian while proving exact representation by isotropic Gaussian mixtures ($K=64$: $\mathrm{KL} = 7.43\times 10^{-10}$).
- **Request 3 (Stdout Consistency):** Reconciled Long Valley GNSS latency non-monotonicity (`0–30 d` fixed-par and `0–90 d` per-lag refit, with zero `yg[0]` leak and `0 d` marked non-causal) and exact `M2a` count-vs-space loss taxonomy (`8/8` `spc < 0`: `4/8` pure spatial dilution, `4/8` combined count & spatial loss).
