# PC-6239: Inevitability of perturbative ultraviolet divergences in all point-like supergravity theories

## Result

We establish the **exact two-loop ultraviolet (UV) divergence of the four-graviton scattering amplitude in $D = 6 - 2\epsilon$ for chiral six-dimensional $\mathcal{N}=(2,0)$ supergravity coupled to $n_T$ self-dual tensor multiplets**, proving that the two-loop four-graviton-multiplet amplitude is **UV-finite at the unique gravitational-anomaly-free point $n_T = 21$** (the low-energy limit of Type IIB string theory on $K3$), in sharp contrast to non-chiral six-dimensional $\mathcal{N}=(1,1)$ supergravity at its one-loop-finite $K3$ point $n_V = 20$. We simultaneously prove by 6D $SU^*(4)$ invariant theory that **no local 10-derivative ($D^2 R^4$) 6D $\mathcal{N}=(2,0)$-supersymmetric four-graviton supervertex exists**, explaining both the exact two-loop cancellation at $n_T = 21$ and the anomaly-driven, evanescent-scheme-dependent structure of the UV pole for $n_T \neq 21$.

Specifically, using the color-dual two-loop four-point $\mathcal{N}=(1,0)$ SQCD numerators of Johansson, Kälin, and Mogull (`arXiv:1706.09381`, both independent BCJ representations `solMHV1` and `solMHV2`, as well as `solAllChiral`) in $D = 6 - 2\epsilon$ via the $\mathcal{N}=(1,0) \otimes \mathcal{N}=(1,0)$ double copy with hypermultiplet-loop weight $w = n_T - 1$, and performing exact rational vacuum expansion, Davydychev–Tausk integration-by-parts (IBP) reduction, and Marcus–Sagnotti one-loop subdivergence subtraction $S[\mathcal{I}]$:

1. **Exact Two-Loop Four-Graviton MHV UV Divergence in 6D $\mathcal{N}=(2,0)$ + $n_T$ Tensor Multiplets:**
   For four external gravitons in 4D MHV kinematics $(1^{--}, 2^{--}, 3^{++}, 4^{++})$ (with overall normalization matching `arXiv:1209.2472` Eq. (4.18) up to the sign convention of `arXiv:1706.09381`), all nonlocal $\ln(m^2)/\epsilon$ and $\gamma_E/\epsilon$ terms cancel identically diagram by diagram and in the $S_4$-summed total for all $n_T$. The $1/\epsilon^2$ pole vanishes identically for **all** $n_T$ (matching the one-loop finiteness of $4H$ and $2H2T$ amplitudes for all $n_T$ in `arXiv:2510.24558`), while the two-loop $1/\epsilon$ pole is:
   $$\mathcal{M}^{(2)}_{(2,0)}(1^{--}, 2^{--}, 3^{++}, 4^{++})\Big|_{D=6\,\text{div.}}^{\text{CDR}} = \frac{i}{(4\pi)^6}\left(\frac{\kappa}{2}\right)^6 s\,\langle 12\rangle^4[34]^4 \left[\,0\cdot\frac{1}{\epsilon^2} + \frac{(21 - n_T)(n_T + 19)}{576\,\epsilon}\right],$$
   in Conventional Dimensional Regularization (CDR, extra-dimensional metric trace $D_e = 2 - 2\epsilon$ throughout), and
   $$\mathcal{M}^{(2)}_{(2,0)}(1^{--}, 2^{--}, 3^{++}, 4^{++})\Big|_{D=6\,\text{div.}}^{\text{HV}} = \frac{i}{(4\pi)^6}\left(\frac{\kappa}{2}\right)^6 s\,\langle 12\rangle^4[34]^4 \left[\,0\cdot\frac{1}{\epsilon^2} + \frac{(21 - n_T)(n_T + 39)}{1152\,\epsilon}\right],$$
   in the 't Hooft–Veltman (HV) chiral Levi-Civita scheme where $\epsilon(\mu_1,\mu_2)^2 = \mu_{11}^{(2)}\mu_{22}^{(2)} - (\mu_{12}^{(2)})^2$ is restricted to the physical $D_2 = 2$ extra dimensions. Both `solMHV1` and `solMHV2` produce completely distinct individual BoxBox and BoxBoxNP rational coefficients yet yield these identical total polynomials in $n_T$ at independent kinematic points $(s, t) = (2, 3)$ and $(5, 7)$.

2. **Exact Two-Loop UV Finiteness and Complete Evanescent-Scheme Independence at $n_T = 21$:**
   Under an arbitrary $\mathcal{O}(\epsilon)$ linear evanescent deformation of the 2D extra-dimensional Levi-Civita square,
   $$\epsilon(\mu_1, \mu_2)^2 \;\longrightarrow\; (1 + \alpha\epsilon)\,\mu_{11}\mu_{22} - (1 + \beta\epsilon)\,\mu_{12}^2 \qquad (\alpha, \beta \in \mathbb{C}),$$
   the $1/\epsilon$ pole of the chiral piece $\Delta\mathcal{M}^{(2)}_{\text{chiral}} = \frac{1}{2}(\mathcal{M}^{(2)}_{(1,1)} - \mathcal{M}^{(2)}_{(2,0)})$ shifts by $-\frac{(2\alpha - \beta)(n_T - 1)(21 - n_T)}{1152\,\epsilon}$, so the two-loop 6D $(2,0)$ divergence $\mathcal{M}^{(2)}_{(2,0)} = A_\Gamma^2 - \Delta\mathcal{M}^{(2)}_{\text{chiral}}$ shifts by
   $$\delta\mathcal{M}^{(2)}_{(2,0)}\Big|_{1/\epsilon} = \frac{i}{(4\pi)^6}\left(\frac{\kappa}{2}\right)^6 s\,\langle 12\rangle^4[34]^4 \cdot \left(+\frac{(2\alpha - \beta)(n_T - 1)(21 - n_T)}{1152\,\epsilon}\right)$$
   (while the scheme difference between HV and CDR is $\text{HV} - \text{CDR} = -\frac{(n_T - 1)(21 - n_T)}{1152\,\epsilon}$). Every such evanescent shift **vanishes identically at $n_T = 21$ ($w = 20$) for all $\alpha, \beta \in \mathbb{C}$**. At $n_T = 21$, the non-chiral sector ($A_\Gamma^2$) and the chiral Levi-Civita sector ($\epsilon(\mu_1,\mu_2)^2 C_\Gamma^2$) are individually UV-divergent and scheme-independent:
   $$\mathcal{M}^{(2)}_{(1,1)}(n_V = 20)\Big|_{1/\epsilon} = +\frac{5}{18}, \qquad \Delta\mathcal{M}^{(2)}_{\text{chiral}}(w = 20)\Big|_{1/\epsilon} = \frac{11}{18} - \frac{17}{36} = +\frac{5}{36},$$
   so that flipping the sign of $\epsilon(\mu_1,\mu_2)^2$ from $(1,1)$ to $(2,0)$ produces the exact cancellation
   $$\mathcal{M}^{(2)}_{(2,0)}(n_T = 21)\Big|_{1/\epsilon} = \frac{5}{18} - 2\cdot\frac{5}{36} = 0.$$

3. **All-Chiral Sector Vanishing in 6D $\mathcal{N}=(2,0)$:**
   In the all-chiral sector (`solAllChiral`), every nonzero 6D $(1,0)$ gauge numerator is homogeneous of degree $2$ in the complexified extra-dimensional momenta $m_i = \mu_i^4 + i\mu_i^5$ (and degree $0$ in $\tilde m_i$). While the $(1,1)$ modulus square $|n_\Gamma|^2$ carries $SO(2)_{45}$ charge $0$ and reproduces the exact combination $3\,\mathcal{O}_1 - \frac{3}{2}\,\mathcal{O}_2$ of both $D^2 R^4$ counterterms of `arXiv:1209.2472`, the $(2,0)$ ordinary square $(n_\Gamma)^2$ carries pure $SO(2)_{45}$ charge $+4 \neq 0$ and integrates identically to **zero** for all $n_T$ to all orders in $\epsilon$.

