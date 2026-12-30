# Summary of Revisions for PC-000746 (Issue #11583, Revision Round 2)

This document addresses every numbered reviewer request from Revision Round 2 on GitHub issue `#11583`, documents exact analytical, code, numerical, and textual changes (with old vs. new numbers), and provides drop-in updated text for the live GitHub issue fields and `README.md` so that no stale claims survive anywhere.

---

## Reviewer Request 1: Withdraw/Qualify Unqualified Necessity of C1–C4, Reformulate in Terms of Net Source Minus Sink, and Address Cancellation (Including TTSH)

**Reviewer request (verbatim):**
> 1. Please withdraw or qualify the claim that C1 to C4 are necessary for a constant-flux range: constancy only limits the net of injection minus dissipation, so terms that cancel each other (for example a negative viscosity in L_act that offsets viscous damping on the window, or active linear forcing with alpha < 0 offsetting the mean-field part of cubic damping) keep the flux constant while the individual C1 to C3 leakages are large; either state the no-cancellation assumption explicitly and limit the claims (including the TTSH explanation) to cases where it holds, or reformulate the criteria in terms of the net source minus sink.

**Changes made (we did BOTH: reformulated Theorem 1A unconditionally in terms of the exact net source minus sink, constructed and simulated both cancellation counterexamples, AND stated the explicit No-Cancellation Assumption (NC) under which individual C1–C3 hold in Theorem 1B, while separating C4 into Theorem 2 as an Eulerian–Lagrangian condition):**

