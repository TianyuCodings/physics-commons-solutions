# PC-1672: When does fixing the graph approximate Thiemann’s Euclidean constraint?

# PC-001672: Regime of Validity of Graph-Preserving Approximations to Thiemann's Euclidean Constraint

## Result

We determine the regime of validity—and the structural obstructions—for approximating Thiemann's symmetric graph-changing Euclidean scalar constraint $\hat{C}_s^{\mathrm{gc}}$ (as formulated and implemented by Guedes, Mena Marugán, Müller, and Vidotto, *Phys. Rev. D* **112**, 026024, 2025; `arXiv:2412.20272`) by a graph-preserving constraint $\hat{C}_s^{\mathrm{gp}}$ on 4-valent spin networks, and evaluate the open renormalization-flow coupling structure of Assanioussi and Zeiß (`arXiv:2608.31152`, 2026).

### Summary of the Regime of Validity

For a 4-valent node with equal incident spins $j$, a graph-preserving constraint reproduces the graph-changing dynamical shift $\Delta\mathcal{O}(N) \equiv \langle \hat{\mathcal{O}}(N)\rangle - \langle \hat{\mathcal{O}}(0)\rangle$ of geometric observables ($\hat{V}$, $\operatorname{Var}(\hat{V})$, link areas $\hat{A}_e$, and dihedral cosines $\cos\hat{\theta}_{ab}$) to controlled relative accuracy $\epsilon \ll 1$ **if and only if** all four conditions hold simultaneously:

1. **Zero $O(N)$ classical drift (graph-preserving state restriction)**: The initial state must have vanishing graph-preserving expectation values $\langle \hat{C}_s^{\mathrm{gp}}\rangle = 0$ and $\langle i[\hat{C}_s^{\mathrm{gp}},\hat{\mathcal{O}}]\rangle = 0$ (satisfied by fixed-graph spin-network basis states and real symmetric volume/Livine–Speziale intertwiners, but violated by generic curved complexifier coherent states with $F \neq 0$).
2. **Complete loop topology**: All 6 minimal loop locations $\ell \in \{1,\dots,6\}$ at the 4-valent node must be present on the fixed graph (missing loops immediately produce an $O(1)$ deficit, e.g., $1/2$ or $1/18$ in Guedes et al.'s 2-loop ladder).
3. **Orthogonal or soft bridging loops at $O(N^2)$**: On each loop $\ell$ bridging inner legs $(a,b)$ with spectator spins $(I_a,I_b)$ and bridging spin $\varepsilon$, the angular correlation factor must satisfy $|\cos\Theta_{a,\varepsilon}\cos\Theta_{b,\varepsilon}| < \epsilon$ (achievable on an extended fixed graph with soft bridging edges $\varepsilon \ll j$, where $1 - R_{+-} = \frac{\varepsilon(\varepsilon+1)}{4j(j+1)} = O(\varepsilon^2/j^2)$, or nearly orthogonal junctions, but **never** on a closed homogeneous 4-simplex boundary $K_5$, where $R_{K_5} = 8/9$ identically for all $j \in \frac{1}{2}\mathbb{N}^+$).
4. **Ultra-short perturbative lapse**: The lapse must lie deep inside the $O(N^2)$ window $N \ll N_{\mathrm{pert}}\sqrt{\epsilon} \sim j^{-1/2}\sqrt{\epsilon}$, because at $O(N^4)$ ($N \sim j^{-1/2}$) fixed-graph interference produces an irreducible $\ge 12.5\%$ ($9/8$) excess even in the optimal limit $j \to \infty$, $\varepsilon/j \to 0$.

For the *total* volume $\langle\hat{V}(N)\rangle/V_0$ (rather than the dynamical change $\Delta V$) on spin-network states with zero $O(N)$ drift, the relative difference $|\langle\hat{V}(N)\rangle_{\mathrm{gp}} - \langle\hat{V}(N)\rangle_{\mathrm{gc}}|/V_0 \sim |1-R|\,N^2/j$ vanishes as $O(j^{-2})$ at $N \sim N_{\mathrm{pert}} \sim j^{-1/2}$ solely because the dynamical change itself shrinks as $|\Delta V|/V_0 \sim O(j^{-1}N^2)$ (and $|\Delta A|/A_0 \sim O(j^{-3}N^2)$, $|\Delta\cos\theta| \sim O(j^{-1}N^2)$).

Outside this ultra-short-lapse, zero-drift, extended-graph regime, **no fixed-graph approximation reproduces $\hat{C}_s^{\mathrm{gc}}$ to controlled accuracy**, as established by four main theorems:

- **Theorem 1 (Exact Loop Factorization & All-Spin $O(N^2)$ Ratio Law — proved analytically, verified on 3,784 rational tuples and to $1.39\times 10^{-16}$ against `Coef4valJ1+J4`)**:
  Every normalized 4-valent single-loop matrix element factorizes into a universal 6j loop factor $F$ times a core vertex amplitude $\mathcal{M}_{\mathrm{core}}^{(\ell)}$ independent of $(\varepsilon,\gamma,I_a,I_b)$. Summing over final bridging spins $\gamma = \varepsilon \pm \frac{1}{2}$ gives the exact finite-spin ratio between graph-preserving and graph-changing $O(N^2)$ transition probabilities in every channel $(\Delta a, \Delta b) \in \{\pm\frac{1}{2}\}^2$:
  $$R_{\Delta a,\Delta b}(a,b,I_a,I_b,\varepsilon) = \frac{\sum_{\gamma=\varepsilon\pm 1/2}|F_{\mathrm{gp}}(\gamma)|^2}{|F_{\mathrm{gc}}|^2} = 1 + (\operatorname{sgn}\Delta a\cdot\operatorname{sgn}\Delta b)\,\frac{X_a X_b}{4\,\tilde{a}_{\Delta a}\tilde{b}_{\Delta b}\,C(\varepsilon)},$$
  where $C(x) \equiv x(x+1)$, $X_a \equiv C(a)+C(\varepsilon)-C(I_a) = -2\langle\vec{J}_a\cdot\vec{J}_\varepsilon\rangle$, and $\tilde{x}_{+1/2}=x+1$, $\tilde{x}_{-1/2}=x$. For equal incident spins ($j_1=j_2=j_3=j_4=j$), same-sign channels vanish identically ($\text{frac}_{\mathrm{opp}} = 1$, verified $j=1\dots 5$; nonzero $0.14878$ for asymmetric spins $(1,2,3,2)$). Consequences:
  - *Complete analytical account of Guedes et al. (PRD 2025)*: bubble graph gives $R_{+-}=0$ (exact eigenstate); 2-loop ladder gives $c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}} = 1/2$ ($i=0$) and $\frac{1}{6}\times\frac{1}{3} = 1/18 \approx 0.055556$ ($i=1$, accounting for their reported near-order-of-magnitude deviation); canonicalized 2-loop diamond ($i=0$) gives $\frac{1}{2}\times\frac{4}{3} = 2/3$ (correcting a non-canonicalized disjoint-loop Hermiticity bug in `GC_canonicalLQG.nb` that gave `norm_err = 1.117` and $c_2 = -2.818406$ instead of $-3.757874$).
  - *Exact all-$j$ closed-graph deficit on $K_5$ (4-simplex boundary)*: On homogeneous $K_5$ with all 10 edges at spin $j$ and $S_4$-symmetric (e.g., Livine–Speziale regular tetrahedron) neighbor intertwiners, $SU(2)$ closure forces $\langle C(I_a)\rangle = \frac{4}{3}C(j)$ identically, yielding a spin-independent $11.1\%$ deficit:
    $$R_{+-}^{(K_5,\mathrm{reg})}(j) = 1 - \left(\frac{2 - 4/3}{2}\right)^2 = \frac{8}{9} \approx 0.888889 \qquad \forall\, j \in \tfrac{1}{2}\mathbb{N}^+.$$
- **Theorem 2 (Universal $O(N^4)$ No-Go Bound & Closed $K_5$ Constructive Interference — single-loop bound proved analytically; $K_5$ 4th-order & Krylov unitary evolution computed numerically)**:
  Even on an extended fixed graph tuned to $R \to 1$ ($j \to \infty$, $\varepsilon/j \to 0$), two consecutive actions of $\hat{C}_s$ on a single loop satisfy the universal asymptotic ratio (for both return and double-step channels, any integer $\varepsilon \ge 1$):
  $$\lim_{j\to\infty} \frac{\text{GP 2-step}}{\text{GC 2-step}} = \frac{9}{8} + \frac{3}{8(2\varepsilon-1)(2\varepsilon+3)} \ge \frac{9}{8} = 1.125$$
  (verified at $j=200$: $1.20000$ at $\varepsilon=1$, $1.14286$ at $\varepsilon=2$, $1.12821$ at $\varepsilon=5$, $1.12523$ at $\varepsilon=20$). Furthermore, on the closed 4-valent $K_5$ graph, the 24 ordered pairs of adjacent loops sharing a central leg are mutually orthogonal depth-2 graphs in $\hat{C}_s^{\mathrm{gc}}$ but interfere constructively on the fixed graph (`adj_shared / (R^2 * GC)` $= 1.3252$–$1.3411$ at $j=1/2$ and $1.5684$ at $j=1$, pushing $c_4^{\mathrm{gp}}/c_4^{\mathrm{gc}} = +1.3763$ and $\langle\hat{C}_s^4\rangle_{\mathrm{gp}}/\langle\hat{C}_s^4\rangle_{\mathrm{gc}} = 1.0011$ vs $R^2 = 0.7903$). Extending Guedes et al. at $j=1/2$ to 6th order and Krylov unitary evolution ($K=4$) yields $c_4^{\mathrm{gc}} = +21.737429$, $c_6^{\mathrm{gc}} = -44.915625$, and $\langle\hat{V}(N)\rangle_{\mathrm{gc}}/V_{\mathrm{scale}} = 0.6475, 0.4060, 0.2749$ at $N = 0.20, 0.35, 0.50$ (strictly positive, correcting the zero-crossing artifact at $|N|\approx 0.386$ of the 2nd-order truncation), versus $0.6832, 0.4746, 0.3308$ on $K_5$-GP ($i_0=0, i_{\mathrm{nb}}=1$).
