# PC-9737: Small-world connectivity in Thomson crystals with competing defects

## Result

For $N > 400$ point charges on $S^2$ interacting under the three-dimensional Coulomb chord potential $V(\mathbf{x}_1,\dots,\mathbf{x}_N) = \sum_{1 \le i < j \le N} |\mathbf{x}_i - \mathbf{x}_j|^{-1}$, we predict—backed by direct Thomson-potential kinetic transition network (KTN) constructions across $N = 132 \to 492$, frozen-core induced-subgraph edge completion, sparsity-matched subsampling controls, Palais symmetric-criticality higher-index saddle certificates, and an asymptotic localization scaling argument—that **the unweighted transition graph $G_N$ does not preserve the small-$N$ Watts–Strogatz small-world scaling $L/L_0 \lesssim 1$**. Instead, **multi-funnel defect competition combined with global-minimum hub collapse and $O(1)$ saddle localization causes $L/L_0$ to grow systematically above the small-$N$ regime while $C/C_0 \gg 1$ remains large and community modularity $Q$ rises sharply**:

1. **Direct KTN transition across the $N=400$ defect-competition threshold:** Using Riemannian L-BFGS/CG-Newton minimization, full $2N \times 2N$ Riemannian Hessian certification, adaptive steepest-descent connectivity, and $O(3)\times S_N$ deduplication on the actual Coulomb potential $V$, our single-seed ladder below $N=400$ remains in the small-world regime ($L/L_0 = 0.8045$ at $N=132$, $1.0078$ at $N=200$, $0.8469$ at $N=300$, and $0.9746$ at $N=392$; 2-core $L/L_0 \in [0.859, 1.071]$; configuration-model ratio $L/L_{\text{CM}} \in [0.974, 1.178]$). Above $N = 400$, where 5-7-5 grain-boundary scars overtake 12 isolated 5-fold disclinations in the global minimum while high-symmetry Caspar–Klug ($I/I_h$) 12-disclination minima persist as deep competing funnels ($N=432, 482, 492$), our verified dual-funnel network at $N=482$ ($n_{\text{LCC}}=171$, $m_{\text{LCC}}=202$, $\langle k \rangle=2.36$) exhibits **$L = 12.171$, $L_0 = 5.505$, $L/L_0 = 2.2109$** (2-core $n=75$: **$L/L_0 = 2.710$**, **$L/L_{\text{CM}} = 2.492$**), while clustering stays high (**$C/C_0 = 7.92$**, 2-core **$10.89$**) and modularity surges to **$Q = 0.8388$** ($Q - Q_{\text{ER}} = +0.1604$).
2. **Two-mechanism quantitative decomposition via $L/L_0 = (L/L_{\text{CM}})(L_{\text{CM}}/L_0)$:**
   - *Hub collapse raises $L_{\text{CM}}/L_0$ from $\approx 0.83$ toward $\gtrsim 1$:* Random-quench capture of the global minimum drops from $25/100$ ($25\%$) at $N=132$ to $3/99$ ($3\%$) at $N=150$ and $0/100$ ($0\%$) for all $N \ge 200$ ($100\%$ distinct minima per 100 quenches for $N \ge 300$), while global-minimum degree fraction falls from $50.4\%$ (`ktn_132`) and $41.5\%$ (`ladder_132`) to $2.3\%$ (`ladder_482`).
   - *Multi-funnel competition & localized rearrangements raise $L/L_{\text{CM}}$ from $\approx 1.0\text{--}1.18$ to $2.26$ (2-core $2.49$):* Isolating single-funnel neighborhoods inside `ladder_482` yields $L/L_0 = 1.19\text{--}1.57$ ($L/L_{\text{CM}} = 1.20\text{--}1.52$), whereas connecting the competing $C_2$ 10-scar global minimum (`GM_482`) and $I_h$ 12-disclination Caspar–Klug minimum (`CK_482`, $\Delta V = +0.143316$) across a certified 33-step index-1 saddle pathway (minimax barrier $+1.251776$ above GM, $8.7\times$ the bottom splitting; shortened only to $d(\text{GM},\text{CK}) = 30$ after 400+ active shortcut-hunting searches) drives $L/L_0$ to $2.21$ and $L/L_{\text{CM}}$ to $2.26$.
3. **Elimination of sampling-sparsity artifacts:**
   - *Matched-sparsity subsampling on $N=132$ ($n=171, m=202, \langle k \rangle=2.36$):* BFS and random-walk sparse subgraphs yield $L/L_0 = 0.493 \pm 0.076$ and $0.515 \pm 0.018$ ($L/L_{\text{CM}} = 1.04\text{--}1.09$); even an adversarial depth-first spanning tree on $N=132$ reaches only $L/L_0 = 1.220 \pm 0.055$ ($L/L_{\text{CM}} = 1.059 \pm 0.035$) while destroying clustering ($C/C_0 = 0.24$).
   - *Frozen-core induced-subgraph edge completion ($n_{\text{core}}=50$, 90 active ridge+DNEB searches per $N$):* Across $N = 132, 200, 300, 392$, frozen cores maintain $L/L_0 \in [0.923, 1.099]$, $L/L_{\text{CM}} \in [0.995, 1.125]$, and non-zero long-range ($d \ge 3$) direct-edge hit rates ($1/40$ to $4/40$). At $N = 482$, active completion yields **$0/40$ ($0.0\%$) direct $d \ge 3$ shortcut hits**, leaving **$L/L_0 = 2.3437$**, **$L/L_{\text{CM}} = 2.2782$**, diameter $22$, $C/C_0 = 5.31$, and $Q = 0.684$.
