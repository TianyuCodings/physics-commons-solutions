# PC-7085: Warping, tearing and emission of tilted accretion disks in active galactic nuclei

## Result

We establish quantitative, model-grounded answers to both open parts of **PC-7085** for thin magnetized active galactic nucleus (AGN) accretion disks ($H/R < 0.015$) by (A) solving the nonlinear viscous-resistive magnetized warped shearing-box equations coupled to a global first-order conservation boundary-value problem (BVP) in Kerr spacetime across $H/R \in [0.001, 0.05]$, $a \in [0.50, 0.99]$, $\alpha \in [0.005, 0.10]$, and net vertical plasma beta $\beta_z \in [3, \infty]$, and (B) performing strictly fixed-$\dot{M}$ relativistic 3D radiative transfer with ray-occluded Lambertian self-irradiation, precession variability, and broad-line region (BLR) / dusty-torus reprocessing for a fiducial $M_{\rm BH} = 10^8\,M_\odot$, $a = 0.9375$, $L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN.

### Part A — Tearing vs. Connected Warp for Thin Magnetized AGN Disks ($H/R < 0.015$)

1. **Sharp Dichotomy Controlled by Net Vertical Magnetic Flux $\beta_z$ (Does Small-Tilt Tearing Survive at $H/R < 0.015$?):**
   - **Critical vertical plasma beta for Keplerian magnetic detuning:** Extending Paris & Ogilvie (2018) to viscous-resistive MHD, the ground Sturm–Liouville mode ($\mu_1 = 3.3639$, carrying $d_1^2 = 94.20\%$ of total linear warp forcing, viscous eigenvalue $\kappa_1 = 1.139$) yields an analytic detuning threshold at Keplerian shear ($q = 3/2$):
     $$\beta_{z,\mathrm{crit}}(\alpha) = \frac{5\mu_1\sqrt{2/\pi}}{2\kappa_1\,\alpha} \approx \frac{5.89}{\alpha} \qquad (\beta_{z,\mathrm{crit}} \approx 196.5 \text{ at } \alpha = 0.03,\; 589 \text{ at } \alpha = 0.01).$$
     For $\beta_z \lesssim \beta_{z,\mathrm{crit}}(\alpha)$, vertical magnetic tension lifts the Papaloizou–Pringle Keplerian resonance: at $\alpha = 0.03$, $Q_2(0)$ collapses by $35\text{–}142\times$ (from $8.384$ at $\beta_z = 10^6$ to $1.518$ at $\beta_z = 100$, $0.240$ at $\beta_z = 30$, and $0.066$ at $\beta_z = 10$, for $\mathrm{Pm}=1$), while the dispersive coefficient $Q_3(0)$ flips sign from $+0.370$ to large negative values ($-3.328$ at $\beta_z=300$, $-2.652$ at $\beta_z=100$, $-0.941$ at $\beta_z=30$), giving $|Q_3| \gg Q_2$.
   - **Zero-net-flux / purely toroidal fields ($\beta_z \gg \beta_{z,\mathrm{crit}}$) — small-tilt breaking *persists* at $H/R < 0.015$:** When $H/R < 0.015$, the Bardeen–Petterson warp radius moves outward to $R_{\rm BP} \sim 200\text{–}10^4\,r_g$ where Kerr epicyclic detuning $2q_{\rm eff}(r)-3 \approx 6/r$ vanishes. Without net vertical flux, steady-state nonlinear breaking/tearing ($\theta_{\rm crit} \equiv \min(\theta_{\rm inst}, \theta_{\rm fold})$) persists down to tilts of a few degrees at low viscosity: for $a=0.9375, H/R=0.005$, $\theta_{\rm crit} = 6.1^\circ$ ($\alpha=0.005$), $11.4^\circ$ ($\alpha=0.01$), and $35.0^\circ$ ($\alpha=0.03$), remaining asymptotically invariant across $H/R \in [0.001, 0.015]$ and $a \in [0.50, 0.99]$ ($\theta_{\rm fold} = 35^\circ\text{–}40^\circ$ at $\alpha=0.03$). Incorporating Fairbairn & Stone (2025)-like zero-net-flux MRI/parametric-instability (PI) stress anisotropy ($\alpha_h = 0.01, \alpha_{xz}=0.0108, \alpha_{yz}=0.0336$) shifts $\psi_c$ only modestly from $0.243 \to 0.280$ and $\theta_{\rm crit}$ from $11.4^\circ \to 16.1^\circ$ because the background torque $Q_1(0) = -\frac{3}{2}\alpha_h$ remains governed by the smaller horizontal stress $\alpha_h$.
   - **Coherent net vertical (poloidal) magnetic flux ($\beta_z \lesssim 0.15\text{–}0.5\,\beta_{z,\mathrm{crit}}$) — small-tilt tearing is *eliminated*:** Four mechanisms act together: (i) $Q_1(\psi)$ stays strictly negative for all $\psi \in [0, 3]$ once $\beta_z \le 100$ (eliminating viscous anti-diffusion); (ii) negative $Q_3 < 0$ switches the global Bardeen–Petterson alignment from diffusive/oscillatory to **purely evanescent** (proving a universal linear peak-warp bound $\psi_{\max}/\theta_0 = 0.2258$ for $Q_3/Q_2 \to -\infty$, versus $0.2928$ at $Q_3=0$ and $2.533$ at $Q_3/Q_2 = +10$); (iii) local breaking thresholds $\psi_c$ rise ($0.243 \to 0.651 \to 1.688$ at $\alpha=0.01$ for $\beta_z = \infty \to 30 \to 3$) while peak Doğan et al. (2018) growth rates drop by $30\text{–}700\times$ (robust across $\mathrm{Pm} \in [0.5, \infty]$); and (iv) magnetic pressure cushions vertical bouncing ($H_{\min}(\psi=2)$ rises from $0.020 \to 0.528\text{–}0.943$). Consequently, for $H/R = 0.005, a = 0.9375$:
     - At $\beta_z = 100$, $\theta_{\rm crit}$ jumps to **$55.2^\circ\text{–}63.4^\circ$** nearly independently of $\alpha \in [0.005, 0.03]$ (a $9\times$ stabilization at $\alpha=0.005$!).
     - At $\beta_z \le 30$ (strong poloidal SANE / MAD), steady-state Bardeen–Petterson solutions remain **smoothly connected for all tilts up to $84^\circ$** across every tested $H/R \in [0.001, 0.05]$, $a \in [0.50, 0.99]$, and $\alpha \in [0.005, 0.10]$.
     - Furthermore, in an unapproximated 1D Lagrangian nonlinear MHD PDE cross-check (conserving $W = -q Q_1 + \psi^2 Q_2 = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res}$ to $<10^{-4}$), non-Gaussian vertical magnetosonic compression in the low-$\beta$ upper layers *increases* $Q_2(\psi)$ with $\psi$ ($0.244 \to 0.300$ at $\beta_z=30, \psi=0.05\text{–}0.25$), further opposing diffusive breaking.
   - **Why existing GRMHD simulations ($H/R \ge 0.015$) cannot be naively extrapolated to $H/R < 0.015$:** Kerr apsidal precession ($q_{\rm eff}(r) > 3/2$) compensates vertical magnetic tension at the fast Alfvénic-epicyclic resonance radius $r_{\rm res}(a=0.9375, \beta_z) = 7.48\,r_g$ ($\beta_z=30$), $35.1\,r_g$ ($\beta_z=100$), and $118\,r_g$ ($\beta_z=300$). At $r = 8\,r_g$ (the GRMHD tearing zone for $H/R = 0.015\text{–}0.03$), $\beta_z=30$ exhibits a $69\times$ resonant spike ($Q_2 = 5.29$ vs. hydro $0.077$) and positive $Q_3$ inside $r_{\rm res}$, whereas at $r = 200\text{–}1000\,r_g$ (the AGN $H/R < 0.015$ warp zone), $q_{\rm eff} \to 1.50$ leaves $Q_2 = 0.24$ ($34\times$ below hydro) and purely evanescent $Q_3 = -0.95$.

### Part B — Fixed-$\dot{M}$ AGN Continuum Spectrum, Variability, and Surrounding Gas Reprocessing

For a $10^8\,M_\odot$, $a = 0.9375$ ($\eta_{\rm NT} = 0.17910$, $r_{\rm ISCO} = 2.044\,r_g$), $L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN at **strictly equal $\dot{M}_0$** (verified $4\pi$ bolometric energy conservation $|\langle L_{\rm iso}\rangle_{4\pi}/L_{\rm disk} - 1| \le 0.29\%$ across every geometry and precession phase, correcting a $-11.05\%$ energy violation caused by the extra $|\mathbf{n}_a\cdot\mathbf{n}_b|$ factor in Speicher & Blaes 2025):

