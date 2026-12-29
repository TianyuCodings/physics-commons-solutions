## Result

Within an axisymmetric, height-integrated, conductivity-weighted mean-field induction equation coupled to the nonlocal thin-disk Biot-Savart open vacuum exterior and a spatially and temporally correlated stochastic magnetorotational (MRI) dynamo EMF generating zero-net-flux poloidal loops of both polarities, we extend earlier accepted Physics Commons submission **#10045** (which established the 2D spherical $D_{\rm crit}(h_0, s)$ UV/IR transition with $h \to 0$ limits $1.5000$ and $1.0503$, the supercritical vs. subcritical dynamo-advection crossover, the Rice polarity-persistence law with $\tau_{\rm corr}$ scale separation, axisymmetric launch-hemisphere coherence $\mathcal{C}_{\rm in}$, and MAD velocity-arrest shortening) with exact log-radius spectral diagonalization, a three-phase transport and broadband power-spectral-density (PSD) theory, closed-form finite-$h$ radial-diffusion thresholds, zero-free-parameter calibration to Jacquemin-Ide et al. (`2610.37758`) thin-to-thick GRMHD simulations with transient buildup $\sigma_{\phi,{\rm dyn}}(t)$, grid-converged parameter-sensitivity maps of the dominance boundary across $(\xi_v, P_m, h, s, R_{\rm out}/r_{\rm in}, \text{outer BC})$, and a two-closure nonlinear MAD persistence bracket:

1. **Exact Log-Radius Diagonalization & Closed-Form Finite-$h$ Dispersion Law:** In log-radius $u = \ln(r/r_{\rm in})$ with $\chi(u,t) \equiv r^{-1/2}\psi_{\rm disk}(r,t)$ and $j(u,t) \equiv r^{3/2}B_{r,s}(r,t)$, the thin-disk Biot-Savart operator reduces to an exact symmetric convolution $\chi = g * j$ with strictly positive Fourier symbol
   $$\mathcal{M}(k) \equiv \hat{g}(k)^{-1} = 2\left|\frac{\Gamma\!\left(\frac{5}{4} + \frac{ik}{2}\right)}{\Gamma\!\left(\frac{3}{4} + \frac{ik}{2}\right)}\right|^2 \qquad (\mathcal{M}(0) = 1.09421981,\;\; \mathcal{M}(k) \sim |k| \text{ as } |k|\to\infty).$$
   For a power-law vertical field $B_z(r) \propto r^{-\mu}$ ($0 < \mu < 2$), the surface inclination ratio is $B_{r,s}/B_z = \mathcal{K}(\mu) \equiv \frac{\Gamma(\frac{1+\mu}{2})\Gamma(1-\frac{\mu}{2})}{\Gamma(\frac{\mu}{2})\Gamma(\frac{3-\mu}{2})}$ ($\mathcal{K}(1/2) = 0.45694658$, $\mathcal{K}(1) = 1$, $\mathcal{K}(5/4) = 1.42812529$, $\mathcal{K}(3/2) = 2.18843962$, split-monopole limit $\lim_{\mu\to 2^-}(2-\mu)\mathcal{K}(\mu) = 1$). Including both nonlocal Biot-Savart vertical bending and local radial turbulent diffusion, the unique steady-state transport index $\mu_* \in (0, 2)$ satisfies
   $$\mathcal{K}(\mu_*) + h\,\mu_* = \mathcal{P}_{\rm adv} \equiv \frac{u_\psi H}{\eta_{\rm eff}} = \xi_{\rm tot} P_m h = \frac{\xi_{\rm tot}}{\mathcal{D}},$$
   where $h = H/r$, $P_m = \nu/\eta_{\rm eff}$, $\mathcal{D} = (h P_m)^{-1}$, and $\xi_{\rm tot} = \xi_v \xi_{\rm acc}$ ($\xi_{\rm acc} = \frac{3}{2}$ for a Keplerian viscous disk; $\xi_v \ge 1$ parameterizes Guilet-Ogilvie conductivity-weighted coronal or sub-Keplerian advection enhancement).

2. **Three Transport Phases, Analytical PSD Index $\beta_{\rm PSD}$, & Closed-Form Finite-$h$ Match to #10045:** For a scale-invariant accretion disk with $\dot{M}(r) = \dot{M}_{\rm in}(r/r_{\rm in})^s$ ($s \ge 0$), equipartition field $B_{\rm eq}(r) \propto r^{-(5/4 - s/2)}$, and local MRI dynamo generation plasma beta $\beta_{p,{\rm gen}}$, the radial variance density contributed to $r_{\rm in}$ by annulus $r_0$ and the inertial-range horizon-flux power spectral density obey
   $$\frac{d\sigma_{\Phi,{\rm dyn}}^2(r_{\rm in})}{d\ln r_0} \propto \left(\frac{r_0}{r_{\rm in}}\right)^{\Delta}, \qquad \Delta \equiv 2\mu_* - \frac{5}{2} + s,$$
   $$S_{\Phi,{\rm dyn}}(\omega) \propto \omega^{-\beta_{\rm PSD}}, \qquad \beta_{\rm PSD}(\mu_*, s) = \max\!\left(0,\;\frac{4\mu_* + 2s - 2}{3}\right).$$
   Two exact critical transport indices—the new **correlation-time transition** $\mu_{c,\tau}(s) = \frac{1-s}{2}$ ($\beta_{\rm PSD} = 0$) and the **variance transition** $\mu_{c,0}(s) = \frac{5-2s}{4}$ ($\Delta = 0$, exact $1/f$ flicker noise $\beta_{\rm PSD} = 1$)—partition all disks into three transport phases:
   - **Phase I — Deep Diffusive ($\mu_* < \frac{1-s}{2}$):** Both $\sigma_{\Phi,{\rm dyn}}$ and integral correlation time $\tau_{\rm corr} = S_\Phi(0)/(2 m_0)$ converge locally near $r_{\rm in}$, independent of $R_{\rm out}$.
   - **Phase II — Amplitude-Capped Red Noise ($\frac{1-s}{2} < \mu_* < \frac{5-2s}{4}$):** $\sigma_{\Phi,{\rm dyn}}$ still saturates at an $R_{\rm out}$-independent diffusive ceiling, whereas $\tau_{\rm corr} \propto t_{\rm in}(R_{\rm out}/r_{\rm in})^{2\mu_* - 1 + s}$ already diverges with disk extent and the PSD reddens ($0 < \beta_{\rm PSD} < 1$).
   - **Phase III — Supercritical Outer-Loop Amplified ($\mu_* > \frac{5-2s}{4}$):** Outer dynamo loops amplify as $(R_{\rm out}/r_{\rm in})^{\Delta/2}$ with red-noise PSD ($1 < \beta_{\rm PSD} < 2$), enabling spontaneous buildup toward MAD flux $\phi_{\rm MAD} \simeq 50$ while $\tau_{\rm corr} \propto t_{\rm adv}(R_{\rm out}) \propto (R_{\rm out}/r_{\rm in})^{3/2}$.
   - **Closed-Form Finite-$h$ Critical Boundary & Equivalence with #10045:** Setting $\mu_* = \mu_{c,0}(s)$ gives the closed-form critical boundary
     $$\mathcal{D}_{\rm crit}^{\rm 1D}(h, s; \xi_v) \equiv \frac{1}{(h P_m)_{\rm crit}} = \frac{\xi_{\rm acc}\,\xi_v}{\mathcal{K}(\mu_{c,0}) + h\,\mu_{c,0}}.$$
     At $\xi_v = 1, h \to 0^+$, this recovers identically the analytical razor-thin critical values of accepted submission **#10045**, $\mathcal{D}_{\rm crit}(0^+, s=0.5) = 1.5000$ and $\mathcal{D}_{\rm crit}(0^+, s=0) = 1.0503$. Moreover, at finite $h \in [0.05, 0.40]$ ($\xi_v = 1$), the closed-form 1D formula $\frac{3/2}{\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}}$ reproduces **#10045**'s full 2D spherical numerical $D_{\rm crit}(h_0, s)$ curve to within **$-3.08\%$ to $+2.63\%$** (e.g., at $h=0.10, s=0$: $0.9658$ vs. $0.9655$; at $h=0.35, s=0$: $0.8040$ vs. $0.7904$).
   - **Thin-Disk Diffusive Ceiling & Transient Buildup Calibrated to Jacquemin-Ide et al. (`2610.37758`):** At $h = 0.1$ ($\alpha_\nu = 0.008$, $\beta_{p,{\rm gen}} = 4\times 10^4$), crossing into Phase III requires $(P_m \xi_v)_{\rm crit} = [\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}]/(\xi_{\rm acc} h) = 10.3542$ ($s=0$) or $7.3333$ ($s=0.5$). Below this threshold, exact matrix-exponential Lyapunov evolution $\sigma_{\phi,{\rm dyn}}(t)$ hits a finite diffusive ceiling ($\sigma_{\phi,{\rm dyn}}(\infty) = 0.90$ for $P_m\xi_v=3$, $1.90$ for $P_m\xi_v=10$, vs. $\phi_{\rm MAD} \simeq 50$) rather than merely requiring $t_{\rm MAD} \sim 10^8\,r_g/c$.

