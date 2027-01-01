# Revision Summary for PC-007923 (GitHub Issue #13068)

This revision addresses every reviewer request on Issue #13068 (`pc-intake:revision-1`) thoroughly, replaces all hard-coded table checks with full simulation/rigidity scripts and raw per-run outputs (799 independent runs across 2D and 3D), honestly restates the 2D rigidity-percolation conclusion on the iteratively pruned $z \ge 2$ backbone defined by the problem, provides overlap-free FIRE-initialized multi-seed matched monodisperse controls (`mono_exact` and `mono`) at every stiffness ($k_n/\tilde{\sigma} \in \{80, 320\}$) and friction ($\mu \in \{0.2, 0.5, 100\}$), and recalibrates `## Claim` from `full solution` to **`partial result`** to reflect finite-$N$ ($N \le 800$ in 2D, $N \le 550$ in 3D) and finite-stiffness ($k_n/\tilde{\sigma} \le 320$) scope transparently.

---

## Response to Reviewer Request #1
> *Please add to the materials the simulation and rigidity-analysis scripts and the per-run outputs (with seeds, strain reached and arrest flag) behind Tables 1 and 2 and Section 4; at present verify.py hard-codes the table values in Suite 4 and its live runs are too small to reproduce them.*

### Changes Made
1. **Added full simulation, rigidity-analysis, and production runner scripts** in `/workspace/submission/PC-007923/`:
   - `rigidity.py`: Pure stdlib + `numpy` + `scipy` module implementing iterative $z \ge 2$ pruning, exact $(3,3)$ pebble game, Lees–Edwards periodic winding homology, exact 2D/3D contact-scaled constraint and static-equilibrium matrices ($\mathbf{R}_{2D}, \mathbf{R}_{\mathrm{cc}}, \mathbf{R}_{\mathrm{iso}}, \mathbf{Q}_{\mathrm{eq}}$), exact LAPACK `dsyevr` subset eigensolver (with spectral-gap verification and dense SVD fallback), $|\psi_6|/|\Psi_6|$ (2D) & $Q_6$ (3D) order parameters, and all size-distribution generators.
   - `lfdem.py`: Full Backward-Euler tangential-stabilized unequal-sphere 2D & 3D LF-DEM simulator with 6-stage FIRE overlap-free initialization (`init_positions_fire`), offering both a pure-NumPy/SciPy LAPACK Cholesky reference path (`PC7923_DISABLE_NUMBA=1`) and a Numba-JIT PCG acceleration path (verified identical to $< 1.2\times 10^{-9}$ over 50 steps).
   - `run_production.py`: Standalone CLI reproducing any individual trajectory (`--single`) or full CSV dataset (`--reproduce-csv`).
2. **Added complete raw per-run datasets** in `/workspace/submission/PC-007923/data/`:
   - `data/runs_2d.csv` (**502 per-run records**: 300 `rig_sweep`, 178 `jam_ensemble`, 24 $N=800$ `finite_size`; 165 arrested runs). Every row records `run_id`, `dist`, `N`, `phi`, `mu`, `k_n_over_sigma`, `seed`, `role`, `init_max_ov`, `steps`, `strain_reached`, `arrested`, `eta_r`, `max_ov`, `order_loc`, `order_glob`, and all backbone/rigid-cluster/sliding observables (`Zc_z2`, `Zc_z2_cond_sp`, `Zc_rig`, `Ci_2`, `fl_2`, `fl_2_cond_sp`, `f_nonrig_cond_sp`, `f_comp_subsaut`, `f_bb`, `v_bb`, `fmSS/fmLS/fmLL`).
   - `data/runs_3d.csv` (**297 per-run records**: 134 `rig_sweep`, 151 `jam_ensemble`, 12 $N=550$ `finite_size`; 141 arrested runs). Every row records `seed`, `init_max_ov`, `strain_reached`, `arrested`, `eta_r`, `max_ov`, `order_glob` ($Q_6$), `Zc1`, `Zc2`, `CiCC`, `CiIso`, `fh2`, `Z1Rg`, `br`, `spC`, `spIso`, `p_z2_large`, `frac_hinges_below_saut`, `f_bb`, `v_bb`, `fmSS/fmLS/fmLL`.
