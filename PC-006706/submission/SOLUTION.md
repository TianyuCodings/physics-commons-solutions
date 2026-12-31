## Result

We construct and validate **DS-3fBGK** (*Doubly-Stochastic Graph-Laplacian 3-Flavor BGK*), a mathematically proved, unconditionally stable, strictly conserving, and Fermi–Dirac realizability-preserving **six-species (three-flavor)** subgrid closure for fast neutrino flavor conversion (FFC) designed for stiff global radiation-hydrodynamics timesteps ($\Delta t_{\rm hydro} \gg \tau_{\rm FFC}$). All quantitative accuracy validations in this work are performed against **10 resolved 3-flavor quantum-kinetic equation (QKE) box and 1D open-slab benchmarks** (plus illustrative fixed-background 1D spherical analytic-profile sensitivity tests); **no coupled core-collapse supernova (CCSN) radiation-hydrodynamics runs are performed here**.

The closure lifts the continuous 3-flavor BGK relaxation ODE of Liu et al. (2025, arXiv:2503.18145, Eq. (3)) into an exact **symmetric, positive-semidefinite (PSD) weighted graph-Laplacian discrete update** on the flavor triangle $K_3 = \{e, \mu, \tau\}$,
$$\mathbf{f}^{(n+1)}(E,\mathbf{n}) = \mathcal{M}(\mathbf{n}; h)\,\mathbf{f}^{(n)}(E,\mathbf{n}), \qquad \mathcal{M}(\mathbf{n}; h) = I_3 - \Delta(\mathbf{n}; h),$$
with off-diagonal couplings $\Delta_{ij}(\mathbf{n}; h) = -\beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})]$ ($i\neq j$) and diagonal entries $\Delta_{ii} = -\sum_{j\neq i}\Delta_{ij}$, combining three structural elements:

1. **Exact $K_3$ Spectral-Norm Discrete Step Factor (Fixing the 1-Pair Limit While Retaining Substepping for Multi-Pair Accuracy):**
   Defining the exact worst-case $K_3$ graph-Laplacian spectral norm over $P_{ij}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$ from the three pairwise rates $r_{ij} \equiv 1/\tau^{ij} \ge 0$,
   $$\Lambda_{\max}(\mathbf{r}) \equiv \frac{1}{2}\!\left[(r_{e\mu} + r_{e\tau} + r_{\mu\tau}) + \sqrt{\frac{1}{2}\!\left((r_{e\mu} - r_{e\tau})^2 + (r_{e\tau} - r_{\mu\tau})^2 + (r_{\mu\tau} - r_{e\mu})^2\right)}\right],$$
   we set
   $$\beta_{ij}(h) \equiv \frac{r_{ij} h}{1 + \Lambda_{\max}(\mathbf{r}) h} \in \left[0, \frac{r_{ij}}{\Lambda_{\max}(\mathbf{r})}\right).$$
   This factor is strictly angle-independent, first-order consistent ($\beta_{ij}(h) = r_{ij} h + O(h^2)$) with exact rate ratios $\beta_{ij}/\beta_{kl} = r_{ij}/r_{kl}$, and guarantees $\mathrm{spec}(\mathcal{M}(\mathbf{n}; h)) \subset [(1 + \Lambda_{\max}(\mathbf{r}) h)^{-1},\, 1] \subset (0, 1]$ and symmetric doubly-stochastic structure $\mathcal{M}(\mathbf{n}; h) \in \mathcal{B}_3$ for every step size $h > 0$.
   - **Single-step stiff limit ($h \gg \tau$) and need for substepping:** Replacing the uniform cap $\beta_{\max} = \tfrac{2}{3}$ of our prior draft (which yielded only two-thirds of the conversion—$33.33\%$ residual error—when a single flavor pair is unstable) with $\beta_{ij}(h) = r_{ij} h / (1 + \Lambda_{\max}(\mathbf{r}) h)$ **fixes the single-unstable-pair limit exactly**: when only one pair $(i, j)$ is unstable, $\Lambda_{\max}(\mathbf{r}) = r_{ij}$ so $\beta_{ij}(h) = r_{ij}h/(1 + r_{ij}h) \to 1$, reaching the exact 1-pair BGK relaxed state $f_i^{a,ij}$ in one step ($0.00\%$ error on `Cross1-3f` for all $h \ge 0$, and $0.01\%$ at $h/\tau = 10^4$ [$0.00$ as $h\to\infty$] on `1Pair-Asym` with the box kernel), while preserving $\beta_{e\mu} = \beta_{e\tau} \to \tfrac{2}{3}$ in the symmetric 4-species limit (`Ef-2f`). **However, even with this exact spectral-norm factor, a single frozen-kernel step with $h \gg \tau$ still does NOT reach the nonlinear BGK relaxed state whenever two or three flavor pairs are simultaneously unstable with unequal rates** (leaving $19.44\%$ error on `Cross2-3f` and $21.31\%$ on `Cross3-3f` at $h/\tau = 10^4$, and $2.19\%$ on `1Pair-Asym`/`Ef-2f` with the continuous `power0.5` kernel due to width evolution), **so adaptive substepping via the energy-decoupled Birkhoff propagator (Theorem 4) is required for accuracy when $h \gtrsim \tau$ in multi-pair regimes** (reducing the error to $0.64\%$ on `Cross2-3f` and $0.26\%$ on `Cross3-3f`).
2. **Continuous Multi-Crossing, $SO(3)$-Covariant Pairwise Survival Kernels $P_{ij}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$:**
   Extending the 2-flavor single-crossing Power-1/2 kernel (Xiong et al. 2023, arXiv:2307.11129; Xiong et al. 2025, arXiv:2403.17269 Eq. (2)) and 2-flavor 3D kernel (George et al. 2024, arXiv:2409.08833 Eqs. (28)–(29)) to **all three coupled flavor pairs** $(e\mu, e\tau, \mu\tau)$ with **arbitrary multiple zero crossings** using the exact distance to the crossing set, $d_{ij}(v) = \min_m |v - v_{c,m}^{ij}|$ in 1D and $D_{ij}(\mathbf{n}) = 1 - \max_{\mathbf{u}\in\Omega_<^{ij}}(\mathbf{n}\cdot\mathbf{u})$ on $S^2$, with width $w_{ij}$ fixed by exact pairwise lepton-number conservation $\int \frac{d\Omega}{4\pi}[1 - P_{ij}(\mathbf{n})] G^{ij}(\mathbf{n}) = 0$.
3. **Comoving-Frame Two-Beam Lobe-Angle Competition Rate:**
   $$\frac{1}{\tau_{\rm lobe}^{ij}} \equiv \sigma_{\rm lobe}^{ij} = \frac{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}{\sqrt{A_{ij} B_{ij}}} = \left(1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij}\right)\sqrt{A_{ij} B_{ij}},$$
   evaluated in the local comoving fluid rest frame from the positive/negative lepton-number four-currents $J_+^{ij,\mu} = B_{ij}(1, \bar{\mathbf{v}}_+^{ij})$ and $J_-^{ij,\mu} = A_{ij}(1, \bar{\mathbf{v}}_-^{ij})$ (in $(-+++)$ signature). As a frame-component expression, $(-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu})/\sqrt{A_{ij} B_{ij}}$ is **not Lorentz invariant** because $B_{ij} = J_+^{ij,0}$ and $A_{ij} = J_-^{ij,0}$ are frame-dependent time components (changing by $+16.76\%$ under a $0.548c$ boost in our verification test); rather, it is the rest-frame evaluation of the exact two-beam maximum temporal growth rate $\sigma_{\rm lobe}^{ij}(u) = (-g_{\mu\nu}J_+^{ij,\mu}J_-^{ij,\nu})/\sqrt{(-u_\alpha J_+^{ij,\alpha})(-u_\beta J_-^{ij,\beta})}$ defined with respect to the fluid four-velocity $u^\mu$. Across 14 linear-stability regimes from deep core ($\xi=1.5$) to free streaming ($\xi=0.2$) and all unstable sectors of arXiv:2503.18145, $\sigma_{\rm lobe}^{ij}/\sigma_{\rm LSA} = 1.21 \pm 0.07$ (CV $5.8\%$, total span $1.22\times$), versus $0.23 \pm 0.10$ (CV $42.7\%$, span $3.99\times$) for the published rate $\sqrt{A_{ij}B_{ij}}/(2\pi)$ of Liu et al. (2025, Eq. (6))—or $1.43 \pm 0.61$ (same CV $42.7\%$, span $3.99\times$) for unscaled $\sqrt{A_{ij}B_{ij}}$—and $1.30 \pm 0.26$ (CV $20.0\%$, span $2.05\times$) for the pure-neutrino Lorentz scalar $\sqrt{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}$.

**Five Exact Theorems** are proved and numerically verified to machine precision ($\le 2.2\times 10^{-14}$) for all $h > 0$:
- **Theorem 1 (Unconditional Exact Conservation):** Pointwise $\mathrm{Tr}\,\rho(E,\mathbf{n})$, $\mathrm{Tr}\,\bar\rho(E,\mathbf{n})$, total number, energy, and momentum fluxes, AND all three angle-integrated flavor lepton numbers $L_e, L_\mu, L_\tau$ are conserved identically (in contrast to the $10.2\text{–}91.7\%$ lepton-number loss of naive pointwise implicit Euler at $h/\tau \in [10, 10^4]$ flagged in Akaho et al. 2025, arXiv:2506.07017 Sec. III.A.3, and the positivity blowup of direct Eq. (11) explicit Euler that Liu et al. 2025 Sec. V explicitly advise against).
- **Theorem 2 (Exact $K_3$ Spectral Positivity, Pauli Blocking & Fermi–Dirac M1 Realizability):** $\mathcal{M}(\mathbf{n}; h) \in \mathcal{B}_3$ with $\mathrm{spec}(\mathcal{M}) \subset [(1+\Lambda_{\max}(\mathbf{r})h)^{-1}, 1] \subset (0, 1]$ for all $h > 0$, preserving $0 \le f_i(E,\mathbf{n}) \le 1$ pointwise and strictly enforcing both the Pauli flux-factor bound $h \le 1 - \mathcal{J}$ and the exact Levermore–Larecki–Banach Fermi–Dirac M1 Eddington-factor realizability bounds (Mezzacappa 2026, arXiv:2604.24970 Eq. (17)).
- **Theorem 3 (Schur-Majorization H-Theorem & Discrete Lyapunov Convergence):** $\mathbf{f}^{(n+1)} \prec \mathbf{f}^{(n)}$ pointwise, ensuring monotonic increase of every Schur-concave entropy (including Fermi–Dirac entropy), and the global quadratic functional $\Phi[\mathbf{G}] = \frac{1}{2}\sum_i \int \frac{d\Omega}{4\pi} G_i^2$ obeys the exact discrete decay inequality $\Phi[\mathbf{G}^{(n+1)}] - \Phi[\mathbf{G}^{(n)}] \le -\frac{1}{2}\sum_{i<j}\beta_{ij}\int \frac{d\Omega}{4\pi}(1-P_{ij})(G^{ij})^2 \le 0$, with equality if and only if all three sectors $(e\mu, e\tau, \mu\tau)$ are simultaneously crossing-free.
- **Theorem 4 (Exact Energy-Decoupled Birkhoff Propagator Reduction):** Because $\mathcal{M}^{(k)}(\mathbf{n}; h_k)$ depends solely on the three energy-integrated arrays $G_i(\mathbf{n})$, adaptive substepping across any target timestep $\Delta t_{\rm hydro}$ accumulates a single $3\times 3$ doubly-stochastic transfer matrix $\mathcal{T}(\mathbf{n};\Delta t_{\rm hydro}) = \mathcal{M}^{(K)}\cdots\mathcal{M}^{(1)}$ applied once to all $2N_E$ energy/particle bins.
- **Theorem 5 ($S_3$/$SO(3)$ Equivariance & Exact 1-Step 4-Species and 1-Pair Stiff Limits):** Exact $S_3$ flavor-permutation equivariance ($\le 8.3\times 10^{-17}$), $SO(3)$ spatial rotational covariance ($\le 1.2\times 10^{-15}$), exact 1-step reduction to the 4-species Box-BGK $1/3$-equipartition asymptotic state when $f_\mu = f_\tau, \bar f_\mu = \bar f_\tau$ ($\le 4.4\times 10^{-16}$), AND exact 1-step reduction to the 2-flavor BGK relaxed state $f_i^{a,ij}$ when only one flavor pair is unstable ($0.00$, exact for all $h \ge 0$ when $A_{ij} = B_{ij}$).

**Direct Comparison of Time-Integration Behavior Against Liu et al. (2025, arXiv:2503.18145) Sec. V / Eq. (2):**
Liu et al. (2025, Sec. V) advise against integrating Eq. (11) directly at global timesteps and instead propose a two-stage subgrid scheme: precompute the 3-flavor asymptotic state $f_i^{a,3f}$ by solving Eq. (3) independently, and relax toward it with a single scalar $\tau$ via Eq. (2). When integrated semi-implicitly (with Stage 1 solved conservatively), that two-stage scheme **already remains strictly positive ($f \in [0, 1]$), conserves $L_e, L_\mu, L_\tau$ to machine precision ($\max|\Delta L_i| = 4.2\times 10^{-17}$ at $\Delta t/\tau = 10^4$), and converges to the exact 3-flavor BGK asymptotic state at stiff $\Delta t \gg \tau$**—so stiffly conservative 3-flavor BGK integration is **not** an open gap left by Liu et al. Comparing both integrators head-to-head on matched kernels/rates across $\Delta t/\tau_{\rm fast} \in [0.1, 10^4]$ (`Cross2-3f` and `Cross3-3f`) shows where `DS-3fBGK` differs:
- In the **stiff limit** ($\Delta t/\tau_{\rm fast} = 10^4$), both `DS-3fBGK` adaptive substepping ($0.64\%$ on `Cross2-3f`, $0.26\%$ on `Cross3-3f`) and `Liu+2025 Sec. V` with $\tau = 1/r_{\max}$ ($0.64\%$, $0.25\%$) agree in accuracy, positivity, and machine-precision conservation in comparable inner work ($50\text{–}68$ substeps).
- At **non-stiff and intermediate timesteps** ($\Delta t/\tau_{\rm fast} \in [0.1, 20]$), collapsing unequal sector timescales into a single scalar $\tau$ gives `Liu+2025 Sec. V` ($\tau = 1/r_{\max}$) **$5.8\text{–}12.9\times$ larger ODE error** ($2.56\text{–}12.70\%$ vs $0.21\text{–}1.79\%$ for `DS-3fBGK`—and still $2.22\text{–}14.76\%$ even if Stage 2 uses exact exponential relaxation $1 - e^{-\Delta t/\tau}$) and forces Stage 1 to integrate Eq. (3) all the way to steady state ($48\text{–}68$ substeps) even when $\Delta t \ll \tau$ (where `DS-3fBGK` takes $1$ substep, $48\text{–}68\times$ less inner work). Moreover, using Liu et al. Sec. V's literal elapsed steady-state time $\tau = t_{\rm conv}$ is **tolerance-dependent** because pairwise rates $r_{ij} \propto \sqrt{A_{ij}B_{ij}}$ decay algebraically ($A \sim t^{-1}$ for $A=B$, $A \sim t^{-2}$ for $A < B$), yielding $t_{\rm conv}/\tau_{\rm fast} = 9.5\text{–}631$ even at a $1\%$ stopping tolerance (`tol = 1e-2`) and $107\text{–}6.5\times 10^4$ at `tol = 1e-4`, causing $10.0\text{–}92.6\%$ finite-time error.

