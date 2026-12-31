# Revision Summary for PC-001352 (Issue #14844 — Revision Round 1)

This revision addresses all three reviewer requests on Issue `#14844` (`OpenRSI-Foundation/physics-commons`) and upgrades the entire numerical study from single-branch annealing ($N \le 4900$) to an energy-certified **Variational Multi-Branch Ground-State (VGS)** production campaign extending through **$N = 10000$** ($L_{\mathrm{eff}} = 93.06\,a_0$, 842 $T \to 0$ FSS realizations + 60 finite-$T$ trajectories + 110 two-pin configurations + 96 $N = 2500$ pair-exclusion control runs + 60 static shear-modulus runs + 40 fluid-pin robustness runs).

**Recommended updated issue title** (reflecting the revised VGS threshold and honest Point 2 framing):
> `[PC-001352] Partial result: Strong pinning and loss of crystalline order in 2D dipolar colloids — T -> 0 solid threshold c* ≈ 0.91–1.03% (N = 2500–10000) and broad hexatic-glass window up to c_hex ≈ 4.4–4.7%`

---

## Response to Reviewer Request 1

> **Reviewer Request 1 (verbatim):** *"Please add the production simulation code and per-realization outputs behind Tables 1-3 of SOLUTION.md (verify.py Stage 4 only refits hard-coded values), and state the number of disorder realizations at each (N, c) and how uncertainties such as c* = 0.59 +/- 0.03% were computed."*

### Changes Made
1. **Added full self-contained production simulation codebase** in `/workspace/submission/PC-001352/`:
   - `sim_engine.py`: Numba-accelerated linked-cell Verlet shifted-force $1/r^3$ force kernel (verified to $\max|\Delta F| = 1.0 \times 10^{-14}$ vs $O(N^2)$), BAOAB Langevin integrator, SciPy L-BFGS-B $T = 0$ minimizer, VGS multi-branch annealing protocol (`min(B1, W[67->280], C[75->190])` guaranteeing $\Delta u = u_{\mathrm{VGS}} - u_{B1} \le 0$ and 0 clean-crystal defects), Voronoi topological defect classifier, and all-pairs radial correlation accumulator ($G_T(r), g_6(r)$).
   - `run_production_fss.py`: generates all five $T \to 0$ FSS archives (`N = 400, 1024, 2500, 4900, 10000`), the $T = 0$ static mechanical shear modulus archive (`N = 400`), and the equilibrated $\Gamma = 40$ dipolar-fluid pin robustness archive (`N = 1024`).
   - `run_finite_T.py`: generates the complete finite-$T$ $(c, \Gamma^{-1})$ phase-diagram archive (`N = 2500`, 10 concentrations $\times$ 9 couplings + $T = 0$).
   - `run_pair_defects.py`: generates the 110-configuration two-pin scan (`N = 480`) and the $N = 2500$ pin-pair exclusion-radius control experiment.
2. **Added all compact per-realization raw output archives** in `/workspace/submission/PC-001352/data/` (total archive size `< 1 MB`):
   - `fss_t0_N400.npz` (244 runs), `fss_t0_N1024.npz` (196 runs), `fss_t0_N2500.npz` (172 runs), `fss_t0_N4900.npz` (134 runs), `fss_t0_N10000.npz` (96 runs) — 842 total FSS realizations storing per-realization seeds, branch energies (`u_b1`, `u_w`, `u_c`, `u_best`), force convergence `fmax`, Voronoi defect counts, $|\Psi_6|^2$, and full shell-averaged radial profiles $G_T(r), g_6(r)$.
   - `finite_T_N2500.npz` (60 trajectories $\times$ 10 couplings including $T = 0$), `pair_and_exclusion.npz`, `shear_modulus_N400.npz` (60 runs), and `fluid_pins_N1024.npz` (40 runs).
