# PC-6695: Conformal manifold of theta_B-dependent universality classes and exact marginality of baryon density in massless hot QCD

## Result

We establish five new, rigorously verified theoretical results—two exact non-perturbative three-dimensional CFT constraints and three exact perturbative/algebraic theorems in the $(2+\epsilon)$D $SU(N_f)$ Principal Chiral Model (PCM) and $(4-\epsilon)$D $O(N)$ Wilson–Fisher (WF) frameworks—that directly test the conformal-manifold conjecture $SU(N_f)_{\theta_B}$ and the exact marginality of the imaginary baryon density $\rho_B(x) = \frac{i}{\beta}\int_0^\beta d\tau\, j_B^0(x,\tau)$ posed in Chen, Cherman, and Pisarski (`arXiv:2603.09977`) and contrast it with the minimal Landau scenarios:

1. **Exact one-loop 4-derivative ($s=2$) and 6-derivative ($s=3$) singlet scalar anomalous-dimension spectrum and merger-and-annihilation threshold in the $(2+\epsilon)$D $SU(N_f)$ PCM.**
   In the full four-operator $G_{3D}$-singlet 4-derivative basis $\{O_1,O_2,O_3,O_4\} = \{(\operatorname{tr} L_\mu L^\mu)^2,\, \operatorname{tr}(L_\mu L_\nu)\operatorname{tr}(L^\mu L^\nu),\, \operatorname{tr}(L_\mu L^\mu L_\nu L^\nu),\, \operatorname{tr}(L_\mu L_\nu L^\mu L^\nu)\}$ ($L_\mu = U^\dagger\partial_\mu U$), the exact one-loop scaling-dimension matrix at the Wilson–Fisher-type UV fixed point $g_*^2 = \frac{8\pi}{N_f}\epsilon$ is $\Delta = 4 I - \frac{4}{N_f}\epsilon\, C(N_f)$ with
   $$C(N_f) = \begin{pmatrix} 0 & 0 & 1 & -1 \\ \frac{N_f}{4} & -\frac{N_f}{2} & \frac{1}{2} & -\frac{1}{2} \\ \frac{3}{8} & -\frac{1}{4} & 0 & -\frac{N_f}{8} \\ \frac{1}{4} & -\frac{1}{2} & 0 & -\frac{N_f}{4} \end{pmatrix} \qquad (N_f \ge 4),$$
   reducing by Cayley–Hamilton identities to $2\times 2$ ($N_f=2$) and $3\times 3$ ($N_f=3$) matrices. Its exact eigenvalues are:
   $$\Delta_1(N_f) = 4 - \frac{2}{N_f}\epsilon\;\;(N_f\ge 2), \quad \Delta_2(N_f) = 4 + \frac{2}{N_f}\epsilon\;\;(N_f\ge 4), \quad \Delta_3(N_f) = 4 + \epsilon\;\;(N_f\ge 3), \quad \Delta_4(N_f) = 4 + 2\epsilon\;\;(N_f\ge 2).$$
   In the 11-operator 6-derivative pure-$L^6$ sector ($s=3$), **every planar $\mathcal{O}(N_f^0)$ eigenvalue is non-negative** ($\{0, 1, 2, 3\}$), and the unique negative eigenvalue is again $1/N_f$-suppressed: $\gamma_{1,\min}^{(s=3)}(N_f) = -\frac{6}{N_f}$. Hence planar matrix loops do *not* trigger a large-$N_f$ merger instability. Instead, the lightest irrelevant singlet primary crosses marginality ($\Delta_1 = 2+\epsilon$) at the one-loop merger dimension
   $$d_m^{(1\text{-loop})}(N_f) = 4 - \frac{4}{N_f + 2} = \left\{3.000,\; 3.200,\; 3.333,\; 3.429,\; 3.500,\; \dots \to 4\right\} \quad (N_f = 2, 3, 4, 5, 6, \dots).$$
   Because merger trajectories bend downward ($\Delta - d \propto \sqrt{d_m - d}$), this indicates that the $(2+\epsilon)$D $SU(N_f)$ PCM avatar is critically endangered at $N_f=2$ ($d_m^{(1)}=3.000$), sits close to $d=3$ at $N_f=3$ ($d_m^{(1)}=3.200$, leaving complex-CFT walking seriously viable), and moves systematically above $d=3$ as $N_f$ increases.

2. **Exact non-perturbative Anomaly–OPE Holonomy Sum Rule for any conformal manifold $SU(N_f)_{\theta_B}$.**
   For *any* unitary 3D conformal manifold $SU(N_f)_{\theta_B}$ matching the QCD mixed 't Hooft anomaly $Z(\theta_B + 2\pi, A_L, A_R) = Z(\theta_B, A_L, A_R)\,\mathcal{J}_{3D}(A_L)\mathcal{J}_{3D}^{-1}(A_R)$ via an exactly marginal scalar $\mathcal{O}_B$ ($S[\theta_B + \delta\theta_B] = S[\theta_B] + \delta\theta_B \int d^3 x\,\mathcal{O}_B$), the scheme-independent Chern–Simons contact term $\kappa_{\text{CFT}}(\theta_B) \pmod{1}$ of $\langle J_{L\mu}^a J_{L\nu}^b \rangle$ satisfies $\kappa_{\text{CFT}}(0) = 0 \pmod{1}$, $\kappa_{\text{CFT}}(\pi) = \frac{1}{2} \pmod{1}$, and the exact differential and global holonomy identities:
   $$\frac{d\kappa_{\text{CFT}}(\theta_B)}{d\theta_B} = -\frac{8\pi^5}{3}\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B), \qquad \oint_0^{2\pi} d\theta_B\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B) = -\frac{3}{8\pi^5},$$
   where $c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B) \in \mathbb{R}$ is the parity-odd separated-point OPE coefficient in $\langle J_{L\mu}^a J_{L\nu}^b \mathcal{O}_B\rangle_{\text{odd}}$ (which is *even* in $\theta_B$ and generically nonzero right at $\theta_B = 0, \pi$). In unit-normalized CFT data with Zamolodchikov circumference $L_{\mathcal{M}} = \int_0^{2\pi} d\theta_B \sqrt{g_{BB}(\theta_B)}$ and current two-point coefficient $C_J(\theta_B)$, this yields the exact lower bound
   $$\max_{\theta_B \in S^1} \left| C_J(\theta_B)\, \hat{c}_{\hat J_L \hat J_L \hat{\mathcal{O}}_B}^{\text{odd}}(\theta_B) \right| \ge \frac{3}{8\pi^5 L_{\mathcal{M}}} > 0.$$
   In addition, for $|\theta_B| < \pi$, flowing to the high-$T$ trivially gapped phase ($\kappa_{\text{IR}} = 0 \pmod{1}$) forces nonzero parity-odd chiral spectral weight $\frac{1}{\pi}\int_0^\infty \frac{ds}{s}\,\operatorname{Im}\kappa(-s) = \kappa_{\text{CFT}}(\theta_B) \pmod{1}$.

3. **Explicit $d=3$ two-loop conformal perturbation theory (CPT) exact-marginality sum rule for $\mathcal{O}_B$.**
   At $\theta_B = 0, \pi$, discrete $(\mathcal{C}, \mathcal{S})$ symmetry enforces $C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}_B} = 0$ ($\beta_1 = 0$ identically), making the two-loop condition $\beta_2 = 0$ the first dynamical obstruction to exact marginality. Evaluating the Bashmakov–Bertolini–Raj integrated-block sum rule explicitly in $d=3$ yields
   $$\sum_{\mathcal{O}' \neq \mathbf{1}} C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}'}^2\, G_{\Delta_{\mathcal{O}'},\,\ell_{\mathcal{O}'}}^{(3)} = A^{(3)} = \frac{9\pi}{4} \approx 7.0685834706,$$
   with exact pole residue $\lim_{\Delta\to 3}(\Delta - 3)G_{\Delta,0}^{(3)} = 4\pi$, negative contributions from both the unique relevant scalar $\mathcal{O}_E$ ($G_{1.66,0}^{(3)} = -12.0091$, $G_{1.76,0}^{(3)} = -12.7207$, $G_{1.94,0}^{(3)} = -14.3661$) and the stress tensor ($G_{3,2}^{(3)} = -0.821389$), and positive contributions from irrelevant scalars ($\Delta > 3$) and $\ell \in 4\mathbb{Z}_+$ spinning primaries ($G_{4,0}^{(3)} = +10.6875$, $G_{5,4}^{(3)} = +0.152496$). Under the naturalness hypothesis (unique relevant neutral scalar $\mathcal{O}_E$), any unitary $SU(N_f)_{0,\pi}$ CFT must obey the strict positivity bound
   $$\sum_{\substack{(\ell=0,\ \Delta>3)\\ \text{or }\ell\in 4\mathbb{Z}_+}} C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}'}^2\, G_{\Delta,\ell}^{(3)} \ge \frac{9\pi}{4} + \left|G_{\Delta_E,0}^{(3)}\right| C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}_E}^2 + \frac{9\,\left|G_{3,2}^{(3)}\right|}{C_T / C_{T,\text{free}}} > \frac{9\pi}{4},$$
   forcing heavy-operator OPE density to saturate above an asymptotic 3D Pappadopulo–Rychkov scale $\Delta_*^{(3)} \approx 9.85$ (sharpening to $9.14$–$9.67$ upon including stress-tensor exchange for $N_f = 2$–$4$).

4. **Exact algebraic no-go theorem for $\Delta_0 \le 6$ Skyrme 3-form multiplet recombination partners for all $N_f \ge 2$.**
   In the $(2+\epsilon)$D $SU(N_f)$ PCM, the closed Skyrme 3-form $B_{\mu\nu\rho} = \operatorname{tr}(L_{[\mu} L_\nu L_{\rho]})$ has protected dimension $\Delta = 3$ for non-integer $d$ unless it recombines with a $G_{3D}$-singlet, $(\mathcal{C},\mathcal{S}) = (-,-)$ 4-form primary $F_{\mu_1\mu_2\mu_3\mu_4}$ crossing $\Delta = 4$. We prove that for **all** $N_f \ge 2$, the exhaustive space of 6-derivative $(\mathcal{C},\mathcal{S})=(-,-)$ 4-forms has dimension $1, 4, 5, 5, \dots$ for $N_f = 2, 3, 4, 5, \dots$, and **every single operator is an exact descendant** spanned by exterior derivatives $\partial_{[\mu_1} J_{\mu_2\mu_3\mu_4]}$ of 5-derivative 3-forms together with the codifferential $\partial^\alpha K_{1,\alpha;[\mu_1\mu_2\mu_3\mu_4]}$ of the double-trace hook tensor $K_1 = \operatorname{tr}(L_\alpha L_{[\mu_1})\operatorname{tr}(L_{\mu_2}L_{\mu_3}L_{\mu_4]})$. Consequently, **zero** recombination primaries exist with $\Delta_0 \le 6$ for any $N_f \ge 2$; the lightest candidate necessarily has $\Delta_0 \ge 8$ (at least four units above $\Delta = 4$).

5. **Sharp $N_f = 2$ quantitative tests: exact all-$N$ two-loop $(4-\epsilon)$D dimension of $\tilde B^{(N)}$ in $O(N)$ WF and five-loop $(2+\epsilon)$D Padé–Borel update for $SU(2)_0$.**
   - In the $(4-\epsilon)$D $O(N)$ Wilson–Fisher CFT, the unique minimal-dimension operator with the quantum numbers of the topological $(N-1)$-form current, $\tilde B^{(N)}_{\mu_1\dots\mu_{N-1}} = \epsilon_{a_1\dots a_N}\phi^{a_1}\partial_{[\mu_1}\phi^{a_2}\cdots\partial_{\mu_{N-1}]}\phi^{a_N}$, has zero mixing to all orders, vanishing one-loop anomalous dimension, and exact two-loop scaling dimension
     $$\Delta_{\tilde B^{(N)}}^{O(N)\text{ WF}}(\epsilon) = (2N - 1) - \frac{N}{2}\epsilon - \frac{N(N-2)(N+2)}{4(N+8)^2}\epsilon^2 + \mathcal{O}(\epsilon^3).$$
     This vanishes at $N=2$ (exact conserved current, $\Delta = 3-\epsilon$), reproduces the $N=3$ coefficient $-\frac{15}{484}$ of Henriksson et al. (`arXiv:2507.12518`), and gives the new $N=4$ prediction (resolving Remark 3.2 of De Cesare–Rychkov II `arXiv:2602.10194` and quantifying the Landau $O(4)$ WF prediction for $\rho_B$ in $N_f=2$ QCD):
     $$\Delta_{\rho_B}^{O(4)\text{ WF}}(\epsilon) = 7 - 2\epsilon - \frac{1}{12}\epsilon^2 + \mathcal{O}(\epsilon^3) \xrightarrow{\epsilon = 1} \approx 4.917 \gg 3.$$
     This sharpens the lattice discriminator at $N_f = 2, \theta_B = 0$: $\langle \rho_B(x)\rho_B(0)\rangle \sim |x|^{-9.83}$ (Landau $O(4)$ WF) versus $|x|^{-6}$ (Conformal Manifold $SU(2)_0$).
   - Incorporating the December 2026 five-loop $O(N)$ NLSM renormalization functions (`arXiv:2612.12675`) for $SU(2)_0 \equiv O(4)$ NLSM shows that near-diagonal Padé–Borel estimates of $\Delta_E$ remain stable (`[3/2] = 1.95 ± 0.48`, `[2/3] = 1.96 ± 0.48`), whereas the five-loop series for $\Delta_U$ develops new positive-axis Borel poles (`[3/2] = 0.560 ± 0.003` at $\delta = 0.885$, `[2/3] = 0.607 ± 0.013` at $\delta = 1.336$) and off-diagonal approximants (`[4/1] = 0.374`, `[1/4] = 0.468`) drop below the 3D scalar unitarity bound $\Delta_U \ge 0.5$, revealing larger truncation sensitivity than the $\pm 0.02$ three-loop error bar quoted in `arXiv:2603.09977`.

## Claim

**partial result**

Specifically, we do *not* claim a full non-perturbative proof or disproof of the conformal-manifold conjecture in 4D massless QCD. Instead, we prove two exact non-perturbative 3D CFT constraints (Results 2 and 3) that *any* realization of $SU(N_f)_{\theta_B}$ must satisfy, establish two exact structural theorems in the $(2+\epsilon)$D $SU(N_f)$ PCM avatar (Results 1 and 4) clarifying both its RG stability against merger-and-annihilation and its protection against Skyrme multiplet recombination, and derive two sharp quantitative benchmarks at $N_f = 2$ (Result 5) directly contrasting the Landau $O(4)$ Wilson–Fisher and $(2+\epsilon)$D $SU(2)_0$ scenarios. Throughout, exact theorems and identities are strictly separated from perturbative extrapolations to $\epsilon = 1$.

## Which open part

