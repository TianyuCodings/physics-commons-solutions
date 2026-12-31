## Result

We construct and verify the **Unified Magnetization-Aware Two-Species 10-Moment Closure (`UM10`)** and its **Quasi-Neutral Darwin Reduction (`QN-UM10`)**, a thermodynamically realizable, trace-preserving stress and heat-flux closure with **zero per-run retuned parameters** (all closure constants fixed once from analytical kinetic theory or primary kinetic-simulation literature) for collisionless/weakly collisional ion–electron plasmas transitioning smoothly from unmagnetized Weibel magnetogenesis ($\rho_e, \rho_i \gg L$), through the electron-magnetized / ion-unmagnetized intermediate regime ($\rho_e \ll L \ll \rho_i$), to the fully magnetized mirror/firehose/whistler-regulated fluctuation dynamo ($\rho_i \ll L$).

The construction yields four main results:

1. **Unified Two-Species Heat-Flux Response $\mathsf{Q}_s$ (Fixed Analytical & Literature-Sourced Constants, Zero Per-Run Retuning):**
   - **Unmagnetized 3-channel irreducible tensorial Landau-fluid heat flux ($k\rho_s \gg 1$):** Decomposing $\widehat{\mathsf{T}}_s(\mathbf{k}) = \mathcal{F}[\mathsf{P}_s/n_s]$ along $\hat{\mathbf{k}}$ into three mutually orthogonal subspaces ($\hat{\mathbf{k}}\hat{\mathbf{k}}$, $\hat{\mathbf{k}}\perp$, $\perp\perp$) with analytically Vlasov-matched dimensionless coefficients $\chi_\parallel = 2/\sqrt{\pi}$, $\chi_{\mathrm{sh}} = \sqrt{\pi}/2$, $\chi_\perp = 1/\sqrt{\pi}$ specifies the heat-flux divergence $\mathcal{D}_s^{\mathrm{unmag}} = i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}}$. Because $\mathrm{Sym}^3(\mathbb{R}^3)$ has $10$ independent components while $\mathrm{Sym}^2(\mathbb{R}^3)$ imposes $6$ divergence conditions, $\ker(i\mathbf{k}\cdot) = \mathrm{Sym}^3(\mathbf{k}_\perp)$ is $4$-dimensional; imposing $\mathsf{P}_\perp^{\otimes 3}\widehat{\mathsf{Q}}_s^{\mathrm{unmag}} = 0$ (which vanishes identically in linearized Maxwellian/bi-Maxwellian Vlasov theory) uniquely selects the minimum-Frobenius-norm totally symmetric rank-3 tensor $\widehat{Q}_{s,jkl}^{\mathrm{unmag}}(\mathbf{k})$ constructed with the unnormalized cyclic sum $\sum_{\mathrm{cyc}(j,k,l)} A_{jkl} = A_{jkl} + A_{klj} + A_{ljk}$ (verified to $\le 3.29\times 10^{-15}$). It reproduces the 2-pole Padé response $R_{2,0}(\zeta) = (1 - i\sqrt{\pi}\zeta - 2\zeta^2)^{-1}$, captures magnetic Landau damping to $0.068\%\text{--}1.129\%$ for $kd_e \le 0.20$ (vs. $413.0\%$ error for local-$k_0$ relaxation), weak-to-strong Weibel growth rates to $-0.09\%$ to $-7.62\%$ across $\Delta_e \in [0.005, 1.0]$ (vs. $+106.1\%$ to $+2206.2\%$ for $q=0$), and the unmagnetized shear-flow steady-state Mach plateau $M_\infty = 0.2784$ (`UM10`: $0.2782$, $0.07\%$ error) and anisotropy $\Delta(1.50) = 1.126$ vs. $1.133$ ($0.64\%$ error).
   - **Rank-3 Lorentz Gyration Resolvent Bridging ($k_\perp\rho_s \sim 1$):** Analytic inversion of $(\nu_L\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(3)})\mathsf{Q}_s = \nu_L\mathsf{Q}_s^{\mathrm{unmag}}$ on the 4-dimensional in-plane symmetric rank-3 subspace (eigenvalues $\pm i, \pm 3i$) produces analytically fixed positive partial-fraction attenuation weights $w_{\perp,\parallel}(x) = \frac{3}{4}(1+x^2)^{-1} + \frac{1}{4}(1+9x^2)^{-1}$, $w_{\perp,\mathrm{sh}}(x) = w_{\perp,\perp}(x) = \frac{1}{4}(1+x^2)^{-1} + \frac{3}{4}(1+9x^2)^{-1}$, and $w_{\perp,zz}(x) = (1+x^2)^{-1}$ ($x = \Omega_s / (\chi k_\perp v_{\mathrm{th},s})$), non-singular at magnetic nulls $\mathbf{B}=0$, reproducing the nonlinear 1D-2V Vlasov–Maxwell magnetization suppression of magnetic Landau damping (`UM10`: $0.933 \to 0.118$ vs. Vlasov $1.000 \to 0.055$ over $L/\rho_{e0} \in [0.05, 4.5]$, whereas local $k_0 = 1.3$ remains at $0.387$).
   - **Magnetized Field-Aligned 3+1 Landau-Fluid + Electron Whistler Saturation ($k\rho_s \ll 1$):** Along $\hat{\mathbf{b}}$, UM10 reduces to the null-regularized 3+1 Snyder–Hammett–Dorland (SHD) heat fluxes $(q_{\parallel,s}, q_{\perp,s})$ with explicitly specified outer-scale parallel wavenumber $k_{\parallel,\mathrm{eff}} = 2k_0 = 4\pi/L$ (Squire et al. 2023; Majeski et al. 2024) and mirror weight $w_{\mathrm{mir},s} = \Omega_s^2 / (\Omega_s^2 + \frac{1}{2}k_{\parallel,\mathrm{eff}}^2 v_{\mathrm{th}\parallel,s}^2) = \mathcal{O}(B^2)$ — matching linear kinetic mirror growth rates to $0.072\%\text{--}1.711\%$ across $\beta_\perp \in [20, 500]$ (while CGL predicts stability) and parallel firehose growth rates to $-0.80\%$ to $-3.14\%$ at $k\rho_i \le 0.10$ with accurate FLR stabilization cutoff by $k\rho_i = 0.70$. For electrons, parallel heat flux is smoothly capped by the high-$\beta_e$ whistler saturation bound $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3 / \beta_e = 3\,p_e v_{\mathrm{th},e}/\beta_e$ (Komarov et al. 2018; Perrone et al. 2024, with $v_{\mathrm{th},e} = \sqrt{2p_e/(n_e m_e)}$). Energy-conserving global CFL scaling ensures $\int(\frac{1}{2}\dot{p}_\parallel + \dot{p}_\perp)\,\mathrm{d}^3x = 0$ to $\le 2.7\times 10^{-15}$.
   - **Strictly Trace-Preserving, Bohm-Bounded Subgrid Microinstability & Geometric Scattering ($\nu_{\mathrm{eff},s} \le |\Omega_s|$):** A logistic quasilinear wave-energy equation $\dot{W}_s = (2\gamma_{\mathrm{inst},s} - \gamma_{\mathrm{damp},s}) W_s(1-W_s)$ ($W_s \in [10^{-6}, 1]$, $\nu_{\mathrm{micro},s} = w_{\mathrm{sub},s}|\Omega_s| W_s$) using the analytically derived Rincon–Schekochihin–Cowley (2015) Eq. (21) mirror growth rate ($\frac{\sqrt{2}}{12\sqrt{\pi}}\beta_{\perp,s}|\Omega_s|\Lambda_{\mathrm{mir},s}^2/(1+\Delta_s)$ capped at its large-$\Delta$ asymptote $|\Omega_s|/(2\sqrt{6\pi})$, matching full-Stix Vlasov to $1.06\text{--}1.27\times$), the Kunz–Schekochihin–Stone (2014) oblique firehose growth rate ($\frac{0.4}{\sqrt{2}}|\Omega_s|\sqrt{\Lambda_{\mathrm{fh},s}}$, matching full-Stix to $0.87\text{--}0.96\times$), and the Melville–Schekochihin–Kunz (2016) free-decay rates ($0.19\,|\Omega_s|/\beta_\parallel$ for mirror, $0.90\,|\Omega_s|/\beta_\parallel$ for firehose) combined with fold-end and curvature scattering $\nu_{\mathrm{geo},s}$ automatically reproduces both Phase-IV marginal regulation and Phase-III Bohm-capped overshoot in matched 1D-3V hybrid-PIC firehose and mirror benchmarks across $3|S|\beta/\Omega_i \in [0.24, 4.50]$, where hard-wall limiters violate $\nu_{\mathrm{eff}} \le \Omega_i$ by up to $4.6\times$ and underpredict $|\Delta|$ by up to $8.1\times$.

2. **Closed-Form Effective Magnetofluid Anisotropic Stress Tensor $\mathbf{\Pi}_s$ & Asymptotic-Preserving (AP) IMEX Gyration:**
   Analytic spectral inversion of $(\nu_{\mathrm{tot},s}\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})\mathbf{\Pi}_s = -p_s\mathsf{W}_s$ on the three orthogonal eigenspaces of $\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}$ (eigenvalues $0, \pm i, \pm 2i$, verified to residual $7.42\times 10^{-14}$) yields the unified viscous stress tensor $\mathbf{\Pi}_s = -\eta_{0,s}\mathsf{W}_s^{(0)} - \eta_{1,s}\mathsf{W}_s^{(2)} - \eta_{2,s}\mathsf{W}_s^{(1)} - \eta_{3,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(2)}] - \eta_{4,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(1)}]$. It bridges continuously from unmagnetized collisionless shear viscosity $\eta_{\mathrm{unmag},s}(k) = n_s m_s v_{\mathrm{th},s}/(\sqrt{\pi}|k|)$, through intermediate two-species decoupling, to magnetized Braginskii parallel viscosity $\eta_{0,s} = p_s/\nu_{\mathrm{eff},s}$ plus dissipationless FLR gyroviscosity ($\eta_{3,s} = p_s/(4\Omega_s)$, $\eta_{4,s} = p_s/\Omega_s$, with $\mathsf{W}_s:\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s] = 0$ to $4.00\times 10^{-15}$ and strictly non-negative viscous heating $-\mathbf{\Pi}_s:\nabla\mathbf{u}_s \ge 0$). The same closed-form 3-eigenspace inverse $(\mathcal{I} - \Delta t\,\Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})^{-1}$ provides an L-stable, strictly trace-preserving ($\le 5.0\times 10^{-17}$) implicit Lorentz gyration solver inside 3D QN-UM10 RK2 stages, eliminating $\Omega_e\Delta t \gg 1$ Strang-splitting artifacts at stiff electron magnetization.

3. **Proved Structural & Physical Theorems:**
   - **Thermodynamic Realizability (Theorem 1):** The combined $6\times 6$ linearized UM10 heat-flux divergence Hermitian part $\mathcal{H}_s = \frac{1}{2}(\mathcal{D}_s + \mathcal{D}_s^\dagger)$ is strictly positive-definite across all propagation angles $\theta \in [0, \pi/2]$ and magnetizations $k\rho_s \in [10^{-3}, 10^3]$ ($\min\lambda(\mathcal{H}_s) = +5.986\times 10^{-8} > 0$), whereas naive off-diagonal rank-3 magnetized tensors without gyro-averaging fail positive-semidefiniteness ($\min\lambda = -30.33$ at $k_\perp/k_\parallel = 100$). Nonlinearly, trace-preserving $\mathsf{C}_s[\mathsf{P}_s]$ obeys the Gaussian-entropy H-theorem ($\dot{S}_s|_{\mathsf{C}} = \frac{1}{2}n_s\nu_{\mathrm{eff},s}[p_s\mathrm{Tr}(\mathsf{P}_s^{-1})-3] \ge 0$), and both Strang-split Rodrigues rotation and the AP-IMEX gyration resolvent preserve $\mathrm{Tr}\,\mathsf{P}_s$ to machine precision.
   - **Intermediate-Regime Ion-Weibel Suppression & Hybridization (Theorem 2):** In $\rho_e \ll k^{-1} \ll \rho_i$, magnetized electrons completely stabilize perpendicular O-mode ion Weibel unless $\Delta_{iz} > k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e)$ ($> 1834.0$ at $m_i/m_e=1836, \beta=100, kd_i=0.2$) and stabilize perpendicular X-mode ion Weibel at all $k\rho_i > 1$ unless $\Delta_{iy} > k^2 d_i^2[1 + \beta_e(\Gamma_0-\Gamma_1) + \frac{1}{2}\beta_i(\Gamma_0-\Gamma_1)^2]$ ($> 6.03$). Only parallel ($\mathbf{k}\parallel\mathbf{B}_0$) ion Weibel survives as an overstable whistler–ion-Weibel/AIC hybrid suppressed by $0.022\times\text{--}0.278\times$ relative to unmagnetized ion-Weibel estimates, with UM10 matching magnetized kinetic growth rates within $0.54\%\text{--}17.55\%$ and capturing the shifted cyclotron cutoff at $m_i/m_e \in \{100, 1836\}$.
   - **Root-Cause Diagnosis of Local-$k_0$ Failures (Theorem 3):** Matching box-scale shear in Wang et al. (2015)/Hanebring et al. (2026) fixes $k_{0,e}/k_0 = \sqrt{\pi/2} \approx 1.253$ (empirical $1.3$), which underdamps $k_{\mathrm{w}} \approx 10 k_0$ Weibel modes by $\sim 10\times$ while injecting a non-conservative $k=0$ collisional isotropization that artificially plateaus $\Delta_e(\tau)$.

