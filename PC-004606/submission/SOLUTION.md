## Result

We construct and verify the **Unified Magnetization-Aware Two-Species 10-Moment Closure (`UM10`)** and its **Quasi-Neutral Darwin Reduction (`QN-UM10`)**, a thermodynamically realizable, trace-preserving stress and heat-flux closure with **zero per-run retuned parameters** (all closure constants fixed once from analytical kinetic theory or primary kinetic-simulation literature) for collisionless/weakly collisional ion–electron plasmas transitioning smoothly from unmagnetized Weibel magnetogenesis ($\rho_e, \rho_i \gg L$), through the electron-magnetized / ion-unmagnetized intermediate regime ($\rho_e \ll L \ll \rho_i$), to the fully magnetized mirror/firehose/whistler-regulated fluctuation dynamo ($\rho_i \ll L$).

The construction yields four main results:

1. **Unified Two-Species Heat-Flux Response $\mathsf{Q}_s$ (Fixed Analytical & Literature-Sourced Constants, Zero Per-Run Retuning):**
   - **Unmagnetized 3-channel irreducible tensorial Landau-fluid heat flux ($k\rho_s \gg 1$):** Decomposing $\widehat{\mathsf{T}}_s(\mathbf{k}) = \mathcal{F}[\mathsf{P}_s/n_s]$ along $\hat{\mathbf{k}}$ into three mutually orthogonal subspaces ($\hat{\mathbf{k}}\hat{\mathbf{k}}$, $\hat{\mathbf{k}}\perp$, $\perp\perp$) with analytically Vlasov-matched dimensionless coefficients $\chi_\parallel = 2/\sqrt{\pi}$, $\chi_{\mathrm{sh}} = \sqrt{\pi}/2$, $\chi_\perp = 1/\sqrt{\pi}$ specifies the heat-flux divergence $\mathcal{D}_s^{\mathrm{unmag}} = i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}}$. Because $\mathrm{Sym}^3(\mathbb{R}^3)$ has $10$ independent components while $\mathrm{Sym}^2(\mathbb{R}^3)$ imposes $6$ divergence conditions, $\ker(i\mathbf{k}\cdot) = \mathrm{Sym}^3(\mathbf{k}_\perp)$ is $4$-dimensional; imposing $\mathsf{P}_\perp^{\otimes 3}\widehat{\mathsf{Q}}_s^{\mathrm{unmag}} = 0$ (exact in linearized Maxwellian/bi-Maxwellian Vlasov theory) uniquely selects the minimum-Frobenius-norm totally symmetric rank-3 tensor $\widehat{Q}_{s,jkl}^{\mathrm{unmag}}(\mathbf{k})$ constructed with the unnormalized cyclic sum $\sum_{\mathrm{cyc}(j,k,l)} A_{jkl} = A_{jkl} + A_{klj} + A_{ljk}$ (verified to $\le 3.29\times 10^{-15}$). It reproduces the 2-pole Padé response $R_{2,0}(\zeta) = (1 - i\sqrt{\pi}\zeta - 2\zeta^2)^{-1}$, captures magnetic Landau damping to $0.068\%\text{--}1.129\%$ for $kd_e \le 0.20$ (vs. $413.0\%$ error for local-$k_0$ relaxation), weak-to-strong Weibel growth rates to $-0.09\%$ to $-7.62\%$ across $\Delta_e \in [0.005, 1.0]$ (vs. $+106.1\%$ to $+2206.2\%$ for $q=0$), and the unmagnetized shear-flow steady-state Mach plateau $M_\infty = 0.2784$ (`UM10`: $0.2782$, $0.07\%$ error) and anisotropy $\Delta(1.50) = 1.126$ vs. $1.133$ ($0.64\%$ error).
   - **Rank-3 Lorentz Gyration Resolvent Bridging ($k_\perp\rho_s \sim 1$):** Exact inversion of $(\nu_L\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(3)})\mathsf{Q}_s = \nu_L\mathsf{Q}_s^{\mathrm{unmag}}$ on the 4-dimensional in-plane symmetric rank-3 subspace (eigenvalues $\pm i, \pm 3i$) produces analytically fixed positive partial-fraction attenuation weights $w_{\perp,\parallel}(x) = \frac{3}{4}(1+x^2)^{-1} + \frac{1}{4}(1+9x^2)^{-1}$, $w_{\perp,\mathrm{sh}}(x) = w_{\perp,\perp}(x) = \frac{1}{4}(1+x^2)^{-1} + \frac{3}{4}(1+9x^2)^{-1}$, and $w_{\perp,zz}(x) = (1+x^2)^{-1}$ ($x = \Omega_s / (\chi k_\perp v_{\mathrm{th},s})$), non-singular at magnetic nulls $\mathbf{B}=0$, reproducing the nonlinear 1D-2V Vlasov–Maxwell magnetization suppression of magnetic Landau damping (`UM10`: $0.933 \to 0.118$ vs. Vlasov $1.000 \to 0.055$ over $L/\rho_{e0} \in [0.05, 4.5]$, whereas local $k_0 = 1.3$ remains at $0.387$).
   - **Magnetized Field-Aligned 3+1 Landau-Fluid + Electron Whistler Saturation ($k\rho_s \ll 1$):** Along $\hat{\mathbf{b}}$, UM10 reduces to the null-regularized 3+1 Snyder–Hammett–Dorland (SHD) heat fluxes $(q_{\parallel,s}, q_{\perp,s})$ with explicitly specified outer-scale parallel wavenumber $k_{\parallel,\mathrm{eff}} = 2k_0 = 4\pi/L$ (Squire et al. 2023; Majeski et al. 2024) and mirror weight $w_{\mathrm{mir},s} = \Omega_s^2 / (\Omega_s^2 + \frac{1}{2}k_{\parallel,\mathrm{eff}}^2 v_{\mathrm{th}\parallel,s}^2) = \mathcal{O}(B^2)$ — matching linear kinetic mirror growth rates to $0.072\%\text{--}1.711\%$ across $\beta_\perp \in [20, 500]$ (while CGL predicts stability) and parallel firehose growth rates to $-0.80\%$ to $-3.14\%$ at $k\rho_i \le 0.10$ with accurate FLR stabilization cutoff by $k\rho_i = 0.70$. For electrons, parallel heat flux is smoothly capped by the high-$\beta_e$ whistler saturation bound $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3 / \beta_e = 3\,p_e v_{\mathrm{th},e}/\beta_e$ (Komarov et al. 2018; Perrone et al. 2024, with $v_{\mathrm{th},e} = \sqrt{2p_e/(n_e m_e)}$). Energy-conserving global CFL scaling ensures $\int(\frac{1}{2}\dot{p}_\parallel + \dot{p}_\perp)\,\mathrm{d}^3x = 0$ to $\le 1.8\times 10^{-15}$.
   - **Strictly Trace-Preserving, Bohm-Bounded Subgrid Microinstability & Geometric Scattering ($\nu_{\mathrm{eff},s} \le |\Omega_s|$):** A logistic quasilinear wave-energy equation $\dot{W}_s = (2\gamma_{\mathrm{inst},s} - \gamma_{\mathrm{damp},s}) W_s(1-W_s)$ ($W_s \in [10^{-6}, 1]$, $\nu_{\mathrm{micro},s} = w_{\mathrm{sub},s}|\Omega_s| W_s$) using the analytically derived Rincon–Schekochihin–Cowley (2015) Eq. (20) mirror growth rate ($\frac{\sqrt{2}}{12\sqrt{\pi}}\beta_{\perp,s}|\Omega_s|\Lambda_{\mathrm{mir},s}^2/(1+\Delta_s)$ capped at its large-$\Delta$ asymptote $|\Omega_s|/(2\sqrt{6\pi})$, matching exact full-Stix Vlasov to $1.06\text{--}1.27\times$), the Kunz–Schekochihin–Stone (2014) oblique firehose growth rate ($\frac{0.4}{\sqrt{2}}|\Omega_s|\sqrt{\Lambda_{\mathrm{fh},s}}$, matching exact Stix to $0.87\text{--}0.96\times$), and the Melville–Schekochihin–Kunz (2016) free-decay rates ($0.19\,|\Omega_s|/\beta_\parallel$ for mirror, $0.90\,|\Omega_s|/\beta_\parallel$ for firehose) combined with fold-end and curvature scattering $\nu_{\mathrm{geo},s}$ automatically reproduces both Phase-IV marginal regulation and Phase-III Bohm-capped overshoot in matched 1D-3V hybrid-PIC firehose and mirror benchmarks across $3|S|\beta/\Omega_i \in [0.24, 4.50]$, where hard-wall limiters violate $\nu_{\mathrm{eff}} \le \Omega_i$ by up to $4.6\times$ and underpredict $|\Delta|$ by up to $8.1\times$.

2. **Closed-Form Effective Magnetofluid Anisotropic Stress Tensor $\mathbf{\Pi}_s$:**
   Exact spectral inversion of $(\nu_{\mathrm{tot},s}\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})\mathbf{\Pi}_s = -p_s\mathsf{W}_s$ on the three orthogonal eigenspaces of $\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}$ (eigenvalues $0, \pm i, \pm 2i$, verified to residual $3.79\times 10^{-13}$) yields the unified viscous stress tensor $\mathbf{\Pi}_s = -\eta_{0,s}\mathsf{W}_s^{(0)} - \eta_{1,s}\mathsf{W}_s^{(2)} - \eta_{2,s}\mathsf{W}_s^{(1)} - \eta_{3,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(2)}] - \eta_{4,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(1)}]$. It bridges continuously from unmagnetized collisionless shear viscosity $\eta_{\mathrm{unmag},s}(k) = n_s m_s v_{\mathrm{th},s}/(\sqrt{\pi}|k|)$, through intermediate two-species decoupling, to magnetized Braginskii parallel viscosity $\eta_{0,s} = p_s/\nu_{\mathrm{eff},s}$ plus dissipationless FLR gyroviscosity ($\eta_{3,s} = p_s/(4\Omega_s)$, $\eta_{4,s} = p_s/\Omega_s$, with $\mathsf{W}_s:\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s] = 0$ to $5.33\times 10^{-15}$ and strictly non-negative viscous heating $-\mathbf{\Pi}_s:\nabla\mathbf{u}_s \ge 0$).

3. **Proved Structural & Physical Theorems:**
   - **Thermodynamic Realizability (Theorem 1):** The combined $6\times 6$ linearized UM10 heat-flux divergence Hermitian part $\mathcal{H}_s = \frac{1}{2}(\mathcal{D}_s + \mathcal{D}_s^\dagger)$ is strictly positive-definite across all propagation angles $\theta \in [0, \pi/2]$ and magnetizations $k\rho_s \in [10^{-3}, 10^3]$ ($\min\lambda(\mathcal{H}_s) = +5.986\times 10^{-8} > 0$), whereas naive off-diagonal rank-3 magnetized tensors without gyro-averaging fail positive-semidefiniteness ($\min\lambda = -30.33$ at $k_\perp/k_\parallel = 100$). Nonlinearly, trace-preserving $\mathsf{C}_s[\mathsf{P}_s]$ obeys the Gaussian-entropy H-theorem ($\dot{S}_s|_{\mathsf{C}} = \frac{1}{2}n_s\nu_{\mathrm{eff},s}[p_s\mathrm{Tr}(\mathsf{P}_s^{-1})-3] \ge 0$) and Strang-split Rodrigues rotation preserves $\mathsf{P}_s \succ 0$ and total energy.
   - **Intermediate-Regime Ion-Weibel Suppression & Hybridization (Theorem 2):** In $\rho_e \ll k^{-1} \ll \rho_i$, magnetized electrons completely stabilize perpendicular O-mode ion Weibel unless $\Delta_{iz} > k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e)$ ($> 1834.0$ at $m_i/m_e=1836, \beta=100, kd_i=0.2$) and stabilize perpendicular X-mode ion Weibel at all $k\rho_i > 1$ unless $\Delta_{iy} > k^2 d_i^2[1 + \beta_e(\Gamma_0-\Gamma_1) + \frac{1}{2}\beta_i(\Gamma_0-\Gamma_1)^2]$ ($> 6.03$). Only parallel ($\mathbf{k}\parallel\mathbf{B}_0$) ion Weibel survives as an overstable whistler–ion-Weibel/AIC hybrid suppressed by $0.022\times\text{--}0.278\times$ relative to unmagnetized ion-Weibel estimates, with UM10 matching magnetized kinetic growth rates within $0.54\%\text{--}17.55\%$ and capturing the shifted cyclotron cutoff at $m_i/m_e \in \{100, 1836\}$.
   - **Root-Cause Diagnosis of Local-$k_0$ Failures (Theorem 3):** Matching box-scale shear in Wang et al. (2015)/Hanebring et al. (2026) fixes $k_{0,e}/k_0 = \sqrt{\pi/2} \approx 1.253$ (empirical $1.3$), which underdamps $k_{\mathrm{w}} \approx 10 k_0$ Weibel modes by $\sim 10\times$ while injecting a non-conservative $k=0$ collisional isotropization that artificially plateaus $\Delta_e(\tau)$.

