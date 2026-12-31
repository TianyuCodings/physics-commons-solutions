## Result

Across matched eddy-permitting/eddy-resolving versus Gent–McWilliams (GM) eddy-parameterized ocean and climate simulations—combining (i) direct 3D basin budgets computed on harmonized geographic polygons from three public Zenodo archives (paired HR-POP $1/10^\circ$ vs. LR-POP $1^\circ$+GM; standalone 3-member coupled EC-Earth3P-VHR $1/12^\circ$; and paired NAHosMIP coupled models HadGEM3-GC31-MM $0.25^\circ$ vs. LL $1^\circ$, MPI-ESM1-2-HR $0.4^\circ$ vs. LR $1.5^\circ$, and EC-Earth3 $1^\circ$), (ii) published paired FOCI/FOCI-VIKING10 ($1/10^\circ$ vs. $1/2^\circ$+GM) benchmarks, and (iii) an exact variational theorem for the thermal-wind AMOC scale depth—the resolved-eddy effect on Greenland meltwater distribution, deep convection, and AMOC weakening is quantified as follows:

1. **Amount and distribution of meltwater reaching deep-convection basins and the Subpolar Gyre (SPG) — separated strictly by physical quantity and experimental pairing:**
   - **Matched passive meltwater tracer at $1/10^\circ$ (no GM) vs. $1^\circ$ (GM) under identical forcing (HR-POP vs. LR-POP, `Zenodo 10.5281/zenodo.20355645`, SSP5-8.5 + CESM2-CISM2 $2.5\ \mathrm{Sv\cdot yr}$, year 2100; files `dye_HR_ann_0289.nc` vs. `dye_LR_ann_2170.nc`):** Replacing GM with explicit eddies at $1/10^\circ$ **reduces** passive Greenland meltwater in **all three deep-convection interiors ($>1500\ \mathrm{m}$)** by **$-12\%$ to $-29\%$** and in the total SPG ($45^\circ\mathrm{N}\text{–GSR}$) by **$-12.6\%$**, while enhancing shelf-to-interior retention and subtropical export:
     - **Labrador Sea deep interior ($>1500\ \mathrm{m}$):** $1.99\%$ (HR) vs. $2.78\%$ (LR) (**$-28.5\%$**; upper $0\text{–}200\ \mathrm{m}$: $0.49\%$ vs. $0.80\%$, **$-39.2\%$**; robust under an $800\ \mathrm{m}$ isobath threshold: $2.23\%$ vs. $3.27\%$, **$-31.9\%$**). Full Labrador Sea drops $-25.0\%$ ($3.68\%$ vs. $4.91\%$), while Labrador shelf ($<1500\ \mathrm{m}$) drops less ($1.69\%$ vs. $2.13\%$, $-20.5\%$), increasing the shelf-to-deep ratio by **$+11.1\%$** ($0.850$ vs. $0.765$).
     - **Irminger Sea deep interior ($>1500\ \mathrm{m}$):** $1.00\%$ (HR) vs. $1.14\%$ (LR) (**$-12.2\%$**; full Irminger Sea $1.43\%$ vs. $1.74\%$, **$-17.9\%$**).
     - **Nordic Seas deep interior ($>1500\ \mathrm{m}$):** $2.05\%$ (HR) vs. $2.58\%$ (LR) (**$-20.8\%$**; full Nordic Seas $3.80\%$ vs. $4.53\%$, **$-16.2\%$**), **yet deep ($>1200\ \mathrm{m}$) Nordic tracer is $7.4\times$ larger** in HR ($0.293\%$ vs. $0.040\%$; tracer mean depth $580\ \mathrm{m}$ vs. $383\ \mathrm{m}$).
     - **Total SPG ($45^\circ\mathrm{N}\text{–GSR}$) and SPNA:** SPG drops **$-12.6\%$** ($20.00\%$ vs. $22.88\%$); total SPNA (SPG + Nordic + Baffin Bay) drops **$-11.7\%$** ($27.34\%$ vs. $30.97\%$).
     - **Subtropical escape pathway:** Mid-Atlantic Bight rises **$+57.8\%$** ($3.80\%$ vs. $2.41\%$; $0\text{–}200\ \mathrm{m}$: $1.53\%$ vs. $0.86\%$, **$+78.8\%$**), and Subtropical Gyre ($15^\circ\text{–}45^\circ\mathrm{N}$) rises **$+10.5\%$** ($46.30\%$ vs. $41.91\%$) with **$+53.3\%$ more subsurface ($200\text{–}1200\ \mathrm{m}$) tracer** ($20.41\%$ vs. $13.31\%$) and $-39.4\%$ less deep ($>1200\ \mathrm{m}$) tracer ($6.04\%$ vs. $9.97\%$). The Martin–Biastoch STG/SPG ratio ($15^\circ\text{–}42^\circ\mathrm{N} / 42^\circ\text{–}66^\circ\mathrm{N}$) increases **$+23.0\%$** from **$1.337$ (LR)** to **$1.645$ (HR)** (and is $1.279$ in fixed-climate `dye_LR-nyf_ann_2170.nc`), independently confirming in POP the FOCI-VIKING10 ($1/10^\circ$) vs. FOCI ($1/2^\circ$+GM) routing shift of Martin & Biastoch (2023).
   - **Standalone coupled eddy-rich freshwater anomaly budget at $1/12^\circ$ (no coarse twin; EC-Earth3P-VHR, `Zenodo 10.5281/zenodo.15499526`, 3 members, $F = 0.0419\ \mathrm{Sv}$, years 12–21, mid-decade cumulative injection $21{,}817\ \mathrm{km^3}$, $S_{\mathrm{ref}} = 34.8\ \mathrm{psu}$):** Directly integrating 3D salinity-derived freshwater content anomalies ($\Delta\mathrm{FWC}$) on the same harmonized basin polygons gives: full northern cutout ($50^\circ\text{–}85^\circ\mathrm{N}$) $+11{,}098\pm 2{,}961\ \mathrm{km^3}$ ($50.9\pm 13.6\%$ of injected volume); SPG cutout ($50^\circ\mathrm{N}\text{–GSR}$) $+5{,}949\pm 2{,}174\ \mathrm{km^3}$ ($27.3\pm 10.0\%$); **Labrador deep interior ($>1500\ \mathrm{m}$)** $+1{,}015\pm 241\ \mathrm{km^3}$ ($4.7\pm 1.1\%$; full Labrador $+1{,}794\pm 283\ \mathrm{km^3}$, $8.2\pm 1.3\%$); **Irminger deep interior ($>1500\ \mathrm{m}$)** $+289\pm 112\ \mathrm{km^3}$ ($1.3\pm 0.5\%$, with a **$13.0\times$ shelf-to-interior $\Delta\mathrm{SSS}$ barrier**: $-0.362$ vs. $-0.028\ \mathrm{psu}$); and **Western Nordic Seas** $+2{,}597\pm 754\ \mathrm{km^3}$ ($11.9\pm 3.5\%$), of which **$72.4\%$ stays trapped on the shelf ($<1500\ \mathrm{m}$)** ($+1{,}881\pm 418\ \mathrm{km^3}$) and $+716\pm 338\ \mathrm{km^3}$ ($3.3\pm 1.5\%$) enters the deep interior. Because $\Delta\mathrm{FWC}$ is a coupled total salinity anomaly (combining runoff with circulation, salt-advection, and P–E feedbacks) and lacks a matched coarse-resolution hosing twin, **we do not compare it against POP passive dye to claim a resolution sign reversal in the Labrador Sea**.
   - **Matched coupled uniform-hosing surface freshening (`u03-hos`, NAHosMIP, `Zenodo 10.5281/zenodo.7643437`, years 41–50 minus years 1–10):** On the harmonized Labrador polygon, surface freshening $\Delta\mathrm{SSS}$ is **$1.84\times$ larger** in HadGEM3-GC31-MM ($0.25^\circ$, no GM) than LL ($1^\circ$, GM) ($-1.798$ vs. $-0.977\ \mathrm{psu}$) and **$1.95\times$ larger** in MPI-ESM1-2-HR ($0.4^\circ$) than LR ($1.5^\circ$) ($-1.016$ vs. $-0.521\ \mathrm{psu}$), reflecting coupled salinity-advection and convective-shutdown amplification rather than purely passive eddy routing.
   - **Explicitly open question at $\le 1/20^\circ$ vs. GM:** As explained by **Martin & Biastoch (2023, Sect. 3.2 & 4.2)**, $1/10^\circ$ resolves mesoscale eddies south of $\sim 50^\circ\mathrm{N}$ but remains eddy-permitting around Greenland, whereas Böning et al. (2016) found greater Labrador penetration at $1/20^\circ$ relative to a $1/4^\circ$ reference *without GM*. Because no matched same-quantity, same-forcing simulation comparing $\le 1/20^\circ$ against a GM-parameterized coarse twin exists in the open archives, whether passive meltwater entering the deep Labrador Sea at $\le 1/20^\circ$ exceeds a GM-parameterized baseline remains open (we therefore **do not** claim a non-monotonic three-regime law or Labrador sign reversal).

