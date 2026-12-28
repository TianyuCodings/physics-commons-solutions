# PC-770: Physical origin of the sharp inner cutoff of the ultrarelativistic outer radiation belt

# Quantitative Analytical and 2D Relativistic Fokker-Planck Theory of the Sharp Inner Cutoff ("Impenetrable Barrier") of Earth's Ultrarelativistic Outer Radiation Belt

## Result

We establish a unified analytical and numerical Fokker-Planck theory that quantifies how ultra-low-frequency (ULF) inward radial diffusion over finite storm durations, plasmaspheric wave-particle pitch-angle losses, local whistler-mode chorus acceleration inside an eroded plasmapause, and storm-time ring-current $Dst$ magnetic-field inflation jointly govern the location $L_{\text{edge}}$, radial steepness $\partial\ln J/\partial L|_E$, and superstorm breakdown of the energy-dependent inner cutoff of Earth's ultrarelativistic outer radiation belt.

All quantitative results are computed directly from published empirical magnetospheric parameterizations—Ozeke et al. (2014), Brautigam & Albert (2000), Ali et al. (2016), and Liu et al. (2016) for $D_{LL}$; Summers (2005) bounce-averaged quasilinear theory cross-checked against Claudepierre et al. (2020a, 2020b, 2022) and Orlova et al. (2016) for plasmaspheric hiss, Coulomb, chorus, and EMIC loss lifetimes; Carpenter & Anderson (1992) and O'Brien & Moldwin (2003) for $L_{pp}(Kp)$; Sheeley et al. (2001) for cold plasma density $N_e(L)$; and Subbotin et al. (2011) / Mourenas et al. (2022) for chorus energy diffusion—driven by the actual historical GFZ Potsdam 3-hourly $Kp(t)$ record spanning the 20-month Van Allen Probes epoch (Sept 2012 – May 2014) and six benchmark storms (Oct 2012, Mar 2015, Jun 2015, Sep 2017, Oct 2003, and May 2024).

Our six main results are:

1. **Master Min-of-Max Inner-Edge Law and Three-Regime Phase Diagram:** The energy- and storm-dependent $e^{-K}$ ($10^{-4}$ for $K = \ln 10^4 \approx 9.210$) inner edge obeys
   $$L_{\text{edge}}(E, Kp(t), \Delta t, \delta_{\text{dep}}) = \min\!\Bigl\{\max\!\bigl(L_{\text{diff}},\, L_{\text{loss}}\bigr),\; L_{\text{chorus}}\Bigr\},$$
   governed by two dimensionless control parameters: the path-averaged Damköhler number $\mathrm{Da}_{\text{path}} \equiv \Phi_{\text{loss}} / (2\Xi)$ (or $\mathrm{Da}_K = 2\Delta t / (K\tau)$ for uniform loss) separating **Regime I** (finite-time ULF diffusion-limited barrier, $\mathrm{Da}_{\text{path}} < 1/2$, $L_{\text{diff}} > L_{\text{loss}}$) from **Regime II** (steady-state plasmaspheric loss-limited slot/memory-reset barrier, $\mathrm{Da}_{\text{path}} > 1/2$, $L_{\text{loss}} > L_{\text{diff}}$), and the local chorus energization index
   $$\mathcal{C}_{\text{ch}}(L, E) \equiv \frac{6\int_{L > L_{pp}(t)} D_{EE}(1\text{ MeV}; L, t)\,dt}{(E - 0.3\text{ MeV})^2}$$
   separating intact-barrier storms from **Regime III** superstorm breakdown, which splits into **Regime IIIa** (extreme ULF radial-diffusion breach, monotonic $\partial f/\partial L|_\mu > 0$) and **Regime IIIb** (eroded-plasmapause local chorus breach, growing interior PSD peak $\partial f/\partial L|_\mu < 0$ outside $L_{\text{peak}}$).

