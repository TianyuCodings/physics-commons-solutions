# High-Bias Transport, Self-Consistent Carrier–Polariton Feedback, and Stability in an $\mathrm{Al}_{0.24}\mathrm{Ga}_{0.76}\mathrm{As}$ Tunnel Barrier (PC-4406)

## Result

We solve the coupled nonequilibrium Green-function (NEGF), self-consistent Born approximation (SCBA), Poisson, and longitudinal–transverse phonon polariton (LTP) steady-state transport problem for $d = 3.0\;\mathrm{nm}$ and $d = 4.0\;\mathrm{nm}$ $\mathrm{Al}_{0.24}\mathrm{Ga}_{0.76}\mathrm{As}$ tunnel barriers between $10\;\mathrm{nm}$ lightly doped ($10^{12}\;\mathrm{cm}^{-3}$) GaAs access regions and semi-infinite $10^{18}\;\mathrm{cm}^{-3}$ GaAs leads at $T = 300\;\mathrm{K}$ up to $V = 1.20\;\mathrm{V}$, converging every coupled SCBA–Poisson state to $\le 10^{-6}$ in both Poisson update and full-grid Poisson residual. To assess stability systematically without conflating static-Jacobian eigenvalues with physical evolution rates, we withdraw the earlier static-$J_{\mathrm{SP}}$ Hopf/stability claims and derive four scaling-invariant stability analyses from explicitly stated discrete-time and time-dependent evolution equations.

### 1. Stability Assessment from Stated Iterative and Time-Dependent Equations

1. **Static Poisson-residual Jacobian audit (why static $J_{\mathrm{SP}}$ eigenvalues are not evolution rates):**
   For the discrete static Schrödinger–Poisson residual $\mathbf{F}(\boldsymbol{\phi}) = A\boldsymbol{\phi} + (e/\epsilon_0)(\mathbf{N}_D - \mathbf{n}[\boldsymbol{\phi}]) = \mathbf{0}$, the Jacobian $J_{\mathrm{SP}} = \partial\mathbf{F}/\partial\boldsymbol{\phi}$ remains nonsingular throughout the ballistic continuation ($d = 3.0\;\mathrm{nm}$: $\sigma_{\min}(J_{\mathrm{SP}}) \ge 3.32\times 10^{-2}$ for $V \in [0, 0.450]\;\mathrm{V}$; $d = 4.0\;\mathrm{nm}$: $\sigma_{\min}(J_{\mathrm{SP}}) \ge 1.68\times 10^{-2}$ for $V \in [0, 0.465]\;\mathrm{V}$), so there is no fold/saddle-node bifurcation. Moreover, row rescaling $\mathbf{F}\mapsto D^{-1}\mathbf{F}$ with $D = \mathrm{diag}(|J_{\mathrm{SP}}|)$ leaves the stationary set $\mathbf{F} = \mathbf{0}$ unchanged yet flips the sign of $\max\mathrm{Re}\,\lambda$: at $d = 3.0\;\mathrm{nm}, V = 0.436\;\mathrm{V}$, $\max\mathrm{Re}\,\lambda(J_{\mathrm{SP}}) = +1.66\times 10^{-3} > 0$ whereas $\max\mathrm{Re}\,\lambda(D^{-1}J_{\mathrm{SP}}) = -1.14\times 10^{-4} < 0$. Static-$J_{\mathrm{SP}}$ eigenvalues therefore cannot be interpreted as physical growth rates or used to claim a Hopf bifurcation.

2. **Algorithmic fixed-point stability of the Gummel predictor–corrector map (`arXiv:2407.00430` App. A.3–A.4):**
   Linearizing the discrete-time Gummel iteration $\boldsymbol{\phi}^{(k+1)} = \mathcal{G}(\boldsymbol{\phi}^{(k)})$ around a stationary branch yields the scaling-invariant iteration Jacobian $M_{\mathrm{Gummel}} = I - J_{\mathrm{pred}}^{-1} J_{\mathrm{SP}}$, where $J_{\mathrm{pred}} = A - (e/\epsilon_0)\,\mathrm{diag}(\partial n_{\mathrm{pred}}/\partial\phi)$ is the semiclassical Thomas–Fermi/Fermi–Dirac predictor Jacobian.
   - **Ballistic $d = 3.0\;\mathrm{nm}$:** $\rho(M_{\mathrm{Gummel}})$ increases from $0.0327$ ($0\;\mathrm{V}$) and $0.3341$ ($0.420\;\mathrm{V}$) to $1.2313$ at $0.435\;\mathrm{V}$, acquiring $\max\mathrm{Re}\,\mu(M_{\mathrm{Gummel}}) = +1.6476 > +1$ at $0.440\;\mathrm{V}$ and $+5.1050$ at $0.450\;\mathrm{V}$ (where no positive linear under-relaxation $\alpha\in(0,1]$ can contract).
   - **Ballistic $d = 4.0\;\mathrm{nm}$:** $\rho(M_{\mathrm{Gummel}}) = 0.3951$ at $0.455\;\mathrm{V}$ jumps to $\max\mathrm{Re}\,\mu(M_{\mathrm{Gummel}}) = +3.7662$ at $0.460\;\mathrm{V}$ and $+6.1170$ at $0.465\;\mathrm{V}$.
   This accounts directly for the fixed-point convergence breakdown near $\sim 0.43\text{–}0.46\;\mathrm{V}$ reported in `arXiv:2407.00430`.

3. **Time-dependent ballistic Hartree–Poisson (TD-NEGF RPA) linear stability:**
   Linearizing the coupled time-dependent ballistic Kadanoff–Baym equation $i\hbar\partial_t G^<(t,t') = [\mathcal{H}_{\mathrm{bare}} - e\phi(t)]G^<(t,t') + \int dt_1\,[\Sigma^R_{\mathrm{lead}}(t-t_1)G^<(t_1,t') + \Sigma^<_{\mathrm{lead}}(t-t_1)G^A(t_1,t')]$ (with $\mathcal{H}_{\mathrm{bare}}$ the static kinetic-plus-barrier operator) coupled to instantaneous Poisson screening $A\boldsymbol{\phi}(t) + (e/\epsilon_0)(\mathbf{N}_D - \mathbf{n}(t)) = \mathbf{0}$ under fixed lead voltages ($\delta\phi_0 = \delta\phi_{N-1} = 0$) for harmonic perturbations $\delta\boldsymbol{\phi}(t) = \delta\boldsymbol{\phi}\,e^{-i\omega t}$ ($\mathrm{Im}\,\omega > 0$ unstable) yields the scaling-invariant causal dielectric eigenvalue condition
   $$\mathcal{E}_{\mathrm{int}}(\hbar\omega)\,\delta\boldsymbol{\phi}_{\mathrm{int}} = \left[A_{\mathrm{int}} - \frac{e}{\epsilon_0}\chi_{\mathrm{int}}^R(\hbar\omega)\right]\delta\boldsymbol{\phi}_{\mathrm{int}} = \mathbf{0},$$
   with zero-frequency identity $|\chi^R_{\mathrm{int}}(0) - (\partial\mathbf{n}/\partial\boldsymbol{\phi})_{\mathrm{int}}|_\infty = 1.30\times 10^{-18}$ verified numerically.
   - **$d = 3.0\;\mathrm{nm}$ ($L_{\mathrm{lead}} = 30\;\mathrm{nm}$):** Linearly stable at $V = 0.300\;\mathrm{V}$ ($\min_{\gamma\ge 0}\det[A_{\mathrm{int}}^{-1}\mathcal{E}_{\mathrm{int}}(i\gamma)] = +4.48\times 10^1 > 0$, Cauchy winding $N_{\mathrm{zeros}}(\mathrm{Im}\,\hbar\omega > 1\;\mathrm{meV}) = +0.0017 \approx 0$). Above $\sim 0.43\;\mathrm{V}$, a genuine upper-half-plane (UHP) complex-conjugate Hopf pair appears: $\hbar\omega = \pm 0.6856 + 0.9401i\;\mathrm{meV}$ ($f = 0.166\;\mathrm{THz}$, $\gamma = +1.428\;\mathrm{ps}^{-1}$) at $0.435\;\mathrm{V}$; $\pm 0.6276 + 1.2507i\;\mathrm{meV}$ ($f = 0.152\;\mathrm{THz}$, $\gamma = +1.900\;\mathrm{ps}^{-1}$) at $0.436\;\mathrm{V}$; and $\pm 0.2066 + 2.5386i\;\mathrm{meV}$ ($f = 0.050\;\mathrm{THz}$, $\gamma = +3.857\;\mathrm{ps}^{-1}$) at $0.440\;\mathrm{V}$. By $V = 0.450\;\mathrm{V}$, the pair has coalesced onto the positive imaginary axis into two purely growing modes $\hbar\omega/i \in \{3.8796, 5.7654\}\;\mathrm{meV}$ ($\gamma = 5.894, 8.759\;\mathrm{ps}^{-1}$), independently confirmed by the intermediate value theorem on the real determinant $\det[A_{\mathrm{int}}^{-1}\mathcal{E}_{\mathrm{int}}(i\gamma)]$ ($+8.62\times 10^3$ at $\gamma=0$, $-3.79$ at $\gamma=5\;\mathrm{meV}$, $+1$ as $\gamma\to\infty$).
   - **$d = 4.0\;\mathrm{nm}$ ($L_{\mathrm{lead}} = 30\;\mathrm{nm}$):** The TD-Hartree instability enters directly on the imaginary axis via a zero-frequency sign change of $\det[A_{\mathrm{int}}^{-1}\mathcal{E}_{\mathrm{int}}(0)]$ between $V = 0.452\;\mathrm{V}$ ($+4.94\times 10^1$, no positive-imaginary root) and $V = 0.453\;\mathrm{V}$ ($-1.73\times 10^2$, purely growing root $\hbar\omega/i = 0.0583\;\mathrm{meV}$), growing to $0.3215\;\mathrm{meV}$ at $0.455\;\mathrm{V}$ and two purely growing modes $\{0.9680, 3.4606\}\;\mathrm{meV}$ at $0.460\;\mathrm{V}$ and $\{2.5689, 5.2572\}\;\mathrm{meV}$ at $0.465\;\mathrm{V}$. Thus ballistic TD-Hartree instability is present for both thicknesses near $\sim 0.43\text{–}0.46\;\mathrm{V}$, while its onset character (sub-THz Hopf pair vs. direct zero-frequency crossing) depends on device thickness.

