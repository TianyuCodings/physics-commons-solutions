# Changes in Response to Review (Issue #12763, PC-2458)

Every numbered request from the Issue #12763 review has been addressed in full. Below is a point-by-point summary of the diagnosed root causes, algorithmic/analytical fixes, and exact before-versus-after results.

---

## Request 1: Supercritical ($L_0 = 0.95$) Grid-Convergence Study and Solver Convergence

> *Review request:* Redo the supercritical ($L_0 = 0.95$) results with a demonstrated grid-convergence study, or withdraw them (since on uniform grids $m_0$ at $E_0 = 0.59$ drops from $16.2$ on $96\times 48$ to $14.5$ on $160\times 80$ and $13.9$ on $240\times 120$, below $\approx 16$ at $E_0 = 0.61$, invalidating the claimed $E_0 = 0.61$ turnaround, stability of all $m \le 15$, first unstable $m = 16\text{--}20$, and growth rates); and make every equilibrium solve converge cleanly instead of stalling at residual $\sim 10^{-3}$ at $E_0 = 0.61$.

### Root Causes Diagnosed
1. **Severe coarse-grid under-resolution on uniform $96\times 48$:** As $E_0$ decreases on $L_0 = 0.95$, the matter torus contracts into a thin ring around $\rho \approx 1.44$. On the previous uniform $96\times 48$ grid, the matter support shrank to only **17 cells** at $E_0 = 0.61$, **4 cells** at $E_0 = 0.59$, and **1 cell** at $E_0 = 0.58$, producing the spurious premature turnaround in $m_0$ ($15.354 \to 17.126 \to 18.070$ on `96x48`, and $18.538$ at $E_0 = 0.57$ on previous `96x44`) and the non-monotonic $j_0$ jump ($0.8446 \to 0.8458$).
2. **Anderson fixed-point stalling near the thin-ring shift eigenmode:** Un-polished depth-5 Anderson acceleration oscillated at residual $\sim 10^{-4}\text{--}10^{-3}$ near $E_0 = 0.61$ and hit `max_iter`.

### Fixes Implemented
- **Smooth parity-preserving coordinate clustering (`StretchedAxisymEVSolver` in `verify.py`):** Introduced analytic stretched coordinates in $r$ ($F(x) = x + A_r\sigma_x[\tanh((x-x_c)/\sigma_x)+\tanh((x+x_c)/\sigma_x)]$, strictly odd at $x=0$) and $\theta$ ($\theta(\eta) = \arctan(\kappa\tan(\frac{\pi}{2}\eta))$, strictly odd at both $\eta=0$ and $\eta=1$). For $L_0 = 0.95$ ($r_c = 1.44, A_r = 5.0, \sigma_x = 0.07, \kappa = 5.0$), the matter torus is resolved by **3,199 cells** at $E_0 = 0.61$, **1,225 cells** at $E_0 = 0.59$, **495 cells** at $E_0 = 0.575$, and **167 cells** at $E_0 = 0.560$ on `320x160`.
- **Hybrid Anderson + Jacobian-free Newton–Krylov solver:** Depth-8 Anderson acceleration feeds a sparse-LU-preconditioned Jacobian-free Newton–Krylov polish (`scipy.optimize.newton_krylov`, GMRES, undamped with Armijo fallback). Every single equilibrium solve across all live grids in `verify.py` and all 12 production grids in `production_data.json` converges to residual **$< 10^{-9}$** (maximum residual across the entire dataset: $9.71 \times 10^{-10}$; strictly asserted $< 10^{-8}$ in `verify.py`).
- **4-grid clustered + 4-grid uniform convergence studies (`production_sweep.py`, `production_data.json`, verified in `verify.py`):**
  - Supercritical ($L_0 = 0.95$): 4 clustered grids (`120x60`, `160x80`, `240x120`, `320x160`) down to $E_0 = 0.560$, cross-validated against 4 uniform grids (`96x48`, `160x80`, `240x120`, `320x160`) down to $E_0 = 0.580$. Both independent coordinate mappings converge at second order ($p \approx 1.94\text{--}2.53$) to the same continuum limit (agreeing to $0.006\%\text{--}0.03\%$ for $E_0 \in [0.61, 0.66]$ and $0.23\%$ at $E_0 = 0.59$).
  - Near-critical ($L_0 = 0.80625$): 4 uniform grids (`96x48`, `160x80`, `240x120`, `320x160`) confirming clean $O(h^2)$ convergence ($p = 1.82$ at $E_0 = 0.56$).