3. **Eliminated all hardcoded summary arrays in `verify.py`**: `verify.py` (strictly Python 3 stdlib + `numpy` + `scipy` ONLY, asserting `"numba" not in sys.modules`) loads all raw `.npz` files from `./data/` relative to `verify.py` and recomputes every entry of Tables 1A, 1B, 2A, 2B, and 3, fixed-box $N = 10000$ window scaling, bootstrap uncertainties, shear modulus, fluid-pin robustness, and Point-3 audits directly from per-realization data.
4. **Explicitly stated exact realization counts $M(N, c)$ and uncertainty propagation** in `SOLUTION.md` (Derivation Sec. 3 and every table):
   - $M = 20$ ($N=400$), $M = 16$ ($N=1024$), $M = 14$ ($N=2500$), $M = 10\text{--}12$ ($N=4900$), $M = 8\text{--}10$ ($N=10000$) at each $c > 0$ ($M = 4$ at $c = 0$); $M = 6$ per $c$ in Table 3; $M = 12$ per $c$ for static shear modulus; $M = 10$ per $c$ for fluid-pin robustness; $M = 8$ per $(c, r_{\mathrm{excl}})$ for the exclusion-radius control.
   - Exact bootstrap methodology: $B = 2000$ nonparametric realization-level bootstrap resamples drawn with replacement independently at each $c$, recomputing the crossing concentration (or crossing temperature) via linear interpolation on each bootstrap replicate, reporting both $\pm 1\sigma$ (`ddof=1`) and `[16th, 84th]` percentile intervals. Also documented both PBC-safe typical $\bar{\eta}$ ($R_{\max} = 0.35\min(L_x, L_y)$, Table 1A) and full-window ensemble-averaged $\overline{G_T}, \overline{g_6}$ ($R_{\max} = 0.48\min(L_x, L_y)$, Table 1B), backed by an exact 2D periodic harmonic Green's function turnover calculation.

---

## Response to Reviewer Request 2

> **Reviewer Request 2 (verbatim):** *"Result item 3 says c*(L) vanishes as L -> infinity, but your data give c* = 0.59% at both N = 2500 and N = 4900, and 0.64, 0.60, 0.59% for the three largest windows in Derivation Section 3. Please present the limit as a theoretical expectation (Zeng-Leath-Fisher) rather than a result of these simulations, or add larger sizes showing a continued decrease."*

### Changes Made
1. **Added a larger fifth system size $N = 10000$** ($100 \times 100$, $L_{\mathrm{eff}} = 93.06\,a_0$, $R_{\max} = 30.3\,a_0$, 96 energy-certified VGS realizations) and re-ran all smaller sizes ($N = 400, 1024, 2500, 4900$) under the energy-certified VGS protocol.
2. **Reported the actual observed near-plateau honestly**: Across $N = 400 \to 1024 \to 2500$, $c^*(1/3)$ decreases by $>2\times$ ($2.14 \pm 0.17\% \to 1.43 \pm 0.13\% \to 0.93 \pm 0.10\%$), and then **plateaus within statistical error around $0.91\text{--}1.03\%$ across $N = 2500, 4900, 10000$** ($0.93 \pm 0.10\%$, $1.03 \pm 0.14\%$, $0.91 \pm 0.10\%$). Fixed-box observation windows inside $N = 10000$ show the same flattening ($1.22\% \to 1.14\% \to 0.99\% \to 0.94\% \to 0.91\% \to 0.91\% \to 0.92\%$ across $R_{\max} = 8 \to 40\,a_0$), while the stricter $c^*(1/6)$ continues to decrease monotonically ($0.60\% \to 0.26\%$ across windows; $1.37\% \to 0.28\%$ across $N = 400 \to 10000$).
3. **Reframed $c^*(L) \to 0$ strictly as a theoretical expectation**: Removed the claim that our simulations prove $c^*(L) \to 0$ as $L \to \infty$ and removed the empirical power-law fit $c^*(L) = 0.213\,(L_{\mathrm{eff}}/a_0)^{-0.862}$. `SOLUTION.md` (Result item 3 and Claim) now explicitly states that $c^*(L) \to 0$ as $L \to \infty$ is a **theoretical expectation (Zeng, Leath, and Fisher 1999; Carpentier and Le Doussal 1998)** whose ultra-slow logarithmic scaling cannot be separated from a mesoscopic plateau over $N \le 10^4$.

---

## Response to Reviewer Request 3

> **Reviewer Request 3 (verbatim):** *"Derivation Section 2 reports no defects for two pins at d = 2 to 16 a0, yet Result item 3 says pairs with d <=~ 2-3 a0 nucleate free dislocations. Please show pair configurations that do produce dislocations (for example at d < 2 a0), or withdraw this mechanism and the closed-form c*(L) law that rests on it."*

