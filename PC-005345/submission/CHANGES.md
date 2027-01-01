# Revision Summary for PC-005345 (Issue #12927)

All reviewer revision requests from issue `#12927` have been addressed in full in `SOLUTION.md` and `verify.py`.

## Request 1: Correct Section 1.3 $\mathcal{O}(\Phi^8)$ $U(3)\times U(3)$ & $SU(3)\times SU(3)$ fixed-point counts and add reproducible $U(3)\times U(3)$ multi-start search to `verify.py`

- **What was wrong previously**:
  - Section 1.3 falsely claimed that at $\mathcal{O}(\Phi^8)$, *"the most stable nontrivial fixed point is $O(18)$ (`RD = 2` in $U(3)\times U(3)$, `RD = 3` in $SU(3)\times SU(3)$), while all other solutions have `RD >= 5`."*
  - `verify.py` only ran a 50-start search in the 16D $SU(3)\times SU(3)$ sector (with a tight `maxfev=150` and `max|c|<20` cutoff) and did not run any multi-start search in the 10D $U(3)\times U(3)$ sector.
  - Section 1.3 also quoted approximate Homotopy B bifurcation values for $\tilde{C}_2^3$ (`s ≈ 0.027`, `s ≈ 0.075`, fold `s ≈ 0.34`) that were not directly asserted in `verify.py`.

