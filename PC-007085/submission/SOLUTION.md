## Result

We establish quantitative, model-grounded answers to both open parts of **PC-7085** for thin magnetized active galactic nucleus (AGN) accretion disks ($H/R < 0.015$) by (A) solving the shock-capturing 1D Lagrangian nonlinear viscous-resistive magnetized warped shearing-box PDE coupled to a global first-order conservation boundary-value problem (BVP) in Kerr spacetime across $H/R \in [0.001, 0.05]$, $a \in [0.50, 0.99]$, $\alpha \in [0.005, 0.10]$, and net vertical plasma beta $\beta_z \in [3, \infty]$, and (B) performing strictly fixed-$\dot{M}$ Page–Thorne relativistic-flux modeling with Euclidean 3D ray-occluded Lambertian radiosity, precession variability, and broad-line region (BLR) / dusty-torus reprocessing for a fiducial $M_{\rm BH} = 10^8\,M_\odot$, $a = 0.9375$, $L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN comparing a flat aligned disk against **BVP-solved connected warps genuinely in the $H/R < 0.015$ regime** ($H/R = 0.010, 0.005$) and **explicitly prescribed torn-disk geometries** ($R_{\rm tear} = 20, 60\,r_g$; $\theta_0 = 45^\circ, 65^\circ$).

### Part A — Tearing vs. Connected Warp for Thin Magnetized AGN Disks ($H/R < 0.015$)

1. **Critical Vertical Plasma Beta & Linear $Q_2(0)$ Suppression Ratios:**
   Extending Paris & Ogilvie (2018) to viscous-resistive MHD, the ground Sturm–Liouville mode ($\mu_1 = 3.3639$, carrying $d_1^2 = 94.20\%$ of total linear warp forcing, viscous eigenvalue $\kappa_1 = 1.1384$) yields an analytic magnetic-detuning threshold at Keplerian shear ($q = 3/2$):
   $$\beta_{z,\mathrm{crit}}(\alpha) = \frac{5\mu_1\sqrt{2/\pi}}{2\kappa_1\,\alpha} \approx \frac{5.89}{\alpha} \qquad (\beta_{z,\mathrm{crit}} \approx 196.5 \text{ at } \alpha = 0.03,\; 589 \text{ at } \alpha = 0.01).$$
   For $\beta_z \lesssim \beta_{z,\mathrm{crit}}(\alpha)$, vertical magnetic tension lifts the Keplerian epicyclic resonance. At $\alpha = 0.03, q = 1.5$ ($Q_2^{\rm hydro} = 8.3839$), converged Chebyshev linear viscous-resistive solutions give:
   - At $\mathrm{Pm} = 1$ ($\eta_m = \alpha = 0.03$): $Q_2(0)$ drops from $8.384$ ($\beta_z = 10^6$) to $1.518$ (**$5.5\times$ drop**) at $\beta_z = 100$, $0.240$ (**$34.9\times$ drop**) at $\beta_z = 30$, $0.066$ (**$126.4\times$ drop**) at $\beta_z = 10$, and $0.039$ (**$214.0\times$ drop**) at $\beta_z = 3$.
   - At ideal MHD ($\eta_m = 0$): $Q_2(0)$ drops by **$5.6\times$** ($\beta_z = 100$, $Q_2 = 1.495$), **$38.5\times$** ($\beta_z = 30$, $Q_2 = 0.218$), **$142.7\times$** ($\beta_z = 10$, $Q_2 = 0.059$), and **$240.7\times$** ($\beta_z = 3$, $Q_2 = 0.035$).
   Simultaneously, the dispersive coefficient $Q_3(0)$ flips sign from $+0.370$ (hydro) to large negative values ($-3.328$ at $\beta_z=300$, $-2.652$ at $\beta_z=100$, $-0.941$ at $\beta_z=30$, $-0.267$ at $\beta_z=10$ for $\mathrm{Pm}=1$), establishing $|Q_3| \gg Q_2$.

2. **Resolution of the Nonlinear 1D PDE vs. Galerkin $Q_2(\psi)$ Physics ($\mathrm{He}_3$ $2\Omega$ Acoustic Resonance):**
   In an isothermal vertically stratified disk ($\rho_0 \propto e^{-z_0^2/2}$), odd vertical acoustic eigenmodes $\mathrm{He}_{2k+1}(z_0)$ have exact frequencies $\omega_{2k+1} = \sqrt{2k+2}\,\Omega$. While the homologous breathing mode ($k=0, \mathrm{He}_1 = z_0$) has $\omega_1 = \sqrt{2}\,\Omega$, the first non-homologous mode ($k=1, \mathrm{He}_3 = z_0^3 - 3z_0$) has **$\omega_3 = 2\Omega$ — an exact $2\Omega$ resonance** with the quadratic $2\Omega$ vertical warp forcing. In unmagnetized Ogilvie & Latter (2013) disks, $v_{x,y} \propto z'$ and $B=0$, so the forcing is orthogonal to $\mathrm{He}_3$ and the single-vertical-mode ($N_v = 1$) homologous ansatz is exact. In magnetized disks, Sturm–Liouville horizontal velocities $u_i(z_0)$ and Lorentz pressures couple strongly to $\mathrm{He}_3$, exciting it to amplitude $a_3 \propto |Q_3|\psi^2/\alpha$ and adding a positive nonlinear viscous increment $\Delta Q_2 \propto +|Q_3|^2 \psi^2/\alpha$.
   - Expanding the Galerkin solver to $N_v = 3\text{–}5$ vertical modes resolves this resonance across parameter space: against the pure unmodified Navier–Stokes 1D PDE ($C_q = 0$, with exact Nyquist projection $Q_{\rm nyq}$ and zero artificial Nyquist dissipation), $N_v = 5$ agrees on $Q_2$ to **$0.2\%\text{–}0.6\%$** at $(\alpha=0.03, \beta_z=30)$ across $\psi \in [0.05, 0.30]$ (at $\psi=0.25$: $0.30231$ vs. PDE $0.30054$, $+0.6\%$, compared to old $N_v = 1$ $0.20331$, $-32.4\%$; without shock capturing, physical acoustic shock breaking $J \to 0$ sets in between $\psi=0.30$ and $0.325$), **$0.5\%\text{–}0.8\%$** at $(\alpha=0.03, \beta_z=100)$ (vs. old $N_v=1$ $-13.0\%$ at $\psi=0.15$), and **$-3.3\%\text{–}+1.0\%$** at $(\alpha=0.01, \beta_z=30)$ across $\psi \in [0.03, 0.22]$ (vs. old $N_v=1$ $-49.3\%$ at $\psi=0.22$). Direct numerical scaling fits at $\beta_z=30$ ($\mathrm{Pm}=1$ consistently throughout) confirm $a_3 \propto \psi^{1.999}\alpha^{-1.012}$ and $\Delta Q_2 \propto \psi^{2.000}\alpha^{-1.057}$ (analytic: $\psi^2\alpha^{-1}$).
   - All magnetized torque curves in **Tables A1 and A2** are computed **directly from the shock-capturing 1D Lagrangian viscous-resistive MHD PDE** (exact $Q_{\rm nyq}$ Nyquist projection with zero artificial Nyquist dissipation, vertical domain $z_h = 3.5$, and grid-convergent von Neumann–Richtmyer shock-capturing bulk viscosity $C_q = 3.5$ modeling physical upper-atmosphere $\mathrm{He}_3$ acoustic shock dissipation), strictly beyond the maximum warp amplitude $\psi_{\max}$ attained in every global Kerr BVP (zero extrapolation and zero table-end truncation, verified in Block 4 by non-vacuous monotonic PCHIP tail extension for decreasing-$u(\psi)$ curves and 1-step $p_{\rm end}$ truncation for curves with interior $u(\psi)$ turnarounds). An expanded 18-run Block 2c audit across $\alpha \in \{0.03, 0.01, 0.005\}$, $\beta_z \in \{30, 100\}$, and $(N_z, N_t, C_q) \in \{(20, 16, 2.0), (20, 16, 3.5), (32, 20, 3.5)\}$ explicitly tracks the artificial-to-physical dissipation ratio $\mathcal{D}_{\rm sh}/(\mathcal{D}_{\rm visc}+\mathcal{D}_{\rm res})$ (which drops $\propto \Delta z_0^2$ under fixed-$C_q$ grid refinement) and establishes convergence bounds: $\theta_{\rm crit}$ is strictly invariant at $\alpha = 0.03$ (`CONNECTED ALL` at $\beta_z=30$, $\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.009/0.135$ at $32\times 20$; $60.0^\circ$ at $\beta_z=100$, $\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.039/0.237$), stays within $75^\circ\text{–}80^\circ$ at $(\alpha=0.01, \beta_z=30)$, $35^\circ\text{–}40^\circ$ at $(\alpha=0.01, \beta_z=100)$ ($\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.288/0.184$ at $32\times 20$), and $60^\circ\text{–}65^\circ$ at $(\alpha=0.005, \beta_z=30)$, while stronger upper-atmosphere $\mathrm{He}_3$ steepening at ultra-low $(\alpha=0.005, \beta_z=100)$ yields a tight shock-resolution bracket $\theta_{\rm crit} \in [30^\circ, 35^\circ]$ (baseline $35.0^\circ$, $32\times 20$ $C_q=3.5$ $30.0^\circ$ with $\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.290/0.295$, $3.8\text{–}4.4\times$ above hydro $8.0^\circ$). *(Vertical-domain note: truncating at $z_h = 3.5$ removes $14.7\%$ of the $\mathrm{He}_3$ norm and shifts discrete $\omega_3$ from $2.000\Omega$ to $2.014\Omega$, affecting $\alpha=0.03$ negligibly [$0.2\%$] while detuning ultra-low-$\alpha$ linear resonant $Q_2$ by up to $8.6\%$ at $\alpha=0.005$; offline $z_h = 4.5, N_z = 26$ checks confirm all core $\theta_{\rm crit}$ thresholds remain invariant. Furthermore, in non-isothermal radiation-pressure-dominated AGN disks with $\gamma > 1$, adiabatic perturbations on an isothermal background give $\omega_3 = \sqrt{1+3\gamma}\,\Omega > 2\Omega$ and hydrostatic polytropes $p_0 \propto \rho_0^\gamma$ give $\omega_3 = \sqrt{6\gamma-2}\,\Omega > 2\Omega$, detuning the exact $2\Omega$ resonance; crucially, our primary conclusion—elimination of small-tilt tearing for $\beta_z \le 30$—remains robust even without the isothermal $\mathrm{He}_3$ boost, as already shown in the non-resonant $N_v=1$ limit where evanescent $Q_3 < 0$ caps $\psi_{\max}/\theta_0 = 0.2258$ and maintains $Q_1 < 0$.)*

