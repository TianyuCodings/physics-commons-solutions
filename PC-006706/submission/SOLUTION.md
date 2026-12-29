## Result

We construct and validate **DS-3fBGK** (*Doubly-Stochastic Graph-Laplacian 3-Flavor BGK*), a mathematically proved, unconditionally stable, strictly conserving, and Fermi–Dirac realizability-preserving **six-species (three-flavor)** subgrid closure for fast neutrino flavor conversion (FFC) designed for stiff global radiation-hydrodynamics timesteps ($\Delta t_{\rm hydro} \gg \tau_{\rm FFC}$). All quantitative accuracy validations in this work are performed against **10 resolved 3-flavor quantum-kinetic equation (QKE) box and 1D open-slab benchmarks** (plus illustrative fixed-background 1D spherical analytic-profile sensitivity tests); **no coupled core-collapse supernova (CCSN) radiation-hydrodynamics runs are performed here**.

The closure lifts the continuous 3-flavor BGK relaxation ODE of Liu et al. (2025, arXiv:2503.18145, Eq. (3)) into an exact **symmetric, positive-semidefinite (PSD) weighted graph-Laplacian discrete update** on the flavor triangle $K_3 = \{e, \mu, \tau\}$,
$$\mathbf{f}^{(n+1)}(E,\mathbf{n}) = \mathcal{M}(\mathbf{n}; h)\,\mathbf{f}^{(n)}(E,\mathbf{n}), \qquad \mathcal{M}(\mathbf{n}; h) = I_3 - \Delta(\mathbf{n}; h),$$
with off-diagonal couplings $\Delta_{ij}(\mathbf{n}; h) = -\beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})]$ ($i\neq j$) and diagonal entries $\Delta_{ii} = -\sum_{j\neq i}\Delta_{ij}$, combining three structural elements:

1. **Sharp Spectral-Cap Discrete Step Factor:**
   $$\beta_{ij}(h) \equiv \frac{2}{3}\!\left(1 - e^{-\frac{3}{2} h / \tau^{ij}}\right) \in \left[0, \frac{2}{3}\right],$$
   which is angle-independent, first-order accurate as $h/\tau^{ij} \to 0$, and saturates at $2/3$ as $h/\tau^{ij}\to\infty$. This guarantees $0 \preceq \Delta(\mathbf{n}; h) \preceq \frac{1}{3} L_{K_3} \preceq I_3$, so $\mathcal{M}(\mathbf{n}; h)$ is **symmetric doubly stochastic and PSD with $\mathrm{spec}(\mathcal{M}) \subset [0, 1]$ for every step size $h > 0$**.
2. **Continuous Multi-Crossing, $SO(3)$-Covariant Pairwise Survival Kernels $P_{ij}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$:**
   Extending the 2-flavor single-crossing Power-1/2 kernel (Xiong et al. 2023, arXiv:2307.11129; Xiong et al. 2025, arXiv:2403.17269 Eq. (2)) and 2-flavor 3D kernel (George et al. 2024, arXiv:2409.08833 Eqs. (28)–(29)) to **all three coupled flavor pairs** $(e\mu, e\tau, \mu\tau)$ with **arbitrary multiple zero crossings** using the exact distance to the crossing set, $d_{ij}(v) = \min_m |v - v_{c,m}^{ij}|$ in 1D and $D_{ij}(\mathbf{n}) = 1 - \max_{\mathbf{u}\in\Omega_<^{ij}}(\mathbf{n}\cdot\mathbf{u})$ on $S^2$, with width $w_{ij}$ fixed by exact pairwise lepton-number conservation $\int \frac{d\Omega}{4\pi}[1 - P_{ij}(\mathbf{n})] G^{ij}(\mathbf{n}) = 0$.
3. **Comoving-Frame Two-Beam Lobe-Angle Competition Rate:**
   $$\frac{1}{\tau_{\rm lobe}^{ij}} \equiv \sigma_{\rm lobe}^{ij} = \frac{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}{\sqrt{A_{ij} B_{ij}}} = \left(1 - \bar{\mathbf{v}}_+^{ij}\cdot\bar{\mathbf{v}}_-^{ij}\right)\sqrt{A_{ij} B_{ij}},$$
   evaluated in the local comoving fluid rest frame from the positive/negative lepton-number four-currents $J_+^{ij,\mu} = B_{ij}(1, \bar{\mathbf{v}}_+^{ij})$ and $J_-^{ij,\mu} = A_{ij}(1, \bar{\mathbf{v}}_-^{ij})$ (in $(-+++)$ signature). As a frame-component expression, $(-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu})/\sqrt{A_{ij} B_{ij}}$ is **not Lorentz invariant** because $B_{ij} = J_+^{ij,0}$ and $A_{ij} = J_-^{ij,0}$ are frame-dependent time components (changing by $+16.76\%$ under a $0.548c$ boost in our verification test); rather, it is the rest-frame evaluation of the exact two-beam maximum temporal growth rate $\sigma_{\rm lobe}^{ij}(u) = (-g_{\mu\nu}J_+^{ij,\mu}J_-^{ij,\nu})/\sqrt{(-u_\alpha J_+^{ij,\alpha})(-u_\beta J_-^{ij,\beta})}$ defined with respect to the fluid four-velocity $u^\mu$. Across 14 linear-stability regimes from deep core ($\xi=1.5$) to free streaming ($\xi=0.2$) and all unstable sectors of arXiv:2503.18145, $\sigma_{\rm lobe}^{ij}/\sigma_{\rm LSA} = 1.21 \pm 0.07$ (CV $5.8\%$, total span $1.22\times$), versus $0.23 \pm 0.10$ (CV $42.7\%$, span $3.99\times$) for the published rate $\sqrt{A_{ij}B_{ij}}/(2\pi)$ of Liu et al. (2025, Eq. (6))—or $1.43 \pm 0.61$ (same CV $42.7\%$, span $3.99\times$) for unscaled $\sqrt{A_{ij}B_{ij}}$—and $1.30 \pm 0.26$ (CV $20.0\%$, span $2.05\times$) for the pure-neutrino Lorentz scalar $\sqrt{-g_{\mu\nu} J_+^{ij,\mu} J_-^{ij,\nu}}$.

**Five Exact Theorems** are proved and numerically verified to machine precision ($\le 1.4\times 10^{-14}$) for all $h > 0$:
- **Theorem 1 (Unconditional Exact Conservation):** Pointwise $\mathrm{Tr}\,\rho(E,\mathbf{n})$, $\mathrm{Tr}\,\bar\rho(E,\mathbf{n})$, total number, energy, and momentum fluxes, AND all three angle-integrated flavor lepton numbers $L_e, L_\mu, L_\tau$ are conserved identically (curing the $10.2\text{–}91.7\%$ lepton-number loss of naive pointwise implicit BGK at $h/\tau \in [10, 10^4]$ flagged in Akaho et al. 2025, arXiv:2506.07017 Sec. III.A.3, and the catastrophic positivity blowup of explicit Euler).
- **Theorem 2 (Spectral Positivity, Pauli Blocking & Fermi–Dirac M1 Realizability):** $0 \le f_i(E,\mathbf{n}) \le 1$ is preserved pointwise for all $h>0$, which strictly enforces both the Pauli flux-factor bound $h \le 1 - \mathcal{J}$ and the exact Levermore–Larecki–Banach Fermi–Dirac M1 Eddington-factor realizability bounds (Mezzacappa 2026, arXiv:2604.24970 Eq. (17)).
- **Theorem 3 (Schur-Majorization H-Theorem & Discrete Lyapunov Convergence):** $\mathbf{f}^{(n+1)} \prec \mathbf{f}^{(n)}$ pointwise, ensuring monotonic increase of every Schur-concave entropy (including Fermi–Dirac entropy), and the global quadratic functional $\Phi[\mathbf{G}] = \frac{1}{2}\sum_i \int \frac{d\Omega}{4\pi} G_i^2$ obeys the exact discrete decay inequality $\Phi[\mathbf{G}^{(n+1)}] - \Phi[\mathbf{G}^{(n)}] \le -\frac{1}{2}\sum_{i<j}\beta_{ij}\int \frac{d\Omega}{4\pi}(1-P_{ij})(G^{ij})^2 \le 0$, with equality if and only if all three sectors $(e\mu, e\tau, \mu\tau)$ are simultaneously crossing-free.
- **Theorem 4 (Exact Energy-Decoupled Birkhoff Propagator Reduction):** Because $\mathcal{M}^{(k)}(\mathbf{n}; h_k)$ depends solely on the three energy-integrated arrays $G_i(\mathbf{n})$, adaptive substepping across any stiff timestep $\Delta t_{\rm hydro}$ accumulates a single $3\times 3$ doubly-stochastic transfer matrix $\mathcal{T}(\mathbf{n};\Delta t_{\rm hydro}) = \mathcal{M}^{(K)}\cdots\mathcal{M}^{(1)}$ applied once to all $2N_E$ energy/particle bins.
- **Theorem 5 ($S_3$/$SO(3)$ Equivariance & Exact 1-Step 4-Species Reduction):** Exact $S_3$ flavor-permutation equivariance, $SO(3)$ spatial rotational covariance ($\le 1.6\times 10^{-15}$), and exact reduction to the 4-species Box-BGK $1/3$-equipartition asymptotic state in a single stiff step when $f_\mu = f_\tau, \bar f_\mu = \bar f_\tau$.

