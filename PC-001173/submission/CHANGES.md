# Summary of Round-2 Revisions for PC-001173 (Issue #11648)

This document details how every numbered reviewer request in Revision Round 2 on Physics Commons issue **#11648** has been addressed in `SOLUTION.md` and `verify.py`, together with exact old-vs-new numbers (reproduced deterministically by standalone `python3 -W error verify.py` from `/tmp`, runtime `58.16 s`, exit code `0`) and copy-paste-ready sync blocks for Issue #11648 and `PC-001173/README.md`.

---

## Reviewer Request 1: Uniform $\alpha=0.60$ Snow-Free Surface vs. Physically Consistent Snow-Retained Surface & Removal of `"robustly feasible"` Conclusion

**Reviewer's point:** The Round-1 headline `"robustly feasible"` routes (`R2b-bare`, `R2c-bare`) and sea-glacier routes (`R3`) added dust forcing onto the uniform $\alpha = 0.60$ surface (which removes snow everywhere), although Hoffman et al. (2017) used that surface solely to isolate atmospheric differences and report net snow accumulation in the near subtropics; continental dust + melt ponds drops from `94.8%` to `17.3%` feasibility (`62.5%` to `4.9%` with enhanced weathering) when snow is retained. Show that each dust forcing applies to a snow-free surface, or relabel these cases as hypothetical, remove `"robustly feasible"`, and update feasibility fractions, joint posterior, and lower range ends accordingly.

**Primary-literature audit & physical resolution:**
1. **Neither dust forcing applies on top of Hoffman et al. (2017) Fig. 8A's globally snow-free $\alpha = 0.60$ surface:**
   - **Hoffman et al. (2017, `PMC5677351`, Fig. 8 caption & "Atmosphere dynamics"):** Explicitly set $\alpha = 0.60$ everywhere *"to isolate differences in atmospheric behavior among the models, eliminating differences between ablative and snow-covered ice"*, while Fig. 9E–F (*"Snowball hydrologic cycle"*) simultaneously demonstrate **strong net snow accumulation in the near subtropics** (`a few cm yr^-1`, amplifying `~5×` at `100 mbar`) and poleward of `~25°`. Removing snow everywhere warms CAM at `100 mbar` by **`+8.9 K`** (`256.5 K` in interactive-snow Hu et al. 2011 CAM3 $\to$ `265.4 K` in uniform-$\alpha=0.60$ Hoffman Fig. 8A CAM, an artificial `~+14 W m^-2` bonus).
   - **Yan, Yang & Li (2025, Pt 1 & Pt 2, `10.1029/2024JD042495`, `10.1029/2025JD043536`):** Simulated continental dust in CESM/CAM **with interactive snow cover, sea ice, frozen soil, and continental ice sheets**. Their `9.4–12.5 W m^-2` forcing therefore applies to a **snow-retaining** baseline (reproducing a `1.57×` clean/dust median ratio matching their published `1.5–2.0×` with ice sheets); adding it onto uniform $\alpha=0.60$ double-counts removing subtropical/extratropical snow.
   - **Tasistro-Hart et al. (2025, `PMC12067226`, "Routes to Deglaciation"):** Their `20°` equatorial dusty-ice belt lowers global planetary albedo from **`0.64` to `0.59`**, measured from a **snow-retaining planetary albedo of `0.64`** (not from uniform bare-ice $\alpha_s = 0.60$).