3. **Sharp Dichotomy Controlled by Net Vertical Flux $\beta_z$ (Does Small-Tilt Tearing Survive at $H/R < 0.015$?):**
   - **Zero-net-flux / purely toroidal fields ($\beta_z \gg \beta_{z,\mathrm{crit}}$) — small-tilt breaking *persists* at $H/R < 0.015$:** Moving $H/R$ below $0.015$ pushes the Bardeen–Petterson radius out to $r_{\rm BP} \sim 200\text{–}10^4\,r_g$ where Kerr epicyclic detuning $2q_{\rm eff}-3 \approx 6/r$ vanishes. Without net vertical flux, steady-state nonlinear breaking/tearing ($\theta_{\rm crit} \equiv \min(\theta_{\rm inst}, \theta_{\rm fold})$, with linearly interpolated Doğan zero-crossing $\psi_c$) persists down to tilts of a few degrees at low viscosity: for $a=0.9375, H/R=0.005$, $\theta_{\rm crit} = 8.0^\circ$ ($\alpha=0.005$), $11.1^\circ$ ($\alpha=0.01$), and $35.0^\circ$ ($\alpha=0.03$), remaining asymptotically invariant across $H/R \in [0.001, 0.015]$ and $a \in [0.50, 0.99]$ ($\theta_{\rm crit} = 34.4^\circ\text{–}35.0^\circ$ at $\alpha=0.03$, with $H/R=0.015$ crossing local Doğan instability at $\theta_{\rm inst}=34.4^\circ$ before its $40.0^\circ$ fold). Adding Fairbairn & Stone (2025)-like purely real zero-net-flux MRI/parametric-instability (PI) stress anisotropy ($\alpha_h = 0.01, \alpha_{xz} = 0.0108, \alpha_{yz} = 0.0336$; omitting viscoelastic phase lags) shifts $\psi_c$ only modestly from $0.207 \to 0.270$ and $\theta_{\rm crit}$ from $11.1^\circ \to 16.0^\circ$ because $Q_1(0) = -\frac{3}{2}\alpha_h$ remains set by $\alpha_h$.
   - **Coherent net vertical (poloidal) magnetic flux — small-tilt tearing is *eliminated* across all tested $\beta_z \le 300$:** Negative $Q_3 < 0$ switches global Bardeen–Petterson alignment from diffusive/oscillatory to **purely evanescent** (proving a universal linear peak-warp bound $\psi_{\max}/\theta_0 = 0.2258$ for $Q_3/Q_2 \to -\infty$, versus $0.2928$ at $Q_3 = 0$ and $2.5333$ at $Q_3/Q_2 = +10$), while $Q_1(\psi)$ stays strictly negative across the attained warp range once $\beta_z \le 100$ and resonant $\mathrm{He}_3$ damping raises $Q_2(\psi)$ to suppress Doğan et al. (2018) local instability ($\max \mathrm{Re}(s) < 0$ for $\beta_z \le 30$ across all tested $\alpha \ge 0.01$, and $\psi_c = 0.525 > \psi_{\max} = 0.380$ at $\alpha=0.005, \beta_z=30$). Using the direct 1D PDE torque curves for $H/R = 0.005, a = 0.9375$:
     - At $\beta_z = 300$, $\theta_{\rm crit} = 18.0^\circ$ ($\alpha = 0.005$; offline grid-refined bracket $15^\circ\text{–}18^\circ$), $22.0^\circ$ ($\alpha = 0.01$), and $40.0^\circ$ ($\alpha = 0.03$).
     - At $\beta_z = 100$, $\theta_{\rm crit}$ rises to **$35.0^\circ$** ($\alpha = 0.005$; shock-resolution bracket **$30^\circ\text{–}35^\circ$**, $3.8\text{–}4.4\times$ above hydrodynamic $8.0^\circ$), **$40.0^\circ$** ($\alpha = 0.01$; bracket **$35^\circ\text{–}40^\circ$**, $3.2\text{–}3.6\times$ above hydro $11.1^\circ$), and **$60.0^\circ$** ($\alpha = 0.03$; invariant across grids/$C_q$) — lower than the old $N_v=1$ Galerkin values of $55^\circ\text{–}63^\circ$ due to full nonlinear horizontal–vertical coupling in the 1D PDE, yet still strongly stabilizing against hydrodynamic small-tilt tearing.
     - At $\beta_z = 30$, steady-state equilibria remain **smoothly connected for all tilts up to $84^\circ$ across every tested $H/R \in [0.001, 0.05]$ and $a \in [0.50, 0.99]$ for $\alpha \ge 0.03$** ($\alpha = 0.03, 0.10$; verified invariant across $\mathrm{Pm} \in [0.5, \infty]$), while ultra-low viscosities develop only a **high-tilt fold** at $\theta_{\rm fold} = 80.0^\circ$ ($75^\circ\text{–}80^\circ$ across Table A2 and grid refinement at $\alpha = 0.01$) and $65.0^\circ$ ($60^\circ\text{–}65^\circ$ across Table A2 and grid refinement at $\alpha = 0.005$) — still eliminating all small- and moderate-tilt tearing ($\theta_0 \le 55^\circ$).
     - At $\beta_z = 10$ (strong poloidal SANE/MAD), steady-state equilibria remain **smoothly connected for all tilts up to $84^\circ$ across every tested combination of $H/R \in [0.001, 0.05]$, $a \in [0.50, 0.99]$, and $\alpha \in [0.005, 0.10]$** (all 24 tested grid points in expanded Table A2).
   - **Why existing GRMHD simulations ($H/R \ge 0.015$) cannot be naively extrapolated to $H/R < 0.015$:** Kerr apsidal precession ($q_{\rm eff}(r) > 3/2$) compensates vertical magnetic tension at the fast Alfvénic-epicyclic resonance radius $r_{\rm res}(a=0.9375, \beta_z) = 2.15\,r_g$ ($\beta_z=10$), $7.48\,r_g$ ($\beta_z=30$), $35.06\,r_g$ ($\beta_z=100$), and $118.35\,r_g$ ($\beta_z=300$). At $r = 8\,r_g$ (the GRMHD tearing zone for $H/R = 0.015\text{–}0.03$), $\beta_z=30$ exhibits a $69\times$ resonant spike ($Q_2 = 5.291$ vs. hydro $0.077$) and positive $Q_3$ inside $r_{\rm res}$, whereas at $r = 200\text{–}1000\,r_g$ (the AGN $H/R < 0.015$ warp zone), $q_{\rm eff} \to 1.50$ leaves $Q_2 = 0.245$ ($34\times$ below hydro) and purely evanescent $Q_3 = -0.952$.

### Part B — Fixed-$\dot{M}$ AGN Continuum Spectrum, Variability, and Surrounding Gas Reprocessing

For a $10^8\,M_\odot$, $a = 0.9375$ ($\eta_{\rm NT} = 0.17910$, $r_{\rm ISCO} = 2.044\,r_g$), $L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN disk spanning $r \in [r_{\rm ISCO}, 15{,}000\,r_g]$ at **strictly equal $\dot{M}_0$** (verified $4\pi$ bolometric energy conservation $|\langle L_{\rm iso}\rangle_{4\pi}/L_{\rm disk} - 1| \le 0.36\%$ across every geometry and phase, and $\le 0.04\%$ across all full-domain connected warps, correcting a $-10.97\%$ energy violation caused by the extra $|\mathbf{n}_P\cdot\mathbf{n}_i|$ factor in Speicher & Blaes 2025, Eq. 17):
- **Connected warps** are computed self-consistently from Part A's Kerr BVP **genuinely in the $H/R < 0.015$ regime**: `Warp_Mag30_H010` ($H/R=0.010, \alpha=0.03, \beta_z=30, \theta_0=30^\circ, r_{\rm BP}=2138\,r_g$), `Warp_Mag45_H010` ($H/R=0.010, \alpha=0.03, \beta_z=30, \theta_0=45^\circ, r_{\rm BP}=2315\,r_g$), `Warp_Mag45_H005` ($H/R=0.005, \alpha=0.03, \beta_z=30, \theta_0=45^\circ, r_{\rm BP}=5938\,r_g$), and `Warp_Vis45_H010` ($H/R=0.010, \alpha=0.10, \beta_z=\infty, \theta_0=45^\circ, r_{\rm BP}=968\,r_g$).
- **Torn-disk geometries and tear radii** (`Torn_45_R20`, `Torn_65_R20`, `Torn_45_R60`: two-zone rigidly precessing inner sub-disk with a $0.15 R_{\rm tear}$ gap whose binding energy is deposited in a shock ring at $R_{\rm tear}$) are **explicitly prescribed** — motivated by toroidal/zero-net-flux GRMHD tearing simulations (Liska et al. 2021, 2023; Kaaz et al. 2026) — rather than dynamically predicted by Part A's steady-state equilibrium BVP (which determines breaking/fold thresholds for smooth connected warps rather than post-tearing sub-disk sizes or gap structure).

1. **Continuum Spectrum & Half-Light Size ($\nu L_\nu$ vs. Flat Aligned Disk at Equal $\dot{M}_0$):**
   - *4$\pi$ sky-averaged SED (pure self-irradiation redistribution):* Because genuine $H/R < 0.015$ connected warps align well outside the UV/optical continuum zone ($r_{\rm BP} = 968\text{–}5938\,r_g \gg R_{1/2}(5100\,\text{\AA}) = 93.6\,r_g$), full-disk self-irradiation ($r_{\rm emit,max} = r_{\rm out}$) intercepts only **$0.08\%\text{–}0.54\%$** of $L_{\rm bol}$, altering the $4\pi$-averaged EUV–optical SED by $\le 1.0\%$ and NIR $2.2\,\mu\mathrm{m}$ by $+0.8\%\text{–}+12.3\%$. By contrast, the prescribed torn disks ($R_{\rm tear} = 20\text{–}60\,r_g$) self-intercept **$4.83\%\text{–}7.82\%$** (cycle-avg) of $L_{\rm bol}$, transferring ionizing EUV power ($L_{\rm ion}$ down $-2.9\%$ to $-6.6\%$, cycle-avg to $180^\circ$ peak) into reprocessed NUV/optical/NIR continuum ($V$-band $+11.7\%$ to $+26.2\%$, $K$-band $+12.7\%$ to $+36.8\%$, cycle-avg to $180^\circ$ peak).
   - *Type-1 AGN viewing cone ($i_{\rm obs} = 20^\circ$ from outer-disk/torus pole, 12-azimuth average):* Even with negligible self-irradiation, connected $H/R < 0.015$ warps align the entire inner EUV/UV/optical emitting zone with $\mathbf{a}$ (tilted by $\theta_0$ relative to the outer-disk/torus axis $\mathbf{l}_{\rm out}$), foreshortening $L_{\rm ion}$ through $r$-band by $\cos\theta_0$ ($0.866\text{–}0.874\times$ at $30^\circ$, $0.704\text{–}0.733\times$ at $45^\circ$) while $K$-band ($2.2\,\mu\mathrm{m}$, straddling $r_{\rm BP}$) rises toward the outer plane ($0.762\text{–}0.998\times$), reddening the UV-to-NIR slope. Prescribed torn disks suppress $L_{\rm ion}$ to $0.557\text{–}0.621\times$ while boosting $V$ to $1.064\text{–}1.099\times$ and $K$ to $1.125\text{–}1.221\times$.
   - *Smooth 6-azimuth-averaged 3D spherical half-light radii ($i_{\rm obs} = 20^\circ$, relevant to reverberation lags rather than sky-projected microlensing impact parameter):* Connected $H/R < 0.015$ warps leave $R_{1/2}(1500\text{–}2550\,\text{\AA})$ nearly unchanged ($0.992\text{–}1.001\times$ flat) and shift optical $R_{1/2}(5100\text{–}6231\,\text{\AA})$ by only $1.001\text{–}1.032\times$ ($5100\,\text{\AA}$) and $1.003\text{–}1.073\times$ ($6231\,\text{\AA}$), providing a clean observational discriminant against inner torn disks (`Torn_45_R20`..`Torn_45_R60`), which inflate $R_{1/2}(1500\,\text{\AA})$ by $1.46\text{–}1.66\times$, $R_{1/2}(2550\,\text{\AA})$ by $1.27\text{–}1.74\times$, $R_{1/2}(5100\,\text{\AA})$ by $1.13\text{–}1.41\times$, and $R_{1/2}(6231\,\text{\AA})$ by $1.11\text{–}1.33\times$.
2. **Variability, Anti-Correlated Precession Lags, and Jensen Duty-Cycle Hardening:**
   - *Fixed-$\dot{M}_0$ precession variability (prescribed torn disk; solid-body Kerr LT period $P_{\rm LT} = 0.07\,\mathrm{yr}$ at $R_{\rm tear}=20\,r_g$, $0.61\,\mathrm{yr}$ at $R_{\rm tear}=60\,r_g$ assuming constant-$H/R$ $\Sigma \propto r^{-1/2}(1-\sqrt{r_{\rm in}/r})$):* At Type-1 $i_{\rm obs}=20^\circ$ in the $\mathbf{a}\text{--}\mathbf{l}_{\rm out}$ symmetry plane ($\phi_{\rm obs}=0^\circ$), EUV fractional RMS reaches $\sigma_{\rm rms} = 0.500\text{–}0.616$ (peak/trough $4.20\text{–}8.53\times$; across all 12 observer azimuths $\phi_{\rm obs}\in[0^\circ, 360^\circ)$, $\sigma_{\rm rms} = 0.28\text{–}0.65$ [`Torn_45_R20`], $0.40\text{–}0.54$ [`Torn_65_R20`], and $0.33\text{–}0.76$ [`Torn_45_R60`]), while irradiated optical $V$-band shows $\sigma_{\rm rms} = 0.043\text{–}0.054$ with a **$-180^\circ$ anti-correlated phase lag relative to EUV in the $\phi_{\rm obs}=0^\circ, 180^\circ$ symmetry plane** (maximum face-on EUV visibility at $\gamma_{\rm in}=0^\circ$ coincides with zero inner–outer misalignment and minimum self-irradiation, whereas edge-on EUV minimum at $\gamma_{\rm in}=180^\circ$ maximizes outer-disk illumination). Across general observer azimuths at $i_{\rm obs}=20^\circ$, $|\Delta\phi(V-\mathrm{EUV})|$ remains strongly anti-correlated at **$136.2^\circ\text{–}180.0^\circ$** (`Torn_45_R20`) and **$142.7^\circ\text{–}180.0^\circ$** (`Torn_65_R20`), widening to **$80.6^\circ\text{–}180.0^\circ$** on `Torn_45_R60` where the larger inner sub-disk contributes competing direct $V$-band foreshortening. At $i_{\rm obs}=45^\circ$, occultation switches optical–EUV to in-phase ($0^\circ$ lag at $\phi_{\rm obs}=0^\circ$; $0^\circ\text{–}180^\circ$ across azimuth) with $\phi_{\rm obs}=0^\circ$ EUV modulation up to $5.1\text{–}690\times$.
   - *Mass-conserving tearing duty cycle ($\langle \dot{M}(t)\rangle_t \equiv \dot{M}_0$, e.g. $3.5\dot{M}_0$ for $20\%$ duty cycle and $0.375\dot{M}_0$ for $80\%$):* By Jensen's inequality on concave optical ($\propto \dot{M}^{2/3}$) vs. convex Wien-tail EUV emission, time-averaged $L_{\rm bol}$ is conserved to $10^{-6}$, while time-averaged $L_{\rm ion}(>13.6\,\mathrm{eV})$ rises **$+8.2\%$**, $L(>50\,\mathrm{eV})$ rises **$+95.1\%$**, and optical $V$-band drops **$-12.0\%$**.