3. **Eliminated ALL hard-coded table values from `verify.py`:**
   - Suites 3 and 4 of `verify.py` now load `data/runs_2d.csv` and `data/runs_3d.csv` directly and recompute every entry of Tables 1 & 2 (means $\pm$ SEM over seeds, arrest counts, $\phi_{\mathrm{rig}}$ interpolations), the 2D $z \ge 2$ floppy-complement regression ($n = 74$), the 3D $C_{\mathrm{ind,cc}}/3$ vs $f_{\mathrm{hinge}}$ regressions ($n = 131$ runs and 32 group means), finite-size checks, and all 9 out-of-sample Sauter/SPT MAEs from scratch.
   - Suite 1 retains exact algebraic/topological theorem checks; Suite 2 runs 7 live pure-NumPy/SciPy LF-DEM simulations (3 in 2D, 4 in 3D, all arresting from overlap-free FIRE starts, with `PC7923_DISABLE_NUMBA=1` enforced). Total runtime from `/tmp`: **16.5 s** (exit code `0`).
4. **Corrected contact-force documentation in `SOLUTION.md` Derivation §1** so every equation matches `lfdem.py` verbatim ($F_n = k_n(-h_{ij}) = \frac{2 k_n}{a_i+a_j}\delta_{ij}$, $k_{t,\mathrm{eff}} = \frac{2 k_t}{a_i+a_j}$, contact lever arms $a_i, a_j$ in dynamics and $r_{c,i}, r_{c,j}$ in exact constraint matrices) and noted exact Monti *et al.* (2022) $z_i < 3$ pruning convention.

---

## Response to Reviewer Request #2
> *Please answer the 2D question at rigidity percolation on the iteratively pruned backbone that the problem defines: Table 1 gives 2.987 (mono) down to 2.842 (bidi_8_fs10) there, while the size-independent values are for the pebble-game rigid cluster, so either justify that substitution or restate the conclusion.*

### Changes Made
- **Restated the 2D conclusion honestly rather than substituting the pebble-game rigid cluster $\mathcal{R}$ for $G_{\mathrm{bb}}$:**
  - **At $\phi_{\mathrm{rig}}$ on the iteratively pruned $z \ge 2$ backbone $G_{\mathrm{bb}}$ literally defined by the problem: NO when contacts can slide ($\mu < \infty$).** We now report both the unconditional $Z_{\mathrm{corr},z\ge 2}^{\mathrm{rig}}$ and the spanning-conditioned $Z_{\mathrm{corr},z\ge 2}^{\mathrm{sp}}$ alongside $Z_{\mathrm{corr,rig}}^{\mathrm{PG}}$ for every distribution, friction coefficient, and stiffness.
  - **Exact mechanism proved algebraically (Suite 1B) and confirmed across 74 spanning transition runs (Suite 3A):** While a sticking $z_i = 2$ disk in 2D adds 4 constraints on 3 DOFs ($+1$ redundant, locking rigidly into $\mathcal{R}$), sliding contacts turn $z_i = 2$ disks (2 constraints on 3 DOFs, $+1$ internal floppy mode) and 2-disk small-disk pore bridges with $\ge 1$ sliding contact into **unpruned floppy $z \ge 2$ subgraphs** ($V_{\mathrm{bb}}\setminus\mathcal{R}$). In broad bidisperse mixtures (`bidi_4_fs15/30`, `bidi_6_fs20`, `bidi_8_fs10`), **$87\text{--}97\%$** of this non-rigid complement consists of sub-Sauter disks ($a < 0.65\,a_{\mathrm{Sauter}}$).
  - Consequently, the depression on $G_{\mathrm{bb}}$ is **absent/minimal when sliding is suppressed ($\mu = 100$)**, **systematic at $\mu = 0.5$** (surviving both $4\times$ stiffness $k_n/\tilde{\sigma} = 320$ and $N = 800$), and **amplified at $\mu = 0.2$**. Across all $n = 74$ transition-window runs ($0.25 \le P_{\mathrm{span}} \le 0.90$), $Z_{\mathrm{corr},z\ge 2}^{\mathrm{sp}} = 3.0758 - 1.2184\,f_{\mathrm{floppy}}^{\mathrm{sp}}$ ($R^2 = 0.8171$); restoring $+f_{\mathrm{floppy}}^{\mathrm{sp}}$ cuts cross-distribution std by $54.3\%$ ($0.0730 \to 0.0334$) and matches $Z_{\mathrm{corr,rig}}^{\mathrm{PG}} = 3.058 \pm 0.036$.
  - **On the $(3,3)$ pebble-game spanning rigid cluster $\mathcal{R}$:** YES — removing the floppy sub-Sauter complement $V_{\mathrm{bb}}\setminus\mathcal{R}$ (up to $31\text{--}36\%$ of $G_{\mathrm{bb}}$) recovers size-independence across all 13 distributions, $\mu$, and stiffnesses.

