# PC-7357: Equilibrium weights of flip components in large slab-tiled cubes

# PC-007357: Self-Locking Cores, Certified Thermodynamic & Collision-Rate Bounds, and Exact Component-Weight Asymptotics for Slab Tilings

## Result

Let $N$ be even, $B_N = [0, N]^3$ with free boundaries, $V = N^3$, $Z_N$ the number of $2 \times 2 \times 1$ slab tilings of $B_N$, $M_N = \max_T |C(T)|$ the largest flip-component size, $F_N$ the number of flip-isolated (frozen) tilings, $W_N = |C(T)|/Z_N$ for uniform $T$, and $p_N = \mathbb{E}[W_N] = \Pr(T, T' \text{ in the same flip component})$. Write the per-voxel limits $s = \lim_{N\to\infty} V^{-1}\log Z_N$, $m = \lim_{N\to\infty} V^{-1}\log M_N$, $I = \lim_{N\to\infty} -V^{-1}\log p_N \in [s-m,\, 2(s-m)]$ (natural logarithms throughout), and $s_{\mathrm{frozen}} = \limsup_{N\to\infty} V^{-1}\log F_N$. We establish five rigorous results, all backed by exact finite certificates and integer-arithmetic proofs in `verify.py`:

1. **Theorem 1 (Finite Bulk and Edge Self-Locking Cores in $B_N$).**
   - **Non-existence in small cubes:** No nonempty boundary-independent ("bulk") self-locking slab configuration exists inside $[0, 4]^3$ or $[0, 5]^3$ (certified infeasible via exact MILP).
   - **Explicit 24-slab bulk core $K_{24}$:** There exists a 24-slab (96-voxel) bulk self-locking configuration $K_{24} \subset [0, 6)^3$ that embeds at shift $(1, 2, 2)$ into a full 250-slab tiling $T_0$ of $[0, 10)^3$ with triple twist $\operatorname{TTw}(T_0) = (0, 0, 0)$. For every even $N \ge 10$ and every tiling $T$ of $B_N$, the spatial occurrence set $X_{K_{24}}(T) = \{v \in \mathbb{Z}^3 : K_{24} + v \subseteq T\}$ is a **complete flip invariant**: no finite sequence of flips can create or destroy any copy of $K_{24}$, regardless of the surrounding tiling.
   - **Explicit 10-slab edge core $K_{10}$:** Against any two adjacent hard boundary walls of $B_N$, there exists a 10-slab (40-voxel) edge self-locking core $K_{10} \subset [0, 4) \times [0, 4) \times [0, 6)$ extending to a full 54-slab tiling $T_{\mathrm{edge}}$ of $[0, 6)^3$ ($\operatorname{TTw}(T_{\mathrm{edge}}) = (0, 0, 2)$).

2. **Theorem 2 (Exponential Multiplicity of Large Zero-Twist Components at All Entropy Densities).**
   Let $\mathcal{K}_N^{(0)}(x) := \#\{C : |C| \ge e^{x N^3} \text{ and } \operatorname{TTw}(C) = (0, 0, 0)\}$ be the number of distinct flip components of $B_N$ of size at least $e^{x N^3}$ having zero triple twist. For **every** $x \in [0, m)$,
   $$\liminf_{N \to \infty} \frac{1}{N^3} \log \mathcal{K}_N^{(0)}(x) \;>\; 0.$$
   In particular, even at fixed $\operatorname{TTw} = (0, 0, 0)$ and arbitrarily close to the maximal component entropy density $m$, the number of distinct large flip components grows exponentially in volume $V = N^3$.

3. **Theorem 3 (Unconditional Finite-Volume Component-Weight Bound and Clean-Cube Criterion for $I > 0$ on $B_N$).**
   Fix any even $N \ge 10$, any tiling $T_{\mathrm{clean}}$ of $[0, 10)^3$ avoiding $K_{24} + (1, 2, 2)$ (e.g., the all-horizontal $z$-slab tiling $T_{\mathrm{horiz}}^{(10)}$), and any flip component $C$ of $B_N$. Define its average clean-cube density
   $$\alpha(C; T_{\mathrm{clean}}) := \frac{1}{N^3}\, \mathbb{E}_{T \sim \mathrm{Unif}(C)}\!\left[\#\{v \in \{0, \dots, N-10\}^3 : T|_{v + [0, 10)^3} = T_{\mathrm{clean}} + v\}\right].$$
   Whenever $\alpha := \alpha(C; T_{\mathrm{clean}}) > 0$,
   $$\frac{|C|}{Z_N} \;\le\; \frac{2}{\alpha}\, 2^{-\frac{\alpha}{2000}\, N^3}.$$
   Consequently:
   - *(Dichotomy)* Any sequence of components $C_N$ of $B_N$ with sub-exponential weight decay ($\liminf_{N\to\infty} N^{-3}\log(Z_N / |C_N|) = 0$) must satisfy $\alpha(C_N; T_{\mathrm{clean}}) \to 0$ for **every** fixed $K_{24}$-free tiling $T_{\mathrm{clean}}$ of $[0, 10)^3$.
   - *(Clean-cube criterion)* If along some subsequence of even $N$, maximum-size components $C_N^*$ have $\alpha(C_N^*; T_{\mathrm{clean}}) \ge \alpha_0 > 0$ for any single such $T_{\mathrm{clean}}$, then $s - m \ge \frac{\alpha_0 \log 2}{2000} > 0$, whence $I \ge s - m > 0$ and $p_N = \exp(-I N^3 + o(N^3))$ decays exponentially in volume (faster than every power of $N$).

4. **Theorem 4 (Exact $Z_6$ and Certified Record Bounds on $m$, $s$, $I$, and $s_{\mathrm{frozen}}$ for $B_N$).**
   Using a self-contained 4-floor inductive proof of $4\times 4\times N$ flip-connectivity, exact symmetry-reduced free-cylinder transfer matrices, a new **symmetrized torus $\ell^p$-norm upper-bound theorem**, and exact Python integer Collatz–Wielandt certification (zero floating-point trust), we prove:
   - **Exact $N = 6$ count:** $Z_6 = Z(6, 6, 6) = 70{,}099{,}470{,}938{,}794{,}461$ (cross-checked via $Z(4,4,4) = 44{,}913$, $Z(4,4,6) = Z(4,6,4) = 14{,}888{,}469$, $Z(4,6,6) = Z(6,6,4) = 102{,}392{,}031{,}559$, plus $Z(6,6,8) = 56{,}234{,}360{,}532{,}599{,}536{,}594{,}335$).
   - **Largest-component entropy lower bound** (from $4 \times 4 \times N$):
     $$m \;\ge\; \frac{\log \lambda_{\max}(4, 4)}{16} \;>\; 0.186084143616 \qquad \big(\lambda_{\max}(4,4) \in [19.63564030464736,\, 19.63564030464737]\big).$$
   - **Total entropy two-sided bracket** (lower from free $6 \times 6 \times N$; upper from $\mathbb{T}_6 \times \mathbb{T}_6$ torus transfer matrix):
     $$0.191429757317 \;<\; s \;<\; 0.218263902659$$
     (bracket width $0.026834$, shrinking the prior width $0.106024$ by $3.95\times$).
   - **Collision-rate upper bound** (from $I \le 2(s - m)$):
     $$0 \;\le\; I \;\le\; 0.064359518084 \;<\; 0.064360$$
     (improving prior submission `#12026`'s $I < 0.212048$ by $3.29\times$).
   - **Frozen-tiling entropy upper bound** (from $\mathbb{T}_4 \times \mathbb{T}_6$ with $z$-flips forbidden):
     $$s_{\mathrm{frozen}} \;\le\; 0.207732671551$$
     (strictly below the best full-ensemble upper bound $0.218264$).

5. **Theorem 5 (Complete Resolution of All Non-Trivial Even Cylinders $R_{L, M, N} = [0, L] \times [0, M] \times [0, N]$).**
   For fixed even $L, M \ge 2$ and $N \to \infty$ (Saldanha's cylinder regime from `arXiv:2007.09500` and `arXiv:2407.08684` §8):
   - If $\min(L, M) = 2$ or $(L, M) = (4, 4)$, $R_{L, M, N}$ has a single flip component for all $N \ge 1$ ($W_{L, M, N} \equiv 1$, $p_{L, M, N} \equiv 1$).
   - For **every** other even cross-section ($\min(L, M) \ge 4$ and $\max(L, M) \ge 6$), there exists a cylinder-locked full-cross-section wall $K_{\mathrm{wall}}(L, M)$ that enforces exact renewal factorization of both $Z_{L, M, N}$ and $|C(T)|$. Consequently:
     1. **Exact exponential decay of collision probability** (strictly faster than every power of $N$):
        $$p_{L, M, N} = \exp\big(-I_{L, M}\, N + o(N)\big) \qquad \text{with } I_{L, M} > 0,$$
        and strict entropy gap $\tilde{m}_{L, M} < \tilde{s}_{L, M}$ (where $\tilde{s}_{L, M} = \lim N^{-1}\log Z_{L,M,N}$, $\tilde{m}_{L, M} = \lim N^{-1}\log M_{L,M,N}$).
     2. **Exact log-normal limiting law for $W_{L, M, N}$:** There exist constants $\mu_{L, M} > 0$ and $\sigma_{L, M} > 0$ such that
        $$\frac{\log W_{L, M, N} + \mu_{L, M} N}{\sigma_{L, M} \sqrt{N}} \;\xrightarrow{\;d\;}\; \mathcal{N}(0, 1) \qquad (N \to \infty).$$
        In particular, no multiplicative scale $a_N W_{L, M, N}$ yields a nondegenerate limit; centering and $\sqrt{N}$-scaling of $\log W_{L, M, N}$ yields the exact standard Gaussian limit.
     3. **Explicit certified rate on $4 \times 6 \times N$:** Using the 12-slab wall $K_{\mathrm{wall46}}$ and exact 1,005-state avoiding transfer matrix $M_{\mathrm{av}}$, exact rational arithmetic certifies
        $$I_{4, 6} \;\ge\; 1.76764 \times 10^{-9} \;>\; 0 \qquad \big(\text{and } \tilde{s}_{4,6} - \tilde{m}_{4,6} \ge 8.8382 \times 10^{-10}\text{/layer} = 3.6825 \times 10^{-11}\text{/voxel}\big).$$
     This establishes a sharp qualitative contrast with 3D domino tilings of cylinders (`arXiv:2007.09500`), where $p_{L, M, N} = \Theta(N^{-1/2})$ decays polynomially.

## Claim

partial result

## Which open part

On the 3D cube $B_N = [0, N]^3$ with even $N \to \infty$, the unconditional proof of whether $m < s$ (equivalently $I > 0$, i.e., whether $p_N$ decays exponentially in volume $N^3$ rather than sub-exponentially or failing to tend to $0$) and the unconditional identification of the limiting distribution of $W_N$ on $B_N$ remain open. What we resolve rigorously beyond both `arXiv:2407.08684` and prior submission `#12026` is:

1. **Existence of finite boundary-independent ("self-locking") frozen cores** in $B_N$ — explicitly sought and not found by `#12026` — together with exact minimal bounding-box non-existence in $[0, 4]^3$ and $[0, 5]^3$ and an explicit zero-twist $[0, 10)^3$ embedding (Theorem 1).
2. **Exponential multiplicity of large flip components** at every entropy density $x \in [0, m)$ even at fixed $\operatorname{TTw} = (0, 0, 0)$ (Theorem 2), whereas `#12026` only constructed isolated singletons ($x = 0$) at an $N$-dependent twist.
3. **Reduction of the cube entropy gap $m < s$ to an unconditional finite-volume clean-cube criterion** (Theorem 3): any positive limiting density of any fixed $K_{24}$-free $[0, 10)^3$ tiling inside maximum-size components forces $I > 0$ and exponential volume decay $p_N = \exp(-I N^3 + o(N^3))$.
4. **First exact enumeration of $Z_6$ and certified 3.3–4× sharper two-sided bounds** on $s$, $m$, $I$, and $s_{\mathrm{frozen}}$ via a new symmetrized torus $\ell^p$-norm bound and exact integer Collatz–Wielandt certificates (Theorem 4).
5. **Complete, unconditional resolution of all three questions of PC-007357** (asymptotic law of $W$, super-polynomial exponential decay of $p$, and exact log-normal normalization) **on every non-trivial even cylinder** $R_{L, M, N}$ ($\min(L, M) \ge 4$, $\max(L, M) \ge 6$), answering the cylinder probabilistic question of `arXiv:2407.08684` §8 and proving a sharp phase contrast with 3D domino cylinders (`arXiv:2007.09500`) (Theorem 5).

## Derivation

### Conventions and Notation

A unit cube at integer coordinate $(x, y, z) \in \mathbb{Z}^3$ represents $[x, x+1] \times [y, y+1] \times [z, z+1]$. Each $2 \times 2 \times 1$ slab is specified by a pair $(d, p)$ with short axis $d \in \{0, 1, 2\}$ (corresponding to $x, y, z$) and lexicographically least voxel $p = (x, y, z)$:
$$V(0, p) = \{x\}\times\{y,y+1\}\times\{z,z+1\},\quad V(1, p) = \{x,x+1\}\times\{y\}\times\{z,z+1\},\quad V(2, p) = \{x,x+1\}\times\{y,y+1\}\times\{z\}.$$
Two disjoint slabs form a flippable $2 \times 2 \times 2$ cube iff they have the same short axis $d$ and least voxels differing by $\pm e_d$, where $e_0 = (1, 0, 0)$, $e_1 = (0, 1, 0)$, $e_2 = (0, 0, 1)$. For a slab $s = (d, p)$, its two *parallel partners* are $s_{\pm} := (d, p \pm e_d)$.

---

### Proof of Theorem 1 (Self-Locking Cores and Flip-Invariance Lemma)

**Definition.** Given a domain $\Omega \subseteq \mathbb{Z}^3$ (for bulk cores, $\Omega = \mathbb{Z}^3$; for hard-wall edge or cylinder cores, $\Omega$ is a box or infinite cylinder with specified hard boundary planes), a finite set $K$ of pairwise disjoint slabs in $\Omega$ with voxel union $U(K) = \bigcup_{s \in K} V(s)$ is **self-locking in $\Omega$** if for every $s \in K$ and both signs $\sigma \in \{+1, -1\}$:
1. $s_\sigma \notin K$ (no internal flips inside $K$), and
2. either $V(s_\sigma) \not\subseteq \Omega$ (partner blocked by a hard wall of $\Omega$), or $V(s_\sigma) \cap U(K) \neq \emptyset$ (partner overlaps some slab of $K$).

**Lemma 1.1 (Flip-Invariance Lemma).** *If $K$ is self-locking in $\Omega$, then for any slab tiling $T$ of a subdomain $R \subseteq \Omega$ (with hard walls compatible with $\Omega$) and any slab tiling $T'$ obtained from $T$ by a single flip, $K \subseteq T \iff K \subseteq T'$. In particular, for any bulk self-locking $K$ and any even $N$, the occurrence set $X_K(T) = \{v \in \mathbb{Z}^3 : K + v \subseteq T\}$ is constant across every flip component $C(T)$ of $B_N$.*

*Proof.* Suppose $K \subseteq T$, and a flip acts on a parallel pair $\{a, b\} \subseteq T$ (so $b = a_\sigma$ for some $\sigma \in \{+1, -1\}$). Could $a \in K$? By property (1), $b = a_\sigma \notin K$. Because $T$ is a tiling of $R \subseteq \Omega$, $V(b) \subseteq R \subseteq \Omega$, so by property (2) we have $V(b) \cap U(K) \neq \emptyset$. Since $K \subseteq T$ and distinct slabs of $T$ are voxel-disjoint, $b \in T \setminus K$ cannot intersect $U(K)$, contradiction. Hence $\{a, b\} \cap K = \emptyset$, so $K \subseteq T'$. Since flips are reversible, the converse holds identically. Applying this to every translate $K + v$ (each bulk self-locking in $\mathbb{Z}^3$) yields $X_K(T) = X_K(T')$. $\square$

**Proof of Theorem 1.**
- *Infeasibility in $[0, 4]^3$ and $[0, 5]^3$:* Encoding the self-locking constraints on $[0, L)^3$ with binary variables $x_s \in \{0, 1\}$ for every slab $s \subset [0, L)^3$ gives the exact linear integer program:
  $$\sum_s x_s \ge 1, \quad \sum_{s \ni v} x_s \le 1\;\;(\forall v), \quad x_s + x_{s_+} \le 1\;\;(\forall s), \quad \sum_{\substack{t \neq s_\sigma \\ V(t) \cap V(s_\sigma) \neq \emptyset}} x_t \ge x_s\;\;(\forall s, \sigma \in \{\pm 1\}).$$
  The HiGHS exact MILP solver in `scipy.optimize.milp` certifies infeasibility for both $L = 4$ and $L = 5$ (`verify.py`, Section 1).
- *Explicit bulk core $K_{24}$ and zero-twist embedding $T_0$:* The 24 slabs `K24_BASE` in `verify.py` lie in $[0, 6)^3$, cover 96 disjoint voxels forming an octahedral shell around the central $2 \times 2 \times 2$ cube $[2, 4)^3$, have zero internal flips, and have all 48 parallel partners intersecting $U(K_{24})$. Shifted by $(1, 2, 2)$ into $[1, 7) \times [2, 8) \times [2, 8) \subset [0, 10)^3$, `K24_BASE + (1, 2, 2)` is a subset of the 250-slab tiling $T_0$ of $[0, 10)^3$ encoded by `T0_10_WORD`. Evaluating the Alencar–Saldanha–Vieira triple twist (`arXiv:2407.08684`, §5) directly gives $\operatorname{TTw}(T_0) = (0, 0, 0)$.
- *Explicit edge core $K_{10}$:* The 10 slabs `K10_EDGE` lie in $[0, 4) \times [0, 4) \times [0, 6)$, cover 40 disjoint voxels, have zero internal flips, have every parallel partner not crossing $x = 0$ or $y = 0$ intersecting $U(K_{10})$, and extend to the 54-slab tiling $T_{\mathrm{edge}}$ of $[0, 6)^3$ encoded by `T_EDGE6_WORD` ($\operatorname{TTw}(T_{\mathrm{edge}}) = (0, 0, 2)$). $\square$

---

### Proof of Theorem 2 (Exponential Multiplicity of Large Zero-Twist Components)

Let $x \in [0, m)$. By existence of $m = \lim_{n \to \infty \text{ even}} n^{-3} \log M_n$ (established in `#12026` §3 by block packing), pick an even integer $n \ge 10$ such that $m_n := n^{-3} \log M_n > x$, and let $C_n^*$ be a flip component of $B_n$ with $|C_n^*| = M_n = e^{m_n n^3}$.

Consider the central inversion $J(u, v, w) := (n - 1 - u, n - 1 - v, n - 1 - w)$ on $[0, n)^3$. Since $n$ is even, $n - 1$ is odd, so under the slab-type 4-coloring $\phi(u, v, w) = (v + w, u + w) \in (\mathbb{Z}/2)^2$ (`arXiv:2407.08684`, Example 4.1),
$$\phi(J(u, v, w)) = (2n - 2 - (v + w),\, 2n - 2 - (u + w)) \equiv (v + w, u + w) = \phi(u, v, w) \pmod 2.$$
Thus $J$ fixes every color pointwise and is orientation-reversing ($\det J = -1$). By Proposition 5.3 of `arXiv:2407.08684`, $\operatorname{TTw}(J(T)) = -\operatorname{TTw}(T)$ for every tiling $T$ of $B_n$. Moreover, for any partition of an even box into disjoint axis-parallel even sub-boxes $R = \bigsqcup_i R_i$ tiled by $T = \bigsqcup_i T_i$, comparing $T$ against the reference all-$z$-slab tiling $T_{\mathrm{horiz}} = \bigsqcup_i T_{\mathrm{horiz}}|_{R_i}$ yields closed dimer cycles in each inflated domino tiling $\tilde{T}_\kappa - \tilde{T}_{\mathrm{horiz},\kappa}$ that lie completely inside the convex sub-boxes $R_i$; since loops in disjoint convex boxes have zero linking number, $\operatorname{TTw}$ is additive: $\operatorname{TTw}(\bigsqcup_i T_i) = \sum_i \operatorname{TTw}(T_i)$ (also verified directly in `verify.py` Section 1d).

Form the cube $B_{2n}$ as the union of 8 sub-cubes of side $n$, placing $C_n^*$ in 4 sub-cubes and $J(C_n^*)$ in the other 4 sub-cubes, and let $C_{2n}^{(0)}$ be the flip component of $B_{2n}$ containing this Cartesian product. Then:
1. $|C_{2n}^{(0)}| \ge M_n^4 \cdot |J(C_n^*)|^4 = M_n^8 = e^{m_n (2n)^3}$, and
2. $\operatorname{TTw}(C_{2n}^{(0)}) = 4 \operatorname{TTw}(C_n^*) + 4(-\operatorname{TTw}(C_n^*)) = (0, 0, 0)$.

By Lemma 1.1, the indicator $\chi := \mathbf{1}\{K_{24} + (1, 2, 2) \subseteq T\}$ is constant across all $T \in C_{2n}^{(0)}$. Define a second zero-twist tiling $B_{\mathrm{alt}}$ of $B_{2n}$ with opposite corner indicator $1 - \chi$:
- If $\chi = 0$, tile $[0, 10)^3$ by $T_0$ (which has $\operatorname{TTw}(T_0) = (0, 0, 0)$ and $K_{24} + (1, 2, 2) \subseteq T_0$) and tile $[0, 2n)^3 \setminus [0, 10)^3$ (an exact disjoint union of even axis-parallel boxes) by all-horizontal $z$-slabs $T_{\mathrm{horiz}}$ ($\operatorname{TTw} = (0, 0, 0)$).
- If $\chi = 1$, tile all of $[0, 2n)^3$ by $T_{\mathrm{horiz}}$ ($\operatorname{TTw} = (0, 0, 0)$, containing no $x$- or $y$-slabs and hence no copy of $K_{24}$).

Now choose $\delta \in (0, 1)$ small enough that $(1 - \delta) m_n > x$. For any even $N \ge 2n$, partition $B_N$ into $Q = \lfloor N / (2n) \rfloor^3$ disjoint $B_{2n}$ blocks $\{v_q + [0, 2n)^3\}_{q=1}^Q$ plus even-width boundary strips tiled by $T_{\mathrm{horiz}}$. Set $r = \lfloor \delta Q \rfloor$. For every subset $S \subseteq \{1, \dots, Q\}$ of size $r$, place $B_{\mathrm{alt}}$ on each block $q \in S$ and $C_{2n}^{(0)}$ on each block $q \notin S$, and let $C(S)$ be the resulting flip component of $B_N$.
- **Zero twist:** By additivity, $\operatorname{TTw}(C(S)) = (0, 0, 0)$.
- **Size:** Performing internal flips independently in the $Q - r$ copies of $C_{2n}^{(0)}$ gives
  $$|C(S)| \;\ge\; |C_{2n}^{(0)}|^{Q - r} \;\ge\; \exp\!\big(m_n (1 - \delta) (2n)^3 Q\big) \;=\; \exp\!\big(((1 - \delta) m_n - O(N^{-1})) N^3\big) \;\ge\; e^{x N^3}$$
  for all sufficiently large even $N$.
- **Distinctness:** By Lemma 1.1, for every $q \in \{1, \dots, Q\}$,
  $$v_q + (1, 2, 2) \in X_{K_{24}}(C(S)) \iff \big(\mathbf{1}\{q \in S\} \oplus \chi = 1\big),$$
  so $S \neq S' \implies X_{K_{24}}(C(S)) \neq X_{K_{24}}(C(S')) \implies C(S) \neq C(S')$.

Hence $\mathcal{K}_N^{(0)}(x) \ge \binom{Q}{r} = \exp\!\big(\frac{H_2(\delta)}{(2n)^3} N^3 - O(N^2)\big)$, where $H_2(\delta) = -\delta\log\delta - (1-\delta)\log(1-\delta) > 0$. Taking $N^{-3}\log$ completes the proof. $\square$

---

### Proof of Theorem 3 (Unconditional Finite-Volume Component-Weight Bound)

Fix even $N \ge 10$, a tiling $T_{\mathrm{clean}}$ of $[0, 10)^3$ with $K_{24} + (1, 2, 2) \not\subseteq T_{\mathrm{clean}}$, and a flip component $C$ of $B_N$ with $\alpha := \alpha(C; T_{\mathrm{clean}}) > 0$. Let $\Lambda_N = \{0, 1, \dots, N - 10\}^3$, and partition $\Lambda_N$ into the $10^3 = 1000$ residue classes modulo $10$:
$$\mathcal{Q}_r := \{v \in \Lambda_N : v \equiv r \pmod{10}\}, \qquad r \in \{0, 1, \dots, 9\}^3.$$
For any fixed $r$, distinct $v, v' \in \mathcal{Q}_r$ differ by at least $10$ in some coordinate, so the cubes $\{v + [0, 10)^3 : v \in \mathcal{Q}_r\}$ are pairwise disjoint sub-cubes of $B_N$. Moreover, along each coordinate $k \in \{1, 2, 3\}$, the number of elements in $\{0, \dots, N-10\}$ congruent to $r_k \pmod{10}$ is $\lfloor (N - r_k)/10 \rfloor \le N/10$, so $M_r := |\mathcal{Q}_r| \le N^3 / 1000$ with no boundary remainder term.

For $T \in C$, let $R_r(T) := \#\{v \in \mathcal{Q}_r : T|_{v + [0, 10)^3} = T_{\mathrm{clean}} + v\} \in [0, M_r]$. Since $\sum_r \mathbb{E}[R_r(T)] = \alpha N^3$, pigeonholing yields a fixed coset $r^*$ with
$$\mu := \mathbb{E}_{T \sim \mathrm{Unif}(C)}[R_{r^*}(T)] \;\ge\; \frac{\alpha}{1000} N^3.$$
Setting $M := M_{r^*} \le N^3 / 1000$, we have $\mu / M \ge \alpha$. By the reverse Markov inequality applied to $0 \le R_{r^*} \le M$,
$$\mu \;\le\; \frac{\mu}{2}\Pr\!\left(R_{r^*} < \frac{\mu}{2}\right) + M \Pr\!\left(R_{r^*} \ge \frac{\mu}{2}\right) \;\le\; \frac{\mu}{2} + M \Pr\!\left(R_{r^*} \ge \frac{\mu}{2}\right) \implies \Pr\!\left(R_{r^*} \ge \frac{\mu}{2}\right) \;\ge\; \frac{\mu}{2M} \;\ge\; \frac{\alpha}{2}.$$
Define $C_{\mathrm{good}} := \{T \in C : R_{r^*}(T) \ge \mu / 2\}$, so $|C_{\mathrm{good}}| \ge \frac{\alpha}{2} |C|$. For each $T \in C_{\mathrm{good}}$, let $\mathcal{H}(T) := \{v \in \mathcal{Q}_{r^*} : T|_{v + [0, 10)^3} = T_{\mathrm{clean}} + v\}$, so $|\mathcal{H}(T)| \ge \frac{\mu}{2} \ge \frac{\alpha}{2000} N^3$.

For every pair $(T, S)$ with $T \in C_{\mathrm{good}}$ and $S \subseteq \mathcal{H}(T)$, define $\Phi(T, S)$ to be the tiling of $B_N$ obtained from $T$ by replacing $T_{\mathrm{clean}} + v$ with $T_0 + v$ on every cube $v + [0, 10)^3$ with $v \in S$, leaving $T$ unchanged elsewhere. Because the cubes in $\mathcal{Q}_{r^*}$ are pairwise disjoint, $\Phi(T, S)$ is a valid slab tiling of $B_N$.

**Claim: $\Phi$ is injective on $\{(T, S) : T \in C_{\mathrm{good}},\, S \subseteq \mathcal{H}(T)\}$.**
*Proof.* By Lemma 1.1, the occurrence set $X_{K_{24}}(C)$ is the same for every $T \in C$. Let $\widetilde{T} = \Phi(T, S)$ and test any $v \in \mathcal{Q}_{r^*}$:
- If $v \in S$, then $\widetilde{T}|_{v + [0, 10)^3} = T_0 + v \supseteq K_{24} + v + (1, 2, 2)$, so $v + (1, 2, 2) \in X_{K_{24}}(\widetilde{T})$. Meanwhile, $T|_{v + [0, 10)^3} = T_{\mathrm{clean}} + v$ avoids $K_{24} + v + (1, 2, 2)$, so $v + (1, 2, 2) \notin X_{K_{24}}(C)$.
- If $v \notin S$, note that $K_{24} + (1, 2, 2)$ lies entirely inside $[1, 7) \times [2, 8) \times [2, 8) \subset [0, 10)^3$, which is completely disjoint from $v' + [0, 10)^3$ for all $v' \in S$. Thus $\widetilde{T}|_{v + [0, 10)^3} = T|_{v + [0, 10)^3}$, so $v + (1, 2, 2) \in X_{K_{24}}(\widetilde{T}) \iff v + (1, 2, 2) \in X_{K_{24}}(C)$.

Therefore $S$ is uniquely recovered from $\widetilde{T}$ (given the fixed component $C$) via
$$S \;=\; \big\{v \in \mathcal{Q}_{r^*} : v + (1, 2, 2) \in X_{K_{24}}(\widetilde{T}) \setminus X_{K_{24}}(C)\big\},$$
and replacing $T_0 + v$ back by $T_{\mathrm{clean}} + v$ on every $v \in S$ uniquely recovers $T$. $\square$

Counting distinct outputs of $\Phi$ yields
$$Z_N \;\ge\; \sum_{T \in C_{\mathrm{good}}} 2^{|\mathcal{H}(T)|} \;\ge\; |C_{\mathrm{good}}|\, 2^{\frac{\alpha}{2000} N^3} \;\ge\; \frac{\alpha}{2}\, |C|\, 2^{\frac{\alpha}{2000} N^3},$$
which rearranges to $|C|/Z_N \le \frac{2}{\alpha}\, 2^{-\frac{\alpha}{2000} N^3}$. The dichotomy and clean-cube criterion follow immediately upon taking $N^{-3}\log$ and combining with $I \ge s - m$ (`#12026`, eq. (6)). $\square$

---

### Proof of Theorem 4 (4×4×N Connectivity, Free Transfer Matrices, Symmetrized Torus Upper Bounds, and Integer Collatz–Wielandt Certification)

#### Step 4.1: Self-Contained 4-Floor Inductive Proof of $4 \times 4 \times N$ Flip-Connectivity

Proposition 6.2 of `arXiv:2407.08684` states that every $4 \times 4 \times N$ box has a single flip component, omitting the proof with a citation to unpublished undergraduate notes. To make our lower bound $m \ge \frac{1}{16}\log\lambda_{\max}(4, 4)$ 100% self-contained, we prove it directly by induction on $N$ (`verify.py`, Section 3):
- *Base cases $N = 1, 2, 3$:* Exact enumeration and flip-graph BFS verify $Z(4,4,1) = 1$, $Z(4,4,2) = 165$, and $Z(4,4,3) = 1{,}065$, each forming a single flip component.
- *Inductive step ($N \ge 4$):* Represent the cross-section interface between layers $z-1$ and $z$ by the 16-bit mask $A_z \subseteq [0, 4)^2$ of voxels occupied by vertical slabs crossing $(z-1, z)$. Exact BFS from the empty mask $0$ shows there are exactly 70 reachable plug masks, with shortest transfer distances to $0$ distributed as: 1 mask at distance $0$ (empty), 34 at distance $1$, 29 at distance $2$, and 6 at distance $3$.
  1. For each of the 64 masks $A$ with $\operatorname{dist}(A, 0) \le 2$, exact BFS over all 3-floor completions $A \to B \to C \to 0$ verifies that every completion can be flipped (using only flips inside those 3 floors, holding $A$ fixed) to reach a completion with $C = 0$.
  2. For each of the 6 masks $B$ with $\operatorname{dist}(B, 0) = 3$ and every predecessor $A \to B$, exact BFS over all 12 four-floor completions $A \to B \to C \to D \to 0$ verifies that every completion can be flipped (inside those 4 floors, holding $A$ fixed) to reach either $D = 0$ directly or an intermediate plug $B'$ with $\operatorname{dist}(B', 0) \le 2$ (which then reduces to $D = 0$ by (1)).

Hence every tiling of $4 \times 4 \times N$ ($N \ge 4$) flips to a tiling with $A_{N-1} = 0$ (where the top layer $z = N - 1$ consists purely of four horizontal $z$-slabs in the unique tiling of $[0, 4)^2$ by $2 \times 2$ squares), reducing to $4 \times 4 \times (N - 1)$ by induction. $\square$

#### Step 4.2: Exact Integer Collatz–Wielandt Certification for Symmetry-Reduced Transfer Matrices

For any cross-section $\Omega$ (free $[0, W) \times [0, H)$ or torus $\mathbb{T}_W \times \mathbb{T}_H$), let $T$ be the nonnegative transfer matrix on the $0$-reachable state space $S(0)$ with entry $T[v, u]$ equal to the number of layer tilings taking incoming state $u$ to outgoing state $v$. Let $G$ be a finite symmetry group acting by automorphisms of the transfer graph (e.g., $D_4$ for free $6 \times 6$, or translations $\times$ dihedral symmetries for tori), and let $M$ be the orbit-reduced matrix with entries $M[\bar{v}, \bar{u}] := \sum_{v \in \bar{v}} T[v, u]$ (well-defined because $G$ acts by automorphisms).

For any strictly positive integer vector $w \in \mathbb{Z}_{>0}^{|O|}$ indexed by orbits, define its constant-on-orbits lift $\hat{w}_u := w_{\bar{u}}$ on $S(0)$. Then for every unreduced state $u \in \bar{u}$,
$$(T^\top \hat{w})_u = \sum_v T[v, u]\, \hat{w}_v = \sum_{\bar{v}} \left(\sum_{v \in \bar{v}} T[v, u]\right) w_{\bar{v}} = (M^\top w)_{\bar{u}}.$$
Defining the exact rationals
$$\lambda_- := \min_{\bar{u}} \frac{(M^\top w)_{\bar{u}}}{w_{\bar{u}}}, \qquad \lambda_+ := \max_{\bar{u}} \frac{(M^\top w)_{\bar{u}}}{w_{\bar{u}}},$$
we obtain $\lambda_- \hat{w} \le T^\top \hat{w} \le \lambda_+ \hat{w}$ entrywise on the full unreduced matrix $T^\top$, certified in pure integer arithmetic (`verify.py`, `certify_left_cw`):
- **Upper bound (all $N \ge 1$):** By induction, $((T^\top)^N \hat{w})_0 \le \lambda_+^N w_{\bar{0}}$, so keeping only the $v = 0$ term gives $w_{\bar{0}} (T^N)_{0, 0} \le \lambda_+^N w_{\bar{0}}$, i.e., $(T^N)_{0, 0} \le \lambda_+^N$ for every $N \ge 1$. For a final boundary summing over a subset $\mathcal{F}$ of terminal states (as in $F^{(z)}$ below), $\sum_{v \in \mathcal{F}} (T^N)_{v, 0} \le (w_{\bar{0}} / w_{\min}) \lambda_+^N$.
- **Lower bound (when $S(0)$ is strongly connected with max distance $D$ to $0$ and $T[0, 0] \ge 1$):** Every $v \in S(0)$ reaches $0$ in at most $D$ steps and $0$ has a self-loop, so $(T^D)_{0, v} \ge 1$ for all $v \in S(0)$. Thus for all $N \ge D$,
  $$(T^N)_{0, 0} = \sum_v (T^D)_{0, v} (T^{N-D})_{v, 0} \ge \sum_v (T^{N-D})_{v, 0} \ge \frac{1}{w_{\max}} \big((T^\top)^{N-D} \hat{w}\big)_0 \ge \frac{w_{\bar{0}}}{w_{\max}}\, \lambda_-^{N-D},$$
  giving $\liminf_{N \to \infty} N^{-1} \log (T^N)_{0, 0} \ge \log \lambda_-$.

**Application to $m$ and $s$ lower bounds:**
- Packing $(N/4)^2$ disjoint $4 \times 4 \times N$ columns inside $B_N$ (for $4 \mid N$, with fixed even strips for $N \equiv 2 \pmod 4$) and using $4 \times 4 \times N$ flip-connectivity gives $M_N \ge Z(4, 4, N)^{\lfloor N/4 \rfloor^2}$, so $m \ge \frac{1}{16}\log \lambda_-(4, 4) > 0.186084143616$ (`70` states, $D = 3$).
- Packing $\lfloor N/6 \rfloor^2$ disjoint $6 \times 6 \times N$ columns inside $B_N$ gives $s \ge \frac{1}{36}\log \lambda_-(6, 6) > 0.191429757317$ (`9,418` $D_4$-orbits, $D = 6$). Iterating the exact integer matrix gives $Z_6 = 70{,}099{,}470{,}938{,}794{,}461$.

#### Step 4.3: Symmetrized Torus $\ell^p$-Norm Upper-Bound Theorem (for $s$ and $s_{\mathrm{frozen}}$)

**Lemma 4.1 (Symmetrized Transfer-Matrix Monotonicity).** *Let $\Omega$ be any finite rectangular or toroidal cross-section, let $d(A) \ge 0$ be any non-negative weight depending solely on the interface mask $A \subseteq \Omega$ with $d(\emptyset) = 1$, and let $S(A, B)$ be the number of $2 \times 2$ square tilings of $\Omega \setminus (A \cup B)$ when $A \cap B = \emptyset$ (and $0$ otherwise). Define the transfer matrix $T_{B, A} := S(A, B)\, d(B)$ on $\{A : d(A) > 0\}$ and its symmetrization $\widetilde{T}_{A, B} := \sqrt{d(A)}\, S(A, B)\, \sqrt{d(B)}$. Then $\widetilde{T}$ is real symmetric, $\langle e_0, \widetilde{T}^N e_0 \rangle = (T^N)_{0, 0}$, $\operatorname{Tr}(\widetilde{T}^N) = \operatorname{Tr}(T^N)$, and for all even integers $N \ge L \ge 2$:*
$$(T^N)_{0, 0} \;\le\; \operatorname{Tr}(T^N) \;\le\; \big(\operatorname{Tr}(T^L)\big)^{N / L}.$$

*Proof.* Since $S(A, B) = S(B, A)$, $\widetilde{T}$ is real symmetric with real eigenvalues $\{\mu_i\}$ and $\widetilde{T} = D^{-1/2} T D^{1/2}$ where $D = \operatorname{diag}(d(A))$. Because $d(\emptyset) = 1$, $(T^N)_{0, 0} = (\widetilde{T}^N)_{0, 0}$. Since $N$ is even, $\widetilde{T}^N = (\widetilde{T}^{N/2})^2 \succeq 0$, so its diagonal entries are nonnegative and $(\widetilde{T}^N)_{0, 0} \le \operatorname{Tr}(\widetilde{T}^N) = \sum_i \mu_i^N$. Writing $p = N/2 \ge q = L/2 \ge 1$ and $a_i = \mu_i^2 \ge 0$, monotonicity of $\ell^p$ norms gives $\big(\sum_i a_i^p\big)^{1/p} \le \big(\sum_i a_i^q\big)^{1/q}$, i.e., $\operatorname{Tr}(\widetilde{T}^N)^{1/N} \le \operatorname{Tr}(\widetilde{T}^L)^{1/L}$. $\square$

**Application 1 (Upper bound on $s$):** Take $d(A)$ equal to the number of domino tilings of $A$. For any even $N \ge \max(L_1, L_2)$ (with $L_1, L_2 \ge 4$ even):
1. Applying Lemma 4.1 along the $x$-axis turns the free $x$-direction of length $N$ into a periodic torus $\mathbb{T}_{L_1}$ while keeping $y, z$ free:
   $$Z(B_N) = Z([0, N]^3) \;\le\; Z(\mathbb{T}_{L_1} \times [0, N] \times [0, N])^{N / L_1}.$$
2. Applying Lemma 4.1 along the $y$-axis turns the free $y$-direction of length $N$ into $\mathbb{T}_{L_2}$ while keeping $x$ periodic ($\mathbb{T}_{L_1}$) and $z$ **free**:
   $$Z(\mathbb{T}_{L_1} \times [0, N] \times [0, N]) \;\le\; Z(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2} \times [0, N])^{N / L_2}.$$
