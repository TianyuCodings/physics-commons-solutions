# Response to Reviewers (Issue #12698) — Summary of Changes

We thank the reviewers for the careful and accurate literature feedback on Issue #12698. Every paper cited by the reviewers—Shelukhin (`arXiv:1905.05108`), Atallah–Shelukhin (`arXiv:2008.11758`), Rezchikov (`arXiv:2111.09157`), and Bai–Shelukhin–Wilkins–Xu (`arXiv:2607.25960`)—as well as every other reference in `SOLUTION.md`, was downloaded in full LaTeX source and checked verbatim. Below we detail exact before-vs-after revisions addressing both reviewer points and additional citation/rigor corrections made during the audit.

---

## Point 1: Priority claims for the minimal Chern number bound $N \le n + 1$ and Theorem 2

### What was incorrect in the previous submission
- In `## Which open part` (Gap A) and `## Comparison with known results`, the previous submission falsely stated that *"for general (non-toric) pseudo-rotations, only $N \le 2n$ was known"* and that *"in every dimension $2n \ge 6$, Theorem 2(1) is the first proof of $N \le n + 1$ beyond toric pseudo-rotations."*
- The previous submission omitted **Atallah and Shelukhin (`arXiv:2008.11758`)** entirely from `## Sources` and `## Comparison with known results`, and misattributed Shelukhin (`arXiv:1905.05108`) as only proving $N \le 2n$ rather than citing Corollary 4 and Remark 3.
- Theorem 2(3) presented the dimension-$4$ characterization $(M^4,\omega) \cong (\mathbb{CP}^2, \omega_{\mathrm{FS}})$ as a main theorem part removing Banik's hypotheses, even though in regimes (a)–(c) and (e) it already follows from geometric uniruledness (`arXiv:2607.25960`, Theorems 1.2, 1.3, 1.13; and `arXiv:1905.05108` / `arXiv:2008.11758` in the monotone case) plus the McDuff–Taubes–Liu classification of symplectic $4$-manifolds.

### Exact revisions made
1. **Removed all false priority claims:** Deleted every assertion that only $N \le 2n$ was known outside the toric case or that Theorem 2(1) is the first proof of $N \le n + 1$ beyond toric pseudo-rotations.
2. **Explicit credit right in Theorem 2, `## Which open part`, `## Sources`, and `## Comparison with known results`:**
   - Credited **Shelukhin (`arXiv:1905.05108`, Corollary 4 & Remark 3)** for proving that a closed **monotone** symplectic manifold with $N > n + 1$ admits no $\mathbb{F}_2$ Hamiltonian pseudo-rotation and that at $N = n + 1$ an $\mathbb{F}_2$ pseudo-rotation forces $[pt] \ast [pt] \neq 0$ (and $\langle [pt], [pt], D \rangle_\beta \not\equiv 0 \pmod 2$ when $[\omega]$ is integral).
   - Credited **Atallah and Shelukhin (`arXiv:2008.11758`, Theorem F & §1.1)** for treating the corresponding closed **monotone** Hamiltonian torsion case (ruling out $N > n + 1$ and forcing $[pt] \ast [pt] \neq 0$ at $N = n + 1$ via Seidel–Wilkins `arXiv:2102.06432`).
   - Credited **Banik (`arXiv:1912.06304`, Theorem 2.1 & Corollary 2.3)** for weakly monotone toric strongly nondegenerate pseudo-rotations, and **Çineli–Ginzburg–Gürel (`arXiv:1905.07567`, Proposition 2.13)** specifically for the non-monotone weakly monotone bound $N \le 2n$.
   - Demoted old Theorem 2(3) (dimension $4$, $M^4 \cong \mathbb{CP}^2$) to a transparent **Remark**, explicitly acknowledging that regimes (a)–(c) and (e) already follow from `arXiv:2607.25960` + McDuff–Taubes–Liu (and `1905.05108`/`2008.11758` in the monotone case), with only regime (d) added here.
3. **Precisely specified which cases of Theorem 2 go beyond `1905.05108` Corollary 4 and `2008.11758`:**
   - **Non-monotone closed symplectic manifolds in all dimensions $2n \ge 6$** (and all $2n \ge 2$ without 4D Seiberg–Witten theory), removing monotonicity, $[\omega]$-integrality, vanishing of $c_1 = 0$ GW invariants, toricness, and torsion-freeness across all five regimes (a)–(e) (e.g., $E(9) \times Q_5$ with $n = 5, N = 7$ and deformed $c_1 = 0$ $QH^*$; $S_{\mathrm{Enr}} \times E(8)$ with $n = 4, N = 6$ and $2$-torsion).
   - **Additional regimes beyond $\mathbb{F}_2$-pseudo-rotations and monotone torsion (for both monotone and non-monotone manifolds):** minimal rational fixed-point count maps (a), odd-prime $\mathbb{F}_p$-pseudo-rotations (b) (without $[\omega]$-integrality or $\omega$-deformation), non-monotone Hamiltonian torsion (c), maps with sublinear shortest bar-length $\liminf_{j\to\infty} p^{-j}\beta_1(\phi^{k_0 p^j};\mathbb{F}_p) = 0$ (d), and pure $\mathbb{F}_p$-Steenrod uniruledness (e).
   - **At $N = n + 1$ (Theorem 2(2)):** direct integral and mod-$p$ count of simple regular $J$-holomorphic spheres through two generic points $\langle \mathrm{pt}, \mathrm{pt} \rangle_A^{\mathbb{Z}} \neq 0$ ($\not\equiv 0 \pmod p$, including $p \mid (n+1)$ via `arXiv:2612.31338` Theorem 1.1) for non-monotone manifolds and regimes (a), (b) (odd $p$), (d), and (e), without assuming monotonicity or $[\omega]$-integrality.

