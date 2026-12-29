# Revision Summary for PC-003730 (GitHub Issue #10142)

This document details every change made to `SOLUTION.md` and `verify.py` in response to the two reviewer requests on Issue #10142, together with additional technical improvements identified during direct verification against the primary literature.

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** *In SOLUTION.md and the issue, please withdraw the LO–N4LO equation of state, error bands, controlled-density range and breakdown densities, including the claim to address all four parts of the problem, or label them clearly as an illustrative truncated model (or redo them with complete interactions): the code's N4LO two-nucleon force adds no N4LO pion exchange (two-loop two-pion or three-pion terms); its N3LO force has only 6 of the 15 new $Q^4$ contacts; its N4LO three-nucleon force is a 2.29% rescaling of $c_3$ and $c_4$; and N3LO three-nucleon pieces are omitted, which Tews et al. (arXiv:1206.0025) find individually sizeable in neutron matter at saturation density (about $-3.6$ and $+3.3$ MeV for two-pion–one-pion and ring terms, partly cancelling, and $-2.8$ to $+1.3$ MeV for the two-pion–contact term, against your quoted uncertainty of $1.43$ MeV).*

### Actions Taken
1. **Complete withdrawal of the truncated LO–N$^4$LO EOS, error bands, controlled-density range, and breakdown densities**:
   - Removed the entire LO–N$^4$LO BHF/MBPT2 EOS engine, ad-hoc contact/phase-shift fits, $(c_D, c_E)$ saturation refits, EKM/Bayesian EFT error bands, regulator-spread crossings, and breakdown-density tables from both `SOLUTION.md` and `verify.py`.
   - Added an explicit **Scope note** in `## Result` documenting the withdrawal and citing all omitted lower-body terms (N$^4$LO two-loop 2PE and 3PE 2NFs, 9 of 15 N$^3$LO $Q^4$ 2N contacts, full N$^4$LO 3NFs of Krebs et al. `arXiv:1203.0067`, and the omitted N$^3$LO 3N topologies of Tews et al. `arXiv:1206.0025` and Krüger et al. `arXiv:1304.2212`: $-3.6\text{ MeV}$ $2\pi\text{–}1\pi$, $+3.3\text{ MeV}$ ring, and $-2.8\text{ to }+1.3\text{ MeV}$ $2\pi\text{–contact}$ in PNM at $n_0$, and $-6.5$, $-3.6$, $-7.0\text{ to }+3.4\text{ MeV}$ in SNM at $n_0=0.17\text{ fm}^{-3}$).
2. **Withdrew the claim to address all four parts of PC-003730**:
   - Rewrote `## Claim` and `## Which open part` to scope our **partial result** strictly to (i) the exact N$^4$LO ($\nu=5$) 4N vanishing theorem in the static Okubo UT scheme, (ii) the derivation and regulated/unregulated HF evaluation of all 7 N$^3$LO and 3 static $\sum\Delta_v=2$ tree-level N$^5$LO 4N classes using **published** LECs ($C_T$ from Krüger et al. `1304.2212` Table I; $c_1, c_3, c_4$ from Machleidt & Sammarruca `2402.14032` Table 1 and Krüger et al. `1304.2212` Table II; $c_D$ from Drischler et al. `2004.07805` Table I), and (iii) scale comparison against published complete N$^3$LO benchmarks (`1206.0025`, `1304.2212`, `2004.07232`, `2004.07805`)—explicitly listing the complete consistent 2N+3N+4N EOS and breakdown-density determination as **open**.
   - Replaced the ad-hoc fitted $c_D$ / $C_T$ evaluations with a reusable **10-monomial quadratic LEC basis** (Table 2 of `SOLUTION.md`) and explicit published-LEC tables (Tables 3–5), clearly separating our computed 4N energies/pressures from published lower-body benchmarks.

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** *Please cite Kaiser (arXiv:1209.4556), which already computed the closely related pion-exchange four-nucleon energies with twofold Delta excitation in nuclear and neutron matter, compare your N5LO-tree values with it, and remove or narrow the statement that yours is the first quantitative dense-matter benchmark of these forces.*