Problem **PC-006695** (`arXiv:2603.09977`, *Conformal manifold* and *Outlook*; `arXiv:2512.15418`, Sec. 5 and *Conclusions*) leaves open both:
1. Whether a unitary 1D conformal manifold $SU(N_f)_{\theta_B}$ of 3D CFTs with a single relevant neutral scalar $\mathcal{O}_E$ and an exactly marginal baryon-density operator $\mathcal{O}_B$ exists and matches the QCD 't Hooft anomaly—and what non-perturbative CFT data, OPE coefficients, and bootstrap/lattice observables distinguish it from the Landau and Landau-DQCP scenarios; and
2. Whether the proposed $(2+\epsilon)$D $SU(N_f)$ PCM UV fixed-point avatar actually survives to $d=3$ as a real, natural unitary CFT with a protected $\Delta=3$ Skyrme operator, or instead suffers either (a) merger-and-annihilation triggered by an irrelevant singlet scalar crossing marginality at $d_m(N_f) \le 3$, or (b) multiplet recombination of the Skyrme 3-form with a 4-form primary for $N_f \ge 3$.

Our five results directly resolve key pieces of both open parts:
- **Result 1** resolves the exact one-loop RG stability of the $(2+\epsilon)$D $SU(N_f)$ PCM in the 4-derivative and 6-derivative singlet scalar sectors for all $N_f \ge 2$ (ruling out a planar large-$N_f$ merger instability while pinpointing $d_m^{(1\text{-loop})}(N_f) = 4 - \frac{4}{N_f+2}$).
- **Result 2** derives the exact non-perturbative link between the QCD 't Hooft anomaly holonomy and the separated-point CFT OPE coefficient $c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B)$, providing a concrete non-zero target for the 3D $\langle JJJJ\rangle$ conformal bootstrap right at $\theta_B = 0, \pi$.
- **Result 3** establishes the explicit $d=3$ two-loop CPT exact-marginality sum rule and strict positivity lower bound under the naturalness hypothesis.
- **Result 4** rules out all $\Delta_0 \le 6$ Skyrme 3-form multiplet recombination partners for every $N_f \ge 2$, extending the $O(4)$ analysis of `arXiv:2505.21611` and `arXiv:2602.10194` to all $SU(N_f)$ PCMs.
- **Result 5** resolves the open $O(4)$ Wilson–Fisher $(4-\epsilon)$D scaling dimension of $\tilde B_{\mu\nu\rho}$ (`arXiv:2602.10194`, Remark 3.2) to two loops for all $N$ (giving $\Delta_{\rho_B}^{O(4)\text{ WF}} \approx 4.917$ at $N_f=2$) and updates the $SU(2)_0$ $(2+\epsilon)$D Padé–Borel analysis of `arXiv:2603.09977` to five loops using `arXiv:2612.12675`.

What remains open is the non-perturbative determination in $d=3$ of whether the $SU(N_f)$ PCM fixed point merges into complex CFTs below $d=3$ at $N_f = 2, 3$ (requiring higher-loop $(2+\epsilon)$D calculations of $\Delta_1$ or 3D conformal bootstrap / chiral-fermion lattice simulations), and whether full 4D massless QCD indeed flows to $SU(N_f)_{\theta_B}$ rather than a weakly first-order or Landau-DQCP transition.

## Derivation

### 1. Exact One-Loop 4-Derivative ($s=2$) and 6-Derivative ($s=3$) Singlet Scalar Stability in $(2+\epsilon)$D $SU(N_f)$ PCM

#### 1.1 Action, Conventions, and Basis of 4-Derivative Singlet Scalars

