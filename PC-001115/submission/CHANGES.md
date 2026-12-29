# Revision Summary for PC-001115 (Issue #11639)

This document lists each numbered reviewer request from Issue #11639 and the specific changes implemented in `SOLUTION.md` and `verify.py`, with old vs. new numbers.

---

## Reviewer Request 1 — Independence Claims, Leakage, and Zero-Fitted-Parameters Audit

> *"1. Please make the independence claims match the code: the Henry 1710 appm point is used to set gamma_IG and the two Yao EUROFER97 SINQ points are rows used to fit c_crit, so report the intergranular checks and any 'zero fitted parameters' or 'zero leakage' results with these points properly held out, counting only the genuinely independent cases."*

### Changes Made
1. **Removed all untrue `"0 fitted parameters"` and `"zero leakage"` descriptions on anchored/overlapping models:**
   - The previous `"0-PARAM Unified"` (`39.1°C` with `0p-RSS + f_burst=0.50`) and `"Unified (1p-FM + 0p-GB)"` (`35.0°C`) are no longer called "0-parameter" models; they are explicitly labeled **literature-anchored (zero DBTT-shift fitting)** models that use **1 external SINQ calibration datum** (Henry et al. 2008 EM10 `G1/G40`, $1710\ \mathrm{appm}, 1115\ \mathrm{MPa}$ setting $\gamma_{\rm IG} = 0.9564\ \mathrm{MPa/appm}$) and Odette's $\sigma_f^* = 2350\ \mathrm{MPa}$. Without the withdrawn $f_{\rm burst} = 0.50$, the literature-parameter FM Ch1 + Henry/Odette Ch2 model achieves **`34.6°C`** (`35.0°C` with 1p-FM Ch1).
   - Disclosed explicitly that substituting YO-2024's published $\gamma_{\rm IG} = 0.900\ \mathrm{MPa/appm}$ on the SINQ holdout fold is **not** zero-SINQ-leakage because OSTI 2483644 Report 26 Eq. (2) cites Henry et al. (2006, 2008) `[11–13]` SINQ data. That protocol (`36.9°C`) is now labeled **literature-$\gamma_{\rm IG}$ joint LOSO-CV**.
   - Added a **true zero-leakage end-to-end joint LOSO-CV** in Check 5 of `verify.py` that holds out each surrogate family from both Channel 1 and Channel 2 and fits $k_{\rm He}$, $\gamma_{\rm IG}$, and $c_{\rm crit}$ strictly on non-holdout data (zero Henry 2008 or YO-2024 $\gamma_{\rm IG}$ input).
2. **Separated genuinely independent external IG benchmarks from held-out overlapping SINQ cases:**
   - Audited the previous `5/5 independent` claim: only **2/5** (`Knitel 2018` `540 appm` and `Wakai 2004` `331 appm`, with the further audit finding that Wakai 2004 showed ductile necking RA `79% -> 70%` and true fracture-stress drop `2150 -> 1200 MPa`, not brittle elastic IG fracture) were external to the full fit, while **3/5** (`Henry 1710 appm`, `Yao E97 670/165°C`, `Yao E97 1370/305°C`) overlapped with $\gamma_{\rm IG}$ / $c_{\rm crit}$ calibration.
   - Replaced with two leak-free tables in Check 5 of `verify.py`:
     - **Set A — 4 genuinely external brittle-IG vs. cleavage-only benchmarks** (never used in Ch2 DBTT fitting or $\gamma_{\rm IG}$): `Knitel 2018` (`540 appm`, False), `Fission E97 78 dpa` (`23 appm`, False; Yao 2021 ref. `[21]`), `Jia & Dai 2006` (`1176 appm`, True; OSTI R26 Fig. 9b), `Jia & Dai 2006` (`1560 appm`, True; OSTI R26 Fig. 9c) → **4/4 PASS** under both full ($c_{\rm crit}=716$) and zero-SINQ-leakage ($c_{\rm crit}=713$) thresholds. (`Wakai 2004` is listed separately as a qualitative ductile fracture-stress note.)
     - **Set B — 3 previously overlapping SINQ cases evaluated strictly out-of-sample on the zero-SINQ-leakage fold** ($\hat{\gamma}_{\rm IG}^{\rm no-SINQ} = 0.768\ \mathrm{MPa/appm}, \hat{c}_{\rm crit}^{\rm no-SINQ} = 713\ \mathrm{appm}$ fitted exclusively on `Ni58_60 + B10_th + B10_fast`): `Yao 670/165°C` (`188`, False), `Yao 1370/305°C` (`1630`, True), and `Henry 1710/346°C` (`1971`, True; out-of-sample predicted $\hat{\sigma}_{\rm IG} = 1487\ \mathrm{MPa}$ vs. observed $1115\ \mathrm{MPa}$) → **3/3 PASS strictly held out**.