4. **Inelastic SCBA stabilization, dressed-bubble TD-NEGF RPA diagnostics, bosonic stability, and macroscopic $dJ/dV > 0$:**
   - **Barrier-LTP-only SCBA fails:** Scattering confined solely to the AlGaAs barrier leaves the GaAs emitter access region collisionless; at $d = 3.0\;\mathrm{nm}, V = 0.45\;\mathrm{V}$, it converges to a severely distorted unphysical profile with $80.4\;\mathrm{mV}$ emitter-lead potential distortion and $3.2\times$ inflated current ($1.298\times 10^6$ vs. $4.059\times 10^5\;\mathrm{A\,cm}^{-2}$).
   - **Full-device SCBA (barrier LTPs with coupled $N_{\mathbf{q}}^{\mathrm{ss}}$ feedback + uniform taper-free bulk GaAs LO phonons):** Eliminates the ballistic TD-Hartree instability at $V = 0.45\;\mathrm{V}$ in the dressed-propagator (frozen-$\Sigma_{\mathrm{scat}}$) RPA bubble operator $\mathcal{E}_{\mathrm{int}}^{\mathrm{bub}}(\hbar\omega) = A_{\mathrm{int}} - (e/\epsilon_0)\chi_{\mathrm{int}}^{R,\mathrm{bub}}(\hbar\omega)$: both $d = 3.0\;\mathrm{nm}$ ($\det(0) = +2.482\times 10^3$, $\min_{\gamma\ge 0}\det = +2.066\times 10^1$, $n_{\mathrm{neg}} = 0$, $N_{\mathrm{zeros}}(\mathrm{Im}\,\hbar\omega > 1\;\mathrm{meV}) = +0.0017$, $\max\mathrm{Re}\,\mu(M_{g,\mathrm{int}}) = +0.317 < 1$) and $d = 4.0\;\mathrm{nm}$ ($\det(0) = +2.609\times 10^3$, $\min_{\gamma\ge 0}\det = +2.367\times 10^1$, $n_{\mathrm{neg}} = 0$, $N_{\mathrm{zeros}}(\mathrm{Im}\,\hbar\omega > 1\;\mathrm{meV}) = +0.0017$, $\max\mathrm{Re}\,\mu(M_{g,\mathrm{int}}) = +0.186 < 1$) are strictly stable in the dressed-bubble operator and strictly contractive under interior Gummel updates.
   - **High-bias SCBA RPA-bubble scope & caveat:** Across all $10$ audited high-bias states ($V \in \{0.45, 0.60, 0.80, 1.00, 1.20\}\;\mathrm{V}$, $d \in \{3.0, 4.0\}\;\mathrm{nm}$), $9$ states (`3 nm` at $0.45, 0.60, 1.00, 1.20\;\mathrm{V}$; `4 nm` at $0.45, 0.60, 0.80, 1.00, 1.20\;\mathrm{V}$) satisfy $\det(0) > 0$, $\min_{\gamma\ge 0}\det > 0$, $n_{\mathrm{neg}} = 0$, and $\max\mathrm{Re}\,\mu(M_{g,\mathrm{int}}) < 1$. At $d = 3.0\;\mathrm{nm}, V = 0.80\;\mathrm{V}$ (near the emitter-well density turnover), the frozen-$\Sigma_{\mathrm{scat}}$ bubble exhibits a marginal single negative static mode ($\det(0) = -5.773$, $n_{\mathrm{neg}} = 1$, $\max\mathrm{Re}\,\mu(M_{g,\mathrm{int}}) = +1.021$), which implies a slow positive-imaginary bare-bubble zero with $0 < \mathrm{Im}\,\hbar\omega < 1\;\mathrm{meV}$ (since $\det(i\gamma)\to +1$ as $\gamma\to\infty$) while the complex contour confirms $N_{\mathrm{zeros}}(\mathrm{Im}\,\hbar\omega > 1\;\mathrm{meV}) = +0.0017$ (no fast ballistic-scale instability). Because $\chi_{\mathrm{int}}^{R,\mathrm{bub}}(\hbar\omega)$ omits dynamical conserving vertex corrections $\delta\Sigma_{\mathrm{scat}}(\hbar\omega)/\delta\phi(\hbar\omega)$, finite-$\omega$ stability under full-vertex TD-SCBA remains open beyond the dressed-bubble approximation.
   - **Bosonic polariton rate stability (`arXiv:2206.03812` Eqs. (8)–(9)):** Linearizing $\dot{N}_{\mathbf{q},b} = \gamma_{\mathbf{q},b}(N_{\mathrm{BE}} - N_{\mathbf{q},b}) + (1 + N_{\mathbf{q},b})\Gamma_{\mathbf{q},b}^{\mathrm{in}} - N_{\mathbf{q},b}\Gamma_{\mathbf{q},b}^{\mathrm{out}}$ yields the decay rate $-\gamma_{\mathrm{eff}}(\mathbf{q},b) = -(\gamma_{\mathbf{q},b} + \Gamma_{\mathbf{q},b}^{\mathrm{out}} - \Gamma_{\mathbf{q},b}^{\mathrm{in}})$. Across all $q \in [0.01, 2.0]\;\mathrm{nm}^{-1}$, both $d = 3, 4\;\mathrm{nm}$, and all $V \in [0, 1.20]\;\mathrm{V}$, $\min_{\mathbf{q},b}(\gamma_{\mathrm{eff}}/\gamma_{\mathbf{q},b}) = 1.000000$ for both $\gamma_{\mathrm{LO}} = 2\times 10^{11}\;\mathrm{s}^{-1}$ and $2\times 10^{10}\;\mathrm{s}^{-1}$ (no phonon-lasing instability).
   - **Macroscopic RC circuit stability:** Under $C_{\mathrm{eff}}\dot{V}_{\mathrm{dev}} = (V_{\mathrm{app}} - V_{\mathrm{dev}})/R_s - A_{\mathrm{dev}}J(V_{\mathrm{dev}})$, the differential conductance $dJ/dV > 0$ is strictly positive across all $V \in [0, 1.20]\;\mathrm{V}$ for both $d = 3.0\;\mathrm{nm}$ and $d = 4.0\;\mathrm{nm}$ (no NDC-driven circuit oscillation or bistability).
   - **Physical domain of validity:** Above $V \approx 0.8\text{–}1.0\;\mathrm{V}$, collector depletion extends toward the $30\;\mathrm{nm}$ lead boundary (extending $L_{\mathrm{lead}}$ from $30$ to $50\;\mathrm{nm}$ at $d=3.0\;\mathrm{nm}$ shifts $J$ by $-1.34\%$ at $0.60\;\mathrm{V}$ but $+14.11\%$ at $1.00\;\mathrm{V}$) and injected hot electrons exceed the GaAs $\Gamma$–$L$ intervalley threshold ($\sim 0.29\;\mathrm{eV}$), which lies outside the single-$\Gamma$-band model of `arXiv:2407.00430`.

### 2. Converged Coupled SCBA–Poisson–LTP Transport, $n(z)$, $F^{(1)}(q, V)$, and $F^{(2)}(V)$

All 14 bias points below ($L_{\mathrm{lead}} = 30\;\mathrm{nm}$, $\Delta z = 0.50\;\mathrm{nm}$, $n_{\mathrm{div,LO}} = 8$, $N_k = 36$, $k_{\max} = 1.6\;\mathrm{nm}^{-1}$, $q_0^{\mathrm{GaAs}} = 0.25\;\mathrm{nm}^{-1}$, $\eta_c = 1.5\;\mathrm{meV}$, uniform taper-free GaAs LO, optical-theorem RGF with $\eta_{\mathrm{floor}} = 0$, self-consistent mode-resolved $N_{\mathbf{q}}^{\mathrm{ss}}$ feedback ON) are generated directly by `verify.py` and strictly satisfy $\|\Delta\phi\|_\infty \le 10^{-6}\;\mathrm{V}$, full-grid Poisson residual $\|A\phi + (e/\epsilon_0)(N_D - n)\|_\infty \le 10^{-6}\;\mathrm{V\,nm}^{-2}$, SCBA residual $\le 10^{-7}\;\mathrm{eV}$, LTP occupation residual $\le 10^{-6}$, and Baym–Kadanoff current conservation $|\Delta J|/J \le 0.0006\%$.

#### Convergence Diagnostics ($d = 3.0\;\mathrm{nm}$ and $d = 4.0\;\mathrm{nm}$, all $\le 10^{-6}$)

