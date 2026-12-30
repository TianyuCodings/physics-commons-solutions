# Changes Addressing Revision Round 2 Reviewer Requests on Issue #11684 (PC-001903)

All three Revision Round 2 reviewer requests on Issue `#11684` have been completely addressed in the revised `SOLUTION.md`, `verify.py`, and `README.md`, and clean drop-in replacement text for the GitHub issue body is provided below. Every modified computation was verified from `/tmp` (`python3 -I`) on Python 3.12.16 / `numpy 2.2.6` / `scipy 1.15.3` across **10 distinct linear-algebra environments**: `OPENBLAS_CORETYPE` $\in \{\text{default}, \text{Zen}, \text{Haswell}, \text{Nehalem}, \text{SkylakeX}, \text{PRESCOTT}, \text{Sandybridge}\}$, LAPACK SVD driver `gesvd` (vs. default `gesdd`), and `OPENBLAS_NUM_THREADS` $\in \{1, 4, 8\}$. All 10 environments exit with code `0`.

---

## Request 1

> **Reviewer Request 1**: *"Please make the Theorem 3 real-axis continuation result independent of the machine: at the pinned commit with numpy 2.2.6 and scipy 1.15.3 on an AMD EPYC 7662, verify.py still stops with an AssertionError (clean DLR-QR error 9.83e-2 instead of 8.07e-3, median gain over Padé 7.1x instead of 105x), while the same script passes with OPENBLAS_CORETYPE=Nehalem, so stabilize the pole selection and fit or report only what holds across linear-algebra kernels (your driver and thread tests do not cover this)."*

### Root-cause diagnosis (reproduced directly)
Running the Round 1 `verify.py` across `OPENBLAS_CORETYPE` values immediately reproduced the exact reported failure on `OPENBLAS_CORETYPE=Nehalem` (`clean DLR-QR = 9.82e-02`, `7 active poles`, `noisy med = 9.80e-02`, `7.7x` median gain, `AssertionError`). Two coupled flaws in `ParityOrthogonalIR` caused this machine dependence:
1. **Greedy pivoted-QR node selection (`dgeqp3`)**: Both IR Matsubara/$\tau$ sampling (`qr((Uhat / rn).T, pivoting=True)`) and DLR pole selection (`qr(K_my, pivoting=True)`) maximized residual column norms over dense grids with nearly tied norms; $10^{-16}$ SIMD/FMA summation differences across OpenBLAS kernels flipped pivot choices and cascaded through all subsequent pivots.
2. **Coarse discrete pole-alignment sensitivity**: With only $r_e = 59$ sparse discrete DLR poles across 5 frequency decades, adjacent poles are spaced by $25\text{--}40\%$. On `SkylakeX`, pivoted QR happened to place a pole at `1.028 eV` just below the true `1.09 eV` pole (producing `8.07e-3`), whereas on `Nehalem`/EPYC 7662 the nearest lower pole dropped to `0.871 eV`—right beside the `0.70 eV` evaluation edge—forcing NNLS to put spurious weight `0.044` at `0.871 eV` and blowing up the error by $12\times$ to `9.82e-2`.

### Algorithmic fixes
1. **Canonical singular-function root/extrema IR sampling** (`_find_roots_1d`, `_canonical_matsubara_nodes` in `ParityOrthogonalIR`, following Li *et al.*, PRB 101, 035144, 2020, `arXiv:1908.07575`):
   - Exploits strict total positivity of the Lehmann kernels (all singular values are simple, so singular functions are unique up to global sign).
   - Selects $\tau$-nodes as the unique roots of $U_r(x)$ and Matsubara nodes as the parabolic-refined extrema of row-equilibrated $\tilde{u}_{r-1}(i\omega) = \hat{U}_{r-1}(i\omega)/\|\hat{U}_{0\dots r-1}(i\omega)\|_2$ snapped to unique integers.
   - Reduces equilibrated condition numbers across $\Lambda = 10^3\text{--}10^7$ from $O(4\text{--}9)$ to **`1.03–2.06`**, and eliminates pivoted-QR dependence across kernels. (Legacy pivoted-QR sampling is retained solely under `sampling="pivoted_qr"` in the Tikhonov ablation to illustrate why unfiltered pivoted-QR collocation blows up erratically while canonical sampling + Tikhonov $F_\gamma$ is invariant and damps injected last-mode perturbations by $(2.4\text{--}7.4)\times 10^4\times$.)
