## Result

We present a reproducible, multi-mission quantitative energy, momentum, and heating budget of the low-turbulence near-Sun streamer-belt slow solar wind near the heliospheric current sheet (HCS) from the corona ($1.05\,R_\odot$) through the inner heliosphere ($12\text{–}35\,R_\odot$) to $1\,\mathrm{au}$ ($215\,R_\odot$), built from 1,058 raw mission CDF files across Parker Solar Probe (PSP E4–E24, 2020–2025: $N=42$ FOV-clean streamer-belt intervals, $N=24$ cleaned strictly unipolar open-field control intervals, and $N=34$ non-CME HCS cores), Solar Orbiter (2021–2025: $N=152$ outer HCS crossings across $64\text{–}218\,R_\odot$, including $N=108$ isolated high-resolution wave intervals and the Rivera et al. 2025 E11 conjunction benchmark), and contemporaneous Solar Cycle 25 Wind/3DP ground-calibrated `WI_ELM2_3DP` electron heat-flux measurements ($N=60$ 1 au HCS crossings, 2022–2024).

Our primary quantitative findings are:

1. **Persistence and Magnitude of the Streamer-Belt Turbulence Deficit Down to $11.5\,R_\odot$:**
   - In radius-controlled log-linear ANCOVA comparing the $N=42$ FOV-clean streamer-belt (SB) intervals against the cleaned, non-overlapping, strictly unipolar ($\pm 12\,\mathrm{h}$ guard band, $\ge 12\,\mathrm{h}$ from all cataloged full/partial HCS crossings) $N=24$ open-field control across $10.9\text{–}49.6\,R_\odot$, the near-HCS streamer belt exhibits **$7.1\times$ weaker** Alfvénic wave energy flux ($E_{w,{\rm Els}}$ SB/Open $= 0.14\times$, $t=-7.53$, $p=2.34\times 10^{-10}$; identical $0.14\times$ for exact MHD $E_{w,{\rm Dak}}$ and perpendicular wave pressure $P_{w\perp}$), **$3.09\times$ higher** magnetic compressibility $C_B$ ($p=6.90\times 10^{-11}$), **$0.55\times$ lower** proton temperature anisotropy $T_{p\perp}/T_{p\parallel}$ ($p=3.27\times 10^{-8}$; at $r<20\,R_\odot$, SB median $=0.769$ with $70.4\%$ having $T_{p\perp}<T_{p\parallel}$, vs. Open median $=1.628$, Mann–Whitney $p=3.83\times 10^{-4}$), **$2.01\times$ higher** distance-normalized electron density $n_e r^2$ ($p=2.40\times 10^{-7}$), **$1.66\times$ higher** normalized mass flux $\dot{M}/(4\pi)$ ($p=3.57\times 10^{-6}$), and **$1.77\times$ higher** energy-flux-to-magnetic-flux invariant $\Pi_E = (n_p v_r E_{\rm tot})/|B_r|$ ($p=7.93\times 10^{-6}$), corresponding via Chandran (2021) Eq. (130) to a **$1.33\times$ larger** effective photospheric driving amplitude $\delta v_{\odot\rm eff}$ (median $0.251$ vs. $0.212\,\mathrm{km\,s^{-1}}$).
   - Every contrast persists inside $r < 20\,R_\odot$ ($E_{w,{\rm Els}} = 0.11\times$, $p=8.35\times 10^{-10}$; $T_{p\perp}/T_{p\parallel} = 0.43\times$, $p=5.52\times 10^{-8}$), within Solar Cycle 25 maximum (2023–2025 only: $N_{\rm SB}=24, N_{\rm Open}=11$; $E_{w,{\rm Els}} = 0.22\times$, $p=2.11\times 10^{-4}$), and under a fixed $3600\,\mathrm{s}$ fluctuation scale ($E_{w,{\rm Els}} = 0.21\times$, $p=1.78\times 10^{-8}$). Streamer-belt core electrons cool faster with radius than open-field electrons ($T_e \propto r^{-0.761\pm 0.020}$ vs. $r^{-0.639\pm 0.037}$, $z=-2.91$).

2. **Radial Force and Heating Decomposition in the Inner and Outer Heliosphere ($12 \to 215\,R_\odot$):**
   - **Zone II ($12 \to 35\,R_\odot$, Non-Double-Counted Momentum & Heating Budget):** Across $N=42$ streamer-belt intervals under adaptive injection-scale averaging $\tau_{\rm inj}(r) = \max(360\,\mathrm{s}, 10^4\,\mathrm{s}\cdot r/215.032\,R_\odot)$, the fitted mechanical energy gain is $\Delta(E_k + E_g) = +352.7\,\mathrm{eV/p}$ ($\Delta E_k = +234.8$, $\Delta E_g = +117.9$; 5,000-draw bootstrap 95% CI $[+241.1, +518.5]\,\mathrm{eV/p}$). Thermal pressure forces dominate the outward work: electron ambipolar pressure provides $\mathcal{W}_e = +154.7\,\mathrm{eV/p}$ ($43.9\%$ of $\Delta(E_k+E_g)$; CI $[+147.1, +163.2]$; $+139.6\,\mathrm{eV/p}$ using observed $d\ln n_e/d\ln r$), gyrotropic proton pressure provides $\mathcal{W}_{p,{\rm gyro}} = +96.9\,\mathrm{eV/p}$ ($27.5\%$; parallel gradient $+131.0$ minus magnetic mirror drag $-34.1$ from $T_{p\parallel}>T_{p\perp}$), alpha thermal pressure provides $\mathcal{W}_\alpha = +12.9\,\mathrm{eV/p}$ ($3.7\%$), and direct perpendicular wave pressure $P_{w\perp} = \langle\delta B_\perp^2\rangle/(2\mu_0)$ provides only $\mathcal{W}_w^{\rm mech} = +21.1\,\mathrm{eV/p}$ ($6.0\%$; CI $[+14.7, +29.0]$; $+38.8\,\mathrm{eV/p} = 11.0\%$ under a fixed $3600\,\mathrm{s}$ window). Total non-double-counted gyrotropic thermal + direct wave momentum closure is **$80.9\%$** (95% CI $[57.0\%, 116.9\%]$; isotropic $86.6\%$) for `ALL-42`, and **$96.2\%$** (95% CI $[67.8\%, 133.7\%]$; isotropic $104.0\%$) for the `Clean-39` slow-wind subset ($v_r < 350\,\mathrm{km\,s^{-1}}$, $\Delta(E_k+E_g) = +286.4\,\mathrm{eV/p}$, $\mathcal{W}_e = +151.6\,\mathrm{eV/p} = 52.9\%$). Compressible fluctuation energy flux (magnetic plus parallel acoustic velocity) is negligible everywhere ($E_w^{\rm (comp)} = 1.0 \to 0.6\,\mathrm{eV/p}$ at $\tau_{\rm inj}$; $4.2 \to 1.5\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$; $0.20\,\mathrm{eV/p}$ at Solar Orbiter).
   - **Ion and Electron Heating Budgets (Input-Dependent Heat-Flux Estimates):** Spitzer–Härm Coulomb electron-to-proton transfer is negligible ($\mathcal{Q}_{ep} = +0.26\,\mathrm{eV/p}$, $\Delta A_c = 0.0281$). Turbulent wave dissipation $\mathcal{Q}_w = -\Delta E_{w,{\rm Els}} - \mathcal{W}_w^{\rm mech} = +28.6\,\mathrm{eV/p}$ ($+35.1\,\mathrm{eV/p}$ in `Clean-39`; $+57.2\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$) supplies a major share of the required ion heating $\mathcal{Q}_p + \mathcal{Q}_\alpha = +63.4\,\mathrm{eV/p}$ (`Clean-39`: $+40.2\,\mathrm{eV/p}$), with 95% bootstrap CIs on the ion heating residual spanning zero (`ALL-42`: $[-15.4, +99.7]\,\mathrm{eV/p}$; `Clean-39`: $[-29.5, +50.4]\,\mathrm{eV/p}$). Because direct PSP SPAN-E electron heat-flux moments are not published in public L3 archives, electron heating closure against $\mathcal{Q}_{{\rm req},e} = +58.5\,\mathrm{eV/p}$ (`Clean-39`: $+54.7\,\mathrm{eV/p}$) is strictly an **input-dependent estimate**: joining the external Rivera et al. (2025) single slow-stream anchor ($122.4 \pm 40.5\,\mathrm{eV/e}$ at $13.35\,R_\odot$) to contemporaneous 2022–2024 Wind/3DP 1 au HCS medians yields $-\Delta E_{q_e} = +87.8\,\mathrm{eV/p}$ ($150\%$, propagated range $+39.3\text{ to }+137.0\,\mathrm{eV/p} = 67\%\text{–}234\%$) using parallel $E_{q_e,\parallel} = 9.58\,\mathrm{eV/e}$ and $+104.0\,\mathrm{eV/p}$ ($178\%$, range $92\%\text{–}274\%$) using radially projected $E_{q_e,r} = 4.52\,\mathrm{eV/e}$; sample-intrinsic models evaluated directly on our PSP sample's $(n_e, T_e, v_r, \beta_e, \cos\theta_{Br})$ span $+54.8\,\mathrm{eV/p}$ ($94\%$ at strongly suppressed $q_e/Q_0 = 0.03$) to $+148.1\,\mathrm{eV/p}$ ($253\%$ at Halekas et al. 2021's PSP E4 DOY 31 value $q_e/Q_0 = 0.081$) and $+101.6\text{ to }+270.9\,\mathrm{eV/p}$ ($174\%\text{–}463\%$) under smooth whistler-fan regulation $q_e/Q_0 = q_{\max}/(1+\beta_e)$.
   - **Zone III ($35 \to 215\,R_\odot$, Data-Derived ODE Sensitivity & SIR Separation):** Integrating the mass-conserving ($n u r^2 = \mathrm{const}$) multi-fluid gyrotropic + wave-pressure ODE with **all radial knots derived programmatically from the reduced PSP, strictly isolated SolO ($v_{\rm tr,48}\le 380\,\mathrm{km\,s^{-1}}$), and contemporaneous 2022–2024 Wind datasets** (zero hand-typed knots) yields input-dependent outer-wind speed estimates of $u(35\,R_\odot) = 276.3\,\mathrm{km\,s^{-1}}$ (`Clean-39`: $274.5$), $u(75\,R_\odot) = 301.7$ ($296.4$), $u(130\,R_\odot) = 308.7$ ($303.5$), and $u(215\,R_\odot) = 314.0\,\mathrm{km\,s^{-1}}$ ($308.9$), spanning **$298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$ at $1\,\mathrm{au}$** across our 14-case sensitivity matrix (varying `ALL-42`/`Clean-39`, Wind $T_e$ IQR $9.40\text{–}13.28\,\mathrm{eV}$, outer proton anisotropy relaxation/constancy/isotropy, outer $T_\alpha/T_p$, and zero-wave to $100\%\,dE_w$ forcing). Local outward radial force shares remain thermal-pressure-dominated throughout ($F_e = 48.9\%\text{–}71.4\%$, $F_{p,{\rm gyro}} = 24.1\%\text{–}43.2\%$, $F_\alpha = 2.4\%\text{–}5.7\%$, direct $F_{w\perp} = 11.9\%$ at $12\,R_\odot$ falling to $2.1\%\text{–}2.8\%$ beyond $35\,R_\odot$). Across $N=152$ Solar Orbiter outer HCS crossings ($64\text{–}218\,R_\odot$), multiple regression shows strong stream-interaction-region (SIR) acceleration from trailing faster streams ($\partial v_{\rm HCS}/\partial(v_{\rm tr,90}/100) = +46.04 \pm 5.02\,\mathrm{km\,s^{-1}}$, $t=+9.17$, $p=3.55\times 10^{-16}$), elevating SIR-associated HCS crossings ($v_{\rm tr,48}>450\,\mathrm{km\,s^{-1}}$, $N=44$) to $473.3\,\mathrm{km\,s^{-1}}$ ($T_p=11.5\,\mathrm{eV}$) at $\sim 189\,R_\odot$ versus $347.7\,\mathrm{km\,s^{-1}}$ ($T_p=4.6\,\mathrm{eV}$) for strictly isolated crossings ($N=69$). Direct `SWA-PAS` + `MAG` reduction confirms Rivera et al. (2025)'s E11 SolO slow stream ($381.2 \pm 7.8\,\mathrm{km\,s^{-1}}$ at $125\,R_\odot$) precedes a $526.2\,\mathrm{km\,s^{-1}}$ (90th-pct; max $604.0\,\mathrm{km\,s^{-1}}$) trailing fast stream, while radial heat-flux decay anchored to Wind 2022–2024 supplies $78\%\text{–}84\%$ ($+110.9\text{ to }+118.3\,\mathrm{eV/p}$) of its required electron heating ($+141.4\,\mathrm{eV/p}$) relative to Rivera et al. (2025)'s constant-fraction ($\Delta E_{q_e} = 0$) assumption.

