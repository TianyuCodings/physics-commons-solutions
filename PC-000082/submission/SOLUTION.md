# PC-000082: Finite-Thickness Magnetic Flux-Transport Bounds, In-Situ MRI Dynamo Closures, and Radiation-Battery Limits in Magnetically Arrested Black-Hole Accretion

## Result

Within the axisymmetric non-local magnetic flux-transport framework (Lubow, Papaloizou & Pringle 1994; Guilet & Ogilvie 2012, 2013, 2014; Okuzumi, Takeuchi & Muto 2014) coupled to the magnetically arrested disk (MAD) saturation criterion $\Phi_{\rm BH} = \phi_{\rm MAD}\sqrt{\dot{M}_{\rm BH} r_g^2 c}$ ($\phi_{\rm MAD} \simeq 50$ in Gaussian units for thick flows, Narayan et al. 2022; $\phi_{\rm MAD} \simeq 20$ for thin MADs, Jacquemin-Ide et al. 2025/2026) and the MAD turbulent magnetic Prandtl number $\mathcal{P}_m \equiv \nu/\eta \simeq 3$ (within the measured range $\mathcal{P}_m \simeq 1\text{--}5$ of Jacquemin-Ide et al., arXiv:2510.25842), we adopt a single baseline vertical-structure advection factor **$f_{\rm vert} \equiv |v_\psi|/|v_R| = 1$** uniformly across all benchmarks and timescales (reporting uniform **$f_{\rm vert} = 2$** sensitivity throughout) and establish four quantitative results governing when external field advection, *in-situ* disk dynamos, or radiation-driven batteries can supply coherent MAD poloidal flux—while explicitly **withdrawing** the previously claimed thin-disk wind-locked MAD branch:

1. **Finite-Thickness MAD Critical Exponent, Prandtl-Number Floor, and Solenoidal Coherence Theorem (External Advection):**
   Including both non-local exterior potential-field escape and finite-thickness radial diffusion in a disk of aspect ratio $h = H/R$ and radial mass-loss profile $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$ extends the thin-disk ($h\to 0$) steady power-law relation of Okuzumi et al. (2014) and Guilet & Ogilvie (2014) to the **finite-thickness dispersion relation**
   $$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \mathcal{K}(q) + q\,h, \qquad \mathcal{K}(q) \equiv \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}, \quad \mathcal{K}(q)\mathcal{K}(2-q) = 1 \quad (0 < q < 2),$$
   verified to $|q_{\rm BVP} - q| \le 1.3\times 10^{-3}$ with monotone grid convergence against direct finite-domain elliptic-integral Biot–Savart boundary-value problem (BVP) solutions over four decades in radius. Coupling flux capture $f_{\rm cap} = C_{\rm BVP}(r_{\rm in}/r_{\rm out})^{2-q}$ ($C_{\rm BVP} \in [1.01, 1.56]$) to MAD saturation gives $\phi_{\rm BH}^{\rm ext} \propto (r_{\rm out}/r_{\rm in})^{\Delta}$ with **universal MAD critical exponent**
   $$\Delta(\mathcal{R}, h, s) \equiv q(\mathcal{R}, h) - \left(\frac{5}{4} - \frac{s}{2}\right).$$
   For scale-free inward amplification ($\Delta > 0$) with $\mathcal{R} = \frac{3}{2}\mathcal{P}_m f_{\rm vert} h$, the disk aspect ratio must exceed the closed-form threshold
   $$h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s) = \frac{\mathcal{K}\!\left(\frac{5}{4}-\frac{s}{2}\right)}{\frac{3}{2}\mathcal{P}_m f_{\rm vert} - \left(\frac{5}{4}-\frac{s}{2}\right)},$$
   with $\mathcal{K}(5/4) = 1.42812529$ ($s=0$) and $\mathcal{K}(1) = 1$ ($s=1/2$). Finite-thickness radial diffusion $+ q h$ imposes a **Prandtl-number floor** $\mathcal{P}_m f_{\rm vert} > (5 - 2s)/6$ ($5/6$ for $s=0$; $2/3$ for $s=1/2$) below which $h_{\rm crit} = \infty$. For $\mathcal{P}_m = 3$, baseline $f_{\rm vert}=1$ gives $h_{\rm crit} = 0.4394$ ($s=0$), $0.3381$ ($s=0.3$), and $0.2857$ ($s=0.5$); sensitivity $f_{\rm vert}=2$ gives $h_{\rm crit} = 0.1843$ ($s=0$), $0.1455$ ($s=0.3$), and $0.1250$ ($s=0.5$).
   For tangled 3D statistically homogeneous, isotropic, solenoidal ($\nabla\cdot\mathbf{B}=0$) external fields with energy spectrum $E_M(k)$, we prove the exact variance identity
   $$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2 k R} J_2(t)\,dt\right)dk$$
   and the universal spectrum-independent upper bound
   $$f_{\rm coh}(R) \equiv \frac{\sqrt{\langle \Phi(R)^2 \rangle}}{\pi R^2 \sqrt{\langle B_z^2 \rangle}} \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right), \qquad M_2 = \int_0^{j_{2,1}} J_2(t)\,dt = 1.3736178055 \quad (\sqrt{M_2} = 1.1720144221),$$
   proving that $\nabla\cdot\mathbf{B}=0$ suppresses tangled flux as $(\ell_\Phi/R)^{3/2}$ rather than naive area random walk $(\ell/R)^1$.

2. **Withdrawal of Thin-Disk Wind-Locked MAD Branch and Unclipped Eq. (22) Obstruction:**
   We **withdraw** the previously claimed thin-disk wind-locked MAD branch and all thin-disk hysteresis conclusions resting on it. Auditing the previous clipped solver at $\beta_{\rm visc} = 200, 300, 500$ ($h=0.03, N=100$) confirms that the remainder in Eq. (22) was negative and clipped in all $100/100$ cells ($\beta_z = 1.000, \alpha = 2.020$), so ${\rm LHS}_{22}/{\rm RHS}_{22} \in [1.044, 5.434\times 10^4]$ and the previously reported residual did not test Eq. (22). Solving the coupled system genuinely **without clipping or floors** (verifying $\max|{\rm LHS}_{22}-{\rm RHS}_{22}|/{\rm RHS}_{22} < 10^{-7}$) yields a valid weak-field SANE branch ($\phi_{\rm BH} = 0.0044\text{--}0.0081$, $\beta_z \ge 9.39$, $|v_r|/v_K < 10^{-3}$ for $\beta_{\rm visc} \in [300, 1000]$), while showing analytically and numerically that constant-$\dot{M}$ wind conservation bounds $B_z(R) < \sqrt{\dot{M} v_K/(2\kappa_{\phi,\rm eff} R^2)} \propto R^{-5/4}$ against a split-monopole surface field $B_{R,s} \propto R^{-2}$. Consequently, the formal unclipped upper root satisfies Eq. (22) only in an unphysical, grid-non-converged regime ($\beta_{z,\min} = 6.7\times 10^{-6}\text{--}1.1\times 10^{-4} \ll 1$, $\alpha_{\max} = 189\text{--}774$, $|v_r|/v_K = 1.07\times 10^3\text{--}1.80\times 10^4 \gg 1$; $\mathcal{R}_{\max}$ jumps from $2322$ at $N=100$ to $2863$ at $N=140$), violating thin-disk hydrostatic, sub-Keplerian, and MRI-turbulence validity limits. No physically valid ($\beta_z \ge 1, |v_r| < v_K$) wind-locked MAD branch exists in Eqs. (8, 20, 22).

3. **In-Situ MRI Dynamo Order-of-Magnitude Closure (All 3 Runs of arXiv:2610.37758), Strictly Positive Green's-Function Ceiling, and Cyclic-Wave Attenuation:**
   Balancing the 1D azimuthal Faraday line-integral random walk of MRI eddies against vertical potential-field diffusion yields $\beta_p^{-1/2} = C_{\rm dyn}\mathcal{P}_m^{1/2}\alpha_\nu^{1/2} h$. Including **all three** 3D GRMHD runs of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758; $\mathcal{P}_m = 3$) gives $C_{\rm dyn} = 0.3082$ ($h=0.3$: $\alpha_\nu = 0.13, \beta_p = 300$), $C_{\rm dyn} = 0.2440$ ($h=0.2$: Sec. 3.2/3.3 $\alpha_\nu = 0.02, \beta_p = 7\times 10^3$; dropping to $0.1992$ for Sec. 6.1's $\alpha_\nu = 0.03$, or $0.1667$ with Sec. 6.1's rounded $\beta_p^{-1}=10^{-4}$), and $C_{\rm dyn} = 0.3227$ ($h=0.1$: $\alpha_\nu = 0.008, \beta_p = 4\times 10^4$). Thus $C_{\rm dyn}$ is **not** strictly invariant: it spans a $27.0\%$ ($44.6\%$ for $\alpha_{0.2}=0.03$) peak-to-peak spread across the three runs. When $(C_{\rm dyn}, c_\alpha)$ are fitted solely to the $h=0.3$ and $0.1$ runs, the out-of-sample prediction at $h=0.2$ underpredicts $\beta_p$ by $3.70\times$ ($\gamma_\alpha=0.50$: $1891$ vs $7000$) or $3.29\times$ ($\gamma_\alpha=0.53$: $2127$ vs $7000$). Calibrated across all three runs (log-mean $C_{\rm dyn} = 0.2895, c_\alpha = 1.8200$ for $\gamma_\alpha=0.50$), the closure $\beta_p \propto h^{-2/(1-\gamma_\alpha)}$ ($h^{-4}$ to $h^{-4.26}$), $\alpha_\nu \propto h^{2\gamma_\alpha/(1-\gamma_\alpha)}$ ($h^2$ to $h^{2.26}$), $|v_{\rm acc}| \propto h^{2/(1-\gamma_\alpha)}$ ($h^4$ to $h^{4.26}$) reproduces the $\sim 133\times$ jump in $\beta_p$ and $\sim 16\times$ drop in $\alpha_\nu$ as an **order-of-magnitude** analytical closure with factor-of-$2.0\text{--}2.3\times$ residuals ($\beta_p^{\rm pred} = 590, 2984, 47749$ vs $300, 7000, 40000$).
   Comparing single-radius ($R_0 = 20\,r_g$) accumulation timescales with **one consistent $f_{\rm vert}$** against arXiv:2610.37758—where only $h/r\sim 0.3$ reaches MAD directly in the simulation ($t \simeq 2\times 10^4\,r_g/c$, $\phi_{\rm MAD}=50$), while $h/r=0.2$ ($t_{\rm MAD}\sim 7\times 10^5\,r_g/c$, $\phi_{\rm MAD}=50$) and $h/r=0.1$ ($t_{\rm MAD}\sim 10^8\,r_g/c$, **extrapolated using $\phi_{\rm MAD}=20$**) are advection-only radial-reservoir extrapolations—yields at baseline **$f_{\rm vert} = 1$** ($\gamma_\alpha = 0.50$): $2.19\times 10^5$ ($h=0.3$), $2.36\times 10^6$ ($h=0.2$), and $4.74\times 10^7\,r_g/c$ ($h=0.1$, $\phi_{\rm MAD}=20$; $1.19\times 10^8$ at $\phi_{\rm MAD}=50$), and at sensitivity **$f_{\rm vert} = 2$**: $3.60\times 10^4$, $3.65\times 10^5$, and $9.22\times 10^6\,r_g/c$ ($2.30\times 10^7$ at $\phi_{\rm MAD}=50$).
   Using the strictly positive conservative upwind finite-volume Green's function $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ (exact upper bound under zero radial diffusive leakage at $r_{\rm in}$, alongside the centered open-boundary solution), the steady-state distributed coherent dynamo ceiling is governed by the identical exponent $\Delta$ and depends solely on $C_{\rm dyn}\sqrt{\mathcal{P}_m h}$ (independent of $\alpha_\nu, c_\alpha$): on $[2, 2000]\,r_g$, thin disks obey strict sub-MAD ceilings $\phi_{\rm BH}^{\rm dyn, max} \le 0.64\text{--}0.89$ ($h=0.03$) and $1.39\text{--}2.53$ ($h=0.10$) at $f_{\rm vert}=1$ (and $\le 1.07$ and $\le 5.67$ even at $f_{\rm vert}=2, s=0.5$), far below $\phi_{\rm MAD} = 20$ or $50$. In the complex frequency-domain Biot–Savart BVP, cyclic dynamo waves at $P_{\rm dyn} = 10\,P_{\rm orb}$ ($\omega_{\rm dyn} = 0.1\,\Omega_K$, arXiv:2612.27359) suffer damping exponent $\Gamma_{\rm wave} = \frac{4}{9}\frac{\omega_{\rm dyn}/\Omega_K}{\mathcal{P}_m f_{\rm vert}^2 \alpha_\nu h^3} \propto h^{-5}$, collapsing AC/DC inward transmission at baseline $f_{\rm vert}=1$ by $126\times$ from $71.0\%$ ($h=0.3$) to $0.74\%$ ($h=0.2, \alpha_\nu=0.02$; $0.64\%$ for $\alpha_\nu=0.03$) and $0.56\%$ ($h=0.1$) (and by $425\times$ at $f_{\rm vert}=2$).