- **Theorem 3 (Exact $\mathbb{Z}_2$ Loop-Parity Obstruction on Fixed-Graph Semiclassical Coherent States — proved analytically; finite-depth leakage computed numerically)**:
  Defining the created-loop parity $\mathcal{P}_{\mathrm{loop}} \equiv (-1)^{\sum_{\ell\notin\Gamma} 2\varepsilon_\ell}$, we have $\{\hat{C}_s^{\mathrm{gc}}, \mathcal{P}_{\mathrm{loop}}\} = 0$ and $[\hat{\mathcal{O}}, \mathcal{P}_{\mathrm{loop}}] = 0$ for every graph-preserving observable $\hat{\mathcal{O}}$. Consequently, on **any** fixed-graph state $|\Psi_\Gamma\rangle \in \mathcal{H}_\Gamma$—including all large-$j$ curved complexifier coherent states—$\langle\hat{C}_s^{\mathrm{gc}}\rangle = 0$ and **all odd $N$-derivatives** $\left.\frac{d^{2r+1}}{dN^{2r+1}}\langle\hat{\mathcal{O}}(N)\rangle_{\mathrm{gc}}\right|_{N=0} = 0$ vanish identically, whereas $\hat{C}_s^{\mathrm{gp}}$ generates nonzero $O(N)$ classical drift (verified on a holonomy-peaked wavepacket at $j_0=2, \varepsilon_0=1.5, \sigma=0.9$: $\langle\hat{C}_s^{\mathrm{gp}}\rangle = +1.0216, +1.4448$ at $\phi = \pi/4, \pi/2$ and $d\langle\hat{V}\rangle_{\mathrm{gp}}/dN|_0 = +0.0862, +0.0591, -0.0061$ at $\phi = 0, \pi/4, \pi/2$). Dressing the coherent state with one inner loop restores the $O(N)$ expectation on that loop, but $74.22\%$–$84.56\%$ of $\|\hat{C}_s^{\mathrm{gc}}|\Psi\rangle\|^2$ still leaks into orthogonal depth-2 graphs.
- **Theorem 4 (Exact First-Betti-Number Block-Decoupling in Assanioussi & Zeiß `arXiv:2608.31152` — proved analytically for all $(n,p)$; explicit refinement maps & RG step ratios computed numerically)**:
  Because every coarse-graining projection $\mathcal{I}_{n,p}$ preserves the first Betti number $L$, every iterative coarse-graining map $\mathcal{C}_k$, polar partial isometry $\mathcal{U}_k$, and isometric refinement map $\mathcal{E}_{k,m} = \mathcal{U}_m \mathcal{U}_k^*$ commutes strictly with the loop-number operator: $[\mathcal{E}_{k,m}, \hat{L}] = 0$. Therefore, in the Hamiltonian renormalization flow of `arXiv:2608.31152`, the $|\Delta L| = 1$ Euclidean graph-changing sector ($\lambda_E^+\check{H}_E^+ + \lambda_E^-\check{H}_E^-$) is **strictly orthogonal** to all $\Delta L = 0$ graph-preserving terms ($\check{V}, \check{H}_R, \check{H}_E^{o(i)}, \check{H}_L^o$) and to all even-$\Delta L$ Lorentzian terms ($\check{H}_L^\pm$) at every RG iteration $r$: coarse-graining cannot absorb graph-changing operators into graph-preserving couplings. Explicit construction of $\mathcal{E}_{1,2}^{(L=2)}$ in exact $SU(2)$ ($j\le 1, p=3$, isometry error $4.44\times 10^{-16}$) and multi-level $n=1\to 2\to 3$ Eulerian non-degenerate ($w_v\ge 4$) $U(1)$ models ($p=4$, $L=2\dots 5$, $[\mathcal{E},\hat{L}]=0$, cross-sector leakage $= 0$) further shows that the graph-changing coupling remains $O(1)$–relevant across $n=3\to 1$ ($\lambda_{\mathrm{gc}}(3\to 1) = 1.091$–$1.782$ under uniform vertex weights and $1.964$–$4.822$ under $8/E(v)$-like weights) rather than flowing to zero.

## Claim

`partial result`

This submission rigorously resolves the regime of validity and key obstructions for Thiemann's symmetric 4-valent Euclidean constraint (Theorems 1–3) and proves exact Betti-number block-decoupling plus evaluates concrete multi-level RG steps in the Assanioussi–Zeiß coarse-graining framework (Theorem 4). It is classified as a `partial result` rather than a full solution because four natural extensions remain open: (i) infinite-depth graph-coherent superpositions (condensates spanning arbitrarily nested inner loops across all 6 locations), (ii) nodes of valence $v \ge 5$, (iii) the full Lorentzian constraint $\hat{H}_L$ (which involves commutators of $\hat{H}_E$ with $\hat{V}$), and (iv) the asymptotic $n \to \infty$ non-perturbative $SU(2)$ RG fixed point of `arXiv:2608.31152`.

## Which open part

This addresses the exact open questions left by both source lines of PC-001672:

1. **Guedes, Mena Marugán, Müller, and Vidotto (*Phys. Rev. D* 112, 026024, 2025; `arXiv:2412.20272` & companion `arXiv:2412.20257`)** computed volume evolution only on two spin-$1/2$ 4-valent states ($j_1=j_2=j_3=j_4=1/2$, $i=0,1$) up to 2nd order in $N$ for the full graph-changing operator `Const4` (due to a Mathematica runtime bottleneck of $\sim 169\text{ s}$ per step at $j=1/2$ and $\sim 6544\text{ s}$ at $j=1$), and compared against 2-loop fixed-graph structures (`NONConst4`). They explicitly left open whether the large deviation persists at higher spins $j \ge 1$ and $j\to\infty$, on fair 6-loop closed graphs, beyond $O(N^2)$, for other observables, and on semiclassical states.
2. **Assanioussi and Zeiß (`arXiv:2608.31152`, 2026)** derived the coarse effective Hamiltonian $\check{H}_n[\{\lambda_c\}]$ and formal polar-decomposition refinement maps $\mathcal{E}_{k,m} = \mathcal{U}_m \mathcal{U}_k^*$, but explicitly left open the evaluation of the refinement maps, the renormalization flow of graph-changing vs. graph-preserving couplings, and whether coarse-graining can absorb loop-changing dynamics into graph-preserving interactions.

## Derivation

Throughout, we distinguish clearly between statements **proved analytically**, results **verified numerically**, and aspects that remain **open**.

### 1. Proof of Theorem 1: Exact Loop Factorization, All-Spin $O(N^2)$ Ratio Law, and Closed $K_5$ Deficit

#### 1.1 Exact Factorization of 4-Valent Normalized Matrix Elements (Proved Analytically)
In Guedes et al. (`arXiv:2412.20272`, Secs. V & VII; implemented in `Coef4valJ4` and `Coef4valJ1` of `GC_canonicalLQG.nb`), consider a 4-valent node-like spin network with inner spins $(j_1, b, a, j_4)$, central intertwiner $n$, and an existing innermost bridging link of spin $\varepsilon$ across legs $(a,b)$ meeting outer spectator legs $(I_a, I_b)$ (taking $(I_a, I_b) = (a,b)$ when $\varepsilon = 0$).

Inspecting `Coef4valJ4` and `Coef4valJ1` directly, every term in the sum over intermediate spins $(m, q, p, l, u)$ carries the exact same prefactor depending on $(\varepsilon, \gamma, I_a, I_b)$:
$$\left\{ \begin{matrix} \frac{1}{2} & \alpha & a \\ I_a & \varepsilon & \gamma \end{matrix} \right\} \left\{ \begin{matrix} b & \beta & \frac{1}{2} \\ \gamma & \varepsilon & I_b \end{matrix} \right\} d_\alpha d_\beta d_\gamma \, (-1)^{\varepsilon+\gamma+I_a+I_b}, \qquad d_x \equiv 2x+1,$$
while the remaining volume-matrix and recoupling sums depend exclusively on $(j_1, j_4, a, b, n; \alpha, \beta, k)$ (with one harmless overall phase $(-1)^{\varepsilon+\gamma+I_a+I_b}$ shared by all terms in both `Coef4valJ4` and `Coef4valJ1` once $2a, 2b$ parity is accounted for).

Passing from unnormalized spin-network states with squared norm $\|s\|^2 = d_i^{-1} \prod_{\text{loops}} d_{a_r}^{-1} d_{b_r}^{-1} d_{\varepsilon_r}^{-1}$ (and multiplying by the loop-coupling factor `loop_out(b,a)` $= (-1)^b (d_a d_b)^{-1/2}$ when $\varepsilon > 0$) to orthonormal states yields the **exact factorization** for every loop location $\ell \in \{1,\dots,6\}$:
$$\langle \alpha, \beta, k; \gamma | \hat{C}_s^{(\ell)} | a, b, n; \varepsilon \rangle = F(\varepsilon,\gamma; a,\alpha,I_a; b,\beta,I_b)\,\mathcal{M}_{\mathrm{core}}^{(\ell)}(j_1, j_4, a, b, n \to \alpha, \beta, k),$$
where the dimensionless loop factor is
$$F(\varepsilon,\gamma; a,\alpha,I_a; b,\beta,I_b) = (-1)^{\varepsilon+\gamma+I_a+I_b}\sqrt{d_a d_b d_\alpha d_\beta d_\varepsilon d_\gamma} \begin{Bmatrix} \frac{1}{2} & \alpha & a \\ I_a & \varepsilon & \gamma \end{Bmatrix} \begin{Bmatrix} b & \beta & \frac{1}{2} \\ \gamma & \varepsilon & I_b \end{Bmatrix}.$$
For the graph-changing transition ($\varepsilon = 0$, $\gamma = 1/2$, $I_a = a$, $I_b = b$), using the exact 6j identity $\begin{Bmatrix} \frac{1}{2} & \alpha & a \\ a & 0 & \frac{1}{2} \end{Bmatrix}^2 = \frac{1}{2 d_a}$ gives
$$|F_{\mathrm{gc}}|^2 = d_a d_b d_\alpha d_\beta \cdot 1 \cdot 2 \cdot \frac{1}{2 d_a} \cdot \frac{1}{2 d_b} = \frac{1}{2}\, d_\alpha d_\beta.$$
This exact factorization is independently verified against the full `Coef4valJ1 + Coef4valJ4` sums in `verify.py` (Check 2) to maximum error $1.39 \times 10^{-16}$.

