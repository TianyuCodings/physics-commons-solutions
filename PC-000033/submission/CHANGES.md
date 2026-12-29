# Revision Summary (`CHANGES.md`) — PC-000033 (Issue #11459)

This document lists each numbered reviewer request from [issue #11459](https://github.com/OpenRSI-Foundation/physics-commons/issues/11459#issuecomment-8163820961) and details exactly how it was addressed in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1

> **1. Please correct the Bondi-versus-Action check: for circular equatorial orbits the code takes the Schott delay as the derivative of arg Z along the same orbit family used for the slow-evolution flux, so the residual cancels identically (adding an arbitrary radius-dependent phase to Z leaves it unchanged) and cannot show that the moving-source phase is negligible; either compute or bound the fixed-source derivative in your theorem independently for the Kerr orbits tabulated (the Suite 3D comparison covers only eccentric Schwarzschild), or remove that evidence claim and label the tabulated Schott values as along-orbit approximations.**

### Diagnosis & What Was Wrong Previously
- In the previous `verify.py`, `compute_circular_kerr_1pa` defined `tau_0 = darg_inf_dr / dom_dr` along the circular orbit family, so $(\vec{\partial}_{\mathcal V}\Omega_\phi)\delta J_\phi^{\mathrm{Schott}} = (\dot{p}\,\partial_p\Omega_\phi)\sum \frac{m\mathcal{F}^{(1),\infty}_{E,\ell m}}{\omega_m}\frac{\partial_p\arg Z^\infty}{\partial_p\omega_m}$ cancelled $-\frac{1}{2}\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ **identically by algebra** (the reported `6.25e-7`–`7.85e-7` residuals were purely finite-difference step mismatch between `eps = 1e-5` and `dp = 1e-3*r0`). Likewise, in `compute_generic_kerr_1pa` (Table B), `tau_inf` used the along-orbit $\partial_p\arg Z^\infty / \partial_p\omega$ rather than an orbit-independent or fixed-source delay.
- Consequently, the previous claim that the moving-source phase at $\mathscr{I}^+$ is suppressed to `10^-8--10^-6` of $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ across all Kerr orbits was unsupported.

### How It Was Addressed
1. **Exact Kerr S-Matrix Phase Decomposition Theorem (new exact result in `SOLUTION.md` Sec. 3, verified in Suite 3D-i):**
   Using $\mathcal{PT}$ symmetry of bound Kerr geodesics (with turning point at $q_r=0, q_\theta=0$) and the vacuum scattering relation $\mathbf{a}^{\mathrm{ret}} = -\eta\,\mathbf{S}_{\ell m\omega,\pm}(\mathbf{a}^{\mathrm{ret}})^*$ for the source-free radiative field $h^{(1)\mathrm{rad}}$, we proved the exact decomposition across all spins $a/M \in [0, 1)$, eccentricities, inclinations, and superradiant modes:
   $$\arg\!\bigl(Z^\infty_{\ell m k n}(\mathcal{V})\bigr) \equiv \text{const} + \delta_{\ell m\omega,\pm}(\omega) + \phi^{\mathrm{src}}_{\ell m k n}(\mathcal{V}), \qquad \delta_{\ell m\omega,\pm}(\omega) := \frac{1}{2}\arg\!\bigl(R^{\mathrm{Kerr}}_{\ell m\omega,\pm}\bigr),$$
   where $R^{\mathrm{Kerr}}_{\ell m\omega,\pm} = \frac{B_{\mathrm{TS}} + (-1)^{\ell+m+k}\,12 i M\omega}{16\omega^4}\frac{B^{\mathrm{ref}}_{\ell m\omega}}{B^{\mathrm{inc}}_{\ell m\omega}}$ is purely a vacuum homogeneous Teukolsky scattering quantity (zero orbit or $Z^\infty$ dependence), and the near-zone horizon-leakage phase $\phi^{\mathrm{src}}_{\ell m k n}$ satisfies the exact closed-form Kerr unitarity identity
   $$\sin^2\!\bigl(\phi^{\mathrm{src}}_{\ell m k n}\bigr) \equiv \frac{\bigl|1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|^2\bigr|\,\bigl|\mathcal{F}^{\mathcal H}_{\ell m k n}/\mathcal{F}^\infty_{\ell m k n}\bigr| - \bigl(1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|\bigr)^2}{4\,|R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|},$$
   verified in Suite 3D-i to relative error `1.41e-10`–`9.10e-08` across 8 Kerr orbits (including retrograde Kerr, prograde superradiant Kerr down to $r_0 = 3M$ at $a = 0.9$, eccentric Kerr, and generic eccentric-inclined Kerr).
2. **Orbit-Independent Vacuum Kerr S-Matrix Schott Term & Non-Circular Bondi-vs-Action Check Across ALL 13 Tabulated Orbits (Suite 4, Tables A & B):**
   - Replaced the tautological along-orbit Schott delay with the strictly orbit-independent vacuum Kerr half-S-matrix delay $\tau^{\mathrm{WS}}_{\ell m\omega,\pm} := \frac{1}{2}\partial_\omega\arg(R^{\mathrm{Kerr}}_{\ell m\omega,\pm})$ across every single orbit in Tables A and B (using 4th-order radial differences and exact analytic $d\Omega_\phi/dr_0$ on Table A, and vacuum $R^{\mathrm{Kerr}}$ with pure-$\omega$ fallback on Table B).
   - Computed the exact non-circular Bondi-vs-Action residual
     $$\mathcal{R}_{\mathrm{WS}} := \frac{1}{2}\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}} + (\vec{\partial}_{\mathcal V}\Omega^i)\,\delta J_i^{\mathrm{Schott,WS},\infty} = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{E,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\ell m k n},$$
     asserting agreement with the direct horizon-leakage sum $-\sum(\mathcal{F}^{(1),\infty}_{E,\vec k}/\omega_{\vec k})\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\vec k}$ (`id_err` = `4.06e-11`–`1.67e-06` in Table A, `6.46e-06`–`2.95e-04` in Table B).
