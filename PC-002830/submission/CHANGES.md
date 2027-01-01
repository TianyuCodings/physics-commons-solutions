# Revision Summary (`CHANGES.md`) — PC-002830 (Issue #12779)

This revision addresses every point raised in the review of GitHub issue `#12779` (`revision-1`), plus the automated `arXiv:2403.05988` title mismatch check, and upgrades the 3D Laplace solver, pressure marginalization, and literature comparison across `SOLUTION.md`, `verify.py`, `run_3d_convergence.py`, `convergence_3d_raw.json`, and `master_bounds_raw.json`.

---

## Reviewer Point 1: Short-Range Yukawa Comparison, Conversion & Retraction of Overclaimed New Exclusions

### Root Cause of the ~500× Discrepancy
- The algebraic unscreened symmetron-to-Yukawa conversion used previously is exact:
  $$\lambda_Y = \frac{\hbar c}{\sqrt{2}\,\mu_{\rm eff}}, \qquad \alpha_{\rm sym} = 2 M_{\rm Pl}^2 \frac{\mu_{\rm eff}^2}{\lambda M_s^4} \iff \lambda_{\max}^{\rm Yuk}(\mu, M_s) = \frac{2 M_{\rm Pl}^2 \mu_{\rm eff}^2}{\alpha_{\max}(\lambda_Y)\,M_s^4},$$
  with reduced Planck mass $M_{\rm Pl} = (8\pi G)^{-1/2} = 2.435323\times 10^{18}\text{ GeV}$ (cross-checked against `arXiv:1912.10015` Eq. (17) and our multi-layer PDE to $< 0.2\%$).
- Bimonte et al. (2021)'s own unscreened tail ($\lambda_{\max}^{\rm pl} = 9.20\times 10^7\,(M_s/\text{GeV})^{-4}$ at $\mu = 0.10\text{ eV}$ and $1.80\times 10^6\,(M_s/\text{GeV})^{-4}$ at $\mu = 1.00\text{ eV}$) indeed maps to $|\alpha| \le 1.29\times 10^9$ (plasma) / $6.71\times 10^9$ (MI) at $\lambda_Y = 1.395\,\mu\text{m}$ and $|\alpha| \le 6.59\times 10^{12}$ (plasma) at $\lambda_Y = 139.5\text{ nm}$ — matching Klimchitskaya & Mostepanenko (`arXiv:2109.06534`, 2021), who extracted Yukawa bounds directly from Bimonte et al. (2021) itself.
- **The mistake in the previous submission** was comparing those numbers to older non-Casimir-less Casimir curves and to Fischer et al. (`arXiv:2405.14638`, Fig. 2(b), which omits short-range Yukawa limits), while overlooking that **Chen et al. (2016), PRL 116, 221102 (`arXiv:1410.7267`, Fig. 4, `IUPUI (2014)`)** is a *Casimir-less* experiment that gives:
  - $\lambda_Y = 1.395\,\mu\text{m}$ ($\mu = 0.10\text{ eV}$): $|\alpha| \le 2.364\times 10^6$ (**546× stronger** than Bimonte plasma, **2,838× stronger** than Bimonte MI);
  - $\lambda_Y = 139.5\text{ nm}$ ($\mu = 1.00\text{ eV}$): $|\alpha| \le 1.35\times 10^{10}$ (**488× stronger** than Bimonte plasma);
  and **Lee et al. (2020), PRL 124, 101101 (`arXiv:2002.11761`, Fig. 5b, Eöt-Wash 2020)** dominates for $\lambda_Y \ge 8\,\mu\text{m}$ ($|\alpha| \le 4.41\times 10^3$ at $\lambda_Y = 9.62\,\mu\text{m}$, **677×–837× stronger** than Bimonte).

### Old vs. New Claims and Numbers

