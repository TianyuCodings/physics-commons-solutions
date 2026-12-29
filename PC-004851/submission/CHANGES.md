# Summary of Revisions for PC-004851 (Issue #11946)

This revision addresses all three reviewer points from issue `#11946` (`2026-12-29`), updates both `SOLUTION.md` and `verify.py` accordingly, and verifies all updated formulas and numbers offline under `python3 -W error` (`21.77 s`, exit code `0`).

---

## Reviewer Point 1: Four-Regime Ideal-Tearing Law Discontinuity, Quadruple-Point Solver Value, and `verify.py` Check

**Reviewer request:**
> Please correct the statement that the four-regime ideal-tearing law is continuous and accurate to below `1%` at the quadruple point: your coefficients jump by about `18%` across the I/II boundary (`0.729` to `0.860`) and the III/IV boundary (ratio `0.860/0.730`), the check at lines `299-304` of `verify.py` only tests powers of `1` without the coefficients or the solver, and your own eigenvalue solver at `P_sc = P_de = 1` (`S = 1e8` and `1e10`) gives `a/L` of about `1.04` to `1.05` times `S^(-1/3)`, so present the four formulas as asymptotic limits away from the boundaries or give an interpolation checked against the solver there.

**Changes made:**
1. **Removed all false continuity and `<1%` quadruple-point claims** from `SOLUTION.md` (`## Result`, `## Derivation`, `## Verification`, `## Comparison with known results`) and deleted the tautological power-of-`1` assertions in `verify.py` (old lines `299–304`).
2. **Presented the four power-law formulas explicitly as asymptotic limits valid well inside each quadrant away from the boundaries**, stating the exact `+17.87%` prefactor jump (`0.86025 / 0.72983 = 1.1787`) across the I/II and III/IV boundaries and documenting the `-9.75%` to `-20.52%` errors on the four boundaries and `-29.88%` to `-30.41%` errors at the quadruple point `(1, 1)` when applied piecewise.
3. **Derived and verified the Exact 2D-to-1D Ideal-Tearing Reduction Theorem** for the full 4th-order linearized KREHM/two-fluid BVP at $\max_k[\gamma(k)\tau_A] = 1$: resistivity and electron inertia combine identically into $S_{\rm eff} = S/(1 + P_{de}^2)$, collapsing the 2D $(P_{\rm sc}, P_{de})$ plane to $a_{\rm IT}/L = (1 + P_{de}^2)^{1/3} S^{-1/3} \Phi(P_{\rm sc}/\sqrt{1+P_{de}^2}; S_{\rm eff})$ (verified in `verify.py` Block 2b across $P_{de} \in \{0, 1, 5\}$ at fixed $S_{\rm eff} = 10^8$, invariant spread `6.10e-6`). This proves $c_{\rm IV} = c_{\rm I}^2 = (0.62349)^2 = 0.38874$ (and $c_{k,{\rm IV}} = c_{k,{\rm I}} c_{\rm I}^{1/2} = 1.0735$), showing Regimes I and IV share the identical asymptotic prefactor $c_{\rm I}^{2/3} = c_{\rm IV}^{1/3} = 0.72983$ (previously rounded separately to `0.729` vs `0.730`).
4. **Constructed and verified a smooth, zero-free-parameter composite interpolation** across the entire $(P_{\rm sc}, P_{de})$ plane:
   $$\frac{a_{\rm IT}}{L}(S, P_{\rm sc}, P_{de}) \approx S^{-1/3}\left[c_{\rm I}^4(1 + P_{de}^2)^2 + \frac{4}{\pi^2} P_{\rm sc}^2 (1 + P_{de}^2)\right]^{1/6}, \qquad c_{\rm I} = 0.62349.$$
5. **Directly checked against the 4th-order spectral eigenvalue solver (`solve_eps_IT_ode`)** in `verify.py` Block 2c across all 4 corners, all 4 boundaries, and the quadruple point $(P_{\rm sc}, P_{de}) = (1, 1)$ at $S = 10^8, 10^{10}, 10^{12}$ (with `N=68` vs `N=88` spectral convergence `1.36e-11` at $S = 10^{10}$):

