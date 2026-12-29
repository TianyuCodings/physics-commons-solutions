# Revision Summary for PC-001037 (Issue `#11634`)

This document addresses each of the three numbered reviewer requests on GitHub Issue `#11634` (`needs-changes`), comparing the previous submission (`files/PC-001037/previous/`) against the revised submission (`submission/PC-001037/`). All revised formulas and numbers are reproduced by standalone [`verify.py`](file:///workspace/submission/PC-001037/verify.py).

---

## Request 1: Controlled Truncation Cutoffs, Proposition 1B Status, and Correction of Theorem 1A's First Inequality

> *1. Please tie the resource tables to a justified truncation: they use Λ = 15 and 31 (and per-vertex B ≤ 6 or 9 for the irrep rows), while your Theorem 1A cutoff formula at the same a, g and t = 2 fm/c gives Λ of roughly 1600 to 8300 (Q ≈ 11–14), and Theorem 1B is only a leading-order estimate rather than a proven bound for this real-time evolution, so either recost at a controlled cutoff or state clearly that the quoted costs have no proven truncation-error control; please also correct the first inequality of Theorem 1A, where your own minimisation gives 4χt√(x²−1), with x = Δ/(2χt), instead of 2χt√(x²−1).*

### How addressed

1. **Corrected Theorem 1A's first inequality (`SOLUTION.md` Sec. 2; `verify.py` Test 3)**:
   - **Old**: $\Pr[s_\ell(t) \ge \Lambda] \le \exp\!\big(2\chi_\ell t\sqrt{x^2-1} - 2\Delta\operatorname{arccosh}(x)\big)$ (missing a factor of $2$ when substituting $\sinh(\theta_*/2) = \sqrt{x^2-1}$ into $4\chi_\ell t\sinh(\theta/2)$, which understated the true minimum $\min_{\theta>0} f(\theta)$).
   - **New**: $\Pr[s_\ell(t) \ge \Lambda] \le \exp\!\big(4\chi_\ell t\sqrt{x^2-1} - 2\Delta\operatorname{arccosh}(x)\big) \le (e\chi_\ell t/\Delta)^{2\Delta}$ with $x = \Delta/(2\chi_\ell t) > 1$. Verified directly against numerical minimization of $f(\theta) = -\theta\Delta + 4\chi t\sinh(\theta/2)$ (max error $2.13\times 10^{-13}$ in Test 3) and confirmed that the second inequality $(e\chi_\ell t/\Delta)^{2\Delta}$ still holds strictly by optimality of $\theta_*$ relative to $\theta_1 = 2\ln(2x)$.
   - Also tightened the Duhamel proof using strictly local link/plaquette projectors $\tilde{H}_\Lambda$ (making the proof airtight with explicit prefactor $\mathcal{C}_{\rm Duh} = 3\sqrt{2}\,V_{\rm eff}(\frac{9}{ag^2} + \frac{3N_f}{2a})$) and proved on the full 3D cubic lattice (Lemma 2(3), verified in Test 1 via Peter–Weyl / Schur's lemma $\|P_{R'} M_{\mathrm{Tr}\,U} P_R\| = 1$ and the shell-parity identity) that $\chi_\ell := \frac{1}{2}\|H_\ell^{(+1)} - H_\ell^{(-1)}\| \le \chi_\star := \frac{8}{ag^2} + \frac{3N_f}{4a}$.
2. **Demoted "Theorem 1B" to Proposition 1B (Leading-Order Perturbative Estimate)**:
   - Explicitly stated in `SOLUTION.md` (Result, Derivation Sec. 2, Verification Test 3) that Proposition 1B is only a leading-order perturbative eigenstate estimate in the strong-coupling fragmented regime, **not** a proven multi-link real-time truncation bound, and is not used to certify any resource table cutoff.