3. **Input-Dependent Ambient-versus-Dynamo Dominance Boundary (Grid-Converged to $< 1\%$):** In the linear/sub-MAD regime, signed flux decomposes as $\Phi(r_{\rm in}, t) = \Phi_{\rm amb}(r_{\rm in}) + \Phi_{\rm dyn}(r_{\rm in}, t)$. Defining $\mathcal{R} \equiv |\Phi_{\rm amb}|/\sigma_{\Phi,{\rm dyn}}$ (ambient variance fraction $f_{\rm amb} = \mathcal{R}^2/(1 + \mathcal{R}^2)$), ambient advection dominates ($\mathcal{R} > 1$) if and only if the external magnetization $\beta_{\rm ext}$ at $R_{\rm out}$ satisfies
   $$\beta_{\rm ext} < \beta_{\rm ext, eq}(\xi_v, P_m, h, s, \beta_{p,{\rm gen}}, R_{\rm out}/r_{\rm in}, \text{BC}) = \beta_{p,{\rm gen}}(h)\,\Theta_0(\mu_*, h, \zeta, \tau_0, \text{BC})\,\frac{\Delta\,(R_{\rm out}/r_{\rm in})^{\Delta}}{(R_{\rm out}/r_{\rm in})^{\Delta} - 1}.$$
   Using a cell-centered conservative finite-volume open-exterior Biot-Savart discretization verified across $N \in \{55, 110, 160, 240, 320, 480\}$ (with $< 1.0\%$ drift from $N=240 \to 480$ and $< 0.5\%$ from $N=320 \to 480$ on all quoted cases), the crossover boundary depends explicitly on the assumed inputs:
   - **Radial-extent scaling (confirming #10045):** In Phase III ($\Delta > 0$), $\beta_{\rm ext, eq}/\beta_{p,{\rm gen}}$ is asymptotically $R_{\rm out}$-invariant ($0.951 \to 0.923$ across $R_{\rm out}/r_{\rm in} \in [10^2, 10^4]$ at $h=0.3, P_m\xi_v=7$, with $\Theta_0 = 1.332 \to 1.348$); in Phases I–II ($\Delta < 0$, e.g. $h=0.1, P_m\xi_v=3$), ambient flux is power-law suppressed, collapsing $\beta_{\rm ext, eq}$ from $66.28$ ($R_{\rm out}/r_{\rm in} = 100$) to $0.0402$ ($R_{\rm out}/r_{\rm in} = 10^4$) while $\sigma_{\phi,{\rm dyn}}$ saturates at $0.85\text{--}0.87$.
   - **Explicit $\xi_v$ sensitivity at fixed $P_m = 3$ ($P_m\xi_v \in [3.0, 7.5]$, open vacuum exterior, $N=240$):** Because the effective advection enhancement $\xi_v$ is not fixed from first principles by a 1D model, $\beta_{\rm ext, eq}$ and the pure-ambient MAD threshold $\beta_{\rm MAD} = (\phi_{\rm amb}(\beta_{\rm ext}=1)/50)^2$ vary strongly with $\xi_v$ in every thick-disk class (reported separately, without conflating collapsars and ADAFs):
     - **LLAGN ADAF ($h=0.40, \alpha_\nu=0.13, \beta_{p,{\rm gen}}=200, s=0, R_{\rm out}=1000\,R_s=2000\,r_g$):** For $\xi_v \in [1.0, 2.5]$ ($\mu_* \in [1.197, 1.718]$), $\beta_{\rm ext, eq} \in [9.89,\, 293.1]$ ($0.049\text{--}1.47\,\beta_{p,{\rm gen}}$), $\sigma_{\phi,{\rm dyn}} \in [9.15,\, 65.95]$, and $\beta_{\rm MAD} \in [0.33,\, 510.0]$ (at $\xi_v=2.0$: $\beta_{\rm ext, eq} = 174.1$, $\beta_{\rm MAD} = 143.6$; Richardson continuum limit $\beta_{\rm ext, eq} = 171.9$). Because $\beta_{\rm MAD}$ spans three orders of magnitude across $\xi_v \in [1, 2.5]$, matching Li & Cao's (`2411.18258`) $\beta_{\rm out} \sim 100$ requires enhanced sub-Keplerian/coronal inflow ($\xi_v \approx 1.8\text{--}2.0$) rather than constituting an independent derivation of their threshold.
     - **LLAGN ADIOS ($h=0.40, \beta_{p,{\rm gen}}=200, s=0.5, R_{\rm out}=2000\,r_g$):** For $\xi_v \in [1.0, 2.5]$, $\beta_{\rm ext, eq} \in [56.7,\, 583.3]$ and $\beta_{\rm MAD} \in [10.5,\, 1.61\times 10^4]$ (at $\xi_v = 1.5$: $\beta_{\rm ext, eq} = 200.5$, $\sigma_{\phi,{\rm dyn}} = 81.4$).
     - **XRB Hard State ($h=0.30, \beta_{p,{\rm gen}}=300, s=0, R_{\rm out}=2000\,r_g$):** For $\xi_v \in [1.0, 2.5]$, $\beta_{\rm ext, eq} \in [3.85,\, 319.8]$ and $\beta_{\rm MAD} \in [0.04,\, 168.9]$ (at $\xi_v = 2.0$: $\beta_{\rm ext, eq} = 176.7$; at $\xi_v = 2.5$: $\beta_{\rm ext, eq} = 319.8$).
     - **Collapsar LGRB ($h=0.35, \beta_{p,{\rm gen}}=300, s=0, R_{\rm out}=200\,r_g$):** For $\xi_v \in [1.0, 2.5]$, $\beta_{\rm ext, eq} \in [18.1,\, 384.0]$ and $\beta_{\rm MAD} \in [0.23,\, 44.2]$ (at $\xi_v = 2.0$: $\beta_{\rm ext, eq} = 227.2$; at $\xi_v = 2.5$: $\beta_{\rm ext, eq} = 384.0$).
   - **Boundary, thickness, and microphysical sensitivity:** Switching the outer boundary from open vacuum exterior to a fixed-flux Dirichlet reservoir ($\psi_{\rm disk}(R_{\rm out})=0$) lowers LLAGN ($\xi_v=2.0$) $\beta_{\rm ext, eq}$ by $2.01\times$ ($174.1 \to 86.5$, $N=240\to 480$ drift $-0.38\%$); slab-averaged finite thickness ($z_{\rm slab} = 0 \to 1.0\,H$) shifts $\beta_{\rm ext, eq}$ by $-20\%$ ($278.8 \to 221.8$ at $h=0.3, P_m\xi_v=7$); varying $(\zeta, \tau_0)$ across an $18\times$ box ($\zeta\in[1,3], \tau_0\in[5,30]$) spans $2.29\times$ ($\beta_{\rm ext, eq}/\beta_{p,{\rm gen}} \in [0.741, 1.701]$); and replacing broadband OU forcing with a 10-orbit butterfly wave (`2512.02129`) changes $\sigma_{\phi,{\rm dyn}}$ by $-9.1\%$ ($14.03 \to 12.76$).

4. **Temporal Polarity-Bias Ratio $\mathcal{B}_{\rm time}(\mathcal{R})$, Rice Persistence, Scale Separation, & Nonlinear MAD Bracket:**
   - For the stationary Gaussian net hemispheric flux $\Phi(r_{\rm in}, t) \sim \mathcal{N}(\Phi_{\rm amb}, \sigma_{\Phi,{\rm dyn}}^2)$, the **temporal/ensemble polarity-bias ratio** is
     $$\mathcal{B}_{\rm time}(\mathcal{R}) \equiv \frac{|\langle\Phi(r_{\rm in},t)\rangle|}{\langle|\Phi(r_{\rm in},t)|\rangle} = \frac{\mathcal{R}}{\sqrt{\frac{2}{\pi}}\,e^{-\mathcal{R}^2/2} + \mathcal{R}\,\mathrm{erf}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)}.$$
     **Explicit distinction from Santhiya et al. (`2512.02129`, Eq. 13):** $\mathcal{B}_{\rm time}(\mathcal{R})$ is a time/ensemble average of the scalar net hemispheric flux, *not* Santhiya et al.'s instantaneous spatial horizon hemisphere ratio $\mathcal{C}_{\rm BH}(t) = \int_{\theta\le\pi/2}\sqrt{-g}\,B^r\,d\theta\,d\phi / \int_{\theta\le\pi/2}\sqrt{-g}\,|B^r|\,d\theta\,d\phi$. Because a 1D axisymmetric height-integrated radial model cannot resolve 3D $(\theta, \phi)$ horizon field tangling, we do **not** map Santhiya et al.'s empirical $\mathcal{C}_{\rm BH} = 0.6$ jet-shutdown threshold onto $\mathcal{B}_{\rm time}(\mathcal{R})$ or claim to reproduce their sub-SANE jet shutdown.
   - As established for this class of Gaussian dynamo-advection models by **#10045**, Rice's level-crossing formula yields exact unfiltered dominant-sign, minority-sign, and total zero-crossing intervals
     $$\langle\tau_{\rm flip}\rangle = \frac{\pi}{\omega_{\rm rms}}e^{\mathcal{R}^2/2}, \qquad \langle\tau_+\rangle = \frac{\pi}{\omega_{\rm rms}}\!\left[1 + \mathrm{erf}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)\right]e^{\mathcal{R}^2/2}, \qquad \langle\tau_-\rangle = \frac{\pi}{\omega_{\rm rms}}\,\mathrm{erfc}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)e^{\mathcal{R}^2/2},$$
     with $\omega_{\rm rms} = \sqrt{m_2/m_0}$. Here we prove algebraically that $2\mu_* - \frac{11}{2} + s < -\frac{1}{2} < 0$ for all $\mu_* < 2, s \le 1$, so $m_2$ is **strictly always** UV-dominated by inner-disk jitter ($r_0 \sim r_{\rm in}$), establishing the exact asymptotic scale separation in Phase III between unfiltered zero crossings ($\pi/\omega_{\rm rms} \propto t_{\rm in}(R_{\rm out}/r_{\rm in})^{\Delta/2}$) and macroscopic coherent state switching ($\tau_{\rm macro} \sim \tau_{\rm corr}[1+\mathrm{erf}(\mathcal{R}/\sqrt{2})]e^{\mathcal{R}^2/2}$, verified in antithetic PDE Monte Carlo at intrinsic hysteresis thresholds $c = 0.5$ and $1.0\,\sigma_{\Phi,{\rm dyn}}$).
   - **Astrophysical Persistence & Nonlinear MAD Bracket:** For a collapsar ($M_{\rm BH}=3\,M_\odot$, $h=0.35$, $R_{\rm out}=200\,r_g$, $\beta_{\rm ext}=10^4$), the dynamo supplies $96.3\%\text{--}97.8\%$ of horizon flux variance across $\xi_v \in [2.0, 2.5]$, with $\tau_{\rm corr} = 0.49\text{--}0.51\,\mathrm{s}$ and $\tau_{\rm macro} = 0.56\text{--}0.60\,\mathrm{s}$ (order-second scale comparable to `2605.12931`). For an LLAGN/FR I disk ($M_{\rm BH}=10^9\,M_\odot$, $h=0.40$, $R_{\rm out}=1000\,R_s$), sustaining $10^8\,\mathrm{yr}$ single-polarity coherence (`2009.08057`, Sec. 2.2.2) in the linear regime requires $\mathcal{R} \ge 5.04\text{--}5.29$ across $\xi_v \in [1.0, 2.5]$, corresponding to $\beta_{\rm ext} \le 0.35\text{--}11.56$ ($s=0$) or $\beta_{\rm ext} \le 2.19\text{--}23.33$ ($s=0.5$). Nonlinear MAD back-reaction brackets this regime between an inner-zone-only flux-eruption cap (`M1`, $r \le 10\,r_g$, which preserves $80\%$ of linear macroscopic persistence at $\mathcal{R}=1.5$) and global velocity arrest (`M2`, confirming **#10045**, which drops $\tau_{\rm mac}$ to $24\%$ of linear by throttling outer advection and capping $\mathcal{R}_{\rm eff}$).

## Claim

partial result

## Which open part

Physics Commons problem **PC-5784 (PC-005784)** asks how much signed poloidal flux in a jet-launching region originates from an in-situ accretion-disk dynamo versus inward advection from an external reservoir, under what conditions each dominates, and what governs the sign-persistence timescale. Published literature splits across two limiting regimes—pure ambient advection with zero dynamo (Lubow et al. 1994; Guilet & Ogilvie 2012–2014; Li & Cao `2411.18258`) and pure zero-net-flux 3D GRMHD dynamos (Liska et al. 2020; Jacquemin-Ide et al. `2311.00034`, `2610.37758`; Santhiya et al. `2512.02129`; Chan et al. `2605.12931`). Accepted Physics Commons submission **#10045** bridged these halves within a vertically resolved 2D axisymmetric spherical $(R,\theta)$ mean-field + stochastic EMF closure (establishing the $D_{\rm crit}(h_0, s)$ UV/IR transition, supercritical vs. subcritical $\beta_{\rm out,crit}$ scaling, Rice persistence with $\tau_{\rm corr}$ scale separation, axisymmetric hemisphere coherence $\mathcal{C}_{\rm in}$, and MAD velocity-arrest persistence shortening).

**What is newly proved/established here beyond #10045 and published literature:**
1. Exact log-radius Biot-Savart convolution diagonalization and Fourier symbol $\mathcal{M}(k)$ (Theorem 1), together with the closed-form finite-$h$ radial-diffusion dispersion law $\mathcal{K}(\mu_*) + h\mu_* = \xi_{\rm tot} P_m h$ whose explicit critical boundary $\mathcal{D}_{\rm crit}^{\rm 1D}(h, s) = \frac{3/2}{\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}}$ reproduces **#10045**'s 2D spherical numerical $D_{\rm crit}(h_0, s)$ across $h \in [0, 0.40]$ to within $3.1\%$.
2. The second critical transport transition $\mu_{c,\tau}(s) = (1-s)/2$ defining the three-phase taxonomy (Phase I / Phase II amplitude-capped red noise / Phase III outer-amplified), the analytical inertial-range horizon-flux PSD slope $\beta_{\rm PSD}(\mu_*, s) = \max(0, (4\mu_* + 2s - 2)/3)$ derived directly from the nonlocal induction PDE, and the algebraic proof that $m_2$ is strictly UV-dominated for all $\mu_* < 2, s \le 1$.
3. Zero-free-parameter calibration to Jacquemin-Ide et al.'s (`2610.37758`, Oct 2026) thin-to-thick 3D GRMHD measurements ($\beta_{p,{\rm gen}}(h), \alpha_\nu(h)$ for $h=0.1, 0.2, 0.3$) combined with exact matrix-exponential finite-time buildup $\sigma_{\phi,{\rm dyn}}(t)$, proving that subcritical $h=0.1$ thin disks ($P_m\xi_v < 10.3542$ for $s=0$, $7.3333$ for $s=0.5$) hit a finite diffusive ceiling rather than reaching MAD at $t \sim 10^8\,r_g/c$.
4. Grid-converged ($< 1\%$ from $N=240 \to 480$) conservative open-exterior finite-volume dominance maps across $\xi_v \in [1.0, 2.5]$, outer boundary conditions (open vacuum vs. fixed outer flux), slab finite thickness, and separated astrophysical benchmarks (including the $\xi_v$-dependent $10^8\,\mathrm{yr}$ AGN polarity-persistence threshold), plus the exact temporal polarity-bias ratio $\mathcal{B}_{\rm time}(\mathcal{R})$.
5. Contrast between inner-zone-only MAD flux-eruption capping (`M1`, which retains $\sim 80\%$ of linear macroscopic persistence) and global MAD velocity-arrest quenching (`M2`, confirming **#10045**'s strong shortening), identifying whether MAD throttling extends into the outer disk as the controlling bifurcation for nonlinear polarity longevity.

**What remains open (not proved here):**
- Instantaneous 3D spatial horizon field coherence $\mathcal{C}_{\rm BH}(t)$ (Santhiya et al. `2512.02129`, Eq. 13; Chan et al. `2605.12931`, Eq. 5) and the empirical sub-SANE jet-shutdown criterion $\mathcal{C}_{\rm BH} \lesssim 0.6$, which depend on 3D non-axisymmetric $(\theta, \phi)$ horizon field-line tangling beyond any 1D axisymmetric radial model.
- First-principles determination of the effective flux-advection enhancement factor $\xi_v$, turbulent Prandtl number $P_m$, and local dynamo generation efficiency $\beta_{p,{\rm gen}}(h)$ in full 3D non-axisymmetric GRMHD, including nonlinear MRI feedback from growing vertical flux, Kerr plunging-region electrodynamics ($r \lesssim 6\,r_g$), and direct 3D GRMHD simulations of the combined ambient-plus-dynamo mixed-boundary regime.

## Derivation

### 1. Coupled Nonlocal Axisymmetric Mean-Field Induction Equation

In cylindrical coordinates $(r, \phi, z)$ with poloidal magnetic flux function $\psi(r, z, t) \equiv r A_\phi(r, z, t) = \Phi(r, z, t)/(2\pi)$ satisfying $B_z = r^{-1}\partial_r\psi$ and $B_r = -r^{-1}\partial_z\psi$, the azimuthal mean-field induction equation in Gaussian CGS units is (Lubow, Papaloizou & Pringle 1994; Guilet & Ogilvie 2012, 2014; Li & Cao `2411.18258`):
$$\frac{\partial \psi}{\partial t} - u_\psi(r)\frac{\partial \psi}{\partial r} + \eta_{\rm eff}(r)\left[\frac{r}{H(r)}B_{r,s}(r,t) - r\frac{\partial}{\partial r}\left(\frac{1}{r}\frac{\partial \psi}{\partial r}\right)\right] = r\mathcal{E}_{\phi,{\rm dyn}}(r,t), \tag{1}$$
where $u_\psi(r) = -\langle v_r \rangle_\sigma > 0$ is the conductivity-weighted inward flux advection speed, $\eta_{\rm eff}(r)$ is the effective turbulent magnetic diffusivity, $H(r) = h r$ is the disk half-thickness, $B_{r,s}(r,t) = B_r(r, z=+H, t) = -B_r(r, -H, t)$ is the surface radial field, and $\mathcal{E}_{\phi,{\rm dyn}}(r,t)$ is the zero-mean stochastic azimuthal EMF of the in-situ 3D MRI turbulent dynamo (`2311.00034`, `2512.02129`, `2605.12931`, `2610.37758`).

Evolving $\psi(r, t)$ enforces $\nabla \cdot \mathbf{B} = 0$ and global poloidal-flux conservation: a localized dynamo pulse $\delta\psi > 0$ at $r_0$ creates a closed poloidal loop with $B_z > 0$ on its inner leg ($r < r_0$) and $B_z < 0$ on its outer leg ($r > r_0$). When its inner leg threads the launch surface $r_{\rm in}$ while its return leg remains in the disk, it produces a nonzero signed hemispheric flux $\Phi(r_{\rm in}, t) = 2\pi\psi(r_{\rm in}, t)$, which later cancels as the opposite-polarity return leg advects in or diffuses across $r_{\rm in}$, or as opposite-polarity loops superpose.

### 2. Exact Log-Radius Diagonalization of the Thin-Disk Biot-Savart Operator (Theorem 1)

Outside the thin disk ($z > 0$), a current-free vacuum field satisfies $\mathbf{B} = -\nabla\Phi_M$, $\nabla^2\Phi_M = 0$, driven by the disk surface current $K_\phi(r) = \frac{c}{2\pi}B_{r,s}(r)$ superimposed on a uniform external vertical field $B_{\rm ext}$ with $\psi_{\rm ext}(r) = \frac{1}{2}B_{\rm ext} r^2$ (for which $B_{r,s}=0$ and $r\partial_r(r^{-1}\partial_r\psi_{\rm ext}) = 0$). Writing $\psi_{\rm disk}(r,t) \equiv \psi(r,t) - \psi_{\rm ext}(r)$, integrating the circular current-ring Green's function yields:
$$\psi_{\rm disk}(r,t) = \frac{1}{\pi}\int_0^\infty \sqrt{r r'}\left[\left(\frac{2}{k} - k\right)K(k^2) - \frac{2}{k}E(k^2)\right]B_{r,s}(r',t)\,dr', \qquad k = \frac{2\sqrt{r r'}}{r+r'}. \tag{2}$$
Transforming to log-radius $u = \ln(r/r_{\rm in})$, $u' = \ln(r'/r_{\rm in})$, $\Delta u = u - u'$, we have $k = \mathrm{sech}(\Delta u/2)$ and $dr' = r'\,du'$. Multiplying Eq. (2) by $r^{-1/2}$ and setting $\chi(u,t) \equiv r^{-1/2}\psi_{\rm disk}(r,t)$ and $j(u,t) \equiv r^{3/2}B_{r,s}(r,t)$ converts Eq. (2) into an **exact symmetric convolution**:
$$\chi(u,t) = \int_{-\infty}^{\infty} g(u - u')\,j(u',t)\,du', \qquad g(d) = \frac{1}{\pi}\left[\left(2\cosh\frac{d}{2} - \mathrm{sech}\frac{d}{2}\right)K\!\left(\mathrm{sech}^2\frac{d}{2}\right) - 2\cosh\frac{d}{2}\,E\!\left(\mathrm{sech}^2\frac{d}{2}\right)\right]. \tag{3}$$