3. **Test of Whether Intermittent Streamer Reconnection Is Required (Two-Zone Assessment):**
   - **Heliosphere ($r \ge 12\,R_\odot$) — Budget does not demonstrate a need for belt-wide reconnection:** Direct reduction of $N=34$ FOV-clean non-CME Fargette et al. (2025) HCS cores confirms intense local reconnection exhausts in outward jets ($N=20$: median $\Delta v = +94.2\,\mathrm{km\,s^{-1}}$, $|\Delta v_{\rm pk}|/V_A = 0.91$, lab-frame $\Delta E_k = +317.0\,\mathrm{eV/p}$, wind-frame $\frac{1}{2}m_{\rm eff}(\Delta v)^2 = +50.7\,\mathrm{eV/p}$, proton heating $\Delta H_p = +67.4\,\mathrm{eV/p}$ with isotropization $T_{p\perp}/T_{p\parallel}: 0.63 \to 0.87$, weak electron heating $\Delta H_e = +3.8\,\mathrm{eV/p}$, annihilated magnetic enthalpy $\Delta H_{\rm mag} = +169.5\,\mathrm{eV/p}$, pressure balance $P_{\rm tot,c}/P_{\rm tot,f} = 1.064$). However, a median HCS thickness of $1.6\times 10^5\,\mathrm{km}$ (Fargette et al. 2025) fills only $13.7\%$ of the $\pm 4^\circ$ streamer belt at $12\,R_\odot$ and $4.7\%$ at $35\,R_\odot$, limiting the mass-weighted outward belt-averaged magnetic conversion to $+21.7 \to +7.5\,\mathrm{eV/p}$. Combined with $80.9\%$ (95% CI $[57.0\%, 116.9\%]$; `Clean-39` $96.2\%$, $[67.8\%, 133.7\%]$) thermal + direct wave momentum closure, the $r \ge 12\,R_\odot$ radial budget **does not demonstrate a need** for belt-wide reconnection.
   - **Corona ($1.05 \to 12\,R_\odot$) — Non-thermal energization is required, but static wave-driven open flux tubes are NOT ruled out (reconnection necessity claim withdrawn):** Lifting the measured $12\,R_\odot$ streamer-belt flux requires $E_{\rm out}(12\,R_\odot) = 2599.9\,\mathrm{eV/p}$ excluding $E_{q_e}$ ($2651.9\text{–}2756.0\,\mathrm{eV/p}$ and $F_\odot = 63.7\text{–}66.2\,\mathrm{W\,m^{-2}}$ for $E_{q_e}(12\,R_\odot) = 50\text{–}150\,\mathrm{eV/e}$). Pure coronal enthalpy plus Spitzer–Härm conduction leaves a $73.1\%\text{–}81.3\%$ ($2003.7\text{–}2228.1\,\mathrm{eV/p}$) non-thermal energization deficit for $T_0 = 1.1\text{–}1.5\,\mathrm{MK}$ and $f_{\rm exp}=10$ ($49.9\%\text{–}73.5\%$ at $f_{\rm exp}=1$), showing that non-thermal coronal heating/acceleration is required — **not** that reconnection specifically is required. Crucially, solving Chandran (2021)'s coupled nonlinear reflection-driven Alfvén-wave open-flux-tube equations numerically shows that **static wave-driven open flux tubes can simultaneously reproduce the streamer-belt observations**: per Chandran (2021) Eq. (130), the $1.77\times$ higher measured $\Pi_E$ requires only a $1.33\times$ larger $\delta v_{\odot\rm eff}$ ($0.260\text{–}0.293$ vs. $0.22\,\mathrm{km\,s^{-1}}$), and increasing the model's adjustable free dissipation parameter $\sigma$ from $0.35\text{–}0.45$ (open-like: $U_\infty = 364\text{–}414\,\mathrm{km\,s^{-1}}$, $E_w(r_A) = 137\text{–}273\,\mathrm{eV/p}$) to $\sigma = 0.70\text{–}0.80$ ($\eta_b = 100\text{–}120$, $\chi_H = 0.960\text{–}0.969$) yields $U_\infty = 287\text{–}304\,\mathrm{km\,s^{-1}}$, $r_c = 5.84\text{–}5.93\,R_\odot < r_A = 10.22\text{–}11.34\,R_\odot$, elevated mass flux $\dot{M} = 3.15\text{–}4.11\times 10^{-14}\,M_\odot\,\mathrm{yr^{-1}}$, and low surviving wave energy $E_w(r_A) = 23.3\text{–}35.1\,\mathrm{eV/p}$ ($0.9\%\text{–}1.3\%$), matching the observed $7\text{–}9\times$ turbulence deficit. Coronal streamer-stalk magnetic enthalpy ($4{,}967\text{–}12{,}417\,\mathrm{eV/p}$ for $B_c=1\text{–}5\,\mathrm{G}$, $n_c=10^7\text{–}10^8\,\mathrm{cm^{-3}}$) confirms reconnection is energetically viable, but the speed, density, temperature, and wave profiles down to $11.5\,R_\odot$ do **not** prove that streamer-cusp reconnection is required below $12\,R_\odot$.

## Claim

partial result

## Which open part

This result addresses the open problem posed by Chen et al. (2021, Sec. 4), surveyed in Raouafi et al. (2023, Sec. 7.6), and restated as open in Rivera et al. (2025, Sec. 7): identifying what supplies the heating and acceleration of low-turbulence streamer-belt slow solar wind near the HCS from the corona through the inner heliosphere, quantifying the radial contributions of thermal pressure forces versus wave/turbulent energy deposition, and testing whether intermittent streamer reconnection is required by the observed speed, density, and temperature profiles.

It is classified as a **partial result** because two specific physical pieces remain open to direct future measurement:
1. **Direct sample-level near-Sun electron heat-flux moments:** Public PSP SWEAP SPAN-E L3 archives (`PSP_SWP_SPE_SF0_L3_PAD`) publish pitch-angle spectrograms rather than calibrated electron heat-flux vector moments; thus Zone II electron heating closure by heat-flux convergence is bounded here via input-dependent sensitivity models (anchored to external PSP measurements and contemporaneous 2022–2024 Wind/3DP `WI_ELM2_3DP` 1 au HCS moments) rather than measured directly on every interval of our $N=42$ sample.
2. **Sub-Alfvénic coronal discrimination below $12\,R_\odot$:** Our numerical solutions of Chandran (2021)'s model show that high-$\sigma$ reflection-driven Alfvén-wave heating on static open flux tubes and intermittent streamer-cusp interchange/pinch-off reconnection are **degenerate** with respect to the bulk speed, density, temperature, and surviving wave-energy profiles measured at $r \ge 11.5\,R_\odot$. Breaking that degeneracy requires direct sub-Alfvénic ($r \lesssim 10\,R_\odot$) coronal wave-dissipation, composition/charge-state, and intermittent-outflow diagnostics.

## Derivation

### 1. Reproducible Multi-Mission Data Reduction & Selection Rules

All raw L2/L3 mission CDFs and HAPI tables are fetched and reduced deterministically by the accompanying pure-Python script [`download_and_reduce_data.py`](download_and_reduce_data.py) (Python 3 stdlib + NumPy + SciPy only, including a built-in NASA CDF v3/v2 reader and automatic ESA SOAR tar unwrapping), producing [`pc4223_reduced_dataset.json`](pc4223_reduced_dataset.json) (SHA-256 `0f1baf82164da91ce87f2c5a2704d18636b46127ba05246be9b580cdd1ce4b64`) and [`interval_manifest.csv`](interval_manifest.csv) (319 intervals with full ISO-8601 UTC windows and status). Every PI-archive product maps 1-to-1 to its canonical CDAWeb dataset ID (`PSP_SWP_SPI_SF00_L3_MOM`, `PSP_SWP_SPI_SF0A_L3_MOM`, `PSP_FLD_L3_SQTN_RFS_V1V2/V3V4`, `PSP_FLD_L2_MAG_RTN_1MIN`, `SOLO_L2_SWA-PAS-GRND-MOM`, `SOLO_L2_MAG-RTN-NORMAL-1-MINUTE`, `SOLO_HELIO1HR_POSITION`, `WI_ELM2_3DP`, `OMNI2_H0_MRG1HR`), and `--source cdaweb` supports downloading the same CDFs from CDAWeb/SPDF HTTPS mirrors when reachable.

