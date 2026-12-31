# Changes in Revision Round 1 (GitHub Issue #11844 — PC-000029)

This document summarizes every change made in response to the Revision Round 1 reviewer comments on [OpenRSI-Foundation/physics-commons#11844](https://github.com/OpenRSI-Foundation/physics-commons/issues/11844).

---

## Response to Reviewer Request 1: Credit Townsend (1984) / Hertog (`gr-qc/0608075`) and Restate Theorem 1 Precisely

**Reviewer request:**
> "Please credit the earlier statement of the single-scalar equivalence and restate Theorem 1 accordingly: Hertog (arXiv:gr-qc/0608075, listed in your Sources) reports that Townsend (Phys. Lett. B 148 (1984) 55) showed a single-scalar potential admits a positive-energy theorem if and only if it can be written through a superpotential, so please say exactly what your Theorem 1 adds under your hypotheses (for example a proof of necessity, the weak C^1 form, or the explicit negative-mass data) and stop presenting the equivalence itself as new."

**Changes made:**
1. **Prominent attribution throughout `SOLUTION.md`, `README.md`, and `verify.py`:**
   - Added primary citations to **P. K. Townsend**, Phys. Lett. B **148** (1984) 55–59, **W. Boucher**, Nucl. Phys. B **242** (1984) 282–296, **K. Skenderis & P. K. Townsend** (`hep-th/9909070`), **A. J. Amsel, T. Hertog, S. Hollands & D. Marolf** (`hep-th/0701038`), **T. Faulkner, G. T. Horowitz & M. M. Roberts** (`arXiv:1006.2387`), and **B. Elder, A. Joyce, J. Khoury & A. J. Tolley** (`arXiv:1405.7696`) in `## Sources`, `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`.
   - Explicitly cited **Hertog (`gr-qc/0608075`, Sec. 2–3)** (and `hep-th/9909070`, Sec. 1) as reporting Townsend's (1984) single-scalar PET $\iff$ superpotential characterization and Hertog's use of the maximal ODE integration $P' = \frac{1}{\sqrt{d-2}}\sqrt{V + (d-1)P^2}$ and $P'(\phi_0) = 0$ to identify critical double-well potentials.
   - Cited **Folkestad (`arXiv:2502.01723`, Sec. 3)** explicitly noting that a proof of necessity had remained absent from the literature.
2. **Removed all claims that the single-scalar equivalence itself is new and restated Theorem 1:**
   - Retitled Theorem 1 from *"Exact 1-Scalar Equivalence: PET $\iff$ Global $C^1$ Weak Fake Superpotential"* to **"Constructive Necessity Proof, $C^1$ Weak Fake Superpotential Form, and Explicit Negative-Mass Data"** and added an explicit *"Prior literature and exact scope of our additions"* paragraph immediately preceding its statement.
   - Explicitly enumerated the four specific additions Theorem 1 contributes under our $C^2$ bounded-below double-well hypotheses with standard Dirichlet BCs:
     1. A self-contained **constructive necessity proof** $(1) \implies (2)$ requiring only the *compactly supported*, everywhere-regular ($F > 0$), spherical time-symmetric PET (and no supersymmetry or analyticity);
     2. Explicit regularity via the **global $C^1$ weak fake superpotential** form ($C^2$ at $\phi_1$ by contraction mapping under $V \in C^2$, with flat extension $P \equiv \sqrt{V_0}$ on $(-\infty, \phi_0]$ at exact criticality);
     3. **Explicit smooth, compactly supported, regular ($F > 0$) negative-mass initial data** $M[\phi_R] = -c R^3 + O(R) \to -\infty$ whenever $P_+$ folds before reaching $\phi_0$;
     4. Exact **analytic equivalence with HHM's scale-invariant functional** (`gr-qc/0307102`), rigorously proving Hertog's numerical observation (`gr-qc/0608075` fn. 7).
   - Also tightened Corollary 1.1 wording so that Garfinkle's (`gr-qc/0403078`) exponent $\beta = (\sqrt{409}-3)/2$ is credited to Garfinkle and described as being *identified* with $-\Delta_-(\phi_0)$ via the BPS first integral (rather than presented as newly computed).
3. **Eliminated GitHub issue section truncation and tightened theorem/citation precision:**
   - Tightened `## Result` to 3,159 chars body (< 3,200; GitHub limit 3,500), `## Which open part` to 1,338 chars body (< 1,500), and `## Comparison with known results` to 2,156 chars body (< 2,400; GitHub limit 2,500), and placed `partial result` cleanly on line 1 of `## Claim`.
   - Clarified Theorem 3 in `## Result` so the unconditional spherical exclusion of boundary-reaching spacelike crunches (a) and event-horizon PI (b) are cleanly separated from the conditional closure (c) of non-spacelike corner breakdowns at $p_* = (V_*, V_*)$.
   - Removed three uncited entries from `## Sources` (`gr-qc/0402045`, `gr-qc/0406070`, `hep-th/0409160`) and verified every cited theorem, proposition, equation, and footnote number directly against primary arXiv sources (`gr-qc/0608075` fn. 7, `gr-qc/0307102` Eq. (8), `gr-qc/0403078` Eq. (13), `gr-qc/0403033` Props. 2.1–2.2 / Theorems 3.1 & 5.1 / Sec. 5–6, `arXiv:2611.21722` Sec. 3.3, `arXiv:1103.0712` Prop. 8.2).

---

## Response to Reviewer Request 2: Fix `verify.py` in Fresh NumPy 2.2.6 / SciPy 1.15.3 and State Exact Versions

**Reviewer request:**
> "Please make verify.py run to completion in a fresh environment and state the versions you used: with Python 3.10.19, NumPy 2.2.6 and SciPy 1.15.3, check 1 stops at the alpha = 45.9270 shooting integration (DOP853 step size underflows before phi reaches phi_1), and check 3, run separately with alpha_c = 45.92718950444761, fails its assertion although it passes with alpha_c lowered by 1e-8 (checks 2 and 4 pass when run separately)."

**Root-cause diagnosis and fixes:**
1. **Check 1 (`alpha = 45.9270` DOP853 step-size underflow):**
   - *Root cause:* In the previous `verify.py`, `shoot_hhm_ode` integrated Garfinkle's differentiated 3rd-order ODE, which divides by `denom = V * dp + Vp`. At the inflection point $\phi \approx 0.469593$ just past the barrier, **both** $\ddot\phi = 0$ and `V * dp + Vp = 0` vanish simultaneously (a removable $0/0$ pole). Moreover, for $\alpha = 45.9270 < \alpha_c$, the true HHM variational solution **undershoots** $\phi_1$ (reaches a turning point $p = 0$ at $\phi_{\max} \approx \phi_1 - 4.25 \times 10^{-4}$ with $\rho_V + V_1 = +3.871573 \times 10^{-6} > 0$) and never reaches $\phi_1$; in the previous run, a spurious $1.8 \times 10^{-5}$ numerical kick across the $0/0$ pole accidentally pushed the trajectory over the separatrix on one machine while causing DOP853 step-size underflow on the reviewer's Python 3.10.19 environment (and under `RK45`/`Radau` or looser tolerances).
   - *Fix:* Replaced `shoot_hhm_ode` with `shoot_hhm_variational`, integrating the exact algebraically equivalent **singularity-free 3-variable HHM system** $\phi' = p$, $p' = -(V' + Vp)/\rho_V$, $\rho_V' = V - (3 + \frac{1}{2}p^2)\rho_V$ (where $\rho_V = e^{-H-3x} S \in [-1, -0.3]$ stays strictly negative everywhere), with explicit terminal events for both `OVERSHOOT` ($\phi = \phi_1$) and `UNDERSHOOT` ($p = 0$). Cross-checked across all four SciPy solvers (`DOP853`, `RK45`, `Radau`, `LSODA`) with spread $\le 2.3 \times 10^{-13}$, plus independent variational root-finding of $\alpha_c$.
2. **Check 1 & Check 3 ($\alpha_c$ precision and Check 3 `assert ok` failure at `45.92718950444761`):**
   - *Root cause:* Integrating the unshifted variable $P_+(\phi)$ all the way to the critical branch point $\phi = 0$ (where $V(0) + 3 P_+(0)^2 = -3 + 3 = 0$) suffered catastrophic cancellation of $\sim 10$–$11$ digits, causing `brentq` to stop at `45.92718950444761` (shifted by $-8.4 \times 10^{-12}$ from the true value `45.92718950445599...`) and causing `integrate_Pplus_hhm(alpha_c)` to flip `ok` between `True` and `False` under sub-$10^{-11}$ rounding differences across Python/libm builds.
   - *Fix:*
     - Reformulated the superpotential ODE in **cancellation-free shifted variables** $w(z) = P_+(\phi_1 - z) - 1/L$ (using exact polynomial $U(\phi_1 - z)$ in $z^2$) and $u(\phi) = P_+(\phi) - 1$ (using $50\phi^2 - 81\phi^3 + \alpha\phi^6 + 6u + 3u^2$).
     - Solved for $\alpha_c$ via smooth **bidirectional matching** at $\phi_m = 0.45$ (staying strictly inside $V + 3P_+^2 > 0$ with zero $\sqrt{0}$ endpoint singularity), cross-checked across `DOP853`, `RK45`, and `LSODA` and verified with a single-sided bracket $[\alpha_c - 10^{-8}, \alpha_c + 10^{-8}]$.
     - Updated `check_3_flat_core_obstruction(alpha_c=None)` to integrate $w(z)$ strictly on $[0.04, \phi_1]$ (since all Check 3 tests live on $[0.05, \phi_1]$, strictly bounded away from $\phi = 0$) while separately verifying global single-sided existence down to $\phi = 0$ at the strictly subcritical safety point $\alpha_c - 10^{-6}$. Tested standalone with `None`, `45.92718950444761`, `45.92718950445575`, `45.92719`, and `45.92718950444761 - 1e-8` — all pass cleanly with zero warnings.
3. **Check 4 bonus precision fix:**
   - Replaced `V_hhm(phi) - V_hhm(phi1)` and `dV_hhm(phi1 + u) - m2 * u` in `solve_constraints_2nd` and `eval_rhs` with exact cancellation-free polynomials in $u^2$, eliminating a 1-ULP scalar-vs-array `pow` rounding drift amplified by $1/\cos^4 x$ at $N = 1024$.
4. **Exact verified environment stated in `verify.py`, `SOLUTION.md`, and `README.md`:**
   - Tested in a fresh isolated environment (`cd /tmp && env -i PATH="$PATH" python3 -W error verify.py`, and also `python3 -I verify.py`) with **Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3**: exit code 0, zero warnings, runtime **52.16s**.

---

## Old-vs-New Quantitative Comparison

| Quantity | Previous submission | Revised submission | Cause of change |
|---|---|---|---|
| $\alpha_c$ (HHM critical parameter) | `45.92718950444761` | `45.92718950445575` (40-digit exact: `45.92718950445599...`) | Eliminated $-3 + 3P^2$ cancellation via bidirectional shifted matching (`diff = +8.14e-12`; independent HHM 3-var ODE gives `45.92718950445546`) |
| `V(0) + 3 P_+(0)^2` at $\alpha_c$ | `5.207e-11` | `0.000e+00` (matching err `3.33e-16`) | Exact bidirectional construction |
| BPS vs Garfinkle 3rd-order ODE residual | `3.045e-15` | `1.986e-15` | Cancellation-free $P_+(\phi)$ |
| HHM ODE at $\alpha = 45.9270$ ($\rho_V + V_1$) | `+3.893308e-06` (spurious crossing after $0/0$ kick; underflowed on Py 3.10.19) | `+3.871573e-06` (true undershoot turning point; 4-solver spread `2.26e-13`) | Eliminated removable $0/0$ pole via 3-variable $(\phi, p, \rho_V)$ system |
| HHM ODE at $\alpha = 45.9280$ ($\rho_V + V_1$) | `-1.861263e-05` | `-1.861263e-05` (4-solver spread `2.12e-13`) | Identical to 7 significant digits |
| Check 2 negative-mass HHM (`45.928`, `46.000`) & KKLT (`Z=2e-7`) | `-2.087385e+07`, `-4.373471e+04`, `-5.579986e+04` | `-2.087385e+07`, `-4.373471e+04`, `-5.579986e+04` | Unchanged |
| Check 3 flat-core coefficients & $c(0.05)$ | `0.01550689 .. 0.32630294`, `6.712227e-04` | `0.01550689 .. 0.32630294`, `6.712227e-04` | Unchanged; now passes standalone for exact or rounded $\alpha_c$ |
| Check 4A $N=1024$ `mass_err` & ratio `512->1024` | `1.283e-04` (`3.55x`) | `1.134e-04` (`4.00x`) | Exact polynomial $U(\phi_1+u)$ eliminated 1-ULP $1/\cos^4 x$ drift |
| Check 4A $N=1024$ `max(mu - M0)` & `min(dC/dx)` | `+2.174e-06`, `-9.100e-06` | `-7.169e-09`, `-4.183e-06` | Exact polynomial $U$ & exact $C^1$ weak $P(\phi)$ |
| Check 4B & 4C PDE outcomes & crunch convergence | Identical (`4.06x, 4.01x; 4.36x`) | Identical (`4.06x, 4.01x; 4.36x`) | Unchanged |
| `verify.py` runtime | `39.02s` | `52.16s` (Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3) | Added 4-solver cross-checks & independent variational root-find |

---

## Updated GitHub Issue & Repository Fields

Ready-to-paste fields for updating issue #11844 (all strictly within GitHub issue character limits):

### Title (106 chars)
```text
[PC-29] Solution: Exclusion of spherical boundary-reaching AdS₄ crunches under the positive-energy theorem
```

### Claim
```text
partial result
```

### Which open part does this address? (1,338 chars)
```markdown
This work addresses the open spherical AdS-crunch problem posed in **Hertog–Horowitz–Maeda (`gr-qc/0405050`, p. 4)** and related open gaps in **Dafermos (`gr-qc/0403033`, Sec. 5–6)**, **Folkestad (`arXiv:2502.01723`, Sec. 3)**, and **Engelhardt–Nally (`arXiv:2611.21722`, Sec. 3–4)**:
- `gr-qc/0405050` asked whether *any* smooth, finite-energy localized spherical data in a PET-satisfying bounded-below double-well potential (e.g. a flat core bounded away from $\phi_0$ with $M\propto R$) can evolve to a boundary-reaching spacelike AdS crunch.
- `gr-qc/0403033` left open whether $r\to\infty$ along $\mathcal{H}^+$ or $\mathcal{I}$ terminates in finite time when $V<V(\phi_1)$.
- Townsend (1984) (reported in `gr-qc/0608075`, Sec. 2–3) stated the single-scalar PET $\iff$ superpotential equivalence, but `arXiv:2502.01723` noted necessity lacked a proof, and `arXiv:2611.21722` proved only single-slice PI safety.

We close these gaps in spherical symmetry via: (1) a constructive necessity proof in $C^1$ weak fake superpotential form with explicit regular negative-mass data whenever $P_+$ folds, (2) the universal $M\ge c(\delta)R_c^3$ obstruction refuting `gr-qc/0405050` p. 4, and (3) double-null calibration ruling out spherical boundary-reaching spacelike crunches and proving dynamical PIs on $\mathcal{A}'$ and $\mathcal{H}^+$.
```

### Earlier submissions this builds on (2,163 chars including "None.")
```markdown
None.

- **Versus Townsend (1984), Boucher (1984), Hertog (`gr-qc/0608075`), and Folkestad (`arXiv:2502.01723`)**: Boucher (1984) and Townsend (1984) introduced the superpotential spinor PET, and Hertog (`gr-qc/0608075`, Sec. 2–3; cf. `hep-th/9909070`, `hep-th/0701038`) reported Townsend's single-scalar equivalence and used $P'(\phi_0)=0$ for critical double-well potentials, while `arXiv:2502.01723` (Sec. 3) noted necessity lacked a proof. Theorem 1 adds a constructive necessity proof from compactly supported regular spherical time-symmetric PET alone, in $C^1$ weak fake superpotential form ($C^2$ at $\phi_1$), with explicit regular negative-mass data $M[\phi_R]=-cR^3+O(R)\to-\infty$ whenever $P_+$ folds, analytically proving Hertog's (`gr-qc/0608075` fn. 7) link to HHM's variational criterion.
- **Versus HHM (`gr-qc/0307102`, `gr-qc/0405050`) and Garfinkle (`gr-qc/0403078`, `gr-qc/0408064`)**: Garfinkle evolved only HHM's $\tilde\phi\sim r^\beta$ data up to $R=100$, leaving open modified spherical data (`gr-qc/0405050` p. 4). Corollary 1.1 proves $M\ge c(\delta)R_c^3$, identifies Garfinkle's $\beta=(\sqrt{409}-3)/2$ via the BPS first integral, sharpens HHM's critical $\alpha$ from $45.928$ (PET-violating) to $\alpha_c=45.927189504456\ldots$, and Theorem 3(a) excludes all spherical boundary-reaching spacelike crunches for general non-time-symmetric data under the PET.
- **Versus Dafermos (`gr-qc/0403032`, `gr-qc/0403033`) and Engelhardt–Nally (`arXiv:2611.21722`)**: Dafermos proved PIs under the DEC ($V\ge 0$), leaving open $V<V(\phi_1)$ (`gr-qc/0403033` Sec. 5–6), while `arXiv:2611.21722` proved weak-superpotential PMT and single-slice spherical PI safety. Theorems 2–3 promote this to double-null evolution, giving $\mu\le M$, apparent- and event-horizon PIs ($r\le r_{\rm SAdS}(M)$), exterior DEC confinement ($|\phi-\phi_1|\le C_2 r^{-3/2}$), and exclusion of boundary-reaching spacelike crunches; Theorem 1 also constructs explicit negative-mass data at `2611.21722`'s nontachyonic KKLT point ($Z=2\times 10^{-7}$).
- **Earlier Physics Commons submissions**: None on `OpenRSI-Foundation/physics-commons` for `PC-29` / `PC-000029`.
```

### Result (3,159 chars)
```markdown
In 4D Einstein gravity with one real scalar $\phi$ and any $C^2$ bounded-below double-well $V(\phi)$ having global minimum $\phi_0$ ($V(\phi_0)=-3V_0<0$) and local minimum $\phi_1>\phi_0$ ($V(\phi_1)=-3V_1=-3/L^2\in(-3V_0,0)$, $m^2=V''(\phi_1)>0$) under standard Dirichlet BCs ($\phi-\phi_1=O(r^{-\Delta_+})$, $\Delta_+>3$), we resolve PC-000029's spherical crunch proposal (**gr-qc/0405050**, p. 4) in the **negative** via three theorems and $1+1$D PDE evolutions:

1. **Theorem 1 (Constructive Necessity, $C^1$ Weak Fake Superpotential, Negative-Mass Data)**: Townsend (Phys. Lett. B **148** (1984) 55; cf. Boucher 1984), reported in `hep-th/9909070` and Hertog (`gr-qc/0608075`, Sec. 2–3), stated the single-scalar PET $\iff$ superpotential equivalence, while `arXiv:2502.01723` (Sec. 3) noted necessity lacked a proof. Under our $C^2$ double-well hypotheses with standard BCs, we add: (i) a constructive proof that the compactly supported regular ($F>0$) spherical time-symmetric PET forces $P_+$ to reach $\phi_0$ without folding (implying full non-spherical PET via `arXiv:2611.21722` Sec. 3.2); (ii) the global $C^1$ weak form ($C^2$ at $\phi_1$, $P\equiv\sqrt{V_0}$ on $\phi\le\phi_0$ at criticality); (iii) explicit smooth compactly supported $F>0$ negative-mass data $M[\phi_R]=-cR^3+O(R)\to-\infty$ when $P_+$ folds; and (iv) analytic equivalence with HHM's functional (`gr-qc/0307102`).
   - **Corollary 1.1**: At criticality, the BPS flow $y\tilde\phi'=-2P_+'(\tilde\phi)/P_+(\tilde\phi)$ is an exact first integral of HHM/Garfinkle's ODE, identifying Garfinkle's $\beta=(\sqrt{409}-3)/2$ as $-\Delta_-(\phi_0)$, sharpening HHM's critical $\alpha$ from $45.928$ ($M=-2.087\times 10^7$ at $R=5000$) to $\alpha_c=45.927189504456\ldots$, and proving $M\ge c(\delta)R_c^3$ for smooth spherical data with $\phi\in[\phi_0+\delta,\phi_1-\delta]$ on $[0,R_c]$, refuting `gr-qc/0405050` p. 4.

2. **Theorem 2 (Double-Null Calibration, Dynamical PI, Exterior DEC Confinement)**: For smooth finite-energy non-time-symmetric spherical data ($\nu|_{\Sigma_0}<0$), $P$ gives a monotone double-null calibration in $\mathcal{R}\cup\mathcal{A}$: $\mu\le M$ on $\overline{J^-(\mathcal{I})}\cap\mathcal{Q}^+$, apparent-horizon PI $r\le r_{\rm SAdS}(M)$, $e^{H_\infty}\le K_0(R_0)\to V_0/V_1$, and DEC confinement $|\phi-\phi_1|\le C_2 r^{-3/2}$ on $\{r\ge R_{\rm DEC}\}$.

3. **Theorem 3 (No Spherical Boundary-Reaching Spacelike Crunch & Event-Horizon PI)**: In spherical symmetry, we prove **unconditionally** that (a) **no smooth finite-energy spherical data evolves to a spacelike crunch reaching $\mathcal{I}$ in finite boundary time $V_*<\infty$**, and (b) when $V_*=\infty$, $\sup_{\mathcal{H}^+}r\le r_{\rm SAdS}(M)$. Ruling out non-spacelike corner breakdowns at $p_*=(V_*,V_*)$ to obtain $V_*=\infty$ after trapped surfaces is **conditional** (c) on extending `arXiv:1103.0712` Prop. 8.2 on $\{r\ge R_{\rm DEC}\}$.

4. **Verification**: 2nd-order IMEX PDE runs ($N=128$–$1024$; $4.00\times$ convergence) confirm the dichotomy across $\alpha_c$; Theorem 1 gives explicit negative-mass data at the nontachyonic KKLT point $Z=2\times 10^{-7}$ (`2611.21722`).
```
