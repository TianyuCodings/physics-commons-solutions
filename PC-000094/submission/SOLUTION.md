## Result

We map the Archean (3.8–2.5 Ga) faint young Sun radiative–compositional parameter space in $(W_{\mathrm{N}_2}, p_{\mathrm{N}_2}^{\mathrm{Dalton}}, p_{\mathrm{CO}_2}^{\mathrm{Dalton}}, p_{\mathrm{CH}_4}, x_{\mathrm{N}_2\mathrm{O}})$ using the line-by-line SMART radiative transfer archive of Byrne & Goldblatt (2014) (converted from `GAM.atm` mass mixing ratios into dry mole fractions $x_i$ and Dalton partial pressures $p_i^{\mathrm{Dalton}}$) coupled to post-2020 solar evolution (Basinger et al. 2024), XUV hydrodynamic-escape stability floors (Johnstone et al. 2021), 3D GCM benchmarks (Charnay et al. 2017; Olson et al. 2022; Eager-Nash et al. 2023; Mak et al. 2023), cloud-permitting feedback sensitivity brackets (Yan et al. 2022), and age-matched geochemical proxies (Hren et al. 2009; Blake et al. 2010; Som et al. 2012, 2016; Marty et al. 2013; Avice et al. 2018; Catling & Zahnle 2020; Charnay et al. 2020; Lehmer et al. 2020). All headline climate bounds use the **no-added-cloud SMART baseline** ($\Delta F_{\mathrm{cld}} = 0$, validated within $0.2\text{–}3.6\text{ K}$ against Charnay et al. 2017's 3D LMDG GCM across $0.01\text{–}0.50\text{ bar CO}_2$); Yan et al. (2022)'s SW cloud term is reported strictly as a secondary model-dependent sensitivity. Our synthesis yields three quantitative results verified by the self-contained script `verify.py`:

1. **Age-Matched Eoarchean–Paleoarchean (3.8–3.2 Ga) XUV–Climate Coupling, Dalton Partial-Pressure $\mathrm{N}_2$ Constraints, and Refutation of Wolf & Toon (2014)'s 1-Bar Optimal Curve**:
   - **Reverse-FYSP radiative surplus at 3.8 Ga (zero cloud term, zero $\mathrm{CH}_4$, zero land reduction)**: Coupling Johnstone et al. (2021)'s slow-rotator XUV survival floor $x_{\mathrm{CO}_2,\min}(3.8\text{ Ga}) = 0.3991$ (the sole surviving solar spin branch at 3.8 Ga) with Basinger et al. (2024)'s solar deficit ($59.18\text{ W m}^{-2}$ at $L/L_0 = 0.7534$; solar-physics + mass-loss cap $\le +0.849\text{ W m}^{-2}$) converts the 3.8 Ga faint young Sun deficit into a **net positive radiative excess** even with zero added cloud feedback:
     - At $W_{\mathrm{N}_2} = 0.5\text{ bar}$ ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} = 0.614\text{ bar}$, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 0.408\text{ bar}$, $P_{\mathrm{dry}} = 1.022\text{ bar}$), $\Delta F_{\mathrm{CO}_2} = +68.79\text{ W m}^{-2}$ (`ISCCP_raw`: $+71.78\text{ W m}^{-2}$) gives a net no-cloud surplus of **$+9.60\text{ W m}^{-2}$** ($T_s = 22.7^\circ\text{C}$ at $\lambda = 0.8\text{ K (W m}^{-2}\text{)}^{-1}$; $20.8\text{–}24.6^\circ\text{C}$ for $\lambda = 0.6\text{–}1.0$).
     - At $W_{\mathrm{N}_2} = 1.0\text{ bar}$ ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} = 1.228\text{ bar}$, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 0.815\text{ bar}$, $P_{\mathrm{dry}} = 2.043\text{ bar}$), $\Delta F_{\mathrm{CO}_2} = +96.41\text{ W m}^{-2}$ (`ISCCP_raw`: $+98.78\text{ W m}^{-2}$) gives a net no-cloud surplus of **$+37.23\text{ W m}^{-2}$** ($T_s = \mathbf{44.8^\circ\text{C}}$ linear at $\lambda = 0.8$, $37.3\text{–}52.2^\circ\text{C}$ for $\lambda = 0.6\text{–}1.0$; higher than $50^\circ\text{C}$ once Charnay et al. 2017's nonlinear $>35^\circ\text{C}$ $\mathrm{H}_2\mathrm{O}$/cloud response is included, while $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 0.815\text{ bar}$ reaches the $\sim 0.8\text{ bar}$ S-MIF UV ceiling).
   - **Column-weight to Dalton partial-pressure conversion**: Because adding heavier $\mathrm{CO}_2$ ($\mu_{\mathrm{CO}_2} = 44.01\text{ g mol}^{-1}$) at fixed $\mathrm{N}_2$ column mass $W_{\mathrm{N}_2}/g$ increases the dry mean molecular weight $\bar{\mu}_{\mathrm{dry}} = (1 - x_{\mathrm{CO}_2})\mu_{\mathrm{N}_2} + x_{\mathrm{CO}_2}\mu_{\mathrm{CO}_2}$ and compresses the pressure scale height, ground-level Dalton partial pressure exceeds column weight by $p_{\mathrm{N}_2}^{\mathrm{Dalton}}/W_{\mathrm{N}_2} = \bar{\mu}_{\mathrm{dry}}/\mu_{\mathrm{N}_2} = 1 + 0.5710\,x_{\mathrm{CO}_2,\mathrm{dry}}$ (independent of $g$; moist surface $p_{\mathrm{H}_2\mathrm{O}} = 0.0144\text{ bar}$ shifts this by $<0.8\%$). This factor is **$1.2279$** at 3.80 Ga ($x_{\mathrm{CO}_2,\min} = 0.3991$) and **$1.0857$** at 3.50 Ga ($0.1501$).
   - **Age-matched $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ ceilings (no-cloud baseline, $\lambda = 0.8$, zero $\mathrm{CH}_4$) and honest comparison to geochemical proxies**:
     - **Paleoarchean (3.50–3.30 Ga, empirically age-matched to paleothermometers)**: Matching Blake et al. (2010)'s **3.2–3.5 Ga** phosphate ceiling ($35^\circ\text{C}$) at **3.50 Ga** under the slow-rotator floor ($x_{\mathrm{CO}_2,\min} = 0.1501$) yields $W_{\mathrm{N}_2} \le 1.660\text{ bar}$, **$p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.802\text{ bar}$** (sensitivity with Yan et al. 2022 $+7.41\text{ W m}^{-2}$: $W_{\mathrm{N}_2} \le 1.347\text{ bar}$, $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.463\text{ bar}$). Matching Hren et al. (2009)'s **3.42 Ga** Buck Reef Chert ceiling ($<40^\circ\text{C}$, $x_{\mathrm{CO}_2,\min} = 0.1203$) yields $W_{\mathrm{N}_2} > 2.0\text{ bar}$ (**$p_{\mathrm{N}_2}^{\mathrm{Dalton}} > 2.14\text{ bar}$**; Yan22 sensitivity: $W_{\mathrm{N}_2} \le 1.845\text{ bar}$, $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.972\text{ bar}$), and at **3.30 Ga** both $35^\circ\text{C}$ and $40^\circ\text{C}$ exceed $2.0\text{ bar}$ $W_{\mathrm{N}_2}$ ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} > 2.10\text{ bar}$). These slow-rotator limits are **weaker** than fluid-inclusion proxies at the same ages — Marty et al. (2013) ($p_{\mathrm{N}_2} \le 1.1\text{ bar}$ [$2\sigma$], possibly $\sim 0.5\text{ bar}$, 3.0–3.5 Ga) and Avice et al. (2018) ($p_{\mathrm{N}_2} \le 0.40\text{–}0.51\text{ bar}$ [$1\sigma$], $< 1\text{ bar}$ [$2\sigma$] per Catling & Zahnle 2020, 3.30 Ga) — serving only as a noble-gas-independent radiative–aeronomical check ruling out multi-bar ($\gtrsim 2\text{ bar}$) $\mathrm{N}_2$ atmospheres (tightening to $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.838\text{ bar}$ at 3.50 Ga only under a medium-rotator Sun, $x_{\mathrm{CO}_2,\min} = 0.3933$, or with elevated $\mathrm{CH}_4$).
     - **Eoarchean (3.80 Ga, pre-3.5 Ga gap beyond fluid inclusions — strictly conditional)**: Because neither direct geochemical $p_{\mathrm{N}_2}$ fluid inclusions (Avice et al. 2018, Sec. 4.1) nor unmetamorphosed $\le 35\text{–}40^\circ\text{C}$ empirical paleothermometers extend to 3.8 Ga, our 3.80 Ga result is a **conditional climate–escape relation**: keeping 3.80 Ga oceans below a carbon-cycle-modeled or assumed temperate ceiling requires (no-cloud, $\lambda = 0.8$, zero $\mathrm{CH}_4$) **$p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.810\text{ bar}$** ($W_{\mathrm{N}_2} \le 0.659\text{ bar}$) for $T_s \le 31.5^\circ\text{C}$ (Charnay et al. 2017 carbon-cycle equilibrium), **$\le 0.903\text{ bar}$** ($W_{\mathrm{N}_2} \le 0.736\text{ bar}$) for $T_s \le 35^\circ\text{C}$, **$\le 1.057\text{ bar}$** ($W_{\mathrm{N}_2} \le 0.861\text{ bar}$) for $T_s \le 40^\circ\text{C}$, and **$\le 1.090\text{ bar}$** ($W_{\mathrm{N}_2} \le 0.888\text{ bar}$) for $T_s \le 41^\circ\text{C}$ (Krissansen-Totton et al. 2018 nominal 95% CI). Independently of surface temperature, pairing $x_{\mathrm{CO}_2,\min}(3.8\text{ Ga}) = 0.3991$ with the $\sim 0.8\text{ bar}$ S-MIF UV ceiling (3.8–2.4 Ga; Catling & Zahnle 2020, Table 1) yields **$p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.205\text{ bar}$** ($W_{\mathrm{N}_2} \lesssim 0.981\text{ bar}$). Thus the radiative–escape coupling extends the $\lesssim 1.1\text{–}1.2\text{ bar}$ nitrogen regime 300 Myr earlier than Marty et al. (2013) *conditional on temperate oceans or S-MIF UV transparency*.
   - **Cloud- and temperature-independent instability of Wolf & Toon (2014)'s 1-bar optimal curve**: Vector-extracted Wolf & Toon (2014) 1-bar CAM4 "Optimal" $\mathrm{CO}_2$ abundances ($31.50, 19.00, 12.60, 9.10, 4.80\text{ mbar}$ at $3.800, 3.412, 3.129, 2.856, 2.508\text{ Ga}$) fall below Johnstone et al. (2021)'s slow-rotator XUV floor from **3.80 to 2.86 Ga** by factors of **$12.67\times, 6.17\times, 3.72\times, 1.98\times$** (clearing only at $2.51\text{ Ga}$); even their 1-bar $\mathrm{CO}_2$-only curve ($208.09\text{ mbar}$) falls $1.92\times$ short at $3.80\text{ Ga}$.

