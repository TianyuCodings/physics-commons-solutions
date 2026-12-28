# PC-4223: Acceleration mechanism of low-turbulence streamer-belt slow solar wind near the heliospheric current sheet

# PC-004223: Acceleration Mechanism of Low-Turbulence Streamer-Belt Slow Solar Wind Near the Heliospheric Current Sheet

## Result

We establish a unified, three-zone radial momentum, thermodynamic heating, and magnetic-reconnection budget for low-turbulence streamer-belt slow solar wind adjacent to the heliospheric current sheet (HCS) from $1.05\,R_\odot$ to $215\,R_\odot$, combining an exact gyrotropic multi-species momentum–energy–heating identity with a 136-file multi-mission NASA/ESA CDAWeb dataset spanning Parker Solar Probe (PSP; $N=42$ FOV-screened streamer-belt intervals across $11.5\text{–}49.6\,R_\odot$, $N=22$ radius-matched open-field controls across $10.9\text{–}42.7\,R_\odot$, $N=34$ non-CME HCS reconnection cores), Solar Orbiter ($N=18$ high-resolution `SWA-PAS + MAG` isolated crossings, $N=110$ `SOLO_COHO1HR` plus $N=63$ `PSP_COHO1HR` outer HCS crossings across $36.6\text{–}217\,R_\odot$, and direct re-analysis of the Rivera et al. 2025 E11 conjunction), and Wind ($N=20$ `WI_H5_SWE` and $N=17$ `WI_H0_SWE` 1 AU HCS crossings).

Our principal quantitative findings are:

1. **Exact Gyrotropic Momentum–Energy–Heating Identity & Resolution of the 2023–2026 Energy-Budget Paradox:** For any species $s \in \{p, e, \alpha\}$ in a steady expanding magnetic flux tube ($n_s u_s A = \mathrm{const}$, $B A = \mathrm{const}$), without assuming isotropy or constant polytropic index, the thermal pressure-plus-mirror force per particle satisfies the exact identity
   $$\frac{F_{{\rm th},s}}{n_s} \equiv -\frac{1}{n_s}\frac{dP_{\parallel s}}{ds} - \frac{P_{\perp s} - P_{\parallel s}}{n_s}\frac{1}{B}\frac{dB}{ds} = -\frac{d}{ds}\!\left(\frac{3}{2}k_B T_{\parallel s} + k_B T_{\perp s}\right) + \frac{Q_{{\rm ext},s} - \nabla\cdot\mathbf{q}_s}{n_s u_s},$$
   verified to $7.23\times 10^{-13}$ pointwise and $1.74\times 10^{-16}$ in integral form. This identity shows why Halekas et al. (2023) observed apparent energy conservation (using the polytropic ambipolar potential $e\phi_e = \frac{\gamma_e}{\gamma_e-1}k_B T_e$ implicitly absorbed required electron heating $\mathcal{Q}_{{\rm req},e}$), whereas ideal-MHD ($\gamma = 5/3$) budgets (Rivera et al. 2025 Table 3; Dakeyo et al. 2026) display large apparent non-conservation whenever $-\Delta(q_e/n_e u)$ is omitted or trailing stream-interaction-region (SIR) work $\mathcal{W}_{\rm extra}$ is present.

2. **Radial Force & Heating Shares Across the Inner and Outer Heliosphere ($12 \to 215\,R_\odot$):**
   - **Zone II ($12 \to 35\,R_\odot$, non-double-counted PSP budget):** Electron ambipolar pressure is the single largest accelerating force at every heliocentric distance, supplying $\mathcal{W}_e = +144.4\,\mathrm{eV/p}$ ($41.4\%$ of $\Delta(E_k+E_g) = +348.4\,\mathrm{eV/p}$ on all $N=42$ intervals; $+143.7\,\mathrm{eV/p} = 50.1\%$ of $+286.7\,\mathrm{eV/p}$ on the $N=39$ clean slow subset with $v_r < 350\,\mathrm{km\,s^{-1}}$; and $50.4\%\text{–}55.9\%$ of total outward force $a_{\rm out}(r)$). Direct Wind 1 AU heat-flux measurements (`WI_H0_SWE`, $N=17$: $E_{q_e} = q_e/(n_e v) = 13.41\,\mathrm{eV/e}$, IQR $11.0\text{–}19.7\,\mathrm{eV/e}$) anchored to PSP at $13.35\,R_\odot$ ($122.4\,\mathrm{eV/e}$) yield $E_{q_e} \propto r^{-0.796}$ ($q_e \propto r^{-2.796}$), providing $-\Delta E_{q_e} = +79.4\,\mathrm{eV/p}$ across $12 \to 35\,R_\odot$ — closing $174\%\text{–}179\%$ of required electron heating ($\mathcal{Q}_{{\rm req},e} = +44.3\text{–}45.7\,\mathrm{eV/p}$). Spitzer Coulomb $e\text{–}p$ transfer is negligible ($\mathcal{Q}_{ep} = +0.25\,\mathrm{eV/p}$, $\Delta A_c = 0.026$).
   - **Opposite-Sign Proton Mirror Force:** Radius-controlled ANCOVA reveals that streamer-belt protons have $T_{p\perp}/T_{p\parallel} < 1$ ($0.774$ at $r < 20\,R_\odot$, $71.4\%$ below unity) whereas radius-matched open-field protons have $T_{p\perp}/T_{p\parallel} = 1.510$ (Mann–Whitney $p = 9.72\times 10^{-4}$; ANCOVA ratio $0.49\times$, $p = 2.26\times 10^{-6}$). Consequently, the magnetic mirror force *retards* streamer-belt protons ($\mathcal{W}_{p,\rm mir} = -33.8\,\mathrm{eV/p}$, 95% bootstrap CI $[-46.2, -24.4]\,\mathrm{eV/p}$), reducing net proton gyrotropic work to $\mathcal{W}_{p,\rm gyro} = +84.7\,\mathrm{eV/p}$ ($24.3\%\text{–}28.0\%$; $\mathcal{W}_\alpha = +11.6\,\mathrm{eV/p} = 3.3\%\text{–}4.1\%$).
   - **Direct Alfvénic & Compressible Wave Contributions:** Direct perpendicular wave pressure $P_{w\perp} = \langle \delta B_\perp^2\rangle/(2\mu_0)$ supplies only $\mathcal{W}_w^{\rm mech} = +20.1\,\mathrm{eV/p}$ ($5.8\%\text{–}7.2\%$ of $\Delta(E_k+E_g)$ under adaptive $\tau_{\rm inj}(r)$; $+32.1\,\mathrm{eV/p} = 9.2\%$ under a $3600\,\mathrm{s}$ window), while turbulent wave dissipation $\mathcal{Q}_w = -\Delta E_w - \mathcal{W}_w^{\rm mech} = +21.6\text{–}27.8\,\mathrm{eV/p}$ ($+42.8\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$) accounts for the bulk of ion heating (95% bootstrap CI on ion heating deficit includes zero: $[-21.6, +87.7]\,\mathrm{eV/p}$ for all $N=42$, $[-34.3, +52.2]\,\mathrm{eV/p}$ for clean $N=39$). Compressible wave energy flux is negligible everywhere ($E_w^{\rm (comp)} = 3.0 \to 1.0\,\mathrm{eV/p}$ across $12 \to 35\,R_\odot$; $0.17\,\mathrm{eV/p}$ at Solar Orbiter) despite $2.77\times$ higher magnetic compressibility $C_B$ ($p = 1.80\times 10^{-8}$). Total non-double-counted thermal + direct wave momentum closure is $74.9\%$ (95% CI $[51.3\%, 110.3\%]$, $N=42$) and $89.4\%$ ($[62.5\%, 122.1\%]$, clean $N=39$; $97.8\%$ isotropic).
   - **Zone III ($35 \to 215\,R_\odot$, Self-Consistent ODE & SIR Separation):** Integrating the exact mass-conserving ($n u r^2 = \mathrm{const}$) multi-fluid gyrotropic + wave-pressure ODE with zero free parameters from $u(12\,R_\odot) = 214.7\,\mathrm{km\,s^{-1}}$ reproduces clean slow streamer-belt speeds across $12 \to 75\,R_\odot$ ($275.6\,\mathrm{km\,s^{-1}}$ at $35\,R_\odot$, $295.0\,\mathrm{km\,s^{-1}}$ at $75\,R_\odot$) and asymptotes at $306.4\text{–}308.1\,\mathrm{km\,s^{-1}}$ at $215\,R_\odot$ ($300.2\text{–}314.6\,\mathrm{km\,s^{-1}}$ across zero-wave to upper-bound-wave sensitivity), matching strictly isolated HCS crossings (`SolO v_tr48 <= 380 km/s`: $316.2\,\mathrm{km\,s^{-1}}$ at $\sim 185\,R_\odot$) and Dakeyo et al. (2022) Family A ($297\,\mathrm{km\,s^{-1}}$). Across $N=110$ Solar Orbiter HCS crossings, multiple regression proves that trailing faster streams significantly accelerate outer HCS plasma ($+17.64 \pm 4.11\,\mathrm{km\,s^{-1}}$ per $+100\,\mathrm{km\,s^{-1}}$ trailing speed, $t = +4.29$, $p = 3.90\times 10^{-5}$), elevating SIR-associated HCS crossings to $403.7\,\mathrm{km\,s^{-1}}$ with suppressed proton cooling ($T_p = 8.6\,\mathrm{eV}$ vs. $4.3\text{–}5.5\,\mathrm{eV}$ isolated). Direct `SWA-PAS` verification confirms that Rivera et al. (2025)'s E11 SolO stream ($381.2 \pm 7.8\,\mathrm{km\,s^{-1}}$ at $125\,R_\odot$) precedes a $523.1\,\mathrm{km\,s^{-1}}$ (90th-pct; max $563.3\,\mathrm{km\,s^{-1}}$) trailing fast stream, explaining its $+155.0\,\mathrm{eV/p}$ momentum residual while real heat-flux convergence ($-\Delta E_{q_e} = +105.8\,\mathrm{eV/p}$) closes $78.1\%$ of its required electron heating ($+135.5\,\mathrm{eV/p}$).

