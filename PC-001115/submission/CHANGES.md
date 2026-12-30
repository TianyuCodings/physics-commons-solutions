# Revision Round-2 Summary for PC-001115 (Issue #11639)

This document addresses each numbered Round-2 reviewer request on Physics Commons Issue `#11639` (`<!-- pc-intake:revision-2 -->`), summarizes every change made in `SOLUTION.md` and `verify.py` with exact old-vs-new numbers, catalogs all stale content currently live on Issue `#11639` and in `PC-001115/README.md`, and supplies verbatim replacement blocks ready for Issue `#11639` and README synchronization.

---

## Reviewer Request 1 — Bring Issue `#11639` Text, Title, Claim, and `PC-001115/README.md` into Line with the Revised Write-Up

> *"1. Please bring the issue text into line with your revised write-up: the 'Which open part' section still claims a 76.5% zero-leakage improvement, reconciliation that includes fast-boron data, validated fusion bounds and the linear stand-in numbers as Yamamoto-Odette results, and the Claim field (and the title's five-surrogate reconciliation) should match the partial four-family result you now report."*

### Full Audit of Stale Items Found Live on Issue `#11639` and `PC-001115/README.md`
Inspecting the live GitHub API record for Issue `#11639` and `TianyuCodings/physics-commons-solutions/main/PC-001115/README.md` confirmed that **six fields of Issue `#11639`** and **the entire `PC-001115/README.md`** still carried unrevised Round-0 / Round-1 text:

| Location | Stale Content Currently Live | Required Round-2 Replacement |
|---|---|---|
| **Issue `#11639` Title** | `[PC-1115] Solution: Reconciliation of five helium surrogate irradiation methods for RAFM steels, with hardening and embrittlement bounds for fusion conditions` | `[PC-1115] Partial result: Four-surrogate reconciliation of transmutation-helium hardening and embrittlement in RAFM steels and model-conditional fusion bounds` |
| **Issue `#11639` `### Claim`** | `improvement of the published record` | `partial result` |
| **Issue `#11639` `### Which open part does this address?`** | Still original Round-0 text claiming reconciliation of all 5 surrogates including fast boron, `"76.5% out-of-sample MSE reduction in strict zero-leakage joint LOSO-CV over the current state-of-the-art model (Yamamoto & Odette 2020/2024)"`, `"Validated fusion-spectrum numerical bounds"`, truncated mid-sentence at `"Supplies"` (~1,500-char limit) | Replace verbatim with the `< 1,500`-char block below (matches `SOLUTION.md` `## Which open part`, zero stale claims, no truncation) |
| **Issue `#11639` `### Earlier submissions this builds on`** | Still original Round-0 text claiming `"0"` earlier submissions, `"57.2 MPa with 0 fitted parameters (32.3% MSE reduction, beating YO-2020 on all 4 surrogate groups)"` (withdrawn `f_burst=0.50`), and linear stand-in numbers `84.0°C / 76.1°C` and `122.0°C` attributed directly to YO-2024; truncated mid-word at `"derived fus"` (~2,500-char limit) | Replace verbatim with the `< 2,500`-char block below (matches `SOLUTION.md` `## Comparison with known results`, compares against actual reconstructed OSTI 2483644 R26 $K_{Jc}(T)$, no truncation) |
| **Issue `#11639` `### Result`** | Has Round-1 numbers (`46.3°C`, `58.2%`, old SINQ `0/+144/+184`, old Chen `375°C`) and truncates mid-word at `"identica"` (~3,500-char limit) | Replace verbatim with the `< 3,500`-char executive summary block below (Round-2 numbers, references full Tables A & B in `SOLUTION.md`, no truncation) |
| **Issue `#11639` `### Sources used`** | Still original 25-source list (including withdrawn FZKA 7310, FZKA 7327, Mazzone 2017) truncated mid-number at `"15263"` | Replace verbatim with the compact 18-source list below (`< 2,500` chars, no truncation) |
| **`PC-001115/README.md`** (repo `TianyuCodings/physics-commons-solutions`) | Still the **unrevised original Round-0 write-up** (`f_burst=0.50`, `57.2 MPa`, `76.5%`, `5/5`, `84.0/76.1°C`, `12*R_alpha`, `improvement of the published record`, `five surrogates`, `validated bounds`, `0 fitted parameters`) | **Regenerate `PC-001115/README.md` verbatim from `submission/PC-001115/SOLUTION.md`** (with optional problem-title header line only) so the repository README and `SOLUTION.md` are 100% identical |