4. **Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries (Clarifying Vyas & Pe'er 2026):**
   Poynting–Robertson / anisotropic radiation drag has a mass-independent universal poloidal flux-generation rate scale $\dot{\Phi}_0 = 2\pi m_p c^3 / e = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, imposing an ideal (zero-diffusion) minimum MAD formation time
   $$\frac{t_{\rm MAD}^{\rm PR, min}}{r_g/c} = \frac{\phi_{\rm MAD}}{\pi \xi_{\rm geom}}\sqrt{\frac{3}{8\eta_{\rm rad}}}\left(\frac{m_e}{m_p}\right)^{1/2}\left(\frac{r_g}{r_e}\right)^{1/2}\frac{\dot{m}^{1/2}}{\ell_{\rm Edd}}\left(\frac{r_{\rm bat}}{r_g}\right)^{3/2} \propto M_{\rm BH}^{3/2},$$
   which exceeds the Salpeter time ($45\,\text{Myr}$) for $M_{\rm BH} > 1.124\times 10^7\,M_\odot$ and the Hubble time ($13.8\,\text{Gyr}$) for $M_{\rm BH} > 5.111\times 10^8\,M_\odot$ even at $\ell_{\rm Edd} = \dot{m} = 1, r_{\rm bat} = 6\,r_g, \xi_{\rm geom} = 1$. For Vyas & Pe'er's (2026, arXiv:2602.01097) $10\,M_\odot, \ell_{\rm Edd}=1, r_{\rm bat}=3\,r_g, t=1\,\text{s}$ setup, ideal PR generation gives $\langle B_p \rangle = 1.84\times 10^3\,\text{G}$ (consistent with their radiation-dominated $B_r \sim 10^3\text{--}10^4\,\text{G}$) but only $\Phi(1\,\text{s})/\Phi_{\rm MAD}(\dot{m}=0.1) = 7.50\times 10^{-6}$. With MRI turbulent resistivity active, the steady PR Biot–Savart BVP caps coherent poloidal flux at $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 3.94\times 10^{-7}$ ($4.26\times 10^{-7}$ at $f_{\rm vert}=2$) in BHXRBs, $\le 1.50\times 10^{-10}$ in Eddington $10^8\,M_\odot$ quasars, $1.53\times 10^{-16}$ in Sgr A*, and $3.74\times 10^{-16}$ in M87*.

5. **Self-Consistent Benchmark Classification at Stated Baseline $f_{\rm vert} = 1$ (with Uniform $f_{\rm vert} = 2$ Sensitivity):**
   - **M87\*** ($M = 6.5\times 10^9\,M_\odot, h = 0.40, s = 0.5, r_B = 5.5\times 10^5\,r_g$, adopted $B_{\rm obs} = 100\,\mu\text{G}$, $\ell_\Phi = 0.3\,r_B$): At baseline **$f_{\rm vert} = 1$**, $\Delta = +0.197$; the **in-situ MRI dynamo passes** both equilibrium ceiling ($\phi_{\rm BH}^{\rm dyn, max} = 70.6$ open / $139.2$ upwind-FV $> 50$) and timescale ($t_{\rm MAD}^{\rm dyn} = 23.3\,\text{yr}, \Gamma_{\rm wave} = 1.74$). By contrast, **tangled external Bondi advection at $f_{\rm vert}=1$ requires $B_{\rm crit} = 236\,\mu\text{G} > 100\,\mu\text{G}$ and therefore fails** for the adopted $100\,\mu\text{G}$ field (uniform $B_{\rm crit} = 38.8\,\mu\text{G} < 100\,\mu\text{G}$); reaching MAD externally from $100\,\mu\text{G}$ requires higher ambient coherence ($\ell_\Phi \ge 0.532\,r_B$), a stronger Bondi field ($B_{\rm obs} \ge 236\,\mu\text{G}$, consistent with Ma et al. 2026), or modest vertical-structure enhancement ($f_{\rm vert} \ge 1.092$; at sensitivity **$f_{\rm vert} = 2$**, $B_{\rm crit} = 0.788\,\mu\text{G} \ll 100\,\mu\text{G}$ and external advection succeeds). Radiation battery fails ($t_{\rm min} = 1.17\times 10^{15}\,\text{yr}$).
   - **Sgr A\*** ($M = 4.0\times 10^6\,M_\odot, h = 0.40, s = 0.5, r_B = 3.7\times 10^5\,r_g$, adopted $B_{\rm obs} = 2.0\,\text{mG}$ within observed $1\text{--}8\,\text{mG}$, $\ell_\Phi = 0.3\,r_B$): At baseline **$f_{\rm vert} = 1$**, **both** in-situ dynamo ($\phi_{\rm BH}^{\rm dyn, max} = 64.6$ open / $126.6$ FV $> 50$, $t_{\rm MAD}^{\rm dyn} = 1.43\times 10^{-2}\,\text{yr}$) **and** tangled external Wolf–Rayet wind advection ($B_{\rm crit} = 1.52\,\text{mG} < 2.0\,\text{mG}$, marginally viable; $6.03\,\mu\text{G}$ at $f_{\rm vert}=2$) reach MAD. Radiation battery fails ($t_{\rm min} = 1.76\times 10^{12}\,\text{yr}$).
   - **BHXRB Hard State (GX 339-4 compact inner hot flow, $M = 8\,M_\odot, \dot{m}=0.02, h = 0.35, s = 0.3, r_{\rm tr} = 50\,r_g$):** At baseline **$f_{\rm vert} = 1$**, although $\Delta = +0.020 > 0$ and $t_{\rm MAD}^{\rm dyn} = 2.48\,\text{s}$ ($\Gamma_{\rm wave} = 3.39$), on the compact domain $[2, 50]\,r_g$ **neither steady-state in-situ dynamo ($\phi_{\rm BH}^{\rm dyn, max} = 3.86$ open / $7.54$ FV $\ll 50$) nor weak-field external advection ($\beta_{\rm crit}^{\rm unif} = 0.39 < 1$, $B_{\rm crit}^{\rm unif} = 8.33\times 10^6\,\text{G}$) reaches $\phi_{\rm MAD} = 50$**. Even at sensitivity **$f_{\rm vert} = 2$**, $\phi_{\rm BH}^{\rm dyn, max} = 6.97$ open / $13.73$ FV on $[2, 50]\,r_g$ remains far below $50$ ($\beta_{\rm crit}^{\rm unif} = 11.0$). Within our linear mean-field ceiling, reaching $\phi_{\rm MAD} = 50$ in the hard state requires a substantially larger hot-flow truncation radius ($r_{\rm tr} \ge 1764\,r_g$ open / $575\,r_g$ FV at $f_{\rm vert}=2$; or thicker $h \gtrsim 0.40$ at $f_{\rm vert}=1$), a sub-MAD magnetized jet ($\phi_{\rm BH} \sim 4\text{--}14$), or nonlinear stagnation-point loop trapping beyond the linear steady-state bound.
   - **BHXRB Soft State (GX 339-4 thin disk, $h = 0.03, s = 0, r_{\rm out}=10^5\,r_g$) & Luminous Thin-Disk Quasar ($M = 10^8\,M_\odot, \dot{m}=0.3, h = 0.03, s = 0, r_{\rm out}=10^4\,r_g$):** At both **$f_{\rm vert} = 1$** ($\Delta = -1.113$) and **$f_{\rm vert} = 2$** ($\Delta = -0.968$), **all three mechanisms fail**: linear advection requires $f_{\rm vert} > 10.86$ ($\beta_{\rm crit}^{\rm unif} = 7.01\times 10^{-10}$ and $1.15\times 10^{-7}$ at $f_{\rm vert}=1$), steady-state dynamo ceilings stay at $\phi_{\rm BH}^{\rm dyn, max} \le 0.73$ ($f_{\rm vert}=1$) and $\le 0.84$ ($f_{\rm vert}=2$), cyclic waves annihilate ($\Gamma_{\rm wave} = 7.32\times 10^5$ at $f_{\rm vert}=1$; $1.83\times 10^5$ at $f_{\rm vert}=2$), and steady PR batteries yield $\le 3.94\times 10^{-7}$ and $\le 1.37\times 10^{-10}$. With the wind-locked MAD branch withdrawn, thin-disk MAD sustenance via nonlinear 3D effects (e.g., magnetically elevated/supported disks) remains open.

## Claim

partial result

## Which open part

PC-000082 asks where the coherent large-scale poloidal magnetic flux that sustains a MAD comes from, specifically requiring quantitative criteria for: (i) when inward transport of an external magnetic field can provide MAD-level flux, and (ii) when internal fluid motions (dynamos) in the disk can organize coherent poloidal flux near the black hole.

We establish analytically and numerically verified criteria for external advection (finite-thickness dispersion relation, universal MAD critical exponent $\Delta$, Prandtl-number floor, and exact solenoidal coherence bound), radiation-driven batteries (mass-independent ideal flux rate, Salpeter/Hubble mass cutoffs, and turbulent BVP caps), and an order-of-magnitude axisymmetric mean-field dynamo framework (3-run empirical closure calibrated to arXiv:2610.37758, strictly positive Green's-function steady-state ceilings, and cyclic dynamo-wave attenuation), together with an explicit negative/breakdown result for constant-$\dot{M}$ thin-disk wind-locked MAD equilibria. What remains open for a full microscopic solution is a first-principles 3D GRMHD/kinetic derivation of the turbulent transport closures ($\mathcal{P}_m, f_{\rm vert}, C_{\rm dyn}$), nonlinear loop-trapping dynamics beyond linear mean-field ceilings in compact hot flows, and long-duration 3D GRMHD determination of whether thin ($h \lesssim 0.05$) disks can ever form or sustain MADs over viscous timescales.

## Derivation

All electromagnetic equations are written in Gaussian cgs units; conversion to Heaviside–Lorentz GRMHD code units uses $B_{\rm G} = \sqrt{4\pi}\,B_{\rm HL}$ (so $\phi_{\rm MAD,G} \simeq 50$ equals $\phi_{\rm MAD,HL} \simeq 14.1$, and $\phi_{\rm MAD,G} \simeq 20$ equals $\phi_{\rm MAD,HL} \simeq 5.6$). Note also the Prandtl-number convention: we follow Guilet & Ogilvie (2012–2014) and Jacquemin-Ide et al. (arXiv:2510.25842) in defining $\mathcal{P}_m \equiv \nu/\eta$ ($\mathcal{P}_m \simeq 3$), which is the inverse of the convention $P_{\rm m} \equiv \eta/\nu$ used by Cao & Spruit (2013) and Ma et al. (2026; where $P_{\rm m}=0.5$ corresponds to $\mathcal{P}_m = 2$).

### 1. Non-Local Axisymmetric Flux-Transport BVP and Finite-Thickness Dispersion Relation

In cylindrical coordinates $(R, \phi, z)$ under axisymmetry ($\partial_\phi = 0$), express the poloidal magnetic field via the flux function $\psi(R, z, t) = R A_\phi(R, z, t)$:
$$B_R = -\frac{1}{R}\frac{\partial \psi}{\partial z}, \qquad B_z = \frac{1}{R}\frac{\partial \psi}{\partial R}, \qquad \Phi(R, t) = 2\pi \int_0^R B_z(R', 0, t)\,R'\,dR' = 2\pi \psi(R, 0, t).$$
For a disk on $r_{\rm in} \le R \le r_{\rm out}$ with half-thickness $H(R) = h R$, vertically integrated conductivity-weighted flux transport (Lubow, Papaloizou & Pringle 1994; Guilet & Ogilvie 2012, 2013) obeys the azimuthal induction equation
$$\frac{\partial \psi}{\partial t} - |v_\psi(R)|\frac{\partial \psi}{\partial R} = -\frac{\eta_\psi(R)}{H(R)}\,R\,B_{R,s}(R) + \eta_\psi(R) R\frac{\partial}{\partial R}\!\left(\frac{1}{R}\frac{\partial \psi}{\partial R}\right) + R\,\mathcal{E}_{\phi,\rm src}(R, t), \tag{1}$$
where $v_\psi = -|v_\psi| < 0$ is the effective inward flux-advection velocity ($|v_\psi| = f_{\rm vert}|v_R|$, with $f_{\rm vert} = 1$ as our stated baseline), $\eta_\psi = \nu/\mathcal{P}_m$ is the turbulent magnetic diffusivity, $B_{R,s}(R) = B_R(R, z = +H)$ is the surface radial field (odd across $z=0$ for hourglass symmetry), and $\mathcal{E}_{\phi,\rm src}$ is any internal azimuthal EMF (dynamo or radiation battery).

Outside the disk ($|z| > H$, idealized as a vacuum potential region $\nabla \times \mathbf{B} = \mathbf{0}, \nabla \cdot \mathbf{B} = 0$ bounded by azimuthal surface current $K_\phi(R) = \frac{c}{2\pi} B_{R,s}(R)$), the flux decomposes into an imposed external vertical field $B_{\rm ext}\hat{z}$ plus the disk-current contribution:
$$\psi(R, 0) = \frac{1}{2} B_{\rm ext} R^2 + \psi^{\rm d}(R), \qquad \psi^{\rm d}(R) = \int_{r_{\rm in}}^{r_{\rm out}} G(R, R')\,B_{R,s}(R')\,dR'. \tag{2}$$
Integrating the circular-loop Biot–Savart vector potential yields the symmetric elliptic-integral kernel
$$G(R, R') = \frac{2}{\pi}\frac{R R'}{R + R'}\left[\left(\frac{2}{m}-1\right)K(m) - \frac{2}{m}E(m)\right], \qquad m = \frac{4 R R'}{(R+R')^2}, \tag{3}$$
whose logarithmic diagonal singularity as $R' \to R$ ($G(R, R') = \frac{R}{\pi}[\ln(8R/|R-R'|) - 2] + O(|R-R'|\ln|R-R'|)$) integrates analytically over cell width $\Delta R_i$:
$$\int_{-\Delta R_i/2}^{\Delta R_i/2} \frac{R_i}{\pi}\left[\ln\!\left(\frac{8 R_i}{|u|}\right) - 2\right] du = \frac{R_i \Delta R_i}{\pi}\left[\ln\!\left(\frac{16 R_i}{\Delta R_i}\right) - 1\right]. \tag{4}$$

In the self-similar interior ($r_{\rm in} \ll R \ll r_{\rm out}$) with $\mathcal{E}_{\phi,\rm src} = 0$ and $B_z(R, 0) = B_0 (R/R_0)^{-q}$ ($0 < q < 2$), the exterior potential field has the Hankel representation
$$B_z(R, z) = C \int_0^\infty k^{q-1} e^{-k z} J_0(k R)\,dk, \qquad B_R(R, z) = C \int_0^\infty k^{q-1} e^{-k z} J_1(k R)\,dk.$$
Evaluating Weber's integral at $z = 0^+$ yields the exact ratio
$$\mathcal{K}(q) \equiv \frac{B_{R,s}(R)}{B_z(R, 0)} = \frac{\Gamma\!\left(\frac{q+1}{2}\right)\Gamma\!\left(1-\frac{q}{2}\right)}{\Gamma\!\left(\frac{q}{2}\right)\Gamma\!\left(\frac{3-q}{2}\right)}, \tag{5}$$
which is equivalent in the $h \to 0$ limit to the hypergeometric relation $(2-q)C(q) = D$ of Okuzumi, Takeuchi & Muto (2014, Eq. A7) and the Legendre-function relation of Guilet & Ogilvie (2014, Eq. 31). Substituting $q \mapsto 2 - q$ in Eq. (5) swaps numerator and denominator factor-by-factor, proving the exact reflection duality
$$\mathcal{K}(q)\,\mathcal{K}(2-q) = 1 \qquad \forall\, q \in (0, 2), \tag{6}$$
with $\mathcal{K}(1) = 1$, $\mathcal{K}(5/4) = 1.42812529$, $\mathcal{K}(q) \sim q$ as $q \to 0^+$, and $\mathcal{K}(q) \sim (2-q)^{-1}$ as $q \to 2^-$.

Substituting $B_z \propto R^{-q}$, $B_{R,s} = \mathcal{K}(q) B_z$, and $R\frac{\partial}{\partial R}(\frac{1}{R}\frac{\partial \psi}{\partial R}) = R\frac{\partial B_z}{\partial R} = -q B_z$ into the steady limit ($\partial_t \psi = 0$) of Eq. (1) and multiplying by $H/\eta_\psi = h R/\eta_\psi$ yields the **finite-thickness dispersion relation**
$$\mathcal{R} \equiv \frac{|v_\psi| H}{\eta_\psi} = \mathcal{K}(q) + q\,h. \tag{7}$$
Since $\mathcal{K}(q) + q h$ increases strictly from $0$ ($q \to 0^+$) to $+\infty$ ($q \to 2^-$), Eq. (7) defines a unique radial power-law exponent $q(\mathcal{R}, h) \in (0, 2)$ for every $\mathcal{R} > 0, h \ge 0$.

Eliminating $\psi^{\rm d} = \mathbf{M}\mathbf{B}_{R,s}$ on a logarithmic grid $x = \ln R$ (noting $(\partial_x^2 - 2\partial_x)(\frac{1}{2} R^2) \equiv 0$) reduces the finite-domain steady BVP to
$$\left[\mathrm{diag}(\mathbf{R}) - \left(\mathcal{R}\mathbf{R}^{-1}\mathbf{D}_1 + h\mathbf{L}_{\rm rd}\right)\mathbf{M}\right]\mathbf{B}_{R,s} = \mathcal{R}\,\mathbf{R}\,B_{\rm ext} + \frac{H}{\eta_\psi}\mathbf{R}\,\boldsymbol{\mathcal{E}}_{\phi,\rm src}, \tag{8}$$
where $\mathbf{L}_{\rm rd} = \mathbf{R}^{-1}(\mathbf{D}_2 - 2\mathbf{D}_1)$ in 2nd-order centered open-boundary form, or its conservative finite-volume analog (paired with 1st-order upwind $\mathbf{D}_1$) enforcing zero radial diffusive flux at $r_{\rm in}, r_{\rm out}$. Solving Eq. (8) over $R_{\rm out}/R_{\rm in} = 10^4$ verifies Eq. (7) to $|q_{\rm BVP} - q| \le 1.3\times 10^{-3}$ with monotone grid convergence ($N = 80, 140, 220$) and yields the finite-domain flux-capture fraction
$$f_{\rm cap}(\mathcal{R}, h, r_{\rm out}/r_{\rm in}) \equiv \frac{2\pi \psi(r_{\rm in})}{\pi r_{\rm out}^2 B_{\rm ext}} = C_{\rm BVP}(\mathcal{R}, h)\left(\frac{r_{\rm in}}{r_{\rm out}}\right)^{2 - q(\mathcal{R}, h)}, \qquad C_{\rm BVP} \in [1.01, 1.56]. \tag{9}$$

### 2. Coupling to MAD Saturation, Universal Critical Exponent, and Prandtl Floor

Let the accretion flow have radial mass-accretion profile $\dot{M}(R) = \dot{M}_{\rm BH}(R/r_{\rm in})^s$ ($s = 0$ for conservative thin disks; $s \simeq 0.5$ for hot Bondi/ADIOS flows with $\rho \propto r^{-1}$, Russell et al. 2015; Cho et al. 2023). At $r_{\rm out}$, vertical hydrostatic equilibrium $P_{\rm gas} = \rho h_{\rm out}^2 v_K^2$ and continuity $\dot{M}_{\rm out} = 4\pi h_{\rm out} r_{\rm out}^2 \rho \epsilon_v v_K$ ($\epsilon_v \equiv |v_R(r_{\rm out})|/v_K(r_{\rm out}) = \frac{3}{2}\alpha h_{\rm out}^2$) give
$$B_{\rm ext} = \sqrt{\frac{2 h_{\rm out} \dot{M}_{\rm out} v_K(r_{\rm out})}{\beta_{\rm ext} \epsilon_v r_{\rm out}^2}}. \tag{10}$$
Multiplying the coherent outer flux $\Phi_{\rm coh}(r_{\rm out}) = \pi r_{\rm out}^2 B_{\rm ext} f_{\rm coh}$ by $f_{\rm cap}$ from Eq. (9) and normalizing by $\sqrt{\dot{M}_{\rm BH} r_g^2 c}$ yields
$$\phi_{\rm BH}^{\rm ext} = \pi\,f_{\rm coh}\,C_{\rm BVP}\sqrt{\frac{2 h_{\rm out}}{\beta_{\rm ext}\epsilon_v}}\left(\frac{r_{\rm in}}{r_g}\right)^{3/4}\left(\frac{r_{\rm out}}{r_{\rm in}}\right)^{\Delta}, \qquad \Delta \equiv q(\mathcal{R}, h) - \left(\frac{5}{4} - \frac{s}{2}\right). \tag{11}$$
Thus $\beta_{\rm ext}^{\rm crit} \propto f_{\rm coh}^2 (r_{\rm out}/r_{\rm in})^{2\Delta}$: for $\Delta > 0$, large radial dynamic range amplifies weak external fields ($\beta_{\rm ext} \gg 1$) to MAD, whereas for $\Delta < 0$ it suppresses capture ($\beta_{\rm ext}^{\rm crit} \ll 1$).

With $\mathcal{R} = \frac{3}{2}\mathcal{P}_m f_{\rm vert} h$, the marginal boundary $\Delta = 0$ ($q = q_{\rm crit} \equiv \frac{5}{4} - \frac{s}{2}$) via Eq. (7) is linear in $h$:
$$\frac{3}{2}\mathcal{P}_m f_{\rm vert} h_{\rm crit} = \mathcal{K}(q_{\rm crit}) + q_{\rm crit}\,h_{\rm crit} \implies h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s) = \frac{\mathcal{K}\!\left(\frac{5}{4}-\frac{s}{2}\right)}{\frac{3}{2}\mathcal{P}_m f_{\rm vert} - \left(\frac{5}{4}-\frac{s}{2}\right)}. \tag{12}$$
A finite positive $h_{\rm crit}$ exists **if and only if** the **finite-thickness Prandtl-number floor** is satisfied:
$$\mathcal{P}_m f_{\rm vert} > \frac{5 - 2s}{6} \qquad \left(\frac{5}{6}\text{ for } s=0;\; \frac{2}{3}\text{ for } s=\frac{1}{2}\right). \tag{13}$$
This floor arises strictly from the $+q h$ radial-diffusion term in Eq. (7) and is absent in $h \to 0$ thin-disk theory.

### 3. Exact Solenoidal ($\nabla\cdot\mathbf{B}=0$) Flux Coherence Theorem

For any statistically homogeneous, isotropic, divergence-free 3D random magnetic field $\mathbf{B}(\mathbf{x})$ with 1D magnetic energy spectrum $E_M(k) \ge 0$ normalized to $\langle \mathbf{B}^2 \rangle = \int_0^\infty E_M(k)\,dk$ ($\langle B_z^2 \rangle = \frac{1}{3}\langle \mathbf{B}^2 \rangle$), the Fourier covariance is
$$\langle \tilde{B}_i(\mathbf{k})\tilde{B}_j^*(\mathbf{k}') \rangle = (2\pi)^3 \delta^{(3)}(\mathbf{k}-\mathbf{k}')\left(\delta_{ij} - \frac{k_i k_j}{k^2}\right)\frac{\pi^2 E_M(k)}{k^2}. \tag{14}$$
The net vertical flux through a circular disk of radius $R$ on $z = 0$ is
$$\Phi(R) = \int_{r \le R} B_z(x, y, 0)\,dx\,dy = \int \frac{d^3 k}{(2\pi)^3}\,\tilde{B}_z(\mathbf{k})\,\frac{2\pi R J_1(k_\perp R)}{k_\perp}, \qquad k_\perp = k\sin\theta.$$
Using $1 - k_z^2/k^2 = k_\perp^2/k^2$ cancels $k_\perp^2$ identically:
$$\langle \Phi(R)^2 \rangle = \pi^2 R^2 \int_0^\infty \frac{E_M(k)}{k^2}\,\mathcal{I}(k R)\,dk, \qquad \mathcal{I}(x) \equiv \int_0^\pi \sin\theta\,J_1^2(x\sin\theta)\,d\theta. \tag{15}$$
By the Gegenbauer–Watson identity $\int_0^{\pi/2}\sin\theta\,J_\nu^2(x\sin\theta)\,d\theta = \frac{1}{2x}\int_0^{2x} J_{2\nu}(t)\,dt$ ($\nu=1$) and the Bessel recurrence $J_2(t) = J_0(t) - 2 J_1'(t)$,
$$\mathcal{I}(x) = \frac{1}{x}\int_0^{2x} J_2(t)\,dt = \frac{1}{x}\left[\int_0^{2x} J_0(t)\,dt - 2 J_1(2x)\right], \tag{16}$$
proving the exact variance identity
$$\langle \Phi(R)^2 \rangle = \pi^2 R \int_0^\infty \frac{E_M(k)}{k^3}\left(\int_0^{2 k R} J_2(t)\,dt\right)dk. \tag{17}$$
Since $J_2(t) > 0$ on $(0, j_{2,1})$ ($j_{2,1} = 5.1356223018$) and oscillates with decaying amplitude thereafter, $\sup_{u \ge 0}\int_0^u J_2(t)\,dt = \int_0^{j_{2,1}} J_2(t)\,dt \equiv M_2 = 1.3736178055$, while $\mathcal{I}(x) \le x^2/3$ for all $x > 0$ and $\lim_{u\to\infty}\int_0^u J_2(t)\,dt = 1$. Defining the integral flux-correlation scale $\ell_\Phi \equiv [3\int_0^\infty k^{-3} E_M(k)\,dk / \int_0^\infty E_M(k)\,dk]^{1/3}$ ($\ell_\Phi = (6/11)^{1/3} k_0^{-1}$ for Kolmogorov $E_M \propto k^{-5/3}$ on $k \ge k_0$) yields both the exact small-scale asymptote $f_{\rm coh}(R) \sim (\ell_\Phi/R)^{3/2}$ and the universal spectrum-independent bound
$$f_{\rm coh}(R) \equiv \frac{\sqrt{\langle \Phi(R)^2 \rangle}}{\pi R^2 \sqrt{\langle B_z^2 \rangle}} \le \min\!\left(1,\; \sqrt{M_2}\left(\frac{\ell_\Phi}{R}\right)^{3/2}\right), \qquad \sqrt{M_2} = 1.1720144221. \tag{18}$$
Physically, by Stokes' theorem $\Phi(R) = \oint_{r=R} A_\phi R\,d\phi$, all interior closed loops cancel; only loops piercing the perimeter $2\pi R$ contribute, yielding $\sqrt{R/\ell_\Phi}\,\ell_\Phi^2 B \propto (\ell_\Phi/R)^{3/2} R^2 B$.

### 4. Audit and Withdrawal of Constant-$\dot{M}$ Thin-Disk Wind-Locked MAD Branch

Consider adding a two-sided magnetocentrifugal wind torque $T_m = \kappa_\phi B_z^2 R/(2\pi)$ (Cao & Spruit 2013) to MRI turbulence ($\alpha(\beta_z) = \alpha_0 + c_\alpha\beta_z^{-1/2}$, Salvesen et al. 2016) in a thin disk ($\Sigma = 2\rho H$):
$$|v_{\rm tot}| = \frac{3}{2}\alpha h^2 v_K + \frac{4\kappa_\phi}{\beta_z} h v_K, \qquad \mathcal{R}(\beta_z, h) = \mathcal{P}_m\!\left(\frac{3}{2} h + \frac{4\kappa_{\phi,\rm eff}}{\alpha(\beta_z)\beta_z}\right). \tag{19--20}$$
Locally, ignoring $\alpha_0$, the wind term exceeds $\mathcal{K}(5/4) = 1.4281$ below $\beta_{z,\rm crit}^{\rm wind} = [4\kappa_\phi\mathcal{P}_m/(c_\alpha\mathcal{K}(5/4))]^2 = 17.65$ ($\mathcal{P}_m=3, c_\alpha=2, \kappa_\phi=1$). However, steady mass conservation at fixed $\dot{M}$ imposes the global constraint
$$B_z(R)^2\left[\frac{3}{2}h\left(\alpha_0\beta_z + c_\alpha\beta_z^{1/2}\right) + 4\kappa_{\phi,\rm eff}\right] = \frac{2\dot{M} v_K(R)}{R^2} = \frac{3}{2}h\alpha_0\beta_{\rm visc} B_{\rm ext}^2\left(\frac{R}{r_{\rm out}}\right)^{-5/2}. \tag{21--22}$$
Because $\alpha_0\beta_z + c_\alpha\beta_z^{1/2} > 0$ for every $\beta_z > 0$, Eq. (22) imposes the **strict pointwise upper bound**
$$B_z(R) < B_{z,\max}^{\rm wind}(R) \equiv \sqrt{\frac{\dot{M} v_K(R)}{2\kappa_{\phi,\rm eff} R^2}} \propto R^{-5/4}. \tag{22a}$$
This directly explains both why the previous submission's claimed wind-locked MAD branch was spurious and why no physically valid ($\beta_z \ge 1, |v_r| < v_K$) upper branch exists in Eqs. (8, 20, 22):
1. **Spurious clipping in the previous solver:** At $h = 0.03, \alpha_0 = 0.02, c_\alpha = 2, \kappa_\phi = 1, \mathcal{P}_m = 3$ and $\beta_{\rm visc} = 200, 300, 500$ ($N=100$), setting $\mathcal{R} \approx 6.08$ gives $q > 5/4$, so $B_z^2$ outruns ${\rm RHS}_{22} \propto R^{-5/2}$ everywhere. The remainder ${\rm RHS}_{22}/B_z^2 - 4\kappa_{\phi,\rm eff}$ is negative in **all $100/100$ cells**; clipping it to $\approx 0$ and enforcing $\beta_z = \sqrt{u^4 + 1} \ge 1$ pinned $\beta_z = 1.000, \alpha = 2.020$ everywhere and caused ${\rm LHS}_{22}/{\rm RHS}_{22} \in [2.61, 5.43\times 10^4]$ ($\beta_{\rm visc}=200$), $[1.74, 3.62\times 10^4]$ ($\beta_{\rm visc}=300$), and $[1.04, 2.17\times 10^4]$ ($\beta_{\rm visc}=500$). The previously reported residual $< 2.5\times 10^{-15}$ tested only $\mathcal{R} = \mathcal{P}_m(\frac{3}{2}h + 4\kappa_{\phi,\rm eff}/2.02)$, not Eq. (22).
2. **Global unclipped breakdown:** Solving Eqs. (8, 20, 22) genuinely in $2N$ variables $(\ln\mathcal{R}, \ln\beta_z)$ **with zero clipping and no $\beta_z \ge 1$ floor** (enforcing $\max|{\rm LHS}_{22}-{\rm RHS}_{22}|/{\rm RHS}_{22} < 10^{-7}$) yields:
   - A valid weak-field **SANE branch** at $\beta_{\rm visc} = 300, 500, 1000$ ($\phi_{\rm BH} = 0.00810, 0.00627, 0.00443$; $\beta_{z,\min} = 9.39, 25.87, 96.58$; $\max|v_r|/v_K \le 9.69\times 10^{-4}$).
   - A formal unclipped **upper branch** that can respect Eq. (22a) ($B_z \propto R^{-5/4}$) at high enclosed flux only by sweeping flux into $r < r_{\rm in}$ so that the exterior field approaches a split monopole ($B_{R,s} \sim \Phi_{\rm BH}/(2\pi R^2) \propto R^{-2}$), forcing $\tan i = B_{R,s}/B_z \propto R^{-3/4}$ and $\mathcal{R} \propto R^{-3/4}$ to blow up inward. For $\beta_{\rm visc} = 300, 500, 1000$ ($N=100$), this drives $\beta_{z,\min} = 6.68\times 10^{-6}, 1.72\times 10^{-5}, 1.12\times 10^{-4} \ll 1$, $\alpha_{\max} = 774.1, 482.3, 189.1 \gg 1$, and super-Keplerian/superluminal inflow $\max(|v_r|/v_K) = 1.80\times 10^4, 6.98\times 10^3, 1.07\times 10^3 \gg 1$—and fails grid convergence ($\mathcal{R}_{\max}$ jumps from $2322.2$ at $N=100$ to $2862.9$ at $N=140$ at $\beta_{\rm visc}=300$). These states violate thin-disk hydrostatic balance, Keplerian rotation, MRI-turbulence validity, and Cao & Spruit's (2013) vertical-compression/radial-support limits ($\beta_z \gtrsim 1$). We therefore **withdraw** the wind-locked MAD branch and all thin-disk hysteresis claims completely.

### 5. In-Situ MRI Dynamo Closure, Equilibrium Ceiling, and Cyclic-Wave Attenuation

#### 5.1 Order-of-Magnitude Stochastic-EMF / Net-Flux MRI Closure (All 3 Runs of arXiv:2610.37758)
By Faraday's law around an annulus of radius $R$, the axisymmetric flux-generation rate $\dot{\psi} = \frac{R}{2\pi}\oint \mathcal{E}_\phi\,d\phi$ sums $N_\phi = 2\pi R / \ell_\phi$ independent azimuthal MRI cells of scale $\ell_\phi = \lambda_\phi h R$ and rms EMF $\mathcal{E}_{\phi,\rm rms} = c_{\mathcal{E}}\alpha_\nu c_s B_{\rm eq}$ ($B_{\rm eq} = \sqrt{8\pi P_{\rm gas}}$, $c_s = h R \Omega_K$), giving
$$\dot{\psi}_{\rm rms} = \sqrt{\frac{\lambda_\phi h}{2\pi}}\,c_{\mathcal{E}}\,\alpha_\nu h R^2 \Omega_K B_{\rm eq}. \tag{23}$$
Balancing a stochastic random walk of correlation time $\tau_c = c_\tau \Omega_K^{-1}$ against vertical potential-field diffusion over loop radial scale $\ell_R = \lambda_R R$ ($\tau_{\rm diff} = H \ell_R/\eta_t = \mathcal{P}_m \lambda_R / (\alpha_\nu h \Omega_K)$) yields $\psi_{\rm rms} = \sqrt{\tau_{\rm diff}\tau_c}\,\dot{\psi}_{\rm rms}$ and $\bar{B}_z \sim \psi_{\rm rms}/(\lambda_R R^2)$:
$$\beta_p^{-1/2} = \frac{\bar{B}_z}{B_{\rm eq}} = C_{\rm dyn}\,\mathcal{P}_m^{1/2}\,\alpha_\nu^{1/2}\,h, \qquad C_{\rm dyn} \equiv c_{\mathcal{E}}\sqrt{\frac{\lambda_\phi c_\tau}{2\pi \lambda_R}}. \tag{24}$$
Closing Eq. (24) with the net-vertical-flux MRI stress relation $\alpha_\nu = c_\alpha \beta_p^{-\gamma_\alpha}$ (Salvesen et al. 2016: $\gamma_\alpha = 0.53$, idealized $\gamma_\alpha = 0.50$) yields the power-law scalings
$$\beta_p(h) = \left(C_{\rm dyn}\sqrt{\mathcal{P}_m c_\alpha}\,h\right)^{-\frac{2}{1-\gamma_\alpha}}, \qquad \alpha_\nu(h) = c_\alpha\left(C_{\rm dyn}\sqrt{\mathcal{P}_m c_\alpha}\,h\right)^{\frac{2\gamma_\alpha}{1-\gamma_\alpha}}, \qquad |v_{\rm acc}(h)| = \frac{3}{2}\alpha_\nu(h) h^2 v_K \propto h^{\frac{2}{1-\gamma_\alpha}}. \tag{25}$$
For $\gamma_\alpha = 0.50$ ($0.53$), Eq. (25) predicts $\beta_p^{-1} \propto h^4$ ($h^{4.26}$), $\alpha_\nu \propto h^2$ ($h^{2.26}$), and $|v_{\rm acc}|/v_K \propto h^4$ ($h^{4.26}$), comparable in slope to the empirical scalings $\beta_p^{-1} \propto h^{4.5}$, $\alpha_\nu \propto h^{2.5}$, $v_{\rm acc}/v_K \propto h^{3.5}$ (including vertical turbulent torques) reported in arXiv:2610.37758.

Testing Eq. (24) against **all three** 3D GRMHD runs of Jacquemin-Ide et al. (Oct 2026, arXiv:2610.37758; $\mathcal{P}_m = 3$):
- $h/r \sim 0.3$ (Sec. 3.2/3.3: $\alpha_\nu = 0.13, \beta_p = 300$): $C_{\rm dyn} = 0.3082$, $\alpha_\nu \beta_p^{1/2} = 2.2517$.
- $h/r = 0.2$ (Sec. 3.2/3.3: $\alpha_\nu = 0.02, \beta_p = 7\times 10^3$): $C_{\rm dyn} = 0.2440$, $\alpha_\nu \beta_p^{1/2} = 1.6733$. Using Sec. 6.1's $\alpha_\nu = 0.03$ with $\beta_p = 7\times 10^3$ gives $C_{\rm dyn} = 0.1992$ ($\alpha_\nu\beta_p^{1/2} = 2.5100$); using Sec. 6.1's rounded $\beta_p^{-1} = 10^{-4}$ ($\beta_p = 10^4$) with $\alpha_\nu = 0.03$ gives $C_{\rm dyn} = 0.1667$.
- $h/r = 0.1$ (Sec. 3.2/3.3: $\alpha_\nu = 0.008, \beta_p = 4\times 10^4$): $C_{\rm dyn} = 0.3227$, $\alpha_\nu \beta_p^{1/2} = 1.6000$.

Two important limitations follow directly from including $h/r = 0.2$:
1. $C_{\rm dyn}$ is **not** strictly invariant: it exhibits a $27.0\%$ peak-to-peak spread ($0.2440\text{--}0.3227$) under Sec. 3.2/3.3 values, increasing to $44.6\%$ ($0.1992\text{--}0.3227$) under Sec. 6.1's $\alpha_\nu = 0.03$. This scatter is physically expected given the differing initial conditions in arXiv:2610.37758 (adiabatic torus at $h=0.3$ vs cooled disks at $h=0.2, 0.1$), the transition to vertically stratified/magnetically elevated atmospheric dynamos at $h \le 0.2$, the $h$-dependent loop correlation length $l_\phi \sim h/f_\phi$ (Appendix A of arXiv:2610.37758), and marginal mean-field MRI resolution ($Q_\theta^{\rm Jann} \sim 1.2$) at $h=0.1$.
2. When $(C_{\rm dyn}, c_\alpha)$ are fitted solely to the $h=0.3$ and $h=0.1$ runs ($C_{\rm dyn} = 0.3155, c_\alpha = 1.9258$), the out-of-sample prediction at $h=0.2$ is $\beta_p = 1891$ ($\gamma_\alpha=0.50$) or $2127$ ($\gamma_\alpha=0.53$)—a factor of **$3.70\times$ or $3.29\times$ too low** compared to $\beta_p \sim 7\times 10^3$. Fitting $(C_{\rm dyn}, c_\alpha)$ empirically across **all three** Sec. 3.2/3.3 runs in log space gives $C_{\rm dyn} = 0.2895$ (arithmetic mean $0.2916$) and $c_\alpha = 1.8200$ ($\gamma_\alpha = 0.50$; $2.3405$ for $\gamma_\alpha = 0.53$), yielding $\beta_p^{\rm pred} = 589.5, 2984.3, 47748.7$ (ratios $1.96, 0.43, 1.19$ to $300, 7000, 40000$) and $\alpha_\nu^{\rm pred} = 0.0750, 0.0333, 0.0083$ (for $\gamma_\alpha=0.53$: $\beta_p^{\rm pred} = 518.7, 2912.1, 55614.4$, ratios $1.73, 0.42, 1.39$). Eq. (24)–(25) is therefore an **order-of-magnitude** analytical closure accurate to factors of $\sim 2\text{--}2.3\times$ (3-run fit) or $\sim 3.3\text{--}3.7\times$ out of sample, not a precision invariant.

#### 5.2 Strictly Positive Green's-Function Equilibrium Ceiling and Consistent-$f_{\rm vert}$ Accumulation Timescale
For an internal dynamo source ring at $R_0$ ($B_{\rm ext}=0$), inward of $R_0$ the homogeneous steady equation matches Eq. (1), so loop capture scales as $\psi(r_{\rm in})/\psi(R_0) \propto (r_{\rm in}/R_0)^{2-q(\mathcal{R}, h)}$ (verified to ratio $0.67\text{--}0.73$). For the conservative upwind finite-volume discretization (`D1_up`, `L_rd`, enforcing zero radial diffusive flux across $r_{\rm in}, r_{\rm out}$), we verify strict positivity of the discrete Green's function $\mathcal{G}_\psi(r_{\rm in}; R_0) > 0$ at every cell $R_0 \in [r_{\rm in}, r_{\rm out}]$. By the triangle inequality,
$$|\psi(r_{\rm in})| \le \int_{r_{\rm in}}^{r_{\rm out}} \mathcal{G}_\psi(r_{\rm in}; R_0)\,R_0|\bar{\mathcal{E}}_{\phi,\rm dyn}(R_0)|\,dR_0. \tag{26}$$
Setting the effective steady dynamo EMF sustaining $\bar{B}_z = B_{\rm eq}\beta_p^{-1/2}$ against vertical diffusion to $(H/\eta_\psi) R \bar{\mathcal{E}}_{\phi,\rm dyn} = R\bar{B}_z(R)$ and using mass conservation $\dot{M}(R) = 4\pi H R \rho (\frac{3}{2}\alpha_\nu h^2 v_K)$ gives
$$R\bar{B}_z(R) = \sqrt{\frac{4}{3\alpha_\nu\beta_p h}}\,\frac{\sqrt{\dot{M}_{\rm BH} r_g^2 c}}{r_g}\left(\frac{R}{r_g}\right)^{-1/4}\left(\frac{R}{r_{\rm in}}\right)^{s/2} = 2\,C_{\rm dyn}\sqrt{\frac{\mathcal{P}_m h}{3}}\,\frac{\sqrt{\dot{M}_{\rm BH} r_g^2 c}}{r_g}\left(\frac{R}{r_g}\right)^{-1/4}\left(\frac{R}{r_{\rm in}}\right)^{s/2}, \tag{26a}$$
in which **$\alpha_\nu$ and $c_\alpha$ cancel identically** via Eq. (24). Because the Green's-function integrand scales as $R_0^{\Delta - 1}\,dR_0$, the steady-state coherent dynamo ceiling $\phi_{\rm BH}^{\rm dyn, max}(h)$ is governed by the **same critical exponent $\Delta$**:
- We evaluate $\phi_{\rm BH}^{\rm dyn, max}(h)$ with **both** the strictly positive conservative upwind-FV operator (exact upper bound under zero radial diffusive leakage at $r_{\rm in}$) and the centered open-boundary operator (allowing diffusive leakage across $r_{\rm in}$, which is $\sim 0.5\text{--}0.9\times$ the zero-leakage FV ceiling).
- On $[2, 2000]\,r_g$ with $C_{\rm dyn} = 0.2895$, subcritical thin disks ($h = 0.03, 0.10$) remain far below MAD in all cases: at baseline **$f_{\rm vert} = 1$**, $\phi_{\rm BH}^{\rm dyn, max} \le 0.64\text{--}0.89$ ($h=0.03$) and $1.39\text{--}2.53$ ($h=0.10$) across $s \in [0, 0.5]$; even at **$f_{\rm vert} = 2, s = 0.5$**, $\phi_{\rm BH}^{\rm dyn, max} \le 1.07$ ($h=0.03$) and $5.67$ ($h=0.10$), far below $\phi_{\rm MAD} = 20$ or $50$.
- For supercritical thick disks ($\Delta > 0$), $\phi_{\rm BH}^{\rm dyn, max}$ grows with outer radial extent $r_{\rm out}/r_{\rm in}$ as $(r_{\rm out}/r_{\rm in})^\Delta$ and exceeds $\phi_{\rm MAD} = 50$ only when **both** $\Delta > 0$ **and** the radial extent $r_{\rm out}$ is sufficiently large (e.g., M87* and Sgr A* exceed $50$ even at $f_{\rm vert}=1$ because $r_B \sim 4\text{--}5.5\times 10^5\,r_g$, whereas a compact $r_{\rm tr} = 50\,r_g$ hot flow at $h=0.35, s=0.3$ reaches only $3.86$ open / $7.54$ FV at $f_{\rm vert}=1$).

For a localized dynamo source at $R_0$ advected inward at $|v_\psi| = \frac{3}{2} f_{\rm vert}\alpha_\nu h^2 v_K$, the single-radius accumulation timescale to reach target $\phi_{\rm MAD}$ is
$$\frac{t_{\rm MAD}^{\rm dyn}(R_0)}{r_g/c} = \frac{\Phi_{\rm MAD}}{2\pi R_0 |v_\psi(R_0)| \bar{B}_z(R_0) (r_{\rm in}/R_0)^{2-q}} = \frac{\phi_{\rm MAD}}{2\pi\sqrt{3}\,f_{\rm vert}}\frac{\beta_p(h)^{1/2}}{\alpha_\nu(h)^{1/2} h^{3/2}}\left(\frac{R_0}{r_g}\right)^{3/4}\left(\frac{R_0}{r_{\rm in}}\right)^{2 - q(\mathcal{R}, h) - \frac{s}{2}}, \tag{27}$$
in which $\dot{M}_{\rm BH}$ cancels identically and $f_{\rm vert}$ enters consistently in both the denominator and $q(\frac{3}{2}\mathcal{P}_m f_{\rm vert} h, h)$.

Comparing Eq. (27) ($R_0 = 20\,r_g, r_{\rm in} = 2\,r_g, s = 0$, 3-run log-fit, $\gamma_\alpha = 0.50$) against arXiv:2610.37758 with **one consistent choice of $f_{\rm vert}$** across all three runs:
- In arXiv:2610.37758, **only $h/r \sim 0.3$ reaches MAD during the simulation** ($t \simeq 2\times 10^4\,r_g/c$ at $\phi_{\rm MAD} = 50$). Neither $h/r = 0.2$ (reaching $\phi_{\rm BH} \sim 5$ over $t \le 4\times 10^4\,r_g/c$) nor $h/r = 0.1$ (reaching $\phi_{\rm BH} \sim 0.02\text{--}0.03$) approaches MAD; the paper's $t_{\rm MAD} \sim 7\times 10^5\,r_g/c$ ($h/r=0.2$, $\phi_{\rm MAD}=50$) and $t_{\rm MAD} \sim 10^8\,r_g/c$ ($h/r=0.1$, **using $\phi_{\rm MAD} = 20$**) are **extrapolated order-of-magnitude estimates** from advection-only radial flux-reservoir fits $t_{\rm MAD} \sim \hat{v}^{-1}(\phi_{\rm MAD}/a_\phi)^{3/(2\xi)}$.
- At **baseline $f_{\rm vert} = 1$** uniformly: Eq. (27) gives $2.19\times 10^5\,r_g/c$ ($h=0.3$, $11\times$ longer than measured $2\times 10^4$), $2.36\times 10^6\,r_g/c$ ($h=0.2$, $3.4\times$ longer than extrapolated $7\times 10^5$), and $4.74\times 10^7\,r_g/c$ ($h=0.1$ with $\phi_{\rm MAD}=20$, $2.1\times$ shorter than extrapolated $10^8$; or $1.19\times 10^8\,r_g/c$ at $\phi_{\rm MAD}=50$). (With $\gamma_\alpha=0.53$: $1.93\times 10^5$, $2.31\times 10^6$, and $5.52\times 10^7\,r_g/c$.)
- At **sensitivity $f_{\rm vert} = 2$** uniformly: Eq. (27) gives $3.60\times 10^4\,r_g/c$ ($h=0.3$, $1.8\times$ measured), $3.65\times 10^5\,r_g/c$ ($h=0.2$, $0.52\times$ extrapolated), and $9.22\times 10^6\,r_g/c$ ($h=0.1$ with $\phi_{\rm MAD}=20$, $11\times$ shorter than extrapolated $10^8$; or $2.30\times 10^7\,r_g/c$ at $\phi_{\rm MAD}=50$).
- Thus, at any single fixed $f_{\rm vert}$, our fixed-$R_0 = 20\,r_g$ estimate captures a $\sim 220\text{--}260\times$ steepening ($\sim 540\text{--}640\times$ at fixed $\phi_{\rm MAD}=50$) between $h=0.3$ and $h=0.1$, smaller than the paper's $\sim 5000\times$ jump because arXiv:2610.37758's extrapolation moves the required source radius outward from $r_{\rm MAD}^{\rm min} \simeq 110\,r_g$ ($h=0.3$) to $140\,r_g$ ($h=0.2$) to $1200\,r_g$ ($h=0.1$) without diffusive losses—whereas our Eq. (26) ceiling indicates that turbulent diffusion caps $h=0.1$ steady-state horizon flux at $\phi_{\rm BH}^{\rm dyn, max} \le 1.4\text{--}5.7 \ll 20$, casting doubt on whether flux from $r \sim 1200\,r_g$ can survive to the horizon at $h=0.1$.

#### 5.3 Cyclic Dynamo-Wave Diffusive Annihilation
In Jacquemin-Ide et al. (Dec 2026, arXiv:2612.27359), the thin runs ($h/r = 0.1, 0.2$) exhibit coherent butterfly dynamo waves with period $P_{\rm dyn} \sim 10\,P_{\rm orb}$ ($\omega_{\rm dyn} = 0.1\,\Omega_K$), while $h/r \sim 0.3$ exhibits much less coherent, faster cycles ($P_{\rm dyn} \sim 1.6\,P_{\rm orb}$, $\omega_{\rm dyn} \simeq 0.625\,\Omega_K$). Setting $\psi(R, t) = \mathrm{Re}[\hat{\psi}(R) e^{-i\omega_{\rm dyn} t}]$ in Eq. (1) adds $-i\omega_{\rm dyn}\frac{H(R)}{\eta_\psi(R)}\hat{\psi}$ to the operator. Advection maps temporal reversals to radial wavenumber $k_R = \omega_{\rm dyn}/|v_\psi|$, for which exterior vacuum potential decay ($B_{R,s} \sim B_z$) damps waves at rate $\gamma_{\rm diff} = (\eta_\psi/H) k_R = \omega_{\rm dyn}/\mathcal{R}$, giving one-$e$-fold attenuation exponent
$$\Gamma_{\rm wave}(h) = \frac{\omega_{\rm dyn} \eta_\psi R}{H |v_\psi|^2} = \frac{4}{9}\,\frac{\omega_{\rm dyn}/\Omega_K}{\mathcal{P}_m f_{\rm vert}^2 \alpha_\nu(h)\, h^3} \propto h^{-\frac{3-\gamma_\alpha}{1-\gamma_\alpha}} \quad (= h^{-5}\text{ to }h^{-5.26}). \tag{28}$$
Solving the complex time-harmonic Biot–Savart BVP at controlled fiducial frequency $\omega_{\rm dyn} = 0.1\,\Omega_K(R_0)$ ($R_0 = 20\,r_g$) confirms a sharp diffusive cliff:
- At baseline **$f_{\rm vert} = 1$**: AC/DC inward flux transmission collapses by **$126\times$**, from $71.0\%$ ($h=0.3, \alpha_\nu=0.13$) to $0.74\%$ ($h=0.2, \alpha_\nu=0.02$; $0.64\%$ at $\alpha_\nu=0.03$) and $0.56\%$ ($h=0.1, \alpha_\nu=0.008$).
- At sensitivity **$f_{\rm vert} = 2$**: AC/DC collapses by **$425\times$**, from $84.8\%$ ($h=0.3$) to $0.42\%$ ($h=0.2, \alpha_\nu=0.02$; $1.39\%$ at $\alpha_\nu=0.03$) and $0.20\%$ ($h=0.1$).
- Notably, evaluating the shorter $P_{\rm dyn} = 1.6\,P_{\rm orb}$ cycle at $h=0.3$ gives AC/DC $= 1.55\%$ ($f_{\rm vert}=1$) and $6.16\%$ ($f_{\rm vert}=2$), confirming that even in thick disks MAD formation relies on the non-periodic / irregular low-frequency polarity component observed in Liska et al. (2020) and arXiv:2612.27359.

### 6. Fundamental Poloidal-Flux Bounds for Radiation-Driven Batteries

In an accretion flow illuminated by luminosity $L = \ell_{\rm Edd} L_{\rm Edd}$ ($L_{\rm Edd} = 4\pi G M m_p c / \sigma_T$), Poynting–Robertson / anisotropic radiation drag on orbiting electrons induces an azimuthal battery electric field (Contopoulos & Kazanas 1998; Vyas & Pe'er 2026)
$$E_{\phi,\rm PR}(r) = \xi_{\rm geom}\frac{\sigma_T L}{4\pi e r^2 c}\frac{v_\phi}{c} = \xi_{\rm geom}\frac{m_p c^2}{e r_g}\,\ell_{\rm Edd}\left(\frac{r}{r_g}\right)^{-5/2}, \tag{29}$$
where $\xi_{\rm geom} \le O(1)$ (or modestly above unity near a compact Doppler-boosted corona) parameterizes radiation anisotropy and optical depth. Keplerian shear ($\partial_t B_\phi = -\frac{3}{2}\Omega B_r$) amplifies *toroidal* $B_\phi$ only and contributes zero net poloidal flux in Eq. (1). By Faraday's law, the ideal poloidal flux generation rate is **independent of black-hole mass $M_{\rm BH}$**:
$$\left|\dot{\Phi}_{\rm PR}(r)\right| = 2\pi r c \left|E_{\phi,\rm PR}(r)\right| = \xi_{\rm geom}\,\dot{\Phi}_0\,\ell_{\rm Edd}\left(\frac{r}{r_g}\right)^{-3/2}, \qquad \dot{\Phi}_0 \equiv \frac{2\pi m_p c^3}{e} = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}. \tag{30}$$
Normalizing $\Phi_{\rm MAD} = \phi_{\rm MAD}\sqrt{\dot{m}\dot{M}_{\rm Edd} r_g^2 c} \propto M_{\rm BH}^{3/2}\dot{m}^{1/2}$ ($\dot{M}_{\rm Edd} = L_{\rm Edd}/(\eta_{\rm rad} c^2)$, $\sigma_T = \frac{8\pi}{3} r_e^2$) by $|\dot{\Phi}_{\rm PR}(r_{\rm bat})|$ gives the closed-form ideal minimum MAD formation time
$$\frac{t_{\rm MAD}^{\rm PR, min}}{r_g/c} = \frac{\Phi_{\rm MAD}}{\left|\dot{\Phi}_{\rm PR}(r_{\rm bat})\right|(r_g/c)} = \frac{\phi_{\rm MAD}}{\pi\xi_{\rm geom}}\sqrt{\frac{3}{8\eta_{\rm rad}}}\left(\frac{m_e}{m_p}\right)^{1/2}\left(\frac{r_g}{r_e}\right)^{1/2}\frac{\dot{m}^{1/2}}{\ell_{\rm Edd}}\left(\frac{r_{\rm bat}}{r_g}\right)^{3/2} \propto M_{\rm BH}^{3/2}. \tag{31}$$
At $\ell_{\rm Edd} = \dot{m} = 1, r_{\rm bat} = 6\,r_g, \xi_{\rm geom} = 1, \eta_{\rm rad} = 0.1$, $t_{\rm MAD}^{\rm PR, min}$ exceeds $t_{\rm Salpeter} = 45\,\text{Myr}$ for $M_{\rm BH} > 1.124\times 10^7\,M_\odot$ and $t_{\rm Hubble} = 13.8\,\text{Gyr}$ for $M_{\rm BH} > 5.111\times 10^8\,M_\odot$. Directly checking Vyas & Pe'er's (2026) $10\,M_\odot$ compact-corona benchmark ($\ell_{\rm Edd} = 1, r_{\rm bat} = 3\,r_g, t = 1\,\text{s}, \eta = 0$) gives $\Phi_{\rm PR}(1\,\text{s}) = 1.13\times 10^{17}\,\text{G cm}^2$, or mean poloidal field $\langle B_p \rangle = 1.84\times 10^3\,\text{G}$—matching their radiation-dominated $B_r \sim 10^3\text{--}10^4\,\text{G}$ (which Keplerian shear winds into $B_\phi \sim 10^7\text{--}10^8\,\text{G}$)—while remaining $7.50\times 10^{-6}$ of $\Phi_{\rm MAD}(\dot{m}=0.1)$.

Once MRI turbulent resistivity $\eta_\psi = \alpha h^2 R v_K / \mathcal{P}_m$ operates, steady-state Eq. (8) with $\mathcal{E}_{\phi,\rm src} = c E_{\phi,\rm PR}(R)$ reduces on $r = R/r_g \in [2, 2000]$ to the dimensionless BVP
$$r\,b_{r,s} - \mathcal{R}\frac{d\tilde{\psi}}{dr} - h r^2\frac{d}{dr}\!\left(\frac{1}{r}\frac{d\tilde{\psi}}{dr}\right) = \frac{1}{r}, \qquad \Phi_{\rm eq}^{\rm PR}(r_{\rm in}) = \tilde{\psi}(r_{\rm in})\,\frac{\mathcal{P}_m \xi_{\rm geom}\ell_{\rm Edd}}{\alpha h}\,\dot{\Phi}_0\,\frac{r_g}{c}. \tag{32}$$
Numerical solution yields $\tilde{\psi}(2 r_g) \in [0.387, 0.391]$ at baseline $f_{\rm vert} = 1$ ($[0.421, 0.559]$ at $f_{\rm vert} = 2$), capping $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 3.94\times 10^{-7}$ ($4.26\times 10^{-7}$ at $f_{\rm vert}=2$) in BHXRBs, $\le 1.50\times 10^{-10}$ in Eddington quasars, $1.53\times 10^{-16}$ in Sgr A*, and $3.74\times 10^{-16}$ in M87*.

## Verification

`verify.py` (Python 3 + `numpy` + `scipy` only, zero network access, runtime 6.23 s) independently verifies every analytical identity, BVP solution, unclipped audit, 3-run dynamo calibration, and consistent-$f_{\rm vert}$ benchmark number:
- **Block 1:** Exact Hankel duality $\mathcal{K}(q)\mathcal{K}(2-q) = 1$ to $< 10^{-14}$, closed-form $h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s)$ and Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$, finite-domain elliptic-integral Biot–Savart BVP accuracy $|q_{\rm BVP} - q| \le 1.3\times 10^{-3}$, and monotone grid convergence ($N = 80, 140, 220$).
- **Block 2:** Exact Bessel reduction $\mathcal{I}(x) = x^{-1}\int_0^{2x} J_2(t)\,dt$ to $< 10^{-10}$, universal solenoidal constant $M_2 = 1.3736178055$, and Kolmogorov-spectrum coherence bound.
- **Block 3:** Explicit audit confirming the previously clipped upper branch violates Eq. (22) in $100/100$ cells (${\rm LHS}_{22}/{\rm RHS}_{22} \in [1.044, 5.434\times 10^4]$), followed by a genuine unclipped $2N$ solve ($\max|{\rm LHS}_{22}-{\rm RHS}_{22}|/{\rm RHS}_{22} < 10^{-7}$) confirming the valid SANE branch ($\phi_{\rm BH} \le 0.0081$) and proving that the formal unclipped upper root violates thin-disk validity ($\beta_{z,\min} < 2\times 10^{-4}, \alpha_{\max} > 189, |v_r|/v_K > 10^3$) and fails grid convergence ($N=100$ vs $N=140$).
- **Block 4:** All three runs ($h/r = 0.3, 0.2, 0.1$) of arXiv:2610.37758 (including both $\alpha_\nu = 0.02$ and $0.03$ at $h=0.2$), explicit out-of-sample test of the 2-run fit at $h=0.2$ ($3.70\times$ / $3.29\times$ too low), 3-run log-mean calibration ($C_{\rm dyn}=0.2895$), consistent-$f_{\rm vert}$ timescale comparison ($f_{\rm vert}=1$ and $2$ uniformly, noting extrapolated vs measured $t_{\rm MAD}$ and $\phi_{\rm MAD}=20$ at $h=0.1$), strict positivity of the conservative upwind-FV Green's function $\mathcal{G}_\psi > 0$, operator-consistent distributed dynamo ceilings (both open-boundary centered and strictly positive upwind-FV), and complex frequency-domain cyclic-wave attenuation at $f_{\rm vert}=1$ and $2$.
- **Block 5:** Exact algebraic identity for $t_{\rm MAD}^{\rm PR, min}$ to $< 10^{-12}$, Salpeter/Hubble mass cutoffs, direct Vyas & Pe'er (2026) cross-check, and steady turbulent PR Biot–Savart BVP bounds at both $f_{\rm vert}=1$ and $2$.
- **Block 6:** Full-range unified astrophysical benchmarks (M87*, Sgr A*, GX 339-4 Hard & Soft, Luminous Quasar) evaluated uniformly at baseline $f_{\rm vert} = 1$ and sensitivity $f_{\rm vert} = 2$, asserting every revised verdict (including M87* external advection failure at $f_{\rm vert}=1, B_{\rm obs}=100\,\mu\text{G}$, GX 339-4 hard-state dynamo ceiling $\ll 50$ on $[2, 50]\,r_g$, and GX 339-4 radial-extent threshold $r_{\rm tr}^{\rm min}$).

Exact verbatim output of `python3 /workspace/submission/PC-000082/verify.py`:

```text
==============================================================================
PC-000082 VERIFICATION SUITE (REVISED)
==============================================================================

[BLOCK 1] HANKEL DUALITY, FINITE-THICKNESS DISPERSION & LINEAR BIOT-SAVART BVP
  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].
  K(1) = 1.00000000, K(5/4) = 1.42812529
  h_crit(Pm=3.0, f_vert=1.0, s=0.0) = 0.4394 (q=1.250000)
  h_crit(Pm=3.0, f_vert=1.0, s=0.3) = 0.3381 (q=1.100000)
  h_crit(Pm=3.0, f_vert=1.0, s=0.5) = 0.2857 (q=1.000000)
  h_crit(Pm=3.0, f_vert=2.0, s=0.0) = 0.1843 (q=1.250000)
  h_crit(Pm=3.0, f_vert=2.0, s=0.3) = 0.1455 (q=1.100000)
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

[BLOCK 3] UNCLIPPED AUDIT OF WIND-COUPLED THIN-DISK BVP (EQ. 22 BREAKDOWN)
  Local wind-ignition scale beta_(z,crit)^wind = 17.65 (local scaling only)
  [3a] Audit of previously clipped upper-branch operator (N=100):
    beta_visc= 200: clipped in 100/100 cells, bz=1.000, alpha=2.020, LHS_22/RHS_22 in [2.609, 5.434e+04] (INVALID)
    beta_visc= 300: clipped in 100/100 cells, bz=1.000, alpha=2.020, LHS_22/RHS_22 in [1.739, 3.622e+04] (INVALID)
    beta_visc= 500: clipped in 100/100 cells, bz=1.000, alpha=2.020, LHS_22/RHS_22 in [1.044, 2.173e+04] (INVALID)
  [3b] Genuine UNCLIPPED 2N solve (max |LHS_22 - RHS_22|/RHS_22 < 1e-7):
    SANE  beta_visc=1000: phi=0.00443, bz_min=96.58, max(vr/vk)=3.04e-04, eq22_err=1.5e-09 [VALID]
    SANE  beta_visc= 500: phi=0.00627, bz_min=25.87, max(vr/vk)=5.66e-04, eq22_err=2.6e-08 [VALID]
    SANE  beta_visc= 300: phi=0.00810, bz_min= 9.39, max(vr/vk)=9.69e-04, eq22_err=2.5e-10 [VALID]
    UPPER beta_visc= 300: phi= 3365.8, bz_min=6.68e-06, alpha_max= 774.1, max(vr/vk)=1.80e+04, eq22_err=3.9e-08 [UNPHYSICAL]
    UPPER beta_visc= 500: phi= 2098.3, bz_min=1.72e-05, alpha_max= 482.3, max(vr/vk)=6.98e+03, eq22_err=1.9e-10 [UNPHYSICAL]
    UPPER beta_visc=1000: phi=  824.5, bz_min=1.12e-04, alpha_max= 189.1, max(vr/vk)=1.07e+03, eq22_err=2.1e-10 [UNPHYSICAL]
    Grid sensitivity (beta_visc=300): N=100 R_max=2322.2 (vr/vk=1.80e+04) vs N=140 R_max=2862.9 (vr/vk=2.73e+04) -> non-converged; wind-locked MAD WITHDRAWN.

[BLOCK 4] IN-SITU MRI DYNAMO (ALL 3 RUNS OF arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING
  C_dyn(h=0.3, a=0.13,  bp=300)   = 0.3082
  C_dyn(h=0.2, a=0.02,  bp=7e3)   = 0.2440  [Sec 3.2/3.3]
  C_dyn(h=0.2, a=0.03,  bp=7e3)   = 0.1992  [Sec 6.1 alpha=0.03, Sec 3.2 bp=7e3]
  C_dyn(h=0.2, a=0.03,  bp=1e4)   = 0.1667  [Sec 6.1 rounded bp^-1=1e-4]
  C_dyn(h=0.1, a=0.008, bp=4e4)   = 0.3227
  2-run fit (h=0.3, 0.1; C_dyn=0.3155, c_alpha=1.9258) out-of-sample test at h=0.2:
    gamma_alpha=0.50: pred beta_p=1890.8 vs sim 7000 (factor 3.70x too low)
    gamma_alpha=0.53: pred beta_p=2126.5 vs sim 7000 (factor 3.29x too low)
  3-run calibration (Sec 3.2/3.3): C_dyn_geom=0.2895 (mean=0.2916, peak-to-peak spread=27.0% [a02=0.02] / 44.6% [a02=0.03])
    c_alpha_geom(gamma=0.50)=1.8200, c_alpha_geom(gamma=0.53)=2.3405
  3-run closure [gamma_alpha=0.50 [3-run log-fit]]:
    h=0.3: alpha=0.0750 (sim=0.130), beta_p=  589.5 (sim=  300.0, ratio=1.96) | t_MAD(f=1)=2.19e+05, t_MAD(f=2)=3.60e+04 vs 2.0e+04 [measured MAD (phi=50)] | Gamma_w(f=1/2)=7.3/1.8
    h=0.2: alpha=0.0333 (sim=0.020), beta_p= 2984.3 (sim= 7000.0, ratio=0.43) | t_MAD(f=1)=2.36e+06, t_MAD(f=2)=3.65e+05 vs 7.0e+05 [extrapolated (phi=50)] | Gamma_w(f=1/2)=55.6/13.9
    h=0.1: alpha=0.0083 (sim=0.008), beta_p=47748.7 (sim=40000.0, ratio=1.19) | t_MAD(f=1)=4.74e+07, t_MAD(f=2)=9.22e+06 vs 1.0e+08 [extrapolated (phi=20)] [phi=50: f1=1.19e+08, f2=2.30e+07] | Gamma_w(f=1/2)=1778.7/444.7
  3-run closure [gamma_alpha=0.53 [3-run log-fit]]:
    h=0.3: alpha=0.0852 (sim=0.130), beta_p=  518.7 (sim=  300.0, ratio=1.73) | t_MAD(f=1)=1.93e+05, t_MAD(f=2)=3.17e+04 vs 2.0e+04 [measured MAD (phi=50)] | Gamma_w(f=1/2)=6.4/1.6
    h=0.2: alpha=0.0341 (sim=0.020), beta_p= 2912.1 (sim= 7000.0, ratio=0.42) | t_MAD(f=1)=2.31e+06, t_MAD(f=2)=3.56e+05 vs 7.0e+05 [extrapolated (phi=50)] | Gamma_w(f=1/2)=54.2/13.6
    h=0.1: alpha=0.0072 (sim=0.008), beta_p=55614.4 (sim=40000.0, ratio=1.39) | t_MAD(f=1)=5.52e+07, t_MAD(f=2)=1.07e+07 vs 1.0e+08 [extrapolated (phi=20)] [phi=50: f1=1.38e+08, f2=2.68e+07] | Gamma_w(f=1/2)=2071.7/517.9
  Strict positivity of conservative upwind-FV Green's function G_psi(r_in; R_0) > 0 verified.
  Ring capture (R_eff=0.45, h=0.1, q=0.443): psi(r_in)/psi(R0)=3.8460e-03, (r_in/R0)^(2-q)=5.2903e-03, ratio=0.727
  Ring capture (R_eff=1.35, h=0.3, q=1.029): psi(r_in)/psi(R0)=2.5415e-02, (r_in/R0)^(2-q)=3.8031e-02, ratio=0.668
  Ring capture (R_eff=2.00, h=0.3, q=1.324): psi(r_in)/psi(R0)=7.0682e-02, (r_in/R0)^(2-q)=1.0277e-01, ratio=0.688
  Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g (3-run C_dyn=0.2895):
    (f_vert=1, s=0.0, h_crit=0.4394) open: h=0.03: 0.64, h=0.10: 1.39, h=0.20: 2.66, h=0.30: 4.55, h=0.35: 5.79
    (f_vert=1, s=0.0, h_crit=0.4394) FV>0: h=0.03: 0.72, h=0.10: 1.82, h=0.20: 3.97, h=0.30: 7.48, h=0.35: 9.93
    (f_vert=1, s=0.3, h_crit=0.3381) open: h=0.03: 0.73, h=0.10: 1.67, h=0.20: 3.61, h=0.30: 7.00, h=0.35: 9.39
    (f_vert=1, s=0.3, h_crit=0.3381) FV>0: h=0.03: 0.81, h=0.10: 2.19, h=0.20: 5.43, h=0.30:11.72, h=0.35:16.51
    (f_vert=1, s=0.5, h_crit=0.2857) open: h=0.03: 0.80, h=0.10: 1.94, h=0.20: 4.61, h=0.30: 9.79, h=0.35:13.62
    (f_vert=1, s=0.5, h_crit=0.2857) FV>0: h=0.03: 0.89, h=0.10: 2.53, h=0.20: 6.98, h=0.30:16.65, h=0.35:24.43
    (f_vert=2, s=0.0, h_crit=0.1843) open: h=0.03: 0.74, h=0.10: 2.45, h=0.20: 8.65, h=0.30:19.58, h=0.35:25.83
    (f_vert=2, s=0.0, h_crit=0.1843) FV>0: h=0.03: 0.82, h=0.10: 3.06, h=0.20:11.97, h=0.30:30.12, h=0.35:41.94
    (f_vert=2, s=0.4, h_crit=0.1348) open: h=0.03: 0.91, h=0.10: 3.89, h=0.20:19.55, h=0.30:51.69, h=0.35:71.06
    (f_vert=2, s=0.4, h_crit=0.1348) FV>0: h=0.03: 1.01, h=0.10: 4.92, h=0.20:28.17, h=0.30:84.52, h=0.35:123.60
    (f_vert=2, s=0.5, h_crit=0.1250) open: h=0.03: 0.96, h=0.10: 4.47, h=0.20:24.53, h=0.30:67.04, h=0.35:92.93
    (f_vert=2, s=0.5, h_crit=0.1250) FV>0: h=0.03: 1.07, h=0.10: 5.67, h=0.20:35.73, h=0.30:111.25, h=0.35:164.30
  Cyclic dynamo-wave BVP (R0=20 r_g, P_dyn=10 P_orb [omega=0.1 Omega_K]; plus 1.6 P_orb note at h=0.3):
    f_vert=1 [h=0.3,a=0.13,10Porb ]: DC=7.228e-02, AC=5.133e-02, AC/DC=7.102e-01
    f_vert=1 [h=0.3,a=0.13,1.6Porb]: DC=7.228e-02, AC=1.118e-03, AC/DC=1.546e-02
    f_vert=1 [h=0.2,a=0.02,10Porb ]: DC=4.465e-02, AC=3.314e-04, AC/DC=7.421e-03
    f_vert=1 [h=0.2,a=0.03,10Porb ]: DC=4.465e-02, AC=2.879e-04, AC/DC=6.448e-03
    f_vert=1 [h=0.1,a=0.008,10Porb]: DC=2.099e-02, AC=1.185e-04, AC/DC=5.644e-03
    f_vert=2 [h=0.3,a=0.13,10Porb ]: DC=2.403e-01, AC=2.038e-01, AC/DC=8.481e-01
    f_vert=2 [h=0.3,a=0.13,1.6Porb]: DC=2.403e-01, AC=1.481e-02, AC/DC=6.164e-02
    f_vert=2 [h=0.2,a=0.02,10Porb ]: DC=1.475e-01, AC=6.219e-04, AC/DC=4.218e-03
    f_vert=2 [h=0.2,a=0.03,10Porb ]: DC=1.475e-01, AC=2.042e-03, AC/DC=1.385e-02
    f_vert=2 [h=0.1,a=0.008,10Porb]: DC=5.443e-02, AC=1.086e-04, AC/DC=1.996e-03

[BLOCK 5] RADIATION-DRIVEN (POYNTING-ROBERTSON) BATTERY POLOIDAL MAD BOUNDS
  Universal PR flux rate Phi_dot_0 = 2*pi*m_p*c^3/e = 5.8953e+17 G cm^2 s^-1
  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g):
    Salpeter time (45 Myr): M_crit = 1.124e+07 M_sun
    Hubble time (13.8 Gyr): M_crit = 5.111e+08 M_sun
  Vyas & Pe'er (2026) check (10 Msun, l_Edd=1, r=3 r_g, t=1 s): <B_p>=1.84e+03 G, Phi(1s)/Phi_MAD(mdot=0.1)=7.50e-06
  BHXRB (10 Msun, Edd thin) : psi(2rg)[f1/f2]=0.387/0.437, phi_eq/phi_MAD[f1/f2]=2.82e-07/3.18e-07, t_min_ideal=3.78e-02 yr
  GX 339-4 Soft (8 Msun)    : psi(2rg)[f1/f2]=0.389/0.421, phi_eq/phi_MAD[f1/f2]=3.94e-07/4.26e-07, t_min_ideal=6.04e-02 yr
  GX 339-4 Hard (8 Msun)    : psi(2rg)[f1/f2]=0.390/0.559, phi_eq/phi_MAD[f1/f2]=3.21e-09/4.60e-09, t_min_ideal=1.91e-01 yr
  Quasar (1e8 Msun, 0.3Edd) : psi(2rg)[f1/f2]=0.389/0.421, phi_eq/phi_MAD[f1/f2]=1.37e-10/1.47e-10, t_min_ideal=2.18e+09 yr
  Quasar (1e8 Msun, Edd)    : psi(2rg)[f1/f2]=0.389/0.421, phi_eq/phi_MAD[f1/f2]=1.50e-10/1.62e-10, t_min_ideal=1.19e+09 yr
  Sgr A* (4e6 Msun)         : psi(2rg)[f1/f2]=0.391/0.558, phi_eq/phi_MAD[f1/f2]=1.53e-16/2.18e-16, t_min_ideal=1.76e+12 yr
  M87* (6.5e9 Msun)         : psi(2rg)[f1/f2]=0.391/0.558, phi_eq/phi_MAD[f1/f2]=3.74e-16/5.33e-16, t_min_ideal=1.17e+15 yr

[BLOCK 6] UNIFIED ASTROPHYSICAL BENCHMARKS (BASELINE f_vert=1.0; SENSITIVITY f_vert=2.0)
  M87* (Phi_MAD=1.47e+33 G cm^2, B_obs=1.0e-04 G, ell_Phi=0.3*r_B, r_B=5.5e+05 r_g):
    [BASELINE f_vert=1.0]: q=1.197, Delta=+0.197, C_BVP=1.006 | B_crit(unif)=3.88e-05 G, B_crit(tang)=2.36e-04 G | phi_dyn(open/FV)=70.6/139.2, t_dyn=2.33e+01 yr, Gamma_w=1.74
    [SENSITIV f_vert=2.0]: q=1.631, Delta=+0.631, C_BVP=1.324 | B_crit(unif)=1.29e-07 G, B_crit(tang)=7.88e-07 G | phi_dyn(open/FV)=4357.1/8022.6, t_dyn=4.29e+00 yr, Gamma_w=0.43
    M87* external advection threshold at B_obs=100 uG: needs f_vert >= 1.092 (at ell=0.3 r_B) or ell_Phi >= 0.532 r_B (at f_vert=1.0).
  Sgr A* (Phi_MAD=2.22e+27 G cm^2, B_obs=2.0e-03 G, ell_Phi=0.3*r_B, r_B=3.7e+05 r_g):
    [BASELINE f_vert=1.0]: q=1.197, Delta=+0.197, C_BVP=1.001 | B_crit(unif)=2.50e-04 G, B_crit(tang)=1.52e-03 G | phi_dyn(open/FV)=64.6/126.6, t_dyn=1.43e-02 yr, Gamma_w=1.74
    [SENSITIV f_vert=2.0]: q=1.631, Delta=+0.631, C_BVP=1.316 | B_crit(unif)=9.90e-07 G, B_crit(tang)=6.03e-06 G | phi_dyn(open/FV)=3377.4/6231.5, t_dyn=2.64e-03 yr, Gamma_w=0.43
  GX 339-4 Hard (inner) (Phi_MAD=4.84e+21 G cm^2, h=0.35, s=0.3, r_out=5.0e+01 r_g, f_vert_crit=0.97):
    [BASELINE f_vert=1.0]: q=1.120, Delta=+0.020, B_crit(u)=8.33e+06 G (beta_crit=3.92e-01) | phi_dyn(open/FV)=3.86/7.54, t_dyn=2.48e+00 s, Gamma_w=3.39e+00
    [SENSITIV f_vert=2.0]: q=1.580, Delta=+0.480, B_crit(u)=1.57e+06 G (beta_crit=1.10e+01) | phi_dyn(open/FV)=6.97/13.73, t_dyn=4.30e-01 s, Gamma_w=8.47e-01
  GX 339-4 Soft (thin) (Phi_MAD=1.53e+22 G cm^2, h=0.03, s=0.0, r_out=1.0e+05 r_g, f_vert_crit=10.86):
    [BASELINE f_vert=1.0]: q=0.137, Delta=-1.113, B_crit(u)=1.79e+08 G (beta_crit=7.01e-10) | phi_dyn(open/FV)=0.66/0.73, t_dyn=2.13e+06 s, Gamma_w=7.32e+05
    [SENSITIV f_vert=2.0]: q=0.282, Delta=-0.968, B_crit(u)=3.61e+07 G (beta_crit=1.73e-08) | phi_dyn(open/FV)=0.76/0.84, t_dyn=7.64e+05 s, Gamma_w=1.83e+05
  Luminous Quasar (Phi_MAD=8.28e+32 G cm^2, h=0.03, s=0.0, r_out=1.0e+04 r_g, f_vert_crit=10.86):
    [BASELINE f_vert=1.0]: q=0.137, Delta=-1.113, B_crit(u)=8.64e+04 G (beta_crit=1.15e-07) | phi_dyn(open/FV)=0.64/0.72, t_dyn=2.67e+13 s, Gamma_w=7.32e+05
    [SENSITIV f_vert=2.0]: q=0.282, Delta=-0.968, B_crit(u)=2.43e+04 G (beta_crit=1.44e-06) | phi_dyn(open/FV)=0.74/0.82, t_dyn=9.55e+12 s, Gamma_w=1.83e+05
  GX 339-4 Hard radial-extent requirement for phi_dyn=50 (h=0.35, s=0.3):
    f_vert=1.0: even r_tr=5e5 r_g gives only phi_dyn(open/FV)=18.7/33.6 < 50.
    f_vert=2.0: requires r_tr >= 1764 r_g (open) or 575 r_g (upwind-FV).

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 6.23 s.
==============================================================================
```

## Sources

Every source listed below was directly opened and verified during this revision (full LaTeX source/PDF for primary papers, arXiv abstract or Crossref record for foundational references):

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
12. Tchekhovskoy, A., Narayan, R., & McKinney, J. C. (2011), *Efficient Generation of Jets from Magnetically Arrested Accretion on a Rapidly Spinning Black Hole*, MNRAS 418, L79–L83, [arXiv:1108.0412](https://arxiv.org/abs/1108.0412).
13. Guilet, J., & Ogilvie, G. I. (2012), *Transport of magnetic flux and the vertical structure of accretion discs – I. Uniform diffusion coefficients*, MNRAS 424, 2097–2117, [arXiv:1205.6468](https://arxiv.org/abs/1205.6468).
14. Guilet, J., & Ogilvie, G. I. (2013), *Transport of magnetic flux and the vertical structure of accretion discs – II. Vertical profile of the diffusion coefficients*, MNRAS 430, 822–839, [arXiv:1212.0855](https://arxiv.org/abs/1212.0855).
15. Cao, X., & Spruit, H. C. (2013), *The Large Scale Magnetic Fields of Thin Accretion Disks*, ApJ 765, 149, [arXiv:1301.4543](https://arxiv.org/abs/1301.4543).
16. Okuzumi, S., Takeuchi, T., & Muto, T. (2014), *Radial Transport of Large-Scale Magnetic Fields in Accretion Disks. I. Steady Solutions and an Upper Limit on the Vertical Field Strength*, ApJ 785, 127, [arXiv:1310.7446](https://arxiv.org/abs/1310.7446).
17. Guilet, J., & Ogilvie, G. I. (2014), *Global evolution of the magnetic field in a thin disc and its consequences for protoplanetary systems*, MNRAS 441, 852–868, [arXiv:1403.3732](https://arxiv.org/abs/1403.3732).
18. Begelman, M. C., & Armitage, P. J. (2014), *A Mechanism for Hysteresis in Black Hole Binary State Transitions*, ApJL 782, L18, [arXiv:1401.5475](https://arxiv.org/abs/1401.5475).
19. Russell, H. R., Fabian, A. C., McNamara, B. R., & Broderick, A. E. (2015), *Inside the Bondi radius of M87*, MNRAS 451, 588–600, [arXiv:1504.07633](https://arxiv.org/abs/1504.07633).
20. Salvesen, G., Simon, J. B., Armitage, P. J., & Begelman, M. C. (2016), *Accretion disc dynamo activity in local simulations spanning weak-to-strong net vertical magnetic flux regimes*, MNRAS 457, 857–874, [arXiv:1511.06368](https://arxiv.org/abs/1511.06368).
21. Ressler, S. M., White, C. J., Quataert, E., & Stone, J. M. (2020), *Ab Initio Horizon-Scale Simulations of Magnetically Arrested Accretion in Sagittarius A\* Fed by Stellar Winds*, ApJL 896, L6, [arXiv:2006.00005](https://arxiv.org/abs/2006.00005).
22. Narayan, R., Chael, A., Chatterjee, K., Ricarte, A., & Curd, B. (2022), *Jets in Magnetically Arrested Hot Accretion Flows: Geometry, Power and Black Hole Spindown*, MNRAS 511, 3795–3813, [arXiv:2108.12380](https://arxiv.org/abs/2108.12380).
23. Cho, H., Prather, B. S., Narayan, R., et al. (2023), *Bridging Scales in Black Hole Accretion and Feedback: Magnetized Bondi Accretion in 3D GRMHD*, ApJL 959, L22, [arXiv:2310.19135](https://arxiv.org/abs/2310.19135).
24. Jacquemin-Ide, J., Rincon, F., Tchekhovskoy, A., & Liska, M. (2024), *Magnetorotational dynamo can generate large-scale vertical magnetic fields in 3D GRMHD simulations of accreting black holes*, MNRAS 532, 1522–1545, [arXiv:2311.00034](https://arxiv.org/abs/2311.00034).
25. Scepi, N., Begelman, M. C., & Dexter, J. (2024), *Magnetic support, wind-driven accretion, coronal heating, and fast outflows in a thin magnetically arrested disc*, MNRAS 527, 1424–1443, [arXiv:2302.10226](https://arxiv.org/abs/2302.10226).

## Comparison with known results

### Prior Physics Commons Submissions
A GitHub search across `OpenRSI-Foundation/physics-commons` for `[PC-82]` and `PC-000082` returned **zero earlier accepted submissions** and only the present submission under revision (**#11482**).

### Quantitative Advance Beyond the 2025–2026 Published Literature

| Aspect | Best Published Result (through Dec 2026) | Advance Established Here (Revised) |
| :--- | :--- | :--- |
| **External flux transport & MAD threshold** | LPP94 ($D \sim (\mathcal{P}_m h)^{-1}$); Guilet & Ogilvie (2012–2014) and Okuzumi et al. (2014) derived thin-disk ($h\to 0$) steady $B_z \propto R^{-q}$ relations; Ma et al. (2026, arXiv:2609.27326) found M87* needs $B_0 = 365\,\mu\text{G}$ at $R_{\rm out}=0.1 R_A$ ($\mathcal{P}_m = 2$). | Extends the $h\to 0$ power-law relation to finite thickness $\mathcal{R} = \mathcal{K}(q) + q h$ with exact duality $\mathcal{K}(q)\mathcal{K}(2-q)=1$; couples to MAD saturation to yield universal critical exponent $\Delta = q - (\frac{5}{4}-\frac{s}{2})$, closed-form $h_{\rm crit}(\mathcal{P}_m, f_{\rm vert}, s)$, and finite-thickness Prandtl floor $\mathcal{P}_m f_{\rm vert} > (5-2s)/6$; proves exact solenoidal coherence bound $f_{\rm coh} \le \min(1, 1.1720(\ell_\Phi/R)^{3/2})$ ($M_2 = 1.3736$); shows self-consistently at baseline $f_{\rm vert}=1$ that tangled Bondi advection into M87* requires $236\,\mu\text{G}$ ($> 100\,\mu\text{G}$, requiring $f_{\rm vert} \ge 1.092$ or $\ell_\Phi \ge 0.532\,r_B$). |
| **Thin-disk wind-driven MAD equilibria** | Cao & Spruit (2013) found two local wind-balance equilibria while noting MRI suppression and compression limits at $\beta \sim 1$; Scepi et al. (2024) simulated pre-magnetized thin MADs ($h_{\rm th}=0.03$). | **Withdrawn previous wind-locked MAD claim.** Demonstrates analytically (Eq. 22a: $B_z \propto R^{-5/4}$ vs split-monopole $B_{R,s} \propto R^{-2}$) and numerically (unclipped $2N$ BVP) that constant-$\dot{M}$ thin-disk wind equations admit a valid SANE branch ($\phi_{\rm BH} \le 0.0081$) but no physically valid ($\beta_z \ge 1, |v_r| < v_K$) wind-locked MAD branch. |
| **In-situ MRI dynamo scaling, ceilings & cyclic waves** | Liska et al. (2020) and Jacquemin-Ide et al. (Oct 2026 arXiv:2610.37758, Dec 2026 arXiv:2612.27359) measured $\beta_p \sim 300, 7\times 10^3, 4\times 10^4$, $\alpha_\nu \simeq 0.13, 0.02\text{--}0.03, 0.008$, measured MAD only at $h=0.3$ ($2\times 10^4\,r_g/c$), extrapolated $t_{\rm MAD} \sim 7\times 10^5$ ($h=0.2$) and $\sim 10^8\,r_g/c$ ($h=0.1, \phi_{\rm MAD}=20$), and observed $10\,P_{\rm orb}$ waves at $h \le 0.2$. | Order-of-magnitude analytical closure ($\beta_p \propto h^{-4}$ to $h^{-4.26}$, $\alpha_\nu \propto h^2$ to $h^{2.26}$) calibrated across all 3 runs ($C_{\rm dyn} = 0.2895$, peak-to-peak spread $27.0\text{--}44.6\%$, factor $2\text{--}2.3\times$ residuals); strictly positive conservative upwind-FV Green's function $\mathcal{G}_\psi > 0$ establishing sub-MAD steady-state ceilings $\phi_{\rm BH}^{\rm dyn, max} \le 1.1$ ($h=0.03$) and $\le 5.7$ ($h=0.10$)—and revealing the compact-domain ceiling ($\phi_{\rm BH}^{\rm dyn, max} = 3.86\text{--}7.54 \ll 50$ on $[2, 50]\,r_g$) in GX 339-4's hard state; plus complex-BVP proof of $126\times$ ($f_{\rm vert}=1$) to $425\times$ ($f_{\rm vert}=2$) cyclic-wave attenuation ($\Gamma_{\rm wave} \propto h^{-5}$). |
| **Radiation-driven magnetic fields** | Contopoulos & Kazanas (1998) Cosmic Battery; Vyas & Pe'er (Feb 2026, arXiv:2602.01097) demonstrated ideal ($\eta=0$) shear-amplified *toroidal* $B_\phi \sim 10^7\text{--}10^8\,\text{G}$ (with radiation-dominated poloidal $B_r \sim 10^3\text{--}10^4\,\text{G}$) in $1\,\text{s}$ around a $10\,M_\odot$ BH. | Closed-form mass-independent ideal poloidal flux rate $\dot{\Phi}_0 = 5.8953\times 10^{17}\,\text{G cm}^2\,\text{s}^{-1}$, minimum MAD time $t_{\rm MAD}^{\rm PR, min} \propto M_{\rm BH}^{3/2}$ giving Eddington mass cutoffs $1.124\times 10^7\,M_\odot$ (Salpeter) and $5.111\times 10^8\,M_\odot$ (Hubble), direct $10\,M_\odot$ cross-check ($\langle B_p\rangle = 1.84\times 10^3\,\text{G}$, $\Phi(1\,\text{s})/\Phi_{\rm MAD} = 7.50\times 10^{-6}$), and turbulent PR Biot–Savart BVP caps $\phi_{\rm eq}^{\rm PR}/\phi_{\rm MAD} \le 4.26\times 10^{-7}$ (BHXRB) to $\le 5.33\times 10^{-16}$ (M87*). |
