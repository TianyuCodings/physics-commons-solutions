# Revision Summary for PC-94 (PC-000094) — Addressing Review of Issue #11852

This document details every change made in the revised submission ([SOLUTION.md](SOLUTION.md) and [verify.py](verify.py)) in response to the three numbered reviewer requests on GitHub issue `OpenRSI-Foundation/physics-commons#11852`, together with side-by-side old vs. new numbers and additional accuracy corrections identified from primary literature.

---

## Request 1: Age-Matching Temperature Ceilings to the Age of the Bound

> *Reviewer request*: Match the temperature ceilings to the age of the bound — Blake et al. (2010, $35^\circ\mathrm{C}$, 3.2–3.5 Ga sediments) and Hren et al. (2009, $40^\circ\mathrm{C}$, 3.42 Ga chert) do not constrain 3.8 Ga; applying the method at 3.5 Ga gives a much weaker limit (~1.35 bar $\mathrm{N}_2$ column weight at $35^\circ\mathrm{C}$ and $\lambda = 0.8$ keeping the cloud term) — so either justify a 3.8 Ga ceiling independently or restate the age and bound.

### What Was Changed
1. **Verified primary paleothermometry by epoch**: Opened Blake et al. (2010), Hren et al. (2009), Avice et al. (2018), Charnay et al. (2017, 2020), Krissansen-Totton et al. (2018), and Isson & Rauzi (2024). Confirmed that **no unmetamorphosed empirical paleothermometer constrains 3.80 Ga oceans to $\le 35\text{–}40^\circ\mathrm{C}$**: 3.8 Ga Isua supracrustal rocks experienced amphibolite-facies metamorphism ($500\text{–}600^\circ\mathrm{C}$) and later resetting (Avice et al. 2018, Sec. 2.1), so direct field geology constrains 3.8 Ga only to liquid water ($0\text{–}100^\circ\mathrm{C}$). Temperate 3.8 Ga ceilings come from carbon-cycle models — Charnay et al. (2017) equilibrium $8.5\text{–}31.5^\circ\mathrm{C}$ and Krissansen-Totton et al. (2018) nominal 95% CI $-2\text{ to }+41^\circ\mathrm{C}$ — while Isson & Rauzi (2024) infer broadly clement early Earth conditions qualitatively.
2. **Restated bounds in an explicit age-matched table (`SOLUTION.md`, Derivation Sec. 2; `verify.py` Section `[1]`)**:
   - **3.50 Ga (matched to Blake et al. 2010, 3.2–3.5 Ga, $35^\circ\mathrm{C}$)**, **3.42 Ga (matched to Hren et al. 2009, 3.42 Ga, $<40^\circ\mathrm{C}$)**, and **3.30 Ga (matched to Avice et al. 2018 age + Blake et al. 2010 $35^\circ\mathrm{C}$)** are now evaluated directly at their respective solar luminosities and Johnstone et al. (2021) XUV floors ($x_{\mathrm{CO}_2,\min}^{\mathrm{slow}} = 0.1501, 0.1203, 0.0887$).
   - **Reproduced the reviewers' 3.5 Ga calculation**: At $3.50\text{ Ga}$, $35^\circ\mathrm{C}$, $\lambda = 0.8$, slow rotator, keeping Yan et al. (2022) ($+7.41\text{ W m}^{-2}$), `verify.py` yields **$W_{\mathrm{N}_2} \le 1.347\text{ bar}$** ($\approx 1.35\text{ bar}$, $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.463\text{ bar}$). Under the revised **no-cloud headline**, this weakens further to **$W_{\mathrm{N}_2} \le 1.660\text{ bar}$** ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.802\text{ bar}$).
   - **3.80 Ga is now explicitly labeled conditional**: We no longer attribute $35^\circ\mathrm{C}$ or $40^\circ\mathrm{C}$ at 3.80 Ga to Blake et al. (2010) or Hren et al. (2009). Instead, 3.80 Ga bounds are stated explicitly as conditional on carbon-cycle-modeled or assumed temperate ceilings ($31.5^\circ\mathrm{C}$, $35^\circ\mathrm{C}$, $40^\circ\mathrm{C}$, $41^\circ\mathrm{C}$), paired with a **temperature-independent** 3.80 Ga ceiling from S-MIF UV transparency ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \lesssim 0.8\text{ bar}$, Catling & Zahnle 2020 Table 1) + slow-rotator XUV floor ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.205\text{ bar}$, $W_{\mathrm{N}_2} \lesssim 0.981\text{ bar}$).
   - Added medium-rotator sensitivity rows at 3.50, 3.42, and 3.30 Ga (where a medium-rotating young Sun is viable).

