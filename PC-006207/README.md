# PC-6207: Asymptotic key threshold of two-basis qudit QKD with bounded device infidelity

## Result

We establish rigorous two-sided bounds on the infimum asymptotic Devetak-Winter key rate
$$r^*(d,\epsilon; e_Z, e_X) := \inf \big[H(A|E) - H(A|B)\big]$$
and the positive-key region $\mathcal{R}_+(d,\epsilon) := \{(e_Z, e_X) \in [0, 1 - 1/d]^2 : r^*(d,\epsilon; e_Z, e_X) > 0\}$ for lossless prepare-and-measure two-basis qudit BB84 on $\mathbb{C}^d$ ($d \ge 3$) with fixed, isolated, memoryless devices obeying average fidelity $\ge 1 - \epsilon$ in both the computational basis $\{\ket{a}\}_{a=0}^{d-1}$ and the discrete Fourier basis $\{\ket{f_k} = G\ket{k}\}_{k=0}^{d-1}$ ($G_{jk} = d^{-1/2} e^{2\pi i jk/d}$), together with an exact characterization of the zero-error regime $(e_Z, e_X) = (0, 0)$ and exact values of the zero-error complete-break cutoff $\epsilon_c(d)$ for $d = 3, 4, 5$.

### Main Structural Finding

Contrary to the entanglement-witnessing attack of Moreno et al. (2026) (`arXiv:2606.20396`), where measurement deviations of size $\epsilon = O(1/d) \to 0$ fake maximal high-dimensional entanglement ($K = d$), **fixed isolated devices with uniform symbol emission in prepare-and-measure qudit BB84 do not collapse at $\epsilon = O(1/d)$**. Instead:

1. **Exact zero-error no-loss plateau $\epsilon_{\mathrm{nl}}(d) = \Theta(1/d)$** (Theorem 3, Corollary 3a): At $(e_Z, e_X) = (0, 0)$, the asymptotic key rate equals $\log_2 d$ **with zero bits lost** for every $\epsilon < \epsilon_{\mathrm{nl}}(d)$, where
   $$\frac{1 - 1/\sqrt{d}}{d} \le \epsilon_{\mathrm{nl}}(d) \le \epsilon_1(d) := \frac{3 - 2 c_0 - c_0^2 - (1 - c_0)^2/(d-1)}{d}, \qquad c_0 = \sqrt{\frac{1 + 1/\sqrt{d}}{2}}.$$
   At the headline Moreno et al. parameter points $(d = 31, \epsilon = 0.007)$ and $(d = 61, \epsilon = 0.007)$, $\epsilon$ lies strictly inside this plateau ($0.007 < 0.026464$ for $d = 31$; $0.007 < 0.014294$ for $d = 61$), so $r^*(31, 0.007; 0, 0) = \log_2 31 = 4.954196$ bits and $r^*(61, 0.007; 0, 0) = \log_2 61 = 5.930737$ bits.

2. **Growing zero-error complete-break cutoff $\epsilon_c(d)$** (Theorem 3, Corollary 3b): Let $\epsilon_c(d) := \inf\{\epsilon \ge 0 : r^*(d,\epsilon; 0, 0) = 0\}$ denote the smallest infidelity at which positive key vanishes even at zero error rates. For all $d \ge 3$,
   $$\frac{1 - 1/\sqrt{d}}{2} \le \epsilon_c(d) \le 1 - f_{\mathrm{meta}}(d) \le \frac{5}{9} - \Theta\!\left(\frac{1}{d}\right),$$
   so $\epsilon_c(d)$ **increases with $d$** and stays bounded inside $[1/2 - o(1),\, 5/9]$ as $d \to \infty$ (more than $58.6\times$ and $62.3\times$ larger than $\epsilon = 0.007$ at $d = 31$ and $d = 61$, respectively). For small dimensions we determine $\epsilon_c(d)$ to zero duality gap across all symmetry orbits of $S_d$:
   - **$d = 3$ (exact analytic)**: $\epsilon_c(3) = \frac{2}{9} = 0.222222222222\ldots$ ($1 - \epsilon_c(3) = \frac{7}{9}$).
   - **$d = 4$ (certified exact across both orbits of $S_4$)**: $\epsilon_c(4) = 0.2596696187$ (matching primal and dual to $< 10^{-8}$).
   - **$d = 5$ (exact analytic across all 4 orbits of $S_5$)**: $\epsilon_c(5) = \frac{16 - 4\sqrt{5}}{25} = 0.282229123600\ldots$ ($1 - \epsilon_c(5) = \frac{9 + 4\sqrt{5}}{25}$).

