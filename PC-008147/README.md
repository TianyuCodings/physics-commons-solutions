# PC-8147: Exact twist-resolved counts for three-dimensional box domino tilings

# Exact Twist-Resolved Counts for Three-Dimensional Box Domino Tilings (PC-8147)

## Result

Let $B = [0,L]\times[0,M]\times[0,N]$ ($LMN$ even) be a three-dimensional rectangular box, $Z_t(L,M,N)$ the number of domino tilings of $B$ with Milet–Saldanha twist $t \in \mathbb{Z}$, and $P_{L,M,N}(q) = \sum_{t \in \mathbb{Z}} Z_t(L,M,N) q^t \in \mathbb{Z}[q, q^{-1}]$. More generally, let $P_{L,M,N}(q; a,b,c) = \sum_{T} q^{\Tw(T)} a^{n_x(T)} b^{n_y(T)} c^{n_z(T)}$ be the anisotropic twist polynomial weighting $x$-, $y$-, $z$-dominoes by $a,b,c > 0$. We establish four rigorous theorems spanning both uniform rectangular boxes and spanning subgraphs ($\{0,1\}$-edge-weighted boxes) of constant height $N = 4$:

1. **Theorem 1 (Clifford Product Formula, Strict Even-Twist Excess, and Exact Arithmetic Factorizations for Uniform Boxes).** For every even-volume box $B = [0,L]\times[0,M]\times[0,N]$ and all $a,b,c > 0$,
   $$P_{L,M,N}(-1; a,b,c) = \prod_{k=1}^{L}\prod_{s=1}^{M}\prod_{j=1}^{N} \left(4a^2\cos^2\frac{\pi k}{L+1} + 4b^2\cos^2\frac{\pi s}{M+1} + 4c^2\cos^2\frac{\pi j}{N+1}\right)^{1/4} > 0.$$
   In particular, $Z_{\mathrm{even}}(L,M,N) > Z_{\mathrm{odd}}(L,M,N)$ strictly for every even-volume box. Moreover, across the three even-volume parity classes, $P_{L,M,N}(-1; a,b,c)$ satisfies exact polynomial factorizations in $\mathbb{Z}[a^2,b^2,c^2]$:
   - *All even ($2\mid L,M,N$):* $P_{L,M,N}(-1; a,b,c) = Q_{L,M,N}(a,b,c)^2$ with $Q_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$, so $P_{L,M,N}(-1)$ is always a perfect square integer.
   - *One side odd (say $L$ odd, $M,N$ even):* $P_{L,M,N}(-1; a,b,c) = T_{M,N}(b,c)\, R_{L,M,N}(a,b,c)^2$, where $T_{M,N}(b,c)$ is the 2D Kasteleyn domino generating function of $[0,M]\times[0,N]$ and $R_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$.
   - *Two sides odd (say $L,M$ odd, $N$ even):* $P_{L,M,N}(-1; a,b,c) = c^{N/2}\,\tilde{T}_{L,N}(a,c)\,\tilde{T}_{M,N}(b,c)\, (R^{(2)}_{L,M,N}(a,b,c))^2$ where $\tilde{T}_{L,N}(a,c) = c^{-N/2} T_{L,N}(a,c) \in \mathbb{Z}[a^2,c^2]$ and $R^{(2)}_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$. At $a=b=c=1$, $P_{L,M,N}(-1) = T_{L,N}\, T_{M,N}\, (R^{(2)}_{L,M,N})^2$, which is a perfect square whenever $L = M$.
   - The skew-symmetric Kasteleyn matrix $\mathcal{K}_{\mathrm{KS}}(a,b,c)$ admits the closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$.

2. **Theorem 2 (Uniform-Box Polynomial-Time Exact Signed Twist Moments of Every Fixed Order).** For every fixed integer $r \ge 0$, the signed $2r$-th twist moment
   $$M_{2r}^{(-)}(L,M,N) := \sum_{t \in \mathbb{Z}} (-1)^t t^{2r} Z_t(L,M,N) = \left.\left(q\frac{d}{dq}\right)^{2r} P_{L,M,N}(q)\right|_{q=-1}$$
   (and hence the first $2r+1$ Taylor coefficients of $P_{L,M,N}(q)$ around $q=-1$, as well as anisotropic weighted versions) is computable **exactly in $\mathbb{Z}$ in time polynomial in $V = LMN$**, uniformly as all three side lengths grow, with certified bit complexity $\tilde{O}(V^{8r/3 + 1})$ for general fixed $r$ and $\tilde{O}(V^4)$ for $r=1$ via $O(V^3)$ matrix contractions and Chinese Remainder Theorem (CRT) reconstruction. This strictly extends uniform-box polynomial-time tractability beyond the single scalar $P_{L,M,N}(-1)$. Using this algorithm (and cross-checking via an exact meet-in-the-middle $u=e_2$ cocycle transfer matrix), we obtain new exact integer records including:
   - $P_{6,6,6}(-1) = 48469276850296186307812238525390625 = 220157391087140625^2$,
   - $M_2^{(-)}(6,6,6) = -55264056235478684492420966990625000$,
   - $P_{4,4,6}(-1) = 538011782596561 = 23195081^2$, $M_2^{(-)}(4,4,6) = -151770852613176$,
   - $P_{4,4,8}(-1) = 77535717520568217856 = 8805436816^2$, $M_2^{(-)}(4,4,8) = -32362558449834648176$,
   - Full exact twist polynomials $P_{4,4,6}(q)$ (degree $6$, $P_{4,4,6}(1) = 932{,}814{,}464{,}901{,}633$) and $P_{4,4,8}(q)$ (degree $10$, confirming $P_{4,4,8}(1) = 175{,}220{,}727{,}982{,}196{,}365{,}632$ from Klivans–Saldanha), and spectral $M_2^{(-)}/P(-1)$ for cubic boxes up to $10\times 10\times 10$ ($-9.91099556$).