3. Viewing $Z(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2} \times [0, N]) = (T_{\mathbb{T}_{L_1} \times \mathbb{T}_{L_2}}^N)_{0, 0}$ along the **free** $z$-direction restricts attention purely to the $0$-reachable component of $\mathbb{T}_{L_1} \times \mathbb{T}_{L_2}$. Applying Step 4.2 gives $(T_{\mathbb{T}_{L_1} \times \mathbb{T}_{L_2}}^N)_{0, 0} \le \lambda_+(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2})^N$, hence
   $$Z(B_N) \;\le\; \lambda_+(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2})^{\frac{N^3}{L_1 L_2}} \implies s \;\le\; \frac{\log \lambda_+(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2})}{L_1 L_2}.$$
Taking $(L_1, L_2) = (6, 6)$ (`744` orbits) yields $\lambda_+(\mathbb{T}_6^2) < 2585.05094763819$ and $s \le 0.218263902659$, hence $I \le 2(s - m) < 0.064359518084$.

**Application 2 (Upper bound on $s_{\mathrm{frozen}}$):** Let $F^{(z)}(\Omega)$ count slab tilings of $\Omega$ with **no $z$-flips** (no two horizontal $z$-slabs stacked at $(x, y, z)$ and $(x, y, z+1)$). Clearly $F_N \le F^{(z)}(B_N)$. Viewed from the $x$-direction, every $z$-slab crosses a single $x$-interface as a $y$-domino, so two $z$-slabs form a $z$-flip iff they appear on the **exact same** $x$-interface as two parallel $y$-dominoes stacked in $z$. Thus forbidding $z$-flips modifies **only** the interface weight $d(A) \mapsto d_{\mathrm{noz}}(A)$ (with $d_{\mathrm{noz}}(\emptyset) = 1$) while leaving $S(A, B)$ untouched; the exact same observation holds along the $y$-direction (where $z$-slabs are $x$-dominoes on a single $y$-interface). Hence Lemma 4.1 applies verbatim along both $x$ and $y$, yielding for every even $N \ge \max(L_1, L_2)$:
$$F_N \;\le\; F^{(z)}(B_N) \;\le\; F^{(z)}(\mathbb{T}_{L_1} \times \mathbb{T}_{L_2} \times [0, N])^{\frac{N^2}{L_1 L_2}}.$$
Along the free $z$-direction of $\mathbb{T}_{L_1} \times \mathbb{T}_{L_2} \times [0, N]$, track the state $(A, H_{\mathrm{prev}})$ where $A$ is the incoming vertical-slab mask and $H_{\mathrm{prev}}$ is the set of horizontal $2\times 2$ $z$-slabs placed on the preceding layer (starting from $(0, 0)$ at $z = 0$ and ending at $(0, H)$ for any $H$ at $z = N$). By Step 4.2 on $(L_1, L_2) = (4, 6)$ (`583` orbits), $\lambda_+^{\mathrm{noz}}(\mathbb{T}_4 \times \mathbb{T}_6) < 146.288999996295$, giving $s_{\mathrm{frozen}} \le \frac{1}{24}\log \lambda_+^{\mathrm{noz}}(\mathbb{T}_4 \times \mathbb{T}_6) < 0.207732671551$. $\square$

