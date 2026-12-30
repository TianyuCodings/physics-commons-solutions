## Result

We present a **semi-empirical** two-branch, multi-species, divertor-coupled extension of the resistive/inertial drift-wave (RDW/IDW) L–H transition framework of De Lucca et al. (2026, PRL **137**, 205101), evaluated across the 689-point, three-device ITPA TC-26 metal-wall database (ASDEX Upgrade, Alcator C-Mod, and JET-ILW; Delabie et al. 2026, NF **66**, 036016) covering both density branches and five hydrogenic compositions (H, D, T, H–T, D–T).

To separate first-principles fluid structure from phenomenological modeling, the model distinguishes explicitly between its **derived/structural components** and its **empirical transport and divertor closures**:

- **Derived / structural components** (extending De Lucca et al. 2026):
  1. *Multi-species effective masses from cold-ion fluid equations*: the arithmetic polarization/Alfvén mass $M_\perp = \sum_s f_s M_s = A_{\rm eff}$ enters the linear electromagnetic drift-wave parameters $(\beta_\nu, \beta_\mu)$ and ion sound gyroradius $\rho_{s,\perp}$, whereas the harmonic mass $M_{\rm harm} = (\sum_s f_s / M_s)^{-1} \le M_\perp$ governs the effective parallel ion acoustic speed $c_{s,\parallel} = \sqrt{T_e/(m_h M_{\rm harm})}$ (and collisional $e$–$i$ energy exchange rate $\nu_E^{ei} \propto M_{\rm harm}^{-1}$).
  2. *Non-asymptotic quadrature transition root*: combining resistive ($1/\beta_\nu$) and inertial ($-i\omega/\beta_\mu$) parallel Ohm's-law impedances in quadrature yields a unique critical edge electron temperature $T_e^*$ solving $(T_{e,\nu}^*/T_e^*)^5 + (T_{e,\mu}^*/T_e^*)^2 = 1$, with fixed literature thresholds $\beta_\nu^* = 0.07$ and $\beta_\mu^* = 0.06$ from De Lucca et al. (2026).
  3. *Two-point two-leg SOL power balance*: series Spitzer–Härm conduction and acoustic sheath heat flux ($Q_\parallel^{-1} = Q_{\parallel,\rm cond}^{-1} + Q_{\parallel,\rm sh}^{-1}$, using the two-point SOL geometry and $f_{\rm sep} = 1/3$ of Eich & Manz 2021, Sec. 4.1) matched to perpendicular power crossing the separatrix gives a depressed cubic with a unique positive gradient width $\Delta > 0$ and $P_{\rm LH} = A_{\rm SOL} Q_\parallel \Delta$.
- **Empirical / phenomenological closures** (chosen on the 689-point TC-26 dataset, **not** derived from first-principles turbulence saturation):
  4. *Empirical collisional diffusivity closure*: $\chi_{\rm coll} = c_{\rm coll}\, w_{\rm coll}\, \frac{T_e^*}{e B_t}\, q_{95}^{-\alpha_q}\, M_{\rm harm}^{-\beta_h}$, together with impedance weighting $w_{\rm coll} = [1 + (\beta_\nu(T_e^*)/\beta_\mu(T_e^*))^2]^{-1}$ and a collisionless gyro-Bohm low-density channel $D_{\rm gB} = c_{\rm gB}(1 - w_{\rm coll})\rho_{s,\perp}^2 c_{s,\parallel}$. A free-exponent fit on all 689 points (**`M_5p`**, $k=5$) yields $\alpha_q = 2.097$ (95% CI $[1.735, 2.454]$) and $\beta_h = 0.896$ (95% CI $[0.679, 1.075]$), with virtually identical error to fixing $(\alpha_q, \beta_h) = (2, 1)$ (**`M_3p(q^-2)`**, $k=3$ scalars) or the previous $(1 + 2 q_{95}^2)^{-1} M_{\rm harm}^{-1}$ form (**`M_3p(1+2q^2)`**, $k=3$ scalars) because $2 q_{95}^2 \in [15.1, 107.8] \gg 1$ across TC-26. Neither factor is derived from first principles—in particular, the previous attribution of $(1 + 2 q_{95}^2)^{-1}$ to Eich & Manz (2021) and Pfirsch–Schlüter zonal-flow inertia is retracted (greater zonal-flow inertia would ordinarily weaken zonal flows and *raise* transport).
  5. *Fitted divertor parallel-length class factor $\mathcal{R}_{\parallel,\rm div}$*: inserted into $L_\parallel = \pi q_{95} R\,\mathcal{R}_{\parallel,\rm div}$ and $L_{\rm mode} = q_{95} R\,\mathcal{R}_{\parallel,\rm div}$ while leaving $\beta_\mu$ and $Q_{\parallel,\rm sh}$ invariant, with $\mathcal{R}_{\parallel,\rm vtc} \approx 1.99$–$2.01$ fitted for JET VT/CORNER and $\mathcal{R}_{\parallel,\rm div} = 1$ approximated for other configurations (or $\mathcal{R}_{\parallel,\rm v5l} = 0.520$ added in 3-class `M_4p`). This single fitted class constant links four observed signatures qualitatively and semi-quantitatively: elevated high-$n$ $P_\nu \propto \mathcal{R}_{\parallel,\rm div}^{+3/5}$, elevated transition $T_{e,\nu}^* \propto \mathcal{R}_{\parallel,\rm div}^{+2/5}$ ($1.26\times$ in JET D VT/CORNER vs HT), lower $n_{e,\min} \propto \mathcal{R}_{\parallel,\rm div}^{-1/3}$, and vanishing divertor enhancement in the sheath-limited low-$n$ branch ($P_{\rm lo} \propto \mathcal{R}_{\parallel,\rm div}^{0}$).

**Quantitative performance summary** (all numbers reproduced by `verify.py` in `~9 s` with zero external dependencies):

- **Full two-branch TC-26 database ($N=689$, AUG + C-Mod + JET-ILW; apples-to-apples vs two-branch models only):**
  - Free-exponent **`M_5p`** ($k=5$): **`ALL log-RMSE = 0.2118`** (`rel-RMSE = 0.2206`, $R^2 = 0.903$, `LOW207 log-RMSE = 0.2647`).
  - Fixed-exponent **`M_3p(q^-2)`** ($k=3$ scalars): **`ALL log-RMSE = 0.2119`** (`M_3p(1+2q^2)`: `0.2120`; `M_4p(q^-2)` with V5L class: `0.2078`).
  - Without the empirical $q_{95}$ and $M_{\rm harm}$ diffusivity factors (**`M_noemp`**, $k=3$): `ALL log-RMSE = 0.2375` (`LOW207 = 0.2733`), already improving over a 2-constant refit of De Lucca et al. (2026) two-branch (`Pd + PI`: `0.2951`, `LOW207 = 0.2836`) and a 9-parameter empirical two-branch power-law sum (`Emp2br(Bp+Bt)`: `0.2424`, `LOW207 = 0.3306`).
  - Relative to De Lucca et al. (2026) two-branch (`0.2951`), `M_5p` / `M_3p(q^-2)` reduces full-database log-RMSE by **28.2%** (`0.2951` $\to$ `0.2118`–`0.2119`). High-density-only scalings (`TC-26(Bt)`, `TC-26(Bpol)`, `ITPA 2008`, `De Lucca Eq. Pd`) are **not** compared on the full two-branch database.