2. **Sign and magnitude of deep-water formation and AMOC weakening (resolved eddies vs. GM parameterization under comparable forcing and coupling):**
   - **Large-scale depth-space AMOC ($26.5^\circ\mathrm{N}$ / Atlantic maximum) — mixed sign and near-parity across most matched pairs, with strong amplification only when resolution alters the mean convective state:**
     - **FOCI-VIKING10 ($1/10^\circ$, no GM) vs. FOCI ($1/2^\circ$, GM $1000\ \mathrm{m^2\,s^{-1}}$), $0.05\ \mathrm{Sv}$ (Martin & Biastoch 2023, Table 2):** Under **forced** CORE-II conditions (yr 43–62), the $1/10^\circ$ nested run weakens *slightly less* than the GM run (**$-4.6$ vs. $-4.9\ \mathrm{Sv}$**, ratio $0.94\times$; $-26.9\%$ vs. $-35.5\%$). Under **coupled** PI conditions, the $1/10^\circ$ nest weakens $-1.5$ vs. $-1.8\ \mathrm{Sv}$ ($0.83\times$) over yr 43–62 and $-2.3$ vs. $-1.5\ \mathrm{Sv}$ ($1.53\times$, $-10.6\%$ vs. $-8.9\%$) over yr 51–100—within decadal variability; Martin & Biastoch conclude that $1/10^\circ$ eddies do not significantly alter the large-scale AMOC response magnitude.
     - **HR-POP ($1/10^\circ$, no GM) vs. LR-POP ($1^\circ$, GM) (Mehling & Dijkstra 2026, `Zenodo 20355645`):** Under SSP5-8.5 + CESM2-CISM2 ($2.5\ \mathrm{Sv\cdot yr}$, 2080–2099 at $26.5^\circ\mathrm{N}$), depth-space AMOC weakening is **similar at high and low resolution**: **$-0.587\ \mathrm{Sv}$** (published $-0.6\pm 0.2\ \mathrm{Sv}$) in HR-POP vs. **$-0.529\ \mathrm{Sv}$** ($-0.5\pm 0.1\ \mathrm{Sv}$) in LR-POP ($1.11\times$, overlapping within uncertainty). Under fixed NYF $0.1\ \mathrm{Sv}$ forcing (yr 21–25 at $26.5^\circ\mathrm{N}$), weakening is **$-2.972$ vs. $-2.517\ \mathrm{Sv}$** ($1.18\times$).
     - **MPI-ESM1-2-HR ($0.4^\circ$, Redi $\le 250$) vs. LR ($1.5^\circ$, Redi $\le 1000$) (`g01-hos`, NAHosMIP, `Zenodo 7643437`, referenced to hosing years 1–5 because `piControl` `msftyz` is absent from the archive):** At $26.5^\circ\mathrm{N}$, weakening is $-3.33\ \mathrm{Sv}$ ($-20.1\%$) vs. $-2.94\ \mathrm{Sv}$ ($-14.8\%$, $1.36\times$ fractional) over yr 41–50, and $-2.69\ \mathrm{Sv}$ ($-16.3\%$) vs. $-2.21\ \mathrm{Sv}$ ($-11.1\%$, $1.46\times$ fractional) over yr 91–100; note Jackson et al. (2023, Sect. 3.1) emphasize that MPI-HR and MPI-LR have similar actual grid spacing in the subpolar North Atlantic.
     - **HadGEM3-GC31-MM ($0.25^\circ$, no GM) vs. LL ($1^\circ$, GM $\le 1000$) (`g01-hos`, NAHosMIP, `Zenodo 7643437`, referenced to years 1–5):** This is the one matched pair displaying large $26.5^\circ\mathrm{N}$ amplification—weakening **$-7.09\ \mathrm{Sv}$ ($-43.8\%$) vs. $-3.08\ \mathrm{Sv}$ ($-20.3\%$)** by yr 91–100 (**$2.30\times$**; already $-2.34$ vs. $-0.70\ \mathrm{Sv}$, $3.34\times$, at yr 11–20), raising Greenland-vs-uniform efficiency $\eta_{\mathrm{GH/UH}}$ by $+37.0\%$ from $1.23$ to $1.68$. Live integration of the archived MLD grids ties this to a major baseline deep-convection difference: MM has $10.2\times$ larger initial Labrador excess ventilated volume $V_{>500}^{\mathrm{ex}}$ ($189.6$ vs. $18.6\times 10^3\ \mathrm{km^3}$; total $V_{\mathrm{MLD}>500}$ $331.8$ vs. $76.3\times 10^3\ \mathrm{km^3}$, $4.35\times$). Even so, Jackson et al. (2023, Sect. 4.1.2 & 4.3) show that $1^\circ$ CESM2 weakens more strongly under `g01-hos` than $0.25^\circ$ HadGEM3-MM, proving that horizontal resolution alone does not dictate coupled AMOC sensitivity across models.
   - **Subpolar density-space overturning ($\sim 60^\circ\mathrm{N}$) and regional deep-water formation — stronger regional divergence and meridional attenuation to $26.5^\circ\mathrm{N}$:**
     - **POP subpolar selectivity (mechanism credited to Mehling & Dijkstra 2026, Sect. 3.1 & 3.3, Figs. 3 & S4; verified on harmonized polygons here):** While $26.5^\circ\mathrm{N}$ weakening is similar across resolutions, Mehling & Dijkstra (2026) found that OSNAP density-space overturning weakens more strongly in HR-POP (**$-0.91\ \mathrm{Sv}$, $-13.2\%$**) than LR-POP (**$-0.49\ \mathrm{Sv}$, $-4.0\%$**, $1.84\times$ in Sv, $3.33\times$ in $\%$), driven specifically by **OSNAP-East** ($-0.97\ \mathrm{Sv}$, $-14.7\%$ in HR vs. $+0.26\ \mathrm{Sv}$ in LR; with GSR overflow $-0.70\ \mathrm{Sv}$, $-13.8\%$ vs. $+0.12\ \mathrm{Sv}$) and **March mixed-layer shoaling in the Nordic Seas in HR-POP that is absent in LR-POP** (harmonized polygon: Nordic $-14.4\ \mathrm{m}$ [$-10.6\%$] in HR vs. $-1.6\ \mathrm{m}$ [$-0.7\%$] in LR; Labrador deep interior $-25.3\ \mathrm{m}$ [$-15.3\%$] vs. $-27.3\ \mathrm{m}$ [$-19.4\%$]).
     - **EC-Earth3P-VHR ($1/12^\circ$) meridional attenuation and ventilation loss:** Subpolar $\sigma_0$-space overturning at $60.2^\circ\mathrm{N}$ weakens **$-1.84\pm 0.29\ \mathrm{Sv}$ ($-10.6\%$, $-44.0\ \mathrm{Sv/Sv}$)** while $45^\circ\mathrm{N}$ $z$-space weakens $-1.24\pm 0.07\ \mathrm{Sv}$ ($-9.6\%$) and $26.5^\circ\mathrm{N}$ $z$-space weakens **$-0.69\pm 0.03\ \mathrm{Sv}$ ($-4.7\%$, $-16.6\ \mathrm{Sv/Sv}$)**—a **$2.66\times$ meridional attenuation** from subpolar density space to subtropical depth space. Moreover, **$37.8\%$** of Martin-Martinez et al.'s (2026) fixed-isopycnal peak drop ($-2.964\ \mathrm{Sv}$, $-19.9\%$ at $60.21^\circ\mathrm{N}, 1027.50\ \mathrm{kg\,m^{-3}}$) is isopycnal lightening ($\Delta\sigma_0 = -0.02\ \mathrm{kg\,m^{-3}}$). In March MLD, Labrador Sea shoals $-100.7\pm 17.4\ \mathrm{m}$ ($-31.8\%$) and accounts for **$94.3\%$** of the SPG's excess deep-ventilation loss $V_{>500}^{\mathrm{ex}}$ ($70.24 \to 21.38$ out of $83.12 \to 31.30\times 10^3\ \mathrm{km^3}$; **$88.9\%$** of total $V_{\mathrm{MLD}>500}$ loss).
   - **De-confounding background controls:** Interactive atmospheric coupling damps large-scale AMOC weakening by **$2.72\times$ (GM) to $3.07\times$ ($1/10^\circ$)** (Martin & Biastoch 2023, yr 43–62), and 21st-century SSP5-8.5 warming damps $26.5^\circ\mathrm{N}$ meltwater AMOC weakening by **$5.06\times$ (HR $0.1\ \mathrm{Sv}$) and $4.76\text{–}5.11\times$ (LR)** (Mehling & Dijkstra 2026). Both confounders far exceed the pure $1/10^\circ$ vs. GM resolution difference at $26.5^\circ\mathrm{N}$.

3. **Proved mathematical mechanism (Theorem 1 — Exact First-Variation Thermal-Wind Scale-Depth Kernel):** For the De Boer et al. (2010) / Bonan et al. (2025) overturning scale depth $H[\Delta_y\rho]$, the exact first variation (Fréchet derivative on $C([0, D])$ and $L^p([0, D])$, $p>1$; Gâteaux derivative on $L^1([0, D])$) is
   $$\delta H = \frac{1}{\Delta_y\rho_0(H_0)}\int_0^D K(z; H_0, D)\,\delta(\Delta_y\rho(z))\,dz, \qquad K(z; H_0, D) = \begin{cases} -z/D, & 0 \le z < H_0, \\ 1 - z/D, & H_0 < z \le D. \end{cases}$$
   Because $K(z) < 0$ above $H_0$ and jumps by $+1$ to $K(z) > 0$ below $H_0$, **shallow meltwater ($z_{\mathrm{mix}} < z_{\mathrm{crit}} = D(1 - \sqrt{1 - 2H_0/D}) > H_0$) cannot shoal $H$** (it weakly deepens $H$). Large $H^2$-driven AMOC weakening requires either deep freshwater penetration below $z_{\mathrm{crit}}$ or convective-shutdown subsurface densification above $H_0$, and scales inversely with $\Delta_y\rho_0(H_0)$—which triples ($3.10\times$) under SSP5-8.5 warming in HR-POP and is $2.39\times$ stiffer in HR-POP than LR-POP, reproducing exact HR-POP NYF scale-depth shoaling ($-39.18\ \mathrm{m}$ exact vs. $-39.52\ \mathrm{m}$ kernel, $0.87\%$ error) and explaining why HR-POP SSP5-8.5 shoaling collapses to $-1.03\ \mathrm{m}$ while LR-POP still shoals $-22.19\ \mathrm{m}$.

---

## Claim

partial result

---

## Which open part

Physics Commons problem **PC-005191** (`PC-5191`) asks: *Under comparable Greenland runoff and background forcing, how does explicitly resolving the eddies change the amount and distribution of meltwater that reaches the Labrador, Irminger, and Nordic seas and the subpolar gyre? Determine the sign and magnitude of the resulting difference in deep-water formation and AMOC weakening relative to models that represent eddy transport by a parameterization.*

This submission resolves three concrete gaps left open across Wunderling et al. (2024), Martin & Biastoch (2023), Martin-Martinez et al. (2026), Jackson et al. (2023), and Mehling & Dijkstra (2026):

1. **Direct 3D basin-by-basin inventories on explicit, harmonized polygons and reproducible code:** Mehling & Dijkstra (2026) archived 3D passive Greenland dye snapshots for paired HR-POP ($1/10^\circ$) and LR-POP ($1^\circ$+GM) without integrating basin fractions or vertical depth bands, and Martin-Martinez et al. (2026) archived 3-member 3D salinity and March MLD fields for coupled EC-Earth3P-VHR ($1/12^\circ$) without computing 3D basin freshwater content ($\Delta\mathrm{FWC}$), deep-vs-shelf splits, or ventilated-volume ($V_{>500}$) losses. We define exact harmonized polygons and depth/bathymetry bounds, implement the full integration code in `verify.py` (executing live native-grid integration offline for LR-POP and NAHosMIP, and supporting direct raw-NetCDF cross-checks across all three Zenodo archives), and quantify every basin budget consistently.
2. **Quantitative reconciliation of subpolar density-space vs. subtropical depth-space AMOC diagnostics:** Using the archived EC-Earth3P-VHR streamfunctions, we quantify the $2.66\times$ meridional attenuation from $60.2^\circ\mathrm{N}\ \sigma_0$ to $26.5^\circ\mathrm{N}\ z$ and prove that $37.8\%$ of the fixed-isopycnal peak drop ($-2.964\ \mathrm{Sv}$) is water-mass lightening, while synthesizing all matched paired-resolution AMOC runs (FOCI forced & coupled, POP SSP5-8.5 & NYF, NAHosMIP HadGEM3 & MPI) alongside published atmospheric-coupling and warming-stratification damping factors.
3. **Exact variational physics of vertical meltwater penetration and warming stiffening:** We prove **Theorem 1** (and Corollaries 1–2), deriving the exact first-variation kernel $K(z; H_0, D)$ (Fréchet on $C([0,D])$ / $L^p$, $p>1$; Gâteaux on $L^1$) and critical mixing depth $z_{\mathrm{crit}} > H_0$ governing how vertical meltwater distribution and background stratification $\Delta_y\rho_0(H_0)$ control the thermal-wind AMOC scale-depth response.

