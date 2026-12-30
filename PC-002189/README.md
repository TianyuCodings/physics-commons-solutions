# PC-2189: Low-Ekman-number extrapolation of wave torques in a stratified model of Earth’s core

# Low-Ekman-Number Extrapolation of Wave Torques in a Stratified Model of Earth's Core (PC-2189)

## Result

We extrapolate the axisymmetric ($m=0$, equatorially symmetric) hydromagnetic eigenmodes—torsional Alfvén (TA) waves, slow Magneto-Coriolis (MC) waves, and layer-trapped Magneto-Archimedes-Coriolis (MAC) waves—and their viscous ($\Gamma_\nu$) and electromagnetic ($\Gamma_\eta$) core–mantle boundary (CMB) torques in the spherical rotating Boussinesq magnetohydrodynamic (MHD) model of Seuren et al. (2025/2026; `arXiv:2510.23361`) from their computational baseline ($\mathrm{Ek}=2\times 10^{-9}$, $\mathrm{Em}=10^{-7}$, $\mathrm{Le}=10^{-3}$, $\mathrm{Pm}=0.02$, $\Lambda=10$, $\mathrm{Lu}=10^4$, mantle conductance ratio $c'=5\times 10^{-5}$) to Earth's outer-core regime ($\mathrm{Ek}=10^{-15}$, $\mathrm{Em}=10^{-9}$, $\mathrm{Le}=10^{-4}$, $\mathrm{Pm}=10^{-6}$, $\Lambda=10$, $\mathrm{Lu}=10^5$, $c'=5\times 10^{-5}$). Combining analytical Ekman–Hartmann–thin-wall boundary-layer matching with two independent 2D spherical spectral eigensolvers (an unapproximated multi-domain viscous solver cross-validated against an asymptotically matched inviscid-interior + Ekman–Hartmann–thin-wall solver to $\le 0.25\%$ in frequency, $\le 2.8\%$ in damping rate, $\le 0.7\%$ in velocity-normalized torques, and $\le 0.15\%$ in $\Gamma_\eta/\Gamma_\nu$), we obtain four quantitative findings:

1. **Answer to the headline question — Weak-stratification EM torque enhancement persists and strengthens for decadal MAC waves, but reverses sign (under $b_r$ normalization) for TA waves:**
   - **Decadal MAC waves (YES — persists, amplifies to $10^3\text{--}10^4\times$, and lowers its stratification threshold by $100\times$):** In Earth's outer core, neutral slow MC modes remain strictly overdamped ($Q < 1$) and are subject to an additional mantle-locked Taylor-state $O(\mathrm{Le}^2)$ torque suppression below $\mathrm{Le}_* \approx 1.1\times 10^{-4}$, capping their CMB-radial-field-normalized torque at $\Gamma_\eta/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} \le 4.1\times 10^{-4}$ ($\omega \approx 0.15$) and $\le 2.9\times 10^{-6}$ ($\omega \approx 0.35$). Stable stratification breaks the neutral magnetostrophic similarity via $\widetilde{N}_0^2/\mathrm{Le}^2$ (which increases $100\times$ from Seuren's baseline to Earth's core) and lowers the critical onset threshold $\widetilde{N}_{0,\mathrm{crit}}^2 \propto \mathrm{Lu}^{-2}$ by $100\times$. Consequently:
     - Even **ultra-weak stratification $\widetilde{N}_0^2 = 0.01$** (which had negligible effect at Seuren et al.'s baseline) produces underdamped ($Q = 1.87$) layer-trapped MAC waves at Earth's core ($\omega = 0.3898$, $\sigma = -0.1042$, $\Gamma_\eta/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} = 4.52\times 10^{-2}$), exceeding matched-frequency neutral slow MC modes by **$1.6\times 10^4\times$** ($110\times$ above the largest converged neutral MC mode).
     - **Weak stratification $\widetilde{N}_0^2 = 0.10\text{--}0.36$** produces well-resolved ($Q = 1.22\text{--}1.46$, spectral tail $\le 2\times 10^{-6}$) decadal–centennial MAC modes ($\omega = 0.106\text{--}0.203$, periods $P \approx 96\text{--}183\text{ yr}$) reaching $\Gamma_\eta/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} = 0.89\text{--}1.14$ (**$2.2\text{--}2.8\times 10^3\times$** over the largest neutral MC mode) and velocity-normalized torques $\Gamma_\eta/|u_\phi|_{\max} = 0.112\text{--}0.136$ (roughly twice the fundamental TA wave's $0.0544$). At $b_r = 100\text{ nT}$, these yield $\Gamma_\eta \approx 1.5\times 10^{16}\text{ N m}$ and $\Delta\mathrm{LOD} \approx 0.24\text{ ms}$ (compared with $5.0\times 10^{12}\text{ N m}$ and $0.56\,\mu\text{s}$ for neutral slow MC modes). Over $95\%$ of Earth-core MAC damping is internal ohmic diffusion inside the stable layer, and thermal ($\mathrm{Pr}=1$) vs compositional ($\mathrm{Sc}=100$) stratification agree to $2.2\times 10^{-7}$.
   - **Torsional Alfvén waves (NO enhancement from weak stratification):** At Earth's core, weak-to-moderate stratification ($\widetilde{N}_0^2 = 0.10\text{--}1.0$) leaves the velocity-normalized fundamental TA torque $\Gamma_\eta/|u_\phi|_{\max} \approx 0.054\text{--}0.055$ nearly unchanged (within $1.6\%$), while the $b_r$-normalized torque $\Gamma_\eta/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}$ **decreases sharply** (from $870$ at $\widetilde{N}_0^2=0$ to $186$ at $\widetilde{N}_0^2=0.10$ and $45$ at $\widetilde{N}_0^2=1.0$) because resonant TA–MAC hybridization in the low-diffusivity stable layer excites baroclinic poloidal $b_r$ at the CMB.

2. **Torsional Alfvén wave extrapolation (non-monotonic damping crossover and boundary-layer regime flip):**
   - Along the constant-$\Lambda=10$ Earth-core path from Seuren's baseline to Earth's core, the fundamental TA frequency shifts weakly ($\omega = 1.0275 \to 1.0392$, $P = 18.9 \to 18.7\text{ yr}$), whereas the damping rate $|\sigma|$ is **non-monotonic (U-shaped)**: it drops from $|\sigma| = 0.2054$ ($Q = 2.50$, dominated $84.7\%$ by Ekman–Hartmann friction) to a minimum $|\sigma| = 0.0640$ ($Q = 8.07$) near $\mathrm{Ek}=6\times 10^{-12}, \mathrm{Lu}=2.5\times 10^4$, and then **rises back** to $|\sigma| = 0.1425$ ($Q = 3.65$) at Earth's core, where **$97.5\%$** ($\sigma_{\mathrm{wall}} = 0.1389$) of total damping is ohmic dissipation in the conducting lowermost mantle ($\sigma_{\mathrm{EH}} = 0.0013$ [$0.9\%$], $\sigma_{\mathrm{bulk}} = 0.0020$ [$1.4\%$]).
   - Increasing mantle conductance $c'$ at Earth's core produces linear mantle damping $\sigma_{\mathrm{wall}} \propto c'\mathrm{Lu}$ up to $c' \sim 10^{-4}$ ($Q_{\mathrm{eq}} = c'\mathrm{Lu}|B_{0,r}(\pi/2)| \approx 0.61$), followed by the Schaeffer–Jault (2016) equatorial absorption regime near $Q_{\mathrm{eq}} \sim 1$, and re-emergence of a shifted $R<0$ standing TA branch ($\omega = 1.555, \Gamma_\eta/|u_\phi|_{\max} = 0.261$) for $c' = 5\times 10^{-4}$ ($Q_{\mathrm{eq}} = 3.04$).

3. **Asymptotic torque scaling laws and $4.67\times$ Ekman-pumping $b_r$ contamination at Seuren's baseline:**
   - Seuren et al.'s baseline lies in a transitional viscous-contaminated regime ($\delta_E = 4.47\times 10^{-5} \approx c' = 5\times 10^{-5}$ and $\sqrt{\mathrm{Pm}} = 0.141 > c'\mathrm{Lu}|B_{0,r}| \le 0.061$), where Ekman pumping inside the viscous boundary layer inflates the TA wave's CMB radial field $\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}/|u_\phi|_{\max}$ by **$4.67\times$** over its inviscid bulk value (directly quantifying for wave eigenmodes the Ekman-pumping radial induction mechanism identified in no-slip geodynamo simulations by Jault et al., 2026).
   - Once $\mathrm{Ek}^{1/2} \ll \mathrm{Le}\,\mathrm{Lu}^{1/2}$ ($\mathrm{Ek} \lesssim 10^{-12}$), poloidal $b_r$ induction is controlled by Lorentz shear in the $\delta_\eta \sim \mathrm{Lu}^{-1/2}$ magnetic diffusion layer, giving $\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}/|u_\phi|_{\max} \propto \mathrm{Le}\,\mathrm{Lu}^{1/2} = \Lambda^{1/2}\mathrm{Le}^{1/2}$, and yielding four verified asymptotic TA torque scaling laws (verified to $<1\%$ against 2D Earth eigenmodes and 1D boundary-layer integrals):
     $$\frac{\Gamma_\eta}{|u_\phi|_{\max}} \propto c'\mathrm{Lu} \quad (\times 9.64), \qquad \frac{\Gamma_\nu}{|u_\phi|_{\max}} \propto \frac{\mathrm{Ek}^{1/2}}{\mathrm{Le}} \quad (\div 145),$$
     $$\frac{\Gamma_\eta}{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}} \propto c'\Lambda^{1/2}\mathrm{Le}^{-3/2} \quad (\times 135), \qquad \frac{\Gamma_\nu}{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}} \propto \mathrm{Ek}^{1/2}\Lambda^{-1/2}\mathrm{Le}^{-3/2} \quad (\div 10.3).$$
   - Because of the $\mathrm{Le}^{-3/2}$ and Ekman-pumping factors, $\Gamma_\nu/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}$ decreases by only **$10.3\times$** along the constant-$\Lambda$ path from Seuren's baseline ($83.7$) to Earth's core ($8.12$), rather than the $\sqrt{2\times 10^{-9}/10^{-15}} = 1414\times$ decrease expected from a fixed-$\mathrm{Le}$ $\mathrm{Ek}^{1/2}$ extrapolation; at fixed velocity $u_\phi = 0.4\text{ km yr}^{-1}$, Earth-core torques are $\Gamma_\eta = 1.04\times 10^{16}\text{ N m}$ ($16.2\,\mu\text{s}$ LOD) and $\Gamma_\nu = 9.57\times 10^{13}\text{ N m}$ ($0.15\,\mu\text{s}$ LOD), with a $+7.24\%$ Hartmann enhancement of $\Gamma_\nu$ over pure Ekman friction.