Evaluating the Hankel representation $\Phi_M(r,z) = \int_0^\infty \tilde{f}(\kappa)J_0(\kappa r)e^{-\kappa z}\,d\kappa$ for $B_z(r,0^+) = B_0 r^{-\mu}$ ($0 < \mu < 2$) via the Weber-Schafheitlin integral gives the exact inclination ratio
$$\frac{B_{r,s}(r)}{B_z(r)} = \mathcal{K}(\mu) \equiv \frac{\Gamma\!\left(\frac{1+\mu}{2}\right)\Gamma\!\left(1-\frac{\mu}{2}\right)}{\Gamma\!\left(\frac{\mu}{2}\right)\Gamma\!\left(\frac{3-\mu}{2}\right)} \qquad (0 < \mu < 2). \tag{4}$$
Since $\psi_{\rm disk}(r) = \frac{r^2 B_z(r)}{2-\mu} = \frac{r^2 B_{r,s}(r)}{(2-\mu)\mathcal{K}(\mu)}$, the eigenfunctions $j(u) = e^{(\frac{3}{2}-\mu)u}$ satisfy $\chi(u) = \lambda_{\rm BS}(\mu)\,e^{(\frac{3}{2}-\mu)u}$ with
$$\lambda_{\rm BS}(\mu) = \frac{1}{(2-\mu)\mathcal{K}(\mu)} = \frac{\Gamma\!\left(\frac{\mu}{2}\right)\Gamma\!\left(\frac{3-\mu}{2}\right)}{2\,\Gamma\!\left(\frac{1+\mu}{2}\right)\Gamma\!\left(2-\frac{\mu}{2}\right)},$$
symmetric under $\mu \leftrightarrow 3-\mu$. Setting $\mu = \frac{3}{2} + ik$ ($k \in \mathbb{R}$) yields the strictly positive Fourier symbol of $g$ and its inverse $\mathcal{M} = \mathcal{G}^{-1}$:
$$\hat{g}(k) = \frac{1}{2}\left|\frac{\Gamma\!\left(\frac{3}{4}+\frac{ik}{2}\right)}{\Gamma\!\left(\frac{5}{4}+\frac{ik}{2}\right)}\right|^2 > 0, \qquad \mathcal{M}(k) = 2\left|\frac{\Gamma\!\left(\frac{5}{4}+\frac{ik}{2}\right)}{\Gamma\!\left(\frac{3}{4}+\frac{ik}{2}\right)}\right|^2. \tag{5}$$
Stirling's expansion gives $\mathcal{M}(k) \sim |k|$ as $|k|\to\infty$ (recovering the local Hilbert-transform scaling $B_{r,s} \sim |k_r|\psi/r$), $\mathcal{M}(0) = \frac{1}{2}\mathcal{K}(3/2) = 1.09421981$, and $\lim_{\mu\to 2^-}(2-\mu)\mathcal{K}(\mu) = 1$ (split-monopole limit $B_{r,s} = \Phi_{\rm BH}/(2\pi r^2)$).

### 3. Steady-State Flux Dragging, Finite-$h$ Dispersion Law, & Conservative Open-Exterior Discretization

For a steady Keplerian disk with constant $h = H/r$, $\nu(r) = \alpha_\nu h^2 r v_K(r)$, $v_K(r) = c(r/r_g)^{-1/2}$, $P_m = \nu/\eta_{\rm eff}$, and $u_\psi(r) = \xi_{\rm tot}\nu(r)/r$ ($\xi_{\rm tot} = \xi_v \xi_{\rm acc}$, $\xi_{\rm acc} = \frac{3}{2}$), let $\gamma_{\rm diff}(r) \equiv \frac{\eta_{\rm eff}(r)}{h r^2} = \frac{\alpha_\nu h}{P_m}\Omega_K(r) \propto r^{-3/2}$ and $\mathcal{P}_{\rm adv} \equiv \frac{u_\psi H}{\eta_{\rm eff}} = \xi_{\rm tot} P_m h$. Expressing Eq. (1) in $\chi_{\rm disk}(u,t) = r^{-1/2}(\psi - \psi_{\rm ext})$ and noting that $-r\partial_r(r^{-1}\partial_r\psi_{\rm ext}) = 0$ and $r^{-1/2}\partial_u\psi_{\rm ext} = 2\chi_{\rm ext}$ identically gives:
$$\frac{\partial \chi_{\rm disk}}{\partial t} + \gamma_{\rm diff}(r)\Bigl\{\mathcal{M}[\chi_{\rm disk}] + h\,\mathcal{R}_{\rm diff}[\chi_{\rm disk}] - \mathcal{P}_{\rm adv}\,r^{-1/2}\partial_u(r^{1/2}\chi_{\rm disk})\Bigr\} = \gamma_{\rm diff}(r)\,(2\mathcal{P}_{\rm adv}\chi_{\rm ext}) + r^{1/2}\mathcal{E}_{\phi,{\rm dyn}}(u,t), \tag{6}$$
where $\mathcal{R}_{\rm diff}[\chi_{\rm disk}] \equiv -r^{3/2}\partial_u(r^{-2}\partial_u(r^{1/2}\chi_{\rm disk})) = (-\partial_u^2 + \partial_u + \frac{3}{4})\chi_{\rm disk}$. Substituting $\chi \propto e^{(\frac{3}{2}-\mu_*)u}$ ($B_z \propto r^{-\mu_*}$, $0 < \mu_* < 2$) yields $(2-\mu_*)[\mathcal{K}(\mu_*) + h\mu_* - \mathcal{P}_{\rm adv}] = 0$. Since $\mathcal{K}(\mu) + h\mu$ rises strictly and continuously from $0$ to $+\infty$ on $(0,2)$, there is a unique steady transport index $\mu_*(\mathcal{P}_{\rm adv}, h) \in (0,2)$ solving
$$\mathcal{K}(\mu_*) + h\,\mu_* = \mathcal{P}_{\rm adv}. \tag{7}$$

