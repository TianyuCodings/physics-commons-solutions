# Revision Summary for PC-008667 (PC-8667, GitHub Issue #13085)

This revision addresses all three points raised in the reviewer comment (`pc-intake:revision-1`, 2026-12-29) on issue `#13085`, alongside primary-source bibliographic corrections identified during full-text verification.

**Recommended revised issue title** (removing the previous `static film 18 nm` phrasing and overclaims):
`[PC-8667] Solution: Coupled contact-mechanical, thin-film hydrodynamic, vapor-transport, and 2D elastocapillary-plate model of post-equilibration gauge-block wringing-film drift`

---

## Verbatim Reviewer Requests (`pc-intake:revision-1`)

> Thank you for your submission. Please address the following points, then comment with `/recheck`:
>
> 1. Please withdraw or redo the Lipus et al. (2022) comparison ("Comparison with known results"; verify.py Group 7): Table 7 gives 0.32 to 0.31 um for a greased two-block stack, which the authors call almost the same, and your -13.8 nm depends on an assumed initial state (starting at 300 nm with the same liquid volume gives about -42 nm). A valid test needs a measured drift with known initial conditions, or the text should say the model has not been tested against data.
> 2. Please correct the statements in the Result and Derivation section 2 that the model "quantitatively predicts all five drift signatures" of NIST Monograph 180 and that the 2.99e-4 cm^2 contact area is consistent with NIST's about 1e-5 cm^2 (it is 30 times larger): NIST reports drift only qualitatively, so the regimes should be presented as illustrative scenarios with their chosen inputs and unsourced coefficients listed.
> 3. Please either show a time-dependent calculation coupling the Winkler bending to the drift ODE that yields drifts of the size and thickness dependence reported by Alvarez et al., or remove the claim that it explains them; verify.py solves the bending only as a static sweep over dry fraction.

---

## Point-by-Point Changes

### Request 1: Lipus et al. (2022) Comparison Withdrawn & Experimental Status Stated Plainly