4. **Multi-Regime Nonlinear Benchmarks Without Per-Run Retuning:**
   - **2D Zhou (2022) / Hanebring (2026) Fig. 8 Weibel benchmark:** Across $L/d_e \in \{64, 128\}$ and $S_0 \in \{0.2, 0.3\}$, UM10 simultaneously hits all kinetic targets at $L/d_e=128, S_0=0.2$ ($\tau_{\mathrm{lin}} = 0.397$ vs. $0.42$, $k_{\mathrm{pk}}d_e = 0.540 \in [0.50, 0.65]$, $\gamma_{B,\max}/\omega_{pe} = 0.0338 \in [0.030, 0.040]$, $\beta_{\mathrm{tot,sat}}^{-1} = 1.30\times 10^{-2}$ vs. $\approx 0.9\times 10^{-2}$) and reproduces the $(L/d_e)^{-1/4} S_0^{-3/8}$ scaling cleanly.
   - **3D QN-UM10 Pure Trace-Preserving Magnetization-Bridging Dynamo ($N=12^3$, no artificial pressure thermostat):** Across pair plasmas ($L/d_e \in \{126, 378\}$, weak and medium stirring) and an ion–electron plasma ($m_i/m_e = 100, L/d_e = 378$) starting unmagnetized ($\rho_e(0)/L = 1.77\text{--}2.65$, $\rho_i(0)/L = 1.8\text{--}26.5$, $\beta_0^{-1} \in \{10^{-5}, 5\times 10^{-7}\}$), QN-UM10 preserves trace in $\mathsf{C}_s[\mathsf{P}_s]$ and thermal energy in $\nabla\cdot\mathsf{Q}_s$ to $\le 1.8\times 10^{-15}$, undergoes genuine viscous heating ($P_t/P_{t0} = 1.76\text{--}3.11$; ion-dominated $p_i = 1.22, p_e = 0.59$ at $m_i/m_e = 100$), smoothly bridges magnetization ($t_{\mathrm{mag},e} = 0.06 < t_{\mathrm{mag},i} = 0.47$ turnovers for $m_i/m_e=100$, reaching $\rho_e/L = 0.024, \rho_i/L = 0.350$), amplifies magnetic energy by $1.4\times 10^3\times\text{--}7.7\times 10^4\times$ at $\gamma_B L/U_{\mathrm{rms}} \in [1.01, 1.76]$ to genuine kinetic–magnetic equipartition ($E_B/E_K \in [0.81, 1.45]$, instantaneous-Mach $\beta_{\mathrm{sat}}^{-1}/M_{\mathrm{sat}}^2 \in [0.41, 0.72]$, initial-Mach $\beta_{\mathrm{sat}}^{-1}/M_0^2 \in [0.22, 0.40]$), exhibits active electron whistler suppression ($\mathrm{wh}_e = 0.79$), and preserves $\mathsf{P}_s \succ 0$ ($\min P_{ii} \ge 0.41$). Because viscous heating raises saturated $\beta$ ($\beta_{\mathrm{sat}} \approx 210$ at $m_i/m_e=100$), the stable gap $[-2/\beta_\parallel, 1/\beta_\perp]$ narrows and yields $64\%/33\%/4\%$ mirror/firehose/stable fractions (vs. $63\%/20\%/17\%$ when an explicit, separately documented isotropic cooling sink $\gamma_{\mathrm{cool}}=2$ holds $\beta_{\mathrm{sat}} \approx 48$ near St-Onge & Kunz 2018's $54\%/27\%/19\%$). Varying $k_{\parallel,\mathrm{eff}} \in \{k_0, 2k_0, 4k_0\}$ changes $\gamma_B L/U_{\mathrm{rms}}$ by $<8\%$ and $\beta_{\mathrm{sat}}^{-1}/M_0^2$ by $<4\%$.

## Claim

`partial result`

**Scope:** We provide a complete analytical construction of a thermodynamically realizable, trace-preserving two-species magnetization-bridging stress and heat-flux closure (`UM10` / `QN-UM10`) with all closure constants explicitly derived or sourced from primary kinetic literature and held fixed across every calculation without per-run retuning, prove its linear dispersion accuracy across all five magnetization regimes (including an intermediate-regime ion-Weibel suppression theorem), and validate it quantitatively against matched 1D-2V Vlasov–Maxwell, 1D-3V hybrid-PIC, published 2D/3D kinetic Weibel and dynamo benchmarks, and pure trace-preserving 3D QN-UM10 fluctuation-dynamo simulations at $m_i/m_e \in \{1, 100\}$. It remains a partial result rather than a full solution because: (i) full 3D kinetic PIC dynamo validation across realistic $m_i/m_e = 1836$ and asymptotic scale separations $L/d_i \gtrsim 10^5$ remains computationally infeasible; (ii) the 3D QN-UM10 runs verified here are at moderate resolution ($N=12^3$) where Larmor-scale microinstabilities are parametrized by the Bohm-bounded subgrid scattering closure and field-aligned magnetized heat fluxes use the fixed outer-scale wavenumber stand-in $k_{\parallel,\mathrm{eff}} = 2k_0$ rather than directly resolving Larmor-scale microturbulence or evaluating exact nonlocal field-line Hilbert transforms in 3D; and (iii) velocity-space magnetic bounce trapping in pure 1D collisionless Weibel relaxation and kinetic reconnection-mediated inverse coalescence (Phase II) lie outside any 10-moment closure's resolved phase-space physics.

## Which open part

This work directly addresses the open closure problem posed in **Rincon (2019, Sec. 6.6)** and restated as open in **Zhou et al. (2024, Sec. IV)** and **Hanebring et al. (2026, Sec. 4)**:
- **Rincon (2019, Sec. 6.6):** Explicitly asks whether kinetic-instability effects across unmagnetized-to-magnetized plasma dynamos (Weibel seeding, mirror/firehose regulation, effective collisionality transitions, electron heat transport) can be expressed as predictive effective viscosity and heat-flux closures in reduced magnetofluid models.
- **Zhou et al. (2024, Sec. II & Sec. IV):** Explicitly leaves open (a) how magnetized electrons modify a hypothesized ion-Weibel stage in the intermediate ion–electron regime $\rho_e \ll L \ll \rho_i$, and (b) how to build predictive reduced closures bridging all four dynamo phases (including Phase III Bohm-capped $\nu_{\mathrm{eff}} \le \Omega_i$ and Phase IV marginal regulation) without $L/d_i \gtrsim 10^5$ full-PIC cost.
- **Hanebring et al. (2026, App. A & Sec. 4):** Explicitly documents that fixed local-$k_0$ 10-moment closures cannot simultaneously match Weibel $\Delta_{e,\max}$, $k_{E_B,\max}$, and $\gamma_{B,\max}$, yield the wrong $k^4/k_{0,e}$ scaling for magnetic Landau damping, and fail to transition qualitatively from unmagnetized phase mixing to magnetized CGL/microinstability transport.

Our UM10 / QN-UM10 construction and Theorems 1–3 resolve each of these analytical and reduced-model closure obstructions with fixed analytically derived and literature-sourced constants (zero per-run retuning).

## Derivation

### 1. Governing Two-Species 10-Moment & Quasi-Neutral Darwin Equations

For each species $s \in \{i, e\}$ with charge $q_s$, mass $m_s$, density $n_s$, bulk velocity $\mathbf{u}_s$, and full symmetric pressure tensor $\mathsf{P}_s = m_s \int (\mathbf{v}-\mathbf{u}_s)(\mathbf{v}-\mathbf{u}_s) f_s\,\mathrm{d}^3\mathbf{v}$ (isotropic pressure $p_s = \frac{1}{3}\mathrm{Tr}\,\mathsf{P}_s$, deviatoric stress $\mathbf{\Pi}_s = \mathsf{P}_s - p_s\mathsf{I}$, thermal speed $v_{\mathrm{th},s} = \sqrt{2p_s/(n_s m_s)}$), the Vlasov moment hierarchy truncated at rank 3 is
$$\partial_t n_s + \nabla\cdot(n_s\mathbf{u}_s) = 0,$$
$$m_s n_s (\partial_t + \mathbf{u}_s\cdot\nabla)\mathbf{u}_s = -\nabla\cdot\mathsf{P}_s + q_s n_s(\mathbf{E} + \mathbf{u}_s\times\mathbf{B}) + n_s\mathbf{F}_{\mathrm{ext},s},$$
$$\partial_t \mathsf{P}_s + \nabla\cdot(\mathbf{u}_s\mathsf{P}_s) + \mathsf{P}_s\cdot\nabla\mathbf{u}_s + (\mathsf{P}_s\cdot\nabla\mathbf{u}_s)^T + \nabla\cdot\mathsf{Q}_s = \Omega_s \mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{P}_s] + \mathsf{C}_s[\mathsf{P}_s],$$
where $\Omega_s = q_s B/m_s$ (signed), $\hat{\mathbf{b}} = \mathbf{B}/B$, $\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{P}] \equiv \mathsf{P}[\hat{\mathbf{b}}]_\times - [\hat{\mathbf{b}}]_\times\mathsf{P}$ (with $([\hat{\mathbf{b}}]_\times\mathbf{v})_i = (\hat{\mathbf{b}}\times\mathbf{v})_i$, giving $(\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{P}])_{ij} = \epsilon_{ilm}P_{jl}\hat{b}_m + \epsilon_{jlm}P_{il}\hat{b}_m$), $\mathsf{Q}_s = m_s\int \mathbf{w}\mathbf{w}\mathbf{w} f_s\,\mathrm{d}^3\mathbf{v}$ is the totally symmetric rank-3 heat-flux tensor, and $\mathsf{C}_s[\mathsf{P}_s]$ represents strictly trace-preserving subgrid pitch-angle scattering by unresolved Larmor-scale microinstabilities and sharp magnetic-field reversals.

In the low-frequency, sub-relativistic dynamo limit ($\omega \ll \omega_{pe}, kc$), eliminating light waves and charge separation ($n_i = n_e = n$, $\mathbf{J} = \mu_0^{-1}\nabla\times\mathbf{B}$, $\mathbf{u}_i = \mathbf{u} + \frac{m_e}{m_i+m_e}\frac{\mathbf{J}}{ne}$, $\mathbf{u}_e = \mathbf{u} - \frac{m_i}{m_i+m_e}\frac{\mathbf{J}}{ne}$) gives the **Quasi-Neutral Darwin (`QN-UM10`)** system with total mass density $\rho = n(m_i+m_e)$, effective inertial skin depth $d_{\mathrm{eff}}^2 = \frac{m_i m_e}{\mu_0 n e^2 (m_i+m_e)} = \frac{d_i^2 d_e^2}{d_i^2 + d_e^2}$, and Hall coefficient $\alpha_H = \frac{m_i - m_e}{m_i + m_e}$:
$$\rho(\partial_t + \mathbf{u}\cdot\nabla)\mathbf{u} = -\nabla\cdot(\mathsf{P}_i + \mathsf{P}_e) + \mathbf{J}\times\mathbf{B} + \rho\mathbf{f},$$
$$\partial_t\left(\mathbf{B} - d_{\mathrm{eff}}^2 \nabla^2\mathbf{B}\right) = \nabla\times\!\left[\mathbf{u}\times\mathbf{B} - \frac{\alpha_H}{ne}\mathbf{J}\times\mathbf{B} + \frac{m_i\nabla\cdot\mathsf{P}_e - m_e\nabla\cdot\mathsf{P}_i}{ne(m_i+m_e)}\right].$$
In the incompressible solenoidal projection ($\nabla\cdot\mathbf{u} = 0$, hence $\nabla\cdot\mathbf{u}_i = \nabla\cdot\mathbf{u}_e = 0$), total thermal energy of each species evolves strictly through pressure-strain work (viscous heating, Squire et al. 2023 Eq. 2.13):
$$\frac{\mathrm{d}}{\mathrm{d}t}\int \frac{1}{2}\mathrm{Tr}\,\mathsf{P}_s\,\mathrm{d}^3x = -\int \mathsf{P}_s : \nabla\mathbf{u}_s\,\mathrm{d}^3x = -\int \mathbf{\Pi}_s : \nabla\mathbf{u}_s\,\mathrm{d}^3x,$$
because $\mathrm{Tr}\,\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{P}_s] = 0$, $\mathrm{Tr}\,\mathsf{C}_s[\mathsf{P}_s] = 0$, and $\int \mathrm{Tr}(\nabla\cdot\mathsf{Q}_s)\,\mathrm{d}^3x = 0$. In particular, no artificial isotropic pressure relaxation (thermostat) is included in $\mathsf{C}_s[\mathsf{P}_s]$; driven turbulent stirring therefore produces genuine irreversible viscous heating that increases $p_s(t)$ and plasma $\beta(t)$ over time unless an external radiative cooling sink is explicitly added as a separate physical term.

### 2. Unmagnetized 3-Channel Irreducible Tensorial Landau-Fluid Heat Flux ($k\rho_s \gg 1$)

