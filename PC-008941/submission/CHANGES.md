# Revision Summary for PC-008941 (Issue #15194)

This document lists each numbered reviewer request from Issue `#15194` (`pc-intake:revision-1`) and details exactly how it was addressed in `SOLUTION.md` and `verify.py`, with all updated numbers verified under `python3 -W error`.

---

## Request 1
> *Please revise the fit conclusions on arXiv:2602.23118 Table I to cover both correction forms in your script: with the correction-to-scaling term, 3D Z(2) gives the best fit (chi2 6.13 for 5 dof, p = 0.29) and O(4) is disfavoured (chi2 13.7 to 15.7), so the statement that Z(2) is rejected at more than 3.4 sigma does not hold as written; either justify excluding that form (and then also drop the O(2) value 9.20 taken from it) or report the class ranking and the regular-term bias as dependent on the chosen form.*

### Changes Made
1. **Withdrew the unconditional $Z(2)$ rejection and eliminated mixed-form cherry-picking:**
   - Removed the claim that 3D $Z(2)$ is rejected at $>3.4\sigma$ on `arXiv:2602.23118` Table I from `## Result`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
   - Removed the inconsistent inclusion of the Form B $O(2)$ value ($\chi^2/5 = 9.20$) inside the Form A comparison sentence.
2. **Reported all subleading correction forms side by side in `SOLUTION.md` (Sec. 3.1) and `verify.py` (Sec. 3b):**
   - **Model 0 (Pure leading WG, $\text{dof}=6$):** $Z(2)$ $49.27$, $O(2)$ $39.63$, $O(4)$ $30.57\text{--}30.61$ (all $p \le 3\times 10^{-5}$).
   - **Form A (Analytic $r_{27}(27H)^3$, $\text{dof}=5$):** $O(4)$ [EK11+WG] $7.41$ ($p=0.1919$), $O(4)$ [HV21+WG] $7.95$ ($p=0.1589$), $O(2)$ $13.94$ ($p=0.0160$), $Z(2)$ $21.84$ ($p=0.0006$).
   - **Form B (Multiplicative Wegner CTS $1+c_\omega H^{\omega\nu_c}$, $\text{dof}=5$):** **3D $Z(2)$ gives the best fit at $\chi^2/5 = 6.13$ ($p = 0.2935$)**, $O(2)$ gives $9.20$ ($p = 0.1012$), while $O(4)$ is disfavored at $13.74$ ($p = 0.0173$, EK11+WG) and $15.65$ ($p = 0.0079$, HV21+WG).
   - **Form B' (Differentiated CTS proxy, $\text{dof}=5$):** Exhibits the same reversed ranking: $Z(2)$ $8.86$ ($p=0.1148$) $< O(2)$ $11.73$ ($p=0.0387$) $< O(4)$ $15.78\text{--}17.74$ ($p=0.0033\text{--}0.0075$).
   - **Form A+B (Combined $H^3$ + CTS, $\text{dof}=4$):** Complete degeneracy—all classes yield acceptable fits: $Z(2)$ $2.57$ ($p=0.632$), $O(2)$ $3.63$ ($p=0.458$), $O(4)$ $4.81\text{--}6.08$ ($p=0.193\text{--}0.307$).
3. **Reported the $1/\delta$ profile-likelihood shift as explicitly form- and shape-dependent (`verify.py` Sec. 3c):**
   - Under the $O(2)$ WG shape: Pure leading $1/\delta = 0.2196\,[0.1976, 0.2426]$ $\to$ Form A $0.1921\,[0.1711, 0.2131]$ (shift **$-0.0275$**) vs. unconstrained Form B $0.2830\,[0.2550, 0.3150]$ ($\chi^2_{\min}=0.65$, $T_c = 147.65$ MeV, shift **$+0.0634$**, opposite sign!).
   - Under the $O(4)$ WG shape: Pure leading $0.2756\,[0.2506, 0.3046]$ $\to$ Form A $0.2400\,[0.2180, 0.2640]$ (shift **$-0.0356$**) vs. unconstrained Form B $0.3079\,[0.2739, 0.3499]$ ($\chi^2_{\min}=1.51$, $T_c = 147.44$ MeV, shift **$+0.0324$**, opposite sign!).
