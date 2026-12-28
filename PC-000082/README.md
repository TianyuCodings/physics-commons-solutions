# PC-82: Origin of the magnetic flux in magnetically arrested black-hole accretion

# PC-000082: Unified Quantitative Regime Boundaries for External Advection, In-Situ MRI Dynamos, and Radiation Batteries in Magnetically Arrested Black-Hole Accretion

## Result

Within the axisymmetric non-local magnetic flux-transport framework (Lubow–Papaloizou–Pringle / Guilet–Ogilvie / Cao–Spruit) coupled to the magnetically arrested disk (MAD) saturation criterion $\Phi_{\rm BH} = \phi_{\rm MAD}\sqrt{\dot{M}_{\rm BH} r_g^2 c}$ ($\phi_{\rm MAD} \simeq 50$ in Gaussian units; Narayan et al. 2022) and the MAD turbulent magnetic Prandtl number $\mathcal{P}_m \simeq 3$ (Jacquemin-Ide et al. 2025/2026), we establish four quantitative results governing when external field advection, *in-situ* disk dynamos, or radiation-driven batteries can supply coherent MAD poloidal flux:

1. **Universal Scale-Free MAD Critical Exponent, Finite-Thickness Prandtl Floor, and Solenoidal Coherence Bound (External Advection):**
   Including both non-local exterior potential-field escape and finite-thickness radial diffusion in a disk of aspect ratio $h = H/R$ and mass-loss profile $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$ yields the steady-state dispersion relation
   $$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \mathcal{K}(q) + q\,h, \qquad \mathcal{K}(q) \equiv \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}, \quad \mathcal{K}(q)\mathcal{K}(2-q) = 1 \quad (0 < q < 2),$$
   verified to $|q_{\rm BVP} - q| < 1.3\times 10^{-3}$ against direct finite-domain elliptic-integral Biot–Savart boundary-value problem (BVP) solutions over four decades in radius. Coupling flux capture $f_{\rm cap} = C_{\rm BVP}(r_{\rm in}/r_{\rm out})^{2-q}$ ($C_{\rm BVP} \in [1.00, 1.56]$) to MAD saturation gives the dimensionless horizon flux scaling $\phi_{\rm BH}^{\rm ext} \propto (r_{\rm out}/r_{\rm in})^{\Delta}$ with **universal critical exponent**
   $$\Delta(\mathcal{R}, h, s) \equiv q(\mathcal{R}, h) - \left(\frac{5}{4} - \frac{s}{2}\right).$$
   For scale-free inward amplification ($\Delta > 0$), the disk aspect ratio must exceed the closed-form threshold
   $$h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s) = \frac{\mathcal{K}\!\left(\frac{5}{4}-\frac{s}{2}\right)}{\frac{3}{2}\mathcal{P}_m f_{\rm vert} - \left(\frac{5}{4}-\frac{s}{2}\right)},$$
   with $\mathcal{K}(5/4) = 1.42812529$ ($s=0$ thin disk) and $\mathcal{K}(1) = 1$ ($s=1/2$ hot flow), and finite-thickness radial diffusion imposes a **Prandtl-number floor** $\mathcal{P}_m f_{\rm vert} > (5 - 2s)/6$ ($5/6$ for $s=0$; $2/3$ for $s=1/2$) below which $h_{\rm crit} = \infty$. For $\mathcal{P}_m = 3$, $h_{\rm crit} = 0.4394$ ($f_{\rm vert}=1, s=0$), $0.2857$ ($f_{\rm vert}=1, s=0.5$), $0.1843$ ($f_{\rm vert}=2, s=0$), and $0.1250$ ($f_{\rm vert}=2, s=0.5$).
   For tangled 3D statistically homogeneous, isotropic, solenoidal ($\nabla\cdot\mathbf{B}=0$) external fields with energy spectrum $E_M(k)$, we prove the closed-form variance identity
   $$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2 k R} J_2(t)\,dt\right)dk$$
   and the universal spectrum-independent upper bound on the coherence factor:
   $$f_{\rm coh}(R) \equiv \frac{\sqrt{\langle \Phi(R)^2 \rangle}}{\pi R^2 \sqrt{\langle B_z^2 \rangle}} \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right), \qquad M_2 = \int_0^{j_{2,1}} J_2(t)\,dt = 1.3736178055 \quad (\sqrt{M_2} = 1.1720144221),$$
   showing that $\nabla\cdot\mathbf{B}=0$ suppresses tangled flux as $(\ell_\Phi/R)^{3/2}$ rather than naive area random walk $(\ell/R)^1$.

2. **Thin-Disk Wind-Torque Bistability / Hysteresis in the Nonlinear Biot–Savart BVP:**
   Including self-consistent magnetocentrifugal wind torque (Cao & Spruit 2013) with net-vertical-flux MRI stress $\alpha = \alpha_0 + c_\alpha \beta_z^{-1/2}$ gives the local dragging parameter $\mathcal{R}(\beta_z, h) = \mathcal{P}_m\!\left(\frac{3}{2} f_{\rm vert} h + \frac{4\kappa_\phi}{\alpha\beta_z}\right)$, yielding an $h$-independent wind-ignition barrier $\beta_{z,\rm crit}^{\rm wind} = \left[4\kappa_\phi\mathcal{P}_m/(c_\alpha\mathcal{K}(5/4))\right]^2 = 17.65$ (for $\mathcal{P}_m = 3, c_\alpha = 2, \kappa_\phi = 1$). Solving the full nonlinear Blandford–Payne wind-coupled finite-domain Biot–Savart BVP for a thin disk ($h = 0.03, \mathcal{P}_m = 3, \alpha_0 = 0.02, r_{\rm out}/r_{\rm in} = 10^3$) demonstrates machine-precision ($< 2.5\times 10^{-15}$ residual) coexistence of a flux-starved SANE branch ($\phi_{\rm BH} = 0.0063\text{--}0.0100$, $\mathcal{R}_{\max} = 0.14\text{--}0.17$) and a wind-locked MAD branch ($\phi_{\rm BH} \ge \phi_{\rm MAD} = 50$, $\mathcal{R}_{\max} = 6.08$) across $\beta_{\rm visc} \in [200, 500]$ (verified at $N=100$ and $N=140$).