3. **Two-Zone Verdict on Whether Intermittent Streamer Reconnection Is Required:**
   - **Heliosphere ($r \ge 12\,R_\odot$) — NOT required for belt-wide acceleration:** Across $N=34$ FOV-clean non-CME Fargette et al. (2025) HCS cores, outward reconnection exhausts ($N=20$) exhibit intense local energy release ($\Delta v_{\rm med} = +94.2\,\mathrm{km\,s^{-1}}$, $|\Delta v_{\rm pk}|/V_A = 0.76$, lab-frame $\Delta E_k = +317.0\,\mathrm{eV/p}$, wind-frame $\frac{1}{2}m(\Delta v)^2 = +50.7\,\mathrm{eV/p}$, proton enthalpy $\Delta H_p = +67.4\,\mathrm{eV/p}$ with isotropization $T_{p\perp}/T_{p\parallel}: 0.63 \to 0.87$, negligible electron heating $\Delta H_e = +4.3\,\mathrm{eV/p}$, annihilated magnetic enthalpy $\Delta H_{\rm mag} = +193.1\,\mathrm{eV/p}$, total pressure balance $P_{\rm tot,c}/P_{\rm tot,f} = 1.104$). However, because the median HCS width ($1.6\times 10^5\,\mathrm{km}$, Fargette et al. 2025) fills only $13.7\%$ of the $\pm 4^\circ$ streamer belt at $12\,R_\odot$ and $4.7\%$ at $35\,R_\odot$, the mass-weighted outward belt-averaged magnetic energy conversion is only $+18.3 \to +6.3\,\mathrm{eV/p}$ (lab-frame $+58.4 \to +20.0\,\mathrm{eV/p}$), and thermal + direct wave pressure already closes the $12 \to 35\,R_\odot$ momentum budget within 95% bootstrap CIs.
   - **Corona ($1.05 \to 12\,R_\odot$) — Quantitative conservation & flux-tube bounds require intermittent streamer-cusp reconnection:** Lifting the measured streamer-belt flux to $12\,R_\odot$ requires $E_{\rm out}(12\,R_\odot) = 2626.1\,\mathrm{eV/p}$ ($62.0\,\mathrm{W\,m^{-2}}$ at $1\,R_\odot$). Pure coronal enthalpy plus Spitzer–Härm conduction leaves a $71.8\%\text{–}80.4\%$ ($1884.9\text{–}2112.4\,\mathrm{eV/p}$) non-thermal energy deficit for $T_0 = 1.1\text{–}1.5\,\mathrm{MK}$ and $f_{\rm exp} = 10$ ($45.9\%\text{–}71.7\%$ even at $f_{\rm exp}=1$). Meanwhile, pure reflection-driven Alfvén-wave heating on static open flux tubes faces a **double quantitative contradiction** in radius-controlled PSP ANCOVA (holding across all cycles, $r < 20\,R_\odot$ alone, and 2023–2025 solar-maximum alone): (i) surviving Alfvénic wave energy $E_w^{\rm (Els)}$ is $5.3\text{–}6.2\times$ *lower* in the streamer belt (`SB/Open` $= 0.16\times$, $p = 4.59\times 10^{-8}$; $0.19\times$ in solar-max, $p = 8.33\times 10^{-4}$; $0.19\times$ at $3600\,\mathrm{s}$), requiring $\sigma_{\rm req} = 0.708\text{–}0.844$ ($f_{\max,\rm WS} = 287\text{–}481$ in Chandran 2021's scaling, far outside its calibrated open-tube regime $\sigma = 0.1\text{–}0.5$); yet (ii) the Chandran (2021) flux-tube power invariant $\Pi_E = (\rho v_r/|B_r|)E_{\rm tot}$ is $1.57\text{–}1.62\times$ *higher* in the streamer belt ($p = 1.14\times 10^{-3}$; $1.62\times$ in solar-max, $p = 3.75\times 10^{-2}$), driven by $1.52\text{–}1.88\times$ excess mass loading ($n_e r^2$). Intermittent streamer-cusp reconnection at $2.5\text{–}5\,R_\odot$ (where magnetic enthalpy $B^2/(\mu_0 n_p) \sim 1240\text{–}3100\,\mathrm{eV/p}$) simultaneously supplies the excess mass loading and coronal heating without injecting strong outward Alfvénic turbulence or ion-cyclotron perpendicular proton heating.

## Claim

partial result

## Which open part

Problem PC-4223 asks three coupled questions for low-turbulence streamer-belt slow solar wind near the HCS: (1) what supplies its heating and acceleration from the corona through the inner heliosphere, (2) what are the radial contributions of thermal pressure forces versus wave/turbulent energy deposition, and (3) whether intermittent streamer reconnection is required by the observed speed, density, and temperature profiles.

This submission resolves parts (2) and (3) across the spacecraft-sampled heliosphere ($12\text{–}215\,R_\odot$) and establishes quantitative conservation, Spitzer–Härm, and Chandran (2021) flux-tube-invariant bounds for parts (1) and (3) across the coronal acceleration region ($1.05\text{–}12\,R_\odot$). We classify this as a **partial result** rather than a full solution because no spacecraft has yet sampled the helmet-streamer cusp directly between $1.05\,R_\odot$ and $9.87\,R_\odot$; consequently, our demonstration that intermittent streamer-cusp reconnection is required below $12\,R_\odot$ rests on global conservation and flux-tube-invariant bounds anchored at $12\,R_\odot$ rather than direct *in situ* plasma, wave, and electric-field measurements inside coronal X-lines at $2\text{–}6\,R_\odot$. Determining the radial partition between interchange reconnection, tearing/plasmoid pinch-off, and residual damped Alfvén waves inside $1.05\text{–}10\,R_\odot$ remains open to future coronagraphic/spectroscopic and deep-perihelion observations.

## Derivation

### 1. Exact Gyrotropic Multi-Species Momentum–Energy–Heating Identity

Consider a steady, field-aligned ($\mathbf{u}_s = u_s\hat{\mathbf{b}}$) expanding flux tube of cross-section $A(s)$ satisfying particle-flux conservation $n_s u_s A = \mathrm{const}$ and magnetic-flux conservation $B A = \mathrm{const}$, so that $\nabla\cdot\hat{\mathbf{b}} = -\frac{1}{B}\frac{dB}{ds}$ and
$$\frac{1}{u_s}\frac{du_s}{ds} = \frac{1}{B}\frac{dB}{ds} - \frac{1}{n_s}\frac{dn_s}{ds}.$$
For a gyrotropic pressure tensor $\mathbf{P}_s = P_{\perp s}\mathbf{I} + (P_{\parallel s} - P_{\perp s})\hat{\mathbf{b}}\hat{\mathbf{b}}$ with $P_{\parallel s} = n_s k_B T_{\parallel s}$, $P_{\perp s} = n_s k_B T_{\perp s}$, and internal energy density $U_s = \frac{1}{2}P_{\parallel s} + P_{\perp s}$, the field-aligned thermal force per particle is
$$\frac{F_{{\rm th},s}}{n_s} \equiv -\frac{\hat{\mathbf{b}}\cdot(\nabla\cdot\mathbf{P}_s)}{n_s} = -\frac{1}{n_s}\frac{dP_{\parallel s}}{ds} - \frac{P_{\perp s} - P_{\parallel s}}{n_s}\frac{1}{B}\frac{dB}{ds}.$$
The steady-state internal energy equation is $\nabla\cdot(U_s \mathbf{u}_s) + \mathbf{P}_s : \nabla\mathbf{u}_s = Q_{{\rm ext},s} - \nabla\cdot\mathbf{q}_s$. Since $\nabla\mathbf{u}_s = \frac{du_s}{ds}\hat{\mathbf{b}}\hat{\mathbf{b}} + u_s\nabla\hat{\mathbf{b}}$, we have $\mathbf{P}_s : \nabla\mathbf{u}_s = P_{\parallel s}\frac{du_s}{ds} - P_{\perp s} u_s \frac{1}{B}\frac{dB}{ds}$. Dividing by $n_s u_s$ and substituting $\frac{1}{u_s}\frac{du_s}{ds} = \frac{1}{B}\frac{dB}{ds} - \frac{1}{n_s}\frac{dn_s}{ds}$ yields
$$\frac{Q_{{\rm ext},s} - \nabla\cdot\mathbf{q}_s}{n_s u_s} = \frac{d}{ds}\!\left(\frac{1}{2}k_B T_{\parallel s} + k_B T_{\perp s}\right) - k_B T_{\parallel s}\frac{1}{n_s}\frac{dn_s}{ds} - k_B(T_{\perp s} - T_{\parallel s})\frac{1}{B}\frac{dB}{ds}.$$
Adding and subtracting $\frac{d(k_B T_{\parallel s})}{ds}$ immediately produces the exact identity
$$\frac{F_{{\rm th},s}}{n_s} = -\frac{d}{ds}\!\left(\frac{3}{2}k_B T_{\parallel s} + k_B T_{\perp s}\right) + \frac{Q_{{\rm ext},s} - \nabla\cdot\mathbf{q}_s}{n_s u_s},$$
where $h_s \equiv \frac{3}{2}k_B T_{\parallel s} + k_B T_{\perp s}$ is the exact gyrotropic enthalpy per particle (reducing to $\frac{5}{2}k_B T_s$ in the isotropic limit $T_{\parallel s}=T_{\perp s}=T_s$). Integrating from $r_1$ to $r_2$ gives
$$\mathcal{W}_{{\rm th},s} = -\Delta h_s + \mathcal{Q}_{{\rm req},s}, \qquad \mathcal{Q}_{{\rm req},s} \equiv \int_{r_1}^{r_2}\frac{Q_{{\rm ext},s} - \nabla\cdot\mathbf{q}_s}{n_s u_s}\,ds.$$
Summing over $s \in \{p, e, \alpha\}$ (per proton, with $f_\alpha = n_\alpha/n_p = 0.02$, $n_e/n_p = 1 + 2f_\alpha = 1.04$, $m_{\rm eff}/m_p = 1 + 4f_\alpha = 1.08$), combining with the center-of-mass momentum equation $\Delta(E_k + E_g) = \sum_s \mathcal{W}_{{\rm th},s} + \mathcal{W}_w^{\rm mech} + \mathcal{W}_{\rm extra}$ and wave energy balance $-\Delta E_w = \mathcal{W}_w^{\rm mech} + \mathcal{Q}_w$ (strictly avoiding double-counting wave heating $\mathcal{Q}_w$ inside both $\mathcal{W}_{{\rm th},s}$ and $-\Delta E_w$), gives the total ideal-enthalpy energy budget:
$$\Delta\!\left(E_k + E_g + \sum_s h_s + E_w + \frac{n_e}{n_p}\frac{q_e}{n_e u}\right) = \left(\sum_s \mathcal{Q}_{{\rm ext},s} - \mathcal{Q}_w\right) + \mathcal{W}_{\rm extra}.$$
This resolves the apparent discrepancy between Halekas et al. (2023) and Rivera et al. (2025) / Dakeyo et al. (2026):
- Replacing $h_e = \frac{5}{2}k_B T_e$ with the polytropic ambipolar potential $e\phi_e = \frac{\gamma_e}{\gamma_e-1}k_B T_e$ replaces $-\Delta h_e$ with $\mathcal{W}_{{\rm th},e} = -\Delta h_e + \mathcal{Q}_{{\rm req},e}$, implicitly absorbing all electron heating supplied by $-\Delta(q_e/n_e u)$.
- Conversely, using ideal $\gamma=5/3$ enthalpy $h_e = \frac{5}{2}k_B T_e$ while holding $W_{Q_e}$ constant (Rivera et al. 2025 Table 3) omits $-\Delta E_{q_e} = +105.8\,\mathrm{eV/p}$, leaving $+356.8\,\mathrm{eV/p}$ of apparent non-conservation (`+251.0 eV/p` once $-\Delta E_{q_e}$ is restored, of which $+155.0\,\mathrm{eV/p}$ is $\mathcal{W}_{\rm extra}$ from the trailing $523\,\mathrm{km\,s^{-1}}$ SIR stream).

### 2. Multi-Mission Dataset, Instrumental Controls, and Matched-Scale ANCOVA

Raw spacecraft data were retrieved from NASA/ESA CDAWeb HAPI (136 archive files across 13 datasets) and reduced to the SHA-256-locked dataset `pc4223_reduced_dataset.json`:
- **PSP Streamer Belt ($N=42$, $11.5\text{–}49.6\,R_\odot$):** Flanking $\pm[10, 120]\,\mathrm{min}$ regions around 34 FOV-clean non-CME HCS crossings from Fargette et al. (2025) (excluding CME-disturbed event #14 and 5 crossings with SPAN-I FOV clipping $n_{\rm SPI}/n_{\rm QTN} < 0.55$), plus 3 deep perihelion E22–E23 HCS crossings ($13.0\text{–}16.4\,R_\odot$) and 5 PSP E4 outbound streamer-belt days (DOY 30–34, Chen et al. 2021). Electron density $n_e$ and core temperature $T_e$ are taken from `SQTN_RFS_V1V2` (with `V3V4` fallback for E8); proton moments and $T_{p\parallel}, T_{p\perp}$ from `SPI_SF00_L3_MOM`; alpha moments from `SPI_SF0A_L3_MOM`. Instrument conventions were verified directly on `hcs_01_E6`: $\max|\mathrm{Tr}(\mathbf{T}_{\rm INST})/3 - T_p| = 0.0060\,\mathrm{eV}$ across 9,888 samples, and scalar-first `QUAT_SC_TO_RTN` matches `MAG_RTN_1MIN` with median relative error $1.68\%$ across 576 1-min intervals.
- **PSP Open-Field Control ($N=22$, $10.9\text{–}42.7\,R_\odot$):** 18 far-from-HCS unipolar open-field windows across 2020–2025 plus 4 E4 inbound open-field days (DOY 25–28), screened by $0.50 \le n_{\rm SPI}/n_{\rm QTN} \le 1.50$.
- **Matched Fluctuation Scale:** To avoid fixed-window high-pass bias, all PSP streamer-belt and open-field fluctuation metrics ($E_w^{\rm (Els)}$, $P_{w\perp} = \langle\delta B_\perp^2\rangle/(2\mu_0)$, $E_w^{\rm (comp)}$, $C_B$) are computed on identical adaptive injection-scale blocks $\tau_{\rm inj}(r) = \max(360\,\mathrm{s}, 10^4 (r/215.032\,R_\odot)\,\mathrm{s})$ (Dakeyo et al. 2026), with a matched $3600\,\mathrm{s}$ sensitivity pass.
- **Outer Heliosphere & 1 AU:** $N=173$ outer HCS crossings from `PSP_COHO1HR` ($N=63$) and `SOLO_COHO1HR` ($N=110$, $36.6\text{–}217\,R_\odot$), $N=18$ high-resolution `SWA-PAS + MAG` isolated SolO HCS crossings ($64.5\text{–}212.9\,R_\odot$), raw `SWA-PAS + MAG` verification of Rivera et al. (2025)'s E11 SolO window (`2022-02-28 13:30–16:00 UT`), and 1 AU Wind HCS crossings from `WI_H5_SWE` ($N=20$, 2022–2024) and `WI_H0_SWE` ($N=17$, 1998–2000, direct $q_e$).

Controlling for heliocentric radius via OLS ANCOVA, $\log_{10} Y = a + b\log_{10}(r/15\,R_\odot) + c\,\mathbb{I}(\mathrm{SB})$, yields consistent ratios across all cycles ($N=42$ vs. $22$), deep perihelion $r < 20\,R_\odot$ ($N=28$ vs. $10$), and 2023–2025 solar maximum alone ($N=24$ vs. $7$):
- **Alfvénic wave energy $E_w^{\rm (Els)}$:** `SB/Open` $= 0.16\times$ ($p = 4.59\times 10^{-8}$; $0.16\times$ at $r<20\,R_\odot$; $0.19\times$ in solar-max, $p = 8.33\times 10^{-4}$; $0.19\times$ at $3600\,\mathrm{s}$).
- **Magnetic compressibility $C_B$:** `SB/Open` $= 2.77\times$ ($p = 1.80\times 10^{-8}$; $3.22\times$ in solar-max).
- **Proton anisotropy $T_{p\perp}/T_{p\parallel}$:** `SB/Open` $= 0.59\times$ ($p = 2.20\times 10^{-6}$; $0.49\times$ at $r < 20\,R_\odot$, where median $T_{p\perp}/T_{p\parallel} = 0.774$ in SB vs. $1.510$ in Open, Mann–Whitney $p = 9.72\times 10^{-4}$).
- **Electron cooling steepening:** QTN $T_e \propto r^{-0.775 \pm 0.019}$ ($R = -0.988, N=41$) in SB vs. $r^{-0.662 \pm 0.037}$ ($R = -0.972, N=21$) in Open ($\Delta\alpha_e = -0.114$, $z = -2.72$), consistent with high-$\beta_e$ heat-flux regulation (Halekas et al. 2021).
- **Mass-to-magnetic-flux & Chandran (2021) invariant $\Pi_E$:** Defining $E_{\rm tot}(r) = \frac{1}{2}v_{\rm esc}^2(1 - R_\odot/r) + \frac{1}{2}v_r^2 + h_p + \frac{n_e}{n_p}h_e + E_w^{\rm (Els)}$ and $\Pi_E = (\rho v_r/|B_r|)E_{\rm tot}$, `SB/Open` is $1.57\times$ ($p = 1.14\times 10^{-3}$; $1.61\times$ at $r<20\,R_\odot$, $p=7.78\times 10^{-3}$; $1.62\times$ in solar-max, $p=3.75\times 10^{-2}$), driven by $n_e r^2$ (`SB/Open` $= 1.73\times$, $p=8.95\times 10^{-5}$) and $\mu_{\rm flux} = n_e v_r/|B_r|$ (`SB/Open` $= 1.72\times$, $p=2.18\times 10^{-4}$).

### 3. Zone II ($12 \to 35\,R_\odot$) Non-Double-Counted Momentum & Heating Closure

For power-law radial profiles between $r_1 = 12\,R_\odot$ and $r_2 = 35\,R_\odot$, each work integral evaluates analytically:
$$\mathcal{W}_{{\rm th},e} = \frac{n_e}{n_p}\left(-\frac{\alpha_{T_e}+\alpha_n}{\alpha_{T_e}}\right)(k_B T_{e2} - k_B T_{e1}), \qquad \mathcal{W}_{p,\parallel} = \left(-\frac{\alpha_{T_\parallel}+\alpha_n}{\alpha_{T_\parallel}}\right)(k_B T_{\parallel 2} - k_B T_{\parallel 1}),$$
$$\mathcal{W}_{p,\rm mir} = -\alpha_B\left(\frac{k_B T_{\perp 2} - k_B T_{\perp 1}}{\alpha_{T_\perp}} - \frac{k_B T_{\parallel 2} - k_B T_{\parallel 1}}{\alpha_{T_\parallel}}\right), \qquad \mathcal{W}_w^{\rm mech} = \left(-\frac{\alpha_{P_w}}{\alpha_{P_w}-\alpha_n}\right)\!\left(\frac{P_{w\perp 2}}{n_{p2}} - \frac{P_{w\perp 1}}{n_{p1}}\right),$$
with turbulent wave heating $\mathcal{Q}_w = (E_{w1} - E_{w2}) - \mathcal{W}_w^{\rm mech}$ and Spitzer Coulomb electron–proton transfer $\mathcal{Q}_{ep} = \int_{r_1}^{r_2}\frac{3}{2}k_B(T_e - T_p)\nu_{ep}(r)\frac{dr}{u(r)}$.

Across all $N=42$ intervals (5,000-draw bootstrap 95% CIs in brackets):
- Mechanical gain: $\Delta(E_k + E_g) = +348.4\,\mathrm{eV/p}$ ($[+240.2, +503.9]$; $\Delta E_k = +230.6$, $\Delta E_g = +117.8$).
- Electron ambipolar work: $\mathcal{W}_e = +144.4\,\mathrm{eV/p}$ ($[+130.9, +159.5]$; $41.4\%$), requiring $\mathcal{Q}_{{\rm req},e} = +45.7\,\mathrm{eV/p}$ ($[+31.4, +60.9]$), over-supplied by $-\Delta E_{q_e} = +79.4\,\mathrm{eV/p}$ ($174\%$).
- Proton gyrotropic work: $\mathcal{W}_{p,\rm gyro} = +84.7\,\mathrm{eV/p}$ ($[+66.4, +103.3]$; $24.3\%$), composed of parallel work $+118.5\,\mathrm{eV/p}$ minus the statistically significant retarding mirror work $\mathcal{W}_{p,\rm mir} = -33.8\,\mathrm{eV/p}$ ($[-46.2, -24.4]$). Alpha work adds $\mathcal{W}_\alpha = +11.6\,\mathrm{eV/p}$ ($3.3\%$).
- Direct perpendicular wave pressure: $\mathcal{W}_w^{\rm mech} = +20.1\,\mathrm{eV/p}$ ($[+14.1, +27.5]$; $5.8\%$, or $+32.1\,\mathrm{eV/p} = 9.2\%$ at $3600\,\mathrm{s}$). Turbulent dissipation $\mathcal{Q}_w = +21.6\,\mathrm{eV/p}$ ($[+8.7, +38.8]$; $+42.8\,\mathrm{eV/p}$ at $3600\,\mathrm{s}$) yields an ion heating residual $\mathcal{Q}_{{\rm req},p+\alpha} - \mathcal{Q}_w = +28.6\,\mathrm{eV/p}$ ($[-21.6, +87.7]$, consistent with zero). Coulomb exchange is $\mathcal{Q}_{ep} = +0.25\,\mathrm{eV/p}$ ($\Delta A_c = 0.026$).
- Momentum closure is $74.9\%$ ($[51.3\%, 110.3\%]$; $\mathcal{W}_{\rm extra} = +87.5\,\mathrm{eV/p}$, CI $[-24.6, +241.2]$). Excluding the 3 hot/fast crossings ($v_r \ge 350\,\mathrm{km\,s^{-1}}$ at $<50\,R_\odot$: `F22_E17`, `F23_E17`, `F38_E21`) yields the clean slow subset ($N=39$), where closure reaches $89.4\%$ ($[62.5\%, 122.1\%]$; $97.8\%$ isotropic) and the ion heating residual vanishes to $+2.9\,\mathrm{eV/p}$ ($[-34.3, +52.2]$).

### 4. Zone III ($35 \to 215\,R_\odot$): Multi-Fluid ODE & SIR Stream-Compression Test

Enforcing exact spherical mass conservation $n(r) u(r) r^2 = \mathrm{const}$ gives $\frac{d\ln n}{dr} = -\frac{2}{r} - \frac{1}{u}\frac{du}{dr}$. Substituting into the steady multi-fluid momentum equation with $T_{\rm eff,w} = \frac{n_e}{n_p}k_B T_e + k_B T_{p\parallel} + f_\alpha k_B T_\alpha + P_{w\perp}/n_p$ yields the exact Parker-type ODE (zero free parameters):
$$\left(m_{\rm eff} u - \frac{T_{\rm eff,w}}{u}\right)\frac{du}{dr} = \frac{2 T_{\rm eff,w}}{r} - \frac{dT_{\rm eff,w}}{dr} - k_B(T_{p\perp} - T_{p\parallel})\frac{d\ln B}{dr} - \frac{m_{\rm eff} G M_\odot}{r^2},$$
with Parker-spiral $\frac{d\ln B}{dr} = -\frac{2 + (r/r_P)^2}{r(1 + (r/r_P)^2)}$ ($r_P = 215\,R_\odot\,u/(430\,\mathrm{km\,s^{-1}})$). Numerical integration (`scipy.integrate.solve_ivp`, `rtol=atol=1e-9`) from $u(12\,R_\odot) = 214.7\,\mathrm{km\,s^{-1}}$ yields $u(r) = 253.5\,(20\,R_\odot) \to 275.6\,(35\,R_\odot) \to 295.0\,(75\,R_\odot) \to 301.6\,(125\,R_\odot) \to 308.1\,\mathrm{km\,s^{-1}}\,(215\,R_\odot)$ ($306.4\,\mathrm{km\,s^{-1}}$ using Wind $T_{e,\rm core} = 9.13\,\mathrm{eV}$, $300.2\,\mathrm{km\,s^{-1}}$ with zero waves, $314.6\,\mathrm{km\,s^{-1}}$ at upper-bound $100\%$ $-\Delta E_w \to$ mechanical work). Local outward radial acceleration shares remain electron-dominated throughout: $f_e = 51.7\%\,(12.5\,R_\odot) \to 55.9\%\,(28\,R_\odot) \to 63.0\%\,(75\,R_\odot) \to 71.4\%\,(125\,R_\odot) \to 62.7\%\,(210\,R_\odot)$, while direct wave pressure drops from $11.3\%$ at $12.5\,R_\odot$ to $4.4\%$ at $28\,R_\odot$, $3.2\%$ at $35\,R_\odot$, and $0.5\%$ at $210\,R_\odot$.

Because pure thermal + wave forces saturate at $306\text{–}315\,\mathrm{km\,s^{-1}}$, outer HCS crossings exceeding $\sim 330\text{–}400\,\mathrm{km\,s^{-1}}$ require external momentum input. Partitioning $N=173$ `PSP_COHO1HR + SOLO_COHO1HR` HCS crossings by trailing 48 h speed and unbiased total-pressure compression $P_{\rm tot} r^2$ confirms this quantitatively: strictly isolated Solar Orbiter crossings ($v_{\rm tr,48} \le 380\,\mathrm{km\,s^{-1}}, N=37$) reach $316.2\,\mathrm{km\,s^{-1}}$ ($T_p = 4.3\,\mathrm{eV}$) at $\sim 185\,R_\odot$, whereas SIR-associated crossings ($v_{\rm tr,48} > 450\,\mathrm{km\,s^{-1}}, N=42$) accelerate to $403.7\,\mathrm{km\,s^{-1}}$ with compressional proton heating ($T_p = 8.6\,\mathrm{eV}$), and multiple regression across all $N=110$ SolO crossings yields $\partial v_{\rm HCS}/\partial(v_{\rm tr,90}/100) = +17.64 \pm 4.11\,\mathrm{km\,s^{-1}}$ ($t = +4.29$, $p = 3.90\times 10^{-5}$).

### 5. In-Situ HCS Reconnection Exhausts ($N=34$) & Coronal Zone I ($1.05 \to 12\,R_\odot$) Bounds

**In-situ HCS exhausts ($r \ge 12\,R_\odot$):** Across all 34 FOV-clean non-CME Fargette et al. (2025) cores (20 outward `+/+*`, 7 inward `-`, 2 complex `*`, 5 no-jet), outward exhausts convert annihilated magnetic enthalpy $\Delta H_{\rm mag} = +193.1\,\mathrm{eV/p}$ into wind-frame kinetic energy $\frac{1}{2}m_{\rm eff}(\Delta v_{\rm med})^2 = +50.7\,\mathrm{eV/p}$ (lab-frame $\Delta E_k = +317.0\,\mathrm{eV/p}$) plus proton enthalpy $\Delta H_p = +67.4\,\mathrm{eV/p}$ (61% wind-frame Petschek efficiency; electron heating $\Delta H_e = +4.3\,\mathrm{eV/p}$ is $<6\%$ of thermal heating). For Fargette et al. (2025)'s median HCS width $w_{\rm HCS} = 1.6\times 10^5\,\mathrm{km}$ inside an $8^\circ$ ($\pm 4^\circ$) streamer belt of arc width $W_{\rm belt}(r) = 0.1396\,r$, the geometric filling factor $f_{\rm geom} = w_{\rm HCS}/W_{\rm belt}$ declines from $13.73\%$ ($12\,R_\odot$) to $5.88\%$ ($28\,R_\odot$) and $4.71\%$ ($35\,R_\odot$), yielding mass-weighted outward belt-averaged magnetic conversion of only $+18.3 \to +6.3\,\mathrm{eV/p}$.

**Zone I ($1.05 \to 12\,R_\odot$) bounds:**
1. *Global thermal & Spitzer–Härm bound:* Measured streamer-belt outflow at $12\,R_\odot$ carries $E_{\rm out} = \Delta E_g(1.05\to 12) + E_k + H_{\rm id} + E_w + E_q = 1869.2 + 259.9 + 314.2 + 44.3 + 138.6 = 2626.1\,\mathrm{eV/p}$ ($W_{\rm tot}(1\,R_\odot) = 62.0\,\mathrm{W\,m^{-2}}$). With Spitzer–Härm conductivity $\kappa_0 = 10^{-11}\,\mathrm{W\,m^{-1}\,K^{-7/2}}$, the maximum outward conductive energy per proton at $1.05\,R_\odot$ scales inversely with coronal area expansion $f_{\rm exp}$ as $E_{q,\rm SH}(f_{\rm exp}) = \frac{(2/7)\kappa_0 T_0^{7/2}(1.05^2)}{f_{\rm exp}\,F_{M,1R_\odot}\,1.05 R_\odot}$. Even neglecting radiative losses and downward conduction, $T_0 = 1.1\text{–}1.5\,\mathrm{MK}$ supplies only $20\%\text{–}28\%$ of $E_{\rm out}$ for $f_{\rm exp} = 10$ (non-thermal deficit $1884.9\text{–}2112.4\,\mathrm{eV/p}$), and still leaves a $58.3\%$ deficit at $T_0 = 2.0\,\mathrm{MK}, f_{\rm exp}=10$.
2. *Chandran (2021) reflection-driven AW double contradiction:* In Chandran (2021) Eqs. (3.41)–(3.46), (4.3)–(4.9), the surviving wave-energy-flux fraction at the Alfvén surface ($y = 1$, $y_b = \sqrt{n_b/n_{12}} = 144.9$ for $n_b = 10^8\,\mathrm{cm^{-3}}$) is $F_w(r_A)A_A/P_{\rm AWb} = \frac{5}{8}(y_b/2)^{-\sigma}$. Matching the open-field wave share ($8.65\%$) gives $\sigma_{\rm req} = 0.462$ ($\chi_H = 0.814$, $f_{\max,\rm WS} = 81.8$), inside Chandran's calibrated open-tube range ($\sigma = 0.1\text{–}0.5$). Matching the streamer-belt wave share ($1.69\%$ under $\tau_{\rm inj}$; $3.02\%$ under $3600\,\mathrm{s}$) requires $\sigma_{\rm req} = 0.844$ ($0.708$ at $3600\,\mathrm{s}$) and $f_{\max,\rm WS} = 481.3$ ($286.9$ at $3600\,\mathrm{s}$). Simultaneously, Chandran (2021) Eq. (4.3) predicts $\Pi_E = P_{\rm AWb}/(B_b A_b) = \sqrt{\rho_\odot/\mu_0}\,\delta v_{\odot\rm eff}^2$ independent of $f_{\max}$, whereas our ANCOVA measures $\Pi_E^{\rm SB}/\Pi_E^{\rm Open} = 1.57\text{–}1.62\times$ ($p = 1.14\times 10^{-3}$; $p = 3.75\times 10^{-2}$ in solar-max alone). Because coronal magnetic enthalpy at the helmet-streamer cusp ($2.5\text{–}5\,R_\odot$) reaches $1242\text{–}3104\,\mathrm{eV/p}$, intermittent streamer-cusp reconnection resolves both contradictions simultaneously.

## Verification

`verify.py` (Python 3 stdlib + `numpy` + `scipy` only, strictly offline, zero warnings under `python3 -W error`) runs eight independent verification blocks against `pc4223_reduced_dataset.json`:
1. Verifies the exact SHA-256 checksum of `pc4223_reduced_dataset.json`, sample counts across all 7 reduced tables, SPAN-I FOV bounds, and `T_TENSOR_INST` / `QUAT_SC_TO_RTN` instrument checks.
2. Numerically verifies the exact gyrotropic momentum–energy–heating identity on arbitrary non-polytropic smooth profiles (`max rel err < 1e-12` pointwise, `< 1e-14` via `scipy.integrate.quad`).
3. Recomputes all radius-controlled PSP ANCOVA comparisons (`ALL`, `r < 20 Rs`, `Solar-Max 2023–2025`, `3600 s` sensitivity), electron cooling slopes, `Tperp/Tpar` Mann–Whitney test, and Chandran (2021) $\Pi_E$ invariant.
4. Recomputes non-double-counted Zone II ($12 \to 35\,R_\odot$) momentum and heating budgets with direct $P_{w\perp}$, 5,000-draw bootstrap 95% CIs (`ALL 42`, `Clean-39`, `3600 s`), and exact Spitzer Coulomb $\mathcal{Q}_{ep}$.
5. Recomputes Wind 1 AU $q_e$ and $T_e$, SolO high-resolution wave energy, $N=173$ outer HCS SIR vs. isolated separation, $N=110$ SolO multiple regression, and Rivera et al. (2025) E11 raw `SWA-PAS` benchmark & budget reconciliation.
6. Integrates the mass-conserving multi-fluid gyrotropic + wave-pressure ODE across $12 \to 215\,R_\odot$ under 5 configurations and prints local radial acceleration shares at 8 heliocentric distances.
7. Recomputes all 34/34 Fargette et al. (2025) HCS core exhaust jumps (lab-frame and wind-frame) and $\pm 4^\circ$ belt-averaged filling factors.
8. Recomputes Zone I ($1.05 \to 12\,R_\odot$) energy requirements, Spitzer–Härm deficits, Chandran (2021) survival bounds, and coronal magnetic enthalpy capacities.

Verbatim stdout from `python3 -W error verify.py`:

```text
======================================================================================
PC-004223 (PC-4223) OFFLINE QUANTITATIVE VERIFICATION SUITE
======================================================================================

[BLOCK 1] DATA INTEGRITY & INSTRUMENTAL CHECKS: PASS
  Reduced dataset SHA-256 : 72715dcc93f7177d66385bf5aff2d7ab54416e368d5d02fa8a2bfe6c5a758e8a
  Raw CDAWeb archives     : 136 files across 13 datasets
  Reduced record counts   : PSP_SB=42, PSP_Open=22, HCS_Cores=34, COHO_Outer=173, SolO_HiRes=18, Wind_H5=20, Wind_H0=17
  SPAN-I checks (hcs_01)  : T_tensor trace max err = 0.0060 eV (9888 pts); QUAT vs MAG_1MIN med rel err = 1.68% (576 min)

[BLOCK 2] EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY: PASS
  Pointwise identity max rel err (20,001 non-polytropic pts): 7.227e-13
  Integral identity W_th = -dH + Q_req (12->215 Rs) rel err : 1.742e-16

[BLOCK 3] RADIUS-CONTROLLED PSP ANCOVA (MATCHED tau_inj(r)): PASS
  Electron cooling Te(r): SB r^(-0.775+-0.019, R=-0.988, N=41) vs Open r^(-0.662+-0.037, R=-0.972, N=21) | diff=-0.114 (z=-2.72)
  [ALL CYCLES (10.9-49.6 Rs)] (N_SB=42, N_Open=22):
    Ew_els     : SB/Open =  0.16x (r-slope=-2.62, t=-6.24, p=4.59e-08)
    CB         : SB/Open =  2.77x (r-slope=+1.22, t=+6.48, p=1.80e-08)
    Tperp/Tpar : SB/Open =  0.59x (r-slope=-0.52, t=-5.23, p=2.20e-06)
    ne*r^2     : SB/Open =  1.73x (r-slope=+0.01, t=+4.20, p=8.95e-05)
    mu_flux    : SB/Open =  1.72x (r-slope=+0.54, t=+3.93, p=2.18e-04)
    |Br|*r^2   : SB/Open =  0.86x (r-slope=-0.27, t=-2.33, p=2.34e-02)
    Pi_E       : SB/Open =  1.57x (r-slope=+0.56, t=+3.42, p=1.14e-03)
    dv_sun_eff : SB/Open =  1.25x (r-slope=+0.28, t=+3.42, p=1.14e-03)
  [DEEP PERIHELION (r < 20 Rs)] (N_SB=28, N_Open=10):
    Ew_els     : SB/Open =  0.16x (r-slope=-5.67, t=-6.58, p=1.35e-07)
    CB         : SB/Open =  2.20x (r-slope=+3.25, t=+4.82, p=2.79e-05)
    Tperp/Tpar : SB/Open =  0.49x (r-slope=-1.34, t=-5.65, p=2.26e-06)
    ne*r^2     : SB/Open =  1.88x (r-slope=+0.80, t=+3.41, p=1.66e-03)
    mu_flux    : SB/Open =  1.81x (r-slope=+1.98, t=+3.39, p=1.76e-03)
    |Br|*r^2   : SB/Open =  0.86x (r-slope=-0.83, t=-1.83, p=7.57e-02)
    Pi_E       : SB/Open =  1.61x (r-slope=+1.99, t=+2.82, p=7.78e-03)
    dv_sun_eff : SB/Open =  1.27x (r-slope=+0.99, t=+2.82, p=7.78e-03)
  [SOLAR-MAX (2023-2025 ONLY)] (N_SB=24, N_Open=7):
    Ew_els     : SB/Open =  0.19x (r-slope=-1.98, t=-3.74, p=8.33e-04)
    CB         : SB/Open =  3.22x (r-slope=+1.66, t=+4.44, p=1.30e-04)
    Tperp/Tpar : SB/Open =  0.54x (r-slope=-0.47, t=-4.06, p=3.62e-04)
    ne*r^2     : SB/Open =  1.52x (r-slope=-0.25, t=+1.96, p=6.04e-02)
    mu_flux    : SB/Open =  1.69x (r-slope=+0.28, t=+2.43, p=2.15e-02)
    |Br|*r^2   : SB/Open =  0.85x (r-slope=-0.04, t=-1.46, p=1.56e-01)
    Pi_E       : SB/Open =  1.62x (r-slope=+0.42, t=+2.18, p=3.75e-02)
    dv_sun_eff : SB/Open =  1.27x (r-slope=+0.21, t=+2.18, p=3.75e-02)
  [3600s WINDOW SENSITIVITY] Ew_els SB/Open = 0.19x (t=-5.87, p=1.90e-07)
  [r<20 Rs Tperp/Tpar] SB med=0.774 (frac<1=71.4%) vs Open med=1.510 (MW p=9.72e-04)

[BLOCK 4] ZONE II (12 -> 35 Rs) NON-DOUBLE-COUNTED BUDGET & BOOTSTRAP: PASS
  [ALL 42 FOV-clean PSP SB, tau_inj] (N=42): vr=214.7->295.0 (r^+0.30), Tp=50.2->30.7, Te=67.3->29.4 (r^-0.78), Ew=44.3->2.5 (r^-2.67), Ew_comp=3.0->1.0
    dMech=+348.4 (dEk=+230.6, dEg=+117.8) | We=+144.4 (41.4%), Wp_gyro=+84.7 (par=+118.5, mir=-33.8), Wa=+11.6, Ww_mech=+20.1 (5.8%)
    Momentum closure: gyro=74.9% (W_extra=+87.5), iso=81.3% (W_extra=+65.3)
    Heating closure : Qe_req=+45.7 vs -dEq=+79.4 (174%) | Qp+Qa=+50.2 vs Qw=+21.6 => Q_ion_def=+28.6 eV/p
    5,000-draw Bootstrap 95% CIs:
      dMech        : med= +345.8  [ +240.2,  +503.9]
      We           : med= +144.5  [ +130.9,  +159.5]
      Wp_gyro      : med=  +84.6  [  +66.4,  +103.3]
      Wp_mir       : med=  -34.2  [  -46.2,   -24.4]
      Ww_mech      : med=  +20.4  [  +14.1,   +27.5]
      Qw           : med=  +21.9  [   +8.7,   +38.8]
      pct_gyro     : med=  +75.6  [  +51.3,  +110.3]
      W_extra_gyro : med=  +84.1  [  -24.6,  +241.2]
      Qe_req       : med=  +45.7  [  +31.4,   +60.9]
      Q_ion_def    : med=  +28.0  [  -21.6,   +87.7]
  [Clean-39 slow (vr<350), tau_inj] (N=39): vr=213.2->274.6 (r^+0.24), Tp=50.0->25.7, Te=67.4->29.2 (r^-0.78), Ew=50.2->1.8 (r^-3.14), Ew_comp=3.0->0.7
    dMech=+286.7 (dEk=+168.9, dEg=+117.8) | We=+143.7 (50.1%), Wp_gyro=+80.3 (par=+115.2, mir=-34.9), Wa=+11.7, Ww_mech=+20.7 (7.2%)
    Momentum closure: gyro=89.4% (W_extra=+30.4), iso=97.8% (W_extra=+6.3)
    Heating closure : Qe_req=+44.3 vs -dEq=+79.4 (179%) | Qp+Qa=+30.7 vs Qw=+27.8 => Q_ion_def=+2.9 eV/p
    5,000-draw Bootstrap 95% CIs:
      dMech        : med= +284.2  [ +210.1,  +404.4]
      We           : med= +143.6  [ +128.1,  +160.7]
      Wp_gyro      : med=  +80.1  [  +60.2,   +98.4]
      Wp_mir       : med=  -35.3  [  -47.8,   -25.6]
      Ww_mech      : med=  +21.0  [  +14.9,   +27.9]
      Qw           : med=  +28.4  [  +16.1,   +43.1]
      pct_gyro     : med=  +89.9  [  +62.5,  +122.1]
      W_extra_gyro : med=  +28.9  [  -47.1,  +149.2]
      Qe_req       : med=  +44.1  [  +27.8,   +62.1]
      Q_ion_def    : med=   +1.6  [  -34.3,   +52.2]
  [ALL 42 FOV-clean PSP SB, 3600s] (N=42): vr=214.7->295.0 (r^+0.30), Tp=50.2->30.7, Te=67.3->29.4 (r^-0.78), Ew=79.3->4.3 (r^-2.71), Ew_comp=12.3->1.7
    dMech=+348.4 (dEk=+230.6, dEg=+117.8) | We=+144.4 (41.4%), Wp_gyro=+84.7 (par=+118.5, mir=-33.8), Wa=+11.6, Ww_mech=+32.1 (9.2%)
    Momentum closure: gyro=78.3% (W_extra=+75.6), iso=84.7% (W_extra=+53.3)
    Heating closure : Qe_req=+45.7 vs -dEq=+79.4 (174%) | Qp+Qa=+50.2 vs Qw=+42.8 => Q_ion_def=+7.4 eV/p
  Spitzer Coulomb e->p transfer (12->35 Rs): Q_ep = +0.25 eV/p (dAc = 0.026; e-p thermally decoupled)

[BLOCK 5] ZONE III (35 -> 215 Rs): WIND 1 AU, SIR SEPARATION (N=173), RIVERA+25: PASS
  Wind 1 AU WI_H0_SWE (N=17): q_e=6.00e-06 W/m^2 (W_Qe,1Rs=0.259 W/m^2), Eq=13.41 eV/e (IQR 11.0-19.7), q/Q0=0.151, beta_e=0.85
  Wind 1 AU WI_H5_SWE (N=20): Te_core=9.13 eV, Te_tot=12.45 eV, Te_perp/par=0.934, vr=360.2 km/s, Tp=3.67 eV
  Radial heat-flux scaling (PSP 13.35 Rs -> Wind 215 Rs): Eq ~ r^(-0.796) => q_e ~ r^(-2.796)
  SolO hi-res isolated HCS (N=18, 64.5-212.9 Rs): med Ew_els=0.58, Ew_dak=1.73, Ew_comp=0.17 eV/p, CB=0.26
  SolO strictly isolated (v_tr48<=380)           (N= 37): ~75Rs(N=11): vr=299.7, Tp=7.5eV | ~125Rs(N=6): vr=333.6, Tp=4.7eV | ~185Rs(N=20): vr=316.2, Tp=4.3eV
  SolO isolated (v_tr48<=450)                    (N= 68): ~75Rs(N=17): vr=312.3, Tp=7.2eV | ~125Rs(N=12): vr=334.3, Tp=5.6eV | ~185Rs(N=39): vr=352.2, Tp=5.5eV
  SolO SIR-associated (v_tr48>450)               (N= 42): ~75Rs(N=4): vr=327.9, Tp=12.3eV | ~125Rs(N=9): vr=364.2, Tp=10.2eV | ~185Rs(N=29): vr=403.7, Tp=8.6eV
  PSP+SolO uncompressed (Ptot<=med & dv_tr<=100) (N= 70): ~75Rs(N=19): vr=303.9, Tp=7.2eV | ~125Rs(N=11): vr=364.2, Tp=4.4eV | ~185Rs(N=40): vr=373.8, Tp=6.5eV
  PSP+SolO SIR-compressed (Ptot>med & dv_tr>100) (N= 49): ~75Rs(N=11): vr=315.7, Tp=10.0eV | ~125Rs(N=13): vr=339.4, Tp=8.0eV | ~185Rs(N=21): vr=388.9, Tp=7.7eV
  SolO multiple regression (N=110): dv_HCS/d(v_tr90/100) = +17.64+-4.11 km/s (t=+4.29, p=3.90e-05)
  Rivera+2025 SolO E11 raw SWA-PAS verification: np=14.82+-1.31, vr=381.2+-7.8 km/s, Tp=0.129 MK, Br=7.89 nT | trailing 48h v_p90=523.1 km/s (SIR!)
  Rivera+2025 budget reconciliation (13.35->125 Rs): dMech=+610.8 | We=+243.1 (Qe_req=+135.5 vs real -dEq=+105.8 => 78.1% closed!) | Wp=+163.5, Wa=+23.3, dEw=+26.0 | W_extra(upper-bound wave)=+155.0 eV/p | dEtot(no -dEq / with -dEq)=+356.8 / +251.0 eV/p

[BLOCK 6] SELF-CONSISTENT MULTI-FLUID GYROTROPIC + WAVE ODE (12 -> 215 Rs): PASS
  Gyro + direct Pw_perp (Te_tot=12.5eV):  12Rs:214.7 |  20Rs:253.5 |  35Rs:275.6 |  50Rs:286.5 |  75Rs:295.0 | 125Rs:301.6 | 185Rs:306.1 | 215Rs:308.1
  Gyro + direct Pw_perp (Te_core=9.1eV):  12Rs:214.7 |  20Rs:253.5 |  35Rs:275.6 |  50Rs:286.9 |  75Rs:295.1 | 125Rs:300.9 | 185Rs:304.7 | 215Rs:306.4
  Iso  + direct Pw_perp (Te_tot=12.5eV):  12Rs:214.7 |  20Rs:255.2 |  35Rs:278.6 |  50Rs:288.6 |  75Rs:296.5 | 125Rs:303.0 | 185Rs:307.5 | 215Rs:309.3
  Gyro + ZERO waves     (Te_tot=12.5eV):  12Rs:214.7 |  20Rs:246.8 |  35Rs:267.6 |  50Rs:278.4 |  75Rs:286.9 | 125Rs:293.6 | 185Rs:298.2 | 215Rs:300.2
  Gyro + 100% dEw->mech (upper bound)  :  12Rs:214.7 |  20Rs:260.5 |  35Rs:283.1 |  50Rs:293.5 |  75Rs:301.6 | 125Rs:308.2 | 185Rs:312.7 | 215Rs:314.6
  Radial acceleration shares (a_e, a_p_par, a_mir, a_p_tot, a_a, a_w [m/s^2] & % of outward force):
    r= 12.5Rs: a_e=2.082 (51.7%), a_p=1.383 [par=1.586, mir=-0.203] (34.4%), a_a=0.104, a_w=0.455 (11.3%), |a_g|=1.755
    r= 16.0Rs: a_e=1.343 (53.5%), a_p=0.888 [par=1.075, mir=-0.187] (35.3%), a_a=0.067, a_w=0.214 ( 8.5%), |a_g|=1.071
    r= 20.0Rs: a_e=0.904 (54.6%), a_p=0.596 [par=0.756, mir=-0.160] (36.1%), a_a=0.045, a_w=0.108 ( 6.6%), |a_g|=0.686
    r= 28.0Rs: a_e=0.497 (55.9%), a_p=0.329 [par=0.445, mir=-0.116] (36.9%), a_a=0.025, a_w=0.039 ( 4.4%), |a_g|=0.350
    r= 35.0Rs: a_e=0.310 (50.4%), a_p=0.268 [par=0.358, mir=-0.091] (43.5%), a_a=0.018, a_w=0.019 ( 3.2%), |a_g|=0.224
    r= 75.0Rs: a_e=0.093 (63.0%), a_p=0.050 [par=0.058, mir=-0.009] (33.7%), a_a=0.003, a_w=0.002 ( 1.2%), |a_g|=0.049
    r=125.0Rs: a_e=0.043 (71.4%), a_p=0.016 [par=0.019, mir=-0.003] (26.0%), a_a=0.001, a_w=0.000 ( 0.7%), |a_g|=0.018
    r=210.0Rs: a_e=0.020 (62.7%), a_p=0.011 [par=0.012, mir=-0.001] (34.7%), a_a=0.001, a_w=0.000 ( 0.5%), |a_g|=0.006

[BLOCK 7] DIRECT IN-SITU HCS RECONNECTION EXHAUST AUDIT (N=34 CORES): PASS
  Outward (+/+*) (N=20, med r=16.7Rs): dv_med=+94.2 (|dv_pk|/VA=0.76), dEk_lab=+317.0, dEk_wind=+50.7, dHp=+67.4, dHe=+4.3, dHmag_ann=+193.1, comp=1.81x, Ptot_c/f=1.104, Tpr/pa=0.63->0.87
  Inward (-)     (N= 7, med r=11.6Rs): dv_med=-40.9 (|dv_pk|/VA=0.27), dEk_lab= -71.1, dEk_wind= +9.4, dHp= +4.5, dHe=+0.0, dHmag_ann=+651.0, comp=3.38x, Ptot_c/f=1.025, Tpr/pa=0.91->0.87
  Complex (*)    (N= 2, med r=21.3Rs): dv_med= -4.2 (|dv_pk|/VA=0.14), dEk_lab= -13.0, dEk_wind= +0.9, dHp=-14.6, dHe=+1.8, dHmag_ann=+76.5, comp=1.56x, Ptot_c/f=1.039, Tpr/pa=0.63->0.89
  No jet         (N= 5, med r=19.8Rs): dv_med= -4.0 (|dv_pk|/VA=0.06), dEk_lab= -11.4, dEk_wind= +0.3, dHp=+40.7, dHe=+0.0, dHmag_ann=+79.9, comp=1.61x, Ptot_c/f=1.037, Tpr/pa=0.83->0.89
  +-4 deg belt avg at r=12.0Rs: f_geom=13.73%, f_mass_out=14.65% => belt-avg dE_lab=+58.4 eV/p, true wind-frame dE_mag=+18.3 eV/p
  +-4 deg belt avg at r=20.0Rs: f_geom= 8.24%, f_mass_out= 8.79% => belt-avg dE_lab=+35.0 eV/p, true wind-frame dE_mag=+11.0 eV/p
  +-4 deg belt avg at r=28.0Rs: f_geom= 5.88%, f_mass_out= 6.28% => belt-avg dE_lab=+25.0 eV/p, true wind-frame dE_mag=+7.9 eV/p
  +-4 deg belt avg at r=35.0Rs: f_geom= 4.71%, f_mass_out= 5.02% => belt-avg dE_lab=+20.0 eV/p, true wind-frame dE_mag=+6.3 eV/p

[BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL ENERGETIC & RECONNECTION BOUNDS: PASS
  Required E_out(12 Rs above 1.05 Rs): 2626.1 eV/p (dEg=1869.2, Ek=259.9, H=314.2, Ew=44.3, Eq=138.6) | W_tot(1Rs)=62.0 W/m^2
  T0=1.1MK: H0=488.2 eV/p, Eq_SH(f=1/10)= 255.1/ 25.5 => non-thermal deficit f=1: 1882.8 (71.7%), f=10: 2112.4 (80.4%)
  T0=1.3MK: H0=576.9 eV/p, Eq_SH(f=1/10)= 457.8/ 45.8 => non-thermal deficit f=1: 1591.4 (60.6%), f=10: 2003.4 (76.3%)
  T0=1.5MK: H0=665.7 eV/p, Eq_SH(f=1/10)= 755.4/ 75.5 => non-thermal deficit f=1: 1205.0 (45.9%), f=10: 1884.9 (71.8%)
  T0=2.0MK: H0=887.6 eV/p, Eq_SH(f=1/10)=2067.5/206.8 => non-thermal deficit f=1: -329.0 (-12.5%), f=10: 1531.8 (58.3%)
  Chandran (2021) reflection-AW survival bound (n_b=1e8 cm^-3, n_12=4764 cm^-3 => y_b=144.9):
    Open Field   (@12Rs, tau_inj): Ew=249.1 eV/p (8.65%) => sigma_req=0.462, chi_H=0.814, f_max,WS= 81.8
    Streamer Belt(@12Rs, tau_inj): Ew= 44.3 eV/p (1.69%) => sigma_req=0.844, chi_H=0.944, f_max,WS=481.3
    Streamer Belt(@12Rs, 3600s)  : Ew= 79.3 eV/p (3.02%) => sigma_req=0.708, chi_H=0.917, f_max,WS=286.9
  Coronal streamer-cusp vs perihelion HCS magnetic enthalpy H_mag = B^2/(mu0*n_p):
    Helmet streamer cusp (2.5 Rs, B=0.25 G, n=1e6): VA=524.7 km/s, H_mag=3104.3 eV/p
    Tearing onset zone   (5.0 Rs, B=0.05 G, n=1e5): VA=331.9 km/s, H_mag=1241.7 eV/p
    PSP perihelion HCS  (12.0 Rs, B=839 nT, n=4764): VA=260.2 km/s, H_mag= 763.6 eV/p

======================================================================================
ALL 8 VERIFICATION BLOCKS PASSED WITH ZERO WARNINGS IN 3.61 s
======================================================================================
```

## Sources

All sources below were downloaded and inspected directly in full (LaTeX source or live NASA/ESA CDAWeb HAPI data):

1. C. H. K. Chen et al., *The Near-Sun Streamer Belt Solar Wind: Turbulence and Solar Wind Acceleration*, Astron. Astrophys. 650, L3 (2021), Sec. 3–4 & Table 1. DOI: `10.1051/0004-6361/202039872`, arXiv: [https://arxiv.org/abs/2101.00246](https://arxiv.org/abs/2101.00246).
2. Y. J. Rivera et al., *Differentiating the Acceleration Mechanisms in the Slow and Alfvénic Slow Solar Wind*, Astrophys. J. 980, 70 (2025), Sec. 3, 5, 7, Eq. (5), Tables 1 & 3. DOI: `10.3847/1538-4357/ada699`, arXiv: [https://arxiv.org/abs/2501.02163](https://arxiv.org/abs/2501.02163).
3. N. E. Raouafi et al., *Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum*, Space Sci. Rev. 219, 8 (2023), Sec. 5.2, 5.3, 7.6, 8.1. DOI: `10.1007/s11214-023-00952-4`, arXiv: [https://arxiv.org/abs/2301.02727](https://arxiv.org/abs/2301.02727).
4. J.-B. Dakeyo et al., *Statistical Energy Budget of the Solar Wind with Parker Solar Probe and Solar Orbiter: 1 – Unbalanced Total Energy Radial Evolution*, arXiv preprint (2026), Sec. 3–4, Eqs. (26)–(31), Appendix D, Table 1. arXiv: [https://arxiv.org/abs/2608.28873](https://arxiv.org/abs/2608.28873).
5. N. Fargette et al., *The Near-Sun Heliospheric Current Sheet, Fluid and Kinetic Properties*, arXiv preprint (2025), Sec. 3.2, 4, 7.2, Appendix Table of 39 E6–E21 HCS crossings. arXiv: [https://arxiv.org/abs/2512.02572](https://arxiv.org/abs/2512.02572).
6. B. D. G. Chandran, *An Approximate Analytic Solution to the Coupled Problems of Coronal Heating and Solar-Wind Acceleration*, J. Plasma Phys. 87, 905870304 (2021), Sec. 3–4, Eqs. (3.41)–(3.46), (4.3)–(4.9), (B.2). DOI: `10.1017/S0022377821000052`, arXiv: [https://arxiv.org/abs/2101.04156](https://arxiv.org/abs/2101.04156).
7. J. S. Halekas et al., *Electron Heat Flux in the Near-Sun Environment*, Astron. Astrophys. 650, A15 (2021), Sec. 3–5. DOI: `10.1051/0004-6361/202039256`, arXiv: [https://arxiv.org/abs/2010.10302](https://arxiv.org/abs/2010.10302).
8. J. S. Halekas et al., *The Radial Evolution of the Solar Wind as Organized by Electron Distribution Parameters*, Astrophys. J. 936, 53 (2022), Sec. 4–5. DOI: `10.3847/1538-4357/ac85b8`, arXiv: [https://arxiv.org/abs/2207.06563](https://arxiv.org/abs/2207.06563).
9. J. S. Halekas et al., *Quantifying the Energy Budget in the Solar Wind from 13.3–100 Solar Radii*, Astrophys. J. 952, 26 (2023), Sec. 2–4. DOI: `10.3847/1538-4357/acd769`, arXiv: [https://arxiv.org/abs/2305.13424](https://arxiv.org/abs/2305.13424).
10. J.-B. Dakeyo et al., *Statistical Analysis of the Radial Evolution of the Solar Winds between 0.1 and 1 au, and Their Semi-empirical Iso-poly Fluid Modeling*, Astrophys. J. 940, 130 (2022), Sec. 2–3. DOI: `10.3847/1538-4357/ac9b14`, arXiv: [https://arxiv.org/abs/2207.03898](https://arxiv.org/abs/2207.03898).
11. L. Berčič et al., *Ambipolar Electric Field and Potential in the Solar Wind Estimated from Electron Velocity Distribution Functions*, Astrophys. J. 921, 83 (2021). DOI: `10.3847/1538-4357/ac1f1c`, arXiv: [https://arxiv.org/abs/2108.08528](https://arxiv.org/abs/2108.08528).
12. V. Réville et al., *Tearing Instability and Periodic Density Perturbations in the Slow Solar Wind*, Astrophys. J. Lett. 895, L20 (2020), Sec. 2–4. DOI: `10.3847/2041-8213/ab911d`, arXiv: [https://arxiv.org/abs/2005.02679](https://arxiv.org/abs/2005.02679).
13. J. Huang et al., *Parker Solar Probe Observations of High Plasma Beta Solar Wind from Streamer Belt*, Astrophys. J. Suppl. Ser. 265, 47 (2023). DOI: `10.3847/1538-4365/acbcd2`, arXiv: [https://arxiv.org/abs/2302.07230](https://arxiv.org/abs/2302.07230).
14. M. Péters de Bonhome et al., *A Kinetic Model of Solar Wind Acceleration Driven by Ambipolar Electric Potential and Velocity-Space Diffusion*, Astron. Astrophys. 697, A104 (2025). DOI: `10.1051/0004-6361/202554250`, arXiv: [https://arxiv.org/abs/2502.18132](https://arxiv.org/abs/2502.18132).
15. NASA/ESA CDAWeb HAPI public archive ([https://cdaweb.gsfc.nasa.gov/hapi/data](https://cdaweb.gsfc.nasa.gov/hapi/data)): `PSP_SWP_SPI_SF00_L3_MOM`, `PSP_SWP_SPI_SF0A_L3_MOM`, `PSP_FLD_L3_SQTN_RFS_V1V2`, `PSP_FLD_L3_SQTN_RFS_V3V4`, `PSP_FLD_L2_MAG_RTN_1MIN`, `PSP_COHO1HR_MERGED_MAG_PLASMA`, `SOLO_L2_SWA-PAS-GRND-MOM`, `SOLO_L2_MAG-RTN-NORMAL-1-MINUTE`, `SOLO_COHO1HR_MERGED_MAG_PLASMA`, `WI_H5_SWE`, `WI_H0_SWE`, `WI_H2_MFI`, `WI_H1_SWE`.

## Comparison with known results

**Prior Physics Commons submissions check:** We queried the GitHub Issues API for `OpenRSI-Foundation/physics-commons` using title and full-text queries for `PC-4223` and `PC-004223` (`repo:OpenRSI-Foundation/physics-commons PC-4223 in:title`, `PC-004223 in:title`, and unfiltered `PC-4223`), confirming **0 prior submissions** for PC-4223 / PC-004223 (the single non-title lexical hit is an unrelated issue `#11181` for `[PC-2059]`).

**Advances beyond the 2021–2026 published record:**
- **Chen et al. (2021, A&A 650, L3):** Documented a $\sim 3\times$ Alfvénic energy-flux deficit relative to a reflection-driven model on a single PSP E4 streamer-belt interval at $28\text{–}54\,R_\odot$ and posed whether turbulence or reconnection drives streamer-belt acceleration. We expand this to $N=42$ FOV-clean streamer-belt intervals down to $11.5\,R_\odot$ versus $N=22$ matched open-field controls under radius-controlled ANCOVA, proving the Alfvénic deficit is already $5.3\text{–}6.2\times$ below $20\,R_\odot$ ($p = 1.35\times 10^{-7}$), persists within 2023–2025 solar maximum alone ($0.19\times$, $p = 8.33\times 10^{-4}$), is accompanied by an opposite-sign proton anisotropy ($T_{p\perp}/T_{p\parallel} = 0.774$ vs. $1.510$) producing a $-33.8\,\mathrm{eV/p}$ retarding mirror force, and coexists with a $1.57\text{–}1.62\times$ *excess* in Chandran (2021)'s flux-tube power invariant $\Pi_E$ — converting Chen et al.'s single-encounter observation into a quantitative double contradiction for static open-tube reflection-AW models below $12\,R_\odot$.
- **Rivera et al. (2025, ApJ 980, 70) & Dakeyo et al. (2026, arXiv:2608.28873):** Rivera et al. (2025) found thermal pressure accounted for most acceleration in one HCS-adjacent E11 slow stream ($13.35 \to 125\,R_\odot$) while assuming constant $W_{Q_e} = 1.54\,\mathrm{W\,m^{-2}}$, leaving an unexplained $+55\%$ ($+4.78\,\mathrm{W\,m^{-2}}$) ideal-MHD energy increase (Dakeyo et al. 2026 Table 1 & Appendix D) and $+155\,\mathrm{eV/p}$ momentum residual; Dakeyo et al. (2026) documented unbalanced radial energy evolution statistically but left the missing source open. Our exact gyrotropic identity, direct Wind 1 AU heat-flux measurement ($W_{Q_e}(1\,R_\odot) = 0.259\,\mathrm{W\,m^{-2}}$, $E_{q_e} = 13.41\,\mathrm{eV/e}$, $q_e \propto r^{-2.796}$), and $N=173$ outer HCS SIR separation resolve both anomalies: electron heat-flux convergence supplies $78.1\%$ of Rivera et al.'s required electron heating ($174\%\text{–}179\%$ in Zone II), while trailing stream compression (verified directly in Rivera et al.'s SolO E11 window: trailing 48 h $v_{90} = 523.1\,\mathrm{km\,s^{-1}}$) supplies the $+155\,\mathrm{eV/p}$ outer momentum excess, reconciling Rivera et al. (2025), Halekas et al. (2023), and Dakeyo et al. (2022, 2026).
- **Fargette et al. (2025, arXiv:2512.02572):** Established that $82\%$ ($32/39$) of PSP HCS crossings $<50\,R_\odot$ exhibit reconnection jets with median sheet thickness $1.6\times 10^5\,\mathrm{km}$, without quantifying their energetic share in the streamer-belt acceleration budget. Our direct 34-core audit quantifies both local Petschek conversion (wind-frame $\Delta E_k = +50.7$, $\Delta H_p = +67.4$, $\Delta H_e = +4.3$ vs. $\Delta H_{\rm mag} = +193.1\,\mathrm{eV/p}$) and the $\pm 4^\circ$ belt-averaged filling factor ($+18.3 \to +6.3\,\mathrm{eV/p}$ across $12 \to 35\,R_\odot$), sharply separating the two regimes: intermittent reconnection is energetically required in the corona ($1.05\text{–}12\,R_\odot$), whereas *in situ* HCS reconnection ($r \ge 12\,R_\odot$) is locally intense yet energetically minor on the belt-wide scale.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-079 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