### Old vs. New Numbers (Request 1 & Request 2 Combined; $\lambda = 0.8$, Zero $\mathrm{CH}_4$)

| Epoch (Ga) | Ceiling & Basis | Old Submission (Yan22, $W_{\mathrm{N}_2}$) | New Headline (No-Cloud, $W_{\mathrm{N}_2}$) | **New Headline (No-Cloud, $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$)** | New Sensitivity (Yan22, $W_{\mathrm{N}_2}$ / $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **3.80** | $31.5^\circ\mathrm{C}$ (Charnay+17 carbon model; cond.) | *(not reported)* | $\le 0.659\text{ bar}$ | **$\le 0.810\text{ bar}$** | $0.539$ / $0.661\text{ bar}$ |
| **3.80** | $35^\circ\mathrm{C}$ (old: Blake+10; new: cond. benchmark) | $\le 0.601\text{ bar}$ | **$\le 0.736\text{ bar}$** | **$\le 0.903\text{ bar}$** | $0.601$ / $0.738\text{ bar}$ |
| **3.80** | $40^\circ\mathrm{C}$ (old: Hren+09; new: cond. benchmark) | $\le 0.703\text{ bar}$ | **$\le 0.861\text{ bar}$** | **$\le 1.057\text{ bar}$** | $0.703$ / $0.863\text{ bar}$ |
| **3.80** | $41^\circ\mathrm{C}$ (Krissansen-Totton+18 95% CI; cond.) | *(not reported)* | $\le 0.888\text{ bar}$ | **$\le 1.090\text{ bar}$** | $0.726$ / $0.891\text{ bar}$ |
| **3.80** | Temp.-independent S-MIF ($p_{\mathrm{CO}_2} \lesssim 0.8\text{ bar}$) | *(noted qualitatively)* | $\lesssim 0.981\text{ bar}$ | **$\lesssim 1.205\text{ bar}$** | *(cloud-independent)* |
| **3.50** | $35^\circ\mathrm{C}$ (Blake+10, **3.2–3.5 Ga**; slow) | *(not reported)* | **$\le 1.660\text{ bar}$** | **$\le 1.802\text{ bar}$** | **$1.347$** / $1.463\text{ bar}$ |
| **3.50** | $35^\circ\mathrm{C}$ (Blake+10; medium rotator sens.) | *(not reported)* | $\le 0.685\text{ bar}$ | $\le 0.838\text{ bar}$ | $0.568$ / $0.696\text{ bar}$ |
| **3.42** | $40^\circ\mathrm{C}$ (Hren+09, **3.42 Ga**; slow) | *(not reported)* | $>2.0\text{ bar}$ | **$>2.14\text{ bar}$** | $1.845$ / $1.972\text{ bar}$ |
| **3.30** | $35^\circ\mathrm{C}$ (Blake+10 at Avice+18 age; slow) | *(not reported)* | $>2.0\text{ bar}$ | **$>2.10\text{ bar}$** | $1.832$ / $1.924\text{ bar}$ |

---

## Request 2: Auditing and Dropping the Yan et al. (2022) Cloud Term from Headline Bounds

> *Reviewer request*: Show that the Yan et al. (2022) $+8.06\text{ W m}^{-2}$ cloud term can be added on top of linear sensitivity, or drop it from the headline result — in the comparison with Charnay et al. (2017), no-cloud values agree within $3.6\text{ K}$ across $0.01\text{–}0.5\text{ bar CO}_2$ while adding it makes them $6\text{–}10\text{ K}$ too warm, and removing it weakens the 3.8 Ga bounds from $0.60$ and $0.70\text{ bar}$ to about $0.74$ and $0.86\text{ bar}$.

### What Was Changed
1. **Quantitative audit against Charnay et al. (2017, Table 1) (`SOLUTION.md`, Derivation Sec. 1; `verify.py` Section `[0]`)**:
   - Directly extracted Charnay et al. (2017, Table 1) surface temperatures and Net CRE (SW + LW) across $0.01\text{–}1.00\text{ bar CO}_2$ at $3.8\text{ Ga}$ ($1\text{ bar }\mathrm{N}_2$, zero $\mathrm{CH}_4$).
   - Across $0.01\text{–}0.50\text{ bar CO}_2$ ($-11.8^\circ\mathrm{C}$ to $+34.7^\circ\mathrm{C}$), **no-cloud SMART ($\lambda = 0.8$) matches 3D LMDG within $-0.2\text{ to }+3.6\text{ K}$ (RMSE $= 1.95\text{ K}$)**, whereas adding Yan et al. (2022)'s $+8.06\text{ W m}^{-2}$ systematically biases every point **$+6.3\text{ to }+10.0\text{ K}$ too warm (RMSE $= 7.91\text{ K}$)**.
   - Documented three physical reasons why adding Yan et al. (2022) on top of $\lambda = 0.8$ is invalid as a headline baseline: (i) effective 3D climate sensitivity $\lambda = 0.8\text{ K (W m}^{-2}\text{)}^{-1}$ already embeds interactive cloud/sea-ice feedbacks (vs. 1D fixed-cloud $\lambda \approx 0.5\text{–}0.6$); (ii) Yan et al. (2022) simulated SW-only cloud changes on a fixed-SST Cartesian aquaplanet in SAM (leaving LW CRE / $\mathrm{CO}_2$ overlap unseparated, Sec. 4), whereas LMDG's Net CRE at temperate $0.10\text{–}0.30\text{ bar}$ is $-22.2\text{ to }-21.6\text{ W m}^{-2}$ (near modern $\sim -20\text{ W m}^{-2}$); and (iii) LMDG's hot jump at $1.00\text{ bar}$ ($+59.5^\circ\mathrm{C}$) coincides with hot-regime ($>35^\circ\mathrm{C}$) Net CRE weakening ($-14.4 \to -5.2\text{ W m}^{-2}$, $+9.2\text{ W m}^{-2}$) and nonlinear $\mathrm{H}_2\mathrm{O}$ feedback rather than a constant shift below $35^\circ\mathrm{C}$.
2. **Dropped Yan et al. (2022) from ALL headline results** (both Pillar 1 and Pillar 2), retaining it only as a clearly labeled secondary model-dependent sensitivity bracket.

### Old vs. New Numbers (Request 2)
- **Pillar 1 (3.80 Ga, $\lambda = 0.8$, zero $\mathrm{CH}_4$, slow rotator)**:
  - $W_{\mathrm{N}_2} = 0.5\text{ bar}$ net surplus: old $+17.66\text{ W m}^{-2}$ ($T_s = 29.1^\circ\mathrm{C}$) $\to$ **new no-cloud $+9.60\text{ W m}^{-2}$ ($T_s = 22.7^\circ\mathrm{C}$)**.
  - $W_{\mathrm{N}_2} = 1.0\text{ bar}$ net surplus: old $+45.29\text{ W m}^{-2}$ ($T_s = 51.2^\circ\mathrm{C}$) $\to$ **new no-cloud $+37.23\text{ W m}^{-2}$ ($T_s = 44.8^\circ\mathrm{C}$)**.
  - $35^\circ\mathrm{C}$ ceiling: old $W_{\mathrm{N}_2} \le 0.601\text{ bar}$ $\to$ **new no-cloud $W_{\mathrm{N}_2} \le 0.736\text{ bar}$** ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.903\text{ bar}$), reproducing the reviewers' $\approx 0.74\text{ bar}$.
  - $40^\circ\mathrm{C}$ ceiling: old $W_{\mathrm{N}_2} \le 0.703\text{ bar}$ $\to$ **new no-cloud $W_{\mathrm{N}_2} \le 0.861\text{ bar}$** ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.057\text{ bar}$), reproducing the reviewers' $\approx 0.86\text{ bar}$.
