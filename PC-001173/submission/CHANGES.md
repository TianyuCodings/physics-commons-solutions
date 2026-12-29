# Summary of Revisions for PC-001173 (Issue #11648)

This document summarizes how every point raised in the review of Physics Commons issue **#11648** (plus two additional primary-source figure/data digitization corrections identified during the audit) has been addressed in the revised `SOLUTION.md` and `verify.py`. All old and new values are reproduced deterministically by `verify.py` (standalone from `/tmp`, exit code `0`, runtime `102.76 s`).

---

## Reviewer Request 1: Feedback Parameter $\Lambda_{\mathrm{eq}}$ Calibration, Hu et al. (2011) CIA Assumption, & Structural Uncertainty

**Reviewer's point:** Present $\Lambda_{\mathrm{eq}}$ as *calibrated* to Hu et al. (2011) rather than independently validated (v1 solved $\Lambda = 1.524$ from the `0.380 bar` target then reported `0.386 bar` at $\Lambda = 1.55$ as "reproducing" Hu; the `1.64` full-span check reused the same assumed `+5.6 K` CIA warming; Hu's `0.38 bar` itself assumes CIA warming equals the `5.6 K` PB warming). Carry structural $\Lambda$ uncertainty into the threshold ranges (e.g., at `261 K`, varying $\Lambda \in [1.14, 2.00]$ moves clean-ice Marinoan $\Delta P^*$ from `~0.30` to `0.48 bar`) or clearly state that the `0.16–0.20 dex` widths are conditional on the calibration.