3. **Explicit Non-Circularity / Arbitrary Phase-Injection Test (Suite 3D-iv):**
   Injected an arbitrary radius-dependent phase $Z^\infty_{22} \to e^{i\chi(r_0)} Z^\infty_{22}$ ($\chi(r_0) = 0.05/r_0$) on strong-field Kerr $(a=0.9, r_0=6M)$ and asserted:
   - Old along-orbit residual shift = `0.000e+00` (proving the exact tautology noted by the reviewer);
   - New vacuum-WS residual $\mathcal{R}_{\mathrm{WS}}$ shifts by `-2.350772e-07`, matching the exact analytic prediction $-\mathcal{F}^{(1),\infty}_{E,22}\vec{\partial}_{\mathcal V}\chi / \omega_{22}$ to `rel = 2.09e-11`;
   - Pure-$\omega$ `tau_WS_kerr_pure_omega(a, l, m, k, om)` (taking zero orbit inputs) agrees with the vacuum `R_kerr` stencil to `rel = 5.19e-07`.
4. **Exact Fixed-Source Delay in Schwarzschild & Transparent Labeling in Spinning Kerr (Suite 3D-ii, `SOLUTION.md` Secs. 3–4, `## Claim`, `## Which open part`):**
   - In Schwarzschild ($a = 0$), Suite 3D-ii now computes the **exact fixed-source derivative** $\tau^{\mathrm{fix}}_{\mathrm{RWZ}} = \partial_\omega^{\mathrm{fix}}\arg C^+_{\mathrm{RWZ}}(r_0,\omega)$ directly in the gauge-invariant Regge–Wheeler/Zerilli formalism (holding $r_0$ and the real source weights fixed) across $r_0 \in \{6, 10, 12.5, 20\}M$, proving directly that $\tau^{\mathrm{fix}}_{\mathrm{RWZ}}$ lies strictly between $\tau^{\mathrm{WS}}$ and $\tau^{\mathrm{along}}$ for every mode (e.g., at $r_0=10M$ $(2,2)$: $\tau^{\mathrm{WS}} = -1.98018461$, $\tau^{\mathrm{fix}}_{\mathrm{RWZ}} = -1.98010624$, $\tau^{\mathrm{along}} = -1.97998110$).
   - In spinning Kerr ($a \neq 0$), we explain explicitly why naive off-shell differentiation of the $s=-2$ Teukolsky source integral fails (off-shell $\nabla_\beta T^{\alpha\beta} \neq 0$ excites the pure-gauge sector of $\mathcal{S}_4^\dagger\Phi^{\mathrm{in}}$, so evaluating the small residual $\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ requires solving the off-shell relaxed Lorenz-gauge operator $\delta E(\omega)[\bar{h}] = 8\pi T^{(1)}_{\vec k}$). Accordingly, we withdrew the `10^-8--10^-6` evidence claim, labeled all tabulated Schott values explicitly as **orbit-independent vacuum Kerr S-matrix Schott values** $\delta(E, L_z, Q)^{\mathrm{Schott,WS},\infty}$, and in Table A also print the along-orbit approximation $\delta E^{\mathrm{Schott,along},\infty}$ side-by-side (`|al-WS|/|WS|` from `8.24e-7` at $a=0, r_0=20M$ up to `1.98e-2` at $a=0.9, r_0=6M$).