| Regime / Benchmark | Previous Submission | Revised Submission |
|---|---|---|
| **Unscreened regime** ($M_s \gtrsim M_{s,\rm crit}^{\rm Au} = 9.12\text{ GeV}/(\mu/\text{eV})$) | Claimed 3–7 decade improvement for $M_s \ge 1\text{ GeV}$ and $M_s \ge 10\text{ GeV}$ | **Retracted: ZERO new excluded parameter space.** Published Yukawa bounds (`1410.7267`, `2002.11761`) are $40\times\text{--}2800\times$ stronger than Bimonte (2021) across the entire unscreened regime. |
| **Previous flagship point** ($\mu = 1.00\text{ eV}, M_s = 10\text{ GeV}$) | Claimed "$>7$ orders of magnitude stronger" ($\lambda_{\max}^{\rm pl} = 207$ vs qBOUNCE $10^{-5}$) | **Retracted.** At $M_s = 10\text{ GeV} > M_{s,\rm crit}^{\rm Au} = 9.12\text{ GeV}$, Chen et al. (2016) is unscreened ($S_{\rm Chen} = 2.12$) and already excludes $\lambda \le 8.79\times 10^4$ (nonlinear PDE: $1.87\times 10^5$), **$419\times\text{--}889\times$ tighter** than Bimonte ($\lambda \le 210$). |
| **$\mu = 0.10\text{ eV}, M_s = 100\text{ GeV}$** | Claimed new exclusion (MI $0.189$, plasma $0.946$) | **Retracted.** Chen et al. (2016) ($S_{\rm Chen} = 0.998$) already excludes $\lambda \le 502$, **$530\times$ (plasma) / $2{,}650\times$ (MI) tighter**. |
| **Unscreened EFT apex** $M_{s,\rm apex}$ | Quoted $1.87\times 10^{14}\text{ GeV}$ ($\mu=0.1\text{ eV}$, MI) and $5.95\times 10^{12}\text{ GeV}$ ($\mu=1.0\text{ eV}$, pl) (off by $\sqrt{10}$) | Corrected to $5.95\times 10^{13}\text{ GeV}$ (MI) and $1.90\times 10^{12}\text{ GeV}$ (pl), and noted both are superseded by Chen 2016's $3.17\times 10^{15}\text{ GeV}$ and $4.19\times 10^{13}\text{ GeV}$. |
| **Surviving new parameter space** (deeply screened plateau, $M_s < M_{s,\times}(\mu)$) | Broadly overstated across $M_s \ge 1\text{ GeV}$ | **Restricted strictly to the Au-shielded screened windows** where our live 1D nonlinear multi-layer PDE proves Chen et al. (2016)'s uniform $150\text{ nm}$ Au Casimir shield exponentially kills its buried Au/Si signal ($S_{\rm Chen} \sim 10^{-16}\text{--}10^{-5}$ for $\delta_{\rm Au} = 21.63\text{ nm}\,(M_s/\text{GeV}) \ll 150\text{ nm}$):<br>• **MI ($\mu = 0.10\text{ eV}$)**: low-$M_s$ vacuum window $M_s \in [3\times 10^{-5}, 3.1\times 10^{-4}]\text{ GeV}$ below qBOUNCE/Neutron ($\lambda \le 65.5\text{--}249$, full perturbative band), plus screened plateau $M_s \in [1, 10.4]\text{ GeV}$ ($\lambda \le 242\text{--}182$, improving on qBOUNCE by $1.5\text{--}3.6$ dec classically and $0.2\text{--}1.35$ dec inside perturbative $\lambda \le 1$ across $[2.5, 10.4]\text{ GeV}$, and beating nonlinear Chen 2016 up to $M_{s,\times}^{\rm MI} = 10.4\text{ GeV}$).<br>• **Plasma ($\mu \in [0.2, 3.0]\text{ eV}$)**: narrow screened band $M_s < M_{s,\times}^{\rm pl}(\mu)$ ($6.8\text{ GeV}$ at $0.2\text{ eV}$, $5.5\text{ GeV}$ at $0.3\text{ eV}$, $2.75\text{ GeV}$ at $1.0\text{ eV}$, $1.39\text{ GeV}$ at $3.0\text{ eV}$); at $\mu = 1.0\text{ eV}$, strictly perturbative ($\lambda \le 1$) improvement over qBOUNCE survives only over $M_s \in [0.9, 1.8]\text{ GeV}$ by $\sim 0.1\text{--}1.0$ dec.<br>• Added explicit caveat that unshielded direct Casimir measurements (e.g. Decca et al. 2007, Sushkov et al. 2011) have not yet been analyzed for screened symmetrons. |

