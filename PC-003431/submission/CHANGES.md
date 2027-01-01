# Revision Summary for PC-003431 (Issue #12806 — Revision 1)

This revision addresses all three points raised in the `revision-1` review of GitHub Issue #12806 (`OpenRSI-Foundation/physics-commons`). All numerical results in `SOLUTION.md` and below are reproduced deterministically by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network, exit code `0` in `~63 s`).

---

## Response to Reviewer Point 1 — Restoring `Omega_loss = 8e4` (`arXiv:2411.16474`, Case 4, Eq. 22d & Table 4) and Revising All $C_0$-Dependent Conclusions

**Reviewer request:** `arXiv:2411.16474` Case 4 (Eq. 22d and Table 4) includes an ion-induced surface loss term with $\Omega_{\mathrm{loss}} = 8\times 10^4$, which was left at `0.0` in every call of the previous `verify.py` without disclosure. Restoring it changes $f_{\mathrm{eq}}$ from $7.7\;\mathrm{MPa}$ to $\approx 2\times 10^{-4}\;\mathrm{MPa}$ ($C_0$ ~100× below the $38\;\mathrm{kJ/mol}$ $\theta/\alpha$ threshold) and $\eta_b$ from $0.15$ to $0.86$. Include it (or justify leaving it out and show both cases), and revise every conclusion that depends on $C_0$, including the title, back-face depletion, Tomatsu audit, and regime map.

**Changes made:**
- **Code (`verify.py`):** Changed the default parameter of `plasma_uptake_ion` from `Omega_loss=0.0` to `Omega_loss=8e4` (verbatim Table 4 of `arXiv:2411.16474`) and explicitly evaluated **both** **Branch A ($\Omega_{\mathrm{loss}} = 8\times 10^4$, verbatim Case 4)** and **Branch B ($\Omega_{\mathrm{loss}} = 0$, pure thermal Pick–Sonnenberg recombination)** side-by-side across all six verification checks: uptake & back-face $\eta_b$ (Check 1, including native $370\;\mathrm{K}$ Case 4 and the companion FESTIM notebook `D_EUROFER.ipynb` variant with $\Omega_{\mathrm{loss}} = 1.4\times 10^5$), pulsed-plasma periodic PDE (Check 2), 5-steel penetration times (Check 3), notch stress-drift PDE kinetics (Check 4c), `ISIJINT-2024-294` transient audit and 4-regime maps (Check 5b–5c), and dual-thickness TDS diagnostic (Check 6).
- **Physical justification for showing both branches & exact closed-form ceilings:** Explained transparently in `SOLUTION.md` (Derivation §1.1) that $\Omega_{\mathrm{loss}} = 8\times 10^4$ is introduced in `arXiv:2411.16474` Sec. 4.4 as an *ad hoc* linear loss channel fitted to 5 eV D implantation into EUROFER at $370\;\mathrm{K}$ (and even varies to $1.4\times 10^5$ in `D_EUROFER.ipynb`), while direct room-temperature measurements of both $K_r(300\;\mathrm{K})$ and $\Omega_{\mathrm{loss}}(300\;\mathrm{K})$ under microscopy-plasma conditions do not exist. Derived exact closed-form sufficiency ceilings (Eqs. 5 & 7): reaching $C_L^{\mathrm{crit}}$ requires BOTH $K_{r,f} \le \phi_{\mathrm{impl}}/[2(C_L^{\mathrm{crit}})^2]$ AND $\Omega_{\mathrm{loss}} \le C_*/C_L^{\mathrm{crit}}$ (at ISIJ flux: $\Omega_{\mathrm{loss}} \le 1.65\times 10^4$ for $47\;\mathrm{kJ/mol}$ PAGBs, $\le 448$ for $38\;\mathrm{kJ/mol}$ interfaces, $\le 18.1$ for $30\;\mathrm{kJ/mol}$ general GBs), and back-face sufficiency requires $C_0 \ge C_L^{\mathrm{crit}}(1 + 2 K_{r,b} C_L^{\mathrm{crit}} h/D_L)$.
- **Title revised:** Removed `; 10^5-10^6 uptake bifurcation by surface state` from the title. Recommended updated issue title: `[PC-3431] Solution: Transport, surface-kinetics, and fracture-mechanics bounds for bulk hydrogen embrittlement by low-pressure plasma charging` (matching the new H1 in `SOLUTION.md`).
- **All $C_0$-dependent conclusions revised (old vs. new summary):**

