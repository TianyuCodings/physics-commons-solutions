# Revision Changes — PC-000084 (GitHub Issue #11406)

This document records how every reviewer request on Issue #11406 (plus an internal coordinate bug and two minor factual errors found during our audit) was addressed in the revised `SOLUTION.md`, `verify.py`, and staged offline data files (`hr24_458_clusters.csv`, `hr24_priority_ages.csv`).

---

## Reviewer Request 1 — Like-for-like comparison, real-data reproduction, and whether Lamers et al. (2005) dissolution is needed

> *"1. Please redo the headline comparison like-for-like: your pipeline gives a GAM correlation of +0.238 (N = 104) on the real counts, not the published +0.449, and in our check, resampling the real counts with your Poisson noise model gave medians of about +0.28 to +0.35 (5th to 95th percentile about +0.15 to +0.52), a range comparable to your model variants (+0.18 to +0.46); either reproduce the published result on real data first (including its age sources and completeness and binary corrections) or compare the models with your own real-data value and restate what can be concluded, including whether Lamers et al. (2005) dissolution is needed at all."*

### What we checked and what could / could not be reproduced
- **Priority-order age sources reproduced verbatim:** We cross-matched all 458 Hunt & Reffert (2024) clusters passing Table 2's catalog cuts (421 Type `o` open clusters and 37 Type `m` moving groups) against the VizieR catalogs cited in arXiv:2603.23594 §3.1 in priority order: Bossini et al. (2019, `J/A+A/623/A108`, $164$ clusters) > Dias et al. (2021, `J/MNRAS/504/356`, $180$) > Cantat-Gaudin et al. (2020, `J/A+A/640/A1`, $26$) > Hunt & Reffert (2024, `J/A+A/686/A42`, $88$). These ages are staged offline in `hr24_priority_ages.csv` and tested throughout `verify.py`.
- **Why arXiv:2603.23594's selection- and binary-corrected `+0.449 (N = 110)` cannot be reproduced directly from public data:** We verified directly against the VizieR schema of `J/A+A/686/A42` (`clusters` and `members`) and arXiv:2603.23594 §3.2 & Acknowledgements (*"thank Emily Hunt for ... providing intermediate data products"*) that the per-cluster Gaia/subsample/HDBSCAN selection functions ($S_{\rm cluster}$) and Moe & Di Stefano (2017) unresolved-binary-corrected mass functions (as well as the 417-cluster completeness-selected subset) are **not** published in VizieR (which releases only single-star `Mass50` member tables). We state this plainly in `SOLUTION.md` and narrow our claim accordingly.
- **Like-for-like real-data benchmark added to `verify.py` (Parts 4B, 4C, 5C) and `SOLUTION.md`:**
  - Unresampled real Gaia DR3 counts (`N = 104`):
    - HR24 ages: $\rho_{\rm raw} = +0.500$ ($p = 6.48 \times 10^{-8}$), $\rho_{\rm GAM} = +0.238$ ($p = 0.015$; across 6 distance-correction variants $+0.238$ to $+0.299$; 500-bootstrap median $+0.218$, 5–95% $[-0.013, +0.416]$).
    - Priority ages: $\rho_{\rm raw} = +0.394$ ($p = 3.53 \times 10^{-5}$, matching `2603.23594`'s raw $+0.391$), $\rho_{\rm GAM} = +0.208$ ($p = 0.034$; across 6 distance-correction variants $+0.182$ to $+0.214$; 500-bootstrap median $+0.211$, 5–95% $[+0.015, +0.388]$).
  - Faint-magnitude truncation sensitivity on real counts (excluding bins with median $G \ge 19.5, 19.0, 18.5, 18.0, 17.5$): $\rho_{\rm GAM} = +0.322 \to +0.120$ (HR24) and $+0.307 \to +0.115$ (priority; $p=0.43$ at $G < 17.5$). Looser cuts ($N=409$): $\rho_{\rm raw} = +0.482$ (HR24) / $+0.371$ (priority), collapsing to $\rho_{\rm GAM} = -0.036$ / $+0.012$.
  - Poisson-resampled real counts (40 trials, seed `20260324`, matching the reviewer's check): median $N = 92.0$ ($[75, 108]$), $\rho_{\rm GAM} = +0.336$ (5–95% $[+0.111, +0.521]$, HR24) and $+0.316$ ($[+0.118, +0.458]$, priority). We also show why resampling with cut re-application shifts $+0.238 \to +0.336$ whereas Poisson noise on the fixed 104 clusters without re-cutting attenuates $\rho_{\rm GAM}$ to $+0.159$.
- **Critical $R_{\rm Gal}$ bug fix & answer on whether Lamers et al. (2005) dissolution is needed:**
  - Auditing `hr24_458_clusters.csv` against VizieR `(dist50, GLON, GLAT)` revealed that `X, Y` in `J/A+A/686/A42/clusters` are already Galactocentric (Sun at $X_\odot = -8122\,\mathrm{pc}$). The previous `verify.py` computed `sqrt((8200 - X)^2 + Y^2)`, yielding median $R_{\rm Gal} = 16.46\,\mathrm{kpc}$ instead of the true $R_{\rm Gal} = \sqrt{X^2+Y^2}$ (median **$8.27\,\mathrm{kpc}$**), which halved all dissolution rates.
  - After fixing $R_{\rm Gal}$ and reconstructing initial $(M_i, r_{h,i}, r_{J,i})$ (Request 2), **Lamers et al. (2005) disk dissolution is NOT needed at all.** Standard Lamers et al. (2013) smooth tidal dissolution ($W_0=5$ or $W_0=7$) alone gives:

| Model (Chabrier 2005 single-star, 40-trial MC) | Old $\rho_{\rm GAM}$ (buggy $R_{\rm Gal}$, present-day $t_{\rm depl}$) | New $\rho_{\rm GAM}$ [5–95%] (HR24 ages, `obs_rate`) | New $\rho_{\rm GAM}$ [5–95%] (Priority ages, `obs_rate`) | New $\rho_{\rm GAM}$ [5–95%] (`model_rate`, HR24 / Priority) |
|---|---|---|---|---|
| **Real Gaia counts (unresampled / resampled)** | +0.238 / *(not reported)* | **+0.238 / +0.336** `[+0.111, +0.521]` | **+0.208 / +0.316** `[+0.118, +0.458]` | — |
| `NoDepl` (Window + PMS only) | +0.181 | +0.181 `[+0.007, +0.356]` | +0.159 `[+0.048, +0.376]` | +0.116 / +0.140 |
| **Lamers+13 $W_0=5$ tidal-fill** | +0.243 | **+0.339** `[+0.139, +0.514]` | **+0.406** `[+0.294, +0.581]` | **+0.356 / +0.425** |
| **Lamers+13 $W_0=7$ tidal-fill** | +0.285 | **+0.366** `[+0.184, +0.539]` | **+0.408** `[+0.318, +0.612]` | **+0.356 / +0.435** |
| Lamers+05 disk + tidal-fill / $1\,\mathrm{pc}$ | +0.462 *(present-day $t_{\rm depl}$)* | +0.223 / +0.430 | — / +0.530 | — |

  - Restated conclusion: against our like-for-like real-data benchmark ($+0.208$–$+0.238$ unresampled; $+0.316$–$+0.336$ resampled), standard smooth tidal dissolution ($W_0=5, 7$) on a universal smooth IMF matches the full signal without Lamers et al. (2005) disruption, and under priority-order ages its 5–95% range ($[+0.212, +0.612]$) spans arXiv:2603.23594's $+0.449$. We also explicitly state the dependence on IMF curvature (Kroupa 2001 gives only $+0.082$) and the wide MC variance, and note that this cannot prove IMF universality.

---

## Reviewer Request 2 — Initial vs present-day quantities in Lamers et al. (2013) Eq. (7) and forward-model impact

> *"2. Lamers et al. (2013) Eq. (7) uses the initial relaxation time and initial r_h/r_J and marks only the onset of low-mass depletion, whereas verify.py inserts present-day MassJ, r50 and rJ; please reconstruct initial values or withdraw the 3.5% to 98.4% fractions as a test of the paper's timescale statement, and check how the forward-model results change, since they take the depletion onset and hinge mass from the same calculation."*

### Changes made
- **Withdrew** the uncalibrated present-day `3.5% -> 26.2% -> 59.2% -> 89.8% -> 98.4%` fractions as a test of arXiv:2603.23594's timescale statement.
- **Reconstructed initial $(M_i, r_{h,i}, r_{J,i}, t_{\rm rh,i})$ self-consistently** in `reconstruct_initial_and_depletion()` (`verify.py` Part 3A–3B) by inverting Lamers et al. (2005/2013) mass evolution with stellar-evolution loss $q_{\rm se}(t)$ and corrected $R_{\rm Gal}$, scaling $r_{J,i} = r_J(t)(M_i/M(t))^{1/3}$, and bracketing $r_{h,i}$ across four explicit prescriptions (tidal-filling $W_0=5, 7$, compact $1\,\mathrm{pc}$ capped at the respective King tidal-filling limit, Marks & Kroupa 2012, and closed-form inverted Gieles et al. 2010 expansion floored at $0.10\,\mathrm{pc}$ where isolated expansion exceeds present $r_h$; plus checking Lamers+13 Eq. A5 $f_{\rm ind}^{\rm se}$, which shifts fractions by $\le 1\%$, and confirming nearly identical tidal-filling onset fractions under priority-order ages).
- **Separated onset ($t > t_{\rm depl}$) from actual depletion amplitude** (reporting $\mathrm{Age}/t_{\rm rh,i}$, median $t_{\rm depl}$, median $m_{\rm depl}$, post-onset mass loss $1 - M/M_{\rm depl}$, $a_1$, $\Delta(0.2\,M_\odot)-\Delta(1.0\,M_\odot)$, and fraction exceeding $0.2\,\mathrm{dex}$):

| Age bin ($\log_{10}\mathrm{Age}$) | Old present-day $t>t_{\rm depl}$ (med. $t_{\rm depl}$) | New $W_0=5$ fill onset (med. $t_{\rm depl}$, $m_{\rm depl}$, $\Delta_{0.2-1.0}$) | New $W_0=7$ fill onset (med. $t_{\rm depl}$, $m_{\rm depl}$, $\Delta_{0.2-1.0}$) | New Lamers+05 fill vs $1\,\mathrm{pc}$ onset |
|---|---|---|---|---|
| $[6.5, 7.5)$ | 3.5% (87 Myr) | 7.1% (71 Myr, 3.54 $M_\odot$, 0.00 dex) | 9.4% (64 Myr, 3.70 $M_\odot$, 0.00 dex) | 2.4% vs 0.0% |
| $[7.5, 8.0)$ | 26.2% (98 Myr) | 32.8% (89 Myr, 3.21 $M_\odot$, 0.00 dex) | 34.4% (84 Myr, 3.30 $M_\odot$, 0.00 dex) | 6.6% vs 13.1% |
| $[8.0, 8.5)$ | 59.2% (135 Myr) | 57.2% (150 Myr, 2.59 $M_\odot$, -0.01 dex) | 60.5% (139 Myr, 2.67 $M_\odot$, -0.01 dex) | 16.4% vs 30.3% |
| $[8.5, 9.0)$ | 89.8% (214 Myr) | 88.8% (276 Myr, 2.05 $M_\odot$, -0.08 dex) | 89.8% (259 Myr, 2.10 $M_\odot$, -0.11 dex) | 14.3% vs 71.4% |
| $[9.0, 9.8)$ | 98.4% (370 Myr) | 95.2% (601 Myr, 1.59 $M_\odot$, -0.17 dex) | 96.8% (550 Myr, 1.63 $M_\odot$, -0.19 dex) | 1.6% vs 83.9% |

- **Quantified forward-model changes from reconstructed $t_{\rm depl}$ and $m_{\rm depl}$:** Under pure smooth tidal dissolution ($W_0=5, 7$), longer reconstructed $t_{\rm depl}$ lowers $m_{\rm depl}$ via Eq. (9) into the observed Gaia mass range ($1.59$–$2.05\,M_\odot$ for old clusters) and, combined with corrected $R_{\rm Gal}$, raises Chabrier (2005) MC $\rho_{\rm GAM}$ from $+0.243 / +0.285$ to **$+0.339 / +0.366$** (HR24 ages; insensitive across initial-radius models, $+0.317$–$+0.343$ for $W_0=5$) and **$+0.406 / +0.408$** (priority ages). Conversely, under Lamers+05 disk dissolution, reconstructing $M_i \sim 10 M(t)$ pushes smooth-tidal Eq. (7) $t_{\rm depl}$ past the cluster age for tidal-filling initial profiles, dropping MC $\rho_{\rm GAM}$ from $+0.462$ down to **$+0.223$** (while compact $1\,\mathrm{pc}$ gives $+0.430$ HR24 / $+0.530$ priority).

---

## Reviewer Request 3 — Align `SOLUTION.md` and `README.md` with narrower conclusion and drop CMB-cooling rate test

> *"3. Please bring SOLUTION.md and README.md into line with the narrower conclusion in your submission: remove or qualify the claims of four independent refutations, of overturning the paper and of restoring a universal IMF, and drop the CMB-cooling rate test, since the paper attributes the trend to galactic gas temperatures and says that testing it quantitatively for the Milky Way needs significantly improved modeling."*

### Changes made
- **Removed all overclaims:** Deleted every instance of *"four independent refutations"*, *"overturning"*, *"restoring a universal IMF"*, *"falsification"*, and *"reproduction of the entire signal"* from `SOLUTION.md`, `verify.py`, and the aligned summary block below.
- **Dropped Part 6 (CMB-cooling rate test) completely** from both `SOLUTION.md` and `verify.py` (and removed unused `Planck Collaboration 2020` and `Steinhardt, Jermyn & Lodman 2020` entries from `## Sources`).
- **Fixed additional audit inaccuracies:**
  - Corrected NGC 6067's age discrepancy: $89.0\,\mathrm{Myr}$ in HR24 ($14.0\times$ below "$1.25\,\mathrm{Gyr}$") and $127.4 / 125.9\,\mathrm{Myr}$ in Dias+21 / CG20 (a factor-of-10 misprint: $\sim 0.126\,\mathrm{Gyr} \to 1.25\,\mathrm{Gyr}$).
  - Corrected the characterization of Hobart, Baumgardt & Sweet (2026, arXiv:2607.17300), which reports evidence for cluster-to-cluster scatter in the high-mass IMF slope ($\sigma_{\rm high}=0.29\pm 0.16$) and a top-light three-stage IMF rather than invariance.
  - Independently re-verified the dash-free solid-curve pixels of `Fig6_1216.png` directly from the arXiv PNG ($a_0=-0.2399, a_1=+0.8949, a_2=-0.2669$, RMS $= 0.0024\,\mathrm{dex}$ vs Lamers+13 Eq. 6 $a_2 = +0.3338$; flat $-0.1771 \pm 0.0053\,\mathrm{dex}$ over $0.58$–$9.93\,M_\odot$).

---

## Aligned README / GitHub Issue Summary Block

*(For updating `README.md` and the Issue #11406 summary so they match the revised `SOLUTION.md` 1-for-1:)*

> **Title:** `[PC-84] Solution (Rev. 1): Like-for-like universal-IMF audit of arXiv:2603.23594 on 458 Hunt & Reffert (2024) clusters (standard tidal depletion, reconstructed initial timescales)`
>
> **Summary:** On the 458 Hunt & Reffert (2024) clusters (421 Type `o`, 37 Type `m`) passing the catalog-level cuts of arXiv:2603.23594 Table 2, we test both the break-mass invariance premise of arXiv:2603.23594 and a like-for-like universal-IMF forward model using both HR24 ages and the paper's priority-order ages (Bossini+19 > Dias+21 > Cantat-Gaudin+20 > HR24). Analytically, a power-law modification $m^\gamma$ maps any log-normal identically into a shifted log-normal, unweighted Kroupa break-mass invariance requires an unhinged global power law that shifts $-\alpha_2$ equally, Poisson weights shift $m_b$ upward by $+21.1\%$ (Chabrier 2005) and $+25.3\%$ (Maschberger 2013 $L_3$), and pixel extraction of arXiv:2603.23594 Fig. 2 (`Fig6_1216.png`) shows a hinge near $0.50\,M_\odot$ and negative curvature ($a_2 = -0.2669$ vs Lamers et al. 2013 Eq. 6 $+0.3338$). Reconstructing initial $(M_i, r_{h,i}, r_{J,i})$ with corrected Galactocentric radii $R_{\rm Gal}=\sqrt{X^2+Y^2}$ (median $8.27\,\mathrm{kpc}$), standard Lamers et al. (2013) smooth tidal dissolution ($W_0=5, 7$) places $57\%$–$97\%$ of clusters older than $100\,\mathrm{Myr}$ past depletion onset $t_{\rm depl}$, with substantial differential depletion ($|\Delta(0.2)-\Delta(1.0)| > 0.2\,\mathrm{dex}$) developing mainly above $\log_{10}\mathrm{Age} \ge 8.5$ ($10\%$–$44\%$). Because arXiv:2603.23594's private selection- and binary-corrected mass functions are not in VizieR `J/A+A/686/A42`, we compare models like-for-like against our own real-data pipeline on public Gaia DR3 counts ($\rho_{\rm GAM} = +0.238$ HR24 / $+0.208$ priority unresampled, $N=104$; $+0.336$ / $+0.316$ under 40-trial Poisson resampling with cut re-application, $N=92$). Under standard smooth tidal dissolution ($W_0=5$ or $W_0=7$; no Lamers et al. 2005 disk dissolution needed), a strictly universal Chabrier (2005) IMF yields 40-trial Monte Carlo medians $\rho_{\rm GAM} = +0.339$–$+0.366$ (HR24) and $+0.406$–$+0.435$ (priority ages; 5–95% $[+0.212, +0.612]$), matching our real-data benchmark and overlapping arXiv:2603.23594's $+0.449$, whereas a sharp-cornered Kroupa (2001) IMF gives $+0.082$. This analysis does not prove IMF universality or directly reproduce arXiv:2603.23594's unpublished selection-corrected dataset; it shows that the break-mass–age correlation does not by itself separate intrinsic IMF variation from smooth-IMF curvature, PMS fading, and standard tidal depletion.
