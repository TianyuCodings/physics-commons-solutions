# PC-3168: Persistence of thick 3D turbulent diffusion regions versus collapse to plasmoid-dominated layers

# PC-3168: Persistence of Thick 3D Turbulent Diffusion Regions Versus Collapse to Plasmoid-Dominated Layers

## Result

We establish a quantitative analytical and numerical framework—derived directly from the 3D incompressible Reynolds-averaged magnetohydrodynamic (RAMHD) equations, exact open-boundary visco-resistive boundary-layer solutions, full Chebyshev spectral plasmoid stability analysis, and Minimal-$\tau$ Approximation (MTA) anisotropic transport closure—determining when a macroscopic 3D turbulent reconnection layer of half-length $L$ and mean connectivity-change half-thickness $\Delta \gg d_i, \rho_s$ with open inflow/exhaust boundaries persists with a macroscopic, approximately Alfvénic exhaust over multiple global transit times $\tau_A = L/V_A$, and when it instead quenches viscously or collapses into thin current sheets between plasmoids/flux ropes (MHD or kinetic).

The core quantitative results are cleanly separated into **(I) closure-free 3D RAMHD theorems**, **(II) exact numerical solutions of the open-boundary visco-resistive (+ cross-helicity) mean-field MHD boundary-value and stability problems**, and **(III) closure-level anisotropic transport and 4-regime phase-diagram boundaries**:

### I. Closure-Free 3D RAMHD Identities and Reconnection-Rate Bounds
In Alfvén units ($\rho_0 = \mu_0 = 1$) with Reynolds decomposition $\mathbf{u} = \mathbf{U} + \mathbf{u}'$, $\mathbf{b} = \overline{\mathbf{B}} + \mathbf{b}'$, Elsässer fluctuations $\mathbf{z}^\pm = \mathbf{u}' \pm \mathbf{b}'$, turbulent energy $K = \frac{1}{2}\langle |\mathbf{u}'|^2 + |\mathbf{b}'|^2\rangle$, and cross-helicity $W = \langle \mathbf{u}'\cdot\mathbf{b}'\rangle = \sigma_c K$:
1. **Exact Elsässer unification of momentum and magnetic-flux transport:** Defining $Q_{ij} \equiv \langle z^+_i z^-_j \rangle$, the Reynolds–Maxwell stress $R_{ij} \equiv \langle u'_i u'_j - b'_i b'_j \rangle$ and turbulent electromotive force $\mathcal{E}_{t,k} \equiv \epsilon_{kij}\langle u'_i b'_j \rangle$ are identically its symmetric and antisymmetric parts:
   $$R_{ij} = \frac{1}{2}(Q_{ij} + Q_{ji}), \qquad \mathcal{E}_{t,k} = -\frac{1}{2}\epsilon_{kij} Q_{ij},$$
   yielding the **sharp** joint transport ceiling in the reconnection $(x,y)$ plane:
   $$R_{xy}^2 + \mathcal{E}_{t,z}^2 \le 2 K_\perp^2 (1 - \sigma_{c,\perp}^2).$$
2. **Exact complex Cauchy–Schwarz reconnection-rate ceiling:** At any thick turbulent X-line ($\eta |\overline{J}_z| \ll |\mathcal{E}_{t,z}|$), writing $Z_u = u'_x + i u'_y$ and $Z_b = b'_x + i b'_y$ proves
   $$M_R \equiv \frac{|E_0|}{V_A B_0} \le \frac{\sqrt{\langle |\mathbf{u}'_\perp|^2 \rangle \langle |\mathbf{b}'_\perp|^2 \rangle - W_\perp^2}}{V_A^2}\Bigg|_{X\text{-line}} = \frac{\sqrt{4 E_{u,\perp} E_{b,\perp} - W_\perp^2}}{V_A^2}\Bigg|_{X\text{-line}}.$$
   Thus unamplified sub-Alfvénic inflow turbulence ($E_u \approx E_b \approx \frac{1}{2} M_A^2 V_A^2$) cannot sustain a thick-layer rate above $M_A^2$, and strongly Alfvénically aligned turbulence ($|\sigma_c| \to 1$) simultaneously quenches both flux and momentum transport.
3. **Exact open-boundary turbulent energy flush-out law:** Integrating the exact RAMHD $K$-equation over the open half-layer $[0, L] \times [0, \Delta]$ using mass conservation $v_{\mathrm{in}} L = u_{\mathrm{out}} \Delta$ gives the volume-averaged balance
   $$\frac{dK}{dt} = \frac{K_{\mathrm{in}} - K}{\tau_{\mathrm{out}}} + \overline{P}_K - \overline{\varepsilon}_K, \qquad \tau_{\mathrm{out}} \equiv \frac{L}{u_{\mathrm{out}}},$$
   showing that open exhausts flush out internal turbulence on the single-transit timescale $\tau_{\mathrm{out}}$ unless sustained by upstream inflow supply $K_{\mathrm{in}}$ or internal production $\overline{P}_K = -\langle \boldsymbol{\mathcal{E}}_t\cdot\overline{\mathbf{J}} + R_{ij}\partial_j U_i \rangle$.

### II. Exact Numerical Solutions of the Open-Boundary Visco-Resistive (+ Cross-Helicity) Mean-Field MHD Equations
Within a viscosity–diffusivity mean-field description ($\nu_{\mathrm{eff}} = \nu + \nu_t$, $\eta_{\mathrm{eff}} = \eta + \eta_t$, effective turbulent Lundquist number $S_t \equiv L V_A / \eta_{\mathrm{eff}}$, turbulent magnetic Prandtl number $\mathrm{Pr}_{m,t} \equiv \nu_{\mathrm{eff}}/\eta_{\mathrm{eff}}$, and cross-helicity coupling $\gamma = \sigma_c \eta_t$, $\nu_M = \mathrm{Pr}_{m,t}\gamma$):
1. **Exact open-boundary exhaust velocity, thickness, and energy-partition laws** (solving the self-similar 2D visco-resistive MHD boundary-layer BVP retaining both magnetic pressure and magnetic tension across $\mathrm{Pr}_{m,t} \in [10^{-3}, 10^3]$, conservation residual $\le 4\times 10^{-12}$):
   - Inviscid limit ($\mathrm{Pr}_{m,t} \to 0$): $u_{\mathrm{out}}/V_A \to 1.000$, $M_R S_t^{1/2} \to 0.9950$, $\delta_J / \delta_0 \to 1.005$ (where $\delta_0 = L S_t^{-1/2}$ and $\delta_J = B_0 / |\partial_y \overline{B}_x|_0$).
   - High-$\mathrm{Pr}_{m,t}$ exact asymptotes:
     $$\frac{u_{\mathrm{out}}}{V_A} \sim 1.173\,\mathrm{Pr}_{m,t}^{-1/2} \;\;(c_\nu = 0.727), \qquad M_R S_t^{1/2} \sim 1.513\,\mathrm{Pr}_{m,t}^{-1/4}, \qquad \frac{\delta_J}{\delta_0} \sim 0.661\,\mathrm{Pr}_{m,t}^{+1/4}.$$
     Notice that the self-consistent current sheet is **34% thinner** than Park et al. (1984)'s heuristic $\mathrm{Pr}_m^{1/4}$ estimate, and the single-layer reconnection rate scales as $\mathrm{Pr}_{m,t}^{-1/4}$ (not $\mathrm{Pr}_{m,t}^{-1/2}$).
   - **Sharp exhaust-quenching thresholds:** Turbulent viscous dissipation overtakes exhaust kinetic-energy flux ($f_{\mathrm{KE}} \equiv \mathrm{KE}_{\mathrm{out}}/W_{\mathrm{mag}} = 0.50$) at **$\mathrm{Pr}_{m,t} = 2.5639$**, and the exhaust drops below half-Alfvénic ($u_{\mathrm{out}}/V_A = 0.50$) at **$\mathrm{Pr}_{m,t} = 3.5723$**. At isotropic equipartition ($\mathrm{Pr}_{m,t} = 1.4$), $u_{\mathrm{out}}/V_A = 0.6525$ and $f_{\mathrm{KE}} = 62.6\%$.
   - **Quadrupole cross-helicity jet restoration:** Self-generated outward-Alfvénic quadrupole cross-helicity ($\sigma_c = \sigma_0 X \tanh Y$ with $\sigma_0 < 0$ in the first quadrant) directly opposes turbulent viscous drag, boosting $u_{\mathrm{out}}/V_A$ by **$+17.2\%$** at $\mathrm{Pr}_{m,t} = 1.4$ ($\sigma_0 = -0.6$) and **$+69.3\%$** at $\mathrm{Pr}_{m,t} = 10$ ($\sigma_0 = -0.6$).