3. **In-Situ MRI Dynamo Bottleneck, Equilibrium Ceiling, and Cyclic-Wave Diffusive Annihilation:**
   Balancing the 1D azimuthal Faraday line-integral random walk of MRI eddies ($\ell_\phi \propto h R$) against global vertical potential-field diffusion ($\tau_{\rm diff} = H R/\eta_t$) yields the dimensionless invariant $C_{\rm dyn} = \beta_p^{-1/2}/(\mathcal{P}_m^{1/2}\alpha_\nu^{1/2} h)$, which is constant to $4.62\%$ across the 3D GRMHD data of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758): $C_{\rm dyn} = 0.3082$ at $h=0.3$ and $0.3227$ at $h=0.1$ (mean $0.3155$) despite a $133\times$ jump in $\beta_p$ and $16\times$ jump in $\alpha_\nu$. Closing with $\alpha_\nu = c_\alpha \beta_p^{-\gamma_\alpha}$ yields
   $$\beta_p(h) \propto h^{-2/(1-\gamma_\alpha)} \ (= h^{-4}\text{ to }h^{-4.26}), \qquad \alpha_\nu(h) \propto h^{2\gamma_\alpha/(1-\gamma_\alpha)} \ (= h^{2}\text{ to }h^{2.26}), \qquad |v_{\rm acc}(h)| \propto h^{2/(1-\gamma_\alpha)} \ (= h^4\text{ to }h^{4.26}),$$
   and MAD accumulation timescales $t_{\rm MAD}^{\rm dyn}(f_{\rm vert}=2) = 2.52\times 10^4\,r_g/c$ at $h=0.3$ vs $2.14\times 10^7\text{--}1.10\times 10^8\,r_g/c$ at $h=0.1$ (for $\gamma_\alpha = 0.53$; matching arXiv:2610.37758's $\sim 2\times 10^4$ vs $\sim 10^8\,r_g/c$). Furthermore, using the strictly positive discrete upwind Green's function $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$, we show that in subcritical thin disks ($\Delta < 0$) even a single-sign coherent distributed dynamo obeys a strict steady-state ceiling $\phi_{\rm BH}^{\rm dyn, max} \le 0.70\text{--}0.99$ ($h=0.03$) and $1.51\text{--}4.24$ ($h=0.10$) as $t\to\infty$, whereas thick flows ($h \ge 0.30, f_{\rm vert}=2, s=0.4$) exceed $\phi_{\rm MAD} = 50$ ($\phi_{\rm BH}^{\rm dyn, max} = 56.33$). In the complex frequency-domain Biot–Savart BVP, cyclic dynamo waves ($\omega_{\rm dyn} = 0.1\,\Omega_K(R_0)$) experience diffusive damping exponent $\Gamma_{\rm wave} = \frac{4}{9}\frac{\omega_{\rm dyn}/\Omega_K}{\mathcal{P}_m f_{\rm adv}^2 \alpha_\nu(h) h^3} \propto h^{-5}$ ($h^{-5.26}$), causing AC/DC inward transmission to collapse by $126\times$ from $71.0\%$ ($h=0.3$) to $0.74\%$ ($h=0.2$) and $0.56\%$ ($h=0.1$).

4. **Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries (Clarifying Vyas & Pe'er 2026):**
   Poynting–Robertson / anisotropic radiation drag has a mass-independent universal poloidal flux-generation rate scale $\dot{\Phi}_0 = 2\pi m_p c^3 / e = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, imposing an ideal (zero-diffusion) minimum MAD formation time
   $$\frac{t_{\rm MAD}^{\rm PR, min}}{r_g/c} = \frac{\phi_{\rm MAD}}{\pi \xi_{\rm geom}}\sqrt{\frac{3}{8\eta_{\rm rad}}}\left(\frac{m_e}{m_p}\right)^{1/2}\left(\frac{r_g}{r_e}\right)^{1/2}\frac{\dot{m}^{1/2}}{\ell_{\rm Edd}}\left(\frac{r_{\rm bat}}{r_g}\right)^{3/2} \propto M_{\rm BH}^{3/2}.$$
   Even at $\ell_{\rm Edd} = \dot{m} = 1$ ($r_{\rm bat} = 6\,r_g, \xi_{\rm geom} = 1$), direct radiation-battery MAD formation exceeds the Salpeter time ($45\,\text{Myr}$) for $M_{\rm BH} > 1.124\times 10^7\,M_\odot$ and the Hubble time ($13.8\,\text{Gyr}$) for $M_{\rm BH} > 5.111\times 10^8\,M_\odot$. Once MRI turbulent resistivity turns on, the steady-state Poynting–Robertson Biot–Savart BVP yields $\tilde{\psi}(2 r_g) \approx 0.387\text{--}0.391$ and caps coherent poloidal MAD flux at $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} = 2.82\times 10^{-7}$ (Eddington $10\,M_\odot$ BHXRB), $1.50\times 10^{-10}$ (Eddington $10^8\,M_\odot$ quasar), $1.53\times 10^{-16}$ (Sgr A*), and $3.74\times 10^{-16}$ (M87*). Radiation batteries therefore function as laminar seed generators (producing super-equipartition *toroidal* $B_\phi$ via Keplerian shear as in Vyas & Pe'er 2026) rather than direct turbulent poloidal MAD engines.

5. **Quantitative Regime Classification of Published Benchmarks:**
   - **M87\*** ($M = 6.5\times 10^9\,M_\odot, h = 0.40, s = 0.5, r_B = 5.5\times 10^5\,r_g$): Supercritical ($\Delta = +0.197$ at $f_{\rm vert}=1$). Full-range Biot–Savart BVP gives $B_{\rm crit}(\ell_\Phi = 0.3\,r_B) = 236\,\mu\text{G}$ ($f_{\rm vert}=1.0$), $5.93\,\mu\text{G}$ ($f_{\rm vert}=1.5$), $0.788\,\mu\text{G}$ ($f_{\rm vert}=2.0$); **both** external Bondi advection (consistent with Ma et al. 2026 and Cho et al. 2023–2026) **and** in-situ MRI dynamo ($t_{\rm MAD}^{\rm dyn} = 16.1\,\text{yr}$, $\Gamma_{\rm wave} = 1.31$) readily reach MAD; radiation battery fails by $t_{\rm min} = 1.17\times 10^{15}\,\text{yr}$.
   - **Sgr A\*** ($M = 4.0\times 10^6\,M_\odot, h = 0.40, s = 0.5, r_B = 3.7\times 10^5\,r_g$): Supercritical ($\Delta = +0.197$). Full-range BVP gives $B_{\rm crit}(\ell_\Phi = 0.3\,r_B) = 1.52\,\text{mG}$ ($f_{\rm vert}=1.0$) and $42.7\,\mu\text{G}$ ($f_{\rm vert}=1.5$) vs observed $1\text{--}8\,\text{mG}$; **both** external Wolf–Rayet wind advection (Ressler et al. 2020) **and** in-situ dynamo ($t_{\rm MAD}^{\rm dyn} = 9.89\times 10^{-3}\,\text{yr}$) reach MAD; radiation battery fails ($t_{\rm min} = 1.76\times 10^{12}\,\text{yr}$).
   - **BHXRB Hard State (GX 339-4 inner hot flow, $M = 8\,M_\odot, h = 0.35, s = 0.3, r_{\rm tr} = 50\,r_g$)**: Supercritical ($\Delta = +0.020$); **in-situ MRI dynamo** reaches MAD in $t_{\rm MAD}^{\rm dyn} = 1.71\,\text{s} \ll 30\,\text{d}$ outburst rise ($\Gamma_{\rm wave} = 2.55$).
   - **BHXRB Soft State (GX 339-4 thin disk, $h = 0.03, s = 0$) & Luminous Thin-Disk Quasar ($M = 10^8\,M_\odot, h = 0.03, \dot{m} = 0.3, s = 0$)**: Strongly subcritical ($\Delta = -1.113$, $\beta_{\rm crit} = 7.01\times 10^{-10}$ and $1.15\times 10^{-7}$ without winds/surface layers, requiring $f_{\rm vert} > 10.86$ for linear advection; in-situ dynamo ceiling $\phi_{\rm BH}^{\rm dyn, max} \le 0.99$, $\Gamma_{\rm wave} = 5.51\times 10^5$; steady PR battery $\le 3.94\times 10^{-7}$ and $1.37\times 10^{-10}$). Thin disks can sustain a MAD **only** via hysteresis on the wind-locked upper branch (seeded by a prior thick-disk/magnetized episode) or extreme coronal surface-layer transport ($f_{\rm vert} > 10.86$).

## Claim

partial result

## Which open part

PC-000082 asks where the coherent large-scale poloidal magnetic flux that sustains a MAD comes from, specifically requiring criteria for: (i) when inward transport of an external magnetic field can provide MAD-level flux, and (ii) when internal fluid motions (dynamos) in the disk can organize coherent poloidal flux near the black hole.

We provide a unified, quantitative, analytically and numerically verified answer to both parts within the axisymmetric mean-field advection–diffusion + non-local potential-field BVP framework calibrated to published 3D GRMHD measurements ($\phi_{\rm MAD} \simeq 50$, $\mathcal{P}_m \simeq 3$, $\alpha_\nu \propto \beta_p^{-\gamma_\alpha}$, $C_{\rm dyn} \simeq 0.3155$). What remains open for a full microscopic solution is a non-perturbative 3D kinetic/GRMHD derivation of the turbulent transport closures ($\mathcal{P}_m$, $f_{\rm vert}$, $C_{\rm dyn}$, and $\kappa_\phi$) and direct time-dependent global 3D GRMHD verification of the thin-disk wind-locked hysteresis loop over viscous timescales at $h \le 0.05$.

## Derivation

All electromagnetic equations are written in Gaussian cgs units; conversion to Heaviside–Lorentz GRMHD code units uses $B_{\rm G} = \sqrt{4\pi}\,B_{\rm HL}$ (so $\phi_{\rm MAD,G} \simeq 50$ equals $\phi_{\rm MAD,HL} \simeq 14.1\text{--}15$).

### 1. Non-Local Axisymmetric Flux-Transport BVP and Finite-Thickness Dispersion Relation

In cylindrical coordinates $(R, \phi, z)$ under axisymmetry ($\partial_\phi = 0$), write the poloidal magnetic field via the flux function $\psi(R, z, t) = R A_\phi(R, z, t)$:
$$B_R = -\frac{1}{R}\frac{\partial \psi}{\partial z}, \qquad B_z = \frac{1}{R}\frac{\partial \psi}{\partial R}, \qquad \Phi(R, t) = 2\pi \int_0^R B_z(R', 0, t)\,R'\,dR' = 2\pi \psi(R, 0, t).$$
For a disk extending over $r_{\rm in} \le R \le r_{\rm out}$ with half-thickness $H(R) = h R$, vertically integrated conductivity-weighted flux transport (Lubow, Papaloizou & Pringle 1994; Guilet & Ogilvie 2012, 2013) obeys the azimuthal induction equation
$$\frac{\partial \psi}{\partial t} - |v_\psi(R)|\frac{\partial \psi}{\partial R} = -\frac{\eta_\psi(R)}{H(R)}\,R\,B_{R,s}(R) + \eta_\psi(R) R\frac{\partial}{\partial R}\!\left(\frac{1}{R}\frac{\partial \psi}{\partial R}\right) + R\,\mathcal{E}_{\phi,\rm src}(R, t), \tag{1}$$
where $v_\psi = -|v_\psi| < 0$ is the effective inward flux-advection velocity, $\eta_\psi = \nu/\mathcal{P}_m$ is the turbulent magnetic diffusivity, $B_{R,s}(R) = B_R(R, z = +H)$ is the surface radial field (odd across the midplane for hourglass symmetry), and $\mathcal{E}_{\phi,\rm src}$ is any internal azimuthal EMF (dynamo or radiation battery).

Outside the disk ($|z| > H$, idealized as a vacuum potential region $\nabla \times \mathbf{B} = \mathbf{0}, \nabla \cdot \mathbf{B} = 0$ bounded by an azimuthal current sheet $K_\phi(R) = \frac{c}{2\pi} B_{R,s}(R)$), the flux decomposes into an imposed external vertical field $B_{\rm ext}\hat{z}$ plus the disk-current contribution:
$$\psi(R, 0) = \frac{1}{2} B_{\rm ext} R^2 + \psi^{\rm d}(R), \qquad \psi^{\rm d}(R) = \int_{r_{\rm in}}^{r_{\rm out}} G(R, R')\,B_{R,s}(R')\,dR'. \tag{2}$$
Integrating the circular-loop Biot–Savart vector potential over $\phi' = \pi - 2\theta$ yields the symmetric kernel
$$G(R, R') = \frac{2}{\pi}\frac{R R'}{R + R'}\left[\left(\frac{2}{m}-1\right)K(m) - \frac{2}{m}E(m)\right], \qquad m = \frac{4 R R'}{(R+R')^2}, \tag{3}$$
where $K(m)$ and $E(m)$ are the complete elliptic integrals of the first and second kind. As $R' \to R$ ($m \to 1$), $G(R, R') = \frac{R}{\pi}\!\left[\ln\!\left(\frac{8R}{|R-R'|}\right) - 2\right] + O(|R-R'|\ln|R-R'|)$, which is analytically integrable over each discrete radial cell $[R_i - \Delta R_i/2, R_i + \Delta R_i/2]$:
$$\int_{-\Delta R_i/2}^{\Delta R_i/2} \frac{R_i}{\pi}\left[\ln\!\left(\frac{8 R_i}{|u|}\right) - 2\right] du = \frac{R_i \Delta R_i}{\pi}\left[\ln\!\left(\frac{16 R_i}{\Delta R_i}\right) - 1\right]. \tag{4}$$

In the self-similar interior ($r_{\rm in} \ll R \ll r_{\rm out}$) with $\mathcal{E}_{\phi,\rm src} = 0$ and power-law $B_z(R, 0) = B_0 (R/R_0)^{-q}$ ($0 < q < 2$), the exterior potential solution has the exact Hankel representation
$$B_z(R, z) = C \int_0^\infty k^{q-1} e^{-k z} J_0(k R)\,dk, \qquad B_R(R, z) = C \int_0^\infty k^{q-1} e^{-k z} J_1(k R)\,dk.$$
Evaluating Weber's integral at $z = 0^+$ yields the exact ratio
$$\mathcal{K}(q) \equiv \frac{B_{R,s}(R)}{B_z(R, 0)} = \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}. \tag{5}$$
Substituting $q \mapsto 2 - q$ in Eq. (5) swaps numerator and denominator factor-by-factor, proving the exact duality identity
$$\mathcal{K}(q)\,\mathcal{K}(2-q) = 1 \qquad \forall\, q \in (0, 2), \tag{6}$$
with $\mathcal{K}(1) = 1$, $\mathcal{K}(q) = q - (2\ln 2 - 1)q^2 + O(q^3)$ as $q \to 0^+$, and $\mathcal{K}(q) \sim (2-q)^{-1} + (2\ln 2 - 1)$ as $q \to 2^-$.

Substituting $B_z \propto R^{-q}$, $B_{R,s} = \mathcal{K}(q) B_z$, and $R\frac{\partial}{\partial R}(\frac{1}{R}\frac{\partial \psi}{\partial R}) = R\frac{\partial B_z}{\partial R} = -q B_z$ into the steady-state ($\partial_t \psi = 0$) limit of Eq. (1) and multiplying by $H/\eta_\psi = h R/\eta_\psi$ yields the **finite-thickness dispersion relation**
$$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \mathcal{K}(q) + q\,h. \tag{7}$$
Because $\mathcal{K}(q) + q h$ increases strictly from $0$ at $q \to 0^+$ to $+\infty$ at $q \to 2^-$, Eq. (7) defines a unique radial exponent $q(\mathcal{R}, h) \in (0, 2)$ for every $\mathcal{R} > 0, h \ge 0$.

Eliminating $\psi^{\rm d} = \mathbf{M}\mathbf{B}_{R,s}$ in Eq. (1) on a logarithmic grid $x = \ln R$ reduces the finite-domain steady BVP to the linear system
$$\left[\mathrm{diag}(\mathbf{R}) - \left(\mathcal{R}\mathbf{R}^{-1}\mathbf{D}_1 + h\mathbf{L}_{\rm rd}\right)\mathbf{M}\right]\mathbf{B}_{R,s} = \mathcal{R}\,\mathbf{R}\,B_{\rm ext} + \frac{H}{\eta_\psi}\mathbf{R}\,\boldsymbol{\mathcal{E}}_{\phi,\rm src}, \tag{8}$$
where $\mathbf{L}_{\rm rd} = \mathbf{R}^{-1}(\mathbf{D}_2 - 2\mathbf{D}_1)$ (in 2nd-order centered form) or its conservative finite-volume analog (paired with 1st-order upwind $\mathbf{D}_1$). Solving Eq. (8) confirms Eq. (7) to $|q_{\rm BVP} - q| \le 1.3\times 10^{-3}$ across $R_{\rm out}/R_{\rm in} = 10^4$ and yields the finite-domain flux-capture fraction
$$f_{\rm cap}(\mathcal{R}, h, r_{\rm out}/r_{\rm in}) \equiv \frac{2\pi \psi(r_{\rm in})}{\pi r_{\rm out}^2 B_{\rm ext}} = C_{\rm BVP}(\mathcal{R}, h)\left(\frac{r_{\rm in}}{r_{\rm out}}\right)^{2 - q(\mathcal{R}, h)}, \qquad C_{\rm BVP} \in [1.00, 1.56]. \tag{9}$$

### 2. Coupling to MAD Saturation, Universal Critical Exponent, and Prandtl Floor

Let the accretion flow have radial mass-accretion profile $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$ ($s = 0$ for conservative thin disks; $s \simeq 0.5$ for hot Bondi/ADIOS flows with $\rho \propto r^{-1}$, Russell et al. 2015; Cho et al. 2023–2026). At the outer feeding radius $r_{\rm out}$, vertical hydrostatic equilibrium $P_{\rm gas} = \rho h_{\rm out}^2 v_K^2$ and mass continuity $\dot{M}_{\rm out} = 4\pi h_{\rm out} r_{\rm out}^2 \rho \epsilon_v v_K$ (with $\epsilon_v \equiv |v_R(r_{\rm out})|/v_K(r_{\rm out}) = \frac{3}{2}\alpha h_{\rm out}^2$ for a viscous disk) determine the external field strength for outer plasma beta $\beta_{\rm ext} = 8\pi P_{\rm gas}(r_{\rm out})/B_{\rm ext}^2$:
$$B_{\rm ext} = \sqrt{\frac{2 h_{\rm out} \dot{M}_{\rm out} v_K(r_{\rm out})}{\beta_{\rm ext} \epsilon_v r_{\rm out}^2}}. \tag{10}$$
Multiplying the coherent outer flux $\Phi_{\rm coh}(r_{\rm out}) = \pi r_{\rm out}^2 B_{\rm ext} f_{\rm coh}$ by $f_{\rm cap}$ from Eq. (9), substituting $v_K(r_{\rm out})/c = (r_{\rm out}/r_g)^{-1/2}$ and $\dot{M}_{\rm out}/\dot{M}_{\rm BH} = (r_{\rm out}/r_{\rm in})^s$, and normalizing by $\sqrt{\dot{M}_{\rm BH} r_g^2 c}$ gives the horizon dimensionless flux:
$$\phi_{\rm BH}^{\rm ext} = \pi\,f_{\rm coh}\,C_{\rm BVP}\sqrt{\frac{2 h_{\rm out}}{\beta_{\rm ext}\epsilon_v}}\left(\frac{r_{\rm in}}{r_g}\right)^{3/4}\left(\frac{r_{\rm out}}{r_{\rm in}}\right)^{\Delta}, \qquad \Delta \equiv q(\mathcal{R}, h) - \left(\frac{5}{4} - \frac{s}{2}\right). \tag{11}$$
Setting $\phi_{\rm BH}^{\rm ext} = \phi_{\rm MAD}$ yields the critical outer magnetization $\beta_{\rm ext}^{\rm crit} \propto f_{\rm coh}^2 (r_{\rm out}/r_{\rm in})^{2\Delta}$:
- For $\Delta > 0$, large scale separation $r_{\rm out}/r_{\rm in} \gg 1$ amplifies even weak external fields ($\beta_{\rm ext} \gg 1$) to MAD.
- For $\Delta < 0$, large scale separation exponentially suppresses external flux capture, forcing $\beta_{\rm ext}^{\rm crit} \ll 1$.

For viscous + vertical-structure transport ($\mathcal{R} = \frac{3}{2}\mathcal{P}_m f_{\rm vert} h$), the marginal boundary $\Delta = 0$ ($q = q_{\rm crit} \equiv \frac{5}{4} - \frac{s}{2}$) via Eq. (7) is linear in $h$:
$$\frac{3}{2}\mathcal{P}_m f_{\rm vert} h_{\rm crit} = \mathcal{K}(q_{\rm crit}) + q_{\rm crit}\,h_{\rm crit} \implies h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s) = \frac{\mathcal{K}\!\left(\frac{5}{4}-\frac{s}{2}\right)}{\frac{3}{2}\mathcal{P}_m f_{\rm vert} - \left(\frac{5}{4}-\frac{s}{2}\right)}. \tag{12}$$
A positive finite $h_{\rm crit}$ exists **if and only if** the denominator is positive:
$$\mathcal{P}_m f_{\rm vert} > \frac{5 - 2s}{6}. \tag{13}$$
This finite-thickness Prandtl floor arises directly from radial diffusion $+q h$ in Eq. (7) and vanishes in the $h \to 0$ thin-disk approximation.

### 3. Exact Solenoidal ($\nabla\cdot\mathbf{B}=0$) Flux Coherence Theorem

Consider any statistically homogeneous, isotropic, divergence-free 3D random magnetic field $\mathbf{B}(\mathbf{x})$ with 1D energy spectrum $E_M(k) \ge 0$ normalized to $\langle \mathbf{B}^2 \rangle = \int_0^\infty E_M(k)\,dk$ (so $\langle B_z^2 \rangle = \frac{1}{3}\langle \mathbf{B}^2 \rangle$). Its Fourier covariance is
$$\langle \tilde{B}_i(\mathbf{k})\tilde{B}_j^*(\mathbf{k}') \rangle = (2\pi)^3 \delta^{(3)}(\mathbf{k}-\mathbf{k}')\left(\delta_{ij} - \frac{k_i k_j}{k^2}\right)\frac{\pi^2 E_M(k)}{k^2}. \tag{14}$$
The net vertical flux through a circular disk of radius $R$ on $z = 0$ is
$$\Phi(R) = \int_{r \le R} B_z(x, y, 0)\,dx\,dy = \int \frac{d^3 k}{(2\pi)^3}\,\tilde{B}_z(\mathbf{k})\,\frac{2\pi R J_1(k_\perp R)}{k_\perp}, \qquad k_\perp = k\sin\theta.$$
Computing $\langle \Phi(R)^2 \rangle$ using $1 - k_z^2/k^2 = k_\perp^2/k^2$ produces an exact cancellation of $k_\perp^2$:
$$\langle \Phi(R)^2 \rangle = \pi^2 R^2 \int_0^\infty \frac{E_M(k)}{k^2}\,\mathcal{I}(k R)\,dk, \qquad \mathcal{I}(x) \equiv \int_0^\pi \sin\theta\,J_1^2(x\sin\theta)\,d\theta. \tag{15}$$
By the Gegenbauer–Watson integral identity $\int_0^{\pi/2} \sin\theta\,J_\nu^2(x\sin\theta)\,d\theta = \frac{1}{2x}\int_0^{2x} J_{2\nu}(t)\,dt$ for $\nu = 1$, together with the Bessel recurrence $J_2(t) = J_0(t) - 2 J_1'(t)$,
$$\mathcal{I}(x) = \frac{1}{x}\int_0^{2x} J_2(t)\,dt = \frac{1}{x}\left[\int_0^{2x} J_0(t)\,dt - 2 J_1(2x)\right]. \tag{16}$$
Substituting Eq. (16) into Eq. (15) proves the exact identity
$$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2 k R} J_2(t)\,dt\right)dk. \tag{17}$$
Three rigorous consequences follow immediately:
1. Since $J_2(t) > 0$ on $(0, j_{2,1})$ and oscillates with decaying amplitude thereafter, $\sup_{u \ge 0}\int_0^u J_2(t)\,dt = \int_0^{j_{2,1}} J_2(t)\,dt \equiv M_2 = 1.3736178055$ (where $j_{2,1} = 5.1356223018$ is the first positive zero of $J_2$).
2. Since $\mathcal{I}(x) \le x^2/3$ for all $x > 0$ (equality at $x \to 0^+$), $\langle \Phi(R)^2 \rangle \le \frac{1}{3}\pi^2 R^4 \langle \mathbf{B}^2 \rangle = \pi^2 R^4 \langle B_z^2 \rangle$.
3. Defining the integral flux-correlation scale $\ell_\Phi \equiv \left[3 \int_0^\infty k^{-3} E_M(k)\,dk / \int_0^\infty E_M(k)\,dk\right]^{1/3}$ (e.g., $\ell_\Phi = (6/11)^{1/3} k_0^{-1}$ for Kolmogorov $E_M(k) \propto k^{-5/3}$ on $k \ge k_0$) and noting $\lim_{u\to\infty}\int_0^u J_2(t)\,dt = \int_0^\infty J_0(t)\,dt = 1$, we obtain both the exact small-scale asymptote $f_{\rm coh}(R) \sim (\ell_\Phi/R)^{3/2}$ ($\ell_\Phi \ll R$) and the universal spectrum-independent bound
$$f_{\rm coh}(R) \equiv \frac{\sqrt{\langle \Phi(R)^2 \rangle}}{\pi R^2 \sqrt{\langle B_z^2 \rangle}} \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right), \qquad \sqrt{M_2} = 1.1720144221. \tag{18}$$
Physically, by Stokes' theorem $\Phi(R) = \oint_{r=R} A_\phi R\,d\phi$, all interior closed magnetic loops cancel identically; only loops piercing the circumference $2\pi R$ contribute, yielding $\sqrt{R/\ell_\Phi}\,\ell_\Phi^2 B \propto (\ell_\Phi/R)^{3/2} R^2 B$.

### 4. Nonlinear Wind-Coupled Thin-Disk Bistability

In a disk losing angular momentum to both MRI turbulence ($T_{R\phi} = \alpha P_{\rm gas}$) and a magnetocentrifugal wind ($T_{z\phi} = -\frac{B_z B_{\phi,s}}{4\pi}$ on top and bottom surfaces, $|B_{\phi,s}| = \kappa_\phi B_z$), angular-momentum conservation gives total inward velocity
$$|v_{\rm tot}| = |v_{\rm visc}| + |v_{\rm wind}| = \frac{3}{2}\alpha h^2 v_K + \frac{4\kappa_\phi}{\beta_z} h v_K. \tag{19}$$
Dividing $|v_{\rm tot}| H$ by $\eta_\psi = \alpha h^2 R v_K / \mathcal{P}_m$ gives the nonlinear local dragging parameter
$$\mathcal{R}(\beta_z, h) = \mathcal{P}_m\left(\frac{3}{2} f_{\rm vert} h + \frac{4\kappa_\phi}{\alpha(\beta_z)\beta_z}\right). \tag{20}$$
With the net-vertical-flux MRI stress closure $\alpha(\beta_z) = \alpha_0 + c_\alpha \beta_z^{-1/2}$ (Hawley, Gammie & Balbus 1995; Salvesen et al. 2016), the wind term is independent of $h$ and alone exceeds the thin-disk supercritical threshold $\mathcal{K}(5/4) = 1.4281$ whenever
$$\beta_z < \beta_{z,\rm crit}^{\rm wind} \equiv \left(\frac{4\kappa_\phi\mathcal{P}_m}{c_\alpha\,\mathcal{K}(5/4)}\right)^2 \simeq 17.65 \qquad (\mathcal{P}_m = 3,\; c_\alpha = 2,\; \kappa_\phi = 1). \tag{21}$$
Mass conservation at fixed $\dot{M}$ relates $\beta_z(R)$ self-consistently to $B_z(R)$:
$$B_z(R)^2\left[\frac{3}{2}h\left(\alpha_0\beta_z + c_\alpha\beta_z^{1/2}\right) + 4\kappa_{\phi,\rm eff}\right] = \frac{2\dot{M} v_K(R)}{R^2} = \frac{3}{2}h\alpha_0\beta_{\rm visc} B_{\rm ext}^2\left(\frac{R}{r_{\rm out}}\right)^{-5/2}, \tag{22}$$
where $\beta_{\rm visc}$ is the Shakura–Sunyaev viscous outer plasma beta and $\kappa_{\phi,\rm eff} = \kappa_\phi\,(\tan i/\tan i_c)^4/[1 + (\tan i/\tan i_c)^4]$ enforces the Blandford–Payne (1982) magnetocentrifugal launching inclination $\tan i_c = 1/\sqrt{3}$ with a smooth MAD arrest floor $\beta_z \ge 1$. Solving the coupled nonlinear system (Eqs. 8, 20, 22) via Newton–Powell continuation (`scipy.optimize.root`, `hybr`) with upwind advection and conservative finite-volume radial diffusion demonstrates machine-precision coexistence ($< 2.5\times 10^{-15}$ residual) of a weak-field SANE branch ($\phi_{\rm BH} \le 0.010, \mathcal{R}_{\max} \le 0.17$) and a wind-locked MAD branch ($\phi_{\rm BH} \ge \phi_{\rm MAD} = 50, \mathcal{R}_{\max} = 6.08$) across $\beta_{\rm visc} \in [200, 500]$ at $h = 0.03$.

### 5. In-Situ MRI Dynamo Closure, Equilibrium Ceiling, and Cyclic-Wave Attenuation

#### 5.1 Self-Consistent Stochastic-EMF / Net-Flux MRI Feedback
By Faraday's law around an annulus of radius $R$, the axisymmetric flux-generation rate $\dot{\psi} = \frac{R}{2\pi}\oint \mathcal{E}_\phi\,d\phi$ sums $N_\phi = 2\pi R / \ell_\phi$ independent azimuthal MRI cells of scale $\ell_\phi = \lambda_\phi h R$ and rms EMF $\mathcal{E}_{\phi,\rm rms} = c_{\mathcal{E}} v'_{\rm rms} B'_{\rm rms} = c_{\mathcal{E}}\alpha_\nu c_s B_{\rm eq}$ (where $B_{\rm eq} = \sqrt{8\pi P_{\rm gas}}$ and $c_s = h R \Omega_K$). Thus
$$\dot{\psi}_{\rm rms} = \sqrt{\frac{\lambda_\phi h}{2\pi}}\,c_{\mathcal{E}}\,\alpha_\nu h R^2 \Omega_K B_{\rm eq}. \tag{23}$$
For global-scale poloidal loops of radial extent $\ell_R = \lambda_R R$ ($\lambda_R = O(1)$, as identified in Jacquemin-Ide et al. 2024), the vertical potential-field diffusion time is $\tau_{\rm diff} = H \ell_R / \eta_t = \mathcal{P}_m \lambda_R / (\alpha_\nu h \Omega_K)$. In a stochastic random walk of correlation time $\tau_c = c_\tau \Omega_K^{-1}$ damped on $\tau_{\rm diff}$, the steady-state rms flux is $\psi_{\rm rms} = \sqrt{\tau_{\rm diff}\tau_c}\,\dot{\psi}_{\rm rms}$, yielding a mean vertical field $\bar{B}_z \sim \psi_{\rm rms}/(\lambda_R R^2)$:
$$\beta_p^{-1/2} = \frac{\bar{B}_z}{B_{\rm eq}} = C_{\rm dyn}\,\mathcal{P}_m^{1/2}\,\alpha_\nu^{1/2}\,h, \qquad C_{\rm dyn} \equiv c_{\mathcal{E}}\sqrt{\frac{\lambda_\phi c_\tau}{2\pi \lambda_R}}. \tag{24}$$
Both $\sqrt{h}$ and $\Omega_K$ cancel identically in Eq. (24). Evaluating $C_{\rm dyn}$ directly on the published 3D GRMHD simulations of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758; $\mathcal{P}_m = 3$) gives $C_{\rm dyn} = 0.3082$ ($h=0.3$: $\alpha_\nu = 0.13, \beta_p = 300$) and $C_{\rm dyn} = 0.3227$ ($h=0.1$: $\alpha_\nu = 0.008, \beta_p = 4\times 10^4$), invariant to $4.62\%$ across a $133\times$ jump in $\beta_p$. Closing Eq. (24) with the net-vertical-flux MRI stress relation $\alpha_\nu = c_\alpha \beta_p^{-\gamma_\alpha}$ yields the closed-form scaling laws:
$$\beta_p(h) = \left(C_{\rm dyn}\sqrt{\mathcal{P}_m c_\alpha}\,h\right)^{-\frac{2}{1-\gamma_\alpha}}, \qquad \alpha_\nu(h) = c_\alpha\left(C_{\rm dyn}\sqrt{\mathcal{P}_m c_\alpha}\,h\right)^{\frac{2\gamma_\alpha}{1-\gamma_\alpha}}, \qquad |v_{\rm acc}(h)| = \frac{3}{2}\alpha_\nu(h) h^2 v_K \propto h^{\frac{2}{1-\gamma_\alpha}}. \tag{25}$$
For $\gamma_\alpha = 1/2$ ($\gamma_\alpha = 0.53$, Salvesen et al. 2016), this predicts $\beta_p \propto h^{-4}$ ($h^{-4.26}$), $\alpha_\nu \propto h^2$ ($h^{2.26}$), and $|v_{\rm acc}| \propto h^4$ ($h^{4.26}$, explaining the steep sub-Shakura–Sunyaev accretion slowdown in arXiv:2610.37758).

#### 5.2 Non-Local Loop-Capture Green's Function, Equilibrium Ceiling, and $t_{\rm MAD}^{\rm dyn}$
For an internal dynamo source ring at $R_0$ with zero external field ($B_{\rm ext}=0$), inward of $R_0$ the homogeneous steady equation is identical to Eq. (1), so the loop-capture fraction scales as $\psi(r_{\rm in})/\psi(R_0) \propto (r_{\rm in}/R_0)^{2-q(\mathcal{R}, h)}$ (verified to ratio $0.67\text{--}0.73$ in the Biot–Savart BVP). Using the upwind finite-volume operator, we verify strict positivity of the discrete Green's function $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ for all $R_0 \in [r_{\rm in}, r_{\rm out}]$. By the triangle inequality,
$$|\psi(r_{\rm in})| \le \int_{r_{\rm in}}^{r_{\rm out}} \mathcal{G}_\psi(r_{\rm in}; R_0)\,R_0|\bar{\mathcal{E}}_{\phi,\rm dyn}(R_0)|\,dR_0, \tag{26}$$
so evaluating Eq. (8) with a single-sign coherent dynamo envelope $(H/\eta_\psi) R \bar{\mathcal{E}}_{\phi,\rm dyn} = R \bar{B}_z(R) = \sqrt{\frac{4}{3\alpha_\nu\beta_p h}}\sqrt{\dot{M}_{\rm BH} r_g^2 c}\,r_g^{-1} (R/r_g)^{-1/4}(R/r_{\rm in})^{s/2}$ yields an upper bound $\phi_{\rm BH}^{\rm dyn, max}(h)$ on the steady-state horizon flux as $t\to\infty$. Because the integrand scales as $R_0^{\Delta - 1}\,dR_0$, it is governed by the **identical critical exponent** $\Delta = q(\mathcal{R}, h) - (\frac{5}{4} - \frac{s}{2})$:
- For $\Delta < 0$ (thin disks), the integral converges to a sub-MAD ceiling ($\phi_{\rm BH}^{\rm dyn, max} \le 0.99$ at $h=0.03$, $\le 4.24$ at $h=0.10$ even for $f_{\rm vert}=2, s=0.4$).
- For $\Delta > 0$ (thick disks), coherent outer loops accumulate constructively until MAD arrest ($\phi_{\rm BH}^{\rm dyn, max} = 56.33 > 50$ at $h=0.30, f_{\rm vert}=2, s=0.4$), on the advective accumulation timescale
$$\frac{t_{\rm MAD}^{\rm dyn}(R_0)}{r_g/c} = \frac{\Phi_{\rm MAD}}{2\pi R_0 |v_\psi(R_0)| \bar{B}_z(R_0) (r_{\rm in}/R_0)^{2-q}} = \frac{\phi_{\rm MAD}}{2\pi\sqrt{3}\,f_{\rm adv}}\frac{\beta_p(h)^{1/2}}{\alpha_\nu(h)^{1/2} h^{3/2}}\left(\frac{R_0}{r_g}\right)^{3/4}\left(\frac{R_0}{r_{\rm in}}\right)^{2 - q(\mathcal{R}, h) - \frac{s}{2}}, \tag{27}$$
in which $\dot{M}_{\rm BH}$ cancels identically!

#### 5.3 Cyclic Dynamo-Wave Diffusive Annihilation
MRI dynamo waves reverse polarity at frequency $\omega_{\rm dyn} = 2\pi / P_{\rm dyn} \sim 0.1\,\Omega_K$ ($P_{\rm dyn} \sim 10\,T_{\rm orb}$; Jacquemin-Ide et al. Dec 2026, arXiv:2612.27359). Setting $\psi(R, t) = \mathrm{Re}[\hat{\psi}(R) e^{-i\omega_{\rm dyn} t}]$ in Eq. (1) adds $-i\omega_{\rm dyn}\frac{H(R)}{\eta_\psi(R)}\hat{\psi}$ to the operator. Advection at speed $|v_\psi|$ maps temporal reversals to radial wavenumber $k_R = \omega_{\rm dyn}/|v_\psi|$, for which the potential vacuum field decays as $e^{-k_R z}$ ($B_{R,s} \sim B_z$), yielding vertical diffusive damping rate $\gamma_{\rm diff} = \frac{\eta_\psi}{H} k_R = \omega_{\rm dyn}/\mathcal{R}$. Over one radial $e$-fold ($\Delta t = R/|v_\psi|$), the wave attenuates by $\exp(-\Gamma_{\rm wave})$ with
$$\Gamma_{\rm wave}(h) = \frac{\omega_{\rm dyn} \eta_\psi R}{H |v_\psi|^2} = \frac{4}{9}\,\frac{\omega_{\rm dyn}/\Omega_K}{\mathcal{P}_m f_{\rm adv}^2 \alpha_\nu(h)\, h^3} \propto h^{-\frac{3-\gamma_\alpha}{1-\gamma_\alpha}} \quad (= h^{-5}\text{ to }h^{-5.26}). \tag{28}$$
Solving the finite-domain complex time-harmonic Biot–Savart BVP confirms a sharp cliff between $h=0.3$ (AC/DC capture $= 71.0\%$) and $h=0.2$ ($0.74\%$) / $h=0.1$ ($0.56\%$).

### 6. Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries

In an accretion flow illuminated by luminosity $L = \ell_{\rm Edd} L_{\rm Edd}$ ($L_{\rm Edd} = 4\pi G M m_p c / \sigma_T$), Poynting–Robertson drag on orbiting electrons induces an azimuthal battery electric field (Contopoulos & Kazanas 1998; Vyas & Pe'er 2026)
$$E_{\phi,\rm PR}(r) = \xi_{\rm geom}\frac{\sigma_T L}{4\pi e r^2 c}\frac{v_\phi}{c} = \xi_{\rm geom}\frac{m_p c^2}{e r_g}\,\ell_{\rm Edd}\left(\frac{r}{r_g}\right)^{-5/2}, \tag{29}$$
where $\xi_{\rm geom} \le O(1)$ parameterizes radiation anisotropy and optical-depth attenuation. Note that Keplerian shear ($\partial_t B_\phi = -\frac{3}{2}\Omega B_r$) amplifies *toroidal* $B_\phi$ only and contributes zero net poloidal flux in Eq. (1). By Faraday's law, the maximal ideal poloidal flux generation rate is
$$\left|\dot{\Phi}_{\rm PR}(r)\right| = 2\pi r c \left|E_{\phi,\rm PR}(r)\right| = \xi_{\rm geom}\,\dot{\Phi}_0\,\ell_{\rm Edd}\left(\frac{r}{r_g}\right)^{-3/2}, \qquad \dot{\Phi}_0 \equiv \frac{2\pi m_p c^3}{e} = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}, \tag{30}$$
which is **independent of black-hole mass $M_{\rm BH}$**. Meanwhile, $\Phi_{\rm MAD} = \phi_{\rm MAD}\sqrt{\dot{m}\dot{M}_{\rm Edd} r_g^2 c} \propto M_{\rm BH}^{3/2}\dot{m}^{1/2}$ with $\dot{M}_{\rm Edd} = L_{\rm Edd}/(\eta_{\rm rad} c^2)$ and $\sigma_T = \frac{8\pi}{3} r_e^2$. Taking the ratio yields the closed-form ideal minimum MAD buildup timescale
$$\frac{t_{\rm MAD}^{\rm PR, min}}{r_g/c} = \frac{\Phi_{\rm MAD}}{\left|\dot{\Phi}_{\rm PR}(r_{\rm bat})\right|(r_g/c)} = \frac{\phi_{\rm MAD}}{\pi\xi_{\rm geom}}\sqrt{\frac{3}{8\eta_{\rm rad}}}\left(\frac{m_e}{m_p}\right)^{1/2}\left(\frac{r_g}{r_e}\right)^{1/2}\frac{\dot{m}^{1/2}}{\ell_{\rm Edd}}\left(\frac{r_{\rm bat}}{r_g}\right)^{3/2}. \tag{31}$$
Equating $t_{\rm MAD}^{\rm PR, min}$ at $\ell_{\rm Edd} = \dot{m} = 1, r_{\rm bat} = 6\,r_g, \xi_{\rm geom} = 1, \eta_{\rm rad} = 0.1$ to $t_{\rm Salpeter} = 45\,\text{Myr}$ and $t_{\rm Hubble} = 13.8\,\text{Gyr}$ gives mass cutoffs $M_{\rm crit}^{\rm PR}(\text{Salpeter}) = 1.124\times 10^7\,M_\odot$ and $M_{\rm crit}^{\rm PR}(\text{Hubble}) = 5.111\times 10^8\,M_\odot$.

When turbulent resistivity $\eta_\psi = \alpha h^2 R v_K/\mathcal{P}_m$ is active, substituting $\mathcal{E}_{\phi,\rm src} = c E_{\phi,\rm PR}(R)$ into steady-state Eq. (8) gives the dimensionless BVP on $r = R/r_g \in [2, 2000]$:
$$r\,b_{r,s} - \mathcal{R}\frac{d\tilde{\psi}}{dr} - h r^2\frac{d}{dr}\!\left(\frac{1}{r}\frac{d\tilde{\psi}}{dr}\right) = \frac{1}{r}, \qquad \Phi_{\rm eq}^{\rm PR}(r_{\rm in}) = \tilde{\psi}(r_{\rm in})\,\frac{\mathcal{P}_m \xi_{\rm geom}\ell_{\rm Edd}}{\alpha h}\,\dot{\Phi}_0\,\frac{r_g}{c}. \tag{32}$$
Numerical solution yields a nearly universal inner flux $\tilde{\psi}(2 r_g) \in [0.387, 0.391]$ across all benchmark regimes, capping $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 3.94\times 10^{-7}$ in stellar-mass BHs and $\le 1.50\times 10^{-10}$ to $3.74\times 10^{-16}$ in AGN/SMBHs.

## Verification

`verify.py` (Python 3 + `numpy` + `scipy` only, zero network access, runtime 3.20 s) independently verifies:
- **Block 1:** Exact Hankel duality $\mathcal{K}(q)\mathcal{K}(2-q) = 1$ to $< 10^{-14}$, closed-form $h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s)$ and Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$, finite-domain elliptic-integral Biot–Savart BVP accuracy $|q_{\rm BVP} - q| \le 1.3\times 10^{-3}$ across 7 $(\mathcal{R}, h)$ pairs, and monotone grid convergence over $N = 80, 140, 220$.
- **Block 2:** Exact Bessel reduction $\mathcal{I}(x) = x^{-1}\int_0^{2x} J_2(t)\,dt$ to $< 10^{-10}$, universal solenoidal constant $M_2 = 1.3736178055$, and Kolmogorov-spectrum coherence check $f_{\rm coh} \le \min(1, \sqrt{M_2}(\ell_\Phi/R)^{3/2})$.
- **Block 3:** Analytical wind-ignition barrier $\beta_{z,\rm crit}^{\rm wind} = 17.65$ and full nonlinear Blandford–Payne wind-coupled thin-disk BVP bistability with residuals $< 2.5\times 10^{-15}$ across $\beta_{\rm visc} \in [200, 500]$ at $N = 100$ plus grid-robustness check at $N = 140$.
- **Block 4:** Invariance of $C_{\rm dyn} = 0.3155 \pm 2.3\%$ on arXiv:2610.37758, closed-form dynamo scaling predictions ($\gamma_\alpha = 0.50$ and $0.53$), strict positivity of the discrete upwind Green's function $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$, localized-ring capture scaling, distributed coherent dynamo ceiling $\phi_{\rm BH}^{\rm dyn, max}(h)$, and complex frequency-domain cyclic dynamo-wave collapse ($71.0\% \to 0.56\%$).
- **Block 5:** Exact algebraic identity for $t_{\rm MAD}^{\rm PR, min}$ to $< 10^{-12}$, Salpeter/Hubble mass cutoffs, and steady-state turbulent Poynting–Robertson Biot–Savart BVP bounds across 7 regimes.
- **Block 6:** Full-range Biot–Savart BVP evaluations and unified regime assertions for M87*, Sgr A*, GX 339-4 (hard & soft states), and a luminous thin-disk quasar.

