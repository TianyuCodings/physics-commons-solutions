# PC-001962: Optical confinement in both transverse directions of a dielectric laser accelerator

**Four Maxwell–Floquet–Hamiltonian Theorems and Grid-Converged 3D-Maxwell Supported Architectures for 3D Optical Confinement in Alternating-Phase-Focusing DLAs**

## Result

We establish four analytical Maxwell–Floquet–Hamiltonian theorems governing full three-dimensional (3D) optical confinement in subrelativistic alternating-phase-focusing (APF) dielectric laser accelerators (DLAs), solve the three-dimensional vector Maxwell equations ($\nabla\times\mathbf{E} = -i\omega\mu_0\mathbf{H}$, $\nabla\times\mathbf{H} = i\omega\varepsilon(x,y,z)\mathbf{E}$) on periodic dual-pillar unit cells that include **explicit fabricable mechanical supports** (wafer-bonded symmetric $\mathrm{SiO}_2$ posts/wafers, monolithic backside-etched $\mathrm{SiO}_2$ membranes with unstripped hard-mask caps, bottom-only etched $\mathrm{SiO}_2$ posts on SOI, monolithic bulk-Si mesas, and vertical/lateral DBRs) under the **verified stated illumination of every published benchmark**, establish live 4-grid numerical convergence ($\Delta = 24.8 \to 20.0 \to 15.1 \to 12.4\text{ nm}$) for every headline architecture with explicit remaining grid and Monte Carlo uncertainties, and verify all dynamics using modified-Helmholtz full-multipole 3D field expansions inside a 4th-order Yoshida 6D relativistic accelerating symplectic tracker (`|det(J) - 1| = 7.33e-15`, `max|J^T Omega J - Omega| = 1.22e-12`). Throughout, $z$ is the electron beam axis, $x$ is the lateral (in-plane) axis across the vacuum channel (width $w_x = 2a_x$), and $y$ is the vertical (out-of-wafer-plane) axis along pillar height $h$:

1. **Theorem 1 (Complex-Harmonic Maxwell–Floquet Sum Rules, Asymmetric Stability Window, and DC Vertical Stabilization):** Inside any vacuum DLA channel, the synchronous spatial harmonic $e_1(x,y)$ obeys $(\partial_x^2 + \partial_y^2 - \Gamma^2)e_1 = 0$ ($\Gamma = 2\pi/(\beta\gamma\lambda)$), enforcing **two** exact dimensionless curvature sum rules at an $x$-symmetric axis: $\eta_x + \eta_y = 1$ (real amplitude curvature) and $\chi_x + \chi_y = 0$ (imaginary wavefront-phase curvature, $\chi \equiv \chi_x = \mathrm{Im}(\partial_x^2 e_1/e_1)/\Gamma^2$). Under symmetric APF phase alternation $\varphi_s = \pm\varphi_0$ (half-cell length $L$, fractional drift $f_d = L_d/L$, $\theta_0 = \sqrt{K_0\sin\varphi_0}\,L$), any $\chi \neq 0$ injects an **opposite-sign non-alternating DC quadrupolar bias** $\pm b\,\theta_0^2$ ($b \equiv \chi\cot\varphi_0$) into $(x,y)$:
   - The piecewise-constant Floquet defocusing ceiling satisfies $b_{\mathrm{defoc}}(\eta,\theta_0,f_d) = -\frac{\eta^2\theta_0^2}{12}(1+3f_d) + \mathcal{O}(\theta_0^6)$ (verified to $2.05\times 10^{-8}\text{–}4.85\times 10^{-8}$ across $f_d \in [0, 0.20]$).
   - Whenever $\eta_x > |\eta_y|$ (every planar $\eta_y = 0$ and counter-phase hyperbolic $\eta_y < 0$ device), the 3D stability interval $\chi \in (\chi_{\min}^-, \chi_{\max}^+)$ is **strongly sign-asymmetric**: ratio $|\chi_{\min}^-/\chi_{\max}^+| = 324.7\times$ at the Architecture 1B partition $\eta_y = -0.058$ ($[-0.26646, +0.00082]$), $178.0\times$ at Architecture 1A $\eta_y = -0.080$ ($[-0.26931, +0.00151]$), $70.9\times$ at Architecture 2 $\eta_y = -0.133$ ($[-0.28265, +0.00399]$), $54.2\times$ at Architecture 3 $\eta_y = -0.155$ ($[-0.29347, +0.00542]$), and $\infty$ at $\eta_y = 0$ ($[-0.25647, 0]$).
   - **Constructive stabilization ($\chi < 0$, i.e. $\partial_y^2\arg e_1 > 0$):** Negative phase curvature tilts the local synchronous wavevector $\mathbf{k}_{\mathrm{loc}} = -\nabla\Psi$ inward toward the vertical beam axis, converting photon absorption during acceleration ($\cos(\pm\varphi_0) > 0$) into **first-order, constant-sign DC vertical restoring focusing** $K_y^{\mathrm{DC}} = |\chi| K_0 \cos\varphi_0 > 0$ while borrowing excess in-plane APF margin. Conversely, $\chi > \chi_{\max}^+$ causes immediate linear vertical instability (exposed by 3D FDTD on top-pumped bare Si at $\chi_x = +0.02478$ and on laterally pumped Broaddus bulk-Si pillars under flat/diverging illumination at $\chi_x = +0.02350\text{ to }+0.02591$).

2. **Theorem 2A (Propagating-Wave Vertical Closed-Orbit & Reflectivity Bound — Strictly Scoped to $\eta_y < 0$, Single-Sided Top-Pumped Models):** Along a **propagating** axis ($\eta_y < 0$, $k_y = \Gamma\sqrt{|\eta_y|}$) driven from above ($+y$) against a vertical back-reflector of amplitude reflectivity $|r| < 1$ ($R = |r|^2$), the 1D standing wave $e_1(0,y) \propto (e^{+i k_y y} + |r|e^{-i k_y y})/(1+|r|)$ generates purely imaginary phase slope $\tilde{\alpha}_{y,I} = +\sqrt{|\eta_y|}(1-|r|)/(1+|r|) > 0$ ($\tilde{\alpha}_{y,R} = 0$) and a non-alternating downward DC radiation-pressure kick $g_{\mathrm{DC}} = \tilde{\alpha}_{y,I}\theta_0^2\cot\varphi_0$. The exact periodic closed-orbit peak (matching $2\times 2$ inhomogeneous transfer matrices to $0.00\times 10^{0}\text{–}6.22\times 10^{-15}$) is
   $$y_{\mathrm{co,max}}(\theta_y; f_d) = \frac{g_{\mathrm{DC}}}{\theta_y^2}\!\left(1 + \frac{2\sinh(\theta_y/2)}{\Delta(\theta_y; f_d)}\right) = \frac{12\,g_{\mathrm{DC}}}{\theta_y^4(1+3f_d)}\,\mathcal{F}_{\mathrm{co}}(\theta_y; f_d),$$
   inverting to $R_{\min} = \left(\frac{1-\Xi}{1+\Xi}\right)^2$ with $\Xi = \frac{f_{\mathrm{co}}\tilde{a}_y|\eta_y|^{3/2}\theta_0^2(1+3f_d)\tan\varphi_0}{12\,\mathcal{F}_{\mathrm{co}}(\theta_y;f_d)}$. At the top-pumped $600\text{ nm}$ vertical partition ($\eta_y = -0.1545, \theta_0 = 1.20$), $R_{\min}(\text{wall}) = 94.93\%$ and $R_{\min}(50\%) = 97.43\%$ ($94.21\% / 97.06\%$ at $f_d = 0.05$); at the $220\text{ nm}$ SOI partition ($\eta_y = -0.4457, \theta_0 = 1.08$), $R_{\min}(\text{wall}) = 81.92\%$ and $R_{\min}(50\%) = 90.51\%$. **Theorem 2A does NOT apply to evanescent axes ($\eta_x > 0$) by axis exchange** — the previously stated propagating-wave lateral bounds ($42.11\%$ and $65.22\%$) are **withdrawn** and replaced by Theorem 2B below.

3. **Theorem 2B (Evanescent-Channel Two-Wall Dipole, Relative-Phase Tolerance, and 2-Port Lateral-DBR Scattering Law for $\eta_x > 0$):** Along an **evanescent** lateral channel ($\eta_x = \kappa_x^2 > 0$, $(\partial_{\tilde{x}}^2 - \kappa_x^2)f = 0$ on $[-\tilde{a}_x, +\tilde{a}_x]$) with left/right wall amplitudes $(A_L, A_R)$ and complex ratio $\rho = A_R/A_L = |\rho|e^{i\Delta\phi}$ ($\rho \neq -1$), the on-axis complex dipole obeys the exact two-wall identity
   $$\tilde{\alpha}_x(0) = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{\rho - 1}{\rho + 1} \implies \tilde{\alpha}_{x,R} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{|\rho|^2 - 1}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1},\quad \tilde{\alpha}_{x,I} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{2|\rho|\sin\Delta\phi}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1}.$$
   - **Exact closed orbit with simultaneous $\tilde{\alpha}_{x,R}$ and $\tilde{\alpha}_{x,I}$:** $\tilde{\alpha}_{x,R}$ shifts the equilibrium uniformly by $-\tilde{\alpha}_{x,R}/\eta_x$ (invariant across both half-cells and all drifts $f_d \ge 0$), while $\tilde{\alpha}_{x,I}$ adds the Floquet DC kick, giving $\tilde{x}_{\mathrm{co}}(0) = -\tilde{\alpha}_{x,R}/\eta_x - \frac{12\,\tilde{\alpha}_{x,I}\cot\varphi_0}{\eta_x^2\theta_0^2(1+3f_d)}\mathcal{F}_{\mathrm{co}}(\theta_x; f_d)$ (verified against $2\times 2$ inhomogeneous transfer matrices to $0.00\times 10^{0}\text{–}1.78\times 10^{-15}$).
   - **Why $|\tilde{\alpha}_{x,I}| > 1$ occurs with no lateral reflector:** Unlike propagating waves ($|\tilde{\alpha}_{u,I}| \le \sqrt{|\eta_u|}$), both $\coth(\kappa_x\tilde{a}_x) > 1$ ($1.2586$ at $w_x = 225\text{ nm}, \beta = 0.3202, \lambda = 1.93\,\mu\text{m}$) and one-way propagation phase lag across the two silicon pillar rows ($\Delta\phi = -94.0^\circ$, $\cos\Delta\phi < 0$, $|\rho| = 0.836$) amplify $|\tilde{\alpha}_{x,I}^{(0)}|$ above unity ($-1.6681$ in 2D-slice FDTD; $-1.7986$ in 3D bulk-Si FDTD).
   - **Dual-sided lateral relative-phase tolerance ($|\rho| = 1$):** For $\eta_x = 1, \tilde{a}_x = 1.0836, \theta_0 = 1.30, \varphi_0 = 60^\circ$, $|\tilde{\alpha}_{x,I}|_{\max}(\text{wall}) = 0.2178 \implies |\Delta\phi|_{\max}(\text{wall}) = 19.63^\circ$ and $|\tilde{\alpha}_{x,I}|_{\max}(50\%) = 0.1089 \implies |\Delta\phi|_{\max}(50\%) = 9.89^\circ$.
   - **Exact lossless symmetric 2-port lateral-DBR scattering law:** For mirror-symmetric ($x\to -x, z\to\Lambda-z$) dual pillars below first-order diffraction cutoff ($\Lambda < \lambda$) with $m=0$ reflection/transmission $(r_p, t_p)$, even/odd unitary eigenvalues $S_e = r_p + t_p = e^{i\theta_e}$, $S_o = r_p - t_p = e^{i\theta_o}$, and DBR reflectivity $r_D = |r_D|e^{i\phi_D}$ referenced to $x = 0$:
     $$\tilde{\alpha}_x(r_D) = \tilde{\alpha}_x^{(0)}\,\frac{1 - r_D S_e}{1 - r_D S_o}, \qquad \tilde{\alpha}_{x,I}(r_D) = \tilde{\alpha}_{x,I}^{(0)}\,\frac{1 - |r_D|^2}{1 - 2|r_D|\cos(\phi_D + \theta_o) + |r_D|^2}.$$
     Verified directly against live Maxwell FDTD across $N_{\mathrm{DBR}} \in \{0,1,2,3\}$ and pillar–DBR gaps $250\text{–}950\text{ nm}$ (`|r_p|^2 + |t_p|^2 = 0.999985`, `arg(t_p/r_p) = -90.01 deg`, `phase_chk = -180.00 deg`), including the odd-mode Fabry–Pérot pole at $450\text{ nm}$ ($\tilde{\alpha}_{x,R} = +39.5660$, where $|\tilde{x}_{\mathrm{co}}|$ diverges even at $R_D = 99.76\%$). Replacing the withdrawn propagating-wave bounds ($42.11\%/65.22\%$), the derived evanescent lateral-DBR reflectivity lower bounds using $|\tilde{\alpha}_{x,I}^{(0)}| = 1.6681$ and $|t_p|^2 = 0.9686$ are:
     - **Phase-optimized floor ($\phi_D + \theta_o = \pi$):** $R_{D,\min}(\text{wall}) = \mathbf{59.14\%}$, $R_{D,\min}(50\%) = \mathbf{76.99\%}$.
     - **Amplitude-balanced symmetric tuning ($\phi_D + \theta_e = 0$, $\tilde{\alpha}_{x,R}\to 0$):** $R_{D,\min}(\text{wall}) = \mathbf{60.12\%}$, $R_{D,\min}(50\%) = \mathbf{77.62\%}$.
     Because gap mistuning by $100\text{–}200\text{ nm}$ drives $|\tilde{\alpha}_{x,R}|/\eta_x > \tilde{a}_x$ even at $R_D = 99.76\%$, DBR reflectivity alone is necessary but **not sufficient** without gap-phase control.

4. **Theorem 3 (Universal $\gamma$-Independent Nonlinear Cubic-Coupling $V_3$ Pitchfork Bifurcation & Zero-DC-Coupling Duality):** In dimensionless coordinates $(\tilde{x},\tilde{y},\tilde{\phi}) = (\Gamma x, \Gamma y, k_z s)$, the synchronous potential satisfies $\nabla^2\tilde{V} \equiv 0$ with third-order expansion
   $$\frac{\tilde{V}_3}{K_0} = \frac{1}{2}\cos\varphi_s\!\left(\eta_x\tilde{x}^2\tilde{\phi} + \eta_y\tilde{y}^2\tilde{\phi} - \frac{1}{3}\tilde{\phi}^3\right) + \frac{1}{2}\chi\sin\varphi_s\left(\tilde{y}^2 - \tilde{x}^2\right)\tilde{\phi}.$$
   In counter-phase hyperbolic APF ($\eta_y < 0, \chi = 0$), holding peak in-plane stability $\theta_x = \sqrt{1+|\eta_y|}\theta_0 = \theta_*$ fixed collapses longitudinal bucket energy as $U_S \propto (1+|\eta_y|)^{-4}$, and for $r \equiv \omega_y^2/(2|\eta_y|\omega_s^2) < 1$ a vertical-longitudinal escape saddle $Y$ lies below $U_S$ with exact barrier ratio $U_Y/U_S = r^2(3-2r)$ (verified by 60-cell 6D symplectic tracking to $0.03\%\text{–}0.73\%$ relative error across $\eta_y \in [-0.25, -2.50]$), vanishing via pitchfork bifurcation at $r = 1$. Conversely, the $\chi$-cubic term is phase-odd and averages identically to zero over an APF cell. For a **postulated analytical reference field** $(\eta_x=1, \eta_y=0, \chi=-0.030, \alpha_{y,I}=0)$ over 40 cells ($\varphi_0=60^\circ, \tilde{a}_x=\tilde{a}_y=1.0, N=20{,}000$), the idealized 6D acceptance upper bound is $(665.99\pm 30.03)\times 10^{-5}$ ($457.9\times$ postulated hyperbolic $\eta_y=-1.0$ and $30.8\times$ postulated 4-wall elliptic $\eta_x=\eta_y=0.5$ — strictly a theoretical upper bound, not a realizable device claim).