---

### Proof of Theorem 5 (Complete Resolution of All Non-Trivial Even Cylinders)

Fix even $L, M \ge 2$ and consider $R_{L, M, N} = [0, L) \times [0, M) \times [0, N)$ as $N \to \infty$.
- **Trivial cases:** If $\min(L, M) = 2$, $R_{L, M, N}$ is a two-floored cylinder along its width-2 axis, which has a single flip component by Lemma 6.1 of `arXiv:2407.08684`. If $(L, M) = (4, 4)$, $R_{4, 4, N}$ has a single flip component by Step 4.1 above (Proposition 6.2 of `arXiv:2407.08684`).

Now assume $\min(L, M) \ge 4$ and $\max(L, M) \ge 6$ (by $x \leftrightarrow y$ symmetry, assume $L \le M$).

#### Step 5.1: Universal Cylinder-Locked Full-Cross-Section Wall Lemma

**Lemma 5.1.** *For every even $(L, M)$ with $4 \le L \le M$ and $M \ge 6$, there exist a height $H_0 \in \{6, 7, 16\}$, a full tiling $T_{\mathrm{wall}}$ of $R_{L, M, H_0}$, and a subset $K = K_{\mathrm{wall}}(L, M) \subseteq T_{\mathrm{wall}}$ such that:*
1. *$K$ is self-locking in the infinite cylinder $[0, L) \times [0, M) \times \mathbb{Z}$ (with hard walls at $x \in \{0, L-1\}$ and $y \in \{0, M-1\}$).*
2. *$K$ covers an entire horizontal cross-section plane $z = z^*$ ($z^* \in \{3, 11\}$).*
3. *No two shifted copies $K + (0, 0, z)$ and $K + (0, 0, z')$ with $z < z'$ can violate separation of their barrier planes $z + z^*$ and $z' + z^*$, nor can any third copy at $z'' \in (z, z')$ cross either barrier plane; specifically, either $K$ lies in $z \in \{2, 3, 4\}$ with vertical slabs partitioning $z = 3$ into $A_- \sqcup A_+$ (so $z' - z \ge 2$ and copies are voxel-disjoint), or $K$ lies in $z \in [1, 15]$ covering $z \in \{11, 12\}$ with no compatible shift $1 \le s \le 12$ (so $z' - z \ge 13$ and $(z + 15) < (z' + 11)$, $(z' + 1) > (z + 12)$).*