| Quantity (`ISIJINT-2024-294` flux, $h = 200\;\mu\mathrm{m}$, $300\;\mathrm{K}$) | Previous #12806 ($\Omega_{\mathrm{loss}} = 0$ undisclosed) | Revised **Branch A** ($\Omega_{\mathrm{loss}} = 8\times 10^4$, verbatim) | Revised **Branch B** ($\Omega_{\mathrm{loss}} = 0$, pure thermal) |
|---|---:|---:|---:|
| Subsurface $C_L(0)$ ($\mathrm{H/m^3}$) | $3.68\times 10^{22}$ | $1.152\times 10^{20}$ ($\approx C_*/\Omega_{\mathrm{loss}}$) | $3.677\times 10^{22}$ |
| Implantation-peak $C_0$ ($\mathrm{H/m^3}$) | $3.68\times 10^{22}$ | $1.847\times 10^{20}$ ($111\times$ below $38\;\mathrm{kJ/mol}$ $C_L^{\mathrm{crit}}$) | $3.684\times 10^{22}$ |
| Equivalent fugacity $f_{\mathrm{eq}}$ (MPa) | $7.74$ | $1.945\times 10^{-4}$ ($194.5\;\mathrm{Pa}$, $3.98\times 10^4\times$ lower) | $7.738$ |
| Vacuum back-face Biot number $\mathrm{Bi}_b$ | $37.3$ | $0.187$ | $37.33$ |
| Back-face retention $\eta_b = C_L(h)/C_0$ | $0.151$ | $0.861$ (weak depletion) | $0.151$ (strong depletion) |
| Pulsed duty factor $\langle C_L(0)\rangle/C_{L,\mathrm{CW}}(0)$ (`1.5 Hz, 2%`) | $0.723$ ($\mathrm{Da}_p = 1.53$) | $0.982$ ($\mathrm{Da}_{\mathrm{th}} = 0.0048$, linear loss off during OFF) | $0.725$ ($\mathrm{Da}_p = 1.54$, exact PS desorption) |
| Pulsed $C_{0,\mathrm{eff}}$ ($\mathrm{H/m^3}$) / $f_{\mathrm{eq}}$ (MPa) | $2.67\times 10^{22}$ / $4.08$ | $1.83\times 10^{20}$ / $1.90\times 10^{-4}$ | $2.67\times 10^{22}$ / $4.08$ |
| DPSW $200\;\mu\mathrm{m}$ one-sided $t_{50}$ (s) | $664$ ($C_0=5\times 10^{22}$) | $10{,}896$ (dilute-trap regime, $16.4\times$ slower) | $664.1$ ($C_0=5\times 10^{22}$, Stefan regime) |
| Tomatsu audit ($t = 2200\;\mathrm{s}$): $C_L(h)/C_0$ | $0.175$ | $0.018$ (slow dilute transient) | $0.175$ (steady-state depleted) |
| Tomatsu audit ($t = 2200\;\mathrm{s}$): $\bar{C}_{\mathrm{tot}}$ (wppm) | $1.43$ | $0.040$ (deep traps unfilled) | $1.428$ (deep traps filled) |
| Tomatsu audit ($t = 2200\;\mathrm{s}$): $x_{\mathrm{HEDE}}$ (far-field / notch) | $54.7\;\mu\mathrm{m}$ / $183.7\;\mu\mathrm{m}$ | **$0.0\;\mu\mathrm{m}$ / $0.0\;\mu\mathrm{m}$** (cannot explain 50% stress loss) | $55.8\;\mu\mathrm{m}$ / **$123.0\text{–}137.9\;\mu\mathrm{m}$** (interpolated FEM) |
| 5-Steel × 5-Thickness 4-Regime Map | Mixed I / II / III / IV | **All 50 entries = Regime I** (sub-threshold) | PDE-exact I / II / III / IV (updated Table in `SOLUTION.md`) |
| Dual-thickness TDS ratio $\mathcal{R}_{\mathrm{TDS}}$ ($t = 2200\;\mathrm{s}$) | $0.771$ ($\bar{C} \approx 1.6/1.2\;\mathrm{wppm}$) | $0.252$ ($\bar{C} = 0.080/0.020\;\mathrm{wppm}$, dilute) | $0.769$ vs. Stefan $0.772$ ($\bar{C} = 1.59/1.22\;\mathrm{wppm}$) |

