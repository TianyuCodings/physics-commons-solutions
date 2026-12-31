# Revision Log for PC-001495 (`PC-1495`, Issue `#12709`)

This revision addresses both reviewer requests from issue `#12709` (`pc-intake:revision-1`), plus secondary accuracy and citation audits completed during verification.

---

## Reviewer Request 1 — False Vacuum Trapping of `gen(400, 100)` & Minimum-Finder Search Boundaries

**Reviewer request:**
> The reported vacuum trapping of `gen(400,100)` comes from a search limit in the code: `eval_broken_min_3d` looks for the broken minimum only up to `v/sqrt(T) = 4.5` (`3.8` in the global fallback), and near `71.5 GeV` the minimum moves past `4.5` and is treated as absent; with both limits raised to `14` on a finer grid, your own functions give nucleation at `Tn` of about `68.1 GeV` with `xi_n` of about `5.0`, so please correct this claim, make the search widen or fail loudly at its boundary, add this point to `verify.py`.

**Changes made:**
1. **Repaired all broken-minimum finders in `verify.py` (`eval_broken_min_3d`, `solve_2doublet_3d_Tc`, `solve_2field_fast`):**
   - Raised the initial search domain from `v/sqrt(T) = 4.5` (`3.8` in global fallback, `2.8` in `solve_2doublet_3d_Tc`, `5.5` in `solve_2field_fast`) to **`xi_max_init = 14.0`** on a fine grid (`>= 84` points, step `<= 0.17`).
   - Added **automatic domain widening** up to `xi_max_cap = 28.0` whenever a local bracket presses against its upper bound or the global scan is still descending at `xi_hi`.
   - Added **fail-loudly boundary guards** raising `RuntimeError` if a descending broken minimum ever reaches `xi_max_cap` (and fixed `analyze_benchmark_full` so `RuntimeError` is re-raised rather than caught by `except Exception`).
   - Added an explicit unit test in `verify.py` Module 4a confirming that calling `eval_broken_min_3d(..., xi_max_init=4.0, xi_max_cap=4.5)` on `gen(400, 100)` at $T = 68.1\,\mathrm{GeV}$ raises `RuntimeError`.
2. **Corrected the `gen(400, 100)` claim and added it to `verify.py` (Modules 4 & 5) and `SOLUTION.md`:**
   - Removed the false "vacuum trapping ($S_3/T \ge 246.2$ down to $71.5\,\mathrm{GeV}$)" claim everywhere in `SOLUTION.md` (`Result`, `Verification` Table 3, `Comparison with known results`).
   - Verified `gen(400, 100)` directly via both `analyze_benchmark_full` (calling the repaired `eval_broken_min_3d`) and `solve_2field_fast`, and audited all other benchmarks up to $v/\sqrt{T} = 16$ confirming no other benchmark crossed the old $4.5$ cap (all others have $\xi_n \le 4.03$).
   - Transparently documented the broken-phase high-$T$ caveat ($m_\Phi/T_n = 5.88$, $v_n = \xi_n T_n = 340.7\,\mathrm{GeV} > v_{\rm EW}$, raw $c_{s,b}^2 = 0.085$ hitting the $0.15$ EOS floor).

**Old vs. New Numbers (`gen(400, 100)`):**

| Quantity | Previous submission (`#12709`) | Revised submission |
|---|---|---|
| Status | Vacuum trapped ($S_3/T \ge 246.2$ to $71.5\,\mathrm{GeV}$) | **Nucleates cleanly** (`status = 'ok'`) |
| $T_c$ / $\xi_c$ / $L/T_c^4$ | Not tabulated | **`79.81 GeV` / `3.431` / `10.20`** |
| $T_n$ / $\xi_n$ | None (search cap at $\xi = 4.5$) | **`68.08 GeV` / `5.004`** (`68.07 GeV / 5.005` via `analyze_benchmark_full`) |
| $\beta/H_n$ / $\alpha_n$ | None | **`1206` / `0.3768`** (`cb2 = 0.150`, raw `0.085`) |
| $v_w^{\rm LTE}$ / $\Upsilon$ / $\mathrm{SNR}_{7\rm yr}$ (no $\Upsilon$) | None | **`0.492` (hybrid; `1.000` unclipped) / `0.0049` / `5.02e-2` (`10.3`)** |
| $\Lambda_{2\pi} / \Lambda_{\rm uni} / \Lambda_{4\pi}$ / $\kappa_\lambda^{(1L)}$ | Not tabulated | **`0.82 / 2.30 / 4.57 TeV` / `1.751`** |

---

