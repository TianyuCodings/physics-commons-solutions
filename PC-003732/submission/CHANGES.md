# Revision Log (`CHANGES.md`) — PC-003732 (Issue #11750)

This revision directly addresses both review points raised on GitHub Issue #11750 (`pc-intake:revision-1`, 2026-12-29), corrects the affected code in `verify.py`, recomputes all 15 multi-messenger Bayesian runs on a refined three-phase HK-NJL table, and revises every affected table, claim, and conclusion in `SOLUTION.md`.

---

## Point 1: Bayes-Factor Normalization (`ln Z_data` vs. `ln f_acc` and `ln Z_raw`)

**Reviewer request:**
> 1. Please revisit the claim that the data strongly favour the smooth crossovers (and the ranking P4>P3>P2>P1): your `Z` divides by all prior draws, including those removed by your construction filters, and after subtracting `ln(accepted fraction)` from your own output, `P4` minus `P2` changes from +2.15 to about +0.1 at `K'=0` and from +2.30 to about 0 with `K'` free, with `P1` then highest, so either normalise over the accepted prior or present these numbers as reflecting the filters and prior box rather than a preference of the astronomical data.

### Root Cause in Previous Submission
In the previous `verify.py`, `summarize()` computed `mean_L = np.sum(w) / n_prior`, dividing the summed astronomical likelihood over all `n_prior` raw uniform-box draws including those rejected by the construction, thermodynamic-stability, and causality filters. That unconditional integral factorizes identically as $\ln\mathcal{Z}_{\rm raw} = \ln f_{\rm acc} + \ln\mathcal{Z}_{\rm data}$, where $f_{\rm acc} = N_{\rm acc}/N_{\rm prior}$ is the construction-filter survival fraction inside the arbitrary uniform prior box and $\ln\mathcal{Z}_{\rm data} = \ln\langle\mathcal{L}_{\rm data}\rangle_{\rm acc}$ is the astronomical data evidence normalized over the accepted physical prior $\pi_{\rm acc}$. Because `Poly5` filters out $93\text{--}96\%$ of the raw coupling box while `P3`/`P4` retain $21\text{--}39\%$, $\ln\mathcal{Z}_{\rm raw}$ differences (`+2.0` to `+2.9`) were dominated by $\ln f_{\rm acc}$ rather than by astronomical data preference.

### Changes Implemented
1. **Explicit factorization in `verify.py` and `SOLUTION.md`**: `summarize()` now computes and reports all three quantities for every scenario:
   - `f_acc` (and `ln f_acc`), the construction/causality survival fraction in the raw coupling box;
   - `lnZ_data +/- se_data` ($\ln\langle\mathcal{L}_{\rm data}\rangle_{\rm acc}$, normalized over all $N_{\rm acc}$ physically admissible EOSs, including any admissible EOS with zero astrophysical likelihood because $M_{\max}$ is too low);
   - `lnZ_raw +/- se_raw` ($= \ln f_{\rm acc} + \ln\mathcal{Z}_{\rm data}$), explicitly labeled as reflecting the construction filters and raw prior box rather than a preference of the astronomical data;
   - `lnZ_data_pq` (accepted-prior evidence when `+pQCD` is included).