### Old vs. New 2D Rigidity-Percolation Numbers ($z \ge 2$ Backbone vs. PG Rigid Cluster $\mathcal{R}$)

| Regime & Dist | Old $Z_{\mathrm{corr},z\ge 2}^{\mathrm{rig}}$ (1 seed) | Old $Z_{\mathrm{corr,rig}}^{\mathrm{PG}}$ | New $Z_{\mathrm{corr},z\ge 2}^{\mathrm{rig}}$ (3 seeds) | New $Z_{\mathrm{corr},z\ge 2}^{\mathrm{sp}}$ (spanning) | New $Z_{\mathrm{corr,rig}}^{\mathrm{PG}}$ | New $f_{\mathrm{fl}}^{\mathrm{sp}}$ | New $f_{\mathrm{sub}}(V_{\mathrm{bb}}\setminus\mathcal{R})$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| $k_n/\sigma=80, \mu=0.5$ `mono_exact` | *(not run)* | *(not run)* | $2.989 \pm 0.041$ | $3.069 \pm 0.031$ | $3.094 \pm 0.034$ | 0.026 | 0.00 |
| $k_n/\sigma=80, \mu=0.5$ `mono` | 2.987 | 3.087 | $2.961 \pm 0.059$ | $3.068 \pm 0.044$ | $3.088 \pm 0.041$ | 0.029 | 0.00 |
| $k_n/\sigma=80, \mu=0.5$ `bidi_6_fs20` | 2.877 | 3.080 | $2.847 \pm 0.024$ | $2.916 \pm 0.006$ | $3.068 \pm 0.018$ | 0.147 | 0.97 |
| $k_n/\sigma=80, \mu=0.5$ `bidi_8_fs10` | 2.842 | 3.061 | $2.825 \pm 0.048$ | $2.888 \pm 0.022$ | $3.044 \pm 0.018$ | 0.160 | 0.89 |
| $k_n/\sigma=320, \mu=0.5$ `mono_exact` | *(not run)* | *(not run)* | $2.996 \pm 0.033$ | $3.086 \pm 0.047$ | $3.093 \pm 0.046$ | 0.013 | 0.00 |
| $k_n/\sigma=320, \mu=0.5$ `mono` | *(not run)* | *(not run)* | $2.986 \pm 0.052$ | $3.085 \pm 0.029$ | $3.096 \pm 0.026$ | 0.019 | 0.00 |
| $k_n/\sigma=320, \mu=0.5$ `bidi_8_fs10` | *(not run)* | *(not run)* | $2.825 \pm 0.030$ | $2.907 \pm 0.011$ | $3.013 \pm 0.016$ | 0.131 | 0.89 |
| $k_n/\sigma=80, \mu=0.2$ `mono` | *(not run)* | *(not run)* | $2.954 \pm 0.074$ | $3.097 \pm 0.066$ | $3.116 \pm 0.061$ | 0.036 | 0.00 |
| $k_n/\sigma=80, \mu=0.2$ `bidi_8_fs10` | *(not run)* | *(not run)* | $2.676 \pm 0.089$ | $2.802 \pm 0.017$ | $3.070 \pm 0.014$ | 0.263 | 0.87 |
| $k_n/\sigma=80, \mu=100$ `mono` | *(not run)* | *(not run)* | $2.972 \pm 0.008$ | $3.030 \pm 0.006$ | $3.033 \pm 0.006$ | 0.010 | 0.00 |
| $k_n/\sigma=80, \mu=100$ `bidi_8_fs10` | *(not run)* | *(not run)* | $2.955 \pm 0.014$ | $2.986 \pm 0.025$ | $3.044 \pm 0.014$ | 0.067 | 0.80 |
| $N=800, \mu=0.5$ `mono` vs `bidi_8_fs10` | *(not run)* | *(not run)* | $2.958 \pm 0.010$ vs $2.787 \pm 0.036$ | $3.011$ vs $2.905 \pm 0.036$ | $3.039$ vs $3.052 \pm 0.018$ | 0.027 vs 0.147 | 0.00 vs 0.89 |