| Quantity / Location | Old (`previous/`) | New Exact 4th-Order ODE | New Composite Formula | Composite Error | Piecewise Error |
|---|---|---|---|---|---|
| I/II & III/IV prefactor jump | Claimed continuous (`0.729`/`0.860`/`0.730`) | Smooth | Smooth | `+1.24%` (I/II), `+1.60%` (III/IV) | `+17.87%` jump (`-18.53%`, `-18.92%`) |
| Quadruple point `(1, 1)`, $S = 10^8$ | Claimed `<1%` (untested) | `1.0408 * S^(-1/3)` | `1.0596 * S^(-1/3)` | `+1.81%` | `-29.88%` |
| Quadruple point `(1, 1)`, $S = 10^{10}$ | Claimed `<1%` (untested) | `1.0473 * S^(-1/3)` | `1.0596 * S^(-1/3)` | `+1.17%` | `-30.31%` |
| Quadruple point `(1, 1)`, $S = 10^{12}$ | — | `1.0488 * S^(-1/3)` | `1.0596 * S^(-1/3)` | `+1.03%` | `-30.41%` |
| Max `|error|` across all 11 2D points (4 corners, 4 boundaries, 3 quadruple-pt $S$) | Not computed | Reference | `<= 1.87%` | `+1.87%` max | `-30.41%` max |

---

## Reviewer Point 2: Actual Cascade Step-Count Ranges Across All Six Benchmarks in Both Geometries

**Reviewer request:**
> Please correct the claim of switch-on in `2 to 4` steps on every coronal benchmark in both geometries: `run_cascade_summary` on the six benchmarks of Check 1 gives `2 to 3` steps for Tenerani but `3, 4, 5, 6, 5` and `5` steps for Shibata (in the order Pucci, Uzdensky, Ji, Da, Yin core, X8.2), so state the actual ranges everywhere the `2 to 4` figure appears.

**Changes made:**
1. **Replaced every occurrence of `M_kin = 2–4`** across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`) with the exact per-geometry step ranges: **`M_kin = 2–3` steps for Tenerani** and **`M_kin = 3–6` steps for Shibata** (`2–6` overall across both geometries).
2. **Expanded `verify.py` Block 3c** (which previously ran only 4 Tenerani cases and 1 Shibata case) to run `run_cascade_summary` across **all six Check-1 coronal benchmarks in both Tenerani and Shibata geometries** (12 runs total) and explicitly assert both exact step-count lists and invariance between composite and piecewise $a_{\rm IT}/L$:
   - **Tenerani (`2–3` steps):** `[2, 3, 3, 2, 2, 2]` (Pucci, Uzdensky, Ji, Da, Yin core, X8.2), $\tau_{\rm casc} = 4.31\times 10^{-7}\text{–}5.21\times 10^{-4}\text{ s}$ ($\tau_{\rm casc}/\tau_{A1} \le 1.14\times 10^{-4}$).
   - **Shibata (`3–6` steps):** `[3, 4, 5, 6, 5, 5]` (Pucci, Uzdensky, Ji, Da, Yin core, X8.2), $\tau_{\rm casc} = 1.67\times 10^{-2}\text{–}6.14\times 10^{-2}\text{ s}$ ($\tau_{\rm casc}/\tau_{A1} \le 9.36\times 10^{-3}$).
   - **Combined cascade time range:** Updated old `4.3e-7–4.3e-2 s` ($\tau_{\rm casc}/\tau_{A1} \le 9.3\times 10^{-3}$) to exact full-12-run range `4.31e-7–6.14e-2 s` ($\tau_{\rm casc}/\tau_{A1} \le 9.36\times 10^{-3}$, $\tau_{A1} = 2.90\text{–}9.17\text{ s}$).

---

## Reviewer Point 3: Citation of Del Sarto, Pucci, Tenerani & Velli (`arXiv:1511.00035`) and Revised Novelty Wording

**Reviewer request:**
> Please cite Del Sarto, Pucci, Tenerani and Velli (`arXiv:1511.00035`) and revise the novelty wording for the collisionless regimes, since their Eqs. `(17)` and `(19)` with `p = 1` already give your Regime IV and Regime III scalings, `a/L ~ (d_e/L)^(2/3)` and `(d_e rho/L^2)^(1/3)`, and they report the peak growth value of about `0.39` for the inertial case; then say which results in this part go beyond that paper.

**Changes made:**
1. **Downloaded and inspected `arXiv:1511.00035` in full** (both LaTeX source and 15-page PDF; published as D. Del Sarto, F. Pucci, A. Tenerani, & M. Velli, *J. Geophys. Res. Space Physics* 121, 1857 (2016), DOI `10.1002/2015JA021975`).
2. **Added prominent citations and explicit credit** to Del Sarto et al. (2016) across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, and `## Comparison with known results`, explicitly crediting:
   - Their Eqs. (15)–(17) ($p=1$) for the collisionless electron-inertia (Regime IV) scaling $a/L \sim (d_e/L)^{2/3}$;
   - Their Sec. IV.A and Fig. 2a for the numerical Harris-sheet inertial peak growth rate $\gamma_M^*\tau_A^* \simeq 0.39$;
   - Their Eq. (19) ($p=1$, isothermal $\rho_\tau \to \rho_s$) for the collisionless FLR/$\rho_s+d_e$ (Regime III) scaling $a/L \sim (d_e\rho_s/L^2)^{1/3}$;
   - Their Sec. V.A and Fig. 3 for the $\varepsilon_S^*/\varepsilon_d^* \ll 1$ ($P_{de} \gg 1$) inertial dominance condition and numerical $\rho_s = 0$ resistive-inertial curves.