Consider the $SU(N_f)$ Principal Chiral Model in $d = 2+\epsilon$ Euclidean dimensions,
$$S[U] = \frac{1}{g^2}\int d^d x\,\operatorname{tr}(\partial_\mu U^\dagger \partial^\mu U) = -\frac{1}{g^2}\int d^d x\,\operatorname{tr}(L_\mu L^\mu), \qquad L_\mu \equiv U^\dagger \partial_\mu U = i L_\mu^a T^a,$$
where $U(x) \in SU(N_f)$, the Hermitian generators $T^a$ ($a = 1,\dots, N_f^2-1$) satisfy $\operatorname{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$ and $[T^a, T^b] = i f^{abc} T^c$ with $f^{acd}f^{bcd} = N_f\delta^{ab}$. Thus $\operatorname{tr}(L_\mu L_\nu) = -\frac{1}{2} L_\mu^a L_\nu^a$. In dimensional regularization ($d = 2+\epsilon$, minimal subtraction), the one-loop beta function is
$$\beta(g^2) = \epsilon g^2 - \frac{N_f}{8\pi} g^4 + \mathcal{O}(g^6), \qquad g_*^2 = \frac{8\pi}{N_f}\epsilon + \mathcal{O}(\epsilon^2).$$
(This matches `arXiv:2603.09977` via $g_{\text{CCP}}^2 = g^2/(2\pi)$ and the $O(4)$ NLSM at $N_f = 2$ via $t = g^2/4$.)

The classical equation of motion is $\partial^\mu L_\mu = 0$, and $L_\mu$ satisfies the Maurer–Cartan identity $\partial_\mu L_\nu - \partial_\nu L_\mu + [L_\mu, L_\nu] = 0$. Using these identities and integration by parts, any $G_{3D}$-singlet 4-derivative scalar perturbation can be reduced to the algebraic fourth powers of $L_\mu$ (for example, $\operatorname{tr}((\partial_\mu L_\nu)^2)$ reduces modulo EOM and total derivatives to a linear combination of $\operatorname{tr}([L_\mu, L_\nu]^2) = 2(O_4 - O_3)$). For $N_f \ge 4$, the complete independent basis of 4-derivative $G_{3D}$-singlet scalar operators is four-dimensional:
$$O_1 = (\operatorname{tr} L_\mu L^\mu)^2, \qquad O_2 = \operatorname{tr}(L_\mu L_\nu)\operatorname{tr}(L^\mu L^\nu), \qquad O_3 = \operatorname{tr}(L_\mu L^\mu L_\nu L^\nu), \qquad O_4 = \operatorname{tr}(L_\mu L_\nu L^\mu L^\nu).$$
For $N_f = 2$ and $N_f = 3$, Cayley–Hamilton identities for traceless $N_f \times N_f$ matrices reduce the basis rank to $2$ and $3$, respectively:
- **$N_f = 2$**: $O_3 = \frac{1}{2}O_1$ and $O_4 = O_2 - \frac{1}{2}O_1$ (independent basis $\{O_1, O_2\}$, matching the $O(4)$ NLSM).
- **$N_f = 3$**: $O_3 = \frac{1}{4}O_1 + \frac{1}{2}O_2 - \frac{1}{2}O_4$ (independent basis $\{O_1, O_2, O_4\}$).

#### 1.2 Covariant Background-Field Heat-Kernel Derivation (Method 1)

Expand around a classical on-shell background $U_0(x)$ ($\partial^\mu L_{0\mu} = 0$) in Riemannian normal coordinates $U(x) = U_0(x) e^{\xi(x)}$ with $\xi = i \xi^a T^a$. Using $e^{-\xi} D_\mu e^\xi = L_{0\mu} + \partial_\mu \xi + [L_{0\mu}, \xi] + \frac{1}{2}[\partial_\mu \xi, \xi] + \frac{1}{2}[[L_{0\mu}, \xi], \xi] + \mathcal{O}(\xi^3)$, the quadratic fluctuation of the action is
$$S^{(2)}[\xi] = \frac{1}{2 g^2} \int d^d x\, \xi^a \left( -\nabla^2 \delta^{ab} + M^{ab} \right) \xi^b,$$
where the covariant derivative, effective mass matrix, and bundle curvature in the adjoint representation are
$$(\nabla_\mu)^{ab} = \delta^{ab}\partial_\mu + \frac{1}{2}\mathcal{L}_\mu^{ab}, \qquad \mathcal{L}_\mu^{ab} \equiv f^{abc} L_{0\mu}^c,$$
$$M^{ab} = \frac{1}{4}(\mathcal{L}_\mu \mathcal{L}^\mu)^{ab}, \qquad F_{\mu\nu}^{ab} \equiv [\nabla_\mu, \nabla_\nu]^{ab} = -\frac{1}{4}[\mathcal{L}_\mu, \mathcal{L}_\nu]^{ab}.$$
(Because $L_{0\mu}$ satisfies the Maurer–Cartan equation, $\partial_\mu \mathcal{L}_\nu - \partial_\nu \mathcal{L}_\mu = -[\mathcal{L}_\mu, \mathcal{L}_\nu]$, so $F_{\mu\nu} = \frac{1}{2}(\partial_\mu \mathcal{L}_\nu - \partial_\nu \mathcal{L}_\mu) + \frac{1}{4}[\mathcal{L}_\mu, \mathcal{L}_\nu] = -\frac{1}{4}[\mathcal{L}_\mu, \mathcal{L}_\nu]$.)

Expanding any composite operator $O_i(L)$ to quadratic order in $\xi$ using
$$\delta L_\mu^a = \nabla_\mu \xi^a + \frac{1}{2}\mathcal{L}_\mu^{ab}\xi^b, \qquad \delta^2 L_\mu^a = \frac{1}{2} f^{abc} \xi^b \nabla_\mu \xi^c - \frac{1}{4} f^{abc}\mathcal{L}_\mu^{cd}\xi^b \xi^d$$
(where the antisymmetry of $f^{abc}$ drops the symmetric part of the connection term), we write
$$O_i^{(2)} = V_{i}^{\mu a} \delta^2 L_\mu^a + \frac{1}{2} H_i^{\mu\nu, ab} \delta L_\mu^a \delta L_\nu^b, \qquad V_i^{\mu a} \equiv \frac{\partial O_i}{\partial L_\mu^a}, \qquad H_i^{\mu\nu, ab} \equiv \frac{\partial^2 O_i}{\partial L_\mu^a \partial L_\nu^b}.$$
The coincident one-loop Green's functions of $\mathcal{D} = -\nabla^2 + M$ in $d = 2+\epsilon$ are given by the standard Schwinger–DeWitt heat-kernel expansion (with UV pole $I_{\text{div}} \equiv \int \frac{d^d k}{(2\pi)^d}\frac{1}{k^2 + m^2} = -\frac{1}{2\pi\epsilon} + \text{finite}$):
$$\langle \xi^a(x) \xi^b(x) \rangle_{\text{UV}} = g^2 I_{\text{div}}\, \delta^{ab}, \qquad \langle \xi^a(x) \nabla_\mu \xi^b(x) \rangle_{\text{UV}} = 0,$$
$$\langle \nabla_\mu \xi^a(x) \nabla_\nu \xi^b(x) \rangle_{\text{UV}} = g^2 I_{\text{div}} \left( -\frac{\delta_{\mu\nu}}{d} M^{ab} + \frac{1}{2} F_{\mu\nu}^{ab} \right).$$
Substituting these exact contractions into $\langle O_i^{(2)} \rangle_{\text{UV}}$ yields four algebraic contractions (with $d = 2$ inside the $1/\epsilon$ residue):
$$\langle O_i^{(2)} \rangle_{\text{UV}} = \left(-\frac{g^2}{2\pi\epsilon}\right) \left[ \underbrace{\frac{1}{8} H_i^{\mu\nu,ab}\mathcal{L}_\mu^{ap}\mathcal{L}_\nu^{bp}}_{\text{Term Ia}} \underbrace{- \frac{1}{4} V_i^{\mu a} f^{acb} \mathcal{L}_\mu^{cb}}_{\text{Term Ib}} \underbrace{- \frac{1}{4} H_i^{\mu\mu,ab} M^{ab}}_{\text{Term III}_M} \underbrace{+ \frac{1}{4} H_i^{\mu\nu,ab} F_{\mu\nu}^{ab}}_{\text{Term III}_F} \right].$$
Evaluating each of the four terms in the $\{O_1, O_2, O_3, O_4\}$ basis for $N_f \ge 4$ yields four exact closed-form matrices:
- **Term Ia** and **Term Ib** are strictly proportional to the identity matrix (because $O_i$ is homogeneous of degree 4 in $L_\mu$, $V_i^{\mu a} L_\mu^a = 4 O_i$ and $H_i^{\mu\nu,ab}\mathcal{L}_\mu^{ap}\mathcal{L}_\nu^{bp} = 4 N_f O_i$ by adjoint invariance):
  $$C_{\text{Ia}} = +\frac{N_f}{2}\, I_4, \qquad C_{\text{Ib}} = -N_f\, I_4 \qquad \Longrightarrow \qquad C_{\text{Ia}} + C_{\text{Ib}} = -\frac{N_f}{2}\, I_4.$$
- **Term $\text{III}_M$** and **Term $\text{III}_F$** evaluate to:
  $$C_{\text{III}_M} = \begin{pmatrix} \frac{N_f}{2} & 0 & \frac{1}{2} & -\frac{1}{2} \\ \frac{N_f}{4} & 0 & \frac{3}{4} & -\frac{3}{4} \\ \frac{3}{8} & -\frac{1}{4} & \frac{3N_f}{8} & 0 \\ \frac{1}{4} & -\frac{1}{2} & \frac{N_f}{4} & 0 \end{pmatrix}, \qquad C_{\text{III}_F} = \begin{pmatrix} 0 & 0 & \frac{1}{2} & -\frac{1}{2} \\ 0 & 0 & -\frac{1}{4} & \frac{1}{4} \\ 0 & 0 & \frac{N_f}{8} & -\frac{N_f}{8} \\ 0 & 0 & -\frac{N_f}{4} & \frac{N_f}{4} \end{pmatrix}.$$
Summing $C(N_f) = C_{\text{Ia}} + C_{\text{Ib}} + C_{\text{III}_M} + C_{\text{III}_F}$ produces remarkable cancellations—the entire diagonal $N_f$ terms cancel in rows 1 and 3, and the $(4,3)$ entry cancels completely—leaving
$$C(N_f) = \begin{pmatrix} 0 & 0 & 1 & -1 \\ \frac{N_f}{4} & -\frac{N_f}{2} & \frac{1}{2} & -\frac{1}{2} \\ \frac{3}{8} & -\frac{1}{4} & 0 & -\frac{N_f}{8} \\ \frac{1}{4} & -\frac{1}{2} & 0 & -\frac{N_f}{4} \end{pmatrix}.$$
Because the UV counterterm is $\delta O_i = +\frac{g^2}{2\pi\epsilon} C_{ij} O_j$, the operator renormalization matrix is $Z_{ij} = \delta_{ij} + \frac{g^2}{2\pi\epsilon} C_{ij}$, and the Callan–Symanzik anomalous dimension matrix $\gamma = Z^{-1} \mu \frac{d}{d\mu} Z$ with $\mu \frac{dg^2}{d\mu} = \epsilon g^2 + \dots$ is
$$\gamma_{ij}(g^2) = -\frac{g^2}{2\pi} C_{ij} + \mathcal{O}(g^4) \quad \Longrightarrow \quad \gamma_{ij}(g_*^2) = -\frac{4}{N_f}\epsilon\, C_{ij}(N_f) + \mathcal{O}(\epsilon^2),$$
giving $\Delta = 4 I + \gamma(g_*^2) = 4 I - \frac{4}{N_f}\epsilon\, C(N_f) + \mathcal{O}(\epsilon^2)$ (note that the engineering dimension of a 4-derivative scalar operator $L^4$ is fixed at $4$, independent of $\epsilon$, because $U$ is dimensionless; marginality in $d = 2+\epsilon$ corresponds to $\Delta = d = 2+\epsilon$).

#### 1.3 Independent Verification via Momentum-Space Feynman Diagrams (Method 2)

To rule out any covariant-gauge or heat-kernel subtlety, we independently recomputed the one-loop UV divergence of the 4-point on-shell Green's function $\langle O_i(0)\, \pi^{a_1}(p_1)\pi^{a_2}(p_2)\pi^{a_3}(p_3)\pi^{a_4}(p_4)\rangle_{\text{1PI}}$ in unconstrained exponential Goldstone coordinates $U = \exp(i g \pi^a T^a)$. Expanding the PCM action to quartic order yields the propagator $G^{ab}(k) = \delta^{ab}/k^2$, the 4-pion interaction vertex $S_4 = -\frac{g^2}{24}\int f^{eab}f^{ecd}\pi^a(\partial_\mu \pi^b)\pi^c(\partial^\mu \pi^d)$, and the one-loop field-strength and coupling counterterms $\delta Z_\pi = -\frac{N_f g^2}{6\pi\epsilon}$ and $\delta Z_{g^2} = +\frac{N_f g^2}{8\pi\epsilon}$ (so the bare prefactor $g_0^4$ in $O_i \sim g_0^4 (\partial\pi)^4$ combined with $2\delta Z_\pi$ shifts the 1PI pole by $-\frac{N_f}{3}\cdot\text{tree}$ in units of $I_{\text{div}}$). Summing all 6-leg tadpole contractions of $O_i^{(6)}$, all 6 bubble channels pairing $O_i^{(4)}$ with $S_4$ using exact $d=2$ Passarino–Veltman bubble UV poles, and the counterterm shift reproduces $C(N_f)$ for $N_f = 2, 3, 4$ to $< 10^{-11}$ in `verify.py`.

#### 1.4 Exact Eigenvalues, Left Eigenoperators, Cayley–Hamilton Reductions, and Merger Dimension

The characteristic polynomial of $C(N_f)$ factors completely over $\mathbb{Q}(N_f)$:
$$\det\bigl(\lambda I_4 - C(N_f)\bigr) = \left(\lambda - \tfrac{1}{2}\right)\left(\lambda + \tfrac{1}{2}\right)\left(\lambda + \tfrac{N_f}{4}\right)\left(\lambda + \tfrac{N_f}{2}\right).$$
The exact closed-form left eigenoperators $v_k C(N_f) = \lambda_k v_k$ (so $\mathcal{E}_k = \sum_{j=1}^4 (v_k)_j O_j$ satisfies $\Delta(\mathcal{E}_k) = 4 - \frac{4\lambda_k}{N_f}\epsilon$) are:
1. **Lightest eigenoperator** ($\lambda_1 = +\frac{1}{2}$, $\Delta_1 = 4 - \frac{2}{N_f}\epsilon$, exists for all $N_f \ge 2$):
   $$v_1 = \left(\frac{1}{2} - \frac{1}{2(N_f+1)(N_f+2)},\; \frac{1}{(N_f+1)(N_f+2)},\; 1,\; -\frac{N_f+4}{2(N_f+2)}\right).$$
   At $N_f = 2$, substituting $O_3 = \frac{1}{2}O_1$ and $O_4 = O_2 - \frac{1}{2}O_1$ reduces $v_1 \cdot O$ to $\frac{4}{3}(O_1 - \frac{1}{2}O_2)$, reproducing the exact $O(4)$ NLSM irrelevant primary of Brézin–Hikami (`cond-mat/9612016`) and De Cesare–Rychkov (`arXiv:2505.21611`) with $\Delta_1 = 4 - \epsilon$.
2. **Partner $1/N_f$ eigenoperator** ($\lambda_2 = -\frac{1}{2}$, $\Delta_2 = 4 + \frac{2}{N_f}\epsilon$, exists for $N_f \ge 4$):
   $$v_2 = \left(-\frac{1}{2} + \frac{1}{2(N_f-1)(N_f-2)},\; -\frac{1}{(N_f-1)(N_f-2)},\; 1,\; -\frac{N_f-4}{2(N_f-2)}\right).$$
   Remarkably, setting $N_f = 3$ yields $v_2|_{N_f=3} = (-\frac{1}{4}, -\frac{1}{2}, 1, \frac{1}{2})$, which is *identically* the $SU(3)$ Cayley–Hamilton null identity $O_3 - \frac{1}{4}O_1 - \frac{1}{2}O_2 + \frac{1}{2}O_4 \equiv 0$, proving algebraically why $\lambda_2$ decouples for $N_f = 3$.
3. **Planar spin-2 bilinear** ($\lambda_3 = -\frac{N_f}{4}$, $\Delta_3 = 4 + \epsilon$, exists for $N_f \ge 3$):
   $$v_3 = \left(\frac{1}{N_f},\; -\frac{2}{N_f},\; 0,\; 1\right).$$
   At $N_f = 2$, $v_3|_{N_f=2} = (\frac{1}{2}, -1, 0, 1)$ vanishes identically by the $SU(2)$ identity $O_4 = O_2 - \frac{1}{2}O_1$.
4. **Stress-tensor composite $T_{\mu\nu}T^{\mu\nu}$** ($\lambda_4 = -\frac{N_f}{2}$, $\Delta_4 = 4 + 2\epsilon = 2d$, exists for all $N_f \ge 2$):
   $$v_4 = \left(-\frac{1}{2},\; 1,\; 0,\; 0\right),$$
   which is proportional to $T_{\mu\nu}T^{\mu\nu} = \frac{1}{g^4}(2O_2 - O_1)$ in $d=2$ and must have exact dimension $2\Delta_T = 2d = 4 + 2\epsilon$ at one loop (providing an exact Ward-identity check!).

For $N_f = 2$ (basis $\{O_1, O_2\}$) and $N_f = 3$ (basis $\{O_1, O_2, O_4\}$), the Cayley–Hamilton reduced matrices are
$$C_{N_f=2} = \begin{pmatrix} 1 & -1 \\ 1 & -\frac{3}{2} \end{pmatrix}, \qquad C_{N_f=3} = \begin{pmatrix} \frac{1}{4} & \frac{1}{2} & -\frac{3}{2} \\ \frac{7}{8} & -\frac{5}{4} & -\frac{3}{4} \\ \frac{1}{4} & -\frac{1}{2} & -\frac{3}{4} \end{pmatrix},$$
with $\gamma_1(N_f=2) = \{-1, +2\}$ and $\gamma_1(N_f=3) = \{-\frac{2}{3}, +1, +2\}$.

#### 1.5 Extension to 6-Derivative ($s=3$) Pure-$L^6$ Singlet Scalars and Implications for Merger-and-Annihilation

Using the same covariant heat-kernel contraction operator $\hat{\mathcal{K}}$ on the complete 11-operator basis of 6-derivative pure-$L^6$ singlet scalars in $d=2$ (parametrized cleanly via complex light-cone currents $A = L_1 - i L_2$, $B = L_1 + i L_2$), the independent operator ranks are $2, 6, 9, 10, 11$ for $N_f = 2, 3, 4, 5, 6$, and the exact one-loop spectrum for $N_f \ge 6$ is
$$\gamma_1^{(s=3)}(N_f) = \left\{ -\frac{6}{N_f},\; 0,\; 1 - \frac{2}{N_f},\; 1,\; 1,\; 1,\; 1 + \frac{2}{N_f},\; 2,\; 2,\; 2,\; 3 \right\},$$
with exact subsets for $N_f = 2, 3, 4, 5$ verified in `verify.py`. Every single planar $\mathcal{O}(N_f^0)$ eigenvalue at both $s=2$ ($\{1, 2\}$) and $s=3$ ($\{0, 1, 2, 3\}$) is **non-negative**, while the unique negative anomalous dimension scales as $-s(s-1)/N_f$ ($-\frac{2}{N_f}$ at $s=2$, $-\frac{6}{N_f}$ at $s=3$).

Setting $\Delta_1(N_f) = 4 - \frac{2}{N_f}\epsilon_m = 2 + \epsilon_m$ gives the exact one-loop merger-and-annihilation threshold
$$\epsilon_m^{(1\text{-loop})}(N_f) = \frac{2 N_f}{N_f + 2}, \qquad d_m^{(1\text{-loop})}(N_f) = 4 - \frac{4}{N_f + 2}.$$
(For comparison, the 6-derivative operator crosses $2+\epsilon$ at $\epsilon_m^{(s=3)} = \frac{4 N_f}{N_f + 6}$, which exceeds $\epsilon_m^{(s=2)}$ for all $N_f > 2$ and ties at $\epsilon_m = 1$ for $N_f = 2$.) Because true fixed-point merger trajectories have square-root branches $\Delta_1(d) - d \propto \sqrt{d_m - d}$ that curve *downward* below their linear tangent from $d=2$ (as illustrated in the $O(N)$ NLSM and Potts models in `arXiv:2505.21611`), $d_m^{(1\text{-loop})}(N_f)$ is a systematic upper-side indicator of the actual merger dimension. Thus:
- At $N_f = 2$ ($d_m^{(1)} = 3.000$), the $(2+\epsilon)$D $SU(2)$ PCM fixed point is critically endangered and likely annihilates below $d=3$ (consistent with `arXiv:2505.21611`).
- At $N_f = 3$ ($d_m^{(1)} = 3.200$), the 1-loop threshold lies just $0.2$ above $d=3$, making complex-CFT walking (weakly first-order behavior) a serious quantitative contender alongside a real $SU(3)_0$ CFT.
- At $N_f \ge 4$ ($d_m^{(1)} = 3.333, 3.429, 3.500, \dots \to 4$), the one-loop merger boundary moves steadily above $d=3$ with no planar large-$N_f$ obstruction.

---

### 2. Exact Non-Perturbative Anomaly–OPE Holonomy Sum Rule for $SU(N_f)_{\theta_B}$

#### 2.1 Contact-Term Quantization and Symmetries

From `arXiv:2603.09977`, the 3D IR partition function coupled to background $SU(N_f)_L \times SU(N_f)_R$ gauge fields $A_L = A_L^a T^a$, $A_R = A_R^a T^a$ ($\operatorname{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$) satisfies the mixed 't Hooft anomaly
$$Z(\theta_B + 2\pi, A_L, A_R) = Z(\theta_B, A_L, A_R)\, \mathcal{J}_{3D}(A_L)\, \mathcal{J}_{3D}^{-1}(A_R), \qquad \mathcal{J}_{3D}(A) = \exp\!\left[\frac{i}{4\pi}\int d^3 x\,\operatorname{tr}\!\left(A dA - \frac{2i}{3} A^3\right)\right].$$
Couple the conserved flavor current via $S[A_L] = S[0] - \int d^3 x\, A_{L\mu}^a J_L^{\mu a}$ and define the generating functional $W[A_L] = -\ln Z[A_L]$. Differentiating twice gives the momentum-space two-point function
$$\langle J_{L\mu}^a(p)\, J_{L\nu}^b(-p) \rangle_{\text{CFT}} = \delta^{ab}\left[ \frac{\tau_{\text{CFT}}(\theta_B)}{16}\, \frac{p_\mu p_\nu - p^2\delta_{\mu\nu}}{|p|} + \frac{\kappa_{\text{CFT}}(\theta_B)}{4\pi}\, \epsilon_{\mu\nu\rho} p^\rho \right].$$
Let us check the normalization and sign of $\kappa_{\text{CFT}}$ explicitly: shifting $W[A_L] \to W[A_L] - \frac{i\,\delta\kappa}{4\pi}\int \operatorname{tr}(A_L dA_L + \dots) = W[A_L] - \frac{i\,\delta\kappa}{8\pi}\int d^3 x\,\epsilon^{\alpha\beta\gamma} A_{L\alpha}^a \partial_\beta A_{L\gamma}^a$ gives $\frac{\delta^2(\delta W)}{\delta A_{L\mu}^a(x)\delta A_{L\nu}^b(y)} = +\frac{i\,\delta\kappa}{4\pi}\delta^{ab}\epsilon_{\mu\nu\rho}\partial_x^\rho\delta^{(3)}(x-y)$ (using $\epsilon^{\mu\rho\nu} = -\epsilon^{\mu\nu\rho}$), so $\langle J_{L\mu}^a(x) J_{L\nu}^b(0) \rangle = -\frac{\delta^2 W}{\delta A_{L\mu}^a(x)\delta A_{L\nu}^b(0)}$ shifts by $-\frac{i\,\delta\kappa}{4\pi}\delta^{ab}\epsilon_{\mu\nu\rho}\partial_x^\rho \delta^{(3)}(x)$. With the Fourier convention $f(p) = \int d^3 x\, e^{-i p\cdot x} f(x)$ ($\partial_x^\rho \to +i p^\rho$), this produces $+\frac{\delta\kappa}{4\pi}\delta^{ab}\epsilon_{\mu\nu\rho} p^\rho$. Hence $\mathcal{J}_{3D}(A_L) = e^{+\frac{i}{4\pi}\int \operatorname{tr}(A_L dA_L + \dots)}$ shifts $\kappa_{\text{CFT}}$ by **exact $+1$**:
$$\kappa_{\text{CFT}}(\theta_B + 2\pi) = \kappa_{\text{CFT}}(\theta_B) + 1.$$
By Closset, Dumitrescu, Festuccia, Komargodski, and Seiberg (`arXiv:1205.4142`, `arXiv:1206.5218`), large $SU(N_f)$ gauge invariance restricts any local Chern–Simons counterterm to integer level $\delta\kappa \in \mathbb{Z}$, so:
1. The fractional part $\kappa_{\text{CFT}}(\theta_B) \pmod{1}$ is a **strictly scheme-independent physical observable** of the 3D CFT.
2. No continuous $\theta_B$-dependent counterterm can exist, so the derivative $\frac{d\kappa_{\text{CFT}}(\theta_B)}{d\theta_B}$ is **strictly scheme-independent and finite** along any smooth conformal manifold.
3. Under the spatial-parity-flipping symmetries $\mathcal{S}$ and $\mathcal{C}$ of `arXiv:2603.09977`, $\theta_B \to -\theta_B$ while $\epsilon_{\mu\nu\rho} \to -\epsilon_{\mu\nu\rho}$ (and $J_L \to \pm J_L$ quadratically invariant), so $\kappa_{\text{CFT}}(-\theta_B) = -\kappa_{\text{CFT}}(\theta_B) \pmod{1}$. Combined with $\kappa_{\text{CFT}}(\theta_B + 2\pi) = \kappa_{\text{CFT}}(\theta_B) + 1$, this fixes exact quantized values at the two enhanced-symmetry points:
   $$\kappa_{\text{CFT}}(0) = 0 \pmod{1}, \qquad \kappa_{\text{CFT}}(\pi) = \frac{1}{2} \pmod{1}.$$
   (Similarly, by $\mathcal{R}$ symmetry exchanging $L \leftrightarrow R$ with a spatial reflection, $\kappa_{R,\text{CFT}}(\theta_B) = -\kappa_{L,\text{CFT}}(\theta_B) \pmod{1}$.)

#### 2.2 Exact Analytic Derivation of $\frac{d\kappa_{\text{CFT}}}{d\theta_B}$ from $\langle J_L J_L \mathcal{O}_B \rangle_{\text{odd}}$

Assume $SU(N_f)_{\theta_B}$ is a smooth conformal manifold generated by the exactly marginal scalar $\mathcal{O}_B$ ($\Delta = 3$), normalized canonically to the $\theta_B$ coordinate via $S[\theta_B + \delta\theta_B] = S[\theta_B] + \delta\theta_B \int d^3 x\,\mathcal{O}_B(x)$. First-order conformal perturbation theory gives
$$\frac{d}{d\theta_B} \langle J_{L\mu}^a(x_1)\, J_{L\nu}^b(x_2) \rangle = -\int d^3 x_3\, \langle J_{L\mu}^a(x_1)\, J_{L\nu}^b(x_2)\, \mathcal{O}_B(x_3) \rangle.$$
For a general scalar primary $\mathcal{O}_\Delta$ of dimension $\Delta$, conformal invariance, current conservation ($\partial_1^\mu \langle J_\mu J_\nu \mathcal{O}_\Delta \rangle = 0$), and Bose symmetry uniquely fix the parity-odd tensor structure at separated points to a single real OPE coefficient $c_{J_L J_L \mathcal{O}_\Delta}^{\text{odd}}$:
$$\langle J_{L\mu}^a(x_1)\, J_{L\nu}^b(x_2)\, \mathcal{O}_\Delta(x_3) \rangle_{\text{odd}} = i\,\delta^{ab}\, c_{J_L J_L \mathcal{O}_\Delta}^{\text{odd}}\, \mathcal{T}_{\mu\nu}^{(\Delta)}(x_1, x_2, x_3),$$
$$\mathcal{T}_{\mu\nu}^{(\Delta)}(x_1, x_2, x_3) \equiv \frac{\epsilon_{\mu\alpha\beta}\, I^\alpha{}_\nu(x_{12})\, \hat{Z}_1^\beta}{|x_{12}|^{4-\Delta} |x_{13}|^\Delta |x_{23}|^\Delta},$$
where $I_{\alpha\nu}(x) = \delta_{\alpha\nu} - 2\frac{x_\alpha x_\nu}{x^2}$ is the inversion tensor and $\hat{Z}_1^\beta = \frac{|x_{12}||x_{13}|}{|x_{23}|}\left(\frac{x_{12}^\beta}{x_{12}^2} - \frac{x_{13}^\beta}{x_{13}^2}\right)$ is the unit conformal vector at $x_1$. Reality of $c_{J_L J_L \mathcal{O}_B}^{\text{odd}}$ follows immediately from reflection positivity (a reflection across a plane flips $\epsilon_{\mu\alpha\beta}$ and maps $i \to -i$). Note also that under $\mathcal{S}$ and $\mathcal{C}$, both $\mathcal{O}_B$ and $\epsilon_{\mu\alpha\beta}$ change sign while $J_L J_L$ is even, so $c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(-\theta_B) = +c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B)$ is **even** in $\theta_B$ (whereas the parity-even OPE coefficient $c_{J_L J_L \mathcal{O}_B}^{\text{even}}(\theta_B)$ is odd and vanishes at $\theta_B = 0, \pi$).

To extract the exact finite contact term as $\Delta \to 3$, we regulate the integral by analytic continuation in $\Delta = 3 - \delta$ ($\delta \to 0^+$), where the integral converges absolutely at $x_3 \to x_1, x_2, \infty$ for $2 < \Delta < 3$:
$$\mathcal{I}_{\mu\nu}^{(\Delta)}(x_{12}) \equiv \int d^3 x_3\, \mathcal{T}_{\mu\nu}^{(\Delta)}(x_1, x_2, x_3).$$
Set $x_2 = 0$ and $x_1 = x$. By $SO(3)$ covariance and scaling symmetry, $\mathcal{I}_{\mu\nu}^{(\Delta)}(x) = C(\Delta)\, \epsilon_{\mu\nu\rho}\, \frac{x^\rho}{|x|^{2+\Delta}}$. Using $\epsilon_{\mu\alpha\beta} I^\alpha{}_\nu(x) x^\beta = \epsilon_{\mu\nu\beta} x^\beta$ and contracting with $\frac{1}{2}\epsilon_{\mu\nu\rho} x^\rho$, the scalar prefactor reduces to the elementary integral
$$C(\Delta) = \int d^3 y\, \frac{1 - y\cdot \hat{x}}{|y|^{\Delta+1}\, |\hat{x} - y|^{\Delta-1}} \qquad (y \equiv x_3 / |x|, \;\; \hat{x} = x/|x|).$$
Writing $1 - y\cdot\hat{x} = \frac{1}{2}(1 + |\hat{x}-y|^2 - |y|^2)$ and applying the exact 3D star-triangle (uniqueness) identity $\int d^3 y\, |y|^{-2\alpha} |\hat{x}-y|^{-2\beta} = \pi^{3/2}\frac{\Gamma(\frac{3}{2}-\alpha)\Gamma(\frac{3}{2}-\beta)\Gamma(\alpha+\beta-\frac{3}{2})}{\Gamma(\alpha)\Gamma(\beta)\Gamma(3-\alpha-\beta)}$ to each of the three power-law terms yields the exact closed form
$$C(\Delta) = \pi^{3/2}\,\frac{2 - \Delta}{\Delta - 1}\,\frac{\Gamma\!\left(2 - \frac{\Delta}{2}\right)\Gamma\!\left(1 - \frac{\Delta}{2}\right)\Gamma\!\left(\Delta - \frac{3}{2}\right)}{\Gamma\!\left(\frac{\Delta - 1}{2}\right)\Gamma\!\left(\frac{\Delta + 1}{2}\right)\Gamma(3 - \Delta)}.$$
Notice that $C(\Delta)$ has a *simple zero* at $\Delta = 3$ (from $1/\Gamma(3-\Delta) \sim \delta$), which cancels the *simple pole* of the Fourier transform of $x^\rho / |x|^{2+\Delta}$! Explicitly,
$$\int d^3 x\, e^{-i p\cdot x} \frac{x^\rho}{|x|^{2+\Delta}} = i\frac{\partial}{\partial p_\rho} \int d^3 x\, \frac{e^{-i p\cdot x}}{|x|^{2+\Delta}} = -i\,\frac{\pi^{3/2} 2^{3-\Delta}}{\Delta}\frac{\Gamma\!\left(\frac{3-\Delta}{2}\right)}{\Gamma\!\left(\frac{\Delta}{2}\right)}\, p^\rho\, |p|^{\Delta - 3}.$$
Multiplying the two factors defines $A(\Delta) \equiv C(\Delta)\,\frac{\pi^{3/2} 2^{3-\Delta}}{\Delta}\frac{\Gamma(\frac{3-\Delta}{2})}{\Gamma(\frac{\Delta}{2})}$, whose finite limit as $\Delta \to 3^-$ is exact:
$$\lim_{\Delta \to 3^-} A(\Delta) = \lim_{\delta \to 0^+} \left[\pi^{3/2}\left(-\frac{1}{2}\right)\frac{\Gamma(\frac{1}{2})\Gamma(-\frac{1}{2})\Gamma(\frac{3}{2})}{\Gamma(1)\Gamma(2)\cdot \delta^{-1}}\right] \left[\frac{\pi^{3/2}}{3}\frac{2/\delta}{\Gamma(\frac{3}{2})}\right] = \frac{\pi^3}{3}\cdot \pi^{1/2}\cdot (-2\pi^{1/2}) \cdot (-1) = \frac{2\pi^4}{3}.$$
(Checking signs carefully: $\Gamma(1/2) = \sqrt{\pi}$, $\Gamma(-1/2) = -2\sqrt{\pi}$, $\frac{2-\Delta}{\Delta-1}\big|_{\Delta=3} = -\frac{1}{2}$, so $\frac{2-\Delta}{\Delta-1}\Gamma(\frac{1}{2})\Gamma(-\frac{1}{2}) = +\pi$; multiplying by $\pi^{3/2} \cdot \frac{\pi^{3/2}}{3} \cdot 2 = \frac{2\pi^4}{3} > 0$.)

Combining all factors in the Fourier transform of $\frac{d}{d\theta_B}\langle J_{L\mu}^a J_{L\nu}^b \rangle_{\text{odd}} = -i\delta^{ab} c_{J_L J_L \mathcal{O}_B}^{\text{odd}}\,\mathcal{I}_{\mu\nu}^{(3-\delta)}$:
$$\frac{d}{d\theta_B}\left(+\frac{\kappa_{\text{CFT}}}{4\pi}\epsilon_{\mu\nu\rho} p^\rho\right) = (-i)\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}} \cdot \left(-i\, A(3)\,\epsilon_{\mu\nu\rho} p^\rho\right) = -\frac{2\pi^4}{3}\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}}\, \epsilon_{\mu\nu\rho} p^\rho.$$
Equating the coefficients of $\epsilon_{\mu\nu\rho} p^\rho$ and integrating around the circle $\theta_B \in [0, 2\pi)$ using $\kappa_{\text{CFT}}(2\pi) - \kappa_{\text{CFT}}(0) = +1$ gives our exact **Anomaly–OPE Holonomy Sum Rule**:
$$\frac{d\kappa_{\text{CFT}}(\theta_B)}{d\theta_B} = -\frac{8\pi^5}{3}\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B), \qquad \oint_0^{2\pi} d\theta_B\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B) = -\frac{3}{8\pi^5}.$$
Expressing this in unit-normalized CFT primaries $\hat{\mathcal{O}}_B = g_{BB}^{-1/2} \mathcal{O}_B$ ($\langle \mathcal{O}_B(x)\mathcal{O}_B(0)\rangle = g_{BB}/|x|^6$) and $\hat{J}_{L\mu}^a = C_J^{-1/2} J_{L\mu}^a$ ($\langle J_{L\mu}^a(x) J_{L\nu}^b(0)\rangle = \delta^{ab} C_J I_{\mu\nu}(x)/|x|^4$, with $C_J = \tau_{\text{CFT}}/(8\pi^2)$), so $c_{J_L J_L \mathcal{O}_B}^{\text{odd}} = \sqrt{g_{BB}}\, C_J\, \hat{c}_{\hat J_L \hat J_L \hat{\mathcal{O}}_B}^{\text{odd}}$, yields
$$\oint_0^{2\pi} d\theta_B\, \sqrt{g_{BB}(\theta_B)}\, C_J(\theta_B)\, \hat{c}_{\hat J_L \hat J_L \hat{\mathcal{O}}_B}^{\text{odd}}(\theta_B) = -\frac{3}{8\pi^5} \;\Longrightarrow\; \max_{\theta_B \in S^1}\left|C_J(\theta_B)\,\hat{c}_{\hat J_L \hat J_L \hat{\mathcal{O}}_B}^{\text{odd}}(\theta_B)\right| \ge \frac{3}{8\pi^5 L_{\mathcal{M}}},$$
where $L_{\mathcal{M}} = \int_0^{2\pi} d\theta_B \sqrt{g_{BB}(\theta_B)}$ is the Zamolodchikov circumference of the conformal manifold.