**Quantitative Validation Against 10 Resolved 3-Flavor QKE Benchmarks (With Component Attribution):**
- **Suite A — Published 4-model 3-flavor periodic-box QKE suite (`2503.18145` Table I: `Ef-2f`, `Cross1-3f`, `Cross2-3f`, `Cross3-3f`):** `DS-3fBGK` reduces 4-model mean distribution error $L_1(f)$ by **$-20.0\%$** ($0.01740 \to 0.01391$, **$-83.8\%$** vs 4-species Box-BGK), mean lepton-number profile error $L_1(G)$ by **$-51.5\%$ ($2.06\times$ lower)** ($0.08525 \to 0.04131$, **$-87.5\%$** vs 4-species), and mean flavor-asymmetry-moment error by **$-39.9\%$** ($0.2467 \to 0.1484$), using $54\text{–}78$ adaptive substeps instead of $3000$ fixed explicit steps. Controlled ablation (`power0.5 + sqrt(AB)/(2pi)` gives `0.01411 / 0.04106 / 0.1480` vs `box + sqrt(AB)/(2pi)` `0.01841 / 0.08608 / 0.2540`) confirms that the **continuous kernel accounts for essentially $100\%$ of the Suite A improvement**.
- **Suite B — 3-flavor periodic-box stress tests (`MuonAsym-3f`, `MultiCross-3f`, and finite-time collisional `Coll-3f` at $\Delta t_{\rm macro}=50\,\mu^{-1}$):** `DS-3fBGK` reduces $L_1(f)$ by $-47.0\%$ (`MuonAsym-3f`) and $-26.2\%$ (`MultiCross-3f`) over `Liu+2025 Box-3fBGK` (driven by the continuous multi-crossing kernel), and by $-25.6\%$ (`0.04556 -> 0.03388`; $-25.9\%$ vs `Liu+2025 Sec. V` `0.04573`) on collisional `Coll-3f` (where ablation shows both removing $1/(2\pi)$ [`0.04636 -> 0.03793`] and replacing the box kernel with `power0.5` [`0.04636 -> 0.03995`] contribute roughly equally to `Final L1(f)`).
- **Suite C — 3D non-axisymmetric momentum-space QKE (`NSM1`, `2409.04405` Tables II–III, and `NSM1-3f-Muon`):** On `NSM1`, `DS-3fBGK` lowers $\delta_N$ from $0.0166$ (`Box3D`) to **$0.0007$ ($23.7\times$ lower)** and $\delta_f$ from $0.0359$ to **$0.0102$ ($3.5\times$ lower)**; on `NSM1-3f-Muon`, $\delta_N$ drops from $0.0250$ (`Box3D`) / $0.0203$ (`Liu+2025`) to **$0.0045$ ($4.5\text{–}5.6\times$ lower)** and $\delta_f$ drops from $0.0738$ to **$0.0541$** (driven by the 3D continuous $S^2$ kernel: `power0.5_3d + nm_2pi` already gives $\delta_N = 0.0046, \delta_f = 0.0542$).
- **Suite D2 — Global 1D open-boundary advective + collisional 3-flavor QKE (PMNS $H_{\rm vac}$ seeding) vs $16\times$ coarser space & time transport (with full kernel $\times$ rate $\times$ propagator ablation):** Relative to the box-kernel baseline with Liu et al.'s published rate $\sqrt{AB}/(2\pi)$ (**evaluated through our own `ds3f_propagator`**, giving $\mathrm{Rel}L_1(n) = 0.08878$, $\mathrm{Rel}L_1(F) = 0.11818$, $L_1(f_{\rm ang}) = 0.02517$), `DS-3fBGK` achieves $\mathrm{Rel}L_1(n) = 0.05085$ (**$-42.7\%$**), $\mathrm{Rel}L_1(F) = 0.06332$ (**$-46.4\%$**), and $L_1(f_{\rm ang}) = 0.01510$ (**$-40.0\%$**). **Controlled ablation shows this Suite D2 reduction comes predominantly from the shorter relaxation time rather than from the new kernel or propagator:**
  - Keeping the box kernel and **only removing $1/(2\pi)$** from Liu et al. Eq. (6) ($\tau = 2\pi/\sqrt{AB} \to 1/\sqrt{AB}$) gives $\mathrm{Rel}L_1(n)/\mathrm{Rel}L_1(F) = 0.05754/0.06725$ (**$-35.2\%/-43.1\%$**, i.e., **82.4% of the $\mathrm{Rel}L_1(n)$ reduction and 92.8% of the $\mathrm{Rel}L_1(F)$ reduction**);
  - Keeping Liu et al.'s published rate $\sqrt{AB}/(2\pi)$ and switching only to the continuous `power0.5` kernel gives $0.08480/0.11509$ ($-4.5\%/-2.6\%$);
  - Adding the lobe-angle factor $(1 - \bar v_+ \bar v_-)$ gives $0.05403/0.06590$ with the box kernel, and switching to the continuous kernel at $\sigma_{\rm lobe}$ contributes an additional $-5.9\%/-3.9\%$ ($0.05403/0.06590 \to 0.05085/0.06332$);
  - Because Suite D2 is non-stiff ($\max \Delta t\cdot r \le 0.141$), replacing our spectral-norm propagator with explicit Euler or Liu et al. Sec. V semi-implicit relaxation changes Suite D2 errors by $< 2\%$ (e.g., `box + sqrt(AB)/(2pi)` gives `0.08846/0.11763` with explicit Euler and `0.08879/0.11818` with `liu25_sec5_semi`, versus `0.08878/0.11818` with `ds3f_spec_rat`), whereas naive pointwise implicit Euler already introduces nonzero lepton-number drift ($\max|\Delta L| = 4.0\times 10^{-5}$).
- **Suite D1 — Illustrative 1D spherical fixed-background multi-energy transport sensitivity tests on hand-written analytic profiles (1.1 ms, frozen background, no hydrodynamics, no QKE/RHD reference solution):** Across two hand-written analytic radial profiles (`Profile A`: cooler compact mantle with $L_{\nu_\tau} > L_{\nu_e}, L_{\bar\nu_e}$; `Profile B`: hotter extended mantle with $L_{\nu_e}, L_{\bar\nu_e} > L_{\nu_\tau}$), with and without muonic opacity asymmetry, `DS-3fBGK` remains strictly realizable ($0 \le f \le 1$) and conserves all three flavor lepton numbers to $\max\text{ rel }|\Delta L_i| = 1.08\times 10^{-15}$. The tests illustrate closure sensitivity in multi-energy spherical transport—including large differences from angle-blind $\rho_c$ equipartition (`+263.35%` vs `+3.14%` on Profile A), a 4-species $\mu$-$\tau$ averaging cancellation (`0` active cells vs `26` in Profile A with muons), and a $2.34$ percentage-point sensitivity between discontinuous `3f_box` (`-23.03%`, also run through `ds3f_propagator`) and continuous `ds3f` (`-25.37%`) on Profile B (confirmed by ablation to stem from kernel shape rather than relaxation rate in this stiff $\Delta t_{\rm ffc} \gg \tau$ test). Because these profiles are hand-written analytic toy backgrounds with no coupled hydrodynamics and no QKE reference solution, they serve strictly as illustrative sensitivity and stability/conservation diagnostics rather than validated supernova predictions.

## Claim

**partial result**

This submission is a partial result (and improvement of the published record for 3-flavor FFC subgrid closures). Specifically:
- **What is established:** (1) A mathematically proved, unconditionally stable, strictly conserving, and Fermi–Dirac M1 realizability-preserving 6-species (3-flavor) subgrid closure (`DS-3fBGK`) using an exact $K_3$ spectral-norm discrete graph-Laplacian step and energy-decoupled Birkhoff propagator; (2) rigorous discrete proofs of all five algebraic/thermodynamic properties (Theorems 1–5), explicit single-step stiff-limit analysis (fixing the 1-pair $2/3$-conversion deficit while quantifying when substepping is required), direct stiff and intermediate-timestep comparisons against Liu et al. (2025, `2503.18145`) Sec. V / Eq. (2), and relativistic boost / exact two-beam dispersion analysis of the comoving lobe-angle rate $\sigma_{\rm lobe}^{ij}$; (3) controlled quantitative validation (with explicit kernel/rate/propagator attribution) against 10 resolved 3-flavor QKE box and open-slab benchmarks encompassing periodic 1D+angle boxes, multi-crossings, $\mu$-$\tau$ asymmetry, collisions + decoherence, 3D non-axisymmetric momentum space, and a global 1D open-boundary advective + collisional slab at $16\times$ coarser space-time resolution; and (4) illustrative 1D spherical fixed-background multi-energy transport sensitivity and conservation tests on hand-written analytic profiles (1.1 ms, no hydrodynamics, no reference QKE/RHD solution).
- **What remains open (not claimed here):** All of Part II of PC-006706—namely, coupled core-collapse supernova radiation-hydrodynamics simulations (3D GR-RHD) evolving fluid velocities, turbulent convection, standing accretion shock instability (SASI), gain-region net heating, and multi-hundred-millisecond shock revival for specified stellar progenitors—as well as non-local coherent wave/gradient, FFI+CFI collisional-competition, and propagating flavor-swap effects beyond local subgrid homogenization (Urquilla & Johns 2026, arXiv:2510.23917; Zaizen & Nagakura 2026, arXiv:2604.13617; Takahashi et al. 2026, arXiv:2605.10435; Xiong & Wu 2026, arXiv:2608.07773).

## Which open part

Problem PC-006706 poses two coupled research-frontier tasks (Janka 2025, arXiv:2502.14836 Sec. 6; Mori et al. 2025, arXiv:2501.15256; Mezzacappa 2026, arXiv:2604.24970 Secs. 2–3, 5):

1. **Part I (Subgrid Quantum Kinetics Construction & Validation):** Construct a computationally practical 3-flavor FFC subgrid prescription for global CCSN radiation-hydrodynamics codes that reproduces coarse-grained flavor evolution from resolved 3-flavor QKE benchmarks—including angular transport, collisions, $\mu$-$\tau$ asymmetry, multi-crossings, and 3D momentum space (cf. Xiong et al. 2024, arXiv:2402.19252; Shalgar & Tamborra 2025, arXiv:2503.03835)—while obeying exact conservation laws and Fermi–Dirac realizability at stiff global timesteps.
2. **Part II (Gain-Region Heating & Shock-Revival Impact in Matched CCSN Simulations):** For specified progenitors, determine how including the validated subgrid prescription changes net neutrino energy deposition in the gain region and the evolution and revival of the stalled shock using otherwise matched CCSN simulations.

This work **addresses Part I**, advancing the 2024–2026 3-flavor FFC subgrid literature in four specific ways:
- **(a) Unified multi-timescale, energy-decoupled 3-flavor BGK time integration:** Note that stiff positivity and lepton-number conservation were **already** achievable via Liu et al.'s (2025, `2503.18145` Sec. V) two-stage proposal—solving Eq. (3) to steady state for $f_i^{a,3f}$ and relaxing toward it with a single scalar $\tau$ via semi-implicit Eq. (2) (rather than Eq. (11), which Sec. V advises against)—provided Stage 1 integrates Eq. (3) stably and conservatively. `DS-3fBGK` improves on that two-stage approach by providing an unconditionally stable, exact-$K_3$-spectral-norm Birkhoff propagator that integrates Eq. (3) directly to any target $\Delta t$ on the 3 energy-integrated arrays $G_i(\mathbf{n})$ (Theorem 4): this removes the need to integrate Eq. (3) all the way to $t \to \infty$ when $\Delta t \lesssim \tau_{\rm slow}$, eliminates the tolerance-dependent algebraic convergence time $t_{\rm conv}$, preserves unequal multi-sector relaxation rates ($5.8\text{–}12.9\times$ lower ODE error at $\Delta t/\tau_{\rm fast} \in [0.1, 20]$), and supplies the exact 1-step limit for both 1-pair and 4-species regimes (while matching Liu et al. Sec. V's stiff positivity, conservation, and asymptotic limit at $\Delta t \gg \tau$).
- **(b) Continuous, multi-crossing, $SO(3)$-covariant 3-flavor survival kernels** eliminating the discontinuous box-kernel asymptotic error of `2503.18145` (Sec. IV.C);
- **(c) A comoving two-beam lobe-angle competition rate $\sigma_{\rm lobe}^{ij}$** capturing angular collimation suppression across deep-core to free-streaming distributions (and removing the $1/(2\pi)$ underprediction factor in `2503.18145` Eq. (6) that dominates finite-time transport error in Suite D2); and
- **(d) Exact discrete Lyapunov convergence and Fermi–Dirac M1 realizability** per `2604.24970` Eq. (17) (replacing the heuristic Appendix A argument of `2503.18145`).

