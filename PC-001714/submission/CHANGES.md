# Revision Changes for PC-001714 (Issue #11897)

This document summarizes every change made in `/workspace/submission/PC-001714/SOLUTION.md` and `/workspace/submission/PC-001714/verify.py` in direct response to the three numbered reviewer requests on Issue `#11897`.

---

## Response to Reviewer Request 1: Three-Body Basis, $\hat{V}_1$-Null States, Section 4 Weights, and the $-3/(8 M^2)$ Derivation

**Reviewer request:** Correct the three-body basis in Sections 1 and 3 from $[(z_a+iz_b)^3-(z_a-iz_b)^3]^l$ (not antisymmetric for even $l$) to $(z_a+iz_b)^{3l}-(z_a-iz_b)^{3l}$ as in Sodemann & MacDonald Eq. (13) and `verify.py`; correct the false statement that $(0,3)$ and $(0,4)$ are $\hat{V}_1$-null (noting the true $\hat{V}_1$-null state at $M=9$ is proportional to $(0,3) - 3\,(3,1)$ before normalization, and analogously at $M=12$); revise Section 4 statements and weights; and redo the $-3/(8 M^2)$ asymptotic derivation for the actual states used.

### Changes Made
1. **Corrected basis definition in Result & Derivation Sec. 1 and Sec. 3:**
   - Replaced $[(z_a+iz_b)^3-(z_a-iz_b)^3]^l$ everywhere with the exact Laughlin (1983) / Sodemann & MacDonald (2013, Eq. (13)) orthonormal $S=3/2$ basis polynomial implemented in `verify.py`:
     $$P_{k,l}(z_a, z_b) = (z_a^2 + z_b^2)^k \left[\frac{(z_a+iz_b)^{3l} - (z_a-iz_b)^{3l}}{2i}\right], \qquad k \ge 0,\; l \ge 1,\; M = 2k + 3l.$$
   - Explicitly verified and asserted $S_3$ antisymmetry for $l = 1, 2, 3, 4$ (including even $l$) in `verify.py` Check 1, contrasting with the Vandermonde power $\Delta_3^l$ (symmetric for even $l$ and distinct from $P_{0,l}$ for all $l \ge 2$).
2. **Exact construction of the unique $\hat{V}_1$-null (Laughlin-$1/3$-divisible) states at $M = 9, 11, 12$:**
   - Explicitly noted that the Sodemann–MacDonald basis states $|\Psi^{3/2}_{0,3}\rangle$ ($T_1 = 81/512$, $\langle\hat{V}_1\rangle = 27/256$), $|\Psi^{3/2}_{1,3}\rangle$ ($T_1 = 729/2048$), and $|\Psi^{3/2}_{0,4}\rangle$ ($T_1 = 27/1024$) are **not** $\hat{V}_1$-null.
   - Derived and symbolically verified in `verify.py` Check 1 (exact `Fraction` arithmetic) the unique $\hat{V}_1$-null states and their exact rational partial-trace weights $T_{\mathrm{null}; j}$ (all with $T_{\mathrm{null}; 1} = 0$ and $\sum_j T_{\mathrm{null}; j} = 9/2$):
     - **$M = 9$:** $(P_{0,1})^3 = -\frac{1}{4}(P_{0,3} - 3 P_{3,1}) \implies |\Psi^{\mathrm{null}}_{M=9}\rangle = \sqrt{\frac{28}{31}}\,|\Psi^{3/2}_{0,3}\rangle - \sqrt{\frac{3}{31}}\,|\Psi^{3/2}_{3,1}\rangle$ ($90.32\%$ weight in $(0,3)$, $9.68\%$ in $(3,1)$); $T_{\mathrm{null},9; j} = \{1:0,\, 3:\frac{2187}{992},\, 5:\frac{729}{496},\, 7:\frac{567}{992},\, 9:\frac{63}{248}\}$.
     - **$M = 11$:** $(z_a^2+z_b^2)(P_{0,1})^3 = -\frac{1}{4}(P_{1,3} - 3 P_{4,1}) \implies |\Psi^{\mathrm{null}}_{M=11}\rangle = \sqrt{\frac{10}{13}}\,|\Psi^{3/2}_{1,3}\rangle - \sqrt{\frac{3}{13}}\,|\Psi^{3/2}_{4,1}\rangle$ ($76.92\%$ in $(1,3)$, $23.08\%$ in $(4,1)$).
     - **$M = 12$:** $\Phi_{0,1}(P_{0,1})^3 = -\frac{1}{8}(P_{0,4} - 2 P_{3,2}) \implies |\Psi^{\mathrm{null}}_{M=12}\rangle = \sqrt{\frac{55}{56}}\,|\Psi^{3/2}_{0,4}\rangle - \sqrt{\frac{1}{56}}\,|\Psi^{3/2}_{3,2}\rangle$ ($98.21\%$ in $(0,4)$, $1.79\%$ in $(3,2)$); $T_{\mathrm{null},12; j} = \{1:0,\, 3:\frac{6561}{14336},\, 5:\frac{3645}{1792},\, 7:\frac{10125}{7168},\, 9:\frac{63}{128},\, 11:\frac{1485}{14336}\}$.
   - Extended the Derivation Sec. 1 $T$ table through $M = 12$ (including $M = 10, 11, 12$ diagonal and off-diagonal entries) and expanded the finite-width $V^{(3)}_9(N, d/\ell_0)$ table in Sec. 2 to show both the Sodemann–MacDonald basis and the canonical ($\det U = +1$) $\hat{V}_1$-eigenbasis (e.g., at $N=1, d=0$: $V^{\hat{V}_1}_{9,\mathrm{null}} = -0.008029$, $V^{\hat{V}_1}_{9,\perp} = +0.002525$, $V^{\hat{V}_1}_{9,\mathrm{off}} = -0.003062$).