4. **Exact 6D $SU^*(4)$ Non-Existence of a Local 10-Derivative ($D^2 R^4$) 6D $\mathcal{N}=(2,0)$ Four-Graviton Supervertex and Anomaly Interpretation:**
   Every local 6D $\mathcal{N}=(2,0)$ four-graviton superamplitude has the form $\delta^{(8)}(Q)\,M_{\hat a_1\hat b_1;\hat a_2\hat b_2;\hat a_3\hat b_3;\hat a_4\hat b_4}(\tilde\lambda_i, p_i)$, where each external graviton multiplet enters through the symmetric $SU^*(4)$ tensor $H_{i,AB} = \tilde\lambda_{i,A,(\hat a_i}\tilde\lambda_{i,B,\hat b_i)}$. We prove via $SU^*(4)$ invariant theory (independently confirming Lin–Shao–Wang–Yin `arXiv:1508.07305` Table 1) that:
   - At mass dimension 8 ($R^4$): the $S_4$-symmetric space is 1-dimensional, spanned by $T_0 = [1,2,3,4]^2$.
   - At **mass dimension 10 ($D^2 R^4$, two loops in $D=6$)**: all unsymmetrized $SU^*(4)$ contractions of four $H_{i,AB}$ and two momenta $p_k$ form a 2-dimensional space spanned by $\{T_0, T_s\}$ obeying $T_u = -t\,T_0 - T_s$ and $T_t = -u\,T_0 + T_s$, whose **$S_4$-symmetric subspace has exact dimension zero**. On the 4D MHV slice, the 4D-symmetric triplet $(s, u, t)$ on $(1^{--}2^{--}3^{++}4^{++}), (1^{--}3^{--}2^{++}4^{++}), (1^{--}4^{--}2^{++}3^{++})$ has exact obstruction determinant $\det[T_0, T_s, (s,u,t)] = -(s^2 + t^2 + u^2) \neq 0$, proving it cannot lift to any 6D $\mathcal{N}=(2,0)$ supervertex.
   - At mass dimension 12 ($D^4 R^4$) and mass dimension 14 ($D^6 R^4$, three loops in $D=6$): nonvanishing $S_4$-symmetric supervertices $(s^2+t^2+u^2)T_0$ and $(stu)T_0$ exist.

   This resolves a critical subtlety in Kallosh & Tseytlin (`arXiv:2602.01328v4`): while our explicit calculation confirms both their predicted overall factor $(21 - n_T)$ and exact two-loop four-graviton UV finiteness at $n_T = 21$, the $(21 - n_T)$-proportional $s\langle 12\rangle^4[34]^4/\epsilon$ divergence at $n_T \neq 21$ is *not* a 6D $(2,0)$-supersymmetric $D^2 R^4$ counterterm, but rather a direct two-loop dimensional-regularization manifestation of the 6D gravitational anomaly $I_8(n_T) = \frac{21 - n_T}{192}(p_1^2 - 4 p_2)$, which breaks 6D $(2,0)$ symmetry down to the 4D external-subspace $\mathcal{N}=4$ symmetry and introduces evanescent scheme dependence when $n_T \neq 21$. Precisely at $n_T = 21$, anomaly cancellation restores 6D $(2,0)$ invariance, removes all evanescent dependence, and enforces exact two-loop four-graviton UV finiteness. Consequently, the first sectors in anomaly-free 6D $\mathcal{N}=(2,0)$ supergravity with $n_T = 21$ that admit symmetry-allowed local counterterms beyond one loop are **two-loop four-tensor ($D^6 H^4$) and two-graviton-two-tensor ($D^4 R^2 H^2$)**, and **three-loop four-graviton ($D^6 R^4$)**.

## Claim

partial result

## Which open part

Physics Commons problem **PC-006239** asks to settle whether any unitary, interacting, point-particle supergravity theory in $D \ge 4$ spacetime dimensions is perturbatively UV-finite to all loop orders, or whether every theory in the class develops a physical UV divergence at some finite loop order and multiplicity.

Within this problem, a major 2025–2026 candidate emerged in $D = 6$: chiral **6D $\mathcal{N}=(2,0)$ Poincaré supergravity coupled to $n_T = 21$ self-dual tensor multiplets** (the anomaly-free low-energy limit of Type IIB string theory on $K3$). In October 2025, Huang, Johansson, Santagata, and Wen (`arXiv:2510.24558v2`) proved that this theory is unexpectedly UV-finite at one loop for all four-point amplitudes (all divergences scaling as $n_T - 21$), and explicitly left the two-loop UV behavior of 6D $(2,0)$ supergravity as an open problem (*"An analogous analysis of UV divergences in the $(2,0)$ theory has not been performed yet"*). In February 2026, Kallosh and Tseytlin (`arXiv:2602.01328v4`) conjectured from anomaly cancellation in the superconformal formulation ($N_T = 26 = 5 + 21$) that 6D $(2,0)$ supergravity with $n_T = 21$ is UV-finite to all loop orders, explicitly proposing the two-loop four-graviton computation as the immediate test of their conjecture.

Our result settles this specific open two-loop gravitational-sector question:
- **Settled here:** Exact two-loop four-graviton UV divergence in $D = 6 - 2\epsilon$ for 6D $\mathcal{N}=(2,0)$ supergravity coupled to arbitrary $n_T$ tensor multiplets, exact proof of two-loop four-graviton UV finiteness and evanescent-scheme independence at $n_T = 21$ (keeping 6D $(2,0)$ with $n_T = 21$ alive as a UV-finite candidate in $D = 6$ through two loops in the gravitational sector, unlike 6D $(1,1)$ at $n_V = 20$), and exact 6D $SU^*(4)$ proof of the absence of a local 10-derivative ($D^2 R^4$) 6D $(2,0)$ four-graviton counterterm.
- **Remaining open:** Two-loop four-tensor ($4T$, $D^6 H^4$) and mixed two-graviton-two-tensor ($2H2T$, $D^4 R^2 H^2$) amplitudes in 6D $(2,0)$ with $n_T = 21$ (where genuine 10-derivative supervertices do exist), three-loop and higher-loop four-graviton amplitudes ($D^6 R^4$ at $L = 3$), and the full all-orders PC-006239 conjecture across all $D \ge 4$ theories (including $D = 4$ pure $\mathcal{N} = 5$ at $L = 5$ and $\mathcal{N} = 8$ at $L = 7$).

## Derivation

### 1. Six-Dimensional Little-Group State Counting, Double-Copy Prescription, and Gravitational Anomaly

The 6D massless little group is $SU(2)_L \times SU(2)_R$. Denoting irreducible representations by $(2j_L+1, 2j_R+1)_{B/F}$, the chiral $\mathcal{N}=(1,0)$ gauge multiplets (with supercharges in $(2,1)$) and anti-chiral $\mathcal{N}=(0,1)$ multiplets have on-shell state content:
$$\mathcal{V}_{(1,0)} = (2,2)_B \oplus 2(1,2)_F, \qquad \Phi_{(1,0)} = 2(1,1)_B \oplus (2,1)_F,$$
$$\mathcal{V}_{(0,1)} = (2,2)_B \oplus 2(2,1)_F, \qquad \Phi_{(0,1)} = 2(1,1)_B \oplus (1,2)_F.$$
Direct Clebsch–Gordan tensor products (verified symbolically in Suite 1 of `verify.py`) yield:
$$\mathcal{V}_{(1,0)} \otimes \mathcal{V}_{(0,1)} = \mathcal{H}_{(1,1)}, \qquad \Phi_{(1,0)} \otimes \Phi_{(0,1)} = \mathcal{V}_{(1,1)},$$
$$\mathcal{V}_{(1,0)} \otimes \mathcal{V}_{(1,0)} = \mathcal{H}_{(2,0)} \oplus \mathcal{T}_{(2,0)}, \qquad \Phi_{(1,0)} \otimes \Phi_{(1,0)} = \mathcal{T}_{(2,0)},$$
where $\mathcal{H}_{(2,0)} = (3,3)_B \oplus 5(1,3)_B \oplus 4(2,3)_F$ is the 6D $(2,0)$ graviton multiplet ($24B + 24F$) and $\mathcal{T}_{(2,0)} = (3,1)_B \oplus 5(1,1)_B \oplus 4(2,1)_F$ is the self-dual tensor multiplet ($8B + 8F$). Because $\mathcal{V}_{(1,0)} \otimes \mathcal{V}_{(1,0)}$ already contains one tensor multiplet $\mathcal{T}_{(2,0)}$, coupling 6D $(2,0)$ supergravity to $n_T$ tensor multiplets assigns hypermultiplet-loop weight $w = n_T - 1$ per closed matter loop, whereas 6D $(1,1)$ supergravity coupled to $n_V$ vector multiplets assigns $w = n_V = D_s - 6$ (`arXiv:1706.09381` Eqs. (5.20)–(5.28)). Remarkably, the two Type II on $K3$ theories ($n_V = 20$ in $(1,1)$ and $n_T = 21$ in $(2,0)$) share the exact same hyper-loop weight $w = 20$.