---

## Response to Reviewer Request #3
> *Please compare each broad distribution with a monodisperse run at the same stiffness, friction and arrest criterion, with error bars over seeds; Sections 4.1 and 4.2 report no monodisperse run at k_n/sigma = 320, and in 3D at mu = 0.5 the pl_lam4_a0.5 raw value (at least about 4.23) lies above that of bidi_1.4 (4.187).*

### Changes Made
1. **Added matched `mono_exact` ($\lambda = 1.00$) AND `mono` ($\lambda = 1.10$) ensembles at EVERY stiffness ($k_n/\tilde{\sigma} = 80$ AND $320$) and EVERY friction ($\mu = 0.2, 0.5, 100$)** in both 2D and 3D, with 3–8 independent seeds per state, identical shear-jamming arrest criterion ($\dot{\gamma} < 10^{-3}$, i.e., $\eta_r > 2.5\times 10^4$, sustained for 150 steps), and explicit crystallization diagnostics ($|\psi_6|, |\Psi_6|$ in 2D; $Q_6$ in 3D).
   - In 3D, `mono_exact` and `mono` remain completely amorphous ($Q_6 \le 0.069$) across all $\mu$ and $k_n/\tilde{\sigma}$.
   - In 2D, `mono_exact` crystallizes under shear at $\mu = 0.2$ ($|\psi_6| = 0.80\text{--}0.90$, $1/5$ arrested) and develops elevated hexatic order at $\mu = 0.5$ ($|\psi_6| = 0.78$), which is reported transparently alongside `mono` ($\lambda = 1.10$) and `bidi_1.4`.
2. **Diagnosed and resolved the prior 3D $k_n/\tilde{\sigma} = 320, \mu = 0.5$ `pl_lam4_a0.5` anomaly:**
   - The previous submission initialized dense packings with a crude 450-step Euler overlap relaxation leaving $3\text{--}11\%$ initial overlaps at $\gamma = 0$, ran single seeds at $k_n/\tilde{\sigma} = 320$, lacked monodisperse controls at $k_n/\tilde{\sigma} = 320$, and compared non-arrested `bidi_1.4` against arrested `pl_lam4_a0.5`.
   - With staged-inflation FIRE initialization (`init_max_ov < 1e-4`), identical arrest criterion, and 4–5 arrested independent seeds per distribution, the 3D $k_n/\tilde{\sigma} = 320, \mu = 0.5$ ordering is now strictly monotonic and statistically decisive: `pl_lam4_a0.5` ($4.130 \pm 0.032$) lies **$4.4\sigma$ below `mono`** and **$3.0\sigma$ below `bidi_1.4`**, while `bidi_3_fs25` ($3.949 \pm 0.046$) and `bidi_4_fs20` ($3.946 \pm 0.091$) drop strictly below $4.00$.

### Old vs. New Key Numbers (High-Stiffness $k_n/\tilde{\sigma} = 320$ & Global Fits)

