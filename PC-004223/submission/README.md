# PC-4223: Acceleration mechanism of low-turbulence streamer-belt slow solar wind near the heliospheric current sheet

## Result

We present a reproducible, multi-mission quantitative energy, momentum, and heating budget of the low-turbulence near-Sun streamer-belt slow solar wind near the heliospheric current sheet (HCS) from the corona ($1.05\,R_\odot$) through the inner heliosphere ($12\text{–}35\,R_\odot$) to $1\,\mathrm{au}$ ($215\,R_\odot$), built from 1,058 raw mission CDF files across Parker Solar Probe (PSP E4–E24, 2020–2025: $N=42$ FOV-clean streamer-belt intervals, $N=24$ cleaned strictly unipolar open-field control intervals, and $N=34$ non-CME HCS cores), Solar Orbiter (2021–2025: $N=152$ outer HCS crossings across $64\text{–}218\,R_\odot$, including $N=108$ isolated high-resolution wave intervals and the Rivera et al. 2025 E11 conjunction benchmark), and contemporaneous Solar Cycle 25 Wind/3DP ground-calibrated `WI_ELM2_3DP` electron heat-flux measurements ($N=60$ 1 au HCS crossings, 2022–2024).

Our primary quantitative findings are:

1. **Persistence and Magnitude of the Streamer-Belt Turbulence Deficit Down to $11.5\,R_\odot$:**
   - In radius-controlled log-linear ANCOVA comparing the $N=42$ FOV-clean streamer-belt (SB) intervals against the cleaned, non-overlapping, strictly unipolar ($\pm 12\,\mathrm{h}$ guard band, $\ge 12\,\mathrm{h}$ from all cataloged full/partial HCS crossings) $N=24$ open-field control across $10.9\text{–}49.6\,R_\odot$, the near-HCS streamer belt exhibits **$7.1\times$ weaker** Alfvénic wave energy flux ($E_{w,{\rm Els}}$ SB/Open $= 0.14\times$, $t=-7.53$, $p=2.34\times 10^{-10}$; identical $0.14\times$ for exact MHD $E_{w,{\rm Dak}}$ and perpendicular wave pressure $P_{w\perp}$), **$3.09\times$ higher** magnetic compressibility $C_B$ ($p=6.90\times 10^{-11}$), **$0.55\times$ lower** proton temperature anisotropy $T_{p\perp}/T_{p\parallel}$ ($p=3.27\times 10^{-8}$; at $r<20\,R_\odot$, SB median $=0.769$ with $70.4\%$ having $T_{p\perp}<T_{p\parallel}$, vs. Open median $=1.628$, Mann–Whitney $p=3.83\times 10^{-4}$), **$2.01\times$ higher** distance-normalized electron density $n_e r^2$ ($p=2.40\times 10^{-7}$), **$1.66\times$ higher** normalized mass flux $\dot{M}/(4\pi)$ ($p=3.57\times 10^{-6}$), and **$1.77\times$ higher** energy-flux-to-magnetic-flux invariant $\Pi_E = (n_p v_r E_{\rm tot})/|B_r|$ ($p=7.93\times 10^{-6}$), corresponding via Chandran (2021) Eq. (4.3)/(130) to a **$1.33\times$ larger** ANCOVA effective photospheric driving amplitude $\delta v_{\odot\rm eff}$ (sample median $0.251$ vs. $0.212\,\mathrm{km\,s^{-1}}$ for $m_{\rm eff}=1.08\,m_p$, or pure-proton $0.242$ vs. $0.205\,\mathrm{km\,s^{-1}}$).
   - Every contrast persists inside $r < 20\,R_\odot$ ($E_{w,{\rm Els}} = 0.11\times$, $p=8.35\times 10^{-10}$; $T_{p\perp}/T_{p\parallel} = 0.43\times$, $p=5.52\times 10^{-8}$), within Solar Cycle 25 maximum (2023–2025 only: $N_{\rm SB}=24, N_{\rm Open}=11$; $E_{w,{\rm Els}} = 0.22\times$, $p=2.11\times 10^{-4}$), and under a fixed $3600\,\mathrm{s}$ fluctuation scale ($E_{w,{\rm Els}} = 0.21\times$, $p=1.78\times 10^{-8}$). Streamer-belt core electrons cool faster with radius than open-field electrons ($T_e \propto r^{-0.761\pm 0.020}$ vs. $r^{-0.639\pm 0.037}$, $z=-2.91$).