---

## Point 2: Separation of known vs. new consequences in Theorem 3

### What was incorrect in the previous submission
- Old Theorem 3 presented all six consequences—(1) Reversed Hofer–Zehnder, (2) torsion-freeness, (3) no $\mathbb{F}_p$-pseudo-rotations, (4) $C^2$-generic Conley conjecture, (5) fixed elliptic-index parity, and (6) shortest bar-length growth—as a single uniform new theorem across all semipositive manifolds satisfying $(\star)$ (including the special case of vanishing rational genus-zero GW invariants).
- It failed to state clearly that on **monotone or semipositive $N > 1$ manifolds with vanishing rational genus-zero GW invariants**, **Rezchikov (`arXiv:2111.09157`, Theorem 1)** combined with **Bai, Shelukhin, Wilkins & Xu (`arXiv:2607.25960`, Theorems 1.2, 1.3, and 1.13)** already yields the minimal fixed-point count (Reversed Hofer–Zehnder) and Hamiltonian no-torsion conclusions and excludes $\mathbb{F}_p$-pseudo-rotations at all sufficiently large primes (and at $p = 2$, excludes $\mathbb{F}_2$-pseudo-rotations and odd-order torsion even for non-monotone $N = 1$).
- It also failed to record **Section 1.2.2 of `arXiv:2607.25960`**, which summarizes that the $C^2$-generic Conley conjecture was already known unconditionally whenever any of $N = 1$, $4 \mid 2n$, $H^{\mathrm{odd}}(M;\mathbb{Z}) = 0$, or $H^*(M;\mathbb{Z})$ torsion-free fails (Ginzburg–Gürel 2009; Sugimoto `arXiv:2102.02513`, Theorem 1.1; `arXiv:2607.25960` §1.2.2 footnote 1), and already follows inside the remaining semipositive locus under full $QH^* = H^*$ from Rezchikov (`2111.09157`, Theorem 1) + `arXiv:2607.25960` Corollary 1.7.

### Exact revisions made
1. **Added an explicit "Baseline already following from earlier work (NOT claimed as new)" block** directly preceding Theorem 3 (and mirrored in `## Which open part` and `## Comparison with known results`), crediting Rezchikov (`arXiv:2111.09157`, Theorem 1), Bai–Shelukhin–Wilkins–Xu (`arXiv:2607.25960`, Theorems 1.2, 1.3, 1.13, Corollary 1.7, and §1.2.2), and Sugimoto (`arXiv:2102.02513`, Theorem 1.1) for all consequences already entailed by their work.
2. **Restructured Theorem 3 to present as new ONLY what genuinely goes beyond these papers:**
   - **Part (1):** Relaxation from full undeformed $QH^*(M;\Lambda_{\mathbb{Q}}) = H^*(M;\Lambda_{\mathbb{Q}})$ to the strictly weaker positive-$c_1$ divisor vanishing condition $(\star)$, allowing arbitrary nonzero $c_1 = 0$ GW invariants (e.g., $E(9) \times Q_5$ with $2875$ lines on $Q_5$) and arbitrary nonzero non-divisor positive-$c_1$ GW invariants.
   - **Part (2):** Closing the **non-monotone $N = 1$ odd-prime gap**—for closed non-monotone symplectic $6$-manifolds with $N = 1$ (e.g., $E(3) \times \Sigma_2$) via Theorem 1(3) (`arXiv:2612.31338`, Theorem 1.1), and rigorously for closed symplectic $4$-manifolds with $N = 1$ (e.g., $E(3)$) via Theorem 1(2) independently of `arXiv:2612.31338` (repairing the omitted step in `arXiv:2111.09157` §3)—which yields Reversed Hofer–Zehnder, absence of **even-order** Hamiltonian torsion ($2 \mid |G|$), and exclusion of **odd-prime** $\mathbb{F}_p$-pseudo-rotations for all $p \nmid K_{\min}(M) T_1(M)$.
   - **Part (3):** Explicit small-prime exclusion of $\mathbb{F}_p$-pseudo-rotations without deforming $\omega$, replacing the inexplicit threshold $P(\omega)$ and $p > n$ of `arXiv:2111.09157` with $K_{\min}(M)$, $T_N(M)$, and the sharpened bound $p > \frac{n-1}{N-1}$ (improving to all $p \nmid K_{\min}(M) T_N(M)$ in Theorem 1(2)–(3)).
   - **Part (4):** Quantitative linear growth of shortest bar-length $\beta_1$ (explicitly noting that Lemma 3.1 deduces this from `arXiv:2607.25960` Theorem 1.2, Corollary 3.5, and Lemma 3.7 once $QSt_p(\mu) = St_p(\mu)$, so the novelty lies in extending it via Theorem 1 to $(\star)$, non-monotone $N = 1$, and explicit small odd primes) and the fixed elliptic-index parity obstruction (Lemma 4.1, sharpened to require only a single prime $p$ with $QSt_p(\mu) = St_p(\mu)$ via `arXiv:2607.25960` Theorem 1.2).