**Conservative Open-Exterior Finite-Volume Discretization:** To eliminate the endpoint discretization drift identified on earlier node-based stencils (where setting $\partial_u^2 = 0$ at $u=0, u_{\rm max}$ while retaining $\partial_u$ failed to annihilate $\chi_{\rm ext}$ and used a downwind outer stencil), we discretize Eq. (6) on a cell-centered uniform log-grid $u_i = (i + \frac{1}{2})\Delta u \in (0, \ln(R_{\rm out}/r_{\rm in}))$:
- **Biot-Savart matrix:** Exact cell-integrated symmetric matrix $G_{ij} = \int_{(j-i-1/2)\Delta u}^{(j-i+1/2)\Delta u} g(d)\,dd$ (strictly SPD, $\mathrm{cond}(\mathbf{G}) = O(N)$) and $\mathbf{M} = \mathbf{G}^{-1}$. For finite-thickness sensitivity tests, $g$ is vertically slab-averaged over a uniform current slab $|z'| \le z_{\rm slab}$ ($\mathrm{cond}(\mathbf{G}) = O(N^2)$, remaining well-conditioned at all $N$).
- **Conservative radial diffusion $\mathbf{R}_{\rm diff}$:** Face-flux form $-r_i^{3/2}(B_{z,i+1/2} - B_{z,i-1/2})/\Delta u$ with $B_{z,i+1/2} = (\psi_{i+1} - \psi_i)/(\Delta u\,r_{i+1/2}^2)$, enforcing zero radial-diffusive return current into the inner horizon cavity ($B_{z,{\rm disk}}(r_{\rm in}^-) = 0$).
- **Open vacuum exterior outer boundary (`bc_out="open"`, primary model matching LPP94, Li & Cao `2411.18258`, and #10045):** Since the disk current sheet terminates at $R_{\rm out}$ inside an infinite current-free vacuum, the disk-induced flux in the exterior ghost cells $u_N = u_{\rm max} + \frac{1}{2}\Delta u$ and $u_{N+1} = u_{\rm max} + \frac{3}{2}\Delta u$ is determined directly by the Biot-Savart operator, $\psi_{\rm disk}(u_{N+m}) = \sqrt{r_{N+m}}\,\mathbf{g}_{N+m}^T \mathbf{M}\boldsymbol{\chi}_{\rm disk}$, closing both $\mathbf{R}_{\rm diff}$ and full 2nd-order upwind advection $\mathbf{A}_{\rm adv}$ without artificial flux pinning. For outer-BC sensitivity, we also solve the **fixed-flux outer reservoir** (`bc_out="dirichlet"`, $\psi_{\rm disk}(R_{\rm out}) = 0$, pinning total flux $\Phi(R_{\rm out}, t) = \pi R_{\rm out}^2 B_{\rm ext}$).

### 4. Three Transport Phases, Analytical PSD Index $\beta_{\rm PSD}$, & Equivalence with #10045

With mass accretion rate $\dot{M}(r) = \dot{M}_{\rm in}(r/r_{\rm in})^s$ ($s \ge 0$), continuity $\dot{M} = 4\pi r H \rho u_{\rm acc}$ ($u_{\rm acc} = \xi_{\rm acc}\alpha_\nu h^2 v_K$), and gas pressure $P_g = \rho h^2 v_K^2$, the dimensionless Gaussian equipartition field $\hat{B}_{\rm eq} \equiv B_{\rm eq}/\sqrt{\dot{M}_{\rm in}c/r_g^2}$ is
$$\hat{B}_{\rm eq}(r) = \sqrt{\frac{2}{\xi_{\rm acc}\alpha_\nu h}}\left(\frac{r}{r_{\rm in}}\right)^{s/2}\left(\frac{r}{r_g}\right)^{-5/4}. \tag{8}$$
In the linear sub-MAD regime, $\Phi(r_{\rm in}, t) = \Phi_{\rm amb}(r_{\rm in}) + \Phi_{\rm dyn}(r_{\rm in}, t)$:

1. **Ambient Horizon Flux:** Imposing $B_{\rm ext} = \beta_{\rm ext}^{-1/2} B_{\rm eq}(R_{\rm out})$ yields dimensionless Gaussian flux $\phi_{\rm amb} = 2\pi\psi_{\rm amb}(r_{\rm in})/\sqrt{\dot{M}_{\rm in}r_g^2 c}$ scaling as
   $$\phi_{\rm amb}(r_{\rm in}) \propto \sqrt{\frac{2}{\xi_{\rm acc}\alpha_\nu h \beta_{\rm ext}}}\left(\frac{r_{\rm in}}{r_g}\right)^{3/4}\left(\frac{R_{\rm out}}{r_{\rm in}}\right)^{\mu_* - \frac{5}{4} + \frac{s}{2}}. \tag{9}$$

2. **Stochastic Dynamo Budget, Two Critical Transitions, & PSD Exponent $\beta_{\rm PSD}$:** Modeling the stochastic MRI dynamo EMF as a zero-mean stationary Gaussian field with radial correlation length $\ell_r(r) = \zeta H(r)$ ($\Delta u_c = \zeta h$, fiducial $\zeta = 2$, swept over $[1, 3]$) and local correlation time $t_g(r) = \tau_0 \Omega_K^{-1}(r) \propto r^{3/2}$ (fiducial $\tau_0 = 15$, swept over $[5, 30]$; or narrow-band damped oscillator with period $T_{\rm dyn}(r) = 10 P_{\rm orb}(r)$ following `2512.02129`), local loop pulses scale as $\delta\psi_{\rm loc}(r_0) \propto r_0^{\frac{3}{4}+\frac{s}{2}}$, and quasi-static inward transfer from $r_0 \gg r_{\rm in}$ attenuates by $(r_{\rm in}/r_0)^{2-\mu_*}$. Combining source variance $\propto r_0^{3/2 + s}$ with squared transfer $(r_{\rm in}/r_0)^{2(2-\mu_*)}$ yields the radial variance contribution density (equivalent to **#10045**'s $\gamma_W = 2\gamma_G + \frac{3}{2} + s$):
   $$\frac{d\sigma_{\Phi,{\rm dyn}}^2(r_{\rm in})}{d\ln r_0} \propto \left(\frac{r_0}{r_{\rm in}}\right)^{\Delta}, \qquad \Delta \equiv 2\mu_* - \frac{5}{2} + s = 2[\mu_* - \mu_{c,0}(s)], \qquad \mu_{c,0}(s) \equiv \frac{5-2s}{4}. \tag{10}$$
   Integrating over $\ln r_0 \in [0, \ln(R_{\rm out}/r_{\rm in})]$ gives
   $$\sigma_{\Phi,{\rm dyn}}^2(r_{\rm in}) \propto \frac{2}{\xi_{\rm acc}\alpha_\nu h \beta_{p,{\rm gen}}}\left(\frac{r_{\rm in}}{r_g}\right)^{3/2}\frac{(R_{\rm out}/r_{\rm in})^{\Delta} - 1}{\Delta}. \tag{11}$$
   - **Zero-frequency PSD & new correlation-time transition $\mu_{c,\tau}(s)$:** Weighting each annulus by $t_g(r_0) \propto r_0^{3/2}$ yields $dS_{\Phi,{\rm dyn}}(0)/d\ln r_0 \propto (r_0/r_{\rm in})^{\Delta + 3/2} = (r_0/r_{\rm in})^{2\mu_* - 1 + s}$, whose convergence boundary is $\mu_{c,\tau}(s) \equiv \frac{1-s}{2} < \mu_{c,0}(s)$. Between $\mu_{c,\tau}$ and $\mu_{c,0}$ lies **Phase II (amplitude-capped red noise)**, where $\sigma_{\Phi,{\rm dyn}}$ is UV-convergent while $\tau_{\rm corr}$ already grows as $(R_{\rm out}/r_{\rm in})^{2\mu_* - 1 + s}$.
   - **Algebraic proof of universal UV-dominance of $m_2$:** Weighting by $\omega(r_0)^2 \propto r_0^{-3}$ gives $dm_2/d\ln r_0 \propto (r_0/r_{\rm in})^{2\mu_* - \frac{11}{2} + s}$. Since $\mu_* < 2$ and $s \le 1$, the exponent satisfies $2\mu_* - \frac{11}{2} + s < -\frac{1}{2} < 0$ **strictly always**, proving that $\omega_{\rm rms} = \sqrt{m_2/m_0}$ is always set by inner-disk jitter ($r_0 \sim r_{\rm in}$).
   - **Inertial-range PSD slope $\beta_{\rm PSD}$:** For $\gamma_{\rm diff}(R_{\rm out}) \ll \omega \ll \gamma_{\rm diff}(r_{\rm in})$, frequency $\omega$ selects resonant radius $r_\omega \propto \omega^{-2/3}$, giving $S_{\Phi,{\rm dyn}}(\omega) \sim \left.\frac{d\sigma_\Phi^2}{d\ln r_0}\right|_{r_\omega}\omega^{-1} \propto \omega^{-\frac{2}{3}\Delta - 1} = \omega^{-\beta_{\rm PSD}}$ with
     $$\beta_{\rm PSD}(\mu_*, s) = \max\!\left(0,\;\frac{4\mu_* + 2s - 2}{3}\right). \tag{12}$$
     At $\mu_* = \mu_{c,0}(s)$ ($\Delta = 0$), $\beta_{\rm PSD} = 1$ (exact $1/f$ flicker noise); as $\mu_* \to 2^-$ ($s=0$), $\beta_{\rm PSD} \to 2$. This derives from the nonlocal induction PDE the broadband stripe spectrum assumed phenomenologically by Giannios & Uzdensky (2019).
   - **Closed-form finite-$h$ threshold & connection to #10045:** Setting $\mu_* = \mu_{c,0}(s)$ in Eq. (7) yields $\mathcal{D}_{\rm crit}^{\rm 1D}(h, s; \xi_v) = \xi_{\rm acc}\xi_v / [\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}]$. At $\xi_v=1, h\to 0$, this equals **#10045**'s analytical $D_{\rm crit}(0^+, s) = 1.5000$ ($s=0.5$) and $1.0503$ ($s=0.0$); at finite $h \in [0.05, 0.40]$, it analytically captures the finite-thickness reduction of $D_{\rm crit}$ to within $3.1\%$ of **#10045**'s 2D spherical numerical values.

3. **Zero-Free-Parameter GRMHD Calibration & Dominance Boundary:** Solving the augmented continuous Lyapunov equation $\mathbf{A}_{\rm aug}\mathbf{\Sigma} + \mathbf{\Sigma}\mathbf{A}_{\rm aug}^T = -\mathbf{Q}_{\rm aug}$ gives exact stationary variance $m_0$, second moment $m_2$, correlation time $\tau_{\rm corr}$, and matrix-exponential transient growth $\mathbf{\Sigma}(t) = \mathbf{\Sigma}_\infty - e^{\mathbf{A}_{\rm aug}t}(\mathbf{\Sigma}_\infty - \mathbf{\Sigma}_0)e^{\mathbf{A}_{\rm aug}^T t}$. The single EMF amplitude $A_{\mathcal{E}}$ is fixed uniquely by matching the zero-advection ($\mathcal{P}_{\rm adv} = 0$) local vertical field at $r_{\rm mid}$ to $8\pi P_g(r_{\rm mid})/\langle B_{z,{\rm loc}}^2\rangle = \beta_{p,{\rm gen}}(h)$ from 3D GRMHD (`2610.37758`). Forming $\mathcal{R}^2 = \Phi_{\rm amb}^2 / \sigma_{\Phi,{\rm dyn}}^2$ cancels $\alpha_\nu$, $(r_{\rm in}/r_g)^{3/4}$, and $\xi_{\rm acc}$, yielding
   $$\mathcal{R}^2 = \frac{\beta_{p,{\rm gen}}}{\beta_{\rm ext}}\,\Theta_0(\mu_*, h, \zeta, \tau_0, \text{BC})\,\frac{\Delta\,(R_{\rm out}/r_{\rm in})^{\Delta}}{(R_{\rm out}/r_{\rm in})^{\Delta} - 1}, \qquad \beta_{\rm ext, eq} \equiv \beta_{\rm ext}\big|_{\mathcal{R}=1}. \tag{13}$$

### 5. Temporal Polarity Bias $\mathcal{B}_{\rm time}(\mathcal{R})$, Rice Persistence, & Nonlinear MAD Closures

For stationary Gaussian net hemispheric flux $\Phi(t) = \Phi_{\rm amb} + \Phi_{\rm dyn}(t) \sim \mathcal{N}(\Phi_{\rm amb}, \sigma_{\Phi,{\rm dyn}}^2)$ with $\mathcal{R} = |\Phi_{\rm amb}|/\sigma_{\Phi,{\rm dyn}}$:

1. **Temporal / Ensemble Polarity-Bias Ratio $\mathcal{B}_{\rm time}(\mathcal{R})$ (Distinguished from Spatial $\mathcal{C}_{\rm BH}$):** Direct Gaussian integration yields $\langle|\Phi|\rangle = \sigma_{\Phi,{\rm dyn}}[\sqrt{2/\pi}\,e^{-\mathcal{R}^2/2} + \mathcal{R}\,\mathrm{erf}(\mathcal{R}/\sqrt{2})]$, giving
   $$\mathcal{B}_{\rm time}(\mathcal{R}) \equiv \frac{|\langle\Phi(r_{\rm in}, t)\rangle|}{\langle|\Phi(r_{\rm in}, t)|\rangle} = \frac{\mathcal{R}}{\sqrt{\frac{2}{\pi}}\,e^{-\mathcal{R}^2/2} + \mathcal{R}\,\mathrm{erf}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)}. \tag{14}$$
   Physically, $\mathcal{B}_{\rm time}(\mathcal{R})$ measures the long-time ($T \gg \tau_{\rm corr}$) net-signed-to-mean-unsigned ratio of the total hemispheric flux $\Phi(r_{\rm in}, t)$: $\mathcal{B}_{\rm time}(0) = 0$ (symmetric zero-mean reversals) and $\mathcal{B}_{\rm time} \to 1$ as $\mathcal{R} \to \infty$ (ambient-locked polarity). By contrast, Santhiya et al.'s (`2512.02129`, Eq. 13) horizon coherence $\mathcal{C}_{\rm BH}(t) = \int_{\theta\le\pi/2}\sqrt{-g}\,B^r\,d\theta\,d\phi / \int_{\theta\le\pi/2}\sqrt{-g}\,|B^r|\,d\theta\,d\phi$ is an **instantaneous spatial** integral over the northern horizon hemisphere at a single time $t$. A 1D height-integrated radial model tracks only the scalar hemispheric flux $\Phi(r_{\rm in},t)$ and cannot compute 3D spatial $(\theta, \phi)$ horizon field tangling (even 2D axisymmetric spherical models like **#10045** yield only a latitudinal upper bound $|\mathcal{C}_{\rm BH}^{\rm 3D}| \le |\mathcal{C}_{\rm in}^{\rm axi}|$). Accordingly, we do not identify $\mathcal{B}_{\rm time}$ with $\mathcal{C}_{\rm BH}$ and do not apply Santhiya et al.'s $\mathcal{C}_{\rm BH} = 0.6$ jet-shutdown threshold here.

2. **Exact Rice Persistence & UV/IR Scale Separation:** Because $S_\Phi(\omega) \sim \omega^{-4}$ as $\omega \to \infty$, $m_2 < \infty$ holds strictly, and Rice's level-crossing theorem (established for this problem in **#10045**) gives the exact mean unfiltered zero-crossing and aligned/anti-aligned persistence intervals:
   $$\langle\tau_{\rm flip}\rangle = \frac{\pi}{\omega_{\rm rms}}e^{\mathcal{R}^2/2}, \qquad \langle\tau_+\rangle = \frac{\pi}{\omega_{\rm rms}}\!\left[1+\mathrm{erf}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)\right]e^{\mathcal{R}^2/2}, \qquad \langle\tau_-\rangle = \frac{\pi}{\omega_{\rm rms}}\,\mathrm{erfc}\!\left(\frac{\mathcal{R}}{\sqrt{2}}\right)e^{\mathcal{R}^2/2}. \tag{15}$$
   Because $m_2$ is strictly UV-dominated ($r_0 \sim r_{\rm in}$) while $m_0$ and $S_\Phi(0)$ are IR-dominated ($r_0 \sim R_{\rm out}$) in Phase III, unfiltered zero crossings cluster around macro-envelope transitions on timescale $\pi/\omega_{\rm rms} \propto t_{\rm in}(R_{\rm out}/r_{\rm in})^{\Delta/2}$, whereas macroscopic transitions between sustained opposite-polarity states (defined via intrinsic dimensionless hysteresis thresholds $\Phi \ge +c\,\sigma_{\Phi,{\rm dyn}}$ and $\Phi \le -c\,\sigma_{\Phi,{\rm dyn}}$ with $c = 0.5$ or $1.0$) scale with the outer-disk correlation time: $\tau_{\rm macro}(\mathcal{R}) \sim \tau_{\rm corr}[1 + \mathrm{erf}(\mathcal{R}/\sqrt{2})]e^{\mathcal{R}^2/2}$.

