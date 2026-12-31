# Summary of Changes for PC-004032 (Issue #11764 — Revision Round 2)

This revision directly addresses the Round-2 review request on issue `#11764` (`<!-- pc-intake:revision-2 -->`) across `SOLUTION.md`, `verify.py`, and `data/interacting_sesne_census.csv`, while preserving all Round-1 revisions (matched-$\beta$ unified population table, conditional Wave Pincer parameter-box framing, and `PTF11qcj -> H-free_WR` reclassification).

---

## Verbatim Round-2 Reviewer Request

> 1. Please revise the H-rich versus He-rich comparison (Result §3 and Derivation §3): group membership in interacting_sesne_census.csv follows how each object was found (H-rich entries are interaction that emerged later, He-rich entries mostly early-interacting Ibn or ultra-stripped events; median t_on_d 100 d versus 2 d, median R_in 1.7e16 versus 4e14 cm), and some wind speeds are assumed rather than measured (for example 100 km/s for SN 2019yvr), so the t_lb, v_w and f_late p-values do not by themselves show a physical separation by layer composition. Either drop that inference and present the numbers as a description of a selection-biased literature sample, or repeat the tests on a sample selected the same way for both compositions, using measured speeds.

---

## Summary of Scientific & Data Revisions

### 1. Dropped Inference & Reframing of Result §3, Derivation §3, Which Open Part, Verification, and Comparison
- **Explicitly dropped** the causal/physical inference that the raw 28-event census $p$-values for $t_{\rm lb}$, $v_w$, and $f_{\rm late}$ demonstrate a physical separation by CSM layer composition (removing all "503x / 10x / 25x layer-removal dichotomy" language from `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison with known results`).
- **Transparently presented BOTH:**
  1. The full 28-event compilation explicitly labeled as a **selection-biased literature sample**, quantifying the severe discovery-channel confounding (`H-rich` median `t_on = 100.0 d`, `R_in = 1.70e+16 cm` vs `He-rich` median `t_on = 2.0 d` [MWU $p=6.25\times 10^{-4}$], `R_in = 4.05e+14 cm` [$p=1.56\times 10^{-3}$]; 28-event Spearman $\rho(t_{\rm on}, t_{\rm lb}) = 0.941$, $p=8.97\times 10^{-14}$, and $\rho(R_{\rm in}, t_{\rm lb}) = 0.926$, $p=1.80\times 10^{-12}$); and
  2. **Measured-speed-only** and **matched-onset** subsample tests showing why current literature data cannot establish a selection-free composition separation (Table 3B in `SOLUTION.md`, reproduced by `verify.py`).

### 2. Primary + Companion Spectroscopic Provenance Audit of All 28 Events (`data/interacting_sesne_census.csv`)
We downloaded and audited all primary arXiv LaTeX sources for all 28 objects plus 13 companion optical spectroscopy papers (`1511.01907`, `astro-ph/0510362`, `astro-ph/0612711`, `0801.2277`, `1608.01998`, `1912.07878`, `2203.15194`, `2101.03206`, `2401.15052`, `2111.12435`, `2111.12110`, `2401.15148`, `2405.04583`; pruning 6 uncited entries to leave `63` strictly cited and verified arXiv papers in `## Sources`) and added six provenance metadata columns to `data/interacting_sesne_census.csv`: `selection_channel`, `onset_regime`, `v_w_status`, `v_w_measured_kms`, `v_w_prev_kms`, and `v_w_provenance`.