### Before vs. After Comparison (Supercritical $L_0 = 0.95$ and Near-Critical $L_0 = 0.80625$)

| Quantity | Previous Submission (Uniform `96x48` / `96x44`) | Revised Submission (Converged `320x160` & Richardson $m_0^\infty$) |
| :--- | :--- | :--- |
| Max PDE residual ($L_0 = 0.95$) | Hit max-iter ($\sim 10^{-3}$) on reviewer rerun at $E_0 = 0.61$ | $\le 9.7 \times 10^{-10}$ across all 12 grids (asserted $< 10^{-8}$) |
| $L_0 = 0.95$, $E_0 = 0.61$: $m_0$ ($m_{\mathrm{crit}}$) | $15.354$ ($m_{\mathrm{crit}} = 16$, 17 mat cells) | $16.0374$ (`Clust 320x160`), $m_0^\infty = 16.0289$ ($p = 1.95$, **3,199 mat cells**; Unif $m_0^\infty = 16.0303$); **$m_{\mathrm{crit}} = 17$** |
| $L_0 = 0.95$, $E_0 = 0.59$: $m_0$ ($m_{\mathrm{crit}}$) | $17.126$ ($m_{\mathrm{crit}} = 18$, 4 mat cells) | $13.9874$ (`Clust 320x160`), $m_0^\infty = 13.9810$ ($p = 2.48$, **1,225 mat cells**; Unif $m_0^\infty = 14.0131$); **$m_{\mathrm{crit}} = 14$** |
| $L_0 = 0.95$, $E_0 = 0.575$: $m_0$ ($m_{\mathrm{crit}}$) | Not computed | **$13.6265$** (`Clust 320x160`), **$m_0^\infty = 13.6175$** ($p = 2.53$, 495 mat cells); **$m_{\mathrm{crit}} = 14$** |
| $L_0 = 0.95$, $E_0 = 0.57$: $m_0$ ($m_{\mathrm{crit}}$) | $18.538$ ($m_{\mathrm{crit}} = 19$) | $13.6595$ (`Clust 320x160`), $m_0^\infty = 13.6374$ ($p = 2.12$, 350 mat cells); $m_{\mathrm{crit}} = 14$ |
| $L_0 = 0.95$ turnaround location | Claimed minimum at $E_0 = 0.61$ (**withdrawn as coarse-grid artifact**) | True converged minimum at **$E_0 \approx 0.575$** ($m_{0,\min} = 13.6265$), turning upward to $13.6595$ ($0.570$), $13.7577$ ($0.565$), $13.9048$ ($0.560$) as the ergotube contracts |
| Stable low-$m$ window on $L_0 = 0.95$ | Claimed all $1 \le m \le 15$ stable | Corrected to **all $1 \le m \le 13$ strictly stable** ($E_0 \in [0.560, 0.660]$); lowest unstable multipole is **$m_{\mathrm{crit}} = 14$** |
| Peak supercritical growth rate $\Omega_I$ | Reported $\Omega_I \sim 10^{-82}\text{--}10^{-66}\,\mathcal{M}^{-1}$ ($m = 16\text{--}20$ at $E_0 = 0.61, 0.59$) | Recomputed on converged clustered grids: peak at $E_0 = 0.57, m = 19$ with $\Omega_R = 0.3328\,\mathcal{M}^{-1}$, **$\Omega_I \approx 1.82 \times 10^{-55}\,\mathcal{M}^{-1}$** ($\tau \approx 5.49 \times 10^{54}\,\mathcal{M}$ on `Clust 240x120`); peak at $E_0 = 0.59, m = 19$: $\Omega_I \approx 4.16 \times 10^{-58}$; peak at $E_0 = 0.61, m = 21$: $\Omega_I \approx 2.74 \times 10^{-69}$ |
| Near-critical ($L_0 = 0.80625, E_0 = 0.56$) | $m_0 = 1.6864$; peak $m = 3$: $\Omega_R = 0.18835$, $\Omega_I = 5.97 \times 10^{-10}\,\mathcal{M}^{-1}$ (`96x44`) | $m_0 = 1.70005$ (`320x160`, $m_0^\infty = 1.70154, p = 1.82$); peak $m = 3$: $\Omega_R = 0.184788$, $\Omega_I = 5.326 \times 10^{-10}\,\mathcal{M}^{-1}$ ($\tau = 1.88 \times 10^9\,\mathcal{M}$) |
| Branch growth-rate separation | $> 50$ orders of magnitude | **$> 45$ orders of magnitude** ($5.33 \times 10^{-10}$ vs. $\approx 1.82 \times 10^{-55}\,\mathcal{M}^{-1}$) |