### Actions Taken
1. **Prominent citation and exact analytical + numerical reconciliation with Kaiser (`arXiv:1209.4556`)**:
   - Downloaded and read `arXiv:1209.4556` directly, cited it across `## Result`, `## Derivation`, `## Verification`, `## Sources`, and `## Comparison with known results`, and implemented Kaiser's exact Eqs. (1)–(28) in Stage 4C of `verify.py`.
   - Proved analytically (Sec. 3.3 of `SOLUTION.md`) that Kaiser's Section 3 triple-pion-exchange 4NF with twofold $\Delta(1232)$ excitation (Eq. 5) is **algebraically identical** to our N$^5$LO-tree class $V_{4N}^{(c_i c_j)}$ evaluated at the $\Delta$-resonance-saturation point $c_1 = 0$, $c_3^{(\Delta)} = -g_A^2/(2\Delta) = -2.8840\text{ GeV}^{-1}$, $c_4^{(\Delta)} = +g_A^2/(4\Delta) = +1.4420\text{ GeV}^{-1}$ ($g_A=1.3, m_\pi=135\text{ MeV}, \Delta=293\text{ MeV}$), while Kaiser's Section 4 (double $\Delta$ on one nucleon via $\Delta\Delta\pi$) matches a single $\Delta_v=2$ $3\pi N$ star at N$^5$LO.
   - Verified quantitative agreement to $< 0.04\%$ (within $1\sigma$ QMC) across SNM and PNM at both $\rho_0 = 0.16\text{ fm}^{-3}$ and $2\rho_0 = 0.32\text{ fm}^{-3}$ (Table 1 of `SOLUTION.md`), and gave a step-by-step waterfall connecting Kaiser's Fig. 13 totals (`+2.349 MeV` SNM, `+1.214 MeV` PNM at $\rho_0$; `+23.31 MeV` SNM, `+11.57 MeV` PNM at $2\rho_0$) to our regulated and unregulated $\Delta$-less Roy–Steiner and EGM N$^5$LO-tree values.
2. **Removed the "first quantitative dense-matter benchmark" claim**:
   - Explicitly removed the claim that ours is the first dense-matter benchmark of these forces, crediting Kaiser (`arXiv:1209.4556`) as the pioneering unregulated twofold-$\Delta$ evaluation and narrowing our stated contribution relative to Kaiser (2012) specifically to: (a) rigorous $\Delta$-less Weinberg power-counting placement ($V_{4N}^{\text{N}^4\text{LO}} \equiv 0$, placing $V^{(c_i c_j)}$ at N$^5$LO rather than N$^4$LO); (b) the complete 10-monomial quadratic basis of all three static $\sum\Delta_v=2$ trees ($V^{(c_i c_j)}, V^{(c_D c_i)}, V^{(c_D^2)}$), quantifying non-$\Delta$ $\pi N$ LECs ($c_1\ne 0$, empirical Roy–Steiner $\Delta$-less vs. $\Delta$-full and EGM sets) and $c_D$-dependent SNM interference; (c) finite-cutoff nonlocal Jacobi ($n=2,3,4$) and local ($n=2$) regulator dependence ($\Lambda = 400\text{–}550\text{ MeV}$); and (d) thermodynamic pressures $P_{4N}(n)$.

---

## Additional Technical Improvements Made During Literature Audit

1. **Restored Epelbaum's 7th N$^3$LO 4N class $V^n$ ($\propto C_T^2 g_A^2$, Class VII)**:
   - The previous submission omitted $V^n$ because the $(C_{01}, C_{23}, g_1, g_2)$ topology vanishes in raw Okubo UT; however, applying Epelbaum's canonical generator $S_C = \frac{1}{2\omega^4}[C_{01}, g_1]g_2$ induces $V^n$ via $[C_{23}, S_C(0,1\to 2)] + [C_{01}, S_C(2,3\to 1)] = +\frac{1}{\omega_{01}^4}[C_{01}, g_1][C_{23}, g_2]$. We added $V^n$ to both `SOLUTION.md` and `verify.py` (verified to $2.5\times 10^{-16}$ against direct UT + $S_C$, $2.0\times 10^{-16}$ in 20/20 $S_4$ traces, and matching Kaiser & Milkus `arXiv:1508.07323` analytic Eq. (3) to $0.04\%$ and Krüger et al. `arXiv:1304.2212` $-0.06\text{ to }-0.01\text{ MeV}$ in SNM at $n_0=0.17\text{ fm}^{-3}$).