**Quantitative Validation Against 10 Resolved 3-Flavor QKE Benchmarks (With Component Attribution):**
- **Suite A — Published 4-model 3-flavor periodic-box QKE suite (`2503.18145` Table I: `Ef-2f`, `Cross1-3f`, `Cross2-3f`, `Cross3-3f`):** `DS-3fBGK` reduces 4-model mean distribution error $L_1(f)$ by **$-21.0\%$** ($0.01740 \to 0.01375$, **$-84.0\%$** vs 4-species Box-BGK), mean lepton-number profile error $L_1(G)$ by **$-51.6\%$ ($2.07\times$ lower)** ($0.08525 \to 0.04122$, **$-87.5\%$** vs 4-species), and mean flavor-asymmetry-moment error by **$-39.4\%$** ($0.2467 \to 0.1496$), using $32\text{–}70$ adaptive substeps instead of $3000$ fixed explicit steps. Because overall rate rescaling cancels in the $t\to\infty$ asymptotic limit, controlled ablation (`power0.5 + sqrt(AB)/(2pi)` gives `0.01393 / 0.04100 / 0.1493` vs `box + sqrt(AB)/(2pi)` `0.01824 / 0.08601 / 0.2533`) confirms that the **continuous kernel accounts for essentially $100\%$ of the Suite A improvement**.
- **Suite B — 3-flavor periodic-box stress tests (`MuonAsym-3f`, `MultiCross-3f`, and finite-time collisional `Coll-3f` at $\Delta t_{\rm macro}=50\,\mu^{-1}$):** `DS-3fBGK` reduces $L_1(f)$ by $-47.3\%$ (`MuonAsym-3f`) and $-26.4\%$ (`MultiCross-3f`) over `Liu+2025 Box-3fBGK` (driven by the continuous multi-crossing kernel), and by $-24.7\%$ (`0.04556 -> 0.03429`) on collisional `Coll-3f` (where ablation shows both removing $1/(2\pi)$ [`0.04612 -> 0.03831`] and replacing the box kernel with `power0.5` [`0.04612 -> 0.03998`] contribute roughly equally to `Final L1(f)`).
- **Suite C — 3D non-axisymmetric momentum-space QKE (`NSM1`, `2409.04405` Tables II–III, and `NSM1-3f-Muon`):** On `NSM1`, `DS-3fBGK` lowers $\delta_N$ from $0.0166$ (`Box3D`) to **$0.0006$ ($27.7\times$ lower)** and $\delta_f$ from $0.0359$ to **$0.0100$ ($3.6\times$ lower)**; on `NSM1-3f-Muon`, $\delta_N$ drops from $0.0250$ (`Box3D`) / $0.0203$ (`Liu+2025`) to **$0.0043$ ($4.7\text{–}5.8\times$ lower)** and $\delta_f$ drops from $0.0738$ to **$0.0532$** (controlled ablation confirms this gain is driven by the 3D continuous $S^2$ kernel: `power0.5_3d + nm_2pi` already gives $\delta_N = 0.0044, \delta_f = 0.0534$).
- **Suite D2 — Global 1D open-boundary advective + collisional 3-flavor QKE (PMNS $H_{\rm vac}$ seeding) vs $16\times$ coarser space & time transport (with full kernel $\times$ rate $\times$ propagator ablation):** Relative to the box-kernel baseline with Liu et al.'s published rate $\sqrt{AB}/(2\pi)$ (**evaluated through our own capped-step propagator**, giving $\mathrm{Rel}L_1(n) = 0.08871$, $\mathrm{Rel}L_1(F) = 0.11804$, $L_1(f_{\rm ang}) = 0.02515$), `DS-3fBGK` achieves $\mathrm{Rel}L_1(n) = 0.05093$ (**$-42.6\%$**), $\mathrm{Rel}L_1(F) = 0.06355$ (**$-46.2\%$**), and $L_1(f_{\rm ang}) = 0.01512$ (**$-39.9\%$**). **Controlled ablation shows this Suite D2 reduction comes predominantly from the shorter relaxation time rather than from the new kernel or propagator:**
  - Keeping the box kernel and **only removing $1/(2\pi)$** from Liu et al. Eq. (6) ($\tau = 2\pi/\sqrt{AB} \to 1/\sqrt{AB}$) gives $\mathrm{Rel}L_1(n)/\mathrm{Rel}L_1(F) = 0.05731/0.06719$ (**$-35.4\%/-43.1\%$**, i.e., **83.1% of the $\mathrm{Rel}L_1(n)$ reduction and 93.3% of the $\mathrm{Rel}L_1(F)$ reduction**);
  - Keeping Liu et al.'s published rate $\sqrt{AB}/(2\pi)$ and switching only to the continuous `power0.5` kernel gives $0.08472/0.11495$ ($-4.5\%/-2.6\%$);
  - Adding the lobe-angle factor $(1 - \bar v_+ \bar v_-)$ gives $0.05398/0.06610$ with the box kernel, and switching to the continuous kernel at $\sigma_{\rm lobe}$ contributes an additional $-5.6\%/-3.9\%$ ($0.05398/0.06610 \to 0.05093/0.06355$);
  - Because Suite D2 is non-stiff ($\max \Delta t\cdot r \le 0.141$), replacing our capped-step propagator with explicit Euler or Liu et al. Sec. IV semi-implicit relaxation changes Suite D2 errors by $< 1.5\%$ (e.g., `box + sqrt(AB)/(2pi)` gives `0.08846/0.11763` with explicit Euler and `0.08879/0.11818` with Liu+2025 Sec. IV semi-implicit, versus `0.08871/0.11804` with `ds3f_capped`), whereas naive pointwise implicit Euler already introduces nonzero lepton-number drift ($\max|\Delta L| = 4.0\times 10^{-5}$).
- **Suite D1 — Illustrative 1D spherical fixed-background multi-energy transport sensitivity tests on hand-written analytic profiles (1.1 ms, frozen background, no hydrodynamics, no QKE/RHD reference solution):** Across two hand-written analytic radial profiles (`Profile A`: cooler compact mantle with $L_{\nu_\tau} > L_{\nu_e}, L_{\bar\nu_e}$; `Profile B`: hotter extended mantle with $L_{\nu_e}, L_{\bar\nu_e} > L_{\nu_\tau}$), with and without muonic opacity asymmetry, `DS-3fBGK` remains strictly realizable ($0 \le f \le 1$) and conserves all three flavor lepton numbers to $\max\text{ rel }|\Delta L_i| = 7.82\times 10^{-16}$. The tests illustrate closure sensitivity in multi-energy spherical transport—including large differences from angle-blind $\rho_c$ equipartition (`+263.4%` vs `+3.13%` on Profile A), a 4-species $\mu$-$\tau$ averaging cancellation (`0` active cells vs `26` in Profile A with muons), and a $2.36$ percentage-point sensitivity between discontinuous `3f_box` (`-23.02%`, also run through `ds3f_propagator`) and continuous `ds3f` (`-25.38%`) on Profile B (confirmed by ablation to stem from kernel shape rather than relaxation rate in this stiff $\Delta t_{\rm ffc} \gg \tau$ test). Because these profiles are hand-written analytic toy backgrounds with no coupled hydrodynamics and no QKE reference solution, they serve strictly as illustrative sensitivity and stability/conservation diagnostics rather than validated supernova predictions.

## Claim

**partial result**

This submission is a partial result (and improvement of the published record for 3-flavor FFC subgrid closures). Specifically:
- **What is established:** (1) A mathematically proved, unconditionally stable, strictly conserving, and Fermi–Dirac M1 realizability-preserving 6-species (3-flavor) subgrid closure (`DS-3fBGK`) suitable for stiff global radiation-hydrodynamics timesteps; (2) rigorous discrete proofs of all five algebraic/thermodynamic properties (Theorems 1–5) plus explicit relativistic boost and exact two-beam dispersion analysis of the comoving lobe-angle rate $\sigma_{\rm lobe}^{ij}$; (3) controlled quantitative validation (with explicit kernel/rate/propagator attribution) against 10 resolved 3-flavor QKE box and open-slab benchmarks encompassing periodic 1D+angle boxes, multi-crossings, $\mu$-$\tau$ asymmetry, collisions + decoherence, 3D non-axisymmetric momentum space, and a global 1D open-boundary advective + collisional slab at $16\times$ coarser space-time resolution; and (4) illustrative 1D spherical fixed-background multi-energy transport sensitivity and conservation tests on hand-written analytic profiles (1.1 ms, no hydrodynamics, no reference QKE/RHD solution).
- **What remains open (not claimed here):** All of Part II of PC-006706—namely, coupled core-collapse supernova radiation-hydrodynamics simulations (3D GR-RHD) evolving fluid velocities, turbulent convection, standing accretion shock instability (SASI), gain-region net heating, and multi-hundred-millisecond shock revival for specified stellar progenitors—as well as non-local coherent wave/gradient effects beyond local subgrid homogenization (Urquilla & Johns 2025, arXiv:2510.23917; Zaizen & Nagakura 2026, arXiv:2604.13617; Xiong & Wu 2026, arXiv:2608.07773).