- All exact vector-digitized curves from `arXiv:1410.7267` Fig. 4 (`Chen et al. 2016`), `arXiv:2002.11761` Fig. 5b (`Lee et al. 2020`), and `arXiv:2405.14638` (`qBOUNCE`, `Neutron`, `Hydrogen`, `Muonium`) plus the live nonlinear multi-layer `S_Chen` calculation are now embedded and checked in `verify.py` Module `[8]` and stored across 198 $(\mu, M_s)$ points in `master_bounds_raw.json`.

---

## Reviewer Point 2: Strict Pressure Marginalization over $P \in [0, 10^{-6}\text{ Torr}]$

Bimonte et al. (`arXiv:2104.03857`) reports only an upper limit $P \le 10^{-6}\text{ Torr}$, not a measured residual gas pressure. We replaced all single-pressure ($P = 10^{-6}\text{ Torr}$) evaluations with the rigorous worst-case infimum over the entire allowed interval:
$$\lambda_{\max}^{\rm cons}(\mu, M_s) \equiv \inf_{P \in [0,\, 10^{-6}\text{ Torr}]} \lambda_{\max}(\mu, M_s; P),$$
computed on a dense pressure grid (capturing both endpoints and subtle interior-pressure minima such as $\mu = 0.20\text{ eV}, M_s = 2\times 10^{-5}\text{ GeV}$ plasma, where $P=0$ gives $1190$, $P=10^{-6}\text{ Torr}$ gives $961.7$, and the true infimum at $P \approx 6\times 10^{-7}\text{ Torr}$ is $922.4$). All vacuum-density Compton-stretching spike entries (`†`) are completely removed.

### Old vs. New Numbers (Model-Independent 95% CL)

| $(\mu, M_s)$ | Previous Submission ($P = 10^{-6}\text{ Torr}$ assumed) | Intermediate Pressure Check | Revised Rigorous Bound ($\inf_{P \in [0, 10^{-6}\text{ Torr}]}$) |
|---|---|---|---|
| $\mu = 0.30\text{ eV}, M_s = 10^{-5}\text{ GeV}$ (reviewer test) | `146.0` (in `verify.py`) / `144†` (in `SOLUTION.md`) | `6.26` at $P = 10^{-7}\text{ Torr}$; `4.63` at $P = 0$ | **`4.63`** (reproduces reviewer check verbatim; spike eliminated) |
| $\mu = 0.20\text{ eV}$ MI plateau | `179†` ($\log_{10} = +2.25^\dagger$) | `79.9` at $M_s=3\times 10^{-5}\text{ GeV}, P=10^{-6}\text{ Torr}$ | **`52.6`** ($\log_{10} = +1.72$; spike eliminated) |
| $\mu = 0.30\text{ eV}$ MI plateau | `4.63 (144†)` | `4.63` at $P = 0$ | **`4.63`** ($\log_{10} = +0.67$; spike eliminated) |
| $\mu = 0.50\text{ eV}$ MI plateau | `0.129†` ($\log_{10} = -0.89^\dagger$) | `0.131` at $P = 10^{-6}\text{ Torr}$, `0.0146` at $P = 0$ | **`1.46e-2`** ($\log_{10} = -1.83$; spike eliminated) |
| $\mu = 1.00\text{ eV}$ MI | `1.6e-2` near $3\times 10^{-6}\text{ GeV}$ (spike) | `0` at $P = 0$ | **`0`** everywhere (no MI bound at $\mu \ge 1\text{ eV}$) |

