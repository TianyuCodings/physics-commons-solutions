# Revision Summary for PC-005707 (Issue #12935, Rev. 1)

This document details how each of the three reviewer requests on `OpenRSI-Foundation/physics-commons#12935` has been addressed in the revised `SOLUTION.md` and `verify.py`, with old-vs-new numbers verified against `verify.py` (exit code `0`, zero warnings under `-I -B -W error`).

---

## Reviewer Request 1: Angle-dependent cross coupling, withdrawal of $(1/4, 0.4606]$ continuity claim, and refutation of universal $\mathcal{B}_{\mathrm{cl}} > C_{\mathrm{RG}} > 1$

### What changed
1. **Recomputed exact angle-dependent couplings, pairwise stripe thresholds $\beta_{\mathrm{stripe}}(\theta)$, and $F_{\max}(\theta)$ across all relative angles $\theta \in [0, \pi/2]$:**
   - Simplified exact form (also correcting a typographical error in the old `SOLUTION.md` line 52 for $c_{\mathrm{cross}}(\beta, 0)$, which previously wrote $\frac{(4\beta-1)(2\beta+3)}{4\beta(2+\beta)}$ instead of $\frac{(1+\beta)(4\beta-1)}{\beta(\beta+2)}$):
     $$c_{\mathrm{self}}(\beta) = \frac{8\beta + 7}{4(\beta + 2)}, \qquad c_{\mathrm{cross}}(\beta, \theta) = (1+\beta)\,\frac{\sin^2\theta + 4\beta - 1}{\sin^2\theta + \beta(\beta+2)}.$$
   - Because $c_{\mathrm{cross}}(\beta, \theta)$ is strictly increasing in $\sin^2\theta$ for $\beta \neq 1$, evaluating at $\theta = 0$ underestimated $\rho$, overestimated $\beta_{\mathrm{stripe}}$, and underestimated $F_{\max}$:

| Quantity | Old (collinear $\theta = 0$ only) | New (exact angle-dependent) |
|---|---|---|
| Droplet threshold $\beta_{\mathrm{drop}}$ | $0.250000$ | $0.250000$ (unchanged; minimum occurs at $\theta = 0$) |
| $c_{\mathrm{cross}}/c_{\mathrm{self}}$ at $\beta = 0.40, \theta = \pi/2$ | not reported ($< 1$ at $\theta = 0$) | $1.142857 / 1.062500 = \mathbf{1.075630}$ ($\approx 1.08$; GPE num: $1.142894 / 1.062503$) |
| Pairwise $\beta_{\mathrm{stripe}}(0)$ | $0.460582$ | $0.460582$ (collinear only) |
| Pairwise $\beta_{\mathrm{stripe}}(2\arcsin 0.20 = 0.4027\,\mathrm{rad})$ | not computed | $\mathbf{0.442307}$ (EPFL full aperture) |
| Pairwise $\beta_{\mathrm{stripe}}(2\arcsin 0.37 = 0.7580\,\mathrm{rad})$ | not computed | $\mathbf{0.406500}$ ($\mathbf{0.406287}$ at $0.76\,\mathrm{rad}$) |
| Pairwise $\beta_{\mathrm{stripe}}(\pi/2)$ | not computed | $\frac{-17 + \sqrt{513}}{16} = \mathbf{0.353094}$ (orthogonal modes) |
| $F_{\max}(0)$ | $0.449076$ ($\beta_{\mathrm{opt}} = 1.518817$) | $0.449076$ (collinear only) |
| $F_{\max}(2\arcsin 0.37 = 0.7580\,\mathrm{rad})$ | not computed | $\mathbf{0.455967}$ ($\beta_{\mathrm{opt}} = 1.587041$, $\rho = 1.7792$; $\mathbf{0.455996}$ at $0.76\,\mathrm{rad}$) |
| $F_{\max}(\pi/2)$ (global supremum) | $0.449076$ (incorrectly claimed global) | $\mathbf{0.463434}$ ($\beta_{\mathrm{opt}} = 1.659753$, $\rho = 1.8020$) |