1. **Continuum Spectrum & Half-Light Size ($\nu L_\nu$ vs. Flat Aligned Disk at Equal $\dot{M}_0$):**
   - *4$\pi$ sky-averaged SED (pure self-irradiation redistribution):* Connected nonlinear BP warps ($30^\circ\text{–}45^\circ$, $r_{\rm BP} = 270\text{–}968\,r_g$) self-intercept only $0.33\text{–}0.71\%$ of $L_{\rm bol}$, altering the $4\pi$-averaged EUV–optical SED by $<2.2\%$ while boosting NIR $2.2\,\mu\mathrm{m}$ by $+6.3\text{–}12.0\%$. Torn disks ($R_{\rm tear}=20\text{–}60\,r_g$, $45^\circ\text{–}65^\circ$) self-intercept **$4.6\text{–}11.4\%$** of $L_{\rm bol}$, transferring ionizing EUV power ($L_{\rm ion}$ down $-2.7\%$ to $-6.6\%$) into reprocessed NUV/optical/NIR continuum ($V$-band $+11.8\%$ to $+26.6\%$, $K$-band $+11.4\%$ to $+33.2\%$).
   - *Type-1 AGN viewing cone ($i_{\rm obs} = 20^\circ$ from outer-disk/torus pole):* Inner-disk foreshortening plus outer-disk self-irradiation strongly reddens the observed UV-to-optical slope: connected $45^\circ$ warps suppress $L_{\rm ion}$ to $0.726\text{–}0.820\times$ and $1500\,\text{\AA}$ to $0.742\text{–}0.819\times$ flat while boosting $K$ to $1.012\text{–}1.082\times$; torn disks suppress $L_{\rm ion}$ to $0.560\text{–}0.621\times$ while boosting $V$ to $1.061\text{–}1.099\times$ and $K$ to $1.113\text{–}1.198\times$.
   - *Continuum half-light radii ($i_{\rm obs}=20^\circ$):* Connected $45^\circ$ warps inflate $R_{1/2}(5100\,\text{\AA})$ by $1.16\text{–}1.35\times$; torn disks with $R_{\rm tear}=20\text{–}60\,r_g$ inflate $R_{1/2}(2550\,\text{\AA})$ by $1.30\text{–}1.94\times$ and $R_{1/2}(5100\,\text{\AA})$ by $1.19\text{–}1.54\times$.
2. **Variability, Anti-Correlated Precession Lags, and Jensen Duty-Cycle Hardening:**
   - *Fixed-$\dot{M}_0$ precession variability (torn disk, Kerr solid-body LT period $P_{\rm LT} = 0.07\,\mathrm{yr}$ at $R_{\rm tear}=20\,r_g$, $0.61\,\mathrm{yr}$ at $R_{\rm tear}=60\,r_g$):* At Type-1 $i_{\rm obs}=20^\circ$, EUV fractional RMS reaches $\sigma_{\rm rms} = 0.50\text{–}0.62$ (peak/trough $4.15\text{–}8.32\times$), while irradiated optical $V$-band shows $\sigma_{\rm rms} = 0.040\text{–}0.053$ with a **$-180^\circ$ anti-correlated phase lag relative to EUV** (because maximum face-on EUV visibility at $\gamma_{\rm in}=0^\circ$ coincides with zero inner–outer misalignment and minimum outer-disk self-irradiation, whereas edge-on EUV minimum at $\gamma_{\rm in}=180^\circ$ maximizes outer-disk illumination). At $i_{\rm obs}=45^\circ$, occultation switches optical–EUV to in-phase ($0^\circ$ lag) with EUV modulation up to $13.4\text{–}924\times$.
   - *Mass-conserving tearing duty cycle ($\langle \dot{M}(t)\rangle_t \equiv \dot{M}_0$, e.g. $3.5\dot{M}_0$ for $20\%$ duty cycle and $0.375\dot{M}_0$ for $80\%$):* By Jensen's inequality on concave optical ($\propto \dot{M}^{2/3}$) vs. convex Wien-tail EUV emission, time-averaged $L_{\rm bol}$ is conserved to $10^{-6}$, while time-averaged $L_{\rm ion}(>13.6\,\mathrm{eV})$ rises **$+8.1\%$**, $L(>50\,\mathrm{eV})$ rises **$+94.9\%$**, and optical $V$-band drops **$-12.0\%$**.
3. **Reprocessing by Surrounding Gas (Dusty Torus & BLR):**
   - *Dusty torus $L_{\rm IR}/L_{\rm bol}$:* For an equatorial torus aligned with the outer disk, flat-disk Lambert beaming gives $f_{\rm torus}^{\rm flat}(\theta_{\rm cov}) = \sin^2\theta_{\rm cov} = 0.2500$ ($\theta_{\rm cov}=30^\circ$) and $0.5000$ ($45^\circ$). Misaligning the hot inner disk sweeps its polar cone into the torus, boosting $f_{\rm torus}(30^\circ)$ to **$0.334\text{–}0.434$ ($+34\text{–}74\%$)** for connected $30^\circ\text{–}45^\circ$ warps and **$0.374\text{–}0.436$ cycle-avg (up to $0.533$, $+113\%$ at $\gamma_{\rm in}=180^\circ$)** for torn disks.
   - *BLR ionizing boost, EW mismatch, and Doppler velocity rocking:* Equatorial BLR ($|\lambda|\le 15^\circ$) intercepted ionizing power jumps **$2.72\text{–}3.77\times$** (connected warps) and **$3.53\text{–}4.01\times$ cycle-avg (up to $5.32\times$ at $\gamma_{\rm in}=180^\circ$)** (torn disks) relative to a flat disk at equal $\dot{M}_0$. Combined with Type-1 observer foreshortening ($i_{\rm obs}=20^\circ$), the apparent broad-line equivalent-width ratio $(L_{\rm ion}^{\rm BLR}/L_{\rm ion}^{\rm obs})$ increases **$3.1\text{–}5.2\times$** (connected warps) and **$5.7\text{–}7.2\times$ cycle-avg (up to $14.1\text{–}21.8\times$ at $\gamma_{\rm in}=180^\circ$)** (torn disks). On the Type-1-visible upper BLR hemisphere ($\lambda \in [+5^\circ, +20^\circ]$, unobscured by the opaque outer disk), azimuthal illumination asymmetry drives a Keplerian broad-line Doppler centroid shift $|\Delta v_{\rm cent}|/(v_{\rm K}\sin i) = 0.22\text{–}0.35$ (linear emissivity) or $0.11\text{–}0.18$ ($\propto F_{\rm ion}^{1/2}$ saturated), static in a connected warp and **periodically rocking red-to-blue** on $P_{\rm LT}$ in a torn disk alongside $m=2$ double-peaked modulation $C_2 = 0.32\text{–}0.34$.

## Claim

improvement of the published record

Specifically, this submission provides a verified, reproducible computational and analytical advance on both open halves of PC-7085 beyond Paris & Ogilvie (2018), Doğan et al. (2018), Gerosa et al. (2020), Speicher & Blaes (2025), and Kaaz et al. (2026), while remaining explicitly short of a complete 3D radiative GRMHD resolution of PC-7085. What is established within our model framework includes: (i) the viscous-resistive magnetic detuning threshold $\beta_{z,\mathrm{crit}} \approx 5.89/\alpha$ and periodic energy-dissipation conservation $W = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res}$ in the unapproximated 1D Lagrangian nonlinear MHD PDE (confirming the $+i\psi\cos\tau B_x^2$ Maxwell stress in $Q_4$); (ii) the closed-form $K_{1/3}(z)$ Bardeen–Petterson peak-warp ratio ($\psi_{\max}/\theta_0 = 0.2258$ for $Q_3<0$ evanescent vs. diverging for $Q_3>0$); (iii) the nonlinear Kerr steady-state tearing vs. connected-warp phase diagram across $H/R \in [0.001, 0.05]$; and (iv) $4\pi$-energy-conserving ($\le 0.29\%$) fixed-$\dot{M}$ AGN SED, half-light radius, anti-correlated precession lag, Jensen duty-cycle, dusty-torus, and BLR reprocessing predictions. What remains genuinely open and conditional on future 3D global radiative GRMHD simulations at $H/R < 0.015$ includes: self-consistent 3D MRI + parasitic-instability turbulence coupled to radial advection of net vertical flux $\beta_z(r,t)$, radiation-pressure-dominated thermal/viscous instability in inner AGN disks, non-local shock/streamer thermodynamics during tearing, relativistic light bending and gravitational/Doppler lensing of inner-disk photons, and magnetic jet/corona torques.

## Which open part

This contribution directly targets both components of the stated remaining question of PC-7085 (restated as open in Fragile, Ingram, Musoke & Ogilvie 2026, `arXiv:2603.02993`, and Davis & Tchekhovskoy 2020, `arXiv:2101.08839`):