2. **Neoarchean (2.74 Ga) Low-Pressure Radiative Vise, Cooler/Glacial Regime, and Viable Higher-$p_{\mathrm{CO}_2}$ Boundary**:
   - Because $\partial \Delta F_{\mathrm{CO}_2}/\partial W_{\mathrm{N}_2} > 0$ strictly across $0.5\text{–}2.0\text{ bar}$ (verified gain $\ge +8.74\text{ W m}^{-2}$ per doubling across $1\text{–}500\text{ mbar}$), unextrapolated SMART fluxes at $W_{\mathrm{N}_2} = 0.5\text{ bar}$ ($P_{\mathrm{tot}} = 0.526\text{ bar}$ at $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 15\text{ mbar}$) provide a **strict radiative upper bound** for any atmosphere satisfying Som et al. (2016)'s 2.74 Ga basalt-vesicle ceiling ($P_{\mathrm{tot}} = 0.23 \pm 0.23\text{ bar}$, $2\sigma$: $\le 0.46\text{ bar}$).
   - At 2.74 Ga ($\Delta F_\odot = 45.47\text{ W m}^{-2}$, Basinger et al. 2024 solar cap $\le +0.659\text{ W m}^{-2}$, HITRAN 2012 $\mathrm{CH}_4$ peak at $0.5\text{ bar} = +10.01\text{ W m}^{-2}$), imposing Driese et al. (2011)'s $2.69\text{ Ga}$ paleosol ceiling ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \le 15\text{ mbar}$, compiled in Catling & Zahnle 2020 Table 1) cuts $\Delta F_{\mathrm{CO}_2}$ from $+28.85\text{ W m}^{-2}$ ($1\text{ bar }\mathrm{N}_2$) to **$+17.52\text{ W m}^{-2}$** ($0.5\text{ bar }\mathrm{N}_2$; a **$-11.33\text{ W m}^{-2}$** pressure-broadening penalty; `ISCCP_raw`: $+19.02$ vs. $+29.82\text{ W m}^{-2}$).
   - **No-cloud baseline shortfall at 288 K**: **$+17.94\text{ W m}^{-2}$** ($\mathrm{CO}_2 + \mathrm{CH}_4\text{ peak}$, implying $T_s = 273.6\text{ K}$ at $\lambda = 0.8$) and **$+12.28\text{ W m}^{-2}$** even adding max continent reduction ($+5.0\text{ W m}^{-2}$) and solar cap ($+0.66\text{ W m}^{-2}$) ($T_s = 278.2\text{ K}$; `ISCCP_raw`: $+16.50$ and $+10.84\text{ W m}^{-2}$).
   - **Conservative upper-warming cloud sensitivity** (granting Yan et al. 2022 $+5.78\text{ W m}^{-2}$ or corrected CAM4 $+8.15\text{ W m}^{-2}$): the 288 K shortfall remains **$+12.16\text{ W m}^{-2}$** (base, $T_s = 278.3\text{ K}$), **$+6.51\text{ W m}^{-2}$** ($+\text{Land}+\text{Sun}$, $T_s = 282.8\text{ K}$), and **$+4.14\text{ W m}^{-2}$** (CAM4; `ISCCP_raw`: $+10.72$, $+5.06$, $+2.69\text{ W m}^{-2}$). Bounded $\mathrm{H}_2\text{–}\mathrm{N}_2$ CIA ($\le 0.10\text{–}0.20\text{ W m}^{-2}$ linear or $\le 1.54\text{–}2.18\text{ W m}^{-2}$ conservative $\sqrt{\tau}$ scaling from Wordsworth & Pierrehumbert 2013 under $x_{\mathrm{H}_2} \le 1\%$ / $p_{\mathrm{H}_2} < 10\text{ mbar}$) leaves $\ge 4.3\text{ W m}^{-2}$ unclosed even under the generous Yan22+Land+Sun bracket.
   - **Viable low-pressure boundary at 2.74 Ga ($W_{\mathrm{N}_2} = 0.5\text{ bar}$)**: Maintaining $288\text{ K}$ under the **no-cloud baseline** requires **$p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \ge 131.5\text{ mbar}$** ($\mathrm{CO}_2$ only), **$\ge 73.3\text{ mbar}$** ($+\mathrm{CH}_4\text{ peak}$), or **$\ge 46.6\text{ mbar}$** ($+\text{Land}+\text{Sun}$); under the Yan22 sensitivity bracket, these drop to $95.1$, $46.1$, and $27.9\text{ mbar}$ (matching Olson et al. 2022's 0.5-bar warm aquaplanet at $100\times\text{PIL} \approx 28\text{ mbar}$). All fall inside Kanzaki & Murakami (2015)'s revised paleosols ($24\text{–}140\text{ mbar}$ at $2.77\text{ Ga}$; $22\text{–}700\text{ mbar}$ at $2.75\text{ Ga}$; compiled in Charnay et al. 2020). Likewise, Lehmer et al. (2020)'s micrometeorite bound ($x_{\mathrm{CO}_2} > 70\%$) at Som et al. (2016)'s ceiling ($0.46\text{ bar} \Rightarrow p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 322\text{ mbar}$) delivers $51.4\text{–}53.4\text{ W m}^{-2}$ (no-cloud pressure-adjusted; $57.2\text{–}59.2\text{ W m}^{-2}$ with Yan22) against the $45.47\text{ W m}^{-2}$ deficit.

3. **Quantitative Resolution of the 2026 Space-Weather $\mathrm{N}_2\mathrm{O}$ Controversy (Biasiotti et al. 2026 vs. Kobayashi et al. 2026 vs. Panasenco 2026)**:
   - **Biasiotti et al. (2026, *ApJ* 996:43)**: Relativistic Bethe–Bloch CSDA integration of their Appendix Eq. (A1) Carrington-like spectrum ($\gamma = 0.1$, $E_0 = 60\text{ MeV}$) in $\mathrm{N}_2$ proves that $82.33\%$ of incident energy is deposited below $1\text{ hPa}$ ($E_s = 30.4\text{ MeV}$) and $31.87\%$ below $10\text{ hPa}$ ($109.6\text{ MeV}$), but only **$2.66\%$** below $50\text{ hPa}$ ($278.4\text{ MeV}$) and **$0.26\%$** below $100\text{ hPa}$ ($425.8\text{ MeV}$). Because $99.74\%$ of proton energy stops above $100\text{ hPa}$ and their model omits vertical diffusion (Sec. 5) and UV-shielding haze, $\mathrm{N}_2\mathrm{O}$ is photolyzed locally to $7.7\times 10^{-17}\text{–}8.4\times 10^{-8}\text{ ppm}$ (Table 2), limiting warming to $\Delta T = +0.01\text{ to }+0.32\text{ K}$ (Table 3, CO-dominated at $71.4\text{–}145.9\text{ ppm}$).
   - **Kobayashi et al. (2026, arXiv:2603.18206)**: Four independent quantitative discrepancies invalidate their claim of 100–400 ppmv $\mathrm{N}_2\mathrm{O}$ warming ($+12\text{ to }+16\text{ K}$) at 3.8 Ga: (i) *global mass-balance violation ($43.0\times\text{–}344.3\times$)* — their own $\Phi = 0.02\text{ mol m}^{-2}\text{ yr}^{-1}$ (p. 6) and $\tau = 20\text{–}40\text{ yr}$ (p. 10) over a 1-bar $90\%\mathrm{N}_2/10\%\mathrm{CO}_2$ column ($N_{\mathrm{col}} = 3.4435\times 10^5\text{ mol m}^{-2}$) cap steady-state $\mathrm{N}_2\mathrm{O}$ at **$1.16\text{–}2.32\text{ ppmv}$** ($1.11\text{–}2.21\text{ ppmv}$ for $99\%\mathrm{N}_2/1\%\mathrm{CO}_2$), yielding SMART forcing after $-33\%$ $1\%\text{ CO}_2$ overlap of only **$3.01\text{–}4.41\text{ W m}^{-2}$** ($1.57\text{–}2.30\text{ W m}^{-2}$ with $100\text{ ppm CH}_4$); (ii) *internal $G$-value inconsistency ($3{,}120.8\times$)* — $G = 0.4/100\text{ eV} = 2.4966\times 10^{16}\text{ molecules J}^{-1}$ (p. 6, p. 8) vs. $8\times 10^{12}\text{ molecules J}^{-1}$ (p. 12); (iii) *SEP power excess ($51.3\times\text{–}1{,}025\times$)* — requiring $1.529\times 10^{-2}\text{ W m}^{-2}$ vs. Panasenco (2026)'s 3.9 Ga atmospheric CME-deceleration SEP power $9.94\times 10^{-5}\text{ W m}^{-2}$; and (iv) *epoch mismatch ($93.6\times\text{–}574.9\times$) and XUV-escape contradiction* — applying a 125 Myr rapid-rotator spectrum to 3.8 Ga ($768\text{ Myr}$) omits $(768/125)^{3\pm 0.5}$ spin-down decay while violating Johnstone et al. (2021)'s XUV survival bound.
   - **Panasenco (2026, arXiv:2610.08758)**: Replacing Panasenco's unoverlapped square-root band scaling ($c_N = 0.3\text{ W m}^{-2}\text{ ppb}^{-1/2}$, yielding $+9.32\text{ W m}^{-2}$ and net $+4.70\text{ W m}^{-2}$ at $1\text{ ppm}$ with $R = 15$ fractal haze cooling $-4.62\text{ W m}^{-2}$) by line-by-line SMART $\mathrm{N}_2\mathrm{O}$ forcing plus Byrne & Goldblatt (2014, Fig. 12) spectral overlap (**$-33\%$** for $1\%\text{ CO}_2$; **$-65\%$** for $1\%\text{ CO}_2 + 100\text{ ppm CH}_4$, physically unavoidable when forming organic haze) **closes the fractal-haze $\mathrm{N}_2\mathrm{O}$ warming window**: at $1\text{ ppm}$ ($1\text{ bar }\mathrm{N}_2$, $f_\tau = 250$), even overlap-free SMART ($+4.08\text{ W m}^{-2}$; `ISCCP_raw`: $+4.40\text{ W m}^{-2}$) is net negative ($-0.54\text{ W m}^{-2}$), and with $\mathrm{CO}_2 + \mathrm{CH}_4$ overlap it drops to **$+1.43\text{ W m}^{-2}$** (net **$-3.19\text{ W m}^{-2}$**, $R_{\mathrm{crit}} = \mathbf{55.1}$). Across the full SMART domain $f_\tau \in [2, 2430]$ ($8\text{ ppb}\text{–}9.72\text{ ppm}$), net forcing with $\mathrm{CO}_2 + \mathrm{CH}_4$ overlap stays **strictly negative everywhere** at both $1\text{ bar }\mathrm{N}_2$ ($\min R_{\mathrm{crit}} = 21.5 > 15$; `ISCCP_raw`: $19.8 > 15$) and $0.5\text{ bar }\mathrm{N}_2$ ($\min R_{\mathrm{crit}} = 31.4 > 15$).

## Claim

partial result

## Which open part

Physics Commons problem **PC-94** asks which physical and radiative mechanisms offset the 20–25% fainter Archean Sun (3.8–2.5 Ga) while remaining consistent with geochemical proxy bounds on atmospheric pressure, $\mathrm{CO}_2$, and surface temperature. While 3D GCM syntheses (Charnay et al. 2020) established that a 1-bar temperate late-Archean climate is achievable with elevated $\mathrm{CO}_2$ and $\mathrm{CH}_4$, three concrete open sub-problems flagged in Charnay et al. (2020, Sec. 6) and raised by 2021–2026 literature remained quantitatively unresolved:

1. **Joint multi-epoch XUV–climate feasibility and pre-3.5 Ga nitrogen constraints**: How do Basinger et al. (2024)'s solar luminosity/mass-loss limits, Johnstone et al. (2021)'s XUV-escape $x_{\mathrm{CO}_2,\min}(t)$ floor, and line-by-line SMART radiative transfer jointly constrain $(W_{\mathrm{N}_2}, p_{\mathrm{N}_2}^{\mathrm{Dalton}}, p_{\mathrm{CO}_2}^{\mathrm{Dalton}})$ from 3.8 to 3.2 Ga when rigorously age-matched to paleotemperature proxies and compared in Dalton partial pressure against fluid-inclusion $\mathrm{N}_2$ limits (Marty et al. 2013; Avice et al. 2018)?
2. **The low-pressure Neoarchean (2.74 Ga) radiative vise**: Can a low-pressure atmosphere ($P_{\mathrm{tot}} \le 0.46\text{ bar}$, Som et al. 2016) simultaneously satisfy low paleosol $p_{\mathrm{CO}_2}$ ($\le 15\text{ mbar}$, Driese et al. 2011) and sustain liquid water, under both a no-added-cloud SMART baseline (consistent with Charnay et al. 2017) and conservative positive cloud-feedback brackets (Yan et al. 2022; CAM4), and what quantitative $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ or cooler-climate thresholds restore viability?
3. **The 2026 space-weather $\mathrm{N}_2\mathrm{O}$ contradiction**: Three 2026 studies spanning ten orders of magnitude in predicted Archean $\mathrm{N}_2\mathrm{O}$ — Biasiotti et al. (2026, *ApJ* 996:43, claiming null impact), Kobayashi et al. (2026, arXiv:2603.18206, claiming 100–400 ppmv resolves the FYSP), and Panasenco (2026, arXiv:2610.08758, claiming fractal-haze-shielded $\mathrm{N}_2\mathrm{O}$ yields net positive forcing) — directly contradict one another.

This work resolves these three quantitative sub-problems on a unified line-by-line radiative transfer basis. Full resolution of PC-94 remains open on the observational/geological side because proxy uncertainties in Archean $p_{\mathrm{CO}_2}$ (Driese et al. 2011 vs. Kanzaki & Murakami 2015 vs. Lehmer et al. 2020), Eoarchean ocean temperatures (no unmetamorphosed 3.8 Ga paleothermometer), cloud microphysics/inter-GCM cloud feedback spread, and coupled 3D dynamic-ocean/interactive-aerosol feedbacks are not yet closed by empirical data alone.

## Derivation

### 1. SMART Line-by-Line Radiative Framework, Column-Weight vs. Dalton Partial Pressure, and Cloud-Feedback Audit

From the Supplementary Information archive of Byrne & Goldblatt (2014, `10.5194/cp-10-1779-2014`), each SMART run is indexed by background $\mathrm{N}_2$ column weight $W_{\mathrm{N}_2} \in \{0.5, 1.0, 2.0\}\text{ bar}$ and gas column molar abundance $a_i = n_i / n_0$, where $n_0 = 1\text{ bar}/(\mu_{\mathrm{air}} g)$ with $\mu_{\mathrm{air}} = 28.97\text{ g mol}^{-1}$. Each run's `GAM.atm` file tabulates **mass mixing ratios** $w_i$. For a binary dry $\mathrm{N}_2\text{–}\mathrm{CO}_2$ atmosphere with surface water vapor $w_{\mathrm{H}_2\mathrm{O}}$ at total pressure $P_{\mathrm{tot}}$, the column weight is $W_i = w_i P_{\mathrm{tot}}$ ($W_{\mathrm{CO}_2} = (\mu_{\mathrm{CO}_2}/\mu_{\mathrm{air}}) a_{\mathrm{CO}_2}\text{ bar} = 1.5191\,a_{\mathrm{CO}_2}\text{ bar}$), whereas paleosol equilibria, fluid-inclusion Henry's-law dissolution, and thermospheric XUV escape depend respectively on **Dalton partial pressures** $p_i^{\mathrm{Dalton}}$ and **dry mole fraction** $x_{i,\mathrm{dry}}$:

$$x_{i,\mathrm{dry}} = \frac{w_i/\mu_i}{w_i/\mu_i + w_{\mathrm{N}_2}/\mu_{\mathrm{N}_2}}, \qquad p_i^{\mathrm{Dalton}} = \frac{w_i/\mu_i}{w_i/\mu_i + w_{\mathrm{N}_2}/\mu_{\mathrm{N}_2} + w_{\mathrm{H}_2\mathrm{O}}/\mu_{\mathrm{H}_2\mathrm{O}}}\,P_{\mathrm{tot}}.$$

#### Hydrostatic Conversion Between Column Weight $W_{\mathrm{N}_2}$ and Dalton Partial Pressure $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$
In hydrostatic equilibrium, dry surface pressure equals the summed dry column weights $P_{\mathrm{dry}} = W_{\mathrm{N}_2} + W_{\mathrm{CO}_2} = (n_{\mathrm{dry}}\bar{\mu}_{\mathrm{dry}}/A)\,g$, where $\bar{\mu}_{\mathrm{dry}} = (1 - x_{\mathrm{CO}_2,\mathrm{dry}})\mu_{\mathrm{N}_2} + x_{\mathrm{CO}_2,\mathrm{dry}}\mu_{\mathrm{CO}_2}$, while $W_{\mathrm{N}_2} = (n_{\mathrm{N}_2}\mu_{\mathrm{N}_2}/A)\,g$ and $p_{\mathrm{N}_2}^{\mathrm{Dalton}} = (1 - x_{\mathrm{CO}_2,\mathrm{dry}})P_{\mathrm{dry}}$. Taking their ratio cancels surface gravity $g$ and planetary area $A$ identically:

$$\frac{p_{\mathrm{N}_2}^{\mathrm{Dalton}}}{W_{\mathrm{N}_2}} = \frac{\bar{\mu}_{\mathrm{dry}}}{\mu_{\mathrm{N}_2}} = 1 + \left(\frac{\mu_{\mathrm{CO}_2}}{\mu_{\mathrm{N}_2}} - 1\right) x_{\mathrm{CO}_2,\mathrm{dry}} = 1 + 0.571015\,x_{\mathrm{CO}_2,\mathrm{dry}}.$$

Physically, mixing heavier $\mathrm{CO}_2$ ($\mu_{\mathrm{CO}_2} = 44.0095\text{ g mol}^{-1}$) into a fixed column mass of lighter $\mathrm{N}_2$ ($\mu_{\mathrm{N}_2} = 28.0134\text{ g mol}^{-1}$) compresses the pressure scale height $H = RT/(\bar{\mu}g)$ by $\mu_{\mathrm{N}_2}/\bar{\mu}$, raising ground-level $\mathrm{N}_2$ number density — and therefore Dalton partial pressure $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ — by $\bar{\mu}_{\mathrm{dry}}/\mu_{\mathrm{N}_2} > 1$ ($1.2279$ at $x_{\mathrm{CO}_2} = 0.3991$ [3.80 Ga]; $1.0857$ at $0.1501$ [3.50 Ga]; $1.0687$ at $0.1203$ [3.42 Ga]; $1.0506$ at $0.0887$ [3.30 Ga]). Conversely, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}/W_{\mathrm{CO}_2} = \bar{\mu}_{\mathrm{dry}}/\mu_{\mathrm{CO}_2} < 1$ ($0.7816$ at $x_{\mathrm{CO}_2} = 0.3991$, approaching $\mu_{\mathrm{N}_2}/\mu_{\mathrm{CO}_2} = 0.6365$ in the dilute limit). Including SMART's fixed surface water vapor ($p_{\mathrm{H}_2\mathrm{O}} = 0.0144\text{ bar}$ at $289\text{ K}$, verified in `verify.py` Section `[0]` against `GAM.atm` to machine precision $4.2\times 10^{-16}$) lowers $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ by only $0.4\text{–}0.8\%$ ($\le 0.005\text{ bar}$). Because fluid-inclusion $\mathrm{N}_2/^{36}\mathrm{Ar}$ proxies (Marty et al. 2013; Avice et al. 2018) measure Henry's-law dissolved atmospheric gases, they constrain $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ rather than $W_{\mathrm{N}_2}$.

For each SMART run across all 8 ISCCP cloud combinations, tropopause net longwave and shortwave fluxes are weighted by random-overlap cloud fractions: primary `BG14` weights $(0.25, 0.29, 0.39)$ (Goldblatt & Zahnle 2011, Sec. 3.4) and sensitivity `ISCCP_raw` weights $(0.22, 0.19, 0.27)$. With $S_{\mathrm{SMART}} = 4 \times 274.60 = 1098.4\text{ W m}^{-2} = 0.80705\,S_0$ ($S_0 = 1361\text{ W m}^{-2}$), tropopause forcing relative to pre-industrial Earth ($W_{\mathrm{N}_2} = 1\text{ bar}$, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 280\,\mu\mathrm{bar}$) scales shortwave forcing linearly with Basinger et al. (2024)'s luminosity $L(t)/L_0$:

$$\Delta F_{\mathrm{CO}_2}(W_{\mathrm{N}_2}, p_{\mathrm{CO}_2}^{\mathrm{Dalton}}; t) = \Delta F_{\mathrm{LW}} + \Delta F_{\mathrm{SW}}(S_{\mathrm{SMART}})\,\frac{L(t)/L_0}{S_{\mathrm{SMART}}/S_0}.$$

#### Calibration and Critical Audit of Yan et al. (2022) Cloud Feedback Against Charnay et al. (2017) (`verify.py` Section `[0]`)
1. **Archive calibration**: Zero net tropopause flux at $S_{\mathrm{SMART}}$ reproduces Byrne & Goldblatt (2014, Abstract: $0.32, 0.20, 0.11\text{ bar}$) to $\le 0.0041\text{ bar}$ ($0.3232, 0.2006, 0.1141\text{ bar}$); pre-industrial $\mathrm{N}_2$ pressure-broadening forcings ($-8.79, +10.64\text{ W m}^{-2}$) reproduce their Sec. 3.1 ($-9, +10\text{ W m}^{-2}$); strict monotonicity $\partial \Delta F_{\mathrm{CO}_2}/\partial W_{\mathrm{N}_2} > 0$ holds across $1\text{–}500\text{ mbar}$ (minimum gain $+8.74\text{ W m}^{-2}$ per doubling).
2. **Test of adding Yan et al. (2022) (+8.06 W m$^{-2}$) on top of linear $\lambda = 0.8\text{ K (W m}^{-2}\text{)}^{-1}$**: Comparing SMART against Charnay et al. (2017, Table 1) 3D LMDG GCM simulations at $3.8\text{ Ga}$ ($S = 1024\text{ W m}^{-2} \approx 0.752\,S_0$, $1\text{ bar }\mathrm{N}_2$, $p_{\mathrm{CH}_4} = 0$):