4. **Saddle localization invariance, Palais Morse-index obstruction, and asymptotic growth $L/L_0 = \Omega(\log N)$:** Across $4{,}705$ certified non-degenerate index-1 saddles spanning $N = 132 \to 492$, the median negative-mode participation ratio remains invariant at $P_{\text{mode}} \approx 16.1\text{--}18.8$ particles ($P_{\text{mode}}/N \propto 1/N$, falling from $14.2\%$ to $3.6\%$). Using Palais' principle of symmetric criticality, we construct machine-precision unconstrained stationary points ($\|\nabla_{\text{Riem}}V\| \le 1.3 \times 10^{-10}$) representing simultaneous $k=2$, $k=3$, and $k=5$ spatially separated defect rearrangements at $N=482$ and $N=432$, and verify full $2N \times 2N$ Riemannian Hessian Morse indices equal to $2, 3,$ and $5$—confirming that multi-site rearrangements are higher-index saddles excluded from $G_N$. Combined with the exponential minimum count $\mathcal{N}_{\min}(N) \sim \exp(\alpha N)$ and linear typical degree $\langle k \rangle = \Theta(N)$, localized rearrangements imply typical distances $L = \Theta(N) = \Theta(\log \mathcal{N}_{\min})$ while $L_0 \sim \ln \mathcal{N}_{\min} / \ln\langle k \rangle \sim \alpha N / \ln(cN)$, predicting asymptotic growth $L/L_0 = \Omega(\log N) = \Omega(\log\log \mathcal{N}_{\min}) \to \infty$ with a pronounced finite-$N$ onset above $N > 400$.

*Scope caveat:* Because $\mathcal{N}_{\min}(N) \sim 10^8\text{--}10^{16}$ for $N > 400$, complete enumeration of $G_N$ is intractable; all direct KTN statistics are verified on finite sampled subgraphs and frozen induced cores ($n \le 341$) rather than on the full exponentially large graph.

## Claim

partial result

*(Specifically: a computational prediction and mechanistic characterization of small-world breakdown for $N > 400$ supported by Hessian-certified KTN subgraphs, frozen-core induced-subgraph completion, matched-sparsity controls, certified inter-funnel pathway and Palais higher-index saddle spectra, and an asymptotic localization scaling argument, rather than a complete enumeration or formal theorem over the full $\sim 10^{10}\text{--}10^{16}$-vertex graph $G_N$.)*

## Which open part

This addresses the open question posed in Section III / Conclusion of Mehta, Chen, Chen, Kusumaatmaja, and Wales, *Physical Review Letters* **117**, 028301 (2016) (Physics Commons **PC-9737 / PC-009737**): Mehta et al. constructed kinetic transition networks only for $N \in \{132, 135, 138, 141, 144, 147, 150\}$, where the landscape is single-funnelled and $L/L_0 \in [0.625, 0.816] < 1$ with $C/C_0 \in [48.6, 354.2]$, and explicitly asked whether Watts–Strogatz small-world scaling ($L/L_0 = O(1)$ with $C/C_0 \gg 1$) is preserved for $N > 400$, where competing lattice-defect motifs (5-7-5 scars vs. isolated 5-fold disclinations) appear and multi-funnel landscapes are expected, or whether multi-funnel competition causes $L/L_0$ to grow systematically above the small-$N$ regime.

## Derivation

### 4.1 Intrinsic Riemannian Formulation on $(S^2)^N$ and KTN Definitions

Let $\mathbf{X} = (\mathbf{x}_1,\dots,\mathbf{x}_N) \in (S^2)^N \subset (\mathbb{R}^3)^N$ with $|\mathbf{x}_i| = 1$, and $V(\mathbf{X}) = \sum_{1 \le i < j \le N} r_{ij}^{-1}$ where $r_{ij} = |\mathbf{x}_i - \mathbf{x}_j|$. Writing $V_i = \sum_{j \ne i} r_{ij}^{-1}$, the Euclidean gradient on particle $i$ is $\nabla_{\text{Euc}, i} V = -\sum_{j \ne i} (\mathbf{x}_i - \mathbf{x}_j) r_{ij}^{-3}$. Projecting onto the tangent space $T_{\mathbf{x}_i} S^2 = \{\mathbf{u} \in \mathbb{R}^3 : \mathbf{u}\cdot\mathbf{x}_i = 0\}$ eliminates the purely radial $-\sum_{j \ne i} r_{ij}^{-3}\mathbf{x}_i$ contribution, giving the intrinsic Riemannian gradient
$$
\nabla_{\text{Riem}, i} V(\mathbf{X}) = \left(I_3 - \mathbf{x}_i \mathbf{x}_i^T\right) \sum_{j \ne i} \frac{\mathbf{x}_j}{r_{ij}^3}.
$$
Using the unit-sphere identity $(\mathbf{x}_i - \mathbf{x}_j)\cdot\mathbf{x}_i = \frac{1}{2} r_{ij}^2$, the Weingarten curvature correction $-\langle \nabla_{\text{Euc}, i} V, \mathbf{x}_i \rangle I_2$ simplifies identically to $+\frac{1}{2} V_i I_2$ for every configuration on $(S^2)^N$. In any orthonormal tangent frame $\{ \mathbf{e}_{i,1}, \mathbf{e}_{i,2} \} \subset T_{\mathbf{x}_i} S^2$, the $2N \times 2N$ intrinsic Riemannian Hessian has $2\times 2$ blocks:
$$
H_{ij} = E_i \left( r_{ij}^{-3} I_3 - 3 r_{ij}^{-5} (\mathbf{x}_i - \mathbf{x}_j)(\mathbf{x}_i - \mathbf{x}_j)^T \right) E_j^T \quad (i \ne j),
\qquad
H_{ii} = -\sum_{j \ne i} E_i \left( r_{ij}^{-3} I_3 - 3 r_{ij}^{-5} (\mathbf{x}_i - \mathbf{x}_j)(\mathbf{x}_i - \mathbf{x}_j)^T \right) E_i^T + \frac{1}{2} V_i I_2.
$$
Projecting out the 3 global $SO(3)$ rigid-rotation zero modes yields $2N - 3$ internal eigenvalues $\{\lambda_1 \le \dots \le \lambda_{2N-3}\}$. A stationary point ($\|\nabla_{\text{Riem}} V\| \to 0$) is a **local minimum** iff $\lambda_1 > 0$ (Morse index $0$), and an **index-one transition state (TS)** iff $\lambda_1 < 0 < \lambda_2$ (Morse index $1$). For each index-1 saddle, the localization of the unstable transition mode $\mathbf{v}_1 \in T_{\mathbf{X}} (S^2)^N$ ($\sum_{i=1}^N \|\mathbf{v}_{1,i}\|^2 = 1$) is quantified by the **participation ratio**
$$
P_{\text{mode}} = \frac{1}{\sum_{i=1}^N \|\mathbf{v}_{1,i}\|^4} \in [1, N],
$$
which equals the effective number of particles participating in the barrier-crossing eigenmode.

