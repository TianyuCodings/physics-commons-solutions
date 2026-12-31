# Revision Log for PC-005191 (Issue #14979, Revision 1)

This document records how every numbered reviewer request on Issue #14979 has been addressed in `SOLUTION.md` and `verify.py`, including exact old-vs.-new numerical changes.

---

## Reviewer Request 1

> **1. Please withdraw the 'non-monotonic three-regime law' and the Labrador sign reversal (Result item 1, Theorem 2), or support them by comparing the same quantity under the same forcing against a parameterized run. At present a salinity-derived freshwater anomaly from coupled EC-Earth3P-VHR is set against POP passive dye, your own table places 1/12° in the 'IIb/III transition', and the resolution function R in Eq. 8 is only described qualitatively, so it does not prove a sign change.**

### Changes Made
1. **Complete withdrawal of the unsupported claims:**
   - Removed the `'non-monotonic three-regime law'`, the `'Labrador sign reversal'`, **Theorem 2** (Eqs. 7–8 and qualitative $\mathcal{R}(\Delta x/L_d)$), and `verify_theorem_2()` from `SOLUTION.md` and `verify.py`.
   - Retained **Theorem 1** (Exact First-Variation Thermal-Wind Scale-Depth Kernel $K(z; H_0, D)$ and Corollaries 1–2) as the sole proved mathematical theorem (`verify.py` Part 1).
2. **Strict separation by physical quantity and experimental pairing in `## Result` item 1:**
   - **Matched passive dye ($1/10^\circ$ no-GM vs. $1^\circ$+GM, identical SSP5-8.5 + CESM2-CISM2 forcing):** HR-POP vs. LR-POP 3D passive dye inventory (`Zenodo 20355645`), showing $-12\%$ to $-29\%$ less tracer in deep convection interiors (`>1500 m`), $-12.6\%$ in SPG, $+11.1\%$ Labrador shelf/deep ratio, and $+23.0\%$ higher Martin–Biastoch STG/SPG ratio (`1.645` vs. `1.337`).
   - **Standalone coupled salinity-derived $\Delta\mathrm{FWC}$ ($1/12^\circ$, no coarse twin):** EC-Earth3P-VHR 3-member anomaly budget (`Zenodo 15499526`) is presented strictly as a standalone coupled salinity anomaly budget; we removed the cross-quantity comparison ("already $2.0\times$ HR-POP's share and $1.4\times$ LR-POP's share") and explicitly state that it does not prove a resolution sign reversal.
   - **Matched coupled uniform-hosing $\Delta\mathrm{SSS}$ (`u03-hos`):** NAHosMIP HadGEM3-MM/LL (`1.84×`) and MPI-HR/LR (`1.95×`) Labrador surface freshening is presented strictly as coupled salinity-advection amplification rather than passive routing.
   - **Open gap stated explicitly:** Because no matched same-quantity, same-forcing simulation compares $\le 1/20^\circ$ against a GM-parameterized coarse twin in open archives, whether passive Labrador penetration at $\le 1/20^\circ$ exceeds a GM baseline is explicitly left open (`## Result` item 1, `## Which open part`).

---

## Reviewer Request 2

> **2. Please add the basin polygon and depth definitions and the code that computes the basin numbers from the Zenodo files (`verify.py` only checks values typed into it), and correct the low-resolution file names to `dye_LR_ann_2170.nc` and `dye_LR-nyf_ann_2170.nc`.**

### Changes Made
1. **Corrected low-resolution POP dye filenames everywhere:**
   - Replaced erroneous `dye_LR_ann_0289.nc` and `dye_LR_nyf_ann_0289.nc` with the exact Zenodo `20355645` filenames `dye_snapshots/dye_LR_ann_2170.nc` and `dye_snapshots/dye_LR-nyf_ann_2170.nc` (alongside `dye_snapshots/dye_HR_ann_0289.nc`) throughout `SOLUTION.md`, `verify.py` (`ZENODO_FILES`, docstrings, stdout), and `CHANGES.md`.
