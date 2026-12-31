# Changes Made in Revision Round 2 of PC-006706 (Issue #11973)

This Round-2 revision addresses both reviewer requests from Physics Commons issue `#11973` (`pc-intake:revision-2`), verified directly against the downloaded arXiv LaTeX sources (including Liu et al. 2025, `arXiv:2503.18145`, and all cited 2025–2026 references) and recomputed end-to-end with `python3 -W error verify.py` (exit code `0`, zero warnings, `74.3 s`).

---

## Request 1: Revise Comparison with Liu et al. (arXiv:2503.18145) Sec. V / Eq. (2) & Drop False Stiff-Gap Claim

**Reviewer request:**
> Please revise the comparison with Liu et al. (arXiv:2503.18145) in the comparison table, item (a) of 'Which open part' and 'Comparison with known results': their Sec. V advises against using Eq. (11) as the subgrid scheme and proposes relaxing with a single tau toward a precomputed asymptotic state (Eq. (2)), and your own two-stage variant (liu25_sec4 in verify.py) stays positive and conserves lepton number at large time steps. Either compare the stiff-step behaviour against that scheme or drop the claim that stiffly conservative three-flavor BGK integration was an open gap.

**Changes made (BOTH dropping the false gap claim AND adding a quantitative stiff & finite-time comparison against Liu et al. Sec. V / Eq. (2)):**

1. **Dropped the claim that stiffly conservative 3-flavor BGK integration was an open gap left by Liu et al. (`2503.18145`):**
   - Verified directly from `2503.18145/main.tex` that Sec. V (*Implementation in subgrid model*) explicitly advises **against** using Eq. (11) directly as a global subgrid transport equation, and instead proposes a two-stage scheme: precompute the 3-flavor asymptotic state $f_i^{a,3f}$ by solving Eq. (3) independently, and relax toward it with a single scalar $\tau$ via Eq. (2).
   - Fixed the section-number mislabeling in both `verify.py` and `SOLUTION.md` (`liu25_sec4` $\to$ `liu25_sec5`, and "Sec. IV" $\to$ **"Sec. V"** for the subgrid implementation, keeping Sec. IV accurately as *Validation*).
   - Revised **`## Which open part` item (a)**, **`## Result`**, **`## Derivation` Sec. 2**, the **comparison table**, and **`## Comparison with known results`** to acknowledge explicitly that Liu et al.'s Sec. V / Eq. (2) two-stage semi-implicit scheme already preserves $f \in [0, 1]$ and conserves all three lepton numbers $L_e, L_\mu, L_\tau$ to machine precision at arbitrarily large $\Delta t \gg \tau$ (provided Stage 1 solves Eq. (3) stably and conservatively).

2. **Added direct quantitative stiff & finite-time comparisons against Liu et al. Sec. V / Eq. (2) in `verify.py` (Part 1 Checks 7a & 7b, Part 4 `Coll-3f`, Part 6b Suite D2) and `SOLUTION.md`:**
   - **Check 7a (Stiff stability & conservation on `Cross2-3f`, $\Delta t/\tau \in [1, 10^4]$):** Explicitly shows that while direct Eq. (11) explicit Euler explodes ($\min f = -1.692\times 10^3$ at $\Delta t/\tau = 10^4$, confirming why Liu et al. Sec. V advises against it) and naive pointwise implicit Euler (`2506.07017` Sec. III.A.3) loses up to $91.70\%$ of $L_i$, **both** `Liu+2025 Sec. V / Eq. (2)` ($\min f = +0.000148$, $\max|\Delta L_i| = 4.2\times 10^{-17}$) and `DS-3fBGK` ($\min f = +0.000046$, $\max|\Delta L_i| = 2.8\times 10^{-17}$) stay strictly positive and conserve all three $L_i$ to machine precision at $\Delta t/\tau = 10^4$.
   - **Check 7b (Matched-kernel finite-time & stiff ODE accuracy on `Cross2-3f` and `Cross3-3f`, $\Delta t/\tau_{\rm fast} \in [0.1, 10^4]$, `power0.5 + sigma_lobe`):** Isolates the actual technical differences between `DS-3fBGK` adaptive Birkhoff substepping and `Liu+2025 Sec. V / Eq. (2)`:
     - *Stiff limit ($\Delta t/\tau_{\rm fast} = 10^4$):* Both agree in accuracy and inner work—`DS-3fBGK` gives `0.64%` (`58` substeps) on `Cross2-3f` and `0.26%` (`50` substeps) on `Cross3-3f`, versus `LiuV(1/rmax)` `0.64%` (`48` substeps) and `0.25%` (`68` substeps).
     - *Non-stiff & intermediate regime ($\Delta t/\tau_{\rm fast} \in [0.1, 20]$):* Collapsing distinct sector timescales into a single scalar $\tau = 1/r_{\max}$ yields **$5.8\text{–}12.9\times$ larger ODE error** for `LiuV(1/rmax)` (`2.56–10.73%` on `Cross2-3f` and `2.71–12.70%` on `Cross3-3f` at $\Delta t/\tau \in [0.1, 5]$, vs `0.32–1.79%` and `0.21–1.44%` for `DS-3fBGK`—and still `2.22–7.00%` / `2.52–14.76%` even if Stage 2 uses exact exponential relaxation `1 - exp(-dt/tau)`) and forces Stage 1 to integrate Eq. (3) all the way to steady state (`48` / `68` substeps) even when $\Delta t/\tau = 0.1$ (where `DS-3fBGK` takes `1` substep, $48\text{–}68\times$ less inner work).
     - *Tolerance sensitivity of literal $\tau = t_{\rm conv}$:* Because pairwise FFC rates $r_{ij} \propto \sqrt{A_{ij}B_{ij}}$ vanish algebraically ($A \sim t^{-1}$ for $A=B$, $A \sim t^{-2}$ for $A<B$), the elapsed convergence time $t_{\rm conv}$ suggested in Liu et al. Sec. V diverges with stopping tolerance (`t_conv / tau_fast = 9.5` at `tol=1e-2` and `106.8` at `tol=1e-4` on `Cross2-3f`; `631.1` at `tol=1e-2` and `64827.6` at `tol=1e-4` on `Cross3-3f`), causing `10.0–92.6%` error at $\Delta t/\tau_{\rm fast} \in [0.1, 100]$ even at `tol = 1e-2`.
   - **Part 4 (`Coll-3f`) & Part 6(b) (Suite D2):** Added `Liu2025 SecV (box+nm2pi)` (`Final L1(f) = 0.04573` vs `DS-3fBGK` `0.03388`) and `p0.5+lobe (LiuV SecV)` (`0.03407`) in `Coll-3f`, and verified `liu25_sec5_semi` (`0.08879 / 0.11818`, $\max|\Delta L| = 3.82\times 10^{-17}$) in Suite D2.