3. **Revised Section 4 statements and complete cluster-weight table (`verify.py` Check 3 & Check 4):**
   - Withdrew the false labeling of $(0,3)$ and $(0,4)$ as "$\hat{V}_1$-null Laughlin-$1/3$-divisible channels".
   - Verified exact zero spherical $\hat{V}_1$ eigenvalues at $2Q = 22$ for $M = 9, 11, 12$ ($-6.94\times 10^{-18}, 0, -5.55\times 10^{-17}$).
   - Reported all diagonal and off-diagonal weights at $M = 9, 11, 12$ for $|\overline{\mathrm{RR}}_3\rangle$ and $|\mathrm{RR}_3\rangle$ ($N_e=8, N_\phi=22$) in **both** bases:
     - $M=9$: $\hat{V}_1$-null $+2.300534$ ($0.28757/e$) vs $+14.472878$ ($0.96486/h$, ratio $6.29\times$); $\hat{V}_1$-perp $+0.528466$ vs $+12.016537$ ($22.74\times$); $\hat{V}_1$ off-diag $+0.622186$ vs $+2.372755$ (compared to SM $(0,3)$ $+2.496942$ [$6.26\times$], $(3,1)$ $+0.332058$ [$32.68\times$], SM off-diag $-0.022150$).
     - $M=11$: $\hat{V}_1$-null $+2.186104$ ($0.27326/e$) vs $+10.849932$ ($4.96\times$); $\hat{V}_1$-perp $+0.966450$ vs $+10.850013$ ($11.23\times$); $\hat{V}_1$ off-diag $+0.727017$ (vs SM $(1,3)$ $+2.517266$, $(4,1)$ $+0.635288$, SM off-diag $-0.122400$).
     - $M=12$: $\hat{V}_1$-null $+6.116653$ ($0.76458/e$) vs $+11.653673$ ($0.77691/h$, ratio $1.91\times$); $\hat{V}_1$-perp $+1.136691$ vs $+9.716870$ ($8.55\times$); $\hat{V}_1$ off-diag $+0.474416$ (vs SM $(0,4)$ $+6.153381$ [$1.90\times$], $(3,2)$ $+1.099963$ [$8.80\times$], SM off-diag $-0.202034$).
   - Also verified the bare excited-state angular momentum ($L=4$, $\langle L^2\rangle = 20.0000$) and added the SM-basis vs $\hat{V}_1$-eigenbasis decomposition of the $M=9$ and $M=12$ first-order gap shifts at $N_e = 8$ (`verify.py` Check 4).