## Which open part

Problem PC-006706 poses two coupled research-frontier tasks (Janka 2025, arXiv:2502.14836 Sec. 6; Mori et al. 2025, arXiv:2501.15256; Mezzacappa 2026, arXiv:2604.24970 Secs. 2–3, 5):

1. **Part I (Subgrid Quantum Kinetics Construction & Validation):** Construct a computationally practical 3-flavor FFC subgrid prescription for global CCSN radiation-hydrodynamics codes that reproduces coarse-grained flavor evolution from resolved 3-flavor QKE benchmarks—including angular transport, collisions, $\mu$-$\tau$ asymmetry, multi-crossings, and 3D momentum space—while obeying exact conservation laws and Fermi–Dirac realizability at stiff global timesteps.
2. **Part II (Gain-Region Heating & Shock-Revival Impact in Matched CCSN Simulations):** For specified progenitors, determine how including the validated subgrid prescription changes net neutrino energy deposition in the gain region and the evolution and revival of the stalled shock using otherwise matched CCSN simulations.

This work **addresses Part I**—closing four explicit open methodological gaps in the 2024–2026 subgrid literature: (a) stiffly conservative 3-flavor BGK time integration curing the lepton-number non-conservation of naive pointwise implicit BGK flagged in `2506.07017` Sec. III.A.3; (b) continuous, multi-crossing, $SO(3)$-covariant 3-flavor survival kernels eliminating the discontinuous box-kernel asymptotic error of `2503.18145`; (c) a comoving two-beam lobe-angle competition rate $\sigma_{\rm lobe}^{ij}$ capturing collimation suppression across deep-core to free-streaming angular distributions (and removing the $2\pi$ underprediction factor in `2503.18145` Eq. (6) that dominates finite-time transport error in Suite D2); and (d) exact discrete Lyapunov convergence and Fermi–Dirac M1 realizability per `2604.24970` Eq. (17). **Part II (matched progenitor CCSN radiation-hydrodynamics runs and shock revival) is not performed here**; Suite D1 provides only an illustrative 1.1 ms fixed-background analytic-profile sensitivity and conservation test confirming readiness for future coupling into 3D GR-RHD codes.

## Derivation

### 1. Graph-Laplacian Structure of 3-Flavor BGK Relaxation

Consider the six-species phase-space distributions $\mathbf{f}(E, \mathbf{n}) = (f_e, f_\mu, f_\tau)^T$ and $\bar{\mathbf{f}}(E, \mathbf{n}) = (\bar f_e, \bar f_\mu, \bar f_\tau)^T$ at energy $E$ and propagation unit vector $\mathbf{n} \in S^2$ (with $v = \cos\theta$ in axisymmetry and normalized solid-angle measure $d\tilde\Omega \equiv d\Omega/(4\pi)$). Define the energy-integrated flavor lepton-number angular distributions
$$G_i(\mathbf{n}) \equiv \sqrt{2}\,G_F \int_0^\infty \frac{E^2\,dE}{2\pi^2(\hbar c)^3}\,[f_i(E,\mathbf{n}) - \bar f_i(E,\mathbf{n})], \qquad G^{ij}(\mathbf{n}) \equiv G_i(\mathbf{n}) - G_j(\mathbf{n})$$
for $i, j \in \{e, \mu, \tau\}$ (matching Liu et al. 2025, arXiv:2503.18145 Eq. (4) up to normalization units $\mu = 1$).

In the pairwise 3-flavor BGK relaxation ODE (arXiv:2503.18145 Eqs. (3) and (7)),
$$\frac{d f_i}{dt} = -\sum_{j\neq i} \frac{f_i - f_i^{a,ij}}{\tau^{ij}}, \qquad f_i^{a,ij} = P_{ij}(\mathbf{n})\,f_i + [1 - P_{ij}(\mathbf{n})]\,f_j,$$
with identical survival probability $P_{ij}(\mathbf{n}) = P_{ji}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$ and timescale $\tau^{ij} = \tau^{ji} > 0$ for both neutrinos and antineutrinos. Substituting $f_i - f_i^{a,ij} = [1 - P_{ij}(\mathbf{n})](f_i - f_j)$ reveals that the 3-flavor BGK system is an exact **weighted graph-Laplacian flow** on the complete 3-vertex flavor graph $K_3$:
$$\frac{d\mathbf{f}(E,\mathbf{n})}{dt} = -\mathcal{L}(\mathbf{n}; \mathbf{G})\,\mathbf{f}(E,\mathbf{n}), \qquad \frac{d\bar{\mathbf{f}}(E,\mathbf{n})}{dt} = -\mathcal{L}(\mathbf{n}; \mathbf{G})\,\bar{\mathbf{f}}(E,\mathbf{n}),$$
where the $3\times 3$ matrix $\mathcal{L}(\mathbf{n}; \mathbf{G})$ has symmetric off-diagonal entries $\mathcal{L}_{ij} = -W_{ij}(\mathbf{n}) \le 0$ ($i\neq j$) and diagonal entries $\mathcal{L}_{ii} = \sum_{j\neq i} W_{ij}(\mathbf{n})$, with non-negative edge weights
$$W_{ij}(\mathbf{n}) \equiv \frac{1 - P_{ij}(\mathbf{n})}{\tau^{ij}} \ge 0.$$

Because $\mathcal{L}(\mathbf{n})$ is a symmetric graph Laplacian, its quadratic form is $\mathbf{u}^T \mathcal{L}\mathbf{u} = \sum_{i<j} W_{ij}(u_i - u_j)^2 \ge 0$, its nullspace contains $\mathbf{1} = (1,1,1)^T$, and its action is identical across all energies $E$ and between $\mathbf{f}$ and $\bar{\mathbf{f}}$.

### 2. Sharp Spectral-Cap Discrete Operator and Proofs of Theorems 1–5

Standard time discretizations fail at stiff global timesteps $h = \Delta t_{\rm hydro} \gg \tau^{ij}$:
- **Explicit Euler** $\mathbf{f}^{(n+1)} = (I_3 - h\mathcal{L})\mathbf{f}^{(n)}$ preserves conservation laws, but its eigenvalues $1 - h\lambda_k(\mathcal{L})$ become arbitrarily negative for $h > 1/\lambda_{\max}$, violently breaking $0 \le f_i \le 1$.
- **Naive pointwise implicit Euler** $\mathbf{f}^{(n+1)} = [I_3 + h\mathcal{L}(\mathbf{n})]^{-1}\mathbf{f}^{(n)}$ (Akaho et al. 2025, arXiv:2506.07017 Sec. III.A.3, Eq. (42)) preserves positivity and trace, **but breaks angle-integrated flavor lepton-number conservation** $L_i = \int d\tilde\Omega\,G_i(\mathbf{n})$. Indeed, $[I_3 + h\mathcal{L}(\mathbf{n})]^{-1}$ introduces angle-dependent rational weights in $1 - P_{ij}(\mathbf{n})$ that do not factor outside the angular integral $\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,G^{ij}(\mathbf{n}) = 0$, causing $10.2\text{–}91.7\%$ lepton-number loss at $h/\tau \in [10, 10^4]$ (and measurable drift $\sim 4\times 10^{-5}$ even at $h/\tau \approx 0.14$ in Suite D2).

To achieve **both** unconditional spectral stability and exact lepton-number conservation simultaneously for arbitrary $h > 0$, we replace $h/\tau^{ij}$ on each edge $(i, j)$ by an **angle-independent**, spectrally capped mixing weight $\beta_{ij}(h)$:
$$\mathcal{M}(\mathbf{n}; h) \equiv I_3 - \Delta(\mathbf{n}; h), \qquad \Delta_{ij}(\mathbf{n}; h) = -\beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})] \;\;(i\neq j), \qquad \Delta_{ii} = -\sum_{j\neq i}\Delta_{ij},$$
$$\beta_{ij}(h) \equiv \frac{2}{3}\!\left(1 - e^{-\frac{3}{2} h / \tau^{ij}}\right) \in \left[0, \frac{2}{3}\right].$$
As $h/\tau^{ij}\to 0$, $\beta_{ij}(h) = h/\tau^{ij} - \frac{3}{4}(h/\tau^{ij})^2 + \cdots$, recovering the exact continuous 3-flavor BGK ODE; as $h/\tau^{ij}\to\infty$, $\beta_{ij}(h) \to \frac{2}{3}$.