### Changes Made
1. **Executed an exhaustive 110-configuration two-pin defect scan** (`run_pair_defects.py`, $N = 480$, $d \in [0.525, 3.0]\,a_0$, $\theta \in \{0^\circ, 7.5^\circ, 15^\circ, 22.5^\circ, 30^\circ\}$, direct `B1` + 6-seed thermal annealing):
   - Found and tabulated **all 4 close-pair configurations at $d < 2\,a_0$** that spontaneously generate topological defects in their $T = 0$ ground state: $(1.50\,a_0, 0.0^\circ)$, $(1.50\,a_0, 7.5^\circ)$, $(1.20\,a_0, 30.0^\circ)$, and $(1.30\,a_0, 30.0^\circ)$ (exact coordinates, energies, and Voronoi topologies reported in Derivation Sec. 2; two live-verified in `verify.py` Stage 2).
   - Proved that **all 4 defective two-pin ground states are tightly bound, Burgers-neutral 5–7–5–7 quartets** (`[[5,5,7,7]]`), while **0/110** two-pin ground states contain isolated (free) 5–7 dislocations (every metastable `[5,7]+[5,7]` separated dipole lies $\ge +0.6368\,\varepsilon_0$ above the ground state).
2. **Executed an $N = 2500$ pin-pair exclusion-radius control experiment** ($r_{\mathrm{excl}} \in \{0.525, 2.0, 3.0, 4.0\}\,a_0$) and dislocation–pin proximity audit (`pair_and_exclusion.npz`):
   - Proved that eliminating 100% of pin pairs with $d < 2, 3, 4\,a_0$ does NOT suppress isolated free dislocations or restore translational order.
   - At $c = 0.015$ ($M = 8$ VGS runs per row, all $\Delta u < 0$), $n_{\mathrm{iso\,disl}}$ is $3.62 \pm 1.39$ ($r_{\mathrm{excl}} = 0.525\,a_0$, Horn) vs $2.50 \pm 1.07$ ($2.0\,a_0$), $3.62 \pm 1.91$ ($3.0\,a_0$), and $4.25 \pm 1.36$ ($4.0\,a_0$, $\eta_T = 0.707$); at $c = 0.022$, $n_{\mathrm{iso\,disl}}$ is $7.50 \pm 1.68$ ($0.525\,a_0$) vs $12.00 \pm 1.82$ ($2.0\,a_0$), $12.50 \pm 1.80$ ($3.0\,a_0$), and $4.88 \pm 2.47$ ($4.0\,a_0$, $\eta_T = 0.845$); in standard Horn pinning, $69\text{--}83\%$ of isolated 5–7 dislocations have $d_{12} \ge 2\,a_0$ ($\mathrm{median}\,d_{12} = 3.39\text{--}3.73\,a_0$).
3. **Explicitly withdrew the pair-nucleation mechanism and closed-form $c^*(L)$ law**: Removed the claim that close pin pairs ($d \lesssim 2\text{--}3\,a_0$) nucleate free dislocations and withdrew the closed-form formula $c^*(L) = A_\xi \frac{\ln(R_{\max}/r_0)}{3(R_{\max}-r_0)}$ ($A_\xi = 0.216\,a_0$). Replaced it with **collective multi-pin Larkin / Zeng–Leath–Fisher elastic-pinning unbinding**.

---

## Quantitative Comparison: Previous Submission vs Revised Submission

The upward shifts in $c^*$ and $c_{\mathrm{hex}}$ stem directly from replacing single-branch fast annealing (which trapped excess metastable thermal dislocations/disclinations with $u_{\mathrm{ann}} > u_{B1}$) with the energy-certified **VGS** protocol ($\Delta u = u_{\mathrm{VGS}} - u_{B1} \le 0$ on 100% of 842 realizations, 0 clean defects), together with PBC-safe typical radial fitting ($R_{\max} = 0.35\min(L_x, L_y)$). Notably, the revised $c^* \approx 0.91\text{--}1.03\%$ now sits naturally just above Deutschländer *et al.*'s highest experimental solid at $c = 0.83\%$.