4. **Redid the $-3/(8 M^2)$ asymptotic proof rigorously for the actual Sodemann–MacDonald states $|\Psi^{3/2}_{0,l}\rangle$ (Derivation Sec. 3 & `verify.py` Check 2):**
   - Replaced the invalid Vandermonde-power AM–GM argument with an exact transformation to chiral Jacobi coordinates $z_\pm = (z_a \pm i z_b)/\sqrt{2}$, in which $z_1 - z_2 = -i(z_+ - z_-)$ (and cyclic $\omega = e^{2\pi i/3}$ rotations) and $|\Psi^{3/2}_{k,l}\rangle = \frac{-i}{\sqrt{2}}(|k+3l, k\rangle - |k, k+3l\rangle)$.
   - Proved that for $k=0, M=3l$, $|M,0\rangle$ and $|0,M\rangle$ localize on positively and negatively oriented equilateral triangles of side $R = \sqrt{2M}\,\ell_B$ ($|z_\mp/z_\pm| = O(M^{-1/2}) \to 0$) with $\langle t_+^{-2}\rangle = 1/[M(M-1)]$, giving $-\frac{3}{8 M^2}[1 + O(M^{-1})]$, while the cross term $\langle M,0|\hat{V}^{(3)}|0,M\rangle$ has coordinate-overlap $L^1$ norm $\binom{M}{M/2}^{-1} \sim \sqrt{\pi M/2}\, 2^{-M}$ (exponentially suppressed).
   - Directly verified the exponential cross-term decay via the bosonic-vs-fermionic difference in $N=0, d=0$ ($|\text{cross}/\text{diag}| = 1.280\times 10^{-5}$ at $M=21$) and extended the numerical convergence check up to $M = 36$ ($N=0, d=0$: $36^2 V_{(0,12)} = -0.37547$, within $0.13\%$ of $-3/8$; $N=1, d=0$: $-0.43575$; $N=1, d=3$: $-0.42097$). Also showed that $k \gg l$ states have $|z_+|\approx|z_-|$ (collinear triplets), explaining their repulsive sign.

---

## Response to Reviewer Request 2: Limiting Conclusions to What Finite-Size Computations Actually Show

**Reviewer request:** Limit conclusions to what the computations show; note that the cross-swap exchanged only $V^{(3)}$ while leaving the two-body interaction tied to each state at $N_e = 8$ only, so it does not settle Pakrouski *et al.* Appendix B; remove "proves", "resolves", and "truncation-robust" claims from single-size sphere and torus ED; and note that on the torus the $M=15$ step alone ($-0.00185$ at $w=0$, $-0.00167$ at $w=3$) is as large as or larger than the remaining asymmetry ($+0.00175, +0.00076$), so its sign is not established beyond that truncation.

### Narrowed / Withdrawn Claims & New Diagnostic Checks
1. **Removed overclaiming language everywhere:** Eliminated "proves", "resolves", and "truncation-robust" from all finite-size sphere and torus numerical conclusions (retaining exact/proof wording strictly for analytical theorems).
2. **Withdrew "truncation-robust" claim for spherical overlaps & added second sphere size ($N_e = 6, N_\phi = 17$):**
   - Added full $M \le 8, 9, 12$ ED at $N_e = 6, N_\phi = 17$ ($w = 0, 3$) in `verify.py` Check 4.
   - While $N_e = 8, N_\phi = 22$ maintains `ov12 > ov13` across $M \le 8, 9, 12$, at $N_e = 6, N_\phi = 17$ the $M=9$ gap shift has the opposite sign (`+0.00327` at $w=0$) and the model-overlap ordering **reverses** slightly at $M \le 9$ (`ov12 < ov13`: $0.8046$ vs $0.8087$ at $w=0, \kappa=0.4$; $0.8437$ vs $0.8491$ at $w=3, \kappa=0.4$). Reported both sizes transparently.