---

## Request 2: 2D Meridional Light-Ring Stability Proposition

> *Review request:* Correct the light-ring proposition, since maximizing $H_-$ only along $z = 0$ establishes radial stability only, not $z$-stability; either prove $z$-stability, restate as radial stability only, or reformulate using a global maximum over the whole meridional plane (which need not lie on the equator).

### Fixes Implemented
- **Reformulated Proposition over the full 2D meridional half-plane $\mathcal{M}_2 = (0, \infty) \times \mathbb{R}$ (`SOLUTION.md` Derivation Section 2):**
  - Dropped the restriction to $z = 0$ (and even dropped $\mathbb{Z}_2$ reflection symmetry for existence of the trapped light ring).
  - Proved $H_-(\rho, z) = \omega(\rho, z) - \frac{e^{2\nu(\rho,z)}}{\rho B(\rho,z)} \to -\infty$ uniformly as $\rho \to 0^+$ and $H_-(\rho, z) \le -r^{-1} + O(r^{-2}) < 0$ uniformly as $r = \sqrt{\rho^2 + z^2} \to \infty$, so whenever $\mathscr{E} \ne \emptyset$ (oriented so $\omega > 0$ at some $(\rho_*, z_*) \in \mathscr{E}$, giving $c_* = H_-(\rho_*, z_*) > 0$), the superlevel set $K = \{(\rho, z) \in \mathcal{M}_2 : H_-(\rho, z) \ge c_*/2\}$ is non-empty, compact, and strictly contained in $\mathscr{E}$.
  - By Weierstrass's theorem, $H_-$ attains a **global 2D maximum** $(\rho_M, z_M) \in \mathscr{E}$ (which in general need not lie on $z = 0$), satisfying $\nabla_{\rho,z} H_-(\rho_M, z_M) = 0$ and $\mathrm{Hess}_{(\rho,z)} H_-(\rho_M, z_M) \preceq 0$ — proving stability in **both $\rho$ and $z$** (whenever non-degenerate) as well as full nonlinear confinement of negative-energy null geodesics with $\sigma = E/L \in (0, H_-(\rho_M, z_M))$ to the compact superlevel set $\{H_- \ge \sigma\} \subset \mathscr{E}$.
- **Exact Einstein + Null Energy Condition (NEC) 2D trace identity (Cunha, Berti, and Herdeiro 2017, `arXiv:1708.04211`):**
  - Derived directly from the Bardeen PDEs (2.5), (2.6), (2.8) that at any light ring $\nabla_{\rho,z} H_\pm = 0$,
    $$\partial_\rho^2 H_\pm + \partial_z^2 H_\pm = \pm\frac{8\pi}{\rho B}\!\left(e^{2\nu}\Phi_{00} + 2 H_\pm e^{-2\nu}\Phi_{03} + H_\pm^2 \rho^2 B^2 e^{-2\nu}\Phi_{33}\right),$$
    whose bracket is manifestly non-negative for Vlasov matter ($f \ge 0$, NEC). Consequently, any strictly 2D-stable light ring must lie inside matter support, while any outer equatorial minimum $\rho_{\mathrm{ULR}}^- > \rho_{\mathrm{ergo,out}}$ in $\mathbb{Z}_2$-symmetric spacetimes has $\partial_\rho^2 H_- > 0$ and $\partial_z^2 H_- \le -\partial_\rho^2 H_- < 0$ (a 2D saddle: radially unstable, vertically stable). Exterior light-ring existence without reflection symmetry is cited to Ghosh and Sarkar (2021, `arXiv:2107.07370`).
