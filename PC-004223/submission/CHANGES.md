# Changes in Revision of PC-004223 (Issue #11923)

This revision directly addresses all three reviewer requests on [issue #11923](https://github.com/OpenRSI-Foundation/physics-commons/issues/11923), corrects open-field control contamination and a literature typo found during our audit, replaces legacy 1998–2000 Wind data with contemporaneous Solar Cycle 25 (2022–2024) Wind/3DP data, and provides a fully reproducible download and reduction pipeline.

---

## Response to Reviewer Request 1 (Zone I Reconnection Claim & Chandran 2021 Eq. 130)

**Reviewer request:** *Withdraw the statement that streamer-cusp reconnection is required below $12\,R_\odot$, or show quantitatively that wave-driven open flux tubes cannot fit the observations: in Chandran (2021) Eq. 130 the effective base amplitude is set by the wave power per unit magnetic flux, so the $1.57\times$ higher invariant only needs a $1.25\times$ larger amplitude, $\sigma$ is a free parameter, and a conduction deficit or a large magnetic enthalpy does not show that reconnection is needed (for $12\,R_\odot$ and beyond, likewise say only that the budget does not demonstrate a need for it, given the $74.9\%$ closure and wide interval).*

**What changed:**
1. **Claim withdrawn & replaced with exact numerical Chandran (2021) parameter-space analysis (`SOLUTION.md` Result §3, Which open part, Derivation §5, Comparison §4; `verify.py` Block 8):**
   - We **withdrew** the claim from `#11923` that streamer-cusp reconnection is *required* below $12\,R_\odot$ and removed the "double quantitative contradiction" argument.
   - We implemented a numerical solver for Chandran (2021)'s exact coupled nonlinear equations (`arXiv:2101.04156` Eqs. 89, 103, 116, 119, 140, 150 / JPP Eqs. 3.67, 3.81, 3.94, 3.97, A.3, A.13), verified against Chandran's Sec. 4.4 fiducial E1 solution ($U_\infty = 343.1\,\mathrm{km\,s^{-1}}$, $r_c = 5.73\,R_\odot$, $r_A = 12.94\,R_\odot$, $T = 0.89\,\mathrm{MK}$, $\chi_H = 0.919$, $E_w(r_A) = 99.1\,\mathrm{eV/p}$).
   - Explicitly applying Chandran (2021) Eq. (130)/(4.3), $\delta v_{\odot\rm eff} = (\mu_0/\rho_\odot)^{1/4}\Pi_E^{1/2}$, our cleaned PSP ANCOVA gives $\Pi_E$ SB/Open $= 1.77\times$ ($p=7.93\times 10^{-6}$), requiring only a $1.33\times$ larger $\delta v_{\odot\rm eff}$ (or $1.25\times$ for $1.57\times$). Solving Chandran's equations at $\delta v_{\odot\rm eff} = 0.260\text{–}0.293\,\mathrm{km\,s^{-1}}$ ($1.18\text{–}1.33\times$ open-like $0.22\,\mathrm{km\,s^{-1}}$) and adjustable free parameter $\sigma = 0.70\text{–}0.80$ ($\eta_b = 100\text{–}120$, measured $|B_r|(r/1\,\mathrm{au})^2 = 2.26\,\mathrm{nT}$) yields self-consistent ($r_c < r_A$) static open-flux-tube solutions with $U_\infty = 287.4\text{–}303.6\,\mathrm{km\,s^{-1}}$, $r_c = 5.84\text{–}5.93 < r_A = 10.22\text{–}11.34\,R_\odot$, $\dot{M} = 3.15\text{–}4.11\times 10^{-14}\,M_\odot\,\mathrm{yr^{-1}}$ ($1.5\text{–}2.1\times$ open-like), $\chi_H = 0.960\text{–}0.969$, and surviving wave energy $E_w(r_A) = 23.3\text{–}35.1\,\mathrm{eV/p}$ ($0.9\%\text{–}1.3\%$, i.e., $7.8\text{–}11.7\times$ lower than open-like $137.2\text{–}272.5\,\mathrm{eV/p}$). This quantitatively shows that static wave-driven open flux tubes **can** fit our streamer-belt profiles, leaving coronal reconnection vs. high-$\sigma$ reflection-driven Alfvén waves open below $12\,R_\odot$.
   - The Spitzer–Härm conduction deficit ($73.1\%\text{–}81.3\%$ at $f_{\rm exp}=10$, $49.9\%\text{–}73.5\%$ at $f_{\rm exp}=1$) is now framed strictly as showing a **non-thermal coronal energization requirement** (not reconnection), and coronal streamer-stalk magnetic enthalpy ($4{,}967\text{–}12{,}417\,\mathrm{eV/p}$) is framed strictly as an **energetic capacity/viability check** (not necessity).
2. **Heliospheric wording ($r \ge 12\,R_\odot$) tightened (`SOLUTION.md` Result §3, Verification Block 7):**
   - For $r \ge 12\,R_\odot$, we now state strictly that the radial budget **does not demonstrate a need** for belt-wide reconnection (given $80.9\%$ [95% CI $57.0\%\text{–}116.9\%$] momentum closure on `ALL-42`, $96.2\%$ [$67.8\%\text{–}133.7\%$] on `Clean-39`, and belt-averaged outward HCS magnetic conversion $+21.7 \to +7.5\,\mathrm{eV/p}$).

---

## Response to Reviewer Request 2 (Input-Dependent Heat-Flux Closure & Data-Derived ODE Knots)

**Reviewer request:** *Present the heat-flux closure and outer-wind speeds as estimates depending on assumed inputs: the $122.4\,\mathrm{eV/e}$ anchor at $13.35\,R_\odot$ matches the single slow stream of Rivera et al. (2025) rather than your sample and is joined by one power law to 1998–2000 Wind data, and the ODE in `verify.py` is not free of parameters because proton temperature, anisotropy, and wave knots are typed in by hand (e.g., $22\,\mathrm{eV}$ at $35\,R_\odot$ vs. fitted $31\,\mathrm{eV}$ or $26\,\mathrm{eV}$ for the clean subset).*

**What changed:**
1. **Electron heat-flux closure explicitly reframed as an input-dependent estimate + contemporaneous 2022–2024 Wind/3DP data (`verify.py` Block 4 & Block 5, `SOLUTION.md` Result §2, Which open part, Derivation §3):**
   - Explicitly stated that direct PSP SPAN-E electron heat-flux moments are not published in public L3 archives and that the $122.4 \pm 40.5\,\mathrm{eV/e}$ anchor at $13.35\,R_\odot$ belongs to the single slow stream of Rivera et al. (2025), not our $N=42$ sample.
   - Replaced the legacy 1998–2000 Wind `WI_H0_SWE` ($N=17$) data with **contemporaneous Solar Cycle 25 (2022–2024) Wind/3DP ground-calibrated `WI_ELM2_3DP`** ($N=60$ 1 au HCS crossings), computing exact plasma-frame heat flux $\mathbf{q}_e = \mathbf{EFLUX} - U_{\rm int}\mathbf{v}_e - \mathbf{P}_e\cdot\mathbf{v}_e$ (verified $99.7\%$ field-aligned: $|\cos(\mathbf{q}_e,\mathbf{B})|=0.997$; $T_{e,\rm tot}=11.34\,\mathrm{eV}$ [IQR $9.40\text{–}13.28$], $E_{q_e,\parallel}=9.58\,\mathrm{eV/e}$ [IQR $6.35\text{–}18.58$], radially projected $E_{q_e,r}=4.52\,\mathrm{eV/e}$, $q_e/Q_0=0.115$, $\beta_e=0.80$).
   - Added a **4-model electron heat-flux sensitivity table** against $\mathcal{Q}_{{\rm req},e} = +58.5\,\mathrm{eV/p}$ (`ALL-42`; $+54.7\,\mathrm{eV/p}$ `Clean-39`):
     - `(M1)` External Rivera+25 anchor $\to$ Wind 2022–2024 $E_{q_e,\parallel}$: $-\Delta E_{q_e} = +87.8\,\mathrm{eV/p}$ ($150\%$; anchor $\pm 1\sigma$ & Wind IQR range $+39.3\text{ to }+137.0\,\mathrm{eV/p} = 67\%\text{–}234\%$).
     - `(M2)` External Rivera+25 anchor $\to$ Wind 2022–2024 radial $E_{q_e,r}$: $+104.0\,\mathrm{eV/p}$ ($178\%$; range $92\%\text{–}274\%$).
     - `(M3)` Sample-intrinsic constant saturation fraction $q_e/Q_0 \in \{0.030, 0.050, 0.081, 0.115\}$ evaluated directly on our $N=42$ PSP sample's $(T_e, v_r, \cos\theta_{Br})$: $+54.8\,\mathrm{eV/p}$ ($94\%$) to $+210.3\,\mathrm{eV/p}$ ($359\%$), including Halekas et al. (2021)'s direct `E4_d31` value $q_e/Q_0 = 0.081$ ($+148.1\,\mathrm{eV/p}$, $253\%$).
     - `(M4)` Sample-intrinsic smooth whistler-fan regulation $q_e/Q_0 = q_{\max}/(1+\beta_e)$ on our sample's measured $\beta_e(r)=0.20 \to 1.14$: $+101.6\text{ to }+270.9\,\mathrm{eV/p}$ ($174\%\text{–}463\%$) for $q_{\max}=0.06\text{–}0.16$.
2. **All hand-typed ODE knots eliminated; replaced by 100% data-derived knots & 14-case sensitivity matrix (`verify.py` Block 6, `SOLUTION.md` Result §2, Derivation §4):**
   - Removed the "zero free parameters" claim and deleted every hand-typed knot in `verify.py` (including the previous hand-typed `Tp = 22.0 eV` at $35\,R_\odot$, `Ta = 3.5 * Tp`, `ani_kn`, `Pw_kn`, `Ew_kn`).
   - All inner knots ($12, 18, 25, 35\,R_\odot$) are now computed directly from the reduced PSP OLS fits (`ALL-42`: $T_p(35\,R_\odot) = 30.6\,\mathrm{eV}$; `Clean-39`: $25.6\,\mathrm{eV}$), and all outer knots ($74.1, 126.2, 191.2, 215.0\,R_\odot$) are computed programmatically from strictly isolated SolO ($v_{\rm tr,48} \le 380\,\mathrm{km\,s^{-1}}$, $N=69$) radial bin medians ($T_p = 7.05, 5.17, 4.55\,\mathrm{eV}$; $3600\,\mathrm{s}$ $P_{w\perp}/n_p = 0.824, 0.582, 0.623\,\mathrm{eV/p}$) and Wind 2022–2024 medians ($T_p = 3.99\,\mathrm{eV}$, $T_e = 11.34\,\mathrm{eV}$), with outer $T_\alpha$ using the PSP measured median $T_\alpha/T_p = 5.23$ (plus sensitivity check at $2.5$).
   - Outer-wind speeds are presented explicitly as **input-dependent estimates** across 14 combinations of inner sample (`ALL-42`/`Clean-39`), Wind $T_e$ IQR ($9.40\text{–}13.28\,\mathrm{eV}$), outer proton anisotropy assumption (`relax->1`, `const@35`, `iso=1`), outer $T_\alpha/T_p$, and wave forcing (`zero`, `1800s`, `3600s`, `tau_inj`, `upper 100% dEw`), spanning $298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$ at $215\,R_\odot$ (baseline `ALL-42`: $314.0\,\mathrm{km\,s^{-1}}$; `Clean-39`: $308.9\,\mathrm{km\,s^{-1}}$).

---

## Response to Reviewer Request 3 (Reproducible Download/Reduction Scripts, UTC Windows & Selection Rules)

**Reviewer request:** *Add the scripts that download and reduce the CDAWeb data, together with the UTC windows and selection rules for every streamer-belt and open-field interval, because the reduced file gives no time windows and the new comparisons between the two samples cannot currently be checked.*

**What changed:**
1. **Added complete standalone download & reduction script [`download_and_reduce_data.py`](download_and_reduce_data.py):**
   - Pure Python 3 stdlib + NumPy + SciPy only (including a built-in pure-Python NASA CDF v3/v2 reader and automatic ESA SOAR `.tar` unwrapping).
   - Maps all 10 datasets 1-to-1 between canonical CDAWeb dataset IDs and official NASA/ESA/CDPP PI archives (`sweap.cfa.harvard.edu`, `research.ssl.berkeley.edu`, `sprg.ssl.berkeley.edu`, `soar.esac.esa.int`, `amda.irap.omp.eu`), supporting `--source archives` (default, verified live while `cdaweb.gsfc.nasa.gov` experienced connection timeouts during our build), `--source cdaweb` (CDAWeb/SPDF HTTPS CDF mirror), and `--offline-cache` (deterministic bit-for-bit replay in ~35 s with zero warnings under `python3 -W error`).
2. **Full ISO-8601 UTC windows, selection rules, rejection log, and manifest added to [`pc4223_reduced_dataset.json`](pc4223_reduced_dataset.json) and [`interval_manifest.csv`](interval_manifest.csv):**
   - Every record in `psp_streamer_belt_tau_inj` ($N=42$), `psp_streamer_belt_3600s` ($N=42$), `psp_open_field_tau_inj` ($N=24$), `psp_open_field_3600s` ($N=24$), `psp_hcs_cores` ($N=34$), `solo_outer_hcs` ($N=152$), `solo_hires_hcs` ($N=108$), `solo_e11_rivera25_benchmark`, `wind_1au_elm2_2022_2024` ($N=60$), and `rejected_intervals` ($N=6$) now carries exact ISO-8601 UTC window(s), programmatic selection rule tags, quality metrics, and exact source CDF filenames (1,058 unique CDFs referenced).
   - `interval_manifest.csv` provides a flat 319-row human-readable manifest of every included, benchmark, and rejected interval.
3. **Open-field control sample audited and cleaned (bugs in `#11923` fixed):**
   - Auditing `#11923`'s encoded `year` timestamps revealed three data-hygiene errors in its previous open-field control: `psp_open_11` and `E4_in_d28` duplicated the exact same window (`2020-01-28T12:00Z`), `psp_open_22` (`2020-02-02T01:00Z`) lay inside the E4 outbound streamer belt (`E4_d32`–`E4_d33`), and `psp_open_04` (`2023-06-21T21:00Z`) lay only $3.5\,\mathrm{h}$ from HCS crossing `F18_E16`.
   - Our replacement $N=24$ open-field sample enforces programmatically verified zero Open–Open overlap (`0`), zero Open–SB overlap (`0`), minimum separation $\ge 12\,\mathrm{h}$ (actual minimum $12.9\,\mathrm{h}$) from every Fargette et al. (2025) full/partial and E22/E23 HCS crossing, and $100\%$ constant 2-hour-median $B_r$ polarity across the full $\pm 12\,\mathrm{h}$ guard band (`verify.py` Block 1 asserts all conditions).
4. **Additional fixes:**
   - Corrected high-density RFS LFR dropout bias (e.g., `F27_E18` at $11.5\,R_\odot$) using time-matched ($|\Delta t|<15\,\mathrm{s}$) SPAN-I/SQTN FOV ratios (`fov=0.999` vs. biased unmatched `1.914`).
   - Replaced `#11923`'s one-way $z^+$-only `Ew_els` with the exact two-way Jacques/Chandran Elsässer flux matching `Ew_dak` (fixing discrepancies on intervals with negative $\sigma_c$), and expanded `Ew_comp` to include both magnetic and parallel acoustic velocity fluctuations.
   - Corrected the citation typo for Dakeyo et al. (2022) Table 1 Population A ($u_{1\,\mathrm{au}} = 292\,\mathrm{km\,s^{-1}}$, previously written as $297\,\mathrm{km\,s^{-1}}$), and restricted `## Sources` strictly to directly opened papers and mission archives.

---

## Summary Comparison of Key Quantitative Results (Old `#11923` vs. Revised `v2`)

| Quantity / Test | Previous (`#11923`) | Revised (`v2`) | Cause of Change |
|---|---:|---:|---|
| PSP Open-Field Control ($N$, overlaps) | $N=22$ (duplicate + SB/HCS overlaps) | $N=24$ (0 overlaps, $\ge 12.9\,\mathrm{h}$ from HCS, $\pm 12\,\mathrm{h}$ unipolar) | Cleaned strictly unipolar control with UTC audit |
| ANCOVA `Ew_els` SB/Open (all / $<20\,R_\odot$ / solar-max) | $0.25\times$ / $0.20\times$ / $0.19\times$ | $0.14\times$ / $0.11\times$ / $0.22\times$ ($p=2.34\times 10^{-10}$) | Cleaned open control + exact two-way Elsässer flux |
| ANCOVA `CB` & `Tperp/Tpar` SB/Open | $2.77\times$, $0.58\times$ | $3.09\times$ ($p=6.90\times 10^{-11}$), $0.55\times$ ($p=3.27\times 10^{-8}$) | Cleaned open control |
| ANCOVA $\Pi_E$ & $\delta v_{\odot\rm eff}$ SB/Open | $1.57\times$ ($1.25\times$) | $1.77\times$ ($1.33\times$, $p=7.93\times 10^{-6}$) | Cleaned open control |
| Zone II ($12\to 35\,R_\odot$) `ALL-42` gyro closure | $74.9\%$ ($[51.3\%, 110.3\%]$) | $80.9\%$ ($[57.0\%, 116.9\%]$); `We` $=+154.7$ (`We_obs_n` $=+139.6$) | Consistent mass-continuity $d\ln n/d\ln r = -(2+b_v)$ + time-matched density |
| Zone II `Clean-39` gyro closure | $89.4\%$ ($[62.5\%, 122.1\%]$) | $96.2\%$ ($[67.8\%, 133.7\%]$) | Same as above |
| Zone II `Ew_els` ($12\to 35\,R_\odot$, `ALL-42` $\tau_{\rm inj}$) | $44.3 \to 2.5\,\mathrm{eV/p}$ | $53.5 \to 3.8\,\mathrm{eV/p}$ (`Pw_perp` $11.2\to 1.3\,\mathrm{eV/p}$) | Exact two-way Elsässer flux (including $z^-$) |
| Wind 1 au electron heat-flux anchor | 1998–2000 `WI_H0_SWE` ($N=17$, $E_q=13.41\,\mathrm{eV/e}$) | Contemporaneous 2022–2024 `WI_ELM2_3DP` ($N=60$, $E_{q,\parallel}=9.58$, $E_{q,r}=4.52\,\mathrm{eV/e}$, $|\cos(\mathbf{q},\mathbf{B})|=0.997$) | Eliminated 25-yr epoch gap |
| Zone II $-\Delta E_{q_e}/\mathcal{Q}_{{\rm req},e}$ | Single value $174\%$ | Input-dependent table: $67\%\text{–}234\%$ (`M1`), $92\%\text{–}274\%$ (`M2`), $94\%\text{–}359\%$ (`M3`), $174\%\text{–}463\%$ (`M4`) | Explicit input-dependent sensitivity |
| Zone III SolO outer HCS ($N$, SIR slope) | $N=110$ ($+17.64\pm 4.11\,\mathrm{km\,s^{-1}}$, $p=3.90\times 10^{-5}$) | $N=152$ L2 `SWA-PAS`+`MAG` ($+46.04\pm 5.02\,\mathrm{km\,s^{-1}}$, $p=3.55\times 10^{-16}$) | Direct ESA SOAR L2 reduction across 2021–2025 |
| Zone III ODE $u(215\,R_\odot)$ | $306.4\text{–}308.1\,\mathrm{km\,s^{-1}}$ ("zero free parameters", hand-typed knots) | $298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$ (baseline `ALL-42`: $314.0$; `Clean-39`: $308.9$; 14-case sensitivity, zero hand-typed knots) | Programmatic data-derived knots + explicit sensitivity |
| Zone I ($<12\,R_\odot$) reconnection verdict | Claimed reconnection *required* | **Withdrawn**: Chandran (2021) exact nonlinear open-flux-tube solutions fit SB ($U_\infty=287\text{–}304\,\mathrm{km\,s^{-1}}$, $E_w(r_A)=23\text{–}35\,\mathrm{eV/p}$) at $1.18\text{–}1.33\times\,\delta v_{\odot\rm eff}$ & $\sigma=0.70\text{–}0.80$ | Exact Chandran (2021) solver |
| Dakeyo et al. (2022) Table 1 Family A | $297\,\mathrm{km\,s^{-1}}$ (typo) | $292\,\mathrm{km\,s^{-1}}$ | Checked against arXiv `2207.03898` Table 1 |
