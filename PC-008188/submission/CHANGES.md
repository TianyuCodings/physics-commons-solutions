# Revision Summary for PC-008188 / PC-8188 (GitHub Issue #13078)

Every reviewer point from issue `#13078` has been addressed directly and verified against `/workspace/submission/PC-008188/verify.py` (run from `/tmp` with `PYTHONPATH="" python3 -u -W error` under Python 3.12.16, `numpy 2.2.6`, and `scipy 1.15.3`; exit code `0`, zero warnings, `89.90 s`).

---

## Point-by-Point Response to Reviewers' Requests

### Reviewer Request 1
> 1. Please fix the inputs of Sections 2–3 (saddle frequency ν‡, f_iso, L_H and the 1D barrier width) from electronic-structure calculations on Dance's structures, for example a Hessian, IRC or heavy-atom-frozen scan on the small transition-state models of Dance's Supporting Table S2, or else present κ only as a sensitivity study and state the conclusions as conditional on the assumed values rather than as tunneling factors of these pathways.

**What we audited and what could not be computed:**
- We downloaded and audited Dance's full Supporting Information (`CBIC-27-e70429-s001.pdf` and `CBIC-27-e70429-s002.pdf` from PMC Cloud Open Data `PMC13398036.1/`). Section 5 of `s001.pdf` confirms Dance located TSs via small-displacement straddling minimizations without computing Hessian matrices or imaginary frequencies, and neither SI file reports DFT Hessians, IRCs, or frozen-heavy-atom scans. Table S2 (`s001.pdf`, pp. 11–13) provides 45-atom (P1) and 47-atom (P2) truncated TS geometries matching the `35(3/2)` TS cores of `s002.pdf`.
- **Electronic-structure limitation disclosed plainly:** The computational environment contains only Python stdlib + `numpy` + `scipy` (+ `numba`), with no electronic-structure / DFT software (ORCA, PySCF, Psi4, xTB, NWChem, etc.) installed. Therefore, ab initio DFT Hessians, IRCs, or frozen-heavy-atom scans on Dance's Table S2 models **cannot be performed here** and remain open electronic-structure tasks.

**How claims and framing were narrowed throughout `SOLUTION.md` and `verify.py`:**
- **Retitled** `SOLUTION.md` to *"Mass-Weighted Kinematics and Conditional Multidimensional Tunneling Sensitivity Study for N$_2$ Capture and N–N Cleavage in Mo-Nitrogenase (PC-008188 / PC-8188)"*.
- **Clean separation of unconditional vs. conditional results:**
  - *Section 1* (Eckart/Kabsch mass-weighted arc lengths, elemental inertia decompositions on the uniform 24-atom P1 / 25-atom P2 / 23-atom Control catalytic cores—removing stray spectator Fe2-bound `2N2x` atoms `N421`/`N423` from P1 so all three P1 states are uniform and `P1 35(3/2)` matches Table S2 Model 1 to `< 7.1e-6 A`—untransferred `S2BH` at the P1 TS, $\theta_{\rm H} > 95^\circ$ passenger deflection and `Fe6` recoil in P2, contrast with the Control step, and the `s002.pdf` p. 299 duplicate erratum) is retained as an **unconditional geometric result** computed directly from Dance's published DFT Cartesian coordinates.
  - *Sections 2–4* are explicitly reframed throughout `# Title`, `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results` as a **conditional parametric sensitivity study** over assumed 1D barrier widths, 2D saddle curvatures ($\nu_{\rm 2D}^\ddagger \in \{1400, 1800\}\text{ cm}^{-1}$), heavy-atom gating fractions ($f_{\rm iso} \in [0, 0.80]$, EVB $f_{\rm gate} \in [0.40, 0.85]$), and H-jump widths ($L_{\rm H} \in \{0.15, 0.20\}\text{ amu}^{1/2}\text{\AA}$). Nowhere are model $\kappa$ values claimed to be ab initio DFT tunneling factors of Dance's pathways.
  - All conclusions regarding the kinetic discrepancy with measured $\text{NH}_3$ production ($k_{\rm cat} \approx 1.0\text{ s}^{-1}$) are explicitly stated as **conditional** on either the explored coupled parameter space ($f_{\rm iso} \ge 0.30$) or the experimental absence of a $\sim 10^3\text{–}10^4$ tunneling KIE.

---

