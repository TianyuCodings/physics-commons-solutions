# PC-000082: 2D/3D Finite-Thickness Magnetic Flux-Transport Bounds, In-Situ MRI Dynamo Closures, and Radiation-Battery Limits in Magnetically Arrested Black-Hole Accretion

## Result

Within the axisymmetric non-local magnetic flux-transport framework (Lubow, Papaloizou & Pringle 1994; Cao 2011; Guilet & Ogilvie 2012, 2013, 2014; Okuzumi, Takeuchi & Muto 2014; Ma et al. 2026) coupled to the magnetically arrested disk (MAD) saturation criterion $\Phi_{\rm BH} = \phi_{\rm MAD}\sqrt{\dot{M}_{\rm BH} r_g^2 c}$ ($\phi_{\rm MAD} \simeq 50$ in Gaussian units for thick flows, Narayan et al. 2022; $\phi_{\rm MAD} \simeq 20$ for thin MADs, Jacquemin-Ide et al., arXiv:2610.37758) and the MAD turbulent magnetic Prandtl number $\mathcal{P}_m \equiv \nu/\eta \simeq 3$ (within the measured range $\mathcal{P}_m \simeq 1\text{--}5$ of Jacquemin-Ide et al., arXiv:2510.25842), we adopt a single baseline vertical-structure advection factor **$f_{\rm vert} \equiv |v_\psi|/|v_R| = 1$** uniformly across all benchmarks and timescales (reporting uniform **$f_{\rm vert} = 2$** sensitivity throughout), **explicitly withdraw** both the previously claimed thin-disk wind-locked MAD branch (Revision 1) and the previously claimed $+q h$ finite-thickness relation $\mathcal{R} = \mathcal{K}(q) + q h$ and its Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$ (Revision 2), and establish five verified quantitative results:

1. **Thin-Sheet Cancellation, First-Order 2D/3D Finite-Thickness Flux-Bowing Dispersion Theorem, Universal Spherical $\mathrm{Rm}_r$ Floor, and Solenoidal Coherence Theorem (External Advection):**
   - *Withdrawal of $\mathcal{R} = \mathcal{K}(q) + q h$ and thin-sheet limit:* In the vertically integrated induction equation coupled to the midplane thin-sheet Biot–Savart law (Okuzumi et al. 2014, Eqs. 6, 12, 16; Guilet & Ogilvie 2014), both equations act on the total vertically integrated sheet current $K_\phi(R) = \int_{-H}^H J_\phi(R, z)\,dz = \frac{c}{2\pi} B_R(R, H) - \frac{c}{4\pi}\frac{\partial}{\partial R}\int_{-H}^H B_z\,dz$, while the exterior vacuum potential field satisfies $B_R^{\rm vac}(R, H) = [\mathcal{K}(q) - q h + O(h^2)] B_z(R, 0)$. The $-H\partial_R B_z = +q h B_z$ radial-derivative term therefore **cancels identically**, leaving in the zero-thickness thin-sheet limit (omitting all structure-dependent $O(h)$ terms)
     $$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \mathcal{K}(q) \equiv \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}, \qquad \mathcal{K}(q)\,\mathcal{K}(2-q) = 1 \quad (0 < q < 2),$$
     with $\mathcal{K}(1) = 1$, $\mathcal{K}(5/4) = 1.42812529$, universal MAD critical exponent $\Delta \equiv q - (\frac{5}{4} - \frac{s}{2})$ for $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$, and thin-sheet aspect-ratio threshold $h_{\rm crit}^{\rm thin} = \mathcal{K}(\frac{5}{4}-\frac{s}{2})/(\frac{3}{2}\mathcal{P}_m f_{\rm vert})$ (**no** Prandtl-number floor in the thin-sheet approximation; for $\mathcal{P}_m = 3, f_{\rm vert} = 1$: $h_{\rm crit}^{\rm thin} = 0.3174, 0.2554, 0.2222$ at $s = 0, 0.3, 0.5$; at $f_{\rm vert} = 2$: $0.1587, 0.1277, 0.1111$).
   - *First-order finite-thickness 2D/3D dispersion theorem:* Solving both the 2D axisymmetric self-similar wedge induction PDE inside $|z| \le h R$ for purely spherical radial flow ($v_\theta = 0$, i.e., streamlines tangent to $z = \pm h R$ with $v_z = (z/R) v_R$, smoothly matched across $\cos\theta_s = x_0 = h/\sqrt{1+h^2}$ to the exterior vacuum potential solution) and the 3D finite-thickness slab Biot–Savart integral (Cao 2011; Ma et al. 2026) proves that radial diffusion $(2-q)(1-q)h$ cancels identically across the disk–vacuum boundary, while finite current-layer thickness and off-midplane flux bowing yield the **vertical-structure-dependent** exact first-order dispersion relation
     $$\mathcal{R}(q, h; p) = \mathcal{K}(q) + c_{\rm struct}[p]\,(2-q)\,\mathcal{K}(q)^2\,h + O(h^2), \qquad c_{\rm struct}[p] \equiv \int_0^\infty \left[1 - P_1(u)^2\right] du = c_{\rm mid}[p] + c_{\rm bow}[p],$$
     where $P_1(u) = \int_0^u p(s)\,ds$ is the cumulative normalized conductivity-weighted advection profile ($\int_0^\infty p(u)\,du = 1$). Closed-form shape factors are $c_{\rm struct} = 0$ (razor-thin sheet), $\frac{18}{35} = 0.5143$ (parabolic), $\frac{2}{3} = 0.6667$ (uniform slab; with midplane-evaluated 3D Biot–Savart yielding $c_{\rm mid} = \frac{1}{2}$), $\frac{2\sqrt{2}}{\pi} = 0.9003$ (equivalent-width Gaussian $e^{-\pi u^2/4}$), $1$ (surface-layer sheet), and $\frac{2}{\sqrt{\pi}} = 1.1284$ (unit-variance Gaussian $\sqrt{2/\pi}\,e^{-u^2/2}$). (Strictly horizontal cylindrical inflow $v_z = 0$ crossing $z = \pm h R$ omits the opposing $v_z\partial_z\psi$ term and shifts $(2-q)$ to $(\frac{3}{2}-q)$.) Non-circular finite-domain 3D slab Biot–Savart BVP solutions on $[1, 10^4]$ verify both midplane and $z$-averaged dispersion curves to $|q_{\rm BVP} - q_{\rm ex}| \le 4\times 10^{-4}$ with monotone $O(N^{-2})$ grid convergence ($N = 80, 140, 220$). By contrast, dynamical Lorentz-force backreaction across the $\beta \sim 1$ transition in weak-field stratified disks (Guilet & Ogilvie 2012, 2013, 2014; omitted in kinematic models) produces an $O(h)$ term of **opposite** antidiffusive sign ($-\frac{1}{3}\zeta_B q h$ in uniform-$\alpha$ marginal-MRI theory).
   - *Universal spherical magnetic-Reynolds-number floor (all orders in $h$):* By the Sturm–Liouville Rayleigh-quotient bound on the 2D spherical induction ODE with ground-state eigenfunction $g_0(\cos\theta) = \sin^2\theta$ ($\lambda_0 = 2$), any steady axisymmetric self-similar ($q \in (0,2)$ constant, zero internal EMF) purely radial ($v_\theta = 0$) flow with arbitrary diffusivity profile $\eta(r, \theta) > 0$ and arbitrary thickness $0 < h < \infty$ must obey the exact inequality
     $$\sup_{\theta \in (0, \pi)} \mathrm{Rm}_r(\theta) \equiv \sup_{\theta} \frac{|v_r(r,\theta)| r}{\eta(r,\theta)} \;\ge\; \sup_{\theta}\left(-\frac{v_r r}{\eta}\right) \;\ge\; \frac{q(3-q)}{2-q},$$
     with equality iff $-v_r r/\eta$ is uniform over the full $4\pi$ sphere. For viscous radial inflow $\sup_\theta \mathrm{Rm}_r = \frac{3}{2}\mathcal{P}_m f_{\rm vert}$ at $q = q_{\rm crit} = \frac{5}{4} - \frac{s}{2}$, this yields the true geometric spherical Prandtl floor $\mathcal{P}_m f_{\rm vert} > \frac{2}{3}\frac{q_c(3-q_c)}{2-q_c} = \frac{35}{18} \simeq 1.9444$ ($s=0$), $\frac{209}{135} \simeq 1.5481$ ($s=0.3$), and $\frac{4}{3} \simeq 1.3333$ ($s=0.5$). For $\mathcal{P}_m = 3$, finite-thickness $h_{\rm crit}$ at baseline $f_{\rm vert} = 1$ rises from thin-sheet ($0.3174, 0.2554, 0.2222$ at $s=0, 0.3, 0.5$) to $0.3943, 0.3004, 0.2540$ (3D midplane slab), $0.4307, 0.3186, 0.2660$ (3D $z$-averaged slab), $0.4639, 0.3307, 0.2727$ (2D uniform-cone ODE), and $0.4861, 0.3434, 0.2820$ (2D equivalent-width Gaussian ODE).
   - *Exact solenoidal ($\nabla\cdot\mathbf{B}=0$) coherence theorem:* For any statistically homogeneous, isotropic, divergence-free 3D random external field with 1D magnetic energy spectrum $E_M(k)$,
     $$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2 k R} J_2(t)\,dt\right)dk, \qquad f_{\rm coh}(R) \equiv \frac{\sqrt{\langle \Phi(R)^2 \rangle}}{\pi R^2 \sqrt{\langle B_z^2 \rangle}} \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right),$$
     where $M_2 = \int_0^{j_{2,1}} J_2(t)\,dt = 1.3736178055$ ($\sqrt{M_2} = 1.1720144221$), proving $(\ell_\Phi/R)^{3/2}$ solenoidal flux suppression.

2. **Withdrawal of Thin-Disk Wind-Locked MAD Branch and Corrected Unclipped Eq. (22) Obstruction:**
   We reaffirm the **complete withdrawal** of the previously claimed thin-disk wind-locked MAD branch and all thin-disk hysteresis claims. Re-solving the coupled wind-torque BVP (Eqs. 18, 22) **without clipping, without a $\beta_z \ge 1$ floor, and with the corrected thin-sheet operator (no $+h L_{\rm rd}$)** to $\max|{\rm LHS}_{22}-{\rm RHS}_{22}|/{\rm RHS}_{22} < 10^{-11}$ confirms a valid weak-field SANE branch ($\phi_{\rm BH} = 0.00438\text{--}0.00801$, $\beta_{z,\min} \ge 9.89$, $|v_r|/v_K < 10^{-3}$ for $\beta_{\rm visc} \in [300, 1000]$), while proving analytically ($B_z < \sqrt{\dot{M} v_K/(2\kappa_{\phi,\rm eff} R^2)} \propto R^{-5/4}$ vs split-monopole $B_{R,s} \propto R^{-2}$) and numerically that the formal unclipped upper root occurs only in an unphysical, grid-non-converged regime ($\beta_{z,\min} = 6.95\times 10^{-6}\text{--}3.07\times 10^{-4} \ll 1$, $\alpha_{\max} = 114.1\text{--}758.5 \gg 1$, $|v_r|/v_K = 391\text{--}1.73\times 10^4 \gg 1$; at $\beta_{\rm visc}=300$, $\mathcal{R}_{\max}$ jumps from $1625.9$ at $N=100$ to $277.4$ at $N=140$, and 3D-midplane at $N=140$ likewise gives $\mathcal{R}_{\max} = 365.2, \beta_{z,\min} = 2.70\times 10^{-4}, |v_r|/v_K = 445$).