- **Numerical 2D Hessian and global-maximum verification (`verify.py` Sections `[2]` and `[3]`):**
  - Evaluated $H_-(\rho, z)$ over the entire 2D meridional plane and computed both $\partial_\rho^2 H_\pm$ and $\partial_z^2 H_\pm$ plus the CBH trace residual at every equatorial light ring on both branches.
  - On all tested equilibria, the global 2D maximum lies on $z = 0$ inside matter with both $H_{\rho\rho} < 0$ and $H_{zz} < 0$ (e.g., $L_0 = 0.80625, E_0 = 0.56$: $H_{\rho\rho} = -3.68, H_{zz} = -3.59$, CBH rel. error $1.85 \times 10^{-3}$; $L_0 = 0.95, E_0 = 0.59$: $H_{\rho\rho} = -19.97, H_{zz} = -19.81$, CBH rel. error $7.13 \times 10^{-3}$; prograde inner `LR+`: $H_{\rho\rho} = +5.92, H_{zz} = +6.64$, also 2D-stable), and all outer light rings are confirmed 2D saddles.

---

## Request 3: Axisymmetric Fixed-$(\mathcal{M}_0, \mathcal{J})$ Turning-Point Diagnostic and $j_0$ Monotonicity

> *Review request:* Remove or redo the axisymmetric turning-point diagnostic, since $j_0 = \mathcal{J}/\mathcal{M}_0^2$ varies along fixed-$L_0$ sequences (so binding-energy extrema there do not test the fixed-$(\mathcal{M}_0, \mathcal{J})$ criterion), and fix the contradiction claiming $j_0$ decreases monotonically on $L_0 = 0.95$ despite output showing $0.8446$ ($E_0 = 0.61$) rising to $0.8458$ ($E_0 = 0.59$).

### Fixes Implemented
1. **$j_0$ monotonicity contradiction resolved:** The jump from $0.8446$ ($E_0 = 0.61$) to $0.8458$ ($E_0 = 0.59$) was a coarse-grid artifact of resolving the $E_0 = 0.59$ torus with only 4 cells on uniform `96x48`. On converged grids (`Clust 160x80` through `320x160`), $j_0$ decreases **strictly monotonically** along $L_0 = 0.95$: $1.07334$ ($E_0 = 0.80$) $\to$ $0.89602$ ($0.66$) $\to$ $0.83548$ ($0.61$) $\to$ $0.81071$ ($0.59$) $\to$ $0.78570$ ($0.57$) $\to$ $0.77328$ ($0.56$), explicitly asserted monotonic in `verify.py`.
2. **True fixed-$(\mathcal{M}_0, \mathcal{J})$ (constant-$j_0$) sequences traced in the 2D $(E_0, L_0)$ parameter plane (`verify.py` Section `[4]`):**
   - By scale invariance, fixing both $\tilde{\mathcal{M}}_0$ and $\tilde{\mathcal{J}}$ is equivalent to holding $j_0(E_0, L_0) = \mathcal{J}/\mathcal{M}_0^2$ fixed in the $(E_0, L_0)$ plane, along which $\tilde{\mathcal{M}} = \tilde{\mathcal{M}}_0(1 - E_b)$.
   - Using Brent root-finding in $L_0(E_0; j_0)$ to $|j_0 - j_{0,\text{target}}| < 10^{-5}$:
     - **Subcritical constant-$j_0$ segments** exhibit genuine interior maxima of $E_b$ (minima of $\tilde{\mathcal{M}}$) at fixed $(\mathcal{M}_0, \mathcal{J})$: at $j_0 = 0.78$, $E_{b,\max} = 0.058854$ at $(E_0 = 0.77, L_0 = 0.54855)$; at $j_0 = 0.80$, $E_{b,\max} = 0.063431$ at $(E_0 = 0.75, L_0 = 0.60621)$.
     - **Ergoregion constant-$j_0$ segments** show strictly monotonic increase of $E_b$ with **no** fixed-$(\mathcal{M}_0, \mathcal{J})$ turning point: along $j_0 = 0.80$ ($E_0 = 0.62 \to 0.59$, $L_0 = 0.84694 \to 0.92833$), $E_b$ rises monotonically from $0.141807$ to $0.190330$; along $j_0 = 0.85$ ($E_0 = 0.80 \to 0.62$, $L_0 = 0.62435 \to 0.95267$, entering the ergoregion continuously), $E_b$ rises monotonically from $0.061850$ to $0.168902$.