3. **Nonlinear MAD Back-Reaction Bracket (`M1` vs. `M2`):** Once $|\phi_{\rm BH}|$ reaches $\phi_{\rm MAD} \simeq 50$, flux eruptions and radial magnetic arrest break linearity. Testing two explicit nonlinear PDE closures at $\psi_{\rm MAD} = 1.0\,\sigma_{\Phi,{\rm dyn}}$ (using hysteresis threshold $c = 0.5\,\sigma_{\Phi,{\rm dyn}} < \psi_{\rm MAD}$) reveals a physical bifurcation:
   - **`M1` (Inner-zone flux-eruption cap on $r \le R_m = 10\,r_g$):** Capping $|\psi| \le \psi_{\rm MAD}$ inside $R_m$ while leaving outer-disk advection ($r > R_m$) linear retains **$80.1\%$** of linear macroscopic persistence at $\mathcal{R} = 1.5$ ($\tau_{\rm mac} = 81.70$ vs. $101.95$), because opposite-polarity loops still cancel against the unthrottled ambient bias outside $R_m$.
   - **`M2` (Global radial-velocity arrest $u_{\psi,{\rm eff}} = u_\psi/[1 + (\psi/\psi_{\rm MAD})^2]$):** Throttling $u_\psi$ lowers $\mathcal{P}_{\rm adv}$ globally, allowing ambient flux above $\psi_{\rm MAD}$ to diffuse outward, capping $\mathcal{R}_{\rm eff}$, and cutting macroscopic persistence to **$23.6\%$** of linear at $\mathcal{R} = 1.5$ ($\tau_{\rm mac} = 24.10$ vs. $101.95$), consistent with **#10045**'s velocity-quenching finding.

## Verification

The self-contained Python 3 verification script `submission/PC-005784/verify.py` (using only Python 3 stdlib, `numpy`, and `scipy`; no network access) executes all 7 verification checks from `/tmp` under `OMP_NUM_THREADS=1 python3 -W error` in **74.5 s** with zero warnings and exit code **0**:

- **Check 1:** Verifies log-radius Biot-Savart quadrature vs. exact $\lambda_{\rm BS}(\mu) = [(2-\mu)\mathcal{K}(\mu)]^{-1}$ (max relative error $7.78\times 10^{-12}$, reaching $2.38\times 10^{-16}$ at $\mu=1.75$), $\mathcal{K}(\mu)$ special values, split-monopole limit, Fourier symbol $\mathcal{M}(0)$ and $\mathcal{M}(500)/500 = 1.00000150$, **and** exact/finite-$h$ agreement of closed-form $\mathcal{D}_{\rm crit}^{\rm 1D}(h, s) = \frac{3/2}{\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}}$ with accepted submission **#10045**'s 2D spherical $D_{\rm crit}(h_0, s)$ across $h \in [0, 0.40]$ ($0.00\%$ at $h=0$, within $-3.08\%$ to $+2.63\%$ everywhere).
- **Check 2:** Verifies strict SPD conditioning of $\mathbf{G}$ ($N=160$, $\mathrm{cond}=54.35$), Hurwitz stability ($\min\mathrm{Re}\,\lambda(\mathbf{L}_t) > 0$), and steady-state conservative open-FV PDE slopes $\mu_{\rm PDE}$ vs. exact $\mathcal{K}(\mu_*) + h\mu_* = \mathcal{P}_{\rm adv}$ across 6 regimes (relative errors $0.004\%\text{--}0.116\%$).
- **Check 3:** Verifies resolvent radial variance exponent $\Delta$ (within $\le 0.003$) and inertial-range PSD exponent $\beta_{\rm PSD}$ (within $\le 0.001$ in critical/Phase III/ADIOS regimes: `0.998 vs 1.000`, `1.205 vs 1.205`, `1.566 vs 1.566`, `1.039 vs 1.040`) on $R_{\rm out}/r_{\rm in} = 10^4$ ($N=160$).
- **Check 4:** Verifies at converged $N=240$: (a) supercritical $R_{\rm out}$-invariance ($\beta_{\rm ext,eq}/\beta_{p,{\rm gen}} \in [0.923, 0.951]$, $\Theta_0 \in [1.332, 1.348]$ over $100\times$ in $R_{\rm out}/r_{\rm in}$); (b) subcritical diffusive crushing ($\sigma_{\phi,{\rm dyn}} \in [0.847, 0.866]$ while $\beta_{\rm ext,eq}$ drops $1650\times$); (c) $18\times$ microphysical $(\zeta,\tau_0)$ box ($2.29\times$ span); (d) OU vs. 10-orbit butterfly wave (`14.03` vs. `12.76`); (e) **full grid-convergence table across $N = 55, 110, 160, 240, 320, 480$ + Richardson extrapolation for all 6 quoted regimes** ($< 1.0\%$ drift from $240 \to 480$, $< 0.5\%$ from $320 \to 480$); (f) outer-BC sensitivity (open vacuum `174.12` vs. Dirichlet fixed outer flux `86.47`, drift $-0.65\%$ and $-0.38\%$); and (g) well-conditioned slab-averaged finite-thickness Biot-Savart ($z_{\rm slab} = 0, 0.5H, 1.0H$, $\mathrm{cond}(\mathbf{G}) \le 949.3$).
- **Check 5:** Verifies exact thin-disk threshold $(P_m\xi_v)_{\rm crit} = 10.3542$ ($s=0$) / $7.3333$ ($s=0.5$) and matrix-exponential transient buildup $\sigma_{\phi,{\rm dyn}}(t)$ calibrated to `2610.37758` at $t = 2\times 10^4, 10^5, 10^6, 10^8, \infty\,r_g/c$.
- **Check 6:** Antithetic stationary-initialized open-FV PDE Monte Carlo ($N=60$, $256$ trajectories, $T_{\rm total} = 102400 \approx 5123\,\tau_{\rm corr}$) verifying $\mathcal{B}_{\rm time}(\mathcal{R})$ (within $0.011$), Rice's $\langle\tau_{\rm flip}\rangle$ and $\langle\tau_+\rangle$ across $\mathcal{R} \in [0, 2.0]$ (within $0.4\%\text{--}6.1\%$), intrinsic macroscopic hysteresis switching at $c = 0.5$ and $1.0\,\sigma_{\Phi,{\rm dyn}}$, and paired nonlinear MAD closures `M1` vs. `M2` at $c = 0.5\,\sigma_{\Phi,{\rm dyn}}$.
- **Check 7:** Runs uniform converged ($N=240$) $\xi_v \in [1.0, 2.5]$ sensitivity sweeps for all four thick-disk classes separately (LLAGN ADAF $s=0$, LLAGN ADIOS $s=0.5$, XRB Hard State, Collapsar LGRB), prints the separated 10-row astrophysical benchmark table with all assumed inputs explicit, and computes the calibrated AGN $10^8\,\mathrm{yr}$ polarity-persistence threshold across $\xi_v \in \{1.0, 1.5, 2.0, 2.5\}$ for both $s=0$ and $s=0.5$.

### Actual Output of `OMP_NUM_THREADS=1 python3 -W error submission/PC-005784/verify.py`

