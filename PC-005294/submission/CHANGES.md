# Revision Summary for PC-005294 (Issue #12919)

This revision addresses all three reviewer requests on Issue `#12919` (`pc-intake:revision-1`), updates all dependent equations and numerical values in `SOLUTION.md` and `verify.py`, adds the full runnable 3D and 2D simulation suites (`run_3d_suite.py`, `run_2d_suite.py`) together with their raw per-run outputs (`sim_data/sim_3d_runs.json`, `sim_data/sim_2d_runs.json`), and cleans up `## Sources` to list only sources directly opened and verified.

---

## Response to Reviewer Request 1: Correct Eq. (11), Update All Dependent Numbers, and Add Numerical Checks for Both Ordinary and SWAP Cases

- **Root cause:** In the previous submission (`SOLUTION.md` Eq. (11) and `verify.py` line 310), substituting $O_1 = 1 - 2\Delta^2 + O(\Delta^3)$ and $O_2 = 1 - 3\Delta^2 + O(\Delta^3)$ into the BMCSL EOS Eq. (4) mis-simplified the numerator $6\phi(1-\phi) + 3\phi^2(3-\phi)$ as $3\phi(1 + 2\phi - \phi^2)$ instead of $3\phi(2 + \phi - \phi^2)$. Furthermore, `verify.py` only checked the finite difference of the SWAP branch, where the negative curvature terms ($O(-23)$) dwarfed the $O(0.08)$ error in the positive BMCSL term.
- **Correction made:**
  - Derived the explicit algebra in `SOLUTION.md` (Section `## Derivation`, subsection `2.3`, Eq. (11)):
    $$B(\phi) \equiv \frac{6\phi(1-\phi) + 3\phi^2(3-\phi)}{(1-\phi)^3} = \frac{3\phi(2 + \phi - \phi^2)}{(1-\phi)^3} = \frac{3\phi(2-\phi)(1+\phi)}{(1-\phi)^3}.$$
  - Updated `B_BMCSL_coeff(phi)` in `verify.py` and added **three** direct numerical checks in Sections 1 and 2:
    1. Direct finite-difference verification of $B(\phi)$ against Eq. (4) across $\phi\in\{0.40, 0.55, \phi_0, 0.70\}$ (`rel err < 1e-5`; $B(\phi_0)=97.3203$).
    2. Direct numerical finite-difference check of the **Ordinary growth case ($c_{\rm swap}=0$)** (`d2_ord_fd = +0.531921` vs exact `+0.531921`, `rel err = 2.53e-7`; vanishing linear slope $|d\phi_{\rm J}/d\Delta|_{0^+} < 10^{-3}$).
    3. Direct numerical finite-difference check of the **SWAP case** ($c_{\rm swap}=c_{\rm st}=9.0973$, $h_{\rm cage}=h_{\rm st}=0.1672$ from the genuinely published SWAP+TDOF curve; exact `-22.7380` vs FD `-22.5842`, `rel err = 0.676%`).
- **Exact Old vs New Numbers (at $\phi_0 = 0.645956$, $Z_0 = 40.4179$):**

| Quantity | Previous Issue #12919 | Revised Submission | Notes |
| :--- | :--- | :--- | :--- |
| Eq. (11) $B(\phi)$ | $\frac{3\phi(1 + 2\phi - \phi^2)}{(1-\phi)^3}$ | $\frac{3\phi(2 + \phi - \phi^2)}{(1-\phi)^3}$ | Exact expansion of Eq. (4) |
| $B(\phi_0)$ | `81.8603` | `97.3203` | Matches Eq. (4) FD to `< 1e-5` |
| Ordinary curvature $\left.d^2\phi_{\rm J}/d\Delta^2\right|_{0^+}$ | `+0.4474` | **`+0.531921`** | Matches FD `+0.531921` (`rel err = 2.53e-7`) |
| $c_{\rm crit}$ at previous $h_{\rm cage} = 0.1617$ | `0.3136` | **`0.3709`** | Matches reviewer's `~0.371` |
| $c_{\rm crit}$ at genuine published SWAP+TDOF $h_{\rm st} = 0.1672$ | — (used reconstructed `phi_so_pub`) | **`0.3826`** (`4.21%` of $c_{\rm st}=9.0973$) | Curvature sign reversal preserved |
| SWAP curvature $\left.d^2\phi_{\rm J}/d\Delta^2\right|_{0^+}$ | `-23.9209` (`fd = -23.6713`, at $c_{\rm so}, h_{\rm so}$) | **`-22.7380`** (`+0.5319 - 11.0869 - 12.1830`, `fd = -22.5842`, at $c_{\rm st}, h_{\rm st}$) | `rel err = 0.676%` |

---

## Response to Reviewer Request 2: Remove Reconstructed Published SWAP-Only Data and Test SWAP-Only vs SWAP+TDOF Independently