| $p_{\mathrm{CO}_2}$ (bar) | LMDG $T_s$ ($^\circ\mathrm{C}$) | LMDG Net CRE (SW+LW, $\mathrm{W\,m^{-2}}$) | SMART no-cloud ($\lambda=0.8$) | Residual (no-cloud) | SMART + Yan22 ($\lambda=0.8$) | Residual (+Yan22) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0.01 | $-11.8$ | $-13.8$ ($-38.3 + 24.5$) | $-12.0^\circ\mathrm{C}$ | $-0.2\text{ K}$ | $-5.5^\circ\mathrm{C}$ | $+6.3\text{ K}$ |
| 0.10 | $+7.4$ | $-22.2$ ($-47.1 + 24.9$) | $+8.9^\circ\mathrm{C}$ | $+1.5\text{ K}$ | $+15.3^\circ\mathrm{C}$ | $+7.9\text{ K}$ |
| 0.30 | $+22.1$ | $-21.6$ ($-42.4 + 20.8$) | $+25.7^\circ\mathrm{C}$ | $+3.6\text{ K}$ | $+32.1^\circ\mathrm{C}$ | $+10.0\text{ K}$ |
| 0.50 | $+34.7$ | $-14.4$ ($-30.4 + 16.0$) | $+35.2^\circ\mathrm{C}$ | $+0.5\text{ K}$ | $+41.6^\circ\mathrm{C}$ | $+6.9\text{ K}$ |
| 1.00 | $+59.5$ | $-5.2$ ($-19.4 + 14.2$) | $+49.1^\circ\mathrm{C}$ | $-10.4\text{ K}$ | $+55.5^\circ\mathrm{C}$ | $-4.0\text{ K}$ |

Across $0.01\text{–}0.50\text{ bar CO}_2$ — the entire regime spanning $-12^\circ\mathrm{C}$ to $+35^\circ\mathrm{C}$ where temperate ceilings are evaluated — **no-cloud SMART ($\lambda = 0.8$) tracks 3D LMDG within $0.2\text{–}3.6\text{ K}$ (RMSE $= 1.95\text{ K}$)**, whereas adding Yan et al. (2022)'s $+8.06\text{ W m}^{-2}$ pushes every point **$+6.3\text{ to }+10.0\text{ K}$ too warm (RMSE $= 7.91\text{ K}$)**. Three physical reasons explain why Yan et al. (2022) cannot be added on top of $\lambda = 0.8$ as a headline term:
- *(i) Effective 3D sensitivity*: As Charnay et al. (2020) note, 1D fixed-cloud models have $\lambda \approx 0.5\text{–}0.6\text{ K (W m}^{-2}\text{)}^{-1}$, whereas $\lambda = 0.8\text{–}1.0\text{ K (W m}^{-2}\text{)}^{-1}$ already incorporates interactive 3D cloud and sea-ice feedbacks.
- *(ii) Model-dependence and SW-only accounting*: Yan et al. (2022) simulated a fixed-SST, Cartesian $60^\circ\text{S–}60^\circ\text{N}$ aquaplanet in SAM (CAM3 radiation, high modern albedo $0.38$, $0.065\text{ bar CO}_2$ at $0.75\,S_0$) and isolated **shortwave** cloud radiative effect only (explicitly leaving LW CRE / $\mathrm{CO}_2$ spectral overlap unseparated, Sec. 4). In contrast, Charnay et al. (2017)'s 3D LMDG Net CRE at temperate 3.8 Ga climates ($-22.2$ and $-21.6\text{ W m}^{-2}$ at $0.10\text{–}0.30\text{ bar}$) closely matches modern Earth ($\sim -20\text{ W m}^{-2}$), showing near-zero net cloud offset below $35^\circ\mathrm{C}$.
- *(iii) Hot-climate nonlinearity at $1.00\text{ bar}$*: LMDG's warm jump from $+34.7^\circ\mathrm{C}$ ($0.50\text{ bar}$) to $+59.5^\circ\mathrm{C}$ ($1.00\text{ bar}$) coincides with a $+9.2\text{ W m}^{-2}$ drop in Net CRE ($-14.4 \to -5.2\text{ W m}^{-2}$) plus nonlinear water-vapor feedback above $35^\circ\mathrm{C}$ — a hot-regime destabilization, not a constant baseline shift at $T_s \le 35^\circ\mathrm{C}$.

Accordingly, we **drop Yan et al. (2022) from all headline results** and use the validated **no-cloud SMART baseline** ($\Delta F_{\mathrm{cld}} = 0$), presenting Yan et al. (2022) strictly as a labeled model-dependent sensitivity bracket.

---

### 2. Pillar 1: Age-Matched Eoarchean–Paleoarchean (3.8–3.2 Ga) XUV–Climate Coupling

From Basinger et al. (2024, $\mathrm{ASR}_0 = 240\text{ W m}^{-2}$), the solar deficit $\Delta F_\odot(t) = 240[1 - L(t)/L_0]$ declines from $59.18\text{ W m}^{-2}$ ($3.80\text{ Ga}$, $L/L_0 = 0.7534$) to $55.50\text{ W m}^{-2}$ ($3.50\text{ Ga}$), $54.45\text{ W m}^{-2}$ ($3.42\text{ Ga}$), $52.86\text{ W m}^{-2}$ ($3.30\text{ Ga}$), and $51.54\text{ W m}^{-2}$ ($3.20\text{ Ga}$), with combined solar-physics + mass-loss ($\Delta M \le 1.35\times 10^{-3}\,M_\odot$) uncertainty $\le +0.849\text{ W m}^{-2}$ ($3.8\text{ Ga}$) to $\le +0.616\text{ W m}^{-2}$ ($2.5\text{ Ga}$).

From Johnstone et al. (2021, Kompot hydrodynamic escape threshold $0.1\text{ bar Myr}^{-1}$), preventing catastrophic atmospheric stripping imposes a pressure-independent lower limit on dry $\mathrm{CO}_2$ mole fraction $x_{\mathrm{CO}_2,\min}(t)$. Medium- and fast-rotating young Suns require $x_{\mathrm{CO}_2,\min} > 1.0$ before $3.71\text{ Ga}$ and $3.58\text{ Ga}$, leaving only the slow-rotator (10th percentile) branch at $3.80\text{ Ga}$ ($x_{\mathrm{CO}_2,\min} = 0.3991$), declining to $0.1501$ ($3.50\text{ Ga}$), $0.1203$ ($3.42\text{ Ga}$), $0.0887$ ($3.30\text{ Ga}$), and $0.0607$ ($3.20\text{ Ga}$). At $3.50\text{–}3.30\text{ Ga}$, a medium-rotating young Sun is also viable with higher floors ($x_{\mathrm{CO}_2,\min} = 0.3933, 0.2886, 0.2034$).

Evaluating the SMART grid at the slow-rotator XUV floor $x_{\mathrm{CO}_2,\mathrm{dry}} = x_{\mathrm{CO}_2,\min}(t)$ (zero $\mathrm{CH}_4$, zero land reduction, **no-cloud baseline**):

| Epoch (Ga) | $x_{\mathrm{CO}_2,\min}^{\mathrm{slow}}$ | $W_{\mathrm{N}_2}$ (bar) | $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ (bar) | $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ (bar) | $\Delta F_{\mathrm{CO}_2}$ ($\mathrm{W\,m^{-2}}$) | Net (no-cloud) | $T_s$ no-cloud ($\lambda=0.6/0.8/1.0$, $^\circ\mathrm{C}$) | [Yan22 sens. $T_s$, $\lambda=0.8$] |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **3.80** | 0.3991 | 0.5 | 0.614 | 0.408 | +68.79 (ISCCP: +71.78) | **+9.60** | 20.8 / **22.7** / 24.6 | [29.1 $^\circ\mathrm{C}$] |
| **3.80** | 0.3991 | 1.0 | 1.228 | 0.815 | +96.41 (ISCCP: +98.78) | **+37.23** | 37.3 / **44.8** / 52.2 | [51.2 $^\circ\mathrm{C}$] |
| **3.50** | 0.1501 | 0.5 | 0.543 | 0.096 | +39.15 | $-16.36$ | 5.2 / 1.9 / $-1.4$ | [7.8 $^\circ\mathrm{C}$] |
| **3.50** | 0.1501 | 1.0 | 1.086 | 0.192 | +62.52 | +7.02 | 19.2 / 20.6 / 22.0 | [26.5 $^\circ\mathrm{C}$] |
| **3.50** | 0.1501 | 2.0 | 2.171 | 0.384 | +87.11 | +31.61 | 34.0 / 40.3 / 46.6 | [46.2 $^\circ\mathrm{C}$] |
| **3.42** | 0.1203 | 1.0 | 1.069 | 0.146 | +57.40 | +2.95 | 16.8 / 17.4 / 18.0 | [23.1 $^\circ\mathrm{C}$] |
| **3.42** | 0.1203 | 2.0 | 2.137 | 0.292 | +81.24 | +26.79 | 31.1 / 36.4 / 41.8 | [42.2 $^\circ\mathrm{C}$] |
| **3.30** | 0.0887 | 1.0 | 1.051 | 0.102 | +51.50 | $-1.37$ | 14.2 / 13.9 / 13.6 | [19.5 $^\circ\mathrm{C}$] |
| **3.30** | 0.0887 | 2.0 | 2.101 | 0.205 | +73.73 | +20.87 | 27.5 / 31.7 / 35.9 | [37.3 $^\circ\mathrm{C}$] |
| **3.20** | 0.0607 | 1.0 | 1.035 | 0.067 | +45.23 | $-6.32$ | 11.2 / 9.9 / 8.7 | [15.3 $^\circ\mathrm{C}$] |

#### Age-Matched Paleotemperature Constraints and Resulting $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ Bounds
Crucially, empirical Archean paleothermometers are **age-specific**:
- **3.2–3.5 Ga**: Blake et al. (2010) derived $26\text{–}35^\circ\mathrm{C}$ from phosphate $\delta^{18}\mathrm{O}_P$ in Barberton sediments.
- **3.42 Ga**: Hren et al. (2009) derived $<40^\circ\mathrm{C}$ from $\delta^{18}\mathrm{O}$–$\delta\mathrm{D}$ in the Buck Reef Chert.
- **3.80 Ga**: Neither Blake et al. (2010) nor Hren et al. (2009) constrains 3.80 Ga; 3.8 Ga Isua supracrustal rocks experienced amphibolite-facies metamorphism ($500\text{–}600^\circ\mathrm{C}$) and later resetting (Avice et al. 2018, Sec. 2.1), so direct field geology proves liquid oceans ($0\text{–}100^\circ\mathrm{C}$; Charnay et al. 2020) rather than $\le 35\text{–}40^\circ\mathrm{C}$ (and while Isson & Rauzi 2024 infer broadly clement early Earth conditions from multi-mineral oxygen-isotope ensembles, no unmetamorphosed 3.8 Ga empirical paleothermometer fixes a $\le 35\text{–}40^\circ\mathrm{C}$ ceiling). Temperate 3.8 Ga ceilings come from carbon-cycle models: Charnay et al. (2017) equilibrium $8.5\text{–}31.5^\circ\mathrm{C}$ and Krissansen-Totton et al. (2018) nominal 95% CI $-2\text{ to }+41^\circ\mathrm{C}$ (broad Archean range $0\text{–}50^\circ\mathrm{C}$).

Solving $\Delta F_{\mathrm{CO}_2}(W_{\mathrm{N}_2}) \le \Delta F_\odot + (T_{\mathrm{cap}} - 15^\circ\mathrm{C})/\lambda$ via interior $\log_2 W_{\mathrm{N}_2}$ interpolation on the unextrapolated SMART grid ($[0.5, 1.0]$ or $[0.5, 1.0, 2.0]\text{ bar}$, zero $\mathrm{CH}_4$) and converting to $p_{\mathrm{N}_2}^{\mathrm{Dalton}} = (\bar{\mu}_{\mathrm{dry}}/\mu_{\mathrm{N}_2})W_{\mathrm{N}_2}$ (`verify.py` Section `[1]`):

| Epoch (Ga) | Rotator | Temperature Ceiling & Basis | **No-Cloud $W_{\mathrm{N}_2}$ ($\lambda=0.8$)** | **No-Cloud $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ ($\lambda=0.8$)** | No-Cloud $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$ ($\lambda=0.6\text{–}1.0$) | [Yan22 sens. $W_{\mathrm{N}_2}$ / $p_{\mathrm{N}_2}^{\mathrm{Dalton}}$, $\lambda=0.8$] | Geochemical $p_{\mathrm{N}_2}$ Proxy at Matched Age |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **3.80** | Slow | $31.5^\circ\mathrm{C}$ (Charnay+17 carbon model; cond.) | $\le 0.659\text{ bar}$ | **$\le 0.810\text{ bar}$** | $0.962\text{–}0.730\text{ bar}$ | [$0.539$ / $0.661\text{ bar}$] | None (pre-3.5 Ga gap) |
| **3.80** | Slow | $35^\circ\mathrm{C}$ (conditional benchmark) | **$\le 0.736\text{ bar}$** | **$\le 0.903\text{ bar}$** | $1.114\text{–}0.797\text{ bar}$ | [$0.601$ / $0.738\text{ bar}$] | None (pre-3.5 Ga gap) |
| **3.80** | Slow | $40^\circ\mathrm{C}$ (conditional benchmark) | **$\le 0.861\text{ bar}$** | **$\le 1.057\text{ bar}$** | $>1.23\text{–}0.903\text{ bar}$ | [$0.703$ / $0.863\text{ bar}$] | None (pre-3.5 Ga gap) |
| **3.80** | Slow | $41^\circ\mathrm{C}$ (Krissansen-Totton+18 95% CI; cond.) | $\le 0.888\text{ bar}$ | **$\le 1.090\text{ bar}$** | $>1.23\text{–}0.926\text{ bar}$ | [$0.726$ / $0.891\text{ bar}$] | None (pre-3.5 Ga gap) |
| **3.80** | Slow | *Temp.-independent*: S-MIF $p_{\mathrm{CO}_2} \lesssim 0.8\text{ bar}$ | $\lesssim 0.981\text{ bar}$ | **$\lesssim 1.205\text{ bar}$** | *(independent of $\lambda$)* | *(independent of clouds)* | None (pre-3.5 Ga gap) |
| **3.50** | Slow | $35^\circ\mathrm{C}$ (Blake+10, **3.2–3.5 Ga**, empirical) | **$\le 1.660\text{ bar}$** | **$\le 1.802\text{ bar}$** | $>2.17\text{–}1.565\text{ bar}$ | [**$1.347$** / $1.463\text{ bar}$] | **Marty+13 (3.0–3.5 Ga): $\le 1.1\text{ bar}$ ($2\sigma$), possibly $\sim 0.5\text{ bar}$** |
| **3.50** | Slow | $40^\circ\mathrm{C}$ (sensitivity) | $\le 1.980\text{ bar}$ | $\le 2.150\text{ bar}$ | $>2.17\text{–}1.802\text{ bar}$ | [$1.607$ / $1.744\text{ bar}$] | Marty+13: $\le 1.1\text{ bar}$ |
| **3.50** | Medium | $35^\circ\mathrm{C}$ (Blake+10; med. rotator sens.) | $\le 0.685\text{ bar}$ | $\le 0.838\text{ bar}$ | $1.034\text{–}0.739\text{ bar}$ | [$0.568$ / $0.696\text{ bar}$] | Marty+13: $\le 1.1\text{ bar}$ |
| **3.42** | Slow | $40^\circ\mathrm{C}$ (Hren+09, **3.42 Ga**, empirical) | $>2.0\text{ bar}$ | **$>2.14\text{ bar}$** | $>2.14\text{–}2.029\text{ bar}$ | [$1.845$ / $1.972\text{ bar}$] | Marty+13 ($\le 1.1\text{ bar}$); Avice+18 ($<1\text{ bar}$) |
| **3.42** | Medium | $40^\circ\mathrm{C}$ (Hren+09; med. rotator sens.) | $\le 1.094\text{ bar}$ | $\le 1.274\text{ bar}$ | $1.714\text{–}1.075\text{ bar}$ | [$0.900$ / $1.048\text{ bar}$] | Marty+13 ($\le 1.1\text{ bar}$) |
| **3.30** | Slow | $35^\circ\mathrm{C}$ (Blake+10 at Avice+18 age) | $>2.0\text{ bar}$ | **$>2.10\text{ bar}$** | $>2.10\text{–}2.045\text{ bar}$ | [$1.832$ / $1.924\text{ bar}$] | **Avice+18 (3.30 Ga): $\le 0.40\text{–}0.51\text{ bar}$ ($1\sigma$), $<1\text{ bar}$ ($2\sigma$)** |