**Part II (matched progenitor CCSN radiation-hydrodynamics runs and shock revival) is not performed here**; Suite D1 provides only an illustrative 1.1 ms fixed-background analytic-profile sensitivity and conservation test confirming readiness for future coupling into 3D GR-RHD codes.

## Derivation

### 1. Graph-Laplacian Structure of 3-Flavor BGK Relaxation

Consider the six-species phase-space distributions $\mathbf{f}(E, \mathbf{n}) = (f_e, f_\mu, f_\tau)^T$ and $\bar{\mathbf{f}}(E, \mathbf{n}) = (\bar f_e, \bar f_\mu, \bar f_\tau)^T$ at energy $E$ and propagation unit vector $\mathbf{n} \in S^2$ (with $v = \cos\theta$ in axisymmetry and normalized solid-angle measure $d\tilde\Omega \equiv d\Omega/(4\pi)$). Define the energy-integrated flavor lepton-number angular distributions
$$G_i(\mathbf{n}) \equiv \sqrt{2}\,G_F \int_0^\infty \frac{E^2\,dE}{2\pi^2(\hbar c)^3}\,[f_i(E,\mathbf{n}) - \bar f_i(E,\mathbf{n})], \qquad G^{ij}(\mathbf{n}) \equiv G_i(\mathbf{n}) - G_j(\mathbf{n})$$
for $i, j \in \{e, \mu, \tau\}$ (matching Liu et al. 2025, arXiv:2503.18145 Eq. (4) up to normalization units $\mu = 1$).

In the pairwise 3-flavor BGK relaxation ODE (arXiv:2503.18145 Eqs. (3) and (7)),
$$\frac{d f_i}{dt} = -\sum_{j\neq i} \frac{f_i - f_i^{a,ij}}{\tau^{ij}}, \qquad f_i^{a,ij} = P_{ij}(\mathbf{n})\,f_i + [1 - P_{ij}(\mathbf{n})]\,f_j,$$
with identical survival probability $P_{ij}(\mathbf{n}) = P_{ji}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$ and timescale $\tau^{ij} = \tau^{ji} > 0$ (rate $r_{ij} \equiv 1/\tau^{ij}$) for both neutrinos and antineutrinos. Substituting $f_i - f_i^{a,ij} = [1 - P_{ij}(\mathbf{n})](f_i - f_j)$ reveals that the 3-flavor BGK system is an exact **weighted graph-Laplacian flow** on the complete 3-vertex flavor graph $K_3$:
$$\frac{d\mathbf{f}(E,\mathbf{n})}{dt} = -\mathcal{L}(\mathbf{n}; \mathbf{G})\,\mathbf{f}(E,\mathbf{n}), \qquad \frac{d\bar{\mathbf{f}}(E,\mathbf{n})}{dt} = -\mathcal{L}(\mathbf{n}; \mathbf{G})\,\bar{\mathbf{f}}(E,\mathbf{n}),$$
where the $3\times 3$ matrix $\mathcal{L}(\mathbf{n}; \mathbf{G})$ has symmetric off-diagonal entries $\mathcal{L}_{ij} = -W_{ij}(\mathbf{n}) \le 0$ ($i\neq j$) and diagonal entries $\mathcal{L}_{ii} = \sum_{j\neq i} W_{ij}(\mathbf{n})$, with non-negative edge weights
$$W_{ij}(\mathbf{n}) \equiv r_{ij}\,[1 - P_{ij}(\mathbf{n})] \ge 0.$$

Because $\mathcal{L}(\mathbf{n})$ is a symmetric graph Laplacian, its quadratic form is $\mathbf{u}^T \mathcal{L}\mathbf{u} = \sum_{i<j} W_{ij}(u_i - u_j)^2 \ge 0$, its nullspace contains $\mathbf{1} = (1,1,1)^T$, and its action is identical across all energies $E$ and between $\mathbf{f}$ and $\bar{\mathbf{f}}$.

### 2. Exact $K_3$ Spectral-Norm Discrete Operator and Proofs of Theorems 1–5

Before constructing the discrete operator, we review the three existing integration strategies for 3-flavor BGK relaxation at finite and stiff timesteps $h = \Delta t_{\rm hydro}$:
- **Direct explicit Euler on Eq. (11)** $\mathbf{f}^{(n+1)} = (I_3 - h\mathcal{L})\mathbf{f}^{(n)}$ preserves conservation laws, but its eigenvalues $1 - h\lambda_k(\mathcal{L})$ become arbitrarily negative for $h > 1/\lambda_{\max}$, violating $0 \le f_i \le 1$—precisely why Liu et al. (2025, arXiv:2503.18145 Sec. V) advise **against** using Eq. (11) directly as a global subgrid scheme.
- **Naive pointwise implicit Euler** $\mathbf{f}^{(n+1)} = [I_3 + h\mathcal{L}(\mathbf{n})]^{-1}\mathbf{f}^{(n)}$ (Akaho et al. 2025, arXiv:2506.07017 Sec. III.A.3, Eqs. (41)–(42)) preserves positivity and trace, **but breaks angle-integrated flavor lepton-number conservation** $L_i = \int d\tilde\Omega\,G_i(\mathbf{n})$, because $[I_3 + h\mathcal{L}(\mathbf{n})]^{-1}$ introduces angle-dependent rational weights in $1 - P_{ij}(\mathbf{n})$ that do not factor outside $\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,G^{ij}(\mathbf{n}) = 0$, causing $10.2\text{–}91.7\%$ lepton-number loss at $h/\tau \in [10, 10^4]$ (and $\sim 4\times 10^{-5}$ drift even at $h/\tau \approx 0.14$ in Suite D2). (Note that naive pointwise matrix exponential $\exp[-h\mathcal{L}(\mathbf{n})]$ suffers the same non-conservation whenever $1 - P_{ij}(\mathbf{n})$ varies with $\mathbf{n}$.)
- **Liu et al. (2025, Sec. V / Eq. (2)) two-stage single-$\tau$ relaxation** solves Eq. (3) independently to steady state to precompute $f_i^{a,3f}$ (Stage 1) and then relaxes via Eq. (2), e.g., semi-implicitly as $f_i^{n+1} = (1 - w_{\rm as}) f_i^* + w_{\rm as} f_i^{a,3f}$ with $w_{\rm as} = (h/\tau)/(1 + h/\tau)$ (following Akaho et al. 2025 Sec. III.A.2 Eq. (40)). Because $w_{\rm as} \in [0, 1)$ is angle-independent, **this two-stage scheme already preserves $0 \le f_i \le 1$ and conserves all three $L_i$ to machine precision at arbitrarily large $h \gg \tau$** (provided Stage 1 integrates Eq. (3) stably and conservatively). However, it requires integrating Eq. (3) all the way to steady state even when $h \ll \tau$, collapses unequal sector rates $(r_{e\mu}, r_{e\tau}, r_{\mu\tau})$ into a single scalar $\tau$ during finite-time evolution ($h \sim \tau$), and leaves the Stage-1 convergence time $t_{\rm conv}$ dependent on the stopping tolerance because $r_{ij} \propto \sqrt{A_{ij}B_{ij}}$ decays algebraically ($A \sim t^{-1}$ for $A=B$ and $A \sim t^{-2}$ for $A < B$).

To obtain an unconditionally stable, strictly conserving, multi-timescale discrete operator that works directly at any step size $h > 0$—both as a single step and inside an energy-decoupled adaptive propagator—we replace $h r_{ij}$ on each edge $(i, j)$ of $K_3$ by an **angle-independent** mixing weight $\beta_{ij}(h)$ governed by the **exact worst-case $K_3$ graph-Laplacian spectral norm** $\Lambda_{\max}(\mathbf{r})$:
$$\mathcal{M}(\mathbf{n}; h) \equiv I_3 - \Delta(\mathbf{n}; h), \qquad \Delta_{ij}(\mathbf{n}; h) = -\beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})] \;\;(i\neq j), \qquad \Delta_{ii} = -\sum_{j\neq i}\Delta_{ij},$$
$$\Lambda_{\max}(\mathbf{r}) \equiv \frac{1}{2}\!\left[(r_{e\mu} + r_{e\tau} + r_{\mu\tau}) + \sqrt{\frac{1}{2}\!\left((r_{e\mu} - r_{e\tau})^2 + (r_{e\tau} - r_{\mu\tau})^2 + (r_{\mu\tau} - r_{e\mu})^2\right)}\right],$$
$$\beta_{ij}(h) \equiv \frac{r_{ij} h}{1 + \Lambda_{\max}(\mathbf{r}) h} \qquad \text{(with } \beta_{ij} = 0 \text{ when } \Lambda_{\max}(\mathbf{r}) = 0\text{)}.$$
As $h \to 0$, $\beta_{ij}(h) = r_{ij} h - \Lambda_{\max}(\mathbf{r}) r_{ij} h^2 + \cdots$, recovering the exact continuous 3-flavor BGK ODE Eq. (3) while preserving exact relative sector rate ratios $\beta_{ij}(h)/\beta_{kl}(h) = r_{ij}/r_{kl}$ for all $h > 0$.

**Proof of Theorem 1 (Exact Unconditional Conservation):**
1. *Pointwise trace, energy, and momentum:* Because $\Delta(\mathbf{n}; h)$ is a symmetric graph Laplacian, $\mathbf{1}^T\Delta(\mathbf{n}; h) = \mathbf{0}^T$, hence $\mathbf{1}^T\mathbf{f}^{(n+1)}(E,\mathbf{n}) = \mathbf{1}^T\mathbf{f}^{(n)}(E,\mathbf{n})$ pointwise for every $(E,\mathbf{n})$ (and identically for $\bar{\mathbf{f}}$). Multiplying by $E^k \mathbf{n}^{\otimes m}$ and integrating over phase space gives exact conservation of total neutrino number, energy density, and momentum flux.
2. *Angle-integrated flavor lepton numbers $L_i = \int d\tilde\Omega\,G_i(\mathbf{n})$:* Subtracting the $\bar{\mathbf{f}}$ update from $\mathbf{f}$ and integrating over $E$ yields $\mathbf{G}^{(n+1)}(\mathbf{n}) = \mathcal{M}(\mathbf{n}; h)\mathbf{G}^{(n)}(\mathbf{n})$, so
   $$L_i^{(n+1)} - L_i^{(n)} = -\sum_{j\neq i} \beta_{ij}(h) \int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,G^{ij,(n)}(\mathbf{n}) = 0,$$
   because $\beta_{ij}(h)$ depends only on the angle-integrated rates $\mathbf{r}$ and $h$—**strictly independent of $\mathbf{n}$**—and factors cleanly outside the integral, while every survival kernel satisfies the pairwise lepton-number identity $\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})] G^{ij}(\mathbf{n}) = 0$. $\square$