## Reviewer Request 2 — Large-$M$ Ultrasoft Branch `(875.9, 800) GeV` & High-$T$ Validity Condition Across Parameter Space

**Reviewer request:**
> The general statement that no perturbatively controlled decoupled 2HDM reaches `x_c <= 0.025` (and that every EWBG-capable transition needs a light second doublet) is not established by the `M = 150, 200` and `250 GeV` slices, because your stated criteria do not exclude it at larger `M`: for degenerate aligned scalars with `lambda2 = 0.5`, `(m_Phi, M) = (875.9, 800) GeV` gives `x_c = 0.0245`, `eps_dec = 0.25` and `R6 = +0.92` (with `T_hi` in `solve_ultrasoft_lattice_Tc` raised to `300 GeV`); this is probably not a physical window (`kappa_lambda` is about `1.1` and `M/(pi T_c)` about `1.3`, which strains the high-temperature expansion), so please either restrict the claim to the slices actually tested or state the additional validity condition and show that it closes this region across the parameter space.

**Changes made:**
1. **Repaired `solve_ultrasoft_lattice_Tc` in `verify.py`:**
   - Raised default `T_hi` from `170.0 GeV` to **`300.0 GeV`** with **automatic widening** up to `T_cap = 1500.0 GeV` and a fail-loudly `RuntimeError` guard (explicitly unit-tested in Module 3b by forcing `T_cap = 170 GeV` on `(875.9, 800)`).
   - Upgraded the scan grid to coarse-then-fine (`16 -> 45` points), fixing a narrow-bracket miss on $M = 150\,\mathrm{GeV}$ as well.
