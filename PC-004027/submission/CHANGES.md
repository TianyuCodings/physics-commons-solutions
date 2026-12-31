# Revision Summary for PC-004027 (Response to Reviewers on Issue `#11762`, Round 2)

This revision directly addresses the Round 2 review request on Physics Commons issue `#11762` (building on Round 1's resolution of Requests 1–3, plus an independent Round-3 referee audit) across [verify.py](./verify.py), [SOLUTION.md](./SOLUTION.md), and [README.md](./README.md). All revised numbers are reproduced offline with zero warnings via `cd /tmp && env -i PATH="$PATH" python3 -W error /workspace/submission/PC-004027/verify.py` (exit `0`, runtime `~2–2.5 min`).

---

## Verbatim Reviewer Request (Round 2, Comment 4)

> 1. Please remove, or justify and disclose, the `not ev["monotonic_ramp"]` exclusions in run_pillar_b of verify.py, and correct the M3 and M4a tallies and the ramp statements in the Result, SOLUTION.md §2.2 and the literature comparison. With only those conditions removed, SN 2021qqp and SN 2022mop match both M3 and M4a (30/40 and 29/40), so "M3 fails all 7 ramps" and "M4b uniquely covers all 7" do not follow.

---

## Summary of Changes Made

### 1. Code Changes in `verify.py` (`run_pillar_b`)
- **Removed EVERY `not ev["monotonic_ramp"]` exclusion** from `run_pillar_b`:
  - Removed `and (not ev["monotonic_ramp"])` from the 6-regime $\times$ 4-efficiency `WAVE_REGIMES` sensitivity matrix, `ok_w_r1`, `ok_w_r2a`, and `ok_m2`.
  - Removed `if not ev["monotonic_ramp"]:` from **M3** (Inoue & Maeda 2026 coupled shock ODEs) and **M4a** (Tsuna et al. 2024 coupled detached-CO ODEs).
  - Replaced `morph_ok = ev["monotonic_ramp"] or (ev["dur_d"] >= 90.0)` in **M4b** (Tsuna, Macleod & Villar 2026) with pure sustained duration `dur_ok = (ev["dur_d"] >= 90.0)` (all 7 ramps satisfy $\mathrm{dur} \ge 120\,\mathrm{d} \ge 90\,\mathrm{d}$), so **zero** feasibility checks across M1–M4b depend on the `monotonic_ramp` flag.
- **Added apples-to-apples light-curve morphology diagnostics (`rf_1m`, `rf_1090`, `t_pk_d`, `t_pk_rel_d`) and M3 integration-horizon sensitivity check:**
  - Extended BOTH `run_inoue26_ode` and `run_tsuna24_ode` to return peak time $t_{\rm pk}$ (and $\Delta t_{\rm co} = t_{\rm pk} - t_{\rm co}$ for M4a) plus BOTH identical rise-to-peak fractions (`rf_1m` over the 1-mag-below-peak window and `rf_1090` over the $[t_{10}, t_{90}]$ cumulative-energy window), together with swept CSM mass `M_csm_swept` for M3.
  - Added a dedicated stdout block printing all 7 monotonic ramps (`SN 2011fh, 2023fyq, 2023zkd, 2023vbg, 2026gzf, 2021qqp, 2022mop`) with their pure 4D feasibility in M3 ($250\,\mathrm{d}$), M4a, and M4b, their apples-to-apples model light-curve `rf_1m` & `rf_1090`, an explicit `SN 2021qqp` sensitivity check using Hiramatsu+24's $r$-band peak/integral ($L=4.30\times 10^{41}\,\mathrm{erg\,s^{-1}}, E_{\rm rad}=8.0\times 10^{48}\,\mathrm{erg}$), and an explicit extended-horizon M3 check ($t_{\max} = 2000\,\mathrm{d}$).
  - Added automated assertions verifying the pure-physical counts (`R4 eps=1.0: 26/40`, `M3: 30/40`, `M4a: 29/40`, `NS-allowed: 16/40`, `BH-only: 13/40`, `M4b: 17/40`, `2/7` ramps matching M3 & M4a, `7/7` matching M4b, `5/7` uniquely covered by M4b, `SN 2021qqp` peak/integral invariance, and `34/40` at $t_{\max}=2000\,\mathrm{d}$).
  - Added `SN 2021qqp` and `SN 2011fh` to the Pillar B spotlight printout so all 7 monotonic ramps appear explicitly.
  - Upgraded Pillar C to resample directly from Pillar A's joint `H3` and `H2b` MCMC posterior arrays (preserving the $r=0.89$ cross-band correlation for the `[-14, -13]` NS band, tightening its 68% CI from `[0.36%, 1.41%]` to `[0.62%, 1.12%]`), replaced missing IAU placeholder `'-'` with `'ZTF19aauojlw'` in the S21 negative-flux mirror test, and renamed `R2a_exact` to `R2a_fig`.

### 2. Before vs After Tallies (Pure Physical 4D Criteria, Zero Ramp Exclusions)

| Pillar B Metric (`N = 40`) | Round 1 (With `not monotonic_ramp`) | Round 2 (Pure Physical, No Ramp Exclusions) | Delta & Events Added |
|---|---|---|---|
| **M3** Shock ODEs (fiducial $t_{\max}=250\,\mathrm{d}$) | `28/40` (`23/33` H-rich, `5/7` H-poor/tr) | **`30/40`** (**`25/33`** H-rich, `5/7` H-poor/tr) | `+2`: **`SN 2021qqp`** ($E_{\rm ej}\ge 1.16\times 10^{49}$), **`SN 2022mop`** ($E_{\rm ej}\ge 6.69\times 10^{47}$) |
| M3 ramps matched ($t_{\max}=250\,\mathrm{d}$) | `0/7` ("fails all 7") | **`2/7`** (`5/7` multi-year ramps $\ge 970\,\mathrm{d}$ fail) | `+2`: `SN 2021qqp`, `SN 2022mop` |
| M3 median trigger gap `E_ej / E_wave` (`R1` / `R2a`) | `17.3x` `[6.7, 30.6]` / `6.9x` `[2.7, 9.7]` | **`17.3x` `[6.7, 40.0]` / `6.9x` `[2.7, 15.1]`** | Medians unchanged; upper IQR quartiles widened |
| **M3 horizon check** ($t_{\max}=2000\,\mathrm{d}$, new) | *(not tested)* | **`34/40`** (`6/7` ramps; `SN 2026gzf` fails) | 4 multi-year ramps enter only at $m_{\rm ej}=2.0\text{–}5.0\,M_\odot$, $E_{\rm ej}=1.2\text{–}3.0\times 10^{49}$, `rise_frac=0.05–0.11` |
| **M4a** Detached CO Accretion (800 ODEs) | `27/40` (`15` NS-allowed, `12` BH-only) | **`29/40`** (**`16` NS-allowed, `13` BH-only**) | `+2`: `SN 2021qqp` (BH-only), `SN 2022mop` (NS-allowed) |
| M4a per-grid H-rich feasibility (`/33`) | `RSG+BH 22`, `RSG+NS 7`, `LBV+BH 13`, `LBV+NS 8` | **`RSG+BH 24`, `RSG+NS 8`, `LBV+BH 14`, `LBV+NS 9`** | `SN 2021qqp` (`RSG+BH`); `SN 2022mop` (all 4 H-rich grids) |
| M4a per-grid H-poor/tr feasibility (`/7`) | `5, 4, 4, 4` | `5, 4, 4, 4` (unchanged) | None |
| M4a ramps matched | `0/7` | **`2/7`** (`5/7` multi-year ramps fail $L\text{–}t_d$ ceiling) | `+2`: `SN 2021qqp`, `SN 2022mop` |
| **M4b** Unstable RLOF ($\mathrm{dur}\ge 90\,\mathrm{d}$) | `17/40` (`17` BH, `13` NS; claimed unique on `7/7` ramps) | **`17/40`** (`17` BH, `13` NS; covers `7/7` ramps, **uniquely `5/7` multi-year ramps**) | `SN 2021qqp` & `SN 2022mop` shared with M3 & M4a; 5 multi-year ramps (`SN 2011fh, 2023fyq, 2023zkd, 2023vbg, 2026gzf`) remain M4b-unique |
| **Wave heating `R4`** ($\epsilon_{\rm rad}=1.00$) | `25/40` | **`26/40`** (`R1`–`R3` and `R4 <= 0.50` unchanged) | `+1`: `SN 2022mop` ($E_{\rm rad}=8.5\times 10^{47} \le 1.5\times 10^{48}\,\mathrm{erg}$) |
| **M1 flash / M2 / Combined Binary / Unexplained** | `1/40` / `0/40` / `34/40` / `4` outliers | `1/40` / `0/40` / `34/40` / `4` outliers (unchanged) | None |

### 3. Explicitly Withdrawn Claims & Separate Physical Morphology Analysis
- **Withdrawn:** `"M3 fails all 7 monotonic ramps"` / `"failing all 7 monotonic multi-year ramps"`.
- **Withdrawn:** `"M4b uniquely covers all 7 monotonic ramps"` / `"uniquely accounting for all 7 multi-year ramps"`.
- **Withdrawn:** Previous `M3 = 28/40` (`23/33` H-rich), `M4a = 27/40` (`15` NS-allowed, `12` BH-only; `RSG+BH 22/33`, `RSG+NS 7/33`, `LBV+BH 13/33`, `LBV+NS 8/33`), and `R4 (eps=1.0) = 25/40` tallies produced with hidden `not ev["monotonic_ramp"]` exclusions.
- **Separated morphology physics in `SOLUTION.md` (`Result`, §2.2, and `Comparison with known results`):**
  - `SN 2021qqp` ($300\,\mathrm{d}$) and `SN 2022mop` ($120\,\mathrm{d}$) **do** satisfy M3's and M4a's 4D $(L, \mathrm{dur}, E_{\rm rad}, v_{\rm CSM})$ bounds (`M3: 30/40`, `M4a: 29/40`).
  - Evaluating light-curve shape on identical metrics: M3 single-shell shock models peak early ($t_{\rm pk}=14.8\text{–}19.7\,\mathrm{d}$) and are strongly decline-dominated ($\mathrm{rf}_{1\mathrm{m}}=0.13\text{–}0.28$, $\mathrm{rf}_{10\text{–}90}=0.02\text{–}0.04$), opposite to the observed months-long rises; massive-CSM M4a solutions ($3\text{–}5\,M_\odot$) exhibit diffusion-broadened rises ($\mathrm{rf}_{1\mathrm{m}}=0.60\text{–}0.62$, $\mathrm{rf}_{10\text{–}90}=0.65\text{–}0.69$), genuinely viable if core collapse occurs near peak; and M4b ($\dot{M}_*\propto (t_m-t)^{-\delta}$) naturally generates accelerating ramps and uniquely covers the 5 multi-year ramps ($\mathrm{dur}=970\text{–}4380\,\mathrm{d}$) among the 5 fiducial models.
  - Added primary-paper citation for `SN 2021qqp` (Hiramatsu et al. 2024, ApJ 964, 181, `arXiv:2305.11168`, who explicitly keep both eruptive mass loss and WR+CO merger viable) alongside Brennan et al. (2025, `arXiv:2503.08768`, `SN 2022mop`) and Tsuna et al. (2026, `arXiv:2607.20599`), and fixed primary-paper figure/section/author references (`Wu & Fuller 2021 Figs. 4, 6, 11`; `Wu & Fuller 2022 Fig. 6`; `Tsuna+24 Sec. 5.2`; `Zha, S., Lin, H., Chen, X., & Han, Z. 2026`; `de Wet+26` arXiv title `H-free CSM`; `SN 2019mge` reproducible `M_r=-17.42` and `5.20 sigma` 7-d `g`-band excess; CSV metadata for `SN 2022mop`, `SN 2025kzr`, `SN 2026gzf`).
  - Aligned `## Sources` titles with verbatim arXiv records (resolving the live-issue auto-check title mismatch on `arXiv:2411.07287` as well as `2401.02389`, `2504.15988`, `2603.03069`, `2508.10985`, `2606.18962`), and added explicit disclosures of Pillar B 4D matching tolerances/M4b thresholds and Pillar C BPS parameterizations.

---

## Live GitHub Issue `#11762` Sync Audit & Ready-to-Paste Replacement Blocks

Inspection of live issue `#11762` revealed four stale/truncated body sections that were not synced cleanly in Round 1 (and need updating for Round 2):
1. `### Which open part does this address?`: still holds pre-Round-1 text and is truncated mid-word (`"and lea"`).
2. `### Earlier submissions this builds on`: still holds pre-Round-1 text (including withdrawn non-nested `2*dLL=11.79`, `"Discovers"`, `"Reconciles"`, `25.8%`, `31.4%`) and is truncated mid-table (`"**800 Tsuna+24"`).
3. `### Result`: truncated mid-sentence in Pillar A (`"Ibn (N=12): <39.4% -> <49.4% at <= -14"`), omitting Pillar B/C and pre-Round-2 tallies.
4. `### Sources used`: carries the automatic arXiv-title correction note on `arXiv:2411.07287` (now fixed verbatim in `SOLUTION.md` `## Sources`).

### Drop-in replacement for `### Which open part does this address?` (1,384 chars, `< 1,500`)

```markdown
Problem `PC-004027` leaves three coupled questions open across the 2019–2026 literature (`1908.02323`, `2401.02389`, `2504.15988`, `2606.18962` / A&A `202661498`) and earlier submission `#10300`:
1. **Monitoring-corrected subtype occurrence fractions:** Prior work did not remove 7 Hiramatsu+26 non-IIn contaminants, quantify Strotjohann+21's $M_{\rm prec}\text{–}M_{\rm SN}$ correlation in a nested 3D Poisson model with Malmquist debiasing and extinction deconvolution, model right-censored IIn durations, or audit raw Bruch+23 Type II flags against vetted limits.
2. **Mechanism discrimination beyond box cuts:** Submission `#10300` used rectangular boxes (`33/33` binary passes) without solving coupled accretion (`M4a`) or shock (`M3`) ODEs, separating 4D energetic/timescale feasibility from light-curve morphology, or testing de Wet+26's SN 2025kzr wave claim against Leung+21 H-poor caps/outliers.
3. **Channel-resolved volumetric BPS closure:** Submission `#10300` compared un-debiased IIn rates against total MS+CO binaries without separating BH vs NS ceilings or Ibn channels.

Remaining open: difference-image vetting of `SN 2019ewb`/`SN 2019mge`; closing the nearby $11.1\%$ vs $23.2\text{–}24.8\%$ point-estimate gap; the $10^{48}\text{–}10^{50}\,\mathrm{erg}$ non-wave eruption trigger; and 4 short low-velocity H-rich outliers (`SN 2019cmy, 2020dcs, 2020dfh, 2020iq`).
```

### Drop-in replacement for `### Earlier submissions this builds on` (concise, `< 2,500` chars)

```markdown
Earlier issues: #10300.

| Axis | Earlier Submission `#10300` | This Revision (`verify.py`) | Key Advance & Caveats |
|---|---|---|---|
| **Sample Purity & Type II Vetting** | $N=132$ IIn, $10$ IIb, $33$ flash II; Type II ULs assumed $k=0$ | **$N=125$ IIn, $11$ IIb, $32$ flash II**; uniform `get_y_vetted` reporting inclusive (`<11.8%`/`<23.2%`) and vetted (`<4.2%`/`<12.0%`, $\tau_V=0$) Type II ULs + `19sae`/`20cxu` disclosure | Removes 7 non-IIn contaminants (Hiramatsu+26) & reclassifies `SN 2018gjx` (Ho+23); audits all non-T4 $5\sigma$ flags. |
| **SN IIn Bivariate Rate & Duration** | $M_{\rm SN}$-independent `H0`; no censoring model | Nested `H3(-19.2)` vs `H2_null` ($p_{\rm asymp}=0.0082, p_{\rm boot,LEE}=0.0379$); split-free `H2b` ($p_{\rm boot}=0.0539$); `H2` ($p=0.116$); all 84 durations with KM/Manski bounds | Quantifies Strotjohann+21's correlation; fast-vs-slow excess holds under non-adversarial censoring at $M\le -15$ (KM $\ln B_{10}=+0.78$) but not under adversarial censoring or $M\le -14$. |
| **Vol-Limited IIn & Nearby Gap** | Flux-lim `32.4%`/`46.1%`; nearby `11.6%` unresolved | Vol-lim $W_{365}, M\le -14$: **`24.8%`** (`H3`), **`23.2%`** (`H2b`), $25.3\%$ ($1/V_{\max}$), $31.8\%$ (ATLAS100); $+21.9\%$ at $\tau_V=0.4$ | Narrows nearby $E[k]$ from $5.04$ ($p=0.020$) to $2.49\text{–}2.90$ ($p=0.18\text{–}0.26$), compatible within scatter while leaving the $11.1\%$ vs $23.2\text{–}24.8\%$ point gap unclosed. |
| **Precursor Physics (40 Events)** | 33 events; box cuts (`33/33` M4) | **800 Tsuna+24 + 420 Inoue+26 ODEs** with **zero ramp exclusions**: **`30/40` M3** ($250\,\mathrm{d}$), **`29/40` M4a** (`16` NS, `13` BH-only), **`17/40` M4b** (uniquely 5/7 multi-year ramps; shares `21qqp`/`22mop` with M3/M4a) | Separates pure 4D feasibility from apples-to-apples morphology ($\mathrm{rf}_{1\mathrm{m}}, \mathrm{rf}_{10\text{–}90}$) & M3 horizon; quantifies cap-conditioned SN 2025kzr wave tension (`66.7x` R1 to `6.7–8.5x` R2a + `20x` timing offset). |
| **Volumetric & BPS Closure** | Un-debiased `2–3%` vs `1–10%` MS+CO | Channel-resolved joint-MCMC closure (`H3`/`H2b` vs Tsuna+24 Sec. 5.2 MW, Renzo+19, Ko+25) | `RSG+BH` faces `80–98%` tension at $M_{\rm int}\le -14$ (`1.26–1.36%` vs `0.29–0.89%`); `RSG+NS` fits `[-14,-13]` (`0.85% [0.62,1.12]%`); Ko+25 brackets Ibn. |
```

---

## Prior Round 1 Summary (Retained for Complete Provenance)
Round 1 resolved all three initial `#11762` requests (all retained unchanged in Round 2): (1) replaced Table-4-only Type II counting with non-hardcoded `get_y_vetted`, auditing all 8 non-Table-4 $5\sigma$ flags (`SN 2019sae, 2020cxu, 2020ykb, 2019ewb, 2019mge, 2019njv, 2019yzx, 2020ult`) and reporting `raw-incl`, `base-sub`, and `strict-0` Type II limits; (2) replaced non-nested `H3 vs H0` with strictly nested Gaussian LRTs against `H2_null`, 500-sim parametric bootstrap with 3-split LEE (`p_boot,LEE=0.0379`), split-free `H2b` (`p_boot=0.0539`), leave-one-out `SN 2020iq` check, honest Poisson-binomial evaluation of the unclosed nearby gap, attribution to Strotjohann+21, and full 84-SN right-censored KM/Manski duration bounds; and (3) softened SN 2025kzr wave "falsification" to a cap- and timing-conditioned tension against Leung+21 H-poor models with full 6-regime $\times$ 4-efficiency cap provenance.