### Reviewer Request 2
> 2. Please reconcile Result items 2–3 with your Section 3 output, where f_iso = 0.30 gives κ above the quoted 5–80 and 11–203 (143 and 330–408 at 1800 cm^-1; about 1.8e3 and 6e4 at L_H = 0.15); either derive the lower limit f_iso ≥ 0.45 or quote the wider range, and say that the gating ceiling is not PES-independent in numerical terms until E_gate is computed.

**Reconciliation of Result items 2–3 with Sections 3B, 3C, 3D, 3E, and 4:**
- **Withdrew the underived $f_{\rm iso} \ge 0.45$ cutoff:** Gas-phase Morse N–N stretching ($6.55\text{ kcal mol}^{-1} = 25.2\%$ of $V^\ddagger$ in P1; $18.52\text{ kcal mol}^{-1} = 57.9\%$ in P2) is explicitly relabeled in Section 4B as a heuristic order-of-magnitude benchmark, *not* an ab initio derivation of $f_{\rm iso} \ge 0.45$.
- **Quoted the complete, fully reconciled sensitivity ranges in Result item 2** (with an explicit regime table covering every row of Sections 3B, 3C, 3D, and 3E, including `f_iso = 0.30`, `L_H = 0.15`, `EVB f_gate = 0.40`, and `f_iso = 0.00`):

| Sensitivity Regime ($T = 298.15\text{ K}$) | Previous Headline Quote | Revised Reconciled Result (`verify.py` Section 3) |
|---|---|---|
| Fixed $\nu_{\rm 2D}^\ddagger = 1400\text{ cm}^{-1}$, $f_{\rm iso} \in [0.30, 0.80]$ | Omitted $f_{\rm iso}=0.30$ | P1: $6.76\text{–}14.09$; P2: $11.92\text{–}19.01$ |
| Fixed $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} \in [0.50, 0.80]$ | P1: $5\text{–}80$; P2: $11\text{–}203$ | P1: $17.76\text{–}67.26$ (RPI $14.61\text{–}56.43$); P2: $62.72\text{–}211.33$ (RPI $46.46\text{–}166.23$) |
| Fixed $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} = 0.30$ | Omitted from Result item 2 ($143$, $330\text{–}408$ in Sec 3B) | P1: **$148.13$** (RPI $129.05$); P2: **$342.89\text{–}440.55$** (RPI $286.96\text{–}369.57$) |
| Fixed $L_{\rm H} = 0.20\text{ amu}^{1/2}\text{\AA}$, $f_{\rm iso} \in [0.30, 0.80]$ | Omitted from Result item 2 | P1: $2.46\text{–}55.6$; P2: $5.13\text{–}462$ |
| Fixed sharp $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, $f_{\rm iso} = 0.30$ | Omitted from Result item 2 ($\sim 1.8\times 10^3$, $6\times 10^4$ in Sec 3C) | P1: **$1.89\times 10^3$** ($\nu_{\rm 2D}^\ddagger = 2191\text{ cm}^{-1}$, KIE $59.2$); P2: **$6.26\times 10^4$** ($\nu_{\rm 2D}^\ddagger = 2437\text{ cm}^{-1}$, KIE $315.5$) |
| Independent EVB (`CalibratedEVB2D`), $f_{\rm gate} \in [0.40, 0.85]$ | Cited only $f_{\rm gate}=0.55$ in Result item 2 | P1: $3.36\text{–}369.74$; P2: $4.67\text{–}2499.01$ |
| Zero-gating limit ($f_{\rm iso} = 0.00$) | Not listed in Result item 2 | P1: $905$ ($1800\text{ cm}^{-1}$) to $3.39\times 10^7$ ($L_{\rm H}=0.15$); P2: $3122\text{–}4088$ ($1800\text{ cm}^{-1}$) to $1.42\times 10^{11}$ ($L_{\rm H}=0.15$) |