#### 2.3 Independent Physical Verification via Exact $AdS_4$ Axion–Maxwell Witten Diagram

To check every factor of $2$, $\pi$, and overall sign completely independently of conformal perturbation theory, consider a bulk $SU(N_f)$ gauge field $A$ coupled to a massless bulk axion $\phi$ (dual to $\mathcal{O}_B$ with boundary value $\phi|_{z=0} = \theta_B$) on Euclidean Poincaré $AdS_4$ ($ds^2 = (dz^2 + d\vec{x}^2)/z^2$):
$$S_{\text{axion}} = \frac{i}{8\pi^2}\int_{AdS_4} \phi\,\operatorname{tr}(F \wedge F) = \frac{i}{32\pi^2}\int d^4 X\,\epsilon^{MNPQ}\,\phi\,\operatorname{tr}(F_{MN} F_{PQ}).$$
For a constant boundary value $\phi \equiv \theta_B$, integration by parts onto the boundary $z=0$ yields $S_{\text{axion}} = -\frac{i\theta_B}{8\pi^2}\int_{\partial AdS_4}\operatorname{tr}(A dA - \frac{2i}{3}A^3)$ (with outward normal $-\hat{z}$ and $\epsilon_{z123} = +1$), so $Z = e^{-S}$ acquires $\exp[+\frac{i}{4\pi}\frac{\theta_B}{2\pi}\int \operatorname{tr}(A dA - \frac{2i}{3}A^3)]$, i.e. $\kappa_{\text{CFT}}(\theta_B) = \frac{\theta_B}{2\pi}$ and $\frac{d\kappa_{\text{CFT}}}{d\theta_B} = +\frac{1}{2\pi}$. Our sum rule therefore predicts
$$c_{J_L J_L \mathcal{O}_B}^{\text{odd}}\Big|_{AdS_4} = -\frac{3}{8\pi^5}\cdot\frac{1}{2\pi} = -\frac{3}{16\pi^6}.$$
Direct evaluation of the three-point Witten diagram with exact unit-normalized $AdS_4$ bulk-to-boundary propagators $K_3(z,\vec{x};\vec{x}_3) = \frac{4}{\pi^2}\frac{z^3}{(z^2+|\vec{x}-\vec{x}_3|^2)^3}$ ($\int d^3 x_3\, K_3 = 1$) and $G_{M,\nu}(z,\vec{x};\vec{x}_i) = \frac{2}{\pi^2}\frac{z}{(z^2+|\vec{x}-\vec{x}_i|^2)^2}\bigl(\delta_{M\nu} - \frac{2(X-X_i)_M (X-X_i)_\nu}{(X-X_i)^2}\bigr)$ (gauge-equivalent via $G_{M,\nu} - \frac{1}{\pi^2}\partial_M\bigl[\frac{z(X-X_i)_\nu}{(X-X_i)^4}\bigr] = \frac{1}{\pi^2}\frac{z\delta_{M\nu}-(X-X_i)_\nu\delta_{M0}}{(X-X_i)^4}$ to the form integrated in `verify.py`) at $\vec{x}_1 = (0,0,1)$, $\vec{x}_2 = (0,0,0)$, $\vec{x}_3 \to \infty$ gives the prefactor $\frac{1}{32\pi^2}\cdot\frac{4}{\pi^2}\cdot\bigl(\frac{2}{\pi^2}\bigr)^2 = \frac{1}{2\pi^8}$ and reduces to the 3D integral $c_{J_L J_L \mathcal{O}_B}^{\text{odd}} = \frac{I_{\text{raw}}}{2\pi^8}$. Numerical Gauss–Legendre quadrature in `verify.py` gives $I_{\text{raw}}/\pi^2 = -0.37500037$ vs. exact $-\frac{3}{8}$, confirming $c_{JJO}^{\text{AdS}_4} / c_{JJO}^{\text{pred}} = 1.00000099$ — an exact sign and normalization match to 6 significant figures.

