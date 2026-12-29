# Summary of Revisions Addressing Issue #11614 Reviewer Requests (PC-000822)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in response to the three numbered reviewer requests on GitHub Issue `#11614`.

---

## Request 1: Periodic Steady-State Convergence & Thin/Thick-Snow Characterization of ICON-A's 10 cm Slab

**Reviewer request:**
> "Please recompute the snow-depth and ICON-A table at a periodic steady state and update the conclusions and verify.py to match: the current 10-day runs are still drifting by about 3 to 16 W/m2, and in our 200-day reruns of your solver several values change materially (for example, continuum melt for 15 cm snow at F=200 falls from 9.17 to 6.69 W/m2), while the 10 cm slab also strongly suppresses thin-snow melt in some cases, so please revisit the description of it as a thick-snow bias."

### What Changed in `verify.py` and `SOLUTION.md`
1. **True Periodic Steady State (PSS) Solver & 600-Day Brute-Force Validation:**
   - Replaced the under-converged 10-day runs (`n_days=10, spinup_days=7, Ts_init=-2.0`) in Part 2.4 (and tightened Part 2.3 bare-ice runs) with an exact periodic-steady-state solver exploiting the exact periodic-mean conduction identity (for $I=0$, integrating Eq. 20 over one diurnal period proves $\overline{T}(z)$ is strictly piecewise linear between $\overline{T}_s$ and $T_b$ even with nonlinear brine heat capacity), followed by unperturbed daily time-stepping until **both** $|\dot{E}_{\text{drift}}| < 10^{-4}\text{ W m}^{-2}$ and day-to-day $|\Delta\overline{Q}_{\text{top}}| < 10^{-4}\text{ W m}^{-2}$ (enforced by explicit `assert abs(dE_drift) < 1e-3`, `assert day_diff < 1e-4`, and discrete energy closure `< 1e-8 W m^-2` on every entry in Parts 2.3–2.5).
   - Added Part 2.6 in `verify.py` running an **unperturbed 600-day brute-force integration** from $T_{s,\text{init}}=-2^\circ\text{C}$ on the reviewer's benchmark case (`h_s = 0.15 m, F_const = 200 W/m^2, Cont`), reproducing:
     - Old days 8–10 average: `9.17 W m^-2` ($\dot{E}_{\text{drift}} = -11.37\text{ W m}^{-2}$),
     - Day 200 (matching the reviewer's 200-day rerun): `6.692 W m^-2` ($\dot{E}_{\text{drift}} = -0.0870\text{ W m}^{-2}$),
     - Day 600 (converged PSS): `6.680 W m^-2` ($\dot{E}_{\text{drift}} = -0.00000\text{ W m}^{-2}$),
     matching the accelerated PSS solver (`6.680 W m^-2`) to **`6.08e-06 W m^-2`**, along with spatial `(96, 32)` (`6.681 W m^-2`) and temporal `dt=300 s` (`6.719 W m^-2`) refinement checks.
2. **Updated Snow-Depth & ICON-A Table (Old 10-Day vs. New True PSS, $|\dot{E}_{\text{drift}}| < 10^{-4}\text{ W m}^{-2}$):**

| $h_s$ (m) | $F_{\text{const}}$ ($\text{W m}^{-2}$) | `0L` (old $\to$ **new**) | `3L` (old $\to$ **new**) | `5L` (old $\to$ **new**) | `Cont` (old $\to$ **new**) | `3L-ICON` (old $\to$ **new**) | New `3L-ICON` vs. `Cont` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.02 | 180.0 | 10.79 $\to$ **10.79** | 9.23 $\to$ **5.38** | 5.01 $\to$ **1.22** | 0.00 $\to$ **0.00** | 0.00 $\to$ **0.00** | both $0.00$ |
| 0.02 | 200.0 | 16.41 $\to$ **16.41** | 14.85 $\to$ **11.14** | 10.70 $\to$ **6.48** | 0.80 $\to$ **0.00** | 0.00 $\to$ **0.00** | both $0.00$ |
| 0.02 | 220.0 | 22.83 $\to$ **22.83** | 21.32 $\to$ **18.09** | 17.57 $\to$ **13.66** | 7.20 $\to$ **4.35** | 4.49 $\to$ **1.98** | **$-54.6\%$** ($-2.38\text{ W m}^{-2}$) |
| 0.02 | 240.0 | 29.96 $\to$ **29.96** | 28.54 $\to$ **25.99** | 25.37 $\to$ **22.16** | 15.90 $\to$ **13.62** | 14.12 $\to$ **12.28** | **$-9.9\%$** ($-1.34\text{ W m}^{-2}$) |
| 0.02 | 252.0 | 34.59 $\to$ **34.59** | 33.19 $\to$ **31.14** | 30.42 $\to$ **27.78** | 21.81 $\to$ **20.09** | 20.51 $\to$ **19.20** | **$-4.5\%$** ($-0.89\text{ W m}^{-2}$) |
| 0.15 | 180.0 | 10.83 $\to$ **10.83** | 10.20 $\to$ **7.96** | 3.51 $\to$ **1.34** | 3.48 $\to$ **1.23** | 0.00 $\to$ **0.00** | **$-100.0\%$** ($-1.23\text{ W m}^{-2}$) |
| 0.15 | 200.0 | 16.46 $\to$ **16.46** | 15.82 $\to$ **13.73** | 9.19 $\to$ **6.74** | 9.17 $\to$ **6.68** | 0.00 $\to$ **0.00** | **$-100.0\%$** ($-6.68\text{ W m}^{-2}$) |
| 0.15 | 220.0 | 22.88 $\to$ **22.88** | 22.24 $\to$ **20.44** | 16.21 $\to$ **13.98** | 16.15 $\to$ **13.89** | 3.37 $\to$ **2.02** | **$-85.5\%$** ($-11.87\text{ W m}^{-2}$) |
| 0.15 | 240.0 | 30.01 $\to$ **30.01** | 29.40 $\to$ **27.99** | 24.26 $\to$ **22.51** | 24.16 $\to$ **22.35** | 13.41 $\to$ **12.43** | **$-44.4\%$** ($-9.93\text{ W m}^{-2}$) |
| 0.15 | 252.0 | 34.65 $\to$ **34.65** | 34.03 $\to$ **32.88** | 29.53 $\to$ **28.12** | 29.40 $\to$ **27.93** | 20.07 $\to$ **19.37** | **$-30.7\%$** ($-8.56\text{ W m}^{-2}$) |

3. **Tightened Bare-Ice PSS Table (Part 2.3):** Upgrading Part 2.3 from $|\dot{E}_{\text{drift}}| \le 0.12\text{ W m}^{-2}$ to $|\dot{E}_{\text{drift}}| < 10^{-4}\text{ W m}^{-2}$ produced minor refinements (`S=1, N=128`: `42.53 -> 42.61 W m^-2`, `T_{s,min}: -2.55 -> -2.53 C`, `Q_bot: +0.49 -> +0.50`; `S=5, N=128`: `42.06 -> 42.08 W m^-2`; `S=1, 3L` still captures `13.1%` of continuum bare-ice suppression).
4. **Revised Physical Characterization (Replacing "Thick-Snow Bias" with Depth-Blind, Sign-Reversing Slab Distortion):**
   - Added Part 2.5 in `verify.py` sweeping $h_s \in \{0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.25\}\text{ m}$ at $F_{\text{const}}=220$ and $240\text{ W m}^{-2}$ and computing the fresh-ice admittance crossover ($h_s^* = 0.54\text{ cm}$) and wave-interference admittance minimum ($|Y_{\min}| = 3.64\text{ W m}^{-2}\text{ K}^{-1}$ at $h_s = 13.07\text{ cm}$).
   - Replaced all "thick-snow bias" phrasing throughout `SOLUTION.md` with the accurate physical diagnosis: because ICON-A's artificial $10\text{ cm}$ ice slab ($\omega C_{\text{surf}} = 13.82\text{ W m}^{-2}\text{ K}^{-1}$ under Winton Table 1 constants; $14.04\text{ W m}^{-2}\text{ K}^{-1}$ under ICON-A constants) sits above the zero-heat-capacity snow layer and overwhelms $K_{\text{top}}(h_s) \le 2.03\text{ W m}^{-2}\text{ K}^{-1}$, `3L-ICON` becomes **virtually blind to snow depth** (`1.94–2.03 W m^-2` across $h_s = 0.005\text{–}0.25\text{ m}$ at $F_{\text{const}}=220$, vs. Continuum `0.00–13.89 W m^-2`; `12.23–12.43 W m^-2` at $F_{\text{const}}=240$, vs. Continuum `7.53–22.35 W m^-2`). Consequently, `3L-ICON` **strongly suppresses both thick ($15\text{ cm}$: $-30.7\%$ to $-100\%$) and thin ($2\text{ cm}$: $-54.6\%$ at $F_{\text{const}}=220$, $-9.9\%$ at $240$, $-4.5\%$ at $252$) snow melt** wherever $|Y_{\text{cont}}(h_s)| < \omega C_{\text{surf}}$, while **reversing sign to over-predict melt** on ultra-thin snow ($h_s \le 0.01\text{ m}$: e.g., $+62.4\%$ at $h_s = 0.005\text{ m}, F_{\text{const}} = 240$, and $1.94$ vs. $0.00\text{ W m}^{-2}$ at $F_{\text{const}} = 220$).

---

## Request 2: Attribution to North (1975) & Cahalan and North (1979) and Precise Statement of Novelty

**Reviewer request:**
> "Please cite North (1975, J. Atmos. Sci. 32, 1301) for the hypergeometric solution of the diffusive ice-albedo model and Cahalan and North (1979, J. Atmos. Sci. 36, 1178) for the slope-stability theorem, and restate Theorem 1 and the exact solution as extensions or applications of these results, saying precisely what is new (for instance the two-step albedo or the dynamic ice-line spectrum)."

### What Changed in `SOLUTION.md` and `verify.py`
1. **Explicit Citations Added (`## Sources`, `## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`):**
   - Cited **North, G. R. (1975)**, *Analytical Solution to a Simple Climate Model with Diffusive Heat Transport*, *J. Atmos. Sci.* 32(7), 1301–1307 (`doi:10.1175/1520-0469(1975)032<1301:ASTASC>2.0.CO;2`) for the hypergeometric/Legendre closed-form solution and Green's function of the single-step diffusive EBM.
   - Cited **Cahalan, R. F., & North, G. R. (1979)**, *A Stability Theorem for Energy-Balance Climate Models*, *J. Atmos. Sci.* 36(7), 1178–1188 (`doi:10.1175/1520-0469(1979)036<1178:ASTFEB>2.0.CO;2`) for the slope-stability theorem of the self-adjoint diagnostic-isotherm single-step model.
   - Cited **North, G. R., Cahalan, R. F., & Coakley, J. A., Jr. (1981)**, *Energy-Balance Climate Models*, *Rev. Geophys. Space Phys.* 19(1), 91–121 (NASA TM-82047, read in full: Appendix II Eqs. A.1–A.12, Sect. 6.c Eqs. 86–105, Sect. 7 Eqs. 121–133), explicitly attributing Theorem 4's edge-flux formula as an application of their Sect. 7 Green's-function perturbation theory.
2. **Restatement of Exact Solution & Theorem 1 with Explicit Classical-vs.-New Boundary:**
   - **Exact solution (Sect. 1.1–1.2):** Explicitly framed as extending North (1975)'s single-step hypergeometric/Green's-function solution to the **two-step Jormungand bare-ice/snow albedo** ($\alpha_1, \alpha_i, \alpha_2, \rho$), clarifying what is new: the bare-ice branch Eq. (8) with remote snow-cap cooling $-(\alpha_2-\alpha_i)c_1(\rho)u_e(\eta)$, the closed-form snow-line V-kink jump Eq. (10), universal equatorial instability on the two-step branch (Theorem 2), the $N \to \infty$ truncation audit of Walsh (2016)'s $N=1,2,5$ Galerkin schemes, and the $Q$-invariant SICI-exact *Existence vs. Accessibility* phase diagram (Theorem 3).
   - **Theorem 1 (Sect. 1.3):** Explicitly framed as extending Cahalan & North (1979)'s self-adjoint diagnostic-isotherm slope-stability theorem to the **non-self-adjoint infinite-dimensional coupled dynamic-ice-line PDE** (coupling North's PDE to Widiasih 2013 / Walsh 2016's prognostic ODE $\dot{\eta} = \varepsilon(T(\eta,t)-T_c)$) on both smooth branches of the two-step albedo for **all finite $R > 0, \varepsilon > 0$**. Derived the manifestly $O(n^{-4})$-convergent unified dispersion relation Eq. (13') proving: (i) the non-self-adjoint coupled spectrum is purely real (zero Hopf bifurcations for all $R,\varepsilon>0$), (ii) $T_0'(\eta^*) < 0$ remains necessary and sufficient for all $R,\varepsilon>0$, and (iii) Eq. (13') smoothly bridges Walsh (2016)'s Fenichel slow limit ($\varepsilon \to 0^+$) and Cahalan & North (1979)'s diagnostic-isotherm dispersion relation ($\varepsilon \to \infty$).
   - **Added numerical limit verification in `verify.py` Part 1.2:** Explicitly checks Eq. (13') at $\eta^* = 0.20, 0.03, 0.60$ from $\varepsilon = 10^{-3}$ ($\lambda/(\varepsilon T_0') = 0.9941, 0.9933, 0.9542$) to $\varepsilon = 10^6$ (matching Cahalan & North's $\lambda_{\text{CN}} = -1.615418, +5.591758, -0.189427$ to $8.21\times 10^{-9}, 7.18\times 10^{-6}, 3.27\times 10^{-9}$), cross-checked against the 200-cell coupled FV Jacobian at $\varepsilon = 10^4$ (`-1.615819` vs. `-1.615418`, rel. diff. `2.48e-04`, with `max|Im(lambda)| = 0.00e+00`).

---

## Request 3: Correction of Waterbelt Accessibility Statement at $\phi_\rho = 20^\circ$

**Reviewer request:**
> "Please correct the statement that waterbelts at a 20 degree snow line are accessible only when diffusivity is weak and ocean albedo is high, because your own table shows accessible cases at low ocean albedo (0.07 with D=0.20, and 0.20 with D=0.25)."

### What Changed in `SOLUTION.md` and `verify.py`
1. **Corrected Statements Everywhere (`## Result`, `## Verification`, `## Comparison with known results`):**
   - Removed the inaccurate claim *"waterbelts are accessible only when both atmospheric diffusivity is weak and ocean TOA albedo is high"*.
   - Replaced it with the exact monotone trade-off curve $D < D_{\text{acc}}(\alpha_1)$ at $\phi_\rho = 20^\circ$, explicitly stating that **waterbelts remain accessible even at low ocean albedo provided atmospheric diffusivity is sufficiently weak**:
     - $\alpha_1 = 0.07$: accessible iff $D < D_{\text{acc}} = 0.2126\text{ W m}^{-2}\text{ K}^{-1}$ ($D = 0.20$ is **ACC**: $\phi_{\rho,\text{acc}} = 19.39^\circ, \Delta A_{\text{WB}} = 8.39, \Delta A_{\text{acc}} = +1.87\text{ W m}^{-2}$; $D \ge 0.25$ is **HID**: $\Delta A_{\text{acc}} = -9.98$ to $-35.83\text{ W m}^{-2}$).
     - $\alpha_1 = 0.10$: accessible iff $D < D_{\text{acc}} = 0.2214\text{ W m}^{-2}\text{ K}^{-1}$ (Sengupta's $D_{\text{eff}} = 0.3355$ is **HID**: $\Delta A_{\text{acc}} = -25.68\text{ W m}^{-2}$).
     - $\alpha_1 = 0.20$: accessible iff $D < D_{\text{acc}} = 0.2539\text{ W m}^{-2}\text{ K}^{-1}$ ($D = 0.20, 0.25$ are **ACC**: $\Delta A_{\text{acc}} = +7.88, +0.91\text{ W m}^{-2}$; $D \ge 0.30$ is **HID**: $-9.66$ to $-22.95\text{ W m}^{-2}$).
     - $\alpha_1 = 0.32$: accessible iff $D < D_{\text{acc}} = 0.3213\text{ W m}^{-2}\text{ K}^{-1}$ ($D = 0.20, 0.25, 0.30$ are **ACC**: $\Delta A_{\text{acc}} = +15.45, +9.58, +3.57\text{ W m}^{-2}$; $D \ge 0.35$ is **HID**: $-4.42, -8.60\text{ W m}^{-2}$).
2. **Expanded Phase Table & Assertions in `verify.py` Part 1.4:**
   - Computed and asserted $D_{\text{acc}}(\alpha_1)$ for $\alpha_1 \in \{0.07, 0.10, 0.20, 0.32\}$, added explicit assertions confirming `(0.07, 0.20)` and `(0.20, 0.25)` are `ACC` while `(0.07, 0.25)` and `(0.20, 0.30)` are `HID`, and displayed the complete 16-row phase table in `SOLUTION.md` (including `D=0.20` and `D=0.38` so every quoted value appears directly in the table).

---

## Additional Consistency & Hygiene Fixes
- Removed the uncited, unopened `Song et al. (2023)` entry from `## Sources` so every listed source was directly opened and verified.
- Reconciled the minor Part 3 reporting detail (`T_o - T_f = +1.60 K` at $h_0 = 100, 200\text{ m}$ and `+1.62 K` at $h_0 = 350\text{ m}$, matching `verify.py` stdout verbatim).
- Updated `## Comparison with known results` to record Issue `#11614` as the prior version of this submission (with zero other independent submissions for PC-822 / PC-000822).
- Timed `verify.py` offline from `/tmp`: **111.92 s** (under 2 minutes, well below the 5-minute limit), exit code **0**.