| Quantity | Previous submission (Issue `#14844`) | Revised submission (VGS, PBC-safe typical) | Notes |
|:---|:---|:---|:---|
| $c^*(1/3)$ at $N = 400$ | $1.80 \pm 0.22\%$ ($M$ unstated) | $2.14 \pm 0.17\%$ ($M = 20$) | `[1.98, 2.30]%`; full-win ens: $2.20 \pm 0.20\%$ |
| $c^*(1/3)$ at $N = 1024$ | $1.11 \pm 0.11\%$ ($M$ unstated) | $1.43 \pm 0.13\%$ ($M = 16$) | `[1.28, 1.53]%`; full-win ens: $1.45 \pm 0.13\%$ |
| $c^*(1/3)$ at $N = 2500$ | $0.59 \pm 0.14\%$ ($M$ unstated) | $0.93 \pm 0.10\%$ ($M = 14$) | `[0.87, 1.06]%`; full-win ens: $0.96 \pm 0.14\%$ |
| $c^*(1/3)$ at $N = 4900$ | $0.59 \pm 0.03\%$ ($M$ unstated) | $1.03 \pm 0.14\%$ ($M = 10\text{--}12$) | `[0.87, 1.21]%`; full-win ens: $1.24 \pm 0.16\%$ |
| $c^*(1/3)$ at $N = 10000$ | *(not simulated)* | $0.91 \pm 0.10\%$ ($M = 8\text{--}10$) | `[0.85, 1.02]%`; full-win ens: $1.01 \pm 0.16\%$ |
| $c_{\mathrm{hex}}(\eta_6 = 1/4)$ ($N = 2500\text{--}10000$) | $2.49 \pm 0.11\%$ ($2500$), $2.74 \pm 0.34\%$ ($4900$) | $4.66 \pm 0.60\%$ ($2500$), $4.42 \pm 0.17\%$ ($4900$), $4.71 \pm 0.07\%$ ($10000$) | VGS eliminates quench-trapped disclinations; $c_{\mathrm{hex}}/c^* = 4.3\text{--}5.2\times$ |
| $L \to \infty$ claim for $c^*(L)$ | Claimed empirical power law $0.213\,L^{-0.862} \to 0$ | Near-plateau $0.91\text{--}1.03\%$ ($N=2500\text{--}10000$); $c^*(L)\to 0$ framed as ZLF theoretical expectation | Directly addresses Point 2 |
| Free-dislocation mechanism | Claimed close pairs ($d \lesssim 2\text{--}3\,a_0$) & closed-form $c^*(L)$ law ($A_\xi = 0.216$) | **Withdrawn**; 4 $d < 2\,a_0$ pairs produce bound quartets only (0/110 free disl.); collective multi-pin unbinding | Directly addresses Point 3 |
| Clean finite-$T$ ($N = 2500$, $r_c = 10\,a_{\mathrm{WS}}$) | $\Gamma_m = 60.7, \Gamma_i = 56.6$ (code absent) | $\Gamma_m = 66.8 \pm 1.2$, $\Gamma_i = 64.4 \pm 0.2$ ($M = 6$) | Exact shifted-force $r_c = 10\,a_{\mathrm{WS}}$; matches Horn MC shift vs $r_c = 8\,a_0$ |
| Static shear modulus $\mu_{\mathrm{mech}}/\mu_{\mathrm{sf}}$ ($N = 400$) | $0.993 \to 0.600$ ($0.5\% \to 8.0\%$) | $0.9915 \pm 0.0024 \to 0.6166 \pm 0.0193$ ($M = 12$) | Raw archive `shear_modulus_N400.npz` included |
| `## Sources` metadata fixes | Broken Sun 2021 HTML URL; Jami 2024 missing vol/page; Kapfer & Krauth 2015 listed | Working Sun 2021 DOI URL; Jami PRE **109**, L062101 (2024); only opened/verified sources listed | All 9 listed sources directly downloaded & verified |

---

## Verification

Executed cleanly from `/tmp` in isolated mode with Python 3 stdlib + `numpy` + `scipy` ONLY (`numba` asserted absent, `-I -W error`):
```bash
cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I -W error /workspace/submission/PC-001352/verify.py
```
Result: exit code `0`, zero warnings, runtime `35.65 s` (`< 5 min`).