#### 1.2 Exact Rational Summation Identity for $R_{\Delta a, \Delta b}$ (Proved Analytically)
Because $\mathcal{M}_{\mathrm{core}}^{(\ell)}$ is independent of $\gamma$, the $O(N^2)$ transition probability into any fixed inner-leg/intertwiner outcome $(\alpha = a + \Delta a, \beta = b + \Delta b, k)$ satisfies
$$R_{\Delta a, \Delta b}(a,b,I_a,I_b,\varepsilon) \equiv \frac{\sum_{\gamma = \varepsilon \pm 1/2} |F_{\mathrm{gp}}(\gamma)|^2}{|F_{\mathrm{gc}}|^2} = 2\,d_a d_b d_\varepsilon \sum_{\Delta\varepsilon = \pm 1/2} d_{\varepsilon+\Delta\varepsilon} \begin{Bmatrix} \frac{1}{2} & a+\Delta a & a \\ I_a & \varepsilon & \varepsilon+\Delta\varepsilon \end{Bmatrix}^2 \begin{Bmatrix} b & b+\Delta b & \frac{1}{2} \\ \varepsilon+\Delta\varepsilon & \varepsilon & I_b \end{Bmatrix}^2.$$
Define $C(x) \equiv x(x+1)$ and $X_a \equiv C(a) + C(\varepsilon) - C(I_a)$. Using the exact closed-form spin-$1/2$ Wigner 6j formulas:
$$\begin{Bmatrix} \frac{1}{2} & a+\frac{1}{2} & a \\ I_a & \varepsilon & \varepsilon+\frac{1}{2} \end{Bmatrix}^2 = \frac{(a+\varepsilon+I_a+2)(a+\varepsilon-I_a+1)}{d_a(2a+2) d_\varepsilon(2\varepsilon+2)} = \frac{X_a + 2(a+1)(\varepsilon+1)}{4\,d_a(a+1)\,d_\varepsilon(\varepsilon+1)},$$
$$\begin{Bmatrix} \frac{1}{2} & a+\frac{1}{2} & a \\ I_a & \varepsilon & \varepsilon-\frac{1}{2} \end{Bmatrix}^2 = \frac{(a-\varepsilon+I_a+1)(-a+\varepsilon+I_a)}{d_a(2a+2)(2\varepsilon)d_\varepsilon} = \frac{-X_a + 2(a+1)\varepsilon}{4\,d_a(a+1)\,\varepsilon\,d_\varepsilon},$$
$$\begin{Bmatrix} \frac{1}{2} & a-\frac{1}{2} & a \\ I_a & \varepsilon & \varepsilon+\frac{1}{2} \end{Bmatrix}^2 = \frac{(a-\varepsilon+I_a)(-a+\varepsilon+I_a+1)}{(2a)d_a d_\varepsilon(2\varepsilon+2)} = \frac{-X_a + 2a(\varepsilon+1)}{4\,a\,d_a\,d_\varepsilon(\varepsilon+1)},$$
$$\begin{Bmatrix} \frac{1}{2} & a-\frac{1}{2} & a \\ I_a & \varepsilon & \varepsilon-\frac{1}{2} \end{Bmatrix}^2 = \frac{(a+\varepsilon+I_a+1)(a+\varepsilon-I_a)}{(2a)d_a(2\varepsilon)d_\varepsilon} = \frac{X_a + 2a\varepsilon}{4\,a\,d_a\,\varepsilon\,d_\varepsilon}.$$
Substituting these four exact algebraic identities into $R_{\Delta a, \Delta b}$—for instance, in the $(\Delta a, \Delta b) = (+\frac{1}{2}, -\frac{1}{2})$ channel—the two terms $\gamma = \varepsilon \pm \frac{1}{2}$ combine with $d_{\varepsilon+1/2} = 2(\varepsilon+1)$ and $d_{\varepsilon-1/2} = 2\varepsilon$:
$$R_{+-} = \frac{1}{4(a+1)b\,d_\varepsilon} \left[ \frac{(X_a + 2(a+1)(\varepsilon+1))(-X_b + 2b(\varepsilon+1))}{\varepsilon+1} + \frac{(-X_a + 2(a+1)\varepsilon)(X_b + 2b\varepsilon)}{\varepsilon} \right].$$
Expanding the brackets, the cross terms proportional to $X_a$ and $X_b$ cancel **identically**:
$$2b X_a - 2(a+1)X_b - 2b X_a + 2(a+1)X_b = 0,$$
leaving
$$R_{+-} = \frac{1}{4(a+1)b(2\varepsilon+1)} \left[ 4(a+1)b(2\varepsilon+1) - X_a X_b \left(\frac{1}{\varepsilon+1} + \frac{1}{\varepsilon}\right) \right] = 1 - \frac{X_a X_b}{4(a+1)b\,\varepsilon(\varepsilon+1)}.$$
The other three sign channels follow identically, yielding for all admissible spins:
$$R_{\Delta a, \Delta b}(a,b,I_a,I_b,\varepsilon) = 1 + (\operatorname{sgn}\Delta a \cdot \operatorname{sgn}\Delta b)\,\frac{X_a X_b}{4\,\tilde{a}_{\Delta a}\tilde{b}_{\Delta b}\,C(\varepsilon)}, \qquad \tilde{x}_{+1/2}=x+1,\;\tilde{x}_{-1/2}=x. \quad \blacksquare$$
This exact identity is verified in `verify.py` (Check 2) using arbitrary-precision `fractions.Fraction` arithmetic over 3,784 spin tuples with 0 errors. In the classical large-spin limit ($a,b,\varepsilon \gg 1$), $\frac{X_a}{2\sqrt{C(a)C(\varepsilon)}} = -\cos\Theta_{a,\varepsilon}$ where $\Theta_{a,\varepsilon}$ is the classical angle between flux vectors $\vec{J}_a$ and $\vec{J}_\varepsilon$, giving
$$R_{\Delta a,\Delta b} \longrightarrow 1 + (\operatorname{sgn}\Delta a\cdot\operatorname{sgn}\Delta b)\,\cos\Theta_{a,\varepsilon}\cos\Theta_{b,\varepsilon}.$$

#### 1.3 Equal-Spin Opposite-Shift Selection Rule & Complete Account of Guedes et al. (2025)
At equal incident spins ($j_1=j_2=j_3=j_4=j$), numerical evaluation across $j = 0.5, 1, 2, 3, 4, 5$ shows that $\mathcal{M}_{\mathrm{core}}^{(\ell)}(\Delta a = \Delta b) = 0$ identically (`frac_opp = 1.000000` to $<10^{-14}$), whereas asymmetric spins $(1,2,3,2)$ have nonzero same-sign channels (`0.14878`). Because $\tilde{a}_{\pm 1/2}\tilde{b}_{\mp 1/2} = j(j+1) = C(j)$ identically for equal spins, every loop $\ell$ acts with the single exact factor
$$R_{+-}(j, I_a, I_b, \varepsilon) = 1 - \frac{X_a X_b}{4\,C(j)\,C(\varepsilon)}.$$
Furthermore, on any state with vanishing $O(N)$ drift ($\langle \hat{C}_s\rangle = \langle i[\hat{C}_s, \hat{\mathcal{O}}]\rangle = 0$), the $O(N^2)$ evolution coefficient of any graph-preserving observable $\hat{\mathcal{O}}$ diagonal in external loop spins is
$$c_{2,\mathcal{O}} = \left.\frac{1}{2}\frac{d^2}{dN^2}\langle\hat{\mathcal{O}}(N)\rangle\right|_{N=0} = \langle \hat{C}_s \hat{\mathcal{O}} \hat{C}_s \rangle_0 - \operatorname{Re}\langle \hat{C}_s \hat{\mathcal{O}} \psi_0 | \hat{C}_s \psi_0 \rangle,$$
where distinct loops $\ell \neq \ell'$ are mutually orthogonal at 1st order in both GC and GP (since they change distinct bridging spins $\varepsilon_\ell$). Hence every loop's $O(N^2)$ contribution simply rescales by $R_{+-}^{(\ell)}$!

Applying this exact law to Guedes et al. (`arXiv:2412.20272`, $j = 1/2$, $C(1/2) = 3/4$, where $j - 1/2 = 0$ kills the volume of all 1st-order states so $c_2 = -V_0\langle \hat{C}_s^2\rangle_0$):
- **Bubble graph (`gp(a)`)**: $I_a = I_b = 0$, $\varepsilon = 1/2 \implies X_a = X_b = 2C(1/2) = 3/2 \implies R_{+-} = 1 - \frac{(3/2)^2}{4(3/4)^2} = 0$ (exact zero eigenstate).
- **Ladder graph (`gp(c)`, 2 of 6 loops active: locations 2 and 4)**:
  - For $i=0$: $\varepsilon = 0$, so $R_{+-}=1$, and locations 2 and 4 carry exact norm fraction $1/2$ of $\langle\hat{C}_s^2\rangle_{\mathrm{gc}}$, giving $c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}} = 1/2$.
  - For $i=1$: $\varepsilon = 1$, $I_a = I_b = 1/2 \implies X_a = X_b = C(1) = 2 \implies R_{+-} = 1 - \frac{4}{4(3/4)(2)} = 1/3$. Meanwhile locations 2 and 4 carry $1/6$ of the $i=1$ norm (since the $i=1$ recoupling pairs $(1,3)$ and $(2,4)$), giving $c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}} = \frac{1}{6}\times\frac{1}{3} = \mathbf{1/18 \approx 0.055556}$. This accounts completely for Guedes et al.'s observed near-order-of-magnitude suppression: a factor $1/6$ is an $S_4$-breaking 2-loop topology artifact, and a factor $1/3$ is the intrinsic $R_{+-}$ suppression at maximal bridging spin $\varepsilon = 2j$.