**Why this is a `partial result` rather than a `full solution`:** Two essential paired experiments do not yet exist in the open literature or public archives:
- **No matched $\le 1/20^\circ$ vs. GM-parameterized twin:** As Martin & Biastoch (2023, Sect. 3.2 & 4.2) noted, $1/10^\circ$ still under-resolves high-latitude subpolar eddies ($L_d \approx 7\text{–}10\ \mathrm{km}$, requiring $\sim 2\text{–}3\ \mathrm{km}$ / $\le 1/20^\circ$; Wunderling et al. 2024; Martin-Martinez et al. 2025), whereas Böning et al. (2016) compared $1/20^\circ$ to $1/4^\circ$ *without GM*, and VIKING20X ($1/20^\circ$, Schiller-Weiss et al. 2024) has no GM coarse twin. Thus, the sign and magnitude of passive meltwater penetration into deep convection regions at $\le 1/20^\circ$ relative to a GM-parameterized model under identical forcing remains open.
- **No matched coupled eddy-rich ($\le 1/12^\circ$) vs. coarse ($1^\circ$+GM) hosing twin:** EC-Earth3P-VHR ($1/12^\circ$, 21 yr, control-1950) lacks an identically forced coarse EC-Earth3P-LR hosing twin; HR-POP vs. LR-POP is ocean-only; and FOCI-VIKING10 vs. FOCI uses a regional $1/10^\circ$ nest with a coarse atmosphere. A full solution requires a multi-model ensemble of matched coupled global hosing simulations spanning $1^\circ$+GM through $\le 1/20^\circ$ under identical forcing and passive tracers.

---

## Derivation

We separate **(A)** the mathematically proved variational theorem (Theorem 1 and Corollaries 1–2), **(B)** explicit basin polygon, depth, bathymetry, and area definitions used identically in our integration engine, and **(C)** direct primary-archive quantifications from the three public Zenodo repositories alongside published paired benchmarks.

### A. Proved GFD Result — Theorem 1 (Exact First-Variation Thermal-Wind Scale-Depth Kernel)

In the thermal-wind AMOC framework of De Boer et al. (2010, Eq. 8), Bonan et al. (2025), and Mehling & Dijkstra (2026, Sect. 2.3), the overturning transport scales as
$$\Psi = C\,\frac{g}{\rho_0 f_0}\,\overline{\Delta_y\rho}\,H^2, \qquad \frac{\delta\Psi}{\Psi_0} = \frac{\delta\overline{\Delta_y\rho}}{\overline{\Delta_y\rho}_0} + 2\,\frac{\delta H}{H_0} + O(\delta^2), \tag{1}$$
where $\Delta_y\rho(z) \equiv \rho_N(z) - \rho_S(z)$ is the North-minus-South Atlantic vertical density contrast profile on $z \in [0, D]$ ($z$ positive downward), $\overline{\Delta_y\rho}$ denotes Mehling & Dijkstra's (2026) $0\text{–}2000\ \mathrm{m}$ thickness-weighted mean density contrast, $I(z) \equiv \int_0^z \Delta_y\rho(u)\,du$, and the overturning scale depth $H = H[\Delta_y\rho] \in (0, D)$ is defined implicitly by
$$I(H) = \bar{I} \equiv \frac{1}{D}\int_0^D I(z)\,dz. \tag{2}$$

**Statement.** Assume $\Delta_y\rho_0 \in C([0, D])$ has a simple first crossing $H_0 = H[\Delta_y\rho_0] \in (0, D)$, i.e., $I_0(z) \neq \bar{I}_0$ for all $z \in [0, H_0)$ and $\Delta_y\rho_0(H_0) \neq 0$. Then:
1. *(Exact Fubini identity)* For any integrable $\Delta_y\rho$, Eq. (2) is identically equivalent to
   $$\int_0^H \Delta_y\rho(z)\,dz = \int_0^D \left(1 - \frac{z}{D}\right)\Delta_y\rho(z)\,dz. \tag{3}$$
2. *(Exact first variation — Gâteaux on $L^1([0, D])$; Fréchet on $C([0, D])$ and $L^p([0, D])$, $p > 1$)* For any perturbation $g \equiv \delta(\Delta_y\rho) \in L^1([0, D])$, the directional (Gâteaux) derivative $\delta H = \left.\frac{d}{d\epsilon} H[\Delta_y\rho_0 + \epsilon g]\right|_{\epsilon=0}$ exists and equals
   $$\delta H = \frac{1}{\Delta_y\rho_0(H_0)} \int_0^D K(z; H_0, D)\,\delta(\Delta_y\rho(z))\,dz, \qquad K(z; H_0, D) = \begin{cases} -\dfrac{z}{D}, & 0 \le z < H_0, \\[6pt] 1 - \dfrac{z}{D}, & H_0 < z \le D, \end{cases} \tag{4}$$
   which is strictly negative on $(0, H_0)$, strictly positive on $(H_0, D)$, and has a unit jump discontinuity $[K]_{H_0^-}^{H_0^+} = +1$ at $z = H_0$. Restricted to $C([0, D])$ or $L^p([0, D])$ ($p > 1$), $H[\cdot]$ is Fréchet differentiable with this exact derivative (on $L^1([0, D])$, $H$ is Gâteaux but not Fréchet differentiable, as narrow spikes $g_n = \epsilon_n\eta_n^{-1}\mathbf{1}_{[H_0-\eta_n,H_0]}$ with $\eta_n \ll \epsilon_n$ pin $H[\Delta_y\rho_0+g_n] - H_0 = O(\eta_n) = o(\epsilon_n)$).