3. **Reprocessing by Surrounding Gas (Dusty Torus & BLR):**
   - *Dusty torus $L_{\rm IR}/L_{\rm bol}$:* For an equatorial torus aligned with $\mathbf{l}_{\rm out}$, flat-disk Lambert beaming gives $f_{\rm torus}^{\rm flat}(\theta_{\rm cov}) = \sin^2\theta_{\rm cov} = 0.2500$ ($30^\circ$) and $0.5000$ ($45^\circ$). Because $H/R < 0.015$ connected warps align the entire bolometric inner disk with $\mathbf{a}$ (tilted by $\theta_0$ relative to the torus), they boost $f_{\rm torus}(30^\circ)$ even more strongly than thicker warps: to **$0.350\text{–}0.459$ ($1.40\text{–}1.84\times$ flat)**, comparable to **$0.374\text{–}0.433$ cycle-avg (up to $0.528$, $2.11\times$ flat at $\gamma_{\rm in}=180^\circ$)** for prescribed torn disks.
   - *BLR ionizing boost, EW mismatch, and Doppler velocity rocking:* Equatorial BLR ($|\lambda|\le 15^\circ$) intercepted ionizing power jumps **$2.51\text{–}3.48\times$** (connected $H/R < 0.015$ warps) and **$2.64\text{–}3.23\times$ cycle-avg (up to $4.18\times$ at $\gamma_{\rm in}=180^\circ$ on `Torn_45_R60`, with `Torn_45_R20` reaching $3.33\times$ due to outer-disk shadowing of the lower half of the tilted inner sub-disk near the equator)** (prescribed torn disks) relative to a flat disk at equal $\dot{M}_0$. Combined with Type-1 foreshortening ($i_{\rm obs}=20^\circ$, 12-azimuth average), the apparent broad-line EW ratio $(L_{\rm ion}^{\rm BLR}/L_{\rm ion}^{\rm obs})$ increases **$2.90\text{–}4.92\times$** (connected warps) and **$4.30\text{–}5.80\times$ cycle-avg (up to $10.9\text{–}18.3\times$ at $\gamma_{\rm in}=180^\circ$)** (torn disks). On the Type-1-visible upper BLR hemisphere ($\lambda \in [+5^\circ, +20^\circ]$), azimuthal illumination asymmetry drives a Keplerian broad-line Doppler centroid shift $|\Delta v_{\rm cent}|/(v_{\rm K}\sin i) = 0.212\text{–}0.342$ (linear emissivity) or $0.107\text{–}0.177$ ($\propto F_{\rm ion}^{1/2}$ saturated) — a static peak offset across observer azimuth $\varphi_{\rm obs}$ in a connected warp ($0.213\text{–}0.342$ linear, RMS $1/\sqrt{2}$ smaller; $C_2 = 0.237\text{–}0.299$) and **periodically rocking through the full $\pm\Delta v_{\max}$** on $P_{\rm LT}$ for every observer in a torn disk ($0.212\text{–}0.323$ linear, $0.107\text{–}0.166$ saturated) alongside $m=2$ modulation $C_2 = 0.319\text{–}0.337$.

## Claim

improvement of the published record