- **Pillar 2 (2.74 Ga, $W_{\mathrm{N}_2} = 0.5\text{ bar}$, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 15\text{ mbar}$)**:
  - Headline 288 K shortfall (Base $\mathrm{CO}_2 + \mathrm{CH}_4\text{ peak}$): old $+12.16\text{ W m}^{-2}$ (with Yan22; $T_s = 278.3\text{ K}$) $\to$ **new no-cloud $+17.94\text{ W m}^{-2}$ ($T_s = 273.6\text{ K}$)** (`ISCCP_raw`: $+10.72 \to +16.50\text{ W m}^{-2}$).
  - Headline 288 K shortfall ($+\text{Land }5.0 + \text{Sun }0.66$): old $+6.51\text{ W m}^{-2}$ (with Yan22; $T_s = 282.8\text{ K}$) $\to$ **new no-cloud $+12.28\text{ W m}^{-2}$ ($T_s = 278.2\text{ K}$)** (`ISCCP_raw`: $+5.06 \to +10.84\text{ W m}^{-2}$). Yan22 ($+12.16 / +6.51\text{ W m}^{-2}$) and CAM4 ($+4.14\text{ W m}^{-2}$) are retained explicitly as conservative upper-warming brackets showing the 288 K gap remains open even if strong positive cloud feedback is granted.
  - Minimum 288 K $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ at $2.74\text{ Ga}$ ($W_{\mathrm{N}_2} = 0.5\text{ bar}$): old (Yan22) $95.1 / 46.1 / 27.9\text{ mbar}$ ($\mathrm{CO}_2$ / $+\mathrm{CH}_4$ / $+\text{Land}+\text{Sun}$) $\to$ **new no-cloud headline $131.5 / 73.3 / 46.6\text{ mbar}$** (all still inside Kanzaki & Murakami 2015's $24\text{–}140$ and $22\text{–}700\text{ mbar}$ paleosols; Yan22 values retained in the table as sensitivity).
  - Lehmer et al. (2020) ($322\text{ mbar}$ at $0.46\text{ bar}$): pressure-adjusted forcing is **$51.4\text{–}53.4\text{ W m}^{-2}$** no-cloud ($57.2\text{–}59.2\text{ W m}^{-2}$ with Yan22), still viable against the $45.47\text{ W m}^{-2}$ deficit.

---

## Request 3: Comparing with Geochemical $\mathrm{N}_2$ Limits in Partial Pressure, Noting Ages, and Revising the Claim

> *Reviewer request*: Compare the result with published geochemical $\mathrm{N}_2$ limits such as Marty et al. (2013) and Avice et al. (2018), using partial pressure rather than column weight ($0.60\text{ bar}$ column weight $\approx 0.74\text{ bar}$ partial pressure) and noting the different ages, and revise the claim of a "new independent upper bound" to say what it adds beyond them.

### What Was Changed
1. **Explicit hydrostatic column-weight to Dalton partial-pressure conversion (`SOLUTION.md`, Derivation Sec. 1; `verify.py` Section `[0]`)**:
   - Derived the scale-height compression identity (independent of surface gravity $g$, verified against SMART `GAM.atm` rows to relative error $4.18\times 10^{-16}$):
     $$\frac{p_{\mathrm{N}_2}^{\mathrm{Dalton}}}{W_{\mathrm{N}_2}} = \frac{\bar{\mu}_{\mathrm{dry}}}{\mu_{\mathrm{N}_2}} = 1 + \left(\frac{\mu_{\mathrm{CO}_2}}{\mu_{\mathrm{N}_2}} - 1\right) x_{\mathrm{CO}_2,\mathrm{dry}} = 1 + 0.571015\,x_{\mathrm{CO}_2,\mathrm{dry}}.$$
   - Confirmed the reviewers' conversion factor: at $3.80\text{ Ga}$ ($x_{\mathrm{CO}_2,\min} = 0.3991$), the dry factor is **$1.2279$**, so the previous $0.601\text{ bar}$ column weight equals **$0.738\text{ bar}$ dry ($0.734\text{ bar}$ moist)** Dalton partial pressure (matching $\sim 0.74\text{ bar}$); at $3.50, 3.42, 3.30\text{ Ga}$ the dry factors are $1.0857, 1.0687, 1.0506$. All headline Pillar 1 bounds are now reported in **Dalton partial pressure $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$** alongside $W_{\mathrm{N}_2}$.
2. **Direct epoch-by-epoch comparison with opened primary geochemical proxies (`SOLUTION.md`, Derivation Sec. 2 & Comparison with known results)**:
   - Opened full HAL PDFs of **Marty et al. (2013)** (`hal-01346331`) and **Avice et al. (2018)** (`hal-01851888`), plus metadata/compilations of **Som et al. (2012, 2016)**, **Catling & Zahnle (2020)**, and **Charnay et al. (2020)**:
     - **Marty et al. (2013)** (3.0–3.5 Ga Pilbara hydrothermal quartz): $p_{\mathrm{N}_2} \le 1.1\text{ bar}$ ($2\sigma$, possibly $\sim 0.5\text{ bar}$) vs. our age-matched 3.50 Ga slow-rotator no-cloud bound $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.802\text{ bar}$ (**our bound is weaker**).
     - **Avice et al. (2018)** ($3.30 \pm 0.05\text{ Ga}$ Barberton quartz, BMGA3-9): $\mathrm{N}_2/^{36}\mathrm{Ar} \le 6.6\times 10^3$ ($1\sigma$) $\implies p_{\mathrm{N}_2} \le 0.40\text{–}0.51\text{ bar}$ ($1\sigma$, $<1\text{ bar}$ [$2\sigma$] per Catling & Zahnle 2020 Table 1) vs. our age-matched 3.30 Ga slow-rotator no-cloud bound $p_{\mathrm{N}_2}^{\mathrm{Dalton}} > 2.10\text{ bar}$ (**our bound is much weaker**).
     - **Som et al. (2012, 2016)** (2.7–2.74 Ga): $P_{\mathrm{tot}} \le 0.46\text{ bar}$ ($2\sigma$ at 2.74 Ga; XUV overheating bound does not apply at 2.74 Ga).
     - **Pre-3.5 Ga gap (3.80 Ga)**: Avice et al. (2018, Sec. 4.1, p. 93) explicitly note that *"there is, up to now, no constraints on the earlier stages"* prior to 3.5 Ga (Isua samples were reset at $2.3 \pm 0.3\text{ Ga}$).
3. **Revised the claim honestly**:
   - **Removed** the unqualified claim of a "new independent upper bound" improving on geochemical proxies.
   - **Stated clearly what the radiative–escape bound does NOT add**: At 3.50–3.30 Ga, the slow-rotator zero-$\mathrm{CH}_4$ bound is looser than fluid inclusions and serves only as a noble-gas-independent consistency check against multi-bar ($\gtrsim 2\text{ bar}$) $\mathrm{N}_2$ (tightening to $\le 0.838\text{ bar}$ at 3.50 Ga only under a medium-rotator Sun or elevated $\mathrm{CH}_4$).
   - **Stated clearly what it DOES add**: It bridges the **300–500 Myr pre-3.5 Ga gap at 3.80 Ga** where fluid inclusions do not exist, showing that (i) *conditional on temperate carbon-cycle climates* ($31.5\text{–}41^\circ\mathrm{C}$), no-cloud radiative balance restricts $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.810\text{–}1.090\text{ bar}$ (zero $\mathrm{CH}_4$, $\lambda = 0.8$), and (ii) *independently of surface temperature*, S-MIF UV transparency ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \lesssim 0.8\text{ bar}$) caps $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.205\text{ bar}$.