2. **Relabeling & removal of `"robustly feasible"`:**
   - Removed the `"robustly feasible"` headline conclusion completely from `SOLUTION.md` and `verify.py`.
   - Promoted the **physically consistent snow-retained baseline** (`Hu et al. 2011 CAM3 256.5 K + 4-GCM Hoffman cloud spread [-2.0, +2.2] K -> 254.5–258.7 K`) to **Part A (Primary Routes)** of Table 1, the Feasibility Table, unconditioned spread, Sobol analysis, radiative-deficit inversion, and Table 2 (Joint Marinoan Posterior).
   - Explicitly relabeled all uniform-$\alpha=0.60$ cases (`R1b–R1d` $\to$ `H1b–H1d (hyp.)`, `R2a–R2c-bare` $\to$ `H2a–H2c-bare (hyp.)`) in **Part B (Hypothetical Globally Snow-Free Sensitivity Cases)**, noting that adding dust to uniform $\alpha=0.60$ double-counts snow removal.
   - Increased MC sampling (`N1 = 4,000`, `N2 = 500`, `N_joint = 20,000`, `Nv = 4,000`) for tight convergence even at low snow-retained acceptances. (Note: the tiny shift on `R2b` from Round-1's `17.3% / 4.9%` at `N1=2000, N2=300` to Round-2's `17.0% / 5.9%` at `N1=4000, N2=500`, and `H2b-bare` `94.8% / 62.5%` to `95.0% / 62.0%`, is pure Monte Carlo convergence.)

---

## Reviewer Request 2: Correction of Sea-Glacier Dust-Belt Forcing (`16.1–26.0 W m^-2` $\to$ `11.14–16.12 W m^-2`) & Recomputed `R3a`/`R3b`/`R3c`, Priors, and Ranges

**Reviewer's point:** The Tasistro-Hart et al. (2025) sentence behind the `0.05` albedo change gives planetary albedo falling from `0.64` to `0.59` for a `20°` belt, which is already a global-mean change (`~16 W m^-2`) and is not measured from a surface of albedo `0.60`, and the write-up gives no source or calculation for the `26 W m^-2` upper end. Correct or justify this forcing and recompute `R3a`, `R3b`, and all priors and ranges using `26 W m^-2`.

