# Revision Summary for PC-007177 (Issue #15097)

This revision addresses all three reviewer requests from Issue #15097 (`pc-intake:revision-1`), audited directly against the primary arXiv LaTeX/PDF sources and verified by our standalone script [`verify.py`](verify.py) (exit code `0`, runtime `102.3 s`).

---

## Request 1
> *"Please correct the benchmark '(+0.03, -0.016, +0.064)' for spherical SLy4 199Hg, attributed to Ban et al. Table IV (Result item 1, Verification, verify.py assertion): Table IV of arXiv:1003.2598 has only deformed SLy4 rows, and its one spherical 199Hg row is SkM\*. Give the exact location of the value or remove this comparison and the claims of agreement based on it."*

### How Addressed
- **Root-cause audit:** Inspecting the LaTeX source `arxiv.tex` of `arXiv:1003.2598` revealed that `(+0.03, -0.016, +0.064)` originated from a **commented-out draft line** on line 641 (`%SLy4 & & 0 & 0 & 0.03 & -0.016 & 0.064 &\tc{HFB, sph, dir}\\`) that does **not** appear in the compiled PDF of `arXiv:1003.2598` or in published Table IV of *Phys. Rev. C* **82**, 015501 (2010).
- **Exact changes made:**
  - Completely **removed** the unpublished `(+0.03, -0.016, +0.064)` spherical `SLy4` benchmark, its assertion in `verify.py` (formerly line 1626), its row in the `Comparison with known results` table, and all claims of agreement based on it in `SOLUTION.md` (`Result` item 1, `Derivation` Section 3, and `Verification` item 3).
  - Restricted our Ban *et al.* (2010) Table IV spherical $^{199}\text{Hg}$ benchmark strictly to the **sole published spherical $^{199}\text{Hg}$ row**: `SkM*` HFB ($\beta = 0$, no projection) $(+0.041, -0.027, +0.069)$, matched by our `SkM*` `skyrme` $(+0.0391, -0.0225, +0.0707)$ and `no_ds` $(+0.0404, -0.0271, +0.0729)$ (alongside the verified published Table I $^{57}\text{Ni}, ^{209}\text{Pb}$ and Table II $^{211}\text{Rn}$ benchmarks). Also listed Ban *et al.* Table III's unprojected deformed HF `SLy4` row ($\beta = -0.13$: $(+0.039, -0.019, +0.066)$) clearly labeled as a deformed calculation.

---

## Request 2
> *"Please withdraw or recompute the 'projected-DFT' estimate a1 = -0.013 +- 0.011 (Result item 4 and the last table row). It applies the roughly 1/3 projection reduction, which Ban et al. obtain for deformed solutions, to your spherical result, although they state that the spherical SkM\* solution needs no projection."*

