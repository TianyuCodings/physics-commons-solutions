# PC-5649: Integrated real-time feed-forward in programmable path-encoded photonic circuits

# Integrated Real-Time Feed-Forward in Programmable Path-Encoded Photonic Circuits: Conditional Unitary Depth Bounds, Zero-Skew On-Chip Buffering, and Coupled Hardware Scaling Laws (PC-005649)

## Result

We establish a rigorous architectural construction, exact algebraic depth bounds, a proved real-algebraic obstruction at zero parameter slack, a crossing-free zero-skew on-chip optical buffer geometry, and coupled hardware-grounded scaling laws for detector-to-gate latency, available on-chip delay, optical loss, reticle footprint, and $n$-photon conditional operation fidelity in programmable $N$-mode ($N = A + M$) path-encoded photonic circuits implementing a measurement-conditioned unitary $U_m \in U(M)$ ($m \in \{0, \dots, K-1\}$) on $M$ surviving modes conditioned on $A$ measured ancilla modes:

1. **Exact Minimal Fast-EO Layer Depth Bounds (Theorem 1A):** Any hybrid architecture $\mathcal{A}(M, L)$ interleaving programmable slow thermo-optic (TO) meshes $S_0, \dots, S_L \in U(M)$ with $L$ depth-1 fast electro-optic (EO) pure diagonal phase-shifter columns $D_m^{(1)}, \dots, D_m^{(L)} \in U(1)^M$ (containing **zero** fast EO Mach–Zehnder interferometers) satisfies exact Sard-theorem necessity bounds for implementing generic $K$-tuples $\{U_0, \dots, U_{K-1}\} \subset U(M)$:
   $$L \ge L_{\text{LB}}^{\text{unitary}}(K, M) = \left\lceil \frac{(K-1)(M+1)}{M + K - 1} \right\rceil, \qquad L \ge L_{\text{LB}}^{\text{Fock}}(K, M) = \left\lceil \frac{(K-1)M}{M + K - 1} \right\rceil,$$
   where $L_{\text{LB}}^{\text{Fock}}$ applies when output Fock-basis sampling distributions are preserved up to outcome-dependent output phases (as in Adaptive Boson Sampling). The generic Jacobian rank of the conjugate-diagonal parameterization equals $\min\big((K-1)M^2, d_{\text{eff}}\big)$ across all 37 tested $(M, K, L)$ combinations (25 unitary, 12 Fock), confirming zero hidden continuous symmetries and positive Haar-measure reachability at $L = L_{\text{LB}}$.

2. **Exact Constructive Sufficiency & Pre-Measurement Absorption (Theorems 1B–1C):**
   - **Arbitrary binary feed-forward ($K = 2$, all $M \ge 2$):** **$L = 1$** pure fast-EO phase column is **exact and universally sufficient** for all $\{U_0, U_1\} \subset U(M)$ via spectral factorization $U_1 U_0^\dagger = V^\dagger D V$, with $S_0 = V U_0$ **absorbed without optical overhead** into the pre-measurement mesh $\tilde{U}_{\text{init}} = (I_A \otimes S_0) U_{\text{init}}$. This reduces fast-EO optical depth from $M$ (all-EO Clements) to **$1$**, fast-EO phase-shifter/driver count from $M(M-1)$ to **$M$** (or $r = \operatorname{rank}(U_1 U_0^\dagger - I) \le M$ for low-rank updates), and fast-EO MZI extinction-ratio crosstalk to **identically zero**.
   - **Exact compression below $\min(K-1, M+1)$ in $U(2)$ and parallel dual-rail registers:** For $M = 2$, **$L = 2$** is proved universally sufficient for **all** $K = 4$ unitaries $\{U_0, U_1, U_2, U_3\} \subset U(2)$ via an odd-cubic zero on $S^2$ (strictly beating $K-1 = 3$ and Euler universality $M+1 = 3$), and **$L = 1$** is proved universally sufficient for **all** $K = 3$ Fock-sampling unitaries via a closed-form cross product in $\mathbb{R}^3$. Consequently, on $M = 2q$ dual-rail qubit modes, $K_{\text{global}} = 4^q$ independent 4-branch single-qubit conditional gates execute in **$O(1)$ optical depth** ($L = 2$ fast EO columns + 2 depth-1 block-diagonal TO layers).
   - **General $K \ge 2$:** Branch-wise spectral layering proves $L \le \min(K-1, M+1)$ (unitary) and $L \le \min(K-1, M)$ (Fock); numerical L-BFGS synthesis reaches $< 10^{-8}$ Frobenius error on $100\%$ of tested Haar-random tuples whenever parameter slack $\Delta_{\text{slack}} = d_{\text{eff}} - (K-1)M^2 > 0$ (e.g., $L = 3$ for $(M,K) = (4,5), (4,6), (5,5)$ unitary; $L = 2$ for $(3,5), (4,4)$ Fock).

3. **Proved Real-Algebraic Obstruction at Zero Parameter Slack (Theorem 1D):** Although $(M=2, K=5, L=2)$ satisfies exact dimension equality $d_{\text{eff}} = 16 = (K-1)M^2$ and full Jacobian rank 16, the map is **not surjective**: we prove analytically via Sylvester resultant $(a+1)Q(a)$ and exact sum-of-squares certificate $4Q(a) = (2a^3+a^2)^2 + (3a^2-2a-1)^2 + 14a^4 + 2(a+1)^2 + 1 \ge 1 > 0$ that the five standard single-qubit Clifford gates $\{I, R_x(\frac{\pi}{2}), R_y(\frac{\pi}{2}), R_z(\frac{\pi}{2}), R_{(1,1,1)}(-\frac{2\pi}{3})\}$ admit **no** $L=2$ realization ($\min_{S^2} \sigma_{\min} = 0.327252 > 0$), with $4.80\%$ ($24/500$) of Haar-random 5-tuples obstructed.

4. **Zero-Skew Co-Wound Double-Spiral Buffer & Reticle Scaling (Theorem 2):** Co-winding all $M$ surviving modes as a planar ribbon through a chirality-reversing central S-bend yields **zero crossings**, **exact zero S-bend and first-order skew** (second-order Archimedean residual $0.0046\,\mu\text{m}$ / $0.03\text{ fs}$ in ULL SiN and $0.431\,\mu\text{m}$ / $2.87\text{ fs}$ in foundry SiN over $2.35\text{–}3.18\text{ m}$), requires **only one buffer bank per adaptive round** even for $L > 1$, and cuts chip area from $A_{\text{sep}} = M(4\pi R_{\min}^2 + p_s L_{\text{buf}})$ to $A_{\text{cowound}} = \pi(2R_{\min} + (M-1)p_s)^2 + M p_s L_{\text{buf}}$ (a **$5.0\times$ reduction** at $M=12$ for ULL SiN). On a $26 \times 33\text{ mm}^2 = 8.58\text{ cm}^2$ DUV reticle using foundry SiN ($0.5\text{ dB/m}$, $p_s = 10\,\mu\text{m}$, $n_g = 2.0$), $13.9\text{ ns}$ cryo-CMOS readout supports **$M_{\max}^{\text{ret}} = 38$ modes** (vs. $M_{\max}^{\text{ret}} = 3$ for $150\text{ ns}$ room-temperature loops and $M_{\max}^{\text{ret}} = 2$ for $R_{\min}=7\text{ mm}$ ULL SiN).