2. **Exact numerical plasmoid-collapse threshold $S_{t,c}(\mathrm{Pr}_{m,t})$** (Chebyshev spectral solution of the full 6th-order visco-resistive linearized MHD eigenvalue problem on the exact self-consistent equilibrium, converged to $1.2\times 10^{-9}$–$1.4\times 10^{-6}$ between $N=80$ and $N=110$):
   - **Non-monotonic stability boundary at moderate $\mathrm{Pr}_{m,t} \sim O(1)$:** Because viscosity slows the exhaust ($-34\%$ by $\mathrm{Pr}_{m,t}=1.4$) faster than it widens the sheet ($+1.8\%$) or damps tearing, the disruption threshold ($\Lambda_c \equiv \gamma_{\max}/\Gamma_{\mathrm{out}} = 5.0$) **drops by $14.9\%$** from $S_{c0} = 13\,133$ ($\mathrm{Pr}_{m,t} \to 0$) to a **minimum $S_{t,c} = 11\,172$ at $\mathrm{Pr}_{m,t} = 1.0$** ($11\,288$ at $\mathrm{Pr}_{m,t}=1.4$). The identical non-monotonic dip is confirmed by the exact time-integrated stretching-wavepacket amplification criterion $\mathcal{A} = \max_{k_0}\int_0^{\tau_{\mathrm{out}}} \gamma(k_0 e^{-\Gamma_{\mathrm{out}} t})\,dt = 5.0$ ($S_{c0} = 14\,747 \to S_{t,c,\min} = 12\,668$ at $\mathrm{Pr}_{m,t} = 1.0$) and with explicit inflow advection ($10\,347 \to 9\,989$ at $\mathrm{Pr}_{m,t} = 0.1$).
   - **Factor-of-3 downward revision at high $\mathrm{Pr}_{m,t}$ relative to Comisso & Grasso (2016) / Loureiro et al. (2013):** Because $\delta_J/\delta_0 \to 0.661\,\mathrm{Pr}^{1/4}$ and $\epsilon_c \equiv \delta_J/L$ rises modestly from $0.00877$ ($\mathrm{Pr}\to 0$) to $0.00998$ ($\mathrm{Pr}=100$),
     $$S_{t,c}(\mathrm{Pr}_{m,t}) \;\xrightarrow{\mathrm{Pr}_{m,t}\gg 1}\; 0.338\, S_{c0}\, \mathrm{Pr}_{m,t}^{1/2} \quad (0.506\,S_{c0}\,\mathrm{Pr}_{m,t}^{1/2}\;\text{with inflow advection}),$$
     which is **$2\text{--}3\times$ more plasmoid-unstable** than the heuristic $S_{c0}(1 + \mathrm{Pr}_{m,t})^{1/2}$ formula. Correspondingly, the collisionless kinetic collapse threshold $S_{\mathrm{kin}}/\Lambda_i = \epsilon_c(\mathrm{Pr}_m) S_c(\mathrm{Pr}_m)$ equals $106.8$ at $\mathrm{Pr}_m = 1$ ($24\%$ below CG16's $141.4$) and $445.5$ at $\mathrm{Pr}_m = 100$ ($2.26\times$ below CG16's $1005.0$).
   - **Cross-helicity destabilization at high $\mathrm{Pr}_{m,t}$:** Uniform net cross-helicity $\sigma_c$ preserves purely real tearing growth and cancels viscous suppression at $\mathrm{Pr}_{m,t} = 10$ ($S_t = 10^5$), boosting $\gamma$ by **$+19.9\%$** at $\sigma_c = 0.5$ and **$+49.8\%$** at $\sigma_c = 0.85$ (converged to $1.7\times 10^{-6}$).

### III. Closure-Level Anisotropic $\mathrm{Pr}_{m,t}$ and Unified 4-Regime Persistence-vs-Collapse Diagram
Under the 3D incompressible MHD Minimal-$\tau$ linear-response closure (explicitly stated in the Derivation) for axisymmetric eddies of aspect ratio $\chi \equiv k_\parallel/k_\perp \in (0, 1]$ aligned with a local mean field at guide-field ratio $b_g \equiv B_g/\overline{B}_x = \tan\theta$ and magnetic-to-kinetic turbulent energy ratio $r_M \equiv E_b/E_u$:
1. **Closed-form anisotropic $\mathrm{Pr}_{m,t}(\chi, b_g, r_M)$** in terms of elementary integrals $I_1(\chi), I_2(\chi)$:
   - Isotropic ($\chi = 1$, $\tau_c \propto k^{-\alpha_\tau}$): $\mathrm{Pr}_{m,t}(\alpha_\tau, r_M) = \frac{4+\alpha_\tau}{10} + (1 - \frac{\alpha_\tau}{10}) r_M$, identically equal to $7/5 = 1.400$ at equipartition ($r_M = 1$) for all $\alpha_\tau$, with exact pointwise invariance $\nu_M/\gamma \equiv \mathrm{Pr}_{m,t}|_{r_M=1}$ and $\gamma/\eta_t|_{r_M=1} \equiv \sigma_c$.
   - **Anti-parallel / reconnecting-field-aligned ($\chi_x = k_x/k_\perp \ll 1$, LV99 geometry):** Rapid pressure vanishes, $\eta_t$ is unquenched, and at $r_M = 1$,
     $$\mathrm{Pr}_{m,t}^{(x)}(\chi_x) = 3 - 2\frac{I_2(\chi_x)}{I_1(\chi_x)} \in [1, 7/5] \;\xrightarrow{\chi_x \to 0}\; 1.000 < 2.564,$$
     **always permitting a macroscopic Alfvénic exhaust** ($u_{\mathrm{out}}/V_A \in [0.65, 0.70]$).
   - **Guide-field-aligned ($\chi_z = k_z/k_\perp \ll 1$, strong guide field or near neutral plane $\overline{B}_x \to 0$):** Rapid-pressure + Lorentz backreaction quenches $\eta_t \to 2\chi_z^2(\ln(2/\chi_z)-1)\tau_c E_u$ while Maxwell stress sustains $\nu_t \to \frac{1}{2}\tau_c E_b > 0$, causing $\mathrm{Pr}_{m,t}$ to diverge:
     $$\mathrm{Pr}_{m,t}^{(z)}(\chi_z)\Big|_{r_M=1} = 1 + \frac{I_2(\chi_z)}{4(1 - I_1(\chi_z))} \;\sim\; \frac{1}{4\chi_z^2(\ln(2/\chi_z) - 1)} \to \infty.$$
     At general $b_g$ and $\chi \ll 1$ ($r_M=1$), $\mathrm{Pr}_{m,t} \approx \frac{1 + \frac{1}{2}b_g^2}{1 + 2\chi^2(\ln(2/\chi)-1)b_g^2}$ crosses the exhaust-quenching thresholds $2.564$ and $3.572$ at $b_g \approx 1.77$ and $2.27$ (for $\chi = 0.1$: $b_g = 1.89$ and $2.57$). Furthermore, for magnetically dominated turbulence ($r_M > 1$), **$\eta_t$ turns negative** (anti-diffusive current-sheet collapse) whenever $I_1(\chi_z) > \frac{2(1+r_M)}{1+3r_M}$ ($\chi_z < 0.289$ at $r_M = 1.5$; $\chi_z < 0.420$ at $r_M = 2.0$).
2. **Necessary and sufficient conditions for a persistent thick Alfvénic TDR (Regime I) vs. Regimes II–IV** under upstream-driven Goldreich–Sridhar turbulence ($M_A = u_{\mathrm{in}}/V_A < 1$, injection scale $\ell_{\mathrm{inj}} < L$, yielding $S_t = (L/\ell_{\mathrm{inj}})/(c_\eta M_A^4)$):
   - **Regime I (Persistent Thick Alfvénic TDR, $\Delta \gg d_i$):** Requires ALL four conditions simultaneously:
     1. *Mean-field plasmoid stability:* $S_t < S_{t,c}(\mathrm{Pr}_{m,t}) \iff M_A > M_{A,\mathrm{crit}}^{\mathrm{plasm}} = \left[\frac{L/\ell_{\mathrm{inj}}}{c_\eta(\chi, b_g, r_M)\, S_{t,c}(\mathrm{Pr}_{m,t})}\right]^{1/4}$;
     2. *Exhaust-jet survival:* $\mathrm{Pr}_{m,t} < 2.564$ ($f_{\mathrm{KE}} > 0.5$) / $\mathrm{Pr}_{m,t} < 3.572$ ($u_{\mathrm{out}} > 0.5 V_A$), requiring weak-to-moderate guide field ($b_g \lesssim 1.8\text{--}2.3$);
     3. *Macroscopic scale separation from ion kinetic scales:* $\Lambda_i \equiv L/d_i \gg \max\!\left(\frac{\Delta_{\min}/d_i}{\epsilon_c(\mathrm{Pr}_{m,t})},\, \frac{10}{M_R M_A^2}\right) \sim 10^3$;
     4. *Dispersion dominance & bistability window:* Generalizing Russell (2024)'s Alfvén horizon to finite viscosity, $\lambda_\parallel = \frac{\sqrt{1+b_g^2}}{\hat{u}_{\mathrm{out}}(\mathrm{Pr})}\, l$, gives a microscopic flux-rope destruction threshold $M_{A,\mathrm{crit}}^{\mathrm{disp}} = \left[\frac{3 \epsilon_c^{2/3}\hat{u}_{\mathrm{out}}}{\sqrt{1+b_g^2}}\right]^{3/4} \left(\frac{S}{S_c}\frac{\ell_{\mathrm{inj}}}{L}\right)^{1/4}$. For $M_{A,\mathrm{crit}}^{\mathrm{plasm}} < M_A < M_{A,\mathrm{crit}}^{\mathrm{disp}}$, the layer is **bistable**: an initially thick turbulent layer persists as a thick TDR while an initially thin laminar sheet collapses into coherent flux ropes.
   - **Regime II (Viscously Quenched Broad Diffusion):** $S_t < S_{t,c}(\mathrm{Pr}_{m,t})$ but $\mathrm{Pr}_{m,t} \gtrsim 3.57$ (strong guide field / quasi-2D anisotropy), choking the exhaust to $u_{\mathrm{out}} < 0.5 V_A$.
   - **Regime III (Collapse to MHD Plasmoid / Flux-Rope Sub-Sheets):** $S_t > S_{t,c}(\mathrm{Pr}_{m,t})$ (including unforced open-boundary layers where exhaust flush-out depletes initial turbulence on $\tau_{\mathrm{out}}$), OR guide-field negative diffusivity ($\eta_t < 0$ at $r_M > 1$), OR thin initial sheets below $M_{A,\mathrm{crit}}^{\mathrm{disp}}$, with $S < S_{\mathrm{kin}}$.
   - **Regime IV (Collapse to Ion-Kinetic / Hall Thin Sheets):** $\Lambda_i \lesssim 10^2\text{--}10^3$ (no MHD inertial range above $d_i$) or collapsed sub-sheets reaching $S \ge S_{\mathrm{kin}} = \epsilon_c(\mathrm{Pr}_m) S_c(\mathrm{Pr}_m) \Lambda_i$.