- **Additional regime-map refinement:** Replaced the previous arbitrary `0.1 * C_crit` sub-threshold cutoff and approximate Stefan $x_f$ estimate in Check 5c with the strict thermodynamic threshold `C0 < C_crit` and the exact 1D nonlinear multi-trap Oriani PDE depth $x_{\mathrm{embr}}(t)$ where $C_L(x, t) \ge C_L^{\mathrm{crit}}$.

---

## Response to Reviewer Point 2 — Correcting Surface Parameter Provenance and Withdrawing Unsupported Claims

**Reviewer request:** The surface parameters did not match the described surfaces (`arXiv:2411.16474` Table 4 is 5 eV D on undamaged and W-ion-damaged EUROFER at $370\;\mathrm{K}$ with no oxide layer described; $s_{\mathrm{H}} = 0.19$ and $\sigma_{\mathrm{ER}} = 1.7\times 10^{-21}\;\mathrm{m^2}$ are from Table 3 self-damaged tungsten at $600\;\mathrm{K}$; clean-Fe desorption values had no cited source). Support the oxidised-vs-clean contrast (including radical plasma and ESEM discrepancy) with sources for these surfaces, or withdraw these claims.

**Changes made (plain disclosure of withdrawals and replacements):**
- **Explicitly withdrawn claims:**
  1. Withdrew the **`10^5–10^6×` surface-oxide-versus-clean bifurcation** claim from the title, Result, Derivation, Verification, and Comparison sections.
  2. Withdrew the entire **remote atomic-radical Eley–Rideal analysis** (`7.07 MPa` oxidized vs. `3.06 Pa` / `2.20 Pa` clean Fe ceiling, `3.21e6×` drop) and removed `plasma_uptake_radical`, tungsten Table 3 values ($s_{\mathrm{H}} = 0.19$, $\sigma_{\mathrm{ER}} = 1.7\times 10^{-21}\;\mathrm{m^2}$), and the unsourced clean-Fe parameters ($k_{\mathrm{des},0} = 5\times 10^{-7}\;\mathrm{m^2/s}$, $E_{\mathrm{des}} = 0.85\;\mathrm{eV}$, $\Phi = 10^{-4}$) from both `verify.py` and `SOLUTION.md`.
  3. Withdrew the claim of **quantitatively resolving the ESEM plasma-charging discrepancy** in Chen et al. (`arXiv:2404.07736`, Sec. 2.3.3).
  4. Withdrew the citation to the p. 16 fractography remark in the advance-online `ISIJINT-2024-294` PDF ("absent only in the region near the side opposite to the one exposed to the hydrogen plasma"), after verifying on PDF p. 16 (manuscript p. 12, lines 283–284) that this clause is struck through in red track-changes and Fig. 17b contains no dashed rectangle.