---

## Reviewer Point 3: Root-Cause Diagnosis and Full 3D Grid + Box-Size Convergence

### Root Cause of the Previous Inconsistency (`2.63e-4`, `2.04e-4`, `1.2e-4`, and `8.1e-4`/`1.5e-4` at `16R`)
Direct residual instrumentation of the previous `Multigrid3DSolver` (reproduced live in `verify.py` Module `[4]`) proved that its non-Galerkin FD V-cycle preconditioned `bicgstab(..., maxiter=35)` ignored the convergence flag (`info != 0`) and terminated **unconverged** on stretched outer Laplace grids:
- At $H = 10R, m = 1$: `dG = +2.04e-4`, **unconverged** `rel_res = 2.02e-4`, `max_res = 1.61e-3`;
- At $H = 16R, m = 1$: `dG = +1.07e-3`, **unconverged** `rel_res = 2.60e-3`, `max_res = 1.78e-2` (reproducing the reviewer's `~8.1e-4` spurious jump);
- At $H = 16R, m = 2$: `dG = +1.53e-4`, **unconverged** `rel_res = 5.77e-4`, `max_res = 4.88e-3` (reproducing the reviewer's `1.5e-4`).

The solver truncation noise was $8\times\text{--}100\times$ larger than the physical $O(10^{-4})$ trench contrast, which also corrupted the previous `W = 100 um` width-scan entry (`+2.8e-5` old vs `+9.96e-8` true). By contrast, all nonlinear 3D solves (`bench_nl`, `bim_nl`) were audited and confirmed converged to `max_res <= 5.4e-9` with zero box-size drift.

### Solver Upgrade & Demonstrated Convergence (`GalerkinMG3D`, `rel_res <= 1.4e-12`)
We replaced the 3D Laplace solver with an exact Symmetric Positive-Definite (SPD) vertex-centered finite-volume **Exact-Galerkin Multigrid** ($A_c = P^T A_f P$) + degree-5 Chebyshev PCG solver (`GalerkinMG3D`) paired with cancellation-free direct integration of $\Delta T_{ij}(\psi_{\rm flat}, \delta\psi)$:
- **Exactness cross-check vs direct sparse LU (`splu`)** on $25\times 25\times 33$: `max|psi_MG - psi_LU| = 1.07e-12`, `dG rel_diff = 4.22e-10`.
- **Box-size & outer-BC convergence** (strictly nested inner grid, `m = 2`, `rel_res <= 1.4e-12`):
  - `H = 10R` ($113\times 113\times 145$): Neumann `+2.26352e-4`, Dirichlet-$z$ `+2.26652e-4` (`0.13%` BC diff)
  - `H = 16R` ($129\times 129\times 161$): Neumann `+2.25888e-4`, Dirichlet-$z$ `+2.25968e-4` (`0.036%` BC diff; cut-cell `clip=0.01`: `+2.25812e-4`, `0.033%`)
  - `H = 24R` ($145\times 145\times 177$): Neumann `+2.25739e-4`, Dirichlet-$z$ `+2.25764e-4` (`0.011%` BC diff)
  - `H = 32R` ($145\times 145\times 177$): Neumann `+2.25709e-4`, Dirichlet-$z$ `+2.25720e-4` (`0.0049%` BC diff; $G_{\rm flat}/R^2 = 18.3197$ vs exact bispherical $18.3131$, $+0.036\%$!)
  - Total box shift $10R \to \infty$ is `-0.29%` ($16R \to \infty$ is `-0.083%`), following exact $O((R/H)^3)$ dipole image scaling.
- **4-level 3D grid refinement** (`H = 10R`, up to **14.6M grid points / 11.1M free DOFs**, `rel_res <= 1.1e-12`):
  - `m = 1` ($57\times 57\times 73$): `+2.15059e-4`
  - `m = 2` ($113\times 113\times 145$): `+2.26352e-4`
  - `m = 3` ($169\times 169\times 217$, 6.2M pts): `+2.29690e-4` (and `H = 16R, m = 3`, 9.0M pts: `+2.29240e-4`)
  - `m = 4` ($225\times 225\times 289$, 14.6M pts): `+2.31161e-4`
  - Observed order on `(m = 2, 3, 4)`: $p = 1.356$, matching the theoretical $O(h^{4/3})$ ($p = 1.333$) $90^\circ$ re-entrant trench-edge corner singularity!
- **Independent 2D cylindrical exact-LU geometric bracket** (`H = 10R..80R`, `m = 1..4`): Inscribed ($R_{\rm tr} = 100\,\mu\text{m}$): `+5.82e-5` < Equal-Area ($112.8\,\mu\text{m}$): `+1.99e-4` < 3D Square ($200\times 200\,\mu\text{m}$): `+2.34e-4` < Circumscribed ($141.4\,\mu\text{m}$): `+1.44e-3`.

### Old vs. New 3D Laplace Numbers (Now 100% Consistent Across All Files)

| Quantity | Previous Submission | Revised Converged Value (with Uncertainty) |
|---|---|---|
| Isolated $200\times 200\times 50\,\mu\text{m}$ trench $\Delta\mathcal{G}_{\rm 3D}/R^2$ | Inconsistent: `+2.63e-4`, `+2.04e-4`, `+1.2e-4` (and spurious `+8.1e-4`/`+1.5e-4` at `16R`) | **`+(2.34 ± 0.04) × 10^-4`** (raw `m=4` box-corrected `2.305e-4`; all 6 Richardson/2-term extrapolations `2.324–2.341e-4`) |
| Isolated-trench suppression & $\Delta\log_{10}\lambda_{\max}$ | `1.45e4×` / `-4.16` dec (no error bar) | **`(1.63 ± 0.03) × 10^4×`** / **`-4.21 ± 0.01` decades** |
| Width scan $W = 100, 200, 300, 600, 1000, 2000, 4000\,\mu\text{m}$ (`H=16R, m=1`) | `+2.8e-5, +1.2e-4, +4.4e-3, -0.0572, -0.616, -1.855, -2.727` | **`+9.96e-8, +2.145e-4, +4.80e-3, -0.0576, -0.602, -1.796, -2.650`** (`res < 1e-12`) |
| Periodic $200\times 200\times 50\,\mu\text{m}$ 1D row $\Delta\mathcal{G}_{\rm per}/R^2$ | `-0.0179` (`213×`, `-2.33` dec) | **`-0.0175 ± 0.0015`** (`217 ± 20×`, **`-2.34 ± 0.04` decades**; `Nper=2,3`, `m=1,2`) |
| Bimonte grating Laplace ($z = 7.5\,\mu\text{m}$) $\Delta\mathcal{G}_{\rm Bim}/R^2$ | `+2.34e-3` (`1626×`, `psi_tr = 1.16e-6`) | **`+(2.3 ± 0.3) × 10^-3`** (`H=10R` vs `16R` shift `0.02%`; `psi_tr = 1.27e-6`) |

---

## Additional Cleanups
- **Fixed citation title mismatch**: Corrected `arXiv:2403.05988` title in `## Sources` to its exact arXiv record (*The Nature of Dark Energy and Constraints on Its Hypothetical Constituents from Force Measurements*, Universe **10**, 119, 2024) and added full verified citations for Lee et al. (2020) `arXiv:2002.11761`, Klimchitskaya & Mostepanenko (2021) `arXiv:2109.06534`, and Klimchitskaya (2021) `arXiv:2103.06576`.
- **Reproducibility & multiprocessing safety**: Switched all multiprocessing pools in `verify.py` and `run_3d_convergence.py` from `fork` to `spawn` with single-threaded BLAS (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`) and included `convergence_3d_raw.json` (all 44 production 3D solves up to 14.6M grid points) and `master_bounds_raw.json` (all 198 $(\mu, M_s)$ pressure-marginalized and Chen-screening points).