In an unmagnetized collisionless plasma ($\mathbf{B}_0 = 0$) with mean background density $\bar{n}_s$ and thermal speed $v_{\mathrm{th},s}$, linearizing the Vlasov equation for wavevector $\mathbf{k}$ splits the symmetric $3\times 3$ temperature perturbation $\widehat{\mathsf{T}}_s(\mathbf{k}) = \mathcal{F}[\mathsf{P}_s/n_s]$ into **three mutually orthogonal irreducible subspaces** under rotations around $\hat{\mathbf{k}}$ (dimensions $1 + 2 + 3 = 6$):
$$\widehat{\mathsf{T}}_s = \widehat{\mathsf{T}}_{s,\parallel} + \widehat{\mathsf{T}}_{s,\mathrm{sh}} + \widehat{\mathsf{T}}_{s,\perp},$$
$$\widehat{\mathsf{T}}_{s,\parallel} = (\hat{\mathbf{k}}^T\widehat{\mathsf{T}}_s\hat{\mathbf{k}})\,\hat{\mathbf{k}}\hat{\mathbf{k}}, \qquad \widehat{\mathsf{T}}_{s,\mathrm{sh}} = \hat{\mathbf{k}}\mathbf{v}_s^T + \mathbf{v}_s\hat{\mathbf{k}}^T, \qquad \widehat{\mathsf{T}}_{s,\perp} = \widehat{\mathsf{T}}_s - \widehat{\mathsf{T}}_{s,\parallel} - \widehat{\mathsf{T}}_{s,\mathrm{sh}},$$
where $\mathbf{v}_s = (\mathsf{I} - \hat{\mathbf{k}}\hat{\mathbf{k}})\widehat{\mathsf{T}}_s\hat{\mathbf{k}}$ satisfies $\hat{\mathbf{k}}\cdot\mathbf{v}_s = 0$ and $\widehat{\mathsf{T}}_{s,\perp}\hat{\mathbf{k}} = \mathbf{0}$. Matching the low-frequency ($\zeta = \omega/(|k|v_{\mathrm{th},s}) \to 0$) and high-frequency ($\zeta \to \infty$) asymptotics of the kinetic plasma dispersion function $R(\zeta) = 1 + \zeta Z(\zeta)$ across all three channels fixes all three dimensionless Landau-fluid coefficients analytically:
$$\chi_\parallel = \frac{2}{\sqrt{\pi}}, \qquad \chi_{\mathrm{sh}} = \frac{\sqrt{\pi}}{2}, \qquad \chi_\perp = \frac{1}{\sqrt{\pi}}.$$
Specifically:
- **Longitudinal sound channel ($\hat{\mathbf{k}}\hat{\mathbf{k}}$):** Standard 3-moment Landau-fluid matching (Hunana et al. 2019) fixes $\chi_\parallel = 2/\sqrt{\pi}$.
- **Transverse electromagnetic / Weibel / shear channel ($\hat{\mathbf{k}}\perp$):** For $\mathbf{k} = k\hat{\mathbf{x}}$ and transverse flow $u_y$ (or $B_z$),
  $$(-i\omega + \chi_{\mathrm{sh}}|k|v_{\mathrm{th},s})\delta P_{xy,s} = -i k p_{xx0,s}\delta u_{y,s} + \frac{q_s}{m_s}(p_{yy0,s} - p_{xx0,s})\delta B_z,$$
  yielding the 2-pole Padé transverse response function $R_{2,0}(\zeta) = (1 - 2i\chi_{\mathrm{sh}}\zeta - 2\zeta^2)^{-1}$. Expanding $R(\zeta) = 1 + i\sqrt{\pi}\zeta - 2\zeta^2 + \mathcal{O}(\zeta^3)$ as $\zeta\to 0$ and $R(\zeta) = -\frac{1}{2\zeta^2} + \mathcal{O}(\zeta^{-4})$ as $\zeta\to\infty$ proves that **$\chi_{\mathrm{sh}} = \sqrt{\pi}/2$** uniquely matches $R(\zeta)$ at $\mathcal{O}(\zeta^0)$, $\mathcal{O}(\zeta^1)$, and $\mathcal{O}(\zeta^{-2})$ simultaneously, capturing (i) the Pusztai et al. (2020) magnetic Landau damping rate $\gamma_B^- = \frac{1}{\sqrt{\pi}}|k|^3 d_e^2 v_{\mathrm{th},e}$, (ii) the Zhou et al. (2022, Eq. 2.2) analytic Vlasov shear steady state $u_{y,\infty}(x) = \frac{\sqrt{\pi} a_0}{k_0 v_{\mathrm{th},s}}\sin(k_0 x)$, and (iii) weak-anisotropy Weibel $\gamma_{\max}$ and $k_{\max}$ asymptotically to $\mathcal{O}(\Delta_e)$.
- **Perpendicular temperature channel ($\perp\perp$):** Passive advection of $T_{yy}, T_{zz}$ along $v_x$ has 1-pole Padé damping rate $\chi_\perp |k|v_{\mathrm{th},s}$ with $\chi_\perp = 1/\sqrt{\pi}$ (Hunana et al. 2019).

In Fourier space, the target heat-flux divergence is
$$\mathcal{D}_{s,jk}^{\mathrm{unmag}}[\widehat{\mathsf{T}}_s] = i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}} = \bar{n}_s |k| v_{\mathrm{th},s}\left(\chi_\parallel \widehat{T}_{s,\parallel,jk} + \chi_{\mathrm{sh}} \widehat{T}_{s,\mathrm{sh},jk} + \chi_\perp \widehat{T}_{s,\perp,jk}\right),$$
which vanishes identically at $\mathbf{k} = \mathbf{0}$ (conserving total thermal energy and never spuriously isotropizing uniform anisotropy).

**Rank-3 tensor construction, 4-dimensional kernel, and cyclic-sum normalization:**
In 3D, the space $\mathrm{Sym}^3(\mathbb{R}^3)$ of totally symmetric rank-3 tensors has dimension $\binom{3+3-1}{3} = 10$, whereas the target divergence $\mathcal{D}_{s,jk}^{\mathrm{unmag}} \in \mathrm{Sym}^2(\mathbb{R}^3)$ imposes only $\binom{3+2-1}{2} = 6$ linear conditions. For any $\mathbf{k} \neq \mathbf{0}$, the divergence map $i\mathbf{k}\cdot : \mathrm{Sym}^3(\mathbb{R}^3) \to \mathrm{Sym}^2(\mathbb{R}^3)$ is surjective (rank $6$) and therefore leaves a **$4$-dimensional kernel** $\ker(i\mathbf{k}\cdot) = \mathrm{Sym}^3(\mathbf{k}_\perp)$ consisting of all purely transverse totally symmetric rank-3 tensors (in coordinates with $\hat{\mathbf{k}} = \hat{\mathbf{e}}_1$, the $4$ components $\widehat{Q}_{abc}$ with $a,b,c \in \{2,3\}$ satisfy $i k_l \widehat{Q}_{jkl} = i|k|\widehat{Q}_{jk1} = 0$). Hence the divergence condition alone does **not** determine $\widehat{Q}_{s,jkl}^{\mathrm{unmag}}$ uniquely.

To select a unique representative from this 4-dimensional affine family, we impose zero purely transverse heat flux, $\mathsf{P}_\perp^{\otimes 3}\widehat{\mathsf{Q}}_s^{\mathrm{unmag}} = 0$ (where $\mathsf{P}_\perp = \mathsf{I} - \hat{\mathbf{k}}\hat{\mathbf{k}}$). This condition is simultaneously:
1. **Algebraically optimal:** $\mathrm{Sym}^3(\mathbf{k}_\perp)$ is Frobenius-orthogonal to the 6-dimensional subspace with at least one index along $\hat{\mathbf{k}}$, so $\mathsf{P}_\perp^{\otimes 3}\widehat{\mathsf{Q}}_s^{\mathrm{unmag}} = 0$ uniquely selects the **minimum-Frobenius-norm (Moore–Penrose pseudoinverse)** totally symmetric rank-3 solution to $i k_l \widehat{Q}_{s,jkl} = \mathcal{D}_{s,jk}^{\mathrm{unmag}}$.
2. **Kinetically exact in linearized Vlasov theory:** Around any isotropic Maxwellian or $\hat{\mathbf{k}}$-aligned diagonal bi-Maxwellian equilibrium $f_0(v_1, v_2, v_3)$ (with $\hat{\mathbf{k}} = \hat{\mathbf{e}}_1$), the linearized Vlasov perturbation $\delta f$ contributing to third transverse moments is linear in $(v_2, v_3)$ times functions of $v_1$ (while the $v_2 v_3 \delta B_1$ term is odd in both $v_2$ and $v_3$ and integrates to zero against $v_a v_b v_c$). Because Gaussian fourth moments satisfy $\langle v_a v_b v_c v_d \rangle_{f_0} = \sigma_a^2 \sigma_c^2(\delta_{ab}\delta_{cd} + \delta_{ac}\delta_{bd} + \delta_{ad}\delta_{bc})$, the raw third moment $m_s \int v_a v_b v_c \delta f\,\mathrm{d}^3\mathbf{v}$ cancels the linearized convective shift $-p_{0,ab}\delta u_c - p_{0,bc}\delta u_a - p_{0,ca}\delta u_b$ identically, yielding $\delta Q_{abc}^{\mathrm{Vlasov}} \equiv 0$ for all four purely transverse components $a,b,c \in \{2,3\}$.

Writing the **unnormalized** cyclic sum $\sum_{\mathrm{cyc}(j,k,l)} A_{jkl} \equiv A_{jkl} + A_{klj} + A_{ljk}$ (distinct from the normalized average $\frac{1}{3}\sum_{\mathrm{cyc}}$, which would underestimate the shear and perpendicular divergences by $1/3$), the resulting minimum-norm totally symmetric rank-3 heat-flux tensor is
$$\widehat{Q}_{s,jkl}^{\mathrm{unmag}}(\mathbf{k}) = -i\,\bar{n}_s v_{\mathrm{th},s}\!\left[\chi_\parallel \hat{k}_j\hat{k}_k\hat{k}_l (\hat{\mathbf{k}}^T\widehat{\mathsf{T}}_s\hat{\mathbf{k}}) + \chi_{\mathrm{sh}}\sum_{\mathrm{cyc}(j,k,l)}\hat{k}_j\hat{k}_k v_{s,l} + \chi_\perp\sum_{\mathrm{cyc}(j,k,l)}\hat{k}_j \widehat{T}_{s,\perp,kl}\right].$$
Direct contraction with $i k_l = i|k|\hat{k}_l$ using $\hat{k}_l\hat{k}_l = 1$, $\hat{k}_l v_{s,l} = 0$, and $\hat{k}_l \widehat{T}_{s,\perp,kl} = 0$ immediately verifies all three channels with exact unit prefactors:
$$i k_l \left(\sum_{\mathrm{cyc}(j,k,l)} \hat{k}_j\hat{k}_k v_{s,l}\right) = i|k|\left(0 + \hat{k}_k v_{s,j} + \hat{k}_j v_{s,k}\right) = i|k|\,\widehat{T}_{s,\mathrm{sh},jk},$$
$$i k_l \left(\sum_{\mathrm{cyc}(j,k,l)} \hat{k}_j \widehat{T}_{s,\perp,kl}\right) = i|k|\left(0 + 0 + \widehat{T}_{s,\perp,jk}\right) = i|k|\,\widehat{T}_{s,\perp,jk},$$
giving $i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}} = \mathcal{D}_{s,jk}^{\mathrm{unmag}}$ identically. In nonlinear simulations, $\bar{n}_s = \langle n_s \rangle$ and $v_{\mathrm{th},s} = \langle\sqrt{2p_s/(n_s m_s)}\rangle$ denote box-averaged background values in the spectral operator.

### 3. Rank-3 Lorentz Gyration Resolvent Across $k_\perp\rho_s \sim 1$ & Magnetized 3+1 + Whistler Response ($k\rho_s \ll 1$)

To bridge magnetization without arbitrary switching functions, consider the linearized third-moment heat-flux balance between Landau phase-mixing damping $\nu_L = \chi |k_\perp| v_{\mathrm{th},s}$ and Lorentz gyration $\Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(3)}$:
$$\left(\nu_L \mathcal{I} - \Omega_s \mathcal{G}_{\hat{\mathbf{b}}}^{(3)}\right)\mathsf{Q}_s = \nu_L \mathsf{Q}_s^{\mathrm{unmag}}, \qquad \left(\mathcal{G}_{\hat{\mathbf{b}}}^{(3)}[\mathsf{Q}]\right)_{ijk} = \sum_{\mathrm{cyc}(i,j,k)} \epsilon_{ilm} Q_{ljk} \hat{b}_m.$$
In the plane perpendicular to $\hat{\mathbf{b}} = \hat{\mathbf{z}}$, the 4-component symmetric rank-3 vector $(Q_{xxx}, Q_{xxy}, Q_{xyy}, Q_{yyy})^T$ transforms under
$$\mathsf{G}_3 = \begin{pmatrix} 0 & 3 & 0 & 0 \\ -1 & 0 & 2 & 0 \\ 0 & -2 & 0 & 1 \\ 0 & 0 & -3 & 0 \end{pmatrix}, \qquad \mathrm{spec}(\mathsf{G}_3) = \{\pm i,\;\pm 3i\}.$$
Exact inversion of $(\mathsf{I}_4 - x\mathsf{G}_3)$ with $x \equiv \Omega_s / (\chi k_\perp v_{\mathrm{th},s})$ yields strictly positive partial-fraction attenuation factors for the diagonal flux-response channels:
$$w_{\perp,\parallel}(x) = (\mathsf{I}_4 - x\mathsf{G}_3)^{-1}_{11} = \frac{1 + 7x^2}{(1+x^2)(1+9x^2)} = \frac{3}{4}\frac{1}{1+x^2} + \frac{1}{4}\frac{1}{1+9x^2},$$
$$w_{\perp,\mathrm{sh}}(x) = w_{\perp,\perp}(x) = (\mathsf{I}_4 - x\mathsf{G}_3)^{-1}_{22} = \frac{1 + 3x^2}{(1+x^2)(1+9x^2)} = \frac{1}{4}\frac{1}{1+x^2} + \frac{3}{4}\frac{1}{1+9x^2},$$
while the mixed $(Q_{xzz}, Q_{yzz})$ doublet has eigenvalues $\pm i$, giving $w_{\perp,zz}(x) = (1+x^2)^{-1}$. Every weight is smooth and non-singular at $\mathbf{B}=0$ ($w_\perp(0) = 1$) and decays as $\mathcal{O}((k_\perp\rho_s)^2)$ as $k_\perp\rho_s \to 0$.