4. **Added an external-consistency diagnostic without claiming Table I alone excludes Form B:**
   - Documented that unconstrained Form B's low $\chi^2$ for $Z(2)/O(2)$ requires $T_c = 145.79\text{--}146.24$ MeV, $A = 23.64\text{--}25.87$, and a $+45.8\%\text{--}56.2\%$ correction at $H=1/27$ ($+32.4\%\text{--}39.1\%$ at $1/80$), conflicting with the independent $H=1/160, 1/240$ constraints on the same $N_\tau=8$ ensembles (`2602.23118`, `2609.36010`: $142.8 < T_c^{N_\tau=8} < 145.1$ MeV, $T_c^{N_\tau=8} = 144.4(4)$ MeV, corrections $<10\%$ at $H=1/27$, $h_0^{-1/\delta}\simeq 38$). Adding the external $T_c = 144.4(4)$ MeV prior ($\text{dof}=6$) leaves Form A intact ($\Delta\chi^2_{\rm prior}\le 0.17$) while raising Form B $Z(2)$ from $6.13$ to $16.02$ ($p=0.0137$) and tying all classes under Form B at $14.45\text{--}16.32$ (with profile $1/\delta = 0.2075$ [$O(2)$] / $0.2326$ [$O(4)$]). Also added a $5\%$ Wegner CTS bias benchmark alongside Form A $H^3$ in Section 5b ($+73.7\%$ of the gap at $(80,160,240)$ and $+58.6\%$ at $(160,320,640)$).

---

## Request 2
> *Please give a source or derivation for the U(2)xU(2) scaling-function shape used in the fits (h3 = 0.20, h5 = 0, theta0 = 1.5), or withdraw the comparison: in test refits with the H^3 term, the U(2)xU(2) chi2 ranges from about 2 to 32 as these values are varied, and using your O(4) shape values gives about 6.1, which is below the O(4) fits (7.4 to 8.0).*

### Changes Made
1. **Withdrew the ad hoc fixed-shape $U(2)\times U(2)$ fit comparison on `arXiv:2602.23118` Table I:**
   - Confirmed from the literature audit (`1309.5446`, `1407.6195`, `2004.14388`, `2209.02837`, `2304.01710`, `2609.21907`) that **no published Widom–Griffiths magnetic equation of state $f_G(z)$ or Schofield shape $(h_3, h_5, \theta_0)$ exists** for 3D $U(2)\times U(2)/U(2)$.
   - Removed the ad hoc $(h_3 = 0.20, h_5 = 0, \theta_0 = 1.50)$ (and $\omega = 1.30$) rows from the Table I model-comparison table in both `SOLUTION.md` and `verify.py` (restricting Table I fixed-shape fits strictly to the published `2304.01710` classes $Z(2), O(2), O(4)$).
2. **Added an explicit shape-sensitivity audit in `SOLUTION.md` (Sec. 3.2) and `verify.py` (Sec. 3d):**
   - Independently reproduced the reviewer's test refits under Form A: using the published $O(4)$ WG shape $(0.306, -0.00338, 1.359)$ with $U(2)\times U(2)$ exponents yields $\chi^2/5 = \mathbf{6.12}$ (Boot, $T_c=144.98$ MeV) and $\mathbf{6.19}$ (MZM, $T_c=145.08$ MeV)—below both $O(4)$ fits ($7.41\text{--}7.95$).
   - Scanned an 89-point grid of admissible Goldstone-mode WG parametrizations ($h_3 \in [-0.15, 0.70]$, $h_5 \in [-0.03, 0.03]$, $\theta_0 \in [1.20, 2.00]$), finding Form A $\chi^2/5 \in [3.66, 62.31]$ (Boot) and $[1.72, 59.99]$ (MZM) (with pure linear Goldstone $h(\theta)=\theta(1-\theta^2/\theta_0^2)^2$ spanning $4.74\text{--}16.85$ [Boot] and $1.78\text{--}16.08$ [MZM] for $\theta_0 \in [1.25, 2.00]$).
   - Identified the exact mechanism: near $z=0$, three-temperature fits are governed by the dimensionless local Taylor curvature $a_2/a_1^2$ of $f_M(z)/f_M(0) = 1 + a_1 z + a_2 z^2 + \dots$ (ranging from $-0.5336$ to $-0.2050$ across these shapes), which is unconstrained by $(\beta, \delta)$ alone.
3. **Restricted empirical comparisons involving $U(2)\times U(2)$ strictly to shape-independent observables and added shape-agnostic Fisher bounds:**
   - Retained $U(2)\times U(2)$ only in shape-independent tests (`2602.23118` direct slope ratio, `2403.09390` Table III, and `2105.09842` Table 3, all depending solely on exponents).
   - Added **shape-agnostic Fisher Cramér–Rao bounds** in Section 5c marginalizing unknown local shape perturbations $(\delta c_2 z^2 + \delta c_3 z^3)$ around $z=0$, showing that lacking a first-principles $f_G(z)$ for $U(2)\times U(2)$ tightens required $3\sigma$ precision by $3\text{--}6\times$ (at $1/H=(80,160,240)$: from $0.235\%$ to $0.080\%$ [$+\delta c_2$] or $0.039\%$ [$+\delta c_2,\delta c_3$]; at $(160,320,640)$: from $0.619\%$ to $0.155\%$ or $0.085\%$).