**Exact derivation & changes implemented:**
1. **Removed the unreferenced `26.0 W m^-2` upper end everywhere** (`R3a`, `R3b`, unconditioned spread, Sobol sweep, and every Table 2 prior in `SOLUTION.md` and `verify.py`).
2. **Derived sea-glacier dust-belt forcing strictly from opened primary sources on the snow-retained baseline (`verify.py` Section 1 & `SOLUTION.md` Derivation §1.3):**
   - **Upper / canonical `20°` aquaplanet belt (`Tasistro-Hart et al. 2025, PMC12067226`):** Verbatim *"a 20° band of latitude around the equator of dusty ice with albedo 0.3 ... decreases planetary albedo from 0.64 to 0.59"*, i.e., $\Delta\alpha_p = -0.0500$ (global-mean, from snow-covered $\alpha_p = 0.64$) $\implies$
     $$\Delta F_{\mathrm{TH25}} = 0.0500 \times \frac{S_{\mathrm{Ma}}}{4} = 0.0500 \times 322.45 = \mathbf{16.12\text{ W m}^{-2}} \quad (\text{Sturtian: } 16.09\text{ W m}^{-2}).$$
     Exact spherical annual-mean insolation at obliquity $23.5^\circ$ over $|\phi|\le 10^\circ$ ($f_{\mathrm{area}}=\sin 10^\circ=0.1736$) gives $f_{\mathrm{sol}}(10^\circ)=0.2111$, implying $\tau_{\mathrm{TOA}} = 0.790$ for $\Delta\alpha_s=0.60\to 0.30$ (`0.718` for Hoffman Fig. 13A `0.63 -> 0.30`), consistent with dry Snowball two-stream transmission (whereas $|\phi|\le 20^\circ$, $f_{\mathrm{sol}}=0.4101$, would require an unphysically opaque $\tau_{\mathrm{TOA}}=0.369\text{–}0.406$, confirming $|\phi|\le 10^\circ$).
   - **Lower / realistic Cryogenian paleogeography belt (`Hoffman et al. 2017, PMC5677351, Fig. 18A`):** With Cryogenian continents occupying part of the tropical longitudes, the oceanic sublimation area is $\sim 6\times 10^7\text{ km}^2$ or `0.12` of global area. Longitudinal ocean-fraction scaling inside $|\phi|\le 10^\circ$ preserves the latitude insolation profile with exact ratio $0.12/\sin 10^\circ = 0.6911$, yielding $\Delta\alpha_p = -0.0346 \implies \mathbf{11.14\text{ W m}^{-2}}$ (Sturtian `11.12 W m^-2`; exact geometric sensitivity across $6\times 10^7\text{ km}^2 = 0.1176$ [`10.92 W m^-2`], `0.12` across $\pm 15^\circ$ [`11.08 W m^-2`], and exact equatorial cap $|\phi|\le 6.89^\circ$ [`11.17 W m^-2`] stays within `< ±2%`).
   - **Recomputed `R3a`, `R3b`, `R3c` (plus exact `16.12 W m^-2` TH25 point benchmarks)** on the **snow-retained baseline** using `[11.14, 16.12] W m^-2` (and independently sampled favorable orbit `[3.3, 5.0] W m^-2` in `R2c`/`R3c`/`H2c`).
   - **Replaced all `26 W m^-2` priors and ranges:**
     - Unconditioned snow-retained physical spread & Sobol sweep now use strictly sourced **`[-6.64, +21.12] W m^-2`** (from Hoffman Fig. 13A brighter clean meteoric ice `0.63` vs. Hu `0.50` over the `20°` belt at `-6.64 W m^-2`, up to Tasistro-Hart `16.12 W m^-2` + Wu & Liu 2024 favorable orbit `+5.0 W m^-2` = `+21.12 W m^-2`), plus dust-only `[0, +16.12] W m^-2`.
     - Table 2 primary Marinoan posteriors now sweep snow-retained **`U(0, 12.5)`** (Yan 2025), **`U(0, 16.1)`** *(canonical TH25 dust reference)*, **`U(0, 21.1)`** *(TH25 + orbit)*, and exploratory **`U(0, 30.0)`**, plus `ZeroW` and `IsoAtm` conditioning (testing Tasistro-Hart et al. 2025's ocean–atmosphere isolation hypothesis).

### Exact Old (Round 1) vs. New (Round 2) Key Numbers

| Quantity / Route (Marinoan 635 Ma, Structural $\Lambda \in [1.14,2.00], \kappa_{\mathrm{CIA}} \in [0.5,2.0]$) | Round 1 (Old) | Round 2 (New, Snow-Retained Primary) | Notes |
|---|---:|---:|---|
| Sea-glacier dust-belt forcing $\Delta F_{\mathrm{belt}}$ | `16.1–26.0 W m^-2` *(on bare $\alpha=0.60$)* | **`11.14–16.12 W m^-2`** *(on snow-retained baseline)* | Removes unreferenced `26.0`; exact TH25 `0.64->0.59` & H17 `0.12` area |
| **R2b** (Continental dust + melt ponds, C3) $\Delta P^*$ & Core / Enh / IsoAtm feas. | Bare `0.069` (`94.8% / 62.5%`); Snow `0.173` (`17.3% / 4.9%`) | **`0.175 [0.130, 0.237] bar`** (`17.0% / 5.9% / 79.3%`) | Relabeled bare as `H2b-bare (hyp.)`: `0.069 bar` (`95.0% / 62.0%`) |
| **R2c** (Continental dust + melt ponds + orbit, C3) $\Delta P^*$ & Core / Enh / IsoAtm | Bare `0.048` (`99.2% / 82.0%`) | **`0.138 [0.098, 0.191] bar`** (`41.5% / 16.9% / 95.8%`) | Relabeled bare as `H2c-bare (hyp.)`: `0.048 bar` (`99.5% / 79.8%`) |
| **R3a** (Sea-glacier dust belt, C1) $\Delta P^*$ & Core / Enh / ZeroW feas. | `0.080 [0.046, 0.133]` (`85.2% / 51.5%`) | **`0.281 [0.189, 0.408] bar`** (`0.9% / 0.3% / 12.1%`) | Exact TH25 `16.1`: `0.252 [0.171, 0.361] bar` (`2.6% / 0.8% / 22.1%`) |
| **R3b** (Sea-glacier belt + melt ponds, C3) $\Delta P^*$ & Core / Enh / ZeroW feas. | `0.026 [0.012, 0.049]` (`100.0% / 95.7%`) | **`0.152 [0.106, 0.210] bar`** (`32.2% / 12.4% / 85.2%`) | Exact TH25 `16.1`: `0.129 [0.093, 0.179] bar` (`48.4% / 20.4% / 95.3%`) |
| **R3c** (Sea-glacier belt + melt ponds + orbit, C3) $\Delta P^*$ & Core / Enh / ZeroW | *(not computed on snow)* | **`0.115 [0.078, 0.170] bar`** (`59.5% / 27.6% / 97.4%`) | Exact TH25 `16.1`+orb: `0.098 [0.067, 0.143] bar` (`75.0% / 38.9% / 99.7%`) |
| Full primary regime envelope (p5 to p95) | `[0.012, 0.721] bar` (`1.78 dex`) | **`[0.078, 0.697] bar`** (`0.95 dex`, `R3c`–`R1a-C1`) | Without orbit (`R3b`–`R1a-C1`): `[0.106, 0.697] bar`; hyp. bare `H2c` p5 = `0.033` |
| Unconditioned continuous spread (5–50–95%) | `0.184 [0.030, 0.522]` (`[-20,+26]` bare) | **`0.283 [0.108, 0.616] bar`** (`[-6.6,+21.1]` snow) | Dust-only `[0, +16.1]`: `0.271 [0.135, 0.517] bar` (`0.58 dex`) |
| Sobol $S_T$ (Surf / Trig / RT / GCM / Cryo) | `0.775 / 0.191 / 0.012 / 0.019 / 0.004` | **`0.561 / 0.318 / 0.105 / 0.034 / 0.006`** | On snow-retained `[-6.6, +21.1] W m^-2` |
| Joint Marinoan posterior (ref. prior, Core + $\Delta^{17}\mathrm{O}$) | `0.066 [0.017, 0.142]` (`64.2%`, bare `U(0,26)`) | **`0.139 [0.099, 0.188] bar`** (`6.3%`, snow `U(0,16.1)`) | Snow `U(0,21.1)`: `0.117 [0.074, 0.177]` (`13.1%`); `ZeroW` `U(0,16.1)`: `0.165 [0.110, 0.227]` (`24.6%`) |
| Joint Marinoan sourced-prior envelope (Core + $\Delta^{17}\mathrm{O}$) | `[0.011, 0.160] bar` (`U(0,15..40)` bare) | **`[0.074, 0.208] bar`** (`U(0,12.5..21.1)` snow) | Dalton `[0.049, 0.143] bar`; wide `U(0,30)` reaches `0.040 bar` |
| Sturtian H2 / H3 conditional ranges | H2 `[0.122, 0.729]` / H3 `[0.012, 0.183]` | **H2 `[0.242, 0.704]` / H3 `[0.080, 0.184] bar`** | Snow-retained primary bounds (hyp. bare H1b–H1c `[0.121, 0.355]`) |

---

## Reviewer Request 3: Issue #11648 Stale Comparison Table, Truncated Sections, & `PC-001173/README.md` Sync

**Reviewer's point:** Issue #11648 still shows the earlier v1 comparison table (`CAM3 reproduced at 0.386 bar`, `1.64` span check, `Non-FOAM 5-GCM` cluster, old thresholds and feasibility values), leaving two Round-1 points open there. Replace that table with the revised one from `SOLUTION.md`.

### Complete Audit of Stale Items Live on Issue #11648 & Upstream `PC-001173/README.md`
1. **GitHub Issue #11648 (`OpenRSI-Foundation/physics-commons#11648`):**
   - **Title:** Still reads `...from six harmonized GCMs...` (stale v1; ECHAM is unstable at `100 mbar`, FOAM is tracked separately as an outlier).
   - **`### Which open part does this address?`:** Still stale v1 prose AND truncated mid-word at `1,500` chars (`Prior work had not coupled the 2-box s`).
   - **`### Earlier submissions this builds on`:** Still the **v1 comparison table** (`CAM3 reproduced at 0.386 bar`, `full-span 1.64`, `Non-FOAM 5-GCM`, `0.274–0.368 bar`, `0.327–0.428 bar`, `FOAM outlier 0.898 bar`, `5.5%` / `4.3%` / `69.8–89.7%` feasibilities, `+20.0 W m^-2`) AND truncated mid-cell at `2,523` chars (`0.017–0.053 Dal`).
   - **`### Result`:** Still Round-1 text truncated mid-sentence at `3,500` chars (`Table 1 reports pai`), missing Tables 1–2 and still reflecting Round-1's snow-free `R2b-bare` / `26 W m^-2` setup.
   - **`### Sources used`:** Still stale v1 source list truncated at `3,096` chars with the stale automatic arXiv warning on Turbet et al. (2017) (which was already withdrawn in Round 1 and removed from `## Sources`).
2. **Upstream `TianyuCodings/physics-commons-solutions/main/PC-001173/README.md`:**
   - Still contains the **stale v1 `SOLUTION.md`** (57,511 bytes, containing `5-GCM` [8×], `Non-FOAM 5-GCM`, `CAM3 reproduced`, `0.386` [6×], `1.64` [3×], `0.898` [4×], `48–61`, `1.524` [2×], `26.0` [2×], `robustly feasible`, `0.012`, `0.026` [4×]).
   - **Action required on submission:** **Regenerate `PC-001173/README.md` verbatim from `submission/PC-001173/SOLUTION.md`**, and update Issue #11648's title and sections using the truncation-safe replacement blocks below (every block is sized strictly below the GitHub issue formatter caps).

---

### Copy-Paste-Ready Replacement Blocks for Issue #11648

#### 1. Replacement Issue Title
```text
[PC-1173] Solution: CO2 threshold for Sturtian and Marinoan Snowball deglaciation from harmonized 3D GCMs and a coupled carbonate-chemistry ODE
```

#### 2. Replacement `### Which open part does this address?` (`1,447` chars; `< 1,500` cap — verbatim from `SOLUTION.md`)
```markdown
Problem **PC-1173** asks *(i) what atmospheric $\mathrm{CO}_2$ abundance was needed to initiate Sturtian and Marinoan deglaciation, and (ii) how tightly it can be constrained given tropical ice/snow albedo and dust uncertainties?* This work resolves four open disconnects:

1. **Disparate 3D GCM setups & pressure conventions:** Published GCMs mix snow-free uniform $\alpha=0.60$ aquaplanets (Hoffman et al. 2017 Fig. 8A) with interactive snow/continents (Hu et al. 2011 CAM3), fixed vs. variable $P_s$, PB+CIA omission, modern vs. Cryogenian $P_{\mathrm{bg}}$, and hydrostatic vs. Dalton pressure. Earlier submission #8558's saturated ($\mathrm{RH}=1$) 1D EBM had a $+11\text{ to }+26\text{ K}$ warm bias vs. CAM3.
2. **4-Myr Marinoan carbon-cycle–radiation bottleneck:** Tasistro-Hart et al. (2025) pinned Marinoan duration to $4\text{ Myr}$, while Yan et al. (2025, Pt 2) found continental dust with ice sheets cuts $p\mathrm{CO}_2^*$ only $1.5\text{–}2.0\times$. Coupling Thomas & Catling (2024)'s 2-box ODE onto a snow-retained multi-GCM manifold quantifies the radiative deficit $\Delta F_{\mathrm{req}}$ and tests ocean–atmosphere isolation.
3. **$p\mathrm{O}_2$-independent $\Delta^{17}\mathrm{O}$ floor:** We prove an analytical lower bound independent of Cryogenian $p\mathrm{O}_2$.
4. **Sturtian 56-Myr duration hypotheses:** We separate albedo-only (excluded), enhanced weathering/low outgassing, and Minsky et al. (2026) limit cycles.
```

#### 3. Replacement `### Earlier submissions this builds on` (`2,433` chars; `< 2,500` cap — verbatim `"Earlier issues: #8558.\n\n"` + `SOLUTION.md` `## Comparison with known results`)
```markdown
Earlier issues: #8558.

| Study / Benchmark | Published / Earlier Result | This Work (Snow-Retained Primary, TOA SMART, $\Lambda\in[1.14,2.00], \kappa_{\mathrm{CIA}}\in[0.5,2.0]$) | Key Advance |
|---|---|---|---|
| **Hu et al. (2011)** | CAM3 `~1.0`→`0.38 bar` (PB+`+5.6 K` CIA); RCM `0.21`. | Calibrates `Λ_cal=1.468` at `0.380`; CIA-free CAM3 `Λ∈[1.14,2.00]` gives `0.302–0.531` (`0.388–0.705` C1 Cryo.). | `1.40×` CAM3/RCM stiffness; SMART CIA (`2.30 W/m²`) `<0.5×` PB (`6.37`). |
| **Hoffman (2017) Fig. 8A** | 4 stable non-FOAM GCMs (`100 mbar`, `α=0.60`; ECHAM unstable; FOAM outlier). | Digitized `263.4–267.6 K` (hyp. `H1b` `0.221–0.351`); snow `254.5–258.7 K` (`R1a-C1` `0.365–0.697`); FOAM `0.401–0.745`. | Separates snow-free `α=0.60` (`+8.9 K`) from snow-retaining Snowball (Fig. 9E–F). |
| **Wu (2021); Wu & Liu (2024)** | Melt ponds (`-7.7°C`) cut `pCO2*` `~4×`; orbit `0.06–0.10`. | Snow `R1a-C3` `0.239–0.389` (`0.0%` Core); hyp. `H1c` `0.119–0.180` (`32.9%`). | PB+CIA cuts C1/C3 `~4×`→`~1.7×`; snow+melt ponds leaves `+16.3 W/m²` deficit. |
| **Yan, Yang & Li (2025)** | Continental dust (`~10`+`0.4–1.5 W/m²`) cuts `pCO2*` `1.5–2.0×` w/ ice sheets. | `R2a` C1 `0.220–0.448` (`1.57×`, `0.1%` Core); `R2b` C3 `0.130–0.237` (`17.0%` Core / `5.9%` Enh; `79.3%` Iso). | Retaining snow drops dust+melt ponds from `95.0%` (hyp. `H2b`) to `17.0%`. |
| **Tasistro-Hart (2025); Abbot & Pierrehumbert (2010)** | `4 Myr` Marinoan; `20°` dusty belt (`α=0.3`) drops `α_p` `0.64→0.59` (`16.1 W/m²`); Mudball `0.01–0.1`. | Sourced `11.1–16.1 W/m²` on snow: `R3a` `0.189–0.408` (`0.9%`); `R3b` `0.106–0.210` (`32.2%` Core, `85.2%` ZeroW; `48.4%` at `16.1`); `R3c` `0.078–0.170` (`59.5%`). | Exact global-mean forcing; high 4-Myr feasibility needs low `W_sea`/isolation or 3-way synergy. |
| **Thomas & Catling (2024); Thomas (2025/26); Minsky (2026)** | 10-Myr trace `0.13–0.35`; Sturtian `25–53×` `W_sea` or `1.8–4.6 Myr` cycles. | Exact stoich. (`+47.5%`); 4-Myr cap `0.073–0.194` (`0.200–0.214` ZeroW/Iso); H1 excluded (`1.39–1.99`). | Sturtian H2 `0.242–0.704` (`12–30×` `W_sea`) vs. H3 `0.080–0.184`; Marinoan `U(0,16.1)` `0.139 [0.099,0.188]`. |
| **Submission #8558** | Saturated 1D EBM: bare C1 `0.127`; uncond. `T0` `0.0022–0.565` (`2.40 dex`). | Uncond. snow `0.108–0.616` (`0.76 dex`); cond. `0.21–0.34 dex` (vs. `0.53–2.58`); `P_bg`/`O3`/`Δ17O`. | Fixes `+11–26 K` warm bias and `10^-4` tail; apples-to-apples check. |
```

#### 4. Replacement Compact `### Result` (`<= 3,350` chars; truncation-safe for Issue #11648 body; full Tables 1–3 are in `submission/SOLUTION.md`)
```markdown
We constrain Sturtian (`661 Ma`, $S=1287.02\text{ W/m}^2$) and Marinoan (`635 Ma`, $S=1289.78\text{ W/m}^2$) pre-melt $\mathrm{CO}_2$ thresholds by harmonizing the **four** stable non-FOAM Hoffman et al. (2017) Fig. 8A GCMs (`100 mbar`: **LMDz, CAM, GENESIS, SP-CAM**; ECHAM unstable; FOAM outlier) and interactive-snow **Hu et al. (2011) CAM3** (`256.5 K`) onto a consistent-TOA SMART LBL basis (Byrne & Goldblatt 2014), propagating structural $\Lambda_{\mathrm{eq}}\in[1.14,2.00]\text{ W m}^{-2}\text{ K}^{-1}$ and $\kappa_{\mathrm{CIA}}\in[0.5,2.0]$, coupling to a 2-box subglacial ocean–seafloor-weathering ODE with exact hydrostatic ($\Delta P_{\mathrm{CO}_2}$) vs. Dalton ($p_{\mathrm{CO}_2}$) stoichiometry (`27.3%` gap at $x=0.20$), and intersecting with a $p\mathrm{O}_2$-independent $\Delta^{17}\mathrm{O}$ lower bound ($a_{\mathrm{CO}_2} > f_{\mathrm{prod}}|\Delta^{17}\mathrm{O}_{\mathrm{SO}_4}|/(1222 f_{\mathrm{O}_2})$).

1. **Primary Snow-Retained Thresholds (Marinoan 5–50–95% $\Delta P_{\mathrm{CO}_2}^*$, paired St/Ma `1.010–1.022×`):** Because Hoffman et al. (2017) Fig. 8A's uniform $\alpha=0.60$ surface removes snow everywhere despite Fig. 9E–F showing subtropical snow accumulation, all uniform-$\alpha=0.60$ cases (`H1b–H2c-bare`) are relabeled as hypothetical snow-free sensitivity cases, and primary routes anchor on interactive snow (`254.5–258.7 K`) with sourced forcings—Yan et al. (2025, Pt 2) continental dust (`9.4–12.5 W/m²`), Wu & Liu (2024) orbit (`3.3–5.0 W/m²`), and sea-glacier belt (`11.14–16.12 W/m²`, from Tasistro-Hart et al. 2025's `0.64->0.59` drop for a `20°` belt scaled to Hoffman et al. 2017 Fig. 18A's `0.12` sublimation area):
   - Clean snow `R1a-C1` `0.498 [0.365, 0.697]` (`R1a-C3` melt ponds `0.299 [0.239, 0.389] bar`);
   - Continental dust `R2a` `0.318 [0.220, 0.448]`, `R2b` (+C3) `0.175 [0.130, 0.237]`, `R2c` (+orbit) `0.138 [0.098, 0.191] bar`;
   - Sea-glacier belt `R3a` `0.281 [0.189, 0.408]`, `R3b` (+C3) `0.152 [0.106, 0.210]` (`0.129` at `16.1`), `R3c` (+orbit) `0.115 [0.078, 0.170] bar` (`0.098` at `16.1`).
   - Primary envelope: **`0.078–0.697 bar`** (`0.95 dex`; `0.106–0.697` without orbit); unconditioned snow spread (`[-6.6,+21.1]`, C1/C3): **`0.283 [0.108, 0.616] bar`** (`0.76 dex`, Sobol $S_T$: `0.561` surf/dust/orb, `0.318` C1/C3, `0.105` RT); conditional widths: **`0.21–0.34 dex`**.
2. **Marinoan (4 Myr) Bottleneck & Posterior:** Coupled ocean–seafloor chemistry caps 4-Myr $\Delta P_{\mathrm{CO}_2}$ at `0.127 [0.073, 0.194] bar` (Core; `0.084` at `1–5×`; `0.200–0.214` ZeroW/IsoAtm), leaving a `+28.6` C1 / `+16.3 W/m²` C3 deficit on snow. Under Core / Enh $W_{\mathrm{sea}}$, `R2b` reaches `17.0% / 5.9%`, `R3b` `32.2% / 12.4%` (`48.4% / 20.4%` at `16.1`), and `R3c` `59.5% / 27.6%`, rising to `69.4%–99.9%` only under ZeroW / IsoAtm. Snow-retained Core + $\Delta^{17}\mathrm{O}$ posteriors span **`[0.074, 0.208] bar`** across sourced priors (`U(0,16.1)`: `0.139 [0.099, 0.188]`, `acc=6.3%`; `ZeroW`: `0.165 [0.110, 0.227]`, `24.6%`).
3. **Sturtian (56 Myr):** Albedo-only H1 is excluded (`1.39–1.99 bar`); buffered H2 (`12–30×` $W_{\mathrm{sea}}$ or low $V_C$) spans **`[0.242, 0.704] bar`**; Minsky et al. (2026) `1.8–4.6 Myr` cycles (H3) intersect `R2b–R3c` at **`[0.080, 0.184] bar`**. Full Tables 1–3 and `verify.py` are in `submission/SOLUTION.md`.
```

#### 5. Replacement Compact `### Sources used` (all 26 verified sources, `1,612` chars `< 2,900`; replaces truncated 195-char Issue #11648 block)
```markdown
All 26 sources below were opened directly (1–13 full text/SI/figures; 14–26 Crossref/PMC metadata & abstracts; full bibliographic entries in `submission/SOLUTION.md`):
1. Hoffman et al. (2017): `doi:10.1126/sciadv.1600983` (`PMC5677351`)
2. Tasistro-Hart et al. (2025): `doi:10.1073/pnas.2418281122` (`PMC12067226`)
3. Hu et al. (2011): `doi:10.5194/cp-7-17-2011`
4. Byrne & Goldblatt (2014): `doi:10.5194/cp-10-1779-2014` (+ `-supplement`)
5. Thomas & Catling (2024): `PMC11327254`
6. Krissansen-Totton & Catling (2017): `PMC5458154`
7. Le Hir et al. (2008): `doi:10.5194/bg-5-253-2008`
8. Graham, Shaw & Abbot (2019): `arXiv:1909.12717`
9. Yang, Hu & Peltier (2012c): `doi:10.5194/cp-8-2019-2012`
10. Minsky et al. (2026): `PMC13167782`
11. Bao et al. (2024): `PMC11565228`
12. Peng et al. (2022): `PMC9171640`
13. Physics Commons issues #8558 & #11648: `https://github.com/OpenRSI-Foundation/physics-commons/issues/8558`
14. Yan et al. (2025, Pt 1): `doi:10.1029/2024JD042495`
15. Yan, Yang & Li (2025, Pt 2): `doi:10.1029/2025JD043536`
16. Wu, Liu & Zhao (2021): `doi:10.1029/2020JD033833`
17. Wu & Liu (2024): `doi:10.1029/2024GL111326`
18. Abbot & Pierrehumbert (2010): `doi:10.1029/2009JD012007`
19. Abbot & Halevy (2010): `doi:10.1175/2010JCLI3378.1`
20. Abbot et al. (2012): `doi:10.1029/2012GL052861`
21. Abbot et al. (2013): `doi:10.1002/jgrd.50540`
22. Abbot (2014): `doi:10.1175/JCLI-D-13-00738.1`
23. Thomas, Macdonald & Catling (2025/2026): `doi:10.1130/G53722.1`
24. Dutkiewicz et al. (2024): `doi:10.1130/G51669.1`
25. Cao & Bao (2013): `PMC3767505`
26. Arnscheidt & Rothman (2020): `PMC7426044`
```