5. **Four Grid-Converged, Physically Supported, Fabricable 3D-Maxwell Architectures (Zero Hand-Zeroed Dipoles; Unsupported `700 nm` & Hand-Zeroed `45.2%` Claims Withdrawn):**
   - **Negative control & explicit withdrawals:** We withdraw the unsupported free-floating `700 nm` (`43.6%`) structure as a buildable device claim and explicitly confirm the reviewer's negative control in live 3D FDTD: adding bottom-only $800\text{ nm}$ $\mathrm{SiO}_2$ posts and substrate to straight $700\text{ nm}$ pillars drives $\alpha_{y,I} = -0.0980$ and collapses full-field 3D transport to **`0.0% ± 0.0%`**. We also completely withdraw the hand-zeroed `45.2%` lateral-DBR (`[Lat-only]`) figure; all Shiloh 2021 and Chlouba 2023 bulk-Si benchmarks now report full-field 3D transport only (`0.0%`).
   - **Four genuinely fabricable supported 3D architectures** (every physical support explicitly included in $\varepsilon(x,y,z)$, refined live across 4 grids $\Delta = 24.8 \to 20.0 \to 15.1 \to 12.4\text{ nm}$ with continuous sub-grid peak finding $y^*$ and analytical $y,z$-overlap subpixeling; quoted at $\Delta = 12.4\text{ nm}$ with conservative remaining grid uncertainty $\max(|v_{12.4}-v_{15.1}|, |v_{15.1}-v_{20.0}|)$ and binomial MC standard error over $N = 2{,}500$ electrons):
     1. **Architecture 1A — Wafer-Bonded Symmetric SOI `750 nm` Straight Single-Etch Dual Si Pillars on Top & Bottom `800 nm` $\mathrm{SiO}_2$ Posts + $\mathrm{SiO}_2$ Wafers (Dual-Sided LATERAL; Peralta-2013-style $\mathrm{SiO}_2$ wafer bonding):** Settled at $12.4\text{ nm}$: $|e_0|/E_L = 0.3457$, $\eta_y = -0.0796 \pm 0.0017$, $\chi_x = -0.0222 \pm 0.0007$, $\alpha_{y,I} = 0.0000 \pm 0.0000$ (enforced by physical top/bottom mirror symmetry). Full-multipole 3D 6D acceptance is $(151.15 \pm 10.82)\times 10^{-5}$ (**$103.9\times$** Hyp-1, **$6.99\times$** Ell). On the Niedermayer 2020 benchmark ($16.75\to 70.8\text{ keV}, 740\,\mu\text{m}, 200\times 220\text{ nm}$), full-field 3D accelerating transport is **`35.4% ± 0.3% (grid) ± 1.0% (MC)`** (`Sep = 36.0% ± 0.2% ± 1.0%`, $\sigma_x=11.3\text{ nm}, \sigma_y=35.7\text{ nm}, M_{11}^{(x)}=+0.60, M_{11}^{(y)}=-1.18$). Under a $20\text{ nm}$ top/bottom post-height fabrication mismatch ($800\text{ nm}$ bottom vs $820\text{ nm}$ top, $20.0\text{ nm}$ grid), $\alpha_{y,I} = +0.0006$ and Full3D transport remains **`35.2% ± 1.0%`**.
     2. **Architecture 1B — Monolithic Single-Wafer Backside-Etched `50 nm` $\mathrm{SiO}_2$ Membrane + Unstripped `80 nm` $\mathrm{SiO}_2$ Hard-Mask Cap on Straight `700 nm` Dual Si Pillars (Dual-Sided LATERAL; zero wafer bonding, single lithography mask):** Settled at $12.4\text{ nm}$: $y^* = -16.8\text{ nm}$, $|e_0|/E_L = 0.2271$, $\eta_y = -0.0581 \pm 0.0013$, $\chi_x = -0.0488 \pm 0.0010$, $\alpha_{y,I} = +0.0088 \pm 0.0002$ (explicitly retained in full-field tracking, same sign on all 4 grids). Full-multipole 3D 6D acceptance is $(176.58 \pm 13.16)\times 10^{-5}$ (**$121.4\times$** Hyp-1, **$8.16\times$** Ell). On the Niedermayer 2020 benchmark, full-field 3D transport is **`33.3% ± 0.4% (grid) ± 0.9% (MC)`** (`Sep = 34.6% ± 0.3% ± 1.0%`, $\sigma_x=13.9\text{ nm}, \sigma_y=30.1\text{ nm}, M_{11}^{(x)}=-0.51, M_{11}^{(y)}=+0.42$). Even with the hard-mask cap completely stripped ($t_{\mathrm{cap}} = 0$, bare $50\text{ nm}$ $\mathrm{SiO}_2$ membrane, $20.0\text{ nm}$ grid), $\alpha_{y,I} = +0.0115$ and Full3D transport remains **`27.9% ± 0.9%`**.
     3. **Architecture 2 — Planar-Lithography 3-Layer Asymmetric Offset `(+23, 0, +27 nm)` `440 nm` Dual Si Pillars on Bottom-Only `800 nm` $\mathrm{SiO}_2$ Posts + Substrate (Dual-Sided LATERAL; zero wafer bonding, zero backside etch):** Settled at $12.4\text{ nm}$: $y^* = +53.4\text{ nm}$, $|e_0|/E_L = 0.3309$, $\eta_y = -0.1341 \pm 0.0035$, $\chi_x = -0.0337 \pm 0.0029$, $\alpha_{y,I} = +0.0028 \pm 0.0032$ (positive on all 4 grids; replacing Round 1's symmetric `+25, 0, +25 nm` which dropped to $\alpha_{y,I} = -0.0050$, `14.2% ± 0.7%` Full3D at $15.1\text{ nm}$). Full-multipole 3D 6D acceptance is $(80.09 \pm 5.80)\times 10^{-5}$ (**$55.1\times$** Hyp-1, **$3.70\times$** Ell). On the Niedermayer 2020 benchmark, full-field 3D transport is **`26.0% ± 0.6% (grid) ± 0.9% (MC)`** (`Sep = 23.6% ± 5.6% (grid) ± 0.8% (MC)`, $\sigma_x=11.0\text{ nm}, \sigma_y=26.9\text{ nm}, M_{11}^{(x)}=+0.64, M_{11}^{(y)}=+1.21$).
     4. **Architecture 3 — Top-Pumped Monolithic 3-Pair $\mathrm{Si}/\mathrm{SiO}_2$ DBR + Retuned Vertex-Aligned C-Bow `600 nm` ($\delta z = +15\text{ nm}, y_v = 352\text{ nm}$, TOP-PUMPED):** Reproducing Round 1's $y_v = 357\text{ nm}$ at $15.1\text{ nm}$ confirms the reviewer's finding ($\alpha_{y,I} = -0.0066$, `15.3% ± 0.7%` Full3D / `23.0% ± 0.8%` Sep). Retuning the vertex to $y_v = 352\text{ nm}$ settles at $12.4\text{ nm}$ to $y^* = +414.4\text{ nm}$, $|e_0|/E_L = 0.3607$, $\eta_y = -0.1547 \pm 0.0007$, $\chi_x = -0.0348 \pm 0.0028$, $\alpha_{y,I} = +0.0009 \pm 0.0009$ (positive across all 4 grids). Full-multipole 3D 6D acceptance is $(59.54 \pm 5.00)\times 10^{-5}$ (**$40.9\times$** Hyp-1, **$2.75\times$** Ell). On the top-pumped Niedermayer 2021 benchmark ($26.5\to 53.0\text{ keV}, 382.4\,\mu\text{m}, 200\times 220\text{ nm}$), full-field 3D transport is **`38.3% ± 0.9% (grid) ± 1.0% (MC)`** (`Sep = 39.2% ± 0.3% ± 1.0%`, $\sigma_x=12.7\text{ nm}, \sigma_y=30.3\text{ nm}, M_{11}^{(x)}=-0.70, M_{11}^{(y)}=+1.18$). A $+1\text{ nm}$ shift to $y_v = 353\text{ nm}$ ($20.0\text{ nm}$ grid) gives $\alpha_{y,I} = -0.0006$ and `36.0% ± 1.0%` Full3D, quantifying a tight vertex sensitivity $|\partial\alpha_{y,I}/\partial y_v| \approx 0.0013\text{ nm}^{-1}$ ($\pm 2\text{–}3\text{ nm}$ fabrication tolerance, far tighter than Architectures 1A/1B).

## Claim

partial result

## Which open part

Problem **PC-001962** (posed in García de Abajo et al., *ACS Photonics* 2025, `arXiv:2503.14678`, Sec. 15.3.2, p. 47) asks whether a **fabricated** dielectric laser accelerator can use its optical fields to keep a subrelativistic input beam confined in **both** transverse coordinates throughout an accelerating section, with experimental evidence of optical restoring action in each transverse direction.

- **What remains open (experimental construction):** Physical nanofabrication of a 3D-confining DLA chip (such as Architectures 1A, 1B, 2, or 3) and direct laboratory SEM/TEM measurement of simultaneous $(x,y)$ optical restoring action together with net electron acceleration remain open and cannot be completed in silico.
- **Which open theoretical, electromagnetic, and design-physics parts this work resolves:** Prior theoretical 3D APF designs (Niedermayer et al. *PRL* 2020; *PRApplied* 2021) relied on real-curvature standing-wave expansions ($\chi = 0, \alpha_{y,I} = 0$) and case-specific numerical optimization without general complex-harmonic stability ceilings, evanescent vs. propagating single-sided reflectivity bounds, or universal nonlinear 3D dynamic-aperture laws. This work proves Theorems 1, 2A, 2B, and 3, solves the 3D vector Maxwell equations directly on actual supported dual-pillar + vacuum-gap + substrate/membrane/DBR geometries under each benchmark's verified stated illumination (correcting the primary-source illumination attribution of Shiloh 2021 vs. Chlouba 2023), establishes live 4-grid numerical convergence down to $\Delta = 12.4\text{ nm}$ with remaining grid and MC uncertainties for four genuinely fabricable supported architectures achieving $26.0\%\text{–}38.3\%$ full-field 3D accelerating transport and $40.9\text{–}121.4\times$ full-field 6D acceptance gain over postulated hyperbolic $\eta_y = -1$ SOI, diagnoses bulk-Si vertical diffraction losses on monolithic chips (Broaddus 2024, Shiloh 2021, Chlouba 2023), and identifies concrete experimental restoring-action signatures ($T_{\mathrm{acc}}$ Laser-ON/OFF contrast, exit $(\sigma_x,\sigma_y)$ compression well below the hard-wall limit $a/\sqrt{3}$, and finite $\mathcal{O}(1)$ core transfer slopes $M_{11}^{(x)}, M_{11}^{(y)}$).

## Derivation

### 1. Synchronous-Harmonic Maxwell–Helmholtz Sum Rules and 6D Relativistic Hamiltonians

Consider an electron of charge $q = -e$ ($e > 0$) and rest mass $m_e$ propagating near $+z$ with reference velocity $v_r(z) = \beta_r c$ and Lorentz factor $\gamma_r = (1-\beta_r^2)^{-1/2}$ through a periodic DLA of local grating period $\Lambda(z) = \beta_r(z)\lambda$ driven at optical frequency $\omega = 2\pi c/\lambda$ ($k_0 = 2\pi/\lambda$, synchronous longitudinal wavenumber $k_z = \omega/(\beta_r c) = 2\pi/(\beta_r\lambda)$). Using the time-harmonic convention $e^{+i\omega t}$ consistently throughout analysis and FDTD, the $m = +1$ synchronous spatial harmonic inside the vacuum channel is
$$\mathbf{E}_1(x,y,z,t) = \mathrm{Re}\!\left[\tilde{\mathbf{E}}_1(x,y)\,e^{i(\omega t - k_z z)}\right], \qquad \mathbf{B}_1(x,y,z,t) = \mathrm{Re}\!\left[\tilde{\mathbf{B}}_1(x,y)\,e^{i(\omega t - k_z z)}\right],$$
where $\tilde{E}_{z,1}(x,y) = \frac{1}{\Lambda}\int_0^\Lambda \tilde{E}_z(x,y,z)e^{+i k_z z}\,dz$. Defining $e_1(x,y) \equiv -\tilde{E}_{z,1}(x,y)$ (so that $q E_{z,1} = +e\,\mathrm{Re}[e_1(x,y)e^{i\varphi}]$ with $\varphi \equiv \omega t - k_z z$), Maxwell's vacuum wave equation $(\nabla^2 + k_0^2)\tilde{E}_{z,1} = 0$ yields the exact 2D modified Helmholtz equation
$$\left(\frac{\partial^2}{\partial x^2} + \frac{\partial^2}{\partial y^2} - \Gamma^2\right) e_1(x,y) = 0, \qquad \Gamma = \sqrt{k_z^2 - k_0^2} = \frac{k_z}{\gamma_r} = \frac{2\pi}{\beta_r\gamma_r\lambda} > 0. \tag{1}$$
From Faraday's law $\nabla\times\tilde{\mathbf{E}}_1 = -i\omega\tilde{\mathbf{B}}_1$,
$$\tilde{B}_{x,1} = \frac{i}{\omega}\partial_y\tilde{E}_{z,1} - \frac{1}{\beta_r c}\tilde{E}_{y,1}, \qquad \tilde{B}_{y,1} = \frac{1}{\beta_r c}\tilde{E}_{x,1} - \frac{i}{\omega}\partial_x\tilde{E}_{z,1}.$$
In the synchronous Lorentz force $\tilde{\mathbf{F}}_\perp = -e(\tilde{\mathbf{E}}_{\perp,1} + \beta_r c\,\hat{\mathbf{z}}\times\tilde{\mathbf{B}}_{\perp,1})$, the transverse electric fields cancel identically against $\beta_r c\,\tilde{\mathbf{B}}_{\perp,1}$ (exact Panofsky–Wenzel theorem):
$$F_x = -\frac{e}{k_z}\,\mathrm{Im}\!\left[\partial_x e_1(x,y)\,e^{i\varphi}\right], \qquad F_y = -\frac{e}{k_z}\,\mathrm{Im}\!\left[\partial_y e_1(x,y)\,e^{i\varphi}\right], \qquad F_z = e\,\mathrm{Re}\!\left[e_1(x,y)\,e^{i\varphi}\right]. \tag{2}$$

#### Dimensionless $\gamma$-independent local 6D Hamiltonian
Fixing local $(\beta,\gamma)$ and defining dimensionless coordinates $\tilde{x} \equiv \Gamma x$, $\tilde{y} \equiv \Gamma y$, $\tilde{\phi} \equiv \varphi - \varphi_s = k_z s$, with $e_1(x,y) = E_0 f(\tilde{x},\tilde{y})$ ($E_0 = e_1(0,0) \in \mathbb{R}_{>0}$, so $(\partial_{\tilde{x}}^2 + \partial_{\tilde{y}}^2 - 1)f = 0$) and characteristic focusing scale $K_0 \equiv \frac{e E_0 k_z}{\gamma^3 m_e \beta^2 c^2} = \frac{e E_0 \Gamma^2}{\gamma m_e \beta^2 c^2 k_z}$, the nonlinear equations of motion in $z$ simplify to a universal $\gamma$-independent unit-mass Hamiltonian
$$\mathcal{H}(\tilde{x},\tilde{p}_x,\tilde{y},\tilde{p}_y,\tilde{\phi},\tilde{p}_\phi; z) = \frac{1}{2}\!\left(\tilde{p}_x^2 + \tilde{p}_y^2 + \tilde{p}_\phi^2\right) + \tilde{V}(\tilde{x},\tilde{y},\tilde{\phi}; \varphi_s(z)), \tag{3}$$
$$\tilde{V}(\tilde{x},\tilde{y},\tilde{\phi}; \varphi_s) = K_0\left\{\mathrm{Im}\!\left[f(\tilde{x},\tilde{y})\,e^{i(\varphi_s + \tilde{\phi})}\right] - \tilde{\phi}\,\mathrm{Re}\!\left[f(0,0)\,e^{i\varphi_s}\right]\right\}. \tag{4}$$
By Eq. (1), $\tilde{V}$ is identically harmonic in all three dimensions at every nonlinear order:
$$\left(\partial_{\tilde{x}}^2 + \partial_{\tilde{y}}^2 + \partial_{\tilde{\phi}}^2\right)\tilde{V} = K_0\,\mathrm{Im}\!\left[\left(\partial_{\tilde{x}}^2 + \partial_{\tilde{y}}^2 - 1\right)f(\tilde{x},\tilde{y})\,e^{i(\varphi_s + \tilde{\phi})}\right] \equiv 0. \tag{5}$$

#### Exact complex curvature sum rules
Around an axis $(0, y^*)$ with general first derivatives $\tilde{\alpha}_x = \tilde{\alpha}_{x,R} + i\tilde{\alpha}_{x,I}$ (vanishing for $x$-mirror-symmetric dual-sided drive) and $\tilde{\alpha}_y = \tilde{\alpha}_{y,R} + i\tilde{\alpha}_{y,I}$ (with $\tilde{\alpha}_{y,R}(y^*) = 0$ at a continuous vertical amplitude extremum $y^*$), the Taylor expansion of $f(\tilde{x},\tilde{y})$ is
$$f(\tilde{x},\tilde{y}) = 1 + \tilde{\alpha}_x\tilde{x} + \tilde{\alpha}_y\tilde{y} + \frac{1}{2}(\eta_x + i\chi_x)\tilde{x}^2 + \frac{1}{2}(\eta_y + i\chi_y)\tilde{y}^2 + \tilde{\alpha}_{xy}\tilde{x}\tilde{y} + \mathcal{O}(r^3), \tag{6}$$
where Eq. (1) enforces two exact Maxwell–Helmholtz curvature sum rules:
$$\eta_x + \eta_y = 1, \qquad \chi_x + \chi_y = 0 \implies \chi \equiv \chi_x = -\chi_y. \tag{7}$$

#### Exact separable relativistic accelerating 6D Hamiltonian
Using $z$ as independent variable and canonical pairs $(q_1, p_1) = (x, p_x)$, $(q_2, p_2) = (y, p_y)$, $(q_3, p_3) = (\varphi/k_0, -\gamma)$ ($p_{x,y} = \gamma\beta_{x,y}$), the relativistic synchronous Hamiltonian splits separably into drift and kick parts:
$$\mathcal{H}_z = \underbrace{-\sqrt{\gamma^2 - 1 - p_x^2 - p_y^2} + \frac{k_z(z)}{k_0}\gamma}_{\mathcal{H}_{\mathrm{drift}}(p_x,p_y,\gamma; z)} + \underbrace{\frac{e E_0}{m_e c^2 k_0}\,\mathrm{Im}\!\left[f(\Gamma(z)x,\Gamma(z)y)\,e^{i\varphi}\right]}_{\mathcal{H}_{\mathrm{kick}}(x,y,\varphi; z)}. \tag{8}$$
Hamilton's equations yield $x' = p_x/p_z$, $y' = p_y/p_z$, $\varphi' = k_0(\gamma/p_z - 1/\beta_r)$, $p_x' = -\frac{e E_0 \Gamma}{m_e c^2 k_0}\mathrm{Im}[\partial_{\tilde{x}} f\,e^{i\varphi}]$, $p_y' = -\frac{e E_0 \Gamma}{m_e c^2 k_0}\mathrm{Im}[\partial_{\tilde{y}} f\,e^{i\varphi}]$, $\gamma' = +\frac{e E_0}{m_e c^2}\mathrm{Re}[f\,e^{i\varphi}]$. Because $\mathcal{H}_{\mathrm{drift}}$ depends solely on momenta and $\mathcal{H}_{\mathrm{kick}}$ solely on coordinates, every 4th-order Yoshida composition step is exactly symplectic ($\det(D\Phi) = 1$, $J^T\Omega J = \Omega$) for arbitrary modified-Helmholtz fields $f(\tilde{x},\tilde{y})$ (both separable models and full 3D-FDTD multipole expansions).

---

### 2. Proof of Theorem 1 (Complex-Harmonic Asymmetric Floquet Stability & DC Vertical Stabilization)

Expanding Eq. (4) to quadratic order using Eqs. (6)–(7) at an $x$-symmetric vertical amplitude extremum ($\tilde{\alpha}_x = \tilde{\alpha}_{y,R} = \tilde{\alpha}_{xy} = 0$) yields the linearized Hill equations $u'' + K_u(\varphi_s) u = 0$ ($u \in \{\tilde{x},\tilde{y},\tilde{\phi}\}$):
$$K_s(\varphi_s) = -K_0\sin\varphi_s, \quad K_x(\varphi_s) = K_0(\eta_x\sin\varphi_s + \chi\cos\varphi_s), \quad K_y(\varphi_s) = K_0((1-\eta_x)\sin\varphi_s - \chi\cos\varphi_s), \tag{9}$$
satisfying $K_x + K_y + K_s \equiv 0$ identically for all $\varphi_s$. In a symmetric two-state APF lattice alternating $\varphi_s = \pm\varphi_0$ over half-cell lengths $L$ separated by drifts $L_d = f_d L$, define $\theta_0 \equiv \sqrt{K_0\sin\varphi_0}\,L$ and the dimensionless DC quadrupolar bias
$$b \equiv \chi\cot\varphi_0 = \frac{\mathrm{Im}(\partial_x^2 e_1/e_1)}{\Gamma^2}\cot\varphi_0. \tag{10}$$
In scaled coordinate $\hat{z} = z/L$, the piecewise-constant focusing parameters across the two half-cells are
$$k_s^{(\pm)} = \mp\theta_0^2, \qquad k_x^{(\pm)} = (\pm\eta_x + b)\theta_0^2, \qquad k_y^{(\pm)} = (\pm(1-\eta_x) - b)\theta_0^2. \tag{11}$$
Because $\cos(\pm\varphi_0) = \cos\varphi_0 > 0$, the $\chi$-term does not reverse sign under APF phase jumps. Physically, the synchronous wave phase is $\Psi(x,y,z,t) = \omega t - k_z z + \arg e_1(x,y)$, giving local wavevector $k_{\mathrm{loc},y} = -\partial_y\Psi = -\tilde{\alpha}_{y,I}\Gamma - \chi_y\Gamma^2 y$; when $\chi = -\chi_y < 0$ ($\chi_y > 0$), $k_{\mathrm{loc},y}$ points inward toward $y = 0$ on both sides, so photon absorption during acceleration transfers inward vertical momentum on both half-cells.

For a single plane with $k_\pm = (\pm\eta + b)\theta_0^2$ separated by drifts $f_d$, the one-period transfer matrix $M = M_d(f_d) M_{\mathrm{seg}}(k_-) M_d(f_d) M_{\mathrm{seg}}(k_+)$ is stable iff $|\tau| < 1$ ($\tau \equiv \frac{1}{2}\mathrm{Tr}(M)$). At $b = 0$ ($\theta = \sqrt{|\eta|}\theta_0$),
$$\tau(\theta; f_d) = \cos\theta\cosh\theta + f_d\theta(\cos\theta\sinh\theta - \sin\theta\cosh\theta) - \frac{1}{2}f_d^2\theta^2\sin\theta\sinh\theta, \tag{12}$$
whose first stop-band edge $\tau(\theta_{\max}; f_d) = -1$ occurs at $\theta_{\max}(0) = 1.875104$, $\theta_{\max}(0.02) = 1.838820$, $\theta_{\max}(0.05) = 1.788548$, $\theta_{\max}(0.10) = 1.714034$, $\theta_{\max}(0.20) = 1.591194$. Expanding $\tau(k_+, k_-; f_d) - 1$ to leading order in $\kappa = \eta\theta_0^2$ and $\delta = b\theta_0^2$: the linear term in $k_+ + k_- = 2\delta$ is $-2(1+f_d)\delta$, and the $\kappa^2$ term at $\delta = 0$ from Eq. (12) is $-\frac{(1+f_d)(1+3f_d)}{6}\kappa^2$. Canceling $(1+f_d)$ proves the exact small-$\theta_0$ defocusing threshold:
$$b_{\mathrm{defoc}}(\eta, \theta_0, f_d) = -\frac{\eta^2\theta_0^2}{12}(1 + 3f_d) + \mathcal{O}(\theta_0^6). \tag{13}$$
Because $x$ receives $+b$ while $y$ receives $-b$, simultaneous 3D stability requires $\chi \in (\chi_{\min}^-, \chi_{\max}^+)$ with
$$\chi_{\max}^+ = |b_{\mathrm{defoc}}(\eta_y, \theta_0, f_d)|\,\tan\varphi_0 \approx \frac{\eta_y^2\theta_0^2(1+3f_d)\tan\varphi_0}{12}, \tag{14}$$
$$\chi_{\min}^- = -\min\!\left(|b_{\mathrm{defoc}}(\eta_x, \theta_0, f_d)|,\; b_{\mathrm{foc}}(\eta_y, \theta_0, f_d)\right)\tan\varphi_0 \approx -\frac{\eta_x^2\theta_0^2(1+3f_d)\tan\varphi_0}{12}. \tag{15}$$
Whenever $\eta_x > |\eta_y|$, the stability window is asymmetric by $(\eta_x/\eta_y)^2$ ($324.7\times$ at $\eta_y=-0.058$, $178.0\times$ at $\eta_y=-0.080$, $70.9\times$ at $\eta_y=-0.133$, $54.2\times$ at $\eta_y=-0.155$, and $\infty$ at $\eta_y = 0$). At $\eta_y = 0$ with $\chi \in (\chi_{\min}^-, 0)$, $k_y^{(\pm)} = +|b|\theta_0^2 > 0$ gives constant-sign DC vertical focusing with phase advance $\mu_y = 2\sqrt{|b|}\,\theta_0$ per cell while $x$ and $s$ remain APF-stable. $\square$

---

### 3. Proof of Theorem 2A (Propagating-Wave Vertical Closed-Orbit & Reflectivity Bound — Strictly $\eta_y < 0$)

Consider a 1D propagating standing-wave model along the **vertical** axis $y$ with $\eta_y < 0$ ($k_y = \Gamma\sqrt{|\eta_y|} > 0$), driven from above ($+y$) against a vertical substrate reflector of amplitude reflectivity $r = |r|e^{i\phi_r}$. Under $e^{+i\omega t}$, a downward wave plus its reflected wave near the vertical amplitude antinode $y = 0$ is $e_1(0,y) \propto (e^{+i k_y y} + |r|e^{-i k_y y})/(1+|r|)$. Its normalized first derivative at $y = 0$ is purely imaginary and positive:
$$\tilde{\alpha}_y \equiv \frac{\partial_{\tilde{y}} f}{f}\Big|_0 = +i\sqrt{|\eta_y|}\,\frac{1-|r|}{1+|r|} \implies \tilde{\alpha}_{y,R} = 0, \qquad \tilde{\alpha}_{y,I} = +\sqrt{|\eta_y|}\,\frac{1-|r|}{1+|r|} \in \left[0, \sqrt{|\eta_y|}\right]. \tag{16}$$
By Eq. (2), the on-axis force is $F_y(0,0,\varphi_s) = -\frac{e E_0\Gamma}{k_z}\tilde{\alpha}_{y,I}\cos\varphi_s < 0$ (a downward, non-alternating radiation-pressure kick). Since $\eta_y < 0$, the vertically focusing half-cell is $\varphi_s = -\varphi_0$ and the vertically defocusing half-cell is $\varphi_s = +\varphi_0$, yielding in scaled coordinate $\hat{z} = z/L$ ($\theta_y \equiv \sqrt{|\eta_y|}\theta_0$):
$$\frac{d^2\tilde{y}}{d\hat{z}^2} \pm \theta_y^2\tilde{y} = -g_{\mathrm{DC}}, \qquad g_{\mathrm{DC}} = \tilde{\alpha}_{y,I}\,\theta_0^2\cot\varphi_0 = \theta_0^2\cot\varphi_0\sqrt{|\eta_y|}\,\frac{1-|r|}{1+|r|}, \tag{17}$$
with $d^2\tilde{y}/d\hat{z}^2 = 0$ inside the phase-jump drifts of length $f_d$.

By reflection symmetry about the center of the focusing segment ($\hat{z} = 0$, $\tilde{y}'_+(0) = 0$) and the center of the defocusing segment ($\zeta = \hat{z} - 1 - f_d = 0$, $\tilde{y}'_-(0) = 0$), the exact periodic closed orbit ($w = -\tilde{y}$) is
$$w_+(\hat{z}) = \frac{g_{\mathrm{DC}}}{\theta_y^2} + A\cos(\theta_y\hat{z}) \quad (|\hat{z}| \le \tfrac{1}{2}), \qquad w_-(\zeta) = -\frac{g_{\mathrm{DC}}}{\theta_y^2} + B\cosh(\theta_y\zeta) \quad (|\zeta| \le \tfrac{1}{2}). \tag{18}$$
Matching across the drift $f_d$ with $u_h \equiv \theta_y/2$ gives $A\sin u_h = B\sinh u_h$ and $B\cosh u_h - A(\cos u_h - f_d\theta_y\sin u_h) = 2g_{\mathrm{DC}}/\theta_y^2$, yielding $A = \frac{2g_{\mathrm{DC}}}{\theta_y^2}\frac{\sinh u_h}{\Delta(\theta_y; f_d)}$, where
$$\Delta(\theta_y; f_d) \equiv \sin u_h\cosh u_h - \cos u_h\sinh u_h + f_d\theta_y\sin u_h\sinh u_h = \frac{\theta_y^3}{12}(1+3f_d) + \mathcal{O}(\theta_y^5). \tag{19}$$
The closed-orbit excursion peaks at $\hat{z} = 0$:
$$y_{\mathrm{co,max}}(\theta_y; f_d) = \frac{g_{\mathrm{DC}}}{\theta_y^2}\!\left(1 + \frac{2\sinh(\theta_y/2)}{\Delta(\theta_y; f_d)}\right) = \frac{12\,g_{\mathrm{DC}}}{\theta_y^4(1+3f_d)}\,\mathcal{F}_{\mathrm{co}}(\theta_y; f_d), \tag{20}$$
with exact Floquet enhancement factor $\mathcal{F}_{\mathrm{co}}(\theta_y; f_d) \equiv \frac{\theta_y^2(1+3f_d)}{12}\!\left(1 + \frac{2\sinh(\theta_y/2)}{\Delta(\theta_y; f_d)}\right) \to 1$ as $\theta_y \to 0$. Requiring $y_{\mathrm{co,max}} \le f_{\mathrm{co}}\tilde{a}_y$ yields $\frac{1-|r|}{1+|r|} \le \Xi$, inverting to
$$|r| \ge |r|_{\min} = \frac{1-\Xi}{1+\Xi}, \qquad R_{\min} = \left(\frac{1-\Xi}{1+\Xi}\right)^2, \qquad \Xi \equiv \frac{f_{\mathrm{co}}\,\tilde{a}_y\,|\eta_y|^{3/2}\,\theta_0^2\,(1+3f_d)\tan\varphi_0}{12\,\mathcal{F}_{\mathrm{co}}(\theta_y; f_d)}. \tag{21}$$
**Strict scope:** Eq. (16) requires propagating solutions $e^{\pm i k_y y}$, which exist **only** when $\eta_y < 0$. It cannot be transferred by axis exchange to the lateral coordinate $x$ of a dual-pillar channel where $\eta_x \approx +1 > 0$. In finite-height 3D top-pumped dual pillars, open-top pillar-end diffraction contributes an additional vertical phase slope $\Delta\tilde{\alpha}_{y,I}^{\mathrm{3D}} \approx -0.022$, so Eq. (20) holds directly in terms of the total 3D-Maxwell dipole $\tilde{\alpha}_{y,I}$, whereas Eq. (21) is strictly the 1D standing-wave benchmark. $\square$

---

### 4. Proof of Theorem 2B (Evanescent-Channel Two-Wall Dipole, Relative Phase & 2-Port Lateral-DBR Scattering for $\eta_x > 0$)

#### 4.1 Exact Evanescent Two-Wall Dipole Identity and Simultaneous $(\tilde{\alpha}_{x,R}, \tilde{\alpha}_{x,I})$ Closed Orbit
Along the lateral axis $\tilde{x} \in [-\tilde{a}_x, +\tilde{a}_x]$ of a dual-pillar channel, $\eta_x = \kappa_x^2 > 0$ ($\chi_x = 0$), so the synchronous harmonic obeys the evanescent equation $(\partial_{\tilde{x}}^2 - \kappa_x^2)f(\tilde{x}) = 0$. Given general complex channel-wall amplitudes $f(-\tilde{a}_x) = A_L$ and $f(+\tilde{a}_x) = A_R$ with complex ratio $\rho \equiv A_R/A_L = |\rho|e^{i\Delta\phi}$ ($\rho \neq -1$), the unique solution is
$$f(\tilde{x}) = \frac{A_L + A_R}{2}\frac{\cosh(\kappa_x\tilde{x})}{\cosh(\kappa_x\tilde{a}_x)} + \frac{A_R - A_L}{2}\frac{\sinh(\kappa_x\tilde{x})}{\sinh(\kappa_x\tilde{a}_x)}. \tag{22}$$
Differentiating at $\tilde{x} = 0$ yields the exact evanescent two-wall dipole formula:
$$\tilde{\alpha}_x(0) \equiv \frac{f'(0)}{f(0)} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{\rho - 1}{\rho + 1}, \tag{23}$$
whose real (amplitude-asymmetry) and imaginary (relative-phase) parts are
$$\tilde{\alpha}_{x,R} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{|\rho|^2 - 1}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1}, \qquad \tilde{\alpha}_{x,I} = \kappa_x\coth(\kappa_x\tilde{a}_x)\,\frac{2|\rho|\sin\Delta\phi}{|\rho|^2 + 2|\rho|\cos\Delta\phi + 1}. \tag{24}$$
This immediately explains why $|\tilde{\alpha}_{x,I}| > 1$ occurs in a single-sided laterally illuminated dual-pillar channel without a reflector ($N_{\mathrm{DBR}} = 0$): first, $\coth(\kappa_x\tilde{a}_x) > 1$ (e.g., $\coth(1.0836) = 1.2586$ at $w_x = 225\text{ nm}, \beta = 0.3202, \lambda = 1.93\,\mu\text{m}$); second, the one-way propagation phase lag across the two silicon pillar rows yields $\Delta\phi \approx -94.0^\circ$ ($\cos\Delta\phi < 0$, $|\rho| = 0.836$), reducing the denominator $|\rho|^2 + 2|\rho|\cos\Delta\phi + 1$ and producing $\tilde{\alpha}_{x,I}^{(0)} = -1.6681$ (2D-slice FDTD) / $-1.7986$ (3D bulk-Si FDTD).

In contrast to Eq. (16), an evanescent channel generically carries **both** $\tilde{\alpha}_{x,R} \neq 0$ and $\tilde{\alpha}_{x,I} \neq 0$. Expanding Eq. (2) to linear order for $\eta_x > 0$ (focusing half-cell $\varphi_s = +\varphi_0$, defocusing half-cell $\varphi_s = -\varphi_0$) gives the driven Hill equation in scaled coordinate $\hat{z} = z/L$ ($\theta_x = \sqrt{\eta_x}\theta_0$):
$$\frac{d^2\tilde{x}}{d\hat{z}^2} + \theta_x^2\tilde{x} = -\tilde{\alpha}_{x,R}\theta_0^2 - g_{\mathrm{DC}} \quad (\text{focusing}), \qquad \frac{d^2\tilde{x}}{d\hat{z}^2} - \theta_x^2\tilde{x} = +\tilde{\alpha}_{x,R}\theta_0^2 - g_{\mathrm{DC}} \quad (\text{defocusing}), \tag{25}$$
with $g_{\mathrm{DC}} = \tilde{\alpha}_{x,I}\theta_0^2\cot\varphi_0$ and $\tilde{x}'' = 0$ inside the phase-jump drifts of length $f_d$. Setting $\tilde{x}(\hat{z}) = -\tilde{\alpha}_{x,R}/\eta_x + \delta\tilde{x}(\hat{z})$ cancels $\mp\tilde{\alpha}_{x,R}\theta_0^2$ **identically** in both half-cells and leaves every drift equation unchanged (since the constant offset has zero derivative). Applying Eq. (20) to $\delta\tilde{x}$ gives the exact periodic closed-orbit displacement at the focusing-segment center $\hat{z} = 0$ (which is the global excursion peak whenever $\tilde{\alpha}_{x,R}\tilde{\alpha}_{x,I} \ge 0$, in particular for balanced walls $\tilde{\alpha}_{x,R} = 0$):
$$\tilde{x}_{\mathrm{co}}(0) = -\frac{\tilde{\alpha}_{x,R}}{\eta_x} - \frac{g_{\mathrm{DC}}}{\theta_x^2}\!\left(1 + \frac{2\sinh(\theta_x/2)}{\Delta(\theta_x; f_d)}\right) = -\frac{\tilde{\alpha}_{x,R}}{\eta_x} - \frac{12\,\tilde{\alpha}_{x,I}\cot\varphi_0}{\eta_x^2\theta_0^2(1+3f_d)}\,\mathcal{F}_{\mathrm{co}}(\theta_x; f_d). \tag{26}$$
For balanced dual-sided lateral illumination ($|\rho| = 1$) with relative phase $\Delta\phi$, Eq. (24) gives $\tilde{\alpha}_{x,R} = 0$ and $\tilde{\alpha}_{x,I} = \kappa_x\coth(\kappa_x\tilde{a}_x)\tan(\Delta\phi/2)$, so requiring $|\tilde{x}_{\mathrm{co}}(0)| \le f_{\mathrm{co}}\tilde{a}_x$ yields the exact dual-sided lateral phase tolerance
$$|\tilde{\alpha}_{x,I}| \le \tilde{\alpha}_{x,I,\max} \equiv \frac{f_{\mathrm{co}}\,\tilde{a}_x\,\eta_x^2\,\theta_0^2\,(1+3f_d)\tan\varphi_0}{12\,\mathcal{F}_{\mathrm{co}}(\theta_x; f_d)}, \qquad |\Delta\phi|_{\max} = 2\arctan\!\left(\frac{\tilde{\alpha}_{x,I,\max}}{\kappa_x\coth(\kappa_x\tilde{a}_x)}\right). \tag{27}$$

#### 4.2 Exact Lossless Symmetric 2-Port Lateral-DBR Scattering Law & Derived Reflectivity Bounds
Now consider a mirror-symmetric ($x\to -x, z\to\Lambda - z$), lossless, periodic dual-pillar grating below the first diffracted-order cutoff ($\Lambda = \beta\lambda < \lambda$, so only the $m = 0$ far-field plane wave propagates in vacuum outside the pillars, while all $m \neq 0$ harmonics are evanescent), backed on the $+x$ side at separation $d_{\mathrm{gap}} \gtrsim 2/\Gamma$ (where $m\neq 0$ evanescent near-field reflections from the DBR are negligible; in the deep near-field $d_{\mathrm{gap}} \lesssim 1/\Gamma$, evanescent reflections dress the effective 2-port parameters) by a $z$-invariant lateral DBR with $m = 0$ reflection coefficient $r_D = |r_D|e^{i\phi_D}$ referenced to $x = 0$ ($r_D = r_{\mathrm{Abeles}} e^{-2i k_0 x_{\mathrm{DBR}}}$). Let $a_+$ be the incident $m = 0$ plane wave from $-x$ and $a_-$ be the back-reflected $m = 0$ wave from $+x$ produced by the DBR. Decomposing into even ($a_e = \frac{a_+ + a_-}{2}$) and odd ($a_o = \frac{a_+ - a_-}{2}$) drives, $x\to -x$ symmetry forces the even channel harmonic $e_1^{(e)}(x)$ to have $\partial_x e_1^{(e)}(0) = 0$ and the odd channel harmonic $e_1^{(o)}(x)$ to have $e_1^{(o)}(0) = 0$, so
$$\tilde{\alpha}_x = \tilde{\alpha}_x^{(0)}\,\frac{a_o}{a_e} = \tilde{\alpha}_x^{(0)}\,\frac{a_+ - a_-}{a_+ + a_-}, \tag{28}$$
where $\tilde{\alpha}_x^{(0)}$ is the bare ($a_- = 0$, no DBR) single-sided dipole. Let the bare dual pillars have symmetric lossless $m=0$ scattering matrix $b_+ = t_p a_+ + r_p a_-$, $b_- = r_p a_+ + t_p a_-$ with unitary even/odd eigenvalues $S_e = r_p + t_p = e^{i\theta_e}$ and $S_o = r_p - t_p = e^{i\theta_o}$ ($|r_p|^2 + |t_p|^2 = 1$, $\arg(t_p/r_p) = \pm 90^\circ$, $\cos\Delta\theta \equiv \cos(\theta_e - \theta_o) = |r_p|^2 - |t_p|^2 = 1 - 2|t_p|^2$). Closing the right port with $a_- = r_D b_+$ yields $a_-/a_+ = r_D t_p/(1 - r_D r_p)$, and substituting into Eq. (28) proves the exact Möbius scattering law:
$$\tilde{\alpha}_x(r_D) = \tilde{\alpha}_x^{(0)}\,\frac{1 - r_D S_e}{1 - r_D S_o}. \tag{29}$$
Furthermore, because the dual pillars are lossless and $z$-mirror-symmetric ($e_1(x) = -\frac{1}{\Lambda}\int_0^\Lambda \tilde{E}_z(x,z)\cos(k_z z)\,dz$ is a real functional of $\tilde{E}_z$), time-reversal symmetry enforces $e_1^{(e)*}(0) = S_e^* e_1^{(e)}(0)$ and $\partial_{\tilde{x}} e_1^{(o)*}(0) = S_o^* \partial_{\tilde{x}} e_1^{(o)}(0)$, which locks the phase of the bare dipole to the even–odd phase splitting:
$$\tilde{\alpha}_x^{(0)} = \sigma\,|\tilde{\alpha}_x^{(0)}|\,e^{-i\Delta\theta/2} \qquad (\sigma \in \{+1,-1\},\; \Delta\theta = \theta_e - \theta_o). \tag{30}$$
Writing $\delta_e \equiv \phi_D + \theta_e$ and $\delta_o \equiv \phi_D + \theta_o$ (so $\delta_e - \delta_o = \Delta\theta$), rationalizing Eq. (29) gives
$$e^{-i\Delta\theta/2}(1 - |r_D|e^{i\delta_e})(1 - |r_D|e^{-i\delta_o}) = e^{-i\Delta\theta/2} + |r_D|^2 e^{+i\Delta\theta/2} - 2|r_D|\cos\!\left(\frac{\delta_e + \delta_o}{2}\right),$$
whose middle term is **purely real**. Separating real and imaginary parts yields the exact DBR dipole laws:
$$\tilde{\alpha}_{x,I}(r_D) = \tilde{\alpha}_{x,I}^{(0)}\,\frac{1 - |r_D|^2}{1 - 2|r_D|\cos(\phi_D + \theta_o) + |r_D|^2}, \tag{31}$$
$$\tilde{\alpha}_{x,R}(r_D) = \sigma\,|\tilde{\alpha}_x^{(0)}|\,\frac{(1 + |r_D|^2)\cos(\Delta\theta/2) - 2|r_D|\cos\!\left(\phi_D + \frac{\theta_e + \theta_o}{2}\right)}{1 - 2|r_D|\cos(\phi_D + \theta_o) + |r_D|^2}. \tag{32}$$
Three exact consequences follow immediately for evanescent single-sided lateral-DBR chips:
1. **Phase-optimized reflectivity floor ($\delta_o = \pi$, anti-resonant for the odd eigenmode):** Maximizing the denominator of Eq. (31) to $(1 + |r_D|)^2$ yields $|\tilde{\alpha}_{x,I}|_{\min}(|r_D|) = |\tilde{\alpha}_{x,I}^{(0)}|\frac{1-|r_D|}{1+|r_D|}$, giving the necessary lower bound from the DC-kick constraint $|\tilde{\alpha}_{x,I}| \le \tilde{\alpha}_{x,I,\max}$ alone:
   $$R_{D,\min}^{\mathrm{opt}} = \left(\frac{1 - \Xi_{\mathrm{ev}}}{1 + \Xi_{\mathrm{ev}}}\right)^2, \qquad \Xi_{\mathrm{ev}} \equiv \frac{\tilde{\alpha}_{x,I,\max}}{|\tilde{\alpha}_{x,I}^{(0)}|}. \tag{33}$$
   At the Shiloh/Yousefi parameters ($|\tilde{\alpha}_{x,I}^{(0)}| = 1.6681$, $\tilde{\alpha}_{x,I,\max} = 0.2178$ wall / $0.1089$ at $50\%$), Eq. (33) gives $R_{D,\min}^{\mathrm{opt}}(\text{wall}) = 59.14\%$ and $R_{D,\min}^{\mathrm{opt}}(50\%) = 76.99\%$ — strictly tighter than the withdrawn propagating-wave figures (`42.11% / 65.22%`). Note that at $\delta_o = \pi$, Eq. (32) yields $\tilde{\alpha}_{x,R} \equiv \tilde{\alpha}_{x,R}^{(0)}$ (leaving a constant equilibrium offset $-\tilde{\alpha}_{x,R}^{(0)}/\eta_x$ unless compensated); tuning instead near $\delta_e = 0$ suppresses $\tilde{\alpha}_{x,R}$ simultaneously as shown next.
2. **Amplitude-balanced symmetric tuning ($\delta_e = 0$, resonant for the even eigenmode so $\tilde{\alpha}_{x,R} \to 0$ as $|r_D|\to 1$):** At $\delta_e = 0$, $\cos\delta_o = \cos\Delta\theta = 1 - 2|t_p|^2$, so Eq. (32) collapses to $\tilde{\alpha}_{x,R} = \tilde{\alpha}_{x,R}^{(0)}\frac{(1-|r_D|)^2}{(1-|r_D|)^2 + 4|r_D||t_p|^2} \to 0$ while Eq. (31) gives
   $$|\tilde{\alpha}_{x,I}|\Big|_{\delta_e=0} = |\tilde{\alpha}_{x,I}^{(0)}|\,\frac{1 - |r_D|^2}{(1 - |r_D|)^2 + 4|r_D||t_p|^2} \le \tilde{\alpha}_{x,I,\max}, \tag{34}$$
   yielding $R_{D,\min}^{\mathrm{bal}}(\text{wall}) = 60.12\%$ and $R_{D,\min}^{\mathrm{bal}}(50\%) = 77.62\%$ at $|t_p|^2 = 0.9686$.
3. **Odd-mode Fabry–Pérot pole ($\delta_o \to 0$):** As $\phi_D + \theta_o \to 0 \pmod{2\pi}$, the denominator $(1-|r_D|)^2 \to 0$ as $|r_D|\to 1$, driving $|\tilde{\alpha}_{x,R}| \to \infty$ (an antisymmetric channel null $\rho \to -1$) and crashing the beam into the wall via $-\tilde{\alpha}_{x,R}/\eta_x$ in Eq. (26) **even at $R_D = 99.76\%$**. Thus high $R_D$ is necessary (Eqs. 33–34) but not sufficient without controlling the pillar-to-DBR gap phase $\phi_D$. $\square$

---

### 5. Proof of Theorem 3 (Cubic-Coupling $V_3$ Pitchfork Bifurcation & Zero-DC-Coupling Duality)

Expanding Eq. (4) to third order at $\tilde{\alpha}_x = \tilde{\alpha}_y = 0$ gives
$$\frac{\tilde{V}_3}{K_0} = \underbrace{\frac{1}{2}\cos\varphi_s\!\left(\eta_x\tilde{x}^2\tilde{\phi} + \eta_y\tilde{y}^2\tilde{\phi} - \frac{1}{3}\tilde{\phi}^3\right)}_{\text{phase-even (DC, non-alternating)}} + \underbrace{\frac{1}{2}\chi\sin\varphi_s\left(\tilde{y}^2 - \tilde{x}^2\right)\tilde{\phi}}_{\text{phase-odd (AC, zero cell average)}}. \tag{35}$$
Averaging the 6D Hamiltonian (3) over one symmetric APF cell ($f_d = 0$, scaled by $L^2$) replaces the alternating quadratic terms by their Floquet confining potential $\frac{1}{2}(\omega_x^2\tilde{x}^2 + \omega_y^2\tilde{y}^2 + \omega_s^2\tilde{\phi}^2)$ ($\omega_u = \mu_u/2$), eliminates the phase-odd $\chi$-cubic term identically, and retains the phase-even cubic potential with $c \equiv \theta_0^2\cot\varphi_0$:
$$U_{\mathrm{eff}}(\tilde{x},\tilde{y},\tilde{\phi}) = \frac{1}{2}\!\left(\omega_x^2\tilde{x}^2 + \omega_y^2\tilde{y}^2 + \omega_s^2\tilde{\phi}^2\right) + \frac{c}{2}\!\left(\eta_x\tilde{x}^2\tilde{\phi} + \eta_y\tilde{y}^2\tilde{\phi} - \frac{1}{3}\tilde{\phi}^3\right). \tag{36}$$
Setting $\nabla U_{\mathrm{eff}} = 0$ yields:
1. **Longitudinal Saddle $S$ ($\tilde{x}=\tilde{y}=0$):** $\tilde{\phi}_S = \frac{2\omega_s^2}{c}$, $U_S = \frac{2\omega_s^6}{3c^2} \approx \frac{\theta_0^8\tan^2\varphi_0}{2592}$. Holding peak in-plane stability $\theta_x = \sqrt{1+|\eta_y|}\theta_0 = \theta_*$ fixed collapses $U_S \propto (1+|\eta_y|)^{-4}$.
2. **Vertical-Longitudinal Saddle $Y$ ($\tilde{x}=0, \tilde{y}\neq 0$) for $\eta_y = -|\eta_y| < 0$:** $\tilde{\phi}_Y = \frac{\omega_y^2}{|\eta_y|c} = r\tilde{\phi}_S$ with $r \equiv \frac{\omega_y^2}{2|\eta_y|\omega_s^2}$, and $|\eta_y|\tilde{y}_Y^2 = r(1-r)\tilde{\phi}_S^2$. Thus a real escape saddle $Y$ exists iff $r < 1$ ($|\eta_y| \lesssim 2$) with exact barrier ratio
   $$\frac{U_Y}{U_S} = r^2(3 - 2r) < 1 \quad (0 < r < 1), \tag{37}$$
   merging with $S$ in a supercritical pitchfork bifurcation at $r = 1$.
3. **Zero-DC-Cubic-Coupling Duality ($\eta_y \to 0, \chi < 0$):** Minimizing $|\eta_y|$ eliminates both the $(1+|\eta_y|)^{-4}$ longitudinal collapse and the DC cubic escape saddle $Y$, while $\chi < 0$ supplies first-order DC vertical focusing $\omega_y^2 = |b|\theta_0^2$ whose cubic term averages identically to zero. $\square$

---

### 6. 3D Vector Maxwell Yee FDTD Formulation, Convergence Methodology & Supported Realizations

#### 6.1 3D Vector Yee FDTD Method, Analytic Subpixeling & Continuous Sub-Grid Peak Extraction
We solve the 3D time-dependent vector curl equations $\partial_t\mathbf{H} = -\nabla\times\mathbf{E}$, $\varepsilon(x,y,z)\partial_t\mathbf{E} = \nabla\times\mathbf{H} - \mathbf{J}$ (normalized units $c = \varepsilon_0 = \mu_0 = 1$) on a 3D staggered Yee grid over one periodic unit cell $z \in [0, \Lambda)$ ($\Lambda = \beta\lambda$, periodic in $z$), terminated by 10-cell dielectric-matched uniaxial convolutional PMLs (CPML) in $x$ and $y$, with Perfect Magnetic Conductor (PMC) mirror-symmetry planes where satisfied by geometry and drive ($x = 0$ for symmetric dual-sided lateral or top-pumped dual pillars; $y = 0$ for top/bottom mirror-symmetric structures such as Architecture 1A).

To eliminate the grid-aliasing and sign-jitter artifacts identified in Revision Round 2 (Request 2), two numerical upgrades were implemented in `verify.py`:
1. **Analytic $y$- and $z$-overlap permittivity averaging (`make_eps_3d`):** Every planar interface (DBR layers, $\mathrm{SiO}_2$ membranes, hard-mask caps, substrates, and 3-layer step heights) uses analytical cell-interval overlap along $y$, and every elliptical pillar cross-section uses analytical periodic chord overlap along $z$ (with 10-point quadrature along $x$, plus 6-point vertical quadrature inside smoothly bowed cells). This eliminates discrete interface snapping as $\Delta$ varies across $\Delta = 24.8, 20.0, 15.1, 12.4\text{ nm}$.
2. **Continuous sub-grid peak finding $y^*$ (`extract_continuous_metrics`):** Instead of snapping the multipole expansion origin to the nearest integer Yee node `iy` (which introduced random $\pm\Delta/2$ position jumps and $\pm 0.005$ jumps in $\alpha_{y,I}$), we locate the continuous vertical amplitude extremum $y^*$ via a 5-point quartic fit to $|e_1(0, y)|^2$ followed by 2 Newton refinements on the modified-Helmholtz multipole fit until $|\tilde{\alpha}_{y,R}(y^*)| < 10^{-6}$. The synchronous channel field $e_1(x,y)$ is projected onto a modified-Helmholtz multipole basis satisfying $(\partial_{\tilde{x}}^2 + \partial_{\tilde{y}}^2 - 1)f = 0$ to $<10^{-13}$ while fitting raw 3D FDTD channel fields to `mp_rms` $= 2.0\text{–}4.8\times 10^{-4}$ at $\Delta = 12.4\text{ nm}$.

Four solver validations run live in `verify.py` Section 4A:
- **Fresnel slab ($220\text{ nm}$ Si, $n=3.67, \lambda=2.0\,\mu\text{m}$):** $|r| = 0.69460$ vs. exact $0.69488$ (complex reflection error `2.71e-03`, energy conservation $R + T = 1.000039$).
- **PMC symmetry (full-$x$ vs. half-$x$):** max relative difference `1.22e-16`.
- **Direct discrete 3D curl residuals** in the 3D dual-pillar unit cell: Faraday `4.03e-05`, Ampere$_z$ `3.20e-05`.
- **Niedermayer et al. *PRL* 125 (2020) Fig. 3 CST 3D benchmark:** free $h = 220\text{ nm}, w_x = 200\text{ nm}, \beta = 0.31$ dual Si pillars yield $\mathrm{Im}(k_x) = 11.14\,\mu\text{m}^{-1}$, $\mathrm{Re}(k_y) = 5.60\,\mu\text{m}^{-1}$ (published CST: $\sim 11.1, \sim 5.6\,\mu\text{m}^{-1}$).

#### 6.2 Live 4-Grid Convergence Summary ($\Delta = 24.8 \to 20.0 \to 15.1 \to 12.4\text{ nm}$)
Every headline architecture is refined live across four grids (`nz = 25, 31, 41, 50` at $\Lambda = 0.31 \times 2.0\,\mu\text{m} = 620\text{ nm}$). In all four cases, the 4th-order finite-difference modified-Helmholtz PDE residual $h_{\mathrm{res}}$ decays monotonically at $\mathcal{O}(\Delta^2)$ from `1.1–1.2e-2` ($24.8\text{ nm}$) to `7.3–7.7e-3` ($20.0\text{ nm}$) to `4.1–4.4e-3` ($15.1\text{ nm}$) to `2.8–2.9e-3` ($12.4\text{ nm}$), $\alpha_{y,I}$ maintains a single consistent sign on all 4 grids, and all settled headline parameters are quoted at $\Delta = 12.4\text{ nm}$ with conservative remaining grid uncertainty $\sigma_{\mathrm{grid}} = \max(|v_{12.4} - v_{15.1}|, |v_{15.1} - v_{20.0}|)$ plus Monte Carlo sampling standard error $\sigma_{\mathrm{MC}} = \sqrt{T(1-T)/N}$ ($N = 2{,}500$):

| Fabricable Supported Architecture (All Supports in $\varepsilon(x,y,z)$) | Illumination & Fabrication Route | Settled $\eta_y$ ($\pm\sigma_{\mathrm{grid}}$) | Settled $\chi_x$ ($\pm\sigma_{\mathrm{grid}}$) | Settled $\alpha_{y,I}$ ($\pm\sigma_{\mathrm{grid}}$) | Full3D 6D Acc. ($\times 10^{-5}$) | Full3D Acc. Transport ($\pm\sigma_{\mathrm{grid}} \pm \sigma_{\mathrm{MC}}$) | Fabrication Tolerance Check ($20.0\text{ nm}$ grid) |
|---|---|---:|---:|---:|---:|---:|---|
| **Arch 1A:** Straight `750 nm` Si pillars ($r_x=160, r_z=190\text{ nm}$) on symmetric top & bottom `800 nm` $\mathrm{SiO}_2$ posts + wafers | Dual-sided LATERAL; $\mathrm{SiO}_2$ wafer bonding (Peralta 2013 style), single etch | $-0.0796 \pm 0.0017$ | $-0.0222 \pm 0.0007$ | $0.0000 \pm 0.0000$ | $151.15 \pm 10.82$ ($103.9\times$ Hyp-1, $6.99\times$ Ell) | **`35.4% ± 0.3% ± 1.0%`** (Nied20; Sep `36.0% ± 0.2% ± 1.0%`) | `20 nm` post mismatch (`800` vs `820 nm`): $\alpha_{y,I}=+0.0006$, **`35.2% ± 1.0%`** |
| **Arch 1B:** Straight `700 nm` Si pillars ($r_x=160, r_z=190\text{ nm}$) on monolithic `50 nm` $\mathrm{SiO}_2$ membrane + `80 nm` $\mathrm{SiO}_2$ hard-mask cap | Dual-sided LATERAL; single-wafer backside-etched BOX membrane, 1 mask, zero bonding | $-0.0581 \pm 0.0013$ | $-0.0488 \pm 0.0010$ | $+0.0088 \pm 0.0002$ | $176.58 \pm 13.16$ ($121.4\times$ Hyp-1, $8.16\times$ Ell) | **`33.3% ± 0.4% ± 0.9%`** (Nied20; Sep `34.6% ± 0.3% ± 1.0%`) | Cap stripped ($t_{\mathrm{cap}}=0$, bare `50 nm` membrane): $\alpha_{y,I}=+0.0115$, **`27.9% ± 0.9%`** |
| **Arch 2:** 3-layer asym offset `(+23, 0, +27 nm)` `440 nm` Si pillars on bottom-only `800 nm` $\mathrm{SiO}_2$ posts + substrate | Dual-sided LATERAL; 100% planar multi-step lithography on SOI, zero bonding, zero backside etch | $-0.1341 \pm 0.0035$ | $-0.0337 \pm 0.0029$ | $+0.0028 \pm 0.0032$ | $80.09 \pm 5.80$ ($55.1\times$ Hyp-1, $3.70\times$ Ell) | **`26.0% ± 0.6% ± 0.9%`** (Nied20; Sep `23.6% ± 5.6% ± 0.8%`) | Round-1 symmetric `(+25,0,+25 nm)` at $15.1\text{ nm}$: $\alpha_{y,I}=-0.0050$, `14.2% ± 0.7%` |
| **Arch 3:** Top-pumped 3-pair $\mathrm{Si}/\mathrm{SiO}_2$ DBR + retuned C-bow `600 nm` ($\delta z=+15\text{ nm}, y_v=352\text{ nm}$) | Single-beam TOP on monolithic DBR wafer | $-0.1547 \pm 0.0007$ | $-0.0348 \pm 0.0028$ | $+0.0009 \pm 0.0009$ | $59.54 \pm 5.00$ ($40.9\times$ Hyp-1, $2.75\times$ Ell) | **`38.3% ± 0.9% ± 1.0%`** (Nied21; Sep `39.2% ± 0.3% ± 1.0%`) | `+1 nm` shift ($y_v=353\text{ nm}$): $\alpha_{y,I}=-0.0006$, `36.0% ± 1.0%` (tight $\pm 2\text{–}3\text{ nm}$ tol.) |

*Physical engineering trade-offs exposed by the converged 3D solutions:*
- **Why symmetric posts (Arch 1A) and thin membrane+cap (Arch 1B) replace unsupported `700 nm` pillars:** As confirmed by the live negative control (`L4_700_bot_posts`), placing straight `700 nm` pillars on one-sided $800\text{ nm}$ bottom $\mathrm{SiO}_2$ posts + substrate introduces asymmetric downward radiation leakage into the lower wafer, driving $\alpha_{y,I} = -0.0980$ and collapsing transport to `0.0%`. Architecture 1A eliminates this leakage by wafer-bonding a matching upper $\mathrm{SiO}_2$ substrate/post layer (continuous top and bottom $\mathrm{SiO}_2$ wafers at $|y| \ge 1175\text{ nm}$ joined by $800\text{ nm}$ $\mathrm{SiO}_2$ posts to the $750\text{ nm}$ Si pillars, leaving an unobstructed vacuum channel with $265\text{ nm}$ vertical clearance to the pillar ends and $1065\text{ nm}$ to the wafers; exact mirror symmetry $\alpha_{y,I} = 0$, retaining `35.2%` even under $20\text{ nm}$ post asymmetry). Architecture 1B avoids wafer bonding altogether by locally backside-etching the handle Si beneath the $740\,\mu\text{m}$ channel to leave a continuous $50\text{ nm}$ $\mathrm{SiO}_2$ BOX membrane ($y \in [-400, -350]\text{ nm}$) supporting the $700\text{ nm}$ Si pillars ($y \in [-350, +350]\text{ nm}$) while leaving the $80\text{ nm}$ $\mathrm{SiO}_2$ etch hard-mask cap strictly atop the pillars ($y \in [+350, +430]\text{ nm}$, open channel above) to balance the vertical phase slope ($\alpha_{y,I} = +0.0088$, `33.3%` Full3D; even with the cap stripped, `27.9%` survives!). Crucially, the electron beam at $y^* = -16.8\text{ nm}$ ($\pm 110\text{ nm}$ aperture spanning $[-126.8, +93.2]\text{ nm}$) travels completely in vacuum with $223\text{ nm}$ vertical clearance above the membrane top surface ($y_{\mathrm{mem}} = -350\text{ nm}$) and never clips the membrane.
- **Why Architecture 2 uses asymmetric 3-layer offsets `(+23, 0, +27 nm)`:** On a bottom-only $800\text{ nm}$ SOI post stack (zero bonding, zero backside etch), Round 1's symmetric `(+25, 0, +25 nm)` offset left a residual negative substrate dipole $\alpha_{y,I} = -0.0050$ at $15.1\text{ nm}$ (`14.2%` Full3D). Adding a $2\text{ nm}$ top/bottom offset asymmetry `(+23, 0, +27 nm)` nudges the phase center to cancel the substrate radiation asymmetry ($\alpha_{y,I} = +0.0028 \pm 0.0032$), lifting converged Full3D transport to `26.0% ± 0.6% ± 0.9%`.
- **Why Architecture 3 requires tight vertex control:** Retuning the C-bow vertex from Round 1's $y_v = 357\text{ nm}$ (which drops to $\alpha_{y,I} = -0.0066$ and `15.3%` Full3D at $15.1\text{ nm}$, confirming the reviewer's check) to $y_v = 352\text{ nm}$ aligns the geometric phase minimum with the open-top 3D diffraction slope and raises settled Full3D transport to `38.3% ± 0.9% ± 1.0%`. However, $|\partial\alpha_{y,I}/\partial y_v| \approx 0.0013\text{ nm}^{-1}$ demands $\pm 2\text{–}3\text{ nm}$ C-bow vertex control, whereas Architecture 1A tolerates $\ge 20\text{ nm}$ post-height mismatch ($47\times$ lower dipole sensitivity) and Architecture 1B tolerates complete cap removal.
- **Primary-source illumination correction & bulk-Si monolithic benchmarks (Full3D only):** Primary-source inspection shows that **Yousefi et al. (2019)** and **Shiloh et al. (2021)** used single-sided lateral illumination with an etched in-plane lateral DBR ($h = 3.0\,\mu\text{m}$, $w_x = 225\text{ nm}$), whereas **Chlouba et al. (2023)** switched to **single-beam top illumination** ($h = 2.0\,\mu\text{m}$, $w_x = 225\text{ nm}$, elliptic $240\times 225\text{ nm}$ radii on bulk Si, no lateral DBR). Both are modeled directly in 3D FDTD and tracked strictly with full 3D fields (`0.0%` on monolithic bulk Si in the tight 3D channel: Shiloh `N_DBR=3` reduces $|\alpha_{x,I}|$ by $391\times$ from $-1.7986$ to $-0.0046$ while retaining bulk-Si upward diffraction $\alpha_{y,I} = -0.1356$; Chlouba TOP shows symmetric $\alpha_{x,I} = 0$ with a strong downward traveling-wave dipole $\alpha_{y,I} = +1.1501$). On **Broaddus 2024 DLA70** ($w_x = 420\text{ nm}, h = 2.7\,\mu\text{m}$ on bulk Si), focusing the existing cylindrical lateral laser from diverging ($+z_R$) to flat ($0$) to converging ($-z_R$) swings $\chi_x$ from $+0.02591 \to +0.02350 \to -0.00284$, while a $10^\circ$ downward tilt cuts bulk-Si upward diffraction $|\alpha_{y,I}|$ by $5.5\times$ ($-0.1015 \to -0.0183$) and restores `5.4% ± 0.5%` Full3D accelerated transport inside $420\times 420\text{ nm}$ (`0.0%` without tilt).