Edges of the simple, undirected, unweighted KTN $G_N$ connect distinct equivalence classes of local minima modulo $O(3)\times S_N$ (deduplicated via energy, sorted pairwise distance fingerprints, spherical Delaunay defect graphs, and defect-frame Kabsch + Hungarian alignment) whenever adaptive steepest-descent trajectories displaced along $\pm \mathbf{v}_1$ from a certified index-1 saddle terminate in those two minima (excluding self-loops and parallel edges).

Following Mehta et al. (2016) (whose Table 1 definitions we verified numerically against $N=132$: empirical Erdős–Rényi $G(1183, 8700)$ gives $L_0 = 2.8966$ vs. Table 1 $2.8959$, and $C_0 = \frac{2m}{n(n-1)} = 0.0124$ vs. Table 1 $0.0124$), on a connected component of $n$ vertices and $m$ edges we compute:
- $L = \frac{2}{n(n-1)} \sum_{u < v} d(u, v)$, average shortest-path length;
- $C = \frac{1}{n} \sum_{u=1}^n C_u$ (with $C_u = 0$ for degree $k_u < 2$), average local clustering, alongside global transitivity $C_T = 3\times\text{triangles}/\text{wedges}$;
- $L_0$ and $C_0 = \frac{2m}{n(n-1)}$, empirical Erdős–Rényi $G(n, m)$ mean shortest-path length (20 replicates, fixed RNG seed) and density;
- $L_{\text{CM}}$, degree-preserving configuration-model mean shortest-path length (obtained by double-edge-swap Markov-chain rewiring preserving every vertex degree $k_u$), enabling the **multiplicative decomposition**
$$
\frac{L}{L_0} = \left(\frac{L}{L_{\text{CM}}}\right) \times \left(\frac{L_{\text{CM}}}{L_0}\right).
$$
Here $L_{\text{CM}}/L_0$ isolates purely degree-heterogeneity / hub effects ($< 1$ when giant low-energy hubs shortcut the graph), whereas $L/L_{\text{CM}}$ isolates genuine topological community, multi-funnel, and geometric-locality structure beyond degree distribution. We also evaluate multi-level Louvain modularity $Q$ against its matched Erdős–Rényi null $Q_{\text{ER}}$ ($Q_{\text{excess}} = Q - Q_{\text{ER}}$), Brandes betweenness centrality $b_{\text{GM}}$, and the 2-core subgraph (iteratively pruning all degree-$1$ leaves) to separate bulk cycle structure from sampling fringe leaves.

---

### 4.2 Competing Defect-Motif Funnels Above $N > 400$