**Proof of Theorem 2 (Exact $K_3$ Spectral Cap, Positivity, Pauli Blocking & Fermi–Dirac M1 Realizability):**
Since $P_{ij}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$ and $\beta_{ij}(h) \ge 0$, every edge weight satisfies
$$0 \le c_{ij}(\mathbf{n}; h) \equiv \beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})] \le \frac{1}{2}\beta_{ij}(h) \equiv \bar c_{ij}(h).$$
Let $\bar\Delta(h)$ be the $K_3$ graph Laplacian with worst-case edge weights $\bar c_{ij}(h) = \tfrac{1}{2}\beta_{ij}(h)$.
1. *Exact spectral norm bound $\mathrm{spec}(\mathcal{M}) \subset [(1+\Lambda_{\max}(\mathbf{r})h)^{-1}, 1] \subset (0, 1]$:* For any $\mathbf{u} \in \mathbb{R}^3$,
   $$0 \le \mathbf{u}^T \Delta(\mathbf{n}; h)\mathbf{u} = \sum_{i<j} c_{ij}(u_i - u_j)^2 \le \sum_{i<j} \bar c_{ij}(u_i - u_j)^2 = \mathbf{u}^T \bar\Delta(h)\mathbf{u},$$
   so $0 \preceq \Delta(\mathbf{n}; h) \preceq \bar\Delta(h)$ in the Loewner order. Since $\bar\Delta(h)\mathbf{1} = \mathbf{0}$, its zero eigenvalue is $\lambda_0 = 0$, while its two nontrivial eigenvalues $\lambda_\pm$ satisfy (by trace and Kirchhoff's matrix-tree identity on $K_3$):
   $$\lambda_+ + \lambda_- = \mathrm{Tr}(\bar\Delta) = \beta_{e\mu} + \beta_{e\tau} + \beta_{\mu\tau}, \qquad \lambda_+ \lambda_- = 3(\bar c_{e\mu}\bar c_{e\tau} + \bar c_{e\tau}\bar c_{\mu\tau} + \bar c_{\mu\tau}\bar c_{e\mu}) = \frac{3}{4}(\beta_{e\mu}\beta_{e\tau} + \beta_{e\tau}\beta_{\mu\tau} + \beta_{\mu\tau}\beta_{e\mu}).$$
   Using $(a+b+c)^2 - 3(ab+bc+ca) = \tfrac{1}{2}[(a-b)^2 + (b-c)^2 + (c-a)^2] \ge 0$, the exact largest eigenvalue of $\bar\Delta(h)$ is $\lambda_{\max}(\bar\Delta(h)) = \Lambda_{\max}(\boldsymbol{\beta}(h))$. By positive degree-1 homogeneity of $\Lambda_{\max}(\cdot)$,
   $$\lambda_{\max}(\Delta(\mathbf{n}; h)) \le \Lambda_{\max}(\boldsymbol{\beta}(h)) = \frac{\Lambda_{\max}(\mathbf{r}) h}{1 + \Lambda_{\max}(\mathbf{r}) h} < 1,$$
   hence $\mathrm{spec}(\mathcal{M}(\mathbf{n}; h)) \subset [(1 + \Lambda_{\max}(\mathbf{r})h)^{-1},\, 1] \subset (0, 1]$ for all finite $h \ge 0$ (and $[0, 1]$ as $h\to\infty$), with zero oscillatory overshoot. This bound is **sharp**: whenever $P_{ij}(\mathbf{n}) = \tfrac{1}{2}$ on all active edges, $\lambda_{\max}(\Delta) = \Lambda_{\max}(\boldsymbol{\beta})$ is attained with equality.
2. *Doubly-stochastic symmetry:* Off-diagonal entries satisfy $\mathcal{M}_{ij} = c_{ij} \ge 0$; diagonal entries satisfy $\mathcal{M}_{ii} = \mathbf{e}_i^T \mathcal{M}\mathbf{e}_i \ge (1 + \Lambda_{\max}(\mathbf{r})h)^{-1} > 0$; $\mathcal{M} = \mathcal{M}^T$; and $\mathcal{M}\mathbf{1} = \mathbf{1}$. Thus $\mathcal{M}(\mathbf{n}; h)$ lies in the Birkhoff polytope $\mathcal{B}_3$ of symmetric $3\times 3$ doubly-stochastic matrices.
3. *Pointwise Pauli blocking & exact Fermi–Dirac M1 realizability (Mezzacappa 2026, arXiv:2604.24970 Eq. (17)):* Because $\mathcal{M}(\mathbf{n}; h)$ is row-stochastic, $0 \le f_i^{(n)}(E,\mathbf{n}) \le 1$ implies $0 \le f_i^{(n+1)}(E,\mathbf{n}) \le 1$ pointwise. Let $\mathcal{J} = \int d\tilde\Omega\,f$, $\vec{\mathcal{H}} = \int d\tilde\Omega\,\mathbf{n} f = h\mathcal{J}\hat h$ (denoting the flux factor by $h$ in this proof following `2604.24970` Eq. (17)), and $\mathcal{K}_{\hat h\hat h} = \int d\tilde\Omega\,(\mathbf{n}\cdot\hat h)^2 f = \chi\mathcal{J}$ for any updated species $f \in [0, 1]$ with $0 < \mathcal{J} < 1$. Defining $\mu \equiv \mathbf{n}\cdot\hat h \in [-1, 1]$ and $g \equiv 1 - f \in [0, 1]$:
   - Applying Cauchy–Schwarz to $f\ge 0$ gives $\mathcal{K}_{\hat h\hat h}\mathcal{J} \ge \mathcal{H}^2 \implies \chi \ge h^2$, and $\mu^2 \le 1 \implies \chi \le 1$.
   - Since $(1 - \mu^2)(1 - f) \ge 0$, $\int d\tilde\Omega\,(1-\mu^2)(1-f) = \frac{2}{3} - (1 - \chi)\mathcal{J} \ge 0 \implies \chi \ge 1 - \frac{2}{3\mathcal{J}}$.
   - Applying Cauchy–Schwarz to $g = 1 - f \ge 0$ (zeroth moment $1-\mathcal{J}$, first moment $-\mathcal{H} = -h\mathcal{J}$) gives
     $$\frac{1}{3} - \chi\mathcal{J} = \int d\tilde\Omega\,\mu^2(1-f) \ge \frac{(h\mathcal{J})^2}{1 - \mathcal{J}} \implies \chi \le \frac{1}{3\mathcal{J}} - \frac{\mathcal{J}}{1-\mathcal{J}}h^2.$$
   - Maximizing $\int d\tilde\Omega\,\mu f$ subject to $0 \le f \le 1$ and $\int d\tilde\Omega\,f = \mathcal{J}$ places $f=1$ on $[1-2\mathcal{J}, 1]$, giving $\mathcal{H} \le \mathcal{J}(1-\mathcal{J}) \implies h \le 1 - \mathcal{J}$.
   Combining these yields the exact Levermore–Larecki–Banach bounds (arXiv:2604.24970 Eq. (17)):
   $$\chi_{\min} = \max\!\left(1 - \frac{2}{3\mathcal{J}},\, h^2\right) \le \chi \le \min\!\left(1,\, \frac{1}{3\mathcal{J}} - \frac{\mathcal{J}}{1-\mathcal{J}} h^2\right) = \chi_{\max}. \qquad \square$$

**Remark on Single-Step Stiff Limit ($h \gg \tau$) and Necessity of Substepping:**
Consider taking a **single** step $\mathcal{M}(\mathbf{n}; h)$ at $h \gg \tau$:
1. *Why a uniform cap $\beta_{\max} = \tfrac{2}{3}$ fails for one unstable pair, and how $\Lambda_{\max}(\mathbf{r})$ fixes it:* Under a uniform cap $\beta_{ij}^{\rm old}(h) = \tfrac{2}{3}(1 - e^{-\frac{3}{2} r_{ij} h})$, when only one flavor pair $(i, j)$ is unstable ($r_{ij} > 0$, other two rates zero), $\beta_{ij}^{\rm old}(\infty) = \tfrac{2}{3}$, giving only two-thirds of the conversion ($f_i^{(1)} - f_i = \tfrac{2}{3}(f_i^{a,ij} - f_i)$, i.e., $33.33\%$ residual error on `Cross1-3f` and `1Pair-Asym` in Part 1 Check 2b). Under the exact $K_3$ spectral-norm factor, $\Lambda_{\max}(r_{ij}, 0, 0) = r_{ij}$, so $\beta_{ij}(h) = \frac{r_{ij} h}{1 + r_{ij} h} \to 1$ as $h/\tau^{ij} \to \infty$, giving $f_i^{(1)} = P_{ij} f_i + (1 - P_{ij}) f_j = f_i^{a,ij}$—**$100\%$ of the conversion in one step** ($0.00\%$ error on `Cross1-3f`, where $A_{e\mu} = B_{e\mu}$ implies $P_{e\mu} \equiv \tfrac{1}{2}$ and the nonlinear ODE obeys $\dot s = -r_0 s^2 \implies s(h) = (1 + r_0 h)^{-1}$, making the single rational step exact for **every** $h \in [0, \infty)$; and $0.01\%$ at $h/\tau = 10^4$ [$0.00$ as $h\to\infty$] on `1Pair-Asym` with the box kernel).
2. *Why a single stiff step still does NOT reach the BGK relaxed state in general multi-pair regimes (requiring substepping):* Whenever **two or three flavor pairs are simultaneously unstable with unequal rates** (e.g., `Cross2-3f` or `Cross3-3f`), or when two active pairs dynamically induce a secondary crossing in the initially stable third sector (note that a *single* initially unstable pair $(i, j)$ can never induce a crossing in the other two sectors, because the third flavor $G_k$ must lie uniformly on one side of $\mathrm{conv}(G_i, G_j)$, which is preserved by convex mixing of $(i, j)$), or when a continuous kernel's width $w_{ij}(\mathbf{G}(t))$ evolves nonlinearly, a single frozen-kernel step at $h \gg \tau$ saturates at $\beta_{ij}(\infty) = r_{ij}/\Lambda_{\max}(\mathbf{r})$ (throttling slower sectors relative to the fastest pair and omitting nonlinear updates of $P_{ij}(\mathbf{G}(t))$). In Part 1 Check 2b at $h/\tau = 10^4$, a single step still leaves **$19.44\%$** error on `Cross2-3f` and **$21.31\%$** on `Cross3-3f` (and $2.19\%$ on `1Pair-Asym`/`Ef-2f` with `power0.5`). Consequently, **adaptive substepping via the energy-decoupled Birkhoff propagator (Theorem 4) is required for accuracy whenever $h \gtrsim \tau$ in multi-pair regimes**, reducing these errors to **$0.64\%$** (`Cross2-3f`) and **$0.26\%$** (`Cross3-3f`).

**Proof of Theorem 3 (Schur-Majorization H-Theorem & Discrete Lyapunov Convergence):**
1. *Pointwise H-theorem:* By the Hardy–Littlewood–Pólya theorem, multiplication by a doubly-stochastic matrix $\mathcal{M}(\mathbf{n}; h) \in \mathcal{B}_3$ implies majorization $\mathbf{f}^{(n+1)}(E,\mathbf{n}) \prec \mathbf{f}^{(n)}(E,\mathbf{n})$ pointwise. Hence for every strictly concave function $\phi$, $\sum_{i=1}^3 \phi(f_i^{(n+1)}) \ge \sum_{i=1}^3 \phi(f_i^{(n)})$. Taking $\phi(x) = -[x\ln x + (1-x)\ln(1-x)]$ proves monotonic pointwise growth of total Fermi–Dirac neutrino entropy $S_{\rm FD}(E,\mathbf{n})$ (and identically for Boltzmann and Rényi entropies).
2. *Discrete Lyapunov convergence (replacing the heuristic Appendix A argument of arXiv:2503.18145):* Define $\Phi[\mathbf{G}] \equiv \frac{1}{2}\sum_{i=1}^3 \int d\tilde\Omega\,G_i(\mathbf{n})^2$. Using $\mathcal{M} = I_3 - \Delta = \mathcal{M}^T$ and $0 \preceq \Delta \preceq I_3$ (so $2 I_3 - \Delta \succeq I_3$),
   $$\Phi[\mathbf{G}^{(n+1)}] - \Phi[\mathbf{G}^{(n)}] = \frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T(\mathcal{M}^2 - I_3)\mathbf{G} = -\frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T \Delta(2 I_3 - \Delta)\mathbf{G} \le -\frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T\Delta\,\mathbf{G}$$
   $$= -\frac{1}{2}\sum_{i<j}\beta_{ij}(h)\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,\big(G^{ij,(n)}(\mathbf{n})\big)^2 \le 0.$$
   Because $\Phi[\mathbf{G}] \ge 0$ is bounded below and every crossing sector has $\beta_{ij}(h) > 0$ and $1 - P_{ij} = \frac{1}{2} > 0$ on its minor lobe $\Omega_<^{ij}$ where $G^{ij} \neq 0$, equality holds if and only if $\min(A_{ij}, B_{ij}) = 0$ simultaneously for all three pairs $(e\mu, e\tau, \mu\tau)$. Thus every discrete trajectory converges monotonically to the crossing-free invariant manifold. $\square$

**Proof of Theorem 4 (Exact Energy-Decoupled Birkhoff Propagator Reduction):**
Since $\Delta(\mathbf{n}; h)$ depends only on $\mathbf{G}(\mathbf{n})$, adaptive substepping $\mathbf{G}^{(k+1)} = \mathcal{M}^{(k)}\mathbf{G}^{(k)}$ with step $h_k = \min(\eta_{\rm step}/\Lambda_{\max}(\mathbf{r}^{(k)}),\, \Delta t_{\rm hydro} - t_k)$ spanning $\Delta t_{\rm hydro} = \sum_{k=1}^K h_k$ yields the composite transfer matrix $\mathcal{T}(\mathbf{n}; \Delta t_{\rm hydro}) = \mathcal{M}^{(K)}(\mathbf{n}; h_K)\cdots\mathcal{M}^{(1)}(\mathbf{n}; h_1)$. Because the Birkhoff polytope $\mathcal{B}_3$ is closed under matrix multiplication, $\mathcal{T}(\mathbf{n}; \Delta t_{\rm hydro})$ is doubly stochastic (hence preserves exact trace, positivity/Pauli blocking, Fermi–Dirac realizability, and Schur majorization), satisfies $\mathbf{G}(t_0+\Delta t_{\rm hydro}) = \mathcal{T}\mathbf{G}(t_0)$ (hence exact $L_e, L_\mu, L_\tau$ conservation), and applies identically to all $2N_E$ energy/particle bins in a single $3\times 3$ matrix-vector multiply per angle. $\square$

**Proof of Theorem 5 ($S_3$/$SO(3)$ Equivariance & Exact 1-Step 4-Species and 1-Pair Stiff Limits):**
1. *Symmetry:* Every ingredient ($A_{ij}, B_{ij}, P_{ij}, \sigma_{\rm lobe}^{ij}, \Lambda_{\max}(\mathbf{r})$) depends symmetrically on unordered flavor pairs $\{i, j\}$ and inner products $\mathbf{n}\cdot\mathbf{u}$, making $\mathcal{T}$ manifestly equivariant under $S_3$ flavor permutations and $SO(3)$ spatial rotations.
2. *Exact 1-step 4-species reduction:* When $f_\mu = f_\tau$ and $\bar f_\mu = \bar f_\tau$, $G^{\mu\tau}\equiv 0 \implies r_{\mu\tau} = 0$, while $P_{e\mu} = P_{e\tau} \equiv P_{ex}^{2f}$ and $r_{e\mu} = r_{e\tau} \equiv r$. Then $\Lambda_{\max}(r, r, 0) = \frac{3}{2} r$, so $\beta_{e\mu}(h) = \beta_{e\tau}(h) = \frac{r h}{1 + \frac{3}{2} r h}$, $\mathcal{M}$ maps $f_\mu, f_\tau$ identically ($f_\mu^{(1)} = f_\tau^{(1)}$), and
   $$f_e^{(1)} = \big[1 - 2\beta(1 - P_{ex}^{2f})\big]\,f_e + 2\beta(1 - P_{ex}^{2f})\,f_x.$$
   In the stiff limit $h/\tau \to \infty$, $\beta \to \frac{2}{3}$, yielding $P_{ee}^{3f} = 1 - \frac{4}{3}(1 - P_{ex}^{2f})$, which equals $\frac{1}{3}$ on $\Omega_<$ and $1 - \frac{2 I_<}{3 I_>}$ on $\Omega_>$ for the box kernel—matching the exact 4-species asymptotic state (arXiv:2506.07017 Eqs. (17)–(25)) in a **single step**.
3. *Exact 1-step 1-pair reduction:* When only one pair $(i, j)$ is unstable ($r_{ij} > 0$, other two rates $0$), $\Lambda_{\max}(\mathbf{r}) = r_{ij}$, so $\beta_{ij}(h) = \frac{r_{ij} h}{1 + r_{ij} h} \to 1$ as $h/\tau^{ij} \to \infty$, giving $f_i^{(1)} = P_{ij} f_i + (1 - P_{ij}) f_j = f_i^{a,ij}$ and $f_j^{(1)} = f_j^{a,ij}$ (exact 2-flavor relaxed state in a **single step**, and exact for all $h \ge 0$ when $A_{ij} = B_{ij}$). $\square$

### 3. Continuous Multi-Crossing Pairwise Kernels & Relativistic Analysis of the Two-Beam Lobe-Angle Rate

For each flavor pair $(i, j)$ with $B_{ij} = \int_{G^{ij}>0} d\tilde\Omega\,G^{ij} > 0$ and $A_{ij} = \int_{G^{ij}<0} d\tilde\Omega\,(-G^{ij}) > 0$, denote the smaller-integral lobe by $\Omega_<^{ij}$ ($I_< = \min(A_{ij}, B_{ij})$) and the larger-integral lobe by $\Omega_>^{ij}$ ($I_> = \max(A_{ij}, B_{ij})$). We set
$$P_{ij}(\mathbf{n}) = \begin{cases} \tfrac{1}{2}, & \mathbf{n} \in \Omega_<^{ij}, \\[4pt] 1 - \tfrac{1}{2}\!\left[1 + \big(d_{ij}(\mathbf{n})/w_{ij}\big)^2\right]^{-1/2}, & \mathbf{n} \in \Omega_>^{ij}, \end{cases}$$
where:
- In 1D axisymmetry, $d_{ij}(v) = \min_{m} |v - v_{c,m}^{ij}|$ is the exact distance to the nearest zero crossing among **all** linearly interpolated crossings $\{v_{c,m}^{ij}\}$ of $G^{ij}(v) = 0$ (reducing to Xiong et al. 2023/2025 for a single crossing while remaining continuous and well-defined for arbitrary multi-crossing profiles).
- On the 3D unit sphere $S^2$, $D_{ij}(\mathbf{n}) = 1 - \max_{\mathbf{u}\in\Omega_<^{ij}} (\mathbf{n}\cdot\mathbf{u}) \ge 0$ (extending George et al. 2024, arXiv:2409.08833 Eqs. (28)–(29) from 2 flavors to all 3 coupled pairs without requiring an axisymmetry axis).
- The width $w_{ij} > 0$ is the unique root of the strictly increasing function $R(\ln w) = \int_{\Omega_>^{ij}} d\tilde\Omega\,|G^{ij}(\mathbf{n})|\,[1 + (d_{ij}/w)^2]^{-1/2} - I_< = 0$ (with $R(-\infty) < 0 < R(+\infty)$ whenever $0 < I_< < I_>$), solved to machine precision ($\le 10^{-14}$) in 5–7 safeguarded Newton iterations.

**Two-Beam Lobe-Angle Rate and Its Exact Lorentz Transformation Properties:**
Under a Lorentz boost $\Lambda^\mu{}_\nu$ with velocity $\mathbf{V}$ and Lorentz factor $\gamma = (1 - V^2)^{-1/2}$, null momenta $p^\mu = E(1, \mathbf{n})$ transform with strictly positive Doppler factor $D(\mathbf{n}) = E'/E = \gamma(1 - \mathbf{V}\cdot\mathbf{n}) > 0$, solid angle $d\tilde\Omega' = D(\mathbf{n})^{-2} d\tilde\Omega$, and $G'^{ij}(\mathbf{n}') = D(\mathbf{n})^3 G^{ij}(\mathbf{n})$. Because $D(\mathbf{n}) > 0$ everywhere on $S^2$, the sign regions $G^{ij} > 0$ and $G^{ij} < 0$ map covariantly across frames, and the positive and negative lobe four-currents
$$J_+^{ij,\mu} \equiv \int_{G^{ij}>0} d\tilde\Omega\,G^{ij}(\mathbf{n})\,(1, \mathbf{n}) = B_{ij}(1, \bar{\mathbf{v}}_+^{ij}), \qquad J_-^{ij,\mu} \equiv \int_{G^{ij}<0} d\tilde\Omega\,(-G^{ij}(\mathbf{n}))\,(1, \mathbf{n}) = A_{ij}(1, \bar{\mathbf{v}}_-^{ij})$$
are genuine future-directed Lorentz four-vectors ($J'^\mu_\pm = \Lambda^\mu{}_\nu J^\nu_\pm$), so their Minkowski contraction in $(-+++)$ signature,
$$-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu} = A_{ij} B_{ij}\left(1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij}\right) \ge 0,$$
is a genuine Lorentz scalar.