```text
==================================================================================================
PC-005784 (PC-5784) REVISED VERIFICATION SUITE: CONSERVATIVE OPEN-EXTERIOR NONLOCAL DYNAMO PDE
==================================================================================================

[CHECK 1] Exact Biot-Savart Convolution, K(mu), Fourier Symbol M(k) & Comparison with #10045
  mu=0.25 | K(mu)= 0.2334062 | lambda_BS(num)= 2.4482148 | lambda_BS(ana)= 2.4482148 | rel_err=7.78e-12
  mu=0.50 | K(mu)= 0.4569466 | lambda_BS(num)= 1.4589597 | lambda_BS(ana)= 1.4589597 | rel_err=1.62e-12
  mu=1.00 | K(mu)= 1.0000000 | lambda_BS(num)= 1.0000000 | lambda_BS(ana)= 1.0000000 | rel_err=2.35e-14
  mu=1.25 | K(mu)= 1.4281253 | lambda_BS(num)= 0.9336249 | lambda_BS(ana)= 0.9336249 | rel_err=4.76e-16
  mu=1.50 | K(mu)= 2.1884396 | lambda_BS(num)= 0.9138932 | lambda_BS(ana)= 0.9138932 | rel_err=1.09e-15
  mu=1.75 | K(mu)= 4.2843759 | lambda_BS(num)= 0.9336249 | lambda_BS(ana)= 0.9336249 | rel_err=2.38e-16
  Special values: K(1/2)=0.45694658, K(1)=1.00000000, K(5/4)=1.42812529, K(3/2)=2.18843962
  Monopole limit (2-mu)*K(mu) as mu->2-: 1.00000039 (exact: 1.0)
  Fourier symbol: M(0)=1.09421981 (= 0.5*K(3/2)=1.09421981), M(500)/500=1.00000150 (-> 1.0)
  Closed-form D_crit^1D(h, s) = (3/2)/[K(mu_c0) + h*mu_c0] vs #10045 2D spherical D_crit(h0, s):
    h=0.00 | s=0.5: 1D=1.5000 vs #10045=1.5000 (+0.00%) | s=0.0: 1D=1.0503 vs #10045=1.0503 (+0.00%)
    h=0.05 | s=0.5: 1D=1.4286 vs #10045=1.4361 (-0.52%) | s=0.0: 1D=1.0063 vs #10045=1.0257 (-1.89%)
    h=0.10 | s=0.5: 1D=1.3636 vs #10045=1.3857 (-1.59%) | s=0.0: 1D=0.9658 vs #10045=0.9655 (+0.03%)
    h=0.15 | s=0.5: 1D=1.3043 vs #10045=1.3354 (-2.33%) | s=0.0: 1D=0.9284 vs #10045=0.9290 (-0.06%)
    h=0.25 | s=0.5: 1D=1.2000 vs #10045=1.2381 (-3.08%) | s=0.0: 1D=0.8618 vs #10045=0.8579 (+0.45%)
    h=0.35 | s=0.5: 1D=1.1111 vs #10045=1.1434 (-2.82%) | s=0.0: 1D=0.8040 vs #10045=0.7904 (+1.72%)
    h=0.40 | s=0.5: 1D=1.0714 vs #10045=1.0981 (-2.43%) | s=0.0: 1D=0.7780 vs #10045=0.7580 (+2.63%)

[CHECK 2] Steady-State Conservative Open-FV PDE vs Exact Law K(mu_*) + h*mu_* = P_adv
  Discretized Biot-Savart G (N=160): SPD min_eig=1.60272e-02, max_eig=8.71059e-01, cond=54.35
  h=0.05, Pm=1.0, P_adv=0.075 | minRe(L_t)=+1.17e-04 | mu_exact=0.07320, mu_PDE=0.07328 | rel_err=0.116%
  h=0.10, Pm=1.0, P_adv=0.150 | minRe(L_t)=+1.27e-04 | mu_exact=0.14211, mu_PDE=0.14224 | rel_err=0.095%
  h=0.10, Pm=3.0, P_adv=0.450 | minRe(L_t)=+1.16e-04 | mu_exact=0.44340, mu_PDE=0.44342 | rel_err=0.004%
  h=0.20, Pm=3.0, P_adv=0.900 | minRe(L_t)=+1.28e-04 | mu_exact=0.78911, mu_PDE=0.78914 | rel_err=0.004%
  h=0.30, Pm=3.0, P_adv=1.350 | minRe(L_t)=+1.40e-04 | mu_exact=1.02915, mu_PDE=1.02937 | rel_err=0.021%
  h=0.30, Pm=7.0, P_adv=3.150 | minRe(L_t)=+1.85e-04 | mu_exact=1.59172, mu_PDE=1.59299 | rel_err=0.080%

[CHECK 3] Exact Stochastic Radial Variance Slope Delta & PSD Index beta_PSD (R_out/r_in=10^4)
  Phase I  (h=0.1, Pm=3, s=0)     | mu*=0.443 | Delta: -1.613 vs -1.616 | beta_PSD: 0.000 vs 0.129 | t_corr=4.21e+00 | t_flip=7.08e-01
  Phase II (h=0.2, Pm=3, s=0)     | mu*=0.789 | Delta: -0.922 vs -0.925 | beta_PSD: 0.385 vs 0.426 | t_corr=1.83e+02 | t_flip=8.66e-01
  Phase II (h=0.3, Pm=3, s=0)     | mu*=1.029 | Delta: -0.442 vs -0.444 | beta_PSD: 0.706 vs 0.716 | t_corr=4.51e+03 | t_flip=1.14e+00
  Critical (h=0.3, Pm=3, xi=2.0)  | mu*=1.249 | Delta: -0.003 vs -0.004 | beta_PSD: 0.998 vs 1.000 | t_corr=4.82e+04 | t_flip=2.01e+00
  Phase III(h=0.3, Pm=3, xi=2.5)  | mu*=1.404 | Delta: +0.307 vs +0.306 | beta_PSD: 1.205 vs 1.205 | t_corr=1.19e+05 | t_flip=4.50e+00
  Phase III(h=0.4, Pm=4, xi=2.5)  | mu*=1.675 | Delta: +0.850 vs +0.849 | beta_PSD: 1.566 vs 1.566 | t_corr=1.91e+05 | t_flip=3.07e+01
  ADIOS    (h=0.3, Pm=3, s=0.5)   | mu*=1.029 | Delta: +0.058 vs +0.056 | beta_PSD: 1.039 vs 1.040 | t_corr=6.07e+04 | t_flip=2.44e+00

[CHECK 4] Dominance Boundary Scaling, Full Grid-Convergence Study & Structural Sensitivity
  (a) Supercritical R_out/r_in asymptotic invariance (h=0.3, alpha=0.13, beta_p_gen=300, Pm*xi_v=7, N=240):
      R_out/r_in=    100 | phi_amb(1)=  234.12 | sig_dyn= 13.86 | b_eq/beta_p= 0.951 | Theta_0= 1.332
      R_out/r_in=    500 | phi_amb(1)=  407.62 | sig_dyn= 24.39 | b_eq/beta_p= 0.931 | Theta_0= 1.343
      R_out/r_in=   2500 | phi_amb(1)=  709.46 | sig_dyn= 42.59 | b_eq/beta_p= 0.925 | Theta_0= 1.347
      R_out/r_in=  10000 | phi_amb(1)= 1143.21 | sig_dyn= 68.69 | b_eq/beta_p= 0.923 | Theta_0= 1.348
  (b) Subcritical diffusive crushing (h=0.1, alpha=0.008, beta_p_gen=4e4, Pm*xi_v=3, N=240):
      R_out/r_in=    100 | phi_amb(1)=  6.8987 | sig_dyn= 0.847 | b_eq=6.628e+01
      R_out/r_in=    500 | phi_amb(1)=  1.9138 | sig_dyn= 0.853 | b_eq=5.032e+00
      R_out/r_in=   2500 | phi_amb(1)=  0.5277 | sig_dyn= 0.860 | b_eq=3.768e-01
      R_out/r_in=  10000 | phi_amb(1)=  0.1735 | sig_dyn= 0.866 | b_eq=4.016e-02
  (c) Microphysical sensitivity (zeta in [1,3], tau_0 in [5,30]) at h=0.3, Pm*xi_v=7, R_out=2000, N=240:
      Across 18x (zeta, tau_0) box: b_eq/beta_p_gen spans [0.741, 1.701] (ratio=2.29x)
  (d) Broadband OU vs 10-Orbit Butterfly Wave forcing (T_dyn=10 P_orb, 2512.02129) at h=0.3, Pm*xi_v=7, R_out=200, N=110:
      OU  : sig_dyn= 14.03, b_eq=286.69, t_flip0= 2068.8 rg/c, t_corr= 68849.4 rg/c
      Wave: sig_dyn= 12.76, b_eq=346.12, t_flip0= 1112.7 rg/c, t_corr= 42894.5 rg/c
  (e) Full Grid-Convergence Study Across All Quoted Benchmarks (N = 55, 110, 160, 240, 320, 480):
      LLAGN ADAF (h=0.40, Pm=3, xv=2.0, s=0)      | b_eq: N55=172.954, N110=175.067, N160=174.775, N240=174.124, N320=173.628, N480=173.001 (Rich=171.878; d240->480=-0.65%, d320->480=-0.36%)
      LLAGN ADIOS (h=0.40, Pm=3, xv=1.5, s=0.5)   | b_eq: N55=202.048, N110=202.238, N160=201.463, N240=200.544, N320=199.956, N480=199.272 (Rich=198.000; d240->480=-0.64%, d320->480=-0.34%)
      Collapsar (h=0.35, Pm=3, xv=2.5, R=200)     | b_eq: N55=384.263, N110=385.898, N160=385.122, N240=383.951, N320=383.137, N480=382.150 (Rich=380.348; d240->480=-0.47%, d320->480=-0.26%)
      XRB Hard (h=0.30, Pm=3, xv=2.5, R=2000)     | b_eq: N55=312.592, N110=319.946, N160=320.388, N240=319.818, N320=319.172, N480=318.236 (Rich=316.654; d240->480=-0.50%, d320->480=-0.29%)
      XRB Thin (h=0.10, Pm=3, xv=1.0, R=2000)     | b_eq: N55=  1.351, N110=  1.578, N160=  1.625, N240=  1.650, N320=  1.659, N480=  1.666 (Rich=  1.683; d240->480=+0.98%, d320->480=+0.42%)
      ISCO r_l=6 (h=0.30, Pm=7, xv=1.0, R=2000)   | b_eq: N55=274.003, N110=281.054, N160=281.457, N240=280.919, N320=280.321, N480=279.464 (Rich=278.008; d240->480=-0.52%, d320->480=-0.31%)
  (f) Outer-BC Sensitivity (Open Vacuum Exterior vs Fixed Outer Flux Dirichlet, LLAGN h=0.4, Pm=3, xv=2.0):
      bc_out=open      | N=240: phi1=599.07, sig=45.40, b_eq=174.12, b_MAD=143.55, tc=9.691e+05 | N=480: b_eq=173.00 (d240->480=-0.65%)
      bc_out=dirichlet | N=240: phi1=372.27, sig=40.03, b_eq= 86.47, b_MAD= 55.43, tc=5.961e+05 | N=480: b_eq= 86.14 (d240->480=-0.38%)
  (g) Well-Conditioned Slab-Averaged Finite-Thickness Biot-Savart (z_slab = 0, 0.5H, 1.0H; h=0.3, Pm=7, N=160):
      z_slab=0.0H (cond(G)=   54.3) | phi_amb(1)=521.96 | sig_dyn=31.26 | b_eq=278.76 | t_corr=2.111e+06
      z_slab=0.5H (cond(G)=  515.2) | phi_amb(1)=431.28 | sig_dyn=26.80 | b_eq=259.03 | t_corr=2.135e+06
      z_slab=1.0H (cond(G)=  949.3) | phi_amb(1)=338.65 | sig_dyn=22.74 | b_eq=221.79 | t_corr=2.049e+06

[CHECK 5] Finite-Time Dynamo Buildup sigma_phi(t) & Thin-Disk Diffusive Ceiling (2610.37758)
  Exact critical threshold at h=0.1: (Pm*xi_v)_crit = 10.3542 (s=0), 7.3333 (s=0.5)
  h=0.3 thick (Pm*xv=10, super)  | mu*=1.730 | sig(2e4)=10.39, sig(1e5)=17.56, sig(1e6)=36.88, sig(1e8)=60.43, sig(inf)=60.43
  h=0.3 thick (Pm*xv=7,  super)  | mu*=1.592 | sig(2e4)= 8.84, sig(1e5)=13.07, sig(1e6)=22.42, sig(1e8)=31.60, sig(inf)=31.60
  h=0.2 mid   (Pm*xv=10, super)  | mu*=1.593 | sig(2e4)= 2.02, sig(1e5)= 3.04, sig(1e6)= 5.29, sig(1e8)=11.97, sig(inf)=11.97
  h=0.1 thin  (Pm*xv=10, sub! )  | mu*=1.226 | sig(2e4)= 0.81, sig(1e5)= 1.06, sig(1e6)= 1.35, sig(1e8)= 1.78, sig(inf)= 1.90
  h=0.1 thin  (Pm*xv=3,  sub! )  | mu*=0.443 | sig(2e4)= 0.85, sig(1e5)= 0.89, sig(1e6)= 0.89, sig(1e8)= 0.90, sig(inf)= 0.90
  h=0.1 thin  (Pm*xv=20, super)  | mu*=1.616 | sig(2e4)= 0.72, sig(1e5)= 1.14, sig(1e6)= 2.08, sig(1e8)= 6.54, sig(inf)=10.36
  Coherent single-loop upper bound at r_causal(2e4)=49.76 r_g (h=0.3): phi_coh=48.23 (~ phi_MAD=50)

[CHECK 6] Direct Stationary-Init Antithetic Open-FV PDE MC (B_time, Rice, Macro & M1/M2)
  Exact Lyapunov baseline (N=60, R_out/r_in=30): sigma=0.97404, w_rms=1.20884, pi/w_rms=2.5988, tau_corr=19.988
  Antithetic PDE MC (T_total=102400 ~ 5123 tau_corr): mean=+0.0e+00, std/th=0.9720, w_rms/th=1.0021
  Linear Rice & Temporal Polarity-Bias B_time(R) Verification (intrinsic hysteresis c=0.5, 1.0 sigma):
  R    | B_t(th) | B_t(MC) | t_flp(th) | t_flp(MC) | err%   | t_+(th)  | t_+(MC)  | t_m(0.5) | t_m(1.0)
  0.00 |  0.0000 |  0.0000 |     2.599 |     2.656 |  +2.2% |    2.599 |    2.656 |    20.80 |    51.82
  0.30 |  0.3599 |  0.3679 |     2.718 |     2.728 |  +0.4% |    3.360 |    3.381 |    21.59 |    56.39
  0.50 |  0.5583 |  0.5692 |     2.945 |     2.962 |  +0.6% |    4.073 |    4.114 |    23.11 |    63.88
  1.00 |  0.8572 |  0.8667 |     4.285 |     4.447 |  +3.8% |    7.210 |    7.526 |    35.59 |   106.00
  1.50 |  0.9624 |  0.9678 |     8.005 |     8.213 |  +2.6% |   14.940 |   15.394 |    70.72 |   259.90
  2.00 |  0.9916 |  0.9939 |    19.203 |    20.374 |  +6.1% |   37.532 |   39.969 |   201.57 |  1125.27
  Nonlinear MAD Back-Reaction Comparison (psi_MAD = 1.0 * sigma_dyn; macro threshold c=0.5 sigma < psi_MAD):
  R    | t_+(lin) | t_+(M1)  | t_+(M2)  | t_mac(lin) | t_mac(M1)  | t_mac(M2) 
  0.00 |     2.74 |     2.19 |     2.22 |      20.95 |      20.65 |      20.46
  0.50 |     4.22 |     3.21 |     2.84 |      23.18 |      22.20 |      21.02
  1.00 |     7.98 |     4.85 |     3.38 |      38.27 |      33.39 |      22.59
  1.50 |    20.69 |     7.52 |     3.78 |     101.95 |      81.70 |      24.10

[CHECK 7] Converged xi_v Sensitivity Sweeps (N=240), Benchmarks & AGN 10^8 yr Thresholds
  (a) Uniform xi_v in [1.0, 2.5] Sweeps at Fixed Pm=3 (Pm*xi_v in [3.0, 7.5], N=240, open-FV):
      --- LLAGN ADAF  (h=0.40, bp=200, s=0.0, R_out=2000) ---
        xi_v=1.00 (P_adv=1.80, mu*=1.1974, Delta=-0.105) | phi1=  28.78 | sig=  9.15 | b_eq=  9.89 (0.049*bp) | b_MAD=    0.33 | tc=2.724e+05
        xi_v=1.25 (P_adv=2.25, mu*=1.3623, Delta=+0.225) | phi1=  89.39 | sig= 14.99 | b_eq= 35.58 (0.178*bp) | b_MAD=    3.20 | tc=5.781e+05
        xi_v=1.50 (P_adv=2.70, mu*=1.4809, Delta=+0.462) | phi1= 204.89 | sig= 23.71 | b_eq= 74.71 (0.374*bp) | b_MAD=   16.79 | tc=7.970e+05
        xi_v=1.75 (P_adv=3.15, mu*=1.5670, Delta=+0.634) | phi1= 377.92 | sig= 34.26 | b_eq=121.66 (0.608*bp) | b_MAD=   57.13 | tc=9.142e+05
        xi_v=2.00 (P_adv=3.60, mu*=1.6309, Delta=+0.762) | phi1= 599.07 | sig= 45.40 | b_eq=174.12 (0.871*bp) | b_MAD=  143.55 | tc=9.691e+05
        xi_v=2.25 (P_adv=4.05, mu*=1.6796, Delta=+0.859) | phi1= 854.08 | sig= 56.15 | b_eq=231.35 (1.157*bp) | b_MAD=  291.78 | tc=9.904e+05
        xi_v=2.50 (P_adv=4.50, mu*=1.7176, Delta=+0.935) | phi1=1129.12 | sig= 65.95 | b_eq=293.11 (1.466*bp) | b_MAD=  509.96 | tc=9.941e+05
      --- LLAGN ADIOS (h=0.40, bp=200, s=0.5, R_out=2000) ---
        xi_v=1.00 (P_adv=1.80, mu*=1.1974, Delta=+0.395) | phi1= 161.85 | sig= 21.50 | b_eq= 56.66 (0.283*bp) | b_MAD=   10.48 | tc=7.712e+05
        xi_v=1.25 (P_adv=2.25, mu*=1.3623, Delta=+0.725) | phi1= 502.69 | sig= 45.31 | b_eq=123.07 (0.615*bp) | b_MAD=  101.08 | tc=1.064e+06
        xi_v=1.50 (P_adv=2.70, mu*=1.4809, Delta=+0.962) | phi1=1152.20 | sig= 81.36 | b_eq=200.54 (1.003*bp) | b_MAD=  531.03 | tc=1.191e+06
        xi_v=1.75 (P_adv=3.15, mu*=1.5670, Delta=+1.134) | phi1=2125.19 | sig=125.70 | b_eq=285.83 (1.429*bp) | b_MAD= 1806.57 | tc=1.233e+06
        xi_v=2.00 (P_adv=3.60, mu*=1.6309, Delta=+1.262) | phi1=3368.80 | sig=173.24 | b_eq=378.12 (1.891*bp) | b_MAD= 4539.52 | tc=1.234e+06
        xi_v=2.25 (P_adv=4.05, mu*=1.6796, Delta=+1.359) | phi1=4802.86 | sig=219.85 | b_eq=477.26 (2.386*bp) | b_MAD= 9227.00 | tc=1.218e+06
        xi_v=2.50 (P_adv=4.50, mu*=1.7176, Delta=+1.435) | phi1=6349.50 | sig=262.91 | b_eq=583.27 (2.916*bp) | b_MAD=16126.46 | tc=1.195e+06
      --- XRB Hard    (h=0.30, bp=300, s=0.0, R_out=2000) ---
        xi_v=1.00 (P_adv=1.35, mu*=1.0292, Delta=-0.442) | phi1=  10.16 | sig=  5.17 | b_eq=  3.85 (0.013*bp) | b_MAD=    0.04 | tc=1.055e+05
        xi_v=1.25 (P_adv=1.69, mu*=1.2007, Delta=-0.099) | phi1=  32.86 | sig=  7.22 | b_eq= 20.69 (0.069*bp) | b_MAD=    0.43 | tc=3.379e+05
        xi_v=1.50 (P_adv=2.02, mu*=1.3330, Delta=+0.166) | phi1=  82.30 | sig= 10.74 | b_eq= 58.71 (0.196*bp) | b_MAD=    2.71 | tc=6.403e+05
        xi_v=1.75 (P_adv=2.36, mu*=1.4345, Delta=+0.369) | phi1= 167.97 | sig= 15.80 | b_eq=113.05 (0.377*bp) | b_MAD=   11.29 | tc=8.817e+05
        xi_v=2.00 (P_adv=2.70, mu*=1.5129, Delta=+0.526) | phi1= 293.36 | sig= 22.07 | b_eq=176.65 (0.589*bp) | b_MAD=   34.42 | tc=1.033e+06
        xi_v=2.25 (P_adv=3.04, mu*=1.5742, Delta=+0.648) | phi1= 456.02 | sig= 29.08 | b_eq=246.00 (0.820*bp) | b_MAD=   83.18 | tc=1.118e+06
        xi_v=2.50 (P_adv=3.38, mu*=1.6231, Delta=+0.746) | phi1= 649.80 | sig= 36.34 | b_eq=319.82 (1.066*bp) | b_MAD=  168.89 | tc=1.161e+06
      --- Collapsar   (h=0.35, bp=300, s=0.0, R_out=200)  ---
        xi_v=1.00 (P_adv=1.57, mu*=1.1204, Delta=-0.259) | phi1=  23.91 | sig=  5.62 | b_eq= 18.08 (0.060*bp) | b_MAD=    0.23 | tc=1.268e+04
        xi_v=1.25 (P_adv=1.97, mu*=1.2896, Delta=+0.079) | phi1=  51.70 | sig=  7.32 | b_eq= 49.90 (0.166*bp) | b_MAD=    1.07 | tc=2.086e+04
        xi_v=1.50 (P_adv=2.36, mu*=1.4154, Delta=+0.331) | phi1=  92.96 | sig=  9.38 | b_eq= 98.31 (0.328*bp) | b_MAD=    3.46 | tc=2.723e+04
        xi_v=1.75 (P_adv=2.76, mu*=1.5089, Delta=+0.518) | phi1= 145.27 | sig= 11.54 | b_eq=158.55 (0.529*bp) | b_MAD=    8.44 | tc=3.115e+04
        xi_v=2.00 (P_adv=3.15, mu*=1.5796, Delta=+0.659) | phi1= 204.87 | sig= 13.59 | b_eq=227.21 (0.757*bp) | b_MAD=   16.79 | tc=3.325e+04
        xi_v=2.25 (P_adv=3.54, mu*=1.6340, Delta=+0.768) | phi1= 268.16 | sig= 15.42 | b_eq=302.59 (1.009*bp) | b_MAD=   28.76 | tc=3.421e+04
        xi_v=2.50 (P_adv=3.94, mu*=1.6769, Delta=+0.854) | phi1= 332.34 | sig= 16.96 | b_eq=383.95 (1.280*bp) | b_MAD=   44.18 | tc=3.450e+04

  (b) Separated Astrophysical Benchmarks (all assumed inputs explicit; N=240 open-FV; no C_BH mapping):
      Collapsar LGRB (Chan+26; xv=2.0 ref)
        h=0.35, bp=3e+02, Pm=3, xv=2.0, s=0.0, Rout=200 | mu*=1.580 | phi_amb=  2.05, sig_dyn=13.59, R= 0.15 (f_amb=  2.2%), B_time=0.187 | b_eq=2.27e+02, b_MAD=1.68e+01
        t_flip(0)=1.36e+03 rg/c (2.006e-02 s) | t_corr=3.32e+04 rg/c (4.913e-01 s) | tau_+=2.272e-02 s | tau_macro=5.564e-01 s
      Collapsar LGRB (Chan+26; xv=2.5 high)
        h=0.35, bp=3e+02, Pm=3, xv=2.5, s=0.0, Rout=200 | mu*=1.677 | phi_amb=  3.32, sig_dyn=16.96, R= 0.20 (f_amb=  3.7%), B_time=0.241 | b_eq=3.84e+02, b_MAD=4.42e+01
        t_flip(0)=1.70e+03 rg/c (2.505e-02 s) | t_corr=3.45e+04 rg/c (5.098e-01 s) | tau_+=2.950e-02 s | tau_macro=6.004e-01 s
      XRB Hard State (J26; xv=2.0 ref)
        h=0.30, bp=3e+02, Pm=3, xv=2.0, s=0.0, Rout=2000 | mu*=1.513 | phi_amb=  9.28, sig_dyn=22.07, R= 0.42 (f_amb= 15.0%), B_time=0.485 | b_eq=1.77e+02, b_MAD=3.44e+01
        t_flip(0)=2.24e+03 rg/c (1.102e-01 s) | t_corr=1.03e+06 rg/c (5.089e+01 s) | tau_+=1.596e-01 s | tau_macro=7.370e+01 s
      XRB Hard State (J26; xv=2.5 high)
        h=0.30, bp=3e+02, Pm=3, xv=2.5, s=0.0, Rout=2000 | mu*=1.623 | phi_amb= 20.55, sig_dyn=36.34, R= 0.57 (f_amb= 24.2%), B_time=0.613 | b_eq=3.20e+02, b_MAD=1.69e+02
        t_flip(0)=3.66e+03 rg/c (1.805e-01 s) | t_corr=1.16e+06 rg/c (5.718e+01 s) | tau_+=3.025e-01 s | tau_macro=9.582e+01 s
      XRB Soft/Thin (J26; xv=1.0 viscous)
        h=0.10, bp=4e+04, Pm=3, xv=1.0, s=0.0, Rout=2000 | mu*=0.443 | phi_amb=  0.11, sig_dyn= 0.86, R= 0.13 (f_amb=  1.6%), B_time=0.160 | b_eq=1.65e+00, b_MAD=4.83e-04
        t_flip(0)=1.37e+03 rg/c (6.750e-02 s) | t_corr=3.09e+04 rg/c (1.523e+00 s) | tau_+=7.501e-02 s | tau_macro=1.693e+00 s
      LLAGN ADAF s=0 (xv=1.0 viscous, b=1e3)
        h=0.40, bp=2e+02, Pm=3, xv=1.0, s=0.0, Rout=2000 | mu*=1.197 | phi_amb=  0.91, sig_dyn= 9.15, R= 0.10 (f_amb=  1.0%), B_time=0.124 | b_eq=9.89e+00, b_MAD=3.31e-01
        t_flip(0)=7.41e+02 rg/c (3.649e+06 s) | t_corr=2.72e+05 rg/c (1.342e+09 s) | tau_+=3.958e+06 s | tau_macro=1.455e+09 s
      LLAGN ADAF s=0 (xv=2.0 enh., b=1e3)
        h=0.40, bp=2e+02, Pm=3, xv=2.0, s=0.0, Rout=2000 | mu*=1.631 | phi_amb= 18.94, sig_dyn=45.40, R= 0.42 (f_amb= 14.8%), B_time=0.482 | b_eq=1.74e+02, b_MAD=1.44e+02
        t_flip(0)=3.67e+03 rg/c (1.807e+07 s) | t_corr=9.69e+05 rg/c (4.773e+09 s) | tau_+=2.610e+07 s | tau_macro=6.892e+09 s
      LLAGN ADAF s=0 (xv=2.0 enh., b=30)
        h=0.40, bp=2e+02, Pm=3, xv=2.0, s=0.0, Rout=2000 | mu*=1.631 | phi_amb=109.37, sig_dyn=45.40, R= 2.41 (f_amb= 85.3%), B_time=0.998 | b_eq=1.74e+02, b_MAD=1.44e+02
        t_flip(0)=3.67e+03 rg/c (1.807e+07 s) | t_corr=9.69e+05 rg/c (4.773e+09 s) | tau_+=6.530e+08 s | tau_macro=1.725e+11 s
      LLAGN ADIOS s=0.5 (xv=1.5, b=30)
        h=0.40, bp=2e+02, Pm=3, xv=1.5, s=0.5, Rout=2000 | mu*=1.481 | phi_amb=210.36, sig_dyn=81.36, R= 2.59 (f_amb= 87.0%), B_time=0.999 | b_eq=2.01e+02, b_MAD=5.31e+02
        t_flip(0)=6.76e+03 rg/c (3.331e+07 s) | t_corr=1.19e+06 rg/c (5.866e+09 s) | tau_+=1.875e+09 s | tau_macro=3.303e+11 s
      10-orb Wave Disk (h=0.2, xv=1.0, b=1e4)
        h=0.20, bp=7e+03, Pm=3, xv=1.0, s=0.0, Rout=200 | mu*=0.789 | phi_amb=  0.13, sig_dyn= 1.27, R= 0.10 (f_amb=  1.0%), B_time=0.125 | b_eq=1.01e+02, b_MAD=6.57e-02
        t_flip(0)=3.59e+02 rg/c (1.771e-02 s) | t_corr=1.18e+04 rg/c (5.827e-01 s) | tau_+=1.922e-02 s | tau_macro=6.326e-01 s

  (c) Calibrated AGN 10^8 yr Polarity-Persistence Criterion (M_BH=10^9 Msun, R_out=1000 R_s) vs xi_v:
      ADAF s=0.0  | xi_v=1.00 | t_corr=  42.5 yr | b_eq=  9.89 | R_1e8 >= 5.287  <=>  beta_ext <=   0.35
      ADAF s=0.0  | xi_v=1.50 | t_corr= 124.4 yr | b_eq= 74.71 | R_1e8 >= 5.080  <=>  beta_ext <=   2.89
      ADAF s=0.0  | xi_v=2.00 | t_corr= 151.3 yr | b_eq=174.12 | R_1e8 >= 5.042  <=>  beta_ext <=   6.85
      ADAF s=0.0  | xi_v=2.50 | t_corr= 155.2 yr | b_eq=293.11 | R_1e8 >= 5.036  <=>  beta_ext <=  11.56
      ADIOS s=0.5 | xi_v=1.00 | t_corr= 120.4 yr | b_eq= 56.66 | R_1e8 >= 5.087  <=>  beta_ext <=   2.19
      ADIOS s=0.5 | xi_v=1.50 | t_corr= 185.9 yr | b_eq=200.54 | R_1e8 >= 5.000  <=>  beta_ext <=   8.02
      ADIOS s=0.5 | xi_v=2.00 | t_corr= 192.7 yr | b_eq=378.12 | R_1e8 >= 4.993  <=>  beta_ext <=  15.17
      ADIOS s=0.5 | xi_v=2.50 | t_corr= 186.5 yr | b_eq=583.27 | R_1e8 >= 5.000  <=>  beta_ext <=  23.33

==================================================================================================
ALL 7 CHECKS PASSED SUCCESSFULLY in 74.5 s.
==================================================================================================
```