5. **Coupled Latency, Loss Crossover, FBQC No-Go Bound, and Bosonic Fidelity Scaling (Theorems 3–4):**
   - **Latency:** $\tau_{\text{lat}}(A, M) = \tau_{\text{det}} + \tau_{\text{logic}}\lceil\log_2 A\rceil + M p_{\text{drv}}/v_{\text{el}} + \Delta t_{\text{guard}}$; exact Gaussian wavepacket overlap quadrature proves $\Delta t_{\text{guard}} = 0.280\text{ ns}$ ($50\text{ ps}$ jitter) to $0.615\text{ ns}$ ($150\text{ ps}$ jitter) ensures $>99.99\%$ temporal switching fidelity at $30\text{–}100\text{ GHz}$ EO bandwidth, yielding $\tau_{\text{lat}} = 14.96\text{ ns}$ at $M=12, A=2$ with $13.9\text{ ns}$ cryo-CMOS readout.
   - **Loss Crossover & Platform Benchmarks ($M=12, A=2, K=2, L=1$, Rodari et al. 2026 scale):** Hybrid beats all-EO Clements in post-measurement optical loss iff $L < L_{\text{crit}}(M) = M\alpha_{\text{EO-MZI}} / (M\alpha_{\text{TO-MZI}} + \alpha_{\text{EO-PS}})$ ($L_{\text{crit}} = 2.57$ on foundry BTO-on-SiN, $4.36$ on heterogeneous TFLN-on-SiN, $2.73$ on monolithic TFLN, $7.35$ on SOI). Conditional per-photon loss / 4-photon survival is **$1.82\text{ dB}$ / $18.68\%$** on cryogenic BTO-on-SiN foundry ($2.92\text{ dB}$ / $6.78\%$ all-EO; $2.75\times$ higher 4-photon rate, $11\times$ fewer cryo drivers: 12 vs. 132), **$4.48\text{ dB}$ / $1.62\%$** on heterogeneous TFLN-on-SiN ($12.34\text{ dB}$ all-EO), **$7.58\text{ dB}$** on monolithic TFLN, and **$165.10\text{ dB}$** on monolithic SOI (infeasible due to $160.20\text{ dB}$ waveguide buffer loss).
   - **FBQC Ballistic Bound:** Against the $2.7\%$ ($0.1189\text{ dB}$) per-photon ballistic FBQC loss threshold (Bartolucci et al. 2023), $14.4\text{ ns}$ on-chip foundry SiN buffering alone incurs **$1.0794\text{ dB}$ ($9.08\times$ above threshold)** and ULL SiN buffer + minimal gate incurs **$0.2447\text{ dB}$ ($2.06\times$ above threshold)**; meeting ballistic FBQC with foundry SiN requires $\tau_{\text{lat}} < 1.59\text{ ns}$ (sub-ns superconducting SFQ/nTron logic) or off-chip optical fiber delay.
   - **Exact Multi-Photon Bosonic Fidelity Scaling:** Exact 2nd-order Ryser permanent + Haar Weingarten derivation proves fast-EO pure-phase infidelity is $1 - \mathbb{E}[F_n^{\text{EO-layer}}] = L n \big(1 + \frac{n-3}{M+1}\big)\sigma_{\text{EO}}^2 + O(\sigma_{\text{EO}}^4)$ — **$O(L n)$ independent of $M$** — whereas all-EO Clements scales as $\Theta(n M (\sigma_{\text{EO}}^2 + 2\sigma_{\text{BS,EO}}^2))$. At $M=12, n=4$ ($\sigma_{\text{EO}} = 0.02\text{ rad}$, $\sigma_{\text{TO}} = 0.005\text{ rad}$, $\text{ER}_{\text{TO}} = 40\text{ dB}$), exact permanent Monte Carlo yields **$99.134\% \pm 0.254\%$** conditional 4-photon fidelity for Hybrid $L=1$ vs. **$92.811\% \pm 1.963\%$** (30 dB ER all-EO, **$8.30\times$ infidelity reduction**) and **$84.163\% \pm 4.625\%$** (25 dB ER all-EO).

## Claim

partial result

## Which open part

PC-005649 poses an experimental-and-architectural construction problem with two distinct components:
1. **Experimental hardware realization (remains open):** Physically fabricating a monolithic or heterogeneous programmable $M$-mode path-encoded chip integrating fast electro-optic modulators, on-chip optical delay buffers, and low-latency detection/decoding, and experimentally demonstrating live outcome-dependent gates while photons remain on chip beyond the 2-photon / 2-mode external-EOM + fiber-delay regime of Rodari et al. (*Nature Photonics* 20, 941–949, 2026). Physical fabrication and laboratory measurement cannot be performed in silico and remain open.
2. **Theoretical, architectural, and scaling characterization (addressed here):** Determining whether and how a scalable programmable path-encoded mesh can implement arbitrary measurement-conditioned gates with minimal integrated fast-EO modulation and on-chip optical buffering, and characterizing exactly how detector-to-gate latency, available on-chip optical delay, reticle footprint, optical loss, and multi-photon conditional operation fidelity scale with mesh size $M$, ancilla count $A$, outcome count $K$, and photon number $n$ across published photonic platforms. We resolve this theoretical and architectural half rigorously, providing exact algebraic depth bounds, explicit constructions, proved zero-slack real-algebraic obstructions, a zero-skew buffer topology, and verified hardware-grounded scaling laws and feasibility boundaries.

## Derivation

### 1. Conjugate-Diagonal Reduction, Pre-Measurement Absorption, and Exact Sard Depth Bounds (Theorem 1A)

Consider an $N$-mode path-encoded photonic circuit partitioned into $A$ ancilla modes and $M = N - A$ surviving modes. An initial programmable unitary $U_{\text{init}} \in U(N)$ precedes measurement of the $A$ ancilla modes (producing outcome $m \in \{0, 1, \dots, K-1\}$), after which the $M$ surviving modes must undergo a measurement-conditioned unitary $U_m \in U(M)$.

In a hybrid architecture $\mathcal{A}(M, L)$, the conditional stage alternates $L+1$ programmable static (slow TO) unitaries $S_0, S_1, \dots, S_L \in U(M)$ with $L$ depth-1 fast EO diagonal pure-phase columns $D_m^{(\ell)} \in U(1)^M$:
$$U_{\mathcal{A}}(m) = S_L D_m^{(L)} S_{L-1} \cdots S_1 D_m^{(1)} S_0, \qquad m \in \{0, \dots, K-1\}.$$

**Pre-Measurement Absorption Lemma.** Let $P_m = |n^{(m)}\rangle\langle n^{(m)}|_A \otimes I_M$ be the ancilla measurement projector. Because $(I_A \otimes S_0)$ acts solely on the surviving modes while $P_m$ acts solely on the ancilla modes, they commute identically:
$$(I_A \otimes S_0) P_m U_{\text{init}} = P_m \big[(I_A \otimes S_0) U_{\text{init}}\big] = P_m \tilde{U}_{\text{init}}.$$
Hence $S_0$ is absorbed into $\tilde{U}_{\text{init}} \in U(N)$ at **zero additional optical mesh depth** (preserving the depth-$N$ Clements mesh of $U_{\text{init}}$ and leaving only $L$ static post-meshes $S_1, \dots, S_L$ after the buffer).

**Conjugate-Diagonal Reduction.** Without loss of generality, absorb $D_0^{(\ell)}$ into $S_\ell$ so $D_0^{(\ell)} = I_M$ for all $\ell = 1, \dots, L$. Then $U_0 = S_L S_{L-1} \cdots S_0$. Define relative target unitaries $W_m := U_m U_0^\dagger \in U(M)$ for $m = 1, \dots, K-1$ and cumulative static unitaries $V_\ell := S_L S_{L-1} \cdots S_\ell \in U(M)$ ($\ell = 1, \dots, L$, with $V_{L+1} = I_M$). Since $S_\ell = V_{\ell+1}^\dagger V_\ell$ and $S_0 U_0^\dagger = V_1^\dagger$, telescoping adjacent products yields the exact identity
$$W_m = U_m U_0^\dagger = \prod_{\ell=L}^{1} \Big(V_\ell D_m^{(\ell)} V_\ell^\dagger\Big), \qquad m = 1, \dots, K-1. \tag{1}$$

**Exact Effective Manifold Dimension and Sard Lower Bounds.** Consider the smooth parameterization $\Phi_{M,K,L}$ sending $(V_1, \dots, V_L; \{D_m^{(\ell)}\})$ to $(W_1, \dots, W_{K-1}) \in U(M)^{K-1}$ via Eq. (1). Exact continuous gauge symmetries acting on the parameters are:
1. Right diagonal multiplication $V_\ell \mapsto V_\ell Q_\ell$ ($Q_\ell \in U(1)^M$), which leaves $V_\ell D_m^{(\ell)} V_\ell^\dagger$ invariant; thus each $V_\ell$ descends to the flag manifold $U(M)/U(1)^M$ of real dimension $M^2 - M$.
2. For each $m \in \{1, \dots, K-1\}$, global-phase redistribution $D_m^{(\ell)} \mapsto e^{i\alpha_{m,\ell}} D_m^{(\ell)}$ with $\sum_{\ell=1}^L \alpha_{m,\ell} = 0$, a free $(L-1)$-torus action reducing the $LM$ phases per outcome to $LM - (L - 1)$.