The 8-form gravitational anomaly polynomial of 6D $(2,0)$ supergravity with $n_T$ tensor multiplets follows from the $\hat A$-genus and Hirzebruch $L$-genus:
$$I_{1/2} = \frac{7 p_1^2 - 4 p_2}{5760}, \qquad I_{3/2} = \left[\hat A\,(\mathrm{ch}(T) - 1)\right]_8 = \frac{275 p_1^2 - 980 p_2}{5760}, \qquad I_{\text{SD}} = \frac{1}{8} L_2 = \frac{-16 p_1^2 + 112 p_2}{5760},$$
giving $I_8(\mathcal{H}_{(2,0)}) = 2 I_{3/2} - 5 I_{\text{SD}} = \frac{21}{192}(p_1^2 - 4 p_2)$ and $I_8(\mathcal{T}_{(2,0)}) = I_{\text{SD}} - 2 I_{1/2} = -\frac{1}{192}(p_1^2 - 4 p_2)$, so that
$$I_8(n_T) = \frac{21 - n_T}{192}\,(p_1^2 - 4 p_2),$$
which vanishes if and only if $n_T = 21$.

At one loop, the double-copy numerators of `arXiv:2510.24558` yield four-matter UV divergences proportional to $(w - 20)/2$ (vanishing at $n_T = 21$ and $n_V = 20$). For the mixed two-graviton-two-matter amplitude, the 6D Clifford identity $(\Sigma_\mu)^{AB}(\Sigma^\mu)^{CD} \propto \epsilon^{ABCD}$ implies that the symmetrized chiral contraction $[3_{(\hat a_3}|\gamma_\mu|4_{(\hat a_4}][3_{\hat b_3)}|\gamma^\mu|4_{\hat b_4)}] \equiv 0$ identically (verified to $8.57\times 10^{-14}$ on generic 6D kinematics in Suite 1), proving $\mathcal{A}^{\text{1-loop}}_{2H2T}|_{\text{UV}} \equiv 0$ for all $n_T$, whereas $\mathcal{A}^{\text{1-loop}}_{2H2V}|_{\text{UV}} \propto (n_V - 20)$ in $(1,1)$. Since four-graviton amplitudes are one-loop finite in both theories, a four-graviton two-loop amplitude in 6D $(2,0)$ has **no physical one-loop subdivergences for any $n_T$** (predicting $1/\epsilon^2 \equiv 0$ for all $n_T$), whereas in 6D $(1,1)$ inserting the one-loop $2H2V$ divergence into a vector loop yields a $1/\epsilon^2$ pole proportional to $n_V(20 - n_V)$.

### 2. Two-Loop Color-Dual Integrands and Chiral vs. Non-Chiral Double Copy