- **What was changed (old vs new numbers)**:
  - **10D $U(3)\times U(3)$ at $\mathcal{O}(\Phi^8)$**:
    - Retracted the false `RD >= 5` claim and tabulated the complete catalog of 6 nontrivial fixed points found across a deterministic 120-start live search in `verify.py` (corroborated offline by 26,400 wide-range starts), with zero `RD = 1` solutions:
      - $O(18)_8$: `RD(10D) = 2`, `RD(16D) = 3`, $(\bar{m}^2, \bar{g}_1, \bar{g}_2) = (-0.37220, +0.43435, 0)$, bounded octic $\min_{I_1=1} V_8 = +0.1231 > 0$.
      - **$U_{3a}$** (reviewer's second example): **`RD(10D) = 3`** (`-2.0059, -1.1289, -0.9274`), `RD(16D) = 5` (relevant axial evals `-1.5203, -0.4533`), $(\bar{m}^2, \bar{g}_1, \bar{g}_2) = (-0.03559, +0.05588, +0.15798)$, $\min_{I_1=1} V_8 = -0.1586 < 0$.
      - **$U_{3b}$** (reviewer's first example): **`RD(10D) = 3`** (`-2.0164, -1.4153, -0.9187`), `RD(16D) = 6` (relevant axial evals `-1.7950, -0.3293, -0.2525`), $(\bar{m}^2, \bar{g}_1, \bar{g}_2) = (-0.06988, +0.24981, -0.26556)$, $\min_{I_1=1} V_8 = -0.5788 < 0$.
      - **$U_{4a}$**: **`RD(10D) = 4`**, `RD(16D) = 6`, $(-0.03138, +0.08212, +0.01896)$, $\min_{I_1=1} V_8 = -0.0302 < 0$.
      - **$U_{4b}$**: **`RD(10D) = 4`**, `RD(16D) = 7`, $(-0.04133, +0.08270, +0.11167)$, $\min_{I_1=1} V_8 = -0.1446 < 0$.
      - **$O(18)_{\rm sp}$**: `RD(10D) = 5`, `RD(16D) = 8`, $(-0.02894, +0.08081, 0)$, $\min_{I_1=1} V_8 = -0.0213 < 0$.
    - Explicitly reported that all 5 non-$O(18)$ 10D roots have unbounded octic potentials ($\min V_8 < 0$), near-Gaussian leading eigenvalues ($\theta_1 \approx -2.00$ to $-2.02$), and collapse to global $O(18)$ when used to seed the global functional $U(\rho)+C(\rho)\tau$ solver (verified live in Pillar 3 of `verify.py`).
  - **16D $SU(3)\times SU(3)$ at $\mathcal{O}(\Phi^8)$**:
    - Rechecked via an upgraded deterministic 120-start live search in `verify.py` (corroborated offline by 14,000 wide-range starts) and retracted the false `RD >= 5` claim here as well.
    - Confirmed zero `RD = 1` and zero `RD = 2` solutions, and tabulated all five catalogued `RD(16D) <= 4` nontrivial fixed points:
      - $O(18)_8$: `RD(16D) = 3`, $\min V_8 = +0.1231 > 0$.
      - **$A_3^{(8)}$** (anomalous $SU(3)^2$, tying $O(18)_8$ at `RD = 3`): `RD(16D) = 3` (`-4.8237, -2.6615 ± 2.4573i`, 8 complex evals), $(\bar{m}^2, \bar{g}_1, \bar{g}_2, \bar{a}, \bar{a}_2) = (-0.32642, +1.82006, -1.53682, -1.80905, +4.9838)$, $\min V_8 = -6.479 < 0$.
      - **$A_4^{(8)}$** (anomalous $SU(3)^2$): `RD(16D) = 4` (10 complex evals), $(-0.33582, +1.16310, -1.41771, -1.07256, +1.6030)$, $\min V_8 = +0.716 > 0$.
      - **$Z_{4\pm}^{(8)}$** ($\mathbb{Z}_2^{(A)}$-symmetric pair): `RD(16D) = 4` (2 complex evals), $(-0.19903, +0.48194, -0.38952, 0, \pm 6.0746)$, $\min V_8 = -3.420 < 0$, verified to be exact images of each other under the $\mathbb{Z}_4^{(A)}$ phase rotation $\Phi \to e^{i\pi/6}\Phi$ to `4.37e-13`.
  - **Homotopy B for $\tilde{C}_2^3$ (corrected & verified live in `verify.py`)**:
    - Replaced unverified approximate values (`s ≈ 0.027`, `0.075`, fold `≈ 0.34`) with bisected values verified live in `verify.py`: `s_Hopf1^(B) = 0.02610519` (`RD: 1 -> 3`), `s_Hopf2^(B) = 0.07479129` (`RD: 3 -> 5`), and `s_fold^(B) = 0.42950947` (`RD: 5 -> 6`, `det J: -1.68 -> +3.70e-2`).
  - **Verification script upgrades (`verify.py`)**:
    - Embedded both the deterministic 120-start 10D $U(3)\times U(3)$ search and upgraded 120-start 16D $SU(3)\times SU(3)$ search, plus 12 targeted Taylor-seeded global Chebyshev starts for $\tilde{C}_2^3, U_{3a}, U_{3b}$.
    - Enforced single-threaded BLAS/OpenMP (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`) before importing `numpy`/`scipy`. Verified from `/tmp` with `python3 -I -B -W error verify.py`, exit `0` with zero warnings.

## Request 2: Narrow headline claims ("exact refutation" of all published fixed points, "global non-existence", "proves" annihilation)

- **What was overstated previously**:
  - Result #1 claimed *"Exact refutation of all published 3D LPA FRG $N_f = 3$ continuous-transition fixed points ... and global non-existence in $V(\Phi) = U(\rho) + C(\rho)\tau$"*.
  - Section 1.3 and Result #1 stated that homotopy continuation *"proves that $\tilde{C}_2^3$ annihilates..."* and Section 1.4 claimed the 60-start global Chebyshev search *"establishing nonperturbatively within the $U(\rho)+C(\rho)\tau$ LPA truncation that $\tilde{C}_2^3$ is a $\mathcal{O}(\Phi^6)$ polynomial artifact"*.
  - `Which open part` claimed the work *"Resolves in the negative whether either ... $\tilde{C}_2^3$ or ... $A_{1*}^3$ survives ..."*.

- **What was changed**:
  - Removed all occurrences of *"exact refutation"* of all published fixed points, *"global non-existence"*, *"proves"* annihilation, and *"establishing nonperturbatively"* non-existence across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
  - Explicitly separated **algebraically/structurally established results** from **numerical evidence within specific FRG truncations**:
    - At $\mathcal{O}(\Phi^6)$, stated precisely that the unprojected 9D Jacobian **directly overturns** the one-relevant-direction status of $A_{1*}^3$ (`RD: 1 -> 3`, despite $\min\mathrm{Re}\,\mathrm{spec}(J_{mm}) = +2.4275 > 0$) and of $\tilde{C}^{N_f}$ for $N_f \ge 4$ (`N_f^Hopf = 3.51446951`) and $C_1^\infty$ (`RD: 1 -> 4`), **while leaving the relevant-direction count of $\tilde{C}_2^3$ unchanged** (`RD = 1` in 6D $U(3)\times U(3)$, `RD = 2` in 9D $SU(3)\times SU(3)$) with a complex irrelevant pair ($+0.3546 \pm 4.2880i$), shifted $y_t = -1.1181$, and $\bar{g}_2 = -0.620423 < 0$.
    - Explicitly qualified all $\mathcal{O}(\Phi^8)$ homotopy branch-tracking folds (Homotopies A and B, LPA' $\eta \in [0, 0.20]$), multi-start 10D/16D searches, and global Chebyshev searches in $U(\rho)+C(\rho)\tau$ as **numerical evidence within those specific truncations**, not a mathematical proof that no IR-stable fixed point exists in the full algebraic system or beyond LPA'.