2. **Radial Force and Heating Decomposition in the Inner and Outer Heliosphere ($12 \to 215\,R_\odot$):**
   - **Zone II ($12 \to 35\,R_\odot$, Non-Double-Counted Momentum & Heating Budget):** Across $N=42$ streamer-belt intervals under adaptive injection-scale averaging $\tau_{\rm inj}(r) = \max(360\,\mathrm{s}, 10^4\,\mathrm{s}\cdot r/215.032\,R_\odot)$, the fitted mechanical energy gain is $\Delta(E_k + E_g) = +352.7\,\mathrm{eV/p}$ ($\Delta E_k = +234.8$, $\Delta E_g = +117.9$; 5,000-draw bootstrap 95% CI $[+241.1, +518.5]\,\mathrm{eV/p}$). Thermal pressure forces dominate the outward work: electron ambipolar pressure provides $\mathcal{W}_e = +154.7\,\mathrm{eV/p}$ ($43.9\%$ of $\Delta(E_k+E_g)$; CI $[+147.1, +163.2]$; $+139.6\,\mathrm{eV/p}$ using observed $d\ln n_e/d\ln r$), gyrotropic proton pressure provides $\mathcal{W}_{p,{\rm gyro}} = +96.9\,\mathrm{eV/p}$ ($27.5\%$; parallel gradient $+131.0$ minus magnetic mirror drag $-34.1$ from $T_{p\parallel}>T_{p\perp}$), alpha thermal pressure provides $\mathcal{W}_\alpha = +12.9\,\mathrm{eV/p}$ ($3.7\%$), and direct perpendicular wave pressure $P_{w\perp} = \langle\delta B_\perp^2\rangle/(2\mu_0)$ provides only $\mathcal{W}_w^{\rm mech} = +21.1\,\mathrm{eV/p}$ ($6.0\%$; CI $[+14.7, +29.0]$; $+38.8\,\mathrm{eV/p} = 11.0\%$ under a fixed $3600\,\mathrm{s}$ window). Total non-double-counted gyrotropic thermal + direct wave momentum closure is **$80.9\%$** (95% CI $[57.0\%, 116.9\%]$; isotropic $86.6\%$) for `ALL-42`, and **$96.2\%$** (95% CI $[67.8\%, 133.7\%]$; isotropic $104.0\%$) for the `Clean-39` slow-wind subset ($v_r < 350\,\mathrm{km\,s^{-1}}$, $\Delta(E_k+E_g) = +286.4\,\mathrm{eV/p}$, $\mathcal{W}_e = +151.6\,\mathrm{eV/p} = 52.9\%$). Compressible fluctuation energy flux (magnetic plus parallel acoustic velocity) is negligible everywhere ($E_w^{\rm (comp)} = 1.0 \to 0.6\,\mathrm{eV/p}$ at $\tau_{\rm inj}$; $4.2 \to 1.5\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$; $0.20\,\mathrm{eV/p}$ at Solar Orbiter).
   - **Ion and Electron Heating Budgets (Input-Dependent Heat-Flux Estimates):** Spitzer–Härm Coulomb electron-to-proton transfer is negligible ($\mathcal{Q}_{ep} = +0.26\,\mathrm{eV/p}$, $\Delta A_c = 0.0281$). Turbulent wave dissipation $\mathcal{Q}_w = -\Delta E_{w,{\rm Els}} - \mathcal{W}_w^{\rm mech} = +28.6\,\mathrm{eV/p}$ ($+35.1\,\mathrm{eV/p}$ in `Clean-39`; $+57.2\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$) supplies a major share of the required ion heating $\mathcal{Q}_p + \mathcal{Q}_\alpha = +63.4\,\mathrm{eV/p}$ (`Clean-39`: $+40.2\,\mathrm{eV/p}$), with 95% bootstrap CIs on the ion heating residual spanning zero (`ALL-42`: $[-15.4, +99.7]\,\mathrm{eV/p}$; `Clean-39`: $[-29.5, +50.4]\,\mathrm{eV/p}$). Because direct PSP SPAN-E electron heat-flux moments are not published in public L3 archives, electron heating closure against $\mathcal{Q}_{{\rm req},e} = +58.5\,\mathrm{eV/p}$ (`Clean-39`: $+54.7\,\mathrm{eV/p}$) is strictly an **input-dependent estimate**: joining the external Rivera et al. (2025) single slow-stream anchor ($122.4 \pm 40.5\,\mathrm{eV/e}$ at $13.35\,R_\odot$) to contemporaneous 2022–2024 Wind/3DP 1 au HCS medians yields $-\Delta E_{q_e} = +87.8\,\mathrm{eV/p}$ ($150\%$, propagated range $+39.3\text{ to }+137.0\,\mathrm{eV/p} = 67\%\text{–}234\%$) using parallel $E_{q_e,\parallel} = 9.58\,\mathrm{eV/e}$ and $+104.0\,\mathrm{eV/p}$ ($178\%$, range $92\%\text{–}274\%$) using radially projected $E_{q_e,r} = 4.52\,\mathrm{eV/e}$; sample-intrinsic models evaluated directly on our PSP sample's $(n_e, T_e, v_r, \beta_e, \cos\theta_{Br})$ span $+54.8\,\mathrm{eV/p}$ ($94\%$ at strongly suppressed $q_e/Q_0 = 0.03$) to $+148.1\,\mathrm{eV/p}$ ($253\%$ at Halekas et al. 2021's PSP E4 DOY 31 value $q_e/Q_0 = 0.081$) and $+101.6\text{ to }+270.9\,\mathrm{eV/p}$ ($174\%\text{–}463\%$) under smooth whistler-fan regulation $q_e/Q_0 = q_{\max}/(1+\beta_e)$.
   - **Zone III ($35 \to 215\,R_\odot$, Data-Derived ODE Sensitivity & SIR Separation):** Integrating the mass-conserving ($n u r^2 = \mathrm{const}$) multi-fluid gyrotropic + wave-pressure ODE with **all radial knots derived programmatically from the reduced PSP, strictly isolated SolO ($v_{\rm tr,48}\le 380\,\mathrm{km\,s^{-1}}$), and contemporaneous 2022–2024 Wind datasets** (zero hand-typed knots) yields input-dependent outer-wind speed estimates of $u(35\,R_\odot) = 276.3\,\mathrm{km\,s^{-1}}$ (`Clean-39`: $274.5$), $u(75\,R_\odot) = 301.7$ ($296.4$), $u(130\,R_\odot) = 308.7$ ($303.5$), and $u(215\,R_\odot) = 314.0\,\mathrm{km\,s^{-1}}$ ($308.9$), spanning **$298.8\text{–}322.7\,\mathrm{km\,s^{-1}}$ at $1\,\mathrm{au}$** across our 14-case sensitivity matrix (varying `ALL-42`/`Clean-39`, Wind $T_e$ IQR $9.40\text{–}13.28\,\mathrm{eV}$, outer proton anisotropy relaxation/constancy/isotropy, outer $T_\alpha/T_p$, and zero-wave to $100\%\,dE_w$ forcing). Local outward radial force shares remain thermal-pressure-dominated throughout ($F_e = 48.9\%\text{–}71.4\%$, $F_{p,{\rm gyro}} = 24.1\%\text{–}43.2\%$, $F_\alpha = 2.4\%\text{–}5.7\%$, direct $F_{w\perp} = 11.9\%$ at $12\,R_\odot$ falling to $2.1\%\text{–}2.8\%$ beyond $35\,R_\odot$). Across $N=152$ Solar Orbiter outer HCS crossings ($64\text{–}218\,R_\odot$), multiple regression shows strong stream-interaction-region (SIR) acceleration from trailing faster streams ($\partial v_{\rm HCS}/\partial(v_{\rm tr,90}/100) = +46.04 \pm 5.02\,\mathrm{km\,s^{-1}}$, $t=+9.17$, $p=3.55\times 10^{-16}$), elevating SIR-associated HCS crossings ($v_{\rm tr,48}>450\,\mathrm{km\,s^{-1}}$, $N=44$) to $473.3\,\mathrm{km\,s^{-1}}$ ($T_p=11.5\,\mathrm{eV}$) at $\sim 189\,R_\odot$ versus $347.7\,\mathrm{km\,s^{-1}}$ ($T_p=4.6\,\mathrm{eV}$) for strictly isolated crossings ($N=69$). Direct `SWA-PAS` + `MAG` reduction confirms Rivera et al. (2025)'s E11 SolO slow stream ($381.2 \pm 7.8\,\mathrm{km\,s^{-1}}$ at $125\,R_\odot$) precedes a $526.2\,\mathrm{km\,s^{-1}}$ (90th-pct; max $604.0\,\mathrm{km\,s^{-1}}$) trailing fast stream, while radial heat-flux decay anchored to Wind 2022–2024 supplies $78\%\text{–}84\%$ ($+110.9\text{ to }+118.3\,\mathrm{eV/p}$) of its required electron heating ($+141.4\,\mathrm{eV/p}$) relative to Rivera et al. (2025)'s constant-fraction ($\Delta E_{q_e} = 0$) assumption.