---

## Additional Accuracy Corrections Caught During Revision

1. **Algebraic dry/moist hydrostatic state calculation in `verify.py`**: Replaced linear interpolation of `GAM.atm` surface pressures between sparse grid points (which slightly shifted $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ at 3.80 Ga, $W_{\mathrm{N}_2} = 1\text{ bar}$ from $0.815$ to $0.823\text{ bar}$ and $0.5\text{ bar}$ from $0.408$ to $0.411\text{ bar}$) with direct hydrostatic dry/moist algebra (`exact_dry_state` / `exact_moist_state`), verified against the `GAM.atm` table to $4.18\times 10^{-16}$.
2. **Biasiotti et al. (2026, *ApJ* 996:43)**: Corrected the title (*"The Impact of Space Weather on Earth's Atmospheric Chemistry and Climate: Is $\mathrm{N}_2\mathrm{O}$ a Solution to the Faint Young Sun Paradox?"*), Table 2 $\mathrm{N}_2\mathrm{O}$ range ($7.7\times 10^{-17}\text{–}8.44\times 10^{-8}\text{ ppm}$ vs. old $10^{-10}\text{–}10^{-7}\text{ ppm}$), and Table 3 $\Delta T$ range ($+0.01\text{ to }+0.32\text{ K}$ vs. old $+0.19\text{ to }+0.32\text{ K}$) from the opened IOP article HTML.
3. **Panasenco (2026) `ISCCP_raw` dense-grid minimum**: Corrected $\min R_{\mathrm{crit}}$ across the dense $f_\tau \in [2, 2430]$ sweep for `ISCCP_raw` from $20.0$ (evaluated only at $9.5\text{ ppm}$) to $19.8$ (still $>15$).
4. **Bibliographic verification of `## Sources`**: Checked every entry directly against opened primary LaTeX/PDF/HTML/Crossref/arXiv files, correcting previously misstated titles, author lists, or DOIs for Yan et al. (2022, DOI `10.1029/2022GL100152`), Mak et al. (2023), Basinger et al. (2024), Goldblatt et al. (2024), and Panasenco (2026), and adding newly opened primary sources (Hren et al. 2009; Blake et al. 2010; Som et al. 2012, 2016; Marty et al. 2013; Avice et al. 2018; Wordsworth & Pierrehumbert 2013; Kanzaki & Murakami 2015).
5. **Earlier Physics Commons submissions**: Updated `## Comparison with known results` to record issue `#11852` (previous version of this submission) and confirm zero other submissions to PC-94.