## Claim

partial result

## Which open part

This addresses the core open questions posed in Ji et al. (2022, `arXiv:2202.09004`, Sec. "Influence of magnetic turbulence") and restated in Liu et al. (2024/2025, `arXiv:2406.00875`, Sec. 5), consolidated under PC-3168 (merged with PC-2652):
1. Determining quantitative, equation-based conditions under which an initially thick 3D turbulent layer ($\Delta \gg d_i, \rho_s$) with open inflow/exhaust boundaries and upstream-driven turbulence sustains a macroscopic, approximately Alfvénic exhaust over multiple $\tau_A$ versus collapsing into thinner plasmoid/flux-rope-dominated sheets;
2. Quantifying how turbulent momentum transport versus magnetic-flux transport—explicitly including the effective turbulent magnetic Prandtl number $\mathrm{Pr}_{m,t} = \nu_t/\eta_t$, residual energy $E_b/E_u$, cross-helicity $\sigma_c$, and guide-field/spectral anisotropy—governs both exhaust-jet formation and secondary plasmoid stability.

It is honestly classified as a **partial result** because: (i) the anisotropic transport coefficients $(\eta_t, \nu_t, \mathrm{Pr}_{m,t})$ rely on the Minimal-$\tau$ linear-response closure rather than an exact closure-free proof of nonlinear 3D MHD/kinetic turbulence; (ii) the stability analysis is performed on the mean-field visco-resistive MHD equations rather than direct fully nonlinear 3D kinetic/MHD simulations with open boundaries at $L/d_i \gg 10^3$ and $S \gg 10^6$; and (iii) compressibility and Hall/kinetic dispersion inside the turbulent cascade are treated only through scale-separation thresholds rather than a full kinetic closure.

## Derivation

### 1. Exact Closure-Free 3D RAMHD Identities and Open-Boundary Conservation Laws

Start from the exact 3D incompressible visco-resistive MHD equations in Alfvén units ($\rho_0 = \mu_0 = 1$):
$$\partial_t \mathbf{u} + \nabla\cdot(\mathbf{u}\mathbf{u} - \mathbf{b}\mathbf{b}) = -\nabla p_{\mathrm{tot}} + \nu\nabla^2\mathbf{u}, \qquad \partial_t \mathbf{b} = \nabla\times(\mathbf{u}\times\mathbf{b} - \eta\mathbf{j}), \qquad \nabla\cdot\mathbf{u} = \nabla\cdot\mathbf{b} = 0,$$
with $p_{\mathrm{tot}} = p + \frac{1}{2}b^2$ and $\mathbf{j} = \nabla\times\mathbf{b}$. Applying Reynolds averaging $\mathbf{u} = \mathbf{U} + \mathbf{u}'$, $\mathbf{b} = \overline{\mathbf{B}} + \mathbf{b}'$ (averaging over the invariant out-of-plane coordinate $z$ and multiple transit times $T \gg \tau_A$) yields the exact mean-field equations:
$$\partial_t \mathbf{U} + (\mathbf{U}\cdot\nabla)\mathbf{U} = -\nabla P_* + (\overline{\mathbf{B}}\cdot\nabla)\overline{\mathbf{B}} + \nu\nabla^2\mathbf{U} - \nabla\cdot\mathbf{R},$$
$$\partial_t \overline{\mathbf{B}} = \nabla\times(\mathbf{U}\times\overline{\mathbf{B}} + \boldsymbol{\mathcal{E}}_t - \eta\overline{\mathbf{J}}),$$
where $P_* = \overline{p} + \frac{1}{2}\overline{B}^2 + \frac{1}{2}\langle b'^2\rangle$, $R_{ij} \equiv \langle u'_i u'_j - b'_i b'_j \rangle$, and $\mathcal{E}_{t,k} \equiv \epsilon_{kij}\langle u'_i b'_j \rangle$.

**Proof of Elsässer unification & sharp bounds.** Writing $u'_i = \frac{1}{2}(z^+_i + z^-_i)$ and $b'_i = \frac{1}{2}(z^+_i - z^-_i)$ gives pointwise identities
$$u'_i u'_j - b'_i b'_j = \frac{1}{2}(z^+_i z^-_j + z^-_i z^+_j), \qquad u'_i b'_j - u'_j b'_i = -\frac{1}{2}(z^+_i z^-_j - z^-_i z^+_j).$$
Averaging proves $R_{ij} = \operatorname{Sym}(Q)_{ij}$ and $\mathcal{E}_{t,k} = -\frac{1}{2}\epsilon_{kij} Q_{ij}$ for $Q_{ij} = \langle z^+_i z^-_j \rangle$. In the $(x,y)$ reconnection plane, $R_{xy} = \frac{1}{2}(Q_{xy} + Q_{yx})$ and $\mathcal{E}_{t,z} = -\frac{1}{2}(Q_{xy} - Q_{yx})$, hence by Cauchy–Schwarz:
$$R_{xy}^2 + \mathcal{E}_{t,z}^2 = \frac{1}{2}(Q_{xy}^2 + Q_{yx}^2) \le \frac{1}{2}\left(\langle (z^+_x)^2\rangle\langle (z^-_y)^2\rangle + \langle (z^+_y)^2\rangle\langle (z^-_x)^2\rangle\right) \le \frac{1}{2}\langle |\mathbf{z}^+_\perp|^2\rangle\langle |\mathbf{z}^-_\perp|^2\rangle = 2 K_\perp^2 (1 - \sigma_{c,\perp}^2),$$
where $K_\perp = \frac{1}{2}\langle |\mathbf{u}'_\perp|^2 + |\mathbf{b}'_\perp|^2\rangle$ and $\sigma_{c,\perp} = W_\perp/K_\perp$. Equality is attained when $\mathbf{z}^+_\perp = (a,0)$ and $\mathbf{z}^-_\perp = (0,b)$.

Next, define complex random variables $Z_u = u'_x + i u'_y$ and $Z_b = b'_x + i b'_y$. Then $\langle Z_u^* Z_b \rangle = \langle u'_x b'_x + u'_y b'_y \rangle + i \langle u'_x b'_y - u'_y b'_x \rangle = W_\perp + i \mathcal{E}_{t,z}$. By complex Cauchy–Schwarz $|\langle Z_u^* Z_b\rangle|^2 \le \langle |Z_u|^2\rangle \langle |Z_b|^2\rangle$:
$$\mathcal{E}_{t,z}^2 + W_\perp^2 \le \langle |\mathbf{u}'_\perp|^2\rangle \langle |\mathbf{b}'_\perp|^2\rangle = 4 E_{u,\perp} E_{b,\perp}.$$
At a thick turbulent X-line ($\mathbf{U} = 0$, $\overline{\mathbf{B}} = 0$, $\eta|\overline{J}_z| \ll |\mathcal{E}_{t,z}|$), the steady out-of-plane reconnection electric field satisfies $E_0 = -\mathcal{E}_{t,z}(0,0)$, yielding $M_R = |E_0|/(V_A B_0) \le \sqrt{4 E_{u,\perp} E_{b,\perp} - W_\perp^2}/V_A^2$. Equality holds whenever $\mathbf{b}'_\perp$ is a constant scaled rotation of $\mathbf{u}'_\perp$.