**Proof of Theorem 1 (Exact Unconditional Conservation):**
1. *Pointwise trace, energy, and momentum:* Because $\Delta(\mathbf{n}; h)$ is a symmetric graph Laplacian, $\mathbf{1}^T\Delta(\mathbf{n}; h) = \mathbf{0}^T$, hence $\mathbf{1}^T\mathbf{f}^{(n+1)}(E,\mathbf{n}) = \mathbf{1}^T\mathbf{f}^{(n)}(E,\mathbf{n})$ pointwise for every $(E,\mathbf{n})$ (and identically for $\bar{\mathbf{f}}$). Multiplying by $E^k \mathbf{n}^{\otimes m}$ and integrating over phase space gives exact conservation of total neutrino number, energy density, and momentum flux.
2. *Angle-integrated flavor lepton numbers $L_i = \int d\tilde\Omega\,G_i(\mathbf{n})$:* Subtracting the $\bar{\mathbf{f}}$ update from $\mathbf{f}$ and integrating over $E$ yields $\mathbf{G}^{(n+1)}(\mathbf{n}) = \mathcal{M}(\mathbf{n}; h)\mathbf{G}^{(n)}(\mathbf{n})$, so
   $$L_i^{(n+1)} - L_i^{(n)} = -\sum_{j\neq i} \beta_{ij}(h) \int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,G^{ij,(n)}(\mathbf{n}) = 0,$$
   because $\beta_{ij}(h)$ is **strictly independent of $\mathbf{n}$** and factors cleanly outside the integral, while every survival kernel satisfies the pairwise lepton-number identity $\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})] G^{ij}(\mathbf{n}) = 0$. $\square$

**Proof of Theorem 2 (Sharp Spectral Cap, Positivity, Pauli Blocking & Fermi–Dirac M1 Realizability):**
Since $P_{ij}(\mathbf{n}) \in [\tfrac{1}{2}, 1]$ and $\beta_{ij}(h) \in [0, \tfrac{2}{3}]$, every edge weight satisfies
$$0 \le c_{ij}(\mathbf{n}; h) \equiv \beta_{ij}(h)\,[1 - P_{ij}(\mathbf{n})] \le \frac{2}{3}\cdot\frac{1}{2} = \frac{1}{3}.$$
Hence:
1. *Doubly-stochastic symmetry:* Off-diagonal entries $\mathcal{M}_{ij} = c_{ij} \ge 0$, diagonal entries $\mathcal{M}_{ii} = 1 - \sum_{j\neq i} c_{ij} \ge 1 - \frac{2}{3} = \frac{1}{3} > 0$, $\mathcal{M} = \mathcal{M}^T$, and $\mathcal{M}\mathbf{1} = \mathbf{1}$. Thus $\mathcal{M}(\mathbf{n}; h)$ lies in the Birkhoff polytope $\mathcal{B}_3$ of symmetric $3\times 3$ doubly-stochastic matrices.
2. *Sharp PSD spectrum $\mathrm{spec}(\mathcal{M}) \subset [0, 1]$:* For any $\mathbf{u}\in\mathbb{R}^3$,
   $$\mathbf{u}^T \Delta(\mathbf{n}; h)\mathbf{u} = \sum_{i<j} c_{ij}(u_i - u_j)^2 \le \frac{1}{3}\sum_{i<j}(u_i - u_j)^2 = \frac{1}{3}\mathbf{u}^T L_{K_3}\mathbf{u},$$
   where $L_{K_3} = 3 I_3 - \mathbf{1}\mathbf{1}^T$ has eigenvalues $\{0, 3, 3\}$. Thus $0 \preceq \Delta(\mathbf{n}; h) \preceq I_3$, giving $\mathrm{spec}(\mathcal{M}) \subset [0, 1]$ with zero oscillatory overshoot. The cap $\beta_{\max} = \frac{2}{3}$ is **sharp**: if $\beta > \frac{2}{3}$ on all three edges with $P_{ij} = \frac{1}{2}$, the nontrivial eigenvalue $1 - \frac{3}{2}\beta < 0$ violates PSD stability and overshoots.
3. *Pointwise Pauli blocking & exact Fermi–Dirac M1 realizability (Mezzacappa 2026, arXiv:2604.24970 Eq. (17)):* Because $\mathcal{M}(\mathbf{n}; h)$ is row-stochastic, $0 \le f_i^{(n)}(E,\mathbf{n}) \le 1$ implies $0 \le f_i^{(n+1)}(E,\mathbf{n}) \le 1$ pointwise. Let $\mathcal{J} = \int d\tilde\Omega\,f$, $\vec{\mathcal{H}} = \int d\tilde\Omega\,\mathbf{n} f = h\mathcal{J}\hat h$, and $\mathcal{K}_{\hat h\hat h} = \int d\tilde\Omega\,(\mathbf{n}\cdot\hat h)^2 f = \chi\mathcal{J}$ for any updated species $f \in [0, 1]$ with $0 < \mathcal{J} < 1$. Defining $\mu \equiv \mathbf{n}\cdot\hat h \in [-1, 1]$ and $g \equiv 1 - f \in [0, 1]$:
   - Applying Cauchy–Schwarz to $f\ge 0$ gives $\mathcal{K}_{\hat h\hat h}\mathcal{J} \ge \mathcal{H}^2 \implies \chi \ge h^2$, and $\mu^2 \le 1 \implies \chi \le 1$.
   - Since $(1 - \mu^2)(1 - f) \ge 0$, $\int d\tilde\Omega\,(1-\mu^2)(1-f) = \frac{2}{3} - (1 - \chi)\mathcal{J} \ge 0 \implies \chi \ge 1 - \frac{2}{3\mathcal{J}}$.
   - Applying Cauchy–Schwarz to $g = 1 - f \ge 0$ (zeroth moment $1-\mathcal{J}$, first moment $-\mathcal{H} = -h\mathcal{J}$) gives
     $$\frac{1}{3} - \chi\mathcal{J} = \int d\tilde\Omega\,\mu^2(1-f) \ge \frac{(h\mathcal{J})^2}{1 - \mathcal{J}} \implies \chi \le \frac{1}{3\mathcal{J}} - \frac{\mathcal{J}}{1-\mathcal{J}}h^2.$$
   - Maximizing $\int d\tilde\Omega\,\mu f$ subject to $0 \le f \le 1$ and $\int d\tilde\Omega\,f = \mathcal{J}$ places $f=1$ on $[1-2\mathcal{J}, 1]$, giving $\mathcal{H} \le \mathcal{J}(1-\mathcal{J}) \implies h \le 1 - \mathcal{J}$.
   Combining these yields the exact Levermore–Larecki–Banach bounds (arXiv:2604.24970 Eq. (17)):
   $$\chi_{\min} = \max\!\left(1 - \frac{2}{3\mathcal{J}},\, h^2\right) \le \chi \le \min\!\left(1,\, \frac{1}{3\mathcal{J}} - \frac{\mathcal{J}}{1-\mathcal{J}} h^2\right) = \chi_{\max}. \qquad \square$$

**Proof of Theorem 3 (Schur-Majorization H-Theorem & Discrete Lyapunov Convergence):**
1. *Pointwise H-theorem:* By the Hardy–Littlewood–Pólya theorem, multiplication by a doubly-stochastic matrix $\mathcal{M}(\mathbf{n}; h) \in \mathcal{B}_3$ implies majorization $\mathbf{f}^{(n+1)}(E,\mathbf{n}) \prec \mathbf{f}^{(n)}(E,\mathbf{n})$ pointwise. Hence for every strictly concave function $\phi$, $\sum_{i=1}^3 \phi(f_i^{(n+1)}) \ge \sum_{i=1}^3 \phi(f_i^{(n)})$. Taking $\phi(x) = -[x\ln x + (1-x)\ln(1-x)]$ proves monotonic pointwise growth of total Fermi–Dirac neutrino entropy $S_{\rm FD}(E,\mathbf{n})$ (and identically for Boltzmann and Rényi entropies).
2. *Discrete Lyapunov convergence (replacing the heuristic Appendix A argument of arXiv:2503.18145):* Define $\Phi[\mathbf{G}] \equiv \frac{1}{2}\sum_{i=1}^3 \int d\tilde\Omega\,G_i(\mathbf{n})^2$. Using $\mathcal{M} = I_3 - \Delta = \mathcal{M}^T$ and $0 \preceq \Delta \preceq I_3$ (so $2 I_3 - \Delta \succeq I_3$),
   $$\Phi[\mathbf{G}^{(n+1)}] - \Phi[\mathbf{G}^{(n)}] = \frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T(\mathcal{M}^2 - I_3)\mathbf{G} = -\frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T \Delta(2 I_3 - \Delta)\mathbf{G} \le -\frac{1}{2}\int d\tilde\Omega\,\mathbf{G}^T\Delta\,\mathbf{G}$$
   $$= -\frac{1}{2}\sum_{i<j}\beta_{ij}(h)\int d\tilde\Omega\,[1 - P_{ij}(\mathbf{n})]\,\big(G^{ij,(n)}(\mathbf{n})\big)^2 \le 0.$$
   Because $\Phi[\mathbf{G}] \ge 0$ is bounded below and every crossing sector has $\beta_{ij}(h) > 0$ and $1 - P_{ij} = \frac{1}{2} > 0$ on its minor lobe $\Omega_<^{ij}$ where $G^{ij} \neq 0$, equality holds if and only if $\min(A_{ij}, B_{ij}) = 0$ simultaneously for all three pairs $(e\mu, e\tau, \mu\tau)$. Thus every discrete trajectory converges monotonically to the crossing-free invariant manifold. $\square$