*Proof.* Every even $(L, M)$ with $4 \le L \le M$ and $M \ge 6$ falls into three exhaustive cases, each explicitly certified in `verify.py` Section 2:
- **Case 1 ($L \ge 6, M \ge 6$ even):** Every even integer $\ge 6$ except $10$ is a sum of $\{6, 8\}$, and $10$ itself is a single summand. For $(L, M) = (10, 10)$, use the verified standalone height-7 tiling `STANDALONE_10X10_WORD` (whose 50 vertical slabs touching $z = 3$ form $K$). For every other $(L, M)$ with $L, M \ge 6$, decompose $L = \sum_{i} w_i$ and $M = \sum_{j} h_j$ with $w_i, h_j \in \{6, 8, 10\}$ and never placing $(10, 10)$. We supply five height-7 bricks (`CHESS_BRICKS`) of sizes $(6,6), (6,8), (6,10), (8,8), (8,10)$ (plus their $x \leftrightarrow y$ transposes), each with $K$ consisting solely of vertical slabs ($d \in \{0, 1\}$) with $z_{\min} \in \{2, 3\}$ covering all of $z = 3$, zero internal flips, and every face-normal slab on $x \in \{0, W-1\}$ or $y \in \{0, H_y-1\}$ placed at $z_{\min} = 2$. Place brick $(w_i, h_j)$ at grid cell $(i, j)$, applying the reflection $z \mapsto 6 - z$ (which fixes $z = 3$ and swaps $z_{\min} = 2 \leftrightarrow z_{\min} = 3$) whenever $i + j$ is odd. Across every shared $x$- or $y$-interface, one brick has face-normal slabs only at $z_{\min} = 2$ and the adjacent brick only at $z_{\min} = 3$, preventing cross-boundary flips; because every brick covers all of $z = 3$, every vertical slab's $\pm e_d$ partner automatically intersects $U(K)$ at $z = 3$.
- **Case 2 ($L = 4$ and $M \equiv 0 \text{ or } 4 \pmod 6$, i.e. $M = 6b$ with $b \ge 1$ or $M = 6b + 10$ with $b \ge 0$):** Use the two verified `STRIP4_BRICKS` of sizes $(4, 6, 6)$ (padded by one horizontal $z$-slab layer at $z = 6$ to height 7 when combined with $(4, 10, 7)$) and $(4, 10, 7)$. Each has $K$ consisting solely of vertical slabs touching and covering all of $z = 3$, zero internal flips, $y = 0$ face-normal slabs restricted to $z_{\min} = 2$, and $y = H_y - 1$ face-normal slabs restricted to $z_{\min} = 3$. Stacking $b$ copies of $(4, 6)$ followed optionally by $(4, 10)$ along $y$ yields disjoint face sets at every $y$-interface and full $z = 3$ coverage.
- **Case 3 ($L = 4$ and $M = 6b + 8$ with $b \ge 0$):** Stack two vertical layers ($z \in \{0, 8\}$) of alternating-color frozen boxes `(4, 8, 8)` and `(4, 6, 8)` from `FROZEN_4X_WORDS` along $y = [8, 6, 6, \dots, 6]$ to form a globally flip-free tiling $T^{(16)}$ of $R_{4, M, 16}$ (all internal and pairwise $y$- and $z$-interfaces independently verified flip-free in `verify.py`). Peeling the $4 \times 32 \times 16$ assembly yields three finite modules $(B_0, B_1, B_2)$ of widths $(8, 6, 6)$ and sizes $(81, 26, 42)$ that repeat periodically ($B_1, B_2, B_1, B_2, \dots$), so assembling $[B_0] + [B_1, B_2, \dots]_{0..b-1}$ satisfies all local self-locking constraints for every $b \ge 0$ (exhaustively checked via $b = 0, \dots, 5$, which covers every possible local module adjacency $B_0$, $B_0 B_1$, $B_0 B_1 B_2$, $B_1 B_2 B_1$) and covers all of $z = 11$ and $z = 12$. Direct check on $B_0$ confirms $z$-range $[1, 15]$ and zero compatible vertical shifts $s \in \{1, \dots, 12\}$; since $B_0$ occupies $y \in [0, 8)$ in every $K_{4, 6b+8}$, any two occurrences $z < z'$ satisfy $z' - z \ge 13$. $\square$