- **Diamond graph (`gp(b)`, $i=0$, 2 of 6 loops)**: $I_a = 0, I_b = 1, \varepsilon = 1/2 \implies X_a = 3/2$, $X_b = -1/2 \implies R_{+-} = 1 - \frac{(3/2)(-1/2)}{9/4} = 4/3 > 1$ (constructive enhancement!). Multiplying by the $i=0$ 2-loop fraction $1/2$ yields the exact ratio $c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}} = \frac{1}{2}\times\frac{4}{3} = \mathbf{2/3}$ ($c_2 = -3.757874$). In `GC_canonicalLQG.nb`, commuting disjoint opposite loops `(2,4)` and `(4,2)` were not canonicalized into a single basis state, which violated Hermiticity (`norm_err = 1.117`) and produced the erroneous value $c_2 = -2.818406$; canonicalizing adjacent opposite loop pairs restores Hermiticity to $2.7\times 10^{-15}$ and recovers the exact $2/3$ ratio.

#### 1.4 Exact All-$j$ Deficit $R_{K_5} = 8/9$ on the Closed 4-Simplex Boundary $K_5$ (Proved Analytically)
Consider the minimal closed 4-valent fixed graph containing all 6 triangular loops around a central node $v_0$: the complete graph $K_5$ (4-simplex boundary, 5 vertices $v_0,\dots,v_4$, 10 edges). Let all 10 edges carry equal spin $j$, and place each neighbor vertex $v_a$ ($a=1,\dots,4$) in an independent $S_4$-symmetric intertwiner (for example, the Livine–Speziale regular-tetrahedron coherent intertwiner). At each 4-valent neighbor vertex $v_a$ with four equal-spin edges $\vec{J}_1 + \vec{J}_2 + \vec{J}_3 + \vec{J}_4 = 0$, $SU(2)$ closure yields the exact operator identity across the three recoupling channels:
$$I_{12}^2 + I_{13}^2 + I_{14}^2 = (\vec{J}_1+\vec{J}_2)^2 + (\vec{J}_1+\vec{J}_3)^2 + (\vec{J}_1+\vec{J}_4)^2 = 3\vec{J}_1^2 + \vec{J}_2^2 + \vec{J}_3^2 + \vec{J}_4^2 + 2\vec{J}_1\cdot(-\vec{J}_1) = 4\,C(j).$$
By channel symmetry of the regular-tetrahedron intertwiner, $\langle C(I_a)\rangle = \frac{4}{3}C(j)$ identically for **every** $j \in \frac{1}{2}\mathbb{N}^+$ (verified to $2.51\times 10^{-14}$ for $j=0.5\dots 8.0$ in Check 2), so $\langle X_a\rangle = 2C(j) - \frac{4}{3}C(j) = \frac{2}{3}C(j)$. Since $v_a$ and $v_b$ are in a product state, $\langle X_a X_b\rangle = \langle X_a\rangle\langle X_b\rangle = \frac{4}{9}C(j)^2$, and substituting into $R_{+-}$ gives
$$R_{+-}^{(K_5,\mathrm{reg})}(j) = 1 - \frac{\frac{4}{9}C(j)^2}{4\,C(j)^2} = \frac{8}{9} \approx 0.888889 \qquad \forall\, j \in \tfrac{1}{2}\mathbb{N}^+. \quad \blacksquare$$
Moreover, Gauss's law at a 4-valent neighbor vertex with edges $(j, \varepsilon_1, \varepsilon_2, \varepsilon_3)$ enforces $\varepsilon_1 + \varepsilon_2 + \varepsilon_3 \ge j$, forbidding $\varepsilon \ll j$ on a closed homogeneous graph. Achieving $R_{+-} \to 1$ at $O(N^2)$ therefore requires an *extended* fixed graph (outer leg $I_a = j$ carrying the main spin, with a soft bridging edge $\varepsilon \ll j$, for which $X_a = C(\varepsilon)$ and $R_{+-} = 1 - \frac{C(\varepsilon)}{4C(j)} = 1 - O(\varepsilon^2/j^2)$), or an orthogonal lattice where $\cos\Theta_{a,\varepsilon}\cos\Theta_{b,\varepsilon} \approx 0$.

#### 1.5 Large-Spin Scaling of Geometric Observables (Verified Numerically $j = 1 \dots 5$)
Evaluating $\hat{C}_s^{\mathrm{gc}}$ on Livine–Speziale regular-tetrahedron states at $j = 1, 2, 3, 4, 5$ (Check 2) confirms the asymptotic scalings:
- $V_0 \sim j^{3/2}$ ($1.6818 \to 13.5198$), $\langle\hat{C}_s^2\rangle \sim j$ ($7.303 \to 33.027$, giving perturbative radius $N_{\mathrm{pert}} \sim \langle\hat{C}_s^2\rangle^{-1/2} \sim j^{-1/2}$), $c_{2,V} \sim -j^{1/2}$ ($-2.4142 \to -6.9582$), hence $|c_{2,V}|/V_0 \sim j^{-1}$ ($1.4355 \to 0.5147$).
- Total link area $A_0 = 4\sqrt{j(j+1)} \sim j$: because opposite shifts $(\Delta a, \Delta b) = (\pm\frac{1}{2}, \mp\frac{1}{2})$ cancel at $O(1)$ in $\sqrt{a(a+1)} + \sqrt{b(b+1)}$, the change is $O(j^{-2})$ per step times $\langle\hat{C}_s^2\rangle \sim j$, yielding $c_{2,A}/A_0 \sim O(j^{-3})$ ($-0.03345 \to -0.00058$).
- Dihedral cosine $\cos\hat{\theta}_{13}$ ($\langle\cos\hat{\theta}_{13}\rangle_0 = -1/3$ identically): $c_{2,\cos 13} \sim O(j^{-1})$ ($+0.16464 \to +0.06725$).

Hence for fixed $N$ at large $j$, the *total* observable discrepancy shrinks with $j$, while the *relative error on the dynamical shift* $\Delta\mathcal{O}(N)$ at $O(N^2)$ equals $|1 - R|$ independently of $j$—requiring the soft/orthogonal-loop condition $|\cos\Theta_{a,\varepsilon}\cos\Theta_{b,\varepsilon}| < \epsilon$.

---

### 2. Proof of Theorem 2: Universal $O(N^4)$ No-Go Bound & Closed $K_5$ Constructive Interference

#### 2.1 Universal Single-Loop 2-Step Bound $\ge 9/8$ (Proved Analytically)
Even when an extended fixed graph is tuned to the optimal $O(N^2)$ limit ($j \to \infty$ with fixed integer $\varepsilon \ge 1$, $I_a = I_b = j$, so $R_{+-} = 1 - \frac{\varepsilon(\varepsilon+1)}{4j(j+1)} \to 1$), consider two consecutive actions of $\hat{C}_s$ on the same loop $\ell$ (which enter $c_4$ and $\langle\hat{C}_s^4\rangle$ at $O(N^4)$).

- **Step 1** shifts $(a, b) = (j, j) \to (a', b') = (j+\frac{1}{2}, j-\frac{1}{2})$ and $\varepsilon \to \gamma = \varepsilon \pm \frac{1}{2}$. Using the exact 6j formulas from Sec. 1.2 as $j \to \infty$ with fixed $\varepsilon$:
  $$F_1(\varepsilon \to \gamma) \;\xrightarrow{j\to\infty}\; (-1)^{\varepsilon+\gamma+2j}\,\frac{1}{2}\sqrt{\frac{d_\gamma}{d_\varepsilon}}\,\sqrt{d_{a'} d_{b'}} \qquad \text{(up to the common } d_{a'}^{1/2}d_{b'}^{1/2}\text{ normalization)}.$$
  Summing $|F_1|^2$ over $\gamma = \varepsilon \pm \frac{1}{2}$ yields $\frac{1}{4}\frac{(2\varepsilon+2)+(2\varepsilon)}{2\varepsilon+1} = \frac{1}{2}$, matching GC ($\varepsilon=0, \gamma=\frac{1}{2}$: $\frac{1}{4}\frac{2}{1} = \frac{1}{2}$), so $R_{+-} \to 1$.