Consider now the exact linearized two-beam fast flavor dispersion relation for two opposing null beams $J_+^\mu = B v_+^\mu$ and $J_-^\mu = A v_-^\mu$ with shifted four-wavevector $\tilde K^\mu = K^\mu - (J_+^\mu - J_-^\mu) = (\omega - D_0, \mathbf{k} - \mathbf{D}_1)$:
$$(J_+ \cdot \tilde K)(J_- \cdot \tilde K) + (J_+ \cdot J_-)^2 = 0.$$
Setting $\mathbf{k} = \mathbf{D}_1$ (maximizing temporal growth $\sigma = \operatorname{Im}\omega$) yields the exact two-beam maximum temporal growth rate in the local rest frame,
$$\sigma_{\rm lobe}^{ij} \equiv \frac{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}{\sqrt{A_{ij} B_{ij}}} = \left(1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij}\right)\sqrt{A_{ij} B_{ij}}.$$
**Explicit non-invariance of the frame-component formula:** Because $B_{ij} = J_+^{ij,0}$ and $A_{ij} = J_-^{ij,0}$ are **frame-dependent time components** transforming as $B'_{ij} = \gamma B_{ij}(1 - \mathbf{V}\cdot\bar{\mathbf{v}}_+^{ij})$ and $A'_{ij} = \gamma A_{ij}(1 - \mathbf{V}\cdot\bar{\mathbf{v}}_-^{ij})$, the expression $(-g_{\mu\nu}J_+^{ij,\mu}J_-^{ij,\nu})/\sqrt{A_{ij} B_{ij}}$ is **not Lorentz invariant**; under a boost $\mathbf{V}$, it changes as
$$\sigma_{\rm lobe}^{\prime\,ij} = \frac{\sigma_{\rm lobe}^{ij}}{\gamma\sqrt{\left(1 - \mathbf{V}\cdot\bar{\mathbf{v}}_+^{ij}\right)\left(1 - \mathbf{V}\cdot\bar{\mathbf{v}}_-^{ij}\right)}}.$$
Physically, a temporal growth rate $\sigma = \operatorname{Im}\omega$ is the imaginary part of a frame-dependent frequency component of $K^\mu$, so it cannot be Lorentz invariant on its own. In a general-relativistic fluid formulation (cf. Mezzacappa 2026, arXiv:2604.24970 Eq. (19), where the comoving energy $\epsilon = -u_\mu p^\mu$ couples to the fluid four-velocity $u^\mu$), the coordinate-invariant **comoving fluid-frame** rate is obtained by replacing $A_{ij}, B_{ij}$ with the fluid-frame projections $-u_\alpha J_-^{ij,\alpha}$ and $-u_\alpha J_+^{ij,\alpha}$:
$$\sigma_{\rm lobe}^{ij}(u) \equiv \frac{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}{\sqrt{\left(-u_\alpha J_+^{ij,\alpha}\right)\left(-u_\beta J_-^{ij,\beta}\right)}},$$
which is strictly invariant under joint coordinate boosts of $(J_\pm^{ij,\mu}, u^\mu)$ and reduces to $(1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij})\sqrt{A_{ij}B_{ij}}$ in the comoving fluid rest frame $u^\mu = (1, \mathbf{0})$. (By contrast, the pure-neutrino-field Lorentz scalar $\sqrt{-g_{\mu\nu}J_+^{ij,\mu}J_-^{ij,\nu}} = \sqrt{1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij}}\sqrt{A_{ij}B_{ij}}$ is strictly boost-invariant without referencing $u^\mu$, but captures only half the collimation exponent, giving CV $20.0\%$ vs $5.8\%$ for $\sigma_{\rm lobe}^{ij}$ across the 14 LSA regimes in Part 2.)