- **PSP Streamer-Belt Sample ($N=42$, $11.49\text{–}49.64\,R_\odot$, E4–E23):** Combines (i) flanks $\pm[10, 120]\,\mathrm{min}$ around the 38 non-CME Fargette et al. (2025) Table A1 HCS crossings below $50\,R_\odot$ (event #14 `F14_E13` excluded as CME-disturbed per Fargette et al. 2025 Sec. 4; flanks trimmed by $\pm 10\,\mathrm{min}$ around any adjacent cataloged core), (ii) flanks $\pm[10, 120]\,\mathrm{min}$ around 3 deep-perihelion E22–E23 HCS crossings identified from `MAG_RTN_1MIN`, and (iii) the 5 Chen et al. (2021) PSP E4 outbound streamer-belt days (DOY 30–34, $|\phi_{\rm HCS}| < 4^\circ$). Instrument self-consistency on `F01_E6` (`2020-09-25`) confirms $\max|\tfrac{1}{3}\mathrm{Tr}(\mathbf{T}_{\rm inst}) - T_p| = 0.0\,\mathrm{eV}$ ($N=24{,}719$) and median 1-min quaternion-rotated `MAGF_SC` vs. FIELDS `MAG_RTN_1MIN` relative error $0.39\%$ ($N=1{,}431$). To prevent high-density RFS LFR cutoff survival bias at deep perihelia (e.g., `F27_E18` at $11.5\,R_\odot$), SPAN-I FOV calibration uses time-matched pairs ($|\Delta t| < 15\,\mathrm{s}$), $\mathrm{fov} = \mathrm{median}(n_{\rm SPI}(t)/n_{\rm SQTN}(t))$, requiring $0.55 \le \mathrm{fov} \le 1.45$, and adopts $n_e = n_{\rm SPI}/\mathrm{fov}$ whenever SQTN covers $<50\%$ of SPI samples (or $1.04\,n_{\rm SPI}$ during E11 when RFS SQTN was offline). Four low-FOV Fargette crossings (`F04_E8`, `F33_E20`, `F34_E21`, `F39_E21`) and `F14_E13` are logged in `rejected_intervals`.
- **PSP Cleaned Open-Field Control ($N=24$, $10.89\text{–}42.73\,R_\odot$, E4–E24):** Twenty-five candidate unipolar intervals across E4–E24 are programmatically audited against ALL of: (1) $\ge 12\,\mathrm{h}$ separation from every Fargette et al. (2025) full (Table A1) and partial (Table A2) HCS crossing plus E22–E23 HCS crossings (actual minimum separation $12.9\,\mathrm{h}$); (2) $100\%$ constant polarity of rolling 2-hour median $B_r$ across the entire $\pm 12\,\mathrm{h}$ guard band in `PSP_FLD_L2_MAG_RTN_1MIN`; (3) zero overlap among open-field windows and zero overlap with any streamer-belt window; and (4) $0.55 \le \mathrm{fov} \le 1.45$ (`OP_E23_in`, $\mathrm{fov}=0.425$, is logged as rejected).
- **Fluctuation Energetics:** On each contiguous sub-interval we compute block-wise Elsässer variables $\mathbf{z}^\pm = \delta\mathbf{v} \pm s\,\delta\mathbf{b}$ ($s = -\mathrm{sgn}(B_{0r})$, $\delta\mathbf{b} = \delta\mathbf{B}/\sqrt{\mu_0\rho}$, $m_{\rm eff} = 1.08\,m_p$, $n_e/n_p = 1.04$) over adaptive injection-scale windows $\tau_{\rm inj}(r) = \max(360\,\mathrm{s}, 10^4\,\mathrm{s}\cdot r/215.032\,R_\odot)$ (Dakeyo et al. 2026) and fixed $3600\,\mathrm{s}$ windows:
  $$E_{w,{\rm Els}} = \frac{m_{\rm eff}}{4}\left[\langle|\mathbf{z}^+|^2\rangle\!\left(\frac{3}{2}+\frac{V_A\cos\theta}{v_r}\right) + \langle|\mathbf{z}^-|^2\rangle\!\left(\frac{3}{2}-\frac{V_A\cos\theta}{v_r}\right)\right], \qquad P_{w\perp} = \frac{\langle|\delta\mathbf{B}_\perp|^2\rangle}{2\mu_0},$$
  alongside the exact MHD Poynting + kinetic wave flux $E_{w,{\rm Dak}} = m_{\rm eff}\big[\tfrac{1}{2}\langle\delta v^2\rangle + \langle\delta b^2\rangle + \langle\delta\mathbf{v}\cdot(s\,\delta\mathbf{b})\rangle\tfrac{V_A\cos\theta}{v_r}\big]$ and full compressible (magnetic + parallel acoustic) energy $E_w^{\rm (comp)} = \tfrac{1}{2}m_{\rm eff}\langle\delta v_\parallel^2\rangle + \langle(\delta|B|)^2\rangle/(\mu_0 n_p)$.
- **Solar Orbiter ($N=152$, $64.1\text{–}217.5\,R_\odot$, 2021–2025) & Wind 2022–2024 ($N=60$, $1\,\mathrm{au}$):** SolO HCS crossings are detected objectively from 2021–2025 hourly-median `so-mag-1min` $B_r$ sign reversals ($|B_{r,\rm med}| \ge 0.30|B|_{\rm med}$ across 12 h pre/post, $\ge 72\,\mathrm{h}$ spacing) and reduced on $\pm[0.5, 6.0]\,\mathrm{h}$ flanks using ESA SOAR L2 `SWA-PAS-GRND-MOM` + `MAG-RTN-NORMAL-1-MINUTE`, recording trailing 48 h speed $v_{\rm tr,48}$ (median) and $v_{\rm tr,90}$ (90th pct) over $[+6,+54]\,\mathrm{h}$. Outer wave diagnostics ($N=108$ with $v_{\rm tr,48}\le 450\,\mathrm{km\,s^{-1}}$; $N=69$ strictly isolated $v_{\rm tr,48}\le 380\,\mathrm{km\,s^{-1}}$) use primary $3600\,\mathrm{s}$ blocks (matching the 1 au slow-wind outer correlation scale without capturing multi-hour DC sector-boundary rotations) with $1800\,\mathrm{s}$ and $\tau_{\rm inj}(r)$ sensitivity values stored alongside. Contemporaneous 2022–2024 1 au slow-wind HCS crossings ($N=60$) are detected from OMNI2 and reduced from UC Berkeley Wind/3DP ground-calibrated `WI_ELM2_3DP` CDFs, computing the exact plasma-frame electron heat flux $\mathbf{q}_e = \mathbf{EFLUX} - U_{\rm int}\mathbf{v}_e - \mathbf{P}_e\cdot\mathbf{v}_e$ (verified $99.7\%$ field-aligned: median $|\cos(\mathbf{q}_e,\mathbf{B})| = 0.997$).

### 2. Exact Gyrotropic Momentum–Energy–Heating Identity (No Double Counting)

For a steady, radially expanding gyrotropic multi-fluid plasma with pressure tensor $\mathbf{P}_j = p_{j\perp}\mathbf{I} + (p_{j\parallel}-p_{j\perp})\hat{\mathbf{b}}\hat{\mathbf{b}}$ ($p_{j\parallel}=n_j k_B T_{j\parallel}$, $p_{j\perp}=n_j k_B T_{j\perp}$) and field-aligned flow along a slowly diverging flux tube ($n_j u A = \mathrm{const}$, $B A = \mathrm{const}$), the species-level radial momentum equation yields the total mechanical work per proton done by species $j$ over $[r_1, r_2]$:
$$\mathcal{W}_j^{\rm (tot)} = \mathcal{W}_{j\parallel} + \mathcal{W}_{j,{\rm mir}} = -\int_{r_1}^{r_2}\frac{1}{n_p}\frac{d p_{j\parallel}}{dr}\,dr + \int_{r_1}^{r_2}\frac{p_{j\parallel}-p_{j\perp}}{n_p}\frac{d\ln B}{dr}\,dr.$$
Defining the gyrotropic enthalpy per proton $\mathcal{H}_j^{\rm (gyro)} = \frac{n_j}{n_p}\big(\frac{3}{2}k_B T_{j\parallel} + k_B T_{j\perp}\big)$ (reducing to $\frac{5}{2}\frac{n_j}{n_p}k_B T_j$ when isotropic), differentiation gives the exact pointwise algebraic identity:
$$\frac{d\mathcal{W}_j^{\rm (tot)}}{dr} + \frac{d\mathcal{H}_j^{\rm (gyro)}}{dr} = \frac{n_j}{n_p}\left[\frac{k_B T_{j\parallel}}{2}\frac{d}{dr}\ln\!\left(\frac{T_{j\parallel} B^2}{n_j^2}\right) + k_B T_{j\perp}\frac{d}{dr}\ln\!\left(\frac{T_{j\perp}}{B}\right)\right] \equiv \frac{d\mathcal{Q}_j^{\rm (CGL)}}{dr}.$$
The right-hand side is identically the total non-adiabatic Chew–Goldberger–Low (CGL) heating rate per proton (vanishing when $T_{j\parallel}B^2/n_j^2 = \mathrm{const}$ and $T_{j\perp}/B = \mathrm{const}$). Summing over species $j\in\{e,p,\alpha\}$ plus the wave-pressure momentum work $\mathcal{W}_w^{\rm mech} = -\int_{r_1}^{r_2}\frac{1}{n_p}\frac{dP_{w\perp}}{dr}\,dr$ and wave heating $\mathcal{Q}_w = -\Delta E_w - \mathcal{W}_w^{\rm mech}$ enforces strict separation between momentum closure:
$$\Delta(E_k + E_g) = \sum_{j\in\{e,p,\alpha\}}\mathcal{W}_j^{\rm (tot)} + \mathcal{W}_w^{\rm mech} + \mathcal{W}_{\rm extra},$$
and internal heating budgets:
$$\mathcal{Q}_{{\rm req},e} = \Delta\mathcal{H}_e + \mathcal{W}_e, \qquad \mathcal{Q}_{{\rm req},p+\alpha} = \Delta\mathcal{H}_p^{\rm (gyro)} + \mathcal{W}_{p,{\rm gyro}} + \Delta\mathcal{H}_\alpha + \mathcal{W}_\alpha.$$
In particular, adding $-\Delta E_{q_e}$ or $\mathcal{Q}_w$ on top of $\sum_j \mathcal{W}_j^{\rm (tot)}$ would double-count thermal pressure work; instead, $-\Delta E_{q_e}$ supplies $\mathcal{Q}_{{\rm req},e}$ (maintaining the shallow $T_e(r)$ that powers $\mathcal{W}_e$), and $\mathcal{Q}_w$ supplies $\mathcal{Q}_{{\rm req},p+\alpha}$ (maintaining $T_p(r)$ and $T_\alpha(r)$ that power $\mathcal{W}_p + \mathcal{W}_\alpha$). Numerical verification on a 4,001-point synthetic profile confirms pointwise residual $3.55\times 10^{-15}\,\mathrm{eV}/R_\odot$ and integral residual $2.13\times 10^{-14}\,\mathrm{eV/p}$.

### 3. Zone II ($12 \to 35\,R_\odot$) Closure & Multi-Model Electron Heat-Flux Sensitivity

Fitting log-linear power laws to the $N=42$ PSP streamer-belt intervals under mass continuity ($d\ln n_p/d\ln r = -(2 + d\ln v_r/d\ln r)$) gives $v_r = 215.2 \to 296.5\,\mathrm{km\,s^{-1}}$ ($r^{+0.30}$), $T_e = 66.3 \to 29.4\,\mathrm{eV}$ ($r^{-0.76}$), $T_p = 50.1 \to 30.6\,\mathrm{eV}$, $E_{w,{\rm Els}} = 53.5 \to 3.8\,\mathrm{eV/p}$ ($r^{-2.46}$), $P_{w\perp}/n_p = 11.2 \to 1.3\,\mathrm{eV/p}$, and $E_w^{\rm (comp)} = 1.0 \to 0.6\,\mathrm{eV/p}$ (median $f_\alpha = 0.0203$, $n_e/n_p = 1.0406$). Integrating the non-double-counted work terms yields:
- $\mathcal{W}_e = +154.7\,\mathrm{eV/p}$ ($43.9\%$ of $\Delta(E_k+E_g) = +352.7\,\mathrm{eV/p}$; $+139.6\,\mathrm{eV/p}$ using direct observed $d\ln n_e/d\ln r$),
- $\mathcal{W}_{p,{\rm gyro}} = +96.9\,\mathrm{eV/p}$ ($+131.0$ parallel minus $-34.1$ mirror drag from $T_{p\parallel}>T_{p\perp}$),
- $\mathcal{W}_\alpha = +12.9\,\mathrm{eV/p}$, and $\mathcal{W}_w^{\rm mech} = +21.1\,\mathrm{eV/p}$ ($6.0\%$; $+38.8\,\mathrm{eV/p} = 11.0\%$ at $3600\,\mathrm{s}$).
Total gyrotropic closure is $80.9\%$ (5,000-draw bootstrap 95% CI $[57.0\%, 116.9\%]$; isotropic $86.6\%$). Excluding the three $v_r \ge 350\,\mathrm{km\,s^{-1}}$ intervals (`Clean-39`, $v_r = 213.1 \to 274.1\,\mathrm{km\,s^{-1}}$, $T_p = 50.0 \to 25.6\,\mathrm{eV}$) increases closure to $96.2\%$ (95% CI $[67.8\%, 133.7\%]$; $\mathcal{W}_e = 52.9\%$, $\mathcal{W}_w^{\rm mech} = 7.6\%$), and shrinks the ion heating residual $\mathcal{Q}_p + \mathcal{Q}_\alpha - \mathcal{Q}_{w,{\rm Els}}$ from $+34.9\,\mathrm{eV/p}$ (95% CI $[-15.4, +99.7]$) to $+5.2\,\mathrm{eV/p}$ (95% CI $[-29.5, +50.4]$).

Because PSP SPAN-E electron heat-flux moments are absent from public L3 archives, we evaluate electron heating closure against $\mathcal{Q}_{{\rm req},e} = +58.5\,\mathrm{eV/p}$ (`Clean-39`: $+54.7\,\mathrm{eV/p}$) across four explicit input models:
- **(M1) External Rivera et al. (2025) single-stream anchor ($122.4 \pm 40.5\,\mathrm{eV/e}$ at $13.35\,R_\odot$) $\to$ Wind 2022–2024 parallel $E_{q_e,\parallel} = 9.58\,\mathrm{eV/e}$ (IQR $6.35\text{–}18.58$):** $E_{q_e} \propto r^{-0.917}$, $E_{q_e}(12 \to 35) = 135.0 \to 50.6\,\mathrm{eV/e}$, $-\Delta E_{q_e} = +87.8\,\mathrm{eV/p}$ ($150\%$; propagated anchor $\pm 1\sigma$ & Wind IQR range $+39.3\text{ to }+137.0\,\mathrm{eV/p} = 67\%\text{–}234\%$).
- **(M2) Same external anchor $\to$ Wind 2022–2024 radially projected $E_{q_e,r} = 4.52\,\mathrm{eV/e}$ (IQR $2.34\text{–}8.74$, Parker $\cos\theta_{Br}=0.600$):** $E_{q_e} \propto r^{-1.187}$, $-\Delta E_{q_e} = +104.0\,\mathrm{eV/p}$ ($178\%$; range $+53.6\text{ to }+160.6\,\mathrm{eV/p} = 92\%\text{–}274\%$).
- **(M3) Sample-intrinsic constant saturation fraction $q_e/Q_0 = c_0$ evaluated directly on our $N=42$ PSP sample's $(T_e, v_r, \cos\theta_{Br})$:** $c_0 = 0.030$ (strongly suppressed high-$\beta_e$ HCS) yields $-\Delta E_{q_e} = +54.8\,\mathrm{eV/p}$ ($94\%$); $c_0 = 0.050$ yields $+91.4\,\mathrm{eV/p}$ ($156\%$); $c_0 = 0.081$ (Halekas et al. 2021 direct measurement inside `E4_d31` at $33.3\,R_\odot$) yields $+148.1\,\mathrm{eV/p}$ ($253\%$); $c_0 = 0.115$ (Wind 2022–2024 median) yields $+210.3\,\mathrm{eV/p}$ ($359\%$).
- **(M4) Sample-intrinsic smooth whistler-fan regulation $q_e/Q_0 = q_{\max}/(1+\beta_e)$ evaluated on our PSP sample's fitted $\beta_e(r) = 0.20 \to 1.14$:** $q_{\max}=0.06$ ($q/Q_0 = 0.050 \to 0.028$) yields $+101.6\,\mathrm{eV/p}$ ($174\%$); $q_{\max}=0.10$ yields $+169.3\,\mathrm{eV/p}$ ($289\%$); $q_{\max}=0.16$ (matching Halekas et al. 2021 DOY 31) yields $+270.9\,\mathrm{eV/p}$ ($463\%$).

Thus heat-flux convergence can plausibly supply $\sim 67\%\text{–}274\%$ (external-anchor models) or $\sim 94\%\text{–}289\%$ (sample-intrinsic suppressed-to-moderate HCS models) of $\mathcal{Q}_{{\rm req},e}$, though exact closure remains conditional on the unmeasured near-Sun $q_e(r)$ profile.

### 4. Zone III ($35 \to 215\,R_\odot$) Data-Derived Multi-Fluid ODE & SIR Separation

Under steady spherical mass conservation ($n_p u r^2 = \mathrm{const}$), the multi-fluid gyrotropic + direct wave-pressure momentum equation takes the form:
$$\left(m_{\rm eff} u - \frac{k_B T_{\rm eff,w}}{u}\right)\frac{du}{dr} = \frac{2 k_B T_{\rm eff,w}}{r} - \frac{d(k_B T_{\rm eff,w})}{dr} - \frac{m_{\rm eff} G M_\odot}{r^2} + k_B(T_{p\parallel}-T_{p\perp})\frac{d\ln |B|}{dr},$$
where $k_B T_{\rm eff,w}(r) = (1+2f_\alpha)k_B T_e(r) + k_B T_{p\parallel}(r) + f_\alpha k_B T_\alpha(r) + P_{w\perp}(r)/n_p(r)$ and $d\ln|B|/d\ln r = -2 + s^2/(1+s^2)$ ($s=\Omega_\odot r/u$) along the Parker spiral. **Every radial knot is computed programmatically from `pc4223_reduced_dataset.json`** (zero hand-typed knots):
- Inner knots ($12, 18, 25, 35\,R_\odot$): OLS power-law fits from PSP SB (`ALL-42` and `Clean-39` tested separately; e.g., $T_p(35\,R_\odot) = 30.6\,\mathrm{eV}$ for `ALL-42` and $25.6\,\mathrm{eV}$ for `Clean-39`).
- Outer knots ($74.1, 126.2, 191.2, 215.0\,R_\odot$): strictly isolated SolO ($v_{\rm tr,48}\le 380\,\mathrm{km\,s^{-1}}$, $N=69$) radial bin medians ($T_p = 7.05, 5.17, 4.55\,\mathrm{eV}$; $3600\,\mathrm{s}$ $P_{w\perp}/n_p = 0.824, 0.582, 0.623\,\mathrm{eV/p}$; $E_{w,{\rm Els}} = 2.27, 1.58, 1.47\,\mathrm{eV/p}$) and contemporaneous Wind 2022–2024 medians ($T_p = 3.99\,\mathrm{eV}$, $T_e = 11.34\,\mathrm{eV}$, IQR $9.40\text{–}13.28\,\mathrm{eV}$). Outer $T_\alpha(r)$ uses the measured PSP median $T_\alpha/T_p = 5.23$ (with sensitivity check at $2.5$, changing $u(215\,R_\odot)$ by $-0.3\,\mathrm{km\,s^{-1}}$).

Because $T_e(r)$ and $T_{p\perp}/T_{p\parallel}$ are unmeasured between $35$ and $215\,R_\odot$, we solve a 14-case input-sensitivity matrix via `DOP853` (`rtol=1e-10`). Baseline (`ALL-42`, median Wind $T_e$, log-linear relaxation of $T_{p\perp}/T_{p\parallel} \to 1$ at $1\,\mathrm{au}$, direct $3600\,\mathrm{s}$ $P_{w\perp}$) yields $u(12\to 35\to 75\to 130\to 191\to 215\,R_\odot) = 215.2 \to 276.3 \to 301.7 \to 308.7 \to 312.7 \to 314.0\,\mathrm{km\,s^{-1}}$ (`Clean-39`: $213.1 \to 274.5 \to 296.4 \to 303.5 \to 307.6 \to 308.9\,\mathrm{km\,s^{-1}}$). Across all 14 combinations (from `Clean-39` + Q25 $T_e$ + constant $35\,R_\odot$ anisotropy + zero waves to `ALL-42`/`Clean-39` + Q75 $T_e$ + isotropic + $100\%\,dE_w$ upper bound), estimated asymptotic speeds span $298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$.

### 5. Zone I ($1.05 \to 12\,R_\odot$) & Exact Numerical Solution of Chandran (2021)

At $12\,R_\odot$, the measured streamer-belt energy flux per proton excluding unmeasured $E_{q_e}$ is $E_{\rm base}(12\,R_\odot) = 2599.9\,\mathrm{eV/p}$ ($E_k=261.1$, $E_g=1971.6$, $H_e=172.6$, $H_p=127.4$, $H_\alpha=13.7$, $E_w=53.5$), giving $E_{\rm out}(12\,R_\odot) = 2599.9\text{–}2756.0\,\mathrm{eV/p}$ ($F_\odot = 62.5\text{–}66.2\,\mathrm{W\,m^{-2}}$) across $E_{q_e}(12\,R_\odot) = 0\text{–}150\,\mathrm{eV/e}$. Coronal enthalpy plus maximum Spitzer–Härm conduction leaves a $73.1\%\text{–}81.3\%$ ($f_{\rm exp}=10$) or $49.9\%\text{–}73.5\%$ ($f_{\rm exp}=1$) deficit for $T_0=1.1\text{–}1.5\,\mathrm{MK}$, demonstrating that **non-thermal coronal energization is required**.

To test quantitatively whether static reflection-driven Alfvén-wave heating on open flux tubes can supply that non-thermal energy while reproducing our observed $12\,R_\odot$ streamer-belt profiles, we solve Chandran (2021)'s coupled nonlinear system—Eqs. (89)/(3.67) [`eq:IEbal`], (103)/(3.81) [`eq:lambertqb`], (116)/(3.94) [`eq:crit_point_cond`], (119)/(3.97) [`eq:Bernoulli2`], (140)/(A.3) [`eq:rA1`], and (150)/(A.13) [`eq:Uinfty`]—exactly using `scipy.optimize.root` and the lower Lambert branch $W_{-1}$. First, we verify the solver against Chandran (2021) Sec. 4.4 fiducial E1 ($\delta v_{\odot\rm eff}=0.22\,\mathrm{km\,s^{-1}}$, $\sigma=0.50$, $\eta_b=100$, $B_r(1\,\mathrm{au})=2.2\,\mathrm{nT}$), obtaining $U_\infty=343.1\,\mathrm{km\,s^{-1}}$, $r_c=5.73\,R_\odot$, $r_A=12.94\,R_\odot$, $T=0.89\,\mathrm{MK}$, $\chi_H=0.919$, $E_w(r_A)=99.1\,\mathrm{eV/p}$.

In Chandran (2021) Eq. (130)/(4.3),
$$\delta v_{\odot\rm eff} = \left(\frac{4\pi}{\rho_\odot}\right)^{1/4}\left(\frac{P_{\rm AWb}}{B_b A_b}\right)^{1/2} = \left(\frac{\mu_0}{\rho_\odot}\right)^{1/4}\Pi_E^{1/2},$$
the effective base driving amplitude is set by the wave power per unit magnetic flux $\Pi_E$, and $\sigma$ in Eq. (62)/(3.40) is explicitly an adjustable free parameter (Chandran 2021, Sec. 3.2.3 & 5.2). Evaluating our solver at the measured PSP $|B_r|(r/1\,\mathrm{au})^2$ medians ($2.38\,\mathrm{nT}$ open, $2.26\,\mathrm{nT}$ SB) yields:
- **Open-like solutions** ($\delta v_{\odot\rm eff}=0.22\,\mathrm{km\,s^{-1}}$, $\sigma=0.35\text{–}0.45$, $\eta_b=50\text{–}80$): $U_\infty = 363.9\text{–}414.2\,\mathrm{km\,s^{-1}}$, $r_c = 5.13\text{–}5.55 < r_A = 13.32\text{–}13.33\,R_\odot$, $\dot{M} = 1.90\text{–}2.11\times 10^{-14}\,M_\odot\,\mathrm{yr^{-1}}$, surviving $E_w(r_A) = 137.2\text{–}272.5\,\mathrm{eV/p}$ ($4.7\%\text{–}8.4\%$).
- **Streamer-belt solutions** ($\delta v_{\odot\rm eff} = 0.260\text{–}0.293\,\mathrm{km\,s^{-1}}$, i.e., $1.18\text{–}1.33\times$ open-like per Eq. 130 for our measured $1.77\times$ $\Pi_E$; free parameter $\sigma=0.70\text{–}0.80$, $\eta_b=100\text{–}120$): $U_\infty = 287.4\text{–}303.6\,\mathrm{km\,s^{-1}}$, $r_c = 5.84\text{–}5.93 < r_A = 10.22\text{–}11.34\,R_\odot$, $\dot{M} = 3.15\text{–}4.11\times 10^{-14}\,M_\odot\,\mathrm{yr^{-1}}$ ($1.5\text{–}2.1\times$ open-like), $\chi_H = 0.960\text{–}0.969$, and surviving $E_w(r_A) = 23.3\text{–}35.1\,\mathrm{eV/p}$ ($0.9\%\text{–}1.3\%$, i.e., $7.8\text{–}11.7\times$ weaker than open-like).

Because static wave-driven open flux tubes in Chandran (2021)'s model simultaneously match the streamer-belt speed, elevated mass flux, $r_c < r_A$, and factor-of-$7\text{–}10$ lower surviving wave energy, **intermittent streamer-cusp reconnection below $12\,R_\odot$ is NOT proved to be required**. The coronal magnetic enthalpy reservoir ($H_{\rm mag} = B_c^2/(\mu_0 n_c) = 4{,}967\text{–}12{,}417\,\mathrm{eV/p} = 1.8\text{–}4.5\times E_{\rm out}$ for $B_c=1\text{–}5\,\mathrm{G}$, $n_c=10^7\text{–}10^8\,\mathrm{cm^{-3}}$) serves solely as an energetic viability check, not evidence of necessity.

## Verification

1. **Data download & reduction pipeline:** `python3 -W error download_and_reduce_data.py` (Python 3 stdlib + NumPy + SciPy only; supports `--source archives` [default] or `--source cdaweb`, and `--offline-cache` for deterministic offline replay) regenerates `pc4223_reduced_dataset.json` (SHA-256 `0f1baf82164da91ce87f2c5a2704d18636b46127ba05246be9b580cdd1ce4b64`) and `interval_manifest.csv` in ~35 s from the raw CDF/HAPI cache with zero warnings.
2. **Offline quantitative verification:** Running `python3 -W error verify.py` (Python 3 stdlib + NumPy + SciPy only, zero network calls) completes in 6.15 s with exit code `0` and produces the following verbatim output:

```text
==========================================================================
PC-004223 VERIFICATION SUITE (Python stdlib + NumPy + SciPy, Offline)
==========================================================================

[BLOCK 1] DATASET INTEGRITY, UTC WINDOWS & SELECTION-RULE AUDIT: PASS
  JSON SHA-256 : 0f1baf82164da91c...d1ce4b64 (exact match)
  Raw files    : 1058 unique mission CDFs referenced
  Counts       : PSP_SB=42, PSP_Open=24, PSP_Cores=34, Rejected=6, SolO_Outer=152, SolO_HiRes=108, Wind_2022_2024=60
  Overlap audit: Open-Open=0, Open-SB=0 | min_dt_HCS(Open)=12.9 h | all 24 unipolar +-12h=True
  FOV bounds   : SB=[0.686, 1.294], Open=[0.551, 1.121]
  Inst check   : F01_E6 (2020-09-25) trace_max_err=0.0e+00 eV (N=24719), quat_med_rel_err=0.0039 (N=1431)
  Rejected (6) : F04_E8[SB:SPAN-I FOV out of [0.55, 1.45]], F14_E13[SB:CME-disturbed event #14], F33_E20[SB:SPAN-I FOV out of [0.55, 1.45]], F34_E21[SB:SPAN-I FOV out of [0.55, 1.45]], F39_E21[SB:SPAN-I FOV out of [0.55, 1.45]], OP_E23_in[Open:fov_out_of_range]

[BLOCK 2] EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY: PASS
  Pointwise max |W' + H'_gyro - Q'_CGL| = 3.55e-15 eV/Rs | Integral |W + dH_gyro - Q_CGL| = 2.13e-14 eV/p

[BLOCK 3] RADIUS-CONTROLLED PSP ANCOVA (SB vs CLEANED STRICTLY UNIPOLAR OPEN CONTROL): PASS
  [ALL CYCLES (2020-2025)] (N_SB=42, N_Open=24):
    Ew_els     : SB/Open =  0.14x (r-slope=-2.36, t= -7.53, p=2.34e-10)
    Ew_dak     : SB/Open =  0.14x (r-slope=-2.29, t= -7.51, p=2.60e-10)
    Pw_perp    : SB/Open =  0.14x (r-slope=-1.89, t= -7.94, p=4.63e-11)
    CB         : SB/Open =  3.09x (r-slope=+1.14, t= +7.84, p=6.90e-11)
    Tperp/Tpar : SB/Open =  0.55x (r-slope=-0.49, t= -6.30, p=3.27e-08)
    ne*r^2     : SB/Open =  2.01x (r-slope=+0.05, t= +5.79, p=2.40e-07)
    mu_flux    : SB/Open =  1.66x (r-slope=+0.30, t= +5.08, p=3.57e-06)
    |Br|*r^2   : SB/Open =  0.84x (r-slope=-0.27, t= -2.73, p=8.18e-03)
    Pi_E       : SB/Open =  1.77x (r-slope=+0.59, t= +4.87, p=7.93e-06)
    dv_sun_eff : SB/Open =  1.33x (r-slope=+0.30, t= +4.87, p=7.93e-06)
  [r < 20 Rs] (N_SB=27, N_Open=13):
    Ew_els     : SB/Open =  0.11x (r-slope=-5.56, t= -8.17, p=8.35e-10)
    Ew_dak     : SB/Open =  0.11x (r-slope=-5.49, t= -8.10, p=1.03e-09)
    Pw_perp    : SB/Open =  0.12x (r-slope=-4.77, t= -7.69, p=3.47e-09)
    CB         : SB/Open =  2.71x (r-slope=+2.73, t= +6.29, p=2.58e-07)
    Tperp/Tpar : SB/Open =  0.43x (r-slope=-1.53, t= -6.78, p=5.52e-08)
    ne*r^2     : SB/Open =  2.34x (r-slope=+1.25, t= +4.90, p=1.94e-05)
    mu_flux    : SB/Open =  1.79x (r-slope=+1.43, t= +4.36, p=1.01e-04)
    |Br|*r^2   : SB/Open =  0.84x (r-slope=-0.64, t= -2.34, p=2.49e-02)
    Pi_E       : SB/Open =  1.81x (r-slope=+1.98, t= +4.54, p=5.75e-05)
    dv_sun_eff : SB/Open =  1.34x (r-slope=+0.99, t= +4.54, p=5.75e-05)
  [SOLAR-MAX (2023-2025)] (N_SB=24, N_Open=11):
    Ew_els     : SB/Open =  0.22x (r-slope=-1.72, t= -4.18, p=2.11e-04)
    Ew_dak     : SB/Open =  0.22x (r-slope=-1.69, t= -4.19, p=2.06e-04)
    Pw_perp    : SB/Open =  0.22x (r-slope=-1.36, t= -4.64, p=5.70e-05)
    CB         : SB/Open =  3.35x (r-slope=+1.64, t= +5.68, p=2.78e-06)
    Tperp/Tpar : SB/Open =  0.54x (r-slope=-0.49, t= -4.43, p=1.04e-04)
    ne*r^2     : SB/Open =  1.86x (r-slope=-0.06, t= +3.51, p=1.36e-03)
    mu_flux    : SB/Open =  1.75x (r-slope=+0.40, t= +3.80, p=6.20e-04)
    |Br|*r^2   : SB/Open =  0.86x (r-slope=-0.04, t= -1.58, p=1.25e-01)
    Pi_E       : SB/Open =  1.92x (r-slope=+0.56, t= +3.86, p=5.19e-04)
    dv_sun_eff : SB/Open =  1.39x (r-slope=+0.28, t= +3.86, p=5.19e-04)
  [3600s WINDOW SENSITIVITY] Ew_els SB/Open = 0.21x (t=-6.45, p=1.78e-08)
  [Te(r) COOLING SLOPE] SB=-0.761+-0.020 (N=41) vs Open=-0.639+-0.037 (N=23) | z=-2.91
  [r<20 Rs Tperp/Tpar] SB med=0.769 (frac<1=70.4%, N=27) vs Open med=1.628 (N=13) | MW p=3.83e-04
  [Chandran Eq.130 med dv_sun_eff] SB=0.251 km/s vs Open=0.212 km/s

[BLOCK 4] ZONE II (12 -> 35 Rs) NON-DOUBLE-COUNTED BUDGET & HEAT-FLUX SENSITIVITY: PASS
  [ALL-42 FOV-clean PSP SB, tau_inj] (N=42): vr=215.2->296.5 (r^+0.30), Tp=50.1->30.6, Te=66.3->29.4 (r^-0.76), Ew_els=53.5->3.8 (r^-2.46), Pw=11.2->1.3, Ew_comp=1.0->0.6
    dMech=+352.7 (dEk=+234.8, dEg=+117.9) | We=+154.7 (43.9%), Wp_gyro=+96.9 (par=+131.0, mir=-34.1), Wa=+12.9, Ww_mech=+21.1 (6.0%)
    Momentum closure: gyro=80.9% (W_extra=+67.2), iso=86.6% (W_extra=+47.2) | We_obs_n=+139.6
    Required heating: Qe_req=+58.5 | Qp+Qa=+63.4 vs Qw_els=+28.6 (def=+34.9), Qw_dak=+30.0 (def=+33.4)
    5,000-draw Bootstrap 95% CIs:
      dMech        : med= +349.7  [ +241.1,  +518.5]
      We           : med= +154.6  [ +147.1,  +163.2]
      Wp_gyro      : med=  +96.4  [  +82.8,  +112.2]
      Ww_mech      : med=  +21.3  [  +14.7,   +29.0]
      Qw_els       : med=  +29.0  [  +11.3,   +50.6]
      pct_gyro     : med=  +81.5  [  +57.0,  +116.9]
      W_extra_gyro : med=  +64.3  [  -40.4,  +220.0]
      Qe_req       : med=  +58.3  [  +49.9,   +68.5]
      Q_ion_def_els: med=  +33.5  [  -15.4,   +99.7]
  [Clean-39 slow (vr<350), tau_inj] (N=39): vr=213.1->274.1 (r^+0.24), Tp=50.0->25.6, Te=66.4->29.2 (r^-0.77), Ew_els=59.2->2.5 (r^-2.96), Pw=12.3->0.8, Ew_comp=1.0->0.4
    dMech=+286.4 (dEk=+168.3, dEg=+118.1) | We=+151.6 (52.9%), Wp_gyro=+89.3 (par=+124.5, mir=-35.2), Wa=+12.9, Ww_mech=+21.6 (7.6%)
    Momentum closure: gyro=96.2% (W_extra=+10.9), iso=104.0% (W_extra=-11.4) | We_obs_n=+138.7
    Required heating: Qe_req=+54.7 | Qp+Qa=+40.2 vs Qw_els=+35.1 (def=+5.2), Qw_dak=+36.6 (def=+3.7)
    5,000-draw Bootstrap 95% CIs:
      dMech        : med= +285.5  [ +208.9,  +407.5]
      We           : med= +151.7  [ +145.2,  +159.3]
      Wp_gyro      : med=  +88.8  [  +76.7,  +102.2]
      Ww_mech      : med=  +21.8  [  +15.3,   +29.7]
      Qw_els       : med=  +35.6  [  +20.1,   +54.7]
      pct_gyro     : med=  +96.6  [  +67.8,  +133.7]
      W_extra_gyro : med=   +9.5  [  -71.3,  +132.0]
      Qe_req       : med=  +54.7  [  +47.4,   +64.0]
      Q_ion_def_els: med=   +4.1  [  -29.5,   +50.4]
  [ALL-42 FOV-clean PSP SB, 3600s] (N=42): vr=215.2->296.5 (r^+0.30), Tp=50.1->30.6, Te=66.3->29.4 (r^-0.76), Ew_els=103.6->7.6 (r^-2.44), Pw=20.8->2.1, Ew_comp=4.2->1.5
    dMech=+352.7 (dEk=+234.8, dEg=+117.9) | We=+154.7 (43.9%), Wp_gyro=+96.9 (par=+131.0, mir=-34.1), Wa=+12.9, Ww_mech=+38.8 (11.0%)
    Momentum closure: gyro=86.0% (W_extra=+49.5), iso=91.6% (W_extra=+29.5) | We_obs_n=+139.6
    Required heating: Qe_req=+58.5 | Qp+Qa=+63.4 vs Qw_els=+57.2 (def=+6.3), Qw_dak=+59.4 (def=+4.0)
  Spitzer Coulomb e->p transfer (12->35 Rs): Q_ep = +0.26 eV/p (dAc = 0.0281; e-p thermally decoupled)

  [ELECTRON HEAT-FLUX SENSITIVITY TABLE — INPUT-DEPENDENT ESTIMATES vs Qe_req=+58.5 eV/p]
  (Direct PSP SPAN-E heat-flux moments are not published in L3 archives; closure depends on assumed q_e model)
    (M1) Rivera+25 anchor (122.4+-40.5 @ 13.35Rs) -> Wind 2022-24 Eq_par (9.58, IQR 6.35-18.58): Eq~r^-0.917, Eq(12->35)=135.0->50.6 eV/e, -dEq=+87.8 eV/p (150% of Qe_req; range +39.3..+137.0, 67%..234%)
    (M2) Rivera+25 anchor (122.4+-40.5 @ 13.35Rs) -> Wind 2022-24 Eq_rad (4.52, IQR 2.34-8.74): Eq~r^-1.187, Eq(12->35)=138.9->39.0 eV/e, -dEq=+104.0 eV/p (178% of Qe_req; range +53.6..+160.6, 92%..274%)
    (M3) Sample-intrinsic q/Q0=0.030 (suppressed high-beta HCS): Eq_r(12->35)= 65.8-> 13.1 eV/e, -dEq= +54.8 eV/p ( 94% of Qe_req)
    (M3) Sample-intrinsic q/Q0=0.050 (moderate HCS          ): Eq_r(12->35)=109.7-> 21.9 eV/e, -dEq= +91.4 eV/p (156% of Qe_req)
    (M3) Sample-intrinsic q/Q0=0.081 (Halekas+21 E4 DOY31 SB): Eq_r(12->35)=177.8-> 35.5 eV/e, -dEq=+148.1 eV/p (253% of Qe_req)
    (M3) Sample-intrinsic q/Q0=0.115 (Wind 2022-24 med q/Q0 ): Eq_r(12->35)=252.5-> 50.4 eV/e, -dEq=+210.3 eV/p (359% of Qe_req)
    (M4) Sample-intrinsic q_max=0.06/(1+beta_e) (strongly suppressed HCS , q/Q0=0.050->0.028): Eq_r(12->35)=109.9-> 12.3 eV/e, -dEq=+101.6 eV/p (174% of Qe_req)
    (M4) Sample-intrinsic q_max=0.10/(1+beta_e) (moderate HCS            , q/Q0=0.083->0.047): Eq_r(12->35)=183.2-> 20.5 eV/e, -dEq=+169.3 eV/p (289% of Qe_req)
    (M4) Sample-intrinsic q_max=0.16/(1+beta_e) (Halekas+21 DOY31-matched, q/Q0=0.134->0.075): Eq_r(12->35)=293.1-> 32.7 eV/e, -dEq=+270.9 eV/p (463% of Qe_req)

[BLOCK 5] ZONE III (35 -> 215 Rs): WIND 2022-2024, SOLO SIR SEPARATION (N=152) & RIVERA+25: PASS
  Wind 1 AU WI_ELM2_3DP 2022-2024 (N=60): Te_tot=11.34 eV (IQR 9.40-13.28), Te_perp/par=0.899, Tp=3.99 eV, v=372.5 km/s
    Heat flux: q_par=3.00e-06 W/m^2 (W_Qe,1Rs=0.139 W/m^2), Eq_par=9.58 eV/e (IQR 6.35-18.58), Eq_rad=4.52 eV/e (cos_Br=0.600), q/Q0=0.115, beta_e=0.80, |cos(q,B)|=0.997
  SolO strictly isolated (v_tr48<=380)   (N= 69): ~74Rs(N=12): vr=295.4, Tp=7.0eV | ~126Rs(N=12): vr=315.5, Tp=5.2eV | ~191Rs(N=45): vr=347.7, Tp=4.6eV
  SolO isolated (v_tr48<=450)            (N=108): ~75Rs(N=17): vr=311.4, Tp=8.1eV | ~127Rs(N=19): vr=327.1, Tp=5.9eV | ~191Rs(N=72): vr=371.7, Tp=5.8eV
  SolO SIR-associated (v_tr48>450)       (N= 44): ~68Rs(N=3): vr=377.7, Tp=14.2eV | ~123Rs(N=4): vr=407.8, Tp=12.1eV | ~189Rs(N=37): vr=473.3, Tp=11.5eV
  Multiple OLS (N=152 SolO): dv_HCS / d(v_tr90/100) = +46.04 +- 5.02 km/s (t=+9.17, p=3.55e-16)
  SolO hi-res isolated waves (v_tr48<=450 N=108; <=380 N=69):
    3600s (primary): med Ew_els=2.12 (<=380: 1.59), Pw_perp=0.75 (<=380: 0.62), Ew_comp=0.20 eV/p, CB=0.232
    Sensitivity (<=380): 1800s Pw_perp=0.37 eV/p | tau_inj Pw_perp=1.00 eV/p
  Rivera+2025 E11 raw SolO SWA-PAS+MAG (N=2250): np=14.83+-1.30 cm^-3, vr=381.2+-7.8 km/s, Tp=0.129 MK, Br=7.89+-1.49 nT | trailing 48h: p90=526.2, max=604.0 km/s (SIR-preceding)
    Rivera+25 E11 slow-stream electron heating Qe_req=+141.4 eV/p (We=+249.0, dHe=-107.5) | -dEq sensitivity: Rivera const-frac=0.0, Wind Eq_par=+110.9 (78%), Wind Eq_rad=+118.3 (84%)

[BLOCK 6] DATA-DERIVED MULTI-FLUID GYROTROPIC + WAVE ODE (12 -> 215 Rs, ZERO HAND-TYPED KNOTS): PASS
  Data-derived outer knots (SolO v_tr48<=380 + Wind 2022-24):
    r_kn [Rs]    : [74.1, 126.2, 191.2, 215.0]
    Tp_kn [eV]   : [7.05, 5.17, 4.55, 3.99]
    Pw36_kn [eV] : [0.824, 0.582, 0.623] | Ew36_kn: [2.27, 1.58, 1.47]
    PSP measured : median(Ta/Tp)=5.23, median(fa)=0.0203 | Wind Te=11.34 (IQR 9.40-13.28) eV
  [INPUT-DEPENDENT OUTER-WIND SPEED ESTIMATES (km/s)]
    ALL-42 | med Te | relax->1 | direct Pw(3600s): u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.7 -> 308.7 -> 312.7 -> 314.0
    ALL-42 | med Te | const@35 | direct Pw(3600s): u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.3 -> 308.1 -> 312.0 -> 313.3
    ALL-42 | med Te | iso=1    | direct Pw(3600s): u(12->35->75->130->191->215) = 215.2 -> 281.1 -> 303.9 -> 310.6 -> 314.5 -> 315.7
    ALL-42 | med Te | relax->1 | zero waves      : u(12->35->75->130->191->215) = 215.2 -> 268.4 -> 293.9 -> 300.8 -> 304.8 -> 306.1
    ALL-42 | med Te | relax->1 | direct Pw(1800s): u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.7 -> 308.6 -> 312.6 -> 313.8
    ALL-42 | med Te | relax->1 | direct Pw(tau)  : u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.7 -> 308.7 -> 312.7 -> 314.0
    ALL-42 | med Te | relax->1 | upper 100% dEw  : u(12->35->75->130->191->215) = 215.2 -> 286.7 -> 311.1 -> 317.8 -> 321.5 -> 322.7
    ALL-42 | Q25 Te | relax->1 | direct Pw(3600s): u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.8 -> 308.3 -> 311.9 -> 313.0
    ALL-42 | Q75 Te | relax->1 | direct Pw(3600s): u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.7 -> 309.1 -> 313.5 -> 314.9
    ALL-42 | med Te | relax->1 | Ta/Tp=2.5 outer : u(12->35->75->130->191->215) = 215.2 -> 276.3 -> 301.7 -> 308.5 -> 312.5 -> 313.7
    Cln-39 | med Te | relax->1 | direct Pw(3600s): u(12->35->75->130->191->215) = 213.1 -> 274.5 -> 296.4 -> 303.5 -> 307.6 -> 308.9
    Cln-39 | med Te | iso=1    | direct Pw(3600s): u(12->35->75->130->191->215) = 213.1 -> 279.2 -> 298.7 -> 305.5 -> 309.5 -> 310.7
    Cln-39 | Q25 Te | const@35 | zero waves      : u(12->35->75->130->191->215) = 213.1 -> 266.1 -> 287.8 -> 294.1 -> 297.6 -> 298.8
    Cln-39 | Q75 Te | iso=1    | upper 100% dEw  : u(12->35->75->130->191->215) = 213.1 -> 291.4 -> 309.8 -> 316.6 -> 320.7 -> 322.0
  [LOCAL RADIAL OUTWARD FORCE SHARES (%) — ALL-42 | med Te | relax->1 | direct Pw(3600s)]
    r= 12.0 Rs: Fe= 52.6%, Fp_gyro= 31.8%, Fa= 3.7%, Fw_perp=11.9%
    r= 20.0 Rs: Fe= 53.3%, Fp_gyro= 35.8%, Fa= 4.5%, Fw_perp= 6.4%
    r= 35.0 Rs: Fe= 48.9%, Fp_gyro= 43.2%, Fa= 5.7%, Fw_perp= 2.2%
    r= 75.0 Rs: Fe= 66.3%, Fp_gyro= 28.2%, Fa= 2.7%, Fw_perp= 2.8%
    r=130.0 Rs: Fe= 71.4%, Fp_gyro= 24.1%, Fa= 2.4%, Fw_perp= 2.1%
    r=215.0 Rs: Fe= 64.2%, Fp_gyro= 30.1%, Fa= 3.0%, Fw_perp= 2.7%

[BLOCK 7] DIRECT IN-SITU HCS RECONNECTION CORE EXHAUST AUDIT (N=34): PASS
  Outward (+/+*)  (N=20): dv= +94.2 km/s (|dv_pk|/VA=0.91), dEk_lab=+317.0, dEk_wnd=+50.7, dHp=+67.4 (Tani 0.63->0.87), dHe= +3.8, dHmag=+169.5, Ptot_c/f=1.064
  Inward (-)      (N= 7): dv= -40.9 km/s (|dv_pk|/VA=0.27), dEk_lab= -71.1, dEk_wnd= +9.4, dHp= +4.5 (Tani 0.91->0.87), dHe= +2.0, dHmag=+441.4, Ptot_c/f=1.013
  Complex/None    (N= 7): dv=  -4.0 km/s (|dv_pk|/VA=0.14), dEk_lab= -11.6, dEk_wnd= +0.4, dHp= +2.1 (Tani 0.77->0.89), dHe= +1.3, dHmag= +43.6, Ptot_c/f=1.032
  Filling factor (1.6e5 km / +-4 deg): 13.7% at 12 Rs -> 4.7% at 35 Rs | Mass-weighted outward dHmag = +21.7 -> +7.5 eV/p
  Verdict (r >= 12 Rs): Radial budget does NOT demonstrate a need for belt-wide reconnection.

[BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL BUDGET & CHANDRAN (2021) OPEN-FLUX-TUBE TEST: PASS
  Measured energy flux at 12 Rs (excluding unmeasured Eq_e): E_base(12)=2599.9 eV/p (Ek=261.1, Eg=1971.6, He=172.6, Hp=127.4, Ha=13.7, Ew=53.5)
    With Eq=0 (lower)          : E_out(12)=2599.9 eV/p, F_sun=62.5 W/m^2
    With Eq=50 (q/Q0~0.02)     : E_out(12)=2651.9 eV/p, F_sun=63.7 W/m^2
    With Eq=135.0 (M1 anchor)  : E_out(12)=2740.3 eV/p, F_sun=65.8 W/m^2
    With Eq=150 (upper)        : E_out(12)=2756.0 eV/p, F_sun=66.2 W/m^2
  Spitzer-Harm + coronal enthalpy deficit (demonstrates non-thermal energization needed, NOT reconnection):
    T0=1.1 MK, f_exp=10.0: H_cor=488.4, E_cond=23.9, non-thermal deficit=2228.1 eV/p (81.3%)
    T0=1.1 MK, f_exp= 1.0: H_cor=488.4, E_cond=238.6, non-thermal deficit=2013.3 eV/p (73.5%)
    T0=1.5 MK, f_exp=10.0: H_cor=666.0, E_cond=70.7, non-thermal deficit=2003.7 eV/p (73.1%)
    T0=1.5 MK, f_exp= 1.0: H_cor=666.0, E_cond=706.6, non-thermal deficit=1367.7 eV/p (49.9%)

  [EXACT CHANDRAN (2021) NONLINEAR SOLVER — WAVE-DRIVEN OPEN FLUX TUBE PARAMETER SPACE]
  Fiducial E1 reproduction (dv=0.22, sig=0.50, eta_b=100, B1au=2.2 nT): Uinf=343.1 km/s, rc=5.73 Rs, rA=12.94 Rs, T=0.89 MK, chi_H=0.919, Ew(rA)=99.1 eV/p (3.5%)
  Measured PSP flux-tube invariants: SB/Open Pi_E=1.77x => dv_sun_eff=1.33x (Eq. 130) | med |Br|*(r/1AU)^2: SB=2.26 nT, Open=2.38 nT
  Chandran (2021) exact open-flux-tube solutions (demonstrating static wave-driven tubes CAN fit SB):
    Open-like (dv=0.22, sig=0.35, eta=50)          : Uinf=414.2 km/s, rc=5.13<rA=13.32 Rs, Mdot=1.90, T=0.88 MK, chi_H=0.832, Ew(rA)=272.5 eV/p ( 8.4%)
    Open-like (dv=0.22, sig=0.45, eta=80)          : Uinf=363.9 km/s, rc=5.55<rA=13.33 Rs, Mdot=2.11, T=0.90 MK, chi_H=0.897, Ew(rA)=137.2 eV/p ( 4.7%)
    SB-fit A  (dv=0.275=1.25x, sig=0.72, eta=100)  : Uinf=300.0 km/s, rc=5.86<rA=10.81 Rs, Mdot=3.52, T=0.94 MK, chi_H=0.960, Ew(rA)= 34.5 eV/p ( 1.3%)
    SB-fit B  (dv=0.293=1.33x, sig=0.75, eta=100)  : Uinf=292.4 km/s, rc=5.84<rA=10.22 Rs, Mdot=4.06, T=0.94 MK, chi_H=0.962, Ew(rA)= 31.4 eV/p ( 1.2%)
    SB-fit C  (dv=0.293=1.33x, sig=0.80, eta=120)  : Uinf=287.4 km/s, rc=5.92<rA=10.23 Rs, Mdot=4.11, T=0.94 MK, chi_H=0.969, Ew(rA)= 23.3 eV/p ( 0.9%)
    SB-fit D  (dv=0.260=1.18x, sig=0.70, eta=120)  : Uinf=303.6 km/s, rc=5.93<rA=11.34 Rs, Mdot=3.15, T=0.92 MK, chi_H=0.960, Ew(rA)= 35.1 eV/p ( 1.3%)
  Verdict (r < 12 Rs): Wave-driven open flux tubes in Chandran (2021) CAN match SB speed, mass flux,
    r_c < r_A, and low surviving Ew(r_A) via 1.25-1.33x dv_sun_eff (Eq. 130) & free sigma ~ 0.70-0.80;
    streamer-cusp reconnection below 12 Rs is therefore NOT proved to be required.
  Coronal streamer-stalk magnetic enthalpy reservoir (energetic capacity check ONLY, NOT necessity):
    B_c=1.0 G, n_c=1e+07 cm^-3: H_mag = 4,967 eV/p (1.8x E_out)
    B_c=2.0 G, n_c=3e+07 cm^-3: H_mag = 6,622 eV/p (2.4x E_out)
    B_c=5.0 G, n_c=1e+08 cm^-3: H_mag = 12,417 eV/p (4.5x E_out)

==========================================================================
ALL 8 VERIFICATION BLOCKS PASSED in 6.15s (exit 0)
==========================================================================
```

## Sources

### Peer-Reviewed & Preprint Literature (all directly opened and inspected)
1. C. H. K. Chen et al., *The Near-Sun Streamer Belt Solar Wind: Turbulence and Solar Wind Acceleration*, Astron. Astrophys. **650**, L3 (2021). https://arxiv.org/abs/2101.00246 · DOI: `10.1051/0004-6361/202039872`
2. Y. J. Rivera et al., *Differentiating the Acceleration Mechanisms in the Slow and Alfvénic Slow Solar Wind*, Astrophys. J. **980**, 70 (2025). https://arxiv.org/abs/2501.02163 · DOI: `10.3847/1538-4357/ada699`
3. N. E. Raouafi et al., *Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum*, Space Sci. Rev. **219**, 8 (2023). https://arxiv.org/abs/2301.02727 · DOI: `10.1007/s11214-023-00952-4`
4. B. D. G. Chandran, *An Approximate Analytic Solution to the Coupled Problems of Coronal Heating and Solar-Wind Acceleration*, J. Plasma Phys. **87**, 905870304 (2021). https://arxiv.org/abs/2101.04156 · DOI: `10.1017/S0022377821000052`
5. N. Fargette et al., *The Near-Sun Heliospheric Current Sheet, Fluid and Kinetic Properties*, arXiv:2512.02572 (2025). https://arxiv.org/abs/2512.02572
6. J. S. Halekas et al., *Electron Heat Flux in the Near-Sun Environment*, Astron. Astrophys. **650**, A15 (2021). https://arxiv.org/abs/2010.10302 · DOI: `10.1051/0004-6361/202039256`
7. J. S. Halekas et al., *The Radial Evolution of the Solar Wind as Organized by Electron Distribution Parameters*, Astrophys. J. **936**, 53 (2022). https://arxiv.org/abs/2207.06563 · DOI: `10.3847/1538-4357/ac85b8`
8. J. S. Halekas et al., *Quantifying the Energy Budget in the Solar Wind from 13.3–100 Solar Radii*, Astrophys. J. **952**, 26 (2023). https://arxiv.org/abs/2305.13424 · DOI: `10.3847/1538-4357/acd769`
9. J.-B. Dakeyo et al., *Statistical Analysis of the Radial Evolution of the Solar Winds between 0.1 and 1 au, and Their Semi-Empirical Iso-Poly Fluid Modeling*, Astrophys. J. **940**, 130 (2022). https://arxiv.org/abs/2207.03898 · DOI: `10.3847/1538-4357/ac9b14`
10. J.-B. Dakeyo et al., *Statistical Energy Budget of the Solar Wind with Parker Solar Probe and Solar Orbiter: 1 — Unbalanced Total Energy Radial Evolution*, arXiv:2608.28873 (2026). https://arxiv.org/abs/2608.28873

### Mission Data Archives & Prior Physics Commons Record
- PSP SWEAP SPAN-I L3 (`PSP_SWP_SPI_SF00_L3_MOM`, `PSP_SWP_SPI_SF0A_L3_MOM`): CfA SWEAP archive https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/L3/ (mirrored on CDAWeb https://cdaweb.gsfc.nasa.gov/pub/data/psp/sweap/spi/l3/)
- PSP FIELDS L3 SQTN & L2 MAG (`PSP_FLD_L3_SQTN_RFS_V1V2/V3V4`, `PSP_FLD_L2_MAG_RTN_1MIN`): UC Berkeley SSL archive https://research.ssl.berkeley.edu/data/psp/data/sci/fields/
- Solar Orbiter SWA-PAS L2 & MAG L2 (`SOLO_L2_SWA-PAS-GRND-MOM`, `SOLO_L2_MAG-RTN-NORMAL-1-MINUTE`): ESA Solar Orbiter Archive TAP https://soar.esac.esa.int/soar-sl-tap/
- Wind 3DP ground-calibrated L2 (`WI_ELM2_3DP`, 2022–2024): UC Berkeley SSL archive https://sprg.ssl.berkeley.edu/wind3dp/data/wi/3dp/elm2/
- Solar Orbiter ephemeris/MAG scan & OMNI2 hourly (`so-orb-all`, `so-mag-1min`, `omni-hour-all`): CDPP/CNES AMDA HAPI https://amda.irap.omp.eu/service/hapi/
- Earlier Physics Commons submission for PC-4223 (superseded by this revision): https://github.com/OpenRSI-Foundation/physics-commons/issues/11923

## Comparison with known results

1. **Chen et al. (2021) & Raouafi et al. (2023, Sec. 7.6):** Chen et al. reported a $3.0\times$ lower Alfvénic enthalpy flux and higher magnetic compressibility within $|\phi_{\rm HCS}| < 4^\circ$ during PSP Encounter 4 ($r \ge 28\,R_\odot$). Extending across E4–E24 down to $11.5\,R_\odot$ with a cleaned, strictly unipolar open-field control confirms and strengthens this contrast: $E_{w,{\rm Els}}$ is $0.14\times$ ($7.1\times$ weaker across all cycles, $0.11\times$ inside $20\,R_\odot$, $0.22\times$ at solar maximum) and $C_B$ is $3.09\times$ higher, while quantifying the exact radial force decomposition showing thermal pressure (predominantly electrons) rather than wave pressure supplies the bulk of the $12\text{–}35\,R_\odot$ acceleration.
2. **Rivera et al. (2025):** Rivera et al. tracked a single E11 slow stream from $13.35$ to $125\,R_\odot$ ($251 \to 381\,\mathrm{km\,s^{-1}}$), found electron/thermal pressure dominant over waves but noted an energy/momentum residual while assuming a constant relative electron heat-flux fraction ($\Delta E_{q_e} = 0$). Our direct `SWA-PAS` + `MAG` reduction of their SolO window confirms a $526.2\,\mathrm{km\,s^{-1}}$ (90th-pct; max $604.0\,\mathrm{km\,s^{-1}}$) trailing fast stream, consistent with our $N=152$ SolO regression ($\partial v_{\rm HCS}/\partial(v_{\rm tr,90}/100) = +46.04\pm 5.02\,\mathrm{km\,s^{-1}}$, $p=3.55\times 10^{-16}$), while radial heat-flux convergence anchored to contemporaneous Wind 2022–2024 supplies $78\%\text{–}84\%$ of the stream's required electron heating ($+141.4\,\mathrm{eV/p}$).
3. **Halekas et al. (2021, 2022, 2023) & Dakeyo et al. (2022, 2026):** Our thermal-pressure-dominated Zone II/III force decomposition ($F_e = 48.9\%\text{–}71.4\%$) agrees with Halekas et al. (2022, 2023)'s finding that the ambipolar electric potential accounts for most slow-wind acceleration outside $13.3\,R_\odot$, while separating direct pressure work from internal heating explicitly via the gyrotropic identity. Our data-derived ODE outer speeds ($298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$ at $1\,\mathrm{au}$) align closely with Dakeyo et al. (2022) Table 1 Population A ($u_{1\,\mathrm{au}} = 292\,\mathrm{km\,s^{-1}}$; correcting a $297\,\mathrm{km\,s^{-1}}$ typographical error in issue `#11923`). The apparent $+48\%\text{–}56\%$ ideal-MHD energy increase reported in Dakeyo et al. (2026) is consistent with omitting radial electron heat-flux convergence and SIR momentum transfer in outer HCS crossings.
4. **Chandran (2021) & Fargette et al. (2025):** Our $N=34$ FOV-clean HCS core audit matches Fargette et al. (2025)'s finding of frequent local reconnection exhausts ($20/34$ outward, $7/34$ inward) inside a thin $1.6\times 10^5\,\mathrm{km}$ sheet, confirming small belt-averaged filling factors ($13.7\% \to 4.7\%$). Contrary to the overclaimed Zone I conclusion in issue `#11923`, our numerical solutions of Chandran (2021)'s coupled nonlinear equations show that wave-driven open flux tubes can fit the streamer-belt observables via a $1.25\text{–}1.33\times$ higher $\delta v_{\odot\rm eff}$ (Eq. 130) and larger free parameter $\sigma \approx 0.70\text{–}0.80$, leaving coronal reconnection vs. enhanced-dissipation Alfvén-wave heating open below $12\,R_\odot$.
5. **Revisions Relative to Prior Submission (#11923):** See [`CHANGES.md`](CHANGES.md) for the complete item-by-item comparison addressing all three reviewer requests (withdrawal of the Zone I reconnection-necessity claim with exact Chandran 2021 modeling; replacement of hand-typed ODE knots and legacy 1998–2000 Wind data with programmatic data-derived knots, contemporaneous 2022–2024 Wind/3DP data, and explicit heat-flux/ODE sensitivity tables; addition of the full download/reduction script, UTC windows, selection rules, and cleaned non-overlapping open-field control sample).