4. **Multi-Regime Nonlinear Benchmarks Without Per-Run Retuning (With Multi-Point 2D Fits & Multi-Seed / Multi-Resolution 3D Ensembles):**
   - **2D Zhou (2022) / Hanebring (2026) Fig. 8 Weibel Benchmark & Regime-Dependent Scaling:** At the fiducial point $L/d_e=128, S_0=0.2$, UM10 hits all published kinetic targets simultaneously ($\tau_{\mathrm{lin}} = 0.397$ vs. $0.42$, $k_{\mathrm{pk}}d_e = 0.540 \in [0.50, 0.65]$, $\gamma_{B,\max}/\omega_{pe} = 0.0338 \in [0.030, 0.040]$, $\beta_{\mathrm{tot,sat}}^{-1} = 1.30\times 10^{-2}$ vs. $\approx 0.9\times 10^{-2}$). Across an 8-point scale scan ($L/d_e \in \{32, 48, 64, 96, 128, 192, 256, 384\}$ at $S_0=0.2$ in `verify.py` Sec. 4B; extended to $\{512, 768, 1024\}$ in `run_extended_scans.py`) and 5-point stirring scans ($S_0 \in \{0.10, 0.15, 0.20, 0.30, 0.40\}$ at $L/d_e=64, 384$ in `verify.py` Sec. 4C and $L/d_e=512$ in `run_extended_scans.py`), **2D UM10 does not exhibit the asymptotic $(L/d_e)^{-1/4} S_0^{-3/8}$ scaling at moderate $L/d_e \le 128$**; rather, it follows the regime transition identified by Zhou et al. (2022):
     - In the **post-plateau regime** ($L/d_e \le 192$, where $\tau_{\mathrm{lin}} > \tau_0 \approx 0.25$ and $\kappa = \mathrm{d}\ln\Delta/\mathrm{d}\ln\tau \approx 0.6\text{--}1.0$), $\tau_{\mathrm{lin}} \propto (L/d_e)^{-0.555 \pm 0.059}$ over $[32, 192]$ ($R^2 = 0.957$; $-0.454 \pm 0.024$, $R^2 = 0.992$ over $[48, 192]$, consistent with Zhou et al. 2022's post-plateau $-1/2$ scaling) and $\tau_{\mathrm{lin}} \propto S_0^{-0.5435 \pm 0.0431}$ ($R^2 = 0.9815$) at $L/d_e = 64$.
     - Entering the **pre-plateau regime** ($L/d_e > 200$), the 5-point $S_0$ exponent flattens to **$-0.3868 \pm 0.0043$** ($R^2 = 0.9996$) at $L/d_e = 384$ and **$-0.3845 \pm 0.0026$** ($R^2 = 0.9999$) at fine-grid $L/d_e = 512$ (within $2.5\%\text{--}3.1\%$ of asymptotic $-3/8 = -0.375$). Meanwhile, the $L/d_e$ exponent flattens monotonically from $-0.555$ ($32\text{--}192$) to $-0.435 \pm 0.065$ ($192\text{--}384$; local $256\to 384$ slope $-0.344$) and $-0.356 \pm 0.008$ ($256\text{--}1024$; local $768\to 1024$ slope $-0.296$), remaining steeper than $-1/4$ up to $L/d_e = 1024$ because UM10 retains the bi-Maxwellian/Padé linear Weibel slope $\alpha \approx 1.30\text{--}1.42$ while $\kappa(\tau) < 2$. A 1D pair-plasma WKB-UM10 continuation (`verify.py` Sec. 3C) confirms smooth convergence toward $(-1/4, -3/8)$ only in the deep asymptotic limit $L/d_e \gtrsim 10^4$ (local $L/d_e$ slope $-0.268$ and $S_0$ slope $-0.400$ at $L/d_e = 65536$), matching Zhou et al. (2022)'s own requirement $L/d_e \gtrsim 10^4$.
   - **3D QN-UM10 Pure Trace-Preserving AP-IMEX Magnetization-Bridging Dynamo (Multi-Seed Ensembles & $N \in \{12, 16, 20\}$ Convergence):** After fixing two numerical defects in the previous solver—(i) grid-dependent initial-field RNG and adaptive-$\Delta t$ forcing history, and (ii) $\Omega_e\Delta t \approx 6\text{--}15 \gg 1$ Strang-splitting error in `rotP` (replaced by closed-form AP-IMEX implicit gyration)—6-seed ensembles at $N=12$ (`verify.py` Sec. 6A; corroborated by 8-seed ensembles in `run_extended_scans.py`) preserve thermal energy in $\mathsf{C}_s$, $\nabla\cdot\mathsf{Q}_s$, and gyration to $\le 2.7\times 10^{-15}$, maintain $\mathsf{P}_s \succ 0$ ($\min P_{ii} \ge 0.42$), undergo physical viscous heating ($P_t = 1.82 \pm 0.27$ to $3.40 \pm 0.65$; ion-dominated $p_i = 1.34, p_e = 0.52$ at $m_i/m_e=100$), bridge magnetization ($t_{\mathrm{mag},e} = 0.06 < t_{\mathrm{mag},i} = 0.36$ turnovers for $m_i/m_e=100$), activate electron whistler suppression ($\mathrm{wh}_e = 0.74$), and amplify $\beta^{-1}$ by $\ge 1.19\times 10^3\times$ to $\ge 9.0\times 10^4\times$ (with $B^2$ amplified further by viscous heating) to sub-equipartition-to-equipartition ensemble means: $E_B/E_K = 1.08 \pm 0.14$ (`[0.94, 1.34]`, Pair $126$ weak), $0.93 \pm 0.20$ (`[0.65, 1.31]`, Pair $126$ med), $0.73 \pm 0.12$ (`[0.57, 0.91]`, Pair $378$), and $0.53 \pm 0.20$ (`[0.25, 0.83]`, ratio of means $\langle B^2\rangle/\langle M^2\rangle = 0.44$, Ion–e $m_i/m_e=100$). Holding the physical initial field and forcing fixed across $N \in \{12, 16, 20\}$ (`verify.py` Sec. 6B; 3-seed $N=12,16,20$ in `run_extended_scans.py`) stabilizes $P_t$, $B_{\mathrm{sat}}^2$, $E_B/E_K$, and Brazil-plot fractions within $\sim 1\text{--}25\%$ (eliminating the $3\text{--}5\times$ monotonic drop of the legacy Strang-split solver). **However, seed-to-seed scatter in 3D growth rates remains large—especially in the short ($\sim 2.4$-turnover), low-$\mathrm{Re}_{\parallel,i}$ ion–electron runs**, where the raw fit `g_raw*L/U` mixes the rapid early pressure-tensor-battery/Weibel jump with post-magnetization stretching (`3.36 +/- 2.92 [0.70, 8.72]` at $N=12$, and `10.80` at $N=20, s=42$) and even the stage-separated post-electron-magnetization growth rate `g_ind*L/U` scatters widely (`0.96 +/- 0.56 [0.38, 2.01]` at $N=12$; `1.00 +/- 0.87 [0.34, 2.23]` at $N=16$). Moreover, under bug-free AP-IMEX, the ion–electron runs saturate at $\beta_{\mathrm{sat}} \approx 510\text{--}950$ uncooled ($2\%$ stable) and $\beta_{\mathrm{sat}} \approx 200\text{--}390$ even with an explicit cooling sink ($\gamma_{\mathrm{cool}}=2$, $5\%$ stable) rather than matching St-Onge & Kunz (2018)'s $\beta_{\mathrm{sat}} \approx 50$ ($19\%$). Accordingly, **we withdraw all single-seed quantitative 3D growth-rate, saturation-range, and PIC-agreement claims** and treat Section 6 strictly as a qualitative / order-unity multi-regime proof-of-principle demonstration.

## Claim

partial result

**Scope:** We provide a complete analytical construction of a thermodynamically realizable, trace-preserving two-species magnetization-bridging stress and heat-flux closure (`UM10` / `QN-UM10`) with all closure constants explicitly derived or sourced from primary kinetic literature and held fixed across every calculation without per-run retuning; prove its linear dispersion accuracy across all five magnetization regimes (including an intermediate-regime ion-Weibel suppression theorem); and test it quantitatively against matched 1D-2V Vlasov–Maxwell, 1D-3V hybrid-PIC, and multi-point 2D kinetic Weibel benchmarks, alongside multi-seed and multi-resolution ($N \in \{12, 16, 20\}$) trace-preserving 3D AP-IMEX QN-UM10 fluctuation-dynamo demonstrations at $m_i/m_e \in \{1, 100\}$. It remains a partial result rather than a full solution because: (i) full 3D kinetic PIC dynamo validation across realistic $m_i/m_e = 1836$ and asymptotic scale separations $L/d_i \gtrsim 10^5$ remains computationally infeasible; (ii) the affordable 3D QN-UM10 simulations ($N \in \{12, 16, 20\}$) are qualitative/order-unity multi-regime demonstrations with substantial seed-to-seed growth-rate scatter (especially at $m_i/m_e=100$ over $\sim 2.4$ eddy turnovers), parametrized subgrid Larmor-scale scattering, and outer-scale $k_{\parallel,\mathrm{eff}} = 2k_0$ rather than directly resolved Larmor turbulence or nonlocal 3D field-line Hilbert transforms, and do **not** establish precision quantitative agreement with high-resolution 3D PIC dynamos; (iii) in the 2D Weibel benchmark, affordable nonlinear scale separations ($L/d_e \le 1024$) capture the post-to-pre-plateau transition and asymptotic $S_0^{-3/8}$ scaling at $L/d_e \ge 384$, while the $L/d_e$ exponent remains steeper than $-1/4$ until the deep asymptotic regime $L/d_e \gtrsim 10^4$; and (iv) velocity-space magnetic bounce trapping in pure 1D collisionless Weibel relaxation and kinetic reconnection-mediated inverse coalescence (Phase II) lie outside any 10-moment closure's resolved phase-space physics.

## Which open part

This work directly addresses the open closure problem posed in **Rincon (2019, `arXiv:1903.07829`, Sec. 6.6)** and restated as open in **Zhou et al. (2024, `arXiv:2308.01924`, Sec. IV)** and **Hanebring et al. (2026, `arXiv:2601.10472`, Sec. 4)**:
- **Rincon (2019, Sec. 6.6):** Explicitly asks whether kinetic-instability effects across unmagnetized-to-magnetized plasma dynamos (Weibel seeding, mirror/firehose regulation, effective collisionality transitions, electron heat transport) can be expressed as predictive effective viscosity and heat-flux closures in reduced magnetofluid models.
- **Zhou et al. (2024, Sec. II & Sec. IV):** Explicitly leaves open (a) how magnetized electrons modify a hypothesized ion-Weibel stage in the intermediate ion–electron regime $\rho_e \ll L \ll \rho_i$, and (b) how to build predictive reduced closures bridging all four dynamo phases (including Phase III Bohm-capped $\nu_{\mathrm{eff}} \le \Omega_i$ and Phase IV marginal regulation) without $L/d_i \gtrsim 10^5$ full-PIC cost.
- **Hanebring et al. (2026, App. A & Sec. 4):** Explicitly documents that fixed local-$k_0$ 10-moment closures cannot simultaneously match Weibel $\Delta_{e,\max}$, $k_{E_B,\max}$, and $\gamma_{B,\max}$, yield the wrong $k^4/k_{0,e}$ scaling for magnetic Landau damping, and fail to transition qualitatively from unmagnetized phase mixing to magnetized CGL/microinstability transport.

Our UM10 / QN-UM10 construction and Theorems 1–3 resolve these analytical and reduced-model closure obstructions with fixed analytically derived and literature-sourced constants (zero per-run retuning), while clarifying both the finite-$L/d_e$ scaling regime of 2D Weibel benchmarks and the statistical/resolution limitations of low-resolution 3D 10-moment dynamo runs.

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
In the incompressible solenoidal projection ($\nabla\cdot\mathbf{u} = 0$, hence $\nabla\cdot\mathbf{u}_i = \nabla\cdot\mathbf{u}_e = 0$), total thermal energy of each species evolves strictly through pressure-strain work (viscous heating, Squire et al. 2023 Eq. 2.10):
$$\frac{\mathrm{d}}{\mathrm{d}t}\int \frac{1}{2}\mathrm{Tr}\,\mathsf{P}_s\,\mathrm{d}^3x = -\int \mathsf{P}_s : \nabla\mathbf{u}_s\,\mathrm{d}^3x = -\int \mathbf{\Pi}_s : \nabla\mathbf{u}_s\,\mathrm{d}^3x,$$
because $\mathrm{Tr}\,\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{P}_s] = 0$, $\mathrm{Tr}\,\mathsf{C}_s[\mathsf{P}_s] = 0$, and $\int \mathrm{Tr}(\nabla\cdot\mathsf{Q}_s)\,\mathrm{d}^3x = 0$. No artificial isotropic pressure relaxation (thermostat) is included in $\mathsf{C}_s[\mathsf{P}_s]$; driven turbulent stirring produces genuine irreversible viscous heating that raises $p_s(t)$ and $\beta(t)$ unless a separate physical cooling sink is explicitly added.

### 2. Unmagnetized 3-Channel Irreducible Tensorial Landau-Fluid Heat Flux ($k\rho_s \gg 1$)

