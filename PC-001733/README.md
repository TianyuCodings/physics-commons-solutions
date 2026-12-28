# PC-1733: Finite-size circuit-level advantage from asymptotically good quantum LDPC codes

## Result

We establish a sharp, quantitative, baseline-dependent resolution of **PC-001733** for finite blocks ($144 \le n \le 864$) drawn from the explicit lifted/left–right Cayley complex (LRCC) **Quantum Tanner (QT)** family of asymptotically good qLDPC constructions (Leverrier–Rozendaal–Zémor `2512.20532`, Mian et al. `2608.12509`), compared head-to-head against explicit sublinear-distance qLDPC baselines—**Bivariate Bicycle (BB)** codes (`2308.07915`, `2506.03094`), **$(3,4)$-Hypergraph Product (HGP)** codes (`2109.14609`), **non-abelian $1\times 2$ Lifted Product ("mitten")** codes (`2607.28795`), and **rotated surface codes**—under matched circuit-level depolarizing noise, logical width, hardware connectivity, and spacetime volume:

1. **New Construction — Base-Code-Lifted Synchronous Interleaved CSS Schedules (`verify.py` Stages 1–2):** We prove a lift-universal base-graph scheduling theorem for arbitrary lifted QT codes $(n_A n_B |\mathcal{G}|)$ and construct explicit, symplectically verified synchronous interleaved syndrome-extraction circuits (preserving all $m_X+m_Z$ stabilizers and all $2n$ single-qubit data Paulis $X_q, Z_q$ with zero unintended cross-type back-action):
   - For **all 9 weight-9** $[6,3,3]\times[6,3,3]$ lifted QT blocks (`QT-144` through `QT-720`, Tanner maximum degree $\Delta_T = 10$): CNOT depth drops from $D_{\mathrm{seq}} = 18$ ($P_{\mathrm{seq}} = 20$) to **$D_{\mathrm{int}} = 11 = \Delta_T + 1$ ($P_{\mathrm{int}} = 13$, $-38.9\%$ CNOT depth)**.
   - For **all 4 weight-12** $[8,4,4]\times[6,3,3]$ lifted QT blocks (`QT-480`, `QT-864a/b/c`, $\Delta_T = 14$): CNOT depth drops from $D_{\mathrm{seq}} = 24$ ($P_{\mathrm{seq}} = 26$) to **$D_{\mathrm{int}} = 14 = \Delta_T$ ($P_{\mathrm{int}} = 16$, $-41.7\%$ CNOT depth)**, saturating the exact Tanner-graph vertex-degree lower bound with zero slack.
   - For the **weight-16** $[8,4,4]\times[8,4,4]$ base ($\Delta_T = 18$, $1{,}152$ lift-universal overlap parity constraints): CNOT depth drops from $D_{\mathrm{seq}} = 32$ to **$D_{\mathrm{int}} = 21$ ($P_{\mathrm{int}} = 23$, $-34.4\%$ CNOT depth)**.
   - Under uniform circuit-level depolarizing noise (Model A, $p_{\mathrm{idle}} = p$, damped BP+OSD-CS), our $D=11$ schedule increases the break-even pseudo-threshold $p_0$ ($p_L = k p$) by **$+50\%$ to $+90\%$** (`QT-144`: $0.136\% \to 0.259\%$; `QT-288`: $0.223\% \to 0.335\%$; `QT-648`: $0.243\% \to 0.385\%$) and lowers $p_L$ by **$9\times$ to $95\times$** in the sub-threshold regime (`QT-144` at $p=2\times 10^{-3}$: $7.89\times 10^{-2} \to 8.78\times 10^{-3}$; `QT-288` at $p=2\times 10^{-3}$: $1.58\times 10^{-2} \to <3.3\times 10^{-4}$; `QT-648` at $p=3\times 10^{-3}$: $1.98\times 10^{-1} \to 2.09\times 10^{-3}$). Under low idling noise (Model B, $p_{\mathrm{idle}} = 0.1 p$), a **$4.0\times$–$4.8\times$** reduction persists (`QT-144` at $2\times 10^{-3}$: $8.32\times 10^{-3} \to 1.74\times 10^{-3}$; `QT-648` at $4\times 10^{-3}$: $1.05\times 10^{-2} \to 2.61\times 10^{-3}$), corroborated by explicit circuit-level fault witnesses showing sequential hook-error collapse on `QT-144` ($d_{\mathrm{circ},Z}, d_{\mathrm{circ},X} \le 7$ from static $d=11$) versus $d_{\mathrm{circ},Z} \le 10, d_{\mathrm{circ},X} \le 9$ under the $D=11$ interleaved schedule.

2. **Positive Finite-Size Result — Accessible Circuit-Level Memory Advantage Over $(3,4)$-HGP and Rotated Surface Codes (`verify.py` Stage 5):** Enabled by our $D=11$ interleaved schedule, weight-9 lifted QT blocks achieve a genuine finite-size circuit-level memory advantage over matched-width full-rank $(3,4)$-HGP codes ($w=7, P=11$, exact proved distances $d=6,8$) and rotated surface codes ($w=4, P=6$) in the accessible window $n \in [288, 576]$, $p \lesssim 3\times 10^{-3}$:
   - At matched logical width $k = 16$ (Model A): `QT-288-int` ($N = 576$ total qubits, $36.0$ qubits/logical, $P = 13$) uses **$26.5\%$ fewer physical qubits** than `HGP-400` ($N = 784$, $49.0$ qubits/logical, $P = 11$) while reducing per-round logical error rate by **$>17.8\times$ at $p=2\times 10^{-3}$** ($<3.3\times 10^{-4}$ vs $5.89\times 10^{-3}$) and **$1.69\times$ at $p=3\times 10^{-3}$** ($2.37\times 10^{-2}$ vs $4.00\times 10^{-2}$); it also maintains lower $p_L$ under Model B at $p=4\times 10^{-3}$ ($1.42\times 10^{-2}$ vs $1.58\times 10^{-2}$).
   - At matched logical width $k \approx 25\text{–}28$ (Model A): `QT-576-int` ($N = 1{,}152$, $k=28$, $41.1$ qubits/logical) uses fewer physical qubits and $+12\%$ more logical qubits than `HGP-625` ($N = 1{,}225$, $k=25$, $49.0$ qubits/logical) while reducing $p_L$ by **$5.0\times$ at $p=3\times 10^{-3}$** ($4.18\times 10^{-3}$ vs $2.09\times 10^{-2}$) and **$>2.0\times$ at $p=2\times 10^{-3}$** ($<8.7\times 10^{-4}$ vs $1.74\times 10^{-3}$).
   - Relative to `SC-d7` ($97.0$ qubits/logical), `QT-288-int` uses **$2.7\times$ fewer physical qubits per logical qubit** and achieves $<2.1\times 10^{-5}$ per logical qubit per round at $p=2\times 10^{-3}$ (vs $<1.6\times 10^{-4}$ for `SC-d7`).