2. **Strictly convex Sobolev $H^1$-regularized causal nonnegative continuation (`eval_even_real_axis_causal_h1_nnls`)**:
   - Eliminates pivoted-QR pole selection entirely in favor of a **deterministic analytic geometric pole grid** (`np.geomspace(1e-3, wmax, 250)`, blind to the spectral gap) and solves the strictly convex NNLS problem
     $$\min_{\mathbf{c}\ge\mathbf{0}}\; \frac{1}{2}\|M\mathbf{c} - \mathbf{y}/s\|_2^2 + \frac{N_\omega \alpha_1^2}{2}\|D_1^{\mathrm{aug}}\mathbf{c}\|_2^2 + \frac{N_\omega \alpha_0^2}{2}\|\mathbf{c}\|_2^2 \qquad (\alpha_1 = 2\times 10^{-4},\; \alpha_0 = 10^{-6}).$$
   - The Sobolev $H^1$ first-difference penalty suppresses isolated spurious spikes inside the evaluation window while preserving smooth nonnegative spectral weight; strict convexity guarantees a unique global minimizer independent of CPU architecture and BLAS kernel.
   - Also verified on a second independent **broadened continuous RPA-like plasmon continuum** (`[1.0, 35.0] eV`) in addition to the 5-pole benchmark (`[1.09..18] eV`).

### Cross-kernel verification summary (10 linear-algebra environments)