In an unmagnetized collisionless plasma ($\mathbf{B}_0 = 0$) with mean background density $\bar{n}_s$ and thermal speed $v_{\mathrm{th},s}$, linearizing the Vlasov equation for wavevector $\mathbf{k}$ splits the symmetric $3\times 3$ temperature perturbation $\widehat{\mathsf{T}}_s(\mathbf{k}) = \mathcal{F}[\mathsf{P}_s/n_s]$ into **three mutually orthogonal irreducible subspaces** under rotations around $\hat{\mathbf{k}}$ (dimensions $1 + 2 + 3 = 6$):
$$\widehat{\mathsf{T}}_s = \widehat{\mathsf{T}}_{s,\parallel} + \widehat{\mathsf{T}}_{s,\mathrm{sh}} + \widehat{\mathsf{T}}_{s,\perp},$$
$$\widehat{\mathsf{T}}_{s,\parallel} = (\hat{\mathbf{k}}^T\widehat{\mathsf{T}}_s\hat{\mathbf{k}})\,\hat{\mathbf{k}}\hat{\mathbf{k}}, \qquad \widehat{\mathsf{T}}_{s,\mathrm{sh}} = \hat{\mathbf{k}}\mathbf{v}_s^T + \mathbf{v}_s\hat{\mathbf{k}}^T, \qquad \widehat{\mathsf{T}}_{s,\perp} = \widehat{\mathsf{T}}_s - \widehat{\mathsf{T}}_{s,\parallel} - \widehat{\mathsf{T}}_{s,\mathrm{sh}},$$
where $\mathbf{v}_s = (\mathsf{I} - \hat{\mathbf{k}}\hat{\mathbf{k}})\widehat{\mathsf{T}}_s\hat{\mathbf{k}}$ satisfies $\hat{\mathbf{k}}\cdot\mathbf{v}_s = 0$ and $\widehat{\mathsf{T}}_{s,\perp}\hat{\mathbf{k}} = \mathbf{0}$. Matching the low-frequency ($\zeta = \omega/(|k|v_{\mathrm{th},s}) \to 0$) and high-frequency ($\zeta \to \infty$) asymptotics of the kinetic plasma dispersion function $R(\zeta) = 1 + \zeta Z(\zeta)$ across all three channels fixes all three dimensionless Landau-fluid coefficients analytically:
$$\chi_\parallel = \frac{2}{\sqrt{\pi}}, \qquad \chi_{\mathrm{sh}} = \frac{\sqrt{\pi}}{2}, \qquad \chi_\perp = \frac{1}{\sqrt{\pi}}.$$
Specifically:
- **Longitudinal sound channel ($\hat{\mathbf{k}}\hat{\mathbf{k}}$):** Standard 3-moment Landau-fluid matching (Hunana et al. 2019, `arXiv:1901.09360`) fixes $\chi_\parallel = 2/\sqrt{\pi}$.
- **Transverse electromagnetic / Weibel / shear channel ($\hat{\mathbf{k}}\perp$):** For $\mathbf{k} = k\hat{\mathbf{x}}$ and transverse flow $u_y$ (or $B_z$),
  $$(-i\omega + \chi_{\mathrm{sh}}|k|v_{\mathrm{th},s})\delta P_{xy,s} = -i k p_{xx0,s}\delta u_{y,s} + \frac{q_s}{m_s}(p_{yy0,s} - p_{xx0,s})\delta B_z,$$
  yielding the 2-pole Padé transverse response function $R_{2,0}(\zeta) = (1 - 2i\chi_{\mathrm{sh}}\zeta - 2\zeta^2)^{-1}$. Expanding $R(\zeta) = 1 + i\sqrt{\pi}\zeta - 2\zeta^2 + \mathcal{O}(\zeta^3)$ as $\zeta\to 0$ and $R(\zeta) = -\frac{1}{2\zeta^2} + \mathcal{O}(\zeta^{-4})$ as $\zeta\to\infty$ proves that **$\chi_{\mathrm{sh}} = \sqrt{\pi}/2$** uniquely matches $R(\zeta)$ at $\mathcal{O}(\zeta^0)$, $\mathcal{O}(\zeta^1)$, and $\mathcal{O}(\zeta^{-2})$ simultaneously, capturing (i) the Pusztai et al. (2020, `arXiv:2001.11929`) magnetic Landau damping rate $\gamma_B^- = \frac{1}{\sqrt{\pi}}|k|^3 d_e^2 v_{\mathrm{th},e}$, (ii) the $t\to\infty$ steady state of the Zhou et al. (2022, `arXiv:2110.01134`, Eq. 4) analytic Vlasov shear solution $u_{y,\infty}(x) = \frac{\sqrt{\pi} a_0}{k_0 v_{\mathrm{th},s}}\sin(k_0 x)$, and (iii) weak-anisotropy Weibel $\gamma_{\max}$ and $k_{\max}$ asymptotically to $\mathcal{O}(\Delta_e)$.
- **Perpendicular temperature channel ($\perp\perp$):** Passive advection of $T_{yy}, T_{zz}$ along $v_x$ has 1-pole Padé damping rate $\chi_\perp |k|v_{\mathrm{th},s}$ with $\chi_\perp = 1/\sqrt{\pi}$ (Hunana et al. 2019).

In Fourier space, the target heat-flux divergence is
$$\mathcal{D}_{s,jk}^{\mathrm{unmag}}[\widehat{\mathsf{T}}_s] = i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}} = \bar{n}_s |k| v_{\mathrm{th},s}\left(\chi_\parallel \widehat{T}_{s,\parallel,jk} + \chi_{\mathrm{sh}} \widehat{T}_{s,\mathrm{sh},jk} + \chi_\perp \widehat{T}_{s,\perp,jk}\right),$$
which vanishes identically at $\mathbf{k} = \mathbf{0}$ (conserving total thermal energy and never spuriously isotropizing uniform anisotropy).

**Rank-3 tensor construction, 4-dimensional kernel, and cyclic-sum normalization:**
In 3D, $\dim\mathrm{Sym}^3(\mathbb{R}^3) = \binom{5}{3} = 10$, whereas $\mathcal{D}_{s,jk}^{\mathrm{unmag}} \in \mathrm{Sym}^2(\mathbb{R}^3)$ imposes only $6$ linear conditions. For any $\mathbf{k} \neq \mathbf{0}$, $i\mathbf{k}\cdot : \mathrm{Sym}^3(\mathbb{R}^3) \to \mathrm{Sym}^2(\mathbb{R}^3)$ is surjective (rank $6$), leaving a **$4$-dimensional kernel** $\ker(i\mathbf{k}\cdot) = \mathrm{Sym}^3(\mathbf{k}_\perp)$ of purely transverse totally symmetric rank-3 tensors ($\widehat{Q}_{abc}$ with $a,b,c \perp \hat{\mathbf{k}}$). Imposing zero purely transverse heat flux $\mathsf{P}_\perp^{\otimes 3}\widehat{\mathsf{Q}}_s^{\mathrm{unmag}} = 0$ ($\mathsf{P}_\perp = \mathsf{I} - \hat{\mathbf{k}}\hat{\mathbf{k}}$) uniquely selects the **minimum-Frobenius-norm (Moore–Penrose pseudoinverse)** totally symmetric rank-3 solution and matches linearized Vlasov theory around any Maxwellian or $\hat{\mathbf{k}}$-aligned diagonal bi-Maxwellian equilibrium (where $\delta Q_{abc}^{\mathrm{Vlasov}} \equiv 0$ identically by Gaussian fourth-moment cancellation). Using the **unnormalized** cyclic sum $\sum_{\mathrm{cyc}(j,k,l)} A_{jkl} \equiv A_{jkl} + A_{klj} + A_{ljk}$,
$$\widehat{Q}_{s,jkl}^{\mathrm{unmag}}(\mathbf{k}) = -i\,\bar{n}_s v_{\mathrm{th},s}\!\left[\chi_\parallel \hat{k}_j\hat{k}_k\hat{k}_l (\hat{\mathbf{k}}^T\widehat{\mathsf{T}}_s\hat{\mathbf{k}}) + \chi_{\mathrm{sh}}\sum_{\mathrm{cyc}(j,k,l)}\hat{k}_j\hat{k}_k v_{s,l} + \chi_\perp\sum_{\mathrm{cyc}(j,k,l)}\hat{k}_j \widehat{T}_{s,\perp,kl}\right],$$
whose direct contraction with $i k_l = i|k|\hat{k}_l$ gives $i k_l \widehat{Q}_{s,jkl}^{\mathrm{unmag}} = \mathcal{D}_{s,jk}^{\mathrm{unmag}}$ identically.

### 3. Rank-3 Lorentz Gyration Resolvent Across $k_\perp\rho_s \sim 1$ & Magnetized 3+1 + Whistler Response ($k\rho_s \ll 1$)

Balancing Landau phase-mixing damping $\nu_L = \chi |k_\perp| v_{\mathrm{th},s}$ against Lorentz gyration $\Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(3)}$ in the third-moment equation,
$$\left(\nu_L \mathcal{I} - \Omega_s \mathcal{G}_{\hat{\mathbf{b}}}^{(3)}\right)\mathsf{Q}_s = \nu_L \mathsf{Q}_s^{\mathrm{unmag}}, \qquad \left(\mathcal{G}_{\hat{\mathbf{b}}}^{(3)}[\mathsf{Q}]\right)_{ijk} = \sum_{\mathrm{cyc}(i,j,k)} \epsilon_{ilm} Q_{ljk} \hat{b}_m,$$
yields on the in-plane symmetric rank-3 quartet $(Q_{xxx}, Q_{xxy}, Q_{xyy}, Q_{yyy})^T$ (with $\hat{\mathbf{b}} = \hat{\mathbf{z}}$) the matrix
$$\mathsf{G}_3 = \begin{pmatrix} 0 & 3 & 0 & 0 \\ -1 & 0 & 2 & 0 \\ 0 & -2 & 0 & 1 \\ 0 & 0 & -3 & 0 \end{pmatrix}, \qquad \mathrm{spec}(\mathsf{G}_3) = \{\pm i,\;\pm 3i\}.$$
Analytic inversion of $(\mathsf{I}_4 - x\mathsf{G}_3)$ with $x \equiv \Omega_s / (\chi k_\perp v_{\mathrm{th},s})$ yields strictly positive partial-fraction attenuation weights
$$w_{\perp,\parallel}(x) = (\mathsf{I}_4 - x\mathsf{G}_3)^{-1}_{11} = \frac{3}{4}\frac{1}{1+x^2} + \frac{1}{4}\frac{1}{1+9x^2}, \qquad w_{\perp,\mathrm{sh}}(x) = w_{\perp,\perp}(x) = (\mathsf{I}_4 - x\mathsf{G}_3)^{-1}_{22} = \frac{1}{4}\frac{1}{1+x^2} + \frac{3}{4}\frac{1}{1+9x^2},$$
and $w_{\perp,zz}(x) = (1+x^2)^{-1}$ for $(Q_{xzz}, Q_{yzz})$, all non-singular at $\mathbf{B}=0$ and decaying as $\mathcal{O}((k_\perp\rho_s)^2)$ as $k_\perp\rho_s \to 0$. In 1D/2D perpendicular-$\mathbf{B}$ benchmarks $|\mathbf{k}| \equiv k_\perp$; in 3D with spatially varying $\hat{\mathbf{b}}(\mathbf{x})$, the Fourier-space unmagnetized damping operator evaluates $x = \Omega_{\mathrm{rms},s}/(\chi|\mathbf{k}|v_{\mathrm{th},s})$, preserving strict positive-definiteness (Theorem 1).

Gyromotion suppresses only perpendicular streaming, activating the field-aligned complement smoothly as $k\rho_s \ll 1$:
- **Linearized field-aligned dissipation (homogeneous $\mathbf{B}_0$):** $\mathcal{D}_s^{\mathrm{mag}}$ is diagonal in the $\hat{\mathbf{b}}$-frame with entries $(1 - w_{\perp,\parallel})\chi_\parallel |k_\parallel| T_{\parallel\parallel}$, $(1 - w_{\perp,\mathrm{sh}})\chi_{\mathrm{sh}} |k_\parallel| T_{\parallel\perp}$, $(1 - w_{\perp,\perp})\chi_\perp |k_\parallel| T_{\perp\perp}$.
- **Nonlinear 3D magnetized 3+1 SHD parallel heat fluxes (Squire et al. 2023; Majeski et al. 2024):**
  Following Squire et al. (2023, `arXiv:2303.00468`, Sec. 3.1.1) and Majeski, Kunz & Squire (2024, `arXiv:2405.02418`, Sec. 2.1), we replace the nonlocal field-aligned Hilbert wavenumber $|k_\parallel|$ along tangled 3D field lines by the fixed outer-scale parallel wavenumber
  $$k_{\parallel,\mathrm{eff}} \equiv 2 k_0 = \frac{4\pi}{L},$$
  consistent with the saturated parallel fold wavenumber $k_\parallel L/(2\pi) \approx 2\text{--}3$ in Zhou et al. (2024, `arXiv:2308.01924`, Sec. 3.2). Weighted by $w_{\mathrm{mag,box},s} = [1 + (k_0\rho_{\mathrm{rms},s})^2]^{-1}$ and the null-regularized mirror weight $w_{\mathrm{mir},s} = \Omega_s^2 / (\Omega_s^2 + \frac{1}{2}k_{\parallel,\mathrm{eff}}^2 v_{\mathrm{th}\parallel,s}^2) = \mathcal{O}(B^2)$,
  $$q_{\parallel,s}^{\mathrm{SHD}} = -\chi_\parallel \frac{v_{\mathrm{th}\parallel,s}}{k_{\parallel,\mathrm{eff}}} w_{\mathrm{mir},s}\, \nabla_\parallel p_{\parallel,s}, \qquad q_{\perp,s}^{\mathrm{SHD}} = -\chi_\perp \frac{v_{\mathrm{th}\parallel,s}}{k_{\parallel,\mathrm{eff}}} w_{\mathrm{mir},s}\!\left[\nabla_\parallel p_{\perp,s} - p_{\perp,s}\!\left(1 - \frac{p_{\perp,s}}{p_{\parallel,s}}\right)\!\nabla_\parallel \ln B\right].$$