**Proof.** Integrating the right-hand side of Eq. (2) by parts (equivalently applying Fubini's theorem to $\int_0^D \int_0^z \Delta_y\rho(u)\,du\,dz$):
$$\frac{1}{D}\int_0^D I(z)\,dz = \frac{1}{D}\Bigl[z\,I(z)\Bigr]_0^D - \frac{1}{D}\int_0^D z\,\Delta_y\rho(z)\,dz = \int_0^D \left(1 - \frac{z}{D}\right)\Delta_y\rho(z)\,dz,$$
establishing Eq. (3). For $g \in L^1([0, D])$ and $\Delta_y\rho_\epsilon = \Delta_y\rho_0 + \epsilon g$, define $F_\epsilon(z) \equiv \int_0^z \Delta_y\rho_\epsilon(u)\,du - \int_0^D (1 - u/D)\Delta_y\rho_\epsilon(u)\,du$. Because $\|F_\epsilon - F_0\|_\infty \le 2|\epsilon|\,\|g\|_{L^1} \to 0$ uniformly on $[0, D]$, $F_0(z) \neq 0$ on $[0, H_0)$, and $F_0'(H_0) = \Delta_y\rho_0(H_0) \neq 0$, the intermediate value theorem implies that for sufficiently small $|\epsilon|$ the first root $H_\epsilon$ satisfies $H_\epsilon \to H_0$ as $\epsilon \to 0$. Subtracting $F_0(H_0) = 0$ from $F_\epsilon(H_\epsilon) = 0$ gives
$$\int_{H_0}^{H_\epsilon} \Delta_y\rho_0(u)\,du + \epsilon\int_{H_0}^{H_\epsilon} g(u)\,du = \epsilon\int_0^D K(u; H_0, D)\,g(u)\,du.$$
By continuity of $\Delta_y\rho_0$ at $H_0$, $\int_{H_0}^{H_\epsilon}\Delta_y\rho_0(u)\,du = [\Delta_y\rho_0(H_0) + o(1)](H_\epsilon - H_0)$; by absolute continuity of the Lebesgue integral, $\int_{H_0}^{H_\epsilon} g(u)\,du \to 0$ as $H_\epsilon \to H_0$. Dividing by $\epsilon$ and letting $\epsilon \to 0$ yields Eq. (4) for every $g \in L^1([0, D])$. On $L^p([0, D])$ ($p > 1$), Hölder's inequality bounds $|\int_{H_0}^{H_\epsilon} g\,du| \le |H_\epsilon - H_0|^{1-1/p}\|g\|_{L^p} = O(\|g\|_{L^p}^{2-1/p}) = o(\|g\|_{L^p})$ uniformly in $g$ (and likewise $O(\|g\|_\infty^2)$ on $C([0, D])$), establishing Fréchet differentiability. $\square$

**Corollary 1 (Critical Mixing-Depth Sign Reversal).** For a fixed vertically integrated buoyancy loss $B = \int_0^{z_{\mathrm{mix}}} \delta(\Delta_y\rho)\,dz < 0$ mixed uniformly across $[0, z_{\mathrm{mix}}]$ so that $\delta(\Delta_y\rho) = (B/z_{\mathrm{mix}})\,\mathbf{1}_{[0, z_{\mathrm{mix}}]}(z)$ with $\Delta_y\rho_0(H_0) > 0$, Eq. (4) evaluates in closed form to:
$$\delta H(z_{\mathrm{mix}}) = \frac{B}{\Delta_y\rho_0(H_0)} \begin{cases} -\dfrac{z_{\mathrm{mix}}}{2D} > 0, & 0 < z_{\mathrm{mix}} \le H_0, \\[10pt] 1 - \dfrac{H_0}{z_{\mathrm{mix}}} - \dfrac{z_{\mathrm{mix}}}{2D}, & H_0 < z_{\mathrm{mix}} \le D. \end{cases} \tag{5}$$
Setting $1 - H_0/z_{\mathrm{mix}} - z_{\mathrm{mix}}/(2D) = 0$ gives the unique critical penetration depth
$$z_{\mathrm{crit}} = D\!\left(1 - \sqrt{1 - \frac{2H_0}{D}}\right) = H_0 + \frac{H_0^2}{2D} + O\!\left(\frac{H_0^3}{D^2}\right) > H_0 \qquad \left(H_0 < \frac{D}{2}\right). \tag{6}$$
Hence: (i) purely shallow meltwater ($z_{\mathrm{mix}} < z_{\mathrm{crit}}$) yields $\delta H > 0$ and cannot activate the quadratic $2\,\delta H/H_0$ shoaling mechanism; (ii) penetration below $z_{\mathrm{crit}}$ switches $\delta H < 0$ sharply; and (iii) subsurface densification ($\delta\Delta_y\rho > 0$) in $(0, H_0)$ upon convective shutdown multiplies $K(z) < 0$ to drive $\delta H < 0$ directly.

**Corollary 2 (Stratification Stiffening Attenuation).** For any fixed perturbation $\delta(\Delta_y\rho)$, $|\delta H| \propto 1/|\Delta_y\rho_0(H_0)|$. Greenhouse warming shoals $H_0$ upward into the steeper upper pycnocline where $\Delta_y\rho_0(H_0)$ is larger, mechanically stiffening $H$ against meltwater perturbations.

*Direct numerical test on analytical and POP profiles (`verify.py` Part 1):*
- On $\Delta_y\rho_0(z) = e^{-z/1000\ \mathrm{m}}$ ($D = 5000\ \mathrm{m}$, $H_0 = 1616.20\ \mathrm{m}$, $z_{\mathrm{crit}} = 2027.12\ \mathrm{m}$), Eq. (4) matches centered finite-difference Fréchet derivatives to relative error $\le 7.37\times 10^{-5}$.
- Evaluated directly on the archived discrete HR-POP and LR-POP density contrast profiles (`Zenodo 20355645`, `profiles/density_profiles_*.nc`, integrated over archived levels $z \in [z_0=5.0062\ \mathrm{m},\, D=5625\ \mathrm{m}]$):

| POP Experiment Pair | $H_0$ (m) | $\Delta_y\rho_0(H_0)$ ($\mathrm{kg\,m^{-3}}$) | Exact $\delta H$ (m) | Kernel $\delta H_{\mathrm{ker}}$ (m) | Above $H_0$ (m) | Below $H_0$ (m) | $\Delta\Psi_{\Delta\rho}$ (Sv) | $\Delta\Psi_H$ (Sv) | $\Delta\Psi_{\mathrm{TWB}}$ (Sv) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HR-POP NYF ($0.1\ \mathrm{Sv}$ vs. Ctrl) | 1165.1 | 0.1229 | $-39.18$ | $-39.52$ ($0.87\%$ err) | $-13.50$ | $-26.01$ | $-0.23$ | $-3.32$ | $-3.53$ |
| HR-POP SSP5-8.5 (Melt vs. Ref) | 797.3 | 0.3805 | $-1.03$ | $-0.80$ | $+3.64$ | $-4.43$ | $-1.04$ | $-0.06$ | $-1.10$ |
| LR-POP NYF ($0.1\ \mathrm{Sv}$ vs. Ctrl) | 1277.1 | 0.1702 | $-62.91$ | $-57.90$ | $+18.98$ | $-76.88$ | $-1.09$ | $-1.97$ | $-2.96$ |
| LR-POP SSP5-8.5 (Melt vs. Ref) | 964.9 | 0.1591 | $-22.19$ | $-19.03$ | $+5.37$ | $-24.40$ | $-0.27$ | $-0.40$ | $-0.66$ |
| LR-POP NYF (Melt vs. Init) | 1547.9 | 0.0754 | $-122.01$ | $-139.02$ | $-69.63$ | $-69.39$ | $+1.11$ | $-3.51$ | $-2.57$ |

Under SSP5-8.5 warming in HR-POP, $\Delta_y\rho_0(H_0)$ **triples** ($0.1229 \to 0.3805\ \mathrm{kg\,m^{-3}}$, **$3.10\times$ stiffening**) and is **$2.39\times$ stiffer** than in LR-POP SSP5-8.5 ($0.1591\ \mathrm{kg\,m^{-3}}$). Above-$H_0$ freshening in HR-POP SSP5-8.5 contributes $\delta H_{\mathrm{abv}} = +3.64\ \mathrm{m}$ (deepening), nearly cancelling $\delta H_{\mathrm{blw}} = -4.43\ \mathrm{m}$ so $\Delta\Psi_H$ collapses to $-0.06\ \mathrm{Sv}$, whereas LR-POP SSP5-8.5 still shoals $-22.19\ \mathrm{m}$ ($21.5\times$ larger). On the real HR-POP profiles, a fixed $B = -100\ \mathrm{kg\,m^{-2}}$ buoyancy loss flips sign across $z_{\mathrm{crit}} = 864\ \mathrm{m}$ (SSP5-8.5: $+18.7\ \mathrm{m}$ at $z_{\mathrm{mix}}=800\ \mathrm{m}$ $\to$ $-68.9\ \mathrm{m}$ at $1200\ \mathrm{m}$) and $z_{\mathrm{crit}} = 1320\ \mathrm{m}$ (NYF: $+95.7\ \mathrm{m}$ at $1200\ \mathrm{m}$ $\to$ $-211.8\ \mathrm{m}$ at $2000\ \mathrm{m}$).

---

### B. Explicit Basin Polygon, Depth, Bathymetry, and Area Definitions

Every basin metric in this submission is computed by the exact same geometric and integration functions implemented in `verify.py` (`points_in_polygon`, `depth_overlap_weights`, `spherical_cell_area`, `regular_latlon_cell_area`, `summarize_pop_2d`, `summarize_nahosmip_na`, plus raw-NetCDF readers `compute_pop_from_nc`, `compute_vhr_from_nc`, `compute_nahosmip_from_nc`). Longitudes are wrapped to $[-180^\circ, 180^\circ)$; wet-cell masks and bathymetry follow each archive's native vertical grid:

| Basin Key | Exact `(lon_degE, lat_degN)` Polygon Vertices (Closed Cycle) | HR-POP Area ($10^6\ \mathrm{km^2}$) | LR-POP Area ($10^6\ \mathrm{km^2}$) | VHR Area ($10^6\ \mathrm{km^2}$) |
|---|---|---:|---:|---:|
| `Labrador_all` | `(-64,66), (-52,66), (-44,60), (-44,53), (-55,52), (-64,58)` | 1.291 | 1.294 | 1.295 |
| `Irminger_all` | `(-44,66), (-24,66), (-23,64), (-31,58), (-44,58)` | 0.732 | 0.727 | 0.731 |
| `IcelandBasin` | `(-31,58), (-23,64), (-12,64), (-12,56), (-31,56)` | 0.788 | 0.790 | 0.790 |
| `Nordic_all` | `(-30,66), (-20,65), (-5,62), (15,62), (20,80), (-30,80)` | 2.490 | 2.471 | 2.503 |
| `Nordic_W` | `(-30,66), (-20,65), (-5,62), (0,62), (0,80), (-30,80)` | — | — | 1.468 |
| `BaffinBay` | `(-82,66), (-50,66), (-50,80), (-82,80)` | 0.868 | 0.868 | 0.771 |
| `SPG_45N_GSR` | `(-68,45), (-5,45), (-5,62), (-20,65), (-30,66), (-64,66), (-64,58), (-68,48)` | 7.533 | 7.453 | 7.568 |
| `SPG_50_GSR` | `(-68,50), (0,50), (0,62), (-5,62), (-20,65), (-30,66), (-64,66), (-64,58)` | — | — | 5.418 |
| `MidAtlBight` | `(-76,35), (-55,35), (-55,45), (-76,45)` | 1.697 | 1.633 | — |
| `STG_15N_45N` | `(-82,15), (-10,15), (-5.5,36), (-5.5,45), (-78,45), (-82,25)` | 20.960 | 21.002 | — |
| `MB_SPG_42_66N` | `(-72,42), (-5,42), (-5,62), (-20,65), (-30,66), (-64,66), (-64,58), (-72,45)` | 9.198 | 9.118 | — |
| `MB_STG_15_42N` | `(-82,15), (-10,15), (-5.5,36), (-5.5,42), (-76,42), (-82,25)` | 19.274 | 19.293 | — |
| `Full_50_85N` | `(-78,50), (0,50), (0,85), (-78,85)` | — | — | 8.292 |

*Composite masks, vertical bands, bathymetry, and area conventions:*
- `SPNA_total` $= \text{SPG\_45N\_GSR} \cup \text{Nordic\_all} \cup \text{BaffinBay}$ (HR $10.890\times 10^6\ \mathrm{km^2}$, LR $10.791\times 10^6\ \mathrm{km^2}$). Open-basin areas agree across HR-POP, LR-POP, and EC-Earth3P-VHR to within $0.2\text{–}1.2\%$ across `Labrador_all`, `Irminger_all`, `IcelandBasin`, `Nordic_all`, and `SPG_45N_GSR` (note that VHR's `Nordic_all` and `SPG_45N_GSR` areas come from its wider `mlotst` grid, whereas `BaffinBay` on the smaller `so` cutout is clipped at $78^\circ\mathrm{W}$ and is $11.2\%$ smaller: $0.771$ vs. $0.868\times 10^6\ \mathrm{km^2}$; `Irminger_all` and `IcelandBasin` also have a tiny $0.010$ / $0.006\times 10^6\ \mathrm{km^2}$ boundary overlap with `Nordic_all` across the GSR line).
- **Vertical depth intervals:** Every 3D column integral is partitioned into $[0, 200]\ \mathrm{m}$, $[200, 1200]\ \mathrm{m}$, and $[1200, \infty)\ \mathrm{m}$ using exact partial-cell overlap weights $w_k(z_{\mathrm{lo}}, z_{\mathrm{hi}}) = \max(0, \min(z_{\mathrm{bot},k}, z_{\mathrm{hi}}) - \max(z_{\mathrm{top},k}, z_{\mathrm{lo}}))$, ensuring exact partition of unity $\sum_b w_k^{(b)} = \Delta z_k$.
- **POP bathymetry and wet mask (correcting a subtle vertical-grid mismatch in the prior submission):** The POP2$\alpha$ dye runs (`dye_HR_ann_0289.nc`, `dye_LR_ann_2170.nc`, `dye_LR-nyf_ann_2170.nc`) have 42 vertical levels (`grid/in_depths.42.dat`) in HR and 40 levels (`grid/in_depths.40.dat`) in LR, whereas the auxiliary files `grid_tx0.1v2.nc` and `grid_gx1v6.nc` carry newer 62/60-level CESM1 `KMT` indices (where level 23 is $259.2\ \mathrm{m}$ vs. $1501.2\ \mathrm{m}$ in `in_depths.42.dat`). Indexing 42/40-level depths with 62/60-level `KMT` misclassified the $259\text{–}1500\ \mathrm{m}$ continental slope as $>1500\ \mathrm{m}$ deep interior and dropped 662 wet LR coastal cells. Here we define the wet ocean surface mask by `HMXL_Ref > 0` (exact zero mismatch with surface `|DYE| > 0`), native column bottom depth `ht` from the deepest nonzero layer on `in_depths.42.dat`/`in_depths.40.dat` (note: because POP `DYE` carries no land `_FillValue`, this proxy relies on tracer having reached the bottom; in LR Labrador only 1 deep cell where dye has not yet reached $1500\ \mathrm{m}$ is placed in `ht < 1500 m`, and `dye_LR-nyf` reuses the SSP5-8.5 `ht_lr` mask so shelf/deep footprints are identical), and cell areas from `TAREA` ($\times 10^{-4}\ \mathrm{m^2}$). Deep interior vs. shelf masks split at `ht >= 1500 m` vs. `ht < 1500 m` (with an `800 m` sensitivity check `Labrador_deep800`).
- **EC-Earth3P-VHR areas, bathymetry, and FWC:** Because subsetted NetCDF `lat_bnds`/`lon_bnds` corner metadata are corrupted, cell areas are computed directly via the spherical curvilinear metric $|\partial_i \mathbf{r} \times \partial_j \mathbf{r}|$ (verified to $<10^{-4}$ on an analytical spherical cap), bottom depth `ht` is taken from the deepest valid `so > 0` layer in `lev_bnds`, and $\Delta\mathrm{FWC} = \int -(S_{\mathrm{hos}} - S_{\mathrm{ctrl}})/S_{\mathrm{ref}}\,dV$ with $S_{\mathrm{ref}} = 34.8\ \mathrm{psu}$.
- **NAHosMIP 1°×1° areas and ventilated volumes:** Exact spherical-zone cell areas $R^2 \Delta\lambda[\sin(\phi+\Delta\phi/2)-\sin(\phi-\Delta\phi/2)]$; March deep-convection volumes are reported both as excess depth above $500\ \mathrm{m}$, $V_{>500}^{\mathrm{ex}} = \int \max(\mathrm{MLD}-500, 0)\,dA$, and as total column volume where $\mathrm{MLD} > 500\ \mathrm{m}$, $V_{\mathrm{MLD}>500} = \int_{\mathrm{MLD}>500} \mathrm{MLD}\,dA$.

---

### C. Direct Multi-Model Archive Quantifications

#### 1. Paired HR-POP ($1/10^\circ$, no GM) vs. LR-POP ($1^\circ$, GM) — `Zenodo 10.5281/zenodo.20355645`
Integrating `dye_snapshots/dye_HR_ann_0289.nc`, `dye_snapshots/dye_LR_ann_2170.nc`, and `dye_snapshots/dye_LR-nyf_ann_2170.nc` (global inventories $73{,}630.7$, $73{,}031.6$, and $65{,}148.6\ \mathrm{km^3}$ vs. $2.5\ \mathrm{Sv\cdot yr} = 78{,}894\ \mathrm{km^3}$ cumulative injection; live integration of all 10,751 native LR-POP wet North Atlantic cells executes directly inside `verify.py` Part 2 with `0.00e+00` discrepancy against raw NetCDF):

| Basin / Depth Layer | HR-POP $1/10^\circ$ SSP5-8.5 (% global) | LR-POP $1^\circ$ SSP5-8.5 (% global) | Relative Change (HR vs. LR) | HR $0\text{–}200\ \mathrm{m}$ (%) | LR $0\text{–}200\ \mathrm{m}$ (%) | LR-POP NYF (`dye_LR-nyf_ann_2170.nc`) |
|---|---:|---:|---:|---:|---:|---:|
| Labrador (all) | 3.68% | 4.91% | $-25.0\%$ | 1.86% | 2.60% | 5.43% |
| **Labrador deep ($>1500\ \mathrm{m}$)** | **1.99%** | **2.78%** | **$-28.5\%$** | 0.49% | 0.80% ($-39.2\%$) | 3.35% |
| Labrador shelf ($<1500\ \mathrm{m}$) | 1.69% | 2.13% | $-20.5\%$ | 1.37% | 1.80% | 2.08% |
| *Labrador deep ($>800\ \mathrm{m}$ check)* | *2.23%* | *3.27%* | ***$-31.9\%$*** | *0.60%* | *1.11%* | *3.85%* |
| Irminger (all) | 1.43% | 1.74% | $-17.9\%$ | 0.51% | 0.61% | 2.07% |
| **Irminger deep ($>1500\ \mathrm{m}$)** | **1.00%** | **1.14%** | **$-12.2\%$** | 0.22% | 0.21% | 1.44% |
| Nordic (all) | 3.80% | 4.53% | $-16.2\%$ | 1.87% | 1.90% | 2.82% |
| **Nordic deep ($>1500\ \mathrm{m}$)** | **2.05%** | **2.58%** | **$-20.8\%$** | 0.67% | 0.80% | 1.57% |
| *Nordic deep ($>1200\ \mathrm{m}$ layer)* | *0.293%* | *0.040%* | ***$7.4\times$*** | — | — | *0.102%* |
| **Total SPG ($45^\circ\mathrm{N}\text{–GSR}$)** | **20.00%** | **22.88%** | **$-12.6\%$** | 8.21% | 9.49% | 25.63% |
| Total SPNA (SPG + Nordic + Baffin) | 27.34% | 30.97% | $-11.7\%$ | 12.78% | 14.38% | 32.52% |
| **Mid-Atlantic Bight** | **3.80%** | **2.41%** | **$+57.8\%$** | **1.53%** | **0.86%** ($+78.8\%$) | 7.32% |
| **Subtropical Gyre ($15^\circ\text{–}45^\circ\mathrm{N}$)** | **46.30%** | **41.91%** | **$+10.5\%$** | 19.85% | 18.63% | 49.64% |
| *STG subsurface ($200\text{–}1200\ \mathrm{m}$)* | *20.41%* | *13.31%* | ***$+53.3\%$*** | — | — | *13.67%* |
| *STG deep ($>1200\ \mathrm{m}$)* | *6.04%* | *9.97%* | *$-39.4\%$* | — | — | *29.02%* |
| **MB STG/SPG ratio ($15\text{–}42^\circ / 42\text{–}66^\circ\mathrm{N}$)** | **1.645** | **1.337** | **$+23.0\%$** | — | — | 1.279 |

*Paired 2080–2099 March MLD (`MLD_March_*.nc`) and density-space gateways (`overturning_line_*.nc`, credited to Mehling & Dijkstra 2026, Sect. 3.1 & 3.3, Figs. 3 & S4):*
- On the harmonized polygons, Labrador deep-interior March MLD shoals less in HR ($-25.31\ \mathrm{m}$, $-15.3\%$ from $165.8\ \mathrm{m}$) than LR ($-27.34\ \mathrm{m}$, $-19.4\%$ from $140.7\ \mathrm{m}$; full Labrador $-14.9\%$ vs. $-20.2\%$), consistent with HR's $-28.5\%$ lower passive Labrador dye. Conversely, **Nordic Seas** March MLD shoals strongly in HR ($-14.42\ \mathrm{m}$, $-10.6\%$; deep interior $-14.71\ \mathrm{m}$, $-10.0\%$) but negligibly in LR ($-1.63\ \mathrm{m}$, $-0.7\%$; deep interior $-2.45\ \mathrm{m}$, $-0.8\%$), and Irminger deep-interior MLD shoals $-7.02\ \mathrm{m}$ ($-4.5\%$) in HR vs. $+1.66\ \mathrm{m}$ ($+1.2\%$) in LR.
- In density space ($\sigma_0$, annual-maximum mean over 2080–2099), OSNAP-Total weakens **$-0.91\ \mathrm{Sv}$ ($-13.2\%$ of $6.86\ \mathrm{Sv}$) in HR vs. $-0.49\ \mathrm{Sv}$ ($-4.0\%$ of $12.41\ \mathrm{Sv}$) in LR** ($1.84\times$ in Sv, $3.33\times$ in $\%$). As established by Mehling & Dijkstra (2026), HR weakens through **OSNAP-East** ($-0.97\ \mathrm{Sv}$, $-14.7\%$) and **GSR** ($-0.70\ \mathrm{Sv}$, $-13.8\%$) with negligible OSNAP-West change ($+0.005\ \mathrm{Sv}$), whereas LR weakens through **OSNAP-West** ($-0.24\ \mathrm{Sv}$, $-13.6\%$) while OSNAP-East ($+0.26\ \mathrm{Sv}$) and GSR ($+0.12\ \mathrm{Sv}$) strengthen slightly. At $26.5^\circ\mathrm{N}$ in depth space, however, both weaken similarly: **$-0.587\ \mathrm{Sv}$** (HR) vs. **$-0.529\ \mathrm{Sv}$** (LR), compared with $-2.972\ \mathrm{Sv}$ (HR $0.1\ \mathrm{Sv}$ NYF), $-2.517\ \mathrm{Sv}$ (LR $0.1\ \mathrm{Sv}$ NYF), and $-2.705\ \mathrm{Sv}$ (LR-nyf) under fixed climate—confirming **$4.76\text{–}5.11\times$ warming-stratification damping**.

#### 2. Standalone Coupled Eddy-Rich EC-Earth3P-VHR ($1/12^\circ$, 3 members) — `Zenodo 10.5281/zenodo.15499526` & `20662548`
Integrated over years 12–21 ($F = 0.0419\ \mathrm{Sv}$, mid-decade cumulative injection $21{,}817\ \mathrm{km^3}$, $S_{\mathrm{ref}} = 34.8\ \mathrm{psu}$) on the harmonized polygons (note: coupled total salinity anomaly with no coarse hosing twin):
- **3D $\Delta\mathrm{FWC}$:** `Full_50_85N` $+11{,}098\pm 2{,}961\ \mathrm{km^3}$ ($50.9\pm 13.6\%$); `SPG_50_GSR` $+5{,}949\pm 2{,}174\ \mathrm{km^3}$ ($27.3\pm 10.0\%$); **Labrador deep ($>1500\ \mathrm{m}$)** $+1{,}015\pm 241\ \mathrm{km^3}$ ($4.7\pm 1.1\%$: $+475\ \mathrm{km^3}$ in $0\text{–}200\ \mathrm{m}$, $+388\ \mathrm{km^3}$ in $200\text{–}1200\ \mathrm{m}$, $+152\ \mathrm{km^3}$ in $>1200\ \mathrm{m}$; shelf $<1500\ \mathrm{m}$ $+780\pm 43\ \mathrm{km^3}$); **Irminger deep ($>1500\ \mathrm{m}$)** $+289\pm 112\ \mathrm{km^3}$ ($1.3\pm 0.5\%$: $+62$, $+162$, $+64\ \mathrm{km^3}$ across the three depth bands; $\Delta\mathrm{SSS} = -0.028\ \mathrm{psu}$ vs. $-0.362\ \mathrm{psu}$ on the shelf—a **$13.0\times$ shelf/interior barrier**); **Western Nordic Seas** $+2{,}597\pm 754\ \mathrm{km^3}$ ($11.9\pm 3.5\%$), with **$72.4\%$ confined to the shelf ($<1500\ \mathrm{m}$)** ($+1{,}881\pm 418\ \mathrm{km^3}$) and $+716\pm 338\ \mathrm{km^3}$ ($3.3\pm 1.5\%$) in the deep basin; `IcelandBasin` $+986\pm 550\ \mathrm{km^3}$ ($4.5\pm 2.5\%$); `BaffinBay` $+1{,}135\pm 167\ \mathrm{km^3}$ ($5.2\pm 0.8\%$).
- **March MLD & deep ventilation:** `Labrador_all` MLD shoals from $316.9$ to $216.2\ \mathrm{m}$ ($-100.7\pm 17.4\ \mathrm{m}$, $-31.8\%$), reducing excess ventilated volume $V_{>500}^{\mathrm{ex}}$ from $70.24$ to $21.38\times 10^3\ \mathrm{km^3}$ ($-69.6\%$), which is **$94.3\%$** of the entire `SPG_50_GSR` loss ($83.12 \to 31.30\times 10^3\ \mathrm{km^3}$, $-62.3\%$). On total deep-convection volume $V_{\mathrm{MLD}>500}$, Labrador drops from $223.12$ to $91.01\times 10^3\ \mathrm{km^3}$ ($-59.2\%$), accounting for **$88.9\%$** of the `SPG_50_GSR` loss ($363.63 \to 214.96\times 10^3\ \mathrm{km^3}$, $-40.9\%$). `Irminger_all` MLD changes insignificantly ($-14.5\pm 15.9\ \mathrm{m}$, $-5.0\%$).
- **Meridional AMOC attenuation & isopycnal lightening:** In $\sigma_0$ space ($\max_\sigma\Psi$), overturning weakens **$-1.84\pm 0.29\ \mathrm{Sv}$ ($-10.6\%$, $-44.0\ \mathrm{Sv/Sv}$) at $60.2^\circ\mathrm{N}$**, $-1.64\ \mathrm{Sv}$ at $55^\circ\mathrm{N}$, $-1.38\ \mathrm{Sv}$ at $45^\circ\mathrm{N}$, $-1.05\ \mathrm{Sv}$ at $33.8^\circ\mathrm{N}$, and $-0.28\ \mathrm{Sv}$ at $26.5^\circ\mathrm{N}$. In $z$ space ($\max_z\Psi$), it weakens **$-1.24\pm 0.07\ \mathrm{Sv}$ ($-9.6\%$) at $45^\circ\mathrm{N}$**, $-1.40\ \mathrm{Sv}$ at $33.8^\circ\mathrm{N}$, and **$-0.69\pm 0.03\ \mathrm{Sv}$ ($-4.7\%$, $-16.6\ \mathrm{Sv/Sv}$) at $26.5^\circ\mathrm{N}$**—a **$2.66\times$ attenuation** from $60.2^\circ\mathrm{N}\ \sigma_0$ to $26.5^\circ\mathrm{N}\ z$. The published fixed-$(\mathrm{lat}, \sigma_0)$ peak anomaly at $(60.21^\circ\mathrm{N}, 1027.50\ \mathrm{kg\,m^{-3}})$ is $-2.964\ \mathrm{Sv}$ ($-19.9\%$ of $14.878\ \mathrm{Sv}$), exceeding the true $\max_\sigma\Psi$ decline ($-1.845\ \mathrm{Sv}$) because the maximum shifts lighter ($1027.42 \to 1027.40\ \mathrm{kg\,m^{-3}}$), so **$37.8\%$** of the fixed-isopycnal drop is water-mass lightening.

#### 3. Paired Coupled CMIP6 Models in NAHosMIP — `Zenodo 10.5281/zenodo.7643437`
All 5-model `u03-hos` March MLD/$V_{>500}$ and $\Delta\mathrm{SSS}$ (`y41–50` minus `y1–10`) diagnostics are integrated live from the native $1^\circ\times 1^\circ$ North Atlantic grids inside `verify.py` Part 2, paired with direct `msftyz` AMOC extractions:
- **HadGEM3-GC31-MM ($0.25^\circ$, no GM, $K_{\mathrm{Redi}}=150$) vs. LL ($1^\circ$, GM $\le 1000$, $K_{\mathrm{Redi}}=1000$):** Under `g01-hos` ($0.1\ \mathrm{Sv}$), $26.5^\circ\mathrm{N}$ AMOC weakens **$-7.09\ \mathrm{Sv}$ ($-43.8\%$) vs. $-3.08\ \mathrm{Sv}$ ($-20.3\%$)** by yr 91–100 (**$2.30\times$**; already $-2.34$ vs. $-0.70\ \mathrm{Sv}$, $3.34\times$, at yr 11–20), lifting $\eta_{\mathrm{GH/UH}} = (\Delta\Psi_{\mathrm{g01}}/0.1)/(\Delta\Psi_{\mathrm{u03}}/0.3)$ by $+37.0\%$ ($1.23 \to 1.68$). In `u03-hos`, initial Labrador March MLD is $375.8$ vs. $163.3\ \mathrm{m}$ ($V_{>500}^{\mathrm{ex}} = 189.6$ vs. $18.6\times 10^3\ \mathrm{km^3}$, **$10.2\times$**; $V_{\mathrm{MLD}>500} = 331.8$ vs. $76.3\times 10^3\ \mathrm{km^3}$, **$4.35\times$**), MM enters stay-weak hysteresis after 50 yr while LL recovers after 100 yr (Jackson et al. 2023, Table 4), and coupled feedbacks amplify Labrador $\Delta\mathrm{SSS}$ by $1.84\times$ ($-1.798$ vs. $-0.977\ \mathrm{psu}$; Nordic $-1.331$ vs. $-0.359\ \mathrm{psu}$).
- **MPI-ESM1-2-HR ($0.4^\circ$, GM $\le 250$, Redi $\le 250$) vs. LR ($1.5^\circ$, GM $\le 250$, Redi $\le 1000$):** Under `g01-hos`, $26.5^\circ\mathrm{N}$ AMOC weakens $-3.33\ \mathrm{Sv}$ ($-20.1\%$) vs. $-2.94\ \mathrm{Sv}$ ($-14.8\%$, $1.36\times$ fractional) at yr 41–50 and $-2.69\ \mathrm{Sv}$ ($-16.3\%$) vs. $-2.21\ \mathrm{Sv}$ ($-11.1\%$, $1.46\times$ fractional) at yr 91–100. Under `u03-hos`, Labrador $\Delta\mathrm{SSS}$ is $1.95\times$ larger ($-1.016$ vs. $-0.521\ \mathrm{psu}$) and HR Labrador $V_{>500}^{\mathrm{ex}}$ collapses completely ($242.0 \to 0.0$) vs. partially in LR ($397.4 \to 62.7$). Per Jackson et al. (2023, Sect. 3.1), subpolar grid spacing is similar in both MPI configurations, so these differences reflect background/Redi diffusivity differences rather than subpolar eddy resolution.
- **EC-Earth3 ($1^\circ$, GM $\le 1000$) context (non-matched):** Because `Zenodo 7643437` does not archive `piControl` `msftyz` files (and Jackson et al. 2023 Table 2's $17.3\ \mathrm{Sv}$ is the 2005–2014 `historical` mean rather than `piControl`), and coarse EC-Earth3's `g01-hos` run actually drifts upward from yr 1–5 ($15.23\ \mathrm{Sv}$) to yr 11–20 ($16.51\ \mathrm{Sv}$) and yr 91–100 ($16.85\ \mathrm{Sv}$) with zero initial Labrador $V_{>500}^{\mathrm{ex}}$, no matched coarse EC-Earth3 weakening rate can be subtracted cleanly against EC-Earth3P-VHR ($-16.6\ \mathrm{Sv/Sv}$ at $26.5^\circ\mathrm{N}$). Similarly, all HadGEM3 and MPI `g01-hos` AMOC changes above are explicitly referenced to hosing years 1–5 (`26N_y01_05`) rather than unarchived `piControl` means.

---

## Verification

All analytical proofs, first-variation derivatives, critical mixing depths, geometric/area engine tests, live native-grid basin integrations (LR-POP and NAHosMIP), and multi-model budget checks are verified by `verify.py` (Python 3 standard library, `numpy`, and `scipy` only in bare mode; zero network calls; single-threaded BLAS pinned before import). In addition, running `verify.py --pop-dir <20355645> --vhr-dir <15499526> --nahosmip-dir <7643437>` re-extracts and cross-checks the primary 3D HR/LR/NYF POP dye tables, POP March MLD, OSNAP/GSR gateways, 3-member VHR total FWC/SSS/MLD/$V_{>500}^{\mathrm{ex}}$/AMOC, and 5-model NAHosMIP MLD/SSS/yr 91–100 AMOC directly from raw Zenodo NetCDF files (`41.3 s`, exit code 0, zero warnings; additional archived diagnostics such as POP `density_profiles_*.nc` TWB decompositions, POP $26.5^\circ\mathrm{N}$ AMOC, and VHR layer splits were pre-extracted from the same archives).

Executed offline command (zero external files or env vars):
```bash
python3 -W error verify.py
```

Verified output (exit code 0, zero warnings, wall time `0.91 s`):
```text
==============================================================================
PART 1: THEOREM 1 — EXACT FIRST-VARIATION SCALE-DEPTH KERNEL VERIFICATION
==============================================================================
[PASS] Analytical Frechet derivative & Fubini identity verified (max rel err = 7.37e-05, H0=1616.20 m)
[PASS] Corollary 1 sign reversal at z_crit = 2027.12 m (> H0 = 1616.20 m) verified

  POP Case                   H0(m)  dr0(H0)    dH_ex   dH_ker   dH_abv   dH_blw  dPsi_dg   dPsi_H    dPsi
  HR_SSP585_Melt_vs_Ref      797.3   0.3805    -1.03    -0.80    +3.64    -4.43    -1.04    -0.06   -1.10
  LR_SSP585_Melt_vs_Ref      964.9   0.1591   -22.19   -19.03    +5.37   -24.40    -0.27    -0.40   -0.66
  HR_NYF_01Sv_vs_Ctrl       1165.1   0.1229   -39.18   -39.52   -13.50   -26.01    -0.23    -3.32   -3.53
  LR_NYF_01Sv_vs_Ctrl       1277.1   0.1702   -62.91   -57.90   +18.98   -76.88    -1.09    -1.97   -2.96
  LR_NYF_Melt_vs_Init       1547.9   0.0754  -122.01  -139.02   -69.63   -69.39    +1.11    -3.51   -2.57
[PASS] POP kernel validation: HR-NYF linear error = 0.87%, warming stiffening = 3.10x, HR/LR SSP5-8.5 stiffening = 2.39x

  Fixed buoyancy loss B = -100 kg m^-2 mixed over [0, z_mix] on real HR-POP profiles:
    HR_SSP585_Melt_vs_Ref  (H0=797m, z_crit=864m): 200m:+4.7m(+1.2%), 400m:+9.3m(+2.4%), 800m:+18.7m(+4.8%), 1200m:-68.9m(-17.5%), 2000m:-106.9m(-27.2%)
    HR_NYF_01Sv_vs_Ctrl    (H0=1165m, z_crit=1320m): 200m:+14.9m(+2.6%), 400m:+30.0m(+5.2%), 800m:+61.6m(+10.6%), 1200m:+95.7m(+16.5%), 2000m:-211.8m(-36.5%)

==============================================================================
PART 2: BASIN POLYGON / DEPTH ENGINE & LIVE NATIVE-GRID ZENODO INTEGRATION
==============================================================================
[PASS] Analytic engine checks passed (polygon, depth-overlap partition, spherical areas <1e-4; 13 harmonized polygons)
[PASS] Live LR-POP native integration (10751 cells, dye_LR_ann_2170.nc & dye_LR-nyf_ann_2170.nc): max dye diff=0.00e+00%, max MLD diff=0.00e+00 m
[PASS] Live NAHosMIP 1x1 deg integration (5 models x 68x107 cells) completed

==============================================================================
PART 3: PAIRED HR-POP (1/10 DEG) VS LR-POP (1 DEG) — ZENODO 20355645
==============================================================================
  Archive files: dye_snapshots/dye_HR_ann_0289.nc, dye_snapshots/dye_LR_ann_2170.nc, dye_snapshots/dye_LR-nyf_ann_2170.nc
  Global dye inventories: HR=73630.7 km^3, LR=73031.6 km^3, LR-NYF=65148.6 km^3 (2.5 Sv*yr = 78894 km^3)

  Basin                  A_HR   A_LR    HR%    LR%  HR/LR% HR_0-200 LR_0-200   NYF%
  Labrador_all          1.291  1.294   3.68   4.91  -25.0%     1.86     2.60   5.43
  Labrador_deep1500     0.809  0.799   1.99   2.78  -28.5%     0.49     0.80   3.35
  Labrador_shelf1500    0.482  0.495   1.69   2.13  -20.5%     1.37     1.80   2.08
  Labrador_deep800      0.887  0.921   2.23   3.27  -31.9%     0.60     1.11   3.85
  Irminger_all          0.732  0.727   1.43   1.74  -17.9%     0.51     0.61   2.07
  Irminger_deep1500     0.511  0.479   1.00   1.14  -12.2%     0.22     0.21   1.44
  Nordic_all            2.490  2.471   3.80   4.53  -16.2%     1.87     1.90   2.82
  Nordic_deep1500       1.435  1.364   2.05   2.58  -20.8%     0.67     0.80   1.57
  SPG_45N_GSR           7.533  7.453  20.00  22.88  -12.6%     8.21     9.49  25.63
  SPNA_total           10.890 10.791  27.34  30.97  -11.7%    12.78    14.38  32.52
  MidAtlBight           1.697  1.633   3.80   2.41  +57.8%     1.53     0.86   7.32
  STG_15N_45N          20.960 21.002  46.30  41.91  +10.5%    19.85    18.63  49.64
    Layer highlights: Lab_deep1500 0-200m=0.49% vs 0.80% (-39.2%); MAB 0-200m=1.53% vs 0.86% (+78.8%)
    STG 200-1200m=20.41% vs 13.31% (+53.3%, NYF=13.67%); STG >1200m=6.04% vs 9.97% (-39.4%, NYF=29.02%); Nordic_deep1500 >1200m=0.293% vs 0.040% (7.4x, NYF=0.102%, zbar=580 vs 383 m)

  POP March MLD (2080-2099 Melt vs Ref, harmonized polygons):
  Basin               HR_Ref  HR_dMLD     HR% |  LR_Ref  LR_dMLD     LR%
  Labrador_all         119.5   -17.78  -14.9% |   110.2   -22.28  -20.2%
  Labrador_deep1500    165.8   -25.31  -15.3% |   140.7   -27.34  -19.4%
  Irminger_all         145.7    -9.07   -6.2% |   127.4    -0.84   -0.7%
  Irminger_deep1500    156.8    -7.02   -4.5% |   138.7    +1.66   +1.2%
  IcelandBasin         155.3    -6.24   -4.0% |   153.1    -5.42   -3.5%
  Nordic_all           136.4   -14.42  -10.6% |   240.5    -1.63   -0.7%
  Nordic_deep1500      147.3   -14.71  -10.0% |   301.9    -2.45   -0.8%
  SPG_45N_GSR          117.1    -7.09   -6.1% |   103.8    -6.00   -5.8%

  POP Gateways (2080-2099, sigma0): OSNAP-Total HR=-0.91 Sv (-13.2%) vs LR=-0.49 Sv (-4.0%) -> 1.84x (3.33x in %)
    OSNAP-East: HR=-0.97 Sv (-14.7%) vs LR=+0.26 Sv; GSR: HR=-0.70 Sv (-13.8%) vs LR=+0.12 Sv; OSNAP-West: HR=+0.005 Sv vs LR=-0.24 Sv (-13.6%)
    26.5N z-space AMOC (2080-2099): HR=-0.587 Sv vs LR=-0.529 Sv (similar across resolutions)
[PASS] POP 3D dye & gateway verification passed: Lab shelf/deep +11.1% (0.850 vs 0.765), MB STG/SPG 1.645 vs 1.337 (NYF 1.279), STG 200-1200m +53.3%, Nordic >1200m 7.4x

==============================================================================
PART 4: STANDALONE EC-EARTH3P-VHR (1/12 DEG) 3-MEMBER BUDGET — ZENODO 15499526
==============================================================================
  Forcing = 0.0419 Sv; mid-decade (16.5 yr) cumulative injection = 21817 km^3 (S_ref=34.8 psu)
  Note: Coupled salinity-derived dFWC anomaly (NO coarse twin; NOT compared against POP passive dye).
  Basin                  Area     dFWC (km^3)         % Inj     dSSS    dS200
  Full_50_85N           8.292  +11098+/- 2961 +50.9+/-13.6%   -0.336   -0.173
  SPG_50_GSR            5.418   +5949+/- 2174 +27.3+/-10.0%   -0.125   -0.097
  Labrador_all          1.295   +1794+/-  283  +8.2+/- 1.3%   -0.245   -0.171
  Labrador_deep1500     0.792   +1015+/-  241  +4.7+/- 1.1%   -0.163   -0.104
  Labrador_shelf1500    0.502    +780+/-   43  +3.6+/- 0.2%   -0.373   -0.296
  Irminger_all          0.731    +641+/-  168  +2.9+/- 0.8%   -0.147   -0.076
  Irminger_deep1500     0.470    +289+/-  112  +1.3+/- 0.5%   -0.028   -0.023
  Irminger_shelf1500    0.261    +352+/-   94  +1.6+/- 0.4%   -0.362   -0.178
  Nordic_W              1.468   +2597+/-  754 +11.9+/- 3.5%   -0.578   -0.262
  Nordic_W_deep1500     0.710    +716+/-  338  +3.3+/- 1.5%   -0.133   -0.092
  Nordic_W_shelf1500    0.758   +1881+/-  418  +8.6+/- 1.9%   -0.994   -0.436
  IcelandBasin          0.790    +986+/-  550  +4.5+/- 2.5%   -0.062   -0.060
  BaffinBay             0.771   +1135+/-  167  +5.2+/- 0.8%   -0.652   -0.354
  Vertical layers (km^3): Lab_deep1500 [0-200:475, 200-1200:388, >1200:152]; Irm_deep1500 [0-200:62, 200-1200:162, >1200:64]

  March MLD Labrador_all: 316.9 -> 216.2 m (-100.7+/-17.4 m, -31.8%); Irminger_all: 290.9 -> 276.4 m (-14.5+/-15.9 m, -5.0%)
    Vex500: Lab 70.24->21.38 (-69.6%) vs SPG 83.12->31.30 (-62.3%, Lab share=94.3%)
    Vtot500: Lab 223.12->91.01 (-59.2%) vs SPG 363.63->214.96 (-40.9%, Lab share=88.9%)
  AMOC attenuation: 60.2N(sigma) -1.84+/-0.29 (-10.6%) -> 45N(z) -1.24+/-0.07 (-9.6%) -> 26.5N(z) -0.69+/-0.03 Sv (-4.7%, 2.66x)
    Full rho-profile (60.2/55/45/33.8/26.5N): -1.84 / -1.64 / -1.38 / -1.05 / -0.28 Sv; z-space 33.8N=-1.40 Sv
    Fixed-sigma0 peak (60.21N, 1027.5): -2.964 Sv (-19.9%) -> 37.8% isopycnal lightening (1027.42->1027.40)
[PASS] EC-Earth3P-VHR verified: Nordic shelf trap=72.4%, Irminger shelf/deep SSS=13.0x

==============================================================================
PART 5: NAHOSMIP PAIRED MODELS & MULTI-MODEL AMOC / DE-CONFOUNDING SYNTHESIS
==============================================================================
  Live NAHosMIP u03-hos Labrador_all (y1-10 -> y41-50, harmonized polygon):
  Model              MLD(y1-10->41-50)         Vex500        Vtot500  dSSS_Lab  dSSS_Irm
  HadGEM3-GC3-1LL    163.3 ->  49.0 m   18.6->  0.0   76.3->  0.0    -0.977    -0.877
  HadGEM3-GC3-1MM    375.8 ->  47.8 m  189.6->  0.0  331.8->  0.0    -1.798    -1.487
  MPI-ESM1-2-LR      608.3 -> 238.4 m  397.4-> 62.7  653.7->194.8    -0.521    -0.643
  MPI-ESM1-2-HR      493.2 ->  65.8 m  242.0->  0.0  499.1->  0.0    -1.016    -1.032
  EC-Earth3           51.0 ->  40.4 m    0.0->  0.0    0.0->  0.0    -0.783    -0.225

  Matched-Pair Large-Scale Depth-Space AMOC Weakening (HR vs LR):
    Forced FOCI (1/10 vs 1/2+GM, y43-62):      -4.60 vs -4.90 Sv (ratio=0.94x, HR slightly weaker)
    Coupled FOCI (1/10 vs 1/2+GM, y43-62):     -1.50 vs -1.80 Sv (ratio=0.83x); y51-100: -2.30 vs -1.50 Sv (1.53x)
    Forced POP SSP5-8.5 (1/10 vs 1+GM, 26.5N): -0.587 vs -0.529 Sv (ratio=1.11x, similar within unc.)
    Forced POP 0.1Sv NYF (26.5N, y21-25):      -2.972 vs -2.517 Sv (ratio=1.18x)
    Coupled MPI-ESM1-2 (0.4 vs 1.5, g01):      y41-50 -3.33 (-20.1%) vs -2.94 Sv (-14.8%, 1.36x %); y91-100 -2.69 (-16.3%) vs -2.21 Sv (-11.1%, 1.46x %)
    Coupled HadGEM3 (0.25 vs 1+GM, g01):       y11-20 -2.34 vs -0.70 Sv (3.34x); y91-100 -7.09 (-43.8%) vs -3.08 Sv (-20.3%, 2.30x; eta 1.68 vs 1.23 [+37.0%]; Lab Vex500 10.2x, Vtot500 4.35x)
  Coupled u03-hos Lab dSSS ratio (y41-50 vs y1-10): HadGEM3-MM/LL=1.84x (Nordic -1.331 vs -0.359), MPI-HR/LR=1.95x
  Non-matched EC-Earth context: VHR (1/12) -16.6 Sv/Sv @ 26.5N (-44.0 @ 60.2N sigma); EC-Earth3 (1 deg) g01-hos drifts 15.23->16.51->16.85 Sv (no piControl msftyz in archive; hist 2005-2014 = 17.3 Sv not subtracted)
  De-confounding controls: Atm coupling damping = 2.72x (GM) / 3.07x (eddy); Warming damping @ 26.5N = 5.06x (HR 0.1Sv) / 5.11x (LR-nyf) / 4.76x (LR 0.1Sv)
[PASS] All NAHosMIP & multi-model synthesis assertions passed!

ALL VERIFICATION CHECKS PASSED WITH EXIT CODE 0.
```

---

## Sources

Only sources directly opened and inspected for this revision are listed below:

1. **Wunderling, N., von der Heydt, A., Aksenov, Y., et al. (2024).** *Climate tipping point interactions and cascades: a review.* Earth System Dynamics, 15, 41–74. DOI: `10.5194/esd-15-41-2024`. URL: https://esd.copernicus.org/articles/15/41/2024/
2. **Martin-Martinez, P., Ortega, P., Lapin, V., et al. (2026).** *North Atlantic response to a quasi-realistic Greenland meltwater forcing in eddy-rich EC-Earth3P-VHR hosing simulations.* Ocean Science, 22, 2307–2331. DOI: `10.5194/os-22-2307-2026`. URL: https://os.copernicus.org/articles/22/2307/2026/ — Associated Zenodo archives opened and processed: NetCDF dataset DOI `10.5281/zenodo.15499526` (https://zenodo.org/records/15499526) and analysis code DOI `10.5281/zenodo.20662548` (https://zenodo.org/records/20662548).
3. **Martin, T., & Biastoch, A. (2023).** *On the ocean's response to enhanced Greenland runoff in model experiments: relevance of mesoscale dynamics and atmospheric coupling.* Ocean Science, 19, 141–167. DOI: `10.5194/os-19-141-2023`. URL: https://os.copernicus.org/articles/19/141/2023/
4. **Mehling, O., & Dijkstra, H. A. (2026).** *Weak 21st-century AMOC response to Greenland meltwater in a strongly eddying ocean model.* arXiv:2602.17235. URL: https://arxiv.org/abs/2602.17235 — Associated Zenodo archive opened and processed (1.6 GB model output + notebooks, including `dye_HR_ann_0289.nc`, `dye_LR_ann_2170.nc`, `dye_LR-nyf_ann_2170.nc`, Weijer et al. 2012 control/0.1 Sv runs, and De Boer et al. 2010 / Bonan et al. 2025 scale-depth code): DOI `10.5281/zenodo.20355645` (https://zenodo.org/records/20355645).
5. **Jackson, L. C., Alastrué de Asenjo, E., Blaker, A. T., et al. (2023).** *Understanding AMOC stability: the North Atlantic Hosing Model Intercomparison Project (NAHosMIP).* Geoscientific Model Development, 16, 1975–1995. DOI: `10.5194/gmd-16-1975-2023`. URL: https://gmd.copernicus.org/articles/16/1975/2023/ — Associated Zenodo archive opened and processed: DOI `10.5281/zenodo.7643437` (https://zenodo.org/records/7643437).
6. **Dukhovskoy, D. S., Yashayaev, I., Chassignet, E. P., et al. (2019).** *Role of Greenland Freshwater Anomaly in the Recent Freshening of the Subpolar North Atlantic.* Journal of Geophysical Research: Oceans, 124, 3333–3360. DOI: `10.1029/2018JC014686`. Full text opened via PubMed Central `PMC6618073`: https://pmc.ncbi.nlm.nih.gov/articles/PMC6618073/
7. **Swingedouw, D., Houssais, M.-N., Herbaut, C., et al. (2022).** *AMOC Recent and Future Trends: A Crucial Role for Oceanic Resolution and Greenland Melting?* Frontiers in Climate, 4, 838310. DOI: `10.3389/fclim.2022.838310`. URL: https://www.frontiersin.org/articles/10.3389/fclim.2022.838310/full
8. **Martin-Martinez, P., Ortega, P., Lapin, V., et al. (2025).** *Impact of ocean resolution on North Atlantic deep convection and AMOC variability in EC-Earth3P.* Earth System Dynamics, 16, 1343–1364. DOI: `10.5194/esd-16-1343-2025`. URL: https://esd.copernicus.org/articles/16/1343/2025/
9. **Biastoch, A., Schwarzkopf, F. U., Getzlaff, K., et al. (2021).** *Regional imprints of changes in the Atlantic Meridional Overturning Circulation in the eddy-rich ocean model VIKING20X.* Ocean Science, 17, 1177–1211. DOI: `10.5194/os-17-1177-2021`. URL: https://os.copernicus.org/articles/17/1177/2021/
10. **Schiller-Weiss, I., Martin, T., & Schwarzkopf, F. U. (2024).** *Emerging Influence of Enhanced Greenland Melting on Boundary Currents and Deep Convection Regimes in the Labrador and Irminger Seas.* Geophysical Research Letters, 51(9), e2024GL109022. DOI: `10.1029/2024GL109022`. URL: https://doi.org/10.1029/2024GL109022 (abstract and bibliographic metadata verified via CrossRef/OpenAlex; publisher full-text PDF inaccessible).

*(Foundational references cited inside the opened primary papers and code—De Boer et al. 2010 Eq. 8, Weijer et al. 2012, Böning et al. 2016, Bonan et al. 2025—are referenced strictly as reported in Sources 2–5 above.)*

---

## Comparison with known results

The table below distinguishes clearly between **published results credited to prior papers** and **newly computed or proved results established by this submission** (and notes revisions relative to earlier Physics Commons issue **#14979**, the only prior submission for `PC-5191`/`PC-005191`):

| Model Pair / Study | Resolution & Eddy Treatment | Forcing & Coupling | Credited Published Results | Newly Computed / Proved Here |
|---|---|---|---|---|
| **HR-POP vs. LR-POP** (Mehling & Dijkstra 2026; `Zenodo 20355645`) | $1/10^\circ$ (no GM) vs. $1^\circ$ (GM) | Ocean-only SSP5-8.5 + CESM2-CISM2 ($2.5\ \mathrm{Sv\cdot yr}$); plus NYF $0.1\ \mathrm{Sv}$ | **Mehling & Dijkstra (2026):** Similar $26.5^\circ\mathrm{N}$ weakening ($-0.6\pm 0.2$ vs. $-0.5\pm 0.1\ \mathrm{Sv}$); $\sim 5\times$ warming state-dependence; stronger OSNAP weakening in HR ($-0.9$ vs. $-0.5\ \mathrm{Sv}$) driven by **OSNAP-East** and **Nordic Seas March MLD shoaling** absent in LR (Sect. 3.1 & 3.3, Figs. 3 & S4); qualitative STG/Grand Banks dye shift (Fig. S5). | **New:** (1) Exact harmonized-polygon 3D passive dye budget on native 42/40-level bathymetry (`Labrador_deep1500` $-28.5\%$, `Irminger_deep1500` $-12.2\%$, `Nordic_deep1500` $-20.8\%$ yet $>1200\ \mathrm{m}$ $7.4\times$, `SPG` $-12.6\%$, `MAB` $+57.8\%$, `STG 200-1200 m` $+53.3\%$, MB STG/SPG $1.645$ vs. $1.337$); (2) **Theorem 1** & Corollaries 1–2 proving $z_{\mathrm{crit}} > H_0$ sign reversal and $3.10\times$ HR warming stiffening ($2.39\times$ HR/LR). |
| **FOCI-VIKING10 vs. FOCI** (Martin & Biastoch 2023) | $1/10^\circ$ nest (no GM) vs. $1/2^\circ$ (GM $1000$) | $2\times 2$: Coupled & Forced, $0.05\ \mathrm{Sv}$ GrIS + passive dye | **Martin & Biastoch (2023, Sect. 3.2, 4.2 & Table 2):** Less Labrador interior dye at $1/10^\circ$ vs. $1/2^\circ$+GM; STG dye exceeds SPG at $1/10^\circ$; **resolution explanation of conflict with Böning et al. (2016)** ($1/20^\circ$ vs. $1/4^\circ$ no-GM); forced AMOC $-4.6$ vs. $-4.9\ \mathrm{Sv}$, coupled $-1.5$ vs. $-1.8\ \mathrm{Sv}$ (yr 43–62) / $-2.3$ vs. $-1.5\ \mathrm{Sv}$ (yr 51–100) — no significant eddy impact on large-scale AMOC; strong atmospheric coupling damping. | **New:** Independent POP replication of the STG/SPG routing shift ($1.645$ vs. $1.337$, $+23.0\%$), exact yr 43–62 coupling damping ratios ($2.72\times$ GM / $3.07\times$ eddy), and integration into an honest mixed-sign synthesis at $26.5^\circ\mathrm{N}$. |
| **EC-Earth3P-VHR** (Martin-Martinez et al. 2026; `Zenodo 15499526` / `20662548`) | $1/12^\circ$ (no GM); **no coarse hosing twin** | Coupled control-1950, 3 members, $0.0419\ \mathrm{Sv}$ seasonal GrIS (21 yr) | **Martin-Martinez et al. (2026):** Fixed-$\sigma_0$ AMOC peak $-3.0\ \mathrm{Sv}$ ($-19.9\%$) at $60.2^\circ\mathrm{N}$, OSNAP-Full $-1.8\ \mathrm{Sv}$ (OSNAP-West $-1.6\ \mathrm{Sv}$), depth-space $-1.4\ \mathrm{Sv}$ at $33.8^\circ\mathrm{N}$, Labrador MLD shoaling $\sim 100\ \mathrm{m}$ after yr 7 with little Irminger/Nordic response. | **New:** Standalone 3D $\Delta\mathrm{FWC}$ basin inventory on harmonized polygons (`Lab_deep1500` $+1{,}015\pm 241\ \mathrm{km^3}$, `Irm_deep1500` $+289\pm 112\ \mathrm{km^3}$ with $13.0\times$ shelf/deep $\Delta\mathrm{SSS}$, `Nordic_W` $72.4\%$ shelf-trapped); Labrador share of SPG deep-ventilation loss ($94.3\%$ of $V_{>500}^{\mathrm{ex}}$, $88.9\%$ of $V_{\mathrm{MLD}>500}$); $2.66\times$ meridional attenuation ($60.2^\circ\mathrm{N}\ \sigma_0 \to 26.5^\circ\mathrm{N}\ z$); and $37.8\%$ isopycnal-lightening share of the fixed-$\sigma_0$ peak drop. |
| **NAHosMIP paired models** (Jackson et al. 2023; `Zenodo 7643437`) | HadGEM3-MM ($0.25^\circ$, no GM) vs. LL ($1^\circ$, GM); MPI-HR ($0.4^\circ$) vs. LR ($1.5^\circ$); EC-Earth3 ($1^\circ$) | Coupled piControl, `g01-hos` ($0.1\ \mathrm{Sv}$) & `u03-hos` ($0.3\ \mathrm{Sv}$) | **Jackson et al. (2023, Sect. 3.1, 4.1.2, 4.3 & Table 4):** HadGEM3-MM enters stay-weak hysteresis after 50 yr `u03-hos` while LL recovers after 100 yr; $1^\circ$ CESM2 weakens more strongly under `g01-hos` than $0.25^\circ$ HadGEM3-MM; MPI-HR/LR have similar subpolar grid spacing; resolution alone does not explain cross-model sensitivity. | **New:** Harmonized-polygon live native-grid integration of `u03-hos` MLD, $V_{>500}^{\mathrm{ex}}$, $V_{\mathrm{MLD}>500}$, and $\Delta\mathrm{SSS}$ (HadGEM3-MM/LL: $10.2\times$ $V_{>500}^{\mathrm{ex}}$, $4.35\times$ $V_{\mathrm{MLD}>500}$, $1.84\times$ Lab $\Delta\mathrm{SSS}$; MPI-HR/LR: $1.95\times$ Lab $\Delta\mathrm{SSS}$) paired with yr 1–5 referenced `g01-hos` $26.5^\circ\mathrm{N}$ ratios ($2.30\times$ HadGEM3, $\eta_{\mathrm{GH/UH}}$ $1.68$ vs. $1.23$, $+37.0\%$). |
| **AO-HYCOM ($0.08^\circ$), VIKING20X ($1/20^\circ$), CREG12 ($1/24^\circ$) vs. IPSL ($1^\circ$)** (Dukhovskoy 2019; Schiller-Weiss 2024; Swingedouw 2022) | $1/12^\circ\text{–}1/24^\circ$ forced (no GM coarse twin) | Forced historical / $35\ \mathrm{mSv}$ vs. unmatched coupled $20\ \mathrm{mSv}$ | HYCOM ($0.08^\circ$, 24 yr): $44\%$ SPNA ($>800\ \mathrm{m}$), $5\%$ Lab, $4\%$ Irm, $<1\%$ Gr/Ice Sea, $85\%$ SW Greenland shelf exit; VIKING20X: enhanced WGC eddy shedding into Labrador interior; Swingedouw et al. explicitly note CREG12 and IPSL are not directly comparable. | Placed strictly as unpaired/unmatched context without over-claiming a cross-resolution passive-tracer sign reversal; explains why CREG12 vs. IPSL AMOC spread reflects forced-vs-coupled ($2.7\text{–}3.1\times$) and OSNAP-vs-subtropical ($1.5\text{–}2.7\times$) confounding rather than pure eddy resolution. |

**Relationship to earlier Physics Commons submission (Issue #14979):** Issue #14979 is the sole prior submission on `PC-5191`/`PC-005191`. This Revision 1 fully addresses all three reviewer requests on #14979—(1) withdrawing the unsupported "non-monotonic three-regime law", Labrador sign reversal, and Theorem 2; (2) adding explicit harmonized basin polygons, depth/bathymetry definitions, live native-grid + raw-NetCDF integration code in `verify.py`, correcting the POP low-resolution dye filenames to `dye_LR_ann_2170.nc` and `dye_LR-nyf_ann_2170.nc`, and fixing a 62/60-level vs. 42/40-level POP bathymetry bug; and (3) revising Result item 2 to reflect the mixed-sign / near-parity large-scale AMOC results (including forced FOCI $-4.6$ vs. $-4.9\ \mathrm{Sv}$ and Mehling & Dijkstra's similar $26.5^\circ\mathrm{N}$ weakening) while properly crediting Mehling & Dijkstra (2026) and Martin & Biastoch (2023, Sect. 3.2). Detailed point-by-point comparisons are documented in `CHANGES.md`.