**Changes made:**
1. **Removed all "independent validation" claims for $\Lambda_{\mathrm{eq}}$ and removed the circular `1.64 W m^-2 K^-1` span check:**
   - `SOLUTION.md` (`Derivation §1.3`, `Verification`, `Comparison`) and `verify.py` (`Section 2C`) now explicitly label $\Lambda_{\mathrm{cal,Hu}} = \mathbf{1.468\text{ W m}^{-2}\text{ K}^{-1}}$ (revised from v1's `1.524` after replacing v1's eyeballed `1.7 W m^-2` CIA at `100 mbar` with exact vector-digitized Byrne & Goldblatt 2014 Fig. 3 CIA = `0.68 W m^-2` at `289 K`) as a **calibration** to Hu et al. (2011)'s `0.380 bar` estimate—never an independent validation.
   - Explicitly stated that Hu et al. (2011)'s `0.38 bar` estimate assumes CIA warming equals the `5.6 K` pressure-broadening warming (since CAM3 omits CIA). Furthermore, direct vector extraction of Byrne & Goldblatt (2014) Fig. 3 reveals that SMART's Wordsworth et al. (2010) CIA forcing at `0.380 bar` is only **`2.82 W m^-2` at 289 K (`2.30 W m^-2` at 270 K)**—less than half of the `6.37 W m^-2` pressure-broadening forcing—demonstrating quantitatively why Hu et al.'s `+5.6 K` CIA assumption is a major structural uncertainty.
   - Replaced the circular `1.64 W m^-2 K^-1` check with **three non-circular, CIA-free CAM3 diagnostics** from Hu et al. (2011):
     - Pure PB in CAM3 at `0.380 bar` (`6.37 W m^-2 / 5.6 K`): **$\Lambda_{\mathrm{PB}}^{\mathrm{CAM3}} = 1.14\text{ W m}^{-2}\text{ K}^{-1}$** (vs. Kasting RCM `0.81`, `1.40×` stiffer).
     - Fixed-$P_s$ CAM3 Fig. 1b span (`0.0128 -> 0.10`, `+11.9 K`, negligible CIA): **$\Lambda_{\mathrm{CAM3,1b}} = 1.725\text{ W m}^{-2}\text{ K}^{-1}$**.
     - **True CIA-free** variable-$P_s$ CAM3 Fig. 7b span (`0.0197 -> 0.380 bar`, directly simulated `246.1 -> 266.1 K = +20.0 K`, subtracting SMART's `2.30 W m^-2` CIA so zero CIA warming is assumed): **$\Lambda_{\mathrm{CAM3,7b,noCIA}} = 1.981\text{ W m}^{-2}\text{ K}^{-1}$**.
2. **Propagated full structural $(\Lambda_{\mathrm{eq}}, \kappa_{\mathrm{CIA}})$ uncertainty directly into all primary threshold ranges AND tabulated calibration-conditional widths side by side:**
   - Primary Monte Carlo ensembles now sample **$\Lambda_{\mathrm{eq}} \sim \mathcal{U}(1.14, 2.00)\text{ W m}^{-2}\text{ K}^{-1}$** (spanning the non-circular CAM3 bracket) **and** a continuum/CIA scale factor **$\kappa_{\mathrm{CIA}} \sim \mathcal{U}(0.5, 2.0)$** multiplying the exact vector-digitized BG14 Fig. 3 CIA curve across all 25 $\mathrm{CO}_2$ levels and 3 $\mathrm{N}_2$ pressures.
   - **Table 1** reports full structural 5–50–95% bounds and `dexStr` alongside calibration-conditional `dexCal` ($\Lambda \in [1.35, 1.75], \kappa_{\mathrm{CIA}}=1.0$):
     - Interactive clean snow (`R1a-C1`): `dexCal = 0.18` $\to$ **`dexStr = 0.29`** (`0.493 [0.369, 0.721] bar`).
     - Interactive snow + Yan (2025) dust (`R2a-snow`): `dexCal = 0.20` $\to$ **`dexStr = 0.31`** (`0.314 [0.223, 0.460] bar`).
     - Uniform bare ice $\alpha=0.60$ (`R1b`): `dexCal = 0.15` $\to$ **`dexStr = 0.21`** (`0.273 [0.223, 0.359] bar`).
     - **Table 3** shows each individual GCM anchor across $\Lambda \in \{1.14, 1.468, 2.00\}$ plus an explicit upper-stiffness check at $\Lambda = 2.67\text{ W m}^{-2}\text{ K}^{-1}$ (near Hoffman Fig. 8A CAM's `2.68 W m^-2 K^-1` `0.1 -> 100 mbar` uniform-$\alpha$ mean slope).
     - Across $\Lambda \in [1.14, 2.00]$, Hu et al.'s CAM3 ($1\text{ bar N}_2$, $271.35\text{ K}$) spans **`0.302–0.531 bar`** (`0.280–0.572 bar` adding $\kappa_{\mathrm{CIA}} \in [0.5, 2.0]$).
   - For backward traceability, `verify.py` also verifies the reviewer's exact diagnostic on the legacy `261 K` clean-ice Marinoan case across $\Lambda \in [1.14, 2.00]$: **`0.296` to `0.476 bar`** (matching the reviewer's *"about 0.30 to 0.48 bar"*).
   - Also withdrew the ad-hoc FOAM-to-Turbet et al. (2017) LMDG check (which relied on misread `FOAM = 247 K` and omitted the large clear-sky $\mathrm{H}_2\mathrm{O}$ difference between wet FOAM and Turbet's explicitly dry, cloud-free LMDG).

---

## Reviewer Request 2: Joint Marinoan Posterior Prior Sensitivity & Withdrawal of `48–61×` Tightening Claim vs. `#8558`

**Reviewer's point:** Report the joint Marinoan posterior as dependent on the assumed forcing prior and give that sensitivity (changing the upper bound of $\mathcal{U}(0, 26)\text{ W m}^{-2}$ to `15` or `40` moves v1's `0.084 [0.031, 0.165]` to `0.110 [0.074, 0.180]` or `0.054 [0.011, 0.143]` bar). Withdraw the claim of a `48–61×` tightening over `#8558`, which compared a prior- and data-conditioned posterior against `#8558`'s unconditioned range.

**Changes made:**
1. **Explicitly framed the joint Marinoan posterior as prior-dependent and added a comprehensive 14-row prior-sensitivity sweep (`Table 2` in `SOLUTION.md` and `Section 6` in `verify.py`):**
   - Verified the reviewer's exact legacy-anchor (`259–263 K`, calibrated $\Lambda$) sweep in `verify.py`: `U(0, 15)` $\to$ `0.110 [0.074, 0.172]`, `U(0, 26)` $\to$ `0.082 [0.032, 0.159]`, `U(0, 40)` $\to$ `0.052 [0.011, 0.139]` bar.
   - Reported the updated 4-GCM pixel-digitized (`263.4–267.6 K`), structural-$(\Lambda, \kappa_{\mathrm{CIA}})$ Core + $\Delta^{17}\mathrm{O}$ sensitivity sweep:
     - `U(0, 15) W m^-2`: **`0.089 [0.046, 0.159] bar`** (`0.53 dex`, Dalton `0.059 [0.030, 0.108] bar`)
     - `U(0, 26) W m^-2`: **`0.066 [0.017, 0.142] bar`** (`0.93 dex`, Dalton `0.043 [0.011, 0.096] bar`)
     - `U(0, 40) W m^-2`: **`0.044 [0.011, 0.131] bar`** (`1.09 dex`, Dalton `0.028 [0.007, 0.088] bar`)
   - Added prior lower-bound, shape, trigger, weathering, and boron sweeps: `U(-20, 26)` (`0.068 [0.017, 0.147]`), `Tri(0, 0, 26)` (`0.084 [0.028, 0.154]`), `C1-only` (`0.087 [0.047, 0.160]`), `C3-only` (`0.051 [0.015, 0.125]`), `Enh 1–5× W_sea` (`0.077 / 0.051 / 0.034` medians), `Core + Boron <= 0.09` (`0.082 / 0.062 / 0.041` medians), and calibrated vs. structural $\Lambda$ (`0.066` vs. `0.066 bar`, confirming that forcing-prior uncertainty dominates over $\Lambda$ uncertainty inside the conditioned Marinoan window).
2. **Completely withdrew the `48–61×` (`1.67–1.78 dex`) tightening claim over `#8558`:**
   - Replaced it in `Comparison with known results §2` with a strict apples-to-apples table:
     - **Unconditioned vs. unconditioned:** Our unconditioned hard-Snowball physical spread (`0.184 [0.030, 0.522] bar`, `1.24 dex`, `17.4×`; full regime envelope `R3b` p5 to `R1a-C1` p95: `[0.012, 0.721] bar`, `1.78 dex`, `60.8×`) vs. `#8558`'s unconditioned `T0` Marinoan (`0.143 [0.0022, 0.565] bar`, `2.40 dex`, `254×`).
     - **Regime-conditional vs. regime-conditional:** Structural-$\Lambda$ regime widths (`0.18–0.31 dex` clean/continental dust, `0.46–0.61 dex` mudball) vs. `#8558`'s `T3a–T3d` (`0.53–2.58 dex`).
     - **Prior+data-conditioned Marinoan posterior** reported on its own row, explicitly noting `#8558` performed no carbon-cycle or $\Delta^{17}\mathrm{O}$ conditioning.

---

## Reviewer Request 3: Correction of the Hoffman et al. (2017) GCM Ensemble Description (+ Direct Pixel Digitization of Fig. 8A)

**Reviewer's point:** The previous text listed `LMDz, CAM, SP-CAM, GENESIS, and ECHAM` as five non-FOAM Hoffman et al. (2017) models, but `verify.py` has no ECHAM value (Hoffman et al. note that ECHAM is unstable at `100 mbar` $\mathrm{CO}_2$) and drew uniformly over `259–263 K`, set by the other four readings.

**Changes made:**
1. **Corrected the GCM ensemble description everywhere in `SOLUTION.md` and `verify.py`:**
   - Removed every claim of "5 non-FOAM Hoffman models" / "ECHAM at 100 mbar".
   - Explicitly stated throughout that Hoffman et al. (2017) Fig. 8 includes **four** stable non-FOAM GCMs at `100 mbar` (**LMDz, CAM, GENESIS, SP-CAM**), that **ECHAM is unstable at `100 mbar` $\mathrm{CO}_2$** (Hoffman et al. 2017 Fig. 9 caption; confirmed zero green dashed pixels in Fig. 8A) and is therefore excluded, that **FOAM** is tracked separately as the cloud-poor outlier, and that **Hu et al. (2011) CAM3** provides the interactive snow-covered 3D GCM calibration anchor.
2. **Corrected the eyeball misreading of Hoffman et al. (2017) Fig. 8A via calibrated pixel digitization:**
   - Extracting the raw embedded JPEG (`1660 × 860`) directly from `Hoffman et al. (2017)` Page 10 and calibrating the Panel A y-axis against the PDF vector ticks (`280, 250, 220, 190 K`; max tick residual `0.086 K`, verified against the `273.15 K` horizontal dashed freezing line at `273.11 K`) revealed that v1 had misread Fig. 8A by eye by `4–9 K` and inverted the model ordering:

| Hoffman (2017) Fig. 8A Model (uniform $\alpha=0.60$, `100 mbar`) | Old v1 Eyeball Value (`verify.py`) | New Pixel-Digitized Value (`verify.py`) | Verification Notes |
|---|---:|---:|---|
| **LMDz** (black dashed) | `263.0 K` *(warmest in v1)* | **`263.4 K`** *(coolest of 4)* | `246.0 K` at `0.1 mbar` |
| **CAM** (red dashed) | `262.0 K` | **`265.4 K`** (`-7.75°C`) | Matches Wu et al. (2021) `-7.7°C` / Wu & Liu (2024) `100 mbar` melt-pond onset |
| **GENESIS** (orange dashed) | `259.0 K` | **`267.1 K`** | `251.3 K` at `0.1 mbar` |
| **SP-CAM** (blue dashed) | `259.0 K` | **`267.6 K`** *(warmest of 4)* | Closest to `273.15 K` freezing line |
| **ECHAM** (green) | Listed in text; omitted in code | **Excluded** (`0` dashed pixels) | Unstable at `100 mbar` (Fig. 9 caption) |
| **FOAM** (cyan dashed, outlier) | `247.0 K` *(below 250 K tick!)* | **`255.8 K`** *(above 250 K tick)* | `7.6–11.8 K` colder than other 4 — matches Hoffman text *"7 to 11 K colder"* verbatim |
| **4-GCM non-FOAM MC draw** | `U(259.0, 263.0) K` | **`U(263.4, 267.6) K`** *(bare $\alpha=0.60$)* | Plus interactive snow baseline `U(254.5, 258.7) K` (`Hu CAM3 256.5 K` + 4-GCM cloud spread) |

   - Because Hoffman Fig. 8A prescribes uniform $\alpha = 0.60$ everywhere (no snow, no continents), its CAM temperature (`265.4 K`) is `8.9 K` warmer than Hu et al. (2011) CAM3 (`256.5 K`, interactive snow + bare ice + equatorial supercontinent). Separating the two physical baselines (`R1a-C1/C3` & `R2a/R2b-snow` anchored on Hu CAM3 + 4-GCM cloud spread vs. `R1b–R1d` & `R2a–R2c-bare` anchored on Hoffman Fig. 8A `263.4–267.6 K`) avoids double-counting snow removal when applying Yan et al. (2025) continental dust and shifts bare-ice C1 (`R1b`) from v1's `0.368 [0.306, 0.448] bar` to **`0.273 [0.223, 0.359] bar`**, while interactive clean snow (`R1a-C1`) is **`0.493 [0.369, 0.721] bar`** (and snow + Yan 2025 dust `R2a-snow` is **`0.314 [0.223, 0.460] bar`**, clean/dust ratio `1.57×`, matching Yan et al.'s `1.5–2.0×` with ice sheets).

---

## Additional Primary-Source & Bibliographic Corrections

- **Corrected author initials verified via Crossref:** `Yan, M., Yang, J., Li, D., Ji, W., & Yuan, S. (2025)` (Part 1) and `Yan, M., Yang, J., & Li, D. (2025)` (Part 2) [v1 wrote `X. Yan, ... X. Li`]; `Wu, J., Liu, Y., & Zhao, Z. (2021)` and `Wu, J., & Liu, Y. (2024)` [v1 wrote `Y. Wu, ... M. Zhao`].
- **Source list audit (`## Sources`):** Retained strictly the 25 primary sources directly downloaded/opened during this revision (full texts, SI, figures, and Crossref/PMC abstracts), removing all un-opened secondary citations from v1.