2. **Withdrew the claim of strict continuity on $\frac{1}{4} < \beta \le 0.4606$ in an ideal concentric cavity:**
   - Derived the exact Poisson-kernel cosine harmonics of $c_{\mathrm{cross}}(\beta, \theta)$ on $[0, \pi)$:
     $$\hat c_n(\beta) = -\frac{(\beta-1)^2}{\sqrt{\beta(\beta+2)}}\bigl(\beta + 1 - \sqrt{\beta(\beta+2)}\bigr)^{2n} < 0 \quad (n \ge 1,\;\beta \neq 1).$$
   - In the continuum-circle 1-loop bubble resummation, the attractive $n=1$ orientational/nematic pole at $I_2^{\mathrm{pole}} = 1/|\hat u_1|$ drives $u_s(I_2)$ through zero for **all** $\beta > 1/4$ ($F_{\mathrm{circle}}(\beta) = \frac{1}{2 I_2^{\mathrm{zero}}} > 0$ everywhere: $0.178306$ at $\beta=0.26$, $0.127102$ at $0.30$, $0.086972$ at $0.35309$, $0.069616$ at $0.40$, $0.079707$ at $0.46058$, global max $0.456098 < F_{\max}(\pi/2)$ at $\beta = 1.589930$).
   - Verified directly via 16-mode angle-dependent matrix RG on $[0, \pi)$: $\beta = 0.30, 0.40, 0.45$ all yield `first-order` ($r_{\mathrm{spin}} = 6.82\times 10^{-3}, 3.71\times 10^{-3}, 4.81\times 10^{-3}$).

3. **Refuted and withdrew the unproved step $\mathcal{B}_{\mathrm{cl}} > C_{\mathrm{RG}} > 1$ and the universal RG no-go bound:**
   - **Old claim:** Self-mode and $t+u$ RG screening universally require $\mathcal{B}_{\mathrm{cl}} \ge C_{\mathrm{RG}} > 1$ ($C_{\mathrm{RG}} \approx 4\text{–}10$), giving a universal intact-BEC gap bound $\Delta_{\mathrm{gap},1} \le (F_{\max}/C_{\mathrm{RG}})\times 0.25 \approx 0.015\text{–}0.025$ (Hartree $0.112$).
   - **New finding (Benchmark B6 in `verify.py`):** Exact symmetry-reduced 1-loop Wilsonian RG for $\Delta_m = [0, 0.01, \dots, 0.01]$, $\rho = 1.758$ gives $\mathcal{B}_{\mathrm{crit}}^{\mathrm{RG}}$ brackets:
     - $N = 4$: $(25.00, 28.00)$
     - $N = 8$: $(2.90, 3.40)$
     - $N = 16$: $(0.95, 1.20)$
     - $N = 32$: $(0.45, 0.55)$ (**$< 1$**)
     - $N = 64$: $(0.30, 0.45)$ (**$< 1$**)
     - $N = 256$: $(0.22, 0.40)$ (**$< 1$**)
     Direct un-reduced $32\times 32$ matrix RG at $\mathcal{B}_{\mathrm{cl}} = 0.70 < 1$ confirms `first-order` ($r_{\mathrm{spin}} = 9.971\times 10^{-6}$). Physically, along the Wilsonian flow the running non-critical mass $r_k(\Lambda) < \Delta_k$ enhances the bubble integral above the static IR value $1/(4\Delta_k^{3/2})$ once $O(1/N)$ screening weakens at large $N$.
   - **Revised statement:** Retained only the exact **static-IR-mass, constant-$u_c$ Hartree-Brazovskii** inequality $\mathcal{B}_{\mathrm{cl}}^{\mathrm{ang}} \le \mathcal{B}_{\mathrm{HB}}^{\max} \le \frac{F_{\max}(\pi/2)}{\Delta_{\mathrm{gap},1}}\langle\varphi^2\rangle_{\mathrm{oth}}$ ($\Delta_{\mathrm{gap},1} \le 0.463434 \times 0.25 = \mathbf{0.1159}$, or $\mathbf{0.1140}$ at $\mathrm{NA} = 0.37$, with **no** $C_{\mathrm{RG}} > 1$ factor), removed the old `B_diag <= 0.85` shortcut from `evaluate_exact_cavity`, and evaluated all cavity classifications directly with the full angle-dependent $N\times N$ matrix RG.

---

## Reviewer Request 2: Corrected 50 nm astigmatism result in both orientations (including $\gamma_{\mathrm{at}}/\omega_r = 0.01$)

### What changed
- **Old claim:** Stated unconditionally that "Introducing even $\delta R = 50\,\mathrm{nm}$ ($2\,\mathrm{ppm}$) of astigmatism destroys this jump in **both** BEC orientations," based solely on the $T/E_r = 20$ run in old Section 4(c).
- **New result:** Ran `evaluate_exact_cavity` in **both** $T/E_r = 20$ and two-bath steady state ($\gamma_{\mathrm{at}}/\omega_r = 0.01$) across $\delta R = 0, 25, 50, 200\,\mathrm{nm}$ in both orientations (`FAV` and `UNF`) on Macro25, computed critical astigmatism brackets $\delta R_c$ for all four (regime $\times$ orientation) cases, and checked Macro50 at $\delta R = 50\,\mathrm{nm}$:

| Setup & Regime | Orientation | Old verdict at $\delta R = 50\,\mathrm{nm}$ | New verdict at $\delta R = 50\,\mathrm{nm}$ | Critical bracket $\delta R_c$ |
|---|---|---|---|---|
| Macro25, $T/E_r = 20$ | FAV | continuous ($\mathcal{B} = 2.77$) | continuous ($\mathcal{B} = 2.77$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.036$) | $(3.0, 4.5)\,\mathrm{nm}$ |
| Macro25, $T/E_r = 20$ | UNF | continuous ($\mathcal{B} = 0.72$) | continuous ($\mathcal{B} = 0.72$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.033$) | $(1.0, 2.0)\,\mathrm{nm}$ |
| Macro25, `2B(1e-2)` | **FAV** | erroneously claimed continuous | **first-order, intact BEC** ($\mathcal{B} = 13.23$, $\Delta(\delta n/n_0) = \mathbf{0.722}$, $\langle\varphi^2\rangle_{\mathrm{oth}} = \mathbf{0.137}$) | $\mathbf{(430.0, 450.0)\,\mathrm{nm}}$ |
| Macro25, `2B(1e-2)` | UNF | claimed continuous | continuous ($\mathcal{B} = 3.32$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.125$) | $\mathbf{(38.0, 41.0)\,\mathrm{nm}}$ |
| Macro50, `2B(1e-2)` | FAV | not tested | **first-order, intact BEC** ($\mathcal{B} = 18.48$, $\Delta(\delta n/n_0) = 0.617$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.104$) | $> 50\,\mathrm{nm}$ |
| Macro50, `2B(1e-2)` | UNF | not tested | **first-order, intact BEC** ($\mathcal{B} = 4.59$, $\Delta(\delta n/n_0) = 0.470$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.088$) | $> 50\,\mathrm{nm}$ |

In particular, on Macro25 at $\gamma_{\mathrm{at}}/\omega_r = 0.01$ the favorable orientation tolerates $>11\times$ more astigmatism than the unfavorable orientation (even $\delta R = 200\,\mathrm{nm}$ stays first-order with $\Delta(\delta n/n_0) = 0.518$, $\langle\varphi^2\rangle_{\mathrm{oth}} = 0.083$).

---

## Reviewer Request 3: Narrowed realized-cavity claims and explicit depletion audit

### What changed
1. **Explicitly ran `force_rg=True` and audited non-critical condensate depletion $\langle\varphi^2\rangle_{\mathrm{oth}}$ for all 8 realized/pushed setups** (with intact-BEC perturbative validity threshold $\langle\varphi^2\rangle_{\mathrm{oth}} \le 0.25$):
   - **Old claim:** Reported "ALL 2nd" across all four regimes (`Qu`, `Th`, `2B2`, `Lbr`) for all 8 setups without printing depletion, and claimed every realized cavity is continuous "across all perturbative BEC fluctuation regimes ... and realistic-range Lindblad steady state."
   - **New audit at tested parameters ($\beta = 1.5$, $n_0\lambda^2 = 15$, $T_{\mathrm{BEC}} = 50\,\mathrm{nK}$, listed $\delta_0$):**