| Quantity | Old Submission | Revised Submission |
|---|---|---|
| Claimed "zero-leakage" joint LOSO-CV RMSE | `36.9°C` (used YO-2024 `0.90` citing Henry 2008 on SINQ fold) | **`46.3°C`** true zero-leakage (fits $k_{\rm He}, \gamma_{\rm IG}, c_{\rm crit}$ on training folds only); `36.9°C` relabeled literature-$\gamma_{\rm IG}$ LOSO |
| Genuinely external brittle-IG benchmarks | Claimed `5/5` (only 2 external; 1 ductile Wakai, 3 overlapping) | **`4/4`** genuinely external (Set A) + **`3/3`** strictly SINQ-held-out (Set B) + separate qualitative Wakai 2004 note |
| "0 fitted parameters" label | Used for Henry-anchored + simulated-$f_{\rm burst}$ model | **Withdrawn**; replaced by "literature-parameter / literature-anchored (zero DBTT fitting)" |

---

## Reviewer Request 2 — Actual Published Yamamoto–Odette 2024 $K_{Jc}(T)$ Model, Null Baselines, 76.5% Claim, and `He/dpa = 10` / `400°C` Comparison

> *"2. Please compare against the published Yamamoto-Odette 2024 model (KJc(T) with sigma*(T) and sigma_IG, OSTI 2483644) rather than the linear stand-in, whose RMSE (76.1 C) is worse than predicting the mean shift (64.4 C in-sample, 71.6 C leaving one surrogate group out), or withdraw the 76.5% improvement claim; also state how your He/dpa = 10 predictions and 400 C advantage differ from those already given in that report."*

### Changes Made
1. **Downloaded and read OSTI 2483644 Report 26 (`pp. 247–258`) and implemented the actual published $K_{Jc}(T)$ model in Check 4 of `verify.py`:**
   - Implemented static yield stress $\sigma_y(T; \Delta\sigma_y)$ ($\sigma_y(25^\circ\mathrm{C})=538\ \mathrm{MPa}, T_0=-103^\circ\mathrm{C}$), rising dislocation-confinement cleavage stress $\sigma^*(T;\Delta\sigma_y)$ (floor $2000\ \mathrm{MPa}$, Figs. 6a & 10a), intergranular stress $\sigma_{\rm IG}(\mathrm{He}) = 3000 - 0.9\,\mathrm{He}$ (Eq. 2), effective local fracture stress $\sigma_{\rm eff}^* = \min(\sigma^*, \sigma_{\rm IG})$, and SSY $K_{Jc}(T)$ solved for $K_{Jc}(T_0) = 100\ \mathrm{MPa}\sqrt{\mathrm{m}}$.
   - Verified directly against OSTI 2483644 Report 26: reproduces 13 published Fig. 9 & Fig. 11 curves ($-103$ to $+1075^\circ\mathrm{C}$) to `35.0°C` RMSE, reproduces the unirradiated ASTM E1921 Master Curve shape (`51.1 / 99.9 / 180.8` vs. `52.4 / 100.0 / 179.7 MPa√m`), and reproduces Report 26 Fig. 14 (`dpa @ ΔT_0 = 300°C`) as `4.9, 71.2, 95.0, 99.6 dpa` vs. published `~7, 69, 99, 107 dpa` at `300, 350, 400, 450°C`.
2. **Evaluated null mean-shift baselines and actual YO-2024 $K_{Jc}(T)$ head-to-head; withdrew the `76.5%` improvement claim:**
   - Null mean-shift baselines: `64.4°C` (in-sample), `71.6°C` (LOSO).
   - Actual reconstructed YO-2024 $K_{Jc}(T)$ on $N=11$: **`80.3°C`** overall (`70.4°C` on $N=8$ MC+CVN only). Notably, unlike the linear stand-in (`38.6°C` on `B10_fast`), real YO-2024 $K_{Jc}(T)$ **beats our model on `B10_fast`** (`20.2°C` vs. `34.5°C`, predicting `+36.1°C` on ARBOR2!) and scores `36.0°C` on `Ni58_60`, while failing on `B10_th` (`107.9°C`, missing SPICE 350/405°C) and `SINQ` (`102.1°C`).
   - **Withdrew the `76.5%` MSE reduction claim** and anchored our primary out-of-sample skill metric to the `71.6°C` LOSO mean-shift null: **`58.2%` MSE reduction** under true zero-leakage joint LOSO-CV (`46.3°C` vs. `71.6°C`; `73.4%` for literature-$\gamma_{\rm IG}$ LOSO `36.9°C`).