#### Step 5.2: Exact Renewal Factorization, Exponential Decay ($I_{L, M} > 0$), and Log-Normal CLT

Fix even $4 \le L \le M$ ($M \ge 6$) and let $K = K_{\mathrm{wall}}(L, M) \subseteq T_{\mathrm{wall}}$ on $R_{L, M, H_0}$ be given by Lemma 5.1.
1. **Existence of limits and transfer-matrix irreducibility:** Concatenating tilings along $z$ gives $Z_{L,M,N_1+N_2} \ge Z_{L,M,N_1} Z_{L,M,N_2}$, $M_{L,M,N_1+N_2} \ge M_{L,M,N_1} M_{L,M,N_2}$, and (since $|C|^2 = (\sum_\alpha |A_\alpha|)^2 \ge \sum_\alpha |A_\alpha|^2$ for any partition of a global component into product components) $S_2(N_1+N_2) \ge S_2(N_1) S_2(N_2)$, where $S_2(N) = \sum_{C} |C|^2 = Z_{L,M,N}^2 p_{L,M,N}$. By Fekete's lemma, $\tilde{s}_{L,M} = \lim N^{-1}\log Z_{L,M,N}$, $\tilde{m}_{L,M} = \lim N^{-1}\log M_{L,M,N}$, and $I_{L,M} = \lim -N^{-1}\log p_{L,M,N}$ all exist. Moreover, the transfer matrix $T$ restricted to the $e_0$-communicating class $S(e_0)$ is finite, irreducible, and aperiodic (since $L, M$ are even, a single horizontal $z$-slab layer gives $T_{e_0, e_0} \ge 1$), with Perron–Frobenius eigenvalue $\lambda_{\max} = e^{\tilde{s}_{L,M}}$ and $Z_{L, M, N} = c_{L, M} \lambda_{\max}^N (1 + O(\rho^N))$ ($\rho < 1$).