| Environment (`OPENBLAS_CORETYPE` / Driver / Threads) | Exit | 5-Pole Clean | 5-Pole Noisy Med / Max | 5-Pole Gain vs Padé | Broadened Clean / Med / Gain | Direct Proj Clean / Noisy |
|---|---:|---:|---:|---:|---:|---:|
| `default` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `Zen` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `Haswell` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `Nehalem` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `SkylakeX` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `PRESCOTT` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `Sandybridge` (`gesdd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `default` (`gesvd`, 1T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `default` (`gesdd`, 4T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |
| `default` (`gesdd`, 8T) | `0` | `9.06e-03` | `8.13e-03` / `1.22e-02` | `96.2x` | `1.64e-03` / `3.05e-03` / `65.4x` | `2.10e-09` / `3.40e-06` |

- *Before*: `8.07e-03` (`105x` gain) on `SkylakeX` vs. `9.82e-02` (`7.7x` gain, `AssertionError`) on `Nehalem` / EPYC 7662.
- *After*: **`9.06e-03`** clean, **`8.13e-03`** noisy median, **`1.22e-02`** max, **`96.2x`** median gain (and **`1.64e-03`** / **`3.05e-03`** / **`65.4x`** on broadened continuum; **`2.10e-09`** / **`3.40e-06`** direct projection) with **zero dispersion across all 10 environments**. Also reported the finite-difference rounding range `(4.12–7.22)e-05 eV` in Section `[2B]`'s $q\to 0$ jump check transparently.

---

## Request 2

> **Reviewer Request 2**: *"Please correct or prove two claims of Theorem 2: the bound |q| >= (E_W - |eps_p|)/v_max goes to zero for states at the window edge, where the intraband overlap tends to 1 and W at nonzero Matsubara frequency diverges as 1/q^2, so W_PQ is not shown to be free of the q to 0 singularity; and n_Q in the exponential-convergence test counts Gauss-Legendre energy nodes of a model, not points of a coarse k grid, so either test convergence on a k grid or describe it as energy-quadrature convergence."*

### Concrete mathematical corrections & new numerical verifications
1. **Corrected $\mathbf{q}\to\mathbf{0}$ singularity analysis of $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}$ at $i\omega_m \neq 0$ (Theorem 2, Sec. 3.2 & `verify.py` Sec. `[3]`)**:
   - Withdrew the overbroad claim that $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}$ is unconditionally smooth and singularity-free at a sharp band-crossing energy boundary $|\varepsilon| = E_{\mathrm{W}}$.
   - Explicitly distinguished the two regimes and proved/verified both:
     - **Band-isolated Wannier manifold ($\Delta_{\mathrm{gap}} > 0$ between $\mathcal{P}$ and $\mathcal{Q}$)**: Every $\mathcal{P}\leftrightarrow\mathcal{Q}$ transition is strictly interband ($m \neq n$), so $|\langle u_{n\mathbf{k}}|u_{m,\mathbf{k}+\mathbf{q}}\rangle|^2 = O(q^2)$ cancels the $1/q^2$ divergence uniformly across the BZ, leaving a bounded $O(q^0)$ dipole–dipole directional limit in 3D (verified numerically on a 3D 2-band Bloch model with dynamical 3D Lindhard $W(\mathbf{q}, i\omega_1)$: `2.303e-09 eV` along $\hat{x}$ vs. `5.993e-10 eV` along $\hat{z}$ as $q \to 10^{-6}\,\text{\AA}^{-1}$).
     - **Dispersive band-crossing energy cutoff at $|\varepsilon| = E_{\mathrm{W}}$**: Confirmed explicitly both analytically and numerically that for states approaching the window edge ($\delta = E_{\mathrm{W}} - |\varepsilon_p| \to 0^+$), intraband $|\mathbf{q}| \to 0$, $|\langle u_0|u_0\rangle|^2 \to 1.000000$, and $W^{\mathrm{C}}_{\mathcal{P}\mathcal{Q}}(\mathbf{q}, i\omega_1)$ **diverges as $1/q^2 \propto \delta^{-2}$** (`9.76e-01 -> 7.06e+03 eV`, slope `-1.99`). Proved that the strict positive separation bound $|\mathbf{q}| \ge (E_{\mathrm{W}} - E_{\mathrm{in}})/v_{\max} > 0$ holds on any **strictly interior pairing sub-window** $\mathcal{P}_{\mathrm{in}} = \{|\varepsilon_p| \le E_{\mathrm{in}}\}$ with buffer $E_{\mathrm{in}} < E_{\mathrm{W}}$ (verified: `0.1580 >= 0.0886 A^-1 > 0`), while edge intraband terms (as well as diagonal $W^{\mathrm{C}}_{\mathcal{Q}\mathcal{Q}}$ at $\mathbf{q}=\mathbf{0}$) are $L^1$-integrable in $d \ge 2$ and require Theorem 1B head separation / analytic Wigner–Seitz cell integration on coarse $\mathbf{k}$-grids.
2. **Both genuine coarse Brillouin-zone $\mathbf{k}$-grid convergence testing AND honest relabeling of energy quadrature (Theorem 2, Sec. 3.1 & 3.3, `verify.py` Sec. `[3]`)**:
   - Relabeled the 3-sheet $n_{\mathcal{Q}} \in \{4,6,8,12,16,24\}$ test (`2.25e-02 -> 5.24e-09`) honestly as **exponential Gauss–Legendre energy-quadrature convergence in $n_{\mathcal{Q}}$** everywhere in `SOLUTION.md`, `README.md`, and `verify.py`.
   - Added a **genuine periodic 2D Brillouin-zone coarse $\mathbf{k}$-grid Schur downfolding test** on uniform $N_k \times N_k$ Monkhorst–Pack meshes ($N_k \in \{4, 6, 8, 12, 16, 24\}$ vs. $N_k = 64$; cross-checked against brute-force dense $144\times 144$ $\mathbf{k}$-space Schur inversion to `1.01e-15`, 2-band linearized eigenvalue to `4.54e-16`, and exact smooth partition-of-unity Schur identity to `1.28e-15`):
     - *Band-isolated gapped $\mathcal{Q}$ band* ($\varepsilon \in [1.6, 4.8]\text{ eV}$, $T = 0.5\text{ K}$): **genuine exponential $\mathbf{k}$-grid convergence** from `1.16e-04` ($N_k=4$) to **`2.44e-17`** ($N_k=24$).
     - *Band-crossing sharp step cutoff* ($|\varepsilon| > 1.0\text{ eV}$, $T = 0.5\text{ K}$): honestly shown to converge only **algebraically** (`1.53e-02 -> 3.95e-03` at $N_k=24$) due to the sharp step contour.
     - *Band-crossing smooth analytic partition of unity* ($\chi_{\mathcal{Q}}(\varepsilon) = \varepsilon^4/(\varepsilon^4 + E_{\mathrm{W}}^4)$ with exact resolvent identity $\mathcal{W}^{\mathrm{C,eff}} = (I + W^{\mathrm{C}}\Pi^{\mathcal{Q}})^{-1} W^{\mathrm{C}}$): cuts the $N_k=24$ error by $>500\times$ to **`7.60e-06`** in the static sum and converges exponentially to **`7.36e-07`** at $\omega_n = 10^{-4}\text{ eV}$.

---

## Request 3

> **Reviewer Request 3**: *"Please bring README.md in the materials folder and the issue text in line with the revised SOLUTION.md: the README is still the earlier write-up (it attributes 625.4, 20.3 and 18.3 to Mori et al. and Akashi and Shinaoka, quotes 171x and the old NbS2 couplings, and says all three bottlenecks are overcome), and the issue text still cites Lihm et al. Eq. 32 for the bare 1/q subtraction and says Theorems 1A and 1B resolve the first bottleneck."*

### Concrete synchronization fixes
1. **`submission/PC-001903/README.md`**: Rebuilt directly from the revised `SOLUTION.md` plus updated `## Reproduce` and `## Provenance` sections. Verified zero remaining occurrences of `625.4`, `20.3`, `18.3` attributed to Mori/Akashi, `171`, `0.95`/`1.03` old NbS$_2$ couplings, `overcomes all three`, `Eq. 32`, `resolve this bottleneck`, or `Kukkonen–Overhauser W^KO`.
2. **`## Sources` hygiene**: Audited and kept strictly primary sources directly downloaded, opened, and inspected (with verified arXiv IDs/DOIs/URLs, adding Li *et al.* 2020 `arXiv:1908.07575` and Cudazzo *et al.* 2016 `arXiv:1603.03486`, fixing Pellegrini *et al.* 2023 and Spataru *et al.* 2026 titles/authors (`C. Renskers`) to match arXiv verbatim, and correcting Akashi & Shinaoka 2026 article number to `014507`).
3. **Updated GitHub Issue `#11684` text (clean replacement blocks)**: Below are the exact synchronized replacement texts for the stale sections of Issue `#11684` (`### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Result`) so the issue body matches `SOLUTION.md` and `README.md` with zero stale claims.

---

### Updated GitHub Issue Text (Drop-in Replacement for Issue #11684 — Intake-Sized)

Below are self-contained replacement fields for Issue `#11684` sized strictly within the GitHub form limits (`1500` / `2500` / `3500` characters) to prevent mid-sentence truncation while staying 100% aligned with `SOLUTION.md` and `README.md`.

#### `### Which open part does this address?`

PC-001903 (Boeri *et al.* 2022, Sec. 17.2; Mori *et al.* 2024, Sec. I) asks for an *ab initio* anisotropic Eliashberg framework unifying Wannier e–ph interpolation with dynamical $W^{\mathrm{C}}_{n\mathbf{k},n'\mathbf{k}'}(i\omega_m)$ across three bottlenecks (live DFT/DFPT/cRPA/EPW integration remains future work):

- **(i) Long-range dynamical $W$:** Lihm *et al.* (2026, `2610.41091`, Sec. III.6) leave anisotropic Wannier interpolation of $W$ open (1D cubic splines, static $W^{\mathrm{p}}$ for $\omega\lesssim 0.5\text{ eV}$, insulator monopole subtraction Eqs. 58–59). Spataru *et al.* (2026, `2605.21700`) use analytical dielectric models. **Theorems 1A–1B** model-test dynamical active/rest factorization and 3D/2D LFE-dressed $p=2$ + $C_{\mathrm{disp}}$ + $f^{(2)}$ interpolation.
- **(ii) High-energy continuum:** Mori *et al.* (2024, `2404.11528`) used static scalar $\mu_{\mathrm{C}}/N_F$ (59,000 core-hours on $96^3$ Al, $0.2\text{ K}$). **Theorem 2** gives exact dynamical Schur downfolding without high-energy Wannierization, plus $\mathbf{k}$-grid and edge-$1/q^2$ conditions.
- **(iii) Sub-K Matsubara sums:** Mori *et al.* (2024) and Akashi & Shinaoka (2026, `2508.13779`) used ad-hoc high-$l$ IR thresholding/trimming; Spataru *et al.* used uniform cutoffs and Padé. **Theorem 3** provides canonical Parity-IR sampling, bandwidth matching, Tikhonov filtering, machine-invariant Sobolev $H^1$-NNLS, and direct real-axis IR projection.

#### `### Earlier submissions this builds on`

None (updates this issue `#11684`, the sole submission for PC-001903; lexical hit `#10186` concerns unrelated problem PC-15810).

- **Mori *et al.* (PRB 2024, `2404.11528`):** Paired EPW Wannier e–ph with `sparse-ir` to $0.2\text{ K}$ using static scalar $\mu_{\mathrm{C}}/N_F$ (59,000 core-hours on $96^3$ Al) and iterative high-$l$ IR thresholding ($\epsilon_{\mathrm{cut}}=10^{-5}$). W-DAME extends this to anisotropic dynamical $W^{\mathrm{C}}$ via Schur downfolding (Theorem 2, $\sim 10^{-8}$ nonlinear error; exponential $\mathbf{k}$-grid convergence for gapped $\mathcal{Q}$) and canonical Parity-IR + bounded Tikhonov filtering (Theorem 3).
- **Lihm *et al.* (2026, `2610.41091`):** Active/rest DFPT+A with static $W^{\mathrm{p}}$ ($\omega\lesssim 0.5\text{ eV}$), 1D cubic splines, and insulator monopole subtraction (Eqs. 58–59), explicitly leaving 2D/3D anisotropic Wannier interpolation open (Sec. III.6). W-DAME retains dynamical $\mathbf{W}^{\mathrm{R}}(\mathbf{q}, i\omega_m)$, proves the metallic needle obstruction (Theorem 1A), and model-tests gauge-covariant LFE-dressed $p=2$ + additive $C_{\mathrm{disp}}$ + $f^{(2)}$ interpolation (Theorem 1B) on analytic models and a 5-band microscopic Adler–Wiser RPA crystal ($\mathbf{G}\neq\mathbf{G}'$).
- **Spataru, Renskers, & Margine (PRB 2026, `2605.21700`):** s-qpGW with analytical dielectric models, uniform Matsubara sums, and Padé continuation. W-DAME supplies direct real-axis IR projection (no continuation) and machine-invariant Sobolev $H^1$-NNLS (`96.2x` median gain over Padé on 5-pole spectra; `65.4x` on broadened continua).
- **Davydov *et al.* (2020), Pellegrini *et al.* (2023), Akashi & Shinaoka (PRB 2026, `2508.13779`, 014507):** Isotropic/UEG treatments (with $l>\frac{2}{3}N_{l\max}$ IR trimming in Akashi & Shinaoka); W-DAME provides an anisotropic multi-sheet framework and bounded Tikhonov filtering.

#### `### Result`

We formulate and model-verify the **Wannier-Downfolded Anisotropic Dynamical Eliashberg (W-DAME)** framework via four theorems (`verify.py`, pure `numpy`/`scipy`, verified across 10 BLAS/LAPACK/thread environments, exit `0`, zero warnings; live DFT/DFPT/cRPA/EPW integration on real materials remains future work):

1. **Theorem 1A (Metallic De-Screening Needle & Active/Rest Factorization):** Direct coarse-grid Wannier interpolation of metallic $W(\mathbf{q}, i\omega_m>0)$ fails at $O(1)$ even after subtracting $W^{\mathrm{M}}$ ($+80\%$ spike in 3D; $-2\eta^2 W_{00} = -2.57\times 10^6 W_{00}$ under bare $1/q$ and $+50\%$ plasmon-subtracted ridge in 2D). Dyson active/rest factorization $\mathbf{W}=(\mathbf{1}-\mathbf{W}^{\mathrm{R}}\mathbf{X}^{\mathrm{A}})^{-1}\mathbf{W}^{\mathrm{R}}$ eliminates the needle ($0.8113 \to 8.12\times 10^{-12}$ at $N_c=8$; $2.13\times 10^{-16}$ at $N_c=16$; $(1.5\text{–}3.4)\times 10^{-15}$ on a 5-band Adler–Wiser crystal) with $\mathbf{0}\prec\mathbf{W}\preceq\mathbf{W}^{\mathrm{R}}$.
2. **Theorem 1B (LFE-Dressed $p=2$ + Additive $C_{\mathrm{disp}}$ + $f^{(2)}$ Interpolation):** Exact Adler–Wiser Schur decomposition shows the rank-1 head couples to LFE-dressed multipoles $(q_{0,I}, \tilde{\mathbf{d}}^{\mathrm{eff}}_I, \tilde{\mathbf{Q}}^{\mathrm{eff}}_I)$. Adding order-consistent $q_{0,I}q_{0,I'}C^{\mathrm{M,R}}$ and $f^{(2)}(u)=(1+u)e^{-u}$ removes all $O(K^{-2}, K^{-1}, K^0)$ singularities on an independent 5-band 3D Adler–Wiser crystal ($N_G=1473$, $\mathbf{G}\neq\mathbf{G}'$): jump drops from `1.54 eV` (bare) and `0.368 eV` (w/o $C_{\mathrm{disp}}$) to `(4.1–7.2)e-5 eV`, uniform $L^\infty$ `1.14e-2 eV` ($N_q=12$, $N_q^{-2.19}$, `176x` below $p=0$; onsite–bond cut `1295x` to `6.23e-5 eV`).
3. **Theorem 2 (Exact Schur Downfolding, Corrected $q\to 0$ & $\mathbf{k}$-Grid Theory):** $\mathcal{W}^{\mathrm{C,eff}}=(I+W^{\mathrm{C}}\Pi^{(0)}_{\mathcal{Q}})^{-1}W^{\mathrm{C}}$ is exact at $T_c$ ($<10^{-14}$), has $O((\Delta_{\max}/E_{\mathrm{W}})^2)$ nonlinear error (`2.16–5.87e-8`), and preserves band-isolated interband $O(q^0)$ boundedness while showing a sharp band-crossing cutoff exhibits intraband $1/q^2$ edge divergence ($\delta^{-1.99}$), requiring an interior buffer or Theorem 1B head integration. On 2D $N_k\times N_k$ BZ meshes ($0.5\text{ K}$), gapped $\mathcal{Q}$ converges exponentially (`1.16e-4 -> 2.44e-17` at $N_k=24$); sharp band-crossing is algebraic (`1.53e-2 -> 3.95e-3`), while smooth $\chi_{\mathcal{Q}}=\varepsilon^4/(\varepsilon^4+E_{\mathrm{W}}^4)$ cuts error $>500\times$ (`7.60e-6`; `7.36e-7` at $\omega_n=10^{-4}\text{ eV}$). Separately, 3-sheet Gauss–Legendre energy quadrature converges exponentially (`2.25e-2 -> 5.24e-9`).
4. **Theorem 3 (Canonical Parity-IR, Tikhonov Filter & Machine-Invariant Continuation):** Canonical root/extrema IR sampling eliminates BLAS-dependent pivoted QR ($r_e=69$ at $\Lambda=10^7$, `23,066x` compression, cond `1.03–2.06`); bandwidth matching + Tikhonov $F_\gamma$ damps last-mode noise by `(2.4–7.4)e4x`. Direct real-axis IR projection gives `2.10e-9` clean / `3.40e-6` noisy; strictly convex Sobolev $H^1$-NNLS on a fixed geometric pole grid (same untuned $\alpha_1=2\times 10^{-4}$) is **bit-identical across all 10 BLAS/LAPACK/thread environments**: `9.06e-3` clean, `8.13e-3` noisy med, `1.22e-2` max, **`96.2x`** med gain over 30-pt Padé on 5-pole spectra (`1.64e-3` / `3.05e-3` / **`65.4x`** on broadened continua).

#### `### Claim`

partial result

#### `### Sources used`

See the complete verified 13-entry `## Sources` bibliography in `SOLUTION.md` (and `README.md`).
