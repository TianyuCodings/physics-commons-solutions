# Changes Made in Response to Reviewers' Requests on Issue #15157 (PC-008056)

This document summarizes every change made in the revised `SOLUTION.md` and `verify.py` to address all three reviewer requests on [Issue #15157](https://github.com/OpenRSI-Foundation/physics-commons/issues/15157).

---

## Request 1: Replace the 12-object Fig. 4 interval distribution (`CHEN26_DT2_BINS`) with the DESI intervals of all 30 objects in the `12/30` denominator (or present conditional numbers with a sensitivity range)

### What was done
- **Direct public DESI DR1 cross-match of the `12/30` denominator:** We downloaded the Chen et al. (2026) Zenodo supplementary archive (`10.5281/zenodo.21827419`, all 45 individual multi-epoch plots: `12_RCLAGNs/` + `33_CLAGNs/`) and parsed all 51 confirmed CL-AGNs from Dong et al. (2025, `arXiv:2408.07335` Table 3), then cross-matched all 40 newly reported Chen+26 CL-AGNs and all 51 Dong+25 CL-AGNs against public DESI DR1 catalogs (`desi_dr1.agngal` — the AGN/Galaxy VAC cited in Chen+26 §2.1 — verified identically in `desi_dr1.zpix`, `desi_dr1.ztile`, and SPARCL `DESI-DR1`, plus `DESI-EDR`, using Chen+26's `<2"` and $|\Delta z|<0.002$ criteria).
- **27 of 30 object-level individual intervals recovered:**
  - All **12** confirmed RCL-AGNs match DESI DR1 (`<0.2"`), with DESI `mean_mjd` matching Chen+26's Zenodo MJDs to the integer day and reproducing Fig. 4's `[2, 1, 1, 2, 1, 4, 1]` counts identically ($\bar{\Delta t}_{2,\rm rev} = 3.816\,\mathrm{yr}$).
  - **15** non-repeating DESI DR1 matches with ${\rm MJD}_{\rm DESI} > {\rm MJD}_{\rm LAMOST}$ are recovered directly: **4** from Chen+26's 40 newly reported Zenodo CL-AGNs (`J112250`, `J132935`, `J141041`, `J152104`) and **11** from Dong+25's 51 CL-AGNs (after excluding 3 matches with ${\rm MJD}_{\rm DESI} < {\rm MJD}_{\rm LAMOST}$ and the single `main/backup` stellar-backup target `J135255.68+252859.6`, reproducing Chen+26's published 16-object Dong+25 DESI count; excluding Dong+25's already-published RCL-AGN `J132421.98+280238.3` instead also gives 16 and is evaluated explicitly). These 15 non-repeating objects have a **shorter mean interval $\bar{\Delta t}_{2,\rm non} = 3.170\,\mathrm{yr}$** than the 12 repeating objects ($3.816\,\mathrm{yr}$), directly confirming interval-length selection bias in Fig. 4.
  - **3** non-repeating objects in Chen+26's reported 14-object new-CL-AGN match count have no match in public DESI DR1/EDR (`agngal`, `zpix`, `ztile`, SPARCL) at the 40 Zenodo coordinates within `<2"`, $|\Delta z|<0.002$ (e.g., due to non-primary/per-tile exposures, `zwarn`/catalog differences, or internal/post-DR1 DESI reductions). Because those 3 intervals cannot be obtained from public catalogs, we present our `12/30` results explicitly as **conditional** on their assumed interval $\Delta t_{2,\rm miss}$, with a full sensitivity sweep over $\Delta t_{2,\rm miss} \in [0.5, 6.0]\,\mathrm{yr}$ (fiducial $\Delta t_{2,\rm miss} = 3.17\,\mathrm{yr}$ = mean of the 15 recovered non-repeating intervals) alongside zero-imputation public-DESI-DR1 subsets (`12/27`, `12/28`, `12/31`, `5/16`, `12/24` turn-off only) and an outlier check excluding the 35-day event `J132242.48-022521.9` (`11/29`).
- **Upgraded likelihood:** Replaced the 12-bin histogram moment solver (`CHEN26_DT2_BINS`) in `verify.py` with the per-object Bernoulli maximum-likelihood estimator over all individual intervals $\Delta t_{2,i}$ (with moment-matching cross-check).

### Old vs. New Numbers (M2 Fiducial, $\pi_0 \to 0$, $\beta_{\rm DESI} = 1.0$)
| Quantity | Previous (12-object Fig. 4 bins) | Revised (27 DESI DR1 + 3 @ $3.17\,\mathrm{yr}$ fiducial) | Sensitivity Range ($\Delta t_{2,\rm miss}\in[0.5,6.0]\,\mathrm{yr}$ & public DESI subsets) |
|---|---:|---:|---:|
| Mean $\bar{\Delta t}_2$ (yr) | `3.75` (12 rev only) | **`3.43`** (rev `3.82`, non `3.17`) | `3.11–3.71` |
| $\Gamma$ ($\mathrm{yr}^{-1}$, 68% CI) | `0.148 [+0.055/-0.040]` | **`0.156 [+0.050/-0.042]`** (95% `[0.083, 0.264]`) | `0.140–0.190` (`0.119` Dong+25 `5/16` alone; `0.142` ex-`J132242`) |
| $\tau_{\rm off} = \Gamma^{-1}$ (yr) | `6.74 [+2.55/-1.81]` | **`6.43 [+2.31/-1.58]`** (95% `[3.78, 12.10]`) | `5.25–7.16` |
| $C_{\rm rt}(9.79, 12.00, 17.45\,\mathrm{yr})$ | `1.90, 2.14, 2.80` | **`1.95, 2.21, 2.91`** | `1.84–2.21`, `2.06–2.54`, `2.67–3.45` |
| Zeltyn+24 $R_{\rm off}(10^{44.5})$ ($\%/\mathrm{yr}$) | `0.441 [+0.054/-0.048]` ($\gamma=-0.702$) | **`0.452 [+0.055/-0.049]`** ($\gamma=-0.704$, dev `6.46/7`, $p=0.487$) | scales monotonically with $\Gamma$ |
| Amrutha+24 Sy1 $\mathcal{R}_{\rm off}$ ($\%/\mathrm{yr}$) | `1.534` (`R_bidir = 2.751`) | **`1.593`** (`R_bidir = 2.861`) | `1.464–1.889` |
| Temple+23 BASS $\mathcal{R}_{\rm off}$ ($\%/\mathrm{yr}$) | `0.505` (`R_bidir = 0.975`) | **`0.518`** (`R_bidir = 1.002`) | `0.403–0.605` ($f_{\rm obsc}\in[0.55,0.70]$) |
| Shen (2021) $\mathcal{R}_{\rm off}$ / $t_{\rm on}$ | `0.0685%/yr` / `1460 yr` | **`0.0701%/yr`** / **`1426 yr`** | `1280–1501 yr` |
| 226x spread decomposition | `2.79x * 13.3x * 6.1x` | **`2.71x * 13.4x * 6.2x`** | — |

---

## Request 2: Withdraw the 95% bound on $f(\tau > 4\,\mathrm{yr})$ or label it as a parametric extrapolation, and drop the `3.78`-vs-`4` agreement

### What was done
- **Withdrew the model-independent claim on $f(\tau > 4\,\mathrm{yr}) < 26\%\text{--}45\%$:**
  - Showed analytically and verified numerically in `verify.py` (`Check [8a]`, max diff $< 10^{-12}$) that for any mixture $(1-f_{\rm slow})p_{\rm fast} + f_{\rm slow}p_{\rm slow}$ with $\mathrm{supp}(p_{\rm slow}) > T_{\rm eff} \approx 4.03\,\mathrm{yr}$, the truncated duration shape likelihood is strictly invariant to $f_{\rm slow}$.
  - Computed the true **distribution-free (nonparametric) 95% upper limits** from the binomial count $k_{\rm ov} = 4/52$ alone (`Check [8b]`): **$f(\tau > T_{\rm eff}) < 75.6\%$** (one-sided 95% Clopper–Pearson; $<70.3\%$ Jeffreys) at $\delta_{\rm plat} = 150\,\mathrm{d}$ ($T_{\rm eff} = 4.03\,\mathrm{yr}$), rising to **$< 79.8\%$** at $\delta_{\rm plat} = 0$ ($T_{\rm eff} = 4.86\,\mathrm{yr}$), and **$< 66.9\%$** if $p_{\rm fast}$ is fixed to the Horvitz–Thompson-reweighted empirical visibility ($\bar{w}_{\rm HT} = 0.610$) of the 5 confirmed transitions (for $k_{\rm ov} = 5/52$: $<64.7\%$ CP, $<52.0\%$ HT; propagating binomial uncertainty in $\eta_{\rm phot} = 22/25$ gives joint profile-likelihood UL $<72.4\%$ one-sided / $<77.8\%$ two-sided 95%, $<78.6\%$ CP at $\eta_{\rm phot}=1.0$, and $<69.6\%\text{--}79.7\%$ CP over $f_{\rm ov}\in[0.12, 0.18]$). Explicitly stated that ZTF DR23 cannot nonparametrically exclude a substantial ($\gtrsim 50\%$) ultra-slow subpopulation.
  - Explicitly labeled the unimodal single-family values (`<39.3%–48.3%` at $k_{\rm ov}=4$, `<27.1%–38.9%` at $k_{\rm ov}=5$, computed on a grid-converged $[40, 10{,}000]\,\mathrm{d}$ median range with asserted upper-edge mass $<10^{-3}$; relaxing to `<55.7%` for Log-Normal with wide $\sigma\le 3.5$ on $[40, 50{,}000]\,\mathrm{d}$) as **parametric extrapolations** beyond the $\sim 4\,\mathrm{yr}$ window, and added window-only conditional fits (`k_ov = None`: converged conditional median `434–454 d` inside $\tau \le 4\,\mathrm{yr}$, with unconditional tail explicitly noted as prior-ceiling-sensitive) alongside joint fits (`370–434 d`) so the roles of the 5 durations vs. $k_{\rm ov}$ are separated cleanly.
- **Completely dropped the circular `3.78`-vs-`4` agreement claim:** Removed all occurrences in `SOLUTION.md` and removed the `expected_ov_events` computation and assertion from `verify.py`.
- **Decoupled Verrico+26's ZTF Sy1 rate from the parametric duration model:** In `Check [9]`, replaced the parametric `eta * w_vis_mid = 0.88 * 0.55 = 0.484` efficiency with the direct empirical ZTF recovery efficiency $\hat{\eta}_{\rm ZTF} = (4/52)/0.15 = 0.513$, updating Verrico+26 Sy1 turn-off $\mathcal{R}_{\rm off}$ from `0.478%/yr` (`<1.43%/yr` UL) to **`0.458%/yr`** (`<1.37%/yr` strict zero-FP 95% UL).

---

## Request 3: Remove the $6.8\text{--}11.2\sigma$ rejection of symmetric switching (Result 1), or redo it with survey completeness as a free or measured factor

### What was done
- **Removed the invalid $6.8\text{--}11.2\sigma$ falsification claim** everywhere in `SOLUTION.md` (title, Result 1, Claim, Derivation, Verification, Comparison) and removed the uncalibrated `m1_tests` ($\eta_1 = 1$) likelihood-ratio loop and `assert zsig > 6.5` from `verify.py`.
- **Replaced with an explicit completeness-parameterized profile-likelihood analysis (`Check [4]` in `verify.py`):**
  - Verified mathematically and numerically that with first-epoch detection completeness $\eta_1 \in (0, 1]$ free, two-epoch + three-epoch counts give $2\Delta\ln L = 0$ identically and therefore **cannot** reject homogeneous symmetric switching ($\lambda_{\rm off} = \lambda_{\rm on}$, $\pi_0 = 0.5$) without an independent lower bound on $\eta_1$.
  - Computed global log-$\Gamma$ profile-likelihood **95% (conservative two-sided Wilks $2\Delta\ln L = 3.841$) and $3\sigma$ ($9.0$) upper limits on $\eta_1$** required for homogeneous symmetric switching to remain consistent with the DESI DR1 three-epoch reversion data (evaluated across both `12/30` and conservative `11/29` ex-`J132242`, and $\beta_{\rm DESI} \in [1.0, 2.0]$):
    - Chen+26 (`43/19704`): $\eta_1 < 0.58\%\text{--}0.79\%$ (95% CL)
    - Guo+25 (`278/44728`): $\eta_1 < 1.39\%\text{--}2.32\%$ (95% CL; `<1.66%–3.29%` at $3\sigma$)
    - Zeltyn+24 $z\le 0.5$ (`29/1225`): $\eta_1 < 6.64\%\text{--}7.97\%$ (95% CL)
    - Amrutha+24 Sy1 (`24/251`, direct WiFeS spectroscopic re-observation of 251 BEL AGNs): $\eta_1 < 27.2\%\text{--}28.4\%$ (95% CL; $<32.2\%\text{--}36.3\%$ at $3\sigma$)
    - Runco+16 Sy1 (`3/102`, via Ricci+23/Amrutha+24/Wang+24, direct spectroscopic re-observation of 102 Sy1s): $\eta_1 < 14.9\%\text{--}23.4\%$ (95% CL)
    - Verrico+26 ZTF Sy1 turn-off (`2/260`): $\eta_{1,\rm ZTF} < 4.71\%\text{--}8.34\%$ (95% CL under the conservative two-epoch formula [tighter still, $<2.5\%\text{--}7.2\%$, for continuous monitoring $1-e^{-(\Gamma/2)T}$]; `<5.93%–10.73%` for `3/260` total), compared with the empirical recovery $\hat{\eta}_{\rm ZTF} = (4/52)/0.15 = 51.3\%$ (one-sided 95% Clopper–Pearson LB $\ge 17.8\%$, two-sided 95% $\ge 14.2\%$, noting the rapid-oscillation `pwlf` caveat at $\Gamma \gtrsim 1\,\mathrm{yr}^{-1}$).
  - Noted the completeness-independent stationary population constraint ($\pi_0 = 50\%$ unobscured "true Type 2" fraction required by homogeneous symmetric switching vs. much lower local unobscured Type 2 fractions) and clarified Theorem 1's completeness and baseline-correlation extensions ($\bar{\mathcal{R}}_{\rm off}/\hat{\mathcal{R}}_{\rm naive}^{\rm obs} \ge (\sup_\theta\eta_1)^{-1} g_\alpha(P_{\rm rev}^{\rm obs})$ for arbitrary state-dependent $\eta_1(\theta), \eta_2(\theta)$).

---

## Additional Cleanups
- Removed 4 sources from `## Sources` (`Hon+22`, `Green+22`, `Guo+24`, `López-Navas+23`) that were not directly opened during this revision, added the directly inspected Chen+26 Zenodo archive (`10.5281/zenodo.21827419`) and public DESI DR1 catalogs (`desi_dr1.agngal`, `desi_dr1.zpix`, `desi_dr1.ztile`, SPARCL), corrected Amrutha's author initials (`Amrutha, B. M.` $\to$ `Amrutha, N.`, verified against `2410.22671/main.tex`), completed Duffy+25's ApJ volume/article citation (`ApJ 989, 102`, DOI `10.3847/1538-4357/adeb73`), and fixed section/table pointers in `verify.py` (`Wang+24` Sec 5.2.4 & Tables 1, 6; `Amrutha+24` Sec 5.2 & Tables 1, 3).
- Corrected Chen+25 (`arXiv:2511.15359`) turn-off rest-frame baseline from `2.79 yr` to the exact Fig. 10 right-panel green dashed mean **`2.50 yr`** (`2.498 yr`, updating Chen+25 M2 turn-off rates from `0.0100%/0.0239%` to `0.0109%/0.0261%/yr` and residual UV factor from `4.0x/1.7x` to `3.6x/1.5x`; overall Panel 1 mean `2.712 yr` used in the `226x` spread decomposition was already exact), updated Duffy+25 J1011 dwell to published Sec. 4.2 text (`10.6 yr` obs $\to$ `8.51 yr` rest), aligned the incidence compilation count (`11` distinct incidence surveys / `14` table entries + `3` monitoring studies) and `SOLUTION.md` moderate-$z$ / open-part / rounding values (`[0.13, 0.46]%`, `0.042%–9.6%`, `Guo+25` `R_bidir = 0.261`, `C_rt(8.0 yr) = 1.66–1.95`) with `verify.py` stdout.
- Updated `## Comparison with known results` item 3 to reference Issue `#15157` accurately instead of claiming zero prior submissions.
- Harmonized `Temple+23` `dir_factor = 0.5173` self-consistently with $\pi_0 = \mathcal{R}_{\rm off}/\Gamma$ so Table and sensitivity outputs agree identically (`0.518%/yr`, `1.002%/yr`).