### Old vs. New Numbers (Bondi-vs-Action Residual & Schott Terms)

| Orbit | Old tautological `|disc/F2V|` | New non-circular `|R_WS/F2V|` | Old $\delta E^{\mathrm{Schott,al},\infty}$ | New $\delta E^{\mathrm{Schott,WS},\infty}$ | `|al-WS|/|WS|` |
|---|---:|---:|---:|---:|---:|
| $a=0.9, x=-1, r_0=10M$ | `7.85e-07` | **`1.61e-03`** | `-1.5276e-04` | **`-1.5325e-04`** | `3.21e-03` |
| $a=0.6, x=-1, r_0=10M$ | `7.66e-07` | **`6.78e-04`** | `-1.4312e-04` | **`-1.4331e-04`** | `1.35e-03` |
| $a=0.5, x=-1, r_0=10M$ | `7.60e-07` | **`4.84e-04`** | `-1.4016e-04` | **`-1.4029e-04`** | `9.67e-04` |
| $a=0.0, x=+1, r_0=10M$ | `7.29e-07` | **`4.28e-05`** | `-1.2722e-04` | **`-1.2723e-04`** | `8.56e-05` |
| $a=0.5, x=+1, r_0=10M$ | `7.01e-07` | **`8.44e-05`** | `-1.1707e-04` | **`-1.1705e-04`** | `1.69e-04` |
| $a=0.6, x=+1, r_0=10M$ | `6.95e-07` | **`1.24e-04`** | `-1.1534e-04` | **`-1.1531e-04`** | `2.47e-04` |
| $a=0.9, x=+1, r_0=10M$ | `6.78e-07` | **`3.21e-04`** | `-1.1071e-04` | **`-1.1064e-04`** | `6.43e-04` |
| $a=0.9, x=+1, r_0=6M$ | `6.25e-07` | **`9.71e-03`** | `-1.9227e-04` | **`-1.8854e-04`** | `1.98e-02` |
| $a=0.0, x=+1, r_0=20M$ | `7.30e-07` | **`4.12e-07`** | `-8.2367e-06` | **`-8.2366e-06`** | `8.24e-07` |
| B1: Ecc. Schw. $(0, 10, 0.2, 1)$ | `8.91e-07` | **`1.05e-04`** | `-1.2173e-04` | **`-1.2176e-04`** | `2.31e-04` |
| B2: Ecc. Eq. Kerr $(0.5, 8, 0.2, 1)$ | `5.33e-07` | **`3.80e-04`** | `-1.8909e-04` | **`-1.8894e-04`** | `8.06e-04` |
| B3: Incl. Sph. Kerr $(0.6, 8, 0, 0.6)$ | `1.12e-08` | **`1.73e-04`** | `-2.2249e-04` | **`-2.2242e-04`** | `3.39e-04` |
| B4: Generic Kerr $(0.6, 8, 0.1, 0.9)$ | `3.61e-07` | **`3.67e-04`** | `-2.0850e-04` | **`-2.0834e-04`** | `7.45e-04` |