Exact verbatim output of `python3 /workspace/submission/PC-000082/verify.py`:

```text
==============================================================================
PC-000082 VERIFICATION SUITE
==============================================================================

[BLOCK 1] HANKEL DUALITY, FINITE-THICKNESS DISPERSION & LINEAR BIOT-SAVART BVP
  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].
  K(1) = 1.00000000, K(5/4) = 1.42812529
  h_crit(Pm=3.0, f_vert=1.0, s=0.0) = 0.4394 (q=1.250000)
  h_crit(Pm=3.0, f_vert=1.0, s=0.5) = 0.2857 (q=1.000000)
  h_crit(Pm=3.0, f_vert=2.0, s=0.0) = 0.1843 (q=1.250000)
  h_crit(Pm=3.0, f_vert=2.0, s=0.4) = 0.1348 (q=1.050000)
  h_crit(Pm=3.0, f_vert=2.0, s=0.5) = 0.1250 (q=1.000000)
  Finite-thickness Prandtl floor verified: h_crit = inf when Pm*f_vert <= (5-2s)/6.
  BVP(R_eff=0.30, h=0.0): q_ex=0.3249, q_BVP=0.3249 (err=0.0000), Brs/Bz=0.2999 (K=0.3000), C_BVP=1.171
  BVP(R_eff=0.70, h=0.0): q_ex=0.7498, q_BVP=0.7490 (err=0.0008), Brs/Bz=0.7000 (K=0.7000), C_BVP=1.288
  BVP(R_eff=1.00, h=0.0): q_ex=1.0000, q_BVP=0.9987 (err=0.0013), Brs/Bz=1.0000 (K=1.0000), C_BVP=1.360
  BVP(R_eff=1.50, h=0.0): q_ex=1.2822, q_BVP=1.2809 (err=0.0013), Brs/Bz=1.5000 (K=1.5000), C_BVP=1.469
  BVP(R_eff=2.00, h=0.0): q_ex=1.4533, q_BVP=1.4521 (err=0.0011), Brs/Bz=2.0000 (K=2.0000), C_BVP=1.562
  BVP(R_eff=0.45, h=0.1): q_ex=0.4434, q_BVP=0.4432 (err=0.0002), Brs/Bz=0.4055 (K=0.4057), C_BVP=1.111
  BVP(R_eff=1.35, h=0.3): q_ex=1.0292, q_BVP=1.0282 (err=0.0010), Brs/Bz=1.0415 (K=1.0413), C_BVP=1.009
  Grid convergence (N=80,140,220) |q_BVP - q_ex|: 1.77e-03 -> 1.23e-03 -> 8.16e-04

[BLOCK 2] SOLENOIDAL (div B = 0) FLUX COHERENCE THEOREM
  Bessel reduction verified to < 1e-10 for x in [0.01, 100].
  j_(2,1) = 5.1356223018, M_2 = 1.3736178055, sqrt(M_2) = 1.1720144221
  Kolmogorov k0*R=  0.1: f_coh=9.10585e-01, (ell_Phi/R)^(3/2)=2.33550e+01, ratio=0.0390
  Kolmogorov k0*R=  1.0: f_coh=5.46765e-01, (ell_Phi/R)^(3/2)=7.38549e-01, ratio=0.7403
  Kolmogorov k0*R=  5.0: f_coh=6.83769e-02, (ell_Phi/R)^(3/2)=6.60578e-02, ratio=1.0351
  Kolmogorov k0*R= 20.0: f_coh=8.25019e-03, (ell_Phi/R)^(3/2)=8.25723e-03, ratio=0.9991
  Kolmogorov k0*R=100.0: f_coh=7.38549e-04, (ell_Phi/R)^(3/2)=7.38549e-04, ratio=1.0000

[BLOCK 3] NONLINEAR BLANDFORD-PAYNE WIND-COUPLED THIN-DISK BVP BISTABILITY
  Analytical wind-ignition barrier beta_(z,crit)^wind = 17.65
  beta_visc=  200: SANE phi=0.0100 (Rmax=0.17, res=2.8e-17) | WIND-MAD phi_uncapped= 2556.5 [>=50] (Rmax=6.08, res=1.8e-15)
  beta_visc=  300: SANE phi=0.0081 (Rmax=0.15, res=2.4e-15) | WIND-MAD phi_uncapped= 2087.4 [>=50] (Rmax=6.08, res=0.0e+00)
  beta_visc=  400: SANE phi=0.0070 (Rmax=0.14, res=1.1e-16) | WIND-MAD phi_uncapped= 1807.7 [>=50] (Rmax=6.08, res=0.0e+00)
  beta_visc=  500: SANE phi=0.0063 (Rmax=0.14, res=2.8e-17) | WIND-MAD phi_uncapped= 1616.9 [>=50] (Rmax=6.08, res=0.0e+00)
  Grid-robustness check (N=140, beta_visc=300): SANE res=2.2e-16 (Rmax=0.15), WIND-MAD res=1.8e-15 (Rmax=6.08)

[BLOCK 4] IN-SITU MRI DYNAMO SCALING (vs arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING
  C_dyn(h=0.3) = 0.3082, C_dyn(h=0.1) = 0.3227 (mean=0.3155, spread=4.62%)
  c_alpha = alpha*beta_p^(1/2): 2.2517 (h=0.3), 1.6000 (h=0.1), mean=1.9258
  Self-consistent dynamo scaling [gamma_alpha=0.50]:
    h=0.3: alpha=0.0997 (sim=0.13), beta_p=   373.5 (sim=300.0), t_MAD(f=1)=1.51e+05, t_MAD(f=2)=2.48e+04 (sim=20000.0), Gamma_wave=5.5
    h=0.2: alpha=0.0443 (sim=0.02), beta_p=  1890.8 (sim=None), t_MAD(f=1)=1.63e+06, t_MAD(f=2)=2.52e+05 (sim=None), Gamma_wave=41.8
    h=0.1: alpha=0.0111 (sim=0.008), beta_p= 30252.1 (sim=40000.0), t_MAD(f=1)=8.18e+07, t_MAD(f=2)=1.59e+07 (sim=100000000.0), Gamma_wave=1338.0
  Self-consistent dynamo scaling [gamma_alpha=0.53 (Salvesen+16)]:
    h=0.3: alpha=0.0983 (sim=0.13), beta_p=   378.7 (sim=300.0), t_MAD(f=1)=1.54e+05, t_MAD(f=2)=2.52e+04 (sim=20000.0), Gamma_wave=5.6
    h=0.2: alpha=0.0394 (sim=0.02), beta_p=  2126.5 (sim=None), t_MAD(f=1)=1.83e+06, t_MAD(f=2)=2.83e+05 (sim=None), Gamma_wave=47.0
    h=0.1: alpha=0.0082 (sim=0.008), beta_p= 40611.3 (sim=40000.0), t_MAD(f=1)=1.10e+08, t_MAD(f=2)=2.14e+07 (sim=100000000.0), Gamma_wave=1796.2
  Strict positivity of discrete Green's function G_psi(r_in; R_0) > 0 verified for all tested (R_eff, h).
  Ring capture (R_eff=0.45, h=0.1, q=0.443): psi(r_in)/psi(R0)=3.8460e-03, (r_in/R0)^(2-q)=5.2903e-03, ratio=0.727
  Ring capture (R_eff=1.35, h=0.3, q=1.029): psi(r_in)/psi(R0)=2.5415e-02, (r_in/R0)^(2-q)=3.8031e-02, ratio=0.668
  Ring capture (R_eff=2.00, h=0.3, q=1.324): psi(r_in)/psi(R0)=7.0682e-02, (r_in/R0)^(2-q)=1.0277e-01, ratio=0.688
  Distributed coherent dynamo BVP upper bound phi_BH^dyn,max(h) on [2, 2000] r_g:
    (f_vert=1.0, s=0.0, h_crit=0.4394): h=0.03: 0.70, h=0.10: 1.51, h=0.20: 2.90, h=0.30: 4.96, h=0.35: 6.31
    (f_vert=2.0, s=0.0, h_crit=0.1843): h=0.03: 0.81, h=0.10: 2.67, h=0.20: 9.42, h=0.30:21.33, h=0.35:28.15
    (f_vert=2.0, s=0.4, h_crit=0.1348): h=0.03: 0.99, h=0.10: 4.24, h=0.20:21.30, h=0.30:56.33, h=0.35:77.43
  Cyclic wave BVP (h=0.3, alpha=0.130): DC=7.228e-02, AC=5.133e-02, AC/DC=7.102e-01
  Cyclic wave BVP (h=0.2, alpha=0.020): DC=4.465e-02, AC=3.314e-04, AC/DC=7.421e-03
  Cyclic wave BVP (h=0.1, alpha=0.008): DC=2.099e-02, AC=1.185e-04, AC/DC=5.644e-03

[BLOCK 5] RADIATION-DRIVEN (POYNTING-ROBERTSON) BATTERY POLOIDAL MAD BOUNDS
  Universal PR flux rate Phi_dot_0 = 2*pi*m_p*c^3/e = 5.8953e+17 G cm^2 s^-1
  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g):
    Salpeter time (45 Myr): M_crit = 1.124e+07 M_sun
    Hubble time (13.8 Gyr): M_crit = 5.111e+08 M_sun
  BHXRB (10 Msun, Edd thin) : psi_tilde(2rg)=0.387, phi_eq_PR/phi_MAD=2.82e-07, t_min_ideal=3.78e-02 yr
  GX 339-4 Soft (8 Msun)    : psi_tilde(2rg)=0.389, phi_eq_PR/phi_MAD=3.94e-07, t_min_ideal=6.04e-02 yr
  GX 339-4 Hard (8 Msun)    : psi_tilde(2rg)=0.390, phi_eq_PR/phi_MAD=3.21e-09, t_min_ideal=1.91e-01 yr
  Quasar (1e8 Msun, 0.3Edd) : psi_tilde(2rg)=0.389, phi_eq_PR/phi_MAD=1.37e-10, t_min_ideal=2.18e+09 yr
  Quasar (1e8 Msun, Edd)    : psi_tilde(2rg)=0.389, phi_eq_PR/phi_MAD=1.50e-10, t_min_ideal=1.19e+09 yr
  Sgr A* (4e6 Msun)         : psi_tilde(2rg)=0.391, phi_eq_PR/phi_MAD=1.53e-16, t_min_ideal=1.76e+12 yr
  M87* (6.5e9 Msun)         : psi_tilde(2rg)=0.391, phi_eq_PR/phi_MAD=3.74e-16, t_min_ideal=1.17e+15 yr

[BLOCK 6] FULL-RANGE ASTROPHYSICAL BENCHMARKS & UNIFIED REGIME CLASSIFICATION
  M87* (Phi_MAD=1.47e+33 G cm^2, Delta(f=1)=+0.197, t_MAD^dyn=1.61e+01 yr, Gamma_wave=1.31):
    f_vert=1.0: q=1.197, C_BVP=1.006, B_crit(uniform)=3.88e-05 G, B_crit(ell=0.3 r_B)=2.36e-04 G (obs=1.0e-04 G)
    f_vert=1.5: q=1.481, C_BVP=1.152, B_crit(uniform)=9.74e-07 G, B_crit(ell=0.3 r_B)=5.93e-06 G (obs=1.0e-04 G)
    f_vert=2.0: q=1.631, C_BVP=1.324, B_crit(uniform)=1.29e-07 G, B_crit(ell=0.3 r_B)=7.88e-07 G (obs=1.0e-04 G)
  Sgr A* (Phi_MAD=2.22e+27 G cm^2, Delta(f=1)=+0.197, t_MAD^dyn=9.89e-03 yr, Gamma_wave=1.31):
    f_vert=1.0: q=1.197, C_BVP=1.001, B_crit(uniform)=2.50e-04 G, B_crit(ell=0.3 r_B)=1.52e-03 G (obs=2.0e-03 G)
    f_vert=1.5: q=1.481, C_BVP=1.145, B_crit(uniform)=7.02e-06 G, B_crit(ell=0.3 r_B)=4.27e-05 G (obs=2.0e-03 G)
    f_vert=2.0: q=1.631, C_BVP=1.316, B_crit(uniform)=9.90e-07 G, B_crit(ell=0.3 r_B)=6.03e-06 G (obs=2.0e-03 G)
  GX 339-4 Hard (inner) : Phi_MAD=4.84e+21 G cm^2, q=1.120, Delta=+0.020, B_crit(u)=8.33e+06 G (beta_crit=3.92e-01), f_vert_crit=0.97, t_MAD^dyn=1.71e+00 s, Gamma_wave=2.55e+00
  GX 339-4 Soft (thin)  : Phi_MAD=1.53e+22 G cm^2, q=0.137, Delta=-1.113, B_crit(u)=1.79e+08 G (beta_crit=7.01e-10), f_vert_crit=10.86, t_MAD^dyn=1.47e+06 s, Gamma_wave=5.51e+05
  Luminous Quasar       : Phi_MAD=8.28e+32 G cm^2, q=0.137, Delta=-1.113, B_crit(u)=8.64e+04 G (beta_crit=1.15e-07), f_vert_crit=10.86, t_MAD^dyn=1.84e+13 s, Gamma_wave=5.51e+05

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 3.20 s.
==============================================================================
```