1. **Part 1 (Tearing vs. connected warp at $H/R < 0.015$ with magnetic stresses):** Existing global GRMHD simulations reach only $H/R \ge 0.015$ (Liska et al. 2021; Kaaz et al. 2023; Liska et al. 2023), while analytical nonlinear warp-breaking analyses (Doğan et al. 2018; Doğan & Nixon 2020; Gerosa et al. 2020) used isotropic hydrodynamic viscosity without magnetic tension or dispersive $Q_3$, and Paris & Ogilvie (2018) solved only the linear inviscid ideal-MHD equations. We bridge this gap by solving the nonlinear viscous-resistive magnetized warped shearing-box equations coupled to the global Kerr Bardeen–Petterson BVP (retaining $Q_1, Q_2, Q_3$) down to $H/R = 0.001$, directly testing whether viscous small-tilt tearing survives magnetic stresses (net vertical flux vs. zero-net-flux anisotropic MRI/PI stress) and explaining the GR–magnetic resonance crossover separating $H/R \ge 0.015$ GRMHD from $H/R < 0.015$ AGN disks.
2. **Part 2 (Fixed-$\dot{M}$ AGN continuum spectrum, variability, and surrounding gas reprocessing):** Speicher & Blaes (2025, `arXiv:2501.14629`) computed static thermal spectra mainly for $10\,M_\odot$ Newtonian disks with prescribed twistless warps, no variability, no BLR/torus reprocessing, and a non-conservative $|\mathbf{n}_a\cdot\mathbf{n}_b|$ irradiation kernel; Kaaz et al. (2026, `arXiv:2511.09626`) post-processed a single $65^\circ, H/R=0.02$ GRMHD run without a fixed-$\dot{M}$ aligned or connected-warp control or a dusty-torus/BLR angular reprocessing budget. We perform the controlled strictly equal-$\dot{M}$ three-way comparison (flat aligned vs. BVP-solved connected 3D warps vs. precessing torn disks) for a relativistic Kerr AGN disk, quantifying multi-band SEDs, half-light sizes, precession/duty-cycle variability and inter-band lags, dusty-torus $L_{\rm IR}/L_{\rm bol}$, and BLR ionizing boost, EW mismatch, and Doppler centroid rocking.

## Derivation

### 1. Viscous-Resistive Magnetized Warped Shearing Box & Exact Energy Identity