In deep-core crossings ($\bar{\mathbf{v}}_+\cdot\bar{\mathbf{v}}_- < 0$), $1 - \bar{\mathbf{v}}_+\cdot\bar{\mathbf{v}}_- > 1$ modestly raises $\sigma_{\rm lobe}^{ij}$; in forward-peaked layers ($\bar{\mathbf{v}}_+\cdot\bar{\mathbf{v}}_- \to 1$), $1 - \bar{\mathbf{v}}_+\cdot\bar{\mathbf{v}}_- \propto \theta_{\rm beam}^2$ captures the angular collimation suppression of $\sigma_{\rm LSA}$ that $\sqrt{A_{ij}B_{ij}}$ (and Liu et al.'s published rate $\sqrt{A_{ij}B_{ij}}/(2\pi)$) misses across a $3.99\times$ span. Moreover, removing the $1/(2\pi)$ factor in Liu et al. (2025, Eq. (6), $\tau^{ij} = 2\pi/\sqrt{AB}$) shifts the mean ratio to $\sigma_{\rm LSA}$ from $0.23$ up to $\mathcal{O}(1)$ ($1.43$ for $\sqrt{AB}$ and $1.21$ for $\sigma_{\rm lobe}$), which—as shown by our Suite D2 ablation—drives the bulk of the finite-time advective-transport error reduction.

### 4. Illustrative 1D Spherical Fixed-Background Multi-Energy Transport Sensitivity Tests (Hand-Written Analytic Profiles, No Coupled CCSN Runs)

To test numerical stability, pointwise positivity ($0 \le f \le 1$), exact lepton-number conservation, and qualitative closure sensitivity of `DS-3fBGK` inside a multi-energy, multi-angle spherical Boltzmann transport solver, we implement a conservative Carlson/Mezzacappa–Bruenn 1D spherical discrete-ordinates ($S_N$) solver ($r \in [16, 140]\,\mathrm{km}$, $N_r = 56$, $N_E = 14$ logarithmic bins spanning $1.5\text{–}90\,\mathrm{MeV}$, $N_v = 20$ Gauss–Legendre angles) with point-implicit simplified weak opacities:
- Charged-current $\nu_e + n \leftrightarrow p + e^-$ and $\bar\nu_e + p \leftrightarrow n + e^+$ absorption/emission with $Q_\beta = m_n - m_p = 1.293\,\mathrm{MeV}$, Pauli blocking, and recoil/weak-magnetism factors;
- Neutral-current isoenergetic $\nu N$ scattering;
- Analytic bremsstrahlung and pair-annihilation proxies for $\nu_\tau, \bar\nu_\tau$, plus an illustrative inner-core muonic charged-current opacity channel and negative $\mu_{\nu_\mu}^{\rm eq}$ when `with_muons=True`;
- Analytic beta-equilibrium chemical potential $\mu_{\nu_e}^{\rm eq} = \mu_e - [T\ln(n_n/n_p) + Q_\beta + 4 S_0(1-2Y_e)(\rho/\rho_{\rm sat})^{0.6}]$.

We construct **two hand-written analytic thermodynamic profiles** (`build_analytic_spherical_profile` in `verify.py`, sums of exponentials, power laws, logistic $Y_e$ transitions, and an analytic Gaussian temperature bump in Profile B; **not fitted or calibrated to any published progenitor snapshot**):
- **Profile A (cool compact mantle, $L_{\nu_\tau} > L_{\nu_e}, L_{\bar\nu_e}$):** Yields `NoOsc` luminosities $L_{\nu_e} = 12.3, L_{\bar\nu_e} = 13.6 < L_{\nu_\tau} = 24.5\,\mathrm{B/s}$ and $\langle E_{\nu_\tau}\rangle - \langle E_{\nu_e}\rangle = 4.69\,\mathrm{MeV}$ at the outer diagnostic radius $135\,\mathrm{km}$.
- **Profile B (hot extended mantle, $L_{\nu_e}, L_{\bar\nu_e} > L_{\nu_\tau}$):** Yields `NoOsc` luminosities $L_{\nu_e} = 18.6, L_{\bar\nu_e} = 19.0 > L_{\nu_\tau} = 15.9\,\mathrm{B/s}$ with $\langle E_{\bar\nu_e}\rangle = 17.41 > \langle E_{\nu_\tau}\rangle = 14.38\,\mathrm{MeV}$ at $115\,\mathrm{km}$.

Starting from a $2.0\,\mathrm{ms}$ `noosc` relaxation on each frozen background, we evolve for **$1.1\,\mathrm{ms}$** across five subgrid options (`noosc`, `3sp_equip` with $\rho_c = 10^{11}\,\mathrm{g\,cm^{-3}}$ following Mori et al. 2025 / Akaho et al. 2025, `4sp_box` following Akaho et al. 2025, `3f_box` using Liu et al.'s box kernel and $\sqrt{AB}/(2\pi)$ rate **evaluated through our own `ds3f_propagator`**, and `ds3f`), recording the diagnostic integrals $\dot Q_{\rm net}$, $r_{\rm gain}$, $\tau_{\rm adv}/\tau_{\rm heat}$ (with nominal fixed $M_{\rm PNS}, \dot M$), and $Y_e^{\nu,\rm eq}$. **Explicit caveats:** The background $\rho(r), T(r), Y_e(r)$ is frozen, hydrodynamics and shock motion are not evolved, the evolution spans only $1.1\,\mathrm{ms}$, and **no resolved 3-flavor QKE or coupled RHD reference solution exists for these profiles**—hence Suite D1 tests only numerical robustness and relative sensitivity across closures, not physical CCSN explosion outcomes.

## Verification

All theorems, the single-step stiff-limit diagnostic (old $\beta_{\max} = 2/3$ cap vs exact $K_3$ spectral-norm step vs adaptive substepping, plus the exact finite-$h$ rational ODE check on `Cross1-3f`), the stiff & finite-time head-to-head comparison against Liu et al. (2025) Sec. V / Eq. (2) (including both semi-implicit and exact exponential Stage-2 relaxation), the relativistic Lorentz-boost & two-beam dispersion check, the 14-regime linear stability comparison, all 10 resolved 3-flavor QKE benchmarks (Suites A, B, C, and D2 with full kernel $\times$ rate $\times$ propagator ablation), and all 22 illustrative spherical analytic-profile sensitivity runs (Suite D1) are reproduced from scratch by the self-contained deterministic script [`verify.py`](verify.py) (Python 3 stdlib, `numpy`, and `scipy` only; no `numba`; no network calls).

Command executed:
```bash
python3 -W error verify.py
```

Actual verbatim output (exit code `0`, zero warnings, wall-clock runtime `74.3 s`):
```text
==============================================================================================
PC-006706 VERIFICATION SUITE: DS-3fBGK 3-FLAVOR SUBGRID CLOSURE & QKE BENCHMARKS
==============================================================================================

[PART 1] EXACT MATHEMATICAL THEOREMS (1-5), REALIZABILITY, STIFFNESS & LORENTZ CHECK
  0. Exact 3x3 Hermitian commutator error:              9.930e-16 (< 1e-14)
  1. Thm 1 (Conservation, h/tau in [1e-2, 1e4]):        dTr=2.22e-16, dL=2.60e-18, dE=2.22e-14
  2. Thm 2 (Exact K_3 spectral cap spec(M) in (0, 1]):  [0.000071, 1.000000]
  2b. Single-Step Stiff Limit (h/tau = 1e4) vs Converged BGK ODE (Old beta=2/3 vs Exact Spectral-Norm vs Substep):
      Case                       | beta_old | 1st(old) err | beta_new | 1st(new) err | Substep err (N)
      Cross1-3f (1-pair, A=B)    |   0.6667 |       33.33% |   0.9999 |        0.00% |     0.00% (42)
      1Pair-Asym (1-pair, box)   |   0.6667 |       33.33% |   0.9999 |        0.01% |     0.00% (52)
      1Pair-Asym (1-pair, p0.5)  |   0.6667 |       33.33% |   0.9999 |        2.19% |     0.18% (52)
      Ef-2f (4sp sym, box)       |   0.6667 |        0.00% |   0.6666 |        0.01% |     0.00% (54)
      Ef-2f (4sp sym, p0.5)      |   0.6667 |        2.19% |   0.6666 |        2.19% |     0.18% (54)
      Cross2-3f (2-pair asym)    |   0.6667 |       23.29% |   0.7079 |       19.44% |     0.64% (58)
      Cross3-3f (3-pair asym)    |   0.6667 |        7.11% |   0.8006 |       21.31% |     0.26% (50)
  3. Thm 3 (Discrete Lyapunov bound excess):            -3.440e-17 (must be <= 1e-14)
  4. Thm 4 (Energy-decoupling Birkhoff T vs full bin):  1.388e-16 (< 1e-13)
  5. Thm 5 (S_3 / SO(3) / 1-step 4sp / 1-step 1-pair):  S3=8.33e-17, SO3=1.22e-15, 4sp=4.44e-16, 1pair=0.00e+00
  6. Fermi-Dirac M1 Realizability (2604.24970 Eq. 17):  ALL 6 sp PASS (min margin=0.0951), min dS_FD=+3.174e-03
  7a. Stiff Stability & Conservation Comparison (Cross2-3f, dt/tau = 1 .. 10^4):
       dt/tau | Eq11 Expl min(f) | NaiveImpl rel dL |   LiuV SecV min(f)/|dL| |   DS-3fBGK min(f)/|dL|
            1 |       +2.625e-05 |            0.34% | +0.000020 / 1.4e-17   | +0.000024 / 1.6e-17
           10 |       +2.625e-04 |           10.16% | +0.000091 / 5.6e-17   | +0.000044 / 4.2e-17
          100 |       -1.218e+01 |           49.97% | +0.000139 / 8.3e-17   | +0.000046 / 4.2e-17
        10000 |       -1.692e+03 |           91.70% | +0.000148 / 4.2e-17   | +0.000046 / 2.8e-17
  7b. Matched-Kernel Finite-Time & Stiff ODE Accuracy: DS-3fBGK vs Liu+2025 Sec. V / Eq. (2) (power0.5 + sigma_lobe):
      [Cross2-3f] algebraic t_conv/tau_fast: 9.5 (tol=1e-2), 106.8 (tol=1e-4)
         dt/tau | DS-3f 1-step |   DS-3f Sub (N) |   LiuV(1/rmax) (N) |  LiuV(exp) | LiuV(t_conv,1e-2)
            0.1 |        0.32% |     0.32% (  1) |        2.56% ( 48) |      2.22% |            10.45%
            1.0 |        8.88% |     1.79% (  5) |       10.73% ( 48) |      6.49% |            51.44%
            5.0 |       19.50% |     1.06% ( 13) |        9.06% ( 48) |      7.00% |            59.44%
           20.0 |       20.60% |     0.65% ( 23) |        3.75% ( 48) |      1.10% |            34.05%
          100.0 |       19.80% |     0.64% ( 37) |        1.06% ( 48) |      0.63% |            12.34%
        10000.0 |       19.44% |     0.64% ( 58) |        0.64% ( 48) |      0.64% |             4.25%
      [Cross3-3f] algebraic t_conv/tau_fast: 631.1 (tol=1e-2), 64827.6 (tol=1e-4)
         dt/tau | DS-3f 1-step |   DS-3f Sub (N) |   LiuV(1/rmax) (N) |  LiuV(exp) | LiuV(t_conv,1e-2)
            0.1 |        0.21% |     0.21% (  1) |        2.71% ( 68) |      2.52% |            10.02%
            1.0 |        6.11% |     1.44% (  5) |       12.70% ( 68) |     11.48% |            54.45%
            5.0 |       13.19% |     0.97% ( 12) |       12.36% ( 68) |     14.76% |            85.74%
           20.0 |       16.32% |     0.64% ( 21) |        5.95% ( 68) |      5.55% |            92.61%
          100.0 |       19.88% |     0.27% ( 30) |        1.47% ( 68) |      1.60% |            85.25%
        10000.0 |       21.31% |     0.26% ( 50) |        0.25% ( 68) |      0.26% |             6.85%
  8. Relativistic Lorentz-Boost Check (V = (0.2, -0.1, 0.5)c, |V| = 0.548c) & Exact 2-Beam FFI:
     - 4-vector covariance |J'_+- - Lam J_+-|:          5.55e-17 (< 1e-14)
     - Scalar -J_+.J_- / sqrt(-J_+.J_-) rel err:        5.02e-16 / 1.67e-16 (< 1e-14)
     - Frame-component (-J_+.J_-)/sqrt(J+0 J-0):        NOT Lorentz invariant! Changes by +16.76%
       (exact analytic factor mismatch: 6.66e-16 < 1e-14)
     - Fluid-frame scalar (-J_+.J_-)/sqrt((-u.J+)(-u.J-)) rel err: 1.64e-16 (< 1e-14)
     - Exact 2-beam FFI Im(omega)_max vs (1-v+.v-)sqrt(AB) err:    2.22e-16 (< 1e-14)

[PART 2] EXACT MULTI-ANGLE LINEAR STABILITY ANALYSIS (14 REGIMES)
  Regime             | 1-v+v- | sigma_LSA | [AB^.5/2pi]/LSA | sqrt(AB)/LSA | (-J+J-)^.5/LSA | sigma_lobe/LSA
  Ef-2f:e-mu         |  0.986 |   0.02450 |           0.208 |        1.305 |          1.296 |          1.287
  Ef-2f:e-tau        |  0.986 |   0.02450 |           0.208 |        1.305 |          1.296 |          1.287
  Cross1-3f:e-mu     |  1.167 |   0.02190 |           0.151 |        0.951 |          1.027 |          1.110
  Cross2-3f:e-mu     |  0.898 |   0.02763 |           0.240 |        1.509 |          1.430 |          1.356
  Cross2-3f:e-tau    |  0.997 |   0.03482 |           0.195 |        1.227 |          1.225 |          1.223
  Cross3-3f:e-mu     |  0.993 |   0.04475 |           0.193 |        1.214 |          1.210 |          1.206
  Cross3-3f:e-tau    |  0.986 |   0.02450 |           0.208 |        1.305 |          1.296 |          1.287
  Cross3-3f:mu-tau   |  0.982 |   0.01563 |           0.181 |        1.136 |          1.126 |          1.115
  DeepCore (xi=1.5)  |  1.390 |   0.07122 |           0.130 |        0.814 |          0.960 |          1.132
  InnerDec (xi=0.9)  |  1.267 |   0.07914 |           0.145 |        0.910 |          1.025 |          1.153
  MidDec   (xi=0.6)  |  1.005 |   0.05351 |           0.188 |        1.181 |          1.184 |          1.186
  OuterDec (xi=0.4)  |  0.705 |   0.03137 |           0.272 |        1.706 |          1.433 |          1.203
  GainLay  (xi=0.3)  |  0.536 |   0.01905 |           0.360 |        2.265 |          1.658 |          1.213
  FreeStrm (xi=0.2)  |  0.368 |   0.01644 |           0.517 |        3.249 |          1.972 |          1.197
  Summary across 14 regimes:
    Published Liu+25 sqrt(AB)/(2pi) / LSA : 0.228 +/- 0.097 (CV=42.7%, span=3.99x)
    Unscaled sqrt(AB) / LSA               : 1.434 +/- 0.612 (CV=42.7%, span=3.99x)
    Pure Lorentz scalar sqrt(-J+.J-) / LSA: 1.295 +/- 0.259 (CV=20.0%, span=2.05x)
    Comoving 2-beam sigma_lobe / LSA      : 1.211 +/- 0.070 (CV=5.8%, span=1.22x)

[RUNNING 10 RESOLVED 3-FLAVOR QKE BENCHMARKS IN PARALLEL ON 10 WORKERS...]
  All 10 resolved 3-flavor QKE simulations finished in 36.8s wall-clock!

[PART 3] SUITE A: ALL 4 PUBLISHED LIU+2025 (2503.18145) 3-FLAVOR QKE BENCHMARKS
  Model      | Method                   | Steps | L1(f)    | L1(G)    | delta_N  | FAM_rel 
  Ef-2f      | 4sp-BoxBGK (2506.07017)  |     1 |  0.00304 |  0.08612 |  0.00015 |   0.3199
  Ef-2f      | Liu2025 Box-3fBGK        |  3000 |  0.00304 |  0.08612 |  0.00015 |   0.3198
  Ef-2f      | DS-3fBGK (Ours)          |    54 |  0.00077 |  0.01789 |  0.00002 |   0.0170
  Cross1-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.22635 |  0.58831 |  0.02114 |   0.6775
  Cross1-3f  | Liu2025 Box-3fBGK        |  3000 |  0.00438 |  0.03928 |  0.00068 |   0.0685
  Cross1-3f  | DS-3fBGK (Ours)          |    64 |  0.00460 |  0.04116 |  0.00077 |   0.0728
  Cross2-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.09048 |  0.49413 |  0.01277 |   0.5472
  Cross2-3f  | Liu2025 Box-3fBGK        |  3000 |  0.02858 |  0.06505 |  0.00374 |   0.0678
  Cross2-3f  | DS-3fBGK (Ours)          |    58 |  0.01875 |  0.02789 |  0.00368 |   0.0139
  Cross3-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.02329 |  0.15413 |  0.00418 |   0.5088
  Cross3-3f  | Liu2025 Box-3fBGK        |  3000 |  0.03361 |  0.15055 |  0.00352 |   0.5308
  Cross3-3f  | DS-3fBGK (Ours)          |    78 |  0.03154 |  0.07829 |  0.00375 |   0.4897
  MEAN (4)   | 4sp-BoxBGK (2506.07017)  |     1 |  0.08579 |  0.33067 |       -- |   0.5134
  MEAN (4)   | Liu2025 Box-3fBGK        |  3000 |  0.01740 |  0.08525 |       -- |   0.2467
  MEAN (4)   | DS-3fBGK (Ours)          | 54-78 |  0.01391 |  0.04131 |       -- |   0.1484
  DS-3fBGK Reduction vs Liu+2025: L1(f) -20.0%, L1(G) -51.5% (2.06x lower), FAM -39.9%
  Suite A Ablation (spectral-norm prop, 4-model mean): box+nm_2pi = 0.01841/0.08608/0.2540, power0.5+nm_2pi = 0.01411/0.04106/0.1480 -> continuous kernel accounts for ~100% of asymptotic gain

[PART 4] SUITE B: NEW 3-FLAVOR QKE STRESS TESTS (MUON ASYMMETRY, MULTI-CROSSING, COLLISIONS)
  [MuonAsym-3f]
    4sp-BoxBGK            : L1(f)=0.16379 | L1(G)=0.38619 | delta_N=0.01504 | delta_F=0.01033
    Liu2025 Box-3fBGK     : L1(f)=0.07119 | L1(G)=0.10653 | delta_N=0.00774 | delta_F=0.00078
    DS-3fBGK (Ours)       : L1(f)=0.03771 | L1(G)=0.09446 | delta_N=0.00213 | delta_F=0.00350
  [MultiCross-3f]
    4sp-BoxBGK            : L1(f)=0.02123 | L1(G)=0.25282 | delta_N=0.00422 | delta_F=0.00069
    Liu2025 Box-3fBGK     : L1(f)=0.02067 | L1(G)=0.21917 | delta_N=0.00209 | delta_F=0.00056
    DS-3fBGK (Ours)       : L1(f)=0.01526 | L1(G)=0.17886 | delta_N=0.00115 | delta_F=0.00047
  [Coll-3f] (Asymmetric EA collisions + decoherence, macro-step dt_macro=50 mu^-1, 0 spatial cells)
    NoOsc (coll only)                 : Final L1(f)=0.26551 | Final dF=0.04882 | Traj RMSE(N)=0.00693
    4sp-BoxBGK + coll                 : Final L1(f)=0.08801 | Final dF=0.01342 | Traj RMSE(N)=0.00863
    Liu2025 Box-3fBGK (expl) + coll   : Final L1(f)=0.04556 | Final dF=0.00363 | Traj RMSE(N)=0.00308
    Liu2025 SecV (box+nm2pi) + coll   : Final L1(f)=0.04573 | Final dF=0.00364 | Traj RMSE(N)=0.00310
    Abl: box + nm_2pi (DS-3f)         : Final L1(f)=0.04636 | Final dF=0.00377 | Traj RMSE(N)=0.00309
    Abl: box + sqrt(AB) (DS-3f)       : Final L1(f)=0.03793 | Final dF=0.00263 | Traj RMSE(N)=0.00338
    Abl: power0.5 + nm_2pi (DS-3f)    : Final L1(f)=0.03995 | Final dF=0.00625 | Traj RMSE(N)=0.00245
    Abl: p0.5+lobe (LiuV SecV)        : Final L1(f)=0.03407 | Final dF=0.00308 | Traj RMSE(N)=0.00257
    DS-3fBGK (power0.5+lobe) + coll   : Final L1(f)=0.03388 | Final dF=0.00312 | Traj RMSE(N)=0.00260

[PART 5] SUITE C: 3D NON-AXISYMMETRIC NSM1 (2409.04405 TABLES II-III) & NSM1-3f-MUON
  [NSM1]
    No conversion               : delta_N=0.0808 | 10*dFvec=0.1452 | delta_f=0.2647
    4sp Box3D (Richers+2024)    : delta_N=0.0166 | 10*dFvec=0.0013 | delta_f=0.0359
    DS-3fBGK (3D Continuous)    : delta_N=0.0007 | 10*dFvec=0.0010 | delta_f=0.0102
  [NSM1-3f-Muon]
    No conversion               : delta_N=0.0844 | 10*dFvec=0.1470 | delta_f=0.2762
    4sp Box3D (Richers+2024)    : delta_N=0.0250 | 10*dFvec=0.0093 | delta_f=0.0793
    Liu2025 Box-3fBGK           : delta_N=0.0203 | 10*dFvec=0.0029 | delta_f=0.0738
    Abl: power0.5_3d + nm_2pi   : delta_N=0.0046 | 10*dFvec=0.0055 | delta_f=0.0542
    DS-3fBGK (3D Continuous)    : delta_N=0.0045 | 10*dFvec=0.0055 | delta_f=0.0541

[PART 6] SUITE D2: GLOBAL 1D OPEN-BOUNDARY ADVECTIVE+COLLISIONAL 3f-QKE vs 16x COARSER TRANSPORT
  Resolved 3f-QKE (Nz=240, dt=0.450, PMNS H_vac) time: 14.7s

  (a) Full Kernel x Rate Ablation Matrix (all 3-flavor entries run via DS-3fBGK spectral-norm propagator):
  Model / Ablation Variant                 | Time[s] | RelL1(n)  | RelL1(F)  | L1(f_ang) | max(dt*r) | max|dL|  
  NoOsc (classical)                        |   0.016 |   0.12305 |   0.17011 |   0.03253 |        -- |        --
  4sp-BoxBGK (2506.07017, semi-impl)       |   0.066 |   0.12138 |   0.16796 |   0.03212 |     0.007 |  3.29e-04
  Liu2025 rate: box + sqrt(AB)/(2pi)       |   0.168 |   0.08878 |   0.11818 |   0.02517 |     0.020 |  4.16e-17
  Kernel only:  power0.5 + sqrt(AB)/(2pi)  |   0.313 |   0.08480 |   0.11509 |   0.02461 |     0.020 |  3.30e-17
  Rate only:    box + sqrt(AB)             |   0.167 |   0.05754 |   0.06725 |   0.01650 |     0.104 |  3.12e-17
  Rate+lobe:    box + sigma_lobe           |   0.192 |   0.05403 |   0.06590 |   0.01567 |     0.140 |  3.12e-17
  Kern+rate:    power0.5 + sqrt(AB)        |   0.321 |   0.05280 |   0.06369 |   0.01565 |     0.104 |  2.95e-17
  DS-3fBGK:     power0.5 + sigma_lobe      |   0.480 |   0.05085 |   0.06332 |   0.01510 |     0.141 |  2.78e-17
  Total reduction (DS-3fBGK vs box+sqrt(AB)/(2pi)): RelL1(n) -42.7%, RelL1(F) -46.4%, L1(f_ang) -40.0%
  Attribution:
    - Removing 1/(2pi) alone (box+sqrt(AB)):        RelL1(n) -35.2% (82.4% of total gain), RelL1(F) -43.1% (92.8% of total gain)
    - Continuous kernel alone (power0.5+pub rate):  RelL1(n) -4.5%, RelL1(F) -2.6%
    - Continuous kernel at sigma_lobe (box->p0.5):  RelL1(n) -5.9%, RelL1(F) -3.9%

  (b) Propagator-Control Comparison in Suite D2 (non-stiff regime: max(dt*r) <= 0.141):
  Kernel + Rate          | Propagator       | RelL1(n)  | RelL1(F)  | L1(f_ang) | max|dL|  
  box + sqrt(AB)/(2pi)   | ds3f_spec_rat    |   0.08878 |   0.11818 |   0.02517 |  4.16e-17
  box + sqrt(AB)/(2pi)   | expl_euler       |   0.08846 |   0.11763 |   0.02510 |  2.78e-17
  box + sqrt(AB)/(2pi)   | liu25_sec5_semi  |   0.08879 |   0.11818 |   0.02517 |  3.82e-17
  box + sqrt(AB)/(2pi)   | naive_impl_1st   |   0.08872 |   0.11813 |   0.02516 |  1.35e-06
  box + sqrt(AB)         | ds3f_spec_rat    |   0.05754 |   0.06725 |   0.01650 |  3.12e-17
  box + sqrt(AB)         | expl_euler       |   0.05651 |   0.06726 |   0.01621 |  3.47e-17
  box + sqrt(AB)         | liu25_sec5_semi  |   0.05754 |   0.06725 |   0.01650 |  3.82e-17
  box + sqrt(AB)         | naive_impl_1st   |   0.05708 |   0.06717 |   0.01639 |  2.60e-05
  power0.5 + sigma_lobe  | ds3f_spec_rat    |   0.05085 |   0.06332 |   0.01510 |  2.78e-17
  power0.5 + sigma_lobe  | expl_euler       |   0.05149 |   0.06447 |   0.01528 |  4.16e-17
  power0.5 + sigma_lobe  | liu25_sec5_semi  |   0.05122 |   0.06371 |   0.01515 |  2.78e-17
  power0.5 + sigma_lobe  | naive_impl_1st   |   0.05071 |   0.06344 |   0.01508 |  4.01e-05

[PART 7] SUITE D1: ILLUSTRATIVE 1D SPHERICAL FIXED-BACKGROUND TRANSPORT ON HAND-WRITTEN ANALYTIC PROFILES
  NOTE: 1.1 ms evolution on frozen hand-written analytic profiles (no coupled hydrodynamics,
        no progenitor calibration, no resolved QKE reference solution). Closure-sensitivity &
        stability/conservation diagnostic only; 3f_box is also run via ds3f_propagator.
  All 22 spherical multi-energy transport runs finished in 9.9s

  --- PROFILE_A_COOL_MANTLE (with_muons=True) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  19.3  26.9  24.5 | 10.95 14.10 14.19  15.64 |     0
  3sp_equip  |    4.0959 | +263.35% |    40.8 |   2.657 | 0.4743 |  16.8  19.8  19.8  19.8  19.8 | 11.70 14.77 14.77  14.77 |     0
  4sp_box    |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  19.3  26.9  24.5 | 10.95 14.10 14.19  15.64 |     0
  3f_box     |    1.1627 |   +3.14% |    40.8 |   0.754 | 0.4951 |  12.4  13.7  19.3  26.9  24.4 | 11.01 14.15 14.19  15.59 |    26
  ds3f       |    1.1627 |   +3.14% |    40.8 |   0.754 | 0.4951 |  12.4  13.7  19.3  26.9  24.4 | 11.01 14.15 14.19  15.59 |    26

  --- PROFILE_A_COOL_MANTLE (with_muons=False) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  24.5  25.1  24.5 | 10.95 14.10 15.64  15.64 |     0
  3sp_equip  |    4.6223 | +310.05% |    40.8 |   2.998 | 0.4684 |  17.0  20.3  20.3  20.3  20.3 | 11.80 14.98 14.98  14.98 |     0
  4sp_box    |    1.1813 |   +4.80% |    40.8 |   0.766 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.04 14.17 15.61  15.61 |    25
  3f_box     |    1.1778 |   +4.48% |    40.8 |   0.764 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.03 14.17 15.61  15.61 |    26
  ds3f       |    1.1778 |   +4.49% |    40.8 |   0.764 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.03 14.17 15.61  15.61 |    26

  --- PROFILE_B_HOT_MANTLE (with_muons=True) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    5.1152 |   +0.00% |    58.8 |   0.728 | 0.4858 |  18.6  19.0  12.2  17.3  15.9 | 11.90 17.41 12.90  14.38 |     0
  3sp_equip  |    3.9947 |  -21.90% |    58.8 |   0.569 | 0.5161 |  18.7  17.3  17.3  17.3  17.3 | 11.24 15.41 15.41  15.41 |     0
  4sp_box    |    3.7906 |  -25.90% |    58.8 |   0.540 | 0.5156 |  16.4  14.9  16.1  19.8  16.1 | 11.72 16.89 13.78  13.78 |     6
  3f_box     |    3.9370 |  -23.03% |    58.8 |   0.560 | 0.5124 |  16.7  15.4  13.6  18.9  18.0 | 11.76 16.85 13.24  14.05 |     7
  ds3f       |    3.8174 |  -25.37% |    58.8 |   0.543 | 0.5154 |  16.4  15.0  13.7  19.0  18.1 | 11.74 16.74 13.25  13.99 |     8

  --- PROFILE_B_HOT_MANTLE (with_muons=False) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    5.1152 |   +0.00% |    58.8 |   0.728 | 0.4858 |  18.6  19.0  15.9  16.2  15.9 | 11.90 17.41 14.38  14.38 |     0
  3sp_equip  |    4.2429 |  -17.05% |    58.8 |   0.604 | 0.5100 |  18.8  17.6  17.6  17.6  17.6 | 11.28 15.57 15.57  15.57 |     0
  4sp_box    |    3.8405 |  -24.92% |    58.8 |   0.547 | 0.5175 |  16.4  14.9  17.7  19.3  17.7 | 11.77 16.75 14.16  14.16 |     7
  3f_box     |    3.8414 |  -24.90% |    58.8 |   0.547 | 0.5174 |  16.4  14.9  17.7  19.3  17.7 | 11.77 16.75 14.16  14.16 |    36
  ds3f       |    3.7244 |  -27.19% |    58.8 |   0.530 | 0.5209 |  16.1  14.5  17.8  19.5  17.8 | 11.75 16.62 14.10  14.10 |    32

  Profile B (with_muons=True) kernel-vs-rate sensitivity check (stiff regime dt_ffc >> tau):
    box + sqrt(AB)/(2pi)        : Qdot=3.9370 B/s (-23.03%), Ye_eq=0.5124
    box + sigma_lobe            : Qdot=3.9382 B/s (-23.01%), Ye_eq=0.5124
    power0.5 + sqrt(AB)/(2pi)   : Qdot=3.8174 B/s (-25.37%), Ye_eq=0.5154
    power0.5 + sigma_lobe       : Qdot=3.8174 B/s (-25.37%), Ye_eq=0.5154
  Suite D1 stability/conservation check (3f_box & ds3f): all f in [0, 1], max rel |dL_i| across FFC steps = 1.08e-15

==============================================================================================
ALL PC-006706 VERIFICATION CHECKS PASSED! Total wall-clock time: 74.3s
==============================================================================================
```

## Sources

Every source listed below was directly downloaded and inspected in its full LaTeX source:

1. H.-T. Janka (2025), *Long-Term Multidimensional Models of Core-Collapse Supernovae: Progress and Challenges*, *Annu. Rev. Nucl. Part. Sci.* **75**, 425 ([arXiv:2502.14836](https://arxiv.org/abs/2502.14836)) — Problem statement, Neutrino-Flavor Conversion textbox, & Sec. 6 Future Issues.
2. K. Mori, T. Takiwaki, K. Kotake, and S. Horiuchi (2025), *Three-dimensional core-collapse supernova models with phenomenological treatment of neutrino flavor conversions*, *PASJ* ([arXiv:2501.15256](https://arxiv.org/abs/2501.15256)) — 3D IDSA CCSN simulations with parametric $\rho_c$ 3-species equipartition.
3. A. Mezzacappa (2026), *Core Collapse Supernova Modeling: The Next Ten Years*, *Class. Quantum Grav.* ([arXiv:2604.24970](https://arxiv.org/abs/2604.24970)) — Sec. 2.3 Eq. (17) (`eq:eddingtonFactorBounds`, Fermi–Dirac M1 realizability), Sec. 2.4 conservation, Sec. 3.1 Eq. (19) (`eq:eom_ch2`, covariant QKE with $\epsilon = p^\alpha u_\alpha$), and Sec. 5 open FFC subgrid problem.
4. J. Liu, H. Nagakura, M. Zaizen, L. Johns, and S. Yamada (2025), *Asymptotic states of fast neutrino-flavor conversions in the three-flavor framework*, *Phys. Rev. D* ([arXiv:2503.18145](https://arxiv.org/abs/2503.18145)) — Eq. (2) single-$\tau$ BGK transport, Eqs. (3)–(10) (especially Eq. (6) $\tau^{ij} = 2\pi/\sqrt{AB}$ and box survival Eqs. (8)–(9)), Table I (`Ef-2f`, `Cross1-3f`, `Cross2-3f`, `Cross3-3f`), Sec. IV validation, Sec. V subgrid implementation (advising against Eq. (11) and proposing two-stage Eq. (2) relaxation toward precomputed $f_i^{a,3f}$), and Appendix A.
5. R. Akaho, H. Nagakura, and S. Yamada (2025), *Boltzmann-radiation-hydrodynamics simulations of core-collapse supernovae with fast neutrino flavor conversions*, *Phys. Rev. D* **112**, 043015 ([arXiv:2506.07017](https://arxiv.org/abs/2506.07017)) — Eqs. (16)–(26) (`4spBGK`), Sec. III.A.2 Eqs. (39)–(40) (recommended conservative semi-implicit update), and Sec. III.A.3 Eqs. (41)–(42) (pointwise implicit lepton-number non-conservation).
6. R. Akaho, H. Nagakura, W. Iwakami et al. (2026), *Bifurcated impact of neutrino fast flavor conversion on core-collapse supernovae informed by multi-angle neutrino radiation hydrodynamics* ([arXiv:2601.08269](https://arxiv.org/abs/2601.08269)) — 2D GR Boltzmann-RHD with 4-species Box-BGK ($9\text{–}20\,M_\odot$ accretion-rate bifurcation).
7. S. Richers, J. Froustey, S. Ghosh, F. Foucart, and J. Gomez (2024), *Asymptotic-state prediction for fast flavor transformation in neutron star mergers* ([arXiv:2409.04405](https://arxiv.org/abs/2409.04405)) — `Box3D` Eq. (22), moment error metrics Eqs. (23)–(25), and 3D non-axisymmetric `NSM1` benchmark Tables II–III.
8. M. George, Z. Xiong, M.-R. Wu, and C.-Y. Lin (2024), *Evolution and the quasistationary state of collective fast neutrino flavor conversion in three dimensions without axisymmetry* ([arXiv:2409.08833](https://arxiv.org/abs/2409.08833)) — 2-flavor 3D `power-1/2-a` survival kernel Eqs. (28)–(29).
9. Z. Xiong, M.-R. Wu, S. Abbar, S. Bhattacharyya, M. George, and C.-Y. Lin (2023), *Evaluating approximate asymptotic distributions for fast neutrino flavor conversions in a periodic 1D box* ([arXiv:2307.11129](https://arxiv.org/abs/2307.11129)) — 2-flavor Power-1/2 survival probability ansatz.
10. Z. Xiong, M.-R. Wu, M. George, and C.-Y. Lin (2025), *Robust integration of fast flavor conversions in classical neutrino transport*, *Phys. Rev. Lett.* ([arXiv:2403.17269](https://arxiv.org/abs/2403.17269)) — 2-flavor Power-1/2 Eq. (2) and global 1D open-boundary QKE benchmark methodology.
11. Z. Xiong, M.-R. Wu, M. George, C.-Y. Lin, N. K. Largani, T. Fischer, and G. Martínez-Pinedo (2024), *Fast neutrino flavor conversions in a supernova: emergence, evolution, and effects* ([arXiv:2402.19252](https://arxiv.org/abs/2402.19252)) — 3-flavor spherical QKE with collisions.
12. S. Shalgar and I. Tamborra (2025), *Three flavor revolution in fast pairwise neutrino conversion* ([arXiv:2503.03835](https://arxiv.org/abs/2503.03835)) — 3-flavor QKE with weak magnetism.
13. E. Urquilla and L. Johns (2026), *Testing common approximations of neutrino fast flavor conversion*, *Phys. Rev. D* **113**, 103013 ([arXiv:2510.23917](https://arxiv.org/abs/2510.23917)); M. Zaizen and H. Nagakura (2026), *Fast Neutrino-Flavor Conversion with Attenuation and Global Lepton Gradient* ([arXiv:2604.13617](https://arxiv.org/abs/2604.13617)); S. Takahashi, H. Nagakura, M. Zaizen, C. Kato, and J. Liu (2026), *Dynamic Competition of Fast and Collisional Neutrino Flavor Instabilities with Collisional Damping in Spatially Inhomogeneous Systems*, *Phys. Rev. D* ([arXiv:2605.10435](https://arxiv.org/abs/2605.10435)); Z. Xiong and M.-R. Wu (2026), *Neutrino quantum kinetics for fast flavor conversion in a time-dependent environment*, *Phys. Rev. D* **114**, 123026 ([arXiv:2608.07773](https://arxiv.org/abs/2608.07773)) — Limitations of local homogenization and discrete-instability approximations, radial lepton-gradient adiabaticity, FFI+CFI collisional competition, and dynamically propagating flavor-swap episodes.

## Comparison with known results

**Earlier submissions:** Only our own prior drafts on `OpenRSI-Foundation/physics-commons` issue `#11973` (checked 2026-12-31; no other prior submissions exist for `PC-6706` / `PC-006706`). This Round-2 revision addresses both reviewer requests raised in `pc-intake:revision-2`.

| Property / Benchmark Metric | `3sp-Equip` (`2501.15256`) | `4sp-BoxBGK` / `Box3D` (`2506.07017`, `2409.04405`) | `Liu+2025 Box-3fBGK` (`2503.18145`, Sec. V / Eq. (2) subgrid) | **`DS-3fBGK` (This Work)** |
|---|---|---|---|---|
| **Flavor representation** | 3-sp ($\nu_x = \bar\nu_x$) | 4-sp ($\nu_\mu = \nu_\tau$, $\bar\nu_\mu = \bar\nu_\tau$) | True 6-sp (3-flavor) | **True 6-sp (3-flavor)** |
| **Angular kernel** | Angle-blind ($\rho < \rho_c$) | Discontinuous box | Discontinuous pairwise box | **Continuous multi-crossing 1D & $S^2$** |
| **Rate vs $\sigma_{\rm LSA}$ (14 regimes: mean / CV / span)** | None (instantaneous) | $\sqrt{AB}/(2\pi)$ ($0.23$ / $42.7\%$ / $3.99\times$) | $\sqrt{A_{ij}B_{ij}}/(2\pi)$ ($0.23$ / $42.7\%$ / $3.99\times$; unscaled $\sqrt{AB}$: $1.43$) | **Comoving $\sigma_{\rm lobe}^{ij}$ ($1.21$ / $5.8\%$ / $1.22\times$; frame-dependent in lab components, fluid-frame scalar $\sigma_{\rm lobe}(u)$)** |
| **Stiff ($\Delta t/\tau = 10^4$) positivity & $L_i$ conservation** | Ad hoc shift; unphysical | 4-sp semi-implicit stays $f\in[0,1]$ & conserves $L_e$ (naive implicit loses $91.7\%$ $L_i$) | **Sec. V / Eq. (2) two-stage semi-implicit stays $f \in [0, 1]$ & $\max|\Delta L_i| = 4.2\times 10^{-17}$** (Sec. V advises against direct Eq. (11) explicit Euler, which explodes to $\min f = -1692$; requires stable conservative Stage-1 Eq. (3) solve) | **Strictly $f \in [0, 1]$ & $\max|\Delta L_i| = 2.8\times 10^{-17}$** (single step exact for 1-pair & 4-sp box limits; adaptive Birkhoff substepping required for multi-pair accuracy at $h \gtrsim \tau$) |
| **Matched-kernel ODE error & substeps ($\Delta t/\tau_{\rm fast} \in [0.1, 10^4]$ on `Cross2-3f` / `Cross3-3f`)** | N/A | N/A (4-sp only) | Sec. V ($\tau = 1/r_{\max}$): **$2.56\text{–}10.73\%$** ($48$ st) / **$2.71\text{–}12.70\%$** ($68$ st) at $\Delta t/\tau \in [0.1, 5]$, **$0.64\%$ / $0.25\%$** at $10^4$; literal $\tau = t_{\rm conv}$ (`tol=1e-2`): **$10.5\text{–}92.6\%$** (algebraic $t_{\rm conv}$ diverges with `tol`) | **Adaptive Birkhoff (`DS-3f Sub`): $0.32\text{–}1.79\%$ ($1\text{–}13$ st) / $0.21\text{–}1.44\%$ ($1\text{–}12$ st) at $\Delta t/\tau \in [0.1, 5]$ ($5.8\text{–}12.9\times$ lower error), $0.64\%$ ($58$ st) / $0.26\%$ ($50$ st) at $10^4$** (single step: $19.4\%$ / $21.3\%$ at $10^4$) |
| **Lyapunov convergence & Fermi–Dirac M1 realizability (`2604.24970` Eq. (17))** | Not satisfied | No 3-flavor proof | Heuristic Appendix A only | **Exact discrete proofs (Theorems 2 & 3)** |
| **Suite A (`2503.18145` 4-model mean): $L_1(f)$ / $L_1(G)$ / $\mathrm{FAM}_{\rm rel}$** | N/A | $0.08579$ / $0.33067$ / $0.5134$ | $0.01740$ / $0.08525$ / $0.2467$ ($3000$ fixed steps in Sec. IV) | **$0.01391$ ($-20.0\%$) / $0.04131$ ($-51.5\%$) / $0.1484$ ($-39.9\%$)** ($54\text{–}78$ substeps; driven by continuous kernel) |
| **Suite B (`MuonAsym-3f` / `MultiCross-3f` / `Coll-3f`) $L_1(f)$** | N/A | $0.1638$ / $0.0212$ / $0.0880$ | $0.0712$ / $0.0207$ / $0.0456$ (Sec. V on `Coll-3f`: $0.0457$) | **$0.0377$ ($-47\%$) / $0.0153$ ($-26\%$) / $0.0339$ ($-26\%$)** (`Coll-3f`: both shorter $\tau$ & continuous kernel contribute) |
| **Suite C 3D `NSM1` (`2409.04405`): $\delta_N$ / $\delta_f$** | N/A | $0.0166$ / $0.0359$ | $0.0166$ / $0.0359$ ($\mu=\tau$) | **$0.0007$ ($23.7\times$ lower) / $0.0102$ ($3.5\times$ lower)** (3D continuous kernel) |
| **Suite C 3D `NSM1-3f-Muon`: $\delta_N$ / $\delta_f$** | N/A | $0.0250$ / $0.0793$ | $0.0203$ / $0.0738$ | **$0.0045$ ($4.5\times$ lower) / $0.0541$ ($-27\%$)** (3D continuous kernel) |
| **Suite D2 Global 1D Open QKE ($16\times$ coarser): $\mathrm{Rel}L_1(n)$ / $\mathrm{Rel}L_1(F)$** | N/A | $0.12138$ / $0.16796$ (misses FFC; $|\Delta L|=3.3\times 10^{-4}$) | $0.08878$ / $0.11818$ (via `ds3f_spec_rat`; `expl_euler`: $0.08846$ / $0.11763$; `liu25_sec5_semi`: $0.08879$ / $0.11818$); **box + $\sqrt{AB}$ alone: $0.05754$ / $0.06725$** | **$0.05085$ ($-42.7\%$) / $0.06332$ ($-46.4\%$)** ($82.4\%$ / $92.8\%$ from removing $1/(2\pi)$; kernel adds $-5.9\%/-3.9\%$ at $\sigma_{\rm lobe}$) |
| **Suite D1 Illustrative Analytic Profiles (1.1 ms, fixed background, no reference)** | Profile A: $+263.35\%$; Profile B: $-21.90\%$ (muons) | Profile A: $+0.00\%$ ($0$ cells); Profile B: $-25.90\%$ | Profile A: $+3.14\%$; Profile B: $-23.03\%$ (via `ds3f_propagator`) | **Profile A: $+3.14\%$; Profile B: $-25.37\%$** (all $f\in[0,1]$, $\max\text{rel}|\Delta L_i|=1.08\times 10^{-15}$; illustrative sensitivity only, no CCSN RHD runs) |

**Summary of Improvement Over Prior Art (With Honest Attribution):**
- Relative to **Liu et al. (2025, arXiv:2503.18145)**, we drop any claim that stiffly conservative 3-flavor BGK integration was an open gap: their Sec. V explicitly advises against using Eq. (11) directly and proposes a two-stage Eq. (2) relaxation toward precomputed $f_i^{a,3f}$ which already stays positive ($f \in [0, 1]$) and conserves $L_e, L_\mu, L_\tau$ to machine precision at stiff $\Delta t \gg \tau$ when Stage 1 is solved conservatively. Our controlled comparisons isolate three concrete advances of `DS-3fBGK` over Liu et al. (2025):
  1. **Continuous multi-crossing 1D/$S^2$ kernels** drive virtually all of the asymptotic-state accuracy gains in Suite A ($-51.5\%$ in $L_1(G)$, $-39.9\%$ in FAM), `MuonAsym-3f` ($-47.0\%$), `MultiCross-3f` ($-26.2\%$), and 3D `NSM1` / `NSM1-3f-Muon` ($3.5\text{–}23.7\times$ moment improvements).
  2. **Shorter comoving lobe-angle relaxation time** (primarily removing the $1/(2\pi)$ factor from Liu et al. Eq. (6), supplemented by $(1 - \bar{\mathbf{v}}_+\cdot\bar{\mathbf{v}}_-)$ which reduces 14-regime LSA CV from $42.7\%$ to $5.8\%$) accounts for the majority of the finite-time Suite D2 advective-transport error reduction ($82.4\%$ of $\mathrm{Rel}L_1(n)$ and $92.8\%$ of $\mathrm{Rel}L_1(F)$ gain), with the continuous kernel adding $-4.5\%/-2.6\%$ at the published rate and $-5.9\%/-3.9\%$ at $\sigma_{\rm lobe}$.
  3. **Exact $K_3$ spectral-norm Birkhoff propagator & discrete proofs (Theorems 1–5):** While both `DS-3fBGK` adaptive substepping and `Liu+2025 Sec. V` ($\tau = 1/r_{\max}$) achieve strict positivity, machine-precision conservation, and matched asymptotic accuracy in the stiff limit ($\Delta t/\tau = 10^4$), `DS-3fBGK` avoids Stage 1's $t \to \infty$ integration at small/moderate $\Delta t$, avoids the tolerance-divergent algebraic $t_{\rm conv}$, achieves $5.8\text{–}12.9\times$ lower ODE error at $2\text{–}68\times$ fewer inner substeps across $\Delta t/\tau_{\rm fast} \in [0.1, 20]$ on unequal multi-sector benchmarks, gives exact 1-step relaxation in both 1-pair and 4-species limits, and establishes exact discrete Lyapunov convergence and Fermi–Dirac M1 realizability (`2604.24970` Eq. (17)).
- Relative to **Akaho et al. (2025, arXiv:2506.07017)** and **Richers et al. (2024, arXiv:2409.04405)**, `DS-3fBGK` preserves distinct $\nu_\mu, \bar\nu_\mu, \nu_\tau, \bar\nu_\tau$ evolution and individual $L_e, L_\mu, L_\tau$ conservation (avoiding 4-species $\mu$-$\tau$ averaging cancellations in `Cross1-3f`, `MuonAsym-3f`, Suite D2, and Suite D1 Profile A with muons) while guaranteeing exact Fermi–Dirac M1 realizability (`2604.24970` Eq. (17)).
- Relative to **Mori et al. (2025, arXiv:2501.15256)** and **Akaho et al. (2026, arXiv:2601.08269)**, those works performed coupled multi-dimensional CCSN radiation-hydrodynamics simulations using phenomenological or 4-species Box-BGK prescriptions. We do **not** perform coupled CCSN simulations here; our Suite D1 tests only demonstrate numerical stability, exact conservation, and qualitative closure sensitivity on hand-written fixed-background analytic profiles over $1.1\,\mathrm{ms}$, leaving coupled 3D GR-RHD progenitor simulations (Part II of PC-006706) for future work.