2. **Closed-Form Diffusive Penetration, Steepness, and Fixed-$E$ Adiabatic Cliff Laws (Theorems 1–4):**
   - **Theorem 1 (Exact Incomplete-Gamma Front):** For any separable power-law $D_{LL}(L, t) = D_0(t) L^n$ ($n > 3$; applicable to Brautigam & Albert 2000 with $n=10$ and Liu et al. 2016 with $n=8.184$) and arbitrary time-varying $Kp(t)$ with storm diffusion action $\mathcal{S}(t) = \int D_0(t')\,dt'$, the lossless semi-infinite post-dropout PDE solution is exact:
     $$\frac{f(\mu, L, t)}{f_{\text{out}}(\mu)} = Q\!\left(\frac{n-3}{n-2},\, \xi\right), \qquad \xi \equiv \frac{1}{(n-2)^2 \mathcal{S}(t) L^{n-2}},$$
     verified against Crank-Nicolson PDE integration to $<0.28\%$ for $L \ge 2.8$.
   - **Theorem 2 (Exact Diffusive Distance $X_{\text{Oz}}$ & Fixed-$E$ Cliff Steepness):** Under the Liouville-Green transformation $X(L; L_{\text{out}}) = \int_L^{L_{\text{out}}} g(L')^{-1/2}\,dL'$, Ozeke et al. (2014)'s $D_{LL}^E$ yields an exact closed-form diffusive distance $X_{\text{Oz}}(L; L_{\text{out}})$ in terms of the exponential integral $E_1(\kappa L)$ ($\kappa = 0.217\ln 10 / 2$; verified to $6.04\times 10^{-15}$ against adaptive quadrature), predicting $L_{10^{-4}}$ of the full Ozeke (2014) ($D_{LL}^E + D_{LL}^B$) PDE within $0.003\,R_E$ and radial steepness $\partial\ln f/\partial L|_\mu$ within $4.7\%$. Converting fixed-$\mu$ PSD to fixed-$E$ differential flux $J(E, L) = p^2 f(\mu(E, L), L)$ obeys the exact identity
     $$\left.\frac{\partial\ln J}{\partial L}\right|_E = \left.\frac{\partial\ln f}{\partial L}\right|_\mu - \frac{3\,s_{\text{eff}}(E_{\text{out}})}{L},$$
     which simultaneously creates the outer-belt peak inside $L_{\text{out}}$, shifts the fixed-$E$ $10^{-4}$ edge inward by $\sim 0.17\text{--}0.19\,R_E$ relative to fixed-$\mu$, and steepens the $0.5\,R_E$ cliff at $5.2$ MeV from $5.22$ to $6.84\text{--}6.85\text{ dec}/R_E$ for both power-law and exponential outer spectra. Because $\partial\ln L_{\text{diff}}/\partial\ln\mathcal{S} = -1/(n_{\text{eff}}-2) \in [-1/5.5,\, -1/8]$, a factor-of-$3$ change in ULF power shifts the barrier by only $15\text{--}20\%$, explaining its apparent stationarity near $L \approx 2.8$ across ordinary storms.
   - **Theorems 3 & 4 (Exact Bessel $K_\nu$ Steady State & Carslaw-Jaeger Liouville-Green Crossover):** Power-law steady-state diffusion-loss admits the exact Bessel solution $f_{\text{ss}}/f_{\text{out}} = (L/L_{\text{out}})^{-(n-3)/2} K_\nu(z(L))/K_\nu(z(L_{\text{out}}))$ ($\nu = (n-3)/(n-2)$; verified to $2.52\times 10^{-4}$), and the closed-form Carslaw-Jaeger Liouville-Green formula reproduces the time-dependent Ozeke (2014) PDE barrier position within $0.002\text{--}0.021\,R_E$ ($<1\%$) across the entire diffusion-to-loss crossover $\mathrm{Da}_K \in [0.05, 1.63]$.

3. **Resolution of the Baker (2014) vs. Ozeke (2018) Debate & $Kp > 6$ ULF Diffusion Saturation:**
   - **Multi-Storm Memory-Reset Theorem (638-day GFZ VAP 20-month epoch):** Although individual storms at $E \approx 5.2$ MeV ($\mu = 2224$ MeV/G) are deeply diffusion-limited ($\mathrm{Da}_K \ll 1$; turning loss off shifts March 2015 $L_{10^{-4}}$ by only $0.074\,R_E$), over 20 months lossless radial diffusion suffers cumulative multi-storm creep breaching inward to $L = 1.67$ (Ozeke), $1.96$ (BA2000), and $2.16$ (Liu). High-frequency parallel hiss alone ($\tau_{\text{hiss}} \approx 237.5$ d at $5.2$ MeV, $L=3$) still creeps to $L = 1.79\text{--}2.07$. Empirical Van Allen Probes loss lifetimes ($\tau_{\text{eff}} \sim 15\text{--}22$ d from low-frequency/oblique hiss + LGW + EMIC, Claudepierre et al. 2020a, 2022) raise the multi-month Damköhler number to $\mathrm{Da}_{\text{path}} \approx 1.44\text{--}1.50 > 1/2$, resetting diffusive memory between storms and holding the 20-month barrier at $L = 2.40$ (Ozeke), $2.52$ (BA2000), and $3.20$ (Liu).
   - **Main-Phase Dropout Phase-Locking & $Kp > 6$ Saturation Sensitivity:** In Van Allen Probes storms (Mar 2015, Jun 2015), peak $Kp$ ($7.7\text{--}8.3$) coincides with outer-belt magnetopause-shadowing dropout; with the observed $24$ h dropout, both Ozeke (2014) and BA2000 lock tightly at $L_{10^{-4}} = 2.85$ and $2.84$ in March 2015—and remain invariant to $Kp_{\text{sat}} \in [6.0, 9.0]$ within $<0.03\,R_E$. By contrast, Ozeke et al. (2014) and Brautigam & Albert (2000) were statistically calibrated only on $Kp \in [0, 6]$ (and Ali et al. 2016 on $Kp \in [0, 5]$): extrapolating uncapped $D_{LL}^{\text{Oz},E} \propto 10^{0.461 Kp}$ to $Kp = 9$ amplifies $D_{LL}^E$ by $10^{1.383} = 24.15\times$ above $Kp = 6$ and drives the May 2024 1D barrier down to $L = 1.75$. Capping ULF diffusion at $Kp_{\text{sat}} = 8.0, 7.5, 7.0, 6.0$ retracts the May 2024 1D barrier monotonically to $L = 1.93, 2.07, 2.21, 2.51$ (and BA2000 to $2.31\text{--}2.56$, Liu 2016 to $3.02$, Ali 2016 to $3.42\text{--}4.03$), shifting the superstorm phase diagram from Regime IIIa to **Regime IIIb** across $Kp_{\text{sat}}^{\text{crit}} = 6.11$.
   - **Quantitative VLF Transmitter Bound:** For a linear pitch-angle loss wall inside $L = 2.8$ to shift a 2-day $5.2$ MeV storm barrier appreciably, $\tau_{\text{VLF}}$ must satisfy $\tau_{\text{VLF}} \lesssim 2\Delta t/K \approx 0.43$ d (verified numerically: even an artificially strong $\tau_{\text{VLF}} = 0.5$ d wall shifts March 2015 by only $+0.034\,R_E$, from $2.847$ to $2.881$, though during uncapped May 2024 it would push an Ozeke ULF breach back from $1.750$ to $2.547$).

4. **Exact $L^0$ Cancellation and Relativistic Cyclotron-Resonance "Goldilocks Window" for Local Chorus Breakdown:**
   - Outside the eroded plasmapause under Sheeley et al. (2001) trough scaling $N_e^{\text{out}} = 124\,(3/L)^4\,\delta_{\text{dep}}^{-1}\text{ cm}^{-3}$ and a dipole magnetic field $f_{ce} \propto L^{-3}$, the Mourenas et al. (2022) quasilinear chorus diffusion rate exhibits an **exact $L^0$ radial cancellation**:
     $$D_{EE}(1\text{ MeV}) = 50\, B_w^2 \frac{f_{ce}^{3/2} f_m^{1/2}}{f_{pe}^3} \propto \frac{L^{-6}}{L^{-6}}\,\delta_{\text{dep}}^{3/2} = L^0\,\delta_{\text{dep}}^{3/2}$$
     (verified to $6.0\times 10^{-16}$ spread across $L \in [2, 5]$, giving $0.463\text{ d}^{-1}$ at $Kp = 8.5, \delta_{\text{dep}} = 1$ and $2.41\text{ d}^{-1}$ at $\delta_{\text{dep}} = 3$). Local chorus heating activates at full outer-belt efficiency as soon as $L_{pp}$ erodes past $L = 2.8$, amplified $5.20\times$ by a $3\times$ negative-ionospheric-storm trough depletion.
   - Across historical GFZ storms at $L = 2.5$, normal-trough Van Allen Probes storms stay below the multi-MeV threshold ($E_{\text{up}} = 1.12\text{--}1.24$ MeV, $\mathcal{C}_{\text{ch}}(3.4\text{ MeV}) = 0.13\text{--}0.16 < 1$), whereas May 2024 ($51\text{--}54$ h eroded dwell) and Oct 2003 ($75\text{--}78$ h dwell) with $3\times$ trough depletion reach $E_{\text{up}} = 4.76\text{--}5.28$ MeV ($\mathcal{C}_{\text{ch}}(3.4\text{ MeV}) = 2.36\text{--}2.90 > 1$).
   - **Lower-$L$ Relativistic Resonance Cutoff $L_{\text{res}}$:** Because $f_{pe}/f_{ce} \propto L\,\delta_{\text{dep}}^{-1/2}$ drops linearly Earthward in the depleted trough, the exact parallel cyclotron resonance minimum energy root $E_{\min}^{\text{ch}}(f_{pe}/f_{ce}, x)$ rises steeply below $f_{pe}/f_{ce} = 1.44$ ($x = 0.35$, $E_{\text{src}} = 70$ keV), cutting off lower-band chorus growth at $L_{\text{res}} = 1.40\,\delta_{\text{dep}}^{1/2} = 2.42$ ($\delta_{\text{dep}} = 3$) even when $L_{pp} \approx 1.5$—matching the observed May 2024 $>2$ MeV inner edge near $L \approx 2.4$ (Pierrard et al. 2024; Sun et al. 2025/2026) and the Arase interior PSD peak (Miyoshi et al. 2026).

5. **Quantitative Storm-Time Ring-Current $Dst$ Inflation ($L \leftrightarrow L^*$ Adiabatic Mapping, Betatron Deceleration & Resonance Shift):**
   - Solving exact axisymmetric magnetic-flux conservation $\Phi(r, Dst) = 2\pi R_E^2 \int_r^\infty B_{\text{eq}}(r', Dst)\,r'\,dr' = 2\pi B_E R_E^2 / L^*$ (Roederer 1970; Kim & Chan 1997) for both a Dessler-Parker-Sckopke (DPS) uniform-core ring current (Model A) and a smooth concentric ring-current magnetic-moment profile matched to $\Delta B_{\text{eq}}(1\,R_E) = -|Dst|$ (Model B; both verified to $\le 2.2\times 10^{-16}$ against quadrature) quantifies three coupled effects during **May 2024 ($Dst = -412\text{ nT}$)** vs. **March 2015 ($Dst = -223\text{ nT}$)**:
     (i) Fixed adiabatic shells $L^* = 2.0, 2.4, 2.8, 3.2$ expand outward at May 2024 peak $Dst$ to physical radii $r = 2.10\text{--}2.13$, $2.60\text{--}2.72$, $3.13\text{--}3.81$, and $3.71\text{--}4.36\,R_E$ (vs. $\Delta r = +0.05\text{--}0.30\,R_E$ for $L^* = 2.0\text{--}2.8$ in Mar 2015), then **recoil adiabatically back inward** to $r = L^*$ as $Dst \to 0$ during recovery;
     (ii) Adiabatic betatron deceleration drops fixed-$\mu$ ($\mu = 2224\text{ MeV/G}$) energy by **$-16.4\%$ to $-30.9\%$** at $L^* = 2.4$ ($6.67 \to 4.61\text{--}5.58\text{ MeV}$) and **$-21.7\%$ to $-28.9\%$** at $L^* = 2.8$ ($5.20 \to 3.69\text{--}4.07\text{ MeV}$) at May 2024 peak $Dst$, temporarily shifting fixed-$E$ flux edges further outward before recovery re-acceleration; and
     (iii) Depressed $B_{\text{eq}}(2.5, -412)/B_{\text{dip}}(2.5) = 0.794\text{--}0.913$ elevates $f_{pe}/f_{ce}(2.5)$ from $1.487$ to **$1.630\text{--}1.874$** ($\delta_{\text{dep}} = 3$), pulling the physical chorus resonance cutoff inward from $2.420$ to **$r_{\text{res}} = 2.117\text{--}2.236\,R_E$** (mapping to **$L^*_{\text{res}} = 1.992\text{--}2.112$** upon recovery), while modestly attenuating $D_{EE}(1\text{ MeV}) \propto (B_{\text{eq}}/B_{\text{dip}})^2$ to $0.630\text{--}0.833\times$ at peak $Dst$.

6. **Native Conservative 2D $(L, \ln\mu)$ Fokker-Planck Validation, Grid Convergence, Saturation Sweep & Stepping-Stone Synergy:** Using the exact relativistic Jacobian identity $A(E)\,dE \propto \mu^{1/2}\,d\mu$, our native $(L, \ln\mu)$ Strang-split Crank-Nicolson 2D solver eliminates all $(L, E) \leftrightarrow (L, \mu)$ remapping interpolation dissipation, conserves discrete phase-space mass to **$2.97\times 10^{-15}$** under zero-flux lossless boundaries, and converges to **$<1.3\%$** across $L_{10^{-4}}$ ($0.86\text{--}0.88\%$), steepness ($1.22\text{--}1.28\%$), $L_{\text{peak}}$ ($0.00\%$), and $J_{3.4}(2.5)$ ($0.17\text{--}0.27\%$) under simultaneous $2\times$ grid and timestep refinement. Driven by real GFZ $Kp(t)$, it reproduces: (i) March 2015 radial-only barrier at $L_{10^{-4}} = 2.73\text{--}2.76$ ($6.2\text{ dec}/R_E$) and full-2D energy-dependent inner edge $2.11/2.23/2.60$ ($2.0/3.4/5.2$ MeV); (ii) May 2024 interior PSD peak at $M = 888$ MeV/G near $L = 3.70\text{--}3.85$ ($4.3\text{--}4.9\times$ above $L = 6$, vs. monotonic $L = 6.00$ in radial-only), **preserved across every $Kp_{\text{sat}} \in [6.0, 9.0]$ and all four $D_{LL}$ models (Ozeke, BA2000, Ali 2016, Liu 2016)**; (iii) a **$10{,}625\times$** surge in $3.4$ MeV flux at $L = 2.5$ over March 2015 (matching Miyoshi et al. 2026's $>5000\times$ surge); (iv) May 2024 Full 2D inner edges retracting from $1.57/1.57/1.59$ (uncapped Ozeke) to **$1.82/1.84/1.87$** ($Kp_{\text{sat}}=7$), **$1.94/1.97/2.00$** ($Kp_{\text{sat}}=6$), **$1.99/2.01/2.04$** (BA2000 $Kp_{\text{sat}}=7$), **$1.91/2.02/2.12$** (Liu), **$2.18/2.23/2.27$** (Ali $Kp_{\text{sat}}=6$), and **$2.20/2.25/2.30$** (Chorus-only); and (v) **2D stepping-stone synergy + strengthening chorus requirement under ULF saturation**: the Full 2D / Radial-only $3.4$ MeV flux boost at $L = 2.5$ climbs from $11.2\times$ (uncapped Ozeke, also $1.49\times$ above Chorus-only) to **$381.2\times$** ($Kp_{\text{sat}}=7$), **$1.52\times 10^5\times$** ($Kp_{\text{sat}}=6$), and **$5.15\times 10^6\times$** (Liu 2016).

---

## Claim

`improvement of the published record`

This work advances the partially resolved record on PC-000770 by replacing purely numerical 1D dipole diffusion arguments (Ozeke et al. 2018) and event-specific observational interpretations of the May 2024 superstorm (Sun et al. 2025/2026; Miyoshi et al. 2026) with closed-form analytical scaling laws (exact Theorems 1 & 3, exact $X_{\text{Oz}}$, Liouville-Green Theorems 2 & 4, exact fixed-$E$ adiabatic cliff identity, exact $L^0$ chorus cancellation, and relativistic $L_{\text{res}}$ cutoff), an axisymmetric storm-time $Dst$ ring-current $L \leftrightarrow L^*$ adiabatic mapping derived from exact third-invariant magnetic-flux conservation, a controlled $Kp > 6$ ULF saturation audit across four published $D_{LL}$ models (Ozeke 2014, Brautigam & Albert 2000, Ali et al. 2016, Liu 2016) on real historical GFZ $Kp(t)$ series, and a grid-converged, mass-conserving native $(L, \ln\mu)$ 2D Fokker-Planck solver establishing stepping-stone synergy and Regime IIIa $\leftrightarrow$ IIIb crossover. It is not a full 3D self-consistent magnetospheric solution because the time-dependent 2D PDE retains equatorial mirroring ($K = 0$), drift/MLT-averaged quasilinear diffusion, static dipole coordinates (with $Dst$-induced $L \leftrightarrow L^*$ inflation and resonance shifts quantified separately via axisymmetric flux conservation rather than coupled dynamically inside the 2D PDE), and statistical $Kp$-driven empirical wave parameterizations.

---

## Which open part

PC-000770 asks what quantitative balance among (1) finite-time ULF inward radial diffusion, (2) plasmaspheric wave-induced pitch-angle scattering losses, and (3) local chorus-wave acceleration during plasmapause erosion governs the **position**, **radial steepness**, and **storm-time breakdown** of the energy-dependent ultrarelativistic inner edge. Specifically, the published literature left five quantitative gaps addressed here:

1. **Lack of closed-form analytical theory for barrier position, steepness, and elasticity:** Ozeke et al. (2018) demonstrated numerically that 1D radial diffusion reproduces the $L \approx 2.8$ cutoff, but provided no analytical formula for $L_{\text{diff}}(E, Kp(t), \Delta t)$, the $\sim 4\text{--}7\text{ dec}/R_E$ cliff steepness (including the fixed-$\mu \to$ fixed-$E$ adiabatic transformation), or the crossover to loss-limited steady state $L_{\text{loss}}(E, Kp)$.
2. **Unresolved timescale paradox between Baker et al. (2014) and Ozeke et al. (2018):** If single storms at $>5$ MeV are loss-insensitive (Ozeke et al. 2018), it remained unquantified why 20 months of repeated storms do not diffusively creep inside $L = 2.8$, and why moderate $Kp \sim 7.7\text{--}8.3$ storms (Mar/Jun 2015) remain locked near $L = 2.8$ while May 2024 ($Kp = 9$) breaks through.
3. **Missing quantitative threshold and lower-$L$ cutoff for eroded-plasmapause local chorus breakdown:** Miyoshi et al. (2026) observed local multi-MeV chorus acceleration inside $L^* \sim 3$ during May 2024, while Sun et al. (2025/2026) and Pierrard et al. (2024) found $>2$ MeV penetration stalling near $L \approx 2.4$ despite $L_{pp} \approx 1.5\text{--}2.0$. No analytical threshold separated storms that achieve local multi-MeV breakdown from those that do not, nor explained the $L \approx 2.4$ lower cutoff inside an eroded $L_{pp} \approx 1.5$.
4. **Unchecked $Kp > 6$ ULF extrapolation and multi-model 2D ambiguity:** Empirical $D_{LL}(Kp)$ fits (Brautigam & Albert 2000; Ozeke et al. 2014; Ali et al. 2016) were calibrated only up to $Kp = 5\text{--}6$. Extrapolating uncapped $D_{LL}^{\text{Oz},E}$ to $Kp = 9$ pushes simulated multi-MeV edges far inward ($L \approx 1.57$) of the May 2024 observations ($L \approx 2.4$), leaving unquantified how ULF saturation above $Kp \approx 6\text{--}7$ shifts the relative roles of radial diffusion versus local chorus heating in coupled 2D $(L, \mu)$ dynamics.
5. **Unquantified storm-time ring-current $Dst$ inflation ($L \leftrightarrow L^*$):** During extreme superstorms ($Dst = -412$ nT in May 2024; $-223$ nT in Mar 2015), ring-current field depression inflates fixed-$L^*$ shells outward in physical radius $r$, decelerates particles adiabatically (Kim & Chan 1997), and alters $f_{pe}/f_{ce}(r, Dst)$ and the local chorus cutoff $L_{\text{res}}(Dst, \delta_{\text{dep}})$.

---

## Derivation

### 1. Governing 2D Relativistic Fokker-Planck System and Exact Native $(L, \ln\mu)$ Transformation

For equatorially mirroring ($K = 0$, $\alpha_{\text{eq}} = 90^\circ$) relativistic electrons in a dipole field $B(L) = B_E L^{-3}$ ($B_E = 0.312\text{ G} = 31{,}200\text{ nT}$, rest energy $E_0 = m_e c^2 = 0.5110\text{ MeV}$), the relativistic momentum squared $(pc)^2 = E(E + 2E_0)$ and first adiabatic invariant $\mu$ (in MeV/G) obey
$$\mu(E, L) = \frac{E(E + 2E_0)}{2 E_0 B_E}\, L^3, \qquad E(\mu, L) = \sqrt{E_0^2 + \frac{2 E_0 B_E \mu}{L^3}} - E_0, \qquad J(E, L, t) = p^2(E)\, f(\mu(E, L), L, t).$$
For reference, $E = 5.2\text{ MeV}$ at $L = 2.8$ corresponds to $\mu = 2224\text{ MeV/G}$ ($E = 1.37\text{ MeV}$ at $L = 6.0$). Neglecting cross-diffusion $D_{E\alpha}$ for high-pitch-angle electrons ($\alpha_{\text{eq}} \gtrsim 60^\circ$, Mourenas et al. 2022), the drift- and bounce-averaged relativistic Fokker-Planck equation for the phase-space density $f$ is
$$\frac{\partial f}{\partial t} = \underbrace{L^2 \left.\frac{\partial}{\partial L}\right|_\mu \!\left(\frac{D_{LL}(L, \mu, t)}{L^2}\left.\frac{\partial f}{\partial L}\right|_\mu\right)}_{\text{ULF radial diffusion (fixed }\mu\text{)}} + \underbrace{\frac{1}{A(E)}\left.\frac{\partial}{\partial E}\right|_L \!\left(A(E) D_{EE}(L, E, t) \left.\frac{\partial f}{\partial E}\right|_L\right)}_{\text{local chorus energization (fixed }L\text{)}} - \frac{f}{\tau(L, E, t)} + S_{\text{seed}}(L, E, t),$$
where $A(E) = \sqrt{E(E + 2E_0)}\,(E + E_0) \propto p^2\, dp/dE$ is the exact relativistic energy-space Jacobian (Horne et al. 2005; Mourenas et al. 2022).

**Exact Transformation to Native $(L, u = \ln\mu)$ Conservative Form:** Operator-splitting on an $(L, E)$ grid requires repeated $(L, E) \leftrightarrow (L, \mu)$ interpolations at every substep, introducing substep-dependent numerical dissipation along steep spectral shoulders. Using $(\partial\mu/\partial E)_L = (E + E_0)/(E_0 B(L))$, the factor $(E + E_0)$ cancels identically in the phase-space volume element:
$$A(E)\, dE = \sqrt{E(E + 2E_0)}\,(E + E_0)\, dE = \sqrt{2 E_0^3 B(L)^3}\, \mu^{1/2}\, d\mu = \sqrt{2 E_0^3 B(L)^3}\, \mu^{3/2}\, du \qquad (u \equiv \ln\mu).$$
Because $B(L)$ depends only on $L$, the fixed-$L$ energy-diffusion operator transforms identically into
$$\frac{1}{A(E)}\left.\frac{\partial}{\partial E}\right|_L\!\left(A(E) D_{EE} \left.\frac{\partial f}{\partial E}\right|_L\right) = \frac{1}{\mu^{3/2}}\left.\frac{\partial}{\partial u}\right|_L\!\left(\frac{D_{\mu\mu}(L, \mu, t)}{\sqrt{\mu}}\left.\frac{\partial f}{\partial u}\right|_L\right), \qquad D_{\mu\mu} \equiv \left(\frac{E + E_0}{E_0 B(L)}\right)^2 D_{EE}.$$
In native $(L, u)$ coordinates, both operators align with the rectangular grid with **zero coordinate-remapping interpolation** and obey exact discrete conservation of total phase-space integral $\iint f(L, u)\, L^{-2}\, \mu^{3/2}\, dL\, du$ under zero-flux lossless boundaries. Boundary conditions for storm runs are absorbing atmosphere at $L_{\text{in}}$ ($f(L_{\text{in}}) = 0$ or floor $10^{-14}$), time-dependent outer reservoir $f(L_{\text{out}}, \mu, t)$ at $L_{\text{out}} = 6.0$ (vanishing during main-phase magnetopause-shadowing dropout), and substorm seed replenishment $S_{\text{seed}} = \gamma_{\text{inj}}(L, E)[f_{\text{seed}}(E) - f]$ for $E \lesssim 0.22$ MeV outside $L_{pp}$.

---

### 2. Theorem 1: Exact Self-Similar Incomplete-Gamma Solution for Separable Power-Law $D_{LL}$

Consider pure radial diffusion ($\tau \to \infty$, $D_{EE} = 0$) with separable power-law diffusivity $D_{LL}(L, t) = D_0(t)\, L^n$ ($n > 3$; applicable to Brautigam & Albert 2000 with $n=10$ and Liu et al. 2016 at fixed $\mu$ with $n=8.184$). Define the storm diffusion action (effective diffusive time)
$$\mathcal{S}(t) \equiv \int_{t_0}^{t} D_0(t')\, dt',$$
so that arbitrary time-varying $Kp(t)$ collapses identically onto constant-coefficient evolution in $\mathcal{S}$:
$$\frac{\partial f}{\partial \mathcal{S}} = L^2 \frac{\partial}{\partial L}\!\left(L^{n-2}\frac{\partial f}{\partial L}\right).$$
Introducing the similarity variable $\xi = [(n-2)^2 \mathcal{S} L^{n-2}]^{-1}$ and seeking $f(\mu, L, t) = f_{\text{out}}(\mu)\, h(\xi)$ with post-dropout initial/boundary conditions $h(\infty) = 0$ ($L \to 0$ or $\mathcal{S} \to 0^+$) and $h(0) = 1$ ($L_{\text{out}} \to \infty$), chain-rule differentiation gives
$$\frac{\partial \xi}{\partial \mathcal{S}} = -\frac{\xi}{\mathcal{S}}, \qquad \frac{\partial \xi}{\partial L} = -(n-2)\frac{\xi}{L},$$
$$L^2 \frac{\partial}{\partial L}\!\left(L^{n-2}\frac{\partial h}{\partial L}\right) = (n-2)^2 L^{n-2}\left[\xi^2 h''(\xi) + \frac{1}{n-2}\xi h'(\xi)\right] = \frac{1}{\mathcal{S}}\left[\xi h''(\xi) + \frac{1}{n-2} h'(\xi)\right].$$
Equating this to $\partial_\mathcal{S} h = -(\xi/\mathcal{S}) h'(\xi)$ yields the exact ordinary differential equation
$$\xi h''(\xi) + \left(\frac{1}{n-2} + \xi\right) h'(\xi) = 0 \implies h'(\xi) = -C\, \xi^{-1/(n-2)} e^{-\xi}.$$
Integrating from $\xi$ to $\infty$ with $h(0) = 1$ and $h(\infty) = 0$ fixes $C = 1/\Gamma(a)$ where $a \equiv 1 - 1/(n-2) = (n-3)/(n-2) \in (0, 1)$, yielding the **exact closed-form solution**:
$$\frac{f(\mu, L, t)}{f_{\text{out}}(\mu)} = Q(a, \xi) \equiv \frac{\Gamma(a, \xi)}{\Gamma(a)}, \qquad a = \frac{n-3}{n-2}, \qquad \xi = \frac{1}{(n-2)^2 \mathcal{S}(t) L^{n-2}}.$$
For $n = 10$ (Brautigam & Albert 2000), $a = 7/8$ and $\xi = (64\,\mathcal{S} L^8)^{-1}$; for $n = 8.184$ (Liu et al. 2016), $a = 5.184/6.184 = 0.8383$. In the steep inner tail ($\xi \gg 1$), the asymptotic expansion $\Gamma(a, \xi) \sim \xi^{a-1} e^{-\xi}$ gives
$$\ln\!\left(\frac{f}{f_{\text{out}}}\right) \simeq -\xi - \frac{1}{n-2}\ln\xi - \ln\Gamma(a).$$
Setting $f/f_{\text{out}} = e^{-K}$ ($K = \ln 10^4 \approx 9.210$) gives the closed-form diffusion-limited barrier radius and its universal elasticity with respect to storm action:
$$L_{\text{diff}}(\mathcal{S}) \simeq \left[(n-2)^2 \xi_K\, \mathcal{S}\right]^{-1/(n-2)}, \qquad \frac{\partial \ln L_{\text{diff}}}{\partial \ln \mathcal{S}} = -\frac{1}{n-2}.$$
Because $n - 2 = 8$ for BA2000 and $6.184$ for Liu 2016, a $3\times$ variation in storm ULF power shifts $L_{\text{diff}}$ by only $3^{-1/8} - 1 = -12.8\%$ (BA2000) to $-16.3\%$ (Liu), explaining why moderate storms across a full solar cycle cluster tightly near $L \approx 2.8$.

---

### 3. Theorem 2: Liouville-Green Diffusive-Distance Theory for General $D_{LL} = D_0(t) g(L)$ and Fixed-$E$ Adiabatic Cliff Steepness

For general separable $D_{LL}(L, t) = D_0(t) g(L)$—in particular Ozeke et al. (2014)'s dominant electric diffusion $D_{LL}^{\text{Oz},E} = D_0^{\text{Oz}}(t)\, g_{\text{Oz}}(L)$ with $D_0^{\text{Oz}}(t) = 2.156\times 10^{-8}\cdot 10^{0.461 Kp(t)}\text{ d}^{-1}$ and $g_{\text{Oz}}(L) = L^6\cdot 10^{0.217 L}$—we eliminate the spatially varying diffusivity via the exact Liouville-Green transformation:
$$X(L; L_{\text{out}}) \equiv \int_L^{L_{\text{out}}} \frac{dL'}{\sqrt{g(L')}}, \qquad w(L) \equiv \frac{\sqrt{g(L)}}{L^2}, \qquad u(X, \mathcal{S}) \equiv \sqrt{w(L)}\, f(L, \mathcal{S}).$$
Because $\partial_L = -g^{-1/2}\partial_X$, the radial diffusion operator transforms identically into a 1D Schrödinger-heat equation:
$$\frac{\partial u}{\partial \mathcal{S}} = \frac{\partial^2 u}{\partial X^2} - V_{\text{geom}}(X)\, u, \qquad V_{\text{geom}}(X) \equiv \frac{\partial_X^2\bigl(w^{1/2}\bigr)}{w^{1/2}} > 0.$$
For Ozeke (2014)'s $g_{\text{Oz}}(L) = L^6 e^{2\kappa L}$ with $\kappa \equiv \frac{0.217\ln 10}{2} = 0.24983047\dots$, the diffusive distance integral $X_{\text{Oz}}(L; L_{\text{out}}) = \int_L^{L_{\text{out}}} u^{-3} e^{-\kappa u}\,du$ integrates twice by parts into an **exact closed-form expression** in terms of the exponential integral $E_1(z) = \int_z^\infty t^{-1} e^{-t}\,dt$:
$$X_{\text{Oz}}(L; L_{\text{out}}) = \left[-\frac{e^{-\kappa u}(1 - \kappa u)}{2 u^2} - \frac{\kappa^2}{2} E_1(\kappa u)\right]_{L}^{L_{\text{out}}}, \qquad w_{\text{Oz}}(L) = L\, 10^{0.1085 L}.$$
In the steep front regime $\Xi(L, \mathcal{S}) \equiv X(L; L_{\text{out}})^2 / (4\mathcal{S}) \gg 1$, the geometric potential contributes only an $O(\Xi^{-1})$ prefactor correction relative to the leading Gaussian barrier, yielding the closed-form Liouville-Green front:
$$\frac{f_{\text{WKB}}(L, \mathcal{S})}{f_{\text{out}}} = \sqrt{\frac{w(L_{\text{out}})}{w(L)}}\,\mathrm{erfc}\!\left(\sqrt{\Xi(L, \mathcal{S})}\right), \qquad \Xi(L, \mathcal{S}) \equiv \frac{X(L; L_{\text{out}})^2}{4\mathcal{S}}.$$
Differentiating $\ln f_{\text{WKB}}$ in the tail ($\mathrm{erfc}(\sqrt{\Xi}) \sim e^{-\Xi}/\sqrt{\pi\Xi}$) gives the closed-form fixed-$\mu$ logarithmic steepness:
$$\left.\frac{\partial \ln f}{\partial L}\right|_\mu \simeq -\frac{\partial \Xi}{\partial L} - \frac{1}{2}\frac{d\ln w}{dL} = \frac{X(L; L_{\text{out}})}{2\mathcal{S}\sqrt{g(L)}} - \frac{1}{2}\frac{d\ln w}{dL} \simeq \frac{(n_{\text{eff}}(L) - 2)\,\Xi}{L},$$
where for Ozeke (2014) $n_{\text{eff}}(L) \equiv d\ln g_{\text{Oz}}/d\ln L = 6 + 2\kappa L \approx 7.40$ at $L = 2.8$ and $\frac{1}{2} d\ln w_{\text{Oz}}/dL = \frac{1}{2}(L^{-1} + \kappa)$. At $\Xi \approx 9\text{--}10$ ($f/f_{\text{out}} \sim 10^{-4}$), $(n_{\text{eff}}-2)\Xi / (L\ln 10) \approx 8.9\text{ dec}/R_E$ locally (averaging $5.2\text{ dec}/R_E$ across $[L_{10^{-4}}, L_{10^{-4}} + 0.5]$)—producing a sharp multi-decade cliff with **no localized loss wall**.

**Exact Fixed-$\mu \to$ Fixed-$E$ Adiabatic Steepness Identity:** Since $J(E, L, t) = p^2(E)\, f(\mu(E, L), L, t)$ and $\mu(E, L) \propto L^3$ at fixed $E$, the outer boundary momentum at fixed $E$ scales as $p_{\text{out}}^2(L; E) = p^2(E)(L / L_{\text{out}})^3$. For any $\mu$-independent diffusive propagator $f(\mu, L, t) = f_{\text{out}}(\mu)\, G(L, t)$, differentiating $\ln J$ at fixed $E$ yields the exact identity
$$\left.\frac{\partial \ln J}{\partial L}\right|_E = \left.\frac{\partial \ln f}{\partial L}\right|_\mu + \frac{3}{L}\frac{d\ln f_{\text{out}}}{d\ln p_{\text{out}}^2} = \left.\frac{\partial \ln f}{\partial L}\right|_\mu - \frac{3\, s_{\text{eff}}(E_{\text{out}})}{L},$$
where $s_{\text{eff}} \equiv -d\ln f_{\text{out}}/d\ln p_{\text{out}}^2$ equals $s$ for a power-law outer spectrum $f_{\text{out}} \propto (p_{\text{out}}^2)^{-s}$ and $s_{\text{eff}} = 1 + p_{\text{out}}^2 / [2 E_c (E_{\text{out}} + E_0)]$ for an exponential outer flux $J_{\text{out}} \propto e^{-E_{\text{out}}/E_c}$. This reveals a dual adiabatic effect: (i) at any fixed $L$, inward betatron energization reduces $\partial\ln J/\partial L|_E$ by $3 s_{\text{eff}}/L$, creating the outer-belt flux peak inside $L_{\text{out}}$ where $\partial\ln f/\partial L|_\mu = 3 s_{\text{eff}}/L$; and (ii) because the inward-growing factor $L^{-3s_{\text{eff}}}$ pushes the $10^{-4} J_{\text{peak}}$ edge Earthward (from $L = 2.474$ to $2.281\text{--}2.300$ at $Kp=6, 2\text{ d}$), the inner cliff sits at a smaller $L$ where $\Xi \propto L^{-(n_{\text{eff}}-2)}$ is larger, steepening the $0.5\,R_E$ cliff from $5.22$ to $6.84\text{--}6.85\text{ dec}/R_E$.

---

### 4. Theorems 3 & 4: Exact Bessel $K_\nu$ Steady State, Carslaw-Jaeger Crossover, and Damköhler Criterion

With linear loss $-\tau^{-1} f$, the steady-state equation for constant $D_{LL} = D_0 L^n$ and uniform $\tau$ is
$$L^2 \frac{d}{dL}\!\left(L^{n-2}\frac{df}{dL}\right) - \frac{f}{\tau} = 0.$$
Setting $f(L) = L^{-(n-3)/2} y(z)$ with $z(L) \equiv 2\left[(n-2)\sqrt{D_0\tau}\, L^{(n-2)/2}\right]^{-1}$ transforms this identically into the modified Bessel equation $z^2 y'' + z y' - (z^2 + \nu^2) y = 0$ of order $\nu = (n-3)/(n-2)$. Enforcing decay as $L \to 0$ ($z \to \infty$) selects $K_\nu(z)$, yielding **Theorem 3 (exact steady-state solution)**:
$$\frac{f_{\text{ss}}(L)}{f_{\text{out}}} = \left(\frac{L}{L_{\text{out}}}\right)^{-(n-3)/2} \frac{K_\nu(z(L))}{K_\nu(z(L_{\text{out}}))}, \qquad \nu = \frac{n-3}{n-2}, \qquad z(L) = \frac{2}{(n-2)\sqrt{D_0\tau}\, L^{(n-2)/2}}.$$
Notice that $z(L) = X_{\text{pl}}(L; \infty)/\sqrt{D_0\tau} = \int_L^\infty (D_{LL}\tau)^{-1/2}\,dL'$ equals the WKB steady-state attenuation phase $\Phi_{\text{loss}}(L)$.

To unify finite-time diffusion (Theorems 1–2) and steady-state loss (Theorem 3) for general $D_{LL}(L) = D_0 g(L)$ and loss $\tau(L)$, note that under the Liouville-Green transform of Theorem 2 the damped PDE reads $\partial_{\mathcal{S}} u = \partial_X^2 u - [V_{\text{geom}}(X) + (D_0 \tau)^{-1}] u$. Neglecting $V_{\text{geom}}$ in the steep-front limit and taking the path-averaged effective loss phase $\Phi(L) \equiv \int_L^{L_{\text{out}}} (D_{LL}\tau)^{-1/2}\,dL'$, the exact Carslaw-Jaeger solution for a constant-coefficient step boundary $u(0, \mathcal{S}) = \sqrt{w_{\text{out}}}\, f_{\text{out}}$ yields **Theorem 4 (Closed-Form Carslaw-Jaeger Liouville-Green Crossover Law)**:
$$\frac{f_{\text{CJ-WKB}}(L, \Delta t)}{f_{\text{out}}} = \sqrt{\frac{w(L_{\text{out}})}{w(L)}}\,\frac{1}{2}\left[e^{-\Phi}\,\mathrm{erfc}\!\left(\sqrt{\Xi} - \sqrt{\frac{\Delta t}{\tau_{\text{eff}}}}\right) + e^{+\Phi}\,\mathrm{erfc}\!\left(\sqrt{\Xi} + \sqrt{\frac{\Delta t}{\tau_{\text{eff}}}}\right)\right],$$
where $\sqrt{\Delta t/\tau_{\text{eff}}} \equiv \Phi / (2\sqrt{\Xi})$ so that $2\sqrt{\Xi}\sqrt{\Delta t/\tau_{\text{eff}}} = \Phi$ identically.

This formula exposes the **dimensionless transition parameter** between diffusion-limited and loss-limited regimes:
$$\mathrm{Da}_{\text{path}}(L, \Delta t) \equiv \frac{\Phi(L)}{2\Xi(L, \Delta t)} = \sqrt{\frac{\Delta t / \tau_{\text{eff}}}{\Xi}} \quad\Bigl(\text{uniform }\tau:\; \mathrm{Da}_K \equiv \frac{2\Delta t}{K\tau}\Bigr).$$
- **Regime I (Diffusion-Limited, $\mathrm{Da}_{\text{path}} \ll 1/2$, $\sqrt{\Xi} \gg \sqrt{\Delta t/\tau_{\text{eff}}}$):** Both complementary error functions sit in their right tails, giving $f \propto \exp(-\Xi - \Delta t/\tau_{\text{eff}})$: the inner edge sits at $L_{\text{diff}}$ (independent of $\tau$ up to an $O(\Delta t/\tau)$ shift).
- **Regime II (Loss-Limited, $\mathrm{Da}_{\text{path}} > 1$, $\sqrt{\Delta t/\tau_{\text{eff}}} > \sqrt{\Xi}$):** The first $\mathrm{erfc}$ approaches $2$, giving $f \to \sqrt{w_{\text{out}}/w}\, e^{-\Phi}$: the front stalls at the steady-state loss boundary $L_{\text{loss}}$ where $\Phi(L_{\text{loss}}) - \frac{1}{2}\ln(w_{\text{out}}/w) = K$.
- **Crossover Boundary:** Half-saturation of the steady-state front occurs at $\sqrt{\Xi} - \sqrt{\Delta t/\tau_{\text{eff}}} = 0$, i.e., $\mathrm{Da}_{\text{path}} = 1$, and $L_{\text{loss}}$ overtakes $L_{\text{diff}}$ when $\Phi(L_{\text{diff}}) = \Xi(L_{\text{diff}})$, i.e., $\mathrm{Da}_{\text{path}} = 1/2$ ($\tau = 2\Delta t / K$). Consequently, for a linear pitch-angle loss mechanism (such as VLF transmitter scattering inside $L = 2.8$) to significantly shift a $\Delta t = 2\text{ d}$ ultrarelativistic storm barrier at $K = \ln 10^4 = 9.21$, it requires
  $$\tau_{\text{crit}} \simeq \frac{2\Delta t}{K} \approx 0.43\text{ days},$$
  more than two orders of magnitude faster than quasilinear VLF scattering of $>1\text{ MeV}$ electrons. Conversely, over a multi-month epoch ($\Delta t \sim 180\text{--}638\text{ d}$), even $\tau \approx 15\text{--}22\text{ d}$ empirical multi-MeV loss yields $\mathrm{Da}_K \approx 2\text{--}7 > 1$, guaranteeing that **loss resets diffusive memory between successive storms** (the Multi-Storm Memory-Reset Theorem).

---

### 5. Quasilinear Local Chorus Breakdown: Exact $L^0$ Cancellation and Relativistic Cyclotron-Resonance Cutoff $L_{\text{res}}$

Outside the eroded plasmapause ($L > L_{pp}$), bounce- and MLT-averaged quasilinear lower-band chorus energy diffusion obeys Mourenas et al. (2022)'s validated analytical law (cross-checked in Verification Module 3 against direct numerical bounce integration of Summers 2005):
$$A(E)\, D_{EE}(E) = E(E + 2E_0)\left(\frac{3}{2}\right)^{3/2} D_{EE}(1\text{ MeV}), \qquad D_{EE}(1\text{ MeV}) \simeq 50\, B_w^2 \frac{f_{ce}^{3/2} f_m^{1/2}}{f_{pe}^3}\;\text{day}^{-1}$$
(with $B_w$ in pT and frequencies in Hz, $f_m \simeq 0.30\, f_{ce}$). Substituting the empirical Sheeley et al. (2001) plasmatrough density including a negative-ionospheric-storm depletion factor $\delta_{\text{dep}} \ge 1$,
$$N_e^{\text{out}}(L) = \frac{124}{\delta_{\text{dep}}}\left(\frac{3}{L}\right)^4\text{ cm}^{-3} \implies f_{pe}(L) \propto \delta_{\text{dep}}^{-1/2} L^{-2},$$
together with the dipole gyrofrequency $f_{ce}(L) = f_{ce,0} L^{-3}$ ($f_{ce,0} = 873.4\text{ kHz}$), yields an **exact $L^0$ radial cancellation**:
$$\frac{f_{ce}^{3/2} f_m^{1/2}}{f_{pe}^3} = \frac{\sqrt{0.30}\, f_{ce}^2}{f_{pe}^3} \propto \frac{L^{-6}}{\delta_{\text{dep}}^{-3/2} L^{-6}} = L^0\, \delta_{\text{dep}}^{3/2}.$$
Hence, as soon as storm-time convection erodes $L_{pp}$ inside $L = 2.8$, local chorus energization does **not** weaken Earthward like ULF radial diffusion ($L^{8\text{--}10}$); rather, it activates at full outer-belt strength, enhanced by $\delta_{\text{dep}}^{3/2}$ ($5.20\times$ for $\delta_{\text{dep}} = 3$). From Mourenas et al. (2022)'s diffusive upper energy limit $E_{\text{up}}(\Delta t) \simeq \sqrt{6\int D_{EE}(1\text{ MeV})\,dt}$ starting from substorm seed energy $E_0^{\text{seed}} \approx 0.3\text{ MeV}$, local multi-MeV breakdown at $(L, E)$ requires
$$\mathcal{C}_{\text{ch}}(L, E) \equiv \frac{6\int_{L > L_{pp}(t)} D_{EE}(1\text{ MeV}; L, t)\,dt}{(E - 0.3\text{ MeV})^2} \ge 1.$$

**Why Local Chorus Breakdown Stops Near $L \approx 2.4$ Even When $L_{pp} \approx 1.5$ (Relativistic Goldilocks Window):** Although $D_{EE}$ scales as $L^0 \delta_{\text{dep}}^{3/2}$ once chorus waves exist, the cold-plasma frequency ratio drops linearly Earthward in the depleted trough:
$$\frac{f_{pe}}{f_{ce}}(L) = \frac{8978.66\sqrt{124\cdot 3^4/\delta_{\text{dep}}}}{873366}\, L = 1.0303\,\delta_{\text{dep}}^{-1/2}\, L.$$
For parallel R-mode whistler waves of normalized frequency $x = \omega/\Omega_e < 1$, the cold-plasma dispersion relation $n_r^2 = 1 + (f_{pe}/f_{ce})^2/[x(1-x)]$ and the relativistic first-order cyclotron resonance condition $\omega - k_\parallel v_\parallel = \Omega_e/\gamma$ (at $\alpha = 0^\circ$ minimum resonant energy, $v_\parallel = -\beta c$) give the quadratic equation $(y^2 - x^2)\gamma^2 + 2x\gamma - (1 + y^2) = 0$ with $y = x n_r$, whose exact physical root is
$$E_{\min}^{\text{ch}}\!\left(\frac{f_{pe}}{f_{ce}}, x\right) = m_e c^2\left[\frac{-x + \sqrt{x^2 + (y^2 - x^2)(1 + y^2)}}{y^2 - x^2} - 1\right].$$
Lower-band chorus excitation ($x \approx 0.35$) requires anisotropic substorm source electrons (typically $E_{\text{src}} \lesssim 70\text{ keV}$, peaking at $10\text{--}50\text{ keV}$). Solving $E_{\min}^{\text{ch}}(r_{\min}, 0.35) = 70\text{ keV}$ yields $(f_{pe}/f_{ce})_{\min} = 1.44$, defining the **lower-$L$ relativistic chorus cutoff**
$$L_{\text{res}}(\delta_{\text{dep}}) = \frac{(f_{pe}/f_{ce})_{\min}}{1.0303}\,\delta_{\text{dep}}^{1/2} = 1.40\,\delta_{\text{dep}}^{1/2}.$$
For $\delta_{\text{dep}} = 3$, $L_{\text{res}} = 2.42$—creating a **"Goldilocks density window"** ($1.44 \lesssim f_{pe}/f_{ce} \lesssim 2.5$): $N_e$ must be depleted enough for $D_{EE} \propto f_{pe}^{-3}$ to drive $\mathcal{C}_{\text{ch}} \ge 1$ within $2\text{ d}$, yet dense enough ($L > L_{\text{res}} \approx 2.42$) for substorm source electrons to stay cyclotron-resonant with lower-band chorus. Combining all three scales yields the unified master inner-edge law:
$$L_{\text{chorus}} = \begin{cases} \max(L_{pp},\, L_{\text{res}}), & \mathcal{C}_{\text{ch}} \ge 1, \\ \infty, & \mathcal{C}_{\text{ch}} < 1, \end{cases} \qquad L_{\text{edge}} = \min\!\Bigl\{\max(L_{\text{diff}},\, L_{\text{loss}}),\; L_{\text{chorus}}\Bigr\}.$$

---

### 6. Axisymmetric Storm-Time Ring-Current $Dst$ Inflation ($L \leftrightarrow L^*$ Adiabatic Mapping, Betatron Deceleration & Resonance Shift)

During intense geomagnetic storms ($Dst = -223\text{ nT}$ in Mar 2015; $Dst = -412\text{ nT}$ in May 2024), the westward ring current depresses the inner-magnetosphere equatorial field $B_{\text{eq}}(r, Dst)$, breaking the dipole identity $r = L^*$ (Roederer 1970; Kim & Chan 1997). For any axisymmetric divergence-free equatorial magnetic field $B_{\text{eq}}(r, Dst) = r^{-1}\partial_r(r A_\phi)$ decaying faster than $r^{-2}$ at infinity, conservation of the third adiabatic invariant $\Phi(r, Dst) = 2\pi R_E^2 \int_r^\infty B_{\text{eq}}(r', Dst)\, r'\, dr' = -2\pi R_E^2 r A_\phi(r) = 2\pi B_E R_E^2 / L^*$ maps adiabatic $L^*$ to physical equatorial radius $r(L^*, Dst)$ exactly. We solve two complementary Maxwell-consistent ring-current models:

1. **Model A (Dessler-Parker-Sckopke Spherical-Shell / Uniform-Core Ring Current, radius $r_{\text{rc}}$):** A westward spherical surface current $K_\phi \propto -\sin\theta$ at $r = r_{\text{rc}}$ produces an exact uniform southward depression $\Delta B_{\text{eq}} = -|Dst|$ for $r < r_{\text{rc}}$ matched continuously in $A_\phi$ to an exterior northward dipole $\Delta B_{\text{eq}} = +\frac{1}{2}|Dst| r_{\text{rc}}^3 / r^3$ for $r > r_{\text{rc}}$:
   $$B_{\text{eq}}^{(A)}(r, Dst) = \begin{cases} \dfrac{B_E}{r^3} - |Dst|, & r < r_{\text{rc}}, \\[6pt] \dfrac{B_E + \frac{1}{2}|Dst|\, r_{\text{rc}}^3}{r^3}, & r > r_{\text{rc}}, \end{cases} \qquad \frac{1}{L^*} = \begin{cases} \dfrac{1}{r} + \dfrac{|Dst|}{2 B_E}\, r^2, & r \le r_{\text{rc}}, \\[6pt] \dfrac{1 + \frac{|Dst|}{2 B_E} r_{\text{rc}}^3}{r}, & r \ge r_{\text{rc}}. \end{cases}$$
   Remarkably, for all $r \le r_{\text{rc}}$, the exact flux relation $1/L^* = 1/r + (|Dst|/2B_E) r^2$ is completely independent of $r_{\text{rc}}$, subject only to the magnetic-null bound $r_{\text{rc}} < r_{\text{crit}} \equiv (B_E / |Dst|)^{1/3}$ ($r_{\text{crit}} = 5.19\,R_E$ at $Dst = -223\text{ nT}$; $4.23\,R_E$ at $Dst = -412\text{ nT}$).

2. **Model B (Smooth Concentric Distributed Ring-Current Profile):** Prescribing the smooth axisymmetric vector potential $A_\phi^{\text{rc}}(r) = -\frac{1}{2} B_{\text{rc}}\, r\,[1 + (r/r_{\text{rc}})^2]^{-3/2}$ yields an everywhere-smooth, divergence-free, strictly positive total equatorial field for $r_{\text{rc}} \in [3.0, 4.5]\,R_E$ with exact closed-form flux:
   $$B_{\text{eq}}^{(B)}(r, Dst) = \frac{B_E}{r^3} - B_{\text{rc}}\frac{1 - \frac{1}{2}(r/r_{\text{rc}})^2}{\left[1 + (r/r_{\text{rc}})^2\right]^{5/2}}, \qquad \frac{1}{L^*} = \frac{1}{r} + \frac{B_{\text{rc}}}{2 B_E}\frac{r^2}{\left[1 + (r/r_{\text{rc}})^2\right]^{3/2}},$$
   where $B_{\text{rc}} = |Dst|\,[1 + r_{\text{rc}}^{-2}]^{5/2} / [1 - \frac{1}{2} r_{\text{rc}}^{-2}]$ normalizes the surface depression at $r = 1\,R_E$ to $\Delta B_{\text{eq}}(1\,R_E) = -|Dst|$ identically.

Both models yield three quantitative storm-time consequences:
- **Outward Inflation & Recovery Recoil:** Because $1/L^* > 1/r$, every fixed-$L^*$ drift shell expands outward ($r(L^*, Dst) > L^*$) during the main phase and recoils adiabatically back to $r = L^*$ as $Dst \to 0$ during recovery.
- **Adiabatic Betatron Deceleration (Kim & Chan 1997):** At fixed $(\mu, L^*)$, kinetic energy $E(L^*, \mu, Dst) = \sqrt{E_0^2 + 2 E_0 \mu B_{\text{eq}}(r(L^*, Dst), Dst)} - E_0$ drops sharply at peak $Dst$ because both $r > L^*$ and $\Delta B_{\text{eq}} < 0$ reduce $B_{\text{eq}}$, before adiabatically re-accelerating during recovery.
- **Chorus Cyclotron-Resonance Shift:** At fixed physical $r$ and trough density $N_e^{\text{out}}(r)$, field depression raises $f_{pe}/f_{ce}(r, Dst) = [f_{pe}/f_{ce}(r, 0)]\,[B_{\text{dip}}(r)/B_{\text{eq}}(r, Dst)]$, shifting the physical lower chorus cutoff $r_{\text{res}}(Dst, \delta_{\text{dep}})$ Earthward—and the recovered adiabatic cutoff $L^*_{\text{res}}(Dst, \delta_{\text{dep}}) < r_{\text{res}}$ even further Earthward—while attenuating instantaneous $D_{EE}(1\text{ MeV}) \propto f_{ce}^2 / f_{pe}^3$ by $(B_{\text{eq}}/B_{\text{dip}})^2$ during peak $Dst$.

---

## Verification

All analytical theorems, empirical wave-particle benchmarks, historical GFZ $Kp(t)$ 1D/2D Fokker-Planck simulations, $Kp > 6$ ULF saturation sweeps, storm-time $Dst$ adiabatic mappings, discrete conservation and grid-convergence checks, and the three-regime phase diagram are reproduced by the standalone script `/workspace/submission/PC-000770/verify.py` (Python 3 using only `stdlib`, `numpy`, and `scipy`; zero network calls; real GFZ 3-hourly $Kp$ series embedded via zlib+base85). Running `(cd /tmp && python3 -W error /workspace/submission/PC-000770/verify.py)` exits with code `0` and zero warnings in **14.4 s**.

### Module 1 & Module 2: Verification of Theorems 1–4 and Fixed-$E$ Adiabatic Cliff Identity

| Verification Test | Analytical Law | Crank-Nicolson PDE | Error / Agreement |
|---|---|---:|---|
| Exact $X_{\text{Oz}}(L; 6)$ via $E_1(\kappa L)$ on $L \in [1.5, 4.5]$ | Closed-form $E_1$ | `scipy.integrate.quad` | Max rel err = $6.04\times 10^{-15}$ |
| Theorem 1 (BA2000, $Kp=6, 2\text{ d}, L_{\text{out}}=12$) at $L=2.8$ | $Q(7/8, \xi) = 1.34596\times 10^{-2}$ | $1.34968\times 10^{-2}$ | Rel err = $2.76\times 10^{-3}$ |
| Theorem 1 at $L=3.0 / 3.5 / 4.0$ | $7.831\times 10^{-2} / 0.44669 / 0.73736$ | $7.843\times 10^{-2} / 0.44698 / 0.73763$ | Rel err = $1.56\times 10^{-3} / 6.69\times 10^{-4} / 3.63\times 10^{-4}$ |
| Theorem 2 (Ozeke 2014 $D_{LL}^E+D_{LL}^B$, $Kp=6, 2\text{ d}$) $L_{10^{-4}}$ | $2.471$ | $2.474$ | $-0.003\,R_E$ |
| Theorem 2 fixed-$\mu$ steepness $\partial\ln f/\partial L$ at $L=2.5$ | $18.75$ | $19.68$ | $4.7\%$ ($0.5\,R_E$ cliff: $5.32$ vs $5.22\text{ dec}/R_E$) |
| Fixed-$E$ ($5.2$ MeV) power-law ($s=3.25$) $\partial\ln J/\partial L|_{2.8}$ | $5.89$ | $5.89$ | $<0.1\%$ ($L_{10^{-4}}=2.281$, cliff $6.85\text{ dec}/R_E$) |
| Fixed-$E$ ($5.2$ MeV) exp ($E_c=0.5$ MeV, $s_{\text{eff}}=2.75$) at $L=2.8$ | $6.43$ | $6.43$ | $<0.1\%$ ($L_{10^{-4}}=2.300$, cliff $6.84\text{ dec}/R_E$) |
| Theorem 3 (BA2000, $\tau=2\text{ d}$, steady state) on $L \in [2.5, 5.0]$ | Exact Bessel $K_{7/8}(z)$ | PDE ($t=40\text{ d}$) | Max rel err = $2.52\times 10^{-4}$ |
| Theorem 4 (Ozeke 2014, $\tau=2\text{ d}$) at $\Delta t=0.5/2.0/5.0/15.0\text{ d}$ ($\mathrm{Da}_K=0.05/0.22/0.54/1.63$) | $L_{10^{-4}} = 3.086 / 2.513 / 2.214 / 2.039$ | $3.088 / 2.519 / 2.224 / 2.060$ | Max $|\Delta L| = 0.021\,R_E$ ($<1\%$) |

### Module 3: Summers (2005) Quasilinear Benchmark & Chorus Cutoff

- **Plasmaspheric hiss lifetimes** from direct bounce-averaged Summers (2005) parallel cyclotron integration at $L = 3.0$ ($N_e = 1390\text{ cm}^{-3}$, $B_w = 40\text{ pT}$, $f_m = 550\text{ Hz}$, $\delta f = 300\text{ Hz}$, $100\text{--}2000\text{ Hz}$, $62.5\%$ MLT) via the Albert-Shprits/Mourenas loss-cone bottleneck $\tau_{\text{hiss}} \simeq 0.8/D_{\alpha\alpha}(\alpha_{\text{lc}})$: $\tau_{\text{hiss}} = 1.8\text{ d}$ ($0.5$ MeV), $6.9\text{ d}$ ($1.0$ MeV), $28.2\text{ d}$ ($2.0$ MeV), $128.5\text{ d}$ ($4.0$ MeV), and $237.5\text{ d}$ ($5.2$ MeV), reproducing Claudepierre et al. (2020a, 2020b) and Orlova et al. (2016) at $0.5\text{--}2$ MeV while confirming that standard high-frequency parallel hiss alone yields $>200\text{ d}$ lifetimes at $>5$ MeV.
- **Lower-band chorus $\langle D_{EE}\rangle / E^2$** at $L = 5.0$, $E = 1.0\text{ MeV}$, $\alpha_{\text{eq}} = 70^\circ$ ($12\text{ h}$ night-dawn MLT): Summers (2005) yields $0.193\text{ d}^{-1}$ vs. Mourenas (2022) $0.169\text{ d}^{-1}$ (ratio $1.14$) at ($B_w = 55\text{ pT}, f_{pe}/f_{ce} = 4$), and $5.42\text{ d}^{-1}$ vs. $7.06\text{ d}^{-1}$ (ratio $0.77$, consistent with $\sim 20\text{--}30\%$ oblique-wave enhancement at $\Delta\theta \sim 30^\circ$) at ($B_w = 120\text{ pT}, f_{pe}/f_{ce} = 2$).
- **Exact $L^0$ radial cancellation** under Sheeley $N_e^{\text{out}} \propto L^{-4}$: $D_{EE}(1\text{ MeV}, Kp=8.5, \delta_{\text{dep}}=1) = 0.463\text{ d}^{-1}$ across $L \in [2.0, 5.0]$ with relative spread $6.0\times 10^{-16}$.
- **Relativistic Goldilocks lower cutoff** ($E_{\text{src}} = 70\text{ keV}, x = 0.35$): $(f_{pe}/f_{ce})_{\min} = 1.44 \implies L_{\text{res}}(\delta_{\text{dep}}=1) = 1.40$, $L_{\text{res}}(\delta_{\text{dep}}=3) = 2.42$.

### Module 4: Historical GFZ $Kp(t)$ 1D Simulations, Memory-Reset, Dropout Phase-Locking & $Kp > 6$ ULF Saturation Sweep

1. **Real GFZ Storm Diffusion Actions & Eroded-Trough Chorus Heating (5-day storm windows; 638-day VAP20):**

| Epoch / Storm | $\max Kp$ | h($Kp \ge 8 / 9$) | $L_{pp,\min}^{\text{CA/OBM}}$ | $\mathcal{S}_{\text{BA}}$ | $\mathcal{S}_{\text{Oz}}$ | $L=2.5$ Dwell (CA/OBM) | $E_{\text{up}}$ (shl/dep3x) [MeV] | $\mathcal{C}_{\text{ch}}(3.4\text{ MeV})$ (shl/dep3x) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| VAP 20-mo (638 d) | 7.67 | 0 / 0 | 2.07 / — | $8.328\times 10^{-6}$ | $2.381\times 10^{-4}$ | — | — | — |
| Oct 2012 (5 d) | 6.67 | 0 / 0 | 2.53 / 2.73 | $4.985\times 10^{-7}$ | $1.255\times 10^{-5}$ | 0 h / 0 h | 0.00 / 0.00 | 0.00 / 0.00 |
| Mar 2015 (5 d) | 7.67 | 0 / 0 | 2.07 / 2.30 | $2.033\times 10^{-6}$ | $4.464\times 10^{-5}$ | 33 h / 42 h | 1.24 / 2.82 | 0.16 / 0.83 |
| Jun 2015 (5 d) | 8.33 | 3 / 0 | 1.77 / 2.02 | $2.027\times 10^{-6}$ | $4.302\times 10^{-5}$ | 24 h / 27 h | 1.12 / 2.54 | 0.13 / 0.67 |
| Sep 2017 (5 d) | 8.33 | 6 / 0 | 1.77 / 2.02 | $2.571\times 10^{-6}$ | $5.250\times 10^{-5}$ | 27 h / 27 h | 1.22 / 2.78 | 0.16 / 0.81 |
| Oct 2003 (5 d) | 9.00 | 24 / 9 | 1.46 / 1.73 | $1.509\times 10^{-5}$ | $2.862\times 10^{-4}$ | 75 h / 78 h | 2.32 / 5.28 | 0.56 / 2.90 |
| May 2024 (5 d) | 9.00 | 24 / 6 | 1.46 / 1.73 | $1.334\times 10^{-5}$ | $2.526\times 10^{-4}$ | 51 h / 54 h | 2.09 / 4.76 | 0.45 / 2.36 |

May 2024 carries **$6.56\times$** the uncapped BA2000 ULF diffusion action of March 2015, and May 2024 & Oct 2003 uniquely clear $\mathcal{C}_{\text{ch}}(3.4\text{ MeV}) > 1$ (reaching $2.36\text{--}2.90$) when the eroded trough is depleted by $3\times$.

2. **Multi-Storm Memory-Reset Theorem (638-day VAP 20-month epoch, $\mu = 2224$ MeV/G, $L_{10^{-4}}$ & steepness):**
   - **Loss OFF (pure cumulative creep):** Ozeke $= 1.67$ ($5.6\text{ dec}/R_E$), BA2000 $= 1.96$ ($6.2\text{ dec}/R_E$), Liu $= 2.16$ ($5.5\text{ dec}/R_E$).
   - **High-freq parallel hiss only ($\tau \sim 240$ d):** Ozeke $= 1.79$ ($3.4\text{ dec}/R_E$), BA2000 $= 2.07$ ($4.0\text{ dec}/R_E$), Liu $= 2.55$ ($2.7\text{ dec}/R_E$).
   - **Empirical VAP loss ($\tau \sim 15\text{--}22$ d):** Ozeke $= 2.40$ ($3.4\text{ dec}/R_E$), BA2000 $= 2.52$ ($4.4\text{ dec}/R_E$), Liu $= 3.20$ ($3.3\text{ dec}/R_E$).

3. **Main-Phase Dropout Phase-Locking & Sensitivity (8-day storm windows, $\mu = 2224$ MeV/G):**
   - **Mar 2015:** `drop=0h`: Oz $2.25$ / BA $2.33$ / Liu $3.34$; **`drop=24h`**: Oz **$2.85$** / BA **$2.84$** / Liu $3.61$; `drop=36h`: Oz $2.94$ / BA $2.92$ / Liu $3.68$.
   - **Jun 2015:** `drop=0h`: Oz $2.27$ / BA $2.33$ / Liu $3.40$; `drop=24h`: Oz $2.54$ / BA $2.55$ / Liu $3.56$; `drop=36h`: Oz $3.14$ / BA $3.09$ / Liu $3.83$.
   - **Sep 2017:** `drop=0h`: Oz $2.18$ / BA $2.26$ / Liu $3.35$; `drop=24h`: Oz $2.25$ / BA $2.30$ / Liu $3.43$; `drop=36h`: Oz $2.36$ / BA $2.39$ / Liu $3.55$.
   - **Oct 2003:** `drop=0h`: Oz $1.65$ / BA $1.85$ / Liu $2.89$; `drop=24h`: Oz $1.81$ / BA $1.96$ / Liu $3.05$; `drop=36h`: Oz $1.87$ / BA $2.01$ / Liu $3.13$.
   - **May 2024:** `drop=0h`: Oz $1.67$ / BA $1.86$ / Liu $2.92$; **`drop=24h`**: Oz **$1.75$** / BA **$1.92$** / Liu **$3.02$**; `drop=36h`: Oz $2.04$ / BA $2.15$ / Liu $3.26$.
   - **Sensitivity (`drop=24h`):** Turning empirical loss OFF shifts $L_{10^{-4}}$ by only $-0.074\,R_E$ in Mar 2015 ($2.847 \to 2.773$) and $-0.032\,R_E$ in May 2024 ($1.750 \to 1.718$). Scaling Ozeke $D_{LL}$ across its empirical $\times 3^{\pm 1}$ quartile scatter shifts Mar 2015 to $[2.362, 3.356]$ ($4.30\text{--}4.58\text{ dec}/R_E$) and May 2024 to $[1.412, 2.143]$ ($4.57\text{--}5.62\text{ dec}/R_E$). Adding an artificial $\tau_{\text{VLF}} = 0.5\text{ d}$ loss wall inside $L = 2.8$ moves Mar 2015 by only $+0.034\,R_E$ ($2.881$) but holds uncapped May 2024 back from $1.750$ to $2.547$ ($6.05\text{ dec}/R_E$).

4. **Controlled $Kp > 6$ ULF Diffusion Saturation Sweep (Module 4e, 8-day windows, $\mu = 2224$ MeV/G, `drop=24h`):** Uncapped extrapolation of Ozeke (2014) $D_{LL}^E \propto 10^{0.461 Kp}$ from its $Kp = 6$ calibration limit to $Kp = 9$ multiplies $D_{LL}^E$ by $10^{1.383} = 24.15\times$.

| $D_{LL}$ Model & Saturation Cap | Mar 2015 $L_{10^{-4}}$ (st [dec/$R_E$]) | Mar 2015 $\mathcal{S}_{\text{Oz}}(5\text{ d})$ | May 2024 $L_{10^{-4}}$ (st [dec/$R_E$]) | May 2024 $\mathcal{S}_{\text{Oz}}(5\text{ d})$ |
|---|---:|---:|---:|---:|
| Ozeke (2014) uncapped ($Kp \le 9$) | $2.847$ ($4.38$) | $4.464\times 10^{-5}$ | $1.750$ ($5.15$) | $2.526\times 10^{-4}$ |
| Ozeke $Kp_{\text{sat}} = 8.0$ | $2.847$ ($4.38$) | $4.464\times 10^{-5}$ | $1.930$ ($4.89$) | $1.456\times 10^{-4}$ |
| Ozeke $Kp_{\text{sat}} = 7.5$ | $2.847$ ($4.38$) | $4.015\times 10^{-5}$ | $2.065$ ($4.72$) | $9.781\times 10^{-5}$ |
| Ozeke $Kp_{\text{sat}} = 7.0$ | $2.847$ ($4.38$) | $2.868\times 10^{-5}$ | $2.213$ ($4.54$) | $6.281\times 10^{-5}$ |
| Ozeke $Kp_{\text{sat}} = 6.0$ (calibration edge) | $2.872$ ($4.35$) | $1.679\times 10^{-5}$ | $2.513$ ($4.33$) | $2.580\times 10^{-5}$ |
| BA2000 $Kp_{\text{sat}} = 7.0$ / $6.0$ | $2.844$ / $2.869$ | — | $2.311$ / $2.563$ | — |
| Ali et al. (2016) uncapped / $Kp_{\text{sat}} = 6.0$ / $5.0$ | $4.008$ / $4.017$ / $4.073$ | — | $3.416$ / $3.828$ / $4.031$ | — |
| Liu et al. (2016) uncapped ($\mu$-dependent) | $3.614$ ($4.36$) | — | $3.020$ ($4.07$) | — |

Because March 2015's $Kp > 6$ interval coincides with the 24 h main-phase dropout, capping $Kp_{\text{sat}} \in [6, 9]$ leaves March 2015 locked at $2.85\text{--}2.87$, whereas May 2024's sustained post-dropout $Kp = 7\text{--}9$ driving retracts from $1.750$ to $2.213\text{--}2.513$ (Ozeke) and $2.311\text{--}2.563$ (BA2000).

### Module 5b: Storm-Time Ring-Current $Dst$ Inflation ($L \leftrightarrow L^*$, Betatron Deceleration & Chorus Cutoff Shift)

Exact flux conservation $\Phi(r, Dst) = 2\pi R_E^2 \int_r^\infty B_{\text{eq}}(r', Dst)\,r'\,dr' = 2\pi B_E R_E^2 / L^*$ is verified against `scipy.integrate.quad` to max relative error **$1.48\times 10^{-16}$** (Model A) and **$2.16\times 10^{-16}$** (Model B). The DPS uniform-core null radius $r_{\text{crit}} = (B_E/|Dst|)^{1/3}$ is $5.19\,R_E$ (Mar 2015) and $4.23\,R_E$ (May 2024), while Model B maintains $B_{\text{eq}} > 35\text{ nT}$ everywhere on $r \in [1, 10]\,R_E$.

| Storm & Adiabatic $L^*$ | Model A $r(L^*, Dst)$ ($\Delta r$) | Model B $r(L^*, Dst)$ ($\Delta r$) | $B_{\text{eq}}/B_0$ (Mod A / B) | $E(\mu=2224\text{ MeV/G})$: Quiet $\to$ Mod A / Mod B [MeV] |
|---|---:|---:|---:|---:|
| **Mar 2015 ($Dst=-223\text{ nT}$)**, $L^*=2.0$ | $2.063$ ($+0.063$) | $2.054$ ($+0.054$) | $0.854 / 0.886$ | $8.92 \to 8.21\ (-8.0\%) / 8.37\ (-6.2\%)$ |
| Mar 2015 ($r_{\text{rc}}=4.5/4.5$), $L^*=2.4$ | $2.541$ ($+0.141$) | $2.504$ ($+0.104$) | $0.744 / 0.831$ | $6.67 \to 5.69\ (-14.7\%) / 6.04\ (-9.4\%)$ |
| Mar 2015, $L^*=2.8$ | $3.097$ ($+0.297$) | $2.977$ ($+0.177$) | $0.582 / 0.775$ | $5.20 \to 3.85\ (-25.8\%) / 4.52\ (-13.0\%)$ |
| Mar 2015, $L^*=3.2$ | $3.855$ ($+0.655$) | $3.475$ ($+0.275$) | $0.338 / 0.722$ | $4.17 \to 2.24\ (-46.3\%) / 3.47\ (-16.7\%)$ |
| **May 2024 ($Dst=-412\text{ nT}$)**, $L^*=2.0$ | $2.127$ ($+0.127$) | $2.102$ ($+0.102$) | $0.726 / 0.802$ | $8.92 \to 7.53\ (-15.6\%) / 7.93\ (-11.0\%)$ |
| May 2024 ($r_{\text{rc}}=3.8/4.0$), $L^*=2.4$ | $2.718$ ($+0.318$) | $2.597$ ($+0.197$) | $0.506 / 0.718$ | $6.67 \to 4.61\ (-30.9\%) / 5.58\ (-16.4\%)$ |
| May 2024, $L^*=2.8$ | $3.814$ ($+1.014$) | $3.133$ ($+0.333$) | $0.539 / 0.641$ | $5.20 \to 3.69\ (-28.9\%) / 4.07\ (-21.7\%)$ |
| May 2024, $L^*=3.2$ | $4.359$ ($+1.159$) | $3.711$ ($+0.511$) | $0.539 / 0.578$ | $4.17 \to 2.94\ (-29.4\%) / 3.06\ (-26.5\%)$ |

**Chorus Resonance Shift in Depressed $B_{\text{eq}}(r, Dst)$ ($\delta_{\text{dep}} = 3$, $E_{\text{src}} = 70\text{ keV}$):**

| Field Configuration | Physical $r_{\text{res}}$ [$R_E$] | Recovered $L^*_{\text{res}}$ | $B_{\text{eq}}/B_{\text{dip}}$ at $r=2.5$ | $f_{pe}/f_{ce}$ at $r=2.5$ | $D_{EE}/D_{EE,0}$ at $r=2.5$ |
|---|---:|---:|---:|---:|---:|
| Dipole ($Dst = 0\text{ nT}$) | $2.420$ | $2.420$ | $1.000$ | $1.487$ | $1.000$ |
| Mar 2015 ($-223\text{ nT}$, Mod A / Mod B) | $2.228 / 2.301$ | $2.144 / 2.222$ | $0.888 / 0.944$ | $1.674 / 1.575$ | $0.789 / 0.892$ |
| **May 2024 ($-412\text{ nT}$, Mod A / Mod B)** | **$2.117 / 2.236$** | **$1.992 / 2.112$** | **$0.794 / 0.913$** | **$1.874 / 1.630$** | **$0.630 / 0.833$** |

Thus at peak May 2024 $Dst$, ring-current inflation shifts fixed-$L^*$ shells outward by $+0.20\text{--}0.32\,R_E$ at $L^* = 2.4$ and $+0.33\text{--}1.01\,R_E$ at $L^* = 2.8$ (with recovery recoil back to $r = L^*$ as $Dst \to 0$), while pulling $f_{pe}/f_{ce}(2.5)$ comfortably inside the Goldilocks window ($1.63\text{--}1.87$) and opening local chorus acceleration down to $r_{\text{res}} = 2.12\text{--}2.24\,R_E$ ($L^*_{\text{res}} = 1.99\text{--}2.11$ post-recovery).

### Module 6: Native Conservative 2D $(L, \ln\mu)$ Fokker-Planck Validation, $Kp_{\text{sat}}$ Sweep & Grid Convergence

1. **Exact Discrete Phase-Space Mass Conservation (Module 6a):** Under zero-flux boundaries and zero loss over 20 Strang-split steps in $(L, \ln\mu)$, total discrete phase-space integral $\sum L_i^{-2} \mu_j^{3/2} f_{ij}$ is conserved to relative drift **$2.97\times 10^{-15}$**.

2. **Coupled 2D $(L, \ln\mu)$ Validation & $Kp_{\text{sat}}$ Sweep (Module 6b; 5-day GFZ $Kp$, 24 h dropout, eroded-inner-trough depletion $\delta_{\text{dep}} = 3$ for May 2024):**

| Run (5-day GFZ $Kp$, 24 h dropout) | $L_{10^{-4}}(2.0 / 3.4 / 5.2\text{ MeV})$ | Steepness $3.4\text{ MeV}$ [dec/$R_E$] | PSD ($M=888$ MeV/G) Peak $L$ (Peak/Edge) | $J_{3.4}(L=2.5)$ [arb.] |
|---|---:|---:|---:|---:|
| Mar 2015 \| Ozeke \| Radial-only | $2.76 / 2.73 / 2.75$ | $6.2$ | $6.00$ ($1.0\times$, monotonic) | $5.33\times 10^{-11}$ |
| Mar 2015 \| Ozeke \| Full 2D | $2.11 / 2.23 / 2.60$ | $4.5$ | $4.90$ ($3.3\times$, outer peak) | $5.68\times 10^{-5}$ |
| Mar 2015 \| Liu \| Full 2D | $2.13 / 2.27 / 2.56$ | $4.9$ | $5.00$ ($4.1\times$, outer peak) | $3.09\times 10^{-5}$ |
| May 2024 \| Ozeke \| Radial-only | $1.64 / 1.55 / 1.54$ | $7.3$ | $6.00$ ($1.0\times$, monotonic) | $5.40\times 10^{-2}$ |
| May 2024 \| Ozeke \| Chorus-only | $2.20 / 2.25 / 2.30$ | $8.9$ | $5.95$ ($8.0\times 10^{12}\times$) | $4.04\times 10^{-1}$ |
| May 2024 \| Ozeke uncapped \| Full 2D | $1.57 / 1.57 / 1.59$ | $6.7$ | $3.80$ ($4.6\times$, interior peak) | $6.04\times 10^{-1}$ |
| May 2024 \| Ozeke $Kp_{\text{sat}}=8.0$ \| Full 2D | $1.67 / 1.68 / 1.71$ | $6.7$ | $3.80$ ($4.6\times$, interior peak) | $5.01\times 10^{-1}$ |
| May 2024 \| Ozeke $Kp_{\text{sat}}=7.5$ \| Full 2D | $1.75 / 1.76 / 1.79$ | $6.9$ | $3.85$ ($4.5\times$, interior peak) | $4.58\times 10^{-1}$ |
| May 2024 \| Ozeke $Kp_{\text{sat}}=7.0$ \| Rad-only | $2.05 / 2.01 / 2.00$ | $7.0$ | $6.00$ ($1.0\times$, monotonic) | $1.13\times 10^{-3}$ |
| **May 2024 \| Ozeke $Kp_{\text{sat}}=7.0$ \| Full 2D** | **$1.82 / 1.84 / 1.87$** | **$7.2$** | **$3.85$ ($4.5\times$, interior peak)** | **$4.31\times 10^{-1}$** |
| May 2024 \| Ozeke $Kp_{\text{sat}}=6.0$ \| Rad-only | $2.41 / 2.36 / 2.36$ | $6.2$ | $6.00$ ($1.0\times$, monotonic) | $2.65\times 10^{-6}$ |
| **May 2024 \| Ozeke $Kp_{\text{sat}}=6.0$ \| Full 2D** | **$1.94 / 1.97 / 2.00$** | **$7.7$** | **$3.80$ ($4.3\times$, interior peak)** | **$4.03\times 10^{-1}$** |
| May 2024 \| BA2000 $Kp_{\text{sat}}=7.0$ \| Full 2D | $1.99 / 2.01 / 2.04$ | $7.8$ | $3.80$ ($4.9\times$, interior peak) | $4.24\times 10^{-1}$ |
| May 2024 \| Ali $Kp_{\text{sat}}=6.0$ \| Full 2D | $2.18 / 2.23 / 2.27$ | $8.4$ | $3.70$ ($4.9\times$, interior peak) | $4.03\times 10^{-1}$ |
| May 2024 \| Liu \| Radial-only | $2.15 / 2.41 / 2.73$ | $5.7$ | $6.00$ ($1.0\times$, monotonic) | $7.73\times 10^{-8}$ |
| **May 2024 \| Liu \| Full 2D** | **$1.91 / 2.02 / 2.12$** | **$7.8$** | **$3.70$ ($4.6\times$, interior peak)** | **$3.98\times 10^{-1}$** |

Key 2D diagnostics verified directly:
- **May 2024 / Mar 2015 $3.4$ MeV flux surge at $L = 2.5$ (Ozeke Full 2D):** **$10{,}625\times$** (matching Miyoshi et al. 2026's $>5000\times$ surge).
- **2D stepping-stone synergy (May 2024, uncapped Ozeke, $3.4$ MeV at $L=2.5$):** Full 2D exceeds Radial-only by **$11.2\times$** and exceeds Chorus-only by **$1.49\times$**.
- **Strengthening chorus requirement under ULF saturation:** Full 2D / Radial-only $3.4$ MeV boost at $L = 2.5$ rises from $11.2\times$ (uncapped Ozeke) to **$381.2\times$ ($Kp_{\text{sat}} = 7.0$)**, **$1.52\times 10^{5}\times$ ($Kp_{\text{sat}} = 6.0$)**, and **$5.15\times 10^{6}\times$ (Liu 2016)**, while the interior PSD peak at $M = 888$ MeV/G remains robustly locked at $L = 3.70\text{--}3.85$ ($4.3\text{--}4.9\times$) across all models.

3. **2D Grid & Timestep Refinement Convergence Check (Module 6c; Standard `97×81, sub=3` vs. Fine `193×161, sub=6`, simultaneous $2\times$ refinement in $L$, $\ln\mu$, and $\Delta t$):**

| Case | Grid & Timestep | $L_{10^{-4}}(2.0/3.4/5.2\text{ MeV})$ | Steepness $3.4$ MeV [dec/$R_E$] | PSD ($M=888$) Peak $L$ (Ratio) | $J_{3.4}(2.5)$ | Max Rel Diff ($L_{3.4}$ / st / $L_{\text{pk}}$ / $J$) |
|---|---|---:|---:|---:|---:|---:|
| May 2024 Oz Uncapped | Standard ($97\times 81, \text{sub}=3$) | $1.567 / 1.572 / 1.589$ | $6.68$ | $3.800$ ($4.63\times$) | $6.038\times 10^{-1}$ | — |
| May 2024 Oz Uncapped | Fine ($193\times 161, \text{sub}=6$) | $1.579 / 1.586 / 1.604$ | $6.76$ | $3.800$ ($4.64\times$) | $6.055\times 10^{-1}$ | **$0.88\% / 1.28\% / 0.00\% / 0.27\%$** |
| May 2024 Oz $Kp_{\text{sat}}=7$ | Standard ($97\times 81, \text{sub}=3$) | $1.821 / 1.836 / 1.866$ | $7.20$ | $3.850$ ($4.45\times$) | $4.305\times 10^{-1}$ | — |
| May 2024 Oz $Kp_{\text{sat}}=7$ | Fine ($193\times 161, \text{sub}=6$) | $1.835 / 1.852 / 1.883$ | $7.29$ | $3.850$ ($4.46\times$) | $4.313\times 10^{-1}$ | **$0.86\% / 1.22\% / 0.00\% / 0.17\%$** |

### Module 7: Complete Three-Regime Phase Diagram (Uncapped Ozeke, Capped Ozeke $Kp_{\text{sat}}=6.0$, and Liu 2016)

| Scenario | $E$ [MeV] | $Kp$ | $\Delta t$ [d] | $\delta_{\text{dep}}$ | Ozeke Uncapped: $L_{\text{diff}} / L_{\text{loss}} / L_{\text{cho}} \to L_{\text{edge}}$ (Regime) | Ozeke $Kp_{\text{sat}}=6$: $L_{\text{diff}} / L_{\text{loss}} / L_{\text{cho}} \to L_{\text{edge}}$ (Regime) | Liu 2016: $L_{\text{diff}} / L_{\text{loss}} / L_{\text{cho}} \to L_{\text{edge}}$ (Regime) |
|---|---:|---:|---:|---:|---|---|---|
| Quiet (20 d) | 0.5 | 2.0 | 20 | 1 | $3.33 / 3.94 / \infty \to 3.94$ (**II: Loss**) | $3.33 / 3.94 / \infty \to 3.94$ (**II: Loss**) | $2.58 / 3.49 / \infty \to 3.49$ (**II: Loss**) |
| Quiet (20 d) | 5.2 | 2.0 | 20 | 1 | $3.33 / 2.87 / \infty \to 3.33$ (**I: Diff**) | $3.33 / 2.87 / \infty \to 3.33$ (**I: Diff**) | $3.87 / 3.22 / \infty \to 3.87$ (**I: Diff**) |
| Multi-mo quiet | 5.2 | 1.5 | 180 | 1 | $2.58 / 2.98 / \infty \to 2.98$ (**II: Loss**) | $2.58 / 2.98 / \infty \to 2.98$ (**II: Loss**) | $2.74 / 3.26 / \infty \to 3.26$ (**II: Loss**) |
| Mod storm (2 d) | 0.5 | 5.5 | 2 | 1 | $2.69 / 3.08 / 3.07 \to 3.07$ (**II: Loss**) | $2.69 / 3.08 / 3.07 \to 3.07$ (**II: Loss**) | $2.60 / 3.04 / 3.07 \to 3.04$ (**II: Loss**) |
| Mod storm (2 d) | 5.2 | 5.5 | 2 | 1 | $2.69 / 2.30 / \infty \to 2.69$ (**I: Diff**) | $2.69 / 2.30 / \infty \to 2.69$ (**I: Diff**) | $3.90 / 3.29 / \infty \to 3.90$ (**I: Diff**) |
| VAP storm (1 d) | 5.2 | 6.2 | 1 | 1 | $2.67 / 2.08 / \infty \to 2.67$ (**I: Diff**) | $2.76 / 2.16 / \infty \to 2.76$ (**I: Diff**) | $4.04 / 3.03 / \infty \to 4.04$ (**I: Diff**) |
| Superstorm (2 d) | 3.4 | 8.5 | 2 | 3 | $1.53 / 1.05 / 2.42 \to 1.53$ (**IIIa: ULF**) | $2.47 / 2.17 / 2.42 \to 2.42$ (**IIIb: Chorus**) | $2.47 / 2.08 / 2.42 \to 2.42$ (**IIIb: Chorus**) |
| Superstorm (2 d) | 5.2 | 8.5 | 2 | 3 | $1.53 / 1.05 / 2.42 \to 1.53$ (**IIIa: ULF**) | $2.47 / 2.14 / 2.42 \to 2.42$ (**IIIb: Chorus**) | $2.73 / 2.31 / 2.42 \to 2.42$ (**IIIb: Chorus**) |

For a 2-day $Kp = 8.5, \delta_{\text{dep}} = 3$ superstorm, Ozeke (2014) crosses cleanly from Regime IIIa to Regime IIIb at **$Kp_{\text{sat}}^{\text{crit}} = 6.11$**.

---

## Sources

### Full-Text Articles & Archival Datasets Directly Opened and Read
1. **Ozeke, L. G., Mann, I. R., Murphy, K. R., Jonathan Rae, I., & Milling, D. K. (2014).** *Analytic expressions for ULF wave radiation belt radial diffusion coefficients.* JGR: Space Physics, 119, 1587–1605. DOI: `10.1002/2013JA019204` · <https://doi.org/10.1002/2013JA019204> (full text via PMC4497482).
2. **Ozeke, L. G., Mann, I. R., Murphy, K. R., Degeling, A. W., Claudepierre, S. G., & Spence, H. E. (2018).** *Explaining the apparent impenetrable barrier to ultra-relativistic electrons in the outer Van Allen belt.* Nature Communications, 9, 1844. DOI: `10.1038/s41467-018-04162-3` · <https://www.nature.com/articles/s41467-018-04162-3> (full text via PMC5945634).
3. **Baker, D. N., Jaynes, A. N., Kanekal, S. G., et al. (2016).** *Highly relativistic radiation belt electron acceleration, transport, and loss: Large solar storm events of March and June 2015.* JGR: Space Physics, 121, 6647–6660. DOI: `10.1002/2016JA022502` · <https://doi.org/10.1002/2016JA022502> (full text via PMC5101849).
4. **Baker, D. N., Hoxie, V., Zhao, H., et al. (2019).** *Multiyear Measurements of Radiation Belt Electrons: Acceleration, Transport, and Loss.* JGR: Space Physics, 124, 2588–2602. DOI: `10.1029/2018JA026259` · <https://doi.org/10.1029/2018JA026259> (full text via PMC6582599).
5. **Baker, D. N. (2021).** *Wave–particle interaction effects in the Van Allen belts.* Earth, Planets and Space, 73, 189. DOI: `10.1186/s40623-021-01508-y` · <https://doi.org/10.1186/s40623-021-01508-y> (full text via PMC8550337).
6. **Claudepierre, S. G., Ma, Q., Bortnik, J., O'Brien, T. P., Fennell, J. F., & Blake, J. B. (2020a).** *Empirically Estimated Electron Lifetimes in the Earth's Radiation Belts: Van Allen Probe Observations.* GRL, 47, e2019GL086053. DOI: `10.1029/2019GL086053` · <https://doi.org/10.1029/2019GL086053> (full text via PMC7375131).
7. **Claudepierre, S. G., Ma, Q., Bortnik, J., O'Brien, T. P., Fennell, J. F., & Blake, J. B. (2020b).** *Empirically Estimated Electron Lifetimes in the Earth's Radiation Belts: Comparison With Theory.* GRL, 47, e2019GL086056. DOI: `10.1029/2019GL086056` · <https://doi.org/10.1029/2019GL086056> (full text via PMC7375138).
8. **Claudepierre, S. G., Ma, Q., & Bortnik, J. (2022).** *Quantifying Radiation Belt Electron Loss Processes at $L < 4$.* JGR: Space Physics, 127, e2022JA030756. DOI: `10.1029/2022JA030756` · <https://doi.org/10.1029/2022JA030756> (full text via PMC10078220).
9. **Allison, H. J., & Shprits, Y. Y. (2020).** *Local heating of radiation belt electrons to ultra-relativistic energies.* Nature Communications, 11, 4533. DOI: `10.1038/s41467-020-18053-z` · <https://doi.org/10.1038/s41467-020-18053-z> (full text via PMC7483540).
10. **Mourenas, D., Artemyev, A. V., Zhang, X.-J., & Angelopoulos, V. (2022).** *Extreme Energy Spectra of Relativistic Electron Flux in the Outer Radiation Belt.* JGR: Space Physics, 127, e2022JA031038. DOI: `10.1029/2022JA031038` · <https://doi.org/10.1029/2022JA031038> (full text via PMC9788025).
11. **Mourenas, D., Agapitov, O., Artemyev, A. V., & Zhang, X.-J. (2022).** *A Climatology of Long-Duration High 2-MeV Electron Flux Periods in the Outer Radiation Belt.* JGR: Space Physics, 127, e2022JA030661. DOI: `10.1029/2022JA030661` · <https://doi.org/10.1029/2022JA030661> (full text via PMC9541471).
12. **Jaynes, A. N., Ali, A. F., Elkington, S. R., et al. (2018).** *Fast Diffusion of Ultrarelativistic Electrons in the Outer Radiation Belt: 17 March 2015 Storm Event.* GRL, 45, 10874–10882. DOI: `10.1029/2018GL079786` · <https://doi.org/10.1029/2018GL079786> (full text via PMC6472651).
13. **Shprits, Y. Y., Drozdov, A. Y., Spasojevic, M., et al. (2016).** *Wave-induced loss of ultra-relativistic electrons in the Van Allen radiation belts.* Nature Communications, 7, 12883. DOI: `10.1038/ncomms12883` · <https://doi.org/10.1038/ncomms12883> (full text via PMC5052794).
14. **Wang, D., & Shprits, Y. Y. (2019).** *On How High-Latitude Chorus Waves Tip the Balance Between Acceleration and Loss of Relativistic Electrons.* GRL, 46, 7945–7954. DOI: `10.1029/2019GL082681` · <https://doi.org/10.1029/2019GL082681> (full text via PMC6851667).
15. **Pakhotin, I. P., Drozdov, A. Y., Shprits, Y. Y., et al. (2014).** *Simulation of high-energy radiation belt electron fluxes using NARMAX-VERB coupled codes.* JGR: Space Physics, 119, 8073–8086. DOI: `10.1002/2014JA020238` · <https://doi.org/10.1002/2014JA020238> (full text via PMC4497480).
16. **Zhang, Z., Fu, S., Ma, Q., et al. (2025).** *Competing mechanisms of radial and local diffusion in radiation belt electron dynamics.* Scientific Reports, 15, 40038. DOI: `10.1038/s41598-025-23908-w` · <https://doi.org/10.1038/s41598-025-23908-w> (full text via PMC12618941; verified Liu et al. 2016 and Sheeley et al. 2001 formulas).
17. **Drozdov, A. Y., Allison, H. J., Shprits, Y. Y., et al. (2022).** *Depletions of Multi-MeV Electrons and Their Association to Minima in Phase Space Density.* GRL, 49, e2021GL097620. DOI: `10.1029/2021GL097620` · <https://doi.org/10.1029/2021GL097620> (full text via PMC9286695).
18. **Horne, R. B., Phillips, M. W., Glauert, S. A., et al. (2018).** *Realistic Worst Case for a Severe Space Weather Event Driven by a Fast Solar Wind Stream.* Space Weather, 16, 1202–1215. DOI: `10.1029/2018SW001948` · <https://doi.org/10.1029/2018SW001948> (full text via PMC6473668).
19. **GFZ German Research Centre for Geosciences (Matzka et al. 2021).** *3-hourly Geomagnetic $Kp$ Index Archive (`Kp_ap_since_1932.txt`, CC BY 4.0).* <https://kp.gfz.de/app/files/Kp_ap_since_1932.txt>.

### Publisher Metadata, Abstracts & Foundational Parameterizations Consulted
20. **Baker, D. N., Jaynes, A. N., Hoxie, V. C., et al. (2014).** *An impenetrable barrier to ultrarelativistic electrons in the Van Allen radiation belts.* Nature, 515, 531–534. DOI: `10.1038/nature13956` · <https://www.nature.com/articles/nature13956>.
21. **Sun, H., et al. (2025/2026).** *Violation of the Impenetrable Barrier: MSS-1 and Arase Observations of MeV Electrons in the Inner Radiation Belt During the May 2024 Geomagnetic Storm.* JGR: Space Physics, 131. DOI: `10.1029/2025JA034419` · <https://doi.org/10.1029/2025JA034419>.
22. **Miyoshi, Y., et al. (2026).** *Local Acceleration of Multi-MeV Electrons Inside Earth's Impenetrable Barrier During the May 2024 Superstorm.* Geophysical Research Letters. DOI: `10.1029/2026GL125879` · <https://doi.org/10.1029/2026GL125879>.
23. **Pierrard, V., et al. (2024).** *The Dynamic Radiation Belt Response to the May 2024 Superstorm.* Universe, 10, 391. DOI: `10.3390/universe10100391` · <https://doi.org/10.3390/universe10100391>.
24. **Li, X., et al. (2025).** *New Radiation Belts Created by the May 2024 Superstorm Observed by CIRBE/REPTile-2.* JGR: Space Physics, 130, e2024JA033504. DOI: `10.1029/2024JA033504` · <https://doi.org/10.1029/2024JA033504>.
25. **Ali, A. F., Malaspina, D. M., & Elkington, S. R. (2016).** *Electric and magnetic radial diffusion coefficients using the Van Allen Probes data.* JGR: Space Physics, 121, 9586–9607. DOI: `10.1002/2016JA023002` · <https://doi.org/10.1002/2016JA023002>.
26. **Kim, H.-J., & Chan, A. A. (1997).** *Fully adiabatic changes in storm time relativistic electron fluxes.* JGR, 102(A10), 22107–22116. DOI: `10.1029/97JA01814` · <https://doi.org/10.1029/97JA01814>.

*(Foundational textbook/classical relations and empirical parameterizations—Roederer 1970 [`10.1007/978-3-642-49300-3`], Dessler & Parker 1959 [`10.1029/JZ064i012p02239`], Sckopke 1966 [`10.1029/JZ071i013p03125`], Brautigam & Albert 2000 [`10.1029/1999JA900344`], Carpenter & Anderson 1992, O'Brien & Moldwin 2003 [`10.1029/2002GL016007`], Sheeley et al. 2001, Subbotin et al. 2011, Spasojevic et al. 2015, Liu et al. 2016 [`10.1002/2015JA021691`], Orlova et al. 2016, and Summers 2005—were verified directly through Crossref metadata and the opened full-text papers #1, #2, #6–8, #10, #14–16, and #26 above.)*

---

## Comparison with known results

0. **Prior submissions (`earlier_submissions.json`):** None (`[]`).

1. **Baker et al. (2014, 2016, 2019) & Foster et al. (2016, 2020):**
   - Our analytical and 2D results reproduce the Baker et al. (2014) $\gtrsim 4$-decade cliff over $\Delta L = 0.5\,R_E$ near $L \approx 2.8$ ($4.3\text{--}6.9\text{ dec}/R_E$ across fixed-$\mu$ and fixed-$E$ models) without invoking an anthropogenic VLF loss wall or multi-year electrostatic diffusion timescales.
   - Contrary to the hypothesis that linear VLF transmitter pitch-angle scattering enforces the $L = 2.8$ cliff during storms, Theorem 4 establishes the strict timescale bound $\tau_{\text{VLF}} \lesssim 2\Delta t / K \approx 0.43\text{ d}$ at $5.2$ MeV; even an artificially strong $\tau_{\text{VLF}} = 0.5\text{ d}$ wall shifts March 2015 by only $+0.034\,R_E$ (nonlinear VLF suppression of chorus growth inside $L = 2.8$ proposed by Foster et al. 2020 remains an intriguing secondary effect outside quasilinear theory).
   - Our coupled 2D March 2015 simulation reproduces the energy-dependent inner edge ($L_{10^{-4}} = 2.11/2.23/2.60$ at $2.0/3.4/5.2$ MeV), consistent with Baker et al. (2016)'s finding that $<3$ MeV penetrated farther inward than $>5\text{--}7$ MeV.

2. **Ozeke et al. (2018), Brautigam & Albert (2000), Ali et al. (2016) & Liu et al. (2016):**
   - We confirm Ozeke et al. (2018)'s core insight that single-storm ultrarelativistic barriers ($E \gtrsim 5$ MeV) are deeply diffusion-limited ($\mathrm{Da}_K \ll 1$; removing loss shifts March 2015 by only $0.074\,R_E$) and that steep $D_{LL} \propto L^{8\text{--}10}$ naturally creates a sharp cliff.
   - We advance beyond Ozeke et al. (2018) in five concrete ways: (i) proving closed-form analytical laws (exact Theorems 1 & 3, exact $X_{\text{Oz}}$ via $E_1$, Liouville-Green Theorems 2 & 4, exact fixed-$\mu \to$ fixed-$E$ adiabatic steepness identity, and barrier elasticity $-1/(n_{\text{eff}}-2)$); (ii) proving the **Multi-Storm Memory-Reset Theorem**, showing that Ozeke et al. (2018)'s 20-month simulation implicitly relied on empirical $\tau \sim 15\text{--}22\text{ d}$ multi-MeV loss to prevent cumulative multi-storm creep to $L = 1.67\text{--}1.96$; (iii) quantifying **Main-Phase Dropout Phase-Locking** across five historical storms; (iv) exposing the **$Kp > 6$ ULF extrapolation artifact**: uncapped Ozeke (2014) inflates $D_{LL}^E$ by $24.15\times$ between $Kp = 6$ and $9$, pushing May 2024 artificially down to $L \approx 1.57$, whereas realistic ULF saturation ($Kp_{\text{sat}} = 6\text{--}7.5$) or Van Allen Probes / THEMIS $D_{LL}$ fits (Ali et al. 2016; Liu et al. 2016) bring the inner edge into quantitative accord with the observed May 2024 $>2$ MeV cutoff near $L \approx 2.0\text{--}2.4$ while dramatically strengthening the requirement for local chorus acceleration; and (v) upgrading from 1D radial diffusion to a mass-conserving, grid-converged native $(L, \ln\mu)$ 2D Fokker-Planck solver.

3. **Claudepierre et al. (2020a, 2020b, 2022) & Orlova et al. (2016):**
   - Our Module 3 Summers (2005) benchmark reproduces their $0.5\text{--}2$ MeV hiss lifetimes ($1.8\text{--}28.2\text{ d}$ at $L = 3, 40\text{ pT}$) and quantifies why standard $100\text{--}2000\text{ Hz}$ parallel hiss alone ($\tau \approx 237.5\text{ d}$ at $5.2$ MeV) cannot reset multi-month diffusive creep on the 20-month VAP epoch ($L = 1.79\text{--}2.07$), whereas empirical VAP lifetimes ($\tau \sim 15\text{--}22\text{ d}$, reflecting low-frequency/oblique hiss, LGW, and EMIC loss) enforce $\mathrm{Da}_{\text{path}} \approx 1.44\text{--}1.50$ and maintain the long-term barrier near $L \approx 2.40\text{--}3.20$.

4. **Allison & Shprits (2020), Mourenas et al. (2022), Sun et al. (2025/2026), Miyoshi et al. (2026), Pierrard et al. (2024), Li et al. (2025), Roederer (1970) & Kim & Chan (1997):**
   - Combining Mourenas et al. (2022)'s chorus heating scaling with Sheeley et al. (2001)'s trough density reveals the exact $L^0 \delta_{\text{dep}}^{3/2}$ cancellation and the relativistic cyclotron-resonance lower cutoff $L_{\text{res}} = 1.40\,\delta_{\text{dep}}^{1/2} \approx 2.42$ ($\delta_{\text{dep}} = 3$), explaining why the May 2024 negative ionospheric storm + $51\text{--}54\text{ h}$ deep erosion uniquely crossed $\mathcal{C}_{\text{ch}}(3.4\text{ MeV}) = 2.36 > 1$ (whereas Mar/Jun 2015 and Sep 2017 stayed at $0.13\text{--}0.16$ under normal trough density) and why $>2$ MeV local acceleration halted near $L \approx 2.2\text{--}2.4$ despite $L_{pp} \approx 1.5\text{--}2.0$ (Pierrard et al. 2024; Sun et al. 2025/2026).
   - Our axisymmetric $Dst$ ring-current flux-conservation mapping (Module 5b) quantifies how $Dst = -412\text{ nT}$ expands $L^* = 2.4\text{--}2.8$ outward to $r = 2.60\text{--}3.81\,R_E$ with $-16\%$ to $-31\%$ betatron deceleration before recovery recoil back to $r = L^*$, while raising $f_{pe}/f_{ce}(2.5)$ to $1.63\text{--}1.87$ and shifting the instantaneous chorus resonance edge inward to $r_{\text{res}} = 2.12\text{--}2.24\,R_E$ ($L^*_{\text{res}} = 1.99\text{--}2.11$ post-recovery).
   - Our native $(L, \ln\mu)$ 2D May 2024 simulations reproduce Miyoshi et al. (2026)'s signature growing interior PSD peak at $M = 888$ MeV/G near $L = 3.70\text{--}3.85$ ($4.3\text{--}4.9\times$ above $L=6$) and $10{,}625\times$ multi-MeV surge across all $D_{LL}$ models and saturation caps, demonstrating that local chorus and ULF radial diffusion interact via **2D stepping-stone synergy** ($11.2\times$ over radial-only and $1.49\times$ over chorus-only under uncapped Ozeke), while under realistic $Kp > 6$ ULF saturation ($Kp_{\text{sat}} = 6\text{--}7$) or $\mu$-suppressed Liu (2016) diffusion, local chorus becomes strictly essential ($381\times$ to $5.15\times 10^6\times$ boost) to produce the observed May 2024 multi-MeV breach.

### Explicit Modeling Limitations and Open Directions
Our equatorial ($K = 0$), drift-averaged quasilinear 2D PDE omits (i) fully dynamical coupling of non-dipole 3D magnetic-field reconfiguration ($L \leftrightarrow L^*(t)$, asymmetric partial ring current, and dayside magnetopause compression) directly inside the time-dependent Fokker-Planck transport coefficients (quantified here via axisymmetric storm-peak $Dst$ mapping in Module 5b), (ii) full 3D pitch-angle dynamics ($K > 0$, mixed $D_{E\alpha}$, and EMIC low-$\alpha$ precipitation), (iii) coherent nonlinear chorus trapping and event-specific ULF/chorus wave power assimilation beyond statistical $Kp$ parameterizations, and (iv) nonlinear VLF-chorus interaction inside $L = 2.8$. Coupling 3D Tsyganenko/MHD magnetic fields with event-specific ULF and chorus observations during the May 2024 superstorm remains the next step toward full 3D closure.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-078 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