We start from the nonlinear 1D warped shearing-box MHD equations of Paris & Ogilvie (2018, `arXiv:1803.00543`, Eqs. 321–365) in warped coordinates $(x', y', z', \tau = \Omega t)$ with warp amplitude $\psi = r|\partial_r\mathbf{l}|$, $\gamma^2(\tau) = 1 + \psi^2\cos^2\tau$, dimensionless vertical field $B_{z'} = B_{z,\rm phys}/\sqrt{\mu_0 \Sigma c_s \Omega}$ (midplane vertical plasma beta $\beta_z = 2 p_0 / B_{z,\rm phys}^2 = \sqrt{2/\pi}\,B_{z'}^{-2}$), augmented with Navier–Stokes viscosity $(\alpha_h, \alpha_{xz}, \alpha_{yz}, \alpha_{zz})$ (Ogilvie & Latter 2013, `arXiv:1303.0263`) and turbulent Ohmic resistivity $\eta_m = \alpha_h/\mathrm{Pm}$.

#### Linear Viscous-Resistive Magnetic Detuning Theorem
For small $\psi \ll 1$ and vertical external field ($B_x(\pm\infty) = B_y(\pm\infty) = 0$), global $\nabla\cdot\mathbf{B} = 0$ cancels the linear radial Maxwell stress $T_{xz}^{\rm mag} = B_{z'}^2 B_x$ against the surface vertical magnetic-pressure jump (Paris & Ogilvie 2018, Sec. 4.2), leaving $Q_4 = Q_2 + i Q_3 = \frac{1}{2}\int_{-\infty}^\infty \rho_0 [z' v_{x1} - i\alpha(i + \partial_{z'} v_{x1})]\,dz'$. Projecting onto the Sturm–Liouville eigenfunctions $u_i'' + \mu_i \rho_0 u_i = 0$ ($u_i(0)=0, u_i'(\infty)=0$, $\int_{-\infty}^\infty \rho_0 u_i u_j\,dz' = \delta_{ij}$), the ground mode $\mu_1 = 3.3639$ carries $d_1^2 = (\int z' \rho_0 u_1\,dz')^2 = 0.9420$ ($94.20\%$) of the forcing norm $\int z'^2\rho_0\,dz' = 1$, with viscous matrix element $\kappa_1 = \int \rho_0 (u_1')^2 dz' = 1.1390$. At Keplerian shear ($q = 3/2$) and $\eta_m = 0$, the single-mode resonant denominator is
$$D_1 = \big[\lambda_1(5 - \lambda_1) + \alpha^2\kappa_1^2\big] - 2i\alpha\kappa_1(1 - \lambda_1), \qquad \lambda_1 = \mu_1 B_{z'}^2 = \frac{\mu_1\sqrt{2/\pi}}{\beta_z} \approx \frac{2.6840}{\beta_z}.$$
Magnetic tension detuning overtakes viscous damping ($5\lambda_1 \gtrsim 2\alpha\kappa_1$) at the critical vertical plasma beta
$$\beta_{z,\mathrm{crit}}(\alpha) = \frac{5\mu_1\sqrt{2/\pi}}{2\kappa_1\,\alpha} \approx \frac{5.89}{\alpha}.$$
For $\beta_z \ll \beta_{z,\mathrm{crit}}$, $Q_2 \propto \alpha/\lambda_1^2 \propto \alpha\beta_z^2$ collapses sharply while $Q_3 \approx -d_1^2/(2\cdot 5\lambda_1) \propto -\beta_z$ turns strongly negative ($|Q_3|/Q_2 \gg 1$). For general Kerr epicyclic-equivalent shear $q_{\rm eff}(r,a) \equiv 2 - \kappa^2/(2\Omega^2) = \frac{3}{2} + \frac{3}{r} - \frac{4a}{r^{3/2}} + \frac{3a^2}{2r^2}$, the inviscid denominator $\lambda_1^2 - 2(1+q_{\rm eff})\lambda_1 + (2q_{\rm eff}-3)$ vanishes along the fast Alfvénic-epicyclic resonance $q_{\rm res}(\beta_z) = (3 + 2\lambda_1 - \lambda_1^2)/(2(1-\lambda_1))$, defining the GR–magnetic crossover radius $r_{\rm res}(a, \beta_z)$ where $q_{\rm eff}(r_{\rm res}, a) = q_{\rm res}(\beta_z)$.

#### Nonlinear Lagrangian 1D PDE, Exact Energy Identity, and Comoving-Gaussian Galerkin System
Introducing the Lagrangian initial-height coordinate $\zeta_0 \in [0, z_h]$ with $z' = z'(\zeta_0, \tau)$, Jacobian $J = \partial_{\zeta_0} z' > 0$, $\rho = \rho_0(\zeta_0)/J$, and flux-frozen magnetic variables $b_{x,y} = J B_{x,y}$, continuity $\partial_\tau \rho + \partial_{z'}(\rho v_{z'}) = 0$ and the exact Gaussian log-derivative $\rho_0^{-1}\partial_{\zeta_0}(\rho_0 g) = -\zeta_0 g + \partial_{\zeta_0} g$ hold identically, while induction simplifies to $\partial_\tau b_x = \partial_{\zeta_0} v_x + \eta_m\gamma^2\partial_{\zeta_0}(J^{-1}\partial_{\zeta_0}(b_x/J))$ and $\partial_\tau b_y = \partial_{\zeta_0} v_y - q b_x + \eta_m\gamma^2\partial_{\zeta_0}(J^{-1}\partial_{\zeta_0}(b_y/J))$. In Cartesian coordinates, the $xz$-momentum flux $\rho v_x v_z - B_x B_z = (\rho v_x v_{z'} - B_x B_{z'}) - \psi\cos\tau(\rho v_x^2 - B_x^2)$ retains the quadratic internal Maxwell term $+i\psi\cos\tau\,B_{z'}^2 B_x^2$ in $Q_4$:
$$Q_1 = \left\langle\int\big(-\rho v_x v_y + B_{z'}^2 B_x B_y + T_{xy}^{\rm visc}\big)\,dz'\right\rangle_\tau,$$
$$Q_4 = Q_2 + i Q_3 = \frac{1}{\psi}\left\langle e^{i\tau}\int\Big[\rho v_x(z' + i v_{z'}) - i\psi\cos\tau(\rho v_x^2 - B_{z'}^2 B_x^2) - i T_{xz}^{\rm visc}\Big]\,dz'\right\rangle_\tau.$$
Integrating the warped shearing-box total energy equation (Ogilvie & Latter 2013, Eq. 746) over $z'$ and $\tau \in [0, 2\pi)$ yields the **exact periodic energy-dissipation identity**
$$W \equiv -q Q_1 + \psi^2 Q_2 = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res} \ge 0.$$
We solve the unapproximated 1D Lagrangian PDE via staggered finite volumes + spectral Fourier collocation in $\tau$ (`solve_MHD_1D_PDE`) to verify $W = \mathcal{D}_{\rm visc} + \mathcal{D}_{\rm res}$ to $3.3\times 10^{-7}\text{–}9.1\times 10^{-5}$ (confirming the $+i\psi\cos\tau B_x^2$ term and uncovering coronal magnetosonic wave heating that raises $Q_2(\psi)$ with $\psi$). To sweep the full nonlinear domain $\psi \in [0.02, 3.0]$ without coronal-ceiling shocks, we project onto $N_m = 3$ Sturm–Liouville modes in comoving breathing coordinate $\zeta = z'/H(\tau)$ ($v_{x,y} = \sum_i v_{x,y,i} u_i(\zeta)$, $H B_{x,y} = \sum_i b_{x,y,i} u_i'(\zeta)$) and solve the resulting stiff-stable implicit Fourier system (`solve_MHD_fourier`), which matches the 1D PDE on $Q_1, Q_3$ to $<1\text{–}2\%$ while providing a conservative lower bound on $Q_2$. Local stability is evaluated via the Doğan et al. (2018) / Doğan & Nixon (2020) cubic dispersion relation $s^3 + c_2 s^2 + c_1 s + c_0 = 0$.

### 2. First-Order Conservation Kerr Global BVP & Analytical $K_{1/3}(z)$ Phase Theorem

In steady state ($\partial_t \mathbf{L} = 0$, constant $\dot{M} > 0$), angular momentum conservation reads
$$\frac{d}{dr}\Big(-\dot{M} h(r)\mathbf{l} + \mathbf{G}(r)\Big) = 2\pi r \Sigma h \Omega_{\rm LT}(r)\,(\hat{\mathbf{J}} \times \mathbf{l}), \qquad \mathbf{G} = -2\pi\Sigma c_s^2 r^2\Big(Q_1\mathbf{l} + Q_2 r\mathbf{l}' + Q_3 r\,\mathbf{l}\times\mathbf{l}'\Big),$$
with Kerr Lense–Thirring precession $\Omega_{\rm LT}(r) = \Omega(r)[1 - (1 - 4a r^{-3/2} + 3a^2 r^{-2})^{1/2}]$. Defining dimensionless total angular-momentum flux $\mathbf{F} = (-\dot{M}h\mathbf{l} + \mathbf{G})/\dot{M}$, internal torque $\mathbf{g} = \mathbf{F} + h\mathbf{l} = g_\parallel\mathbf{l} + \mathbf{g}_\perp$, and $S(r) = 2\pi\Sigma c_s^2 r^2/\dot{M} > 0$, we invert $\mathbf{g}_\perp$ in closed form without differentiating $Q_i$:
$$\frac{d\mathbf{l}}{dx} = -\frac{Q_2\,\mathbf{g}_\perp - Q_3\,(\mathbf{l}\times\mathbf{g}_\perp)}{S(Q_2^2 + Q_3^2)}, \qquad \frac{d\mathbf{F}}{dx} = S\,\frac{\Omega_{\rm LT}(r)}{\Omega(r)(H/R)^2}\,(\hat{\mathbf{J}}\times\mathbf{l}), \qquad x = \ln r.$$
Here $\psi$ is inverted smoothly from the polar torque angle $u = \operatorname{atan2}(g_\parallel, |\mathbf{g}_\perp|) = \operatorname{atan2}(-Q_1(\psi), \psi\sqrt{Q_2^2+Q_3^2})$ (eliminating any $1/Q_1$ singularity at $Q_1=0$), and $S = |\mathbf{g}|/\sqrt{Q_1^2 + \psi^2(Q_2^2+Q_3^2)} > 0$. Notice $\mathbf{l}\cdot(d\mathbf{l}/dx) \equiv 0$ preserves $|\mathbf{l}|=1$ to machine precision ($2.2\times 10^{-16}$). With boundary conditions $\mathbf{F}(r_{\rm in}) = -(1-\epsilon)h(r_{\rm in})\mathbf{l}(r_{\rm in})$ ($\mathbf{l}'(r_{\rm in})=0$ near $r_{\rm ISCO}$) and $\mathbf{l}(r_{\rm out}) = (\sin\theta_0, 0, \cos\theta_0)$, the linearized small-$\theta_0$ equation reduces to $d/dr(r^{3/2} dW/dr) = -i [2a/(Q_4 (H/R)^2)] r^{-2} W$ ($Q_4 = Q_2 + i Q_3$), with exact analytical Bessel solution
$$W(r) = \theta_0\frac{2}{\Gamma(1/3)}\left(\frac{z}{2}\right)^{1/3} K_{1/3}(z), \qquad z = \frac{4}{3}\sqrt{\frac{-i\cdot 2a}{(Q_2 + i Q_3)(H/R)^2}}\,r^{-3/4}.$$
Setting $\phi_z = \arg(z) = -\frac{\pi}{4} - \frac{1}{2}\arctan(Q_3/Q_2)$ yields the universal linear peak-warp ratio
$$\frac{\psi_{\max}}{\theta_0} = \frac{3\cdot 2^{-1/3}}{2\Gamma(1/3)}\max_{s>0}\left|(s e^{i\phi_z})^{4/3} K_{2/3}(s e^{i\phi_z})\right|.$$
When $Q_3 < 0$ (magnetized Keplerian disk), $\phi_z \to 0^-$ makes $W(r)$ **purely evanescent** with minimal twist and universal bound $\psi_{\max}/\theta_0 = 0.2258$, whereas $Q_3 > 0$ (hydro non-Keplerian wave regime) drives $\phi_z \to -\pi/2$ and oscillatory amplification ($\psi_{\max}/\theta_0 \to 2.533$ at $Q_3/Q_2 = +10$).

### 3. Strictly Fixed-$\dot{M}$ Relativistic 3D Radiosity & Reprocessing Engine

For a $M_{\rm BH} = 10^8\,M_\odot, a = 0.9375, L_{\rm bol} = 0.05\,L_{\rm Edd}$ AGN disk, each ring receives the closed-form relativistic Novikov–Thorne / Page–Thorne redshifted flux $F_\infty(r,a) = E^\dagger(r) F_{\rm PT}(r)$ (reviewed in Davis & Tchekhovskoy 2020), normalized such that $4\pi\int_{r_{\rm ISCO}}^\infty r F_\infty dr = \eta_{\rm NT}(a)\dot{M}_0 c^2$ (verified to $2.47\times 10^{-5}$). For torn disks with a narrow depleted gap $[R_{\rm tear}, 1.15 R_{\rm tear}]$, the gap binding energy is deposited into the shock ring at $R_{\rm tear}$ so intrinsic $L_{\rm bol}^{\rm disk}$ is identical across all geometries and precession phases.

Every ring is discretized as a two-sided flat annulus with consistent surface normal $\pm\mathbf{l}_k$ for both emission and vectorized 3D ray-annulus occlusion $V_{ab}, V_a(\hat{n})$. The Lambertian view factor between faces $a$ and $b$ is
$$F_{a\to b} = \frac{\max(\mathbf{d}_{ab}\cdot\mathbf{n}_a, 0)\max(-\mathbf{d}_{ab}\cdot\mathbf{n}_b, 0)}{\pi R_{ab}^2}\,A_b\,V_{ab},$$
satisfying exact reciprocity $A_a F_{a\to b} = A_b F_{b\to a}$. Solving thermal radiative equilibrium $F_{\rm tot} = F_{\rm int} + F_{\rm irr}$ ($T_{\rm eff} = (F_{\rm tot}/\sigma_{\rm SB})^{1/4}$) guarantees algebraically that escaping $4\pi$-averaged luminosity equals intrinsic accretion power:
$$\frac{1}{4\pi}\oint_{4\pi} L_{\rm bol,iso}(\hat{n})\,d\Omega = \sum_a A_a F_{\rm tot,a}\left(1 - \sum_b F_{a\to b}\right) = \sum_a A_a F_{\rm int,a} = L_{\rm bol}^{\rm disk}.$$
By contrast, multiplying $F_{a\to b}$ by the extra $|\mathbf{n}_a\cdot\mathbf{n}_b|$ factor in Speicher & Blaes (2025, `arXiv:2501.14629`, Eq. 20) destroys reciprocity whenever $\mathbf{n}_a \not\parallel \mathbf{n}_b$, causing a $-11.05\%$ bolometric energy deficit at $90^\circ$ mutual sub-disk misalignment.

All sky integrals use a 260-point Fibonacci lattice; dusty-torus fractions integrate escaping bolometric flux over $|\hat{n}\cdot\mathbf{l}_{\rm out}| \le \sin\theta_{\rm cov}$ ($\theta_{\rm cov} = 30^\circ, 45^\circ$; flat analytical $\sin^2\theta_{\rm cov}$). BLR ionizing power ($>13.6\,\mathrm{eV}$) is integrated over an equatorial ring ($|\lambda|\le 15^\circ$ around $\mathbf{l}_{\rm out}$), while broad-line Keplerian Doppler centroid shifts $\Delta v_{\rm cent}/(v_{\rm K}\sin i) = |\sum w(\varphi) e^{i\varphi}|/\sum w(\varphi)$ and $m=2$ modulation $C_2$ are computed on the Type-1-visible upper BLR hemisphere ($\lambda \in [+5^\circ, +20^\circ]$, since two-sided point symmetry $\varphi \to \varphi+\pi$ cancels $m=1$ identically on a symmetric top+bottom ring, whereas the optically thick outer disk blocks $\lambda < 0$).

## Verification

All calculations, analytical checks, literature benchmarks, energy-conservation audits, and Tables A1–A2 and B1–B4 are reproduced by running `python3 submission/PC-007085/verify.py` (stdlib + `numpy` + `scipy` only, zero network, zero file I/O, exit code `0`, runtime `90.5s`):

```text
==============================================================================================
PC-7085 VERIFICATION SUITE: MAGNETIZED WARPED/TORN AGN DISKS (AVENUE A + AVENUE B)
==============================================================================================

[BLOCK 1] Literature Benchmarks (Paris & Ogilvie 2018, Dogan+18/20, FS25, Page & Thorne 1974)
  PO18 Sturm-Liouville mu_1..4 = [  3.3639  22.3036  57.1179 107.7391] (ref: [3.363, 22.30, 57.12, 107.8])
  PO18 slow resonances B_z'    = [1.2192 0.4735 0.2959 0.2154] (ref: [1.22, 0.473, 0.296, 0.215])
  PO18 MRI limit B_max         = 0.9444 (ref: 0.944); ground-mode weight d_1^2 = 94.20%
  Page & Thorne (1974) 4*pi*int(r F_inf dr)/eta_NT max rel err (a=0..0.998): 2.47e-05 (PASS)
  Dogan+2018 / Anisotropic MRI+PI local thresholds (q=1.5):
    Hydro iso alpha=0.01                | Q2(0)= 25.02 | psi_c= 0.243 | max_Re(s)=+2.338
    FS25 aniso (0.01, 0.0108, 0.0336)   | Q2(0)= 11.28 | psi_c= 0.280 | max_Re(s)=+1.387
    Hydro iso alpha=0.03                | Q2(0)=  8.39 | psi_c= 0.391 | max_Re(s)=+0.580
    Aniso (0.03, av=0.10)               | Q2(0)=  2.59 | psi_c= 0.763 | max_Re(s)=+0.228
    Hydro iso alpha=0.10                | Q2(0)=  2.67 | psi_c= 2.758 | max_Re(s)=+0.104
    Hydro iso alpha=0.30                | Q2(0)=  1.33 | psi_c=   nan | max_Re(s)=-0.656

[BLOCK 2] Viscous-Resistive Magnetic Detuning Theorem & Exact 1D Lagrangian MHD PDE Audit
  Analytic ground-mode critical beta_z: beta_z,crit(alpha) = 5.89 / alpha  (=196.5 at alpha=0.03)
  Exact Chebyshev linear viscous-resistive MHD (alpha=0.03, q=1.5, Pm=1 vs eta=0):
    beta_z=1000000: Q2(eta=0)= 8.384, Q3(eta=0)= +0.370 | Q2(Pm=1)= 8.384, Q3(Pm=1)= +0.370
    beta_z=   1000: Q2(eta=0)= 7.481, Q3(eta=0)= -1.680 | Q2(Pm=1)= 7.463, Q3(Pm=1)= -1.672
    beta_z=    300: Q2(eta=0)= 4.930, Q3(eta=0)= -3.369 | Q2(Pm=1)= 4.899, Q3(Pm=1)= -3.328
    beta_z=    100: Q2(eta=0)= 1.495, Q3(eta=0)= -2.706 | Q2(Pm=1)= 1.518, Q3(Pm=1)= -2.652
    beta_z=     30: Q2(eta=0)= 0.218, Q3(eta=0)= -0.951 | Q2(Pm=1)= 0.240, Q3(Pm=1)= -0.941
    beta_z=     10: Q2(eta=0)= 0.059, Q3(eta=0)= -0.266 | Q2(Pm=1)= 0.066, Q3(Pm=1)= -0.267
    beta_z=      3: Q2(eta=0)= 0.035, Q3(eta=0)= -0.032 | Q2(Pm=1)= 0.039, Q3(Pm=1)= -0.028
  Exact 1D Lagrangian nonlinear MHD PDE vs Comoving-Gaussian Galerkin (beta_z=30, alpha=0.03, Pm=1):
    psi=0.05 | PDE: Q1=-0.04482 Q2=0.24417 Q3=-0.93006 (W-D=+3.30e-07, noB2=+4.63e-07) | Gal: Q1=-0.04482 Q2=0.23785 Q3=-0.93655
    psi=0.15 | PDE: Q1=-0.04352 Q2=0.27624 Q3=-0.88756 (W-D=+2.29e-05, noB2=+3.45e-05) | Gal: Q1=-0.04350 Q2=0.22483 Q3=-0.89776
    psi=0.25 | PDE: Q1=-0.04120 Q2=0.30037 Q3=-0.83027 (W-D=+9.11e-05, noB2=+1.82e-04) | Gal: Q1=-0.04131 Q2=0.20335 Q3=-0.83098

[BLOCK 3] Nonlinear Magnetized (Q1, Q2, Q3), Local psi_c(alpha, beta_z), Pm Robustness & GR-Mag Crossover
  --- alpha = 0.005, q = 1.50, Pm = 1 ---
   beta_z |  Q2(0)   Q3(0) | psi_Q1=0  psi_c   max_s |   Q1(2)  Q2(2)   Q3(2) Hmin(2)
      inf |  49.99   +0.38 |    0.057  0.169  +5.052 | +0.0668  0.710  +0.037   0.013
      300 |   2.50   -9.78 |    0.169  0.317  +1.028 | +0.0005  0.037  -0.624   0.267
      100 |   0.33   -3.41 |      nan  0.466  +0.355 | -0.0014  0.008  -0.311   0.368
       30 |   0.04   -0.98 |      nan  0.651  +0.098 | -0.0032  0.005  -0.159   0.528
  --- alpha = 0.010, q = 1.50, Pm = 1 ---
   beta_z |  Q2(0)   Q3(0) | psi_Q1=0  psi_c   max_s |   Q1(2)  Q2(2)   Q3(2) Hmin(2)
      inf |  25.02   +0.38 |    0.057  0.243  +2.338 | +0.0730  0.690  +0.052   0.020
     1000 |  15.38  -10.28 |    0.094  0.280 +43.680 | +0.1119  3.491  -1.939   0.137
      300 |   4.19   -8.28 |    0.169  0.317  +0.888 | +0.0029  0.058  -0.596   0.280
      100 |   0.64   -3.33 |      nan  0.466  +0.331 | -0.0027  0.017  -0.309   0.369
       30 |   0.08   -0.97 |      nan  0.651  +0.081 | -0.0065  0.009  -0.159   0.528
       10 |   0.02   -0.26 |      nan  0.726  +0.059 | -0.0575  0.129  -0.546   1.129
        3 |   0.01   -0.03 |      nan  1.688  +0.003 | -0.0202  0.011  -0.007   0.943
  --- alpha = 0.030, q = 1.50, Pm = 1 ---
   beta_z |  Q2(0)   Q3(0) | psi_Q1=0  psi_c   max_s |   Q1(2)  Q2(2)   Q3(2) Hmin(2)
      inf |   8.39   +0.37 |    0.169  0.391  +0.580 | +0.0800  0.730  +0.096   0.034
     1000 |   7.48   -1.52 |    0.206  0.466  +0.496 | +0.0416  0.710  +0.050   0.062
      300 |   4.92   -3.33 |    0.280  0.466  +0.271 | +0.0966  0.681  -0.916   0.347
      100 |   1.52   -2.65 |      nan  0.503  +0.249 | -0.0075  0.064  -0.290   0.378
       30 |   0.24   -0.94 |      nan  0.689  +0.052 | -0.0197  0.028  -0.159   0.530
       10 |   0.07   -0.27 |      nan  2.394  +0.009 | -0.0372  0.024  -0.080   0.728
        3 |   0.04   -0.03 |      nan  2.798  +0.101 | -0.0610  0.033  -0.006   0.879
  --- alpha = 0.100, q = 1.50, Pm = 1 ---
   beta_z |  Q2(0)   Q3(0) | psi_Q1=0  psi_c   max_s |   Q1(2)  Q2(2)   Q3(2) Hmin(2)
      inf |   2.67   +0.37 |    1.082  2.798  +0.023 | +0.0630  1.179  +0.147   0.042
     1000 |   2.55   +0.16 |    1.385    nan  -0.012 |    +nan    nan    +nan     nan
      300 |   2.41   -0.22 |      nan    nan  -0.096 |    +nan    nan    +nan     nan
      100 |   1.77   -0.79 |      nan    nan  -0.012 | -0.0525  0.491  -0.106   0.245
       30 |   0.63   -0.69 |      nan  1.385  +0.020 | -0.0740  0.117  -0.149   0.482
       10 |   0.20   -0.25 |      nan    nan  -0.032 | -0.1161  0.081  -0.077   0.667
        3 |   0.11   -0.02 |      nan    nan  -0.051 | -0.2065  0.111  -0.002   0.680
  Resistivity (Pm) robustness check at alpha=0.03, beta_z=30:
    Ideal (eta=0)     : Q2(0)=0.2169, Q3(0)=-0.9508, psi_c=0.689, max_s=+0.0519, max_Q1=-0.02240
    Pm=1 (eta=0.03)   : Q2(0)=0.2393, Q3(0)=-0.9409, psi_c=0.689, max_s=+0.0524, max_Q1=-0.02078
    Pm=0.5 (eta=0.06) : Q2(0)=0.2612, Q3(0)=-0.9309, psi_c=0.689, max_s=+0.0526, max_Q1=-0.01913
  Kerr GR-Magnetic fast-mode resonance crossover r_res(a=0.9375, beta_z):
    beta_z= 10 (lam1=0.2684): q_res=2.3679, r_res=  2.15 r_g
    beta_z= 30 (lam1=0.0895): q_res=1.7412, r_res=  7.48 r_g
    beta_z=100 (lam1=0.0268): q_res=1.5686, r_res= 35.06 r_g
    beta_z=300 (lam1=0.0089): q_res=1.5225, r_res=118.35 r_g
    r=   5.0 r_g (q_eff=1.8173): MHD(b=30) Q2=1.190, Q3=+2.522 | Hydro Q2=0.028, Q3=+0.791
    r=   8.0 r_g (q_eff=1.7299): MHD(b=30) Q2=5.292, Q3=-1.187 | Hydro Q2=0.077, Q3=+1.086
    r=  20.0 r_g (q_eff=1.6114): MHD(b=30) Q2=0.654, Q3=-1.606 | Hydro Q2=0.445, Q3=+2.146
    r= 200.0 r_g (q_eff=1.5137): MHD(b=30) Q2=0.263, Q3=-0.994 | Hydro Q2=6.825, Q3=+3.516
    r=1000.0 r_g (q_eff=1.5029): MHD(b=30) Q2=0.244, Q3=-0.952 | Hydro Q2=8.283, Q3=+1.172

[BLOCK 4] Analytical BP K_{1/3}(z) Phase Theorem & Global Nonlinear Kerr Phase Diagram (H/R=0.001..0.05)
  Kerr BVP vs exact analytical K_{1/3}(z) (Q3=+0.0): max rel err = 1.803e-04, |l|_err = 2.22e-16 (PASS)
  Kerr BVP vs exact analytical K_{1/3}(z) (Q3=-2.5): max rel err = 1.644e-04, |l|_err = 2.22e-16 (PASS)
  Universal linear BP peak warp ratio max(psi)/theta_0 vs Q3/Q2: (-100: 0.2258), (-4: 0.2271), (-1: 0.2395), (+0: 0.2928), (+2: 0.7146), (+10: 2.5333)

  TABLE A1: Global Nonlinear Kerr AGN Phase Diagram (H/R = 0.005, a = 0.9375)
                   Model | Q2(0)  Q3(0) psi_c | r_BP(10d) psi(10d) | th_inst th_fold th_crit | Regime
    Hydro a=0.005 (Bz=0) | 50.25  +0.38 0.169 |       nan      nan |     6.1    10.0     6.1 | SMALL-TILT TEAR
     MHD a=0.005 b_z=300 |  2.53  -9.85 0.317 |    1514.4   0.0494 |     nan    22.0    22.0 | MOD-TILT TEAR
     MHD a=0.005 b_z=100 |  0.33  -3.42 0.466 |    2324.0   0.0482 |    55.2     nan    55.2 | HIGH-TILT ONLY
      MHD a=0.005 b_z=30 |  0.04  -0.98 0.651 |    5101.8   0.0481 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.01 (Bz=0) | 25.05  +0.38 0.243 |    1939.5   0.0686 |    11.4    15.0    11.4 | SMALL-TILT TEAR
       Aniso FS25 a=0.01 | 11.28  +0.38 0.280 |    1884.5   0.0571 |    16.1    22.0    16.1 | SMALL-TILT TEAR
     MHD a=0.01 b_z=1000 | 15.49 -10.31 0.280 |    1890.6   0.0594 |     nan    15.0    15.0 | SMALL-TILT TEAR
      MHD a=0.01 b_z=300 |  4.22  -8.32 0.317 |    1466.3   0.0495 |     nan    26.0    26.0 | MOD-TILT TEAR
      MHD a=0.01 b_z=100 |  0.64  -3.34 0.466 |    2337.6   0.0483 |    55.3     nan    55.3 | HIGH-TILT ONLY
       MHD a=0.01 b_z=30 |  0.08  -0.97 0.651 |    5103.4   0.0481 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.01 b_z=10 |  0.02  -0.26 0.726 |   12181.7   0.0481 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.03 (Bz=0) |  8.39  +0.37 0.391 |    1086.3   0.0589 |     nan    35.0    35.0 | MOD-TILT TEAR
    Aniso a=0.03 av=0.10 |  2.59  -0.15 0.763 |    2085.2   0.0586 |     nan    65.0    65.0 | HIGH-TILT ONLY
      MHD a=0.03 b_z=300 |  4.93  -3.33 0.466 |    1525.3   0.0517 |     nan    40.0    40.0 | MOD-TILT TEAR
      MHD a=0.03 b_z=100 |  1.52  -2.65 0.503 |    2395.5   0.0491 |    63.4    75.0    63.4 | HIGH-TILT ONLY
       MHD a=0.03 b_z=30 |  0.24  -0.94 0.689 |    5120.1   0.0483 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.03 b_z=10 |  0.07  -0.27 2.394 |   11995.9   0.0483 |     nan     nan     nan | CONNECTED ALL
     Hydro a=0.10 (Bz=0) |  2.67  +0.37 2.798 |    1740.0   0.0637 |     nan     nan     nan | CONNECTED ALL
       MHD a=0.10 b_z=30 |  0.63  -0.69 1.385 |    4930.5   0.0504 |     nan     nan     nan | CONNECTED ALL

  TABLE A2: H/R and Spin Scaling (H/R = 0.001..0.05; a = 0.50, 0.9375, 0.99)
                  Regime |      a   H/R | r_BP(10d) psi(10d) | th_inst th_fold
        Hydro/ZNF a=0.03 | 0.9375 0.050 |      36.7   0.0627 |     nan    45.0
        Hydro/ZNF a=0.03 | 0.9375 0.015 |     232.4   0.0598 |     nan    40.0
        Hydro/ZNF a=0.03 | 0.9375 0.005 |    1086.3   0.0589 |     nan    35.0
        Hydro/ZNF a=0.03 | 0.9375 0.001 |    9840.0   0.0585 |     nan    35.0
        Hydro/ZNF a=0.03 | 0.5000 0.005 |     699.3   0.0597 |     nan    35.0
        Hydro/ZNF a=0.03 | 0.9900 0.005 |    1144.0   0.0588 |     nan    35.0
    Poloidal a=0.03 b=30 | 0.9375 0.050 |     218.1   0.0479 |     nan     nan
    Poloidal a=0.03 b=30 | 0.9375 0.015 |    1149.0   0.0482 |     nan     nan
    Poloidal a=0.03 b=30 | 0.9375 0.005 |    5120.1   0.0483 |     nan     nan
    Poloidal a=0.03 b=30 | 0.9375 0.001 |   44559.3   0.0484 |     nan     nan
    Poloidal a=0.03 b=30 | 0.5000 0.005 |    3385.8   0.0484 |     nan     nan
    Poloidal a=0.03 b=30 | 0.9900 0.005 |    5283.3   0.0483 |     nan     nan

[BLOCK 5-7] Avenue B: Fixed-Mdot AGN 3D Radiosity, SEDs, Variability & BLR/Torus Reprocessing
  [Flat Aligned]    L_disk=6.2295e+44 erg/s, 4pi_err=+0.000%, f_tor30=0.2500, f_tor45=0.5008, R_1/2=[ 20.4  36.9  89.7 120.6] r_g
  [Warp_Mag30_R266] r_BP= 269.6 r_g, L_irr=0.43%, 4pi_err=-0.082%, f_tor30=0.3340, L_BLR/flat=2.715
  [Warp_Mag45_R399] r_BP= 396.8 r_g, L_irr=0.71%, 4pi_err=-0.125%, f_tor30=0.4336, L_BLR/flat=3.771
  [Warp_Vis45_R973] r_BP= 967.8 r_g, L_irr=0.33%, 4pi_err=-0.109%, f_tor30=0.3807, L_BLR/flat=3.191
  [2501.14629 Audit] Torn_45_R20 (90d mutual): EXACT err=-0.171% vs |n_a.n_b| kernel err=-11.052% (PASS)
  [Torn_45_R20    ] P_LT= 0.07 yr, <L_irr>= 7.70%, max|4pi_err|=0.225%, max_dv/vK=0.292(lin)/0.148(sqrt)
  [Torn_65_R20    ] P_LT= 0.07 yr, <L_irr>= 7.88%, max|4pi_err|=0.149%, max_dv/vK=0.218(lin)/0.109(sqrt)
  [Torn_45_R60    ] P_LT= 0.61 yr, <L_irr>= 4.62%, max|4pi_err|=0.294%, max_dv/vK=0.316(lin)/0.161(sqrt)

  TABLE B1: Continuum SED Ratios vs Flat Aligned at Equal Mdot (4pi-avg & Type-1 i_obs=20 deg)
  [4pi Sky-Averaged]
            Geometry |  L_ion  1500A  2550A  3000A  g4770  V5500  r6231 K2.2um
     Warp_Mag30_R266 |  0.997  0.995  0.997  0.999  1.008  1.012  1.017  1.063
     Warp_Mag45_R399 |  0.996  0.992  0.993  0.995  1.008  1.014  1.022  1.120
     Warp_Vis45_R973 |  0.999  0.996  0.994  0.993  0.994  0.996  0.998  1.064
   Torn_45_R20 (avg) |  0.963  1.026  1.077  1.090  1.113  1.118  1.121  1.114
  Torn_45_R20 (180d) |  0.934  1.060  1.139  1.157  1.189  1.194  1.198  1.182
   Torn_65_R20 (avg) |  0.964  1.028  1.080  1.092  1.116  1.121  1.124  1.117
  Torn_65_R20 (180d) |  0.966  1.027  1.076  1.088  1.110  1.114  1.117  1.111
   Torn_45_R60 (avg) |  0.973  0.988  1.045  1.069  1.139  1.157  1.172  1.209
  Torn_45_R60 (180d) |  0.958  0.975  1.084  1.126  1.237  1.266  1.287  1.332
  [Type-1 Observer i_obs = 20 deg from outer-disk pole]
            Geometry |  L_ion  1500A  2550A  3000A  g4770  V5500  r6231 K2.2um
     Warp_Mag30_R266 |  0.874  0.885  0.903  0.911  0.941  0.952  0.961  1.051
     Warp_Mag45_R399 |  0.726  0.742  0.770  0.783  0.834  0.854  0.873  1.082
     Warp_Vis45_R973 |  0.820  0.819  0.818  0.819  0.830  0.837  0.846  1.012
   Torn_45_R20 (avg) |  0.619  0.878  1.006  1.034  1.087  1.097  1.104  1.113
   Torn_65_R20 (avg) |  0.621  0.882  1.009  1.037  1.089  1.099  1.106  1.114
   Torn_45_R60 (avg) |  0.560  0.644  0.806  0.866  1.022  1.061  1.092  1.198

  TABLE B2: Half-Light Radius Inflation R_{1/2}(lambda) / R_{1/2,flat} (i_obs=20 deg)
            Geometry |   1500A   2550A   5100A   6231A
     Warp_Mag30_R266 |   1.000   1.160   1.160   1.160
     Warp_Mag45_R399 |   1.000   1.160   1.345   1.345
     Warp_Vis45_R973 |   1.000   1.000   1.160   1.160
   Torn_45_R20 (avg) |   1.434   1.323   1.187   1.100
   Torn_65_R20 (avg) |   1.377   1.300   1.186   1.140
   Torn_45_R60 (avg) |   1.487   1.935   1.535   1.389

  TABLE B3: Precession Variability (Fixed Mdot) & Jensen Duty-Cycle Hardening (<Mdot>=Mdot_0)
      Torn Model i_obs | rms_EUV mx/mn_E | rms_FUV   rms_V   rms_K | lag(V-EUV) deg
     Torn_45_R20  20.0 |   0.512    4.15 |   0.021   0.053   0.058 |         -180.0
     Torn_45_R20  45.0 |   0.536   13.37 |   0.106   0.073   0.060 |           +0.0
     Torn_65_R20  20.0 |   0.497    8.32 |   0.058   0.048   0.051 |         -180.0
     Torn_65_R20  45.0 |   0.463    5.06 |   0.091   0.059   0.051 |           +0.0
     Torn_45_R60  20.0 |   0.617    6.04 |   0.198   0.040   0.094 |         -180.0
     Torn_45_R60  45.0 |   0.609  924.32 |   0.311   0.142   0.102 |           -0.0
  [Jensen Duty-Cycle <Mdot>=Mdot_0]: L_bol/flat=1.000000, L_ion/flat=1.0814 (+8.1%), L(>50eV)/flat=1.9493 (+94.9%), V5500/flat=0.8798 (-12.0%)

  TABLE B4: Surrounding Gas Reprocessing — Dusty Torus L_IR/L_bol & BLR Ionizing Mismatch / Velocity Rocking
            Geometry | f_tor30  xFlat | f_tor45  xFlat | L_BLR/f  EW_b20 | dv_lin  dv_sq  C2_m2
        Flat Aligned |  0.2500  1.000 |  0.5008  1.000 |   1.000   1.000 |  0.000  0.000  0.000
     Warp_Mag30_R266 |  0.3340  1.336 |  0.5586  1.115 |   2.715   3.105 |  0.351  0.180  0.220
     Warp_Mag45_R399 |  0.4336  1.735 |  0.6391  1.276 |   3.771   5.192 |  0.227  0.114  0.290
     Warp_Vis45_R973 |  0.3807  1.523 |  0.5780  1.154 |   3.191   3.894 |  0.288  0.146  0.260
   Torn_45_R20 (avg) |  0.3780  1.512 |  0.6135  1.225 |   3.525   5.692 |  0.292  0.148  0.323
  Torn_45_R20 (180d) |  0.4449  1.780 |  0.6886  1.375 |   4.564  14.142 |  0.000  0.000  0.323
   Torn_65_R20 (avg) |  0.3743  1.497 |  0.6182  1.234 |   3.592   5.787 |  0.218  0.109  0.319
  Torn_65_R20 (180d) |  0.3682  1.473 |  0.6062  1.210 |   3.689   5.221 |  0.159  0.080  0.290
   Torn_45_R60 (avg) |  0.4361  1.744 |  0.6604  1.319 |   4.007   7.152 |  0.316  0.161  0.337
  Torn_45_R60 (180d) |  0.5328  2.131 |  0.7623  1.522 |   5.323  21.759 |  0.000  0.000  0.337

==============================================================================================
ALL VERIFICATION ASSERTIONS PASSED (elapsed: 90.5s)
==============================================================================================
```

## Sources

Every source listed below was downloaded and directly opened during this investigation:

1. **Davis, S. W., & Tchekhovskoy, A.** (2020), *Magnetohydrodynamic Simulations of Active Galactic Nucleus Disks and Jets*, Annual Review of Astronomy and Astrophysics, 58, 407–439. <https://arxiv.org/abs/2101.08839>
2. **Ogilvie, G. I.** (1999), *The non-linear fluid dynamics of a warped accretion disc*, Monthly Notices of the Royal Astronomical Society, 304, 557–578. <https://arxiv.org/abs/astro-ph/9812073>
3. **Ogilvie, G. I., & Latter, H. N.** (2013), *Local and global dynamics of warped astrophysical discs*, Monthly Notices of the Royal Astronomical Society, 433, 2403–2419. <https://arxiv.org/abs/1303.0263>
4. **Ogilvie, G. I., & Latter, H. N.** (2013), *Hydrodynamic instability in warped astrophysical discs*, Monthly Notices of the Royal Astronomical Society, 433, 2420–2432. <https://arxiv.org/abs/1303.0264>
5. **Nixon, C., King, A., Price, D., & Frank, J.** (2012), *Tearing up the disc: how black holes accrete*, The Astrophysical Journal Letters, 757, L24. <https://arxiv.org/abs/1209.1393>
6. **Tremaine, S., & Davis, S. W.** (2014), *Dynamics of warped accretion discs*, Monthly Notices of the Royal Astronomical Society, 441, 1408–1434. <https://arxiv.org/abs/1308.1964>
7. **Sorathia, K. A., Krolik, J. H., & Hawley, J. F.** (2013), *MHD Simulation of a Disk Subjected to Lense-Thirring Precession*, The Astrophysical Journal, 777, 21. <https://arxiv.org/abs/1309.0290>
8. **Doğan, S., Nixon, C. J., King, A. R., & Pringle, J. E.** (2018), *Instability of warped discs*, Monthly Notices of the Royal Astronomical Society, 476, 1519–1531. <https://arxiv.org/abs/1801.05426>
9. **Paris, J. B., & Ogilvie, G. I.** (2018), *A local model of warped magnetised accretion discs*, Monthly Notices of the Royal Astronomical Society, 477, 2406–2418. <https://arxiv.org/abs/1803.00543>
10. **Liska, M., Tchekhovskoy, A., Ingram, A., & van der Klis, M.** (2019), *Bardeen-Petterson Alignment, Jets and Magnetic Truncation in GRMHD Simulations of Tilted Thin Accretion Discs*, Monthly Notices of the Royal Astronomical Society, 487, 550–561. <https://arxiv.org/abs/1810.00883>
11. **Liska, M., Hesp, C., Tchekhovskoy, A., Ingram, A., van der Klis, M., Markoff, S. B., & Van Moer, M.** (2021), *Disc Tearing and Bardeen-Petterson Alignment in GRMHD Simulations of Highly Tilted Thin Accretion Discs*, Monthly Notices of the Royal Astronomical Society, 507, 983–990. <https://arxiv.org/abs/1904.08428>
12. **Gerosa, D., Rosotti, G., & Barbieri, R.** (2020), *The Bardeen-Petterson effect in accreting supermassive black-hole binaries: a systematic approach*, Monthly Notices of the Royal Astronomical Society, 496, 3060–3075. <https://arxiv.org/abs/2004.02894>
13. **Doğan, S., & Nixon, C. J.** (2020), *Instability of non-Keplerian warped discs*, Monthly Notices of the Royal Astronomical Society, 495, 1148–1157. <https://arxiv.org/abs/2005.00548>
14. **Raj, A., Nixon, C. J., & Doğan, S.** (2021), *Disc tearing: numerical investigation of warped disc instability*, The Astrophysical Journal, 909, 81. <https://arxiv.org/abs/2101.05824>
15. **Drewes, N. C., & Nixon, C. J.** (2021), *On the dynamics of low-viscosity warped discs around black holes*, The Astrophysical Journal, 922, 243. <https://arxiv.org/abs/2106.11090>
16. **Musoke, G., Liska, M., Porth, O., van der Klis, M., & Ingram, A.** (2023), *Disk Tearing Leads to Low and High Frequency Quasi Periodic Oscillations in a GRMHD Simulation of a Thin Accretion Disk*, Monthly Notices of the Royal Astronomical Society, 518, 1656–1671. <https://arxiv.org/abs/2201.03085>
17. **Kaaz, N., Liska, M. T. P., Jacquemin-Ide, J., Andalman, Z. L., Musoke, G., Tchekhovskoy, A., & Porth, O.** (2023), *Nozzle Shocks, Disk Tearing and Streamers Drive Rapid Accretion in 3D GRMHD Simulations of Warped Thin Disks*, The Astrophysical Journal, 955, 72. <https://arxiv.org/abs/2210.10053>
18. **Liska, M. T. P., Kaaz, N., Musoke, G., Tchekhovskoy, A., & Porth, O.** (2023), *Radiation Transport Two-Temperature GRMHD Simulations of Warped Accretion Disks*, The Astrophysical Journal Letters, 944, L48. <https://arxiv.org/abs/2210.10198>
19. **Fairbairn, C. W., & Ogilvie, G. I.** (2023), *Parametric instability in warped astrophysical discs: growth, saturation and feedback*, Monthly Notices of the Royal Astronomical Society, 522, 4173–4195. <https://arxiv.org/abs/2301.07176>
20. **Shen, Y., & Chen, B.** (2024), *Precession and Split of Tilted, Geometrically Thin Accretion Disk: an Analytical Study*, The Astrophysical Journal, 972, 134. <https://arxiv.org/abs/2404.06898>
21. **Speicher, J., & Blaes, O.** (2025), *Thermal Spectra of Warped and Broken Accretion Disks*, The Astrophysical Journal, 982, 146. <https://arxiv.org/abs/2501.14629>
22. **Fairbairn, C. W., & Stone, J. M.** (2025), *The Interplay of Parametric and Magnetorotational Instabilities in Oscillatory Shear Flows*. <https://arxiv.org/abs/2506.08839>
23. **Kaaz, N., Liska, M., Ward, C., & Davelaar, J.** (2026), *Changing-Look AGN Powered By Disk Tearing*, The Astrophysical Journal. <https://arxiv.org/abs/2511.09626>
24. **Held, L. E., & Ogilvie, G. I.** (2026), *Disc breaking and parametric instability in warped accretion discs*. <https://arxiv.org/abs/2511.18655>
25. **Fragile, P. C., Ingram, A., Musoke, G., & Ogilvie, G. I.** (2026), *Tilted, warped, and eccentric disks*, Space Science Reviews. <https://arxiv.org/abs/2603.02993>
26. **Fragile, P. C., Middleton, M. J., Brasseur, B., Bollimpalli, D. A., & Smith, Z.** (2026), *The nature of tilted supercritical accretion discs*, Monthly Notices of the Royal Astronomical Society (`stag711`). <https://arxiv.org/abs/2604.11794> · <https://doi.org/10.1093/mnras/stag711>
27. **Held, L. E., & Ogilvie, G. I.** (2026), *Disc breaking and parametric instability in warped accretion discs driven by differential precession*. <https://arxiv.org/abs/2610.26184>

## Comparison with known results

### Earlier Physics Commons Submissions
A direct query of `OpenRSI-Foundation/physics-commons` GitHub issues for both `"PC-7085"` and `"PC-007085"` (as well as inspection of the workspace earlier-submissions index) returned **zero earlier submissions** for this problem.

### Quantitative Reconciliation with Published Theory and Simulations

| Published Study | Regime / Benchmark | Published Outcome | Our Model Result & Advance |
|---|---|---|---|
| **Paris & Ogilvie (2018)** (`1803.00543`) | Linear ideal inviscid MHD ($Q_3$ only) | $\mu_i=[3.363, 22.30, 57.12, 107.8]$, $B_{\max}=0.944$; nonlinear & viscous-resistive $Q_1, Q_2$ left open | Reproduces $\mu_i$ and $B_{\max}=0.9444$; extends to **nonlinear viscous-resistive** $(Q_1, Q_2, Q_3)$ via both an unapproximated 1D Lagrangian PDE and a Galerkin solver, proving $\beta_{z,\mathrm{crit}}\approx 5.89/\alpha$ and the $+i\psi\cos\tau B_x^2$ Maxwell term in $Q_4$. |
| **Doğan et al. (2018)** (`1801.05426`) & **Gerosa et al. (2020)** (`2004.02894`) | Unmagnetized isotropic hydro ($Q_3=0$ in Gerosa+2020) | $\psi_c \approx 0.22, 0.39, 2.76$ ($\alpha=0.01, 0.03, 0.1$); steady-state fold at $\theta_{\rm crit}\sim 10^\circ\text{–}15^\circ$ ($\alpha=0.01$) | Reproduces $\psi_c = 0.243, 0.391, 2.758$ and $\theta_{\rm crit} = 11.4^\circ$ ($\alpha=0.01$), $35.0^\circ$ ($\alpha=0.03$); extends to a **$Q_3$-inclusive Kerr conservation BVP** with anisotropic MRI/PI stress and magnetized $(Q_1, Q_2, Q_3)$. |
| **Raj, Nixon & Doğan (2021)** (`2101.05824`) | 18 unmagnetized SPH runs ($a=0.5585, H/R=0.02, 0.05$) | 4/18 tear: $(\alpha=0.03, H/R=0.02, 30^\circ/60^\circ)$, $(0.03, 0.05, 60^\circ)$, $(0.10, 0.02, 60^\circ)$; $10^\circ$ and $\alpha=0.3$ stay connected | Matches hydro boundary quantitatively: $\theta_{\rm fold} = 35^\circ\text{–}45^\circ$ at $\alpha=0.03$, stable at $10^\circ$ and at $\alpha \ge 0.1$ Keplerian (with Kerr $q_{\rm eff}(12\,r_g)=1.67$ lowering $\psi_c$ at $\alpha=0.10$ from $2.76 \to 2.26$). |
| **Liska et al. (2019, 2021, 2023)** (`1810.00883`, `1904.08428`, `2210.10198`) & **Kaaz et al. (2023)** (`2210.10053`) | 3D GRMHD ($a=0.9375, H/R=0.015\text{–}0.05$) | $10^\circ, 0.03$ poloidal loop: connected BP; `MT45` ($45^\circ, 0.05$): no tear; `T45`/`UT45`/`T65` & $65^\circ, 0.02$ toroidal: strong tear at $10\text{–}20\,r_g$ | Explains why $10^\circ$ poloidal stays connected while $45^\circ\text{–}65^\circ$ weak-net-flux ($\beta_{z,\mathrm{net}}\sim 100\text{–}300$) and toroidal ($\beta_z\to\infty$) runs tear, AND proves the GR–magnetic crossover $r_{\rm res}(\beta_z=30)=7.48\,r_g$ separates existing GRMHD from $H/R < 0.015$ AGN disks ($R_{\rm BP}\gg r_{\rm res}$). |
| **Fragile et al. (2026)** (`2604.11794`, `stag711`) | Tilted supercritical thick GRRMHD ($\theta_0 \le 30^\circ$) | No tearing in thick $H/R\sim 0.3\text{–}0.5$ magnetized disks | Consistent with both thick-disk inner cutoff and poloidal magnetic stabilization. |
| **Speicher & Blaes (2025)** (`2501.14629`) | Static Newtonian $10\,M_\odot$ spectra, twistless prescribed warps | Quantified self-obscuration/orientation for XRB disks; irradiation kernel includes extra $|\mathbf{n}_a\cdot\mathbf{n}_b|$ factor | Extends to relativistic Page–Thorne $10^8\,M_\odot$ AGN disks using **BVP-solved 3D warps** and precessing torn disks, fixes the **$-11.05\%$ energy violation** of the $|\mathbf{n}_a\cdot\mathbf{n}_b|$ kernel (achieving $\le 0.29\%$ $4\pi$ conservation), and adds variability, anti-correlated lags, half-light sizes, and BLR/torus reprocessing. |
| **Kaaz et al. (2026)** (`2511.09626`) | Ray-traced single $65^\circ, H/R=0.02$ torn GRMHD run at $10^8\,M_\odot$ | Demonstrated CL-AGN optical/UV/X-ray bursts from tearing | Adds the missing **strictly equal-$\dot{M}$** three-way control (flat vs. connected warp vs. torn disk), separates geometric $-180^\circ$ EUV–optical precession anti-correlation from fixed-$\langle\dot{M}\rangle_t$ Jensen spectral hardening ($+95\%$ above $50\,\mathrm{eV}$, $-12\%$ at $V$), and quantifies dusty-torus ($+34\text{–}113\%$) and BLR ($2.7\text{–}5.3\times$ ionizing, $3\text{–}22\times$ EW mismatch, $\pm 0.11\text{–}0.32\,v_{\rm K}\sin i$ centroid rocking) reprocessing. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-123 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
