# Changes in Response to Reviewer Requests on Issue #14992 (PC-005931)

Every numbered reviewer request on GitHub issue `#14992` has been addressed directly, resulting in a major substantive revision of the shock detector, the 2D simulation suite, the grid-convergence analysis, the published materials, and the main scientific conclusion.

---

## Response to Reviewer Request 1: Fix shock identification and recompute shock fractions and conclusions

**What failed previously:**
- Independent exact-RH evaluation (`verify.py` Module 6b) confirms the reviewer's finding verbatim: **0 / 9** of the previous submission's released shock states satisfy the relativistic MHD Rankine–Hugoniot jump conditions.
  - Using the mass-conserving shock speed $v_{\rm sh}$, solving the full relativistic RH jump from each upstream state gives $\Delta s_{\rm RH} = 0.018, 0.358, 0.000, 0.624, 0.188$ for the five previously reported "slow shocks", versus the claimed $4.09, 3.15, 7.06, 3.99, 7.33$.
  - Normal magnetic field $B_n'$, which must be continuous, jumped by $B_{n2}/B_{n1} = 1.38, 1.13, 1.97, 1.05, 0.70$ on the five slow states and up to $2.67$ on the $\sigma = 10$ fast state ($\epsilon_{B_n}$ up to $0.65$).
  - Residuals had previously passed only because flux mismatches were divided by total fluxes containing rest-mass and magnetic energy ($\rho\Gamma + \frac{1}{2}B^2$); under jump-normalized residuals, all nine states fail with $\epsilon_{\rm flux} = 0.41\text{--}1.85$.