- **Reconciled Result item 3 (Turnover Discrepancy):** Now explicitly reports $k_{\rm quant}$ across **all** representative coupled corners in Section 4C:
  - $f_{\rm iso}=0.55, 1800\text{ cm}^{-1}$: gap $4.53\text{–}6.61$ decades (P1), $8.51\text{–}9.88$ decades (P2);
  - $f_{\rm iso}=0.30, 1800\text{ cm}^{-1}$: gap $4.09\text{–}6.14$ decades (P1), $8.13\text{–}9.48$ decades (P2);
  - EVB $f_{\rm gate}=0.40$: gap $3.70$ decades (P1), $8.73$ decades (P2);
  - Sharpest coupled corner ($f_{\rm iso}=0.30, L_{\rm H}=0.15$): $k_{\rm quant} = 1.03\times 10^{-3}\text{ s}^{-1}$ (gap $2.99$ decades, P1 `47(1/2)`) and $1.36\times 10^{-6}\text{ s}^{-1}$ (gap $5.87$ decades, P2 `35(3/2)`).
  - Also explicitly reports the zero-gating extreme ($f_{\rm iso}=0, L_{\rm H}=0.15$) where $k_{\rm quant}$ *does* exceed $1\text{ s}^{-1}$ ($18.4$ and $3.08\text{ s}^{-1}$), immediately paired with its forced $\text{KIE} = 2387$ and $11064$ (and the general pure-H KIE falsification bound $\text{KIE}_{\rm tun} = 1.98\times 10^3\text{–}1.98\times 10^4$).
- **Explicitly stated that the gating ceiling is NOT PES-independent in numerical terms until $E_{\rm gate}^{\rm iso}$ is computed:** Renamed the theorem/proposition throughout `SOLUTION.md` and `verify.py` Section 4A, explicitly tabulated $\kappa_{\rm ceil}(E_{\rm gate}^{\rm iso}) = \exp(\beta(V^\ddagger - E_{\rm gate}^{\rm iso}))$ across $f_{\rm iso} \in [0, 0.80]$, and derived the exact threshold $E_{\rm gate}^{\rm iso} > 17.45\text{ kcal mol}^{-1}$ ($f_{\rm iso} > 0.671$ P1 `47(1/2)`, $> 0.602$ P1 `47(3/2)`, $> 0.545$ P2 `35(3/2)`, $> 0.513$ P2 `35(1/2)`) required for the singular $m_{\rm H}\to 0$ gating ceiling alone to preclude $1.0\text{ s}^{-1}$.

---

### Reviewer Request 3
> 3. Please correct the statement that ZCT ≤ LCT ≤ 2D instanton holds everywhere (your Section 3B output has LCT 414.52 above 408.20 for P2 35(1/2), f_iso = 0.30) and make verify.py robust: with numpy 2.2.6 and scipy 1.15.3 it stops on that assertion.

**Root-cause diagnosis of the previous bug (`414.52 > 408.20`) and assertion crash:**
- In the previous `verify.py`, `W_2d_exact` optimized unconstrained 2D spline knots `(Z[0], ..., Z[M-1])` with a stiff endpoint penalty (`pen_w = 1e4`) and uniform-spacing regularizer (`reg_w = 5e-3`) seeded from a coarse `75x75` Dijkstra grid. On `P2 35(1/2), f_iso = 0.30` at the dominant tunneling energies ($E = 20.46\text{–}27.20\text{ kcal mol}^{-1}$), endpoints drifted into the classically allowed region ($V < E$), where the smoothed action gradient vanished and L-BFGS-B stalled above the true geodesic (`W_2d = 9.8646 > W_lct = 9.8375` at $E = 20.46$). That defect produced `LCT = 414.52 > 2Dinst = 408.20` (`kl/k2 = 1.0155`, perilously close to the fragile `assert kl <= k2 * 1.02` check that trips on slightly different SciPy 1.15.3 / BLAS L-BFGS-B trajectories), and also made the coarse 14-point linear-interpolation `S_leg = 54.266` overshoot the exact canonical RPI action `S_RPI = 54.140`.