| Realized / Pushed Setup | $\delta_0$ | `Qu` / `Th` / `2B2` depletion (all 2nd, perturbative) | Pure Lindblad `Lbr(xi_r)` $\mathcal{B}_{\mathrm{ang}}$ & $\langle\varphi^2\rangle_{\mathrm{oth}}$ | Old `Lbr` label | New `Lbr` verdict |
|---|---|---|---|---|---|
| EPFL `2505.10733` ($d=214\,\mu\mathrm{m}$, $^7\mathrm{Li}$) | $500\,\mathrm{MHz}$ | $5.3\times 10^{-5}$ / $5.1\times 10^{-7}$ / $5.2\times 10^{-7}$ | $\mathcal{B}=0.00$, $\mathrm{dep}=0.001$ | 2nd | **PERT: continuous** |
| EPFL `2505.10733` ($d=214\,\mu\mathrm{m}$, $^{87}\mathrm{Rb}$) | $500\,\mathrm{MHz}$ | $5.7\times 10^{-5}$ / $9.1\times 10^{-6}$ / $9.2\times 10^{-6}$ | $\mathcal{B}=0.01$, $\mathrm{dep}=0.013$ | 2nd | **PERT: continuous** |
| EPFL ast-lim fav ($d=7.5\,\mu\mathrm{m}$, $^{87}\mathrm{Rb}$) | $200\,\mathrm{MHz}$ | $7.1\times 10^{-4}$ / $1.2\times 10^{-4}$ / $1.5\times 10^{-4}$ | $\mathcal{B}=0.11$, $\mathrm{dep}=0.203$ | 2nd | **PERT: continuous** |
| EPFL $\delta R=0$ pushed ($d=1.0\,\mu\mathrm{m}$, $^{87}\mathrm{Rb}$) | $400\,\mathrm{MHz}$ | $7.2\times 10^{-4}$ / $1.2\times 10^{-4}$ / $1.3\times 10^{-4}$ | $\mathcal{B}=0.67$, $\mathrm{dep}=\mathbf{1.427}$ | 2nd | **NON-PERT ($\mathrm{dep}>0.25$)** |
| EPFL $\delta R=0$ $\lambda/2$ ($d=0.39\,\mu\mathrm{m}$, $^{87}\mathrm{Rb}$) | $200\,\mathrm{MHz}$ | $6.6\times 10^{-4}$ / $1.1\times 10^{-4}$ / $1.2\times 10^{-4}$ | $\mathcal{B}=0.55$, $\mathrm{dep}=\mathbf{1.154}$ | 2nd | **NON-PERT ($\mathrm{dep}>0.25$)** |
| CQT `2312.04888` ($d=7.8\,\mu\mathrm{m}$, $a_{\mathrm{exp}}$) | $1000\,\mathrm{MHz}$ | $1.2\times 10^{-4}$ / $2.1\times 10^{-5}$ / $3.8\times 10^{-5}$ | $\mathcal{B}=0.40$, $\mathrm{dep}=\mathbf{0.803}$ | 2nd | **NON-PERT ($\mathrm{dep}>0.25$)** |
| CQT `1806.03038` ($d=0.207\,\mu\mathrm{m}$, $a_{\mathrm{exp}}$) | $120\,\mathrm{MHz}$ | $1.7\times 10^{-4}$ / $3.7\times 10^{-5}$ / $7.6\times 10^{-4}$ | $\mathcal{B}=1.14$, $\mathrm{dep}=\mathbf{1.072}$ | 2nd | **NON-PERT ($\mathrm{dep}>0.25$)** |
| CQT `1806.03038` ($d=0.207\,\mu\mathrm{m}$, $a_{\mathrm{nom}}$) | $150\,\mathrm{MHz}$ | $2.4\times 10^{-3}$ / $4.3\times 10^{-4}$ / $5.9\times 10^{-3}$ | $\mathcal{B}=1.32$, $\mathrm{dep}=\mathbf{1.985}$ | 2nd | **NON-PERT ($\mathrm{dep}>0.25$)** |

2. **Explicit parameter scoping & sensitivity check:**
   - Every continuous classification in `SOLUTION.md` is now explicitly stated as holding **for the specific $\beta$, 2D density $n_0\lambda^2$, temperature $T_{\mathrm{BEC}}$, and detunings $\delta_0$ tested**, while the 5 pure-Lindblad runs with $\langle\varphi^2\rangle_{\mathrm{oth}} \in [0.803, 1.985]$ are explicitly flagged as unresolved by perturbative 1-loop matrix RG.
   - Added a parameter-sensitivity check on CQT $d = 0.207\,\mu\mathrm{m}$ ($a_{\mathrm{nom}}$) at lower density $n_0\lambda^2 = 3$, higher temperature $T_{\mathrm{BEC}} = 200\,\mathrm{nK}$: both `2B(1e-2, d0=150 MHz)` ($\mathcal{B}=0.027$, $\mathrm{dep}=0.0359$) and `2B(1e-3, parabolic m*=2, d0=86.7 MHz)` ($\mathcal{B}=0.034$, $\mathrm{dep}=0.0488$) remain continuous and perturbative.

---

## Additional Verification & Numerical Fixes

- **Deterministic Fox-Li eigenmode ordering (`solve_foxli_1d_fft`):** Fixed an unseeded Arnoldi starting vector and Hann-windowed $k^2$ mode sort that previously swapped modes 23/24 on Macro50 (`n_mir=1024`), causing a spurious phase-unwrapping jump. With a deterministic starting vector $v_0$, expanded Krylov subspace `ncv`, and lexicographic sorting by thresholded node count (`|Re| > 1e-4 max`) and Dirichlet kinetic energy $\int|\psi'|^2 du$, Macro50 now gives strictly monotonic mode indices `[0..44]` and converges across `n_mir = 512, 1024, 2048` (Macro50 `Ne`: old `23.5` $\to$ new `25.2`; `T/Er=20`: old $\mathcal{B}=7.36, \Delta n = 0.373, \mathrm{dep}=0.047 \to$ new $\mathcal{B}=6.82, \Delta n = 0.356, \mathrm{dep}=0.045$; `2B(1e-2)`: old $\mathcal{B}=34.71, \Delta n = 0.857, \mathrm{dep}=0.169 \to$ new $\mathcal{B}=32.17, \Delta n = 0.826, \mathrm{dep}=0.165$).
- **Reproducibility & performance:** Added `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` defaults before importing `numpy`/`scipy`, confirmed zero warnings under `python3 -u -I -W error`, and reduced runtime from `202.2 s` to `77.1 s`.