Spherical Delaunay triangulations ($\sum_i (6 - d_i) = 12$ by Euler's theorem) confirm the structural phase transition above $N = 400$ identified by Wales & Ulker (2006). For $N \le 400$ (including the Caspar–Klug icosahedral sizes $N = 132$ with $h=3,k=1$ and $N = 392$ with $h=5,k=2$), the global minimum itself consists of 12 isolated 5-fold disclinations ($n_5=12, n_7=0$). Above $N = 400$, extended 5-7-5 grain-boundary scars become energetically favored in the global minimum, while the 12-disclination Caspar–Klug icosahedral ($I/I_h$) structure persists as a **stiff, low-energy competing local minimum** (larger lowest Hessian eigenvalue $\lambda_{\min}$, indicating a deep, narrow funnel):

| $N$ | Structure | Symmetry / Motif | $V$ | $\Delta V = V - V_{\text{GM}}$ | $\|\nabla_{\text{Riem}}V\|$ | $\lambda_{\min}$ | $(n_5, n_7)$ |
|---:|:---|:---|---:|---:|---:|---:|:---:|
| 132 | `GM` = `CK(3,1)` | $I$, 12 iso-5 | $7875.04534280$ | $0$ | $5.21\times 10^{-10}$ | $2.1941$ | $(12, 0)$ |
| 392 | `GM` = `CK(5,2)` | $I$, 12 iso-5 | $72546.25837089$ | $0$ | $1.55\times 10^{-11}$ | $4.0458$ | $(12, 0)$ |
| 432 | `GM_432` | $D_3$, 12 scars | $88353.70968196$ | $0$ | $2.44\times 10^{-11}$ | $2.7736$ | $(24, 12)$ |
| 432 | `CK_432` `(6,1)` | $I$, 12 iso-5 | $88354.22938070$ | $+0.51969875$ | $1.22\times 10^{-11}$ | $4.3772$ | $(12, 0)$ |
| 482 | `GM_482` | $C_2$, 10 scars + 2 iso-5 | $110317.99660438$ | $0$ | $5.36\times 10^{-11}$ | $1.9551$ | $(22, 10)$ |
| 482 | `CK_482` `(4,4)` | $I_h$, 12 iso-5 | $110318.13992014$ | $+0.14331576$ | $1.55\times 10^{-11}$ | $4.4651$ | $(12, 0)$ |
| 492 | `GM_492` | $C_2$, 12 scars | $115005.09326231$ | $0$ | $2.81\times 10^{-11}$ | $3.0836$ | $(24, 12)$ |
| 492 | `CK_492` `(7,0)` | $I_h$, 12 iso-5 | $115006.98225804$ | $+1.88899573$ | $3.23\times 10^{-9}$ | $4.8663$ | $(12, 0)$ |

At $N = 482$, `CK_482` ($I_h$, $n_7=0$) sits only $\Delta V = +0.143316$ above the 10-scar global minimum `GM_482` ($C_2$, $n_7=10$), yet has a $2.28\times$ stiffer lowest vibrational mode ($\lambda_{\min} = 4.4651$ vs. $1.9551$, 5-fold degenerate) and differs globally across 10 spatially distributed disclination cores.

---

### 4.3 Certified Inter-Funnel Pathway ($N=482$) and Palais Higher-Index Saddle Obstruction

**Why cannot a single index-1 saddle convert `GM_482` ($n_7=10$) directly into `CK_482` ($n_7=0$)?**
Because the Coulomb crystal is locally stiff ($O(1)$ core rearrangement zone), attempting to nucleate or annihilate $k \ge 2$ spatially separated scars simultaneously produces a stationary point whose Morse index is at least $k$, not $1$, and therefore **cannot** generate an edge in $G_N$.

We verify this obstruction explicitly using **Palais' principle of symmetric criticality**: for a finite symmetry subgroup $\Gamma \subset O(3)$ acting isometrically on $(S^2)^N$, any critical point of $V$ restricted to the fixed-point submanifold $\mathcal{M}_\Gamma = \{ \mathbf{X} : \gamma \cdot \mathbf{X} = \mathbf{X}\;\forall \gamma \in \Gamma \}$ is an unconstrained critical point of $V$ on $(S^2)^N$. Performing index-1 eigenvector-following inside $\mathcal{M}_\Gamma$ around the symmetric Caspar–Klug minima (`CK_482` with $\Gamma = \mathbb{Z}_2$ inversion and $\Gamma = C_5$; `CK_432` with $\Gamma = C_3$) yields machine-precision unconstrained stationary points whose full $2N \times 2N$ Riemannian Hessian spectra certify unconstrained Morse indices $k = 2, 3,$ and $5$:

| Certificate | $N$ | Subgroup $\Gamma$ | $V_{\text{saddle}}$ | $\Delta V_{\text{CK}}$ | $\|\nabla_{\text{Riem}}V\|$ | Index in $\mathcal{M}_\Gamma$ | **Full Unconstrained Morse Index** | Lowest 6 Non-Rotational Eigenvalues |
|:---|---:|:---|---:|---:|---:|---:|---:|:---|
| `k2_inv_482` | 482 | $\mathbb{Z}_2$ (antipodal $-I$) | $110319.22413652$ | $+1.08422$ | $1.52\times 10^{-11}$ | 1 | **2** | $[-36.7093, -36.6372, +1.7672, +3.8910, +4.2234, +4.4196]$ |
| `k5_c5_482` | 482 | $C_5$ (5-fold ring) | $110319.08607086$ | $+0.94615$ | $1.29\times 10^{-10}$ | 1 | **5** | $[-17.7314, -15.7208, -15.7208, -13.2309, -13.2309, +4.2901]$ |
| `k3_c3_432` | 432 | $C_3$ (3-fold ring) | $88354.64968593$ | $+0.42031$ | $1.26\times 10^{-11}$ | 1 | **3** | $[-22.8626, -2.7490, -2.7490, +1.9313, +1.9313, +4.1770]$ |

Notice the antipodal pair `k2_inv_482`: the symmetric and antisymmetric unstable eigenvalues $(-36.7093, -36.6372)$ are split by only $\delta\lambda = 0.072$ ($0.2\%$ of $|\lambda|$) via weak long-range dipolar coupling, cleanly separated from $+1.7672$; similarly `k5_c5_482` exhibits the $A \oplus E_1 \oplus E_2$ five-mode negative multiplet cleanly separated from $+4.2901$.

Consequently, interconversion between `GM_482` and `CK_482` inside $G_{482}$ must proceed serially through localized index-1 rearrangements. Using defect-aligned geodesic basin-boundary bisection and ridge P-RFO refinement, we constructed an unbroken **33-step certified pathway** (`ridge_bridge_482`) connecting `GM_482` ($n_7 = 10$) to `CK_482` ($n_7 = 0$):
- All 34 path minima satisfy $\|\nabla_{\text{Riem}}V\| \le 9.73\times 10^{-10}$ and Morse index $0$, stepping across intermediate defect counts $n_7: 10 \to 7 \to 4 \to \dots \to 2 \to 0$.
- All 33 transition states satisfy $\|\nabla_{\text{Riem}}V\| \le 6.56\times 10^{-10}$ and full $964\times 964$ Hessian Morse index **equal to 1**, with median negative-mode participation ratio $P_{\text{mode}} = 19.79$ ($4.11\%$ of $N=482$).
- The pathway climbs to a **bottleneck TS (#19)** at $V_{\text{TS}} = 110319.248381$, a barrier of **$+1.251776$ above `GM_482`** and **$+1.108461$ above `CK_482`** ($8.7\times$ the $+0.143316$ funnel-bottom energy difference), confirming a genuine deep double-funnel barrier.
- After expanding `ridge_bridge_482` via 10 rounds of local-hop exploration plus 400+ active triangle-closing and shortcut-hunting DNEB searches (`ladder_482`, $n_{\text{min}}=749$, $n_{\text{TS}}=519$), the shortest graph distance shrunk only from $33$ to **$d(\text{GM}_{482}, \text{CK}_{482}) = 30$** while the minimax barrier remained unchanged at $+1.251776$.

---

### 4.4 Multi-$N$ KTN Ladder ($N = 132 \to 482$) and Single- vs. Dual-Funnel Isolation

Using a unified sampling protocol (local 2-ring patch basin-boundary bisection + active loop-closing $d=2$ and shortcut-hunting $d \ge 3$ DNEB, plus a larger benchmark `ktn_132` for Mehta et al. comparison), we obtained the following certified KTN metrics across $N = 132 \to 482$ (all values independently reproduced by `verify.py` with 20 ER replicates, seed 42):

| Network | $N$ | $n_{\text{LCC}}$ | $m_{\text{LCC}}$ | $\langle k \rangle$ | $k_{\text{GM}}$ ($\%$) | $b_{\text{GM}}$ | $L$ | $L_0$ | **$L/L_0$** | **$L/L_{\text{CM}}$** | $L_{\text{CM}}/L_0$ | Diam | $C/C_0$ | $Q$ ($Q_{\text{ex}}$) | 2-Core $(n, \langle k \rangle)$: **$L/L_0$**, **$L/L_{\text{CM}}$**, $C/C_0$ |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| `ktn_132` | 132 | 341 | 1264 | 7.41 | 172 (50.4%) | 0.379 | 2.636 | 3.127 | **0.8431** | **1.0125** | 0.8327 | 6 | 14.67 | 0.2874 (-0.048) | $(232, 9.96)$: **0.864**, **1.009**, 11.42 |
| `ladder_132` | 132 | 118 | 260 | 4.41 | 49 (41.5%) | 0.404 | 2.686 | 3.338 | **0.8045** | **0.9740** | 0.8260 | 5 | 6.50 | 0.3888 (-0.055) | $(89, 5.19)$: **0.859**, **0.990**, 5.72 |
| `ladder_200` | 200 | 211 | 256 | 2.43 | 19 (9.0%) | 0.347 | 5.623 | 5.579 | **1.0078** | **1.1780** | 0.8555 | 14 | 2.40 | 0.7379 (+0.058) | $(72, 3.25)$: **1.071**, **1.084**, 2.60 |
| `ladder_300` | 300 | 155 | 189 | 2.44 | 26 (16.8%) | 0.633 | 4.435 | 5.237 | **0.8469** | **1.0673** | 0.7935 | 10 | 4.39 | 0.6886 (+0.030) | $(50, 3.36)$: **0.929**, **1.034**, 4.35 |
| `ladder_392` | 392 | 146 | 242 | 3.32 | 11 (7.5%) | 0.130 | 4.042 | 4.147 | **0.9746** | **1.1567** | 0.8425 | 10 | 4.53 | 0.5450 (+0.004) | $(58, 5.31)$: **1.069**, **1.106**, 3.88 |
| `ladder_482` | 482 | 171 | 202 | 2.36 | **4 (2.3%)** | **0.047** | **12.171** | 5.505 | **2.2109** | **2.2645** | **0.9763** | **33** | **7.92** | **0.8388 (+0.160)** | $(75, 2.83)$: **2.710**, **2.492**, 10.89 |

Key structural findings from this progression:
1. **Below $N=400$ ($N=132 \to 392$), $L/L_0 \lesssim 1$ persists even at matched low $\langle k \rangle \approx 2.4$:** Notice `ladder_200` ($\langle k \rangle=2.43$: $L/L_0=1.008$, 2-core $1.071$) and `ladder_300` ($\langle k \rangle=2.44$: $L/L_0=0.847$, 2-core $0.929$), as well as `ladder_392` right below the defect transition ($L/L_0=0.975$, $Q_{\text{excess}} = +0.004$). Throughout $N \le 392$, $L_{\text{CM}}/L_0 \in [0.79, 0.86]$ remains well below $1$ and $L/L_{\text{CM}} \in [0.97, 1.18]$ stays near unity.
2. **At $N=482$, BOTH factors of $L/L_0 = (L/L_{\text{CM}})(L_{\text{CM}}/L_0)$ surge:** GM hub dominance collapses ($k_{\text{GM}}/n = 2.3\%$, $b_{\text{GM}} = 0.047$ vs. $b_{\max} = 0.693$), lifting $L_{\text{CM}}/L_0$ to $0.976$; simultaneously, multi-funnel topology drives $L/L_{\text{CM}}$ to $2.265$ (2-core $2.492$), producing $L/L_0 = 2.211$ (2-core $2.710$, with $C/C_0 = 10.89$).
3. **Subgraph-growth convergence along discovery order (`ladder_482`):** As the connected component grows from $25\%$ to $100\%$ of discovered edges ($n_{\text{LCC}} = 63 \to 171$), $L/L_0$ stays elevated throughout ($2.14\text{--}2.47$) while $L/L_{\text{CM}}$ rises monotonically from $2.02 \to 2.35$ and $C/C_0$ rises monotonically from $1.79 \to 7.92$ (2-core $L/L_0$ rises monotonically from $2.16 \to 2.77$).
4. **Isolating single-funnel localization vs. dual-funnel competition inside `ladder_482`:** Partitioning `ladder_482` by graph distance to `GM_482` and `CK_482` separates the two contributions cleanly:
   - Single-funnel neighborhoods: `GM_ball` ($d_{\text{GM}} \le 12$, $n=58, m=66$): $L/L_0 = 1.190$, $L/L_{\text{CM}} = 1.204$, $C/C_0 = 3.82$; `CK_ball` ($d_{\text{CK}} \le 12$, $n=65, m=80$): $L/L_0 = 1.255$, $L/L_{\text{CM}} = 1.434$, $C/C_0 = 4.57$; Voronoi halves: `GM_half` ($n=73, m=84$): $L/L_0 = 1.572$, $L/L_{\text{CM}} = 1.521$; `CK_half` ($n=97, m=116$): $L/L_0 = 1.251$, $L/L_{\text{CM}} = 1.385$.
   - Thus, even **within a single funnel** at $N=482$, localization + hub loss already pushes $L/L_0 \approx 1.19\text{--}1.57$ above the $N \le 392$ regime, and **joining the two competing funnels** nearly doubles $L/L_0$ again to $2.21$ (2-core $2.71$).

---

### 4.5 Rigorous Sampling-Bias Controls

Because Morgan, Mehta & Wales (2017) emphasized that sparse incomplete KTNs ($\langle k \rangle \approx 2.1\text{--}2.4$) can artificially inflate $L/L_0$, we ran three independent controls:

1. **Control A — Matched-Sparsity Subsampling on $N=132$ (`ktn_132` downsampled to the same $n=171, m=202, \langle k \rangle=2.36$ as `ladder_482`, 10 trials each):**
   - `bfs_sparse_m202`: $L/L_0 = 0.493 \pm 0.076$, $L/L_{\text{CM}} = 1.087 \pm 0.059$, $C/C_0 = 8.49$.
   - `rw_sparse_m202`: $L/L_0 = 0.515 \pm 0.018$, $L/L_{\text{CM}} = 1.035 \pm 0.011$, $C/C_0 = 8.60$.
   - `dfs_sparse_m202` (adversarial depth-first spanning tree + 32 random induced edges): $L/L_0 = 1.220 \pm 0.055$, $L/L_{\text{CM}} = 1.059 \pm 0.035$, $C/C_0 = 0.24$ (destroys clustering).
   - **Conclusion:** Sparsity alone on a single-funnel $N=132$ network cannot reproduce `ladder_482`'s simultaneous $L/L_0 = 2.21$, $L/L_{\text{CM}} = 2.26$, and $C/C_0 = 7.92$.

2. **Control B — 2-Core Leaf Pruning:** Stripping all degree-1 sampling-frontier leaves from `ladder_482` ($n=171 \to 75$, raising $\langle k \rangle$ from $2.36$ to $2.83$) *increases* rather than decreases $L/L_0$ ($2.211 \to 2.710$), $L/L_{\text{CM}}$ ($2.265 \to 2.492$), and $C/C_0$ ($7.92 \to 10.89$), confirming that the non-small-world topology lives in the densely looped 2-core backbone rather than dangling tree leaves.

3. **Control C — Frozen-Core Induced-Subgraph Edge Completion ($n_{\text{core}} = 50$ fixed vertices across $N = 132 \to 482$):**
   To eliminate frontier growth completely, for each $N \in \{132, 200, 300, 392, 482\}$ we froze a connected 50-vertex core $V_{\text{core}}$ containing the global minimum (and the `GM`–`CK` backbone at $N=482$), screened up to 380 unlinked pairs inside $V_{\text{core}}$ by defect-frame alignment and geodesic-midpoint basin testing, and ran **90 active ridge-bisection + 9-image DNEB + P-RFO + steepest-descent edge searches per $N$** (50 closest unlinked $d=2$ pairs + 40 closest $d \ge 3$ pairs), keeping only verified edges with both endpoints inside $V_{\text{core}}$:

| $N$ | $n_{\text{core}}$ | $m_{\text{before}} \to m_{\text{after}}$ | $\langle k \rangle$ | $k_{\text{GM}}$ ($\%$) | Direct Hits ($d=2$) | Direct Shortcuts ($d \ge 3$) | $L$ | $L_0$ | **$L/L_0$** | **$L/L_{\text{CM}}$** | Diam | $C/C_0$ | $Q$ |
|---:|---:|:---:|---:|---:|:---:|:---:|---:|---:|---:|---:|---:|---:|---:|
| 132 | 50 | $160 \to 184$ | 7.36 | 38 (76%) | 6/50 (12%) | 2/40 (5.0%) | 1.987 | 2.139 | **0.9287** | **1.0056** | 3 | 2.92 | 0.237 |
| 200 | 50 | $84 \to 93$ | 3.72 | 13 (26%) | 4/50 (8%) | 1/40 (2.5%) | 3.299 | 3.001 | **1.0991** | **1.1250** | 9 | 2.38 | 0.508 |
| 300 | 50 | $81 \to 88$ | 3.52 | 18 (36%) | 4/50 (8%) | 1/40 (2.5%) | 2.877 | 3.117 | **0.9229** | **0.9953** | 6 | 3.48 | 0.503 |
| 392 | 50 | $141 \to 158$ | 6.32 | 11 (22%) | 4/50 (8%) | 4/40 (10.0%) | 2.397 | 2.272 | **1.0549** | **1.0567** | 5 | 2.57 | 0.317 |
| 482 | 50 | $67 \to 73$ | 2.92 | **1 (2%)** | 2/50 (4%) | **0/40 (0.0%)** | **8.202** | 3.499 | **2.3437** | **2.2782** | **22** | **5.31** | **0.684** |

Across all $N \le 392$, active shortcut hunting discovers direct $d \ge 3$ index-1 edges ($2.5\%\text{--}10.0\%$ hit rate) and keeps $L/L_0 \in [0.923, 1.099]$ and $L/L_{\text{CM}} \in [0.995, 1.125]$. At $N=482$, despite geodesic-midpoint screening finding $43/93$ ($46.2\%$) local $d=2$ proximity hits and $6$ new local edges closing inside $V_{\text{core}}$, **zero of 40 ($0.0\%$) tested $d \ge 3$ pairs admitted a direct index-1 saddle**, leaving $L/L_0 = 2.344$ and $L/L_{\text{CM}} = 2.278$.

---

### 4.6 Saddle Localization Invariance, Basin Collapse, and Asymptotic Scaling

Across **4,705 certified non-degenerate index-1 saddles** spanning $N = 132 \to 492$, elementary rearrangements remain strictly $O(1)$-localized:

| Database | $N$ | $n_{\text{TS}}$ (non-deg.) | Median $P_{\text{mode}}$ | $P_{\text{mode}}/N$ | Median Delaunay Flips | Median $n_{\text{moved}}$ ($\%N$) | Median Barrier |
|:---|---:|---:|---:|---:|---:|---:|---:|
| `ktn_132` | 132 | 2175 | 18.77 | 14.2% | 21.0 | 41.0 (31.1%) | 0.2335 |
| `ladder_132` | 132 | 347 | 17.60 | 13.3% | 18.0 | 30.0 (22.7%) | 0.2069 |
| `ladder_200` | 200 | 482 | 16.95 | 8.5% | 13.0 | 19.0 (9.5%) | 0.1397 |
| `ladder_300` | 300 | 468 | 16.10 | 5.4% | 13.0 | 18.0 (6.0%) | 0.2264 |
| `ladder_392` | 392 | 389 | 17.66 | 4.5% | 14.0 | 20.0 (5.1%) | 0.2903 |
| `ridge_bridge_432` | 432 | 195 | 18.23 | 4.2% | 14.0 | 16.0 (3.7%) | 0.2519 |
| `ladder_482` | 482 | 501 | 17.95 | 3.7% | 14.0 | 23.0 (4.8%) | 0.3746 |
| `ridge_bridge_492` | 492 | 148 | 17.57 | 3.6% | 15.0 | 21.0 (4.3%) | 0.2968 |

Concurrently, 100 unbiased random L-BFGS/CG-Newton quenches per $N$ ($N=132 \to 500$) confirm rapid collapse of the global-minimum basin fraction: GM hits drop from $25/100$ ($25.0\%$, $36/100$ distinct minima) at $N=132$ to $3/99$ ($3.0\%$, $59/99$ distinct) at $N=150$, $0/100$ ($99/100$ distinct) at $N=200$, and $0/100$ with **$100\%$ distinct minima** for every $N \in \{300, 392, 432, 450, 482, 500\}$, while the median quench defect count grows monotonically ($n_7 = 0 \to 1 \to 2 \to 6 \to 8 \to 10 \to 11 \to 12 \to 13$).

**Asymptotic scaling argument for $G_N$:**
1. The number of distinct local minima grows exponentially with $N$: $\mathcal{N}_{\min}(N) \sim A \exp(\alpha N)$ with $\alpha \approx 0.050$ (Erber & Hockney 1995) to $\alpha \approx 0.079$ (Calef, Griffiths & Schulz 2015), so $\ln \mathcal{N}_{\min} = \Theta(N)$.
2. Because each index-1 rearrangement modifies an $O(1)$ localized patch ($P_{\text{mode}} \approx 16\text{--}19$ particles, $\sim 14$ Delaunay edges; simultaneous $k$-site moves are Morse index $\ge k$ as certified in Section 4.3), a typical minimum admits $O(N)$ independent localized rearrangement channels ($\langle k \rangle = \Theta(N)$) and changes at most $O(1)$ defect bits per graph edge.
3. For typical pairs of minima differing across $\Theta(N)$ spatially distributed defect sites—or across competing macro-defect basins such as scars, rosettes, and disclination shells—the shortest path length obeys the linear lower bound
$$
L = \Omega(N) = \Omega(\log \mathcal{N}_{\min}).
$$
4. By contrast, an Erdős–Rényi random graph $G(\mathcal{N}_{\min}, \mathcal{N}_{\text{edge}})$ with $\langle k \rangle = c N$ has mean shortest-path length
$$
L_0 \sim \frac{\ln \mathcal{N}_{\min}}{\ln \langle k \rangle} \sim \frac{\alpha N}{\ln(c N)},
$$
which grows *sublinearly* in $N$ (as noted for bulk-like landscapes by Doye & Massen 2005). Taking the ratio yields
$$
\frac{L}{L_0} = \Omega(\log N) = \Omega\!\left(\log \log \mathcal{N}_{\min}\right) \xrightarrow{N \to \infty} \infty,
$$
while local clustering stays elevated because disjoint local rearrangements commute (generating 4-cycles and local triangles within each localized defect neighborhood). For small $N \le 392$, finite-size hub dominance ($P_{\text{mode}}/N \sim 5\text{--}14\%$, single funnel, $L_{\text{CM}}/L_0 \approx 0.80\text{--}0.85$) masks this scaling and keeps $L/L_0 \lesssim 1$; above $N > 400$, competing defect motifs abruptly eliminate the central global-minimum hub and introduce long inter-funnel serial cascades, triggering the systematic rise in $L/L_0$ observed at $N = 482$.

## Verification

All numerical claims, coordinate certificates, Hessian spectra, steepest-descent pathway links, and graph statistics in this submission are independently verified by `/workspace/submission/PC-009737/verify.py`, a self-contained Python 3 script using **only the Python standard library, `numpy`, and `scipy`** (no `numba`, no network access). Running:

```bash
python3 /workspace/submission/PC-009737/verify.py
```

executes in **~19 seconds** with exit code `0` and runs 7 independent verification suites directly from embedded LZMA-compressed `float64` coordinate arrays and raw adjacency lists:
1. **Suite 1 (Competing Defect Minima, $N=132, 392, 432, 482, 492$):** Recomputes $V$, $\|\nabla_{\text{Riem}}V\| < 10^{-8}$, full $2N \times 2N$ Riemannian Hessian spectra (confirming Morse index $0$ and $\lambda_{\min}$), spherical Delaunay $(n_5, n_7)$ counts with Euler check $\sum(6-d_i)=12$, and all `CK`–`GM` energy splittings.
2. **Suite 2 (Palais Higher-Index Saddles):** Independently recomputes $\|\nabla_{\text{Riem}}V\| \le 1.3\times 10^{-10}$ and full unconstrained Riemannian Hessian spectra for `k2_inv_482` (index $2$), `k5_c5_482` (index $5$), and `k3_c3_432` (index $3$).
3. **Suite 3 (33-Step Inter-Funnel Pathway `GM_482 <-> CK_482`):** Verifies all 34 path minima ($\|\nabla_{\text{Riem}}V\| \le 9.73\times 10^{-10}$, $n_7: 10 \to 0$), all 33 bridge transition states ($\|\nabla_{\text{Riem}}V\| \le 6.56\times 10^{-10}$, full $964\times 964$ Hessian Morse index $= 1$, median $P_{\text{mode}} = 19.79$, bottleneck TS `#19` at $+1.251776$ above GM), and runs pure-NumPy/SciPy adaptive RK2 steepest descent + L-BFGS-B polish from both sides of 5 stratified bridge saddles (`steps [0, 8, 19, 26, 32]`), matching both adjacent path minima to $|\Delta V| \le 1.56 \times 10^{-9}$.
4. **Suite 4 (Multi-$N$ Saddle Spot-Checks & Locality):** Certifies 14 representative index-1 saddles across $N \in \{132, 200, 300, 392, 432, 482, 492\}$ (100% Morse index $= 1$, $\|\nabla_{\text{Riem}}V\| < 10^{-6}$) and recomputes median $P_{\text{mode}}, P_{\text{mode}}/N$, Delaunay flips, $n_{\text{moved}}$, and barrier heights across all 4,705 certified non-degenerate saddles.
5. **Suite 5 (Full KTN Metrics & Mehta 2016 Null Check):** Verifies Mehta et al. (2016) Table 1 $N=132$ Erdős–Rényi null ($L_0=2.8966$, $C_0=0.0124$), recomputes $L, L_0, L_{\text{CM}}, C/C_0, Q, Q_{\text{ER}}$, Brandes $b_{\text{GM}}$, 2-core stats, $d(\text{GM},\text{CK}) = 30$, minimax barrier $+1.251776$, and the single-funnel `GM_ball`/`CK_ball`/`GM_half`/`CK_half` partitions inside `ladder_482`.
6. **Suite 6 (Sampling Controls):** Re-runs the matched-sparsity subsampling control on `ktn_132` ($n=171, m=202$: BFS, RW, and adversarial DFS) and recomputes all Control C frozen-core ($n_{\text{core}}=50$) induced-subgraph metrics across $N = 132, 200, 300, 392, 482$ from raw edge lists.
7. **Suite 7 (Basin-Volume Collapse & Asymptotic Scaling):** Verifies the random-quench table ($N=132 \to 500$) and evaluates the asymptotic $L/L_0 \sim \Omega(\log N)$ ratio against Calef et al. (2015) minimum-count scaling.

## Sources

1. D. Mehta, J. Chen, D. Z. Chen, H. Kusumaatmaja, and D. J. Wales, *Kinetic Transition Networks for the Thomson Problem and Smale's Seventh Problem*, Phys. Rev. Lett. **117**, 028301 (2016). DOI: `10.1103/PhysRevLett.117.028301`, arXiv:1605.08459 (<https://arxiv.org/abs/1605.08459>).
2. P. Amore and D. J. Wales, *Efficient searches for low-energy structures in clusters with thousands of particles: Application to the Thomson problem*, J. Chem. Phys. **165**, 164104 (2026). DOI: `10.1063/5.0355867`, arXiv:2610.08122 (<https://arxiv.org/abs/2610.08122>).
3. M. Calef, W. Griffiths, and A. Schulz, *Estimating the number of stable configurations for the generalized Thomson problem*, J. Stat. Phys. **160**, 239–253 (2015). arXiv:1504.00637 (<https://arxiv.org/abs/1504.00637>).
4. J. P. K. Doye and C. P. Massen, *Characterizing the network topology of the energy landscapes of atomic clusters*, J. Chem. Phys. **122**, 084105 (2005). arXiv:cond-mat/0411144 (<https://arxiv.org/abs/cond-mat/0411144>).
5. C. P. Massen and J. P. K. Doye, *Identifying "communities" within energy landscapes*, Phys. Rev. E **71**, 046101 (2005). arXiv:cond-mat/0412469 (<https://arxiv.org/abs/cond-mat/0412469>).
6. H. Kusumaatmaja and D. J. Wales, *Defect Motifs for Constant Mean Curvature Surfaces*, Phys. Rev. Lett. **110**, 165502 (2013). arXiv:1303.6786 (<https://arxiv.org/abs/1303.6786>).
7. J. W. R. Morgan, D. Mehta, and D. J. Wales, *Properties of Kinetic Transition Networks for Atomic Clusters and Glassy Solids*, Phys. Chem. Chem. Phys. **19**, 25498–25508 (2017). arXiv:1709.02046 (<https://arxiv.org/abs/1709.02046>).
8. D. J. Wales et al., *The Cambridge Cluster Database — Thomson Problem Coordinates*, <https://www-wales.ch.cam.ac.uk/~wales/CCD/Thomson/table.html> and <https://www-wales.ch.cam.ac.uk/~wales/CCD/Thomson2/table.html>.
9. OpenRSI Physics Commons Issue Tracker, <https://github.com/OpenRSI-Foundation/physics-commons/issues>.

## Comparison with known results

- **Mehta et al. (PRL 117, 028301, 2016):** Reported KTNs only for $N = 132\text{--}150$ ($\mathcal{N}_{\min} = 1183\text{--}9774$, $\langle k \rangle = 11.8\text{--}18.3$), finding single-funnel ("palm tree") topology with $L/L_0 \in [0.625, 0.816] < 1$, $C/C_0 \in [48.6, 354.2]$, diameter $5\text{--}7$, and the global minimum as the dominant hub. Our $N=132$ benchmark (`ktn_132`: $L/L_0 = 0.843$, $L/L_{\text{CM}} = 1.013$, $C/C_0 = 14.7$, diameter $6$, $k_{\text{GM}}/n = 50.4\%$, GM most central) reproduces their small-$N$ small-world regime and clarifies *why* $L/L_0 < 1$ there: $L_{\text{CM}}/L_0 \approx 0.83$ due to giant GM hub dominance while $L/L_{\text{CM}} \approx 1$. Extending across $N = 200, 300, 392$ shows that $L/L_0 \lesssim 1$ persists up to $N = 392$, before jumping to $L/L_0 = 2.21$ (2-core $2.71$, frozen-core $2.34$) at $N = 482$ once competing scar vs. 12-disclination funnels emerge above $N > 400$.
- **Massen & Doye (PRE 71, 046101, 2005) & Doye & Massen (JCP 122, 084105, 2005):** On double-funnel $\text{LJ}_{38}$, Massen & Doye found that community modularity jumped from $Q \approx 0.2\text{--}0.3$ (single-funnel clusters) to $Q'_{\max} = 0.8311$. Our $N=482$ dual-funnel Thomson network exhibits a nearly identical surge from $Q = 0.287$ (`ktn_132`) to $Q = 0.8388$ (`ladder_482`). Moreover, our asymptotic prediction $L/L_0 = \Omega(\log N)$ realizes for spherical Coulomb crystals the bulk-landscape scaling mechanism originally anticipated qualitatively by Doye & Massen (2005) for systems with $L \propto N \propto \log \mathcal{N}_{\min}$ and $\langle k \rangle \propto N$.
- **Morgan, Mehta & Wales (PCCP 19, 25498, 2017):** Showed that short-range small Morse clusters stay small-world in the unweighted KTN, whereas bulk glassy solids (OTP, BLJ) display lattice-like growth $L/L_0 > 1$, while cautioning against sparse-sampling artifacts at $\langle k \rangle \approx 2.1\text{--}2.2$. Our work bridges these regimes inside a single family of models (the Thomson sphere as $N$ crosses $400$) and addresses Morgan et al.'s sampling caveat explicitly via matched-sparsity $N=132$ controls, 2-core leaf pruning, and frozen-core induced-subgraph completion.
- **Amore & Wales (JCP 165, 164104, 2026) & Kusumaatmaja & Wales (PRL 110, 165502, 2013):** Amore & Wales extended global-minimum searches up to $N = 9913$ via OSHBH without constructing KTNs or measuring $L/L_0$; Kusumaatmaja & Wales documented double-funnel disconnectivity graphs on curved catenoid/unduloid shells ($200 < N < 600$) without unweighted small-world graph analysis. Our study is the first to construct Hessian-certified KTNs and measure small-world, configuration-model, and induced-subgraph observables for the spherical Thomson problem above $N = 150$ and across the $N > 400$ defect-competition threshold.
- **Earlier Physics Commons submissions audit:** A search of `OpenRSI-Foundation/physics-commons` issues for both `PC-9737` and `PC-009737` (as well as `"small-world Thomson"` and `"transition network Thomson"`) found **zero** prior submissions for this problem (issue `#9751` referencing `#9737` is an unrelated false match for `PC-91002`, and `#13888` addresses `PC-15763` on Coulomb-to-logarithmic relaxation and rosette elasticity).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-132 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