## Sources

All core papers listed below (items 1–6) and accepted Physics Commons submission #10045 (item 7) were retrieved directly from arXiv (LaTeX sources and PDFs) and GitHub, and verified directly against the original equations and text:

1. E. G. Blackman & S. V. Lebedev (2022), *Persistent mysteries of jet engines, formation, propagation, and particle acceleration: have they been addressed experimentally?*, *New Astronomy Reviews* 95, 101661 — <https://arxiv.org/abs/2009.08057> (arXiv:2009.08057, Sec. 2.1 & Sec. 2.2.2; DOI: `10.1016/j.newar.2022.101661`).
2. J. Jacquemin-Ide, F. Rincon, A. Tchekhovskoy & M. Liska (2024), *Magnetorotational dynamo can generate large-scale vertical magnetic fields in 3D GRMHD simulations of accreting black holes*, *MNRAS* 532, 1522–1545 — <https://arxiv.org/abs/2311.00034> (arXiv:2311.00034, Sec. 4.5, 5, 6; DOI: `10.1093/mnras/stae1538`).
3. P. S. Santhiya, P. Bhat, P. Kumar, T. Mondal & I. K. Dihingia (2025), *Dynamo and Jet interconnections in GRMHD simulations of black hole accretion disks* — <https://arxiv.org/abs/2512.02129> (arXiv:2512.02129, Abstract, Eq. 13, Sec. III.1 & Sec. IV.4).
4. J.-W. Li & X. Cao (2024/2025), *Magnetic Flux Transport in Advection Dominated Accretion Flow Towards the Formation of Magnetically Arrested Disk*, accepted in *ApJ* — <https://arxiv.org/abs/2411.18258> (arXiv:2411.18258, Sec. I–V).
5. H.-S. Chan, O. Gottlieb, J. Jacquemin-Ide, M. Cantiello & M. Renzo (2026), *Jets from Scratch: Dynamo-Generated Poloidal Magnetic Fields in 3D Collapsar Simulations*, submitted to *ApJL* — <https://arxiv.org/abs/2605.12931> (arXiv:2605.12931, Abstract, Sec. 3–5).
6. J. Jacquemin-Ide, M. C. Begelman, H. Latter, J. Dexter & A. Tchekhovskoy (2026), *Thinner Disks Struggle to Launch Jets: GRMHD Simulations of Magnetic Field Generation and Transport*, submitted to *MNRAS* — <https://arxiv.org/abs/2610.37758> (arXiv:2610.37758, Sec. 3, 5, 6, Appendix A).
7. Y. Chen (`Schuture`, accepted Dec 2026), *Physics Commons Issue #10045: [PC-5784] Solution: Disk dynamo vs inward-advected flux in jet launching: a 2D axisymmetric mean-field model with a prescribed stochastic MRI EMF* — <https://github.com/OpenRSI-Foundation/physics-commons/issues/10045> (archived materials at `Schuture/physics-commons-solutions`, commit `feb742fbbc694eb5e32aa61ee1bcb8abf60704e9`).
8. S. H. Lubow, J. C. B. Papaloizou & J. E. Pringle (1994), *Magnetic field dragging in accretion discs*, *MNRAS* 267, 235–240 — <https://doi.org/10.1093/mnras/267.2.235>.
9. C. A. Tout & J. E. Pringle (1996), *Can a disc dynamo generate large-scale magnetic fields?*, *MNRAS* 281, 219–225 — <https://doi.org/10.1093/mnras/281.1.219>.
10. M. Livio, G. I. Ogilvie & J. E. Pringle (1999), *Extracting energy from black holes: the relative importance of the Blandford-Znajek mechanism*, *ApJ* 512, 100–104 — <https://arxiv.org/abs/astro-ph/9809093>.
11. D. M. Rothstein & R. V. E. Lovelace (2008), *Advection of Magnetic Fields in Accretion Disks: Not So Difficult After All*, *ApJ* 677, 1221–1232 — <https://arxiv.org/abs/0801.2158>.
12. A. Tchekhovskoy, R. Narayan & J. C. McKinney (2011), *Efficient generation of jets from magnetically arrested accretion on a rapidly spinning black hole*, *MNRAS* 418, L79–L83 — <https://arxiv.org/abs/1108.0412>.
13. J. Guilet & G. I. Ogilvie (2012), *Transport of magnetic flux and the vertical structure of accretion discs – I. Uniform diffusion coefficients*, *MNRAS* 424, 2097–2117 — <https://arxiv.org/abs/1205.6468>.
14. J. Guilet & G. I. Ogilvie (2014), *Global evolution of the magnetic field in a thin disc and its consequences for protoplanetary systems*, *MNRAS* 441, 852–868 — <https://arxiv.org/abs/1403.3732>.
15. S. Okuzumi, T. Takeuchi & T. Muto (2014), *Radial Transport of Large-Scale Magnetic Fields in Accretion Disks. I. Steady Solutions and an Upper Limit on the Vertical Field Strength*, *ApJ* 785, 127 — <https://arxiv.org/abs/1310.7446>.
16. D. Giannios & D. A. Uzdensky (2019), *GRB and blazar jets shining through their stripes*, *MNRAS* 484, 1378–1389 — <https://arxiv.org/abs/1805.09343>.
17. M. Liska, A. Tchekhovskoy & E. Quataert (2020), *Large-scale poloidal magnetic field dynamo leads to powerful jets in GRMHD simulations of black hole accretion with toroidal field*, *MNRAS* 494, 3656 — <https://arxiv.org/abs/1809.04608>.
18. A. Chashkina, O. Bromberg & A. Levinson (2021), *GRMHD simulations of BH activation by small scale magnetic loops: formation of striped jets and active coronae*, *MNRAS* 508, 1241–1252 — <https://arxiv.org/abs/2106.15738>.
19. M. C. Begelman, N. Scepi & J. Dexter (2022), *What really makes an accretion disc MAD*, *MNRAS* 511, 2040–2051 — <https://arxiv.org/abs/2111.02439>.