2. **Prior-box sensitivity verification (`verify.py`)**: Added a direct sub-box importance check restricting the raw prior box to $g_V/G \in [0.40, 1.40], H/G \in [1.15, 1.65]$. Under this box restriction, `P2`'s $f_{\rm acc}$ rises from $6.26\% \to 20.2\%$ ($K'=0$) and $6.82\% \to 16.6\%$ ($K'$ free), cutting $\Delta\ln\mathcal{Z}_{\rm raw}(\text{P4 vs P2})$ from $+2.002 \to +0.695$ ($K'=0$) and $+1.986 \to +0.779$ ($K'$ free), while $\Delta\ln\mathcal{Z}_{\rm data}$ remains near zero ($+0.069$ and $+0.133$).
3. **Retracted claims & revised conclusions**:
   - Retracted the claim that multi-messenger data strongly favor smooth boundary-free crossovers over `Poly5` and retracted the strict `P4 > P3 > P2 > P1` data-preference ranking (and removed the old `lnZ` ordering assertions in `verify.py`, replacing them with explicit assertions checking $|\Delta\ln\mathcal{Z}_{\rm data}| < 0.6$ among `P2`–`P4` alongside $\Delta\ln f_{\rm acc} > 1.4$).
   - Explicitly showed that under $\ln\mathcal{Z}_{\rm data}$, `P2`, `P3`, and `P4` are statistically close ($|\Delta\ln\mathcal{Z}_{\rm data}| \le 0.40$ at both $K'=0$ and $K'$ free; `P3` slightly exceeds `P4` by $+0.07$ when $K'$ is free), and that under the diagnostic CFL-only prior `P1_CFL_Kp0`, $\ln\mathcal{Z}_{\rm data} = -13.183$ is actually *higher* than `P4_Kp0` ($-13.593$).

### Before vs. After Numbers (Point 1)
| Comparison | Previous `dlnZ` (unlabeled raw box) | Revised `dlnZ_data` (accepted prior) | Revised `dln(f_acc)` (filter volume) | Revised `dlnZ_raw` (raw box) | Revised `dlnZ_data(+pQCD)` |
|---|---:|---:|---:|---:|---:|
| `P4 - P2` ($K'=0$) | $+2.15$ | **$+0.183 \pm 0.090$** | $+1.819$ | $+2.002$ | $+0.491$ |
| `P3 - P2` ($K'=0$) | $+1.37$ | **$+0.116 \pm 0.096$** | $+1.213$ | $+1.329$ | $+0.483$ |
| `P4 - P1` ($K'=0$) | $+3.01$ | **$+0.658 \pm 0.100$** *(vs `P1_CFL`: $-0.410$)* | $+2.182$ | $+2.840$ | $+1.374$ |
| `P4 - P2` ($K'$ free) | $+2.30$ | **$+0.323 \pm 0.062$** | $+1.663$ | $+1.986$ | $+0.289$ |
| `P3 - P2` ($K'$ free) | $+1.76$ | **$+0.395 \pm 0.082$** | $+1.129$ | $+1.524$ | $+0.289$ |
| `P3 - P4` ($K'$ free) | $-0.55$ | **$+0.072 \pm 0.081$** | $-0.534$ | $-0.462$ | $0.000$ |
| `P4 - P1` ($K'$ free) | $+4.77$ | **$+0.862 \pm 0.081$** | $+1.967$ | $+2.828$ | $+0.484$ |

---

## Point 2: True Thermodynamic Ground-State Matching at $n_U$ in `P1` and `P2` (Following Phase Transitions Above $n_U$)

**Reviewer request:**
> 2. Please redo `P1` (and check `P2`) matching to the quark ground state at `n_U` (2SC or CFL, following the phase transition above it) instead of requiring CFL there: in our rerun of your P1 setup this way, `ln Z(K'=K)` minus `ln Z(K'=0)` was about -0.1 rather than -5.35, and the `K'=K` medians moved from `g_V/G=1.53, H/G=1.56` to about `0.61` and `1.28` (with `K'` free the median `K'/K` moved from `0.26` to about `1.3`), so the reported breakdown of fixed-window continuity and the P1 coupling ranges, together with the conclusions built on them, need to be corrected.

### Root Cause in Previous Submission
In the previous `verify.py`, `build_eos_poly5()` only queried `qmodel.get_cfl_branch(...)` and rejected every parameter point where CFL was not already the global ground state at $n_U$ (`is_cfl_ground_state`), never allowing `Poly5` to match onto the 2SC (or NQ) ground state at $n_U$ and follow the subsequent 2SC$\to$CFL phase transition above $n_U$. Because $K'=K$ pushes the 2SC$\to$CFL transition upward across $3.5\,n_0$ in the QHC21 high-$H$ corridor while strongly stabilizing 2SC at lower $(g_V, H)$, forbidding 2SC-at-$n_U$ discarded the entire viable 2SC-matched branch and created the spurious $\Delta\ln\mathcal{Z}=-5.35$ collapse.

### Changes Implemented
1. **Three-phase thermodynamic ground-state matching for `P1` and `P2` (`build_eos_poly5_ground_state`)**:
   - Replaced CFL-only matching with thermodynamic upper-envelope construction $P_Q(\mu_B) = \max\{0, P_{\rm NQ}, P_{\rm 2SC}, P_{\rm CFL}\}$ with bisected Maxwell crossing chemical potentials $\mu_{\rm tr}$ (used uniformly across all four prescriptions `P1`, `P2`, `P3`, and `P4`).
   - At $n_U$, selects the unique pure thermodynamic ground-state phase (2SC, CFL, or NQ) via convex-envelope uniqueness (rejecting $n_U$ only if it lies strictly inside a first-order coexistence density gap where $\chi_B = \infty$), constructs the $C^2$ `Poly5` bridge to that ground state, and follows the true thermodynamic ground state above $\mu_U$ including any first-order 2SC$\to$CFL Maxwell transition.
2. **Damour–Nagar / Postnikov–Prakash–Lattimer tidal jump (`solve_tov_tidal_2zone`)**:
   - Incorporated the analytic discontinuity $\Delta y = -4\pi r_d^3\Delta\varepsilon / (m(r_d) + 4\pi r_d^3 P_{\rm tr})$ whenever a star's central pressure crosses a first-order phase transition $P_{\rm tr}$, verified against a high-resolution ($h=0.005\text{ km}$) split two-domain reference solver (`M = 2.13163` vs `2.13213 M_sun`, `R = 11.6876` vs `11.6858 km`, `Lambda = 15.89` vs `16.10`, `1.31%`).
3. **Refined 3-phase NJL table & dual-seed 2SC tracing**:
   - Added intermediate $H/G$ knots (`1.13, 1.26, 1.32`), refined the baryon-density interpolation mesh from $0.10\,n_0$ to $0.05\,n_0$, and added dual mid/high-$\mu_q^*$ seeding for 2SC so low-$H$ 2SC branches never break off. Off-grid accuracy is verified in both phases: CFL max $|\Delta P/P|=0.064\%$ and 2SC max $|\Delta P/P|=0.118\%$.
4. **2SC $K'$ sensitivity Jacobian & diagnostic `P1_CFL`**:
   - Added the local 2SC $K'$ sensitivity Jacobian at $n_B = 3.0, 3.5, 4.0\,n_0$ ($\partial(H/G)/\partial(K'/K)|_{\mu,P} = -0.0910$ at $3.5\,n_0$), analytically explaining the strong anomalous 2SC pairing enhancement $H_{\rm eff}^{\rm 2SC} = H - \frac{K'}{4}\sigma_s$.
   - Retained `P1_CFL` strictly as a labeled diagnostic (replacing `P1m`) to contrast directly with true ground-state `P1`.
5. **Revised conclusions**:
   - Retracted the reported "breakdown of fixed-window QHC21 continuity under $K'>0$" and replaced it with the true physical result: **a $K'$-driven CFL$\to$2SC phase-regime switch at $n_U=3.5\,n_0$** with no evidence collapse ($\Delta\ln\mathcal{Z}_{\rm raw} = -0.156$, $\Delta\ln\mathcal{Z}_{\rm data} = -0.314$), sharp downward shifts in `P1` couplings to $(g_V/G, H/G) = (0.632, 1.282)$ at $K'=K$, a free-$K'$ median $K'/K = 1.27$, a lower CFL gap ($173\text{ MeV}$ at $5n_0$, $181\text{ MeV}$ at $7n_0$), and a jump in pQCD compatibility from $0.26 \to 0.99$.
   - Corrected `P2` as well: ground-state matching opens a substantial 2SC-at-$n_U$ tail ($10.4\%$ at $K'=K$, $22.5\%$ with $K'$ free), broadening `P2_KpFree`'s 68% CI downward ($H/G$: $[1.438, 1.566] \to [1.208, 1.542]$; $g_V/G$: $[0.862, 1.241] \to [0.610, 1.202]$), strengthening $r(H, K')$ from $-0.35 \to -0.62$, and raising pQCD survival from $0.42 \to 0.59$.

### Before vs. After Numbers (Point 2)
| Scenario | Quantity | Previous (CFL-forced at $n_U$) | Revised (True 3-phase ground state at $n_U$) | Reviewer benchmark |
|---|---|---:|---:|---:|
| `P1`: `Kp1 - Kp0` | $\Delta\ln\mathcal{Z}_{\rm raw}$ | $-5.35 \pm 0.32$ | **$-0.156 \pm 0.108$** ($\Delta\ln\mathcal{Z}_{\rm data} = -0.314$) | $\approx -0.1$ |
| `P1_Kp1` | $g_V/G$ med [68%] | $1.526\,[1.501, 1.589]$ | **$0.632\,[0.517, 0.805]$** | $\approx 0.61$ |
| `P1_Kp1` | $H/G$ med [68%] | $1.560\,[1.558, 1.571]$ | **$1.282\,[1.228, 1.327]$** | $\approx 1.28$ |
| `P1_Kp1` | Phase @ $n_U=3.5n_0$ / pQCD | $100\%$ CFL / $0.00$ | **$99.3\%$ 2SC ($98.9\%$ 2SC$\to$CFL in star) / $0.99$** | 2SC + transition |
| `P1_KpFree` | $K'/K$ med [68%] | $0.26\,[0.04, 0.39]$ | **$1.27\,[0.31, 1.76]$** | $\approx 1.3$ |
| `P1_KpFree` | $g_V/G$ med [68%] | $1.224\,[1.096, 1.364]$ | **$0.664\,[0.473, 1.098]$** | — |
| `P1_KpFree` | $H/G$ med [68%] | $1.547\,[1.525, 1.578]$ | **$1.261\,[1.170, 1.531]$** ($r(H,K')=-0.86$) | — |
| `P2_Kp1` | $g_V/G$, $H/G$ [68%] | $1.026\,[0.850,1.234]$, $1.500\,[1.433,1.556]$ | **$0.987\,[0.760,1.204]$, $1.485\,[1.375,1.553]$** ($10.4\%$ 2SC) | — |
| `P2_KpFree` | $g_V/G$, $H/G$ [68%] | $1.041\,[0.862,1.241]$, $1.506\,[1.438,1.566]$ | **$0.951\,[0.610,1.202]$, $1.480\,[1.208,1.542]$** ($22.5\%$ 2SC) | — |
| `P2_KpFree` | pQCD survival / $r(H,K')$ | $0.42$ / $-0.35$ | **$0.59$ / $-0.62$** | — |