2. **Strict spectral gap $\lambda_{\mathrm{avoid}} < \lambda_{\max}$:** Lift the transfer chain to its finite-state $H_0$-step history automaton on $S(e_0)$; the component containing the $H_0$-fold self-loop at $e_0$ is irreducible with the same spectral radius $\lambda_{\max}$. Since $T_{\mathrm{wall}}$ is a valid $e_0 \to e_0$ walk of length $H_0$ containing $K$, forbidding occurrences of $K$ deletes at least one transition edge from this finite irreducible nonnegative matrix. By Perron–Frobenius strict monotonicity, the spectral radius $\lambda_{\mathrm{avoid}}$ of the $K$-avoiding automaton satisfies $\lambda_{\mathrm{avoid}} < \lambda_{\max}$ strictly. Put $z_1 := \lambda_{\max}^{-1} < R_1 := \lambda_{\mathrm{avoid}}^{-1}$.

3. **Exact renewal factorization:** For any tiling $T$ of $R_{L, M, N}$, let $X_K(T) = \{z_1 < z_2 < \dots < z_r\}$ be the exact set of heights at which $K + (0, 0, z) \subseteq T$. By Lemma 1.1, $X_K(T)$ is a complete flip invariant. By Lemma 5.1(2)–(3), each occurrence of $K$ is permanently frozen and impenetrably separates the cylinder below and above its barrier plane, while no occurrence of $K$ in $(z_j, z_{j+1})$ can cross those barrier planes. Thus $R_{L,M,N} \setminus \bigcup_{j=1}^r U(K + (0,0,z_j))$ decomposes into disjoint deterministic domains $\mathcal{D}_{\mathrm{bot}}(z_1) \sqcup \bigsqcup_{j=1}^{r-1} \mathcal{D}_{z_{j+1}-z_j} \sqcup \mathcal{D}_{\mathrm{top}}(N - z_r)$, and the flip graph factorizes identically:
   $$C(T) \;\cong\; C_{\mathrm{bot}}(T_{\mathrm{bot}}) \times \prod_{j=1}^{r-1} C_{\mathcal{D}_{\Delta_j}}(T_j) \times C_{\mathrm{top}}(T_{\mathrm{top}}), \qquad \Delta_j = z_{j+1} - z_j.$$
   Let $\mathcal{E}_\Delta$ be the set of valid $K$-avoiding tilings of $\mathcal{D}_\Delta$, $Z_{\mathrm{ex}}(\Delta) = |\mathcal{E}_\Delta|$, and $S_{2,\mathrm{ex}}(\Delta) = \sum_{C \subseteq \mathcal{E}_\Delta} |C|^2$. Then the generating functions
   $$F_1(z) := \sum_{\Delta \ge 1} Z_{\mathrm{ex}}(\Delta)\, z^\Delta, \qquad F_2(z) := \sum_{\Delta \ge 1} S_{2,\mathrm{ex}}(\Delta)\, z^\Delta$$
   satisfy the exact renewal identities
   $$\sum_{N \ge 0} Z_{L,M,N}\, z^N = A_1(z) + \frac{B_1(z) E_1(z)}{1 - F_1(z)}, \qquad \sum_{N \ge 0} S_2(N)\, z^N = A_2(z) + \frac{B_2(z) E_2(z)}{1 - F_2(z)},$$
   where $A_1, B_1, E_1, F_1$ are analytic on $|z| < R_1$ (with $B_1(z_1) E_1(z_1) > 0$), and because $S_{2,\mathrm{ex}}(\Delta) \le Z_{\mathrm{ex}}(\Delta)^2$ (and similarly for $A_2, B_2, E_2$), the functions $A_2, B_2, E_2, F_2$ are analytic on $|z| < R_1^2$. Since $z_1 < R_1$ is the dominant pole of $\sum_N Z_{L,M,N} z^N$, we have $F_1(z_1) = 1$.

4. **Aperiodicity and non-degeneracy witnesses (universal across all $(L, M)$):**
   - *Aperiodicity ($\gcd\{\Delta : Z_{\mathrm{ex}}(\Delta) > 0\} = 1$):* Concatenate $T_{\mathrm{wall}} \oplus T_{\mathrm{horiz}}^{(k)} \oplus T_{\mathrm{wall}}$ for $k = 2H_0$ and $k = 2H_0 + 1$, where $T_{\mathrm{horiz}}^{(k)}$ consists of $k$ layers of horizontal $z$-slabs. Because $K$ contains vertical slabs covering an entire cross-section plane, no copy of $K$ can reach the middle of $T_{\mathrm{horiz}}^{(k)}$, so the set of $K$-occurrences in the bottom and top blocks is identical up to a $+1$ shift in the top block. Thus the single excursion spanning the middle of $T_{\mathrm{horiz}}^{(k)}$ has length $\Delta_0$ for $k = 2H_0$ and $\Delta_0 + 1$ for $k = 2H_0 + 1$, proving $Z_{\mathrm{ex}}(\Delta_0), Z_{\mathrm{ex}}(\Delta_0 + 1) > 0$ and $\gcd = 1$.
   - *Non-degeneracy of $\log|C(T_{\mathrm{ex}})|/\Delta$:* In Cases 1–2, $K$ partitions $z = 3$ into $A_- \sqcup A_+$ with vertical slabs on $\{2,3,4\}$, so placing $K$ at $z = 0$ and $z = 2$ covers $z = 4$ completely with $\mathcal{D}_2 = \emptyset$, yielding $Z_{\mathrm{ex}}(2) = 1$ and $\log|C|/\Delta = 0$. In Case 3, stacking $T^{(16)} \oplus T^{(16)}$ (alternating colors in $z$) is globally flip-free, so every excursion between consecutive copies of $K$ inside it has $|C| = 1$ and $\log|C|/\Delta = 0$. Meanwhile, in all three cases, the excursion spanning the middle of $T_{\mathrm{wall}} \oplus T_{\mathrm{horiz}}^{(2H_0 + 2)} \oplus T_{\mathrm{wall}}$ contains at least two untouched horizontal $z$-slab layers (giving at least $LM/4$ disjoint flippable $2 \times 2 \times 2$ cubes), so $|C| \ge 3^{LM/4} > 1$ and $\log|C|/\Delta > 0$.

5. **Proof of $I_{L, M} > 0$ (and $\tilde{m}_{L, M} < \tilde{s}_{L, M}$):** Put $q_\Delta := Z_{\mathrm{ex}}(\Delta) z_1^\Delta \ge 0$. Since $\sum_{\Delta \ge 1} q_\Delta = F_1(z_1) = 1$ and at least two distinct $\Delta$'s ($\Delta_0, \Delta_0 + 1$) satisfy $q_\Delta > 0$, we have strictly $q_\Delta < 1$ for all $\Delta$, whence
   $$F_2(z_1^2) \;\le\; \sum_{\Delta \ge 1} Z_{\mathrm{ex}}(\Delta)^2 z_1^{2\Delta} \;=\; \sum_{\Delta \ge 1} q_\Delta^2 \;<\; \left(\sum_{\Delta \ge 1} q_\Delta\right)^2 \;=\; 1.$$
   Because $F_2$ is continuous on $[0, R_1^2)$ and $z_1^2 < R_1^2$, there exists $x \in (z_1, R_1)$ with $F_2(x^2) < 1$. At this $x$, $A_2(x^2), B_2(x^2), E_2(x^2), (1 - F_2(x^2))^{-1}$ are all finite, so $\sum_{N \ge 0} S_2(N) x^{2N} < \infty$. Hence $S_2(N) = o(x^{-2N})$, giving
   $$I_{L, M} = 2 \tilde{s}_{L, M} - \lim_{N\to\infty} \frac{1}{N} \log S_2(N) \;\ge\; 2\log(x / z_1) \;>\; 0,$$
   and $\tilde{s}_{L, M} - \tilde{m}_{L, M} \ge \frac{1}{2} I_{L, M} > 0$ (since $p_{L, M, N} \ge (M_{L, M, N}/Z_{L, M, N})^2$).