3. **Explicitly credited OSTI 2483644 Report 26 for the `400°C` advantage and quantified explicit `He/dpa = 10` differences (Table A and Check 6 Table 2):**
   - Credited Report 26 Fig. 14 (p. 257) for already establishing the `400°C` embrittlement advantage (`~7 -> 69 -> 99 -> 107 dpa` at `300 -> 350 -> 400 -> 450°C` for $\Delta T_0 = 300^\circ\mathrm{C}$; our model gives `13.5 -> 86.1 -> 117.3 -> 125.6 dpa`).
   - Documented the three sharp quantitative divergences at `He/dpa = 10`: (i) at $400\text{--}450^\circ\mathrm{C}$ and `20–60 dpa`, our zero-threshold unmasking model predicts `+95` to `+155°C` higher total $\Delta T_0$ than Report 26 (`75–146°C` vs. `-28` to `+42°C` at $400^\circ\mathrm{C}$); (ii) at $300\text{--}350^\circ\mathrm{C}$ and `60–100 dpa`, Report 26's constant-$\sigma_{\rm IG}$ Master Curve layover predicts `343` to `612°C` higher shifts (`734–1092°C` vs. our `391–480°C` at $300^\circ\mathrm{C}$; `717°C` vs. `338°C` at $350^\circ\mathrm{C}, 100\ \mathrm{dpa}$); (iii) our model therefore predicts a smaller relative $400^\circ\mathrm{C}$ advantage (`2.7×` vs. `>15×` at `60 dpa`) and an opposite sign for $\partial(\Delta T_0^{\rm He})/\partial T_{\rm irr}$ below `80 dpa`.

| Comparison Metric | Old Submission | Revised Submission |
|---|---|---|
| YO-2024 Ch2 benchmark ($N=11$) | Linear stand-in `76.1°C` / `84.0°C` | Actual reconstructed R26 $K_{Jc}(T)$ **`80.3°C`** (`70.4°C` MC+CVN); beats ours on `B10_fast` (`20.2` vs. `34.5°C`) |
| Null mean-shift baseline | Omitted | **`64.4°C`** (in-sample) / **`71.6°C`** (LOSO) reported explicitly |
| Headline Ch2 MSE reduction | `76.5%` vs. linear stand-in | **Withdrawn**; **`58.2%`** true zero-leakage LOSO MSE reduction vs. `71.6°C` LOSO mean |
| `400°C` operational advantage | Framed as novel operational paradox | Explicitly credited to **OSTI 2483644 R26 Fig. 14**; quantified all three `He/dpa = 10` divergences in Table A |

---

## Reviewer Request 3 — Fast-Boron ARBOR Discrepancy, Inert $f_B^{\rm GB}$, and Dethloff's Simulated `3.7 nm` Bubble Size

> *"3. Please either show that the model reproduces the fast-boron data or narrow the claim of reconciling all surrogates and of validated fusion bounds: it predicts ARBOR shifts of about 2 and 5 C against your paired values of 26 and 48 C, the boron partitioning fraction f_B has no effect on any transition-shift prediction, and the 3.7 nm bubble size behind f_burst is a simulated value in Dethloff's thesis, not a measurement."*

### Changes Made
1. **Narrowed claim and explicitly documented the unresolved fast-boron ARBOR failure:**
   - Demoted `## Claim` from `improvement of the published record` to **`partial result`**.
   - Replaced *"reconciling all five surrogates"* with **partial reconciliation of 4 of 5 surrogate families** (explicitly excluding fast-boron ARBOR1/2, where our model predicts **`+2.4°C` and `+4.8°C`** vs. paired **`+26.0°C` and `+48.0°C`**, and `+5.1 / +8.2 MPa` hardening vs. `+31.6 / +55.2 MPa` or primary KIT 7596 `+34.2 MPa @ 350°C`).
   - Verified in Check 3 that switching to mixed/linear superposition ($\lambda > 0$) cannot salvage ARBOR without severely degrading global Ch1 LOSO RMSE (`59.4 -> 109.0 MPa`) and breaking the ORNL FY22 test-temperature inversion, and noted that real YO-2024 $K_{Jc}(T)$ captures ARBOR2 (`+36.1°C`) via high-$T_0$ $\sigma^*(T)$ synergy.
   - Replaced *"validated fusion-spectrum bounds"* with **model-conditional 14 MeV fusion bounds** throughout, explicitly highlighting both the ARBOR underprediction and the high-dose YO-2024 layover divergence as unresolved structural uncertainties.