*Scope of proof vs. assumptions:* Theorems 1, 2A, 2B, and 3 and the symplectic tracking identities are exact consequences of Maxwell's equations (Eq. 1) and the synchronous Hamiltonians (Eqs. 3, 8) within the single-synchronous-harmonic, space-charge-free, monochromatic-laser approximation, using full 3D FDTD unit-cell fields (evaluated at nominal mid-section $\beta$ and scaled adiabatically with $\Gamma(z)$ along the chirped APF lattice). Real fabricated devices additionally encounter finite laser pulse duration ($\sim 220\text{ fs}$), silicon laser damage thresholds ($\sim 600\text{ MV/m}$), nonsynchronous spatial harmonics, APF phase-jump end-effects, wakefields/space charge at high bunch charge, and nanometer fabrication tolerances.

## Verification

The self-contained Python 3 verification script `/workspace/submission/PC-001962/verify.py` (standard library, `numpy`, and `scipy` only — **no `numba`**, **no network calls**, zero working-directory dependence; tested directly from `/tmp` under `python3 -I -W error` across default and `OPENBLAS_CORETYPE=Nehalem` kernels; total wall-clock runtime `97.2 s`, exit code `0`, zero warnings) executes all analytical theorems (Theorems 1, 2A, 2B, 3), live 2D-slice Maxwell FDTD verification of Theorem 2B's evanescent wall identity and 2-port lateral-DBR scattering law across 9 DBR/gap configurations, **39 live 3D vector Maxwell Yee FDTD simulations** (including the full 4-grid convergence study $\Delta = 24.8 \to 20.0 \to 15.1 \to 12.4\text{ nm}$ on all four fabricable supported architectures, fabrication tolerance checks, negative controls, and all published benchmarks), continuous sub-grid peak & modified-Helmholtz multipole fitting, Theorem 3 saddle-ridge and 6D acceptance volume comparisons (strictly separating postulated analytical reference fields from converged 3D-Maxwell supported structures), 6D variational symplecticity checks, and full accelerating 6D relativistic tracking across all four benchmarks.