Thus the quotient parameter manifold has real dimension
$$d_{\text{eff}}^{\text{unitary}}(L, K, M) = L(M^2 - M) + (K-1)\big(LM - (L - 1)\big) = L(M-1)(M+K-1) + (K-1). \tag{2}$$
Target manifold $U(M)^{K-1}$ has real dimension $(K-1)M^2$. By Sard's theorem, if $d_{\text{eff}}^{\text{unitary}} < (K-1)M^2$, then $\operatorname{Im}(\Phi_{M,K,L})$ has Haar measure zero in $U(M)^{K-1}$. Imposing $d_{\text{eff}}^{\text{unitary}} \ge (K-1)M^2$ gives
$$L(M-1)(M+K-1) \ge (K-1)(M^2 - 1) = (K-1)(M-1)(M+1).$$
Dividing by $M - 1 > 0$ (for $M \ge 2$) proves the exact lower bound
$$L \ge L_{\text{LB}}^{\text{unitary}}(K, M) := \left\lceil \frac{(K-1)(M+1)}{M + K - 1} \right\rceil. \tag{3}$$
Notice Eq. (3) smoothly interpolates between the two known limits: $\lim_{M \to \infty} L_{\text{LB}}^{\text{unitary}} = K - 1$ (branch-wise spectral switching) and $\lim_{K \to \infty} L_{\text{LB}}^{\text{unitary}} = M + 1$ (universal interleaved diagonal-phase synthesis, matching Saygin et al. 2020 and López Pastor et al. 2021).

**Fock-Sampling Equivalence Bound (Adaptive Boson Sampling).** When the $M$ surviving modes are immediately measured by phase-insensitive photon counters, replacing $U_m$ by $P_m U_m$ for any outcome-dependent output diagonal phase matrix $P_m \in U(1)^M$ leaves every output Fock probability $|\operatorname{Perm}((P_m U_m)_{S,T})|^2 = |\operatorname{Perm}((U_m)_{S,T})|^2$ invariant. Equation (1) becomes $W_m = P_m \prod_{\ell=L}^1 (V_\ell D_m^{(\ell)} V_\ell^\dagger)$, adding $M$ free phases per outcome $m$ while introducing one extra global-phase redistribution per outcome ($L$ redundancies instead of $L-1$):
$$d_{\text{eff}}^{\text{Fock}}(L, K, M) = L(M^2 - M) + (K-1)\big((L+1)M - L\big). \tag{4}$$
Imposing $d_{\text{eff}}^{\text{Fock}} \ge (K-1)M^2$ yields $L(M-1)(M+K-1) \ge (K-1)M(M-1)$, hence
$$L \ge L_{\text{LB}}^{\text{Fock}}(K, M) := \left\lceil \frac{(K-1)M}{M + K - 1} \right\rceil. \tag{5}$$
In `verify.py` (Section 1), direct SVD of the analytical differential $d\Phi_{M,K,L}$ confirms $\operatorname{rank}(d\Phi_{M,K,L}) = \min((K-1)M^2, d_{\text{eff}})$ across all 37 tested $(M, K, L)$ combinations (25 unitary, 12 Fock), proving absence of hidden continuous symmetries and (by the Submersion Theorem) that $\operatorname{Im}(\Phi_{M,K,L})$ has strictly positive Haar measure whenever $L \ge L_{\text{LB}}$.

---

### 2. Exact Constructive Factorizations: Spectral Sandwich, Low-Rank Refinement, and Exact $U(2)$ Compressions (Theorems 1B–1C)

**Theorem 1B (Exact $L = 1$ Spectral Sandwich for $K = 2$, All $M \ge 2$).** Given any two unitaries $U_0, U_1 \in U(M)$, the relative unitary $W_1 = U_1 U_0^\dagger$ is normal and hence unitarily diagonalizable: $W_1 = V^\dagger D V$ with $V \in U(M)$ and $D = \operatorname{diag}(e^{i\phi_1}, \dots, e^{i\phi_M})$. Setting $S_0 = V U_0$ (absorbed into $\tilde{U}_{\text{init}}$), $S_1 = V^\dagger$, and $D_m = D^m$ ($m \in \{0, 1\}$) yields $S_1 D_0 S_0 = V^\dagger V U_0 = U_0$ and $S_1 D_1 S_0 = V^\dagger D V U_0 = W_1 U_0 = U_1$ identically.
- **Low-Rank Refinement:** If $W_1 - I_M$ has rank $r < M$ (e.g., $r \le 2$ for a conditional single-qubit gate embedded in an $M$-mode circuit), then $M - r$ eigenvalues of $W_1$ equal $+1$ ($\phi_k = 0$), so only **$r$** waveguides in the depth-1 EO column require fast phase shifters; the remaining $M - r$ paths are purely passive waveguides.
- **General Upper Bound ($K \ge 2$):** Choosing $D_m^{(\ell)} = I_M$ for $\ell \ne m$ and setting $V_m D_m^{(m)} V_m^\dagger = W_m$ via $K-1$ independent spectral decompositions yields $L \le K - 1$. Combining with universal interleaved phase synthesis ($M+1$ unitary / $M$ Fock) gives $L \le \min(K-1, M+1)$ (unitary) and $L \le \min(K-1, M)$ (Fock).

**Theorem 1C-1 (Exact Constructive 2-Bit Compression in $U(2)$: $M = 2, K = 4 \implies L = 2$).** Let $U_0, U_1, U_2, U_3 \in U(2)$ be arbitrary, $W_m = U_m U_0^\dagger$ ($m = 1, 2, 3$), and $R_m = \operatorname{Ad}(W_m) \in SO(3)$ via $W_m \sigma_k W_m^\dagger = \sum_j (R_m)_{jk} \sigma_j$. Under $\operatorname{Ad}: U(2) \to SO(3)$, each factor $V_\ell D_m^{(\ell)} V_\ell^\dagger$ maps to a rotation $R_{\hat{n}_\ell}(\theta_m^{(\ell)})$ about the fixed axis $\hat{n}_\ell \in S^2$ defined by $V_\ell \sigma_z V_\ell^\dagger = \hat{n}_\ell \cdot \boldsymbol{\sigma}$. A rotation $R_m \in SO(3)$ factors as $R_{\hat{n}_2}(\beta_m) R_{\hat{n}_1}(\alpha_m)$ if and only if $R_{\hat{n}_2}(\beta_m)\hat{n}_1 = R_m \hat{n}_1$ has a solution $\beta_m$, which holds iff $\hat{n}_1$ and $R_m \hat{n}_1$ have equal projection onto $\hat{n}_2$:
$$\hat{n}_2 \cdot (R_m - I_3)\hat{n}_1 = 0 \qquad (m = 1, 2, 3). \tag{6}$$
A nonzero unit vector $\hat{n}_2 \in S^2$ satisfying all three equations exists iff the $3 \times 3$ determinant vanishes:
$$f(\hat{n}_1) := \det\!\big[(R_1 - I_3)\hat{n}_1,\; (R_2 - I_3)\hat{n}_1,\; (R_3 - I_3)\hat{n}_1\big] = 0.$$
Because $f$ is a homogeneous cubic polynomial in $\hat{n}_1$, it is continuous and **odd** on the connected sphere $S^2$: $f(-\hat{n}_1) = -f(\hat{n}_1)$. By the Intermediate Value Theorem along any great circle connecting $\hat{e}_1$ to $-\hat{e}_1$, $f$ **always** possesses a real root $\hat{n}_1^* \in S^2$ (found constructively to machine precision via 1D bisection). Choosing $\hat{n}_2^* \perp \operatorname{span}\{(R_m - I_3)\hat{n}_1^*\}_{m=1}^3$ and setting $V_\ell = \operatorname{axis\_to\_V}(\hat{n}_\ell^*)$, the $2 \times 2$ matrix $G_m := V_2^\dagger W_m V_1$ has entrywise moduli identical to $C := V_2^\dagger V_1$ because $V_2^\dagger W_m V_1 = D_m^{(2)} C D_m^{(1)}$, so all diagonal phases of $D_m^{(1)}, D_m^{(2)}$ (including the exact $\det W_m$ global phase!) are read off algebraically from $\arg(G_{ij}/C_{ij})$. Thus **$L = 2$ strictly beats both $K - 1 = 3$ and Euler universality $M + 1 = 3$ for 100% of 4-tuples in $U(2)$.**

**Theorem 1C-2 (Exact Constructive Trinary Fock Compression in $U(2)$: $M = 2, K = 3 \implies L = 1$).** For any three $U_0, U_1, U_2 \in U(2)$ up to output diagonal phases $P_m \in U(1)^2$, $\operatorname{Ad}(P_m) = R_{\hat{z}}(\gamma_m)$ fixes $\hat{n}_2 = \hat{z}$. Equation (6) becomes $\hat{z} \cdot (R_m - I_3)\hat{n}_1 = ((R_m^T - I_3)\hat{z}) \cdot \hat{n}_1 = 0$ for $m = 1, 2$, which are two homogeneous linear equations in $\mathbb{R}^3$ and hence **always** admit the exact closed-form real solution $\hat{n}_1^* \propto ((R_1^T - I_3)\hat{z}) \times ((R_2^T - I_3)\hat{z})$.

