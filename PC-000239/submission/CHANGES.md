# Revision Summary for Issue #11540 (PC-000239)

This revision addresses all three reviewer requests on Issue `#11540` in full, and updates both `SOLUTION.md` and `verify.py` so every statement, equation, counterexample, citation, and numerical optimum is consistent and reproduced cleanly (`python3 -W error verify.py` run from `/tmp`, exit code `0` in ~27 s).

---

## Request 1: Vanishing condition for $q_{\text{lock}}$ in Theorem 2A (requires BOTH $E_{0,\alpha} = 0$ and $E_{\text{ov},\alpha} = 0$)

**Reviewer request:**
> *"Please correct the statement that q_lock vanishes identically whenever either wire has E0 = 0 (issue text, Theorem 2A summary and README). It also needs that wire's outer coupling (E12 or E34) to vanish, as your Corollary 2 assumes: with u_k = 0.01 µeV, T = 50 mK, both E0 = 0 and E12 = E34 = 5 µeV, your H8 gives q_lock = 0.674 (0.9999999 at 50 µeV). The hybrid-wire test in verify.py only uses a trivial wire with zero outer coupling."*

**Changes made:**
- **Modified sections in `SOLUTION.md`:** `## Result` (item 2), `## Which open part`, `## Derivation` (§1 & §3 Theorem 2A, Corollaries 2–3), `## Verification` (Suite 2), and `## Comparison with known results`.
- **Corrected mathematical statement:** Replaced every instance of "$q_{\text{lock}} = 0$ whenever either wire has $E_{0,\alpha} = 0$" with the proved condition: $q_{\text{lock}}^{(M)} \equiv 0$ identically whenever at least one wire has **both** vanishing inner coupling and vanishing outer coupling ($E_{0,\text{top}} = E_{12} = 0$ or $E_{0,\text{bot}} = E_{34} = 0$). Explicitly derived the general numerator $f_t^{(+)}f_b^{(M)} + f_t^{(-)}f_b^{(-M)}$ and the outer–hidden duality $(\gamma_k \leftrightarrow \tilde{\gamma}_k, E_{0,\alpha} \leftrightarrow E_{\text{ov},\alpha})$ of $H_8$ showing why $E_{0,\alpha} = 0$ alone does not force $q_{\text{lock}} = 0$ when $E_{12}, E_{34} \neq 0$.
- **Updated `verify.py` (Suite 2):**
  - Fixed the assertion condition from `if E0t == 0.0 or E0b == 0.0:` to `if (E0t == 0.0 and E12 == 0.0) or (E0b == 0.0 and E34 == 0.0):`.
  - Added 16D Fock exact-diagonalization and closed-form verification across all 9 benchmark regimes (max error $= 1.55 \times 10^{-15}$) plus 100 randomized signed asymmetric configurations (max error $= 3.55 \times 10^{-15}$):
    - Both wires $E_0 = 0, E_{12} = E_{34} = 5\,\mu\text{eV}, u_k = 0.01\,\mu\text{eV} \implies q_{\text{lock}}^{(\pm 1)} = \mathbf{0.674345}$ (matching the reviewer's `0.674`).
    - Both wires $E_0 = 0, E_{12} = E_{34} = 50\,\mu\text{eV}, u_k = 0.01\,\mu\text{eV} \implies q_{\text{lock}}^{(\pm 1)} = \mathbf{0.99999992}$ (matching the reviewer's `0.9999999`).
    - Hybrid wire ($E_{0,\text{top}} = 30\,\mu\text{eV}, E_{0,\text{bot}} = 0$) with **nonzero** outer coupling $E_{34} = 5\,\mu\text{eV}$: $q_{\text{lock}}^{(+1/-1)} = \mathbf{0.03626 / 0.03949}$ at $E_{12} = 0.2\,\mu\text{eV}, u = [0.1, 0.2, 0.3, 0.4]\,\mu\text{eV}$, and $q_{\text{lock}} = \mathbf{0.674347}$ at $E_{12} = 5\,\mu\text{eV}, u_k = 0.01\,\mu\text{eV}$ (in contrast to $q_{\text{lock}} = 0$ when $E_{0,\text{bot}} = E_{34} = 0$).

---

## Request 2: Restate four-mode ps-ABS falsification strictly as conditional on the assumed mimic class (including post-selection $u_k \to 0$ survival and $E_0 \neq 0$ counterexample)

**Reviewer request:**
> *"Please restate the claim that the four-mode test falsifies all trivial ps-ABS mimics (including post-selected ones) as conditional on the assumed mimic class, or prove those assumptions for trivial wires. With E0 = 5 µeV on both wires, E12 = E34 = 0 and u_k = 0.01 µeV, q_lock = 0.674 and your noiseless two-tetron code gives F = 0.89 and D_min = 0.48. After post-selection, P_outer also survives as u_k tends to 0, since your backaction factor at eta = 0.003 is about 0.99998 per measurement."*

**Changes made:**
- **Modified sections in `SOLUTION.md`:** `## Result` (intro, items 3–4), `## Which open part`, `## Derivation` (§1, §4 Theorem 2B, §5 Theorem 2C), `## Verification` (Suites 3, 4, 6c, 7e), and `## Comparison with known results`.
- **Conditional restatement of Theorem 2C:** Removed all unconditional claims ("falsifies all trivial ps-ABS mimics", "universal ceiling beyond all trivial subgap mimics"). Restated Theorem 2C's $F_{[\mathcal{SH}]}, F_{[\mathcal{HS}]} \le 2/3, D_{\min} = 0$ ceiling strictly as **conditional on the thermally initialized decoupled-end trivial ps-ABS mimic class** ($q_{\text{lock}} = 0$, i.e., $E_{0,\alpha} = E_{\text{ov},\alpha} = 0$ on at least one wire, or thermally unlocked $|E_{0,\alpha}|, |E_{\text{ov},\alpha}| \ll k_B T$, realized in long trivial wires with well-separated end states such as $L = 3.0\,\mu\text{m}$ in Suite 6).
- **Explicit bulk-coupled out-of-class counterexample (verified in Suite 4b & Suite 7e):**
  - $E_{0,\text{top}} = E_{0,\text{bot}} = 5\,\mu\text{eV}, E_{12} = E_{34} = 0, u_k = 0.01\,\mu\text{eV}, T = 50\text{ mK}$ (noiseless, all three wirings A, B, C):
    $$q_{\text{lock}} = \mathbf{0.674345}, \qquad F_{[\mathcal{SH}]} = F_{[\mathcal{HS}]} = \mathbf{0.8914}, \qquad D_{\min} = \mathbf{0.4768}$$
    (reproducing the reviewer's `0.674`, `0.89`, `0.48`).
  - Added **Suite 6c** in `verify.py` demonstrating microscopically in 1D Rashba–Zeeman–$s$-wave BdG ($V_Z = 0.95 V_{Zc}$) that shortening a trivial smooth-barrier wire from $L = 3.0\,\mu\text{m}$ to $1.4\,\mu\text{m}$ raises $E_0$ from $0.139$ to $8.143\,\mu\text{eV}$ ($q_{\text{lock}}: 0.00266 \to 0.94409$, accompanied by $E_{12}: 0.174 \to 2.243\,\mu\text{eV}$), directly illustrating the physical length-scale boundary of the decoupled-end mimic class.
- **Revised Theorem 2B (active post-selection survival regime, verified in Suite 3c):**
  - Retitled from "Active Post-Selection Loophole Closure" to "Post-Selected Outer-Parity Decay Laws & Fine-Tuned Survival Regime".
  - Explicitly verified in Suite 3c that at smooth-barrier $\eta_a = \eta_b = 0.003$, $\Lambda_{\text{back}}(0.003, 0.003) = \mathbf{0.99998200}$ per measurement and $\Lambda_{\text{back}}^5 = \mathbf{0.999910}$ across a 5-measurement $[\mathcal{SH}]/[\mathcal{HS}]$ sequence, so post-selected $P_{\text{outer}}$ **survives** as $u_k \to 0$ ($u_k \ll 0.05\text{ neV}$).
  - Clarified which complementary physical diagnostics are required beyond four-mode braiding alone to separate topological MZMs from bulk-coupled ($E_0 \gtrsim k_B T, E_{12} \approx 0$) or actively post-selected fine-tuned ($u_k \to 0, \eta \ll 1$) mimics: (i) thermal (un-post-selected) initialization, (ii) local end-barrier gate perturbation checks $\delta V_{\text{loc}}$, and (iii) wire-length / bulk-gap scaling.

---

## Request 3: Replace coarse-grid adiabatic "hard global ceilings" with converged numerical optima and state them as numerical findings (not a proof)

**Reviewer request:**
> *"Please correct the adiabatic 'hard global' ceilings, which are maxima over a coarse (u, T) grid and are exceeded inside your stated domain using your own run_braid_so10 and cov_init (E0 = 0, eta = 0.003, equal u). At u = 7.054 µeV, T = 0.040 ns the two-speed witness is 0.171, not at most 0.090. At u = 0.966 µeV, T = 0.842 ns min(F_ord, W) is 0.304, not at most 0.251. Both values are stable under time-step refinement. Report converged optima and call them numerical findings, not a proof."*

**Changes made:**
- **Modified sections in `SOLUTION.md`:** `## Result` (item 5), `## Which open part`, `## Derivation` (§6 Theorem 2D — split explicitly into "Analytical Part (Exact Operator Identities)" vs. "Converged Numerical Findings — Not an Analytical Proof"), `## Verification` (Suite 5 + convergence table), and `## Comparison with known results`.
- **Upgraded numerical search & convergence verification (`verify.py` Suite 5):**
  - Replaced the coarse 23$\times$18 grid (`n_steps = 24`, which both missed narrow ridges between grid points and suffered piecewise-constant Trotter aliasing at large $T$) with a dense 232$\times$69 4th-order Gauss–Legendre Magnus scan (independently stress-tested against a 132,616-point scan, 10,000 random/boundary probes, and 7-box partitioned `scipy.optimize.differential_evolution`) followed by multi-start continuous `scipy.optimize.minimize` (Nelder–Mead) refinement with smoothly pinned step counts per seed.
  - Verified every converged optimum—and both reviewer benchmark points—directly using the original 10$\times$10 `run_braid_so10` and `cov_init` under time-step refinement `n_steps = 64, 128, 256` (all converged to $|\Delta_{256-128}| < 10^{-5}$; also cross-checked at `n_steps = 512`). Documented `cov_init`'s assumptions and noted that relaxing equal-$u$ or changing the initial covariance can shift the fast-ramp interference peak.
- **Before vs. After adiabatic numbers** (equal $u$, $E_0 = E_{\text{ov}} = 0$, $\eta = 0.003$, $(u, T_{\text{leg}}) \in [0, 50]\,\mu\text{eV} \times [0.030, 1.524]\text{ ns}$; $T_{\text{leg}} \in [0.030, 0.762]\text{ ns}$ for $W_{2\text{spd}}$ so $2T_{\text{leg}} \le 1.524\text{ ns}$, with global optimum verified unchanged up to $T_{\text{leg}} \le 1.524\text{ ns}$):

| Quantity | Previous coarse-grid claim | Reviewer check point (`ns=256`) | New converged optimum (`ns=256`) | Status / Framing |
|---|---:|---:|---:|---|
| $\max \min(F_{\text{ord}}, W_{\text{comp}}^{\text{chiral}})$ (global) | `0.2513` at `(0.87, 0.960)` | `0.30342` at `(0.966, 0.842)` | **`0.33093`** at `(16.7764, 0.03356)` [fast-ramp] | Converged numerical finding |
| $\max \min(F_{\text{ord}}, W_{\text{comp}}^{\text{chiral}})$ ($T \ge 0.15\text{ ns}$) | `0.2513` at `(0.87, 0.960)` | `0.30342` at `(0.966, 0.842)` | **`0.30501`** at `(0.9834, 0.82800)` [slow-ramp] | Converged numerical finding |
| $\max(F_{\text{ord}} \cdot W_{\text{comp}}^{\text{chiral}})$ (global) | `0.1086` | `0.09471` at `(0.966, 0.842)` | **`0.12045`** at `(16.4845, 0.03378)` [fast-ramp]; **`0.11390`** at `(0.8051, 1.01615)` [slow-ramp] | Converged numerical finding |
| $\max W_{2\text{spd}}(T, 2T)$ (global) | `0.0900` at `(6.58, 0.095)` | `0.17111` at `(7.054, 0.040)` | **`0.17126`** at `(6.9621, 0.04063)` [fast-ramp]; **`0.10555`** at `(1.7282, 0.54947)` [slow-ramp] | Converged numerical finding |
| Separation vs. Topo MZM ($W_{2\text{spd}} = 0.9935$) | `11x` | — | **`5.80x`** (`0.9935 / 0.17126`) | Numerical comparison (not a proof) |

- Removed all occurrences of "hard global ceiling", "global Pareto bound", and "proven ceiling $W_{2\text{spd}} \le 0.090$" from `SOLUTION.md` and `verify.py`.

---

## Additional Cleanups & Consistency Audits

- **Majorana & Pauli conjugation identities in `SOLUTION.md` (§1, §2, §5, §6) & `verify.py` (Suites 2a, 4a):** Corrected sign conventions ($Y_B = +i\gamma_1\gamma_3$, $-i\gamma_2\gamma_4 = P_{\text{outer}}Y_B$, $B_{jk} = \exp(-\frac{\pi}{4}\gamma_j\gamma_k)$) and fixed the $P_{\text{outer}} = -1$ Pauli conjugations in Theorem 2C Cases B and C ($SH \mapsto Y(SH)Y = (SH)X, HS \mapsto Y(HS)Y = (HS)Z$ for Case B; $SH \mapsto Z(SH)Z = (SH)Y, HS \mapsto Z(HS)Z = (HS)X$ for Case C), with direct matrix assertions added in `verify.py` Suite 4a (including noisy $q_{\text{lock}} = 0$ checks across all three wirings).
- **Noise-model & citation precision (`SOLUTION.md`, `verify.py`):** Clarified that Theorem 2C's closed-form $\lambda_z = e^{-2\sigma_\theta^2}$ assumes per-step quasistatic (step-uncorrelated) phase noise (noting that fully sequence-correlated DC noise yields an even stricter bound, $< 0.120\text{ neV}$ vs. $0.141\text{ neV}$ for projected InAs–Pb). Corrected equation/figure references (`arXiv:2502.12252` Eqs. 11–16, App. B Eqs. 25–30, and Fig. 5; `arXiv:2507.08795` App. A Eqs. 2 & 19; `arXiv:2610.07169` Eqs. 5–7), distinguished projected/BdG-modeled InAs–Pb readout benchmarks from measured values in `arXiv:2606.03884`, added `arXiv:1610.08958`, updated DOI metadata for `2410.17014` and `2507.00128`, verified all 20 listed sources directly from downloaded arXiv/Crossref manuscripts, and updated the earlier-submissions paragraph to accurately document Issues `#11292` and `#11540`.