Actual verbatim output of `cd /tmp && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -I -W error -u /workspace/submission/PC-001962/verify.py` (exit code `0`):

```text
==================================================================================================
SECTION 1: PUBLISHED BENCHMARK KINEMATICS, DIMENSIONS & STATED ILLUMINATIONS
==================================================================================================
  Niedermayer 2020 (PRL 125)     | wx=200nm h= 220nm | Dual-sided LATERAL       | beta=0.2499->0.4759, Gam0=12.170 um^-1, Gq=7.487 MT/m
  Niedermayer 2021 (PRAppl 16)   | wx=200nm h= 220nm | Single-beam TOP (SOI)    | beta=0.3101->0.4232, Gam0=9.631 um^-1, Gq=7.782 MT/m
  Shiloh 2021 / Yousefi 2019     | wx=225nm h=3000nm | Single-sided LATERAL+DBR | beta=0.3202->0.3202, Gam0=9.632 um^-1, Gq=3.737 MT/m
  Chlouba 2023 (Nature 622)      | wx=225nm h=2000nm | Single-beam TOP (no DBR) | beta=0.3202->0.3770, Gam0=9.632 um^-1, Gq=3.054 MT/m
  Broaddus 2024 DLA70 (PRL 132)  | wx=420nm h=2700nm | Dual-sided LATERAL       | beta=0.5397->0.5861, Gam0=4.950 um^-1, Gq=1.375 MT/m
  Broaddus 2024 DLA100 (PRL 132) | wx=400nm h=2700nm | Dual-sided LATERAL       | beta=0.5397->0.5861, Gam0=4.950 um^-1, Gq=1.964 MT/m

==================================================================================================
SECTION 2: THEOREM 1 — COMPLEX-HARMONIC ASYMMETRIC FLOQUET STABILITY
==================================================================================================
  fd=0.00: theta_max=1.875104 | small-th (1+3fd) check: ratio=0.99999998 (err=2.05e-08)
  fd=0.02: theta_max=1.838820 | small-th (1+3fd) check: ratio=0.99999998 (err=2.26e-08)
  fd=0.05: theta_max=1.788548 | small-th (1+3fd) check: ratio=0.99999997 (err=2.61e-08)
  fd=0.10: theta_max=1.714034 | small-th (1+3fd) check: ratio=0.99999997 (err=3.29e-08)
  fd=0.20: theta_max=1.591194 | small-th (1+3fd) check: ratio=0.99999995 (err=4.85e-08)

  Exact 3D asymmetric stability window chi in [chi_min-, chi_max+] (phi0=60 deg, fd=0):
    1D planar (eta_x=1.000, eta_y=0)          : [-0.25647, +0.00000], asym=inf
    Arch 1B: 50nm SiO2 mem+cap (eta_y=-0.058) : [-0.26646, +0.00082], asym=324.7x
    Arch 1A: Sym 800nm posts (eta_y=-0.080)   : [-0.26931, +0.00151], asym=178.0x
    Arch 2:  3-layer asym SOI (eta_y=-0.133)  : [-0.28265, +0.00399], asym=70.9x
    Arch 3:  Top 3p-DBR+C-bow (eta_y=-0.155)  : [-0.29347, +0.00542], asym=54.2x
    Hyperbolic SOI (eta_y=-0.500)             : [-0.38320, +0.04354], asym=8.8x
    Elliptic 4-wall (eta_x=0.500)             : [-0.06534, +0.06534], asym=1.0x

==================================================================================================
SECTION 3A: THEOREM 2A — PROPAGATING-WAVE VERTICAL BOUND (STRICTLY eta_y < 0, TOP-PUMPED ONLY)
==================================================================================================
  Top-pumped 600nm (y)          : |an-mat|=8.88e-16, F_co=1.0279 | R_min(wall)=94.93%, R_min(50%)=97.43%
  Top-pumped 600nm (y, fd=0.05) : |an-mat|=6.22e-15, F_co=1.0306 | R_min(wall)=94.21%, R_min(50%)=97.06%
  Top-pumped 220nm SOI (y)      : |an-mat|=0.00e+00, F_co=1.0652 | R_min(wall)=81.92%, R_min(50%)=90.51%
  Hyperbolic ref (eta_y=-1.0)   : |an-mat|=1.55e-15, F_co=1.1064 | R_min(wall)=62.50%, R_min(50%)=79.12%

  Exact Abeles 2x2 Multilayer Reflectivity:
    Vertical: Bare Si (2.00 um)             : |r|=0.55056, R= 30.31%
    Vertical: 1-pair SOI Bragg (2.00 um)    : |r|=0.90386, R= 81.70%
    Vertical: 2-pair Si/SiO2 DBR (2.00 um)  : |r|=0.98256, R= 96.54%
    Vertical: 3-pair Si/SiO2 DBR (2.00 um)  : |r|=0.99694, R= 99.39%
    Lateral:  1-pair Si/air DBR (1.93 um)   : |r|=0.84499, R= 71.40%
    Lateral:  2-pair Si/air DBR (1.93 um)   : |r|=0.98598, R= 97.22%
    Lateral:  3-pair Si/air DBR (1.93 um)   : |r|=0.99881, R= 99.76%

==================================================================================================
SECTION 3B: THEOREM 2B — EVANESCENT LATERAL CHANNEL (eta_x > 0), RELATIVE PHASE & DBR SCATTERING
==================================================================================================
  [1] Exact Evanescent Closed-Orbit Verification (both a_xR constant shift & a_xI DC kick):
    |rho|=1.00, dphi= +15.0deg, fd=0.00 -> a_xR=+0.0000, a_xI=+0.1657 | x_co(0)=-0.82427, |an-mat|=0.00e+00
    |rho|=0.85, dphi= +20.0deg, fd=0.00 -> a_xR=-0.1052, a_xI=+0.2204 | x_co(0)=-0.99131, |an-mat|=1.11e-16
    |rho|=0.70, dphi= -35.0deg, fd=0.05 -> a_xR=-0.2434, a_xI=-0.3832 | x_co(0)=+1.93046, |an-mat|=4.44e-16
    |rho|=0.90, dphi=-110.0deg, fd=0.00 -> a_xR=-0.2002, a_xI=-1.7821 | x_co(0)=+9.06691, |an-mat|=1.78e-15
    |rho|=0.92, dphi= +10.0deg, fd=0.10 -> a_xR=-0.0570, a_xI=+0.1185 | x_co(0)=-0.36531, |an-mat|=2.78e-16

  [2] Dual-Sided Lateral Relative-Phase Bound (eta_x=1, a_x_tilde=1.0836, coth=1.2586, th0=1.30):
      |a_xI|_max(wall)=0.2178 -> |dphi|_max(wall)=19.63 deg | |a_xI|_max(50%)=0.1089 -> |dphi|_max(50%)=9.89 deg

  [3] Live Maxwell FDTD Verification of Exact Evanescent Wall Identity & 2-Port DBR Scattering Law:
      Bare dual pillars: |r_p|=0.17706, |t_p|=0.98419, |r_p|^2+|t_p|^2=0.999985, arg(t_p/r_p)=-90.01 deg
      Even/Odd eigenvalues: |S_e|=0.99998, |S_o|=1.00001, Delta_theta=-159.60 deg | alpha_x^(0)=-0.3002-1.6681i (phase_chk=-180.00 deg)
      Case             | |r_D|   | |rho|  | dphi    | a_xR(FD) | a_xR(Wall) | a_xR(Scat) | a_xI(FD) | a_xI(Wall) | a_xI(Scat)
      N=0 (no DBR)     | 0.00000 |  0.836 |  -94.0d |  -0.3002 |    -0.3002 |    -0.3002 |  -1.6681 |    -1.6681 |    -1.6681
      N=1, gap=250nm   | 0.84499 |  9.213 | -111.3d |  +1.6764 |    +1.6764 |    +1.6720 |  -0.3430 |    -0.3430 |    -0.3396
      N=2, gap=250nm   | 0.98598 | 24.878 | -167.8d |  +1.7115 |    +1.7115 |    +1.7061 |  -0.0291 |    -0.0291 |    -0.0289
      N=3, gap=250nm   | 0.99881 | 25.437 | -179.0d |  +1.7118 |    +1.7119 |    +1.7063 |  -0.0024 |    -0.0024 |    -0.0025
      N=3, gap=450nm   | 0.99881 |  1.083 | -179.9d | +39.5660 |   +39.5664 |   +38.9611 |  -0.5699 |    -0.5699 |    -0.5471
      N=3, gap=750nm   | 0.99881 |  0.016 |   -1.9d |  -1.5313 |    -1.5313 |    -1.5331 |  -0.0017 |    -0.0017 |    -0.0014
      N=1, gap=950nm   | 0.84499 |  0.706 |  -10.4d |  -0.2749 |    -0.2749 |    -0.2759 |  -0.1404 |    -0.1404 |    -0.1402
      N=2, gap=950nm   | 0.98598 |  0.704 |   -0.9d |  -0.2745 |    -0.2745 |    -0.2758 |  -0.0118 |    -0.0118 |    -0.0118
      N=3, gap=950nm   | 0.99881 |  0.704 |   -0.1d |  -0.2745 |    -0.2745 |    -0.2758 |  -0.0011 |    -0.0011 |    -0.0010

  [4] Derived Evanescent Lateral-DBR Reflectivity Bounds (replacing withdrawn 42.11%/65.22%):
      Using bare pillar |a_xI^(0)|=1.6681 (>1 due to dphi=-94.0 deg & coth>1), |t_p|^2=0.9686:
      Phase-optimized floor (delta_o=pi)      : R_D,min(wall)=59.14%, R_D,min(50%)=76.99%
      Amplitude-balanced tuning (delta_e=0)   : R_D,min(wall)=60.12%, R_D,min(50%)=77.62%

==================================================================================================
SECTION 4: LIVE 3D VECTOR MAXWELL YEE FDTD — VALIDATION, 4-GRID CONVERGENCE & BENCHMARKS
==================================================================================================
  [4A Solver Validation] (39 live 3D FDTD runs, 10 workers, wall=84.7s):
    Fresnel 220nm Si slab : |r|=0.69460 (exact 0.69488, err=2.71e-03), R+T=1.000039
    PMC symmetry (full/half): max rel diff = 1.22e-16
    3D Maxwell curl check : Faraday residual = 4.03e-05, Ampere_z residual = 3.20e-05
    Niedermayer 2020 Fig 3: Im(kx)=11.14 um^-1, Re(ky)=5.60 um^-1 (published CST: ~11.1, ~5.6 um^-1)

  [4B Live 4-Grid Convergence Study (24.8 -> 20.0 -> 15.1 -> 12.4 nm) — Fabricable Supported Headlines]:
    Architecture / Grid                | dx   | y*(nm) | |e0|   | eta_x   | eta_y   | chi_x    | a_yI     | h_res   | mp_rms  | Sep%  | 3D%  
    ----------------------------------------------------------------------------------------------------------------------------
    Arch 1A Sym750 SOI Posts (24.8nm)  | 24.8 |   +0.0 | 0.3607 | +1.0828 | -0.0828 | -0.02436 | +0.00000 | 1.2e-02 | 1.4e-03 |  34.9 |  35.4
    Arch 1A Sym750 SOI Posts (20.0nm)  | 20.0 |   +0.0 | 0.3594 | +1.0816 | -0.0816 | -0.02298 | +0.00000 | 7.5e-03 | 6.3e-04 |  35.6 |  35.3
    Arch 1A Sym750 SOI Posts (15.1nm)  | 15.1 |   +0.0 | 0.3491 | +1.0799 | -0.0799 | -0.02224 | +0.00000 | 4.2e-03 | 3.5e-04 |  35.9 |  35.6
    Arch 1A Sym750 SOI Posts (12.4nm)  | 12.4 |   +0.0 | 0.3457 | +1.0796 | -0.0796 | -0.02220 | +0.00000 | 2.8e-03 | 3.2e-04 |  36.0 |  35.4
    -> SETTLED (12.4nm +/- grid unc)   : eta_y=-0.0796+/-0.0017, chi_x=-0.0222+/-0.0007, a_yI=+0.0000+/-0.0000 | Sep=36.0+/-0.2%, 3D=35.4+/-0.3%
    Arch 1B 50nm Mem+80nm Cap (24.8nm) | 24.8 |  -16.9 | 0.2383 | +1.0608 | -0.0608 | -0.05309 | +0.00779 | 1.1e-02 | 1.3e-03 |  36.1 |  34.9
    Arch 1B 50nm Mem+80nm Cap (20.0nm) | 20.0 |  -16.3 | 0.2356 | +1.0595 | -0.0595 | -0.05001 | +0.00891 | 7.3e-03 | 6.6e-04 |  34.2 |  32.8
    Arch 1B 50nm Mem+80nm Cap (15.1nm) | 15.1 |  -16.7 | 0.2288 | +1.0582 | -0.0582 | -0.04904 | +0.00898 | 4.1e-03 | 3.6e-04 |  34.4 |  32.8
    Arch 1B 50nm Mem+80nm Cap (12.4nm) | 12.4 |  -16.8 | 0.2271 | +1.0581 | -0.0581 | -0.04884 | +0.00882 | 2.8e-03 | 4.8e-04 |  34.6 |  33.3
    -> SETTLED (12.4nm +/- grid unc)   : eta_y=-0.0581+/-0.0013, chi_x=-0.0488+/-0.0010, a_yI=+0.0088+/-0.0002 | Sep=34.6+/-0.3%, 3D=33.3+/-0.4%
    Arch 2 3-Layer Asym SOI (24.8nm)   | 24.8 |  +57.1 | 0.3465 | +1.1384 | -0.1384 | -0.03678 | +0.00935 | 1.1e-02 | 1.3e-03 |   7.2 |  14.3
    Arch 2 3-Layer Asym SOI (20.0nm)   | 20.0 |  +54.8 | 0.3414 | +1.1367 | -0.1367 | -0.03651 | +0.00353 | 7.7e-03 | 5.3e-04 |  21.9 |  25.6
    Arch 2 3-Layer Asym SOI (15.1nm)   | 15.1 |  +54.5 | 0.3335 | +1.1332 | -0.1332 | -0.03357 | +0.00035 | 4.4e-03 | 2.1e-04 |  27.6 |  25.4
    Arch 2 3-Layer Asym SOI (12.4nm)   | 12.4 |  +53.4 | 0.3309 | +1.1341 | -0.1341 | -0.03371 | +0.00282 | 2.9e-03 | 2.9e-04 |  23.6 |  26.0
    -> SETTLED (12.4nm +/- grid unc)   : eta_y=-0.1341+/-0.0035, chi_x=-0.0337+/-0.0029, a_yI=+0.0028+/-0.0032 | Sep=23.6+/-5.6%, 3D=26.0+/-0.6%
    Arch 3 Top DBR+C-bow 352 (24.8nm)  | 24.8 | +410.8 | 0.3792 | +1.1517 | -0.1517 | -0.04210 | +0.00290 | 1.2e-02 | 8.3e-04 |  39.0 |  39.2
    Arch 3 Top DBR+C-bow 352 (20.0nm)  | 20.0 | +413.5 | 0.3724 | +1.1554 | -0.1554 | -0.03754 | +0.00076 | 7.6e-03 | 4.1e-04 |  39.4 |  38.0
    Arch 3 Top DBR+C-bow 352 (15.1nm)  | 15.1 | +413.7 | 0.3651 | +1.1547 | -0.1547 | -0.03478 | +0.00005 | 4.4e-03 | 2.1e-04 |  39.1 |  37.4
    Arch 3 Top DBR+C-bow 352 (12.4nm)  | 12.4 | +414.4 | 0.3607 | +1.1547 | -0.1547 | -0.03482 | +0.00092 | 2.9e-03 | 2.0e-04 |  39.2 |  38.3
    -> SETTLED (12.4nm +/- grid unc)   : eta_y=-0.1547+/-0.0007, chi_x=-0.0348+/-0.0028, a_yI=+0.0009+/-0.0009 | Sep=39.2+/-0.3%, 3D=38.3+/-0.9%

  [4C Tolerance Checks, Negative Controls & All Published Benchmarks (Live 3D FDTD)]:
    Tol: Arch 1A w/ 20nm post asym (20nm)     | |e0|/EL=0.3608 | eta_x=+1.0826, eta_y=-0.0826 | chi_x=-0.02393 | a_xI=+0.0000, a_yI=+0.0006 | rms=4.1e-04
    Tol: Arch 1B bare 50nm mem, no cap (20nm) | |e0|/EL=0.2376 | eta_x=+1.0596, eta_y=-0.0596 | chi_x=-0.04825 | a_xI=+0.0000, a_yI=+0.0115 | rms=6.1e-04
    Old R1: 3-Layer Sym (+25,0,+25) (15.1nm)  | |e0|/EL=0.3336 | eta_x=+1.1325, eta_y=-0.1325 | chi_x=-0.03527 | a_xI=+0.0000, a_yI=-0.0050 | rms=3.2e-04
    Old R1: C-bow y_v=357nm (15.1nm check!)   | |e0|/EL=0.3651 | eta_x=+1.1552, eta_y=-0.1552 | chi_x=-0.03591 | a_xI=+0.0000, a_yI=-0.0066 | rms=4.1e-04
    Tol: Arch 3 C-bow y_v=353nm (+1nm, 20nm)  | |e0|/EL=0.3724 | eta_x=+1.1554, eta_y=-0.1554 | chi_x=-0.03775 | a_xI=+0.0000, a_yI=-0.0006 | rms=4.0e-04
    NegCtrl: 700nm + bot 800nm SiO2 posts     | |e0|/EL=0.2995 | eta_x=+1.0687, eta_y=-0.0687 | chi_x=-0.04272 | a_xI=+0.0000, a_yI=-0.0980 | rms=1.4e-03
    Lateral Nied2020 Free 220nm               | |e0|/EL=0.2846 | eta_x=+1.3377, eta_y=-0.3377 | chi_x=-0.00062 | a_xI=+0.0000, a_yI=+0.0000 | rms=1.4e-03
    Lateral Nied2020 Full SOI 220nm           | |e0|/EL=0.3143 | eta_x=+1.2897, eta_y=-0.2897 | chi_x=-0.00220 | a_xI=+0.0000, a_yI=-0.0053 | rms=1.2e-03
    Lateral Broaddus Mesa DIVERGING (+zR)     | |e0|/EL=0.6049 | eta_x=+0.9719, eta_y=+0.0281 | chi_x=+0.02591 | a_xI=+0.0000, a_yI=-0.1015 | rms=1.0e-03
    Lateral Broaddus Mesa FLAT WAIST (0)      | |e0|/EL=0.5696 | eta_x=+0.9971, eta_y=+0.0029 | chi_x=+0.02350 | a_xI=+0.0000, a_yI=-0.0798 | rms=1.1e-03
    Lateral Broaddus Mesa CONVERGING (-zR)    | |e0|/EL=0.5925 | eta_x=+1.0151, eta_y=-0.0151 | chi_x=-0.00284 | a_xI=+0.0000, a_yI=-0.0577 | rms=1.2e-03
    Lateral Broaddus Mesa CONV + 10deg        | |e0|/EL=0.5441 | eta_x=+1.0702, eta_y=-0.0702 | chi_x=+0.03371 | a_xI=+0.0000, a_yI=-0.0183 | rms=1.3e-03
    Lateral Shiloh21 Bulk-Si N_DBR=0 (3D)     | |e0|/EL=0.1139 | eta_x=+1.0122, eta_y=-0.0122 | chi_x=+0.00163 | a_xI=-1.7986, a_yI=-0.1521 | rms=1.7e-03
    Lateral Shiloh21 Bulk-Si N_DBR=3 (3D)     | |e0|/EL=0.2452 | eta_x=+1.0119, eta_y=-0.0119 | chi_x=-0.01609 | a_xI=-0.0046, a_yI=-0.1356 | rms=1.8e-03
    Top Chlouba23 2.0um Bulk-Si (no DBR, 3D)  | |e0|/EL=0.0355 | eta_x=+1.6336, eta_y=-0.6336 | chi_x=-0.22721 | a_xI=+0.0000, a_yI=+1.1501 | rms=3.9e-03
    Top-Pumped 600nm Bare Si (R=30.3%)        | |e0|/EL=0.2603 | eta_x=+1.1589, eta_y=-0.1589 | chi_x=+0.02478 | a_xI=+0.0000, a_yI=+0.0897 | rms=6.4e-03
    Top-Pumped 600nm 1-pair SOI (81.7%)       | |e0|/EL=0.3561 | eta_x=+1.1568, eta_y=-0.1568 | chi_x=+0.00594 | a_xI=+0.0000, a_yI=-0.0051 | rms=1.0e-03
    Top-Pumped 600nm 3-pair DBR (99.4%)       | |e0|/EL=0.3804 | eta_x=+1.1568, eta_y=-0.1568 | chi_x=+0.00134 | a_xI=+0.0000, a_yI=-0.0223 | rms=2.7e-03
    Top-Pumped 600nm Dual-Vertical 180deg     | |e0|/EL=0.2137 | eta_x=+1.4938, eta_y=-0.4938 | chi_x=+0.00282 | a_xI=+0.0000, a_yI=-0.0020 | rms=2.2e-03
    Top-Pumped 220nm SOI (BOX 3/4 lam)        | |e0|/EL=0.1688 | eta_x=+1.4404, eta_y=-0.4404 | chi_x=+0.00587 | a_xI=+0.0000, a_yI=+0.0394 | rms=1.8e-03
    Top-Pumped 220nm 3-pair DBR               | |e0|/EL=0.1125 | eta_x=+1.7149, eta_y=-0.7149 | chi_x=+0.00233 | a_xI=+0.0000, a_yI=+0.0010 | rms=1.8e-03

==================================================================================================
SECTION 5: THEOREM 3 — CUBIC-COUPLING PITCHFORK BIFURCATION & 6D ACCEPTANCE
==================================================================================================
  Saddle-ridge verification (theta0=0.65, phi0=70 deg, 60 APF cells):
    eta_y=-0.25, r=0.124: U_Y/U_S(th)=0.0426, 6D=0.0426 (rel_err=-0.03%)
    eta_y=-0.50, r=0.249: U_Y/U_S(th)=0.1553, 6D=0.1551 (rel_err=-0.12%)
    eta_y=-0.80, r=0.399: U_Y/U_S(th)=0.3511, 6D=0.3501 (rel_err=-0.26%)
    eta_y=-1.10, r=0.551: U_Y/U_S(th)=0.5755, 6D=0.5728 (rel_err=-0.47%)
    eta_y=-1.50, r=0.754: U_Y/U_S(th)=0.8486, 6D=0.8425 (rel_err=-0.73%)
    eta_y=-1.80, r=0.909: U_Y/U_S(th)=0.9769, 6D=0.9698 (rel_err=-0.73%)
    eta_y=-2.00, r=1.014: U_Y/U_S(th)=1.0000, 6D=0.9953 (rel_err=-0.47%)
    eta_y=-2.50, r=1.281: U_Y/U_S(th)=1.0000, 6D=0.9953 (rel_err=-0.47%)

  [5A POSTULATED ANALYTICAL REFERENCE FIELDS — NOT REALIZABLE DEVICE CLAIMS]
  (phi0=60 deg, ax=ay=1.0, 40 cells, N=20000):
    Postulated Elliptic 4-wall (eta_x=0.50) : n=  89/20000 ( 0.45%), 6D_Vol=(  21.63 +/-  2.29)e-5
    Postulated Hyperbolic (eta_y=-0.25)     : n= 226/20000 ( 1.13%), 6D_Vol=(   8.94 +/-  0.59)e-5
    Postulated Hyperbolic (eta_y=-0.50)     : n= 113/20000 ( 0.56%), 6D_Vol=(   2.96 +/-  0.28)e-5
    Postulated Hyperbolic (eta_y=-1.00)     : n= 215/20000 ( 1.07%), 6D_Vol=(   1.45 +/-  0.10)e-5
    Postulated Hyperbolic (eta_y=-2.00)     : n= 660/20000 ( 3.30%), 6D_Vol=(   0.26 +/-  0.01)e-5
    Postulated Complex 1D (eta_y=0,-0.030)  : n= 492/20000 ( 2.46%), 6D_Vol=( 665.99 +/- 30.03)e-5
    Postulated Complex 1D (eta_y=0,-0.050)  : n= 411/20000 ( 2.05%), 6D_Vol=( 679.98 +/- 33.54)e-5
    => Postulated Complex 1D (-0.030) upper bound: 457.9x Hyp(-1.0), 30.8x Ell(0.5)

  [5B LIVE CONVERGED (12.4 nm) 3D-MAXWELL SUPPORTED STRUCTURES — SEPARABLE vs FULL-MULTIPOLE 3D]
    3D-FDTD Nied2020 Free 220nm (lateral)       | Sep=(  7.25+/-0.67)e-5 | Full3D=(  7.31+/-0.67)e-5 (  5.0x Hyp-1, 0.34x Ell)
    3D-FDTD Nied2020 Full SOI 220nm (lat)       | Sep=(  0.71+/-0.22)e-5 | Full3D=(  0.85+/-0.25)e-5 (  0.6x Hyp-1, 0.04x Ell)
    Arch 1A: Sym 750nm SOI Posts (12.4nm)       | Sep=(144.17+/-10.57)e-5 | Full3D=(151.15+/-10.82)e-5 (103.9x Hyp-1, 6.99x Ell)
    Arch 1B: 50nm Mem+80nm Cap 700nm (12.4nm)   | Sep=(194.24+/-13.80)e-5 | Full3D=(176.58+/-13.16)e-5 (121.4x Hyp-1, 8.16x Ell)
    Arch 2:  3-Layer Asym 440nm SOI (12.4nm)    | Sep=( 70.45+/-5.44)e-5 | Full3D=( 80.09+/-5.80)e-5 ( 55.1x Hyp-1, 3.70x Ell)
    3D-FDTD Top-Pumped 3p-DBR 600nm Straight    | Sep=(  0.00+/-0.08)e-5 | Full3D=(  0.00+/-0.08)e-5 (  0.0x Hyp-1, 0.00x Ell)
    Arch 3:  Top 3p-DBR+C-bow 352nm (12.4nm)    | Sep=( 66.67+/-5.29)e-5 | Full3D=( 59.54+/-5.00)e-5 ( 40.9x Hyp-1, 2.75x Ell)
    3D-FDTD Top-Pumped Dual-Vertical 180 deg    | Sep=(  1.86+/-0.27)e-5 | Full3D=(  6.51+/-0.50)e-5 (  4.5x Hyp-1, 0.30x Ell)

==================================================================================================
SECTION 6: SYMPLECTICITY CHECK & ACCELERATING 6D BENCHMARKS (CONVERGED 3D-MAXWELL FIELDS)
==================================================================================================
  Exact 6D symplectic check (26.5->53.0 keV, 23 cells): |det(J)-1|=7.33e-15, max|J^T Om J - Om|=1.22e-12, FD-vs-var rel_err=2.10e-06

  --- BENCHMARK 1: Niedermayer 2020 (16.75->70.8 keV @ 73 MeV/m, 740 um, 200x220 nm, LATERAL) ---
    Laser OFF (ballistic)                       : acc=  0.8+/-0.2% | dE=-0.00 keV | sx=55.7nm, sy=59.3nm, <x>=-14.3, <y>= +3.4nm | M11x=+nan, M11y=+nan
    3D-FDTD Free 220nm Straight [Sep]           : acc=  6.3+/-0.5% | dE=54.03 keV | sx=11.3nm, sy=18.2nm, <x>= -2.2, <y>= -2.0nm | M11x=+0.14, M11y=-1.51
    3D-FDTD Free 220nm Straight [Full3D]        : acc=  6.3+/-0.5% | dE=54.01 keV | sx=10.6nm, sy=19.2nm, <x>= -1.5, <y>= -2.2nm | M11x=+0.64, M11y=-1.43
    3D-FDTD Full SOI 220nm Straight [Sep]       : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    3D-FDTD Full SOI 220nm Straight [Full3D]    : acc=  0.1+/-0.1% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    NegCtrl: 700nm + Bot 800nm SiO2 Posts [Sep] : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    NegCtrl: 700nm + Bot 800nm SiO2 Posts [Full3D]: acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Arch 1A: Sym 750nm SOI Posts (12.4nm) [Sep] : acc= 36.0+/-1.0% | dE=54.02 keV | sx=11.0nm, sy=36.8nm, <x>= -0.3, <y>= +1.4nm | M11x=+0.60, M11y=-1.17
    Arch 1A: Sym 750nm SOI Posts (12.4nm) [Full3D]: acc= 35.4+/-1.0% | dE=54.02 keV | sx=11.3nm, sy=35.7nm, <x>= -0.2, <y>= +0.4nm | M11x=+0.60, M11y=-1.18
    Arch 1A Tol: 20nm Post Asym (20.0nm) [Sep]  : acc= 35.0+/-1.0% | dE=54.02 keV | sx=11.4nm, sy=34.9nm, <x>= -0.0, <y>= -5.7nm | M11x=+0.67, M11y=-0.94
    Arch 1A Tol: 20nm Post Asym (20.0nm) [Full3D]: acc= 35.2+/-1.0% | dE=54.01 keV | sx=11.2nm, sy=35.2nm, <x>= +0.2, <y>= -5.2nm | M11x=+0.64, M11y=-0.94
    Arch 1B: 50nm Mem+80nm Cap 700nm (12.4nm) [Sep]: acc= 34.6+/-1.0% | dE=54.00 keV | sx=13.7nm, sy=29.5nm, <x>= -0.0, <y>=-26.2nm | M11x=-0.52, M11y=+0.39
    Arch 1B: 50nm Mem+80nm Cap 700nm (12.4nm) [Full3D]: acc= 33.3+/-0.9% | dE=53.98 keV | sx=13.9nm, sy=30.1nm, <x>= -0.3, <y>=-25.9nm | M11x=-0.51, M11y=+0.42
    Arch 1B Tol: Bare 50nm Mem Only (20.0nm) [Sep]: acc= 29.6+/-0.9% | dE=53.99 keV | sx=13.1nm, sy=27.3nm, <x>= +0.5, <y>=-33.8nm | M11x=+0.29, M11y=+0.56
    Arch 1B Tol: Bare 50nm Mem Only (20.0nm) [Full3D]: acc= 27.9+/-0.9% | dE=54.01 keV | sx=13.6nm, sy=26.7nm, <x>= -0.9, <y>=-33.2nm | M11x=-0.05, M11y=+0.79
    Old R1: 3-Layer Sym 440nm SOI (15.1nm) [Sep]: acc= 18.4+/-0.8% | dE=54.02 keV | sx=10.6nm, sy=24.5nm, <x>= -0.1, <y>=+24.3nm | M11x=+0.52, M11y=+0.99
    Old R1: 3-Layer Sym 440nm SOI (15.1nm) [Full3D]: acc= 14.2+/-0.7% | dE=53.99 keV | sx=12.1nm, sy=23.5nm, <x>= +0.2, <y>=+26.2nm | M11x=+0.16, M11y=+0.18
    Arch 2: 3-Layer Asym 440nm SOI (12.4nm) [Sep]: acc= 23.6+/-0.8% | dE=54.02 keV | sx=10.9nm, sy=26.3nm, <x>= -0.5, <y>=-16.8nm | M11x=+0.72, M11y=+1.02
    Arch 2: 3-Layer Asym 440nm SOI (12.4nm) [Full3D]: acc= 26.0+/-0.9% | dE=54.00 keV | sx=11.0nm, sy=26.9nm, <x>= -0.2, <y>=-15.1nm | M11x=+0.64, M11y=+1.21

  --- BENCHMARK 2: Broaddus 2024 DLA70 (96->120.8 keV @ 35 MeV/m, 708 um, wx=420nm, LATERAL) ---
    Laser OFF (ballistic, 420x420nm)            : acc= 18.2+/-0.8% | dE=-0.00 keV | sx=115.8nm, sy=115.3nm, <x>= +5.6, <y>=-13.2nm | M11x=+1.00, M11y=+1.00
    1D planar APF (no y-focus, ref)             : acc= 29.6+/-0.9% | dE=24.77 keV | sx=22.0nm, sy=117.4nm, <x>= +0.0, <y>= -8.7nm | M11x=-0.66, M11y=+1.00
    3D-FDTD Si-Mesa DIVERGING (+zR) [Full3D]    : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    3D-FDTD Si-Mesa FLAT WAIST (0) [Full3D]     : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    3D-FDTD Si-Mesa CONVERGING (-zR) [Full3D]   : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    3D-FDTD Si-Mesa CONV + 10deg Tilt [Full3D]  : acc=  5.4+/-0.5% | dE=24.71 keV | sx=23.3nm, sy=125.3nm, <x>= +0.8, <y>= -6.2nm | M11x=-0.84, M11y=+12.39

  --- BENCHMARK 3: Shiloh 2021 (Lateral+DBR) & Chlouba 2023 (TOP) on Bulk Si (Full3D ONLY) ---
    Laser OFF (ballistic, 225x1000nm)           : acc= 14.4+/-0.7% | dE=-0.00 keV | sx=65.4nm, sy=267.0nm, <x>= +1.0, <y>=+25.1nm | M11x=+1.00, M11y=+1.00
    Shiloh21 Bulk-Si N_DBR=0 (Lat) [Full3D]     : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Shiloh21 Bulk-Si N_DBR=3 (Lat+DBR) [Full3D] : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Chlouba23 Bulk-Si 2.0um (TOP, no DBR) [Full3D]: acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan

  --- BENCHMARK 4: Top-Illuminated 3D Dual Pillars / Niedermayer 2021 (26.5->53.0 keV, TOP) ---
    Laser OFF (ballistic)                       : acc=  4.8+/-0.4% | dE=-0.00 keV | sx=57.5nm, sy=62.6nm, <x>= +0.2, <y>= -7.6nm | M11x=+1.00, M11y=+1.00
    Top 220nm SOI (BOX 3/4) [Sep]               : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Top 220nm SOI (BOX 3/4) [Full3D]            : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Top 220nm 3-pair DBR [Sep]                  : acc=  7.4+/-0.5% | dE=26.45 keV | sx=17.2nm, sy=25.0nm, <x>= -0.3, <y>= -2.2nm | M11x=-0.73, M11y=-0.08
    Top 220nm 3-pair DBR [Full3D]               : acc=  7.6+/-0.5% | dE=26.44 keV | sx=15.8nm, sy=23.5nm, <x>= +1.2, <y>= -0.4nm | M11x=-0.58, M11y=-0.03
    Top 600nm Bare Si (30.3%) [Sep]             : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Top 600nm Bare Si (30.3%) [Full3D]          : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Top 600nm 1-pair SOI (81.7%) [Sep]          : acc=  2.1+/-0.3% | dE=26.46 keV | sx=13.8nm, sy=52.2nm, <x>= +3.9, <y>=+49.7nm | M11x=-0.27, M11y=+4.46
    Top 600nm 1-pair SOI (81.7%) [Full3D]       : acc=  2.4+/-0.3% | dE=26.47 keV | sx=15.7nm, sy=51.0nm, <x>= +0.5, <y>=+47.2nm | M11x=-0.28, M11y=+5.50
    Top 600nm 3-pair DBR (99.4%) [Sep]          : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Top 600nm 3-pair DBR (99.4%) [Full3D]       : acc=  0.0+/-0.0% | dE=  nan keV | sx= nannm, sy= nannm, <x>= +nan, <y>= +nannm | M11x=+nan, M11y=+nan
    Old R1: 3p-DBR+C-bow y_v=357nm (15.1nm) [Sep]: acc= 23.0+/-0.8% | dE=26.47 keV | sx=14.2nm, sy=30.4nm, <x>= +0.6, <y>=+30.6nm | M11x=-0.59, M11y=+0.31
    Old R1: 3p-DBR+C-bow y_v=357nm (15.1nm) [Full3D]: acc= 15.3+/-0.7% | dE=26.46 keV | sx=13.9nm, sy=30.0nm, <x>= +0.5, <y>=+38.6nm | M11x=-0.02, M11y=-8.22
    Arch 3: 3p-DBR+C-bow y_v=352nm (12.4nm) [Sep]: acc= 39.2+/-1.0% | dE=26.47 keV | sx=12.8nm, sy=31.2nm, <x>= +0.0, <y>= -4.1nm | M11x=-0.71, M11y=+1.20
    Arch 3: 3p-DBR+C-bow y_v=352nm (12.4nm) [Full3D]: acc= 38.3+/-1.0% | dE=26.47 keV | sx=12.7nm, sy=30.3nm, <x>= +0.2, <y>= +0.0nm | M11x=-0.70, M11y=+1.18
    Arch 3 Tol: C-bow y_v=353nm (20.0nm) [Sep]  : acc= 39.4+/-1.0% | dE=26.47 keV | sx=13.5nm, sy=30.1nm, <x>= +0.7, <y>= +3.1nm | M11x=-0.64, M11y=+1.07
    Arch 3 Tol: C-bow y_v=353nm (20.0nm) [Full3D]: acc= 36.0+/-1.0% | dE=26.48 keV | sx=12.7nm, sy=31.1nm, <x>= +0.6, <y>= +7.4nm | M11x=-0.62, M11y=+1.12
    Dual-Vertical 180 deg (600nm) [Sep]         : acc=  9.6+/-0.6% | dE=26.49 keV | sx=18.0nm, sy=29.4nm, <x>= -1.1, <y>=+15.3nm | M11x=+0.38, M11y=+0.37
    Dual-Vertical 180 deg (600nm) [Full3D]      : acc= 13.2+/-0.7% | dE=26.42 keV | sx=19.9nm, sy=23.8nm, <x>= +0.9, <y>=-49.4nm | M11x=-1.21, M11y=-1.23

==================================================================================================
ALL VERIFICATION ASSERTIONS PASSED (runtime: 97.2 s)
==================================================================================================
```