**Corollary (Parallel $q$-Qubit Dual-Rail Registers).** On $M = 2q$ modes encoding $q$ dual-rail qubits, applying Theorem 1C-1 independently on each pair realizes arbitrary independent 4-branch single-qubit conditional gates ($K_{\text{global}} = 4^q$ distinct global unitaries in $U(2q)$) with **$L = 2$** fast EO phase columns and block-diagonal depth-1 static TO layers ($O(1)$ post-measurement depth independent of $q$); binary single-qubit conditional gates ($2^q$ global unitaries) require $L = 1$.

---

### 3. Proved Real-Algebraic Obstruction at Zero Parameter Slack (Theorem 1D)

At $(M = 2, K = 5, L = 2)$, Eq. (2) gives $d_{\text{eff}}^{\text{unitary}}(2, 5, 2) = 16 = (K-1)M^2$ (zero parameter slack, $\Delta_{\text{slack}} = 0$) and full generic Jacobian rank 16. Nevertheless, $\Phi_{2,5,2}$ is **not surjective**.

**Proof (Explicit Clifford Counterexample).** Consider the five standard single-qubit Clifford gates
$$U_0 = I, \quad U_1 = e^{-i\frac{\pi}{4}\sigma_x}, \quad U_2 = e^{-i\frac{\pi}{4}\sigma_y}, \quad U_3 = e^{-i\frac{\pi}{4}\sigma_z}, \quad U_4 = e^{+i\frac{\pi}{3}\frac{\sigma_x + \sigma_y + \sigma_z}{\sqrt{3}}} \in U(2),$$
whose $SO(3)$ images are $R_1 = R_x(\pi/2)$, $R_2 = R_y(\pi/2)$, $R_3 = R_z(\pi/2)$, and the cyclic coordinate permutation $R_4(x, y, z) = (y, z, x)$. Suppose an $L = 2$ factorization exists; then by Eq. (6) there exist nonzero real vectors $\hat{n}_1 = (x, y, z)^T$ and $\hat{n}_2 = (a, b, c)^T$ satisfying $\hat{n}_2 \cdot (R_m - I_3)\hat{n}_1 = 0$ for $m = 1, 2, 3, 4$, explicitly:
$$(1)\; y(c-b) = z(c+b), \quad (2)\; z(a-c) = x(a+c), \quad (3)\; x(b-a) = y(b+a), \quad (4)\; x(c-a) + y(a-b) + z(b-c) = 0.$$
Notice (1)–(4) are invariant under simultaneous cyclic shifts $(x, y, z) \to (y, z, x)$ and $(a, b, c) \to (b, c, a)$.
- **Step 1 ($xyz \ne 0$):** Suppose $x = 0$ (other cases follow cyclically). Then (2) gives $z(a-c)=0$ and (3) gives $y(b+a)=0$. If $y=0$ ($z \ne 0$), (1) and (2) yield $(a,b,c)=c(1,-1,1)$ ($c \ne 0$), contradicting (4): $-2cz = 0$. If $z=0$ ($y \ne 0$), (1) and (3) yield $(a,b,c)=b(-1,1,1)$ ($b \ne 0$), contradicting (4): $-2by = 0$. If $y, z \ne 0$, then $a=c=-b$, so (1) gives $2cy = 0 \implies a=b=c=0$, contradiction. Hence $xyz \ne 0$.
- **Step 2 ($a, b, c$ and $a\pm b, b\pm c, c\pm a$ are all nonzero):** If $b + c = 0$, (1) forces $2cy = 0 \implies b = c = 0$ ($a \ne 0$), then (2)–(3) give $z = x = -y$, contradicting (4): $-2ax = 0$. If $b - c = 0$, (1) forces $2cz = 0 \implies b = c = 0$, same contradiction. If $c = 0$, (1) gives $b(y+z) = 0 \implies z = -y$ ($b \ne 0$), (2) gives $x = z = -y$ ($a \ne 0$), and (3) gives $2bx = 0$, contradiction. By cyclic symmetry, $a, b, c, a\pm b, b\pm c, c\pm a$ are all nonzero.
- **Step 3 (Elimination and Sum-of-Squares Certificate):** Scale $\hat{n}_2$ so $c = 1$ (valid since $c \ne 0$; note $a \ne -1$). Multiplying (1), (2), (3) and dividing by $xyz \ne 0$ gives $(1-b)(a-1)(b-a) = (1+b)(a+1)(b+a)$, which simplifies to $E_1(a, b) := a b^2 + (a + 1)b + a^2 = 0$. Substituting $x/z = (a-1)/(a+1)$ from (2) and $y/z = (1+b)/(1-b)$ from (1) into (4) and clearing the nonzero denominator $(a+1)(b-1)$ yields $-(a-1)^2(b-1) - (b+1)(a-b)(a+1) + (b-1)^2(a+1) = 0$, which divides by 2 to give $E_2(a, b) := (a+1)b^2 - (a^2+1)b + (1-a) = 0$. Eliminating $b$ between the two quadratics $E_1(a,b) = 0$ and $E_2(a,b) = 0$ gives the exact Sylvester resultant
$$\operatorname{Res}_b(E_1, E_2) = (a + 1)\big(a^6 + a^5 + 6a^4 - 3a^3 + 2a + 1\big) = 0.$$
Since $a + 1 = a + c \ne 0$, any real solution must satisfy $Q(a) := a^6 + a^5 + 6a^4 - 3a^3 + 2a + 1 = 0$. However, the exact algebraic identity
$$4\,Q(a) = (2a^3 + a^2)^2 + (3a^2 - 2a - 1)^2 + 14a^4 + 2(a + 1)^2 + 1 \ge 1 > 0 \qquad \forall\, a \in \mathbb{R} \tag{7}$$
rules out all real roots. $\blacksquare$

Because the continuous function $(R_1,\dots,R_4) \mapsto \min_{\hat{n}_1 \in S^2} \sigma_{\min}([(R_1-I)\hat{n}_1, \dots, (R_4-I)\hat{n}_1])$ equals $0.327252 > 0$ at this Clifford 5-tuple, a full open neighborhood (positive Haar measure; $24/500 = 4.80\%$ numerically) lies outside $\operatorname{Im}(\Phi_{2,5,2})$. By contrast, numerical synthesis in Section 3 of `verify.py` confirms $100\%$ ($3/3$) convergence to $<10^{-8}$ whenever parameter slack $\Delta_{\text{slack}} = d_{\text{eff}} - (K-1)M^2 > 0$ (e.g., $(M,K,L) = (4,5,3), (4,6,3), (5,5,3)$ unitary and $(3,5,2), (4,4,2), (4,6,3)$ Fock), while zero-slack boundaries like Fock $(4,5,2)$ exhibit similar obstructions ($1/3$ converged).

---

### 4. Zero-Skew Co-Wound Double-Spiral Buffer Geometry and Reticle Scaling (Theorem 2)

To buffer $M$ parallel surviving modes on chip for delay $\tau_{\text{buf}}$ (physical waveguide length $L_{\text{buf}} = (c/n_g)\tau_{\text{buf}}$) with minimum bend radius $R_{\min}$ and waveguide center-to-center pitch $p_s$:
- **Separate double-wound spirals:** Each double-wound spiral requires a central S-bend turnaround of two $180^\circ$ arcs of radius $R_{\min}$ inside an excluded core of radius $R_0 = 2 R_{\min}$ (area $4\pi R_{\min}^2$), plus annulus area $p_s L_{\text{buf}}$, giving total area
  $$A_{\text{sep}}(M, L_{\text{buf}}) = M\big(4\pi R_{\min}^2 + p_s L_{\text{buf}}\big). \tag{8}$$
- **Zero-skew co-wound $M$-mode double-spiral:** Co-wind all $M$ modes side-by-side as a planar ribbon of width $(M-1)p_s$: track $k \in \{0, \dots, M-1\}$ spirals inward clockwise at radial offset $+k p_s$, executes a **chirality-reversing** central S-bend consisting of a $180^\circ$ clockwise arc of radius $R_{\min} + k p_s$ followed by a $180^\circ$ counter-clockwise arc of radius $R_{\min} + (M-1-k)p_s$, and spirals outward counter-clockwise at the mirrored radial offset $+(M-1-k)p_s$. This layout has **zero waveguide crossings** and **shares a single central core** of radius $R_0 = 2 R_{\min} + (M-1)p_s$, reducing total area to
  $$A_{\text{cowound}}(M, L_{\text{buf}}) = \pi\big(2 R_{\min} + (M-1) p_s\big)^2 + M p_s L_{\text{buf}}. \tag{9}$$
  For every mode $k$, the S-bend arc length is $\pi(2R_{\min} + (M-1)p_s)$ (**exact zero S-bend skew**) and the first-order radial path offsets $+k p_s \Theta$ (inward) and $+(M-1-k)p_s \Theta$ (outward) sum identically to $(M-1)p_s \Theta$. Only a tiny second-order Archimedean curvature residual $\Delta L_{\text{skew}} = O(a^2 (M-1)p_s / R_0^2)$ remains ($a = M p_s / \pi$), evaluated numerically in `verify.py` as $0.0046\,\mu\text{m}$ ($0.03\text{ fs}$) for ULL SiN ($L = 3.18\text{ m}$) and $0.431\,\mu\text{m}$ ($2.87\text{ fs}$) for foundry SiN ($L = 2.35\text{ m}$) — more than $17{,}000\times$ smaller than a $50\text{ ps}$ photon wavepacket.