- **Species-specific ion vs. electron whistler cap & energy-conserving update:** Both species obey free-streaming saturation $q_{\mathrm{fs},s} = p_s v_{\mathrm{th}\parallel,s}$, while electrons at $\beta_e > 1$ additionally obey the marginal oblique-whistler bound $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3 / \beta_e = 3\,p_e v_{\mathrm{th},e}/\beta_e$ (Komarov et al. 2018, `arXiv:1711.11462`, Eq. 3.4; Perrone et al. 2024, `arXiv:2402.06718`, Eq. 5):
  $$q_{\parallel/\perp,s} = \frac{q_{\parallel/\perp,s}^{\mathrm{SHD}}}{\sqrt{1 + (q_{\parallel/\perp,s}^{\mathrm{SHD}} / q_{\mathrm{cap},s})^2}}, \qquad q_{\mathrm{cap},i} = q_{\mathrm{fs},i}, \qquad q_{\mathrm{cap},e} = \min\!\left(q_{\mathrm{fs},e},\;\frac{3\,p_e v_{\mathrm{th}\parallel,e}}{\max(\beta_e, 1)}\right).$$
  The gyrotropic pressure increments $\Delta p_{\parallel,s}^{\mathrm{raw}} = w_{\mathrm{mag,box},s}\Delta t[-\nabla\cdot(q_{\parallel,s}\hat{\mathbf{b}}) + 2q_{\perp,s}\nabla\cdot\hat{\mathbf{b}}]$ and $\Delta p_{\perp,s}^{\mathrm{raw}} = w_{\mathrm{mag,box},s}\Delta t[-\nabla\cdot(q_{\perp,s}\hat{\mathbf{b}}) - q_{\perp,s}\nabla\cdot\hat{\mathbf{b}}]$ are scaled by a single global scalar CFL factor $s_{\mathrm{lim}} = \min\!\left(1,\, 0.25/\max_{\mathbf{x}}(|\Delta p_\parallel^{\mathrm{raw}}|/p_\parallel,\,|\Delta p_\perp^{\mathrm{raw}}|/p_\perp)\right)$, guaranteeing positivity while conserving box-integrated thermal energy $\int(\frac{1}{2}p_{\parallel,s} + p_{\perp,s})\,\mathrm{d}^3x$ to machine precision ($\le 2.7\times 10^{-15}$).

### 4. Trace-Preserving Bohm-Bounded Microinstability & Geometric Scattering ($\mathsf{C}_s[\mathsf{P}_s]$)

When Larmor-scale mirror, firehose, or whistler fluctuations are unresolved on a macroscale grid ($\rho_s < \Delta x$), $\mathsf{C}_s[\mathsf{P}_s] = -\nu_{\mathrm{eff},s}(\mathsf{P}_s - p_s\mathsf{I})$ supplies **strictly trace-preserving** pitch-angle isotropization ($\mathrm{Tr}\,\mathsf{C}_s[\mathsf{P}_s] \equiv 0$, verified to $\le 1.8\times 10^{-15}$ per step), with total scattering rate
$$\nu_{\mathrm{eff},s} = \underbrace{w_{\mathrm{box},s}\frac{v_{\mathrm{th},s} k_{\parallel,\mathrm{fld}}}{2\pi}}_{\text{fold-end streaming}} + \underbrace{w_{\mathrm{box},s}|\Omega_s|\exp\!\left(-\frac{1}{K_{\mathrm{curv}}\rho_s}\right)}_{\text{curvature scattering}} + \underbrace{w_{\mathrm{sub},s}|\Omega_s| W_s}_{\text{microinstability }\le |\Omega_s|},$$
where $K_{\mathrm{curv}} = |(\hat{\mathbf{b}}\cdot\nabla)\hat{\mathbf{b}}|$, $k_{\parallel,\mathrm{fld}} = \mathrm{clip}\!\left(\sqrt{\langle K_{\mathrm{curv}}^2 B^4\rangle/\langle B^4\rangle},\, k_0,\, k_{\max}\right)$, $w_{\mathrm{box},s} = [1 + (k_0\rho_s)^2]^{-1}$, $w_{\mathrm{sub},s} = [1 + (k_{\max}\rho_s)^2]^{-1}$, and $W_s = \langle|\delta\mathbf{B}_{\mathrm{micro}}|^2\rangle/B^2 \in [10^{-6}, 1]$ (Melville, Schekochihin & Kunz 2016 `arXiv:1512.08131` Eqs. 23 & 37) obeys
$$\frac{\mathrm{d}W_s}{\mathrm{d}t} = \left(2\gamma_{\mathrm{inst},s} - \gamma_{\mathrm{damp},s}\right) W_s(1 - W_s), \qquad \gamma_{\mathrm{inst},s} = \gamma_{\mathrm{mir},s} + \gamma_{\mathrm{fh},s}.$$
All growth- and decay-rate coefficients are derived analytically or taken directly from primary kinetic literature:
1. **Linear mirror maximum growth rate $\gamma_{\mathrm{mir},s}$ (derived from Rincon, Schekochihin & Cowley 2015 `arXiv:1407.4707` Eq. 21):**
   Maximizing Eq. (21) of Rincon et al. (2015) analytically over $(k_\parallel, k_\perp)$ yields the near-threshold prefactor $C_{\mathrm{mir}} = \frac{\sqrt{2}}{12\sqrt{\pi}} = \frac{1}{6\sqrt{2\pi}} \approx \frac{1}{15.04}$ and large-$\Delta$ ceiling $C_{\mathrm{mir,cap}} = \frac{1}{2\sqrt{6\pi}} \approx 0.1152$:
   $$\gamma_{\mathrm{mir},0,s} = C_{\mathrm{mir}} \frac{\beta_{\perp,s} |\Omega_s| \Lambda_{\mathrm{mir},s}^2}{\max(1 + \Delta_s, 0.2)}, \qquad \gamma_{\mathrm{mir},s} = \frac{\gamma_{\mathrm{mir},0,s}}{\sqrt{1 + (\gamma_{\mathrm{mir},0,s}/(C_{\mathrm{mir,cap}}|\Omega_s|))^2}}, \qquad \Lambda_{\mathrm{mir},s} = \max(0, \Delta_s - \beta_{\perp,s}^{-1}),$$
   matching full-Stix hot-plasma kinetic Vlasov maximum mirror growth rates within $1.06\text{--}1.27\times$ across $\beta_\parallel \in [40, 100]$ (Section 2F).
2. **Oblique firehose maximum growth rate $\gamma_{\mathrm{fh},s}$ (Kunz, Schekochihin & Stone 2014 `arXiv:1402.0010`, p. 2):**
   With $\Lambda_{\mathrm{fh},s} = \max(0, -2\beta_{\parallel,s}^{-1} - \Delta_s)$ and peak wavenumber $(k_\parallel\rho_s)_* = 0.4$,
   $$\gamma_{\mathrm{fh},s} = C_{\mathrm{fh}} |\Omega_s| \sqrt{\Lambda_{\mathrm{fh},s}}, \qquad C_{\mathrm{fh}} \equiv \frac{0.4}{\sqrt{2}} \approx 0.2828,$$
   matching full-Stix oblique firehose growth rates within $0.87\text{--}0.96\times$ (Section 2F) and automatically bounded by $0.283|\Omega_s|$ for all physical $\Delta_s > -1$.
3. **Microturbulence free-decay rate $\gamma_{\mathrm{damp},s}$ (Melville, Schekochihin & Kunz 2016 `arXiv:1512.08131`, Eqs. 24 & 38, Figs. 4–5 & 8–9):**
   $$\gamma_{\mathrm{damp},s} = \frac{c_{\mathrm{damp}}(\Delta_s)\,|\Omega_s|}{\max(\beta_{\parallel,s}, 1)}, \qquad c_{\mathrm{damp}}(\Delta_s) = \begin{cases} 0.19, & \Delta_s \ge 0 \text{ (mirror)}, \\ 0.90, & \Delta_s < 0 \text{ (firehose)}. \end{cases}$$

### 5. Closed-Form Effective Magnetofluid Anisotropic Stress Tensor $\mathbf{\Pi}_s$ & AP-IMEX Gyration Solver

In the quasi-steady viscous limit ($|\omega| \ll \nu_{\mathrm{tot},s}(\mathbf{k})$), the traceless pressure-tensor equation reduces to
$$\left(\nu_{\mathrm{tot},s}(\mathbf{k})\mathcal{I} - \Omega_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}\right)\mathbf{\Pi}_s = -p_s\mathsf{W}_s, \qquad \mathsf{W}_s = \nabla\mathbf{u}_s + (\nabla\mathbf{u}_s)^T - \frac{2}{3}(\nabla\cdot\mathbf{u}_s)\mathsf{I}.$$
Decomposing the 5-dimensional space of symmetric traceless tensors into the three mutually orthogonal eigenspaces of $(\mathcal{G}_{\hat{\mathbf{b}}}^{(2)})^2$ (eigenvalues $0, -1, -4$):
$$\mathsf{W}_s^{(0)} = \frac{3}{2}\!\left(\hat{\mathbf{b}}\hat{\mathbf{b}} - \frac{1}{3}\mathsf{I}\right)\!(\hat{\mathbf{b}}\hat{\mathbf{b}}:\mathsf{W}_s), \qquad \mathsf{W}_s^{(1)} = \mathsf{P}_\perp\mathsf{W}_s\hat{\mathbf{b}}\hat{\mathbf{b}} + \hat{\mathbf{b}}\hat{\mathbf{b}}\mathsf{W}_s\mathsf{P}_\perp, \qquad \mathsf{W}_s^{(2)} = \mathsf{W}_s - \mathsf{W}_s^{(0)} - \mathsf{W}_s^{(1)},$$
with $\mathsf{P}_\perp = \mathsf{I} - \hat{\mathbf{b}}\hat{\mathbf{b}}$, analytic inversion gives
$$\mathbf{\Pi}_s = -\eta_{0,s}\mathsf{W}_s^{(0)} - \eta_{1,s}\mathsf{W}_s^{(2)} - \eta_{2,s}\mathsf{W}_s^{(1)} - \eta_{3,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(2)}] - \eta_{4,s}\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s^{(1)}],$$
$$\eta_{0,s} = \frac{p_s}{\nu_{\mathrm{tot},s}^{(0)}}, \quad \eta_{1,s} = \frac{p_s\nu_{\mathrm{tot},s}^{(2)}}{(\nu_{\mathrm{tot},s}^{(2)})^2 + 4\Omega_s^2}, \quad \eta_{2,s} = \frac{p_s\nu_{\mathrm{tot},s}^{(1)}}{(\nu_{\mathrm{tot},s}^{(1)})^2 + \Omega_s^2}, \quad \eta_{3,s} = \frac{p_s\Omega_s}{(\nu_{\mathrm{tot},s}^{(2)})^2 + 4\Omega_s^2}, \quad \eta_{4,s} = \frac{p_s\Omega_s}{(\nu_{\mathrm{tot},s}^{(1)})^2 + \Omega_s^2}.$$
Because $\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}$ is Frobenius-skew-symmetric, $\mathsf{W}_s : \mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{W}_s] \equiv 0$ identically (dissipationless gyroviscosity) and $-\mathbf{\Pi}_s : \nabla\mathbf{u}_s = \frac{1}{2}(\eta_{0,s}\|\mathsf{W}_s^{(0)}\|_F^2 + \eta_{1,s}\|\mathsf{W}_s^{(2)}\|_F^2 + \eta_{2,s}\|\mathsf{W}_s^{(1)}\|_F^2) \ge 0$.

**Asymptotic-Preserving (AP) IMEX Implicit Gyration for Stiff Electron Magnetization ($\Omega_e\Delta t \gg 1$):**
In 3D ion–electron ($m_i/m_e = 100$) QN-UM10 simulations, once electrons magnetize, $|\Omega_e|\Delta t \approx 6\text{--}15 \gg 1$ on macroscale timesteps. External Strang splitting of Lorentz gyration (`rotP`) outside an explicit RK2 step allows unrotated non-gyrotropic electron pressure perturbations $\delta\mathsf{P}_{e,\mathrm{ng}} \sim p_e(\nabla\mathbf{u}_e)\Delta t$ to grow $\mathcal{O}(|\Omega_e|\Delta t)$ times too large inside the RK2 stages and feed an $\mathcal{O}(\Delta t)$ splitting error into $\nabla\times(m_i\nabla\cdot\mathsf{P}_e/e)$—producing a spurious $3\text{--}5\times$ monotonic drift in $B^2$ as $N$ increases (since $\Delta t \propto N^{-2}$). Using the analytic 3-eigenspace decomposition above with $\nu \to 1/\Delta t$ gives the closed-form L-stable implicit gyration inverse ($\theta_s = \Omega_s\Delta t$),
$$\left(\mathcal{I} - \theta_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}\right)^{-1}[\mathsf{P}] = p\mathsf{I} + \mathsf{S}^{(0)} + \frac{\mathsf{S}^{(1)} + \theta_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{S}^{(1)}]}{1 + \theta_s^2} + \frac{\mathsf{S}^{(2)} + \theta_s\mathcal{G}_{\hat{\mathbf{b}}}^{(2)}[\mathsf{S}^{(2)}]}{1 + 4\theta_s^2},$$
where $\mathsf{S} = \mathsf{P} - p\mathsf{I}$. Applied inside both two-stage IMEX (explicit Heun + L-stable implicit gyration) stages ($\mathsf{P}_s^{(1)} = (\mathcal{I}-\Delta t\,\Omega_s^{(1)}\mathcal{G}_{\hat{\mathbf{b}}^{(1)}}^{(2)})^{-1}[\mathsf{P}_s^n + \Delta t\,\mathcal{S}_s^n]$, $\mathsf{P}_s^{n+1} = (\mathcal{I}-\frac{\Delta t}{2}\Omega_s^{n+1}\mathcal{G}_{\hat{\mathbf{b}}^{n+1}}^{(2)})^{-1}[\frac{1}{2}(\mathsf{P}_s^n+\mathsf{P}_s^{(1)}) + \frac{\Delta t}{2}\mathcal{S}_s^{(1)}]$), this operator strictly preserves $\mathrm{Tr}\,\mathsf{P}_s$ (to $\le 5.0\times 10^{-17}$ across both stages), integrates the gyrotropic CGL subspace ($m=0$) with zero damping, reduces to standard RK2 as $|\Omega_s|\Delta t \to 0$, and recovers the asymptotic FLR gyroviscous balance $\delta\mathsf{P}_{s,\mathrm{ng}} = \mathcal{O}(\mathcal{S}_s/\Omega_s)$ as $|\Omega_s|\Delta t \to \infty$, eliminating the stiff $\Delta t$-dependent splitting error across $N \in \{12, 16, 20\}$.

### 6. Complete Closure Specification & Classification of Fixed Constants