2. **Added explicit harmonized basin polygon, depth, bathymetry, and area definitions:**
   - Added `## Derivation` Section B with an explicit vertex table for all 13 harmonized `(lon_degE, lat_degN)` polygons (`BASIN_POLYGONS`), exact depth intervals (`0–200 m`, `200–1200 m`, `>1200 m` with partial-cell overlap weights), the `1500 m` shelf/deep isobath threshold (plus an `800 m` Labrador sensitivity check `Labrador_deep800`), wet-cell mask rules, and area metric definitions. Open-basin areas agree across HR-POP, LR-POP, and EC-Earth3P-VHR to within `0.2–1.2%` (with `BaffinBay` `11.2%` smaller on VHR's `78°W` `so` cutout).
3. **Added complete basin-integration code and live native-grid + raw-NetCDF verification in `verify.py`:**
   - Implemented the full geometric and integration engine directly in `verify.py`: `points_in_polygon`, `depth_overlap_weights`, `spherical_cell_area`, `regular_latlon_cell_area`, `summarize_pop_2d`, `summarize_nahosmip_na`, plus full raw-NetCDF extractors `compute_pop_from_nc`, `compute_vhr_from_nc`, and `compute_nahosmip_from_nc`.
   - **Live offline native-grid execution (Part 2):** Embedded the native compressed North Atlantic grid arrays for LR-POP (`10,751` wet cells from `dye_LR_ann_2170.nc`, `dye_LR-nyf_ann_2170.nc`, `grid_gx1v6.nc`, `in_depths.40.dat`, `MLD_March_LR-POP_*.nc`) and NAHosMIP (`5 models × 68 × 107` native `1°×1°` MLD & SSS arrays from `Zenodo 7643437`), so running bare `python3 verify.py` offline actually executes the polygon, bathymetry, and area integrator live (`0.00e+00` discrepancy against raw NetCDF; wall time `0.91 s`, stdlib + `numpy` + `scipy` only).
   - **Optional raw-NetCDF CLI cross-check (Part 6):** Running `verify.py --pop-dir <20355645> --vhr-dir <15499526> --nahosmip-dir <7643437>` re-extracts and cross-checks the primary 3D HR/LR/NYF POP dye tables, POP March MLD, OSNAP/GSR gateways, 3-member VHR FWC/SSS/MLD/$V_{>500}^{\mathrm{ex}}$/AMOC, and 5-model NAHosMIP MLD/SSS/yr 91–100 AMOC directly from raw Zenodo NetCDF files (tested end-to-end with `-W error`, exit code 0 in `41.3 s`).
4. **Fixed POP 62/60-level `KMT` vs. 42/40-level bathymetry bug discovered during raw-NetCDF audit:**
   - In the previous submission, indexing 42/40-level POP2$\alpha$ depths (`in_depths.42.dat`, `in_depths.40.dat`) with 62/60-level CESM1 `KMT` indices (`grid_tx0.1v2.nc`, `grid_gx1v6.nc`, where level 23 is `259.2 m` vs. `1501.2 m`) misclassified the `259–1500 m` continental slope as "deep interior (`>1500 m`)" and dropped 662 wet LR coastal cells (`440.5 km^3` dye). Using native `HMXL_Ref > 0` wet masks and native 42/40-level bottom depths `ht` fixes all shelf/deep splits and global LR inventories cleanly (see Old vs. New Numbers table below).

---

## Reviewer Request 3

> **3. Please revise Result item 2: the forced FOCI pair in your own table (`-4.6` vs `-4.9 Sv`) and Mehling & Dijkstra's finding of similar weakening at high and low resolution do not support stronger weakening in nearly all pairs with one coupled exception. Please also credit, rather than present as new, the OSNAP-East and Nordic mixed-layer differences to Mehling & Dijkstra and the resolution explanation of the conflict with Böning et al. to Martin & Biastoch (Sect. 3.2).**

### Changes Made
1. **Revised `## Result` item 2 to reflect mixed sign and near-parity at large scales ($26.5^\circ\mathrm{N}$ / depth space):**
   - Withdrew the claim of "stronger AMOC weakening in nearly all paired comparisons (except coupled FOCI yr 43–62)".
   - Explicitly report every matched pair honestly in both `## Result` item 2 and `verify.py` Part 5:
     - **Forced FOCI ($1/10^\circ$ vs. $1/2^\circ$+GM):** `-4.6` vs. `-4.9 Sv` (`0.94×`, HR slightly *weaker*).
     - **Coupled FOCI ($1/10^\circ$ vs. $1/2^\circ$+GM):** `-1.5` vs. `-1.8 Sv` yr 43–62 (`0.83×`); `-2.3` vs. `-1.5 Sv` yr 51–100 (`1.53×`), within decadal variability (Martin & Biastoch conclude no significant eddy impact on large-scale AMOC magnitude).
     - **Forced POP SSP5-8.5 ($1/10^\circ$ vs. $1^\circ$+GM, $26.5^\circ\mathrm{N}$):** `-0.587` vs. `-0.529 Sv` (published `-0.6±0.2` vs. `-0.5±0.1 Sv`), explicitly stated as **similar weakening at high and low resolution** (Mehling & Dijkstra 2026); NYF `0.1 Sv` `-2.972` vs. `-2.517 Sv` (`1.18×`).
     - **Coupled MPI-ESM1-2 (`g01-hos`):** `-3.33` (`-20.1%`) vs. `-2.94 Sv` (`-14.8%`) at yr 41–50; `-2.69` (`-16.3%`) vs. `-2.21 Sv` (`-11.1%`) at yr 91–100, with Jackson et al.'s (2023, Sect. 3.1) explicit caveat that MPI-HR and MPI-LR have similar subpolar grid spacing.
     - **Coupled HadGEM3 (`g01-hos`):** the one matched pair with strong $26.5^\circ\mathrm{N}$ amplification (`-7.09` vs. `-3.08 Sv`, `2.30×`), linked to its large baseline Labrador convection contrast (`10.2×` $V_{>500}^{\mathrm{ex}}$, `4.35×` $V_{\mathrm{MLD}>500}$), paired with Jackson et al.'s (2023, Sect. 4.1.2 & 4.3) finding that $1^\circ$ CESM2 weakens even more than $0.25^\circ$ HadGEM3-MM.
2. **Explicit credit to prior authors (in `## Result`, `## Derivation`, and `## Comparison with known results`):**
   - Credited the POP **OSNAP-East** overturning contrast and **Nordic Seas March mixed-layer shoaling** contrast directly to **Mehling & Dijkstra (2026, Sect. 3.1 & 3.3, Figs. 3 & S4)** rather than presenting them as new findings.
   - Credited the resolution-and-GM explanation of the apparent conflict with Böning et al. (2016) directly to **Martin & Biastoch (2023, Sect. 3.2 & 4.2)**.
   - Rebuilt `## Comparison with known results` with side-by-side columns **Credited Published Results** vs. **Newly Computed / Proved Here**, and pruned `## Sources` strictly to the 10 sources actually opened and inspected (removing 6 unopened references from Issue #14979).

---

## Summary of Old vs. New Numerical Values

All changes below reflect (a) fixing the POP 62/60-level `KMT` vs. 42/40-level bathymetry mismatch and wet coastal mask, (b) harmonizing all basin polygons across HR-POP, LR-POP, EC-Earth3P-VHR, and NAHosMIP, (c) standardizing NAHosMIP `u03-hos` $\Delta\mathrm{SSS}$ consistently to `y41–50 minus y1–10` across all 5 models and reporting both $V_{>500}^{\mathrm{ex}}$ and $V_{\mathrm{MLD}>500}$, and (d) evaluating POP $26.5^\circ\mathrm{N}$ AMOC consistently across SSP5-8.5 and NYF directly from raw NetCDF.

| Quantity | Old Value (Issue #14979) | New Value (Revision 1) | Cause of Change |
|---|---:|---:|---|
| POP LR global dye (`dye_LR_ann_2170.nc`) | `72,108 km^3` | `73,031.6 km^3` | Native `HMXL_Ref > 0` wet mask recovers 662 wet coastal cells dropped by 60-level `KMT==0` |
| POP LR-NYF global dye (`dye_LR-nyf_ann_2170.nc`) | `64,516 km^3` | `65,148.6 km^3` | Same native wet-mask fix |
| POP `Labrador_deep1500` dye (HR vs. LR) | `2.28%` vs. `3.19%` (`-28.6%`) | `1.99%` vs. `2.78%` (`-28.5%`) | Native 42/40-level `ht >= 1500 m` bathymetry + harmonized polygon |
| POP `Labrador_shelf1500` dye (HR vs. LR) | `0.81%` vs. `0.76%` (`+6.2%`; shelf/deep `+48.8%`) | `1.69%` vs. `2.13%` (`-20.5%`; shelf/deep `+11.1%`: `0.850` vs. `0.765`) | Native 42/40-level bathymetry restores the `259–1500 m` slope to `<1500 m` shelf |
| POP `Labrador_deep800` sensitivity check | *not computed* | `2.23%` vs. `3.27%` (`-31.9%`) | Added explicit `800 m` isobath sensitivity check |
| POP `Irminger_deep1500` dye (HR vs. LR) | `1.26%` vs. `1.59%` (`-20.4%`) | `1.00%` vs. `1.14%` (`-12.2%`; full `-17.9%`) | Native 42/40-level bathymetry + harmonized polygon |
| POP `Nordic_deep1500` dye (HR vs. LR) | `3.20%` vs. `4.13%` (`-22.6%`; `>1200 m` `5.8×`) | `2.05%` vs. `2.58%` (`-20.8%`; `>1200 m` `7.4×`: `0.293%` vs. `0.040%`) | Native 42/40-level bathymetry + harmonized polygon |
| POP `SPG_45N_GSR` / `SPNA_total` dye | `20.49%` vs. `23.68%` (`-13.5%`) / `-12.2%` | `20.00%` vs. `22.88%` (`-12.6%`) / `-11.7%` | Harmonized polygon + native LR wet mask |
| POP `MidAtlBight` / `STG_15N_45N` (`200–1200 m`) | `+53.3%` (`0–200 m` `+90.3%`) / `+9.0%` (`+48.5%`) | `+57.8%` (`0–200 m` `+78.8%`) / `+10.5%` (`+53.3%`) | Harmonized polygon + exact depth-overlap weights |
| POP Martin–Biastoch STG/SPG ratio (HR / LR / NYF) | `1.62` / `1.32` / `1.26` (`+23.1%`) | `1.645` / `1.337` / `1.279` (`+23.0%`) | Harmonized `MB_STG_15_42N` / `MB_SPG_42_66N` polygons |
| POP March MLD (`Lab_deep1500` / `Nordic_all`, HR vs. LR) | Lab `-18.2%` vs. `-24.0%`; Nordic `-10.4%` vs. `-0.5%` | Lab_deep1500 `-15.3%` vs. `-19.4%` (all `-14.9%` vs. `-20.2%`); Nordic `-10.6%` vs. `-0.7%` | Harmonized polygons + native wet mask (credited to Mehling & Dijkstra 2026) |
| POP $26.5^\circ\mathrm{N}$ warming damping (HR / LR) | `5.0×` / `5.6×` (using rounded `-3.0/-0.6`, `-2.8/-0.5`) | `5.06×` (`-2.972/-0.587`) / `5.11×` (`-2.705/-0.529`, LR-nyf) & `4.76×` (`-2.517/-0.529`, LR 0.1 Sv) | Exact unrounded raw-NetCDF $26.5^\circ\mathrm{N}$ values |
| VHR `SPG_50_GSR` / `Lab_deep1500` / `Irm_deep1500` $\Delta\mathrm{FWC}$ | `+6,098` (`27.9%`) / `+997` (`4.6%`) / `+355` (`1.6%`) | `+5,949` (`27.3%`) / `+1,015` (`4.7%`) / `+289` (`1.3%`) | Harmonized polygons + exact partial-cell depth overlap |
| VHR `Nordic_W` shelf trap / `Irminger` shelf/deep $\Delta\mathrm{SSS}$ | `71.6%` / `13.6×` (`-0.418/-0.031`) | `72.4%` / `13.0×` (`-0.362/-0.028`) | Harmonized polygons (`Nordic_W` extended to `30°W`) |
| VHR March MLD `Labrador_all` & $V_{>500}$ share | `-107.0±19.5 m` (`-31.9%`); $V_{>500}^{\mathrm{ex}}$ `94.2%` | `-100.7±17.4 m` (`-31.8%`); $V_{>500}^{\mathrm{ex}}$ `94.3%`, $V_{\mathrm{MLD}>500}$ `88.9%` | Harmonized polygon + added total $V_{\mathrm{MLD}>500}$ alongside excess $V_{>500}^{\mathrm{ex}}$ |
| VHR AMOC fixed-$\sigma_0$ lightening share | `37.7%` (from rounded `-2.96`) | `37.8%` (exact `-2.964` vs. `-1.845 Sv`) | Exact unrounded raw-NetCDF extraction |
| NAHosMIP `u03-hos` Lab $V_{>500}$ (HadGEM3 MM/LL) | `189.6` vs. `19.8` (`9.6×`, $V_{>500}^{\mathrm{ex}}$) | $V_{>500}^{\mathrm{ex}}$ `189.6` vs. `18.6` (`10.2×`); $V_{\mathrm{MLD}>500}$ `331.8` vs. `76.3` (`4.35×`) | Harmonized polygon + live native-grid integration |
| NAHosMIP `u03-hos` Lab $\Delta\mathrm{SSS}$ (HadGEM3 / MPI) | `-1.842/-0.982` (`1.88×`) / `-1.358/-0.873` (`1.56×`) | `-1.798/-0.977` (`1.84×`) / `-1.016/-0.521` (`1.95×`) | Harmonized polygon + consistent `y41–50 minus y1–10` across all 5 models |
| Theorem 1 (POP scale-depth kernel) | Unchanged (`H0`, `dH_ex`, `dH_ker`, `3.10×`, `2.39×`, `0.87%`) | Identical | Verified directly against raw `density_profiles_*.nc` |
