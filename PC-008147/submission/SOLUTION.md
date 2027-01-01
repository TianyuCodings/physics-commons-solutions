# Polynomial-Time Exact Signed Twist Moments for 3D Boxes, Complete Height-4 Spanning-Subgraph Complexity Dichotomy, and Uniform-Box Hardness Barrier (PC-8147)

## Result

Let $B = [0,L]\times[0,M]\times[0,N]$ ($LMN$ even) be a three-dimensional rectangular box, $Z_t(L,M,N)$ the number of domino tilings of $B$ with Milet–Saldanha twist $t \in \mathbb{Z}$, and $P_{L,M,N}(q) = \sum_{t \in \mathbb{Z}} Z_t(L,M,N) q^t \in \mathbb{Z}[q, q^{-1}]$. More generally, let $P_{L,M,N}(q; a,b,c) = \sum_{T} q^{\Tw(T)} a^{n_x(T)} b^{n_y(T)} c^{n_z(T)}$ be the anisotropic twist polynomial weighting $x$-, $y$-, $z$-dominoes by $a,b,c > 0$.

**Known background (not claimed as new; Proposition 0 below).** By Klivans–Saldanha ([1, Theorem 8]; [3, Section 3]), the generalized Kasteleyn Pfaffian/determinant evaluates the alternating twist sum $P_{L,M,N}(-1; a,b,c) = \pm \Pf(\mathcal{K}) = \pm\det(K_B(a,b,c))$. By Arora–Ayyer ([4, Theorem 5.1] at $x = 0$), $\det(\mathcal{K}) = \Pf(\mathcal{K})^2$ admits an explicit anisotropic cosine-product formula and exact polynomial factorizations across all even-volume parity classes (a perfect square when $L,M,N$ are all even, and factored through 2D Kasteleyn polynomials when one or two sides are odd). Combining these two known results with the twist-$0$ all-vertical tiling as $c \to \infty$ immediately fixes the global sign $+1$, giving $P_{L,M,N}(-1; a,b,c) > 0$ (strict even-twist excess and nonsingularity of $K_B$ for every even-volume box; Corollary 0.1). Using a real Clifford-anticommuting Kasteleyn matrix $\mathcal{K}_{\mathrm{KS}} = \mathcal{K}_1 + \mathcal{K}_2 + \mathcal{K}_3$ (in place of Arora–Ayyer's boustrophedon antidiagonal basis) additionally yields the closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$ (Lemma 0.1), which we use as an auxiliary spectral tool below.

Going beyond these known results, we establish **three new theorems** spanning both uniform rectangular boxes and spanning subgraphs ($\{0,1\}$-edge-weighted boxes) of constant height $N = 4$:

1. **Theorem 1 (Uniform-Box Polynomial-Time Exact Signed Twist Moments of Every Fixed Order).** For every fixed integer $r \ge 0$, the signed $2r$-th twist moment
   $$M_{2r}^{(-)}(L,M,N) := \sum_{t \in \mathbb{Z}} (-1)^t t^{2r} Z_t(L,M,N) = \left.\left(q\frac{d}{dq}\right)^{2r} P_{L,M,N}(q)\right|_{q=-1}$$
   (and hence, via $M_{2j+1}^{(-)} = 0$ and signed Stirling numbers of the first kind, the first $2r+2$ Taylor coefficients of $P_{L,M,N}(q)$ around $q = -1$, through order $2r+1$; as well as anisotropic weighted versions for integer or rational $a,b,c > 0$) is computable **exactly in $\mathbb{Z}$ in time polynomial in $V = LMN$** (and the bit-length of $a,b,c$), uniformly as all three side lengths grow. Specifically, prescribed-edge Kasteleyn minors combined with Chinese Remainder Theorem (CRT) reconstruction give certified bit complexity $\tilde{O}(V^{\max(4,\, 8r/3 + 1)})$ for fixed $r \ge 0$, and for $r = 1$ an explicit tensor contraction replaces the $|\mathcal{I}|^2$ tuple sum with $O(V^3)$ BLAS matrix contractions (matching the $O(V^3)$ per-prime inversion cost, $\tilde{O}(V^4)$ total bit complexity). This strictly extends uniform-box polynomial-time exact tractability beyond the single scalar $P_{L,M,N}(-1)$. Using this algorithm (cross-checked by an independent meet-in-the-middle $u = e_2$ cocycle transfer matrix and by Lemma 0.1's spectral inverse), we obtain new exact integer records including:
   - $P_{6,6,6}(-1) = 48469276850296186307812238525390625 = 220157391087140625^2$,
   - $M_2^{(-)}(6,6,6) = -55264056235478684492420966990625000$,
   - $P_{4,4,6}(-1) = 538011782596561 = 23195081^2$, $M_2^{(-)}(4,4,6) = -151770852613176$,
   - $P_{4,4,8}(-1) = 77535717520568217856 = 8805436816^2$, $M_2^{(-)}(4,4,8) = -32362558449834648176$,
   - $P_{4,4,10}(-1) = 11214102596788276795299481 = 3348746421691^2$, $M_2^{(-)}(4,4,10) = -6183943788363348237409608$,
   - $P_{4,4,12}(-1) = 1622961666192372189359991870361 = 1273955127228731^2$, $M_2^{(-)}(4,4,12) = -1111979319730462956111524027224$,
   - Full exact twist polynomials $P_{4,4,6}(q)$ (deg $6$, $P_{4,4,6}(1) = 932{,}814{,}464{,}901{,}633$), $P_{4,4,8}(q)$ (deg $10$, confirming $P_{4,4,8}(1) = 175{,}220{,}727{,}982{,}196{,}365{,}632$ and $Z_0 = 121{,}817{,}608{,}970{,}781{,}595{,}564$ noted in the `.tex` source of [8]), $P_{4,4,10}(q)$ (deg $12$, $P_{4,4,10}(1) = 32{,}983{,}893{,}365{,}927{,}357{,}595{,}999{,}561$), and $P_{4,4,12}(q)$ (deg $16$, $P_{4,4,12}(1) = 6{,}210{,}770{,}058{,}902{,}782{,}255{,}142{,}931{,}025{,}577$), whose signed cumulants $\kappa_2^{(-)} = M_2^{(-)}/P(-1)$ and $\kappa_4^{(-)} = M_4^{(-)}/P(-1) - 3(\kappa_2^{(-)})^2$ both grow linearly in $-N$ ($\approx -0.067\,N$, explaining the sign flip of $M_4^{(-)}$ from negative at $N \le 6$ to positive at $N \ge 8$ as $+3(\kappa_2^{(-)})^2 \propto +N^2$ overtakes $\kappa_4^{(-)}$); exact integer CRT $r = 2$ fourth moments $M_4^{(-)}$ over $\mathbb{F}_p$ (up to $8\times 8$ minors, $99{,}194$ minors on $4\times 4\times 2$); and spectral $M_2^{(-)}/P(-1)$ via Lemma 0.1 for cubic boxes up to $12\times 12\times 12$ ($-20.10107998$, where $|M_2^{(-)}/P(-1)|/L^4$ peaks at $L = 10$ [$0.00099110$] and turns down at $L = 12$ [$0.00096938$]).

2. **Theorem 2 (Complete Complexity Dichotomy for $\textsc{BoxSubgraphTwist}(q)$ at Constant Height $N=4$).** Let $\textsc{BoxSubgraphTwist}(q)$ be the problem of computing $P_H(q) = \sum_{T \in \mathcal{T}(H)} q^{\Tw(T)}$ for an input spanning subgraph $H \subseteq B = [0,L]\times[0,M]\times[0,4]$ (equivalently $\{0,1\}$-edge weights on a height-$4$ box, where every tiling of $H$ is a tiling of $B$ with exact box twist $\Tw(T) \in \mathbb{Z}$). For every fixed algebraic number $q \in \overline{\mathbb{Q}}\setminus\{0\}$:
   - If $q = -1$, $\textsc{BoxSubgraphTwist}(-1) \in \mathsf{FP}$ via $P_H(-1) = \varepsilon_B \det(K_H)$, with exact sign $\varepsilon_B \in \{+1,-1\}$ determined in $O(LM)$ time from the twist-$0$ all-vertical tiling.
   - If $q \in \overline{\mathbb{Q}}\setminus\{0, -1\}$, $\textsc{BoxSubgraphTwist}(q)$ is **$\mathsf{\#P}$-hard** under polynomial-time Turing reductions. In particular, conditional on $\mathsf{FP} \neq \mathsf{\#P}$, $q = -1$ is the **unique** tractable algebraic evaluation point on height-$4$ box spanning subgraphs (every other evaluation point, including $q = +1$, $q = \pm i$, and every root of unity $q = e^{2\pi i/k}$ for $k \ge 3$, is $\mathsf{\#P}$-hard).

3. **Theorem 3 (Uniform-Box Complexity Barrier).** On uniform rectangular boxes $(1^L, 1^M, 1^N) \mapsto P_{L,M,N}(q)$ (or the full coefficient list of $P_{L,M,N}$), the domain of instances of volume $LMN \le V$ is polynomially sparse of size $\Theta(V \log^2 V)$ with output bit-length $O(V^{4/3})$ for fixed $q \in \overline{\mathbb{Q}}\setminus\{0\}$ (and $O(V^{7/3})$ for the full coefficient list), so the uniform-box problem lies in $\mathsf{FP}/\mathrm{poly}$. Consequently, **no polynomial-time Turing reduction from any $\mathsf{\#P}$-hard (or $\mathsf{NP}$-hard) problem to uniform-box $P_{L,M,N}(q)$ can exist** unless the polynomial hierarchy collapses to $\mathsf{\Sigma}_2^p$.

## Claim

partial result

## Which open part

PC-8147 asks whether all coefficients of the twist polynomial $P_{L,M,N}(q) = \sum_t Z_t(L,M,N) q^t$ for **uniform rectangular boxes** $B = [0,L]\times[0,M]\times[0,N]$ can be computed exactly in time $\mathrm{poly}(LMN)$ uniformly as all three side lengths grow.

- **What remains open:** Deciding whether uniform-box $P_{L,M,N}(q)$ (or even $P_{L,M,N}(1)$) lies in $\mathsf{FP}$ uniformly as $L,M,N \to \infty$ remains open. Neither Theorem 2 nor any known result rules out a polynomial-time algorithm for uniform boxes: Theorem 2 proves $\mathsf{\#P}$-hardness only for spanning subgraphs of height-$4$ boxes (conditional on $\mathsf{FP} \neq \mathsf{\#P}$), and Theorem 3 explains formally why no standard $\mathsf{\#P}$-hardness reduction to uniform boxes can exist unless $\mathsf{PH} = \mathsf{\Sigma}_2^p$.
- **What is newly resolved here** (beyond the known product formula and parity factorizations of Arora–Ayyer [4, Theorem 5.1 at $x=0$] and the known signed-sum Pfaffian interpretation of Klivans–Saldanha [1, Theorem 8]; [3, Section 3]):
  1. On **uniform boxes**, Theorem 1 strictly expands uniform polynomial-time exact tractability beyond the single Pfaffian value $P_{L,M,N}(-1)$, proving that **every fixed-order signed twist moment** $M_{2r}^{(-)}(L,M,N)$ (equivalently the first $2r+2$ Taylor coefficients of $P_{L,M,N}(q)$ at $q = -1$, through order $2r+1$) is computable exactly in $\mathbb{Z}$ in time $\mathrm{poly}(LMN)$ uniformly as all three side lengths grow; together with the auxiliary closed-form 3D signed-sine-transform inverse (Lemma 0.1), this yields exact integer CRT computations for both $r = 1$ ($M_2^{(-)}$ up to $6\times 6\times 6$ and $4\times 4\times 12$) and $r = 2$ ($M_4^{(-)}$ via $\le 8\times 8$ minors over $\mathbb{F}_p$), full exact twist polynomials up to $4\times 4\times 12$, and spectral ratios up to $12\times 12\times 12$.
  2. On **$\{0,1\}$-weighted boxes / spanning subgraphs of constant height $N = 4$** (the natural non-sparse generalization where standard $\mathsf{\#P}$-hardness applies), Theorem 2 settles the **complete algebraic complexity dichotomy** for every $q \in \overline{\mathbb{Q}}\setminus\{0\}$, proving that $q = -1 \in \mathsf{FP}$ while every $q \neq -1$ (including $q = +1$, $q = \pm i$, and all roots of unity $q \neq -1$) is $\mathsf{\#P}$-hard.
  3. Theorem 3 establishes the formal $\mathsf{FP}/\mathrm{poly}$ / Karp–Lipton complexity barrier separating uniform boxes from $\{0,1\}$-weighted height-$4$ box spanning subgraphs.

## Derivation

### 0. Known Background (Proposition 0) and Auxiliary Spectral Inverse (Lemma 0.1)

Let $B = [0,L]\times[0,M]\times[0,N]$ with $V = LMN$ even, with cubes indexed by $(x,y,z) \in \{0,\dots,L-1\}\times\{0,\dots,M-1\}\times\{0,\dots,N-1\}$. Define the $n\times n$ skew-symmetric tridiagonal path matrix $T_n$ and alternating diagonal sign matrix $S_n$ by
$$(T_n)_{i,j} = \begin{cases} +1, & j = i+1, \\ -1, & j = i-1, \\ 0, & \text{otherwise}, \end{cases} \qquad S_n = \mathrm{diag}\bigl(1, -1, 1, -1, \dots, (-1)^{n-1}\bigr).$$
Consider the $V\times V$ real skew-symmetric adjacency matrix of $B$ with directional edge weights $a,b,c > 0$:
$$\mathcal{K}_{\mathrm{KS}}(a,b,c) = \mathcal{K}_1 + \mathcal{K}_2 + \mathcal{K}_3,$$
where
$$\mathcal{K}_1 = a\,(I_N \otimes I_M \otimes T_L), \qquad \mathcal{K}_2 = b\,(I_N \otimes T_M \otimes S_L), \qquad \mathcal{K}_3 = c\,(T_N \otimes S_M \otimes S_L).$$

**Proposition 0 (Known: Arora–Ayyer [4, Theorem 5.1 at $x=0$] and Klivans–Saldanha [1, Theorem 8]; [3, Section 3]).**
*For every even-volume box $B = [0,L]\times[0,M]\times[0,N]$ and all $a,b,c > 0$:*
1. *(Signed-sum Kasteleyn identity; Klivans–Saldanha [1, Theorem 8]; [3, Section 3, Definitions 3.1–3.2, Lemma 3.4, Corollary 3.5, Lemma 3.6]).* Let $K_B(a,b,c)$ be the $V/2 \times V/2$ white-to-black bipartite Kasteleyn matrix of $B$ with entries $(K_B)_{w,b} = (-1)^{\sum_{\ell < r} w_\ell}\, w_r$ for adjacent white $w$ and black $b = w \pm e_r$ (where $(w_1,w_2,w_3)=(a,b,c)$). There exists a global sign $\varepsilon_B \in \{+1,-1\}$ independent of $a,b,c$ such that
   $$\det\bigl(K_B(a,b,c)\bigr) = \varepsilon_B \sum_{T \in \mathcal{T}(B)} (-1)^{\Tw(T)} a^{n_x(T)} b^{n_y(T)} c^{n_z(T)} = \varepsilon_B\, P_{L,M,N}(-1; a,b,c).$$
   Furthermore, reordering vertices into white ($x+y+z$ even) followed by black ($x+y+z$ odd) puts $\mathcal{K}_{\mathrm{KS}}$ into block form $\begin{pmatrix} 0 & K_{\mathrm{wb}} \\ -K_{\mathrm{wb}}^T & 0 \end{pmatrix}$ with $K_{\mathrm{wb}} = D_W K_B D_B$ for explicit diagonal $\pm 1$ matrices $(D_W)_{w,w} = (-1)^{(w_x+w_y+w_z)/2}$ and $(D_B)_{b,b} = (-1)^{(b_x+b_y+b_z-1)/2}$, so $\det(\mathcal{K}_{\mathrm{KS}}(a,b,c)) = \det(K_{\mathrm{wb}})^2 = \det(K_B)^2 = P_{L,M,N}(-1; a,b,c)^2$.
2. *(Anisotropic product formula and parity factorizations; Arora–Ayyer [4, Theorem 5.1 at $x=0$]).* Every coordinate $2\times 2$ face of $\mathcal{K}_{\mathrm{KS}}$ has oriented edge-sign product $-1$ (Pfaffian orientation), just as in Arora–Ayyer's boustrophedon matrix $\mathcal{K}_{L,M,N}|_{x=0}$ ([4, Theorem 5.1 and remarks following it]), so after restoring standard coordinate vertex order the two skew-symmetric matrices are diagonally $\pm 1$ gauge-equivalent on the simply connected box ([3, Lemma 3.4]), giving $\det(\mathcal{K}_{\mathrm{KS}}(a,b,c)) = \det(\mathcal{K}_{L,M,N}|_{x=0}) = \mathcal{Z}_{L,M,N}(a,b,c; x=0)$ of [4, Theorem 5.1]:
   $$P_{L,M,N}(-1; a,b,c)^2 = \det\bigl(\mathcal{K}_{\mathrm{KS}}(a,b,c)\bigr) = \prod_{k=1}^{L}\prod_{s=1}^{M}\prod_{j=1}^{N} \left(4a^2\cos^2\frac{\pi k}{L+1} + 4b^2\cos^2\frac{\pi s}{M+1} + 4c^2\cos^2\frac{\pi j}{N+1}\right)^{1/2}.$$
   Grouping conjugate indices $m \leftrightarrow d+1-m$ (and using $\prod_{j=1}^{N/2} 4\cos^2\frac{\pi j}{N+1} = 1$ for even $N$) recovers the three exact even-volume parity-class factorizations in $\mathbb{Z}[a^2,b^2,c^2]$ from [4, Theorem 5.1] at $x=0$:
   - *All even ($2\mid L,M,N$):* $|P_{L,M,N}(-1;a,b,c)| = Q_{L,M,N}(a,b,c)^2$ with $Q_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$.
   - *One side odd ($L$ odd, $M,N$ even):* $|P_{L,M,N}(-1;a,b,c)| = T_{M,N}(b,c)\, R_{L,M,N}(a,b,c)^2$, where $T_{M,N}(b,c)$ is the 2D Kasteleyn domino polynomial of $[0,M]\times[0,N]$ and $R_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$.
   - *Two sides odd ($L,M$ odd, $N$ even):* $|P_{L,M,N}(-1;a,b,c)| = c^{N/2}\,\tilde{T}_{L,N}(a,c)\,\tilde{T}_{M,N}(b,c)\,(R^{(2)}_{L,M,N}(a,b,c))^2$, where $\tilde{T}_{L,N}(a,c) = c^{-N/2} T_{L,N}(a,c) \in \mathbb{Z}[a^2,c^2]$ and $R^{(2)}_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$.

*Verification of explicit gauge in part 1.* For any white cube $w=(w_x,w_y,w_z)$ ($w_x+w_y+w_z = 2k_w$) and adjacent black cube $b = w + \sigma e_r$ ($\sigma \in \{+1,-1\}$, $b_x+b_y+b_z = 2k_w + \sigma$), we have $(K_{\mathrm{wb}})_{w,b} = \sigma (K_B)_{w,b}$. Since $\lfloor (b_x+b_y+b_z)/2 \rfloor = k_w$ if $\sigma = +1$ and $k_w - 1$ if $\sigma = -1$, we have $(D_W)_{w,w}(D_B)_{b,b} = (-1)^{k_w + \lfloor (b_x+b_y+b_z)/2 \rfloor} = \sigma$, proving $K_{\mathrm{wb}} = D_W K_B D_B$ identically.

**Corollary 0.1 (Sign determination and nonsingularity).** *For every even-volume box $B$ and all $a,b,c > 0$, $P_{L,M,N}(-1; a,b,c) > 0$ strictly (in particular $Z_{\mathrm{even}}(L,M,N) > Z_{\mathrm{odd}}(L,M,N)$ and $K_B(a,b,c)$ is invertible).*

*Proof.* Because $LMN$ is even, at least one side $d \in \{L,M,N\}$ is even, so $\cos\frac{\pi m}{d+1} \neq 0$ for all $1 \le m \le d$ and every factor in Proposition 0 is strictly positive. Thus $P_{L,M,N}(-1; a,b,c)$ never vanishes on $(0,\infty)^3$ and has constant sign. By axis-permutation invariance of box twist ($T^{e_x} = T^{e_y} = T^{e_z}$; Milet–Saldanha [6, Proposition 3.3 and Lemma 6.2]), assume $N$ is even. As $c \to \infty$ with $a=b=1$, the unique tiling maximizing $n_z(T)$ is the all-vertical tiling $T_{\mathrm{vert}} = \{((x,y,2k),(x,y,2k+1))\}$, which has no horizontal dominoes and hence $\Tw(T_{\mathrm{vert}}) = 0$. Therefore $P_{L,M,N}(-1; 1,1,c) = +c^{V/2} + O(c^{V/2-2}) > 0$ for large $c$, fixing the global sign $+1$ everywhere on $(0,\infty)^3$. $\square$

**Lemma 0.1 (Auxiliary Tool: Real Clifford Anticommutation and Closed-Form 3D Signed-Sine-Transform Inverse).** *Let $W_n := \mathrm{diag}\bigl((-1)^{\lfloor x/2\rfloor}\bigr)_{x=0}^{n-1} U_n$ where $(U_n)_{x,k} = \sqrt{\frac{2}{n+1}}\sin\frac{\pi k(x+1)}{n+1}$ ($0 \le x < n$, $1 \le k \le n$) is the discrete sine orthogonal matrix, and set $W := W_N \otimes W_M \otimes W_L$. Then $-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2 = W\,\mathrm{diag}(\Lambda_{k,s,j}(a,b,c))\,W^T$ with $\Lambda_{k,s,j}(a,b,c) = 4a^2\cos^2\frac{\pi k}{L+1} + 4b^2\cos^2\frac{\pi s}{M+1} + 4c^2\cos^2\frac{\pi j}{N+1} > 0$, and $\mathcal{K}_{\mathrm{KS}}(a,b,c)$ admits the closed-form real inverse*
$$\mathcal{K}_{\mathrm{KS}}(a,b,c)^{-1} = -\mathcal{K}_{\mathrm{KS}}(a,b,c)\,\bigl(-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2\bigr)^{-1} = -\mathcal{K}_{\mathrm{KS}}(a,b,c)\, W\,\mathrm{diag}\bigl(\Lambda_{k,s,j}(a,b,c)^{-1}\bigr)\,W^T.$$

*Proof.* For every $n \ge 1$, $T_n S_n = -S_n T_n$ (since $T_n$ shifts index parity by $\pm 1$) and $S_n^2 = I_n$. Hence $\mathcal{K}_1, \mathcal{K}_2, \mathcal{K}_3$ pairwise anticommute:
$$\mathcal{K}_1\mathcal{K}_2 + \mathcal{K}_2\mathcal{K}_1 = ab\bigl(I_N \otimes T_M \otimes (T_L S_L + S_L T_L)\bigr) = 0,$$
$$\mathcal{K}_1\mathcal{K}_3 + \mathcal{K}_3\mathcal{K}_1 = ac\bigl(T_N \otimes S_M \otimes (T_L S_L + S_L T_L)\bigr) = 0,$$
$$\mathcal{K}_2\mathcal{K}_3 + \mathcal{K}_3\mathcal{K}_2 = bc\bigl(T_N \otimes (T_M S_M + S_M T_M) \otimes S_L^2\bigr) = 0.$$
All cross terms therefore vanish in $-\mathcal{K}_{\mathrm{KS}}^2$:
$$-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2 = a^2\bigl(I_N \otimes I_M \otimes (-T_L^2)\bigr) + b^2\bigl(I_N \otimes (-T_M^2) \otimes I_L\bigr) + c^2\bigl((-T_N^2) \otimes I_M \otimes I_L\bigr).$$
With $D_n = \mathrm{diag}(1, i, i^2, \dots, i^{n-1})$, direct check gives $D_n^{-1} T_n D_n = i A_{P_n}$, where $A_{P_n} = U_n\,\mathrm{diag}(2\cos\frac{\pi k}{n+1})\,U_n^T$ is the symmetric adjacency matrix of $P_n$. Thus $-T_n^2 = D_n A_{P_n}^2 D_n^{-1}$. Since $(A_{P_n}^2)_{x,y} = 0$ whenever $x \not\equiv y \pmod 2$, and $i^{x-y} = (-1)^{\lfloor x/2\rfloor - \lfloor y/2\rfloor}$ whenever $x \equiv y \pmod 2$, the real orthogonal matrix $W_n = \mathrm{diag}((-1)^{\lfloor x/2\rfloor}) U_n$ satisfies $W_n^T (-T_n^2) W_n = \mathrm{diag}(4\cos^2\frac{\pi k}{n+1})_{k=1}^n$. Tensoring gives $W^T(-\mathcal{K}_{\mathrm{KS}}^2) W = \mathrm{diag}(\Lambda_{k,s,j})$. Since every $\Lambda_{k,s,j} > 0$, multiplying $\mathcal{K}_{\mathrm{KS}}$ on the right by $-\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$ gives $(-\mathcal{K}_{\mathrm{KS}}^2)(-\mathcal{K}_{\mathrm{KS}}^2)^{-1} = I_V$. $\square$

*(Remark: In contrast to Arora–Ayyer's boustrophedon antidiagonal matrix $J_n$ and sequential $2\times 2$ complex similarity reductions in [4, Theorem 5.1], Lemma 0.1 gives a direct real separable inverse of $\mathcal{K}_{\mathrm{KS}}$, which extracts $K_{\mathrm{wb}}^{-1}$ and enables rapid spectral evaluation of $M_2^{(-)}/P(-1)$ on cubes up to $12\times 12\times 12$.)*

---

### 1. Proof of Theorem 1 (Exact Polynomial-Time Signed Twist Moments $M_{2r}^{(-)}$)

By reflection symmetry of the box ($x \mapsto L - 1 - x$; Milet–Saldanha [6, Lemma 3.2]), $Z_{-t}(L,M,N) = Z_t(L,M,N)$, so all odd signed moments vanish: $M_{2r+1}^{(-)}(L,M,N) = 0$. Since $q^k \frac{d^k}{dq^k} = \sum_{m=0}^k s(k, m)(q\frac{d}{dq})^m$ where $s(k,m)$ are the signed Stirling numbers of the first kind, evaluating at $q = -1$ gives
$$(-1)^k P_{L,M,N}^{(k)}(-1) = \sum_{\substack{0 \le m \le k \\ m\text{ even}}} s(k, m)\, M_m^{(-)}(L,M,N).$$
In particular, since $M_{2r+1}^{(-)} = 0$, the even moments $M_0^{(-)}, M_2^{(-)}, \dots, M_{2r}^{(-)}$ uniquely determine $P_{L,M,N}^{(k)}(-1)$ for all $0 \le k \le 2r+1$ (the first $2r+2$ Taylor coefficients around $q = -1$). By axis-permutation invariance of box twist ($T^{e_x} = T^{e_y} = T^{e_z}$; [6, Proposition 3.3 and Lemma 6.2]) and $Z_{-t} = Z_t$, permute the axes so that $N = \min(L,M,N) \le V^{1/3}$.

#### Step 1.1: Exact signed multi-edge correlation determinant (Matrix Determinant Lemma / Jacobi)
Let $K_B$ be the $n\times n$ ($n = V/2$) integer bipartite Kasteleyn matrix of $B$ with rows indexed by white cubes and columns indexed by black cubes, satisfying $\det(K_B) = \varepsilon_B P_B(-1) \neq 0$ (Proposition 0 and Corollary 0.1). For each horizontal edge $e = (w_e, b_e) \in \mathcal{E}_H$ ($|\mathcal{E}_H| \le 2V$), let $K_e := (K_B)_{w_e, b_e} \in \{+1,-1\}$, and define the edge correlation matrix on $\mathcal{E}_H$ by
$$G_{e, f} := K_e\, (K_B^{-1})_{b_e, w_f} \qquad (e, f \in \mathcal{E}_H).$$

**Lemma 1.1.** *For any tuple $S = \{e_1, \dots, e_m\} \subseteq \mathcal{E}_H$ of $m$ distinct edges,*
$$\sum_{\substack{T \in \mathcal{T}(B) \\ S \subseteq T}} (-1)^{\Tw(T)} = P_B(-1) \det\bigl(G_{e_p, e_q}\bigr)_{1 \le p,q \le m}.$$

*Proof.* Introduce formal variables $z_{e_1}, \dots, z_{e_m}$ multiplying the entries $(K_B)_{w_{e_p}, b_{e_p}}$ in $K_B$, and write $K(z) = K_B + \sum_{p=1}^m (z_{e_p} - 1) K_{e_p} u_{w_{e_p}} v_{b_{e_p}}^T$. By Proposition 0 (applied edge-by-edge via the Leibniz expansion of $\det K(z)$),
$$\det K(z) = \varepsilon_B \sum_{T \in \mathcal{T}(B)} (-1)^{\Tw(T)} \prod_{p : e_p \in T} z_{e_p}.$$
If two distinct edges $e_p, e_q \in S$ share a white vertex ($w_{e_p} = w_{e_q}$) or a black vertex ($b_{e_p} = b_{e_q}$), no tiling $T$ can contain both $e_p$ and $e_q$ (LHS $= 0$), while $(G_{e_a, e_b})_{1 \le a,b \le m}$ has two identical columns (if $w_{e_p} = w_{e_q}$) or proportional rows (if $b_{e_p} = b_{e_q}$), so RHS $= 0$. Otherwise $W_S = \{w_{e_1},\dots,w_{e_m}\}$ and $B_S = \{b_{e_1},\dots,b_{e_m}\}$ are each of size $m$. By the Weinstein–Aronszajn / Matrix Determinant Lemma,
$$\det K(z) = \det(K_B) \det\Bigl(I_m + \mathrm{diag}(z_{e_1}-1, \dots, z_{e_m}-1)\, G_S\Bigr) = \det(K_B)\det\Bigl(\mathrm{diag}(z_{e_1},\dots,z_{e_m})\,G_S + (I_m - G_S)\Bigr).$$
Extracting the coefficient of $z_{e_1}\cdots z_{e_m}$ gives $\det(K_B)\det(G_S) = \varepsilon_B P_B(-1)\det(G_S)$; dividing by $\varepsilon_B$ proves the lemma. (The identical proof holds for arbitrary anisotropic weights $a,b,c > 0$ using $K_e = (K_B(a,b,c))_{w_e, b_e}$.) $\square$

#### Step 1.2: Polynomial-time expansion of $M_{2r}^{(-)}(L,M,N)$ and exact CRT bit complexity
Following Milet–Saldanha ([6, Section 3]), orient each domino $d = (w, b)$ by the unit vector $v(d) := b - w \in \{\pm e_x, \pm e_y, \pm e_z\}$ pointing from its white cube ($x+y+z$ even) to its black cube ($x+y+z$ odd). Write the box twist as a quadratic form in horizontal-edge indicators $\mathbf{1}_e(T) \in \{0,1\}$:
$$\Tw(T) = \sum_{(e, f) \in \mathcal{I}} \tau(e, f)\, \mathbf{1}_e(T)\,\mathbf{1}_f(T), \qquad \tau(e,f) = \frac{1}{4}\det\bigl(v(f), v(e), e_z\bigr) \in \left\{\pm\frac{1}{4}\right\},$$
where $\mathcal{I}$ is the set of ordered pairs $(e, f)$ of perpendicular horizontal edges with $z(e) < z(f)$ sharing a unit square in their vertical projection (perpendicular horizontal dominoes share at most one projected unit square). Summing over $\binom{N}{2}$ layer pairs $z_1 < z_2$ and all pairs of $x$- and $y$-edges sharing a projected unit square gives $|\mathcal{I}| = 4(L-1)(M-1)N(N-1) < 4 L M N(N-1) < 4 V N \le 4 V^{4/3}$.

Expanding $\Tw(T)^{2r}$ (using $\mathbf{1}_e(T)^a = \mathbf{1}_e(T)$ for $a \ge 1$) and applying Lemma 1.1 to each distinct edge subset $S(p_1,\dots,p_{2r}) := \bigcup_{a=1}^{2r} \{e_a, f_a\}$ for $p_a = (e_a, f_a) \in \mathcal{I}$ (of size $|S| \le 4r$) yields
$$\frac{M_{2r}^{(-)}(L,M,N)}{P_B(-1)} = \sum_{(p_1, \dots, p_{2r}) \in \mathcal{I}^{2r}} \left(\prod_{a=1}^{2r} \tau(p_a)\right) \det\bigl(G_{S(p_1,\dots,p_{2r})}\bigr).$$
Each of the $|\mathcal{I}|^{2r} < (4 V^{4/3})^{2r} = O(V^{8r/3})$ terms evaluates a single determinant of size at most $4r \times 4r$ in $O(r^3) = O(1)$ field operations for fixed $r$.

To recover the **exact integer** $M_{2r}^{(-)}(L,M,N) \in \mathbb{Z}$ deterministically with zero floating-point error:
1. Every tiling of $B$ has $V/2$ dominoes and at most $6$ neighbor choices per white cube, so $0 < P_B(-1) \le P_B(1) \le 6^{V/2}$. By Milet's upper bound $|\Tw(T)| \le \frac{1}{16} V N$ ([7, Lemma 5.1 and Theorem 4]; restated as Proposition 6.1 in [1, Section 6]),
   $$|M_{2r}^{(-)}(L,M,N)| \le 6^{V/2}\left(\frac{V N}{16}\right)^{2r},$$
   so both $P_B(-1)$ and $M_{2r}^{(-)}$ have bit-length $O(V + r\log V)$.
2. Choose distinct primes $p_1, \dots, p_k > 4$ with $p_i \nmid P_B(-1)$ such that $\prod_{i=1}^k p_i > 2\cdot 6^{V/2}(VN/16)^{2r}$. Because $P_B(-1) \le 6^{V/2}$ has at most $O(V/\log V)$ distinct prime factors, scanning consecutive primes $> 4$ deterministically finds $k = O(V/\log V)$ valid primes of size $O(V)$ (each of bit-length $O(\log V)$) with $\det(K_B) \not\equiv 0 \pmod{p_i}$.
3. Over each $\mathbb{F}_{p_i}$, compute $\det(K_B) \bmod p_i$ and $K_B^{-1} \bmod p_i$ in $O(V^3)$ field operations, form $G \bmod p_i$, evaluate $M_{2r}^{(-)}/P_B(-1) \bmod p_i$ in $O(V^{8r/3})$ field operations, and multiply by $\det(K_B) \bmod p_i$ to obtain $(\varepsilon_B P_B(-1) \bmod p_i,\, \varepsilon_B M_{2r}^{(-)} \bmod p_i)$.
4. Reconstruct $\det(K_B) = \varepsilon_B P_B(-1)$ and $\varepsilon_B M_{2r}^{(-)}$ in $\mathbb{Z}$ via CRT. Since $P_B(-1) > 0$ (Corollary 0.1), $\varepsilon_B = \sgn(\det(K_B))$ is uniquely determined, yielding exact $P_B(-1)$ and $M_{2r}^{(-)} \in \mathbb{Z}$. Each prime uses $O(V^{\max(3,\, 8r/3)})$ field operations of bit cost $\tilde{O}(\log V)$, so across $k = O(V/\log V)$ primes the total bit complexity is $\tilde{O}(V^{\max(4,\, 8r/3 + 1)})$ uniformly in $L, M, N$. (For integer/rational weights $a,b,c > 0$, clearing denominators and replacing $6^{V/2}$ by $(6\max(a,b,c))^{V/2}$ gives runtime polynomial in $V$ and the bit-length of $(a,b,c)$.)

#### Step 1.3: Matrix-contracted algorithm for $r = 1$ ($M_2^{(-)}$)
For $r = 1$, writing $W_{ij} = \tau(e_i, e_j)$ ($W = W^T$, $W_{ii} = 0$) and $\Tw(T) = \frac{1}{2}\sum_{i,j} W_{ij}\mathbf{1}_{e_i}(T)\mathbf{1}_{e_j}(T)$ gives
$$\frac{M_2^{(-)}}{P_B(-1)} = \frac{1}{4} S_4 + S_3 + \frac{1}{2} S_2,$$
where $S_2 = \sum_{i,j} W_{ij}^2 \det G_{(i,j)}$, $S_3 = \sum_{i,j,k} W_{ij} W_{ik} \det G_{(i,j,k)}$, and $S_4 = \sum_{i,j,k,l} W_{ij} W_{kl} \det G_{(i,j,k,l)}$ (tuples with repeated indices contribute $0$ because two rows/columns of $G$ coincide). Expanding the $2\times 2$, $3\times 3$, and $4\times 4$ determinants by permutation cycle type reduces all three sums to matrix products of $G$, $G \odot G^T$, $W$, and $A := W \odot G$ (with $g_i := G_{ii}$):
- $S_2 = \sum_{i,j} W_{ij}^2 (g_i g_j - G_{ij}G_{ji})$;
- $S_3 = \sum_i g_i (Wg)_i^2 - \sum_i g_i \bigl(W(G\odot G^T)W\bigr)_{ii} - 2\langle (W\odot G\odot G^T)\mathbf{1},\, Wg\rangle + 2\operatorname{Tr}(A G A)$;
- $S_4 = \bigl(\sum_{i,j} W_{ij}(g_i g_j - G_{ij}G_{ji})\bigr)^2 - 4(Wg)^T (G\odot G^T)(Wg) + 2\operatorname{Tr}\bigl((W(G\odot G^T))^2\bigr) + 4\langle Wg,\, \mathrm{diag}(GAG + G^T A^T G^T)\rangle - 4\operatorname{Tr}((AG)^2) - 2\sum_{k,l} W_{kl}\langle G_{\cdot k}\odot G_{l\cdot}^T,\, W(G_{k\cdot}^T\odot G_{\cdot l})\rangle$.

Because $W$ has only $O(VN) = O(V^{4/3})$ nonzeros and at most $4N$ nonzeros per row, every dense contraction uses $O(E^3) = O(V^3)$ arithmetic operations via BLAS matrix multiplication and the final sparse contraction takes $O(E \cdot |\mathrm{nnz}(W)| \cdot N) = O(V^2 N^2) \le O(V^{8/3})$ operations, giving $O(V^3)$ per prime and $\tilde{O}(V^4)$ total bit complexity for exact $M_2^{(-)}(L,M,N) \in \mathbb{Z}$. $\square$

---

### 2. Proof of Theorem 2 (Complete Complexity Dichotomy for $\textsc{BoxSubgraphTwist}(q)$ at Height $N=4$)

Let $B = [0,L]\times[0,M]\times[0,4]$ ($L, M \ge 1$) and let $H \subseteq B$ be an input spanning subgraph ($V(H) = V(B)$ of all $4LM$ cubes, $E(H) \subseteq E(B)$ specified as input). Every tiling $T \in \mathcal{T}(H)$ is a tiling of $B$ and inherits the exact integer box twist $\Tw(T) \in \mathbb{Z}$. For any fixed $q \in \overline{\mathbb{Q}}\setminus\{0\}$, the output $P_H(q) \in \mathbb{Q}(q)$ has bit-length polynomial in $LM$ (since $|\Tw(T)| \le LM$ and $|\mathcal{T}(H)| \le 6^{2LM}$).

#### Case 1: $q = -1$ ($\mathsf{FP}$)
Restricting the bipartite Kasteleyn matrix $K_B$ of $B$ to $H$ by zeroing out edges not in $E(H)$ yields $K_H$. In the Leibniz expansion of $\det(K_B)$, every tiling $T \in \mathcal{T}(B)$ carries the exact sign $\varepsilon_B (-1)^{\Tw(T)}$ (Proposition 0), so restricting to $E(H)$ retains precisely the tilings of $H$ with the same signs:
$$P_H(-1) = \sum_{T \in \mathcal{T}(H)} (-1)^{\Tw(T)} = \varepsilon_B \det(K_H).$$
Since $N = 4$ is even, the all-vertical tiling $T_{\mathrm{vert}} = \{((x,y,0),(x,y,1)),\, ((x,y,2),(x,y,3))\}$ of $B$ has $\Tw(T_{\mathrm{vert}}) = 0$, so $\varepsilon_B = \sgn(\sigma_{T_{\mathrm{vert}}})\prod_{e \in T_{\mathrm{vert}}} (K_B)_e$ is computable in $O(LM)$ time. Computing $\det(K_H) \in \mathbb{Z}$ via fraction-free Gaussian elimination or CRT computes $P_H(-1)$ in $\mathsf{FP}$.

#### Case 2: $q \in \overline{\mathbb{Q}}\setminus\{0, \pm 1, \pm i\}$ ($\mathsf{\#P}$-hard via Construction 1)
Construct an explicit height-$4$ **Rail-and-Bridge** spanning subgraph $H_{\mathrm{RB}}(n, \mathcal{B}) \subseteq [0, 4n]\times[0, 3m+2]\times[0, 4]$ parameterized by $n$ rails ($u \in \{0,\dots,n-1\}$) and an ordered list $\mathcal{B} = ((u_0,v_0), \dots, (u_{m-1}, v_{m-1}))$ of $m$ bridges with $0 \le u_r < v_r \le n-1$:
1. **Vertex rails $L_u$ ($z=1$) and frozen twins $L_u^*$ ($z=2$):** For each $u \in \{0,\dots,n-1\}$, $L_u$ is the even simple rectangular cycle in plane $z=1$ bounding $[4u, 4u+3] \times [0, 3m+1]$ (traversed starting at $(4u,0,1)$ along $+x$, $+y$, $-x$, $-y$; length $6m+8$). Its two perfect matchings $L_u^{(0)}$ and $L_u^{(1)}$ are indexed by $x_u \in \{0,1\}$. Directly above it at $z=2$, place the frozen matching $L_u^* := L_u^{(0)} + e_z$ (isolated edges in $H_{\mathrm{RB}}$).
2. **Edge bridges $L_{e_r}$:** For each $r \in \{0,\dots,m-1\}$ with $(u_r, v_r)$, place $L_{e_r}$ in slice $y_r := 3r + 2$ as the vertical rectangular cycle in the $xz$-plane spanning $x \in [x_L, x_R] := [4u_r + 2,\, 4v_r + 1]$ and $z \in [0, 3]$ (traversed from $(x_L, y_r, 0)$ along $+x$, $+z$, $-x$, $-z$). Since $x_R - x_L = 4(v_r - u_r) - 1$ is odd, this cycle has even length and two matchings $B_r^{(0)}, B_r^{(1)}$ indexed by $s_r \in \{0,1\}$. Note $x_L = 4u_r + 2$ lies strictly inside rail $L_{u_r}$ and $x_R = 4v_r + 1$ lies strictly inside rail $L_{v_r}$.
3. **Explicit frozen complement $t_*$:** Partition all remaining cubes of $B \setminus \bigcup_u (L_u \cup L_u^*) \setminus \bigcup_r L_{e_r}$ into isolated edges of $H_{\mathrm{RB}}$:
   - In bridge slice $y_r = 3r+2$: at $z \in \{0,3\}$, pair $(2k, y_r, z)-(2k+1, y_r, z)$ for $x \in [0, x_L - 1]$ (even length $4u_r+2$) and $x \in [x_R+1, 4n-1]$ (even length $4(n-v_r)-2$); at $z \in \{1,2\}$, place vertical dominoes $((x, y_r, 1), (x, y_r, 2))$ for every $x \notin \{x_L, x_R\}$ not on a rail.
   - In non-bridge slice pairs $(y_a, y_b) = (3b, 3b+1)$ ($b = 0,\dots,m$): for each $u$ and $x \in \{4u, 4u+3\}$, place $e_y$-dominoes $((x, y_a, z), (x, y_b, z))$ at $z \in \{0,3\}$; for $x \in \{4u+1, 4u+2\}$, at end-bars $y \in \{0, 3m+1\}$ place $e_x$-dominoes $((4u+1, y, z), (4u+2, y, z))$ at $z \in \{0,3\}$, and elsewhere place vertical pairs $(0,1)$ and $(2,3)$.

The spanning subgraph $H_{\mathrm{RB}}$ is the disjoint union of the $n$ cycles $L_u$, the $m$ cycles $L_{e_r}$, and the isolated edges of $t_* \cup \bigcup_u L_u^*$, so its $2^{n+m}$ tilings $T(x, s)$ are indexed bijectively by $(x, s) \in \{0,1\}^n \times \{0,1\}^m$.

**Lemma 2.1 (Exact Twist Formula for Construction 1).** *For every $(x, s) \in \{0,1\}^n \times \{0,1\}^m$,*
$$\Tw\bigl(T(x, s)\bigr) = \sum_{r=0}^{m-1} (-1)^r \cdot 2\, s_r\, (x_{u_r} - x_{v_r}).$$

*Proof.* In every tiling $T(x, s)$:
1. The horizontal dominoes at $z = 3$ are the exact vertical translate ($z \mapsto z+3$) of those at $z = 0$, so $v(d_3) = -v(d_0)$. Thus $(z=0, z=3)$ pairs contribute $0$, while any horizontal domino $d_{\mathrm{mid}}$ at $z \in \{1,2\}$ sandwiched between $d_0$ and $d_3$ receives $\frac{1}{4}\det(v(d_{\mathrm{mid}}), v(d_0), e_z) + \frac{1}{4}\det(-v(d_0), v(d_{\mathrm{mid}}), e_z) = \frac{1}{2}\det(v(d_{\mathrm{mid}}), v(d_0), e_z)$.
2. Between $z = 1$ and $z = 2$ on rail $u$: if $x_u = 0$, $L_u^{(0)}$ and $L_u^*$ have opposite vectors $v(d_1) = -v(d_2)$ everywhere, so both $(z=1,z=2)$ pairs and all interactions with $z \in \{0,3\}$ cancel identically. If $x_u = 1$, shifting along the vertical sides reverses $v(d_1)$ so $v(d_1) = v(d_2)$, which equals $-e_y$ uniformly on $x = 4u$ and $+e_y$ uniformly on $x = 4u+3$. At the two bottom corners $(4u, 0)$ and $(4u+3, 0)$, the $z=1$ $e_y$-dominoes have opposite vectors ($\mp e_y$) while the $z=2$ $e_x$-dominoes share $+e_x$, so both their $(z=1, z=2)$ contributions ($-\frac{1}{4} + \frac{1}{4} = 0$) and the $(z=0,3)\leftrightarrow(z=2)$ contributions against the $z=0,3$ $e_y$-dominoes (whose $v(d_0)$ are $\pm e_y$, giving $+\frac{1}{2} - \frac{1}{2} = 0$) cancel pairwise; the identical cancellation holds at the top corners $(4u, 3m+1)$ and $(4u+3, 3m+1)$ (for even $m$, directly as at the bottom; for odd $m$, where $3m+1$ is even, the roles of $z=1$ and $z=2$ swap at the top corners—$L_u^*$ carries $e_y$-dominoes and $L_u^{(1)}$ carries $e_x$-dominoes—so both the $(z=1,z=2)$ and $(z=0,3)\leftrightarrow(z=1)$ contributions still cancel pairwise). Away from those four corners in non-bridge slices, all $z \in \{0,3\}$ dominoes overlapping rails are parallel to the rail edges beneath/above them and contribute $0$.
3. In bridge slice $y_r = 3r+2$ (where $(-1)^{y_r} = (-1)^r$), every unshifted $(2k, 2k+1)$ domino at $z=0$ has $v(d_0) = (-1)^r e_x$, while every shifted $(2k-1, 2k)$ domino (occurring solely for $x \in [x_L+1, x_R-1] = [4u_r+3, 4v_r]$ when $s_r = 1$) has $v(d_0) = -(-1)^r e_x$. Each crossing of a vertical side of rail $w$ contributes $x_w \det(\mp e_y, v(d_0), e_z)$:
   - For $w < u_r$, $w > v_r$, or $u_r < w < v_r$, both sides $4w, 4w+3$ see the same $v(d_0)$ while $v(d_2) = \mp e_y$ has opposite signs, summing to $0$.
   - For $w = u_r$, the left side $4u_r$ sees fixed $v(d_0) = (-1)^r e_x$ (contributing $+(-1)^r x_{u_r}$) while the right side $4u_r+3$ lies inside bridge $r$ and sees $v(d_0) = (-1)^{r+s_r} e_x$ (contributing $-(-1)^{r+s_r} x_{u_r}$), totaling $(-1)^r x_{u_r}(1 - (-1)^{s_r}) = +(-1)^r \cdot 2 s_r x_{u_r}$.
   - For $w = v_r$, the left side $4v_r$ lies inside bridge $r$ ($+(-1)^{r+s_r} x_{v_r}$) and the right side $4v_r+3$ is fixed ($-(-1)^r x_{v_r}$), totaling $-(-1)^r \cdot 2 s_r x_{v_r}$.

Summing over $r = 0,\dots,m-1$ proves Lemma 2.1. $\square$

Summing $q^{\Tw(T(x,s))}$ over $s \in \{0,1\}^m$ yields
$$P_{H_{\mathrm{RB}}}(q) = \sum_{x \in \{0,1\}^n} \prod_{r=0}^{m-1} (A_{r \bmod 2})_{x_{u_r}, x_{v_r}}, \qquad A_{\mathrm{even}} = \begin{pmatrix} 2 & 1 + q^{-2} \\ 1 + q^2 & 2 \end{pmatrix}, \quad A_{\mathrm{odd}} = A_{\mathrm{even}}^T = J A_{\mathrm{even}} J,$$
where $J = \begin{pmatrix} 0&1\\1&0\end{pmatrix}$. Let $t := q + q^{-1}$. Since $q \notin \{0, \pm 1, \pm i\}$, we have $t^2 = (1+q^2)(1+q^{-2}) \notin \{0, 4\}$. Given any simple graph (or multigraph without self-loops) $G = (V, E)$, we implement symmetric two-state Ising edge interactions $W(y) = c\begin{pmatrix} y & 1 \\ 1 & y \end{pmatrix}$ ($c \neq 0$) in height $N = 4$:
- **Gadget 1A (generic $q$, $y_A \notin \{-1, \pm i\}$):** Assign each edge $e = (u,v)$ ($u < v$) two consecutive bridges (one even $r$, one odd $r$). The effective edge matrix is
  $$A_{\mathrm{even}} \odot A_{\mathrm{odd}} = \begin{pmatrix} 4 & t^2 \\ t^2 & 4 \end{pmatrix} = t^2 \begin{pmatrix} y_A & 1 \\ 1 & y_A \end{pmatrix}, \qquad y_A := \frac{4}{t^2} \notin \{0, 1, \infty\}.$$
- **Gadget 1B ($y_A = \pm i$, i.e., $t^2 = \mp 4i$):** Order the original rails $0,\dots,n-1$, and for each edge $e = (u,v)$ ($u < v$), insert two fresh auxiliary rails $w_{e,1}, w_{e,2}$ immediately to the right of $u$, so $\mathrm{pos}(u) < \mathrm{pos}(w_{e,1}) < \mathrm{pos}(w_{e,2}) < \mathrm{pos}(v)$ simultaneously for every edge (including parallel edges). Attach 4 consecutively interleaved bridges per edge: $(u, w_{e,1})$ even, $(u, w_{e,2})$ odd, $(w_{e,1}, v)$ even, $(w_{e,2}, v)$ odd. Summing out $x_{w_{e,1}}, x_{w_{e,2}}$ yields
  $$(A_{\mathrm{even}}^2) \odot (A_{\mathrm{odd}}^2) = \begin{pmatrix} (4+t^2)^2 & 16 t^2 \\ 16 t^2 & (4+t^2)^2 \end{pmatrix} = 16 t^2 \begin{pmatrix} y_B & 1 \\ 1 & y_B \end{pmatrix}, \qquad y_B = \frac{(y_A + 1)^2}{4 y_A} = \frac{(1 \pm i)^2}{\pm 4i} = \frac{1}{2}.$$
- **Gadget 1C ($y_A = -1$, i.e., $t^2 = -4$):** Using the same auxiliary rail layout, attach 8 consecutively interleaved bridges per edge: one even $(u, w_{e,1})$, one odd $(u, w_{e,2})$, followed by three even $(w_{e,1}, v)$ interleaved with three odd $(w_{e,2}, v)$. Let $M_1 := A_{\mathrm{even}}\, A_{\mathrm{even}}^{\odot 3}$ and $M_2 := A_{\mathrm{odd}}\, A_{\mathrm{odd}}^{\odot 3}$. Since $A_{\mathrm{odd}} = J A_{\mathrm{even}} J$ and $J^2 = I_2$, we have $M_2 = J M_1 J$ (swapping $(0,0) \leftrightarrow (1,1)$ and $(0,1) \leftrightarrow (1,0)$). Direct multiplication gives $(M_1)_{00} = 16 + t^2(1+q^2)^2$, $(M_1)_{11} = 16 + t^2(1+q^{-2})^2$, $(M_1)_{01} = 2(1+q^{-2})((1+q^{-2})^2 + 4)$, $(M_1)_{10} = 2(1+q^2)((1+q^2)^2 + 4)$. At $t^2 = -4$, we have $q^2 + q^{-2} = t^2 - 2 = -6$, $(1+q^2)^2 + (1+q^{-2})^2 = (q^4+q^{-4}) + 2(q^2+q^{-2}) + 2 = 34 - 12 + 2 = 24$, and $(1+q^2)^2(1+q^{-2})^2 = t^4 = 16$, so summing out $x_{w_{e,1}}, x_{w_{e,2}}$ produces the symmetric matrix
  $$M_1 \odot M_2 = \begin{pmatrix} (M_1)_{00}(M_1)_{11} & (M_1)_{01}(M_1)_{10} \\ (M_1)_{01}(M_1)_{10} & (M_1)_{00}(M_1)_{11} \end{pmatrix} = \begin{pmatrix} 256 + 16(-4)(24) + (-4)^4 & 4(-4)(16 + 4\cdot 24 + 16) \\ 4(-4)(16 + 4\cdot 24 + 16) & 256 + 16(-4)(24) + (-4)^4 \end{pmatrix} = (-2048)\begin{pmatrix} 1/2 & 1 \\ 1 & 1/2 \end{pmatrix},$$
  again with $y_C = \frac{1}{2}$ and $c = -2048 \neq 0$.

In every subcase of $q \in \overline{\mathbb{Q}}\setminus\{0,\pm 1,\pm i\}$, we obtain a polynomial-time reduction from $Z_{W(y)}(G) = c^{|E|} \sum_{j=0}^{|E|} N_j(G) y^j$ with $y \in \overline{\mathbb{Q}}\setminus\{0, 1, -1, i, -i\}$ (where $N_j(G)$ counts 2-colorings of a simple graph $G$ with $j$ monochromatic edges). If $y$ is a root of unity ($y = e^{i\theta}$, $\theta \notin \frac{\pi}{2}\mathbb{Z}$), apply one $2$-stretch (replace each edge of $G$ by a path of length $2$): the effective edge matrix becomes $W(y)^2 = (2 c^2 y)\begin{pmatrix} y' & 1 \\ 1 & y' \end{pmatrix}$ with $y' = \frac{y+y^{-1}}{2} = \cos\theta \in (-1, 1)\setminus\{0\}$, which is not a root of unity. Thus we may assume $y_0 \in \mathbb{Q}(q)\setminus\{0\}$ is not a root of unity, so $y_0^1, y_0^2, \dots, y_0^{|E|+1}$ are pairwise distinct. For $k = 1,\dots,|E|+1$, replacing each edge of $G$ by $k$ parallel edges (or $k$ parallel 2-paths when a 2-stretch was applied; in either case a loopless graph realized in polynomial volume in height $4$) gives $\sum_{j=0}^{|E|} N_j(G)(y_0^k)^j = c_0^{-k|E|} Z_{W(y_0)}(G^{(k)})$. Because $1 \le k \le |E|+1$ and $0 \le j \le |E|$, the Vandermonde entries $y_0^{kj}$ and scalings $c_0^{-k|E|}$ have bit-length $O(|E|^2)$ in the fixed number field $\mathbb{Q}(q)$, so solving this $(|E|+1)\times(|E|+1)$ nonsingular Vandermonde linear system in polynomial time recovers all $N_j(G)$ and hence evaluates $Z_{\binom{2\ 1}{1\ 2}}(G) = \sum_{j=0}^{|E|} N_j(G) 2^j$, which is $\mathsf{\#P}$-hard on simple graphs by Kotek [10, Theorem 1 at $(\gamma,\delta) = (2,1)$] (and Bulatov–Grohe, stated as [9, Theorem 2.1]).

#### Case 3: $q = \pm i$ ($\mathsf{\#P}$-hard via Construction 2 — 3-State Theta-Rails and Theta-Bridges)
At $q = \pm i$, $t = q + q^{-1} = 0$, so 2-state rail-and-bridge loops degenerate. We resolve $q = \pm i$ with an explicit 3-state height-$4$ construction $H_3(G) \subseteq [0, 8n]\times[0, 10m+2]\times[0, 4]$:
1. **3-state Theta-Rails $\Theta_u$ ($z=1$) and frozen twins $\Theta_u^*$ ($z=2$):** For each vertex $u \in \{0,\dots,n-1\}$, $\Theta_u$ is a theta-graph in plane $z = 1$ with endpoints $w_u = (8u+3, 0, 1)$ (white) and $b_u = (8u+3, M-1, 1)$ (black, $M = 10m+2$) joined by three internally disjoint paths of even interior length ($M+4$, $M-2$, $M+4$): the left branch running along $x = 8u$, the middle branch along $x = 8u+3$, and the right branch along $x = 8u+6$. It has **exactly three** perfect matchings $T_L, T_M, T_R$ indexed by $a_u \in \{0,1,2\}$. Directly above $\Theta_u$ at $z = 2$, place the frozen twin $\Theta_u^* := T_M + e_z$ (fixed to state $1$).
2. **Paired 3-state Theta-Bridges:** Duplicate each edge $e_j = (u_j, v_j)$ ($u_j < v_j$) of $G$ twice consecutively at $r = 2j, 2j+1$ ($m_{\mathrm{tot}} = 2m$). Bridge $r$ sits in the 3-slice band $Y_r = \{y_r, y_r+1, y_r+2\}$ with $y_r := 5r + 2$ ($y_r \equiv r \pmod 2$), as a 3-state theta-graph between $w_r = (8u_r+2, y_r+1, 3)$ and $b_r = (8v_r+5, y_r+1, 3)$:
   - *Middle branch ($c_r = 1$):* straight along $y = y_r+1, z = 3$ from $x = 8u_r+3$ to $8v_r+4$ (interior length $8(v_r-u_r)+2$, even).
   - *Left branch ($c_r = 0$, in slice $y_r$):* drops vertically at $x = 8u_r+2$ ($z=3\to 0$, strictly inside the left loop of $\Theta_{u_r}$), runs along $z=0$ from $8u_r+3$ to $8v_r+1$, rises vertically at $x = 8v_r+1$ ($z=0\to 3$, strictly inside the left loop of $\Theta_{v_r}$), and connects along $z=3$ to $8v_r+5$ (interior length $8(v_r-u_r)+10$, even).
   - *Right branch ($c_r = 2$, in slice $y_r+2$):* steps from $(8u_r+2, y_r+2, 3)$ to $(8u_r+4, y_r+2, 3)$ at $z=3$, drops vertically at $x = 8u_r+4$ ($z=3\to 0$, strictly inside the right loop of $\Theta_{u_r}$), runs along $z=0$ from $8u_r+5$ to $8v_r+5$, and rises vertically at $x = 8v_r+5$ ($z=0\to 3$, strictly inside the right loop of $\Theta_{v_r}$; interior length $8(v_r-u_r)+10$, even).
   Thus each bridge has exactly 3 matchings indexed by $c_r \in \{0,1,2\}$.
3. **Explicit complement tiling $t_*$:** Every remaining strip at $z \in \{0,3\}$ in slices $Y_r$ has even length and is tiled by $e_x$-dominoes; all free $(z=1,2)$ columns in $Y_r$ take vertical $(1,2)$ dominoes; non-bridge slice pairs $(5b, 5b+1)$ take $e_y$-dominoes on rail bars $\{8u, 8u+3, 8u+6\}$ at $z \in \{0,3\}$, $e_x$-dominoes at end-bars $y \in \{0, M-1\}$, and vertical pairs $(0,1),(2,3)$ on all remaining columns (including the separator $8u+7$).

Hence the $3^{n + 2m}$ tilings $T(a, c)$ of $H_3(G)$ are indexed bijectively by $(a, c) \in \{0,1,2\}^n \times \{0,1,2\}^{2m}$.

**Lemma 2.2 (Exact Universal Twist Decomposition for Construction 2).** *For all $n, m$ and every $(a, c) \in \{0,1,2\}^n \times \{0,1,2\}^{2m}$, all twist contributions outside $\bigcup_r Y_r$ vanish identically. Inside band $Y_r$ (bridge $r$ between $u_r < v_r$), partitioning $x \in [0, 8n)$ into rail strips $S_w := [8w, 8w+7]$, every strip $S_w$ with $w \notin \{u_r, v_r\}$ contributes $0$ regardless of $(a_w, c_r)$, and the exact band twist is*
$$\Tw_{Y_r}(a_{u_r}, a_{v_r}, c_r) = (-1)^r \cdot 2\Bigl[(\mathbf{1}_{a_{u_r}=2} - \mathbf{1}_{a_{u_r}=0}) + (\mathbf{1}_{a_{v_r}=0} - \mathbf{1}_{a_{v_r}=2}) + \mathbf{1}_{c_r=0}(\mathbf{1}_{a_{u_r}=0} - \mathbf{1}_{a_{v_r}=0}) + \mathbf{1}_{c_r=2}(\mathbf{1}_{a_{v_r}=2} - \mathbf{1}_{a_{u_r}=2})\Bigr].$$

*Proof.* Because the twist is an additive sum over unit squares $(x, y) \in [0, 8n)\times[0, M)$, we evaluate each region separately:
1. *Outside $\bigcup_r Y_r$ (non-bridge slice pairs $(5b, 5b+1)$):* On each rail $\Theta_w$, if $a_w = 1$ then $v(d_1) = -v(d_2)$ everywhere and all contributions vanish; if $a_w = 0$ (resp. $a_w = 2$), $v(d_1) + v(d_2)$ is supported solely on the left loop $\{8w, 8w+3\}$ (resp. right loop $\{8w+3, 8w+6\}$), with opposite $e_y$ signs on the two vertical bars, and the exact same corner cancellations as in Lemma 2.1 apply at $y = 0$ and $y = M-1$. Hence every non-bridge slice pair contributes $0$.
2. *Inside $Y_r$, strips $S_w$ with $w \notin \{u_r, v_r\}$:* All vertical drops/rises and $e_y$-connectors of bridge $r$ occur exclusively inside $S_{u_r}$ and $S_{v_r}$. Thus on any strip $S_w$ ($w \notin \{u_r, v_r\}$), in every slice $y \in Y_r$ and both $z = 0$ and $z = 3$, all three rail bars $\{8w, 8w+3, 8w+6\}$ lie inside a single uniform parity run of $e_x$-dominoes, so the two shifted bars of $\Theta_w$ (which carry opposite $v(d_1)+v(d_2) = \mp 2e_y$) cancel identically to $0$.
3. *Inside $Y_r$, endpoint strips $S_{u_r}$ and $S_{v_r}$:* First, every $(z=0)\leftrightarrow(z=3)$ self-interaction vanishes identically: the only $e_y$-dominoes at $z \in \{0,3\}$ in $Y_r$ are the $z=3$ bridge connectors spanning two adjacent $y$-slices $(y_r, y_r+1)$ or $(y_r+1, y_r+2)$, and directly beneath each connector at $z=0$ lie two $(2k, 2k+1)$ $e_x$-dominoes on consecutive $y$-slices with opposite vectors $v(d_0) = \pm e_x$, cancelling pairwise ($+1-1=0$). Thus every nonzero twist contribution in $Y_r$ is a cross-pair between a vertical rail bar at $z \in \{1,2\}$ and a bridge/$t_*$ $e_x$-domino at $z \in \{0,3\}$. On $S_{u_r} \times Y_r$ and $S_{v_r} \times Y_r$, the local domino configuration depends **solely** on $(a_{u_r}, c_r)$ (resp. $(a_{v_r}, c_r)$) and $r \bmod 2$: shifting $x$ by multiples of $8$ and $y_r$ by multiples of $2$ preserves all checkerboard parities, while along each vertical rail bar $v(d_1) = v(d_2) = \pm e_y$ is constant in $y$, so shifting $y_r = 5r+2$ by an odd integer reverses every $z\in\{0,3\}$ $e_x$-domino vector $v(d_0), v(d_3)$ while leaving $v(d_1), v(d_2)$ unchanged, multiplying every cross-term by $(-1)^r$. Evaluating the $9$ local states $(a_{u_r}, c_r) \in \{0,1,2\}^2$ on $S_{u_r} \times Y_r$ for $r$ even gives:
   - $a_{u_r} = 1$: $0$ for all $c_r$;
   - $a_{u_r} = 0$: $0$ if $c_r = 0$, and $-2$ if $c_r \in \{1,2\}$ (i.e., $2(-\mathbf{1}_{a_{u_r}=0} + \mathbf{1}_{c_r=0}\mathbf{1}_{a_{u_r}=0})$);
   - $a_{u_r} = 2$: $+2$ if $c_r \in \{0,1\}$, and $0$ if $c_r = 2$ (i.e., $2(\mathbf{1}_{a_{u_r}=2} - \mathbf{1}_{c_r=2}\mathbf{1}_{a_{u_r}=2})$);
   and symmetrically on $S_{v_r} \times Y_r$ for $r$ even:
   - $a_{v_r} = 1$: $0$ for all $c_r$;
   - $a_{v_r} = 0$: $0$ if $c_r = 0$, and $+2$ if $c_r \in \{1,2\}$;
   - $a_{v_r} = 2$: $-2$ if $c_r \in \{0,1\}$, and $0$ if $c_r = 2$.
   Multiplying by $(-1)^r$ and summing the two strips gives the exact formula for all $n, m$ (independently checked across all $243$ strip-and-band states covering both even $r=0$ and odd $r=1$ in `verify.py`). $\square$

Because each edge $e_j = (u_j, v_j)$ receives two consecutive bridges $r = 2j$ (even) and $r = 2j+1$ (odd), the $c$-independent base terms cancel identically in $\Tw(T(a,c))$. Evaluating at $q = \pm i$ (where $q^{\pm 2} = -1$) and summing over a single bridge state $c_r \in \{0,1,2\}$ yields
$$B(\pm i) = \begin{pmatrix} 3 & 1 & -1 \\ 1 & 3 & 1 \\ -1 & 1 & 3 \end{pmatrix}, \qquad B(\pm i)^{\odot 2} = \begin{pmatrix} 9 & 1 & 1 \\ 1 & 9 & 1 \\ 1 & 1 & 9 \end{pmatrix}.$$
Hence for every graph (or multigraph without self-loops) $G$,
$$P_{H_3(G)}(+i) = P_{H_3(G)}(-i) = \sum_{a \in \{0,1,2\}^{V(G)}} \prod_{(u,v) \in E(G)} \bigl(9\,\mathbf{1}_{a_u = a_v} + \mathbf{1}_{a_u \neq a_v}\bigr) = Z_{\mathrm{Potts}}(G; 3, y = 9).$$
Since $A = \begin{pmatrix} 9&1&1\\1&9&1\\1&1&9 \end{pmatrix}$ is connected, symmetric, nonnegative, non-bipartite, and has rank $3 > 1$ (and any self-loop contributes a constant factor $9$ independent of the coloring, so loopless multigraphs suffice), computing $Z_{\mathrm{Potts}}(G; 3, 9)$ is $\mathsf{\#P}$-hard by Bulatov–Grohe ([9, Theorem 2.1]); equivalently, $k$-thickening ($k = 1,\dots,|E|+1$) and Vandermonde interpolation at $x_k = 9^k$ directly recovers $\#\text{3-COLORING}(G) = Z_{\mathrm{Potts}}(G; 3, 0)$ on simple graphs.

#### Case 4: $q = +1$ ($\mathsf{\#P}$-hard via Construction 3 — Height-4 General Cubic-Bipartite Embedding)
Counting perfect matchings $|\mathrm{PM}(G)|$ of simple cubic (3-regular) bipartite graphs $G = (A \sqcup B, E)$ with $|A| = |B| = n$ and $m = |E| = 3n$ is $\mathsf{\#P}$-complete (Dagum–Luby 1992; stated as Theorem 2.1 in Pak–Yang [5]). Given such $G$, find a perfect matching $M_0$ in polynomial time via Hopcroft–Karp (which always exists for every $3$-regular bipartite graph by Hall's marriage theorem; for general subcubic bipartite graphs $\Delta(G) \le 3$, if none exists, output $0$). Construct $H(G) \subseteq [0, 18n]\times[0, 4m+6]\times[0, 4]$:
1. **Two-layer lattice subdivision $\Gamma \subset z \in \{0,1\}$:** Place $a_i \in A$ at $(18i+5, 1, 0)$ (white) and $b_j \in B$ at $(18j+14, Y_{\mathrm{top}}, 0)$ with $Y_{\mathrm{top}} = 4m+3$ (black). Assign the $\le 3$ incident edges of $a_i$ to distinct port columns $p_A \in \{18i+2, 18i+5, 18i+8\}$ and those of $b_j$ to $p_B \in \{18j+11, 18j+14, 18j+17\}$. All port columns are globally unique and pairwise separated by $\Delta x \ge 3$. Route edge $e_r = (a_i, b_j)$ ($r = 0,\dots,m-1$) horizontally along $y = 1$ from $a_i$ to $p_A$, vertically up along $p_A$ in $z = 0$ to $y_r = 4r+4$, horizontally along $y = y_r$ from $p_A$ to $p_B$ in $z = 0$, vertically up along $p_B$ in $z = 0$ to $Y_{\mathrm{top}}$, and horizontally to $b_j$. Whenever the horizontal wire at $y = y_r$ meets a vertical wire of another edge $r'$ at column $x_0$ (strictly between $p_A$ and $p_B$), step up at $(x_0 \mp 1, y_r, 0) \to (x_0 \mp 1, y_r, 1)$, cross at $(x_0, y_r, 1)$ over $(x_0, y_r, 0)$, and step down at $(x_0 \pm 1, y_r, 1) \to (x_0 \pm 1, y_r, 0)$. Because $\Delta x \ge 3$, all overpasses are pairwise disjoint and stay strictly between $p_A$ and $p_B$. Since $a_i$ is white and $b_j$ is black in bipartite $\mathbb{Z}^3$, every subdivided edge path automatically has odd length (even number of interior vertices), so $|\mathrm{PM}(\Gamma)| = |\mathrm{PM}(G)|$.
2. **Downward-closed property and purely vertical complement:** Every $(x,y,1) \in V(\Gamma)$ satisfies $(x,y,0) \in V(\Gamma)$ (at $(x_0, y_r)$ via vertical wire $r'$, and at $(x_0 \pm 1, y_r)$ via the step-up/step-down). Place the $z$-reflected frozen matching $R_z(T(M_0))$ in $z \in \{2,3\}$ via $(x,y,z) \mapsto (x,y,3-z)$, where $T(M_0)$ is the domino tiling of $\Gamma$ induced by $M_0$. In every column $(x,y) \in [0,L)\times[0,M)$, the remaining uncovered cubes are $\{0,1,2,3\}$ (tiled by vertical pairs $(0,1),(2,3)$), $\{1,2\}$ (tiled by vertical domino $(1,2)$), or $\emptyset$.

Setting $H(G)$ to be $\Gamma$ together with all isolated frozen dominoes yields $P_{H(G)}(+1) = |\mathrm{PM}(\Gamma)| = |\mathrm{PM}(G)|$. Combining Cases 1–4 completes the proof of Theorem 2. $\square$

---

### 3. Proof of Theorem 3 (Uniform-Box Complexity Barrier)

Encode uniform-box instances in unary as $1^L 0 1^M 0 1^N$ of input length $n = L + M + N + 2$ (equivalently parameterized by volume $V = LMN$, since $L,M,N \ge 1$ implies $n - 2 \le 3V$ and $V \le (n/3)^3$, so $\mathrm{poly}(n) = \mathrm{poly}(V)$), and let $f: (1^L, 1^M, 1^N) \mapsto P_{L,M,N}(q)$ (for any fixed algebraic $q \in \overline{\mathbb{Q}}\setminus\{0\}$ in the standard $\mathbb{Q}$-power basis of $\mathbb{Q}(q)$, or the full coefficient list of $P_{L,M,N}$).
1. **Sparsity and membership in $\mathsf{FP}/\mathrm{poly}$:** The number of even-volume triples $(L,M,N) \in \mathbb{Z}_{\ge 1}^3$ with $LMN \le V$ is at most $\sum_{v=1}^V d_3(v) = \sum_{L \le V}\sum_{M \le V/L}\lfloor V/(LM)\rfloor \le V(\sum_{k=1}^V 1/k)^2 = O(V\log^2 V)$, and at least $\frac{1}{2}\sum_{L,M \le V^{1/3}} \lfloor V/(LM)\rfloor = \Omega(V \log^2 V)$, hence $\Theta(V \log^2 V)$. For fixed unary input length $n = L + M + N + 2$, there are at most $\binom{n-3}{2} = O(n^2)$ valid triples $(L,M,N)$, each having volume $V \le (n/3)^3$. For each triple, $\deg P_{L,M,N} \le \frac{1}{16} V \min(L,M,N) \le \frac{1}{16} V^{4/3}$ ([7, Lemma 5.1]) and every coefficient satisfies $0 \le Z_t \le 6^{V/2}$ (bit-length $O(V)$), so the full Laurent polynomial has bit-length $O(V^{7/3}) = O(n^7)$, and any fixed algebraic evaluation $P_{L,M,N}(q) \in \mathbb{Q}(q)$ has bit-length $O(V + \deg P_{L,M,N}) = O(V^{4/3}) = O(n^4)$. Concatenating the exact outputs for all valid inputs of length $n$ yields an advice string $\alpha_n$ depending solely on $n$ of length $O(n^2 \cdot n^7) = O(n^9) = \mathrm{poly}(n)$ (and likewise, under a volume-padded encoding of length $\Theta(V)$, concatenating all even-volume triples with $LMN \le V$ yields $\alpha_V$ of length $O(V^{10/3}\log^2 V) = \mathrm{poly}(V)$), from which a deterministic polynomial-time machine looks up $f(1^L,1^M,1^N)$ directly. Thus $f \in \mathsf{FP}/\mathrm{poly}$.
2. **Collapse of $\mathsf{PH}$ under any $\mathsf{NP}$- or $\mathsf{\#P}$-hardness Turing reduction (Karp–Lipton):** Suppose any $\mathsf{\#P}$-hard (or $\mathsf{NP}$-hard) problem reduces to $f$ via a polynomial-time Turing reduction. Since $\mathsf{SAT} \in \mathsf{NP} \subseteq \mathsf{P}^{\mathsf{\#P}}$, there is a deterministic oracle Turing machine $M^f$ deciding $\mathsf{SAT}$ in time $T(m) = \mathrm{poly}(m)$ on inputs of length $m$. Every oracle query made by $M^f$ has length $\ell \le T(m)$; supplying the concatenated advice string $(\alpha_1, \dots, \alpha_{T(m)})$ of total length $\le T(m)\cdot\mathrm{poly}(T(m)) = \mathrm{poly}(m)$ simulates $M^f$ in deterministic polynomial time, proving $\mathsf{SAT} \in \mathsf{P}^f \subseteq \mathsf{P}/\mathrm{poly}$. By self-reducibility of $\mathsf{SAT}$ (fixing variables $x_1,\dots,x_m$ sequentially using the decision circuits for lengths $\le m$, or padding restricted subformulas to canonical size), there exists a polynomial-size circuit family $\{D_m\}$ outputting a satisfying assignment on every satisfiable CNF formula of size $m$. For any language $L \in \mathsf{\Pi}_2^p$, write $x \in L \iff \forall y \in \{0,1\}^{p(|x|)}\,\exists z \in \{0,1\}^{q(|x|)}\, R(x,y,z)$, and let $\varphi_{x,y}$ be the Cook–Levin CNF formula of fixed size $m = m(|x|) = \mathrm{poly}(|x|)$ (independent of $y$, with the bits of $y$ encoded by fixed literal polarities) satisfiable iff $\exists z\, R(x,y,z)$. Then
   $$x \in L \iff \exists\text{ circuit } D \text{ of size } s(m)\; \forall y \in \{0,1\}^{p(|x|)}\; \bigl[\varphi_{x,y}\bigl(D(\varphi_{x,y})\bigr) = 1\bigr],$$
   which is a $\mathsf{\Sigma}_2^p$ predicate: if $x \in L$ then $D = D_m$ witnesses the existential quantifier, and conversely any circuit $D$ satisfying the inner condition certifies satisfiability of $\varphi_{x,y}$ for every $y$. Hence $\mathsf{\Pi}_2^p \subseteq \mathsf{\Sigma}_2^p$, collapsing the polynomial hierarchy to $\mathsf{\Sigma}_2^p$. $\square$

## Verification

The self-contained verification script `/workspace/submission/PC-008147/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls) reproduces every preliminary cross-check, exact integer, and theorem verification from scratch:
1. **Preliminaries (Known Proposition 0 & Auxiliary Lemma 0.1):** Cross-checks the known Arora–Ayyer product formula, parity-class factorizations, and boustrophedon determinant identity $\det(\mathcal{K}_{\mathrm{AA}}|_{x=0}) = \det(\mathcal{K}_{\mathrm{KS}})$ ([4, Theorem 5.1 at $x=0$]) and Klivans–Saldanha signed-sum identity ([1, Theorem 8]; [3, Section 3]) against brute-force enumeration at $(a,b,c) = (1,1,1)$ and $(2,3,5)$, verifies the explicit diagonal gauge identity $K_{\mathrm{wb}} = D_W K_B D_B$ and pairwise Clifford anticommutation ($\max \|AB+BA\|_\infty = 0$), and verifies Lemma 0.1's closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$ on $4\times 4\times 4$ ($\|\mathcal{K}\mathcal{K}^{-1} - I\|_{\max} = 1.11\times 10^{-15}$).
2. **Theorem 1:** Verifies $|\mathcal{I}| = 4(L-1)(M-1)N(N-1)$, runs the exact integer CRT algorithm for $P_{L,M,N}(-1)$ and $M_2^{(-)}(L,M,N)$ on $3\times 3\times 2$, $3\times 2\times 4$, $4\times 4\times 2$, $4\times 4\times 4$, $4\times 4\times 6$, $4\times 4\times 8$, $4\times 4\times 10$, $4\times 4\times 12$, and $6\times 6\times 6$; cross-checks against brute-force (including the Stirling Taylor-derivative identities $P'(-1)=0, P''(-1)=M_2^{(-)}, P'''(-1)=3M_2^{(-)}$); runs an independent meet-in-the-middle $u = e_2$ cocycle weighted transfer matrix ([8, Section 6]) for $4\times 4\times N$ ($N = 2, 4, 6, 8, 10, 12$), verifying brute-force $P_{4,4,2}(q)$, Saldanha's $P_{4,4,4}(q)$ ([2]), the $P_{4,4,8}(1)$ and $Z_0(4,4,8)$ counts in the `.tex` source of [8], exact CRT agreement on $P(-1)$ and $M_2^{(-)}$ across all six heights, and signed cumulants $\kappa_2^{(-)}, \kappa_4^{(-)}$; runs the exact integer CRT $r=2$ algorithm (`compute_exact_M4_crt`, $\le 8\times 8$ minors over $\mathbb{F}_p$, plus float64 Wick cross-check) for $M_4^{(-)}$ on $3\times 3\times 2$, $4\times 3\times 2$, and $4\times 4\times 2$; and computes spectral $M_2^{(-)}/P(-1)$ via Lemma 0.1 for cubic boxes up to $12\times 12\times 12$.
3. **Theorem 2:** Builds actual height-$4$ 3D spanning subgraphs $H = (V(B), E(H))$ and runs an independent raw-graph connected-component and brute-force perfect-matching enumerator directly on the adjacency lists of $E(H)$ (ruling out any unintended domino crossings or vertex collisions), verifying valid full-box coverage, exact twist identities, and $P_H(-1) = \varepsilon_B \det(K_H)$ across all three constructions: Construction 1 Lemma 2.1 on odd bridge counts ($m = 1, 3$), Gadget 1A ($K_2, P_3, K_3$, raw-graph exhaustive shift-$0$ Laurent polynomial), Gadget 1B at $y_A = i$ ($K_2$ raw-graph exhaustive 256 tilings, $K_3$ raw-graph structure + 30 random twist checks), Gadget 1C at $y_A = -1$ (including explicit verification of $M_2 = J M_1 J$ on $K_2, K_3$), Vandermonde interpolation recovery on $K_3$ (real $y=1/2$ and root-of-unity $y=e^{2\pi i/3}$ after 2-stretch), Construction 2 at $q = \pm i$ (all $243/243$ universal strip-by-strip and even/odd band states plus $(z=0)\leftrightarrow(z=3)$ cancellation, raw-graph exhaustive checks on $K_2, P_3$, and $K_3$ with Vandermonde recovery of $\#\text{3-COL}(K_3) = 6$), and Construction 3 at $q = +1$ via raw-graph perfect-matching enumeration on both $K_{3,3}$ ($54\times 42\times 4$, $|\mathrm{PM}| = 6$) and the 3-cube $Q_3$ ($72\times 54\times 4$, $|\mathrm{PM}| = 9$).
4. **Theorem 3:** Counts exact even-volume uniform box instances up to $V = 100, 1000, 10000$, confirming $\Theta(V \log^2 V)$ sparsity.

Observed output of `python3 -W error /workspace/submission/PC-008147/verify.py` (exit code `0`, zero warnings):

```text
========================================================================
PRELIMINARIES: Known Proposition 0 (Arora-Ayyer Thm 5.1 / KS Thm 8) & Lemma 0.1
========================================================================
Anisotropic weights (a, b, c) = (1, 1, 1):
  2x2x2: P(-1)=9 (rel_err=1.97e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  3x3x2: P(-1)=225 (rel_err=8.84e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  3x2x4: P(-1)=1805 (rel_err=2.52e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  4x3x2: P(-1)=1805 (rel_err=2.52e-16, anticom=0.0e+00, gauge_err=0.0e+00)
Anisotropic weights (a, b, c) = (2, 3, 5):
  2x2x2: P(-1)=1444 (rel_err=1.57e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  3x3x2: P(-1)=18454095 (rel_err=8.07e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  3x2x4: P(-1)=6617366701 (rel_err=2.88e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  4x3x2: P(-1)=5334680501 (rel_err=8.94e-16, anticom=0.0e+00, gauge_err=0.0e+00)
  Class I  (4x4x4): Q(1,1,1)=61731, Q(2,3,5)=25875773081136, P=Q^2 verified
  Class II (3x2x4, a=2,b=3,c=5): P=6617366701 = T_24(1381) * R(2189)^2 verified
  Class III (3x5x2, a=2,b=3,c=5): P=1852538688000 = c(5) * T~_32(33) * T~_52(1768) * R(2520)^2 verified
  Lemma 0.1 closed-form 3D sine-transform K_KS^(-1) on 4x4x4: ||K*Kinv - I||_max = 1.11e-15

========================================================================
THEOREM 1: Exact CRT M_2^{(-)}, Transfer Matrix Cross-Check, M_4^{(-)} & Scaling
========================================================================
Exact integer CRT results for P_{L,M,N}(-1) and M_2^{(-)}(L,M,N):
  3x3x2 ( 4 primes, 0.00s): P(-1)=225, M2(-)=-2, M2/P=-0.0088888889
  3x2x4 ( 4 primes, 0.00s): P(-1)=1805, M2(-)=-20, M2/P=-0.0110803324
  4x4x2 ( 5 primes, 0.00s): P(-1)=30976 = 176^2, M2(-)=-496, M2/P=-0.0160123967
  4x4x4 ( 7 primes, 0.03s): P(-1)=3810716361 = 61731^2, M2(-)=-549003024, M2/P=-0.1440681940
  4x4x6 ( 9 primes, 0.11s): P(-1)=538011782596561 = 23195081^2, M2(-)=-151770852613176, M2/P=-0.2820957784
  4x4x8 (12 primes, 0.48s): P(-1)=77535717520568217856 = 8805436816^2, M2(-)=-32362558449834648176, M2/P=-0.4173890368
  4x4x10 (14 primes, 2.31s): P(-1)=11214102596788276795299481 = 3348746421691^2, M2(-)=-6183943788363348237409608, M2/P=-0.5514434824
  4x4x12 (16 primes, 3.15s): P(-1)=1622961666192372189359991870361 = 1273955127228731^2, M2(-)=-1111979319730462956111524027224, M2/P=-0.6851543958
  6x6x6 (18 primes, 3.57s): P(-1)=48469276850296186307812238525390625 = 220157391087140625^2, M2(-)=-55264056235478684492420966990625000, M2/P=-1.1401873481
  Brute-force & Taylor-derivative (P'(-1)=0, P''(-1)=M2, P'''(-1)=3*M2) check: EXACT MATCH

Exact weighted transfer matrix for 4x4xN (N = 2, 4, 6, 8, 10, 12):
  4x4x 2: P(1)=32000, deg= 2, P(-1)=30976, M2(-)=-496, M4(-)=-448, k2=-0.01601240, k4=-0.01523200 [CRT==TM EXACT]
  4x4x 4: P(1)=5051532105, deg= 4, P(-1)=3810716361, M2(-)=-549003024, M4(-)=-336235392, k2=-0.14406819, k4=-0.15050110 [CRT==TM EXACT]
  4x4x 6: P(1)=932814464901633, deg= 6, P(-1)=538011782596561, M2(-)=-151770852613176, M4(-)=-29418820570392, k2=-0.28209578, k4=-0.29341471 [CRT==TM EXACT]
  4x4x 8: P(1)=175220727982196365632, deg=10, P(-1)=77535717520568217856, M2(-)=-32362558449834648176, M4(-)=7280445233562366112, k2=-0.41738904, k4=-0.42874287 [CRT==TM EXACT]
  4x4x10: P(1)=32983893365927357595999561, deg=12, P(-1)=11214102596788276795299481, M2(-)=-6183943788363348237409608, M4(-)=3944886797415259431586536, k2=-0.55144348, k4=-0.56049065 [CRT==TM EXACT]
  4x4x12: P(1)=6210770058902782255142931025577, deg=16, P(-1)=1622961666192372189359991870361, M2(-)=-1111979319730462956111524027224, M4(-)=1164000267688711927638225038648, k2=-0.68515440, k4=-0.69110215 [CRT==TM EXACT]
  Transfer matrix runtime: 5.28s (4x4x4 matches Saldanha 2007.09500; 4x4x8 P(1) & Z_0 match 1912.12102 source note)
  New exact twist polynomial P_{4,4,6}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 723379468019829, 1: 98541105941824, 2: 6014779501562, 3: 159556431236, 4: 2048324014, 5: 8203208, 6: 39058}
  New exact twist polynomial P_{4,4,8}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 121817608970781595564, 1: 24306062890787668200, 2: 2276869405291081594, 3: 115127111752195716, 4: 3436695516295322, 5: 62605387849228, 6: 789433905408, 7: 7479240824, 8: 59065698, 9: 82976, 10: 68}
  New exact twist polynomial P_{4,4,10}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 20736797095313460897785357, 1: 5392303535916116770257652, 2: 678734426059311294385774, 3: 50069282942638211652944, 4: 2364329942435960794740, 5: 74844088174152997636, 6: 1686588576951002522, 7: 29332573607797500, 8: 431807368626424, 9: 5267242370716, 10: 46573402170, 11: 215098572, 12: 720452}
  New exact twist polynomial P_{4,4,12}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 3558901067786216448372677933561, 1: 1129767146333207750754653645372, 2: 177875528844177456972540231898, 3: 17134810413290218738114085568, 4: 1105203528380545856943341262, 5: 50098909681561961870897360, 6: 1664120320302222590272466, 7: 42505448284820447475756, 8: 887551796872603504906, 9: 15971439004549332292, 10: 250251460238701922, 11: 3260908954092412, 12: 33553116028786, 13: 257143541948, 14: 1359674808, 15: 1718096, 16: 1156}

Exact integer CRT M_4^{(-)} (r=2, <= 8x8 minors over F_p) vs exact P(q) & float64 Wick:
  3x3x2 (4 primes,   602 minors, 0.02s): exact M4(-)=-2 == CRT(-2) [EXACT], Wick_diff=4.44e-16
  4x3x2 (5 primes,  7918 minors, 0.30s): exact M4(-)=-20 == CRT(-20) [EXACT], Wick_diff=6.39e-14
  4x4x2 (5 primes, 99194 minors, 4.75s): exact M4(-)=-448 == CRT(-448) [EXACT], Wick_diff=1.71e-12

Spectral 3D sine-transform M_2^{(-)} / P(-1) for cubic boxes LxLxL:
   2x 2x 2 (V=   8, 0.00s): M2(-)/P(-1) =    0.00000000, ratio/L^3 = 0.00000000, ratio/L^4 = 0.00000000
   4x 4x 4 (V=  64, 0.00s): M2(-)/P(-1) =   -0.14406819, ratio/L^3 = -0.00225107, ratio/L^4 = -0.00056277
   6x 6x 6 (V= 216, 0.19s): M2(-)/P(-1) =   -1.14018735, ratio/L^3 = -0.00527865, ratio/L^4 = -0.00087977
   8x 8x 8 (V= 512, 0.43s): M2(-)/P(-1) =   -4.00807440, ratio/L^3 = -0.00782827, ratio/L^4 = -0.00097853
  10x10x10 (V=1000, 2.26s): M2(-)/P(-1) =   -9.91099556, ratio/L^3 = -0.00991100, ratio/L^4 = -0.00099110
  12x12x12 (V=1728, 9.05s): M2(-)/P(-1) =  -20.10107998, ratio/L^3 = -0.01163257, ratio/L^4 = -0.00096938

========================================================================
THEOREM 2: Complete Height-4 BoxSubgraphTwist(q) Dichotomy
========================================================================
Construction 1 (Gadget 1A, height N=4): raw-graph enumeration, exact shift-0 Laurent poly & q=-1 check:
  Lemma 2.1 odd-m raw-graph check (m=1, m=3; 8 & 64 tilings): EXACT MATCH
  K_2 in 8x8x4: raw-graph |PM|=16, EXACT shift-0 match, P_H(q)={-2: 2, 0: 12, 2: 2}, P_H(-1)=16==eps_B*det(K_H)
  P_3 in 12x14x4: raw-graph |PM|=128, EXACT shift-0 match, P_H(q)={-4: 2, -2: 24, 0: 76, 2: 24, 4: 2}, P_H(-1)=128==eps_B*det(K_H)
  K_3 in 12x20x4: raw-graph |PM|=512, EXACT shift-0 match, P_H(q)={-4: 24, -2: 96, 0: 272, 2: 96, 4: 24}, P_H(-1)=512==eps_B*det(K_H)

Construction 1 (Gadgets 1B & 1C at exceptional roots y_A = +-i and y_A = -1):
  Gadget 1B (y_A=i -> y_B=1/2), K_2 in 16x14x4 [raw-graph exhaustive 256 tilings]: P_H(q)=-0.00-192.00j, rel_err=1.75e-16
  Gadget 1B (y_A=i -> y_B=1/2), K_3 in 36x38x4 [raw-graph structure + 30/30 random full-box twist checks]: P_H(q)=-0.00+851968.00j, rel_err=2.78e-17
  Gadget 1C (y_A=-1 -> y_C=1/2), K_2 in 16x26x4 [raw-graph structure + 30/30 random full-box twist checks]: P_H(q)=-6144.00+0.00j, rel_err=2.96e-16
  Gadget 1C (y_A=-1 -> y_C=1/2), K_3 in 36x74x4 [raw-graph structure + 30/30 random full-box twist checks]: P_H(q)=-27917287424.00+0.00j, rel_err=5.47e-16

Vandermonde interpolation recovery test on K_3 (m=3):
  y=1/2: recovered N_j(K_3)=[0, 6, 0, 2] (exact), Z_Ising(K_3; y=2)=28
  root-of-unity y=e^(2pi i/3) -> 2-stretch y'=-1/2: recovered N_j(K_3)=[0, 6, 0, 2] (exact), Z_Ising(K_3; y=2)=28

Construction 2 (q = +-i, height N=4): 3-state Theta-Rail + Theta-Bridge -> Z_Potts(G; 3, y=9):
  Universal strip-by-strip & even/odd band twist law (243/243 states + z={0,3} cancellation): EXACT MATCH
  K_2 in 16x12x4 [raw-graph exhaustive 81 tilings]: P(i)=33, P(-i)=33, Z_Potts(3,9)=33 [EXACT]
  P_3 in 24x22x4 [raw-graph exhaustive 2187 tilings]: P(i)=363, P(-i)=363, Z_Potts(3,9)=363 [EXACT]
  K_3 in 24x32x4 [raw-graph structure + 30/30 random full-box twist checks]: P(+-i)=Z_Potts(3,9)=2355, Vandermonde #3-COL(K_3)=6 [EXACT]

Construction 3 (q = +1, height N=4): General cubic-bipartite embedding on K_{3,3} and Q_3:
  K_{3,3} in 54x42x4: raw-graph |PM|=P_H(+1)=6 (exact), P_H(q)={-1: 1, 0: 5}, P_H(-1)=4==eps_B*det(K_H)=4.0
  Q_3 in 72x54x4: raw-graph |PM|=P_H(+1)=9 (exact), P_H(q)={-2: 1, -1: 6, 0: 2}, P_H(-1)=-3==eps_B*det(K_H)=-3.0

========================================================================
THEOREM 3: Uniform-Box Domain Sparsity Check (FP/poly Barrier)
========================================================================
  V =   100: even-volume boxes (L,M,N) with LMN <= V:    1139 (count / (V log^2 V) = 0.5371)
  V =  1000: even-volume boxes (L,M,N) with LMN <= V:   23681 (count / (V log^2 V) = 0.4963)
  V = 10000: even-volume boxes (L,M,N) with LMN <= V:  407824 (count / (V log^2 V) = 0.4808)

========================================================================
ALL VERIFICATIONS PASSED SUCCESSFULLY in 35.63s
========================================================================
```

## Sources

All sources listed below were opened and verified directly from their primary arXiv sources:

1. C. J. Klivans and N. C. Saldanha, *Domino tilings beyond 2D*, preprint of Surveys in Combinatorics 2026 chapter (2025). <https://arxiv.org/abs/2507.22625>
2. N. C. Saldanha, *Domino tilings of cylinders: connected components under flips and normal distribution of the twist*, Electron. J. Combin. **28**(1) (2021), #P1.28. <https://arxiv.org/abs/2007.09500> · DOI: `10.37236/9779`
3. C. J. Klivans and N. C. Saldanha, *Domino tilings and flips in dimensions 4 and higher*, Algebr. Comb. **5**(1) (2022), 163–185. <https://arxiv.org/abs/2007.08474> · DOI: `10.5802/alco.205`
4. A. Arora and A. Ayyer, *The monopole-dimer model on Cartesian products of plane graphs*, Comb. Theory **3**(3) (2023), Article #3. <https://arxiv.org/abs/2205.11791> · DOI: `10.5070/C63362786`
5. I. Pak and J. Yang, *The complexity of generalized domino tilings*, Electron. J. Combin. **20**(4) (2013), #P12. <https://arxiv.org/abs/1305.2154> · DOI: `10.37236/2554`
6. P. H. Milet and N. C. Saldanha, *Domino tilings of three-dimensional regions: flips and twists* (2014; v3 2015). <https://arxiv.org/abs/1410.7693>
7. P. H. Milet, *Domino tilings of three-dimensional regions*, PhD thesis, PUC-Rio (2015). <https://arxiv.org/abs/1503.04617>
8. N. C. Saldanha, *Domino tilings of cylinders: the domino group and connected components under flips*, Indiana Univ. Math. J. **71**(3) (2022), 965–1002. <https://arxiv.org/abs/1912.12102>
9. J.-Y. Cai, X. Chen, and P. Lu, *Graph Homomorphisms with Complex Values: A Dichotomy Theorem* (2009 / SIAM J. Comput. 2013; states Bulatov–Grohe as Theorem 2.1). <https://arxiv.org/abs/0903.4728>
10. T. Kotek, *Complexity of Ising Polynomials*, Comb. Probab. Comput. **21**(5) (2012), 743–772. <https://arxiv.org/abs/1110.3639> · DOI: `10.1017/S0963548312000259`

## Comparison with known results

### Physics Commons submissions
When issue [#13073](https://github.com/OpenRSI-Foundation/physics-commons/issues/13073) was originally submitted (December 29, 2026), there were zero prior submissions on `OpenRSI-Foundation/physics-commons` for PC-8147. Subsequently, two accepted partial results on PC-8147 explicitly built upon `#13073`'s prescribed-edge Kasteleyn determinant / moment framework:
- [#14744](https://github.com/OpenRSI-Foundation/physics-commons/issues/14744) (Jianghao Zhang, December 30, 2026) used `#13073`'s prescribed-edge determinant method together with an integral twist formula and 2-primary Smith normal form analysis to prove divisibility of twist counts modulo powers of two for boxes with three even sides.
- [#17547](https://github.com/OpenRSI-Foundation/physics-commons/issues/17547) (Feng-Yuan Kuang, January 1, 2027) built on `#13073` and `#14744` to determine the 2-primary Smith profile for boxes with two even sides and one odd side.

Our revised submission leaves those 2-primary Smith-form and mod-$2^k$ congruence results to `#14744` and `#17547` and establishes the orthogonal results below (fixed-order exact integer moments $M_{2r}^{(-)}$, exact records, the complete height-$4$ algebraic complexity dichotomy, and the uniform-box $\mathsf{FP}/\mathrm{poly}$ barrier).

### Comparison with published literature
1. **Known $P_{L,M,N}(-1)$ product formula, parity factorizations, and signed-sum interpretation (Proposition 0):** Properly credited as known results: Arora–Ayyer ([4, Theorem 5.1 at $x=0$]) proved the anisotropic cosine-product formula and exact parity-class polynomial factorizations for $\det(\mathcal{K}_{L,M,N})|_{x=0}$, and Klivans–Saldanha ([1, Theorem 8]; [3, Section 3]) proved the signed-sum identity $\Pf(K) = \sum_T (-1)^{\Tw(T)}$. Our only technical additions at $q = -1$ are the immediate sign determination $P_{L,M,N}(-1;a,b,c) > 0$ connecting the two (Corollary 0.1), the explicit gauge $K_{\mathrm{wb}} = D_W K_B D_B$, and the real Clifford-anticommuting closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$ (Lemma 0.1).
2. **Uniform-box fixed-order signed twist moments and exact records (Theorem 1):** Previously, the only exact quantity of $P_{L,M,N}(q)$ known to be computable in time $\mathrm{poly}(LMN)$ uniformly as all three side lengths grow was the single value $P_{L,M,N}(-1)$; weighted transfer matrices (Saldanha [2]) require state space exponential in cross-sectional area, with explicit twist polynomials published in [2] for $4\times 4\times 4$ ($P_{4,4,4}(1) = 5{,}051{,}532{,}105$, $P_{4,4,4}(-1) = 3{,}810{,}716{,}361$) and summary statistics for $4\times 4\times 60$, and total/twist-0 counts $P_{4,4,8}(1) = 175{,}220{,}727{,}982{,}196{,}365{,}632$ and $Z_0 = 121{,}817{,}608{,}970{,}781{,}595{,}564$ noted in the `.tex` source of [8]. Theorem 1 strictly extends uniform polynomial-time exact computability to **every fixed-order signed twist moment** $M_{2r}^{(-)}(L,M,N)$ (determining the first $2r+2$ Taylor coefficients around $q = -1$) and provides new exact integer records: complete twist polynomials $P_{4,4,6}(q)$, $P_{4,4,8}(q)$, $P_{4,4,10}(q)$, and $P_{4,4,12}(q)$ (with signed cumulants $\kappa_2^{(-)}, \kappa_4^{(-)}$), exact integer CRT $r = 1$ moments up to 35-digit $6\times 6\times 6$ and 31-digit $4\times 4\times 12$, exact integer CRT $r = 2$ fourth moments $M_4^{(-)}$ via $\le 8\times 8$ minors over $\mathbb{F}_p$, and spectral $M_2^{(-)}/P(-1)$ up to $12\times 12\times 12$ (where transfer matrices of cross-section $12\times 12$ would require $\binom{144}{72} \approx 10^{42}$ plugs).
3. **Complete algebraic complexity dichotomy on height-$4$ box spanning subgraphs (Theorem 2):** Previously, only $q = +1$ ($\mathsf{\#P}$-complete for 3D regions and contractible height-$4$ regions; Valiant 1979, Pak–Yang [5]) and $q = -1$ ($\mathsf{FP}$ via Kasteleyn determinant; Klivans–Saldanha [1], [3]) were classified. Theorem 2 completes the complexity dichotomy across **all** algebraic $q \in \overline{\mathbb{Q}}\setminus\{0\}$ on spanning subgraphs of constant-height $N = 4$ boxes, proving $\mathsf{\#P}$-hardness at every $q \neq -1$ — including every root of unity $q \neq -1$ and overcoming the 2-state degeneracy at $q = \pm i$ via the explicit 3-state Theta-Rail/Theta-Bridge construction. Conditional on $\mathsf{FP} \neq \mathsf{\#P}$, $q = -1$ is the unique tractable algebraic evaluation point on height-$4$ box spanning subgraphs.
4. **Uniform-box hardness barrier (Theorem 3):** Proves rigorously that uniform-box $P_{L,M,N}(q)$ lies in $\mathsf{FP}/\mathrm{poly}$, so the $\mathsf{\#P}$-hardness of Theorem 2 on $\{0,1\}$-weighted height-$4$ boxes cannot be transferred to uniform boxes $[0,L]\times[0,M]\times[0,N]$ via any polynomial-time Turing reduction unless $\mathsf{PH} = \mathsf{\Sigma}_2^p$. The uniform-box polynomial-time question remains open.