3. **Theorem 3 (Complete Complexity Dichotomy for $\textsc{BoxSubgraphTwist}(q)$ at Constant Height $N=4$).** Let $\textsc{BoxSubgraphTwist}(q)$ be the problem of computing $P_H(q) = \sum_{T \in \mathcal{T}(H)} q^{\Tw(T)}$ for an input spanning subgraph $H \subseteq B = [0,L]\times[0,M]\times[0,4]$ (equivalently $\{0,1\}$-edge weights on a height-$4$ box, where every tiling of $H$ is a tiling of $B$ with exact box twist $\Tw(T) \in \mathbb{Z}$). For every algebraic number $q \in \overline{\mathbb{Q}}\setminus\{0\}$:
   - If $q = -1$, $\textsc{BoxSubgraphTwist}(-1) \in \mathsf{FP}$ via $P_H(-1) = \varepsilon_B \det(K_H)$, with exact sign $\varepsilon_B = \sgn(\det(K_B))$ determined in $O(LM)$ time from the twist-$0$ all-vertical tiling.
   - If $q \in \overline{\mathbb{Q}}\setminus\{0, -1\}$, $\textsc{BoxSubgraphTwist}(q)$ is **$\mathsf{\#P}$-hard** under polynomial-time Turing reductions. In particular, $q = -1$ is the **unique** algebraically tractable evaluation point on height-$4$ box spanning subgraphs (every other root of unity, including $q = +1$, $q = \pm i$, and $q = e^{2\pi i/k}$ for $k \ge 3$, is $\mathsf{\#P}$-hard).

4. **Theorem 4 (Uniform-Box Complexity Barrier).** On uniform rectangular boxes $(1^L, 1^M, 1^N) \mapsto P_{L,M,N}(q)$, the domain of instances of volume $LMN \le V$ is polynomially sparse of size $\Theta(V \log^2 V)$ with output bit-length $O(V^{7/3})$, so the uniform-box problem lies in $\mathsf{FP}/\mathrm{poly}$. Consequently, **no polynomial-time Turing reduction from any $\mathsf{\#P}$-hard (or $\mathsf{NP}$-hard) problem to uniform-box $P_{L,M,N}(q)$ can exist** unless the polynomial hierarchy collapses to $\mathsf{\Sigma}_2^p$.

## Claim

partial result

## Which open part

PC-8147 asks whether all coefficients of the twist polynomial $P_{L,M,N}(q) = \sum_t Z_t(L,M,N) q^t$ for **uniform rectangular boxes** $B = [0,L]\times[0,M]\times[0,N]$ can be computed exactly in time $\mathrm{poly}(LMN)$ uniformly as all three side lengths grow.

- **What remains open:** Deciding whether uniform-box $P_{L,M,N}(q)$ (or even $P_{L,M,N}(1)$) lies in $\mathsf{FP}$ uniformly as $L,M,N \to \infty$ remains open. Theorem 4 explains precisely why a standard $\mathsf{\#P}$-hardness negative answer on uniform boxes cannot be established without a breakthrough separating sparse/unary counting classes (it would collapse $\mathsf{PH} = \mathsf{\Sigma}_2^p$).
- **What is newly resolved here:**
  1. On **uniform boxes**, we strictly expand the known polynomial-time exact tractability beyond the single Pfaffian evaluation $P_{L,M,N}(-1)$: Theorem 1 derives a closed-form Clifford product formula proving $Z_{\mathrm{even}} > Z_{\mathrm{odd}}$, exact arithmetic factorizations for all parity classes, and a closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1}$; Theorem 2 proves that **every fixed-order signed twist moment** $M_{2r}^{(-)}(L,M,N)$ (equivalently the first $2r+1$ Taylor coefficients of $P_{L,M,N}(q)$ around $q=-1$) is computable exactly in $\mathbb{Z}$ in time $\mathrm{poly}(LMN)$ uniformly as $L,M,N \to \infty$, and establishes new exact integer records up to $6\times 6\times 6$ and $4\times 4\times 8$.
  2. On **$\{0,1\}$-weighted boxes / spanning subgraphs of constant height $N = 4$** (the natural non-sparse generalization where standard $\mathsf{\#P}$-hardness applies), Theorem 3 settles the **complete algebraic complexity dichotomy** for every $q \in \overline{\mathbb{Q}}\setminus\{0\}$, proving that $q = -1$ is the unique tractable point and every $q \neq -1$ (including all roots of unity such as $q = \pm i$ and all algebraic numbers) is $\mathsf{\#P}$-hard.
  3. Theorem 4 establishes the formal $\mathsf{FP}/\mathrm{poly}$ / Karp–Lipton complexity barrier separating uniform boxes from $\{0,1\}$-weighted boxes.

## Derivation

### 1. Proof of Theorem 1 (Clifford Anticommutation, Strict Positivity, and Arithmetic Factorizations)

Let $B = [0,L]\times[0,M]\times[0,N]$ with $V = LMN$ even, with cubes indexed by $(x,y,z) \in \{0,\dots,L-1\}\times\{0,\dots,M-1\}\times\{0,\dots,N-1\}$. Define the $n\times n$ skew-symmetric tridiagonal path matrix $T_n$ and alternating sign matrix $S_n$ by
$$(T_n)_{i,j} = \begin{cases} +1, & j = i+1, \\ -1, & j = i-1, \\ 0, & \text{otherwise}, \end{cases} \qquad S_n = \mathrm{diag}\bigl(1, -1, 1, -1, \dots, (-1)^{n-1}\bigr).$$
Consider the $V\times V$ real skew-symmetric adjacency matrix of $B$ with directional edge weights $a,b,c > 0$:
$$\mathcal{K}_{\mathrm{KS}}(a,b,c) = \mathcal{K}_1 + \mathcal{K}_2 + \mathcal{K}_3,$$
where
$$\mathcal{K}_1 = a\,(I_N \otimes I_M \otimes T_L), \qquad \mathcal{K}_2 = b\,(I_N \otimes T_M \otimes S_L), \qquad \mathcal{K}_3 = c\,(T_N \otimes S_M \otimes S_L).$$

#### Step 1.1: Clifford anticommutation and exact spectrum of $-\mathcal{K}_{\mathrm{KS}}^2$
For every $n \ge 1$, direct entrywise multiplication gives $T_n S_n = -S_n T_n$ (since $T_n$ shifts the index parity by $\pm 1$) and $S_n^2 = I_n$. Consequently, the three summands pairwise anticommute:
$$\mathcal{K}_1\mathcal{K}_2 + \mathcal{K}_2\mathcal{K}_1 = ab\bigl(I_N \otimes T_M \otimes (T_L S_L + S_L T_L)\bigr) = 0,$$
$$\mathcal{K}_1\mathcal{K}_3 + \mathcal{K}_3\mathcal{K}_1 = ac\bigl(T_N \otimes S_M \otimes (T_L S_L + S_L T_L)\bigr) = 0,$$
$$\mathcal{K}_2\mathcal{K}_3 + \mathcal{K}_3\mathcal{K}_2 = bc\bigl(T_N \otimes (T_M S_M + S_M T_M) \otimes S_L^2\bigr) = 0.$$
Therefore all cross terms vanish in $-\mathcal{K}_{\mathrm{KS}}^2$:
$$-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2 = a^2\bigl(I_N \otimes I_M \otimes (-T_L^2)\bigr) + b^2\bigl(I_N \otimes (-T_M^2) \otimes I_L\bigr) + c^2\bigl((-T_N^2) \otimes I_M \otimes I_L\bigr).$$
To diagonalize $-T_n^2$ explicitly, let $D_n = \mathrm{diag}(1, i, i^2, \dots, i^{n-1})$. Then $D_n^{-1} T_n D_n = i A_{P_n}$, where $A_{P_n}$ is the symmetric adjacency matrix of the path $P_n$, whose orthonormal eigenbasis is the discrete sine matrix $(U_n)_{x,k} = \sqrt{\frac{2}{n+1}}\sin\frac{\pi k(x+1)}{n+1}$ ($x = 0,\dots,n-1$; $k = 1,\dots,n$) with eigenvalues $2\cos\frac{\pi k}{n+1}$. Thus $-T_n^2 = D_n A_{P_n}^2 D_n^{-1}$. Since $(A_{P_n}^2)_{x,y} = 0$ whenever $x \not\equiv y \pmod 2$, and $i^{x-y} = (-1)^{\lfloor x/2\rfloor - \lfloor y/2\rfloor}$ whenever $x \equiv y \pmod 2$, the real orthogonal matrix
$$W_n := \mathrm{diag}\bigl((-1)^{\lfloor x/2\rfloor}\bigr)_{x=0}^{n-1} U_n$$
satisfies $W_n^T (-T_n^2) W_n = \mathrm{diag}\bigl(4\cos^2\frac{\pi k}{n+1}\bigr)_{k=1}^n$. Hence the orthogonal tensor product $W = W_N \otimes W_M \otimes W_L$ diagonalizes $-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2$ with eigenvalues
$$\Lambda_{k,s,j}(a,b,c) = 4a^2\cos^2\frac{\pi k}{L+1} + 4b^2\cos^2\frac{\pi s}{M+1} + 4c^2\cos^2\frac{\pi j}{N+1} \qquad (1 \le k \le L,\ 1 \le s \le M,\ 1 \le j \le N).$$
Because $LMN$ is even, at least one of $L, M, N$ is even, so for that even dimension $d$ we have $\cos\frac{\pi m}{d+1} \neq 0$ for all $1 \le m \le d$. Therefore $\Lambda_{k,s,j}(a,b,c) > 0$ strictly for every $(k,s,j)$ and all $a,b,c > 0$. In particular $-\mathcal{K}_{\mathrm{KS}}^2$ is strictly positive definite, $\mathcal{K}_{\mathrm{KS}}$ is invertible with closed-form inverse
$$\mathcal{K}_{\mathrm{KS}}(a,b,c)^{-1} = -\mathcal{K}_{\mathrm{KS}}(a,b,c)\,\bigl(-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2\bigr)^{-1} = -\mathcal{K}_{\mathrm{KS}}(a,b,c)\, W\,\mathrm{diag}(\Lambda_{k,s,j}^{-1})\,W^T,$$
and
$$\det\bigl(\mathcal{K}_{\mathrm{KS}}(a,b,c)\bigr) = \sqrt{\det\bigl(-\mathcal{K}_{\mathrm{KS}}(a,b,c)^2\bigr)} = \prod_{k=1}^L\prod_{s=1}^M\prod_{j=1}^N \Lambda_{k,s,j}(a,b,c)^{1/2} > 0.$$

#### Step 1.2: Identification with $P_{L,M,N}(-1; a,b,c)$ and strict positivity
Inspecting every unit square of $B$:
- On an $xy$-square $\{(x,y,z),(x+1,y,z),(x+1,y+1,z),(x,y+1,z)\}$, the oriented product of the four edge signs of $\mathcal{K}_{\mathrm{KS}}$ is $(+1)\cdot (-1)^{x+1}\cdot (-1)\cdot (-(-1)^x) = -1$.
- On an $xz$-square, the product is $(+1)\cdot (-1)^{x+1+y}\cdot (-1)\cdot (-(-1)^{x+y}) = -1$.
- On a $yz$-square, the product is $(-1)^x\cdot (-1)^{x+y+1}\cdot (-(-1)^x)\cdot (-(-1)^{x+y}) = -1$.

Thus every coordinate $2\times 2$ face of $B$ is Kasteleyn-flat (product $-1$). Reordering the vertices of $B$ into white cubes ($x+y+z$ even) followed by black cubes ($x+y+z$ odd) puts $\mathcal{K}_{\mathrm{KS}}$ into block form $\begin{pmatrix} 0 & K_{\mathrm{KS}} \\ -K_{\mathrm{KS}}^T & 0 \end{pmatrix}$, where $K_{\mathrm{KS}}$ is the $V/2 \times V/2$ white-to-black bipartite Kasteleyn matrix (identical up to diagonal $\pm 1$ vertex gauge to the bipartite Kasteleyn matrix $K_B$ of Klivans–Saldanha `2007.08474`, Sec. 2, which uses $(K_B)_{w,b} = (-1)^{\sum_{\ell < \text{axis}} w_\ell}$). By Lemmas 2.3 and 2.5 of Klivans–Saldanha (`2007.08474`), on any 3D rectangular box $B$ there exists a global sign $\varepsilon_B \in \{+1,-1\}$ independent of $a,b,c$ such that
$$\det\bigl(K_B(a,b,c)\bigr) = \varepsilon_B \sum_{T \in \mathcal{T}(B)} (-1)^{\Tw(T)} a^{n_x(T)} b^{n_y(T)} c^{n_z(T)} = \varepsilon_B\, P_{L,M,N}(-1; a,b,c).$$
Since $\det(\mathcal{K}_{\mathrm{KS}}) = \det(K_{\mathrm{KS}})^2 = \det(K_B)^2 = P_{L,M,N}(-1; a,b,c)^2 > 0$ for all $a,b,c > 0$, the continuous function $P_{L,M,N}(-1; a,b,c)$ never vanishes on $(0,\infty)^3$, so it has a constant sign. Without loss of generality (by rotational invariance of twist $\Tw = T^{e_x} = T^{e_y} = T^{e_z}$ from Milet–Saldanha `1410.7693`), permute the axes so that $N$ is even. As $c \to \infty$ with $a=b=1$, the unique tiling maximizing $n_z(T)$ is the all-vertical tiling $T_{\mathrm{vert}} = \{((x,y,2k),(x,y,2k+1))\}$, which has zero horizontal dominoes and hence $\Tw(T_{\mathrm{vert}}) = 0$, contributing $+c^{V/2}$ while every other tiling has $n_z(T) \le V/2 - 2$. Thus $P_{L,M,N}(-1; 1,1,c) = +c^{V/2} + O(c^{V/2-2}) > 0$ for large $c$, and by continuity
$$P_{L,M,N}(-1; a,b,c) = +\prod_{k=1}^L\prod_{s=1}^M\prod_{j=1}^N \Lambda_{k,s,j}(a,b,c)^{1/4} > 0 \qquad \forall a,b,c > 0.$$
Setting $a=b=c=1$ gives $Z_{\mathrm{even}}(L,M,N) - Z_{\mathrm{odd}}(L,M,N) = P_{L,M,N}(-1) > 0$.

#### Step 1.3: Exact arithmetic factorizations in $\mathbb{Z}[a^2,b^2,c^2]$
For any $n \ge 1$, the characteristic polynomial of the skew-symmetric matrix $T_n$ has integer coefficients:
- If $n$ is even, $\det(t I_n - T_n) = \prod_{k=1}^{n/2}\bigl(t^2 + 4\cos^2\frac{\pi k}{n+1}\bigr) \in \mathbb{Z}[t^2]$, so $\alpha_k^{(n)} := 4\cos^2\frac{\pi k}{n+1}$ ($1 \le k \le n/2$) are the exact roots of a monic polynomial in $\mathbb{Z}[x]$.
- If $n$ is odd, the middle index $k = (n+1)/2$ has $\cos\frac{\pi k}{n+1} = 0$, and $\det(t I_n - T_n) = t \prod_{k=1}^{(n-1)/2}\bigl(t^2 + 4\cos^2\frac{\pi k}{n+1}\bigr)$, so $\alpha_k^{(n)}$ ($1 \le k \le (n-1)/2$) are again the exact roots of a monic polynomial in $\mathbb{Z}[x]$.

Moreover, for every $n$ even, evaluating $\det(t I_n - T_n)$ at $t = 0$ gives $\prod_{k=1}^{n/2} 4\cos^2\frac{\pi k}{n+1} = \det(-T_n) = 1$ (since $P_n$ has a unique domino tiling), whence $\prod_{k=1}^{n/2} 2\cos\frac{\pi k}{n+1} = 1$. Using the symmetry $\cos^2\frac{\pi(n+1-k)}{n+1} = \cos^2\frac{\pi k}{n+1}$ in the product formula yields:
- **Class I ($L,M,N$ all even):** Every $(k,s,j) \in [1,L/2]\times[1,M/2]\times[1,N/2]$ appears $2^3 = 8$ times, giving exponent $8/4 = 2$: $P_{L,M,N}(-1; a,b,c) = Q_{L,M,N}(a,b,c)^2$, where $Q_{L,M,N}(a,b,c) = \prod_{k=1}^{L/2}\prod_{s=1}^{M/2}\prod_{j=1}^{N/2}(a^2\alpha_k^{(L)} + b^2\alpha_s^{(M)} + c^2\alpha_j^{(N)})$ is symmetric in each root set separately with integer coefficients, hence $Q_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$ by the Fundamental Theorem of Symmetric Polynomials.
- **Class II ($L$ odd, $M,N$ even):** Terms with $k \neq (L+1)/2$ pair with multiplicity $8$ (exponent $2$), giving $R_{L,M,N}(a,b,c)^2$ with $R_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$; terms with $k = (L+1)/2$ have $\alpha_k^{(L)} = 0$ and multiplicity $2^2 = 4$ (exponent $1$), yielding $\prod_{s=1}^{M/2}\prod_{j=1}^{N/2}(b^2\alpha_s^{(M)} + c^2\alpha_j^{(N)}) = T_{M,N}(b,c)$, the exact 2D Kasteleyn generating function of $[0,M]\times[0,N]$.
- **Class III ($L,M$ odd, $N$ even):** Terms with $k \neq (L+1)/2$ and $s \neq (M+1)/2$ have multiplicity $8$ (exponent $2$), giving $(R^{(2)}_{L,M,N})^2$ with $R^{(2)}_{L,M,N} \in \mathbb{Z}[a^2,b^2,c^2]$; terms with $k = (L+1)/2, s \neq (M+1)/2$ give $\tilde{T}_{M,N}(b,c) := \prod_{s=1}^{(M-1)/2}\prod_{j=1}^{N/2}(b^2\alpha_s^{(M)} + c^2\alpha_j^{(N)}) \in \mathbb{Z}[b^2,c^2]$; terms with $s = (M+1)/2, k \neq (L+1)/2$ give $\tilde{T}_{L,N}(a,c) \in \mathbb{Z}[a^2,c^2]$; and the single line $k = (L+1)/2, s = (M+1)/2$ has multiplicity $2$ (exponent $1/2$), yielding $\prod_{j=1}^{N/2}(c^2\alpha_j^{(N)})^{1/2} = c^{N/2}\prod_{j=1}^{N/2} 2\cos\frac{\pi j}{N+1} = c^{N/2}$. Since $T_{L,N}(a,c) = c^{N/2}\tilde{T}_{L,N}(a,c)$, this gives $P_{L,M,N}(-1; a,b,c) = c^{N/2}\tilde{T}_{L,N}(a,c)\tilde{T}_{M,N}(b,c)(R^{(2)}_{L,M,N})^2$. $\square$

---

### 2. Proof of Theorem 2 (Exact Polynomial-Time Signed Twist Moments $M_{2r}^{(-)}$)

By reflection symmetry of the box ($x \mapsto L - 1 - x$), $Z_{-t}(L,M,N) = Z_t(L,M,N)$, so all odd signed moments vanish: $M_{2r+1}^{(-)}(L,M,N) = 0$. By rotational invariance of twist ($\Tw = T^{e_x} = T^{e_y} = T^{e_z}$), permute the box axes so that $N = \min(L,M,N) \le V^{1/3}$.

#### Step 2.1: Exact signed multi-edge correlation determinant (Jacobi / Matrix Determinant Lemma)
Let $K_B$ be the $n\times n$ ($n = V/2$) integer bipartite Kasteleyn matrix of $B$ with $\det(K_B) = \varepsilon_B P_B(-1) \neq 0$ (Theorem 1). For any horizontal edge $e = (w_e, b_e)$ of $B$, let $K_e := (K_B)_{w_e, b_e} \in \{+1,-1\}$, and define the edge correlation matrix on the set $\mathcal{E}_H$ of all horizontal edges ($|\mathcal{E}_H| \le 2V$) by
$$G_{e, f} := K_e\, (K_B^{-1})_{b_e, w_f} \qquad (e, f \in \mathcal{E}_H).$$

**Lemma 2.1.** *For any tuple $S = \{e_1, \dots, e_m\} \subseteq \mathcal{E}_H$ of $m$ distinct edges,*
$$\sum_{\substack{T \in \mathcal{T}(B) \\ S \subseteq T}} (-1)^{\Tw(T)} = P_B(-1) \det\bigl(G_{e_p, e_q}\bigr)_{1 \le p,q \le m}.$$

*Proof.* Introduce formal edge variables $z_{e_1}, \dots, z_{e_m}$ multiplying the entries $(K_B)_{w_{e_p}, b_{e_p}}$ in $K_B$, and let $K(z) = K_B + \sum_{p=1}^m (z_{e_p} - 1) K_{e_p} u_{w_{e_p}} v_{b_{e_p}}^T$. By Klivans–Saldanha (`2007.08474`),
$$\det K(z) = \varepsilon_B \sum_{T \in \mathcal{T}(B)} (-1)^{\Tw(T)} \prod_{p : e_p \in T} z_{e_p}.$$
If two distinct edges $e_p, e_q \in S$ share a white vertex ($w_{e_p} = w_{e_q}$) or a black vertex ($b_{e_p} = b_{e_q}$), then no tiling $T$ can contain both $e_p$ and $e_q$ (LHS $= 0$), while the matrix $(G_{e_r, e_s})$ has two identical columns (if $w_{e_p} = w_{e_q}$) or proportional rows (if $b_{e_p} = b_{e_q}$), so RHS $= 0$. Otherwise the $m$ white vertices $W_S = \{w_{e_1},\dots,w_{e_m}\}$ and $m$ black vertices $B_S = \{b_{e_1},\dots,b_{e_m}\}$ are all distinct. By the coefficient of $z_{e_1}\cdots z_{e_m}$ in $\det K(z)$ and Jacobi's complementary minor identity,
$$[z_{e_1}\cdots z_{e_m}] \det K(z) = \Bigl(\prod_{p=1}^m K_{e_p}\Bigr) \det(K_B) \det\bigl((K_B^{-1})_{B_S, W_S}\bigr) = \varepsilon_B P_B(-1) \det\bigl(G_{e_p, e_q}\bigr)_{1 \le p,q \le m}.$$
Dividing by $\varepsilon_B$ yields the lemma. $\square$

#### Step 2.2: Polynomial-time expansion of $M_{2r}^{(-)}(L,M,N)$ and exact CRT complexity
Write the box twist as a quadratic form in edge indicators $\mathbf{1}_e(T) \in \{0,1\}$:
$$\Tw(T) = \sum_{\{e, f\} \in \mathcal{I}} \tau(e, f)\, \mathbf{1}_e(T)\,\mathbf{1}_f(T), \qquad \tau(e,f) = \frac{1}{4}\det\bigl(v(f), v(e), e_z\bigr) \in \left\{\pm\frac{1}{4}\right\},$$
where $\mathcal{I}$ is the set of unordered pairs of perpendicular horizontal edges $\{e, f\}$ with $z(e) < z(f)$ sharing a unit square in their vertical projection. Each unit square $(x,y)$ has at most $4$ incident horizontal edges per layer and $\binom{N}{2}$ layer pairs, so $|\mathcal{I}| \le 2 L M N(N-1) \le 2 V N \le 2 V^{4/3}$.

Expanding $\Tw(T)^{2r}$ and applying Lemma 2.1 to every product of $\le 4r$ distinct edge indicators gives:
$$\frac{M_{2r}^{(-)}(L,M,N)}{P_B(-1)} = \sum_{(p_1, \dots, p_{2r}) \in \mathcal{I}^{2r}} \left(\prod_{a=1}^{2r} \tau(p_a)\right) \det\bigl(G_{S(p_1,\dots,p_{2r})}\bigr),$$
where $S(p_1,\dots,p_{2r}) = \bigcup_{a=1}^{2r} p_a$ has cardinality $|S| \le 4r$. Each of the $|\mathcal{I}|^{2r} \le (2 V^{4/3})^{2r} = O(V^{8r/3})$ terms requires evaluating a single determinant of size at most $4r \times 4r$, which takes $O(r^3) = O(1)$ ring operations for fixed $r$.

To obtain the **exact integer** $M_{2r}^{(-)}(L,M,N) \in \mathbb{Z}$ without floating-point error:
1. Every tiling of $B$ has $V/2$ dominoes and at most $6$ neighbor choices per white cube, so $0 < P_B(-1) \le P_B(1) \le 6^{V/2}$. By Milet's upper bound $|\Tw(T)| \le \frac{1}{16} V N$ (`1503.04617`, Prop. 6.1),
   $$|M_{2r}^{(-)}(L,M,N)| \le 6^{V/2} \left(\frac{V N}{16}\right)^{2r},$$
   so both $P_B(-1)$ and $M_{2r}^{(-)}$ have bit-length $B_{\max} = O(V + r \log V)$.
2. Choose distinct primes $p_1, \dots, p_k$ with $p_i > 4$ and $p_i \nmid P_B(-1)$ such that $\prod_{i=1}^k p_i > 2\cdot 6^{V/2}(VN/16)^{2r}$. Because $P_B(-1) \le 6^{V/2}$ has at most $O(V/\log V)$ prime factors, testing $O(V)$ consecutive primes of size $\Theta(V \log V)$ (or fixed word-sized primes $p \approx 4.5\times 10^5$ for practical instances) deterministically finds $k = O(V/\log V)$ valid primes with $\det(K_B) \not\equiv 0 \pmod{p_i}$.
3. Over each $\mathbb{F}_{p_i}$, compute $\det(K_B) \bmod p_i$ and $K_B^{-1} \bmod p_i$ in $O(V^3)$ field operations, form $G \bmod p_i$, compute $M_{2r}^{(-)}/P_B(-1) \bmod p_i$ in $O(V^{8r/3})$ field operations, and multiply by $\det(K_B) \bmod p_i$ to get $(\varepsilon_B P_B(-1) \bmod p_i,\, \varepsilon_B M_{2r}^{(-)} \bmod p_i)$.
4. Reconstruct $\det(K_B) = \varepsilon_B P_B(-1)$ and $\varepsilon_B M_{2r}^{(-)}$ in $\mathbb{Z}$ via the Chinese Remainder Theorem; since $P_B(-1) > 0$ (Theorem 1), $\varepsilon_B = \sgn(\det(K_B))$ is uniquely determined, yielding exact $P_B(-1)$ and $M_{2r}^{(-)} \in \mathbb{Z}$ in total bit complexity $\tilde{O}(V^{8r/3 + 1})$ (uniformly for all $L,M,N$!).

#### Step 2.3: $O(V^3)$ tensor-contracted algorithm for $r=1$ ($M_2^{(-)}$)
For $r = 1$, writing $W_{ij} = \tau(e_i, e_j)$ ($W = W^T$, $W_{ii} = 0$) gives
$$\frac{M_2^{(-)}}{P_B(-1)} = \frac{1}{4} S_4 + S_3 + \frac{1}{2} S_2,$$
where $S_2 = \sum_{i,j} W_{ij}^2 \det G_{\{i,j\}}$, $S_3 = \sum_{i,j,k} W_{ij} W_{ik} \det G_{\{i,j,k\}}$, and $S_4 = \sum_{i,j,k,l} W_{ij} W_{kl} \det G_{\{i,j,k,l\}}$ (automatically vanishing whenever indices coincide because two rows/columns of $G$ coincide!). Expanding the $2\times 2$, $3\times 3$, and $4\times 4$ determinants into cycle types of $S_2, S_3, S_4$ reduces every single sum to matrix products of $G$, $G \odot G^T$, $W$, and $A := W \odot G$:
- $S_2 = \sum_{i,j} W_{ij}^2 (g_i g_j - G_{ij}G_{ji})$ with $g_i = G_{ii}$;
- $S_3 = \sum_i g_i (Wg)_i^2 - \sum_i g_i (W(G\odot G^T) \odot W)_{i,\cdot}\mathbf{1} - 2\langle W(G\odot G^T)\mathbf{1},\, Wg\rangle + 2\operatorname{Tr}(A^T G A)$;
- $S_4 = \bigl(\sum_{i,j} W_{ij}(g_i g_j - G_{ij}G_{ji})\bigr)^2 - 4(Wg)^T (G\odot G^T)(Wg) + 2\operatorname{Tr}\bigl((W(G\odot G^T))^2\bigr) + 4\langle Wg,\, \mathrm{diag}(GAG + G^T A^T G^T)\rangle - 4\operatorname{Tr}((AG)^2) - 2\sum_{k,l} W_{kl}\langle G_{\cdot k}\odot G_{l\cdot}^T,\, W(G_{k\cdot}^T\odot G_{\cdot l})\rangle$.

Since $W$ has only $O(VN) = O(V^{4/3})$ nonzeros and at most $4N$ nonzeros per row, every dense contraction takes $O(E^3) = O(V^3)$ operations and the final sparse contraction takes $O(E \cdot |\mathrm{nnz}(W)| \cdot N) = O(V^2 N^2) \le O(V^{8/3})$ operations, yielding $O(V^3)$ arithmetic operations per prime and $\tilde{O}(V^4)$ total bit complexity for exact $M_2^{(-)}(L,M,N) \in \mathbb{Z}$. $\square$

---

### 3. Proof of Theorem 3 (Complete Complexity Dichotomy for $\textsc{BoxSubgraphTwist}(q)$ at Height $N=4$)

Let $B = [0,L]\times[0,M]\times[0,4]$ with $L,M \ge 1$ and $H \subseteq B$ a spanning subgraph (all $4LM$ cubes of $B$, a specified subset $E(H) \subseteq E(B)$ of domino edges). Every tiling $T \in \mathcal{T}(H)$ is a tiling of $B$ and inherits the exact integer box twist $\Tw(T) \in \mathbb{Z}$.

#### Case 1: $q = -1$ ($\mathsf{FP}$)
Restricting the bipartite Kasteleyn matrix $K_B$ of $B$ to $H$ by zeroing out edges not in $E(H)$ yields $K_H$. Every tiling $T \in \mathcal{T}(H)$ has the exact same Kasteleyn sign $\varepsilon_B (-1)^{\Tw(T)}$ as in $B$, so
$$P_H(-1) = \sum_{T \in \mathcal{T}(H)} (-1)^{\Tw(T)} = \varepsilon_B \det(K_H).$$
Since $N = 4$ is even, the all-vertical tiling $T_{\mathrm{vert}} = \{((x,y,0),(x,y,1)),\, ((x,y,2),(x,y,3))\}$ of $B$ has $\Tw(T_{\mathrm{vert}}) = 0$, so its determinant contribution in $\det(K_B)$ equals $\varepsilon_B = \sgn(\sigma_{T_{\mathrm{vert}}})\prod_{e \in T_{\mathrm{vert}}} (K_B)_e$, computable in $O(LM)$ time. Evaluating $\det(K_H) \in \mathbb{Z}$ by exact integer Gaussian elimination (or CRT) computes $P_H(-1)$ in $\mathsf{FP}$.

#### Case 2: $q \in \overline{\mathbb{Q}}\setminus\{0, \pm 1, \pm i\}$ ($\mathsf{\#P}$-hard via Construction 1)
We construct an explicit height-$4$ **Rail-and-Bridge** spanning subgraph $H_{\mathrm{RB}}(n, \mathcal{B}) \subseteq [0, 4n]\times[0, 3m+2]\times[0, 4]$ parameterized by $n$ rails ($u \in \{0,\dots,n-1\}$) and an ordered list $\mathcal{B} = ((u_0,v_0), \dots, (u_{m-1}, v_{m-1}))$ of $m$ bridges with $0 \le u_r < v_r \le n-1$:
1. **Vertex rails $L_u$ ($z=1$) and frozen twins $L_u^*$ ($z=2$):** For each $u \in \{0,\dots,n-1\}$, $L_u$ is the even simple rectangular cycle in plane $z=1$ bounding $[4u, 4u+3] \times [0, 3m+1]$ (traversed starting at $(4u,0,1)$ along $+x$, $+y$, $-x$, $-y$). It has exactly two perfect matchings $L_u^{(0)}$ and $L_u^{(1)}$ indexed by a binary spin $x_u \in \{0,1\}$. Directly above it at $z=2$, place the frozen matching $L_u^* := L_u^{(0)} + e_z$ (isolated edges in $H_{\mathrm{RB}}$).
2. **Edge bridges $L_{e_r}$:** For each $r \in \{0,\dots,m-1\}$ with $(u_r, v_r)$, place $L_{e_r}$ in slice $y_r := 3r + 2$ as the vertical rectangular cycle in the $xz$-plane spanning $x \in [x_L, x_R] := [4u_r + 2,\, 4v_r + 1]$ and $z \in [0, 3]$ (traversed starting at $(x_L, y_r, 0)$ along $+x$, $+z$, $-x$, $-z$). Since $x_R - x_L = 4(v_r - u_r) - 1$ is odd, this cycle has even length and two matchings $B_r^{(0)}, B_r^{(1)}$ indexed by $s_r \in \{0,1\}$. Notice $x_L = 4u_r + 2$ lies strictly inside rail $L_{u_r}$ and $x_R = 4v_r + 1$ lies strictly inside rail $L_{v_r}$.
3. **Explicit frozen complement $t_*$:** All remaining cubes of $B \setminus \bigcup_u (L_u \cup L_u^*) \setminus \bigcup_r L_{e_r}$ are partitioned into isolated edges of $H_{\mathrm{RB}}$:
   - In bridge slice $y_r = 3r+2$: at $z \in \{0,3\}$, pair $(2k, y_r, z)-(2k+1, y_r, z)$ for $x \in [0, x_L - 1]$ (even length $4u_r+2$) and $x \in [x_R+1, 4n-1]$ (even length $4(n-v_r)-2$); at $z \in \{1,2\}$, place vertical dominoes $((x, y_r, 1), (x, y_r, 2))$ for every $x \notin \{x_L, x_R\}$ not on a rail.
   - In non-bridge slice pairs $(y_a, y_b) = (3b, 3b+1)$ ($b = 0,\dots,m$): for each $u$ and $x \in \{4u, 4u+3\}$ (rail sides), place $e_y$-dominoes $((x, y_a, z), (x, y_b, z))$ at $z \in \{0,3\}$; for $x \in \{4u+1, 4u+2\}$, at end-bars $y \in \{0, 3m+1\}$ place $e_x$-dominoes $((4u+1, y, z), (4u+2, y, z))$ at $z \in \{0,3\}$, and elsewhere place two vertical dominoes $(0,1)$ and $(2,3)$.

The spanning subgraph $H_{\mathrm{RB}}$ is the disjoint union of the $n$ cycles $L_u$, the $m$ cycles $L_{e_r}$, and the isolated edges of $t_* \cup \bigcup_u L_u^*$, so its $2^{n+m}$ tilings $T(x, s)$ are indexed bijectively by $(x, s) \in \{0,1\}^n \times \{0,1\}^m$.

**Lemma 3.1 (Exact Twist Formula for Construction 1).** *For every $(x, s) \in \{0,1\}^n \times \{0,1\}^m$,*
$$\Tw\bigl(T(x, s)\bigr) = \sum_{r=0}^{m-1} (-1)^r \cdot 2\, s_r\, (x_{u_r} - x_{v_r}).$$

*Proof.* In every tiling $T(x, s)$:
1. The horizontal dominoes at $z = 3$ are the exact vertical translate ($z \mapsto z+3$) of those at $z = 0$, so $v(d_3) = -v(d_0)$. Thus $(z=0, z=3)$ pairs contribute $0$, while any horizontal domino $d_{\mathrm{mid}}$ at $z \in \{1,2\}$ sandwiched between $d_0$ and $d_3$ receives $\frac{1}{4}\det(v(d_{\mathrm{mid}}), v(d_0), e_z) + \frac{1}{4}\det(-v(d_0), v(d_{\mathrm{mid}}), e_z) = \frac{1}{2}\det(v(d_{\mathrm{mid}}), v(d_0), e_z)$.
2. Between $z = 1$ and $z = 2$, on each rail $u$: if $x_u = 0$, then $L_u^{(0)}$ and $L_u^*$ have opposite vectors $v(d_1) = -v(d_2)$ everywhere, so both $(z=1, z=2)$ pairs and all interactions with $z \in \{0,3\}$ vanish identically. If $x_u = 1$, shifting the matching along the vertical sides reverses $v(d_1)$ so $v(d_1) = v(d_2)$, which equals $-e_y$ uniformly on the left side $x = 4u$ and $+e_y$ uniformly on the right side $x = 4u+3$; at the four corners of $L_u$, the $(z=1, z=2)$ interactions cancel pairwise ($-1 + 1 = 0$ at $y = 0$, and symmetrically at $y = 3m+1$). Hence a horizontal $e_x$-domino $d_0$ at $z=0$ (and $d_3$ at $z=3$) crossing a vertical side of $L_u$ contributes $2 \cdot \frac{1}{2} x_u \det(v(d_2), v(d_0), e_z) = x_u \det(\pm e_y, v(d_0), e_z)$.
3. In non-bridge slices, all $z \in \{0,3\}$ dominoes overlapping rails are parallel to the rail edges beneath/above them, contributing $0$. In bridge slice $y_r = 3r+2$ (where $(-1)^{y_r} = (-1)^r$), every unshifted $(2k, 2k+1)$ domino at $z=0$ has $v(d_0) = (-1)^r e_x$, while every shifted $(2k-1, 2k)$ domino (occurring solely inside $[x_L+1, x_R-1] = [4u_r+3, 4v_r]$ when $s_r = 1$) has $v(d_0) = -(-1)^r e_x$:
   - For $w < u_r$, $w > v_r$, or $u_r < w < v_r$, both sides $4w, 4w+3$ see the same $v(d_0)$ while $v(d_2) = \mp e_y$ has opposite signs on the two sides, summing to $0$.
   - For $w = u_r$, the left side $4u_r$ sees fixed $v(d_0) = (-1)^r e_x$ (contributing $+(-1)^r x_{u_r}$) while the right side $4u_r+3$ lies inside bridge $r$ and sees $v(d_0) = (-1)^{r+s_r} e_x$ (contributing $-(-1)^{r+s_r} x_{u_r}$), totaling $(-1)^r x_{u_r}(1 - (-1)^{s_r}) = +(-1)^r \cdot 2 s_r x_{u_r}$.
   - For $w = v_r$, the left side $4v_r$ lies inside bridge $r$ ($+(-1)^{r+s_r} x_{v_r}$) and the right side $4v_r+3$ is fixed ($-(-1)^r x_{v_r}$), totaling $-(-1)^r \cdot 2 s_r x_{v_r}$.

Summing over $r = 0,\dots,m-1$ proves Lemma 3.1. $\square$

Summing $q^{\Tw(T(x,s))}$ over $s \in \{0,1\}^m$ yields
$$P_{H_{\mathrm{RB}}}(q) = \sum_{x \in \{0,1\}^n} \prod_{r=0}^{m-1} (A_{r \bmod 2})_{x_{u_r}, x_{v_r}}, \qquad A_{\mathrm{even}} = \begin{pmatrix} 2 & 1 + q^{-2} \\ 1 + q^2 & 2 \end{pmatrix}, \quad A_{\mathrm{odd}} = A_{\mathrm{even}}^T.$$
Let $t := q + q^{-1}$. Since $q \notin \{0, \pm 1, \pm i\}$, we have $t^2 = (1+q^2)(1+q^{-2}) \notin \{0, 4\}$. Given any input graph $G = (V, E)$, we implement symmetric two-state Ising edge interactions $W(y) = c \begin{pmatrix} y & 1 \\ 1 & y \end{pmatrix}$ ($c \neq 0$) in height $N=4$ as follows:
- **Gadget 1A (generic $q$, $y_A \notin \{-1, \pm i\}$):** Assign each edge $e=(u,v)$ ($u<v$) two consecutive bridges (one even $r$, one odd $r$). The effective edge matrix is the Hadamard product
  $$A_{\mathrm{even}} \odot A_{\mathrm{odd}} = \begin{pmatrix} 4 & t^2 \\ t^2 & 4 \end{pmatrix} = t^2 \begin{pmatrix} y_A & 1 \\ 1 & y_A \end{pmatrix}, \qquad y_A := \frac{4}{t^2} \notin \{0, 1, \infty\}.$$
- **Gadget 1B (when $y_A = \pm i$, i.e., $t^2 = \mp 4i$):** Place the original rails $0,\dots,n-1$ in order, and for each edge $e=(u,v)$ ($u<v$), insert two auxiliary rails $w_{e,1}, w_{e,2}$ immediately to the right of $u$; since $u+1 \le v$, every edge satisfies $\mathrm{pos}(u) < \mathrm{pos}(w_{e,1}) < \mathrm{pos}(w_{e,2}) < \mathrm{pos}(v)$ simultaneously. Attach 4 consecutively interleaved bridges per edge: $(u, w_{e,1})$ even, $(u, w_{e,2})$ odd, $(w_{e,1}, v)$ even, $(w_{e,2}, v)$ odd. Summing out the auxiliary spins $x_{w_{e,1}}, x_{w_{e,2}}$ yields the symmetric edge matrix
  $$(A_{\mathrm{even}}^2) \odot (A_{\mathrm{odd}}^2) = \begin{pmatrix} (4+t^2)^2 & 16 t^2 \\ 16 t^2 & (4+t^2)^2 \end{pmatrix} = 16 t^2 \begin{pmatrix} y_B & 1 \\ 1 & y_B \end{pmatrix}, \qquad y_B = \frac{(y_A + 1)^2}{4 y_A} = \frac{(1 \pm i)^2}{\pm 4i} = \frac{1}{2}.$$
- **Gadget 1C (when $y_A = -1$, i.e., $t^2 = -4$):** Using the same auxiliary rail layout $\mathrm{pos}(u) < \mathrm{pos}(w_{e,1}) < \mathrm{pos}(w_{e,2}) < \mathrm{pos}(v)$, attach 8 consecutively interleaved bridges per edge: one even $(u, w_{e,1})$, one odd $(u, w_{e,2})$, followed by three even $(w_{e,1}, v)$ interleaved with three odd $(w_{e,2}, v)$. Let $M_1 := A_{\mathrm{even}}\, A_{\mathrm{even}}^{\odot 3}$ and $M_2 := A_{\mathrm{odd}}\, A_{\mathrm{odd}}^{\odot 3} = M_1^T$. At $t^2 = -4$ we have $q^2 + q^{-2} = t^2 - 2 = -6$, $(1+q^2)^2 + (1+q^{-2})^2 = (q^4+q^{-4}) + 2(q^2+q^{-2}) + 2 = 34 - 12 + 2 = 24$, and $(1+q^2)^2(1+q^{-2})^2 = t^4 = 16$, so summing out $x_{w_{e,1}}, x_{w_{e,2}}$ produces the exact symmetric matrix
  $$M_1 \odot M_2 = \begin{pmatrix} 256 + 16(-4)(24) + 16(16) & 4(-4)(16 + 4\cdot 24 + 16) \\ 4(-4)(16 + 4\cdot 24 + 16) & 256 + 16(-4)(24) + 16(16) \end{pmatrix} = \begin{pmatrix} -1024 & -2048 \\ -2048 & -1024 \end{pmatrix} = (-2048)\begin{pmatrix} 1/2 & 1 \\ 1 & 1/2 \end{pmatrix},$$
  again with $y_C = \frac{1}{2}$.

In every subcase of $q \in \overline{\mathbb{Q}}\setminus\{0,\pm 1,\pm i\}$, we obtain in polynomial time a reduction from the symmetric Ising partition function $Z_{W(y)}(G) = c^{|E|} \sum_{j=0}^{|E|} N_j(G) y^j$ with $y \in \overline{\mathbb{Q}}\setminus\{0, 1, -1, i, -i\}$ (where $N_j(G)$ is the number of 2-colorings of $G$ having exactly $j$ monochromatic edges). If $y$ is a root of unity ($y = e^{i\theta}$ with $\theta \notin \frac{\pi}{2}\mathbb{Z}$), apply one $2$-stretch (replace each edge of $G$ by a path of length $2$): the effective edge matrix becomes $W(y)^2 = c^2(2y)\begin{pmatrix} y' & 1 \\ 1 & y' \end{pmatrix}$ with $y' = \frac{y + y^{-1}}{2} = \cos\theta \in (-1, 1)\setminus\{0\}$, which is **not** a root of unity (the only real roots of unity are $\pm 1$). Thus we may assume $y \neq 0$ is not a root of unity, so $y^1, y^2, \dots, y^{|E|+1}$ are pairwise distinct. Replacing each edge of $G$ by $k$ parallel edges ($k = 1,\dots,|E|+1$; polynomial size $O(k|E|)$) yields $\sum_{j=0}^{|E|} N_j(G) (y^k)^j = c^{-k|E|} Z_{W(y)}(G^{(k)})$. Solving the resulting $(|E|+1)\times(|E|+1)$ nonsingular Vandermonde linear system recovers all $N_j(G)$ and hence evaluates $Z_{\binom{2\ 1}{1\ 2}}(G) = \sum_{j=0}^{|E|} N_j(G) 2^j$, which is $\mathsf{\#P}$-hard by Bulatov–Grohe's dichotomy theorem for nonnegative symmetric matrices (stated as Theorem `basicsharp` in Cai–Chen–Lu `0903.4728`; see also Goldberg–Grohe–Jerrum–Thurley `0804.1932` and Kotek `1110.3639`).

#### Case 3: $q = \pm i$ ($\mathsf{\#P}$-hard via Construction 2 — 3-State Theta-Rails and Theta-Bridges)
At $q = \pm i$, $t = q+q^{-1} = 0$, so pure 2-state rail-and-bridge loops become degenerate. We resolve $q = \pm i$ with an explicit 3-state height-$4$ construction $H_3(G) \subseteq [0, 8n]\times[0, 10m+2]\times[0, 4]$:
1. **3-state Theta-Rails $\Theta_u$ ($z=1$) and frozen twins $\Theta_u^*$ ($z=2$):** For each vertex $u \in \{0,\dots,n-1\}$, $\Theta_u$ is a theta-graph in plane $z = 1$ with endpoints $w_u = (8u+3, 0, 1)$ and $b_u = (8u+3, M-1, 1)$ ($M = 10m+2$, so $M-1$ is odd) joined by three internally disjoint paths of even interior length: the left branch running along $x = 8u$, the middle branch along $x = 8u+3$, and the right branch along $x = 8u+6$. A theta-graph whose three branches each have even interior length has **exactly three** perfect matchings $T_L, T_M, T_R$ indexed by a 3-state spin $a_u \in \{0,1,2\}$ (depending on which branch covers $\{w_u, b_u\}$). Directly above $\Theta_u$ at $z = 2$, place the frozen twin $\Theta_u^* := T_M + e_z$ (fixed to state $1$).
2. **Paired 3-state Theta-Bridges:** Duplicate each edge $e_j = (u_j, v_j)$ ($u_j < v_j$) of $G$ twice consecutively at indices $r = 2j, 2j+1$ ($m_{\mathrm{tot}} = 2m$). Bridge $r$ sits in the 3-slice band $Y_r = \{y_r, y_r+1, y_r+2\}$ where $y_r := 5r + 2$ (note $y_r \equiv r \pmod 2$), as a 3-state theta-graph between $w_r = (8u_r+2, y_r+1, 3)$ and $b_r = (8v_r+5, y_r+1, 3)$:
   - *Middle branch ($c_r = 1$):* straight along $y = y_r+1, z = 3$ from $x = 8u_r+3$ to $8v_r+4$.
   - *Left branch ($c_r = 0$, in slice $y_r$):* drops vertically at $x = 8u_r+2$ ($z=3\to 0$, strictly inside the left loop of $\Theta_{u_r}$), runs along $z=0$ from $8u_r+3$ to $8v_r+1$, rises vertically at $x = 8v_r+1$ ($z=0\to 3$, strictly inside the left loop of $\Theta_{v_r}$), and connects along $z=3$ to $8v_r+5$.
   - *Right branch ($c_r = 2$, in slice $y_r+2$):* steps to $x = 8u_r+4$ at $z=3$, drops vertically at $x = 8u_r+4$ ($z=3\to 0$, strictly inside the right loop of $\Theta_{u_r}$), runs along $z=0$ from $8u_r+5$ to $8v_r+5$, and rises vertically at $x = 8v_r+5$ ($z=0\to 3$, strictly inside the right loop of $\Theta_{v_r}$).
   All three branches have even interior length, giving exactly 3 matchings indexed by $c_r \in \{0,1,2\}$.
3. **Explicit complement tiling $t_*$:** Every remaining strip at $z \in \{0,3\}$ in slices $\{y_r, y_r+1, y_r+2\}$ has even length and is tiled by $e_x$-dominoes; all free $(z=1,2)$ columns in $Y_r$ take vertical $(1,2)$ dominoes; non-bridge slice pairs $(5b, 5b+1)$ take $e_y$-dominoes on rail bars $\{8u, 8u+3, 8u+6\}$ at $z \in \{0,3\}$, $e_x$-dominoes at end-bars $y \in \{0, M-1\}$, and pairs of vertical dominoes $(0,1),(2,3)$ on all empty columns (including the separator column $8u+7$).

Thus the $3^{n + 2m}$ tilings $T(a, c)$ of $H_3(G)$ are indexed bijectively by $(a, c) \in \{0,1,2\}^n \times \{0,1,2\}^{2m}$.

**Lemma 3.2 (Exact Twist Decomposition for Construction 2).** *Outside the bands $Y_r$, all twist contributions vanish identically. Inside band $Y_r$ (bridge $r$ between $u_r < v_r$), every rail $w \notin \{u_r, v_r\}$ contributes $0$ regardless of $a_w \in \{0,1,2\}$, and the exact band twist is*
$$\Tw_{Y_r}(a_{u_r}, a_{v_r}, c_r) = (-1)^r \cdot 2\Bigl[(\mathbf{1}_{a_{u_r}=2} - \mathbf{1}_{a_{u_r}=0}) + (\mathbf{1}_{a_{v_r}=0} - \mathbf{1}_{a_{v_r}=2}) + \mathbf{1}_{c_r=0}(\mathbf{1}_{a_{u_r}=0} - \mathbf{1}_{a_{v_r}=0}) + \mathbf{1}_{c_r=2}(\mathbf{1}_{a_{v_r}=2} - \mathbf{1}_{a_{u_r}=2})\Bigr].$$

*Proof.* The same $z=1,2$ twin mechanism applies: in state $a_w = 1$, $\Theta_w$ cancels $\Theta_w^*$ identically; in state $a_w = 0$ (resp. $a_w = 2$), $v(d_1) + v(d_2)$ is nonzero exclusively on the two vertical bars $\{8w, 8w+3\}$ of the left loop (resp. $\{8w+3, 8w+6\}$ of the right loop) with opposite signs $\mp 2 e_y$. For any $w \notin \{u_r, v_r\}$ and every slice in $Y_r$, all three bars of $\Theta_w$ lie within a single uniform parity run of $e_x$-dominoes at $z=0$ and $z=3$, so the two shifted bars cancel to $0$. The $e_y$-connector dominoes at $(8u_r+2, z=3)$ and $(8v_r+5, z=3)$ sit over adjacent $e_x$-dominoes of opposite $y$-parity at $z=0$ and cancel identically. Summing the remaining crossing squares on the left/right loops of $u_r$ and $v_r$ across the three slices $\{y_r, y_r+1, y_r+2\}$ gives the exact formula above (exhaustively verified across all $3^4 = 81$ states $(a_0,a_1,a_2,c_0)$ including an intermediate rail in `verify.py`). $\square$

Because each edge $e_j = (u_j, v_j)$ receives two consecutive bridges at $r = 2j$ (even, $(-1)^r = +1$) and $r = 2j+1$ (odd, $(-1)^r = -1$), the $c$-independent base terms cancel identically between the two bridges. Evaluating at $q = \pm i$ (where $q^{\pm 2} = -1$), summing over a single bridge state $c_r \in \{0,1,2\}$ produces the $3\times 3$ matrix
$$B(\pm i) = \begin{pmatrix} 3 & 1 & -1 \\ 1 & 3 & 1 \\ -1 & 1 & 3 \end{pmatrix}, \qquad B(\pm i)^{\odot 2} = \begin{pmatrix} 9 & 1 & 1 \\ 1 & 9 & 1 \\ 1 & 1 & 9 \end{pmatrix}.$$
Hence for every graph $G$,
$$P_{H_3(G)}(+i) = P_{H_3(G)}(-i) = \sum_{a \in \{0,1,2\}^{V(G)}} \prod_{(u,v) \in E(G)} \bigl(9\,\mathbf{1}_{a_u = a_v} + \mathbf{1}_{a_u \neq a_v}\bigr) = Z_{\mathrm{Potts}}(G; 3, y = 9).$$
Since $\begin{pmatrix} 9&1&1\\1&9&1\\1&1&9 \end{pmatrix}$ is a connected symmetric nonnegative matrix of rank $3 > 1$, computing $Z_{\mathrm{Potts}}(G; 3, 9)$ is $\mathsf{\#P}$-hard by Bulatov–Grohe (Theorem `basicsharp` in `0903.4728`); equivalently, $k$-thickening ($k = 1,\dots,|E|+1$) and Vandermonde interpolation at $x_k = 9^k$ directly recovers $\text{\#3-COLORING}(G)$.

#### Case 4: $q = +1$ ($\mathsf{\#P}$-hard via Construction 3 — Height-4 General Cubic-Bipartite Embedding)
Counting perfect matchings $|\mathrm{PM}(G)|$ of bipartite graphs $G = (A \sqcup B, E)$ with $|A| = |B| = n$ and maximum degree $\Delta(G) \le 3$ is $\mathsf{\#P}$-complete (Valiant 1979; Dagum–Luby 1992; see Pak–Yang `1305.2154`). Given such $G$, first test in polynomial time (Hopcroft–Karp) whether $G$ admits at least one perfect matching $M_0$; if not, output $0$. Otherwise construct a height-$4$ spanning subgraph $H(G) \subseteq [0, 18n]\times[0, 4m+6]\times[0, 4]$ ($m = |E| \le 3n$):
1. **Two-layer lattice subdivision $\Gamma \subset z \in \{0,1\}$:** Place $a_i \in A$ at $(18i+5, 1, 0)$ (white: sum $18i+6$ even) and $b_j \in B$ at $(18j+14, Y_{\mathrm{top}}, 0)$ with $Y_{\mathrm{top}} = 4m+3$ (black: sum $18j+4m+17$ odd). Assign the $\le 3$ incident edges of $a_i$ to distinct vertical port columns $p_A \in \{18i+2, 18i+5, 18i+8\}$ and those of $b_j$ to $p_B \in \{18j+11, 18j+14, 18j+17\}$. Every port column is globally unique and pairwise separated by $\Delta x \ge 3$. Route edge $e_r = (a_i, b_j)$ ($r = 0,\dots,m-1$) horizontally along $y=1$ from $a_i$ to $p_A$, vertically up along $p_A$ in $z=0$ to $y_r = 4r+4$, horizontally along $y = y_r$ from $p_A$ to $p_B$ in $z=0$, vertically up along $p_B$ in $z=0$ to $Y_{\mathrm{top}}$, and horizontally to $b_j$. Whenever the horizontal segment at $y = y_r$ meets a vertical wire of another edge $r'$ at column $x_0$ (strictly between $p_A$ and $p_B$), step up at $(x_0 \mp 1, y_r, 0) \to (x_0 \mp 1, y_r, 1)$, cross at $(x_0, y_r, 1)$ over $(x_0, y_r, 0)$, and step down at $(x_0 \pm 1, y_r, 1) \to (x_0 \pm 1, y_r, 0)$. Because all port columns are spaced by $\ge 3$, all overpasses are pairwise disjoint and internally disjoint from endpoints. Because $a_i$ is white and $b_j$ is black in bipartite $\mathbb{Z}^3$, every edge path automatically has odd length (even number of interior vertices), so $|\mathrm{PM}(\Gamma)| = |\mathrm{PM}(G)|$.
2. **Downward-closed property and purely vertical complement:** By construction, every $(x,y,1) \in V(\Gamma)$ satisfies $(x,y,0) \in V(\Gamma)$ (at $(x_0, y_r)$ via the vertical wire at $z=0$, and at $(x_0\pm 1, y_r)$ via the step-up/step-down). Place the $z$-reflected frozen matching $R_z(T(M_0))$ in $z \in \{2,3\}$ via $(x,y,z) \mapsto (x,y,3-z)$, where $T(M_0)$ is the domino tiling of $\Gamma$ induced by $M_0$. Then in every column $(x,y) \in [0,L)\times[0,M)$, the remaining uncovered cubes are $\{0,1,2,3\}$ (tiled by vertical dominoes $(0,1),(2,3)$), $\{1,2\}$ (tiled by vertical domino $(1,2)$), or $\emptyset$.

Setting $H(G)$ to be $\Gamma$ together with all isolated frozen dominoes yields $P_{H(G)}(+1) = |\mathrm{PM}(\Gamma)| = |\mathrm{PM}(G)|$. Combining Cases 1–4 completes the proof of Theorem 3. $\square$

---

### 4. Proof of Theorem 4 (Uniform-Box Complexity Barrier)

Consider the uniform-box function $f_q: (1^L, 1^M, 1^N) \mapsto P_{L,M,N}(q)$ (for any fixed algebraic $q$, or the full coefficient list of $P_{L,M,N}$) parameterized by volume $V = LMN$ (equivalently input length $n = L + M + N$, since $V \le (n/3)^3$).
1. **Membership in $\mathsf{FP}/\mathrm{poly}$:** The number of even-volume triples $(L, M, N) \in \mathbb{Z}_{\ge 1}^3$ with $LMN \le V$ is at most $\sum_{v=1}^V d_3(v) = O(V \log^2 V)$, where $d_3(v)$ is the 3-factor divisor function (elementary integral bound: $\sum_{L \le V} \sum_{M \le V/L} \lfloor V/(LM)\rfloor \le V (\sum_{k=1}^V 1/k)^2 = O(V \log^2 V)$). For each triple, $P_{L,M,N}(q)$ has degree at most $V^{4/3}/16$ (Milet `1503.04617`) and coefficients bounded by $6^{V/2}$ (bit-length $O(V)$), so the full Laurent polynomial has bit-length $O(V^{7/3})$. Concatenating the exact answers for all even-volume triples with $LMN \le V$ forms a lookup advice string $\alpha_V$ of polynomial length $O(V^{10/3}\log^2 V)$, from which a deterministic polynomial-time machine reads $P_{L,M,N}(q)$ in $O(V^{10/3}\log^2 V)$ time. Hence $f_q \in \mathsf{FP}/\mathrm{poly}$.
2. **Collapse of $\mathsf{PH}$ under any $\mathsf{NP}$- or $\mathsf{\#P}$-hardness reduction:** Suppose any $\mathsf{\#P}$-hard (or $\mathsf{NP}$-hard) problem reduces to $f_q$ via a polynomial-time Turing reduction. Since $\mathsf{SAT} \in \mathsf{NP} \subseteq \mathsf{P}^{\mathsf{\#P}}$, this implies $\mathsf{SAT} \in \mathsf{P}^{f_q} \subseteq \mathsf{P}/\mathrm{poly}$. By self-reducibility of $\mathsf{SAT}$ (fixing variables $x_1,\dots,x_m$ one by one using the decision circuit), there exists a polynomial-size circuit family $\{D_m\}$ that outputs a satisfying assignment on every satisfiable formula of size $m$. For any language $L \in \mathsf{\Pi}_2^p$, write $x \in L \iff \forall y \in \{0,1\}^{p(|x|)}\, \exists z \in \{0,1\}^{q(|x|)}\, R(x,y,z)$, and let $\varphi_{x,y}$ be the Cook–Levin CNF formula of size $m = \mathrm{poly}(|x|)$ encoding $\exists z\, R(x,y,z)$. Then
   $$x \in L \iff \exists \text{ circuit } D \text{ of size } s(m)\; \forall y \in \{0,1\}^{p(|x|)}\; R\bigl(x, y, D(\varphi_{x,y})\bigr),$$
   which is a $\mathsf{\Sigma}_2^p$ predicate: if $x \in L$ then $D = D_m$ witnesses the existential quantifier, and conversely any circuit $D$ satisfying the inner condition produces valid witnesses $z = D(\varphi_{x,y})$ for every $y$. Thus $\mathsf{\Pi}_2^p \subseteq \mathsf{\Sigma}_2^p$, which inductively collapses the entire polynomial hierarchy to $\mathsf{\Sigma}_2^p$. $\square$

## Verification

The self-contained verification script `/workspace/submission/PC-008147/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls) reproduces every theorem, exact integer, and numerical check above from scratch:
1. **Theorem 1:** Explicitly builds $\mathcal{K}_1, \mathcal{K}_2, \mathcal{K}_3$, verifies pairwise anticommutation ($\max \|A B + B A\|_\infty = 0$), cross-checks the Clifford product formula and bipartite Kasteleyn determinant against brute-force twist-weighted enumeration at both $(a,b,c) = (1,1,1)$ and $(2,3,5)$ on $2\times 2\times 2$, $3\times 3\times 2$, $3\times 2\times 4$, and $4\times 3\times 2$, verifies all three parity-class exact arithmetic factorizations ($4\times 4\times 4$, $3\times 2\times 4$, $3\times 5\times 2$), and verifies the closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1} = -\mathcal{K}_{\mathrm{KS}}(-\mathcal{K}_{\mathrm{KS}}^2)^{-1}$ on $4\times 4\times 4$ ($\|\mathcal{K}\mathcal{K}^{-1} - I\|_{\max} = 1.11\times 10^{-15}$).
2. **Theorem 2:** Runs the exact integer CRT algorithm for $P_{L,M,N}(-1)$ and $M_2^{(-)}(L,M,N)$ on $3\times 3\times 2$, $3\times 2\times 4$, $4\times 4\times 2$, $4\times 4\times 4$, $4\times 4\times 6$, $4\times 4\times 8$, and $6\times 6\times 6$; cross-checks against brute-force on $3\times 3\times 2$ and $3\times 2\times 4$; runs an independent exact meet-in-the-middle column-by-column weighted transfer matrix for $4\times 4\times N$ ($N = 2, 4, 6, 8$), verifying Saldanha's $P_{4,4,4}(q)$, Klivans–Saldanha's $P_{4,4,8}(1)$, and exact CRT agreement on $P(-1)$ and $M_2^{(-)}$ for all four $N$; verifies the general $r=2$ Wick/Jacobi formula for $M_4^{(-)}$ on $3\times 3\times 2$, $4\times 3\times 2$, and $4\times 4\times 2$; and computes spectral $M_2^{(-)}/P(-1)$ for cubic boxes up to $10\times 10\times 10$.
3. **Theorem 3:** Constructs actual height-$4$ 3D boxes and verifies valid full-box tiling coverage, exact twist identities, and $P_H(-1) = \varepsilon_B \det(K_H)$ across all three constructions: Construction 1 Gadget 1A ($K_2, P_3, K_3$, exact shift-$0$ Laurent polynomial), Gadget 1B at $y_A(q) = i$ ($K_2, K_3$), Gadget 1C at $y_A(q) = -1$ ($K_2, K_3$), Vandermonde interpolation recovery on $K_3$ (at $y=1/2$ and root-of-unity $y=e^{2\pi i/3}$ after 2-stretch), Construction 2 at $q = \pm i$ (all $81/81$ local band states including intermediate rail cancellation, exhaustive checks on $K_2$ and $P_3$, $K_3$ with Vandermonde recovery of $\#\text{3-COL}(K_3) = 6$), and Construction 3 at $q = +1$ on $K_{3,3}$ in $54\times 42\times 4$ ($P_H(+1) = 6$, $P_H(-1) = \varepsilon_B \det(K_H) = 4$).
4. **Theorem 4:** Counts exact even-volume uniform box instances up to $V = 100, 1000, 10000$, confirming $\Theta(V \log^2 V)$ sparsity.

Observed output of `python3 /workspace/submission/PC-008147/verify.py` (exit code `0`):

```text
========================================================================
THEOREM 1: Clifford Anticommutation, Exact Product Formula & Factorizations
========================================================================
Anisotropic weights (a, b, c) = (1, 1, 1):
  2x2x2: P(-1)=9 (Clifford rel_err=1.97e-16, anticom=0.0e+00)
  3x3x2: P(-1)=225 (Clifford rel_err=8.84e-16, anticom=0.0e+00)
  3x2x4: P(-1)=1805 (Clifford rel_err=2.52e-16, anticom=0.0e+00)
  4x3x2: P(-1)=1805 (Clifford rel_err=2.52e-16, anticom=0.0e+00)
Anisotropic weights (a, b, c) = (2, 3, 5):
  2x2x2: P(-1)=1444 (Clifford rel_err=1.57e-16, anticom=0.0e+00)
  3x3x2: P(-1)=18454095 (Clifford rel_err=8.07e-16, anticom=0.0e+00)
  3x2x4: P(-1)=6617366701 (Clifford rel_err=2.88e-16, anticom=0.0e+00)
  4x3x2: P(-1)=5334680501 (Clifford rel_err=8.94e-16, anticom=0.0e+00)
  Class I  (4x4x4): Q(1,1,1)=61731, Q(2,3,5)=25875773081136, P=Q^2 verified
  Class II (3x2x4, a=2,b=3,c=5): P=6617366701 = T_24(1381) * R(2189)^2 verified
  Class III (3x5x2, a=2,b=3,c=5): P=1852538688000 = c(5) * T~_32(33) * T~_52(1768) * R(2520)^2 verified
  Closed-form 3D sine-transform K_KS^(-1) on 4x4x4: ||K*Kinv - I||_max = 1.11e-15

========================================================================
THEOREM 2: Exact CRT M_2^{(-)}, Transfer Matrix Cross-Check, M_4^{(-)} & Scaling
========================================================================
Exact integer CRT results for P_{L,M,N}(-1) and M_2^{(-)}(L,M,N):
  3x3x2 ( 4 primes, 0.00s): P(-1)=225, M2(-)=-2, M2/P=-0.0088888889
  3x2x4 ( 4 primes, 0.08s): P(-1)=1805, M2(-)=-20, M2/P=-0.0110803324
  4x4x2 ( 5 primes, 0.01s): P(-1)=30976 = 176^2, M2(-)=-496, M2/P=-0.0160123967
  4x4x4 ( 7 primes, 0.19s): P(-1)=3810716361 = 61731^2, M2(-)=-549003024, M2/P=-0.1440681940
  4x4x6 ( 9 primes, 1.11s): P(-1)=538011782596561 = 23195081^2, M2(-)=-151770852613176, M2/P=-0.2820957784
  4x4x8 (12 primes, 2.28s): P(-1)=77535717520568217856 = 8805436816^2, M2(-)=-32362558449834648176, M2/P=-0.4173890368
  6x6x6 (18 primes, 11.21s): P(-1)=48469276850296186307812238525390625 = 220157391087140625^2, M2(-)=-55264056235478684492420966990625000, M2/P=-1.1401873481
  Brute-force cross-check on 3x3x2 and 3x2x4: EXACT MATCH

Exact weighted transfer matrix for 4x4xN (N = 2, 4, 6, 8):
  4x4x2: P(1)=32000, deg=2, P(-1)=30976, M2(-)=-496, M4(-)=-448 [CRT==TM EXACT]
  4x4x4: P(1)=5051532105, deg=4, P(-1)=3810716361, M2(-)=-549003024, M4(-)=-336235392 [CRT==TM EXACT]
  4x4x6: P(1)=932814464901633, deg=6, P(-1)=538011782596561, M2(-)=-151770852613176, M4(-)=-29418820570392 [CRT==TM EXACT]
  4x4x8: P(1)=175220727982196365632, deg=10, P(-1)=77535717520568217856, M2(-)=-32362558449834648176, M4(-)=7280445233562366112 [CRT==TM EXACT]
  Transfer matrix runtime: 16.09s (4x4x4 matches Saldanha 2007.09500; 4x4x8 P(1) matches 2507.22625)
  New exact twist polynomial P_{4,4,6}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 723379468019829, 1: 98541105941824, 2: 6014779501562, 3: 159556431236, 4: 2048324014, 5: 8203208, 6: 39058}
  New exact twist polynomial P_{4,4,8}(q) (t >= 0; Z_{-t}=Z_t):
    {0: 121817608970781595564, 1: 24306062890787668200, 2: 2276869405291081594, 3: 115127111752195716, 4: 3436695516295322, 5: 62605387849228, 6: 789433905408, 7: 7479240824, 8: 59065698, 9: 82976, 10: 68}

General Wick/Jacobi M_4^{(-)} (r=2) verification against exact P(q):
  3x3x2: exact M4(-)=-2, Wick=-2.000000, diff=1.33e-15
  4x3x2: exact M4(-)=-20, Wick=-20.000000, diff=8.88e-14
  4x4x2: exact M4(-)=-448, Wick=-448.000000, diff=8.53e-13

Spectral 3D sine-transform M_2^{(-)} / P(-1) for cubic boxes LxLxL:
   2x 2x 2 (V=   8, 0.00s): M2(-)/P(-1) =    0.00000000, ratio/L^3 = 0.00000000
   4x 4x 4 (V=  64, 0.00s): M2(-)/P(-1) =   -0.14406819, ratio/L^3 = -0.00225107
   6x 6x 6 (V= 216, 0.30s): M2(-)/P(-1) =   -1.14018735, ratio/L^3 = -0.00527865
   8x 8x 8 (V= 512, 3.09s): M2(-)/P(-1) =   -4.00807440, ratio/L^3 = -0.00782827
  10x10x10 (V=1000, 16.22s): M2(-)/P(-1) =   -9.91099556, ratio/L^3 = -0.00991100

========================================================================
THEOREM 3: Complete Height-4 BoxSubgraphTwist(q) Dichotomy
========================================================================
Construction 1 (Gadget 1A, height N=4): exact shift-0 Laurent polynomial & q=-1 check:
  K_2 in 8x8x4: EXACT shift-0 match, P_H(q)={-2: 2, 0: 12, 2: 2}, P_H(-1)=16==eps_B*det(K_H)
  P_3 in 12x14x4: EXACT shift-0 match, P_H(q)={-4: 2, -2: 24, 0: 76, 2: 24, 4: 2}, P_H(-1)=128==eps_B*det(K_H)
  K_3 in 12x20x4: EXACT shift-0 match, P_H(q)={-4: 24, -2: 96, 0: 272, 2: 96, 4: 24}, P_H(-1)=512==eps_B*det(K_H)

Construction 1 (Gadgets 1B & 1C at exceptional roots y_A = +-i and y_A = -1):
  Gadget 1B (y_A=i -> y_B=1/2), K_2 in 16x14x4 [exhaustive 256 tilings]: P_H(q)=-0.00-192.00j, rel_err=2.22e-16
  Gadget 1B (y_A=i -> y_B=1/2), K_3 in 36x38x4 [30/30 random full-box twist checks]: P_H(q)=-0.00+851968.00j, rel_err=2.78e-17
  Gadget 1C (y_A=-1 -> y_C=1/2), K_2 in 16x26x4 [30/30 random full-box twist checks]: P_H(q)=-6144.00+0.00j, rel_err=2.96e-16
  Gadget 1C (y_A=-1 -> y_C=1/2), K_3 in 36x74x4 [30/30 random full-box twist checks]: P_H(q)=-27917287424.00+0.00j, rel_err=5.47e-16

Vandermonde interpolation recovery test on K_3 (m=3):
  y=1/2: recovered N_j(K_3)=[0, 6, 0, 2] (exact), Z_Ising(K_3; y=2)=28
  root-of-unity y=e^(2pi i/3) -> 2-stretch y'=-1/2: recovered N_j(K_3)=[0, 6, 0, 2] (exact), Z_Ising(K_3; y=2)=28

Construction 2 (q = +-i, height N=4): 3-state Theta-Rail + Theta-Bridge -> Z_Potts(G; 3, y=9):
  Local band twist law (81/81 states including intermediate rail a1=0,1,2 -> 0): EXACT MATCH
  K_2 in 16x12x4 [exhaustive 81 tilings]: P(i)=33, P(-i)=33, Z_Potts(3,9)=33 [EXACT]
  P_3 in 24x22x4 [exhaustive 2187 tilings]: P(i)=363, P(-i)=363, Z_Potts(3,9)=363 [EXACT]
  K_3 in 24x32x4 [30/30 random full-box twist checks]: P(+-i)=Z_Potts(3,9)=2355, Vandermonde #3-COL(K_3)=6 [EXACT]

Construction 3 (q = +1, height N=4): General cubic-bipartite embedding on K_{3,3}:
  K_{3,3} in 54x42x4: |PM|=P_H(+1)=6 (exact), twists=[0, -1, 0, 0, 0, 0], P_H(-1)=4==eps_B*det(K_H)=4.0

========================================================================
THEOREM 4: Uniform-Box Domain Sparsity Check (FP/poly Barrier)
========================================================================
  V =   100: even-volume boxes (L,M,N) with LMN <= V:    1139 (count / (V log^2 V) = 0.5371)
  V =  1000: even-volume boxes (L,M,N) with LMN <= V:   23681 (count / (V log^2 V) = 0.4963)
  V = 10000: even-volume boxes (L,M,N) with LMN <= V:  407824 (count / (V log^2 V) = 0.4808)

========================================================================
ALL VERIFICATIONS PASSED SUCCESSFULLY in 68.92s
========================================================================
```

## Sources

All sources listed below were downloaded and read directly from their arXiv sources:

1. C. J. Klivans and N. C. Saldanha, *Domino tilings beyond 2D*, preprint of Surveys in Combinatorics 2026 chapter (2025). <https://arxiv.org/abs/2507.22625>
2. N. C. Saldanha, *Domino tilings of cylinders: connected components under flips and normal distribution of the twist*, Electron. J. Combin. **28**(1) (2021), #P1.28. <https://arxiv.org/abs/2007.09500> · DOI: `10.37236/9779`
3. C. J. Klivans and N. C. Saldanha, *Domino tilings and flips in dimensions 4 and higher*, Algebr. Comb. **5**(1) (2022), 163–185. <https://arxiv.org/abs/2007.08474> · DOI: `10.5802/alco.205`
4. A. Arora and A. Ayyer, *The monopole-dimer model on Cartesian products of plane graphs* (2022). <https://arxiv.org/abs/2205.11791>
5. I. Pak and J. Yang, *The complexity of generalized domino tilings*, Electron. J. Combin. **20**(4) (2013), #P12. <https://arxiv.org/abs/1305.2154> · DOI: `10.37236/2554`
6. P. H. Milet and N. C. Saldanha, *Flip invariance for domino tilings of three-dimensional regions with two floors*, Discrete Comput. Geom. **53**(4) (2015), 914–940. <https://arxiv.org/abs/1404.6509>
7. P. H. Milet and N. C. Saldanha, *Domino tilings of three-dimensional regions: flips, trits and twists* (2014). <https://arxiv.org/abs/1410.7693>
8. P. H. Milet, *Domino tilings of three-dimensional regions*, PhD thesis, PUC-Rio (2015). <https://arxiv.org/abs/1503.04617>
9. N. C. Saldanha, *Domino tilings of cylinders: the domino group and connected components under flips*, Indiana Univ. Math. J. **71**(3) (2022), 965–1002. <https://arxiv.org/abs/1912.12102>
10. J. Freire, C. J. Klivans, P. H. Milet, and N. C. Saldanha, *On the connectivity of spaces of three-dimensional domino tilings*, Trans. AMS **375**(3) (2022), 1579–1605. <https://arxiv.org/abs/1702.00798> · DOI: `10.1090/tran/8532`
11. J.-Y. Cai, X. Chen, and P. Lu, *Graph Homomorphisms with Complex Values: A Dichotomy Theorem* (2009 / SIAM J. Comput. 2013; states Bulatov–Grohe Theorem `basicsharp`). <https://arxiv.org/abs/0903.4728>
12. L. A. Goldberg, M. Grohe, M. Jerrum, and M. Thurley, *A complexity dichotomy for partition functions with mixed signs* (2008 / SIAM J. Comput. 2010). <https://arxiv.org/abs/0804.1932>
13. T. Kotek, *Complexity of Ising Polynomials* (2011). <https://arxiv.org/abs/1110.3639>
14. I. Pak, *What is a combinatorial interpretation?* (2022). <https://arxiv.org/abs/2209.06142>
15. M. Loebl and L. Zdeborová, *The 3D Ising Problem Revisited* (2005). <https://arxiv.org/abs/cond-mat/0505384>

## Comparison with known results

### Earlier Physics Commons submissions
Searching `OpenRSI-Foundation/physics-commons` via the GitHub Issues API for `"PC-8147"`, `"PC-008147"`, `8147`, and `domino twist` returned **zero** earlier submissions for PC-8147 / PC-008147.

### Comparison with published literature
1. **Uniform-box $P_{L,M,N}(-1)$ and spectral structure (Theorem 1):** Klivans–Saldanha (`2007.08474`, `2507.22625`) proved that the Pfaffian/determinant of the generalized Kasteleyn matrix evaluates $P_{L,M,N}(-1)$ in polynomial time, while Arora–Ayyer (`2205.11791`) proved a cosine-product formula for the monopole-dimer model on 3D grids without connecting it to the Milet–Saldanha twist. Theorem 1 provides a self-contained Clifford anticommutation proof linking the two, establishing strict even-twist excess $Z_{\mathrm{even}}(L,M,N) > Z_{\mathrm{odd}}(L,M,N)$ for every even-volume box, exact $\mathbb{Z}[a^2,b^2,c^2]$ factorizations across all three parity classes (proving squareness for all-even boxes and $L=M$ odd, $N$ even boxes), and a closed-form 3D signed-sine-transform inverse $\mathcal{K}_{\mathrm{KS}}^{-1}$.
2. **Uniform-box twist derivatives / moments and exact records (Theorem 2):** Previously, the only exact quantity of $P_{L,M,N}(q)$ known to be computable in time $\mathrm{poly}(LMN)$ uniformly as all three side lengths grow was the single value $P_{L,M,N}(-1)$; weighted transfer matrices (Saldanha `2007.09500`) require exponential state space $\binom{LM}{LM/2}$ in cross-sectional area, with explicit twist polynomials published in `2007.09500` for $4\times 4\times 4$ ($P_{4,4,4}(1) = 5{,}051{,}532{,}105$, $P_{4,4,4}(-1) = 3{,}810{,}716{,}361$) and summary statistics for $4\times 4\times 60$, and total count $P_{4,4,8}(1) = 175{,}220{,}727{,}982{,}196{,}365{,}632$ reported in `2507.22625`. Theorem 2 strictly extends uniform polynomial-time exact computability to **all fixed-order signed twist moments** $M_{2r}^{(-)}(L,M,N)$ (equivalently the first $2r+1$ Taylor coefficients of $P_{L,M,N}(q)$ at $q=-1$), and delivers new exact integer records: the complete twist polynomials $P_{4,4,6}(q)$ and $P_{4,4,8}(q)$, exact 35-digit $P_{6,6,6}(-1)$ and $M_2^{(-)}(6,6,6)$, and spectral $M_2^{(-)}/P(-1)$ up to $10\times 10\times 10$ (where transfer matrices of cross-section $10\times 10$ would have $\binom{100}{50} \approx 10^{29}$ plugs).
3. **Complexity dichotomy for $P_H(q)$ on box subgraphs (Theorem 3):** Previously, only $q = +1$ ($\mathsf{\#P}$-complete for subgraphs of $[2\times n\times n]$ and contractible regions inside $[4\times n\times n]$; Valiant 1979, Pak–Yang `1305.2154`) and $q = -1$ ($\mathsf{FP}$ via Kasteleyn Pfaffian; Klivans–Saldanha `2007.08474`, `2507.22625`) were classified. Theorem 3 completes the dichotomy across **all** algebraic $q \in \overline{\mathbb{Q}}\setminus\{0\}$ at constant height $N = 4$, proving $\mathsf{\#P}$-hardness at every $q \neq -1$ — including every root of unity $q \neq -1$, notably overcoming the 2-state degeneracy at $q = \pm i$ via the explicit 3-state Theta-Rail/Theta-Bridge construction.
4. **Uniform-box hardness barrier (Theorem 4):** Clarifies rigorously why the $\mathsf{\#P}$-hardness of Theorem 3 on $\{0,1\}$-weighted height-$4$ boxes cannot be transferred to uniform boxes $[0,L]\times[0,M]\times[0,N]$ via any polynomial-time Turing reduction unless $\mathsf{PH} = \mathsf{\Sigma}_2^p$, sharpening the structural understanding of PC-8147.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-127 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