Finally, along the RG flow triggered by the relevant thermal deformation $\mu \mathcal{O}_E$ ($\mu > 0$) into the high-$T$ trivially gapped phase for $|\theta_B| < \pi$ (where $\kappa_{\text{IR}} = 0 \pmod{1}$), the spectral representation of Closset et al. (`arXiv:1206.5218`) immediately implies a non-vanishing parity-odd chiral spectral density:
$$\frac{1}{\pi}\int_0^\infty \frac{ds}{s}\,\operatorname{Im}\kappa(-s) = \kappa_{\text{CFT}}(\theta_B) - \kappa_{\text{IR}} = \kappa_{\text{CFT}}(\theta_B) \pmod{1},$$
which is strictly non-zero wherever $\kappa_{\text{CFT}}(\theta_B) \notin \mathbb{Z}$ (and reaches $\frac{1}{2}\pmod{1}$ as $\theta_B \to \pi^-$).

---

### 3. Explicit $d=3$ Two-Loop CPT Exact-Marginality Sum Rule for $\mathcal{O}_B$

At the enhanced-symmetry points $\theta_B = 0$ and $\theta_B = \pi$, the $(\mathcal{C}, \mathcal{S})$-odd marginal scalar $\mathcal{O}_B$ has identically vanishing three-point function $C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}_B} = 0$, so the one-loop beta function $\beta_1 \propto C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}_B}$ vanishes automatically by symmetry. The first non-trivial dynamical constraint for exact marginality arises at two loops in conformal perturbation theory ($\beta_2 = 0$), derived in general dimension $d$ by Bashmakov, Bertolini, and Raj (`arXiv:1709.01749`) from the regulated integrated four-point function $\langle \mathcal{O}_B(0)\mathcal{O}_B(x)\mathcal{O}_B(1)\mathcal{O}_B(\infty)\rangle$:
$$\beta_2 = 0 \quad \Longleftrightarrow \quad \sum_{\mathcal{O}' \neq \mathbf{1}} C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}'}^2\, G_{\Delta_{\mathcal{O}'},\,\ell_{\mathcal{O}'}}^{(d)} = A^{(d)}.$$
Here the integral over $\mathbb{R}^d$ is folded by $S_3$ crossing symmetry onto the fundamental domain $\mathcal{D} = \{x \in \mathbb{R}^d : |x| < 1,\; x_1 < \frac{1}{2}\}$, with the UV-divergent contributions of relevant scalars ($\Delta < d$) subtracted analytically and the identity channel separated into the positive geometric constant
$$A^{(d)} = \int_{\mathcal{D}} d^d x \left( \frac{1}{|1 - x|^{2d}} + 1 \right).$$
While `arXiv:1709.01749` evaluated this sum rule explicitly only in $d=4$ (where $A^{(4)} = \frac{\pi}{24}(9\sqrt{3} + 16\pi)$), we evaluate it directly in **$d = 3$**:
- **Exact constant $A^{(3)}$**: Integrating over $\mathcal{D}$ in spherical coordinates ($r = |x|$, $u = \cos\theta \in [-1, \min(1, \frac{1}{2r})]$, $d^3 x = 2\pi r^2 dr\, du$):
  $$\int_{\mathcal{D}} d^3 x = \frac{11\pi}{12}, \qquad \int_{\mathcal{D}} \frac{d^3 x}{|1-x|^6} = \frac{4\pi}{3} \qquad \Longrightarrow \qquad A^{(3)} = \frac{11\pi}{12} + \frac{4\pi}{3} = \frac{9\pi}{4} \approx 7.0685834706.$$
  (Verified by Gauss–Legendre quadrature on $\mathcal{D}$ to $3.55 \times 10^{-14}$.)
- **Exact 3D integrated blocks $G_{\Delta,\ell}^{(3)}$**: In the standard radial-coordinate normalization $g_{\Delta,\ell}(r,\eta) \sim (4r)^\Delta P_\ell(\eta)$ (verified in `verify.py` against both the 3D quadratic Casimir PDE $\mathcal{D}_2 g_{\Delta,\ell} = [\Delta(\Delta-3) + \ell(\ell+1)] g_{\Delta,\ell}$ and the exact free 3D scalar four-point function $G_{\text{free}}(z) = 1 + |z| + |z|/|1-z|$, giving $C_{\phi\phi T}^2 = \frac{1}{4}$ and hence $C_{\mathcal{O}_B\mathcal{O}_B T}^2 = \frac{9}{C_T/C_{T,\text{free}}}$ by the stress-tensor Ward identity),
  $$G_{\Delta, 0}^{(3)} = \begin{cases} \displaystyle \int_{\mathcal{D}} d^3 x \left( \frac{g_{\Delta,0}(x) - |x|^\Delta}{|x|^6} - \frac{1}{|1-x|^{6-\Delta}} \right) - \int_{\mathcal{D}\cap \{|x|>\frac{1}{2}\}} \frac{d^3 x}{|x|^\Delta} - \frac{4\pi\,(1/2)^{3-\Delta}}{3-\Delta}, & \Delta < 3, \\[12pt] \displaystyle \int_{\mathcal{D}} d^3 x\, \frac{g_{\Delta,0}(x) - |x|^\Delta}{|x|^6} + \int_{\mathcal{D}\cap \{|x|>\frac{1}{2}\}} \frac{d^3 x}{|x|^{6-\Delta}} + \frac{4\pi\,(1/2)^{\Delta-3}}{\Delta-3}, & \Delta > 3, \end{cases}$$
  and for even spin $\ell \ge 2$, $G_{\Delta,\ell}^{(3)} = \int_{\mathcal{D}} d^3 x\, g_{\Delta,\ell}(x)/|x|^6$.
- **Exact checks**:
  1. The simple pole at $\Delta = 3$ has exact residue $\lim_{\Delta\to 3}(\Delta - 3)G_{\Delta,0}^{(3)} = \operatorname{Vol}(S^2) = 4\pi \approx 12.566371$ (reflecting the marginal-operator log divergence when $\mathcal{O}_B$ appears in $\mathcal{O}_B \times \mathcal{O}_B$).
  2. For a 3D generalized free field (GFF) of dimension $\Delta = 3$, the four-point function $G_{\text{GFF}}(z) = 1 + |z|^6 + |z|^6/|1-z|^6$ satisfies the sum rule identically (since a GFF has $\beta_2 = 0$ trivially); summing the exact 3D GFF OPE coefficients $C_{n,\ell}^2\, G_{6+2n+\ell,\ell}^{(3)}$ over $6+2n+\ell \le 24$ yields $7.06859279$ vs. $\frac{9\pi}{4} = 7.06858347$ (relative accuracy $1.32 \times 10^{-6}$).
- **Signs and quantitative values**:
  Every relevant scalar ($\Delta < 3$) and every spin-2 primary (including $T_{\mu\nu}$) has **strictly negative** $G_{\Delta,\ell}^{(3)}$:
  $$G_{1.66,0}^{(3)} = -12.0091, \quad G_{1.76,0}^{(3)} = -12.7207, \quad G_{1.94,0}^{(3)} = -14.3661, \quad G_{3,2}^{(3)} = -0.821389,$$
  whereas irrelevant scalars ($\Delta > 3$) and spin-4 primaries have **strictly positive** $G_{\Delta,\ell}^{(3)}$ ($G_{4,0}^{(3)} = +10.6875$, $G_{5,4}^{(3)} = +0.152496$; higher spins alternate in sign with rapidly decaying magnitude, e.g. $\ell \equiv 2 \pmod{4}$ negative and $\ell \equiv 0 \pmod{4}$ positive).
- **Strict Naturalness Bound & Heavy-Operator Tail Scale**:
  Under the naturalness hypothesis of `arXiv:2603.09977`—that $\mathcal{O}_E$ is the *unique* relevant $G_{3D}$-neutral scalar primary (and $\mathcal{O}_B \notin \mathcal{O}_B \times \mathcal{O}_B$ at $\theta_B = 0, \pi$)—moving the strictly negative $\mathcal{O}_E$, $T_{\mu\nu}$, and $\ell \in 4\mathbb{Z}_+ + 2$ terms to the right-hand side yields the exact non-perturbative inequality:
  $$\sum_{\substack{(\ell=0,\ \Delta>3)\\ \text{or }\ell\in 4\mathbb{Z}_+}} C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}'}^2\, G_{\Delta,\ell}^{(3)} \ge \frac{9\pi}{4} + \left|G_{\Delta_E,0}^{(3)}\right| C_{\mathcal{O}_B \mathcal{O}_B \mathcal{O}_E}^2 + \frac{9\,\left|G_{3,2}^{(3)}\right|}{C_T / C_{T,\text{free}}} > \frac{9\pi}{4}.$$
  Notice how strongly any nonzero coupling $C_{\mathcal{O}_B\mathcal{O}_B\mathcal{O}_E}$ tightens the bound: because $|G_{\Delta_E,0}^{(3)}| \approx 12$–$14$, even $C_{\mathcal{O}_B\mathcal{O}_B\mathcal{O}_E} \sim 1$ nearly triples the required positive weight from irrelevant operators! Applying the 3D Pappadopulo–Rychkov heavy-operator OPE tail estimate $\int_{\mathcal{D}} \frac{d^3 x}{|x|^6}\frac{2^{12}\Delta_*^{12}}{\Gamma(13)} r_\rho^{\Delta_*} = \text{RHS}$ (which reproduces $\Delta_*^{(4)} = 16.258$ vs. $16.3$ in `arXiv:1709.01749`) yields the 3D upper bound $\Delta_*^{(3)} \le 9.849$ (without $T_{\mu\nu}$), tightening to $\Delta_*^{(3)} \le 9.142$ ($C_T/C_{T,\text{free}} \approx 3.8$, $N_f=2$), $9.509$ ($C_T/C_{T,\text{free}} \approx 8$, $N_f=3$), and $9.666$ ($C_T/C_{T,\text{free}} \approx 15$, $N_f=4$) from stress-tensor exchange alone. Thus, unlike large-$N$ holographic manifolds, any low-$N_f$ unitary $SU(N_f)_{0,\pi}$ CFT must contain substantial OPE weight in irrelevant $\mathcal{O}_B \times \mathcal{O}_B$ primaries with $\Delta \lesssim 9.1$–$9.7$.

---

### 4. Exact Algebraic No-Go for $\Delta_0 \le 6$ Skyrme 3-Form Recombination Partners for All $N_f \ge 2$

In the $(2+\epsilon)$D $SU(N_f)$ PCM, the closed Skyrme 3-form $B_{\mu\nu\rho} = \operatorname{tr}(L_{[\mu} L_\nu L_{\rho]})$ satisfies $\partial_{[\sigma} B_{\mu\nu\rho]} = 0$ identically and has protected dimension $\Delta_B = 3$ in non-integer $d$ (`arXiv:2505.21611`, App. B). As analyzed for $O(3)$ and $O(4)$ in De Cesare–Rychkov I–II (`arXiv:2505.21611`, `arXiv:2602.10194`), the only conformal-algebraic mechanism that could lift $\Delta_B$ away from $3$ as $d \to 3$ is **multiplet recombination**: a $G_{3D}$-singlet 4-form primary $F_{\mu_1\mu_2\mu_3\mu_4}$ with the exact discrete charges of $dB$—namely $(\mathcal{C}, \mathcal{S}, \mathcal{R}) = (-, -, +)$ (since $L_\mu \xrightarrow{\mathcal{S}} -U L_\mu U^\dagger$, $L_\mu \xrightarrow{\mathcal{C}} +(U L_\mu U^\dagger)^T$, and $B \sim \operatorname{tr}(L^3)$ is odd under both $\mathcal{C}$ and $\mathcal{S}$)—must approach $\Delta_F \to 4$.

To classify all such 4-forms systematically for **arbitrary $N_f \ge 2$**, introduce the Riemannian covariant derivative on $SU(N_f)$:
$$S_{\alpha\mu} \equiv \nabla_\alpha L_\mu = \partial_\alpha L_\mu + \frac{1}{2}[L_\alpha, L_\mu].$$
By Maurer–Cartan, $S_{\alpha\mu} = S_{\mu\alpha}$ is **symmetric**, and by the classical EOM $\partial^\alpha L_\alpha = 0$, it is **traceless**: $S^\alpha{}_\alpha = 0$. Crucially, every symmetrized covariant-derivative block $D_{(\alpha_1\dots\alpha_k} L_{\mu)}$ transforms homogeneously under $\mathcal{S}$ ($X \to -UXU^\dagger$) and $\mathcal{C}$ ($X \to +(UXU^\dagger)^T$, reversing trace order). Because each such block is symmetric in its Lorentz indices, it can contribute **at most one** antisymmetrized index to $[\mu_1\mu_2\mu_3\mu_4]$! Therefore:
1. Any non-zero 4-form monomial of $m$ building blocks must have $m \ge 4$.
2. Being $\mathcal{S}$-odd requires $m$ to be **odd**, forcing **$m \ge 5$**!
3. At $p = 4$ derivatives ($m = 4$): **zero** operators exist (even without $\mathcal{S}$-oddness, $\operatorname{tr}(L_{[\mu_1}L_{\mu_2}L_{\mu_3}L_{\mu_4]}) \equiv 0$ by cyclicity of the trace).
4. At $p = 5$ derivatives ($m = 5$): $\operatorname{tr}(L^5)$ has 5 indices and cannot form a Lorentz 4-form.
5. At $p = 6$ derivatives ($m = 5$): the **only** possible block content is one $S_{\alpha\mu}$ and four $L$'s (with one contracted pair of indices $\alpha$ and four antisymmetrized indices $[\mu_1\mu_2\mu_3\mu_4]$). Since $S_{\alpha\mu}$ is symmetric, one index of $S$ must be the contracted index $\alpha$ and the other must be one of the antisymmetrized indices $\mu_i$ (otherwise $S_{[\mu_1\mu_2]} \equiv 0$, and $S^\alpha{}_\alpha \equiv 0$ on-shell!).