2. **Corrected the stereological bug in Theorem 2(b) and audited $f_B^{\rm GB}$ sensitivity explicitly:**
   - Identified why $f_B^{\rm GB}$ had zero effect previously: Theorem 2(b) used $S_v = 6/d_{\rm PAG}$ (double-counting shared grain boundaries) instead of $S_v^{\rm GB} = 3/d_{\rm PAG}$, yielding crossover $12 R_\alpha = 28.8\ \mu\mathrm{m} > d_{\rm PAG} = 21.4\ \mu\mathrm{m}$ for every $^{10}\mathrm{B}$ row in `EMBRITTLEMENT_DATA`.
   - Corrected Theorem 2(b) to $S_v^{\rm GB} = 3/d_{\rm PAG} \Rightarrow \chi_{\rm seg} = (1-f_B^{\rm GB}) + f_B^{\rm GB}\max(1, d_{\rm PAG}/(6 R_\alpha))$ with crossover $6 R_\alpha = 14.4\ \mu\mathrm{m}$. Verified in Check 5 that $f_B^{\rm GB} \in \{0, 0.25, 0.50, 1.00\}$ now actively varies `SPICE_250` (`92.8 -> 94.5 -> 96.2 -> 99.6°C`) and `c_crit` (`716 -> 840 -> 964 -> 1212 appm`), but worsens both in-sample (`34.4 -> 50.3°C`) and zero-leakage LOSO RMSE (`46.3 -> 128.4°C`) while leaving ARBOR2 at `4.8°C`. Consistent with Dethloff (2012, Sec. 3.4.3.1) AES/EFTEM observations of matrix boron distribution, our primary model fixes $f_B^{\rm GB} = 0$ and removes the previously inert `b_fB` uniform draw from the bootstrap.
3. **Corrected attribution of Dethloff's `3.7 nm` value and removed `f_burst = 0.50` completely:**
   - Audited Dethloff (2012, Abstract p. iii; Sec. 6.2 p. 90; Sec. 7.2.2 p. 119; Fig. 3.13 p. 53): confirmed `3.7 nm` (ADS2) and `4.6 nm` (ADS3) are **simulated** SPICE peak diameters (no quantitative SPICE TEM bubble distribution existed), while quantitative ARBOR1 ADS3 TEM measurements yielded a count-weighted mean diameter of **`1.32 nm`** (vs. simulated `7.9 nm`).
   - Set **`f_burst = 1.0` everywhere** (`0p-RSS` Ch1 RMSE changes from `57.2 MPa` with `f_burst=0.50` to **`60.0 MPa`** with `f_burst=1.0`, while literature-parameter `Orowan-FM` achieves **`57.4 MPa`** and `1p-FM` stays **`57.0 MPa` in-sample / `59.4 MPa` LOSO-CV**). Added an explicit sensitivity table in Check 3 across measured TEM diameters $d_b \in \{1.32, 1.60, 1.80, 2.10\}\ \mathrm{nm}$.

| Issue in Request 3 | Old Submission | Revised Submission |
|---|---|---|
| Fast-boron ARBOR1/2 | Claimed full reconciliation of all 5 surrogates (`+2.4 / +4.8°C` vs. `+26 / +48°C` hidden) | Explicitly reported as **unresolved discrepancy**; claim narrowed to **`partial result`** and **model-conditional** bounds |
| Boron partitioning $f_B^{\rm GB}$ | Inert on all 11 rows due to $12 R_\alpha = 28.8 > 21.4\ \mu\mathrm{m}$; sampled as dummy in bootstrap | Corrected to $6 R_\alpha = 14.4\ \mu\mathrm{m}$; $f_B^{\rm GB}$ sensitivity audited (shows $f_B^{\rm GB} > 0$ degrades LOSO `46.3 -> 128.4°C`); primary model sets $f_B^{\rm GB} = 0$, dummy removed |
| Dethloff `3.7 nm` & `f_burst` | Misattributed as TEM measurement; used `f_burst = 0.50` in 0p-RSS (`57.2 MPa`) | Corrected as **simulated** ADS2 peak; `f_burst = 1.0` everywhere (`60.0 MPa` lit-RSS, `57.4 MPa` lit-FM); measured $d_b \in [1.32, 2.10]\ \mathrm{nm}$ sensitivity audited |
| Bootstrap posterior (`k_He`, `c_crit`) | `13.18 [12.29, 14.25]`, `743 [592, 969]` (with inert `b_fB` RNG draw) | **`13.19 [12.20, 14.11]`**, **`728 [573, 982]`** (clean RNG without inert `b_fB`) |