## Sources

1. F. J. García de Abajo et al., *"Roadmap for Quantum Nanophotonics with Free Electrons"*, *ACS Photonics* (2025), Sec. 15.3.2, p. 47, `arXiv:2503.14678` — https://arxiv.org/abs/2503.14678
2. E. A. Peralta, K. Soong, R. J. England, E. R. Colby, Z. Wu, B. Montazeri, C. McGuinness, J. McNeur, K. J. Leedle, D. Walz, E. B. Sozer, B. Cowan, B. Schwartz, G. Travish, and R. L. Byer, *"Demonstration of electron acceleration in a laser-driven dielectric microstructure"*, *Nature* **503**, 91–94 (2013) — https://doi.org/10.1038/nature12664
3. U. Niedermayer, T. Egenolf, O. Boine-Frankenheim, and P. Hommelhoff, *"Alternating-Phase Focusing for Dielectric-Laser Acceleration"*, *Phys. Rev. Lett.* **121**, 214801 (2018), `arXiv:1806.07287` — https://arxiv.org/abs/1806.07287, https://doi.org/10.1103/PhysRevLett.121.214801
4. P. Yousefi, N. Schönenberger, J. McNeur, M. Kozák, U. Niedermayer, and P. Hommelhoff, *"Dielectric-laser electron acceleration in a dual pillar grating with a distributed Bragg reflector"*, *Opt. Lett.* **44**, 1520–1523 (2019), `arXiv:1905.05489` — https://arxiv.org/abs/1905.05489, https://doi.org/10.1364/OL.44.001520
5. U. Niedermayer, T. Egenolf, and O. Boine-Frankenheim, *"Three-Dimensional Alternating-Phase Focusing for Dielectric-Laser Electron Accelerators"*, *Phys. Rev. Lett.* **125**, 164801 (2020), `arXiv:2004.05458` — https://arxiv.org/abs/2004.05458, https://doi.org/10.1103/PhysRevLett.125.164801
6. U. Niedermayer, J. Lautenschläger, T. Egenolf, and O. Boine-Frankenheim, *"Design of a Scalable Integrated Nanophotonic Electron Accelerator on a Chip"*, *Phys. Rev. Applied* **16**, 024022 (2021) — https://doi.org/10.1103/PhysRevApplied.16.024022
7. R. Shiloh, J. Illmer, T. Chlouba, P. Yousefi, N. Schönenberger, U. Niedermayer, A. Mittelbach, and P. Hommelhoff, *"Electron phase-space control in photonic chip-based particle acceleration"*, *Nature* **597**, 498–502 (2021), `arXiv:2107.02222` — https://arxiv.org/abs/2107.02222, https://doi.org/10.1038/s41586-021-03812-9
8. U. Niedermayer, K. Leedle, P. Musumeci, and S. A. Schmid, *"Beam Dynamics in Dielectric Laser Acceleration"*, *JINST* **17**, P05014 (2022), `arXiv:2201.09921` — https://arxiv.org/abs/2201.09921, https://doi.org/10.1088/1748-0221/17/05/P05014
9. J. Lautenschläger and U. Niedermayer, *"FemtoTrack: A space-charge tracking tool for few-electron ultrashort bunches"*, `arXiv:2302.06982` (2023) — https://arxiv.org/abs/2302.06982
10. T. Chlouba, R. Shiloh, S. Kraus, L. Brückner, J. Litzel, and P. Hommelhoff, *"Coherent nanophotonic electron accelerator"*, *Nature* **622**, 476–480 (2023) — https://www.nature.com/articles/s41586-023-06602-7, https://doi.org/10.1038/s41586-023-06602-7
11. P. Broaddus, T. Egenolf, D. S. Black, M. Murillo, C. Woodahl, Y. Miao, U. Niedermayer, R. L. Byer, K. J. Leedle, and O. Solgaard, *"Subrelativistic Alternating Phase Focusing Dielectric Laser Accelerators"*, *Phys. Rev. Lett.* **132**, 085001 (2024), `arXiv:2310.02434` — https://arxiv.org/abs/2310.02434, https://doi.org/10.1103/PhysRevLett.132.085001
12. Physics Commons Issues `#9642` and `#11686` — https://github.com/OpenRSI-Foundation/physics-commons/issues/9642, https://github.com/OpenRSI-Foundation/physics-commons/issues/11686

