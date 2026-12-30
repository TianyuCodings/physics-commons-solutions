# PC-839: Formation channels and early survival of old globular clusters

> **Full revised write-up:** [`submission/SOLUTION.md`](./submission/SOLUTION.md)
> **Revision notes & issue updates:** [`submission/CHANGES.md`](./submission/CHANGES.md)
> **Standalone verification:** `python3 -W error submission/verify.py` (Python 3 stdlib, `numpy`, `scipy`; no network; reads bundled tables in `submission/data/`)

---

## Revised Overview

This submission establishes a unified, reproducible four-channel birth-to-surviving budget for old Milky Way (MW) globular clusters (GCs) by cross-matching the 167-cluster Baumgardt & Vasiliev *Gaia* DR3 catalog ($M_{\rm now} = 3.777 \times 10^7\,M_\odot$, secular orbit-reconstructed $M_{\rm ini} = 2.010 \times 10^8\,M_\odot$) against Harris (2010), all four 2022–2026 chemo-dynamical origin catalogs (Massari 2025 + Massari et al. 2026 CARMA, Callingham et al. 2022, Chen & Gnedin 2024, Belokurov & Kravtsov 2024), Pfeffer et al. (2021) nuclear star cluster (NSC) classifications, Milone et al. (2017) *HST* UV Legacy multiple-population fractions ($N=54$ valid $f_{\rm 2P}$; $N=44$ Type I), all 168 MOCCA models and 42 surviving total-mass endpoints of Della Croce et al. (2026, `arXiv:2607.00206`), and the EDGE cosmological zoom-in catalog of Taylor et al. (2025, `arXiv:2509.09582`).

### Key Findings (Summary; full derivations in [`submission/SOLUTION.md`](./submission/SOLUTION.md))

1. **Four-channel Milky Way budget, Kraken-driven catalog reconciliation, and the In-Situ Birth-Mass Invariant:**
   - Surviving MW in-situ fractions span $35.2\%\text{--}63.6\%$ by number and $32.7\%\text{--}56.4\%$ by surviving mass across all four catalogs, yet **in-situ regular cluster formation dominates secularly reconstructed initial mass ($57.8\%\text{--}77.4\%$; $57.0\%$ with full metallicity-dependent BH heating via Gieles & Gnedin 2023 Eqs. 4/21 and Rostami-Shirazi et al. 2025 Eq. 1) and pre-shock birth mass ($70.4\%\text{--}84.2\%$ above $10^4\,M_\odot$ for the *JWST* ICMF $\beta = -1.89$, Claeyssens et al. 2026)** in every catalog.
   - Exact cluster-by-cluster confusion matrices show that the $28.4\,\mathrm{pp}$ surviving-number gap between Callingham et al. (2022, $56/159 = 35.2\%$) and Belokurov & Kravtsov (2024, $105/165 = 63.6\%$) is driven overwhelmingly by **Callingham's low-energy Kraken group**, not CARMA Low-energy-Kraken-Heracles (LKH): on the 157 common clusters, **43** regular clusters flip from accreted (Callingham) to in-situ (BK24) with $0$ reversals—comprising **35/43 ($81.4\%$)** in Callingham's Kraken group, **7/43 ($16.3\%$)** in `GEn`, and **1/43 ($2.3\%$)** in `Ungr` (`Pal 1`)—plus 6 BK24-only inner clusters absent from Callingham (2022). Only **6/43 ($14.0\%$)** flips belong to CARMA26 LKH (5 of the 12 CARMA26 LKH clusters were already `Bulge` in Callingham 2022 and 1, `NGC 5286`, is accreted in both). Removing all 12 CARMA26 LKH clusters shifts the full-catalog shares only from $35.2\%$ and $63.6\%$ to **$34.7\%$ and $61.4\%$** (gap $28.4 \to 26.7\,\mathrm{pp}$), whereas removing all 36 Callingham Kraken clusters collapses the gap to **$8.7\,\mathrm{pp}$** ($45.5\%$ vs $54.3\%$, and from $27.4\,\mathrm{pp}$ to $6.6\,\mathrm{pp}$ on the 157 common clusters).

   | Formation Channel (Massari 2025 + CARMA 2026 fiducial; 4-catalog bracket) | Surviving $N\%$ | Surviving $M_{\rm now}\%$ | Surviving $M_{\rm now}\%$ ($M \ge 10^6\,M_\odot$) | Secular $M_{\rm ini}\%$ | Pre-shock Birth $M_{\rm birth}\%$ ($>10^4\,M_\odot$, $\beta=-1.89$) |
   |---|---:|---:|---:|---:|---:|
   | **(i) In-situ regular GCs** | $44.0\%$ ($35.2\text{--}63.6\%$) | $41.1\%$ ($32.7\text{--}56.4\%$) | $46.5\%$ | $61.3\%$ ($57.8\text{--}77.4\%$) | $70.9\%$ ($70.4\text{--}84.2\%$) |
   | **(ii) Accreted-dwarf regular GCs** | $53.5\%$ ($33.9\text{--}62.3\%$) | $41.9\%$ ($26.4\text{--}50.2\%$) | $0.0\%$ | $31.9\%$ ($16.0\text{--}35.4\%$) | $28.4\%$ ($15.1\text{--}28.9\%$) |
   | **(iii) Stripped NSCs (3 firm [+1 poss.])** | $1.9\%$ [$2.5\%$] ($1.8\text{--}2.7\%$) | $16.7\%$ [$17.1\%$] ($16.7\text{--}17.7\%$) | $53.5\%$ | $6.6\%$ [$6.8\%$] ($6.4\text{--}6.9\%$) | $0.71\%$ ($0.65\text{--}0.74\%$) |
   | **(iv) DM-halo GCDs / mini-halos** | $0\%$ classical | $<0.6\%$ | $0.0\%$ | $<0.2\%$ | $<0.1\%$ |