| Observable / Distribution | Old Submission (1 seed, no `mono` at $k_n/\sigma=320$) | New Submission (Multi-Seed Mean $\pm$ SEM, FIRE Init, Matched Arrest) |
|---|---|---|
| **2D $k_n/\sigma=320, \mu=0.5$ Jammed $Z_{\mathrm{corr},z\ge 2}^J$ / $Z_{\mathrm{corr,rig}}^J$:** | | |
| `mono_exact` | *(not run)* | $3.218 \pm 0.015$ / $3.220 \pm 0.016$ (5/8 arr) |
| `mono` | *(not run)* | $3.193 \pm 0.017$ / $3.194 \pm 0.017$ (5/5 arr) |
| `bidi_1.4` | 3.099 / 3.104 (not arr, $\eta_r = 5596$) | $3.178 \pm 0.018$ / $3.181 \pm 0.018$ (5/5 arr) |
| `bidi_4_fs15` | 3.073 / 3.089 (1 seed) | $3.130 \pm 0.011$ / $3.142 \pm 0.010$ (5/5 arr) |
| `pl_lam6_a0.5` | 3.103 / 3.118 (1 seed) | $3.147 \pm 0.006$ / $3.156 \pm 0.005$ (5/5 arr) |
| `bidi_6_fs20` / `bidi_8_fs10` | *(not run)* | $3.071 \pm 0.049$ / $3.167 \pm 0.031$ and $3.123 \pm 0.033$ / $3.171 \pm 0.038$ (5/5 arr) |
| **3D $k_n/\sigma=320, \mu=0.5$ Jammed $Z_{\mathrm{corr}}^{(1),J}$ ($f_h^J$):** | | |
| `mono_exact` | *(not run)* | $4.302 \pm 0.018$ ($f_h = 0.046$, 5/5 arr, $Q_6 = 0.060$) |
| `mono` | *(not run)* | $4.277 \pm 0.011$ ($f_h = 0.045$, 5/5 arr, $Q_6 = 0.050$) |
| `bidi_1.4` | 4.187 ($f_h = 0.062$, 1 seed) | $4.227 \pm 0.007$ ($f_h = 0.070$, 4/5 arr, $Q_6 = 0.040$) |
| `pl_lam4_a0.5` | $\approx 4.231$ ($f_h = 0.095$, **above `bidi_1.4`**) | **$4.130 \pm 0.032$** ($f_h = 0.115$, 5/5 arr; **$4.4\sigma$ below `mono`, $3.0\sigma$ below `bidi_1.4`**) |
| `bidi_3_fs25` | 4.098 ($f_h = 0.185$, 1 seed) | **$3.949 \pm 0.046 < 4.00$** ($f_h = 0.251$, 5/5 arr; $7.0\sigma$ below `mono`) |
| `bidi_4_fs20` | *(not run)* | **$3.946 \pm 0.091 < 4.00$** ($f_h = 0.272$, 4/5 arr) |
| **3D $k_n/\sigma=320, \mu=100$ Jammed $Z_{\mathrm{corr}}^{(1),J}$ ($Z_{\mathrm{corr}}^{(1)}+\frac{2}{3}f_h$):** | | |
| `mono_exact` / `mono` | *(not run)* | $4.137 \pm 0.016$ ($4.196$) / $4.091 \pm 0.020$ ($4.157$) |
| `bidi_1.4` | 3.943 (4.034, 1 seed) | $4.080 \pm 0.011$ ($4.157$, 3/4 arr) |
| `pl_lam4_a0.5` | *(not run)* | $4.030 \pm 0.006$ ($4.158$, 3/4 arr) |
| `bidi_3_fs25` | 3.773 (4.008, 1 seed) | **$3.899 \pm 0.036 < 4.00$** ($4.109$, 4/5 arr) |
| **3D Global Hinge Regression ($C_{\mathrm{ind,cc}}/3$ vs $f_{\mathrm{hinge}}$):** | $3.9929 - 0.8871\,f_h$ ($R^2 = 0.9305$, $n=16$ single runs) | Per-run: $4.0016 - 0.9901\,f_h$ ($R^2 = 0.8746$, $n=131$); Group-mean: $3.9988 - 0.9501\,f_h$ ($R^2 = 0.8960$, 32 groups) |
| **Zero-Fit Sauter OOS $\mathrm{MAE}(\phi_{\mathrm{bb}}/\phi)$ ($k_n/\sigma=80, \mu=0.5$):** | 2D: $0.0086$ ($n=11$); 3D: $0.0155$ ($n=9$) | 2D: $0.0082$ ($n=11$); 3D: $0.0158$ ($n=9$); stiff $k_n/\sigma=320$: 2D $0.0148$, 3D $0.0195$ |