3. **Revised novelty wording throughout** to present our collisionless Regime III/IV scalings and `0.38871` inertial peak as recovering/confirming Del Sarto et al. (2016), and explicitly delineated what goes beyond `arXiv:1511.00035`:
   - The closed-form depressed cubic uniting semi-collisional $\rho_s$ tearing (Regime II, absent from Del Sarto et al. 2016) with collisionless Regime III, yielding exact Harris-sheet prefactors $(2/\pi)^{2/3} = 0.74004$ (Regime II), $2/\pi = 0.63662$ (Regime III), and $(2/\pi)^{1/3} = 0.86025$ (Regimes II and III ideal-tearing prefactor, absent from Del Sarto et al.'s scaling-only Eq. (19)), plus the Harris-sheet Regime III peak wavenumber $k_m a \approx 0.8\,\hat{d}_e^{1/3}\hat{\rho}_s^{1/6}$ (distinct from the SD/LD intersection $k_{\rm cross} a \sim \hat{d}_e^{2/3}\hat{\rho}_s^{1/3}$ of their Eq. (18));
   - The Exact 2D-to-1D Ideal-Tearing Reduction Theorem ($S_{\rm eff} = S/(1 + P_{de}^2)$), which proves analytically why Del Sarto et al.'s $\simeq 0.39$ inertial peak obeys $c_{\rm IV} = c_{\rm I}^2 = (0.62349)^2 = 0.38874$ (and $c_{k,{\rm IV}} = c_{k,{\rm I}} c_{\rm I}^{1/2} = 1.0735$), yields the exact $\rho_s = 0$ resistive-inertial crossover $a_{\rm IT}/L = c_{\rm I}^{2/3}(1+P_{de}^2)^{1/3}S^{-1/3}$, and produces the zero-free-parameter smooth 2D composite law verified to $\le 1.87\%$ across the entire $(P_{\rm sc}, P_{de})$ plane including the quadruple point $(1, 1)$;
   - Coupling into critical-beta Dreicer ordering, thermally coupled dynamic thinning, multi-regime recursive coronal cascades (transitioning cool coronal primary sheets with $P_{de} \ll 1$ into collisionless Regimes III/IV by $n = 2\text{–}3$), and all of Pillar II (Collisional–Fermi Fokker–Planck energetics, two-term Kramers barrier, macroscale obstruction, and $b_g^{\rm crit} = 1$ inverse-cascade bifurcation).

---

## Additional Hygiene & Accuracy Improvements
- Audited and verified all 22 sources in `## Sources` locally from arXiv LaTeX e-prints, corrected two inaccurate titles from the previous submission (Stanier et al. 2019 `1906.04867`, Yin et al. 2026 `2512.13394`), added DOIs, and removed uncited padding entries.
- Updated `## Comparison with known results` to record issue `#11946` as the prior submission being revised here.
- Fixed $m_i \to m_p$ notation consistency in `## Result` Eq. (1) and `verify.py` (`C_I_ASYMP = 0.623491`, yielding $(Q_{\rm ohm}/Q_{\rm adv})_{\rm IT} = 1.2516/(\beta_e S^{1/3})$, while noting the `1.2529` value under $c_{\rm I} = 0.623$).