3. **Explicit theoretical scope limit and direct first-law failure test (`SOLUTION.md` Derivation Section 4 & `verify.py` Section `[4]`):**
   - Citing Friedman, Ipser, and Sorkin (1988) and Schiffrin and Wald (2014, `arXiv:1310.5117`), we explicitly note that the turning-point theorem requires a constant-multiplier first law $\delta\tilde{\mathcal{M}} = \mathcal{T}\delta S + \Omega\delta\tilde{\mathcal{J}} + \mu\delta\tilde{\mathcal{M}}_0$ (rigid rotation $\Omega = \mathrm{const}$) at fixed phase-space Casimirs/entropy, and is even then a sufficient condition for thermodynamic instability rather than a necessary condition for dynamical instability.
   - Direct numerical differentiation at fixed waterbag height $\tilde{A} = 1$ proves that the differentially rotating ansatz $f = \tilde{A}\mathbf{1}_{E\le E_0}\mathbf{1}_{\tilde{L}\ge \tilde{L}_0}$ **violates** the rigid-rotation first law: although every particle has $L \ge L_0 > 0$ (hence $\Omega_p > \omega$ everywhere in matter), solving $\delta\tilde{\mathcal{M}} = \mu_{\mathrm{eff}}\delta\tilde{\mathcal{M}}_0 + \tilde{\Omega}_{\mathrm{eff}}\delta\tilde{\mathcal{J}}$ yields unphysically negative $\Omega_{\mathrm{eff}} = -0.05935\,\mathcal{M}^{-1}$ at $(0.76, 0.60)$ and $\Omega_{\mathrm{eff}} = +0.06845\,\mathcal{M}^{-1} < \min_{\mathrm{mat}}\omega = 0.1348\,\mathcal{M}^{-1}$ at $(0.59, 0.80625)$, with $\mu_{\mathrm{eff}} + \Omega_{\mathrm{eff}} L_0 \ne E_0$ at every tested point; furthermore, the dimensionless Casimir invariant $v_0 = (A\mathcal{M}_0^2)^{-1}$ changes by orders of magnitude along constant-$j_0$ contours (e.g., $38.91 \to 0.0652$ on $j_0 = 0.85$).
   - Accordingly, the constant-$j_0$ analysis is reported strictly as a heuristic diagnostic comparison, leaving rigorous nonlinear axisymmetric stability open to $(2+1)+1$ time evolution.

---

## Files Updated / Added in Submission Directory
- `SOLUTION.md`: Fully revised with all corrected converged numbers, 4-grid Richardson tables, full 2D meridional light-ring proof + CBH NEC identity, constant-$j_0$ turning-point diagnostic + first-law test, updated verbatim verification output, and verified citations.
- `verify.py`: Upgraded solver (`StretchedAxisymEVSolver` + hybrid Anderson/Newton–Krylov polish), live nested convergence checks, full 2D light-ring Hessian & CBH trace checks, constant-$j_0$ contour root-finding, and direct first-law test (stdlib + `numpy` + `scipy` only, exits `0` in $< 3$ min).
- `production_sweep.py` & `production_data.json`: Reproducible high-resolution 4-grid (`96x48` / `120x60` up to `320x160`) clustered and uniform equilibrium + mode datasets cross-checked by `verify.py`.
- `CHANGES.md`: This revision summary.