**The closure has zero per-run retuned parameters**: every numerical constant below is fixed once from analytical kinetic theory or published kinetic simulations and held identical across every linear and nonlinear calculation without retuning to any benchmark. It is **not** free of fixed modeling constants; the table below classifies every constant in the closure and numerical solver:

| Quantity / Constant | Value / Formula | Classification | Origin / Justification |
| :--- | :--- | :--- | :--- |
| $\chi_\parallel, \chi_{\mathrm{sh}}, \chi_\perp$ | $2/\sqrt{\pi},\; \sqrt{\pi}/2,\; 1/\sqrt{\pi}$ | Analytically derived | Low/high-$\zeta$ Padé matching to kinetic $R(\zeta)$ (Sec. 2; Hunana et al. 2019) |
| Rank-3 resolvent weights | $(\frac{3}{4},\frac{1}{4}),\;(\frac{1}{4},\frac{3}{4})$ with poles $(1,9)$ | Analytically derived | Analytic inversion of $(\mathsf{I}_4 - x\mathsf{G}_3)$ (Sec. 3) |
| $C_{\mathrm{mir}},\; C_{\mathrm{mir,cap}}$ | $\frac{\sqrt{2}}{12\sqrt{\pi}} \approx \frac{1}{15.04},\; \frac{1}{2\sqrt{6\pi}} \approx 0.1152$ | Analytically derived | Near-threshold & large-$\Delta$ maxima of Rincon, Schekochihin & Cowley (2015) Eq. (21) |
| $(k_\parallel\rho_s)_* \Rightarrow C_{\mathrm{fh}}$ | $0.4 \Rightarrow 0.4/\sqrt{2} \approx 0.2828$ | Literature-sourced kinetic constant | Peak oblique firehose wavenumber, Kunz, Schekochihin & Stone (2014, p. 2); Stix verified in Sec. 2F |
| $c_{\mathrm{damp,mir}},\; c_{\mathrm{damp,fh}}$ | $0.19,\; 0.90$ | Literature-sourced kinetic fits | Free-decay fits in Melville, Schekochihin & Kunz (2016, Figs. 8–9 & 4–5) |
| Whistler heat-flux prefactor | $q_{\parallel,e,\mathrm{wh}} = 1.5\,n_e m_e v_{\mathrm{th},e}^3/\beta_e = 3p_e v_{\mathrm{th},e}/\beta_e$ | Literature-sourced kinetic fit | Marginal whistler heat flux, Komarov et al. (2018, Eq. 3.4) & Perrone et al. (2024, Eq. 5) |
| $k_{\parallel,\mathrm{eff}}$ | $2k_0 = 4\pi/L$ | Fixed modeling stand-in | Standard computational SHD outer-scale stand-in (Squire et al. 2023 Sec. 3.1.1; Majeski et al. 2024 Sec. 2.1); sensitivity tested across $\{k_0, 2k_0, 4k_0\}$ in Sec. 6C |
| $W_{\min},\; W_{\max}$ | $10^{-6},\; 1$ | Subgrid seed floor & Bohm cap | Prevents $W=0$ absorbing state; enforces Bohm bound $\nu_{\mathrm{micro},s} \le |\Omega_s|$ |
| $\nu_H$ (3D spectral); $k_{\mathrm{filt}}$ (2D) | $0.08(\Delta x/\pi)^4$; $\exp(-0.05\Delta t(k/k_{\max})^{12})$ | Numerical grid stabilization | Standard pseudo-spectral dealiasing hyperdissipation (not part of analytical closure) |

### 7. Proof of Theorems 1–3 & Finite-$L/d_e$ Weibel Scaling Theory

- **Theorem 1 (Thermodynamic Realizability & Necessity of Gyro-Averaged $\mathcal{D}_s^{\mathrm{mag}}$):**
  In the Frobenius-orthonormal 6-vector basis $(T_{xx}, T_{yy}, T_{zz}, \sqrt{2}T_{xy}, \sqrt{2}T_{xz}, \sqrt{2}T_{yz})^T$, $\mathcal{D}_s^{\mathrm{unmag}}(\mathbf{k})$ is real symmetric with eigenvalues $\{\chi_\parallel w_{\perp,\parallel}, \chi_{\mathrm{sh}} w_{\perp,\mathrm{sh}}(\times 2), \chi_\perp w_{\perp,\perp}(\times 3)\} |k|v_{\mathrm{th},s} > 0$, while $\mathcal{D}_s^{\mathrm{mag}}(\mathbf{k})$ is diagonal in the $\hat{\mathbf{b}}$-frame with non-negative entries $\{(1-w_{\perp,\parallel})\chi_\parallel, (1-w_{\perp,\mathrm{sh}})\chi_{\mathrm{sh}}(\times 2), (1-w_{\perp,\perp})\chi_\perp(\times 3)\} |k_\parallel|v_{\mathrm{th},s} \ge 0$. Hence $\mathcal{H}_s = \mathcal{D}_s^{\mathrm{unmag}} + \mathcal{D}_s^{\mathrm{mag}} \succeq 0$ for all $(\theta, k\rho_s)$ (strictly positive at finite $k\rho_s$). Retaining an unbalanced off-diagonal rank-3 magnetized flux component $Q_{xzz} = -i\,\mathrm{sgn}(k_\parallel)\chi_{\mathrm{sh}} T_{xz}$ produces negative Hermitian eigenvalues ($\min\lambda = -30.33$ at $k_\perp/k_\parallel = 100$). Nonlinearly, for the Gaussian entropy density $S_{G,s} = \frac{1}{2}n_s\ln\det\mathsf{P}_s$, trace-preserving $\mathsf{C}_s[\mathsf{P}_s] = -\nu_{\mathrm{eff},s}(\mathsf{P}_s - p_s\mathsf{I})$ yields $\dot{S}_{G,s}|_{\mathsf{C}} = \frac{1}{2}n_s\nu_{\mathrm{eff},s}[\frac{\mathrm{Tr}\,\mathsf{P}_s}{3}\mathrm{Tr}(\mathsf{P}_s^{-1}) - 3] \ge 0$ by the AM–HM inequality, vanishing iff $\mathsf{P}_s = p_s\mathsf{I}$.

- **Theorem 2 (Intermediate-Regime Ion-Weibel Suppression & Hybridization, $\rho_e \ll k^{-1} \ll \rho_i$):**
  For unmagnetized bi-Maxwellian ions ($k\rho_i \gg 1$) and magnetized isotropic electrons ($b_e = \frac{1}{2}k_\perp^2\rho_e^2 \ll 1$, $|\omega| \ll |\Omega_e|$) in $\mathbf{B}_0 = B_0\hat{\mathbf{z}}$:
  1. **Perpendicular O-mode ($\mathbf{k}=k\hat{\mathbf{x}}, \delta\mathbf{E}\parallel\hat{\mathbf{z}}$):** Only the $n=0$ electron cyclotron harmonic survives, giving $k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e) + 1 - (1+\Delta_{iz})R(\zeta_i) = 0$ and threshold $\Delta_{iz} > k^2 d_i^2 + (m_i/m_e)\Gamma_0(b_e) \to m_i/m_e$ ($1834.0$ at $m_i/m_e=1836, \beta=100, kd_i=0.2$).
  2. **Perpendicular X-mode ($\mathbf{k}=k\hat{\mathbf{x}}, \delta\mathbf{E}\perp\hat{\mathbf{z}}$):** Coupling $(E_x, E_y)$ with magnetized electron $\mathbf{E}\times\mathbf{B}$ diamagnetic and ambipolar terms yields $\Delta_{iy} > k^2 d_i^2[1 + \beta_e(\Gamma_0-\Gamma_1) + \frac{1}{2}\beta_i(\Gamma_0-\Gamma_1)^2] \to k^2\rho_i^2(\frac{1}{2} + \frac{T_e}{T_i} + \frac{1}{\beta_i})$ ($6.03$ vs. asymptotic $6.04$ at $k\rho_i = 2.0$), stabilizing X-mode ion Weibel on all $k\rho_i > 1$.
  3. **Surviving parallel mode ($\mathbf{k}\parallel\mathbf{B}_0$):** Cold magnetized electrons contribute the Hall whistler term $\pm\omega/\Omega_i$, yielding $k_\parallel^2 d_i^2 \pm \omega/\Omega_i + 1 - (1+\Delta_i)R((\omega\mp\Omega_i)/(k_\parallel v_{\mathrm{th},i})) = 0$, shifting the unstable cutoff from $kd_i = 0.50$ down to $kd_i \approx 0.23$ and suppressing growth by $0.022\times\text{--}0.278\times$. UM10 retains parallel streaming along $\hat{\mathbf{b}}$ and matches kinetic growth rates within $0.54\%\text{--}17.55\%$ at $m_i/m_e \in \{100, 1836\}$.

- **Theorem 3 (Double-Error Cancellation in Local-$k_0$ Relaxation Closures):**
  Equating the local rate $\nu_0 = k_{0,\alpha} v_{\mathrm{th},\alpha}/\sqrt{2}$ (Wang et al. 2015; Hanebring et al. 2026) to the nonlocal rate $\chi_{\mathrm{sh}}|k|v_{\mathrm{th},\alpha}$ at the stirring wavenumber $k_0 = 2\pi/L$ requires $k_{0,\alpha}/k_0 = \sqrt{\pi/2} = 1.2533$ (empirical $1.3$), which underdamps $k_{\mathrm{w}} \approx 10 k_0$ Weibel modes by $\sim 10\times$ while non-conservatively isotropizing $\mathbf{k}=\mathbf{0}$ anisotropy (freezing $\Delta(1.50)=0.258$ vs. Vlasov $1.133$).