- **Verification against primary source:** We downloaded and read `manuscript-v2.tex` and `fig1.pdf` of Hoy (`arXiv:2506.16521`, Phys. Rev. E **112**, 045417, 2025). Sec. III.A confirms verbatim that independent SWAP-only runs are *"not shown in Fig. 1"*, and `fig1.pdf` contains only two curves (`phi_ord` and `phi_st`). The previous `verify.py` (lines 231–232) constructed `phi_so_pub = phi_st_pub / (1 + tdof_frac)` by piecewise-linearly interpolating percentages from Hoy's prose, making its `RMSE = 0.00053`, OOS `RMSE = 0.00122`, and claimed late-TDOF lift isolation circular.
- **Changes made:**
  1. **Completely removed `phi_so_pub`** and all back-calculated SWAP-only published RMSEs (`0.00053`, OOS `0.00122`, finite-$N_{\rm eff}$ `0.00055`, fitted $c_{\rm so}=9.2749, h_{\rm so}=0.1617$) from `SOLUTION.md` and `verify.py`.
  2. **Published `arXiv:2506.16521` evaluation restricted exclusively to Fig. 1 Ordinary and SWAP+TDOF:**
     - 2-parameter slow-SWAP limit on published SWAP+TDOF (51 pts): $c_{\rm st}=9.0973, h_{\rm st}=0.1672$, **`RMSE = 0.00069`** (max `0.192%`, $57\text{--}60\times$ lower than Anzivino23 `0.04064`, Vaibhav26 ePY `0.03923`, BMCSL iso-$Z$ `0.04136`).
     - Strict OOS on published SWAP+TDOF (train $\Delta\le 0.20 \to$ test $(0.20, 0.50]$): $c=9.6203, h_{\rm cage}=0.1516$, `train RMSE = 0.00033`, **`test RMSE = 0.00180`**, `pred(0.50) = 0.74457` vs published `0.74703` (residual `+0.00246` / `+0.33%`, noted transparently as consistent in sign and scale with Hoy's text remark rather than claimed as an independent SWAP-only validation).
     - Finite-$N_{\rm eff}$ Markov–Cage consistency check on published SWAP+TDOF ($N_{\rm eff}=4.26\times 10^5$, virial $h_{\rm step}=0.00846$): $c=9.2934, h_{\rm cage}=0.1629$, **`RMSE = 0.00063`**.
  3. **Independent SWAP-only vs SWAP+TDOF separation via genuine controlled 3D simulations (`run_3d_suite.py` $\to$ `sim_data/sim_3d_runs.json`):**
     - Added a dedicated, independent `s3_swap_only` simulation series (66 runs, 11 $\Delta\in[0,0.50]\times 6$ reps, seeds `20000..21005`) with separate RNG seeds from `s3_ord` (`10000..11005`) and `s3_swap_tdof` (`30000..31005`).
     - Directly demonstrates that **SWAP alone** produces the concave-down curvature reversal (`D=0: 0.63459 -> D=0.04: 0.65935 [+0.02476] -> D=0.23: 0.68629 -> D=0.50: 0.70565`, lift `+0.04366` over `s3_ord = 0.66199`), while late TDOF in independent `s3_swap_tdof` reduces rattlers by $\sim 90\%$ (`r1 = 0.874 -> rf = 0.087` at $\Delta=0.50$) and contributes a secondary lift to `0.71836` (`+0.01271` / `+1.80%` above independent `s3_swap_only`; `+0.01662` above its own Stage-1 `0.70174`) with final dispersity $\Delta_{\rm f}=0.4748$.

---

## Response to Reviewer Request 3: Add Runnable 3D and 2D Simulation Suites, Settings, Raw Outputs, and Dynamic Verification

- **Files added to `/workspace/submission/PC-005294/`:**
  1. `run_3d_suite.py`: Complete, self-contained 3D hard-sphere MC-growth + SWAP + TDOF simulation suite (NumPy/SciPy/Numba, deterministic `np.random.Generator` seeds, full $O(N^2)$ zero-overlap check). Rerun command:
     ```bash
     python3 run_3d_suite.py --workers 56 --output sim_data/sim_3d_runs.json
     ```
  2. `run_2d_suite.py`: Complete, self-contained 2D hard-ellipse MC-growth + SMC + BSMC + TDOF simulation suite using the exact Perram–Wertheim contact function $F(A,B,\mathbf{r})$ (NumPy/Numba, deterministic seeds, full $O(N^2)$ zero-overlap check). Rerun command:
     ```bash
     python3 run_2d_suite.py --workers 56 --output sim_data/sim_2d_runs.json
     ```
  3. `sim_data/sim_3d_runs.json`: Raw per-run outputs for all **584 independent 3D runs** across 16 series (expanded from 490 runs / 14 series by adding dedicated `s3_swap_only` [66 runs] and increasing partial-SWAP coverage), with complete algorithm metadata, series specs, seeds, final/Stage-1 moments, rattler fractions, dense $p_{\rm acc}$, and global $\min r_{ij}/\sigma_{ij} = 1.00000000$.
  4. `sim_data/sim_2d_runs.json`: Raw per-run outputs for all **333 independent 2D hard-ellipse runs** across 6 series ($\lambda\in\{1.4, 2.5\}\times\{\text{ord}, \text{smc\_tdof}, \text{bsmc\_tdof}\}$), with complete metadata, seeds, final moments, $S_{\rm loc}$, and global $\min\sqrt{F_{\rm PW}} = 1.00000000$.
- **Refactored `verify.py` (stdlib + `numpy` + `scipy` ONLY, no `numba`, no network, runtime `9.3 s`):**
  - Removed all hardcoded simulation summary tables (`sim_3d`, `sim_2d` inside `DATA`) from `verify.py`.
  - `verify.py` now loads `sim_data/sim_3d_runs.json` and `sim_data/sim_2d_runs.json` directly, verifies 1-to-1 seed correspondence against the recorded suite specs and global overlap-free integrity, dynamically aggregates all 16 3D series and 6 2D series, fits the models, and evaluates all out-of-sample transfers directly from the raw runs.
  - Added Section `[6]` to `verify.py`: a live pure-NumPy/SciPy miniature smoke test of both hard-particle simulation engines (3D $N=32$ ORD vs SWAP and 2D $N=16$ Perram–Wertheim ellipses, strictly zero overlaps) that runs inside the verification budget.
- **Updated Simulation Metrics (Old hardcoded summary $\to$ New raw-run computed values):**

| Simulation Diagnostic | Previous Issue #12919 (hardcoded) | Revised Submission (computed from `sim_data/*.json`) |
| :--- | :---: | :---: |
| Total 3D runs / series | `490` / `14` | **`584`** / **`16`** (`min_r = 1.00000000`) |
| 3D baseline $\phi_0$ / $Z_0$ | `0.63871` / `37.88` | **`0.63567`** / **`36.87`** |
| 3D virial $h_{\rm step}$ vs measured $p_{\rm acc}$ fit | `0.00904` vs `0.00889` (`1.69%`) | **`0.00929`** vs **`0.00915`** (**`1.61%`**) |
| 3D calibrated $(c_{\rm swap}, h_{\rm cage}, N_{\rm eff})$ | `(8.0462, 0.1811, 10641.6)` | **`(7.0908, 0.1888, 7894.8)`** |
| 3D OOS `s3_swap_tdof` Stage 1 ($\Delta\le 0.30$) | (was train set) | **`0.00154`** (independent OOS seeds) |
| 3D OOS `unif_swap` RMSE (0 extra params) | `0.00121` | **`0.00136`** |
| 3D OOS `s35_swap` RMSE (0 extra params) | `0.00237` | **`0.00203`** |
| 3D OOS `s3_pswap005` RMSE ($0.05 N_{\rm eff}$) | `0.00193` | **`0.00179`** |
| 3D OOS `s3_slow_swap` RMSE ($4 N_{\rm eff}$, $\Gamma_{\max}=10^{-4}$) | (not evaluated in old `verify.py`) | **`0.00235`** |
| 3D OOS `bin_swap` RMSE (collapse $\Delta\ge 0.08$) | `0.00704` | **`0.00740`** (err $\le 0.00138$ on $[0.08, 0.1667]$) |
| 3D `s3_tdof_only` 0p BMCSL (true $O_{\rm f}$ vs ignoring shift) | `0.00181` vs `0.00386` | **`0.00280`** vs **`0.00375`** (`-0.00000` vs `+0.00780` at $\Delta=0.50$) |
| 2D universal $k_{\rm nem}$ across 6 series (333 runs) | `0.1044 +/- 0.0063` | **`0.1065 +/- 0.0029`** (`S_RMSE = 0.0149--0.0200`) |
| 2D OOS `e25_ord` RMSE (0p transfer $\lambda=1.4\to 2.5$) | `0.00206` | **`0.00321`** (`0.372%`, exact peak `1.35`) |
| 2D OOS `e25_smc_tdof` RMSE (0p transfer $\lambda=1.4\to 2.5$) | `0.00361` | **`0.00290`** (`0.327%`, $\phi_{\max}=0.90770$) |
| 2D OOS `e25_bsmc_tdof` RMSE (0p transfer $\lambda=1.4\to 2.5$) | `0.00801` | **`0.00603`** (`0.676%`, $\phi_{\max}=0.90895$) |

---

## Additional Cleanups
- Removed three secondary references that were not directly opened (`1705.10156`, `1307.7004`, `2410.21439`/`2502.03354`) from `SOLUTION.md` `## Sources`, retaining exclusively the 7 primary sources downloaded and verified in full (`2506.16521`, `2605.30185`, `2409.19196`, `2305.19990`, `2610.20953`, `2301.09599`, `1801.03796`).
- Updated `## Comparison with known results` to reflect that Issue `#12919` is this submission under revision and to cite all revised curvature and RMSE numbers consistently.