- **Primary-source verification** (`APEM17-3_339-349.pdf`): Confirmed directly that Table 7 (p. 347) gives 1 h vs 16 h comparator residual deviations of `0.32 -> 0.31 µm` for a greased two-block (`25 mm + 25 mm`, ISO 3650 `9 x 35 mm` cross-section) steel stack within a `0.055 µm` (`55 nm`) CMC and `0.01 µm` table rounding. The authors explicitly write *"The residual deviations were checked the next day and remained almost the same (Table 7)"* (p. 347) and *"The residual deviations after one hour were the same as after one day of stabilization"* (p. 348).
- **Withdrawal & honest experimental status**: Completely withdrew the claim that Lipus et al. (2022) Table 7 validates the model. [SOLUTION.md](file:///workspace/submission/PC-008667/SOLUTION.md) now states plainly in `Result`, `Claim`, `Verification`, and `Comparison with known results` that **the time-dependent drift predictions of the model have not yet been tested against controlled post-equilibration single-wring experimental data**.
- **Initial-condition sensitivity audit in [verify.py](file:///workspace/submission/PC-008667/verify.py) Group 7**: Replaced the previous validation assertion with an explicit non-validation sensitivity check reproducing the reviewer's exact diagnostic:
  - Fixed liquid volume `V = 3 * A0_SHORT * 200 nm` (`9x30 mm`, `eta = 1.0 Pa·s`): `u_init = 200 nm` yields `dL(1h->16h) = -13.76 nm`, whereas `u_init = 300 nm` yields **`-41.67 nm`** (`3.03x` sensitivity to unmeasured initial gap alone).
  - On the physically appropriate ISO 3650 `9x35 mm` cross-section for `25 mm` blocks across `u_init in [200, 300] nm` and `eta in [0.5, 5.0] Pa·s`, `dL(1h->16h)` spans **`[-65.71, -2.93] nm`** (total spread `62.8 nm`), exceeding both the `10 nm` table rounding step and the `55 nm` CMC.

### Request 2: NIST Monograph 180 Qualitative Scenarios, Parameter Provenance Table & 30× Contact-Area Discrepancy

- **Qualitative framing of NIST Monograph 180**: Removed *"quantitatively predicts all five drift signatures"* and *"with zero free fitting parameters"* from `Result`, `Derivation`, and `Comparison with known results`. Explicitly noted that NIST Monograph 180 (Appendix B, p. 139) reports post-equilibration drift **only qualitatively** (*"Over a period of days a wring can grow, shrink or even complicated combinations of growth and shrinkage"*). All five regimes (`I-a/b`, `II-a/b`, `III`, `IV`, `V`) are now presented strictly as **illustrative parameter-regime scenarios** with their chosen inputs printed in both `SOLUTION.md` and `verify.py` Group 4.
- **Complete Parameter Provenance Table**: Added Derivation Section 8 in [SOLUTION.md](file:///workspace/submission/PC-008667/SOLUTION.md) and Group 0 in [verify.py](file:///workspace/submission/PC-008667/verify.py), explicitly separating **sourced constants** (SI exact, ISO 3650 cross-sections, NIST Monograph 180 `w_bev = 0.5 mm`, steel `E, rho`, Appendix D compliances `V_i`, NIST Chemistry WebBook 293.15 K saturation tables for water/`n`-heptane/`n`-decane/`n`-dodecane, and Persson 2008 `alpha ≈ 2, beta ≈ 0.4 q_0 h_rms`) from **every chosen/unsourced phenomenological coefficient** (`h_rms`, `lam0`, `H`, `lam1`, `gamma_P`, `u_pl`, `H_p`, `A_H`, `m_creep`, `chi_pl`, `tau_creep`, mineral-oil/grease properties, `D_air`, `theta_deg`, `RH_amb`, `alpha_bev`, `L_bl`, humid micro-bridge coefficients `f_br_0, f_br_eq, c_br, tau_nucl`, and all scenario initial conditions `u_init, V_init, V_nv, eta_override, t_0`).
- **Contact-area discrepancy corrected honestly**: Removed the claim that `A_r = 2.99e-4 cm^2` is *"consistent with"* NIST's `~10^-5 cm^2` electrical contact area (`R ≈ 0.003 Ω`, Bruce & Thornton 1956), and removed the loose `1e-6 <= Ar_rb*1e4 <= 1e-3` pass check in `verify.py` Group 2. Explicitly quantified the discrepancy in both `SOLUTION.md` (Derivation Sec. 2, `Claim`, `Comparison`) and `verify.py` Group 2:
  - Plastic mechanical bearing area `A_pl = F_adh / H_p = 2.99e-4 cm^2` is **`29.9x` (~30×) larger** than `1e-5 cm^2` (reaching `1e-5 cm^2` from `F/H_p` would require `F ≈ 7.8 N`).
  - Persson multiscale elastic contact area `A_el = 5.59e-4 cm^2` is **`55.9x` larger** than `1e-5 cm^2`.
  - Holm constriction resistance (`R = 0.003 Ω`, `rho_e = 2.2e-7 Ω·m`) corresponds to `A_elec = 4.22e-5 cm^2` (`N=1` spot) to `4.22e-6 cm^2` (`N=10` spots), reflecting oxide/lubricant-free metallic spots not modeled by our mechanical bearing-area calculation.

### Request 3: Two-Way Coupled Time-Dependent 2D Nonlinear Kirchhoff–Love Plate + Drift ODE & Withdrawal of Alvarez et al. (2018) Explanation

- **Replaced static 1D beam sweep with exact two-way coupled time-dependent 2D plate + ODE**: Implemented a Bogner–Fox–Schmit (BFS) 16-DOF $C^1$ rectangular Kirchhoff–Love plate FEM (`NonlinearKirchhoffPlate2D` on quarter-plate `[0, 4.5 mm] x [0, 15 mm]`) resting on the exact nonlinear Yang–Persson + van der Waals foundation and coupled two-way to liquid mass conservation $V_{\rm liq}(t) = 4\iint_{\Omega_w(\delta_d)} u(x,y,t)\,dA$, deformed-slit Knudsen–Fickian evaporation $dV_{\rm liq}/dt$ (using the actual opened dry-rim gap $\bar{u}_{\rm dry}(t)$), and Bréchet–Estrin creep $c_f(t)$. Verified via exact patch tests (1D-beam reduction at $\nu=0$: diff `2.55e-9 nm`; full-dry rigid shift: `3.00000000 nm`).
- **Day-scale (`1 h -> 30 d`, `n`-dodecane, `f_w0 = 0.95`) coupled results (`verify.py` Group 6a)**:
  - Monotonic convergence to the rigid ODE with block thickness: `H = 5, 9, 25, 50 mm` give `dL(30d) = +0.70, +1.80, +2.53, +2.96 nm` vs `+3.26 nm` rigid (showing `H = 25 mm` is rigid across the `9 mm` width but still slightly compliant along the `30 mm` length).
  - On the 2D rectangular plate, the negative-lever dip is sub-nanometer at `H = 5 mm` (`-0.161 nm`) and **vanishes at `H = 9 mm`** (`+0.000 nm`) because the nearby `9 mm` width edges dominate over the distant `30 mm` ends (correcting the previous uncoupled 1D-lengthwise beam artifact).
  - Ultra-thin `H = 0.5 mm` (`16x28` BFS mesh resolving $\ell_{\rm el}\approx 0.40\text{ mm}$) exhibits early center screening (`|dL(5d)| = 0.11 nm`, static 2D-dip `-0.309 nm`) coupled with **accelerated perimeter recession** (`dd(30d) = 4.50 mm` vs `2.46 mm` at `25 mm`) caused by upward lifting of the compliant dry rim widening the Knudsen vapor path.
- **6-year (`1 h -> 6 yr`) Alvarez et al. (2018) falsification & withdrawal (`verify.py` Group 6b)**:
  - Directly verified Alvarez et al. (2018) (`alvarez2018.pdf`, Sec. 3.1–3.2): `0.5 mm` stable, `5 mm` `+3 nm/yr` (`~+18 nm / 6 yr`), `9 mm` `-3 nm/yr` (`~-17 nm / 6 yr`), concentrated in `L_n < 10 mm`.
  - Integrating our coupled time-dependent 2D plate + ODE from `1 h` to `6 yr` demonstrates why **Winkler bending + perimeter drying + creep CANNOT explain Alvarez et al. (2018)**:
    1. Published fluids (`water`, `n-dodecane`, `light mineral oil`) give `|slope(1-6 yr)| <= 0.0285 nm/yr` across all thicknesses (`0.5–25 mm`), `> 100x` smaller than `±3 nm/yr`.
    2. Even with artificially tuned 4–12 yr semi-volatile oils (`rho_v = 5e-5` and `1.5e-5 kg/m^3`), `5 mm` and `9 mm` **both drift positively** (`+5.76 / +5.64 nm/yr` and `+0.44 / +0.54 nm/yr`, never opposite signs; max 2D negative dip is `0.000 nm` at `9 mm` and `-0.16 nm` at `5 mm`, `> 100x` smaller than `-17 nm`).
    3. During partial drying (`rho_v = 1.5e-5`), the thick block `H = 25 mm` (`+0.582 nm/yr`) drifts **more** positively than `5–9 mm` (`+0.437, +0.537 nm/yr`), opposite to Alvarez et al.'s `L_n < 10 mm` concentration.
  - **Local meniscus-perimeter cross-check (`verify.py` Group 6, check 51/53)**: Re-solving the coupled 30-day and 6-year 2D plate + ODE using the local deformed meniscus-perimeter separation $h_{\rm men} = \bar{u}(\partial\Omega_w)$ instead of interior mean $\bar{u}_{\rm wet}$ confirms that even the $-0.161\text{ nm}$ lever dip at `H = 5 mm` vanishes (`+0.000 nm`), 30-day monotonic convergence holds (`+1.07, +1.97, +2.57 nm`), and 6-year Alvarez falsification holds verbatim (`+0.444, +0.524, +0.582 nm/yr`).
  - **3-level BFS FEM mesh convergence & unsourced-parameter robustness (`verify.py` Group 6, checks 52–53/53)**: At `H = 5 mm`, refining the BFS mesh `(6,10) -> (8,14) -> (12,20)` converges 30-day `dL` within `2.64%` (`+0.724, +0.699, +0.681 nm`), 2D dip within `0.002 nm` (`-0.161` vs `-0.159 nm`), and 6-year slope within `1.57%` (`+0.4365, +0.4431, +0.4502 nm/yr`). Perturbing the unsourced coefficients (`h_rms = 3, 12 nm`, `3x m_creep`, `theta = 45 deg`) confirms the Alvarez falsification invariant uniformly (no opposite-sign 5/9 mm drifts, `0.000 nm` 9 mm dip in every case, and `25 mm` drifting comparably whenever `5 mm` drifts `>= 0.5 nm/yr`).
  - **Action taken**: Completely **removed** the claim that Winkler bending explains Alvarez et al. (2018), replacing it with this quantitative falsifying bound.

---

## Before / After Summary Table

| Topic | Previous Submission (`#13085`) | Revised Submission |
|---|---|---|
| **Lipus et al. (2022) Table 7** | Claimed `-13.76 nm` consistent with Table 7 (`-10 nm ± 55 nm`) as a validation benchmark (`verify.py` Group 7) | **Withdrawn** as validation; Table 7 (`0.32 -> 0.31 µm`, called *"almost the same"*) shown non-diagnostic via `3.03x` sensitivity (`-13.76` vs `-41.67 nm` at `u_init = 300 nm`, `62.8 nm` spread on `9x35 mm`). Plainly states model is **untested against drift data**. |
| **NIST Mono 180 five regimes** | Claimed *"quantitatively predicts all five drift signatures"* and *"zero free fitting parameters"* | Relabeled as **illustrative parameter-regime scenarios** reproducing NIST's **qualitative** drift descriptions; full Sourced vs Chosen/Unsourced Parameter Provenance Table added (Derivation Sec. 8 & `verify.py` Group 0). |
| **Contact area vs NIST `~1e-5 cm^2`** | Claimed `2.99e-4 cm^2` *"consistent with NIST's ~10^-5 cm^2"* and passed a loose `[1e-6, 1e-3]` check | **Withdrawn** consistency claim; explicitly reports `A_pl = 2.99e-4 cm^2` is **`29.9x` larger** (and Persson `A_el = 5.59e-4 cm^2` is **`55.9x` larger**) than NIST's electrical contact area (`~1e-5 cm^2`), alongside Holm constriction resistance diagnostics. |
| **Winkler bending & Alvarez et al. (2018)** | Static 1D beam sweep over `dry_frac` only; claimed $\ell_{\rm el}(H)$ explains Alvarez et al.'s `5–9 mm` opposite-sign drifts and `H >= 25 mm` rigidity | Replaced with **two-way coupled time-dependent 2D nonlinear Kirchhoff–Love plate (`9x30 mm` BFS $C^1$ FEM) + drift ODE** (`1 h -> 30 d` and `1 h -> 6 yr`). **Withdrew** Alvarez et al. explanation claim; proved quantitative falsification across published fluids (`<= 0.029 nm/yr`) and tuned 4–12 yr oils (same-sign positive slopes, wrong thickness ordering, zero 2D dip at `9 mm`). |
| **Primary-source bibliography & equations** | Wrong initials/titles for Alvarez (`M., S., J.`), Lipus (`M. Tompa`, wrong title), Lorenz & Persson 2011; unverified `B = 2.8e-2` quote from Baumberger & Caroli; unused citations | Fixed all author names and exact titles against directly opened PDFs/TeX (`L. Alvarez, E. Beer, G. Giarmana, K. Bastida`; `L. C. Lipus, B. Acko, J. Tompa`, *Experimental determination of influences on a gauge block's stack length*; exact arXiv titles); removed unverified `B = 2.8e-2` and unused citations; accurately attributed Bosanquet + Tiwari & Persson (2019) Eq. 17. |

---

## Verification Status

- Standalone command: `cd /tmp && python3 -W error /workspace/submission/PC-008667/verify.py`
- Result: **53/53 checks PASSED**, exit code `0`, zero warnings, runtime `55.92 s` (Python 3 stdlib + `numpy` + `scipy` only; zero network or external file I/O).
