# PC-774: Onset of fast magnetic reconnection in a stressed plasma current sheet

## Result

We establish four mathematically proved and numerically verified theorems providing quantitative, regime-dependent multiscale onset criteria for abrupt fast magnetic reconnection across guide-field, high-Lundquist-number, dynamically thinning, three-dimensional (3D) pressure-anisotropic, and normal-field ($B_n$) current sheets—covering the four major regimes where the antiparallel collisional-to-Hall criterion of Cassak, Shay & Drake (2005) and Shi et al. (2026) ($\delta_{\rm SP} \lesssim d_i$) does not govern the transition:

1. **Theorem 1 — Unified Two-Fluid Master Riccati ODE, Profile-Generalized Semi-Collisional Ideal Tearing, and Universal 5-Regime Phase Diagram (Guide-Field High-$S_L$):**
   From the 4th-order linearized reduced two-fluid tearing PDEs retaining simultaneous resistivity ($S_a^{-1}$), electron inertia ($d_e$), and ion sound/thermal gyroradius $\rho_\tau = \sqrt{\rho_s^2 + \rho_i^2} = \rho_s\sqrt{1+T_i/T_e}$, introducing the effective flux-breaking scale $d_{\rm eff}^2(\gamma) \equiv d_e^2 + (\gamma S_a)^{-1}$ reduces the entire inner layer in Fourier space ($q$) to one exact, scale-free first-order Riccati ODE:
   $$\frac{dY}{dq} = -d_{\rm eff}^2(\gamma) + \frac{(\gamma/k)^2(1 + qY)^2}{1 + \rho_\tau^2 q^2}, \qquad Y(0) = \frac{\pi}{\Delta'},$$
   which recovers all 8 asymptotic tearing branch prefactors simultaneously (verified against full 4th-order Chebyshev spectral PDEs to $0.003\%\text{--}0.226\%$). For any current sheet profile with small-$k$ matching $\Delta' a \simeq C_p (ka)^{-p}$ ($p > 0$), setting $\gamma_{\max}\tau_L = 1$ yields the **semi-collisional ideal-tearing onset aspect ratio** (previously uncharacterized):
   $$\left(\frac{a}{L}\right)_c^{\rm RMHD}(p) \sim S_L^{-\frac{p+1}{2(2p+1)}}, \qquad \left(\frac{a}{L}\right)_c^{\rm SC}(p) = C_{\rm SC}(p)\left(\frac{\rho_\tau}{L}\right)^{\mathbf{1/3}} S_L^{-\frac{p+2}{6(2p+1)}}, \qquad \left(\frac{a}{L}\right)_c^{\rm CL}(p) = C_{\rm CL}(p)\left(\frac{\rho_\tau}{L}\right)^{\mathbf{1/3}}\left(\frac{d_e}{L}\right)^{\frac{p+2}{3(2p+1)}}.$$
   For a Harris sheet ($p=1$), $(a/L)_c^{\rm SC} = (2/\pi)^{1/3}(\rho_\tau/L)^{1/3} S_L^{-1/6}$ (exact peak $\gamma_{\max}\tau_L = (2/\pi)^{2/3} = 0.74004$ at $a/L = (\rho_\tau/L)^{1/3}S_L^{-1/6}$); for a sinusoidal/double-peaked sheet ($p=2$), $(a/L)_c^{\rm SC} \propto (\rho_\tau/L)^{1/3} S_L^{-2/15}$. The $\rho_\tau/L$ exponent is **universally $1/3$ for all $p > 0$**, and both static regime boundaries are **strictly independent of $p$**:
   $$S_L^{\rm RMHD\leftrightarrow SC} = \left(\frac{L}{\rho_\tau}\right)^2, \qquad S_L^{\rm SC\leftrightarrow CL} = \left(\frac{L}{d_e}\right)^2,$$
   while direct kinetic collapse ($a_c \le \rho_\tau$, recovering the Cassak–Shi kinetic threshold without a macroscopic tearing stage) occurs only for $L/\rho_\tau \le S_L^{(p+2)/[4(2p+1)]}$ in the semi-collisional band ($L/\rho_\tau \le S_L^{1/4}$ for $p=1$) or $L/\rho_\tau \le (\rho_\tau/d_e)^{(p+2)/(3p)}$ in the collisionless regime ($L \le \rho_\tau^2/d_e$ for $p=1$).

2. **Theorem 2 — Closed-Form Lambert-$W_{-1}$ Dynamical Least-Time Disruption Theory with Outflow Advection Across Two-Fluid Regimes:**
   Extending the advection–growth PDE $\partial_{\hat{t}} f - \hat{k}\partial_{\hat{k}} f = (\hat{\gamma} - \frac{1}{2})f$ of Comisso et al. (2017) and Huang, Comisso & Bhattacharjee (2019) for an exponentially thinning sheet $\hat{a}(\hat{t}) = \hat{a}_0 e^{-\hat{t}/\hat{\tau}}$ with seed perturbation $\epsilon$ to the semi-collisional ($m=2$) and collisionless ($m=3$) kinetic-Alfvén-wave (KAW) regimes, we prove an exact cancellation of the disruption wavenumber $\hat{k}_d$ in the nonlinear saturation condition $w = 2\sqrt{\hat{a}_d f_d/\hat{k}_d} = \hat{\delta}_{\rm in} = \sqrt{(\hat{a}_d\hat{\gamma}_d/\hat{k}_d)\hat{d}_{\rm eff}}$, giving $f_d = \frac{1}{4}\hat{\gamma}_d \hat{d}_{\rm eff}(\hat{\gamma}_d)$ and the unified closed-form disruption growth rate $\hat{\gamma}_d = X$ and aspect ratio $\hat{a}_d = (C_g P/X)^{1/m}$:
   $$X = -\frac{m\beta}{\hat{\tau}} W_{-1}\!\left(-\frac{\hat{\tau}}{m\beta} e^{-\Lambda_0/\beta}\right), \qquad \beta = \frac{\hat{\tau}}{2m} + r, \qquad \Lambda_0 = \frac{\hat{\tau}}{2m}(1 + \ln 2) + \ln\!\left(\frac{D_0}{4\epsilon}\right),$$
   with $(m, C_g, P, r, D_0) = (\frac{3}{2}, 0.6235, S_L^{-1/2}, \frac{1}{2}, S_L^{-1/2})$ [RMHD], $(2, (2/\pi)^{2/3}, S_L^{-1/3}\hat{\rho}_\tau^{2/3}, \frac{1}{2}, S_L^{-1/2})$ [SC], and $(3, 2/\pi, \hat{d}_e\hat{\rho}_\tau, 1, \hat{d}_e)$ [CL]. Consequently, **finite thinning rates and noise universally shift both regime boundaries downward below their static values** by $\sim \hat{\tau}/|-W_{-1}| \propto \hat{\gamma}_d^{-1}$:
   $$S_{\rm cr}^{\rm RMHD\to SC} \approx \frac{C_{\rm RMHD}^4 (\hat{\gamma}_d^{\rm SC})^3}{C_{\rm SC}^3 (\hat{\gamma}_d^{\rm RMHD})^4}\left(\frac{L}{\rho_\tau}\right)^2 \ll \left(\frac{L}{\rho_\tau}\right)^2, \qquad S_{\rm cr}^{\rm SC\to CL} \sim \frac{\hat{\tau}}{|-W_{-1}|}\left(\frac{L}{d_e}\right)^2 \ll \left(\frac{L}{d_e}\right)^2.$$
   For $\rho_\tau/L = 10^{-4}$, $\epsilon = 10^{-10}$, and $\hat{\tau} \in [0.1, 10]$, $S_{\rm cr}^{\rm RMHD\to SC}$ drops to $0.0033\times\text{--}0.194\times$ the static threshold $(L/\rho_\tau)^2 = 10^8$, causing solar-coronal sheets ($S_L = 10^{13}, L/\rho_\tau = 10^7$) that static theory classifies as resistive MHD to disrupt instead in the semi-collisional regime.

3. **Theorem 3 — 3D Oblique Guide-Field Gyrotropic-MHD Tearing: Exact Sturm–Liouville Outer Theorem & Spontaneous 3D Oblique Symmetry Breaking:**
   Generalizing both Kowal, Ferreira-Santos & Falceta-Gonçalves (June 2026; restricted to $b_g=0, \theta=0$) and Baalrud, Bhattacharjee & Huang (2012) / Shi, Velli & Pucci (2020) (restricted to isotropic MHD) to an arbitrary force-free guide-field sheet $\mathbf{B}_0(z) = \cos\phi_s\tanh(z/a)\hat{\mathbf{e}}_x + \sqrt{\sin^2\phi_s + \cos^2\phi_s\operatorname{sech}^2(z/a)}\hat{\mathbf{e}}_y$ ($b_g = \tan\phi_s$, $|\mathbf{B}_0| \equiv 1$), 3D oblique wavevector $\mathbf{k} = k(\cos\theta\,\hat{\mathbf{e}}_x + \sin\theta\,\hat{\mathbf{e}}_y)$ ($|\theta| < \arctan(1/b_g)$), and equilibrium pressure anisotropy $\Delta\beta_0 = \beta_\parallel - \beta_\perp$, we prove an **exact 1-line self-adjoint Sturm–Liouville outer theorem** for any unit force-free rotated pair $(F(z), G(z))$:
   $$\frac{d}{dz}\!\left[\frac{\mathcal{R}_0}{\mathcal{R}(z)}\left(F\delta B_z' - F'\delta B_z\right)\right] - k^2 F \delta B_z = 0, \qquad \mathcal{R}(z) = \mathcal{A} + (\bar{\beta} + \Delta\beta_0)G(z)^2,$$
   with $\mathcal{A} = 1 - \Delta\beta_0/2$, $\bar{\beta} = \frac{1}{2}[(\gamma_\parallel+\gamma_\perp-2)\beta_0 + (\gamma_\parallel-1)\Delta\beta_0]$, $\mathcal{R}_0 = \mathcal{A} + \bar{\beta} + \Delta\beta_0$, yielding exact asymmetric far-field decay rates $\lambda_\pm(\theta, b_g) = k\sqrt{1 - \kappa\cos^2(\phi_s \mp \theta)}$ where $\kappa \equiv (\bar{\beta} + \Delta\beta_0)/\mathcal{R}_0 = 1 - \mathcal{A}/\mathcal{R}_0$. Overturning the isotropic-MHD rule that $\theta = 0$ always grows fastest, we prove an **exact pitchfork bifurcation** at
   $$\kappa_c(b_g) = \frac{(1+b_g^2)\left[3(1+b_g^2) - \sqrt{1 + 2b_g^2 + 9b_g^4}\right]}{4(1 + 2b_g^2)},$$
   decreasing monotonically from $\kappa_c(0) = \frac{1}{2}$ (CGL $\beta_0 > \frac{2}{3}$ at $\Delta\beta_0 = 0$) through $\kappa_c(1) = 1 - \frac{1}{\sqrt{3}} = 0.422650$ to $\kappa_c(\infty) = \frac{1}{3}$ (CGL $\beta_0 > \frac{1}{3}$). Whenever $\kappa > \kappa_c(b_g)$, **3D oblique modes ($\theta_* \ne 0$) strictly overtake 2D parallel tearing ($\theta = 0$)**. At $b_g = 0$, the exact optimum is $\theta_* = \arccos(1/\sqrt{2\kappa}) \to 45^\circ$ with growth-rate enhancement $\gamma_{\max}(\theta_*)/\gamma_{\max}(0) = [4\kappa(1-\kappa)]^{-1/4}$ (verified directly by full 5-variable Chebyshev spectral PDEs to $0.28\%\text{--}1.90\%$). This **completely eliminates the 2D high-$\beta_0$ suppression** ($\gamma_{\max}(0) \propto \beta_0^{-1/4}$) of Kowal et al. (2026), restoring finite $\beta_0$-independent growth $\gamma_{\max}(45^\circ)\tau_a \to \frac{0.6235}{\sqrt{2}}S_a^{-1/2} = 0.4409\,S_a^{-1/2}$, softens firehose-approach scaling from $\mathcal{A}^{1/2}$ to $\mathcal{A}^{1/4}$, and thickens the 3D ideal-tearing onset aspect ratio by $(a/L)_c^{3\rm D} = [4\kappa(1-\kappa)]^{-1/6}(a/L)_c^{2\rm D}$.

4. **Theorem 4 — Normal-Field ($B_n$) Multiscale Inner-Balance Breakdown & Collisionless Magnetotail $B_z$-Hump + Ion-Anisotropy Variational Stability:**
   - **(4A) Fourier Gauge-Equivalence & Anisotropic/Two-Fluid Normal-Field Breakdown:** For a Harris sheet threaded by normal field $B_n = \xi B_0$, we prove $i k y + \xi\partial_y \xrightarrow{\mathcal{F}} -k e^{i\frac{\xi}{2k}q^2}\frac{d}{dq}e^{-i\frac{\xi}{2k}q^2}$ is gauge-equivalent to $\xi=0$ inside the linearized inner layer, pinpointing the inner-balance breakdown scale $\xi_{\rm crit} \sim k_{\max}\delta_{\max}^2$. Generalizing Kowal & Falceta-Gonçalves (Sept 2026, $\xi_{\rm crit} \sim S_a^{-3/4}$) to gyrotropic anisotropy $\mathcal{A} = 1 - \Delta\beta_0/2$, viscosity $\mathrm{Pr}_m$, and two-fluid scales gives:
     $$\xi_{\rm crit}^{\rm inv} \approx 1.08\,\mathcal{A}^{-1/4} S_a^{-3/4} \;(\mathrm{Pr}_m \ll 1), \qquad \xi_{\rm crit}^{\rm visc} \approx 1.31\,\mathcal{A}^{-3/8}\mathrm{Pr}_m^{3/8} S_a^{-3/4} \;(\mathrm{Pr}_m \gg 1),$$
     $$\xi_{\rm phase, in}^{\rm SC} \sim \left(\frac{\rho_\tau}{a}\right)^{1/3} S_a^{-2/3}, \qquad \xi_{\rm phase,\eta}^{\rm SC} \sim \left(\frac{\rho_\tau}{a}\right)^{-5/9} S_a^{-8/9}, \qquad \xi_{\rm phase}^{\rm CL} \sim \left(\frac{d_e}{a}\right)^2\left(\frac{\rho_\tau}{a}\right),$$
     showing that firehose-side anisotropy ($\mathcal{A} \to 0^+$) raises $\xi_{\rm crit}$ by weakening normal-field Alfvén tension.
   - **(4B) Collisionless Magnetotail Variational Stability ($B_z$-Hump + Ion Anisotropy $\Theta_i = T_{i\perp}/T_{i\parallel}$):** From the linearized Vlasov–Maxwell energy principle for unmagnetized bi-Maxwellian ions and magnetized adiabatic electrons, the $z$-eigenmode obeys a Pöschl–Teller well $U_0 = 2 + (L_z/d_{i0})^2(\Theta_i - 1)$ with index $\nu = \frac{1}{2}(\sqrt{1 + 4 U_0} - 1)$. For uniform $B_z$, exact bounce-averaging over curved field lines gives the cutoff $\mu_c = (k_x L_z B_0/B_z)_{\rm crit}$ solving $\mu_c^2 J_\nu(\mu_c)^2 = 4\nu^2 I_{2\nu}$, relaxing the WKB threshold by $+22.1\%$ at $\Theta_i=1$ ($\mu_c = 2.1979$ vs. $4\sqrt{2}/\pi = 1.8006$) and $+51.1\%$ at $L_z/d_i=2, \Theta_i=2$ ($\mu_c = 5.2359$ vs. $3.4641$). For a tailward $B_z(x) = B_{z0} f(x)$ hump ($f(x) = 1 + h\operatorname{sech}^2(x/L_h)$), substituting $\tilde{A}(x) = f(x)\psi(x)$ cancels $B_z(x)^2$ identically in the electron-compressibility term, yielding the exact 1D self-adjoint Sturm–Liouville functional
     $$W[\psi] = \int_{-X_{\max}}^{X_{\max}} \left\{(f^2 + \Gamma_0)(\psi')^2 - (f f'' + \nu^2 f^2)\psi^2\right\} dx, \qquad \Gamma_0 = \frac{J_\nu(0)^2}{4 I_{2\nu}}\left(\frac{B_0}{B_{z0}}\right)^2,$$
     proving $W_{\rm comp}[\tilde{A}\propto B_z] \equiv 0$, yielding exact finite-element critical hump amplitudes $h_{\rm crit}(\Theta_i, L_h/L_z)$ together with a closed-form quadratic Rayleigh–Ritz upper bound accurate within $0.2\%\text{--}3.0\%$, and demonstrating that modest perpendicular ion anisotropy $\Theta_i = 1.3\text{--}1.6$ lowers $h_{\rm crit}$ by $40\%\text{--}70\%$.

### Summary Regime Classification for Benchmark Plasma Systems

| System | Parameters $(S_L, L/\rho_\tau, L/d_e)$ | Static Ideal-Tearing Onset | Dynamical Disruption ($\hat{\tau}=1$) | Physical Onset Regime |
| :--- | :--- | :--- | :--- | :--- |
| MRX (Shi+ 2026, $B_g=0$) | $S=200$, $L/d_i=15$ | $d_i/\delta_{\rm SP} = 0.94$ | $S < S_c \sim 10^4$ | **Direct Hall/Kinetic** (Cassak–Shi) |
| FLARE (guide-field) | $10^5$, $10^2$, $6\times 10^3$ | $a_c/L = 2.72\times 10^{-2}$ (SC-IT) | $a_d/L = 4.78\times 10^{-3}$ ($a_d/\rho_\tau = 0.5$) | **Direct Kinetic** (dynamic shift) |
| Tokamak Sawtooth | $10^8$, $3\times 10^2$, $3\times 10^4$ | $a_c/L = 5.96\times 10^{-3}$ (SC-IT) | $a_d/L = 1.36\times 10^{-3}$ ($a_d/\rho_\tau = 0.4$) | **Direct Kinetic** ($d_e/d_\eta = 1.66$) |
| Solar Corona (Cassak+05) | $10^{13}$, $10^7$, $4\times 10^8$ | $a_c/L = 3.39\times 10^{-5}$ (RMHD-IT) | $a_d/L = 7.19\times 10^{-6}$ ($\rho_\tau/\delta_{\rm in} = 1.1$) | **Semi-Collisional Dynamic** (flipped!) |
| Solar Corona (strong $B_g$) | $10^{14}$, $10^6$, $10^8$ | $a_c/L = 3.99\times 10^{-5}$ (SC-IT) | $a_d/L = 1.00\times 10^{-5}$ ($\rho_\tau/\delta_{\rm in} = 19.1$) | **Semi-Collisional Dynamic** |
| Earth Magnetotail | $10^{16}$, $2\times 10^2$, $10^4$ | $a_c/L = 6.83\times 10^{-3}$ (CL-IT) | $a_d/L = 1.92\times 10^{-3}$ ($a_d/\rho_\tau = 0.4$) | **Direct Kinetic / Thm. 4B $B_z$-hump** |

---

## Claim

partial result

Specifically, within the stated governing equations (reduced two-fluid MHD, advection–growth dynamical tearing PDE, incompressible gyrotropic-MHD with CGL/double-isothermal closures, visco-resistive normal-field MHD, and linearized Vlasov–Maxwell energy principle for magnetized electrons and unmagnetized bi-Maxwellian ions), Theorems 1–4 provide mathematically rigorous, quantitatively verified multiscale onset criteria and closed-form regime boundaries covering guide-field high-$S_L$ semi-collisional/collisionless thinning sheets, 3D oblique pressure-anisotropic sheets, and 2D normal-field / $B_z$-hump collisionless magnetotail sheets.

This is a **partial result** (not a full solution of PC-000774) because the following genuinely nonlinear and kinetic aspects of reconnection onset remain open beyond these reduced analytical frameworks:
1. Full 3D nonlinear kinetic and particle-in-cell (PIC) dynamics of the post-disruption transition from secondary islands/oblique flux ropes to steady-state fast reconnection ($E' \sim 0.1$) and turbulent magnetic-field-line wandering.
2. Fully self-consistent agyrotropic off-diagonal Speiser-ion and electron pressure-tensor divergence ($\nabla\cdot\mathbf{P}_e$, $\partial_z P_{ixz}$) in non-Harris, bifurcated, or embedded magnetotail current sheets.
3. Nonlinear wave–particle anomalous drag and pre-onset heating by lower-hybrid drift waves (LHDWs) in asymmetric/low-$\beta_e$ kinetic sheets (as observed in the hybrid phase of Shi et al. 2026).
4. Fully self-consistent two-way coupling between macroscale 3D ideal-MHD instabilities (e.g., kink/torus eruption, magnetotail ballooning/interchange) and the microscale kinetic reconnection trigger.

---

## Which open part

Problem PC-000774 asks for the quantitative, regime-dependent multiscale onset criteria governing abrupt fast reconnection triggering in general 3D, guide-field, collisionless (normal-field $B_n$ and pressure anisotropy/agyrotropy), and high-$S_L$ (plasmoid- or ideal-MHD-unstable) current sheets beyond the antiparallel collisional-to-Hall thinning criterion of Cassak, Shay & Drake (2005) and Shi et al. (2026). As explicitly restated in Nakamura et al. (2025, *Space Sci. Rev.* 221, 17, Sec. 2.3), Ji et al. (2022, *Nat. Rev. Phys.* 4, 263), and Shi et al. (2026, *Phys. Rev. Lett.* 136, 085101), four concrete analytical gaps remained open in the published literature through 2026:

1. **Semi-collisional ideal-tearing onset and profile-independent regime boundaries (addressed by Theorem 1):**
   Bhat & Loureiro (2018, *ApJ* 868, 11) derived semi-collisional plasmoid growth rates strictly on a *static Sweet–Parker sheet* ($a/L = S_L^{-1/2}$), while Del Sarto et al. (2016) derived purely collisionless ($S_L^{-1}=0$) ideal tearing and Pucci et al. (2018) derived general-profile ($p$) resistive-MHD ideal tearing. No prior work unified all four regimes in a single exact Fourier-space layer ODE, derived the profile-generalized semi-collisional ideal-tearing onset aspect ratio $(a/L)_c^{\rm SC}(p)$, or proved that the crossover boundaries $S_L = (L/\rho_\tau)^2$ and $S_L = (L/d_e)^2$ are exact invariants of the current profile index $p$.
2. **Dynamical least-time disruption with outflow advection in semi-collisional and collisionless thinning sheets (addressed by Theorem 2):**
   Uzdensky & Loureiro (2016), Comisso et al. (2017), and Huang, Comisso & Bhattacharjee (2017, 2019) derived dynamical current-sheet disruption exclusively in resistive MHD ($m=3/2$). Extending the advection–growth PDE and least-time saturation principle to the semi-collisional ($m=2$) and collisionless ($m=3$) KAW regimes—and determining how finite thinning rate $\hat{\tau}$ and noise $\epsilon$ shift the RMHD $\to$ SC and SC $\to$ CL onset boundaries—remained open.
3. **3D oblique tearing and arbitrary guide field in pressure-anisotropic gyrotropic current sheets (addressed by Theorem 3):**
   Kowal, Ferreira-Santos & Falceta-Gonçalves (June 2026, `arXiv:2606.22535`) solved gyrotropic-MHD tearing only in 2D ($\theta=0$) with zero uniform guide field ($b_g=0$), finding strong high-$\beta_0$ suppression ($\gamma_{\max} \propto \beta_0^{-1/4}$). Conversely, Baalrud, Bhattacharjee & Huang (2012) and Shi, Velli & Pucci (2020) treated 3D oblique guide-field tearing only in isotropic MHD/Hall MHD, concluding that parallel ($\theta=0$) modes always dominate. Whether pressure anisotropy and gyrotropic compressibility overturn the parallel-mode dominance in 3D, and what exact onset threshold governs 3D oblique anisotropic tearing at general $b_g$, remained open.
4. **Normal-field ($B_n$) tearing breakdown across anisotropic/two-fluid regimes and quantitative $B_z$-hump + ion-anisotropy magnetotail thresholds (addressed by Theorem 4A–4B):**
   Kowal & Falceta-Gonçalves (Sept 2026, `arXiv:2610.00641`) obtained the normal-field inner-balance breakdown $\xi_{\rm crit} \sim S_a^{-3/4}$ strictly in isotropic resistive MHD. Meanwhile, Nakamura et al. (2025, Sec. 2.3.1) highlighted that quantitative stability thresholds combining magnetotail electron compressibility, curved-field-line bounce averaging, tailward $B_z(x)$ humps, and equilibrium ion pressure anisotropy ($\Theta_i = T_{i\perp}/T_{i\parallel}$) remained incomplete.

---

## Derivation

### 1. Proof of Theorem 1: Unified Two-Fluid Master Riccati ODE and Profile-Generalized Semi-Collisional Ideal Tearing

#### 1.1 Exact Linearized Reduced Two-Fluid System
Consider a 1D force-free or pressure-balanced guide-field current sheet of half-width $a$, reconnecting field $B_0 F(y/a)$ (with $F(y) = \tanh y$ for Harris; normalized to $a = 1$, Alfvén speed $v_{A0} = 1$, Alfvén time $\tau_a = a/v_{A0} = 1$), and strong guide field $B_g \gg B_0$. In the standard two-fluid reduced-MHD equations retaining resistivity $\eta = S_a^{-1}$, electron inertia $d_e$, and ion sound/thermal gyroradius $\rho_\tau = \sqrt{\rho_s^2 + \rho_i^2}$ (Del Sarto et al. 2016, `arXiv:1511.00035`, Eqs. 1–4; Bhat & Loureiro 2018, `arXiv:1804.05145`, Eqs. 2.1–2.2), linearizing perturbations $(\phi, \psi) \propto e^{\gamma t + i k x}$ yields the 4th-order coupled ODE system:
$$\gamma \nabla_\perp^2 \phi = i k \left(F \nabla_\perp^2 \psi - F'' \psi\right), \tag{1.1a}$$
$$\gamma \left(1 - d_e^2 \nabla_\perp^2\right)\psi = i k F \left(1 - \rho_\tau^2 \nabla_\perp^2\right)\phi + S_a^{-1}\nabla_\perp^2 \psi, \tag{1.1b}$$
where $\nabla_\perp^2 = d^2/dy^2 - k^2$ and lengths are normalized to $a$ (with $S_a = a v_{A0}/\eta$, $d_e \to d_e/a$, $\rho_\tau \to \rho_\tau/a$). With $\tilde{\phi} \equiv i \phi$ and parity $\tilde{\phi}(0)=0$, $\psi'(0)=0$, the full system (1.1) is a real generalized eigenvalue problem solved directly by Chebyshev spectral collocation in `verify.py`.

#### 1.2 Exact Fourier-Space Reduction to the Scale-Free Riccati Master ODE
Inside the singular inner layer $|y| \ll 1$, we have $F(y) \simeq y$, $F''(y) \simeq 0$, and $\nabla_\perp^2 \simeq d^2/dy^2$. Introducing the exact frequency-dependent effective flux-breaking scale
$$d_{\rm eff}^2(\gamma) \equiv d_e^2 + \frac{1}{\gamma S_a}, \tag{1.2}$$
Eq. (1.1b) becomes strictly algebraic in $\psi''$:
$$\left(1 - d_{\rm eff}^2 \frac{d^2}{dy^2}\right)\psi = \frac{i k}{\gamma} y \left(1 - \rho_\tau^2 \frac{d^2}{dy^2}\right)\phi. \tag{1.3}$$
Taking the Fourier transform $\hat{f}(q) = \int_{-\infty}^{\infty} f(y) e^{-i q y} dy$ (so $d/dy \mapsto i q$, $y \mapsto i d/dq$), Eqs. (1.1a) and (1.3) transform to:
$$-\gamma q^2 \hat{\phi} = -k \frac{d}{dq}\!\left(q^2 \hat{\psi}\right), \qquad \left(1 + d_{\rm eff}^2 q^2\right)\hat{\psi} = -\frac{k}{\gamma}\frac{d}{dq}\!\left[\left(1 + \rho_\tau^2 q^2\right)\hat{\phi}\right]. \tag{1.4}$$
Defining the single auxiliary variable $U(q) \equiv (1 + \rho_\tau^2 q^2)\hat{\phi}(q)$, Eq. (1.4) eliminates $\hat{\psi}$ exactly into one second-order ODE:
$$\frac{d}{dq}\!\left(\frac{q^2}{1 + d_{\rm eff}^2 q^2}\frac{dU}{dq}\right) = \left(\frac{\gamma}{k}\right)^2 \frac{q^2}{1 + \rho_\tau^2 q^2} U. \tag{1.5}$$
Setting $W(q) \equiv \frac{q^2}{1 + d_{\rm eff}^2 q^2}\frac{dU}{dq}$, the pair $(U, W)$ satisfies $U' = (1 + d_{\rm eff}^2 q^2)q^{-2} W$ and $W' = (\gamma/k)^2 q^2 (1 + \rho_\tau^2 q^2)^{-1} U$. Because even-$\psi$ tearing has outer asymptotic $\psi(y) \simeq \psi_0\left(1 + \frac{\Delta'}{2}|y|\right)$ as $|y| \to 0^+$, its Fourier transform satisfies $\hat{\psi}(q) \simeq 2\pi\psi_0\delta(q) - \Delta'\psi_0 q^{-2}$ as $q \to 0$, and Eq. (1.4) gives $U(q) \sim C_0\left(\frac{1}{q} + \frac{\pi}{\Delta'}\right)$ for $q \to 0^+$. Removing the $1/q$ pole via the exact logarithmic-derivative variable
$$Y(q) \equiv -\frac{1}{q} - \frac{U(q)}{W(q)}, \qquad \text{so that} \qquad \frac{U(q)}{W(q)} = -\frac{1 + q Y(q)}{q}, \tag{1.6}$$
yields by direct differentiation of $Y(q)$ the **exact, scale-free first-order Riccati master ODE**:
$$\frac{dY}{dq} = -d_{\rm eff}^2(\gamma) + \frac{(\gamma/k)^2 (1 + q Y)^2}{1 + \rho_\tau^2 q^2}, \qquad Y(0) = \frac{\pi}{\Delta'}. \tag{1.7}$$
For $q \to \infty$, requiring the decaying branch of Eq. (1.5) gives the exact WKB boundary condition:
$$Y_{\rm WKB}(q) = \frac{1}{q}\left[\frac{d_{\rm eff} k}{\gamma}\sqrt{1 + \rho_\tau^2 q^2} - 1\right]. \tag{1.8}$$
**All 8 asymptotic regimes follow immediately from Eq. (1.7) without re-deriving separate layer equations:**
- *MHD limit ($\rho_\tau q \ll 1$):* Rescaling $q = (k/\gamma d_{\rm eff})^{1/2} \xi$ reduces Eq. (1.5) to $(1 + \lambda_0 \xi^2)^{-1}\xi^2 U'$ with $\lambda_0 = (k d_{\rm eff}^3/\gamma)^{1/2}$.
  - Small-$\Delta'$ ($\lambda_0 \ll 1$, constant-$\psi$): $U'' + \frac{2}{\xi}U' - U = 0$ matched across $\xi \sim \lambda_0^{-1/2}$ via $\int_0^\infty (1+s^4)^{-1}ds$ gives $\frac{\pi}{\Delta'} = \frac{\pi\Gamma(3/4)}{2\Gamma(1/4)} \left(\frac{\gamma}{k}\right)^{1/2} d_{\rm eff}^{3/2}$, i.e.,
    $$\gamma_{\rm RMHD,s} = \left[\frac{\Gamma(1/4)}{2\pi\Gamma(3/4)}\right]^{4/5} (\Delta')^{4/5} k^{2/5} S_a^{-3/5} \;(C_{\rm FKR} = 0.547437), \qquad \gamma_{\rm inert,s} = \left[\frac{\Gamma(1/4)}{2\pi\Gamma(3/4)}\right]^2 k (\Delta')^2 d_e^3 \;(C_{\rm inert,s} = 0.221735). \tag{1.9a}$$
  - Large-$\Delta'$ ($\lambda_0 \gg 1$): setting $Y(0) = 0$ in Eq. (1.7) with $\rho_\tau=0$ gives $\gamma/k = d_{\rm eff}$ identically:
    $$\gamma_{\rm RMHD,l} = k^{2/3} S_a^{-1/3}, \qquad \gamma_{\rm inert,l} = k d_e. \tag{1.9b}$$
- *KAW two-fluid limit ($\rho_\tau q \gg 1$):*
  - Small-$\Delta'$ ($d_{\rm eff} q \ll 1$): Eq. (1.7) becomes $dY/dq = -d_{\rm eff}^2 + (\gamma/k\rho_\tau)^2 Y^2$ on $q \gg \rho_\tau^{-1}$ with constant-$\psi$ matching $Y \to \pi/\Delta'$, yielding the exact condition $\gamma/(k\rho_\tau) \cdot (\pi/\Delta') = d_{\rm eff}$, i.e., **the exact KAW small-$\Delta'$ hybrid cubic**:
    $$\gamma^3 - \gamma_{\rm CL,s}^2 \gamma - \gamma_{\rm SC,s}^3 = 0, \qquad \gamma_{\rm SC,s} = \left(\frac{1}{\pi}\right)^{2/3} (k \Delta' \rho_\tau)^{2/3} S_a^{-1/3}, \qquad \gamma_{\rm CL,s} = \frac{1}{\pi} k \Delta' d_e \rho_\tau. \tag{1.9c}$$
  - Large-$\Delta'$ ($Y(0) = 0$, $d_{\rm eff} q \gg 1$): the transition from $q \ll \rho_\tau^{-1}$ ($Y \simeq -d_{\rm eff}^2 q$) to $q \gg \rho_\tau^{-1}$ ($dY/dq = -d_{\rm eff}^2 + (\gamma/k\rho_\tau)^2 Y^2$) matches onto the decaying fixed point $Y_\infty = k \rho_\tau d_{\rm eff}/\gamma$ via the exact integral $\int_0^\infty \frac{dY}{1 - Y^2/Y_\infty^2} \implies \gamma/(k\rho_\tau) = (2/\pi)^{1/3} (d_{\rm eff}/\rho_\tau)^{1/3}$, giving:
    $$\gamma_{\rm SC,l} = \left(\frac{2}{\pi}\right)^{2/7} k^{6/7} \rho_\tau^{4/7} S_a^{-1/7} \;(0.878953), \qquad \gamma_{\rm CL,l} = \left(\frac{2}{\pi}\right)^{1/3} k d_e^{1/3} \rho_\tau^{2/3} \;(0.860254). \tag{1.9d}$$

#### 1.3 Profile-Generalized Semi-Collisional & Collisionless Ideal Tearing and Universal Boundaries
Let a general equilibrium current sheet have small-$k$ matching $\Delta' a \simeq C_p (ka)^{-p}$ ($p > 0$; $p=1, C_1=2$ for Harris; $p=2, C_2=2$ for sinusoidal/double-peaked sheets as in Pucci et al. 2018). Equating small- and large-$\Delta'$ branches in Eqs. (1.9a)–(1.9d) gives the fastest mode in sheet-normalized units ($a = 1$, $S_a = (a/L)S_L$, $\hat{\rho}_\tau = \rho_\tau/L$, $\hat{d}_e = d_e/L$):
- **Resistive MHD:** $(ka)_{\max} \sim S_a^{-\frac{1}{3p+1}}$, $\gamma_{\max}\tau_a \sim S_a^{-\frac{p+1}{3p+1}}$, so $\gamma_{\max}\tau_L = (L/a)\gamma_{\max}\tau_a = 1$ yields $(a/L)_c^{\rm RMHD}(p) \sim S_L^{-\frac{p+1}{2(2p+1)}}$ (Pucci et al. 2018).
- **Semi-Collisional KAW (NEW):** Equating $\gamma_{\rm SC,s} \sim (ka)^{\frac{2(1-p)}{3}} (\rho_\tau/a)^{2/3} S_a^{-1/3}$ and $\gamma_{\rm SC,l} \sim (ka)^{6/7}(\rho_\tau/a)^{4/7} S_a^{-1/7}$ gives
  $$(ka)_{\max}^{\rm SC} \sim \left(\frac{\rho_\tau}{a}\right)^{\frac{1}{7p+2}} S_a^{-\frac{2}{7p+2}}, \qquad \gamma_{\max}^{\rm SC}\tau_a \sim \left(\frac{\rho_\tau}{a}\right)^{\frac{2(2p+1)}{7p+2}} S_a^{-\frac{p+2}{7p+2}}. \tag{1.10}$$
  Converting to global Alfvén units $\tau_L = (L/a)\tau_a$ with $\rho_\tau/a = (\rho_\tau/L)(a/L)^{-1}$ and $S_a = (a/L)S_L$:
  $$\gamma_{\max}^{\rm SC}\tau_L \sim \left(\frac{a}{L}\right)^{-\frac{6(2p+1)}{7p+2}} \left(\frac{\rho_\tau}{L}\right)^{\frac{2(2p+1)}{7p+2}} S_L^{-\frac{p+2}{7p+2}} = 1 \implies \left(\frac{a}{L}\right)_c^{\rm SC}(p) = C_{\rm SC}(p)\left(\frac{\rho_\tau}{L}\right)^{\mathbf{1/3}} S_L^{-\frac{p+2}{6(2p+1)}}. \tag{1.11}$$
  The factor $(2p+1)/(7p+2)$ cancels identically in the $\rho_\tau/L$ exponent, fixing it at **exactly $1/3$ for every $p > 0$**. For Harris ($p=1$, $C_1=2$), $\gamma_{\rm SC,s}\tau_a = (2/\pi)^{2/3}(\rho_\tau/a)^{2/3}S_a^{-1/3}$ is flat in $k$ up to $(ka)_{\max} \sim (\rho_\tau/a)^{1/9}S_a^{-2/9}$, giving the exact peak $\gamma_{\max}^{\rm SC}\tau_L = (2/\pi)^{2/3}(L/a)^2(\rho_\tau/L)^{2/3}S_L^{-1/3}$ and exact prefactor $C_{\rm SC}(1) = (2/\pi)^{1/3} = 0.860254$. For $p=2$, $(a/L)_c^{\rm SC}(2) \propto (\rho_\tau/L)^{1/3}S_L^{-2/15}$.
- **Collisionless KAW (general $p$):** Equating $\gamma_{\rm CL,s} \sim (ka)^{1-p}(d_e/a)(\rho_\tau/a)$ and $\gamma_{\rm CL,l} \sim (ka)(d_e/a)^{1/3}(\rho_\tau/a)^{2/3}$ yields $(ka)_{\max}^{\rm CL} \sim (d_e/a)^{\frac{2}{3p}}(\rho_\tau/a)^{\frac{1}{3p}}$ and
  $$\gamma_{\max}^{\rm CL}\tau_L \sim \left(\frac{a}{L}\right)^{-\frac{2p+1}{p}}\left(\frac{\rho_\tau}{L}\right)^{\frac{2p+1}{3p}}\left(\frac{d_e}{L}\right)^{\frac{p+2}{3p}} = 1 \implies \left(\frac{a}{L}\right)_c^{\rm CL}(p) = C_{\rm CL}(p)\left(\frac{\rho_\tau}{L}\right)^{\mathbf{1/3}}\left(\frac{d_e}{L}\right)^{\frac{p+2}{3(2p+1)}}, \tag{1.12}$$
  with $C_{\rm CL}(1) = (2/\pi)^{1/3}$ (generalizing Del Sarto et al. 2016 to arbitrary $p$).
- **Exact Profile-Independence of Both Regime Boundaries:**
  Equating $(a/L)_c^{\rm RMHD}(p) = (a/L)_c^{\rm SC}(p)$ yields $S_L^{\frac{p+2 - 3(p+1)}{6(2p+1)}} = S_L^{-\frac{1}{6}} = (\rho_\tau/L)^{1/3} \iff S_L = (L/\rho_\tau)^2$ identically for all $p > 0$. Equating $(a/L)_c^{\rm SC}(p) = (a/L)_c^{\rm CL}(p)$ yields $S_L^{-\frac{p+2}{6(2p+1)}} = (d_e/L)^{\frac{p+2}{3(2p+1)}} \iff S_L = (L/d_e)^2$ identically for all $p > 0$. Finally, direct kinetic collapse ($a_c \le \rho_\tau$) occurs when $L/\rho_\tau \le S_L^{\frac{p+2}{4(2p+1)}}$ (SC band) or $L/\rho_\tau \le (\rho_\tau/d_e)^{\frac{p+2}{3p}}$ (CL band). $\blacksquare$

---

### 2. Proof of Theorem 2: Closed-Form Lambert-$W_{-1}$ Dynamical Least-Time Disruption Theory with Outflow Advection

Consider a thinning Harris current sheet of global half-length $L=1$ and evolving half-width $\hat{a}(\hat{t}) = \hat{a}_0 e^{-\hat{t}/\hat{\tau}}$ (normalized to $\tau_L = L/v_{A0}$), with background Alfvénic outflow $v_x = x$ stretching tearing wavenumbers as $\hat{k}(\hat{t}) = \hat{k}_0 e^{-\hat{t}}$ (Comisso et al. 2017; Huang, Comisso & Bhattacharjee 2019, `arXiv:1909.02970`, Eq. 2.1). The flux-perturbation amplitude $f(\hat{k}, \hat{t}) \equiv |\hat{\psi}|$ obeys the advection–growth PDE
$$\frac{\partial f}{\partial \hat{t}} - \hat{k}\frac{\partial f}{\partial \hat{k}} = \left[\hat{\gamma}(\hat{k}, \hat{a}(\hat{t})) - \frac{1}{2}\right] f, \tag{2.1}$$
where the $-1/2$ term accounts for 1D outflow dilution of the spectral amplitude (Huang et al. 2019). Along characteristics $\hat{k}(s) = \hat{k}_d e^s$ and $\hat{a}(s) = \hat{a}_d e^{s/\hat{\tau}}$ (with $s \equiv \hat{t}_d - \hat{t} \ge 0$ measuring time backward from disruption $\hat{t}_d$), integrating Eq. (2.1) from the marginal turn-on time $s = s_0$ (where $\hat{\gamma}(s_0) = \frac{1}{2}$ and $f(s_0) = \epsilon$) yields:
$$\ln\!\left(\frac{f_d}{\epsilon}\right) = \int_0^{s_0} \left[\hat{\gamma}(\hat{k}_d e^s, \hat{a}_d e^{s/\hat{\tau}}) - \frac{1}{2}\right] ds. \tag{2.2}$$

#### 2.1 Exact Cancellation of $\hat{k}_d$ in the Two-Fluid Nonlinear Disruption Condition
In all three regimes (RMHD, SC, CL), the unified inner-layer width from Eq. (1.5) (balancing $q^2/(d_{\rm eff}^2 q^2)$ against $(\gamma/k)^2 q^2/(1+\rho_\tau^2 q^2)$ at the flux-breaking scale $\delta_{\rm in} = q_{\rm in}^{-1}$) satisfies:
$$\hat{\delta}_{\rm in} = \sqrt{\frac{\hat{a}\hat{\gamma}}{\hat{k}}\,\hat{d}_{\rm eff}(\hat{\gamma})}, \qquad \hat{d}_{\rm eff}(\hat{\gamma}) \equiv \sqrt{\hat{d}_e^2 + \frac{1}{\hat{\gamma} S_L}}. \tag{2.3}$$
Indeed, substituting the fastest-mode relations gives $\hat{\delta}_{\rm in}^{\rm RMHD} = \hat{a} S_a^{-1/4} = \hat{a}^{3/4} S_L^{-1/4}$ (recovering $S_L^{-5/8}$ on a Sweet–Parker sheet $\hat{a}=S_L^{-1/2}$), $\hat{\delta}_{\rm in}^{\rm SC} = \hat{a}(\rho_\tau/a)^{1/9} S_a^{-2/9} = \hat{a}^{2/3}\hat{\rho}_\tau^{1/9} S_L^{-2/9}$ (recovering Bhat & Loureiro 2018's $\hat{\rho}_\tau^{1/9} S_L^{-5/9}$ on $\hat{a} = S_L^{-1/2}$), and $\hat{\delta}_{\rm in}^{\rm CL} = \hat{d}_e^{2/3}\hat{\rho}_\tau^{1/3}$ identically. Setting the magnetic island half-width $w = 2\sqrt{\hat{a}_d f_d/\hat{k}_d}$ equal to $\hat{\delta}_{\rm in}$ at disruption yields:
$$4\frac{\hat{a}_d f_d}{\hat{k}_d} = \frac{\hat{a}_d \hat{\gamma}_d}{\hat{k}_d}\hat{d}_{\rm eff}(\hat{\gamma}_d) \implies f_d = \frac{1}{4}\hat{\gamma}_d \hat{d}_{\rm eff}(\hat{\gamma}_d) = \frac{1}{4} D_0 \hat{\gamma}_d^r, \tag{2.4}$$
where **both $\hat{a}_d$ and $\hat{k}_d$ cancel identically**, leaving $(r, D_0) = (\frac{1}{2}, S_L^{-1/2})$ in both RMHD and SC, and $(r, D_0) = (1, \hat{d}_e)$ in CL!

#### 2.2 Closed-Form Lambert-$W_{-1}$ Solution and Dynamical Boundary Shift
For the dominant mode tracking the peak growth rate $\hat{\gamma}_{\max}(\hat{a}) = C_g P \hat{a}^{-m}$ along the exponential collapse $\hat{a}(s) = \hat{a}_d e^{s/\hat{\tau}}$, we have $\hat{\gamma}(s) = X e^{-m s/\hat{\tau}}$ with $X \equiv \hat{\gamma}_d = C_g P \hat{a}_d^{-m}$ and $(m, C_g, P)$ given by:
- **RMHD:** $m = \frac{3}{2}$, $C_g = 0.6235$, $P = S_L^{-1/2}$;
- **Semi-Collisional (SC):** $m = 2$, $C_g = (2/\pi)^{2/3} = 0.74004$, $P = S_L^{-1/3}\hat{\rho}_\tau^{2/3}$;
- **Collisionless (CL):** $m = 3$, $C_g = 2/\pi = 0.63662$, $P = \hat{d}_e\hat{\rho}_\tau$.

The exact integral in Eq. (2.2) from $s = 0$ to $s_0 = \frac{\hat{\tau}}{m}\ln(2X)$ evaluates in closed form:
$$\int_0^{s_0} \left(X e^{-m s/\hat{\tau}} - \frac{1}{2}\right) ds = \frac{\hat{\tau}}{m}\left[X - \frac{1}{2} - \frac{1}{2}\ln(2X)\right]. \tag{2.5}$$
Equating Eq. (2.5) to $\ln(f_d/\epsilon) = \ln(D_0/(4\epsilon)) + r\ln X$ from Eq. (2.4) yields the transcendental equation
$$\frac{\hat{\tau}}{m} X - \beta\ln X = \Lambda_0, \qquad \beta \equiv \frac{\hat{\tau}}{2m} + r, \qquad \Lambda_0 \equiv \frac{\hat{\tau}}{2m}(1 + \ln 2) + \ln\!\left(\frac{D_0}{4\epsilon}\right). \tag{2.6}$$
Dividing by $-\beta$ and exponentiating gives $-\frac{\hat{\tau}}{m\beta} X \exp\!\left(-\frac{\hat{\tau}}{m\beta} X\right) = -\frac{\hat{\tau}}{m\beta} e^{-\Lambda_0/\beta}$, whose physical ($X > \frac{1}{2}$) root is the exact lower Lambert-$W$ branch:
$$X \equiv \hat{\gamma}_d = -\frac{m\beta}{\hat{\tau}} W_{-1}\!\left(-\frac{\hat{\tau}}{m\beta} e^{-\Lambda_0/\beta}\right), \qquad \hat{a}_d = \left(\frac{C_g P}{X}\right)^{1/m}. \tag{2.7}$$
Immediately from Eq. (2.7), the thinning-rate dependence changes sharply across regimes:
$$\hat{a}_d^{\rm RMHD} \propto \hat{\tau}^{2/3} S_L^{-1/3} (-W_{-1})^{-2/3}, \qquad \hat{a}_d^{\rm SC} \propto \hat{\tau}^{1/2} S_L^{-1/6} \hat{\rho}_\tau^{1/3} (-W_{-1})^{-1/2}, \qquad \hat{a}_d^{\rm CL} \propto \hat{\tau}^{1/3} (\hat{d}_e\hat{\rho}_\tau)^{1/3} (-W_{-1})^{-1/3}. \tag{2.8}$$
Equating $\hat{a}_d^{\rm RMHD} = \hat{a}_d^{\rm SC}$ gives the **dynamical RMHD $\to$ SC crossover Lundquist number**:
$$\left(\frac{C_{\rm RMHD} S_L^{-1/2}}{\hat{\gamma}_d^{\rm RMHD}}\right)^{2/3} = \left(\frac{C_{\rm SC} S_L^{-1/3}\hat{\rho}_\tau^{2/3}}{\hat{\gamma}_d^{\rm SC}}\right)^{1/2} \implies S_{\rm cr}^{\rm RMHD\to SC} = \frac{C_{\rm RMHD}^4 (\hat{\gamma}_d^{\rm SC})^3}{C_{\rm SC}^3 (\hat{\gamma}_d^{\rm RMHD})^4}\left(\frac{L}{\rho_\tau}\right)^2 \sim \frac{\hat{\tau}}{|-W_{-1}|}\left(\frac{L}{\rho_\tau}\right)^2. \tag{2.9}$$
Similarly, equating $\hat{a}_d^{\rm SC} = \hat{a}_d^{\rm CL}$ yields $S_{\rm cr}^{\rm SC\to CL} = \frac{C_{\rm SC}^3 (\hat{\gamma}_d^{\rm CL})^2}{C_{\rm CL}^2 (\hat{\gamma}_d^{\rm SC})^3}\left(\frac{L}{d_e}\right)^2 \sim \frac{\hat{\tau}}{|-W_{-1}|}\left(\frac{L}{d_e}\right)^2$. Because dynamical thinning overshoots $\hat{\gamma} = 1$ to $\hat{\gamma}_d \gg 1$ before islands saturate ($\hat{\gamma}_d \sim |-W_{-1}|/\hat{\tau} \gg 1$), the sheet thins deeper prior to disruption, shrinking $\delta_{\rm in}$ below $\rho_\tau$ (and $d_\eta$ below $d_e$) at far lower $S_L$ than predicted by static ideal-tearing theory. $\blacksquare$

---

### 3. Proof of Theorem 3: 3D Oblique Guide-Field Gyrotropic-MHD Tearing & Spontaneous Oblique Symmetry Breaking

#### 3.1 Exact 5-Variable Linearized System for General 3D Oblique Force-Free Equilibrium
Consider an arbitrary 1D force-free equilibrium with uniform guide-field ratio $b_g = \tan\phi_s \ge 0$ and constant field magnitude $|\mathbf{B}_0(z)| \equiv 1$:
$$\mathbf{B}_0(z) = \cos\phi_s \tanh z\,\hat{\mathbf{e}}_x + \sqrt{\sin^2\phi_s + \cos^2\phi_s \operatorname{sech}^2 z}\,\hat{\mathbf{e}}_y, \tag{3.1}$$
where lengths are normalized to $a=1$, density $\rho_0 = 1$, and equilibrium pressures are $p_{\parallel 0}, p_{\perp 0}$ with $\beta_0 = p_{\perp 0}/(B_0^2/2)$ and anisotropy $\Delta\beta_0 = \beta_\parallel - \beta_\perp = 2(p_{\parallel 0} - p_{\perp 0})/B_0^2$ (firehose stability requires $\mathcal{A} \equiv 1 - \Delta\beta_0/2 > 0$). For a 3D oblique perturbation with wavevector $\mathbf{k} = k(\cos\theta\,\hat{\mathbf{e}}_x + \sin\theta\,\hat{\mathbf{e}}_y)$, rotate to coordinates $(\tilde{x}, \tilde{y}, z)$ with $\hat{\mathbf{e}}_{\tilde{x}} \parallel \mathbf{k}$ and $\hat{\mathbf{e}}_{\tilde{y}} = \hat{\mathbf{e}}_z \times \hat{\mathbf{e}}_{\tilde{x}}$, defining the rotated unit equilibrium components
$$F(z) \equiv \hat{\mathbf{e}}_{\tilde{x}}\cdot\mathbf{B}_0 = \cos\theta\,B_{0x} + \sin\theta\,B_{0y}, \qquad G(z) \equiv \hat{\mathbf{e}}_{\tilde{y}}\cdot\mathbf{B}_0 = -\sin\theta\,B_{0x} + \cos\theta\,B_{0y}, \qquad F^2 + G^2 \equiv 1. \tag{3.2}$$
A resonant surface $F(z_s) = 0$ exists iff $|\theta| < \frac{\pi}{2} - \phi_s = \arctan(1/b_g)$, located at
$$\tanh z_s = -\sin\theta\sqrt{1+b_g^2}, \qquad F'(z_s) = \frac{\cos^2\phi_s - \sin^2\theta}{\cos\phi_s\cos\theta}, \qquad G(z_s) = +1. \tag{3.3}$$
In incompressible nonideal gyrotropic MHD (Kowal, Ferreira-Santos & Falceta-Gonçalves 2026, `arXiv:2606.22535`, Eqs. 1–7) with general polytropic exponents $(\gamma_\parallel, \gamma_\perp)$ (CGL: $(3, 2)$; double-isothermal: $(1, 1)$), the linearized total pressure tensor perturbation is $\delta\mathbf{P} = \delta p_\perp \mathbf{I} + \delta\Delta p\,\hat{\mathbf{b}}_0\hat{\mathbf{b}}_0 + \Delta p_0(\delta\hat{\mathbf{b}}\hat{\mathbf{b}}_0 + \hat{\mathbf{b}}_0\delta\hat{\mathbf{b}})$ with
$$\frac{\partial\,\delta\Delta p}{\partial t} = \bar{\beta}\,\hat{\mathbf{b}}_0\cdot(\hat{\mathbf{b}}_0\cdot\nabla\delta\mathbf{v}), \qquad \bar{\beta} \equiv \frac{1}{2}\left[(\gamma_\parallel + \gamma_\perp - 2)\beta_0 + (\gamma_\parallel - 1)\Delta\beta_0\right], \tag{3.4}$$
where $\delta\mathbf{v} = (i k^{-1} v_z', v_{\tilde{y}}, v_z)$ and $\delta\mathbf{B} = (i k^{-1} b_z', b_{\tilde{y}}, b_z)$ satisfy $\nabla\cdot\delta\mathbf{v} = \nabla\cdot\delta\mathbf{B} = 0$. Eliminating $\delta p_\perp$ via the $\tilde{y}$-momentum and $z$-curl (vorticity) equations, using $F F' + G G' = 0$ and $\delta\hat{\mathbf{b}} = \delta\mathbf{B} - (\hat{\mathbf{b}}_0\cdot\delta\mathbf{B})\hat{\mathbf{b}}_0$, produces the exact 5-variable linearized system for $(v_{\tilde{y}}, v_z, b_{\tilde{y}}, b_z, \delta\Delta p)$ (using real variables $\tilde{v}_z = i v_z$, $\tilde{b}_{\tilde{y}} = i b_{\tilde{y}}$, $\tilde{p} = i\,\delta\Delta p$):
$$\gamma v_{\tilde{y}} = -k F\left[1 - \tfrac{\Delta\beta_0}{2}(1 - 2G^2)\right]\tilde{b}_{\tilde{y}} + \left(\mathcal{A} G' - \Delta\beta_0 F^2 G \partial_z\right)b_z + k F G \tilde{p}, \tag{3.5a}$$
$$\gamma \nabla_\perp^2 \tilde{v}_z = \Delta\beta_0 k^2 \partial_z(F^2 G \tilde{b}_{\tilde{y}}) + \mathcal{A} k(F\nabla_\perp^2 b_z - F'' b_z) + \Delta\beta_0 k \partial_z(F^3 b_z') - k^2 \partial_z(F^2 \tilde{p}), \tag{3.5b}$$
$$\gamma \tilde{b}_{\tilde{y}} = k F v_{\tilde{y}} - G' \tilde{v}_z + S_a^{-1}\nabla_\perp^2 \tilde{b}_{\tilde{y}}, \qquad \gamma b_z = -k F \tilde{v}_z + S_a^{-1}\nabla_\perp^2 b_z, \tag{3.5c}$$
$$\gamma \tilde{p} = \bar{\beta}\left(-k F G v_{\tilde{y}} + F^2 \tilde{v}_z'\right). \tag{3.5d}$$

#### 3.2 Exact 1-Line Self-Adjoint Sturm–Liouville Outer Theorem
In the ideal, marginal outer region ($\gamma \to 0, S_a^{-1} \to 0$), Eq. (3.5c) gives $\tilde{v}_z = -\frac{\gamma}{k F} b_z$ and $k F v_{\tilde{y}} = \gamma \tilde{b}_{\tilde{y}} + G' \tilde{v}_z = \gamma\tilde{b}_{\tilde{y}} - \frac{\gamma G'}{k F} b_z$. Substituting these into Eq. (3.5d) and using the exact force-free identity $G G' = -F F'$ cancels the $F' b_z$ terms identically:
$$\tilde{p} = -\bar{\beta} G \tilde{b}_{\tilde{y}} + \frac{\bar{\beta}}{k}\left[\frac{G G'}{F} b_z - F^2\left(\frac{b_z}{F}\right)'\right] = -\bar{\beta} G \tilde{b}_{\tilde{y}} + \frac{\bar{\beta}}{k}\left[-F' b_z - F b_z' + F' b_z\right] = -\bar{\beta} G \tilde{b}_{\tilde{y}} - \frac{\bar{\beta}}{k} F b_z'. \tag{3.6}$$
Substituting Eq. (3.6) into the marginal $\tilde{y}$-momentum Eq. (3.5a) ($\gamma v_{\tilde{y}} = 0$) and dividing by $k F$ yields:
$$\left[\mathcal{A} + (\bar{\beta} + \Delta\beta_0)G^2\right]\tilde{b}_{\tilde{y}} = \frac{\mathcal{A} G'}{k F} b_z - \frac{\bar{\beta} + \Delta\beta_0}{k} F G b_z'. \tag{3.7}$$
Defining the local gyrotropic stiffness $\mathcal{R}(z) \equiv \mathcal{A} + (\bar{\beta} + \Delta\beta_0)G(z)^2$ and its resonant-surface value $\mathcal{R}_0 \equiv \mathcal{R}(z_s) = \mathcal{A} + \bar{\beta} + \Delta\beta_0$ (since $G(z_s)^2 = 1$), solving Eq. (3.7) for $\tilde{b}_{\tilde{y}}$, forming $\Delta\beta_0 G \tilde{b}_{\tilde{y}} - \tilde{p} = (\bar{\beta}+\Delta\beta_0)G\tilde{b}_{\tilde{y}} + \frac{\bar{\beta}}{k}F b_z'$, and substituting into the marginal vorticity Eq. (3.5b) ($\gamma\nabla_\perp^2 \tilde{v}_z = 0$) collapses all four anisotropic terms identically (using $G G' = -F F'$ and $\mathcal{R} - (\bar{\beta}+\Delta\beta_0)G^2 = \mathcal{A}$) into one **exact self-adjoint Sturm–Liouville equation**:
$$\frac{d}{dz}\!\left[\frac{\mathcal{R}_0}{\mathcal{R}(z)}\left(F b_z' - F' b_z\right)\right] - k^2 F b_z = 0. \tag{3.8}$$
Equation (3.8) holds for *any* 1D unit-magnitude force-free field $(F(z), G(z))$ at arbitrary guide field $b_g$, obliquity $\theta$, plasma $\beta_0$, and anisotropy $\Delta\beta_0$.

#### 3.3 Exact Asymmetric Far-Field Decay, Small-$k$ $\Delta'$, and Pitchfork Bifurcation $\kappa_c(b_g)$
As $z \to \pm\infty$, $F(z) \to F_\pm = \pm\cos(\phi_s \mp \theta)$, $G(z) \to G_\pm = \sin(\phi_s \mp \theta)$ (with $\phi_s = \arctan b_g$), and $F' \to 0$. Equation (3.8) reduces to $b_z'' = \lambda_\pm^2 b_z$ with **exact asymmetric far-field decay rates**:
$$\lambda_\pm(\theta, b_g) = k\sqrt{\frac{\mathcal{R}_\pm}{\mathcal{R}_0}} = k\sqrt{1 - \kappa\cos^2(\phi_s \mp \theta)}, \qquad \kappa \equiv \frac{\bar{\beta} + \Delta\beta_0}{\mathcal{R}_0} = 1 - \frac{\mathcal{A}}{\mathcal{R}_0} \in [0, 1). \tag{3.9}$$
To obtain $\Delta'$ at small $k \ll 1$, define $W(z) \equiv \frac{\mathcal{R}_0}{\mathcal{R}(z)}(F b_z' - F' b_z)$, so that $W' = k^2 F b_z$ and $(b_z/F)' = \frac{\mathcal{R}}{\mathcal{R}_0 F^2} W$. Across the $O(1)$ current sheet around $z_s$, $W(z)$ is constant to $O(k^2)$ with value $W(z_s^\pm) = -F'(z_s) b_s$ (where $b_s \equiv b_z(z_s)$). Matching onto the decaying far-field solutions $b_z(z) \simeq C_\pm e^{-\lambda_\pm |z - z_s|}$ ($W \simeq \mp\frac{\mathcal{R}_0}{\mathcal{R}_\pm} F_\pm \lambda_\pm C_\pm$) fixes $C_\pm = \pm\frac{F'(z_s)\sqrt{\mathcal{R}_\pm/\mathcal{R}_0}}{k F_\pm} b_s$. Integrating $(b_z/F)' = \frac{\mathcal{R}}{\mathcal{R}_0 F^2} W(z_s^\pm)$ inward from the overlap zone $1 \ll |z - z_s| \ll \lambda_\pm^{-1}$ (where $b_z/F \simeq C_\pm/F_\pm$) to $z \to z_s^\pm$ yields $b_z(z) = b_s + \frac{C_\pm F'(z_s)}{F_\pm}(z - z_s) + O(z - z_s)$, and subtracting the two sides gives the exact leading small-$k$ matching parameter:
$$\Delta'(k, \theta, b_g) = \left[\frac{b_z'}{b_z}\right]_{z_s^-}^{z_s^+} = \frac{F'(z_s)^2}{k}\left[\frac{\sqrt{\mathcal{R}_+/\mathcal{R}_0}}{F_+^2} + \frac{\sqrt{\mathcal{R}_-/\mathcal{R}_0}}{F_-^2}\right] + O(1) = \frac{F'(z_s)^2}{k}\left[\frac{\sqrt{1-\kappa\cos^2(\phi_s-\theta)}}{\cos^2(\phi_s-\theta)} + \frac{\sqrt{1-\kappa\cos^2(\phi_s+\theta)}}{\cos^2(\phi_s+\theta)}\right] + O(1). \tag{3.10}$$
Near the resonant layer $z \to z_s$, $F \simeq F'(z_s)(z-z_s)$ and $G(z_s) = 1$, so the inner layer obeys standard resistive-MHD FKR/Coppi dynamics with effective Alfvén speed $\sqrt{\mathcal{A}} F'(z_s)$ (since $\mathcal{A}$ multiplies $k F \nabla_\perp^2 b_z$ in Eq. 3.5b, while $G \to 1$ suppresses the $\Delta\beta_0 F^2$ and $\bar{\beta} F^2$ inner terms to higher order). Matching inner Coppi/FKR branches onto $\Delta' \simeq D_0(\theta, b_g, \kappa)/k$ yields the peak tearing growth rate:
$$\gamma_{\max}(\theta, b_g, \kappa)\tau_a = 0.6235\,\mathcal{A}^{1/4} S_a^{-1/2} \left[\frac{F'(z_s)\,D_0(\theta, b_g, \kappa)}{2}\right]^{1/2} = 0.6235\,\mathcal{A}^{1/4} S_a^{-1/2}\,M(\theta; b_g, \kappa)^{1/2}, \tag{3.11}$$
where the exact angular profile factor is
$$M(\theta; b_g, \kappa) \equiv \frac{F'(z_s)^3}{2}\left[\frac{\sqrt{1 - \kappa\cos^2(\phi_s - \theta)}}{\cos^2(\phi_s - \theta)} + \frac{\sqrt{1 - \kappa\cos^2(\phi_s + \theta)}}{\cos^2(\phi_s + \theta)}\right]. \tag{3.12}$$
Check the Kowal et al. (June 2026) limit ($b_g = 0 \implies \phi_s = 0$, $\theta = 0$): $F'(0) = 1$, $M(0; 0, \kappa) = \sqrt{1 - \kappa} = \sqrt{\mathcal{A}/\mathcal{R}_0}$, so $\gamma_{\max}(0) = 0.6235\,\mathcal{A}^{1/2}\mathcal{R}_0^{-1/4} S_a^{-1/2}$, reproducing Kowal et al. (2026) identically!

**Exact Proof of Spontaneous 3D Oblique Symmetry Breaking:**
Expanding $M(\theta; b_g, \kappa)$ around $\theta = 0$ (even in $\theta$ by symmetry) gives $M(\theta) = M(0)[1 + C_2(\kappa, b_g)\theta^2 + O(\theta^4)]$. Setting $c^2 = \cos^2\phi_s = (1+b_g^2)^{-1}$, $s^2 = \sin^2\phi_s = b_g^2(1+b_g^2)^{-1}$, and $w_0 \equiv 1 - \kappa c^2$, direct Taylor differentiation yields:
$$C_2(\kappa, b_g) = \frac{1}{2}\left[-1 + \kappa\frac{(c^2 - s^2)w_0 - 2\kappa c^2 s^2}{w_0^2} + b_g^2\left(\frac{4\kappa c^2}{w_0} + \frac{\kappa^2 c^4}{w_0^2}\right)\right]. \tag{3.13}$$
Setting $C_2(\kappa_c, b_g) = 0$ is a quadratic equation in $\kappa_c c^2$:
$$2(1+2b_g^2)\left(\frac{\kappa_c}{1+b_g^2}\right)^2 - 3(1+b_g^2)\left(\frac{\kappa_c}{1+b_g^2}\right) + 1 = 0 \implies \kappa_c(b_g) = \frac{(1+b_g^2)\left[3(1+b_g^2) - \sqrt{1 + 2b_g^2 + 9b_g^4}\right]}{4(1 + 2b_g^2)}. \tag{3.14}$$
For all $\kappa > \kappa_c(b_g)$, $C_2 > 0$, so $\theta = 0$ becomes a local **minimum** and undergoes a supercritical pitchfork bifurcation to a symmetric pair of fastest-growing 3D oblique modes $\pm\theta_* \ne 0$!
At $b_g = 0$ ($\phi_s = 0$), Eq. (3.12) simplifies cleanly to $M(\theta; 0, \kappa) = \cos\theta\sqrt{1 - \kappa\cos^2\theta}$. Maximizing $M^2 = u(1 - \kappa u)$ over $u = \cos^2\theta \in (0, 1]$ yields:
$$\kappa_c(0) = \frac{1}{2}, \qquad \cos\theta_* = \frac{1}{\sqrt{2\kappa}} \quad\left(\theta_* \to 45^\circ\;\text{as}\;\kappa \to 1\right), \qquad M(\theta_*) = \frac{1}{2\sqrt{\kappa}}, \tag{3.15}$$
giving the exact 3D enhancement over 2D tearing and 3D ideal-tearing onset aspect ratio:
$$\frac{\gamma_{\max}(\theta_*)}{\gamma_{\max}(0)} = \left[4\kappa(1 - \kappa)\right]^{-1/4}, \qquad \gamma_{\max}(\theta_*)\tau_a = \frac{0.6235}{\sqrt{2}}\,\mathcal{A}^{1/4}\kappa^{-1/4} S_a^{-1/2}, \qquad \left(\frac{a}{L}\right)_c^{3\rm D} = \left[4\kappa(1-\kappa)\right]^{-1/6}\left(\frac{a}{L}\right)_c^{2\rm D}. \tag{3.16}$$
As $\beta_0 \to \infty$ at fixed $\mathcal{A} = 1$ ($\Delta\beta_0 = 0$), $\kappa \to 1$ while $1-\kappa = \mathcal{A}/\mathcal{R}_0 \propto \beta_0^{-1} \to 0$: thus 2D growth collapses as $\beta_0^{-1/4}$ whereas 3D oblique growth at $\theta_* \to 45^\circ$ **saturates at the $\beta_0$-independent plateau $\gamma_{\max}(45^\circ)\tau_a = 0.4409\,S_a^{-1/2}$**! Physically, tilting $\mathbf{k}$ to $45^\circ$ rotates the far-field magnetic field away from $\hat{\mathbf{e}}_{\tilde{x}}$ so $\lambda_\pm = k\sqrt{1 - \kappa\cos^2\theta} \to k/\sqrt{2}$ remains $O(k)$ rather than collapsing to $k\sqrt{\mathcal{A}/\mathcal{R}_0} \ll k$, restoring $\Delta'$ and unlocking fast reconnection. $\blacksquare$

---

### 4. Proof of Theorem 4: Normal-Field ($B_n$) Multiscale Breakdown & Collisionless Magnetotail Variational Stability

#### 4.1 Part 4A: Fourier Gauge-Equivalence and Anisotropic/Two-Fluid Inner-Balance Breakdown
Consider a 2D Harris sheet threaded by uniform normal magnetic field $\mathbf{B}_0 = \tanh(y)\hat{\mathbf{e}}_x + \xi\hat{\mathbf{e}}_y$ ($\xi = B_n/B_0 \ll 1$, length normalized to $a=1$). In linearized visco-resistive anisotropic MHD (generalizing Kowal & Falceta-Gonçalves Sept 2026, `arXiv:2610.00641`, Eq. 8 with magnetic tension factor $\mathcal{A} = 1 - \Delta\beta_0/2$ and magnetic Prandtl number $\mathrm{Pr}_m = \nu/\eta$):
$$\gamma \nabla_\perp^2 \phi = \frac{\mathrm{Pr}_m}{S_a}\nabla_\perp^4 \phi + \mathcal{A}\left(-L_B \nabla_\perp^2 \psi + i k F'' \psi\right), \qquad \gamma \psi = -L_B \phi + S_a^{-1}\nabla_\perp^2 \psi, \qquad L_B \equiv i k F(y) + \xi\frac{d}{dy}. \tag{4.1}$$
Inside the singular layer ($F \simeq y$), transforming to Fourier space $q$ yields:
$$\mathcal{F}\!\left[i k y + \xi\frac{d}{dy}\right] = -k\frac{d}{dq} + i\xi q = -k\,e^{i\frac{\xi}{2k}q^2}\frac{d}{dq}\!\left(e^{-i\frac{\xi}{2k}q^2}\;\cdot\;\right). \tag{4.2}$$
Because $\nabla_\perp^2 \mapsto -q^2$ is purely multiplicative in Fourier space, the unitary phase gauge $(\hat{\phi}, \hat{\psi}) = e^{i\frac{\xi}{2k}q^2}(\tilde{\phi}, \tilde{\psi})$ **eliminates $\xi$ identically from the linearized inner-layer differential equations** (including the two-fluid terms $1+\rho_\tau^2 q^2$ and $1+d_{\rm eff}^2 q^2$). However, the gauge phase $\Phi(q) = \frac{\xi}{2k} q^2$ accumulates $O(1)$ oscillation across the inner layer $q \sim \delta_{\rm in}^{-1}$—equivalently, the normal-field induction term $|\xi\phi'(0)|$ equals the resistive/kinetic flux-breaking term $|S_a^{-1}\psi''(0)|$ (or $|d_e^2 \gamma\psi''(0)|$) at the center of the sheet—precisely when
$$\xi_{\rm crit} \sim k_{\max}\delta_{\max}^2. \tag{4.3}$$
Evaluating Eq. (4.3) for each tearing regime directly yields the multiscale breakdown criteria:
- **Inviscid anisotropic MHD ($\mathrm{Pr}_m \ll 1$):** From Eq. (4.1) at $\mathrm{Pr}_m = 0$, the fastest mode has $k_{\max} \sim \mathcal{A}^{1/4} S_a^{-1/4}$, $\delta_{\max} \sim \mathcal{A}^{-1/4} S_a^{-1/4}$, so
  $$\xi_{\rm crit}^{\rm inv} = C_{\rm inv}\,\mathcal{A}^{-1/4} S_a^{-3/4}, \qquad C_{\rm inv} \approx 1.08. \tag{4.4a}$$
- **Visco-resistive anisotropic MHD ($\mathrm{Pr}_m \gg 1$):** Balancing viscous vorticity $\frac{\mathrm{Pr}_m}{S_a}\delta^{-4}\phi \sim \mathcal{A} k \delta \cdot \delta^{-2}\psi$ with $\gamma\psi \sim S_a^{-1}\delta^{-2}\psi \sim k\delta\phi$ gives $\delta_{\rm visc} \sim \mathcal{A}^{-1/6} \mathrm{Pr}_m^{1/6} (k S_a)^{-1/3}$, $\gamma_{\rm visc,l} \sim \mathcal{A}^{1/3}\mathrm{Pr}_m^{-1/3} k^{2/3} S_a^{-1/3}$, and matching to the constant-$\psi$ branch ($\gamma_{\rm visc,s} \sim \Delta' \mathcal{A}^{1/6}\mathrm{Pr}_m^{-1/6} k^{1/3} S_a^{-2/3}$) yields $k_{\max} \sim \mathcal{A}^{-1/8}\mathrm{Pr}_m^{1/8} S_a^{-1/4}$ and $\delta_{\max} \sim \mathcal{A}^{-1/8}\mathrm{Pr}_m^{1/8} S_a^{-1/4}$, hence
  $$\xi_{\rm crit}^{\rm visc} = C_{\rm visc}\,\mathcal{A}^{-3/8}\mathrm{Pr}_m^{3/8} S_a^{-3/4}, \qquad C_{\rm visc} \approx 1.31. \tag{4.4b}$$
- **Two-fluid KAW regimes:** Inserting the fastest-mode scales from Eqs. (1.10) and (2.3) into Eq. (4.3) gives the phase-oscillation breakdown thresholds $\xi_{\rm phase, in}^{\rm SC} = (k_{\max} a)(\delta_{\rm in}^{\rm SC}/a)^2 \sim (\rho_\tau/a)^{1/3} S_a^{-2/3}$ at the ion-sound inner layer $\delta_{\rm in}^{\rm SC}$ (and $\xi_{\rm phase,\eta}^{\rm SC} = (k_{\max} a)(d_\eta/a)^2 \sim (\rho_\tau/a)^{-5/9} S_a^{-8/9}$ at the narrower resistive sublayer $d_\eta = (\gamma S_a)^{-1/2}$), while in the collisionless KAW regime $\xi_{\rm phase}^{\rm CL} = (k_{\max} a)(\delta_{\rm in}^{\rm CL}/a)^2 \sim (d_e/a)^2 (\rho_\tau/a)$. Crucially, Eqs. (4.4a)–(4.4b) show that firehose-side anisotropy ($\mathcal{A} \to 0^+$) **increases** $\xi_{\rm crit}$ by weakening the stabilizing Alfvén tension along $B_n$.

#### 4.2 Part 4B: Collisionless Magnetotail Variational Stability ($B_z$-Hump + Ion Temperature Anisotropy $\Theta_i$)
In a 2D collisionless magnetotail current sheet ($B_x(z) = B_0\tanh(z/L_z)$, normal field $B_z(x) = B_{z0} f(x) \ll B_0$), adiabatic magnetized electrons ($\rho_e \ll L_z$) conserve phase-space density along closed flux tubes, contributing the positive-definite compressibility energy $W_{\rm comp}$ (Lembège & Pellat 1982; Pellat et al. 1991; Sitnov & Schindler 2010, as reviewed in Nakamura et al. 2025, `arXiv:2407.09670`, Sec. 2.3.1), while unmagnetized drifting bi-Maxwellian ions with anisotropy $\Theta_i \equiv T_{i\perp}/T_{i\parallel}$ modify the free-energy magnetic-field perturbation functional via the $z$-dependent Harris equilibrium current and Weibel/anisotropy drive. In units of $L_z = 1$, for a 2D flux perturbation $A_1(x, z) = \tilde{A}(x)\,\chi(z)$, the linearized Vlasov–Maxwell stability functional is:
$$W[A_1] = \iint \left[|\nabla A_1|^2 - U_0 \operatorname{sech}^2(z)\,|A_1|^2\right] dx\,dz + W_{\rm comp}[A_1], \qquad U_0 \equiv 2 + \left(\frac{L_z}{d_{i0}}\right)^2(\Theta_i - 1), \tag{4.5}$$
where $U_0 = 2$ for isotropic Harris ions ($\Theta_i = 1$) and $U_0 > 2$ ($< 2$) for perpendicular-heated $\Theta_i > 1$ (parallel-heated $\Theta_i < 1$) ions. The exact Pöschl–Teller ground state solving $-\chi'' - U_0\operatorname{sech}^2(z)\chi = -\nu^2 \chi$ is
$$\chi(z) = \operatorname{sech}^\nu(z), \qquad \nu = \frac{1}{2}\left(\sqrt{1 + 4 U_0} - 1\right), \qquad I_{2\nu} \equiv \int_{-\infty}^{\infty} \operatorname{sech}^{2\nu}(z)\,dz = \frac{\sqrt{\pi}\,\Gamma(\nu)}{\Gamma(\nu + \tfrac{1}{2})}. \tag{4.6}$$

1. **Uniform $B_z(x) \equiv B_{z0}$ — Exact Curved-Field-Line Bounce-Averaged Cutoff $\mu_c(\Theta_i, L_z/d_{i0})$:**
   Along a field line $x(z) = x_0 + \frac{B_0}{B_{z0}}\ln\cosh z$ of flux-tube volume $V = \int ds/B \simeq \frac{2}{B_{z0}}\int_0^\infty dz$ (with $ds/B = dz/B_z$ in the stretched tail), the bounce-averaged perturbation for a single Fourier mode $\tilde{A}(x) = e^{i k_x x}$ is $\langle A_1 \rangle_{\rm fl}(x_0) \propto e^{i k_x x_0} J_\nu(\mu)$ with $\mu \equiv k_x L_z B_0/B_{z0}$ and exact field-line curvature integral
   $$J_\nu(\mu) \equiv \int_{-\infty}^{\infty} \cos(\mu \ln\cosh u)\,\operatorname{sech}^{2+\nu}(u)\,du. \tag{4.7}$$
   (The $\operatorname{sech}^2 u = \partial_z B_x / B_0$ weight arises from the adiabatic electron density response $\delta n_e \propto (\partial_z B_x / B_z)\langle A_1\rangle_{\rm fl}$ in the marginal Pellat–Lembège functional.) Substituting $\chi(z) = \operatorname{sech}^\nu z$ into Eq. (4.5) yields $W/I_{2\nu} \propto k_x^2 - \nu^2 + \frac{J_\nu(\mu)^2}{4 I_{2\nu}}\left(\frac{k_x B_0}{B_{z0}}\right)^2$. In the stretched-tail limit $B_{z0} \ll B_0$ ($k_x^2 \ll \nu^2$), marginal stability $W = 0$ gives the exact bounce-averaged cutoff $\mu_c$:
   $$\frac{\mu_c^2\,J_\nu(\mu_c)^2}{4 I_{2\nu}} = \nu^2 \qquad \text{(vs. straight-line WKB: }\mu_{\rm WKB} = \frac{2\nu\sqrt{I_{2\nu}}}{J_\nu(0)}\text{)}. \tag{4.8}$$
   At $\Theta_i = 1$ ($\nu = 1$, $I_2 = 2$, $J_1(0) = \pi/2$), $\mu_{\rm WKB} = \frac{4\sqrt{2}}{\pi} = 1.8006$, whereas the oscillatory phase $\cos(\mu\ln\cosh u)$ reduces $J_\nu(\mu)$ and relaxes the exact stability boundary to $\mu_c = 2.1979$ ($+22.1\%$).

2. **Non-Uniform Tailward $B_z(x)$-Hump — Exact Self-Adjoint Sturm–Liouville Reduction & Closed-Form Rayleigh–Ritz Bound:**
   For a spatially varying normal field $B_z(x) = B_{z0} f(x)$ with hump profile $f(x) = 1 + h\operatorname{sech}^2(x/L_h)$ on $[-X_{\max}, X_{\max}]$, flux-tube-volume conservation implies $\delta V/V \propto \partial_x(\tilde{A}/B_z(x))$, so the electron-compressibility functional is
   $$W_{\rm comp}[\tilde{A}] = \frac{J_\nu(0)^2}{4}\left(\frac{B_0}{B_{z0}}\right)^2 \int_{-X_{\max}}^{X_{\max}} \left[\frac{d}{dx}\!\left(\frac{\tilde{A}(x)}{f(x)}\right)\right]^2 dx. \tag{4.9}$$
   Dividing $W[\tilde{A}\chi]$ by $I_{2\nu}$ and making the **exact substitution $\tilde{A}(x) \equiv f(x)\psi(x)$** eliminates $f(x)$ identically from $W_{\rm comp}$:
   $$W_{\rm 1D}[\psi] = \int_{-X_{\max}}^{X_{\max}} \left\{\left[(f\psi)'\right]^2 - \nu^2 f^2 \psi^2 + \Gamma_0 (\psi')^2\right\} dx = \int_{-X_{\max}}^{X_{\max}} \left\{(f^2 + \Gamma_0)(\psi')^2 - (f f'' + \nu^2 f^2)\psi^2\right\} dx, \tag{4.10}$$
   where $\Gamma_0 \equiv \frac{J_\nu(0)^2}{4 I_{2\nu}}\left(\frac{B_0}{B_{z0}}\right)^2$ and we integrated by parts using $\psi(\pm X_{\max}) = 0$. Immediately:
   - Setting $\psi \equiv \text{const}$ (i.e., $\tilde{A}(x) \propto B_z(x)$) makes $W_{\rm comp} \equiv 0$, revealing directly why a localized $B_z$-hump unlocks collisionless tearing: the hump supports a perturbation proportional to $B_z(x)$ with zero flux-tube compression!
   - Instability occurs iff the ground-state eigenvalue $\lambda_{\min}$ of the self-adjoint Sturm–Liouville operator $\mathcal{L}\psi = -[(f^2+\Gamma_0)\psi']' - (ff'' + \nu^2 f^2)\psi = \lambda f^2\psi$ is negative.
   - Inserting the one-mode trial function $\psi_0(x) = \cos(k_0 x)$ with $k_0 = \frac{\pi}{2 X_{\max}}$ into Eq. (4.10) gives a **closed-form quadratic equation** $c_2 h^2 + c_1 h + c_0 = 0$ for a rigorous upper bound $h_{\rm crit}^{\rm RR} \ge h_{\rm crit}$:
     $$c_0 = X_{\max}\!\left[(1+\Gamma_0)k_0^2 - \nu^2\right], \quad c_1 = 2\int_{-X_{\max}}^{X_{\max}} \left[\psi_0'(g\psi_0)' - \nu^2 g\psi_0^2\right]dx, \quad c_2 = \int_{-X_{\max}}^{X_{\max}} \left[(g\psi_0)'^2 - \nu^2 g^2\psi_0^2\right]dx, \tag{4.11}$$
     where $g(x) \equiv \operatorname{sech}^2(x/L_h)$. Because $\psi_0$ is smooth and avoids flux-tube compression on the scale $X_{\max}$, $h_{\rm crit}^{\rm RR}$ tightly brackets the exact FEM ground-state threshold $h_{\rm crit}^{\rm FEM}$ to within $0.2\%\text{--}3.0\%$. $\blacksquare$

---

## Verification

All analytical formulas, asymptotic prefactors, PDE reductions, scaling invariances, dynamical crossover shifts, 3D oblique bifurcations, normal-field breakdown laws, and magnetotail variational thresholds are independently verified by the accompanying `verify.py` script (Python 3, `numpy`, `scipy` only; zero network access; **exits 0 in 64.9 s**, all assertions passing cleanly).

### 1. Verification of Theorem 1 (Riccati ODE vs. 4th-Order Chebyshev Spectral PDE)
- **Spectral operator accuracy (`Check 1.0`):** Sinh-clustered Chebyshev collocation ($N=60, L_c=0.05, Y_{\max}=15$) tested on $e^{-y}$ achieves $\max|D_y e^{-y} + e^{-y}| = 4.00\times 10^{-12}$ and $\max|D_{yy} e^{-y} - e^{-y}| = 1.40\times 10^{-8}$.
- **All 8 asymptotic branch prefactors (`Check 1.1`, Master Riccati ODE vs. exact analytical formulas in Eqs. 1.9a–1.9d):**

| Asymptotic Branch | Riccati ODE Value | Exact Analytic Prefactor | Relative Error |
| :--- | :---: | :---: | :---: |
| Resistive small-$\Delta'$ ($C_{\rm FKR}$) | `0.547432` | `0.547437` | `0.0008%` |
| Resistive large-$\Delta'$ | `1.000000` | `1.000000` | `0.0000%` |
| Inertial small-$\Delta'$ ($C_{\rm inert,s}$) | `0.221735` | `0.221735` | `0.0001%` |
| Inertial large-$\Delta'$ | `1.000000` | `1.000000` | `0.0000%` |
| Semi-collisional small-$\Delta'$ ($(1/\pi)^{2/3}$) | `0.466194` | `0.466194` | `0.0000%` |
| Semi-collisional large-$\Delta'$ ($(2/\pi)^{2/7}$) | `0.852796` | `0.878953` | `2.9759%` *(slow $S_a^{-1/7}$ convergence at $S_a=10^{18}$)* |
| Collisionless small-$\Delta'$ ($1/\pi$) | `0.318310` | `0.318310` | `0.0000%` |
| Collisionless large-$\Delta'$ ($(2/\pi)^{1/3}$) | `0.859528` | `0.860254` | `0.0843%` |

- **Direct cross-check against full 4th-order Chebyshev spectral PDE (`Check 1.2`):**

| Regime Case $(k, S_a, \rho_\tau/a, d_e/a)$ | $\gamma_{\rm ODE}$ | $\gamma_{\rm PDE}$ | Rel. Diff. |
| :--- | :---: | :---: | :---: |
| Resistive MHD peak $(0.043, 10^6, 0, 0)$ | `6.229165e-04` | `6.215089e-04` | `0.226%` |
| Semi-collisional peak $(0.050, 10^8, 0.1, 0)$ | `3.334707e-04` | `3.334581e-04` | `0.004%` |
| Hybrid SC + $d_e$ $(0.050, 10^8, 0.1, 10^{-3})$ | `3.370188e-04` | `3.370079e-04` | `0.003%` |
| Collisionless KAW $(0.150, \infty, 0.1, 10^{-3})$ | `6.221406e-05` | `6.223135e-05` | `0.028%` |
| Purely Inertial RMHD $(0.005, \infty, 0, 5\times 10^{-3})$ | `9.698412e-06` | `9.697774e-06` | `0.007%` |

- **Direct full-PDE verification of Semi-Collisional Ideal-Tearing invariance (`Check 1.3`, $\rho_\tau/L = 10^{-4}$):**
  - *Harris ($p=1$):* Along $a/L = (\rho_\tau/L)^{1/3} S_L^{-1/6}$ over four orders of magnitude $S_L \in \{10^9, 10^{10}, 10^{11}, 10^{12}, 10^{13}\}$ ($a/L = 1.4678\times 10^{-3}$ down to $3.1623\times 10^{-4}$), the full 4th-order spectral PDE gives $\gamma_{\max}\tau_L = 0.72875, 0.72382, 0.72925, 0.73385, 0.73173$, matching the Riccati ODE (`0.72936–0.73661`) and the exact asymptotic plateau $(2/\pi)^{2/3} = 0.74004$ within $<2.2\%$.
  - *Double-peaked/sinusoidal ($p=2$, $\Delta' a = 2/(ka)^2$):* Along $a/L = (\rho_\tau/L)^{1/3} S_L^{-2/15}$ across $S_L \in \{10^{12}, 10^{14}, 10^{16}\}$, $\gamma_{\max}\tau_L = 0.56263, 0.58668, 0.59742$ (variation $<4\%$ across a factor of $10^4$ in $S_L$).

### 2. Verification of Theorem 2 (Lambert-$W_{-1}$ Theory vs. Direct Characteristic PDE)
- **Direct advection–growth PDE integration (`Check 2.1`, 8 test cases across RMHD, SC, CL):**

| Regime & Parameters | $\hat{a}_d$ (Lambert-$W_{-1}$) | $\hat{a}_d$ (Direct PDE) | Ratio (PDE/Th) | $\hat{\gamma}_d$ (Th / PDE) |
| :--- | :---: | :---: | :---: | :---: |
| RMHD ($S=10^{10}, \hat{\tau}=1.0, \epsilon=10^{-9}$) | `5.3235e-05` | `5.2776e-05` | `0.991` | `16.05 / 14.22` |
| RMHD ($S=10^{12}, \hat{\tau}=0.3, \epsilon=10^{-9}$) | `6.2945e-06` | `6.5095e-06` | `1.034` | `39.48 / 38.40` |
| SC ($S=10^{10}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=1.0, \epsilon=10^{-9}$) | `1.8743e-04` | `1.8195e-04` | `0.971` | `21.07 / 19.79` |
| SC ($S=10^{12}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=1.0, \epsilon=10^{-9}$) | `9.9658e-05` | `9.8381e-05` | `0.987` | `16.05 / 15.80` |
| SC ($S=10^{10}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=0.3, \epsilon=10^{-9}$) | `1.0337e-04` | `1.0085e-04` | `0.976` | `69.25 / 65.94` |
| SC ($S=10^{10}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=3.0, \epsilon=10^{-9}$) | `3.0859e-04` | `2.8978e-04` | `0.939` | `7.77 / 6.53` |
| CL ($\hat{d}_e=10^{-6}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=1.0, \epsilon=10^{-10}$) | `1.1988e-04` | `1.1844e-04` | `0.988` | `36.95 / 34.62` |
| CL ($\hat{d}_e=10^{-6}, \hat{\rho}_\tau=10^{-4}, \hat{\tau}=0.3, \epsilon=10^{-10}$) | `7.8779e-05` | `7.7782e-05` | `0.987` | `130.21 / 127.12` |

- **Dynamical downward shift of RMHD $\to$ SC crossover (`Check 2.2`, $\hat{\rho}_\tau = 10^{-4}$, static boundary $S_{\rm static} = (L/\rho_\tau)^2 = 10^8$, $\epsilon = 10^{-10}$):**
  - $\hat{\tau} = 0.1$: $S_{\rm cr} = 3.261\times 10^5$ (`0.0033x` static), $\hat{\gamma}_d(S_{\rm cr}) = 275.2$, at $S_L=10^8$: $a_d({\rm SC})/a_d({\rm MHD}) = 2.351$.
  - $\hat{\tau} = 0.3$: $S_{\rm cr} = 1.007\times 10^6$ (`0.0101x` static), $\hat{\gamma}_d(S_{\rm cr}) = 87.9$, at $S_L=10^8$: $a_d({\rm SC})/a_d({\rm MHD}) = 2.002$.
  - $\hat{\tau} = 1.0$: $S_{\rm cr} = 3.263\times 10^6$ (`0.0326x` static), $\hat{\gamma}_d(S_{\rm cr}) = 26.1$, at $S_L=10^8$: $a_d({\rm SC})/a_d({\rm MHD}) = 1.737$.
  - $\hat{\tau} = 3.0$: $S_{\rm cr} = 8.472\times 10^6$ (`0.0847x` static), $\hat{\gamma}_d(S_{\rm cr}) = 9.4$, at $S_L=10^8$: $a_d({\rm SC})/a_d({\rm MHD}) = 1.598$.
  - $\hat{\tau} = 10.0$: $S_{\rm cr} = 1.944\times 10^7$ (`0.1944x` static), $\hat{\gamma}_d(S_{\rm cr}) = 3.6$, at $S_L=10^8$: $a_d({\rm SC})/a_d({\rm MHD}) = 1.532$.

### 3. Verification of Theorem 3 (Sturm–Liouville Shooting, Bifurcation Curve, & 5-Variable Spectral PDE)
- **Sturm–Liouville outer theorem vs. analytic small-$k$ $\Delta'$ at $k=0.01$ (`Check 3.1`):**
  - Isotropic ($b_g=0, \theta=0$): SL `199.960` vs. analytic `200.000` (ratio `0.9998`), $\alpha_c = 1.0000$.
  - Kowal+26 ($b_g=0, \beta_0=1, \Delta\beta_0=0.8$): SL `78.855` vs. `80.539` (ratio `0.9791`), $\alpha_c = 0.4027$.
  - Guide ($b_g=1, \theta=0, \beta_0=2$): SL `157.338` vs. `158.114` (ratio `0.9951`), $\alpha_c = 0.7906$.
  - Oblique ($b_g=1, \theta=20^\circ, \beta_0=2$): SL `197.727` vs. `198.200` (ratio `0.9976`), $\alpha_c = 0.9408$.
  - Oblique anisotropic ($b_g=1, \theta=20^\circ, \beta_0=1, \Delta\beta_0=1.2$): SL `190.159` vs. `190.736` (ratio `0.9970`), $\alpha_c = 0.9088$.
- **Exact bifurcation curve $\kappa_c(b_g)$ (`Check 3.2`, closed-form Eq. 3.14 vs. numerical root of $C_2=0$):**
  Matches to machine precision ($\le 10^{-13}$) across $b_g \in \{0.0, 0.5, 1.0, 2.0, 5.0\}$: $\kappa_c = 0.500000, 0.482054, 0.422650, 0.365373, 0.339117$.
- **Direct 5-variable Chebyshev spectral PDE proof of spontaneous 3D oblique symmetry breaking (`Check 3.3`, $b_g=0, S_a=10^6$):**

| Case | $\kappa$ | $\theta_*$ | $\gamma_{\max}(0)$ (PDE) | $\gamma_{\max}(\theta_*)$ (PDE) | Enh. (PDE / Theory) | Rel. Diff. | $\gamma_{\max}(\theta_*)S_a^{1/2}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Sub-critical CGL ($\beta_0=0.5, \Delta\beta_0=0$) | `0.429` | `0.00°` | `5.3524e-04` | `5.3524e-04` | `1.0000 / 1.0000` | `0.00%` | `0.5352` |
| Super-critical CGL ($\beta_0=2.0, \Delta\beta_0=0$) | `0.750` | `35.26°` | `4.3130e-04` | `4.5963e-04` | `1.0657 / 1.0746` | `0.83%` | `0.4596` |
| High-$\beta$ CGL ($\beta_0=10, \Delta\beta_0=0$) | `0.938` | `43.09°` | `3.0199e-04` | `4.3019e-04` | `1.4246 / 1.4372` | `0.88%` | `0.4302` |
| High-$\beta$ CGL ($\beta_0=50, \Delta\beta_0=0$) | `0.987` | `44.62°` | `2.0283e-04` | `4.2370e-04` | `2.0890 / 2.0947` | `0.28%` | `0.4237` |
| Firehose CGL ($\beta_0=1, \Delta\beta_0=+1.5$) | `0.947` | `43.41°` | `2.0282e-04` | `3.0927e-04` | `1.5248 / 1.4964` | `1.90%` | `0.3093` |
| Dbl-Isoth Firehose ($\beta_0=1, \Delta\beta_0=+1.6$) | `0.889` | `41.41°` | `2.3335e-04` | `2.9351e-04` | `1.2578 / 1.2613` | `0.28%` | `0.2935` |

### 4. Verification of Theorem 4 (Normal-Field Spectral PDE + Magnetotail Bounce Integral & FEM)
- **Normal-field inner-balance breakdown scaling with anisotropy $\mathcal{A}$ (`Check 4.1`, full complex 2D Chebyshev spectral PDE at $S_a=10^4$):**
  - Inviscid ($\mathrm{Pr}_m=0.01$): $\xi_{\rm crit}\mathcal{A}^{1/4} S_a^{3/4} = 1.0722, 1.0829, 1.0810, 1.0627$ for $\mathcal{A} \in \{0.25, 0.5, 1.0, 2.0\}$ (relative std $<1.5\%$).
  - Visco-resistive ($\mathrm{Pr}_m=20$): $\xi_{\rm crit}\mathcal{A}^{3/8}\mathrm{Pr}_m^{-3/8} S_a^{3/4} = 1.2856, 1.3024, 1.3171, 1.3299$ across the same $\mathcal{A}$ range (relative std $<2.5\%$).
- **Uniform-$B_z$ magnetotail bounce-averaged cutoff $\mu_c(\Theta_i, L_z/d_i)$ (`Check 4.2`):**
  - $L_z/d_i=1.0$, $\Theta_i = 0.5, 1.0, 1.5, 2.0$ ($\nu = 0.8229, 1.0000, 1.1583, 1.3028$): exact $\mu_c = 1.7832, 2.1979, 2.5987, 2.9902$ vs. WKB $1.5198, 1.8006, 2.0549, 2.2898$ (curvature relaxation $+17.3\%$ to $+30.6\%$).
  - $L_z/d_i=2.0$, $\Theta_i = 1.5, 2.0$ ($\nu = 1.5616, 2.0000$): exact $\mu_c = 3.7545, 5.2359$ vs. WKB $2.7178, 3.4641$ ($+38.1\%$, $+51.1\%$).
- **Exact FEM Sturm–Liouville vs. closed-form Rayleigh–Ritz $B_z$-hump threshold (`Check 4.3`, $B_{z0}/B_0 = 0.1, X_{\max} = 7 L_z$):**

| Ion Anisotropy $\Theta_i$ ($\nu$) | $L_h = 1$: FEM / RR (Ratio) | $L_h = 2$: FEM / RR (Ratio) | $L_h = 3$: FEM / RR (Ratio) |
| :--- | :---: | :---: | :---: |
| $\Theta_i = 0.8$ (`0.932`) | `1.497 / 1.542` (`1.030x`) | `0.719 / 0.727` (`1.011x`) | `0.556 / 0.559` (`1.006x`) |
| $\Theta_i = 1.0$ (`1.000`) | `1.062 / 1.086` (`1.022x`) | `0.547 / 0.553` (`1.010x`) | `0.423 / 0.426` (`1.005x`) |
| $\Theta_i = 1.3$ (`1.097`) | `0.626 / 0.636` (`1.017x`) | `0.339 / 0.342` (`1.008x`) | `0.262 / 0.263` (`1.004x`) |
| $\Theta_i = 1.6$ (`1.188`) | `0.311 / 0.314` (`1.010x`) | `0.172 / 0.173` (`1.005x`) | `0.132 / 0.133` (`1.002x`) |

---

## Sources

All sources listed below were directly downloaded and opened during this investigation:

1. **P. A. Cassak, M. A. Shay, and J. F. Drake (2005)**, "Catastrophe Model for Fast Magnetic Reconnection Onset," *Phys. Rev. Lett.* **95**, 235002. DOI: `10.1103/PhysRevLett.95.235002`. URL: <https://www.terpconnect.umd.edu/~drake/publications/reconnection/cassak05.pdf>
2. **P. A. Cassak, J. F. Drake, and M. A. Shay (2006)**, "A Model for Spontaneous Onset of Fast Magnetic Reconnection," *Astrophys. J.* **644**, L145. arXiv: `physics/0604001`. URL: <https://arxiv.org/abs/physics/0604001>
3. **P. Shi, J. Yoo, H. Ji, S. Bose, and M. Yamada (2026)**, "Laboratory Observation of the Transition from Slow to Fast Magnetic Reconnection," *Phys. Rev. Lett.* **136**, 085101. DOI: `10.1103/9l36-74my`. URL: <https://w3.pppl.gov/~hji/paper/Shi26.pdf>
4. **R. Nakamura et al. (2025)**, "Outstanding Questions and Future Research on Magnetic Reconnection," *Space Sci. Rev.* **221**, 17 (Sec. 2.3, Onset of Reconnection). DOI: `10.1007/s11214-025-01143-z`. arXiv: `2407.09670`. URL: <https://arxiv.org/abs/2407.09670>
5. **H. Ji and W. Daughton (2011)**, "Phase Diagram for Magnetic Reconnection in Heliophysical, Astrophysical and Laboratory Plasmas," *Phys. Plasmas* **18**, 111207. arXiv: `1109.0756`. URL: <https://arxiv.org/abs/1109.0756>
6. **H. Ji, W. Daughton, J. Jara-Almonte, A. Le, and A. Stanier (2022)**, "Magnetic Reconnection in the Era of Exascale Computing and Multiscale Experiments," *Nat. Rev. Phys.* **4**, 263–282. arXiv: `2202.09004`. URL: <https://arxiv.org/abs/2202.09004>
7. **S. D. Baalrud, A. Bhattacharjee, Y.-M. Huang, and K. Germaschewski (2011)**, "Hall Magnetohydrodynamic Reconnection in the Plasmoid Unstable Regime," *Phys. Plasmas* **18**, 092108. arXiv: `1108.3129`. URL: <https://arxiv.org/abs/1108.3129>
8. **S. D. Baalrud, A. Bhattacharjee, and Y.-M. Huang (2012)**, "Reduced Magnetohydrodynamic Theory of Oblique Plasmoid Instabilities," *Phys. Plasmas* **19**, 022101. arXiv: `1201.0313`. URL: <https://arxiv.org/abs/1201.0313>
9. **D. A. Uzdensky and N. F. Loureiro (2016)**, "Magnetic Reconnection Onset via Disruption of a Forming Current Sheet by the Tearing Instability," *Phys. Rev. Lett.* **116**, 105003. arXiv: `1411.4295`. URL: <https://arxiv.org/abs/1411.4295>
10. **D. Del Sarto, F. Pucci, A. Tenerani, and M. Velli (2016)**, "'Ideal' Tearing and the Transition to Fast Reconnection in the Weakly Collisional MHD and EMHD Regimes," *J. Geophys. Res. Space Physics* **121**, 1857–1873. arXiv: `1511.00035`. URL: <https://arxiv.org/abs/1511.00035>
11. **F. Pucci, M. Velli, and A. Tenerani (2017)**, "Fast Magnetic Reconnection: 'Ideal' Tearing and the Hall Effect," *Astrophys. J.* **845**, 25. arXiv: `1704.08793`. URL: <https://arxiv.org/abs/1704.08793>
12. **L. Comisso, M. Lingam, Y.-M. Huang, and A. Bhattacharjee (2017)**, "Plasmoid Instability in Forming Current Sheets," *Astrophys. J.* **850**, 142. arXiv: `1707.01862`. URL: <https://arxiv.org/abs/1707.01862>
13. **Y.-M. Huang, L. Comisso, and A. Bhattacharjee (2017)**, "Plasmoid Instability in Evolving Current Sheets and Onset of Fast Reconnection," *Astrophys. J.* **849**, 75. arXiv: `1707.01863`. URL: <https://arxiv.org/abs/1707.01863>
14. **F. Pucci, M. Velli, A. Tenerani, and D. Del Sarto (2018)**, "Onset of Fast 'Ideal' Tearing in Thin Current Sheets: Dependence on the Equilibrium Current Profile," *Phys. Plasmas* **25**, 032113. arXiv: `1801.08412`. URL: <https://arxiv.org/abs/1801.08412>
15. **P. Bhat and N. F. Loureiro (2018)**, "Plasmoid Instability in the Semi-Collisional Regime," *Astrophys. J.* **868**, 11. arXiv: `1804.05145`. URL: <https://arxiv.org/abs/1804.05145>
16. **Y.-M. Huang, L. Comisso, and A. Bhattacharjee (2019)**, "Scalings Pertaining to Current Sheet Disruption Mediated by the Plasmoid Instability," *Phys. Plasmas* **26**, 092112. arXiv: `1909.02970`. URL: <https://arxiv.org/abs/1909.02970>
17. **C. Shi, M. Velli, F. Pucci, and A. Tenerani (2020)**, "Oblique Tearing Mode Instability: Guide Field and Hall Effect," *Astrophys. J.* **902**, 142. arXiv: `2007.00607`. URL: <https://arxiv.org/abs/2007.00607>
18. **C. Granier, E. Tassi, and D. Borgogno (2020)**, "Impact of Electron Temperature Anisotropy on the Collisionless Tearing Mode," arXiv: `2011.06624`. URL: <https://arxiv.org/abs/2011.06624>
19. **X. An, A. Artemyev, V. Angelopoulos, A. Runov, S. Lu, et al. (2022)**, "Configuration of Magnetotail Current Sheet Prior to Magnetic Reconnection Onset," arXiv: `2202.09539`; and "Suppression of Reconnection in Polarized, Thin Magnetotail Current Sheets," arXiv: `2202.06204`. URL: <https://arxiv.org/abs/2202.09539>
20. **J. E. Leake, L. K. S. Daldorff, and J. A. Klimchuk (2024)**, "The Onset of Magnetic Reconnection in Dynamically Evolving Coronal Current Sheets," arXiv: `2406.04486`. URL: <https://arxiv.org/abs/2406.04486>
21. **C. A. Giai, C. C. Haggerty, M. A. Shay, and P. A. Cassak (2024)**, "Suppression of Collisionless Magnetic Reconnection in the High Ion $\beta$, Strong Guide Field Limit," arXiv: `2408.14761`. URL: <https://arxiv.org/abs/2408.14761>
22. **A. Mallet, S. Eriksson, and M. Swisdak (2024)**, "Suppression of the Collisionless Tearing Mode by Flow Shear: Implications for Reconnection Onset in the Alfvénic Solar Wind," arXiv: `2412.01796`. URL: <https://arxiv.org/abs/2412.01796>
23. **G. Kowal, G. L. Ferreira-Santos, and D. A. Falceta-Gonçalves (2026)**, "Tearing Instability in Gyrotropic MHD: Effects of Equilibrium Pressure Anisotropy," arXiv: `2606.22535`. URL: <https://arxiv.org/abs/2606.22535>
24. **G. Kowal and D. A. Falceta-Gonçalves (2026)**, "Normal-Field Evolution and the Breakdown of Classical Tearing in Current Sheets," arXiv: `2610.00641`. URL: <https://arxiv.org/abs/2610.00641>

---

## Comparison with known results

- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for `"PC-774"` and `"PC-000774"` returns **0 prior issues/submissions**.

| Regime / Aspect | Published Best Result | Our New Result (Theorems 1–4) | Quantitative Difference / Extension |
| :--- | :--- | :--- | :--- |
| **Collisional-to-Hall Onset** | Cassak+ (2005, Eq. 3): $\delta_{\rm SP} \lesssim d_i$ ($S_L \gtrsim (L/d_i)^2$); Shi+ (2026): MRX trigger at $\lambda_{\rm mfp}/\delta > 1$, $d_i/\delta_{\rm SP} \approx 1$ | Recovers MRX ($d_i/\delta_{\rm SP} = 0.94$) as the low-$S_L$ / direct-kinetic corner $a_c \le \rho_\tau$ ($L/\rho_\tau \le S_L^{(p+2)/[4(2p+1)]}$) | Places Cassak–Shi inside the unified 5-regime high-$S_L$ diagram and proves when macroscopic tearing preempts direct kinetic thinning |
| **Semi-Collisional Tearing & Ideal-Tearing Onset** | Bhat & Loureiro (2018, `1804.05145`): static SP sheet ($a/L = S_L^{-1/2}$) only, $\gamma_{\max}\tau_L \sim (\rho_s/L)^{2/3}S_L^{2/3}$; Del Sarto+ (2016): $S_L^{-1}=0$ only; Pucci+ (2018): RMHD only $(a/L)_c \sim S_L^{-(p+1)/(2(2p+1))}$ | Exact 1-line Riccati master ODE unifying all 8 branches + **new semi-collisional ideal-tearing law** $(a/L)_c^{\rm SC}(p) = C_{\rm SC}(p)(\rho_\tau/L)^{1/3} S_L^{-(p+2)/(6(2p+1))}$ ($p=1$: $(2/\pi)^{1/3}(\rho_\tau/L)^{1/3}S_L^{-1/6}$) | Proves universal $1/3$ exponent on $\rho_\tau/L$ for all $p>0$, exact profile-independent crossovers $S_L=(L/\rho_\tau)^2$ and $(L/d_e)^2$, verified by full 4th-order PDE to $<2.2\%$ across 4 decades of $S_L$ |
| **Dynamical Least-Time Disruption** | Comisso+ (2017) & Huang, Comisso & Bhattacharjee (2019, `1909.02970`): resistive MHD only ($m=3/2$, $\hat{a}_d \propto \hat{\tau}^{2/3} S_L^{-1/3}(-W_{-1})^{-2/3}$) | Unified closed-form Lambert-$W_{-1}$ theory for RMHD ($m=3/2$), **SC ($m=2$: $\hat{\tau}^{1/2} S_L^{-1/6}\hat{\rho}_\tau^{1/3}(-W_{-1})^{-1/2}$)**, and **CL ($m=3$: $\hat{\tau}^{1/3}(\hat{d}_e\hat{\rho}_\tau)^{1/3}(-W_{-1})^{-1/3}$)** | Matches direct characteristic PDE within $0.939\text{--}1.034\times$; discovers universal downward shift of $S_{\rm cr}$ by $0.0033\times\text{--}0.194\times$ static (flipping solar-coronal onset from RMHD to semi-collisional!) |
| **3D Oblique & Anisotropic Tearing** | Baalrud+ (2012) & Shi+ (2020): $\theta = 0$ always fastest in isotropic MHD/Hall MHD; Kowal+ (June 2026, `2606.22535`): 2D ($\theta=0, b_g=0$) gyrotropic MHD gives $\gamma_{\max} \propto \mathcal{A}^{1/2}\mathcal{R}_0^{-1/4} S_a^{-1/2}$ (high-$\beta_0$ suppression $\propto \beta_0^{-1/4}$) | Exact 1-line Sturm–Liouville outer theorem for arbitrary $(b_g, \theta, \beta_0, \Delta\beta_0)$ + **exact pitchfork bifurcation** $\kappa > \kappa_c(b_g)$ ($\frac{1}{2} \to \frac{1}{3}$) to 3D oblique modes ($\theta_* \to 45^\circ$ at $b_g=0$) | Overturns parallel-mode dominance in anisotropic MHD; eliminates 2D high-$\beta_0$ suppression ($\gamma_{\max}(45^\circ) \to 0.4409 S_a^{-1/2}$ independent of $\beta_0$, $+109\%$ over 2D at $\beta_0=50$); softens firehose scaling to $\mathcal{A}^{1/4}$; verified by 5-var spectral PDE to $0.28\%\text{--}1.90\%$ |
| **Normal-Field ($B_n$) Breakdown** | Kowal & Falceta-Gonçalves (Sept 2026, `2610.00641`): isotropic resistive MHD breakdown $\xi_{\rm crit} \sim S_a^{-3/4}$ | Exact Fourier gauge-equivalence + anisotropic/viscous/two-fluid thresholds $\xi_{\rm crit}^{\rm inv} \approx 1.08\mathcal{A}^{-1/4}S_a^{-3/4}$, $\xi_{\rm crit}^{\rm visc} \approx 1.31\mathcal{A}^{-3/8}\mathrm{Pr}_m^{3/8}S_a^{-3/4}$, $\xi_{\rm phase,in}^{\rm SC} \sim (\rho_\tau/a)^{1/3}S_a^{-2/3}$, $\xi_{\rm phase}^{\rm CL} \sim (d_e/a)^2(\rho_\tau/a)$ | Quantifies how firehose-side anisotropy ($\mathcal{A}\to 0^+$) and viscosity raise $\xi_{\rm crit}$ while two-fluid scales alter the high-$S_a$ breakdown exponent (verified across $\mathcal{A}\in[0.25,2]$ to $<2.5\%$) |
| **Collisionless Magnetotail $B_z$-Hump & Ion Anisotropy** | Lembège & Pellat (1982), Pellat+ (1991), Sitnov & Schindler (2010) (reviewed in Nakamura+ 2025 SSR Sec. 2.3): isotropic WKB cutoff $k_x L_z B_0/B_z \lesssim 4\sqrt{2}/\pi \approx 1.80$ and $B_z$-hump $C_d > 1$ | Exact curved-field bounce-averaged cutoff $\mu_c(\Theta_i, L_z/d_i)$ + exact 1D self-adjoint Sturm–Liouville functional $W_{\rm 1D}[\psi]$ with exact $B_z(x)^2$ cancellation + closed-form quadratic Rayleigh–Ritz bound $h_{\rm crit}^{\rm RR}$ | Curvature relaxes uniform-$B_z$ threshold by $+22.1\%$ ($\Theta_i=1$: `2.1979`) to $+51.1\%$ ($L_z/d_i=2, \Theta_i=2$: `5.2359`); Rayleigh–Ritz matches exact FEM within `0.2%–3.0%`; $\Theta_i=1.3\text{--}1.6$ lowers $h_{\rm crit}$ by $40\%\text{--}70\%$ |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-076 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