3. **Test of Whether Intermittent Streamer Reconnection Is Required (Two-Zone Assessment):**
   - **Heliosphere ($r \ge 12\,R_\odot$) — Budget does not demonstrate a need for belt-wide reconnection:** Direct reduction of $N=34$ FOV-clean non-CME Fargette et al. (2025) HCS cores confirms intense local reconnection exhausts in outward jets ($N=20$: median $\Delta v = +94.2\,\mathrm{km\,s^{-1}}$, $|\Delta v_{\rm pk}|/V_A = 0.91$, lab-frame $\Delta E_k = +317.0\,\mathrm{eV/p}$, wind-frame $\frac{1}{2}m_{\rm eff}(\Delta v)^2 = +50.7\,\mathrm{eV/p}$, proton heating $\Delta H_p = +67.4\,\mathrm{eV/p}$ with isotropization $T_{p\perp}/T_{p\parallel}: 0.63 \to 0.87$, weak electron heating $\Delta H_e = +3.8\,\mathrm{eV/p}$, annihilated magnetic enthalpy $\Delta H_{\rm mag} = +169.5\,\mathrm{eV/p}$, pressure balance $P_{\rm tot,c}/P_{\rm tot,f} = 1.064$). However, a median HCS thickness of $1.6\times 10^5\,\mathrm{km}$ (Fargette et al. 2025) fills only $13.7\%$ of the $\pm 4^\circ$ streamer belt at $12\,R_\odot$ and $4.7\%$ at $35\,R_\odot$, limiting the mass-weighted outward belt-averaged magnetic conversion to $+21.7 \to +7.5\,\mathrm{eV/p}$. Combined with $80.9\%$ (95% CI $[57.0\%, 116.9\%]$; `Clean-39` $96.2\%$, $[67.8\%, 133.7\%]$) thermal + direct wave momentum closure, the $r \ge 12\,R_\odot$ radial budget **does not demonstrate a need** for belt-wide reconnection.
   - **Corona ($1.05 \to 12\,R_\odot$) — Non-thermal energization is required, and reconnection is NOT shown to be required (multi-observable Chandran 2021 audit):** Lifting the measured $12\,R_\odot$ streamer-belt flux requires $E_{\rm out}(12\,R_\odot) = 2599.9\,\mathrm{eV/p}$ excluding $E_{q_e}$ ($2651.9\text{–}2756.0\,\mathrm{eV/p}$ and $F_\odot = 63.7\text{–}66.2\,\mathrm{W\,m^{-2}}$ for $E_{q_e}(12\,R_\odot) = 50\text{–}150\,\mathrm{eV/e}$). Pure coronal enthalpy plus Spitzer–Härm conduction leaves a $73.1\%\text{–}81.3\%$ ($2003.7\text{–}2228.1\,\mathrm{eV/p}$) non-thermal energization deficit for $T_0 = 1.1\text{–}1.5\,\mathrm{MK}$ and $f_{\rm exp}=10$ ($49.9\%\text{–}73.5\%$ at $f_{\rm exp}=1$), showing that non-thermal coronal heating/acceleration is required — **not** that reconnection specifically is required. Evaluating Chandran (2021)'s coupled nonlinear reflection-driven Alfvén-wave open-flux-tube model (exact $\psi = (R_\odot/r_b)^2 = 0.9901$, measured $|B_r|(r/1\,\mathrm{au})^2 = 2.26\,\mathrm{nT}$, and Appendix A super-Alfvénic profiles) directly against measured streamer-belt speed, proton density, and surviving wave energy reveals a sharper two-part picture:
     1. *Simultaneous point-matching at $r_A$ and $12\,R_\odot$:* Whereas high-$\delta v_{\odot\rm eff}$/high-$\sigma$ trial solutions ($\delta v_{\odot\rm eff} = 0.260\text{–}0.293\,\mathrm{km\,s^{-1}}, \sigma = 0.70\text{–}0.80$) overshoot measured proton density at $r_A = 10.2\text{–}11.3\,R_\odot$ ($n_A = 7{,}320\text{–}12{,}507$ vs. $5{,}416\text{–}6{,}670\,\mathrm{cm^{-3}}$) and undershoot wave energy ($E_w(r_A) = 23.3\text{–}35.1$ vs. $61.4\text{–}79.4\,\mathrm{eV/p}$ at $\tau_{\rm inj}$ or $118.9\text{–}153.2\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$), solutions near the measured pure-proton driving scale ($\delta v_{\odot\rm eff} = 0.230\text{–}0.240\,\mathrm{km\,s^{-1}}$, vs. sample median $0.242\,\mathrm{km\,s^{-1}}$) **do** simultaneously match bulk speed, proton density, and surviving wave energy at $r_A \approx 12.1\text{–}12.6\,R_\odot$ and $12\,R_\odot$ to within $\le 5\%$: for `ALL-42` $\tau_{\rm inj}$, $(\delta v_{\odot\rm eff}, \sigma, \eta_b) = (0.235\,\mathrm{km\,s^{-1}}, 0.625, 100)$ yields $U_\infty = 319.6\,\mathrm{km\,s^{-1}}$, $r_c = 5.90 < r_A = 12.41\,R_\odot$, $U_A = 219.1$ vs. $217.4\,\mathrm{km\,s^{-1}}$, $n_A = 4{,}565$ vs. $4{,}527\,\mathrm{cm^{-3}}$ ($1.01\times$), and $E_w(r_A) = 50.4$ vs. $49.3\,\mathrm{eV/p}$ ($1.02\times$; at $12\,R_\odot$: $n = 4{,}966$ vs. $4{,}838\,\mathrm{cm^{-3}}$, $E_w = 51.9$ vs. $53.5\,\mathrm{eV/p}$); for `ALL-42` $3600\,\mathrm{s}$, $(0.235, 0.500, 150)$ (using Chandran's fiducial $\sigma = 0.50$) yields $U_\infty = 332.0\,\mathrm{km\,s^{-1}}$, $r_A = 12.25\,R_\odot$, $n_A = 4{,}607$ vs. $4{,}640\,\mathrm{cm^{-3}}$ ($0.99\times$), and $E_w(r_A) = 96.6$ vs. $98.4\,\mathrm{eV/p}$ ($0.98\times$). Paired with matched `Open-24` solutions ($\delta v_{\odot\rm eff} = 0.195\,\mathrm{km\,s^{-1}}, \sigma = 0.35\text{–}0.40, \eta_b = 40\text{–}50$; $\delta v_{\odot\rm eff}$ ratio $1.21\times$), these reproduce the $12\,R_\odot$ belt/open contrast ($n$: $1.94\text{–}1.96\times$ vs. observed $2.20\times$; $E_w$: $0.22\times$ vs. $0.17\times$ at $\tau_{\rm inj}$ and $0.32\times$ vs. $0.24\times$ at $3600\,\mathrm{s}$).
     2. *Radial-profile limitations ($12 \to 35\,R_\odot$):* An exhaustive 5,164-solution 3D scan ($\delta v_{\odot\rm eff} \in [0.18, 0.30]\,\mathrm{km\,s^{-1}}$, $\sigma \in [0.30, 0.85]$, $\eta_b \in [20, 500]$) demonstrates that **no** Chandran (2021) solution reproduces the full $12 \to 35\,R_\odot$ radial profiles: Appendix A's super-Alfvénic closure always gives a shallower wave-energy decay ($b_{E_w} \in [-1.837, -1.421]$ vs. measured $-2.462$ at $\tau_{\rm inj}$ and $-2.439$ at $3600\,\mathrm{s}$, overpredicting $E_w(35\,R_\odot)$ by $1.71\text{–}2.84\times$ or $1.66\text{–}2.54\times$), steeper spherical density decay ($b_n \in [-2.411, -2.162]$ vs. OLS $-2.001$), and colder $35\,R_\odot$ temperatures ($0.19\text{–}0.27\,\mathrm{MK}$ vs. measured $T_e = 0.34, T_p = 0.35\,\mathrm{MK}$, reflecting the omission of super-Alfvénic electron heat flux $q_r$); nor does the 1-fluid model capture $T_e \ne T_p$, proton parallel anisotropy ($T_{p\perp}/T_{p\parallel} < 1$), or $3.09\times$ higher $C_B$.
     - Accordingly, while Chandran (2021)'s simplified 1-fluid analytic model does not reproduce the full $12\text{–}35\,R_\odot$ radial wave-energy, density, and temperature profiles, static wave-driven open flux tubes can match the $r_A$/$12\,R_\odot$ speed, proton density, and surviving wave-energy levels (with window-dependent free $\sigma \approx 0.50\text{–}0.625$). Thus **intermittent streamer-cusp reconnection below $12\,R_\odot$ is not shown to be required** by the present in-situ profiles (coronal magnetic enthalpy $4{,}967\text{–}12{,}417\,\mathrm{eV/p}$ serves only as an energetic viability check, not evidence of necessity).

## Claim

partial result

## Which open part

This result addresses the open problem posed by Chen et al. (2021, Sec. 4), surveyed in Raouafi et al. (2023, Sec. 7.6), and restated as open in Rivera et al. (2025, Sec. 7): identifying what supplies the heating and acceleration of low-turbulence streamer-belt slow solar wind near the HCS from the corona through the inner heliosphere, quantifying the radial contributions of thermal pressure forces versus wave/turbulent energy deposition, and testing whether intermittent streamer reconnection is required by the observed speed, density, and temperature profiles.

It is classified as a **partial result** because two specific physical pieces remain open to direct future measurement:
1. **Direct sample-level near-Sun electron heat-flux moments:** Public PSP SWEAP SPAN-E L3 archives (`PSP_SWP_SPE_SF0_L3_PAD`) publish pitch-angle spectrograms rather than calibrated electron heat-flux vector moments; thus Zone II electron heating closure by heat-flux convergence is bounded here via input-dependent sensitivity models (anchored to external PSP measurements and contemporaneous 2022–2024 Wind/3DP `WI_ELM2_3DP` 1 au HCS moments) rather than measured directly on every interval of our $N=42$ sample.
2. **Coronal heating and acceleration below $12\,R_\odot$:** Although the present $r \ge 11.5\,R_\odot$ speed, density, temperature, and wave profiles **do not show that intermittent streamer-cusp reconnection is required** below $12\,R_\odot$ (since Chandran 2021 wave-driven open-flux-tube solutions can simultaneously match the $r_A$/$12\,R_\odot$ speed, proton density, and surviving wave energy with window-dependent free $\sigma$), Chandran (2021)'s 1-fluid analytic model does not reproduce the steeper $12\text{–}35\,R_\odot$ radial wave-energy decay, two-fluid temperature profile, or kinetic/compressive diagnostics. Determining the actual coronal partition between enhanced-dissipation wave heating on open flux tubes and intermittent streamer-cusp reconnection inside $1.05\text{–}12\,R_\odot$ therefore remains open to direct sub-Alfvénic ($r \lesssim 10\,R_\odot$) wave-dissipation, composition/charge-state, and intermittent-outflow diagnostics coupled with multi-fluid/kinetic-MHD modeling.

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

### 5. Zone I ($1.05 \to 12\,R_\odot$) & Exact Multi-Observable Chandran (2021) Audit

At $12\,R_\odot$, the measured streamer-belt energy flux per proton excluding unmeasured $E_{q_e}$ is $E_{\rm base}(12\,R_\odot) = 2599.9\,\mathrm{eV/p}$ ($E_k=261.1$, $E_g=1971.6$, $H_e=172.6$, $H_p=127.4$, $H_\alpha=13.7$, $E_w=53.5$), giving $E_{\rm out}(12\,R_\odot) = 2599.9\text{–}2756.0\,\mathrm{eV/p}$ ($F_\odot = 62.5\text{–}66.2\,\mathrm{W\,m^{-2}}$) across $E_{q_e}(12\,R_\odot) = 0\text{–}150\,\mathrm{eV/e}$. Coronal enthalpy plus maximum Spitzer–Härm conduction leaves a $73.1\%\text{–}81.3\%$ ($f_{\rm exp}=10$) or $49.9\%\text{–}73.5\%$ ($f_{\rm exp}=1$) deficit for $T_0=1.1\text{–}1.5\,\mathrm{MK}$, demonstrating that **non-thermal coronal energization is required**.

To compare Chandran (2021)'s reflection-driven Alfvén-wave open-flux-tube model quantitatively against ALL measured streamer-belt observables—not only speed and the belt/open ratio—we solve Chandran (2021)'s exact coupled nonlinear equations (`arXiv:2101.04156` / JPP **87**, 905870304): Eqs. (3.4) [$\psi = (R_\odot/r_b)^2 = 0.9901$], (3.67) [`eq:IEbal`], (3.82) [`eq:lambertqb`], (3.94) [`eq:crit_point_cond`], (3.97) [`eq:Bernoulli2`], (A.1)/(A.3) [`eq:rA1`/`eq:rA3`], and (A.13) [`eq:Uinfty`], together with the full radial profiles $U(r), n(r), E_w(r), T(r)$ from Eq. (3.95) for $r_c < r < r_A$ and Appendix A Eqs. (A.4)–(A.9) for $r \ge r_A$ (evaluating the $\gamma=5/3$ heating integral $\int_y^1 t^{-1/3}/(1+t)\,dt$ via its exact closed-form antiderivative $F(u) = -\ln(1+u) + \frac{1}{2}\ln(u^2-u+1) + \sqrt{3}\arctan((2u-1)/\sqrt{3})$ at $u=t^{1/3}$). Against Chandran (2021) Sec. 4.4 fiducial E1 ($\delta v_{\odot\rm eff}=0.22\,\mathrm{km\,s^{-1}}$, $\sigma=0.50$, $\eta_b=100$, $|B_r|(1\,\mathrm{au})=2.2\,\mathrm{nT}$), the exact $\psi=0.9901$ solver yields $U_\infty = 341.8\,\mathrm{km\,s^{-1}}$ ($\psi=1.0$: $343.1\,\mathrm{km\,s^{-1}}$), $r_c = 5.75\,R_\odot$, $r_A = 12.93\,R_\odot$, $n_A = 3{,}265\,\mathrm{cm^{-3}}$, $E_w(r_A) = 99.0\,\mathrm{eV/p}$, and $T = 0.89\,\mathrm{MK}$. Note that Chandran (2021) models a single-fluid ($T_e=T_p=T$, $q_r(r>r_A)=0$), pure-proton ($m_p$, $n=n_p$, $z_- \ll z_+$) plasma, whereas PSP $E_{w,{\rm Els}}$ uses $m_{\rm eff} = 1.08\,m_p$ ($8\%$ convention offset) and $n_p = n_e/1.0406$.

**1. Audit of Round-1 Trial Solutions & Physical Origin of the Density/Wave Mismatch:**
In Chandran (2021) Eq. (3.13) (`eq:Mdot2`), $\dot{M} = \bar{B} R_\odot^2\sqrt{4\pi\rho_A} \implies n_A = \dot{M}^2/(4\pi m_p R_\odot^4\bar{B}^2) \propto \delta v_{\odot\rm eff}^4$ (since $\dot{M} \approx P_{\rm AWb}/v_{\rm esc}^2 \propto \delta v_{\odot\rm eff}^2 \bar{B}$). Scaling Chandran's Ulysses fiducial $0.22\,\mathrm{km\,s^{-1}}$ upward by $1.18\text{–}1.33\times$ to $\delta v_{\odot\rm eff} = 0.260\text{–}0.293\,\mathrm{km\,s^{-1}}$ with $\sigma = 0.70\text{–}0.80, \eta_b = 100\text{–}120$ (Round-1 `R1 SB-A..D`, $\psi=1.0$, $|B_r|(r/1\,\mathrm{au})^2 = 2.26\,\mathrm{nT}$) overshoots our sample's measured pure-proton $\delta v_{\odot\rm eff}$ median ($0.242\,\mathrm{km\,s^{-1}}$; $m_{\rm eff}$ median $0.251\,\mathrm{km\,s^{-1}}$), pulling $r_A$ down to $10.22\text{–}11.34\,R_\odot$ (vs. empirical fitted $r_A = 13.34\,R_\odot$ for `ALL-42`, $13.71\,R_\odot$ for `Clean-39`) and inflating $n_A$ to **$7{,}320\text{–}12{,}507\,\mathrm{cm^{-3}}$** vs. measured `ALL-42` $n_p(r_A) = 5{,}416\text{–}6{,}670\,\mathrm{cm^{-3}}$ ($1.35\text{–}1.88\times$ too high), while over-damping the waves to **$E_w(r_A) = 23.3\text{–}35.1\,\mathrm{eV/p}$** vs. measured `ALL-42` $61.4\text{–}79.4\,\mathrm{eV/p}$ ($\tau_{\rm inj}$, $0.29\text{–}0.57\times$) or $118.9\text{–}153.2\,\mathrm{eV/p}$ ($3600\,\mathrm{s}$, $0.15\text{–}0.30\times$).

**2. Joint Multi-Observable Solutions at $r_A$ and $12\,R_\odot$ (Including Reviewer Benchmark):**
Evaluating the solver at our measured pure-proton driving range ($\delta v_{\odot\rm eff} = 0.230\text{–}0.240\,\mathrm{km\,s^{-1}}$ for SB; $0.195\,\mathrm{km\,s^{-1}}$ for `Open-24`, vs. empirical pure-$m_p$ median $0.205\,\mathrm{km\,s^{-1}}$; ratio $1.21\times$) yields exact self-consistent ($r_c < r_A$) solutions matching $U$, $n_p$, and $E_w$ simultaneously at $r_A$ and $12\,R_\odot$ (exact $\psi = 0.9901$, except `Rev Bench p1` at $\psi=1.0$):

| Model $(\delta v_{\odot\rm eff}, \sigma, \eta_b)$ | $U_\infty$ $[\mathrm{km/s}]$ | $r_c < r_A$ $[R_\odot]$ | $U(r_A)$ / obs | $n(r_A)$ / obs $n_p$ $[\mathrm{cm^{-3}}]$ | $E_w(r_A)$ / obs ($\tau_{\rm inj}$; $3600\,\mathrm{s}$) $[\mathrm{eV/p}]$ | $12 \to 35\,R_\odot$: $n$ $(b_n)$; $E_w$ $(b_{E_w})$; $T$ $[\mathrm{MK}]$ |
|---|---:|---:|---:|---:|---:|---|
| `R1 SB-A..D` $(0.260\text{–}0.293, 0.70\text{–}0.80, 100\text{–}120)$ [$\psi=1$] | $287\text{–}304$ | $5.84\text{–}5.93 < 10.22\text{–}11.34$ | $195\text{–}207$ / $205\text{–}212$ | $7{,}320\text{–}12{,}507$ / $5{,}416\text{–}6{,}670$ ($1.35\text{–}1.88\times$) | $23.3\text{–}35.1$ / $61.4\text{–}79.4$; $118.9\text{–}153.2$ | $6034\text{–}7556 \to 539\text{–}734$ ($-2.2$); $16\text{–}31 \to 2.5\text{–}4.5$ ($-1.77$); $0.68\text{–}0.82 \to 0.15\text{–}0.18$ |
| `Rev Bench p1` $(0.260, 0.50, 100)$ [$\psi=1$] | $332.8$ | $5.58 < 11.21$ | $221.6$ / $210.9$ | $6{,}700$ / $5{,}546$ ($1.21\times$) | $110.3$ / $63.3$ ($1.74\times$); $122.4$ ($0.90\times$) | $5423 \to 480$ ($-2.27$); $95.0 \to 13.9$ ($-1.80$); $0.82 \to 0.22$ |
| `Rev Bench` $(0.260, 0.50, 100)$ [$\psi=0.9901$] | $331.5$ | $5.60 < 11.20$ | $220.5$ / $210.8$ | $6{,}781$ / $5{,}553$ ($1.22\times$) | $110.1$ / $63.4$ ($1.74\times$); $122.5$ ($0.90\times$) | $5478 \to 484$ ($-2.27$); $94.7 \to 13.8$ ($-1.80$); $0.81 \to 0.22$ |
| **`SB-tau A`** $(0.235, 0.625, 100)$ | $319.6$ | $5.90 < 12.41$ | $219.1$ / $217.4$ | $4{,}565$ / $4{,}527$ ($1.01\times$) | $50.4$ / **$49.3$ ($1.02\times$)**; $95.5$ ($0.53\times$) | $4966 \to 410$ ($-2.33$); $51.9 \to 7.7$ ($-1.78$); $0.91 \to 0.22$ |
| **`SB-tau B`** $(0.230, 0.625, 150)$ | $315.4$ | $6.02 < 12.60$ | $216.4$ / $218.4$ | $4{,}393$ / $4{,}385$ ($1.00\times$) | $46.0$ / **$47.4$ ($0.97\times$)**; $91.9$ ($0.50\times$) | $4978 \to 408$ ($-2.34$); $48.0 \to 7.2$ ($-1.77$); $0.90 \to 0.21$ |
| **`Cln39-tau`** $(0.230, 0.600, 200)$ | $313.9$ | $6.07 < 12.57$ | $214.6$ / $215.4$ | $4{,}511$ / $4{,}466$ ($1.01\times$) | $50.6$ / **$51.5$ ($0.98\times$)**; $97.8$ ($0.52\times$) | $5079 \to 416$ ($-2.34$); $52.7 \to 7.9$ ($-1.77$); $0.89 \to 0.21$ |
| **`SB-3600 A`** $(0.235, 0.500, 150)$ | $332.0$ | $5.80 < 12.25$ | $223.6$ / $216.6$ | $4{,}607$ / $4{,}640$ ($0.99\times$) | $96.6$ / $50.8$ ($1.90\times$); **$98.4$ ($0.98\times$)** | $4858 \to 401$ ($-2.33$); $98.3 \to 14.4$ ($-1.79$); $0.88 \to 0.23$ |
| **`SB-3600 B`** $(0.240, 0.500, 100)$ | $337.3$ | $5.67 < 12.06$ | $226.8$ / $215.5$ | $4{,}775$ / $4{,}792$ ($1.00\times$) | $104.5$ / $52.9$ ($1.98\times$); **$102.4$ ($1.02\times$)** | $4833 \to 402$ ($-2.32$); $104.9 \to 15.1$ ($-1.81$); $0.90 \to 0.24$ |
| `SB-WS` Eq. (4.9) $(0.240, 0.472, 500)$ | $318.4$ | $6.04 < 12.01$ | $211.9$ / $215.3$ | $5{,}562$ / $4{,}832$ ($1.15\times$) | $97.6$ / $53.4$ ($1.83\times$); $103.4$ ($0.94\times$) | $5570 \to 459$ ($-2.33$); $97.7 \to 13.9$ ($-1.82$); $0.84 \to 0.22$ |
| `Open-tau` $(0.195, 0.400, 40)$ [$B_{\rm 1au}=2.38$] | $402.3$ | $5.38 < 15.21$ | $274.6$ / $292.5$ | $1{,}421$ / $1{,}421$ ($1.00\times$) | $197.5$ / **$193.5$ ($1.02\times$)**; $256.4$ | $2564 \to 203$ ($-2.37$); $234.2 \to 44.6$ ($-1.55$); $0.89 \to 0.39$ |
| `Open-3600` $(0.195, 0.350, 50)$ [$B_{\rm 1au}=2.38$] | $419.9$ | $5.28 < 14.99$ | $282.4$ / $291.8$ | $1{,}424$ / $1{,}460$ ($0.98\times$) | $260.1$ / $199.6$; **$264.8$ ($0.98\times$)** | $2480 \to 196$ ($-2.37$); $303.0 \to 57.1$ ($-1.56$); $0.87 \to 0.42$ |
| *Observed `ALL-42` SB ($12 \to 35\,R_\odot$)* | *ODE $314.0$* | *$r_{A,\rm fit}=13.34$* | — | — | — | *$4838 \to 568$ ($-2.00$); $\tau_{\rm inj}$ $53.5 \to 3.8$ ($-2.46$), $3600\,\mathrm{s}$ $103.6 \to 7.6$ ($-2.44$); $T_e=0.77 \to 0.34, T_p=0.58 \to 0.35$* |

**3. Exhaustive 5,164-Solution 3D Scan & Radial-Profile Mismatches ($12 \to 35\,R_\odot$):**
Scanning $\delta v_{\odot\rm eff} \in [0.18, 0.30]\,\mathrm{km\,s^{-1}}$ (25 steps), $\sigma \in [0.30, 0.85]$ (23 steps), and $\eta_b \in [20, 500]$ (9 values) yields $N = 5{,}164$ valid ($r_c < r_A$) solutions and establishes four systematic limitations of Chandran (2021)'s analytic model across $12 \to 35\,R_\odot$:
1. *Wave-energy decay slope:* Across ALL 5,164 solutions, $b_{E_w} \in [-1.837, -1.421]$ ($[-1.825, -1.601]$ for the $2{,}015$ slow density-matched solutions with $U_\infty \in [270, 360]\,\mathrm{km\,s^{-1}}$ and $n(12\,R_\odot)$ within $\pm 25\%$ of $4{,}838\,\mathrm{cm^{-3}}$), far shallower than measured PSP SB $E_{w,{\rm Els}} \propto r^{-2.462}$ ($\tau_{\rm inj}$) and $r^{-2.439}$ ($3600\,\mathrm{s}$; `Clean-39`: $r^{-2.964}, r^{-2.840}$). Consequently, every solution matching $n(12\,R_\odot)$ ($\pm 25\%$) and $E_w(12\,R_\odot)$ ($\pm 15\%$) overpredicts $E_w(35\,R_\odot)$: $6.55\text{–}10.88\,\mathrm{eV/p}$ ($1.71\text{–}2.84\times$ observed $3.8\,\mathrm{eV/p}$, $N=244$, $\sigma \in [0.550, 0.700]$) for $\tau_{\rm inj}$, and $12.64\text{–}19.29\,\mathrm{eV/p}$ ($1.66\text{–}2.54\times$ observed $7.6\,\mathrm{eV/p}$, $N=264$, $\sigma \in [0.425, 0.575]$) for $3600\,\mathrm{s}$.
2. *Temperature cooling without super-Alfvénic heat flux:* Because Appendix A sets $q_r = 0$ for $r > r_A$, all matched solutions cool to $T(35\,R_\odot) = 0.19\text{–}0.27\,\mathrm{MK}$ ($16\text{–}23\,\mathrm{eV}$), systematically colder than observed $T_e = 0.34\,\mathrm{MK}$ ($29.4\,\mathrm{eV}$) and $T_p = 0.35\,\mathrm{MK}$ ($30.6\,\mathrm{eV}$), consistent with our Zone II finding that electron heat-flux convergence is required to sustain the shallow $T_e(r)$ profile.
3. *Density slope & window-dependent free $\sigma$:* Exact spherical continuity gives $b_n \in [-2.411, -2.162]$ vs. cross-interval OLS $r^{-2.001}$, and matching $E_w(r_A)$ requires window-dependent $\sigma$ ($\sim 0.60\text{–}0.625$ for $\tau_{\rm inj}$, slightly above Chandran's Sec. 4 numerical examples $0.1\text{–}0.5$, vs. fiducial $\sigma \approx 0.50$ for $3600\,\mathrm{s}$).
4. *Missing kinetic/compressive physics:* The 1-fluid $z_- \ll z_+$ model does not address $T_e \ne T_p$, proton parallel anisotropy ($T_{p\perp}/T_{p\parallel} = 0.769 < 1$ inside $20\,R_\odot$), or $3.09\times$ elevated $C_B$.

Because wave-driven open flux tubes in Chandran (2021) can match $(U, n_p, E_w)$ at $r_A$/$12\,R_\odot$ and the $12\,R_\odot$ belt/open contrast, **intermittent streamer-cusp reconnection below $12\,R_\odot$ is not shown to be required** by the present in-situ data—yet because Chandran (2021)'s 1-fluid model does not reproduce the full $12\text{–}35\,R_\odot$ radial wave-energy, density, and temperature profiles, we make no claim of full-profile reproduction or observational degeneracy with reconnection. The coronal magnetic enthalpy reservoir ($H_{\rm mag} = B_c^2/(\mu_0 n_c) = 4{,}967\text{–}12{,}417\,\mathrm{eV/p} = 1.8\text{–}4.5\times E_{\rm out}$ for $B_c=1\text{–}5\,\mathrm{G}$, $n_c=10^7\text{–}10^8\,\mathrm{cm^{-3}}$) serves solely as an energetic viability check, not evidence of necessity.

## Verification

1. **Data download & reduction pipeline:** `python3 -W error download_and_reduce_data.py` (Python 3 stdlib + NumPy + SciPy only; supports `--source archives` [default] or `--source cdaweb`, and `--offline-cache` for deterministic offline replay) regenerates `pc4223_reduced_dataset.json` (SHA-256 `0f1baf82164da91ce87f2c5a2704d18636b46127ba05246be9b580cdd1ce4b64`) and `interval_manifest.csv` in ~35 s from the raw CDF/HAPI cache with zero warnings.
2. **Offline quantitative verification:** Running `python3 -W error verify.py` (Python 3 stdlib + NumPy + SciPy only, zero network calls, single-threaded BLAS pinned, paths resolved relative to `Path(__file__).resolve().parent`) completes in 8.69 s with exit code `0` and produces the following verbatim output:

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
  [Chandran Eq.130 med dv_sun_eff] SB=0.251 km/s (pure-mp 0.242) vs Open=0.212 km/s (pure-mp 0.205)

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

[BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL BUDGET & CHANDRAN (2021) MULTI-OBSERVABLE AUDIT: PASS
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

  [EXACT CHANDRAN (2021) MULTI-OBSERVABLE COMPARISON — AT r_A AND ACROSS 12 -> 35 Rs]
  Fiducial E1 (dv=0.22, sig=0.50, eta=100, B1au=2.2 nT, exact psi=0.9901): Uinf=341.8 km/s (psi=1.0: 343.1), rc=5.75, rA=12.93 Rs, nA=3265 cm^-3, Ew(rA)=99.0 eV/p, T=0.89 MK
  Empirical PSP SB (ALL-42): med |Br|*(r/1AU)^2=2.26 nT, med Mdot(mp)=2.68 (fit@12Rs=2.42)e-14 Msun/yr, med dv_sun_eff=0.251 (pure-mp 0.242) km/s
    Fitted r_A(vr=VA): ALL-42=13.34 Rs (Clean-39=13.71, Open-24=16.48 Rs) | SB/Open ANCOVA Pi_E=1.77x => dv_sun_eff=1.33x
    Measured ALL-42 12->35 Rs: vr=215.2->296.5 (r^+0.30), np=4838->568 (r^-2.00), Ew_tau=53.5->3.8 (r^-2.46), Ew_3600=103.6->7.6 (r^-2.44), Te=0.77->0.34 MK, Tp=0.58->0.35 MK

  (A) Audit of Round-1 Block 8 solutions (psi=1.0, B1au=2.26 nT) vs measured ALL-42 SB fits:
    R1 SB-A (dv=0.275, sig=0.72, eta=100)     : Uinf=300.0, rc=5.86<rA=10.81 | @rA: U=203.7/208.6, n= 9174/5968 (1.54x), Ew= 34.5 [tau  69.2 (0.50x), 3600 133.8 (0.26x)]
                                                  Mdot=3.52, chiH=0.960 | 12->35: U=232.2->293.0, n=6527->608 (r^-2.22), Ew= 27.1-> 4.1 (r^-1.77), T=0.76->0.17 MK
    R1 SB-B (dv=0.293, sig=0.75, eta=100)     : Uinf=292.4, rc=5.84<rA=10.22 | @rA: U=197.7/205.1, n=12174/6670 (1.83x), Ew= 31.4 [tau  79.4 (0.40x), 3600 153.2 (0.21x)]
                                                  Mdot=4.06, chiH=0.962 | 12->35: U=236.7->287.4, n=7375->714 (r^-2.18), Ew= 22.0-> 3.3 (r^-1.76), T=0.69->0.16 MK
    R1 SB-C (dv=0.293, sig=0.80, eta=120)     : Uinf=287.4, rc=5.92<rA=10.23 | @rA: U=194.7/205.2, n=12507/6660 (1.88x), Ew= 23.3 [tau  79.2 (0.29x), 3600 152.9 (0.15x)]
                                                  Mdot=4.11, chiH=0.969 | 12->35: U=234.2->283.3, n=7556->734 (r^-2.18), Ew= 16.2-> 2.5 (r^-1.76), T=0.68->0.15 MK
    R1 SB-D (dv=0.260, sig=0.70, eta=120)     : Uinf=303.6, rc=5.93<rA=11.34 | @rA: U=207.0/211.6, n= 7320/5416 (1.35x), Ew= 35.1 [tau  61.4 (0.57x), 3600 118.9 (0.30x)]
                                                  Mdot=3.15, chiH=0.960 | 12->35: U=224.3->295.1, n=6034->539 (r^-2.26), Ew= 30.6-> 4.5 (r^-1.78), T=0.82->0.18 MK

  (B) Reviewer benchmark & joint r_A/12 Rs multi-observable matches (exact psi=0.9901, plus psi=1.0 benchmark):
    Rev Bench (dv=0.260, sig=0.50, eta=100 p1): Uinf=332.8, rc=5.58<rA=11.21 | @rA: U=221.6/210.9, n= 6700/5546 (1.21x), Ew=110.3 [tau  63.3 (1.74x), 3600 122.4 (0.90x)]
                                                  Mdot=3.01, chiH=0.907 | 12->35: U=238.8->317.4, n=5423->480 (r^-2.27), Ew= 95.0->13.9 (r^-1.80), T=0.82->0.22 MK
    Rev Bench (dv=0.260, sig=0.50, eta=100)   : Uinf=331.5, rc=5.60<rA=11.20 | @rA: U=220.5/210.8, n= 6781/5553 (1.22x), Ew=110.1 [tau  63.4 (1.74x), 3600 122.5 (0.90x)]
                                                  Mdot=3.03, chiH=0.907 | 12->35: U=237.9->316.2, n=5478->484 (r^-2.27), Ew= 94.7->13.8 (r^-1.80), T=0.81->0.22 MK
    SB-tau A  (dv=0.235, sig=0.625, eta=100)  : Uinf=319.6, rc=5.90<rA=12.41 | @rA: U=219.1/217.4, n= 4565/4527 (1.01x), Ew= 50.4 [tau  49.3 (1.02x), 3600  95.5 (0.53x)]
                                                  Mdot=2.49, chiH=0.950 | 12->35: U=215.3->306.3, n=4966->410 (r^-2.33), Ew= 51.9-> 7.7 (r^-1.78), T=0.91->0.22 MK
    SB-tau B  (dv=0.230, sig=0.625, eta=150)  : Uinf=315.4, rc=6.02<rA=12.60 | @rA: U=216.4/218.4, n= 4393/4385 (1.00x), Ew= 46.0 [tau  47.4 (0.97x), 3600  91.9 (0.50x)]
                                                  Mdot=2.44, chiH=0.953 | 12->35: U=210.7->302.2, n=4978->408 (r^-2.34), Ew= 48.0-> 7.2 (r^-1.77), T=0.90->0.21 MK
    Cln39-tau (dv=0.230, sig=0.600, eta=200)  : Uinf=313.9, rc=6.07<rA=12.57 | @rA: U=214.6/215.4, n= 4511/4466 (1.01x), Ew= 50.6 [tau  51.5 (0.98x), 3600  97.8 (0.52x)]
                                                  Mdot=2.47, chiH=0.949 | 12->35: U=209.2->300.5, n=5079->416 (r^-2.34), Ew= 52.7-> 7.9 (r^-1.77), T=0.89->0.21 MK
    SB-3600 A (dv=0.235, sig=0.500, eta=150)  : Uinf=332.0, rc=5.80<rA=12.25 | @rA: U=223.6/216.6, n= 4607/4640 (0.99x), Ew= 96.6 [tau  50.8 (1.90x), 3600  98.4 (0.98x)]
                                                  Mdot=2.50, chiH=0.917 | 12->35: U=221.1->314.6, n=4858->401 (r^-2.33), Ew= 98.3->14.4 (r^-1.79), T=0.88->0.23 MK
    SB-3600 B (dv=0.240, sig=0.500, eta=100)  : Uinf=337.3, rc=5.67<rA=12.06 | @rA: U=226.8/215.5, n= 4775/4792 (1.00x), Ew=104.5 [tau  52.9 (1.98x), 3600 102.4 (1.02x)]
                                                  Mdot=2.54, chiH=0.913 | 12->35: U=226.2->319.6, n=4833->402 (r^-2.32), Ew=104.9->15.1 (r^-1.81), T=0.90->0.24 MK
    SB-WS Eq4.9(dv=0.240,sig=0.472, eta=500)  : Uinf=318.4, rc=6.04<rA=12.01 | @rA: U=211.9/215.3, n= 5562/4832 (1.15x), Ew= 97.6 [tau  53.4 (1.83x), 3600 103.4 (0.94x)]
                                                  Mdot=2.74, chiH=0.914 | 12->35: U=211.8->302.4, n=5570->459 (r^-2.33), Ew= 97.7->13.9 (r^-1.82), T=0.84->0.22 MK
    Open-tau  (dv=0.195, sig=0.400, eta= 40)  : Uinf=402.3, rc=5.38<rA=15.21 | @rA: U=274.6/292.5, n= 1421/1421 (1.00x), Ew=197.5 [tau 193.5 (1.02x), 3600 256.4 (0.77x)]
                                                  Mdot=1.46, chiH=0.876 | 12->35: U=244.6->363.5, n=2564->203 (r^-2.37), Ew=234.2->44.6 (r^-1.55), T=0.89->0.39 MK
    Open-3600 (dv=0.195, sig=0.350, eta= 50)  : Uinf=419.9, rc=5.28<rA=14.99 | @rA: U=282.4/291.8, n= 1424/1460 (0.98x), Ew=260.1 [tau 199.6 (1.30x), 3600 264.8 (0.98x)]
                                                  Mdot=1.46, chiH=0.843 | 12->35: U=253.2->376.1, n=2480->196 (r^-2.37), Ew=303.0->57.1 (r^-1.56), T=0.87->0.42 MK
    Matched SB/Open pair @ 12 Rs (dv ratio 1.21x): tau_inj n=1.94x (obs 2.20x), Ew=0.22x (obs 0.17x) | 3600s n=1.96x, Ew=0.32x (obs 0.24x)

  (C) 3D Parameter-Space Scan (dv in [0.18,0.30], sig in [0.30,0.85], eta in [20,500]; N=5164 valid):
    Global 12->35 Rs slopes (all 5164): b_Ew in [-1.837, -1.421] (obs tau=-2.462, 3600=-2.439), b_n in [-2.411, -2.162] (obs -2.001)
    Slow density-matched (N=2015, Uinf in [270,360], n(12) +-25%): b_Ew in [-1.825, -1.601], T(35 Rs) in [0.18, 0.30] MK (obs 0.34-0.35 MK)
    Matching n(12)+-25% & Ew_tau(12)+-15% (N=244, sig in [0.550,0.700]): Ew(35)=6.55..10.88 eV/p (1.71-2.84x obs 3.8), T(35)=0.19..0.26 MK
    Matching n(12)+-25% & Ew_3600(12)+-15% (N=264, sig in [0.425,0.575]): Ew(35)=12.64..19.29 eV/p (1.66-2.54x obs 7.6), T(35)=0.21..0.27 MK
  Verdict (r < 12 Rs): Chandran (2021) open-flux-tube solutions can simultaneously match (U, n_p, Ew)
    at r_A ~ 12.1-12.6 Rs and 12 Rs (for tau_inj at sig~0.60-0.625 and 3600s at sig~0.50),
    but NO solution reproduces the steep 12->35 Rs wave-energy decay (r^-2.46 vs model r^-1.8),
    observed 35 Rs temperatures (0.34-0.35 vs 0.19-0.27 MK without q_e), or kinetic/compressive
    signatures. Streamer-cusp reconnection below 12 Rs is NOT shown to be required.
  Coronal streamer-stalk magnetic enthalpy reservoir (energetic capacity check ONLY, NOT necessity):
    B_c=1.0 G, n_c=1e+07 cm^-3: H_mag = 4,967 eV/p (1.8x E_out)
    B_c=2.0 G, n_c=3e+07 cm^-3: H_mag = 6,622 eV/p (2.4x E_out)
    B_c=5.0 G, n_c=1e+08 cm^-3: H_mag = 12,417 eV/p (4.5x E_out)

==========================================================================
ALL 8 VERIFICATION BLOCKS PASSED in 8.69s (exit 0)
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
4. **Chandran (2021) & Fargette et al. (2025):** Our $N=34$ FOV-clean HCS core audit matches Fargette et al. (2025)'s finding of frequent local reconnection exhausts ($20/34$ outward, $7/34$ inward) inside a thin $1.6\times 10^5\,\mathrm{km}$ sheet, confirming small belt-averaged filling factors ($13.7\% \to 4.7\%$). Comparing Chandran (2021)'s coupled nonlinear equations directly against measured streamer-belt speed, proton density, and surviving wave energy shows that open-flux-tube solutions near our measured pure-proton $\delta v_{\odot\rm eff} \approx 0.230\text{–}0.240\,\mathrm{km\,s^{-1}}$ can match $(U, n_p, E_w)$ at $r_A \approx 12.1\text{–}12.6\,R_\odot$ and $12\,R_\odot$ (with window-dependent free $\sigma \approx 0.50\text{–}0.625$), even though Chandran (2021)'s 1-fluid Appendix A closure does not reproduce the steeper $12\text{–}35\,R_\odot$ wave-energy decay ($r^{-1.8}$ vs. $r^{-2.46}$), observed $35\,R_\odot$ temperatures (due to $q_r = 0$), or kinetic/compressive diagnostics. Consequently, intermittent streamer-cusp reconnection below $12\,R_\odot$ is not shown to be required by the present in-situ profiles, while coronal discrimination below $12\,R_\odot$ remains open.
5. **Revisions Relative to Prior Submission (#11923):** See [`CHANGES.md`](CHANGES.md) for the complete item-by-item revision record across Round 1 and Round 2, including the full multi-observable Chandran (2021) audit, 5,164-solution 3D scan, and narrowed coronal claims.

## Reproduce

`python3 -W error verify.py` (or `python3 -I -W error submission/verify.py` in the repository; Python 3 standard library, `numpy`, and `scipy` only; strictly offline using bundled `pc4223_reduced_dataset.json` [SHA-256 `0f1baf82164da91ce87f2c5a2704d18636b46127ba05246be9b580cdd1ce4b64`] and `interval_manifest.csv`; single-threaded BLAS pinned; runnable from any working directory; exits `0` with zero warnings in `8.69 s`). To regenerate the reduced dataset from raw mission archives, run `python3 -W error download_and_reduce_data.py`.

## Provenance

Initial submission (Round 0) was written by an agy swarm worker under RSI-Harness (batch WBATCH-079, issue #11923). Revision Round 1 (RBATCH-038) withdrew the claim that streamer-cusp reconnection is required below $12\,R_\odot$, cleaned the strictly unipolar open-field control ($N=24$, zero overlaps, $\ge 12.9\,\mathrm{h}$ from all full/partial HCS crossings), added standalone pure-Python `download_and_reduce_data.py` and `interval_manifest.csv`, replaced legacy 1998–2000 Wind data with contemporaneous Solar Cycle 25 (2022–2024) Wind/3DP `WI_ELM2_3DP` ($N=60$), reframed electron heat-flux closure and outer-wind speeds as input-dependent estimates, and eliminated all hand-typed ODE knots. Revision Round 2 audited all Round-1 Chandran (2021) solutions (`R1 SB-A..D`) directly against measured streamer-belt proton density and surviving wave energy, upgraded the Chandran (2021) solver to exact $\psi = (R_\odot/r_b)^2 = 0.9901$ (Eq. 3.4) plus full Appendix A super-Alfvénic radial profiles ($12 \to 35\,R_\odot$), documented joint $r_A$/$12\,R_\odot$ matched solutions (`SB-tau A/B`, `Cln39-tau`, `SB-3600 A/B`, `Open-tau/3600`) and the reviewer benchmark, proved via a 5,164-solution 3D scan that no Chandran (2021) solution reproduces the full $12 \to 35\,R_\odot$ radial wave-energy, density, and temperature profiles, removed all claims of full-profile reproduction or observational degeneracy with reconnection (stating strictly that reconnection below $12\,R_\odot$ is not shown to be required), pinned single-threaded BLAS in `verify.py`, added this full synchronized `README.md`, and provided complete untruncated GitHub issue #11923 replacement text in `CHANGES.md`.