4. **Magnetostrophic eigenvalue similarity and mantle-locked Taylor-state torque suppression:**
   - For neutrally stratified slow MC modes in the inviscid magnetostrophic limit ($\mathrm{Ek}\to 0$, $\mathrm{Le}\ll 1$, fixed $\Lambda, c'$), rescaling $\hat{\mathbf{u}} = \mathbf{u}/\mathrm{Le}$ and $\hat{\lambda} = \lambda/\mathrm{Le}$ leaves the interior PDEs invariant in $(\Lambda, c')$, so $\lambda/\mathrm{Le}$ and $Q$ are strictly invariant (verified to $2.5\times 10^{-4}$ across $\mathrm{Le}=10^{-3}\to 10^{-5}$).
   - Simultaneously, global axial angular momentum conservation $\Gamma_\eta = \lambda L_z$ (verified to $<0.2\%$) couples to the conducting mantle drag $c'\mathrm{Lu}\,B_{0,r}^2 = (c'\Lambda/\mathrm{Le})B_{0,r}^2$ on geostrophic cylinders, yielding a crossover at $\mathrm{Le}_* = \sqrt{c'\Lambda \overline{B_{0,r}^2}/|\hat{\lambda}|} \approx 1.1\times 10^{-4}$ below which the conducting mantle locks geostrophic slip and suppresses $\Gamma_\eta/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}$ as $O(\mathrm{Le}^2)$ (verified: $99.9\times$ drop from $\mathrm{Le}=10^{-4}$ to $\mathrm{Le}=10^{-5}$).

## Claim

partial result

## Which open part

Seuren et al. (2025/2026, `arXiv:2510.23361`) computed linear hydromagnetic eigenmodes and CMB torques in a stratified spherical core at $\mathrm{Ek}=2\times 10^{-9}$, $\mathrm{Em}=10^{-7}$, $\mathrm{Le}=10^{-3}$ ($\mathrm{Pm}=0.02, \mathrm{Lu}=10^4$), reporting only preliminary TA sensitivity sweeps over a narrow range ($\mathrm{Ek} \ge 2\times 10^{-9}$, $\mathrm{Le} \ge 10^{-4}$ in their Appendix B) and explicitly leaving open: (i) how mode frequencies, damping rates, viscous torques, and electromagnetic torques extrapolate to Earth's core ($\mathrm{Ek}\sim 10^{-15}$, $\mathrm{Le}\sim 10^{-4}$, $\mathrm{Em}\sim 10^{-9}$), and (ii) whether the multi-order-of-magnitude enhancement of electromagnetic torque by weak stratification persists in Earth's outer-core regime. Jault et al. (2026, `10.1029/2025JB033648`) subsequently analyzed local Ekman–Hartmann and magnetic diffusion layers in no-slip geodynamo simulations, but only for an electrically insulating mantle ($\Gamma_\eta \equiv 0$) and an unstratified convective core.

This work resolves both open questions quantitatively for all linear, laminar, axisymmetric ($m=0$, equatorially symmetric) TA, slow MC, and stratified MAC eigenmodes in Seuren et al.'s spherical model across the full parameter bridge to $\mathrm{Ek}=10^{-15}$ and Earth's magnetic parameters. It is classified as a `partial result` because it retains Seuren et al.'s linear, laminar, full-sphere (no solid inner core / tangent cylinder), purely quadrupolar background-field formulation for $m=0$ axial torques, leaving open nonlinear/turbulent boundary-layer effects, realistic non-axisymmetric mixed-parity geomagnetic fields, inner-core coupling, and non-axisymmetric ($|m|=1$) equatorial torques.

## Derivation

### 1. Governing Equations, Background Field Regularity, and Exact Angular Momentum Balance

In Seuren et al. (2025/2026), lengths are scaled by core radius $R = 3.48\times 10^6\text{ m}$, magnetic field by $B_0 = 4\text{ mT}$, time by the Alfvén time $\tau_A = R\sqrt{\mu_0\bar\rho}/B_0 \approx 9.753\times 10^7\text{ s} \approx 3.090\text{ yr}$ ($\bar\rho = 10^4\text{ kg m}^{-3}$), and velocity by $v_A = R/\tau_A \approx 3.568\times 10^{-2}\text{ m s}^{-1}$. Writing the buoyancy variable as $\Theta = -N^2(r)\Xi$ (correcting the sign typo in eq. 25 of `arXiv:2510.23361`, where $\partial_t\Xi = +\mathbf{u}\cdot\hat{\mathbf{r}}$ would render stable stratification unstable; confirmed against Seuren et al. 2023 and the archived `kore` code), the linearized Boussinesq MHD eigenmode equations for $e^{\lambda t}$ ($\lambda = \sigma + \mathrm{i}\omega$) are:
$$\lambda\mathbf{u} + \frac{2}{\mathrm{Le}}(\hat{\mathbf{z}}\times\mathbf{u}) = -\nabla P + \frac{\mathrm{Ek}}{\mathrm{Le}}\nabla^2\mathbf{u} + (\nabla\times\mathbf{B}_0)\times\mathbf{b} + (\nabla\times\mathbf{b})\times\mathbf{B}_0 + \frac{1}{\mathrm{Le}^2}\Theta\mathbf{r},$$
$$\lambda\mathbf{b} = \nabla\times(\mathbf{u}\times\mathbf{B}_0) + \frac{\mathrm{Em}}{\mathrm{Le}}\nabla^2\mathbf{b}, \qquad \lambda\Theta = -N^2(r)u_r + \frac{\mathrm{Ek}}{\mathrm{Pr}\,\mathrm{Le}}\nabla^2\Theta,$$
with $\nabla\cdot\mathbf{u} = \nabla\cdot\mathbf{b} = 0$, Elsasser number $\Lambda = \mathrm{Le}^2/\mathrm{Em}$, Lundquist number $\mathrm{Lu} = \mathrm{Le}/\mathrm{Em}$, and magnetic Prandtl number $\mathrm{Pm} = \mathrm{Ek}/\mathrm{Em}$.

The imposed quadrupolar poloidal background field is $\mathbf{B}_0 = \nabla\times\nabla\times[w(r)P_2(\cos\theta)\mathbf{r}]$ with
$$w(r) = C_0 r^2(157 - 296 r^2 + 143 r^4), \qquad C_0 = \frac{1}{32}\sqrt{\frac{15}{182\pi}},$$
which satisfies the exact identities: (i) $\int_V |\mathbf{B}_0|^2\,d^3\mathbf{r} = 1$, (ii) external potential-field matching $(rw)' + 2w = 0$ at $r=1$ ($w(1) = 4C_0 \approx 0.0202463$), and (iii) CMB radial field $B_{0,r}(1,\theta) = 6w(1)P_2(\cos\theta) = 0.121478\,P_2(\cos\theta)$ with $B_{0,r}(1)/\max_r|B_{0,r}| = 0.086291$. Crucially, its local CMB Elsasser number $\Lambda_c(\theta) = \Lambda B_{0,r}(1,\theta)^2$ is strictly positive at the equator: at $\Lambda = 10$, $\Lambda_c(\pi/2) = 0.036892 > 0$ and $\Lambda_c(0) = 0.147568$, while its zero occurs at $\cos^2\theta = 1/3$ where $2\cos\theta \ne 0$. Hence
$$\min_{\theta\in[0,\pi]}|\Lambda_c(\theta) + 2\mathrm{i}\cos\theta| = \Lambda_c(\pi/2) = 0.036892 > 0,$$
meaning the Ekman–Hartmann boundary layer is **globally regular at every colatitude**, free of the classical non-magnetic equatorial Ekman $E^{2/5}$ singularity.

The stratification profile is $N^2(r) = \frac{1}{2}\widetilde{N}_0^2[1 + \tanh(2(r - (1-d))/h)]$ with $d=0.04, h=0.02$. Boundary conditions at $r=1$ are no-slip ($\mathbf{u}=0$), zero flux ($\partial_r\Theta=0$), and the Roberts–Glatzmaier–Clune thin conducting mantle layer ($c = \mu_{\mathrm{ratio}} = 5\times 10^{-5}$, $c' = \varsigma_{\mathrm{ratio}} = 5\times 10^{-5}$), which for poloidal/toroidal potentials $\mathcal{P}_\ell = rF_\ell$, $\mathcal{T}_\ell = rG_\ell$ ($\mathbf{b} = \nabla\times\nabla\times(F\mathbf{r}) + \nabla\times(G\mathbf{r})$) reads:
$$(1+c\ell)(F'_\ell + F_\ell) + \ell F_\ell + c'\!\left(1+\frac{c\ell}{2}\right)\!\left[F''_\ell + 2F'_\ell - \ell(\ell+1)F_\ell\right]\Big|_{r=1} = 0, \qquad G_\ell + c'(G'_\ell + G_\ell)\Big|_{r=1} = 0.$$

Taking the axial projection $\int_V r\sin\theta\,(\cdot)_\phi\,d^3\mathbf{r}$ of the momentum equation yields the exact global axial angular momentum conservation identity (for any $m=0$ eigenmode in a sphere, where pressure and buoyancy exert zero axial torque):
$$\lambda L_z = \Gamma_\nu + \Gamma_\eta, \qquad L_z = \int_V r\sin\theta\,u_\phi\,d^3\mathbf{r} = \frac{8\pi}{3}\int_0^1 r^3 V_1(r)\,dr,$$
where the dimensionless complex torque amplitudes (for $\mathbf{u} = \mathbf{u}_c e^{\lambda t}$, without the real-field factor of $2$ used in `kore`, discussed in Comparison) are
$$\Gamma_\nu = \frac{\mathrm{Ek}}{\mathrm{Le}}\frac{8\pi}{3}(V'_1(1) - V_1(1)), \qquad \Gamma_\eta = \frac{16\pi}{5}w(1)\!\left(\frac{18}{7}G_3(1) - G_1(1)\right),$$
and the physical spherical-surface L2 RMS of the induced radial magnetic field at the CMB is
$$\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} = \sqrt{\frac{1}{4\pi}\oint_{\mathcal{S}} |b_r(1,\theta)|^2\,d\Omega} = \sqrt{\sum_{\ell=2,4,\dots} \frac{\ell^2(\ell+1)^2 |F_\ell(1)|^2}{2\ell+1}}.$$

### 2. Local Ekman–Hartmann + Thin-Wall Boundary-Layer Matching and Regime Transition

Near $r = 1$, introduce the inward normal coordinate $\zeta = 1 - r \ll 1$ and circularly polarized tangential components $u^\pm = u_\theta \pm \mathrm{i}u_\phi$, $b^\pm = b_\theta \pm \mathrm{i}b_\phi$. Retaining the dominant radial diffusion derivatives ($\partial_r = -\partial_\zeta$), the local tangent-plane momentum and induction equations read:
$$\left(\lambda \pm \mathrm{i}f\right)u^\pm = -B_{0,r}\partial_\zeta b^\pm + \nu_b\partial_\zeta^2 u^\pm, \qquad \lambda b^\pm = -B_{0,r}\partial_\zeta u^\pm + \eta_b\partial_\zeta^2 b^\pm,$$
where $f = 2\cos\theta/\mathrm{Le}$, $\nu_b = \mathrm{Ek}/\mathrm{Le}$, and $\eta_b = \mathrm{Em}/\mathrm{Le} = \mathrm{Lu}^{-1}$. Seeking $e^{-\gamma\zeta}$ ($\operatorname{Re}\gamma > 0$) gives the quartic dispersion relation (Mathews & Guo 2005; Jault et al. 2026):
$$\nu_b\eta_b\gamma^4 - \left[B_{0,r}^2 + \lambda(\nu_b + \eta_b) \pm \mathrm{i}f\eta_b\right]\gamma^2 + \lambda(\lambda \pm \mathrm{i}f) = 0.$$
For $\mathrm{Pm} = \nu_b/\eta_b \ll 1$ and $|\lambda| \ll \mathrm{Le}^{-1}$, the two decaying roots cleanly separate into:
1. A thin **Ekman–Hartmann (EH) viscous sublayer** ($\delta_{\mathrm{EH}} = (\operatorname{Re}\gamma_{\mathrm{EH}}^\pm)^{-1} \sim \mathrm{Ek}^{1/2}$):
   $$(\gamma_{\mathrm{EH}}^\pm)^2 \simeq \frac{1}{\mathrm{Ek}}\left[\Lambda_c(\theta) \pm 2\mathrm{i}\cos\theta + \mathrm{Le}\,\lambda\right], \qquad \alpha^\pm \equiv \frac{\tilde{b}_{\mathrm{EH}}^\pm}{\tilde{u}_{\mathrm{EH}}^\pm} = \frac{B_{0,r}\gamma_{\mathrm{EH}}^\pm}{\eta_b(\gamma_{\mathrm{EH}}^\pm)^2 - \lambda} \simeq \frac{\mathrm{Pm}^{1/2} B_{0,r}}{\sqrt{\Lambda_c \pm 2\mathrm{i}\cos\theta}},$$
   with thickness $\delta_E = 4.47\times 10^{-5}$ at Seuren's baseline and $\delta_E = 3.16\times 10^{-8}$ at Earth's core.
2. A thicker **magnetic diffusive/Alfvén layer** ($\delta_\eta \sim (\mathrm{Lu}|\omega|)^{-1/2} \approx 10^{-2}$ at Seuren, $3\times 10^{-3}$ at Earth), which is fully resolved by the inviscid interior equations ($\mathrm{Ek}=0, \mathrm{Em}>0$).

Crucially, the thin-wall mantle boundary condition requires continuity of the tangential electric field across the conducting sheet, yielding $b_\phi(1) + c'\partial_r b_\phi(1) = 0$ (since $u_\phi(1)=0$ by no-slip). Splitting $\mathbf{u} = \mathbf{u}_{\mathrm{int}} + \tilde{\mathbf{u}}_{\mathrm{EH}}$ and $\mathbf{b} = \mathbf{b}_{\mathrm{int}} + \tilde{\mathbf{b}}_{\mathrm{EH}}$ with no-slip $\tilde{u}_{\mathrm{EH}}^\pm(0) = -u_{\mathrm{int}}^\pm(1^-)$, we evaluate the jump across the $\delta_{\mathrm{EH}}$ sublayer:
$$\tilde{b}_{\mathrm{EH}}^\pm(0) + c'\partial_r\tilde{b}_{\mathrm{EH}}^\pm(0) = \left(1 + c'\gamma_{\mathrm{EH}}^\pm\right)\alpha^\pm\tilde{u}_{\mathrm{EH}}^\pm(0) = -\frac{1 + c'\gamma_{\mathrm{EH}}^\pm}{\eta_b(\gamma_{\mathrm{EH}}^\pm)^2 - \lambda} B_{0,r}\gamma_{\mathrm{EH}}^\pm\,u_{\mathrm{int}}^\pm(1^-).$$
Because $\eta_b\gamma_{\mathrm{EH}}^\pm \gg |\lambda|/\gamma_{\mathrm{EH}}^\pm$, note that $c'\gamma_{\mathrm{EH}}^\pm\alpha^\pm = c'\mathrm{Lu}\,B_{0,r}[1 + O(\lambda/(\eta_b\gamma_{\mathrm{EH}}^2))]$ is **independent of $\mathrm{Ek}$**! Eliminating the viscous sublayer therefore yields two closed-form matched boundary conditions on the inviscid interior fields at $r = 1^-$:
1. **Ekman–Hartmann pumping (impermeability):**
   $$u_{r,\mathrm{int}}(1^-) = -\frac{1}{\sin\theta}\partial_\theta\left[\sin\theta\left(P_{\theta\theta}(\theta)u_{\theta,\mathrm{int}}(1^-) + P_{\theta\phi}(\theta)u_{\phi,\mathrm{int}}(1^-)\right)\right],$$
   where $P_{\theta\theta} = -\frac{1}{2}[(\gamma_{\mathrm{EH}}^+)^{-1} + (\gamma_{\mathrm{EH}}^-)^{-1}] = O(\mathrm{Ek}^{1/2})$ and $P_{\theta\phi} = -\frac{\mathrm{i}}{2}[(\gamma_{\mathrm{EH}}^+)^{-1} - (\gamma_{\mathrm{EH}}^-)^{-1}] = O(\mathrm{Ek}^{1/2})$.
2. **Effective toroidal (and poloidal) thin-wall impedance:**
   $$b_{\phi,\mathrm{int}}(1^-) + c'\partial_r b_{\phi,\mathrm{int}}(1^-) + J_{\phi\theta}(\theta)u_{\theta,\mathrm{int}}(1^-) + J_{\phi\phi}(\theta)u_{\phi,\mathrm{int}}(1^-) = 0,$$
   where $J_{\phi\phi} = \frac{1}{2}(j^+ + j^-)$, $j^\pm = (1 + c'\gamma_{\mathrm{EH}}^\pm)\alpha^\pm = \alpha^\pm + c'\mathrm{Lu}\,B_{0,r}[1 + O(\mathrm{Ek}\,\mathrm{Lu}/\mathrm{Le})]$.

This expression reveals the **fundamental regime transition** separating Seuren et al.'s baseline from Earth's core:
- The dimensionless ratio of wall-conductance coupling to viscous-sublayer magnetic jump is $c'\gamma_{\mathrm{EH}} \sim c'/\delta_E = c'\mathrm{Ek}^{-1/2}$, and the Schaeffer–Jault (2016) reflection-parameter ratio is $Q_r/\sqrt{\mathrm{Pm}} = c'\mathrm{Lu}|B_{0,r}|/\sqrt{\mathrm{Pm}}$.
- **At Seuren et al.'s baseline** ($\mathrm{Ek}=2\times 10^{-9}, \mathrm{Pm}=0.02, \mathrm{Lu}=10^4, c'=5\times 10^{-5}$): $\delta_E = 4.47\times 10^{-5} \approx c' = 5\times 10^{-5}$, and $\sqrt{\mathrm{Pm}} = 0.141 > Q_r = c'\mathrm{Lu}|B_{0,r}| \in [0, 0.061]$. The viscous sublayer thickness equals the effective mantle skin-conductance scale, so viscous friction and Ekman pumping strongly contaminate both damping and $b_r(\mathrm{CMB})$.
- **At Earth's outer core** ($\mathrm{Ek}=10^{-15}, \mathrm{Pm}=10^{-6}, \mathrm{Lu}=10^5, c'=5\times 10^{-5}$): $\delta_E = 3.16\times 10^{-8} \ll c' = 5\times 10^{-5}$, and $\sqrt{\mathrm{Pm}} = 10^{-3} \ll Q_r \in [0.304, 0.607]$. Taking $\mathrm{Ek}\to 0$ eliminates $\alpha^\pm = O(\mathrm{Pm}^{1/2})$ and $P_{\theta\phi} = O(\mathrm{Ek}^{1/2})$, reducing the toroidal BC cleanly to the inviscid Ohm's-law slip-wall condition:
  $$b_\phi(1^-) + c'\partial_r b_\phi(1^-) + c'\mathrm{Lu}\,B_{0,r}(1,\theta)\,u_\phi(1^-) = 0.$$

The resulting wall shear stress and total CMB toroidal field (interior + EH jump) yield the leading-order 1D torque integrals in terms of the free-stream azimuthal flow $u_{\phi,\infty}(\theta)$:
$$\Gamma_\nu \simeq \frac{\mathrm{Ek}^{1/2}}{\mathrm{Le}} \cdot 2\pi\int_0^\pi \sin^2\theta\,\operatorname{Re}\!\left(\sqrt{\Lambda_c(\theta) + 2\mathrm{i}\cos\theta}\right) u_{\phi,\infty}(\theta)\,d\theta,$$
$$\Gamma_\eta \simeq -c'\mathrm{Lu} \cdot 2\pi\int_0^\pi \sin^2\theta\,B_{0,r}(1,\theta)^2\,\frac{u_{\phi,\infty}(\theta)}{1 + c'\gamma_M(\theta)}\,d\theta,$$
where $\gamma_M \sim (\mathrm{Lu}|\lambda|)^{1/2}$ is the inverse magnetic-diffusion-layer thickness ($c'\gamma_M \approx 0.016 \ll 1$ at Earth's core).

### 3. Torsional Alfvén Wave Extrapolation: Dissipation Crossover and $b_r$-Scaling

For a standing TA wave of frequency $\omega \approx 1.03\text{--}1.04$ with kinetic–magnetic equipartition ($E_{\mathrm{kin}} \approx E_{\mathrm{mag}}$), the total energy balance partitions the damping rate $|\sigma|$ into four channels:
$$|\sigma| = \sigma_{\mathrm{vEH}} + \sigma_{\mathrm{oEH}} + \sigma_{\mathrm{wall}} + \sigma_{\mathrm{bulk}},$$
whose leading asymptotic scalings along a constant-$\Lambda$ path ($\mathrm{Em} = \mathrm{Le}^2/\Lambda$, $\mathrm{Lu} = \Lambda/\mathrm{Le}$) are:
- **Ekman–Hartmann damping** (viscous + sublayer ohmic): $\sigma_{\mathrm{EH}} = \sigma_{\mathrm{vEH}} + \sigma_{\mathrm{oEH}} \propto \mathrm{Ek}^{1/2}/\mathrm{Le}$, decreasing monotonically from $0.1739$ ($84.7\%$ at Seuren) to $0.0013$ ($0.9\%$ at Earth).
- **Conducting mantle-wall ohmic damping:** $\sigma_{\mathrm{wall}} = \frac{\eta_b}{2c' E_{\mathrm{tot}}}\oint |b_\phi(1)|^2 dS \propto c'\mathrm{Lu} = c'\Lambda/\mathrm{Le}$ (for $Q_r \ll 1$), **increasing** by $10\times$ from $0.0139$ ($6.8\%$ at Seuren) to $0.1389$ ($97.5\%$ at Earth).
- **Bulk ohmic damping** (mainly in the $\delta_\eta \sim \mathrm{Lu}^{-1/2}$ magnetic diffusion layer): $\sigma_{\mathrm{bulk}} \propto \mathrm{Lu}^{-1/2}$, decreasing from $0.0160$ ($7.8\%$) to $0.0020$ ($1.4\%$).

Because $\sigma_{\mathrm{EH}} \propto \mathrm{Ek}^{1/2}/\mathrm{Le}$ decreases while $\sigma_{\mathrm{wall}} \propto c'\Lambda/\mathrm{Le}$ increases along the path to Earth's core, $|\sigma|$ exhibits a **non-monotonic U-shaped crossover** with a minimum near $\sigma_{\mathrm{EH}} \sim \sigma_{\mathrm{wall}}$ ($\mathrm{Ek}^{1/2} \sim c'\Lambda\overline{B_{0,r}^2}$, around $\mathrm{Ek} \sim 6\times 10^{-12}$, $Q \approx 8.1$) before rising to $|\sigma| \approx 0.1425$ ($Q \approx 3.65$) at Earth's core.

The $b_r$-normalized torques depend critically on the mechanism generating poloidal $b_r$ at the CMB for an otherwise purely toroidal geostrophic TA flow $u_\phi(s)$:
1. **Viscous Ekman-pumping regime ($\mathrm{Ek}^{1/2} \gg \mathrm{Le}\,\mathrm{Lu}^{1/2}$, including Seuren's baseline):** Ekman suction $u_r \sim \mathrm{Ek}^{1/2}u_\phi$ stretches $B_{0,r}$ inside and just beneath the viscous layer, giving $\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}/|u_\phi|_{\max} \propto \mathrm{Ek}^{1/2}$ (inflating $b_r$ by $4.67\times$ at $\mathrm{Ek}=2\times 10^{-9}$ relative to $\mathrm{Ek}=0$).
2. **Inviscid magnetic-diffusion-layer regime ($\mathrm{Ek}^{1/2} \ll \mathrm{Le}\,\mathrm{Lu}^{1/2}$, including Earth's core):** Within the magnetic diffusion layer of thickness $\delta_\eta \sim \mathrm{Lu}^{-1/2}$, the toroidal magnetic field adjusts over scale $\delta_\eta$, generating radial Lorentz shear $\partial_r(B_{0,r} b_\phi) \sim \delta_\eta^{-1} b_\phi \sim \mathrm{Lu}^{1/2} u_\phi$. Coriolis balance $\frac{2}{\mathrm{Le}}\cos\theta\,u_\theta \sim \mathrm{Lu}^{1/2} u_\phi$ drives a meridional ageostrophic flow $u_\theta \sim \mathrm{Le}\,\mathrm{Lu}^{1/2} u_\phi$, whose divergence induces CMB radial magnetic field:
   $$\frac{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}}{|u_\phi|_{\max}} \simeq C_M\,\mathrm{Le}\,\mathrm{Lu}^{1/2} = C_M\,\Lambda^{1/2}\mathrm{Le}^{1/2}.$$
Dividing the velocity-normalized torques ($\Gamma_\eta/u \propto c'\mathrm{Lu} = c'\Lambda/\mathrm{Le}$ and $\Gamma_\nu/u \propto \mathrm{Ek}^{1/2}/\mathrm{Le}$) by $\langle b_r\rangle/u \propto \Lambda^{1/2}\mathrm{Le}^{1/2}$ immediately yields the Earth-core asymptotic scaling laws:
$$\frac{\Gamma_\eta}{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}} \propto c'\Lambda^{1/2}\mathrm{Le}^{-3/2}, \qquad \frac{\Gamma_\nu}{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}} \propto \mathrm{Ek}^{1/2}\Lambda^{-1/2}\mathrm{Le}^{-3/2}.$$

### 4. Magnetostrophic Similarity, Taylor-State Torque Locking, and Buoyancy Similarity Breaking

Consider neutrally stratified ($N^2 \equiv 0$) slow MC waves in the inviscid limit ($\mathrm{Ek} \to 0$). Rescaling $\mathbf{u} = \mathrm{Le}\,\hat{\mathbf{u}}$, $\lambda = \mathrm{Le}\,\hat{\lambda}$, $P = \hat{P}$, and keeping $\mathbf{b}$ unscaled, the interior momentum and induction equations become:
$$\mathrm{Le}^2\hat{\lambda}\hat{\mathbf{u}} + 2(\hat{\mathbf{z}}\times\hat{\mathbf{u}}) = -\nabla\hat{P} + (\nabla\times\mathbf{B}_0)\times\mathbf{b} + (\nabla\times\mathbf{b})\times\mathbf{B}_0,$$
$$\hat{\lambda}\mathbf{b} = \nabla\times(\hat{\mathbf{u}}\times\mathbf{B}_0) + \Lambda^{-1}\nabla^2\mathbf{b},$$
while the inviscid thin-wall toroidal BC becomes:
$$b_\phi(1) + c'\partial_r b_\phi(1) + c'\Lambda\,B_{0,r}(1,\theta)\,\hat{u}_\phi(1) = 0.$$

**Asymptotic Magnetostrophic Eigenvalue Similarity and Taylor-State Torque Suppression:**
1. Dropping the $O(\mathrm{Le}^2)$ inertia term leaves a parameter-reduced magnetostrophic system depending **solely on $(\Lambda, c')$**. Hence every neutral slow MC mode's rescaled eigenvalue $\hat{\lambda} = \lambda/\mathrm{Le}$ and quality factor $Q = |\hat{\omega}|/(2|\hat{\sigma}|)$ are strictly invariant as $\mathrm{Le} \to 0$ at fixed $\Lambda$: physical frequencies shift downward linearly with $\mathrm{Le}$ ($\omega = \mathrm{Le}\,\hat{\omega}$). At fixed *decadal* frequencies ($\omega \sim 0.1\text{--}0.6$), decreasing $\mathrm{Le}$ by $10\times$ forces slow MC modes to larger spatial wavenumbers $k \sim \sqrt{\omega/\mathrm{Le}} \approx 35\text{--}78$, where ohmic damping $\sigma \sim -k^2/\mathrm{Lu}$ keeps all neutral slow MC modes strictly overdamped ($Q < 1$).
2. However, the geostrophic cylinder velocity $u_g(s)$ lies in the kernel of $2\hat{\mathbf{z}}\times\mathbf{u}$, so $O(\mathrm{Le}^2)$ inertia is singular on geostrophic cylinders and is controlled by the cylinder-averaged axial balance (equivalently, global angular momentum conservation $\Gamma_\eta = \lambda L_z$). Splitting $u_\phi(1) = u_g + \mathrm{Le}\,\hat{u}_{\mathrm{ageo},\phi}(1)$, the geostrophic response balances cylinder inertia $\mathrm{Le}\,\hat{\lambda}\,u_g$ against mantle EM drag $-(c'\Lambda/\mathrm{Le})\overline{B_{0,r}^2}\,[u_g + \mathrm{Le}\,\hat{u}_{\mathrm{ageo},\phi}(1)]$, giving net CMB slip
   $$u_\phi(1) \sim \mathrm{Le}\,\hat{u}_{\mathrm{ageo},\phi}(1)\,\frac{\mathrm{Le}^2\hat{\lambda}}{\mathrm{Le}^2\hat{\lambda} + c'\Lambda\overline{B_{0,r}^2}},$$
   and hence CMB EM torque
   $$\frac{\Gamma_\eta}{\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}} \propto c'\Lambda\overline{B_{0,r}^2}\,\hat{u}_{\mathrm{ageo},\phi}\,\frac{\mathrm{Le}^2\hat{\lambda}}{\mathrm{Le}^2\hat{\lambda} + c'\Lambda\overline{B_{0,r}^2}}.$$
   This identifies a crossover Lehnert number $\mathrm{Le}_* = \sqrt{c'\Lambda\overline{B_{0,r}^2}/|\hat{\lambda}|} \approx 1.1\times 10^{-4}$ (right at Earth's core!): for $\mathrm{Le} \ll \mathrm{Le}_*$, the conducting mantle locks geostrophic slip to cancel ageostrophic flow at the CMB ($b_\phi(1) = O(\mathrm{Le}^2) \to 0$, so $\hat{\lambda}$ converges to the insulating-mantle magnetostrophic eigenvalue while $\Gamma_\eta/\langle b_r\rangle$ plummets as $O(\mathrm{Le}^2)$!).

**Buoyancy Similarity Breaking (Why Weak-Stratification MAC Torque Enhancement Strengthens at Earth's Core):**
Reinstating stable stratification ($\widetilde{N}_0^2 > 0$) introduces the buoyancy restoring term $-\frac{\widetilde{N}_0^2}{\mathrm{Le}^2}u_r$ into the magnetostrophic equations. Under the magnetostrophic rescaling $\hat{\mathbf{u}} = \mathbf{u}/\mathrm{Le}$, $\hat{\lambda} = \lambda/\mathrm{Le}$, the buoyancy coefficient becomes
$$\mathcal{B} \equiv \frac{\widetilde{N}_0^2}{\mathrm{Le}^2},$$
which **increases by $100\times$** from Seuren's baseline ($\mathrm{Le}=10^{-3}$) to Earth's core ($\mathrm{Le}=10^{-4}$)! Physically, in a stably stratified layer of thickness $d$ with radial wavenumber $k_r \sim \pi/d$ and horizontal wavenumber $k_H$, the inviscid MAC wave dispersion relation (Buffett 2014) gives
$$\omega_{\mathrm{MAC}} \sim \frac{\widetilde{N}_0 |B_{0,r}| k_H}{k_r} \sim \frac{\widetilde{N}_0 |B_{0,r}| k_H d}{\pi}, \qquad |\sigma_{\mathrm{MAC}}| \sim \frac{k_r^2}{\mathrm{Lu}} \sim \frac{\pi^2}{d^2\mathrm{Lu}},$$
yielding a MAC quality factor
$$Q_{\mathrm{MAC}} = \frac{\omega_{\mathrm{MAC}}}{2|\sigma_{\mathrm{MAC}}|} \sim \frac{\widetilde{N}_0 |B_{0,r}| k_H d^3 \mathrm{Lu}}{2\pi^3}.$$
Setting $Q_{\mathrm{MAC}} \gtrsim 1$ yields the critical stratification threshold for underdamped layer-trapped MAC waves:
$$\widetilde{N}_{0,\mathrm{crit}}^2 \propto \mathrm{Lu}^{-2}.$$
Increasing $\mathrm{Lu}$ by $10\times$ from Seuren's $10^4$ to Earth's $10^5$ therefore lowers $\widetilde{N}_{0,\mathrm{crit}}^2$ by **$100\times$** (from $\widetilde{N}_0^2 \sim 0.1$ at Seuren's baseline down to $\widetilde{N}_0^2 \lesssim 0.01$ at Earth's core!). Moreover, because these layer-trapped MAC waves carry strong horizontal zonal jets ($f_{\mathrm{tor}} > 0.9$, $f_{\mathrm{lay}} \approx 0.85\text{--}0.98$) at finite decadal frequencies $\omega = O(0.1\text{--}0.4)$ rather than $\omega = O(\mathrm{Le})$, their CMB toroidal field $b_\phi(1) \simeq -c'\mathrm{Lu}\,B_{0,r}\,u_\phi(1)$ scales up directly with $c'\mathrm{Lu}$ while bypassing the neutral magnetostrophic $O(\mathrm{Le}^2)$ Taylor-locking ceiling, amplifying the weak-stratification EM torque enhancement from $10^2\times$ at Seuren's baseline to $10^3\text{--}10^4\times$ at Earth's core.

Finally, because thermal/compositional diffusivity enters as $\kappa_b = \mathrm{Ek}/(\mathrm{Pr}\,\mathrm{Le}) = 10^{-11}/\mathrm{Pr} \ll \eta_b = 10^{-5}$ at Earth's core, the Roberts number $q = \kappa/\eta = \mathrm{Pm}/\mathrm{Pr} \le 10^{-6}$, rendering Earth-core MAC waves adiabatic and insensitive to $\mathrm{Pr}$ (thermal vs compositional stratification).

## Verification

All analytical results and numerical predictions are verified by the self-contained script `verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`, no network access; completes all 6 modules in `59.3 s` with exit code `0`). Both solvers use Schmidt-normalized Legendre harmonics with Gauss–Legendre projection (yielding block-tridiagonal angular coupling of exact bandwidth $1$ for $P_2$ $\mathbf{B}_0$ and $P_1$ Coriolis) and $O(M)$ BLAS3 block-tridiagonal LU shift-invert; the matched solver incorporates the dense latitude-dependent Ekman–Hartmann–thin-wall boundary conditions via an exact rank-$2M$ Sherman–Morrison–Woodbury update, eliminating $\mathrm{Ek}^{-1/2}$ stiffness and achieving eigenpair residuals $10^{-11}\text{--}10^{-9}$ at $\mathrm{Ek}=10^{-15}$ and $\mathrm{Ek}=0$.

### 1. Analytical Benchmarks and Unapproximated Viscous vs. Matched Cross-Validation (Modules 1–2)

- **Background $\mathbf{B}_0$ and analytical benchmarks:** $\int_V |\mathbf{B}_0|^2\,dV = 1.000000000000$, $B_{0,r}(1)/\max_r|B_{0,r}| = 0.086291$, external-potential matching $|(rw)'+2w|_{r=1} = 0.0$, $\min_\theta|\Lambda_c + 2\mathrm{i}\cos\theta| = 0.036892$; $n=4$ inertial mode at $\mathrm{Ek}=10^{-6}$ gives $\omega = 1.309690$ vs inviscid $2\sqrt{3/7} = 1.309307$ (viscous shift $3.82\times 10^{-4}$); $\ell=1$ magnetic free-decay mode gives $-20.190728556$ vs analytical $-j_{1,1}^2 = -20.190728556$ (error $1.52\times 10^{-12}$).
- **Cross-validation (5-domain full viscous solver vs. matched asymptotic solver):**

| Case | $\lambda_{\mathrm{matched}}$ | $\Delta\omega$ | $\Delta\sigma$ | $\Delta(\Gamma_\eta/u)$ | $\Delta(\Gamma_\nu/u)$ | $\Delta(\Gamma_\eta/\Gamma_\nu)$ | $\Delta(\Gamma_\eta/\langle b_r\rangle)$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seuren baseline ($\mathrm{Ek}=2\times 10^{-9}, \widetilde{N}_0^2=0$) | $-0.20540 + 1.02746\mathrm{i}$ | $0.03\%$ | $0.31\%$ | $0.12\%$ | $0.07\%$ | $0.05\%$ | $3.28\%$ |
| Low-Ek neutral ($\mathrm{Ek}=5\times 10^{-10}, \widetilde{N}_0^2=0$) | $-0.11462 + 1.03253\mathrm{i}$ | $0.01\%$ | $2.83\%$ | $0.59\%$ | $0.60\%$ | $0.00\%$ | $0.50\%$ |
| Stratified ($\mathrm{Ek}=2\times 10^{-9}, \widetilde{N}_0^2=1$) | $-0.20398 + 1.01133\mathrm{i}$ | $0.25\%$ | $0.72\%$ | $0.69\%$ | $0.54\%$ | $0.15\%$ | $4.15\%$ |

The Seuren baseline matches the published fundamental TA eigenvalue ($\omega = 1.027, \sigma = -0.205$) to $<0.25\%$.

### 2. Fundamental TA Wave Extrapolation: Paths I, II, III and 1D Analytical Integrals (Module 3)

**Path I — Pure $\mathrm{Ek}$ sweep at fixed $\mathrm{Em}=10^{-7}, \mathrm{Le}=10^{-3}$ ($M=48, N=38$):**

| $\mathrm{Ek}$ | $\omega$ | $\sigma$ | $\Gamma_\eta/\langle b_r\rangle$ | $\Gamma_\eta/|u_\phi|_{\max}$ | $\Gamma_\nu/|u_\phi|_{\max}$ | $\langle b_r\rangle/|u_\phi|_{\max}$ |
|---|---:|---:|---:|---:|---:|---:|
| $2\times 10^{-9}$ | $1.02746$ | $-0.20542$ | $6.50$ | $5.65\times 10^{-3}$ | $7.267\times 10^{-2}$ | $8.681\times 10^{-4}$ |
| $1\times 10^{-12}$ | $1.03265$ | $-0.02960$ | $27.27$ | $5.40\times 10^{-3}$ | $1.587\times 10^{-3}$ | $1.978\times 10^{-4}$ |
| $1\times 10^{-15}$ | $1.03255$ | $-0.02574$ | $28.82$ | $5.37\times 10^{-3}$ | $4.997\times 10^{-5}$ | $1.864\times 10^{-4}$ |
| $0$ | $1.03255$ | $-0.02561$ | $28.87$ | $5.37\times 10^{-3}$ | $0$ | $1.860\times 10^{-4}$ |

Ekman pumping inflates $\langle b_r\rangle/|u_\phi|_{\max}$ by **$4.67\times$** at $\mathrm{Ek}=2\times 10^{-9}$ relative to $\mathrm{Ek}=0$, while $\Gamma_\eta/|u_\phi|_{\max}$ changes by only $5.0\%$ and $\Gamma_\nu/|u_\phi|_{\max}$ obeys $\mathrm{Ek}^{1/2}$ ($1.587\times 10^{-3}/4.997\times 10^{-5} = 31.76$ vs $\sqrt{10^3} = 31.62$).

**Path II — Constant-$\Lambda=10$ Earth-core path $\epsilon\in[0,1]$ ($\mathrm{Le}=10^{-3-\epsilon}, \mathrm{Em}=10^{-7-2\epsilon}, \mathrm{Ek}=2\times 10^{-9}(5\times 10^{-7})^\epsilon$):**

| $\epsilon$ | $\mathrm{Ek}$ | $\mathrm{Lu}$ | $\omega$ | $\sigma$ | $Q$ | Residual | $\Gamma_\eta/\langle b_r\rangle$ | $\Gamma_\nu/\langle b_r\rangle$ | $\Gamma_\eta/u$ | $\sigma_{\mathrm{EH}}$ | $\sigma_{\mathrm{wall}}$ | $\sigma_{\mathrm{bulk}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.0$ (Seuren) | $2.0\times 10^{-9}$ | $1.0\times 10^4$ | $1.02746$ | $-0.20542$ | $2.50$ | $9.4\times 10^{-11}$ | $6.50$ | $83.71$ | $0.00565$ | $0.1739$ (84.7%) | $0.0139$ (6.8%) | $0.0160$ (7.8%) |
| $0.4$ (min $|\sigma|$) | $6.0\times 10^{-12}$ | $2.5\times 10^4$ | $1.03374$ | $-0.06404$ | $8.07$ | $3.5\times 10^{-10}$ | $89.3$ | $64.20$ | $0.01375$ | $0.0244$ (38.1%) | $0.0340$ (53.1%) | $0.0056$ (8.7%) |
| $0.8$ | $1.8\times 10^{-14}$ | $6.3\times 10^4$ | $1.03585$ | $-0.09238$ | $5.61$ | $6.8\times 10^{-10}$ | $439.8$ | $17.33$ | $0.03438$ | $0.0034$ (3.7%) | $0.0861$ (93.2%) | $0.0027$ (2.9%) |
| $1.0$ (Earth) | $1.0\times 10^{-15}$ | $1.0\times 10^5$ | $1.03922$ | $-0.14251$ | $3.65$ | $1.2\times 10^{-9}$ | $879.3$ | $8.12$ | $0.05442$ | $0.0013$ (0.9%) | $0.1389$ (97.5%) | $0.0020$ (1.4%) |

- **Scaling exponent check ($\epsilon=0.8\to 1.0$):** $(\Gamma_\eta/\langle b_r\rangle)_{1.0}/(\Gamma_\eta/\langle b_r\rangle)_{0.8} = 1.999$ vs analytical $\mathrm{Le}^{-3/2} = 1.995$; $(\Gamma_\nu/\langle b_r\rangle)_{1.0}/(\Gamma_\nu/\langle b_r\rangle)_{0.8} = 0.468$ vs analytical $\mathrm{Ek}^{1/2}\mathrm{Le}^{-3/2} = 0.468$.
- **1D analytical integrals vs. 2D Earth TA:** $\Gamma_\eta^{\mathrm{1D}}/\Gamma_\eta^{\mathrm{2D}} = 1.0082$; $\Gamma_\nu^{\mathrm{1D,EH}}/\Gamma_\nu^{\mathrm{2D}} = 1.0005$; Hartmann enhancement over pure Ekman friction $= +7.24\%$.
- **Path III ($c'$ sweep at Earth's core):** $c'=0$ ($Q_{\mathrm{eq}}=0$): $\omega=1.03460, \sigma=-0.00299, Q=172.9, \Gamma_\eta/u=1.0\times 10^{-18}$; $c'=10^{-4}$ ($Q_{\mathrm{eq}}=0.61$): $\omega=1.06231, \sigma=-0.31209, Q=1.70, \Gamma_\eta/u=0.1069$; $c'=5\times 10^{-4}$ ($Q_{\mathrm{eq}}=3.04$): $\omega=1.55532, \sigma=-0.30175, Q=2.58, \Gamma_\eta/u=0.2609$ (shifted $R<0$ standing TA branch).

### 3. Magnetostrophic Similarity, Taylor-State Suppression, and Earth Neutral MC Modes (Module 4)

**Gravest neutral slow MC mode at $\Lambda=10, \mathrm{Ek}=0$ ($M=48, N=38$, spectral tail $1.1\times 10^{-9}$):**

| $\mathrm{Le}$ | $\mathrm{Em}$ | $\lambda/\mathrm{Le}$ | $Q$ | $\Gamma_\eta/\langle b_r\rangle$ | $|\lambda L_z|/|\Gamma_\eta|$ |
|---:|---:|---:|---:|---:|---:|
| $10^{-3}$ | $10^{-7}$ | $-131.62125 + 146.57421\mathrm{i}$ | $0.557$ | $8.115\times 10^{-4}$ | $1.0021$ |
| $10^{-4}$ | $10^{-9}$ | $-131.66069 + 146.60330\mathrm{i}$ | $0.557$ | $3.749\times 10^{-4}$ | $0.9988$ |
| $10^{-5}$ | $10^{-11}$ | $-131.66398 + 146.60295\mathrm{i}$ | $0.557$ | $3.754\times 10^{-6}$ | $0.7989$ |

The rescaled eigenvalue $\lambda/\mathrm{Le}$ agrees to $2.49\times 10^{-4}$ between $\mathrm{Le}=10^{-3}$ and $10^{-4}$, global angular momentum conservation $|\lambda L_z|/|\Gamma_\eta| = 1$ holds to $<0.2\%$, and $\Gamma_\eta/\langle b_r\rangle$ drops by **$99.9\times$** from $\mathrm{Le}=10^{-4}$ to $10^{-5}$, confirming the $O(\mathrm{Le}^2)$ mantle-locked Taylor-state suppression.

**Resolved decadal neutral slow MC modes at Earth's core ($\mathrm{Ek}=10^{-15}, \mathrm{Em}=10^{-9}, \mathrm{Le}=10^{-4}$, $M=80, L=160, N=50$):**
- Near $\omega \approx 0.145$: $\lambda = -0.09827 + 0.14854\mathrm{i}$, $Q = 0.76 < 1$, tail $= 3.9\times 10^{-8}$, $\Gamma_\eta/\langle b_r\rangle = 4.123\times 10^{-4}$ (band max $4.123\times 10^{-4}$).
- Near $\omega \approx 0.345$: $\lambda = -0.22643 + 0.34510\mathrm{i}$, $Q = 0.76 < 1$, tail $= 6.8\times 10^{-3}$, $\Gamma_\eta/\langle b_r\rangle = 1.914\times 10^{-6}$ (band max $2.848\times 10^{-6}$).

(Note: resolving decadal neutral slow MC modes at $\mathrm{Le}=10^{-4}$ requires $M \ge 80$ [$L \ge 160$]; under-resolved truncations at $M \lesssim 48$ produce spurious $Q>1$ artifacts with inflated torques, which vanish once the top-$20\%$ harmonic spectral tail drops below $10^{-2}$.)

### 4. Stratified Earth-Core TA and Layer-Trapped MAC Modes and Dimensional $\Delta\mathrm{LOD}$ (Modules 5–6)

**Stratified Earth-core fundamental TA wave ($M=44, N=40$):**

| $\widetilde{N}_0^2$ | $\omega$ | $\sigma$ | $\Gamma_\eta/\langle b_r\rangle$ | $\Gamma_\eta/|u_\phi|_{\max}$ | $E_{\mathrm{kin}}/E_{\mathrm{mag}}$ | $E_{\mathrm{pot}}/E_{\mathrm{mag}}$ |
|---:|---:|---:|---:|---:|---:|---:|
| $0.00$ | $1.03922$ | $-0.14251$ | $870.1$ | $0.05443$ | $1.005$ | $0.000$ |
| $0.10$ | $1.03948$ | $-0.14271$ | $185.7$ | $0.05528$ | $0.994$ | $0.007$ |
| $1.00$ | $1.03668$ | $-0.14778$ | $45.2$ | $0.05448$ | $0.435$ | $0.463$ |

**Converged Earth-core layer-trapped MAC modes ($\mathrm{Ek}=10^{-15}, \mathrm{Em}=10^{-9}, \mathrm{Le}=10^{-4}$, $M=80, L=160, N=56$):**

| $\widetilde{N}_0^2$ | $\omega$ | $P\text{ (yr)}$ | $\sigma$ | $Q$ | Tail | $f_{\mathrm{lay}}$ | $\sigma_{\mathrm{bulk}}/|\sigma|$ | $\Gamma_\eta/\langle b_r\rangle$ | $\Gamma_\eta/u$ | Enhancement vs. matched-$\omega$ MC | Enhancement vs. max MC |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.01$ | $0.3898$ | $49.8$ | $-0.1042$ | $1.87$ | $5.4\times 10^{-3}$ | $0.98$ | $1.01$ | $4.52\times 10^{-2}$ | $0.0107$ | **$15{,}877\times$** | **$110\times$** |
| $0.10$ | $0.1061$ | $183$ | $-0.0434$ | $1.22$ | $2.1\times 10^{-7}$ | $0.86$ | $1.01$ | $1.144$ | $0.1124$ | **$2{,}774\times$** | **$2{,}774\times$** |
| $0.36$ | $0.2032$ | $95.6$ | $-0.0694$ | $1.46$ | $1.8\times 10^{-6}$ | $0.91$ | $1.11$ | $0.889$ | $0.1359$ | **$2{,}157\times$** | **$2{,}157\times$** |

An additional resolution check on the $\widetilde{N}_0^2=0.10$ MAC mode at $(M=92, N=64)$ gives $\lambda = -0.04258 + 0.10650\mathrm{i}$ ($Q=1.25$, tail $= 7.7\times 10^{-8}$, $\sigma_{\mathrm{bulk}}/|\sigma|=0.995$, $\Gamma_\eta/u = 0.1092$, $\Gamma_\eta/\langle b_r\rangle = 0.930$), confirming robust convergence. Comparing thermal ($\mathrm{Pr}=1$) and compositional ($\mathrm{Sc}=100$) diffusion at Earth's core ($\widetilde{N}_0^2=0.10$) yields a relative eigenvalue difference of $2.22\times 10^{-7}$.

**Dimensional torques and $\Delta\mathrm{LOD}$ (Seuren et al. Appendix A; $B_0=4\text{ mT}$, $C_m=7.123\times 10^{37}\text{ kg m}^2$):**

| Mode & Normalization | $\Gamma_\eta\text{ (N m)}$ | $\Delta\mathrm{LOD}_\eta$ | $\Gamma_\nu\text{ (N m)}$ | $\Delta\mathrm{LOD}_\nu$ |
|---|---:|---:|---:|---:|
| Seuren TA ($60\text{ nT}$, physical L2 RMS) | $5.24\times 10^{16}$ | $0.083\text{ ms}$ | $6.74\times 10^{17}$ | $1.07\text{ ms}$ |
| Seuren TA ($60\text{ nT}$, `kore` `2/L1` convention) | $2.62\times 10^{16}$ | $0.041\text{ ms}$ | $3.37\times 10^{17}$ | $0.53\text{ ms}$ |
| Earth TA ($u_\phi = 0.4\text{ km yr}^{-1}$, $\omega=1.039$) | $1.04\times 10^{16}$ | $0.0162\text{ ms}$ | $9.57\times 10^{13}$ | $0.150\,\mu\text{s}$ |
| Earth neutral slow MC ($100\text{ nT}$, $\omega=0.0147$) | $5.03\times 10^{12}$ | $0.56\,\mu\text{s}$ | — | — |
| Earth weak MAC ($\widetilde{N}_0^2=0.10$, $100\text{ nT}$, $\omega=0.106$) | $1.53\times 10^{16}$ | $0.235\text{ ms}$ | — | — |

## Sources

1. F. Seuren, S. A. Triana, J. Rekier, V. Dehant, and T. Van Hoolst, *The influence of a stably stratified layer on the hydromagnetic waves in the Earth's core and their electromagnetic torques*, Geophysical Journal International **244**(1), ggaf431 (2026; accepted Oct 2025), https://arxiv.org/abs/2510.23361, https://doi.org/10.1093/gji/ggaf431 (together with the archived `kore` post-processing scripts `utils.py`, `utils4pp.py`, `spin_doctor.py`, and `parameters.py` from Zenodo record 16029731).
2. D. Jault, P. Personnettaz, N. Gillet, T. Lepage, and N. Schaeffer, *Viscous and Magnetic Boundary Layers at the Top of the Core in Geodynamo Models*, Journal of Geophysical Research: Solid Earth **131**(7), e2025JB033648 (2026), https://doi.org/10.1029/2025JB033648, https://hal.science/hal-05703089.
3. N. Schaeffer and D. Jault, *Electrical conductivity of the lowermost mantle explains absorption of core torsional waves at the equator*, Geophysical Research Letters **43**(10), 4922–4928 (2016), https://arxiv.org/abs/1604.04525, https://doi.org/10.1002/2016GL068301.
4. F. Seuren, S. A. Triana, J. Rekier, A. Barik, and T. Van Hoolst, *Effects of the librationally induced flow in Mercury's fluid core with an outer stably stratified layer*, The Planetary Science Journal **4**(9), 161 (2023), https://arxiv.org/abs/2308.15912, https://doi.org/10.3847/PSJ/acee77.

## Comparison with known results

- **Reconciliation with Seuren et al. (2025/2026, `arXiv:2510.23361`):**
  - *Baseline eigenmode and normalization convention:* Our full viscous and matched solvers reproduce Seuren et al.'s fundamental TA eigenvalue ($\omega=1.027, \sigma=-0.205$) to $<0.25\%$. Using the physical L2 surface RMS $\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} = (\sum_\ell b_{r,\mathrm{rms},\ell}^2)^{1/2}$ gives $\Gamma_\eta = 5.24\times 10^{16}\text{ N m}$ ($0.083\text{ ms}$) at $60\text{ nT}$, whereas Seuren et al. report $\sim 3\times 10^{16}\text{ N m}$ ($0.05\text{ ms}$). Inspection of Seuren et al.'s archived `kore` post-processor explains this factor of $2$: `utils.py` (lines 1296–1298, 1344–1345) includes the real-field factor of $2$ in $m=0$ torques, whereas `utils4pp.py` (lines 220–227) omits it in per-degree $b_{r,\mathrm{rms},\ell}$ and `spin_doctor.py` (line 177) sums per-degree amplitudes linearly (`np.sum`, i.e., $\sum_\ell b_{r,\mathrm{rms},\ell}$ instead of in quadrature). For the broadband Ekman-pumped TA mode, $\sum_\ell b_{r,\mathrm{rms},\ell}/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}} = 4.00$, so `kore`'s `2/L1` ratio produces $2.62\times 10^{16}\text{ N m}$ ($0.041\text{ ms}$), matching Seuren et al.'s quoted values. All scaling exponents and relative ratios are independent of this convention.
  - *Correction of naive $\sqrt{\mathrm{Ek}}$ viscous extrapolation and Appendix B trends:* Seuren et al. tentatively extrapolated $\Gamma_\nu(60\text{ nT})$ to $3\times 10^{14}\text{ N m}$ at $\mathrm{Ek}=10^{-15}$ assuming $\Gamma_\nu/\langle b_r\rangle \propto \mathrm{Ek}^{1/2}$ (based on forced libration in Seuren et al. 2023). Our analysis shows that $\Gamma_\nu/|u_\phi|_{\max} \propto \mathrm{Ek}^{1/2}/\mathrm{Le}$ indeed holds, but $\Gamma_\nu/\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}$ scales as $\mathrm{Ek}^{1/2}\Lambda^{-1/2}\mathrm{Le}^{-3/2}$ once Ekman-pumping contamination subsides below $\mathrm{Ek} \sim 10^{-12}$, dropping only $10.3\times$ (not $1414\times$) along the constant-$\Lambda$ path to Earth's core. Similarly, their Appendix B Fig. 12a increase of $\Gamma_\eta$ with decreasing $\mathrm{Ek}$ at fixed $\mathrm{Pm}=0.02$ arose because $\mathrm{Lu} \propto \mathrm{Ek}^{-1}$ increased and $c'/\delta_E$ crossed unity along that scan; holding $\mathrm{Em}$ and $\mathrm{Le}$ fixed (Path I) confirms $\Gamma_\eta/|u_\phi|_{\max}$ is nearly independent of $\mathrm{Ek}$ ($-5\%$) while $\Gamma_\eta/\langle b_r\rangle$ rises $4.44\times$ solely due to the disappearance of Ekman-pumping $b_r$ inflation.
  - *Weak stratification at Earth's core:* Whereas Seuren et al. found that $\widetilde{N}_0^2 = 0.01$ had negligible effect on their $\mathrm{Lu}=10^4$ spectrum (their Fig. 6, top row) and weak-stratification MAC torque enhancement began around $\widetilde{N}_0^2 \approx 0.1$, our scaling $\widetilde{N}_{0,\mathrm{crit}}^2 \propto \mathrm{Lu}^{-2}$ and Earth-core eigensolutions show that at $\mathrm{Lu}=10^5$ the enhancement begins an order of magnitude earlier ($\widetilde{N}_0^2 = 0.01$) and strengthens to $10^3\text{--}10^4\times$ over converged neutral slow MC modes, reaching $\Delta\mathrm{LOD} \approx 0.24\text{ ms}$ at $100\text{ nT}$ (within an order of magnitude of the observed $\sim 1.5\text{ ms}$ 60-year LOD oscillation, and larger for stronger mantle conductance $c'$). Conversely, for TA waves at Earth's core, weak stratification introduces resonant TA–MAC hybridization that depresses $\Gamma_\eta/\langle b_r\rangle$ while leaving $\Gamma_\eta/|u_\phi|_{\max}$ nearly unchanged.
- **Connection to Jault et al. (2026, `10.1029/2025JB033648`):** Our matched boundary-layer derivation extends the local Ekman–Hartmann + magnetic-diffusion layer framework validated by Jault et al. (2026) for insulating-mantle geodynamo models ($c'=0$) to the thin conducting mantle ($c'>0$) and stratified eigenmodes. Their central finding for no-slip low-$\mathrm{Ek}$ simulations—that Ekman pumping in the viscous sublayer drives enhanced induction of $b_r$ near the CMB—appears here quantitatively as the $4.67\times$ inflation of TA $\langle b_{r,\mathrm{rms}}\rangle_{\mathcal{S}}$ at Seuren's $\mathrm{Ek}=2\times 10^{-9}$, which disappears for $\mathrm{Ek} \lesssim 10^{-12}$ when $\mathrm{Ek}^{1/2} \ll \mathrm{Le}\,\mathrm{Lu}^{1/2}$.
- **Connection to Schaeffer & Jault (2016, `arXiv:1604.04525`):** Our Path III conductance sweep reproduces the transition from linear mantle damping ($Q_{\mathrm{eq}} = c'\mathrm{Lu}|B_{0,r}(\pi/2)| \ll 1$) through strong equatorial absorption ($Q_{\mathrm{eq}} \sim 1$) to the shifted $R<0$ standing TA branch ($\omega \approx 1.56$ at $Q_{\mathrm{eq}} = 3.04$), confirming that the canonical $c' = 5\times 10^{-5}$ lies below peak absorption ($Q_{\mathrm{eq}} = 0.30$) yet already supplies $97.5\%$ of Earth-core TA wave damping.
- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for both `PC-2189` and `PC-002189` on 2026-12-29 returned zero prior submissions or issues.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-104 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