2. **Aligned $V^e, V^f$ with Epelbaum's $\alpha=0$ convention and fixed local regularization of $V^e + V^f$**:
   - Adopted Epelbaum's standard $\alpha=0$ definitions ($V^e = 3\pi N$, $V^f = 4\pi$; still proving exact $\alpha$-invariance of $V_{4\pi}(\alpha)+V_{3\pi N}(\alpha) = V^e + V^f$ to $5.6\times 10^{-16}$) so all 7 N$^3$LO classes match Krüger et al. (`1304.2212`) individually.
   - Applied a common symmetric local regulator $\prod_{m=0}^3 f_{\text{loc}}(q_m)$ to both $V^e$ and $V^f$ so pion-field reparametrization ($\alpha$) invariance is preserved exactly under local regularization (the previous submission multiplied $V^e$ by 4 and $V^f$ by 3 local factors, which broke $\alpha$-invariance under local cutoffs).
3. **Explicit $I_\pi=0$ Okubo check and qualified $\kappa_\pi(n)$ interpretation**:
   - Removed the `if I_pi == 0: return 0` shortcut in Stage 2 so purely contact $\eta$-space trees are checked directly by `compute_okubo_multilinear(0, ...)`.
   - Connected $\kappa_\pi(n) = 2|c_3|n/f_\pi^2$ directly to Baym et al.'s (`1707.04966`, Sec. I.3) $(g_A/f_\pi)^2 (n_B/\Delta)$ parameter, while explicitly noting that it describes the unscreened 2-cycle expansion in HF and neglects both HF exchange screening (computed explicitly) and beyond-HF short-range Landau–Migdal ($g'$) screening.
4. **Opened and cited all primary sources directly and added explicit comparison with earlier Physics Commons submissions**:
   - Replaced the previous offline metadata-only `## Sources` section with 11 directly downloaded and verified arXiv primary references (`1707.04966`, `2402.14032`, `1209.4556`, `1206.0025`, `1304.2212`, `nucl-th/0511025`, `0710.4250`, `1508.07323`, `1203.0067`, `1710.08220`, `2004.07232`/`2004.07805`) plus GitHub Issues `#10142` and `#11192`.
   - Added an explicit quantitative comparison with earlier Physics Commons submissions on PC-003730 (original Issue `#10142` and accepted Issue `#11192`) in `## Comparison with known results`, documenting shared/independently corroborated numbers (Kaiser Fig. 13 totals, N$^3$LO 7-class benchmark, local N$^5$LO-tree `Loc500_n2`) and distinct contributions.

---

## Old vs. New Summary Table