2. **Mass-regime segregation and cosmological stripped-NSC scaling:**
   - Stripped NSCs account for $0\%$ of MW GCs below $10^5\,M_\odot$, $18.2\%$ ($18.6\%$ with NGC 6934) by mass above $10^5\,M_\odot$, and **$53.5\%$ by mass (2/6 by number: $\omega$ Cen, M54) above $10^6\,M_\odot$**, where **0/6 ($0.0\%$)** are regular accreted dwarf GCs.
   - Across host halos $M_{\rm vir} = 10^{11.5}\text{--}10^{15}\,M_\odot$ (Pfeffer et al. 2014 + universal $M_{\rm GC,tot}/M_{\rm vir} = 2.9 \times 10^{-5}$ + Jordán et al. 2007 evolved Schechter GCMF), stripped NSCs stay $0.68\%\text{--}0.80\%$ of total GC numbers and $3.2\%\text{--}7.3\%$ of GC-regime mass ($10^5\text{--}10^7\,M_\odot$), while supplying $5.4\%\text{--}24.4\%$ above $10^6\,M_\odot$, $11.1\%\text{--}72.3\%$ above $2 \times 10^6\,M_\odot$, and $43.2\%\text{--}99.8\%$ above $5 \times 10^6\,M_\odot$.

3. **Calibrated 6-parameter empirical MOCCA fit, corrected channel-scaling radii, total-mass hexagon audit, and late-time secular $f_{\rm 2P}$ test:**
   - Combining fixed published King ($W_0=5$) structure ($r_{h,1}/r_h = 1.3722$ for $q \le 0.10$) and Gieles & Gnedin (2023) Eqs. (4)/(6)/(21) mean-envelope tidal impulse ($I_{\rm tid} = 5.536\,\mathrm{Gyr}$, $M_{0,\rm min} = 7.78 \times 10^5\,M_\odot$ MP BH-retained vs $1.50 \times 10^5\,M_\odot$ MR/BH-weak) with a **calibrated 6-parameter empirical piecewise classification fit**—two hand-set mass floors ($M_{\rm wh} = 5.0 \times 10^5\,M_\odot$, $M_{\rm mp} = 1.0 \times 10^6\,M_\odot$) and four distinct mode-specific fitted Roche-filling thresholds (`fbON`: $R_{\rm wh}^{\rm ON} = 0.110$, $R_{\rm mp}^{\rm ON} = 0.050$; `fbOFF`: $R_{\rm wh}^{\rm OFF} = 0.175$, $R_{\rm mp}^{\rm OFF} = 0.080$)—matches **166 / 168 ($98.8\%$)** of Della Croce et al. (2026)'s MOCCA outcomes in-sample (`83/84` each). Swapping `(R_wh, R_mp)` between `fbON` and `fbOFF` drops accuracy to **`75/84` ($89.3\%$) and `77/84` ($91.7\%$)** (best pooled mode-independent pair: `160/168 = 95.2%`).
   - Extrapolating consistently with $R_{\rm wh}^{\rm ON} = 0.110$ (discrete `fbON` SP grid bracket $[0.0812, 0.1353]$; `fbOFF` $R_{\rm wh}^{\rm OFF} = 0.175$) and $R_{\rm mp}^{\rm ON} = 0.050$ across MW channel tidal tracks at $M_0 = 1.17 \times 10^6\,M_\odot$ gives SP maximum radii of **$3.16\,\mathrm{pc}$** (in-situ scaled $A=1.83\times 10^5, R_G=2.0\,\mathrm{kpc}$), **$3.70\,\mathrm{pc}$** (in-situ fixed $A=10^5$), **$3.42\,\mathrm{pc}$** (LKH $R_G=1.43\,\mathrm{kpc}$), **$4.07\,\mathrm{pc}$** (GSE fiducial $R_G=6.0\,\mathrm{kpc}$, grid bracket $3.00\text{--}5.00\,\mathrm{pc}$), **$3.87\,\mathrm{pc}$** (GSE empirical $R_G=2.73\,\mathrm{kpc}$), and **$5.29\text{--}8.79\,\mathrm{pc}$** (outer dwarfs, $R_G=22.0\,\mathrm{kpc}$, where SP survival opens up without extreme $q \le 0.05$ cores).
   - **Total-mass audit of `2607.00206` Fig. 1 (consistent with Sec. 2):** Della Croce et al. (2026) publish final total masses only (no individual final $f_{\rm 2P}$ values) and report in Sec. 2 that early 1P loss yields 2P-to-1P ratios broadly consistent with Galactic GCs (citing Vesperini et al. 2021). Population-averaged mass loss is $6.78\times$ (`MP fbON`, $N=16$) and $6.84\times$ (`MP fbOFF`, $N=22$) vs $2.26\times$ and $2.64\times$ for SP. By the pigeonhole principle, $\ge 6$ `fbON` MP survivors from $M_0 = 1.17 \times 10^6\,M_\odot$ end at $M_{\rm final} \le 0.892 \times 10^5\,M_\odot$ ($M_{\rm final}/M_{\rm 2P,SE} \le 0.55$, down to $0.30$), proving $\ge 45\%\text{--}70\%$ of post-SE 2P mass also escaped; total mass loss therefore cannot constrain $f_{\rm 2P,final}$ and introduces no contradiction with Milone et al. (2017), while still informing host-galaxy stellar-mass budgets (CARMA GSE and Fornax).
   - **Late-time secular $f_{\rm 2P}$ audit (Milone et al. 2017, $N=44$ Type I):** The slope-ratio test yields $b_2/b_1 = 0.583$ ($95\%$ bootstrap CI $[0.280, 0.881] < 1$, $p = 0.00319$), and central escape velocity $\log v_{\rm esc}$ alone attains $R^2 = 0.566$ ($\rho = +0.797, p = 1.0 \times 10^{-10}$, quantifying Baumgardt & Hilker 2018) while absorbing all late-time secular tidal tracers ($p = 0.59\text{--}0.78$). Per Vesperini et al. (2021, Sec. 3.1 & Fig. 5), late-time Phase-2 secular relaxation is decoupled from early Phase-1 1P loss, so this result constrains late-time secular stripping only and does not contradict `2607.00206`.