---

## Request 3
> *Please either derive the R_A(153 MeV) falsification threshold and the N_tau >= 32 to 48 requirement or present them as illustrative assumptions: the first sets the non-universal amplitude in u_A to one and puts the crossover at u_A = 1, and the second relies on an unexplained normalisation by the physical pion mass squared and a cut Xi <= 0.3, so neither number follows from the stated analysis.*

### Changes Made
Neither the single-temperature numerical threshold on $R_A(153\,\mathrm{MeV})$ nor the absolute $N_\tau \ge 32\text{--}48$ threshold can be derived without fixing unknown non-universal $\mathcal{O}(1)$ amplitudes and crossover/tolerance cuts. We therefore narrowed both claims cleanly, separating **exact derived RG scaling laws** from **explicitly labeled illustrative benchmarks with full sensitivity tables**:

1. **$U_A(1)$-breaking crossover (`SOLUTION.md` Sec. 2, `verify.py` Sec. 2a–2b):**
   - **Derived (retained):** Exact operator mapping $O^{(4)}_{11}\in ST$, crossover exponents $\phi_{U_A(1)} = 1.486(64)$, $\psi_{U_A(1)} = 0.8879(125)$, $1/\psi_{U_A(1)} = 1.126(16)$, and exact parametric scaling $H_{\rm cross} = (z_0 t_{\rm ref})^\Delta [R_A(T_{\rm ref})/\kappa_A]^{1/\psi_{U_A(1)}}$ with unknown $\kappa_A \equiv \mathcal{A}_R u_{A,\rm cr}$ (explicitly noting agreement with `2609.21907` Sec. 8 that no universal fixed numerical threshold on $R_A$ at one temperature settles the infrared class).
   - **Relabeled as illustrative benchmark:** Explicitly stated that $R_A(153\,\mathrm{MeV}) \lesssim 0.0648\text{--}0.0929$ (for $1/H_{\rm cross} \ge 240\text{--}160$) relies on setting $\kappa_A = 1$ and assuming scaling holds up to $T_{\rm ref}=153$ MeV, and added an explicit sensitivity table for $\kappa_A \in \{0.2, 0.5, 1.0, 2.0, 5.0\}$ showing linear scaling across $[0.0130, 0.4643]$.
2. **Staggered $O(4)\to O(2)$ taste-breaking crossover (`SOLUTION.md` Sec. 4, `verify.py` Sec. 4a–4b):**
   - **Derived (retained):** Exact exponents $\phi_{\rm taste} = 1.35755(52)$, $\psi_{\rm taste} = 0.73110(20)$, exact normalization-independent growth factors of $u_{\rm taste}$ at fixed $N_\tau$ ($3.67\times$ from $H=1/27\to 1/160$; $4.94\times$ to $1/240$), and the exact constant-$u_{\rm taste}$ lattice refinement law $N_\tau \propto H^{-\psi_{\rm taste}/p}$ ($N_\tau \propto H^{-0.36555(10)}$ for asymptotic $a^2$, giving $1.92\times$ at $1/160$ and $2.22\times$ at $1/240$; $N_\tau \propto H^{-0.2689}$ empirically for HISQ $p=2.72$, giving $1.61\times$ and $1.80\times$).
   - **Relabeled as illustrative benchmark:** Explicitly explained that normalizing by $M_{\rm ref} = M_{\pi,\rm phys} = 135$ MeV is a conventional bare-splitting anchor (not an RG derivation) and that $\Xi_{\max} = 0.3$ is an assumed small-perturbation cut. Tabulated the resulting illustrative $N_\tau$ benchmark at $H=1/160$ ($1/240$) across $\Xi_{\max}/c_{\rm taste} \in \{0.1, 0.3, 0.5, 1.0\}$: $48.7\text{--}79.5$ ($54.3\text{--}92.2$) at $0.1$, $32.5\text{--}45.9$ ($36.3\text{--}53.2$) at $0.3$, $26.9\text{--}35.5$ ($30.0\text{--}41.2$) at $0.5$, and $20.9\text{--}25.1$ ($23.3\text{--}29.2$) at $1.0$.