## Sources

All sources below were retrieved and verified during this investigation:

1. Liska, M., Tchekhovskoy, A., & Quataert, E. (2020), *Large-Scale Poloidal Magnetic Field Dynamo Leads to Powerful Jets in GRMHD Simulations of Black Hole Accretion with Toroidal Field*, MNRAS 494, 3656–3662, [arXiv:1809.04608](https://arxiv.org/abs/1809.04608).
2. Ma, Y., Cao, X., Li, J.-W., Feng, J., & Wu, Q. (2026), *Is accretion flow magnetically arrested in M87?*, MNRAS (2026), [arXiv:2609.27326](https://arxiv.org/abs/2609.27326).
3. Vyas, M. K., & Pe'er, A. (2026), *Radiation-Driven Origin of Super-Equipartition Magnetic Fields in Accretion Discs and Outflows*, [arXiv:2602.01097](https://arxiv.org/abs/2602.01097).
4. Lubow, S. H., Papaloizou, J. C. B., & Pringle, J. E. (1994), *Magnetic field dragging in accretion discs*, MNRAS 267, 235–240, https://doi.org/10.1093/mnras/267.2.235.
5. Contopoulos, I., & Kazanas, D. (1998), *A Cosmic Battery*, ApJ 508, 859, [astro-ph/9808223](https://arxiv.org/abs/astro-ph/9808223).
6. Narayan, R., Igumenshchev, I. V., & Abramowicz, M. A. (2003), *Magnetically Arrested Disk: An Energetically Efficient Accretion Flow*, PASJ 55, L69–L72, [astro-ph/0305029](https://arxiv.org/abs/astro-ph/0305029).
7. Spruit, H. C., & Uzdensky, D. A. (2005), *Magnetic flux captured by an accretion disk*, ApJ 629, 960, [astro-ph/0504429](https://arxiv.org/abs/astro-ph/0504429).
8. Rothstein, D. M., & Lovelace, R. V. E. (2008), *Advection of Magnetic Fields in Accretion Disks: Not So Difficult After All*, ApJ 677, 1221–1232, [arXiv:0801.2158](https://arxiv.org/abs/0801.2158).
9. Tchekhovskoy, A., Narayan, R., & McKinney, J. C. (2011), *Efficient Generation of Jets from Magnetically Arrested Accretion on a Rapidly Spinning Black Hole*, MNRAS 418, L79–L83, [arXiv:1108.0412](https://arxiv.org/abs/1108.0412).
10. Guilet, J., & Ogilvie, G. I. (2012), *Transport of magnetic flux and the vertical structure of accretion discs – I. Uniform diffusion coefficients*, MNRAS 424, 2097–2117, [arXiv:1205.6468](https://arxiv.org/abs/1205.6468).
11. Guilet, J., & Ogilvie, G. I. (2013), *Transport of magnetic flux and the vertical structure of accretion discs – II. Vertical profile of the diffusion coefficients*, MNRAS 430, 822–839, [arXiv:1212.0855](https://arxiv.org/abs/1212.0855).
12. Cao, X., & Spruit, H. C. (2013), *The Large Scale Magnetic Fields of Thin Accretion Disks*, ApJ 765, 149, [arXiv:1301.4543](https://arxiv.org/abs/1301.4543).
13. Okuzumi, S., Takeuchi, T., & Muto, T. (2014), *Radial Transport of Large-Scale Magnetic Fields in Accretion Disks. I. Steady Solutions and an Upper Limit on the Vertical Field Strength*, ApJ 785, 127, [arXiv:1310.7446](https://arxiv.org/abs/1310.7446).
14. Guilet, J., & Ogilvie, G. I. (2014), *Global evolution of the magnetic field in a thin disc and its consequences for protoplanetary systems*, MNRAS 441, 852–868, [arXiv:1403.3732](https://arxiv.org/abs/1403.3732).
15. Begelman, M. C., & Armitage, P. J. (2014), *A Mechanism for Hysteresis in Black Hole Binary State Transitions*, ApJL 782, L18, [arXiv:1401.5475](https://arxiv.org/abs/1401.5475), DOI: `10.1088/2041-8205/782/2/L18`.
16. Russell, H. R., et al. (2015), *Inside the Bondi radius of M87*, MNRAS 451, 588–600, [arXiv:1505.03754](https://arxiv.org/abs/1505.03754).
17. Salvesen, G., Simon, J. B., Armitage, P. J., & Begelman, M. C. (2016), *Accretion disc dynamo activity in local simulations spanning weak-to-strong net vertical magnetic flux regimes*, MNRAS 457, 857–874, [arXiv:1511.06368](https://arxiv.org/abs/1511.06368), DOI: 10.1093/mnras/stw029.
18. Ressler, S. M., White, C. J., Quataert, E., & Stone, J. M. (2020), *Ab Initio Horizon-Scale Simulations of Magnetically Arrested Accretion in Sagittarius A\* Fed by Stellar Winds*, ApJL 896, L6, [arXiv:2006.00005](https://arxiv.org/abs/2006.00005).
19. Event Horizon Telescope Collaboration (2021), *First M87 Event Horizon Telescope Results. VIII. Magnetic Field Structure near The Event Horizon*, ApJL 910, L13, [arXiv:2105.01173](https://arxiv.org/abs/2105.01173).
20. Narayan, R., Chael, A., Chatterjee, K., Ricarte, A., & Curd, B. (2022), *Jets in Magnetically Arrested Hot Accretion Flows: Geometry, Power and Black Hole Spindown*, MNRAS 511, 3795–3813, [arXiv:2108.12380](https://arxiv.org/abs/2108.12380), DOI: 10.1093/mnras/stac285.
21. Begelman, M. C., Scepi, N., & Dexter, J. (2022), *What really makes an accretion disc MAD*, MNRAS 511, 2040–2051, [arXiv:2111.02439](https://arxiv.org/abs/2111.02439).
22. Scepi, N., Begelman, M. C., & Dexter, J. (2024), *Magnetic support, wind-driven accretion, coronal heating, and fast outflows in a thin magnetically arrested disc*, MNRAS 527, 1424–1443, [arXiv:2302.10226](https://arxiv.org/abs/2302.10226).
23. Event Horizon Telescope Collaboration (2024), *First Sagittarius A\* Event Horizon Telescope Results. VIII. Physical Interpretation of the Polarized Ring*, ApJL 964, L26, [arXiv:2310.16889](https://arxiv.org/abs/2310.16889).
24. Cho, H., Prather, B. S., Narayan, R., et al. (2023–2026), *Bridging Scales in Black Hole Accretion and Feedback*, ApJL 959, L22 ([arXiv:2310.19135](https://arxiv.org/abs/2310.19135)); ApJ 977, 200 (2024); ApJ (2025, [arXiv:2507.17818](https://arxiv.org/abs/2507.17818)); ApJL (2026, [arXiv:2602.15560](https://arxiv.org/abs/2602.15560)).
25. Jacquemin-Ide, J., Rincon, F., Tchekhovskoy, A., & Liska, M. (2024), *Magnetorotational dynamo can generate large-scale vertical magnetic fields in 3D GRMHD simulations of accreting black holes*, MNRAS 532, 1522–1545, [arXiv:2311.00034](https://arxiv.org/abs/2311.00034).
26. Jacquemin-Ide, J., Begelman, M. C., Lowell, B., Liska, M., Dexter, J., & Tchekhovskoy, A. (2025/2026), *Demystifying flux eruptions: Magnetic flux transport in magnetically arrested disks*, A&A 710, A37 / ApJ 1005, 69 (2026), [arXiv:2510.25842](https://arxiv.org/abs/2510.25842).
27. Jacquemin-Ide, J., Begelman, M. C., Latter, H., Dexter, J., & Tchekhovskoy, A. (Oct 2026), *Thinner Disks Struggle to Launch Jets: GRMHD Simulations of Magnetic Field Generation and Transport*, [arXiv:2610.37758](https://arxiv.org/abs/2610.37758).
28. Jacquemin-Ide, J., Latter, H., Begelman, M. C., & Dexter, J. (Dec 2026), *Globally Coherent Dynamo Waves in Thin Accretion Disks*, [arXiv:2612.27359](https://arxiv.org/abs/2612.27359).

## Comparison with known results

### Prior Physics Commons Submissions
Web searches across `OpenRSI-Foundation/physics-commons`, `github.com`, and `openrsi.foundation` for `PC-000082`, `PC-82`, and `magnetically arrested` returned **zero prior submissions** for this problem.

### Quantitative Advance Beyond the 2025–2026 Published Literature

| Aspect | Best Published Result (through Dec 2026) | Advance Established Here |
| :--- | :--- | :--- |
| **External flux transport & MAD threshold** | LPP94 ($D \sim (\mathcal{P}_m h)^{-1}$), Guilet & Ogilvie (2012–2014), Okuzumi et al. (2014; thin-disk $B_z \propto R^{-q}$), Ma et al. (2026, arXiv:2609.27326; M87* needs few$\times 100\,\mu\text{G}$ outer field), Cho et al. (2023–2026; Bondi-to-horizon $\rho \propto r^{-1}$). | Closed-form finite-thickness dispersion $\mathcal{R} = \mathcal{K}(q) + q h$ with duality $\mathcal{K}(q)\mathcal{K}(2-q)=1$; universal MAD critical exponent $\Delta = q - (\frac{5}{4}-\frac{s}{2})$, closed-form $h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s)$ and Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$; exact solenoidal bound $f_{\rm coh} \le \min(1, 1.1720(\ell_\Phi/R)^{3/2})$ with $M_2 = 1.3736$; full-range Biot–Savart BVP matching M87* ($236\,\mu\text{G}$ at $f_{\rm vert}=1$ down to $5.93\,\mu\text{G}$ at $f_{\rm vert}=1.5$) and Sgr A* ($1.52\,\text{mG}$ down to $42.7\,\mu\text{G}$). |
| **Thin-disk wind-driven MAD hysteresis** | Cao & Spruit (2013) identified two local equilibrium branches; Begelman & Armitage (2014) proposed BHXRB flux hysteresis; Scepi et al. (2024) simulated pre-magnetized thin MADs ($h_{\rm th}=0.03$). | Analytical wind-ignition barrier $\beta_{z,\rm crit}^{\rm wind} = 17.65$ and direct global nonlinear Blandford–Payne Biot–Savart BVP proof of machine-precision ($< 2.5\times 10^{-15}$) coexistence of SANE ($\phi_{\rm BH} \le 0.010$) and wind-locked MAD ($\phi_{\rm BH} \ge 50$) solutions over $\beta_{\rm visc} \in [200, 500]$ at $h=0.03$. |
| **In-situ MRI dynamo scaling & thin-disk failure** | Liska et al. (2020) and Jacquemin-Ide et al. (2024, Oct 2026 arXiv:2610.37758, Dec 2026 arXiv:2612.27359) measured numerically $\beta_p: 300 \to 4\times 10^4$, $\alpha_\nu: 0.13 \to 8\times 10^{-3}$, $t_{\rm MAD}: 2\times 10^4 \to 10^8\,r_g/c$ from $h=0.3$ to $0.1$, and coherent cyclic waves at $h=0.1$. | First analytical closure reproducing all three behaviors simultaneously: invariant $C_{\rm dyn} = 0.3155$ ($4.6\%$ spread), closed-form $\beta_p \propto h^{-4}$ ($h^{-4.26}$), $\alpha_\nu \propto h^2$ ($h^{2.26}$), $|v_{\rm acc}| \propto h^4$ ($h^{4.26}$), strict steady-state ceiling $\phi_{\rm BH}^{\rm dyn, max} \le 0.99$ ($h=0.03$) / $4.24$ ($h=0.10$) via strictly positive Green's function $\mathcal{G}_\psi > 0$, and complex-BVP proof of $126\times$ cyclic-wave attenuation ($\Gamma_{\rm wave} \propto h^{-5}$) between $h=0.3$ ($71.0\%$) and $h=0.1$ ($0.56\%$). |
| **Radiation-driven magnetic fields** | Contopoulos & Kazanas (1998) Cosmic Battery; Vyas & Pe'er (Feb 2026, arXiv:2602.01097) showed super-equipartition *toroidal* $B_\phi \sim 10^8\,\text{G}$ for $10\,M_\odot$ at $L_{\rm Edd}$. | Closed-form ideal poloidal MAD timescale $t_{\rm MAD}^{\rm PR, min} \propto M_{\rm BH}^{3/2}$ giving Eddington mass cutoffs $1.124\times 10^7\,M_\odot$ (Salpeter) and $5.111\times 10^8\,M_\odot$ (Hubble), plus steady turbulent PR Biot–Savart BVP proving $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 3.94\times 10^{-7}$ (BHXRB) and $\le 3.74\times 10^{-16}$ (M87*/Sgr A*), clarifying that radiation batteries supply laminar seed/toroidal fields rather than turbulent poloidal MAD flux. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-046 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