In `arXiv:1706.09381`, Johansson, Kälin, and Mogull constructed two distinct color-dual solutions (`solMHV1` and `solMHV2`) for the two-loop four-gluon MHV numerators of $D \le 6$ $\mathcal{N}=(1,0)$ SQCD, plus the all-chiral solution `solAllChiral`. All five nonvanishing two-loop gravity topologies (BoxBox, PentaTri, BoxBoxNP, TriTri, HexBub; graphs 1–16, with symmetry factors $S_\Gamma = \frac{1}{4}, \frac{1}{2}, \frac{1}{4}, \frac{1}{8}, \frac{1}{4}$, respectively; bubble-on-external-leg and tadpole graphs 17–24 integrate to zero in massless dimensional regularization) are assembled via `arXiv:1706.09381` Eqs. (5.24)–(5.28):
$$N_{\text{BoxBox}} = \mathcal{S}(n_1) + w\left[\mathcal{S}(n_2) + \mathcal{S}(n_3) + \mathcal{S}(n_3')\right], \qquad N_{\text{PentaTri}} = \mathcal{S}(n_4) + w\left[\mathcal{S}(n_5) + \mathcal{S}(n_6) + \mathcal{S}(n_7)\right],$$
$$N_{\text{BoxBoxNP}} = \mathcal{S}(n_8) + w\left[\mathcal{S}(n_9) + \mathcal{S}(n_9') + \mathcal{S}(n_{10})\right], \qquad N_{\text{TriTri}} = \mathcal{S}(n_{11}) + w\left[\mathcal{S}(n_{12}) + \mathcal{S}(n_{12}')\right] + w^2\,\mathcal{S}(n_{13}),$$
$$N_{\text{HexBub}} = \mathcal{S}(n_{14}) + w\left[\mathcal{S}(n_{15}) + \mathcal{S}(n_{15}') + \mathcal{S}(n_{16})\right],$$
where $n_3' = n_3(3412; -\ell_2+p_3+p_4, -\ell_1+p_1+p_2)$, $n_9' = n_9(1243; \ell_1, -\ell_1-\ell_2)$, $n_{12}' = n_{12}(3412; -\ell_2+p_3+p_4, -\ell_1+p_1+p_2)$, and $n_{15}' = n_{15}(1234; \ell_1, -\ell_1-\ell_2)$. (Note: the published formulas Eqs. (5.24)–(5.28) are used directly; minor copy-paste typos in the convenience `gravityNumerators` summary list at the bottom of the ancillary files do not affect the 16 gauge numerators `numerators[[1..16]]`, which we verify directly by exact $\mathcal{N}=4$ SYM matching modulo the 4D Schouten identity, the kinematic Jacobi identity $n_{11} = n_1(1234;\ell_1,\ell_2) - n_1(1243;\ell_1,p_3+p_4-\ell_2)$, and the full $D = 5$ and $D = 6$ $(1,1)$ benchmarks.)

Each gauge numerator component (coefficient of $\kappa_{ab} = \langle ab\rangle^2[cd]^2$) decomposes uniquely as
$$n_\Gamma = R_\Gamma(\ell, p, \mu) + i\,E_\Gamma(\ell, p, \epsilon_4) + i\,\epsilon(\mu_1, \mu_2)\,C_\Gamma,$$
where $R_\Gamma$ is real, $E_\Gamma$ is linear in the 4D Levi-Civita invariants $\epsilon(p_1,p_2,p_3,\bar\ell_i)$ and $\epsilon(p_a,p_b,\bar\ell_1,\bar\ell_2)$, and $C_\Gamma$ is a pure rational constant (identical in `solMHV1` and `solMHV2`, verified explicitly in `verify.py`) multiplying the 2D extra-dimensional Levi-Civita invariant $\epsilon(\mu_1, \mu_2) = \mu_1^4 \mu_2^5 - \mu_1^5 \mu_2^4$. Under 6D chiral conjugation (reflection of the sixth coordinate $x^5 \to -x^5$), 4D invariants $R_\Gamma$ and $i E_\Gamma$ are invariant while $\epsilon(\mu_1,\mu_2) \to -\epsilon(\mu_1,\mu_2)$ (`arXiv:1706.09381` Sec. 5.2). Dropping odd powers of $\epsilon_4$ and $\epsilon(\mu_1,\mu_2)$ which integrate to zero, the squaring map $\mathcal{S}$ is therefore:
$$\mathcal{S}_{(1,1)}(n_\Gamma) \equiv n_\Gamma\,\tilde n_\Gamma = \underbrace{R_\Gamma^2 - E_\Gamma^2}_{\text{non-chiral } A_\Gamma^2} \;+\; \epsilon(\mu_1, \mu_2)^2\,C_\Gamma^2,$$
$$\mathcal{S}_{(2,0)}(n_\Gamma) \equiv (n_\Gamma)^2 = \underbrace{R_\Gamma^2 - E_\Gamma^2}_{\text{non-chiral } A_\Gamma^2} \;-\; \epsilon(\mu_1, \mu_2)^2\,C_\Gamma^2,$$
with $\epsilon(\mu_1, \mu_2)^2 = \mu_{11}\mu_{22} - \mu_{12}^2$ (Euclidean positive extra-dimensional metric $\mu_{ij} = \vec\mu_i \cdot \vec\mu_j = \bar\ell_i\cdot\bar\ell_j - \ell_i\cdot\ell_j$). In $D = 5 - 2\epsilon$, $\epsilon(\mu_1,\mu_2) = 0$ and the two theories coincide; we verify in Suite 2 that `solMHV1` reproduces every single diagram divergence in `arXiv:1706.09381` Eqs. (5.29a)–(5.29e) to the exact rational fraction and that both `solMHV1` and `solMHV2` sum to $[0,0,0]$ for all $D_s$.

### 3. Exact $D = 6 - 2\epsilon$ Vacuum Expansion, IBP Reduction, and Marcus–Sagnotti Subdivergence Subtraction

In $D = 6 - 2\epsilon$, four-graviton two-loop amplitudes have superficial logarithmic UV divergence at order $\delta^2$ in the uniform external-momentum rescaling $p_i \to \delta\,p_i$ (mass dimension 10, $D^2 R^4$). To extract the exact UV pole free of infrared singularities, we introduce a uniform IR regulator mass $m^2$ in every propagator, $\ell^2 \to \ell^2 - m^2$, expand every propagator and numerator cleanly through order $\delta^2$, and perform exact $D = 6 - 2\epsilon$ Laurent-series tensor reduction of ranks 2, 4, and 6 (separating 4D metric $\bar\eta_{\mu\nu}$, full $D$-dimensional metric $\eta_{\mu\nu}$, and extra-dimensional projector $\tilde\eta_{\mu\nu}$ of trace $D_e = 2 - 2\epsilon$ in CDR or physical $D_2 = 2$ for $\epsilon(\mu_1,\mu_2)^2$ in HV).

Scalar equal-mass two-loop vacuum integrals $V^D(a_1, a_2, a_3)$ are reduced symbolically to the two master integrals $V^D(1,1,0) = [\Gamma(1-D/2)]^2$ and $V^D(1,1,1)$ using the Davydychev–Tausk IBP recursion (validated numerically to relative error $5.23 \times 10^{-13}$ at $D = 2.3$ against direct 2D Feynman integration in Suite 3). Stripping the universal normalization $(m^2)^{D - \sum a_i} e^{-2\gamma_E \epsilon}$, we derive the exact pole part of $V_{\text{bar}}^{6-2\epsilon}(1,1,1)$ directly using two Tarasov dimensional shifts $V^D(1,1,1) = 3 V^{D+2}(2,2,1)$ starting from the UV-finite $D = 2 - 2\epsilon$ sunset $V^{2-2\epsilon}(1,1,1) = \mathcal{O}(\epsilon^0)$:
$$V_{\text{bar}}^{4-2\epsilon}(1,1,1) = -\frac{3}{2\epsilon^2} - \frac{9}{2\epsilon} + \mathcal{O}(\epsilon^0) \;\Longrightarrow\; V_{\text{bar}}^{6-2\epsilon}(1,1,1) = -\frac{5}{8\epsilon^2} - \frac{113}{48\epsilon} + \mathcal{O}(\epsilon^0),$$
reproducing Table 1 of `arXiv:1305.4876` exactly.

For each two-loop graph $\Gamma$, the genuine local two-loop UV divergence is obtained via Marcus–Sagnotti / Bogoliubov $R$-operation subdivergence subtraction,
$$S[\mathcal{I}_\Gamma] = \mathcal{I}_\Gamma^{\text{raw}} - \sum_{\gamma \subset \Gamma} \mathcal{K}_\epsilon[\mathcal{I}_\gamma]\,\mathcal{I}_{\Gamma/\gamma},$$
summing over all three 1-loop subloops ($\ell_1$-loop, $\ell_2$-loop, and $(\ell_1+\ell_2)$-loop; for the factorized `TriTri` topology, exact closed-form massless tensor-triangle evaluation is used for both subloops). A stringent internal consistency check is that the coefficient of the nonlocal $\ln(m^2)/\epsilon$ (and $\gamma_E/\epsilon$) pole, equal to $-2\,\mathcal{I}_{\Gamma}^{\text{raw}}|_{\epsilon^{-2}} + \mathcal{I}_{\Gamma}^{\text{sub}}|_{\epsilon^{-2}}$, must vanish identically. This check passes identically (`[0, 0, 0]`) for every single sector, scheme, kinematic point, and BCJ representation.

### 4. Exact Benchmarks in 6D $\mathcal{N}=(1,1)$ and Main Calculation in 6D $\mathcal{N}=(2,0)$

Summing over all 24 external-leg permutations in $S_4$ (grouped by Mandelstam pairs $(s', t')$ and $\kappa_{ij}$ image) and dividing by $s\,\langle 12\rangle^4[34]^4$:

1. **Benchmark in 6D $\mathcal{N}=(1,1)$ (CDR, $w = n_V = D_s - 6$):**
   Both `solMHV1` (at $(s,t)=(2,3)$ and $(5,7)$) and `solMHV2` (at $(2,3)$) reproduce `arXiv:1209.2472` Eq. (4.18) and `arXiv:1305.4876` Eq. (4.22) identically:
   $$\text{1}/\epsilon^2:\quad -\frac{w(20 - w)}{576} = -\frac{n_V(20 - n_V)}{576}, \qquad \text{1}/\epsilon:\quad \frac{620 - 19 w}{864} = \frac{734 - 19 D_s}{864}.$$
   At $n_V = 20$ ($w = 20$), the $1/\epsilon^2$ pole cancels while the $1/\epsilon$ pole is $+\frac{5}{18} \neq 0$. Moreover, evaluating `solAllChiral` in 6D $(1,1)$ gives $1/\epsilon^2 = -\frac{w(20-w)}{192}$ and $1/\epsilon = \frac{140 + 5w}{288} = 3\cdot\frac{620-19w}{864} - \frac{3}{2}\cdot\frac{20-w}{18}$, matching **both** $D^2 R^4$ counterterms $\mathcal{O}_1$ and $\mathcal{O}_2$ of `arXiv:1209.2472` Eq. (4.17) to the exact rational coefficient.

2. **Exact Diagram-by-Diagram Results in 6D $\mathcal{N}=(2,0)$ ($w = n_T - 1$):**
   Every individual topology has $1/\epsilon^2 = [0, 0, 0]$ in both `solMHV1` and `solMHV2`, and in both CDR and HV. The exact $1/\epsilon$ coefficients (as polynomials $[c_0, c_1, c_2]$ in $w^0, w^1, w^2$) are:

   | Topology | `solMHV1` CDR (Scheme A) | `solMHV2` CDR (Scheme A) | `solMHV1` HV (Scheme B) | `solMHV2` HV (Scheme B) |
   |---|---|---|---|---|
   | `BoxBox` | $\frac{59}{90} + \frac{1}{40}w$ | $\frac{137}{270} + \frac{17}{1080}w$ | $\frac{113}{180} + \frac{1}{240}w$ | $\frac{259}{540} - \frac{11}{2160}w$ |
   | `PentaTri` | $0$ | $0$ | $0$ | $0$ |
   | `BoxBoxNP` | $\frac{1}{15} - \frac{1}{90}w$ | $\frac{29}{135} - \frac{1}{540}w$ | $\frac{29}{360} - \frac{7}{480}w$ | $\frac{247}{1080} - \frac{23}{4320}w$ |
   | `TriTri` | $-\frac{1}{36} - \frac{1}{72}w - \frac{1}{576}w^2$ | $-\frac{1}{36} - \frac{1}{72}w - \frac{1}{576}w^2$ | $-\frac{1}{72} - \frac{1}{144}w - \frac{1}{1152}w^2$ | $-\frac{1}{72} - \frac{1}{144}w - \frac{1}{1152}w^2$ |
   | `HexBub` | $0$ | $0$ | $0$ | $0$ |
   | **Total** | **$\frac{25}{36} - \frac{1}{576}w^2$** | **$\frac{25}{36} - \frac{1}{576}w^2$** | **$\frac{25}{36} - \frac{5}{288}w - \frac{1}{1152}w^2$** | **$\frac{25}{36} - \frac{5}{288}w - \frac{1}{1152}w^2$** |

   Substituting $w = n_T - 1$:
   $$\text{CDR:}\quad \frac{400 - w^2}{576} = \frac{(20 - w)(20 + w)}{576} = \frac{(21 - n_T)(n_T + 19)}{576},$$
   $$\text{HV:}\quad \frac{800 - 20 w - w^2}{1152} = \frac{(20 - w)(40 + w)}{1152} = \frac{(21 - n_T)(n_T + 39)}{1152}.$$
   An independent direct (un-decomposed) evaluation of `build_double_copy_component(..., theory='20', scheme='A')` confirms the exact same result identically.

3. **Proof of Complete Evanescent-Scheme Independence at $n_T = 21$:**
   Isolating the two quadratic chiral operators $\mu_{11}\mu_{22} C_\Gamma^2$ and $\mu_{12}^2 C_\Gamma^2$ separately in CDR and HV gives:
   - $\mu_{11}\mu_{22} C_\Gamma^2$: $1/\epsilon^2 = -\frac{w(20 - w)}{576}$ (in both CDR & HV), and at $w = 20$: $1/\epsilon = \frac{11}{18}$ (in both CDR & HV).
   - $\mu_{12}^2 C_\Gamma^2$: $1/\epsilon^2 = -\frac{w(20 - w)}{1152}$ (in both CDR & HV), and at $w = 20$: $1/\epsilon = \frac{17}{36}$ (in both CDR & HV).

   Under any linear $\mathcal{O}(\epsilon)$ evanescent deformation $\epsilon(\mu_1,\mu_2)^2 \to (1+\alpha\epsilon)\mu_{11}\mu_{22} - (1+\beta\epsilon)\mu_{12}^2$, the $1/\epsilon$ pole of $\Delta\mathcal{M}_{\text{chiral}} = \frac{1}{2}(\mathcal{M}_{(1,1)} - \mathcal{M}_{(2,0)})$ shifts by
   $$\alpha\left(-\frac{w(20-w)}{576}\right) - \beta\left(-\frac{w(20-w)}{1152}\right) = -\frac{(2\alpha - \beta)\,w(20 - w)}{1152},$$
   and hence $\mathcal{M}_{(2,0)} = A_\Gamma^2 - \Delta\mathcal{M}_{\text{chiral}}$ shifts by $+\frac{(2\alpha - \beta)\,w(20 - w)}{1152} = +\frac{(2\alpha - \beta)(n_T - 1)(21 - n_T)}{1152}$ (while switching from CDR to HV shifts $\mathcal{M}_{(2,0)}|_{1/\epsilon}$ by $-\frac{w(20-w)}{1152} = -\frac{(n_T-1)(21-n_T)}{1152}$). At $w = 20$ ($n_T = 21$), every evanescent shift vanishes identically for all $\alpha, \beta \in \mathbb{C}$, leaving $\Delta\mathcal{M}_{\text{chiral}}(20)|_{1/\epsilon} = \frac{11}{18} - \frac{17}{36} = \frac{5}{36}$ and $\mathcal{M}_{(2,0)}(n_T = 21)|_{1/\epsilon} = \frac{5}{18} - 2\cdot\frac{5}{36} = 0$.

### 5. Exact 6D $SU^*(4)$ Non-Existence Proof for 10-Derivative ($D^2 R^4$) 6D $\mathcal{N}=(2,0)$ Four-Graviton Supervertices

In 6D $\mathcal{N}=(2,0)$ on-shell superspace (`arXiv:1508.07305`, `arXiv:1812.06111`, `arXiv:2510.24558`), the graviton multiplet $H_{\hat a \hat b}(\eta)$ transforms in the symmetric triplet $(\mathbf{1}, \mathbf{3})$ of $SU(2)_L \times SU(2)_R$, with all 16 supercharges chiral ($Q^A_I = \sum_i \lambda^A_{i,a}\eta_i^{I,a}$, $\bar Q^{A,I} = \sum_i \lambda^A_{i,a}\partial/\partial\eta_{i,a}^I$). Any four-graviton superamplitude has total Grassmann degree 8 and must factorize as
$$\mathcal{A}_{4H} = \delta^{(8)}(Q)\,M_{\hat a_1\hat b_1;\hat a_2\hat b_2;\hat a_3\hat b_3;\hat a_4\hat b_4}(\tilde\lambda_i, p_i),$$
where $\delta^{(8)}(Q)$ has mass dimension 4 and $M$ is homogeneous of degree 2 in each anti-chiral spinor $\tilde\lambda_{i,A,\hat a_i}$ (symmetrized in $(\hat a_i, \hat b_i)$) and polynomial in $p_k^{AB} = \lambda^A_{k,a}\lambda^B_{k,b}\epsilon^{ab} = \frac{1}{2}\epsilon^{ABCD}\tilde\lambda_{k,C\hat a}\tilde\lambda_{k,D\hat b}\epsilon^{\hat a\hat b}$. Equivalently, $M$ is an $SU^*(4)$-invariant, $S_4$-symmetric polynomial linear in each of the four symmetric $SU^*(4)$ tensors $H_{i,AB} = \tilde\lambda_{i,A,(\hat a_i}\tilde\lambda_{i,B,\hat b_i)}$ (mass dimension 1 each) and of degree $2k$ in momenta $p_k$ (total amplitude mass dimension $8 + 2k$).

- **Mass dimension 8 ($R^4$, $k = 0$):** Contracting 8 lower indices of $H_1, H_2, H_3, H_4$ requires two $\epsilon^{ABCD}$. Because $H_{i,AB}$ is symmetric in $(A,B)$, each $\epsilon^{ABCD}$ must take exactly one index from each leg, yielding the unique $S_4$-symmetric invariant $T_0 = \epsilon^{A_1 A_2 A_3 A_4}\epsilon^{B_1 B_2 B_3 B_4} H_{1,A_1 B_1} H_{2,A_2 B_2} H_{3,A_3 B_3} H_{4,A_4 B_4} = [1,2,3,4]^2$.
- **Mass dimension 10 ($D^2 R^4$, $k = 1$, two loops in $D = 6$):** Contracting four $H_{i,AB}$ (8 lower indices) and two momenta $p_{k_1}^{XY}, p_{k_2}^{ZW}$ (4 upper indices) with $r$ copies of $\epsilon^{PQRS}$ and $s$ copies of $\epsilon_{PQRS}$ requires $r - s = 1$. Every contraction with $s \ge 1$ reduces via $\epsilon_{XYZW}\epsilon^{PQRS} = 24\,\delta^{[P}_X\delta^Q_Y\delta^R_Z\delta^{S]}_W$ to two exhaustive families:
  - *Family I:* $s_{k_1 k_2}\,T_0$. Since $T_0$ is totally $S_4$-symmetric, $S_4$-symmetrization yields $\sum_{\sigma \in S_4} s_{\sigma(1)\sigma(2)} T_0 = 8(s+t+u)T_0 = 0$.
  - *Family II:* One $\epsilon^{A_1 A_2 A_3 A_4}$ (which by symmetry of $H_{i,AB}$ must take one index from each of $H_1, H_2, H_3, H_4$) and two momentum contractions pairing the remaining four indices:
    $$T_{i_1 j_1; k_1, k_2} \equiv \epsilon^{A_{i_1} A_{j_1} A_{i_2} A_{j_2}}\,(H_{i_1} p_{k_1} H_{j_1})_{A_{i_1} A_{j_1}}\,(H_{i_2} p_{k_2} H_{j_2})_{A_{i_2} A_{j_2}},$$
    where $p_{i_1}|i_1] = 0$ and $\sum p = 0$ restrict $k_1 \in \{i_2, j_2\}$ and $k_2 \in \{i_1, j_1\}$. Under the odd transposition $i_1 \leftrightarrow j_1$, $\epsilon$ flips sign ($-1$), $H_{i_1} p_{k_1} H_{j_1}$ flips sign ($-1$, since $p_{k_1}^{BC} = -p_{k_1}^{CB}$), and $H_{i_2} p_{i_1} H_{j_2} \to H_{i_2} p_{j_1} H_{j_2} = -H_{i_2} p_{i_1} H_{j_2}$ flips sign ($-1$, by momentum conservation and $p_{i_2}|i_2] = p_{j_2}|j_2] = 0$). The product of three minus signs is $-1$, so **every Family II generator is odd under $(i_1 \leftrightarrow j_1)$ and its $S_4$-symmetrization vanishes identically**.

  Explicit numerical $SU^*(4)$ verification on generic complex 6D kinematics (Suite 7 of `verify.py`) confirms that the span of $\{s T_0, t T_0\}$ plus all 12 nonvanishing Family II tensors has exact unsymmetrized rank 2, satisfying the exact identities $T_u = -t T_0 - T_s$ and $T_t = -u T_0 + T_s$ (relative error $3.64 \times 10^{-15}$), with $S_4$-symmetric subspace dimension identically $0$ (relative norm $< 4.18 \times 10^{-15}$). Evaluating on the 4D MHV configurations $(1^{--}2^{--}3^{++}4^{++}), (1^{--}3^{--}2^{++}4^{++}), (1^{--}4^{--}2^{++}3^{++})$ gives $T_0 \mapsto (1, 1, 1)$ and $T_s \mapsto (0, -t, u)$ (stripped of $\langle ab\rangle^2[cd]^2$), whereas the 4D-symmetric $s\langle 12\rangle^4[34]^4$ operator gives $(s, u, t)$; their determinant is
  $$\det\begin{pmatrix} 1 & 1 & 1 \\ 0 & -t & u \\ s & u & t \end{pmatrix} = -(s^2 + t^2 + u^2) \neq 0.$$
  Thus no local 6D $\mathcal{N}=(2,0)$ four-graviton $D^2 R^4$ counterterm exists (confirming Table 1 of `arXiv:1508.07305`), while $(s^2+t^2+u^2)T_0$ (dim 12, $D^4 R^4$) and $(stu)T_0$ (dim 14, $D^6 R^4$, three loops in $D=6$) are nonvanishing $S_4$-symmetric supervertices.

## Verification

All analytical derivations and exact rational computations are independently reproduced from scratch by the standalone script `verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; zero external file dependencies, zero network calls; verbatim numerators from `arXiv:1706.09381` embedded and SHA-256 verified at runtime). It runs 7 verification suites covering:
- **Suite 1:** Exact $SU(2)_L \times SU(2)_R$ multiplet tensor products, 6D gravitational anomaly polynomial $I_8(n_T) = \frac{21-n_T}{192}(p_1^2 - 4p_2)$, one-loop four-matter UV divergence $\propto (w-20)/2$, and the 6D spinor-helicity identity $[3_{(\hat a_3}|\gamma_\mu|4_{(\hat a_4}][3_{\hat b_3)}|\gamma^\mu|4_{\hat b_4)}] = 0$.
- **Suite 2:** SHA-256 integrity of embedded `arXiv:1706.09381` numerators, exact $\mathcal{N}=4$ SYM matching modulo the 4D Schouten identity, kinematic Jacobi identity $n_{11}$, and exact $D = 5 - 2\epsilon$ diagram-by-diagram reproduction of `arXiv:1706.09381` Eqs. (5.29a)–(5.29e) with $S_4$ sum $= 0$ for both `solMHV1` and `solMHV2`.
- **Suite 3:** Numerical verification of the Davydychev–Tausk equal-mass vacuum IBP reducer against 2D `scipy.integrate.dblquad` at $D = 2.3$ across 9 topologies (max relative error $5.23 \times 10^{-13}$) and direct Tarasov dimensional-shift derivation of $V_{\text{bar}}^{6-2\epsilon}(1,1,1) = -\frac{5}{8\epsilon^2} - \frac{113}{48\epsilon}$ matching `arXiv:1305.4876` Table 1.
- **Suites 4, 5, and 6:** Full exact rational $D = 6 - 2\epsilon$ vacuum expansion, IBP reduction, and Marcus–Sagnotti subdivergence subtraction for both 6D $(1,1)$ (reproducing `arXiv:1209.2472` on both MHV and all-chiral sectors, matching both $\mathcal{O}_1$ and $\mathcal{O}_2$) and 6D $(2,0)$ from both `solMHV1` (at $(s,t)=(2,3)$ and $(5,7)$) and `solMHV2` (at $(2,3)$) in both CDR and HV, plus a direct un-decomposed check, full chiral evanescent-deformation audit of $\mu_{11}\mu_{22}C_\Gamma^2$ and $\mu_{12}^2 C_\Gamma^2$, and exact $SO(2)_{45}$ charge audit of the 6D $(2,0)$ all-chiral sector.
- **Suite 7:** Exact 6D $SU^*(4)$ spinor-helicity supervertex classification at mass dimensions 8, 10, 12, and 14, plus the explicit 4D MHV obstruction determinant $-(s^2 + t^2 + u^2) \neq 0$.

Actual output of running `python3 verify.py` from `/tmp` (runtime `123.0s`, exit code `0`):

```text
==============================================================================
PC-006239 VERIFICATION: Two-Loop 4-Graviton UV Finiteness of 6D N=(2,0) (n_T=21)
==============================================================================

==============================================================================
SUITE 1: 6D Little-Group Double Copy, Gravitational Anomaly I_8 & 1-Loop Check
==============================================================================
  [PASS] V_(1,0) x V_(0,1) = H_(1,1) (0 extra vectors); Phi_(1,0) x Phi_(0,1) = V_(1,1) => w = n_V = Ds - 6
  [PASS] V_(1,0) x V_(1,0) = H_(2,0) + 1*T_(2,0);       Phi_(1,0) x Phi_(1,0) = T_(2,0) => w = n_T - 1
  [PASS] Type II on K3 points: (1,1) n_V=20 and (2,0) n_T=21 BOTH correspond to hyper-loop weight w = 20
  [PASS] 6D gravitational anomaly polynomial: I_8(n_T) = ((21 - n_T)/192) * (p_1^2 - 4 p_2) = 0 iff n_T = 21
  [PASS] 1-loop 4-matter UV = (w - 20)/2 = (n_T - 21)/2 = (n_V - 20)/2 (0 at w=20)
  [PASS] 1-loop 2H2T chiral spinor contraction |[3_(a|g_mu|4_(b][3_c)|g^mu|4_d)]| = 8.57e-14 == 0 for ALL n_T

==============================================================================
SUITE 2: 1706.09381 Numerator Integrity, N=4/Jacobi Checks & D=5-2e Benchmark
==============================================================================
  [PASS] Embedded verbatim numerator SHA-256 verified (solMHV1=6a6fc04b6481, solMHV2=64c7d57b58fb)
  [PASS] solMHV1: N=4 SYM BoxBox & BoxBoxNP matching (exact mod 4D Schouten) + Jacobi n11 verified
  [PASS] solMHV2: exact kinematic Jacobi identity n11 = n1(1234) - n1(1243) verified
  [PASS] D=5-2e solMHV1 matches ALL 5 diagrams of 1706.09381 Eqs. (5.29a)-(5.29e) exactly; S_4 sum = 0
  [PASS] D=5-2e solMHV2 (distinct individual diagrams) S_4 sum = [0, 0, 0] for all D_s

==============================================================================
SUITE 3: Equal-Mass Vacuum IBP Numerical Check & Tarasov Master V_bar^{6-2e}(1,1,1)
==============================================================================
  [PASS] Davydychev-Tausk VacuumIBP verified vs 2D dblquad at D=2.3 (9 topologies, max rel err = 5.23e-13)
  [PASS] Tarasov shift D=2-2e -> 4-2e: V_bar^{4-2e}(1,1,1) = -3/(2 e^2) - 9/(2 e) + O(e^0)
  [PASS] Tarasov shift D=4-2e -> 6-2e: V_bar^{6-2e}(1,1,1) = -5/(8 e^2) - 113/(48 e) + O(e^0) (matches 1305.4876 Table 1)

==============================================================================
SUITES 4, 5 & 6: Exact D=6-2e Two-Loop 4-Graviton UV Divergences ((1,1) & (2,0))
==============================================================================
  [PASS] solMHV1 (s=2,t=3): ln(m^2)/eps=0; (1,1) CDR matches 1209.2472; (2,0) CDR=(21-n_T)(n_T+19)/576, HV=(21-n_T)(n_T+39)/1152
  [PASS] solMHV1 (s=5,t=7): ln(m^2)/eps=0; (1,1) CDR matches 1209.2472; (2,0) CDR=(21-n_T)(n_T+19)/576, HV=(21-n_T)(n_T+39)/1152
  [PASS] solMHV2 (s=2,t=3): ln(m^2)/eps=0; (1,1) CDR matches 1209.2472; (2,0) CDR=(21-n_T)(n_T+19)/576, HV=(21-n_T)(n_T+39)/1152
  [PASS] Direct un-split build_double_copy_component(theory='20', scheme='A') matches decomposed result identically
  [PASS] solMHV1 and solMHV2 have distinct individual BoxBox/BoxBoxNP values yet identical totals & identical C_Gamma
    Diagram breakdown [solMHV1 (2,0) CDR] (1/eps coeff in w^0, w^1, w^2):
      BoxBox    : 1/e^2=[0,0,0], 1/e=[Fraction(59, 90), Fraction(1, 40), Fraction(0, 1)]
      PentaTri  : 1/e^2=[0,0,0], 1/e=[Fraction(0, 1), Fraction(0, 1), Fraction(0, 1)]
      BoxBoxNP  : 1/e^2=[0,0,0], 1/e=[Fraction(1, 15), Fraction(-1, 90), Fraction(0, 1)]
      TriTri    : 1/e^2=[0,0,0], 1/e=[Fraction(-1, 36), Fraction(-1, 72), Fraction(-1, 576)]
      HexBub    : 1/e^2=[0,0,0], 1/e=[Fraction(0, 1), Fraction(0, 1), Fraction(0, 1)]
    Diagram breakdown [solMHV2 (2,0) CDR] (1/eps coeff in w^0, w^1, w^2):
      BoxBox    : 1/e^2=[0,0,0], 1/e=[Fraction(137, 270), Fraction(17, 1080), Fraction(0, 1)]
      PentaTri  : 1/e^2=[0,0,0], 1/e=[Fraction(0, 1), Fraction(0, 1), Fraction(0, 1)]
      BoxBoxNP  : 1/e^2=[0,0,0], 1/e=[Fraction(29, 135), Fraction(-1, 540), Fraction(0, 1)]
      TriTri    : 1/e^2=[0,0,0], 1/e=[Fraction(-1, 36), Fraction(-1, 72), Fraction(-1, 576)]
      HexBub    : 1/e^2=[0,0,0], 1/e=[Fraction(0, 1), Fraction(0, 1), Fraction(0, 1)]
  [PASS] K3 comparison (w=20): 6D (1,1) n_V=20 gives +5/(18 eps) != 0; 6D (2,0) n_T=21 gives EXACT 0 in BOTH CDR & HV!
  [PASS] Evanescent audit: m11*m22*C^2 -> -w(20-w)/(576 e^2) [11/(18 e) at w=20]; m12^2*C^2 -> -w(20-w)/(1152 e^2) [17/(36 e) at w=20]
  [PASS] Arbitrary (alpha,beta) deformation shift = -(2*alpha-beta)(n_T-1)(21-n_T)/(1152 e) == 0 at n_T=21; 5/18 - 2*(5/36) = 0!
  [PASS] 6D (2,0) all-chiral sector: every nonzero (n_Gamma)^2 has pure SO(2)_45 charge +4 != 0 => identically 0 for all n_T!
  [PASS] 6D (1,1) all-chiral matches BOTH 1209.2472 operators (3*O_1 - 3/2*O_2): 1/e^2=[Fraction(0, 1), Fraction(-5, 48), Fraction(1, 192)], 1/e=[Fraction(35, 72), Fraction(5, 288), Fraction(0, 1)]

==============================================================================
SUITE 7: Exact 6D N=(2,0) 4-Graviton Supervertex Classification (SU*(4) Theory)
==============================================================================
  [PASS] Dim 8  (R^4):    unique S_4-symmetric 6D (2,0) supervertex T_0 = [1,2,3,4]^2 (||T_0|| = 3856.90)
  [PASS] Dim 10 (D^2 R^4): unsymmetrized SU*(4) rank = 2 (T_u=-t T_0-T_s, T_t=-u T_0+T_s, err=3.64e-15)
  [PASS] Dim 10 (D^2 R^4): EXACT S_4-symmetric subspace dimension = 0 (max rel norm = 4.18e-15; matches 1508.07305 Table 1)
  [PASS] 4D MHV obstruction det([T_0, T_s, (s,u,t)]) = -(s^2+t^2+u^2) = -781.293-140.124j != 0
  [PASS] Dim 12 (D^4 R^4) & Dim 14 (D^6 R^4, 3-loop in 6D): (s^2+t^2+u^2) T_0 and (s*t*u) T_0 are nonzero S_4 invariants

==============================================================================
ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in 123.0s (exit code 0).
==============================================================================
```

## Sources

Only primary sources downloaded and inspected directly during this work are listed:

1. Z. Bern and J. Trnka, *Snowmass TF04 Report: Scattering Amplitudes and their Applications* (2022), `arXiv:2210.03146`, <https://arxiv.org/abs/2210.03146>.
2. Z. Bern, J. J. M. Carrasco, M. Chiodaroli, H. Johansson, and R. Roiban, *Supergravity amplitudes, the double copy and ultraviolet behavior*, Handbook of Quantum Gravity (Springer, 2023), `arXiv:2304.07392`, <https://arxiv.org/abs/2304.07392>.
3. G. Bossard and K. S. Stelle, *The Ultraviolet Problem in Supergravity* (2025), `arXiv:2503.01648`, <https://arxiv.org/abs/2503.01648>.
4. Y.-t. Huang, H. Johansson, M. Santagata, and C. Wen, *Surprising one-loop finiteness of 6D half-maximal supergravities* (2025), `arXiv:2510.24558` (v2), <https://arxiv.org/abs/2510.24558>.
5. R. Kallosh and A. A. Tseytlin, *On anomaly free 4d $\mathcal{N}=4$ and 6d $(2,0)$ conformal supergravities and UV finiteness of Poincaré supergravities* (2026), `arXiv:2602.01328` (v4), <https://arxiv.org/abs/2602.01328>.
6. H. Johansson, G. Kälin, and G. Mogull, *Two-loop supersymmetric QCD and half-maximal supergravity amplitudes*, JHEP 09 (2017) 019, `arXiv:1706.09381` (and ancillary files `solMHV1.txt`, `solMHV2.txt`, `solAllChiral.txt`), DOI: `10.1007/JHEP09(2017)019`, <https://arxiv.org/abs/1706.09381>.
7. Z. Bern, S. Davies, T. Dennen, and Y.-t. Huang, *Ultraviolet Cancellations in Half-Maximal Supergravity as a Consequence of the Double-Copy Structure*, Phys. Rev. D 86 (2012) 105014, `arXiv:1209.2472`, DOI: `10.1103/PhysRevD.86.105014`, <https://arxiv.org/abs/1209.2472>.
8. Z. Bern, S. Davies, and T. Dennen, *The Ultraviolet Structure of Half-Maximal Supergravity with Matter Multiplets at Two and Three Loops*, Phys. Rev. D 88 (2013) 065007, `arXiv:1305.4876`, DOI: `10.1103/PhysRevD.88.065007`, <https://arxiv.org/abs/1305.4876>.
9. Y.-H. Lin, S.-H. Shao, Y. Wang, and X. Yin, *Supersymmetry Constraints and String Theory on K3*, JHEP 12 (2015) 142, `arXiv:1508.07305`, DOI: `10.1007/JHEP12(2015)142`, <https://arxiv.org/abs/1508.07305>.
10. M. Heydeman, J. H. Schwarz, C. Wen, and S.-Q. Zhang, *All Tree Amplitudes of 6D $(2,0)$ Supergravity: Interacting Tensor Multiplets and the $K3$ Moduli Space*, Phys. Rev. Lett. 122 (2019) 111604, `arXiv:1812.06111`, DOI: `10.1103/PhysRevLett.122.111604`, <https://arxiv.org/abs/1812.06111>.
11. Z. Bern, S. Davies, and T. Dennen, *Enhanced Ultraviolet Cancellations in $\mathcal{N}=5$ Supergravity at Four Loops*, Phys. Rev. D 90 (2014) 105011, `arXiv:1409.3089`, DOI: `10.1103/PhysRevD.90.105011`, <https://arxiv.org/abs/1409.3089>.
12. Z. Bern, S. Davies, T. Dennen, A. V. Smirnov, and V. A. Smirnov, *The Ultraviolet Properties of $\mathcal{N}=4$ Supergravity at Four Loops*, Phys. Rev. Lett. 111 (2013) 231302, `arXiv:1309.2498`, DOI: `10.1103/PhysRevLett.111.231302`, <https://arxiv.org/abs/1309.2498>.
13. Z. Bern, J. J. Carrasco, W.-M. Chen, A. Edison, H. Johansson, J. Parra-Martinez, R. Roiban, and M. Zeng, *Ultraviolet Properties of $\mathcal{N}=8$ Supergravity at Five Loops*, Phys. Rev. D 98 (2018) 086021, `arXiv:1804.09311`, DOI: `10.1103/PhysRevD.98.086021`, <https://arxiv.org/abs/1804.09311>.
14. N. Beisert, H. Elvang, D. Z. Freedman, M. Kiermaier, A. Morales, and S. Stieberger, *$E_{7(7)}$ constraints on counterterms in $\mathcal{N}=8$ supergravity*, Phys. Lett. B 694 (2010) 265, `arXiv:1009.1643`, DOI: `10.1016/j.physletb.2010.09.069`, <https://arxiv.org/abs/1009.1643>.
15. D. Z. Freedman, R. Kallosh, and Y. Yamada, *Duality Constraints on Counterterms in $\mathcal{N}=5, 6$ Supergravities*, Fortsch. Phys. 66 (2018) 1800054, `arXiv:1807.06704`, DOI: `10.1002/prop.201800054`, <https://arxiv.org/abs/1807.06704>.

## Comparison with known results

- **Earlier Physics Commons submissions:** A GitHub search for `PC-6239` and `PC-006239` returned **0 prior submissions**.
- **Published 6D half-maximal supergravity UV results:**
  - **6D $\mathcal{N}=(1,1)$ + $n_V$ vectors, one loop (`arXiv:1305.4876`, `arXiv:2510.24558`):** $4H$ finite for all $n_V$; $4V$ and $2H2V$ diverge proportionally to $(n_V - 20)$, vanishing at $n_V = 20$ (Type IIA on $K3$).
  - **6D $\mathcal{N}=(1,1)$ + $n_V$ vectors, two loops (`arXiv:1209.2472`, `arXiv:1305.4876`):** Four-graviton MHV amplitude diverges as $-\frac{n_V(20-n_V)}{576\epsilon^2} + \frac{620 - 19 n_V}{864\epsilon}$ (overall sign convention of `1706.09381`). At $n_V = 20$, the $1/\epsilon^2$ subdivergence vanishes while the two-loop $1/\epsilon$ pole remains **nonzero** ($+\frac{5}{18\epsilon} \neq 0$).
  - **6D $\mathcal{N}=(2,0)$ + $n_T$ tensors, one loop (`arXiv:2510.24558`):** $4H$ and $2H2T$ finite for all $n_T$; $4T$ diverges proportionally to $(n_T - 21)$, vanishing at $n_T = 21$ (Type IIB on $K3$).
  - **6D $\mathcal{N}=(2,0)$ + $n_T$ tensors, two loops:** Previously **uncomputed**. `arXiv:1706.09381` provided the $D \le 6$ color-dual $\mathcal{N}=(1,0)$ SQCD numerators and evaluated only the $D = 5 - 2\epsilon$ UV divergence (where $(1,1)$ and $(2,0)$ coincide and sum to $0$); `arXiv:2510.24558v2` explicitly left two loops in 6D $(2,0)$ open; `arXiv:2602.01328v4` conjectured that two-loop four-graviton divergences scale as $(n_T - 21)$ and vanish at $n_T = 21$, assuming a 6D $(2,0)$-supersymmetric $D^2 R^4$ counterterm exists.
- **Precisely what is new in this work:**
  1. First explicit exact rational computation of the two-loop $D = 6 - 2\epsilon$ four-graviton UV divergence of chiral 6D $\mathcal{N}=(2,0)$ supergravity coupled to arbitrary $n_T$ self-dual tensor multiplets: $1/\epsilon^2 \equiv 0$ for all $n_T$, and $1/\epsilon = \frac{(21 - n_T)(n_T + 19)}{576}$ (CDR) and $\frac{(21 - n_T)(n_T + 39)}{1152}$ (HV) — plus exact vanishing of the all-chiral sector for all $n_T$ by $SO(2)_{45}$ charge conservation — verified independently on both `solMHV1` and `solMHV2` and at multiple kinematic points.
  2. Exact proof of two-loop four-graviton UV finiteness at $n_T = 21$ and complete independence of arbitrary $(\alpha, \beta)$ evanescent deformations of $\epsilon(\mu_1, \mu_2)^2$, arising from the exact cancellation $\frac{5}{18} - 2\cdot\frac{5}{36} = 0$ between the non-chiral and chiral Levi-Civita sectors (unlike 6D $(1,1)$ at $n_V = 20$, where they add to $+\frac{5}{18} \neq 0$).
  3. Direct 6D $SU^*(4)$ invariant-theory proof that the space of local 10-derivative ($D^2 R^4$) 6D $\mathcal{N}=(2,0)$ four-graviton supervertices has exact dimension $0$ (independently confirming `arXiv:1508.07305` Table 1) with explicit 4D MHV obstruction determinant $-(s^2 + t^2 + u^2) \neq 0$, demonstrating that the $(21 - n_T)$-proportional $D^2 R^4$-like pole for $n_T \neq 21$ is a two-loop anomaly-breaking artifact of the gravitational anomaly $I_8(n_T) \propto (21 - n_T)$ and refining the conjecture of `arXiv:2602.01328v4` by identifying two-loop $4T$/$2H2T$ and three-loop $4H$ as the decisive next tests with symmetry-allowed local counterterms.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-099 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