*(Moist-surface values including $p_{\mathrm{H}_2\mathrm{O}} = 0.0144\text{ bar}$ are $0.004\text{–}0.005\text{ bar}$ lower throughout, e.g., $0.899\text{ bar}$ vs. $0.903\text{ bar}$ at 3.80 Ga / $35^\circ\mathrm{C}$.)*

#### Direct Comparison with Geochemical $\mathrm{N}_2$ Limits and What the Radiative–Escape Method Adds
1. **Marty et al. (2013)** analyzed $\mathrm{N}_2/^{36}\mathrm{Ar}$ in hydrothermal quartz fluid inclusions from the 3.49 Ga Dresser and 3.46 Ga Apex formations (trapped fluid ages **3.0–3.5 Ga**), obtaining air-saturated water $\mathrm{N}_2/^{36}\mathrm{Ar} \le 0.7\text{–}1.4\times 10^4$ vs. modern ASW $1.02\text{–}1.31\times 10^4$ ($2\text{–}70^\circ\text{C}$, $0\text{–}16\text{ wt\% NaCl}$) and concluding **$p_{\mathrm{N}_2} \le 1.1\text{ bar}$** ($2\sigma$, scaled to modern $p_{\mathrm{N}_2} = 0.7906\text{ bar}$ assuming conserved atmospheric $^{36}\mathrm{Ar}$), possibly as low as $0.5\text{ bar}$.
2. **Avice et al. (2018)** applied the same technique to **$3.30 \pm 0.05\text{ Ga}$** Barberton quartz (BMGA3-9, Sec. 3.3 & Fig. 4a), finding maximum atmospheric $\mathrm{N}_2/^{36}\mathrm{Ar} = 6.6\times 10^3$ at $1\sigma$ (yielding $p_{\mathrm{N}_2} \le (6.6\times 10^3 / [1.02\text{–}1.31\times 10^4])\times 0.7906 = \mathbf{0.40\text{–}0.51\text{ bar}}$ at $1\sigma$; compiled as $\le 0.5\text{ bar}$ in Charnay et al. 2020 and $< 1\text{ bar}$ [$2\sigma$] in Catling & Zahnle 2020 Table 1) and rejecting $2\text{–}3\times$ modern $p_{\mathrm{N}_2}$ at $2\sigma$.
3. **Som et al. (2012, 2016)** constrained **2.7–2.74 Ga** total barometric pressure to $< 2\times$ modern (raindrops, likely $0.5\text{–}1.14\text{ bar}$) and $0.23 \pm 0.23\text{ bar}$ ($2\sigma$: $\le 0.46\text{ bar}$, basalt vesicles).
4. **What our radiative–escape constraint adds — and does NOT add**:
   - **At 3.50–3.30 Ga**, our slow-rotator, zero-$\mathrm{CH}_4$ no-cloud ceiling ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.80\text{ bar}$ at 3.50 Ga / $35^\circ\mathrm{C}$; $>2.1\text{ bar}$ at 3.42–3.30 Ga) is **weaker** than Marty et al. (2013) ($\le 1.1\text{ bar}$) and Avice et al. (2018) ($\le 0.5\text{ bar}$ [$1\sigma$] / $< 1\text{ bar}$ [$2\sigma$]). It therefore does **not** tighten the 3.5–3.3 Ga geochemical record; rather, it provides a completely independent radiative–aeronomical check (free of $^{36}\mathrm{Ar}$ conservation or hydrothermal-mixing assumptions) that rules out multi-bar ($\gtrsim 2\text{ bar}$) $\mathrm{N}_2$ atmospheres at 3.5 Ga — and shows that a **medium-rotating** young Sun at 3.50 Ga ($x_{\mathrm{CO}_2,\min} = 0.3933$) would tighten the radiative ceiling to $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.84\text{ bar}$ (comparable to modern air).
   - **At 3.80 Ga**, Avice et al. (2018, Sec. 4.1, p. 93) explicitly note that *"because of the scarcity of well-preserved rocks older than 3.5 Ga, there is, up to now, no constraints on the earlier stages"* (their Isua samples were reset at $2.3 \pm 0.3\text{ Ga}$). Our radiative–escape coupling bridges this **300–500 Myr pre-3.5 Ga gap** with a quantitative **conditional** constraint: under Johnstone et al. (2021)'s slow-rotator floor, temperate Eoarchean oceans ($\le 35\text{–}41^\circ\mathrm{C}$, matching carbon-cycle models Charnay et al. 2017 and Krissansen-Totton et al. 2018) require **$p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.90\text{–}1.09\text{ bar}$** (zero $\mathrm{CH}_4$, no-cloud, $\lambda = 0.8$; tighter with any biogenic $\mathrm{CH}_4$), while S-MIF UV transparency ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \lesssim 0.8\text{ bar}$) independently caps **$p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.20\text{ bar}$** without any temperature assumption. Conversely, $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \ge 1.23\text{ bar}$ ($W_{\mathrm{N}_2} \ge 1.0\text{ bar}$) at 3.80 Ga forces a warm-to-hot Eoarchean ($\ge 44.8^\circ\mathrm{C}$ linear no-cloud; $>50^\circ\mathrm{C}$ with LMDG nonlinearities).

Finally, completely independent of cloud parameterizations or temperature ceilings, comparing the vector-extracted 1-bar CAM4 "Optimal" trajectory of Wolf & Toon (2014) (from Charnay et al. 2020: $x_{\mathrm{CO}_2} = 0.0315, 0.0190, 0.0126, 0.0091, 0.0048$ at $3.800, 3.412, 3.129, 2.856, 2.508\text{ Ga}$) against $x_{\mathrm{CO}_2,\min}^{\mathrm{slow}}(t)$ exposes XUV-stability shortfalls of **$12.67\times, 6.17\times, 3.72\times, 1.98\times$** from $3.80$ to $2.86\text{ Ga}$ (clearing only at $2.51\text{ Ga}$, $x_{\mathrm{CO}_2,\min} = 0.0024$); even their 1-bar $\mathrm{CO}_2$-only curve ($0.2081$) falls $1.92\times$ short at $3.80\text{ Ga}$. At $3.5\text{ Ga}$, combining Zahnle et al. (2019)'s Xe-escape lower bound ($x_{\mathrm{CH}_4} \ge 0.5\%$, Catling & Zahnle 2020 Table 1) with Mak et al. (2023)'s 3D haze snowball threshold ($x_{\mathrm{CH}_4}/x_{\mathrm{CO}_2} < 0.15$) independently requires $x_{\mathrm{CO}_2} > 0.0333$, consistent with and weaker than Johnstone et al. (2021)'s $0.1501$.

---

### 3. Pillar 2: Neoarchean (2.74 Ga) Low-Pressure Radiative Vise

At $2.74\text{ Ga}$, Basinger et al. (2024) gives $L/L_0 = 0.8105$, $\Delta F_\odot = 45.47\text{ W m}^{-2}$, and solar uncertainty $\le +0.659\text{ W m}^{-2}$; Som et al. (2016) constrain total barometric pressure to $P_{\mathrm{tot}} = 0.23 \pm 0.23\text{ bar}$ ($2\sigma$: $\le 0.46\text{ bar}$). Because $\partial \Delta F_{\mathrm{CO}_2}/\partial W_{\mathrm{N}_2} > 0$ strictly across $[0.5, 2.0]\text{ bar}$, the unextrapolated SMART run at $W_{\mathrm{N}_2} = 0.5\text{ bar}$ ($P_{\mathrm{tot}} = 0.526\text{ bar} > 0.46\text{ bar}$) gives a **strict mathematical upper bound** on $\Delta F_{\mathrm{CO}_2}$ for every atmosphere satisfying Som et al. (2016)'s $2\sigma$ barometric ceiling.