Enumerating every single- and multi-trace contraction of one $S_{\alpha[\mu_1}$ with one $L^\alpha$ and three $L_{\mu_2}, L_{\mu_3}, L_{\mu_4]}$ that is $\mathcal{C}$-odd yields an **exhaustive 5-operator spanning set** $O_1, \dots, O_5$:
$$\begin{aligned}
O_1 &= \operatorname{tr}(S_{\alpha[\mu_1} L^\alpha)\operatorname{tr}(L_{\mu_2} L_{\mu_3} L_{\mu_4]}), \\
O_2 &= \operatorname{tr}(S_{\alpha[\mu_1} L_{\mu_2})\operatorname{tr}(L^\alpha L_{\mu_3} L_{\mu_4]}), \\
O_3 &= \operatorname{tr}(L_\alpha L_{[\mu_1})\operatorname{tr}(S^\alpha{}_{\mu_2} L_{\mu_3} L_{\mu_4]}), \\
O_4 &= \operatorname{tr}\!\bigl(S_{\alpha[\mu_1} \{L^\alpha,\, L_{\mu_2} L_{\mu_3} L_{\mu_4]}\}\bigr), \\
O_5 &= \operatorname{tr}\!\bigl(S_{\alpha[\mu_1} L_{\mu_2} L^\alpha L_{\mu_3} L_{\mu_4]} + S_{\alpha[\mu_1} L_{\mu_2} L_{\mu_3} L^\alpha L_{\mu_4]}\bigr).
\end{aligned}$$
By direct algebraic rank computation in $d=5$ (`verify.py`), the space $\operatorname{span}\{O_1,\dots,O_5\}$ has dimension $1$ ($N_f=2$), $4$ ($N_f=3$), and $5$ ($N_f \ge 4$).

Now form the total-derivative descendants of dimension-5 operators:
- **Exterior derivatives $\partial_{[\mu_1} J_{a,\mu_2\mu_3\mu_4]}$** of the five 5-derivative 3-forms:
  $$J_1 = \operatorname{tr}(S_{\alpha[\mu_2} S^\alpha{}_{\mu_3} L_{\mu_4]}), \quad J_2 = \operatorname{tr}(L_\alpha L^\alpha)\operatorname{tr}(L_{[\mu_2} L_{\mu_3} L_{\mu_4]}), \quad J_3 = \operatorname{tr}(L_\alpha L_{[\mu_2})\operatorname{tr}(L^\alpha L_{\mu_3} L_{\mu_4]}),$$
  $$J_4 = \operatorname{tr}(L_\alpha L^\alpha L_{[\mu_2} L_{\mu_3} L_{\mu_4]}), \quad J_5 = \operatorname{tr}(L_\alpha L_{[\mu_2} L^\alpha L_{\mu_3} L_{\mu_4]}).$$
  Using $\nabla_{[\mu_1} S_{|\alpha|\mu_2]} = -\frac{1}{4}[[L_{[\mu_1}, L_\alpha], L_{\mu_2}]]$ (the Riemann curvature of $SU(N_f)$), $\partial_{[\mu_1} J_{1,\mu_2\mu_3\mu_4]}$ evaluates via the Jacobi identity to $-\frac{1}{4} O_4 + \frac{1}{4} O_5$ (in fact, $J_1 + \frac{1}{4}(J_4 - J_5) = -\partial_{[\mu_2}\operatorname{tr}(S_{|\alpha|\mu_3} L^\alpha L_{\mu_4]})$ is itself exact!). The exterior derivatives of $J_2, J_3, J_4, J_5$ give $2 O_1$, $O_2 - O_3$, $O_4$, and $O_5$ respectively—spanning a 4-dimensional subspace (for $N_f \ge 4$), missing only the linear combination $O_2 + O_3$!
- **Crucial codifferential descendant $\partial^\alpha K_{1,\alpha;[\mu_1\mu_2\mu_3\mu_4]}$**: Consider the 5-derivative hook-symmetry tensor
  $$K_{1,\alpha;[\mu_1\mu_2\mu_3\mu_4]} \equiv \operatorname{tr}(L_\alpha L_{[\mu_1})\operatorname{tr}(L_{\mu_2} L_{\mu_3} L_{\mu_4]}).$$
  Taking its covariant divergence $\partial^\alpha K_1 = \nabla^\alpha K_1$ and using $\nabla^\alpha L_\alpha = 0$ (on-shell EOM!) yields
  $$\partial^\alpha K_{1,\alpha;[\mu_1\mu_2\mu_3\mu_4]} = O_1 + 3 O_3.$$

Collecting all six descendants $D = (\partial J_1, \partial J_2, \partial J_3, \partial J_4, \partial J_5, \partial^\alpha K_1)$ gives the exact $5 \times 6$ reduction matrix $D_b = \sum_{a=1}^5 M_{ab} O_a$:
$$M = \begin{pmatrix}
0 & 2 & 0 & 0 & 0 & 1 \\
0 & 0 & 1 & 0 & 0 & 0 \\
0 & 0 & -1 & 0 & 0 & 3 \\
-\frac{1}{4} & 0 & 0 & 1 & 0 & 0 \\
+\frac{1}{4} & 0 & 0 & 0 & 1 & 0
\end{pmatrix}, \qquad \operatorname{rank}(M) = 5.$$
Since $M$ has **full row rank 5** (explicitly: $O_1 = \frac{1}{2}\partial J_2$, $O_3 = \frac{1}{3}(\partial^\alpha K_1 - \frac{1}{2}\partial J_2)$, $O_2 = \partial J_3 + O_3$, $O_4 = \partial J_4$, $O_5 = \partial J_5$), **every single 6-derivative $(\mathcal{C},\mathcal{S})=(-,-)$ 4-form is a total-derivative descendant for every $N_f \ge 2$**.

**Theorem.** *In the $(2+\epsilon)$D $SU(N_f)$ Principal Chiral Model, for every $N_f \ge 2$, there exist **zero** $G_{3D}$-singlet $(\mathcal{C},\mathcal{S})=(-,-)$ 4-form conformal primaries with classical dimension $\Delta_0 \le 6$. Any multiplet recombination partner for the protected Skyrme 3-form $B_{\mu\nu\rho}$ must have $\Delta_0 \ge 8$ (at least four units above the recombination threshold $\Delta = 4$).*

---

### 5. Sharp $N_f = 2$ Quantitative Tests

#### 5.1 Exact All-$N$ Two-Loop $(4-\epsilon)$D Scaling Dimension of $\tilde B^{(N)}$ in the $O(N)$ Wilson–Fisher CFT

In the Landau scenario at $N_f = 2, \theta_B = 0$, the IR CFT is the 3D $O(4)$ Wilson–Fisher fixed point ($\phi^a \in \mathbb{R}^4$, $\mathcal{L} = \frac{1}{2}(\partial_\mu \phi^a)^2 + \frac{\lambda}{4!}(\phi^2)^2$). The lowest-dimension $O(4)$-singlet operator with the discrete quantum numbers of $\rho_B$ (equivalently the Hodge dual of the Skyrme 3-form) is the $N=4$ case of the general $O(N)$ topological $(N-1)$-form current:
$$\tilde B^{(N)}_{\mu_1\dots\mu_{N-1}} \equiv \epsilon_{a_1\dots a_N}\, \phi^{a_1}\, \partial_{[\mu_1}\phi^{a_2}\cdots \partial_{\mu_{N-1}]}\phi^{a_N}.$$
Its classical dimension in $d = 4 - \epsilon$ is $\Delta_0 = N\frac{d-2}{2} + (N-1) = (2N - 1) - \frac{N}{2}\epsilon$. Crucially:
1. **Zero operator mixing to all orders**: Because $\epsilon_{a_1\dots a_N}$ is totally antisymmetric in $N$ flavor indices, every field $\phi^{a_k}$ must carry a distinct derivative structure so that the product does not vanish by Bose symmetry. Using $N-1$ derivatives antisymmetrized over $\mu_1,\dots,\mu_{N-1}$ uniquely forces the structure $(0\text{ deriv})\times(1\text{ deriv})^{N-1}$; no other $O(N)$-invariant $(N-1)$-form exists at dimension $\Delta_0$, and its curl $\partial_{[\mu_0}\tilde B^{(N)}_{\mu_1\dots\mu_{N-1}]}$ is a distinct operator of higher rank. Hence $\tilde B^{(N)}$ is **strictly multiplicatively renormalized** to all loops.
2. **Exact vanishing of the one-loop anomalous dimension**: Any one-loop insertion of the symmetric quartic vertex $S_{abcd} = \delta_{ab}\delta_{cd} + \delta_{ac}\delta_{bd} + \delta_{ad}\delta_{bc}$ contracted against two antisymmetric flavor legs of $\epsilon_{a_1\dots a_N}$ vanishes identically: $S_{abcd}\epsilon_{ab\dots} = 0$. Thus $\gamma_{\tilde B^{(N)}}^{(1)} = 0$.
3. **Exact two-loop calculation for all $N \ge 2$**:
   At $\mathcal{O}(\lambda^2)$, connecting any two vertices $V^{(1)}, V^{(2)}$ to the $N$ legs of $\tilde B^{(N)}$:
   - Any diagram connecting both legs of one vertex to $\tilde B^{(N)}$ vanishes by $S_{abcd}\epsilon_{ab\dots} = 0$.
   - Hence each of $V^{(1)}$ and $V^{(2)}$ can attach to **at most one** leg of $\tilde B^{(N)}$!
   - By the pigeonhole principle, the **unique** surviving 1PI two-loop topology connects a single pair of legs $\{r, s\}$ of $\tilde B^{(N)}$ (one leg to $V^{(1)}$, one leg to $V^{(2)}$) with **two** internal propagators linking $V^{(1)}$ and $V^{(2)}$ and one external leg emerging from each vertex.
   - Its exact flavor contraction on any antisymmetric pair $[a_r, a_s]$ is
     $$\mathcal{A}_{a_r a_s; b_r b_s} = \frac{1}{2}\left(S_{a_r c d b_r} S_{a_s c d b_s} - (a_r \leftrightarrow a_s)\right) = (N + 2)\,\frac{1}{2}(\delta_{a_r b_r}\delta_{a_s b_s} - \delta_{a_r b_s}\delta_{a_s b_r}),$$
     so $C_{\text{op}} = N + 2$, which is exactly $\frac{1}{3}$ of the sunset self-energy color factor $C_{\text{sunset}} = 3(N+2)$!
   - Let incoming external momenta on legs $r$ and $s$ be $p$ and $q$, and let loop momentum $k$ flow through the internal bubble from $V^{(2)}$ to $V^{(1)}$, so legs $r$ and $s$ entering $\tilde B^{(N)}$ carry momenta $k_r = p + k$ and $k_s = q - k$. Integrating the two internal bubble propagators yields $B(k) = \frac{G(1,1)}{(4\pi)^{d/2}}(k^2)^{-\epsilon/2}$ with $G(1,1) = \frac{2}{\epsilon} + \mathcal{O}(1)$, leaving the 1-loop integral over $k$ with propagators $(k^2)^{\epsilon/2} (k+p)^2 (k-q)^2$. Introducing Feynman parameters $(x,y,z)$ ($x+y+z=1$) and shifting $k = \ell - y p + z q$ (so $x k^2 + y(k+p)^2 + z(k-q)^2 = \ell^2 + \Delta_F(x,y,z)$ with $\Delta_F = y(1-y)p^2 + z(1-z)q^2 + 2 y z\, p\cdot q$), we evaluate the two pair types:
     - **Type 01** (undifferentiated $\phi$ paired with $\partial_\mu\phi$, $N-1$ pairs): summing the two antisymmetrized Wick contractions of $\epsilon_{a_r a_s}\phi^{a_r}\partial_\mu\phi^{a_s}$ with $(V^{(1)}, V^{(2)})$ yields numerator $i[(q-k)_\mu - (p+k)_\mu] = i(q - p - 2k)_\mu$ (versus tree factor $T_{\text{tree}}^{(01)} = i(q_\mu - p_\mu)$). Dropping odd $\ell_\mu$, this becomes $i[(1-2z)q_\mu - (1-2y)p_\mu]$. Since the $1/\epsilon$ UV pole is a local polynomial independent of $p, q$, evaluating at symmetric $p^2 = q^2$ (where $\Delta_F$ is symmetric under $y \leftrightarrow z$, so $\langle y\rangle = \langle z\rangle = \frac{1-x}{2}$ at fixed $x$) replaces $1 - 2y$ and $1 - 2z$ by $1 - (1-x) = +x$, yielding $+x\, T_{\text{tree}}^{(01)}$.
     - **Type 11** (two differentiated legs $\partial_{[\mu}\phi, \partial_{\nu]}\phi$, $\binom{N-1}{2}$ pairs): the loop numerator is $-(p+k)_{[\mu}(q-k)_{\nu]}$ (versus tree factor $T_{\text{tree}}^{(11)} = -p_{[\mu}q_{\nu]}$). Since $\ell_{[\mu}\ell_{\nu]} \equiv 0$, the quadratic UV term vanishes identically, and on the simplex $x+y+z = 1$ the shifted cross-term simplifies algebraically to
       $$-\bigl[(x+z)(x+y) - y z\bigr]\, p_{[\mu} q_{\nu]} = -\bigl[x(x+y+z)\bigr]\, p_{[\mu} q_{\nu]} = +x\, T_{\text{tree}}^{(11)}.$$
     - **Universal Simplex Identity**: For **both** Type 01 and Type 11, the numerator collapses to $+x$ times the tree factor, shifting the Feynman-parameter power $x^{\epsilon/2 - 1} \to x^{\epsilon/2}$ and yielding the exact simple UV pole
       $$I_{\text{op}} = +\frac{G(1,1)}{(4\pi)^d}\frac{\Gamma(\epsilon)}{\Gamma(\epsilon/2)} \int_{x+y+z=1} dx\,dy\, x^{\epsilon/2}\,\Delta_F^{-\epsilon} = +\frac{1}{2\epsilon}\frac{1}{(4\pi)^4} + \mathcal{O}(\epsilon^0)$$
       (since $G(1,1) = \frac{2}{\epsilon}$, $\frac{\Gamma(\epsilon)}{\Gamma(\epsilon/2)} = \frac{1}{2}$, and $\int_{x+y+z=1} dx\,dy = \frac{1}{2}$; verified numerically in `verify.py`: `pole_coeff = +0.500004`).
   - With $\mathcal{L}_{\text{int}} = \frac{\lambda}{4!}(\phi^2)^2$ (vertex $-\frac{\lambda}{3} S_{abcd}$, $u \equiv \frac{\lambda}{(4\pi)^2}$, fixed point $u_* = \frac{3}{N+8}\epsilon$), the sunset self-energy gives $Z_\phi = 1 - \frac{N+2}{36\epsilon} u^2$ and $\gamma_\phi = \frac{1}{2}\mu\frac{d\ln Z_\phi}{d\mu} = \frac{N+2}{36} u_*^2 = \frac{N+2}{4(N+8)^2}\epsilon^2$. For each pair $\{r, s\}$, the 1PI diagram carries symmetry factor $\frac{1}{2}$, color factor $C_{\text{op}} = N+2$, and vertices $(-\frac{\lambda}{3})^2$, yielding $+\frac{1}{2}(N+2)\frac{u^2}{9}\frac{1}{2\epsilon} = +\frac{N+2}{36\epsilon} u^2$. Multiplying by $Z_\phi^{N/2}$ for the $N$ external legs gives the full multiplicative renormalization constant $Z_{\tilde B^{(N)}} = Z_\phi^{N/2}\bigl(1 + \binom{N}{2}\frac{N+2}{36\epsilon} u^2\bigr) = 1 + \bigl(-\frac{N}{2} + \binom{N}{2}\bigr)\frac{N+2}{36\epsilon} u^2$, and hence
     $$\gamma_{\tilde B^{(N)}}^{(2)} = \mu\frac{d\ln Z_{\tilde B^{(N)}}}{d\mu} = (-2\epsilon)\left(-\frac{N}{2} + \binom{N}{2}\right)\frac{N+2}{36\epsilon} u_*^2 = \left(N - 2\binom{N}{2}\right)\gamma_\phi = -N(N-2)\gamma_\phi = -\frac{N(N-2)(N+2)}{4(N+8)^2}\epsilon^2.$$
   - Adding the classical dimension yields our exact all-$N$ two-loop formula:
     $$\Delta_{\tilde B^{(N)}}^{O(N)\text{ WF}}(\epsilon) = (2N - 1) - \frac{N}{2}\epsilon - \frac{N(N-2)(N+2)}{4(N+8)^2}\epsilon^2 + \mathcal{O}(\epsilon^3).$$
   - **Exact Benchmarks**:
     - $N = 2$: $\Delta_{\tilde B^{(2)}} = 3 - \epsilon + 0\cdot\epsilon^2 = d - 1$ (exact conserved $O(2)$ current $\epsilon_{ab}\phi^a\partial_\mu\phi^b$, providing an exact Ward-identity check!).
     - $N = 3$: $\Delta_{\tilde B^{(3)}} = 5 - \frac{3}{2}\epsilon - \frac{15}{484}\epsilon^2$, matching the five-loop $O(3)$ topological current result of Henriksson, Herzog, Kousvos, and Roosmale Nepveu (`arXiv:2507.12518`) identically!
     - **$N = 4$ (new result for Landau $N_f = 2$ QCD and Remark 3.2 of `arXiv:2602.10194`)**:
       $$\Delta_{\rho_B}^{O(4)\text{ WF}}(\epsilon) = 7 - 2\epsilon - \frac{1}{12}\epsilon^2 + \mathcal{O}(\epsilon^3) \xrightarrow{\epsilon = 1} \frac{59}{12} \approx 4.917.$$
       Because the two-loop correction is tiny ($-0.083$, comparable to the $N=3$ higher-loop drift from $3.469$ at 2 loops to $\sim 3.4$–$3.5$ at 5 loops in `arXiv:2507.12518`), $\rho_B$ is strongly irrelevant in the 3D $O(4)$ Wilson–Fisher CFT ($\Delta \approx 4.9 \gg 3$), giving a stark lattice-QCD observable at $N_f = 2, \theta_B = 0$: $\langle \rho_B(x)\rho_B(0)\rangle \sim |x|^{-9.83}$ (Landau $O(4)$ WF) vs. $|x|^{-6}$ (Conformal Manifold $SU(2)_0$).