**Proof of open-boundary turbulent energy flush-out law.** From the exact RAMHD $K$-equation (Yokoi et al. 2014, `arXiv:1401.1498`, Eq. 24),
$$\partial_t K + \nabla\cdot(\mathbf{U} K + \mathbf{T}_K) = P_K - \varepsilon_K, \qquad P_K = -\boldsymbol{\mathcal{E}}_t\cdot\overline{\mathbf{J}} - R_{ij}\partial_j U_i.$$
Integrating over the open quadrant $\Omega_+ = [0, L]\times[0, \Delta]$ with open inflow $U_y(x,\Delta) = -v_{\mathrm{in}}$, open exhaust $U_x(L,y) \sim u_{\mathrm{out}}$, symmetry at $x=0, y=0$, and mass conservation $v_{\mathrm{in}} L = u_{\mathrm{out}} \Delta$ yields
$$\frac{d}{dt}\iint_{\Omega_+} K\,dA = v_{\mathrm{in}} L K_{\mathrm{in}} - u_{\mathrm{out}} \Delta K_{\mathrm{out}} + \iint_{\Omega_+} (P_K - \varepsilon_K)\,dA = u_{\mathrm{out}} \Delta (K_{\mathrm{in}} - K_{\mathrm{out}}) + L\Delta(\overline{P}_K - \overline{\varepsilon}_K).$$
Dividing by area $L\Delta$ and identifying $\tau_{\mathrm{out}} = L/u_{\mathrm{out}}$ yields $\dot{K} = (K_{\mathrm{in}} - K)/\tau_{\mathrm{out}} + \overline{P}_K - \overline{\varepsilon}_K$.

---

### 2. Exact Open-Boundary Visco-Resistive (+ Quadrupole Cross-Helicity) Boundary-Layer Solution

Adopt the general viscosity–diffusivity + cross-helicity constitutive closure for the mean layer:
$$R_{xy} = -\nu_t \partial_y U_x + \nu_M \partial_y \overline{B}_x, \qquad \mathcal{E}_{t,z} = -\eta_t \overline{J}_z + \gamma \overline{\Omega}_z = \eta_t \partial_y \overline{B}_x - \gamma \partial_y U_x,$$
with $\eta_{\mathrm{eff}} = \eta + \eta_t$, $\nu_{\mathrm{eff}} = \nu + \nu_t$, $\mathrm{Pr}_{m,t} = \nu_{\mathrm{eff}}/\eta_{\mathrm{eff}}$, $S_t = L V_A / \eta_{\mathrm{eff}}$, $\gamma = \sigma_c \eta_{\mathrm{eff}}$, and $\nu_M = \mathrm{Pr}_{m,t} \sigma_c \eta_{\mathrm{eff}}$ (the exact equipartition ratio proved in Section 3).

Introduce boundary-layer coordinates $X = x/L \in [0, 1]$, $Y = y/\delta_0$ ($\delta_0 = L S_t^{-1/2}$), $U_x = V_A u(X,Y)$, $U_y = V_A S_t^{-1/2} v(X,Y)$, $\overline{B}_x = B_0 b(X,Y)$, $\overline{B}_y = B_0 S_t^{-1/2} b_y(X,Y)$, and $\tilde{E} = -E_z S_t^{1/2}/(V_A B_0) = M_R S_t^{1/2}$. At leading order in $\Delta/L \ll 1$, cross-sheet force balance yields $P(X,Y) + \frac{1}{2}b(X,Y)^2 = P_\infty + \frac{1}{2}B_{\mathrm{up}}(X)^2$, so the exact $X$-momentum and induction equations are:
$$u\partial_X u + v\partial_Y u = -B_{\mathrm{up}} B'_{\mathrm{up}} + b\partial_X b + b_y \partial_Y b + \mathrm{Pr}_{m,t}\,\partial_Y^2 u - \mathrm{Pr}_{m,t}\,\partial_Y(\sigma_c \partial_Y b),$$
$$u b_y - v b + \partial_Y b - \sigma_c \partial_Y u = \tilde{E}, \qquad \partial_X u + \partial_Y v = 0, \qquad \partial_X b + \partial_Y b_y = 0.$$