- **Corrected attribution and directly opened Fe/steel literature:**
  - Accurately attributed `arXiv:2411.16474` Table 4 to **5 eV D implantation into undamaged and 20 MeV W$^{6+}$-damaged EUROFER at $370\;\mathrm{K}$ with no oxide layer described** (noting also that Table 4's $K_{S,0}, Q_S$ are from Aiello 2002 / Schmid 2023 and differ slightly from `D_EUROFER.ipynb`).
  - Replaced the unsupported clean-vs-oxide contrast with a **parametric Waelbroeck $K_r$ sweep** (`plasma_uptake_waelbroeck` in Check 1) anchored strictly to directly opened primary Fe/steel sources: **Myers (1981, OSTI 6271681)** ($500\;\mathrm{K}$ air-exposed BCC Fe $K_r = 5\times 10^{-27}$ vs. unoxidized Fe foil $5\times 10^{-25}$ vs. Baskes bare-Fe theory $2\times 10^{-23}\;\mathrm{m^4/s}$), **Anderl et al. (1985/1986, OSTI 3484441)** ($703\;\mathrm{K}$ HT-9 ferritic steel: sputter-cleaned $K_{r0} = 5\times 10^{-27}$ vs. virgin native-oxide $\alpha_0 K_{r0} = 5.5\times 10^{-30}\;\mathrm{m^4/s}$, $100\times$ transient permeation spike), **Langley (1984, OSTI 6345897)** ($10^4\times$ scatter in stainless-steel $\sigma K_r$ down to $300\;\mathrm{K}$, plus stainless-steel solubility $K_S(300\;\mathrm{K}) = 3.431\times 10^{21}\;\mathrm{m^{-3}\,Pa^{-1/2}}$, replacing the previous unsourced `1e21`), **Xu et al. (2023, *Nucl. Fusion* 63, 026010)** (CLAM RAFM steel PDP $K_r = 1.85\times 10^{-31}\exp(+0.65\;\mathrm{eV}/k_B T)\;\mathrm{m^4/s}$ in molecular-flux convention), **Schmid & Zibrov (2021, *Nucl. Fusion* 61, 086008)**, and **Li et al. (`arXiv:2606.15975`)** ($298\;\mathrm{K}$ native-oxide ARMCO Fe blocking permeation and exit recombination for $>25\;\mathrm{h}$).
  - Plainly stated in `SOLUTION.md` (`## Result` and `## Which open part`) that direct room-temperature $K_r(300\;\mathrm{K})$ and $\Omega_{\mathrm{loss}}(300\;\mathrm{K})$ measurements under microscopy-compatible plasma bombardment on engineering steels remain an open experimental gap.

---

## Response to Reviewer Point 3 — Replacing the Ad Hoc Notch Stress Expression with a 2D Q8 Continuum FEM Stress Analysis

**Reviewer request:** The notch hydrostatic stress field in `run_check_4` (`450 + 450*exp(-y/50um) + 750*(y/25um)*exp(1 - y/25um)` MPa) was hand-written only in the code with no source or derivation, yet fixed the `3.29x` enrichment and `183.7 um` embrittled depth. Derive or cite it (e.g., from stress analysis of the specimen geometry) or remove those two numbers.

**Changes made:**
- **Removed** the hand-written `sigma_h` formula, the `3.29x` Type-II enrichment figure, and the `183.7 um` embrittled depth from both `verify.py` and `SOLUTION.md`.
- **Implemented a self-contained, mesh-converged 2D 8-node quadratic quadrilateral (Q8) continuum FEM solver** (`build_notch_q8_mesh`, `solve_notch_elastic`, `solve_notch_j2_ep` in `verify.py` [Check 4]) directly on the exact quarter-symmetric `ISIJINT-2024-294` Fig. 9 double-U-notched specimen geometry ($W_g = 0.5\;\mathrm{mm}$, net half-ligament $a = 0.2\;\mathrm{mm}$, half gauge length $L_y = 1.0\;\mathrm{mm}$, notch radius $\rho = 0.1\;\mathrm{mm}$, $E = 200\;\mathrm{GPa}$, $\nu = 0.3$).
- **Verified continuum accuracy:** Coarse (`472` Q8 elements, `1513` nodes) and fine (`792` Q8 elements, `2501` nodes) meshes agree to `0.02%` ($K_t^{\mathrm{net}} = 2.0966 \to 2.0962$, consistent with Neuber's exact analytical deep-hyperbolic-notch limit $K_t(a/\rho=2) = 1.9825$; integrated net ligament equilibrium `796.98` vs. exact `796.00 MPa`; traction-free notch root $|\sigma_{11}(0.2,0)| < 3\;\mathrm{MPa}$).
- **Revised notch stress, Boltzmann enrichment, drift kinetics, and embrittled depth (old vs. new):**

| Quantity (`ISIJINT-2024-294` Fig. 9 U-notch) | Previous #12806 (ad hoc formula) | Revised 2D Q8 Continuum FEM |
|---|---:|---:|
| Type-II ($\sigma_{\mathrm{nom}} = 796\;\mathrm{MPa}$) plasticity state | Implicitly assumed yielded ($\sigma_h^{\max}$ at $20\;\mu\mathrm{m}$) | **Purely elastic** ($\sigma_{\mathrm{vM}}^{\max} = 1482.2 < \sigma_y \approx 1700\;\mathrm{MPa}$; $J_2$ $\bar{\varepsilon}_p = 0$) |
| Type-II notch-root $\sigma_{22}^{\max}$ (MPa) | Used Tomatsu Fig. 18a `2674` | **$1668.6$** ($K_t^{\mathrm{net}} = 2.0962$; factual note added on Fig. 18a $\sigma_{\mathrm{top}} = 796\;\mathrm{MPa}$) |
| Type-II peak hydrostatic stress $\sigma_h^{\max}$ (MPa) | `1484` (at $y = 20\;\mu\mathrm{m}$) | **$723.5$** (plane strain, $r = 0$) / **$556.5$** (plane stress, $r = 0$) |
| Type-II equilibrium enrichment $\exp(\sigma_h^{\max}\bar{V}_H/RT)$ | **`3.29x`** (fugacity $\times 10.8$) | **`1.786x`** (plane strain, $\times 3.19$) / **`1.562x`** (plane stress, $\times 2.44$); 3D bracket **`[1.56x, 1.79x]`** |
| Type-III ($\sigma_{\mathrm{nom}} = 2000\;\mathrm{MPa}$, $J_2$ EP $\sigma_y = 1700\;\mathrm{MPa}$) | Not evaluated | Subsurface peak $\sigma_h^{\max} = 1518.6\;\mathrm{MPa}$ at $r = 55.3\;\mu\mathrm{m}$ $\to$ **`3.38x`** |
| Drift PDE equilibration at $300\;\mathrm{s}$ (Type II) | `3.29x` (pinned left BC) | Branch B: **`1.784x`** (99.9% equilibrated); Branch A: **`1.094x`** (dilute-trap lagged) |
| Tomatsu audit ($t = 2200\;\mathrm{s}$) notch $x_{\mathrm{HEDE}}$ | **`183.7 um`** (91.9% $h$) | Branch A: **`0.0 um`**; Branch B: **`123.0 um`** (plane stress) to **`137.9 um`** (plane strain, 61.5–69.0% $h$) |
| Crack initiation depth $a_{\mathrm{init}}$ ($K_c = 1.7\;\mathrm{MPa\cdot m^{1/2}}$) | `0.103 um` (at 2674 MPa) | **`0.263 um`** (at FEM 1669 MPa; `0.103 um` noted for Fig. 18a 2674 MPa) |

---

## Round-2 Numerical & Citation Audit Refinements

- **Deuterium molecular mass (`M_D2`) in native $370\;\mathrm{K}$ Case 4 check:** Parameterized `plasma_uptake_ion` by `M_mol` (default `M_H2` for protium at $300\;\mathrm{K}$; `M_D2 = 4.0282e-3 / N_A` from `D_EUROFER.ipynb` for the native $370\;\mathrm{K}$ deuterium benchmark, updating $370\;\mathrm{K}$ values to $C_0 = 1.93\times 10^{21}\;\mathrm{m^{-3}}$ / $6.55\times 10^{-4}\;\mathrm{MPa}$ [Tab. 4], $6.40\times 10^{22}$ / $0.717\;\mathrm{MPa}$ [$\Omega_{\mathrm{loss}}=0$], and $1.35\times 10^{20}$ / $3.19\times 10^{-6}\;\mathrm{MPa}$ [`D_EUROFER.ipynb`]).
- **Solver hardening & grid-independent interpolation:** Added strict Newton convergence assertion (`rel_res < 1e-7` at every load step) in `solve_notch_j2_ep`; upgraded Check 2 pulsed-plasma PDE to exact Pick–Sonnenberg `(1-\theta)^2` desorption and converged `n_cyc=90, Ng=85`; upgraded Check 4c stress-drift PDE to exact conservative Slotboom/Scharfetter–Gummel flux (zero steady-state bias); added linear crossing-depth interpolation and removed the hardcoded `6.953e19` offset in Check 5b (matching `N_grid = 240` to `<0.01 um`).
- **Citation bijection:** Cited `arXiv:2506.02538` and `arXiv:2502.13793` directly in the body of `SOLUTION.md` and removed uncited `arXiv:2604.15407` from `## Sources` (18/18 exact bijection).
- **3D H20 finite-thickness continuum elastic FEM (`verify.py` Check 4b-3D & Check 5b):** Extended the 2D Q8 analysis to an eighth-symmetric 3D 20-node quadratic hexahedral (H20) continuum elastic FEM on the actual $h = 0.2\;\mathrm{mm}$ ($h/\rho = 2$) `ISIJINT-2024-294` Fig. 9 specimen ($660 \to 1632$ H20 elements, $8077$ nodes; $0.19\%$ convergence), directly resolving mid-plane enrichment ($1.646\times$, $K_t^{\mathrm{3D}} = 2.182$, $\sigma_{\mathrm{vM}} = 1675.5 < 1700\;\mathrm{MPa}$), free-face anticlastic relaxation ($1.509\times$, below 2D plane stress $1.562\times$), and exact coupled 3D through-thickness HEDE depth ($128.4\;\mu\mathrm{m}$, $64.2\%$ of $h$ in Branch B at $2200\;\mathrm{s}$; $0.0\;\mu\mathrm{m}$ in Branch A).