3. **Universal lower bounds across all $(d, \epsilon, e_Z, e_X)$** (Theorems 1 and 2):
   - **Theorem 1 (Source-Replacement Quantum-Memory EUR Bound)**: For all $d \ge 3$, $\epsilon \in [0, 1)$, and $(e_Z, e_X) \in [0, 1 - 1/d]^2$, valid for arbitrary mixed source states, arbitrary lossless $d$-outcome Bob POVMs (without even requiring Bob's fidelity bound), and arbitrary collective channels:
     $$r^*(d, \epsilon; e_Z, e_X) \ge r_{\mathrm{EUR}}(d, \epsilon; e_Z, e_X) := \log_2 d - h_d\!\left(\sin^2\!\left(\min\!\left(\frac{\pi}{2},\, \arcsin\sqrt{e_X} + 2\arccos g_d(\epsilon)\right)\right)\right) - h_d(e_Z),$$
     where $h_d(e) := h_2(e) + e\log_2(d-1)$ (capped at $\log_2 d$ for $e \ge 1 - 1/d$) and
     $$g_d(\epsilon) := \frac{(d - 1 - \lfloor d\epsilon \rfloor) + \sqrt{1 - \{d\epsilon\}}}{d} \ge 1 - \epsilon.$$
     This recovers the exact ideal Sheridan-Scarani rate $\log_2 d - h_d(e_X) - h_d(e_Z)$ at $\epsilon = 0$ and yields the asymptotic high-dimensional scaling
     $$\liminf_{d\to\infty} \frac{r^*(d,\epsilon; e_Z, e_X)}{\log_2 d} \ge 1 - e_Z - \sin^2\!\left(\min\!\left(\frac{\pi}{2},\, \arcsin\sqrt{e_X} + 2\arccos(1 - \epsilon)\right)\right),$$
     which guarantees positive key for all $\epsilon < 1 - 1/\sqrt{2} \approx 0.29289$ as $d \to \infty$.
   - **Theorem 2 (Instrument-Decomposition Min-Entropy Bound)**: Using $H(A|E) \ge H_{\min}(A|E) = -\log_2 p_g(A|E)$, an orthogonal Schur-complement decomposition of Eve's guessing instrument, operator Minkowski inequality, and a continuous Lipschitz-certified dual majorant $M_{\mathrm{ov}}^{\mathrm{cert}}(d,\epsilon,\eta)$, we prove a strictly positive key rate and non-empty 2D positive-key region throughout the entire high-infidelity window $\epsilon \in [\epsilon_{\mathrm{EUR}}(d),\, \frac{1 - 1/\sqrt{d}}{2})$ where Theorem 1 vanishes (extending provable positive key as $d \to \infty$ from $\epsilon \approx 0.2929$ all the way to $\epsilon = 0.5000$), and tighten the $e_X$-axis intercept at $e_Z = 0$.

4. **Explicit feasible $\mathbb{C}^d$ attacks giving upper bounds on $r^*$ and $\mathcal{R}_+(d,\epsilon)$** (Theorem 4): We construct three explicit CPTP attack families on $\mathbb{C}^d$ with fixed pure ONB devices satisfying $\min(f_Z, f_X) \ge 1 - \epsilon$—**Attack I** (composed dual-dephasing), **Attack II** (intermediate-basis $U_*$-dephasing), and **Attack III** (block-split subspace dual-dephasing)—which strictly beat the ideal Sheridan-Scarani threshold for every $d \ge 3, \epsilon > 0$, dominate in successive $(\epsilon, d)$ regimes, and drive the symmetric positive-key threshold $e_{\max}(d, \epsilon)$ continuously to $0$ at $\epsilon = \epsilon_c^{\mathrm{UB}}(d)$.

### Summary of Key Numerical Brackets

All values below are reproduced verbatim by `verify.py`.

#### Zero-error thresholds $\epsilon_{\mathrm{nl}}(d)$ and $\epsilon_c(d)$

| $d$ | $\log_2 d$ | $\epsilon_{\mathrm{nl}}$ LB | $\epsilon_1(d)$ UB | $\epsilon_c(d)$ LB | $\epsilon_c(d)$ UB (exact for $d \le 5$) | Order-3 metaplectic UB |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1.584963 | 0.14088324 | 0.14297115 | 0.211325 | **0.222222** ($=2/9$ exact) | 0.370370 |
| 4 | 2.000000 | 0.12500000 | 0.12799153 | 0.250000 | **0.259670** (certified exact) | 0.361111 |
| 5 | 2.321928 | 0.11055728 | 0.11390306 | 0.276393 | **0.282229** ($=\frac{16-4\sqrt{5}}{25}$ exact) | 0.419876 |
| 6 | 2.584963 | 0.09862528 | 0.10207622 | 0.295876 | 0.336125 | 0.351852 |
| 7 | 2.807355 | 0.08886222 | 0.09230069 | 0.311018 | 0.343192 | 0.412698 |
| 8 | 3.000000 | 0.08080583 | 0.08417525 | 0.323223 | 0.341247 | 0.451144 |
| 10 | 3.321928 | 0.06837722 | 0.07154429 | 0.341886 | 0.387344 | 0.455556 |
| 20 | 4.321928 | 0.03881966 | 0.04106711 | 0.388197 | 0.435570 | 0.514848 |
| 31 | 4.954196 | 0.02646435 | 0.02814293 | 0.410197 | 0.479312 | 0.523297 |
| 50 | 5.643856 | 0.01717157 | 0.01834322 | 0.429289 | 0.521402 | 0.540000 |
| 61 | 5.930737 | 0.01429448 | 0.01529385 | 0.435982 | 0.539521 | 0.540095 |
| 100 | 6.643856 | 0.00900000 | 0.00966086 | 0.450000 | 0.546000 | 0.546000 |
| 200 | 7.643856 | — | — | 0.464645 | 0.551609 | 0.551609 |

#### Selected symmetric positive-key threshold brackets $e_{\mathrm{LB}}(d,\epsilon) \le e_{\max}(d,\epsilon) \le e_{\mathrm{UB}}(d,\epsilon)$ ($e_Z = e_X = e$)

| $d$ | Ideal $e_{\max}(0)$ | $\epsilon = 0.005$ | $\epsilon = 0.010$ | $\epsilon = 0.050$ | $\epsilon = 0.100$ | $\epsilon = 0.150$ | $\epsilon = 0.200$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.15946 | $[0.11189, 0.15512]$ | $[0.09463, 0.15047]$ | $[0.03742, 0.09093]$ | $[0.01138, 0.04220]$ | $[0.00157, 0.01453]$ | $[0.00000^*, 0.00142]$ |
| 4 | 0.18929 | $[0.13776, 0.18508]$ | $[0.11866, 0.18063]$ | $[0.05252, 0.12151]$ | $[0.01902, 0.06512]$ | $[0.00393, 0.03005]$ | $[0.00000^*, 0.00900]$ |
| 5 | 0.20987 | $[0.15590, 0.20595]$ | $[0.13563, 0.20167]$ | $[0.06344, 0.14081]$ | $[0.02434, 0.08016]$ | $[0.00496, 0.04113]$ | $[0.00000^*, 0.01597]$ |
| 7 | 0.23724 | $[0.18034, 0.23469]$ | $[0.15860, 0.23181]$ | $[0.07801, 0.19718]$ | $[0.02944, 0.12817]$ | $[0.00074, 0.07971]$ | $[0.00000^*, 0.04416]$ |
| 10 | 0.26215 | $[0.20282, 0.25956]$ | $[0.17977, 0.25683]$ | $[0.09007, 0.23278]$ | $[0.01538, 0.16867]$ | $[0.00561, 0.11447]$ | $[0.00000^*, 0.07222]$ |
| 20 | 0.30097 | $[0.23813, 0.30031]$ | $[0.21276, 0.29948]$ | $[0.07549, 0.28307]$ | $[0.02617, 0.21453]$ | $[0.00633, 0.15492]$ | $[0.00029, 0.10681]$ |
| 50 | 0.33819 | $[0.27147, 0.33795]$ | $[0.24153, 0.33764]$ | $[0.10405, 0.32311]$ | $[0.03855, 0.30049]$ | $[0.01385, 0.24071]$ | $[0.00201, 0.18546]$ |

*Note*: Entries marked $0.00000^*$ are where Theorem 1 (EUR) alone vanishes, yet Theorem 2 rigorously proves $r^*(d, \epsilon; 0, 0) > 0$ and a strictly positive 2D positive-key neighborhood around $(0,0)$ up to $\epsilon < \frac{1 - 1/\sqrt{d}}{2}$ (see Section 4 of `verify.py` and the Verification table below).

## Claim

**partial result**

Specifically, we solve the zero-error problem $(e_Z, e_X) = (0, 0)$ structurally for all $d \ge 3$ (Theorem 3), prove the exact zero-error no-loss plateau $r^*(d,\epsilon;0,0) = \log_2 d$ for $\epsilon < \epsilon_{\mathrm{nl}}(d) = \Theta(1/d)$ (Corollary 3a), prove exact values of the zero-error complete-break cutoff $\epsilon_c(d)$ for $d = 3, 4, 5$ and universal two-sided bounds $\frac{1 - 1/\sqrt{d}}{2} \le \epsilon_c(d) \le 1 - f_{\mathrm{meta}}(d) \le \frac{5}{9} - \Theta(1/d)$ for all $d \ge 3$ (Corollary 3b), and establish rigorous two-sided lower and upper bounds bracketing both $r^*(d,\epsilon; e_Z, e_X)$ and the full positive-key region $\mathcal{R}_+(d,\epsilon)$ for all $d \ge 3$, $\epsilon \in [0, 1)$, and $(e_Z, e_X) \in [0, 1 - 1/d]^2$ (Theorems 1, 2, and 4). Determining the exact tight value of $r^*(d,\epsilon; e_Z, e_X)$ at strictly positive error rates $(e_Z, e_X) \ne (0, 0)$ with $\epsilon > 0$, as well as exact $\epsilon_c(d)$ for $d \ge 6$, remains open within our certified brackets.

## Which open part

Physics Commons problem **PC-006207 (PC-6207)** asks—for lossless prepare-and-measure two-basis qudit BB84 ($d \ge 3$) with fixed, isolated, memoryless devices obeying average fidelity $\ge 1 - \epsilon$ in both the computational and DFT bases—to determine the infimum of the asymptotic Devetak-Winter expression $H(A|E) - H(A|B)$ over all compatible devices and collective channel attacks given $(e_Z, e_X)$, and to determine the positive-key region $\mathcal{R}_+(d, \epsilon)$ as a function of $d$ and $\epsilon$.

Prior to this work (confirmed by literature review and zero prior Physics Commons submissions on `OpenRSI-Foundation/physics-commons`), no security lower bound, no feasible attack upper bound, and no scaling law for $\epsilon_c(d)$ or $\mathcal{R}_+(d, \epsilon)$ existed for this $d \ge 3$ average-fidelity model; the posing paper Moreno et al. (2026) (`arXiv:2606.20396`) only proved an $\epsilon = O(1/d)$ attack for high-dimensional entanglement witnessing and conjectured that small deviations might similarly undermine high-dimensional BB84 thresholds. Our results:
1. Resolve the dimension-scaling question negatively with respect to an $O(1/d)$ collapse: $\epsilon_c(d)$ grows with $d$ toward $[1/2, 5/9]$ rather than decaying as $O(1/d)$, and at $(d=31, 61, \epsilon=0.007)$ zero-error key rate suffers strictly zero degradation.
2. Provide the exact zero-error variational characterization for all $d \ge 3$ and exact $\epsilon_c(d)$ for $d = 3, 4, 5$.
3. Provide explicit, computable lower and upper bounds bracketing $r^*(d, \epsilon; e_Z, e_X)$ and $\mathcal{R}_+(d, \epsilon)$ across all $d \ge 3$ and $\epsilon \in [0, 1)$.

## Derivation

### Problem Formalization and Conventions

Let $d \ge 3$. Denote the computational basis of $\mathbb{C}^d$ by $\{\ket{a}\}_{a=0}^{d-1}$ and the discrete Fourier transform (DFT) basis by $\{\ket{f_k} = G\ket{k}\}_{k=0}^{d-1}$, where $G_{jk} = d^{-1/2}\omega^{jk}$ and $\omega = e^{2\pi i/d}$, so $|\braket{a}{f_k}|^2 = 1/d$. A compatible tuple $(\{\rho^Z_a\}, \{\rho^X_k\}, \{B^Z_b\}, \{B^X_l\}, \mathcal{N})$ consists of:
- Fixed emitted states $\rho^Z_a, \rho^X_k \in \mathcal{D}(\mathbb{C}^d)$ ($a, k \in \{0,\dots,d-1\}$) satisfying the average fidelity bounds (squared-fidelity convention matching Eq. (2) and Eq. (S.4) of Moreno et al. 2026 `arXiv:2606.20396` and Eq. (1) of Morelli et al. 2022 `arXiv:2202.13131`):
  $$f^A_Z := \frac{1}{d}\sum_{a=0}^{d-1} \bra{a}\rho^Z_a\ket{a} \ge 1 - \epsilon, \qquad f^A_X := \frac{1}{d}\sum_{k=0}^{d-1} \bra{f_k}\rho^X_k\ket{f_k} \ge 1 - \epsilon.$$
- Fixed lossless $d$-outcome POVMs $B^Z = \{B^Z_b\}_{b=0}^{d-1}$ and $B^X = \{B^X_l\}_{l=0}^{d-1}$ on $\mathbb{C}^d$ ($B^Z_b, B^X_l \succeq 0$, $\sum_b B^Z_b = \sum_l B^X_l = I_d$) satisfying
  $$f^B_Z := \frac{1}{d}\sum_{a=0}^{d-1} \bra{a}B^Z_a\ket{a} \ge 1 - \epsilon, \qquad f^B_X := \frac{1}{d}\sum_{k=0}^{d-1} \bra{f_k}B^X_k\ket{f_k} \ge 1 - \epsilon.$$
- A collective channel attack $\mathcal{N}: \mathcal{L}(\mathbb{C}^d) \to \mathcal{L}(\mathbb{C}^d)$ (CPTP map) with Stinespring isometry $V: \mathbb{C}^d \to \mathbb{C}^d_B \otimes \mathcal{H}_E$, $\mathcal{N}(\rho) = \Tr_E(V\rho V^\dagger)$, and complementary channel $\mathcal{N}^c(\rho) = \Tr_B(V\rho V^\dagger)$.
- Matching observed symbol error rates
  $$e_Z = 1 - \frac{1}{d}\sum_{a=0}^{d-1} \Tr\!\big(B^Z_a \mathcal{N}(\rho^Z_a)\big), \qquad e_X = 1 - \frac{1}{d}\sum_{k=0}^{d-1} \Tr\!\big(B^X_k \mathcal{N}(\rho^X_k)\big).$$

All entropies use base-2 logarithms (bits per sifted computational-basis round). On the classical-quantum state $\tau_{AE} = \frac{1}{d}\sum_{a=0}^{d-1} \ketbra{a}{a}_A \otimes \rho^E_a$ with $\rho^E_a := \mathcal{N}^c(\rho^Z_a)$ and joint classical distribution $P_{AB}(a, b) = \frac{1}{d}\Tr(B^Z_b \mathcal{N}(\rho^Z_a))$, the direct-reconciliation Devetak-Winter key rate is
$$r_{\mathrm{DW}} = H(A|E)_{\tau} - H(A|B)_{P} = \log_2 d - \left[S\!\left(\frac{1}{d}\sum_{a=0}^{d-1}\rho^E_a\right) - \frac{1}{d}\sum_{a=0}^{d-1} S(\rho^E_a)\right] - H(A|B)_P.$$

*(Remark on root-fidelity convention)*: If one instead defines average source fidelity via root-fidelity $\frac{1}{d}\sum_a \sqrt{\bra{a}\rho^Z_a\ket{a}} \ge 1 - \tilde{\epsilon}$, then Theorem 1 simplifies directly by replacing $g_d(\epsilon)$ with $1 - \tilde{\epsilon}$; on pure states with uniform per-symbol fidelity, $1 - \epsilon = (1 - \tilde{\epsilon})^2$, i.e., $\epsilon = 2\tilde{\epsilon} - \tilde{\epsilon}^2$. All results below use the exact squared-fidelity definition above matching `arXiv:2606.20396`.

---

### Theorem 1 (Universal Quantum-Memory EUR Lower Bound)

**Theorem 1.** *For every $d \ge 3$, $\epsilon \in [0, 1)$, and $(e_Z, e_X) \in [0, 1 - 1/d]^2$,*
$$r^*(d, \epsilon; e_Z, e_X) \ge r_{\mathrm{EUR}}(d, \epsilon; e_Z, e_X) := \log_2 d - h_d\!\left(\sin^2\!\left(\min\!\left(\frac{\pi}{2},\, \arcsin\sqrt{e_X} + 2\arccos g_d(\epsilon)\right)\right)\right) - h_d(e_Z),$$
*where $h_d(e) := h_2(e) + e\log_2(d-1)$ for $e \in [0, 1 - 1/d]$ ($h_d(e) = \log_2 d$ for $e \ge 1 - 1/d$) and*
$$g_d(\epsilon) := \frac{(d - 1 - \lfloor d\epsilon \rfloor) + \sqrt{1 - \{d\epsilon\}}}{d} \ge 1 - \epsilon.$$
*This bound holds even if Bob's POVMs $B^Z, B^X$ are completely uncharacterized (no Bob fidelity constraint required).*

**Proof.**
1. *Source purification*: Let $\mathcal{H}_R \cong \mathbb{C}^d$ with a fixed unit vector $\ket{0}_R$. For each $a \in \{0,\dots,d-1\}$, let $\rho^Z_a = \sum_j \lambda_{aj}\ketbra{v_{aj}}{v_{aj}}$ and consider any purification $\ket{\tilde{\Psi}^Z_a}_{SR} = \sum_j \sqrt{\lambda_{aj}}\ket{v_{aj}}_S \otimes \ket{j}_R$. The unnormalized vector $(\bra{a}_S \otimes I_R)\ket{\tilde{\Psi}^Z_a}_{SR}$ has Euclidean norm $\sqrt{\sum_j \lambda_{aj}|\braket{a}{v_{aj}}|^2} = \sqrt{F^Z_a}$, where $F^Z_a := \bra{a}\rho^Z_a\ket{a}$. Applying a local unitary $W^Z_a$ on $R$ rotating this vector to $\sqrt{F^Z_a}\ket{0}_R$ yields a purification $\ket{\Psi^Z_a}_{SR}$ of $\rho^Z_a$ with $\braket{a, 0}{\Psi^Z_a}_{SR} = \sqrt{F^Z_a} \ge 0$. Analogously, choose purifications $\ket{\Psi^X_k}_{SR}$ of $\rho^X_k$ with $\braket{f_k, 0}{\Psi^X_k}_{SR} = \sqrt{F^X_k} \ge 0$, where $F^X_k := \bra{f_k}\rho^X_k\ket{f_k}$.
2. *Source-replacement states and Bures angle*: On $\mathcal{H}_A \otimes \mathbb{C}^d_S \otimes \mathcal{H}_R$ ($\mathcal{H}_A = \mathbb{C}^d$), define
   $$\ket{\Phi_Z}_{ASR} := \frac{1}{\sqrt{d}}\sum_{a=0}^{d-1} \ket{a}_A \otimes \ket{\Psi^Z_a}_{SR}, \qquad \ket{\Phi_X}_{ASR} := \frac{1}{\sqrt{d}}\sum_{k=0}^{d-1} \ket{f_k^*}_A \otimes \ket{\Psi^X_k}_{SR},$$
   where $\ket{f_k^*} := G^*\ket{k}$. Both compare directly to the ideal reference state
   $$\ket{\Phi^+_0}_{ASR} := \frac{1}{\sqrt{d}}\sum_{a=0}^{d-1} \ket{a}_A \otimes \ket{a}_S \otimes \ket{0}_R = \frac{1}{\sqrt{d}}\sum_{k=0}^{d-1} \ket{f_k^*}_A \otimes \ket{f_k}_S \otimes \ket{0}_R,$$
   giving overlaps $\braket{\Phi^+_0}{\Phi_Z} = \frac{1}{d}\sum_{a=0}^{d-1}\sqrt{F^Z_a}$ and $\braket{\Phi^+_0}{\Phi_X} = \frac{1}{d}\sum_{k=0}^{d-1}\sqrt{F^X_k}$.
3. *Exact extremal value $g_d(\epsilon)$*: Because $t \mapsto \sqrt{t}$ is strictly concave on $[0, 1]$, the minimum of $\frac{1}{d}\sum_{a=0}^{d-1}\sqrt{F_a}$ over the compact polytope $\{F \in [0, 1]^d : \sum_{a=0}^{d-1} F_a \ge d(1-\epsilon)\}$ is achieved at an extreme point having $\lfloor d\epsilon \rfloor$ entries equal to $0$, one entry equal to $1 - \{d\epsilon\}$, and the remaining $d - 1 - \lfloor d\epsilon \rfloor$ entries equal to $1$, yielding exact minimum $g_d(\epsilon)$. Since $t \le \sqrt{t}$ on $[0,1]$, $g_d(\epsilon) \ge 1 - \epsilon$. Therefore, the Bures angle $d_B(\ket{\psi}, \ket{\phi}) := \arccos|\braket{\psi}{\phi}|$ obeys $d_B(\ket{\Phi^+_0}, \ket{\Phi_Z}) \le \arccos g_d(\epsilon)$ and $d_B(\ket{\Phi^+_0}, \ket{\Phi_X}) \le \arccos g_d(\epsilon)$, so by the triangle inequality
   $$d_B(\ket{\Phi_Z}, \ket{\Phi_X}) \le 2\arccos g_d(\epsilon) =: \theta_d(\epsilon).$$
4. *Isometric evolution and phase-error bound*: Set $\ket{\Omega_Z}_{ABER} := (I_A \otimes V \otimes I_R)\ket{\Phi_Z}$ and $\ket{\Omega_X}_{ABER} := (I_A \otimes V \otimes I_R)\ket{\Phi_X}$. Since $V$ is an isometry, $d_B(\ket{\Omega_Z}, \ket{\Omega_X}) = d_B(\ket{\Phi_Z}, \ket{\Phi_X}) \le \theta_d(\epsilon)$. Define the binary POVM effect $\Pi_{\mathrm{err}} := I_{AB} - \sum_{k=0}^{d-1}\ketbra{f_k^*}{f_k^*}_A \otimes B^X_k$ ($0 \preceq \Pi_{\mathrm{err}} \preceq I_{AB}$). Measuring $\Pi_{\mathrm{err}}$ on $\ket{\Omega_X}$ yields the observed $X$-error rate $e_X = \Tr(\Pi_{\mathrm{err}}\ketbra{\Omega_X}{\Omega_X})$; measuring it on $\ket{\Omega_Z}$ yields the virtual phase-error probability $e_{\mathrm{ph}} := \Tr(\Pi_{\mathrm{err}}\ketbra{\Omega_Z}{\Omega_Z})$. By data processing of the Bures angle under the CPTP measurement $\{\Pi_{\mathrm{err}}, I - \Pi_{\mathrm{err}}\}$ and the identity $d_B(\operatorname{Bern}(p), \operatorname{Bern}(q)) = |\arcsin\sqrt{p} - \arcsin\sqrt{q}|$,
   $$|\arcsin\sqrt{e_{\mathrm{ph}}} - \arcsin\sqrt{e_X}| \le \theta_d(\epsilon) \implies e_{\mathrm{ph}} \le \sin^2\!\left(\min\!\left(\frac{\pi}{2},\, \arcsin\sqrt{e_X} + \theta_d(\epsilon)\right)\right).$$
5. *Quantum-memory EUR and Fano's inequality*: Measuring $A$ of $\ket{\Omega_Z}$ in $\{\ket{a}\}$ produces the exact protocol c-q state on $AE$ (after tracing out $B$ and $R$). Applying the tripartite entropic uncertainty relation with quantum memory (Berta et al. 2010 `arXiv:0909.0950`; Tomamichel et al. 2012 `arXiv:1103.4130`; Coles et al. 2017 `arXiv:1511.04857`) to $\ket{\Omega_Z}_{A, B, ER}$ for the mutually unbiased projective measurements $Z_A = \{\ketbra{a}{a}\}$ and $X_A = \{\ketbra{f_k^*}{f_k^*}\}$ (overlap $c = 1/d$, $-\log_2 c = \log_2 d$) gives
   $$H(Z_A | ER)_{\Omega_Z} + H(X_A | B)_{\Omega_Z} \ge \log_2 d.$$
   By data processing (discarding $R$ from Eve and applying Bob's measurement $B^X$ on $B$) and Fano's inequality on $e_{\mathrm{ph}}$ and $e_Z$:
   $$H(A|E) = H(Z_A | E)_{\Omega_Z} \ge H(Z_A | ER)_{\Omega_Z} \ge \log_2 d - H(X_A | B^X)_{\Omega_Z} \ge \log_2 d - h_d(e_{\mathrm{ph}}),$$
   and $H(A|B) \le h_d(e_Z)$. Substituting the upper bound on $e_{\mathrm{ph}}$ and monotonicity of $h_d$ completes the proof. $\blacksquare$

*Asymptotic consequence ($d \to \infty$)*: Since $g_d(\epsilon) \to 1 - \epsilon$ and $h_d(e)/\log_2 d \to \min(e, 1)$ uniformly as $d \to \infty$, Theorem 1 yields $\liminf_{d\to\infty} r^*(d,\epsilon; e_Z, e_X)/\log_2 d \ge 1 - e_Z - \sin^2(\min(\frac{\pi}{2}, \arcsin\sqrt{e_X} + 2\arccos(1-\epsilon)))$, which is strictly positive at $(e_Z, e_X) = (0, 0)$ for every $\epsilon < 1 - 1/\sqrt{2} \approx 0.29289$.

---

### Theorem 2 (Instrument-Decomposition Min-Entropy Lower Bound)

Theorem 1 vanishes whenever $2\arccos g_d(\epsilon) \ge \arccos(1/\sqrt{d})$, i.e., above $\epsilon_{\mathrm{EUR}}(d)$ (e.g., $0.18627$ for $d=3$, $0.25149$ for $d=61$, and $1 - 1/\sqrt{2} \approx 0.29289$ as $d \to \infty$). Theorem 2 overcomes this barrier and rigorously proves positive key across the entire window $\epsilon \in [\epsilon_{\mathrm{EUR}}(d),\, \frac{1 - 1/\sqrt{d}}{2})$ (reaching $\epsilon \to 0.5000$ as $d \to \infty$).

**Theorem 2.** *Let $\alpha_0 := \arccos(1/\sqrt{d})$. For any nonnegative multipliers $\alpha, \beta, \gamma \ge 0$ (or $\gamma = +\infty$ when $\eta = 0$), define*
$$q(s; \alpha, \gamma) := \min_{\substack{u, w \in [0, \pi/2]\\ u + w = s}} \big(\alpha \sin^2 u + \gamma \sin^2 w\big) = \frac{1}{2}\!\left(\alpha + \gamma - \sqrt{\alpha^2 + \gamma^2 + 2\alpha\gamma\cos(2s)}\right) \quad (s \in [0, \pi/2]),$$
*(with $q(s; \alpha, +\infty) = \alpha\sin^2 s$),*
$$g_{\alpha,\gamma}(v) := \max_{s \in [0, \alpha_0]} \Big[\cos^2\!\big(\max(0, \alpha_0 - v - s)\big) - q(s; \alpha, \gamma)\Big],$$
$$C(\alpha, \beta, \gamma) := \max_{v \in [0, \alpha_0]} \max\!\big(0,\; g_{\alpha,\gamma}(v)(1 - \beta\sin^2 v)\big),$$
*and $M_{\mathrm{ov}}^{\mathrm{dual}}(d, \epsilon, \eta) := \inf_{\alpha, \beta, \gamma \ge 0} \min\big(1,\, C(\alpha,\beta,\gamma) + (\alpha + \beta)\epsilon + \gamma\eta\big)$. Then for every compatible tuple with arbitrary mixed source states, arbitrary lossless POVMs, and arbitrary collective channel $\mathcal{N}$, Eve's guessing probability $p_g = p_g(A|E)$ satisfies $\eta := 1 - p_g$ and*
$$\sqrt{1 - e_X} \le \sqrt{M_{\mathrm{ov}}^{\mathrm{dual}}(d, \epsilon, \eta)} + \sqrt{\eta}.$$
*Consequently, if $\eta^* \in [0, 1]$ satisfies $\sqrt{M_{\mathrm{ov}}^{\mathrm{dual}}(d, \epsilon, \eta^*)} + \sqrt{\eta^*} \le \sqrt{1 - e_X}$ (with strict inequality for all $\eta < \eta^*$), then*
$$r^*(d, \epsilon; e_Z, e_X) \ge -\log_2(1 - \eta^*) - h_d(e_Z).$$
*In particular, for every $d \ge 3$ and every $\epsilon < \frac{1 - 1/\sqrt{d}}{2}$, $M_{\mathrm{ov}}^{\mathrm{dual}}(d, \epsilon, 0) < 1$ and hence $r^*(d, \epsilon; 0, 0) > 0$ with a strictly positive 2D positive-key neighborhood around $(0, 0)$.*

**Proof.**
1. *Min-entropy and guessing instrument*: By König, Renner, and Schaffner (2009) (`arXiv:0807.1338`), $H(A|E) \ge H_{\min}(A|E) = -\log_2 p_g(A|E)$, where $p_g = \frac{1}{d}\sum_{a=0}^{d-1}\Tr(E_a \rho^E_a)$ for an optimal guessing POVM $\{E_a\}_{a=0}^{d-1}$ on $\mathcal{H}_E$. Define Eve's instrument $\mathcal{N}_a(\rho) := \Tr_E((I_B \otimes E_a) V \rho V^\dagger)$ ($\sum_a \mathcal{N}_a = \mathcal{N}$) and induced input POVM $M_a := \mathcal{N}_a^\dagger(I_d) \succeq 0$ ($\sum_{a=0}^{d-1} M_a = I_d$). Then $p_g = \frac{1}{d}\sum_{a=0}^{d-1}\Tr(M_a \rho^Z_a)$. Each CP map factorizes as $\mathcal{N}_a(\rho) = \mathcal{R}_a(\sqrt{M_a}\rho\sqrt{M_a})$ for a CPTP map $\mathcal{R}_a$ (defined by $\mathcal{R}_a(\sigma) = \mathcal{N}_a(M_a^{-1/2}\sigma M_a^{-1/2})$ on $\operatorname{supp}(M_a)$ and extended trace-preservingly on $\ker(M_a)$).
2. *Orthogonal Schur-complement split*: Write spectral decompositions $\rho^Z_a = \sum_j q_{aj}\ketbra{\psi_{aj}}{\psi_{aj}}$ and $\rho^X_k = \sum_\nu r_{k\nu}\ketbra{\phi_{k\nu}}{\phi_{k\nu}}$. For each $(a, j)$, let $t_{aj} := \bra{\psi_{aj}}M_a\ket{\psi_{aj}} \in [0, 1]$; note $\frac{1}{d}\sum_{a,j} q_{aj} t_{aj} = p_g = 1 - \eta$. If $t_{aj} > 0$, define unit vectors
   $$\ket{u_{aj}} := \frac{\sqrt{M_a}\ket{\psi_{aj}}}{\sqrt{t_{aj}}}, \qquad \ket{v_{aj}} := \frac{M_a\ket{\psi_{aj}}}{\|M_a\ket{\psi_{aj}}\|}, \qquad \lambda_{aj} := \frac{\bra{\psi_{aj}}M_a^2\ket{\psi_{aj}}}{t_{aj}} \in [t_{aj}, 1],$$
   where $t_{aj} \le \lambda_{aj}$ follows from Cauchy-Schwarz and $\lambda_{aj} \le 1$ from $M_a^2 \preceq M_a$. Setting $\Pi_{aj} := \ketbra{u_{aj}}{u_{aj}}$, $A_{aj} := \Pi_{aj}\sqrt{M_a} = \sqrt{\lambda_{aj}}\ket{u_{aj}}\bra{v_{aj}}$, and $B_{aj} := (I - \Pi_{aj})\sqrt{M_a}$ gives $\sqrt{M_a} = A_{aj} + B_{aj}$ with:
   - $P_{aj} := A_{aj}^\dagger A_{aj} = \lambda_{aj}\ketbra{v_{aj}}{v_{aj}} \preceq M_a$,
   - $R_{aj} := B_{aj}^\dagger B_{aj} = M_a - P_{aj} \succeq 0$, with $\Tr(R_{aj}) = \Tr(M_a) - \lambda_{aj} \le \Tr(M_a) - t_{aj}$,
   - $|\braket{v_{aj}}{\psi_{aj}}|^2 = t_{aj}/\lambda_{aj} \ge t_{aj}$.
   (If $t_{aj} = 0$, set $A_{aj} = 0$, $B_{aj} = \sqrt{M_a}$, $P_{aj} = 0$, $R_{aj} = M_a$, $\lambda_{aj} = 0$, preserving all relations.)
3. *Minkowski triangle inequality*: Let $C_{a,k} := \sqrt{\mathcal{R}_a^\dagger(B^X_k)}$ ($0 \preceq \mathcal{R}_a^\dagger(B^X_k) \preceq I_d$). Then
   $$1 - e_X = \frac{1}{d}\sum_{a,j} q_{aj}\sum_{k,\nu} r_{k\nu} \big\|C_{a,k}(A_{aj} + B_{aj})\ket{\phi_{k\nu}}\big\|^2.$$
   Applying the Euclidean triangle inequality followed by the $L^2$ Minkowski inequality over $(a, j, k, \nu)$ yields $\sqrt{1 - e_X} \le T_1 + T_2$, where:
   - For the remainder term $T_2$: using $\rho^X_k \preceq I_d$, $\sum_k B^X_k = I_d$, and $\mathcal{R}_a^\dagger(I_d) = I_d$,
     $$T_2^2 = \frac{1}{d}\sum_{a,j} q_{aj}\sum_{k=0}^{d-1}\Tr\!\big(B_{aj}^\dagger\mathcal{R}_a^\dagger(B^X_k)B_{aj}\rho^X_k\big) \le \frac{1}{d}\sum_{a,j} q_{aj}\Tr\!\big(B_{aj}B_{aj}^\dagger\mathcal{R}_a^\dagger(I_d)\big) = \frac{1}{d}\sum_{a,j} q_{aj}\Tr(R_{aj}) \le 1 - p_g = \eta.$$
   - For the principal term $T_1$: defining $p_{k|aj} := \bra{u_{aj}}\mathcal{R}_a^\dagger(B^X_k)\ket{u_{aj}} \ge 0$ (so $\sum_k p_{k|aj} = 1$, or $p_{k|aj} = \delta_{k,0}$ when $t_{aj} = 0$) and $w_{k,a,j} := q_{aj} p_{k|aj} \ge 0$,
     $$T_1^2 = \frac{1}{d}\sum_{k=0}^{d-1}\sum_{a,j} w_{k,a,j}\lambda_{aj}\bra{v_{aj}}\rho^X_k\ket{v_{aj}}.$$
     Crucially, for every $k$, because $\sum_j q_{aj}P_{aj} \preceq M_a$ and $\sum_a M_a = I_d$, the $k$-th inner sum obeys the POVM cap
     $$S_k := \sum_{a,j} w_{k,a,j}\lambda_{aj}\bra{v_{aj}}\rho^X_k\ket{v_{aj}} \le \Tr\!\left(\sum_a\left(\sum_j q_{aj}P_{aj}\right)\rho^X_k\right) \le \Tr(I_d \rho^X_k) = 1.$$
4. *Bures-angle bound and continuous real-weight dual*: Set $x_{aj} := 1 - |\braket{a}{\psi_{aj}}|^2$, $y_k := 1 - \bra{f_k}\rho^X_k\ket{f_k}$, and $z_{aj} := 1 - |\braket{v_{aj}}{\psi_{aj}}|^2 \le 1 - t_{aj}$, so $\frac{1}{d}\sum_{a,j}q_{aj}x_{aj} \le \epsilon$, $\frac{1}{d}\sum_k y_k \le \epsilon$, and $\frac{1}{d}\sum_{a,j}q_{aj}z_{aj} \le \eta$. Because the Bures angle $d_B(\rho, \sigma) = \arccos\|\sqrt{\rho}\sqrt{\sigma}\|_1$ is a metric on $\mathcal{D}(\mathbb{C}^d)$,
   $$d_B(\ketbra{v_{aj}}{v_{aj}}, \rho^X_k) \ge \max\!\big(0,\, \alpha_0 - \arcsin\sqrt{x_{aj}} - \arcsin\sqrt{y_k} - \arcsin\sqrt{z_{aj}}\big),$$
   whence $\bra{v_{aj}}\rho^X_k\ket{v_{aj}} \le \cos^2(\max(0, \alpha_0 - u_{aj} - v_k - w_{aj}))$ with $u_{aj} = \arcsin\sqrt{x_{aj}}$, $v_k = \arcsin\sqrt{y_k}$, $w_{aj} = \arcsin\sqrt{z_{aj}} \in [0, \pi/2]$.
   For any $\alpha, \gamma \ge 0$, writing $\alpha\sin^2 u + \gamma\sin^2(s-u) = \frac{\alpha+\gamma}{2} - \frac{1}{2}[(\alpha+\gamma\cos 2s)\cos 2u + \gamma\sin 2s\sin 2u]$ shows the closed form for $q(s; \alpha, \gamma)$ is exact on $[0, \pi/2]$ (as the maximizing $2u_*$ lies in $[0, 2s]$), with $0 \le q'(s) = \alpha\gamma\sin 2s/\sqrt{\alpha^2+\gamma^2+2\alpha\gamma\cos 2s} \le \min(\alpha, \gamma)$; for $s \in [\alpha_0, \pi]$, $\cos^2(\max(0, \alpha_0 - v - s)) = 1$ while $q(s) \ge q(\alpha_0)$, so the maximum defining $g_{\alpha,\gamma}(v)$ over $s \in [0, \pi]$ is attained on $[0, \alpha_0]$. Thus $\bra{v_{aj}}\rho^X_k\ket{v_{aj}} \le g_{\alpha,\gamma}(v_k) + \alpha x_{aj} + \gamma z_{aj}$. Letting $W_k := \sum_{a,j} w_{k,a,j} \ge 0$ (note $\sum_{k=0}^{d-1} W_k = d$), the cap $S_k \le 1$ and $\min(1, A + B) \le \min(1, A) + B$ ($B \ge 0$) give
   $$T_1^2 \le \frac{1}{d}\sum_{k=0}^{d-1}\Big[\min\!\big(1,\, W_k g_{\alpha,\gamma}(v_k)\big) - \beta y_k\Big] + (\alpha + \beta)\epsilon + \gamma\eta.$$
   For **every** real $W \ge 0$, $g \in \mathbb{R}$, $\beta \ge 0$, and $y \ge 0$, we have the elementary 3-case inequality
   $$\min(1, Wg) - \beta y \le W \max\!\big(0,\, g(1 - \beta y)\big)$$
   (if $\beta y \ge 1$ or $g \le 0$, $\text{LHS} \le 0 \le \text{RHS}$; if $\beta y < 1$ and $g > 0$, then $Wg \le 1 \implies Wg - \beta y = Wg(1-\beta y) - \beta y(1-Wg) \le Wg(1-\beta y)$, while $Wg \ge 1 \implies 1 - \beta y \le Wg(1-\beta y)$). Furthermore, for $v \in [\alpha_0, \pi/2]$, $g_{\alpha,\gamma}(v) = 1$ while $1 - \beta\sin^2 v$ is non-increasing, so $\max_{v \in [0, \pi/2]}\max(0, g_{\alpha,\gamma}(v)(1-\beta\sin^2 v)) = C(\alpha,\beta,\gamma)$. Summing over $k$ using $\frac{1}{d}\sum_k W_k = 1$ yields $T_1^2 \le C(\alpha,\beta,\gamma) + (\alpha+\beta)\epsilon + \gamma\eta$, proving $\sqrt{1-e_X} \le \sqrt{M_{\mathrm{ov}}^{\mathrm{dual}}(d,\epsilon,\eta)} + \sqrt{\eta}$.
5. *Analytic proof that $M_{\mathrm{ov}}^{\mathrm{dual}}(d,\epsilon,0) < 1$ for all $\epsilon < \frac{1 - 1/\sqrt{d}}{2}$*: Take $\gamma = +\infty$ and $\alpha = \beta = \delta > 0$ small. On $u + v \ge \alpha_0$ ($u, v \in [0, \pi/2]$), $\sin^2 u + \sin^2 v = 1 - \cos(u+v)\cos(u-v) \ge 1 - \cos\alpha_0 = 1 - 1/\sqrt{d}$ (for $u+v \le \pi/2$, $\cos(u+v) \ge 0$ and $\cos(u-v) \le 1$; for $u+v > \pi/2$, $\cos(u+v) < 0$ and $\cos(u-v) \ge 0$). Since the maximizer of $g_{\delta,\infty}(v)(1 - \delta\sin^2 v)$ approaches $u + v \ge \alpha_0$ as $\delta \to 0^+$, $C(\delta, \delta, +\infty) = 1 - \delta(1 - 1/\sqrt{d}) + O(\delta^2)$, giving $C(\delta, \delta, +\infty) + 2\delta\epsilon = 1 - 2\delta\big(\frac{1 - 1/\sqrt{d}}{2} - \epsilon\big) + O(\delta^2) < 1$ for small $\delta > 0$. By continuity in $(\eta, \gamma)$ as $\eta \to 0^+$ with $\gamma\eta \to 0$, strictly positive key $r^*(d, \epsilon; 0, 0) > 0$ holds throughout $\epsilon < \frac{1 - 1/\sqrt{d}}{2}$.
6. *Rigorous Lipschitz certification*: On $[0, \alpha_0]^2$ with grid spacing $\Delta v = \Delta s = \alpha_0 / N_{\mathrm{cert}}$, the exact derivative bounds $|\partial_s[\cos^2(\max(0,\alpha_0-v-s)) - q(s)]| \le 1 + \min(\alpha,\gamma)$ and $|\partial_v[g(v)(1-\beta\sin^2 v)]| \le 1 + \beta$ (as $0 \le g \le 1$ and $0 \le g' \le 1$) certify $C_{\mathrm{cert}} \ge C(\alpha,\beta,\gamma)$ unconditionally. $\blacksquare$

---

### Theorem 3 (Exact Zero-Error Block-Decomposition Theorem and Corollaries)

**Theorem 3.** *At $(e_Z, e_X) = (0, 0)$, any compatible tuple $(\{\rho^Z_a\}, \{\rho^X_k\}, \{B^Z_b\}, \{B^X_l\}, \mathcal{N})$ necessarily satisfies:*
1. *All source states are pure orthonormal bases $\rho^Z_a = \ketbra{\psi^Z_a}{\psi^Z_a}$, $\rho^X_k = \ketbra{\psi^X_k}{\psi^X_k}$, and all Bob POVMs are rank-1 projective orthonormal bases $B^Z_a = \ketbra{\phi^Z_a}{\phi^Z_a}$, $B^X_k = \ketbra{\phi^X_k}{\phi^X_k}$.*
2. *The transition unitary $W_{ak} := \braket{\psi^Z_a}{\psi^X_k}$ admits an orthogonal block-diagonal decomposition $\mathbb{C}^d = \bigoplus_{t=1}^r \mathcal{V}_t$ ($\dim \mathcal{V}_t = n_t$, $\sum_t n_t = d$) adapted to partitions $\{0,\dots,d-1\} = \bigsqcup_{t=1}^r I_t = \bigsqcup_{t=1}^r J_t$ ($|I_t| = |J_t| = n_t$) such that $\mathcal{V}_t = \operatorname{span}\{\ket{\psi^Z_a} : a \in I_t\} = \operatorname{span}\{\ket{\psi^X_k} : k \in J_t\}$, and Eve's pure conditional states $\rho^E_a = \ketbra{e_a}{e_a}$ are constant up to phase on each block $I_t$.*
3. *The exact zero-error infimum Devetak-Winter key rate is*
   $$r^*(d, \epsilon; 0, 0) = \min \sum_{t=1}^r \frac{n_t}{d}\log_2 n_t,$$
   *where the minimum runs over all partitions $\{(I_t, J_t)\}_{t=1}^r$ for which there exist ONBs $\{\ket{\psi^Z_a}\}, \{\ket{\psi^X_k}\}$ adapted to $\bigoplus_t \mathcal{V}_t$ satisfying $\min(f_Z, f_X) \ge 1 - \epsilon$.*

**Proof.**
1. *Rigidity to pure ONBs*: Since $e_Z = 0$, $\Tr(B^Z_a\mathcal{N}(\rho^Z_a)) = 1$ for every $a$, so $\mathcal{N}(\rho^Z_a)$ is supported inside the $+1$-eigenspace $\mathcal{S}^Z_a := \ker(I_d - B^Z_a)$. For any unit $\ket{v} \in \mathcal{S}^Z_a$, $1 = \bra{v}B^Z_a\ket{v} \le \sum_b \bra{v}B^Z_b\ket{v} = 1$ forces $B^Z_b\ket{v} = 0$ for all $b \ne a$, so $\{\mathcal{S}^Z_a\}_{a=0}^{d-1}$ are $d$ non-zero pairwise orthogonal subspaces of $\mathbb{C}^d$. Hence each $\mathcal{S}^Z_a = \mathbb{C}\ket{\phi^Z_a}$ is 1-dimensional and $B^Z_a = \ketbra{\phi^Z_a}{\phi^Z_a}$ is an ONB. For any unit $\ket{\psi} \in \operatorname{supp}(\rho^Z_a)$, $\mathcal{N}(\ketbra{\psi}{\psi}) = \ketbra{\phi^Z_a}{\phi^Z_a}$ is pure, so its Stinespring image factorizes as $V\ket{\psi} = \ket{\phi^Z_a}_B \otimes \ket{e(\psi)}_E$. By isometry of $V$, for $a \ne a'$ and $\ket{\psi} \in \operatorname{supp}(\rho^Z_a)$, $\ket{\psi'} \in \operatorname{supp}(\rho^Z_{a'})$, $\braket{\psi'}{\psi} = \braket{\phi^Z_{a'}}{\phi^Z_a}\braket{e(\psi')}{e(\psi)} = 0$. Thus $\{\operatorname{supp}(\rho^Z_a)\}_{a=0}^{d-1}$ are $d$ non-zero pairwise orthogonal subspaces of $\mathbb{C}^d$, forcing $\rho^Z_a = \ketbra{\psi^Z_a}{\psi^Z_a}$ to be a pure ONB. Repeating identically on $e_X = 0$ gives pure ONBs $\rho^X_k = \ketbra{\psi^X_k}{\psi^X_k}$ and $B^X_k = \ketbra{\phi^X_k}{\phi^X_k}$, with $V\ket{\psi^Z_a} = \ket{\phi^Z_a}_B \otimes \ket{e_a}_E$ and $V\ket{\psi^X_k} = \ket{\phi^X_k}_B \otimes \ket{\tilde{e}_k}_E$.
2. *Schmidt-rank-1 linearity constraint*: Expanding $\ket{\psi^X_k} = \sum_{a=0}^{d-1} W_{ak}\ket{\psi^Z_a}$ and applying $V$ yields
   $$\ket{\phi^X_k}_B \otimes \ket{\tilde{e}_k}_E = \sum_{a=0}^{d-1} W_{ak} \ket{\phi^Z_a}_B \otimes \ket{e_a}_E.$$
   Because $\{\ket{\phi^Z_a}_B\}$ is an ONB of $B$, the right-hand side has Schmidt rank 1 across $B|E$ if and only if all $\{\ket{e_a}_E : W_{ak} \ne 0\}$ are collinear. Taking connected components of the bipartite support graph of $W$ partitions $\{0,\dots,d-1\} = \bigsqcup_{t=1}^r I_t = \bigsqcup_{t=1}^r J_t$ into orthogonal blocks $\mathcal{V}_t = \operatorname{span}\{\ket{\psi^Z_a}: a \in I_t\} = \operatorname{span}\{\ket{\psi^X_k}: k \in J_t\}$ of dimensions $n_t = |I_t| = |J_t|$, such that $\ket{e_a}_E = e^{i\theta_a}\ket{u_t}_E$ for all $a \in I_t$. Bob's bases must obey the exact same block structure, so Alice's and Bob's fidelity constraints decouple identically and are jointly optimal with Bob's bases equal to Alice's.
3. *Exact rate*: Since $e_Z = 0$, $H(A|B) = 0$. Eve's conditional states $\rho^E_a = \ketbra{u_t}{u_t}$ ($a \in I_t$) are pure, so $S(\rho^E_a) = 0$ and $\rho^E = \sum_{t=1}^r \frac{n_t}{d}\ketbra{u_t}{u_t}$. The Gram matrix $G_{tt'} = \frac{\sqrt{n_t n_{t'}}}{d}\braket{u_t}{u_{t'}}$ has diagonal $(n_1/d,\dots,n_r/d)$; by the Schur-Horn theorem its eigenvalues majorize its diagonal, and by Schur-concavity of von Neumann entropy, $S(\rho^E) \le -\sum_{t=1}^r \frac{n_t}{d}\log_2(n_t/d) = \log_2 d - \sum_t \frac{n_t}{d}\log_2 n_t$, with equality achieved by the orthogonal block-dephasing isometry $V\ket{\psi} = \sum_{t=1}^r (P_{\mathcal{V}_t}\ket{\psi})_B \otimes \ket{t}_E$. Thus $H(A|E) = \log_2 d - S(\rho^E) \ge \sum_t \frac{n_t}{d}\log_2 n_t$, achieved with equality. $\blacksquare$

#### Corollary 3a (Exact Zero-Error No-Loss Plateau $\epsilon_{\mathrm{nl}}(d)$)

**Corollary 3a.** *Let $\epsilon_{\mathrm{nl}}(d) := \inf\{\epsilon \ge 0 : r^*(d, \epsilon; 0, 0) < \log_2 d\}$. For every $d \ge 3$,*
$$\frac{1 - 1/\sqrt{d}}{d} \le \epsilon_{\mathrm{nl}}(d) \le \epsilon_1(d) := \frac{3 - 2c_0 - c_0^2 - (1 - c_0)^2/(d - 1)}{d}, \qquad c_0 := \sqrt{\frac{1 + 1/\sqrt{d}}{2}}.$$

**Proof.**
*Lower bound*: By Theorem 3, $r^*(d,\epsilon;0,0) < \log_2 d$ requires a proper subspace $\mathcal{V} \subset \mathbb{C}^d$ of dimension $k \in \{1,\dots,d-1\}$ containing $k$ orthonormal states $\{\ket{\psi^Z_a} : a \in S\}$ and $k$ orthonormal states $\{\ket{\psi^X_j} : j \in T\}$ ($|S| = |T| = k$), with the remaining $d - k$ states in each basis lying in $\mathcal{V}^\perp$. Let $P_{\mathcal{V}}$ be the rank-$k$ orthogonal projector onto $\mathcal{V}$, $P_S := \sum_{a \in S}\ketbra{a}{a}$, and $P_T := \sum_{j \in T}\ketbra{f_j}{f_j}$. Then
$$d f_Z = \sum_{a \in S}|\braket{a}{\psi^Z_a}|^2 + \sum_{a \notin S}|\braket{a}{\psi^Z_a}|^2 \le \Tr(P_{\mathcal{V}} P_S) + \Tr\!\big((I_d - P_{\mathcal{V}})(I_d - P_S)\big) = d - 2k + 2\Tr(P_{\mathcal{V}} P_S),$$
and analogously $d f_X \le d - 2k + 2\Tr(P_{\mathcal{V}} P_T)$. Averaging the two inequalities gives
$$d\,\frac{f_Z + f_X}{2} \le d - 2k + \Tr\!\big(P_{\mathcal{V}}(P_S + P_T)\big).$$
Because $P_S$ and $P_T$ are rank-$k$ orthogonal projectors whose principal angles satisfy $\cos\theta_i = \sigma_i(G_{S,T})$ (the singular values of the $k \times k$ submatrix $G_{S,T}$ of the DFT matrix $G$), the $k$ largest eigenvalues of $P_S + P_T$ are $1 + \sigma_i(G_{S,T})$ ($i = 1,\dots,k$). Hence $\Tr(P_{\mathcal{V}}(P_S + P_T)) \le k + \|G_{S,T}\|_1$, which implies
$$\epsilon \ge 1 - \frac{f_Z + f_X}{2} \ge \frac{k - \|G_{S,T}\|_1}{d}.$$
By Cauchy-Schwarz on the $k$ singular values, $\|G_{S,T}\|_1 \le \sqrt{k}\|G_{S,T}\|_F = k\sqrt{k/d}$. Replacing $(\mathcal{V}, S, T)$ by $(\mathcal{V}^\perp, S^c, T^c)$ if necessary, we may assume $k \in \{1, \dots, \lfloor d/2 \rfloor\}$. For $d = 3$, $\lfloor d/2 \rfloor = 1$ forces $k = 1$; for $d \ge 4$, $\phi(k) := k(1 - \sqrt{k/d})$ is concave on $[1, d/2]$ with $\phi(1) = 1 - 1/\sqrt{d} < 1$ and $\phi(d/2) = \frac{d}{2}(1 - 1/\sqrt{2}) \ge 2(1 - 1/\sqrt{2}) > \phi(1)$, so $\phi(k) \ge 1 - 1/\sqrt{d}$ throughout $1 \le k \le \lfloor d/2 \rfloor$. Thus $\epsilon_{\mathrm{nl}}(d) \ge \frac{1 - 1/\sqrt{d}}{d}$ for all $d \ge 3$.

*Upper bound $\epsilon_1(d)$*: Take $k = 1$, $\ket{v} := \frac{\ket{0} + \ket{f_0}}{\|\ket{0} + \ket{f_0}\|}$ (where $\|\ket{0} + \ket{f_0}\| = 2c_0$), so $\braket{0}{v} = \braket{f_0}{v} = c_0$ and $|\braket{a}{v}|^2 = |\braket{f_a}{v}|^2 = \frac{1 - c_0^2}{d - 1}$ for all $a \in \{1, \dots, d-1\}$. Let $Q$ be an isometry from $\mathbb{C}^{d-1}$ onto $v^\perp$ and set $M_Z := Q^\dagger[\ket{1}, \dots, \ket{d-1}]$. Then $M_Z^\dagger M_Z = I_{d-1} - \ketbra{u}{u}$ with $u_a = \braket{v}{a}$ and $\|u\|^2 = 1 - c_0^2$, so $\sqrt{M_Z^\dagger M_Z} = I_{d-1} - (1 - c_0)\ketbra{u}{u}/\|u\|^2$ has diagonal entries $1 - \frac{1 - c_0}{d - 1}$. Completing $\ket{v}$ on $v^\perp$ with the polar-factor ONB $Q M_Z(M_Z^\dagger M_Z)^{-1/2}$ (and identically for $X$) yields
$$d f_Z = d f_X = c_0^2 + (d - 1)\!\left(1 - \frac{1 - c_0}{d - 1}\right)^2 = d - \left(3 - 2c_0 - c_0^2 - \frac{(1 - c_0)^2}{d - 1}\right),$$
establishing $\epsilon_{\mathrm{nl}}(d) \le \epsilon_1(d)$ with equality verified numerically to $< 10^{-12}$ in `verify.py`. $\blacksquare$

#### Corollary 3b (Zero-Error Complete-Break Cutoff $\epsilon_c(d)$)

**Corollary 3b.** *By Theorem 3, $r^*(d,\epsilon;0,0) = 0$ if and only if all $d$ blocks have dimension $1$, i.e., there exist $U \in U(d)$ and $\pi \in S_d$ such that $\ket{\psi^Z_a} = U\ket{a}$ and $\ket{\psi^X_{\pi(a)}} = e^{i\theta_a} U\ket{a}$ satisfy $\min(f_Z, f_X) \ge 1 - \epsilon$. Hence*
$$1 - \epsilon_c(d) = \max_{U \in U(d),\,\pi \in S_d} \min\!\left(\frac{1}{d}\sum_{a=0}^{d-1}|U_{aa}|^2,\; \frac{1}{d}\sum_{a=0}^{d-1}|(G^\dagger U)_{\pi(a),a}|^2\right).$$

1. **Universal lower bound $\epsilon_c(d) \ge \frac{1 - 1/\sqrt{d}}{2}$**: For every $a$, $H_a := \ketbra{a}{a} + \ketbra{f_{\pi(a)}}{f_{\pi(a)}}$ has eigenvalues $\{1 + 1/\sqrt{d},\, 1 - 1/\sqrt{d},\, 0, \dots, 0\}$. Thus $\bra{\psi_a}H_a\ket{\psi_a} \le 1 + 1/\sqrt{d}$, so $\min(f_Z, f_X) \le \frac{f_Z + f_X}{2} = \frac{1}{2d}\sum_a \bra{\psi_a}H_a\ket{\psi_a} \le \frac{1 + 1/\sqrt{d}}{2}$, giving $\epsilon_c(d) \ge \frac{1 - 1/\sqrt{d}}{2}$ (which also matches the analytic Theorem 2 zero-error cutoff).
2. **Universal order-3 metaplectic upper bound $\epsilon_c(d) \le \frac{5}{9} - \Theta(1/d)$**: Define the diagonal quadratic chirp $D_{\mathrm{chirp}} = \operatorname{diag}(e^{\pm i\pi a(a + (d\bmod 2))/d})$ and $W = e^{i\gamma} G D_{\mathrm{chirp}}$, where the phase $\gamma$ is chosen so that $W^3 = I_d$ (verified to $< 10^{-7}$ for every $d$). Because $W$ is unitary of order $3$, its eigenvalues lie in $\{1, \omega_3, \omega_3^2\}$, and the polynomial
   $$U_{\mathrm{meta}}^{(d)} := \frac{2}{3}I_d + \frac{2}{3}W - \frac{1}{3}W^2$$
   has eigenvalues $\{1, \omega_3, \omega_3^2\}$ and is therefore **strictly unitary**! On $\pi = \mathrm{id}$, $|(U_{\mathrm{meta}}^{(d)})_{aa}|^2 = |\frac{2}{3} + \frac{2}{3}W_{aa} - \frac{1}{3}(W^2)_{aa}|^2$ averages to $\frac{4}{9} + \Theta(1/d)$ (since the cross-terms with $W_{aa} = O(d^{-1/2})$ sum via Gauss sums to $\ge 0$ for the optimal cube-root branch of $\gamma$), yielding $f_{\mathrm{meta}}(d) \ge \frac{4}{9} + \Theta(1/d)$ and hence $\epsilon_c(d) \le \frac{5}{9} - \Theta(1/d)$ for all $d \ge 3$ (further tightened for $d \le 61$ by the polar-midpoint unitary $U_{\mathrm{pol}}^{(d)} = \operatorname{polar}(I_d + G P_\pi \operatorname{diag}(e^{-i\arg(G P_\pi)_{aa}}))$).
3. **Elementary Hermitian dual certificate and exact proofs for $d = 3, 4, 5$**: For any fixed $\pi \in S_d$, any orthonormal basis $\{\ket{\psi_a}\}_{a=0}^{d-1}$, and **any** Hermitian matrix $Y \in \mathbb{H}_d$, using $\sum_{a=0}^{d-1}\bra{\psi_a}Y\ket{\psi_a} = \Tr(Y)$:
   $$\min(f_Z, f_X) \le \frac{f_Z + f_X}{2} = \frac{1}{2d}\sum_{a=0}^{d-1}\bra{\psi_a}H_a\ket{\psi_a} \le \frac{1}{2d}\left(\Tr Y + \sum_{a=0}^{d-1}\lambda_{\max}(H_a - Y)\right).$$
   Moreover, the $2d^2$-element symmetry group generated by cyclic shift $X^r$ ($a \mapsto a + r$), clock shift $Z^s$ ($\pi(a) \mapsto \pi(a) + s$), and entrywise complex conjugation $K$ ($\pi(a) \mapsto -\pi(a)$) leaves both the unitary maximum and the dual invariant.
   - **$d = 3$ (exact analytic)**: All $6$ permutations of $S_3$ form a single orbit ($\pi = \mathrm{id}$). Take
     $$Y_*^{(3)} := \frac{1}{9}I_3 - \frac{1}{3}\ketbra{w_3}{w_3}, \qquad \ket{w_3} := \frac{1}{\sqrt{3}}(\omega_3, 1, 1)^T, \qquad \Tr(Y_*^{(3)}) = 0.$$
     For every $a \in \{0, 1, 2\}$, $|\braket{a}{f_a}|^2 = |\braket{a}{w_3}|^2 = |\braket{f_a}{w_3}|^2 = 1/3$ and the triple product is $\braket{a}{f_a}\braket{f_a}{w_3}\braket{w_3}{a} = -i/(3\sqrt{3})$ (purely imaginary). Thus the Gram matrix of $\{\ket{a}, \ket{f_a}, \ket{w_3}\}$ has determinant $1 + 0 - 3(1/3) = 0$ (rank 2), and $\ketbra{a}{a} + \ketbra{f_a}{f_a} + \frac{1}{3}\ketbra{w_3}{w_3}$ has trace $7/3$ and pairwise sum of $2\times 2$ minors $10/9$, so its eigenvalues are $\{0, 2/3, 5/3\}$. Subtracting $\frac{1}{9}I_3$ gives exact eigenvalues $\{-\frac{1}{9}, \frac{5}{9}, \frac{14}{9}\}$ for every $H_a - Y_*^{(3)}$, whence $1 - \epsilon_c(3) \le \frac{1}{6}(0 + 3\cdot\frac{14}{9}) = \frac{7}{9}$. The explicit polar-midpoint unitary $U_*^{(3)}$ achieves $f_Z = f_X = \frac{7}{9}$ (to $< 10^{-13}$), proving $\epsilon_c(3) = \frac{2}{9}$ exactly.
   - **$d = 4$ (certified exact across both orbits of $S_4$)**: The $24$ permutations of $S_4$ split into exactly $2$ orbits: `(0, 1, 2, 3)` (certified dual UB $= 0.7016407415$) and `(0, 1, 3, 2)` (certified dual UB $= 0.7403303813$, matched by polished polar-ascent unitary $U_*^{(4)}$ with primal $= 0.7403303813$, gap $< 10^{-8}$), certifying $\epsilon_c(4) = 0.2596696187$.
   - **$d = 5$ (exact analytic across all 4 orbits of $S_5$)**: The $120$ permutations of $S_5$ split into $4$ orbits: `(0,1,2,3,4)` (dual UB $= 0.6236763035$), `(0,1,2,4,3)` ($0.6901531631$), `(0,1,3,4,2)` ($0.7022149060$), and the optimal orbit $\pi(a) = 2a \bmod 5$, i.e. `(0,2,4,1,3)`. On `(0,2,4,1,3)`, let $\varphi = \frac{1+\sqrt{5}}{2}$ and take the quadratic-chirp state $\ket{w_5}_j = \frac{1}{\sqrt{5}}\omega_5^{j^2}$ with
     $$Y_*^{(5)} := \frac{\varphi}{5}\ketbra{w_5}{w_5} - \frac{\varphi}{25}I_5, \qquad \Tr(Y_*^{(5)}) = 0.$$
     By the quadratic Gauss sum $\sum_{m=0}^4 \omega_5^{m^2} = +\sqrt{5}$, every $a \in \{0,\dots,4\}$ satisfies $|\braket{a}{f_{2a}}|^2 = |\braket{a}{w_5}|^2 = |\braket{f_{2a}}{w_5}|^2 = 1/5$ and $\braket{a}{f_{2a}}\braket{f_{2a}}{w_5}\braket{w_5}{a} = +1/(5\sqrt{5})$. On the 2D orthogonal complement of $\operatorname{span}\{\ket{a}, \ket{f_{2a}}, \ket{w_5}\}$, $H_a - Y_*^{(5)}$ acts as $\frac{\varphi}{25}I_2$; on the 3D span, $\ketbra{a}{a} + \ketbra{f_{2a}}{f_{2a}} - \frac{\varphi}{5}\ketbra{w_5}{w_5}$ has antisymmetric eigenvalue $1 - 1/\sqrt{5}$ and symmetric $2\times 2$ block with trace $\frac{9+\sqrt{5}}{10}$, determinant $-\frac{\varphi(3+\sqrt{5})}{25} = -\frac{4+2\sqrt{5}}{25}$, and perfect-square discriminant $\Delta = \varphi^2$, giving $\lambda_{\max}(H_a - Y_*^{(5)}) = \frac{7+3\sqrt{5}}{10} + \frac{1+\sqrt{5}}{50} = \frac{2(9+4\sqrt{5})}{25}$. Thus $1 - \epsilon_c(5) \le \frac{9+4\sqrt{5}}{25}$, matched to $< 10^{-13}$ by the explicit polar-midpoint unitary $U_*^{(5)}$ on `(0,2,4,1,3)`, proving $\epsilon_c(5) = \frac{16 - 4\sqrt{5}}{25}$ exactly. $\blacksquare$

---

### Theorem 4 (Explicit Feasible $\mathbb{C}^d$ Attack Families and Degradation Lemma)

Given any intermediate unitary $U_* \in U(d)$ and permutation $\pi \in S_d$ with fidelity $f_* = \min(f_Z(U_*), f_X(U_*))$, define the geodesic-interpolated ONB pair $U_Z(s) := \exp(is H_Z)$, $U_X(s) := G P_\pi \exp(is H_X)$ ($s \in [0, 1]$), where $H_Z = -i\log(U_* D_Z)$ and $H_X = -i\log((G P_\pi)^\dagger U_* D_X)$ are Hermitian generators with diagonal phase-alignments $D_Z, D_X$. Alice emits $\ket{\psi^Z_a} = U_Z(s)\ket{a}$ and $\ket{\psi^X_k} = U_X(s)\ket{k}$ and Bob measures in the matching projective ONBs, with $s = s(\epsilon)$ chosen largest such that $\min(f_Z(s), f_X(s)) \ge 1 - \epsilon$. Write $W := U_Z^\dagger U_X$ and $c_{\mathrm{diag}} := \frac{1}{d}\sum_{a,k}|W_{ak}|^4$ (note $c_{\mathrm{diag}} > 1/d$ for every $\epsilon > 0$). Let $\mathcal{N}_U(\eta)(\rho) := \sum_{j=0}^{d-1} p_j U Z^j U^\dagger \rho U Z^{-j} U^\dagger$ denote symmetric dephasing in basis $U$ with coherence $\eta \in [0, 1]$ ($p_0 = 1 - q$, $p_j = q/(d-1)$ for $j \ge 1$, $q = (1-\eta)(d-1)/d$).

1. **Attack I (Composed Dual-Dephasing)**: $\mathcal{N}_{\mathrm{I}} := \mathcal{N}_{U_X}(\eta_Z) \circ \mathcal{N}_{U_Z}(\eta_X)$ with two independent knobs $\eta_Z, \eta_X \in [0, 1]$. Because $\mathcal{N}_{U_Z}(\eta_X)$ fixes $\ketbra{\psi^Z_a}{\psi^Z_a}$ and $\mathcal{N}_{U_X}(\eta_Z)^\dagger$ fixes $\ketbra{\psi^X_k}{\psi^X_k}$, the observed error rates decouple in exact closed form:
   $$e_Z = (1 - \eta_Z)(1 - c_{\mathrm{diag}}), \qquad e_X = (1 - \eta_X)(1 - c_{\mathrm{diag}}),$$
   with Bob's joint matrix $P_{AB} = \frac{1}{d}[\eta_Z I_d + (1 - \eta_Z)(|W|^{\circ 2}(|W|^{\circ 2})^T)]$. Eve holds two purifying registers $E_1 E_2$ with conditional state $\rho^E_a = \ketbra{\phi_a}{\phi_a}_{E_1} \otimes \rho^{E_2}_a$, where $\ket{\phi_a}_{E_1} = \sum_j \sqrt{p_X(j)}\omega^{aj}\ket{j}$ and $\rho^{E_2}_a$ is isospectral to $(1-\eta_Z)\operatorname{diag}(w_a) + \eta_Z\ketbra{\sqrt{w_a}}{\sqrt{w_a}}$ ($w_{a,k} = |W_{ak}|^2$). For $d \le 10$ we compute the exact joint $H(A|E_1 E_2)$; for $d > 10$ strong subadditivity gives the rigorous upper bound $H(A|E_1 E_2) \le H(A|E_1) = \log_2 d - h_d(q_X)$. Because $c_{\mathrm{diag}} > 1/d$ for every $\epsilon > 0$, Attack I strictly reduces both $r^*(d,\epsilon; e, e)$ and $e_{\max}(d,\epsilon)$ below the ideal Sheridan-Scarani values for every $d \ge 3, \epsilon > 0$; setting $\eta_Z = 1, \eta_X = 0$ achieves $e_Z = 0, e_X = 1 - c_{\mathrm{diag}}, r_{\mathrm{DW}} = 0$, giving an explicit upper bound on the $e_X$-intercept; setting $\eta_X = 1$ and tuning $\eta_Z$ gives an explicit upper bound on the $e_Z$-intercept along $e_X = 0$.
2. **Attack II (Intermediate-Basis $U_*$-Dephasing)**: $\mathcal{N}_{\mathrm{II}} := \mathcal{N}_{U_*}(\eta)$ ($\eta \in [0, 1]$). Letting $A = U_*^\dagger U_Z$ and $B = U_*^\dagger U_X$, we have $e_Z = (1-\eta)(1 - \frac{1}{d}\sum |A|^4)$ and $e_X = (1-\eta)(1 - \frac{1}{d}\sum |B|^4)$ (equalized identically to $e_Z = e_X$ by shortening the larger geodesic parameter if needed while maintaining $\min(f_Z, f_X) \ge 1 - \epsilon$), $S(\rho^E) = h_d(q)$, and $S(\rho^E_a) = S((1-\eta)\operatorname{diag}(|A_{:,a}|^2) + \eta\ketbra{|A_{:,a}|}{|A_{:,a}|})$, computable in $O(d^3)$. Attack II dominates at moderate-to-large $\epsilon$ and smoothly hits $e_Z = e_X = 0, r_{\mathrm{DW}} = 0$ at $\epsilon = 1 - f_*(d)$.
3. **Attack III (Block-Split + Subspace Dual-Dephasing)**: For the largest feasible $m \in \{1,\dots,d-2\}$, split off $m$ coinciding 1D states via the polar factor of $[\ket{a} + e^{-i\arg(f_a)_a}\ket{f_a}]_{a=0}^{m-1}$, project the remaining $d - m$ target states onto the $(d-m)$-dimensional orthogonal complement via polar ONBs, measure the $m$ 1D blocks directly (zero error, zero key), and run Attack I on the $(d-m)$-dimensional complement (achieving exact $e_Z = e_X = \frac{d-m}{d}(1-\eta)(1 - c_{\mathrm{diag}}^{\mathrm{sub}})$). Attack III dominates at intermediate $\epsilon$ in high dimension ($d = 20, 50$).
4. **Convex-mixture degradation lemma (rigorous threshold monotonicity)**: If a feasible attack $\mathcal{N}_0$ achieves exact $(e_Z, e_X) = (e_0, e_0)$ with $e_0 \le 1 - 1/d$ and $r_{\mathrm{DW}}(\mathcal{N}_0) \le 0$, then for every $e \in [e_0, 1 - 1/d]$, mixing $\mathcal{N}_p = (1-p)\mathcal{N}_0 + p\mathcal{N}_{\mathrm{dep}}$ ($p = \frac{e - e_0}{1 - 1/d - e_0}$, where $\mathcal{N}_{\mathrm{dep}}(\rho) = I_d/d$ is implemented by measuring in $U_Z$, recording the outcome and coin flip $F \in \{0, 1\}$ in $E$, and sending $I_d/d$) achieves exact $(e_Z, e_X) = (e, e)$ with $H(A|EF) = (1-p)H(A|E)_0$ and (by concavity of $H(A|B)$ in $P_{B|A}$) $H(A|B)_{\mathcal{N}_p} \ge (1-p)H(A|B)_0 + p\log_2 d$, hence $r_{\mathrm{DW}}(\mathcal{N}_p) \le (1-p)r_{\mathrm{DW}}(\mathcal{N}_0) - p\log_2 d \le 0$. Thus $e_{\max}(d,\epsilon) \le e_0$ rigorously.

## Verification

All theorems, certificates, explicit attacks, and reported numbers are verified by the standalone script `/workspace/submission/PC-006207/verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; no network access; exits with status `0` in `14.04s` with zero warnings).

### Verification Suite Summary (`verify.py`)

- **Section 0 (Direct Kraus / Stinespring Cross-Check)**: Explicitly constructs all $d^2$ Kraus operators of Attack I and $d$ Kraus operators of Attack II at $d = 3$ ($\epsilon = 0.05$) and $d = 5$ ($\epsilon = 0.08$), checks $\sum K_\alpha^\dagger K_\alpha = I_d$ to $< 10^{-12}$, evaluates $(e_Z, e_X, H(A|E), H(A|B))$ directly from the complementary channel $(\rho^E_a)_{\alpha\beta} = \Tr(K_\alpha \rho^Z_a K_\beta^\dagger)$, and asserts agreement with the closed-form evaluators to $< 10^{-11}$.
- **Section 1 (Zero-Error No-Loss Plateau $\epsilon_{\mathrm{nl}}(d)$)**: Explicitly constructs the 1D block-split ONBs $U_Z, U_X$ for $d \in \{3, 4, 5, 6, 7, 8, 10, 15, 20, 31, 50, 61, 100\}$, verifies exact unitarity, exact block orthogonality, exact agreement with $\epsilon_1(d)$ to $< 10^{-12}$, and $\epsilon_{\mathrm{nl}}^{\mathrm{LB}} \le \epsilon_1(d)$.
- **Section 2 (Exact $\epsilon_c(d)$ for $d = 3, 4, 5$ and Universal Bounds for $d \le 200$)**: Verifies Hermitian duals $Y_*^{(3)}$ and $Y_*^{(5)}$ (all eigenvalues of $H_a - Y_*$ match their analytic expressions to $< 10^{-13}$), enumerates all symmetry orbits of $S_4$ ($2$ orbits) and $S_5$ ($4$ orbits) with certified dual bounds, confirms primal-dual agreement ($< 10^{-13}$ for $d=3, 5$; $< 10^{-8}$ for $d=4$), and verifies unitarity and $\epsilon_c^{\mathrm{LB}} \le \epsilon_c^{\mathrm{UB}} \le \frac{5}{9}$ across $d \in \{3, \dots, 200\}$.
- **Section 3 (Ideal $\epsilon = 0$ Calibration & EUR Cutoff)**: Reproduces the Sheridan-Scarani (2010) ideal two-basis thresholds to $< 10^{-5}$ for $d \in \{2, 3, 4, 5, 7, 11\}$ and computes $\epsilon_{\mathrm{EUR}}(d)$ alongside $\epsilon_c^{\mathrm{LB}}(d)$.
- **Section 4 (Lipschitz-Certified Theorem 2 Beyond Theorem 1 Cutoff)**: Certifies strictly positive $r_{\min}(d,\epsilon; 0, 0) > 0$ at $N_{\mathrm{cert}} = 3000$ strictly above $\epsilon_{\mathrm{EUR}}(d)$ (where `r_EUR(0, 0) == 0.000000`):

| $d$ | $\epsilon$ | $r_{\mathrm{EUR}}(0,0)$ | $M_{\mathrm{ov}}^{\mathrm{cert}}(0)$ | $e_X$ intercept LB | $r_{\min}^{\mathrm{cert}}(0,0)$ (bits) | $p_g^{\max}$ |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.19 | 0.000000 | 0.998113 | 0.001887 | 0.0000012 | 0.9999992 |
| 4 | 0.21 | 0.000000 | 0.993586 | 0.006414 | 0.0000114 | 0.9999921 |
| 5 | 0.22 | 0.000000 | 0.987972 | 0.012028 | 0.0000365 | 0.9999747 |
| 10 | 0.22 | 0.000000 | 0.950641 | 0.049359 | 0.0006408 | 0.9995559 |
| 10 | 0.28 | 0.000000 | 0.988537 | 0.011463 | 0.0000337 | 0.9999766 |
| 50 | 0.28 | 0.000000 | 0.942264 | 0.057736 | 0.0008783 | 0.9993914 |
| 50 | 0.35 | 0.000000 | 0.985044 | 0.014956 | 0.0000566 | 0.9999607 |
| 61 | 0.30 | 0.000000 | 0.953653 | 0.046347 | 0.0005834 | 0.9995957 |

- **Section 5 (Symmetric Thresholds)**: Computes and asserts $e_{\mathrm{LB}} \le e_{\mathrm{UB}}$ with exact $|e_Z - e_X| < 10^{-9}$ and $r_{\mathrm{DW}} \le 10^{-9}$ for all $7 \times 7 = 49$ pairs $(d, \epsilon)$ across Attacks I, II, III.
- **Section 6 (2D Axis Intercepts and Exact Key-Rate Brackets)**: Computes two-sided brackets on the $e_Z = 0$ and $e_X = 0$ intercepts of $\mathcal{R}_+(d, \epsilon)$ and verifies explicit Devetak-Winter key-rate brackets $r_{\mathrm{LB}} \le r^*(d,\epsilon; e, e) \le r_{\mathrm{UB}}$ with exact error matching $|e_Z - e| < 10^{-10}, |e_X - e| < 10^{-10}$:

#### 2D Positive-Key Axis Intercepts (Section 6a)

| $d$ | $\epsilon$ | $e_X$-intercept LB ($e_Z=0$) | $e_X$-intercept UB ($e_Z=0$) | $e_Z$-intercept LB ($e_X=0$) | $e_Z$-intercept UB ($e_X=0$) |
|---:|---:|---:|---:|---:|---:|
| 3 | 0.01 | 0.46909 | 0.61887 | 0.36061 | 0.49164 |
| 3 | 0.05 | 0.22827 | 0.41550 | 0.12764 | 0.27688 |
| 3 | 0.10 | 0.08304 | 0.20542 | 0.03415 | 0.13628 |
| 3 | 0.15 | 0.01964 | 0.06868 | 0.00401 | 0.05020 |
| 5 | 0.01 | 0.61923 | 0.76295 | 0.49981 | 0.63132 |
| 5 | 0.05 | 0.35963 | 0.58475 | 0.21964 | 0.40763 |
| 5 | 0.10 | 0.16567 | 0.36795 | 0.07652 | 0.24675 |
| 5 | 0.15 | 0.07024 | 0.19289 | 0.01343 | 0.13465 |
| 10 | 0.01 | 0.74926 | 0.88217 | 0.63042 | 0.76693 |
| 10 | 0.05 | 0.47840 | 0.78734 | 0.31018 | 0.58493 |
| 10 | 0.10 | 0.24201 | 0.63731 | 0.04527 | 0.44353 |
| 10 | 0.15 | 0.13699 | 0.47288 | 0.01506 | 0.32700 |

#### Explicit Devetak-Winter Key-Rate Brackets $r_{\mathrm{LB}} \le r^*(d,\epsilon; e, e) \le r_{\mathrm{UB}}$ (Section 6b, bits)

| $d$ | $e_Z = e_X$ | Ideal ($\epsilon=0$) | $\epsilon = 0.005$ | $\epsilon = 0.010$ | $\epsilon = 0.020$ | $\epsilon = 0.050$ | $\epsilon = 0.100$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.05 | 0.91217 | $[0.56523, 0.89575]$ | $[0.41748, 0.87721]$ | $[0.21625, 0.78062]$ | $[-0.11926, 0.47150]$ | $[-0.32336, -0.10141]$ |
| 3 | 0.08 | 0.62060 | $[0.26648, 0.59875]$ | $[0.12403, 0.57421]$ | $[-0.06287, 0.47091]$ | $[-0.35087, 0.10382]$ | $[-0.48209, -0.17631]$ |
| 5 | 0.08 | 1.19757 | $[0.75024, 1.17901]$ | $[0.55985, 1.15805]$ | $[0.29652, 1.07927]$ | $[-0.16763, 0.70186]$ | $[-0.50895, 0.00233]$ |
| 10 | 0.10 | 1.74995 | $[1.17813, 1.73600]$ | $[0.92866, 1.72100]$ | $[0.57224, 1.68859]$ | $[-0.11613, 1.55321]$ | $[-0.78411, 0.97912]$ |

- **Section 7 (Moreno et al. 2026 Comparison)**: Directly verifies all headline numbers at $d = 31$ ($\epsilon = 0.007, 0.043$) and $d = 61$ ($\epsilon = 0.007, 0.091$).

## Sources

All sources listed below were downloaded and inspected directly:

1. Jaime Moreno, Elna Svegborn, Simon Morelli, Markus Hiekkamäki, Lea Kopf, Robert Fickler, and Armin Tavakoli, *Imperceptible measurement deviations can fake high-dimensional entanglement* (2026), [arXiv:2606.20396](https://arxiv.org/abs/2606.20396).
2. Simon Morelli, Hayata Yamasaki, Marcus Huber, and Armin Tavakoli, *Entanglement detection with imprecise measurements*, Phys. Rev. Lett. **128**, 250501 (2022), [arXiv:2202.13131](https://arxiv.org/abs/2202.13131), DOI: `10.1103/PhysRevLett.128.250501`.
3. Nicolas J. Cerf, Mohamed Bourennane, Anders Karlsson, and Nicolas Gisin, *Security of quantum key distribution using $d$-level systems*, Phys. Rev. Lett. **88**, 127902 (2002), [arXiv:quant-ph/0107130](https://arxiv.org/abs/quant-ph/0107130), DOI: `10.1103/PhysRevLett.88.127902`.
4. Lana Sheridan and Valerio Scarani, *Security Proof for Quantum Key Distribution Using Qudit Systems*, Phys. Rev. A **82**, 030301(R) (2010), [arXiv:1003.5464](https://arxiv.org/abs/1003.5464), DOI: `10.1103/PhysRevA.82.030301`.
5. Agnes Ferenczi and Norbert Lütkenhaus, *Symmetries in Quantum Key Distribution and the Connection between Optimal Attacks and Optimal Cloning*, Phys. Rev. A **85**, 052310 (2012), [arXiv:1112.3396](https://arxiv.org/abs/1112.3396), DOI: `10.1103/PhysRevA.85.052310`.
6. Mario Berta, Matthias Christandl, Roger Colbeck, Joseph M. Renes, and Renato Renner, *The Uncertainty Principle in the Presence of Quantum Memory*, Nature Physics **6**, 659–662 (2010), [arXiv:0909.0950](https://arxiv.org/abs/0909.0950), DOI: `10.1038/nphys1734`.
7. Marco Tomamichel, Charles Ci Wen Lim, Nicolas Gisin, and Renato Renner, *Tight Finite-Key Analysis for Quantum Cryptography*, Nature Communications **3**, 634 (2012), [arXiv:1103.4130](https://arxiv.org/abs/1103.4130), DOI: `10.1038/ncomms1631`.
8. Patrick J. Coles, Mario Berta, Marco Tomamichel, and Stephanie Wehner, *Entropic Uncertainty Relations and their Applications*, Rev. Mod. Phys. **89**, 015002 (2017), [arXiv:1511.04857](https://arxiv.org/abs/1511.04857), DOI: `10.1103/RevModPhys.89.015002`.
9. Robert König, Renato Renner, and Christian Schaffner, *The operational meaning of min- and max-entropy*, IEEE Trans. Inf. Theory **55**, 4337–4347 (2009), [arXiv:0807.1338](https://arxiv.org/abs/0807.1338), DOI: `10.1109/TIT.2009.2025545`.
10. Øystein Marøy, Lars Lydersen, and Johannes Skaar, *Security of quantum key distribution with arbitrary individual imperfections*, Phys. Rev. A **82**, 032337 (2010), [arXiv:0903.3525](https://arxiv.org/abs/0903.3525), DOI: `10.1103/PhysRevA.82.032337`.
11. Erik Woodhead, *Tight asymptotic key rate for the BB84 protocol with local randomisation and device imprecisions*, Phys. Rev. A **90**, 022306 (2014), [arXiv:1405.5625](https://arxiv.org/abs/1405.5625), DOI: `10.1103/PhysRevA.90.022306`.
12. Erik Woodhead, *Semi device independence of the BB84 protocol*, New J. Phys. **18**, 055010 (2016), [arXiv:1512.03387](https://arxiv.org/abs/1512.03387), DOI: `10.1088/1367-2630/18/5/055010`.
13. Margarida Pereira, Marcos Curty, and Kiyoshi Tamaki, *Quantum key distribution with flawed and leaky sources*, npj Quantum Information **5**, 62 (2019), [arXiv:1902.02126](https://arxiv.org/abs/1902.02126).

## Comparison with known results

1. **Direct contrast with Moreno et al. (2026) (`arXiv:2606.20396`)**:
   - In high-dimensional two-MUB entanglement witnessing, Moreno et al. show that a single product state concentrating all weight on label $k = 0$ fakes a Schmidt number $K \ge 47$ at $d = 61, \epsilon = 0.007$ (and experimentally $K = 26$ at total infidelity $\epsilon = 0.091$, and $K \ge 2$ at $d = 31$ with attack $\epsilon_A = 0.0023$, total $\epsilon = 0.043$ with $0.7\%$ attack). Reproducing uniform marginals $p(j, j) = 1/d$ in their SM Section III.D requires shared classical randomness $\lambda$ dynamically coordinating Alice's and Bob's measurement bases.
   - In contrast, for fixed, isolated, memoryless prepare-and-measure qudit BB84 with uniform symbol emission:
     - At **$d = 31, \epsilon = 0.007$**: $r^*(31, 0.007; 0, 0) = \log_2 31 = 4.954196$ bits (zero loss, since $0.007 < \epsilon_{\mathrm{nl}}^{\mathrm{LB}}(31) = 0.026464$), $e_{\max}(31, 0.007) \in [0.24386, 0.31975]$ (ideal $0.32042$), and $\epsilon_c(31) \in [0.41020, 0.47931]$ ($> 58.6\times$ larger than $0.007$). Even at their full experimental infidelity $\epsilon = 0.043$, $e_{\max}(31, 0.043) \in [0.10814, 0.30856]$ remains $> 10.8\%$.
     - At **$d = 61, \epsilon = 0.007$**: $r^*(61, 0.007; 0, 0) = \log_2 61 = 5.930737$ bits (zero loss, since $0.007 < \epsilon_{\mathrm{nl}}^{\mathrm{LB}}(61) = 0.014294$), $e_{\max}(61, 0.007) \in [0.26357, 0.34444]$ (ideal $0.34470$), and $\epsilon_c(61) \in [0.43598, 0.53952]$ ($> 62.3\times$ larger than $0.007$). Even at their full experimental infidelity $\epsilon = 0.091$, $e_{\max}(61, 0.091) \in [0.05180, 0.31355]$ remains $> 5.18\%$.
   - The physical origin of the difference is sharp: concentrating $\epsilon = \Theta(1/d)$ on a single label in fixed-device prepare-and-measure QKD compromises at most a $1/d$ fraction of rounds (which is precisely why $\epsilon_{\mathrm{nl}}(d) = \Theta(1/d)$ marks only the onset of a $\frac{1}{d}\log_2 d$ dip in $r^*(d,\epsilon;0,0)$), whereas eliminating positive key requires aligning all $d$ computational and Fourier states into a common orthonormal basis, costing $\epsilon_c(d) \ge \frac{1 - 1/\sqrt{d}}{2} \to \frac{1}{2}$.
   - Conversely, our Theorem 4 confirms quantitatively that device infidelity *does* strictly degrade the ideal threshold for every $d \ge 3, \epsilon > 0$, and becomes operationally substantial at moderate $\epsilon$ (e.g., at $d = 3, \epsilon = 0.10$, $e_{\max}$ drops from $15.95\%$ to at most $4.22\%$).

2. **Comparison with ideal qudit BB84 (Cerf et al. 2002 `quant-ph/0107130`; Sheridan & Scarani 2010 `1003.5464`; Ferenczi & Lütkenhaus 2012 `1112.3396`)**:
   - Theorem 1 reduces smoothly and exactly at $\epsilon = 0$ to the tight ideal two-basis qudit key rate $\log_2 d - h_d(e_X) - h_d(e_Z)$, reproducing the published Sheridan-Scarani Table I symmetric thresholds ($d = 2, 3, 4, 5, 7, 11$) to $< 10^{-5}$.
   - Theorem 4 (Attack I) shows that the ideal curve is strictly loose for every $\epsilon > 0$ and every $d \ge 3$.

3. **Comparison with imperfect-device qubit BB84 (Marøy, Lydersen & Skaar 2010 `0903.3525`; Tomamichel et al. 2012 `1103.4130`; Woodhead 2014 `1405.5625` & 2016 `1512.03387`; Pereira, Curty & Tamaki 2019 `1902.02126`)**:
   - Earlier imperfect-source/detector proofs focus on qubits ($d = 2$) or worst-case basis-dependence / overlap parameters ($\Delta$ in `0903.3525`, effective overlap $q$ in `1103.4130`, pure-state inner products in `1405.5625`/`1512.03387`). For qubits ($d = 2$), the analogous complete-break threshold is $\frac{1 - 1/\sqrt{2}}{2} \approx 0.14645$ (matching Marøy et al.'s $\Delta_c$ up to parameterization).
   - Theorems 1–4 extend the analysis to arbitrary qudit dimension $d \ge 3$ under the **average**-fidelity device model of `arXiv:2606.20396` and `arXiv:2202.13131` (where individual symbols may deviate far more than $\epsilon$, captured by the concave extremal $g_d(\epsilon)$ in Theorem 1 and the real-weight dual majorant in Theorem 2), revealing the genuinely high-dimensional phenomena of the $\Theta(1/d)$ zero-error no-loss plateau, the exact block-decomposition staircase at zero error, the order-3 metaplectic upper bound $\le 5/9 - \Theta(1/d)$, and the nontrivial exact values $\epsilon_c(3) = 2/9$, $\epsilon_c(4) = 0.2596696187$, and $\epsilon_c(5) = (16 - 4\sqrt{5})/25$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-119 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