Gyromotion suppresses **only perpendicular streaming**, never parallel streaming along $\hat{\mathbf{b}}$. In the magnetized limit ($k\rho_s \ll 1$), the field-aligned complement activates smoothly:
- **Linearized field-aligned dissipation (for homogeneous $\mathbf{B}_0$):** $\mathcal{D}_s^{\mathrm{mag}}$ is diagonal in the $\hat{\mathbf{b}}$-frame with entries $(1 - w_{\perp,\parallel})\chi_\parallel |k_\parallel| T_{\parallel\parallel}$, $(1 - w_{\perp,\mathrm{sh}})\chi_{\mathrm{sh}} |k_\parallel| T_{\parallel\perp}$, $(1 - w_{\perp,\perp})\chi_\perp |k_\parallel| T_{\perp\perp}$.
- **Nonlinear 3D magnetized 3+1 SHD parallel heat fluxes (Squire et al. 2023; Majeski et al. 2024):**
  Evaluating the nonlocal field-aligned Hilbert operator $|\nabla_\parallel|^{-1}\nabla_\parallel$ along strongly tangled 3D dynamo field lines is neither diagonal in real nor Fourier space. Following the standard computational Landau-fluid approximation of Squire et al. (2023, `arXiv:2303.00468`, Sec. 3.1.2, citing Sharma et al. 2006) and Majeski, Kunz & Squire (2024, `arXiv:2405.02418`, Sec. 2.1), we replace $|k_\parallel|$ in the SHD denominators by the fixed outer-scale parallel wavenumber
  $$k_{\parallel,\mathrm{eff}} \equiv 2 k_0 = \frac{4\pi}{L},$$
  which also matches the saturated parallel fold wavenumber $k_\parallel L/(2\pi) \approx 2\text{--}3$ measured in 3D collisionless kinetic dynamos (Zhou et al. 2024, `arXiv:2308.01924`, Sec. 3.2). The magnetized 3+1 SHD heat fluxes are weighted by the box-scale magnetization factor $w_{\mathrm{mag,box},s} = [1 + (k_0\rho_{\mathrm{rms},s})^2]^{-1}$ (with $\rho_{\mathrm{rms},s} = \bar{v}_{\mathrm{th},s}/|\Omega_{\mathrm{rms},s}|$) and the local null-regularized mirror weight $w_{\mathrm{mir},s} = \Omega_s^2 / (\Omega_s^2 + \frac{1}{2}k_{\parallel,\mathrm{eff}}^2 v_{\mathrm{th}\parallel,s}^2) = \mathcal{O}(B^2)$:
  $$q_{\parallel,s}^{\mathrm{SHD}} = -\chi_\parallel \frac{v_{\mathrm{th}\parallel,s}}{k_{\parallel,\mathrm{eff}}} w_{\mathrm{mir},s}\, \nabla_\parallel p_{\parallel,s}, \qquad q_{\perp,s}^{\mathrm{SHD}} = -\chi_\perp \frac{v_{\mathrm{th}\parallel,s}}{k_{\parallel,\mathrm{eff}}} w_{\mathrm{mir},s}\!\left[\nabla_\parallel p_{\perp,s} - p_{\perp,s}\!\left(1 - \frac{p_{\perp,s}}{p_{\parallel,s}}\right)\!\nabla_\parallel \ln B\right].$$
  Because $w_{\mathrm{mir},s} = \mathcal{O}(B^2)$ vanishes quadratically at magnetic nulls while approaching $1$ when $k_{\parallel,\mathrm{eff}}\rho_s \ll 1$, it eliminates any $\nabla_\parallel\ln B$ singularity while recovering the exact kinetic mirror threshold $\Delta_s = 1/\beta_{\perp,s}$ in the magnetized limit.
- **Species-specific ion vs. electron heat-flux cap & energy-conserving update:** Both species obey free-streaming saturation $q_{\mathrm{fs},s} = p_s v_{\mathrm{th}\parallel,s}$. For **electrons** at $\beta_e > 1$, oblique whistler microinstabilities additionally cap parallel heat transport at the marginal bound $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3 / \beta_e = 3\,p_e v_{\mathrm{th},e}/\beta_e$ (Komarov et al. 2018, `arXiv:1711.11462`, Eq. 4.1, where $v_{\mathrm{th},e} = \sqrt{2T_e/m_e}$ and $q_0 = m_e n_e v_{\mathrm{th},e}^3 = 2p_e v_{\mathrm{th},e}$; Perrone et al. 2024, `arXiv:2402.06718`, Eq. 5), applied via the smooth harmonic limiter
  $$q_{\parallel/\perp,s} = \frac{q_{\parallel/\perp,s}^{\mathrm{SHD}}}{\sqrt{1 + (q_{\parallel/\perp,s}^{\mathrm{SHD}} / q_{\mathrm{cap},s})^2}}, \qquad q_{\mathrm{cap},i} = q_{\mathrm{fs},i}, \qquad q_{\mathrm{cap},e} = \min\!\left(q_{\mathrm{fs},e},\;\frac{3\,p_e v_{\mathrm{th}\parallel,e}}{\max(\beta_e, 1)}\right).$$
  The gyrotropic pressure increments $\Delta p_{\parallel,s}^{\mathrm{raw}} = w_{\mathrm{mag,box},s}\Delta t[-\nabla\cdot(q_{\parallel,s}\hat{\mathbf{b}}) + 2q_{\perp,s}\nabla\cdot\hat{\mathbf{b}}]$ and $\Delta p_{\perp,s}^{\mathrm{raw}} = w_{\mathrm{mag,box},s}\Delta t[-\nabla\cdot(q_{\perp,s}\hat{\mathbf{b}}) - q_{\perp,s}\nabla\cdot\hat{\mathbf{b}}]$ satisfy $\frac{1}{2}\Delta p_{\parallel,s}^{\mathrm{raw}} + \Delta p_{\perp,s}^{\mathrm{raw}} = -w_{\mathrm{mag,box},s}\Delta t\,\nabla\cdot[(\frac{1}{2}q_{\parallel,s} + q_{\perp,s})\hat{\mathbf{b}}]$, whose box integral vanishes identically. To guarantee positivity without breaking energy conservation (unlike per-cell asymmetric clipping), both increments are multiplied by a single global scalar CFL factor $s_{\mathrm{lim}} = \min\!\left(1,\, 0.25/\max_{\mathbf{x}}(|\Delta p_\parallel^{\mathrm{raw}}|/p_\parallel,\,|\Delta p_\perp^{\mathrm{raw}}|/p_\perp)\right)$, preserving $\int(\frac{1}{2}p_{\parallel,s} + p_{\perp,s})\,\mathrm{d}^3x$ to machine precision ($\le 1.8\times 10^{-15}$).

### 4. Trace-Preserving Bohm-Bounded Microinstability & Geometric Scattering ($\mathsf{C}_s[\mathsf{P}_s]$)

When Larmor-scale mirror, firehose, or whistler fluctuations are unresolved on a macroscale grid ($\rho_s < \Delta x$), $\mathsf{C}_s[\mathsf{P}_s] = -\nu_{\mathrm{eff},s}(\mathsf{P}_s - p_s\mathsf{I})$ supplies **strictly trace-preserving** pitch-angle isotropization ($\mathrm{Tr}\,\mathsf{C}_s[\mathsf{P}_s] \equiv 0$, verified to $\le 1.8\times 10^{-15}$ per step; no isotropic pressure relaxation toward $p_{0,s}$), with total scattering rate
$$\nu_{\mathrm{eff},s} = \underbrace{w_{\mathrm{box},s}\frac{v_{\mathrm{th},s} k_{\parallel,\mathrm{fld}}}{2\pi}}_{\text{fold-end streaming}} + \underbrace{w_{\mathrm{box},s}|\Omega_s|\exp\!\left(-\frac{1}{K_{\mathrm{curv}}\rho_s}\right)}_{\text{curvature scattering}} + \underbrace{w_{\mathrm{sub},s}|\Omega_s| W_s}_{\text{microinstability }\le |\Omega_s|},$$
where $K_{\mathrm{curv}} = |(\hat{\mathbf{b}}\cdot\nabla)\hat{\mathbf{b}}|$, $k_{\parallel,\mathrm{fld}} = \mathrm{clip}\!\left(\sqrt{\langle K_{\mathrm{curv}}^2 B^4\rangle/\langle B^4\rangle},\, k_0,\, k_{\max}\right)$, $w_{\mathrm{box},s} = [1 + (k_0\rho_s)^2]^{-1}$, $w_{\mathrm{sub},s} = [1 + (k_{\max}\rho_s)^2]^{-1}$, and the subgrid dimensionless fluctuation energy $W_s = \langle|\delta\mathbf{B}_{\mathrm{micro}}|^2\rangle/B^2 \in [W_{\min}, 1]$ ($W_{\min} = 10^{-6}$, giving $\nu_{\mathrm{micro},s} \sim |\Omega_s| W_s$ per Melville, Schekochihin & Kunz 2016 `arXiv:1512.08131` Eq. 11) obeys the logistic quasilinear evolution equation
$$\frac{\mathrm{d}W_s}{\mathrm{d}t} = \left(2\gamma_{\mathrm{inst},s} - \gamma_{\mathrm{damp},s}\right) W_s(1 - W_s), \qquad \gamma_{\mathrm{inst},s} = \gamma_{\mathrm{mir},s} + \gamma_{\mathrm{fh},s}.$$
Every growth-rate and decay-rate coefficient is derived analytically or taken directly from primary kinetic theory and hybrid-PIC measurements:
1. **Linear mirror maximum growth rate $\gamma_{\mathrm{mir},s}$ (derived from Rincon, Schekochihin & Cowley 2015 `arXiv:1407.4707` Eq. 20):**
   For a bi-Maxwellian with $\Delta_s = p_{\perp,s}/p_{\parallel,s} - 1$ and mirror excess $\Lambda_{\mathrm{mir},s} = \max(0, \Delta_s - \beta_{\perp,s}^{-1})$, evaluating the asymptotic linear mirror dispersion relation of Rincon, Schekochihin & Cowley (2015, Eq. 20, following Hellinger 2007) gives $\Gamma_2 = 2\Lambda_{\mathrm{mir},s}$, $\sqrt{2/\pi}\,\tilde{v} = v_{\mathrm{th}\parallel,s}/[2\sqrt{\pi}(1+\Delta_s)]$, and $\tilde{\rho}^2 = \Delta_s \rho_{\perp,s}^2$, so
   $$\gamma_{\mathrm{lin}}(k_\parallel, k_\perp) = \frac{|k_\parallel| v_{\mathrm{th}\parallel,s}}{\sqrt{\pi}(1+\Delta_s)}\!\left[\Lambda_{\mathrm{mir},s} - \frac{3}{4}\Delta_s k_\perp^2 \rho_{\perp,s}^2 - \left(\frac{1}{\beta_{\perp,s}} + \frac{\Delta_s}{2(1+\Delta_s)}\right)\frac{k_\parallel^2}{k_\perp^2}\right].$$
   Maximizing analytically over $k_\perp$ (yielding $k_\perp^2 = \sqrt{C_A/A}\,|k_\parallel|$) and then over $k_\parallel$ (yielding $|k_\parallel|^* = \Lambda_{\mathrm{mir},s}/(4\sqrt{A C_A})$) yields
   $$\gamma_{\mathrm{mir},\max}^{\mathrm{RSC15}} = \frac{|\Omega_s|}{8\sqrt{\pi}(1+\Delta_s)^{3/2}} \frac{\Lambda_{\mathrm{mir},s}^2}{\sqrt{\frac{3}{4}\Delta_s\!\left(\frac{1}{\beta_{\perp,s}} + \frac{\Delta_s}{2(1+\Delta_s)}\right)}}.$$
   In the near-threshold limit ($\Delta_s \to \beta_{\perp,s}^{-1} \ll 1$), $\sqrt{\frac{3}{4}\beta_{\perp,s}^{-1} \cdot \frac{3}{2}\beta_{\perp,s}^{-1}} = \frac{3}{2\sqrt{2}}\beta_{\perp,s}^{-1}$, yielding the exact analytical near-threshold growth rate
   $$\gamma_{\mathrm{mir},0,s} = C_{\mathrm{mir}} \frac{\beta_{\perp,s} |\Omega_s| \Lambda_{\mathrm{mir},s}^2}{\max(1 + \Delta_s, 0.2)}, \qquad C_{\mathrm{mir}} \equiv \frac{\sqrt{2}}{12\sqrt{\pi}} = \frac{1}{6\sqrt{2\pi}} \approx \frac{1}{15.04},$$
   while in the large-anisotropy limit ($\Delta_s \gg 1$), $\gamma_{\mathrm{mir},\max}^{\mathrm{RSC15}}$ approaches the finite ceiling
   $$\gamma_{\mathrm{mir,cap},s} \equiv C_{\mathrm{mir,cap}}|\Omega_s|, \qquad C_{\mathrm{mir,cap}} = \frac{1}{2\sqrt{6\pi}} \approx 0.1152.$$
   Combining the two analytical limits smoothly via $\gamma_{\mathrm{mir},s} = \gamma_{\mathrm{mir},0,s}/\sqrt{1 + (\gamma_{\mathrm{mir},0,s}/\gamma_{\mathrm{mir,cap},s})^2}$ requires **zero empirical fitting constants** and matches the exact full-Stix hot-plasma kinetic Vlasov maximum mirror growth rate within $1.06\text{--}1.27\times$ across $\beta_\parallel \in [40, 100]$ and $1.2\times\text{--}2.0\times$ threshold (Section 2F).
2. **Oblique firehose maximum growth rate $\gamma_{\mathrm{fh},s}$ (Kunz, Schekochihin & Stone 2014 `arXiv:1402.0010`, p. 2):**
   For firehose excess $\Lambda_{\mathrm{fh},s} = \max(0, -2\beta_{\parallel,s}^{-1} - \Delta_s)$, Kunz, Schekochihin & Stone (2014, p. 2) give the dominant oblique firehose growth rate $\gamma \simeq k_\parallel\rho_i |\Omega_i| \sqrt{\Lambda_{\mathrm{fh}}/2}$ peaking at $(k_\parallel\rho_i)_* \approx (k_\perp\rho_i)_* \approx 0.4$. Adopting the fixed peak wavenumber $(k_\parallel\rho_s)_* = 0.4$ yields
   $$\gamma_{\mathrm{fh},s} = C_{\mathrm{fh}} |\Omega_s| \sqrt{\Lambda_{\mathrm{fh},s}}, \qquad C_{\mathrm{fh}} \equiv \frac{0.4}{\sqrt{2}} \approx 0.2828,$$
   which matches the exact full-Stix oblique firehose growth rate within $0.87\text{--}0.96\times$ across $\beta_\parallel \in [40, 100]$ (Section 2F) and is automatically bounded above by $0.283|\Omega_s|$ for all physical positive pressures ($\Delta_s > -1 \implies \Lambda_{\mathrm{fh},s} < 1$), eliminating any ad-hoc growth-rate cap.