- **Step 2** acts on the *already shifted* inner legs $(a', b') = (j+\frac{1}{2}, j-\frac{1}{2})$ while the outer spectator legs remain $I_a = I_b = j$. Evaluating the exact 6j formulas of Sec. 1.2 as $j \to \infty$ with fixed integer $\varepsilon$ yields closed-form asymptotic amplitudes for both 2-step channels (normalized by the common $(2j)^2$ inner-leg factor):
  - **Return channel** $(a'', b'') = (j, j)$: Here $F_2(\gamma \to \varepsilon') \to (-1)^{\gamma+\varepsilon'+2j}\frac{1}{2}\sqrt{d_\gamma/d_{\varepsilon'}}$. The phase $(-1)^{\varepsilon+\gamma+2j}(-1)^{\gamma+\varepsilon'+2j} = (-1)^{\varepsilon+\varepsilon'}$ is independent of $\gamma$, so the two paths returning to $\varepsilon' = \varepsilon$ add constructively to $|A_{\mathrm{ret}}(\varepsilon)|^2 = \left[\frac{1}{4}\frac{(2\varepsilon+2)+(2\varepsilon)}{2\varepsilon+1}\right]^2 = \frac{1}{4}$ for every $\varepsilon \ge 0$. For outward transitions $\varepsilon' = \varepsilon \pm 1$:
    - **GC ($\varepsilon = 0$)**: only $\varepsilon' = 1$ exists, giving $|A_{\mathrm{out}}^{\mathrm{gc}}|^2 = \frac{1}{16}\frac{2^2}{1\cdot 3} = \frac{1}{12}$ and $P_{\mathrm{ret}}^{\mathrm{gc}} = \frac{1}{4} + \frac{1}{12} = \frac{1}{3}$.
    - **GP ($\varepsilon \ge 1$)**: both $\varepsilon' = \varepsilon \pm 1$ exist, giving
      $$P_{\mathrm{ret}}^{\mathrm{gp}}(\varepsilon) = \frac{1}{4} + \frac{(2\varepsilon)^2}{16(2\varepsilon-1)(2\varepsilon+1)} + \frac{(2\varepsilon+2)^2}{16(2\varepsilon+1)(2\varepsilon+3)} = \frac{3}{8} + \frac{1}{8(2\varepsilon-1)(2\varepsilon+3)}.$$
  - **Double-step channel** $(a'', b'') = (j+1, j-1)$: Substituting $I_a = a' - \frac{1}{2}$ and $I_b = b' + \frac{1}{2}$ into the $(+1/2, -1/2)$ 6j formulas gives exact $j\to\infty$ weights $\frac{1}{4}$ at $\varepsilon' = \varepsilon$ (for $\varepsilon \ge 1$; $0$ at $\varepsilon=0$ by triangle violation), $\frac{(2\varepsilon-2)^2}{16(2\varepsilon-1)(2\varepsilon+1)}$ at $\varepsilon' = \varepsilon - 1$, and $\frac{(2\varepsilon+4)^2}{16(2\varepsilon+1)(2\varepsilon+3)}$ at $\varepsilon' = \varepsilon + 1$. For **GC ($\varepsilon=0$)**, only $\varepsilon'=1$ survives with $P_{\mathrm{dbl}}^{\mathrm{gc}} = \frac{4^2}{16\cdot 1\cdot 3} = \frac{1}{3}$. For **GP ($\varepsilon \ge 1$)**, the difference from $P_{\mathrm{ret}}^{\mathrm{gp}}(\varepsilon)$ vanishes identically:
    $$P_{\mathrm{dbl}}^{\mathrm{gp}}(\varepsilon) - P_{\mathrm{ret}}^{\mathrm{gp}}(\varepsilon) = \frac{1}{16(2\varepsilon+1)}\!\left[\frac{(2\varepsilon-2)^2 - (2\varepsilon)^2}{2\varepsilon-1} + \frac{(2\varepsilon+4)^2 - (2\varepsilon+2)^2}{2\varepsilon+3}\right] = \frac{-4 + 4}{16(2\varepsilon+1)} = 0.$$
  Dividing $P_{\mathrm{tot}}^{\mathrm{gp}}(\varepsilon)$ by $P_{\mathrm{tot}}^{\mathrm{gc}} = \frac{1}{3}$ establishes the exact universal lower bound for both channels:
  $$\lim_{j\to\infty}\frac{P_{\mathrm{tot}}^{\mathrm{gp}}(\varepsilon)}{P_{\mathrm{tot}}^{\mathrm{gc}}} = \frac{9}{8} + \frac{3}{8(2\varepsilon-1)(2\varepsilon+3)} \;\ge\; \frac{9}{8} = 1.125. \quad \blacksquare$$
  Physically, a created loop in GC starts at the boundary $\varepsilon = 0$ and can step outward in only one direction ($\varepsilon' = 1$), whereas a pre-existing loop in GP accesses two outward directions ($\varepsilon \pm 1$), boosting total 2-step probability by at least $12.5\%$. Check 3a in `verify.py` verifies this bound numerically at $j = 200$ to $< 10^{-5}$ for $\varepsilon \in \{1, 2, 5, 20\}$ in both channels.

#### 2.2 Exact Closed $K_5$ Constructive Interference & Krylov Unitary Evolution (Verified Numerically)
To perform a fair topology comparison on a genuine closed 4-valent graph, we construct the exact Hermitian graph-preserving operator $\hat{C}_s^{(K_5)}$ on the 5-vertex, 10-edge 4-simplex boundary $K_5$ by applying exact orthogonal 6j F-moves at the two neighbor vertices $(v_A, v_B)$ of each of the 6 triangular loops $\ell \in \{1,\dots,6\}$, evaluating Guedes et al.'s normalized single-loop operator with spectator spins $(I_A, I_B)$, and transforming back to the canonical neighbor intertwiner basis. Hermiticity $\langle s_0 | \hat{C}_s^2 | s_0\rangle = \|\hat{C}_s s_0\|^2$ is verified to $\le 8.0 \times 10^{-15}$ (Check 3b).

At 2nd order, $c_2^{\mathrm{gp}}/c_2^{\mathrm{gc}} = R$ lies in $[0.750, 0.889]$ (much closer to 1 than Guedes et al.'s 2-loop ladder). At 4th order, however, two consecutive loops sharing a central leg (24 ordered adjacent pairs) produce 24 distinct mutually orthogonal depth-2 nested-loop graphs in $\hat{C}_s^{\mathrm{gc}}$ ($\sim 40\%$ of $\langle\hat{C}_s^4\rangle_{\mathrm{gc}}$), whereas on $K_5$ the two orders $(\ell_1,\ell_2)$ and $(\ell_2,\ell_1)$ land on the **same** fixed graph and interfere constructively (`adj_shared / (R^2 * GC)` $= 1.325$–$1.341$ at $j=1/2$ and $1.568$ at $j=1$). At $j=1$ ($\max_V$ at $v_0$, $i_{\mathrm{nb}}=1$), this interference drives $c_4^{\mathrm{gp}}/c_4^{\mathrm{gc}} = +1.3763$ and $\langle\hat{C}_s^4\rangle_{\mathrm{gp}}/\langle\hat{C}_s^4\rangle_{\mathrm{gc}} = 1.0011$ (a $+26.7\%$ excess over $R^2 = 0.7903$).

Using Lanczos/Krylov projection ($K=4$ for GC and $K_5$-GP; $K=6$ for Ladder-GP) at $j=1/2$, we compute the first 6th-order perturbative coefficients and unitary evolution curves $\langle\hat{V}(N)\rangle/V_{\mathrm{scale}} = \langle e^{+iN\hat{C}_s}\hat{V}e^{-iN\hat{C}_s}\rangle/V_{\mathrm{scale}}$: the $K=4$ Krylov unitary volume (exact through $O(N^6)$ and, since $\hat{V} \ge 0$, inheriting the positivity of full unitary evolution) stays strictly positive ($0.2749$ at $N=0.50$ for GC vs $0.3308$ for $K_5$-GP and $0.7853$ for Ladder-GP $i=1$), showing that the $V=0$ crossing at $|N|\approx 0.386$ in Guedes et al. Fig. 3 is purely a 2nd-order truncation artifact.

---

### 3. Proof of Theorem 3: Exact $\mathbb{Z}_2$ Loop-Parity Obstruction on Coherent States

#### 3.1 Analytical Proof of the $\mathbb{Z}_2$ Selection Rule (Proved Analytically)
Fix any finite graph $\Gamma$ and consider the full kinematical Hilbert space $\mathcal{H}_{\mathrm{kin}}$ containing $\mathcal{H}_\Gamma$ and all states obtained by repeatedly attaching spin-$1/2$ triangular loops via $\hat{C}_s^{\mathrm{gc}}$. Define the self-adjoint unitary parity operator
$$\mathcal{P}_{\mathrm{loop}} \equiv (-1)^{\sum_{\ell \notin \Gamma} 2\varepsilon_\ell}, \qquad \mathcal{P}_{\mathrm{loop}}^2 = \mathbb{1},$$
where the sum runs over all bridging links not belonging to $\Gamma$ (counting $\varepsilon_\ell = 0$ if absent). By Thiemann's graph-changing prescription, acting on any state in the cyclic subspace generated by $\hat{C}_s^{\mathrm{gc}}$ from $\mathcal{H}_\Gamma$ never modifies pre-existing links of $\Gamma$ as bridging edges: every loop insertion either creates a new bridging edge outside $\Gamma$ with spin $1/2$, shifts an existing created bridging edge by $\pm \frac{1}{2}$, or removes a spin-$1/2$ created bridging edge back to $\varepsilon_\ell = 0$. Therefore every action of $\hat{C}_s^{\mathrm{gc}}$ changes $\sum_{\ell\notin\Gamma} 2\varepsilon_\ell$ by $\pm 1$, yielding the exact anticommutation relation
$$\{\hat{C}_s^{\mathrm{gc}},\,\mathcal{P}_{\mathrm{loop}}\} = 0, \qquad [\hat{\mathcal{O}},\,\mathcal{P}_{\mathrm{loop}}] = 0$$
for every graph-preserving geometric observable $\hat{\mathcal{O}}$ ($\hat{V}, \hat{V}^2, \hat{A}_e, \cos\hat{\theta}_{ab}$). Since every fixed-graph state $|\Psi_\Gamma\rangle \in \mathcal{H}_\Gamma$ is an eigenstate of $\mathcal{P}_{\mathrm{loop}}$ with eigenvalue $+1$:
$$\langle\Psi_\Gamma|\hat{C}_s^{\mathrm{gc}}|\Psi_\Gamma\rangle = \langle\Psi_\Gamma|\mathcal{P}_{\mathrm{loop}}\hat{C}_s^{\mathrm{gc}}\mathcal{P}_{\mathrm{loop}}|\Psi_\Gamma\rangle = -\langle\Psi_\Gamma|\hat{C}_s^{\mathrm{gc}}|\Psi_\Gamma\rangle = 0,$$
and identically for every odd nested commutator in the Baker–Campbell–Hausdorff expansion of $e^{iN\hat{C}_s^{\mathrm{gc}}}\hat{\mathcal{O}}e^{-iN\hat{C}_s^{\mathrm{gc}}}$,
$$\left.\frac{d^{2r+1}}{dN^{2r+1}}\langle\Psi_\Gamma|\hat{\mathcal{O}}(N)|\Psi_\Gamma\rangle_{\mathrm{gc}}\right|_{N=0} = 0 \qquad \forall\, r \ge 0. \quad \blacksquare$$

#### 3.2 Contrast with Graph-Preserving Semiclassical Drift & Finite-Depth Leakage (Verified Numerically)
On a fixed graph carrying a holonomy-peaked curved coherent wavepacket $|\Psi(\phi)\rangle \propto \sum_{a,b,\varepsilon} e^{-[(a-j_0)^2+(b-j_0)^2+(\varepsilon-\varepsilon_0)^2]/(2\sigma^2)} e^{i\phi(a-b)} |a,b,\varepsilon; v_{\max}(a,b)\rangle$ (with $j_0=2, \varepsilon_0=1.5, \sigma=0.9$, Check 4):
- Because $\hat{C}_s^{\mathrm{gp}}$ is purely imaginary and antisymmetric in the real spin-network basis, $\langle\hat{C}_s^{\mathrm{gp}}\rangle \propto \sin\phi$ is nonzero for nonzero curvature phase $\phi$ ($+1.021626$ at $\phi = \pi/4$, $+1.444797$ at $\phi = \pi/2$), and $i[\hat{C}_s^{\mathrm{gp}}, \hat{V}]$ is real symmetric, producing nonzero linear volume drift $d\langle\hat{V}\rangle_{\mathrm{gp}}/dN|_0 = +0.086168, +0.059140, -0.006111$ at $\phi = 0, \pi/4, \pi/2$—even at $\phi = 0$!
- By contrast, on the corresponding fixed-graph state without pre-existing created loops, $\hat{C}_s^{\mathrm{gc}}$ gives strictly $\langle\hat{C}_s^{\mathrm{gc}}\rangle = 0$ and $d\langle\hat{V}\rangle_{\mathrm{gc}}/dN|_0 = 0$ at all $\phi$.
- If one instead dresses the coherent state with one inner loop (at location 2), $\hat{C}_s^{\mathrm{gc}}$ reproduces the single-loop $\langle\hat{C}_s^{\mathrm{gp}}\rangle$ and $d\langle\hat{V}\rangle_{\mathrm{gp}}/dN|_0$ to $<10^{-13}$ on location 2, **but** the other 5 loop locations act graph-changingly and leak $74.22\%$–$84.56\%$ of $\|\hat{C}_s^{\mathrm{gc}}|\Psi\rangle\|^2$ into orthogonal depth-2 states. (Even dressing two disjoint opposite loops leaves 4 of 6 locations leaking.) Thus matching classical $O(N)$ drift *and* suppressing graph leakage simultaneously is impossible on any fixed graph or finite-depth dressed state; it would require an infinite-depth graph-coherent superposition (condensate) across all nested loop topologies, whose existence and physical inner product remain open.

---

### 4. Proof of Theorem 4: Exact Betti-Number Block-Decoupling & RG Flow in Assanioussi & Zeiß (`arXiv:2608.31152`)

#### 4.1 Exact Commutation $[\mathcal{E}_{k,m}, \hat{L}] = 0$ and RG Sector Decoupling (Proved Analytically)
In Assanioussi and Zeiß (`arXiv:2608.31152`, Secs. III–V), the tagged kinematical Hilbert space decomposes orthogonally by the first Betti number (number of independent loops) $L(\Gamma) = |E(\Gamma)| - |V(\Gamma)| + c(\Gamma)$:
$$\mathcal{H}_T = \bigoplus_{L=0}^{\infty} \mathcal{H}_T^{(L)}, \qquad \mathcal{H}_k = \bigoplus_{L=0}^{\infty} \mathcal{H}_k^{(L)},$$
where $\hat{L}$ is the self-adjoint loop-number operator ($\hat{L}|_{\mathcal{H}_T^{(L)}} = L\,\mathbb{1}$). Because each coarse-graining projection $\mathcal{I}_k = \mathcal{I}_{n_k, p_k}$ preserves $L$ identically (Sec. III.E & Sec. IV.B of `2608.31152`), we have $[\mathcal{I}_k, \hat{L}] = 0$ for all $k$. Consequently:
1. Every iterative coarse-graining map $\mathcal{C}_k = \bigoplus_\Gamma \mathcal{C}_\Gamma^{(k)}$ (Sec. V.A of `2608.31152`, built as products of $\mathcal{I}_j$) is strictly block-diagonal in $L$: $\mathcal{C}_k = \bigoplus_L \mathcal{C}_k^{(L)}$, so $[\mathcal{C}_k, \hat{L}] = 0$ and $[\mathcal{C}_k^*, \hat{L}] = 0$.
2. The positive operator $\mathcal{C}_k \mathcal{C}_k^*$ and its square root $\sqrt{\mathcal{C}_k \mathcal{C}_k^*}$ are block-diagonal in $L$. By uniqueness of the polar decomposition $\mathcal{C}_k^* = \mathcal{U}_k^* \sqrt{\mathcal{C}_k \mathcal{C}_k^*}$ (Sec. V.A of `2608.31152`), the partial isometry $\mathcal{U}_k^*$ is also block-diagonal: $\mathcal{U}_k^* = \bigoplus_L (\mathcal{U}_k^{(L)})^*$.
3. Therefore every isometric refinement map $\mathcal{E}_{k,m} \equiv \mathcal{U}_m \mathcal{U}_k^* : \mathcal{H}_k \to \mathcal{H}_m$ commutes strictly with $\hat{L}$:
   $$\mathcal{E}_{k,m} = \bigoplus_{L=0}^{\infty} \mathcal{E}_{k,m}^{(L)}, \qquad \mathcal{E}_{k,m}^{(L)} : \mathcal{H}_k^{(L)} \longrightarrow \mathcal{H}_m^{(L)}, \qquad [\mathcal{E}_{k,m},\,\hat{L}] = 0. \quad \blacksquare$$

Now substitute the effective Hamiltonian $\check{H}_k[\{\lambda_c\}]$ (Sec. IV.B of `2608.31152`) into the renormalization flow equation (Sec. V.B of `2608.31152`):
$$\langle \Phi, \check{H}_k^{(r+1)} \Psi \rangle_{\mathcal{H}_k} = \langle \mathcal{E}_{k,k+1}\Phi, \check{H}_{k+1}^{(r)} \mathcal{E}_{k,k+1}\Psi \rangle_{\mathcal{H}_{k+1}}.$$
Choosing $\Phi \in \mathcal{H}_k^{(L')}$ and $\Psi \in \mathcal{H}_k^{(L)}$, block-diagonality of $\mathcal{E}_{k,k+1}$ maps $\mathcal{E}_{k,k+1}\Phi \in \mathcal{H}_{k+1}^{(L')}$ and $\mathcal{E}_{k,k+1}\Psi \in \mathcal{H}_{k+1}^{(L)}$ with the **exact same** loop numbers $(L', L)$. Classifying every term in $\check{H}_k[\{\lambda_c\}]$ by $\Delta L \equiv L' - L$:
- $\Delta L = 0$ (strictly graph-preserving): $\check{V}$, $\check{H}_R$, $\check{H}_E^{o(i)}$ ($i=1,\dots,n$), $\check{H}_L^o$.
- $|\Delta L| = 1$ (Euclidean graph-changing): $\check{H}_E^+$ (special-loop) and $\check{H}_E^-$ (Thiemann special-edge).
- $\Delta L \in \{0, \pm 2\}$ (Lorentzian graph-changing, quadratic in $\check{H}_E^\pm$): $\check{H}_L^+$ and $\check{H}_L^-$.

Hence the renormalization map $\mathcal{R}_{k,k+1}(\check{H}) \equiv \mathcal{E}_{k,k+1}^* \check{H} \mathcal{E}_{k,k+1}$ **strictly preserves the $\Delta L$ grading**:
- Taking $L' = L$ receives zero contribution from $\lambda_E^+ \check{H}_E^+ + \lambda_E^- \check{H}_E^-$;
- Taking $|L' - L| = 1$ receives zero contribution from every graph-preserving term ($\check{V}, \check{H}_R, \check{H}_E^{o(i)}, \check{H}_L^o$) and from $\check{H}_L^\pm$.

**Structural consequence (proved for all $(n,p)$)**: Within the loop-preserving coarse-graining framework of `arXiv:2608.31152`, coarse-graining and Hamiltonian renormalization can **never** absorb the graph-changing Euclidean constraint $\check{H}_E^\pm$ into effective graph-preserving couplings $\lambda_E^{(i)}$. The only way a graph-preserving effective theory could emerge under this RG flow would be if the decoupled $|\Delta L| = 1$ couplings $(\lambda_E^+, \lambda_E^-)$ flowed dynamically to zero ($\lambda_E^\pm \to 0$).

#### 4.2 Explicit Polar-Decomposition Refinement Maps & Multi-Level RG Flow (Verified Numerically)
For any 2-level step $\mathcal{H}_1 \subset \mathcal{H}_2$ where $\mathcal{I}_1|_{\mathcal{H}_1} = \mathbb{1}$ and $\mathcal{I}_1|_{\mathcal{H}_2 \ominus \mathcal{H}_1} = B_L$, we have $\mathcal{C}_1^{(L)} = \begin{pmatrix} \mathbb{1} & B_L \end{pmatrix}$ and $\mathcal{C}_1^{(L)}(\mathcal{C}_1^{(L)})^* = \mathbb{1} + B_L B_L^*$, giving the exact closed-form refinement isometry:
$$\mathcal{E}_{1,2}^{(L)} = \begin{pmatrix} (\mathbb{1} + B_L B_L^*)^{-1/2} \\ B_L^* (\mathbb{1} + B_L B_L^*)^{-1/2} \end{pmatrix}, \qquad (\mathcal{E}_{1,2}^{(L)})^* \mathcal{E}_{1,2}^{(L)} = \mathbb{1}_{\mathcal{H}_1^{(L)}}.$$
1. **Exact $SU(2)$ $L=2$ ($j \le 1$, $p=3$)**: Building the explicit coarse-graining matrix $B_2$ from 2-vertex dipole and theta graphs ($\dim\mathcal{H}_{2\setminus 1}=5$) onto the 1-vertex 2-petal bouquet ($\dim\mathcal{H}_1=7$) via the exact 6j recoupling of gauge-fixing tree contraction (Check 5a) verifies isometry to $4.44\times 10^{-16}$.
2. **Multi-level $n = 1 \to 2 \to 3$ Eulerian non-degenerate ($w_v \ge 4$) $U(1)$ model ($p=4$, $L = 2, 3, 4, 5$)**: Constructing the exact iterative maps $\mathcal{C}_1 = \mathcal{I}_1\mathcal{I}_2$, $\mathcal{C}_2 = \mathcal{I}_2$, $\mathcal{C}_3 = \mathbb{1}$ and their polar refinement isometries $\mathcal{E}_{1,2}, \mathcal{E}_{2,3}, \mathcal{E}_{1,3}$ (Check 5b) verifies $[\mathcal{E},\hat{L}] = 0.0$, transitivity $\mathcal{E}_{2,3}\mathcal{E}_{1,2} = \mathcal{E}_{1,3}$ to $<10^{-14}$, and identically `0.0` cross-sector RG leakage between $\Delta L = 0$ and $|\Delta L| = 1$. Evaluating the single-RG-step ratio for the self-loop creation operator $\check{H}_E^+$ under both uniform vertex weight $w_v = 1$ (reflecting $\sum_{I,J,K}\frac{8}{E(v)} = O(1)$ over all $E(v)=\binom{w_v}{3}$ triples) and $w_v = 6/(v-2)$ (reflecting $\binom{w_v}{2}/E(v) \propto (w_v-2)^{-1}$) gives:
   - Uniform $w_v = 1$: $\lambda_{\mathrm{gc}}(2\to 1) = 1.72172$ ($L=3\to 4$), $1.34069$ ($L=4\to 5$); $\lambda_{\mathrm{gc}}(3\to 1) = 1.09109$ ($L=3\to 4$), $1.78208$ ($L=4\to 5$).
   - $8/E(v)$-weighted $w_v = 6/(v-2)$: $\lambda_{\mathrm{gc}}(2\to 1) = 3.22522$ ($L=3\to 4$), $2.71290$ ($L=4\to 5$); $\lambda_{\mathrm{gc}}(3\to 1) = 1.96396$ ($L=3\to 4$), $4.82211$ ($L=4\to 5$).

Thus, because refined multi-vertex states split valence across $n$ vertices (increasing the number of active loop-creation sites as $n$ grows), $\lambda_E^+$ is $O(1)$–relevant rather than suppressed under coarse-graining from $n=3$ to $n=1$. (Whether an asymptotic $n \to \infty$ $SU(2)$ fixed point could alter this scaling for full tagged spin-network intertwiners remains open.)

## Verification

The standalone script [`verify.py`](file:///workspace/submission/PC-001672/verify.py) (Python 3 stdlib + `numpy` only, no network access) performs five comprehensive verification checks and exits with code `0` iff all assertions pass:

1. **Check 1 (Guedes et al. Benchmark, 6th-order & Krylov Unitary Evolution, Disjoint-Loop Bug)**: Verifies exact agreement ($<10^{-14}$) with `W5Full`, `Const4`, and `GC_canonicalLQG.nb` ($\langle\hat{V}\rangle_0/V_{\mathrm{scale}} = 2^{-1/4}$, $\langle\hat{V}\hat{C}_s^2\rangle_0/V_{\mathrm{scale}} = 5.636811087512063$); verifies $i=0/1$ GC degeneracy, exact bubble eigenstate, ladder ratios $1/2$ and $1/18$, diamond disjoint-loop Hermiticity bug (`norm_err = 1.117 -> 2.7e-15`, ratio $2/3$), and $K=4,6$ Krylov unitary volume curves.
2. **Check 2 (Theorem 1)**: Verifies the exact rational ratio identity $R_{\Delta a,\Delta b}$ with `fractions.Fraction` across 3,784 spin tuples (0 errors); verifies matrix-element factorization against full `Coef4valJ1 + Coef4valJ4` (`1.39e-16`); verifies $\langle I^2\rangle/J^2 = 4/3$ and $R_{K_5} = 8/9$ on Livine–Speziale regular tetrahedra for $j = 0.5 \dots 8.0$ (`2.51e-14`); computes exact $O(N^2)$ scaling of $\hat{V}$, $\hat{A}$, and $\cos\hat{\theta}_{13}$ for $j = 1 \dots 5$ (`frac_opp = 1.000000`) and nonzero same-sign channels (`0.14878`) on asymmetric spins $(1,2,3,2)$.
3. **Check 3 (Theorem 2)**: Verifies the single-loop 2-step asymptotic lower bound $\frac{9}{8} + \frac{3}{8(2\varepsilon-1)(2\varepsilon+3)}$ at $j=200$ for $\varepsilon = 1, 2, 5, 20$ to $<2\times 10^{-5}$; constructs the exact Hermitian closed $K_5$ graph-preserving operator (`herr <= 8.0e-15`), verifies constructive adjacent-loop interference (`adj/(R^2*GC) > 1.30`, reaching `1.56836` at $j=1$), and computes $K_5$-GP 6th-order and Krylov unitary evolution at $j=1/2$.
4. **Check 4 (Theorem 3)**: Constructs holonomy-peaked curved coherent wavepackets ($j_0=2, \varepsilon_0=1.5, \sigma=0.9$, $\phi = 0, \pi/4, \pi/2$), verifying nonzero GP $\langle\hat{C}_s\rangle$ and $d\langle\hat{V}\rangle/dN|_0$, exact zero fixed-graph GC expectation and drift ($<10^{-14}$), and $74.22\%$–$84.56\%$ depth-2 leakage on 1-loop dressed coherent states.
5. **Check 5 (Theorem 4)**: Verifies exact $SU(2)$ $\mathcal{E}_{1,2}^{(L=2)}$ isometry (`4.44e-16`), multi-level $U(1)$ Eulerian ($n=1\to 2\to 3$, $p=4$, $L=2\dots 5$) exact $[\mathcal{E},\hat{L}] = 0.0$, transitivity (`< 1e-14`), exact `0.0` RG cross-sector leakage, and $\lambda_{\mathrm{gc}}(3\to 1) > 1$ for both vertex weightings.

### Exact Printed Output of `python3 /workspace/submission/PC-001672/verify.py`

```text
==============================================================================
CHECK 1: Exact benchmark vs Guedes et al. (PRD 2025, arXiv:2412.20272)
==============================================================================
  W5Full & Const4 exact matrix elements matched to < 1e-14.
  GC (j=1/2, i=0,1): c0=0.840896, c2=-5.636811, c4=+21.737429, c6=-44.915625
    Krylov unitary <V(N)>/V_scale: N=0.20:0.6475, N=0.35:0.4060, N=0.50:0.2749 (V(0)=0.8409)
  Ladder-GP (i=0):   c2/c2_gc = 0.500000 (exact 1/2), c4=+5.347409, c6=-4.969929, <V(0.50)>/V_scale=0.4031
  Ladder-GP (i=1):   c2/c2_gc = 0.055556 (exact 1/18), c4=+0.430307, c6=-0.302897, <V(0.50)>/V_scale=0.7853
  Diamond-GP (i=0) disjoint-loop bug check: uncanon norm_err=1.117 (c2=-2.818406) -> canon norm_err=2.7e-15 (c2=-3.757874, exact 2/3 of GC)

==============================================================================
CHECK 2: Theorem 1 (Exact Factorization, Exact Rational Identity, K_5 = 8/9)
==============================================================================
  Exact rational identity R_(da,db) verified across 3784 spin tuples with 0 errors.
  Full Coef4valJ1+J4 factorization error = 1.39e-16.
  Livine-Speziale regular tetrahedron <I^2>/J^2 = 4/3 & R_K5 = 8/9 verified j=0.5..8.0 (max_err=2.51e-14).
  Large-spin scaling on Livine-Speziale regular tetrahedron (V, A, cos theta_13):
    j=1.0: V0= 1.6818, <C^2>=  7.303, c2_V=-2.4142 (c2_V/V0=-1.4355), c2_A/A0=-0.03345, c2_cos13=+0.16464, frac_opp=1.000000
    j=2.0: V0= 3.8564, <C^2>= 15.779, c2_V=-5.4865 (c2_V/V0=-1.4227), c2_A/A0=-0.00716, c2_cos13=+0.17632, frac_opp=1.000000
    j=3.0: V0= 6.6076, <C^2>= 22.146, c2_V=-5.1285 (c2_V/V0=-0.7761), c2_A/A0=-0.00246, c2_cos13=+0.11900, frac_opp=1.000000
    j=4.0: V0= 9.8602, <C^2>= 27.525, c2_V=-6.5625 (c2_V/V0=-0.6656), c2_A/A0=-0.00109, c2_cos13=+0.08593, frac_opp=1.000000
    j=5.0: V0=13.5198, <C^2>= 33.027, c2_V=-6.9582 (c2_V/V0=-0.5147), c2_A/A0=-0.00058, c2_cos13=+0.06725, frac_opp=1.000000
  Asymmetric spins (1,2,3,2): same-sign (++,--) channel fraction = 0.14878 (nonzero).

==============================================================================
CHECK 3: Theorem 2 (Single-Loop >= 9/8 O(N^4) Bound & Closed K_5 Interference)
==============================================================================
  Single-loop 2-step (j=200, eps= 1, R=0.999988): RETURN=1.200004, DOUBLE=1.200007, exact limit=1.200000
  Single-loop 2-step (j=200, eps= 2, R=0.999963): RETURN=1.142860, DOUBLE=1.142862, exact limit=1.142857
  Single-loop 2-step (j=200, eps= 5, R=0.999813): RETURN=1.128208, DOUBLE=1.128210, exact limit=1.128205
  Single-loop 2-step (j=200, eps=20, R=0.997388): RETURN=1.125226, DOUBLE=1.125228, exact limit=1.125224
  K5 j=1/2 (i0=0,nb=0): R=0.750000, c2_gp/gc=0.750000, c4_gp/gc=+0.625605, <C^4>_gp/gc=0.669126 (R^2=0.562500), adj/(R^2*GC)=1.32520 [herr=1.8e-15]
  K5 j=1/2 (i0=0,nb=1): R=0.805556, c2_gp/gc=0.805556, c4_gp/gc=+0.747625, <C^4>_gp/gc=0.774248 (R^2=0.648920), adj/(R^2*GC)=1.32977 [herr=0.0e+00]
  K5 j=1/2 (i0=1,nb=1): R=0.861111, c2_gp/gc=0.861111, c4_gp/gc=+0.844063, <C^4>_gp/gc=0.858851 (R^2=0.741512), adj/(R^2*GC)=1.34106 [herr=1.8e-15]
  K5 j=1 (maxV, nb=1) : R=0.889004, c2_gp/gc=0.889004, c4_gp/gc=+1.376273, <C^4>_gp/gc=1.001147 (R^2=0.790327), adj/(R^2*GC)=1.56836 [herr=8.0e-15]
  K5-GP unitary (j=1/2, i0=0, nb=1): c2=-4.540764, c4=+16.251451, c6=-34.602516
    Krylov unitary <V(N)>/V_scale: N=0.20:0.6832, N=0.35:0.4746, N=0.50:0.3308 (V(0)=0.8409)

==============================================================================
CHECK 4: Theorem 3 (Curved Coherent-State Z_2 Parity Obstruction & Leakage)
==============================================================================
  phi=0.000: GP <C>=+0.000000, d<V>/dN=+0.086168 | GC(fixed) <C>=+0.0e+00, d<V>/dN=-0.0e+00 | GC(1-dressed) leak=84.56%
  phi=0.785: GP <C>=+1.021626, d<V>/dN=+0.059140 | GC(fixed) <C>=+0.0e+00, d<V>/dN=-0.0e+00 | GC(1-dressed) leak=79.08%
  phi=1.571: GP <C>=+1.444797, d<V>/dN=-0.006111 | GC(fixed) <C>=+0.0e+00, d<V>/dN=-0.0e+00 | GC(1-dressed) leak=74.22%

==============================================================================
CHECK 5: Theorem 4 (Assanioussi-Zeiss Betti-Number Decoupling & RG Flow)
==============================================================================
  Exact SU(2) E_{1,2}^(L=2) (j<=1, p=3): dim H_1=7, dim H_{2\1}=5, iso_err=4.44e-16
  Multi-level U(1) Eulerian (n=1..3, p=4, L=2..5): exact [E, L_hat] = (0.0e+00, 0.0e+00), transitivity < 1e-14, RG cross-sector leak = (0.0e+00, 0.0e+00).
  Graph-changing RG step ratios (uniform w_v=1):
    L=3->4: lambda_gc(2->1)=1.72172, lambda_gc(3->2)=0.65762, lambda_gc(3->1)=1.09109
    L=4->5: lambda_gc(2->1)=1.34069, lambda_gc(3->2)=1.26720, lambda_gc(3->1)=1.78208
  Graph-changing RG step ratios (8/E(v)-weighted 6/(v-2)):
    L=3->4: lambda_gc(2->1)=3.22522, lambda_gc(3->2)=0.62649, lambda_gc(3->1)=1.96396
    L=4->5: lambda_gc(2->1)=2.71290, lambda_gc(3->2)=1.47717, lambda_gc(3->1)=4.82211

==============================================================================
ALL CHECKS PASSED SUCCESSFULLY in 99.43 s.
==============================================================================
```

## Sources

Only sources opened and verified directly are listed:

1. **Guedes, T. L. M., Mena Marugán, G. A., Müller, M., & Vidotto, F. (2025a)** — *Taming Thiemann's Hamiltonian constraint in canonical loop quantum gravity: Reversibility, eigenstates, and graph-change analysis*, *Phys. Rev. D* **112**, 026024 (2025). DOI: [`10.1103/hjdk-kdhk`](https://doi.org/10.1103/hjdk-kdhk) · arXiv: [`2412.20272`](https://arxiv.org/abs/2412.20272). Official Mathematica notebook (`GC_canonicalLQG.nb`) opened from [`https://github.com/ThiagoLMGuedes/Canonical_LQG`](https://github.com/ThiagoLMGuedes/Canonical_LQG).
2. **Guedes, T. L. M., Mena Marugán, G. A., Vidotto, F., & Müller, M. (2025b)** — *Computing the graph-changing dynamics of loop quantum gravity*, *Universe* (Nov 2025). arXiv: [`2412.20257`](https://arxiv.org/abs/2412.20257).
3. **Assanioussi, M., & Zeiß, M. (2026)** — *Coarse-grained models for loop quantum gravity and their renormalization*, arXiv: [`2608.31152`](https://arxiv.org/abs/2608.31152) (Aug 31, 2026).

## Comparison with known results

- **Prior Physics Commons submissions**: Queried GitHub API (`OpenRSI-Foundation/physics-commons` for `"[PC-1672]"`, `"PC-1672"`, `"PC-001672"`): **0 prior submissions**.
- **Best published results before this work**:
  1. Guedes et al. (`2412.20272`, `2412.20257`) evaluated `Const4` only on $j_1=j_2=j_3=j_4=1/2$ ($i=0,1$) up to 2nd order in $N$ ($c_0 = 2^{-1/4} \approx 0.840896$, $c_2 = -5.636811$, crossing $V=0$ at $|N| \approx 0.386$), comparing against 2-loop fixed-graph structures (`NONConst4`) where ladder $i=1$ deviated by nearly an order of magnitude, and noted that higher spins and higher orders were computationally prohibitive in Mathematica ($\sim 169\text{ s}$ per step at $j=1/2$, $\sim 6544\text{ s}$ at $j=1$).
  2. Assanioussi & Zeiß (`2608.31152`) defined the loop-preserving coarse-graining projections $\mathcal{I}_{n,p}$, effective Hamiltonian $\check{H}_n[\{\lambda_c\}]$, and polar refinement maps $\mathcal{E}_{k,m}$, leaving both the explicit evaluation of $\mathcal{E}_{k,m}$ and the behavior of graph-changing vs. graph-preserving couplings under renormalization open.
- **What is new in this work**:
  1. **Exact analytical ratio law for all spins (Theorem 1)**: Replaces the two spin-$1/2$ case studies with an exact closed-form rational formula $R_{\Delta a,\Delta b}$ explaining every case in Guedes et al. ($0$, $1/2$, $1/18$, and $2/3$), identifying and fixing a disjoint-loop Hermiticity bug in `GC_canonicalLQG.nb` (`norm_err = 1.117 -> 2.7e-15`), proving the spin-independent $R_{K_5} = 8/9$ deficit on homogeneous regular-tetrahedron $K_5$ for all $j \in \frac{1}{2}\mathbb{N}^+$, and extending exact numerical computations of $\hat{V}$, $\hat{A}$, and $\cos\hat{\theta}_{13}$ up to $j=5$ (and 6th-order / Krylov unitary volume curves at $j=1/2$, resolving the 2nd-order $V=0$ crossing artifact).
  2. **Exact $O(N^4)$ no-go bound & closed $K_5$ interference (Theorem 2)**: Proves that even when $R \to 1$ at $O(N^2)$ ($j\to\infty, \varepsilon/j\to 0$), single-loop 2-step dynamics still deviates by $\ge 9/8$ ($+12.5\%$), and demonstrates via the first exact Hermitian closed $K_5$ GP implementation that adjacent shared-leg loop pairs interfere constructively (`+33%` to `+57%`), driving $c_4^{\mathrm{gp}}/c_4^{\mathrm{gc}} = +1.376$ at $j=1$.
  3. **Exact $\mathbb{Z}_2$ parity obstruction on coherent states (Theorem 3)**: Proves that no fixed-graph semiclassical coherent state—even at $j \to \infty$—can match the $O(N)$ drift of $\hat{C}_s^{\mathrm{gp}}$ under $\hat{C}_s^{\mathrm{gc}}$, and quantifies $74\%$–$85\%$ depth-2 leakage on 1-loop dressed coherent states.
  4. **Exact Betti-number RG decoupling & explicit flow evaluation (Theorem 4)**: Proves $[\mathcal{E}_{k,m},\hat{L}]=0$ for all $(n,p)$ in `2608.31152`—establishing that loop-preserving coarse-graining cannot absorb $\check{H}_E^\pm$ into graph-preserving couplings—constructs the first explicit $SU(2)$ ($L=2$) and 3-level $U(1)$ ($n=1\to 2\to 3$) refinement isometries, and shows that $\lambda_E^+$ remains $O(1)$–relevant ($\lambda_{\mathrm{gc}}(3\to 1) = 1.09$–$4.82$) rather than flowing to zero.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-103 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