3. **Withdrew "truncation-robust" claim for the hexagonal torus & extended torus audit to $M \le 18$ (`verify.py` Check 5):**
   - Explicitly stated that the sign of the $N_\phi = 20$ torus CDO-vs-$\overline{\mathrm{RR}}_3$ asymmetry is **not established beyond finite-$M$ truncation**.
   - Asserted in `verify.py` Check 5 that $|M=15\text{ step}| \ge |\text{CUM}_{M\le 15}|$ at both $w=0$ ($-0.001849$ vs $+0.001750$) and $w=3$ ($-0.001667$ vs $+0.000760$).
   - Extended first-order torus channel breakdown through $M = 18$ and full ED through $M \le 15, 18$: at $w=3$, $M=17$ ($-0.000865$) cancels the cumulative first-order asymmetry down to $+0.000033$ ($+0.000406$ at $M \le 18$), while full-ED asymmetry shrinks $\sim 10\times$ between $M \le 9$ ($+0.002240$ at $\kappa=0.3$) and $M \le 15, 18$ ($+0.000160, +0.000223$), and the sign of $E(2,2) - E_0(0,0)$ itself flips from negative to positive at $w=3$. Also noted the geometric finite-size constraint $\sqrt{2M}\,\ell_B \ge 5.48\,\ell_B \approx 0.45\,L_1$ for $M \ge 15$ at $N_\phi = 20$.
4. **Withdrew "resolves Pakrouski *et al.* Appendix B" claim & expanded the cross-swap diagnostics (`verify.py` Check 4c):**
   - Explicitly stated that because bare $V^{(2)}_{\mathrm{bare}}$ stays tied to each phase and $\overline{\mathrm{RR}}_3$ is evaluated at $N_e = 8$, the finite-size cross-swap diagnostics do **not** settle Pakrouski *et al.* Appendix B in the thermodynamic limit.
   - Added three new diagnostic controls in `verify.py` Check 4c that substantially refine the $N_e = 8$ interpretation:
     - **Full-LLM Swap B (`2LL conj(RR_3) + LLL (dV2 + V3)`):** Swapping *both* $\delta V^{(2)}$ and $V^{(3)}$ eliminates the $\kappa = 0.5$ collapse of $\langle 12|13\rangle$ ($\langle 12|13\rangle = 0.9514$ [$M\le 8$] / $0.9661$ [$M\le 9$], vs $0.3085 / 0.2968$ when 2LL $\delta V^{(2)}$ was kept!), showing that at $N_e = 8$ the previous collapse was driven by strong 2LL two-body renormalization $\delta V^{(2)}$ crushing the gap to $\sim 0.003$, while large gap asymmetry ($+26.73\% / +40.53\%$) still persists.
     - **Full-LLM Swap A (`LLL CF + 2LL (dV2 + V3)`) & Gap-Rescaled LLL CF (`0.177*(bare, dV2) + 2LL/LLL V3`):** Swapping both $\delta V^{(2)}$ and $V^{(3)}$ to 2LL values on LLL CF keeps $\langle 12|13\rangle \ge 0.993$ up to $\kappa = 1.0$ ($N_e = 8$). Rescaling the LLL bare gap down by $0.177$ to match 2LL ($0.012109$) raises LLL CF relative gap asymmetry to $-3.35\%$ ($M\le 8$) / $+7.00\%$ ($M\le 9$) at $\kappa=0.1$ and $\sim 26\%$ at $\kappa=1.0$ (showing the major role of the $5.6\times$ bare gap in relative gap asymmetry), while preserving high ground-state PH overlap ($\langle 12|13\rangle \ge 0.977$ at $\kappa=0.5$, $\ge 0.935$ at $\kappa=1.0$).
     - **Second LLL CF size ($N_e = 10, N_\phi = 21$, $M \le 9$):** Confirms $\langle 12|13\rangle > 0.982$ at $\kappa = 1.0$ across baseline LLL ($-10.42\%$ gap asym), 3-body swap ($+4.14\%$), and full-LLM swap ($+18.73\%$), while illustrating noticeable finite-size variation in $\delta\Delta$ between $N_e = 8$ and $N_e = 10$.