- **Single-buffer property for $L > 1$:** In a single adaptive round conditioned on outcome $m$, all $L$ fast EO columns $D_m^{(1)}, \dots, D_m^{(L)}$ depend on the *same* measurement outcome $m$; thus only **one** co-wound buffer bank (before $D_m^{(1)}$) is needed, with static picosecond electrical skew matching optical transit between $D_m^{(\ell)}$ and $D_m^{(\ell+1)}$.
- **Pre-mesh transit vs. $S_0$ absorption:** A static SiN Clements mesh of depth $M = 12\text{–}20$ and MZI length $\sim 1\text{ mm}$ ($n_g = 2.0$) provides only $0.08\text{–}0.13\text{ ns}$ of transit delay ($< 1\%$ of a $14\text{ ns}$ loop), while costing $M\alpha_{\text{TO-MZI}} \sim 0.6\text{–}2.9\text{ dB}$; absorbing $S_0$ into $\tilde{U}_{\text{init}}$ saves this full mesh loss at a negligible $<0.01\text{ dB}$ spiral increment.

---

### 5. Coupled Latency, Loss Crossover, FBQC Threshold Bound, and Exact Bosonic Fidelity Scaling (Theorems 3–4)

**Detector-to-Gate Latency & Wavepacket Guardband (Theorem 3A).** Total required buffer delay is
$$\tau_{\text{lat}}(A, M) = \tau_{\text{det}} + \tau_{\text{logic}} \lceil\log_2 A\rceil + \frac{M p_{\text{drv}}}{v_{\text{el}}} + \Delta t_{\text{guard}}(\tau_{\text{RC}}, \sigma_t, \sigma_j), \tag{10}$$
where $\tau_{\text{det}} = 13.9 \pm 0.3\text{ ns}$ for 4 K cryo-CMOS SNSPD readout (Lamberty et al. 2026) vs. $150\text{ ns}$ for room-temperature electronics (Prevedel et al. 2007), $\tau_{\text{logic}} \approx 0.25\text{ ns}$/stage for combinational binary-tree decoding, and $p_{\text{drv}}/v_{\text{el}} \approx 100\,\mu\text{m}/(10^8\text{ m/s}) = 1.0\text{ ps/mode}$ lateral electrical fanout. For a dual-rail path superposition $\frac{1}{\sqrt{2}}(|1,0\rangle + |0,1\rangle)$ with Gaussian photon wavepacket $|\psi_{\text{ph}}(t)|^2 = \mathcal{N}(\Delta t, \sigma_t^2)$, Gaussian trigger jitter $\delta t_j \sim \mathcal{N}(0, \sigma_j^2)$, and first-order EO phase transient $\phi(t) = \phi_{\text{target}}(1 - e^{-(t-\delta t_j)/\tau_{\text{RC}}})\Theta(t-\delta t_j)$ ($\tau_{\text{RC}} = (2\pi f_{3\text{dB}})^{-1}$), the exact jitter-averaged conditional state fidelity is
$$F_{\text{temp}}(\Delta t) = \mathbb{E}_{\delta t_j}\!\left[\left|\frac{1 + \mathcal{O}(\Delta t, \delta t_j)}{2}\right|^2\right], \qquad \mathcal{O}(\Delta t, \delta t_j) = \int_{-\infty}^\infty |\psi_{\text{ph}}(t)|^2\, e^{i(\phi(t)-\phi_{\text{target}})}\, dt. \tag{11}$$
Gauss–Hermite quadrature (`verify.py`, Section 4) confirms that for worst-case $\phi_{\text{target}} = \pi$ and $\sigma_t = 50\text{ ps}$, $F_{\text{temp}} \ge 99.99\%$ requires $\Delta t^* = 0.280\text{ ns}$ ($\sigma_j = 50\text{ ps}$, 30–100 GHz EO) to $0.615\text{ ns}$ ($\sigma_j = 150\text{ ps}$, 30 GHz BTO); choosing $\Delta t_{\text{guard}} = 0.80\text{ ns}$ gives $F_{\text{temp}} = 1.000000$ ($>99.9999\%$) and $\tau_{\text{lat}}(2, 12) = 14.96\text{ ns}$.

**Optical Loss Scaling, Architectural Crossover, and FBQC Bound (Theorems 3B–3C).** Post-measurement conditional loss per photon (in dB) is
$$\text{IL}_{\text{cond}}^{\text{hyb}}(M, L, A) = \alpha_{\text{wg}} \frac{c}{n_g} \tau_{\text{lat}}(A, M) + L\big(d_{\text{static}} \alpha_{\text{TO-MZI}} + \alpha_{\text{EO-PS}}\big), \qquad \text{IL}_{\text{cond}}^{\text{all-EO}}(M, A) = \alpha_{\text{wg}} \frac{c}{n_g} \tau_{\text{lat}}(A, M) + M \alpha_{\text{EO-MZI}}, \tag{12}$$
where $d_{\text{static}} = M$ for generic dense unitaries and $d_{\text{static}} = 1$ for parallel dual-rail single-qubit conditional gates. For generic dense unitaries, Hybrid strictly beats All-EO in optical loss iff
$$L < L_{\text{crit}}(M) := \frac{M \alpha_{\text{EO-MZI}}}{M \alpha_{\text{TO-MZI}} + \alpha_{\text{EO-PS}}} \xrightarrow{M\to\infty} \frac{\alpha_{\text{EO-MZI}}}{\alpha_{\text{TO-MZI}}}, \tag{13}$$
while simultaneously reducing fast EO driver count from $M(M-1)$ to $L M$ (an $(M-1)/L\times$ reduction). Against the ballistic FBQC single-photon loss threshold $\eta_{\text{loss}} < 2.7\%$ ($\text{IL}_{\text{FBQC}} = -10\log_{10}(0.973) = 0.1189\text{ dB}$, Bartolucci et al. 2023), Eq. (12) yields the hard latency-loss bound $\alpha_{\text{wg}} (c/n_g) \tau_{\text{lat}} < 0.1189\text{ dB}$ even ignoring all switch and mesh loss: for foundry SiN ($0.5\text{ dB/m}$, $n_g = 2.0$), this forces $\tau_{\text{lat}} < 1.59\text{ ns}$, proving quantitatively why $13.9\text{ ns}$ cryo-CMOS + foundry SiN ($1.08\text{ dB}$ buffer alone, $9.08\times$ above threshold) cannot meet ballistic FBQC on chip without sub-ns superconducting logic or fiber delay lines, whereas intermediate-scale adaptive circuits ($M = 8\text{–}38$) thrive on chip.