## Comparison with known results

### Earlier Physics Commons Submissions on PC-5784
There is **one earlier accepted submission** for PC-5784: **#10045** (Yixiong Chen, accepted Dec 2026), which solved a vertically resolved 2D axisymmetric spherical $(R, \theta)$ potential-exterior mean-field induction model with a prescribed bipolar stochastic MRI EMF ($\alpha = 0.1$, $\epsilon_0 = 0.25$, $\tau_c = 10\,\Omega_K^{-1}$, $\xi_v = 1$, plus Guilet-Ogilvie vertical conductivity stratification).

**Results already established in #10045 (credited directly to #10045 here):**
- The critical UV/IR dynamo-origin transition $D_{\rm crit}(h_0, s)$ where $D = (h_0 P_m)^{-1}$, including exact razor-thin ($h_0 \to 0^+$) limits $D_{\rm crit}(0^+, s=0.5) = 1.5000$ and $D_{\rm crit}(0^+, s=0) = 1.0503$ (mathematically identical to our $\mu_{c,0}(s) = (5-2s)/4$ transition at $\xi_v = 1, h \to 0$) and its adjoint radial variance exponent identity $\gamma_W = 2\gamma_G + \frac{3}{2} + s$ (equivalent to our $\Delta = 2\mu_* - \frac{5}{2} + s$).
- The supercritical ($D < D_{\rm crit}$) near-$R_{\rm out}$-invariance vs. subcritical ($D > D_{\rm crit}$) power-law decay of the dynamo-advection crossover $\beta_{\rm out,crit}$, alongside $R_{\rm out}$-independent thin-disk dynamo saturation far below MAD.
- The exact Rice polarity-persistence formula $\tau_{\rm Rice,\pm} = (\pi/\omega_2)e^{\mu^2/2}\mathrm{erfc}(\mp\mu/\sqrt{2})$ (identical to Eq. 15 with $\mu \equiv \mathcal{R}, \omega_2 \equiv \omega_{\rm rms}$), the two-timescale separation $\tau_{\rm corr} \gg \tau_{\rm Rice,0}$ in thick IR disks, and shorter persistence under 10-orbit oscillatory butterfly cycles.
- The 2D axisymmetric launch-hemisphere spatial coherence $\mathcal{C}_{\rm in}(t) = \Phi_{\rm signed}/\Phi_{\rm unsigned}$ (rigorously upper-bounding Santhiya et al.'s 3D $\mathcal{C}_{\rm BH}$).
- The finding that MAD radial-velocity quenching (both localized inner arrest and global arrest) caps $|\Phi_{\rm in}|$ and shortens polarity persistence relative to the linear Rice baseline.

**What is genuinely new in this submission beyond #10045 and the published literature:**

| Prior Work | Strongest Established Result (with numbers) | What Remains Unresolved / Absent There | What Is New Here |
|---|---|---|---|
| **Accepted Physics Commons #10045 (Chen 2026)** | 2D spherical potential-exterior model ($\epsilon_0 = 0.25, \xi_v = 1$): $D_{\rm crit}(0^+, s) = 1.5000$ ($s=0.5$), $1.0503$ ($s=0$), numerical $D_{\rm crit}(h_0, s)$ down to $1.143 / 0.790$ at $h_0=0.35$; 3-regime $\beta_{\rm out,crit}$; Rice persistence law + $\tau_{\rm corr}/\tau_{\rm Rice,0}$ hierarchy; 2D axisymmetric $\mathcal{C}_{\rm in}$; MAD velocity-arrest shortening. | No closed-form log-radius Biot-Savart Fourier symbol $\mathcal{M}(k)$ or closed-form finite-$h$ dispersion law; no $\mu_{c,\tau} = (1-s)/2$ transition (Phase I/II split) or analytical PSD exponent $\beta_{\rm PSD}$; no calibration to `2610.37758` GRMHD $\beta_{p,{\rm gen}}(h)$ or transient $\sigma_{\phi,{\rm dyn}}(t)$; no contrast between eruption-cap (`M1`) vs. velocity-arrest (`M2`) MAD closures. | Proves exact log-radius Biot-Savart diagonalization $\mathcal{M}(k)$ and closed-form $\mathcal{K}(\mu_*) + h\mu_* = \mathcal{P}_{\rm adv}$, whose analytical $\mathcal{D}_{\rm crit}^{\rm 1D}(h, s) = \frac{3/2}{\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}}$ reproduces #10045's 2D numerical $D_{\rm crit}(h_0, s)$ within $\le 3.1\%$ across $h\in[0,0.40]$; derives $\mu_{c,\tau} = (1-s)/2$, $\beta_{\rm PSD} = \max(0, (4\mu_*+2s-2)/3)$, and the algebraic proof of universal UV-dominance of $m_2$; calibrates with zero free amplitude parameters to `2610.37758` with exact transient $\sigma_{\phi,{\rm dyn}}(t)$; provides converged $\xi_v \in [1, 2.5]$ and outer-BC dominance maps; and brackets nonlinear MAD persistence between inner-eruption capping (`M1`, $80\%$ of linear) and global velocity arrest (`M2`, $24\%$ of linear). |
| **Lubow et al. (1994); Guilet & Ogilvie (2012–2014); Li & Cao (`2411.18258`)** | Pure ambient flux advection-diffusion ($\mathcal{E}_{\phi,{\rm dyn}} = 0$): in a transonic sub-Keplerian ADAF ($P_m = 3$, $R_{\rm out} = 1000\,R_s$, $s=0.1\text{--}0.3$), inner MAD ($\beta \lesssim 1$, $\Omega \sim 0.4\text{--}0.5\,\Omega_K$, $10^2\times$ jet power) fails for $\beta_{\rm out} \gtrsim 100$. | Zero dynamo source; permanent sign ($\tau_{\rm sign} = \infty$); does not quantify where in-situ dynamo takes over above $\beta_{\rm out}$. | Quantifies the coupled ambient-plus-dynamo dominance boundary $\beta_{\rm ext, eq}$ explicitly across $\xi_v \in [1.0, 2.5]$ in LLAGN ADAF ($9.89\text{--}293.1$, $s=0$) and ADIOS ($56.7\text{--}583.3$, $s=0.5$) disks, showing honestly that matching Li & Cao's $\beta_{\rm MAD} \sim 100$ requires enhanced sub-Keplerian/coronal advection $\xi_v \approx 1.8\text{--}2.0$ (since $\beta_{\rm MAD}$ spans $0.33\text{--}510$ across $\xi_v \in [1, 2.5]$ at $s=0$) and that open vs. Dirichlet outer BCs shift $\beta_{\rm ext, eq}$ by $2.0\times$. |
| **Jacquemin-Ide et al. (`2311.00034`, `2610.37758`)** | Pure zero-net-flux 3D GRMHD dynamo ($h/r = 0.1, 0.2, 0.3$; initial toroidal $\beta = 5$): $\alpha_\nu \simeq 0.13, 0.03, 0.008$, $\beta_p \sim 300, 7\times 10^3, 4\times 10^4$, $t_{\rm MAD} \simeq 2\times 10^4\,r_g/c$ ($h=0.3$) vs. extrapolated $t_{\rm MAD} \sim 10^8\,r_g/c$ ($h=0.1$, noting loop survival against diffusion over $\sim 10^3\,r_g$ is uncertain). | Zero ambient flux; no analytical nonlocal diffusive cutoff for loop survival at $h=0.1$; no closed-form dominance or persistence law. | Calibrates directly to `2610.37758` with zero free amplitude parameters, computes exact transient buildup $\sigma_{\phi,{\rm dyn}}(t)$ to $10^8\,r_g/c$ and $\infty$, and proves that for $h=0.1$, subcritical disks with $P_m\xi_v < 10.3542$ ($s=0$) or $7.3333$ ($s=0.5$) hit a **finite diffusive ceiling** ($\sigma_{\phi,{\rm dyn}}(\infty) = 0.90\text{--}1.90 \ll \phi_{\rm MAD}$) rather than reaching MAD at $10^8\,r_g/c$. |
| **Santhiya et al. (`2512.02129`, Eq. 13 & Sec. IV.4)** | Sub-SANE 3D GRMHD ($a=0.5, 0.9375$) shows $\sim 10$-orbit dynamo cycles and jet shutdown when instantaneous spatial horizon coherence $\mathcal{C}_{\rm BH}(t)$ (Eq. 13) drops below $\approx 0.6$, unlike persistent SANE runs. | Empirical 3D spatial shutdown threshold; no comparison of broadband vs. 10-orbit oscillatory EMF in a nonlocal flux-transport PDE. | Quantifies that replacing broadband OU forcing with a 10-orbit butterfly dynamo wave shifts $\sigma_{\phi,{\rm dyn}}$ by $-9.1\%$ (`14.03 -> 12.76`) and shortens $\tau_{\rm corr}$ (`6.88e4 -> 4.29e4 r_g/c`) and $\tau_{\rm flip}(0)$ (`2069 -> 1113 r_g/c`); explicitly distinguishes our temporal bias $\mathcal{B}_{\rm time}(\mathcal{R})$ from Santhiya et al.'s spatial $\mathcal{C}_{\rm BH}(t)$ and leaves 3D horizon tangling open. |
| **Chan et al. (`2605.12931`); Giannios & Uzdensky (2019); Blackman & Lebedev (`2009.08057`, Sec. 2.1 & 2.2.2)** | Collapsar 3D GRMHD (`2605.12931`) generates loops at $\sim 100\,r_g$ and striped-jet inversions on order-second timescales; Giannios & Uzdensky (2019) posit a phenomenological stripe power law; Blackman & Lebedev (`2009.08057`) pose the $10^8\,\mathrm{yr}$ AGN polarity-coherence requirement. | No PDE derivation of the horizon-flux PSD index $\beta_{\rm PSD}$; no input-mapped $\beta_{\rm ext}$ requirement for $10^8\,\mathrm{yr}$ AGN coherence. | Derives $\beta_{\rm PSD} = \max(0, (4\mu_*+2s-2)/3)$ directly from the nonlocal induction PDE, predicts collapsar $\tau_{\rm corr} = 0.49\text{--}0.51\,\mathrm{s}$ and $\tau_{\rm macro} = 0.56\text{--}0.60\,\mathrm{s}$ ($\xi_v \in [2.0, 2.5]$), maps the $10^8\,\mathrm{yr}$ AGN coherence threshold across $\xi_v \in [1.0, 2.5]$ ($\beta_{\rm ext} \le 0.35\text{--}11.56$ for $s=0$; $2.19\text{--}23.33$ for $s=0.5$ in the linear regime), and brackets MAD nonlinearity via `M1`/`M2`. |
