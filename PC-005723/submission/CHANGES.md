# Revision Log for PC-005723 (GitHub Issue #12937)

This revision thoroughly addresses both reviewer requests posted on [issue #12937](https://github.com/OpenRSI-Foundation/physics-commons/issues/12937). Because Reviewer Point 2 (validation of the molecular solver) directly informs Reviewer Point 1 (consistency of the molecular propagation term $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ and uncertainty budget), we first diagnosed and replaced the defective molecular solver, then recomputed all molecular propagation terms, hybrid QED totals, uncertainties, model-potential error tables, updated $E_{\mathrm{PV}}$ values, and claims consistently in `verify.py` and `SOLUTION.md`.

---

## Reviewer Request 2: Validate or Stop Relying on the Molecular Solver

> *"2. Please validate or stop relying on the molecular solver as verification: its no-QED E_PV values (-5.22e-15, -6.41e-14, -2.79e-12 Eh) are about 1.9 to 2.3 times the published X2Cmmf Hartree-Fock values (-2.30e-15, -3.40e-14, -1.47e-12 Eh; arXiv:2612.21943, Table 4), and the write-up does not mention or explain this difference."*

### Forensic Diagnosis of the Previous Solver (`eval_4c_mol`, 4c-Harris-LDA)
Inspecting the previous `verify.py` Section `[6]` uncovered **four compounding bugs** that caused the 1.9–2.3× overestimate:
1. **Variational collapse into omitted deep core shells (primary cause):** `spec_X` omitted the deep core subshells ($1s2s2p$ on Se; $1s\text{--}3d$ on Te; $1s\text{--}4f$ on Po) while diagonalizing the full nuclear potential without core projection. Basis functions on neighboring centers collapsed into the unprojected core, producing two spurious deep ghost Kramers pairs (e.g., at $-14.06\,E_h$ and $-6.09\,E_h$ in $\mathrm{H_2Se_2}$). Taking `C_occ = evecs[:, :50]` populated those 4 ghost spinors and **ejected the two highest occupied valence lone-pair Kramers pairs** (at $-0.280\,E_h$ and $-0.237\,E_h$), computing a spurious $\mathrm{H_2X_2^{4+}}$-like occupation with an inverted sign and $\sim 2\times$ distorted $|E_{\mathrm{PV}}|$.
2. **Complex-conjugation sign bug masking Bug 1:** `Pw_m = Psi * w4[None, :]` followed by `S = Pw_m @ Psi.conj().T` and `H = Pw_m @ HPsi.conj().T` computed $\langle\psi_j|\psi_i\rangle = S^*$ and $H^*$ instead of $S$ and $H$. This conjugated all eigenvectors ($C \to C^*$, $D \to D^*$), flipping the sign of the purely imaginary weak operator $\hat{h}_W = i W_{\mathrm{rad}}$ back to negative and accidentally hiding Bug 1's sign inversion.
3. **Coarse outer radial B-spline grid and discontinuous $10^4$-capped confinement kink:** `BSplineGridAU(r_max=45, n_int=48, r0_scale=5e-7)` combined with `Vc = np.minimum((r/rc)**6, 1e4)` introduced a sharp derivative kink at $r \approx 30\,a_0$, yielding large 1D Dirac residuals and molecular Hamiltonian non-Hermiticity up to $2.69\,E_h$ in $\mathrm{H_2Po_2}$.
4. **Non-SCF Harris potential and coarse core quadrature:** Omitting molecular Hartree + XC density self-consistency and using a linear Becke radial map $r = R_m(1+x)/(1-x)$ under-resolved the heavy $1s$ core and distorted valence charge balance.

### What Changed
- **Replaced `eval_4c_mol` with a validated all-electron self-consistent 4-component Dirac–Kohn–Sham (`4c-DKS-SVWN5` SCF) molecular solver** in `verify.py` Part 4 / Section `[6]`:
  - All electrons explicitly included ($70, 106, 170$ electrons; uniform QZ numerical atomic-orbital basis $N_{\mathrm{bf}} = 272, 308, 372$) with smooth harmonic virtual confinement $V_c = \frac{1}{2}(r/r_c)^2$ on a 96-interval radial B-spline grid ($r_{\max}=30\,a_0, r_0=10^{-6}\,a_0$).
  - Exact Hermitian inner products $S = (\Psi^* w)\Psi^T$ and $H_{\mathrm{promol}} = (\Psi^* w)(H\Psi)^T$ (`herm_err` reduced by $>25\times$ to $0.057\text{--}0.105\,E_h$ on `(34,9,18)` and $0.011\text{--}0.060\,E_h$ on `(38,10,20)`).
  - Squared Becke radial map $r = R_m((1+x)/(1-x))^2$, multicenter Becke multipolar Poisson solver ($l_{\max}=4$) for $\Delta\rho = \rho_{\mathrm{mol}} - \rho_{\mathrm{promol}}$, exact Slater + VWN5 LDA potential (matching DIRAC's `LDA` in `2107.00682` Table 2, as confirmed in `2612.21943` Sec. `Density functionals revisited`), and Pulay DIIS convergence to $\max|\Delta\varepsilon_{\mathrm{occ}}| < 10^{-6}\,E_h$.
- **Explicit validation and transparent reporting in both `verify.py` Section `[6]` and `SOLUTION.md`:**
  - `verify.py` now explicitly asserts agreement of no-QED $E_{\mathrm{PV}}$ against published DIRAC LDA (SVWN5, `2107.00682` Table 2) within $\pm 15\%$ (actual agreement: $+8.81\%, +9.94\%, +5.71\%$ on `(34,9,18)`, and refining to $-0.21\%, +8.58\%, +2.50\%$ on `(44,12,24)`).
  - Both `verify.py` and `SOLUTION.md` explicitly print and explain the physical difference between LDA (`4c-DKS-SVWN5`) and published DIRAC X2Cmmf-HF (`2612.21943` Table 4): DIRAC's own published LDA/HF ratios are `1.265` (Se), `1.224` (Te), and `0.892` (Po), closely tracked by our solver's `1.376`, `1.345`, and `0.942` (including the exact sign reversal of the LDA$-$HF offset between $\mathrm{H_2Te_2}$ and $\mathrm{H_2Po_2}$).
  - Exact short/long-range factorization `Mol_SCF - Atom_KS = Pure_Cmol` now holds to $\le 0.006$ pp (improved from $0.023$ pp), and `U+PZ` now shows the physically correct negative-to-positive trend across Se $\to$ Te $\to$ Po (`-0.177%, -0.054%, +0.020%`), matching `(U+FG - FG_MAG)` (`-0.123%, -0.049%, +0.038%`) and Sunaga & Saue's CCSD `U+PZ` minus AOC-DHF (`-0.048%, -0.053%, +0.010%`).
  - Explicitly documented the solver's scope (all-electron relativistic LDA, not HF or CCSD(T)), which is why its propagation shift is combined with published DIRAC HF and CCSD(T) extractions inside a widened uncertainty envelope rather than treated as exact HF/CCSD(T) verification.

### Old vs. New Molecular No-QED $E_{\mathrm{PV}}$ Validation Table

| Molecule | Old `eval_4c_mol` (`E_h`) | New `4c-DKS-SVWN5` SCF (`E_h`) | Published DIRAC LDA (`2107.00682` T2) | Ratio New / Pub LDA (Old / Pub LDA) | Published DIRAC HF (`2612.21943` T4) | Ratio New / Pub HF (Pub LDA / Pub HF) |
|---|---:|---:|---:|---:|---:|---:|
| $\mathrm{H_2Se_2}$ | $-5.216\times 10^{-15}$ | **$-3.166\times 10^{-15}$** | $-2.910\times 10^{-15}$ | **`1.088`** (`1.793`) | $-2.30104\times 10^{-15}$ | **`1.376`** (`1.265`) |
| $\mathrm{H_2Te_2}$ | $-6.409\times 10^{-14}$ | **$-4.578\times 10^{-14}$** | $-4.164\times 10^{-14}$ | **`1.099`** (`1.539`) | $-3.40296\times 10^{-14}$ | **`1.345`** (`1.224`) |
| $\mathrm{H_2Po_2}$ | $-2.786\times 10^{-12}$ | **$-1.383\times 10^{-12}$** | $-1.308\times 10^{-12}$ | **`1.057`** (`2.130`) | $-1.46718\times 10^{-12}$ | **`0.942`** (`0.892`) |

---

## Reviewer Request 1: Consistent Molecular Term, Widened Uncertainties, Revised Tables & Hybrid Framing

> *"1. Please compute the molecular term consistently, or widen the uncertainties to cover it: the headline table takes a published U+FG molecular Hartree-Fock shift minus your own atomic U+FG shift (+0.245, +0.130, +0.034 pp for Se, Te, Po), while your Section [6] gives +0.316, +0.335, +0.211 pp for U+FG and +0.051, +0.080, +0.058 pp for U+PZ. Using your U+FG values changes the binding results from about -0.005, -0.21, -0.36% to +0.07, 0.00, -0.18%, outside the stated errors, so please also revise the model-potential error figures, the updated E_PV table and the claim of having proved and resolved the discrepancy, and describe the result as a hybrid atomic-to-molecular estimate."*

### What Changed
1. **Consistent multi-method computation of $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ (`verify.py` Section `[7A]` and `SOLUTION.md` Result Sec. 2):**
   - Replaced the single-method cross-subtraction (`DIRAC HF - AOC-DHF`) with a transparent multi-method combination spanning **all four consistent Schwinger-inclusive determinations**:
     1. Same-Hamiltonian validated `4c-DKS-SVWN5` SCF `Mol-At` (`U+FG`): `+0.097, +0.163, +0.080 pp`
     2. Same-Hamiltonian validated `4c-DKS-SVWN5` SCF `Pure_Cmol` (`U+FG`, frozen weak ME): `+0.093, +0.160, +0.085 pp`
     3. Published DIRAC X2Cmmf-HF `U+FG` (`2612.21943` Table S15) minus AOC-DHF `U+FG`: `+0.245, +0.130, +0.034 pp`
     4. Published DIRAC relaxed CCSD(T) `U+FG` (`2612.21943` Table 4) minus AOC-DHF `U+FG`: `+0.274, +0.188, +0.124 pp`
   - Adopted the midpoint of this four-method envelope as the central value (`+0.184, +0.159, +0.079 pp`), and explained quantitatively why `U+PZ` (`-0.177, -0.054, +0.020 pp` in validated `4c-DKS-SVWN5`) is reported diagnostically rather than averaged into $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$: `U+PZ` omits the exact Schwinger $(g-2)$ magnetic operator $V_{\mathrm{MAG}}$, whereas its scalar orbital-energy shift agrees with `(U+FG - FG_MAG)` (`-0.123, -0.049, +0.038 pp`).
2. **Widened, live-computed uncertainty budget (`verify.py` Section `[7B]` and `SOLUTION.md` Derivation Sec. 6):**
   - Added the full inter-method half-range ($0.090, 0.029, 0.045$ pp) in quadrature with a conservative long-range model/basis/grid residual ($0.040, 0.050, 0.060$ pp) and the atomic RSS uncertainty ($0.035, 0.046, 0.060$ pp), widening total quoted uncertainties from `0.05, 0.06, 0.08 pp` to **`0.11, 0.08, 0.10 pp`** (conservatively rounded up from exact RSS `0.105, 0.074, 0.096 pp`).
   - Added an explicit assertion in `verify.py` verifying that **every single one of the four consistent molecular determinations** lies strictly within `Hybrid_Bind ± sigma_tot`.
3. **Recomputed all dependent tables (`verify.py` Sections `[7C]`–`[7D]` and `SOLUTION.md`):**
   - Revised the Master Hybrid Benchmark Table, all `U+PZ` and `U+FG` (SS21 & F26) model-potential error figures (now with explicit propagated uncertainties), and the Updated $E_{\mathrm{PV}}$ Table (now computed live in `verify.py` Section `[7D]` with propagated QED uncertainties and exact Table 4 core-increment ratios).
4. **Revised framing and claims throughout `SOLUTION.md` (`Result`, `Claim`, `Which open part`, `Comparison with known results`):**
   - Explicitly described the molecular QED result throughout as a **hybrid atomic-to-molecular estimate**.
   - Withdrew the claim of having "proved and resolved the discrepancy" for the total molecular QED shift; separated what is established directly at the short-range atomic level (the analytical Kuchiev–Flambaum proof + direct 11-diagram BS-QED demonstration of `FG_HF`'s $2.37\text{--}3.68\times$ short-range failure) from the hybrid atomic-to-molecular molecular totals, and explicitly stated that direct two-center molecular one-loop QED loop integration remains open.

### Old vs. New Summary Table (All Revised Headline Quantities)

| Quantity | $\mathrm{H_2Se_2}$ (Old $\to$ **New**) | $\mathrm{H_2Te_2}$ (Old $\to$ **New**) | $\mathrm{H_2Po_2}$ (Old $\to$ **New**) |
|---|---|---|---|
| Section `[6]` `U+FG` `Mol-At` (pp) | $+0.316 \to$ **`+0.097`** | $+0.335 \to$ **`+0.163`** | $+0.211 \to$ **`+0.080`** |
| Section `[6]` `U+PZ` `Mol-At` (pp) | $+0.051 \to$ **`-0.177`** | $+0.080 \to$ **`-0.054`** | $+0.058 \to$ **`+0.020`** |
| Adopted $\delta C_{\mathrm{mol}}^{\mathrm{QED}}$ (pp) | $+0.245 \to$ **`+0.184 ± 0.099`** | $+0.130 \to$ **`+0.159 ± 0.058`** | $+0.034 \to$ **`+0.079 ± 0.075`** |
| Total uncertainty $\sigma_{\mathrm{tot}}$ (pp) | $0.05 \to$ **`0.11`** | $0.06 \to$ **`0.08`** | $0.08 \to$ **`0.10`** |
| **Hybrid $\delta^{\mathrm{bind}}$ (%)** | $-0.005 \pm 0.05 \to$ **`-0.066 ± 0.11`** | $-0.206 \pm 0.06 \to$ **`-0.177 ± 0.08`** | $-0.358 \pm 0.08 \to$ **`-0.313 ± 0.10`** |
| **Hybrid $\delta^{\mathrm{tot}}$ (%)** | $-0.121 \pm 0.05 \to$ **`-0.182 ± 0.11`** | $-0.322 \pm 0.06 \to$ **`-0.294 ± 0.08`** | $-0.474 \pm 0.08 \to$ **`-0.429 ± 0.10`** |
| `U+PZ` error (bind / tot, pp) | $-0.19 / -0.07 \to$ **`-0.12 / -0.01 ± 0.11`** | $-0.12 / -0.01 \to$ **`-0.15 / -0.04 ± 0.08`** | $-0.15 / -0.04 \to$ **`-0.20 / -0.08 ± 0.10`** |
| `U+FG` (SS21) error (bind / tot, pp) | $-1.18 / -1.06 \to$ **`-1.11 / -1.00 ± 0.11`** | $-1.68 / -1.57 \to$ **`-1.71 / -1.60 ± 0.08`** | $-2.02 / -1.91 \to$ **`-2.07 / -1.95 ± 0.10`** |
| `U+FG` (F26) error (bind / tot, pp) | $-1.14 / -1.02 \to$ **`-1.08 / -0.96 ± 0.11`** | $-1.63 / -1.51 \to$ **`-1.66 / -1.54 ± 0.08`** | $-1.97 / -1.85 \to$ **`-2.01 / -1.90 ± 0.10`** |
| Updated $E_{\mathrm{PV}}$ bind ($E_h$) | $-2.2514 \to$ **`-2.2499 ± 0.0025`** ($\times 10^{-15}$) | $-3.3540 \to$ **`-3.3550 ± 0.0027`** ($\times 10^{-14}$) | $-1.2855 \to$ **`-1.2861 ± 0.0013`** ($\times 10^{-12}$) |
| Updated $E_{\mathrm{PV}}$ tot ($E_h$) | $-2.2488 \to$ **`-2.2473 ± 0.0025`** ($\times 10^{-15}$) | $-3.3501 \to$ **`-3.3510 ± 0.0027`** ($\times 10^{-14}$) | $-1.2840 \to$ **`-1.2846 ± 0.0013`** ($\times 10^{-12}$) |
| Shift vs. F26+`U+FG` (bind / tot, %) | $+1.15 / +1.04 \to$ **`+1.09 / +0.97 ± 0.11`** | $+1.66 / +1.54 \to$ **`+1.69 / +1.57 ± 0.08`** | $+2.01 / +1.89 \to$ **`+2.06 / +1.94 ± 0.10`** |

---

## Additional Audit & Code Quality Improvements
- **Primary-source citation fixes:** Verified all 11 citations directly against opened arXiv `.tex`/`.pdf` sources: corrected Kuchiev–Flambaum (`hep-ph/0305053`) to exact **Sec. 2.1, Eq. (2.10)** (`\label{weak}`, accounting for `eqsecnum` numbering in `re.tex`), Flambaum–Ginges (`physics/0507067`) short-range caveat to **Sec. III.A–III.B** (`\label{E1_discussion}`), Shabaev et al. (`physics/0510084`) total binding QED reference from `Table III` (SE-only) to **Sec. II.C (Tables III–V)**, and Ferenc, Salman & Saue (`2501.10027`) venue to `arXiv preprint (2025)` matching the opened preprint; standardized Fabbro (`2612.21943`) references consistently to Tables 4, 6, and S15; updated the earlier-submissions check to note issue `#12937` accurately.
- **Exact algebraic/BLAS speedups & priority-scheduled unified pool (zero physics change, identical printed outputs):**
  - Collapsed the shell-by-shell exchange contraction in `solve_dhf` into a pre-summed kernel $G_{\mathrm{ex}}^{(\kappa,\kappa_b)}$ ($3.9\times$ speedup on Po, $1.4\times 10^{-10}$ agreement on $M_{\mathrm{PV}}$).
  - Replaced dense `518×518` kernel-matrix sparse contractions in `solve_hlike_pnc_qed` with exact rank-1 semi-separable off-diagonal prefix recurrence + compact B-spline diagonal interval blocks (`~1e-15` relative machine-precision identity, $2.5\text{--}3\times$ faster BS-QED).
  - Upgraded DKS Hermitian overlap $S$ and SCF deformation matrix $\Delta V_{\mathrm{mat}}$ builds to zero-copy BLAS `zherk(trans=2)`, cached `build_dkb_au` bases per $\kappa$ inside `_build_mol_rad_basis`, added Pulay DIIS in `solve_atom_ks`, and restricted `Psi4` allocation to $r < 18\,a_0$.
  - Unified all 37 parallel jobs (`4` atomic KS prep + `10` BS-QED + `6` AOC-DHF + `5` no-QED DKS + `12` QED DKS) into a single cgroup-quota-aware priority-scheduled `ProcessPoolExecutor` (`_effective_cpus()` reading `/sys/fs/cgroup/cpu.max`, launching critical-path `ks_prep -> s1 -> s2` ahead of shorter independent tasks). The entire `verify.py` now runs cleanly from `/tmp` in **`42.7s`** (well below the 5-minute limit, exit code `0`, Python 3 stdlib + `numpy` + `scipy` only, zero network calls).