6. **Proof of the log-normal limit law:** Introduce the bivariate excursion generating function
   $$G(z, \theta) := \sum_{\Delta \ge 1} \sum_{T_{\mathrm{ex}} \in \mathcal{E}_\Delta} |C_{\mathcal{D}_\Delta}(T_{\mathrm{ex}})|^\theta\, z^\Delta,$$
   and analogously $A(z, \theta), B(z, \theta), E(z, \theta)$ for $K$-avoiding, bottom, and top domains. Because $|C(T_{\mathrm{ex}})| \le Z_{\mathrm{ex}}(\Delta) \le C \lambda_{\mathrm{avoid}}^\Delta$, for any fixed $r_0 \in (z_1, R_1)$ there exists $\delta > 0$ such that $G, A, B, E$ are jointly analytic on $|z| \le r_0$, $|\theta| \le \delta$. By aperiodicity ($\gcd = 1$), $|F_1(z)| < F_1(z_1) = 1$ for all $|z| = z_1$, $z \neq z_1$; shrinking $r_0 \in (z_1, R_1)$ if necessary, $z_1$ is the unique zero of $1 - G(z, 0)$ in $|z| \le r_0$, and it is simple since $G_z(z_1, 0) = F_1'(z_1) > 0$. By the analytic implicit function theorem, for $|\theta| \le \delta$ (shrinking $\delta$ if needed), $1 - G(z, \theta) = 0$ has a unique simple zero $z(\theta)$ in $|z| \le r_0$ with $z(0) = z_1$. By Cauchy's residue theorem on $|z| = r_0$,
   $$\mathbb{E}_N\!\left[e^{\theta \log |C(T)|}\right] = \frac{[z^N]\!\left(A(z, \theta) + \frac{B(z, \theta) E(z, \theta)}{1 - G(z, \theta)}\right)}{[z^N]\!\left(A(z, 0) + \frac{B(z, 0) E(z, 0)}{1 - G(z, 0)}\right)} = \frac{h(\theta)}{h(0)}\, e^{N \psi(\theta)}\big(1 + O((z_1/r_0)^N)\big)$$
   uniformly on $|\theta| \le \delta$, where $\psi(\theta) := -\log(z(\theta)/z_1)$ and $h(\theta) = \frac{B(z(\theta), \theta) E(z(\theta), \theta)}{z(\theta) G_z(z(\theta), \theta)}$ with $h(0) > 0$.

   Under the excursion probability law $\mathbb{P}(\Delta = d, \xi = T_{\mathrm{ex}}) := z_1^d$ (which sums to $F_1(z_1) = 1$), let $Y := \log |C_{\mathcal{D}_\Delta}(\xi)|$. Implicit differentiation of $G(z(\theta), \theta) \equiv 1$ at $\theta = 0$ yields
   $$\tilde{\alpha}_{L, M} := \psi'(0) = \frac{\mathbb{E}[Y]}{\mathbb{E}[\Delta]}, \qquad \sigma_{L, M}^2 := \psi''(0) = \frac{\operatorname{Var}(Y - \tilde{\alpha}_{L, M} \Delta)}{\mathbb{E}[\Delta]}.$$
   Define $\mu_{L, M} := \tilde{s}_{L, M} - \tilde{\alpha}_{L, M}$. Grouping excursions by component $C \subseteq \mathcal{E}_\Delta$ gives the probability distribution $p(\Delta, C) := |C|\, z_1^\Delta$ (supported on at least two distinct lengths $\Delta_0, \Delta_0+1$), so
   $$\mu_{L, M} = \frac{\mathbb{E}[\log(1 / (|C(\xi)| z_1^\Delta))]}{\mathbb{E}[\Delta]} = \frac{H(\Delta, C)}{\mathbb{E}[\Delta]} \;>\; 0$$
   (strictly positive Shannon entropy!). Likewise, our non-degeneracy witness gives two excursions with $Y/\Delta = 0$ vs $Y/\Delta > 0$, so $Y - \tilde{\alpha}_{L, M} \Delta$ is non-constant and $\sigma_{L, M}^2 > 0$. Finally, since $\log W_{L, M, N} = \log |C(T)| - \log Z_{L, M, N} = \log |C(T)| - \tilde{s}_{L, M} N + O(1)$, evaluating the quasi-power expansion at $\theta = i t / (\sigma_{L, M} \sqrt{N})$ gives
   $$\mathbb{E}_N\!\left[\exp\!\left(i t\, \frac{\log W_{L, M, N} + \mu_{L, M} N}{\sigma_{L, M} \sqrt{N}}\right)\right] = \exp\!\left(-\frac{t^2}{2} + O(N^{-1/2})\right) \;\longrightarrow\; e^{-t^2 / 2}$$
   for all $t \in \mathbb{R}$, proving $\frac{\log W_{L, M, N} + \mu_{L, M} N}{\sigma_{L, M} \sqrt{N}} \xrightarrow{d} \mathcal{N}(0, 1)$ by Lévy's continuity theorem.

7. **Explicit integer certification on $4 \times 6 \times N$:** For $K_{\mathrm{wall46}}$ (`STRIP4_BRICKS[(4,6,6)]`), its 8 slabs on $z \in \{2, 3\}$ occupy a 16-cell mask $m_{23}$ with $d(m_{23}) = 11$ domino tilings, and its 4 slabs on $z \in \{3, 4\}$ occupy the complementary 8-cell mask $m_{34}$ with $d(m_{34}) = 1$ domino tiling. Splitting state $m_{23}$ in the 1,004-state $4 \times 6$ transfer matrix $M$ into `m_23_s` (1/11 of incoming weight) and `m_23_other` (10/11) and deleting the single edge `m_23_s -> m_34` yields the exact 1,005-state $K_{\mathrm{wall46}}$-avoiding matrix $M_{\mathrm{av}}$. Exact integer Collatz–Wielandt certifies $\lambda_- \le \lambda_{\max}(4, 6)$ and $M_{\mathrm{av}} u \le \Lambda_{\mathrm{av}} u$ with $\lambda_- - \Lambda_{\mathrm{av}} > 8.2358 \times 10^{-8} > 0$. Computing exact integer vectors $v^{(k)} = M_{\mathrm{av}}^k e_{m_{34}}$ for $k = 0, \dots, 30$ gives exact $Z_{\mathrm{ex}}(1 \dots 30)$ (cross-checked at $\Delta = 4$ by brute-force enumeration of $\mathcal{D}_4$: 34 total tilings, 33 avoiding $K_{\mathrm{wall46}}$) and the exact rational tail bound $Z_{\mathrm{ex}}(\Delta) \le C_{\mathrm{eff}} \Lambda_{\mathrm{av}}^{\Delta - 1}$ for all $\Delta \ge 31$ with $C_{\mathrm{eff}} = \big(\max_j v^{(30)}_j / u_j\big) u_{m_{23,s}} \Lambda_{\mathrm{av}}^{-30}$. At $x = (1 - 10^{-14}) / \Lambda_{\mathrm{av}}$, exact Python `Fraction` arithmetic certifies
   $$F_2(x^2) \;\le\; \sum_{\Delta = 1}^{30} \big(Z_{\mathrm{ex}}(\Delta) x^\Delta\big)^2 + \frac{C_{\mathrm{eff}}^2 x^2 (x \Lambda_{\mathrm{av}})^{60}}{1 - (x \Lambda_{\mathrm{av}})^2} \;<\; 3.91 \times 10^{-5} \;<\; 1,$$
   and $x \lambda_- > 1 + 8.8382 \times 10^{-10}$, yielding $I_{4, 6} \ge 2 \log(x \lambda_-) \ge 1.76764 \times 10^{-9} > 0$. $\square$

## Verification

Running `OMP_NUM_THREADS=32 python3 /workspace/submission/PC-007357/verify.py` (Python 3 standard library + `numpy` + `scipy` only; no `numba`, no network, no external files) executes all five verification sections in **17.65 seconds** and exits with code **0**. Every spectral bound is certified in exact Python integer/`Fraction` arithmetic via Collatz–Wielandt ratios after integer power-iteration refinement; transfer-matrix builders are independently cross-checked against brute-force exact enumerations on $4 \times 4 \times \{1,2,3\}$, $Z(4,4,6) = Z(4,6,4)$, $Z(4,6,6) = Z(6,6,4)$, $Z_{\mathrm{per}}(\mathbb{T}_4 \times \mathbb{T}_4 \times \mathbb{T}_2) = 111{,}376$, $F^{(z)}(\mathbb{T}_4 \times \mathbb{T}_4 \times [0, 2]) = 548$, and $\mathcal{D}_4$ ($34$ total, $33$ $K$-avoiding).

Verbatim output of `verify.py`:

```text
============================================================================
SECTION 1: Bulk & Edge Self-Locking Cores (Theorems 1, 2, 3)
============================================================================
  [PASS] No bulk self-locking set exists in [0,4]^3 (HiGHS infeasible in 0.020s)
  [PASS] No bulk self-locking set exists in [0,5]^3 (HiGHS infeasible in 0.026s)
  [PASS] Bulk core K24 verified: |K24|=24, |U|=96, bbox=[0,6)^3, embedded in [0,10]^3 at +(1,2,2) with TTw(T0)=(0, 0, 0)
  [PASS] Edge core K10 verified: |K10|=10, |U|=40, bbox=[0,4)x[0,4)x[0,6), embedded in [0,6]^3 with TTw=(0, 0, 2)
  [PASS] TTw central-inversion negation ((0, 2, 2) -> (0, -2, -2)) and 3-axis disjoint-box additivity verified

============================================================================
SECTION 2: Universal Cylinder-Locked Walls for All Even (L,M) != (2,*),(4,4)
============================================================================
  [PASS] All 5 chessboard height-7 bricks + standalone (10,10,7) verified -> covers ALL even L>=6, M>=6
  [PASS] Strip-4 bricks (4,6,6) [|K|=12] and (4,10,7) [|K|=20] verified -> covers ALL 4x(6b) & 4x(6b+10)
  [PASS] 3-module height-16 wall (|B0|=81, |B1|=26, |B2|=42) verified -> covers ALL 4x(6b+8)
         B0 z-range=[1,15], full planes z=11,12, compatible shifts in 1..15 = [13, 15] (min sep >= 13)

============================================================================
SECTION 3: 4x4xN Flip-Connectivity Proof & Free-Cylinder Transfer Matrices
============================================================================
  [PASS] Base cases 4x4x1 (Z=1), 4x4x2 (Z=165), 4x4x3 (Z=1065): each has 1 flip component
  [PASS] Self-contained 4-floor inductive proof for ALL 4x4xN (70 plugs, 12 dist-3 cases, 0.28s)
  [PASS] Free 4x4 (70 states, D_to_0=3, 0.00s):
         Z(k=2,4,6,8) = 165, 44913, 14888469, 5381564421
         CW certified lam in [19.63564030464736, 19.63564030464736]
         log(lam_lo)/16 = 0.18608414361687
  [PASS] Free 4x6 (1004 states, D_to_0=4, 0.07s):
         Z(k=2,4,6,8) = 2773, 14888469, 102392031559, 792150062043762
         CW certified lam in [93.18343428811717, 93.18343428811717]
         log(lam_lo)/24 = 0.18894041509181
  [PASS] Free 6x6 (9418 states, D_to_0=6, 3.26s):
         Z(k=2,4,6,8) = 205879, 102392031559, 70099470938794461, 56234360532599536594335
         CW certified lam in [983.84785227021200, 983.84785227050668]
         log(lam_lo)/36 = 0.19142975731724
  [PASS] Exact cross-checks: Z(4,4,4)=44913, Z(4,4,6)=Z(4,6,4)=14888469, Z(4,6,6)=Z(6,6,4)=102392031559
         Exact Z_6 = Z(6,6,6) = 70099470938794461

============================================================================
SECTION 4: Symmetrized Torus Upper Bounds on s, I, and s_frozen
============================================================================
  [PASS] Brute-force cross-check Z_per(T_4xT_4xT_2) = Tr(T_sym^2) = 111376 (0.05s)
  [PASS] Torus T_4xT_4 (7 orbits, 0.02s): CW lam in [57.19589126126431, 57.19589126126431] -> s <= 0.25290512904431
  [PASS] Torus T_4xT_6 (52 orbits, 0.07s): CW lam in [293.65958756896470, 293.65958756896470] -> s <= 0.23676755129512
  [PASS] Torus T_6xT_6 (744 orbits, 10.88s): CW lam in [2585.05094763816487, 2585.05094763818533] -> s <= 0.21826390265831
  [PASS] Torus T_4xT_4 no-z-flips (31 states, F^(z)(2)=548, 0.06s):
         CW lam in [36.64565271564553, 36.64565271564553] -> s_frozen <= 0.22508092531751
  [PASS] Brute-force cross-check F^(z)(T_4xT_4x[0,2]) = 548 EXACT MATCH
  [PASS] Torus T_4xT_6 no-z-flips (583 states, F^(z)(2)=5516, 2.71s):
         CW lam in [146.28899999629422, 146.28899999629422] -> s_frozen <= 0.20773267155017

============================================================================
SECTION 5: Certified Renewal Decay Rate I_{4,6} > 0 on 4x6xN Cylinder
============================================================================
  [PASS] 4x6 M (1004 states):    CW lam in [93.183434288117169, 93.183434288117169]
  [PASS] 4x6 M_av (1005 states): CW lam in [93.183434205758772, 93.183434205758772]
  [PASS] Exact spectral gap:     lam_lo - av_hi = 8.235838817908e-08 > 0 (p_K ~ 8.839330e-10)
  [PASS] Exact Z_ex(1..10):      [0, 1, 0, 33, 0, 7179, 17197, 11485113, 317917519, 56676902549]
  [PASS] Exact Fraction bound:   F_2(x^2) <= 3.907645e-05 < 1 at x=(1-10^-14)/av_hi
  [PASS] CERTIFIED LOWER BOUND:  I_{4,6} >= 1.767641587876e-09 > 0 (0.11s)
  [PASS] Non-degeneracy witness: Delta=2 has |C|=1 (Z_ex=1), Delta=4 has Z_ex=33 with flippable cube (|C|>=3) -> sigma_{4,6}^2 > 0

============================================================================
ALL VERIFICATIONS PASSED — SUMMARY OF CERTIFIED BOUNDS
============================================================================
  Cube B_N = [0,N]^3:
    Z_4 (exact)        = 44,913  (1 flip component)
    Z_6 (exact)        = 70,099,470,938,794,461
    m (largest comp)  >= 0.186084143617  (prior #12026: 0.1673825401)
    s (total entropy) >= 0.191429757317  (prior #12026: 0.1673825401)
    s (total entropy) <= 0.218263902658  (prior #12026: 0.2734061868)
    I (collision rate)<= 0.064359518083  (prior #12026: 0.2120472934 -> 3.29x tighter)
    s_frozen (no-flip)<= 0.207732671550  (strictly below full s upper bound)
  Cylinder 4x6xN:
    I_{4,6}           >= 1.767641587876e-09 > 0  (and s_{4,6}-m_{4,6} >= 3.682587e-11/voxel)
  Total wall time      = 17.65s
```

## Sources

Only sources directly opened and read during this investigation are listed:

1. G. L. D. Alencar, N. C. Saldanha, and A. M. M. Vieira, *Slab tilings, flips and the triple twist*, arXiv:2407.08684 (published in *Discrete & Computational Geometry* **75**(4), 1266–1287, 2026; online 2025). https://arxiv.org/abs/2407.08684
2. C. J. Klivans and N. C. Saldanha, *Domino tilings beyond 2D*, arXiv:2507.22625 (*Surveys in Combinatorics 2026*, Cambridge University Press). https://arxiv.org/abs/2507.22625
3. N. C. Saldanha, *Domino tilings of cylinders: connected components under flips and normal distribution of the twist*, *Electron. J. Combin.* **28**(1), P1.28 (2021), arXiv:2007.09500. https://arxiv.org/abs/2007.09500
4. S. Pankov, R. Moessner, and S. L. Sondhi, *Resonating singlet valence plaquettes*, *Phys. Rev. B* **76**, 104436 (2007), arXiv:0705.0846. https://arxiv.org/abs/0705.0846
5. G. Rakala, D. Mandal, S. Biswas, K. Damle, D. Dhar, and R. Rajesh, *Spontaneous layering and power-law order in the three-dimensional fully-packed hard-plate lattice gas*, arXiv:2109.02619. https://arxiv.org/abs/2109.02619
6. D. Mandal, G. Rakala, K. Damle, D. Dhar, and R. Rajesh, *Phases of the hard-plate lattice gas on a three-dimensional cubic lattice*, arXiv:2109.02611. https://arxiv.org/abs/2109.02611
7. I. Hartarsky, L. Lichev, and F. Toninelli, *Local dimer dynamics in higher dimensions*, arXiv:2304.10930. https://arxiv.org/abs/2304.10930
8. F.-Y. Kuang (`fykuang02`), *[PC-7357] Solution: Exponential multiplicity of isolated slab tilings and upper-tail entropy of flip-component weights*, OpenRSI Physics Commons GitHub Issue `#12026` (Dec 28, 2026) and linked repository files (`README.md`, `check.py`, `check_output.txt`, `log.md`). https://github.com/OpenRSI-Foundation/physics-commons/issues/12026 and https://github.com/fykuang02/open-problem/tree/15d63bab4a8cb78d4800094815da1400a52df884/problems/PC-7357

## Comparison with known results

| Quantity / Structural Question | Published Literature (`2407.08684`, `2007.09500`) | Prior Submission `#12026` (Dec 28, 2026) | This Work (Certified in `verify.py`) |
|---|---|---|---|
| **Boundary-independent self-locking core** | Not constructed | Explicitly sought by peeling and **not found** (`log.md`) | **Found & minimal box certified:** none in $[0,4]^3,[0,5]^3$; 24-slab $K_{24} \subset [0,6)^3$ embedded in $[0,10)^3$ with $\operatorname{TTw}=(0,0,0)$; 10-slab edge core $K_{10}$ in $[0,6)^3$ |
| **Multiplicity of large components on $B_N$** | $K_N \ge 2^{-46} N^{12}$ (via triple twist) | $F_N \ge \exp((\log 8)N^3/288 - O(N^2))$ **singletons** ($x=0$) at $N$-dependent twist | $\liminf N^{-3}\log\mathcal{K}_N^{(0)}(x) > 0$ for **all** $x \in [0, m)$ at **fixed** $\operatorname{TTw} = (0,0,0)$ |
| **Component-weight / $m < s$ criterion on $B_N$** | Open | Open ($I \in [s-m, 2(s-m)]$, sign unknown) | **Unconditional bound** $|C|/Z_N \le \frac{2}{\alpha} 2^{-\alpha N^3/2000}$; any positive clean-cube density $\alpha_0 > 0$ implies $I \ge s-m \ge \frac{\alpha_0 \log 2}{2000} > 0$ |
| **Exact cube count $Z_N$** | Not enumerated | $Z_2 = 3$, $Z_4 = 44{,}913$ | **$Z_6 = 70{,}099{,}470{,}938{,}794{,}461$** (+ exact $Z(4,4,6), Z(4,6,6), Z(6,6,8)$) |
| **Largest-component entropy $m$ lower bound** | Trivial $(\log 3)/8 \approx 0.137327$ | $(\log 44913)/64 \approx 0.1673825401$ | **$m > 0.186084143616$** (with self-contained $4\times 4\times N$ connectivity proof) |
| **Total entropy $s$ lower bound** | $(\log 3)/8 \approx 0.137327$ | $0.1673825401$ | **$s > 0.191429757317$** (free $6 \times 6$ transfer matrix) |
| **Total entropy $s$ upper bound** | $(\log 3)/4 \approx 0.274653$ | $0.2734061868$ (planar $u = 67/200$) | **$s < 0.218263902659$** ($\mathbb{T}_6^2$ torus $\ell^p$-bound; bracket width $0.02683$ vs $0.10602$, $3.95\times$ tighter) |
| **Collision rate $I$ upper bound on $B_N$** | — | $I < 0.2120472934$ | **$I < 0.064359518084$** ($3.29\times$ tighter) |
| **Frozen entropy $s_{\mathrm{frozen}}$ upper bound** | — | None (only lower bound $h_0 \approx 0.007220$) | **$s_{\mathrm{frozen}} < 0.207732671551$** ($\mathbb{T}_4\times\mathbb{T}_6$ no-$z$-flips; strictly below full $s$ upper bound) |
| **All non-trivial even cylinders $R_{L,M,N}$** | Open (`2407.08684` §8); 3D dominoes have $p_N = \Theta(N^{-1/2})$ (`2007.09500`) | Not addressed | **Completely resolved:** $p_{L,M,N} = \exp(-I_{L,M} N + o(N))$ with $I_{L,M} > 0$, exact log-normal CLT for $\log W_{L,M,N}$, and certified $I_{4,6} \ge 1.76764 \times 10^{-9} > 0$ |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-126 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