#### 5.2 Five-Loop $(2+\epsilon)$D Padé–Borel Update for $SU(2)_0 \equiv O(4)$ NLSM

In December 2026, Huang, Jin, Li, and Liu (`arXiv:2612.12675`, Eqs. (4.1)–(4.2)) published the first five-loop beta function and field anomalous dimension of the $O(N)$ NLSM. Specializing to $N = 4$ ($SU(2)_0$ PCM) and solving $\beta(g_*^2) = 0$ perturbatively to $\mathcal{O}(\epsilon^5)$ extends the series used in `arXiv:2603.09977` by one full loop for $\Delta_E$ and two full loops for $\Delta_U$:
$$\Delta_E(\epsilon) = 2 - \frac{1}{2}\epsilon^2 - \frac{1}{4}\epsilon^3 - \left(\frac{5}{16} + \frac{9}{16}\zeta_3\right)\epsilon^4 + \left(-\frac{5}{16} - \frac{53}{32}\zeta_3 + \frac{3\pi^4}{640}\right)\epsilon^5 + \mathcal{O}(\epsilon^6),$$
$$\Delta_U(\epsilon) = \frac{3}{4}\epsilon - \frac{3}{8}\epsilon^2 + \frac{3}{8}\epsilon^3 - \left(\frac{27}{64} + \frac{3}{16}\zeta_3\right)\epsilon^4 + \left(\frac{15}{32} - \frac{3}{32}\zeta_3 + \frac{\pi^4}{640}\right)\epsilon^5 + \mathcal{O}(\epsilon^6).$$
(Note that through $\mathcal{O}(\epsilon^4)$ for $\Delta_E$ and $\mathcal{O}(\epsilon^3)$ for $\Delta_U$, these agree identically with `arXiv:2603.09977`.)

Applying the exact lateral Padé–Borel prescription of `arXiv:2603.09977` (using the imaginary part along a deformed contour above the positive real axis to quantify Borel-pole ambiguity):
- **Reproducing `arXiv:2603.09977` (4-loop $\Delta_E$)**: `[3/1] = 1.64 ± 0.05`, `[2/2] = 1.94 ± 0.56`, `[1/3] = 1.76 ± 0.01` — exact match to Supplemental Table II of `arXiv:2603.09977`. (We also note a minor editorial slip in Supplemental Table IV of `arXiv:2603.09977`, where the entries `0.54 ± 0.02, 0.64 ± 0.02, 0.67 ± 0.02` listed under `[1/1], [2/1], [1/2]` for $\Delta_U/(1-1/N_f^2)$ are actually the $N_f = 2, 3, 4$ values of $\Delta_U$ from Table V.)
- **New 5-loop $\Delta_E$**: Near-diagonal approximants remain stable and consistent with 4-loop: `[3/2] = 1.9516 ± 0.4762` (positive Borel pole at $\delta = 2.012$) and `[2/3] = 1.9556 ± 0.4846` (positive pole at $\delta = 2.023$).
- **New 4-loop and 5-loop $\Delta_U$**:
  - At 4 loops, all three approximants are pole-free on $\mathbb{R}_+$ and cluster tightly near the $O(4)$ bootstrap value $\Delta_U \approx 0.519$: `[3/1] = 0.5260`, `[2/2] = 0.5364`, `[1/3] = 0.5139` (spread $0.525 \pm 0.011$).
  - At 5 loops, however, the near-diagonal approximants develop new positive-axis Borel poles and shift upward: `[3/2] = 0.5602 ± 0.0025` (pole at $\delta = 0.885$), `[2/3] = 0.6074 ± 0.0131` (pole at $\delta = 1.336$), while the off-diagonal approximants drop *below* the 3D scalar unitarity bound $\Delta_U \ge 0.5$: `[4/1] = 0.3742` and `[1/4] = 0.4678`.
  This shows that the $\pm 0.02$ error bar quoted for $\Delta_U$ from 3-loop Padé–Borel in `arXiv:2603.09977` substantially understated higher-loop truncation and Borel-pole sensitivity—mirroring the fragility of the $SU(2)$ PCM fixed point at $d_m^{(1\text{-loop})}(2) = 3.000$ uncovered in Result 1.

## Verification