3. **Recosted all primary full-electric resource tables directly at proven Theorem 1A cutoffs (and explicitly labeled unproven low-cutoff rows)**:
   - Inverting the corrected Theorem 1A $\operatorname{arccosh}$ bound with proven $\chi_\star$ gives controlled cutoffs (at $\Lambda_0 = 1$, $N_f = 2$):
     - Volume-scaling table ($t = 1\,\mathrm{fm}/c, g = 1.0, a = 0.10\,\mathrm{fm}, \epsilon = 10^{-3}$): **proven $\Lambda = 236\text{–}255$ ($Q = 8$)** (vs. previous unproven $\Lambda = 15$, $Q = 4$; previous loose $e^2$ formula gave $\Lambda = 1553$, $Q = 11$).
     - Physical benchmark $a = 0.10\,\mathrm{fm}$ ($L = 50, g = 1.00, t = 2\,\mathrm{fm}/c, \epsilon_{\rm trunc} = 2.5\times 10^{-3}$): **proven $\Lambda = 446$ ($Q = 9$)** (vs. closed-form $e^2$ with $\chi_\star$: $\Lambda = 1405, Q = 11$; previous loose $e^2$ formula: $\Lambda = 3105, Q = 12$; previous table's unproven heuristic: $\Lambda = 15, Q = 4$).
     - Physical benchmark $a = 0.05\,\mathrm{fm}$ ($L = 100, g = 0.85, t = 2\,\mathrm{fm}/c, \epsilon_{\rm trunc} = 2.5\times 10^{-3}$): **proven $\Lambda = 1103$ ($Q = 11$)** (vs. closed-form $e^2$ with $\chi_\star$: $\Lambda = 3718, Q = 12$; previous loose $e^2$ formula: $\Lambda = 8252, Q = 14$; previous table's unproven heuristic: $\Lambda = 31, Q = 5$).
   - **Old vs. New Physical Benchmark Costs (Full-Electric Encoding A, $t = 2.0\,\mathrm{fm}/c$)**:

| Benchmark | Previous Submission (Unproven Heuristic $Q$) | Revised Controlled (Proven Thm 1A $Q$, Acc. `HAM-T`) | Revised Controlled (Proven Thm 1A $Q$, Rhodes Eq. 38) | Sensitivity at Loose Thm 1A $e^2$ ($Q=12,14$, Acc. / Eq. 38) |
|---|---|---|---|---|
| $a=0.10\,\mathrm{fm}, L=50, g=1.00$ | $Q=4$ ($\Lambda=15$): $1.32\times 10^7$ qubits, $1.06\times 10^{20}\,T$ (HHKL) | **$Q=9$ ($\Lambda=446$): $2.82\times 10^7$ qubits, $1.47\times 10^{20}\,T$ (Global, $L<L^*$)** | **$Q=9$: $2.83\times 10^{20}\,T$ (Global)** | $Q=12$ ($\Lambda=3105$): $3.72\times 10^7$ qubits, $1.83\times 10^{20}$ / $4.40\times 10^{20}\,T$ |
| $a=0.05\,\mathrm{fm}, L=100, g=0.85$ | $Q=5$ ($\Lambda=31$): $1.30\times 10^8$ qubits, $3.91\times 10^{21}\,T$ (HHKL) | **$Q=11$ ($\Lambda=1103$): $2.74\times 10^8$ qubits, $6.76\times 10^{21}\,T$ (HHKL)** | **$Q=11$: $1.87\times 10^{22}\,T$ (HHKL)** | $Q=14$ ($\Lambda=8252$): $3.46\times 10^8$ qubits, $8.24\times 10^{21}$ / $2.82\times 10^{22}\,T$ |

   - **Reduced-irrep (Encoding B, $B \le 6, 9$) & Heuristic ($Q=4,5$) rows**: Explicitly labeled throughout `SOLUTION.md` and `verify.py` as **unproven low-cutoff benchmarks without proven real-time truncation-error control** (noting explicitly from Draper `2608.17115` Sec. 2 that both $B=6$ and $B=9$ restrict every link to $s \le 2$, i.e. $\{1, 3/\bar{3}, 8, 6/\bar{6}\}$).

---

## Request 2: Explicit Vacuum-Preparation / Vacuum-Reflection Repetition in Theorems 2 and 5

> *2. Please revise the preparation cost in Theorems 2 and 5: fixed-point amplitude amplification needs reflections about |Φ_sing⟩|Ω⟩, so vacuum preparation (or a vacuum reflection) is repeated in each of the O(λ_tube log(1/ε)) rounds rather than added once; please give this cost explicitly and include it, or withdraw the end-to-end cost claim.*

### How addressed

1. **Revised Theorem 2 (`SOLUTION.md` Sec. 3; verified numerically in `verify.py` Test 2)**:
   - **Old**: Claimed $T_{\rm prep} = T_{\rm vac} + T_{\rm str}$ with $T_{\rm vac}$ added only once and $T_{\rm str} = 5.78\times 10^{10}\,T$ ($a=0.10\,\mathrm{fm}, Q=4$) or $3.69\times 10^{11}\,T$ ($a=0.05\,\mathrm{fm}, Q=5$).
   - **New**: Explicitly proves and numerically verifies in Test 2 that because the Gaussian path-bundle LCU $\mathcal{W}_{\rm tube}$ is non-unitary ($\mathcal{W}_{\rm tube}^\dagger\mathcal{W}_{\rm tube}\not\propto I$; non-unitarity deviation $1.281$ in the toy test), oblivious ancilla-only reflection fails (fidelity drops to $0.6539$ vs. target $0.9999$), whereas Yoder–Low–Chuang FPAA reflecting about $|0\rangle_{\rm anc}|\Phi_{\rm sing}\rangle|\Omega\rangle$ achieves fidelity $1.000000 \ge 1 - \delta^2$.
   - Setting $\delta = \epsilon_{\rm prep}/\sqrt{2}$ (vector error $\le \epsilon_{\rm prep}$) with $K = \lceil\frac{1}{2}\lambda_{\rm tube}\ln(2\sqrt{2}/\epsilon_{\rm prep})\rceil$ and $L_{\rm FPAA} = 2K+1$ gives the explicit revised preparation cost:
     - **With general vacuum unitary $U_{\rm vac}$**: $T_{\rm prep}^{\rm (FPAA)} = (2K+1)\,T_{\rm vac} + (2K+1)\,T_{\mathcal{W}} + K\,T_{{\rm refl},0}$.
     - **With dedicated vacuum-reflection oracle $R_\Omega$**: $T_{\rm prep}^{\rm (FPAA, refl)} = T_{\rm vac} + K\,T_{R_\Omega} + (2K+1)\,T_{\mathcal{W}}$.
   - **Old vs. New Preparation Numbers ($\epsilon_{\rm prep} = 2.5\times 10^{-3}$, $R = 1.5\,\mathrm{fm}$, $w_{\rm sm} = 0.25\,\mathrm{fm}$, $k_0 = 2$)**:
     - $a = 0.10\,\mathrm{fm}$ ($\lambda_{\rm tube} = 8.86$, $K = 32$, $2K+1 = 65$):
       - Old: $T_{\rm vac} + 5.78\times 10^{10}\,T$ ($Q=4$, missing $65\times$ vacuum multiplier).
       - New: **$65\,T_{\rm vac} + 1.76\times 10^{11}\,T$** (proven $Q=9$; includes $3.62\times 10^9\,T$ for $K$ multi-controlled $R_0$ reflections; heuristic $Q=4$: $65\,T_{\rm vac} + 3.33\times 10^{10}\,T$), or $T_{\rm vac} + 32\,T_{R_\Omega} + 1.76\times 10^{11}\,T$.
     - $a = 0.05\,\mathrm{fm}$ ($\lambda_{\rm tube} = 17.72$, $K = 63$, $2K+1 = 127$):
       - Old: $T_{\rm vac} + 3.69\times 10^{11}\,T$ ($Q=5$, missing $127\times$ vacuum multiplier).
       - New: **$127\,T_{\rm vac} + 1.09\times 10^{12}\,T$** (proven $Q=11$; includes $6.90\times 10^{10}\,T$ for $R_0$; heuristic $Q=5$: $127\,T_{\rm vac} + 2.30\times 10^{11}\,T$), or $T_{\rm vac} + 63\,T_{R_\Omega} + 1.09\times 10^{12}\,T$.
2. **Revised Theorem 5 (`SOLUTION.md` Sec. 5 & Table 2)**:
   - **Old**: $T_{\rm total} = N_{\rm QME}(T_{\rm vac} + T_{\rm str} + T_{\rm evol}^{\rm HHKL})$.
   - **New**: Explicitly writes $T_{\rm total}^{\rm (QME)} = 2 N_{\rm QME}\big[(2K+1)T_{\rm vac} + (2K+1)T_{\mathcal{W}} + K T_{{\rm refl},0} + T_{\rm evol} + \frac{1}{2}T_{\rm flow}\big] + 2 N_{\rm QME}(T_{\rm vac} + \frac{1}{2}T_{\rm flow})$, explicitly tabulating total coherent $U_{\rm vac}/U_{\rm vac}^\dagger$ calls across flowed QME ($N_{\rm QME}=139$): **$18{,}348$ calls** ($a=0.10\,\mathrm{fm}$) and **$35{,}584$ calls** ($a=0.05\,\mathrm{fm}$), or $556\,U_{\rm vac} + 8{,}896\,R_\Omega$ ($a=0.10\,\mathrm{fm}$) and $556\,U_{\rm vac} + 17{,}514\,R_\Omega$ ($a=0.05\,\mathrm{fm}$). We explicitly retain $T_{\rm vac}$ as an unclosed parametric oracle cost in `## Claim` and Table 2 rather than suppressing it.

---

## Request 3: Like-for-Like Speedup Comparisons and Accurate Novelty Attribution vs. Rhodes et al. (`arXiv:2405.10416`)

> *3. Please compare speed-ups like for like and restate what is new: the irrep figures (up to 8.59×10⁵) divide a global cost using the full-electric Rhodes oracle by an HHKL cost using the Draper oracle (already 301× at L = 10, where HHKL falls back to the global method), and Rhodes et al. (arXiv:2405.10416, Secs. II C and V) already describe HHKL with interaction-picture simulation and its extension to SU(N), with only their 3D SU(2)/SU(3) resource tables omitting HHKL.*

### How addressed

1. **Removed all cross-oracle speedup ratios (`8.59×10^5`, `1.66×10^3`, `301× at L=10`) and replaced with strictly like-for-like comparisons (`SOLUTION.md` Table 1 & Comparison; `verify.py` Test 7b)**:
   - Every HHKL speedup now compares **HHKL vs. Global using the identical oracle, identical `HAM-T` fast-forwarding scheme, and identical truncation cutoff**.
   - At $L = 10$ (where HHKL falls back to global), `verify.py` explicitly asserts that the pure HHKL speedup equals **$1.00\times$** in every oracle mode (Encoding A $Q=8, 4$; Encoding B $B\le 6, 9$; both Accumulator and Rhodes Eq. (38) `HAM-T`).
   - Also corrected two modeling omissions caught while auditing `2405.10416` and `2608.17115` directly from source:
     - Properly included Draper's actual block-encoding plaquette subnormalization (`2608.17115`, Sec. 4): **$\alpha_p = 8.6$ at $B=6$ and $\alpha_p = 56.2$ at $B=9$** (the previous submission erroneously used $4.5$ for Draper!).
     - Properly included `HAM-T` electric fast-forwarding repetition (`2405.10416`, Eq. (38); `1805.00675`, Thm 7), reporting **both** standard Rhodes Eq. (38) `HAM-T` ($b_m = \lceil\log_2(16(\alpha_I+\alpha_E)/\epsilon_{\mathcal{B}})\rceil$, asymptotic $Q^3$) and our new **exact-integer Casimir accumulator `HAM-T`** ($\hat{S}_E^{\mathcal{B}} = \sum_{\ell\in\mathcal{B}} 3\hat{C}_2(\ell)$, removing $b_m$ from link arithmetic and achieving true asymptotic $Q^2$).
   - **Old vs. New Speedups at $g = 1.0, N_f = 2, t = 1.0\,\mathrm{fm}/c, a = 0.10\,\mathrm{fm}, \epsilon = 10^{-3}$**:

| Lattice $L$ | Previous Misleading Irrep Ratio (Global-Rhodes / HHKL-Draper) | Revised Pure HHKL Speedup: Encoding A ($Q=8$, Acc. / Eq. 38) | Revised Pure HHKL Speedup: Encoding B ($B\le 6$, Acc. / Eq. 38) | Revised Pure HHKL Speedup: Encoding B ($B\le 9$, Acc. / Eq. 38) | Separately Factorized Oracle+Basis Ratio: FE($Q=4$) / Irrep($B\le 6$, Acc. / Eq. 38) |
|---|---|---|---|---|---|
| $L = 10$ | $3.01\times 10^2\times$ (spurious: HHKL = Global!) | **$1.00\times$ / $1.00\times$** | **$1.00\times$ / $1.00\times$** | **$1.00\times$ / $1.00\times$** | $135.0\times$ / $6.0\times$ |
| $L = 50$ | (crossover omitted) | **$0.82\times$ / $0.72\times$** (Global cheaper) | **$0.90\times$ / $0.56\times$** | **$0.85\times$ / $0.57\times$** | $132.8\times$ / $3.5\times$ |
| $L = 100$ | $1.66\times 10^3\times$ (mixed oracles) | **$5.31\times$ / $4.63\times$** | **$6.20\times$ / $3.69\times$** | **$5.94\times$ / $3.77\times$** | $130.1\times$ / $3.3\times$ |
| $L = 300$ | (mixed oracles) | **$96.7\times$ / $84.6\times$** | **$130.1\times$ / $69.4\times$** | **$126.4\times$ / $70.6\times$** | $130.5\times$ / $2.9\times$ |
| $L = 1000$ | $8.59\times 10^5\times$ (mixed oracles) | **$3.01\times 10^3\times$ / $2.64\times 10^3\times$** | **$4.52\times 10^3\times$ / $2.21\times 10^3\times$** | **$4.41\times 10^3\times$ / $2.22\times 10^3\times$** | $129.2\times$ / $2.7\times$ |

   - Also separated Rhodes et al. Table III's published parameters ($N_f=1, m=g=10, T=10, \Lambda=10, a=0.1, \epsilon=10^{-3}$) from our QCD benchmark parameters ($N_f=2, g=1, t=1\,\mathrm{fm}/c, a=0.1, \epsilon=10^{-3}$) in `## Comparison with known results`.
2. **Restated novelty accurately relative to Rhodes et al. (`2405.10416`, Secs. II C & V)**:
   - Explicitly credited Rhodes et al. (`2405.10416`, Secs. II C & V) in `## Result`, `## Which open part`, and `## Comparison with known results` for already formulating HHKL + interaction-picture Dyson simulation and extending the sparse block encodings to $SU(N)$, with only their $3$D $SU(2)/SU(3)$ resource tables (Tables II–III) omitting HHKL.
   - Narrowed and sharpened our claimed novel contributions to: (i) correcting App. B's omission of $H_B$ from $v_{\rm LR}$ and computing explicit $3{+}1$D $SU(3)$ Wang–Hazzard velocities and concrete like-for-like HHKL resource tables/crossovers ($L^*=54\text{--}56$); (ii) the exact-integer Casimir accumulator `HAM-T` improving asymptotic cutoff scaling from $Q^3$ (Rhodes Eq. (38)) to $Q^2$; (iii) the proven 3D $SU(3)$ Peter–Weyl shell-drift bound $\chi_\star$ and corrected Theorem 1A cutoff tied directly to controlled resource budgets; and (iv) end-to-end string-breaking initialization (with explicit FPAA vacuum-reflection accounting) and UV-finite gradient-flowed QME readout (plus the Kan–Nam Table 7 $I_{11}$ erratum).