*(At $a=0.9, x=+1, r_0=6M$: ratio to Trestini 4PN updates from `0.28082` [$71.9\%$ suppression] to `0.27537` [$72.5\%$ suppression]; strong-field sign-reversed $\vec{\partial}_{\mathcal V}\delta E^{\mathrm{Schott,WS},\infty}$ updates from `+1.0417e-05` to `+1.0636e-05` [$2.50\times$ larger than $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$]. On B3/B4, $\delta Q^{\mathrm{Schott,WS},\infty}$ updates from `-2.1408e-02` to `-2.1404e-02` and from `-5.7891e-03` to `-5.7866e-03`. All 1PA slow-evolution fluxes $\mathcal{F}^{(2)\mathcal V,\infty}$ and $\mathcal{F}^{(2)\mathcal V,\mathcal H}$ are unchanged within 4th-order vs 2nd-order finite-difference refinement $\sim 10^{-5}$.)*

---

## Reviewer Request 2

> **2. Please correct the statement that Suite 3 verifies the Eq. (212) slow-evolution flux of arXiv:2609.08995: Suite 3C only evaluates and prints the expression, with no reference value or comparison, so either compare it with an independent published or separately computed result or withdraw the validation claim.**

### Diagnosis & What Was Wrong Previously
- Inspecting `arXiv:2609.08995` (`2609.08995_src/main.tex`, Sec. VI) confirmed that Leather et al. do **not** separately tabulate numerical values of Eq. (212) $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ (they add Eq. (212) to $\mathcal{F}^{(2)}_{\ell m}$ only inside the 4.5PN graphical comparison). The previous Suite 3C only evaluated and printed $\mathcal{F}^{(2)\mathcal V}_{(2,1),(2,2)}$ at $r_0 = 10, 12.5, 20M$ with zero assertions and zero independent comparators.

### How It Was Addressed
1. **Withdrew any claim of comparing against tabulated numerical values in `2609.08995`** and stated transparently in `SOLUTION.md` that `2609.08995` does not publish a separate numerical table of Eq. (212).
2. **Added TWO genuinely independent comparators with strict assertions in Suite 3C (`verify.py`) across $r_0 \in \{10.0, 12.5, 20.0, 50.0, 100.0\}M$ for BOTH $(2,1)$ and $(2,2)$:**
   - **Independent Strong-Field Computation (Regge–Wheeler/Zerilli solver, Hopper & Evans `arXiv:1006.4907` / Martel & Poisson 2005):** Implemented a completely independent 1D Regge–Wheeler (odd) and Zerilli–Moncrief (even) point-particle solver (zero Teukolsky, Sasaki–Nakamura, SWSH, or GHP code), computing BOTH the $(2,1)/(2,2)$ mode amplitudes AND the full $\ell \le 6$ total 0PA flux $F_\Omega^{(0)}$ independently (total $F_\Omega^{(0)}$ agrees to $< 10^{-8}$; `4.24e-11` at $10M$). Asserts relative agreement `< 1e-6` across all 5 radii and both modes.
   - **Published Analytic PN Reference (Fujita & Iyer `arXiv:1005.2266` Eqs. (4.3a)–(4.3b), (4.11)–(4.12) + Warburton et al. `arXiv:2407.00366` Eqs. (292), (224) + Trestini `arXiv:2504.13245` Eq. (51)):** Assembled the published analytic 5.5PN waveform amplitudes & phases with the published 4.5PN test-mass total flux (plus 4PN horizon absorption $\kappa = 1$), verifying smooth $\mathcal{O}(y^5)$ convergence across $r_0 = 10M \to 100M$, and verified exact analytic leading-4PN equivalence of $\mathcal{F}^{(2)\mathcal V}_{22}$ (single $m>0$) with all five published coefficients of Trestini (`2504.13245` Eq. (51)) for $\mathcal{F}^\infty_E(y) - \Omega\mathcal{F}^\infty_J(y)$.
   - Also upgraded Suite 3B to verify the 5.5PN phase-delay coefficient `d(tau)/y^(3/2)` against the published Fujita–Iyer (`1005.2266` Eq. (4.3a)) exact value $+\frac{428}{105}\pi = +12.80573\,M$ (`+12.78614 M`, `rel = 1.53e-03` at $r_0 = 400M$).