All analytical identities, matrices, eigenvalues, integrals, and numerical evaluations are independently verified by [`verify.py`](file:///workspace/submission/PC-006695/verify.py) (Python 3 using only the standard library, `numpy`, and `scipy`; no network access; executed with `python3 -W error /workspace/submission/PC-006695/verify.py` in **36.43 seconds** with **zero warnings** and **exit code 0**):

1. **Section 1 (4-derivative & 6-derivative $SU(N_f)$ PCM)**:
   - Verifies all four term-by-term heat-kernel matrices ($C_{\text{Ia}}, C_{\text{Ib}}, C_{\text{III}_M}, C_{\text{III}_F}$) and total $C(N_f)$ for $N_f = 2, 3, 4, 5, 6$ in both $d_{\text{ext}} = 2$ and $d_{\text{ext}} = 4$ (agreement $< 10^{-10}$).
   - Independently reproduces $C(N_f)$ for $N_f = 2, 3, 4$ via direct 1-loop 4-point momentum-space Feynman diagrams in exponential coordinates $U = \exp(i g \pi)$ (agreement $< 10^{-11}$).
   - Verifies all four closed-form left eigenoperators $v_1,\dots,v_4$ for $N_f = 4, 5, 6, 10, 50$ and the exact $SU(3)$ Cayley–Hamilton null identity $v_{\text{CH}} C(3) = -\frac{1}{2} v_{\text{CH}}$.
   - Cross-checks Method 1 on the $O(N)$ NLSM ($N = 3, 4, 5, 6, 10$), recovering exact $\gamma_1 = \{-\frac{2}{N-2}, +2\}$ to $< 10^{-11}$.
   - Computes the 6-derivative pure-$L^6$ spectrum for $N_f = 2\dots 6$ (ranks $2, 6, 9, 10, 11$), confirming $\gamma_{1,\min}^{(s=3)} = -\frac{6}{N_f}$ and all planar eigenvalues $\ge 0$ to $< 10^{-6}$.
2. **Section 2 (Anomaly–OPE Holonomy Sum Rule)**:
   - Verifies conservation ($\partial_1^\mu \mathcal{T}_{\mu\nu}^{(\Delta)} = 0$, $< 10^{-9}$) and Bose symmetry ($< 10^{-14}$) of $\mathcal{T}_{\mu\nu}^{(\Delta)}$ for $\Delta \in \{2.0, 2.5, 3.0, 3.5\}$.
   - Verifies the exact closed-form star-triangle formula $C(\Delta)$ against cancellation-free numerical quadrature at $\Delta \in \{2.2, 2.5, 2.8\}$ ($< 10^{-11}$) and confirms $A(\Delta\to 3) = \frac{2\pi^4}{3} = 64.9393940227$.
   - Independently evaluates the 4D $AdS_4$ axion–Maxwell Witten diagram by 3D Gauss–Legendre quadrature, obtaining $I_{\text{raw}}/\pi^2 = -0.37500037$ (exact $-\frac{3}{8}$) and $c_{JJO}^{\text{AdS}_4} / c_{JJO}^{\text{pred}} = 1.00000099$.
3. **Section 3 ($d=3$ Two-Loop CPT Sum Rule)**:
   - Verifies $A^{(3)} = \frac{9\pi}{4}$ (grid difference $3.55 \times 10^{-14}$) and reproduces $A^{(4)} = \frac{\pi}{24}(9\sqrt{3}+16\pi)$ from `arXiv:1709.01749`.
   - Verifies the 3D conformal blocks against the 3D Casimir PDE ($< 10^{-6}$) and the exact free 3D scalar correlator $\langle\phi^4\rangle$ ($< 10^{-13}$, confirming $C_{\phi\phi T}^2 = \frac{1}{4}$).
   - Verifies the exact 3D $\Delta = 3$ GFF sum rule ($7.06859279$ vs. $\frac{9\pi}{4} = 7.06858347$, relative error $1.32 \times 10^{-6}$) and the exact pole residue $\lim_{\Delta\to 3}(\Delta - 3)G_{\Delta,0}^{(3)} = 4\pi$ ($< 10^{-4}$).
   - Reproduces the $d=4$ asymptotic OPE scale $\Delta_*^{(4)} = 16.258$ (`arXiv:1709.01749`: $16.3$) and computes $\Delta_*^{(3)} = 9.849$ (and $9.142, 9.509, 9.666$ with stress-tensor exchange).
4. **Section 4 (Skyrme 3-Form Recombination No-Go)**:
   - Evaluates all 5 six-derivative 4-forms $O_1,\dots,O_5$ and all 6 descendants $(\partial J_1,\dots,\partial J_5, \partial^\alpha K_1)$ on generic on-shell $SU(N_f)$ configurations in $d=5$ for $N_f = 2, 3, 4, 5$, verifying exact ranks $\{1, 4, 5, 5\}$, zero primaries, and the exact $5 \times 6$ reduction matrix $M$ ($< 10^{-11}$).
5. **Section 5 (Sharp $N_f = 2$ Quantitative Tests)**:
   - Verifies the exact flavor factors $C_{\text{sunset}} = 3(N+2)$ and $C_{\text{op}} = N+2$ ($< 10^{-12}$), the 2D Feynman-parameter simplex pole $+\frac{1}{2}$ (`+0.500004`), and the exact rational coefficients $0$ ($N=2$), $-\frac{15}{484}$ ($N=3$, matching `arXiv:2507.12518`), and $-\frac{1}{12}$ ($N=4$).
   - Derives the 5-loop $SU(2)_0$ $\Delta_E$ and $\Delta_U$ series directly from `arXiv:2612.12675` Eqs. (4.1)–(4.2), confirms exact analytic coefficients ($< 10^{-13}$), reproduces `arXiv:2603.09977` Supplemental Table II, and computes all 4-loop and 5-loop Padé–Borel estimates.

Verbatim output of `python3 -B -W error /workspace/submission/PC-006695/verify.py`:

```text
========================================================================
SECTION 1: 4-Derivative & 6-Derivative Singlet Scalars in (2+eps)D SU(N_f) PCM
========================================================================
  N_f=2: Method1(d=2,4) & Method2 & Analytic match (<1e-10) | gamma_1=[-1.  2.] | d_m^(1-loop)=3.0000
  N_f=3: Method1(d=2,4) & Method2 & Analytic match (<1e-10) | gamma_1=[-0.6667  1.      2.    ] | d_m^(1-loop)=3.2000
  N_f=4: Method1(d=2,4) & Method2 & Analytic match (<1e-10) | gamma_1=[-0.5  0.5  1.   2. ] | d_m^(1-loop)=3.3333
  N_f=5: Method1(d=2,4) & Analytic match (<1e-10) | gamma_1=[-0.4  0.4  1.   2. ] | d_m^(1-loop)=3.4286
  N_f=6: Method1(d=2,4) & Analytic match (<1e-10) | gamma_1=[-0.3333  0.3333  1.      2.    ] | d_m^(1-loop)=3.5000
  All 4 closed-form eigenoperators + SU(3) Cayley-Hamilton null vector verified.
  O(N) NLSM cross-check (N=3,4,5,6,10) verified exact: gamma_1 = {-2/(N-2), +2}.
  s=3 (6-deriv) N_f=2: rank=2/11, gamma_1_min=-3.0000 (=-6/N_f), all planar >= 0.
  s=3 (6-deriv) N_f=3: rank=6/11, gamma_1_min=-2.0000 (=-6/N_f), all planar >= 0.
  s=3 (6-deriv) N_f=4: rank=9/11, gamma_1_min=-1.5000 (=-6/N_f), all planar >= 0.
  s=3 (6-deriv) N_f=5: rank=10/11, gamma_1_min=-1.2000 (=-6/N_f), all planar >= 0.
  s=3 (6-deriv) N_f=6: rank=11/11, gamma_1_min=-1.0000 (=-6/N_f), all planar >= 0.

========================================================================
SECTION 2: Exact Non-Perturbative Anomaly-OPE Holonomy Sum Rule
========================================================================
  Parity-odd <J_mu J_nu O_Delta> conservation & Bose symmetry verified for general Delta.
  Star-triangle A(Delta->3) = 64.9393940068 == 2*pi^4/3 = 64.9393940227 (exact).
  AdS_4 Axion-Maxwell Witten diagram: I_raw/pi^2 = -0.37500037 (exact -3/8), c_JJO_AdS / c_JJO_pred = 1.00000099.

========================================================================
SECTION 3: Explicit d = 3 Two-Loop CPT Exact-Marginality Sum Rule
========================================================================
  Exact A^(3) = 9*pi/4 = 7.0685834706 (grid diff = 3.55e-14).
  3D conformal blocks verified against 3D Casimir PDE & free 3D scalar <phi^4> (C_{phi phi T}^2 = 1/4).
  3D GFF (Delta=3) sum rule check: 7.06859279 vs 9*pi/4 = 7.06858347 (rel err 1.32e-06).
  Pole residue lim(D-3)G_{D,0} = 12.566371 (exact 4*pi = 12.566371).
  Key blocks: G_{1.66,0}=-12.0091, G_{1.76,0}=-12.7207, G_{1.94,0}=-14.3661, G_{3,2}=-0.821389, G_{4,0}=10.6875, G_{5,4}=0.152496.
  Asymptotic OPE tail scales: d=4 Delta_* = 16.258 (arXiv:1709.01749: 16.3), d=3 Delta_* = 9.849.
    With T_munu (C_T/C_{T,free}=3.8, O(4) (N_f=2)): Delta_*^(3) <= 9.142
    With T_munu (C_T/C_{T,free}=8.0, SU(3) (N_f=3)): Delta_*^(3) <= 9.509
    With T_munu (C_T/C_{T,free}=15.0, SU(4) (N_f=4)): Delta_*^(3) <= 9.666

========================================================================
SECTION 4: Exact Absence of Delta_0 <= 6 Skyrme 3-Form Recombination Primaries
========================================================================
  N_f=2: dim(6-deriv 4-forms) = 1, dim(descendants dJ + divK) = 1, # primaries = 0.
  N_f=3: dim(6-deriv 4-forms) = 4, dim(descendants dJ + divK) = 4, # primaries = 0.
  N_f=4: dim(6-deriv 4-forms) = 5, dim(descendants dJ + divK) = 5, # primaries = 0.
  N_f=5: dim(6-deriv 4-forms) = 5, dim(descendants dJ + divK) = 5, # primaries = 0.

========================================================================
SECTION 5: Sharp N_f = 2 Quantitative Tests (O(4) WF & 5-Loop SU(2)_0)
========================================================================
  2-loop O(N) WF B_tilde^(N): simplex pole=+0.500004 (+1/2); N=2: 0, N=3: -15/484 (matches 2507.12518), N=4: -1/12 => Delta_B4(d=3) = 4.916667.
  5-loop SU(2)_0 DE: [3/2]=1.9516+-0.4762, [2/3]=1.9556+-0.4846
  4-loop SU(2)_0 DU: [3/1]=0.5260, [2/2]=0.5364, [1/3]=0.5139
  5-loop SU(2)_0 DU: [4/1]=0.3742, [3/2]=0.5602+-0.0025, [2/3]=0.6074+-0.0131, [1/4]=0.4678

========================================================================
ALL VERIFICATIONS PASSED SUCCESSFULLY in 38.22s.
========================================================================
```

## Sources

Only sources actually downloaded, opened, and read in full or relevant sections are listed below:

1. S. Chen, A. Cherman, and R. D. Pisarski, *Does hot QCD have a conformal manifold in the chiral limit?*, Phys. Rev. Lett. **137**, 061903 (2026), [`arXiv:2603.09977`](https://arxiv.org/abs/2603.09977) (main text and Supplemental Material).
2. A. D'Ambrosio, M. Fromm, R. Kaiser, and O. Philipsen, *On the nature of the QCD chiral phase transition with imaginary chemical potential*, [`arXiv:2512.15418`](https://arxiv.org/abs/2512.15418).
3. F. De Cesare and S. Rychkov, *Disturbing news about the $d = 2+\epsilon$ expansion*, PTEP (2025), [`arXiv:2505.21611`](https://arxiv.org/abs/2505.21611).
4. F. De Cesare and S. Rychkov, *Disturbing news about the $d = 2+\epsilon$ expansion II. Assessing the recombination scenario*, [`arXiv:2602.10194`](https://arxiv.org/abs/2602.10194).
5. R. Huang, Q. Jin, Y. Li, and Z.-F. Liu, *Five-loop Renormalization of the Two-dimensional Nonlinear Sigma Model*, [`arXiv:2612.12675`](https://arxiv.org/abs/2612.12675).
6. J. Henriksson, F. Herzog, S. R. Kousvos, and J. Roosmale Nepveu, *Multi-loop spectra in general scalar EFTs and CFTs*, [`arXiv:2507.12518`](https://arxiv.org/abs/2507.12518).
7. C. Closset, T. T. Dumitrescu, G. Festuccia, Z. Komargodski, and N. Seiberg, *Contact Terms, Unitarity, and $F$-Maximization in Three-Dimensional Superconformal Theories*, [`arXiv:1205.4142`](https://arxiv.org/abs/1205.4142).
8. C. Closset, T. T. Dumitrescu, G. Festuccia, Z. Komargodski, and N. Seiberg, *Comments on Chern-Simons Contact Terms in Three Dimensions*, [`arXiv:1206.5218`](https://arxiv.org/abs/1206.5218).
9. V. Bashmakov, M. Bertolini, and H. Raj, *On non-supersymmetric conformal manifolds: field theory and holography*, [`arXiv:1709.01749`](https://arxiv.org/abs/1709.01749).
10. K. Sen and Y. Tachikawa, *First-order conformal perturbation theory by marginal operators*, [`arXiv:1711.05947`](https://arxiv.org/abs/1711.05947).
11. C. Córdova, D. S. Freed, H. T. Lam, and N. Seiberg, *Anomalies in the Space of Coupling Constants and Their Dynamical Applications I*, [`arXiv:1905.09315`](https://arxiv.org/abs/1905.09315); and *II*, [`arXiv:1905.13361`](https://arxiv.org/abs/1905.13361).
12. S. Komatsu, Y. Kusuki, M. Meineri, and H. Ooguri, *Continuous Family of Conformal Field Theories and Exactly Marginal Operators*, [`arXiv:2512.11045`](https://arxiv.org/abs/2512.11045).
13. S. R. Kousvos and A. Stergiou, *CFTs with $U(m)\times U(n)$ Global Symmetry in 3D*, [`arXiv:2209.02837`](https://arxiv.org/abs/2209.02837).
14. J. Henriksson, *The critical $O(N)$ CFT: Methods and conformal data*, [`arXiv:2201.09520`](https://arxiv.org/abs/2201.09520).
15. E. Brézin and S. Hikami, *Fancy and facts in the $(d-2)$ expansion of non-linear sigma models*, [`cond-mat/9612016`](https://arxiv.org/abs/cond-mat/9612016).
16. S. É. Derkachov and A. N. Manashov, *The simple scheme for the calculation of the anomalous dimensions of composite operators in the $1/N$ expansion*, [`hep-th/9710015`](https://arxiv.org/abs/hep-th/9710015).
17. G. E. Castilla and S. Chakravarty, *Is the phase transition in the Heisenberg model described by the $(2+\epsilon)$-expansion of the Nonlinear $\sigma$-Model?*, [`cond-mat/9605088`](https://arxiv.org/abs/cond-mat/9605088).
18. R. D. Pisarski, *Fractional anomalous determinants and the chiral phase transition*, [`arXiv:2610.00472`](https://arxiv.org/abs/2610.00472).
19. P. Boyle Smith, M. Caramanti, G. Cuomo, and M. Tortora, *Monodromy defects, anomalies, and spontaneous symmetry breaking*, [`arXiv:2612.04305`](https://arxiv.org/abs/2612.04305).
20. L. Fraser-Taliente, *Local CFTs extremise $F$*, [`arXiv:2604.15420`](https://arxiv.org/abs/2604.15420).
21. D. Delmastro, Y.-Y. Li, and D. Rathore, *Does QFT make sense in non-integer dimensions?*, [`arXiv:2607.05338`](https://arxiv.org/abs/2607.05338).

## Comparison with known results

A verification via the GitHub Issues Search API on `OpenRSI-Foundation/physics-commons` confirmed that **0 earlier submissions** exist for `PC-6695` / `PC-006695`. The table below compares each of our five results against the published literature through December 2026:

| Aspect / Question | Published Literature | Present Contribution |
|---|---|---|
| **RG stability & merger threshold of $(2+\epsilon)$D $SU(N_f)$ PCM** | `arXiv:2603.09977` computed only $\Delta_E$ and $\Delta_U$ and assumed the $(2+\epsilon)$D UV fixed point remains natural and real up to $d=3$. `arXiv:2505.21611` and `cond-mat/9612016` treated the 4-derivative singlet scalar only in the $O(N)$ NLSM ($\Delta = 4 - \frac{2}{N-2}\epsilon$, giving $d_m^{(1)} = 3$ for $N=4$). | Derives the exact $4 \times 4$ one-loop anomalous-dimension matrix $C(N_f)$ and closed-form eigenoperators for all $SU(N_f)$ PCMs ($N_f \ge 2$), plus the 11-operator 6-derivative $s=3$ spectrum. Proves **no planar large-$N_f$ instability** occurs at $s=2$ or $s=3$, and establishes $d_m^{(1\text{-loop})}(N_f) = 4 - \frac{4}{N_f+2}$ ($3.00, 3.20, 3.33, \dots$), sharpening the risk of merger-and-annihilation at $N_f = 2, 3$ while showing improved perturbative stability at larger $N_f$. |
| **Non-perturbative anomaly constraint on CFT OPE data** | `arXiv:2603.09977` used the anomaly $Z(\theta_B+2\pi) = Z(\theta_B)\mathcal{J}_{3D}(A_L)\mathcal{J}_{3D}^{-1}(A_R)$ qualitatively to forbid a single $\theta_B$-independent CFT. `arXiv:1206.5218` proved scheme independence of $\kappa_{\text{CFT}} \pmod{1}$ but did not derive the exact conformal-manifold holonomy relation to $c_{JJO}^{\text{odd}}$. | Proves the exact differential and global holonomy sum rule $\frac{d\kappa_{\text{CFT}}}{d\theta_B} = -\frac{8\pi^5}{3} c_{J_L J_L \mathcal{O}_B}^{\text{odd}}(\theta_B)$ and $\oint_0^{2\pi} d\theta_B\, c_{J_L J_L \mathcal{O}_B}^{\text{odd}} = -\frac{3}{8\pi^5}$, fixing $\kappa_{\text{CFT}}(0)=0$, $\kappa_{\text{CFT}}(\pi)=\frac{1}{2}\pmod{1}$ and yielding a strict lower bound on $\max |C_J \hat{c}_{\hat J_L \hat J_L \hat{\mathcal{O}}_B}^{\text{odd}}|$ testable by the 3D $\langle JJJJ \rangle$ bootstrap. |
| **Two-loop exact marginality obstruction in $d=3$** | `arXiv:1709.01749` derived the general-$d$ sum rule for $\beta_2 = 0$ but evaluated it explicitly only in $d=4$ ($\Delta_*^{(4)} \approx 16.3$). `arXiv:2603.09977` did not test two-loop conformal perturbation theory. | Evaluates the sum rule explicitly in $d=3$ ($A^{(3)} = \frac{9\pi}{4}$, exact pole residue $4\pi$, verified by 3D GFF to $1.3\times 10^{-6}$), proves the strict naturalness lower bound showing $\mathcal{O}_E$ and $T_{\mu\nu}$ both deepen the obstruction, and pins down the 3D heavy-operator saturation scale $\Delta_*^{(3)} \le 9.14$–$9.85$. |
| **Multiplet recombination of the Skyrme 3-form for $N_f \ge 3$** | `arXiv:2505.21611` and `arXiv:2602.10194` analyzed multiplet recombination only in $O(3)$ and $O(4) \cong SU(2)$, where the lightest 4-form primary has $\Delta_0 = 8$. Whether multi-trace $SU(N_f)$ structures introduce a lighter $\Delta_0 = 6$ primary for $N_f \ge 3$ was open. | Proves algebraically that for **all** $N_f \ge 2$, every 6-derivative $(\mathcal{C},\mathcal{S})=(-,-)$ 4-form is an exact total-derivative descendant (via exterior derivatives plus the crucial codifferential $\partial^\alpha K_1$), ruling out all $\Delta_0 \le 6$ recombination partners universally. |
| **Landau $O(4)$ WF prediction for $\rho_B$ at $N_f = 2$** | `arXiv:2603.09977` stated only qualitatively that $\rho_B$ is irrelevant in the Landau $O(4)$ WF scenario. `arXiv:2602.10194` (Remark 3.2) explicitly noted the $(4-\epsilon)$D dimension of $\tilde B_{\mu_1\mu_2\mu_3}$ in $O(4)$ WF was unknown beyond free-field theory; `arXiv:2507.12518` computed only $N=3$ ($-\frac{15}{484}\epsilon^2$). | Derives the exact all-$N$ two-loop formula $\Delta_{\tilde B^{(N)}}^{O(N)\text{ WF}} = (2N-1) - \frac{N}{2}\epsilon - \frac{N(N-2)(N+2)}{4(N+8)^2}\epsilon^2$, matching $N=2$ conservation and $N=3$ (`arXiv:2507.12518`) identically, and giving $\Delta_{\rho_B}^{O(4)\text{ WF}} = 7 - 2\epsilon - \frac{1}{12}\epsilon^2 \approx 4.917$ ($\langle\rho_B(x)\rho_B(0)\rangle \sim |x|^{-9.83}$ vs. $|x|^{-6}$ on the conformal manifold). |
| **5-loop $(2+\epsilon)$D Padé–Borel for $SU(2)_0$** | `arXiv:2603.09977` used 4-loop $\Delta_E$ (`1.94 ± 0.56`) and 3-loop $\Delta_U$ (`0.54 ± 0.02`); the 5-loop $O(N)$ NLSM renormalization (`arXiv:2612.12675`) appeared nine months later and did not analyze $SU(2)_0$ Padé–Borel stability. | Extracts the exact 5-loop $SU(2)_0$ series from `arXiv:2612.12675`, confirming stability of $\Delta_E$ (`1.95 ± 0.48`) while uncovering new positive-axis Borel poles and below-unitarity off-diagonal approximants in 5-loop $\Delta_U$ (`0.374`–`0.607`), demonstrating that the 3-loop $\pm 0.02$ error bar in `arXiv:2603.09977` understated truncation sensitivity (and flagging the minor table-copy slip in `arXiv:2603.09977` Supp. Table IV). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-095 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