### Changes Applied in `SOLUTION.md`
- `## Claim` now begins on line 1 with exact **`partial result`**.
- `## Which open part` tightened to **`1,477` chars** (`< 1,500`-char sync cap) and `## Comparison with known results` tightened to **`2,436` chars** (`< 2,500`-char sync cap), eliminating every stale claim and preventing GitHub issue truncation.
- Audited all of `SOLUTION.md` and `verify.py` to confirm zero surviving claims of `76.5%`, five-surrogate reconciliation, fast-boron reconciliation, validated fusion bounds, `improvement of the published record`, linear stand-in attributed to YO-2024, `375°C` for Chen 70 dpa, or undocumented `81°C` SINQ subtraction.
- Additional primary-source & statistical audits applied in `verify.py` and `SOLUTION.md`:
  1. Replaced Dethloff Table A.2b's mixed `20/350°C` average (`673.0, +55.2 MPa`) with primary single-temperature KIT 7596 `350°C` ARBOR2 tensile values (`563.2, +34.2 MPa`, `70.1 dpa, 331.5°C`; CVN `334.9°C`), keeping Dethloff Table A.2b as a sensitivity check (`< 0.1°C` / `0.5 MPa`).
  2. Replaced `Kim20_400`'s undocumented `360°C / 42.0 MPa` with primary Table 1 SiC thermometry `318.0°C` (target `400°C`, Sec. 3.3 `>375°C`; `< 0.002` shift in $\hat{\kappa}_{\rm He}$) and Table 3 `42.5 MPa` (`43 MPa` in text).
  3. Explicitly disclosed that `ISHI_E97_500` (`+283.7 MPa`) and `ISHI_F82_500` (`+413.2 MPa`, OSTI 2483644 R14 Table 4) are **TEM-microstructure DBH model estimates** rather than direct tensile measurements, and added an $N=28$ direct-mechanical-only Channel 1 ablation (`k_FM = 12.89`, strict LOSO `49.7` vs. YO-2020 `64.3 MPa`, `40.3%` MSE reduction).
  4. Explicitly documented the $300\text{--}330^\circ\mathrm{C}$ calibration scope of FZKA 7371 Fig. 5-2 applied at `165°C` and added an independent `165°C`-only baseline perturbation audit ($f_T(165) \in [0.50, 1.50]$, holding `305°C` fixed at `77.3°C`), proving $c_{\rm crit} = 709\ \mathrm{appm}$ is invariant and zero-leakage LOSO shifts by only `0.9°C` (`49.8–50.7°C`).
  5. Added an exact 4-fold identifiability audit for 2p zero-leakage LOSO-CV: unique global minima on `Ni58_60`, `B10_fast`, and `SINQ` (and on all 4 folds of 1p Lit-$\gamma_{\rm IG}$ LOSO), plus exact bounds along the 1D flat-cost ridge on `B10_th` (`46.1–71.7°C` / overall ZL `42.0–50.9°C` for physically non-negative $\sigma_{\rm IG} \ge 0$; `42.6–71.7°C` / `41.0–50.9°C` over full solver box, beating YO-2024 `107.9°C` everywhere).
  6. Replaced the Check 6 plug-in `dpa @ 300°C` point estimate with exact full Monte Carlo medians and `[5th, 95th]` intervals across all 2400 bootstrap trajectories.

---

## Reviewer Request 2 — Document and Correct SINQ Small-Punch Inputs & Baseline Sensitivity Sweep

> *"2. Please document and correct the SINQ small-punch inputs: Yao and Dai Table 2 gives shifts of 60 C (670 appm) and 225 C (1370 appm) for EUROFER97 and 265 C for Optifer-IX (1370 appm), but verify.py enters 0, +144 and +184 C, apparently after subtracting an 81 C baseline that the write-up does not explain (and 60 - 81 is not 0), so state the baseline and its source, apply it consistently, and report how the leave-one-group-out error changes with it (in reruns of your script it ranged from about 38 to 102 C for subtractions between 100 C and zero)."*