**Algorithmic fix in `/workspace/submission/PC-008188/verify.py`:**
1. Exploited the exact quadratic structure of `GatedEckart2D` in $\sigma(q)$ to compute **exact closed-form turning points** $q_{\rm in}(Q_1)$, $q_{\rm out}(Q_2)$ and exact analytic implicit derivatives $dq/dQ$.
2. Replaced the penalized Dijkstra-spline optimizer with a **gauge-fixed, $1/m$-preconditioned monotonic-$q$ spectral turning-point geodesic solver** ($q(t)$ linear between closed-form turning points; $Q(t)$ expanded in $K = 6$ preconditioned sine modes $y_m/m$ with 64-point Gauss–Legendre quadrature and analytic gradients), initialized directly at the LCT straight-line optimum.
3. Upgraded `W_zct_exact` to cubic-spline turning-point root finding + 64-point Gauss–Legendre quadrature, upgraded thermal Kemble integration from 14-point linear interpolation to 23-point monotone PCHIP interpolation, and verified $K = 6$ vs $K = 10$ spectral convergence (strict variational nesting $W_{K=10} \le W_{K=6}$ and relative difference $7.58\times 10^{-6}$) and $N = 48$ vs $N = 96$ RPI bead convergence (Richardson-extrapolated $S_{\rm Rich} = 54.1432$ vs $S_{\rm leg} = 54.1432$).
4. **Resulting numerical behavior on `P2 35(1/2), f_iso = 0.30`:** `ZCT = 331.87`, `LCT = 437.89`, `2Dinst (micro) = 440.55`, `RPI = 369.57`, `S_RPI = 54.140` vs `S_leg = 54.143`. Across all 15 Section 3B cases, $W_{\rm 2D}(E) \le \min(W_{\rm ZCT}(E), W_{\rm LCT}(E))$ holds to $< 10^{-6}$, `S_RPI` matches `S_leg` to $0.002\text{–}0.012\%$, Section `3F` adds both a triple-isotope H/D/T Swain–Schaad exponent diagnostic and a physiological Arrhenius KIE($T$) diagnostic ($278.15\text{–}318.15\text{ K}$) showing $\mathrm{SSE}_{\rm tun}(\mathrm{H/T}:\mathrm{D/T})$ ($5.54 \to 3.44$ P1; $6.18 \to 3.63$ P2 vs. semiclassical $3.26$) and $\Delta E_a^{\rm tun}(\mathrm{D}-\mathrm{H})$ ($9.61 \to 1.47$ P1; $12.83 \to 3.04\text{ kcal mol}^{-1}$ P2) decrease strictly monotonically with heavy-atom gating, and total runtime dropped from `278.68 s` (previous script on this machine) to **`89.90 s`** with exit code `0` and zero warnings (`-W error`) on Python 3.12.16 / `numpy 2.2.6` / `scipy 1.15.3`.

**Theoretical correction in `SOLUTION.md` and `verify.py`:**
- **Withdrew the false universal claim** that $\text{ZCT} \le \text{LCT} \le \text{2D instanton}$ holds everywhere, and replaced it with the exact mathematical statements:
  1. For microcanonical Maupertuis–Jacobi actions, $W_{\rm 2D}(E) \le \min(W_{\rm ZCT}(E), W_{\rm LCT}(E))$ holds strictly at every $E < V_1$, hence $\max(\kappa_{\rm ZCT}, \kappa_{\rm LCT}) \le \kappa_{\rm 2D,micro}$ under the same 1D Kemble transmission formula (asserted rigorously in `verify.py`).
  2. $\kappa_{\rm ZCT} \le \kappa_{\rm LCT}$ is **not** a universal inequality (neither path family contains the other; it holds on our convexly coupled 2D surfaces due to corner-cutting, not as a theorem).
  3. **Neither direction of $\kappa_{\rm LCT} \lessgtr \kappa_{\rm RPI}$ holds universally:** Although $S_E^{\rm RPI}/\hbar$ minimizes $\beta E + 2W(E)/\hbar$, canonical 2D RPI includes both the 2D transverse fluctuation determinant and a steepest-descent thermal prefactor. On all 12 coupled ($f_{\rm iso} > 0$) rows of Section 3B at $T = 298.15\text{ K}$, transverse curvature stiffening along the instanton reduces $\kappa_{\rm RPI}$ by $13\text{–}26\%$ below $\kappa_{\rm 2D,micro}$, giving $\kappa_{\rm RPI} < \kappa_{\rm LCT}$ (and $\kappa_{\rm RPI} < \kappa_{\rm ZCT}$ at higher gating $f_{\rm iso} \ge 0.50\text{–}0.80$). Conversely, on the exact same coupled PES (`P2 35(1/2), f_iso = 0.30, 1800 cm^-1`), `verify.py` Section 3A verifies that $\kappa_{\rm RPI} > \kappa_{\rm LCT}$ occurs both in deep tunneling ($T = 90\text{ K}$, ratio $1.303$) and approaching crossover ($T = 380\text{ K}$, ratio $1.390$).