3. **Microturbulence free-decay rate $\gamma_{\mathrm{damp},s}$ (Melville, Schekochihin & Kunz 2016 `arXiv:1512.08131`, Figs. 4 & 12):**
   Once external driving ceases, Larmor-scale firehose and mirror fluctuations decay on the timescale $\sim \beta/\Omega_s$ (Melville, Schekochihin & Kunz 2016, Eq. 13 and Eq. 25), with hybrid-PIC fits $\gamma_{\mathrm{damp,fh}} = 0.90\,|\Omega_s|/\beta$ (Fig. 4) and $\gamma_{\mathrm{damp,mir}} = 0.19\,|\Omega_s|/\beta$ (Fig. 12). We adopt these directly:
   $$\gamma_{\mathrm{damp},s} = \frac{c_{\mathrm{damp}}(\Delta_s)\,|\Omega_s|}{\max(\beta_{\parallel,s}, 1)}, \qquad c_{\mathrm{damp}}(\Delta_s) = \begin{cases} 0.19, & \Delta_s \ge 0 \text{ (mirror)}, \\ 0.90, & \Delta_s < 0 \text{ (firehose)}. \end{cases}$$

The exact logistic update $W_s(t+\Delta t) = W_s / [W_s + (1-W_s)\exp(-(2\gamma_{\mathrm{inst},s}-\gamma_{\mathrm{damp},s})\Delta t)]$ is unconditionally bounded in $[W_{\min}, 1]$ and automatically transitions between Phase IV marginal regulation ($W_{\mathrm{eq}} \approx \frac{3|S_\parallel|\beta_s}{C_{\mathrm{thr}}|\Omega_s|} < 1$) and Phase III Bohm-capped overshoot ($W_s \to 1$, $\nu_{\mathrm{micro},s} \le |\Omega_s|$, $|\Delta_s| \approx 3|S_\parallel|/|\Omega_s|$).

### 5. Closed-Form Effective Magnetofluid Anisotropic Stress Tensor $\mathbf{\Pi}_s$

In the quasi-steady viscous limit ($|\omega| \ll \nu_{\mathrm{tot},s}(\mathbf{k})$), the traceless pressure-tensor equation reduces to
$$\left(\nu_{\mathrm{tot},s}(\mathbf{k})\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}\right)\mathbf{\Pi}_s = -p_s\mathsf{W}_s, \qquad \mathsf{W}_s = \nabla\mathbf{u}_s + (\nabla\mathbf{u}_s)^T - \frac{2}{3}(\nabla\cdot\mathbf{u}_s)\mathsf{I},$$
where $\nu_{\mathrm{tot},s}^{(m)}(\mathbf{k})$ combines the active heat-flux damping and $\nu_{\mathrm{eff},s}$. Decomposing the 5-dimensional space of symmetric traceless tensors into the three mutually orthogonal eigenspaces of $(\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})^2$ with eigenvalues $0, -1, -4$:
$$\mathsf{W}_s^{(0)} = \frac{3}{2}\!\left(\hat{\mathbf{b}}\hat{\mathbf{b}} - \frac{1}{3}\mathsf{I}\right)\!(\hat{\mathbf{b}}\hat{\mathbf{b}}:\mathsf{W}_s), \qquad \mathsf{W}_s^{(1)} = \mathsf{P}_\perp\mathsf{W}_s\hat{\mathbf{b}}\hat{\mathbf{b}} + \hat{\mathbf{b}}\hat{\mathbf{b}}\mathsf{W}_s\mathsf{P}_\perp, \qquad \mathsf{W}_s^{(2)} = \mathsf{W}_s - \mathsf{W}_s^{(0)} - \mathsf{W}_s^{(1)},$$
with $\mathsf{P}_\perp = \mathsf{I} - \hat{\mathbf{b}}\hat{\mathbf{b}}$, exact inversion gives
$$\mathbf{\Pi}_s = -\eta_{0,s}\mathsf{W}_s^{(0)} - \eta_{1,s}\mathsf{W}_s^{(2)} - \eta_{2,s}\mathsf{W}_s^{(1)} - \eta_{3,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(2)}] - \eta_{4,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(1)}],$$
$$\eta_{0,s} = \frac{p_s}{\nu_{\mathrm{tot},s}^{(0)}}, \quad \eta_{1,s} = \frac{p_s\nu_{\mathrm{tot},s}^{(2)}}{(\nu_{\mathrm{tot},s}^{(2)})^2 + 4\Omega_s^2}, \quad \eta_{2,s} = \frac{p_s\nu_{\mathrm{tot},s}^{(1)}}{(\nu_{\mathrm{tot},s}^{(1)})^2 + \Omega_s^2}, \quad \eta_{3,s} = \frac{p_s\Omega_s}{(\nu_{\mathrm{tot},s}^{(2)})^2 + 4\Omega_s^2}, \quad \eta_{4,s} = \frac{p_s\Omega_s}{(\nu_{\mathrm{tot},s}^{(1)})^2 + \Omega_s^2}.$$
Because $\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}$ is skew-symmetric under the Frobenius inner product, $\mathsf{W}_s : \mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s] \equiv 0$ identically (gyroviscosity is strictly dissipationless), and viscous heating is strictly non-negative:
$$-\mathbf{\Pi}_s : \nabla\mathbf{u}_s = \frac{1}{2}\!\left(\eta_{0,s}\|\mathsf{W}_s^{(0)}\|_F^2 + \eta_{1,s}\|\mathsf{W}_s^{(2)}\|_F^2 + \eta_{2,s}\|\mathsf{W}_s^{(1)}\|_F^2\right) \ge 0.$$
This unified stress tensor bridges continuously from unmagnetized collisionless shear viscosity $\eta_{\mathrm{unmag},s}(k) = n_s m_s v_{\mathrm{th},s}/(\sqrt{\pi}|k|)$ as $\Omega_s\to 0$, through intermediate two-species decoupling ($\rho_e \ll k^{-1} \ll \rho_i$), to magnetized Braginskii parallel viscosity $\eta_{0,s} = p_s/\nu_{\mathrm{eff},s}$ plus FLR gyroviscosity $\eta_{3,s} = p_s/(4\Omega_s)$, $\eta_{4,s} = p_s/\Omega_s$ as $\Omega_s \gg \nu_{\mathrm{tot},s}$.

### 6. Complete Closure Specification & Qualification of Parameter-Free Claims

To specify every quantity required by `UM10`/`QN-UM10` unambiguously and qualify the "zero free parameters" claim accurately: **the closure has zero per-run retuned parameters**, meaning every numerical constant below is fixed once from analytical kinetic theory or published kinetic simulations and held identical across every linear and nonlinear test without retuning to any benchmark. It is **not** free of fixed modeling constants; the table below classifies every constant in the closure and solver:

| Quantity / Constant | Value / Formula | Classification | Exact Origin / Justification |
| :--- | :--- | :--- | :--- |
| $\chi_\parallel, \chi_{\mathrm{sh}}, \chi_\perp$ | $2/\sqrt{\pi},\; \sqrt{\pi}/2,\; 1/\sqrt{\pi}$ | Analytically derived | Low/high-$\zeta$ Padé matching to kinetic $R(\zeta)$ (Sec. 2; Hunana et al. 2019) |
| Rank-3 resolvent weights | $(\frac{3}{4},\frac{1}{4}),\;(\frac{1}{4},\frac{3}{4})$ with poles $(1,9)$ | Analytically derived | Exact inversion of $(\mathsf{I}_4 - x\mathsf{G}_3)$ (Sec. 3) |
| $C_{\mathrm{mir}},\; C_{\mathrm{mir,cap}}$ | $\frac{\sqrt{2}}{12\sqrt{\pi}} \approx \frac{1}{15.04},\; \frac{1}{2\sqrt{6\pi}} \approx 0.1152$ | Analytically derived | Near-threshold & large-$\Delta$ maxima of Rincon, Schekochihin & Cowley (2015) Eq. (20) |
| $(k_\parallel\rho_s)_* \Rightarrow C_{\mathrm{fh}}$ | $0.4 \Rightarrow 0.4/\sqrt{2} \approx 0.2828$ | Literature-sourced kinetic constant | Peak oblique firehose wavenumber, Kunz, Schekochihin & Stone (2014, p. 2); Stix verified in Sec. 2F |
| $c_{\mathrm{damp,mir}},\; c_{\mathrm{damp,fh}}$ | $0.19,\; 0.90$ | Literature-sourced kinetic fits | Free-decay fits in Melville, Schekochihin & Kunz (2016, Figs. 12 & 4) |
| Whistler heat-flux prefactor | $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3/\beta_e = 3p_e v_{\mathrm{th},e}/\beta_e$ | Literature-sourced kinetic fit | Marginal whistler heat flux, Komarov et al. (2018, Eq. 4.1) & Perrone et al. (2024, Eq. 5) |
| $k_{\parallel,\mathrm{eff}}$ | $2k_0 = 4\pi/L$ | Fixed modeling stand-in | Standard computational SHD outer-scale stand-in (Squire et al. 2023 Sec. 3.1.2; Majeski et al. 2024 Sec. 2.1); sensitivity tested across $\{k_0, 2k_0, 4k_0\}$ in Sec. 6C |
| $W_{\min},\; W_{\max}$ | $10^{-6},\; 1$ | Subgrid seed floor & Bohm cap | Prevents $W=0$ absorbing state; enforces Bohm bound $\nu_{\mathrm{micro},s} \le |\Omega_s|$ |
| $\nu_H$ (3D spectral); $k_{\mathrm{filt}}$ (2D) | $0.08(\Delta x/\pi)^4$; $\exp(-0.05\Delta t(k/k_{\max})^{12})$ | Numerical grid stabilization | Standard pseudo-spectral dealiasing hyperdissipation (not part of analytical closure) |

### 7. Proof of Theorems 1–3

- **Theorem 1 (Thermodynamic Realizability & Necessity of Gyro-Averaged $\mathcal{D}_s^{\mathrm{mag}}$):**
  In the Frobenius-orthonormal 6-vector basis $(T_{xx}, T_{yy}, T_{zz}, \sqrt{2}T_{xy}, \sqrt{2}T_{xz}, \sqrt{2}T_{yz})^T$, $\mathcal{D}_s^{\mathrm{unmag}}(\mathbf{k})$ is real symmetric with eigenvalues $\{\chi_\parallel w_{\perp,\parallel}, \chi_{\mathrm{sh}} w_{\perp,\mathrm{sh}}(\times 2), \chi_\perp w_{\perp,\perp}(\times 3)\} |k|v_{\mathrm{th},s} > 0$, while the field-aligned $\mathcal{D}_s^{\mathrm{mag}}(\mathbf{k})$ is diagonal in the $\hat{\mathbf{b}}$-frame with non-negative entries $\{(1-w_{\perp,\parallel})\chi_\parallel, (1-w_{\perp,\mathrm{sh}})\chi_{\mathrm{sh}}(\times 2), (1-w_{\perp,\perp})\chi_\perp(\times 3)\} |k_\parallel|v_{\mathrm{th},s} \ge 0$. Being a sum of two symmetric positive-semidefinite matrices, $\mathcal{H}_s = \mathcal{D}_s^{\mathrm{unmag}} + \mathcal{D}_s^{\mathrm{mag}} \succeq 0$ for all $(\theta, k\rho_s)$ (with strict positivity $\min\lambda(\mathcal{H}_s) > 0$ at finite $k\rho_s$). By contrast, retaining an unbalanced off-diagonal rank-3 magnetized flux component $Q_{xzz} = -i\,\mathrm{sgn}(k_\parallel)\chi_{\mathrm{sh}} T_{xz}$ introduces an off-diagonal entry $\frac{k_\perp}{\sqrt{2}k_\parallel}\chi_{\mathrm{sh}}$ in $D_{zz,xz}$ with no balancing $k_\perp$ diagonal damping, producing negative Hermitian eigenvalues ($\min\lambda = -30.33$ at $k_\perp/k_\parallel = 100$) and unphysical anti-damping. Nonlinearly, for the Gaussian entropy density $S_{G,s} = \frac{1}{2}n_s\ln\det\mathsf{P}_s$, trace-preserving $\mathsf{C}_s[\mathsf{P}_s] = -\nu_{\mathrm{eff},s}(\mathsf{P}_s - p_s\mathsf{I})$ yields
  $$\left.\frac{\mathrm{d}S_{G,s}}{\mathrm{d}t}\right|_{\mathsf{C}} = \frac{1}{2}n_s\nu_{\mathrm{eff},s}\left[\frac{\mathrm{Tr}\,\mathsf{P}_s}{3}\mathrm{Tr}(\mathsf{P}_s^{-1}) - 3\right] = \frac{1}{2}n_s\nu_{\mathrm{eff},s}\left[\frac{\sum \lambda_a}{3}\sum \lambda_a^{-1} - 3\right] \ge 0$$
  by the AM–HM inequality, vanishing iff $\mathsf{P}_s = p_s\mathsf{I}$. Under Strang splitting, exact Rodrigues orthogonal conjugation $\mathsf{P}_s \mapsto \mathsf{R}\mathsf{P}_s\mathsf{R}^T$ and convex exponential isotropization $\mathsf{P}_s \mapsto p_s\mathsf{I} + e^{-\nu_{\mathrm{eff},s}\Delta t}(\mathsf{P}_s - p_s\mathsf{I})$ strictly preserve $\mathsf{P}_s \succ 0$ and $\mathrm{Tr}\,\mathsf{P}_s$.