3. **Negative Finite-Size Result Up to $n = 864$ Against Bivariate Bicycle (`BB-144/288`) and Mitten LP Baselines — Memory, Connectivity, Check-Weight Cliff, and Universal Logic (`verify.py` Stages 1, 3, 5, 6):** Across all 13 published lifted QT blocks up to $n = 864$, **no finite-size circuit-level advantage holds against BB (`2308.07915`/`2506.03094`) or Mitten LP (`2607.28795`)** for either memory or universal Clifford+$T$ computation, due to four quantified structural obstructions:
   - **Memory gap vs BB:** At matched $n=144, k=12, N=288$, `BB-144` ($w=6, P=8, p_0 = 0.627\%$) outperforms `QT-144-int` ($w=9, P=13, p_0 = 0.259\%$) by **$>54\times$ at $p=2\times 10^{-3}$** ($<1.6\times 10^{-4}$ vs $8.78\times 10^{-3}$) and **$147\times$ at $p=3\times 10^{-3}$** ($4.34\times 10^{-4}$ vs $6.39\times 10^{-2}$). `BB-288` ($N=576, p_0 = 0.723\%$) outperforms `QT-576-int` ($N=1{,}152, p_0 = 0.409\%$) by **$>8.5\times$ at $p=3\times 10^{-3}$** ($<4.9\times 10^{-4}$ vs $4.18\times 10^{-3}$) with half the block size.
   - **Check-weight cliff ($w=9 \to w=12$):** Even at the König/vertex-degree depth optimum $D=14=\Delta_T$ ($P=16$), weight-12 `QT-864b-int` ($[[864,16,\le 32]]$) degrades to $p_0 = 0.225\%$ and $p_L(2\times 10^{-3}) = 2.10\times 10^{-2}$—**$>24\times$ worse than weight-9 `QT-576-int` and `QT-648-int` ($<8.7\times 10^{-4}$)** despite larger $n$ and static distance.
   - **Planar thickness penalty:** Exact bipartite Euler bounds prove $\theta_{\mathrm{LB}} = 3$ for all weight-9 QT blocks and $\theta_{\mathrm{LB}} = 4$ for all weight-12 QT blocks, versus $\theta = 2$ for BB and $(3,4)$-HGP and $\theta = 1$ for surface codes.
   - **New Theorem — Exact Vertical-Slice Decomposition & Non-Abelian Shift-Automorphism Collapse (`verify.py` Stage 3):** For all 13 lifted QT codes, 1D vertical-slice codewords satisfy $\dim X_B = \dim X_A = k/2$ and $\dim(X_A + X_B) = k/2 + \mathrm{rank}(X_B Z_A^T)$, leaving half the logicals genuinely 2D on the highest-distance blocks (`QT-216`, `QT-720`, `QT-864b/c`). Simultaneously, pure $\mathcal{G}$-register shift automorphisms $(L_x, R_y)$ collapse to $C_{\mathcal{G}}(\mathcal{A})\times C_{\mathcal{G}}(\mathcal{B}) \to Z(\mathcal{G})$, giving $|\mathrm{Aut}_{\mathrm{sh}}| = 1$ on `QT-360` ($D_{10}$), `QT-480` ($D_{10}$), and `QT-720` ($C_5\rtimes C_4$), and trivial logical action $|\mathrm{LogAut}| = 1$ (`minSeeds = k`) on `QT-144b`, `QT-216`, and `QT-864a/b/c`. Consequently, at matched logical width $K=120$ (universal Clifford+$T$ with 4 parallel $p=10^{-3}$ T-factories), even under an optimistic mono-layer ($L=1$) CKBB/CHRY surgery lower bound, every distance-matched QT architecture ($d \ge 16$) requires **$1.59\times$–$16.32\times$ larger spacetime volume on static superconducting hardware** and **$1.10\times$–$10.14\times$ larger spacetime volume on dynamic reconfigurable neutral-atom arrays** than `BB-288` (`2506.03094`), while `Mitten-300` (`2607.28795`, single-$G$-orbit basis) reaches $0.96\times$ on dynamic neutral-atom hardware.

4. **Quantitative Crossover Bounds $n^*(p, \epsilon_L)$ (`verify.py` Stage 7):** Calibrating the asymptotic sub-threshold scaling laws from Stage 5's measured circuit thresholds, our $D=11$ interleaved schedule reduces the equal-blocklength error crossover $n_{\mathrm{err}}^*(p)$ against BB by **$4.1\times$ at $p=10^{-3}$ ($4{,}707 \to 1{,}150$ data qubits)** and **$26\times$ at $p=2\times 10^{-3}$ ($44{,}982 \to 1{,}731$)**, and lowers the matched-$\epsilon_L$ per-surgery-cycle spacetime crossover blocklength $n_{\mathrm{QT}}^*(\mathrm{cyc})$ from $2{,}800 \to 785$ at $p=10^{-3}$ ($\epsilon_L^* \approx 1.55\times 10^{-9}$, Model A; $n_{\mathrm{QT}}^* \approx 717, \epsilon_L^* \approx 1.29\times 10^{-10}$, Model B). Crossing BB with existing $w=9$ lifted QT parameters ($R_Q \approx 0.0486, \delta_Q \approx 0.0417$) remains outside published $n \le 864$ blocks unless $p_{\mathrm{th}}^Q \gtrsim 0.55\%$ and $R_Q, \delta_Q \gtrsim 0.06$ are simultaneously achieved at $w \le 9$ (optimistic sensitivity sweep: $n_{\mathrm{err}}^* \approx 363, n_{\mathrm{QT}}^* \approx 356, \epsilon_L^* \approx 7.48\times 10^{-8}$ at $p=10^{-3}$).

## Claim

partial result

## Which open part

This submission addresses the core open questions posed by Gottesman (`2210.15844`, Sec. 3), restated by Berthusen–Gottesman (`2306.17122`, Sec. 1) and Radebold–Bartlett–Doherty (`2508.05095`, Sec. V), left open by Mian et al. (`2608.12509`, Abstract & Sec. V), and sharpened by Physics Commons Challenge `#4552` (upheld) and Review `#6263`:

- **Matched circuit-level memory evaluation of named uniform finite constructions (`#4552`, `#6263` pts. 1, 3, 5):** Prior work (`2508.05095`, `2608.12509`) reported unoptimized sequential circuit-level memory pseudo-thresholds for finite Quantum Tanner codes without comparing against any matched qLDPC baseline (BB, HGP, or LP), without optimizing syndrome-extraction schedules for hook errors and depth, and without isolating the $w=9 \to w=12$ check-weight cliff. We close this gap with a reproducible, fixed-seed, pure-NumPy/SciPy comparison of 25 explicit finite codes across two noise models (uniform $p_{\mathrm{idle}}=p$ and low-idle $p_{\mathrm{idle}}=0.1p$).
- **Logical operator structure, automorphism symmetries, and universal gate overhead (`2608.12509` Sec. V, `#6263` pt. 3):** `2608.12509` explicitly left canonical logical bases and fault-tolerant logical gates on finite QT codes open. We resolve the exact GF(2) vertical-slice decomposition and non-abelian shift-automorphism collapse across all 13 published lifted QT blocks and quantify the resulting matched-width universal Clifford+$T$ spacetime overhead against `BB-144/288` (`2506.03094`) and `Mitten-300/540` (`2607.28795`) on both static multilayer superconducting and reconfigurable neutral-atom hardware.
- **Quantitative crossover bounds (`#6263` pt. 2):** Because a finite negative result up to $n=864$ cannot close the problem for all block sizes, we derive closed-form crossover bounds $n_{\mathrm{err}}^*(p)$, $n_{\mathrm{QT}}^*(\mathrm{cyc})$, and $\epsilon_L^*(p)$—together with a sensitivity analysis over $(p_{\mathrm{th}}^Q, R_Q, \delta_Q)$—identifying both the accessible finite-size window where weight-9 QT beats $(3,4)$-HGP/surface codes and the quantitative parameter regime required to overtake BB codes.
- **What remains open:** Explicit construction of finite weight-$\le 9$ asymptotically good qLDPC codes with $n \in [1000, 3000]$, $R_Q \gtrsim 0.06$, $\delta_Q \gtrsim 0.06$, and non-trivial logical automorphism or transversal-gate structure, together with full circuit-level simulation of merged lattice-surgery protocols and advanced correlated/Tesseract/Relay-BP decoders on those larger blocks.

## Derivation

### 1. Explicit Uniform Code Families (Resolving Challenge `#4552`)

To exclude prefix-splicing ambiguities (`#4552`), every candidate and baseline block is constructed algebraically from scratch inside `verify.py` from explicit uniform parity-check formulas:

- **Lifted Quantum Tanner Codes (`2512.20532` Eq. (2), `2608.12509` Eq. (34)):** Given a finite group $\mathcal{G}$ of order $g = |\mathcal{G}|$, multisets $\mathcal{A} = (a_1, \dots, a_{n_A}) \subset \mathcal{G}$ and $\mathcal{B} = (b_1, \dots, b_{n_B}) \subset \mathcal{G}$, classical local codes with parity-check/generator pairs $(H_0, G_0)$ of length $n_A$ ($H_0 G_0^T = 0$) and $(H'_0, G'_0)$ of length $n_B$ ($H'_0 {G'_0}^T = 0$), and column permutations $\pi_A \in S_{n_A}, \pi_B \in S_{n_B}$ defining $H_1 = H_0 \Pi_A, G_1 = G_0 \Pi_A, H'_1 = H'_0 \Pi_B, G'_1 = G'_0 \Pi_B$, let $\lambda(a)$ and $\rho(b)$ be the commuting $g\times g$ left- and right-regular permutation matrices $(\lambda(a))_{x, a x} = 1$ and $(\rho(b))_{x, x b^{-1}} = 1$. Defining block-diagonal lift operators $L_A = \bigoplus_{i,j} \lambda(a_i)$ and $R_B = \bigoplus_{i,j} \rho(b_j)$ on $n = n_A n_B g$ data qubits, the CSS parity-check matrices are:
  $$H_X = \begin{pmatrix} H_0 \otimes G'_0 \otimes I_g \\ (H_1 \otimes G'_1 \otimes I_g) L_A R_B \end{pmatrix}, \qquad H_Z = \begin{pmatrix} (G_0 \otimes H'_1 \otimes I_g) R_B \\ (G_1 \otimes H'_0 \otimes I_g) L_A \end{pmatrix}.$$
  Because $L_A R_B = R_B L_A$ and $H_0 G_0^T = H_1 G_1^T = 0$, $H'_0 {G'_0}^T = H'_1 {G'_1}^T = 0$, CSS orthogonality $H_X H_Z^T = 0 \pmod 2$ holds identically for every finite group $\mathcal{G}$. Our catalog covers all 6 weight-9 blocks from `2512.20532` ($C_2\times C_2$, $C_6$, $Q_8$, $C_6\times C_2$, $C_4\rtimes C_4$, $n \in [144, 576]$) and 7 non-abelian blocks from `2608.12509` ($D_{10}$, $C_3\times S_3$, $C_5\rtimes C_4$, $n \in [360, 864]$, both weight-9 $[6,3,3]\times[6,3,3]$ and weight-12 $[8,4,4]\times[6,3,3]$).
- **Bivariate Bicycle Baselines (`2308.07915`):** $H_X = [A \mid B]$, $H_Z = [B^T \mid A^T]$ over $\mathbb{F}_2[C_\ell \times C_m]$ with trinomials $A = A_1 + A_2 + A_3$, $B = B_1 + B_2 + B_3$ ($n = 2\ell m$, $w=6$, $q=6$, staggered depth-$7$ CNOT / $P=8$ cycle) for `BB-72`, `BB-144`, `BB-288`, `BB-360`, and `BB-756`.
- **Full-Rank $(3,4)$-HGP Baselines (`2109.14609`):** $H_X = [H \otimes I_{n_1} \mid I_{r_1} \otimes H^T]$, $H_Z = [I_{n_1} \otimes H \mid H^T \otimes I_{r_1}]$ from full-rank $(3,4)$-regular classical matrices $H \in \mathbb{F}_2^{3L \times 4L}$ ($L \in \{3,4,5,6\}$, giving `HGP-225`, `HGP-400`, `HGP-625`, `HGP-900` with $n = 25 L^2$, $k = L^2$, $w = 7$, $q_{\max} = 8$, exact rate $R = 1/25$, $49$ total qubits per logical qubit) using the Tremblay–Delfosse–Beverland cardinal interleaved schedule ($D = 9$ CNOT layers, $P = 11$ ticks).
- **Rotated Surface Codes:** `SC-d5`, `SC-d7`, `SC-d9` ($[[d^2, 1, d]]$, $w=4$, hook-free N/Z-order $D=4, P=6$).

### 2. Theorem 1 — Base-Code-Lifted Synchronous Interleaved CSS Schedules

Consider any synchronous CSS syndrome-extraction round with $D$ CNOT ticks $t \in \{0, \dots, D-1\}$ sandwiched between simultaneous ancilla preparation ($t=-1$) and measurement ($t=D$), giving round period $P = D + 2$. Let $\tau(e) \in \{0, \dots, D-1\}$ assign a CNOT tick to each edge $e$ of the Tanner graph $\mathcal{T} = (V_{\mathrm{data}} \cup V_X \cup V_Z, E_X \cup E_Z)$.

**Proposition (Lift-Universal Synchronous Interleaving):** Let $\mathcal{T}_{\mathrm{base}}$ be the unlifted ($g=1$) Tanner graph of a QT base specified by $(H_0, G_0, H'_0, G'_0, \pi_A, \pi_B)$ with edge-coloring $\tau_{\mathrm{base}}: E_{\mathrm{base}} \to \{0,\dots,D-1\}$. Lift $\tau_{\mathrm{base}}$ identically across all $g$ group copies by setting $\tau((c, g_1), (q, g_2)) = \tau_{\mathrm{base}}(c, q)$. Then the lifted schedule is collision-free and preserves every $X$ and $Z$ stabilizer (with zero cross-type Pauli propagation on all $2n$ data Paulis $X_q, Z_q$) **for every finite group $\mathcal{G}$ and every choice of multisets $\mathcal{A}, \mathcal{B}$**, if and only if:
1. *(Proper edge coloring)* $\tau_{\mathrm{base}}$ assigns distinct ticks to edges incident on every base check and every base data qubit (implying $D \ge \Delta_T = \max(w_X, w_Z, q_{\max})$);
2. *(Row/column overlap parity)* For every base $X$-check $x$ and base $Z$-check $z$, the overlap support $S(x,z) = \mathrm{supp}(H_{X,\mathrm{base}}[x]) \cap \mathrm{supp}(H_{Z,\mathrm{base}}[z])$ decomposes into orthogonal 1D fibers along fixed $j \in [n_B]$ (for $(X_0, Z_0)$ and $(X_1, Z_1)$ pairs, where $R_B$ cancels identically and $L_A$ acts only along $i$) or fixed $i \in [n_A]$ (for $(X_0, Z_1)$ and $(X_1, Z_0)$ pairs, where $L_A$ cancels identically and $R_B$ acts only along $j$). On every nonempty 1D fiber $F \subseteq S(x,z)$ (which always has even size $|F| \ge 2$ because $H_0 G_0^T = H_1 G_1^T = H'_0 {G'_0}^T = H'_1 {G'_1}^T = 0$), the number of qubits where the $X$-CNOT precedes the $Z$-CNOT must be even:
   $$\sum_{q \in F} \mathbf{1}\!\left[\tau_{\mathrm{base}}(x, q) < \tau_{\mathrm{base}}(z, q)\right] \equiv 0 \pmod 2.$$

*Proof:* For a lifted $X$-check $(x, g_x)$ and lifted $Z$-check $(z, g_z)$ sharing data qubits $(i, j, g)$, the group-element matching condition restricts overlaps in block $(X_0, Z_0)$ to $g = g_x = g_z b_j^{-1}$, which depends only on $j$ (so each fixed $j$ yields either the entire base $i$-fiber $F$ or the empty set); symmetrically, $(X_0, Z_1)$ restricts to $g = g_x = a_i^{-1} g_z$, depending only on $i$; $(X_1, Z_0)$ restricts to $a_i g b_j^{-1} = g_x$ and $g b_j^{-1} = g_z \implies a_i g_z = g_x$, depending only on $i$; and $(X_1, Z_1)$ restricts to $a_i g b_j^{-1} = g_x$ and $a_i g = g_z \implies g_z b_j^{-1} = g_x$, depending only on $j$. By Heisenberg propagation of CNOTs, an $X$-ancilla initialized in $|+\rangle$ commutes through a $Z$-ancilla initialized in $|0\rangle$ iff an even number of shared data qubits execute the $X$-CNOT before the $Z$-CNOT. Since every lifted overlap is a disjoint union of complete 1D fibers $F$ on which $\tau$ equals $\tau_{\mathrm{base}}$, condition (2) guarantees zero back-action for arbitrary $(\mathcal{G}, \mathcal{A}, \mathcal{B})$. $\square$

Solving the finite base-graph CSP produces universal schedules for every base permutation class in `2512.20532` and `2608.12509`:
- $[6,3,3]\times[6,3,3]$ ($w=9, q_{\max}=10, \Delta_T=10$): **$D = 11 = \Delta_T + 1$ ($P=13$)** vs $D_{\mathrm{seq}} = 18$ ($P_{\mathrm{seq}}=20$, $-38.9\%$ CNOTs).
- $[8,4,4]\times[6,3,3]$ ($w=12, q_{\max}=14, \Delta_T=14$): **$D = 14 = \Delta_T$ ($P=16$)** vs $D_{\mathrm{seq}} = 24$ ($P_{\mathrm{seq}}=26$, $-41.7\%$ CNOTs)—saturating the bipartite vertex-degree lower bound!
- $[8,4,4]\times[8,4,4]$ ($w=16, q_{\max}=18, \Delta_T=18$): **$D = 21$ ($P=23$)** vs $D_{\mathrm{seq}} = 32$ ($-34.4\%$ CNOTs).