| Item | Previous Submission (Issue #10142) | Revised Submission |
|---|---|---|
| Scope / `Which open part` | Claimed to address all 4 parts of PC-003730 | Narrowed explicitly to 4N derivation, regulated 4N HF evaluation, Kaiser reconciliation, and published-benchmark scale context; full 2N+3N+4N EOS & breakdown density explicitly open |
| LO–N$^4$LO BHF/MBPT2 EOS, EKM/Bayes error bands, $n_{\text{break}}$ | Included (truncated 2N/3N: no N$^4$LO 2PE/3PE, 6/15 $Q^4$ contacts, 2.29% $c_{3,4}$ 3N rescaling, missing N$^3$LO 3N topologies) | **Withdrawn** completely from `SOLUTION.md`, `verify.py`, and issue summary; replaced by published complete N$^3$LO scale context (Table 5) |
| Kaiser (`arXiv:1209.4556`) citation & comparison | Not cited; claimed "first quantitative dense-matter benchmark" | Prominently cited, Eqs. (1)–(28) reproduced to $< 0.04\%$ in `verify.py` (Table 1 + waterfall), "first benchmark" claim removed & narrowed accurately |
| N$^4$LO ($\nu=5$) 4N vanishing theorem | 94 connected $L=0$ topologies in static Okubo UT $= 0$ (retained) | Retained with explicit $I_\pi=0$ check and clarified scope (energy-independent Okubo UT + $P,T$-even $\eta$-space UTs) |
| N$^3$LO 4N operator set | 6 classes ($V^n$ omitted; $V^e, V^f$ shifted $\alpha$-split) | **All 7 Epelbaum classes** ($V^a, V^c, V^e, V^f, V^k, V^l, V^n$, $\alpha=0$ convention), verified vs. `1508.07323` ($<0.3\%$) & `1304.2212` |
| N$^3$LO local regulator on $V^e + V^f$ | $r_0 r_1 r_2 r_3$ on $4\pi$, $r_1 r_2 r_3$ on $3\pi N$ (broke $\alpha$-invariance; Loc450 PNM@$n_0$: $-0.056$, SNM@$n_0$: $-0.046\text{ MeV}$) | Common symmetric $r_0 r_1 r_2 r_3$ preserving $\alpha$-invariance (Loc450 PNM@$n_0$: $-0.066$, SNM@$n_0$: $-0.093\text{ MeV}$) |
| N$^5$LO-tree 4N evaluation | Evaluated at fitted $(c_D, c_E)$ for Set I & Set II (`+1.39` PNM, `+3.73` SNM at NL450@$n_0$) | Complete 10-monomial quadratic LEC basis across 13 regulators + 8 published LEC sets (Kaiser $\Delta$-sat, RS N$^2$/N$^3$/N$^4$LO $\Delta$-less & $\Delta$-full, EGM) + published Drischler $c_D$ (`+1.39` PNM, `+3.36` SNM at NL450@$n_0$, $c_D=0$; `+3.25` / `+7.27` RS-N$^4$LO; `+0.10` / `+0.18` RS-N$^2$LO $\Delta$-full) |
| `verify.py` runtime & checks | 54.9 s (included truncated BHF EOS) | **40.3 s**, exit 0, 20/20 $S_4$ trace checks ($<2\times 10^{-16}$), Kaiser Eqs. (1)–(28), Kaiser–Milkus analytic checks, 10-monomial basis & density profiles |

---

## Aligned Issue #10142 Update Summary

> **Revision summary for Issue #10142 (`/recheck`):**
> 1. **Withdrawn truncated LO–N$^4$LO EOS, error bands, controlled-density range, and breakdown densities (Reviewer Point 1):** Removed the truncated LO–N$^4$LO BHF/MBPT2 EOS, ad-hoc contact fits, EKM/Bayesian error bands, controlled-density range, breakdown densities, and the claim to address all four parts of PC-003730 from both `SOLUTION.md` and `verify.py`. We explicitly document the omitted lower-body terms (N$^4$LO two-loop 2PE/3PE 2NFs, 9 of 15 $Q^4$ 2N contacts, full N$^4$LO 3NFs, and the omitted N$^3$LO 3N topologies found individually sizeable by Tews et al., `arXiv:1206.0025`, and Krüger et al., `arXiv:1304.2212`) and restrict our partial result strictly to the 4N derivation, regulated/unregulated 4N Hartree–Fock evaluations using published LECs, and scale comparisons against published complete N$^3$LO benchmarks (`1206.0025`, `1304.2212`, `2004.07232`, `2004.07805`).
> 2. **Cited and reconciled quantitatively with Kaiser (`arXiv:1209.4556`) and narrowed priority claim (Reviewer Point 2):** Removed the claim that ours is the first quantitative dense-matter benchmark of these forces. We cite Kaiser (`arXiv:1209.4556`), implement his exact Eqs. (1)–(28) in `verify.py`, prove analytically and verify numerically to $< 0.04\%$ that his Section 3 twofold-$\Delta$ 4N energy ($+2.549\text{ MeV}$ SNM and $+1.345\text{ MeV}$ PNM at $\rho_0$; Fig. 13 total $+2.349\text{ MeV}$ SNM and $+1.214\text{ MeV}$ PNM) equals our N$^5$LO-tree $V_{4N}^{(c_i c_j)}$ at the $\Delta$-saturation point $(c_1=0, c_3=-g_A^2/(2\Delta), c_4=+g_A^2/(4\Delta))$, and decompose step-by-step what is new here (exact $\Delta$-less $\nu=5$ vanishing theorem placing $V^{(c_i c_j)}$ at N$^5$LO, the complete 10-monomial quadratic basis of $V^{(c_i c_j)} + V^{(c_D c_i)} + V^{(c_D^2)}$ across published $\Delta$-less and $\Delta$-full LECs, finite-cutoff nonlocal/local regulator dependence, and 4N pressures).
> 3. **Additional technical fixes:** Restored Epelbaum's 7th N$^3$LO class $V^n$ ($\propto C_T^2 g_A^2$, induced by $[V_{\text{LO}}, S_C]$) and verified all 7 N$^3$LO classes against Kaiser & Milkus (`arXiv:1508.07323`) and Krüger et al. (`arXiv:1304.2212`), restored exact $\alpha$-invariance of $V^e + V^f$ under local regularization, and explicitly qualified the bare 2-cycle parameter $\kappa_\pi(n)$ for HF exchange and beyond-HF short-range ($g'$) screening. `verify.py` passes all 7 stages from `/tmp` in 40.3 s (exit 0, stdlib + `numpy` + `scipy` only, no network).