---

## Request 2: Single-Step Stiff Limit ($\Delta t \gg \tau$), Exact $K_3$ Spectral-Norm Modification & Substepping Requirement

**Reviewer request:**
> Please state in the Result and near Theorem 2 that a single capped step with time step much larger than tau does not reach the BGK relaxed state: when only one flavor pair is unstable, beta = 2/3 gives only two thirds of the conversion, so sub-stepping is needed for accuracy (or modify the step so that this limit is correct).

**Changes made (BOTH modifying the step to fix the 1-pair limit cleanly AND stating explicitly in `## Result` and near Theorem 2 where substepping is still required):**

1. **Replaced the uniform $\beta_{\max} = \tfrac{2}{3}$ cap with the exact $K_3$ graph-Laplacian spectral-norm rational step factor:**
   $$\Lambda_{\max}(\mathbf{r}) \equiv \frac{1}{2}\!\left[(r_{e\mu} + r_{e\tau} + r_{\mu\tau}) + \sqrt{\frac{1}{2}\!\left((r_{e\mu} - r_{e\tau})^2 + (r_{e\tau} - r_{\mu\tau})^2 + (r_{\mu\tau} - r_{e\mu})^2\right)}\right], \qquad \beta_{ij}(h) \equiv \frac{r_{ij} h}{1 + \Lambda_{\max}(\mathbf{r}) h}.$$
   - Proved in **Theorem 2** (via Loewner monotonicity and Kirchhoff's matrix-tree identity on $K_3$) that $\lambda_{\max}(\Delta(\mathbf{n}; h)) \le \Lambda_{\max}(\boldsymbol{\beta}(h)) = \frac{\Lambda_{\max}(\mathbf{r}) h}{1 + \Lambda_{\max}(\mathbf{r}) h} < 1$, guaranteeing $\mathcal{M}(\mathbf{n}; h) \in \mathcal{B}_3$ and $\mathrm{spec}(\mathcal{M}) \subset [(1+\Lambda_{\max}(\mathbf{r})h)^{-1}, 1] \subset (0, 1]$ for all $h \ge 0$ (verified: `[0.000071, 1.000000]` across $h/\tau \in [10^{-2}, 10^4]$). All five theorems (Theorems 1–5) hold identically.
   - **Exact 1-pair stiff limit fixed:** When only one flavor pair $(i, j)$ is unstable, $\Lambda_{\max}(\mathbf{r}) = r_{ij} \implies \beta_{ij}(h) = \frac{r_{ij} h}{1 + r_{ij} h} \to 1$ as $h/\tau^{ij} \to \infty$, reaching the exact 1-pair BGK relaxed state $f_i^{a,ij}$ ($100\%$ conversion instead of $2/3$—and exact for **all** $h \in [0, \infty)$ when $A_{ij} = B_{ij}$ as in `Cross1-3f`). Meanwhile, when $f_\mu = f_\tau, \bar f_\mu = \bar f_\tau$ (`Ef-2f`), $\Lambda_{\max}(r, r, 0) = \frac{3}{2} r \implies \beta_{e\mu} = \beta_{e\tau} \to \frac{2}{3}$, preserving the exact 1-step 4-species $1/3$-equipartition asymptotic state (Theorem 5, error `4.44e-16` for 4-species and `0.00e+00` for 1-pair).

2. **Added explicit single-step stiff-limit statements in BOTH `## Result` and right after Theorem 2 (plus quantitative verification in `verify.py` Part 1 Check 2b):**
   - Explicitly quantifies the old uniform $\beta = 2/3$ cap vs the new exact $K_3$ spectral-norm step vs adaptive substepping at $h/\tau = 10^4$:
     | Case | Old $\beta_{\max}=2/3$ (`1st err`) | New exact spectral-norm (`1st err`) | Adaptive substepping (`err`, steps) |
     |---|---|---|---|
     | `Cross1-3f` (1-pair, $A=B$) | `0.6667` (**`33.33%`**) | `0.9999` (**`0.00%`**) | `0.00%` (`42`) |
     | `1Pair-Asym` (1-pair, box) | `0.6667` (**`33.33%`**) | `0.9999` (**`0.01%`**, `0.00` at $h\to\infty$) | `0.00%` (`52`) |
     | `1Pair-Asym` (1-pair, `power0.5`) | `0.6667` (**`33.33%`**) | `0.9999` (`2.19%`, width evolution) | `0.18%` (`52`) |
     | `Ef-2f` (4-sp sym, box) | `0.6667` (`0.00%`) | `0.6666` (`0.01%`, `4.4e-16` at $h\to\infty$) | `0.00%` (`54`) |
     | `Ef-2f` (4-sp sym, `power0.5`) | `0.6667` (`2.19%`) | `0.6666` (`2.19%`, width evolution) | `0.18%` (`54`) |
     | `Cross2-3f` (2-pair asym) | `0.6667` (`23.29%`) | `0.7079` (**`19.44%`**) | **`0.64%`** (`58`) |
     | `Cross3-3f` (3-pair asym) | `0.6667` (`7.11%`) | `0.8006` (**`21.31%`**) | **`0.26%`** (`50`) |
   - States prominently in BOTH **`## Result`** and the **Remark immediately after Theorem 2** that **even with the modified exact spectral-norm step, a single frozen-kernel step at $h \gg \tau$ still does not reach the nonlinear BGK equilibrium when two or three flavor pairs compete with unequal rates** (`19.44%` error on `Cross2-3f`, `21.31%` on `Cross3-3f`), **so adaptive substepping via the energy-decoupled Birkhoff propagator (Theorem 4) is still required for accuracy whenever $h \gtrsim \tau$ in multi-pair regimes**.

3. **Recomputed and synced all benchmark numbers across `verify.py`, `SOLUTION.md`, and `CHANGES.md`:**
   - Suite A (4-model mean): `L1(f) = 0.01391` (`-20.0%`), `L1(G) = 0.04131` (`-51.5%`, `2.06x` lower), `FAM_rel = 0.1484` (`-39.9%`), in `54–78` substeps (vs `3000` fixed explicit steps).
   - Suite B: `MuonAsym-3f` `0.03771` (`-47.0%`), `MultiCross-3f` `0.01526` (`-26.2%`), `Coll-3f` `0.03388` (`-25.6%` vs `Liu2025` expl, `-25.9%` vs `Liu2025 SecV`).
   - Suite C: `NSM1` $\delta_N = 0.0007$ (`23.7x` lower), $\delta_f = 0.0102$ (`3.5x` lower); `NSM1-3f-Muon` $\delta_N = 0.0045$ (`4.5–5.6x` lower), $\delta_f = 0.0541$.
   - Suite D2: `DS-3fBGK` `RelL1(n) = 0.05085` (`-42.7%`), `RelL1(F) = 0.06332` (`-46.4%`), `L1(f_ang) = 0.01510` (`-40.0%`), with removing $1/(2\pi)$ accounting for `82.4%` / `92.8%` of the gain and `max|dL| = 2.78e-17`.
   - Suite D1 (illustrative analytic profiles, 1.1 ms frozen background, no reference): Profile A (muons) `+3.14%` (`3f_box` `+3.14%`, `4sp_box` `+0.00%`, `3sp_equip` `+263.35%`); Profile B (muons) `-25.37%` (`3f_box` `-23.03%`, `4sp_box` `-25.90%`, `3sp_equip` `-21.90%`); all $f \in [0, 1]$, `max rel |dL_i| = 1.08e-15`.