4. **Empirical ceiling on EDGE/LYRA dark-matter-halo GCDs:**
   - All 6 EDGE GCDs in Taylor et al. (2025) occupy $M_\star \in [1.58\times 10^3, 3.02\times 10^4]\,M_\odot$ and $[\mathrm{Fe/H}] \in [-3.4, -2.8]$. In the MW catalog ($N=150$ with Harris $[\mathrm{Fe/H}]$), **0/150** lie below $[\mathrm{Fe/H}] = -2.40$ and all 21 GCs below $2 \times 10^4\,M_\odot$ total only $0.594\%$ of MW GC mass, confining DM-halo GCDs to $<0.6\%$ of classical MW GC mass ($0\%$ above $5 \times 10^4\,M_\odot$) and the ultra-faint halo frontier.

---

## Reproduce

```bash
python3 -W error submission/verify.py
```

Runs offline in `< 2 s` (`1.71–1.79 s`) using only Python 3 standard library, `numpy`, and `scipy` with zero network calls and bundled published data in `submission/data/` (`mw_gc_master.csv`, `della_croce_2026_grid.csv`, `della_croce_2026_final_hexagons.csv`, `edge_2025_gcds.csv`).

## Repository Layout

- `README.md` — this revised overview and pointer to `submission/SOLUTION.md`
- `submission/SOLUTION.md` — complete revised write-up (7 required sections, full derivations, tables, and 24 verified sources)
- `submission/verify.py` — standalone offline verification script reproducing every number, table, statistical test, ODE integration, and bound
- `submission/data/` — 4 bundled CSV tables loaded relative to `verify.py`
- `submission/CHANGES.md` — itemized responses to Round-1 and Round-2 reviews plus ready-to-apply GitHub issue replacement blocks