- **Theorem 2 (Intermediate-Regime Ion-Weibel Suppression & Hybridization, $\rho_e \ll k^{-1} \ll \rho_i$):**
  Consider unmagnetized bi-Maxwellian ions ($k\rho_i \gg 1$, $\Delta_i = T_{i\perp}/T_{i\parallel}-1$ or $T_{iy,z}/T_{ix}-1$) and magnetized isotropic electrons ($b_e = \frac{1}{2}k_\perp^2\rho_e^2 \ll 1$, $|\omega| \ll |\Omega_e|$) in a mean field $\mathbf{B}_0 = B_0\hat{\mathbf{z}}$:
  1. **Perpendicular O-mode ($\mathbf{k} = k\hat{\mathbf{x}}, \delta\mathbf{E} \parallel \hat{\mathbf{z}}$):** For $|\omega| \ll |\Omega_e|$, only the $n=0$ cyclotron harmonic survives in the magnetized electron susceptibility, giving $\chi_{zz}^{(e)} = -(\omega_{pe}^2/\omega^2)\Gamma_0(b_e)$ ($\Gamma_n(b) \equiv I_n(b)e^{-b}$). The dispersion relation $k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e) + 1 - (1+\Delta_{iz})R(\zeta_i) = 0$ requires $\Delta_{iz} > k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e) \to m_i/m_e$ ($1834.0$ at $m_i/m_e=1836, \beta=100, kd_i=0.2$), completely stabilizing O-mode ion Weibel.
  2. **Perpendicular X-mode ($\mathbf{k} = k\hat{\mathbf{x}}, \delta\mathbf{E} \perp \hat{\mathbf{z}}$):** Solving the coupled $(E_x, E_y)$ electrostatic-electromagnetic $2\times 2$ dielectric system with magnetized electron $\mathbf{E}\times\mathbf{B}$ diamagnetic and ambipolar compression terms ($\chi_{xx}^{(e)} \simeq \frac{2\omega_{pe}^2}{k^2 v_{\mathrm{th},e}^2}(1-\Gamma_0)$, $\chi_{xy}^{(e)} \simeq i\frac{\omega_{pe}^2}{\omega\Omega_e}(\Gamma_0-\Gamma_1)$, $\chi_{yy}^{(e)} \simeq \frac{2\omega_{pe}^2}{\omega^2}b_e(\Gamma_0-\Gamma_1)$) yields the low-frequency ($|\omega|\ll|\Omega_e|$) instability threshold $\Delta_{iy} > k^2 d_i^2\left[1 + \beta_e(\Gamma_0-\Gamma_1) + \frac{1}{2}\beta_i(\Gamma_0-\Gamma_1)^2\right] \to k^2\rho_i^2\!\left(\frac{1}{2} + \frac{T_e}{T_i} + \frac{1}{\beta_i}\right)$ as $b_e \ll 1$ ($6.03$ vs. asymptotic $6.04$ at $k\rho_i = 2.0$), eliminating X-mode ion Weibel on all unmagnetized ion scales $k\rho_i > 1$.
  3. **Surviving parallel mode ($\mathbf{k} \parallel \mathbf{B}_0$):** Cold magnetized electrons contribute the Hall whistler term $\pm\omega/\Omega_i$, yielding $k_\parallel^2 d_i^2 \pm \omega/\Omega_i + 1 - (1+\Delta_i)R((\omega\mp\Omega_i)/(k_\parallel v_{\mathrm{th},i})) = 0$. The real frequency shifts onto the whistler/Alfvén ion-cyclotron branch ($\omega_r \le \frac{\Delta_i}{1+\Delta_i}\Omega_i$), shifting the unstable cutoff down from $k d_i = \sqrt{\Delta_i} = 0.50$ to $k d_i \approx 0.23$ and suppressing the growth rate by $0.022\times\text{--}0.278\times$ relative to naive unmagnetized ion-Weibel estimates (Zhou et al. 2024 Sec. II). UM10 retains full parallel streaming along $\hat{\mathbf{b}}$ and captures this hybrid mode within $0.54\%\text{--}17.55\%$ across $m_i/m_e \in \{100, 1836\}$.

- **Theorem 3 (Double-Error Cancellation in Local-$k_0$ Relaxation Closures):**
  In the local relaxation closure of Wang et al. (2015) / Hanebring et al. (2026), $\nabla\cdot\mathsf{Q}_\alpha = k_{0,\alpha}\frac{v_{\mathrm{th},\alpha}}{\sqrt{2}}(\mathsf{P}_\alpha - p_\alpha\mathsf{I})$ replaces the nonlocal wavenumber-proportional rate $\chi_{\mathrm{sh}}|k|v_{\mathrm{th},\alpha}$ with a constant rate $\nu_0 = k_{0,\alpha} v_{\mathrm{th},\alpha}/\sqrt{2}$. Equating the two at the stirring wavenumber $k_0 = 2\pi/L$ requires $k_{0,\alpha}/k_0 = \sqrt{2}\chi_{\mathrm{sh}} = \sqrt{\pi/2} = 1.2533$, explaining Hanebring et al. (2026)'s empirical $k_{0,e}/k_0 = 1.3$. At the Weibel scale $k_{\mathrm{w}} \approx 10 k_0$, however, this local rate is $\sim 10\times$ too small, overpredicting $\gamma_{B,\max}$ ($0.0592$ vs. kinetic $0.030\text{--}0.040$), while its non-conservative action on $\mathbf{k}=\mathbf{0}$ spuriously isotropizes homogeneous pressure anisotropy, freezing $\Delta_e(\tau)$ at $0.258$ at $\tau=1.50$ vs. Vlasov's $1.133$ and masking the noiseless $\tau_{\mathrm{lin}}$ delay.

## Verification