### How Addressed
- **Completely withdrew** the invalid spherical $\times (1/3)$ `projected-DFT` estimate $a_1 \approx -0.013 \pm 0.011\,|e|\,\mathrm{fm}^3$ from `SOLUTION.md` (`Result` item 4, `Which open part`, and the last row of the `Comparison with known results` table).
- Explicitly stated that a spherical $J^\pi = 1/2^-$ state (such as our spherical Skyrme solutions and Ban *et al.*'s spherical `SkM*` HFB minimum in Table IV) already has good total angular momentum $J = 1/2$ and needs **no projection**, whereas the $\sim 1/3$ angular-momentum-projection reduction found by Ban *et al.* (Tables III–IV) applies strictly to symmetry-breaking deformed intrinsic states ($\beta \approx -0.10$ to $-0.13$).
- Reported our rigorously computed **spherical Skyrme linear-response** result ($a_1^{\text{sph}} = -0.0384 \pm 0.0207\;(\text{EDF + time-odd}) \pm 0.002\;(\text{pairing}) \pm 0.002\;(\text{SRC/exch})\,|e|\,\mathrm{fm}^3$, realistic spin-stable range $[-0.0591, -0.0176]\,|e|\,\mathrm{fm}^3$) cleanly alongside—and strictly separated from—Ban *et al.*'s published deformed-projected results ($[-0.006, +0.005]\,|e|\,\mathrm{fm}^3$), narrowing `## Claim` (`partial result`) and `## Which open part` accordingly to note that deformed AMP and triaxial GCM are not computed here.

---

## Request 3
> *"Please restrict the statement that a1 < 0 for all six functionals and all four time-odd prescriptions, and state that the SkO and SkO' table rows use landau_04_12. verify.py tests four prescriptions only for SkM\* and SLy4, and running your code for SkO' with 'skyrme' gives a1 = +0.78, apparently because the 1+ response operator has a negative eigenvalue (spin instability)."*

### How Addressed
- **Explicit labeling of `SkO` and `SkO'` baseline rows:** Added an explicit `Time-odd` column to the main spherical $^{199}\text{Hg}$ decomposition table in both `SOLUTION.md` (`Verification` item 3) and `verify.py` (`[3]`), stating explicitly that `SkM*`, `SLy4`, `SIII`, and `SV` use native `'skyrme'`, while `SkO` and `SkO'` use `'landau_04_12'` ($g_0 = 0.4, g_0' = 1.2, C_t^{\Delta s} = 0$).
- **Full 6 $\times$ 4 = 24 stability & Schiff audit added to `verify.py` (`[5a]`) and `SOLUTION.md`:**
  - Implemented `check_spin_stability(...)` in `verify.py` to compute exact lowest eigenvalues of both the $J^\pi = 1^+$ ($6N_r \times 6N_r$, cross-checked against exact dense $1200\times 1200$ `eigvals` on `SkO' (skyrme)` to $1.1\times 10^{-15}$) and $J^\pi = 0^-$ ($2N_r \times 2N_r$, exact dense `eigvals`) static RPA response operators $M = I - \chi_0 V_{\text{res}}$ for **all 24** `(functional, time-odd)` combinations.
  - **Restricted the $a_1 < 0$ statement precisely** to the **22 of 24 spin-stable combinations** ($\lambda_{\min}(1^+) \ge +0.4734 > 0$ and $\lambda_{\min}(0^-) \ge +0.5823 > 0$), every single one of which yields $a_1 < 0$ (spanning $[-0.0703, -0.0026]\,|e|\,\mathrm{fm}^3$ across all 6 EDFs, and $[-0.0591, -0.0176]\,|e|\,\mathrm{fm}^3$ across the 10 realistic-$K_\infty$ spin-stable combinations with `skyrme`/`no_ds`/`landau_04_12`).
  - **Diagnosed both spin-unstable combinations quantitatively:**
    1. **`SkO` (`skyrme`, $C_0^{\Delta s} = +70.37\,\mathrm{MeV\,fm}^5$):** **6 negative eigenvalues in $1^+$** ($\lambda_{\min}(1^+) = -0.8093$) and **3 negative eigenvalues in $0^-$** ($\lambda_{\min}(0^-) = -0.9504$), reproducing the known finite-size spin instability of `SkO` above $C_0^{\Delta s} \gtrsim 35\,\mathrm{MeV\,fm}^5$ (Schunck *et al.*, 2010, Sec. IV.D). Cross-channel `CD_core = -0.0175`, `rearr = -0.0233` ($\text{C+D+rr} = -0.0409$), yielding an unphysical $a_1 = -0.0554$.
    2. **`SkO'` (`skyrme`, $C_0^{\Delta s} = +42.79\,\mathrm{MeV\,fm}^5$):** **1 negative eigenvalue in $1^+$** ($\lambda_{\min}(1^+) = -0.0809$) and **1 negative eigenvalue in $0^-$** ($\lambda_{\min}(0^-) = -0.0465$). Because both eigenvalues lie just below zero, inverting $M_{1^+}$ and $M_{0^-}$ produces resonant pole-crossing amplification in both channels ($A_{\text{pol}} = +0.0885$, $B_{\text{scr}} = -0.1610$) and explodes their bilinear cross-channel coupling to `CD_core = +0.7009`, `rearr = +0.1565` ($\text{C+D+rr} = +0.8574$), flipping total $a_1$ to **`+0.7836`** (reproducing the reviewer's $+0.78$, and inverting $a_0 = -0.0794$, $a_2 = -0.1769$).
  - Demonstrated directly that setting only $C_t^{\Delta s} = 0$ (`no_ds`, keeping native Skyrme $C_t^s[\rho_0]$) immediately removes all negative eigenvalues in both `SkO` ($\lambda_{\min}(1^+) = +0.7400$, $\lambda_{\min}(0^-) = +1.0000$, $a_1 = -0.0407$) and `SkO'` ($\lambda_{\min}(1^+) = +0.6759$, $\lambda_{\min}(0^-) = +1.0000$, $a_1 = -0.0453$), and decomposed the realistic-$K_\infty$ spherical uncertainty budget without double-counting into fixed-prescription pure EDF spreads (`no_ds`: $-0.0348 \pm 0.0105$; `landau_04_12`: $-0.0450 \pm 0.0141$) and per-EDF time-odd shifts ($\pm 0.007\text{--}0.008\,|e|\,\mathrm{fm}^3$).

---

## Additional Minor Corrections Caught During Primary-Source Audit
- Fixed `SkO'` bare Diagram A citation in `SOLUTION.md` so all three channels come consistently from `A_bare(dir+exch) = (+0.0346, +0.0865, +0.0652)` (previously mixed direct $a_1 = +0.0851$ with direct+exchange $a_2 = +0.0652$), and verified exact `0.5*A_bare(d+e) - 0.25*B_bare(d+e)` values directly in `verify.py`.
- Corrected authorship of `arXiv:2607.01443` from "J. de Vries *et al.*" to single-author "J. de Vries" and updated `Comparison with known results` to reference Issue #15097 and both Dmitriev & Sen'kov (2003) $a_0 = +0.0004$ and Dmitriev *et al.* (2005) $a_0 = +0.00004$.
- Memoized the radial Gaussian multipole kernels and time-odd-independent exchange / `A_red` matrices in `verify.py` (bit-for-bit identical physics), reducing total runtime to `102.3 s` even with the expanded 24-combination stability audit and exact dense $1200\times 1200$ check.