- **High-density branch only (`SEL482`, $N=482$; and Delabie's `SEL481`, $N=481$ — apples-to-apples vs high-$n$ scalings):**
  - On `SEL482`, `M_5p` (`log-RMSE = 0.1845`, `rel-RMSE = 0.1813`) and `M_3p(q^-2)` (`0.1847` / `0.1822`) outperform Delabie et al.'s `TC-26(Bt)` (`0.2073` / `0.2407`) on both metrics and achieve slightly lower `rel-RMSE` than `TC-26(Bpol)` (`0.1873`), **but have higher (worse) `log-RMSE` than `TC-26(Bpol)` (`0.1722`)** (similarly on `SEL481`: `M_5p` `0.1837`/`0.1800` vs `TC-26(Bpol)` `0.1713`/`0.1860`; even fitting `M_3p(q^-2)` on `SEL482` alone gives `log-RMSE = 0.1769`).
  - On core-radiation-subtracted $P_{\rm sep} = P_{\rm Lth} - P_{\rm rad,core}$ ($N=620$ total, $450$ high-$n$, $170$ low-$n$), `M_5p` / `M_3p(q^-2)` reach `ALL620 log-RMSE = 0.2376` / `0.2377` (vs `0.3345` for De Lucca 2-branch) and `SEL450 log-RMSE = 0.2116` / `0.2114`, `rel-RMSE = 0.2115` / `0.2112` (vs `0.2389` / `0.2773` for Delabie Eq. 6 `TC-26(Bt, Psep)` evaluated on `SEL450`, and `0.2005` / `0.2199` for a `TC-26(Bpol, Psep)` refit on `SEL450`).
- **Minimum-density benchmarks on the same 3 devices (Delabie Table 1, 16 pts; Solano Table 4, 8 JET pts; Table 1 not directly fitted):**
  - On Delabie Table 1, `M_5p` (`M_3p(q^-2)`) gives **`n_min log-RMSE = 0.129`** (`0.130`), reducing `n_min` error by **35%** relative to De Lucca et al. (2026) (`0.199`, fitted $K_n$) and Ryter (`0.199`), **but its `P_min log-RMSE` (`0.274` / `0.273`) is worse than De Lucca's published formula (`0.244`)** (improving to `0.250` only with the 4th parameter `R_v5l` in `M_4p`). Because Table 1 summarizes transitions from the same 3 devices represented in TC-26, it is not an external-device test.
- **Conditional parameter-transfer diagnostics (NOT strictly out-of-sample model-selection validation):**
  - Because the closure functional forms were selected using the same 689 TC-26 points, all cross-validation splits below test **parameter transfer within a post-selected model family**, not strict out-of-sample model-selection generalization, and nominal BIC does not penalize functional-form search.
  - *Leave-One-Device-Out (LODO) CV (both branches)*: fixed-exponent `M_3p(q^-2)` gives mean `log-RMSE = 0.2379` (AUG `0.1968`, C-Mod `0.2959` with bias `+0.12`, JET HT `0.2210`); nested-fold free-exponent refits give `0.2537` (`M_qfree`, refitting $\alpha_q$ per fold) and `0.2710` (`M_5p`, refitting both $\alpha_q$ and $\beta_h$ per fold—degraded on held-out JET because AUG+C-Mod lacks T/D–T/H–T data and has only 26 near-minimum AUG H points), compared with `0.2747` for `M_noemp`, `0.3039` for De Lucca 2-branch, and `0.3710` for `Emp2br(Bp+Bt)`.
  - *Pure-D calibration $\to$ unseen H–T mixtures (6 points from 3 JET pulses `100094/95/102`, fractions inferred from `PGASA`)*: with fixed $q_{95}^{-2}$, $M_{\rm harm}^{-1}$ gives `log-RMSE = 0.0579` (bias `+0.016`) vs `0.1543` (bias `+0.137`) for single-species $M_\perp^{-1}$ (with $\alpha_q$ also fitted on pure D only: `0.0657` vs `0.1692`). On the full 689-point DB, however, $M_{\rm harm}^{-1}$ and $M_\perp^{-1}$ differ by only `0.0002` (`0.2120` vs `0.2122`), and a joint free-exponent fit (`M_6p`: $\beta_h = +0.905$, $\beta_p = -0.009$) has wide 95% bootstrap CIs ($\beta_h \in [-0.251, +1.829]$, $\beta_p \in [-0.938, +1.178]$, $P(\beta_h > \beta_p) = 82.5\%$).
  - *Zero-leakage held-out JET low-$n$ VT/CORNER ($N=16$, trained on the other 673 points)*: `log-RMSE = 0.3138` (bias `-0.215`), avoiding the large overprediction of applying a high-$n$ multiplier $D=1.67$ to the low-$n$ branch (`log-RMSE = 0.7779`, bias `-0.737`).
- **Scope limitation**: empirical evaluation is restricted strictly to the **3 devices** of TC-26 (AUG, C-Mod, JET-ILW). WEST is **not** counted as validation (Delabie et al. 2026 Sec. 7 quotes only a single approximate operating point without equilibrium $R$ or $q_{95}$); ITER and SPARC figures are reported solely as unvalidated extrapolations.

## Claim

**`partial result`**

We classify this contribution as a **`partial result`** because it establishes a compact, reproducible semi-empirical two-branch extension of De Lucca et al. (2026) that substantially improves full-database two-branch fit (`0.212` vs `0.295` De Lucca 2-branch and `0.242` 9-parameter empirical two-branch power law), cross-device parameter transfer (`0.238`–`0.271` vs `0.304` and `0.371`), and $n_{e,\min}$ scaling (`0.129`–`0.130` vs `0.199`) across AUG, C-Mod, and JET-ILW while qualitatively linking four divertor signatures and capturing the 6 JET H–T points via $(M_\perp, M_{\rm harm})$, **yet five major open limitations remain**:

1. **Empirical diffusivity closures**: the $q_{95}^{-\alpha_q}$ ($\alpha_q \approx 2.10$) and $M_{\rm harm}^{-\beta_h}$ ($\beta_h \approx 0.90$) factors in $\chi_{\rm coll}$ are empirical transport ansatzes, not first-principles derivations from drift-wave/edge-turbulence saturation theory; consequently they do not physically resolve the $q_{95}$ or isotope discrepancies of De Lucca et al. (2026).
2. **Non-predictive divertor class factor**: $\mathcal{R}_{\parallel,\rm div}$ is a fitted configuration-class constant (`1.99`–`2.01` for JET VT/CORNER; approximated as `1` elsewhere despite per-configuration variation from `0.53` in JET V5L to `1.33` in C-Mod), not yet predicted *a priori* from divertor geometry and neutral transport.
3. **Limited isotope-mixture evidence**: statistical separation between $M_{\rm harm}$ and $M_\perp = A_{\rm eff}$ rests on only 6 H–T data points from 3 JET pulses whose species fractions are inferred from `PGASA` assuming binary mixtures (giving wide joint bootstrap CIs in `M_6p`), and the single-temperature closure does not explain the AUG H–D plateau noted in Yoshida et al. (2025).
4. **No independent external-device validation and post-selection bias**: all closures were chosen and evaluated on the same 3-device, 689-point TC-26 database (WEST is excluded from validation), so held-out splits test conditional parameter transfer rather than strict out-of-sample model selection.
5. **Mixed performance on specific sub-metrics**: on the high-density branch alone (`SEL482`/`SEL481`), Delabie et al.'s `TC-26(Bpol)` achieves better `log-RMSE` (`0.1722` vs `0.1845`–`0.1847`), and on Delabie Table 1, De Lucca et al.'s published formula achieves better `P_min log-RMSE` (`0.244` vs `0.272`–`0.274`).

## Which open part

Physics Commons problem **PC-003150** asks whether a model linked to the physics of the edge transition can predict $P_{\rm LH}$ for different hydrogen-isotope mixtures and divertor strike-point configurations on both density branches, with validation across multiple devices. Comparing against the open questions in Yoshida et al. (2025, Sec. 7.8), Delabie et al. (2026, Sec. 8), and De Lucca et al. (2026):

- **What this work addresses (partially):**
  1. *Unifying both density branches within a single transition/SOL power-balance architecture*: replaces De Lucca et al.'s separate asymptotic branches with a smooth quadrature transition root, two-point conduction+sheath SOL closure, and collisionless gyro-Bohm low-density channel, reducing full-DB log-RMSE from `0.2951` to `0.2375` even before adding empirical $q_{95}$ or $M_{\rm harm}$ diffusivity factors (and to `0.2118`–`0.2119` with them) across both $P_{\rm Lth}$ and core-radiation-subtracted $P_{\rm sep}$.
  2. *Coupling divertor strike-point effects across high-$n$, low-$n$, $n_{e,\min}$, and $T_{\rm sep}$ via one fitted parameter*: inserting a single fitted JET VT/CORNER parallel-length factor $\mathcal{R}_{\parallel,\rm vtc} \approx 2.0$ into $L_\parallel$ and $L_{\rm mode}$ replaces Delabie et al.'s high-$n$-only multiplier $D$ and simultaneously captures high-$n$ enhancement, lower $n_{e,\min}$ (`0.129`–`0.130` vs `0.199` on Table 1), higher edge $T_{\rm sep}$ (`1.26x`, matching the qualitative direction of Silva et al. 2022), and absence of a large low-$n$ multiplier.
  3. *Testing a dual-mass $(M_\perp, M_{\rm harm})$ ansatz on multi-species mixtures*: separates derived fluid roles of $M_\perp$ (polarization/Alfvén) and $M_{\rm harm}$ (parallel acoustic/collisional $e$–$i$) and tests an empirical $M_{\rm harm}^{-\beta_h}$ transport closure on the 6 JET H–T points of Birkenmeier et al. (2023), quantifying both the improvement on those 6 points and the wide bootstrap uncertainty of separating $M_{\rm harm}$ from $M_\perp$ on TC-26.
- **What remains explicitly open:**
  1. A first-principles derivation of the strong negative $q_{95}$ (or positive $B_{\rm pol}$) transport scaling and the inverse-mass / isotope-mixture edge diffusivity scaling (explaining both H–T splitting and the AUG H–D plateau).
  2. A predictive geometric/neutral-transport model for $\mathcal{R}_{\parallel,\rm div}$ from divertor coordinates and neutral pressures rather than a fitted class constant.
  3. Two-temperature ($T_i \neq T_e$) electron/ion heating-channel separation (Birkenmeier et al. 2022) and unfavorable-$\nabla B$ / double-null / detached regimes.
  4. Strict out-of-sample validation on independent devices outside TC-26 and on larger multi-species mixture datasets with measured species fractions.

## Derivation

### 1. Derived Multi-Species Fluid Framework (Extending De Lucca et al. 2026)

Starting from the local straight-field-line drift-reduced Braginskii drift-wave system of De Lucca et al. (2026, PRL **137**, 205101, Eqs. 2–5), consider a quasi-neutral plasma of singly charged hydrogenic ions ($Z_s = 1$, masses $m_s = M_s m_h$, number fractions $f_s = n_s/n_e$ with $\sum_s f_s = 1$).

1. **Arithmetic polarization/Alfvén mass $M_\perp$ (derived):** Summing the ion polarization current $\bm{J}_{\rm pol} = \sum_s \frac{m_s n_s}{B^2}\frac{d}{dt}(-\nabla_\perp\phi)$ over all species yields an effective perpendicular inertia governed by
   $$M_\perp \equiv \sum_s f_s M_s = A_{\rm eff}, \qquad \rho_{s,\perp} = \frac{\sqrt{m_h M_\perp T_e}}{e B_t}, \qquad v_A = \frac{B_t}{\sqrt{\mu_0 m_h M_\perp n_e}}.$$
   Because the linear vorticity and induction equations in De Lucca et al. (2026, Eqs. 2–4) depend on ion mass only through $\rho_{s,\perp}$ and $v_A$ (neglecting parallel ion sound coupling in the linear DW eigenvalue problem and assuming isothermal/cold ions), the two electromagnetic transition parameters retain their published forms with $M \to M_\perp$:
   $$\beta_\nu = \frac{\sqrt{\mu_0 m_h M_\perp}\, \sigma_\parallel T_e}{e^2 B_t L_{\rm mode} \sqrt{n_{\rm sep}}}, \qquad \beta_\mu = \frac{\mu_0 m_h M_\perp n_{\rm sep} T_e}{m_e B_t^2},$$
   where $\sigma_\parallel = \sigma_0 T_e^{3/2}/(Z_{\rm eff}\Lambda)$ is the Braginskii parallel conductivity ($\sigma_0 = 1.96 \times 12\pi^{3/2}\epsilon_0^2/(\sqrt{2 m_e} e^2)$), $n_{\rm sep} = f_{\rm sep}\bar{n}_e$ with $f_{\rm sep} = 1/3$ from Eich & Manz (2021, Sec. 4.1, p. 7), and $\Lambda = 15$, $Z_{\rm eff} = 1.5$ follow De Lucca et al. (2026).

2. **Harmonic parallel acoustic mass $M_{\rm harm}$ (derived for parallel flow and $e$–$i$ exchange):** Under the ambipolar parallel electric field $E_\parallel = -\nabla_\parallel p_e/(e n_e)$, cold ion species accelerate as $\partial_t u_{\parallel s} = -(e/m_s)\nabla_\parallel\phi$. Summing $\nabla_\parallel(n_e u_{\parallel e}) = \nabla_\parallel(\sum_s n_s u_{\parallel s})$ gives an effective parallel ion acoustic speed set by the harmonic-mean mass:
   $$M_{\rm harm} \equiv \left(\sum_s \frac{f_s}{M_s}\right)^{-1}, \qquad c_{s,\parallel} = \sqrt{\frac{T_e}{m_h M_{\rm harm}}}.$$
   Likewise, the collisional electron–ion energy-exchange rate scales as $\nu_E^{ei} = \sum_s \frac{3 m_e}{m_s}\nu_{es} \propto M_{\rm harm}^{-1}$. By Cauchy–Schwarz, $M_{\rm harm} \le M_\perp$, with equality iff single-species; the separation is largest for wide-mass-ratio mixtures such as 50/50 H–T ($M_\perp = 2.00$, $M_{\rm harm} = 1.50$, ratio $4/3$) and minor for 50/50 D–T ($M_\perp = 2.50$, $M_{\rm harm} = 2.40$, ratio $25/24$).

### 2. Quadrature Transition Root & Two-Point SOL Power Balance (Structural Closure)

In the generalized parallel Ohm's law (De Lucca et al. 2026, Eq. 4), finite electron inertia contributes an imaginary (reactive) parallel impedance $-i\omega/\beta_\mu$ while Spitzer resistivity contributes a real (dissipative) impedance $+1/\beta_\nu$. Adopting a quadrature interpolation between the two asymptotic thresholds $\beta_\nu^*(\sigma_T=-1) = 0.07$ and $\beta_\mu^* = 0.06$ (De Lucca et al. 2026, fixed, not fitted),
$$\left(\frac{\beta_\nu^*}{\beta_\nu(T_e^*)}\right)^2 + \left(\frac{\beta_\mu^*}{\beta_\mu(T_e^*)}\right)^2 = 1 \iff \left(\frac{T_{e,\nu}^*}{T_e^*}\right)^5 + \left(\frac{T_{e,\mu}^*}{T_e^*}\right)^2 = 1,$$
where
$$T_{e,\nu}^* = \left(\frac{\beta_\nu^* e^2 B_t L_{\rm mode} \sqrt{n_{\rm sep}}\, Z_{\rm eff}\Lambda}{\sqrt{\mu_0 m_h M_\perp}\,\sigma_0}\right)^{2/5}, \qquad T_{e,\mu}^* = \frac{\beta_\mu^* m_e B_t^2}{\mu_0 m_h M_\perp n_{\rm sep}}.$$
This monotonic algebraic equation has a unique positive root $T_e^* > \max(T_{e,\nu}^*, T_{e,\mu}^*)$ for every operating point, with resistive impedance fraction
$$\widehat{\mu}^* \equiv \frac{\beta_\nu(T_e^*)}{\beta_\mu(T_e^*)}, \qquad w_{\rm coll} \equiv \frac{1}{1 + (\widehat{\mu}^*)^2} \in (0, 1).$$

On the SOL side, we use the two-leg parallel projection geometry of Eich & Manz (2021, Sec. 4.1, Eq. 9) with $B_{\rm pol} = 2\pi\mu_0 I_p R / S$, $A_{\rm SOL} = 4\pi R (B_{\rm pol}/B_t)$, and a series combination of Spitzer–Härm conduction and acoustic sheath transmission:
$$Q_{\parallel,\rm cond} = \frac{2}{7}\frac{\chi_0 (T_e^*)^{7/2}}{Z_{\rm eff}\Lambda L_\parallel}, \qquad Q_{\parallel,\rm sh} = \gamma_{\rm sh,eff}\, n_{\rm sep} T_e^* c_{s,\parallel}, \qquad Q_\parallel = \frac{Q_{\parallel,\rm cond} Q_{\parallel,\rm sh}}{Q_{\parallel,\rm cond} + Q_{\parallel,\rm sh}},$$
with Braginskii conductivity $\chi_0 = 3.16\times 12\pi^{3/2}\epsilon_0^2/(\sqrt{2 m_e} e^4)$ ($\kappa_0(Z=1,\Lambda=15) = 2042.6\,\text{W}/(\text{m}\,\text{eV}^{7/2})$) and fixed effective two-point sheath factor $\gamma_{\rm sh,eff} = 3.5$.

Equating perpendicular power crossing the separatrix $P_\perp(\Delta) = 2 S n_{\rm sep} T_e^* (\chi_{\rm coll}/\Delta + D_{\rm gB}/\Delta^2)$ to parallel exhaust power $P_\parallel(\Delta) = A_{\rm SOL} Q_\parallel \Delta$ yields a depressed cubic for the effective gradient width $\Delta > 0$:
$$\Delta^3 - p_c \Delta - q_c = 0, \qquad p_c \equiv \frac{2 S n_{\rm sep} T_e^* \chi_{\rm coll}}{A_{\rm SOL} Q_\parallel} \ge 0, \qquad q_c \equiv \frac{2 S n_{\rm sep} T_e^* D_{\rm gB}}{A_{\rm SOL} Q_\parallel} > 0,$$
which by Descartes' rule of signs has a unique positive root $\Delta > 0$, giving $P_{\rm LH} = A_{\rm SOL} Q_\parallel \Delta$.

### 3. Empirical Transport Closures (Explicitly Non-Derived)

De Lucca et al. (2026) use electrostatic Bohm diffusivity $\chi_\perp \sim T_e/(e B_t) \propto q^0 M^0$, leaving high-density exponents $P_\nu \propto q_{95}^{+0.1} M^{-0.55}$ that disagree with the TC-26 empirical trends ($B_{\rm pol}^{+0.631}$, $M^{-0.98}$ to $M^{-1.01}$; Delabie et al. 2026). To accommodate these trends within the two-branch power balance, we introduce the **empirical / phenomenological transport closures**
$$\chi_{\rm coll} = c_{\rm coll}\, w_{\rm coll}\, \frac{T_e^*}{e B_t}\, q_{95}^{-\alpha_q}\, M_{\rm harm}^{-\beta_h}, \qquad D_{\rm gB} = c_{\rm gB}\,(1 - w_{\rm coll})\, \rho_{s,\perp}^2 c_{s,\parallel}, \qquad \chi_{\rm eff}(\Delta) = \chi_{\rm coll} + \frac{D_{\rm gB}}{\Delta}.$$

**Explicit clarification on physical status (addressing Reviewer Request 1):**

1. **The $q_{95}^{-\alpha_q}$ factor is strictly empirical (not derived from Eich & Manz 2021 or zonal-flow inertia):**
   - Direct inspection of Eich & Manz (2021, NF **61**, 086017, full text + Appendices A–K) confirms that $(1 + 2 q_{95}^2)^{-1}$ does **not** appear anywhere in that paper; Eich & Manz (2021) is cited solely for the two-point SOL conduction framework (Sec. 4.1 Eq. 9) and $f_{\rm sep} \approx 1/3$ (Sec. 4.1 p. 7).
   - Physically, the toroidal Pfirsch–Schlüter / neoclassical polarization factor $(1 + 2 q^2)$ increases zonal-flow inertia, which for a fixed Reynolds-stress drive ordinarily *weakens* zonal flows and *raises* turbulent transport—the **opposite** sign to $\chi_{\rm coll} \propto q_{95}^{-2}$. Standard fluid collisional edge transport models likewise increase with $q$ ($\chi_{\rm RBM} \propto q^2$, $\chi_{\rm neo} \propto q^2$, empirical L-mode $\chi_{\rm eff} \propto I_p^{-0.85} \propto q^{+0.85}$).
   - Over the TC-26 range $q_{95} \in [2.747, 7.340]$ (median $3.793$), $2 q_{95}^2 \in [15.1, 107.8] \gg 1$, so $(1 + 2 q_{95}^2)/(2 q_{95}^2) \in [1.0093, 1.0663]$ with $\mathrm{std}(\ln) = 0.0109$ (1.1%). Consequently, $(1 + 2 q_{95}^2)^{-1}$ (`ALL log-RMSE = 0.2120`), $q_{95}^{-2}$ (`0.2119`), free $q_{95}^{-\alpha_q}$ (`M_qfree`: $\alpha_q = 2.085$, `0.2119`; `M_5p`: $\alpha_q = 2.097$, 95% CI $[1.735, 2.454]$, `0.2118`), and free $(1 + c_q q_{95}^2)^{-1}$ (where $c_q \to 5.6\times 10^5$, purely degenerate with $c_{\rm coll}$, `0.2119`) are statistically indistinguishable on TC-26.
   - Replacing $q_{95}^{-\alpha_q}$ by $(B_{\rm pol}/B_t)^{+\alpha_{\rm bp}}$ (`M_bpol`: $\alpha_{\rm bp} = 2.045$, $\beta_h = 0.900$) yields an even slightly lower `ALL log-RMSE = 0.2098` (`SEL = 0.1818`). Moreover, within-device free fits find positive $\alpha_q$ on all three machines individually (AUG `+2.742`, C-Mod `+2.202`, JET `+1.250`). Thus $q_{95}^{-\alpha_q}$ is an empirical closure absorbing the strong positive-$I_p$/$B_{\rm pol}$ dependence of TC-26 into the two-point power balance, not a first-principles zonal-flow derivation.

2. **The $M_{\rm harm}^{-\beta_h}$ factor in $\chi_{\rm coll}$ is an empirical ansatz (not derived from turbulence saturation):**
   - Although $M_{\rm harm}$ arises rigorously in parallel acoustic flow $c_{s,\parallel}$ and collisional $e$–$i$ energy exchange $\nu_E^{ei}$, introducing $M_{\rm harm}^{-\beta_h}$ directly into perpendicular collisional heat diffusivity $\chi_{\rm coll}$ is **not** derived from drift-reduced Braginskii turbulence saturation (where gyro-Bohm gives $M^{+1/2}$ and Bohm gives $M^0$). It is a phenomenological closure qualitatively motivated by $\nu_E^{ei} \propto M_{\rm harm}^{-1}$ and by Birkenmeier et al. (2023)'s finding of elevated $\chi_{\rm eff}$ at matched edge $T_e$ in JET H–T mixtures vs D/D–T (note that neither Birkenmeier et al. 2022 nor 2023 proposes a harmonic-mass formula).
   - Free-exponent fitting (`M_5p`) yields $\beta_h = 0.896$ (95% CI $[0.679, 1.075]$), consistent with $\beta_h = 1$ and empirically steepening De Lucca's pure-isotope high-$n$ scaling from $M^{-0.55}$ to $M^{-0.55 - \beta_h/2} \approx M^{-1.00}$ (`M_3p`: $M^{-1.05}$).
   - Separating $M_{\rm harm}$ from $M_\perp = A_{\rm eff}$ relies almost exclusively on 6 H–T points from 3 JET pulses (`100094, 100095, 100102`), with binary compositions inferred from `PGASA`. While a joint free-exponent fit (`M_6p`: $M_{\rm harm}^{-\beta_h} M_\perp^{-\beta_p}$) assigns virtually all point-estimate weight to $M_{\rm harm}$ ($\beta_h = +0.905$, $\beta_p = -0.009$), its 95% bootstrap CIs are wide ($\beta_h \in [-0.251, +1.829]$, $\beta_p \in [-0.938, +1.178]$, $P(\beta_h > \beta_p) = 82.5\%$), and on the full 689-point DB $M_{\rm harm}^{-1}$ vs $M_\perp^{-1}$ differ by only `0.0002` (`0.2120` vs `0.2122`).

3. **Collisionless channel $D_{\rm gB}$, weighting $w_{\rm coll}$, and latent scale interpretation:** Weighting $\chi_{\rm coll}$ by $w_{\rm coll}$ and introducing $D_{\rm gB} \propto (1 - w_{\rm coll}) \rho_{s,\perp}^2 c_{s,\parallel}$ is a phenomenological transition closure ensuring gyro-Bohm reversion on the low-density branch. Furthermore, because the fitted calibration constants ($c_{\rm coll} = 23.60$, $c_{\rm gB} = 39.96$ in `M_5p`) absorb omitted order-unity profile and geometric factors, the resulting latent $\Delta$ (median `75.3 mm` on `SEL482`) and $\chi_{\rm eff}$ (median `10.36 m^2/s`) are effective calibration variables rather than literal predictions of experimental $\lambda_q$ or L-mode $\chi_{\rm eff}$.

### 4. Fitted Divertor Parallel-Length Class Parameter ($\mathcal{R}_{\parallel,\rm div}$)

Silva et al. (2022) showed experimentally on JET-ILW that confined density profiles are comparable across HT, CORNER, and VT while edge $T_e$ at the L–H transition is significantly higher in VT than in HT (with CORNER intermediate), reflecting the higher $P_{\rm LH}$, while discussing earlier EDGE2D-EIRENE neutral-recycling modeling of strike-point geometry. We introduce a single **fitted** dimensionless divertor class parameter $\mathcal{R}_{\parallel,\rm div}$ into the collisional parallel scale lengths alone:
$$L_\parallel = \pi q_{95} R\,\mathcal{R}_{\parallel,\rm div}, \qquad L_{\rm mode} = q_{95} R\,\mathcal{R}_{\parallel,\rm div},$$
leaving $\beta_\mu$ and $Q_{\parallel,\rm sh}$ invariant. In the 2-class models (`M_5p`, `M_3p`), $\mathcal{R}_{\parallel,\rm div} = \mathcal{R}_{\parallel,\rm vtc}$ for JET VT/CORNER and $\mathcal{R}_{\parallel,\rm div} = 1$ elsewhere (approximating non-VTC configurations as unity, though per-configuration refits range from `0.53` in JET `V5L` to `1.33` in C-Mod); 3-class `M_4p` adds $\mathcal{R}_{\parallel,\rm v5l}$.

### 5. Analytical Asymptotic Exponents (Verified Numerically to $< 0.003$)

- **High-density RDW conduction-limited limit** ($w_{\rm coll} \to 1$, $Q_\parallel \to Q_{\parallel,\rm cond}$, $\Delta \to \sqrt{p_c}$):
  $$T_e^* \to T_{e,\nu}^* \propto \left(\frac{B_t q_{95} R\,\mathcal{R}_{\parallel,\rm div}\sqrt{n}\,Z_{\rm eff}}{\sqrt{M_\perp}}\right)^{2/5},$$
  $$P_\nu \propto S^{1/2} R^{11/10} B_{\rm pol}^{1/2} B_t^{1/10} q_{95}^{3/5 - \alpha_q/2} n^{21/20} Z_{\rm eff}^{3/5} \mathcal{R}_{\parallel,\rm div}^{+3/5} M_\perp^{-11/20} M_{\rm harm}^{-\beta_h/2}.$$
  For `M_5p` ($\alpha_q = 2.097$, $\beta_h = 0.896$), the $q_{95}$ and $M_{\rm harm}$ exponents are $-0.4485$ and $-0.4481$ (pure-isotope total mass exponent $-0.998$); for fixed `M_3p(q^-2)` ($\alpha_q = 2$, $\beta_h = 1$), they are $-0.400$ and $-0.500$ (pure-isotope total $-1.050$). At fixed $A_{\rm eff} = M_\perp$, mixtures with smaller $M_{\rm harm}$ have higher $P_\nu \propto M_{\rm harm}^{-\beta_h/2}$ at identical $T_{e,\nu}^* \propto M_\perp^{-1/5}$.
- **Low-density IDW gyro-Bohm sheath-limited limit** ($w_{\rm coll} \to 0$, $Q_\parallel \to Q_{\parallel,\rm sh}$, $\Delta \to q_c^{1/3}$):
  $$T_e^* \to T_{e,\mu}^* \propto \frac{B_t^2}{M_\perp n}, \qquad P_{\rm lo} \propto S^{1/3} R^{2/3} B_{\rm pol}^{2/3} B_t^{7/3} q_{95}^{0} n^{-5/6} Z_{\rm eff}^{0} \mathcal{R}_{\parallel,\rm div}^{0} M_\perp^{-3/2} M_{\rm harm}^{-1/2}.$$
  Because $P_{\rm lo}$ is independent of $\mathcal{R}_{\parallel,\rm div}$, the high-$n$ divertor enhancement vanishes naturally on the sheath-limited low-$n$ branch.
- **Minimum density** ($T_{e,\nu}^* \sim T_{e,\mu}^*$): $n_{e,\min} \propto \mathcal{R}_{\parallel,\rm div}^{-1/3} M_\perp^{-2/3} I_p^{1/3} B_t / (Z_{\rm eff}^{1/3} a^{2/3})$. With $\mathcal{R}_{\parallel,\rm vtc} \approx 2.0$, this gives $n_{e,\min}^{\rm VT}/n_{e,\min}^{\rm HT} = 2.0^{-1/3} = 0.79$, $T_{e,\nu}^{\rm VT}/T_{e,\nu}^{\rm HT} = 2.0^{+2/5} = 1.32$ (`1.26x` numerically with finite-$\widehat{\mu}$ coupling), and high-$n$ $P_\nu^{\rm VT}/P_\nu^{\rm HT} = 2.0^{+3/5} = 1.52$ (rising further at fixed $\bar{n}_e$ due to shifted $n/n_{e,\min}$).

## Verification

All numerical results, free-exponent refits, derived-vs-empirical ablations, apples-to-apples two-branch and high-density-only benchmarks, $P_{\rm sep}$ evaluations, conditional parameter-transfer diagnostics (including nested-fold free-exponent LODO CV and zero-leakage held-out JET low-$n$ VT/CORNER checks), effective-complexity BIC sensitivity, Table 1 and Solano Table 4 checks, 14-configuration divertor refits, 200-sample bootstrap confidence intervals, and unvalidated ITER/SPARC extrapolations are reproduced by `submission/verify.py` (standalone script co-located with this file).

The script embeds the unmodified 689-row ITPA TC-26 CSV (`nfae39f2supp2.csv`, verified on load against SHA-256 `b900e13fcb7973ae9b85f4df5264e65cc19ed3bef026076739331e3868878582`), uses only Python 3 stdlib + `numpy` + `scipy` with zero network access and zero external file reads, executes from `/tmp` in **9.10 s** (`python3 -I`), and passes all assertions (`exit 0`).

**Post-selection caveat on cross-validation and BIC:** The closure functional forms (`A1`–`A6`) were selected iteratively on the same 689-point TC-26 dataset (with 6 fixed literature constants: $f_{\rm sep}=1/3$, $Z_{\rm eff}=1.5$, $\Lambda=15$, $\gamma_{\rm sh,eff}=3.5$, $\beta_\nu^*=0.07$, $\beta_\mu^*=0.06$). Accordingly, section `[7]` tests **conditional parameter transfer** within a post-selected model family (not strictly out-of-sample model-selection validation), and nominal `BIC*` in sections `[4]`–`[5a]` penalizes only the $k$ continuous fitted parameters without accounting for functional-form search (effective-complexity BIC sensitivity for $k_{\rm eff} = 5, 7, 10$ is therefore reported alongside nominal $k=3$).

Verbatim stdout from `cd /tmp && python3 -I submission/verify.py`:

```text
========================================================================
PC-003150 STANDALONE VERIFICATION SUITE (REVISED)
========================================================================
TC-26 Database verified: N=689 (SEL482=482, SEL481=481, LOW=207), SHA256=b900e13fcb7973ae...
  Devices (3): AUG=252, C-Mod=77, JET=360
  Mixtures (inferred from PGASA): D=540, H=77, HT=6, DT=25, T=41
  q95 range=[2.747, 7.340] (med=3.793); (1+2q95^2)/(2q95^2) in [1.0093, 1.0663], std(ln)=0.0109

[1] Braginskii constants check: kappa_0(Z=1,Lam=15)=2042.6 W/(m*eV^3.5), sigma_par(50eV)=4.479e+05 S/m

[2] Delabie (2026) Table 4 exact reproduction (N=481):
  TC-26(Bt)  : a=0.0443, B^0.577, n^1.077, M^-0.974, D=1.93, rel-RMSE=0.2381 (pub: 0.238)
  TC-26(Bpol): a=0.1657, Bpol^0.633, n^1.069, M^-1.009, D=1.67, rel-RMSE=0.1876 (pub: 0.189)

[3] Analytical vs numerical asymptotic power-law exponents (exact check):
  M_5p High-n cond : S=+0.5000, R=+1.1002, B=+0.0994, q=-0.4485, Bpol=+0.5000, n=+1.0505, Mp=-0.5497, Mh=-0.4485, Z=+0.6002, Rdiv=+0.6002
  M_3p High-n (q-2): S=+0.5000, R=+1.1002, B=+0.0994, q=-0.3998, Bpol=+0.5000, n=+1.0505, Mp=-0.5497, Mh=-0.5004, Z=+0.6002, Rdiv=+0.6002
  Low-n IDW gB-sh  : S=+0.3333, R=+0.6667, B=+2.3333, q=-0.0000, Bpol=+0.6667, n=-0.8333, Mp=-1.5000, Mh=-0.5000, Z=-0.0000, Rdiv=-0.0000

[4] Derived-vs-Empirical Closure Ablation & Free-Exponent Study (ALL 689 pts):
  Model / Ablation Step                        | k | ALL log    R2     BIC* | SEL log LOW log  HT(6) |   T1n   T1p
  A0. De Lucca (2026) 2-br Pd+PI               | 2 |  0.2951 0.811  -1668.8 |  0.2999  0.2836 0.2700 | 0.208 0.324
  A1. Quad + Bohm + cond SOL (no emp q/M)      | 2 |  0.2993 0.805  -1649.1 |  0.2936  0.3122 0.2492 | 0.210 0.282
  A2. + Two-pt SOL & gB IDW (no emp q/M)       | 2 |  0.2787 0.831  -1747.6 |  0.2824  0.2698 0.2568 | 0.198 0.282
  A2R. M_noemp: A2 + R_vtc (no emp q/M)        | 3 |  0.2375 0.877  -1961.4 |  0.2203  0.2733 0.2859 | 0.111 0.280
  A3. + Emp M_harm^-1 only (+R_vtc)            | 3 |  0.2309 0.884  -2000.3 |  0.2110  0.2717 0.1426 | 0.120 0.262
  A4. + Emp q95^-2 only (+R_vtc)               | 3 |  0.2203 0.895  -2065.2 |  0.1958  0.2688 0.1550 | 0.122 0.288
  A5a. M_3p(A_eff): (1+2q^2)^-1, M_perp^-1     | 3 |  0.2122 0.902  -2116.5 |  0.1852  0.2646 0.1236 | 0.133 0.273
  A5b. M_3p(1+2q^2): (1+2q^2)^-1, M_harm^-1    | 3 |  0.2120 0.902  -2118.1 |  0.1846  0.2649 0.0564 | 0.130 0.272
  A5c. M_3p(q^-2): q95^-2, M_harm^-1           | 3 |  0.2119 0.902  -2118.3 |  0.1847  0.2647 0.0572 | 0.130 0.273
  A5d. M_qfree: q95^-aq, M_harm^-1             | 4 |  0.2119 0.902  -2112.0 |  0.1849  0.2643 0.0586 | 0.131 0.273
  A5e. M_mfree: (1+2q^2)^-1, M_harm^-bh        | 4 |  0.2118 0.902  -2112.4 |  0.1842  0.2652 0.0472 | 0.131 0.273
  A5f. M_5p: q95^-aq, M_harm^-bh (free exp)    | 5 |  0.2118 0.903  -2106.3 |  0.1845  0.2647 0.0468 | 0.129 0.274
  A5g. M_qmpfree: q95^-aq, M_perp^-bp          | 5 |  0.2118 0.902  -2106.3 |  0.1849  0.2640 0.1117 | 0.132 0.276
  A5h. M_6p: q95^-aq, M_harm^-bh, M_perp^-bp   | 6 |  0.2118 0.903  -2099.8 |  0.1845  0.2647 0.0469 | 0.129 0.274
  A5i. M_bpol: (Bpol/Bt)^abp, M_harm^-bh       | 5 |  0.2098 0.904  -2119.4 |  0.1818  0.2637 0.0475 | 0.146 0.279
  A6.  M_4p(q^-2): + V5L 3-class divertor      | 4 |  0.2078 0.906  -2138.9 |  0.1781  0.2643 0.0625 | 0.137 0.250
  (*Note: nominal BIC counts continuous fitted parameters k only and does NOT penalize post-selection model choice.)
  Free-exponent checks: M_qfree alpha_q=2.0847 | M_mfree beta_h=0.9025
    M_5p  : c_coll=23.602, c_gB=39.961, R_vtc=1.992, alpha_q=2.0973, beta_h=0.8962
    M_6p  : alpha_q=2.0967, beta_h=+0.9048, beta_p=-0.0086
    M_cq  : (1+c_q*q^2)^-1 pushes c_q=5.6e+05 (degenerate with c_coll), ALL logRMSE=0.2119
    M_bpol: alpha_bp=2.0451, beta_h=0.9003, ALL logRMSE=0.2098
  Within-device free-exponent fits:
    AUG  (N=252): alpha_q=+2.742, beta_h=-0.977 (26 H pts near min), logRMSE=0.1794
    CMOD (N= 77, pure D): alpha_q=+2.202, logRMSE=0.2458
    JET  (N=360): alpha_q=+1.250, beta_h=+1.127, R_vtc=2.081, logRMSE=0.2047

[5a] Full Two-Branch Comparison (ALL N=689, LOW N=207; two-branch models ONLY):
  Two-Branch Model                   | k | ALL log ALL rel ALL R2     BIC* | LOW log
  De Lucca 2026 2-br (Pd+PI)         | 2 |  0.2951  0.3254  0.811  -1668.8 |  0.2836
  De Lucca 2026 2-br (Pd+Pmu_sh)     | 2 |  0.3216  0.3614  0.775  -1550.1 |  0.3030
  Empirical 2-br power law (Bt)      | 9 |  0.2616  0.3200  0.851  -1789.0 |  0.3530
  Empirical 2-br power law (Bp+Bt)   | 9 |  0.2424  0.2872  0.872  -1894.1 |  0.3306
  M_noemp (no emp q/M in chi_coll)   | 3 |  0.2375  0.2559  0.877  -1961.4 |  0.2733
  M_3p (q95^-2, M_harm^-1)           | 3 |  0.2119  0.2213  0.902  -2118.3 |  0.2647
  M_3p (1+2q^2)^-1, M_harm^-1        | 3 |  0.2120  0.2216  0.902  -2118.1 |  0.2649
  M_5p (free alpha_q, beta_h)        | 5 |  0.2118  0.2206  0.903  -2106.3 |  0.2647
  M_4p (q95^-2 + V5L)                | 4 |  0.2078  0.2182  0.906  -2138.9 |  0.2643
  Effective-complexity BIC sensitivity vs De Lucca 2-br (BIC=-1668.8):
    M_3p(q^-2) nominal k=3                  : BIC= -2118.3 (Delta= -449.5)
    M_5p free exponents k=5                 : BIC= -2106.3 (Delta= -437.6)
    k_eff=7 (+2 closure-form choices)       : BIC= -2093.3 (Delta= -424.5)
    k_eff=10 (+5 structural/fixed choices)  : BIC= -2073.7 (Delta= -404.9)

[5b] High-Density Branch Apples-to-Apples ONLY (SEL482 and SEL481):
  --- SEL482 (N=482) ---
  Model                              | k | log-RMSE rel-RMSE     R2
  ITPA 2008 (Martin, 2/M)            | 4 |   0.3557   0.3124  0.801
  De Lucca Eq.(Pd) pub (Kn=0.325)    | 1 |   0.3749   0.3882  0.758
  De Lucca Eq.(Pd) TC-26 refit       | 1 |   0.3446   0.4459  0.758
  Delabie TC-26(Bt) [Table 4]        | 5 |   0.2073   0.2407  0.920
  Delabie TC-26(Bpol) [Table 4]      | 5 |   0.1722   0.1873  0.943
  M_3p (q95^-2, fit ALL689)          | 3 |   0.1847   0.1822  0.932
  M_3p (1+2q^2)^-1 (fit ALL689)      | 3 |   0.1846   0.1822  0.932
  M_5p (free exp, fit ALL689)        | 5 |   0.1845   0.1813  0.932
  M_3p (q95^-2, fit SEL only)        | 3 |   0.1769   0.1825  0.936
  M_4p (q95^-2 + V5L, fit ALL689)    | 4 |   0.1781   0.1770  0.937
  --- SEL481 (N=481) ---
  Model                              | k | log-RMSE rel-RMSE     R2
  ITPA 2008 (Martin, 2/M)            | 4 |   0.3560   0.3127  0.801
  De Lucca Eq.(Pd) pub (Kn=0.325)    | 1 |   0.3753   0.3886  0.758
  De Lucca Eq.(Pd) TC-26 refit       | 1 |   0.3449   0.4465  0.758
  Delabie TC-26(Bt) [Table 4]        | 5 |   0.2071   0.2405  0.920
  Delabie TC-26(Bpol) [Table 4]      | 5 |   0.1713   0.1860  0.943
  M_3p (q95^-2, fit ALL689)          | 3 |   0.1840   0.1810  0.933
  M_3p (1+2q^2)^-1 (fit ALL689)      | 3 |   0.1839   0.1810  0.933
  M_5p (free exp, fit ALL689)        | 5 |   0.1837   0.1800  0.933
  M_3p (q95^-2, fit SEL only)        | 3 |   0.1756   0.1806  0.937
  M_4p (q95^-2 + V5L, fit ALL689)    | 4 |   0.1773   0.1758  0.937

[6] Core-Radiation-Subtracted Power Balance P_sep = P_Lth - P_rad,core (N=620):
  M_5p(P_sep) params: c_coll=14.89, c_gB=19.33, R_vtc=2.32, alpha_q=1.973, beta_h=1.112
  M_3p(q^-2, P_sep) : c_coll=14.37, c_gB=19.37, R_vtc=2.33
  Model (P_sep)                      |  ALL620 log | SEL450 log SEL450 rel |  LOW170 log
  De Lucca 2-br (P_sep refit)        |      0.3345 |     0.3401     0.3943 |      0.3216
  M_noemp (P_sep)                    |      0.2655 |     0.2473     0.2665 |      0.3028
  M_3p (q95^-2, P_sep)               |      0.2377 |     0.2114     0.2112 |      0.2886
  M_3p ((1+2q^2)^-1, P_sep)          |      0.2377 |     0.2113     0.2111 |      0.2888
  M_5p (free exp, P_sep)             |      0.2376 |     0.2116     0.2115 |      0.2877
  Delabie Eq.(6) TC-26(Bt,Psep)[hi]  | (hi-n only) |     0.2389     0.2773 | (hi-n only)
  Refit TC-26(Bpol,Psep) [hi-only]   | (hi-n only) |     0.2005     0.2199 | (hi-n only)

[7] Conditional Parameter-Transfer Diagnostics (functional forms chosen on same 689 pts):
  (a) Leave-One-Device-Out (LODO) CV (both branches; nested-fold refits for free-exponent models):
    DeLucca_2br   : mean=0.3039 | AUG=0.2854(-0.15), CMOD=0.3430(+0.06), JET=0.2834(+0.03)
    M_noemp       : mean=0.2747 | AUG=0.2433(-0.11), CMOD=0.3160(+0.09), JET=0.2648(+0.07)
    M_3p(q^-2)    : mean=0.2379 | AUG=0.1968(-0.00), CMOD=0.2959(+0.12), JET=0.2210(-0.03)
    M_3p(1+2q^2)  : mean=0.2382 | AUG=0.1979(-0.01), CMOD=0.2960(+0.12), JET=0.2209(-0.03)
    M_qfree       : mean=0.2537 | AUG=0.2178(-0.04)[aq=1.16], CMOD=0.2959(+0.12)[aq=2.10], JET=0.2473(-0.12)[aq=3.67]
    M_5p(qmfree)  : mean=0.2710 | AUG=0.2213(-0.05)[aq=1.11,bh=+1.11], CMOD=0.2955(+0.12)[aq=2.11,bh=+0.93], JET=0.2962(-0.11)[aq=3.47,bh=-0.92]
    Emp2br(Bp+Bt) : mean=0.3710 | AUG=0.3279(+0.06), CMOD=0.3716(+0.07), JET=0.4137(-0.27)
  (b) Pure-D-Calibrated Parameter Transfer (N=540 -> unseen H, H-T, D-T, T, N=149):
    (Fixed q^-2: M_harm^-1 vs M_perp^-1 vs no-M^-1; also free alpha_q=1.722 fit on D only):
      D  (N=540): M_harm^-1=0.2105(-0.000) | M_perp^-1=0.2100(-0.000) | no-M^-1=0.2101(-0.000) | qfree(Mh/Mp)=0.2103/0.2098
      H  (N= 77): M_harm^-1=0.2367(-0.057) | M_perp^-1=0.2371(-0.056) | no-M^-1=0.2952(+0.088) | qfree(Mh/Mp)=0.2400/0.2402
      HT (N=  6): M_harm^-1=0.0579(+0.016) | M_perp^-1=0.1543(+0.137) | no-M^-1=0.1717(+0.169) | qfree(Mh/Mp)=0.0657/0.1692
      DT (N= 25): M_harm^-1=0.1666(-0.036) | M_perp^-1=0.1644(-0.018) | no-M^-1=0.1907(-0.098) | qfree(Mh/Mp)=0.1623/0.1614
      T  (N= 41): M_harm^-1=0.2419(+0.039) | M_perp^-1=0.2496(+0.059) | no-M^-1=0.2248(-0.063) | qfree(Mh/Mp)=0.2484/0.2563
  (c) Zero-Leakage Held-Out JET LOW VTC (N=16) & T_sep Ratio Check:
    Trained on N=673 (zero JET LOW VTC leakage): R_vtc=1.999
    Held-out JET LOW VTC (N=16): logRMSE=0.3138 (bias=-0.215) vs naive 1.67x D: logRMSE=0.7779 (bias=-0.737)
    JET D hi-n T_sep(VT/CC) / T_sep(HT) = 1.26x (Silva 2022 qualitative trend: higher edge T_e in VT)

[8] Minimum-Density Benchmarks (same 3 devices as TC-26; Table 1 not directly fitted):
  Delabie (2026) Table 1 (16 pts):
    De Lucca (2026) [fitted Kn=1.21, Kp=0.0213]: n_min logRMSE=0.199, P_min logRMSE=0.244
    Ryter n_min [quoted Delabie 2026]          : n_min logRMSE=0.199
    Empirical 2-br (Bp+Bt)                     : n_min logRMSE=0.319, P_min logRMSE=0.398
    M_3p (q95^-2, M_harm^-1)                   : n_min logRMSE=0.130, P_min logRMSE=0.273
    M_3p ((1+2q^2)^-1, M_harm^-1)              : n_min logRMSE=0.130, P_min logRMSE=0.272
    M_5p (free alpha_q, beta_h)                : n_min logRMSE=0.129, P_min logRMSE=0.274
    M_4p (q95^-2 + V5L)                        : n_min logRMSE=0.137, P_min logRMSE=0.250
  Solano (2023) Table 4 (8 JET HT H/D/DT/T pts, M_5p): n_min logRMSE=0.226, P_loss@nb logRMSE=0.206

[9] Inferred Effective Divertor Factor R_par,div Across All 14 Configurations (SEL482, M_3p q^-2):
  JET  MkII-HD  V5L        (n= 13): inferred R_par,div=0.53, within-cfg logRMSE=0.261
  AUG  DIV-IId  Xpthigh    (n=  9): inferred R_par,div=0.80, within-cfg logRMSE=0.110
  JET  MkII-HD  V5E        (n=  4): inferred R_par,div=0.83, within-cfg logRMSE=0.106
  AUG  DIV-IId  Xptin      (n=  4): inferred R_par,div=0.86, within-cfg logRMSE=0.093
  AUG  DIV-IId  STANDARD   (n= 74): inferred R_par,div=0.91, within-cfg logRMSE=0.109
  JET  MkII-HD  HT3R       (n=  3): inferred R_par,div=0.91, within-cfg logRMSE=0.066
  JET  MkII-HD  V5         (n=153): inferred R_par,div=0.97, within-cfg logRMSE=0.185
  AUG  DIV-IIc  STANDARD   (n= 15): inferred R_par,div=0.94, within-cfg logRMSE=0.112
  AUG  DIV-III  STANDARD   (n= 52): inferred R_par,div=0.95, within-cfg logRMSE=0.118
  AUG  DIV-IId  Xptref     (n=  8): inferred R_par,div=0.99, within-cfg logRMSE=0.122
  CMOD DIVNOSE  VERTPLT    (n= 59): inferred R_par,div=1.33, within-cfg logRMSE=0.249
  JET  MkII-HD  V5C        (n=  2): inferred R_par,div=1.30, within-cfg logRMSE=0.032
  JET  MkII-HD  CORNER     (n= 65): inferred R_par,div=1.91, within-cfg logRMSE=0.151
  JET  MkII-HD  VT         (n= 21): inferred R_par,div=2.30, within-cfg logRMSE=0.071

[10] Calibrated Parameters (200-Bootstrap 95% CIs) & Unvalidated ITER/SPARC Extrapolations:
  M_3p(q^-2) c_coll   =  22.228 (95% CI: [ 20.573,  23.862])
  M_3p(q^-2) c_gB     =  39.647 (95% CI: [ 34.971,  44.765])
  M_3p(q^-2) R_vtc    =   1.998 (95% CI: [  1.870,   2.132])
  M_3p(1+2q^2) params : c_coll=46.117, c_gB=39.472, R_vtc=2.013
  M_4p(q^-2) params   : c_coll=22.963, c_gB=39.217, R_vtc=1.958, R_v5l=0.520
  M_5p       c_coll   =  23.602 (95% CI: [ 14.824,  39.545])
  M_5p       c_gB     =  39.961 (95% CI: [ 35.248,  45.452])
  M_5p       R_vtc    =   1.992 (95% CI: [  1.820,   2.138])
  M_5p       alpha_q  =   2.097 (95% CI: [  1.735,   2.454])
  M_5p       beta_h   =   0.896 (95% CI: [  0.679,   1.075])
  M_6p joint mass CI  : beta_h=+0.905 [-0.251, +1.829], beta_p=-0.009 [-0.938, +1.178], P(beta_h>beta_p)=0.825
  Unvalidated illustrative extrapolations (M_5p, nominal inputs; NOT validation):
    ITER H (2.65T, 7.5MA, ne=0.3e20, HT-like) : P_LH= 54.6 MW (T_sep=119.1 eV) | n_min=0.32e20 m^-3, P_min= 54.3 MW
    ITER D (5.3T, 15MA, ne=0.5e20, HT-like)   : P_LH= 73.0 MW (T_sep=144.7 eV) | n_min=0.54e20 m^-3, P_min= 72.2 MW
    ITER D (5.3T, 15MA, ne=0.5e20, VT-like)   : P_LH= 90.7 MW (T_sep=159.3 eV) | n_min=0.43e20 m^-3, P_min= 86.8 MW
    ITER D (5.3T, 15MA, ne=1.0e20, HT-like)   : P_LH=122.1 MW (T_sep=115.8 eV) | n_min=0.54e20 m^-3, P_min= 72.2 MW
    ITER D (5.3T, 15MA, ne=1.0e20, VT-like)   : P_LH=191.8 MW (T_sep=147.1 eV) | n_min=0.43e20 m^-3, P_min= 86.8 MW
    ITER DT (5.3T, 15MA, ne=0.5e20, HT-like)  : P_LH= 52.7 MW (T_sep=122.3 eV) | n_min=0.48e20 m^-3, P_min= 52.5 MW
    ITER DT (5.3T, 15MA, ne=0.5e20, VT-like)  : P_LH= 71.8 MW (T_sep=140.5 eV) | n_min=0.38e20 m^-3, P_min= 63.2 MW
    ITER DT (5.3T, 15MA, ne=1.0e20, HT-like)  : P_LH=100.8 MW (T_sep=107.9 eV) | n_min=0.48e20 m^-3, P_min= 52.5 MW
    ITER DT (5.3T, 15MA, ne=1.0e20, VT-like)  : P_LH=157.9 MW (T_sep=138.6 eV) | n_min=0.38e20 m^-3, P_min= 63.2 MW
    SPARC DT (12.2T, 8.7MA, ne=2.0e20, HT)    : P_LH= 32.5 MW (T_sep=156.4 eV) | n_min=2.22e20 m^-3, P_min= 31.9 MW
    SPARC DT (12.2T, 8.7MA, ne=2.0e20, VT)    : P_LH= 39.3 MW (T_sep=175.3 eV) | n_min=1.77e20 m^-3, P_min= 38.4 MW

[11] Latent Diagnostics (M_5p; effective calibration variables) & Birkenmeier (2023) H-T Check:
  SEL482  : med T_sep= 58.1 eV, med Delta= 75.3 mm, med chi_eff=10.36 m^2/s
  LOW207  : med T_sep= 65.8 eV, med Delta= 59.3 mm, med chi_eff= 9.99 m^2/s
  AUG     : med T_sep= 52.7 eV, med Delta= 63.1 mm, med chi_eff= 8.79 m^2/s
  CMOD    : med T_sep= 70.8 eV, med Delta= 27.4 mm, med chi_eff= 5.16 m^2/s
  JET_HT  : med T_sep= 59.4 eV, med Delta= 82.2 mm, med chi_eff=10.95 m^2/s
  JET_VTC : med T_sep= 75.7 eV, med Delta= 89.9 mm, med chi_eff=17.20 m^2/s
  Pure-D-calibrated M_3p(q^-2) -> JET 1.8T V5 H-T (100094/95/102) vs D (100601/100842) & DT (99773):
    JPN  99773 DT (M_p=2.50, M_h=2.40, ne=2.98): PLTH=2.27 MW | M_h^-1=2.34 MW ( -2.9%) | M_p^-1=2.29 MW ( -0.9%) | T_sep=42.4 eV, chi=13.9
    JPN 100094 HT (M_p=1.24, M_h=1.09, ne=3.36): PLTH=5.63 MW | M_h^-1=5.75 MW ( -2.1%) | M_p^-1=5.36 MW ( +5.0%) | T_sep=54.0 eV, chi=24.7
    JPN 100094 HT (M_p=1.39, M_h=1.15, ne=3.56): PLTH=5.35 MW | M_h^-1=5.62 MW ( -4.8%) | M_p^-1=5.08 MW ( +5.4%) | T_sep=51.4 eV, chi=26.6
    JPN 100095 HT (M_p=1.52, M_h=1.21, ne=3.39): PLTH=4.99 MW | M_h^-1=4.97 MW ( +0.5%) | M_p^-1=4.39 MW (+13.7%) | T_sep=49.9 eV, chi=25.1
    JPN 100095 HT (M_p=1.84, M_h=1.39, ne=3.48): PLTH=4.30 MW | M_h^-1=4.34 MW ( -0.9%) | M_p^-1=3.72 MW (+15.6%) | T_sep=46.8 eV, chi=24.1
    JPN 100102 HT (M_p=1.96, M_h=1.47, ne=3.12): PLTH=3.80 MW | M_h^-1=3.62 MW ( +5.1%) | M_p^-1=3.10 MW (+22.7%) | T_sep=45.7 eV, chi=21.5
    JPN 100102 HT (M_p=2.50, M_h=2.01, ne=3.25): PLTH=3.19 MW | M_h^-1=2.82 MW (+12.9%) | M_p^-1=2.50 MW (+27.4%) | T_sep=42.6 eV, chi=17.2
    JPN 100601 D  (M_p=1.99, M_h=1.99, ne=3.05): PLTH=2.90 MW | M_h^-1=2.97 MW ( -2.5%) | M_p^-1=2.97 MW ( -2.5%) | T_sep=45.5 eV, chi=16.1
    JPN 100842 D  (M_p=2.00, M_h=2.00, ne=2.99): PLTH=2.97 MW | M_h^-1=2.99 MW ( -0.7%) | M_p^-1=2.99 MW ( -0.9%) | T_sep=44.6 eV, chi=16.7

ALL ASSERTIONS PASSED SUCCESSFULLY in 9.10 s.
```

## Sources

Every source listed below was directly downloaded, opened, and verified during this revision:

1. B. De Lucca, P. Ricci, B. Labit, D. Mancini, L. N. Stenger, and Z. Tecchiolli, *Theory for the Power Threshold of the L–H Transition in Tokamaks*, Phys. Rev. Lett. **137**, 205101 (2026), <https://doi.org/10.1103/rw25-wy15>, <https://arxiv.org/abs/2605.00624> (LaTeX source `main.tex` and PDF).
2. E. Delabie et al., *Empirical scaling of the L–H threshold power for metal wall tokamaks using a multi-device database*, Nucl. Fusion **66**, 036016 (2026), <https://doi.org/10.1088/1741-4326/ae39f2> (full paper PDF and unmodified 689-row ITPA TC-26 dataset `nfae39f2supp2.csv`).
3. M. Yoshida et al., *Transport and confinement physics: Chapter 2 of the special issue: on the path to tokamak burning plasma operation*, Nucl. Fusion **65**, 033001 (2025), <https://doi.org/10.1088/1741-4326/ad8ced> (Sec. 7.1–7.8).
4. T. Eich, P. Manz, and the ASDEX Upgrade Team, *The separatrix operational space of ASDEX Upgrade due to interchange-drift-Alfvén turbulence*, Nucl. Fusion **61**, 086017 (2021), <https://doi.org/10.1088/1741-4326/ac0412> (cited solely for Sec. 4.1 Eq. 9 two-point SOL conduction geometry and $f_{\rm sep} \approx 1/3$).
5. G. Birkenmeier et al., *The role of isotope mass and transport for H-mode access in tritium containing plasmas at JET with ITER-like wall*, Plasma Phys. Control. Fusion **65**, 054001 (2023), <https://doi.org/10.1088/1361-6587/acc423>.
6. G. Birkenmeier et al., *The power threshold of H-mode access in mixed hydrogen–tritium and pure tritium plasmas at JET with ITER-like wall*, Nucl. Fusion **62**, 086005 (2022), <https://doi.org/10.1088/1741-4326/ac6d6b>.
7. E. R. Solano et al., *L-H transition studies in tritium and deuterium–tritium campaigns at JET with Be wall and W divertor*, Nucl. Fusion **63**, 112011 (2023), <https://doi.org/10.1088/1741-4326/acee12>.
8. C. Silva et al., *Effect of the divertor configuration on the JET edge radial electric field*, Nucl. Fusion **62**, 126057 (2022), <https://doi.org/10.1088/1741-4326/ac97f4>.

*(Note: The ITPA 2008 Martin scaling and the Ryter $n_{e,\min}$ scaling evaluated in `verify.py` are taken strictly from the formulas quoted in Delabie et al. 2026, Yoshida et al. 2025, and De Lucca et al. 2026.)*

## Comparison with known results

- **Earlier Physics Commons submissions**: **`0`** earlier submissions exist for `PC-003150` (GitHub Issue #11424 is the sole issue for `[PC-3150]`).

### 1. Full Two-Branch Comparison (`ALL689`, `LOW207` — Two-Branch Models Only)

High-density-only scalings (`ITPA 2008`, `TC-26(Bt)`, `TC-26(Bpol)`, `De Lucca Eq. Pd`) are excluded from this full-database table so that only two-branch models are compared apples-to-apples.

| Two-Branch Model | Fitted $k$ | ALL ($N=689$) log-RMSE | ALL rel-RMSE | ALL $R^2$ | LOW ($N=207$) log-RMSE | Mean LODO log-RMSE | Table 1 $n_{e,\min}$ / $P_{\min}$ log-RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| De Lucca et al. (2026) 2-br (`Pd + PI`) | 2 | 0.2951 | 0.3254 | 0.811 | 0.2836 | 0.3039 | 0.199* / 0.244* |
| De Lucca et al. (2026) 2-br (`Pd + Pmu_sh`) | 2 | 0.3216 | 0.3614 | 0.775 | 0.3030 | — | — |
| Empirical 2-br power law (`Bt`) | 9 | 0.2616 | 0.3200 | 0.851 | 0.3530 | — | — |
| Empirical 2-br power law (`Bpol hi + Bt lo`) | 9 | 0.2424 | 0.2872 | 0.872 | 0.3306 | 0.3710 | 0.319 / 0.398 |
| `M_noemp` (structural core + $\mathcal{R}_{\rm vtc}$, no emp. $q/M$ in $\chi_{\rm coll}$) | 3 | 0.2375 | 0.2559 | 0.877 | 0.2733 | 0.2747 | 0.111 / 0.280 |
| **`M_3p(q^-2)`** (fixed empirical $q_{95}^{-2} M_{\rm harm}^{-1}$) | 3 | **0.2119** | **0.2213** | **0.902** | **0.2647** | **0.2379**† | **0.130** / 0.273 |
| **`M_3p(1+2q^2)`** (previous fixed form, $(1+2q_{95}^2)^{-1} M_{\rm harm}^{-1}$) | 3 | 0.2120 | 0.2216 | 0.902 | 0.2649 | 0.2382† | 0.130 / 0.272 |
| **`M_5p`** (free empirical $q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$) | 5 | **0.2118** | **0.2206** | **0.903** | **0.2647** | **0.2710**‡ | **0.129** / 0.274 |
| `M_4p(q^-2)` (3-class divertor, + `V5L`) | 4 | 0.2078 | 0.2182 | 0.906 | 0.2643 | — | 0.137 / 0.250 |

*\*De Lucca Table 1 values use published $K_n = 1.21$ and $K_P = 0.0213$ fitted to Table 1; refitting `Pd + PI` on TC-26 gives `0.208 / 0.324`. †Conditional parameter-transfer LODO (functional form selected on the same 689 points). ‡Nested-fold LODO refitting $(\alpha_q, \beta_h)$ inside each training fold (`M_qfree` refitting $\alpha_q$ only: `0.2537`).*

### 2. High-Density Branch Apples-to-Apples Comparison (`SEL482` and `SEL481` Only)

| Model | Fitted $k$ | `SEL482` log-RMSE | `SEL482` rel-RMSE | `SEL481` log-RMSE | `SEL481` rel-RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| ITPA 2008 (`2/M`, quoted in Delabie 2026) | 4 | 0.3557 | 0.3124 | 0.3560 | 0.3127 |
| De Lucca et al. (2026) Eq. (`Pd`), pub ($K_\nu=0.325$) | 1 | 0.3749 | 0.3882 | 0.3753 | 0.3886 |
| De Lucca et al. (2026) Eq. (`Pd`), TC-26 refit | 1 | 0.3446 | 0.4459 | 0.3449 | 0.4465 |
| Delabie et al. (2026) `TC-26(Bt)` [Table 4] | 5 | 0.2073 | 0.2407 | 0.2071 | 0.2405 |
| **Delabie et al. (2026) `TC-26(Bpol)` [Table 4]** | **5** | **0.1722** | 0.1873 | **0.1713** | 0.1860 |
| `M_3p(q^-2)` (fitted on ALL689) | 3 | 0.1847 | 0.1822 | 0.1840 | 0.1810 |
| `M_3p(1+2q^2)` (fitted on ALL689) | 3 | 0.1846 | 0.1822 | 0.1839 | 0.1810 |
| `M_5p` (free $\alpha_q, \beta_h$, fitted on ALL689) | 5 | 0.1845 | **0.1813** | 0.1837 | **0.1800** |
| `M_3p(q^-2)` (fitted on SEL only) | 3 | 0.1769 | 0.1825 | 0.1756 | 0.1806 |
| `M_4p(q^-2)` (+ `V5L`, fitted on ALL689) | 4 | 0.1781 | 0.1770 | 0.1773 | 0.1758 |

### 3. Summary of Strengths and Limitations Relative to Published Baselines

1. **Vs. De Lucca et al. (2026, PRL 137, 205101):** Reduces full-database two-branch `log-RMSE` by **28.2%** (`0.2951` $\to$ `0.2118` in `M_5p`; `0.2375` already in `M_noemp` without empirical $q/M$ diffusivity factors), improves LODO parameter transfer (`0.2379` fixed / `0.2710` nested-fold free vs `0.3039`), and improves Table 1 `n_min log-RMSE` from `0.199` to `0.129`–`0.130`. Even penalizing effective model complexity up to $k_{\rm eff} = 10$ to reflect post-selection and structural choices, the log-likelihood improvement remains large ($\Delta\text{BIC}(k_{\rm eff}=10) = -404.9$, vs nominal $\Delta\text{BIC}(k=5) = -437.6$ and $\Delta\text{BIC}(k=3) = -449.5$). However, Table 1 `P_min log-RMSE` (`0.273`–`0.274`) is **worse** than De Lucca's published formula (`0.244`), and the $q_{95}^{-\alpha_q}$ and $M_{\rm harm}^{-\beta_h}$ diffusivity factors are empirical rather than first-principles derivations.
2. **Vs. Delabie et al. (2026, NF 66, 036016):** Directly extends coverage to the low-density branch (`LOW207 log-RMSE = 0.2647` vs `0.3306` for a 9-parameter empirical two-branch power law) and to $n_{e,\min}$ (`0.129`–`0.130` vs `0.199` for Ryter). On the high-density branch alone (`SEL482`/`SEL481`), `M_5p` and `M_3p` beat `TC-26(Bt)` on both metrics and achieve slightly lower `rel-RMSE` than `TC-26(Bpol)` (`0.1813`–`0.1822` vs `0.1873`), **but `TC-26(Bpol)` remains better on `log-RMSE` (`0.1722` vs `0.1845`–`0.1847`)**. On core-radiation-subtracted $P_{\rm sep}$ (`SEL450`), `M_5p` / `M_3p` improve over Delabie Eq. (6) `TC-26(Bt, Psep)` (`log-RMSE 0.2114`–`0.2116` vs `0.2389`, `rel-RMSE 0.2112`–`0.2115` vs `0.2773`), while a high-$n$-only `TC-26(Bpol, Psep)` refit achieves `log-RMSE = 0.2005` (`rel-RMSE = 0.2199`).
3. **Vs. Birkenmeier et al. (2023) & Yoshida et al. (2025, Sec. 7.8):** Incorporating the empirical $M_{\rm harm}^{-\beta_h}$ closure reproduces the matched-$A_{\rm eff}$ H–T vs D/D–T power elevation at invariant $T_{\rm sep}$ across the 6 JET H–T points (`0.0579` vs `0.1543` in pure-D-calibrated transfer), while leaving open a first-principles turbulence derivation, the AUG H–D plateau, predictive geometric determination of $\mathcal{R}_{\parallel,\rm div}$, and validation on external devices beyond AUG, C-Mod, and JET-ILW.
