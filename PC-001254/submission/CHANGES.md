# Revision Log for PC-1254 (Issue #12702)

This document details how each of the three numbered reviewer requests on [issue #12702](https://github.com/OpenRSI-Foundation/physics-commons/issues/12702) (`needs-changes`, 2026-12-29) has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Traceable regional derivations vs. literature-informed synthesis, Siberian prior sensitivity, pathway dependence, and dropping model-rejection significance levels

> *Reviewer request:* "Please either derive the annual total's regional values and spreads by traceable calculations from data or relabel it as a literature-informed synthesis and drop the model-rejection significance levels: five of the seven are typed into verify.py, moving the Siberian prior median from 11.0 to 2.8 or 22.7 Tg/yr moves the total from 24.6 to 18.9 or 28.6 Tg/yr, and the two pathways are not independent because both use the same WRF-Chem operator and the Alert, CampCentury, Zeppelin and Villum values."

**Actions taken (both relabeled honestly AND replaced all hard-coded regional numbers with traceable calculations):**
1. **Relabeled honestly as a literature-informed semi-empirical synthesis** with three explicit epistemic tiers (`Tier 1`: locally validated FLEXDUST Iceland; `Tier 2`: operator-scaled Canada and bottom-up area $\times$ measured-flux $\times$ days Alaska/Yukon; `Tier 3`: literature-bounded Greenland, Svalbard, Fennoscandia, and prior-dominated Northern Eurasia/Siberia).
2. **Eliminated all five typed regional medians/spreads in `verify.py`**, computing every region directly from primary opened data/brackets:
   - *Iceland:* Old `4.60` ($\sigma_{\ln}=0.35$, typed) $\to$ New **`4.30` [68%: `2.93–6.32`] ($\sigma_{\ln}=0.385$)** computed directly from Groot Zwaaftink et al. (2017) 27-yr mean (`4.3 ± 0.8`), station calibration ratios (`12.7/11.7` Stórhöfði omni to `21/28` Raufarfell), and 2012 $0.2^\circ$/$1^\circ$ spread (`5.1/2.9`).
   - *Alaska & St. Elias/Yukon:* Old `1.20` ($\sigma_{\ln}=0.58$, typed) $\to$ New **`1.22` [68%: `0.65–2.29`] ($\sigma_{\ln}=0.633$)** computed directly in `verify.py` from `A` (`3,000–6,000 km^2`, anchored by Copper River Delta `2,800 km^2`) $\times$ observed Bellamy DV tower flux converted via Kok (2011) (`5,920 * 1.37038 = 8,113 kg km^-2 d^-1` $\text{PM}_{20}$eq) $\times$ `Nd` (`25–50 d yr^-1`).
   - *Greenland:* Old `1.40` ($\sigma_{\ln}=0.65$, typed) $\to$ New **`0.71` [68%: `0.28–1.79`] ($\sigma_{\ln}=0.920$)** computed directly as the 90% log-bracket between `WRF-NEW` (`0.157 Tg/yr`, acknowledged coarse-grid underestimate) and `CAM-ATRAS` $\text{PM}_{20}$eq (`3.242 Tg/yr`).
   - *Svalbard:* Old `0.08` ($\sigma_{\ln}=0.70$, typed) $\to$ New **`0.09` [68%: `0.04–0.23`] ($\sigma_{\ln}=0.922$)** computed directly as the 90% log-bracket between bare-soil floor (`0.020 Tg/yr`) and Ren/Matsui's $>10\times$ cap on `CAM-ATRAS` (`4.159 / 10 = 0.416 Tg/yr`).
   - *Fennoscandia:* Old `0.15` ($\sigma_{\ln}=0.70$, typed) $\to$ New **`0.14` [68%: `0.07–0.29`] ($\sigma_{\ln}=0.700$)** computed as $\sqrt{0.105 \times 0.194}$ from `WRF-NEW` and `UKESM1 N512`.
   - *Canada ($>60^\circ\text{N}$):* Recomputed under unified regional masks (`WRF-NEW` Canada `9.323 Tg/yr`): **`4.88` [68%: `3.07–7.76`] ($\sigma_{\ln}=0.464$)**, explicitly flagged as conditioned on the single `WRF-Chem-Polar` operator.
   - *Non-Siberian 6-region subtotal:* Old `13.30 [9.39–18.97]` $\to$ New **`12.47 [8.67–18.06]` (95%: `6.10–25.90`) $\text{Tg yr}^{-1}$ $\text{PM}_{20}$**.
3. **Explicit Siberian prior-sensitivity sweep added in both `SOLUTION.md` and `verify.py`:**
   - Old single number: `24.58 [17.03–36.10]` (95%: `12.06–53.68`) using typed Siberian prior `11.0` ($\sigma=0.80$).
   - New full sweep (all including $\sigma_{\ln,\text{sys}}=0.25$):
     - Low prior (`UKESM1` `2.80`, $\sigma=0.80$): Siberia `4.73` $\to$ total **`18.01 [12.47–26.30]`** (95%: `8.79–38.58`).
     - Flat log-prior (Zeppelin + Villum only): Siberia `8.89` $\to$ total **`22.63 [14.66–37.25]`** (95%: `9.90–67.80`).
     - Reference wide prior (3-model geometric mean `10.70`, $\sigma=1.05$): Siberia `9.99` $\to$ total **`23.42 [15.81–35.57]`** (95%: `10.92–55.49`; $\text{PM}_{10}$: `17.1 [11.5–26.0]`; Siberian statistical variance share `84.2%`).
     - Reference narrower prior (`10.70`, $\sigma=0.80$): Siberia `10.25` $\to$ total **`23.59 [16.19–34.93]`**.
     - Prior-only (no WRF downwind update, `10.70`, $\sigma=1.05$): total **`24.68 [15.08–46.38]`** (95%: `9.95–103.69`).
     - High prior (`WRF-NEW` `22.65`, $\sigma=0.80$): Siberia `14.34` $\to$ total **`27.76 [18.73–42.01]`** (95%: `13.00–64.85`).
   - Full data-updated prior-sensitivity envelope reported prominently: median **`18.0–27.8 Tg yr^-1`**, 68% envelope **`12.5–42.0 Tg yr^-1`** $\text{PM}_{20}$.
4. **Dropped fake independence between Pathways A and B:** Removed the "two independent pathways agreeing within $0.32\sigma$" claim. The 6-site WRF-Chem-Polar uniform scaling (`21.6 [14.3–32.4] Tg/yr`; 7-site incl. GRIP `21.5`) is now explicitly labeled a **dependent single-model check** sharing the same WRF-Chem-Polar operator and Alert, CampCentury, Zeppelin, and Villum observations.
5. **Dropped all formal model-rejection significance levels (`z`, `p`, `χ²`, `σ`):** Removed old Level-1 `z`/`p` rejections (`-20.5σ`, `-2.13σ`, `+2.31σ`, `+3.63σ`, `+5.45σ`) and Level-2 regional $\chi^2$ rejections (`UKESM1 N512` `9.5σ`/`p=2.77e-21`, `CAM-ATRAS` `14.5σ`/`p=1.39e-47`, `WRF-NEW` `3.8σ`/`p=1.29e-4`). Replaced with direct comparison against the synthesis intervals/prior-sensitivity envelope, direct Marelle et al. (2026) station obs/model ratios, and unified-mask regional totals.

---

## Request 2: Withdraw or properly test inundation gating and sub-grid wind timing claims via one-change-at-a-time ablations and shared/held-out parameters

> *Reviewer request:* "Please withdraw or properly test the claim that inundation gating is essential and that sub-grid wind alone cannot fix the timing: gates are set separately per site and scored on the same months, the control also changes freeze month and wind amplitude, and at Alert setting only alpha_inund to 0 still gives r12 = 0.77, while removing both the inundation gate and the snow window (keeping the Alert wind settings) gives r12 = 0.69 and warm-season r = 0.90 (one-change-at-a-time ablations with shared or held-out parameters would settle this)."

**Actions taken (withdrew the overclaimed universal inundation-necessity assertion AND implemented full one-change-at-a-time, fixed-shared, and LOSO tests in `verify.py` Suite 5):**
1. **Reproduced the reviewer's one-change-at-a-time ablations** on the previous site-tuned Alert and Villum models:
   - *Alert:* Full (`r12=+0.873, r_MJJASO=+0.903, RMSE=0.51`) $\to$ Drop ONLY inundation (`alpha_inund=0`): **`r12=+0.772, r_MJJASO=+0.783, RMSE=0.67`** $\to$ Drop inundation + snow (keeping Alert wind settings): **`r12=+0.685, r_MJJASO=+0.895, RMSE=0.76`** $\to$ Drop ONLY late freeze (`m_freeze: 10.5->9.0`): **`r12=+0.299, r_MJJASO=+0.030, RMSE=1.10`** (proving the previous confounded control's `r12=-0.138, r_MJJASO=-0.854` resulted from simultaneously changing `m_freeze` and `delta_u`).
   - *Villum:* Full (`r12=+0.931, r_MJJASO=+0.927, RMSE=0.063`) $\to$ Drop ONLY inundation (`alpha_inund=0`): **`r12=+0.923, r_MJJASO=+0.927, RMSE=0.066`** (virtually unchanged).
2. **Added fixed shared-parameter ablations (zero per-site gate tuning)** across Alert, Villum, and Zeppelin: Snow+Wind without inundation (`mean nRMSE = 0.522`; Alert `+0.55`, Villum `+0.87`, Zeppelin `+0.17`) nearly matches Full 3-Gate (`0.510`; Alert `+0.68`, Villum `+0.82`, Zeppelin `+0.16`), with inundation helping Alert only at the expense of Villum.
3. **Added shared-parameter joint optimization and leave-one-site-out (LOSO) cross-validation** across both 2-site `(Alert, Villum)` and 3-site `(Alert, Villum, Zeppelin_med)`:
   - *2-site LOSO mean nRMSE / r12:* `V0` LLD-only `0.792 / -0.013`; **`V2` Wind-only (`k=2`) `0.571 / +0.513`**; **`V1` Snow-only (`k=2`) `0.584 / +0.477`**; `V4` Snow+Inund (`k=4`) `0.649 / +0.351`; `V3` Snow+Wind (`k=4`) `0.652 / +0.344`; `V5` Full 3-Gate (`k=6`) **`0.662 / +0.319`**.
   - *3-site LOSO mean nRMSE / r12:* `V0` `0.749 / +0.049`; **`V1` Snow-only `0.609 / +0.360`**; **`V2` Wind-only `0.611 / +0.330`**; `V4` `0.653 / +0.268`; `V3` `0.655 / +0.265`; `V5` **`0.664 / +0.241`**.
4. **Withdrew the unsupported claim:** Explicitly withdrew the previous claim that meltwater-inundation gating is universally essential and that seasonal wind/snow-window changes cannot fix Alert/Villum timing; clarified that while midsummer inundation is documented locally at non-diverted proglacial floodplains (Kangerlussuaq, Copper River), high-Arctic receptor climatologies alone do not separate inundation gating from autumn freeze-up timing and wind seasonality and favor simpler non-inundation models out-of-sample.
5. **Additional self-audit improvement (UKESM1 sub-grid PDF):** Replaced the previous "zero-free-parameter `(0.28, 0.29, -0.3)`" label with a transparent sensitivity table spanning directly measured positive-land N512-within-N96 spatial CVs (`0.142, 0.148, -0.055` $\to$ `5.76 Tg`, `45.9%`), representative spatial+temporal CVs (`0.28, 0.29` $\to$ `8.99–9.74 Tg`, `71.6–77.5%`), and all-land coastal/ice heterogeneity (`0.318, 0.325` $\to$ `10.28 Tg`, `81.9%`).

---

## Request 3: Correct mislabeled St. Elias "observed" values (Bellamy et al. 2026 Table 6)

> *Reviewer request:* "Please correct the St. Elias values described as observed: 449, 156 and 261 t/d are the WRF-Chem simulated totals in Bellamy et al. (2026) Table 6 divided by the 12, 16 and 19 simulated days, so matching them (with gate parameters calibrated to that table) is not observational validation and they cannot by themselves show an observed midsummer drop or its cause."

**Actions taken:**
1. **Corrected the mislabeling and removed the circular calibration test:** Explicitly identified `449.35`, `155.67`, and `260.68 t d^-1` as **WRF-Chem v4.6.0 simulated domain-d01 totals** (`5,392.2 t / 12 d`, `2,490.7 t / 16 d`, `4,953.0 t / 19 d`) from Bellamy et al. (2026) Table 6 across three short runs in different years (2019, 2021, 2022), and completely removed the old calibrated `obs=[1.0, 0.35, 0.58] vs Three-Gate=[1.0, 0.35, 0.70]` "validation" check from `SOLUTION.md` and `verify.py`.
2. **Extracted and embedded the actual Bellamy et al. (2026) ground observations (`Fd_2019.csv`, `Fd_2021.csv`):**
   - Directly integrating the measured Down-Valley (DV) tower vertical dust flux ($0.25\text{–}9.81\;\mu\text{m}$) inside `verify.py` shows that **measured** flux was **$48.1\%$ higher** in `s02` (18 Jun–3 Jul 2021: **`6,877.5 kg km^-2 d^-1`**, $0.11004\;\text{kg m}^{-2}$) than in `s01` (May 2019: **`4,643.8 kg km^-2 d^-1`**, $0.05573\;\text{kg m}^{-2}$; combined 28-day total `0.16577 kg m^-2` = `5,920.2 kg km^-2 d^-1`, reproducing Bellamy et al.'s `0.166 kg m^-2` and `5.9e3 kg km^-2 d^-1`).
   - Noted that WRF-Chem at the DV grid cell simulated only $\sim 4\%$ of the measured flux ($6.2\times 10^{-3}$ vs. $0.166\;\text{kg m}^{-2}$) and suppressed fine-sand emission via overestimated soil moisture (`+16%` $u_{*t}$ penalty in `s02` vs. `+11%` in `s01`).
3. **Corrected the physical interpretation of post-2016 A'äy Chù seasonality using Huck et al. (2023):** Cited Huck, Bryant, & King (2023, *ACP*, 23, 6299–6318), which documented directly from cameras and AERONET at Kluane Lake that following the June 2016 Kaskawulsh river diversion the incised A'äy Chù delta **no longer experiences midsummer meltwater inundation** and peaked in **June** (26 and 20 AERONET DEDs in June 2018 and 2019), contrasting with non-diverted proglacial floodplains (West Greenland/Kangerlussuaq and Copper River, Alaska).
4. **Additional citation accuracy fixes:** Corrected Ashpole et al. (2026) 3rd author from "Baddock, M." to **Boys, B.** (`ACP, 26, 5653–5677`), corrected Bellamy et al. (2026) end page from `12640` to `12639`, added directly opened Huck, Bryant, & King (2023), and removed secondary unopened entries from `## Sources`.