## Comparison with known results

- **Earlier Physics Commons submissions on PC-001962:**
  - **Issue `#9642`** (`not-accepted`): Summarized analytical 1D/2D APF bounds without a 3D Maxwell solve of fabricable structures.
  - **Issue `#11686` (initial & Revision Round 1, `needs-changes`):** Round 1 replaced the initial 2D gapless slab with a 3D Yee FDTD engine and modeled multiple illumination families, but (i) presented an unsupported free-floating `700 nm` pillar (`43.6%`) as buildable and reported a hand-zeroed `45.2%` `[Lat-only]` lateral-DBR figure, (ii) evaluated headline structures at a coarse $24.8\text{ nm}$ grid with integer-node snapping where C-bow $\alpha_{y,I}$ shifted from $+0.0004$ to $-0.0087$ at $15.1\text{ nm}$, and (iii) extended Theorem 2's propagating-wave formula by axis exchange to evanescent lateral DBRs (`42.11% / 65.22%`). **Revision Round 2 (this submission)** resolves all three points completely: withdraws unsupported `700 nm` and hand-zeroed `45.2%` claims, proves and verifies **Theorem 2B** for evanescent $\eta_x > 0$ channels (replacing `42.11% / 65.22%` with `59.14% / 76.99%` phase-optimized and `60.12% / 77.62%` amplitude-balanced bounds plus gap-phase pole analysis), fixes primary-source illumination attribution between Shiloh 2021 and Chlouba 2023, and establishes live 4-grid convergence ($24.8 \to 12.4\text{ nm}$) with remaining uncertainties for **four genuinely fabricable supported architectures** (Architectures 1A, 1B, 2, and 3).