2. **Directly reproduced and diagnosed `(m_Phi, M) = (875.9, 800) GeV` ($\lambda_2 = 0.5$) in `verify.py` Module 3b and `SOLUTION.md`:**
   - Reproduced exact reviewer values: $T_c^{\rm lat} = 195.71\,\mathrm{GeV}$, $x_c = 0.0245$, $\epsilon_{\rm dec} = 0.249$, $R_6 = +0.916$, $\kappa_\lambda^{(1L)} = 1.096$, $M/(\pi T_c) = 1.301$, $m_\theta/(\pi T_c) = 1.329$, $m_\Phi/(\pi T_c) = 1.425$.
   - **Proved analytically** why this large-$M$ branch is a high-$T$ truncation artifact: the truncated 1-loop heavy-scalar quartic kernel $J_B^{\prime\prime\,\text{high-}T}(y)$ ($y = m_\theta/T$) satisfies $\frac{d}{dy} J_B^{\prime\prime\,\text{high-}T}(y) = \frac{\pi - y}{8 y^2}$, which vanishes at **$y = \pi \iff m_\theta/(\pi T) = 1$** and turns negative (spurious anti-decoupling) for $y > \pi$, while $J_B^{\prime\,\text{high-}T}(y)$ turns unphysically negative for $y > 2.9361$ ($m_\theta/(\pi T) > 0.9346$).
   - Verified numerically that restoring the untruncated 1-loop heavy-scalar integrals $(J_B', J_B'')$ at `(875.9, 800)` shifts $\Delta x_{\rm high\text{-}T} = +0.1496$ ($x_{\rm corr} = 0.1741 \gg 0.0983$) and $\Delta y_{\rm high\text{-}T} = +1.53$ at $195.71\,\mathrm{GeV}$, moving the point to a **smooth crossover** at $T(y=0) = 132.54\,\mathrm{GeV}$, $x_B = 0.2233 \gg x_* = 0.0983$.
3. **Stated the explicit high-$T$ validity condition & proved full parameter-space closure (and properly scoped the claim):**
   - Added the explicit high-$T$ EFT validity condition **$m_\theta(T_c)/(\pi T_c) \le 1$** (alongside $M/(\pi T_c) \le 1$, $\epsilon_{\rm dec} \le 0.5$, $|R_6| \le 1$).
   - Scanned **27 slices** in `verify.py` Module 3c across $M \in [150, 1200]\,\mathrm{GeV}$ ($\lambda_2 \in \{0.1, 0.5, 2.0, 4.0\}$), non-degenerate custodial splittings ($m_H = M, m_A = m_{H^\pm} = m_\Phi$), $\lambda_7 = 1.0$, and aligned Type-I 2HDM ($\tan\beta \in \{1.5, 2.0, 3.0\}$), proving that **zero** points satisfy Strong BNPC ($x_c \le 0.025$) inside the joint high-$T$ + ultrasoft decoupling validity domain: every point with $M/(\pi T_c) \le 1$ has $R_6 \ge +1.07 > 1$ (and $R_6 \ge +1.46$ for degenerate $\lambda_2 = 0.5$ with $m_\theta/(\pi T_c) \le 1$).
   - Scoped the claim explicitly to the aligned 2HDM slices tested within the high-$T$ ultrasoft 3D EFT validity domain, distinguishing Strong BNPC ($x_c \le 0.025$, closed) from the exponential-washout band ($0.025 < x_c \le 0.036$, where a marginal high-$T$-truncated sliver has $R_6 \le 1$ at $M \approx 250\text{--}430\,\mathrm{GeV}$ before 1-loop exact-$J_B''$ shifts push $x_{\rm corr} > 0.058$).

**Old vs. New Numbers (Pillar 2 / Ultrasoft Lattice Scan):**

| Quantity | Previous submission (`#12709`) | Revised submission |
|---|---|---|
| `M = 150 GeV` boundaries | "ultrasoft breaks down ($x_c \le 0$) before $x_c = 0.036$" | $m_{\rm cross}=290.27$, $m_{0.036}=303.66$ ($R_6=+1.49$), $m_{0.025}=305.67\,\mathrm{GeV}$ ($\epsilon_{\rm dec}=1.19, R_6=+3.98$) |
| `M = 250 GeV` boundaries | Only $m_{\rm cross} = 377.30\,\mathrm{GeV}$ tested | $m_{\rm cross}=377.31$, $m_{0.036}=390.05$ ($R_6=+0.99$), $m_{0.025}=391.97\,\mathrm{GeV}$ ($\epsilon_{\rm dec}=0.70, R_6=+2.64$) |
| `(875.9, 800) GeV` ($\lambda_2=0.5$) | Missed (`T_hi = 170 GeV`) | Reproduced: $T_c^{\rm lat}=195.71, x_c=0.0245, \epsilon_{\rm dec}=0.249, R_6=+0.916, \kappa_\lambda=1.096, M/(\pi T_c)=1.301, m_\theta/(\pi T_c)=1.329$; exact-$J_B$ crossover $T=132.54\,\mathrm{GeV}, x_B=0.2233$ |
| Validity domain & parameter-space coverage | 3 slices ($M=150,200,250$), no high-$T$ criterion | **27 slices** ($M \in [150,1200]\,\mathrm{GeV}$, $\lambda_2 \in [0.1,4.0]$, custodial, $\lambda_7=1$, Type-I $t_\beta \in [1.5,3]$) with explicit **$m_\theta/(\pi T_c) \le 1$** criterion |

---

## Additional Improvements Made During Audit

1. **Performance & Bounce Accuracy (`verify.py`):**
   - Set `OPENBLAS_NUM_THREADS=1` before importing `numpy`/`scipy`.
   - Replaced slow scalar `np.log` and `np.einsum(..., optimize=True)` inside `V_eff_3d_2loop_fast` with `math.log` and BLAS matrix products, and upgraded `solve_o3_bounce_1d` to a geometric-ramp RK4 integrator on the exact piecewise-quadratic cubic-spline derivative — reducing total runtime from **`310.69 s`** to **`50.29 s`** (passing cleanly under `python3 -B -W error` from `/tmp` with zero warnings) while tightening the 3D virial check ($<10^{-3}$) and adding explicit $|S_3/T_n - S_{\rm crit}| < 0.3$ assertions.
   - Updated Erratum #3 3D RG-invariance finite-difference step (`eps_r = 1e-3`, exact since $V_2$ is linear in $\ln\Lambda_3$), improving verified residual from `3.244e-10` to `4.241e-12`.
2. **Primary-Source Bibliographic Audit (`SOLUTION.md` & `work/PC-001495/literature.md`):**
   - Corrected author lists and titles directly from opened arXiv LaTeX sources: `2209.13128` (T. Bose et al.), `2504.07705` (M. Aiko, M. Endo, S. Kanemura, Y. Mura, *Electroweak baryogenesis in 2HDM without EDM cancellation*), `2505.09670` (T. Biekötter, M. O. Olea-Romacho), `2508.09989` (J. van de Vis, J. de Vries, M. Postma, *Bubble Trouble: a Review on Electroweak Baryogenesis*), `2506.01585` (X.-X. Li et al.), `2005.11332` (L. Niemi, M. J. Ramsey-Musolf, T. V. I. Tenkanen, D. J. Weir; separated properly from Croon et al. `2009.10080`), and `2007.08537` (added E. Loggia).
   - Removed unopened contextual references so `## Sources` cites exclusively opened sources, and scrubbed overclaiming phrasing ("exact", "first-principles", "definitive").