**Exact Bosonic Permanent Infidelity Scaling (Theorem 4).** Let $U_{\text{noisy}} = U_{\text{ideal}} e^{iH}$ with small Hermitian error generator $H$. For a collision-free $n$-photon Fock input $|1_S\rangle$ ($|S| = n$), the exact $n$-photon state overlap is $\langle \psi_{\text{ideal}}|\psi_{\text{noisy}}\rangle = \operatorname{Perm}\big((I + iH - \frac{1}{2}H^2 + \dots)_{S,S}\big)$. Expanding the permanent to second order in $H$, all diagonal phase terms $H_{kk}$ cancel identically (global phase on $|1_S\rangle$), while each pair $(j,k) \subset S$ acquires both $-\sum |H_{jk}|^2$ from $-\frac{1}{2}(H^2)_{jj} - \frac{1}{2}(H^2)_{kk}$ and an equal bosonic 2-cycle permanent term $(iH_{jk})(iH_{kj}) = -|H_{jk}|^2$, giving
$$1 - F_n = \sum_{k \in S} \sum_{r \notin S} |H_{kr}|^2 + 4 \sum_{\substack{j < k \\ j,k \in S}} |H_{jk}|^2 + O(\|H\|^3). \tag{14}$$
For a single fast-EO pure-phase layer with independent phase noise $\delta\phi_a \sim \mathcal{N}(0, \sigma_{\text{EO}}^2)$ conjugated by a Haar-random pre-mesh $V$, $H = V^\dagger \operatorname{diag}(\delta\phi) V$ has exact Weingarten second moment $\mathbb{E}[|H_{jk}|^2] = \sigma_{\text{EO}}^2 \sum_{a=1}^M \mathbb{E}[|V_{aj}|^2 |V_{ak}|^2] = \frac{\sigma_{\text{EO}}^2}{M+1}$ ($j \ne k$). Substituting into Eq. (14) yields the exact leading-order bosonic infidelity per fast-EO layer:
$$1 - \mathbb{E}\big[F_n^{\text{EO-layer}}\big] = \big[n(M-n) + 2n(n-1)\big]\frac{\sigma_{\text{EO}}^2}{M+1} = n\!\left(1 + \frac{n-3}{M+1}\right)\sigma_{\text{EO}}^2 + O(\sigma_{\text{EO}}^4). \tag{15}$$
Thus the fast-EO contribution across $L$ pure-phase columns scales as **$O(L n \sigma_{\text{EO}}^2)$ independent of mesh size $M$**, with **zero fast-EO extinction-ratio leakage**, whereas an all-EO Clements mesh accumulates dynamic phase and ER errors across depth $M$, scaling as $\Theta\big(n(M + n - 2)(\sigma_{\text{EO}}^2 + 2\sigma_{\text{BS,EO}}^2)\big)$.

## Verification

All mathematical theorems, algebraic certificates, Jacobian rank checks, constructive factorizations, numerical synthesis benchmarks, spiral skew integrals, wavepacket overlap quadratures, published-platform scaling tables, and exact Ryser-permanent multi-photon fidelities are verified end-to-end by `/workspace/submission/PC-005649/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls).

Running `python3 /workspace/submission/PC-005649/verify.py` exited with code `0` in `49.67 s` and produced the following verified output:

```text
==============================================================================
SECTION 1: THEOREM 1A — EXACT JACOBIAN RANK & SARD LOWER BOUNDS
==============================================================================
[PASS] Exact Jacobian rank matches min((K-1)M^2, d_eff) across all 25 unitary and 12 Fock-equivalence test cases (37/37).
Selected lower bounds L_LB^unitary(K,M) vs L_LB^Fock(K,M) vs naive min(K-1, M+1):
  M= 2, K= 2: L_LB^unitary= 1, L_LB^Fock= 1 (branch-wise K-1= 1, universal M+1= 3)
  M= 2, K= 3: L_LB^unitary= 2, L_LB^Fock= 1 (branch-wise K-1= 2, universal M+1= 3)
  M= 2, K= 4: L_LB^unitary= 2, L_LB^Fock= 2 (branch-wise K-1= 3, universal M+1= 3)
  M= 2, K= 5: L_LB^unitary= 2, L_LB^Fock= 2 (branch-wise K-1= 4, universal M+1= 3)
  M= 3, K= 4: L_LB^unitary= 2, L_LB^Fock= 2 (branch-wise K-1= 3, universal M+1= 4)
  M= 4, K= 4: L_LB^unitary= 3, L_LB^Fock= 2 (branch-wise K-1= 3, universal M+1= 5)
  M= 4, K= 6: L_LB^unitary= 3, L_LB^Fock= 3 (branch-wise K-1= 5, universal M+1= 5)
  M= 8, K= 8: L_LB^unitary= 5, L_LB^Fock= 4 (branch-wise K-1= 7, universal M+1= 9)
  M=12, K= 2: L_LB^unitary= 1, L_LB^Fock= 1 (branch-wise K-1= 1, universal M+1=13)
  M=12, K= 4: L_LB^unitary= 3, L_LB^Fock= 3 (branch-wise K-1= 3, universal M+1=13)
  M=16, K=16: L_LB^unitary= 9, L_LB^Fock= 8 (branch-wise K-1=15, universal M+1=17)

==============================================================================
SECTION 2: THEOREMS 1B & 1C — EXACT CONSTRUCTIVE FACTORIZATIONS
==============================================================================
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M= 2: max Frobenius error over 20 Haar pairs = 1.275e-15
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M= 4: max Frobenius error over 20 Haar pairs = 3.381e-15
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M= 8: max Frobenius error over 20 Haar pairs = 5.944e-15
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M=12: max Frobenius error over 20 Haar pairs = 7.185e-15
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M=20: max Frobenius error over 20 Haar pairs = 1.259e-14
  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M=32: max Frobenius error over 20 Haar pairs = 1.775e-14
  [PASS] Theorem 1B Pre-Measurement Absorption (N=14, A=2, M=12): commutator err = 0.000e+00, gate err = 6.421e-15
  [PASS] Theorem 1B Low-Rank Refinement (M=16, rank r=2): active fast EO shifters = 2/16, err = 3.748e-15
  [PASS] Theorem 1C-1 (M=2, K=4, L=2 Unitary via odd-cubic zero): 2,000/2,000 Haar 4-tuples exact, max err = 3.094e-15, median = 8.314e-16
  [PASS] Theorem 1C-2 (M=2, K=3, L=1 Fock via cross product): 2,000/2,000 Haar triples exact, max err = 2.715e-15, median = 6.535e-16

==============================================================================
SECTION 3: THEOREM 1D — CLIFFORD OBSTRUCTION & HIGHER-(M,K) SYNTHESIS
==============================================================================
  [PASS] Theorem 1D Clifford Obstruction (M=2, K=5, L=2): exact SOS certificate 4Q(a) >= 1 verified;
         global S^2 minimum P_min = 0.718347, sigma_min = 0.327252 > 0.
  [PASS] Haar-random obstruction fraction at zero-slack (M=2, K=5, L=2): 24/500 (4.80%).
  Numerical synthesis at L = L_LB (3 Haar trials each):
    Unitary M=3, K=4, L=2 (slack=+0): 3/3 exact (<1e-8), max_err=4.07e-13, errs=['4.1e-13', '3.8e-13', '2.2e-13']
    Unitary M=4, K=5, L=3 (slack=+12): 3/3 exact (<1e-8), max_err=3.81e-13, errs=['2.7e-13', '3.8e-13', '2.6e-13']
    Unitary M=4, K=6, L=3 (slack=+6): 3/3 exact (<1e-8), max_err=6.10e-09, errs=['6.1e-09', '1.0e-09', '4.0e-13']
    Unitary M=5, K=5, L=3 (slack=+12): 3/3 exact (<1e-8), max_err=6.21e-12, errs=['1.9e-12', '3.6e-13', '6.2e-12']
    Fock    M=3, K=5, L=2 (slack=+4): 3/3 exact (<1e-8), max_err=3.01e-13, errs=['2.3e-13', '2.9e-13', '3.0e-13']
    Fock    M=4, K=4, L=2 (slack=+6): 3/3 exact (<1e-8), max_err=5.32e-13, errs=['2.9e-13', '2.5e-13', '5.3e-13']
    Fock    M=4, K=5, L=2 (slack=+0): 1/3 exact (<1e-8), max_err=2.26e-04, errs=['2.3e-04', '4.8e-07', '4.5e-09']
    Fock    M=4, K=6, L=3 (slack=+21): 3/3 exact (<1e-8), max_err=2.49e-13, errs=['2.5e-13', '2.0e-13', '1.3e-13']