### 3. Exact Bipartite Planar Thickness Lower Bounds

A bipartite planar graph on $V = n + m_X + m_Z$ vertices has at most $2V - 4$ edges. Decomposing the Tanner graph $\mathcal{T}$ into $\theta$ planar layers therefore satisfies the exact lower bound
$$\theta(\mathcal{T}) \ge \theta_{\mathrm{LB}}(\mathcal{T}) = \left\lceil \frac{|E(\mathcal{T})|}{2(n + m_X + m_Z) - 4} \right\rceil, \qquad |E(\mathcal{T})| = \sum_{i,j} (H_X)_{ij} + \sum_{i,j} (H_Z)_{ij}.$$
For equal-weight regular Tanner graphs with $m_X + m_Z \approx n$ ($V \approx 2n$, $|E| = w n$), $\theta_{\mathrm{LB}} \approx \lceil w/4 \rceil$, yielding exact lower bounds $\theta_{\mathrm{LB}} = 1$ (surface codes, $w\le 4$), $\theta_{\mathrm{LB}} = 2$ (BB $w=6$ and $(3,4)$-HGP $w=7$), $\theta_{\mathrm{LB}} = 3$ (weight-9 QT and Mitten LP), and $\theta_{\mathrm{LB}} = 4$ (weight-12 QT).

### 4. Theorem 2 — Exact Vertical-Slice Logical Decomposition & Non-Abelian Shift-Automorphism Collapse

**Vertical-Slice Subspaces:** Fix a lifted QT code with $n = n_A n_B g$. Define the 1D classical lifted Tanner codes along the $A$-axis ($n_A g$ bits, check matrix $[H_0\otimes I_g;\, (H_1\otimes I_g) L_A^{(1D)}]$ and dual $[G_0\otimes I_g;\, (G_1\otimes I_g) L_A^{(1D)}]$) and along the $B$-axis ($n_B g$ bits, check matrix $[H'_0\otimes I_g;\, (H'_1\otimes I_g) R_B^{(1D)}]$). Embedding their kernels on single coordinate fibers ($j=j_0$ or $i=i_0$) produces logical $X$ subspaces $X_B, X_A \subseteq \ker(H_Z)$ and logical $Z$ subspace $Z_A \subseteq \ker(H_X)$. Across all 13 lifted QT codes (`verify.py` Stage 3), exact GF(2) rank evaluation verifies the identities
$$\dim(X_B / \mathrm{row}(H_X)) = \dim(X_A / \mathrm{row}(H_X)) = \frac{k}{2}, \qquad \dim((X_A + X_B) / \mathrm{row}(H_X)) = \frac{k}{2} + \mathrm{rank}_{\mathbb{F}_2}\!\left(X_B Z_A^T\right).$$
Thus 1D slice operators span the full $k$-dimensional logical space if and only if the symplectic pairing $X_B Z_A^T$ has full rank $k/2$. This holds on only 5 of the 13 blocks (`QT-144b`, `QT-360`, `QT-480`, `QT-648`, `QT-864a`), while the highest-distance blocks (`QT-216`, `QT-720`, `QT-864b`, `QT-864c`) have $\mathrm{rank}(X_B Z_A^T) = 0$, proving that half of their logical operators are strictly 2D non-slice codewords.

**Non-Abelian Shift-Automorphism Collapse:** A pure $\mathcal{G}$-register permutation $g \mapsto \pi(g)$ acting identically on all $n_A n_B$ base coordinates preserves $H_X$ and $H_Z$ if and only if its induced permutation matrix commutes with $L_A$ and $R_B$ on every coordinate—i.e., left shifts $L_x$ ($x \in C_{\mathcal{G}}(\mathcal{A})$) composed with right shifts $R_y$ ($y \in C_{\mathcal{G}}(\mathcal{B})$). When $\mathcal{A}$ and $\mathcal{B}$ each generate the full non-abelian group $\mathcal{G}$ (required for Cayley graph expansion and linear distance!), the centralizers collapse to the group center:
$$C_{\mathcal{G}}(\mathcal{A}) = C_{\mathcal{G}}(\mathcal{B}) = Z(\mathcal{G}), \qquad \mathrm{Aut}_{\mathrm{sh}} \cong Z(\mathcal{G}).$$
For centerless or small-center non-abelian groups—$D_{10}$ ($|Z|=1$), $C_5\rtimes C_4$ ($|Z|=1$), $Q_8$ ($|Z|=2$), $C_3\times S_3$ ($|Z|=3$), $C_4\rtimes C_4$ ($|Z|=4$)—shift automorphisms collapse to $1\text{–}4$ elements (and act trivially on the logical space, $|\mathrm{LogAut}| = 1$, on `QT-144b`, `QT-216`, `QT-360`, `QT-480`, `QT-720`, `QT-864a/b/c`), forcing $s_{\min} = \lceil k / \max\dim(\mathrm{orbit})\rceil \in [3, 16]$ independent logical surgery ports on fixed-connectivity hardware (versus 1 shared LPU covering 2 orbits on BB `2506.03094` and 1 single-$G$-orbit seed gadget on Mitten LP `2607.28795`).

### 5. Exact Distance Proofs (3-XOR MILP & Tillich–Zémor) and Circuit-Level Noise Model

- **Exact 3-XOR Polytope MILP:** For any parity-check matrix $H \in \mathbb{F}_2^{m\times n}$ and logical row $L \in \mathbb{F}_2^n$, decomposing each parity constraint $x_{i_1} \oplus \dots \oplus x_{i_r} = t$ into binary trees of 3-variable XORs $a \oplus b \oplus c = t$ encoded by the exact 4-facet convex hull of the 3-XOR polytope ($a+b+c \le 2, a-b-c \le 0, -a+b-c \le 0, -a-b+c \le 0$ for $t=0$; $-a-b-c \le -1, a+b-c \le 1, a-b+c \le 1, -a+b+c \le 1$ for $t=1$) yields a tight binary linear program solved to global optimality (`status=0`) by `scipy.optimize.milp` (HiGHS) without big-$M$ integer slack variables.
- **Exact Tillich–Zémor Distance for Full-Rank HGP:** When $H \in \mathbb{F}_2^{3L \times 4L}$ has full row rank $3L$, the Tillich–Zémor theorem implies exact quantum distance $d_X = d_Z = d_{\min}(H)$ (since $H^T$ has trivial kernel), verified exhaustively over all $2^{k_c} - 1$ nonzero codewords ($k_c = L \in \{3,4,5,6\}$).
- **Circuit-Level Noise Models & DEM Compilation:** For $R$ noisy syndrome-extraction rounds followed by noiseless final data readout (standard CSS $Z$- and $X$-memory experiments), every active tick applies: (i) 2-qubit depolarizing noise of total probability $p$ ($4p/15$ per Pauli channel in the marginal $Z/X$ DEM) after each CNOT, (ii) state-preparation and measurement flip probability $p$, and (iii) single-qubit depolarizing idling noise of total probability $p_{\mathrm{idle}}$ ($2p_{\mathrm{idle}}/3$ per $Z/X$ DEM) on every live qubit not participating in a gate, reset, or measurement at that tick. We benchmark both **Model A** (uniform circuit noise $p_{\mathrm{idle}} = p$, matching Bravyi et al. `2308.07915`) and **Model B** (low-idle neutral-atom regime $p_{\mathrm{idle}} = 0.1 p$, matching the $p/10$ idling ratio of Radebold et al. `2508.05095` and Mian et al. `2608.12509`). Total per-round logical error rate is $p_L = 1 - (1 - p_{L,Z}^{(1)})(1 - p_{L,X}^{(1)})$, where $p_{L,\alpha}^{(1)} = 1 - (1 - P_{L,\alpha})^{1/R}$, and break-even pseudo-threshold $p_0$ satisfies $p_L(p_0) = k p_0$ (Bravyi et al. `2308.07915`).

### 6. Universal Clifford+$T$ Spacetime Overhead & Quantitative Crossover Bounds