**Proof of Theorem 4 (Exact Energy-Decoupled Birkhoff Propagator Reduction):**
Since $\Delta(\mathbf{n}; h)$ depends only on $\mathbf{G}(\mathbf{n})$, substepping $\mathbf{G}^{(k+1)} = \mathcal{M}^{(k)}\mathbf{G}^{(k)}$ over $K$ adaptive substeps spanning $\Delta t_{\rm hydro} = \sum_{k=1}^K h_k$ yields the composite transfer matrix $\mathcal{T}(\mathbf{n}; \Delta t_{\rm hydro}) = \mathcal{M}^{(K)}(\mathbf{n}; h_K)\cdots\mathcal{M}^{(1)}(\mathbf{n}; h_1)$. Because the Birkhoff polytope $\mathcal{B}_3$ is closed under matrix multiplication, $\mathcal{T}(\mathbf{n}; \Delta t_{\rm hydro})$ is doubly stochastic (hence preserves exact trace, positivity/Pauli blocking, Fermi–Dirac realizability, and Schur majorization), satisfies $\mathbf{G}(t_0+\Delta t_{\rm hydro}) = \mathcal{T}\mathbf{G}(t_0)$ (hence exact $L_e, L_\mu, L_\tau$ conservation), and applies identically to all $2N_E$ energy/particle bins in a single $3\times 3$ matrix-vector multiply per angle. $\square$

**Proof of Theorem 5 ($S_3$/$SO(3)$ Equivariance & Exact 1-Step 4-Species Stiff Limit):**
1. *Symmetry:* Every ingredient ($A_{ij}, B_{ij}, P_{ij}, \sigma_{\rm lobe}^{ij}$) depends solely on unordered flavor pairs $\{i, j\}$ and inner products $\mathbf{n}\cdot\mathbf{u}$, making $\mathcal{T}$ manifestly equivariant under $S_3$ flavor permutations and $SO(3)$ spatial rotations.
2. *Exact 1-step 4-species reduction:* When $f_\mu = f_\tau$ and $\bar f_\mu = \bar f_\tau$, $G^{\mu\tau}\equiv 0 \implies c_{\mu\tau} = 0$, while $P_{e\mu} = P_{e\tau} \equiv P_{ex}^{2f}$ and $\beta_{e\mu} = \beta_{e\tau} \equiv \beta$. Then $\mathcal{M}$ maps $f_\mu, f_\tau$ identically ($f_\mu^{(1)} = f_\tau^{(1)}$) and gives
   $$f_e^{(1)} = \big[1 - 2\beta(1 - P_{ex}^{2f})\big]\,f_e + 2\beta(1 - P_{ex}^{2f})\,f_x.$$
   In the stiff limit $h/\tau \to \infty$, $\beta \to \frac{2}{3}$, yielding $P_{ee}^{3f} = 1 - \frac{4}{3}(1 - P_{ex}^{2f})$, which equals $\frac{1}{3}$ on $\Omega_<$ and $1 - \frac{2 I_<}{3 I_>}$ on $\Omega_>$ for the box kernel—matching the exact 4-species asymptotic state (arXiv:2506.07017 Eqs. (17)–(25)) in a **single step**. $\square$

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