### Changes Made
1. **Replaced the undocumented, zero-clamped `81°C` subtraction with a primary-sourced, dose-matched low-He fission baseline applied consistently without clamping:**
   - Stored Yao & Dai (2021, *J. Nucl. Mater.* **544**, 152725, Table 2, p. 2, $\pm 15^\circ\mathrm{C}$) raw **total** (displacement + He) small-punch shifts explicitly in `verify.py` (`SINQ_RAW_TOTAL_SP`): `60.0°C` (`Yao_E97_165`, `8.5 dpa, 670 appm, 165°C`), `225.0°C` (`Yao_E97_305`, `15.8 dpa, 1370 appm, 305°C`), `265.0°C` (`Yao_Opt_305`, `15.8 dpa, 1370 appm, 305°C`), and `85.0°C` (`Yao_Opt_165`, `8.5 dpa, 670 appm, 165°C`, $N=12$ sensitivity).
   - Defined `sinq_sp_fission_baseline(dpa, alpha_sp=0.40)` from two directly opened primary sources:
     1. **Gaganidze et al. (2008, FZKA 7371, Fig. 5-2, p. 26):** EUROFER97 fission KLST Charpy saturation law $\Delta\mathrm{DBTT}_{\rm CVN}^{\rm fission}(D) = 217.5(1 - e^{-D/7.2})\ ^\circ\mathrm{C}$ (verified to $<3\%$ against direct SPICE EUROFER97 ANL `187–190°C` and OPTIFER-Ia `185°C`, Appendices 8.3.1 & 8.3.4).
     2. **Yao & Dai (2021, Eq. 2, pp. 1 & 6, Fig. 6):** $\Delta\mathrm{DBTT}_{\rm SP} = \alpha_{\rm SP}\,\Delta\mathrm{DBTT}_{\rm CVN}$ with canonical $\alpha_{\rm SP} = 0.40$ (and general FM-steel band $\alpha_{\rm SP} \in [0.30, 0.50]$ in Eq. 1).
   - Applied $\Delta\mathrm{DBTT}_{\rm SP}^{\rm He} = \Delta\mathrm{DBTT}_{\rm SP}^{\rm tot} - \Delta\mathrm{DBTT}_{\rm SP}^{\rm base}(D)$ **consistently without clamping** (`60.3°C` at `8.5 dpa`, `77.3°C` at `15.8 dpa`), yielding **`-0.3°C`, `+147.7°C`, `+187.7°C`** (and **`+24.7°C`** for `Yao_Opt_165`), while computing SINQ `dsy_ref` programmatically via `yo2020_ni_baseline('EUROFER97', dpa, T_irr, 25°C)` (`429.8` and `444.8 MPa`, eliminating the previous hardcoded `420/430 MPa`).