1. **Exact Net Source-Minus-Sink Theorem (`SOLUTION.md` `## Result` & `## Derivation` §1A):**
   - **Withdrawn claim:** Removed all statements claiming that individual criteria C1–C3 (or C1–C4) are unconditionally necessary for a constant-flux range.
   - **New unconditional Theorem 1A:** From the exact shell balance $\frac{d\Pi(k)}{dk} = \mathcal{S}_{\mathrm{net}}(k) := I_{\mathrm{act}}(k) - D_\alpha(k) - D_{\alpha_p}(k) - D_\beta(k) - D_\nu(k)$:
     - $\lambda \neq 0$ is unconditionally necessary ($\lambda = 0 \implies \Pi(k) \equiv 0$).
     - For $\lambda \neq 0$ and $\Pi_0 = \Pi(k_1) \neq 0$, $\delta_\Pi(k_1, k_2) \le \varepsilon_{\mathrm{flux}}$ holds **if and only if** $\mathcal{S}_{\mathrm{net}}^{\mathrm{cum}}(k_1, k_2) := \sup_{k\in[k_1,k_2]} |\int_{k_1}^k \mathcal{S}_{\mathrm{net}}(q)\,dq|/|\Pi(k_1)| \le \varepsilon_{\mathrm{flux}}$. For any reference $\Pi_0 \in [\min_{[k_1,k_2]}\Pi, \max_{[k_1,k_2]}\Pi]$ (such as $\bar{\Pi}$), $\Delta_{\mathrm{net}}(k_1,k_2) := \sup_{k_1\le k_a\le k_b\le k_2} |\int_{k_a}^{k_b}\mathcal{S}_{\mathrm{net}}(q)\,dq|/|\Pi_0| \le 2\varepsilon_{\mathrm{flux}}$ is unconditionally necessary, while $\Delta_{\mathrm{net}} \le \varepsilon_{\mathrm{flux}}$ (or $\mathcal{S}_{\mathrm{net},1} \le \varepsilon_{\mathrm{flux}}$) is sufficient given $\Pi_0 \neq 0$.
   - **Effective net coefficients & explicit cancellation counterexamples (verified both analytically in Module 1 and in 2D PDE DNS in Module 2):**
     - Grouping matching $k$-powers absorbs exact pointwise cancellation into $\nu_{\mathrm{eff}} := \nu - \nu_{\mathrm{act}}$ and $\alpha_{\mathrm{eff}} := \alpha + \frac{d+2}{d}\beta\langle|\mathbf{u}|^2\rangle - \sigma_0$.
     - *Counterexample 1 (`2D-NegViscCancel`, $\nu = \nu_{\mathrm{act}} = 0.015$):* Analytically on 2D K41 $[4, 18]$, individual $I_{\mathcal{L}} = \mathcal{D}_\nu = 7.68 \gg 0.20$ with $\mathcal{S}_{\mathrm{net},1} = 0$. In 2D PDE DNS (`verify.py` Module 2), individual $I_{\mathrm{leak}} = \mathbf{8.96}$ and $D_{\nu,\mathrm{leak}} = \mathbf{8.963}$ ($45\times$ above $0.20$), yet $\Delta_{\mathrm{net}} = \mathbf{0.022}$, $\mathcal{S}_{\mathrm{net},1} = \mathbf{0.022}$, and $\delta_\Pi = \mathbf{0.017}$ ($\Pi = -0.371$).
     - *Counterexample 2 (`2D-AlphaBetaCancel`, $\alpha = -0.70, \beta = 0.05$):* Analytically on 2D K41 $[4, 18]$ at $|\alpha| = \alpha_{\beta,\mathrm{eff}} = 0.70$, individual $|\mathcal{D}_\alpha| = \mathcal{D}_\beta^{\mathrm{Gauss}} = 4.41 \gg 0.20$ with $\mathcal{S}_{\mathrm{net},1}^{\mathrm{Gauss}} = 0$. In 2D PDE DNS (`verify.py` Module 2), individual $|\mathcal{D}_\alpha| = \mathbf{5.70}$ and $\mathcal{D}_\beta = \mathbf{5.62}$ ($28\times$ above $0.20$), yet $|\mathcal{D}_\alpha + \mathcal{D}_\beta|_{L^1} = \mathbf{0.094}$, $\Delta_{\mathrm{net}} = \mathbf{0.063}$, $\mathcal{S}_{\mathrm{net},1} = \mathbf{0.080}$, and $\delta_\Pi = \mathbf{0.037}$ ($\Pi = -0.353$, $\alpha_{\mathrm{eff}} = +0.120$, $D_\beta/D_\beta^{\mathrm{Gauss}} = 0.842$).
     - *Distinct-power cross-cancellation Vandermonde factors $c^*(R)$:* For polynomial $\mathcal{S}_{\mathrm{net}}^{\mathrm{poly}}(k) = 2(-\alpha_{\mathrm{eff}} - \nu_{\mathrm{eff}} k^2 - \nu_{4,\mathrm{eff}} k^4)E(k)$ on K41, derived and verified explicit finite-$R$ factors $|L_j| \le c_j^*(R)\,\varepsilon_{\mathrm{flux}}$: at $R=3$, $c^* = [4.92, 5.92]$ for $(k^0,k^2)$ and $[15.69, 37.20, 22.51]$ for $(k^0,k^2,k^4)$; at $R=10$, $[2.32, 3.32]$ and $[4.01, 12.71, 9.70]$.
2. **Explicit No-Cancellation Assumption (NC) for C1–C3 and Separation of C4 (`SOLUTION.md` `## Result` & `## Derivation` §§1B–2):**
   - Explicitly stated **Assumption (NC)** (no systematic scale-by-scale cancellation between injection and dissipation or among opposite-sign damping terms on $[k_1, k_2]$) as the condition under which individual C1–C3 bounds become necessary self-consistency conditions on a K41 ansatz.
   - Separated **Theorem 2 (Criterion C4)** cleanly from flux constancy: C4 governs mutual Eulerian–Lagrangian K41 equivalence *given* a constant-flux Eulerian cascade, and is not necessary for Eulerian flux constancy itself (as illustrated by `2D-Galilean2`: $\lambda = 2$, $\delta_\Pi = 0.038$, $\Delta_{\mathrm{net}} = 0.015$).