Specifically, this submission provides a verified, reproducible computational and analytical advance on both open halves of PC-7085 beyond Paris & Ogilvie (2018), Doğan et al. (2018), Gerosa et al. (2020), Speicher & Blaes (2025), and Kaaz et al. (2026), while remaining explicitly short of a full 3D radiative GRMHD resolution of PC-7085. What is established within our model framework includes: (i) the viscous-resistive magnetic detuning threshold $\beta_{z,\mathrm{crit}} \approx 5.89/\alpha$ and linear $Q_2(0)$ suppression ratios ($5.5\times, 34.9\times, 126.4\times, 214.0\times$ at $\beta_z = 100, 30, 10, 3$ for $\alpha=0.03, \mathrm{Pm}=1$); (ii) discovery and resolution of the isothermal $2\Omega$ $\mathrm{He}_3$ vertical acoustic resonance in magnetized warped disks, demonstrating $0.2\%\text{–}0.8\%$ agreement at $\alpha=0.03, \beta_z \in \{30, 100\}$ ($-3.3\%\text{–}+1.0\%$ at $\alpha=0.01, \beta_z=30$) between $N_v = 5$ multi-vertical-mode Galerkin and the pure unmodified Navier–Stokes 1D Lagrangian MHD PDE ($C_q=0$, $Q_{\rm nyq}$-projected, $W = -q Q_1 + \psi^2 Q_2 = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res}$), together with numerical verification of $a_3 \propto \psi^{2.00}\alpha^{-1.01}$ and $\Delta Q_2 \propto \psi^{2.00}\alpha^{-1.06}$ at consistent $\mathrm{Pm}=1$; (iii) the direct shock-capturing 1D PDE nonlinear Kerr steady-state tearing vs. connected-warp phase diagram across $H/R \in [0.001, 0.05]$, $a \in [0.50, 0.99]$, $\alpha \in [0.005, 0.10]$, and $\beta_z \in [10, \infty]$ with zero torque extrapolation, non-vacuous $p_{\rm end}$ invariance checks, and explicit $\mathcal{D}_{\rm sh}/(\mathcal{D}_{\rm visc}+\mathcal{D}_{\rm res})$ grid/$C_q$ convergence bounds across $\alpha = 0.005\text{–}0.03$; and (iv) $4\pi$-energy-conserving ($\le 0.36\%$, $\le 0.04\%$ for full-domain connected warps) fixed-$\dot{M}$ Page–Thorne AGN SED, smooth 6-azimuth half-light radius, multi-azimuth precession variability/lags, Jensen duty-cycle, dusty-torus, and BLR reprocessing predictions comparing flat aligned disks, **BVP-solved connected $H/R < 0.015$ warps**, and **prescribed torn-disk geometries**. What remains genuinely open and conditional on future 3D global radiative GRMHD simulations at $H/R < 0.015$ includes: dynamic prediction of post-tearing sub-disk radii and gap widths (which are prescribed in Part B rather than predicted by Part A's steady-state BVP), self-consistent 3D MRI + parasitic-instability turbulence coupled to radial advection of $\beta_z(r,t)$, non-isothermal/radiation-pressure vertical structure ($\gamma > 1$), non-local shock/streamer thermodynamics during tearing, relativistic light bending/lensing of inner-disk photons, and magnetic jet/corona torques.

## Which open part

This contribution directly targets both components of the stated remaining question of PC-7085 (posed in Davis & Tchekhovskoy 2020, `arXiv:2101.08839`, and restated as open in Fragile, Ingram, Musoke & Ogilvie 2026, `arXiv:2603.02993`):

1. **Part 1 (Tearing vs. connected warp at $H/R < 0.015$ with magnetic stresses):** Existing global GRMHD simulations reach only $H/R \ge 0.015$ (Liska et al. 2023; Fragile et al. 2026, `2603.02993`), while analytical nonlinear warp-breaking analyses (Doğan et al. 2018; Gerosa et al. 2020) used isotropic hydrodynamic viscosity without magnetic tension or dispersive $Q_3$, and Paris & Ogilvie (2018) solved only the linear inviscid ideal-MHD equations. We bridge this gap by solving the shock-capturing 1D Lagrangian nonlinear viscous-resistive magnetized warped shearing-box PDE coupled to the global Kerr Bardeen–Petterson BVP (retaining $Q_1, Q_2, Q_3$) down to $H/R = 0.001$, directly testing whether viscous small-tilt tearing survives magnetic stresses (net vertical flux vs. zero-net-flux anisotropic MRI/PI stress) and explaining the GR–magnetic resonance crossover separating $H/R \ge 0.015$ GRMHD from $H/R < 0.015$ AGN disks.
2. **Part 2 (Fixed-$\dot{M}$ AGN continuum spectrum, variability, and surrounding gas reprocessing):** Speicher & Blaes (2025, `arXiv:2501.14629`) computed static thermal spectra mainly for $10\,M_\odot$ Newtonian disks with prescribed twistless warps, no variability, no BLR/torus reprocessing, and a non-conservative $|\mathbf{n}_P\cdot\mathbf{n}_i|$ kernel (Eq. 17); Kaaz et al. (2026, `arXiv:2511.09626`) post-processed a single $65^\circ, H/R=0.02$ GRMHD tearing run without a fixed-$\dot{M}$ aligned or connected-warp control or a dusty-torus/BLR angular reprocessing budget. We perform a controlled strictly equal-$\dot{M}$ three-way comparison of a flat aligned Kerr AGN disk against **BVP-solved connected 3D warps genuinely in the $H/R < 0.015$ regime** and **prescribed precessing torn-disk geometries** (explicitly separating Part A's steady-state breaking thresholds from Part B's prescribed post-tearing geometries), quantifying multi-band SEDs, half-light radii, precession/duty-cycle variability and inter-band lags, dusty-torus $L_{\rm IR}/L_{\rm bol}$, and BLR ionizing boost, EW mismatch, and Doppler centroid rocking.

## Derivation

### 1. Viscous-Resistive Magnetized Warped Shearing Box, $\mathrm{He}_3$ $2\Omega$ Resonance, and 1D Lagrangian PDE

We start from the nonlinear 1D warped shearing-box MHD equations of Paris & Ogilvie (2018, `arXiv:1803.00543`, **Eqs. 37–44**) in warped coordinates $(x', y', z', \tau = \Omega t)$ with warp amplitude $\psi = r|\partial_r\mathbf{l}|$, $\gamma^2(\tau) = 1 + \psi^2\cos^2\tau$, dimensionless vertical field $B_{z'} = B_{z,\rm phys}/\sqrt{\mu_0 \Sigma c_s \Omega}$ (midplane vertical plasma beta $\beta_z = 2 p_0 / B_{z,\rm phys}^2 = \sqrt{2/\pi}\,B_{z'}^{-2}$), augmented with Navier–Stokes viscosity $(\alpha_h, \alpha_{xz}, \alpha_{yz}, \alpha_{zz})$ (Ogilvie & Latter 2013, `arXiv:1303.0263`) and turbulent Ohmic resistivity $\eta_m = \alpha_h/\mathrm{Pm}$.

#### Linear Viscous-Resistive Magnetic Detuning Theorem
For small $\psi \ll 1$ and vertical external field ($B_x(\pm\infty) = B_y(\pm\infty) = 0$), global $\nabla\cdot\mathbf{B} = 0$ cancels the linear radial Maxwell stress $T_{xz}^{\rm mag} = B_{z'}^2 B_x$ against the surface vertical magnetic-pressure jump (Paris & Ogilvie 2018, Sec. 4.2), leaving $Q_4 = Q_2 + i Q_3 = \frac{1}{2}\int_{-\infty}^\infty \rho_0 [z' v_{x1} - i\alpha(i + \partial_{z'} v_{x1})]\,dz'$. Projecting onto the Sturm–Liouville eigenfunctions $u_i'' + \mu_i \rho_0 u_i = 0$ (Paris & Ogilvie 2018, **Eq. 67**; $u_i(0)=0, u_i'(\infty)=0$, $\int_{-\infty}^\infty \rho_0 u_i u_j\,dz' = \delta_{ij}$), the ground mode $\mu_1 = 3.3639$ carries $d_1^2 = (\int z' \rho_0 u_1\,dz')^2 = 0.9420$ ($94.20\%$) of the forcing norm $\int z'^2\rho_0\,dz' = 1$, with viscous matrix element $\kappa_1 = \int \rho_0 (u_1')^2 dz' = 1.1384$. At Keplerian shear ($q = 3/2$) and $\eta_m = 0$, the single-mode resonant denominator is
$$D_1 = \big[\lambda_1(5 - \lambda_1) + \alpha^2\kappa_1^2\big] - 2i\alpha\kappa_1(1 - \lambda_1), \qquad \lambda_1 = \mu_1 B_{z'}^2 = \frac{\mu_1\sqrt{2/\pi}}{\beta_z} \approx \frac{2.6840}{\beta_z}.$$
Magnetic tension detuning overtakes viscous damping ($5\lambda_1 \gtrsim 2\alpha\kappa_1$) at the critical vertical plasma beta
$$\beta_{z,\mathrm{crit}}(\alpha) = \frac{5\mu_1\sqrt{2/\pi}}{2\kappa_1\,\alpha} \approx \frac{5.89}{\alpha}.$$
For $\beta_z \ll \beta_{z,\mathrm{crit}}$, $Q_2 \propto \alpha/\lambda_1^2 \propto \alpha\beta_z^2$ collapses sharply ($5.5\times, 34.9\times, 126.4\times, 214.0\times$ at $\beta_z = 100, 30, 10, 3$ for $\alpha = 0.03, \mathrm{Pm}=1$) while $Q_3 \approx -d_1^2/(2\cdot 5\lambda_1) \propto -\beta_z$ turns strongly negative ($|Q_3|/Q_2 \gg 1$). For general Kerr epicyclic-equivalent shear $q_{\rm eff}(r,a) \equiv 2 - \kappa^2/(2\Omega^2) = \frac{3}{2} + \frac{3}{r} - \frac{4a}{r^{3/2}} + \frac{3a^2}{2r^2}$, the inviscid denominator $\lambda_1^2 - 2(1+q_{\rm eff})\lambda_1 + (2q_{\rm eff}-3)$ vanishes along the fast Alfvénic-epicyclic resonance $q_{\rm res}(\beta_z) = (3 + 2\lambda_1 - \lambda_1^2)/(2(1-\lambda_1))$, defining the GR–magnetic crossover radius $r_{\rm res}(a, \beta_z)$ where $q_{\rm eff}(r_{\rm res}, a) = q_{\rm res}(\beta_z)$.

#### Nonlinear 1D Lagrangian MHD PDE, Exact Energy Identity, and the Isothermal $\mathrm{He}_3$ $2\Omega$ Acoustic Resonance
Introducing the Lagrangian initial-height coordinate $z_0 \in [0, z_h]$ with $z' = z'(z_0, \tau)$, Jacobian $J = \partial_{z_0} z' > 0$, $\rho = \rho_0(z_0)/J$, and flux-frozen magnetic variables $b_{x,y} = J B_{x,y}$, continuity $\partial_\tau \rho + \partial_{z'}(\rho v_{z'}) = 0$ and the exact Gaussian log-derivative $\rho_0^{-1}\partial_{z_0}(\rho_0 g) = -z_0 g + \partial_{z_0} g$ hold identically, while induction becomes $\partial_\tau b_x = \partial_{z_0} v_x + \eta_m\gamma^2\partial_{z_0}(J^{-1}\partial_{z_0}(b_x/J))$ and $\partial_\tau b_y = \partial_{z_0} v_y - q b_x + \eta_m\gamma^2\partial_{z_0}(J^{-1}\partial_{z_0}(b_y/J))$. In Cartesian coordinates, with physical magnetic field $\mathbf{B}_{\rm phys} = B_{z'}(B_x, B_y, 1 - \psi\cos\tau\,B_x)$, the $xz$-momentum flux $\rho v_x v_z - B_{x,\rm phys} B_{z,\rm phys} = (\rho v_x v_{z'} - B_{z'}^2 B_x) - \psi\cos\tau(\rho v_x^2 - B_{z'}^2 B_x^2)$ retains the quadratic internal Maxwell term $+i\psi\cos\tau\,B_{z'}^2 B_x^2$ in $Q_4$:
$$Q_1 = \left\langle\int\big(-\rho v_x v_y + B_{z'}^2 B_x B_y + T_{xy}^{\rm visc}\big)\,dz'\right\rangle_\tau,$$
$$Q_4 = Q_2 + i Q_3 = \frac{1}{\psi}\left\langle e^{i\tau}\int\Big[\rho v_x(z' + i v_{z'}) - i\psi\cos\tau(\rho v_x^2 - B_{z'}^2 B_x^2) - i T_{xz}^{\rm visc}\Big]\,dz'\right\rangle_\tau.$$
Integrating the warped shearing-box total energy equation (Ogilvie & Latter 2013, **Eq. 43**; laminar form **Eq. 80**) over $z'$ and $\tau \in [0, 2\pi)$ yields the **exact periodic energy-dissipation identity**
$$W \equiv -q Q_1 + \psi^2 Q_2 = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res} \ge 0.$$

Linearizing vertical displacements $\xi = z' - z_0$ in an isothermal disk yields $\partial_\tau^2 \xi = -\xi + \rho_0^{-1}\partial_{z_0}(\rho_0 \partial_{z_0}\xi)$, whose exact odd eigenfunctions are the probabilists' Hermite polynomials $\mathrm{He}_{2k+1}(z_0)$ with exact frequencies $\omega_{2k+1}^2 = 2k + 2$:
$$\omega_1 = \sqrt{2}\,\Omega \quad (\mathrm{He}_1 = z_0), \qquad \omega_3 = 2\Omega \quad (\mathrm{He}_3 = z_0^3 - 3z_0), \qquad \omega_5 = \sqrt{6}\,\Omega \quad (\mathrm{He}_5).$$
Because quadratic horizontal–vertical warp forcing oscillates at $2\Omega$, the $\mathrm{He}_3$ mode sits at an **exact $2\Omega$ acoustic resonance**. In unmagnetized disks ($v_{x,y} \propto z' = \mathrm{He}_1$, $B=0$), the $2\Omega$ forcing has zero projection onto $\mathrm{He}_3$, so homologous breathing ($N_v = 1$, $z' = H(\tau)z_0$) is exact. In magnetized disks, Sturm–Liouville horizontal velocities $u_i(z_0)$ and Lorentz pressures project strongly onto $\mathrm{He}_3$, exciting it to amplitude $a_3 \propto |Q_3|\psi^2/\alpha$ and adding viscous dissipation $\propto \alpha a_3^2 \propto |Q_3|^2\psi^4/\alpha$, i.e. a positive nonlinear correction $\Delta Q_2 \propto +|Q_3|^2\psi^2/\alpha$ (verified numerically in Block 2 at consistent $\mathrm{Pm}=1$: $a_3 \propto \psi^{1.999}\alpha^{-1.012}$, $\Delta Q_2 \propto \psi^{2.000}\alpha^{-1.057}$) missed completely by $N_v = 1$ homologous Galerkin (`0.2033` vs. `0.3005` at $\alpha=0.03, \beta_z=30, \psi=0.25$). Expanding the Galerkin vertical basis to $N_v = 3\text{–}5$ smooth Sturm–Liouville vertical modes ($\omega_{\rm ac}/\Omega = [1.414, 2.018, 2.741, \dots]$) brings Galerkin into **$0.2\%\text{–}0.8\%$ agreement** with the pure unmodified Navier–Stokes 1D PDE ($C_q = 0$, exact $Q_{\rm nyq}$ projection) at $\alpha=0.03, \beta_z \in \{30, 100\}$ and **$-3.3\%\text{–}+1.0\%$** at $\alpha=0.01, \beta_z=30$.

To compute **all** magnetized torque curves in Tables A1 and A2 directly from the shock-capturing 1D Lagrangian PDE up to $\psi \ge \psi_{\max}$ without extrapolating or truncating vertical modes, we (i) project out the even-$N_t$ Fourier Nyquist mode cleanly via $Q_{\rm nyq} = I - v_{\rm nyq}v_{\rm nyq}^T$ applied to the PDE RHS ($D_{\rm per,reg} U - Q_{\rm nyq} F = 0$, enforcing exact zero Nyquist amplitude with zero artificial Nyquist dissipation), and (ii) include a grid-convergent von Neumann–Richtmyer quadratic shock-capturing bulk viscosity $\alpha_{\rm sh} = C_q (J\Delta z_0)^2 \frac{1}{2}[\sqrt{(\partial_{z'}v_{z'})^2+\epsilon_s^2} - \partial_{z'}v_{z'}]$ active only in compression on vertical domain $z_h = 3.5$ (modeling physical upper-atmosphere $\mathrm{He}_3$ acoustic shock dissipation where $\rho_0(z_h) \sim 10^{-3}$ while preserving the exact energy identity $W = \mathcal{D}_{\rm visc+sh} + \mathcal{D}_{\rm res}$). Block 2c explicitly audits $\mathcal{D}_{\rm sh}/(\mathcal{D}_{\rm visc}+\mathcal{D}_{\rm res})$ and $\theta_{\rm crit}$ across $\alpha \in \{0.03, 0.01, 0.005\}$, $\beta_z \in \{30, 100\}$, and $(N_z, N_t, C_q) \in \{(20, 16, 2.0), (20, 16, 3.5), (32, 20, 3.5)\}$, while Block 4 asserts non-vacuous $p_{\rm end}$ invariance on all folding magnetized Table A1 rows (monotonic PCHIP tail extension when $u(\psi)$ is still decreasing at $p_{\rm end}$; 1-step truncation when $u(\psi)$ turns around strictly inside $[0, p_{\rm end})$). Local stability is evaluated via the Doğan et al. (2018, Eq. 28) cubic dispersion relation $s^3 + c_2 s^2 + c_1 s + c_0 = 0$ with linear zero-crossing interpolation for $\psi_c$.

### 2. First-Order Conservation Kerr Global BVP & Analytical $K_{1/3}(z)$ Phase Theorem

In steady state ($\partial_t \mathbf{L} = 0$, constant $\dot{M} > 0$), angular momentum conservation reads
$$\frac{d}{dr}\Big(-\dot{M} h(r)\mathbf{l} + \mathbf{G}(r)\Big) = 2\pi r \Sigma h \Omega_{\rm LT}(r)\,(\hat{\mathbf{J}} \times \mathbf{l}), \qquad \mathbf{G} = -2\pi\Sigma c_s^2 r^2\Big(Q_1\mathbf{l} + Q_2 r\mathbf{l}' + Q_3 r\,\mathbf{l}\times\mathbf{l}'\Big),$$
with Kerr Lense–Thirring precession $\Omega_{\rm LT}(r) = \Omega(r)[1 - (1 - 4a r^{-3/2} + 3a^2 r^{-2})^{1/2}]$, Keplerian specific angular momentum $h(r) = \sqrt{r}$, and spatially constant Keplerian torque curves $Q_i(\psi; q=3/2)$ (with relativistic physics entering via $\Omega_{\rm LT}(r)$ and $r_{\rm ISCO}$; negligible for $H/R \le 0.015$ where $r_{\rm BP} \ge 230\,r_g$, while Table A2's $H/R = 0.05$ rows and Raj et al.'s $H/R=0.05$ benchmark serve as constant-$q=3/2$ baselines). Defining dimensionless total angular-momentum flux $\mathbf{F} = (-\dot{M}h\mathbf{l} + \mathbf{G})/\dot{M}$, internal torque $\mathbf{g} = \mathbf{F} + h\mathbf{l} = g_\parallel\mathbf{l} + \mathbf{g}_\perp$, and $S(r) = 2\pi\Sigma c_s^2 r^2/\dot{M} > 0$, we invert $\mathbf{g}_\perp$ in closed form without differentiating $Q_i$:
$$\frac{d\mathbf{l}}{dx} = -\frac{Q_2\,\mathbf{g}_\perp - Q_3\,(\mathbf{l}\times\mathbf{g}_\perp)}{S(Q_2^2 + Q_3^2)}, \qquad \frac{d\mathbf{F}}{dx} = S\,\frac{\Omega_{\rm LT}(r)}{\Omega(r)(H/R)^2}\,(\hat{\mathbf{J}}\times\mathbf{l}), \qquad x = \ln r.$$
Here $\psi$ is inverted smoothly from the polar torque angle $u = \operatorname{atan2}(g_\parallel, |\mathbf{g}_\perp|) = \operatorname{atan2}(-Q_1(\psi), \psi\sqrt{Q_2^2+Q_3^2})$, and $S = |\mathbf{g}|/\sqrt{Q_1^2 + \psi^2(Q_2^2+Q_3^2)} > 0$. Notice $\mathbf{l}\cdot(d\mathbf{l}/dx) \equiv 0$ preserves $|\mathbf{l}|=1$ to machine precision ($2.22\times 10^{-16}$). With boundary conditions $\mathbf{F}(r_{\rm in}) = -(1-\epsilon)h(r_{\rm in})\mathbf{l}(r_{\rm in})$ near $r_{\rm ISCO}$ and $\mathbf{l}(r_{\rm out}) = (\sin\theta_0, 0, \cos\theta_0)$ at $r_{\rm out} \gg R_{\rm warp}$, the linearized small-$\theta_0$ equation has exact analytical Bessel solution
$$W(r) = \theta_0\frac{2}{\Gamma(1/3)}\left(\frac{z}{2}\right)^{1/3} K_{1/3}(z), \qquad z = \frac{4}{3}\sqrt{\frac{-i\cdot 2a}{(Q_2 + i Q_3)(H/R)^2}}\,r^{-3/4},$$
giving the universal linear peak-warp ratio
$$\frac{\psi_{\max}}{\theta_0} = \frac{3\cdot 2^{-1/3}}{2\Gamma(1/3)}\max_{s>0}\left|(s e^{i\phi_z})^{4/3} K_{2/3}(s e^{i\phi_z})\right|, \qquad \phi_z = -\frac{\pi}{4} - \frac{1}{2}\arctan\!\left(\frac{Q_3}{Q_2}\right).$$
When $Q_3 < 0$ (magnetized Keplerian disk), $\phi_z \to 0^-$ makes $W(r)$ **purely evanescent** with minimal twist and universal bound $\psi_{\max}/\theta_0 = 0.2258$, whereas $Q_3 > 0$ drives $\phi_z \to -\pi/2$ and oscillatory amplification ($\psi_{\max}/\theta_0 = 2.5333$ at $Q_3/Q_2 = +10$).

### 3. Strictly Fixed-$\dot{M}$ Page–Thorne 3D Lambertian Radiosity & Reprocessing Engine

For a $M_{\rm BH} = 10^8\,M_\odot, a = 0.9375, L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN disk spanning $r \in [r_{\rm ISCO}, 15{,}000\,r_g]$ (56 log-spaced rings with spacing ratio $1.1723$ and $r_{\rm out} = 15{,}000\,r_g = 2.53\,r_{\rm BP}$ at $H/R = 0.005$ so $K$-band $2.2\,\mu\mathrm{m}$ emission is fully resolved; explicitly verified converged to $<0.5\%$ on $L_{\rm irr}$, $4\pi$ conservation, $K$-band $2.2\,\mu\mathrm{m}$, $f_{\rm tor}$, and $L_{\rm BLR}$ against $r_{\rm out} = 30{,}000\,r_g$ in `verify.py` and offline up to $60{,}000\,r_g$), each ring receives the closed-form relativistic Novikov–Thorne / Page–Thorne redshifted flux $F_\infty(r,a) = E^\dagger(r) F_{\rm PT}(r)$ normalized so $4\pi\int_{r_{\rm ISCO}}^\infty r F_\infty dr = \eta_{\rm NT}(a)\dot{M}_0 c^2$ (verified to $2.47\times 10^{-5}$).
- **Connected warps ($H/R < 0.015$):** Ring orientations $\mathbf{l}(r_k)$ are sampled directly from Part A's 1D PDE/OL13 Kerr BVP solutions at $H/R = 0.010$ (`Warp_Mag30_H010`, `Warp_Mag45_H010`, `Warp_Vis45_H010`) and $H/R = 0.005$ (`Warp_Mag45_H005`), with self-irradiation integrated across the entire emitting disk ($r_{\rm emit,max} = r_{\rm out}$).
- **Prescribed torn disks:** Because Part A's steady-state equilibrium BVP locates where smooth connected warps break/fold rather than evolving post-tearing nonlinear dynamics, the torn-disk geometries (`Torn_45_R20`, `Torn_65_R20`, `Torn_45_R60`) are **prescribed** as two-zone broken disks: an inner sub-disk ($r < R_{\rm tear}$) rigidly precessing at azimuth $\gamma_{\rm in} \in [0, 2\pi)$ around $\mathbf{a}$ at fixed inclination $\theta_0$, a depleted gap $[R_{\rm tear}, 1.15 R_{\rm tear}]$ (which maps onto a single $17.2\%$-wide radial grid bin $[18.93, 22.20]\,r_g$ or $[57.59, 67.52]\,r_g$ on the 56-ring log grid) whose missing accretion power is deposited into the shock ring at $R_{\rm tear}$ (keeping intrinsic $L_{\rm bol}^{\rm disk} = 6.2463\times 10^{44}\,\mathrm{erg\,s^{-1}}$ strictly identical across all geometries and phases), and an outer disk ($r > 1.15 R_{\rm tear}$) aligned with $\mathbf{l}_{\rm out}$. Precession periods $P_{\rm LT}$ integrate Kerr $\Omega_{\rm LT}(r)$ across $[r_{\rm in}, R_{\rm tear}]$ assuming a constant-$H/R$ surface density $\Sigma \propto r^{-1/2}(1-\sqrt{r_{\rm in}/r})$ (radiation-pressure-dominated $\Sigma$ profiles would modify $P_{\rm LT}$).

Every active ring is discretized as a two-sided flat annulus with consistent surface normal $\pm\mathbf{l}_k$ for emission and vectorized 3D ray-annulus occlusion $V_{ab}, V_a(\hat{n})$. The exact Lambertian view factor
$$F_{a\to b} = \frac{\max(\mathbf{d}_{ab}\cdot\mathbf{n}_a, 0)\max(-\mathbf{d}_{ab}\cdot\mathbf{n}_b, 0)}{\pi R_{ab}^2}\,A_b\,V_{ab}$$
satisfies reciprocity $A_a F_{a\to b} = A_b F_{b\to a}$, guaranteeing algebraically that thermal radiative equilibrium $F_{\rm tot} = F_{\rm int} + F_{\rm irr}$ ($T_{\rm eff} = (F_{\rm tot}/\sigma_{\rm SB})^{1/4}$) conserves $4\pi$-averaged escaping bolometric luminosity:
$$\frac{1}{4\pi}\oint_{4\pi} L_{\rm bol,iso}(\hat{n})\,d\Omega = \sum_a A_a F_{\rm tot,a}\left(1 - \sum_b F_{a\to b}\right) = \sum_a A_a F_{\rm int,a} = L_{\rm bol}^{\rm disk}.$$
By contrast, multiplying $F_{a\to b}$ by the extra $|\mathbf{n}_P\cdot\mathbf{n}_i|$ factor in Speicher & Blaes (2025, `arXiv:2501.14629`, **Eq. 17**) preserves algebraic reciprocity ($A_a F_{a\to b} = A_b F_{b\to a}$, since $|\mathbf{n}_a\cdot\mathbf{n}_b|$ is symmetric), but **violates photon-flux conservation (solid-angle closure)** between ray occlusion ($F_{a\to b}^{\rm geom}$, which removes photons from the escaping sky integral) and surface absorption ($|\mathbf{n}_a\cdot\mathbf{n}_b|\,F_{a\to b}^{\rm geom} \le F_{a\to b}^{\rm geom}$): a fraction $1 - |\mathbf{n}_a\cdot\mathbf{n}_b|$ of every self-intercepted photon vanishes unabsorbed ($100\%$ at $90^\circ$ mutual sub-disk misalignment, producing the $-10.97\%$ bolometric energy deficit on `Torn_45_R20` at $\gamma_{\rm in}=180^\circ$).

All sky integrals use a 260-point Fibonacci lattice; dusty-torus fractions integrate escaping bolometric flux over $|\hat{n}\cdot\mathbf{l}_{\rm out}| \le \sin\theta_{\rm cov}$ ($\theta_{\rm cov} = 30^\circ, 45^\circ$; flat analytical $\sin^2\theta_{\rm cov}$). BLR ionizing power ($>13.6\,\mathrm{eV}$) is integrated over an equatorial ring ($|\lambda|\le 15^\circ$ around $\mathbf{l}_{\rm out}$) via a 6-bin midpoint latitude quadrature ($\lambda \in \{\pm 2.5^\circ, \pm 7.5^\circ, \pm 12.5^\circ\}$), avoiding the $\lambda = 0$ flat-disk $|\sin\lambda|$ cusp and grazing outer-disk shadow singularity (matching the exact flat-disk fraction $\sin^2 15^\circ = 0.0670$ to $0.10\%$ and $n_{\rm lat}=16$ torn-disk convergence to $0.29\%$), while broad-line Keplerian Doppler centroid shifts $\Delta v_{\rm cent}/(v_{\rm K}\sin i) = |\sum w(\varphi) e^{i\varphi}|/\sum w(\varphi)$ and $m=2$ modulation $C_2$ are computed on the Type-1-visible upper BLR hemisphere ($\lambda \in [+5^\circ, +20^\circ]$, 3-bin midpoint rule at $7.5^\circ, 12.5^\circ, 17.5^\circ$, unobscured by the opaque outer disk).

## Verification

All calculations, analytical checks, literature benchmarks (including Raj et al. 2021 with $r_{\rm BP}[10/30/60^\circ]$), multi-parameter Galerkin-vs-1D-PDE convergence, consistent $\mathrm{Pm}=1$ $\mathrm{He}_3$ scaling, $\mathcal{D}_{\rm sh}/(\mathcal{D}_{\rm visc}+\mathcal{D}_{\rm res})$ grid/$C_q$ audits, $r_{\rm out}=30{,}000\,r_g$ and $4\pi$ energy-conservation checks, smooth 6-azimuth $R_{1/2}$, 12-azimuth precession variability/lags, and Tables A1–A2 and B1–B4 are reproduced verbatim by running `python3 -W error submission/PC-007085/verify.py` (stdlib + `numpy` + `scipy` only, zero network, zero warnings, exit code `0`, typical wall-clock runtime $\sim 160\,\mathrm{s}$ on an unloaded host; $364.9\,\mathrm{s}$ in the full log below recorded under heavy container load `loadavg ~18`; supplementary offline cross-checks noted above are $z_h = 4.5$, $r_{\rm out} = 60{,}000\,r_g$, and the `(0.005, 300)` $15^\circ\text{–}18^\circ$ bracket):

```text
======================================================================================================
PC-7085 VERIFICATION SUITE: MAGNETIZED WARPED/TORN AGN DISKS (DIRECT 1D PDE + AVENUE B H/R<0.015)
======================================================================================================

[BLOCK 1] Literature Benchmarks (PO18, PT74, Dogan+18, FS25, Raj+21)
  PO18 Sturm-Liouville mu_1..4 = [  3.3639  22.3036  57.1179 107.7391] (ref: [3.363, 22.30, 57.12, 107.8])
  PO18 slow resonances B_z'    = [1.2192 0.4735 0.2959 0.2154] (ref: [1.22, 0.473, 0.296, 0.215])
  PO18 MRI limit B_max         = 0.9444 (ref: 0.944); ground-mode weight d_1^2 = 94.20%
  Page & Thorne (1974) 4*pi*int(r F_inf dr)/eta_NT max rel err (a=0..0.998): 2.47e-05 (PASS)
  Dogan+2018 & Anisotropic MRI/PI (FS25) local breaking thresholds (q=1.5):
    Hydro iso alpha=0.005               | Q2(0)= 49.99 | psi_c= 0.149 | max_Re(s)=+5.052
    Hydro iso alpha=0.01                | Q2(0)= 25.02 | psi_c= 0.207 | max_Re(s)=+2.338
    FS25 aniso (0.01, 0.0108, 0.0336)   | Q2(0)= 11.28 | psi_c= 0.270 | max_Re(s)=+1.387
    Hydro iso alpha=0.03                | Q2(0)=  8.39 | psi_c= 0.368 | max_Re(s)=+0.580
    Aniso (0.03, av=0.10)               | Q2(0)=  2.59 | psi_c= 0.737 | max_Re(s)=+0.228
    Hydro iso alpha=0.10                | Q2(0)=  2.67 | psi_c= 2.714 | max_Re(s)=+0.104
    Hydro iso alpha=0.30                | Q2(0)=  1.33 | psi_c=   nan | max_Re(s)=-0.656
  Raj, Nixon & Dogan (2021) benchmark (a=0.5585, R_ISCO=4.00 r_g; alpha=0.10 psi_c: q=1.5 -> 2.714, q=1.6 -> 2.249):
    alpha=0.03, H/R=0.02: asymp th_fold=40.0 deg (r_BP[10/30/60d]= 99.0/351.9/  nan r_g) | r_out=120 r_g th_fold=12.0 deg
    alpha=0.03, H/R=0.05: asymp th_fold=45.0 deg (r_BP[10/30/60d]= 23.7/ 97.5/  nan r_g) | r_out=120 r_g th_fold=22.0 deg
    alpha=0.10, H/R=0.02: asymp th_fold=84.0 deg (r_BP[10/30/60d]=167.7/191.9/322.7 r_g) | r_out=120 r_g th_fold=22.0 deg
    alpha=0.10, H/R=0.05: asymp th_fold=80.0 deg (r_BP[10/30/60d]= 40.0/ 43.3/ 70.8 r_g) | r_out=120 r_g th_fold=50.0 deg
    alpha=0.30, H/R=0.02: asymp th_fold=80.0 deg (r_BP[10/30/60d]=242.1/223.1/164.0 r_g) | r_out=120 r_g th_fold=50.0 deg
    alpha=0.30, H/R=0.05: asymp th_fold=65.0 deg (r_BP[10/30/60d]= 56.0/ 50.5/ 23.0 r_g) | r_out=120 r_g th_fold=60.0 deg

[BLOCK 2] Viscous-Resistive Magnetic Detuning Ratios & Galerkin vs 1D PDE Convergence Audit
  Analytic ground-mode critical beta_z: beta_z,crit(alpha) = 5.89 / alpha  (=196.5 at alpha=0.03)
  Exact Chebyshev linear viscous-resistive MHD (alpha=0.03, q=1.5; Q2_hydro=8.3839):
    beta_z=1000000: Q2(eta=0)= 8.384 (  1.0x drop), Q3= +0.370 | Q2(Pm=1)= 8.384 (  1.0x drop), Q3= +0.370
    beta_z=   1000: Q2(eta=0)= 7.481 (  1.1x drop), Q3= -1.680 | Q2(Pm=1)= 7.463 (  1.1x drop), Q3= -1.672
    beta_z=    300: Q2(eta=0)= 4.930 (  1.7x drop), Q3= -3.369 | Q2(Pm=1)= 4.899 (  1.7x drop), Q3= -3.328
    beta_z=    100: Q2(eta=0)= 1.495 (  5.6x drop), Q3= -2.706 | Q2(Pm=1)= 1.518 (  5.5x drop), Q3= -2.652
    beta_z=     30: Q2(eta=0)= 0.218 ( 38.5x drop), Q3= -0.951 | Q2(Pm=1)= 0.240 ( 34.9x drop), Q3= -0.941
    beta_z=     10: Q2(eta=0)= 0.059 (142.7x drop), Q3= -0.266 | Q2(Pm=1)= 0.066 (126.4x drop), Q3= -0.267
    beta_z=      3: Q2(eta=0)= 0.035 (240.7x drop), Q3= -0.032 | Q2(Pm=1)= 0.039 (214.0x drop), Q3= -0.028
  Galerkin vertical-mode convergence (Nv=1 -> 3 -> 5) vs pure-NS 1D PDE (Cq=0) across (alpha, beta_z, Pm=1):
    Acoustic eigenfrequencies (Nv=5): omega_ac/Omega = [1.414 2.018 2.741] (exact isothermal He_1,He_3: 1.414, 2.000)
    [alpha=0.03, beta_z= 30, Pm=1]
      psi=0.05 | PDE(Cq=0): Q1=-0.04482 Q2=0.24417 Q3=-0.93006 (W-D=+3.3e-07, noB2=+4.6e-07) | Nv=1 Q2=0.23777 ( -2.6%) | Nv=3 Q2=0.24382 | Nv=5 Q2=0.24468 (+0.2%)
      psi=0.15 | PDE(Cq=0): Q1=-0.04352 Q2=0.27623 Q3=-0.88757 (W-D=+2.3e-05, noB2=+3.5e-05) | Nv=1 Q2=0.22477 (-18.6%) | Nv=3 Q2=0.27474 | Nv=5 Q2=0.27794 (+0.6%)
      psi=0.25 | PDE(Cq=0): Q1=-0.04119 Q2=0.30054 Q3=-0.83195 (W-D=+6.0e-05, noB2=+1.5e-04) | Nv=1 Q2=0.20331 (-32.4%) | Nv=3 Q2=0.30187 | Nv=5 Q2=0.30231 (+0.6%)
      psi=0.30 | PDE(Cq=0): Q1=-0.03981 Q2=0.30364 Q3=-0.79528 (W-D=-1.6e-04, noB2=+2.4e-05) | Nv=1 Q2=0.19121 (-37.0%) | Nv=3 Q2=0.30566 | Nv=5 Q2=0.30446 (+0.3%)
    [alpha=0.03, beta_z=100, Pm=1]
      psi=0.05 | PDE(Cq=0): Q1=-0.04394 Q2=1.51676 Q3=-2.58350 | Nv=1 Q2=1.49057 ( -1.7%) | Nv=3 Q2=1.52496 | Nv=5 Q2=1.52426 (+0.5%)
      psi=0.15 | PDE(Cq=0): Q1=-0.03678 Q2=1.49641 Q3=-2.30920 | Nv=1 Q2=1.30202 (-13.0%) | Nv=3 Q2=1.51937 | Nv=5 Q2=1.50853 (+0.8%)
    [alpha=0.01, beta_z= 30, Pm=1]
      psi=0.03 | PDE(Cq=0): Q1=-0.01498 Q2=0.08893 Q3=-0.97039 | Nv=1 Q2=0.08202 ( -7.8%) | Nv=3 Q2=0.08419 | Nv=5 Q2=0.08750 (-1.6%)
      psi=0.08 | PDE(Cq=0): Q1=-0.01484 Q2=0.11737 Q3=-0.98023 | Nv=1 Q2=0.08063 (-31.3%) | Nv=3 Q2=0.09667 | Nv=5 Q2=0.11344 (-3.3%)
      psi=0.15 | PDE(Cq=0): Q1=-0.01440 Q2=0.13790 Q3=-0.99471 | Nv=1 Q2=0.07687 (-44.3%) | Nv=3 Q2=0.12074 | Nv=5 Q2=0.13495 (-2.1%)
      psi=0.22 | PDE(Cq=0): Q1=-0.01370 Q2=0.14137 Q3=-0.98466 | Nv=1 Q2=0.07164 (-49.3%) | Nv=3 Q2=0.13260 | Nv=5 Q2=0.14273 (+1.0%)
    He_3 2*Omega resonance scaling audit (beta_z=30): a_3 ~ psi^1.9989 alpha^-1.012, Delta_Q2 ~ psi^1.9999 alpha^-1.057 (analytic: psi^2 alpha^-1)
  1D PDE grid, Cq & D_sh/(D_visc+D_res) convergence audit across alpha=0.005..0.03 (H/R=0.005, a=0.9375):
    (alp=0.030, bz= 30) Nz=20 Nt=16 Cq=2.0: Q2(0.20)=0.2756, Q3(0.20)=-0.8491, Dsh/Dp(.2/max)=0.011/0.166, th_crit=  nan deg
    (alp=0.030, bz= 30) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=0.2688, Q3(0.20)=-0.8476, Dsh/Dp(.2/max)=0.013/0.215, th_crit=  nan deg
    (alp=0.030, bz= 30) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=0.2799, Q3(0.20)=-0.8508, Dsh/Dp(.2/max)=0.009/0.135, th_crit=  nan deg
    (alp=0.030, bz=100) Nz=20 Nt=16 Cq=2.0: Q2(0.20)=1.3707, Q3(0.20)=-2.1032, Dsh/Dp(.2/max)=0.048/0.334, th_crit= 60.0 deg
    (alp=0.030, bz=100) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=1.3575, Q3(0.20)=-2.1111, Dsh/Dp(.2/max)=0.061/0.712, th_crit= 60.0 deg
    (alp=0.030, bz=100) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=1.3828, Q3(0.20)=-2.1036, Dsh/Dp(.2/max)=0.039/0.237, th_crit= 60.0 deg
    (alp=0.010, bz= 30) Nz=20 Nt=16 Cq=2.0: Q2(0.20)=0.1699, Q3(0.20)=-0.9146, Dsh/Dp(.2/max)=0.092/0.526, th_crit= 75.0 deg
    (alp=0.010, bz= 30) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=0.1566, Q3(0.20)=-0.8933, Dsh/Dp(.2/max)=0.095/2.538, th_crit= 80.0 deg
    (alp=0.010, bz= 30) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=0.1718, Q3(0.20)=-0.9335, Dsh/Dp(.2/max)=0.078/0.424, th_crit= 75.0 deg
    (alp=0.010, bz=100) Nz=20 Nt=16 Cq=2.0: Q2(0.20)=0.9461, Q3(0.20)=-2.6298, Dsh/Dp(.2/max)=0.341/0.369, th_crit= 40.0 deg
    (alp=0.010, bz=100) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=0.8789, Q3(0.20)=-2.5680, Dsh/Dp(.2/max)=0.375/0.395, th_crit= 40.0 deg
    (alp=0.010, bz=100) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=0.9808, Q3(0.20)=-2.7178, Dsh/Dp(.2/max)=0.288/0.184, th_crit= 35.0 deg
    (alp=0.005, bz= 30) Nz=20 Nt=16 Cq=2.0: Q2(0.20)=0.1378, Q3(0.20)=-0.9371, Dsh/Dp(.2/max)=0.233/0.638, th_crit= 60.0 deg
    (alp=0.005, bz= 30) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=0.1272, Q3(0.20)=-0.9056, Dsh/Dp(.2/max)=0.237/1.086, th_crit= 65.0 deg
    (alp=0.005, bz= 30) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=0.1330, Q3(0.20)=-0.9624, Dsh/Dp(.2/max)=0.193/0.697, th_crit= 65.0 deg
    (alp=0.005, bz=100) Nz=20 Nt=16 Cq=2.0: Q2(0.16)=0.7089, Q3(0.16)=-2.9910, Dsh/Dp(.2/max)=0.373/0.363, th_crit= 30.0 deg
    (alp=0.005, bz=100) Nz=20 Nt=16 Cq=3.5: Q2(0.20)=0.6886, Q3(0.20)=-2.6492, Dsh/Dp(.2/max)=0.672/0.618, th_crit= 35.0 deg
    (alp=0.005, bz=100) Nz=32 Nt=20 Cq=3.5: Q2(0.20)=0.7009, Q3(0.20)=-2.6636, Dsh/Dp(.2/max)=0.290/0.295, th_crit= 30.0 deg

[BLOCK 3] Direct 1D Lagrangian Nonlinear MHD PDE Curves (Nz=20, Nt=16, Cq=3.5), Pm Check & GR-Mag Crossover
  (alpha, beta_z) |  n p_end  minJ  max|E|  Dsh_e |  Q2(0)  Q3(0)  psi_c  max_s |  Q1(end) Q2(end)
  (0.005,   300) |  9  0.16 0.257 2.7e-04  0.634 |  2.605  -9.83    nan -0.012 | -0.00088   2.816
  (0.005,   100) | 13  0.50 0.214 7.6e-04  3.711 |  0.334  -3.42  0.212 +0.004 | -0.00451   0.899
  (0.005,    30) | 14  0.53 0.173 2.0e-03  1.659 |  0.042  -0.97  0.525 +0.008 | -0.00713   0.200
  (0.005,    10) | 12  0.50 0.266 2.7e-05  0.547 |  0.013  -0.26    nan -0.011 | -0.00808   0.058
  (0.010,  1000) | 10  0.35 0.239 1.2e-03  1.436 | 15.350 -10.21  0.277 +0.029 | +0.05976  10.827
  (0.010,   300) | 13  0.50 0.195 3.8e-02  3.686 |  4.241  -8.27    nan -0.005 | +0.02135   5.141
  (0.010,   100) | 16  0.75 0.193 9.3e-03  7.053 |  0.641  -3.33    nan -0.016 | +0.00144   1.748
  (0.010,    30) | 21  1.06 0.188 1.6e-03  3.902 |  0.083  -0.97    nan -0.028 | -0.01045   0.312
  (0.010,    10) | 15  0.65 0.199 5.9e-04  0.379 |  0.024  -0.26    nan -0.020 | -0.01644   0.069
  (0.030,   300) | 12  0.76 0.219 5.8e-02  1.854 |  4.876  -3.31    nan -0.013 | +0.05911   3.973
  (0.030,   100) | 13  0.85 0.253 1.2e-02  2.505 |  1.513  -2.64    nan -0.054 | +0.00394   1.669
  (0.030,    30) | 12  0.75 0.302 1.2e-03  0.542 |  0.239  -0.94    nan -0.090 | -0.03125   0.271
  (0.030,    10) | 11  0.70 0.298 1.3e-04  0.090 |  0.066  -0.27    nan -0.066 | -0.04394   0.086
  (0.100,    30) | 12  0.75 0.404 5.6e-04  0.107 |  0.622  -0.69    nan -0.228 | -0.11254   0.432
  (0.100,    10) | 11  0.70 0.531 3.5e-05  0.010 |  0.204  -0.25    nan -0.152 | -0.14363   0.177
  Resistivity (Pm) robustness check directly from 1D PDE (alpha=0.03, beta_z=30, H/R=0.005, a=0.9375):
    Ideal (eta=0)     : Q2(0)=0.2171, Q3(0)=-0.9467, Q2(.25)=0.2582, max_s=-0.0901, th_fold=nan
    Pm=1 (eta=0.03)   : Q2(0)=0.2393, Q3(0)=-0.9369, Q2(.25)=0.2729, max_s=-0.0901, th_fold=nan
    Pm=0.5 (eta=0.06) : Q2(0)=0.2610, Q3(0)=-0.9269, Q2(.25)=0.2875, max_s=-0.0901, th_fold=nan
  Kerr GR-Magnetic fast-mode resonance crossover r_res(a=0.9375, beta_z):
    beta_z= 10 (lam1=0.2684): q_res=2.3679, r_res=  2.15 r_g
    beta_z= 30 (lam1=0.0895): q_res=1.7412, r_res=  7.48 r_g
    beta_z=100 (lam1=0.0268): q_res=1.5686, r_res= 35.06 r_g
    beta_z=300 (lam1=0.0089): q_res=1.5225, r_res=118.35 r_g
    r=   5.0 r_g (q_eff=1.8173): MHD(b=30) Q2=1.191, Q3=+2.521 | Hydro Q2=0.028, Q3=+0.791
    r=   8.0 r_g (q_eff=1.7299): MHD(b=30) Q2=5.291, Q3=-1.187 | Hydro Q2=0.077, Q3=+1.086
    r=  20.0 r_g (q_eff=1.6114): MHD(b=30) Q2=0.655, Q3=-1.606 | Hydro Q2=0.445, Q3=+2.146
    r= 200.0 r_g (q_eff=1.5137): MHD(b=30) Q2=0.264, Q3=-0.993 | Hydro Q2=6.825, Q3=+3.516
    r=1000.0 r_g (q_eff=1.5029): MHD(b=30) Q2=0.245, Q3=-0.952 | Hydro Q2=8.283, Q3=+1.172

[BLOCK 4] Analytical BP K_{1/3}(z) Theorem & Direct 1D PDE Global Kerr Phase Diagrams (Tables A1 & A2)
  Kerr BVP vs exact analytical K_{1/3}(z) (Q3=+0.0): max rel err = 1.803e-04, |l|_err = 2.22e-16 (PASS)
  Kerr BVP vs exact analytical K_{1/3}(z) (Q3=-2.5): max rel err = 1.644e-04, |l|_err = 2.22e-16 (PASS)
  Universal linear BP peak warp ratio max(psi)/theta_0 vs Q3/Q2: (-100: 0.2258), (-4: 0.2271), (-1: 0.2395), (+0: 0.2928), (+2: 0.7146), (+10: 2.5333)

  TABLE A1: Global Nonlinear Kerr AGN Phase Diagram (H/R = 0.005, a = 0.9375; 1D PDE magnetized)
                   Model | Q2(0)  Q3(0) psi_c | r_BP(10d) psi(10d) psi_max p_end | th_inst th_fold th_crit | Regime
    Hydro a=0.005 (Bz=0) | 50.25  +0.38 0.149 |       nan      nan   0.080  3.20 |     nan     8.0     8.0 | SMALL-TILT TEAR
     MHD a=0.005 b_z=300 |  2.60  -9.83   nan |    1672.0   0.0505   0.092  0.16 |     nan    18.0    18.0 | MOD-TILT TEAR
     MHD a=0.005 b_z=100 |  0.33  -3.42 0.212 |    2326.2   0.0482   0.180  0.50 |     nan    35.0    35.0 | MOD-TILT TEAR
      MHD a=0.005 b_z=30 |  0.04  -0.97 0.525 |    5113.2   0.0480   0.380  0.53 |     nan    65.0    65.0 | HIGH-TILT ONLY
      MHD a=0.005 b_z=10 |  0.01  -0.26   nan |   12624.6   0.0480   0.471  0.50 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.01 (Bz=0) | 25.05  +0.38 0.207 |    1939.5   0.0686   0.322  3.20 |    11.1    15.0    11.1 | SMALL-TILT TEAR
       Aniso FS25 a=0.01 | 11.28  +0.38 0.270 |    1884.5   0.0571   0.583  3.20 |    16.0    22.0    16.0 | SMALL-TILT TEAR
     MHD a=0.01 b_z=1000 | 15.35 -10.21 0.277 |    1899.9   0.0595   0.113  0.35 |     nan    15.0    15.0 | SMALL-TILT TEAR
      MHD a=0.01 b_z=300 |  4.24  -8.27   nan |    1544.2   0.0499   0.110  0.50 |     nan    22.0    22.0 | MOD-TILT TEAR
      MHD a=0.01 b_z=100 |  0.64  -3.33   nan |    2341.8   0.0483   0.205  0.75 |     nan    40.0    40.0 | MOD-TILT TEAR
       MHD a=0.01 b_z=30 |  0.08  -0.97   nan |    5115.6   0.0481   0.881  1.06 |     nan    80.0    80.0 | HIGH-TILT ONLY
       MHD a=0.01 b_z=10 |  0.02  -0.26   nan |   12184.1   0.0481   0.461  0.65 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.03 (Bz=0) |  8.39  +0.37 0.368 |    1086.3   0.0589   0.219  3.20 |     nan    35.0    35.0 | MOD-TILT TEAR
    Aniso a=0.03 av=0.10 |  2.59  -0.15 0.737 |    2085.2   0.0586   0.576  3.20 |     nan    65.0    65.0 | HIGH-TILT ONLY
      MHD a=0.03 b_z=300 |  4.88  -3.31   nan |    1532.5   0.0518   0.268  0.76 |     nan    40.0    40.0 | MOD-TILT TEAR
      MHD a=0.03 b_z=100 |  1.51  -2.64   nan |    2402.1   0.0492   0.518  0.85 |     nan    60.0    60.0 | HIGH-TILT ONLY
       MHD a=0.03 b_z=30 |  0.24  -0.94   nan |    5132.6   0.0483   0.509  0.75 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.03 b_z=10 |  0.07  -0.27   nan |   11998.2   0.0483   0.452  0.70 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.10 (Bz=0) |  2.67  +0.37 2.714 |    1740.0   0.0637   2.114  3.20 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.10 b_z=30 |  0.62  -0.69   nan |    4948.0   0.0504   0.568  0.75 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.10 b_z=10 |  0.20  -0.25   nan |   10033.2   0.0501   0.512  0.70 |     nan     nan     nan | CONNECTED ALL

  TABLE A2: Expanded (H/R, a, alpha, beta_z) Scaling Grid (H/R = 0.001..0.05; a = 0.50, 0.9375, 0.99)
                  Regime |      a   H/R | r_BP(10d) psi(10d) psi_max | th_inst th_fold | Status
        Hydro/ZNF a=0.03 | 0.9375 0.050 |      36.7   0.0627   0.352 |     nan    45.0 | BREAK @45.0d
        Hydro/ZNF a=0.03 | 0.9375 0.015 |     232.4   0.0598   0.391 |    34.4    40.0 | BREAK @34.4d
        Hydro/ZNF a=0.03 | 0.9375 0.005 |    1086.3   0.0589   0.219 |     nan    35.0 | BREAK @35.0d
        Hydro/ZNF a=0.03 | 0.9375 0.001 |    9840.0   0.0585   0.226 |     nan    35.0 | BREAK @35.0d
        Hydro/ZNF a=0.03 | 0.5000 0.005 |     699.3   0.0597   0.216 |     nan    35.0 | BREAK @35.0d
        Hydro/ZNF a=0.03 | 0.9900 0.005 |    1144.0   0.0588   0.220 |     nan    35.0 | BREAK @35.0d
      MHD a=0.005 b_z=30 | 0.9375 0.050 |     222.4   0.0475   0.338 |     nan    65.0 | BREAK @65.0d
      MHD a=0.005 b_z=30 | 0.9375 0.015 |    1176.7   0.0479   0.351 |     nan    65.0 | BREAK @65.0d
      MHD a=0.005 b_z=30 | 0.9375 0.005 |    5113.2   0.0480   0.380 |     nan    65.0 | BREAK @65.0d
      MHD a=0.005 b_z=30 | 0.9375 0.001 |   44495.3   0.0481   0.306 |     nan    60.0 | BREAK @60.0d
      MHD a=0.005 b_z=30 | 0.5000 0.005 |    3381.4   0.0481   0.358 |     nan    65.0 | BREAK @65.0d
      MHD a=0.005 b_z=30 | 0.9900 0.005 |    5437.7   0.0480   0.405 |     nan    65.0 | BREAK @65.0d
       MHD a=0.01 b_z=30 | 0.9375 0.050 |     222.4   0.0476   0.446 |     nan    80.0 | BREAK @80.0d
       MHD a=0.01 b_z=30 | 0.9375 0.015 |    1177.2   0.0479   0.480 |     nan    80.0 | BREAK @80.0d
       MHD a=0.01 b_z=30 | 0.9375 0.005 |    5115.6   0.0481   0.881 |     nan    80.0 | BREAK @80.0d
       MHD a=0.01 b_z=30 | 0.9375 0.001 |   44517.5   0.0481   0.412 |     nan    75.0 | BREAK @75.0d
       MHD a=0.01 b_z=30 | 0.5000 0.005 |    3382.9   0.0481   0.605 |     nan    80.0 | BREAK @80.0d
       MHD a=0.01 b_z=30 | 0.9900 0.005 |    5440.3   0.0481   0.968 |     nan    80.0 | BREAK @80.0d
       MHD a=0.03 b_z=30 | 0.9375 0.050 |     218.5   0.0479   0.506 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=30 | 0.9375 0.015 |    1151.6   0.0482   0.508 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=30 | 0.9375 0.005 |    5132.6   0.0483   0.509 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=30 | 0.9375 0.001 |   44674.1   0.0484   0.509 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=30 | 0.5000 0.005 |    3393.7   0.0484   0.509 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=30 | 0.9900 0.005 |    5296.3   0.0483   0.509 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.9375 0.050 |     209.2   0.0504   0.586 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.9375 0.015 |    1117.9   0.0504   0.573 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.9375 0.005 |    4948.0   0.0504   0.568 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.9375 0.001 |   44137.3   0.0504   0.565 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.5000 0.005 |    3205.1   0.0505   0.573 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=30 | 0.9900 0.005 |    5252.9   0.0504   0.567 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.9375 0.050 |     545.1   0.0477   0.470 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.9375 0.015 |    2864.4   0.0479   0.470 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.9375 0.005 |   12624.6   0.0480   0.471 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.9375 0.001 |  107053.3   0.0480   0.471 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.5000 0.005 |    8151.3   0.0480   0.471 |     nan     nan | CONNECTED <=84d
      MHD a=0.005 b_z=10 | 0.9900 0.005 |   12808.3   0.0480   0.470 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.9375 0.050 |     543.2   0.0478   0.461 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.9375 0.015 |    2776.2   0.0480   0.461 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.9375 0.005 |   12184.1   0.0481   0.461 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.9375 0.001 |  106608.1   0.0481   0.461 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.5000 0.005 |    8120.1   0.0481   0.462 |     nan     nan | CONNECTED <=84d
       MHD a=0.01 b_z=10 | 0.9900 0.005 |   12757.0   0.0481   0.461 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.9375 0.050 |     523.8   0.0481   0.452 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.9375 0.015 |    2735.9   0.0483   0.452 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.9375 0.005 |   11998.2   0.0483   0.452 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.9375 0.001 |  104900.0   0.0483   0.452 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.5000 0.005 |    7777.1   0.0484   0.453 |     nan     nan | CONNECTED <=84d
       MHD a=0.03 b_z=10 | 0.9900 0.005 |   12560.3   0.0483   0.452 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.9375 0.050 |     434.1   0.0504   0.527 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.9375 0.015 |    2263.2   0.0502   0.516 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.9375 0.005 |   10033.2   0.0501   0.512 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.9375 0.001 |   89034.2   0.0501   0.509 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.5000 0.005 |    6586.4   0.0503   0.516 |     nan     nan | CONNECTED <=84d
       MHD a=0.10 b_z=10 | 0.9900 0.005 |   10460.5   0.0501   0.511 |     nan     nan | CONNECTED <=84d

[BLOCK 5-7] Avenue B: Fixed-Mdot AGN 3D Radiosity (H/R < 0.015 Connected Warps + Prescribed Torn Disks)
  [Flat Aligned]       L_disk=6.2463e+44 erg/s, 4pi_err=+0.000%, f_tor30=0.2500, f_tor45=0.5008, f_BLR15=0.0671, R_1/2=[ 19.8  38.2  93.6 121.7] r_g
  [Warp_Mag30_H010   ] H/R=0.010, r_BP=2137.7 r_g, L_irr=0.10%, 4pi_err=-0.008%, f_tor30=0.3497, L_BLR/flat=2.510
  [Warp_Mag45_H010   ] H/R=0.010, r_BP=2315.0 r_g, L_irr=0.20%, 4pi_err=-0.022%, f_tor30=0.4568, L_BLR/flat=3.472
  [Warp_Mag45_H005   ] H/R=0.005, r_BP=5937.5 r_g, L_irr=0.08%, 4pi_err=-0.021%, f_tor30=0.4587, L_BLR/flat=3.476
  [H005 r_out=30k chk] L_irr=0.09%, 4pi_err=-0.032%, K4=1.0058(vs 1.0083), f_tor30=0.4585(vs 0.4587), L_BLR/f=3.476(vs 3.476) (PASS)
  [Warp_Vis45_H010   ] H/R=0.010, r_BP= 967.8 r_g, L_irr=0.54%, 4pi_err=-0.038%, f_tor30=0.4549, L_BLR/flat=3.464
  [SB25 Eq.17 Audit]   Torn_45_R20 (90d mutual): EXACT err=-0.117% vs |n_a.n_b| kernel err=-10.965% (PASS)
  [Torn_45_R20       ] (prescribed) P_LT= 0.07 yr, <L_irr>= 7.64%, max|4pi_err|=0.238%, max_dv/vK=0.291(lin)/0.148(sqrt)
  [Torn_65_R20       ] (prescribed) P_LT= 0.07 yr, <L_irr>= 7.82%, max|4pi_err|=0.121%, max_dv/vK=0.212(lin)/0.107(sqrt)
  [Torn_45_R60       ] (prescribed) P_LT= 0.61 yr, <L_irr>= 4.83%, max|4pi_err|=0.352%, max_dv/vK=0.323(lin)/0.166(sqrt)

  TABLE B1: Continuum SED Ratios vs Flat Aligned at Equal Mdot (4pi-avg & Type-1 i_obs=20 deg)
  [4pi Sky-Averaged]
              Geometry |  L_ion  1500A  2550A  3000A  g4770  V5500  r6231 K2.2um
       Warp_Mag30_H010 |  1.000  0.999  0.998  0.998  0.997  0.997  0.997  1.024
       Warp_Mag45_H010 |  0.999  0.998  0.997  0.996  0.994  0.993  0.993  1.048
       Warp_Mag45_H005 |  1.000  0.999  0.999  0.998  0.997  0.997  0.997  1.008
       Warp_Vis45_H010 |  0.999  0.995  0.991  0.990  0.990  0.992  0.995  1.123
     Torn_45_R20 (avg) |  0.964  1.023  1.075  1.088  1.113  1.117  1.121  1.127
    Torn_45_R20 (180d) |  0.934  1.057  1.137  1.155  1.189  1.195  1.198  1.203
     Torn_65_R20 (avg) |  0.964  1.025  1.078  1.091  1.116  1.120  1.123  1.129
    Torn_65_R20 (180d) |  0.966  1.024  1.074  1.086  1.109  1.114  1.117  1.122
     Torn_45_R60 (avg) |  0.971  0.988  1.044  1.068  1.136  1.154  1.168  1.230
    Torn_45_R60 (180d) |  0.956  0.977  1.085  1.126  1.235  1.262  1.283  1.368
  [Type-1 Observer i_obs = 20 deg from outer-disk pole]
              Geometry |  L_ion  1500A  2550A  3000A  g4770  V5500  r6231 K2.2um
       Warp_Mag30_H010 |  0.866  0.866  0.866  0.867  0.870  0.872  0.874  0.947
       Warp_Mag45_H010 |  0.707  0.707  0.708  0.708  0.714  0.718  0.722  0.868
       Warp_Mag45_H005 |  0.707  0.707  0.707  0.707  0.708  0.708  0.709  0.762
       Warp_Vis45_H010 |  0.707  0.706  0.704  0.704  0.715  0.723  0.733  0.998
     Torn_45_R20 (avg) |  0.614  0.871  1.002  1.031  1.086  1.096  1.103  1.125
     Torn_65_R20 (avg) |  0.621  0.877  1.006  1.035  1.089  1.099  1.106  1.127
     Torn_45_R60 (avg) |  0.557  0.649  0.814  0.874  1.027  1.064  1.093  1.221

  TABLE B2: Smooth 6-Azimuth-Averaged 3D Half-Light Radius Inflation R_{1/2}(lambda) / R_{1/2,flat} (i_obs=20 deg)
              Geometry |   1500A   2550A   5100A   6231A
       Warp_Mag30_H010 |   1.000   1.001   1.007   1.013
       Warp_Mag45_H010 |   1.000   1.001   1.017   1.030
       Warp_Mag45_H005 |   1.000   1.000   1.001   1.003
       Warp_Vis45_H010 |   0.998   0.992   1.032   1.073
     Torn_45_R20 (avg) |   1.456   1.272   1.133   1.113
     Torn_65_R20 (avg) |   1.465   1.273   1.134   1.114
     Torn_45_R60 (avg) |   1.657   1.737   1.406   1.333

  TABLE B3: Prescribed Torn-Disk Precession Variability (Fixed Mdot: phi_obs=0 & 12-Azimuth Range) & Jensen Hardening
      Torn Model i_obs | rms_E(0)      [az rng] mx/mn(0) | rms_FUV   rms_V   rms_K | lag0(V-E)     |lag| rng
     Torn_45_R20  20.0 |    0.516 [0.28..0.65]     4.20 |   0.021   0.054   0.065 |    -180.0 [136.2..180.0]
     Torn_45_R20  45.0 |    0.538 [0.01..0.64]    13.88 |   0.107   0.074   0.066 |      +0.0 [  0.0..152.2]
     Torn_65_R20  20.0 |    0.500 [0.40..0.54]     8.53 |   0.059   0.049   0.056 |    -180.0 [142.7..180.0]
     Torn_65_R20  45.0 |    0.464 [0.41..0.67]     5.11 |   0.091   0.059   0.057 |      +0.0 [  0.0..180.0]
     Torn_45_R60  20.0 |    0.616 [0.33..0.76]     6.02 |   0.181   0.043   0.104 |    -180.0 [ 80.6..180.0]
     Torn_45_R60  45.0 |    0.609 [0.00..0.72]   689.53 |   0.296   0.137   0.111 |      +0.0 [  0.0..154.3]
  [Jensen Duty-Cycle <Mdot>=Mdot_0]: L_bol/flat=1.000000, L_ion/flat=1.0815 (+8.2%), L(>50eV)/flat=1.9514 (+95.1%), V5500/flat=0.8798 (-12.0%)

  TABLE B4: Surrounding Gas Reprocessing — Dusty Torus L_IR/L_bol & BLR Ionizing Mismatch / Peak-or-Cycle-Max Velocity Rocking
              Geometry | f_tor30  xFlat | f_tor45  xFlat | L_BLR/f  EW_b20 | max_dv max_sq max_C2
          Flat Aligned |  0.2500  1.000 |  0.5008  1.000 |   1.000   1.000 |  0.000  0.000  0.000
       Warp_Mag30_H010 |  0.3497  1.399 |  0.5591  1.116 |   2.510   2.898 |  0.342  0.177  0.237
       Warp_Mag45_H010 |  0.4568  1.827 |  0.6524  1.303 |   3.472   4.910 |  0.214  0.108  0.298
       Warp_Mag45_H005 |  0.4587  1.835 |  0.6539  1.306 |   3.476   4.916 |  0.213  0.107  0.299
       Warp_Vis45_H010 |  0.4549  1.820 |  0.6513  1.300 |   3.464   4.899 |  0.215  0.108  0.299
     Torn_45_R20 (avg) |  0.3783  1.513 |  0.6138  1.226 |   2.639   4.296 |  0.291  0.148  0.324
    Torn_45_R20 (180d) |  0.4455  1.782 |  0.6892  1.376 |   3.331  10.941 |  0.000  0.000  0.324
     Torn_65_R20 (avg) |  0.3743  1.497 |  0.6183  1.235 |   2.686   4.322 |  0.212  0.107  0.319
    Torn_65_R20 (180d) |  0.3682  1.473 |  0.6063  1.211 |   2.743   3.888 |  0.152  0.077  0.296
     Torn_45_R60 (avg) |  0.4326  1.730 |  0.6578  1.313 |   3.230   5.800 |  0.323  0.166  0.337
    Torn_45_R60 (180d) |  0.5277  2.111 |  0.7583  1.514 |   4.179  18.253 |  0.000  0.000  0.337

======================================================================================================
ALL VERIFICATION ASSERTIONS PASSED (elapsed: 364.9s)
======================================================================================================
```

## Sources

Every primary source listed below was directly downloaded and read during this revision:

1. **Davis, S. W., & Tchekhovskoy, A.** (2020), *Magnetohydrodynamic Simulations of Active Galactic Nucleus Disks and Jets*, Annual Review of Astronomy and Astrophysics, 58, 407–441. <https://arxiv.org/abs/2101.08839>
2. **Ogilvie, G. I., & Latter, H. N.** (2013), *Local and global dynamics of warped astrophysical discs*, Monthly Notices of the Royal Astronomical Society, 433, 2403–2419. <https://arxiv.org/abs/1303.0263>
3. **Doğan, S., Nixon, C. J., King, A. R., & Pringle, J. E.** (2018), *Instability of warped discs*, Monthly Notices of the Royal Astronomical Society, 476, 1519–1531. <https://arxiv.org/abs/1801.05426>
4. **Paris, J. B., & Ogilvie, G. I.** (2018), *A local model of warped magnetised accretion discs*, Monthly Notices of the Royal Astronomical Society, 477, 2406–2418. <https://arxiv.org/abs/1803.00543>
5. **Gerosa, D., Rosotti, G., & Barbieri, R.** (2020), *The Bardeen-Petterson effect in accreting supermassive black-hole binaries: a systematic approach*, Monthly Notices of the Royal Astronomical Society, 496, 3060–3075. <https://arxiv.org/abs/2004.02894>
6. **Raj, A., Nixon, C. J., & Doğan, S.** (2021), *Disc tearing: numerical investigation of warped disc instability*, The Astrophysical Journal, 909, 81. <https://arxiv.org/abs/2101.05824>
7. **Liska, M. T. P., Kaaz, N., Musoke, G., Tchekhovskoy, A., & Porth, O.** (2023), *Radiation Transport Two-Temperature GRMHD Simulations of Warped Accretion Disks*, The Astrophysical Journal Letters, 944, L48. <https://arxiv.org/abs/2210.10198>
8. **Speicher, J., & Blaes, O.** (2025), *Thermal Spectra of Warped and Broken Accretion Disks*, The Astrophysical Journal, 982, 146. <https://arxiv.org/abs/2501.14629>
9. **Fairbairn, C. W., & Stone, J. M.** (2025), *The Interplay of Parametric and Magnetorotational Instabilities in Oscillatory Shear Flows*, The Astrophysical Journal, 990, 227. <https://arxiv.org/abs/2506.08839>
10. **Kaaz, N., Liska, M., Ward, C., & Davelaar, J.** (2026), *Changing-Look AGN Powered By Disk Tearing*, The Astrophysical Journal. <https://arxiv.org/abs/2511.09626>
11. **Fragile, P. C., Ingram, A., Musoke, G., & Ogilvie, G. I.** (2026), *Tilted, warped, and eccentric disks*, Space Science Reviews. <https://arxiv.org/abs/2603.02993>
12. **Fragile, P. C., Middleton, M. J., Brasseur, B., Bollimpalli, D. A., & Smith, Z.** (2026), *The nature of tilted supercritical accretion discs*, Monthly Notices of the Royal Astronomical Society (`stag711`). <https://arxiv.org/abs/2604.11794> · <https://doi.org/10.1093/mnras/stag711>

Foundational results referenced via the above reviews/papers include Bardeen & Petterson (1975), Page & Thorne (1974), Papaloizou & Pringle (1983), Ogilvie (1999), Nixon et al. (2012), Liska et al. (2019, 2021), Doğan & Nixon (2020), Kaaz et al. (2023), and von Neumann & Richtmyer (1950).

## Comparison with known results

### Earlier Physics Commons Submissions
A direct GitHub API query of `OpenRSI-Foundation/physics-commons` for both `"[PC-7085]"` and `"PC-007085"` returned only issue `#13004` (the previous version of this submission), whose three reviewer requests are fully addressed in this revision.

### Quantitative Reconciliation with Published Theory and Simulations

| Published Study | Regime / Benchmark | Published Outcome | Our Model Result & Honest Comparison |
|---|---|---|---|
| **Paris & Ogilvie (2018)** (`1803.00543`) | Linear ideal inviscid MHD ($Q_3$ only; Eqs. 37–44, 67, 78–87) | $\mu_i=[3.363, 22.30, 57.12, 107.8]$, $B_{\max}=0.944$; nonlinear & viscous-resistive $Q_1, Q_2$ left open | Reproduces $\mu_i$ and $B_{\max}=0.9444$; extends to **nonlinear viscous-resistive** $(Q_1, Q_2, Q_3)$ solved directly via the shock-capturing 1D Lagrangian PDE (validated to $0.2\%\text{–}0.8\%$ at $\alpha=0.03$ and $-3.3\%\text{–}+1.0\%$ at $\alpha=0.01$ against $N_v=5$ multi-vertical-mode Galerkin), proving $\beta_{z,\mathrm{crit}}\approx 5.89/\alpha$, linear $Q_2(0)$ drops ($5.5\text{–}214\times$ at $\mathrm{Pm}=1$), and the isothermal $2\Omega$ $\mathrm{He}_3$ acoustic resonance ($a_3 \propto \psi^{2.00}\alpha^{-1.01}$, $\Delta Q_2 \propto \psi^{2.00}\alpha^{-1.06}$ at $\mathrm{Pm}=1$). |
| **Doğan et al. (2018)** (`1801.05426`) & **Gerosa et al. (2020)** (`2004.02894`) | Unmagnetized isotropic hydro ($Q_3=0$ in Gerosa+2020) | $\psi_c \approx 0.21\text{–}0.22, 0.37\text{–}0.39, 2.71$ ($\alpha=0.01, 0.03, 0.1$); steady-state fold at $\theta_{\rm crit}\sim 10^\circ\text{–}15^\circ$ ($\alpha=0.01$) | Reproduces linearly interpolated $\psi_c = 0.207, 0.368, 2.714$ and $\theta_{\rm crit} = 11.1^\circ$ ($\alpha=0.01$), $35.0^\circ$ ($\alpha=0.03$; $34.4^\circ$ at $H/R=0.015$); extends to a **$Q_3$-inclusive Kerr conservation BVP** with anisotropic MRI/PI stress and 1D-PDE magnetized $(Q_1, Q_2, Q_3)$. |
| **Raj, Nixon & Doğan (2021)** (`2101.05824`) | 18 time-dependent unmagnetized SPH runs ($a=0.5585, R_{\rm out}=120\,r_g, H/R=0.02, 0.05$) | **5/18 runs break/tear**: $(\alpha=0.03, H/R=0.02, 30^\circ\text{ \& }60^\circ)$, $(0.03, 0.05, 60^\circ)$ (plus decaying break at $30^\circ$), $(0.10, 0.02, 60^\circ)$, and an **anomalous tilt-break** at $(0.30, 0.02, 60^\circ)$ | **Not a quantitative match in the asymptotic steady-state limit ($r_{\rm out} \gg r_{\rm BP}$):** at $a=0.5585, H/R=0.02$, our asymptotic Keplerian-$Q_i$ BVP gives higher steady-state fold thresholds of $\theta_{\rm fold} = 40.0^\circ$ ($\alpha=0.03$), $84.0^\circ$ ($\alpha=0.10$), and $80.0^\circ$ ($\alpha=0.30$), and $45.0^\circ, 80.0^\circ, 65.0^\circ$ at $H/R=0.05$. Three physical differences explain why Raj et al.'s SPH runs break at lower tilts: (i) their finite outer radius $R_{\rm out}=120\,r_g$ is comparable to or smaller than the asymptotic BP radius ($r_{\rm BP}(10^\circ) = 99.0\text{–}242.1\,r_g$, and $r_{\rm BP} = 164.0\text{–}351.9\,r_g > R_{\rm out}$ across all $\alpha \in \{0.03, 0.10, 0.30\}$ at $30^\circ\text{–}60^\circ$ for $H/R=0.02$, printed directly in Block 1); imposing $r_{\rm out}=120\,r_g$ in our BVP compresses the warp and lowers $\theta_{\rm fold}$ to $12.0^\circ$ ($\alpha=0.03$), $22.0^\circ$ ($\alpha=0.10$), and $50.0^\circ$ ($\alpha=0.30$); (ii) their Einstein potential has non-Keplerian shear $q(r)\in[1.5,1.75]$, lowering $\psi_c$ at $\alpha=0.10$ ($2.714 \to 2.249$ at $q=1.60$, matching Raj et al. Fig. 4's $\sim 2.25$); (iii) impulsive transient differential precession overshoots steady-state warps, and steady-state BVP cannot capture their anomalous tilt-break at $\alpha=0.30, 60^\circ$. |
| **Liska et al. (2019, 2021, 2023)** (`2210.10198`) & **Kaaz et al. (2023)** | 3D GRMHD ($a=0.9375, H/R=0.015\text{–}0.05$) | $10^\circ, 0.03$ poloidal loop: connected BP; $45^\circ\text{–}65^\circ, 0.02$ toroidal ($\beta \sim 7$, zero net vertical flux): strong tearing at $10\text{–}20\,r_g$ | Explains why $10^\circ$ poloidal stays connected while $45^\circ\text{–}65^\circ$ toroidal/zero-net-flux runs tear, AND proves the GR–magnetic crossover $r_{\rm res}(\beta_z=30)=7.48\,r_g$ separates existing $H/R \ge 0.015$ GRMHD from $H/R < 0.015$ AGN disks ($r_{\rm BP}\gg r_{\rm res}$). |
| **Fragile et al. (2026)** (`2604.11794`, `stag711`) | Tilted supercritical thick GRRMHD ($\theta_0 \le 30^\circ$) | No tearing in thick magnetized disks; accretion rises $6\text{–}10\times$ with tilt via inner standing shocks | Consistent with thick-disk inner cutoff and poloidal magnetic stabilization. |
| **Speicher & Blaes (2025)** (`2501.14629`) | Static Newtonian $10\,M_\odot$ spectra, twistless prescribed warps | Quantified orientation/self-irradiation for XRB disks; Eq. (17) irradiation kernel includes extra $|\mathbf{n}_P\cdot\mathbf{n}_i|$ factor | Extends to relativistic Page–Thorne $10^8\,M_\odot$ AGN disks using **BVP-solved 3D $H/R < 0.015$ warps** and prescribed precessing torn disks, fixes the **$-10.97\%$ photon-flux non-conservation** of the Eq. (17) $|\mathbf{n}_P\cdot\mathbf{n}_i|$ kernel (achieving $\le 0.36\%$ $4\pi$ conservation, $\le 0.04\%$ for full-domain warps), and adds multi-azimuth variability/lags, smooth 3D half-light radii, and BLR/torus reprocessing. |
| **Kaaz et al. (2026)** (`2511.09626`) | Ray-traced single $65^\circ, H/R=0.02$ toroidal torn GRMHD run at $10^8\,M_\odot$ | Demonstrated CL-AGN continuum and broad-line bursts + red-to-blue $H\alpha$ asymmetries from tearing | Adds the missing **strictly equal-$\dot{M}$** three-way control (flat aligned vs. genuine $H/R < 0.015$ connected warps vs. prescribed torn disks), cleanly separating connected-warp foreshortening ($L_{\rm irr} \le 0.54\%$, smooth $R_{1/2}(5100\,\text{\AA}) = 1.001\text{–}1.032\times$) from torn-disk self-irradiation ($L_{\rm irr} = 4.8\text{–}7.8\%$, inflated $R_{1/2} = 1.13\text{–}1.74\times$, anti-correlated EUV–optical precession lag $-180^\circ$ at $\phi_{\rm obs}=0^\circ$ and $136^\circ\text{–}180^\circ$ across azimuth at $R_{\rm tear}=20\,r_g$), fixed-$\langle\dot{M}\rangle_t$ Jensen hardening ($+95.1\%$ above $50\,\mathrm{eV}$, $-12.0\%$ at $V$), and dusty-torus ($1.40\text{–}2.11\times$) / BLR ($2.51\text{–}4.18\times$ ionizing, $2.90\text{–}18.3\times$ EW mismatch, $\pm 0.11\text{–}0.34\,v_{\rm K}\sin i$ peak static offset / $\pm 0.11\text{–}0.32\,v_{\rm K}\sin i$ torn-disk rocking) reprocessing. |