==============================================================================
SECTION 4: THEOREMS 2 & 3 — SPIRALS, WAVEPACKET OVERLAP & PLATFORM SCALING
==============================================================================
  [PASS] Theorem 2 Co-Wound Double-Spiral Skew Check (M=12):
         ULL SiN (L=3.18 m): residual Archimedean skew = 0.0046 um (0.00003 ps); S-bend skew = 0.0 exact.
         Foundry SiN (L=2.35 m): residual Archimedean skew = 0.4308 um (0.00287 ps); S-bend skew = 0.0 exact.
  Wavepacket temporal switching guardband dt* for F_temp >= 99.99% (phi_target = pi):
    BTO 30 GHz, QD 50 ps, jitter 50 ps    : tau_RC=  5.3 ps | F(0)=0.3085, F(0.8 ns)=1.000000 | dt*=0.280 ns
    BTO 30 GHz, QD 50 ps, jitter 150 ps   : tau_RC=  5.3 ps | F(0)=0.4071, F(0.8 ns)=1.000000 | dt*=0.615 ns
    TFLN 100 GHz, QD 50 ps, jitter 50 ps  : tau_RC=  1.6 ps | F(0)=0.3161, F(0.8 ns)=1.000000 | dt*=0.280 ns
    1 GHz driver, QD 50 ps, jitter 150 ps : tau_RC=159.2 ps | F(0)=0.2093, F(0.8 ns)=0.999173 | dt*=0.970 ns

  Platform comparison at M=12, A=2, K=2 (L=1), n=4 photons (Rodari 2026 scale):
  Platform               |  t_lat | L_buf |  IL_buf |  IL_hyb |   IL_EO |  P4_hyb |   P4_EO |  A_sep |   A_cw | M_ret | L_crit
  SOI_carrier_depl       | 14.96ns | 1.07m | 160.20dB | 165.10dB | 196.20dB |   0.00% |   0.00% |  0.64 |  0.64 |   160 |   7.35
  TFLN_monolithic        | 14.96ns | 1.99m |   5.38dB |   7.58dB |  11.38dB |   0.09% |   0.00% |  3.60 |  3.59 |    28 |   2.73
  TFLN_on_SiN_Damascene  | 14.96ns | 2.14m |   2.14dB |   4.48dB |  12.34dB |   1.62% |   0.00% |  2.58 |  2.57 |    40 |   4.36
  BTO_on_SiN_foundry     | 14.96ns | 2.24m |   1.12dB |   1.82dB |   2.92dB |  18.68% |   6.78% |  2.71 |  2.69 |    38 |   2.57
  BTO_on_SiN_ULL         | 14.96ns | 2.89m |   0.10dB |   0.80dB |   1.90dB |  47.93% |  17.40% | 84.31 | 16.87 |     2 |   2.57

  Mesh-size scaling on Cryogenic BTO-on-SiN Foundry + Cryo-CMOS (A=2, K=2, L=1):
    M |  t_lat | L_buf | IL_hyb |  IL_EO | Drv_hyb | Drv_EO | A_cw(cm2) | Reticle?
    2 | 14.95ns | 2.24m |  1.32dB |  1.42dB |       2 |      2 |     0.450 |      YES
    4 | 14.95ns | 2.24m |  1.42dB |  1.72dB |       4 |     12 |     0.898 |      YES
    8 | 14.96ns | 2.24m |  1.62dB |  2.32dB |       8 |     56 |     1.796 |      YES
   12 | 14.96ns | 2.24m |  1.82dB |  2.92dB |      12 |    132 |     2.694 |      YES
   16 | 14.97ns | 2.24m |  2.02dB |  3.52dB |      16 |    240 |     3.593 |      YES
   20 | 14.97ns | 2.24m |  2.22dB |  4.12dB |      20 |    380 |     4.493 |      YES
   32 | 14.98ns | 2.25m |  2.82dB |  5.92dB |      32 |    992 |     7.195 |      YES
   38 | 14.99ns | 2.25m |  3.12dB |  6.82dB |      38 |   1406 |     8.547 |      YES

  Latency regime comparison on Foundry BTO-on-SiN (M=12, A=2):
    Cryo-CMOS (13.9 ns, Lamberty 2026)    : t_lat= 14.96 ns, L_buf= 2.24 m, IL_buf= 1.121 dB, A_cw= 2.69 cm^2, M_ret=38
    Room-temp (150 ns, Prevedel 2007)     : t_lat=151.06 ns, L_buf=22.64 m, IL_buf=11.322 dB, A_cw=27.18 cm^2, M_ret=3
    Superconducting SFQ/nTron (1.0 ns)    : t_lat=  2.06 ns, L_buf= 0.31 m, IL_buf= 0.155 dB, A_cw= 0.37 cm^2, M_ret=269

  FBQC ballistic per-photon loss bound (Bartolucci 2023: 2.7% = 0.1189 dB):
    BTO_on_SiN_foundry    : IL_buf=1.0794 dB (9.08x FBQC), IL_gate=1.2294 dB (10.34x FBQC), tau_max(buf)=1.59 ns
    BTO_on_SiN_ULL        : IL_buf=0.0947 dB (0.80x FBQC), IL_gate=0.2447 dB (2.06x FBQC), tau_max(buf)=18.08 ns
    TFLN_on_SiN_Damascene : IL_buf=2.0560 dB (17.30x FBQC), IL_gate=2.8010 dB (23.56x FBQC), tau_max(buf)=0.83 ns

==============================================================================
SECTION 5: THEOREM 4 — WEINGARTEN BOSONIC INFIDELITY & PERMANENT BENCHMARK
==============================================================================
  [PASS] Exact Clements MZI decomposition verified for M = 2, 4, 8, 12 (<1e-12).
  Weingarten bosonic permanent infidelity law check (sigma_EO = 0.02 rad, 400 Haar trials each):
    M= 4, n=1: empirical=2.31334e-04 +- 1.2e-05 | exact_pred=2.40000e-04 | ratio=0.9639
    M= 4, n=2: empirical=6.55285e-04 +- 3.1e-05 | exact_pred=6.40000e-04 | ratio=1.0239
    M= 4, n=3: empirical=1.14663e-03 +- 4.8e-05 | exact_pred=1.20000e-03 | ratio=0.9555
    M= 4, n=4: empirical=1.76307e-03 +- 7.2e-05 | exact_pred=1.92000e-03 | ratio=0.9183
    M= 8, n=2: empirical=6.88260e-04 +- 2.3e-05 | exact_pred=7.11111e-04 | ratio=0.9679
    M= 8, n=4: empirical=1.68275e-03 +- 4.5e-05 | exact_pred=1.77778e-03 | ratio=0.9465
    M=12, n=2: empirical=7.46706e-04 +- 2.0e-05 | exact_pred=7.38462e-04 | ratio=1.0112
    M=12, n=4: empirical=1.69666e-03 +- 4.1e-05 | exact_pred=1.72308e-03 | ratio=0.9847

  Exact n-photon conditional fidelity (50 Haar trials; sig_EO=0.02 rad, sig_TO=0.005 rad, ER_TO=40 dB):
  (M, n)     |    All-EO (ER=25 dB) |    All-EO (ER=30 dB) |   Hybrid L=1 (ER_EO=N/A) | Infid. reduction (vs 30dB)
  M= 4, n=2 |  97.833% +- 1.731%  |  99.146% +- 0.631%  |   99.867% +- 0.101%     |     6.40x
  M= 8, n=2 |  95.039% +- 2.120%  |  98.224% +- 0.853%  |   99.752% +- 0.103%     |     7.15x
  M= 8, n=4 |  89.204% +- 4.046%  |  95.041% +- 1.953%  |   99.384% +- 0.205%     |     8.05x
  M=12, n=2 |  92.016% +- 2.725%  |  97.282% +- 1.034%  |   99.656% +- 0.104%     |     7.91x
  M=12, n=4 |  84.163% +- 4.625%  |  92.811% +- 1.963%  |   99.134% +- 0.254%     |     8.30x