- **Provenance breakdown (`28` objects):**
  - **Directly measured spectroscopic CSM velocities (`17/28`, `61%`):** `3/9` H-rich (`SN 2017ens` `55`, `SN 2017dio` `500`, `SN 2018ijp` `70 km/s`), `8/12` He-rich (`SN 2006jc`, `SN 2023fyq`, `iPTF14gqr`, `SN 2019dge`, `LSQ13ddu`, `SN 2019uo`, `SN 2019wep`, `SN 2023xgo`), `6/6` C/O-rich (`SN 2019jc`, `SN 2019hgp`, `SN 2021csp`, `SN 2022xxf`, `SN 2010mb`, `iPTF16eh`), `0/1` H-free WR. (Only `9/28` have strict unshocked P-Cygni absorption or light-echo kinematics: `1/9` H-rich, `4/12` He-rich [or `5/12` with Foley+07's `-1000 km/s` bluer He I P-Cygni for `SN 2006jc`], `4/6` C/O-rich.)
  - **Assumed / unresolved upper-limit / model-only (`11/28`, `39%`; was `13/28` before companion-paper recovery):** `6/9` H-rich (all `6/6` late/mid-onset H-rich events: `SN 2014C` `<100 km/s` unresolved [O III] $\lambda 4363$ UL, `SN 2001em` `30–50 km/s` swept-up wind model, `SN 2004dk` explicitly unmeasured unshocked wind / `400 km/s` shocked FWHM, `SN 2004C` radio-only assumed, `SN 2019yvr` explicitly assumed `100 km/s`, `SN 2019oys` unresolved at `7 Å` / assumed `100 km/s`), `4/12` He-rich (`SN 2021efd`, `iPTF15ul`, `SN 2019deh`, `SN 2021jpk`), `1/1` H-free WR (`PTF11qcj`).
- **Five primary-source velocity & mass/rate corrections applied in `data/interacting_sesne_census.csv` (`v_w_prev_kms` preserved):**
  1. `SN 2004C` (H-rich): `100 -> 1000 km/s` (`Mdot 2.5e-4 -> 2.5e-3 Msun/yr`, `assumed`) and `M_csm 0.015 -> 0.021 Msun` (`0.01–0.04 Msun`) — restoring DeMarchi+22's (`2203.07388`) verbatim adopted WR wind speed and shell mass (`\shellsize = 0.021 Msun`).
  2. `SN 2021efd` (He-rich, sole late-onset `75 d` entry): `1000 -> 100 km/s` (`Mdot 0.05 -> 0.0075 Msun/yr`, `assumed`) — restoring Pyykkinen+25's (`2512.11447`) actual fiducial wind speed (yielding `t_lb = 63.38 yr`, inside the late H-rich range).
  3. `SN 2019uo` (He-rich): `1000 -> 650 km/s` (`measured_Pcyg`) — recovering Gangopadhyay+20's (`1912.07878`) direct He I P-Cygni measurement.
  4. `SN 2019wep` (He-rich): `1000 -> 510 km/s` (`measured_Pcyg`) — recovering Gangopadhyay+22's (`2203.15194`) direct He I P-Cygni measurement (`510 ± 20 km/s`).
  5. `SN 2019dge` (He-rich): `500 -> 552 km/s` (`measured_FWHM`) and `Mdot 0.01 -> 1.1e-4 Msun/yr` — refining to Yao+20 Table 2's (`2005.12922`) `+0.4 d` He II $\lambda 4686$ FWHM (`552 ± 36 km/s`) and verbatim outer-wind lower limit (`Mdot >= 1.1e-4 Msun/yr`, still giving `eta = 116 > 10`).

### 3. Old vs New Numbers (Section 3) and Additional Independent Referee Corrections (Sections 1, 4, 5)

| Quantity / Test | Round 1 (Unflagged Biased Sample) | Round 2 + Independent Audit (Source-Audited & Provenance-Stratified) |
|---|---|---|
| **Full biased sample H(`9`) vs He(`12`) MWU** | $t_{\rm lb}\,1.91\times 10^{-4}$, $v_w\,2.33\times 10^{-4}$, $f_{\rm late}\,0.0360$ (claimed as physical dichotomy) | $t_{\rm lb}\,4.35\times 10^{-4}$, $v_w\,2.99\times 10^{-3}$, $M_{\rm CSM}\,0.594$, $f_{\rm late}\,0.0360$ (**explicitly flagged as selection-biased**, confounded by $t_{\rm on}\,p=6.25\times 10^{-4}$, $R_{\rm in}\,p=1.56\times 10^{-3}$) |
| **H-rich (`N=9`) medians [IQR]** | $t_{\rm lb}=95.59\,[44.54,287.82]\,\mathrm{yr}$, $v_w=100\,[70,100]\,\mathrm{km\,s^{-1}}$ | $t_{\rm lb}=95.59\,[34.57,287.82]\,\mathrm{yr}$, $v_w=100\,[70,400]\,\mathrm{km\,s^{-1}}$ (`SN 2004C` restored to `1000 km/s`, `0.021 Msun`) |
| **He-rich (`N=12`) medians [IQR]** | $t_{\rm lb}=0.19\,[0.05,0.81]\,\mathrm{yr}$, $v_w=1000\,[1000,1550]\,\mathrm{km\,s^{-1}}$ | $t_{\rm lb}=0.19\,[0.08,0.81]\,\mathrm{yr}$, $v_w=1000\,[542,1550]\,\mathrm{km\,s^{-1}}$ (`SN 2021efd` `t_lb=63.38 yr`) |
| **Measured-only MWU H(`3`) vs He(`8`)** | Not reported | **$f_{\rm late}\,p=0.376$** (`1.91%` vs `8.75%`), $M_{\rm CSM}\,p=0.921$, $v_w\,p=0.0242$, $t_{\rm lb}\,p=0.0121$, **residual $t_{\rm on}\,p=0.0482$** (`18.0` vs `2.0 d`) |
| **Orig.-cited measured-only H(`3`) vs He(`6`)** | Not reported | **$v_w\,p=0.0695$**, **$f_{\rm late}\,p=0.714$**, $M_{\rm CSM}\,p=0.548$, $t_{\rm on}\,p=0.088$, $t_{\rm lb}\,p=0.0238$ |
| **Late onset ($t_{\rm on}\ge 40\,\mathrm{d}$)** | Not reported | `H=6` vs `He=1` (`SN 2021efd`, `t_lb=63.38 yr`); **measured-speed `0` vs `0` (untestable)** |
| **Onset overlap ($10\text{--}35\,\mathrm{d}$, meas)** | Not reported | `H=3` vs `He=2` (`t_on p=0.800`, `R_in p=0.400`): **$v_w\,p=0.200$, $t_{\rm lb}\,p=0.200$, $M_{\rm CSM}\,p=0.200$, $f_{\rm late}\,p=0.400$** (underpowered) |
| **Strict P-Cygni / echo only** | Not reported | `H=1` (`SN 2017ens`) vs `He=4` (`CO=4`) (**untestable H vs He**) |
| **Per-event wave exclusions (selection-robust)** | `28/28` NL, `24/28` Lin (`4` allowed), `16/28` Pincer-NL | **`28/28` NL (`27/28` across full `[v_w_lo, v_w_hi]`)**, **`23/28` Lin (`5` allowed; `SN 2019wep` joins after `1000 -> 510 km/s`)**, **`16/28` velocity-free Pincer-NL (`9/9` H-rich)** |
| **Per-event steady-wind & H-budget checks** | `28/28` ($\eta>1$), `25/28` ($\eta>10$), `7/9` H-rich `<3%` | **`28/28` ($\eta>1$ at audited $v_w$; `26/28` across `[v_w_lo, v_w_hi]` at fixed $\dot{M}/v_w$), `25/28` ($\eta>10$), `7/9` H-rich `<3%` (med `0.57%`)** |

- **Additional verbatim primary-source & math corrections from independent referee audit:**
  - Corrected Fremling+26 (`2603.29043`) section numbering from `Sec. VI.1` to `Sect. 6.1` (`aastex62` Arabic numbering) and updated its 91-SESN subtype counts in `data/obs_volumetric_rates.csv` verbatim to `30 IIb, 27 Ib, 27 Ic, 7 Ic-BL` (`34` Ic+Ic-BL total, matching `2603.29043` L319 & `sourcestable.tex`), updating the Type Ic+Ic-BL 95% CSM ceilings to **`0/34` WISE (`8.2%`)** and **`2/34` secure UV (`16.9%`; `SN 2019tqb` and `SN 2020oi`; `1/34` = `12.9%` excl. host-contaminated M100 `SN 2020oi`)** — overall H-free CSM ceiling `5.1–16.9%`.
  - Corrected the H4b Type Ic channel decomposition in `SOLUTION.md` §5 and verified it in `verify.py`: `14.6%` WR (`6.6%` of H-free SESNe), `19.4%` (`17.0–27.9%` across IMF/period variants) Case BC/BB (`8.7%`), and `66.0%` (`29.7%`) non-WR/non-BC He-retaining progenitors, explicitly split into `41.4%` (`18.6%`) intermediate-mass desert ($M_{\rm He,i}\ge 4.0\,M_\odot$) + `24.6%` (`11.0%`) low-mass non-Case-BC/BB ($M_{\rm He,i}<4.0\,M_\odot$).
  - Removed 6 uncited entries from `## Sources` (`63` strictly cited/verified sources with 1-to-1 hygiene), removed stray `Wu & Fuller 2022a` suffix, and fixed `README.md` local reproduction path (`verify.py` / `data/`).

### 4. Verification
- Updated `verify.py` Parts `[3]`, `[4]`, and `[5]` to reproduce and assert every provenance count, confounding Spearman correlation, measured-speed-only test, matched-onset test, velocity-free Pincer count, all-$v$ wave and wind exclusion counts, verbatim Fremling+26 `0/34` WISE / `2/34` UV ceilings, and H4b 4-way channel decomposition offline from `/tmp` (`cd /tmp && env -i PATH="$PATH" python3 -W error /workspace/submission/PC-004032/verify.py`, exit code `0`, zero warnings, `~2.5 s`).

---

## Stale Text Detected in Live GitHub Issue `#11764` Body & `PC-004032/README.md` (Ready-to-Paste Replacements)

Inspecting `https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11764` AND `https://raw.githubusercontent.com/TianyuCodings/physics-commons-solutions/main/PC-004032/README.md` revealed that both still carry **stale pre-Round-1 or now-withdrawn text** (and mid-sentence truncations):
1. **Issue Title:** Still reads `[PC-4032] Solution: Causality-energetics bound excludes wave-driven ejection for 100% of Fremling+26 SESNe with massive stripped progenitors` (omits the assumed-parameter-box conditionality).
   - *Suggested updated title:* `[PC-4032] Solution: Conditional causality-energetics wave bound, SN 2019yvr thin-shell resolution, 28-event CSM provenance audit, and matched-beta Type Ic population inversion`
2. **`### Which open part does this address?`:** Still carries truncated pre-Round-1 text (`28 spectroscopically typed interacting SESNe (H-rich vs He-rich vs C/O-rich)` cut mid-sentence at `isolating stochastic hidden He (or`).
3. **`### Earlier submissions this builds on`:** Still carries truncated pre-Round-1 text claiming `10 H-rich, 12 He-rich, 6 C/O-rich`, `400x lookback-time, 10x velocity, and 25x layer-removal dichotomy (f_late,H=0.57% vs f_late,He=14.07%, MWU p=0.0192)`, and `establishing 98.5-100% exclusion of wave-driven ejection across the entire survey window`.
4. **`### Result`:** Truncated mid-sentence after item 1 and needs Round-2 Result §3.
5. **`### Sources used`:** Still says `All 55 primary sources` and omits `arXiv:1802.09683` plus the 13 newly audited companion spectroscopic papers (`63` strictly cited sources after removing 6 uncited entries).
6. **Stale `PC-004032/README.md` on GitHub:** Still contains the v0 pre-Round-1 text (unconditional wave exclusion, old mixed-$\beta$ table, old `PTF11qcj = H-rich`, and withdrawn H-vs-He dichotomy). A cleanly synchronized replacement is provided in `submission/PC-004032/README.md`.

### Ready-to-Paste Replacement Blocks for Issue `#11764`

#### Replacement for `### Which open part does this address?` (`1,476` chars < 1,500)
```markdown
This work advances three components of PC-4032 left open in the 2019–2026 literature (`1908.02476`, `2607.05500`, `2508.21042`, `2603.29043`) and earlier submission `#10400`:

1. **Late detached CSM timing and mechanism bounds (`2603.29043` Sect. 6.1, `2607.05500`):** We derive a velocity-free causality–energetics exclusion against direct O/Ne-burning wave ejection conditional on published wave ceilings and the Fremling+26 parameter box, resolve SN 2019yvr's $996\times$ deceleration–mass tension via thin-shell ODE integration, and audit wind-speed provenance (`17/28` measured, `11/28` unmeasured), selection confounding, and velocity-free per-event constraints across 28 interacting SESNe.
2. **Full-mass ($8.8\text{--}120\,M_\odot$), multi-$Z$ ($0.001\text{--}0.028$) H/He stripping (`2508.21042`):** Beyond `#10400`'s solar-$Z$ $12.3\text{--}14.1\,M_\odot$ Case BC window, we quantify the two feedbacks ($\gamma=0.683$, `71.6%` CO-core retreat) sustaining the intermediate-mass He-stripping desert.
3. **Matched-$\beta$ joint Type Ic/Ib population inversion:** Across $\beta\in[0,1.5]$ and Arnett $L_{\rm peak}^{3/2}$, H1–H4a are jointly rejected while H4b's viability depends explicitly on $\beta$.

Remaining open: (i) separating non-wave eruptive channels for Fremling+26 shells; (ii) testing H-vs-He CSM differences on an unbiased sample with measured unshocked speeds; (iii) breaking H4b's degeneracy between hidden He and early $Z$-independent binary stripping.
```

#### Replacement for `### Earlier submissions this builds on` (`2,481` chars < 2,500)
```markdown
Earlier issues: #10400.

### Earlier Submission `#10400` and Upheld Challenge `#8038`
- **Challenge `#8038`:** We incorporate verbatim both corrections to Fremling+26 (`2603.29043`): HST phases span `270–1845 d` (median `952 d`), and `~6 yr` (`4–18 yr`) is ejection duration $\Delta t_{\rm eject}$, distinct from lookback time $t_{\rm lb}=R_{\rm CSM}/v_w$.
- **Submission `#10400`:** Refit Fremling+26's 91 SESNe ($M_{\rm shell}=0.193\,M_\odot$), summed solar-$Z$ Case BC mass loss ($12.3\text{--}14.1\,M_\odot$), and audited 7 interacting SNe.
- **Strictly new here:** (1) We use `0.193 Msun` solely as a benchmark alongside `0.013 Msun` in our conditional Wave Pincer bound over the Fremling+26 box. (2) We audit 28 interacting SESNe (`9` H-rich, `12` He-rich, `6` C/O-rich, `1` H-free WR [`PTF11qcj`]), separating discovery-channel bias (`t_on` `100.0` vs `2.0 d`) and unmeasured speeds (`11/28`) from selection-robust per-event exclusions (`28/28` NL wave, `27/28` all-$v$, `16/28` velocity-free Pincer-NL, `28/28` $\eta>1$ [`26/28` all-$v$]) and H-rich budgets (`7/9 < 3%`), and resolve SN 2019yvr's $996\times$ mass tension (`2607.05500`). (3) We extend `#10400` to $8.8\text{--}120\,M_\odot$, $Z=0.001\text{--}0.028$ across 6 grids and 121 SNe, quantifying the two desert feedbacks ($\gamma=0.683$, `71.6%` CO-core retreat) and the matched-$\beta$ joint inversion.

### Published Literature
- **Fremling+26 (`2603.29043` Sect. 6.1)** disfavor steady binary RLOF ($10^3\text{--}10^4\,\mathrm{yr}\gg\Delta t_{\rm eject}$) and point to eruptive mass loss; our conditional Pincer bound excludes *direct* O/Ne wave ejection across `100.0%` of the assumed box for $\ge 14\,M_\odot$ and `54.8–100.0%` (pincer) / `98.5%` (causality) for $11\,M_\odot$ NL models (while remaining open for $11\,M_\odot$ linear $10^{48}\,\mathrm{erg}$ or slower shocks), narrowing the eruptive channel.
- **Baer-Way+26 (`2607.05500`)** noted a $\sim 2.2\,M_\odot$ bulk-deceleration vs radio CSM discrepancy for SN 2019yvr; our outer-ejecta thin-shell ODE sweeps only `0.08–0.22%` of $M_{\rm ej}$ against $2.13\times 10^{-3}\,M_\odot$ of CSM, reconciling both.
- **Souropanis+25 (`2508.21042`)** and **Dessart+20 (`2008.07601`)** fail to populate desert-mass low-$Z$ Type Ic SNe via winds alone; our matched-$\beta$ inversion rejects H1–H4a across all $\beta\in[0,1.5]$ and isolates H4b at $\beta\approx 0.5\text{--}1.0$ / Arnett $L_{\rm peak}^{3/2}$ (with tension on combined Arnett Ic at $\beta=1.5$).
```

*(For `### Result` and `### Sources used`, copy directly from `submission/PC-004032/SOLUTION.md` `## Result` and `## Sources`, which now contain the updated Round-2 Result §3 and all 63 verified arXiv sources.)*