| $d$ (nm) | $V$ (V) | Outer iters | RGF sweeps | Final Poisson update $\lVert\Delta\phi\rVert_\infty$ (V) | Final Poisson residual (V/nm$^2$) | SCBA residual (eV) | LTP $N_q$ residual | $\lvert\Delta J\rvert/J$ (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.0 | 0.00 | 5 | 18 | $3.33\times 10^{-8}$ | $2.28\times 10^{-8}$ | $1.58\times 10^{-10}$ | $1.11\times 10^{-16}$ | — |
| 3.0 | 0.30 | 8 | 40 | $5.06\times 10^{-7}$ | $2.07\times 10^{-7}$ | $3.02\times 10^{-10}$ | $8.50\times 10^{-12}$ | 0.0001 |
| 3.0 | 0.45 | 17 | 151 | $8.01\times 10^{-7}$ | $3.95\times 10^{-7}$ | $5.97\times 10^{-9}$ | $7.93\times 10^{-11}$ | 0.0001 |
| 3.0 | 0.60 | 15 | 129 | $1.75\times 10^{-7}$ | $1.09\times 10^{-7}$ | $1.17\times 10^{-9}$ | $8.10\times 10^{-11}$ | 0.0000 |
| 3.0 | 0.80 | 21 | 215 | $8.13\times 10^{-7}$ | $6.91\times 10^{-7}$ | $2.11\times 10^{-9}$ | $5.91\times 10^{-10}$ | 0.0000 |
| 3.0 | 1.00 | 23 | 233 | $2.35\times 10^{-7}$ | $1.73\times 10^{-7}$ | $1.20\times 10^{-9}$ | $6.29\times 10^{-11}$ | 0.0000 |
| 3.0 | 1.20 | 30 | 206 | $2.51\times 10^{-7}$ | $1.83\times 10^{-7}$ | $3.20\times 10^{-9}$ | $2.58\times 10^{-9}$ | 0.0000 |
| 4.0 | 0.00 | 5 | 18 | $3.35\times 10^{-8}$ | $2.29\times 10^{-8}$ | $1.58\times 10^{-10}$ | $2.22\times 10^{-16}$ | — |
| 4.0 | 0.30 | 8 | 43 | $1.62\times 10^{-8}$ | $8.24\times 10^{-9}$ | $3.67\times 10^{-10}$ | $1.16\times 10^{-12}$ | 0.0001 |
| 4.0 | 0.45 | 9 | 56 | $3.90\times 10^{-7}$ | $2.34\times 10^{-7}$ | $4.29\times 10^{-9}$ | $9.51\times 10^{-11}$ | 0.0006 |
| 4.0 | 0.60 | 9 | 81 | $2.68\times 10^{-7}$ | $2.06\times 10^{-7}$ | $1.49\times 10^{-8}$ | $8.20\times 10^{-10}$ | 0.0004 |
| 4.0 | 0.80 | 17 | 240 | $5.63\times 10^{-7}$ | $3.48\times 10^{-7}$ | $1.12\times 10^{-8}$ | $8.19\times 10^{-10}$ | 0.0001 |
| 4.0 | 1.00 | 14 | 177 | $3.86\times 10^{-7}$ | $2.67\times 10^{-7}$ | $9.31\times 10^{-9}$ | $1.64\times 10^{-9}$ | 0.0001 |
| 4.0 | 1.20 | 21 | 248 | $6.51\times 10^{-7}$ | $5.43\times 10^{-7}$ | $2.84\times 10^{-9}$ | $6.14\times 10^{-10}$ | 0.0000 |

#### Physical Observables: Barrier thickness $d = 3.0\;\mathrm{nm}$ ($\gamma_{\mathrm{LO}} = 2\times 10^{11}\;\mathrm{s}^{-1}$; post-hoc $[2\times 10^{10}\;\mathrm{s}^{-1}]$ in brackets)

| $V$ (V) | $J$ ($\mathrm{A\,cm}^{-2}$) | $n(0)$ ($\mathrm{cm}^{-3}$) | $n_{\mathrm{well}}^{\max}$ ($\mathrm{cm}^{-3}$, $z_{\mathrm{nm}}$) | $F^{(1)}_{\mathrm{LP}}(0.14)$ $[2\times 10^{10}]$ | $F^{(1)}_{\mathrm{LP},\max}$ $[2\times 10^{10}]$ | $F^{(1)}_{\mathrm{UP}}(0.14)$ $[2\times 10^{10}]$ | $F^{(2)}_{\mathrm{LP}}$ all / $q\le 0.25$ ($\mathrm{W\,m}^{-2}$) | $F^{(2)}_{\mathrm{UP}}$ all / $q\le 0.25$ ($\mathrm{W\,m}^{-2}$) | $\min(\gamma_{\mathrm{eff}}/\gamma)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | $5.0760\times 10^{-12}$ | $1.112\times 10^{16}$ | $6.163\times 10^{17}$ ($+13.2$) | 1.0000 [1.0000] | 1.0000 [1.0000] | 1.0000 [1.0000] | 0.000 / 0.000 | 0.000 / 0.000 | 1.000000 |
| 0.30 | $1.9554\times 10^5$ | $5.207\times 10^{16}$ | $1.151\times 10^{18}$ ($+5.2$) | 1.0019 [1.0191] | 1.0035 [1.0342] | 1.0025 [1.0244] | 0.032 / 0.017 | 0.033 / 0.017 | 1.000000 |
| 0.45 | $4.0594\times 10^5$ | $9.541\times 10^{16}$ | $1.552\times 10^{18}$ ($+4.2$) | 1.0059 [1.0567] | 1.0106 [1.1015] | 1.0075 [1.0722] | 0.103 / 0.051 | 0.105 / 0.052 | 1.000000 |
| 0.60 | $7.3993\times 10^5$ | $1.518\times 10^{17}$ | $1.666\times 10^{18}$ ($+3.8$) | 1.0175 [1.1680] | 1.0313 [1.2983] | 1.0225 [1.2138] | 0.329 / 0.152 | 0.336 / 0.154 | 1.000000 |
| 0.80 | $1.5095\times 10^6$ | $2.592\times 10^{17}$ | $1.694\times 10^{18}$ ($+2.8$) | 1.0459 [1.4316] | 1.0596 [1.5458] | 1.0596 [1.5522] | 1.060 / 0.401 | 1.095 / 0.411 | 1.000000 |
| 1.00 | $3.2822\times 10^6$ | $4.485\times 10^{17}$ | $1.460\times 10^{18}$ ($+2.2$) | 1.1122 [2.0370] | 1.1709 [2.5259] | 1.1445 [2.3114] | 3.282 / 0.997 | 3.366 / 1.015 | 1.000000 |
| 1.20 | $6.0810\times 10^6$ | $6.885\times 10^{17}$ | $1.270\times 10^{18}$ ($+1.8$) | 1.2084 [2.9379] | 1.3073 [3.7275] | 1.2683 [3.4502] | 7.027 / 1.860 | 7.201 / 1.892 | 1.000000 |

#### Physical Observables: Barrier thickness $d = 4.0\;\mathrm{nm}$ ($\gamma_{\mathrm{LO}} = 2\times 10^{11}\;\mathrm{s}^{-1}$; post-hoc $[2\times 10^{10}\;\mathrm{s}^{-1}]$ in brackets)

| $V$ (V) | $J$ ($\mathrm{A\,cm}^{-2}$) | $n(0)$ ($\mathrm{cm}^{-3}$) | $n_{\mathrm{well}}^{\max}$ ($\mathrm{cm}^{-3}$, $z_{\mathrm{nm}}$) | $F^{(1)}_{\mathrm{LP}}(0.14)$ $[2\times 10^{10}]$ | $F^{(1)}_{\mathrm{LP},\max}$ $[2\times 10^{10}]$ | $F^{(1)}_{\mathrm{UP}}(0.14)$ $[2\times 10^{10}]$ | $F^{(2)}_{\mathrm{LP}}$ all / $q\le 0.25$ ($\mathrm{W\,m}^{-2}$) | $F^{(2)}_{\mathrm{UP}}$ all / $q\le 0.25$ ($\mathrm{W\,m}^{-2}$) | $\min(\gamma_{\mathrm{eff}}/\gamma)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | $3.4332\times 10^{-11}$ | $5.042\times 10^{15}$ | $6.166\times 10^{17}$ ($+13.8$) | 1.0000 [1.0000] | 1.0000 [1.0000] | 1.0000 [1.0000] | 0.000 / 0.000 | 0.000 / 0.000 | 1.000000 |
| 0.30 | $5.8825\times 10^4$ | $2.639\times 10^{16}$ | $1.129\times 10^{18}$ ($+5.8$) | 1.0009 [1.0086] | 1.0018 [1.0172] | 1.0016 [1.0152] | 0.017 / 0.010 | 0.018 / 0.010 | 1.000000 |
| 0.45 | $1.3121\times 10^5$ | $5.066\times 10^{16}$ | $1.566\times 10^{18}$ ($+5.2$) | 1.0025 [1.0245] | 1.0051 [1.0477] | 1.0045 [1.0425] | 0.053 / 0.029 | 0.054 / 0.029 | 1.000000 |
| 0.60 | $2.4853\times 10^5$ | $8.443\times 10^{16}$ | $1.930\times 10^{18}$ ($+4.8$) | 1.0074 [1.0697] | 1.0154 [1.1404] | 1.0134 [1.1204] | 0.155 / 0.085 | 0.160 / 0.086 | 1.000000 |
| 0.80 | $5.2038\times 10^5$ | $1.490\times 10^{17}$ | $2.201\times 10^{18}$ ($+4.2$) | 1.0245 [1.2217] | 1.0464 [1.3991] | 1.0447 [1.3776] | 0.536 / 0.276 | 0.559 / 0.285 | 1.000000 |
| 1.00 | $1.1616\times 10^6$ | $2.680\times 10^{17}$ | $2.164\times 10^{18}$ ($+3.2$) | 1.0703 [1.5884] | 1.1057 [1.8065] | 1.1253 [1.9394] | 1.765 / 0.791 | 1.800 / 0.801 | 1.000000 |
| 1.20 | $3.2440\times 10^6$ | $5.528\times 10^{17}$ | $1.723\times 10^{18}$ ($+2.8$) | 1.2599 [2.9270] | 1.4407 [3.7785] | 1.4548 [3.8559] | 7.422 / 2.977 | 7.424 / 2.959 | 1.000000 |

#### Key High-Bias Physical Predictions
- **Superlinear $F^{(2)}$ growth and $4\;\mathrm{nm}$ vs. $3\;\mathrm{nm}$ crossover:** Raising bias from $0.30$ to $1.20\;\mathrm{V}$ increases $F^{(2)}_{\mathrm{LP}}$ from $0.032$ to $7.027\;\mathrm{W\,m}^{-2}$ ($\sim 220\times$) for $d = 3.0\;\mathrm{nm}$ and from $0.017$ to $7.422\;\mathrm{W\,m}^{-2}$ ($\sim 430\times$) for $d = 4.0\;\mathrm{nm}$. At $V = 1.20\;\mathrm{V}$, the thicker $4.0\;\mathrm{nm}$ barrier overtakes the $3.0\;\mathrm{nm}$ barrier in **both** all-$q$ $F^{(2)}_{\mathrm{LP}}$ ($7.422$ vs. $7.027\;\mathrm{W\,m}^{-2}$) and the low-$q$ out-coupling window $q \le 0.25\;\mathrm{nm}^{-1}$ ($2.977$ vs. $1.860\;\mathrm{W\,m}^{-2}$), as well as $F^{(1)}_{\mathrm{UP}}(0.14)$ ($1.4548$ vs. $1.2683$), while carrying $53.3\%$ of the current density ($3.2440\times 10^6$ vs. $6.0810\times 10^6\;\mathrm{A\,cm}^{-2}$)—a $\sim 3.0\times$ higher low-$q$ wall-plug efficiency due to larger barrier interaction volume and stronger low-$q$ photonic content $\xi_{\mathbf{q}}^\pm$.
- **Strict positivity $F^{(1)}(q) > 1$ and $F^{(2)} > 0$ for both LP and UP:** Under detailed-balance-preserving SCBA kinetics, both branches show strictly positive net emission ($F^{(1)} > 1$ for all $q$, $F^{(2)} > 0$ for both all-$q$ and $q \le 0.25\;\mathrm{nm}^{-1}$).
- **Converged self-consistent hot-LTP back-action ($V = 1.20\;\mathrm{V}, \gamma_{\mathrm{LO}} = 2\times 10^{10}\;\mathrm{s}^{-1}$, both OFF and ON converged to $\le 10^{-6}$):** Feeding the hot stationary polariton occupation ($F^{(1)}_{\mathrm{LP},\max} \approx 3.72\text{–}3.78$) back into $\Sigma^{\lessgtr,R}_{\mathrm{LTP}}$ strongly enhances the in-barrier scattering rate $\Gamma_{\mathrm{bar}}$ by $+38.2\%$ ($2.26 \to 3.12\;\mathrm{meV}$) for $d = 3.0\;\mathrm{nm}$ and $+45.1\%$ ($3.46 \to 5.03\;\mathrm{meV}$) for $d = 4.0\;\mathrm{nm}$, while shifting $J$ and $F^{(2)}_{\mathrm{LP}}$ modestly: $-0.15\%$ ($6.0822\times 10^6 \to 6.0732\times 10^6\;\mathrm{A\,cm}^{-2}$) and $-0.20\%$ ($6.581 \to 6.568\;\mathrm{W\,m}^{-2}$) for $3.0\;\mathrm{nm}$, and $-0.04\%$ ($3.2442\times 10^6 \to 3.2428\times 10^6\;\mathrm{A\,cm}^{-2}$) and $+0.00\%$ ($5.920 \to 5.920\;\mathrm{W\,m}^{-2}$) for $4.0\;\mathrm{nm}$.
- **Spatial charge-density and potential profiles at $z = (-15, -10, -5, 0, +2, +5, +10, +15)\;\mathrm{nm}$:**
  - $d = 3.0\;\mathrm{nm}, V = 0.60\;\mathrm{V}$: $n(z) = (0.54, 0.39, 0.45, 1.52, 11.32, 14.25, 10.45, 11.41)\times 10^{17}\;\mathrm{cm}^{-3}$; $\phi(0)-\phi_L = -0.4278\;\mathrm{V}$, $\phi_R - \phi_L = -0.5854\;\mathrm{V}$.
  - $d = 3.0\;\mathrm{nm}, V = 1.00\;\mathrm{V}$: $n(z) = (1.21, 1.33, 1.51, 4.48, 14.27, 8.45, 9.45, 9.82)\times 10^{17}\;\mathrm{cm}^{-3}$; $\phi(0)-\phi_L = -0.6139\;\mathrm{V}$, $\phi_R - \phi_L = -0.9383\;\mathrm{V}$.
  - $d = 4.0\;\mathrm{nm}, V = 0.60\;\mathrm{V}$: $n(z) = (0.27, 0.13, 0.15, 0.84, 7.82, 19.06, 10.26, 10.29)\times 10^{17}\;\mathrm{cm}^{-3}$; $\phi(0)-\phi_L = -0.4486\;\mathrm{V}$, $\phi_R - \phi_L = -0.5929\;\mathrm{V}$.
  - $d = 4.0\;\mathrm{nm}, V = 1.00\;\mathrm{V}$: $n(z) = (0.43, 0.48, 0.55, 2.68, 13.92, 16.73, 14.84, 11.53)\times 10^{17}\;\mathrm{cm}^{-3}$; $\phi(0)-\phi_L = -0.7081\;\mathrm{V}$, $\phi_R - \phi_L = -0.9686\;\mathrm{V}$.

## Claim

partial result

## Which open part

This addresses the open parts of Physics Commons problem **PC-4406 (PC-004406)** posed in Gubbin *et al.* (`arXiv:2407.00430`) within the single-$\Gamma$-band NEGF–SCBA–Poisson–LTP framework, with explicit scope boundaries on dynamical stability and high-bias band structure:
1. **Solved (high-bias coupled transport & polariton generation):** Overcomes the $\sim 0.45\;\mathrm{V}$ fixed-point convergence breakdown and computes tightly converged ($\le 10^{-6}$ update and residual), current-conserving ($|\Delta J|/J \le 0.0006\%$) charge-density profiles $n(z)$, Hartree potentials $\phi(z)$, mode-resolved $F^{(1)}(q, V)$, and $F^{(2)}(V)$ for $d = 3.0$ and $4.0\;\mathrm{nm}$ across $V \in [0, 1.20]\;\mathrm{V}$ with self-consistent bulk GaAs LO + barrier LTP scattering and mode-resolved hot-LTP $N_{\mathbf{q}}^{\mathrm{ss}}$ back-action.
2. **Solved (ballistic TD-Hartree, Gummel, bosonic, and circuit stability):** Derives from explicit evolution equations (i) why the ballistic Gummel fixed-point map loses contractivity near $0.43\text{–}0.46\;\mathrm{V}$, (ii) time-dependent ballistic Hartree–Poisson (TD-NEGF RPA) linear instability above $\sim 0.43\;\mathrm{V}$ ($3\;\mathrm{nm}$, sub-THz Hopf pair coalescing into two purely growing modes) and $\sim 0.453\;\mathrm{V}$ ($4\;\mathrm{nm}$, direct zero-frequency sign change), (iii) bosonic rate stability ($\gamma_{\mathrm{eff}}/\gamma \ge 1$) up to $1.20\;\mathrm{V}$, and (iv) macroscopic circuit stability ($dJ/dV > 0$) up to $1.20\;\mathrm{V}$.
3. **Partial / open beyond current scope:** Under SCBA, finite-frequency stability is audited via the dressed-propagator (frozen-$\Sigma_{\mathrm{scat}}$) RPA bubble operator $\mathcal{E}_{\mathrm{int}}^{\mathrm{bub}}(\hbar\omega)$—which confirms complete stabilization at $V = 0.45\;\mathrm{V}$ for both $d = 3, 4\;\mathrm{nm}$ and positivity across $9/10$ high-bias states, while showing a marginal slow bare-bubble mode ($\mathrm{Im}\,\hbar\omega < 1\;\mathrm{meV}$) at $d = 3.0\;\mathrm{nm}, V = 0.80\;\mathrm{V}$. Full-vertex time-dependent SCBA stability (retaining dynamical conserving vertex corrections $\delta\Sigma_{\mathrm{scat}}(\hbar\omega)/\delta\phi(\hbar\omega)$) and multi-valley GaAs $\Gamma$–$L$ intervalley transport above $V \approx 0.8\text{–}1.0\;\mathrm{V}$ remain open.

## Derivation

### 1. Device Hamiltonian, Nonlocal LTP Model, and Corrected Conventions of `arXiv:2407.00430`

The heterostructure along $z$ consists of semi-infinite GaAs leads ($N_D = 10^{18}\;\mathrm{cm}^{-3}$, simulated with lead length $L_{\mathrm{lead}} = 30\;\mathrm{nm}$ and benchmarked against $50\;\mathrm{nm}$), symmetric $10\;\mathrm{nm}$ GaAs access regions ($N_D = 10^{12}\;\mathrm{cm}^{-3}$), and a central $\mathrm{Al}_{0.24}\mathrm{Ga}_{0.76}\mathrm{As}$ barrier ($d \in \{3, 4\}\;\mathrm{nm}$, $\Delta E_c = 0.30\;\mathrm{eV}$, $N_D = 10^{12}\;\mathrm{cm}^{-3}$) at $T = 300\;\mathrm{K}$ ($k_B T = 25.852\;\mathrm{meV}$). Material parameters follow `arXiv:2407.00430` Sec. III.A: $m_{\mathrm{GaAs}}^* = 0.063\,m_e$, $m_{\mathrm{AlGaAs}}^* = 0.083\,m_e$, $\epsilon_{\mathrm{st}}^{\mathrm{GaAs}} = 12.90$, $\epsilon_{\mathrm{st}}^{\mathrm{AlGaAs}} = 12.21$, $\epsilon_\infty^{\mathrm{GaAs}} = 10.89$, and $\epsilon_\infty^{\mathrm{AlGaAs}} = 10.230$, giving bulk lead Fermi energy $E_F = 46.173\;\mathrm{meV}$ above the lead conduction-band edge.

The 1D variable-mass effective-mass Hamiltonian at in-plane wavevector $k_\parallel$ is
$$\mathcal{H}_0(k_\parallel) = -\frac{\hbar^2}{2}\frac{d}{dz}\frac{1}{m^*(z)}\frac{d}{dz} + E_c(z) - e\phi(z) + \frac{\hbar^2 k_\parallel^2}{2 m^*(z)},$$
discretized on a uniform mesh $\Delta z$ with symmetric hoppings $t_{i,i+1} = \hbar^2/[(m_i + m_{i+1})\Delta z^2]$ and on-site diagonals $D_i(k_\parallel) = t_{i-1,i} + t_{i,i+1} + E_{c,i} - e\phi_i + \hbar^2 k_\parallel^2/(2 m_i)$ (correcting the missing square on $\Delta$ in Eq. (A4a) of `arXiv:2407.00430`). The Poisson equation $\frac{d}{dz}[\epsilon_{\mathrm{st}}(z)\epsilon_0\frac{d\phi}{dz}] + e[N_D(z) - n(z)] = 0$ uses homogeneous Neumann boundary conditions ($\partial_z\phi = 0$ at outer lead ends, matching `arXiv:2407.00430` App. A.3 and Fig. 3), with right lead as emitter ($\mu_R = E_F + eV$, $\phi_R \approx -V$) and left lead as collector ($\mu_L = E_F$, $\phi_L \approx 0$).

Restoring two typographical conventions verified against the companion papers `arXiv:2105.13219` (Eq. (15)) and `arXiv:2206.03812` (Eq. (4)) reproduces `arXiv:2407.00430` Fig. 2 to $< 10^{-4}\;\mathrm{meV}$:
- Confined LO wavevector $\zeta_1 = \pi/d$ (`arXiv:2206.03812` Eq. (4), fixing the printed $\zeta_n = 2(n-1)\pi/d$ in `arXiv:2407.00430` which vanishes at $n=1$).
- Polariton coupling $|\Theta_{\mathbf{q}}|^2 = 4|\Omega_{\mathbf{q}}|^2 = \frac{8\beta_L^2}{d^2}\frac{\omega_L^2 - (\omega_{\mathbf{q}}^{\mathrm{SP}})^2}{\omega_{\mathbf{q}}^{\mathrm{SP}}\omega_{\mathbf{q}}^{\mathrm{L}}}$ (`arXiv:2105.13219` Eq. (15)), giving $\omega_{\mathbf{q}}^\pm = \sqrt{\frac{1}{2}[(\omega_{\mathbf{q}}^{\mathrm{SP}})^2 + (\omega_{\mathbf{q}}^{\mathrm{L}})^2 \pm \sqrt{((\omega_{\mathbf{q}}^{\mathrm{SP}})^2 - (\omega_{\mathbf{q}}^{\mathrm{L}})^2)^2 + 4|\Theta_{\mathbf{q}}|^2\omega_{\mathbf{q}}^{\mathrm{SP}}\omega_{\mathbf{q}}^{\mathrm{L}}}]}$ and Hopfield weights $|X_{\mathbf{q}}^{\mathrm{LP}}|^2 = \frac{1}{2}[1 + (\omega_{\mathbf{q}}^{\mathrm{SP}} - \omega_{\mathbf{q}}^{\mathrm{L}})/\sqrt{(\omega_{\mathbf{q}}^{\mathrm{SP}} - \omega_{\mathbf{q}}^{\mathrm{L}})^2 + 4|\Theta_{\mathbf{q}}|^2}]$, $|X_{\mathbf{q}}^{\mathrm{UP}}|^2 = 1 - |X_{\mathbf{q}}^{\mathrm{LP}}|^2$, $|Y_{\mathbf{q}}^\pm|^2 = 1 - |X_{\mathbf{q}}^\pm|^2$.
- Thin-film LTP parameters fitted to `arXiv:2407.00430` Fig. 2: $\hbar\omega_L = 37.6000\;\mathrm{meV}$, $\hbar\omega_T = 35.2688\;\mathrm{meV}$, $\hbar\beta_L = 4.218365\;\mathrm{meV\cdot nm}$, and $\epsilon_c/\epsilon_\infty = 1.2610047$.

### 2. Static-Jacobian Critique, Gummel Fixed-Point Map, and TD-Hartree–Poisson Stability

#### (a) Why static $J_{\mathrm{SP}}$ eigenvalues do not determine dynamical stability
For any stationary solution $\mathbf{F}(\boldsymbol{\phi}_*) = \mathbf{0}$, left-multiplying the algebraic residual by an invertible diagonal matrix $P = D^{-1} = \mathrm{diag}(|J_{\mathrm{SP}}|)^{-1}$ yields an equivalent static equation $\tilde{\mathbf{F}}(\boldsymbol{\phi}) = P\mathbf{F}(\boldsymbol{\phi}) = \mathbf{0}$ with the same stationary solutions, yet transforms the Jacobian as $J_{\mathrm{SP}} \mapsto P J_{\mathrm{SP}}$ (which is not a similarity transformation and does not preserve eigenvalues). Only $\det J_{\mathrm{SP}} = 0$ (fold/saddle-node singularity) is invariant under left-rescaling, and our singular-value audit shows $\sigma_{\min}(J_{\mathrm{SP}}) \ge 1.68\times 10^{-2}$ everywhere along the ballistic branches. At $d = 3.0\;\mathrm{nm}, V = 0.436\;\mathrm{V}$, $\max\mathrm{Re}\,\lambda(J_{\mathrm{SP}}) = +1.66\times 10^{-3} > 0$ flips sign to $\max\mathrm{Re}\,\lambda(D^{-1}J_{\mathrm{SP}}) = -1.14\times 10^{-4} < 0$. Hence stability must be derived from an explicit iterative or time-dependent equation.

#### (b) Discrete-time Gummel predictor–corrector map (`arXiv:2407.00430` App. A.3–A.4)
One step of the standard Gummel predictor–corrector map $\boldsymbol{\phi}^{(k+1)} = \mathcal{G}(\boldsymbol{\phi}^{(k)})$ solves
$$A\boldsymbol{\phi}^{(k+1)} + \frac{e}{\epsilon_0}\!\left[\mathbf{N}_D - \mathbf{n}_{\mathrm{pred}}\!\left(\boldsymbol{\phi}^{(k+1)};\, \mathbf{n}[\boldsymbol{\phi}^{(k)}]\right)\right] = \mathbf{0},$$
where $n_{\mathrm{pred},i} = N_{c,i}\mathcal{F}_{1/2}\!\left(\eta_{0,i} + e(\phi^{(k+1)}_i - \phi^{(k)}_i)/(k_B T)\right)$ with $\mathcal{F}_{1/2}(\eta_{0,i}) = n_i[\boldsymbol{\phi}^{(k)}]/N_{c,i}$. Differentiating implicitly at $\boldsymbol{\phi}_* = \mathcal{G}(\boldsymbol{\phi}_*)$ gives
$$J_{\mathrm{pred}}\,\delta\boldsymbol{\phi}^{(k+1)} - \frac{e}{\epsilon_0}\left(\frac{\partial\mathbf{n}}{\partial\boldsymbol{\phi}} - \mathrm{diag}\frac{\partial\mathbf{n}_{\mathrm{pred}}}{\partial\boldsymbol{\phi}}\right)\delta\boldsymbol{\phi}^{(k)} = \mathbf{0} \implies \delta\boldsymbol{\phi}^{(k+1)} = M_{\mathrm{Gummel}}\,\delta\boldsymbol{\phi}^{(k)}, \quad M_{\mathrm{Gummel}} = I - J_{\mathrm{pred}}^{-1} J_{\mathrm{SP}}.$$
Because $M_{\mathrm{Gummel}} = I - J_{\mathrm{pred}}^{-1} J_{\mathrm{SP}}$ is invariant under $\mathbf{F} \mapsto P\mathbf{F}$ (both $J_{\mathrm{pred}}$ and $J_{\mathrm{SP}}$ left-multiply by $P$), its eigenvalues $\mu$ give the scaling-invariant linearized discrete-time convergence rates. Standard iteration diverges when $\rho(M_{\mathrm{Gummel}}) > 1$, and any positive linear under-relaxation $\boldsymbol{\phi}^{(k+1)} = (1-\alpha)\boldsymbol{\phi}^{(k)} + \alpha\mathcal{G}(\boldsymbol{\phi}^{(k)})$ ($\alpha\in(0,1]$) fails whenever $\max\mathrm{Re}\,\mu(M_{\mathrm{Gummel}}) > +1$. Check 3 verifies that ballistic $M_{\mathrm{Gummel}}$ loses contractivity at $0.435\;\mathrm{V}$ ($3\;\mathrm{nm}$, $\rho = 1.2313$) and crosses $\max\mathrm{Re}\,\mu > 1$ by $0.440\;\mathrm{V}$ ($+1.6476$, reaching $+5.1050$ at $0.450\;\mathrm{V}$), while for $4\;\mathrm{nm}$ it jumps from $\rho = 0.3951$ ($0.455\;\mathrm{V}$) to $\max\mathrm{Re}\,\mu = +3.7662$ ($0.460\;\mathrm{V}$).

#### (c) Time-dependent ballistic Hartree–Poisson (TD-NEGF RPA) linear stability
Writing $\mathcal{H}_{\mathrm{bare}}(k_\parallel) = \mathcal{H}_0(k_\parallel) + e\phi$ for the static kinetic-plus-barrier operator, the ballistic time-dependent Hartree (self-consistent RPA) Kadanoff–Baym–Poisson system is
$$i\hbar\partial_t G^<(t,t') = \left[\mathcal{H}_{\mathrm{bare}}(k_\parallel) - e\phi(t)\right] G^<(t,t') + \int dt_1\!\left[\Sigma_{\mathrm{lead}}^R(t-t_1)G^<(t_1,t') + \Sigma_{\mathrm{lead}}^<(t-t_1)G^A(t_1,t')\right], \quad A\boldsymbol{\phi}(t) + \frac{e}{\epsilon_0}[\mathbf{N}_D - \mathbf{n}(t)] = \mathbf{0},$$
where fixing the reservoir voltages at the two contact boundaries sets $\delta\phi_0(t) = \delta\phi_{N-1}(t) = 0$. Linearizing around the stationary state for a harmonic perturbation $\delta\boldsymbol{\phi}(t) = \delta\boldsymbol{\phi}\,e^{-i\omega t}$ with $\mathrm{Im}\,\omega \ge 0$ yields the retarded density–potential response matrix (Kubo/Keldysh bubble),
$$\chi^R_{ij}(\hbar\omega) = \frac{\delta n_i(\hbar\omega)}{\delta\phi_j(\hbar\omega)} = -\frac{2e}{\Delta z}\int\frac{d^2\mathbf{k}_\parallel}{(2\pi)^2}\int\frac{dE}{2\pi}\left[G^R_{ij}(E+\hbar\omega)\,A^<_{ji}(E) + A^<_{ij}(E)\,G^A_{ji}(E-\hbar\omega)\right],$$
where $A^<_{ij}(E) = [G^R(E)(\Gamma_L f_L \mathbf{e}_0\mathbf{e}_0^T + \Gamma_R f_R \mathbf{e}_{N-1}\mathbf{e}_{N-1}^T)G^A(E)]_{ij}$, $G^A_{ji}(E-\hbar\omega) = [G^R_{ij}(E-\hbar\omega^*)]^*$, and the factor $e$ from $\delta\mathcal{H} = -e\,\delta\phi$ equals $1\;\mathrm{eV/V}$ when energies are measured in $\mathrm{eV}$ and $\phi$ in $\mathrm{V}$. Using the exact tridiagonal rank-1 identity $G^R_{ij} = G^R_{i,N-1}G^R_{j,0}/G^R_{0,N-1}$ ($i \le j$) and $G^R_{ij} = G^R_{i,0}G^R_{j,N-1}/G^R_{0,N-1}$ ($i \ge j$), we evaluate $\chi^R(\hbar\omega)$ to machine precision in $O(M N^2)$ via four BLAS matrix multiplications. The linearized interior TD-Hartree–Poisson system is
$$\mathcal{E}_{\mathrm{int}}(\hbar\omega)\,\delta\boldsymbol{\phi}_{\mathrm{int}} = \left[A_{\mathrm{int}} - \frac{e}{\epsilon_0}\chi^R_{\mathrm{int}}(\hbar\omega)\right]\delta\boldsymbol{\phi}_{\mathrm{int}} = \mathbf{0}.$$
A nontrivial exponentially growing mode ($\mathrm{Im}\,\hbar\omega > 0$) exists if and only if the analytic function $D(\hbar\omega) = \det[A_{\mathrm{int}}^{-1}\mathcal{E}_{\mathrm{int}}(\hbar\omega)]$ (which satisfies $D(\hbar\omega)\to 1$ as $|\hbar\omega|\to\infty$ in the UHP and is strictly invariant under left-rescaling) has a zero in the UHP. Since $D(i\gamma)$ is purely real on the positive imaginary axis $\gamma \ge 0$, any sign change of $D(i\gamma)$ guarantees a purely growing mode by the intermediate value theorem, while the argument principle along $\hbar\omega = \omega_r + i\gamma_0$ ($\omega_r \in [0,\infty)$) counts all UHP zeros with $\mathrm{Im}\,\hbar\omega > \gamma_0$. Check 3 verifies $|\chi^R_{\mathrm{int}}(0) - (\partial\mathbf{n}/\partial\boldsymbol{\phi})_{\mathrm{int}}|_\infty = 1.30\times 10^{-18}$, confirms stability at $V = 0.300\;\mathrm{V}$, locates the sub-THz complex Hopf UHP roots at $0.435, 0.436, 0.440\;\mathrm{V}$ and purely growing pair $[3.8796, 5.7654]\;\mathrm{meV}$ at $0.450\;\mathrm{V}$ for $d = 3.0\;\mathrm{nm}$, and identifies the direct zero-frequency crossing between $0.452\;\mathrm{V}$ and $0.453\;\mathrm{V}$ for $d = 4.0\;\mathrm{nm}$.

### 3. Coupled NEGF–SCBA–Poisson–LTP Solver and Optical-Theorem $O(N)$ RGF

To include inelastic scattering self-consistently while preserving Baym–Kadanoff current conservation and equilibrium detailed balance, we solve the coupled Dyson–Keldysh equations on a uniform energy mesh ($dE = \hbar\omega_{\mathrm{LO}}^{\mathrm{GaAs}}/n_{\mathrm{div,LO}} = 4.53125\;\mathrm{meV}$ at $n_{\mathrm{div,LO}} = 8$) and radial momentum grid $k_\parallel \in [0, k_{\max}]$ using a real-arithmetic SIMD $O(N)$ recursive Green's function (RGF) sweep. The semi-infinite lead self-energy uses a small contact broadening $\eta_c = 1.5\;\mathrm{meV}$ in the retarded root ($|e^{ik\Delta z}| < 1$, $\mathrm{Im}\,\Sigma^R < 0$ everywhere), rendering the interior broadening floor unnecessary ($\eta_{\mathrm{floor}} = 0$). Because $\eta_{\mathrm{floor}} = 0$, the optical theorem identity $A^<_i + A^>_i = -2\,\mathrm{Im}\,G^R_{ii}$ holds identically at every site, allowing algebraic reconstruction $A^>_i = -2\,\mathrm{Im}\,G^R_{ii} - A^<_i$ (verified to $4.44\times 10^{-15}$ against brute-force dense inversion in Check 2) while eliminating non-conserving artificial broadening so that link-to-link Baym–Kadanoff current conservation improves to $|\Delta J|/J \le 0.0006\%$ across all 14 bias points.

The diagonal SCBA self-energies combine:
1. **Confined AlGaAs barrier LTPs ($|z_i| \le d/2$)** with mode-resolved self-consistent occupation $N_{\mathrm{eff}}(q) = |X_{\mathbf{q}}^{\mathrm{LP}}|^2 N_{\mathbf{q}}^{\mathrm{ss,LP}} + |X_{\mathbf{q}}^{\mathrm{UP}}|^2 N_{\mathbf{q}}^{\mathrm{ss,UP}}$:
   $$\Sigma_i^{\lessgtr,\mathrm{LTP}}(E,k) = C_{\mathrm{LTP}}\, u^2(z_i)\int\frac{l\,dl\,d\theta}{(2\pi)^2}\frac{1}{q^2+\zeta_1^2}\left[\mathcal{N}_{\mathrm{in/out}}(q)A_i^\lessgtr(E-\hbar\omega_L,l) + \mathcal{N}_{\mathrm{out/in}}(q)A_i^\lessgtr(E+\hbar\omega_L,l)\right],$$
   where $q = |\mathbf{k}-\mathbf{l}|$, $\mathcal{N}_{\mathrm{in}}(q) = N_{\mathrm{eff}}(q)$, $\mathcal{N}_{\mathrm{out}}(q) = N_{\mathrm{eff}}(q) + 1$, $u(z) = \sin[\zeta_1(z+d/2)]$, and $C_{\mathrm{LTP}} = \frac{e^2\hbar}{\epsilon_0\epsilon_\infty^{\mathrm{AlGaAs}} d}\frac{\omega_L^2 - \omega_T^2}{\omega_L} C_{\mathrm{loc}}$ with continuum-to-local-TB matching factor $C_{\mathrm{loc}} = 8d/(\pi^2\Delta z)$.
2. **Uniform taper-free bulk GaAs LO phonons ($|z_i| > d/2$, $\hbar\omega_{\mathrm{LO}}^{\mathrm{GaAs}} = 36.25\;\mathrm{meV}$)** with screened Fröhlich kernel ($q_0^{\mathrm{GaAs}} = 0.25\;\mathrm{nm}^{-1}$),
   $$W_{\mathrm{GaAs}}(k,l) = \frac{1}{2\pi\sqrt{(k^2 + l^2 + (q_0^{\mathrm{GaAs}})^2)^2 - 4k^2 l^2}}, \qquad C_{\mathrm{GaAs}} = \frac{e^2\hbar\omega_{\mathrm{LO}}^{\mathrm{GaAs}}}{2\epsilon_0\Delta z}\left(\frac{1}{\epsilon_\infty^{\mathrm{GaAs}}} - \frac{1}{\epsilon_{\mathrm{st}}^{\mathrm{GaAs}}}\right).$$
   Using uniform taper-free GaAs LO throughout eliminates the inconsistency between tapered and untapered runs in the earlier submission (the cosine-tapered variant is retained as an explicit row in the Check 7 sensitivity table, shifting $J$ by $+1.99\%$ at $0.60\;\mathrm{V}$).

To guarantee strict convergence to $\le 10^{-6}$ at every bias point, we replace the earlier fixed-iteration damped Gummel loop with **Good Broyden quasi-Newton acceleration on the Gummel residual $\mathbf{f}(\boldsymbol{\phi}) = \boldsymbol{\phi} - \mathcal{G}(\boldsymbol{\phi})$**, wrapped around inner Anderson-accelerated SCBA self-energy convergence (with coupled $N_{\mathbf{q}}^{\mathrm{ss}}$ updates and adaptive inner tolerance tightening to $2\times 10^{-8}$). Every converged state is verified post-hoc against all four criteria: Poisson predictor update $\|\mathcal{G}(\boldsymbol{\phi}) - \boldsymbol{\phi}\|_\infty \le 10^{-6}\;\mathrm{V}$, full $N$-site Poisson residual $\|A\boldsymbol{\phi} + (e/\epsilon_0)(\mathbf{N}_D - \mathbf{n})\|_\infty \le 10^{-6}\;\mathrm{V\,nm}^{-2}$, SCBA self-energy residual $\le 10^{-7}\;\mathrm{eV}$, and LTP occupation residual $\le 10^{-6}$.

### 4. Detailed-Balance LTP Rates, $F^{(1)}$, $F^{(2)}$, and Dressed-Bubble SCBA RPA

Correcting the swapped $E \mp \hbar\omega$ shifts in `arXiv:2407.00430` Eq. (21) enforces Keldysh detailed balance ($\Gamma^{\mathrm{in}}/\Gamma^{\mathrm{out}} = e^{-\hbar\omega/k_B T}$ at $V=0$):
$$\Gamma_{\mathbf{q},b}^{\mathrm{in/out}} = \frac{2}{\hbar} A|U_{\mathbf{q}}|^2 |X_{\mathbf{q}}^b|^2 \sum_{i\in\mathrm{bar}} C_{\mathrm{loc}} u^2(z_i)\int\frac{d^2\mathbf{k}}{(2\pi)^2}\int\frac{dE}{2\pi}\, A_i^>(E,\mathbf{k})\,A_i^<(E \pm \hbar\omega_{\mathbf{q}}^b,\mathbf{k}-\mathbf{q}),$$
with $A|U_{\mathbf{q}}|^2 = \frac{e^2\hbar}{\epsilon_0\epsilon_\infty^{\mathrm{AlGaAs}} d}\frac{\omega_L^2 - \omega_T^2}{\omega_{\mathbf{q}}^{\mathrm{L}}(q^2+\zeta_1^2)}$. Together with the mode-dependent LTP damping $\gamma_{\mathbf{q},b} = \gamma_{\mathrm{LO}}(1 - \frac{1}{2}|Y_{\mathbf{q}}^b|^2)$ (`arXiv:2206.03812` App. A), the time-dependent bosonic rate equation (`arXiv:2206.03812` Eqs. (8)–(9)) gives
$$\dot{N}_{\mathbf{q},b} = \gamma_{\mathbf{q},b}(N_{\mathrm{BE}} - N_{\mathbf{q},b}) + (1 + N_{\mathbf{q},b})\Gamma_{\mathbf{q},b}^{\mathrm{in}} - N_{\mathbf{q},b}\Gamma_{\mathbf{q},b}^{\mathrm{out}} = -\gamma_{\mathrm{eff}}(\mathbf{q},b)\left(N_{\mathbf{q},b} - N_{\mathbf{q},b}^{\mathrm{ss}}\right),$$
$$N_{\mathbf{q},b}^{\mathrm{ss}} = \frac{N_{\mathrm{BE}}\gamma_{\mathbf{q},b} + \Gamma_{\mathbf{q},b}^{\mathrm{in}}}{\gamma_{\mathrm{eff}}(\mathbf{q},b)}, \quad F^{(1)}_b(q) = \frac{N_{\mathbf{q},b}^{\mathrm{ss}}}{N_{\mathrm{BE}}}, \quad F^{(2)}_b = \frac{1}{2\pi}\int_0^{q_{\max}} dq\,q\,\hbar\omega_{\mathbf{q}}^b\,\xi_{\mathbf{q}}^b\,\Gamma_{\mathbf{q},b}^{\mathrm{net}},$$
where $\gamma_{\mathrm{eff}}(\mathbf{q},b) = \gamma_{\mathbf{q},b} + \Gamma_{\mathbf{q},b}^{\mathrm{out}} - \Gamma_{\mathbf{q},b}^{\mathrm{in}}$, $\Gamma_{\mathbf{q},b}^{\mathrm{net}} = (1+N_{\mathbf{q},b}^{\mathrm{ss}})\Gamma_{\mathbf{q},b}^{\mathrm{in}} - N_{\mathbf{q},b}^{\mathrm{ss}}\Gamma_{\mathbf{q},b}^{\mathrm{out}}$, and $\xi_{\mathbf{q}}^b = c^{-1}|d\omega_{\mathbf{q}}^{\mathrm{SP}}/dq|\,|Y_{\mathbf{q}}^b|^2$.

For the SCBA dressed-propagator RPA diagnostic (Check 6), replacing the ballistic $G^R$ and $A^<$ by the converged SCBA Green's functions $G^R_{\mathrm{SCBA}}$ and $A^<_{\mathrm{SCBA}}$ (holding $\Sigma_{\mathrm{scat}}^{\lessgtr,R}$ fixed, i.e., omitting dynamical vertex corrections $\delta\Sigma_{\mathrm{scat}}(\hbar\omega)/\delta\phi(\hbar\omega)$) yields an algebraically equivalent $O(MN^2)$ rank-1 + cumulative-sum evaluation of $\chi_{\mathrm{SCBA,bub}}^R(\hbar\omega)$ (verified against brute-force dense inversion at complex $\hbar\omega = 12 + 3i\;\mathrm{meV}$ to $3.36\times 10^{-17}$ in Check 2), giving $\mathcal{E}_{\mathrm{int}}^{\mathrm{bub}}(\hbar\omega) = A_{\mathrm{int}} - (e/\epsilon_0)\chi_{\mathrm{int}}^{R,\mathrm{bub}}(\hbar\omega)$ and the interior dressed-bubble Gummel matrix $M_{g,\mathrm{int}} = I - J_{\mathrm{pred,int}}^{-1}\mathcal{E}_{\mathrm{int}}^{\mathrm{bub}}(0)$.

### 5. Convergence, Parameter Sensitivity, and High-Bias Lead-Length Audit

Every row below is generated directly by `verify.py` (Check 7) at $d = 3.0\;\mathrm{nm}, V = 0.60\;\mathrm{V}$ and converged strictly to $\le 10^{-6}$ in both Poisson update and full-grid Poisson residual (matching Check 5's baseline row identically):

| Configuration ($d=3.0\;\mathrm{nm}, V=0.60\;\mathrm{V}$) | $\lVert\Delta\phi\rVert_\infty$ (V) | Poisson res. (V/nm$^2$) | $J$ ($\mathrm{A\,cm}^{-2}$) | $\Delta J$ vs. base | $n(0)$ ($\mathrm{cm}^{-3}$) | $F^{(1)}_{\mathrm{LP}}(0.14)$ | $F^{(2)}_{\mathrm{LP}}$ all / $q\le 0.25$ ($\mathrm{W\,m}^{-2}$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline (Check 5: $\Delta z=0.50$, $L=30$, $n_{\mathrm{div}}=8$, $N_k=36$) | $1.75\times 10^{-7}$ | $1.09\times 10^{-7}$ | $7.3993\times 10^5$ | $+0.00\%$ | $1.518\times 10^{17}$ | 1.01752 | 0.329 / 0.152 |
| Fine spatial mesh ($\Delta z = 0.25\;\mathrm{nm}$) | $6.32\times 10^{-7}$ | $3.35\times 10^{-7}$ | $7.4175\times 10^5$ | $+0.25\%$ | $1.490\times 10^{17}$ | 1.01772 | 0.332 / 0.153 |
| Longer leads ($L_{\mathrm{lead}} = 50\;\mathrm{nm}$) | $6.79\times 10^{-7}$ | $6.13\times 10^{-7}$ | $7.3002\times 10^5$ | $-1.34\%$ | $1.508\times 10^{17}$ | 1.01743 | 0.326 / 0.151 |
| Finer energy mesh ($n_{\mathrm{div,LO}} = 12$) | $7.98\times 10^{-7}$ | $5.32\times 10^{-7}$ | $7.3940\times 10^5$ | $-0.07\%$ | $1.517\times 10^{17}$ | 1.01742 | 0.330 / 0.151 |
| Finer $k_\parallel$ mesh ($N_k = 56, k_{\max} = 2.0\;\mathrm{nm}^{-1}$) | $7.40\times 10^{-7}$ | $8.54\times 10^{-7}$ | $7.4243\times 10^5$ | $+0.34\%$ | $1.523\times 10^{17}$ | 1.01750 | 0.332 / 0.151 |
| Cosine-tapered GaAs LO profile | $6.45\times 10^{-7}$ | $4.06\times 10^{-7}$ | $7.5465\times 10^5$ | $+1.99\%$ | $1.540\times 10^{17}$ | 1.01798 | 0.337 / 0.155 |
| Contact broadening $\eta_c = 0.5\;\mathrm{meV}$ | $4.79\times 10^{-7}$ | $4.05\times 10^{-7}$ | $7.4137\times 10^5$ | $+0.20\%$ | $1.522\times 10^{17}$ | 1.01750 | 0.328 / 0.151 |
| Contact broadening $\eta_c = 3.0\;\mathrm{meV}$ | $7.69\times 10^{-8}$ | $5.53\times 10^{-8}$ | $7.3969\times 10^5$ | $-0.03\%$ | $1.517\times 10^{17}$ | 1.01752 | 0.329 / 0.152 |
| GaAs LO screening $q_0^{\mathrm{GaAs}} = 0.15\;\mathrm{nm}^{-1}$ | $6.95\times 10^{-7}$ | $6.26\times 10^{-7}$ | $6.7682\times 10^5$ | $-8.53\%$ | $1.453\times 10^{17}$ | 1.01327 | 0.249 / 0.116 |
| GaAs LO screening $q_0^{\mathrm{GaAs}} = 0.40\;\mathrm{nm}^{-1}$ | $6.25\times 10^{-7}$ | $4.94\times 10^{-7}$ | $8.4616\times 10^5$ | $+14.36\%$ | $1.636\times 10^{17}$ | 1.02464 | 0.471 / 0.212 |
| Optical phonon damping $\gamma_{\mathrm{LO}} = 2\times 10^{10}\;\mathrm{s}^{-1}$ | $4.18\times 10^{-7}$ | $2.20\times 10^{-7}$ | $7.3994\times 10^5$ | $+0.00\%$ | $1.518\times 10^{17}$ | 1.16799 | 0.318 / 0.145 |
| Optical phonon damping $\gamma_{\mathrm{LO}} = 5\times 10^{11}\;\mathrm{s}^{-1}$ | $1.57\times 10^{-7}$ | $1.01\times 10^{-7}$ | $7.3992\times 10^5$ | $-0.00\%$ | $1.518\times 10^{17}$ | 1.00703 | 0.329 / 0.152 |

Discretization errors at $V = 0.60\;\mathrm{V}$ are $\le 0.34\%$ across spatial, energy, and momentum refinements and $-1.34\%$ for $L_{\mathrm{lead}} = 50\;\mathrm{nm}$ (while physical GaAs LO screening $q_0^{\mathrm{GaAs}} \in [0.15, 0.40]\;\mathrm{nm}^{-1}$ produces $-8.53\%$ to $+14.36\%$ variation in $J$ and $0.249\text{–}0.471\;\mathrm{W\,m}^{-2}$ in $F^{(2)}_{\mathrm{LP}}$). At $V = 1.00\;\mathrm{V}$ ($d = 3.0\;\mathrm{nm}$), extending $L_{\mathrm{lead}}$ from $30$ to $50\;\mathrm{nm}$ ($p_{\mathrm{err}} = 5.51\times 10^{-7}\;\mathrm{V}$, $p_{\mathrm{res}} = 4.28\times 10^{-7}\;\mathrm{V\,nm}^{-2}$) shifts $J$ from $3.2822\times 10^6$ to $3.7455\times 10^6\;\mathrm{A\,cm}^{-2}$ ($+14.11\%$) and $F^{(2)}_{\mathrm{LP}}$ from $3.282$ to $4.055\;\mathrm{W\,m}^{-2}$, confirming the finite-lead boundary effect above $\sim 0.8\;\mathrm{V}$.

## Verification

The self-contained Python 3 script `verify.py` (using only the Python standard library, `numpy`, and `scipy`, with single-threaded BLAS and zero network or external file I/O) executes seven independent verification checks:
1. **Check 1:** Thin-film LTP dispersion, Hopfield coefficients, and sum rules against `arXiv:2407.00430` Fig. 2.
2. **Check 2:** Algebraic equivalence of the optical-theorem $O(N)$ SIMD RGF sweep (both $A^<$ and $A^>$) and the $O(MN^2)$ SCBA RPA-bubble response $\chi^R(\hbar\omega)$ against brute-force dense matrix inversion ($< 10^{-13}$).
3. **Check 3:** Ballistic NEGF–Poisson reproduction of `arXiv:2407.00430` Figs. 3–4, static-$J_{\mathrm{SP}}$ nonsingularity and diagonal-rescaling non-invariance audit, Gummel fixed-point spectral radius $\rho(M_{\mathrm{Gummel}})$, and time-dependent ballistic Hartree–Poisson (TD-NEGF RPA) stability operator $\mathcal{E}_{\mathrm{int}}(\hbar\omega)$ (identity $|\chi^R(0) - \partial n/\partial\phi|_{\mathrm{int}} < 10^{-14}$, stability at $0.300\;\mathrm{V}$, sub-THz Hopf UHP roots and purely growing IVT pair for $3\;\mathrm{nm}$, and direct zero-frequency crossing for $4\;\mathrm{nm}$).
4. **Check 4:** Verification that barrier-LTP-only SCBA fails to stabilize the emitter access region at $V = 0.45\;\mathrm{V}$ ($80.4\;\mathrm{mV}$ emitter-lead potential distortion and $3.2\times$ inflated current).
5. **Check 5:** Tightly converged ($\|\Delta\phi\|_\infty \le 10^{-6}\;\mathrm{V}$, full-grid Poisson residual $\le 10^{-6}\;\mathrm{V\,nm}^{-2}$, SCBA residual $\le 10^{-7}\;\mathrm{eV}$, LTP occupation residual $\le 10^{-6}$) coupled NEGF–SCBA–Poisson–LTP transport across all 14 bias points ($d = 3.0, 4.0\;\mathrm{nm}$; $V \in [0, 1.20]\;\mathrm{V}$), asserting equilibrium detailed balance, Baym–Kadanoff current conservation ($|\Delta J|/J < 0.05\%$, achieved $\le 0.0006\%$), strictly positive $dJ/dV > 0$, positive $F^{(1)} > 1$ and $F^{(2)} > 0$, and bosonic rate stability $\min(\gamma_{\mathrm{eff}}/\gamma) \ge 0.9999$.
6. **Check 6:** SCBA dressed-bubble TD-NEGF RPA audit across all 10 high-bias states ($d = 3, 4\;\mathrm{nm}$; $V = 0.45\text{–}1.20\;\mathrm{V}$, including full complex contours at $0.45\;\mathrm{V}$ and at the marginal $d=3.0\;\mathrm{nm}, 0.80\;\mathrm{V}$ point), plus converged ($\le 10^{-6}$) hot-LTP $N_{\mathbf{q}}^{\mathrm{ss}}$ back-action OFF vs. ON at $V = 1.20\;\mathrm{V}, \gamma_{\mathrm{LO}} = 2\times 10^{10}\;\mathrm{s}^{-1}$ for both $d = 3.0$ and $4.0\;\mathrm{nm}$.
7. **Check 7:** Full 12-row convergence and parameter-sensitivity table at $d = 3.0\;\mathrm{nm}, V = 0.60\;\mathrm{V}$ (reusing the same Check 5 baseline state) plus high-bias $L_{\mathrm{lead}} = 50\;\mathrm{nm}$ audit at $V = 0.60$ and $1.00\;\mathrm{V}$, asserting $\le 10^{-6}$ convergence on every single run.

Running `python3 -u verify.py` completed with **exit code 0** in **63.76 s** with the following verbatim output:

```text
====================================================================================
PC-4406 (PC-004406) VERIFICATION SUITE: HIGH-BIAS ALGAAS LTP TUNNEL BARRIER (workers=10)
====================================================================================

[CHECK 1 PASS] LTP Dispersion & Hopfield (zeta_1=pi/d, |Theta|^2=4|Omega|^2) [0.00s]
  d=3 nm @ q=0.14 nm^-1: hw_LP=36.8926 meV, hw_UP=37.5637 meV, |X_LP|^2=0.4184, |X_UP|^2=0.5816
  d=4 nm @ q=0.14 nm^-1: hw_LP=36.8797 meV, hw_UP=37.5733 meV, |X_LP|^2=0.3082, |X_UP|^2=0.6918

[CHECK 2 PASS] SIMD O(N) RGF err=4.44e-15, Optical Theorem err=3.55e-15, O(MN^2) SCBA-RPA bubble err=3.36e-17 [0.00s]

[CHECK 3] Ballistic NEGF-Poisson: Figs. 3-4, Static-J Audit, Gummel Map & Exact TD-Hartree RPA (EF=46.173 meV):
  --- Ballistic d=3.0 nm (L_lead=30 nm, dz=0.50 nm) ---
      V   |     J (A/cm^2) |  phiR-phiL |    res  | smin(J) |  maxRe(J) | maxRe(D^-1 J) | rho(M_gum) | maxRe(M_gum)
    0.000 |     0.0000e+00 |   +0.00000 | 8.1e-12 | 1.97e-01 | -1.97e-01 |     -1.93e-03 |     0.0327 |      +0.0327
    0.300 |     2.0233e+05 |   -0.29685 | 6.8e-14 | 1.47e-01 | -1.47e-01 |     -1.43e-03 |     0.0496 |      +0.0496
    0.375 |     2.9553e+05 |   -0.36983 | 3.5e-13 | 1.30e-01 | -1.31e-01 |     -1.28e-03 |     0.1604 |      +0.0549
    0.420 |     3.6353e+05 |   -0.41232 | 1.0e-12 | 1.00e-01 | -1.14e-01 |     -1.11e-03 |     0.3341 |      +0.0622
    0.435 |     3.9328e+05 |   -0.42466 | 1.7e-14 | 3.98e-02 | -9.28e-02 |     -9.11e-04 |     1.2313 |      +0.4744
    0.436 |     3.9584e+05 |   -0.42529 | 2.6e-14 | 3.66e-02 | +1.66e-03 |     -1.14e-04 |     1.4166 |      +0.6374
    0.440 |     4.0665e+05 |   -0.42767 | 2.8e-14 | 3.32e-02 | +6.42e-01 |     +5.13e-03 |     2.2726 |      +1.6476
    0.450 |     4.3184e+05 |   -0.43430 | 3.1e-14 | 4.71e-02 | +2.75e+00 |     +2.46e-02 |     5.1050 |      +5.1050
  --- Ballistic d=4.0 nm (L_lead=30 nm, dz=0.50 nm) ---
      V   |     J (A/cm^2) |  phiR-phiL |    res  | smin(J) |  maxRe(J) | maxRe(D^-1 J) | rho(M_gum) | maxRe(M_gum)
    0.000 |     0.0000e+00 |   +0.00000 | 8.0e-12 | 1.86e-01 | -1.86e-01 |     -1.82e-03 |     0.0327 |      +0.0327
    0.300 |     6.0540e+04 |   -0.29837 | 1.0e-14 | 1.42e-01 | -1.42e-01 |     -1.38e-03 |     0.0482 |      +0.0482
    0.375 |     9.2749e+04 |   -0.37248 | 1.7e-12 | 1.29e-01 | -1.30e-01 |     -1.26e-03 |     0.0517 |      +0.0517
    0.450 |     1.3489e+05 |   -0.44553 | 3.6e-11 | 9.83e-02 | -1.07e-01 |     -1.04e-03 |     0.2267 |      +0.0570
    0.452 |     1.3628e+05 |   -0.44738 | 1.0e-12 | 8.94e-02 | -1.04e-01 |     -1.01e-03 |     0.2702 |      +0.0753
    0.453 |     1.3700e+05 |   -0.44828 | 1.0e-13 | 8.24e-02 | -1.01e-01 |     -9.85e-04 |     0.3002 |      +0.0973
    0.455 |     1.3852e+05 |   -0.45003 | 7.7e-12 | 6.04e-02 | -9.28e-02 |     -9.05e-04 |     0.3951 |      +0.1769
    0.460 |     1.4621e+05 |   -0.45135 | 2.1e-12 | 1.68e-02 | +2.43e+00 |     +1.79e-02 |     3.7662 |      +3.7662
    0.465 |     1.5231e+05 |   -0.45397 | 3.9e-12 | 3.12e-02 | +3.48e+00 |     +2.96e-02 |     6.1170 |      +6.1170
  --- Exact TD-Hartree / RPA Dynamical Linear Stability (E_int(hw) = A_int - (e/eps0) chi^R_int(hw)) ---
    Identity check |chi^R(0) - dn/dphi|_int = 1.30e-18 (3 nm), 1.30e-18 (4 nm)
    d=3.0 nm V=0.300 V (stable): min_im det=+4.48e+01, N_zeros(Im>1 meV)=+0.0017
    d=3.0 nm V=0.435 V (Hopf UHP): hw = (+0.6856 +0.9401j) meV  [f=0.166 THz, gamma=+1.428 ps^-1] |eig|=2.0e-11
    d=3.0 nm V=0.436 V (Hopf UHP): hw = (+0.6276 +1.2507j) meV  [f=0.152 THz, gamma=+1.900 ps^-1] |eig|=4.2e-12
    d=3.0 nm V=0.440 V (Hopf UHP): hw = (+0.2066 +2.5386j) meV  [f=0.050 THz, gamma=+3.857 ps^-1] |eig|=1.7e-13
    d=3.0 nm V=0.450 V (purely growing IVT: det(0)=+8.62e+03, det(5i meV)=-3.79e+00): hw/i = [3.8796, 5.7654] meV [gamma=5.894, 8.759 ps^-1]
    d=4.0 nm V=0.452 V: det(0)=+4.94e+01, imag roots hw/i = [] meV
    d=4.0 nm V=0.453 V: det(0)=-1.73e+02, imag roots hw/i = [0.0583] meV
    d=4.0 nm V=0.455 V: det(0)=-8.43e+02, imag roots hw/i = [0.3215] meV
    d=4.0 nm V=0.460 V: det(0)=+1.48e+04, imag roots hw/i = [0.968, 3.4606] meV
    d=4.0 nm V=0.465 V: det(0)=+1.58e+04, imag roots hw/i = [2.5689, 5.2572] meV
[CHECK 3 PASS] Ballistic static-J audit, Gummel breakdown & exact TD-Hartree RPA instability verified!

[CHECK 4 PASS] Barrier-LTP-only SCBA fails at V=0.45 V: p_err=5.91e-07 V, p_res=4.09e-07, lead distortion=0.0804 V, J=1.298e+06 vs full-SCBA 4.059e+05 A/cm^2

[CHECK 5] Fully Converged Coupled NEGF-SCBA-Poisson-LTP Transport (taper-free GaAs LO, tol=1e-6):

  --- Convergence Diagnostics: d = 3.0 nm (all 7 biases strictly <= 1e-6) ---
    V   | nit | rgf |  p_err (V) | p_res (V/nm^2) |  s_err (eV) |     n_err  |  dJ (%)
   0.00 |   5 |  18 |   3.33e-08 |       2.28e-08 |    1.58e-10 |   1.11e-16 |     ---
   0.30 |   8 |  40 |   5.06e-07 |       2.07e-07 |    3.02e-10 |   8.50e-12 |  0.0001
   0.45 |  17 | 151 |   8.01e-07 |       3.95e-07 |    5.97e-09 |   7.93e-11 |  0.0001
   0.60 |  15 | 129 |   1.75e-07 |       1.09e-07 |    1.17e-09 |   8.10e-11 |  0.0000
   0.80 |  21 | 215 |   8.13e-07 |       6.91e-07 |    2.11e-09 |   5.91e-10 |  0.0000
   1.00 |  23 | 233 |   2.35e-07 |       1.73e-07 |    1.20e-09 |   6.29e-11 |  0.0000
   1.20 |  30 | 206 |   2.51e-07 |       1.83e-07 |    3.20e-09 |   2.58e-09 |  0.0000

  --- Physical Observables: d = 3.0 nm (gamma_LO = 2e11 s^-1; post-hoc [2e10 s^-1] in brackets) ---
    V   |   J (A/cm^2) | dJ(%) | n(0) cm^-3 | n_well cm^-3 (z_nm)  | F1_LP(0.14) [2e10]  | F1_LP(max)  [2e10]  | F1_UP(0.14) [2e10]  | F2_LP(all/25) | F2_UP(all/25) | min(geff/g)
   0.00 |   5.0760e-12 |   --- |  1.112e+16 |  6.163e+17 (+13.2) |  1.0000 [ 1.0000] |  1.0000 [ 1.0000] |  1.0000 [ 1.0000] | -0.000/-0.000 | -0.000/-0.000 |   1.000000
   0.30 |   1.9554e+05 | 0.000 |  5.207e+16 |  1.151e+18 ( +5.2) |  1.0019 [ 1.0191] |  1.0035 [ 1.0342] |  1.0025 [ 1.0244] |  0.032/0.017 |  0.033/0.017 |   1.000000
   0.45 |   4.0594e+05 | 0.000 |  9.541e+16 |  1.552e+18 ( +4.2) |  1.0059 [ 1.0567] |  1.0106 [ 1.1015] |  1.0075 [ 1.0722] |  0.103/0.051 |  0.105/0.052 |   1.000000
   0.60 |   7.3993e+05 | 0.000 |  1.518e+17 |  1.666e+18 ( +3.8) |  1.0175 [ 1.1680] |  1.0313 [ 1.2983] |  1.0225 [ 1.2138] |  0.329/0.152 |  0.336/0.154 |   1.000000
   0.80 |   1.5095e+06 | 0.000 |  2.592e+17 |  1.694e+18 ( +2.8) |  1.0459 [ 1.4316] |  1.0596 [ 1.5458] |  1.0596 [ 1.5522] |  1.060/0.401 |  1.095/0.411 |   1.000000
   1.00 |   3.2822e+06 | 0.000 |  4.485e+17 |  1.460e+18 ( +2.2) |  1.1122 [ 2.0370] |  1.1709 [ 2.5259] |  1.1445 [ 2.3114] |  3.282/0.997 |  3.366/1.015 |   1.000000
   1.20 |   6.0810e+06 | 0.000 |  6.885e+17 |  1.270e+18 ( +1.8) |  1.2084 [ 2.9379] |  1.3073 [ 3.7275] |  1.2683 [ 3.4502] |  7.027/1.860 |  7.201/1.892 |   1.000000

  --- Convergence Diagnostics: d = 4.0 nm (all 7 biases strictly <= 1e-6) ---
    V   | nit | rgf |  p_err (V) | p_res (V/nm^2) |  s_err (eV) |     n_err  |  dJ (%)
   0.00 |   5 |  18 |   3.35e-08 |       2.29e-08 |    1.58e-10 |   2.22e-16 |     ---
   0.30 |   8 |  43 |   1.62e-08 |       8.24e-09 |    3.67e-10 |   1.16e-12 |  0.0001
   0.45 |   9 |  56 |   3.90e-07 |       2.34e-07 |    4.29e-09 |   9.51e-11 |  0.0006
   0.60 |   9 |  81 |   2.68e-07 |       2.06e-07 |    1.49e-08 |   8.20e-10 |  0.0004
   0.80 |  17 | 240 |   5.63e-07 |       3.48e-07 |    1.12e-08 |   8.19e-10 |  0.0001
   1.00 |  14 | 177 |   3.86e-07 |       2.67e-07 |    9.31e-09 |   1.64e-09 |  0.0001
   1.20 |  21 | 248 |   6.51e-07 |       5.43e-07 |    2.84e-09 |   6.14e-10 |  0.0000

  --- Physical Observables: d = 4.0 nm (gamma_LO = 2e11 s^-1; post-hoc [2e10 s^-1] in brackets) ---
    V   |   J (A/cm^2) | dJ(%) | n(0) cm^-3 | n_well cm^-3 (z_nm)  | F1_LP(0.14) [2e10]  | F1_LP(max)  [2e10]  | F1_UP(0.14) [2e10]  | F2_LP(all/25) | F2_UP(all/25) | min(geff/g)
   0.00 |   3.4332e-11 |   --- |  5.042e+15 |  6.166e+17 (+13.8) |  1.0000 [ 1.0000] |  1.0000 [ 1.0000] |  1.0000 [ 1.0000] | -0.000/-0.000 | -0.000/-0.000 |   1.000000
   0.30 |   5.8825e+04 | 0.000 |  2.639e+16 |  1.129e+18 ( +5.8) |  1.0009 [ 1.0086] |  1.0018 [ 1.0172] |  1.0016 [ 1.0152] |  0.017/0.010 |  0.018/0.010 |   1.000000
   0.45 |   1.3121e+05 | 0.001 |  5.066e+16 |  1.566e+18 ( +5.2) |  1.0025 [ 1.0245] |  1.0051 [ 1.0477] |  1.0045 [ 1.0425] |  0.053/0.029 |  0.054/0.029 |   1.000000
   0.60 |   2.4853e+05 | 0.000 |  8.443e+16 |  1.930e+18 ( +4.8) |  1.0074 [ 1.0697] |  1.0154 [ 1.1404] |  1.0134 [ 1.1204] |  0.155/0.085 |  0.160/0.086 |   1.000000
   0.80 |   5.2038e+05 | 0.000 |  1.490e+17 |  2.201e+18 ( +4.2) |  1.0245 [ 1.2217] |  1.0464 [ 1.3991] |  1.0447 [ 1.3776] |  0.536/0.276 |  0.559/0.285 |   1.000000
   1.00 |   1.1616e+06 | 0.000 |  2.680e+17 |  2.164e+18 ( +3.2) |  1.0703 [ 1.5884] |  1.1057 [ 1.8065] |  1.1253 [ 1.9394] |  1.765/0.791 |  1.800/0.801 |   1.000000
   1.20 |   3.2440e+06 | 0.000 |  5.528e+17 |  1.723e+18 ( +2.8) |  1.2599 [ 2.9270] |  1.4407 [ 3.7785] |  1.4548 [ 3.8559] |  7.422/2.977 |  7.424/2.959 |   1.000000

  --- Selected Spatial Profiles n(z) [10^17 cm^-3] at z=(-15,-10,-5,0,+2,+5,+10,+15) nm & phi ---
    d=3.0 nm V=0.60 V: n(z)=(0.54, 0.39, 0.45, 1.52, 11.32, 14.25, 10.45, 11.41) x10^17 cm^-3 | phi(0)-phi_L=-0.4278 V, phi_R-phi_L=-0.5854 V
    d=3.0 nm V=1.00 V: n(z)=(1.21, 1.33, 1.51, 4.48, 14.27, 8.45, 9.45, 9.82) x10^17 cm^-3 | phi(0)-phi_L=-0.6139 V, phi_R-phi_L=-0.9383 V
    d=4.0 nm V=0.60 V: n(z)=(0.27, 0.13, 0.15, 0.84, 7.82, 19.06, 10.26, 10.29) x10^17 cm^-3 | phi(0)-phi_L=-0.4486 V, phi_R-phi_L=-0.5929 V
    d=4.0 nm V=1.00 V: n(z)=(0.43, 0.48, 0.55, 2.68, 13.92, 16.73, 14.84, 11.53) x10^17 cm^-3 | phi(0)-phi_L=-0.7081 V, phi_R-phi_L=-0.9686 V
[CHECK 5 PASS] All 14 SCBA bias points converged <= 1e-6 with dJ/dV > 0 & bosonic stability!

[CHECK 6] SCBA TD-NEGF RPA-Bubble Stabilization & Self-Consistent Hot-LTP Back-Action:
  --- SCBA Dressed-Bubble TD-NEGF RPA Dielectric Operator E_int(hw) = A_int - (e/eps0) chi^R_bubble(hw) ---
      (Frozen-Sigma_scat RPA bubble; omits dynamical vertex dSigma_scat(hw)/dphi(hw))
    d=3.0 nm V=0.45 V: det(0)=+2.482e+03, min_im=+2.066e+01, nneg=0, smin(0)=1.303e-01, maxRe(Mg_int)=+0.317 | N_zeros(Im>1 meV)=+0.0017 (max_dphi=0.99 rad)
    d=4.0 nm V=0.45 V: det(0)=+2.609e+03, min_im=+2.367e+01, nneg=0, smin(0)=1.219e-01, maxRe(Mg_int)=+0.186 | N_zeros(Im>1 meV)=+0.0017 (max_dphi=1.20 rad)
    d=3.0 nm V=0.60 V: det(0)=+2.499e+02, min_im=+1.523e+01, nneg=0, smin(0)=1.115e-01, maxRe(Mg_int)=+0.712
    d=4.0 nm V=0.60 V: det(0)=+2.922e+03, min_im=+2.055e+01, nneg=0, smin(0)=1.142e-01, maxRe(Mg_int)=+0.205
    d=3.0 nm V=0.80 V: det(0)=-5.773e+00, min_im=-5.773e+00, nneg=1, smin(0)=6.141e-03, maxRe(Mg_int)=+1.021 | N_zeros(Im>1 meV)=+0.0017 (max_dphi=0.51 rad) [marginal bare-bubble; no root with Im>1 meV]
    d=4.0 nm V=0.80 V: det(0)=+2.706e+03, min_im=+1.583e+01, nneg=0, smin(0)=9.733e-02, maxRe(Mg_int)=+0.250
    d=3.0 nm V=1.00 V: det(0)=+1.069e+01, min_im=+4.081e+00, nneg=0, smin(0)=5.056e-02, maxRe(Mg_int)=+0.762
    d=4.0 nm V=1.00 V: det(0)=+3.235e+02, min_im=+9.812e+00, nneg=0, smin(0)=8.191e-02, maxRe(Mg_int)=+0.454
    d=3.0 nm V=1.20 V: det(0)=+2.772e+00, min_im=+2.183e+00, nneg=0, smin(0)=3.202e-02, maxRe(Mg_int)=+0.835
    d=4.0 nm V=1.20 V: det(0)=+8.562e+01, min_im=+4.827e+00, nneg=0, smin(0)=7.392e-02, maxRe(Mg_int)=+0.487
  --- Self-Consistent Hot-LTP N_ss Back-Action (V=1.20 V, gamma_LO=2e10 s^-1; both converged <= 1e-6) ---
    d=3.0 nm: p_err=(4.5e-07,5.9e-07) | Gamma_bar: 2.26 -> 3.12 meV (+38.2%) | J: 6.0822e+06 -> 6.0732e+06 A/cm^2 (-0.15%) | F1_LP(max): 3.7281 -> 3.7241 | F2_LP(all): 6.581 -> 6.568 W/m^2 (-0.20%)
    d=4.0 nm: p_err=(7.2e-07,4.6e-07) | Gamma_bar: 3.46 -> 5.03 meV (+45.1%) | J: 3.2442e+06 -> 3.2428e+06 A/cm^2 (-0.04%) | F1_LP(max): 3.7782 -> 3.7804 | F2_LP(all): 5.920 -> 5.920 W/m^2 (+0.00%)
[CHECK 6 PASS] SCBA RPA-bubble stabilization & hot-LTP back-action verified!

[CHECK 7] Convergence & Parameter-Sensitivity Table (d=3.0 nm, V=0.60 V) + High-Bias Lead Audit:
  Configuration               |  p_err (V) | p_res (V/nm^2) |   J (A/cm^2) |  dJ_base | n(0) cm^-3 | F1_LP(0.14) | F2_LP(all/25)
  baseline (Check 5)          |   1.75e-07 |       1.09e-07 |   7.3993e+05 |   +0.00% |  1.518e+17 |     1.01752 |  0.329/0.152
  dz=0.25 nm                  |   6.32e-07 |       3.35e-07 |   7.4175e+05 |   +0.25% |  1.490e+17 |     1.01772 |  0.332/0.153
  L_lead=50 nm                |   6.79e-07 |       6.13e-07 |   7.3002e+05 |   -1.34% |  1.508e+17 |     1.01743 |  0.326/0.151
  n_div_lo=12                 |   7.98e-07 |       5.32e-07 |   7.3940e+05 |   -0.07% |  1.517e+17 |     1.01742 |  0.330/0.151
  NK=56, k_max=2.0            |   7.40e-07 |       8.54e-07 |   7.4243e+05 |   +0.34% |  1.523e+17 |     1.01750 |  0.332/0.151
  cosine-tapered GaAs LO      |   6.45e-07 |       4.06e-07 |   7.5465e+05 |   +1.99% |  1.540e+17 |     1.01798 |  0.337/0.155
  eta_c=0.5 meV               |   4.79e-07 |       4.05e-07 |   7.4137e+05 |   +0.20% |  1.522e+17 |     1.01750 |  0.328/0.151
  eta_c=3.0 meV               |   7.69e-08 |       5.53e-08 |   7.3969e+05 |   -0.03% |  1.517e+17 |     1.01752 |  0.329/0.152
  q0_gaas=0.15 nm^-1          |   6.95e-07 |       6.26e-07 |   6.7682e+05 |   -8.53% |  1.453e+17 |     1.01327 |  0.249/0.116
  q0_gaas=0.40 nm^-1          |   6.25e-07 |       4.94e-07 |   8.4616e+05 |  +14.36% |  1.636e+17 |     1.02464 |  0.471/0.212
  gamma_LO=2e10 s^-1          |   4.18e-07 |       2.20e-07 |   7.3994e+05 |   +0.00% |  1.518e+17 |     1.16799 |  0.318/0.145
  gamma_LO=5e11 s^-1          |   1.57e-07 |       1.01e-07 |   7.3992e+05 |   -0.00% |  1.518e+17 |     1.00703 |  0.329/0.152
  --- High-Bias Lead-Length Audit (d=3.0 nm: L_lead=30 nm vs 50 nm) ---
    V=0.60 V: L=30 -> 50 nm: J=7.3993e+05 -> 7.3002e+05 A/cm^2 (-1.34%), F2_LP=0.329 -> 0.326 W/m^2 | p_err=6.79e-07, p_res=6.13e-07
    V=1.00 V: L=30 -> 50 nm: J=3.2822e+06 -> 3.7455e+06 A/cm^2 (+14.11%), F2_LP=3.282 -> 4.055 W/m^2 | p_err=5.51e-07, p_res=4.28e-07
[CHECK 7 PASS] All convergence, sensitivity & lead-length checks converged <= 1e-6 [Pool total: 63.8s]

====================================================================================
ALL 7 VERIFICATION CHECKS PASSED! Total wall-clock time: 63.76 s
====================================================================================
```

## Sources

Only primary sources downloaded and inspected directly:
1. C. R. Gubbin, S. Angebault, J. D. Caldwell, and S. De Liberato, *Non-equilibrium Electrical Generation of Surface Phonon Polaritons*, arXiv:2407.00430v1 (2024), <https://arxiv.org/abs/2407.00430> (LaTeX source `manuscript.tex`, bibliography `manuscript.bbl`, and figures `figure1.pdf`–`figure7.pdf`).
2. C. R. Gubbin and S. De Liberato, *Quantum Theory of Longitudinal-Transverse Polaritons in Nonlocal Thin Films*, Phys. Rev. Applied **17**, 014037 (2022), DOI:10.1103/PhysRevApplied.17.014037, arXiv:2105.13219, <https://arxiv.org/abs/2105.13219> (LaTeX source inspected).
3. C. R. Gubbin and S. De Liberato, *Electrical generation of surface phonon polaritons*, Nanophotonics **12**, 2849–2864 (2023), DOI:10.1515/nanoph-2022-0765, arXiv:2206.03812, <https://arxiv.org/abs/2206.03812> (LaTeX source inspected).

## Comparison with known results

### 1. Quantitative Comparison with `arXiv:2407.00430` (Figs. 2–7)
- **LTP dispersion and Hopfield weights (Fig. 2):** Reproduced accurately once $\zeta_1 = \pi/d$ (`arXiv:2206.03812` Eq. (4)) and $|\Theta_{\mathbf{q}}|^2 = 4|\Omega_{\mathbf{q}}|^2$ (`arXiv:2105.13219` Eq. (15)) are restored (Check 1: at $q = 0.14\;\mathrm{nm}^{-1}$ for $d = 3\;\mathrm{nm}$, $\hbar\omega_{\mathrm{LP}} = 36.8926\;\mathrm{meV}$, $\hbar\omega_{\mathrm{UP}} = 37.5637\;\mathrm{meV}$, $|X_{\mathrm{LP}}|^2 = 0.4184$).
- **Ballistic Hartree potential and current density (Figs. 3–4, $V \le 0.45\;\mathrm{V}$):** Check 3 reproduces the ballistic profiles ($\phi(0) - \phi_L \approx -0.0437\;\mathrm{V}$ at $V=0$; $\phi_R - \phi_L = -0.29685\;\mathrm{V}$ at $0.30\;\mathrm{V}$ and $-0.36983\;\mathrm{V}$ at $0.375\;\mathrm{V}$ for $3\;\mathrm{nm}$) and current densities ($J = 2.0233\times 10^5\;\mathrm{A\,cm}^{-2}$ for $3\;\mathrm{nm}$ and $6.0540\times 10^4\;\mathrm{A\,cm}^{-2}$ for $4\;\mathrm{nm}$ at $0.30\;\mathrm{V}$).
- **Origin of the $\sim 0.45\;\mathrm{V}$ breakdown:** `arXiv:2407.00430` observed loss of convergence in Anderson-accelerated Gummel iterations below $0.45\;\mathrm{V}$. Our scaling-invariant analysis identifies two distinct mechanisms from explicit evolution equations: (i) the Gummel fixed-point map loses contractivity ($\rho(M_{\mathrm{Gummel}}) > 1$) by $0.435\;\mathrm{V}$ ($3\;\mathrm{nm}$) and $0.460\;\mathrm{V}$ ($4\;\mathrm{nm}$), and (ii) the linearized ballistic TD-Hartree–Poisson dynamics develops UHP growing modes above $\sim 0.43\;\mathrm{V}$ ($3\;\mathrm{nm}$, sub-THz Hopf pair coalescing into two purely growing modes) and $\sim 0.453\;\mathrm{V}$ ($4\;\mathrm{nm}$, direct zero-frequency crossing). Both are eliminated at $0.45\;\mathrm{V}$ by full-device GaAs LO + barrier LTP SCBA, whereas barrier-only scattering fails.
- **Discrepancies with the perturbative Figs. 5–7 of `arXiv:2407.00430`:** In `arXiv:2407.00430` Figs. 5–7, the perturbative ballistic evaluation exhibits a region of net absorption ($F^{(1)} < 1$) and negative all-$q$ $F^{(2)}_{\mathrm{LP}}$, whereas our detailed-balance SCBA calculation gives strictly positive $F^{(1)}(q) > 1$ and $F^{(2)} > 0$ for both LP and UP (e.g., at $0.30\;\mathrm{V}, d = 3\;\mathrm{nm}$: $F^{(1)}_{\mathrm{LP}}(0.14) = 1.0019$ at $\gamma_{\mathrm{LO}} = 2\times 10^{11}\;\mathrm{s}^{-1}$ or $1.0191$ at $2\times 10^{10}\;\mathrm{s}^{-1}$, $F^{(2)}_{\mathrm{LP}} = +0.032\;\mathrm{W\,m}^{-2}$, rising to $+7.027\;\mathrm{W\,m}^{-2}$ at $1.20\;\mathrm{V}$). Direct inspection of `manuscript.tex` and `figure5.pdf`–`figure7.pdf` identifies four internal anomalies explaining this gap:
  1. *Detailed-balance sign swap:* `manuscript.tex` Eq. (21) prints swapped $E \mp \hbar\omega$ arguments between $\Gamma^{\mathrm{in}}$ and $\Gamma^{\mathrm{out}}$ (discussed directly in commented-out Appendix C of `manuscript.tex`, lines 493–595); enforcing detailed balance removes the $F^{(1)} < 1$ dip and makes both $F^{(2)}_{\mathrm{LP}}$ and $F^{(2)}_{\mathrm{UP}}$ strictly positive.
  2. *Unphysical $q\to 0$ UP occupation:* `figure5.pdf` shows $F^{(1)}_{\mathrm{UP}}(q\to 0) > 1$ ($\approx 1.54$) despite $|X_{\mathrm{UP}}(0)|^2 = 0$ identically (purely photonic ENZ mode decoupled from electrons, requiring $F^{(1)}_{\mathrm{UP}}(0) = 1$).
  3. *Non-zero slope at $q = 0$:* `figure5.pdf` shows a nonzero linear slope $dF^{(1)}/dq|_{q=0} \neq 0$ for the $3\;\mathrm{nm}$ LO curve, violating 2D in-plane isotropy.
  4. *Missing $2\pi$ factor between Fig. 6 and Fig. 7:* Integrating the plotted Fig. 6 spectral density differs from Fig. 7 by a factor of $2\pi$, inflating the published Fig. 7 power scale relative to $(2\pi)^{-1}\int q\,dq\,\hbar\omega\,\xi\,\Gamma^{\mathrm{net}}$. (In agreement with physical tunneling suppression, `figure5.pdf`–`figure7.pdf` correctly show larger rates for $3\;\mathrm{nm}$ than $4\;\mathrm{nm}$ at $V \le 0.45\;\mathrm{V}$, consistent with our SCBA results below the $V \approx 1.20\;\mathrm{V}$ crossover.)

### 2. Comparison with Earlier Physics Commons Submission (Issue `#14952`)
A GitHub API search of `OpenRSI-Foundation/physics-commons` for `[PC-4406]` returned one prior submission, Issue `#14952`, which this revision supersedes:
- **Stability claims:** Issue `#14952` inferred ballistic and SCBA linear stability (including a Hopf bifurcation at $0.436\;\mathrm{V}$ for $3\;\mathrm{nm}$) from the eigenvalues of the static Poisson-residual Jacobian $J_{\mathrm{SP}}$. This revision withdraws those static-Jacobian claims (confirming $\sigma_{\min}(J_{\mathrm{SP}}) \ge 1.68\times 10^{-2}$ and the sign flip under $\mathrm{diag}(|J_{\mathrm{SP}}|)^{-1}J_{\mathrm{SP}}$ at $0.436\;\mathrm{V}$) and replaces them with scaling-invariant analyses derived from stated discrete-time (Gummel map $M_{\mathrm{Gummel}}$) and time-dependent (TD-Hartree RPA, SCBA dressed-bubble RPA, bosonic rate, and macroscopic RC circuit) equations, narrowing the claim from `full solution` to `partial result`.
- **Convergence and cross-table consistency:** Issue `#14952` stopped at a Poisson update of $\sim 2.55\;\mathrm{mV}$ at $3\;\mathrm{nm}, 0.45\;\mathrm{V}$ (against a $10^{-6}\;\mathrm{V}$ tolerance) and reported three discordant values at $3\;\mathrm{nm}, 0.60\;\mathrm{V}$ ($J = 7.28\times 10^5$, $7.59\times 10^5$, $7.85\times 10^5\;\mathrm{A\,cm}^{-2}$; $F^{(2)}_{\mathrm{LP}} = 0.306$, $0.312$, $0.375\;\mathrm{W\,m}^{-2}$). Using Good Broyden + inner Anderson SCBA with unified taper-free bulk GaAs LO and optical-theorem RGF ($\eta_{\mathrm{floor}} = 0$), every one of the 31 SCBA–Poisson runs in `verify.py` now converges strictly to $\le 10^{-6}$ ($3\;\mathrm{nm}, 0.45\;\mathrm{V}$: $\|\Delta\phi\|_\infty = 8.01\times 10^{-7}\;\mathrm{V}$; $3\;\mathrm{nm}, 0.60\;\mathrm{V}$: identical $J = 7.3993\times 10^5\;\mathrm{A\,cm}^{-2}$ and $F^{(2)}_{\mathrm{LP}} = 0.329/0.152\;\mathrm{W\,m}^{-2}$ across all tables and stdout; $|\Delta J|/J \le 0.0006\%$; converged hot-LTP $J$/$F^{(2)}$ shifts $-0.15\%$/$-0.20\%$ at $3\;\mathrm{nm}$ and $-0.04\%$/$+0.00\%$ at $4\;\mathrm{nm}$ instead of the earlier unconverged $-8.1\%$/$-12.7\%$ artifact).

### 3. Summary of New Contributions
1. Scaling-invariant separation of static-$J_{\mathrm{SP}}$ nonsingularity from (i) discrete-time Gummel fixed-point breakdown, (ii) time-dependent ballistic Hartree–Poisson (TD-NEGF RPA) linear instability, (iii) SCBA dressed-bubble RPA stabilization at $0.45\;\mathrm{V}$ (and transparent reporting of the marginal slow bare-bubble mode at $3\;\mathrm{nm}, 0.80\;\mathrm{V}$), (iv) bosonic rate stability ($\gamma_{\mathrm{eff}}/\gamma \ge 1$), and (v) macroscopic circuit stability ($dJ/dV > 0$).
2. Tightly converged ($\le 10^{-6}$ update and full-grid Poisson residual, $|\Delta J|/J \le 0.0006\%$) coupled NEGF–SCBA–Poisson–LTP predictions of $n(z)$, $\phi(z)$, $J(V)$, $F^{(1)}(q,V)$, and $F^{(2)}(V)$ across $V \in [0, 1.20]\;\mathrm{V}$ for $d = 3.0$ and $4.0\;\mathrm{nm}$, together with converged hot-LTP back-action and a 12-row discretization/parameter sensitivity audit generated identically from `verify.py`.