3. **Updated TTSH Analysis & Removal of Swift–Hohenberg Double-Counting (`SOLUTION.md` & `verify.py` Module 2):**
   - Explicitly acknowledged that in TTSH ($\alpha < 0, \beta > 0$), linear active pumping ($-\alpha\mathbf{u}$) and Gaussian cubic damping ($-2\alpha_{\beta,\mathrm{eff}}E(k)$) partially cancel at $k^0$, so individual C2 bounds do not apply without NC.
   - Reformulated the TTSH diagnostic in terms of the exact net budget $\mathcal{S}_{\mathrm{net}}^{\mathrm{TTSH}}(k) = 2(-\alpha_{\mathrm{eff}} + \Gamma_0 k^2 - \Gamma_2 k^4)E(k) - D_\beta^{\mathrm{cum4}}(k)$, and separated $I_{\mathcal{L}}(k) = 2\Gamma_0 k^2 E(k)$ from $D_\nu(k) = 2\Gamma_2 k^4 E(k)$ in `verify.py` (fixing double-counting of $-2\Gamma_2 k^4 E(k)$ inside `I_m` in round 1).
   - **Old vs. new `2D-TTSH` diagnostics:**
     | Metric (`2D-TTSH`, $k \in [3, 14]$) | Round 1 | Round 2 (exact net budget) |
     |---|---|---|
     | Individual $(I_{\mathcal{L}} / |D_\alpha| / D_\beta / D_\nu)$ | `8.50 / 9.55 / 18.03 / 1.401` (`I` included $-D_\nu$) | **`9.90 / 9.55 / 18.03 / 1.401`** (no double-counting) |
     | Net $k^0$ effective rate $\alpha_{\mathrm{eff}}$ & $|D_\alpha + D_\beta|_{L^1}/|\Pi|$ | (not reported) | **`+0.910`** & **`8.474`** (partial $\alpha$–$\beta$ cancellation) |
     | Exact net oscillation $\Delta_{\mathrm{net}}$ & $L^1$ net leakage $\mathcal{S}_{\mathrm{net},1}$ | (not reported) | **`1.159`** & **`2.298`** (still $\gg 0.20 \implies \delta_\Pi = 0.611$) |
     | Fine-tuned $\alpha$–$\beta$ cancellation exception | (not discussed) | Explicitly stated & simulated in **`2D-AlphaBetaCancel`** ($\delta_\Pi = 0.037$) |

---

## Reviewer Request 2: Multi-Seed Converged Hard-Disk p-KHM Errors (Elastic & Inelastic) with Reliable Checks, and Accurate Description of Continuum Runs as Flux-Budget Illustrations

**Reviewer request (verbatim):**
> 2. Please make the numerical support match what the runs show: the unmodified verify.py stopped at its last assertion in our run (inelastic p-KHM L2 error 0.38 rather than 0.12, and about 0.09 to 0.46 across six other random seeds), so report a converged or multi-seed error (and the elastic-case error) with a check that passes reliably, and describe the runs labelled K41 as flux-budget illustrations rather than verification of a K41 cascade, since their second-order exponents (about 0.83 in 2D and 0.95 in 3D) are far from 2/3.

**Changes made:**