At Driese et al. (2011)'s $2.69\text{ Ga}$ paleosol ceiling ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 15\text{ mbar}$, Catling & Zahnle 2020 Table 1):
- $\Delta F_{\mathrm{CO}_2}(0.5\text{ bar}) = +17.52\text{ W m}^{-2}$ vs. $\Delta F_{\mathrm{CO}_2}(1.0\text{ bar}) = +28.85\text{ W m}^{-2}$ (penalty $-11.33\text{ W m}^{-2}$; `ISCCP_raw`: $+19.02$ vs. $+29.82\text{ W m}^{-2}$).
- Across the entire HITRAN 2012 SMART $\mathrm{CH}_4$ archive at $0.5\text{ bar }\mathrm{N}_2$, near-IR stratospheric shortwave absorption caps tropopause $\mathrm{CH}_4$ forcing at **$+10.01\text{ W m}^{-2}$** (`ISCCP_raw`: $+9.96\text{ W m}^{-2}$) at $p_{\mathrm{CH}_4}^{\mathrm{Dalton}} = 0.60\text{ mbar}$ (consistent with Eager-Nash et al. 2023's 3D Unified Model cap of $<7\text{ K}$ / $\approx 8.5\text{ W m}^{-2}$ at $p_{\mathrm{CH}_4}/p_{\mathrm{CO}_2} \approx 0.1$).
- Summing greenhouse and feedback budgets against $\Delta F_\odot = 45.47\text{ W m}^{-2}$ (`verify.py` Section `[2]`):
  - **No-cloud baseline ($\Delta F_{\mathrm{cld}} = 0$, consistent with Pillar 1 & Charnay et al. 2017)**:
    - $\mathrm{CO}_2 + \mathrm{CH}_4\text{ peak} = 27.53\text{ W m}^{-2} \implies$ **288 K shortfall $= +17.94\text{ W m}^{-2}$** (`ISCCP_raw`: $+16.50\text{ W m}^{-2}$), implying $T_s = 273.6\text{ K}$ ($\lambda = 0.8$; $279.0\text{–}266.5\text{ K}$ for $\lambda = 0.5\text{–}1.2$).
    - Adding max continent reduction ($+5.0\text{ W m}^{-2}$) + Basinger et al. (2024) solar cap ($+0.66\text{ W m}^{-2}$): **288 K shortfall $= +12.28\text{ W m}^{-2}$** (`ISCCP_raw`: $+10.84\text{ W m}^{-2}$), implying $T_s = 278.2\text{ K}$ ($\lambda = 0.8$).
  - **Conservative upper-warming cloud sensitivity** (granting Yan et al. 2022 $+5.78\text{ W m}^{-2}$ or corrected CAM4 $+8.15\text{ W m}^{-2}$ to test whether a strong positive cloud feedback could close the gap):
    - $\mathrm{CO}_2 + \mathrm{CH}_4\text{ peak} + \text{Yan22}$: **288 K shortfall $= +12.16\text{ W m}^{-2}$** (`ISCCP_raw`: $+10.72\text{ W m}^{-2}$), implying $T_s = 278.3\text{ K}$ ($\lambda = 0.8$).
    - $+\text{Land}(5.0) + \text{Sun}(0.66)$: **288 K shortfall $= +6.51\text{ W m}^{-2}$** (`ISCCP_raw`: $+5.06\text{ W m}^{-2}$), implying $T_s = 282.8\text{ K}$ ($\lambda = 0.8$).
    - Substituting corrected CAM4 ($+8.15\text{ W m}^{-2}$): **288 K shortfall $= +4.14\text{ W m}^{-2}$** (`ISCCP_raw`: $+2.69\text{ W m}^{-2}$).
- **$\mathrm{H}_2\text{–}\mathrm{N}_2$ CIA upper bound**: Scaling from Wordsworth & Pierrehumbert (2013)'s $+24\text{ W m}^{-2}$ at $3\times\text{PAL }\mathrm{N}_2$ ($2.34\text{ bar}$) and $10\%\text{ H}_2$ ($0.26\text{ bar}$, $p_{\mathrm{N}_2} p_{\mathrm{H}_2} = 0.608\text{ bar}^2$) to $p_{\mathrm{N}_2} \le 0.5\text{ bar}$ with $x_{\mathrm{H}_2} \le 1\%$ ($p_{\mathrm{H}_2} \le 5\text{ mbar}$; Kuramoto et al. 2013, compiled in Charnay et al. 2020) or $p_{\mathrm{H}_2} < 10\text{ mbar}$ (detrital magnetite survival; Kadoya & Tajika 2019, Catling & Zahnle 2020 Table 1) reduces $\tau/\tau_{\mathrm{WP13}}$ by $243.4\times\text{–}121.7\times$, capping $\mathrm{H}_2\text{–}\mathrm{N}_2$ CIA at $0.10\text{–}0.20\text{ W m}^{-2}$ (linear) or at most $1.54\text{–}2.18\text{ W m}^{-2}$ (conservative $\sqrt{\tau}$ bound) — leaving $\ge 10.1\text{ W m}^{-2}$ (no-cloud) or $\ge 4.3\text{ W m}^{-2}$ (Yan22) unclosed at $288\text{ K}$.
- **Cooler/partially glaciated regime and viable higher-$p_{\mathrm{CO}_2}$ boundary**: Because glacial deposits occur at $2.9$ and $2.7\text{ Ga}$ (Charnay et al. 2020), habitability does not require continuous $288\text{ K}$; the implied $274\text{–}283\text{ K}$ water-belt states sit near Olson et al. (2022)'s 0.5-bar ROCKE-3D dynamic-ocean snowball boundary (where increasing ocean salinity from $20$ to $50\text{ g kg}^{-1}$ halves the snowball $p_{\mathrm{CO}_2}$ threshold). Inverting SMART across six epochs gives minimum $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ (mbar) for $288\text{ K}$ at $W_{\mathrm{N}_2} = 0.5\text{ bar}$ ($1.0\text{ bar}$ in parentheses):

| Epoch (Ga) | $\Delta F_\odot$ ($\mathrm{W\,m^{-2}}$) | No-Cloud $\mathrm{CO}_2$ (mbar) | No-Cloud $+\mathrm{CH}_4$ (mbar) | No-Cloud $+\text{Land}+\text{Sun}$ (mbar) | No-Cloud $280\text{ K}$ ($+\mathrm{CH}_4$) | [Yan22 sens.: $\mathrm{CO}_2$ / $+\mathrm{CH}_4$ / $+\text{Land}+\text{Sun}$] | Slow XUV Floor (mbar) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 3.80 | 59.18 | 275.6 (156.4) | 160.0 (87.2) | 117.0 (57.6) | 92.1 (41.0) | [178.8 / 103.8 / 72.5] | 407.7 (815.4) |
| 3.50 | 55.50 | 226.3 (126.8) | 131.4 (68.4) | 95.1 (43.2) | 73.5 (29.8) | [151.8 / 86.2 / 58.6] | 95.9 (191.8) |
| 3.20 | 51.54 | 182.7 (101.1) | 106.3 (50.8) | 74.9 (31.0) | 54.7 (20.7) | [127.2 / 70.5 / 43.8] | 33.4 (66.9) |
| 2.90 | 47.58 | 147.5 (77.4) | 83.5 (36.9) | 56.5 (21.7) | 38.2 (13.8) | [106.4 / 54.6 / 32.7] | 10.6 (21.2) |
| **2.74** | **45.47** | **131.5** (67.1) | **73.3** (30.6) | **46.6** (17.7) | **31.6** (10.9) | [**95.1 / 46.1 / 27.9**] | **6.4** (12.8) |
| 2.50 | 42.22 | 110.1 (52.1) | 58.1 (22.8) | 34.9 (12.5) | 23.6 (7.6) | [79.7 / 35.7 / 21.4] | 1.0 (2.0) |

At $2.74\text{ Ga}$ ($W_{\mathrm{N}_2} = 0.5\text{ bar}$), **all** no-cloud $288\text{ K}$ thresholds ($46.6, 73.3, 131.5\text{ mbar}$) and Yan22 brackets ($27.9, 46.1, 95.1\text{ mbar}$) lie inside Kanzaki & Murakami (2015)'s revised paleosols ($24\text{–}140\text{ mbar}$ at $2.77\text{ Ga}$; $22\text{–}700\text{ mbar}$ at $2.75\text{ Ga}$). For Lehmer et al. (2020)'s micrometeorite bound ($x_{\mathrm{CO}_2} > 70\%$) at Som et al. (2016)'s $0.46\text{ bar}$ ceiling ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 322\text{ mbar}$), SMART at $0.5\text{ bar }\mathrm{N}_2$ gives $\Delta F_{\mathrm{CO}_2} = +62.92\text{ W m}^{-2}$; applying a conservative factor-of-2 total-pressure reduction penalty ($-9.5\text{ to }-11.5\text{ W m}^{-2}$) still leaves $51.4\text{–}53.4\text{ W m}^{-2}$ (no-cloud; $57.2\text{–}59.2\text{ W m}^{-2}$ with Yan22) $> 45.47\text{ W m}^{-2}$.

---

### 4. Pillar 3: Quantitative Resolution of the 2026 Space-Weather $\mathrm{N}_2\mathrm{O}$ Controversy

#### 4.1 Biasiotti et al. (2026, *ApJ* 996:43): Spectral Energy Cutoff and Zero Vertical Diffusion
Biasiotti et al. (2026, Appendix Eq. A1) inject a continuous Carrington-like proton spectrum $dn_p/dE = C\,E^{\gamma} e^{-E/E_0}$ ($\gamma = 0.1$, $E_0 = 60\text{ MeV}$, normalized to $2.21\times 10^5\text{ cm}^{-2}\text{ s}^{-1}\text{ MeV}^{-1}$ at $10\text{ MeV}$), attenuated via relativistic Bethe–Bloch stopping (Eq. A2):

$$-\frac{dE}{dX} = K\frac{Z}{A}\frac{1}{\beta^2}\left[\ln\!\left(\frac{2 m_e c^2 \beta^2 \gamma_L^2}{I}\right) - \beta^2\right], \qquad R(E) = \int_{0}^{E}\!\left(-\frac{dE'}{dX}\right)^{-1} dE',$$

with $K = 0.307075\text{ MeV cm}^2\text{ g}^{-1}$, $Z/A = 0.5$, $I_{\mathrm{N}_2} = 82\text{ eV}$, and column mass $X(p) = p/g$. Integrating residual energy $E_{\mathrm{rem}}(E,p) = R^{-1}(R(E) - X(p))$ over $E \ge E_s(p)$ (`verify.py` Section `[3A]`) yields energy fractions deposited below $p$: $82.33\%$ below $1\text{ hPa}$ ($E_s = 30.4\text{ MeV}$), $31.87\%$ below $10\text{ hPa}$ ($109.6\text{ MeV}$), $2.66\%$ below $50\text{ hPa}$ ($278.4\text{ MeV}$), and **$0.26\%$** below $100\text{ hPa}$ ($425.8\text{ MeV}$). Because $99.74\%$ of proton energy stops above $100\text{ hPa}$ and their model omits vertical eddy diffusion (*"vertical diffusion of neutral and ion species is absent"*, Sec. 5) and UV-shielding haze, synthesized $\mathrm{N}_2\mathrm{O}$ is photolyzed locally to $7.7\times 10^{-17}\text{–}8.44\times 10^{-8}\text{ ppm}$ (Table 2), leaving CO ($71.4\text{–}145.9\text{ ppm}$) to produce the entire $\Delta T = +0.01\text{ to }+0.32\text{ K}$ warming (Table 3; $+0.19\text{ K}$ in their Airapetian case).

#### 4.2 Kobayashi et al. (2026, arXiv:2603.18206): Four Quantitative Discrepancies
Kobayashi et al. (2026) measure laboratory proton-irradiation yields $G(\mathrm{N}_2\mathrm{O}) = 0.4\text{ molecules}/100\text{ eV}$ (p. 6), infer a global early-Earth production flux $\Phi = 0.02\text{ mol m}^{-2}\text{ yr}^{-1}$ (p. 6), adopt residence time $\tau = 20\text{–}40\text{ yr}$ (p. 10), and prescribe **100–400 ppmv** $\mathrm{N}_2\mathrm{O}$ in ROCKE-3D at $3.8\text{ Ga}$ ($0.75\,S_0$, p. 11) to claim $+12\text{ to }+16\text{ K}$ warming. Auditing their equations (`verify.py` Section `[3B]`) identifies four compounding errors:
1. **Mass-balance violation ($43.0\times\text{–}344.3\times$)**: Over a 1-bar $90\%\mathrm{N}_2/10\%\mathrm{CO}_2$ column ($\bar{\mu} = 29.613\text{ g mol}^{-1}$, $N_{\mathrm{col}} = P_s/(\bar{\mu}g) = 3.4435\times 10^5\text{ mol m}^{-2}$), steady-state column conservation requires $\bar{x}_{\mathrm{N}_2\mathrm{O}} = \Phi\tau / N_{\mathrm{col}} = \mathbf{1.16\text{–}2.32\text{ ppmv}}$ ($1.11\text{–}2.21\text{ ppmv}$ in $99\%\mathrm{N}_2/1\%\mathrm{CO}_2$), which is $43.0\times\text{–}344.3\times$ below their ROCKE-3D input. At $1.16\text{–}2.32\text{ ppmv}$, line-by-line SMART $\mathrm{N}_2\mathrm{O}$ forcing ($4.49\text{–}6.59\text{ W m}^{-2}$ raw) drops after Byrne & Goldblatt (2014, Fig. 12)'s $-33\%$ $1\%\text{ CO}_2$ overlap to **$3.01\text{–}4.41\text{ W m}^{-2}$** ($1.57\text{–}2.30\text{ W m}^{-2}$ with $100\text{ ppm CH}_4$).
2. **Internal $G$-value discrepancy ($3{,}120.8\times$)**: $G = 0.4/100\text{ eV} = 2.4966\times 10^{16}\text{ molecules J}^{-1}$ (p. 6, p. 8) contradicts the $8\times 10^{12}\text{ molecules J}^{-1}$ stated in Sec. 4 (p. 12).
3. **CME SEP power excess ($51.3\times\text{–}1{,}025\times$)**: Sustaining $\Phi = 0.02\text{ mol m}^{-2}\text{ yr}^{-1}$ even at the higher $G$ requires deposited SEP power $P_{\mathrm{dep}} = 1.529\times 10^{-2}\text{ W m}^{-2}$, exceeding Panasenco (2026, Sec. 7.1)'s 3.9 Ga atmospheric SEP power ($9.94\times 10^{-5}\text{ W m}^{-2}$) by $153.8\times$ ($51.3\times$ at the $3\times$ connection rate; $1{,}025\times$ relative to deep deposition $f_{\mathrm{dep}} = 0.15$ at $E_b = 30\text{ MeV}$).
4. **Epoch mismatch ($93.6\times\text{–}574.9\times$) and XUV-escape contradiction**: Applying a $125\text{ Myr}$ ($4.44\text{ Ga}$) rapid-rotator spectrum (Fig. 4A) directly to $3.8\text{ Ga}$ ($768\text{ Myr}$) omits $(768/125)^{3\pm 0.5}$ spin-down decay ($231.9\times$ at $t^{-3}$), while violating Johnstone et al. (2021)'s XUV survival boundary for an $\mathrm{N}_2$-dominated atmosphere.

#### 4.3 Panasenco (2026, arXiv:2610.08758): Line-by-Line Closure of the Fractal-Haze $\mathrm{N}_2\mathrm{O}$ Window
Panasenco (2026, Sec. 7.2–7.3) finds haze-free 3.9 Ga CME-deceleration SEPs produce only $M_0 = 4\text{ ppb}$ $\mathrm{N}_2\mathrm{O}$, and proposes extending $\tau_{\mathrm{N}_2\mathrm{O}}$ by $f_\tau = M/M_0$ via fractal organic haze ($\tau_{\mathrm{UV}} = \ln f_\tau$, $\tau_{\mathrm{vis}} = \tau_{\mathrm{UV}}/R$ with $R = 15$, cooling $\Delta F_{\mathrm{haze}} = -k_h(1 - e^{-\tau_{\mathrm{vis}}})$ with $k_h = 15\text{ W m}^{-2}$), estimating $\mathrm{N}_2\mathrm{O}$ warming with the unoverlapped scaling $\Delta F_{\mathrm{N}_2\mathrm{O}}^{\mathrm{Pan}} = 0.3(\sqrt{M} - \sqrt{0.3})\text{ W m}^{-2}$.

Replacing this scaling with line-by-line SMART $\mathrm{N}_2\mathrm{O}$ forcing plus Byrne & Goldblatt (2014, Fig. 12)'s spectral overlap — **$-33\%$** in $1\%\text{ CO}_2$ and **$-65\%$** in $1\%\text{ CO}_2 + 100\text{ ppm CH}_4$ (physically required because organic haze synthesis demands $x_{\mathrm{CH}_4}/x_{\mathrm{CO}_2} \gtrsim 0.1$) — overturns the sign (`verify.py` Section `[3C]`):

| $M$ (ppb) | $f_\tau$ | $\tau_{\mathrm{UV}}$ | $\Delta F_{\mathrm{haze}}$ ($R=15$) | $\Delta F_{\mathrm{N}_2\mathrm{O}}^{\mathrm{Pan}}$ (Net) | SMART Raw (Net) | SMART $-33\%$ $\mathrm{CO}_2$ (Net) | SMART $-65\%$ $\mathrm{CO}_2+\mathrm{CH}_4$ (Net) | $R_{\mathrm{crit}}$ ($-65\%$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 100 | 25 | 3.22 | $-2.90$ | 2.84 ($-0.06$) | 0.80 ($-2.10$) | 0.54 ($-2.36$) | 0.28 (**$-2.62$**) | 170.8 |
| 300 | 75 | 4.32 | $-3.75$ | 5.03 (+1.28) | 1.88 ($-1.87$) | 1.26 ($-2.49$) | 0.66 (**$-3.09$**) | 96.3 |
| **1000** | **250** | **5.52** | **$-4.62$** | 9.32 (+4.70) | 4.08 (**$-0.54$**) | 2.74 (**$-1.88$**) | 1.43 (**$-3.19$**) | **55.1** |
| 2320 | 580 | 6.36 | $-5.19$ | 14.29 (+9.10) | 6.58 (+1.40) | 4.41 ($-0.78$) | 2.30 (**$-2.88$**) | 38.2 |
| 5000 | 1250 | 7.13 | $-5.68$ | 21.05 (+15.37) | 9.69 (+4.01) | 6.49 (+0.82) | 3.39 (**$-2.28$**) | 27.8 |
| 9500 | 2375 | 7.77 | $-6.07$ | 29.08 (+23.01) | 12.93 (+6.87) | 8.67 (+2.60) | 4.53 (**$-1.54$**) | 21.6 |

Here $R_{\mathrm{crit}} = -\tau_{\mathrm{UV}}/\ln(1 - \Delta F_{\mathrm{N}_2\mathrm{O}}/k_h)$ is the break-even UV/visible opacity ratio. Across the full SMART domain $f_\tau \in [2, 2430]$ ($8\text{ ppb}\text{–}9.72\text{ ppm}$), net forcing with $\mathrm{CO}_2 + \mathrm{CH}_4$ overlap stays **strictly negative everywhere** at both $1\text{ bar }\mathrm{N}_2$ (`BG14`: $\min R_{\mathrm{crit}} = 21.5 > 15$; `ISCCP_raw`: $\min R_{\mathrm{crit}} = 19.8 > 15$) and $0.5\text{ bar }\mathrm{N}_2$ ($\min R_{\mathrm{crit}} = 31.4 > 15$ under fixed column abundance). Even ignoring $\mathrm{CH}_4$ overlap entirely ($-33\%$ $\mathrm{CO}_2$ only), break-even requires $f_\tau = 875$ ($M = 3.50\text{ ppm}$, $\tau_{\mathrm{UV}} = 6.77$), an optical depth impossible to form without $\mathrm{CH}_4$. Space-weather $\mathrm{N}_2\mathrm{O}$ therefore remains climatically negligible across all three 2026 models once line-by-line radiative transfer, spectral overlap, mass balance, and spin-down scaling are enforced.

## Verification

The self-contained Python 3 script `verify.py` (stdlib, `numpy`, and `scipy` only; zero network calls and zero external file reads) embeds the SMART `.hrt`/`GAM.atm` tables of Byrne & Goldblatt (2014) alongside the solar, XUV-escape, 3D GCM, geochemical, and 2026 space-weather datasets and runs strict `assert` checks verifying:
1. SMART calibration ($0.32, 0.20, 0.11\text{ bar}$; $-9, +10\text{ W m}^{-2}$), strict monotonicity $\partial\Delta F_{\mathrm{CO}_2}/\partial W_{\mathrm{N}_2} > 0$, `GAM.atm` hydrostatic-to-Dalton identity (max relative error $4.18\times 10^{-16}$), and Charnay et al. (2017) LMDG Table 1 validation (no-cloud RMSE $= 1.95\text{ K}$ vs. $+7.91\text{ K}$ with Yan22 across $0.01\text{–}0.50\text{ bar}$).
2. Pillar 1 age-matched no-cloud and Yan22-sensitivity $(W_{\mathrm{N}_2}, p_{\mathrm{N}_2}^{\mathrm{Dalton}}, p_{\mathrm{CO}_2}^{\mathrm{Dalton}})$ bounds across $3.80, 3.50, 3.42, 3.30, 3.20\text{ Ga}$ (slow & medium rotators), temperature-independent 3.80 Ga S-MIF ceiling ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.205\text{ bar}$), Avice et al. (2018) $1\sigma$ conversion ($0.40\text{–}0.51\text{ bar}$), and Wolf & Toon (2014) XUV shortfalls ($12.67\times\text{–}1.98\times$).
3. Pillar 2 Neoarchean (2.74 Ga) 0.5-bar shortfalls under both the no-cloud baseline ($+17.94, +12.28\text{ W m}^{-2}$) and conservative Yan22/CAM4 cloud brackets ($+12.16, +6.51, +4.14\text{ W m}^{-2}$), $\mathrm{H}_2\text{–}\mathrm{N}_2$ CIA bounds, six-epoch minimum $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ tables (no-cloud and Yan22), and Lehmer et al. (2020) viability.
4. Pillar 3 Biasiotti et al. (2026) Bethe–Bloch CSDA energy deposition, Kobayashi et al. (2026) four-way audit, and Panasenco (2026) dense grid sweeps across $1\text{ bar}$ and $0.5\text{ bar }\mathrm{N}_2$.

Executed in isolation from `/tmp` with `python3 -W error::RuntimeWarning /workspace/submission/PC-000094/verify.py` (runtime: `0.66 s`, exit code `0`, zero warnings):

```text
====================================================================================
PC-94 (PC-000094) SELF-CONTAINED NUMERICAL VERIFICATION (REVISED)
====================================================================================

[0] SMART CALIBRATION, COLUMN-WEIGHT -> PARTIAL-PRESSURE CHECK & LMDG VALIDATION
  BG14 tropopause balance (net_LW + net_SW = 0 at S_SMART = 0.80705 S0):
    N2_0.5bar: W_CO2 balance = 0.3232 bar (BG14 Abstract: 0.32 bar, |diff|=0.0032 bar)
    N2_1bar  : W_CO2 balance = 0.2006 bar (BG14 Abstract: 0.20 bar, |diff|=0.0006 bar)
    N2_2bar  : W_CO2 balance = 0.1141 bar (BG14 Abstract: 0.11 bar, |diff|=0.0041 bar)
  BG14 Sec 3.1 PI N2 forcings: 0.5bar=-8.79 (-9), 1bar=+0.00 (0), 2bar=+10.64 (+10) W m^-2
  Strict monotonicity d(dF_CO2)/d(W_N2) > 0 verified across 1-500 mbar (min gain/doubling = +8.74 W m^-2)
  GAM.atm hydrostatic-Dalton identity verified across high-CO2 grid (max rel err = 4.18e-16)
  Conversion factor pN2_Dalton / W_N2 = mu_dry / mu_N2 = 1 + 0.5710*x_CO2:
    3.80 Ga (x=0.3991): dry=1.2279 (0.601 bar W_N2 -> 0.738 bar pN2_D)
    3.50 Ga (x=0.1501): dry=1.0857 | 3.42 Ga (x=0.1203): dry=1.0687 | 3.30 Ga (x=0.0887): dry=1.0506

  Cross-validation vs Charnay+17 3D LMDG Table 1 (3.8 Ga, 1 bar N2, pCH4=0):
    pCO2=0.01 bar | LMDG=-11.8 C (NetCRE=-13.8) | noCld(0.8)=-12.0 C (-0.2 K) | +Yan22(0.8)= -5.5 C (+6.3 K)
    pCO2=0.10 bar | LMDG= +7.4 C (NetCRE=-22.2) | noCld(0.8)= +8.9 C (+1.5 K) | +Yan22(0.8)=+15.3 C (+7.9 K)
    pCO2=0.30 bar | LMDG=+22.1 C (NetCRE=-21.6) | noCld(0.8)=+25.7 C (+3.6 K) | +Yan22(0.8)=+32.1 C (+10.0 K)
    pCO2=0.50 bar | LMDG=+34.7 C (NetCRE=-14.4) | noCld(0.8)=+35.2 C (+0.5 K) | +Yan22(0.8)=+41.6 C (+6.9 K)
    pCO2=1.00 bar | LMDG=+59.5 C (NetCRE= -5.2) | noCld(0.8)=+49.1 C (-10.4 K) | +Yan22(0.8)=+55.5 C (-4.0 K)
  0.01-0.50 bar summary: no-cloud RMSE=1.95 K (max |err|=3.6 K); +Yan22 RMSE=7.91 K (systematically +6.3 to +10.0 K too warm)
  LMDG NetCRE at temperate 0.10-0.30 bar is -22.2 to -21.6 W m^-2 (near modern ~-20); +9.2 W m^-2 weakening occurs only >35 C (0.5->1.0 bar)
  -> DECISION: Drop Yan22 from headline bounds; use no-cloud SMART baseline (Yan22 reported only as model-dependent sensitivity).

------------------------------------------------------------------------------------
[1] PILLAR 1: AGE-MATCHED EOARCHEAN-PALEOARCHEAN (3.8-3.2 Ga) XUV-CLIMATE MAP
------------------------------------------------------------------------------------

  Epoch 3.80 Ga: L/L0=0.7534, Deficit=59.18 W m^-2, x_CO2_min(slow)=0.3991, pN2_D/W_N2(dry)=1.2279
    W_N2=0.5b (pN2_D=0.614b, pCO2_D=0.408b, P_dry=1.022b): dF_CO2= 68.79 (ISCCP: 71.78) | net(noCld)= +9.60 -> T_s(0.6/0.8/1.0)=20.8/22.7/24.6 C | [Yan22: +17.66, T0.8=29.1 C]
    W_N2=1.0b (pN2_D=1.228b, pCO2_D=0.815b, P_dry=2.043b): dF_CO2= 96.41 (ISCCP: 98.78) | net(noCld)=+37.23 -> T_s(0.6/0.8/1.0)=37.3/44.8/52.2 C | [Yan22: +45.29, T0.8=51.2 C]
    W_N2=2.0b: x_min=0.3991 > archive max 0.3265 (at max: dF_CO2=111.68, net(noCld)=+52.49 W m^-2)

  Epoch 3.50 Ga: L/L0=0.7687, Deficit=55.50 W m^-2, x_CO2_min(slow)=0.1501, pN2_D/W_N2(dry)=1.0857
    W_N2=0.5b (pN2_D=0.543b, pCO2_D=0.096b, P_dry=0.639b): dF_CO2= 39.15 (ISCCP: 41.26) | net(noCld)=-16.36 -> T_s(0.6/0.8/1.0)= 5.2/ 1.9/-1.4 C | [Yan22:  -8.94, T0.8= 7.8 C]
    W_N2=1.0b (pN2_D=1.086b, pCO2_D=0.192b, P_dry=1.278b): dF_CO2= 62.52 (ISCCP: 64.61) | net(noCld)= +7.02 -> T_s(0.6/0.8/1.0)=19.2/20.6/22.0 C | [Yan22: +14.43, T0.8=26.5 C]
    W_N2=2.0b (pN2_D=2.171b, pCO2_D=0.384b, P_dry=2.555b): dF_CO2= 87.11 (ISCCP: 88.41) | net(noCld)=+31.61 -> T_s(0.6/0.8/1.0)=34.0/40.3/46.6 C | [Yan22: +39.02, T0.8=46.2 C]

  Epoch 3.42 Ga: L/L0=0.7731, Deficit=54.45 W m^-2, x_CO2_min(slow)=0.1203, pN2_D/W_N2(dry)=1.0687
    W_N2=0.5b (pN2_D=0.534b, pCO2_D=0.073b, P_dry=0.607b): dF_CO2= 34.73 (ISCCP: 36.82) | net(noCld)=-19.72 -> T_s(0.6/0.8/1.0)= 3.2/-0.8/-4.7 C | [Yan22: -12.49, T0.8= 5.0 C]
    W_N2=1.0b (pN2_D=1.069b, pCO2_D=0.146b, P_dry=1.215b): dF_CO2= 57.40 (ISCCP: 59.37) | net(noCld)= +2.95 -> T_s(0.6/0.8/1.0)=16.8/17.4/18.0 C | [Yan22: +10.18, T0.8=23.1 C]
    W_N2=2.0b (pN2_D=2.137b, pCO2_D=0.292b, P_dry=2.430b): dF_CO2= 81.24 (ISCCP: 82.45) | net(noCld)=+26.79 -> T_s(0.6/0.8/1.0)=31.1/36.4/41.8 C | [Yan22: +34.02, T0.8=42.2 C]

  Epoch 3.30 Ga: L/L0=0.7797, Deficit=52.86 W m^-2, x_CO2_min(slow)=0.0887, pN2_D/W_N2(dry)=1.0506
    W_N2=0.5b (pN2_D=0.525b, pCO2_D=0.051b, P_dry=0.576b): dF_CO2= 30.21 (ISCCP: 32.08) | net(noCld)=-22.65 -> T_s(0.6/0.8/1.0)= 1.4/-3.1/-7.6 C | [Yan22: -15.70, T0.8= 2.4 C]
    W_N2=1.0b (pN2_D=1.051b, pCO2_D=0.102b, P_dry=1.153b): dF_CO2= 51.50 (ISCCP: 53.30) | net(noCld)= -1.37 -> T_s(0.6/0.8/1.0)=14.2/13.9/13.6 C | [Yan22:  +5.58, T0.8=19.5 C]
    W_N2=2.0b (pN2_D=2.101b, pCO2_D=0.205b, P_dry=2.306b): dF_CO2= 73.73 (ISCCP: 74.77) | net(noCld)=+20.87 -> T_s(0.6/0.8/1.0)=27.5/31.7/35.9 C | [Yan22: +27.82, T0.8=37.3 C]

  Epoch 3.20 Ga: L/L0=0.7852, Deficit=51.54 W m^-2, x_CO2_min(slow)=0.0607, pN2_D/W_N2(dry)=1.0347
    W_N2=0.5b (pN2_D=0.517b, pCO2_D=0.033b, P_dry=0.551b): dF_CO2= 25.47 (ISCCP: 27.10) | net(noCld)=-26.08 -> T_s(0.6/0.8/1.0)=-0.6/-5.9/-11.1 C | [Yan22: -19.36, T0.8=-0.5 C]
    W_N2=1.0b (pN2_D=1.035b, pCO2_D=0.067b, P_dry=1.102b): dF_CO2= 45.23 (ISCCP: 46.81) | net(noCld)= -6.32 -> T_s(0.6/0.8/1.0)=11.2/ 9.9/ 8.7 C | [Yan22:  +0.40, T0.8=15.3 C]
    W_N2=2.0b (pN2_D=2.069b, pCO2_D=0.134b, P_dry=2.203b): dF_CO2= 65.72 (ISCCP: 66.53) | net(noCld)=+14.18 -> T_s(0.6/0.8/1.0)=23.5/26.3/29.2 C | [Yan22: +20.90, T0.8=31.7 C]

  Age-matched N2 upper bounds (HEADLINE = no-cloud SMART, zero CH4; [Yan22] shown as sensitivity):
    3.80 Ga (Charnay+17 carbon-cycle max 31.5 C; conditional)
      NO-CLOUD lam=0.8: W<=0.659b, pN2_D<=0.810b (moist 0.805b) | lam=0.6..1.0: [W<=0.783b, pN2_D<=0.962b (moist 0.958b) .. W<=0.594b, pN2_D<=0.730b (moist 0.726b)]
      [Yan22]  lam=0.8: W<=0.539b, pN2_D<=0.661b (moist 0.657b)
    3.80 Ga (conditional 35 C; no empirical 3.8 Ga proxy)
      NO-CLOUD lam=0.8: W<=0.736b, pN2_D<=0.903b (moist 0.899b) | lam=0.6..1.0: [W<=0.907b, pN2_D<=1.114b (moist 1.109b) .. W<=0.649b, pN2_D<=0.797b (moist 0.793b)]
      [Yan22]  lam=0.8: W<=0.601b, pN2_D<=0.738b (moist 0.734b)
    3.80 Ga (conditional 40 C; no empirical 3.8 Ga proxy)
      NO-CLOUD lam=0.8: W<=0.861b, pN2_D<=1.057b (moist 1.053b) | lam=0.6..1.0: [W>1.0b (pN2_D>1.23b) .. W<=0.736b, pN2_D<=0.903b (moist 0.899b)]
      [Yan22]  lam=0.8: W<=0.703b, pN2_D<=0.863b (moist 0.859b)
    3.80 Ga (Krissansen-Totton+18 95% CI max 41 C; cond.)
      NO-CLOUD lam=0.8: W<=0.888b, pN2_D<=1.090b (moist 1.086b) | lam=0.6..1.0: [W>1.0b (pN2_D>1.23b) .. W<=0.754b, pN2_D<=0.926b (moist 0.922b)]
      [Yan22]  lam=0.8: W<=0.726b, pN2_D<=0.891b (moist 0.887b)
    3.50 Ga (Blake+10 3.2-3.5 Ga = 35 C; slow rotator)
      NO-CLOUD lam=0.8: W<=1.660b, pN2_D<=1.802b (moist 1.797b) | lam=0.6..1.0: [W>2.0b (pN2_D>2.17b) .. W<=1.442b, pN2_D<=1.565b (moist 1.561b)]
      [Yan22]  lam=0.8: W<=1.347b, pN2_D<=1.463b (moist 1.458b)
    3.50 Ga (40 C sensitivity; slow rotator)
      NO-CLOUD lam=0.8: W<=1.980b, pN2_D<=2.150b (moist 2.145b) | lam=0.6..1.0: [W>2.0b (pN2_D>2.17b) .. W<=1.660b, pN2_D<=1.802b (moist 1.797b)]
      [Yan22]  lam=0.8: W<=1.607b, pN2_D<=1.744b (moist 1.739b)
    3.50 Ga (Blake+10 35 C; MEDIUM rotator sensitivity)
      NO-CLOUD lam=0.8: W<=0.685b, pN2_D<=0.838b (moist 0.834b) | lam=0.6..1.0: [W<=0.844b, pN2_D<=1.034b (moist 1.030b) .. W<=0.604b, pN2_D<=0.739b (moist 0.735b)]
      [Yan22]  lam=0.8: W<=0.568b, pN2_D<=0.696b (moist 0.692b)
    3.42 Ga (Hren+09 3.42 Ga chert < 40 C; slow rotator)
      NO-CLOUD lam=0.8: W>2.0b (pN2_D>2.14b) | lam=0.6..1.0: [W>2.0b (pN2_D>2.14b) .. W<=1.898b, pN2_D<=2.029b (moist 2.024b)]
      [Yan22]  lam=0.8: W<=1.845b, pN2_D<=1.972b (moist 1.967b)
    3.42 Ga (Blake+10 35 C; slow rotator)
      NO-CLOUD lam=0.8: W<=1.898b, pN2_D<=2.029b (moist 2.024b) | lam=0.6..1.0: [W>2.0b (pN2_D>2.14b) .. W<=1.642b, pN2_D<=1.754b (moist 1.749b)]
      [Yan22]  lam=0.8: W<=1.539b, pN2_D<=1.644b (moist 1.639b)
    3.42 Ga (Hren+09 40 C; MEDIUM rotator sensitivity)
      NO-CLOUD lam=0.8: W<=1.094b, pN2_D<=1.274b (moist 1.270b) | lam=0.6..1.0: [W<=1.471b, pN2_D<=1.714b (moist 1.709b) .. W<=0.923b, pN2_D<=1.075b (moist 1.071b)]
      [Yan22]  lam=0.8: W<=0.900b, pN2_D<=1.048b (moist 1.044b)
    3.30 Ga (Avice+18 age + Blake+10 35 C; slow rotator)
      NO-CLOUD lam=0.8: W>2.0b (pN2_D>2.10b) | lam=0.6..1.0: [W>2.0b (pN2_D>2.10b) .. W<=1.946b, pN2_D<=2.045b (moist 2.040b)]
      [Yan22]  lam=0.8: W<=1.832b, pN2_D<=1.924b (moist 1.919b)
    3.30 Ga (Avice+18 age + Blake+10 35 C; MEDIUM rotator)
      NO-CLOUD lam=0.8: W<=1.218b, pN2_D<=1.359b (moist 1.354b) | lam=0.6..1.0: [W<=1.535b, pN2_D<=1.713b (moist 1.708b) .. W<=1.060b, pN2_D<=1.183b (moist 1.178b)]
      [Yan22]  lam=0.8: W<=1.004b, pN2_D<=1.120b (moist 1.116b)

  3.80 Ga temperature-independent S-MIF UV ceiling (pCO2_D <= ~0.8 bar) + slow XUV floor:
    pN2_Dalton <= 1.205 bar (W_N2 <= 0.981 bar)

  Published geochemical pN2 limits (Dalton partial pressure) vs our age-matched bounds:
    Marty+13 (3.0-3.5 Ga, Pilbara quartz)  : pN2 <= 1.1 bar (2s, possibly ~0.5 bar) | our 3.5 Ga no-cloud (35 C): <= 1.80 bar (WEAKER)
    Avice+18 (3.30+/-0.05 Ga, Barberton)   : N2/36Ar<=6.6e3 (1s) -> pN2 <= 0.40-0.51 bar (1s), <1 bar (2s, CZ20) | our 3.3 Ga: >2.10 bar (WEAKER)
    Som+12/16 (2.74 Ga, vesicles/raindrops): P_tot <= 0.46 bar (2s, 2.74 Ga)        | no XUV overheating bound at 2.74 Ga
    Pre-3.5 Ga gap (3.80 Ga, no proxy)     : NO fluid-inclusion proxy               | our 3.8 Ga no-cloud: <=0.90-1.09 bar (cond. 35-41 C); <=1.20 bar (S-MIF)

  Wolf & Toon (2014) 1-bar CAM4 curves (vector-extracted) vs Johnstone+21 slow-rotator floor:
    3.800 Ga: x_min_slow=0.3991 | WT14 Opt=31.50 mbar (short by 12.67x) | WT14 CO2-only=208.09 mbar (x_min/x_only=1.92x)
    3.412 Ga: x_min_slow=0.1173 | WT14 Opt=19.00 mbar (short by  6.17x) | WT14 CO2-only=115.60 mbar (x_min/x_only=1.01x)
    3.129 Ga: x_min_slow=0.0469 | WT14 Opt=12.60 mbar (short by  3.72x) | WT14 CO2-only= 81.37 mbar (x_min/x_only=0.58x)
    2.856 Ga: x_min_slow=0.0180 | WT14 Opt= 9.10 mbar (short by  1.98x) | WT14 CO2-only= 60.00 mbar (x_min/x_only=0.30x)
    2.508 Ga: x_min_slow=0.0024 | WT14 Opt= 4.80 mbar (short by  0.50x) | WT14 CO2-only= 39.82 mbar (x_min/x_only=0.06x)
  3.5 Ga Xe-escape (x_CH4>=0.5%) + 3D haze (CH4/CO2<0.15) -> x_CO2 > 0.0333 (consistent with J21 slow=0.1501)

------------------------------------------------------------------------------------
[2] PILLAR 2: NEOARCHEAN (2.74 Ga) LOW-PRESSURE RADIATIVE VISE (NO-CLOUD & CLOUD BRACKETS)
------------------------------------------------------------------------------------
  2.74 Ga: L/L0=0.8105, Deficit=45.47 W m^-2, [Sensitivity: Yan22=5.78, CAM4=8.15], SunCap<=0.659 W m^-2

  [BG14 ] pCO2_D=15 mbar at W_N2=0.5 bar (strict upper bound for Som+16 P_tot<=0.46 bar):
    dF_CO2(0.5b)=17.52 vs 1b=28.85 (penalty=-11.33 W m^-2); CH4_peak(0.5b)=+10.01 (at pCH4_D=0.60 mbar)
    NO-CLOUD 288 K shortfall : Base(CO2+CH4pk)=+17.94 | +Land(5)+Sun(0.66)=+12.28 W m^-2
    [Cloud+] 288 K shortfall : +Yan22=+12.16 | +Yan22+Land+Sun=+6.51 | +CAM4+Land+Sun=+4.14 W m^-2
    NoCld Base  : T_s(lam=0.5/0.8/1.0/1.2) = 279.0/273.6/270.1/266.5 K | gap@283K(0.8)=+11.69 | gap@278K(0.8)=+5.44 W m^-2
    NoCld Opt   : T_s(lam=0.5/0.8/1.0/1.2) = 281.9/278.2/275.7/273.3 K | gap@283K(0.8)=+6.03 | gap@278K(0.8)=-0.22 W m^-2
    Yan22 Base  : T_s(lam=0.5/0.8/1.0/1.2) = 281.9/278.3/275.8/273.4 K | gap@283K(0.8)=+5.91 | gap@278K(0.8)=-0.34 W m^-2
    Yan22 Opt   : T_s(lam=0.5/0.8/1.0/1.2) = 284.7/282.8/281.5/280.2 K | gap@283K(0.8)=+0.26 | gap@278K(0.8)=-5.99 W m^-2

  [ISCCP] pCO2_D=15 mbar at W_N2=0.5 bar (strict upper bound for Som+16 P_tot<=0.46 bar):
    dF_CO2(0.5b)=19.02 vs 1b=29.82 (penalty=-10.80 W m^-2); CH4_peak(0.5b)=+9.96 (at pCH4_D=0.60 mbar)
    NO-CLOUD 288 K shortfall : Base(CO2+CH4pk)=+16.50 | +Land(5)+Sun(0.66)=+10.84 W m^-2
    [Cloud+] 288 K shortfall : +Yan22=+10.72 | +Yan22+Land+Sun=+5.06 | +CAM4+Land+Sun=+2.69 W m^-2
    NoCld Base  : T_s(lam=0.5/0.8/1.0/1.2) = 279.8/274.8/271.5/268.2 K | gap@283K(0.8)=+10.25 | gap@278K(0.8)=+4.00 W m^-2
    NoCld Opt   : T_s(lam=0.5/0.8/1.0/1.2) = 282.6/279.3/277.2/275.0 K | gap@283K(0.8)=+4.59 | gap@278K(0.8)=-1.66 W m^-2
    Yan22 Base  : T_s(lam=0.5/0.8/1.0/1.2) = 282.6/279.4/277.3/275.1 K | gap@283K(0.8)=+4.47 | gap@278K(0.8)=-1.78 W m^-2
    Yan22 Opt   : T_s(lam=0.5/0.8/1.0/1.2) = 285.5/284.0/282.9/281.9 K | gap@283K(0.8)=-1.19 | gap@278K(0.8)=-7.44 W m^-2

  H2-N2 CIA upper bound at pN2 <= 0.5 bar (scaled from Wordsworth & Pierrehumbert 2013 +24 W m^-2):
    Kuramoto+13 xH2<=1% @ 0.5 bar     : tau_ratio=1/243.4 -> linear=0.10, conservative sqrt=1.54 W m^-2
    Kadoya & Tajika 2019 pH2<10 mbar  : tau_ratio=1/121.7 -> linear=0.20, conservative sqrt=2.18 W m^-2

  Multi-epoch minimum pCO2_Dalton (mbar) for 288 K at W_N2=0.5 bar (1.0 bar in parentheses):
  [NO-CLOUD HEADLINE]
    3.80 Ga: CO2=275.6 (156.4) | +CH4=160.0 (87.2) | +Land+Sun=117.0 (57.6) | 280K(+CH4)=92.1 (41.0) | XUV_floor=407.7 (815.4) mbar
    3.50 Ga: CO2=226.3 (126.8) | +CH4=131.4 (68.4) | +Land+Sun= 95.1 (43.2) | 280K(+CH4)=73.5 (29.8) | XUV_floor= 95.9 (191.8) mbar
    3.20 Ga: CO2=182.7 (101.1) | +CH4=106.3 (50.8) | +Land+Sun= 74.9 (31.0) | 280K(+CH4)=54.7 (20.7) | XUV_floor= 33.4 ( 66.9) mbar
    2.90 Ga: CO2=147.5 ( 77.4) | +CH4= 83.5 (36.9) | +Land+Sun= 56.5 (21.7) | 280K(+CH4)=38.2 (13.8) | XUV_floor= 10.6 ( 21.2) mbar
    2.74 Ga: CO2=131.5 ( 67.1) | +CH4= 73.3 (30.6) | +Land+Sun= 46.6 (17.7) | 280K(+CH4)=31.6 (10.9) | XUV_floor=  6.4 ( 12.8) mbar
    2.50 Ga: CO2=110.1 ( 52.1) | +CH4= 58.1 (22.8) | +Land+Sun= 34.9 (12.5) | 280K(+CH4)=23.6 ( 7.6) | XUV_floor=  1.0 (  2.0) mbar
  [YAN22 SENSITIVITY]
    3.80 Ga: CO2=178.8 ( 97.5) | +CH4=103.8 (48.1) | +Land+Sun= 72.5 (28.9) | 280K(+CH4)=52.8 (19.3) | XUV_floor=407.7 (815.4) mbar
    3.50 Ga: CO2=151.8 ( 79.5) | +CH4= 86.2 (37.7) | +Land+Sun= 58.6 (22.0) | 280K(+CH4)=40.1 (14.3) | XUV_floor= 95.9 (191.8) mbar
    3.20 Ga: CO2=127.2 ( 63.8) | +CH4= 70.5 (28.3) | +Land+Sun= 43.8 (16.1) | 280K(+CH4)=30.0 ( 9.9) | XUV_floor= 33.4 ( 66.9) mbar
    2.90 Ga: CO2=106.4 ( 49.0) | +CH4= 54.6 (20.9) | +Land+Sun= 32.7 (11.3) | 280K(+CH4)=22.2 ( 6.9) | XUV_floor= 10.6 ( 21.2) mbar
    2.74 Ga: CO2= 95.1 ( 42.2) | +CH4= 46.1 (17.5) | +Land+Sun= 27.9 ( 9.2) | 280K(+CH4)=18.5 ( 5.5) | XUV_floor=  6.4 ( 12.8) mbar
    2.50 Ga: CO2= 79.7 ( 32.9) | +CH4= 35.7 (12.9) | +Land+Sun= 21.4 ( 6.8) | 280K(+CH4)=14.0 ( 3.8) | XUV_floor=  1.0 (  2.0) mbar

  Lehmer+20 (x_CO2=0.70) at Som+16 ceiling (P_tot=0.46 bar -> pCO2_D=322 mbar):
    SMART N2_0.5bar dF_CO2(322 mbar)=62.92 W m^-2 | pressure-adjusted NO-CLOUD=51.4-53.4 [+Yan22=57.2-59.2] vs deficit 45.47 -> VIABLE

------------------------------------------------------------------------------------
[3] PILLAR 3: RESOLUTION OF THE 2026 SPACE-WEATHER N2O CONTROVERSY
------------------------------------------------------------------------------------

  (3A) Biasiotti et al. (2026, ApJ 996:43) Eq. (A1)-(A2) Bethe-Bloch CSDA penetration in N2:
    p=  1.0 hPa (X=  1.02 g cm^-2): E_s= 30.4 MeV | E>E_s carries 92.18% | deposited below p = 82.33%
    p= 10.0 hPa (X= 10.20 g cm^-2): E_s=109.6 MeV | E>E_s carries 48.51% | deposited below p = 31.87%
    p= 50.0 hPa (X= 50.99 g cm^-2): E_s=278.4 MeV | E>E_s carries  6.19% | deposited below p =  2.66%
    p=100.0 hPa (X=101.97 g cm^-2): E_s=425.8 MeV | E>E_s carries  0.79% | deposited below p =  0.26%

  (3B) Kobayashi et al. (2026, arXiv:2603.18206) mass-balance, unit, power & age-scaling audit:
    Column N_col (1 bar, 90%N2/10%CO2) = 3.4435e+05 mol m^-2
    Global steady-state N2O = Phi*tau/N_col = 1.16-2.32 ppmv (99%N2/1%CO2: 1.11-2.21 ppmv)
    ROCKE-3D prescribed 100-400 ppmv exceeds steady state by 43.0x - 344.3x
    Corrected SMART N2O forcing at 1.16-2.32 ppmv: raw=4.49-6.59 | w/1% CO2 (-33%)=3.01-4.41 | w/CO2+CH4 (-65%)=1.57-2.30 W m^-2
    Internal G-value inconsistency: p.6 G=0.4/100eV = 2.4966e+16 mol/J vs p.12 8.0e+12 mol/J -> ratio = 3120.8x
    Required deposited SEP power: 1.5287e-02 W m^-2 vs Panasenco 3.9 Ga 9.9401e-05 W m^-2 -> 153.8x (impact), 51.3x (3x conn), 1025x (deep Eb=30 MeV)
    Age-scaling omission (125 -> 768 Myr, t^(-3+/-0.5)): factor 93.6x - 574.9x (nominal t^-3: 231.9x)

  (3C) Panasenco (2026, Sec. 7.3) fractal-haze N2O audit vs SMART + BG14 Fig. 12 overlap:

    [BG14 ] 1 bar N2 (x_N2O = M0 * f_tau, M0 = 4 ppb, R = 15, k_h = 15 W m^-2):
      M=  100 ppb (f_tau=  25, tau_UV=3.22, haze=-2.90): Pan= 2.84 (net=-0.06) | raw= 0.80 (net=-2.10) | CO2(-33%)=0.54 (net=-2.36, Rc=88.5) | CO2+CH4(-65%)=0.28 (net=-2.62, Rc=170.8)
      M=  300 ppb (f_tau=  75, tau_UV=4.32, haze=-3.75): Pan= 5.03 (net=+1.28) | raw= 1.88 (net=-1.87) | CO2(-33%)=1.26 (net=-2.49, Rc=49.3) | CO2+CH4(-65%)=0.66 (net=-3.09, Rc= 96.3)
      M= 1000 ppb (f_tau= 250, tau_UV=5.52, haze=-4.62): Pan= 9.32 (net=+4.70) | raw= 4.08 (net=-0.54) | CO2(-33%)=2.74 (net=-1.88, Rc=27.4) | CO2+CH4(-65%)=1.43 (net=-3.19, Rc= 55.1)
      M= 2320 ppb (f_tau= 580, tau_UV=6.36, haze=-5.19): Pan=14.29 (net=+9.10) | raw= 6.58 (net=+1.40) | CO2(-33%)=4.41 (net=-0.78, Rc=18.3) | CO2+CH4(-65%)=2.30 (net=-2.88, Rc= 38.2)
      M= 5000 ppb (f_tau=1250, tau_UV=7.13, haze=-5.68): Pan=21.05 (net=+15.37) | raw= 9.69 (net=+4.01) | CO2(-33%)=6.49 (net=+0.82, Rc=12.6) | CO2+CH4(-65%)=3.39 (net=-2.28, Rc= 27.8)
      M= 9500 ppb (f_tau=2375, tau_UV=7.77, haze=-6.07): Pan=29.08 (net=+23.01) | raw=12.93 (net=+6.87) | CO2(-33%)=8.67 (net=+2.60, Rc= 9.0) | CO2+CH4(-65%)=4.53 (net=-1.54, Rc= 21.6)

    [ISCCP] 1 bar N2 (x_N2O = M0 * f_tau, M0 = 4 ppb, R = 15, k_h = 15 W m^-2):
      M=  100 ppb (f_tau=  25, tau_UV=3.22, haze=-2.90): Pan= 2.84 (net=-0.06) | raw= 0.87 (net=-2.02) | CO2(-33%)=0.59 (net=-2.31, Rc=80.9) | CO2+CH4(-65%)=0.31 (net=-2.59, Rc=156.3)
      M=  300 ppb (f_tau=  75, tau_UV=4.32, haze=-3.75): Pan= 5.03 (net=+1.28) | raw= 2.04 (net=-1.71) | CO2(-33%)=1.37 (net=-2.39, Rc=45.2) | CO2+CH4(-65%)=0.71 (net=-3.04, Rc= 88.6)
      M= 1000 ppb (f_tau= 250, tau_UV=5.52, haze=-4.62): Pan= 9.32 (net=+4.70) | raw= 4.40 (net=-0.22) | CO2(-33%)=2.95 (net=-1.67, Rc=25.2) | CO2+CH4(-65%)=1.54 (net=-3.08, Rc= 51.0)
      M= 2320 ppb (f_tau= 580, tau_UV=6.36, haze=-5.19): Pan=14.29 (net=+9.10) | raw= 7.06 (net=+1.88) | CO2(-33%)=4.73 (net=-0.45, Rc=16.8) | CO2+CH4(-65%)=2.47 (net=-2.71, Rc= 35.3)
      M= 5000 ppb (f_tau=1250, tau_UV=7.13, haze=-5.68): Pan=21.05 (net=+15.37) | raw=10.36 (net=+4.69) | CO2(-33%)=6.94 (net=+1.27, Rc=11.5) | CO2+CH4(-65%)=3.63 (net=-2.05, Rc= 25.8)
      M= 9500 ppb (f_tau=2375, tau_UV=7.77, haze=-6.07): Pan=29.08 (net=+23.01) | raw=13.80 (net=+7.73) | CO2(-33%)=9.24 (net=+3.18, Rc= 8.1) | CO2+CH4(-65%)=4.83 (net=-1.24, Rc= 20.0)

    Dense grid sweep [f_tau in 2..2430 (8 ppb..9.72 ppm)] at 1 bar N2 (CO2+CH4 -65% overlap):
      max net forcing = -0.66 W m^-2 (BG14), -0.66 W m^-2 (ISCCP) -> STRICTLY NEGATIVE EVERYWHERE
      min R_crit across entire grid = 21.5 (BG14), 19.8 (ISCCP) (> ideal fractal R=15)
      CO2-only (-33%, zero CH4) break-even at 1 bar requires f_tau=875 (M=3.50 ppm, tau_UV=6.77)
    0.5 bar N2 (CO2+CH4 -65% overlap, f_tau up to 2500):
      Case A (fixed M <= 10 ppm): max net = -0.66 W m^-2 (STRICTLY NEGATIVE)
      Case B (fixed column a <= 10 ppm, x <= 19.5 ppm): max net = -0.66 W m^-2, min R_crit = 31.4
        (f_tau=250: net=-3.61, Rc=79.4; f_tau=2500: net=-2.78, Rc=31.4)

====================================================================================
ALL VERIFICATION ASSERTIONS PASSED (EXIT 0)
====================================================================================
```

## Sources

Only sources directly opened and verified in this work are listed:

1. Sagan, C., & Mullen, G. (1972), "Earth and Mars: Evolution of Atmospheres and Surface Temperatures," *Science* 177(4043), 52–56 (abstract opened via EuropePMC). DOI: `10.1126/science.177.4043.52` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID%3A17756316&resultType=core&format=json>
2. Hren, M. T., Tice, M. M., & Chamberlain, C. P. (2009), "Oxygen and hydrogen isotope evidence for a temperate climate 3.42 billion years ago," *Nature* 462, 205–208 (abstract and metadata opened via EuropePMC/Crossref). DOI: `10.1038/nature08518` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1038/nature08518&resultType=core&format=json>
3. Blake, R. E., Chang, S. J., & Lepland, A. (2010), "Phosphate oxygen isotopic evidence for a temperate and biologically active Archaean ocean," *Nature* 464, 1029–1032 (abstract and metadata opened via EuropePMC/Crossref). DOI: `10.1038/nature08952` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1038/nature08952&resultType=core&format=json>
4. Goldblatt, C., & Zahnle, K. J. (2011), "Clouds and the Faint Young Sun Paradox," *Climate of the Past* 7, 203–220 (full LaTeX opened). arXiv: `1102.3209` · DOI: `10.5194/cp-7-203-2011` · URL: <https://arxiv.org/abs/1102.3209>
5. Feulner, G. (2012), "The faint young Sun problem," *Reviews of Geophysics* 50, RG2006 (full LaTeX opened). arXiv: `1204.4449` · DOI: `10.1029/2011RG000375` · URL: <https://arxiv.org/abs/1204.4449>
6. Som, S. M., Catling, D. C., Harnmeijer, J. P., Polivka, P. M., & Buick, R. (2012), "Air density 2.7 billion years ago limited to less than twice modern levels by fossil raindrop imprints," *Nature* 484, 359–362 (abstract and metadata opened via EuropePMC/Crossref). DOI: `10.1038/nature10890` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1038/nature10890&resultType=core&format=json>
7. Wordsworth, R., & Pierrehumbert, R. (2013), "Hydrogen-nitrogen greenhouse warming in Earth's early atmosphere," *Science* 339(6115), 64–67 (abstract opened via EuropePMC). DOI: `10.1126/science.1225759` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1126/science.1225759&resultType=core&format=json>
8. Marty, B., Zimmermann, L., Pujol, M., Burgess, R., & Philippot, P. (2013), "Nitrogen Isotopic Composition and Density of the Archean Atmosphere," *Science* 342(6154), 101–104 (full manuscript PDF opened via HAL). DOI: `10.1126/science.1240971` · URL: <https://hal.science/hal-01346331>
9. Byrne, B., & Goldblatt, C. (2014), "Radiative forcings for 28 potential Archean greenhouse gases," *Climate of the Past* 10, 1779–1801 (full LaTeX opened; Supplementary SMART archive tables embedded in `verify.py`). arXiv: `1409.1880` · DOI: `10.5194/cp-10-1779-2014` · URL: <https://arxiv.org/abs/1409.1880>
10. Kanzaki, Y., & Murakami, T. (2015), "Estimates of atmospheric $\mathrm{CO}_2$ in the Neoarchean–Paleoproterozoic from paleosols," *Geochimica et Cosmochimica Acta* 159, 190–219 (metadata opened via Crossref; numerical paleosol ranges cross-checked in Charnay et al. 2020 & Catling & Zahnle 2020). DOI: `10.1016/j.gca.2015.03.011` · URL: <https://api.crossref.org/works/10.1016/j.gca.2015.03.011>
11. Som, S. M., Buick, R., Hagadorn, J. W., Blake, T. S., Perreault, J. M., Harnmeijer, J. P., & Catling, D. C. (2016), "Earth's air pressure 2.7 billion years ago constrained to less than half of modern levels," *Nature Geoscience* 9, 448–451 (metadata opened via Crossref; $0.23 \pm 0.23\text{ bar}$ confirmed in Catling & Zahnle 2020 Table 1 & Olson et al. 2022). DOI: `10.1038/ngeo2713` · URL: <https://api.crossref.org/works/10.1038/ngeo2713>
12. Charnay, B., Le Hir, G., Fluteau, F., Forget, F., & Catling, D. C. (2017), "A warm or a cold early Earth? New insights from a 3-D climate-carbon model," *Earth and Planetary Science Letters* 474, 97–109 (full LaTeX opened). arXiv: `1706.06842` · DOI: `10.1016/j.epsl.2017.06.029` · URL: <https://arxiv.org/abs/1706.06842>
13. Avice, G., Marty, B., Burgess, R., Hofmann, A., Philippot, P., Zahnle, K., & Zakharov, D. (2018), "Evolution of atmospheric xenon and other noble gases inferred from Archean to Paleoproterozoic rocks," *Geochimica et Cosmochimica Acta* 232, 82–100 (full PDF opened via HAL). DOI: `10.1016/j.gca.2018.04.018` · URL: <https://hal.science/hal-01851888>
14. Krissansen-Totton, J., Arney, G. N., & Catling, D. C. (2018), "Constraining the climate and ocean pH of the early Earth with a geological carbon cycle model," *PNAS* 115(16), 4105–4110 (full XML opened via EuropePMC). DOI: `10.1073/pnas.1721296115` · URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC5910859/>
15. Catling, D. C., & Zahnle, K. J. (2020), "The Archean atmosphere," *Science Advances* 6(9), eaax1420 (full XML opened via EuropePMC). DOI: `10.1126/sciadv.aax1420` · URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC7043912/>
16. Lehmer, O. R., Catling, D. C., Buick, R., Brownlee, D. E., & Newport, S. (2020), "Atmospheric $\mathrm{CO}_2$ levels from 2.7 billion years ago inferred from micrometeorite oxidation," *Science Advances* 6(4), eaay4644 (abstract opened via EuropePMC). DOI: `10.1126/sciadv.aay4644` · URL: <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1126/sciadv.aay4644&resultType=core&format=json>
17. Charnay, B., Wolf, E. T., Marty, B., & Forget, F. (2020), "Is the Faint Young Sun Problem for Earth Solved?," *Space Science Reviews* 216, 90 (full LaTeX opened). arXiv: `2006.06265` · DOI: `10.1007/s11214-020-00711-9` · URL: <https://arxiv.org/abs/2006.06265>
18. Johnstone, C. P., Lammer, H., Kislyakova, K. G., Scherf, M., & Güdel, M. (2021), "The young Sun's XUV-activity as a constraint for lower $\mathrm{CO}_2$-limits in the Earth's Archean atmosphere," *Earth and Planetary Science Letters* 576, 117197 (full LaTeX opened). arXiv: `2109.01604` · DOI: `10.1016/j.epsl.2021.117197` · URL: <https://arxiv.org/abs/2109.01604>
19. Olson, S. L., Jansen, M. F., Abbot, D. S., Halevy, I., & Goldblatt, C. (2022), "The Effect of Ocean Salinity on Climate and Its Implications for Earth's Habitability," *Geophysical Research Letters* 49, e2021GL095748 (full LaTeX opened). arXiv: `2205.06785` · DOI: `10.1029/2021GL095748` · URL: <https://arxiv.org/abs/2205.06785>
20. Yan, M., Yang, J., Zhang, Y., & Huang, H. (2022), "Cloud Feedback on Earth's Long-term Climate Simulated by a Near-global Cloud-permitting Model," *Geophysical Research Letters* 49, e2022GL100152 (full LaTeX and Supporting Information PDF opened). arXiv: `2209.02519` · DOI: `10.1029/2022GL100152` · URL: <https://arxiv.org/abs/2209.02519>
21. Eager-Nash, J. K., Mayne, N. J., Nicholson, A. E., Prins, J. E., Young, O. C. F., Daines, S. J., Sergeev, D. E., Lambert, F. H., Manners, J., Boutle, I. A., Wolf, E. T., Kamp, I. E. E., Kohary, K., & Lenton, T. M. (2023), "3D climate simulations of the Archean find that methane has a strong cooling effect at high concentrations," *JGR: Atmospheres* 128, e2022JD037544 (full LaTeX opened). arXiv: `2302.12518` · DOI: `10.1029/2022JD037544` · URL: <https://arxiv.org/abs/2302.12518>
22. Mak, M. T., Mayne, N. J., Sergeev, D. E., Manners, J., Eager-Nash, J. K., Arney, G., Hébrard, E., & Kohary, K. (2023), "3D simulations of the Archean Earth including photochemical haze profiles," *JGR: Atmospheres* 128, e2023JD039343 (full PDF opened). arXiv: `2310.06818` · DOI: `10.1029/2023JD039343` · URL: <https://arxiv.org/abs/2310.06818>
23. Isson, T., & Rauzi, S. (2024), "Oxygen isotope ensemble reveals Earth's seawater, temperature, and carbon cycle history," *Science* 383(6683), 666–670 (abstract and metadata opened via EuropePMC/Crossref). DOI: `10.1126/science.adg1366` · URL: <https://api.crossref.org/works/10.1126/science.adg1366>
24. Basinger, C., Pinsonneault, M., Bastelberger, S. T., Gaudi, B. S., & Domagal-Goldman, S. D. (2024), "Constraints on the Early Luminosity History of the Sun: Applications to the Faint Young Sun Problem" (full LaTeX opened). arXiv: `2409.03823` · URL: <https://arxiv.org/abs/2409.03823>
25. Goldblatt, C., Eager-Nash, J. K., & Horne, J. E. (2024), "Evolution of the Archean Atmosphere" (full LaTeX opened). arXiv: `2409.13105` · URL: <https://arxiv.org/abs/2409.13105>
26. Biasiotti, L., Simonetti, P., Locci, D., Cecchi-Pestellini, C., Vladilo, G., Calderone, L., Dogo, F., Monai, S., & Ivanovski, S. L. (2026), "The Impact of Space Weather on Earth's Atmospheric Chemistry and Climate: Is $\mathrm{N}_2\mathrm{O}$ a Solution to the Faint Young Sun Paradox?," *The Astrophysical Journal* 996(1), 43 (full HTML and Crossref metadata opened). DOI: `10.3847/1538-4357/ae200a` · URL: <https://iopscience.iop.org/article/10.3847/1538-4357/ae200a>
27. Kobayashi, K., Airapetian, V. S., Udo, T., Mouri, S., Kebukawa, Y., Fukuda, H., Oguri, Y., Hagura, N., Way, M. J., Gronoff, G., & Wolf, E. T. (2026), "Proton Irradiation of Primitive Atmospheres of Young Exoplanets and early Earth: $\mathrm{N}_2\mathrm{O}$ Greenhouse Warming and Prebiotic Synthesis" (full PDF opened). arXiv: `2603.18206` · URL: <https://arxiv.org/abs/2603.18206>
28. Panasenco, O. A. (2026), "Coronal Mass Ejections from the Young Sun: Deceleration-Powered Solar Energetic Particles as a Self-Extinguishing Forcing of the Early Earth" (full LaTeX opened). arXiv: `2610.08758` · URL: <https://arxiv.org/abs/2610.08758>
29. Wikipedia contributors, "Faint young Sun paradox," *Wikipedia* (HTML opened). URL: <https://en.wikipedia.org/wiki/Faint_young_Sun_paradox>

## Comparison with known results

### Earlier Physics Commons Submissions
GitHub searches of `OpenRSI-Foundation/physics-commons` (`-H "User-Agent: physics-commons-research"`, 2026-12-29) for `"[PC-94]" in:title` and `"[PC-000094]" in:title` returned **only issue #11852** (the initial version of this submission, which claimed $W_{\mathrm{N}_2} \le 0.60\text{–}0.70\text{ bar}$ at 3.8 Ga using 3.2–3.5 Ga paleothermometers and Yan et al. 2022's $+8.06\text{ W m}^{-2}$ cloud term) and **zero other submissions** to PC-94. This revision directly resolves all three review items raised on #11852 (dropping Yan et al. 2022 from headline bounds, matching paleothermometers to their true ages, and converting column weights to Dalton partial pressures for direct comparison with Marty et al. 2013 and Avice et al. 2018).

### Comparison with Best Published Literature and What Is New

1. **Relative to Marty et al. (2013), Avice et al. (2018), Charnay et al. (2020), and Wolf & Toon (2014)**:
   - *Published record*: Fluid-inclusion $\mathrm{N}_2/^{36}\mathrm{Ar}$ measurements constrain Dalton partial pressure $p_{\mathrm{N}_2} \le 1.1\text{ bar}$ ($2\sigma$, possibly $\sim 0.5\text{ bar}$) at **3.0–3.5 Ga** (Marty et al. 2013) and $p_{\mathrm{N}_2} \le 0.40\text{–}0.51\text{ bar}$ ($1\sigma$) / $< 1\text{ bar}$ ($2\sigma$, Catling & Zahnle 2020) at **$3.30 \pm 0.05\text{ Ga}$** (Avice et al. 2018), with no fluid-inclusion coverage before $3.5\text{ Ga}$. Meanwhile, Charnay et al. (2020) highlighted Wolf & Toon (2014)'s 1-bar optimal low-$\mathrm{CO}_2$ curve ($31.5\text{ mbar}$ at $3.8\text{ Ga}$ to $4.8\text{ mbar}$ at $2.5\text{ Ga}$) and flagged low-pressure ($P \le 0.5\text{ bar}$) Neoarchean budgets as open (Sec. 6).
   - *What is new (and honest scope)*:
     - Coupling line-by-line SMART forcings (no-cloud baseline validated within $1.95\text{ K}$ RMSE against Charnay et al. 2017's 3D LMDG) to Johnstone et al. (2021)'s XUV-escape floor demonstrates that Wolf & Toon (2014)'s 1-bar optimal curve is **atmospherically unstable from 3.80 to 2.86 Ga** ($12.67\times\text{–}1.98\times$ below $x_{\mathrm{CO}_2,\min}^{\mathrm{slow}}$) and that a $1\text{ bar}$ $W_{\mathrm{N}_2}$ ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} = 1.228\text{ bar}$) atmosphere at $3.80\text{ Ga}$ produces a **reverse-FYSP surplus of $+37.23\text{ W m}^{-2}$** ($T_s = 44.8^\circ\mathrm{C}$ linear, $>50^\circ\mathrm{C}$ with nonlinear LMDG response, $p_{\mathrm{CO}_2}^{\mathrm{Dalton}} = 0.815\text{ bar}$).
     - Converting column weights cleanly to Dalton partial pressures ($p_{\mathrm{N}_2}^{\mathrm{Dalton}}/W_{\mathrm{N}_2} = \bar{\mu}_{\mathrm{dry}}/\mu_{\mathrm{N}_2}$) and matching ages shows honestly that at **3.50–3.30 Ga**, the slow-rotator zero-$\mathrm{CH}_4$ radiative–escape bound ($p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 1.80\text{ bar}$ at $3.50\text{ Ga}$/$35^\circ\mathrm{C}$; $>2.1\text{ bar}$ at $3.42\text{–}3.30\text{ Ga}$) is **looser** than Marty et al. (2013) and Avice et al. (2018), serving only as a noble-gas-independent check against multi-bar $\mathrm{N}_2$. Its genuine new reach is in the **pre-3.5 Ga gap (3.80 Ga)** where fluid inclusions do not exist: conditional on temperate carbon-cycle climates ($31.5\text{–}41^\circ\mathrm{C}$, Charnay et al. 2017; Krissansen-Totton et al. 2018), it restricts $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \le 0.81\text{–}1.09\text{ bar}$ (no-cloud, $\lambda = 0.8$, zero $\mathrm{CH}_4$), and independently of temperature, S-MIF UV transparency ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}} \lesssim 0.8\text{ bar}$) bounds $p_{\mathrm{N}_2}^{\mathrm{Dalton}} \lesssim 1.20\text{ bar}$.
     - At **2.74 Ga**, unextrapolated SMART fluxes at $W_{\mathrm{N}_2} = 0.5\text{ bar}$ (strict upper bound for Som et al. 2016's $P_{\mathrm{tot}} \le 0.46\text{ bar}$) quantify the $288\text{ K}$ shortfall under Driese et al. (2011)'s $15\text{ mbar}$ cap under both the no-cloud baseline ($+17.94\text{ W m}^{-2}$ base; $+12.28\text{ W m}^{-2}$ with land+solar) and conservative Yan22/CAM4 cloud brackets ($+12.16 / +6.51 / +4.14\text{ W m}^{-2}$, unclosed by bounded $\mathrm{H}_2\text{–}\mathrm{N}_2$ CIA $\le 0.20\text{–}2.18\text{ W m}^{-2}$), and map six-epoch minimum $p_{\mathrm{CO}_2}^{\mathrm{Dalton}}$ curves confirming viability under Kanzaki & Murakami (2015) ($\ge 46.6\text{–}131.5\text{ mbar}$ no-cloud; $\ge 27.9\text{–}95.1\text{ mbar}$ with Yan22) and Lehmer et al. (2020) ($322\text{ mbar}$ at $0.46\text{ bar}$).

2. **Relative to Byrne & Goldblatt (2014) and Goldblatt et al. (2024)**:
   - *Published record*: Byrne & Goldblatt (2014) tabulated line-by-line forcings versus molar abundance $a_i$ at $0.8\,S_0$; Goldblatt et al. (2024) noted qualitatively that lower $P_{\mathrm{surf}}$ requires higher $\mathrm{CO}_2$ mixing ratios.
   - *What is new*: We convert the full SMART archive via `GAM.atm` mass mixing ratios into dry mole fractions and Dalton partial pressures for both $\mathrm{CO}_2$ ($p_{\mathrm{CO}_2}^{\mathrm{Dalton}}/W_{\mathrm{CO}_2} = \bar{\mu}/\mu_{\mathrm{CO}_2}$) and $\mathrm{N}_2$ ($p_{\mathrm{N}_2}^{\mathrm{Dalton}}/W_{\mathrm{N}_2} = \bar{\mu}/\mu_{\mathrm{N}_2}$), scale shortwave forcing to Basinger et al. (2024) across $3.8\text{–}2.5\text{ Ga}$, audit Yan et al. (2022) against Charnay et al. (2017) Table 1 (showing why $\Delta F_{\mathrm{cld}} = 0$ is required at $\lambda = 0.8$), and solve the coupled proxy–escape–climate boundaries.

3. **Relative to the three 2026 space-weather $\mathrm{N}_2\mathrm{O}$ studies (Biasiotti et al. 2026; Kobayashi et al. 2026; Panasenco 2026)**:
   - *Published record*: These three 2026 studies directly contradict one another by ten orders of magnitude in $\mathrm{N}_2\mathrm{O}$ abundance and climatic warming.
   - *What is new*: No prior work has quantitatively reconciled them. Relativistic Bethe–Bloch CSDA integration explains Biasiotti et al. (2026)'s null result ($99.74\%$ of proton energy stops above $100\text{ hPa}$ with zero vertical diffusion); four independent audits refute Kobayashi et al. (2026)'s $100\text{–}400\text{ ppmv}$ claim ($43\text{–}344\times$ mass-balance violation to $1.16\text{–}2.32\text{ ppmv}$, $3{,}121\times$ internal $G$-value discrepancy, $154\times$ SEP power excess, $94\text{–}575\times$ omitted spin-down decay, corrected SMART forcing $\le 3.01\text{–}4.41\text{ W m}^{-2}$); and replacing Panasenco (2026)'s unoverlapped $c_N = 0.3\text{ W m}^{-2}\text{ ppb}^{-1/2}$ band scaling with line-by-line SMART plus $-65\%$ $\mathrm{CO}_2 + \mathrm{CH}_4$ spectral overlap closes the fractal-haze $\mathrm{N}_2\mathrm{O}$ warming window across the full $8\text{ ppb}\text{–}9.72\text{ ppm}$ grid at both $1.0\text{ bar}$ ($\min R_{\mathrm{crit}} = 21.5$ [`BG14`], $19.8$ [`ISCCP_raw`] $> 15$) and $0.5\text{ bar }\mathrm{N}_2$ ($\min R_{\mathrm{crit}} = 31.4 > 15$).
