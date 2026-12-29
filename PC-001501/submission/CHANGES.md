# Summary of Revisions Addressing Reviewer Requests on Issue #11664 (PC-001501)

This document records every change made in [SOLUTION.md](file:///workspace/submission/PC-001501/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-001501/verify.py) in response to the three numbered reviewer requests on `OpenRSI-Foundation/physics-commons` Issue `#11664` (`pc-intake:revision-1`), together with additional internal mathematical and numerical improvements uncovered during the primary-source audit.

---

## Reviewer Request 1: Supply the missing $\mathcal{O}(\epsilon^0)$ finite pieces of the master formula (or withdraw completeness claims), extend Eq. (4.5) by one order in $\epsilon$, and evaluate dipole terms through $\mathcal{O}(\epsilon^0)$ in `verify.py`

### What changed in `SOLUTION.md`
1. **Explicit resolution of $D_I^{\mathrm{fin,massive}}$ (Sec. 6.3, Eq. (6.9))**:
   - *Old*: Sec. 6.3 described $D_I^{\mathrm{fin,massive}}$ only in words ("plus the diagonal massive-quark self-eikonal and $\gamma_Q^{(1)}$ finite terms on $\mathcal{H}_m$") with no formula, and simultaneously wrote Catani's $+K\mathbf{I}_T^{(0)} + \beta_0^{\mathrm{NSC}}\mathbf{I}_T^{(1)}$ inside $\mathbf{I}_{\mathrm{cc}}^{\mathrm{fin,massive}}$ alongside Becher–Neubert $P_{\{a,b\}}$ (which would double-count $\beta_0$ and $K = \frac{1}{4}\gamma_{\mathrm{cusp}}^{(1)}$), while omitting the partition-dependent operator $\mathbf{I}_{\mathcal{W}}^{\mathrm{fin,massive}}$.
   - *New*: Sec. 6.3 (Eqs. (6.8)–(6.10)) formulates the elastic double-unresolved master formula cleanly in the **Becher–Neubert minimal-pole $\mathbf{Z}$ scheme** ($\mathbf{Z}^{(1)}, \mathbf{Z}^{(2)}$ pure poles in $\epsilon$):
     - $\mathbf{I}_{\mathrm{quart}}^{\mathrm{fin,massive}} \equiv \frac{1}{2}\big(\mathbf{I}_T^{(0),\mathrm{massive,BN}}\big)^2$ (Catani $+K, \beta_0$ double-counting removed);
     - **Explicit formula $D_I^{\mathrm{fin,massive}} \equiv 0$ identically** (Eq. (6.9)): massive legs have zero collinear counterterms (dead-cone), minimal-pole $\mathbf{Z}^{(2)}$ has zero $\mathcal{O}(\epsilon^0)$ component, and all massive self-eikonals and $\gamma_Q^{(0),(1)}$ terms are already folded into $\mathbf{I}_{\mathrm{quart}}^{\mathrm{fin,massive}}$ and $\mathbf{I}_{\mathrm{dip}}^{\mathrm{fin,massive}} = \sum_{a<b} P_{\{a,b\}}^{(0)}(\mathbf{T}_a\cdot\mathbf{T}_b)$ via $\mathbf{T}_I^2 = -\sum_{b\neq I}\mathbf{T}_I\cdot\mathbf{T}_b$ (confirmed on $H\to b\bar{b}$ in Module 3c); for $j\in\mathcal{H}_0$, $D_j^{\mathrm{fin,BN}} \equiv [\mathbf{C}_j^{\mathrm{coll}}(\epsilon) - \mathbf{T}_j^2 U_j^{\mathrm{sing}}(\epsilon)]_{\epsilon^0}$;
     - Restores the partition-dependent operator $\mathbf{I}_{\mathcal{W}}^{\mathrm{fin,massive}}$ (Eq. (6.10), outer sum over $i\in\mathcal{H}_0$, inner soft eikonal sum over all $k,l\in\mathcal{H}_0\cup\mathcal{H}_m$).
   - **Transparent scope for tree-level double-soft $\mathcal{O}(\epsilon^0)$ inputs**: Explicitly states in `## Result`, `## Claim`, and Sec. 6.3 that while every operator constructed in this work is given and evaluated through $\mathcal{O}(\epsilon^0)$, the $\mathcal{O}(\epsilon^0)$ finite parts of the isolated tree-level double-soft integrals (`RR_SS`) for arbitrary non-back-to-back $(m,m)$ and $(m,0)$ angles are supplied as external inputs from the published libraries of `arXiv:2504.20977` and `arXiv:2510.04778` (benchmarked in Modules 3c and 4c).
2. **Exact $\mathcal{O}(\epsilon^1)$ expansion of Eq. (4.5) for $(m,0)$ 1-loop soft-current dipole (Sec. 4.1, Eqs. (4.5a)–(4.5b))**:
   - *Old*: Eq. (4.5) stopped at $\mathcal{O}(\epsilon^0)$ inside the bracket (yielding only $1/\epsilon$ after multiplying by $-1/(2\epsilon)$) and omitted $R_{Ij}^{(2)}(\alpha_I=0)$.
   - *New*: Derived and verified $R_{Ij}^{(2)}(\alpha_I=0) = -\frac{39}{16}\zeta_4 = -\frac{13}{480}\pi^4$ (matching `arXiv:1107.4384` Eqs. (310)–(314) and the all-orders massless Catani–Grazzini formula to `0.00e+00` in Module 1e), wrote both Term A (Eq. (4.5a)) and Term B (Eq. (4.5b)) explicitly through $\mathcal{O}(\epsilon^1)$ inside $\mathcal{D}_{\{I,j\}}(\epsilon)$ (yielding exact $\mathcal{O}(\epsilon^0)$ in $I_{\mathrm{RV,soft}}^{\mathrm{dip},\{I,j\}}$), and extended the universal energy-ordering constants $\delta_g(\epsilon), \delta_q(\epsilon)$ in Eqs. (5.2)–(5.3) through $\mathcal{O}(\epsilon^2)$ (required for the $\mathcal{O}(\epsilon^0)$ part of $\mathbf{I}_{\mathrm{EO}}^{(m,0)}$).
3. **Exact $\mathcal{O}(\epsilon^1)$ expansion of $(m,m)$ 1-loop soft-current bracket (Sec. 4.1, Eq. (4.2))**:
   - Included $R_{IJ}^{(1)}$ and $\frac{1}{6}L_{\mathrm{tot}}^3 + \frac{1}{2}L_{\mathrm{tot}}^2 R_{IJ}^{(-1)} + L_{\mathrm{tot}} R_{IJ}^{(0)}$ explicitly in $\mathcal{D}_{\{I,J\}}(\epsilon)$ through $\mathcal{O}(\epsilon^1)$ (giving $I_{\mathrm{RV,soft}}^{\mathrm{dip},\{I,J\}}$ through $\mathcal{O}(\epsilon^0)$).

### What changed in `verify.py` (old vs. new numbers)
- Upgraded Laurent series engine from `PMAX = 3` to `PMAX = 4` (including exact $\zeta_4$ coefficients in `s_inv_cGamma`, `s_gam_ratio_NLO`, `s_gam_ratio_SS`, `ang_I1_n`, `ang_I10`, `ang_I00`), upgraded `DELTA_G`/`DELTA_Q` to $\mathcal{O}(\epsilon^2)$ (verified by direct 2D quadrature in **Module 1e**: `err_g = 4.96e-08`, `err_q = 5.55e-17`, and `R_Ij^(2)(0)` diff `= 0.00e+00`).
- **Module 1d (new)**: Benchmarks general `RV_soft_mm_dipole` through $\mathcal{O}(\epsilon^0)$ against `arXiv:1911.11524` Sec. D.3 Eq. (D.41) ($\mathcal{R}_1^{(-3)..(0)}$):
  - Ours: `(5.52628705, 35.39235345, 111.99267797, 245.65462182)` vs published `(5.52628705, 35.39235345, 111.99267797, 245.65462181)` (`rel_err = 5.30e-15, 1.75e-13, 3.12e-12, 3.73e-11`).
- **Module 3c (new)**: Evaluates complete $\mathcal{O}(\epsilon^0)$ $(m,m)$ dipole finite remainders $P_{\{I,J\}}^{(0)}$ and checks exact $\partial P^{(0)}/\partial L_{\max}$ RG/cutoff evolution (previously evaluated only through $1/\epsilon$):
  - $H\to b\bar{b}$ (`1911.11524` Tab. 1 + Eq. (D.41), $L_{\max}=0$): $P_{nl}^{(0)} = -89.4747$, $P_{C_A}^{(0)} = +160.5960$ (poles $\le 2.99\times 10^{-5}$).
  - `2510.04778` Tab. 1 $(16,16,16)$: $P_{nl}^{(0)} = -2.740577$ (`dP/dLmax err = 9.41e-13`), $P_{C_A}^{(0)} = -6.181882$ (`6.52e-10`).
  - `2510.04778` Tab. 2 $(9,16,23)$: $P_{nl}^{(0)} = -1.975775$ (`2.17e-12`), $P_{C_A}^{(0)} = -6.268037$ (`4.94e-10`).
- **Module 4b & 4c (new)**:
  - **Module 4b**: Independent 1D `scipy.integrate.quad` benchmark of Eq. (4.5) $\mathcal{O}(\epsilon^0)$ `RV_soft_m0_dipole` as $\beta_I \to 0$: `-10.74736219` vs `-10.74736198` (`max_err = 2.08e-07` across $\epsilon^{-4}\dots\epsilon^0$).
  - **Module 4c**: Evaluates complete $\mathcal{O}(\epsilon^0)$ $(m,0)$ dipole remainders $P_{\{I,j\}}^{(0)}$ at all 4 Table 1 benchmark points of `2504.20977` ($(0.1,+0.2)$: $+1.548114, +21.360555$; $(0.9,+0.1)$: $-5.187184, +36.593103$; $(0.8,+0.9)$: $+7.079236, +11.665376$; $(0.8,-0.9)$: $-4.741024, +29.496475$) and checks exact $\partial P^{(0)}/\partial L_{\max}$ evolution at $(0.9,0.1)$ (`err_nl = 8.89e-09`, `err_CA = 2.23e-08`).

---

## Reviewer Request 2: Correct the statement that the massive finite remainder smoothly recovers the massless one as $m \to 0$

### What changed in `SOLUTION.md`
- *Old*: Claimed in `## Result` (item 4) and `## Comparison with known results` (item 1) that the massive finite-remainder master formula smoothly recovers the massless NSC finite remainder as $m_I \to 0$, based solely on Module 7's test of $\mathbf{I}_{\mathrm{tri}}^{\mathrm{fin,massive}}$.
- *New*: Withdrew that general claim everywhere and added **Sec. 3.2 (Exact Small-Mass ($m_I \to 0$) Behavior: Quasi-Collinear Color-Diagonal Mass Logarithms)**, deriving and proving Eq. (3.4):
  $$\mathbf{I}_T^{(0),\mathrm{massive,BN}}(\{m_I\}) - \mathbf{I}_T^{(0),\mathrm{massless,BN}}\Big|_{\text{no }I_{C,\mathcal{H}_m}^{(0)}} = \sum_{I\in\mathcal{H}_m}\mathbf{T}_I^2\left[-2\ln^2\!\left(\frac{\mu E_I}{m_I E_{\max}}\right) + 2\ln\!\left(\frac{\mu E_I}{m_I E_{\max}}\right) - \frac{\pi^2}{12}\right]\mathbf{1} + \mathcal{O}\!\left(\frac{m_I^2}{E_I^2}\ln^2\frac{E_I}{m_I}\right).$$
  This explains the physics accurately (paralleling Becher–Neubert `arXiv:0904.1021` Eqs. (251)–(264)): because massive legs carry no collinear subtraction $C_{I\mathfrak{m}}$ (dead-cone), $\mathbf{I}_T^{(0),\mathrm{massive,BN}}$ grows logarithmically as $m_I\to 0$ via strictly **color-diagonal** quasi-collinear mass logarithms, while its off-diagonal (color-correlated) entries and the 3-parton tripole $\mathbf{I}_{\mathrm{tri}}^{\mathrm{fin,massive}}$ (which forbids $\propto\mathbf{T}_I^2$ single-leg logs by antisymmetry + color conservation, with $F_1^{(2)}, f_2^{(2)} = \mathcal{O}(m^4/s^2)$) converge smoothly.

### What changed in `verify.py` (old vs. new numbers)
- **Module 7a (new)** tests $\mathbf{I}_T^{\mathrm{massive}}(\epsilon)$ on $q\bar{q}\to t\bar{t}$ ($E_t=5, \theta_t=1.05, E_{\max}=1.3, \mu=2.1$; massless reference $\|\mathbf{I}_T^{(0)}\|=14.4258$, $\|\text{off}\|=5.5326$) across $m_t = 2.5, 1.0, 0.3, 0.1, 0.03, 0.01$ (also cross-checked directly against Module 2's quadrature routines at $m_t=1.0, 0.3, 0.1$ to $\le 3.31\times 10^{-8}$):
  - Poles vanish at every $m_t$: $\|\mathbf{I}_T^{(-2)}, \mathbf{I}_T^{(-1)}\| \le 1.4\times 10^{-14}$;
  - $\|\mathbf{I}_T^{(0),\mathrm{massive}}\|$ grows monotonically: `14.7105, 32.8328, 73.4047, 128.8575, 210.4473, 303.9774` (directly reproducing the reviewer's `~33, 73, 129` at $m_t = 1.0, 0.3, 0.1$);
  - Off-diagonal norm converges smoothly: `6.0549 -> 5.8257 -> 5.5852 -> 5.5411 -> 5.5336 -> 5.5327` (vs `5.5326`);
  - Subtracting the exact diagonal mass-log term $\mathbf{\Delta}_{\mathrm{mass}}^{(1)}$ recovers the massless limit quadratically: `4.577 -> 1.305 -> 1.913e-01 -> 2.891e-02 -> 3.360e-03 -> 4.502e-04`.
- **Module 7b** retains the 3-parton tripole $m_t\to 0$ check (`+20.8029 -> +14.7404 -> +12.5123 -> +12.2069 -> +12.1609 -> +12.1551`, rel diff at $m_t=0.03$: `4.83e-04`, old `4.67e-04`) in explicit contrast with Module 7a.

---

## Reviewer Request 3: Credit `arXiv:1911.11524` Sec. D.3 properly (do not claim "first integration for $(m,m)$ dipoles"), and either supply analytic proofs for Theorems 1 and 2 or describe them honestly as numerical checks

### What changed in `SOLUTION.md`
1. **Proper credit to Behring & Bizoń (`arXiv:1911.11524`, Sec. D.3)**:
   - *Old*: `## Result` item 2 and Sec. 4 heading claimed *"First NSC integration of the massive one-loop soft-gluon current"* including $(m,m)$ dipoles.
   - *New*: Withdrew that priority claim everywhere (`## Result`, `## Which open part`, Sec. 4, `## Comparison with known results`), explicitly crediting `arXiv:1911.11524` Sec. D.3 (`anc/single-soft-1loop.m`, Eq. (D.41)) for the analytic equal-mass back-to-back $b\bar{b}$ NSC integration of the massive one-loop soft function, stating accurately that our work generalizes it to arbitrary unequal-velocity, non-back-to-back $(m,m)$ dipoles, $(m,0)$ dipoles, and all four 3-parton tripole topologies, and directly benchmarking against Eq. (D.41) through $\mathcal{O}(\epsilon^0)$ in Module 1d.
2. **Replacing overclaimed "Theorems 1 and 2" with explicit analytic proofs vs. clearly labeled numerical checks**:
   - *Old*: Labeled all dipole and tripole pole cancellations (including $1/\epsilon$) as "Theorem 1" and "Theorem 2" without analytic proofs of the $1/\epsilon$ cancellations.
   - *New*: Strictly separates what is **analytically proved** from what is **numerically verified at the tested kinematic points**:
     - **Proposition 1 (Analytic Proof, Sec. 3.1)**: Complete analytic proof of NLO $\mathbf{I}_T^{\mathrm{massive,BN}}(\epsilon)$ and NNLO quartic $\frac{1}{2}(\mathbf{I}_T^{\mathrm{massive,BN}})^2$ finiteness for arbitrary $(N_0, N_m)$.
     - **Proposition 2 (Analytic Proofs + Collapse Lemma, Sec. 6.1)**: Complete term-by-term analytic proofs of (i) $(m,m)$ $T_R n_l$ at $1/\epsilon^2$ and $C_A$ at $1/\epsilon^3$; (ii) **all** $(m,0)$ $T_R n_l$ poles ($1/\epsilon^3, 1/\epsilon^2, 1/\epsilon$) cancelling every $(\beta_I, \cos\theta_{Ij})$ term (including $\mathrm{Li}_2(d_1)+\mathrm{Li}_2(d_2)$ and $L_{xm}/\beta_I$) identically to exact closed-form $U_j^{T_R n_l}$ (Eq. (6.2), verified in Module 4a to `4.44e-16`); (iii) $(m,0)$ $C_A$ at $1/\epsilon^4$ and $1/\epsilon^3$; and (iv) the exact Color-Conservation Dipole Collapse Lemma (Eq. (6.3)). Explicitly labels the remaining quadrature-evaluated dipole poles—$(m,m)$ $T_R n_l$ at $1/\epsilon$, $(m,m)$ $C_A$ at $1/\epsilon^2, 1/\epsilon$, and $(m,0)$ $C_A$ at $1/\epsilon^2, 1/\epsilon$—as **numerical verifications at the tested kinematic points** (Modules 3b, 4c, 5).
     - **Proposition 3 (Analytic Proof of $1/\epsilon^3$ and $1/\epsilon^2$ Tripole Cancellation, Sec. 6.2)**: Complete analytic proof that **every $1/\epsilon^3$ and $1/\epsilon^2$ tripole pole** vanishes identically across arbitrary $(N_0, N_m)$ and arbitrary $SU(N_c)$ color-singlet states (simultaneously cancelling massless Glauber and massive Coulomb $1/v_{ij}$ phases via $\lambda_{ij}^{\mathrm{eff}} + \mathcal{I}_{ij}^{(-1),\mathrm{CM}} = 2 - \delta_{i\in\mathrm{in}} - \delta_{j\in\mathrm{in}}$, $i\leftrightarrow j$ symmetry of $\mathcal{I}_{ij}^{(0),\mathrm{CM}}(\hat{n}_k)$, and $\sum_k F^{(kij)} = 0$). Explicitly labels the **$1/\epsilon$ tripole cancellation** (including FNPY $F_1^{(2)}, f_2^{(2)}$) as a **numerical verification at the tested kinematic points** across the 6 QCD processes and $(\mu, E_{\max})$ test in Module 6.

---

## Additional Internal Rigor & Numerical Improvements

1. **Two algebraic typographical fixes in `SOLUTION.md` Sec. 1**:
   - Table 1: Corrected $(F^{(kij)})^\dagger = +F^{(kij)}$ (**Hermitian**, with $i F^{(kij)}$ anti-Hermitian; previously misstated as anti-Hermitian).
   - Eq. (1.1): Corrected the color-commutator sign from $+4i$ to **$-4i$** (verified to `1.85e-14` in Module 1a).
2. **Opened-sources-only audit in `## Sources`**:
   - Removed all comparative citations that were not opened from primary sources (`arXiv:0907.4791`, `arXiv:1408.2500`, and former item 16); every one of the 15 arXiv papers plus Issue `#11664` now listed in `## Sources` was directly downloaded, opened, and audited.
3. **Numerical accuracy upgrades in `verify.py`** (cancellation-free degree-7 endpoint clustering `_poly7_grid`, `log1p`-based `ang_I10`, cancellation-free `r_timelike` and `I_MM_*_analytic`, and explicit `rel(e^-3)` tracking in Module 6):
   - Module 1a `I^(1)_(1,1)` error: `8.58e-15` $\to$ `3.05e-16`.
   - Module 3b $(m,m)$ pole cancellation: $T_R n_l$ `6.04e-11` $\to$ `9.41e-15`; $C_A$ `3.34e-08` $\to$ `1.60e-10`.
   - Module 4c $(m,0)$ pole match: $T_R n_l$ `1.28e-09` $\to$ `8.54e-13`; $C_A$ `4.78e-08` $\to$ `5.30e-10`.
   - Module 5 full-color matrix dipole collapse relative error: `2.69e-09..8.19e-09` $\to$ `1.22e-11..3.66e-11`.
   - Module 6 tripole cancellation: added explicit `rel(e^-3)` (`4.67e-17..3.80e-15`); $q\bar{q}\to t\bar{t}, gg\to t\bar{t}, q\bar{q}\to t\bar{t}b\bar{b}$ `rel(e^-1)` improved from `6.71e-11..7.20e-11` $\to$ `2.15e-13..2.32e-13`.
   - Total runtime: `22.90 s` (old, poles only) $\to$ `33.13 s` (new, with full $\mathcal{O}(\epsilon^0)$ evaluations, `PMAX=4`, 1D `quad` benchmark, Eq. (D.41) benchmark, $\partial P^{(0)}/\partial L_{\max}$ checks, and Module 7a small-mass scan), well under the 5-minute limit with exit code 0 and zero warnings under `-W error`.
