# Revision Summary for PC-003737 (Issue #12834)

This document provides a point-by-point response to all three reviewer revision requests on [OpenRSI-Foundation/physics-commons#12834](https://github.com/OpenRSI-Foundation/physics-commons/issues/12834), listing old vs. new claims, numerical checks added, and code updates in `SOLUTION.md` and `verify.py`.

## Suggested Revised Issue Title
- **Old title:** `[PC-3737] Solution: d=3 FRG analysis of U(m)xU(n) chiral transition: n+(3,3)~6.8, agreeing with epsilon-expansion within ~6%; Fejos fixed points shown unstable`
- **Suggested new title:** `[PC-3737] Solution: Full-space stability audit of d=3 O(phi^6) FRG fixed points (Nf>=4 and A^3_1* unstable; anomaly-free C~^3, C~^2, C^2-hat retain RD=1), running-minimum n+(m,3) curve, and Wilson-clover fit-variable sensitivity`

---

## Request 1: Restrict headline stability claims to cases supported by the computation

> *Reviewer request:* "1. Please restrict the headline claim that every candidate fixed point fails (including 'all claimed RD=1 fixed points are unstable') to the cases your computation supports, because your own verify.py output and table give a single relevant direction in the full coupling space for the anomaly-free C~^3 at Nf=3 (and for C~^2 and C^2-hat at Nf=2), and update the title and summaries to match."

### Changes made
1. **Removed all overstated claims** ("every candidate fixed point fails", "all claimed RD=1 fixed points are unstable", "all of those fixed points are spurious", "overturn both published claims") from the suggested title, `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
2. **Partitioned the full $\mathcal{O}(\phi^6)$ stability-matrix audit cleanly into two explicit classes** right in `## Result`, `## Which open part`, the Derivation table, and `verify.py` Section 2:
   - **Proven unstable/multicritical ($\mathrm{RD}_{\rm full} \ge 3$) in full coupling space:**
     - All $\tilde C^{N_f}$ for **$N_f \ge 4$** up to $N_f = \infty$ (Hopf bifurcation at $N_{f,\mathrm{Hopf}} = 3.51446951$: $\mathrm{RD}_{\rm full} = 3$ in 6D $U(N_f)^2$ for all $N_f \ge 4$, $\mathrm{RD}_{\rm full} = 4$ in 8D $SU(4)^2$, $\mathrm{RD}_{\rm full} = 3$ in 7D $SU(5)^2$ and $SU(6)^2$).
     - All $C^{N_f}_1$ for $N_f \ge 6$ up to $\infty$ ($C^\infty_1, C^{50}_1, C^{20}_1, C^{10}_1$: $\mathrm{RD}_{\rm full} = 4$ with $\det D < 0$; $C^6_1$: $\mathrm{RD}_{\rm full} = 4$ in 6D / $5$ in 7D; newly verified in `verify.py`).
     - The sole anomalous $N_f = 3$ candidate $A^3_{1*}$ ($\mathrm{RD}_{\rm red} = 1^* \to \mathrm{RD}_{\rm full} = 3$, $\lambda = -0.9535, -0.3675 \pm 4.8902i$), plus all five additional complex $N_f = 3$ fixed points $A^3_{\mathrm{I}\text{--}\mathrm{V}}$ ($\mathrm{RD}_{\rm full} = 4\text{--}6$, newly verified in `verify.py`).
   - **Explicitly highlighted as retaining $\mathrm{RD}_{\rm full} = 1$ in the anomaly-free $\mathcal{O}(\phi^6)$ space:**
     - **$\tilde C^3$ in 6D anomaly-free $U(3)\times U(3)$:** retains $\mathrm{RD}_{\rm full} = 1$ (with corrected temperature eigenvalue $y_t^{\rm full} = -1.1181, \nu_{\rm full} = 0.8944$ vs Schur-complement $y_t^{\rm red} = -1.2064, \nu_{\rm red} = 0.8289$, and a complex irrelevant pair $+0.3546 \pm 4.2880i$; becomes $\mathrm{RD}_{\rm full} = 2$ in 9D $SU(3)\times SU(3)$ when the $U(1)_A$ anomaly is included).
     - **$\tilde C^2$ and $\hat C^2$ in 5D anomaly-free $U(2)\times U(2)$:** both retain $\mathrm{RD}_{\rm full} = 1$ (with complex irrelevant pairs $+1.1882 \pm 2.1481i$ and $+0.6245 \pm 3.5342i$, and shifted $y_t^{\rm full} = -1.5108, -1.3743$). Added the exact 7D linearized anomalous stability block of `Nf_2.nb` to `verify.py`, showing that in 12D $SU(2)\times SU(2)$, $\tilde C^2$ has $\mathrm{RD}_{\rm full} = 2$ (1 af + 1 anom) while $\hat C^2$ jumps from $\mathrm{RD}_{\rm red} = 2$ to $\mathrm{RD}_{\rm full} = 5$ (1 af + 4 anom, including a complex even-anomalous pair $-0.1844 \pm 2.7680i$).

---

## Request 2: Drop negative adjoint mass exclusion and describe $\mathcal{O}(\phi^8)$ continuation & full system accurately

> *Reviewer request:* "2. Please either justify why a negative adjoint mass at the QCD-like (flavor-symmetric diagonal) stationary point of a truncated critical potential rules out a fixed point (the breaking pattern is normally set by the flow into the ordered phase), or drop it as a ground for exclusion, and describe the O(phi^8) homotopy result as loss of those branches along that particular path unless you can show that no corresponding fixed point exists in the full O(phi^8) system."

### Changes made
1. **Explicitly dropped negative adjoint mass at the truncated critical potential as an exclusion ground:**
   - Removed the "Wrong symmetry-breaking pattern (tachyonic QCD vacuum)" exclusion bullet from `## Result`, `## Derivation` Section 3, and `verify.py` Section 4.
   - Added an explicit scope note in `## Derivation` Section 3 stating that because the symmetry-breaking pattern is determined by the full RG flow into the ordered phase rather than by the local curvature of a truncated $\Phi=0$ critical fixed-point potential, the adjoint curvature at the diagonal stationary point is **not** used as an exclusion criterion.
   - Retained only the direct IR RG-flow ODE integrations of $\tilde C^5$ (7D) and $A^3_{1*}$ (9D) confirming dynamical outward spiral runaway from the unstable complex eigenspace ($\mathrm{RD}_{\rm full} = 3$).
2. **Accurate framing of the $\mathcal{O}(\phi^8)$ homotopy result plus direct full-system ($\alpha = 1$) investigation:**
   - Reworded the $\mathcal{O}(\phi^8)$ feedback-homotopy result accurately as **fold/turning-point loss of the tracked branches ($\tilde C^2, \hat C^2, \tilde C^3, \tilde C^4, \tilde C^5, \tilde C^6$) along that continuation path** at $\alpha_c \in [0.0324, 0.1846]$ (confirmed as genuine codimension-1 folds via pseudo-arclength continuation; an alternative loop-generation homotopy $\beta_{\deg=4}(\alpha) = g_4 + \alpha(\beta_{\deg=4}^{\rm full} - g_4)$ likewise loses $\tilde C^2, \hat C^2, \tilde C^3, \tilde C^4$ prior to $\alpha = 1$).
   - Performed a direct numerical investigation of the **full $\mathcal{O}(\phi^8)$ system ($\alpha = 1$)** across $N_f = 2\text{--}6$ ($10{,}000$ random starts/$N_f$ in exploratory analysis and $400$ deterministic starts/$N_f$ verified inside `verify.py` Section 5d, yielding the same $4, 6, 12, 14, 10$ unique nontrivial fixed points).
   - **Key finding directly validating the reviewer's distinction:** The full $\mathcal{O}(\phi^8)$ system **does** admit disconnected $g_2 < 0, m^2 \approx -0.37$ fixed points at $N_f = 5$ ($m^2 = -0.37174, g_1 = +0.21268, g_2 = -0.24689$, backward $\alpha_{\min} = 0.1828$) and $N_f = 6$ ($m^2 = -0.37082, g_1 = +0.13982, g_2 = -0.14174$, backward $\alpha_{\min} = 0.0323$), proving concretely why branch loss along one homotopy path cannot be equated with global non-existence. Both disconnected branches are **triply unstable ($\mathrm{RD}_{\rm full} = 3$)**, and across all $N_f = 2\text{--}6$ in the explored region **zero $\mathrm{RD}_{\rm full} = 1$ fixed points** are found ($\min\mathrm{RD}_{\rm full} = 2$). We state explicitly that finite multi-start searches over a bounded region do not constitute a global algebraic non-existence proof.

---

## Request 3: Reframe Wilson-clover reanalysis as fit-variable/scaling-form sensitivity and compatibility

> *Reviewer request:* "3. Please reword the statement that the Wilson-clover tricritical inference is overturned as a sensitivity to the choice of fit variable and scaling form (or justify the stronger claim), since your bare quark-mass refit still gives a positive aT_tric of 0.0189(52), the sqrt(t0) m_q variable that gives a negative value omits the beta-dependent quark-mass renormalization, and your synthetic example shows that a first-order alternative is compatible with the data rather than that the published interpretation is excluded."

### Changes made
1. **Withdrew all claims that the Wilson-clover tricritical inference is "overturned", "removed", or "excluded":** Reframed Part III across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` as a **fit-variable, renormalization, and scaling-form sensitivity analysis** paired with a continuum first-order **compatibility** demonstration.
2. **Highlighted the positive bare quark-mass refit transparently:** Explicitly reported in `## Result` and the sensitivity table that subtracted bare $(a m_q)^{2/5}$ vs $aT$ still yields positive $aT_{\rm tric} = +0.01888(521)$ (LO $N_t = 8\text{--}12$, $N_t^{\rm tric} \approx 53$, $\chi^2 = 1.41$) and $+0.02945(1072)$ (NLO $N_t = 6\text{--}12$, $\chi^2 = 2.06$).
3. **Investigated $\beta$-dependent quark-mass renormalization $Z_m^{\rm VWI}(\beta)$ and added RG-invariant physical fits:**
   - Checked the CP-PACS/JLQCD and PACS-CS literature for this Iwasaki + NP Wilson-clover action (`hep-lat/0508031`, `0704.1937`, `1006.1164`), verifying that non-perturbative $c_{\rm SW}(\beta)$ covers only $\beta \ge 1.90$ and non-perturbative $Z_m(\beta)$ covers only $\beta \ge 1.83$ (AWI/PCAC only), whereas all Kuramashi et al. critical endpoints lie at $\beta_E \in [1.610, 1.8105]$ with no published PCAC masses or $Z_m^{\rm VWI}(\beta)$.
   - Decomposed Kuramashi et al.'s GMOR slope $b_0(\beta) a_1(\beta) = \sqrt{t_0} B_0^{\rm R} Z_m^{\rm VWI}(\beta) + \mathcal{O}(a)$: between $\beta = 1.73$ and $\beta = 1.81$, $a_1(\beta)$ drops $3.14\times$, splitting into $1.375\times$ from $a/\sqrt{t_0}$ and $2.28\times$ from $b_0(\beta) a_1(\beta)$ ($15.53 \to 6.81$). Explicitly flagged that unrenormalized $(\sqrt{t_0} m_q)^{2/5}$ (giving LO $-0.0105(92)$, NLO $+0.0122(168)$) omits this large $\beta$-dependent $Z_m^{\rm VWI}(\beta)$ factor.
   - Added **RG-invariant physical hadron-mass fits** using $(\sqrt{t_0} m_{\rm PS})^{4/5}$ and $(m_{\rm PS}/T)^{4/5}$ (automatically canceling $Z_m(\beta)$ via continuum GMOR and requiring no $\kappa_c$ interpolation):
     - $(\sqrt{t_0} m_{\rm PS})^{4/5}$ vs $aT$: $+0.00075(263)$ (LO, consistent with zero) vs $+0.02544(322)$ (NLO, positive, $N_t^{\rm tric} \approx 39$).
     - $(\sqrt{t_0} m_{\rm PS})^{4/5}$ vs linear $\mathcal{O}(a)$ $a/\sqrt{t_0}$: $+0.2475(171)$ (LO, $\chi^2 = 0.047$) and $+0.1678(899)$ (NLO, $\chi^2 = 0.047$), positive.
     - $(\sqrt{t_0} m_{\rm PS})^{4/5}$ vs $\mathcal{O}(a^2)$ $(a/\sqrt{t_0})^2$: $-0.4348(327)$ (LO, $\chi^2 = 2.15$) and $-0.2236(577)$ (NLO, $\chi^2 = 0.43$, $\sqrt{t_0} m_{\rm PS,cont} = 0.0509 \approx 69\text{ MeV}$), negative.
     - $(m_{\rm PS}/T)^{4/5}$ vs $aT$: $-0.02871(463)$ (LO) vs $+0.02360(330)$ (NLO); vs $(a/\sqrt{t_0})^2$: $-0.7984(575)$ (LO) vs $-0.1787(477)$ (NLO).
4. **Reframed the synthetic first-order example as compatibility rather than exclusion:** Described the $m_{\rm PS,cont} \approx 67\text{ MeV}$ ($\chi^2/\mathrm{dof} = 1.94/2$) example explicitly as demonstrating that a weak continuum first-order alternative is compatible with the $N_t \le 12$ data and mimics CPS's apparent $aT_{\rm tric} \approx 0.040$ under the $(a m_{\rm PS})^{4/5}$ proxy, without excluding a continuous transition.

---

## Additional Verification & Citation Fixes
- **Fixed arXiv citation metadata** flagged by the automatic checker on `#12834`: corrected `arXiv:2401.06130` (Pisarski & Rennecke 2024) title to its exact arXiv title *"The chiral phase transition and the axial anomaly"*, added fifth author A. I. Sokolov on `arXiv:2104.12195`, and verified all 17 source entries verbatim against directly downloaded arXiv sources.
- **Strengthened `verify.py`** to assert previously unverified auxiliary checks (2D quadrature of the $d=3$ Litim bubble integral, 8-point matrix finite differences for Goldstone $\eta$ vertices at $m=2,3,4$, deterministic $K=4$ running-minimum multi-start searches at $m=n=2\text{--}5$, full $\mathcal{O}(\phi^8)$ disconnected $N_f = 5, 6$ branches and multi-start searches, exact 7D linearized anomalous Jacobian for $N_f = 2$, and the full Wilson-clover sensitivity matrix) and fixed potential `exp` overflow warnings in `solve_rm_fp` so `python3 -B -W error verify.py` exits `0` with zero warnings.