1. **Module 5 Root-Cause Diagnosis, Midpoint-Velocity Fix, & 8-Seed Converged Ensemble (`verify.py` Module 5, `SOLUTION.md` `## Verification`):**
   - **Root-cause diagnosis:** Two distinct errors caused the round-1 Module 5 failure:
     1. *Systematic $O(\Delta t)$ forward-Euler kinetic-energy-injection bias:* Round-1 `verify.py` updated $\mathbf{v}_{\mathrm{new}} = \mathbf{v}_{\mathrm{old}} + \Delta t\,\mathbf{a}$ while sampling $\mathbf{a}_{ij}\cdot\mathbf{v}_{ij}^{\mathrm{old}}$, omitting the discrete work term $\frac{1}{2}\Delta t|\mathbf{a}_{ij}|^2 \approx +0.0062$ that cumulatively integrated to an $\sim 18\%$ systematic error in $e = 0.5$ and an $\sim 75\text{--}100\%$ error in $e = 1.0$ (`1.0020` in round 1, which had gone unreported).
     2. *Single-seed finite-time stationarity fluctuations:* Over a single $T_{\mathrm{obs}} = 72$ run, the finite-time boundary term $-\Delta K_{\le r}/T_{\mathrm{obs}}$ fluctuated randomly by $\sim 15\text{--}45\%$ of $\|\mathcal{F}\|_2$, causing huge seed-to-seed scatter ($0.09\text{--}0.46$) and machine-dependent failure on chaotic hard-disk trajectories (e.g., $0.38$ on the reviewer's machine vs. $0.12$ on ours).
   - **Fix implemented:** Sampled at the exact discrete midpoint velocity $\mathbf{v}_{\mathrm{mid}} = \mathbf{v} + \frac{1}{2}\Delta t\,\mathbf{a}$ and position $\mathbf{x}_{\mathrm{mid}} = \mathbf{x} + \frac{1}{2}\Delta t\,\mathbf{v}_{\mathrm{mid}}$ (so $(|\delta\mathbf{v}_{\mathrm{new}}|^2 - |\delta\mathbf{v}_{\mathrm{old}}|^2)/(2\Delta t) \equiv \delta\mathbf{a}\cdot\delta\mathbf{v}_{\mathrm{mid}}$ identically), aligned the cumulative integral to bin centers ($\mathrm{cumsum}(d\mathcal{F}) - \frac{1}{2}d\mathcal{F}$), vectorized binning via `np.bincount`, and averaged over an **8-seed ensemble** ($T_{\mathrm{tot}} = 576$, $43.54\text{ s}$ total for both $e=1.0$ and $e=0.5$).
   - **Old vs. new Module 5 numbers (with 3-batch cross-seed reliability test):**
     | Case / Metric | Round 1 (single seed, old Euler sampling) | Round 2 (8-seed ensemble, midpoint sampling) | 3 independent 8-seed stress batches (`200..207`, `300..307`, `400..407`) |
     |---|---|---|---|
     | **Elastic ($e=1.0$) ensemble stationary $L^2$ err** | `1.0020` (unreported!) | **`0.0933`** (assert `< 0.35`) | `0.2139`, `0.2422`, `0.1531` (all PASS) |
     | **Elastic ($e=1.0$) ensemble finite-time exact $L^2$ err** | (not computed) | **`0.0631`** (assert `< 0.12`) | `0.0571`, `0.0581`, `0.0636` (all PASS) |
     | **Elastic ($e=1.0$) per-seed stat / finite-time err** | — | `0.2769 ± 0.1448` / `0.1485 ± 0.0341` | — |
     | **Inelastic ($e=0.5$) ensemble stationary $L^2$ err** | `0.1209` (reviewer: `0.38`; 6 seeds: `0.09–0.46`) | **`0.0440`** (assert `< 0.15`) | `0.0566`, `0.0917`, `0.0431` (all PASS) |
     | **Inelastic ($e=0.5$) ensemble finite-time exact $L^2$ err** | (not computed) | **`0.0408`** (assert `< 0.08`) | `0.0488`, `0.0376`, `0.0492` (all PASS) |
     | **Inelastic ($e=0.5$) per-seed stat / finite-time err** | — | `0.1848 ± 0.1314` / `0.0525 ± 0.0087` | max per-seed ft: `0.0777`, `0.0623`, `0.0835` (all `< 0.12`) |
     | **Inelastic 2-body fraction vs exact $2/N$** | `0.040000` | **`0.040000`** (`< 10^{-12}`) | `0.040000` (all `< 10^{-12}`) |

2. **Relabeling and Re-Characterizing the 2D and 3D Continuum Runs (`verify.py` Modules 2–3, `SOLUTION.md`, `README.md`):**
   - **Renamed runs:** `2D-K41` $\to$ **`2D-ConstFlux`** and `3D-K41` $\to$ **`3D-ConstFlux`** throughout code and text.
   - **Revised framing:** Described Modules 2 and 3 consistently everywhere (`## Result`, `## Which open part`, `## Verification`, `README.md`, and `verify.py` headers) as **low-resolution flux-budget and Eulerian–Lagrangian diagnostic illustrations**—explicitly stating that they do **not** verify an asymptotic K41 $r^{2/3}$ ($k^{-5/3}$) cascade because their measured Eulerian second-order exponents (**$\zeta_2 = 0.834$** in 2D and **$\zeta_2 = 0.949$** in 3D) lie well above $2/3 \approx 0.667$.
   - **Full verification runtime:** Single-threaded `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error verify.py` runs all 5 modules (including both cancellation PDEs and the 8-seed Module 5 elastic + inelastic ensembles) in **186.74 s** (`< 5 min`, exit `0`, zero warnings).

---

## Updated Public Text (GitHub Issue Fields & README.md)

The live GitHub issue `#11583` still contained stale round-0 text in `Which open part`, `Earlier submissions this builds on`, and `Sources used` (including "necessary and sufficient", "$48^3$", truncated sentences, "Perlekar 2026", "p <= 1", wrong author initials for Bonn et al. 2026, and truncated arXiv ID `2609.3999`). Drop-in updated text for every public field is provided below, and `README.md` has been fully synchronized with the revised `SOLUTION.md`.

### Issue Title

`[PC-746] Partial result: Net-flux self-consistency criteria and pair-space KHM identity for inertial-like active turbulence`

### Which open part does this address?

PC-746 asks what physical conditions on interaction range, finite inertia, and small-scale dissipation or collisional cutoffs determine which classes of active-matter systems sustain a genuine scale-to-scale energy cascade with mutually consistent Eulerian and Lagrangian K41 inertial ranges, bridging overdamped active nematics (Alert et al. 2020, 2022; Bonn et al. 2026) and sparse Marangoni camphor surfers (Bourgoin et al. 2020; Gouiller et al. 2021).

**What is established here:**
1. An exact continuum **net source-minus-sink flux-constancy criterion** (Theorem 1A) showing unconditionally that $\lambda \neq 0$ and bounded cumulative net source minus sink $\mathcal{S}_{\mathrm{net}}^{\mathrm{cum}}(k_1, k_2) \le \varepsilon_{\mathrm{flux}}$ govern constant flux, explicitly constructing and simulating both negative-viscosity (`2D-NegViscCancel`) and linear-pumping/cubic-damping (`2D-AlphaBetaCancel`) cancellation counterexamples where individual leakages exceed $5$ while $\delta_\Pi \le 0.04$, and deriving conditional individual-channel criteria C1–C3 (Theorem 1B) valid under an explicit no-cancellation assumption (NC), together with Eulerian–Lagrangian consistency conditions C4 (Theorem 2). These spectral-budget and Eulerian–Lagrangian mechanisms are illustrated in low-resolution 2D ($128^2$, $R=4.5$) and 3D ($64^3$, $R=3.0$) flux-budget simulations (which achieve $\delta_\Pi \le 0.085$ and $\Delta_{\mathrm{net}} \le 0.138$, while their second-order exponents $\zeta_2 = 0.834$ in 2D and $0.949$ in 3D remain well above the asymptotic K41 value $2/3$ and therefore do not constitute verification of an asymptotic K41 cascade).
2. A discrete pair-space KHM identity (Theorem 3, with hard-core elastic/inelastic boundary flux, exact $\frac{2}{N}/\frac{N-2}{N}$ 2-body/3-body sink partition, and conservative vs. non-conservative force decomposition), verified across an 8-seed ensemble of 2D active hard disks for both elastic ($e=1.0$: $L^2$ error $0.0933$ stationary / $0.0631$ finite-time exact) and inelastic ($e=0.5$: $L^2$ error $0.0440$ stationary / $0.0408$ finite-time exact) collisions. Applied to camphor surfers, this proves why elastic collisions cannot act as small-scale sinks, shows via vector extraction of Bourgoin et al. Fig. 4(d) why pointwise $S_{av}(r) < 0$ does not prove direct flux without measuring signed $S_3^{\mathrm{tot}}(r)$ and $p(r)$, and demonstrates that purely potential chemical models fail to reproduce K41 scaling while coupling to a 2D rotational Navier–Stokes subphase extends surfer correlations ($\zeta_2 \to 0.500$).

**What remains open:** A dynamical sufficiency proof that a given active PDE realizes $E(k) \propto k^{-5/3}$, high-resolution Newtonian-viscous / linear-friction DNS verifying an asymptotic K41 $r^{2/3}$ scaling range over $R \ge 10$, full 3D free-surface Navier–Stokes + camphor DNS at Bourgoin et al.'s experimental parameters, and direct experimental measurement of signed $S_3^{\mathrm{tot}}(r)$ and $p(r)$ in sparse camphor-surfer assemblies.

### Earlier submissions this builds on

None (no earlier Physics Commons submissions exist for PC-746; this revision updates issue `#11583` in response to revision round 2 review). For comparison with the published literature:
1. **Overdamped active nematics (Alert et al. Nat. Phys. 2020, ARCMP 2022; Bonn et al. Nat. Phys. 2026):** Theorem 1A embeds both at $\lambda = 0$ ($\Pi(k) \equiv 0$), while Theorem 1B (under NC) provides the finite-$\lambda$ Reynolds threshold $\mathrm{Re}_a \ge \frac{3C_K}{2\varepsilon_{\mathrm{flux}}}R^{4/3}(1-R^{-4/3})$ needed for a constant-flux inertial window without fine-tuned viscosity cancellation.
2. **Polar 2D TTSH (Mukherjee et al. Nat. Phys. 2023; Kiran et al. PRL 2025; Kumar et al. 2026):** Theorem 1 derives the general $d$-dimensional Gaussian cubic dissipation $D_\beta^{\mathrm{Gauss}}(k) = \frac{4(d+2)}{d}\beta E_{\mathrm{tot}} E(k)$ ($8\beta E_{\mathrm{tot}} E(k)$ in 2D, matching Mukherjee et al., Appendix B; verified to $D_\beta/D_\beta^{\mathrm{Gauss}} = 0.988$ in `2D-TTSH`), shows that even after partial $\alpha$–$\beta$ cancellation standard bacterial-turbulence TTSH regimes violate the net source-minus-sink condition ($\alpha_{\mathrm{eff}} = +0.910, \Delta_{\mathrm{net}} = 1.159, \mathcal{S}_{\mathrm{net},1} = 2.298$) while noting the fine-tuned cancellation exception (`2D-AlphaBetaCancel`), and explains via C4a how $\lambda \neq 1$ rescales tracer KHM diagnostics by $1/\lambda$ and inflates $\mathrm{Re}^L$.
3. **Wet inertial 2D active fluids & 3D active emulsions (Linkmann et al. PRE 2020; Rorai et al. PRL 2022; Lai et al. 2026):** Under NC, 2D inverse constant flux requires arresting condensates while suppressing friction leakage ($k_1/k_\alpha \ge 455.7$ for linear drag $p=0$ vs. $1.73$ for biharmonic hypofriction $p=2$), while 3D direct constant flux fails whenever $\mathcal{S}_{\mathrm{net}}(k)$ fails Theorem 1A (under NC, whenever $I(k)$ overlaps $[k_1, k_2]$ or decays with $p \le p_{\min}(R, \varepsilon_{\mathrm{flux}})$, or requires $k_1/k_a \ge R^{1/\varepsilon_{\mathrm{flux}}}$ at $p=1$).
4. **Camphor surfers (Bourgoin et al. PRX 2020; Boniface et al. PRE 2019; Gouiller et al. PRE 2021):** We derive the closed-form Gouiller swimming threshold $M_c(\bar{\alpha}) = 8\pi / [(1+\bar{\alpha})e^{\bar{\alpha}}E_1(\bar{\alpha}) - 1]$ ($M_c(0.13) = 24.0570$, $0.66\%$ from Gouiller's $23.9$), audit Bourgoin Fig. 4(d) with exact vector extraction and Theorem 3, and confirm numerically that purely potential chemical interactions fail while 2D rotational NS coupling extends surfer correlations.

### Claim

`partial result`

### Sources used (corrected to match all 12 directly verified primary files)

1. M. Bourgoin, R. Kervil, C. Cottin-Bizonne, F. Raynal, R. Volk, and C. Ybert, *Kolmogorovian Active Turbulence of a Sparse Assembly of Interacting Marangoni Surfers*, Phys. Rev. X **10**, 021065 (2020). DOI: `10.1103/PhysRevX.10.021065`, arXiv: <https://arxiv.org/abs/1911.05780>
2. R. Alert, J.-F. Joanny, and J. Casademunt, *Universal scaling of active nematic turbulence*, Nature Physics **16**, 682–688 (2020). arXiv: <https://arxiv.org/abs/1906.04757>
3. R. Alert, J. Casademunt, and J.-F. Joanny, *Active Turbulence*, Annu. Rev. Condens. Matter Phys. **13**, 143–170 (2022). arXiv: <https://arxiv.org/abs/2104.02122>
4. L. Bonn, T. Ma, O. Bantysh, W. Feng, M. C. Pedersen, G. Jing, J. Ignés-Mullol, F. Sagués, N. A. M. Araujo, and A. Doostmohammadi, *Fully developed active turbulence defined through a non-equilibrium phase transition*, Nature Physics (2026). DOI: `10.1038/s41567-026-03408-y`, arXiv: <https://arxiv.org/abs/2609.39348>
5. C. Gouiller, C. Ybert, C. Cottin-Bizonne, F. Raynal, M. Bourgoin, and R. Volk, *Two-dimensional numerical model of Marangoni surfers: From single swimmer to crystallization*, Phys. Rev. E **104**, 064608 (2021). DOI: `10.1103/PhysRevE.104.064608`, HAL: <https://hal.science/hal-03491685>
6. D. Boniface, C. Cottin-Bizonne, R. Kervil, C. Ybert, and F. Detcheverry, *Self-propulsion of symmetric chemically active particles: Point-source model and experiments on camphor disks*, Phys. Rev. E **99**, 062605 (2019). DOI: `10.1103/PhysRevE.99.062605`, HAL: <https://hal.science/hal-02172145>
7. M. Linkmann, M. C. Marchetti, G. Boffetta, and B. Eckhardt, *Condensate formation and multiscale dynamics in two-dimensional active suspensions*, Phys. Rev. E **101**, 022609 (2020). arXiv: <https://arxiv.org/abs/1905.06267>
8. C. Rorai, F. Toschi, and I. Pagonabarraga, *Coexistence of active and hydrodynamic turbulence in two-dimensional active nematics*, Phys. Rev. Lett. **129**, 218001 (2022). arXiv: <https://arxiv.org/abs/2210.16529>
9. S. Mukherjee, R. K. Singh, M. James, and S. S. Ray, *Intermittency, fluctuations and maximal chaos in an emergent universal state of active turbulence*, Nature Physics **19**, 891–897 (2023). arXiv: <https://arxiv.org/abs/2207.12227>
10. K. V. Kiran, K. Kumar, A. Gupta, R. Pandit, and S. S. Ray, *Onset of Intermittency and Multiscaling in Active Turbulence*, Phys. Rev. Lett. **134**, 088302 (2025). arXiv: <https://arxiv.org/abs/2408.06950>
11. K. Kumar, S. Sahoo, K. Kashyap, A. Manoharan, S. Mukherjee, A. Gupta, and S. S. Ray, *A Reynolds-like Criterion for the Onset of Universal Active Turbulence* (2026). arXiv: <https://arxiv.org/abs/2609.39999>
12. Y. Lai, D. Zwicker, and J. Yuan, *Chemically sustained turbulence in active emulsions* (2026). arXiv: <https://arxiv.org/abs/2612.38269>