==============================================================================
ALL VERIFICATION CHECKS PASSED (runtime: 49.67 s)
==============================================================================
```

## Sources

Every source below was directly retrieved and verified during this investigation:

1. M. Malik et al., *"High-Dimensional Quantum Photonics: Roadmap"*, `arXiv:2604.06528` (April 7, 2026), Sec. 3.4 & 3.4.3. URL: `https://arxiv.org/abs/2604.06528`
2. G. Rodari, T. Francalanci, E. Caruccio, F. Hoch, G. Milani, G. Carvacho, T. Giordani, N. Spagnolo, R. Albiero, N. Di Giano, G. Corrielli, A. Crespi, F. Ceccarelli, M. Bossi, A. Rajan, R. Osellame, U. Chabaud, and F. Sciarrino, *"Beyond quantum linear optics with adaptive boson sampling"*, *Nature Photonics* **20**, 941–949 (2026). DOI: `10.1038/s41566-026-01959-3` — URL: `https://doi.org/10.1038/s41566-026-01959-3`
3. PsiQuantum Team, *"A manufacturable platform for photonic quantum computing"*, *Nature* **641**, 876–883 (2025) / `arXiv:2404.17570`. DOI: `10.1038/s41586-025-08820-7` — URL: `https://doi.org/10.1038/s41586-025-08820-7`
4. N. Lamberty, D. V. Reddy, A. Barua, M. J. Stevens, and T. J. Bartley, *"Real-Time Cryo-CMOS Photon-Number Readout from a Single SNSPD"*, `arXiv:2611.34135` (November 25, 2026). URL: `https://arxiv.org/abs/2611.34135`
5. F. Eltes et al., *"An integrated optical modulator operating at cryogenic temperatures"*, *Nature Materials* **19**, 1164–1168 (2020). DOI: `10.1038/s41563-020-0725-5` — URL: `https://doi.org/10.1038/s41563-020-0725-5`
6. M. Churaev et al., *"A heterogeneously integrated lithium niobate-on-silicon nitride photonic platform"*, *Nature Communications* **14**, 3699 (2023). DOI: `10.1038/s41467-023-39047-7` — URL: `https://doi.org/10.1038/s41467-023-39047-7`
7. C. Wang et al., *"Integrated lithium niobate electro-optic modulators operating at CMOS-compatible voltages"*, *Nature* **562**, 101–104 (2018). DOI: `10.1038/s41586-018-0551-y` — URL: `https://doi.org/10.1038/s41586-018-0551-y`
8. M. Zhang, C. Wang, R. Cheng, A. Shams-Ansari, and M. Lončar, *"Monolithic ultra-high-Q lithium niobate microring resonator"*, *Optica* **4**, 1536–1537 (2017). DOI: `10.1364/OPTICA.4.001536` — URL: `https://doi.org/10.1364/OPTICA.4.001536`
9. C. Taballione et al., *"20-mode universal quantum photonic processor"*, *Quantum* **7**, 1071 (2023). DOI: `10.22331/q-2023-08-01-1071` — URL: `https://doi.org/10.22331/q-2023-08-01-1071`
10. J. Liu et al., *"High-yield, wafer-scale fabrication of ultralow-loss, dispersion-engineered silicon nitride photonic circuits"*, *Nature Communications* **12**, 2236 (2021). DOI: `10.1038/s41467-021-21973-z` — URL: `https://doi.org/10.1038/s41467-021-21973-z`
11. M. W. Puckett et al., *"422 Million intrinsic quality factor planar integrated all-waveguide resonator with sub-MHz linewidth"*, *Nature Communications* **12**, 934 (2021). DOI: `10.1038/s41467-021-21205-4` — URL: `https://doi.org/10.1038/s41467-021-21205-4`
12. H. Lee, T. Chen, J. Li, O. Painter, and K. J. Vahala, *"Ultra-low-loss optical delay line on a silicon chip"*, *Nature Communications* **3**, 867 (2012). DOI: `10.1038/ncomms1876` — URL: `https://doi.org/10.1038/ncomms1876`
13. J. F. Bauters et al., *"Ultra-low-loss high-aspect-ratio $\text{Si}_3\text{N}_4$ waveguides"*, *Optics Express* **19**, 3163–3174 (2011), DOI: `10.1364/OE.19.003163`; and *"Planar waveguides with less than 0.1 dB/m propagation loss fabricated with wafer bonding"*, *Optics Express* **19**, 24090–24101 (2011), DOI: `10.1364/OE.19.024090`. URLs: `https://doi.org/10.1364/OE.19.003163`, `https://doi.org/10.1364/OE.19.024090`
14. W. R. Clements, P. C. Humphreys, B. J. Metcalf, W. S. Kolthammer, and I. A. Walmsley, *"Optimal design for universal multiport interferometers"*, *Optica* **3**, 1460–1465 (2016). DOI: `10.1364/OPTICA.3.001460` — URL: `https://doi.org/10.1364/OPTICA.3.001460`
15. M. Reck, A. Zeilinger, H. J. Bernstein, and P. Bertani, *"Experimental realization of any discrete unitary operator"*, *Physical Review Letters* **73**, 58–61 (1994). DOI: `10.1103/PhysRevLett.73.58` — URL: `https://doi.org/10.1103/PhysRevLett.73.58`
16. M. Yu. Saygin et al., *"Robust Architecture for Programmable Universal Unitaries"*, *Physical Review Letters* **124**, 010501 (2020), DOI: `10.1103/PhysRevLett.124.010501`; and V. López Pastor, J. Lundeen, and F. Marquardt, *"Arbitrary optical wave evolution with Fourier transforms and phase masks"*, *Optics Express* **29**, 38441–38450 (2021), DOI: `10.1364/OE.432787`. URLs: `https://doi.org/10.1103/PhysRevLett.124.010501`, `https://doi.org/10.1364/OE.432787`
17. R. Prevedel et al., *"High-speed linear optics quantum computing using active feed-forward"*, *Nature* **445**, 65–69 (2007). DOI: `10.1038/nature05346` — URL: `https://doi.org/10.1038/nature05346`
18. S. Bartolucci et al., *"Fusion-based quantum computation"*, *Nature Communications* **14**, 1528 (2023). DOI: `10.1038/s41467-023-36493-1` — URL: `https://doi.org/10.1038/s41467-023-36493-1`
19. H. Aghaee Rad et al. (Xanadu), *"Scaling and networking a modular photonic quantum computer"*, *Nature* (2025). DOI: `10.1038/s41586-024-08406-9` — URL: `https://doi.org/10.1038/s41586-024-08406-9`

## Comparison with known results

- **Earlier Physics Commons submissions:** Web search confirmed no prior submissions or solutions exist for PC-005649 / PC-5649.
- **Best published experimental results:**
  - *Rodari et al., Nature Photonics 20, 941–949 (2026)* demonstrated real-time feed-forward Adaptive Boson Sampling only at **2 output photons and 2 output modes** (external EOM + optical fiber delay) and had to rely on offline **post-selection emulation** for **4 photons and 12 spatial modes**.
  - *Taballione et al., Quantum 7, 1071 (2023)* realized a 20-mode SiN Clements processor ($2.9\text{ dB}$ loss, $F_{\text{Haar}} = 97.4\%$), using only slow thermo-optic tuning (no real-time feed-forward).
  - *Xanadu Aurora (Aghaee Rad et al., Nature 2025)* achieved real-time feed-forward across 35 chips using 13 km of off-chip optical fiber interconnects and homodyne detection rather than on-chip path-encoded optical buffering.
  - *PsiQuantum (Nature 2025)* and *Lamberty et al. (arXiv:2611.34135, Nov 2026)* established the key hardware primitives (0.1 dB BTO phase shifters, 0.5 dB/m foundry SiN waveguides, and $13.9 \pm 0.3\text{ ns}$ 4 K cryo-CMOS SNSPD readout), without deriving minimal conditional unitary depth bounds or coupled on-chip buffer/mesh scaling laws.
- **Best published unitary decomposition bounds:**
  - *Reck et al. (1994)* and *Clements et al. (2016)* require $M(M-1)/2$ MZIs and depth $2M-3$ or $M$, scaling fast-EO hardware as $O(M^2)$ switches and $O(M)$ EO depth when made fully active.
  - *Saygin et al. (2020)* and *López Pastor et al. (2021)* interleave *fixed* mixers with $M+1$ programmable phase layers for continuous $U(M)$ universality.
- **What is new here:**
  1. **First exact finite-$K$ conditional depth lower bounds** $L_{\text{LB}}^{\text{unitary}}(K, M) = \lceil(K-1)(M+1)/(M+K-1)\rceil$ and $L_{\text{LB}}^{\text{Fock}}(K, M) = \lceil(K-1)M/(M+K-1)\rceil$ for interleaved slow-programmable / fast-EO architectures, smoothly bridging $K=2$ ($L=1$) and $K\to\infty$ ($L=M+1$ / $M$), together with the **Pre-Measurement Absorption Lemma** eliminating $S_0$ at zero optical cost.
  2. **First exact constructive compressions strictly below $\min(K-1, M+1)$** ($M=2, K=4 \implies L=2$ unitary via odd-cubic zero on $S^2$; $M=2, K=3 \implies L=1$ Fock via $\mathbb{R}^3$ cross product; parallel $4^q$-branch dual-rail $O(1)$-depth feed-forward) and the **first proved zero-slack real-algebraic obstruction** (explicit 5-Clifford counterexample at $M=2, K=5, L=2$ with exact sum-of-squares certificate $4Q(a) \ge 1$).
  3. **First zero-skew, crossing-free co-wound $M$-mode double-spiral buffer area law** ($5.0\times$ ULL-SiN footprint reduction at $M=12$, exposing exact DUV reticle mode limits $M_{\max}^{\text{ret}} = 38$ vs. $3$ for cryo-CMOS vs. room-temperature loops).
  4. **First unified quantitative hardware-scaling synthesis** combining exact Gaussian wavepacket switching overlap, the exact Hybrid vs. All-EO loss crossover $L_{\text{crit}}(M)$, the exact Weingarten bosonic permanent infidelity law $n(1+\frac{n-3}{M+1})\sigma_{\text{EO}}^2$ ($8.30\times$ lower 4-photon conditional infidelity at the Rodari 2026 12-mode scale), and the quantitative ballistic FBQC on-chip buffering bound ($\tau_{\text{lat}} < 1.59\text{ ns}$ for foundry SiN).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-040 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