- **Regime-Dependent Scaling of 2D Shear-Driven Weibel $\tau_{\mathrm{lin}}(L/d_e, S_0)$ (Zhou et al. 2022):**
  With instantaneous Weibel growth rate $\gamma_B \sim \Delta_e^\alpha \omega_{pe} v_{\mathrm{th},e}/c$ and shear-driven anisotropy $\Delta_e \sim S_0 \tau^\kappa$, setting the WKB growth integral to order unity gives (Zhou et al. 2022 `arXiv:2110.01134` Eq. 15; asymptotic Eq. 18)
  $$\tau_{\mathrm{lin}} \sim \left(\frac{L}{d_e}\right)^{-1/(\kappa\alpha+1)} S_0^{-\alpha/(\kappa\alpha+1)}.$$
  The asymptotic exponents $(-1/4, -3/8)$ require **both** $\kappa \to 2$ ($\tau_{\mathrm{lin}} \lesssim 0.1$, pre-plateau short-time shear expansion $\Delta_e \propto S_0 \tau^2$) **and** $\alpha \to 3/2$ ($\Delta_e \ll 1$, weak-anisotropy Weibel), which Zhou et al. (2022) note requires $L/d_e \gtrsim 10^4$. At moderate scale separations $L/d_e \lesssim 200$ ($S_0 = 0.2$, **post-plateau regime** where $\tau_{\mathrm{lin}} > \tau_0 \approx 0.25$), $\kappa(\tau)$ drops to $0.6\text{--}1.0$ (Section 3C), yielding $\tau_{\mathrm{lin}} \sim (L/d_e)^{-1/2}$ and steeper-than-$-3/8$ $S_0$ scaling ($\approx -0.54$). In the **pre-plateau regime** ($L/d_e > 200$), $\kappa(\tau)$ increases toward $1.6\text{--}1.8$: the $S_0$ exponent approaches $-3/8$ already by $L/d_e = 384\text{--}512$, while in UM10 (which preserves the bi-Maxwellian/Padé linear Weibel exponent $\alpha \approx 1.30\text{--}1.42$ rather than PIC's non-Maxwellian $\alpha_{\mathrm{PIC}} \approx 2$ at moderate $L/d_e$), $\kappa\alpha + 1 \approx 2.9\text{--}3.3$ keeps the $L/d_e$ slope around $-0.30$ to $-0.41$ up to $L/d_e = 1024$ before converging smoothly to $-1/4$ for $L/d_e \gtrsim 10^4$.

## Verification

All analytical identities (including rank-3 tensor symmetry, unnormalized cyclic-sum divergence, 4D kernel / minimum-norm proof, linearized bi-Maxwellian Vlasov transverse-flux vanishing, rank-2 viscosity inversion, and AP-IMEX gyration resolvent), linear dispersion relations across all five magnetization regimes plus full-Stix subgrid verification, nonlinear 1D-2V Vlasov–Maxwell benchmarks plus finite-$\tau$ $\kappa(\tau)$ and pair-plasma WKB-UM10 asymptotic continuation, 2D Zhou (2022)/Hanebring (2026) Weibel multi-point $L/d_e$ ($n=8$: $32\text{--}384$) and $S_0$ ($n=5$ at $L/d_e=64$ and $384$) scaling fits, matched 1D-3V hybrid-PIC magnetized firehose/mirror benchmarks, and 3D AP-IMEX QN-UM10 dynamo multi-seed ensembles ($n=6$ at $N=12$), grid-resolution convergence ($N \in \{12, 16, 20\}$ with identical physical $\mathbf{B}_0$ and $\mathbf{f}(t)$), and legacy Strang-split/cooling/$k_{\parallel,\mathrm{eff}}$ diagnostics are reproduced directly with zero per-run retuning by [`verify.py`](verify.py) (Python 3, stdlib + `numpy` + `scipy` only, no network).

In Section 6, saturated averages (`B2_sat`, `M2_sat`, `EB/EK`, `sat/M0^2`, `sat/Msat^2`, `Mir/FH/St`, `wh_e`) are computed over the final third of each run (`t >= 2T/3`), reducing single-tail forcing-gust variance relative to the previous 6-snapshot tail (`EB/EK(6pt)` is also computed in Section 6C to reproduce the legacy reviewer reruns). We report both `g_raw*L/U` (legacy fit over $5b_0 < b < 0.35 b_{\max}$) and `g_ind*L/U` (post-electron-magnetization fit over $t \ge 2$, $\rho_e < L$, $b < 0.5 b_{\max}$ prior to peak).

Command executed: `python3 verify.py` (exit code `0`, runtime `93.8s`, `workers=10`):

```text
================================================================================================
SECTION 1: RANK-3 HEAT-FLUX ALGEBRA, VISCOUS STRESS, RESOLVENT & THERMODYNAMIC THEOREMS
================================================================================================
  [PASS] Rank-3 Q^unmag (unnorm cyc sum): sym_err=4.44e-16, div_err=3.29e-15, 1/3_norm_check=2.75e-15
  [PASS] Rank-3 div map 6x10: rank=6, dim(ker)=4, min_Frob_norm_err=1.38e-14, P_perp^3_Q=1.08e-15, Vlasov_dQ_trans=1.83e-15
  [PASS] Rank-2 viscosity inversion: max_err=7.42e-14, max|W:G_b(W)|=4.00e-15, min(-Pi:grad_u)=8.0677e-03
  [PASS] AP-IMEX gyration resolvent (|Om*dt|=285): max_res=5.84e-13, max|dTr|=3.55e-15
  [PASS] Rank-3 gyration resolvent: eigs=[-3. -1.  1.  3.]j, max_partial_frac_err=1.11e-16
  [PASS] 6x6 linearized UM10 heat-flux divergence PSD (all theta, k*rho): min_eig(H)=+5.986e-08
  [PASS] Counterexample (naive off-diagonal rank-3 Q^mag at k_perp/k_par=100): min_eig=-30.33 < 0
  [PASS] Nonlinear Gaussian-entropy H-theorem for C[P]: min(dS/dt / (n*nu))=+8.9144e-02 >= 0

================================================================================================
SECTION 2: LINEAR VLASOV-MAXWELL DISPERSION ACROSS ALL 5 REGIMES (FIXED COEFFICIENTS)
================================================================================================

--- 2A: Unmagnetized Magnetic Landau Damping (Pusztai et al. 2020) ---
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

--- 2F: Subgrid Max Growth Rates vs Full-Stix Kinetic Vlasov (RSC15 Eq. 21 & KSS14 p. 2) ---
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

================================================================================================
SECTION 3: NONLINEAR 1D-2V VLASOV-MAXWELL vs 1D UM10 (MAGNETIZATION, SHEAR & WKB SCALING)
================================================================================================

--- 3A: Magnetization Suppression of Magnetic Landau Damping (Pusztai 2020 Fig. 4b, L/d_e=20, k*d_e=0.3142) ---
  L/rho_e0  Vlasov g/g0    UM10 g/g0  Wang1.3 g/g0   q=0 g/g0
  Unmagnetized baseline (L/rho_e0=0.05): Vlasov g0=1.4909e-03, UM10 g0=1.3917e-03 (err=-6.65%)
      0.05        1.000        0.933         0.904      6.827
      0.50        0.916        0.920         0.892      5.876
      1.50        0.491        0.785         0.801      2.364
      3.00        0.104        0.322         0.580      0.050
      4.50        0.055        0.118         0.387      0.108

--- 3B: Unmagnetized Driven Shear Flow (Zhou et al. 2022 Eq. 4, S0=0.2) ---
    tau       Exact(M, <Pyy>, D)        UM10(M, <Pyy>, D)   UM10 Pyy/D err  Wang k0=1.3 D
   0.20 (0.220, 1.021, 0.184)   (0.231, 1.017, 0.147)    0.33% / 20.15%        0.143
   0.42 (0.276, 1.152, 0.397)   (0.314, 1.148, 0.387)    0.38% /  2.42%        0.333
   0.60 (0.278, 1.290, 0.492)   (0.305, 1.309, 0.529)    1.50% /  7.69%        0.371
   1.50 (0.278, 1.990, 1.133)   (0.278, 2.032, 1.126)    2.13% /  0.64%        0.258
  [PASS] Exact steady-state Mach plateau M_inf = 0.2784 vs UM10(1.50) = 0.2782 (Wang k0=1.3 freezes D=0.258)

--- 3C: Finite-tau Anisotropy Exponent kappa(tau) & WKB-UM10 Asymptotic Continuation (L/de=64..65536) ---
    tau  D_Vlasov    D_UM10  kappa_Vlasov  kappa_UM10
   0.02    0.0024    0.0022           ---         ---
   0.04    0.0094    0.0085         1.990       1.928
   0.10    0.0556    0.0462         1.945       1.844
   0.20    0.1841    0.1470         1.728       1.669
   0.35    0.3501    0.3171         1.149       1.374
   0.50    0.4397    0.4564         0.639       1.020
   0.70    0.5474    0.5935         0.651       0.781
  Pair-plasma WKB-UM10 continuation (C_thr=2.806 calibrated at L/de=128, S0=0.2):
    L/de=    64: tau_lin=0.5171 (local L/de slope=    ---; asymptotic -1/4=-0.2500)
    L/de=   128: tau_lin=0.3970 (local L/de slope=-0.3812; asymptotic -1/4=-0.2500)
    L/de=   256: tau_lin=0.3122 (local L/de slope=-0.3468; asymptotic -1/4=-0.2500)
    L/de=   384: tau_lin=0.2734 (local L/de slope=-0.3268; asymptotic -1/4=-0.2500)
    L/de=   512: tau_lin=0.2496 (local L/de slope=-0.3170; asymptotic -1/4=-0.2500)
    L/de=  1024: tau_lin=0.2019 (local L/de slope=-0.3059; asymptotic -1/4=-0.2500)
    L/de=  4096: tau_lin=0.1352 (local L/de slope=-0.2895; asymptotic -1/4=-0.2500)
    L/de= 16384: tau_lin=0.0922 (local L/de slope=-0.2760; asymptotic -1/4=-0.2500)
    L/de= 65536: tau_lin=0.0636 (local L/de slope=-0.2682; asymptotic -1/4=-0.2500)
    WKB S0 scan (L/de=   64): slope = -0.6967 (asymptotic -3/8=-0.3750)
    WKB S0 scan (L/de=  384): slope = -0.5053 (asymptotic -3/8=-0.3750)
    WKB S0 scan (L/de=16384): slope = -0.4099 (asymptotic -3/8=-0.3750)
    WKB S0 scan (L/de=65536): slope = -0.3996 (asymptotic -3/8=-0.3750)

================================================================================================
SECTION 4: 2D ZHOU (2022) / HANEBRING (2026) WEIBEL BENCHMARK & MULTI-POINT SCALING FITS
================================================================================================

--- 4A: Noiseless Setup (Hanebring 2026 App. A: L/de=128, S0=0.2, beta_e0^-1=1.41e-6) ---
  UM10 (fixed)    : D(0.42)=0.384 | tau_lin=0.645 | g_max/w_pe=0.0343 | b_sat=1.062e-02
  Wang k0=1.3     : D(0.42)=0.314 | tau_lin=0.387 | g_max/w_pe=0.0592 | b_sat=9.678e-03

--- 4B: 8-Point L/de Scan at S0=0.20 (Post-Plateau 32..192 -> Pre-Plateau 192..384) ---
   L/de    N  tau_lin   D_lin   D_max  k_pk*de  g_max/wpe  b_tot_sat
     32   32   0.9703  0.7511  0.7521    0.393    0.04625  1.056e-02
     48   40   0.6208  0.5589  0.6104    0.524    0.06151  8.008e-03
     64   48   0.5586  0.5794  0.6107    0.589    0.03993  1.457e-02
     96   56   0.4781  0.5391  0.5391    0.589    0.03774  1.441e-02
    128   56   0.3969  0.4699  0.4761    0.540    0.03377  1.303e-02
    192   80   0.3349  0.3856  0.3864    0.524    0.02579  9.357e-03
    256   96   0.2834  0.3253  0.3278    0.393    0.02148  7.121e-03
    384  128   0.2465  0.2497  0.2504    0.393    0.01560  5.166e-03
  Wang k0=1.3 L/de=128: tau_lin=0.3219 | D_max=0.2499 | k_pk*de=0.442 | g_max=0.04080 | b_sat=8.851e-03
  Wang k0=1.3 L/de= 64: tau_lin=0.4492 | D_max=0.3423 | k_pk*de=0.589 | g_max=0.05505 | b_sat=8.419e-03
  Fit tau_lin vs L/de post-plateau (32..192, n=6): slope = -0.5553 +/- 0.0586 (R^2=0.9574; Zhou22 post-plateau=-0.50)
  Fit tau_lin vs L/de post-plateau (48..192, n=5): slope = -0.4543 +/- 0.0239 (R^2=0.9917)
  Fit tau_lin vs L/de pre-plateau (192..384, n=3): slope = -0.4354 +/- 0.0653 (R^2=0.9780; 256->384 local=-0.3441)
  Fit tau_lin vs L/de full range   (32..384, n=8): slope = -0.5194 +/- 0.0344 (R^2=0.9743)

--- 4C: 5-Point S0 Scans (S0 in {0.10, 0.15, 0.20, 0.30, 0.40}) at L/de=64 (Post) vs L/de=384 (Pre) ---
  Post-plateau L/de= 64 (N=48) :
    S0=0.10: tau_lin=0.8813 | D_max=0.2515 | k_pk*de=0.393 | g_max=0.01338 | b_sat=2.312e-03
    S0=0.15: tau_lin=0.6703 | D_max=0.4345 | k_pk*de=0.589 | g_max=0.02877 | b_sat=7.959e-03
    S0=0.20: tau_lin=0.5586 | D_max=0.6107 | k_pk*de=0.589 | g_max=0.03993 | b_sat=1.457e-02
    S0=0.30: tau_lin=0.4531 | D_max=0.9320 | k_pk*de=0.589 | g_max=0.05623 | b_sat=2.457e-02
    S0=0.40: tau_lin=0.4195 | D_max=1.2428 | k_pk*de=0.589 | g_max=0.06631 | b_sat=3.098e-02
    -> tau_lin ~ S0^(-0.5435 +/- 0.0431) [R^2=0.9815] | D_max ~ S0^(+1.1441) | g_max ~ S0^(+1.1248)
  Pre-plateau  L/de=384 (N=128):
    S0=0.10: tau_lin=0.3201 | D_max=0.1731 | k_pk*de=0.393 | g_max=0.01023 | b_sat=2.806e-03
    S0=0.15: tau_lin=0.2739 | D_max=0.2157 | k_pk*de=0.393 | g_max=0.01357 | b_sat=4.102e-03
    S0=0.20: tau_lin=0.2465 | D_max=0.2504 | k_pk*de=0.393 | g_max=0.01560 | b_sat=5.166e-03
    S0=0.30: tau_lin=0.2105 | D_max=0.3076 | k_pk*de=0.491 | g_max=0.01937 | b_sat=6.769e-03
    S0=0.40: tau_lin=0.1867 | D_max=0.3556 | k_pk*de=0.491 | g_max=0.02205 | b_sat=8.071e-03
    -> tau_lin ~ S0^(-0.3868 +/- 0.0043) [R^2=0.9996] | D_max ~ S0^(+0.5183) | g_max ~ S0^(+0.5479)

================================================================================================
SECTION 5: MATCHED 1D-3V HYBRID-PIC vs UM10 SUBGRID vs HARD-WALL vs CGL (ZERO PER-RUN RETUNING)
================================================================================================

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

================================================================================================
SECTION 6: 3D QN-UM10 DYNAMO (AP-IMEX, MULTI-SEED ENSEMBLES & N=12,16,20 CONVERGENCE)
================================================================================================

--- 6A: 6-Seed Ensembles at N=12 (Pure Trace-Preserving AP-IMEX, Resolution-Independent IC/Forcing) ---
  Pair  L/de=126 weak (f=0.12) (n=6 seeds: [1, 2, 3, 7, 11, 42]):
    U_rms=0.193+/-0.036 [0.152, 0.258] | Pt=1.82+/-0.27 [1.52, 2.35] (pi=0.91, pe=0.91)
    g_raw*L/U=1.04+/-0.41 [0.59, 1.85] | g_ind*L/U=0.90+/-0.38 [0.48, 1.65]
    EB/EK=1.08+/-0.14 [0.94, 1.34] (<B2>/<M2>=1.08) | sat/M0^2=0.38+/-0.09 [0.23, 0.52] | sat/Msat^2=0.53+/-0.07 [0.46, 0.66]
    B2_sat=4.45e-02+/-1.21e-02 [2.70e-02, 6.48e-02] | b_max=1.85e-02+/-3.11e-03 [1.20e-02, 2.13e-02] (min amp=1195x)
    rho(e/i) end=0.055/0.055 | t_mag(e/i)=0.41/0.41 | Mir/FH/St=0.30/0.12/0.59 | wh_e=0.96
    Conservation & realizability: minP=0.47 | max_dE_mic=1.3e-15 max_dE_hf=1.3e-15 max_dE_gyro=2.3e-17
  Pair  L/de=126 med  (f=0.22) (n=6 seeds: [1, 2, 3, 7, 11, 42]):
    U_rms=0.341+/-0.061 [0.285, 0.445] | Pt=2.94+/-0.59 [2.31, 4.08] (pi=1.47, pe=1.47)
    g_raw*L/U=1.39+/-0.75 [0.18, 2.32] | g_ind*L/U=0.91+/-0.27 [0.51, 1.40]
    EB/EK=0.93+/-0.20 [0.65, 1.31] (<B2>/<M2>=0.87) | sat/M0^2=0.18+/-0.04 [0.12, 0.24] | sat/Msat^2=0.46+/-0.10 [0.32, 0.66]
    B2_sat=1.02e-01+/-3.12e-02 [6.86e-02, 1.57e-01] | b_max=2.89e-02+/-5.87e-03 [2.41e-02, 4.14e-02] (min amp=2407x)
    rho(e/i) end=0.043/0.043 | t_mag(e/i)=0.40/0.40 | Mir/FH/St=0.27/0.11/0.62 | wh_e=0.96
    Conservation & realizability: minP=0.46 | max_dE_mic=1.8e-15 max_dE_hf=2.7e-15 max_dE_gyro=3.2e-17
  Pair  L/de=378 unmg (f=0.22) (n=6 seeds: [1, 2, 3, 7, 11, 42]):
    U_rms=0.531+/-0.073 [0.441, 0.617] | Pt=3.40+/-0.65 [2.55, 4.51] (pi=1.70, pe=1.70)
    g_raw*L/U=0.73+/-0.39 [0.24, 1.31] | g_ind*L/U=0.82+/-0.15 [0.57, 1.04]
    EB/EK=0.73+/-0.12 [0.57, 0.91] (<B2>/<M2>=0.70) | sat/M0^2=0.12+/-0.04 [0.08, 0.18] | sat/Msat^2=0.37+/-0.06 [0.29, 0.46]
    B2_sat=1.77e-01+/-3.92e-02 [1.37e-01, 2.43e-01] | b_max=5.82e-02+/-1.30e-02 [4.52e-02, 7.71e-02] (min amp=90324x)
    rho(e/i) end=0.011/0.011 | t_mag(e/i)=0.75/0.75 | Mir/FH/St=0.12/0.05/0.82 | wh_e=0.96
    Conservation & realizability: minP=0.46 | max_dE_mic=1.8e-15 max_dE_hf=2.7e-15 max_dE_gyro=5.0e-17
  Ion-e mi/me=100 L/de=378     (n=6 seeds: [1, 2, 3, 7, 11, 42]):
    U_rms=0.100+/-0.026 [0.079, 0.153] | Pt=1.86+/-0.23 [1.61, 2.33] (pi=1.34, pe=0.52)
    g_raw*L/U=3.36+/-2.92 [0.70, 8.72] | g_ind*L/U=0.96+/-0.56 [0.38, 2.01]
    EB/EK=0.53+/-0.20 [0.25, 0.83] (<B2>/<M2>=0.44) | sat/M0^2=0.15+/-0.06 [0.05, 0.23] | sat/Msat^2=0.26+/-0.10 [0.12, 0.41]
    B2_sat=4.52e-03+/-1.03e-03 [3.70e-03, 6.63e-03] | b_max=1.59e-03+/-4.42e-04 [1.28e-03, 2.55e-03] (min amp=2560x)
    rho(e/i) end=0.037/0.584 | t_mag(e/i)=0.06/0.36 | Mir/FH/St=0.55/0.43/0.02 | wh_e=0.74
    Conservation & realizability: minP=0.42 | max_dE_mic=1.8e-15 max_dE_hf=2.7e-15 max_dE_gyro=3.6e-17

--- 6B: Grid-Resolution Convergence N in {12, 16, 20} (Identical Physical B0 & f(t)) ---
  Ion-e mi/me=100 L/de=378:
    N=12 (seeds [1, 7, 42]): U=0.096+/-0.012 [0.082, 0.112] | B2_sat=4.94e-03 | Pt=1.83 | EB/EK=0.59+/-0.22 [0.30, 0.83] (<B2>/<M2>=0.51) | g_ind=0.73+/-0.28 [0.48, 1.12] | Mir/FH/St=0.54/0.44/0.02
          s=1 : U=0.093 B2=6.63e-03 M2=8.00e-03 EB/EK=0.83 g_raw=+1.47 g_ind=+0.57 Pt=1.82 ri=0.44
          s=7 : U=0.112 B2=4.46e-03 M2=1.51e-02 EB/EK=0.30 g_raw=+1.52 g_ind=+0.48 Pt=1.97 ri=0.61
          s=42: U=0.082 B2=3.73e-03 M2=5.72e-03 EB/EK=0.65 g_raw=+5.87 g_ind=+1.12 Pt=1.70 ri=0.65
    N=16 (seeds [1, 7, 42]): U=0.094+/-0.009 [0.083, 0.106] | B2_sat=4.41e-03 | Pt=1.81 | EB/EK=0.51+/-0.10 [0.38, 0.60] (<B2>/<M2>=0.49) | g_ind=1.00+/-0.87 [0.34, 2.23] | Mir/FH/St=0.56/0.42/0.02
          s=1 : U=0.092 B2=4.96e-03 M2=8.70e-03 EB/EK=0.57 g_raw=+0.71 g_ind=+0.34 Pt=1.82 ri=0.48
          s=7 : U=0.106 B2=4.84e-03 M2=1.28e-02 EB/EK=0.38 g_raw=+1.50 g_ind=+0.43 Pt=1.92 ri=0.60
          s=42: U=0.083 B2=3.44e-03 M2=5.75e-03 EB/EK=0.60 g_raw=+8.96 g_ind=+2.23 Pt=1.70 ri=0.73
    N=20 (s=42): U=0.082 B2=4.07e-03 M2=5.69e-03 EB/EK=0.72 g_raw=+10.80 g_ind=+1.14 Pt=1.69 ri=0.66 Mir/FH/St=0.61/0.36/0.03
  Pair  mi/me=1   L/de=378:
    N=12 (seeds [1, 42]): U=0.535+/-0.026 [0.509, 0.561] | B2_sat=1.53e-01 | Pt=3.25 | EB/EK=0.65+/-0.06 [0.59, 0.72] (<B2>/<M2>=0.65) | g_ind=0.80+/-0.11 [0.68, 0.91] | Mir/FH/St=0.14/0.06/0.80
          s=1 : U=0.509 B2=1.55e-01 M2=2.62e-01 EB/EK=0.59 g_raw=+1.02 g_ind=+0.91 Pt=3.19 ri=0.01
          s=42: U=0.561 B2=1.51e-01 M2=2.11e-01 EB/EK=0.72 g_raw=+0.26 g_ind=+0.68 Pt=3.31 ri=0.01
    N=16 (seeds [1, 42]): U=0.565+/-0.026 [0.539, 0.590] | B2_sat=1.42e-01 | Pt=3.44 | EB/EK=0.51+/-0.03 [0.47, 0.54] (<B2>/<M2>=0.50) | g_ind=0.77+/-0.13 [0.64, 0.91] | Mir/FH/St=0.16/0.07/0.78
          s=1 : U=0.539 B2=1.39e-01 M2=2.94e-01 EB/EK=0.47 g_raw=+1.26 g_ind=+0.91 Pt=3.38 ri=0.01
          s=42: U=0.590 B2=1.45e-01 M2=2.69e-01 EB/EK=0.54 g_raw=+0.91 g_ind=+0.64 Pt=3.49 ri=0.01
    N=20 (s=42): U=0.600 B2=1.32e-01 M2=2.81e-01 EB/EK=0.47 g_raw=+1.09 g_ind=+0.70 Pt=3.56 ri=0.01 Mir/FH/St=0.17/0.07/0.76

--- 6C: Diagnostics: Explicit Cooling (cool=2), k_par,eff Sensitivity, & Legacy Strang-Split Bug Reproduction ---
  Ion-e explicit cooling (gamma_cool=2, n=2 seeds [1, 42]): Pt=1.02+/-0.01 [1.01, 1.03] | b_max=5.62e-03+/-2.67e-03 [2.95e-03, 8.28e-03] | EB/EK=0.50+/-0.03 [0.46, 0.53] | Mir/FH/St=0.62/0.33/0.05
  Ion-e k_par,eff=1*k0 (n=2 seeds [1, 42]): U=0.088 Pt=1.76 B2=5.01e-03 EB/EK=0.71 wh_e=0.52 Mir/FH/St=0.60/0.37/0.03
  Ion-e k_par,eff=2*k0 (n=2 seeds [1, 42]): U=0.088 Pt=1.76 B2=5.18e-03 EB/EK=0.74 wh_e=0.74 Mir/FH/St=0.60/0.36/0.03
  Ion-e k_par,eff=4*k0 (n=2 seeds [1, 42]): U=0.088 Pt=1.76 B2=5.54e-03 EB/EK=0.80 wh_e=1.00 Mir/FH/St=0.62/0.35/0.03
  Legacy Strang-split + N-coupled RNG diagnostic (reproducing Round-2 reviewer observation):
    Legacy N12_s1 : U=0.124 g_raw*L/U=+5.96 EB/EK(6pt)=5.06 b_max=8.63e-03 B2=2.50e-02
    Legacy N12_s7 : U=0.078 g_raw*L/U=+0.68 EB/EK(6pt)=0.76 b_max=3.63e-03 B2=3.16e-03
    Legacy N12_s42: U=0.111 g_raw*L/U=+1.01 EB/EK(6pt)=0.81 b_max=4.81e-03 B2=1.08e-02
    Legacy N16_s42: U=0.104 g_raw*L/U=+2.73 EB/EK(6pt)=2.87 b_max=3.85e-03 B2=1.22e-02

================================================================================================
ALL VERIFICATION ASSERTIONS PASSED! Total runtime: 93.8s (workers=10)
================================================================================================
```

**Extended High-Cost Convergence Scans ([`run_extended_scans.py`](run_extended_scans.py)):**
Using the identical `verify.py` kernels outside the 5-minute `verify.py` budget, we also ran:
1. **Extended 3D AP-IMEX ensembles (8 seeds `[1, 2, 3, 7, 11, 13, 42, 99]` at $N=12$ and 3 matched seeds `[1, 7, 42]` across $N \in \{12, 16, 20\}$):**
   - `Ion-e` ($m_i/m_e=100, L/d_e=378$): $N=12$ ($n=8$): $U_{\mathrm{rms}} = 0.099 \pm 0.023$, $P_t = 1.88 \pm 0.21$, $B_{\mathrm{sat}}^2 = 4.65\times 10^{-3} \pm 1.13\times 10^{-3}$, $E_B/E_K = 0.54 \pm 0.20$ (`[0.25, 0.83]`, $\langle B^2\rangle/\langle M^2\rangle = 0.47$), `g_raw*L/U` $= 3.51 \pm 2.55$ (`[0.70, 8.72]`), `g_ind*L/U` $= 1.14 \pm 0.58$ (`[0.38, 2.01]`), Mir/FH/St $= 55/43/2\%$. Across 3 matched seeds `[1, 7, 42]`, $N = 12 / 16 / 20$ give $U_{\mathrm{rms}} = 0.096 / 0.094 / 0.093$, $P_t = 1.83 / 1.81 / 1.81$, $B_{\mathrm{sat}}^2 = 4.94 / 4.41 / 5.22 \times 10^{-3}$, $E_B/E_K = 0.59 / 0.51 / 0.63$ ($\langle B^2\rangle/\langle M^2\rangle = 0.51 / 0.49 / 0.56$), `g_ind*L/U` $= 0.73 / 1.00 / 0.66$, and Mir/FH/St $= 54/44/2\%$, $56/42/2\%$, $55/43/3\%$.
   - `Pair-378` ($m_i/m_e=1, L/d_e=378$): $N=12$ ($n=8$): $E_B/E_K = 0.73 \pm 0.10$ (`[0.57, 0.91]`), `g_ind*L/U` $= 0.90 \pm 0.20$ (`[0.57, 1.21]`). Across 3 matched seeds `[1, 7, 42]`, $N = 12 / 16 / 20$ give $B_{\mathrm{sat}}^2 = 1.75 / 1.56 / 1.60 \times 10^{-1}$, $E_B/E_K = 0.63 / 0.50 / 0.50$, `g_ind*L/U` $= 0.72 / 0.71 / 0.83$, and Mir/FH/St $= 13/6/81\%$, $15/7/78\%$, $16/7/78\%$.
2. **Extended high-$L/d_e$ 2D Weibel scans ($L/d_e \in \{512, 768, 1024\}$):**
   - Fine-grid ($N=224, \Delta t = 0.40$) 5-point $S_0 \in \{0.10, 0.15, 0.20, 0.30, 0.40\}$ scan at $L/d_e = 512$: $\tau_{\mathrm{lin}} = \{0.2815, 0.2414, 0.2168, 0.1843, 0.1655\}$, fitting **$\tau_{\mathrm{lin}} \propto S_0^{-0.3845 \pm 0.0026}$** ($R^2 = 0.9999$, within $2.5\%$ of asymptotic $-3/8 = -0.375$), $\Delta_{\max} \propto S_0^{+0.4481 \pm 0.0058}$ ($R^2 = 0.9995$), $\gamma_{B,\max} \propto S_0^{+0.5930 \pm 0.0206}$ ($R^2 = 0.9963$); fine-grid $L/d_e = 768$ ($N=320, \Delta t = 0.40$) gives $\tau_{\mathrm{lin}} = 0.1881$ (local fine-grid $512 \to 768$ slope $-0.3502$; combined $[192, 768]$ slope $-0.4084 \pm 0.0204$, $R^2 = 0.9926$, joining `verify.py`'s $192\text{--}384$ with fine-grid $512\text{--}768$).
   - Fast pre-plateau continuation up to $L/d_e = 1024$ ($N=144/192/224$): $\tau_{\mathrm{lin}} = \{0.2232, 0.1898, 0.1743\}$ at $L/d_e = \{512, 768, 1024\}$, fitting **$\tau_{\mathrm{lin}} \propto (L/d_e)^{-0.3561 \pm 0.0077}$** ($R^2 = 0.9986$) over $[256, 1024]$ with local $768 \to 1024$ slope **$-0.2960$** approaching $-1/4$ monotonically.

## Sources

All 20 sources listed below were downloaded directly from arXiv and inspected in their LaTeX source distributions (and embedded PDF figures where noted):

1. **Rincon, F. (2019)**, *Dynamo theories*, J. Plasma Phys. 85, 205850401. <https://arxiv.org/abs/1903.07829> (Sec. 6.2–6.6)
2. **Zhou, M., Zhdankin, V., Kunz, M. W., Loureiro, N. F., & Uzdensky, D. A. (2024)**, *Magnetogenesis in a collisionless plasma: from Weibel instability to turbulent dynamo*, Astrophys. J. <https://arxiv.org/abs/2308.01924> (Sec. II–IV, Fig. 5)
3. **Hanebring, L., Juno, J., Hakim, A., TenBarge, J. M., & Pusztai, I. (2026)**, *From Weibel seeds to collisionless dynamos beyond pair-plasmas*, arXiv:2601.10472. <https://arxiv.org/abs/2601.10472> (Sec. 2–4, App. A–B, Figs. 7–9)
4. **Kunz, M. W., Schekochihin, A. A., & Stone, J. M. (2014)**, *Firehose and Mirror Instabilities in a Collisionless Shearing Plasma*, Phys. Rev. Lett. 112, 205003. <https://arxiv.org/abs/1402.0010>
5. **Rincon, F., Schekochihin, A. A., & Cowley, S. C. (2015)**, *Nonlinear mirror instability*, Mon. Not. R. Astron. Soc. 447, L45–L49. <https://arxiv.org/abs/1407.4707> (Eq. 21)
6. **Melville, S., Schekochihin, A. A., & Kunz, M. W. (2016)**, *Pressure-anisotropy-driven microturbulence and magnetic-field evolution in shearing, collisionless plasma*, Mon. Not. R. Astron. Soc. 459, 2701–2720. <https://arxiv.org/abs/1512.08131> (Figs. 4–5 & 8–9, Eqs. 23–24, 37–38)
7. **Wang, L., Hakim, A. H., Bhattacharjee, A., & Germaschewski, K. (2015)**, *Comparison of multi-fluid moment models with Particle-in-Cell simulations of collisionless magnetic reconnection*, Phys. Plasmas 22, 012108. <https://arxiv.org/abs/1409.0262>
8. **Komarov, S., Schekochihin, A. A., Churazov, E., & Spitkovsky, A. (2018)**, *Self-inhibiting thermal conduction in a high-beta, whistler-unstable plasma*, J. Plasma Phys. 84, 905840305. <https://arxiv.org/abs/1711.11462> (Eq. 3.4)
9. **St-Onge, D. A., & Kunz, M. W. (2018)**, *Fluctuation Dynamo in a Collisionless, Weakly Magnetized Plasma*, Astrophys. J. Lett. <https://arxiv.org/abs/1806.11162>
10. **Hunana, P., Tenerani, A., Zank, G. P., Goldstein, M. L., Webb, G. M., et al. (2019)**, *An introductory guide to fluid models with anisotropic temperatures. Part 2. Kinetic theory, Padé approximants and Landau fluid closures*, J. Plasma Phys. <https://arxiv.org/abs/1901.09360>
11. **Pusztai, I., Juno, J., Brandenburg, A., TenBarge, J. M., Hakim, A., & Francisquez, M. (2020)**, *Dynamo in Weakly Collisional Nonmagnetized Plasmas Impeded by Landau Damping of Magnetic Fields*, Phys. Rev. Lett. <https://arxiv.org/abs/2001.11929> (Fig. 4b)
12. **St-Onge, D. A., Kunz, M. W., Squire, J., & Schekochihin, A. A. (2020)**, *Fluctuation dynamo in a weakly collisional plasma*, J. Plasma Phys. <https://arxiv.org/abs/2003.09760>
13. **Zhou, M., Zhdankin, V., Kunz, M. W., Loureiro, N. F., & Uzdensky, D. A. (2022)**, *Spontaneous magnetization of collisionless plasma through the action of a shear flow*, PNAS. <https://arxiv.org/abs/2110.01134> (Sec. 2–3, Eqs. 4, 15, 18, `taulin_Lde_scalings.pdf`, `taulin_S0_scalings.pdf`)
14. **Squire, J., Kunz, M. W., Arzamasskiy, L., Johnston, Z., Quataert, E., & Schekochihin, A. A. (2023)**, *Pressure anisotropy and viscous heating in weakly collisional plasma turbulence*, J. Plasma Phys. 89, 905890417. <https://arxiv.org/abs/2303.00468> (Eq. 2.10 & Sec. 3.1.1)
15. **Sironi, L., Comisso, L., & Golant, R. (2023)**, *Generation of near-equipartition magnetic fields in turbulent collisionless plasmas*, Phys. Rev. Lett. <https://arxiv.org/abs/2307.15112>
16. **Perrone, L. M., Berlok, T., & Pfrommer, C. (2024)**, *Thermal conductivity with bells and whistlers: Suppression of the magnetothermal instability in galaxy clusters*, Astron. Astrophys. <https://arxiv.org/abs/2402.06718> (Eq. 5)
17. **Majeski, S., Kunz, M. W., & Squire, J. (2024)**, *Self-organization in collisionless, high-$\beta$ turbulence*, J. Plasma Phys. <https://arxiv.org/abs/2405.02418> (Sec. 2.1)
18. **Adduci Faria, S., Santos-Lima, R., & de Gouveia Dal Pino, E. M. (2025)**, *Effective Viscosity in the Intracluster Medium During Magnetic Field Amplification via Turbulent Dynamo*, arXiv:2506.12221. <https://arxiv.org/abs/2506.12221>
19. **Bacchini, F., Pucci, F., Servidio, S., Valentini, F., & Matthaeus, W. H. (2026)**, *Turbulent Magnetogenesis and Large-scale Magnetic Dynamo Amplification in Ion--electron Plasmas*, arXiv:2607.04437. <https://arxiv.org/abs/2607.04437>
20. **Akutagawa, K., Imada, S., & Shoda, M. (2026)**, *A generalized energy-consistent finite difference scheme for 10-moment magnetohydrodynamics*, arXiv:2608.25441. <https://arxiv.org/abs/2608.25441>

## Comparison with known results

- **Earlier Physics Commons submission (#11784, Revision Rounds 1 & 2):** This Revision Round 2 directly addresses both new reviewer requests on issue #11784 (see [`CHANGES.md`](CHANGES.md)), building on the Round-1 fixes (strictly trace-preserving scattering, energy-conserving SHD heat-flux CFL scaling, explicit $k_{\parallel,\mathrm{eff}}=2k_0$, derived RSC15/KSS14/MSK16 subgrid rates, and corrected rank-3 4D kernel + unnormalized cyclic sum):
  1. Diagnosed and fixed two numerical bugs in Section 6 (grid-dependent initial-field RNG / adaptive-$\Delta t$ forcing history, and $\Omega_e\Delta t \gg 1$ Strang-splitting error in `rotP` replaced by closed-form AP-IMEX implicit gyration), reported multi-seed means $\pm$ standard deviations and min–max scatter plus $N \in \{12, 16, 20\}$ grid convergence with identical physical $\mathbf{B}_0$ and $\mathbf{f}(t)$, and **withdrew all single-seed 3D quantitative ranges and PIC-agreement claims** (including single-seed $\gamma_B L/U$, tight $E_B/E_K$, and the previous `cool=2` $17\%$ stable-fraction match to St-Onge & Kunz 2018).
  2. **Withdrew and corrected** the erroneous claim that the 2-point 2D Weibel benchmark ($L/d_e \in \{64, 128\}$, $S_0 \in \{0.2, 0.3\}$) cleanly reproduces $(L/d_e)^{-1/4} S_0^{-3/8}$, replacing it with an 8-point $L/d_e \in [32, 384]$ scan (extended to $1024$), 5-point $S_0$ scans at $L/d_e = 64, 384$ (extended to $512$), and 1D WKB-UM10 continuation up to $L/d_e = 65536$ establishing quantitative consistency with Zhou et al. (2022)'s post-plateau vs. pre-plateau vs. asymptotic regimes.
- **Vs. Local-$k_0$ 10-moment closures (Wang et al. 2015 `arXiv:1409.0262`; Hanebring et al. 2026 `arXiv:2601.10472`):** Local isotropic relaxation $\nabla\cdot\mathsf{Q}_\alpha = k_{0,\alpha}\frac{v_{\mathrm{th},\alpha}}{\sqrt{2}}(\mathsf{P}_\alpha - p_\alpha\mathsf{I})$ yields the wrong $k^4/k_{0,e}$ scaling for magnetic Landau damping ($413.0\%$ error at $kd_e = 0.20$ vs. UM10's $1.129\%$), cannot simultaneously match 2D Weibel $\Delta_{e,\max}$, $k_{\mathrm{pk}}d_e$, and $\gamma_{B,\max}$ ($k_{0,e}/k_0=1.3$ overpredicts noiseless $\gamma_{B,\max}/\omega_{pe} = 0.0592$ vs. UM10's $0.0343$ and kinetic $[0.030, 0.040]$), fails to suppress magnetic Landau damping once magnetized ($0.387$ at $L/\rho_{e0}=4.5$ vs. Vlasov $0.055$ and UM10 $0.118$), spuriously destroys $k=0$ anisotropy (freezing $\Delta(1.50)=0.258$ vs. Vlasov $1.133$ and UM10 $1.126$), and lacks magnetized mirror-force heat flux $q_\perp$ and electron whistler saturation.
- **Vs. Zero-heat-flux 10-moment closures (Akutagawa et al. 2026 `arXiv:2608.25441`; $q=0$ baseline in Hanebring et al. 2026 App. A):** Setting $\mathsf{Q}_s = 0$ omits magnetic Landau damping ($\gamma_B^- = 0$), overpredicts weak-anisotropy Weibel growth rates by $+106.1\%$ to $+2206.2\%$ (vs. UM10's $-0.09\%$ to $-7.62\%$), and fails to capture the kinetic mirror threshold (predicting stability at $\Delta = 2/\beta_\perp$ where UM10 matches kinetic growth rates to $0.072\%\text{--}1.711\%$).
- **Vs. Gyrotropic CGL / Braginskii-MHD with hard-wall limiters (St-Onge et al. 2020 `arXiv:2003.09760`; Squire et al. 2023 `arXiv:2303.00468`; Majeski et al. 2024 `arXiv:2405.02418`; Adduci Faria et al. 2025 `arXiv:2506.12221`):** Gyrotropic closures cannot represent unmagnetized Weibel magnetogenesis, break down at magnetic nulls $\mathbf{B}=0$, and lack an FLR cutoff for parallel firehose ($\gamma_{\mathrm{Brag}}/\Omega_i = 0.08573$ at $k\rho_i=0.70$ where kinetic and UM10 both stabilize). Hard-wall anisotropy limiters violate the physical Bohm bound $\nu_{\mathrm{eff}} \le \Omega_i$ in Phase III ($3|S|\beta/\Omega_i = 4.50$: hard-wall gives $\nu_{\mathrm{eff}}/\Omega_i = 2.33$ for firehose and $4.56$ for mirror, underpredicting hybrid-PIC $|\Delta|$ by $3.4\times\text{--}8.1\times$), whereas UM10's derived logistic subgrid closure naturally caps $\nu_{\mathrm{micro}} \le \Omega_i$ ($\nu_{\mathrm{micro}}/\Omega_i = W = 0.995$ and $0.894 \le 1$; inferred $3S/\langle\Delta\rangle = 1.03\,\Omega_i$ and $0.89\,\Omega_i$ including finite-$\Delta$ factors) and tracks hybrid-PIC within $9\%\text{--}37\%$ across both Phase IV and Phase III.
- **Vs. 2D/3D Kinetic PIC & Hybrid-PIC Weibel and Dynamo Benchmarks (St-Onge & Kunz 2018 `arXiv:1806.11162`; Zhou et al. 2022 `arXiv:2110.01134`; Sironi et al. 2023 `arXiv:2307.15112`; Zhou et al. 2024 `arXiv:2308.01924`; Bacchini et al. 2026 `arXiv:2607.04437`):**
  - In the 2D shear-driven Weibel problem, UM10 matches the fiducial $L/d_e=128, S_0=0.2$ kinetic benchmarks simultaneously, reproduces Zhou et al. (2022)'s post-plateau scaling $\tau_{\mathrm{lin}} \propto (L/d_e)^{-0.555 \pm 0.059}$ ($-0.454 \pm 0.024$ over $[48, 192]$ vs. Zhou's $-1/2$), and reproduces the pre-plateau flattening of the $S_0$ exponent from $-0.544 \pm 0.043$ at $L/d_e=64$ to $-0.387 \pm 0.004$ at $L/d_e=384$ and $-0.3845 \pm 0.0026$ at $L/d_e=512$ (matching Zhou's $-3/8 = -0.375$ within $3\%$). Unlike Zhou et al. (2022)'s 2D PIC (where non-Maxwellian distortion yields $\alpha_{\mathrm{PIC}} \approx 2$ and $\tau_{\mathrm{lin}} \sim (L/d_e)^{-1/4}$ already at $L/d_e \in [256, 1024]$), UM10's bi-Maxwellian/Padé dispersion retains $\alpha \approx 1.30\text{--}1.42$, so its $L/d_e$ slope flattens more gradually ($-0.356 \pm 0.008$ over $[256, 1024]$, local $-0.296$ at $768\to 1024$) and reaches $-1/4$ only at $L/d_e \gtrsim 10^4$ in WKB continuation.
  - In 3D QN-UM10, multi-seed ensembles at $N=12$ and matched-forcing convergence across $N \in \{12, 16, 20\}$ demonstrate qualitatively the full unmagnetized-to-magnetized transition, two-stage $t_{\mathrm{mag},e} < t_{\mathrm{mag},i}$ magnetization, viscous heating, active electron whistler suppression, and order-unity saturation ($E_B/E_K$ ensemble means $0.53\text{--}1.08$, broadly consistent in order of magnitude with Sironi et al. 2023's $\approx 0.5$ and Zhou et al. 2024's $M^2\beta \sim 1$). However, because affordable 3D runs ($N \le 20$, $\sim 2.4$ eddy turnovers in the ion–electron case) exhibit large seed-to-seed scatter in measured growth rates and saturate at higher $\beta_{\mathrm{sat}} \approx 510\text{--}950$ uncooled ($200\text{--}390$ with $\gamma_{\mathrm{cool}}=2$, yielding $2\%\text{--}5\%$ stable fractions rather than St-Onge & Kunz 2018's $19\%$ at $\beta_{\mathrm{sat}} \approx 50$), we do **not** claim quantitative 3D kinetic dynamo agreement. Theorem 2 resolves Zhou et al. (2024) Sec. II's open question on intermediate-regime ion-Weibel suppression by magnetized electrons (consistent with the suppressed ion-Weibel and Biermann dynamics reported at $m_i/m_e=25$ in Bacchini et al. 2026).