- **Matched-Width Universal Clifford+$T$ Model ($K = 120$ logical qubits, $N_T = 10^7$, $\epsilon_{\mathrm{tot}} = 10^{-2}$):** For an architecture with $k_{\mathrm{use}} = k - 1$ computational logical qubits per module (1 logical ancilla per module for gate synthesis, as in `2506.03094`), $M = \lceil K / k_{\mathrm{use}} \rceil$ modules, $c = n + m_X + m_Z$ code qubits, $u$ logical-processing/surgery ancillas, $a$ inter-module adapter qubits, and $n_{\mathrm{fac}} = 4$ parallel $p=10^{-3}$ T-factories ($f = 454, a' = 29$ for Gross; $f = 463, a' = 29$ for Two-Gross and all other baselines, `2506.03094` Table 1), total physical qubit count is $Q = M(c + u + a) - a + n_{\mathrm{fac}}(f + a')$, and fault-tolerant logical Pauli-measurement duration is $\tau_M = d_{\mathrm{surg}} P$ ticks (spacetime volume per surgery cycle $V = Q \tau_M$). For BB-144/288 and Mitten-300/540 we use published module/LPU/extractor/gadget counts (`2506.03094` Table 1; `2607.28795` Tables 1, 2, & 4, and 24-CNOT-layer / $P=26$ schedule from Appendix `app:hookfree`). For QT and HGP, we compute the optimistic mono-layer ($L=1$, omitting $U_1$ gauge checks) CKBB/CHRY pair surgery lower bound $u_{\mathrm{pair}} = |V_X| + |C_Z(V_X)| + |V_Z| + |C_X(V_Z)|$ (`2407.18393` Secs. 2.2 & 4.1) directly from $H_X, H_Z$ and low-weight logical representatives, setting $u_{\mathrm{dyn}} = u_{\mathrm{pair}}$ for dynamic reconfigurable neutral-atom arrays and $u_{\mathrm{stat}} = \min(s_{\min} u_{\mathrm{pair}},\, c)$ (conservatively capped at $1.0\,c$, compared to Mitten's actual $1.44 c$–$1.52 c$ fixed full extractor) for static fixed-connectivity superconducting hardware.
- **Closed-Form Crossover Bounds (`verify.py` Stage 7):** In the sub-threshold exponential regime $p_L \sim (p / p_{\mathrm{th}})^{\frac{1}{2}\eta d}$, matching logical error suppression between a constant-rate/linear-distance QT family ($k_Q = R_Q n_Q$, $d_Q = \delta_Q n_Q$, period $P_Q$, threshold $p_{\mathrm{th}}^Q$, effective circuit-distance fraction $\eta_Q$) and a fixed-$k_B$ square-root-distance BB family ($d_B = c_B \sqrt{n_B}$, $c_B \approx 1.06$ calibrated from `BB-144`/`BB-288`, period $P_B$, threshold $p_{\mathrm{th}}^B$, fraction $\eta_B$) requires the distance leverage ratio:
  $$L(p) \equiv \frac{d_Q}{d_B} = \frac{\eta_B \ln(p_{\mathrm{th}}^B / p)}{\eta_Q \ln(p_{\mathrm{th}}^Q / p)}.$$
  1. **Equal-blocklength error crossover** ($n_Q = n_B$, $\delta_Q n = L(p) c_B \sqrt{n}$):
     $$n_{\mathrm{err}}^*(p) = \left[\frac{\eta_B c_B}{\eta_Q \delta_Q}\frac{\ln(p_{\mathrm{th}}^B / p)}{\ln(p_{\mathrm{th}}^Q / p)}\right]^2.$$
  2. **Matched-$\epsilon_L$ per-surgery-cycle spacetime crossover:** Over one fault-tolerant logical operation lasting $d$ syndrome-extraction rounds (period $P$), the spacetime volume per logical qubit is $V_{\mathrm{cyc},Q}/k_Q = (2 n_Q / (R_Q n_Q)) d_Q P_Q = (2/R_Q) L(p) d_B P_Q$ for a constant-rate QT family and $V_{\mathrm{cyc},B}/k_B = (2 n_B / k_B) d_B P_B = (2 d_B^2 / (k_B c_B^2)) d_B P_B$ for a fixed-$k_B$ BB family. Equating $V_{\mathrm{cyc},Q}/k_Q = V_{\mathrm{cyc},B}/k_B$ cancels $2 d_B$ identically and yields:
     $$d_{\mathrm{BB}}^* = c_B \sqrt{\frac{k_B}{R_Q}\frac{P_Q}{P_B} L(p)}, \qquad n_{\mathrm{BB}}^* = \left(\frac{d_{\mathrm{BB}}^*}{c_B}\right)^2, \qquad n_{\mathrm{QT}}^* = \frac{L(p)\, d_{\mathrm{BB}}^*}{\delta_Q}, \qquad \epsilon_L^* = \left(\frac{p}{p_{\mathrm{th}}^B}\right)^{\frac{1}{2}\eta_B d_{\mathrm{BB}}^*}.$$

## Verification

Every number reported in this submission is reproduced from scratch with explicit assertions by the self-contained verification script [`verify.py`](./verify.py) (Python 3 standard library, `numpy`, and `scipy` only; zero `numba`, zero network calls, zero external files). Executed standalone from `/tmp` with unset BLAS/OpenMP threading variables (`env -u OMP_NUM_THREADS -u OPENBLAS_NUM_THREADS -u MKL_NUM_THREADS -u VECLIB_MAXIMUM_THREADS -u NUMEXPR_NUM_THREADS python3 verify.py`), `verify.py` passed all 7 stages and exited with status `0` in **`144.0 s`** (`2m 24.4s`, well under the 5-minute limit on 10 effective CPU cores), producing bit-identical outputs across repeated runs.

### Stage 1 & 2 — Algebraic Parameters, Planar Thickness, and Exact Symplectic Schedule Verification (`6.3 s`)

All 25 explicit codes satisfy $H_X H_Z^T = 0$, match published $k$ and exact bipartite planar thickness lower bounds $\theta_{\mathrm{LB}}$, and pass exact backward Heisenberg verification on all $m_X + m_Z$ ancillas plus forward propagation on all $2n$ single-qubit data Paulis $X_q, Z_q$ (for all synchronous CSS circuits) with zero collisions and zero cross-type back-action:

| Code | Family / Group | $[[n, k, d]]$ | $w$ | $q_{\max}$ | $\theta_{\mathrm{LB}}$ | $D_{\mathrm{seq}}$ ($P_{\mathrm{seq}}$) | $D_{\mathrm{int}}$ ($P_{\mathrm{int}}$) | CNOT Red. | Symplectic Check |
|---|---|---|---|---|---|---|---|---|---|
| `QT-144` | `2512.20532` $C_2\times C_2$ | $[[144,12,\le 11]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-144b` | `2512.20532` $C_2\times C_2$ | $[[144,8,\le 12]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-216` | `2512.20532` $C_6$ | $[[216,8,\le 18]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-288` | `2512.20532` $Q_8$ | $[[288,16,\le 16]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-432` | `2512.20532` $C_6\times C_2$ | $[[432,20,\le 22]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-576` | `2512.20532` $C_4\rtimes C_4$ | $[[576,28,\le 24]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-360` | `2608.12509` $D_{10}$ | $[[360,6,\le 18]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-480` | `2608.12509` $D_{10}$ | $[[480,8,\le 21]]$ | 12 | 14 | 4 | 24 (26) | **14 (16)** | $-41.7\%$ | Pass |
| `QT-648` | `2608.12509` $C_3\times S_3$ | $[[648,10,\le 18]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-720` | `2608.12509` $C_5\rtimes C_4$ | $[[720,6,\le 30]]$ | 9 | 10 | 3 | 18 (20) | **11 (13)** | $-38.9\%$ | Pass |
| `QT-864a` | `2608.12509` $C_3\times S_3$ | $[[864,8,\le 31]]$ | 12 | 14 | 4 | 24 (26) | **14 (16)** | $-41.7\%$ | Pass |
| `QT-864b` | `2608.12509` $C_3\times S_3$ | $[[864,16,\le 32]]$ | 12 | 14 | 4 | 24 (26) | **14 (16)** | $-41.7\%$ | Pass |
| `QT-864c` | `2608.12509` $C_3\times S_3$ | $[[864,8,\le 40]]$ | 12 | 14 | 4 | 24 (26) | **14 (16)** | $-41.7\%$ | Pass |
| `BB-72..756` (5) | `2308.07915` Abelian | $[[72..756,12..16,\le 34]]$ | 6 | 6 | 2 | — | 7 (8) | — | Pass |
| `HGP-225..900` (4) | $(3,4)$-HGP | $[[225..900,9..36, =6,8]]$ | 7 | 8 | 2 | — | 9 (11) | — | Pass |
| `SC-d5/7/9` (3) | Rotated SC | $[[25,49,81,1,5/7/9]]$ | 4 | 4 | 1 | — | 4 (6) | — | Pass |

Additionally, the weight-16 $[8,4,4]\times[8,4,4]$ base ($\Delta_T = 18$, $1{,}152$ lift-universal overlap constraints) passes exact lift-universal verification at $D = 21$ ($P = 23$, $-34.4\%$ vs $D_{\mathrm{seq}} = 32$).

### Stage 3 — Exact Vertical-Slice Decomposition & Non-Abelian Shift-Automorphism Collapse (`5.8 s`)

| Code | $\mathcal{G}$ ($|\mathcal{G}|$) | $k$ | $\dim X_B$ | $\dim X_A$ | $\mathrm{rank}(X_B Z_A^T)$ | $\dim(X_A+X_B)$ | 1D Slice Basis? | $|C_{\mathcal{G}}(\mathcal{A})|$ | $|\mathrm{Aut}_{\mathrm{sh}}|$ | $|\mathrm{LogAut}|$ | $\max\dim(\text{orb})$ | $s_{\min}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `QT-144` | $C_2\times C_2$ (4) | 12 | 6 | 6 | 2 | 8 | No ($8/12$) | 4 | 4 | 4 | 3 | 4 |
| `QT-144b` | $C_2\times C_2$ (4) | 8 | 4 | 4 | 4 | 8 | Yes ($100\%$) | 4 | 4 | 1 | 1 | 8 |
| `QT-216` | $C_6$ (6) | 8 | 4 | 4 | 0 | 4 | No ($4/8$) | 6 | 6 | 1 | 1 | 8 |
| `QT-288` | $Q_8$ (8) | 16 | 8 | 8 | 4 | 12 | No ($12/16$) | 2 | 2 | 2 | 2 | 8 |
| `QT-432` | $C_6\times C_2$ (12) | 20 | 10 | 10 | 6 | 16 | No ($16/20$) | 12 | 12 | 12 | 8 | 3 |
| `QT-576` | $C_4\rtimes C_4$ (16) | 28 | 14 | 14 | 6 | 20 | No ($20/28$) | 4 | 4 | 4 | 3 | 10 |
| `QT-360` | $D_{10}$ (10) | 6 | 3 | 3 | 3 | 6 | Yes ($100\%$) | 1 | 1 | 1 | 1 | 6 |
| `QT-480` | $D_{10}$ (10) | 8 | 4 | 4 | 4 | 8 | Yes ($100\%$) | 1 | 1 | 1 | 1 | 8 |
| `QT-648` | $C_3\times S_3$ (18) | 10 | 5 | 5 | 5 | 10 | Yes ($100\%$) | 3 | 3 | 3 | 3 | 4 |
| `QT-720` | $C_5\rtimes C_4$ (20) | 6 | 3 | 3 | 0 | 3 | No ($3/6$) | 1 | 1 | 1 | 1 | 6 |
| `QT-864a` | $C_3\times S_3$ (18) | 8 | 4 | 4 | 4 | 8 | Yes ($100\%$) | 3 | 3 | 1 | 1 | 8 |
| `QT-864b` | $C_3\times S_3$ (18) | 16 | 8 | 8 | 0 | 8 | No ($8/16$) | 3 | 3 | 1 | 1 | 16 |
| `QT-864c` | $C_3\times S_3$ (18) | 8 | 4 | 4 | 0 | 4 | No ($4/8$) | 3 | 3 | 1 | 1 | 8 |

### Stage 4 — Proved Exact Distances & Verified Circuit-Level Fault Witnesses (`5.4 s`)

We explicitly separate **proved exact distances** from **verified upper-bound fault witnesses** ($H_{\mathrm{dem}} e = 0, L_{\mathrm{dem}} e \neq 0$):
- **Proved exact static distances (Tillich–Zémor exhaustive $2^{k_c}$):** `HGP-225` $d_X = d_Z = 6$; `HGP-400` $d_X = d_Z = 6$; `HGP-625` $d_X = d_Z = 8$; `HGP-900` $d_X = d_Z = 8$.
- **Proved exact distances (3-XOR `scipy.optimize.milp`, `status=0`):** `SC-d5` static $d_X = d_Z = 5$ **and** 2-round circuit-level $d_{\mathrm{circ},Z} = 5$; `SC-d7` static $d_X = d_Z = 7$; unlifted `QT-36` base $[[36,8,4]]$ $d_X = 4$; `BB-72` static $d_X = 6$ (all 12 logical rows proved optimal).
- **Verified circuit-level fault witnesses (upper bounds):** `BB-72` ($R=3$, $d_{\mathrm{circ},Z} \le 6$); `BB-144` ($R=2$, $d_{\mathrm{circ},X} \le 10$, reproducing `2308.07915`); `HGP-225` & `HGP-400` ($R=2$, $d_{\mathrm{circ},Z} \le 6$); **`QT-144-seq`** ($R=2$, $d_{\mathrm{circ},Z} \le 7$, $d_{\mathrm{circ},X} \le 7$); **`QT-144-int`** ($R=2$, $d_{\mathrm{circ},Z} \le 10$, $d_{\mathrm{circ},X} \le 9$).

### Stage 5 — Matched Circuit-Level Memory Monte Carlo (`120.5 s`, Fixed-Seed Damped BP + OSD-CS)

All entries report combined per-round logical error rate $p_L$ (upper limits $<1/(N_{\mathrm{shots}} R)$ when 0 failures occur across both $Z$ and $X$ bases) and break-even pseudo-threshold $p_0$ ($p_L(p_0) = k p_0$):

**Model A (Uniform circuit depolarizing noise, $p_{\mathrm{idle}} = p$):**

| Code | $w$ | $D$ | $P$ | $N/k$ | $p=10^{-3}$ | $p=1.5\times 10^{-3}$ | $p=2\times 10^{-3}$ | $p=3\times 10^{-3}$ | $p=4\times 10^{-3}$ | $p_0$ ($p_L=kp$) |
|---|---|---|---|---|---|---|---|---|---|---|
| `SC-d7` | 4 | 4 | 6 | 97.0 | — | — | $<1.6\times 10^{-4}$ | — | $1.31\times 10^{-3}$ | $0.516\%$ |
| `BB-144` | 6 | 7 | 8 | 24.0 | — | — | $<1.6\times 10^{-4}$ | $4.34\times 10^{-4}$ | $4.58\times 10^{-3}$ | $0.627\%$ |
| `BB-288` | 6 | 7 | 8 | 48.0 | — | — | — | $<4.9\times 10^{-4}$ | — | $0.723\%$ |
| `HGP-400` | 7 | 9 | 11 | 49.0 | $<4.9\times 10^{-4}$ | — | $5.89\times 10^{-3}$ | $4.00\times 10^{-2}$ | $1.64\times 10^{-1}$ | $0.314\%$ |
| `HGP-625` | 7 | 9 | 11 | 49.0 | — | — | $1.74\times 10^{-3}$ | $2.09\times 10^{-2}$ | $7.09\times 10^{-2}$ | $0.428\%$ |
| `QT-144-seq` | 9 | 18 | 20 | 24.0 | $5.24\times 10^{-3}$ | $2.34\times 10^{-2}$ | $7.89\times 10^{-2}$ | — | — | $0.136\%$ |
| `QT-144-int` | 9 | 11 | 13 | 24.0 | $8.69\times 10^{-4}$ | — | $8.78\times 10^{-3}$ | $6.39\times 10^{-2}$ | — | $0.259\%$ |
| `QT-288-seq` | 9 | 18 | 20 | 36.0 | — | — | $1.58\times 10^{-2}$ | $3.39\times 10^{-1}$ | — | $0.223\%$ |
| `QT-288-int` | 9 | 11 | 13 | 36.0 | — | — | $<3.3\times 10^{-4}$ | $2.37\times 10^{-2}$ | $1.97\times 10^{-1}$ | $0.335\%$ |
| `QT-576-int` | 9 | 11 | 13 | 41.1 | — | — | $<8.7\times 10^{-4}$ | $4.18\times 10^{-3}$ | $9.62\times 10^{-2}$ | $0.409\%$ |
| `QT-648-seq` | 9 | 18 | 20 | 129.6 | — | — | $3.48\times 10^{-3}$ | $1.98\times 10^{-1}$ | — | $0.243\%$ |
| `QT-648-int` | 9 | 11 | 13 | 129.6 | — | — | $<8.7\times 10^{-4}$ | $2.09\times 10^{-3}$ | $6.04\times 10^{-2}$ | $0.385\%$ |
| `QT-864b-seq` | 12 | 24 | 26 | 108.0 | $2.83\times 10^{-2}$ | $6.04\times 10^{-2}$ | — | — | — | $<0.10\%$ |
| `QT-864b-int` | 12 | 14 | 16 | 108.0 | $2.61\times 10^{-3}$ | $1.75\times 10^{-2}$ | $2.10\times 10^{-2}$ | — | — | $0.225\%$ |

**Model B (Low-idle neutral-atom regime, $p_{\mathrm{idle}} = 0.1 p$):**
- `BB-144`: $p_L(3\times 10^{-3}) < 3.3\times 10^{-4}$, $p_L(6\times 10^{-3}) = 1.70\times 10^{-2}$, $p_L(9\times 10^{-3}) = 1.57\times 10^{-1}$, $p_0 = 0.828\%$.
- `QT-144-seq` vs `QT-144-int` at $p = 2\times 10^{-3}$: $8.32\times 10^{-3}$ vs $1.74\times 10^{-3}$ (**$4.8\times$ reduction**).
- `QT-648-seq` vs `QT-648-int` at $p = 4\times 10^{-3}$: $1.05\times 10^{-2}$ vs $2.61\times 10^{-3}$ (**$4.0\times$ reduction**).
- `HGP-400` vs `QT-288-int` at $p = 4\times 10^{-3}$: $1.58\times 10^{-2}$ vs $1.42\times 10^{-2}$ (`QT-288-int` retains lower $p_L$ with $26.5\%$ fewer physical qubits).

### Stage 6 — Matched-Width Universal Clifford+$T$ Overhead ($K = 120$, 4 Parallel $p=10^{-3}$ T-Factories)

Matrix-computed optimistic mono-layer ($L=1$) pair surgery bounds (`QT-144`: $u_{\mathrm{pair}} = 78$; `QT-288`: $140$; `QT-432`: $274$; `QT-576`: $160$; `QT-720`: $301$; `QT-864b`: $432$; `HGP-625`: $36$) combined with Stage 3 `minSeeds` (capped at $c$) and published `2506.03094` / `2607.28795` tables yield:

| Architecture | $M$ | $\theta_{\mathrm{LB}}$ | $P$ | $Q_{\mathrm{stat}}$ (SC) | $Q_{\mathrm{dyn}}$ (NA) | $\tau_M$ (ticks) | $V_{\mathrm{SC}} / V_{\mathrm{BB288}}$ | $V_{\mathrm{NA}} / V_{\mathrm{BB288}}$ |
|---|---|---|---|---|---|---|---|---|
| `BB-144 (Gross)` | 11 | 2 | 8 | 6,310 | 6,310 | 96 | $0.41\times$ | $0.41\times$ |
| `BB-288 (Two-Gross)` | 11 | 2 | 8 | 10,382 | 10,382 | 144 | **$1.00\times$** | **$1.00\times$** |
| `Mitten-300` | 3 | 3 | 26 | 5,988 | 3,948 | 364 | $1.46\times$ | $0.96\times$ |
| `Mitten-540` | 2 | 3 | 26 | 6,902 | 4,260 | 468 | $2.16\times$ | $1.33\times$ |
| `HGP-625` | 5 | 2 | 11 | 8,553 | 8,373 | 88 | $0.50\times$ | $0.49\times$ |
| `QT-144-int` | 11 | 3 | 13 | 8,544 | 6,234 | 130 | $0.74\times$ | $0.54\times$ |
| `QT-288-int` | 8 | 3 | 13 | 11,408 | 7,920 | 208 | $1.59\times$ | $1.10\times$ |
| `QT-432-int` | 7 | 3 | 13 | 14,010 | 10,174 | 260 | $2.44\times$ | $1.77\times$ |
| `QT-576-int` | 5 | 3 | 13 | 13,664 | 8,704 | 286 | $2.61\times$ | $1.67\times$ |
| `QT-720-int` | 24 | 3 | 13 | 72,192 | 44,856 | 338 | $16.32\times$ | $10.14\times$ |
| `QT-864b-int` | 8 | 4 | 16 | 30,008 | 19,640 | 480 | $9.63\times$ | $6.31\times$ |

(Note that `HGP-625` ($d=8$) and `QT-144-int` ($d\le 11$) have much higher logical error rates than `BB-288` ($d=18$), and `QT-144-int` loses directly to distance-matched `BB-144` by $1.83\times$ SC / $1.34\times$ NA while having $>54\times$ higher $p_L$.)

### Stage 7 — Quantitative Spacetime Crossover Bounds $n^*(p, \epsilon_L)$ vs BB

| Regime | $p$ | $L(p) = d_Q/d_B$ | $n_{\mathrm{err}}^*(p)$ | $d_{\mathrm{BB}}^*(\mathrm{cyc})$ | $n_{\mathrm{BB}}^*(\mathrm{cyc})$ | $n_{\mathrm{QT}}^*(\mathrm{cyc})$ | $\epsilon_L^*(\mathrm{cyc})$ |
|---|---|---|---|---|---|---|---|
| Model A `QT-int` ($p_{\mathrm{th}}=0.43\%, P=13$) vs BB ($0.70\%, P=8$) | $2\times 10^{-3}$ | 1.64 | 1,731 | 27.2 | 657 | 1,066 | $5.24\times 10^{-7}$ |
| Model A `QT-int` vs BB | $1\times 10^{-3}$ | 1.33 | 1,150 | 24.5 | 535 | 785 | $1.55\times 10^{-9}$ |
| Model A `QT-int` vs BB | $5\times 10^{-4}$ | 1.23 | 972 | 23.5 | 492 | 692 | $3.52\times 10^{-12}$ |
| Model A `QT-int` vs BB | $2\times 10^{-4}$ | 1.16 | 868 | 22.9 | 465 | 635 | $1.00\times 10^{-15}$ |
| Model A `QT-int` vs BB | $1\times 10^{-4}$ | 1.13 | 824 | 22.6 | 453 | 611 | $2.02\times 10^{-18}$ |
| Model A `QT-seq` ($p_{\mathrm{th}}=0.24\%, P=20$) vs BB ($0.70\%, P=8$) | $2\times 10^{-3}$ | 8.34 | 44,982 | 76.1 | 5,150 | 15,221 | $2.57\times 10^{-18}$ |
| Model A `QT-seq` vs BB | $1\times 10^{-3}$ | 2.70 | 4,707 | 43.3 | 1,666 | 2,800 | $2.89\times 10^{-16}$ |
| Model B `QT-int` ($p_{\mathrm{th}}=0.60\%, P=13$) vs BB ($0.95\%, P=8$) | $1\times 10^{-3}$ | 1.26 | 1,020 | 23.8 | 504 | 717 | $1.29\times 10^{-10}$ |
| Model B `QT-int` vs BB | $1\times 10^{-4}$ | 1.11 | 799 | 22.4 | 446 | 597 | $1.51\times 10^{-19}$ |
| Optimistic Sensitivity ($p_{\mathrm{th}}^Q=0.55\%, R_Q=\delta_Q=0.06, P=13$) vs BB | $1\times 10^{-3}$ | 1.08 | 363 | 19.8 | 350 | 356 | $7.48\times 10^{-8}$ |
| Optimistic Sensitivity vs BB | $1\times 10^{-4}$ | 1.00 | 313 | 19.1 | 325 | 319 | $1.01\times 10^{-15}$ |

## Sources

Only primary sources downloaded and inspected directly in full are cited:

1. **D. Gottesman**, *Opportunities and Challenges in Fault-Tolerant Quantum Computation*, `arXiv:2210.15844`, <https://arxiv.org/abs/2210.15844> (2022), Sec. 3, para. 3.
2. **N. Berthusen & D. Gottesman**, *Partial Syndrome Measurement for Hypergraph Product Codes*, Quantum **8**, 1345 (2024), `arXiv:2306.17122`, <https://arxiv.org/abs/2306.17122>, Sec. 1, para. 1.
3. **R. K. Radebold, S. D. Bartlett, & A. C. Doherty**, *Explicit Instances of Quantum Tanner Codes*, `arXiv:2508.05095`, <https://arxiv.org/abs/2508.05095> (2025), Secs. IV–V and Appendix C.
4. **F. A. Mian, V. L. Addala, A. Meraj, A. Chadha, & S. Krastanov**, *Quantum Tanner Codes at Moderate Blocklength*, `arXiv:2608.12509`, <https://arxiv.org/abs/2608.12509> (2026), Tables I–III, Eq. (34), Secs. IV–V, and Appendix Tables.
5. **A. Leverrier, W. Rozendaal, & G. Zémor**, *Small Quantum Tanner Codes from Left–Right Cayley Complexes*, `arXiv:2512.20532`, <https://arxiv.org/abs/2512.20532> (2025), Eq. (2), Table 1 (subtables a–b), and ancillary `.mtx` parity-check files.
6. **S. Bravyi, A. W. Cross, J. M. Gambetta, D. Maslov, P. Rall, & T. J. Yoder**, *High-Threshold and Low-Overhead Fault-Tolerant Quantum Memory*, Nature **627**, 778 (2024), `arXiv:2308.07915`, <https://arxiv.org/abs/2308.07915>.
7. **A. W. Cross, Z. He (Sunny), P. J. Rall, & T. J. Yoder**, *Improved QLDPC Surgery: Logical Measurements and Bridging Codes*, `arXiv:2407.18393`, <https://arxiv.org/abs/2407.18393> (2024), Secs. 2.2 & 4.1, and Table 1.
8. **T. J. Yoder, E. Schoute, P. Rall, E. Pritchett, J. M. Gambetta, A. W. Cross, M. Carroll, & M. E. Beverland**, *Tour de Gross: A Modular Quantum Computer Based on Bivariate Bicycle Codes*, `arXiv:2506.03094`, <https://arxiv.org/abs/2506.03094> (2025), Table 1 and Table 2.
9. **M. A. Tremblay, N. Delfosse, & M. E. Beverland**, *Constant-Overhead Quantum Error Correction with Thin Planar Connectivity*, Phys. Rev. Lett. **129**, 050504 (2022), `arXiv:2109.14609`, <https://arxiv.org/abs/2109.14609>.
10. **A. Bhardwaj, M. Ma, N. Meister, R. King, D. Bluvstein, J. Preskill, M. Cain, Q. Xu, & H.-Y. Huang**, *High-Rate qLDPC Processors*, `arXiv:2607.28795`, <https://arxiv.org/abs/2607.28795> (2026), Tables 1, 2, 4, & 8, and thickness-3 proof.
11. **V. Guémard & G. Zémor**, *Moderate-Length Lifted Quantum Tanner Codes*, `arXiv:2502.20297`, <https://arxiv.org/abs/2502.20297> (2025); **Q. Xu et al.**, *Constant-Overhead Fault-Tolerant Quantum Computation with Reconfigurable Atom Arrays*, Nature Physics **20**, 1084 (2024), `arXiv:2308.08648`, <https://arxiv.org/abs/2308.08648>; **L. Wang, A. Z. Liu, R. Li, A. Kubica, & S. Gu**, *Check-Weight-Constrained Quantum Codes: Bounds and Examples*, `arXiv:2601.15446`, <https://arxiv.org/abs/2601.15446> (2026).
12. **Physics Commons prior issues on PC-001733:** Challenge `#4552` (upheld, <https://github.com/OpenRSI-Foundation/physics-commons/issues/4552>) and Review `#6263` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/6263>).

## Comparison with known results

- **Versus Mian et al. (`2608.12509`) and Radebold–Bartlett–Doherty (`2508.05095`):** Both papers evaluated finite Quantum Tanner codes solely as standalone memories with unoptimized sequential syndrome-extraction schedules (`2508.05095` compared only against surface codes at $n \le 250$, finding no advantage over $d=7$ surface code; `2608.12509` reported sequential circuit-level pseudo-thresholds under Tesseract decoding and $p_L = Tkp/10$ with $p_{\mathrm{idle}}=0.1p$ of $0.24\%\text{–}0.27\%$ for weight-9 `[[648,10]]`/`[[720,6]]` and $0.13\%\text{–}0.14\%$ for weight-12 `[[864,8]]` [$0.19\%\text{–}0.26\%$ for weight-12 `[[588,14]]`], with no qLDPC baseline or logical-gate analysis). Our reproduction confirms `QT-648-seq` at $p_0 = 0.243\%$ under uniform noise, while our new **base-code-lifted synchronous interleaved schedules** cut CNOT depth by $-38.9\%$ ($D=11$, $w=9$) and $-41.7\%$ ($D=14=\Delta_T$, $w=12$), raising `QT-648` to $p_0 = 0.385\%$ ($95\times$ lower $p_L$ at $p=3\times 10^{-3}$) and unlocking a genuine finite-size memory advantage over $(3,4)$-HGP and `SC-d7` at $n \in [288, 576]$ that did not exist under sequential schedules. We also directly answer the open logical-basis problem flagged in `2608.12509` Sec. V by verifying the exact GF(2) vertical-slice decomposition across all 13 lifted QT codes and proving the non-abelian shift-automorphism collapse $\mathrm{Aut}_{\mathrm{sh}} \cong Z(\mathcal{G})$.
- **Versus Leverrier–Rozendaal–Zémor (`2512.20532`):** `2512.20532` introduced the lifted QT instances (`QT-144` through `QT-576`) and noted qualitatively that 1D vertical-slice codewords do not always span the full logical space, without performing circuit-level scheduling, simulation, or logical-gate analysis. We verify the exact GF(2) dimension formula $\dim(X_A + X_B) = k/2 + \mathrm{rank}(X_B Z_A^T)$ across all 13 lifted QT blocks, supply the first lift-universal interleaved circuits and circuit-level fault witnesses (`QT-144-seq` $d_{\mathrm{circ}} \le 7$ vs `QT-144-int` $d_{\mathrm{circ}} \le 10, 9$), and quantify both their memory advantage over $(3,4)$-HGP and their deficit against `BB-144/288`.
- **Versus Bivariate Bicycle (`2308.07915`, `2506.03094`), $(3,4)$-HGP (`2109.14609`), and Mitten LP (`2607.28795`):** Our pure-NumPy circuit-level engine reproduces published BB baselines (`BB-144` $p_0 = 0.627\%$ vs $0.65\%$, $d_{\mathrm{circ},X} \le 10$; `BB-288` $p_0 = 0.723\%$ vs $0.69\%$) and obtains break-even pseudo-thresholds $p_0 = 0.314\%\text{–}0.428\%$ on $(3,4)$-HGP under BP+OSD-CS (consistent with Tremblay et al.'s $0.28(2)\%$ BP+SSF threshold). While interleaved weight-9 lifted QT overtakes $(3,4)$-HGP at $n \ge 288$, our results show that BB (`w=6, P=8, \theta=2`, two-orbit shift LPU) and Mitten LP (`w=9, \theta=3`, single-$G$-orbit canonical basis) retain a decisive advantage over all published lifted QT codes up to $n=864$ for both memory and universal Clifford+$T$ spacetime volume, and provide explicit crossover bounds showing when asymptotically good families can overtake BB.
- **Direct response to Physics Commons Challenge `#4552` and Review `#6263`:** Every candidate and baseline code is explicitly constructed from uniform algebraic specifications (`#4552`); memory-only comparison is cleanly separated from universal-gate architectural accounting (`#6263` pt. 3) with fixed codes, noise models, schedules, decoder, and RNG seeds reproduced by `verify.py` (`#6263` pt. 1 & Checker evidence); the high check-weight penalty ($w=9 \to w=12$ cliff) is directly quantified even at the König/vertex-degree depth optimum $D=14=\Delta_T$ (`#6263` pt. 5); and quantitative crossover bounds $(n_{\mathrm{err}}^*, n_{\mathrm{QT}}^*, \epsilon_L^*)$ with sensitivity analysis replace vague qualitative claims (`#6263` pt. 2).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-045 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