---

## Response to Reviewer Request 3: Citing Sreejith, Zhang & Jain (`arXiv:1707.08830`) and Clarifying Novelty

**Reviewer request:** Cite Sreejith, Zhang, and Jain (`arXiv:1707.08830`), which already maps a general three-body interaction to a two-body one by a partial trace (Eqs. (4) and (13)) and uses it to explain composite-fermion particle–hole robustness; revise the false statement that only the $M=3$ identity was previously known; and state clearly what our explicit coefficients add.

### Changes Made
1. **Added full citation and discussion of Sreejith, Zhang & Jain (2017):** Cited G. J. Sreejith, Y. Zhang, and J. K. Jain, *Surprising robustness of particle-hole symmetry for composite fermion liquids*, Phys. Rev. B **96**, 125149 (2017), `arXiv:1707.08830` (Sec. III Eq. (4); App. A Eq. (13) and table) in Result, Which open part, Derivation Sec. 1, Verification, Sources, and Comparison with known results.
2. **Withdrew the false claim that only the $M=3$ identity was previously known:** Explicitly credited Sreejith, Zhang, and Jain (2017) for (i) formulating the exact partial-trace mapping from any general three-body interaction to an effective two-body Hamiltonian (with filling factor $\nu$ in their mean-field contraction vs. $\nu \to 1$ in exact PH conjugation), (ii) numerically computing the disk/$Q\to\infty$ partial-trace pseudopotentials for **both** $M = 3$ ($3.375\nu, 1.125\nu$) and $M = 5$ ($2.53125\nu, 0.5625\nu, 1.40625\nu$) (asserted identically in `verify.py` Check 1), and (iii) using this mapping to explain composite-fermion PH robustness (connecting directly to our gap-rescaled LLL CF overlap diagnostic).
3. **Precisely stated what our explicit coefficients add:**
   - A closed-form analytical expression $T_{(k'l',kl);j} = \frac{9}{2}\langle\Psi^{3/2}_{k'l'}|\hat{P}_{12}(j)|\Psi^{3/2}_{kl}\rangle$ in the Sodemann–MacDonald basis (with the negative-binomial proof of the universal $3/2$ center-of-mass sum and exact sum rule $\sum_{j\text{ odd}} T_{(k'l',kl);j} = \frac{9}{2}\delta_{k'k}\delta_{l'l}$), avoiding numerical disk diagonalization or $1/Q$ extrapolation.
   - Explicit exact rational and off-diagonal coefficients for all $M \ge 6$, including multi-dimensional degenerate subspaces ($M = 9, 11, 12, \dots$) and their exact $\hat{V}_1$-null subspaces (whereas Sreejith, Zhang & Jain explicitly restricted evaluation to $M \le 5$).
   - Quantitative evaluation of the cumulative perturbative LL-mixing PH differential $\Delta V^{(2,\mathrm{PH})}_j$ through $M = 18$ for $N = 0, 1$ and $d/\ell_0 = 0, 3$, establishing that $M = 9$ cancels $53\text{--}63\%$ of the $M \le 8$ shift $\Delta(V_1 - V_3)^{\mathrm{PH}}$ and reverses the sign of $\Delta(V_1/V_3)^{\mathrm{PH}}$.

---

## Additional Citation & Quality Audits
- Fixed minor bibliographic errors found in the previous submission's Sources list during primary-source verification: corrected the author list of Wang *et al.* (`arXiv:2510.01482`, removing two authors not on that paper and adding C. T. Tai) and corrected the title of US Patent 12,446,280 B2 to match the published patent record; added Laughlin (PRB **27**, 3383, 1983) and Peterson, Park, and Das Sarma (PRL **101**, 156803, 2008).
- Verified `/workspace/submission/PC-001714/verify.py` via `cd /tmp && python3 -W error::RuntimeWarning /workspace/submission/PC-001714/verify.py`: exit code `0`, zero warnings, runtime `209.0 s` (faster than the previous submission's `245.5 s` on the same machine while covering all additional checks).