For a Syrovatskii/Green open-boundary upstream field $B_{\mathrm{up}}(X) = \sqrt{1 - X^2}$ ($-B_{\mathrm{up}}B'_{\mathrm{up}} = +X$) with separable profile $b(X,Y) = \sqrt{1-X^2}\,g(Y)$, solenoidality fixes $b_y(X,Y) = \frac{X}{\sqrt{1-X^2}} G(Y)$ where $G'(Y) = g(Y)$, $G(0) = 0$. Writing $u(X,Y) = X f'(Y)$, $v(X,Y) = -f(Y)$, and quadrupole cross-helicity $\sigma_c(X,Y) = \sigma_0 X \tanh Y$ (which preserves exact odd-in-$X$, odd-in-$Y$ current-sheet symmetry), the leading-order stagnation/exhaust system is a closed 5th-order BVP with eigenvalue $\tilde{E}$:
$$f g + g' = \tilde{E}, \qquad G' = g,$$
$$(f')^2 - f f'' = \left(1 - g^2 + g' G\right) + \mathrm{Pr}_{m,t}\, f''' - \mathrm{Pr}_{m,t}\,\sigma_0 \frac{d}{dY}\!\left(\tanh Y\, g'\right),$$
subject to 6 boundary conditions: $f(0) = f''(0) = g(0) = G(0) = 0$, $f'(\infty) = 0$, $g(\infty) = 1$.

**Exact integral conservation identities of the BVP** (verified numerically to $10^{-14}$–$10^{-12}$):
1. Multiplying the momentum ODE by $f'(Y)$ and integrating over $[0,\infty)$ (for $\sigma_0 = 0$) gives
   $$\underbrace{\frac{3}{2}\int_0^\infty (f')^3\,dY}_{\mathrm{KE}_{\mathrm{flux}}} + \underbrace{\mathrm{Pr}_{m,t}\int_0^\infty (f'')^2\,dY}_{D_{\mathrm{visc}}} = \underbrace{\int_0^\infty (1 - g^2 + g' G)f'\,dY}_{W_{\mathrm{mag}}}.$$
2. Multiplying the induction ODE by $g'(Y) = \tilde{E} - f g$ and integrating by parts gives
   $$D_\eta \equiv \int_0^\infty (g')^2\,dY = \tilde{E} - \frac{1}{2}\int_0^\infty (1 - g^2) f'\,dY.$$

Solving this BVP across $\mathrm{Pr}_{m,t} \in [10^{-3}, 10^3]$ via `scipy.integrate.solve_bvp` yields:
- Exact high-$\mathrm{Pr}_{m,t}$ scaling constants: $u_{\mathrm{out}}/V_A = f'(0) \sim 1.173\,\mathrm{Pr}_{m,t}^{-1/2}$ ($c_\nu = 0.727$), $\tilde{E} = M_R S_t^{1/2} \sim 1.513\,\mathrm{Pr}_{m,t}^{-1/4}$, and current-sheet half-width $\delta_J/\delta_0 = 1/g'(0) = 1/\tilde{E} \sim 0.661\,\mathrm{Pr}_{m,t}^{+1/4}$;
- Exact jet-quenching thresholds: $f_{\mathrm{KE}} = \mathrm{KE}_{\mathrm{flux}}/W_{\mathrm{mag}} = 0.50$ at $\mathrm{Pr}_{m,t} = 2.5639$, and $u_{\mathrm{out}}/V_A = 0.50$ at $\mathrm{Pr}_{m,t} = 3.5723$;
- In the first quadrant ($x>0, y>0$), $\partial_y U_x < 0$ and $\partial_y \overline{B}_x > 0$, so both cross-helicity production terms in the exact $W$-equation, $P_W = -\boldsymbol{\mathcal{E}}_t\cdot\overline{\boldsymbol{\Omega}} - R_{ij}\partial_j \overline{B}_i = (\eta_t + \nu_t)(\partial_y U_x)(\partial_y \overline{B}_x) < 0$, generate $\sigma_0 < 0$ (outward-propagating Alfvénic correlation $\mathbf{u}' \cdot \mathbf{b}' < 0$). Solving the BVP with $\sigma_0 = -0.6$ confirms $+17.2\%$ jet boost at $\mathrm{Pr}_{m,t}=1.4$ and $+69.3\%$ boost at $\mathrm{Pr}_{m,t}=10$.

---

### 3. Closure-Level Derivation of Anisotropic $\mathrm{Pr}_{m,t}(\chi, b_g, r_M)$ from 3D Incompressible MHD

To determine how $\mathrm{Pr}_{m,t} = \nu_t/\eta_t$ depends on turbulence anisotropy, guide field, and residual energy, we linearize the exact 3D incompressible MHD fluctuation equations around local uniform velocity shear $U_x = S_U y$ ($S_U = -\overline{\Omega}_z$) and magnetic shear $\overline{\mathbf{B}} = (S_B y, 0, B_g)$ ($S_B = -\overline{J}_z$) in Fourier space, retaining rapid-pressure projection $P_{ij}(\hat{\mathbf{k}}) = \delta_{ij} - \hat{k}_i\hat{k}_j$, wavevector shearing $\mathrm{FT}[y\partial_x f] = -k_x \partial_{k_y}\hat{f}$, and Alfvén frequency $\omega_A = \mathbf{k}\cdot\overline{\mathbf{B}}_0$:
$$\partial_t \hat{u}_i - i\omega_A \hat{b}_i = S_U\left[k_x\partial_{k_y}\hat{u}_i + (2\hat{k}_i\hat{k}_x - \delta_{ix})\hat{u}_y\right] - S_B\left[k_x\partial_{k_y}\hat{b}_i + (2\hat{k}_i\hat{k}_x - \delta_{ix})\hat{b}_y\right] + \hat{N}_{u,i},$$
$$\partial_t \hat{b}_i - i\omega_A \hat{u}_i = S_U\left[k_x\partial_{k_y}\hat{b}_i + \delta_{ix}\hat{b}_y\right] - S_B\left[k_x\partial_{k_y}\hat{u}_i + \delta_{ix}\hat{u}_y\right] + \hat{N}_{b,i}.$$

**Closure hypothesis (Minimal-$\tau$ Approximation, MTA):** We model the nonlinear triple-correlation damping of the second-order spectral tensors $U_{ij}(\mathbf{k}) = \langle \hat{u}_i\hat{u}_j^*\rangle$, $B_{ij}(\mathbf{k}) = \langle \hat{b}_i\hat{b}_j^*\rangle$, $C_{ij}(\mathbf{k}) = \langle \hat{u}_i\hat{b}_j^*\rangle$ by a scale-dependent relaxation rate $\tau_c(k)^{-1} \propto k^{\alpha_\tau}$ around a divergence-free axisymmetric background $U^0_{ij} = P_{ij}(\hat{\mathbf{k}}) F_u(k_{\mathrm{eff}})$, $B^0_{ij} = P_{ij}(\hat{\mathbf{k}}) F_b(k_{\mathrm{eff}})$, $C^0_{ij} = P_{ij}(\hat{\mathbf{k}}) F_c(k_{\mathrm{eff}})$, with $k_{\mathrm{eff}}^2 = k_\perp^2 + (k_\parallel/\chi)^2$ and symmetric-midpoint two-point stretching.

Algebraic elimination of the imaginary wave correlations yields the exact wave-damping denominator $(1 + 4\omega_A^2\tau_c^2)^{-1}$ for **both** $R_{xy}(\mathbf{k}) = \operatorname{Re}(\delta U_{xy} - \delta B_{xy})$ and $\mathcal{E}_{t,z}(\mathbf{k}) = \operatorname{Re}(\delta C_{xy} - \delta C_{yx})$. Pointwise in $\mathbf{k}$:
- The wavevector-shearing operator $k_x \partial_{k_y}$ integrates to zero for $\alpha_\tau = 0$ and cancels identically between $U_{xy}$ and $B_{xy}$ at equipartition ($E_u = E_b$) for **all** $\alpha_\tau$.
- Pointwise operator identities $\eta_u(\mathbf{k}) + \eta_b(\mathbf{k}) \equiv 2\gamma_W(\mathbf{k})$ and $\nu_u(\mathbf{k}) + \nu_b(\mathbf{k}) \equiv 2\nu_{M,W}(\mathbf{k})$ prove that at equipartition ($r_M = E_b/E_u = 1$), **for every anisotropy $\chi$, guide field $b_g$, spectral slope $\alpha_\tau$, and Alfvén frequency $\omega_A\tau_c$**:
  $$\frac{\nu_M}{\gamma} \equiv \mathrm{Pr}_{m,t}\Big|_{r_M=1}, \qquad \frac{\gamma}{\eta_t}\Big|_{r_M=1} \equiv \sigma_c, \qquad \det\mathsf{D}_t = \nu_t\eta_t - \nu_M\gamma = \mathrm{Pr}_{m,t}\,\eta_t^2(1 - \sigma_c^2) \ge 0.$$

At $\omega_A\tau_c \ll 1$ and $\alpha_\tau = 0$, changing variables to $q_\parallel = k_\parallel/\chi$, $q_\perp = k_\perp$ reduces all 3D integrals to two exact elementary integrals ($e = \sqrt{1 - \chi^2}$, $A(\chi) = e^{-1}\operatorname{arctanh} e$):
$$I_1(\chi) = \int_0^1 \frac{1-\mu^2}{1 - e^2\mu^2}\,d\mu = \frac{1 - \chi^2 A(\chi)}{1-\chi^2}, \qquad I_2(\chi) = \int_0^1 \frac{(1-\mu^2)^2}{(1 - e^2\mu^2)^2}\,d\mu = \frac{1 - 2\chi^2 A(\chi) + \frac{1}{2}\chi^2(1 + \chi^2 A(\chi))}{(1-\chi^2)^2},$$
with $I_1(1) = 2/3$, $I_2(1) = 8/15$, and small-$\chi$ expansion $I_1(\chi) = 1 - \chi^2(\ln(2/\chi)-1) + O(\chi^4\ln\chi)$. Because $\hat{\mathbf{y}}$ is orthogonal to both $\hat{\mathbf{x}}$ and $\hat{\mathbf{z}}$, tilting the eddy symmetry axis along $\hat{\mathbf{e}}_\parallel = \cos\theta\,\hat{\mathbf{x}} + \sin\theta\,\hat{\mathbf{z}}$ ($\tan\theta = b_g = B_g/\overline{B}_x$) gives an exact convex combination in $(\cos^2\theta, \sin^2\theta) = (\frac{1}{1+b_g^2}, \frac{b_g^2}{1+b_g^2})$:
$$\frac{\eta_t}{\tau_c E_u} = \frac{1}{1+b_g^2}\!\left[\left(1 - \frac{1}{2}I_1\right) + \left(\frac{3}{2}I_1 - 1\right)r_M\right] + \frac{b_g^2}{1+b_g^2}\!\left[\left(1 - \frac{1}{2}I_1\right) + \left(1 - \frac{3}{2}I_1\right)r_M\right],$$
$$\frac{\nu_t}{\tau_c E_u} = \frac{1}{1+b_g^2}\!\left[\left(\frac{7}{2}I_1 - 2 I_2 - 1\right) + \left(1 - \frac{1}{2}I_1\right)r_M\right] + \frac{b_g^2}{1+b_g^2}\!\left[\left(1 - \frac{3}{2}I_1 + \frac{1}{2}I_2\right) + \left(1 - \frac{1}{2}I_1\right)r_M\right].$$

Key exact consequences:
- **Isotropic ($\chi = 1$, arbitrary $\alpha_\tau$):** $\mathrm{Pr}_{m,t} = \frac{4+\alpha_\tau}{10} + (1 - \frac{\alpha_\tau}{10}) r_M$, recovering $7/5 = 1.4$ (Yoshizawa 1990; Yokoi et al. 2014) at $r_M = 1$ and $2/5$ in the kinematic limit $r_M \to 0$.
- **Reconnecting-field alignment ($b_g = 0$, $\chi_x \to 0$, LV99 geometry):** $\eta_t \to \frac{1}{2}\tau_c(E_u + E_b)$ and $\nu_t \to \frac{1}{2}\tau_c(E_u + E_b)$, so $\mathrm{Pr}_{m,t}^{(x)} = 3 - 2 I_2/I_1 \to 1.000$ for all $r_M$.
- **Guide-field alignment ($b_g \to \infty$, $\chi_z \to 0$, or near the neutral plane $\overline{B}_x = 0$ for any $B_g \neq 0$):** $\eta_b = 1 - \frac{3}{2}I_1(\chi_z) \to -\frac{1}{2} < 0$ (exact 3D-to-2D magnetic-diffusivity quenching), whereas $\nu_b = 1 - \frac{1}{2}I_1 \to +\frac{1}{2} > 0$, giving $\mathrm{Pr}_{m,t}^{(z)}|_{r_M=1} = 1 + \frac{I_2}{4(1-I_1)} \sim [4\chi_z^2(\ln(2/\chi_z)-1)]^{-1} \to \infty$, and **$\eta_t < 0$ (anti-diffusive collapse)** for $r_M > 1$ whenever $I_1(\chi_z) > \frac{2(1+r_M)}{1+3r_M}$.
- Direct numerical quadrature at critical balance ($\omega_A \tau_c = 1$) confirms the same dichotomy is even stronger: $\mathrm{Pr}_{m,t}^{(x)}(0.05) = 1.005$ versus $\mathrm{Pr}_{m,t}^{(z)}(0.05) = 88.66$.

---

### 4. Exact Full Visco-Resistive (+ Inflow + Stretching + Cross-Helicity) Linearized Plasmoid Stability

Linearizing the 2D mean-field visco-resistive MHD equations around the exact self-consistent Module 2 equilibrium $\overline{B}_x(Y) = B_0 \operatorname{sgn}(Y) g(|Y|)$, $U_y(Y) = -V_A S_t^{-1/2} \operatorname{sgn}(Y) f(|Y|)$ with perturbations $\psi_1 = \Psi(Y) e^{i k x + \gamma t}$, $\phi_1 = -i\Phi(Y) e^{i k x + \gamma t}$, normalized wavenumbers $K = k L$, $K_Y = K S_t^{-1/2}$, growth rate $\hat{\gamma} = \gamma L/V_A$, and operator $\mathcal{L} \equiv \partial_Y^2 - K_Y^2$, yields the exact 6th-order generalized eigenvalue problem:
$$\hat{\gamma}\Psi = \mathcal{L}\Psi - K B_0(Y)\Phi + \left[f(Y)\partial_Y\Psi - i\sigma_c \mathcal{L}\Phi\right],$$
$$\hat{\gamma}\mathcal{L}\Phi = K B_0(Y)\mathcal{L}\Psi - K B_0''(Y)\Psi + \mathrm{Pr}_{m,t}\,\mathcal{L}^2\Phi + \left[f(Y)\partial_Y(\mathcal{L}\Phi) - 2\hat{u}_{\mathrm{out}} K_Y^2 \Phi + i\mathrm{Pr}_{m,t}\sigma_c \mathcal{L}^2\Psi\right],$$
where bracketed terms represent exact inflow advection/stretching and uniform cross-helicity coupling. We discretize $Y \in (-\infty, \infty)$ using the algebraically mapped Chebyshev grid $Y(\xi) = L_{\mathrm{map}}\xi/\sqrt{1-\xi^2}$ (automatically enforcing decay at $\pm\infty$), explicitly folding onto tearing parity ($\Psi$ even, $\Phi$ odd) for $\sigma_c = 0$ and solving the full mixed-parity complex matrix for $\sigma_c \neq 0$.

Three disruption criteria are evaluated across $\mathrm{Pr}_{m,t} \in [0.005, 100]$:
1. **Fixed-$K$ growth vs. exhaust advection:** $\gamma_{\max}(S_t, \mathrm{Pr}_{m,t})/\Gamma_{\mathrm{out}}(\mathrm{Pr}_{m,t}) = \Lambda_c = 5.0$ (where $\Gamma_{\mathrm{out}} = f'(0) V_A/L$ is the exact Module 2 exhaust rate, calibrating $S_{c0} = 13\,133 \sim 10^4$ at $\mathrm{Pr}_{m,t} \to 0$);
2. **Exact inflow-advected eigenvalue** retaining $f(Y)\partial_Y$ and $-2\hat{u}_{\mathrm{out}}K_Y^2\Phi$ directly;
3. **Exact time-integrated stretching-wavepacket amplification** along $K(t) = K_0 e^{-\Gamma_{\mathrm{out}} t}$ over one exhaust transit time $\tau_{\mathrm{out}} = \Gamma_{\mathrm{out}}^{-1}$:
   $$\mathcal{A}(S_t, \mathrm{Pr}_{m,t}) = \max_{K_0} \int_0^{\tau_{\mathrm{out}}} \gamma\!\left(K_0 e^{-\Gamma_{\mathrm{out}} t}; S_t, \mathrm{Pr}_{m,t}\right) dt = \frac{1}{\Gamma_{\mathrm{out}}}\max_{u_0}\int_{u_0 - 1}^{u_0} \gamma(e^u)\,du = 5.0.$$

All three criteria independently exhibit: (i) a **non-monotonic dip** in $S_{t,c}(\mathrm{Pr}_{m,t})$ near $\mathrm{Pr}_{m,t} \approx 0.1\text{--}1.0$, driven by the rapid initial decline in $\Gamma_{\mathrm{out}}$ while $\delta_J/\delta_0$ remains nearly flat ($1.005 \to 1.011$ at $\mathrm{Pr}_{m,t}=1$); (ii) a high-$\mathrm{Pr}_{m,t}$ ratio $S_{t,c}/(S_{c0}\sqrt{1+\mathrm{Pr}_{m,t}}) = 0.338$ (0.506 with inflow), quantitatively accounted for by $(0.661)^2 \times (0.00877/0.00998)^2 = 0.337$; and (iii) strong cross-helicity tearing destabilization at high $\mathrm{Pr}_{m,t}$ ($+49.8\%$ at $\sigma_c = 0.85$, $\mathrm{Pr}_{m,t}=10$) because the cross-helicity off-diagonal coupling reduces the smaller eigenvalue of $\mathsf{D}_t$ as $(1-\sigma_c^2)$.

---

### 5. Unified 4-Regime Persistence-vs-Collapse Boundaries & Visco-Resistive Alfvén Horizon

For upstream-driven sub-Alfvénic Goldreich–Sridhar turbulence ($M_A = u_{\mathrm{in}}/V_A < 1$, injection scale $\ell_{\mathrm{inj}} < L$), strong turbulence begins at perpendicular scale $\ell_{\mathrm{tr}} = \ell_{\mathrm{inj}} M_A^2$ with velocity $u_{\mathrm{tr}} = M_A^2 V_A$ and turnover time $\tau_{\mathrm{tr}} = \ell_{\mathrm{inj}}/V_A$, yielding effective turbulent diffusivity $\eta_t^{\mathrm{GS}} = c_\eta(\chi, b_g, r_M) u_{\mathrm{tr}}\ell_{\mathrm{tr}} = c_\eta M_A^4 V_A \ell_{\mathrm{inj}}$ and effective Lundquist number
$$S_t = \frac{L V_A}{\eta_t^{\mathrm{GS}}} = \frac{L/\ell_{\mathrm{inj}}}{c_\eta(\chi, b_g, r_M)\, M_A^4}.$$
In the inviscid limit this recovers Lazarian & Vishniac (1999)'s $L > \ell_{\mathrm{inj}}$ scaling $M_R = \Delta/L \propto M_A^2(\ell_{\mathrm{inj}}/L)^{1/2}$, and now generalizes it to arbitrary $\mathrm{Pr}_{m,t}$ via Module 2 ($\Delta/L = \hat{\delta}_J(\mathrm{Pr}_{m,t}) S_t^{-1/2}$, $M_R = \tilde{E}(\mathrm{Pr}_{m,t}) S_t^{-1/2}$, $u_{\mathrm{out}}/V_A = \hat{u}_{\mathrm{out}}(\mathrm{Pr}_{m,t})$). Requiring $S_t < S_{t,c}(\mathrm{Pr}_{m,t})$ directly gives $M_{A,\mathrm{crit}}^{\mathrm{plasm}}$.

To test whether coherent microscopic flux ropes can survive inside a turbulent layer of microscopic Lundquist number $S = L V_A/\eta \gg S_t$, we generalize Russell (2024, `arXiv:2406.16149`) to finite viscosity. A marginally stable visco-resistive sub-sheet has half-length $l = (S_c(\mathrm{Pr})/S)L$, thickness $d = \epsilon_c(\mathrm{Pr}) l$, and slowed exhaust speed $u_{\mathrm{out}} = \hat{u}_{\mathrm{out}}(\mathrm{Pr}) V_A$, extending the plasma residence time to $\tau_{\mathrm{life}} = l/u_{\mathrm{out}}$ while Alfvén waves still travel along $B_{\mathrm{tot}} = B_0\sqrt{1+b_g^2}$ at $v_{A,\mathrm{tot}} = \sqrt{1+b_g^2}\,V_A$. Thus the visco-resistive Alfvén horizon expands to
$$\lambda_\parallel(\mathrm{Pr}, b_g) = \frac{\sqrt{1+b_g^2}}{\hat{u}_{\mathrm{out}}(\mathrm{Pr})}\, l.$$
Comparing $\lambda_\parallel$ with Russell's GS95 coherence length $s^*(d) = 3\ell_{\mathrm{inj}}^{1/3} d^{2/3}/M_A^{4/3}$ gives the flux-rope dispersion threshold $s^*(d) < \lambda_\parallel \iff M_A > M_{A,\mathrm{crit}}^{\mathrm{disp}}$. Evaluated instead at the macro-scale thickness $\delta_0 = \Delta$ of an *initially thick* turbulent layer ($\lambda_{\parallel,\mathrm{TDR}} = \frac{\sqrt{1+b_g^2}}{\hat{u}_{\mathrm{out}}(\mathrm{Pr}_{m,t})} L$), $M_A$ cancels identically, yielding $3 c_\eta^{1/3}\hat{\delta}_J^{2/3}(\ell_{\mathrm{inj}}/L)^{2/3} < \sqrt{1+b_g^2}/\hat{u}_{\mathrm{out}}$ (automatically satisfied for $\ell_{\mathrm{inj}}/L \lesssim 0.25$). Hence the window $M_{A,\mathrm{crit}}^{\mathrm{plasm}} < M_A < M_{A,\mathrm{crit}}^{\mathrm{disp}}$ is **bistable**: an initially thick turbulent layer persists, whereas an initially thin laminar sheet fragments into locally coherent flux ropes.

Finally, for a collisionless plasma with ion scale $d_i$ (or $\rho_s$), sustaining a thick MHD-inertial TDR ($\Delta \gg d_i$ and $\ell_{\mathrm{tr}} = \ell_{\mathrm{inj}} M_A^2 \gg d_i$ with $\ell_{\mathrm{inj}} \lesssim \Delta$) requires $L/d_i \gg \max((\Delta_{\min}/d_i)/\epsilon_c, 10/(M_R M_A^2)) \sim 10^3$; when collapsed to plasmoids, secondary sheets hit kinetic scales at $S \ge S_{\mathrm{kin}} = \epsilon_c(\mathrm{Pr}_m) S_c(\mathrm{Pr}_m) L/d_i$.

## Verification

`verify.py` (Python 3 using only standard library, `numpy`, and `scipy`; offline, deterministic, runtime **14.39 s**, exit code `0`) independently verifies all five parts:
1. **Part 1 (Closure-free bounds):** Tests 200 random 3D correlated turbulent ensembles (4000 samples each) plus exact saturation constructions. Verifies $|R - \operatorname{Sym}(Q)| \le 4.92\times 10^{-15}$, $|\boldsymbol{\mathcal{E}}_t + \frac{1}{2}\epsilon:Q| \le 5.13\times 10^{-15}$, and both Cauchy–Schwarz bounds with exact saturation `1.000000000000`.
2. **Part 2 (Open-boundary BVP):** Solves the 5th-order visco-resistive BVP across 17 values of $\mathrm{Pr}_{m,t} \in [10^{-3}, 10^3]$, verifying both exact momentum-work and magnetic-dissipation conservation identities to $\le 4.00\times 10^{-12}$, locating $\mathrm{Pr}_{m,t}^{(f_{\mathrm{KE}}=0.5)} = 2.56389$ and $\mathrm{Pr}_{m,t}^{(u_{\mathrm{out}}=0.5)} = 3.57230$, asymptotic constants $u_{\mathrm{out}}\mathrm{Pr}^{1/2} = 1.17289$, $\tilde{E}\mathrm{Pr}^{1/4} = 1.51257$, $\delta_J\mathrm{Pr}^{-1/4} = 0.66112$, and quadrupole cross-helicity boosts ($+17.22\%$ at $\mathrm{Pr}_{m,t}=1.4$, $+69.27\%$ at $\mathrm{Pr}_{m,t}=10$ for $\sigma_0=-0.6$).
3. **Part 3 (Anisotropic MTA closure):** Verifies closed-form $I_1(\chi), I_2(\chi)$ against `scipy.integrate.quad` ($<10^{-12}$) and 3D Gauss–Legendre spherical quadrature ($4.82\times 10^{-7}$), verifies exact equipartition invariance ($\nu_M/\gamma \equiv \mathrm{Pr}_{m,t}$ and $\alpha_\tau$-independence to $2.22\times 10^{-16}$), computes critical guide fields ($b_g = 1.894, 2.567$ at $\chi=0.1$; $1.769, 2.268$ as $\chi\to 0$), negative-diffusivity collapse thresholds $\chi_{z,\mathrm{crit}}(r_M)$, and critical-balance ($\omega_A\tau_c=1$) Prandtl numbers (`1.005` for `axis='x'` vs `88.664` for `axis='z'` at $\chi=0.05$).
4. **Part 4 (Chebyshev spectral stability):** Verifies grid convergence $N=80$ vs $N=110$ to $1.17\times 10^{-9}$ ($\mathrm{Pr}=0.005$), $3.29\times 10^{-7}$ ($\mathrm{Pr}=1.4$), and $1.43\times 10^{-6}$ ($\mathrm{Pr}=100$); reproduces the full $S_{t,c}(\mathrm{Pr}_{m,t})$ tables under fixed-$K$, inflow-advected, and stretching-wavepacket ($\mathcal{A}=5$) criteria; verifies cross-helicity destabilization at $\mathrm{Pr}=10$ ($N=72$ vs $N=104$ error $\le 1.74\times 10^{-6}$, $+49.80\%$ boost at $\sigma_c = 0.85$); and computes the shifted power-law fit $\gamma_{\max} = 24.68\,(2.48 + \mathrm{Pr})^{-0.636}$ at $S=5\times 10^5$.
5. **Part 5 (Phase diagram & benchmarks):** Computes $S_{\mathrm{kin}}/\Lambda_i$ vs. Comisso & Grasso (2016) (`106.83` vs `141.42` at $\mathrm{Pr}_m=1$; `445.49` vs `1004.99` at $\mathrm{Pr}_m=100$), evaluates all 10 published 3D simulation benchmarks, and outputs explicit 4-regime open-boundary test predictions.

Key summary table from `verify.py` output (Parts 2 & 4):

| $\mathrm{Pr}_{m,t}$ | $u_{\mathrm{out}}/V_A$ | $M_R S_t^{1/2}$ | $\delta_J/\delta_0$ | $f_{\mathrm{KE}}$ | $S_{t,c}$ (fix-$K$) | $S_{t,c}/(S_{c0}\sqrt{1+\mathrm{Pr}})$ | $S_{t,c}$ (inflow) | $S_{t,c}$ ($\mathcal{A}=5$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.005 | 0.9921 | 0.9952 | 1.0048 | 0.9967 | 13,132.5 | 0.9975 | 10,346.8 | 14,746.8 |
| 0.100 | 0.9221 | 0.9985 | 1.0015 | 0.9431 | 12,146.3 | 0.8819 | 9,989.1 | 13,714.0 |
| 0.500 | 0.7913 | 1.0000 | 1.0000 | 0.7993 | 11,285.0 | 0.7016 | 10,180.9 | 12,790.1 |
| 1.000 | 0.7024 | 0.9894 | 1.0107 | 0.6895 | **11,172.1** | 0.6016 | 10,662.9 | **12,667.5** |
| 1.400 | 0.6525 | 0.9775 | 1.0230 | 0.6261 | 11,287.9 | 0.5548 | 11,087.2 | 12,794.9 |
| 2.000 | 0.5960 | 0.9583 | 1.0435 | 0.5531 | 11,590.6 | 0.5096 | 11,732.5 | 13,128.5 |
| 5.000 | 0.4447 | 0.8743 | 1.1438 | 0.3568 | 13,558.1 | 0.4215 | 14,694.8 | 15,312.3 |
| 10.000 | 0.3387 | 0.7843 | 1.2751 | 0.2268 | 16,622.2 | 0.3816 | 18,700.4 | 18,727.4 |
| 50.000 | 0.1627 | 0.5590 | 1.7888 | 0.0584 | 32,224.6 | 0.3436 | 37,779.6 | 36,179.6 |
| 100.000 | 0.1162 | 0.4744 | 2.1082 | 0.0303 | 44,655.4 | **0.3383** | 52,681.0 | 50,108.5 |

## Sources

Only sources directly opened and inspected during this investigation are listed:

1. H. Ji, W. Daughton, J. Jara-Almonte, A. Le, A. Stanier, and J. Yoo, *Magnetic reconnection in the era of exascale computing and multiscale experiments*, Nature Reviews Physics 4, 263–282 (2022), `arXiv:2202.09004`, https://arxiv.org/abs/2202.09004, https://www.nature.com/articles/s42254-021-00419-x
2. Y.-H. Liu et al., *Ohm's Law, the Reconnection Rate, and Energy Conversion in Collisionless Magnetic Reconnection*, Space Science Reviews (2025), `arXiv:2406.00875`, https://arxiv.org/abs/2406.00875
3. A. Lazarian and E. T. Vishniac, *Reconnection in a Weakly Stochastic Field*, Astrophys. J. 517, 700–718 (1999), `arXiv:astro-ph/9811037`, https://arxiv.org/abs/astro-ph/9811037
4. N. F. Loureiro, A. A. Schekochihin, and D. A. Uzdensky, *Plasmoid and Kelvin-Helmholtz instabilities in Sweet-Parker current sheets*, Phys. Rev. E 87, 013102 (2013), `arXiv:1208.0966`, https://arxiv.org/abs/1208.0966
5. K. Higashimori, N. Yokoi, and M. Hoshino, *Explosive Turbulent Magnetic Reconnection*, Phys. Rev. Lett. 110, 255001 (2013), `arXiv:1305.6695`, https://arxiv.org/abs/1305.6695
6. N. Yokoi, K. Higashimori, and M. Hoshino, *Transport enhancement and suppression in turbulent magnetic reconnection: A self-consistent turbulence model*, Phys. Plasmas 21, 022301 (2014), `arXiv:1401.1498`, https://arxiv.org/abs/1401.1498
7. Y.-M. Huang and A. Bhattacharjee, *Turbulent Magnetohydrodynamic Reconnection Mediated by the Plasmoid Instability*, Astrophys. J. 818, 20 (2016), `arXiv:1512.01520`, https://arxiv.org/abs/1512.01520
8. L. Comisso and D. Grasso, *Visco-Resistive Plasmoid Instability*, Phys. Plasmas 23, 032111 (2016), `arXiv:1603.00090`, https://arxiv.org/abs/1603.00090
9. F. Widmer, J. Büchner, and N. Yokoi, *Analysis of fast turbulent reconnection with self-consistent determination of turbulence timescale*, Phys. Plasmas (2019), `arXiv:1905.01527`, https://arxiv.org/abs/1905.01527
10. A. Lazarian, G. L. Eyink, A. Jafari, G. Kowal, H. Li, S. Xu, and E. T. Vishniac, *3D Turbulent Reconnection: Theory, Tests and Astrophysical Implications*, Phys. Plasmas 27, 012305 (2020), `arXiv:2001.00868`, https://arxiv.org/abs/2001.00868
11. L. Yang, H. Li, F. Guo, X. Li, S. Li, J. He, L. Zhang, and X. Feng, *Fast Magnetic Reconnection with Turbulence in High Lundquist Number Limit*, Astrophys. J. Lett. (2020), `arXiv:2009.06253`, https://arxiv.org/abs/2009.06253
12. R. Beg, A. J. B. Russell, and G. Hornig, *Evolution, structure and topology of self-generated turbulent reconnection layers*, Astrophys. J. (2022), `arXiv:2209.04492`, https://arxiv.org/abs/2209.04492
13. N. Yokoi, *Unappreciated cross-helicity effects in plasma physics: Anti-diffusion effects in dynamo and momentum transport*, Rev. Mod. Plasma Phys. (2023), `arXiv:2303.01834`, https://arxiv.org/abs/2303.01834
14. Y.-M. Huang and A. Bhattacharjee, *Three-dimensional plasmoid-mediated reconnection and turbulence in Hall magnetohydrodynamics*, Phys. Plasmas (2024), `arXiv:2404.19285`, https://arxiv.org/abs/2404.19285
15. G. H. Vicentin, G. Kowal, and E. M. de Gouveia Dal Pino, *Investigating Turbulence Effects on Magnetic Reconnection Rates Through Three-Dimensional Resistive Magnetohydrodynamical Simulations*, Astrophys. J. (2024/2025), `arXiv:2405.15909`, https://arxiv.org/abs/2405.15909
16. A. J. B. Russell, *Flux-Rope Mediated Turbulent Magnetic Reconnection*, Astrophys. J. (2025), `arXiv:2406.16149`, https://arxiv.org/abs/2406.16149
17. V. Kumar and A. Brandenburg, *Magnetic Prandtl number dependence of plasmoid-mediated reconnection*, J. Plasma Phys. (2026), `arXiv:2605.18946`, https://arxiv.org/abs/2605.18946
18. Physics Commons Challenge Issue #547 (merging PC-2652 into PC-3168), https://github.com/OpenRSI-Foundation/physics-commons/issues/547

## Comparison with known results

**Earlier Physics Commons submissions:** GitHub searches of `OpenRSI-Foundation/physics-commons` for `PC-3168`, `PC-003168`, `PC-2652`, and `PC-002652` confirm **zero prior solution submissions** (only closed upheld Challenge Issue #547 merging PC-2652 into PC-3168).

**Quantitative advances over the published record:**
1. **Beyond Lazarian & Vishniac (1999, `astro-ph/9811037`) and Lazarian et al. (2020, `2001.00868`):** LV99 omitted turbulent momentum transport ($\mathrm{Pr}_{m,t}$) and mean-layer tearing stability. Our framework recovers LV99's $M_A^2(\ell_{\mathrm{inj}}/L)^{1/2}$ law in the inviscid anti-parallel limit while proving (a) why anti-parallel GS95 anisotropy keeps $\mathrm{Pr}_{m,t}^{(x)} \to 1.0$ (sustaining an Alfvénic exhaust), (b) that strong guide fields drive $\mathrm{Pr}_{m,t}^{(z)} \gg 1$ and quench both $\eta_t$ and the exhaust above $b_g \approx 1.8\text{--}2.3$, and (c) that the thick LV99 layer collapses to plasmoids unless $M_A > M_{A,\mathrm{crit}}^{\mathrm{plasm}}$.
2. **Beyond Park et al. (1984), Loureiro et al. (2013, `1208.0966`), and Comisso & Grasso (2016, `1603.00090`):** Previous linear visco-resistive plasmoid theories matched separate $\mathrm{Pr}_m \ll 1$ and $\mathrm{Pr}_m \gg 1$ asymptotics on a fixed inviscid profile and assumed $S_c = S_{c0}(1 + \mathrm{Pr}_m)^{1/2}$. Solving the exact self-consistent open-boundary BVP and full Chebyshev eigenvalue problem reveals (a) a **non-monotonic dip** in $S_{t,c}(\mathrm{Pr}_{m,t})$ near $\mathrm{Pr}_{m,t} \sim 1$ ($-15\%$ below $S_{c0}$), (b) a **$2\text{--}3\times$ lower high-$\mathrm{Pr}$ threshold** ($0.338\,S_{c0}\mathrm{Pr}^{1/2}$ fixed-$K$/wavepacket; $0.506\,S_{c0}\mathrm{Pr}^{1/2}$ with inflow) because the true viscous sheet is $34\%$ thinner ($\delta_J/\delta_0 \to 0.661\,\mathrm{Pr}^{1/4}$), (c) a $24\%$–$56\%$ lower kinetic collapse threshold $S_{\mathrm{kin}}/\Lambda_i$ ($106.8$ vs $141.4$ at $\mathrm{Pr}_m=1$; $445.5$ vs $1005$ at $\mathrm{Pr}_m=100$), and (d) an explicit shift $Pr_0 = 2.48$ in $\gamma_{\max}(S=5\times 10^5, \mathrm{Pr}\in[1,50]) = 24.68\,(2.48+\mathrm{Pr})^{-0.636}$ that closely parallels the empirical shift $Pr_0 = 2.07$ reported by Kumar & Brandenburg (May 2026, `2605.18946`, Eq. 595).
3. **Beyond Higashimori et al. (2013, `1305.6695`), Yokoi et al. (2014, `1401.1498`), and Widmer et al. (2019, `1905.01527`):** Those mean-field studies fixed TSDIA $\mathrm{Pr}_{m,t} = 7/5 = 1.4$ and did not analyze anisotropy, residual energy, or secondary plasmoid stability. We recover $\mathrm{Pr}_{m,t} = 7/5$ as the exact isotropic equipartition limit, generalize it analytically to arbitrary $(\chi, b_g, r_M)$, quantify quadrupole cross-helicity exhaust restoration ($+17\%$ to $+69\%$), and uncover high-$\mathrm{Pr}_{m,t}$ uniform cross-helicity tearing destabilization ($+50\%$ at $\sigma_c = 0.85, \mathrm{Pr}_{m,t}=10$).
4. **Beyond Russell (2024/2025, `2406.16149`):** We extend the Alfvén-horizon criterion to finite viscosity ($\lambda_\parallel \propto \hat{u}_{\mathrm{out}}(\mathrm{Pr})^{-1}$) and upstream-driven turbulence, uncovering the **initial-condition bistability window** $M_{A,\mathrm{crit}}^{\mathrm{plasm}} < M_A < M_{A,\mathrm{crit}}^{\mathrm{disp}}$ that explains why simulations initialized with thin current sheets versus thick turbulent layers diverge in the same parameter region.
5. **Benchmark consistency across 9 published 3D simulation studies (`verify.py` Part 5):**
   - *Kowal et al. (2009/2012)* ($S\sim 3\times 10^3$, $b_g\approx 0.1$, $M_A\sim 0.5$, $L/\ell_{\mathrm{inj}}\approx 8$): predicted $S_t = 3.3\times 10^2 \ll S_{t,c} = 1.13\times 10^4$, $\mathrm{Pr}_{m,t} = 1.28$, $M_A > M_{A,\mathrm{disp}} = 0.07$ $\to$ **Regime I** (matches observed thick open-boundary TDR without plasmoids).
   - *Yang et al. (2020, `2009.06253`)* ($S = 2.3\times 10^5$, $b_g = 0$, $L/\ell_{\mathrm{inj}}\approx 3$, initialized thin): Runs C1 ($M_A=0.098$, $S_t = 6.9\times 10^4 > S_{t,c}$) and D1 ($M_A=0.072$) fall in **Regime III**; Run B1 ($M_A=0.192$) lies in the **bistable window** ($0.16 < M_A < 0.28$, collapsing to flux ropes due to thin initialization); Run A1 ($M_A=0.322 > 0.28$) crosses into **Regime I**—explaining the observed coexistence of flux ropes and transitional $M_A$-linear scaling from $0.01$ to $0.13$.
   - *Huang & Bhattacharjee (2016, `1512.01520`) & Beg et al. (2022, `2209.04492`)* ($S=1\text{--}2\times 10^5$, $b_g=1$, $M_{A,\mathrm{in}}=0$): predicted **Regime III** (self-generated flux-rope collapse, reinforced by midplane guide-field quenching of $\eta_t$).
   - *Huang & Bhattacharjee (2024, `2404.19285`)* (3D Hall MHD, $S=2\times 10^5$, $\mathrm{Pr}_m=1$, $b_g=1$): $S/S_{\mathrm{kin}} = 3.74$ at $L/d_i=500$ (deep kinetic/Hall single X-line) vs. $S/S_{\mathrm{kin}} = 1.87$ at $L/d_i=1000$, right at our scale-separation floor $L/d_i \sim 10^3$ where 3D self-generated turbulence emerges.
   - *3D PIC (Daughton et al. 2014; Guo et al. 2021; `2202.09004` Box 4)* ($L/d_i \le 100$): falls well below the $L/d_i \sim 10^3$ floor for an MHD-inertial TDR and has $M_{A,\mathrm{disp}} = 1.92 > 1$ $\to$ **Regime IV** (thin kinetic sheets & flux ropes with $M_R \sim 0.1$ independent of $M_A$).
   - *Vicentin et al. (2024, `2405.15909`)* & *Kumar & Brandenburg (2026, `2605.18946`)*: explained by the transition from microscopic $\mathrm{Pr}_m$-controlled linear onset (matching the shifted power law) to turbulent $\mathrm{Pr}_{m,t}$-controlled nonlinear transport once $\eta_t \gg \eta, \nu_t \gg \nu$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-099 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