**Fixes implemented (`shock_detector.py`, `analyze_run.py`, `verify.py` Module 6):**
1. **Jump-normalized 6-invariant RH verifier (`evaluate_rh_jump_strict`):** Normalizes every shock-frame flux mismatch $([F_E], [F_{nn}], [F_{nt}], [E_z'])$ by the size of the fluid/magnetic jump being tested (never total rest-mass+magnetic flux), explicitly enforces normal-field continuity $\epsilon_{B_n} = |B_{n2}' - B_{n1}'|/\max(|B_{n1}'|, |B_{n2}'|, 0.25 B_{\rm char}) \le 0.20$, solves the full relativistic MHD RH jump from the upstream state at $v_{\rm sh}$ (`solve_exact_rmhd_rh_from_upstream`), and requires quantitative agreement of $(\Delta s, \Delta p, \Delta\rho)$ against the RH solution ($\epsilon_{\rm RH} \le 0.35$), while rejecting tangential discontinuities ($J_m \approx 0$).
2. **End-to-end 2D calibration (`verify.py` Module 5b–5c):** Calibrated live on 2D planar shocks evolved by `rrmhd2d.py`: recovers $4/4$ crossings with $2.76\%$ $\dot{S}$ error on a moving relativistic fast shock and $4/4$ crossings with $0.71\%$ $\dot{S}$ error on a switch-off slow shock.
3. **Zero-leakage finite-volume local-$K$ spatial partition (`analyze_run.py`):** Because curved 2D bow/termination shocks ($R_{\rm curv} \sim 4$ cells) experience transverse nozzle convergence that violates 1D-planar flux conservation, we added a conservative finite-volume local-$K$ partition (flux-divergence leakage $< 10^{-16}$) decomposing total $\dot{K}_{\rm tot}$ without any planar-shock assumption into explicit Ohmic heating (`O`), supersonic fast-shock deceleration zones (`FAST_non`, plus `FAST_net` subtracting co-located numerical EM dissipation), unresolved current sheets (`CS_non`), off-sheet compressive slow walls (`SLOW_non`), and background (`REST_non`).

**Before / after numbers and revised conclusion:**
- Previous submission claimed structural RH shock dominance $f_{\rm st}^{(S)} = 50.5\%$ ($\sigma = 10, S = 2\times 10^4$), $60.9\%$ ($\sigma = 5, S = 2\times 10^4$), $55.8\%$ ($\sigma = 2, S = 2\times 10^4$), and $69.4\%$ ($\sigma = 10, S = 4\times 10^4$), with a shock-dominance threshold at $\sigma \approx 1.5\text{--}2$.
- **After fixing the detector**, 110 genuine 2D shock crossings (10 FAST, 87 SLOW, 13 INTERM; $\epsilon_{B_n} = 0.00\text{--}0.14$, $\epsilon_{\rm flux} \le 0.25$, $\epsilon_{\rm RH} \le 0.35$, e.g. slow shock `sig5_S2e4_openx_1024` $\Delta s = 3.762$ vs. RH $3.692$, $\epsilon_{B_n} = 0.00$, $\epsilon_{\rm flux} = 0.10$; fast shock `conv_sig5_S2e4_1024` $\Delta s = 0.809$ vs. RH $0.605$, $\epsilon_{B_n} = 0.00$, $M_f: 2.73 \to 0.60$) are independently verified in `verify.py` Module 6c, yet **strict planar RH shocks account for only**:
  - $\sigma = 10, S = 2\times 10^4$: $f_{\rm st}^{(S/K/Q)} = \mathbf{1.08\% / 0.45\% / 0.74\%}$ ($1024\times 192$) and $\mathbf{1.57\% / 0.31\% / 0.55\%}$ ($1536\times 288$; moderate $3.55\%$).
  - $\sigma = 5, S = 2\times 10^4$: $\mathbf{1.31\% / 1.71\% / 2.34\%}$ ($1024\times 192$), $\mathbf{1.75\% / 0.40\% / 0.54\%}$ ($1536\times 288$; moderate $6.89\%$), and $\mathbf{6.72\% / 1.64\% / 2.96\%}$ in open-$x$ (`sig5_S2e4_openx_1024`; moderate $13.05\%$).
  - $\sigma = 2, S = 2\times 10^4$: $\mathbf{2.19\% / 1.01\% / 1.32\%}$ (moderate $9.54\%$).
  - $\sigma = 10, S = 4\times 10^4$: $\mathbf{1.91\% / 0.37\% / 0.63\%}$ (moderate $3.16\%$).
- Including **all curved 2D shock zones** via the zero-leakage local-$K$ partition still keeps total shock heating strictly subdominant: `FAST_non` peaks at $27.5\text{--}28.0\%$ gross ($17.4\text{--}19.2\%$ net of co-located numerical EM dissipation) at $\sigma = 2\text{--}5$ and falls to $21.9\text{--}22.2\%$ ($11.9\text{--}12.8\%$ net) at $\sigma = 10$ and $17.7\%$ ($9.0\%$ net) at $\sigma = 20$, while `SLOW_non` is $2\text{--}9\%$ ($12.8\%$ at $S = 4\times 10^4$).
- **Revised scientific conclusion:** The shock-dominance claim at $\sigma \approx 1.5\text{--}2, S = 2\times 10^4$ is **overturned and withdrawn**; shocks do **not** dominate irreversible heating in uniform-$\eta$ single-fluid RRMHD for $S \le 2\times 10^4$ (up to $\sigma = 20$).

---

## Response to Reviewer Request 2: Grid convergence over the same reconnection stage, or withdraw convergence claim and $\sigma \approx 1.5\text{--}2$ threshold

**What failed previously:**
- The prior $1536\times 288$ run crashed at $t = 3.36\,t_A$ ($\Phi \approx 0.31$), had a time-averaged $f_{\rm st}^{(S)} = 38.4\%$ vs. $50.5\%$ at $1024\times 192$, and claimed convergence (`50.2% vs. 50.5%`) from a single snapshot ($t = 3.10\,t_A$) without matching the reconnected-flux window across resolutions.

**Fixes implemented and withdrawal:**
- We ran **NaN-free** 3-level convergence ladders ($512\times 96 \to 1024\times 192 \to 1536\times 288$) at both $(\sigma = 10, S = 2\times 10^4)$ and $(\sigma = 5, S = 2\times 10^4)$, plus a 2-level resolved control at $(\sigma = 5, S = 5\times 10^3)$, all reaching $\Phi_{\rm rec}/\Phi_{\rm avail} \ge 0.58$ and compared strictly over the **identical reconnected-flux stage $\Phi_{\rm rec}/\Phi_{\rm avail} \in [0.15, 0.55]$** (and cumulative $[0, 0.55]$):
  - **Ladder A ($\sigma = 10, S = 2\times 10^4$):**
    - $Q_{\rm num}/|\Delta E_{\rm EM}|$: $27.6\% \to 23.2\% \to \mathbf{16.9\%}$
    - $Q_{\rm Ohm}/|\Delta E_{\rm EM}|$: $13.7\% \to 26.2\% \to \mathbf{36.7\%}$
    - $f_{\rm nonOhm}^{(K)}$ (window / cum): $79.1\% / 71.9\% \to 63.1\% / 52.0\% \to \mathbf{48.1\% / 35.5\%}$
    - Local-$K$ `O / FAST(net) / CS_non / SLOW`: `19.0 / 25.8(10.4) / 50.0 / 5.0%` $\to$ `37.7 / 21.9(11.9) / 33.1 / 8.7%` $\to$ **`48.7 / 22.2(12.8) / 23.3 / 8.4%`**
  - **Ladder B ($\sigma = 5, S = 2\times 10^4$):**
    - $Q_{\rm num}/|\Delta E_{\rm EM}|$: $27.5\% \to 18.1\% \to \mathbf{13.3\%}$
    - $Q_{\rm Ohm}/|\Delta E_{\rm EM}|$: $14.4\% \to 24.1\% \to \mathbf{34.7\%}$
    - $f_{\rm nonOhm}^{(K)}$ (window / cum): $80.4\% / 73.2\% \to 64.3\% / 53.7\% \to \mathbf{48.3\% / 36.3\%}$
    - Local-$K$ `O / FAST(net) / CS_non / SLOW`: `18.3 / 31.2(19.7) / 43.6 / 6.0%` $\to$ `36.3 / 28.0(17.4) / 31.2 / 4.4%` $\to$ **`49.5 / 25.9(17.2) / 20.7 / 5.2%`**
  - **Ladder C ($\sigma = 5, S = 5\times 10^3$, resolved control):**
    - $Q_{\rm num}$: $9.7\% \to \mathbf{1.9\%}$; $Q_{\rm Ohm}$: $47.3\% \to \mathbf{81.9\%}$; $f_{\rm nonOhm}^{(K)}$: $33.6\% \to \mathbf{-1.7\%}$; local-$K$ `O`: $62.8\% \to \mathbf{103.1\%}$.
- **Explicit withdrawal:** Because $Q_{\rm num}/|\Delta E_{\rm EM}| = 13.3\text{--}16.9\%$ and unresolved current-sheet dissipation `CS_non` $= 20.7\text{--}23.3\%$ remain nonzero even at $1536\times 288$, **we explicitly withdraw the previous grid-convergence claim and the $\sigma \approx 1.5\text{--}2$ shock-dominance threshold**. Crucially, the matched-$\Phi$ convergence direction is monotonically *away* from shock dominance: even the absolute global upper bound $f_{\rm nonOhm}^{(K)}$ (all shocks + all residual numerical dissipation) drops below $50\%$ at $1536\times 288$ ($48.1\%$ / $48.3\%$ window; $35.5\%$ / $36.3\%$ cumulative), ruling out shock dominance at $S \le 2\times 10^4$.

---

## Response to Reviewer Request 3: Include the 2D solver, shock detector, and per-run outputs in submission materials

**What failed previously:**
- The prior submission contained only `SOLUTION.md` and `verify.py`, with 2D sweep table values hardcoded into `verify.py` rather than loaded from per-run outputs or produced by included 2D code.

**Materials added to `/workspace/submission/PC-005931/`:**
1. `rrmhd2d.py`: Complete 2D shock-capturing antiparallel RRMHD finite-volume solver (WENO5-Z + positivity fallback, split fluid-HLL + upwind Maxwell fluxes, staggered CT, GSA IMEX-SSP2(3,3,2), pure NumPy/SciPy with optional Numba acceleration).
2. `shock_detector.py`: Jump-normalized 6-invariant relativistic MHD Rankine–Hugoniot solver (`solve_exact_rmhd_rh_from_upstream`), strict verifier (`evaluate_rh_jump_strict`), and 2D adaptive ridge detector (`detect_shocks_2d`).
3. `run_sim.py`: Reproducible 2D Harris-sheet reconnection simulation driver generating time-series history and snapshots for any $(\sigma, S, \Theta_0, n_x, n_y, \text{bc}_x)$.
4. `analyze_run.py`: Post-processing script computing matched-$\Phi$ global budgets, strict and moderate RH shock budgets with exported raw 7-field crossing states, and zero-leakage finite-volume local-$K$ spatial partitions.
5. `outputs/*.json`: All **20 per-run output JSON files** backing Tables 1–3 (`conv_sig5_S5e3_{512,1024}`, `conv_sig5_S2e4_{512,1024,1536}`, `conv_sig10_S2e4_{512,1536}`, `sig{0p2,0p5,1,2,20}_S2e4_1024`, `sig10_S{2e3,5e3,1e4,2e4,4e4}_1024`, `sig10_S2e4_Th{0p02,1p0}_1024`, and `sig5_S2e4_openx_1024`), containing full matched-$\Phi$ and cumulative budgets, checkpoints, strict/moderate shock summaries, 110 raw 7-field shock crossings, local-$K$ partitions, and compact time histories.
6. `verify.py`: Rewritten with zero hardcoded sweep-table assertions; loads all 20 `outputs/*.json` files dynamically, independently re-verifies every stored raw 2D shock crossing through `shock_detector.py`, runs live pure-NumPy 2D solver benchmarks (`use_numba=False`), and executes in **19.25 s** using strictly Python 3 stdlib + `numpy` + `scipy` (no `numba`, no network).

---

## Additional Technical & Bibliographic Fixes

- **Analytic parity temperature typo fixed:** Previous `verify.py` asserted `Theta0_eq ≈ 4.2914`; corrected to the closed-form value $[(2048/27)^{1/3} - 4]^{-1} = 4.290566$ (`4.2906`).
- **Implicit Ohm floor-fallback current fix (`rrmhd2d.py`):** Fixed a rare rarefaction floor edge case where returning an impulse current `(Ez_star - Ez)/lam` instead of the physical comoving electric field $\Gamma(E_z + v_x B_y - v_y B_x)$ could spike diagnostic $\eta J_z^2$ on a single cell, and capped $v^2 \le 0.9999$ with `p_floor = 1e-4 * Theta0` so all 20 simulations complete cleanly with zero NaNs.
- **Switch-off boundary continuity (`shock_detector.py`):** Added near-switch-off boundary matching ($M_{A1} \le 1.05$, $|B_{t2}'| \le 0.15|B_{t1}'|$) so exact switch-off slow shocks with $M_{A1} = 1.00\text{--}1.02$ are not misclassified as intermediate, improving 2D slow-shock calibration error to $0.71\%$.
- **Verified bibliography (`SOLUTION.md` `## Sources`):** Corrected the author list of Bugli et al. (2025, `arXiv:2410.20924`, restoring `G. Bodo` and removing erroneously listed `E. Puzzoni`), corrected the author initial and title of Pradhan, H., Makwana, K. D., & Ripperda, B. (2025, `arXiv:2506.16227`), and restricted `## Sources` strictly to the 12 directly downloaded and inspected papers (removing four unopened entries).