All analytical identities (including rank-3 tensor symmetry, unnormalized cyclic-sum divergence, 4D kernel / minimum-norm proof, and linearized bi-Maxwellian Vlasov transverse-flux vanishing), linear dispersion relations across all five magnetization regimes plus full-Stix verification of the subgrid mirror/firehose growth rates, nonlinear 1D-2V Vlasov–Maxwell benchmarks, 2D Zhou (2022)/Hanebring (2026) Fig. 8 Weibel scans, matched 1D-3V hybrid-PIC magnetized firehose/mirror benchmarks, and 3D QN-UM10 fluctuation-dynamo simulations (primary pure trace-preserving runs in 6A, explicit cooling-sink diagnostic and line-959-only ablation in 6B, and $k_{\parallel,\mathrm{eff}} \in \{k_0, 2k_0, 4k_0\}$ sensitivity in 6C) are reproduced with zero per-run retuning by [`verify.py`](file:///workspace/submission/PC-004606/verify.py) (Python 3, stdlib + `numpy` + `scipy` only, no network).

In Section 6, we report both saturation normalizations explicitly:
- $M_0^2 \equiv U_{\mathrm{rms}}^2 / c_{s0}^2$ with $U_{\mathrm{rms}} = \sqrt{\langle |\mathbf{u}|^2\rangle_{t \ge T/3}}$ and initial $c_{s0}^2 = P_t(0)/\rho = 1$ (matching the normalization of the previous submission and reviewer rerun), giving $\beta_{\mathrm{sat}}^{-1}/M_0^2$;
- $M_{\mathrm{sat}}^2 \equiv \langle \rho |\mathbf{u}|^2 / P_t(t)\rangle_{\mathrm{sat}}$ (averaged over the final 6 diagnostic snapshots), giving $\beta_{\mathrm{sat}}^{-1}/M_{\mathrm{sat}}^2 \approx \frac{1}{2} E_B/E_K$ with $E_B/E_K \equiv \langle |\mathbf{B}|^2\rangle_{\mathrm{sat}} / \langle \rho |\mathbf{u}|^2\rangle_{\mathrm{sat}}$.

Command executed: `python3 /workspace/submission/PC-004606/verify.py` (exit code `0`, runtime `148.1s`):

```text
==============================================================================================
SECTION 1: RANK-3 HEAT-FLUX ALGEBRA, VISCOUS STRESS, RESOLVENT & THERMODYNAMIC THEOREMS
==============================================================================================
  [PASS] Rank-3 Q^unmag (unnorm cyc sum): sym_err=4.44e-16, div_err=3.29e-15, 1/3_norm_check=2.75e-15
  [PASS] Rank-3 div map 6x10: rank=6, dim(ker)=4, min_Frob_norm_err=1.38e-14, P_perp^3_Q=1.08e-15, Vlasov_dQ_trans=1.83e-15
  [PASS] Rank-2 viscosity inversion: max_err=3.79e-13, max|W:G_b(W)|=5.33e-15, min(-Pi:grad_u)=3.4402e-02
  [PASS] Rank-3 gyration resolvent: eigs=[-3. -1.  1.  3.]j, max_partial_frac_err=1.11e-16
  [PASS] 6x6 linearized UM10 heat-flux divergence PSD (all theta, k*rho): min_eig(H)=+5.986e-08
  [PASS] Counterexample (naive off-diagonal rank-3 Q^mag at k_perp/k_par=100): min_eig=-30.33 < 0
  [PASS] Nonlinear Gaussian-entropy H-theorem for C[P]: min(dS/dt / (n*nu))=+1.4428e-01 >= 0

==============================================================================================
SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES (FIXED COEFFICIENTS)
==============================================================================================

--- 2A: Unmagnetized Magnetic Landau Damping (B0=0, Delta=0) ---
   k*d_e    Exact Kin         UM10  UM10 err%  Wang k0=1.3  Wang err%    q=0
    0.05  7.04117e-06  7.04599e-06     0.068%  6.91885e-06       1.7%    0.0
    0.10  5.60626e-05  5.62170e-05     0.275%  1.12517e-04     100.7%    0.0
    0.20  4.40204e-04  4.45175e-04     1.129%  2.25814e-03     413.0%    0.0
    0.40  3.28338e-03  3.44843e-03     5.027%  2.27134e-03      30.8%    0.0

--- 2B: Unmagnetized Weibel Instability (B0=0, varying Delta_e) ---
   Delta    g_max Kin   g_max UM10  UM10 err%    g_max q=0   q=0 err%    k_kin   k_um10
   0.005  7.65552e-06  7.64862e-06     -0.09%  1.76555e-04   +2206.2%   0.0409   0.0409
   0.020  6.07238e-05  6.05085e-05     -0.35%  7.03586e-04   +1058.7%   0.0814   0.0814
   0.050  2.36033e-04  2.34027e-04     -0.85%  1.74609e-03    +639.8%   0.1285   0.1285
   0.100  6.49732e-04  6.39357e-04     -1.60%  3.45088e-03    +431.1%   0.1802   0.1815
   0.250  2.38081e-03  2.30062e-03     -3.37%  8.34378e-03    +250.5%   0.2805   0.2826
   0.500  6.02581e-03  5.70267e-03     -5.36%  1.58829e-02    +163.6%   0.3847   0.3906
   1.000  1.41989e-02  1.31173e-02     -7.62%  2.92590e-02    +106.1%   0.5230   0.5313

--- 2C: Intermediate Regime (rho_e << k^-1 << rho_i) Ion-Weibel Suppression & Hybridization ---
  Perpendicular stabilization (m_i/m_e=1836, beta=100, k*d_i=0.2, k*rho_i=2.0, k*rho_e=0.047):
    O-mode threshold Delta_iz > 1834.0  (vs unmagnetized k^2 d_i^2 = 0.040)
    X-mode threshold Delta_iy > 6.03  (asymptotic k^2 rho_i^2*(1/2 + Te/Ti + 1/beta_i) = 6.04)
  Parallel surviving mode (k || B0, beta_i=100, Delta_i=0.25):
  m_i/m_e  k*d_i k*rho_i  g_kin/Om_i  g_UM10/Om_i     err%  g_unmag/Om_i  supp_ratio
      100   0.05    0.50      0.0178       0.0187   +4.65%        0.0642      0.278x
      100   0.10    1.00      0.0326       0.0269  -17.55%        0.1239      0.263x
      100   0.15    1.50      0.0217       0.0190  -12.29%        0.1748      0.124x
      100   0.20    2.00      0.0048       0.0048   +0.54%        0.2129      0.022x
      100   0.35    3.50     -0.0449      -0.0004   STABLE        0.2156      CUTOFF
     1836   0.05    0.50      0.0179       0.0187   +4.84%        0.0642      0.278x
     1836   0.10    1.00      0.0331       0.0273  -17.44%        0.1239      0.267x
     1836   0.15    1.50      0.0233       0.0203  -12.72%        0.1748      0.133x
     1836   0.20    2.00      0.0077       0.0070   -9.30%        0.2129      0.036x
     1836   0.35    3.50     -0.0418      -0.0014   STABLE        0.2156      CUTOFF

--- 2D: Magnetized Mirror Instability (3+1 SHD UM10 vs Exact Kinetic vs CGL q=0) ---
  beta_perp   Delta  g_kin/(k_p v)  g_UM10/(k_p v)  UM10 err%  g_CGL/(k_p v)
       20.0  0.1000       0.026414        0.026866     1.711%    0 (STABLE!)
       50.0  0.0400       0.010985        0.011063     0.709%    0 (STABLE!)
      100.0  0.0200       0.005566        0.005586     0.359%    0 (STABLE!)
      500.0  0.0040       0.001125        0.001126     0.072%    0 (STABLE!)

--- 2E: Magnetized Parallel Firehose + FLR Cutoff (beta_par=100, Delta=-0.05) ---
   k*rho_i   g_kin/Om_i  g_UM10/Om_i     err%  g_Brag/Om_i
      0.05      0.00610      0.00605   -0.80%      0.00612
      0.10      0.01204      0.01166   -3.14%      0.01225
      0.25      0.02707      0.02220  -17.97%      0.03062
      0.45      0.01484      0.01177  -20.73%      0.05511
      0.70      0.00000      0.00000   cutoff      0.08573

--- 2F: Subgrid Max Growth Rates vs Full-Stix Kinetic Vlasov (RSC15 Eq. 20 & KSS14 p. 2) ---
  Mirror (RSC15: C_mir=sqrt(2)/(12*sqrt(pi)), cap=1/(2*sqrt(6*pi)) vs Stix & old ad-hoc br/3.5):
    bp= 40.0 D=0.0292 Lam=0.00486: Stix=0.000059 | UM10_RSC15=0.000063 (1.06x) | old_3.5=0.000270 (4.56x)
    bp= 40.0 D=0.0477 Lam=0.02386: Stix=0.001194 | UM10_RSC15=0.001514 (1.27x) | old_3.5=0.006507 (5.45x)
    bp=100.0 D=0.0119 Lam=0.00198: Stix=0.000025 | UM10_RSC15=0.000026 (1.06x) | old_3.5=0.000112 (4.54x)
    bp=100.0 D=0.0196 Lam=0.00981: Stix=0.000506 | UM10_RSC15=0.000640 (1.26x) | old_3.5=0.002748 (5.43x)
  Oblique Firehose (KSS14: (0.4/sqrt(2))*sqrt(Lam_fh) vs full-Stix):
    bp= 40.0 D=-0.0750 Lam=0.02500: Stix_obl=0.051383 | UM10_KSS14=0.044721 (0.87x)
    bp= 40.0 D=-0.1000 Lam=0.05000: Stix_obl=0.067192 | UM10_KSS14=0.063246 (0.94x)
    bp=100.0 D=-0.0300 Lam=0.01000: Stix_obl=0.031599 | UM10_KSS14=0.028284 (0.90x)
    bp=100.0 D=-0.0400 Lam=0.02000: Stix_obl=0.041600 | UM10_KSS14=0.040000 (0.96x)

==============================================================================================
SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (MAGNETIZATION & SHEAR PHASE MIXING)
==============================================================================================

--- 3A: Magnetization Suppression of Magnetic Landau Damping (Pusztai 2020 Fig. 4b, L/d_e=20, k*d_e=0.3142) ---
  L/rho_e0  Vlasov g/g0    UM10 g/g0  Wang1.3 g/g0   q=0 g/g0
  Unmagnetized baseline (L/rho_e0=0.05): Vlasov g0=1.4909e-03, UM10 g0=1.3917e-03 (err=-6.65%)
      0.05        1.000        0.933         0.904      6.827
      0.50        0.916        0.920         0.892      5.876
      1.50        0.491        0.785         0.801      2.364
      3.00        0.104        0.322         0.580      0.050
      4.50        0.055        0.118         0.387      0.108

--- 3B: Unmagnetized Driven Shear Flow (Zhou et al. 2022 Eq. 2.2, S0=0.2) ---
    tau       Exact(M, <Pyy>, D)        UM10(M, <Pyy>, D)   UM10 Pyy/D err  Wang k0=1.3 D
   0.20 (0.220, 1.021, 0.184)   (0.231, 1.017, 0.147)    0.33% / 20.15%        0.143
   0.42 (0.276, 1.152, 0.397)   (0.314, 1.148, 0.387)    0.38% /  2.42%        0.333
   0.60 (0.278, 1.290, 0.492)   (0.305, 1.309, 0.529)    1.50% /  7.69%        0.371
   1.50 (0.278, 1.990, 1.133)   (0.278, 2.032, 1.126)    2.13% /  0.64%        0.258
  [PASS] Exact steady-state Mach plateau M_inf = 0.2784 vs UM10(1.50) = 0.2782 (Wang k0=1.3 freezes D=0.258)

==============================================================================================
SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) FIG. 8 WEIBEL BENCHMARK (ZERO PER-RUN RETUNING)
==============================================================================================

--- 4A: Noiseless Setup (Hanebring 2026 App. A: L/de=128, S0=0.2, beta_e0^-1=1.41e-6) ---
  UM10 (fixed)    : D(0.42)=0.384 | tau_lin=0.645 | g_max/w_pe=0.0343 | b_sat=1.062e-02
  Wang k0=1.3     : D(0.42)=0.314 | tau_lin=0.387 | g_max/w_pe=0.0592 | b_sat=9.678e-03

--- 4B: PIC-Noise-Matched Scale & Stirring Scan (Zhou 2022 combined_scan.pdf) ---
  L/de=128 S0=0.2 UM10      : tau_lin=0.397 | D(tau)=0.470 (max=0.476) | k_pk*de=0.540 | g_max/w_pe=0.0338 | b_tot_sat=1.303e-02
  L/de=128 S0=0.2 Wang k0=1.3: tau_lin=0.322 | D(tau)=0.250 (max=0.250) | k_pk*de=0.442 | g_max/w_pe=0.0408 | b_tot_sat=8.851e-03
  L/de= 64 S0=0.2 UM10      : tau_lin=0.559 | D(tau)=0.579 (max=0.611) | k_pk*de=0.589 | g_max/w_pe=0.0399 | b_tot_sat=1.457e-02
  L/de= 64 S0=0.2 Wang k0=1.3: tau_lin=0.449 | D(tau)=0.341 (max=0.342) | k_pk*de=0.589 | g_max/w_pe=0.0551 | b_tot_sat=8.419e-03
  L/de= 64 S0=0.3 UM10      : tau_lin=0.453 | D(tau)=0.868 (max=0.932) | k_pk*de=0.589 | g_max/w_pe=0.0562 | b_tot_sat=2.457e-02

==============================================================================================
SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL (ZERO PER-RUN RETUNING)
==============================================================================================

  Firehose Phase IV (b=40,  S=-0.002)  [3|S|beta/Om = 0.24]
    1D-3V Hybrid-PIC: <Delta>=-0.0431 | nu_eff/Om=0.1391 | W or <dB^2>/B0^2=0.898
    UM10 Subgrid    : <Delta>=-0.0470 | nu_eff/Om=0.1277 | W or <dB^2>/B0^2=0.122
    Hard-Wall Lim   : <Delta>=-0.0479 | nu_eff/Om=0.1252 | W or <dB^2>/B0^2=0.000
    CGL (q=0,nu=0)  : <Delta>=-0.6010 | nu_eff/Om=0.0100 | W or <dB^2>/B0^2=0.000

  Firehose Phase III(b=100, S=-0.015)  [3|S|beta/Om = 4.50]
    1D-3V Hybrid-PIC: <Delta>=-0.0654 | nu_eff/Om=0.6878 | W or <dB^2>/B0^2=4.635
    UM10 Subgrid    : <Delta>=-0.0435 | nu_eff/Om=1.0349 | W or <dB^2>/B0^2=0.995
    Hard-Wall Lim   : <Delta>=-0.0193 | nu_eff/Om=2.3275 | W or <dB^2>/B0^2=0.000
    CGL (q=0,nu=0)  : <Delta>=-0.9804 | nu_eff/Om=0.0459 | W or <dB^2>/B0^2=0.000

  Mirror   Phase IV (b=40,  S=+0.005)  [3|S|beta/Om = 0.60]
    1D-3V Hybrid-PIC: <Delta>=+0.0718 | nu_eff/Om=0.2090 | W or <dB^2>/B0^2=0.809
    UM10 Subgrid    : <Delta>=+0.0460 | nu_eff/Om=0.3259 | W or <dB^2>/B0^2=0.327
    Hard-Wall Lim   : <Delta>=+0.0245 | nu_eff/Om=0.6112 | W or <dB^2>/B0^2=0.000
    CGL (q=0,nu=0)  : <Delta>=+5.7919 | nu_eff/Om=0.0026 | W or <dB^2>/B0^2=0.000

  Mirror   Phase III(b=100, S=+0.015)  [3|S|beta/Om = 4.50]
    1D-3V Hybrid-PIC: <Delta>=+0.0802 | nu_eff/Om=0.5608 | W or <dB^2>/B0^2=3.325
    UM10 Subgrid    : <Delta>=+0.0505 | nu_eff/Om=0.8908 | W or <dB^2>/B0^2=0.894
    Hard-Wall Lim   : <Delta>=+0.0099 | nu_eff/Om=4.5643 | W or <dB^2>/B0^2=0.000
    CGL (q=0,nu=0)  : <Delta>=+83.4806 | nu_eff/Om=0.0005 | W or <dB^2>/B0^2=0.000

==============================================================================================
SECTION 6: 3D QN-UM10 MAGNETIZATION-BRIDGING FLUCTUATION DYNAMO (N=12^3, TRACE-PRESERVING)
==============================================================================================

--- 6A: Primary Pure Trace-Preserving QN-UM10 (cool_rate=0, k_par,eff=2*k0, RSC15+KSS14+MSK16) ---
  Pair  L/de=126 weak (f=0.12): U=0.176 M_sat=0.139 | Pt:1.00->1.76 (pi=0.88,pe=0.88) | g*L/U=+1.43
    b:1.0e-05->1.44e-02 | sat/M0^2=0.40 sat/Msat^2=0.64 EB/EK=1.29 | rho(e/i):1.77/1.8->0.047/0.047 | t_mag=0.47/0.47
    Mir/FH/St=0.33/0.13/0.55 | Re_pk/end=0.81/0.73 | wh_e=0.96 | minP=0.47 | dE_mic=8.9e-16 dE_hf=1.3e-15
  Pair  L/de=126 med  (f=0.22): U=0.332 M_sat=0.195 | Pt:1.00->2.92 (pi=1.46,pe=1.46) | g*L/U=+1.76
    b:1.0e-05->2.95e-02 | sat/M0^2=0.25 sat/Msat^2=0.72 EB/EK=1.45 | rho(e/i):1.77/1.8->0.036/0.036 | t_mag=0.49/0.49
    Mir/FH/St=0.21/0.10/0.69 | Re_pk/end=1.07/0.35 | wh_e=0.96 | minP=0.46 | dE_mic=1.3e-15 dE_hf=1.8e-15
  Pair  L/de=378 unmag(f=0.22): U=0.385 M_sat=0.218 | Pt:1.00->3.11 (pi=1.55,pe=1.56) | g*L/U=+1.22
    b:5.0e-07->3.87e-02 | sat/M0^2=0.22 sat/Msat^2=0.68 EB/EK=1.37 | rho(e/i):2.65/2.6->0.011/0.011 | t_mag=0.57/0.57
    Mir/FH/St=0.13/0.04/0.83 | Re_pk/end=9.93/0.55 | wh_e=0.96 | minP=0.46 | dE_mic=1.8e-15 dE_hf=1.8e-15
  Ion-e mi/me=100 L/de=378    : U=0.111 M_sat=0.096 | Pt:1.00->1.82 (pi=1.22,pe=0.59) | g*L/U=+1.01
    b:5.0e-07->4.81e-03 | sat/M0^2=0.30 sat/Msat^2=0.41 EB/EK=0.81 | rho(e/i):2.65/26.5->0.024/0.350 | t_mag=0.06/0.47
    Mir/FH/St=0.64/0.33/0.04 | Re_pk/end=0.07/0.04 | wh_e=0.79 | minP=0.41 | dE_mic=8.9e-16 dE_hf=1.8e-15

--- 6B: Explicit Thermal-Sink Diagnostic (gamma_cool=2) & Line-959-Only Reviewer Ablation ---
  Ion-e mi/me=100 [cool=2.0]  : U=0.184 Pt=1.03 (pi=0.52,pe=0.51) | b_max=2.07e-02 | sat/M0^2=0.56 sat/Msat^2=0.27 EB/EK=0.53 | Mir/FH/St=0.63/0.20/0.17 | dE_hf=8.9e-16
  Abl: Pair 126 weak (no L959): U=0.182 Pt=1.81 (pi=0.90,pe=0.91) | b_max=1.50e-02 | sat/M0^2=0.31 sat/Msat^2=0.50 EB/EK=0.99 | Mir/FH/St=0.36/0.14/0.50 | dE_hf=1.3e-15
  Abl: Pair 126 med  (no L959): U=0.340 Pt=2.92 (pi=1.46,pe=1.46) | b_max=3.45e-02 | sat/M0^2=0.23 sat/Msat^2=0.68 EB/EK=1.38 | Mir/FH/St=0.26/0.09/0.65 | dE_hf=1.8e-15
  Abl: Pair 378 unmg (no L959): U=0.386 Pt=3.14 (pi=1.57,pe=1.57) | b_max=4.22e-02 | sat/M0^2=0.21 sat/Msat^2=0.72 EB/EK=1.46 | Mir/FH/St=0.08/0.03/0.89 | dE_hf=2.7e-15
  Abl: Ion-e 100/378 (no L959): U=0.101 Pt=1.53 (pi=1.22,pe=0.31) | b_max=4.95e-03 | sat/M0^2=0.33 sat/Msat^2=0.56 EB/EK=1.13 | Mir/FH/St=0.58/0.39/0.03 | dE_hf=7.1e-03

--- 6C: Sensitivity to Magnetized Heat-Flux Wavenumber k_par,eff in {1*k0, 2*k0, 4*k0} (Ion-e, trace-pres) ---
  k_par,eff = 1*k0: U=0.107 Pt=1.81 | b_max=4.53e-03 | sat/M0^2=0.31 sat/Msat^2=0.44 EB/EK=0.87 | g*L/U=+1.02 | Mir/FH/St=0.63/0.34/0.03 | wh_e=0.53
  k_par,eff = 2*k0: U=0.111 Pt=1.82 | b_max=4.81e-03 | sat/M0^2=0.30 sat/Msat^2=0.41 EB/EK=0.81 | g*L/U=+1.01 | Mir/FH/St=0.64/0.33/0.04 | wh_e=0.79
  k_par,eff = 4*k0: U=0.126 Pt=1.86 | b_max=5.09e-03 | sat/M0^2=0.30 sat/Msat^2=0.31 EB/EK=0.61 | g*L/U=+0.94 | Mir/FH/St=0.69/0.27/0.04 | wh_e=0.97

==============================================================================================
ALL VERIFICATION ASSERTIONS PASSED! Total runtime: 148.1s (workers=16)
==============================================================================================
```

## Sources

All sources listed below were downloaded and inspected directly from their arXiv LaTeX distributions:

1. **Rincon, F. (2019)**, *Dynamo theories*, J. Plasma Phys. 85, 205850401. <https://arxiv.org/abs/1903.07829> (Sec. 6.2–6.6)
2. **Zhou, M., Zhdankin, V., Kunz, M. W., Loureiro, N. F., & Uzdensky, D. A. (2024)**, *Magnetogenesis in a collisionless plasma: from Weibel instability to turbulent dynamo*, Astrophys. J. <https://arxiv.org/abs/2308.01924> (Sec. II–IV, Fig. 5)
3. **Hanebring, L., Juno, J., Hakim, A., TenBarge, J. M., & Pusztai, I. (2026)**, *From Weibel seeds to dynamo beyond pair-plasmas*, arXiv:2601.10472. <https://arxiv.org/abs/2601.10472> (Sec. 2–4, App. A, Figs. 7–8)
4. **Kunz, M. W., Schekochihin, A. A., & Stone, J. M. (2014)**, *Firehose and Mirror Instabilities in a Collisionless Shearing Plasma*, Phys. Rev. Lett. 112, 205003. <https://arxiv.org/abs/1402.0010>
5. **Rincon, F., Schekochihin, A. A., & Cowley, S. C. (2015)**, *Nonlinear mirror instability*, Mon. Not. R. Astron. Soc. 447, L45–L49. <https://arxiv.org/abs/1407.4707> (Eq. 20)
6. **Melville, S., Schekochihin, A. A., & Kunz, M. W. (2016)**, *Pressure-anisotropy-driven microturbulence and magnetic-field evolution in shearing, collisionless plasma*, Mon. Not. R. Astron. Soc. 459, 2701–2720. <https://arxiv.org/abs/1512.08131> (Figs. 4 & 12, Eqs. 11, 13, 25)
7. **Kunz, M. W., Schekochihin, A. A., Chen, C. H. K., Abel, I. G., & Cowley, S. C. (2015)**, *Inertial-Range Kinetic Turbulence in Pressure-Anisotropic Astrophysical Plasmas*, J. Plasma Phys. <https://arxiv.org/abs/1501.06771> (App. A)
8. **Wang, L., Hakim, A. H., Bhattacharjee, A., & Germaschewski, K. (2015)**, *Comparison of multi-fluid moment models with Particle-in-Cell simulations of collisionless magnetic reconnection*, Phys. Plasmas 22, 012108. <https://arxiv.org/abs/1409.0262>
9. **Komarov, S., Schekochihin, A. A., Churazov, E., & Spitkovsky, A. (2018)**, *Self-inhibiting thermal conduction in a high-beta, whistler-unstable plasma*, J. Plasma Phys. 84, 905840305. <https://arxiv.org/abs/1711.11462> (Eq. 4.1)
10. **St-Onge, D. A., & Kunz, M. W. (2018)**, *Fluctuation Dynamo in a Collisionless, Weakly Magnetized Plasma*, Astrophys. J. Lett. <https://arxiv.org/abs/1806.11162>
11. **Hunana, P., Tenerani, A., Zank, G. P., Goldstein, M. L., Webb, G. M., et al. (2019)**, *An introductory guide to fluid models with anisotropic temperatures. Part 2. Kinetic theory, Padé approximants and Landau fluid closures*, J. Plasma Phys. <https://arxiv.org/abs/1901.09360>
12. **Pusztai, I., Juno, J., Brandenburg, A., TenBarge, J. M., Hakim, A., & Francisquez, M. (2020)**, *Dynamo in Weakly Collisional Nonmagnetized Plasmas Impeded by Landau Damping of Magnetic Fields*, Phys. Rev. Lett. <https://arxiv.org/abs/2001.11929> (Fig. 4b)
13. **St-Onge, D. A., Kunz, M. W., Squire, J., & Schekochihin, A. A. (2020)**, *Fluctuation dynamo in a weakly collisional plasma*, J. Plasma Phys. <https://arxiv.org/abs/2003.09760>
14. **Zhou, M., Zhdankin, V., Kunz, M. W., Loureiro, N. F., & Uzdensky, D. A. (2022)**, *Spontaneous magnetization of collisionless plasma through the action of a shear flow*, PNAS. <https://arxiv.org/abs/2110.01134> (Sec. 2–3, Eq. 2.2)
15. **Squire, J., Kunz, M. W., Arzamasskiy, L., Johnston, Z., Quataert, E., & Schekochihin, A. A. (2023)**, *Pressure anisotropy and viscous heating in weakly collisional plasma turbulence*, J. Plasma Phys. 89, 905890417. <https://arxiv.org/abs/2303.00468> (Sec. 2.1.2 & Sec. 3.1.2)
16. **Sironi, L., Comisso, L., & Golant, R. (2023)**, *Generation of near-equipartition magnetic fields in turbulent collisionless plasmas*, Phys. Rev. Lett. <https://arxiv.org/abs/2307.15112>
17. **Perrone, L. M., Berlok, T., & Pfrommer, C. (2024)**, *Thermal conductivity with bells and whistlers: Suppression of the magnetothermal instability in galaxy clusters*, Astron. Astrophys. <https://arxiv.org/abs/2402.06718> (Eq. 5)
18. **Majeski, S., Kunz, M. W., & Squire, J. (2024)**, *Self-organization in collisionless, high-$\beta$ turbulence*, J. Plasma Phys. <https://arxiv.org/abs/2405.02418> (Sec. 2.1)
19. **Adduci Faria, S., Santos-Lima, R., & de Gouveia Dal Pino, E. M. (2025)**, *Effective Viscosity in the Intracluster Medium During Magnetic Field Amplification via Turbulent Dynamo*, arXiv:2506.12221. <https://arxiv.org/abs/2506.12221>
20. **Bacchini, F., Pucci, F., Servidio, S., Valentini, F., & Matthaeus, W. H. (2026)**, *Turbulent Magnetogenesis and Large-scale Magnetic Dynamo Amplification in Ion--electron Plasmas*, arXiv:2607.04437. <https://arxiv.org/abs/2607.04437>
21. **Akutagawa, K., Imada, S., & Shoda, M. (2026)**, *A generalized energy-consistent finite difference scheme for 10-moment magnetohydrodynamics*, arXiv:2608.25441. <https://arxiv.org/abs/2608.25441>

## Comparison with known results

- **Earlier Physics Commons submission (#11784, revised here):** This revision directly resolves all three review items raised on issue #11784 (see [`CHANGES.md`](file:///workspace/submission/PC-004606/CHANGES.md)): (1) removed the undocumented rate-2 isotropic pressure relaxation in `micro_step` (and fixed asymmetric per-cell clipping in `hf_step`) so scattering and heat flux preserve thermal energy to $\le 1.8\times 10^{-15}$, revising Section 6 saturation and anisotropy claims for the genuinely viscously heated dynamo while separately diagnosing an explicit cooling sink; (2) defined $k_{\parallel,\mathrm{eff}} = 2k_0$ explicitly (with sensitivity scan across $\{k_0, 2k_0, 4k_0\}$), replaced the four undocumented subgrid constants (`3.5, 0.25, 0.30, 0.50`) with derived Rincon–Schekochihin–Cowley (2015), Kunz–Schekochihin–Stone (2014), and Melville–Schekochihin–Kunz (2016) expressions verified against exact full-Stix Vlasov theory, and qualified "zero free parameters" to "zero per-run retuned parameters"; and (3) corrected the rank-3 unmagnetized heat-flux uniqueness claim (accounting for the 4D purely transverse kernel $\mathrm{Sym}^3(\mathbf{k}_\perp)$) and fixed the cyclic-sum normalization to the unnormalized sum $\sum_{\mathrm{cyc}(j,k,l)}$.
- **Vs. Local-$k_0$ 10-moment closures (Wang et al. 2015 `arXiv:1409.0262`; Hanebring et al. 2026 `arXiv:2601.10472`):** Local isotropic relaxation $\nabla\cdot\mathsf{Q}_\alpha = k_{0,\alpha}\frac{v_{\mathrm{th},\alpha}}{\sqrt{2}}(\mathsf{P}_\alpha - p_\alpha\mathsf{I})$ yields the wrong $k^4/k_{0,e}$ scaling for magnetic Landau damping ($413.0\%$ error at $kd_e = 0.20$ vs. UM10's $1.129\%$), cannot simultaneously match 2D Weibel $\Delta_{e,\max}$, $k_{\mathrm{pk}}d_e$, and $\gamma_{B,\max}$ ($k_{0,e}/k_0=1.3$ overpredicts noiseless $\gamma_{B,\max}/\omega_{pe} = 0.0592$ vs. UM10's $0.0343$ and kinetic $[0.030, 0.040]$), fails to suppress magnetic Landau damping once magnetized ($0.387$ at $L/\rho_{e0}=4.5$ vs. Vlasov $0.055$ and UM10 $0.118$), spuriously destroys $k=0$ anisotropy (freezing $\Delta(1.50)=0.258$ vs. Vlasov $1.133$ and UM10 $1.126$), and lacks magnetized mirror-force heat flux $q_\perp$ and electron whistler saturation.
- **Vs. Zero-heat-flux 10-moment closures (Akutagawa et al. 2026 `arXiv:2608.25441`; $q=0$ baseline in Hanebring et al. 2026 App. A):** Setting $\mathsf{Q}_s = 0$ omits magnetic Landau damping ($\gamma_B^- = 0$), overpredicts weak-anisotropy Weibel growth rates by $+106.1\%$ to $+2206.2\%$ (vs. UM10's $-0.09\%$ to $-7.62\%$), and fails to capture the kinetic mirror threshold (predicting stability at $\Delta = 2/\beta_\perp$ where UM10 matches kinetic growth rates to $0.072\%\text{--}1.711\%$).
- **Vs. Gyrotropic CGL / Braginskii-MHD with hard-wall limiters (St-Onge et al. 2020 `arXiv:2003.09760`; Squire et al. 2023 `arXiv:2303.00468`; Majeski et al. 2024 `arXiv:2405.02418`; Adduci Faria et al. 2025 `arXiv:2506.12221`):** Gyrotropic closures cannot represent unmagnetized Weibel magnetogenesis, break down at magnetic nulls $\mathbf{B}=0$, and lack an FLR cutoff for parallel firehose ($\gamma_{\mathrm{Brag}}/\Omega_i = 0.08573$ at $k\rho_i=0.70$ where kinetic and UM10 both stabilize). Furthermore, hard-wall anisotropy limiters violate the physical Bohm bound $\nu_{\mathrm{eff}} \le \Omega_i$ in Phase III ($3|S|\beta/\Omega_i = 4.50$: hard-wall gives $\nu_{\mathrm{eff}}/\Omega_i = 2.33$ for firehose and $4.56$ for mirror, underpredicting hybrid-PIC $|\Delta|$ by $3.4\times\text{--}8.1\times$), whereas UM10's derived logistic subgrid closure naturally caps $\nu_{\mathrm{micro}} \le \Omega_i$ ($\nu_{\mathrm{eff}}/\Omega_i = 1.03$ and $0.89$) and tracks hybrid-PIC within $9\%\text{--}37\%$ across both Phase IV and Phase III.
- **Vs. 3D Kinetic PIC & Hybrid-PIC Dynamos (St-Onge & Kunz 2018 `arXiv:1806.11162`; Zhou et al. 2022 `arXiv:2110.01134`; Sironi et al. 2023 `arXiv:2307.15112`; Zhou et al. 2024 `arXiv:2308.01924`; Bacchini et al. 2026 `arXiv:2607.04437`):** Across 2D shear-driven Weibel ($L/d_e \in \{64, 128\}$, $S_0 \in \{0.2, 0.3\}$) and pure trace-preserving 3D pair and ion–electron ($m_i/m_e=100$) QN-UM10 dynamos without per-run retuning, UM10 reproduces Zhou et al. (2022) Weibel scaling ($\tau_{\mathrm{lin}} = 0.559 \to 0.397$ for $L/d_e = 64 \to 128$, and $0.559 \to 0.453$ for $S_0 = 0.2 \to 0.3$), inductive dynamo growth rates ($\gamma_B L/U_{\mathrm{rms}} = 1.01\text{--}1.76$, with ion–electron $1.01$ matching St-Onge & Kunz 2018's $\sim 1.0$), genuine kinetic–magnetic equipartition saturation ($E_B/E_K = 0.81\text{--}1.45$, instantaneous $\beta_{\mathrm{sat}}^{-1}/M_{\mathrm{sat}}^2 = 0.41\text{--}0.72$, vs. initial-temperature $\beta_{\mathrm{sat}}^{-1}/M_0^2 = 0.22\text{--}0.40$ lowered by viscous heating $P_t/P_{t0} = 1.76\text{--}3.11$), peak-then-decline $\mathrm{Re}_{\parallel,i}$ evolution ($9.93 \to 0.55$ at $L/d_e=378$ echoing Zhou 2024 Fig. 5), and the physical $\beta$-dependence of saturated Brazil-plot fractions (high-$\beta_{\mathrm{sat}} \approx 210$ viscously heated $m_i/m_e=100$ run yields $64\%/33\%/4\%$, while holding $\beta_{\mathrm{sat}} \approx 48$ via an explicit cooling sink yields $63\%/20\%/17\%$ close to St-Onge & Kunz 2018's $54\%/27\%/19\%$ at $\beta_{\mathrm{sat}} \approx 50$). Theorem 2 resolves Zhou et al. (2024) Sec. II's open question on intermediate-regime ion-Weibel suppression by magnetized electrons (consistent with the suppressed ion-Weibel and Biermann dynamics observed at $m_i/m_e=25$ in Bacchini et al. 2026).