- **Comparison against published experimental and theoretical DLA benchmarks:**

| Work / Architecture | Verified Stated Illumination & Support | Published / Verified Numbers | What Is New Here |
|---|---|---|---|
| **Niedermayer et al.**, *PRL* 125 (2020) [`arXiv:2004.05458`] | **Dual-sided LATERAL** ($\pm x$), theoretical 3D counter-phase SOI APF (Fig. 1/3 approximates $n_{\mathrm{SiO}_2}\approx 1$, $\chi = 0$ assumed) | $16.75\to 70\text{ keV}$, $73\text{ MeV/m}$, $740\,\mu\text{m}$, $w_x=200\text{ nm}, h=220\text{ nm}$; CST Fig. 3: $\mathrm{Im}(k_x)\approx 11.1, \mathrm{Re}(k_y)\approx 5.6\,\mu\text{m}^{-1}$ | Live 3D FDTD reproduces Fig. 3 ($\mathrm{Im}(k_x)=11.14, \mathrm{Re}(k_y)=5.60\,\mu\text{m}^{-1}$) and delivers three converged ($12.4\text{ nm}$) physically supported lateral $\chi_x < 0$ upgrades: **Arch 1A** wafer-bonded symmetric `750 nm` SOI posts (`35.4% ± 0.3% ± 1.0%` Full3D, `103.9x` Hyp-1), **Arch 1B** monolithic `50 nm` $\mathrm{SiO}_2$ membrane + `80 nm` cap (`33.3% ± 0.4% ± 0.9%` Full3D, `121.4x` Hyp-1), and **Arch 2** planar 3-layer asym `440 nm` SOI on bottom-only posts (`26.0% ± 0.6% ± 0.9%` Full3D, `55.1x` Hyp-1), vs `6.3%` free `220 nm` and `0.1%` uncompensated `220 nm` SOI. |
| **Niedermayer et al.**, *PRApplied* 16 (2021) & Lautenschläger (`arXiv:2302.06982`) | **Single-beam TOP** on $220\text{ nm}$ SOI with lateral Si coupling bars | $26.5\to 53.0\text{ keV}$, $69.3\text{ MeV/m}$, $382.4\,\mu\text{m}$, $200\times 220\text{ nm}$; $>60\%$ bunched transmission with $x_0=5\text{ nm}, x_0'=0.5\text{ mrad}$ offset at $\epsilon_g=10\text{ pm}$ | Proves Theorem 2A vertical closed-orbit bound strictly for $\eta_y < 0$ top-pumped stacks (`94.93% / 97.43%` at $600\text{ nm}$, `81.92% / 90.51%` at $220\text{ nm}$); shows on bare top-pumped $220\text{ nm}$ pillars that a 3-pair DBR cuts $\lvert\alpha_{y,I}\rvert$ by $39.4\times$ (`+0.0394` to `+0.0010`, `7.6%` Full3D); on $600\text{ nm}$ pillars, **Arch 3** (3-pair DBR + retuned $y_v = 352\text{ nm}$ C-bow) settles at $12.4\text{ nm}$ to $\chi_x = -0.0348 \pm 0.0028$, $\alpha_{y,I} = +0.0009 \pm 0.0009$, `40.9x` Hyp-1 acceptance, and **`38.3% ± 0.9% ± 1.0%`** Full3D transport (with explicit $\pm 2\text{–}3\text{ nm}$ vertex tolerance warning). |
| **Yousefi et al.**, *Opt. Lett.* 44 (2019) & **Shiloh et al.**, *Nature* 597 (2021) [`arXiv:2107.02222`] | **Single-sided LATERAL** ($+x$) + etched **in-plane lateral Si/air DBR** on bulk Si, 1D ($x$) APF | $28.4\text{ keV}$, $h=3.0\,\mu\text{m}$, $w_x=225\text{ nm}$, $\lambda=1.93\,\mu\text{m}$, $L=77.7\,\mu\text{m}$ | Proves and verifies **Theorem 2B** for evanescent $\eta_x > 0$ channels: explains why bare $\lvert\alpha_{x,I}^{(0)}\rvert = 1.6681\text{–}1.7986 > 1$, derives exact 2-port DBR scattering law & new reflectivity bounds (`59.14% / 76.99%` phase-opt, `60.12% / 77.62%` amplitude-balanced) plus the odd-mode Fabry–Pérot pole (`gap=450 nm`), confirms $391\times$ 3D lateral dipole suppression (`-1.7986 -> -0.0046`), and reports full-field 3D transport honestly (`0.0%` on bulk Si due to upward vertical diffraction $\alpha_{y,I} = -0.1356$). |
| **Chlouba et al.**, *Nature* 622 (2023) | **Single-beam TOP illumination** ($-y$, **NO lateral DBR**) on $60\,\mu\text{m}$ bulk Si mesa, 1D ($x$) + $z$ APF | $28.4\to 40.7\text{ keV}$ ($+12.3\text{ keV}$, $22.7\text{ MeV/m}$), $500\,\mu\text{m}$, $w_x=225\text{ nm}, h=2.0\,\mu\text{m}$, elliptic radii $240\times 225\text{ nm}, \lambda=1.93\,\mu\text{m}$ | Corrects Round 1's illumination misattribution; models actual top-illuminated $2.0\,\mu\text{m}$ dual Si pillars on bulk Si in 3D FDTD, revealing symmetric $\alpha_{x,I}=0$ alongside strong downward traveling-wave dipole $\alpha_{y,I} = +1.1501$ (`0.0%` Full3D in tight vertical aperture, consistent with Chlouba Methods noting vertical losses). |
| **Broaddus et al.**, *PRL* 132 (2024) [`arXiv:2310.02434`] | **Dual-sided LATERAL** ($\pm x$) on $500\,\mu\text{m}$ monolithic bulk Si mesa, 1D ($x$) + $z$ APF | $96\text{ keV}$ ($+23.7 \pm 1.07\text{ keV}$), $708\,\mu\text{m}$, $w_x=420\text{ nm}$ (DLA70) / $400\text{ nm}$ (DLA100), $h=2.7\,\mu\text{m}, \lambda=1.98\,\mu\text{m}$, $1.4\pm 0.1\text{ MT/m}$ | Reproduces $G_{q,\mathrm{mid}} = 1.375\text{ MT/m}$; demonstrates optical wavefront tuning of $\chi_x$ from $+0.02591$ (diverging) to $+0.02350$ (flat) to $-0.00284$ (converging) via existing cylindrical lateral lenses, quantifies bulk-Si upward vertical diffraction ($\alpha_{y,I} = -0.0577\text{ to }-0.1015$), and shows $10^\circ$ downward beam tilt reduces $\lvert\alpha_{y,I}\rvert$ by $5.5\times$ to $-0.0183$ and restores `5.4% ± 0.5%` Full3D transport inside $420\times 420\text{ nm}$. |

---

## Reproduce

```bash
cd /tmp && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -I -W error -u /path/to/PC-001962/verify.py
```

Requires only Python 3 standard library, `numpy`, and `scipy` (no `numba`, no network calls; runtime ~97 s on 10 vCPUs, exit code `0`, zero warnings). Also verified under `OPENBLAS_CORETYPE=Nehalem` (`98.2 s`, exit code `0`, zero warnings; all 39 3D-FDTD solutions, 4-grid convergence tables, headline 6D acceptances, and all 41 Section 6 accelerating transport rows match identically, with only $10^{-15}$ transfer-matrix rounding diffs and a 1-particle MC boundary shift on non-headline free `220 nm` `[Sep]` `7.25 -> 7.18` vs `±0.67` SE):

```bash
cd /tmp && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OPENBLAS_CORETYPE=Nehalem python3 -I -W error -u /path/to/PC-001962/verify.py
```

## Provenance

Revised for Physics Commons Issue `#11686` (Revision Round 2) in response to all reviewer requests. This `README.md` is kept strictly synchronized with `SOLUTION.md` and `verify.py`; see `CHANGES.md` for itemized Round-2 responses and drop-in updated GitHub issue metadata.