### Suite 3C Independent Verification Results (New vs. Previously Uncompared)

| $r_0/M$ | Mode | Teukolsky $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ | Independent RW/Zerilli (`1006.4907`) | `rel(Teuk-RWZ)` | Published FI-5.5PN (`1005.2266`+`2407.00366`) | `rel(Teuk-PN)` |
|---:|---|---:|---:|---:|---:|---:|
| `10.0` | `(2,1)` | `+2.14068280e-09` | `+2.14068286e-09` | `3.11e-08` | `+2.16150701e-09` | `-9.63e-03` |
| `10.0` | `(2,2)` | `+2.87210352e-07` | `+2.87210356e-07` | `1.39e-08` | `+2.90511437e-07` | `-1.14e-02` |
| `12.5` | `(2,1)` | `+2.22775835e-10` | `+2.22775839e-10` | `1.74e-08` | `+2.23564039e-10` | `-3.53e-03` |
| `12.5` | `(2,2)` | `+4.66614135e-08` | `+4.66614128e-08` | `1.54e-08` | `+4.68444812e-08` | `-3.91e-03` |
| `20.0` | `(2,1)` | `+2.22691153e-12` | `+2.22691152e-12` | `4.48e-09` | `+2.22777182e-12` | `-3.86e-04` |
| `20.0` | `(2,2)` | `+9.58990998e-10` | `+9.58990980e-10` | `1.85e-08` | `+9.59387962e-10` | `-4.14e-04` |
| `50.0` | `(2,1)` | `+3.14341066e-16` | `+3.14341080e-16` | `4.63e-08` | `+3.14342447e-16` | `-4.39e-06` |
| `50.0` | `(2,2)` | `+4.20370237e-13` | `+4.20370234e-13` | `7.22e-09` | `+4.20372214e-13` | `-4.70e-06` |
| `100.0` | `(2,1)` | `+3.76982173e-19` | `+3.76982193e-19` | `5.43e-08` | `+3.76982187e-19` | `-3.62e-08` |
| `100.0` | `(2,2)` | `+1.09112237e-15` | `+1.09112267e-15` | `2.76e-07` | `+1.09112269e-15` | `-2.96e-07` |

*(Leading 4PN Trestini `2504.13245` Eq. (51) at $r_0=100M$: $\mathcal{F}^{(2)\mathcal V}_{22} = +1.09112253\times 10^{-15}$ vs Eq. (51) $= +1.14714986\times 10^{-15}$, relative difference `-4.884e-02`, matching the expected $\mathcal{O}(y)$ 1PN remainder.)*

---

## Compliance & QA Checks
- **7 exact H2 sections** in `SOLUTION.md`: `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`.
- **Sources:** Added the 4 newly opened comparator papers (`1005.2266`, `1006.4907`, `2107.01298`, `2407.00366`) and verified all 20 entries in `## Sources` were directly opened with URLs and arXiv IDs.
- **Verification script:** `cd /tmp && python3 -W error /workspace/submission/PC-000033/verify.py` uses Python 3 stdlib, `numpy`, and `scipy` only, makes no network calls, produces zero warnings, and passes all 4 verification suites with exit code `0` in `186.43s`.