All theorems, the relativistic Lorentz-boost & two-beam dispersion check, the 14-regime linear stability comparison (including Liu et al.'s published $\sqrt{AB}/(2\pi)$ rate), all 10 resolved 3-flavor QKE benchmarks (Suites A, B, C, and D2 with full kernel $\times$ rate $\times$ propagator ablation), and all 22 illustrative spherical analytic-profile sensitivity runs (Suite D1) are reproduced from scratch by the self-contained deterministic script `/workspace/submission/PC-006706/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no `numba`; no network calls).

Command executed from `/workspace`:
```bash
python3 /workspace/submission/PC-006706/verify.py
```

Actual verbatim output (exit code `0`, wall-clock runtime `87.5 s`):
```text
==========================================================================================
PC-006706 VERIFICATION SUITE: DS-3fBGK 3-FLAVOR SUBGRID CLOSURE & QKE BENCHMARKS
==========================================================================================

[PART 1] EXACT MATHEMATICAL THEOREMS (1-5), REALIZABILITY, STIFFNESS & LORENTZ CHECK
  0. Exact 3x3 Hermitian commutator error:              9.930e-16 (< 1e-14)
  1. Thm 1 (Conservation, h/tau in [1e-2, 1e4]):        dTr=2.22e-16, dL=1.73e-18, dE=1.38e-14
  2. Thm 2 (Spectral cap spec(M) in [0, 1]):            [0.000000, 1.000000]
  3. Thm 3 (Discrete Lyapunov bound excess):            -2.636e-17 (must be <= 1e-14)
  4. Thm 4 (Energy-decoupling Birkhoff T vs full bin):  1.110e-16 (< 1e-13)
  5. Thm 5 (S_3 perm / SO(3) rot / 1-step 4sp limit):   S3=8.33e-17, SO3=1.55e-15, 4sp_1step=4.44e-16
  6. Fermi-Dirac M1 Realizability (2604.24970 Eq. 17):  ALL 6 sp PASS (min margin=0.0951), min dS_FD=+3.175e-03
  7. Stiff Single Macro-Step Comparison (Cross2-3f, dt/tau = 1 .. 10^4):
       dt/tau | ExplEuler min(f) | NaiveImpl rel dL | DS-3fBGK min(f) | DS-3fBGK max|dL|
            1 |       +2.625e-05 |            0.34% |       +0.000024 |         1.40e-17
           10 |       +2.625e-04 |           10.16% |       +0.000031 |         4.16e-17
          100 |       -1.218e+01 |           49.97% |       +0.000031 |         1.39e-17
        10000 |       -1.692e+03 |           91.70% |       +0.000031 |         1.39e-17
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
  All 10 resolved 3-flavor QKE simulations finished in 56.1s wall-clock!

[PART 3] SUITE A: ALL 4 PUBLISHED LIU+2025 (2503.18145) 3-FLAVOR QKE BENCHMARKS
  Model      | Method                   | Steps | L1(f)    | L1(G)    | delta_N  | FAM_rel 
  Ef-2f      | 4sp-BoxBGK (2506.07017)  |     1 |  0.00304 |  0.08612 |  0.00015 |   0.3199
  Ef-2f      | Liu2025 Box-3fBGK        |  3000 |  0.00304 |  0.08612 |  0.00015 |   0.3198
  Ef-2f      | DS-3fBGK (Ours)          |    32 |  0.00077 |  0.01778 |  0.00002 |   0.0178
  Cross1-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.22635 |  0.58831 |  0.02114 |   0.6775
  Cross1-3f  | Liu2025 Box-3fBGK        |  3000 |  0.00438 |  0.03928 |  0.00068 |   0.0685
  Cross1-3f  | DS-3fBGK (Ours)          |    61 |  0.00460 |  0.04116 |  0.00077 |   0.0728
  Cross2-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.09048 |  0.49413 |  0.01277 |   0.5472
  Cross2-3f  | Liu2025 Box-3fBGK        |  3000 |  0.02858 |  0.06505 |  0.00374 |   0.0678
  Cross2-3f  | DS-3fBGK (Ours)          |    52 |  0.01977 |  0.02748 |  0.00391 |   0.0134
  Cross3-3f  | 4sp-BoxBGK (2506.07017)  |     1 |  0.02329 |  0.15413 |  0.00418 |   0.5088
  Cross3-3f  | Liu2025 Box-3fBGK        |  3000 |  0.03361 |  0.15055 |  0.00352 |   0.5308
  Cross3-3f  | DS-3fBGK (Ours)          |    70 |  0.02984 |  0.07847 |  0.00361 |   0.4944
  MEAN (4)   | 4sp-BoxBGK (2506.07017)  |     1 |  0.08579 |  0.33067 |       -- |   0.5134
  MEAN (4)   | Liu2025 Box-3fBGK        |  3000 |  0.01740 |  0.08525 |       -- |   0.2467
  MEAN (4)   | DS-3fBGK (Ours)          | 32-70 |  0.01375 |  0.04122 |       -- |   0.1496
  DS-3fBGK Reduction vs Liu+2025: L1(f) -21.0%, L1(G) -51.6% (2.07x lower), FAM -39.4%
  Suite A Ablation (capped prop, 4-model mean): box+nm_2pi = 0.01824/0.08601/0.2533, power0.5+nm_2pi = 0.01393/0.04100/0.1493 -> continuous kernel accounts for ~100% of asymptotic gain

[PART 4] SUITE B: NEW 3-FLAVOR QKE STRESS TESTS (MUON ASYMMETRY, MULTI-CROSSING, COLLISIONS)
  [MuonAsym-3f]
    4sp-BoxBGK            : L1(f)=0.16379 | L1(G)=0.38619 | delta_N=0.01504 | delta_F=0.01033
    Liu2025 Box-3fBGK     : L1(f)=0.07119 | L1(G)=0.10653 | delta_N=0.00774 | delta_F=0.00078
    DS-3fBGK (Ours)       : L1(f)=0.03749 | L1(G)=0.09493 | delta_N=0.00220 | delta_F=0.00349
  [MultiCross-3f]
    4sp-BoxBGK            : L1(f)=0.02123 | L1(G)=0.25282 | delta_N=0.00422 | delta_F=0.00069
    Liu2025 Box-3fBGK     : L1(f)=0.02067 | L1(G)=0.21917 | delta_N=0.00209 | delta_F=0.00056
    DS-3fBGK (Ours)       : L1(f)=0.01522 | L1(G)=0.17865 | delta_N=0.00113 | delta_F=0.00045
  [Coll-3f] (Asymmetric EA collisions + decoherence, macro-step dt_macro=50 mu^-1, 0 spatial cells)
    NoOsc (coll only)                 : Final L1(f)=0.26551 | Final dF=0.04882 | Traj RMSE(N)=0.00693
    4sp-BoxBGK + coll                 : Final L1(f)=0.08801 | Final dF=0.01342 | Traj RMSE(N)=0.00863
    Liu2025 Box-3fBGK (expl) + coll   : Final L1(f)=0.04556 | Final dF=0.00363 | Traj RMSE(N)=0.00308
    Abl: box + nm_2pi (capped)        : Final L1(f)=0.04612 | Final dF=0.00371 | Traj RMSE(N)=0.00315
    Abl: box + sqrt(AB) (capped)      : Final L1(f)=0.03831 | Final dF=0.00278 | Traj RMSE(N)=0.00346
    Abl: power0.5 + nm_2pi (capped)   : Final L1(f)=0.03998 | Final dF=0.00609 | Traj RMSE(N)=0.00263
    DS-3fBGK (power0.5+lobe) + coll   : Final L1(f)=0.03429 | Final dF=0.00306 | Traj RMSE(N)=0.00275

[PART 5] SUITE C: 3D NON-AXISYMMETRIC NSM1 (2409.04405 TABLES II-III) & NSM1-3f-MUON
  [NSM1]
    No conversion               : delta_N=0.0808 | 10*dFvec=0.1452 | delta_f=0.2647
    4sp Box3D (Richers+2024)    : delta_N=0.0166 | 10*dFvec=0.0013 | delta_f=0.0359
    DS-3fBGK (3D Continuous)    : delta_N=0.0006 | 10*dFvec=0.0010 | delta_f=0.0100
  [NSM1-3f-Muon]
    No conversion               : delta_N=0.0844 | 10*dFvec=0.1470 | delta_f=0.2762
    4sp Box3D (Richers+2024)    : delta_N=0.0250 | 10*dFvec=0.0093 | delta_f=0.0793
    Liu2025 Box-3fBGK           : delta_N=0.0203 | 10*dFvec=0.0029 | delta_f=0.0738
    Abl: power0.5_3d + nm_2pi   : delta_N=0.0044 | 10*dFvec=0.0053 | delta_f=0.0534
    DS-3fBGK (3D Continuous)    : delta_N=0.0043 | 10*dFvec=0.0054 | delta_f=0.0532

[PART 6] SUITE D2: GLOBAL 1D OPEN-BOUNDARY ADVECTIVE+COLLISIONAL 3f-QKE vs 16x COARSER TRANSPORT
  Resolved 3f-QKE (Nz=240, dt=0.450, PMNS H_vac) time: 25.7s

  (a) Full Kernel x Rate Ablation Matrix (all 3-flavor entries run via capped-step propagator ds3f_propagator):
  Model / Ablation Variant                 | Time[s] | RelL1(n)  | RelL1(F)  | L1(f_ang) | max(dt*r) | max|dL|  
  NoOsc (classical)                        |   0.016 |   0.12305 |   0.17011 |   0.03253 |        -- |        --
  4sp-BoxBGK (2506.07017, semi-impl)       |   0.066 |   0.12138 |   0.16796 |   0.03212 |     0.007 |  3.29e-04
  Liu2025 rate: box + sqrt(AB)/(2pi)       |   0.164 |   0.08871 |   0.11804 |   0.02515 |     0.020 |  3.12e-17
  Kernel only:  power0.5 + sqrt(AB)/(2pi)  |   0.310 |   0.08472 |   0.11495 |   0.02460 |     0.020 |  3.99e-17
  Rate only:    box + sqrt(AB)             |   0.178 |   0.05731 |   0.06719 |   0.01644 |     0.103 |  3.47e-17
  Rate+lobe:    box + sigma_lobe           |   0.188 |   0.05398 |   0.06610 |   0.01568 |     0.140 |  3.73e-17
  Kern+rate:    power0.5 + sqrt(AB)        |   0.323 |   0.05263 |   0.06366 |   0.01559 |     0.103 |  4.16e-17
  DS-3fBGK:     power0.5 + sigma_lobe      |   0.350 |   0.05093 |   0.06355 |   0.01512 |     0.141 |  3.64e-17
  Total reduction (DS-3fBGK vs box+sqrt(AB)/(2pi)): RelL1(n) -42.6%, RelL1(F) -46.2%, L1(f_ang) -39.9%
  Attribution:
    - Removing 1/(2pi) alone (box+sqrt(AB)):        RelL1(n) -35.4% (83.1% of total gain), RelL1(F) -43.1% (93.3% of total gain)
    - Continuous kernel alone (power0.5+pub rate):  RelL1(n) -4.5%, RelL1(F) -2.6%
    - Continuous kernel at sigma_lobe (box->p0.5):  RelL1(n) -5.6%, RelL1(F) -3.9%

  (b) Propagator-Control Comparison in Suite D2 (non-stiff regime: max(dt*r) <= 0.141):
  Kernel + Rate          | Propagator       | RelL1(n)  | RelL1(F)  | L1(f_ang) | max|dL|  
  box + sqrt(AB)/(2pi)   | ds3f_capped      |   0.08871 |   0.11804 |   0.02515 |  3.12e-17
  box + sqrt(AB)/(2pi)   | expl_euler       |   0.08846 |   0.11763 |   0.02510 |  2.78e-17
  box + sqrt(AB)/(2pi)   | liu25_sec4_semi  |   0.08879 |   0.11818 |   0.02517 |  3.30e-17
  box + sqrt(AB)/(2pi)   | naive_impl_1st   |   0.08872 |   0.11813 |   0.02516 |  1.35e-06
  box + sqrt(AB)         | ds3f_capped      |   0.05731 |   0.06719 |   0.01644 |  3.47e-17
  box + sqrt(AB)         | expl_euler       |   0.05651 |   0.06726 |   0.01621 |  3.47e-17
  box + sqrt(AB)         | liu25_sec4_semi  |   0.05754 |   0.06725 |   0.01650 |  3.12e-17
  box + sqrt(AB)         | naive_impl_1st   |   0.05708 |   0.06717 |   0.01639 |  2.60e-05
  power0.5 + sigma_lobe  | ds3f_capped      |   0.05093 |   0.06355 |   0.01512 |  3.64e-17
  power0.5 + sigma_lobe  | expl_euler       |   0.05149 |   0.06447 |   0.01528 |  4.16e-17
  power0.5 + sigma_lobe  | liu25_sec4_semi  |   0.05122 |   0.06370 |   0.01515 |  3.12e-17
  power0.5 + sigma_lobe  | naive_impl_1st   |   0.05071 |   0.06344 |   0.01508 |  4.01e-05

[PART 7] SUITE D1: ILLUSTRATIVE 1D SPHERICAL FIXED-BACKGROUND TRANSPORT ON HAND-WRITTEN ANALYTIC PROFILES
  NOTE: 1.1 ms evolution on frozen hand-written analytic profiles (no coupled hydrodynamics,
        no progenitor calibration, no resolved QKE reference solution). Closure-sensitivity &
        stability/conservation diagnostic only; 3f_box is also run via ds3f_propagator.
  All 22 spherical multi-energy transport runs finished in 10.0s

  --- PROFILE_A_COOL_MANTLE (with_muons=True) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  19.3  26.9  24.5 | 10.95 14.10 14.19  15.64 |     0
  3sp_equip  |    4.0959 | +263.35% |    40.8 |   2.657 | 0.4743 |  16.8  19.8  19.8  19.8  19.8 | 11.70 14.77 14.77  14.77 |     0
  4sp_box    |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  19.3  26.9  24.5 | 10.95 14.10 14.19  15.64 |     0
  3f_box     |    1.1625 |   +3.13% |    40.8 |   0.754 | 0.4951 |  12.4  13.7  19.3  26.9  24.4 | 11.01 14.15 14.19  15.59 |    26
  ds3f       |    1.1626 |   +3.13% |    40.8 |   0.754 | 0.4951 |  12.4  13.7  19.3  26.9  24.4 | 11.01 14.15 14.19  15.59 |    26

  --- PROFILE_A_COOL_MANTLE (with_muons=False) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    1.1273 |   +0.00% |    40.8 |   0.731 | 0.4938 |  12.3  13.6  24.5  25.1  24.5 | 10.95 14.10 15.64  15.64 |     0
  3sp_equip  |    4.6223 | +310.05% |    40.8 |   2.998 | 0.4684 |  17.0  20.3  20.3  20.3  20.3 | 11.80 14.98 14.98  14.98 |     0
  4sp_box    |    1.1813 |   +4.80% |    40.8 |   0.766 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.04 14.17 15.61  15.61 |    25
  3f_box     |    1.1776 |   +4.47% |    40.8 |   0.764 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.03 14.17 15.61  15.61 |    25
  ds3f       |    1.1777 |   +4.48% |    40.8 |   0.764 | 0.4957 |  12.4  13.8  24.4  25.0  24.4 | 11.03 14.17 15.61  15.61 |    25

  --- PROFILE_B_HOT_MANTLE (with_muons=True) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    5.1152 |   +0.00% |    58.8 |   0.728 | 0.4858 |  18.6  19.0  12.2  17.3  15.9 | 11.90 17.41 12.90  14.38 |     0
  3sp_equip  |    3.9947 |  -21.90% |    58.8 |   0.569 | 0.5161 |  18.7  17.3  17.3  17.3  17.3 | 11.24 15.41 15.41  15.41 |     0
  4sp_box    |    3.7906 |  -25.90% |    58.8 |   0.540 | 0.5156 |  16.4  14.9  16.1  19.8  16.1 | 11.72 16.89 13.78  13.78 |     6
  3f_box     |    3.9375 |  -23.02% |    58.8 |   0.560 | 0.5125 |  16.6  15.4  13.6  19.0  18.0 | 11.76 16.85 13.23  14.06 |     7
  ds3f       |    3.8170 |  -25.38% |    58.8 |   0.543 | 0.5156 |  16.4  15.0  13.7  19.1  18.1 | 11.74 16.74 13.25  13.99 |     8

  --- PROFILE_B_HOT_MANTLE (with_muons=False) ---
  Model      | Qdot[B/s] | dQdot%   | r_g[km] | t_a/t_h | Ye_eq  | L_e   L_eb  L_mu  L_mb  L_tau | <Ee>  <Eeb> <Emu> <Etau> | Cells
  noosc      |    5.1152 |   +0.00% |    58.8 |   0.728 | 0.4858 |  18.6  19.0  15.9  16.2  15.9 | 11.90 17.41 14.38  14.38 |     0
  3sp_equip  |    4.2429 |  -17.05% |    58.8 |   0.604 | 0.5100 |  18.8  17.6  17.6  17.6  17.6 | 11.28 15.57 15.57  15.57 |     0
  4sp_box    |    3.8405 |  -24.92% |    58.8 |   0.547 | 0.5175 |  16.4  14.9  17.7  19.3  17.7 | 11.77 16.75 14.16  14.16 |     7
  3f_box     |    3.8411 |  -24.91% |    58.8 |   0.547 | 0.5174 |  16.4  14.9  17.7  19.3  17.7 | 11.77 16.75 14.16  14.16 |    37
  ds3f       |    3.7198 |  -27.28% |    58.8 |   0.529 | 0.5210 |  16.1  14.4  17.8  19.5  17.8 | 11.75 16.62 14.09  14.09 |    14

  Profile B (with_muons=True) kernel-vs-rate sensitivity check (stiff regime dt_ffc >> tau):
    box + sqrt(AB)/(2pi)        : Qdot=3.9375 B/s (-23.02%), Ye_eq=0.5125
    box + sigma_lobe            : Qdot=3.9362 B/s (-23.05%), Ye_eq=0.5125
    power0.5 + sqrt(AB)/(2pi)   : Qdot=3.8177 B/s (-25.37%), Ye_eq=0.5156
    power0.5 + sigma_lobe       : Qdot=3.8170 B/s (-25.38%), Ye_eq=0.5156
  Suite D1 stability/conservation check (3f_box & ds3f): all f in [0, 1], max rel |dL_i| across FFC steps = 7.82e-16

==========================================================================================
ALL PC-006706 VERIFICATION CHECKS PASSED! Total wall-clock time: 87.5s
==========================================================================================
```

## Sources

Every source listed below was directly downloaded and inspected in its LaTeX source (or arXiv metadata/abstract for the 2025–2026 caveat citations in item 13):

1. H.-T. Janka (2025), *Long-Term Multidimensional Models of Core-Collapse Supernovae: Progress and Challenges*, *Annu. Rev. Nucl. Part. Sci.* **75**, 425 ([arXiv:2502.14836](https://arxiv.org/abs/2502.14836)) — Problem statement, Neutrino-Flavor Conversion textbox, & Sec. 6 Future Issues.
2. K. Mori, T. Takiwaki, K. Kotake, and S. Horiuchi (2025), *Three-dimensional core-collapse supernova models with phenomenological treatment of neutrino flavor conversions*, *PASJ* ([arXiv:2501.15256](https://arxiv.org/abs/2501.15256)) — 3D IDSA CCSN simulations with parametric $\rho_c$ 3-species equipartition.
3. A. Mezzacappa (2026), *Core Collapse Supernova Modeling: The Next Ten Years*, *Class. Quantum Grav.* ([arXiv:2604.24970](https://arxiv.org/abs/2604.24970)) — Sec. 2.3 Eq. (17) (`eq:eddingtonFactorBounds`, Fermi–Dirac M1 realizability), Sec. 2.4 conservation, Sec. 3.1 Eq. (19) (`eq:eom_ch2`, covariant QKE with $\epsilon = p^\alpha u_\alpha$), and Sec. 5 open FFC subgrid problem.
4. J. Liu, H. Nagakura, M. Zaizen, L. Johns, and S. Yamada (2025), *Asymptotic states of fast neutrino-flavor conversions in the three-flavor framework*, *Phys. Rev. D* ([arXiv:2503.18145](https://arxiv.org/abs/2503.18145)) — Eqs. (3)–(11) (especially Eq. (6) $\tau^{ij} = 2\pi/\sqrt{AB}$ and box survival Eqs. (8)–(9)), Table I (`Ef-2f`, `Cross1-3f`, `Cross2-3f`, `Cross3-3f`), Sec. IV subgrid implementation, and Appendix A.
5. R. Akaho, H. Nagakura, and S. Yamada (2025), *Boltzmann-radiation-hydrodynamics simulations of core-collapse supernovae with fast neutrino flavor conversions*, *Phys. Rev. D* **112**, 043015 ([arXiv:2506.07017](https://arxiv.org/abs/2506.07017)) — Eqs. (16)–(26) (`4spBGK`), Sec. III.A.3 Eq. (42) (implicit BGK lepton-number non-conservation), and Sec. II.C.
6. R. Akaho, H. Nagakura, W. Iwakami et al. (2026), *Bifurcated impact of neutrino fast flavor conversion on core-collapse supernovae informed by multi-angle neutrino radiation hydrodynamics* ([arXiv:2601.08269](https://arxiv.org/abs/2601.08269)) — 2D GR Boltzmann-RHD with 4-species Box-BGK ($9\text{–}20\,M_\odot$ accretion-rate bifurcation).
7. S. Richers, J. Froustey, S. Ghosh, F. Foucart, and J. Gomez (2024), *Asymptotic-state prediction for fast flavor transformation in neutron star mergers* ([arXiv:2409.04405](https://arxiv.org/abs/2409.04405)) — `Box3D` Eq. (22), moment error metrics Eqs. (23)–(25), and 3D non-axisymmetric `NSM1` benchmark Tables II–III.
8. M. George, Z. Xiong, M.-R. Wu, and C.-Y. Lin (2024), *Evolution and the quasistationary state of collective fast neutrino flavor conversion in three dimensions without axisymmetry* ([arXiv:2409.08833](https://arxiv.org/abs/2409.08833)) — 2-flavor 3D `power-1/2-a` survival kernel Eqs. (28)–(29).
9. Z. Xiong, M.-R. Wu, S. Abbar, S. Bhattacharyya, M. George, and C.-Y. Lin (2023), *Evaluating approximate asymptotic distributions for fast neutrino flavor conversions in a periodic 1D box* ([arXiv:2307.11129](https://arxiv.org/abs/2307.11129)) — 2-flavor Power-1/2 survival probability ansatz.
10. Z. Xiong, M.-R. Wu, M. George, and C.-Y. Lin (2025), *Robust integration of fast flavor conversions in classical neutrino transport*, *Phys. Rev. Lett.* ([arXiv:2403.17269](https://arxiv.org/abs/2403.17269)) — 2-flavor Power-1/2 Eq. (2) and global 1D open-boundary QKE benchmark methodology.
11. Z. Xiong, M.-R. Wu, M. George, C.-Y. Lin, N. K. Largani, T. Fischer, and G. Martínez-Pinedo (2024), *Fast neutrino flavor conversions in a supernova: emergence, evolution, and effects* ([arXiv:2402.19252](https://arxiv.org/abs/2402.19252)) — 3-flavor spherical QKE with collisions.
12. S. Shalgar and I. Tamborra (2025), *Three flavor revolution in fast pairwise neutrino conversion* ([arXiv:2503.03835](https://arxiv.org/abs/2503.03835)) — 3-flavor QKE with weak magnetism.
13. E. Urquilla and L. Johns (2025) ([arXiv:2510.23917](https://arxiv.org/abs/2510.23917)); M. Zaizen and H. Nagakura (2026) ([arXiv:2604.13617](https://arxiv.org/abs/2604.13617)); S. Takahashi, H. Nagakura, M. Zaizen, C. Kato, and J. Liu (2026) ([arXiv:2605.10435](https://arxiv.org/abs/2605.10435)); Z. Xiong and M.-R. Wu (2026) ([arXiv:2608.07773](https://arxiv.org/abs/2608.07773)) — Caveats of local homogenization, matter gradients, FFI+CFI collisional competition, and time-dependent crossings.

## Comparison with known results

**Earlier submissions:** Only our own prior draft on `OpenRSI-Foundation/physics-commons` issue `#11973` (checked 2026-12-29; no other prior submissions exist for `PC-6706` / `PC-006706`). This revision directly addresses all three reviewer points raised on `#11973`.

| Property / Benchmark Metric | `3sp-Equip` (`2501.15256`) | `4sp-BoxBGK` / `Box3D` (`2506.07017`, `2409.04405`) | `Liu+2025 Box-3fBGK` (`2503.18145`) | **`DS-3fBGK` (This Work)** |
|---|---|---|---|---|
| **Flavor representation** | 3-sp ($\nu_x = \bar\nu_x$) | 4-sp ($\nu_\mu = \nu_\tau$, $\bar\nu_\mu = \bar\nu_\tau$) | True 6-sp (3-flavor) | **True 6-sp (3-flavor)** |
| **Angular kernel** | Angle-blind ($\rho < \rho_c$) | Discontinuous box | Discontinuous pairwise box | **Continuous multi-crossing 1D & $S^2$** |
| **Rate vs $\sigma_{\rm LSA}$ (14 regimes: mean / CV / span)** | None (instantaneous) | $\sqrt{AB}/(2\pi)$ ($0.23$ / $42.7\%$ / $3.99\times$) | $\sqrt{A_{ij}B_{ij}}/(2\pi)$ ($0.23$ / $42.7\%$ / $3.99\times$; unscaled $\sqrt{AB}$: $1.43$) | **Comoving $\sigma_{\rm lobe}^{ij}$ ($1.21$ / $5.8\%$ / $1.22\times$; frame-dependent in lab components, fluid-frame scalar $\sigma_{\rm lobe}(u)$)** |
| **Stiff single-step ($\Delta t/\tau = 10^4$) positivity & $L_i$ conservation** | Ad hoc shift; unphysical | 4-sp semi-implicit only; naive implicit loses $91.7\%$ $L_i$ | Explicit explodes ($\min f = -1692$); naive implicit loses $91.7\%$ $L_i$ | **Strictly $f \in [0, 1]$ & $\max|\Delta L_i| = 1.4\times 10^{-17}$** |
| **Lyapunov convergence & Fermi–Dirac M1 realizability (`2604.24970` Eq. (17))** | Not satisfied | No 3-flavor proof | Heuristic Appendix A only | **Exact discrete proofs (Theorems 2 & 3)** |
| **Suite A (`2503.18145` 4-model mean): $L_1(f)$ / $L_1(G)$ / $\mathrm{FAM}_{\rm rel}$** | N/A | $0.08579$ / $0.33067$ / $0.5134$ | $0.01740$ / $0.08525$ / $0.2467$ ($3000$ steps) | **$0.01375$ ($-21.0\%$) / $0.04122$ ($-51.6\%$) / $0.1496$ ($-39.4\%$)** ($32\text{–}70$ substeps; driven by continuous kernel) |
| **Suite B (`MuonAsym-3f` / `MultiCross-3f` / `Coll-3f`) $L_1(f)$** | N/A | $0.1638$ / $0.0212$ / $0.0880$ | $0.0712$ / $0.0207$ / $0.0456$ | **$0.0375$ ($-47\%$) / $0.0152$ ($-26\%$) / $0.0343$ ($-25\%$)** (`Coll-3f`: both shorter $\tau$ & continuous kernel contribute) |
| **Suite C 3D `NSM1` (`2409.04405`): $\delta_N$ / $\delta_f$** | N/A | $0.0166$ / $0.0359$ | $0.0166$ / $0.0359$ ($\mu=\tau$) | **$0.0006$ ($27.7\times$ lower) / $0.0100$ ($3.6\times$ lower)** (3D continuous kernel) |
| **Suite C 3D `NSM1-3f-Muon`: $\delta_N$ / $\delta_f$** | N/A | $0.0250$ / $0.0793$ | $0.0203$ / $0.0738$ | **$0.0043$ ($4.7\times$ lower) / $0.0532$ ($-28\%$)** (3D continuous kernel) |
| **Suite D2 Global 1D Open QKE ($16\times$ coarser): $\mathrm{Rel}L_1(n)$ / $\mathrm{Rel}L_1(F)$** | N/A | $0.12138$ / $0.16796$ (misses FFC; $|\Delta L|=3.3\times 10^{-4}$) | $0.08871$ / $0.11804$ (via capped prop; expl Euler: $0.08846$ / $0.11763$); **box + $\sqrt{AB}$ alone: $0.05731$ / $0.06719$** | **$0.05093$ ($-42.6\%$) / $0.06355$ ($-46.2\%$)** (83% / 93% from removing $1/(2\pi)$; kernel adds $-5.6\%/-3.9\%$ at $\sigma_{\rm lobe}$) |
| **Suite D1 Illustrative Analytic Profiles (1.1 ms, fixed background, no reference)** | Profile A: $+263.4\%$; Profile B: $-21.9\%$ (muons) | Profile A: $+0.00\%$ ($0$ cells); Profile B: $-25.90\%$ | Profile A: $+3.13\%$; Profile B: $-23.02\%$ (via capped prop) | **Profile A: $+3.13\%$; Profile B: $-25.38\%$** (all $f\in[0,1]$, $\max\text{rel}|\Delta L_i|=7.8\times 10^{-16}$; illustrative sensitivity only, no CCSN RHD runs) |

**Summary of Improvement Over Prior Art (With Honest Attribution):**
- Relative to **Liu et al. (2025, arXiv:2503.18145)**, `DS-3fBGK` replaces the discontinuous box kernel, the slow $\tau^{ij} = 2\pi/\sqrt{AB}$ relaxation timescale (mean ratio $0.23$ to $\sigma_{\rm LSA}$), and non-stiff explicit Euler ($3000$ fixed steps) with a provably doubly-stochastic PSD graph-Laplacian Birkhoff propagator, continuous multi-crossing $1\mathrm{D}/S^2$ kernels, and the comoving two-beam lobe-angle rate $\sigma_{\rm lobe}^{ij}$. Controlled ablations isolate the role of each component cleanly:
  1. The **continuous multi-crossing kernel** drives virtually all of the asymptotic-state accuracy gains in Suite A ($-51.6\%$ in $L_1(G)$), `MuonAsym-3f` ($-47.3\%$), `MultiCross-3f` ($-26.4\%$), and 3D `NSM1` / `NSM1-3f-Muon` ($3.6\text{–}27.7\times$ moment improvements).
  2. The **shorter relaxation time** (primarily removing the $1/(2\pi)$ factor from Liu et al. Eq. (6), supplemented by the lobe-angle factor $(1 - \bar v_+ \bar v_-)$) accounts for the majority of the finite-time Suite D2 advective-transport error reduction ($83.1\%$ of the $\mathrm{Rel}L_1(n)$ reduction and $93.3\%$ of the $\mathrm{Rel}L_1(F)$ reduction), while the continuous kernel contributes an additional $-4.5\%/-2.6\%$ at the published rate and $-5.6\%/-3.9\%$ at $\sigma_{\rm lobe}$.
  3. The **spectrally capped Birkhoff propagator** makes negligible difference in the non-stiff Suite D2 regime ($\max\Delta t\cdot r \le 0.141$, $<1.5\%$ difference vs explicit Euler), but is essential for stiff global timesteps ($\Delta t/\tau \sim 10^2\text{–}10^4$), where it prevents explicit Euler positivity blowup ($\min f = -1692$) and naive-implicit lepton-number violation (up to $91.7\%$) while reducing Suite A iteration counts from $3000$ to $32\text{–}70$.
- Relative to **Akaho et al. (2025, arXiv:2506.07017)** and **Richers et al. (2024, arXiv:2409.04405)**, `DS-3fBGK` preserves distinct $\nu_\mu, \bar\nu_\mu, \nu_\tau, \bar\nu_\tau$ evolution and individual $L_e, L_\mu, L_\tau$ conservation (avoiding 4-species $\mu$-$\tau$ averaging cancellations in `Cross1-3f`, `MuonAsym-3f`, Suite D2, and Suite D1 Profile A with muons) while guaranteeing exact Fermi–Dirac M1 realizability (`2604.24970` Eq. (17)).
- Relative to **Mori et al. (2025, arXiv:2501.15256)** and **Akaho et al. (2026, arXiv:2601.08269)**, those works performed coupled multi-dimensional CCSN radiation-hydrodynamics simulations using phenomenological or 4-species Box-BGK prescriptions. We do **not** perform coupled CCSN simulations here; our Suite D1 tests only demonstrate numerical stability, exact conservation, and qualitative closure sensitivity on hand-written fixed-background analytic profiles over $1.1\,\mathrm{ms}$, leaving coupled 3D GR-RHD progenitor simulations (Part II of PC-006706) for future work.
