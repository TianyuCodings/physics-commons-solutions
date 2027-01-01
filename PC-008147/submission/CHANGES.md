# Revision Summary for PC-008147 (PC-8147, GitHub Issue #13073)

This revision thoroughly addresses both reviewer requests on [issue #13073](https://github.com/OpenRSI-Foundation/physics-commons/issues/13073) and incorporates additional mathematical, citation, and verification tightening identified during a full primary-source audit.

---

## Response to Reviewer Requests

### Reviewer Request 1
> *Please present Theorem 1 (issue Result item 1 and SOLUTION.md, Theorem 1 and 'What is newly resolved here') as a known result: the product formula and parity factorizations are Theorem 5.1 of Arora and Ayyer (arXiv 2205.11791) at x = 0, and the signed-sum interpretation is Theorem 8 of arXiv 2507.22625. Claim as new only what goes beyond these, or point to the specific statement that does.*

**Changes made:**
1. **Removed from new results and reclassified as Known Background (Proposition 0):** The anisotropic cosine-product formula, all three even-volume parity-class polynomial factorizations, and the signed-sum interpretation $P_{L,M,N}(-1; a,b,c) = \pm \Pf(\mathcal{K})$ are no longer presented as a new theorem in `## Result` or under `What is newly resolved here`. Instead, they are presented explicitly as **Known Background (Proposition 0)** in `## Result` (introductory background paragraph) and `## Derivation` (Section 0), crediting:
   - **Arora and Ayyer** (`arXiv:2205.11791`, Theorem 5.1 at $x = 0$, and the remarks following it) for the anisotropic product formula and all parity-class factorizations;
   - **Klivans and Saldanha** (`arXiv:2507.22625`, Theorem 8; `arXiv:2007.08474`, Section 3: eq. (1), Definitions 3.1–3.2, Lemma 3.4, Corollary 3.5, Lemma 3.6) for the signed-sum interpretation $\Pf(K) = \sum_T (-1)^{\Tw(T)}$ and Kasteleyn gauge equivalence on simply connected cubical regions.
2. **Explicitly delimited what goes beyond those known results:**
   - As an immediate connecting observation (**Corollary 0.1**, explicitly *not* claimed as a headline new theorem), combining Proposition 0 with the $c \to \infty$ asymptotics of the twist-$0$ all-vertical tiling fixes the global sign $+1$, giving $P_{L,M,N}(-1; a,b,c) > 0$ (strict even-twist excess and nonsingularity of $K_B$ for every even-volume box).
   - As a genuinely new auxiliary technical tool (**Lemma 0.1**), the real Clifford-anticommuting Kasteleyn representation $\mathcal{K}_{\mathrm{KS}} = \mathcal{K}_1 + \mathcal{K}_2 + \mathcal{K}_3$ (using alternating diagonal sign matrices $S_n$ rather than Arora–Ayyer's boustrophedon antidiagonal $J_n$) yields both an explicit vertex gauge $K_{\mathrm{wb}} = D_W K_B D_B$ to Klivans–Saldanha's bipartite matrix and a closed-form real orthogonal **3D signed-sine-transform inverse** $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1} = -\mathcal{K}_{\mathrm{KS}}\, W\,\mathrm{diag}(\Lambda_{k,s,j}^{-1})\,W^T$, which is used directly in our spectral moment computations up to $12\times 12\times 12$.
   - The three genuinely new main theorems are renumbered cleanly as **Theorems 1–3**:

| Previous label | Revised label | Status |
|---|---|---|
| Theorem 1 (product formula, parity factorizations, signed-sum interpretation) | **Proposition 0** (Known Background) + **Corollary 0.1** (sign) + **Lemma 0.1** (real-Clifford spectral inverse tool) | Reclassified: product formula & parity factorizations credited to Arora–Ayyer (`2205.11791`, Thm. 5.1 at $x=0$); signed-sum interpretation credited to Klivans–Saldanha (`2507.22625`, Thm. 8; `2007.08474`, Sec. 3). Only Lemma 0.1 (closed-form 3D signed-sine-transform inverse) is noted as a new technical tool. |
| Theorem 2 (uniform-box poly-time exact signed twist moments $M_{2r}^{(-)}$ & records) | **Theorem 1** | **New** (main result 1) |
| Theorem 3 (height-$4$ $\textsc{BoxSubgraphTwist}(q)$ complexity dichotomy) | **Theorem 2** | **New** (main result 2) |
| Theorem 4 (uniform-box $\mathsf{FP}/\mathrm{poly}$ / Karp–Lipton barrier) | **Theorem 3** | **New** (main result 3) |

---

### Reviewer Request 2
> *Please correct the issue title: 'no poly-time algorithm for all P' is not proven, since Theorem 3 gives #P-hardness only for spanning subgraphs of height-4 boxes (so it is conditional on FP differing from #P) and the uniform-box question remains open, as your own text says.*

**Changes made:**
1. **Corrected `SOLUTION.md` document title (`# Title`):**
   - Previous: `# Exact Twist-Resolved Counts for Three-Dimensional Box Domino Tilings (PC-8147)`
   - Revised: `# Polynomial-Time Exact Signed Twist Moments for 3D Boxes, Complete Height-4 Spanning-Subgraph Complexity Dichotomy, and Uniform-Box Hardness Barrier (PC-8147)`
2. **Recommended revised GitHub issue `#13073` title:**
   - Previous: `[PC-8147] Solution: Clifford product formula for twist polynomial P(-1;a,b,c) of 3D boxes; even-twist tilings exceed odd; no poly-time algorithm for all P`
   - Revised: `[PC-8147] Solution: Poly-time fixed-order signed twist moments for 3D boxes, #P-hardness dichotomy for height-4 box subgraphs (q != -1), and uniform-box FP/poly barrier`
3. **Explicit conditionality and scope throughout `SOLUTION.md`:** Both `## Result` and `## Which open part` state explicitly that Theorem 2 (formerly Theorem 3) establishes $\mathsf{\#P}$-hardness only on **spanning subgraphs of constant-height $N = 4$ boxes** for $q \in \overline{\mathbb{Q}}\setminus\{0, -1\}$ (so non-existence of a polynomial-time algorithm on that class is conditional on $\mathsf{FP} \neq \mathsf{\#P}$), whereas the **uniform-box** polynomial-time question remains open.

---

## Additional Rigor, Citation, and Verification Improvements

1. **Exact primary-source theorem/section numbers verified:**
   - Corrected the Klivans–Saldanha `2007.08474` citation from the erroneous "Lemmas 2.3 and 2.5" to the actual arXiv numbering **Section 3 (eq. (1), Definitions 3.1–3.2, Lemma 3.4, Corollary 3.5, Lemma 3.6)**, and added the explicit 2-line diagonal gauge equivalence $K_{\mathrm{wb}} = D_W K_B D_B$ with $(D_W)_{w,w} = (-1)^{(w_x+w_y+w_z)/2}$ and $(D_B)_{b,b} = (-1)^{(b_x+b_y+b_z-1)/2}$.
   - Removed the erroneous Arora–Ayyer "Corollary 3.3" citation (the orientation-independence corollary in `2205.11791` is Corollary 3.8, and Kasteleyn gauge equivalence between $\mathcal{K}_{\mathrm{KS}}$ and Arora–Ayyer's $\mathcal{K}_{L,M,N}|_{x=0}$ follows directly from Klivans–Saldanha `2007.08474` Lemma 3.4).
   - Corrected Milet–Saldanha `1410.7693` from "Lemma 7.3" to **Lemma 6.2** (`lemma:allPretwistsBoxes`, alongside Lemma 3.2 and Proposition 3.3) and fixed its v3 title to *Domino tilings of three-dimensional regions: flips and twists*.
   - Corrected Milet `1503.04617` citation to **Lemma 5.1 / Theorem 4** (restated as Proposition 6.1 in `2507.22625`, Section 6).
   - Corrected Pak–Yang `1305.2154` (Dagum–Luby) from "Theorem 2.2" to **Theorem 2.1**, and Cai–Chen–Lu `0903.4728` (Bulatov–Grohe) from "Theorem 3" to **Theorem 2.1**.
   - Added **Kotek (`arXiv:1110.3639`, Theorem 1)** alongside **Cai–Chen–Lu (`arXiv:0903.4728`, Theorem 2.1 / Bulatov–Grohe)** to certify $\mathsf{\#P}$-hardness of $Z_{\binom{2\ 1}{1\ 2}}(G) = Z(G; 2, 1)$ explicitly on simple graphs.
   - Trimmed `## Sources` to the 10 papers directly opened, verified, and cited in the derivation (removing five uncited papers from the previous list) and updated journal/DOI metadata (including Arora–Ayyer *Comb. Theory* 3(3), 2023, DOI `10.5070/C63362786`, and Kotek *Comb. Probab. Comput.* 21(5), 2012, DOI `10.1017/S0963548312000259`).
   - Updated `## Comparison with known results` to record the chronology with subsequent accepted Physics Commons submissions `#14744` (Jianghao Zhang, Dec 30, 2026) and `#17547` (Feng-Yuan Kuang, Jan 1, 2027), both of which built on `#13073`'s prescribed-edge determinant framework.
2. **Mathematical precision fixes in the derivation:**
   - Explicitly defined the domino orientation vector $v(d) := b - w \in \{\pm e_x, \pm e_y, \pm e_z\}$ before first use, and corrected the pair count bound in Theorem 1 Step 1.2 from the false "$|\mathcal{I}| \le 2LMN(N-1)$" to the exact count $|\mathcal{I}| = 4(L-1)(M-1)N(N-1) < 4VN \le 4V^{4/3}$.
   - Fixed two prose typos in the $S_3$ tensor-contraction formula of Theorem 1 (formerly Theorem 2; `verify.py` already had the exact formula): `- 2\langle W(G\odot G^T)\mathbf{1}, Wg\rangle` $\to$ `- 2\langle (W \odot G \odot G^T)\mathbf{1}, Wg\rangle`, and `+ 2\operatorname{Tr}(A^T G A)` $\to$ `+ 2\operatorname{Tr}(A G A)`.
   - Tightened Theorem 1's certified CRT bit-complexity bound to $\tilde{O}(V^{\max(4,\, 8r/3 + 1)})$ for all fixed $r \ge 0$ (properly accounting for the $O(V^3)$ per-prime inversion when $r \in \{0, 1\}$), and refined the Taylor-expansion corollary via signed Stirling numbers of the first kind (showing $M_0^{(-)}, \dots, M_{2r}^{(-)}$ together with $M_{2j+1}^{(-)} = 0$ determine the first $2r+2$ Taylor coefficients through order $2r+1$).
   - Fixed the corner-cancellation explanation in Lemma 2.1 (formerly Lemma 3.1): non-bridge $z \in \{0,3\}$ $e_y$-dominoes at the four rail corners are perpendicular to the $z=2$ $e_x$-dominoes and cancel pairwise ($+\frac{1}{2} - \frac{1}{2} = 0$) across each end-bar, and explicitly covered odd $m$ (where $z=1$ and $z=2$ swap roles at the top corners).
   - Fixed the matrix symmetry relation in Gadget 1C of Theorem 2 (formerly Theorem 3): $M_2 = A_{\mathrm{odd}} A_{\mathrm{odd}}^{\odot 3} = J M_1 J$ (with $J = \begin{pmatrix} 0&1\\1&0\end{pmatrix}$), not $M_1^T$, since $(M_1)_{00} \neq (M_1)_{11}$.
   - Strengthened Lemma 2.2 (formerly Lemma 3.2, Construction 2 for $q = \pm i$) with a complete universal strip-by-strip analytical proof valid for all $n, m$, correcting the sign-flip explanation: $(z=0)\leftrightarrow(z=3)$ bridge-connector pairs cancel across adjacent $y$-slices, leaving only rail-($z\in\{1,2\}$) vs bridge/$t_*$-($z\in\{0,3\}$) cross-terms, where shifting $y_r = 5r+2$ by an odd integer flips $v(d_0), v(d_3)$ while leaving the $y$-independent vertical rail vectors $v(d_1), v(d_2)$ unchanged.
   - Tightened Theorem 3 (formerly Theorem 4): proved the matching $\Omega(V \log^2 V)$ lower bound for $\Theta(V \log^2 V)$, specified the unary encoding $1^L 0 1^M 0 1^N$ and input-length-indexed advice string $\alpha_n$ of size $O(n^9)$ (noting output bit-length $O(V^{4/3})$ for fixed $q \in \overline{\mathbb{Q}}\setminus\{0\}$ and $O(V^{7/3})$ for the full polynomial), proved $\mathsf{P}^f \subseteq \mathsf{P}/\mathrm{poly}$ explicitly via concatenated query-length advice $(\alpha_1, \dots, \alpha_{T(m)})$, and ensured self-reducibility of $\mathsf{SAT}$ across subformula sizes $\le m$ and fixed size $m(|x|)$ of $\varphi_{x,y}$ independent of $y$.
3. **Expanded `verify.py` checks and exact integer records:** Added explicit assertions for $\det(\mathcal{K}_{\mathrm{AA}}|_{x=0}) = \det(\mathcal{K}_{\mathrm{KS}})$, the gauge identity $K_{\mathrm{wb}} = D_W K_B D_B$, $|\mathcal{I}| = 4(L-1)(M-1)N(N-1)$, brute-force $P_{4,4,2}(q)$ vs transfer matrix, the Stirling Taylor derivative identity through order $3$, exact integer CRT $r = 1$ moments and full exact weighted transfer-matrix polynomials extended up to $4\times 4\times 10$ (deg $12$, 26-digit $P(1)$) and $4\times 4\times 12$ (deg $16$, 31-digit $P(1)$) with exact signed cumulants $\kappa_2^{(-)}, \kappa_4^{(-)}$ explaining the $N = 6 \to 8$ sign flip of $M_4^{(-)}$ (and corrected the $P_{4,4,8}(1), Z_0$ source attribution from `2507.22625` to the `.tex` source comment of `1912.12102`), upgraded $r = 2$ fourth-moment verification from float64-only to **exact integer CRT** (`compute_exact_M4_crt`, $\le 8\times 8$ minors over $\mathbb{F}_p$, up to $99{,}194$ minors on $4\times 4\times 2$), extended Lemma 0.1 spectral cubic scaling to $12\times 12\times 12$ ($V = 1728$, observing the turnover of $|M_2^{(-)}/P(-1)|/L^4$ between $L = 10$ and $L = 12$), plus the Gadget 1C identity $M_2 = J M_1 J$, odd-$m$ Lemma 2.1 checks ($m = 1, 3$), all $243/243$ even/odd band states of Construction 2 (plus $(z=0)\leftrightarrow(z=3)$ cancellation), and an independent raw-graph adjacency-list component & brute-force perfect-matching enumerator directly on $E(H)$ across Constructions 1 (1A, 1B, 1C), 2, and 3 ($K_{3,3}$ and $Q_3$).