2. **Added complete SINQ baseline-subtraction sensitivity sweeps in Check 5 of `verify.py` (reproducing the reviewer's `~38 to 102°C` range) and propagated $\alpha_{\rm SP} \in [0.30, 0.50]$ inside the Check 6 joint bootstrap:**

| SINQ Baseline Definition (`Chen T_irr = 317°C`, unclamped unless noted) | SINQ Inputs ($^\circ$C) | LOSO Mean Null ($^\circ$C) | Real YO-2024 ($^\circ$C) | In-Sample ($^\circ$C) | $c_{\rm crit}$ (appm) | Lit-$\gamma$ LOSO ($^\circ$C) | **Zero-Leakage LOSO ($^\circ$C)** | MSE Red. vs. MeanLO | SINQ Fold ($^\circ$C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Uniform unclamped `0°C` (raw total shifts) | `+60 / +225 / +265` | `97.6` | `62.2` | `61.7` | `646` | `73.6` | **`103.0`** | `-11.4%` | `118.8` |
| Uniform unclamped `20°C` | `+40 / +205 / +245` | `89.8` | `65.4` | `53.5` | `668` | `63.2` | **`85.3`** | `+9.6%` | `100.2` |
| Uniform unclamped `40°C` | `+20 / +185 / +225` | `83.0` | `70.0` | `46.0` | `690` | `53.5` | **`72.5`** | `+23.7%` | `82.3` |
| Uniform unclamped `60°C` | `0 / +165 / +205` | `77.5` | `75.7` | `39.6` | `707` | `44.9` | **`58.4`** | `+43.1%` | `65.7` |
| Uniform unclamped `75°C` | `-15 / +150 / +190` | `74.4` | `80.7` | `36.1` | `707` | `39.6` | **`51.7`** | `+51.8%` | `54.7` |
| Uniform unclamped `80°C` (`0.4×200°C`) | `-20 / +145 / +185` | `73.6` | `82.4` | `35.2` | `713` | `38.1` | **`48.4`** | `+56.8%` | `51.4` |
| Uniform unclamped `81°C` | `-21 / +144 / +184` | `73.5` | `82.8` | `35.0` | `715` | `37.9` | **`47.8`** | `+57.8%` | `50.8` |
| Uniform unclamped `90°C` | `-30 / +135 / +175` | `72.4` | `86.0` | `33.9` | `730` | `36.0` | **`42.7`** | `+65.2%` | `46.0` |
| Uniform unclamped `100°C` | `-40 / +125 / +165` | `71.7` | `89.8` | `33.3` | `746` | `35.0` | **`38.6`** | `+71.1%` | `42.2` |
| *[Audit] Round-1 clamped `81°C` at `317°C`* | `0 / +144 / +184` | `71.6` | `80.2` | `34.3` | `716` | `37.1` | `46.8` | `+57.2%` | `48.7` |
| **Dose-matched FZKA 7371 × `0.30`** (`45.2/58.0°C`) | `+14.8 / +167.0 / +207.0` | `77.3` | `73.8` | `40.4` | `707` | `45.9` | **`59.9`** | `+40.0%` | `67.7` |
| **Dose-matched FZKA 7371 × `0.35`** (`52.7/67.6°C`) | `+7.3 / +157.4 / +197.4` | `74.8` | `76.6` | `37.6` | `707` | `42.0` | **`56.8`** | `+42.3%` | `59.8` |
| **PRIMARY: FZKA 7371 × `0.40`** (`60.3/77.3°C`) | **`-0.3 / +147.7 / +187.7`** | **`72.6`** | **`79.6`** | **`35.2`** | **`709`** | **`38.5`** | **`49.8`** | **`+52.9%`** | **`52.1`** |
| **Dose-matched FZKA 7371 × `0.45`** (`67.8/87.0°C`) | `-7.8 / +138.0 / +178.0` | `70.7` | `82.7` | `33.3` | `725` | `35.6` | **`43.5`** | `+62.1%` | `44.9` |
| **Dose-matched FZKA 7371 × `0.50`** (`75.4/96.6°C`) | `-15.4 / +128.4 / +168.4` | `69.3` | `86.0` | `31.9` | `740` | `33.8` | **`38.5`** | `+69.2%` | `38.6` |
| Self-consistent $C_{\rm SP}\Delta\sigma_{y,N}$ (`90.3/93.4°C`) | `-30.3 / +131.6 / +171.6` | `71.7` | `86.9` | `33.3` | `735` | `35.3` | **`40.9`** | `+67.5%` | `43.7` |
| $N=12$ (`+Yao_Opt_165 = +24.7°C`, primary baseline) | `-0.3 / +147.7 / +187.7 / +24.7` | `69.7` | `78.4` | `34.4` | `709` | `37.5` | **`48.2`** | `+52.1%` | `46.7` |
| Independent `165°C` $f_T(165) \in [0.50, 1.50]$ (`305°C` fixed `77.3°C`) | `[+29.9..-30.4] / +147.7 / +187.7` | `70.9–75.5` | `79.6` | `35.2–36.5` | **`709` (inv.)** | `38.5–39.7` | **`49.8–50.7`** | `+49.1–54.8%` | `52.1–55.1` |

---

## Reviewer Request 3 — Correct 70 dpa Ni-Doped F82H Irradiation Temperature (`375°C -> 317°C`) and Regenerate Affected Numbers

> *"3. Please correct the irradiation temperature of the 70 dpa Ni-doped F82H row, which Chen et al. (Section 3.5) give as about 317 C rather than 375 C, and regenerate the affected numbers."*

### Changes Made
1. **Verified primary source directly (`chen_2020.pdf`, OSTI 1661236, *J. Nucl. Mater.* 542, 152501):** Section 3.5 (p. 9), Fig. 7c–d (p. 29), and Fig. 9 (p. 31) explicitly report SiC thermometry temperatures of **`317°C`** for `F82H+1.4% 58Ni` (`70 dpa, 770 appm He`, $\Delta T_{0q} = +161^\circ\mathrm{C}$) and `F82H+1.4% 60Ni` (`70 dpa, 21 appm He`, $\Delta T_{0q} = +29^\circ\mathrm{C}$, paired `+132°C`), and `342°C` for F82H IEA/Mod3.
2. **Corrected `Chen_JP29_70d` `T_irr` from `375.0°C` to `317.0°C` in `verify.py` and audited $\Delta\sigma_{y,\rm ref}$ explicitly:**
   - Changing `T_irr` from `375°C` to `317°C` reduces $f_{\rm mob}$ from `0.9991` to `0.9908` and $c_{\rm eq}^{\rm GB}(770\ \mathrm{appm})$ from `713.2` to `707.2 appm`.
   - Documented explicitly in `SOLUTION.md` and `verify.py` why $\Delta\sigma_{y,\rm ref} = 45.0\ \mathrm{MPa}$ reflects the measured low matrix embrittlement of the paired $^{60}\mathrm{Ni}$ control in JP28/29 ($\Delta T_{0q} = +29^\circ\mathrm{C}$, which Chen et al. Sec. 4 pp. 9–10 note matched `400°C`-like hardening rather than nominal `300°C` hardening despite the `317°C` SiC reading): using exact `29 / 0.70 = 41.4 MPa` shifts zero-leakage LOSO by `-0.2°C` (`49.8 -> 49.6°C`), using pure $^{60}\mathrm{Ni}$-derived $\max(0, \Delta T_{0q}/0.70)$ across all three Chen rows (`315.7/0/41.4 MPa`) gives `50.6°C`, whereas forcing nominal `317°C` `yo2020_ni_baseline = 406.2 MPa` (contradicting Fig. 7d's `+29°C` by `>250°C`) degrades zero-leakage LOSO to `64.6°C` and real YO-2024 to `105.4°C`.
3. **Regenerated every affected Channel 1 & Channel 2 metric, IG benchmark, and Check 6 bootstrap bound (Tables A & B):**

| Quantity | Round 1 (`Chen 375°C`, clamped `81°C` SINQ) | Round 2 (`Chen 317°C`, KIT 7596 ARBOR2, Kim `318°C`, unclamped FZKA × `0.40` SINQ) |
|---|---|---|
| Channel 1 1p Orowan-FM strict LOSO ($N=30$ / $N=28$ direct) | `59.4 MPa` / — | **`59.0 MPa`** (`27.2%` vs. YO-2020 `69.1`) / **`49.7 MPa`** (`40.3%` vs. `64.3`) |
| `Chen_JP29_70d` $T_{\rm irr}$ / $c_{\rm eq}^{\rm GB}(770)$ | `375.0°C` / `713.2 appm` | **`317.0°C`** / **`707.2 appm`** |
| SINQ SP inputs (`Yao_E97_165 / E97_305 / Opt_305`) | `0 / +144 / +184°C` (undocumented clamped `81°C`) | **`-0.3 / +147.7 / +187.7°C`** (`60.3 / 77.3°C` FZKA 7371 × `0.40`, unclamped) |
| Null mean-shift baselines (in-sample / LOSO) | `64.4°C` / `71.6°C` | **`65.3°C`** / **`72.6°C`** |
| Reconstructed YO-2024 $K_{Jc}(T)$ ($N=11$ / $N=8$) | `80.3°C` / `70.4°C` | **`79.6°C`** / **`70.3°C`** |
| Literature-anchored Ch2 (Lit-FM / 1p-FM) | `34.6°C` / `35.0°C` | **`35.3°C`** / **`35.6°C`** |
| Unified in-sample RMSE / $c_{\rm crit}$ | `34.4°C` / `716 appm` | **`35.2°C`** / **`709 appm`** |
| Lit-$\gamma_{\rm IG}$ joint LOSO-CV (MSE red. vs. LOSO mean) | `36.9°C` (`73.4%`) | **`38.5°C`** (`71.8%`; unique on all 4 folds) |
| **True zero-leakage joint LOSO-CV (MSE red. vs. LOSO mean)** | `46.3°C` (`58.2%`) | **`49.8°C`** (**`52.9%`**; `42.0–50.9°C` on `B10_th` ridge; `38.5–59.9°C` for $\alpha_{\rm SP} \in [0.30, 0.50]$) |
| Zero-leakage holdouts (`Ni58 / B10_th / B10_fast / SINQ`) | `29.6 / 62.0 / 34.5 / 48.4°C` | **`29.4 / 69.0 / 34.0 / 52.1°C`** (`B10_th` ridge `46.1–71.7°C` for $\sigma_{\rm IG}\ge 0$) |
| Zero-SINQ-leakage fold ($\hat{\gamma}_{\rm IG}^{\rm no-SINQ}, \hat{c}_{\rm crit}^{\rm no-SINQ}$) | `0.768 MPa/appm`, `713 appm` (OOS Henry `1487 MPa`) | **`0.758 MPa/appm`**, **`707 appm`** (OOS Henry **`1505 MPa`** vs. `1115 MPa`) |
| Leak-free IG benchmarks (Set A external / Set B held-out) | `4/4 PASS` / `3/3 PASS` | **`4/4 PASS`** / **`3/3 PASS`** |
| Bootstrap posterior ($\hat{\kappa}_{\rm He}$, $\hat{c}_{\rm crit}$) | `13.19 [12.20, 14.11]`, `728 [573, 982]` | **`13.18 [12.29, 14.25]`**, **`741 [583, 969]`** (propagating $\alpha_{\rm SP} \in [0.30, 0.50]$) |
| `dpa @ Total ΔT_0 = 300°C` (`300 / 350 / 400 / 450°C`) | `13.5 / 86.1 / 117.3 / 125.6 dpa` (plug-in) | **`13.7 [6.8,29.8] / 87.5 [70.7,105.3] / 119.6 [103.2,137.8] / 127.6 [108.7,148.9] dpa`** (full MC) |
| Table B $c_{\rm He,IG}^*$ at `300 / 400°C` | `775 [602, 1058]` / `765 [584, 1043] appm` | **`788 [614, 1046]`** / **`772 [602, 1022] appm`** |

---

## Verbatim Replacement Blocks for Issue `#11639` and Repository Sync

**Repository README Action:** Regenerate `PC-001115/README.md` in `TianyuCodings/physics-commons-solutions` verbatim from `submission/PC-001115/SOLUTION.md` so no Round-0 claims survive.

### Replacement Issue Title
```text
[PC-1115] Partial result: Four-surrogate reconciliation of transmutation-helium hardening and embrittlement in RAFM steels and model-conditional fusion bounds
```

### Replacement `### Claim`
```text
partial result
```

### Replacement `### Which open part does this address?` (< 1,500 chars)
```markdown
PC-001115 asks how fusion-relevant He ($r\sim 10\ \mathrm{appm/dpa}$, tens of dpa, $T_{\rm irr}\lesssim 350\text{--}400^\circ\mathrm{C}$) modifies yield stress and DBTT shifts of RAFM steels, what He level triggers extra embrittlement, and how to reconcile conflicting surrogates.

**Resolved (partial result):**
1. **Four-family reconciliation** ($^{58}\mathrm{Ni}/^{60}\mathrm{Ni}$, thermal $^{10}\mathrm{B}/^{11}\mathrm{B}$, $^{54}\mathrm{Fe}$/ISHI, SINQ) via B-chemistry separation, Foreman–Makin RSS masking of an Orowan barrier, and kinetic + mobility-limited GB delivery: hardening LOSO `59.0 MPa` (`27.2%` vs. YO-2020 `69.1 MPa`, `83.8%` vs. `146.4 MPa` LOSO mean; $N=28$ direct-only `49.7` vs. `64.3 MPa`); true zero-leakage joint LOSO embrittlement **`49.8°C`** (`52.9%` vs. `72.6°C` LOSO mean; `42.0–50.9°C` on `B10_th` ridge; `38.5–59.9°C` for $\alpha_{\rm SP}\in[0.30,0.50]$, `38.6–103.0°C` for `100–0°C` SINQ subtractions).
2. **Model-conditional 14 MeV fusion bounds** ($r=10\text{--}12$, $20\text{--}100\ \mathrm{dpa}$, $200\text{--}450^\circ\mathrm{C}$) separating $c_{\rm He,H}^*(T_{\rm irr})$ and $c_{\rm He,IG}^*(T_{\rm irr})$, compared against reconstructed OSTI 2483644 Report 26 $K_{Jc}(T)$.

**Still open:** (1) Fast-B BOR-60 ARBOR1/2 shifts (`+2.4/+5.5°C` vs. `+26/+48°C`); (2) $>600^\circ\mathrm{C}$ high-dose $K_{Jc}(T)$ layover divergence vs. Report 26; (3) direct 14 MeV data (IFMIF-DONES), SINQ solid transmutants, and HTHE $>450^\circ\mathrm{C}$.
```

### Replacement `### Earlier submissions this builds on` (< 2,500 chars)
```markdown
- **Earlier PC-1115 submissions:** Only Issue #11639 (revised here for Round 2). `PRX Energy 3, 043002` (Fedrigucci et al. 2024) screens plasma-facing divertor materials and gives no RAFM steel model.
- **Yamamoto & Odette (2020/2024, OSTI 2483644 Reports 14 & 26):**
  1. *Channel 1 ($N=30$; $28$ direct + $2$ TEM-DBH):* YO-2020 ($\sigma_{\rm He} = 28.4(\sqrt{c_{\rm He}} - 20.8)_+$) gives `69.1 MPa` (`75.4` paired; zero below `433 appm`). With $f_{\rm burst}=1.0$, our Orowan-FM model gives `57.0 MPa` from literature constants (`32.0%` MSE red.) and `59.0 MPa` strict LOSO-CV (`27.2%` vs. YO-2020; `83.8%` vs. `146.4 MPa` LOSO mean; $N=28$ direct-only `49.7` vs. `64.3 MPa`), reproducing ORNL FY22's inversion (`+105.1 > +93.5 MPa`).
  2. *Channel 2 ($N=11$, Chen `317°C`, KIT 7596 ARBOR2, unclamped FZKA × 0.40 SINQ):* Reconstructed **published YO-2024 $K_{Jc}(T)$** (Report 26 rising $\sigma^*(T;\Delta\sigma_y)$ + $\sigma_{\rm IG} = 3000 - 0.9\,\mathrm{He}$) yields `79.6°C` (`70.3°C` on $N=8$ MC+CVN) vs. null means `65.3°C` (in) / `72.6°C` (LOSO). Real YO-2024 **beats our model on fast-boron `B10_fast`** (`19.3` vs. `34.0°C`; ARBOR2 `+39.5` vs. `+5.5°C`), while our **true zero-leakage joint LOSO-CV** (`49.8°C`, `52.9%` MSE red. vs. `72.6°C` LOSO mean; `42.0–50.9°C` on `B10_th` ridge; `38.5–59.9°C` for $\alpha_{\rm SP}\in[0.30,0.50]$) beats YO-2024 on `Ni58_60` (`29.4` vs. `36.0°C`), `B10_th` (`69.0` vs. `107.9°C`), and `SINQ` (`52.1` vs. `100.1°C`).
  3. *`He/dpa = 10` & `$400^\circ\mathrm{C}$` advantage:* Report 26 Fig. 14 already established the `$400^\circ\mathrm{C}$` advantage (`dpa @ ΔT_0=300°C`: `~7, 69, 99, 107 dpa` at `300–450°C`; ours confirms MC median `13.7, 87.5, 119.6, 127.6 dpa`). Three quantitative divergences remain: (i) at `400–450°C, 20–60 dpa`, unmasking predicts `+95` to `+155°C` higher total $\Delta T_0$ (`75–146°C` vs. `-28` to `+42°C` at `400°C`); (ii) at `300–350°C, 60–100 dpa`, Report 26's constant-$\sigma_{\rm IG}$ layover predicts `342–613°C` higher shifts (`734–1092°C` vs. `392–479°C` at `300°C`); (iii) our `300 -> 400°C` benefit at `60 dpa` is smaller (`2.7×` vs. `>15×`) and $\partial(\Delta T_0^{\rm He})/\partial T_{\rm irr} > 0$ below `80 dpa`.
- **Reviews (Bhattacharya et al. 2022; DOE Roadmap 2025):** Adds the BOR-60 chemistry audit, KIT 7596 tensile separation, Theorems 1–3, leak-free LOSO-CV with SINQ baseline sensitivity, and model-conditional two-threshold bounds.
```

### Replacement `### Result` (< 3,500 chars)
```markdown
We present an audited two-channel physical framework for low-temperature transmutation-helium hardening ($N=30$: $28$ direct measurements + $2$ TEM-DBH estimates at $500^\circ\mathrm{C}$, 5 surrogate families) and embrittlement ($N=11$ shift pairs + $4$ external brittle-IG + $3$ held-out SINQ checks, 18 opened primary sources) in RAFM steels (EUROFER97, F82H, 9Cr). It **partially reconciles four surrogate families**—paired $^{58}\mathrm{Ni}/^{60}\mathrm{Ni}$ (HFIR), thermal $^{10}\mathrm{B}/^{11}\mathrm{B}$ (HFR/JMTR), $^{54}\mathrm{Fe}$/ISHI (HFIR), and SINQ/STIP—while leaving fast $^{10}\mathrm{B}/^{11}\mathrm{B}$ (BOR-60 ARBOR1/2) unresolved (`+2.4/+5.5°C` vs. `+26.0/+48.0°C`) and documenting full SINQ fission-baseline sensitivity.

1. **Primary-Source Audits (BOR-60, Chen `317°C`, Kim `318°C`, SINQ):** `ADS2 − EUROFER97` isolates `66.2%` (ARBOR1) and `64.0%` (ARBOR2) as non-He B chemistry; primary KIT 7596 `350°C` ARBOR2 (`563.2, +34.2 MPa`) replaces Dethloff's mixed `20/350°C` average. `Chen_JP29_70d` uses SiC `317°C` ($c_{\rm eq}^{\rm GB}=707.2\ \mathrm{appm}$; $\Delta\sigma_{y,\rm ref}=45.0$ audited vs. `41.4`, pure `60Ni` `315.7/0/41.4`, and `406.2 MPa`); `Kim20_400` uses SiC `318°C / 42.5 MPa`. Yao & Dai (2021) Table 2 SP shifts (`60, 225, 265°C`) minus FZKA 7371 Fig. 5-2 × Yao & Dai Eq. 2 ($\alpha_{\rm SP}=0.40$, `60.3/77.3°C`), unclamped, give **`-0.3, +147.7, +187.7°C`** (`165°C`-only $f_T\in[0.5,1.5]$ leaves $c_{\rm crit}=709$ invariant, ZL-LOSO `49.8–50.7°C`).
2. **Three Theorems ($f_{\rm burst}=1.0, f_B^{\rm GB}=0$):** (T1) Volume-invariant Orowan cavity law ($\kappa_{\rm He}^{\rm theory}=9.85/13.06\ \mathrm{MPa}/\sqrt{\mathrm{appm}}$) + Foreman–Makin RSS masking ($\partial\Delta\sigma_y^{\rm He}/\partial\sigma_N<0$, ORNL inversion `+105.1>+93.5 MPa`). (T2) Spherical Helmholtz grain-size cancellation and corrected recoil factor ($S_v^{\rm GB}=3/d_{\rm PAG}\Rightarrow 6 R_\alpha=14.4\ \mu\mathrm{m}$; $f_B^{\rm GB}>0$ worsens LOSO `49.8->133.4°C`). (T3) Bateman ordering $\mathcal{K}_{\rm Ni58}<\mathcal{K}_{\rm fus}<\mathcal{K}_{\rm B,fast}<\mathcal{K}_{\rm B,th}$ ($D_{\rm FSD}=59.0, D_{\rm SSD}=95.3\ \mathrm{dpa}$).
3. **Leak-Free Benchmarks:** Ch1 ($N=30$): 1p Orowan-FM strict LOSO **`59.0 MPa`** vs. YO-2020 `69.1 MPa` (`27.2%` MSE red.) and LOSO mean `146.4 MPa` (`83.8%`); $N=28$ direct-only **`49.7`** vs. `64.3 MPa` (`40.3%`). Ch2 ($N=11$): true zero-leakage joint LOSO **`49.8°C`** (`52.9%` vs. `72.6°C` LOSO mean; `65.3°C` in-sample; YO-2024 $K_{Jc}(T)$ `79.6°C`, `70.3°C` on $N=8$), winning 3/4 holdouts (`Ni58`: `29.4` vs `36.0`, `B10_th`: `69.0` [ridge `46.1–71.7`, ZL `42.0–50.9`] vs `107.9`, `SINQ`: `52.1` vs `100.1°C`) and losing `B10_fast` (`34.0` vs `19.3°C`). For $\alpha_{\rm SP}\in[0.30,0.50]$, ZL-LOSO spans **`38.5–59.9°C`** (`+69.2%` to `+40.0%`); for uniform `100–0°C`, **`38.6–103.0°C`**. IG: **4/4** external + **3/3** SINQ-held-out PASS.
4. **Model-Conditional 14 MeV Bounds ($r=10\text{--}12$, $B=300$, $\alpha_{\rm SP}\in[0.30,0.50]$):** $\hat{\kappa}_{\rm He}=13.18\ [12.29,14.25]$, $\hat{c}_{\rm crit}=741\ [583,969]\ \mathrm{appm}$; $c_{\rm He,H}^*=443\ [375,516]$ ($300^\circ\mathrm{C}$) & $166\ [135,201]$ ($400^\circ\mathrm{C}$); $c_{\rm He,IG}^*=788\ [614,1046]$ ($300^\circ\mathrm{C}$) & $772\ [602,1022]\ \mathrm{appm}$ ($400^\circ\mathrm{C}$). Full Tables A–B & R26 comparisons are in `SOLUTION.md`.
```

### Replacement `### Sources used` (< 2,500 chars)
```markdown
1. Odette & Yamamoto (2024), OSTI 2483644 (Reports 14 & 26), `https://doi.org/10.2172/2483644`
2. Dethloff (2012), KIT PhD Thesis IAM Bd. 6, `https://doi.org/10.5445/KSP/1000029282`
3. Gaganidze & Petersen (2011), KIT 7596 (ARBOR 2), `https://doi.org/10.5445/KSP/1000023594`
4. Gaganidze et al. (2008), FZKA 7371 (SPICE, Fig. 5-2), `https://doi.org/10.5445/IR/270071588`
5. Henry et al. (2008), *J. Nucl. Mater.* 377, 80–93, `https://doi.org/10.1016/j.jnucmat.2008.02.027`
6. Knitel et al. (2018), *Nucl. Mater. Energy* 17, 69–77, `https://doi.org/10.1016/j.nme.2018.09.002`
7. Yao & Dai (2021), *J. Nucl. Mater.* 544, 152725, `https://doi.org/10.1016/j.jnucmat.2020.152725`
8. Chen et al. (2020), *J. Nucl. Mater.* 542, 152501 (OSTI 1661236), `https://doi.org/10.1016/j.jnucmat.2020.152501`
9. Kim et al. (2021), *J. Nucl. Mater.* 545, 152634 (OSTI 1760135), `https://doi.org/10.1016/j.jnucmat.2020.152634`
10. Katoh et al. eds. (2023), ORNL/TM-2023/2970 (OSTI 1994663), `https://doi.org/10.2172/1994663`
11. ORNL Fusion Materials Semiannual Report (2021), DOE/ER-0313/69 (OSTI 1783295), `https://doi.org/10.2172/1783295`
12. Wakai et al. (2004), *Mater. Trans.* 45(8), 2641–2643, `https://doi.org/10.2320/matertrans.45.2641`
13. Wakai et al. (2005), *Mater. Trans.* 46(3), 481–486, `https://doi.org/10.2320/matertrans.46.481`
14. Krsjak, Vieh & Dai (2019), *AIP Conf. Proc.* 2202, 050026, `https://doi.org/10.1063/1.5135869`
15. Cui et al. (2021), *Nucl. Instrum. Methods B* 502, 1–9, `https://doi.org/10.1016/j.nimb.2021.05.017`
16. Bhattacharya et al. (2022), *J. Phys. Energy* 4, 034003, `https://doi.org/10.1088/2515-7655/ac6f7f`
17. Fedrigucci, Marzari & Ricci (2024), *PRX Energy* 3, 043002, `https://doi.org/10.1103/PRXEnergy.3.043002`
18. U.S. DOE (2025), *Fusion Science and Technology Roadmap*, `https://www.energy.gov/sites/default/files/2025-10/fusion-s%26t-roadmap-101625.pdf`
```