---

## Additional Citation, Numbering, and Mathematical Rigor Fixes

1. **Corrected misnumbered theorem/equation citations discovered by reading verbatim LaTeX sources:**
   - `arXiv:2607.25960` (BSWX 2026): fixed `Theorem 1.9` $\to$ **Theorem 1.13** ("Reversed Hofer–Zehnder"), fixed `Theorem 1.5 / Corollary 1.6` $\to$ **Theorem 1.6 / Corollary 1.7**, fixed `§4.5` $\to$ **§2.5.2** (persistence of local Floer cohomology), and added explicit reference to **Theorem 2.10, Remark 2.11, and Appendix A (Remark A.5)**.
   - `arXiv:2606.15847` (Bai–Xu 2026): replaced raw LaTeX labels (`thma_QST`, `thm_steenrod_comparison`) with exact compiled theorem numbers **Theorem H** and **Theorem 24.6**.
   - `arXiv:2102.06432` (Seidel–Wilkins 2022): fixed `Eqs. (1.15)–(1.16)` $\to$ **Eqs. (1.16), (1.19), (1.20)** (keeping exact **Proposition 4.8** for `th:sigma-composition`).
   - `arXiv:2111.09157` (Rezchikov 2021): fixed `Remark 4` $\to$ **Remark 5** (`rk:no-negative-Chern-numbers`) and `Proposition 2` $\to$ **Proposition 5** (`prop:calabi-yau-classes-cannot-unirule`).
   - `arXiv:1810.09865` (Kislev–Shelukhin 2021): specified **Theorems 1 and 3** (arXiv version; published as Theorems A and C in *Geom. Topol.*).
   - Removed misattributed `arXiv:0706.0675` Remark 1.3 for McDuff–Taubes–Liu (citing `arXiv:1912.06304`, Corollary 2.3).
   - `arXiv:2612.31338` (Rezchikov Dec 2026): fixed `Proposition 4.2` $\to$ **Proposition 5.3** and `Example 5.5` $\to$ **Example 6.6**.
   - Added **Atallah & Shelukhin (`arXiv:2008.11758`)** and **Çineli, Ginzburg & Gürel (`arXiv:1909.11967`)** to `## Sources`.
2. **Mathematical sharpenings and rigor improvements:**
   - **Sharpened Theorem 1(1) prime bound from $p > \frac{n}{N-1}$ to $p > \frac{n-1}{N-1}$:** In Lemma 2.1(2), the non-equivariant limit $Q\Sigma_b(x)|_{t=\theta=0} = b^{\ast p}\ast x \in H^*(M;\Lambda_0)$ has zero $c_1 > 0$ component, so any nonzero $S_{A_0}(x)$ has total degree $\ge 1$ (and $\ge 2$ if $|x| = 2n$), forcing $p(N-1) \le n - 1$ rather than $n$ (verified exhaustively in `verify.py` Test 1).
   - **Strengthened bubbling exclusion in Lemma 1.2(3) at $N = n + 1$:** Explicitly ruled out multiply-covered $c_1 = 0$ bubbles and constant ghost bubbles via the fiber product dimension $(4n + 2) + (2n - 4) - 4n - 2n = -2 < 0$ between distinct simple spheres $u_0$ ($c_1 = n + 1$) and $v_1$ ($c_1 = 0$).
   - **Added $p \mid N$ inclusion to Theorem 2 via `arXiv:2612.31338` Theorem 1.1:** Improved the prime restriction in Theorem 2(1)–(2) from $p \nmid K_{\min}(M) N$ to $p \nmid K_{\min}(M)$ (verified in `verify.py` Test 3 on $\mathbb{CP}^1$ at $p=2$, $\mathbb{CP}^2$ at $p=3$, $E(9)\times Q_5$ at $p=7$, and $S_{\mathrm{Enr}}\times E(8)$ at $p=2,3$).
   - **Updated `verify.py`:** Updated Tests 1, 3, and 5 to verify the sharpened threshold $p > \frac{n-1}{N-1}$, the $p \mid N$ $p$-curvature cases, and the exact literature-scope boundary audit table across benchmark manifolds; verified runtime `1.05s` and exit code `0`.