3. **In-Situ MRI Dynamo Order-of-Magnitude Closure (All 3 Runs of arXiv:2610.37758), 3D-Regularized Strictly Positive Green's-Function Ceiling, and Cyclic-Wave Attenuation:**
   Balancing azimuthal Faraday random walks against vertical potential-field diffusion yields $\beta_p^{-1/2} = C_{\rm dyn}\mathcal{P}_m^{1/2}\alpha_\nu^{1/2} h$. Across **all three** 3D GRMHD runs of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758; $\mathcal{P}_m = 3$), $C_{\rm dyn} = 0.3082$ ($h=0.3$), $0.2440$ ($h=0.2$, Sec. 3.2/3.3 $\alpha_\nu = 0.02, \beta_p = 7\times 10^3$; $0.1992$ for Sec. 6.1's $\alpha_\nu = 0.03$; $0.1667$ with rounded $\beta_p^{-1}=10^{-4}$), and $0.3227$ ($h=0.1$), spanning a $27.0\%$ ($44.6\%$) peak-to-peak spread (2-run fit out-of-sample error at $h=0.2$ is $3.70\times$ / $3.29\times$ too low). Calibrated across all three runs ($C_{\rm dyn} = 0.2895, c_\alpha = 1.8200$ for $\gamma_\alpha = 0.50$), the closure $\beta_p \propto h^{-4}$ ($h^{-4.26}$ for $\gamma_\alpha=0.53$), $\alpha_\nu \propto h^2$ ($h^{2.26}$) reproduces the $133\times$ jump in $\beta_p$ to within factors of $2.0\text{--}2.4\times$.
   Using the **3D finite-thickness slab** Biot–Savart operator (whose finite $H = h R$ regularizes the thin-sheet edge singularity and guarantees strict positivity $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ at every cell without artificial radial diffusion, bringing centered and upwind ceilings within $< 10\%$ across 5.5 radial decades and $\le 3\%$ on compact/thin domains), the steady-state distributed coherent dynamo ceiling on $[2, 2000]\,r_g$ obeys strict sub-MAD limits for thin disks across **all** operators (thin-sheet, 3D-midplane, 3D-$z$-averaged): $\phi_{\rm BH}^{\rm dyn, max} \le 0.86$ ($h=0.03$) and $\le 2.58$ ($h=0.10$) at $f_{\rm vert}=1$, and $\le 1.05$ ($h=0.03$) and $\le 6.56$ ($h=0.10$) even at $f_{\rm vert}=2, s=0.5$ (far below $\phi_{\rm MAD} = 20$ or $50$). Recomputed single-radius ($R_0 = 20\,r_g$) accumulation timescales at baseline $f_{\rm vert} = 1$ ($\gamma_\alpha = 0.50$; thin / 3D-mid / 3D-avg) are $(1.44 / 1.87 / 2.01)\times 10^5\,r_g/c$ ($h=0.3$, measured MAD $2\times 10^4$), $(1.73 / 2.04 / 2.13)\times 10^6\,r_g/c$ ($h=0.2$, extrapolated $7\times 10^5$), and $(4.24 / 4.41 / 4.46)\times 10^7\,r_g/c$ ($h=0.1$, extrapolated $10^8$ with $\phi_{\rm MAD}=20$); at sensitivity $f_{\rm vert}=2$, $(2.97 / 3.52 / 3.74)\times 10^4$, $(2.93 / 3.41 / 3.59)\times 10^5$, and $(7.83 / 8.49 / 8.70)\times 10^6\,r_g/c$. In the complex frequency-domain Biot–Savart BVP ($P_{\rm dyn} = 10\,P_{\rm orb}$, arXiv:2612.27359), AC/DC inward transmission collapses from $62.3\%$ (thin) / $70.1\%$ (3D-mid) at $h=0.3$ to $0.39\%$ / $0.35\%$ at $h=0.1$ ($161\times\text{--}203\times$ drop at $f_{\rm vert}=1$; $757\times\text{--}801\times$ at $f_{\rm vert}=2$).

4. **Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries (Clarifying Vyas & Pe'er 2026):**
   Poynting–Robertson / anisotropic radiation drag has a mass-independent universal poloidal flux-generation rate $\dot{\Phi}_0 = 2\pi m_p c^3 / e = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, imposing ideal minimum MAD time $t_{\rm MAD}^{\rm PR, min} \propto M_{\rm BH}^{3/2}$ that exceeds the Salpeter time ($45\,\text{Myr}$) for $M_{\rm BH} > 1.124\times 10^7\,M_\odot$ and the Hubble time ($13.8\,\text{Gyr}$) for $M_{\rm BH} > 5.111\times 10^8\,M_\odot$ (Eddington, $r_{\rm bat}=6\,r_g, \xi_{\rm geom}=1$). For Vyas & Pe'er's (2026, arXiv:2602.01097) $10\,M_\odot$ setup ($t=1\,\text{s}$), ideal generation gives $\langle B_p \rangle = 1.84\times 10^3\,\text{G}$ (consistent with their radiation-dominated $B_r \sim 10^3\text{--}10^4\,\text{G}$) but only $\Phi(1\,\text{s})/\Phi_{\rm MAD}(\dot{m}=0.1) = 7.50\times 10^{-6}$. Recomputing the steady turbulent PR BVP without $+q h$ caps $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD}$ at baseline $f_{\rm vert} = 1$ (thin / 3D-mid; with $f_{\rm vert} = 2$ thin upper caps in parentheses) to $\le 4.36\times 10^{-7}$ / $4.21\times 10^{-7}$ ($\le 4.71\times 10^{-7}$) in BHXRBs, $\le 1.65\times 10^{-10}$ / $1.60\times 10^{-10}$ ($\le 1.79\times 10^{-10}$) in Eddington quasars ($\le 1.51\times 10^{-10}$ / $1.46\times 10^{-10}$ at $0.3\,\dot{M}_{\rm Edd}$), $\le 2.89\times 10^{-16}$ / $2.01\times 10^{-16}$ ($\le 3.00\times 10^{-16}$) in Sgr A\*, and $\le 7.06\times 10^{-16}$ / $4.91\times 10^{-16}$ ($\le 7.32\times 10^{-16}$) in M87\*.

5. **Revised, Self-Consistent Astrophysical Benchmark Verdicts Across Zero-Thickness and 3D Finite-Thickness Operators (Baseline $f_{\rm vert} = 1$, Sensitivity $f_{\rm vert} = 2$):**
   - **M87\*** ($M = 6.5\times 10^9\,M_\odot, h = 0.40, s = 0.5, r_B = 5.5\times 10^5\,r_g$, adopted $B_{\rm obs} = 100\,\mu\text{G}$, $\ell_\Phi = 0.3\,r_B$): Removing the erroneous $+qh$ term flips the thin-sheet verdict dramatically: at baseline **$f_{\rm vert} = 1$**, the **zero-thickness thin-sheet** BVP ($O(h)$ omitted) gives $q = 1.394, \Delta = +0.394$ and **$B_{\rm crit}^{\rm tang} = 13.1\,\mu\text{G} \ll 100\,\mu\text{G}$ (PASSES comfortably)**, and the **3D finite-thickness midplane slab** BVP (Cao 2011 / Ma et al. 2026 kernel) gives $q = 1.257, \Delta = +0.257$ and **$B_{\rm crit}^{\rm tang} = 78.7\,\mu\text{G} < 100\,\mu\text{G}$ (PASSES)**; however, the **3D $z$-averaged slab** BVP ($c_{\rm struct} = \frac{2}{3}$) gives $q = 1.216, \Delta = +0.216$ and **$B_{\rm crit}^{\rm tang} = 139\,\mu\text{G} > 100\,\mu\text{G}$** (marginally exceeding $100\,\mu\text{G}$, needing only $f_{\rm vert} \ge 1.040$ or $\ell_\Phi \ge 0.374\,r_B$), and 2D wedge-ODE uniform-cone ($q = 1.189$) and equivalent-width Gaussian ($q = 1.171$) vertical profiles are stricter still. Thus, at $f_{\rm vert} = 1$, M87\*'s external Bondi advection threshold spans $13.1\text{--}139\,\mu\text{G}$ and sits right across $100\,\mu\text{G}$ depending on the vertical current profile (while at $f_{\rm vert} = 2$, **all** models pass easily at $B_{\rm crit}^{\rm tang} = 0.25\text{--}0.92\,\mu\text{G}$). The **in-situ MRI dynamo passes across all operators** at $f_{\rm vert}=1$ ($\phi_{\rm BH}^{\rm dyn, max} = 668\text{--}705$ thin, $150\text{--}163$ 3D-mid, $97\text{--}106$ 3D-avg $> 50$; $t_{\rm MAD}^{\rm dyn} = 14.8\text{--}22.3\,\text{yr}$). Radiation battery fails ($t_{\rm min} = 1.17\times 10^{15}\,\text{yr}$).
   - **Sgr A\*** ($M = 4.0\times 10^6\,M_\odot, h = 0.40, s = 0.5, r_B = 3.7\times 10^5\,r_g$, adopted $B_{\rm obs} = 2.0\,\text{mG}$, $\ell_\Phi = 0.3\,r_B$): At baseline **$f_{\rm vert} = 1$**, **both** tangled external Wolf–Rayet wind advection ($B_{\rm crit}^{\rm tang} = 90.9\,\mu\text{G}$ thin, $0.517\,\text{mG}$ 3D-mid, $0.900\,\text{mG}$ 3D-avg, all well below $2.0\,\text{mG}$) **and** in-situ MRI dynamo ($\phi_{\rm BH}^{\rm dyn, max} = 571\text{--}598$ thin, $135\text{--}145$ 3D-mid, $88\text{--}96$ 3D-avg $> 50$; $t_{\rm MAD}^{\rm dyn} = 0.0091\text{--}0.0137\,\text{yr}$) **robustly pass across all operators**. Radiation battery fails ($t_{\rm min} = 1.76\times 10^{12}\,\text{yr}$).
   - **BHXRB Hard State (GX 339-4 compact inner hot flow, $M = 8\,M_\odot, \dot{m}=0.02, h = 0.35, s = 0.3, r_{\rm tr} = 50\,r_g$):** Even without $+qh$, on the compact domain $[2, 50]\,r_g$ the **steady-state linear in-situ dynamo ceiling still fails** to reach $\phi_{\rm MAD} = 50$ across all operators at both $f_{\rm vert} = 1$ ($\phi_{\rm dyn} = 8.64\text{--}8.83$ thin, $5.83\text{--}5.89$ 3D-mid, $5.20\text{--}5.24$ 3D-avg $\ll 50$) and $f_{\rm vert} = 2$ ($\phi_{\rm dyn} = 11.3\text{--}11.5$ thin, $9.11\text{--}9.30$ 3D-mid, $8.27\text{--}8.42$ 3D-avg $\ll 50$). External uniform-field advection from $50\,r_g$ at $f_{\rm vert} = 1$ requires near-equipartition to modestly sub-equipartition fields ($\beta_{\rm crit}^{\rm unif} = 3.46$ thin, $1.28$ 3D-mid, $0.94$ 3D-avg; rising to $20.4\text{--}41.2$ at $f_{\rm vert}=2$). Reaching $\phi_{\rm dyn} = 50$ linearly requires a much larger hot-flow extent ($r_{\rm tr} \ge 1.50\times 10^4\,r_g$ thin at $f_{\rm vert}=1$, while 3D-mid/3D-avg reach only $35.7/26.0 < 50$ even at $5\times 10^5\,r_g$; at $f_{\rm vert}=2$, $r_{\rm tr} \ge 562, 1146, 1640\,r_g$), a thicker flow ($h \gtrsim 0.40$), a sub-MAD jet ($\phi_{\rm BH} \sim 5\text{--}12$), or nonlinear stagnation-point loop trapping beyond the linear ceiling.
   - **BHXRB Soft State (GX 339-4 thin disk, $h = 0.03, s = 0, r_{\rm out}=10^5\,r_g$) & Luminous Thin-Disk Quasar ($M = 10^8\,M_\odot, \dot{m}=0.3, h = 0.03, s = 0, r_{\rm out}=10^4\,r_g$):** Across **all** operators and both $f_{\rm vert} = 1$ ($\Delta = -1.109$ to $-1.110$) and $f_{\rm vert} = 2$ ($\Delta = -0.959$ to $-0.962$), **all three mechanisms fail decisively**: linear advection requires $f_{\rm vert} > 10.58\text{--}10.81$ ($\beta_{\rm crit}^{\rm unif} = (7.7\text{--}7.9)\times 10^{-10}$ and $(1.24\text{--}1.27)\times 10^{-7}$ at $f_{\rm vert}=1$), steady dynamo ceilings remain $\phi_{\rm BH}^{\rm dyn, max} \le 0.71$ ($f_{\rm vert}=1$) and $\le 0.83$ ($f_{\rm vert}=2$), cyclic waves annihilate ($\Gamma_{\rm wave} = 7.32\times 10^5$ / $1.83\times 10^5$), and steady PR batteries yield $\le 4.36\times 10^{-7}$ and $\le 1.51\times 10^{-10}$ at $f_{\rm vert}=1$ ($\le 4.71\times 10^{-7}$ and $\le 1.63\times 10^{-10}$ at $f_{\rm vert}=2$).

## Claim

partial result

## Which open part

PC-000082 asks where the coherent large-scale poloidal magnetic flux sustaining a MAD originates, requiring criteria for (i) when external field advection supplies MAD flux and (ii) when internal disk dynamos organize coherent poloidal flux near the black hole.

We prove analytical criteria for external advection—the first-order 2D/3D finite-thickness flux-bowing dispersion theorem, an all-orders Sturm–Liouville spherical $\mathrm{Rm}_r$ floor, the MAD critical exponent $\Delta$, and an exact solenoidal coherence bound—alongside radiation-battery flux caps, a 3-run MRI dynamo closure (arXiv:2610.37758) with 3D-regularized strictly positive Green's-function ceilings and cyclic-wave attenuation, and an unclipped breakdown analysis for constant-$\dot{M}$ thin-disk wind-locked MAD equilibria. Open for a full microscopic solution are 3D GRMHD/kinetic derivations of $(\mathcal{P}_m, f_{\rm vert}, C_{\rm dyn})$, dynamical vertical-structure $O(h)$ effects ($v_{DB}$) at finite inclination, nonlinear loop trapping in compact hot flows, and long-duration 3D GRMHD tests of thin ($h \lesssim 0.05$) MAD formation.

## Derivation

All electromagnetic equations are written in Gaussian cgs units; conversion to Heaviside–Lorentz GRMHD code units uses $B_{\rm G} = \sqrt{4\pi}\,B_{\rm HL}$ (so $\phi_{\rm MAD,G} \simeq 50$ equals $\phi_{\rm MAD,HL} \simeq 14.1$, and $\phi_{\rm MAD,G} \simeq 20$ equals $\phi_{\rm MAD,HL} \simeq 5.6$). We define the turbulent magnetic Prandtl number $\mathcal{P}_m \equiv \nu/\eta$ ($\mathcal{P}_m \simeq 3$; Guilet & Ogilvie 2012–2014; Jacquemin-Ide et al., arXiv:2510.25842), which is the inverse of $P_{\rm m} \equiv \eta/\nu$ used by Cao & Spruit (2013) and Ma et al. (2026; where $P_{\rm m} = 0.5$ corresponds to $\mathcal{P}_m = 2$).

### 1. Exact Thin-Sheet Cancellation and 2D/3D Finite-Thickness Flux-Transport Theory

#### 1.1 Exact Cancellation of Radial Diffusion in the Thin-Sheet Limit (Withdrawal of $\mathcal{R} = \mathcal{K}(q) + q h$)

In cylindrical coordinates $(R, \phi, z)$ under axisymmetry ($\partial_\phi = 0$), define the poloidal flux function $\psi(R, z, t) = R A_\phi(R, z, t)$ so that
$$B_R = -\frac{1}{R}\frac{\partial \psi}{\partial z}, \qquad B_z = \frac{1}{R}\frac{\partial \psi}{\partial R}, \qquad \Phi(R, t) = 2\pi \int_0^R B_z(R', 0, t)\,R'\,dR' = 2\pi \psi(R, 0, t).$$
The axisymmetric azimuthal induction equation is (Okuzumi, Takeuchi & Muto 2014, Eqs. 4–5; Guilet & Ogilvie 2012, Eq. 10)
$$\frac{\partial \psi}{\partial t} + v_R \frac{\partial \psi}{\partial R} + v_z \frac{\partial \psi}{\partial z} = -\frac{4\pi R \eta}{c} J_\phi + R \mathcal{E}_{\phi,\rm src}, \qquad J_\phi = \frac{c}{4\pi}\left(\frac{\partial B_R}{\partial z} - \frac{\partial B_z}{\partial R}\right). \tag{1}$$
Dividing Eq. (1) by $\eta(R, z)$ and integrating vertically across the disk $-H(R) \le z \le H(R)$ (dropping $O(h)$ vertical variations of $\psi$ and $v_z\partial_z\psi$ in the thin-sheet limit; finite-$h$ flow geometry is treated in Sec. 1.2) yields Okuzumi et al. (2014, Eq. 6):
$$\frac{\partial \psi}{\partial t} - |v_\psi(R)|\frac{\partial \psi}{\partial R} = -\frac{2\pi R \eta_\psi(R)}{c H(R)}\,K_\phi(R) + R\,\bar{\mathcal{E}}_{\phi,\rm src}(R, t), \tag{2}$$
where $\eta_\psi^{-1} \equiv \frac{1}{2H}\int_{-H}^H \eta^{-1} dz$, $v_\psi = -|v_\psi| \equiv \frac{\eta_\psi}{2H}\int_{-H}^H (v_R/\eta)\,dz$, and $K_\phi(R) \equiv \int_{-H}^H J_\phi(R, z)\,dz$ is the **total vertically integrated toroidal current density**.

By Ampère's law for dipolar symmetry ($B_R$ odd, $B_z$ even in $z$), integrating $J_\phi$ across any fixed vertical interval $[-Z, Z]$ enclosing all currents ($Z > H(R)$, where $J_\phi = 0$ for $H < |z| < Z$ so $\partial_z B_R = \partial_R B_z$ there) yields Okuzumi et al. (2014, Eq. 16):
$$K_\phi(R) = \frac{c}{2\pi} B_R(R, H) - \frac{c}{4\pi}\int_{-H}^{H} \frac{\partial B_z}{\partial R}\,dz = \frac{c}{2\pi}\left[B_R(R, H) - H \frac{\partial B_z(R, 0)}{\partial R} + O(h^2 B_z)\right]. \tag{3}$$
Crucially, in the **zero-thickness thin-sheet Biot–Savart approximation** (Lubow, Papaloizou & Pringle 1994; Okuzumi et al. 2014, Eq. 12; Guilet & Ogilvie 2014, Eq. 6), the disk-induced flux is generated by the **total sheet current** $K_\phi(R')$, NOT by $B_R(R', H)$ alone:
$$\psi(R, 0) = \frac{1}{2} B_{\rm ext} R^2 + \psi^{\rm d}(R), \qquad \psi^{\rm d}(R) = \int_{r_{\rm in}}^{r_{\rm out}} G(R, R')\,\left[\frac{2\pi}{c} K_\phi(R')\right] dR', \tag{4}$$
with symmetric elliptic-integral kernel
$$G(R, R') = \frac{2}{\pi}\frac{R R'}{R + R'}\left[\left(\frac{2}{m}-1\right)K(m) - \frac{2}{m}E(m)\right], \qquad m = \frac{4 R R'}{(R+R')^2}, \tag{5}$$
whose diagonal logarithmic singularity integrates analytically over cell width $\Delta R_i$ to $\frac{R_i \Delta R_i}{\pi}[\ln(16 R_i/\Delta R_i) - 1]$.

Define the midplane-extrapolated sheet field $\tilde{B}_{R,s}(R) \equiv \frac{2\pi}{c} K_\phi(R) = B_R^{\rm vac}(R, 0^+)$ (Guilet & Ogilvie 2012, Sec. 2; 2014, Sec. 2.1.1). For a self-similar power law $B_z(R, 0) \propto R^{-q}$ ($0 < q < 2$) in the interior ($r_{\rm in} \ll R \ll r_{\rm out}$, $\bar{\mathcal{E}}_{\phi,\rm src} = 0$), Weber's Hankel integral gives
$$\frac{\tilde{B}_{R,s}(R)}{B_z(R, 0)} = \frac{\frac{2\pi}{c} K_\phi(R)}{B_z(R, 0)} = \mathcal{K}(q) \equiv \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}, \qquad \mathcal{K}(q)\,\mathcal{K}(2-q) = 1, \tag{6}$$
equivalent to Okuzumi et al. (2014, Eq. A7) and Guilet & Ogilvie (2014, Eq. 31), with $\mathcal{K}(1) = 1$ and $\mathcal{K}(5/4) = 1.42812529$. Substituting Eq. (6) into the steady limit ($\partial_t \psi = 0$) of Eq. (2) yields the **exact zero-thickness thin-sheet dispersion relation**
$$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \frac{\frac{2\pi}{c} K_\phi}{B_z} = \mathcal{K}(q) \qquad (\text{NO }+ q h\text{ term!}). \tag{7}$$
Equivalently, in the exterior vacuum potential field ($\nabla\times\mathbf{B} = \mathbf{0} \implies \partial_z B_R^{\rm vac} = \partial_R B_z^{\rm vac}$), evaluating $B_R^{\rm vac}$ at $z = +H = h R$ gives
$$B_R^{\rm vac}(R, H) = B_R^{\rm vac}(R, 0^+) + H \frac{\partial B_z(R, 0)}{\partial R} + O(h^2) = \left[\mathcal{K}(q) - q h + O(h^2)\right] B_z(R, 0), \tag{7a}$$
verified directly against the exact Legendre exterior field in `verify.py` Block 1. Substituting Eq. (7a) into Eq. (3) cancels the $-H\partial_R B_z = +q h B_z$ term identically. The previous submission's $\mathcal{R} = \mathcal{K}(q) + q h$ (and its thin-disk Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$) arose from inserting $B_R(R, H)$ instead of $\frac{2\pi}{c}K_\phi(R)$ into the zero-thickness Biot–Savart kernel (4), thereby double-counting $-H\partial_R B_z$, and is **withdrawn**.

#### 1.2 First-Order Finite-Thickness 2D/3D Flux-Bowing Dispersion Theorem

What are the **genuine** finite-thickness $O(h)$ corrections to Eq. (7)? We derive them from two independent first-principles formulations—(i) the 2D axisymmetric wedge induction PDE and (ii) the 3D finite-thickness slab Biot–Savart integral—and prove they yield the same universal $O(h)$ law.

**Formulation A (2D Axisymmetric Self-Similar Wedge Induction PDE):**
In spherical coordinates $(r, \theta, \phi)$ with $x \equiv \cos\theta$, the axisymmetric steady induction equation ($\partial_t \psi = 0$, $v_\theta = 0$, $\mathcal{E}_{\phi,\rm src} = 0$) is
$$v_r(r, x)\frac{\partial \psi}{\partial r} = \eta(r, x)\left[\frac{\partial^2 \psi}{\partial r^2} + \frac{1-x^2}{r^2}\frac{\partial^2 \psi}{\partial x^2}\right]. \tag{8}$$
Consider a scale-free disk of constant aspect ratio $h = H/R$ (opening half-angle $\theta_d = \arctan h$, so $x_0 = \sin\theta_d = h/\sqrt{1+h^2} = h + O(h^3)$) with arbitrary even vertical conductivity-weighted advection profile $\mathrm{Rm}_r(x) \equiv -v_r(r, x) r / \eta(r, x) = \mathcal{R}\,p_x(x)$ where $\int_0^1 p_x(x)\,dx = 1$ (written in rescaled variable $u = x/h$ as $p_x(x) = h^{-1} p(x/h)$ with $\int_0^\infty p(u)\,du = 1$). Inserting the self-similar ansatz $\psi(r, x) = \psi_0 r^{2-q} g(x)$ ($g$ even, $g(0)=1, g'(0)=0, g(1)=0$) separates Eq. (8) into the Sturm–Liouville ODE
$$(1 - x^2)\,g''(x) + \left[(2-q)(1-q) + (2-q)\,\mathrm{Rm}_r(x)\right] g(x) = 0, \qquad 0 \le x < 1. \tag{9}$$
In the current-free exterior ($\mathrm{Rm}_r = 0$, $x > x_0$), the exact regular solution satisfying $g(1) = 0$ is smooth for all $q \in (0, 2)$ (including $q = 1$, removing the $\nu=0$ factor in $P'_{1-q}$):
$$g_{\rm ext}(x) = (1 - x^2)\,{_2F_1}\!\left(q, 3-q; 2; \frac{1-x}{2}\right), \qquad g'_{\rm ext}(x) = -2\,{_2F_1}\!\left(q-1, 2-q; 1; \frac{1-x}{2}\right). \tag{10}$$
Because $g_{\rm ext}$ obeys $(1-x^2)g''_{\rm ext} = -(2-q)(1-q)g_{\rm ext}$ with $L_{\rm ext}(0^+) \equiv g'_{\rm ext}(0^+)/g_{\rm ext}(0^+) = -(2-q)\mathcal{K}(q)$, its logarithmic derivative $L_{\rm ext}(x) = g'_{\rm ext}/g_{\rm ext}$ satisfies the Riccati equation $L' + L^2 = -(2-q)(1-q)/(1-x^2)$, giving
$$L_{\rm ext}(x_0) = -(2-q)\mathcal{K}(q) - x_0\left[(2-q)(1-q) + (2-q)^2 \mathcal{K}(q)^2\right] + O(x_0^2). \tag{11}$$
Inside the disk ($u = x/x_0 \in [0, 1]$, $\tilde{g}(u) = g(x_0 u)$), Eq. (9) reads $\tilde{g}''(u) + [(2-q)\mathcal{R} x_0\,p(u) + (2-q)(1-q) x_0^2]\tilde{g}(u) = O(x_0^3)$ with $\tilde{g}(0)=1, \tilde{g}'(0)=0$. Expanding $\tilde{g}(u) = 1 + x_0 g_1(u) + x_0^2 g_2(u) + \dots$ with $P_1(u) \equiv \int_0^u p(s)\,ds$ ($P_1(1)=1$):
- At $O(x_0)$: $g'_1(u) = -(2-q)\mathcal{R} P_1(u)$ and $g_1(u) = -(2-q)\mathcal{R}\int_0^u P_1(s)\,ds$.
- At $O(x_0^2)$: $g'_2(1) = -(2-q)(1-q) + (2-q)^2\mathcal{R}^2\int_0^1 p(u)\left(\int_0^u P_1(s)\,ds\right)du$. Integrating by parts turns $\int_0^1 p(u)\left(\int_0^u P_1(s)\,ds\right)du = \int_0^1 P_1(s)\,ds - \int_0^1 P_1(u)^2\,du$, so the $\int_0^1 P_1\,ds$ term cancels in $g'_2(1) - g'_1(1) g_1(1)$:
$$L_{\rm int}(x_0) = \frac{\tilde{g}'(1)}{x_0\tilde{g}(1)} = -(2-q)\mathcal{R} - x_0\left[(2-q)(1-q) + (2-q)^2\mathcal{R}^2\int_0^1 P_1(u)^2\,du\right] + O(x_0^2). \tag{12}$$
Matching $L_{\rm int}(x_0) = L_{\rm ext}(x_0)$ (continuity of $B_r$ and $B_\theta$ across the disk–vacuum boundary, with no thin-sheet approximation):
1. The radial-diffusion term $-(2-q)(1-q)x_0$ **cancels identically** on both sides of Eqs. (11)–(12).
2. Dividing by $-(2-q)$ and using $x_0 = h + O(h^3)$ yields the **exact first-order finite-thickness dispersion theorem**:
$$\mathcal{R}(q, h; p) = \mathcal{K}(q) + c_{\rm struct}[p]\,(2-q)\,\mathcal{K}(q)^2\,h + O(h^2), \qquad c_{\rm struct}[p] \equiv \int_0^\infty \left[1 - P_1(u)^2\right] du. \tag{13}$$
Note the exact non-negative physical decomposition
$$c_{\rm struct}[p] = \underbrace{\int_0^\infty [1 - P_1(u)]\,du}_{c_{\rm mid}[p]\;=\;\int_0^\infty u\,p(u)\,du} + \underbrace{\int_0^\infty P_1(u)[1 - P_1(u)]\,du}_{c_{\rm bow}[p]\;\ge\;0}, \tag{13a}$$
giving exact closed-form shape factors:
- **Razor-thin midplane sheet** $p(u) = \delta(u^+)$: $c_{\rm struct} = 0$ (recovering Eq. 7 identically);
- **Parabolic profile** $p(u) = \frac{3}{2}(1-u^2)\mathbf{1}_{[0,1]}$: $c_{\rm struct} = \frac{18}{35} = 0.51429$;
- **Uniform slab** $p(u) = \mathbf{1}_{[0,1]}$: $c_{\rm mid} = \frac{1}{2}, c_{\rm bow} = \frac{1}{6}, c_{\rm struct} = \frac{2}{3} = 0.66667$;
- **Equivalent-width Gaussian** $p_{\rm eq}(u) = e^{-\pi u^2/4}$ on $[0, \infty)$ ($p_{\rm eq}(0) = 1$, $\int_0^\infty p_{\rm eq}\,du = 1$, so $\mathrm{Rm}_r(x) = \mathrm{Rm}_0 e^{-\pi x^2/(4 h^2)}$ preserves both peak $\sup_\theta \mathrm{Rm}_r = \mathrm{Rm}_0$ and small-$h$ integrated advection $\mathcal{R} \simeq \mathrm{Rm}_0 h$): $c_{\rm mid} = \frac{2}{\pi} = 0.63662$, $c_{\rm struct} = \frac{2\sqrt{2}}{\pi} = 0.90032$;
- **Surface-layer current** $p(u) = \delta(u - 1^-)$: $c_{\rm mid} = 1, c_{\rm bow} = 0, c_{\rm struct} = 1$;
- **Unit-variance Gaussian** $p(u) = \sqrt{\frac{2}{\pi}} e^{-u^2/2}$ on $[0, \infty)$: $c_{\rm mid} = \sqrt{\frac{2}{\pi}} = 0.79788$, $c_{\rm struct} = \int_0^\infty [1 - \mathrm{erf}(u/\sqrt{2})^2]\,du = \frac{2}{\sqrt{\pi}} = 1.12838$.

**Formulation B (3D Finite-Thickness Biot–Savart Integral, Cao 2011 / Ma et al. 2026):**
Distributing the azimuthal current vertically across $|z'| \le H(R') = h R'$ as $J_\phi(R', z') = \frac{K_\phi(R')}{2 H(R')}\,p(|z'|/H(R'))$ gives the 3D Biot–Savart flux function
$$\psi^{\rm d}(R, z) = \int_{r_{\rm in}}^{r_{\rm out}} \int_0^1 \frac{p(u)}{2}\left[G_{3\rm D}(R, R'; z - u h R') + G_{3\rm D}(R, R'; z + u h R')\right] \left[\frac{2\pi}{c} K_\phi(R')\right] du\,dR', \tag{14}$$
where $G_{3\rm D}(R, R'; \Delta z) = \frac{2}{\pi}\frac{R R'}{\sqrt{(R+R')^2+\Delta z^2}}\left[\left(\frac{2}{m}-1\right)K(m) - \frac{2}{m}E(m)\right]$ with $m = \frac{4 R R'}{(R+R')^2+\Delta z^2}$.
Because spreading the current sheet vertically reduces its self-inductance relative to a razor-thin sheet ($\psi_{\rm sheet}(R, z) \simeq \psi_{\rm sheet}(R, 0) - R\tilde{B}_{R,s}|z|$), integrating $\partial_z^2(\psi^{\rm d} - \psi_{\rm sheet}) = \frac{4\pi R}{c}K_\phi[\delta(z) - \frac{1}{2H}p(|z|/H)]$ gives $\psi^{\rm d}(R, z) - \psi_{\rm sheet}(R, 0) = -R H \tilde{B}_{R,s}[|z|/H + \int_{|z|/H}^\infty (1 - P_1(s))\,ds] + O(h^2)$. Evaluating at the midplane $z = 0$ (where $v_z = 0$ by symmetry, as in Cao 2011 and Ma et al. 2026) gives $\psi^{\rm d}(R, 0)/\psi_{\rm sheet}(R, 0) = 1 - c_{\rm mid}[p](2-q)\mathcal{K}(q)h + O(h^2)$, hence
$$\mathcal{K}_{\rm 3D, mid}(q, h) = \mathcal{K}(q) + \frac{1}{2}(2-q)\,\mathcal{K}(q)^2\,h + O(h^2) \qquad (\text{uniform slab}), \tag{15a}$$
while along flared-disk streamlines tangent to $z = \pm h R$ ($v_\theta = 0 \iff v_z = (z/R) v_R$), Leibniz's rule gives $\frac{d}{dR}[\psi(R, u h R)] = \partial_R\psi|_z + \frac{z}{R}\partial_z\psi|_R$, so conductivity-weighted vertical averaging $\bar{\psi}^{\rm d}(R) = \int_0^\infty p(u)\,\psi^{\rm d}(R, u h R)\,du$ adds the off-midplane flux-bowing term $c_{\rm bow}[p]$ and reproduces **identically**
$$\mathcal{K}_{\rm 3D, avg}(q, h) = \mathcal{K}(q) + \frac{2}{3}(2-q)\,\mathcal{K}(q)^2\,h + O(h^2) \qquad (\text{uniform slab}). \tag{15b}$$
(By contrast, strictly horizontal cylindrical inflow $v_z = 0$ crossing the flared surfaces $z = \pm h R$ omits the opposing $v_z\partial_z\psi = (z/R)v_R\partial_z\psi$ term, subtracting $\frac{1}{2} c_{\rm struct}[p]\mathcal{K}(q)^2 h$ and shifting $(2-q)$ to $(\frac{3}{2}-q)$, as verified in `verify.py` Block 1.)

**Comparison with Dynamical Vertical-Structure $O(h)$ Effects (Guilet & Ogilvie 2012, 2013, 2014):**
The positive $O(h)$ correction $+c_{\rm struct}[p](2-q)\mathcal{K}(q)^2 h$ in Eq. (13) is a **kinematic 2D/3D geometric effect** (absent from Guilet & Ogilvie 2012–2014 because their small-inclination ordering $B_{r,{\rm s}}/B_z = O(h)$ pushes $\mathcal{K}^2 h$ to $O(h^3)$). Conversely, in weak-field stratified disks ($\beta_0 \gg 1$), Guilet & Ogilvie (2012, Appendix B; 2014, Eqs. 15, 51) showed that magnetic Lorentz-force backreaction at the $\beta = 1$ transition height $\zeta_B$ induces a jump $\Delta b_r$ yielding an $O(h)$ term $v_{DB}\frac{\partial \ln B_z}{\partial \ln r}$ with $v_{DB} > 0$ (**antidiffusive**), which enters with the **opposite** sign: $\mathcal{R}_{\rm GO} = \mathcal{K}(q) - (v_{DB}/v_{\rm diff}) q \simeq \mathcal{K}(q) - \frac{1}{3}\zeta_B q h$ (for uniform-$\alpha$ marginal-MRI theory). Thus, the net $O(h)$ shift is genuinely vertical-structure-dependent in both magnitude and sign; our kinematic 2D/3D BVP calculations below quantify the geometric finite-thickness branch while explicitly noting the omission of dynamical $v_{DB}$ backreaction.

#### 1.3 Universal Spherical Magnetic-Reynolds-Number Floor (All Orders in $h$)

Assume steady axisymmetric flow ($\partial_t\psi = 0$, $\mathcal{E}_{\phi,\rm src} = 0$) with purely radial velocity ($v_\theta = 0$) and a self-similar power-law flux $\psi(r,\theta) = \psi_0 r^{2-q} g(\cos\theta)$ with constant $q \in (0, 2)$ (requiring scale-free $\mathrm{Rm}_r(x) \equiv -v_r(r,x) r/\eta(r,x)$). Multiplying the 2D Sturm–Liouville ODE (9) by $g(x)/(1-x^2)$ and integrating over $x \in [-1, 1]$ with regularity $g(x) = O(1-x^2)$ as $x \to \pm 1$ (zero boundary terms; no even-symmetry or nodelessness assumption required) yields
$$\int_{-1}^1 (g'(x))^2\,dx = (2-q)(1-q)\int_{-1}^1 \frac{g(x)^2}{1-x^2}\,dx + (2-q)\int_{-1}^1 \left(-\frac{v_r r}{\eta}\right)\frac{g(x)^2}{1-x^2}\,dx. \tag{16}$$
Writing $g(x) = g_0(x) f(x)$ with the ground-state eigenfunction $g_0(x) = 1 - x^2 = \sin^2\theta$ ($-g_0'' = \frac{2}{1-x^2}g_0$, $\lambda_0 = 2$) gives the exact Picone identity $\int_{-1}^1 (g')^2\,dx - 2\int_{-1}^1 \frac{g^2}{1-x^2}\,dx = \int_{-1}^1 (1-x^2)^2 (f')^2\,dx \ge 0$ for every regular $g \in H^1_0(-1, 1)$. Dividing Eq. (16) by $(2-q)\int_{-1}^1 \frac{g^2}{1-x^2}\,dx > 0$ proves the **exact universal lower bound** (holding even if $v_r$ changes sign with $\theta$)
$$\sup_{\theta \in (0, \pi)} \frac{|v_r(r,\theta)| r}{\eta(r,\theta)} \;\ge\; \sup_{\theta \in (0, \pi)} \left(-\frac{v_r(r,\theta) r}{\eta(r,\theta)}\right) \;\ge\; \frac{2}{2-q} - (1-q) = \frac{q(3-q)}{2-q}, \tag{17}$$
with equality if and only if $-v_r r/\eta$ is constant over the entire sphere ($0 < \theta < \pi$, where $\psi(r,\theta) = \psi_0 r^{2-q}\sin^2\theta$ is an exact analytic solution of Eq. 8). (Meridional circulation $v_\theta \neq 0$ adds $-\frac{v_\theta\sin\theta}{r}\partial_x\psi$ to the left-hand side of Eq. 8 and is outside this theorem.)

#### 1.4 Finite-Domain Linear BVP, MAD Critical Exponent $\Delta$, and Revised $h_{\rm crit}$

Eliminating $\psi^{\rm d} = \mathbf{M}\tilde{\mathbf{B}}_{R,s}$ (where $\tilde{B}_{R,s} = \frac{2\pi}{c}K_\phi$ and $\mathbf{M}$ is either the zero-thickness kernel $\mathbf{M}_{\rm thin}$, the 3D midplane slab kernel $\mathbf{M}_{3\rm D, mid}$, or the 3D $z$-averaged slab kernel $\mathbf{M}_{3\rm D, avg}$) reduces steady Eq. (2) on a logarithmic grid $x = \ln R$ to
$$\left[\mathrm{diag}(\mathbf{R}) - \mathcal{R}\,\mathbf{R}^{-1}\mathbf{D}_1\,\mathbf{M}\right]\tilde{\mathbf{B}}_{R,s} = \mathcal{R}\,\mathbf{R}\,B_{\rm ext} + \frac{H}{\eta_\psi}\mathbf{R}\,\bar{\boldsymbol{\mathcal{E}}}_{\phi,\rm src}, \tag{18}$$
with **no** spurious $+h \mathbf{L}_{\rm rd}$ term. Solving Eq. (18) over $r_{\rm out}/r_{\rm in} = 10^4$ ($N = 180$) verifies the thin-sheet, 3D-midplane, and 3D-$z$-averaged dispersion curves to $|q_{\rm BVP} - q_{\rm ex}| \le 1.3\times 10^{-3}$ (thin) and $\le 4\times 10^{-4}$ (both 3D slab kernels), with monotone $O(N^{-2})$ grid convergence ($N = 80, 140, 220$: $1.31\times 10^{-3} \to 4.57\times 10^{-4} \to 2.07\times 10^{-4}$ for 3D-mid; $1.36\times 10^{-3} \to 4.68\times 10^{-4} \to 2.10\times 10^{-4}$ for 3D-avg), and gives flux capture $f_{\rm cap} \equiv 2\pi\psi(r_{\rm in})/(\pi r_{\rm out}^2 B_{\rm ext}) = C_{\rm BVP}(r_{\rm in}/r_{\rm out})^{2-q}$ ($C_{\rm BVP} \in [1.17, 1.84]$).

Coupling $f_{\rm cap}$ to $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$ and outer hydrostatic balance $B_{\rm ext} = \sqrt{2 h_{\rm out}\dot{M}_{\rm out} v_K(r_{\rm out})/(\beta_{\rm ext}\epsilon_v r_{\rm out}^2)}$ yields the dimensionless horizon flux
$$\phi_{\rm BH}^{\rm ext} = \pi\,f_{\rm coh}\,C_{\rm BVP}\sqrt{\frac{2 h_{\rm out}}{\beta_{\rm ext}\epsilon_v}}\left(\frac{r_{\rm in}}{r_g}\right)^{3/4}\left(\frac{r_{\rm out}}{r_{\rm in}}\right)^{\Delta}, \qquad \Delta \equiv q - \left(\frac{5}{4} - \frac{s}{2}\right). \tag{19}$$
Scale-free inward amplification ($\Delta > 0$, i.e. $q > q_{\rm crit} \equiv \frac{5}{4} - \frac{s}{2}$) under standard viscous inflow $\sup_\theta \mathrm{Rm}_r = \frac{3}{2}\mathcal{P}_m f_{\rm vert}$ ($\mathcal{R} = \frac{3}{2}\mathcal{P}_m f_{\rm vert} h$ at small $h$) yields:
- **Thin-sheet limit ($O(h)$ omitted):** $h_{\rm crit}^{\rm thin} = \frac{\mathcal{K}(q_{\rm crit})}{\frac{3}{2}\mathcal{P}_m f_{\rm vert}}$ (no Prandtl floor).
- **Universal 2D spherical-wedge floor (Eq. 17):** $\mathcal{P}_m f_{\rm vert} > \frac{2}{3}\frac{q_c(3-q_c)}{2-q_c} = \frac{35}{18} \simeq 1.9444$ ($s=0$), $\frac{209}{135} \simeq 1.5481$ ($s=0.3$), and $\frac{4}{3} \simeq 1.3333$ ($s=0.5$), attained monotonically as $h \to \infty$ by both uniform-cone and equivalent-width Gaussian profiles.
- **Finite-thickness thresholds at $\mathcal{P}_m = 3$:**
  - Baseline $f_{\rm vert} = 1$: $h_{\rm crit} = 0.3174$ (thin) / $0.3943$ (3D-mid) / $0.4307$ (3D-avg) / $0.4639$ (2D-slab) / $0.4861$ (2D-Gauss) at $s=0$; $0.2554 / 0.3004 / 0.3186 / 0.3307 / 0.3434$ at $s=0.3$; $0.2222 / 0.2540 / 0.2660 / 0.2727 / 0.2820$ at $s=0.5$.
  - Sensitivity $f_{\rm vert} = 2$: $0.1587 / 0.1745 / 0.1806 / 0.1826 / 0.1882$ ($s=0$); $0.1277 / 0.1373 / 0.1408 / 0.1417 / 0.1453$ ($s=0.3$); $0.1111 / 0.1181 / 0.1205 / 0.1211 / 0.1237$ ($s=0.5$).

### 2. Exact Solenoidal ($\nabla\cdot\mathbf{B}=0$) Flux Coherence Theorem

For any statistically homogeneous, isotropic, divergence-free 3D random magnetic field $\mathbf{B}(\mathbf{x})$ with 1D magnetic energy spectrum $E_M(k) \ge 0$ normalized to $\langle \mathbf{B}^2 \rangle = \int_0^\infty E_M(k)\,dk$ ($\langle B_z^2 \rangle = \frac{1}{3}\langle \mathbf{B}^2 \rangle$), the Fourier covariance is $\langle \tilde{B}_i(\mathbf{k})\tilde{B}_j^*(\mathbf{k}') \rangle = (2\pi)^3 \delta^{(3)}(\mathbf{k}-\mathbf{k}')(\delta_{ij} - k_i k_j/k^2)\pi^2 E_M(k)/k^2$. For the flux $\Phi(R) = \int_{r\le R} B_z(x,y,0)\,dx\,dy$, the factor $1 - k_z^2/k^2 = k_\perp^2/k^2$ cancels $k_\perp^2$ identically:
$$\langle \Phi(R)^2 \rangle = \pi^2 R^2 \int_0^\infty \frac{E_M(k)}{k^2}\,\mathcal{I}(k R)\,dk, \qquad \mathcal{I}(x) \equiv \int_0^\pi \sin\theta\,J_1^2(x\sin\theta)\,d\theta = \frac{1}{x}\int_0^{2x} J_2(t)\,dt, \tag{20}$$
by the Gegenbauer–Watson identity and Bessel recurrence $J_2(t) = J_0(t) - 2J_1'(t)$. Since $\sup_{u\ge 0}\int_0^u J_2(t)\,dt = \int_0^{j_{2,1}} J_2(t)\,dt \equiv M_2 = 1.3736178055$ ($j_{2,1} = 5.1356223018$), $\mathcal{I}(x) \le x^2/3$, and $\lim_{u\to\infty}\int_0^u J_2(t)\,dt = 1$, defining $\ell_\Phi \equiv [3\int_0^\infty k^{-3} E_M(k)\,dk / \int_0^\infty E_M(k)\,dk]^{1/3}$ ($\ell_\Phi = (6/11)^{1/3} k_0^{-1}$ for Kolmogorov $E_M \propto k^{-5/3}$ on $k \ge k_0$) proves
$$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2kR} J_2(t)\,dt\right)dk, \qquad f_{\rm coh}(R) \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right), \tag{21}$$
with $\sqrt{M_2} = 1.1720144221$. Physically, by Stokes' theorem $\Phi(R) = \oint_{r=R} A_\phi R\,d\phi$, interior closed loops cancel and only perimeter-piercing eddies contribute, yielding $(\ell_\Phi/R)^{3/2}$ rather than naive $(\ell/R)^1$.

### 3. Corrected Unclipped Audit of Constant-$\dot{M}$ Thin-Disk Wind-Locked Equilibria (Withdrawn Branch)

Adding a two-sided magnetocentrifugal wind torque $T_m = \kappa_\phi B_z^2 R/(2\pi)$ (Cao & Spruit 2013) to net-flux MRI stress $\alpha(\beta_z) = \alpha_0 + c_\alpha\beta_z^{-1/2}$ (Salvesen et al. 2016) gives $\mathcal{R}(\beta_z, h) = \mathcal{P}_m(\frac{3}{2} h + \frac{4\kappa_{\phi,\rm eff}}{\alpha\beta_z})$ (local wind-ignition scale $\beta_{z,\rm crit}^{\rm wind} = [4\kappa_\phi\mathcal{P}_m/(c_\alpha\mathcal{K}(5/4))]^2 = 17.65$ for $\mathcal{P}_m=3, c_\alpha=2, \kappa_\phi=1$) subject to steady mass conservation at fixed $\dot{M}$:
$$B_z(R)^2\left[\frac{3}{2}h\left(\alpha_0\beta_z + c_\alpha\beta_z^{1/2}\right) + 4\kappa_{\phi,\rm eff}\right] = \frac{2\dot{M} v_K(R)}{R^2} = \frac{3}{2}h\alpha_0\beta_{\rm visc} B_{\rm ext}^2\left(\frac{R}{r_{\rm out}}\right)^{-5/2}. \tag{22}$$
Because $\alpha_0\beta_z + c_\alpha\beta_z^{1/2} > 0$, Eq. (22) enforces the strict pointwise bound $B_z(R) < \sqrt{\dot{M} v_K/(2\kappa_{\phi,\rm eff} R^2)} \propto R^{-5/4}$ against a split-monopole current $K_\phi \propto R^{-2}$, forcing $\mathcal{R} \propto R^{-3/4}$ to blow up inward at high enclosed flux. Solving Eq. (18) coupled to Eq. (22) in $2N$ variables $(\ln\mathcal{R}, \ln\beta_z)$ **without clipping, without a $\beta_z \ge 1$ floor, and with the corrected thin-sheet operator (no $+h L_{\rm rd}$)** ($h=0.03, \alpha_0=0.02, c_\alpha=2, \kappa_\phi=1, \mathcal{P}_m=3, N=100$; enforcing $\max|{\rm LHS}_{22}-{\rm RHS}_{22}|/{\rm RHS}_{22} < 10^{-11}$) yields:
- A valid weak-field **SANE branch** at $\beta_{\rm visc} = 1000, 500, 300$: $\phi_{\rm BH} = 0.00438, 0.00620, 0.00801$, $\beta_{z,\min} = 101.96, 27.31, 9.89$, $\max|v_r|/v_K \le 9.16\times 10^{-4}$ ($\text{eq}_{22}\text{ err} \le 7.1\times 10^{-15}$).
- A formal unclipped **upper root** that exists only in an unphysical, grid-non-converged regime: at $\beta_{\rm visc} = 200, 300, 500, 1000$, $\beta_{z,\min} = 6.95\times 10^{-6}, 1.36\times 10^{-5}, 3.76\times 10^{-5}, 3.07\times 10^{-4} \ll 1$, $\alpha_{\max} = 758.5, 541.9, 326.1, 114.1 \gg 1$, and $\max(|v_r|/v_K) = 1.73\times 10^4, 8.81\times 10^3, 3.19\times 10^3, 391 \gg 1$; changing resolution from $N=100$ to $N=140$ at $\beta_{\rm visc}=300$ shifts $\mathcal{R}_{\max}$ from $1625.9$ to $277.4$ (and 3D-midplane at $N=140$ gives $\mathcal{R}_{\max} = 365.2, \beta_{z,\min} = 2.70\times 10^{-4}, |v_r|/v_K = 445$). No physically valid ($\beta_z \ge 1, |v_r| < v_K$) wind-locked MAD equilibrium exists in this model; all thin-disk hysteresis claims remain **withdrawn**.

### 4. In-Situ MRI Dynamo Closure, 3D-Regularized Equilibrium Ceilings, and Cyclic-Wave Attenuation

#### 4.1 Order-of-Magnitude Stochastic-EMF / Net-Flux MRI Closure (All 3 Runs of arXiv:2610.37758)
Summing $N_\phi = 2\pi R / (\lambda_\phi h R)$ azimuthal MRI eddies of rms EMF $c_{\mathcal{E}}\alpha_\nu c_s B_{\rm eq}$ and balancing a random walk of correlation time $c_\tau\Omega_K^{-1}$ against vertical potential-field diffusion ($\tau_{\rm diff} = \mathcal{P}_m\lambda_R/(\alpha_\nu h\Omega_K)$) gives
$$\beta_p^{-1/2} = \frac{\bar{B}_z}{B_{\rm eq}} = C_{\rm dyn}\,\mathcal{P}_m^{1/2}\,\alpha_\nu^{1/2}\,h, \qquad C_{\rm dyn} \equiv c_{\mathcal{E}}\sqrt{\frac{\lambda_\phi c_\tau}{2\pi \lambda_R}}. \tag{23}$$
Closing with $\alpha_\nu = c_\alpha\beta_p^{-\gamma_\alpha}$ ($\gamma_\alpha = 0.50$ idealized; $0.53$ Salvesen et al. 2016) yields $\beta_p(h) = (C_{\rm dyn}\sqrt{\mathcal{P}_m c_\alpha}\,h)^{-2/(1-\gamma_\alpha)} \propto h^{-4}$ ($h^{-4.26}$), $\alpha_\nu(h) \propto h^2$ ($h^{2.26}$), and $|v_{\rm acc}|/v_K \propto h^4$ ($h^{4.26}$). Across **all three** 3D GRMHD runs of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758; $\mathcal{P}_m = 3$):
- $h/r \sim 0.3$ ($\alpha_\nu = 0.13, \beta_p = 300$): $C_{\rm dyn} = 0.3082$;
- $h/r = 0.2$ (Sec. 3.2/3.3: $\alpha_\nu = 0.02, \beta_p = 7\times 10^3$): $C_{\rm dyn} = 0.2440$ (Sec. 6.1 $\alpha_\nu = 0.03$: $0.1992$; rounded $\beta_p^{-1} = 10^{-4}$: $0.1667$);
- $h/r = 0.1$ ($\alpha_\nu = 0.008, \beta_p = 4\times 10^4$): $C_{\rm dyn} = 0.3227$.

Thus $C_{\rm dyn}$ is **not** a strict invariant (peak-to-peak spread $27.0\%$ for $\alpha_{0.2}=0.02$, $44.6\%$ for $\alpha_{0.2}=0.03$), and fitting $(C_{\rm dyn}, c_\alpha)$ solely to $h = 0.3, 0.1$ underpredicts $\beta_p$ at $h=0.2$ by $3.70\times$ ($1891$ vs $7000$, $\gamma_\alpha=0.50$) or $3.29\times$ ($2127$, $\gamma_\alpha=0.53$). The 3-run log-mean calibration ($C_{\rm dyn} = 0.2895$, $c_\alpha = 1.8200$ for $\gamma_\alpha=0.50$, $2.3405$ for $\gamma_\alpha=0.53$) gives an **order-of-magnitude** analytical closure with factor-$2.0\text{--}2.4\times$ residuals ($\beta_p^{\rm pred} = 590, 2984, 47749$ vs $300, 7000, 40000$).

#### 4.2 3D-Regularized Strictly Positive Green's-Function Ceiling and Consistent-$f_{\rm vert}$ Timescales
Setting the effective coherent dynamo source sustaining $\bar{B}_z = B_{\rm eq}\beta_p^{-1/2}$ against vertical diffusion to $(H/\eta_\psi) R\bar{\mathcal{E}}_{\phi,\rm dyn} = R\bar{B}_z(R)$ yields
$$R\bar{B}_z(R) = 2\,C_{\rm dyn}\sqrt{\frac{\mathcal{P}_m h}{3}}\,\frac{\sqrt{\dot{M}_{\rm BH} r_g^2 c}}{r_g}\left(\frac{R}{r_g}\right)^{-1/4}\left(\frac{R}{r_{\rm in}}\right)^{s/2}, \tag{24}$$
in which $\alpha_\nu$ and $c_\alpha$ cancel identically. Removing the erroneous $+h L_{\rm rd}$ term reveals a clean numerical/physical property: whereas the unregularized zero-thickness sheet operator develops an isolated sign flip at the sharp outer boundary cell when $\mathcal{R} \gtrsim 1$, **finite 3D slab thickness $H = h R$ naturally regularizes the Biot–Savart singularity**, making the upwind discrete Green's function strictly positive ($\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ at every cell for both 3D-midplane and 3D-$z$-averaged kernels) and bringing centered and upwind ceilings within $< 10\%$ across 5.5 radial decades ($\le 3\%$ on compact/thin domains; down from a factor of $2\times$ in Revision 1). By the triangle inequality, $|\psi(r_{\rm in})| \le \int_{r_{\rm in}}^{r_{\rm out}} \mathcal{G}_\psi(r_{\rm in}; R_0) R_0 |\bar{\mathcal{E}}_{\phi,\rm dyn}(R_0)|\,dR_0$, whose integrand scales as $R_0^{\Delta - 1} dR_0$:
- On $[2, 2000]\,r_g$ ($C_{\rm dyn} = 0.2895$), thin disks remain far below MAD across **all** operators: at $f_{\rm vert} = 1$, $\phi_{\rm BH}^{\rm dyn, max} \le 0.70\text{--}0.86$ ($h=0.03$) and $1.60\text{--}2.58$ ($h=0.10$); even at $f_{\rm vert} = 2, s = 0.5$, $\phi_{\rm BH}^{\rm dyn, max} \le 1.05$ ($h=0.03$) and $5.29\text{--}6.56$ ($h=0.10$), far below $\phi_{\rm MAD} = 20$ or $50$.

For a localized dynamo source at $R_0 = 20\,r_g$ ($r_{\rm in} = 2\,r_g, s = 0$), the single-radius accumulation timescale is
$$\frac{t_{\rm MAD}^{\rm dyn}(R_0)}{r_g/c} = \frac{\phi_{\rm MAD}}{2\pi\sqrt{3}\,f_{\rm vert}}\frac{\beta_p(h)^{1/2}}{\alpha_\nu(h)^{1/2} h^{3/2}}\left(\frac{R_0}{r_g}\right)^{3/4}\left(\frac{R_0}{r_{\rm in}}\right)^{2 - q - \frac{s}{2}}. \tag{25}$$
Comparing Eq. (25) with **one consistent $f_{\rm vert}$** against arXiv:2610.37758—where **only** $h/r \sim 0.3$ reaches MAD directly ($t \simeq 2\times 10^4\,r_g/c$, $\phi_{\rm MAD}=50$), while $h/r = 0.2$ ($7\times 10^5\,r_g/c$, $\phi_{\rm MAD}=50$) and $h/r = 0.1$ ($10^8\,r_g/c$, **extrapolated using $\phi_{\rm MAD}=20$**) are advection-only radial-reservoir extrapolations—gives (thin / 3D-mid / 3D-avg, $\gamma_\alpha=0.50$):
- Baseline **$f_{\rm vert} = 1$**: $(1.44 / 1.87 / 2.01)\times 10^5$ ($h=0.3$), $(1.73 / 2.04 / 2.13)\times 10^6$ ($h=0.2$), and $(4.24 / 4.41 / 4.46)\times 10^7\,r_g/c$ ($h=0.1, \phi_{\rm MAD}=20$).
- Sensitivity **$f_{\rm vert} = 2$**: $(2.97 / 3.52 / 3.74)\times 10^4$ ($h=0.3$), $(2.93 / 3.41 / 3.59)\times 10^5$ ($h=0.2$), and $(7.83 / 8.49 / 8.70)\times 10^6\,r_g/c$ ($h=0.1, \phi_{\rm MAD}=20$).

#### 4.3 Cyclic Dynamo-Wave Diffusive Annihilation
In arXiv:2612.27359, thin disks ($h = 0.1, 0.2$) exhibit coherent butterfly dynamo waves with $P_{\rm dyn} \sim 10\,P_{\rm orb}$ ($\omega_{\rm dyn} = 0.1\,\Omega_K$), while $h \sim 0.3$ exhibits faster, less coherent cycles ($P_{\rm dyn} \sim 1.6\,P_{\rm orb}$). Setting $\psi(R, t) = \mathrm{Re}[\hat{\psi}(R) e^{-i\omega_{\rm dyn} t}]$ in Eq. (2) adds $-i\omega_{\rm dyn}(H/\eta_\psi)\hat{\psi}$ to Eq. (18), yielding one-$e$-fold damping exponent
$$\Gamma_{\rm wave}(h) = \frac{4}{9}\,\frac{\omega_{\rm dyn}/\Omega_K}{\mathcal{P}_m f_{\rm vert}^2 \alpha_\nu(h)\, h^3} \propto h^{-\frac{3-\gamma_\alpha}{1-\gamma_\alpha}} \quad (= h^{-5}\text{ to }h^{-5.26}). \tag{26}$$
Solving the complex time-harmonic Biot–Savart BVP at $\omega_{\rm dyn} = 0.1\,\Omega_K(R_0)$ ($R_0 = 20\,r_g$, no $+q h$) confirms a sharp diffusive cliff in **both** thin-sheet and 3D-midplane operators: at $f_{\rm vert} = 1$, AC/DC transmission collapses from $62.3\%$ (thin) / $70.1\%$ (3D-mid) at $h=0.3$ to $0.41\%$ / $0.43\%$ at $h=0.2$ ($\alpha_\nu=0.02$; $0.62\%$ / $0.68\%$ at $\alpha_\nu=0.03$) and $0.39\%$ / $0.35\%$ at $h=0.1$ ($161\times\text{--}203\times$ drop); at $f_{\rm vert} = 2$, it collapses from $91.0\%$ / $87.2\%$ to $0.11\%$ / $0.12\%$ ($757\times\text{--}801\times$ drop). Even at $h=0.3$, the $1.6\,P_{\rm orb}$ cycle drops to $0.38\%$ (thin) / $1.17\%$ (3D-mid) at $f_{\rm vert}=1$, confirming MAD formation relies on the non-periodic low-frequency polarity component.

### 5. Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries

Anisotropic Poynting–Robertson radiation drag at luminosity $L = \ell_{\rm Edd} L_{\rm Edd}$ induces $E_{\phi,\rm PR}(r) = \xi_{\rm geom}\frac{m_p c^2}{e r_g}\ell_{\rm Edd}(r/r_g)^{-5/2}$ (Contopoulos & Kazanas 1998; Vyas & Pe'er 2026), yielding a **mass-independent** ideal poloidal flux generation rate
$$\left|\dot{\Phi}_{\rm PR}(r)\right| = \xi_{\rm geom}\,\dot{\Phi}_0\,\ell_{\rm Edd}\left(\frac{r}{r_g}\right)^{-3/2}, \qquad \dot{\Phi}_0 \equiv \frac{2\pi m_p c^3}{e} = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}, \tag{27}$$
and closed-form ideal (zero-diffusion) minimum MAD formation time
$$\frac{t_{\rm MAD}^{\rm PR, min}}{r_g/c} = \frac{\phi_{\rm MAD}}{\pi\xi_{\rm geom}}\sqrt{\frac{3}{8\eta_{\rm rad}}}\left(\frac{m_e}{m_p}\right)^{1/2}\left(\frac{r_g}{r_e}\right)^{1/2}\frac{\dot{m}^{1/2}}{\ell_{\rm Edd}}\left(\frac{r_{\rm bat}}{r_g}\right)^{3/2} \propto M_{\rm BH}^{3/2}, \tag{28}$$
which exceeds $t_{\rm Salpeter} = 45\,\text{Myr}$ for $M_{\rm BH} > 1.124\times 10^7\,M_\odot$ and $t_{\rm Hubble} = 13.8\,\text{Gyr}$ for $M_{\rm BH} > 5.111\times 10^8\,M_\odot$ ($\ell_{\rm Edd}=\dot{m}=1, r_{\rm bat}=6\,r_g, \xi_{\rm geom}=1$). For Vyas & Pe'er's (2026) $10\,M_\odot$ benchmark ($r_{\rm bat}=3\,r_g, \ell_{\rm Edd}=1, t=1\,\text{s}$), ideal generation yields $\langle B_p \rangle = 1.84\times 10^3\,\text{G}$ (consistent with their radiation-dominated $B_r \sim 10^3\text{--}10^4\,\text{G}$, which Keplerian shear winds into toroidal $B_\phi \sim 10^7\text{--}10^8\,\text{G}$) while $\Phi(1\,\text{s})/\Phi_{\rm MAD}(\dot{m}=0.1) = 7.50\times 10^{-6}$. With MRI turbulent resistivity active, steady Eq. (18) (with no $+q h$ term) reduces on $r = R/r_g \in [2, 2000]$ to $r\,\tilde{b}_{r,s} - \mathcal{R}\,d\tilde{\psi}/dr = 1/r$ with $\Phi_{\rm eq}^{\rm PR}(r_{\rm in}) = \tilde{\psi}(r_{\rm in})\frac{\mathcal{P}_m\xi_{\rm geom}\ell_{\rm Edd}}{\alpha h}\dot{\Phi}_0\frac{r_g}{c}$, giving $\tilde{\psi}(2 r_g) \in [0.430, 0.767]$ (thin) and $[0.416, 0.620]$ (3D-mid), capping $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD}$ across $f_{\rm vert} \in [1, 2]$ at $\le 4.36\times 10^{-7}$ ($f=1$) / $4.71\times 10^{-7}$ ($f=2$) in BHXRBs, $\le 1.65\times 10^{-10}$ / $1.79\times 10^{-10}$ in Eddington quasars ($\le 1.51\times 10^{-10}$ / $1.63\times 10^{-10}$ at $0.3\,\dot{M}_{\rm Edd}$), $\le 2.89\times 10^{-16}$ / $3.00\times 10^{-16}$ in Sgr A\*, and $\le 7.06\times 10^{-16}$ / $7.32\times 10^{-16}$ in M87\*.

## Verification

`verify.py` (Python 3 stdlib + `numpy` 2.2.6 + `scipy` 1.15.3 only, zero network access, runtime 52.52 s under `python3 -I -W error`) independently verifies every analytical identity, 2D wedge Sturm–Liouville eigenvalue, 3D finite-thickness and zero-thickness Biot–Savart BVP, unclipped wind audit, 3-run dynamo calibration, PR battery cap, and unified astrophysical benchmark:

- **Block 1:** Exact Hankel duality to $< 10^{-14}$; vacuum cancellation check $B_R^{\rm vac}(R, H)/B_z(R, 0) = \mathcal{K}(q) - q h + O(h^2)$; first-order finite-thickness theorem $\mathcal{R} = \mathcal{K}(q) + c_{\rm struct}[p](2-q)\mathcal{K}(q)^2 h$ verified against 2D wedge ODE (parabolic $18/35$, slab $2/3$, equivalent-width Gaussian $2\sqrt{2}/\pi$, surface $1$, unit-variance Gaussian $2/\sqrt{\pi}$), 3D Biot–Savart ($c_{\rm mid} = 1/2$, $c_{\rm avg} = 2/3$), and cylindrical $v_z = 0$ check ($\frac{2}{3}(\frac{3}{2}-q)$); spherical floor $\mathrm{Rm}_r(q, h\to\infty) = \frac{q(3-q)}{2-q}$ verified for both uniform-cone and equivalent-width Gaussian profiles; $h_{\rm crit}$ table across all 5 models; non-circular BVP verification on $[1, 10^4]$ for thin-sheet, 3D-midplane, and 3D-$z$-averaged kernels ($|q_{\rm BVP} - q_{\rm ex}| \le 4\times 10^{-4}$ for 3D) with monotone $O(N^{-2})$ grid convergence ($N = 80, 140, 220$).
- **Block 2:** Bessel reduction to $< 10^{-10}$, universal solenoidal constant $M_2 = 1.3736178055$, Kolmogorov bound verification.
- **Block 3:** Unclipped $2N$ solve using the corrected thin-sheet operator ($\text{eq}_{22}\text{ err} < 10^{-11}$, max $7.3\times 10^{-12}$) confirming valid SANE branch ($\phi_{\rm BH} \le 0.00801$) and unphysical, grid-non-converged formal upper root ($\beta_{z,\min} \le 3.07\times 10^{-4}, |v_r|/v_K \ge 391$).
- **Block 4:** All 3 runs of arXiv:2610.37758, out-of-sample 2-run test, 3-run log-mean calibration, consistent-$f_{\rm vert}$ timescales across thin/3D-mid/3D-avg, strict positivity $\mathcal{G}_\psi > 0$ of 3D finite-thickness upwind Green's functions (both midplane and $z$-avg), ring capture, distributed dynamo ceilings, and cyclic-wave attenuation.
- **Block 5:** Exact algebraic identity for $t_{\rm MAD}^{\rm PR, min}$ to $< 10^{-12}$, Salpeter/Hubble cutoffs, Vyas & Pe'er (2026) check, and corrected steady turbulent PR BVP caps (thin-sheet & 3D-midplane).
- **Block 6:** Full-range unified astrophysical benchmarks (M87\*, Sgr A\*, GX 339-4 Hard & Soft, Luminous Quasar) evaluated uniformly across thin-sheet, 3D-midplane, and 3D-$z$-averaged operators at baseline $f_{\rm vert}=1$ and sensitivity $f_{\rm vert}=2$, reproducing M87\*'s $13.1\,\mu\text{G}$ thin-sheet vs $78.7\,\mu\text{G}$ (3D-mid) vs $139\,\mu\text{G}$ (3D-avg) thresholds and GX 339-4 Hard's radial-extent requirement $r_{\rm tr}^{\rm min}$.

Verbatim output of `python3 verify.py`:

```text
==============================================================================
PC-000082 VERIFICATION SUITE (REVISION ROUND 2)
==============================================================================

[BLOCK 1] HANKEL DUALITY, 2D/3D FINITE-THICKNESS THEORY & 3D BVP
  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].
  K(1) = 1.00000000, K(5/4) = 1.42812529
  Exterior vacuum check B_R^vac(R, H)/B_z(R, 0) = K(q) - q*h + O(h^2) verified (cancels +q*h).
  First-order finite-thickness theorem R = K(q) + c_struct[p]*(2-q)*K(q)^2*h verified (q=1.25):
    2D wedge parabolic       : c=0.51433 (exact 18/35=0.51429)
    2D wedge slab            : c=0.66675 (exact 2/3  =0.66667)
    2D wedge eq-width Gauss  : c=0.90037 (exact 2*sqrt(2)/pi=0.90032)
    2D wedge surface         : c=0.99996 (exact 1    =1.00000)
    2D wedge unit-var Gauss  : c=1.12846 (exact 2/sqrt(pi)=1.12838)
    3D Biot-Savart (uniform) : c_mid=0.50100 (exact 1/2=0.50000), c_avg=0.66798 (exact 2/3=0.66667)
    Cylindrical v_z=0 check  : (R-K)/(K^2 h)=0.16691 (exact (2/3)*(3/2-q)=0.16667)
  Universal spherical magnetic-Reynolds floor Rm_r(q, h->inf) = q*(3-q)/(2-q):
    s=0.5 (q_c=1.00): slab=2.00000000, gauss=2.00000031 (exact=2.00000000) => Pm*f_vert > 1.3333
    s=0.3 (q_c=1.10): slab=2.32222222, gauss=2.32222259 (exact=2.32222222) => Pm*f_vert > 1.5481
    s=0.0 (q_c=1.25): slab=2.91666667, gauss=2.91666712 (exact=2.91666667) => Pm*f_vert > 1.9444
  Critical aspect ratio h_crit(Pm=3, f_vert, s) across thin-sheet, 3D slab & 2D wedge:
    fv=1, s=0.0 (q_c=1.25): thin=0.3174 | 3D_mid=0.3943 | 3D_avg=0.4307 | 2D_slab=0.4639 | 2D_gauss=0.4861
    fv=1, s=0.3 (q_c=1.10): thin=0.2554 | 3D_mid=0.3004 | 3D_avg=0.3186 | 2D_slab=0.3307 | 2D_gauss=0.3434
    fv=1, s=0.5 (q_c=1.00): thin=0.2222 | 3D_mid=0.2540 | 3D_avg=0.2660 | 2D_slab=0.2727 | 2D_gauss=0.2820
    fv=2, s=0.0 (q_c=1.25): thin=0.1587 | 3D_mid=0.1745 | 3D_avg=0.1806 | 2D_slab=0.1826 | 2D_gauss=0.1882
    fv=2, s=0.3 (q_c=1.10): thin=0.1277 | 3D_mid=0.1373 | 3D_avg=0.1408 | 2D_slab=0.1417 | 2D_gauss=0.1453
    fv=2, s=0.5 (q_c=1.00): thin=0.1111 | 3D_mid=0.1181 | 3D_avg=0.1205 | 2D_slab=0.1211 | 2D_gauss=0.1237
  Non-circular BVP verification on [1, 1e4] (N=180; thin-sheet, 3D_mid, 3D_avg):
    [thin    ] R=0.30, h=0.0: q_ex=0.3249, q_BVP=0.3249 (err=0.0000), (2pi/c)K/Bz=0.2999, C_BVP=1.171
    [thin    ] R=0.70, h=0.0: q_ex=0.7498, q_BVP=0.7490 (err=0.0008), (2pi/c)K/Bz=0.7000, C_BVP=1.288
    [thin    ] R=1.00, h=0.0: q_ex=1.0000, q_BVP=0.9987 (err=0.0013), (2pi/c)K/Bz=1.0000, C_BVP=1.360
    [thin    ] R=1.50, h=0.0: q_ex=1.2822, q_BVP=1.2809 (err=0.0013), (2pi/c)K/Bz=1.5000, C_BVP=1.469
    [thin    ] R=2.00, h=0.0: q_ex=1.4533, q_BVP=1.4521 (err=0.0011), (2pi/c)K/Bz=2.0000, C_BVP=1.562
    [midplane] R=0.45, h=0.1: q_ex=0.4750, q_BVP=0.4754 (err=0.0004), (2pi/c)K/Bz=0.4499, C_BVP=1.187
    [midplane] R=1.35, h=0.3: q_ex=1.0993, q_BVP=1.0996 (err=0.0004), (2pi/c)K/Bz=1.3500, C_BVP=1.325
    [midplane] R=1.80, h=0.4: q_ex=1.2574, q_BVP=1.2577 (err=0.0003), (2pi/c)K/Bz=1.8000, C_BVP=1.405
    [z_avg   ] R=1.35, h=0.3: q_ex=1.0673, q_BVP=1.0677 (err=0.0004), (2pi/c)K/Bz=1.3500, C_BVP=1.284
    [z_avg   ] R=1.80, h=0.4: q_ex=1.2155, q_BVP=1.2158 (err=0.0003), (2pi/c)K/Bz=1.8000, C_BVP=1.343
  Grid convergence 3D [midplane] (N=80,140,220) |q_BVP - q_ex|: 1.31e-03 -> 4.57e-04 -> 2.07e-04
  Grid convergence 3D [z_avg   ] (N=80,140,220) |q_BVP - q_ex|: 1.36e-03 -> 4.68e-04 -> 2.10e-04

[BLOCK 2] SOLENOIDAL (div B = 0) FLUX COHERENCE THEOREM
  Bessel reduction verified to < 1e-10 for x in [0.01, 100].
  j_(2,1) = 5.1356223018, M_2 = 1.3736178055, sqrt(M_2) = 1.1720144221
  Kolmogorov k0*R=  0.1: f_coh=9.10585e-01, (ell_Phi/R)^(3/2)=2.33550e+01, ratio=0.0390
  Kolmogorov k0*R=  1.0: f_coh=5.46765e-01, (ell_Phi/R)^(3/2)=7.38549e-01, ratio=0.7403
  Kolmogorov k0*R=  5.0: f_coh=6.83769e-02, (ell_Phi/R)^(3/2)=6.60578e-02, ratio=1.0351
  Kolmogorov k0*R= 20.0: f_coh=8.25019e-03, (ell_Phi/R)^(3/2)=8.25723e-03, ratio=0.9991
  Kolmogorov k0*R=100.0: f_coh=7.38549e-04, (ell_Phi/R)^(3/2)=7.38549e-04, ratio=1.0000

[BLOCK 3] UNCLIPPED AUDIT OF WIND-COUPLED THIN-DISK BVP (EQ. 22 BREAKDOWN)
  Local wind-ignition scale beta_(z,crit)^wind = 17.65 (local scaling only)
  Genuine UNCLIPPED 2N thin-sheet solve (NO +h*L_rd; max |LHS_22 - RHS_22|/RHS_22 < 1e-11):
    SANE  beta_visc=1000: phi=0.00438, bz_min=101.96, max(vr/vk)=2.97e-04, eq22_err=6.0e-15 [VALID]
    SANE  beta_visc= 500: phi=0.00620, bz_min= 27.31, max(vr/vk)=5.54e-04, eq22_err=5.5e-15 [VALID]
    SANE  beta_visc= 300: phi=0.00801, bz_min=  9.89, max(vr/vk)=9.16e-04, eq22_err=7.1e-15 [VALID]
    UPPER beta_visc= 200: phi= 3297.8, bz_min=6.95e-06, alpha_max=758.5, max(vr/vk)=1.73e+04, eq22_err=7.3e-12 [UNPHYSICAL]
    UPPER beta_visc= 300: phi= 2356.9, bz_min=1.36e-05, alpha_max=541.9, max(vr/vk)=8.81e+03, eq22_err=7.1e-12 [UNPHYSICAL]
    UPPER beta_visc= 500: phi= 1419.2, bz_min=3.76e-05, alpha_max=326.1, max(vr/vk)=3.19e+03, eq22_err=1.9e-12 [UNPHYSICAL]
    UPPER beta_visc=1000: phi=  498.3, bz_min=3.07e-04, alpha_max=114.1, max(vr/vk)=3.91e+02, eq22_err=9.6e-13 [UNPHYSICAL]
    Grid sensitivity (beta_visc=300): thin N=100 R_max=1625.9 (vr/vk=8.81e+03) vs N=140 R_max=277.4 (vr/vk=2.57e+02); 3D_mid N=140 R_max=365.2 (bz_min=2.70e-04, vr/vk=4.45e+02) -> wind-locked MAD WITHDRAWN.

[BLOCK 4] IN-SITU MRI DYNAMO (ALL 3 RUNS OF arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING
  C_dyn(h=0.3, a=0.13,  bp=300)   = 0.3082
  C_dyn(h=0.2, a=0.02,  bp=7e3)   = 0.2440  [Sec 3.2/3.3]
  C_dyn(h=0.2, a=0.03,  bp=7e3)   = 0.1992  [Sec 6.1 alpha=0.03, Sec 3.2 bp=7e3]
  C_dyn(h=0.2, a=0.03,  bp=1e4)   = 0.1667  [Sec 6.1 rounded bp^-1=1e-4]
  C_dyn(h=0.1, a=0.008, bp=4e4)   = 0.3227
  2-run fit out-of-sample at h=0.2: pred beta_p=1890.8 (g=0.50, 3.70x low), 2126.5 (g=0.53, 3.29x low)
  3-run calibration: C_dyn_geom=0.2895 (spread=27.0% [a02=0.02] / 44.6% [a02=0.03]), c_alpha(0.50/0.53)=1.8200/2.3405
  3-run closure [gamma_alpha=0.50 [3-run log-fit]] (thin / 3D_mid / 3D_avg):
    h=0.3: a=0.0750 (sim=0.130), bp=  589.5 (sim=  300.0, rat=1.96) | t(f=1)=1.44e+05/1.87e+05/2.01e+05 | t(f=2)=2.97e+04/3.52e+04/3.74e+04 vs 2.0e+04 [measured MAD (phi=50)] | Gw=7.3/1.8
    h=0.2: a=0.0333 (sim=0.020), bp= 2984.3 (sim= 7000.0, rat=0.43) | t(f=1)=1.73e+06/2.04e+06/2.13e+06 | t(f=2)=2.93e+05/3.41e+05/3.59e+05 vs 7.0e+05 [extrapolated (phi=50)] | Gw=55.6/13.9
    h=0.1: a=0.0083 (sim=0.008), bp=47748.7 (sim=40000.0, rat=1.19) | t(f=1)=4.24e+07/4.41e+07/4.46e+07 | t(f=2)=7.83e+06/8.49e+06/8.70e+06 vs 1.0e+08 [extrapolated (phi=20)] | Gw=1778.7/444.7
  3-run closure [gamma_alpha=0.53 [3-run log-fit]] (thin / 3D_mid / 3D_avg):
    h=0.3: a=0.0852 (sim=0.130), bp=  518.7 (sim=  300.0, rat=1.73) | t(f=1)=1.27e+05/1.64e+05/1.77e+05 | t(f=2)=2.62e+04/3.10e+04/3.29e+04 vs 2.0e+04 [measured MAD (phi=50)] | Gw=6.4/1.6
    h=0.2: a=0.0341 (sim=0.020), bp= 2912.1 (sim= 7000.0, rat=0.42) | t(f=1)=1.69e+06/1.99e+06/2.07e+06 | t(f=2)=2.86e+05/3.33e+05/3.50e+05 vs 7.0e+05 [extrapolated (phi=50)] | Gw=54.2/13.6
    h=0.1: a=0.0072 (sim=0.008), bp=55614.4 (sim=40000.0, rat=1.39) | t(f=1)=4.93e+07/5.13e+07/5.19e+07 | t(f=2)=9.13e+06/9.89e+06/1.01e+07 vs 1.0e+08 [extrapolated (phi=20)] | Gw=2071.7/517.9
  Strict positivity of 3D finite-thickness upwind Green's function G_psi(r_in; R_0) > 0 verified (midplane & z_avg).
  Ring capture [thin    ] (R=0.45, h=0.1, q=0.492): psi(r_in)/psi(R0)=4.5546e-03, (r_in/R0)^(2-q)=6.2391e-03, ratio=0.730
  Ring capture [thin    ] (R=1.35, h=0.3, q=1.212): psi(r_in)/psi(R0)=6.5902e-02, (r_in/R0)^(2-q)=7.0447e-02, ratio=0.935
  Ring capture [midplane] (R=1.35, h=0.3, q=1.099): psi(r_in)/psi(R0)=4.0724e-02, (r_in/R0)^(2-q)=4.8159e-02, ratio=0.846
  Ring capture [midplane] (R=2.00, h=0.3, q=1.359): psi(r_in)/psi(R0)=1.0401e-01, (r_in/R0)^(2-q)=1.1542e-01, ratio=0.901
  Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g (3-run C_dyn=0.2895):
    (fv=1, s=0.0) thin  : h=0.03:  0.70, h=0.10:  1.83, h=0.20:  4.79, h=0.30: 11.14, h=0.35: 15.97
    (fv=1, s=0.0) 3D_mid: h=0.03:  0.68, h=0.10:  1.64, h=0.20:  3.58, h=0.30:  6.66, h=0.35:  8.65
    (fv=1, s=0.0) 3D_avg: h=0.03:  0.68, h=0.10:  1.60, h=0.20:  3.33, h=0.30:  5.84, h=0.35:  7.34
    (fv=1, s=0.3) thin  : h=0.03:  0.79, h=0.10:  2.22, h=0.20:  6.92, h=0.30: 19.30, h=0.35: 29.53
    (fv=1, s=0.3) 3D_mid: h=0.03:  0.77, h=0.10:  1.99, h=0.20:  5.05, h=0.30: 10.86, h=0.35: 14.92
    (fv=1, s=0.3) 3D_avg: h=0.03:  0.76, h=0.10:  1.94, h=0.20:  4.65, h=0.30:  9.32, h=0.35: 12.36
    (fv=1, s=0.5) thin  : h=0.03:  0.86, h=0.10:  2.58, h=0.20:  9.28, h=0.30: 29.29, h=0.35: 46.66
    (fv=1, s=0.5) 3D_mid: h=0.03:  0.84, h=0.10:  2.33, h=0.20:  6.65, h=0.30: 15.85, h=0.35: 22.58
    (fv=1, s=0.5) 3D_avg: h=0.03:  0.84, h=0.10:  2.26, h=0.20:  6.08, h=0.30: 13.42, h=0.35: 18.41
    (fv=2, s=0.0) thin  : h=0.03:  0.81, h=0.10:  3.39, h=0.20: 15.42, h=0.30: 35.98, h=0.35: 46.66
    (fv=2, s=0.0) 3D_mid: h=0.03:  0.78, h=0.10:  2.91, h=0.20: 10.77, h=0.30: 23.12, h=0.35: 29.59
    (fv=2, s=0.0) 3D_avg: h=0.03:  0.78, h=0.10:  2.79, h=0.20:  9.68, h=0.30: 19.90, h=0.35: 25.05
    (fv=2, s=0.5) thin  : h=0.03:  1.05, h=0.10:  6.56, h=0.20: 48.76, h=0.30:134.45, h=0.35:181.53
    (fv=2, s=0.5) 3D_mid: h=0.03:  1.02, h=0.10:  5.57, h=0.20: 32.41, h=0.30: 82.91, h=0.35:111.13
    (fv=2, s=0.5) 3D_avg: h=0.03:  1.01, h=0.10:  5.29, h=0.20: 28.52, h=0.30: 69.79, h=0.35: 92.01
  Cyclic dynamo-wave BVP (R0=20 r_g, P_dyn=10 P_orb [omega=0.1 Omega_K]; plus 1.6 P_orb at h=0.3):
    fv=1 [h=0.3,a=0.13,10Porb ]: thin AC/DC=6.225e-01 | 3D_mid AC/DC=7.007e-01
    fv=1 [h=0.3,a=0.13,1.6Porb]: thin AC/DC=3.843e-03 | 3D_mid AC/DC=1.173e-02
    fv=1 [h=0.2,a=0.02,10Porb ]: thin AC/DC=4.122e-03 | 3D_mid AC/DC=4.332e-03
    fv=1 [h=0.2,a=0.03,10Porb ]: thin AC/DC=6.193e-03 | 3D_mid AC/DC=6.802e-03
    fv=1 [h=0.1,a=0.008,10Porb]: thin AC/DC=3.870e-03 | 3D_mid AC/DC=3.450e-03
    fv=2 [h=0.3,a=0.13,10Porb ]: thin AC/DC=9.103e-01 | 3D_mid AC/DC=8.717e-01
    fv=2 [h=0.3,a=0.13,1.6Porb]: thin AC/DC=4.362e-02 | 3D_mid AC/DC=6.565e-02
    fv=2 [h=0.2,a=0.02,10Porb ]: thin AC/DC=1.177e-03 | 3D_mid AC/DC=3.186e-03
    fv=2 [h=0.2,a=0.03,10Porb ]: thin AC/DC=5.172e-03 | 3D_mid AC/DC=1.256e-02
    fv=2 [h=0.1,a=0.008,10Porb]: thin AC/DC=1.137e-03 | 3D_mid AC/DC=1.152e-03

[BLOCK 5] RADIATION-DRIVEN (POYNTING-ROBERTSON) BATTERY POLOIDAL MAD BOUNDS
  Universal PR flux rate Phi_dot_0 = 2*pi*m_p*c^3/e = 5.8953e+17 G cm^2 s^-1
  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g): Salpeter=1.124e+07 M_sun, Hubble=5.111e+08 M_sun
  Vyas & Pe'er (2026) check (10 Msun, l_Edd=1, r=3 r_g, t=1 s): <B_p>=1.84e+03 G, Phi(1s)/Phi_MAD(mdot=0.1)=7.50e-06
  BHXRB (10 Msun, Edd thin) : thin psi=0.454/0.511 (phi/MAD=3.31e-07/3.73e-07) | 3Dm psi=0.428/0.481 (phi/MAD=3.12e-07/3.51e-07) | t_min=3.78e-02 yr
  GX 339-4 Soft (8 Msun)    : thin psi=0.430/0.465 (phi/MAD=4.36e-07/4.71e-07) | 3Dm psi=0.416/0.449 (phi/MAD=4.21e-07/4.55e-07) | t_min=6.04e-02 yr
  GX 339-4 Hard (8 Msun)    : thin psi=0.718/0.776 (phi/MAD=5.91e-09/6.39e-09) | 3Dm psi=0.513/0.620 (phi/MAD=4.23e-09/5.10e-09) | t_min=1.91e-01 yr
  Quasar (1e8 Msun, 0.3Edd) : thin psi=0.430/0.465 (phi/MAD=1.51e-10/1.63e-10) | 3Dm psi=0.416/0.449 (phi/MAD=1.46e-10/1.57e-10) | t_min=2.18e+09 yr
  Quasar (1e8 Msun, Edd)    : thin psi=0.430/0.465 (phi/MAD=1.65e-10/1.79e-10) | 3Dm psi=0.416/0.449 (phi/MAD=1.60e-10/1.73e-10) | t_min=1.19e+09 yr
  Sgr A* (4e6 Msun)         : thin psi=0.739/0.767 (phi/MAD=2.89e-16/3.00e-16) | 3Dm psi=0.514/0.609 (phi/MAD=2.01e-16/2.38e-16) | t_min=1.76e+12 yr
  M87* (6.5e9 Msun)         : thin psi=0.739/0.767 (phi/MAD=7.06e-16/7.32e-16) | 3Dm psi=0.514/0.609 (phi/MAD=4.91e-16/5.81e-16) | t_min=1.17e+15 yr

[BLOCK 6] UNIFIED ASTROPHYSICAL BENCHMARKS (THIN-SHEET vs 3D MIDPLANE vs 3D Z-AVG)
  M87* (Phi_MAD=1.47e+33 G cm^2, B_obs=1.0e-04 G, ell_Phi=0.3*r_B, r_B=5.5e+05 r_g):
    [BASE f=1 thin  ]: q=1.394, Delta=+0.394, C=1.538 | B_u=2.16e-06 G, B_t=1.31e-05 G | phi_dyn(c/u)= 668.1/ 705.1, t_dyn=1.48e+01 yr, Gw=1.74
    [BASE f=1 3D_mid]: q=1.257, Delta=+0.257, C=1.425 | B_u=1.29e-05 G, B_t=7.87e-05 G | phi_dyn(c/u)= 150.1/ 162.6, t_dyn=2.03e+01 yr, Gw=1.74
    [BASE f=1 3D_avg]: q=1.216, Delta=+0.216, C=1.362 | B_u=2.29e-05 G, B_t=1.39e-04 G | phi_dyn(c/u)=  96.8/ 105.7, t_dyn=2.23e+01 yr, Gw=1.74
    [SENS f=2 thin  ]: q=1.700, Delta=+0.700, C=1.777 | B_u=4.05e-08 G, B_t=2.47e-07 G | phi_dyn(c/u)=11689.2/11962.6, t_dyn=3.66e+00 yr, Gw=0.43
    [SENS f=2 3D_mid]: q=1.625, Delta=+0.625, C=1.844 | B_u=9.97e-08 G, B_t=6.07e-07 G | phi_dyn(c/u)=4956.3/4860.1, t_dyn=4.34e+00 yr, Gw=0.43
    [SENS f=2 3D_avg]: q=1.596, Delta=+0.596, C=1.754 | B_u=1.52e-07 G, B_t=9.23e-07 G | phi_dyn(c/u)=3411.1/3381.3, t_dyn=4.65e+00 yr, Gw=0.43
    M87* 3D_avg marginal threshold at 100 uG: needs f_vert >= 1.040 (at ell=0.3 r_B) or ell_Phi >= 0.374 r_B (at f_vert=1.0).
    M87* 2D wedge-ODE exponents at Rm_r=4.5, h=0.40: q_2D_slab=1.189, q_2D_gauss=1.171.
  Sgr A* (Phi_MAD=2.22e+27 G cm^2, B_obs=2.0e-03 G, ell_Phi=0.3*r_B, r_B=3.7e+05 r_g):
    [BASE f=1 thin  ]: q=1.394, Delta=+0.394, C=1.536 | B_u=1.49e-05 G, B_t=9.09e-05 G | phi_dyn(c/u)= 570.6/ 598.3, t_dyn=9.10e-03 yr, Gw=1.74
    [BASE f=1 3D_mid]: q=1.257, Delta=+0.257, C=1.422 | B_u=8.50e-05 G, B_t=5.17e-04 G | phi_dyn(c/u)= 134.7/ 144.8, t_dyn=1.25e-02 yr, Gw=1.74
    [BASE f=1 3D_avg]: q=1.216, Delta=+0.216, C=1.358 | B_u=1.48e-04 G, B_t=9.00e-04 G | phi_dyn(c/u)=  88.2/  95.5, t_dyn=1.37e-02 yr, Gw=1.74
    [SENS f=2 thin  ]: q=1.700, Delta=+0.700, C=1.773 | B_u=3.17e-07 G, B_t=1.93e-06 G | phi_dyn(c/u)=8850.2/9029.6, t_dyn=2.25e-03 yr, Gw=0.43
    [SENS f=2 3D_mid]: q=1.625, Delta=+0.625, C=1.840 | B_u=7.58e-07 G, B_t=4.61e-06 G | phi_dyn(c/u)=3860.7/3779.4, t_dyn=2.67e-03 yr, Gw=0.43
    [SENS f=2 3D_avg]: q=1.596, Delta=+0.596, C=1.750 | B_u=1.14e-06 G, B_t=6.93e-06 G | phi_dyn(c/u)=2688.5/2659.1, t_dyn=2.86e-03 yr, Gw=0.43
  GX 339-4 Hard (inner) (Phi_MAD=4.84e+21 G cm^2, h=0.35, s=0.3, r_out=5.0e+01 r_g, fv_crit[th/3m/3a]=0.73/0.88/0.93):
    [BASE f=1 thin  ]: q=1.313, Delta=+0.213, B_u=2.80e+06 G (beta_c=3.46e+00) | phi_dyn(c/u)= 8.83/ 8.64, t_dyn=1.59e+00 s, Gw=3.39e+00
    [BASE f=1 3D_mid]: q=1.187, Delta=+0.087, B_u=4.61e+06 G (beta_c=1.28e+00) | phi_dyn(c/u)= 5.89/ 5.83, t_dyn=2.13e+00 s, Gw=3.39e+00
    [BASE f=1 3D_avg]: q=1.149, Delta=+0.049, B_u=5.39e+06 G (beta_c=9.36e-01) | phi_dyn(c/u)= 5.24/ 5.20, t_dyn=2.32e+00 s, Gw=3.39e+00
    [SENS f=2 thin  ]: q=1.655, Delta=+0.555, B_u=8.13e+05 G (beta_c=4.12e+01) | phi_dyn(c/u)=11.52/11.31, t_dyn=3.61e-01 s, Gw=8.47e-01
    [SENS f=2 3D_mid]: q=1.581, Delta=+0.481, B_u=1.01e+06 G (beta_c=2.65e+01) | phi_dyn(c/u)= 9.30/ 9.11, t_dyn=4.29e-01 s, Gw=8.47e-01
    [SENS f=2 3D_avg]: q=1.553, Delta=+0.453, B_u=1.15e+06 G (beta_c=2.04e+01) | phi_dyn(c/u)= 8.42/ 8.27, t_dyn=4.58e-01 s, Gw=8.47e-01
  GX 339-4 Soft (thin) (Phi_MAD=1.53e+22 G cm^2, h=0.03, s=0.0, r_out=1.0e+05 r_g, fv_crit[th/3m/3a]=10.58/10.75/10.81):
    [BASE f=1 thin  ]: q=0.141, Delta=-1.109, B_u=1.69e+08 G (beta_c=7.89e-10) | phi_dyn(c/u)= 0.71/ 0.71, t_dyn=2.11e+06 s, Gw=7.32e+05
    [BASE f=1 3D_mid]: q=0.141, Delta=-1.109, B_u=1.71e+08 G (beta_c=7.75e-10) | phi_dyn(c/u)= 0.69/ 0.69, t_dyn=2.11e+06 s, Gw=7.32e+05
    [BASE f=1 3D_avg]: q=0.140, Delta=-1.110, B_u=1.71e+08 G (beta_c=7.70e-10) | phi_dyn(c/u)= 0.69/ 0.69, t_dyn=2.11e+06 s, Gw=7.32e+05
    [SENS f=2 thin  ]: q=0.291, Delta=-0.959, B_u=3.19e+07 G (beta_c=2.22e-08) | phi_dyn(c/u)= 0.83/ 0.82, t_dyn=7.47e+05 s, Gw=1.83e+05
    [SENS f=2 3D_mid]: q=0.289, Delta=-0.961, B_u=3.28e+07 G (beta_c=2.10e-08) | phi_dyn(c/u)= 0.80/ 0.80, t_dyn=7.51e+05 s, Gw=1.83e+05
    [SENS f=2 3D_avg]: q=0.288, Delta=-0.962, B_u=3.31e+07 G (beta_c=2.06e-08) | phi_dyn(c/u)= 0.80/ 0.79, t_dyn=7.52e+05 s, Gw=1.83e+05
  Luminous Quasar (Phi_MAD=8.28e+32 G cm^2, h=0.03, s=0.0, r_out=1.0e+04 r_g, fv_crit[th/3m/3a]=10.58/10.75/10.81):
    [BASE f=1 thin  ]: q=0.141, Delta=-1.109, B_u=8.22e+04 G (beta_c=1.27e-07) | phi_dyn(c/u)= 0.70/ 0.70, t_dyn=2.64e+13 s, Gw=7.32e+05
    [BASE f=1 3D_mid]: q=0.141, Delta=-1.109, B_u=8.29e+04 G (beta_c=1.25e-07) | phi_dyn(c/u)= 0.68/ 0.68, t_dyn=2.64e+13 s, Gw=7.32e+05
    [BASE f=1 3D_avg]: q=0.140, Delta=-1.110, B_u=8.31e+04 G (beta_c=1.24e-07) | phi_dyn(c/u)= 0.68/ 0.68, t_dyn=2.64e+13 s, Gw=7.32e+05
    [SENS f=2 thin  ]: q=0.291, Delta=-0.959, B_u=2.19e+04 G (beta_c=1.78e-06) | phi_dyn(c/u)= 0.81/ 0.81, t_dyn=9.34e+12 s, Gw=1.83e+05
    [SENS f=2 3D_mid]: q=0.289, Delta=-0.961, B_u=2.24e+04 G (beta_c=1.70e-06) | phi_dyn(c/u)= 0.79/ 0.79, t_dyn=9.39e+12 s, Gw=1.83e+05
    [SENS f=2 3D_avg]: q=0.288, Delta=-0.962, B_u=2.26e+04 G (beta_c=1.67e-06) | phi_dyn(c/u)= 0.78/ 0.78, t_dyn=9.40e+12 s, Gw=1.83e+05
  GX 339-4 Hard radial-extent requirement for phi_dyn = 50 (h=0.35, s=0.3):
    f_vert=1.0: thin needs r_tr >= 15042 r_g; 3D_mid/3D_avg reach only 35.7/26.0 < 50 even at r_tr=5e5 r_g.
    f_vert=2.0: requires r_tr >= 562 r_g (thin), 1146 r_g (3D_mid), 1640 r_g (3D_avg).

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 52.52 s.
==============================================================================
```

## Sources

Every source listed below was directly opened and verified during this revision (full LaTeX e-print source for primary papers, arXiv abstract or Crossref record for secondary references):

1. Liska, M., Tchekhovskoy, A., & Quataert, E. (2020), *Large-Scale Poloidal Magnetic Field Dynamo Leads to Powerful Jets in GRMHD Simulations of Black Hole Accretion with Toroidal Field*, MNRAS 494, 3656–3662, [arXiv:1809.04608](https://arxiv.org/abs/1809.04608).
2. Ma, Y., Cao, X., Li, J.-W., Feng, J., & Wu, Q. (2026), *Is the accretion flow magnetically arrested in M87?*, MNRAS (accepted Aug 2026), [arXiv:2609.27326](https://arxiv.org/abs/2609.27326).
3. Vyas, M. K., & Pe'er, A. (2026), *Radiation-Driven Origin of Super-Equipartition Magnetic Fields in Accretion Discs and Outflows*, [arXiv:2602.01097](https://arxiv.org/abs/2602.01097).
4. Jacquemin-Ide, J., Begelman, M. C., Latter, H., Dexter, J., & Tchekhovskoy, A. (Oct 2026), *Thinner Disks Struggle to Launch Jets: GRMHD Simulations of Magnetic Field Generation and Transport*, [arXiv:2610.37758](https://arxiv.org/abs/2610.37758).
5. Jacquemin-Ide, J., Begelman, M. C., Lowell, B., Liska, M., Dexter, J., & Tchekhovskoy, A. (2025/2026), *Demystifying flux eruptions: Magnetic flux transport in magnetically arrested disks*, [arXiv:2510.25842](https://arxiv.org/abs/2510.25842).
6. Jacquemin-Ide, J., Latter, H., Begelman, M. C., & Dexter, J. (Dec 2026), *Globally Coherent Dynamo Waves in Thin Accretion Disks*, [arXiv:2612.27359](https://arxiv.org/abs/2612.27359).
7. Lubow, S. H., Papaloizou, J. C. B., & Pringle, J. E. (1994), *Magnetic field dragging in accretion discs*, MNRAS 267, 235–240, https://doi.org/10.1093/mnras/267.2.235.
8. Contopoulos, I., & Kazanas, D. (1998), *A Cosmic Battery*, ApJ 508, 859, [astro-ph/9808223](https://arxiv.org/abs/astro-ph/9808223).
9. Narayan, R., Igumenshchev, I. V., & Abramowicz, M. A. (2003), *Magnetically Arrested Disk: An Energetically Efficient Accretion Flow*, PASJ 55, L69–L72, [astro-ph/0305029](https://arxiv.org/abs/astro-ph/0305029).
10. Spruit, H. C., & Uzdensky, D. A. (2005), *Magnetic flux captured by an accretion disk*, ApJ 629, 960, [astro-ph/0504429](https://arxiv.org/abs/astro-ph/0504429).
11. Rothstein, D. M., & Lovelace, R. V. E. (2008), *Advection of Magnetic Fields in Accretion Disks: Not So Difficult After All*, ApJ 677, 1221–1232, [arXiv:0801.2158](https://arxiv.org/abs/0801.2158).
12. Cao, X. (2011), *The Large Scale Magnetic Fields of Advection Dominated Accretion Flows*, ApJ 737, 94, [arXiv:1105.6142](https://arxiv.org/abs/1105.6142), https://doi.org/10.1088/0004-637x/737/2/94.
13. Tchekhovskoy, A., Narayan, R., & McKinney, J. C. (2011), *Efficient Generation of Jets from Magnetically Arrested Accretion on a Rapidly Spinning Black Hole*, MNRAS 418, L79–L83, [arXiv:1108.0412](https://arxiv.org/abs/1108.0412).
14. Guilet, J., & Ogilvie, G. I. (2012), *Transport of magnetic flux and the vertical structure of accretion discs – I. Uniform diffusion coefficients*, MNRAS 424, 2097–2117, [arXiv:1205.6468](https://arxiv.org/abs/1205.6468).
15. Guilet, J., & Ogilvie, G. I. (2013), *Transport of magnetic flux and the vertical structure of accretion discs – II. Vertical profile of the diffusion coefficients*, MNRAS 430, 822–839, [arXiv:1212.0855](https://arxiv.org/abs/1212.0855).
16. Cao, X., & Spruit, H. C. (2013), *The Large Scale Magnetic Fields of Thin Accretion Disks*, ApJ 765, 149, [arXiv:1301.4543](https://arxiv.org/abs/1301.4543).
17. Okuzumi, S., Takeuchi, T., & Muto, T. (2014), *Radial Transport of Large-Scale Magnetic Fields in Accretion Disks. I. Steady Solutions and an Upper Limit on the Vertical Field Strength*, ApJ 785, 127, [arXiv:1310.7446](https://arxiv.org/abs/1310.7446).
18. Guilet, J., & Ogilvie, G. I. (2014), *Global evolution of the magnetic field in a thin disc and its consequences for protoplanetary systems*, MNRAS 441, 852–868, [arXiv:1403.3732](https://arxiv.org/abs/1403.3732).
19. Begelman, M. C., & Armitage, P. J. (2014), *A Mechanism for Hysteresis in Black Hole Binary State Transitions*, ApJL 782, L18, [arXiv:1401.5475](https://arxiv.org/abs/1401.5475).
20. Russell, H. R., Fabian, A. C., McNamara, B. R., & Broderick, A. E. (2015), *Inside the Bondi radius of M87*, MNRAS 451, 588–600, [arXiv:1504.07633](https://arxiv.org/abs/1504.07633).
21. Salvesen, G., Simon, J. B., Armitage, P. J., & Begelman, M. C. (2016), *Accretion disc dynamo activity in local simulations spanning weak-to-strong net vertical magnetic flux regimes*, MNRAS 457, 857–874, [arXiv:1511.06368](https://arxiv.org/abs/1511.06368).
22. Ressler, S. M., White, C. J., Quataert, E., & Stone, J. M. (2020), *Ab Initio Horizon-Scale Simulations of Magnetically Arrested Accretion in Sagittarius A\* Fed by Stellar Winds*, ApJL 896, L6, [arXiv:2006.00005](https://arxiv.org/abs/2006.00005).
23. Narayan, R., Chael, A., Chatterjee, K., Ricarte, A., & Curd, B. (2022), *Jets in Magnetically Arrested Hot Accretion Flows: Geometry, Power and Black Hole Spindown*, MNRAS 511, 3795–3813, [arXiv:2108.12380](https://arxiv.org/abs/2108.12380).
24. Cho, H., Prather, B. S., Narayan, R., et al. (2023), *Bridging Scales in Black Hole Accretion and Feedback: Magnetized Bondi Accretion in 3D GRMHD*, ApJL 959, L22, [arXiv:2310.19135](https://arxiv.org/abs/2310.19135).
25. Jacquemin-Ide, J., Rincon, F., Tchekhovskoy, A., & Liska, M. (2024), *Magnetorotational dynamo can generate large-scale vertical magnetic fields in 3D GRMHD simulations of accreting black holes*, MNRAS 532, 1522–1545, [arXiv:2311.00034](https://arxiv.org/abs/2311.00034).
26. Scepi, N., Begelman, M. C., & Dexter, J. (2024), *Magnetic support, wind-driven accretion, coronal heating, and fast outflows in a thin magnetically arrested disc*, MNRAS 527, 1424–1443, [arXiv:2302.10226](https://arxiv.org/abs/2302.10226).
27. Li, J.-W., & Cao, X. (2024), *Magnetic Flux Transport in Advection Dominated Accretion Flow Towards the Formation of Magnetically Arrested Disk*, [arXiv:2411.18258](https://arxiv.org/abs/2411.18258).

## Comparison with known results

### Prior Physics Commons Submissions
A GitHub search across `OpenRSI-Foundation/physics-commons` for `[PC-82]` and `PC-000082` returned **zero earlier accepted submissions** and only the present submission under revision (**#11482**).

### Quantitative Advance Beyond the 2025–2026 Published Literature

| Aspect | Best Published Result (through Dec 2026) | Advance Established Here (Revision Round 2) |
| :--- | :--- | :--- |
| **External flux transport, 2D/3D finite-thickness theory & MAD threshold** | LPP94 ($D \sim (\mathcal{P}_m h)^{-1}$); Guilet & Ogilvie (2012–2014) and Okuzumi et al. (2014) derived zero-thickness thin-sheet $B_z \propto R^{-q}$ relations (with GO12–14 adding small-inclination dynamical $v_{DB}$); Cao (2011), Li & Cao (2024), and Ma et al. (2026, arXiv:2609.27326) solved 3D slab Biot–Savart matrices numerically ($B_0 = 365\,\mu\text{G}$ at $0.1 R_A$ for M87\*, $\mathcal{P}_m = 2$). | **Withdraws previous $+q h$ error** and proves from the 2D axisymmetric wedge PDE and 3D finite-thickness Biot–Savart theory the exact first-order structure-dependent flux-bowing dispersion relation $\mathcal{R} = \mathcal{K}(q) + c_{\rm struct}[p](2-q)\mathcal{K}(q)^2 h + O(h^2)$ ($c_{\rm struct} = \int_0^\infty[1-P_1(u)^2]\,du$: $\frac{18}{35}$ parabolic, $\frac{2}{3}$ slab, $\frac{2\sqrt{2}}{\pi}$ eq-width Gaussian, $1$ surface, $\frac{2}{\sqrt{\pi}}$ unit-var Gaussian; $c_{\rm mid} = \frac{1}{2}$ midplane 3D Biot–Savart); proves the all-orders Sturm–Liouville spherical floor $\sup_\theta \mathrm{Rm}_r(\theta) \ge \frac{q(3-q)}{2-q}$ ($\mathcal{P}_m f_{\rm vert} > \frac{35}{18}, \frac{209}{135}, \frac{4}{3}$ for $s=0, 0.3, 0.5$); proves the exact solenoidal coherence bound $f_{\rm coh} \le \min(1, 1.1720(\ell_\Phi/R)^{3/2})$; shows self-consistently at $f_{\rm vert}=1$ that M87\*'s tangled threshold shifts from $13.1\,\mu\text{G}$ (thin-sheet) to $78.7\,\mu\text{G}$ (3D-mid) and $139\,\mu\text{G}$ (3D-avg), directly quantifying vertical-profile sensitivity across $100\,\mu\text{G}$. |
| **Thin-disk wind-driven MAD equilibria** | Cao & Spruit (2013) found two local wind-balance equilibria while noting MRI suppression and compression limits at $\beta \sim 1$; Scepi et al. (2024) simulated pre-magnetized thin MADs ($h_{\rm th}=0.03$). | **Withdrawn previous wind-locked MAD claim.** Demonstrates analytically ($B_z \propto R^{-5/4}$ vs split-monopole $B_{R,s} \propto R^{-2}$) and via unclipped $2N$ BVP using the corrected thin-sheet operator ($\text{err} < 10^{-11}$) that constant-$\dot{M}$ thin-disk wind equations admit a valid SANE branch ($\phi_{\rm BH} \le 0.0080$) but no physically valid ($\beta_z \ge 1, |v_r| < v_K$) wind-locked MAD branch. |
| **In-situ MRI dynamo scaling, 3D ceilings & cyclic waves** | Liska et al. (2020) and Jacquemin-Ide et al. (Oct 2026 arXiv:2610.37758, Dec 2026 arXiv:2612.27359) measured $\beta_p \sim 300, 7\times 10^3, 4\times 10^4$, $\alpha_\nu \simeq 0.13, 0.02\text{--}0.03, 0.008$, measured MAD only at $h=0.3$ ($2\times 10^4\,r_g/c$), extrapolated $t_{\rm MAD} \sim 7\times 10^5$ ($h=0.2$) and $\sim 10^8\,r_g/c$ ($h=0.1, \phi_{\rm MAD}=20$), and observed $10\,P_{\rm orb}$ waves at $h \le 0.2$. | Order-of-magnitude analytical closure ($\beta_p \propto h^{-4}$ to $h^{-4.26}$, $\alpha_\nu \propto h^2$ to $h^{2.26}$) calibrated across all 3 runs ($C_{\rm dyn} = 0.2895$, $27.0\text{--}44.6\%$ spread, factor $2.0\text{--}2.4\times$ residuals); 3D finite-thickness regularization ensuring strictly positive upwind Green's functions $\mathcal{G}_\psi > 0$ and $< 10\%$ centered/upwind agreement ($\le 3\%$ on compact/thin domains), capping thin-disk steady ceilings at $\phi_{\rm BH}^{\rm dyn, max} \le 1.05$ ($h=0.03$) and $\le 6.56$ ($h=0.10$)—and GX 339-4's compact $[2,50]\,r_g$ hard state at $5.2\text{--}8.8$ ($f_{\rm vert}=1$) and $8.3\text{--}11.5$ ($f_{\rm vert}=2$) $\ll 50$; plus complex-BVP proof of $161\text{--}203\times$ ($f_{\rm vert}=1$) to $757\text{--}801\times$ ($f_{\rm vert}=2$) cyclic-wave attenuation ($\Gamma_{\rm wave} \propto h^{-5}$). |
| **Radiation-driven magnetic fields** | Contopoulos & Kazanas (1998) Cosmic Battery; Vyas & Pe'er (Feb 2026, arXiv:2602.01097) demonstrated ideal ($\eta=0$) shear-amplified *toroidal* $B_\phi \sim 10^7\text{--}10^8\,\text{G}$ (with radiation-dominated poloidal $B_r \sim 10^3\text{--}10^4\,\text{G}$) in $1\,\text{s}$ around a $10\,M_\odot$ BH. | Closed-form mass-independent ideal poloidal flux rate $\dot{\Phi}_0 = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, minimum MAD time $t_{\rm MAD}^{\rm PR, min} \propto M_{\rm BH}^{3/2}$ giving Eddington mass cutoffs $1.124\times 10^7\,M_\odot$ (Salpeter) and $5.111\times 10^8\,M_\odot$ (Hubble), direct $10\,M_\odot$ cross-check ($\langle B_p\rangle = 1.84\times 10^3\,\text{G}$, $\Phi(1\,\text{s})/\Phi_{\rm MAD} = 7.50\times 10^{-6}$), and corrected turbulent PR BVP caps $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 4.36\times 10^{-7}$ ($f=1$; $4.71\times 10^{-7}$ at $f=2$, BHXRB) to $\le 7.06\times 10^{-16}$ ($7.32\times 10^{-16}$, M87\*) across thin-sheet and 3D-slab operators. |
