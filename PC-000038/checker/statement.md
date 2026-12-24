# PC-000038: Five-region holographic entropy inequalities for time-dependent bulks

## Scope of this formalization

The full conjecture **PC-000038** asks whether, for any five disjoint spatial regions $A, B, C, D, E$ on a common boundary Cauchy slice of a classical asymptotically anti-de Sitter bulk spacetime obeying the null energy condition (NEC), the $2^5 - 1 = 31$ covariant Hubeny–Rangamani–Takayanagi (HRT) entanglement entropies obey the complete static five-region Ryu–Takayanagi (RT) entropy cone $\mathcal{C}_5$ (`arXiv:1903.09148`, `arXiv:1905.00544`).

In $2+1$ bulk dimensions, every Einstein vacuum quotient $\mathcal{M} = \widehat{\mathrm{AdS}_3} / \Gamma$ satisfies $R_{\mu\nu} + 2 g_{\mu\nu} = 0$ with $T_{\mu\nu} = 0$ (hence satisfies the NEC trivially), and HRT surfaces are unions of bulk spacelike geodesics whose regulated lengths and homology classes admit an exact algebraic formulation (`arXiv:1412.0687`, Secs. 2.3–2.4; `arXiv:2407.07165`, App. A). While all RT inequalities have been proved for HRT entropies when the $2+1$-dimensional bulk is simply connected (`arXiv:1905.03787`) or has cyclic fundamental group $\pi_1(\mathcal{M}) \cong \mathbb{Z}$ (`arXiv:2407.07165`, Sec. 3.1), **multiply connected $2+1$-dimensional spacetimes with non-abelian free fundamental group $\pi_1(\mathcal{M}) \cong F_r$ ($r \ge 2$) remain open** (`arXiv:2407.07165`, Abstract, Sec. 2.2, and Sec. 3.2; see also `arXiv:2502.09894`, `arXiv:2508.21823`, and `arXiv:2602.04888`).

This V1 Lean 4 package formalizes the flagship open five-region test from Grado-White, Grimaldi, Headrick, and Hubeny (`arXiv:2407.07165`, Eq. (2), Sec. 2.2, and Sec. 3.2) and the problem statement:

> **Checked sub-question**: For every rotating three-boundary genus-zero $(3, 0)$ $\mathrm{AdS}_3 / \Gamma$ wormhole ($\Gamma \cong F_2$) with six positive chiral horizon parameters $(\ell_1^L, \ell_2^L, \ell_3^L, \ell_1^R, \ell_2^R, \ell_3^R) \in (0, \infty)^6$, and every partition of a spacelike Cauchy slice of the first asymptotic boundary circle into five contiguous spatial intervals $A, B, C, D, E$ with a common flat-cylinder UV regulator, do the covariant HRT entanglement entropies satisfy the five-region cyclic inequality
> $$S(ABC) + S(BCD) + S(CDE) + S(DEA) + S(EAB) \ge S(AB) + S(BC) + S(CD) + S(DE) + S(EA) + S(ABCDE)\,?$$

Because $\ell_i^L \ne \ell_i^R$ in general and the five entangling points lie at unequal boundary times $t_m = (u_m - v_m)/2$, the bulk has non-zero angular momentum, lacks time-reflection symmetry, and genuinely probes the covariant HRT regime behind and across the wormhole horizons. A positive proof resolves the open $(3,0)$-wormhole five-region cyclic case tested numerically on $10^5$ configurations in `arXiv:2407.07165` (Sec. 2.2.3, Fig. 8), whereas a disproof would refutably resolve the full conjecture **PC-000038** in the negative.

---

## Mathematical statement and conventions

Set $\hbar = c = \ell_{\mathrm{AdS}} = 1$ and $4 G_N = 1$, so HRT entanglement entropies coincide with regulated geodesic lengths.

1. **Rotating $(3,0)$-wormhole moduli (`ThreeBoundaryWormhole`, `boostAlpha`, `wormholeGen1`, `wormholeGen2`, `rhoL`, `rhoR`)**:
   - The spacetime $\mathcal{M} = \widehat{\mathrm{AdS}_3} / \Gamma$ has spatial topology of a pair of pants (three asymptotic boundaries, genus $0$) and fundamental group $\Gamma \cong F_2 = \langle g_1, g_2 \rangle$.
   - Given six strictly positive chiral horizon-length parameters $(\ell_1^L, \ell_2^L, \ell_3^L, \ell_1^R, \ell_2^R, \ell_3^R) \in (0, \infty)^6$, define for each chirality $I \in \{L, R\}$ the boost parameter $\alpha_I > 0$ via (`arXiv:2407.07165`, Eq. (21); `arXiv:1412.0687`, Eq. (40)):
     $$\cosh \alpha_I = \frac{\cosh \ell_3^I + \cosh \ell_1^I \cosh \ell_2^I}{\sinh \ell_1^I \sinh \ell_2^I} > 1,$$
     and the $\mathrm{SL}(2, \mathbb{R})$ generators (`arXiv:2407.07165`, Eq. (17); `arXiv:1412.0687`, Eq. (39)):
     $$g_1^I = \begin{pmatrix} \cosh \ell_1^I & \sinh \ell_1^I \\ \sinh \ell_1^I & \cosh \ell_1^I \end{pmatrix}, \qquad g_2^I = \begin{pmatrix} \cosh \ell_2^I & e^{\alpha_I} \sinh \ell_2^I \\ e^{-\alpha_I} \sinh \ell_2^I & \cosh \ell_2^I \end{pmatrix}.$$
   - By universal lifting on `FreeGroup (Fin 2)` (with generator $0 \leftrightarrow g_1$ and generator $1 \leftrightarrow g_2$), this defines group homomorphisms $\rho_L, \rho_R : F_2 \to \mathrm{SL}(2, \mathbb{R})$. The three event horizons correspond to the conjugacy classes of $g_1$, $g_2$, and $g_1 g_2^{-1}$, with lengths $h_i = \ell_i^L + \ell_i^R$ ($i = 1, 2, 3$).

2. **Boundary 1 Cauchy slice and common UV regulator (`boundaryVec`, `FiveRegionCauchySlice`, `unwrappedU`, `unwrappedV`)**:
   - Equip the first asymptotic boundary cylinder $S^1 \times \mathbb{R}$ ($\phi \sim \phi + 2\pi$) with the flat cylinder metric $ds^2 = -dt^2 + d\phi^2 = -du\,dv$, where $u = \phi + t$ and $v = \phi - t$ are left- and right-moving null coordinates.
   - Five cyclically ordered points $(u_i, v_i)$ ($i \in \{0, 1, 2, 3, 4\}$) partition a common spacelike boundary Cauchy slice into five contiguous spatial intervals $A, B, C, D, E$ if and only if
     $$u_0 < u_1 < u_2 < u_3 < u_4 < u_0 + 2\pi, \qquad v_0 < v_1 < v_2 < v_3 < v_4 < v_0 + 2\pi,$$
     which is equivalent to $\Delta \phi_i > |\Delta t_i|$ on each interval with $\sum_{i=0}^4 \Delta \phi_i = 2\pi$ and $\sum_{i=0}^4 \Delta t_i = 0$.
   - In the common flat-cylinder Fefferman–Graham regulator (`arXiv:1412.0687`, Eqs. (29) and (41)), a boundary point at null coordinate $u$ in chiral sector $\ell_1 > 0$ is represented by
     $$\vec{u}(\ell_1, u) = \sqrt{\frac{2\pi}{\ell_1}} \begin{pmatrix} \sinh\!\left(\frac{\ell_1 u}{2\pi}\right) \\[4pt] \cosh\!\left(\frac{\ell_1 u}{2\pi}\right) \end{pmatrix},$$
     satisfying $\vec{u}(\ell_1, u + 2\pi) = g_1(\ell_1)\,\vec{u}(\ell_1, u)$ and reproducing $\vec{u}(\ell_1, u_a)^\perp \cdot \vec{u}(\ell_1, u_b) = \Delta u + O((\Delta u)^3)$ at short distances.

3. **Open and closed bulk geodesic lengths and homology (`openGeodesicLength`, `closedGeodesicLength`, `homologyClass`, `IntervalCandidate`, `BoundaryCircleCandidate`)**:
   - With symplectic pairing $\omega(x, y) = x_1 y_0 - x_0 y_1$ (`symplecticPair`), the regulated length of the unique bulk spacelike geodesic in endpoint homotopy class $w \in F_2$ connecting $(u_a, v_a)$ to $(u_b, v_b)$ ($0 < u_b - u_a < 2\pi$, $0 < v_b - v_a < 2\pi$) is (`arXiv:1412.0687`, Eq. (14); `arXiv:2407.07165`, Eq. (59)):
     $$\ell_{\mathrm{open}}(u_a, u_b, v_a, v_b; w) = \log \left| \omega\bigl(\vec{u}(\ell_1^L, u_a),\, \rho_L(w)\vec{u}(\ell_1^L, u_b)\bigr) \, \omega\bigl(\vec{u}(\ell_1^R, v_a),\, \rho_R(w)\vec{u}(\ell_1^R, v_b)\bigr) \right|.$$
     (Because $\vec{u}(\ell_1, \cdot)$ parameterizes the Boundary 1 component of the domain of discontinuity of the pair-of-pants Fuchsian group $\Gamma_{L,R}$, both factors inside $|\cdot|$ are strictly non-zero and of the same sign for every $w \in F_2$.)
   - Every closed bulk geodesic corresponds to the conjugacy class of an element $z \in F_2$, with length (`arXiv:1412.0687`, Eq. (15); `arXiv:2407.07165`, Eq. (60)):
     $$\ell_{\mathrm{closed}}(z) = \operatorname{arcosh}\!\left(\frac{|\operatorname{Tr} \rho_L(z)|}{2}\right) + \operatorname{arcosh}\!\left(\frac{|\operatorname{Tr} \rho_R(z)|}{2}\right).$$
   - By the Hurewicz isomorphism $H_1(\mathcal{M}; \mathbb{Z}) \cong F_2^{\mathrm{ab}} \cong \mathbb{Z}^2$ (`homologyClass`), an open geodesic $w \in F_2$ together with a finite list of closed geodesics $(z_1, \dots, z_m)$ is homologous to a single connected interval on Boundary 1 (`IntervalCandidate`) iff $\mathrm{ab}(w) + \sum_{j=1}^m \mathrm{ab}(z_j) = (0, 0)$. For the entire Boundary 1 circle $ABCDE$ (`BoundaryCircleCandidate`), which has empty boundary and homology class $(1, 0)$, a list of closed geodesics $(z_1, \dots, z_m)$ is homologous to $ABCDE$ iff $\sum_{j=1}^m \mathrm{ab}(z_j) = (1, 0)$.

4. **Target theorem (`five_region_cyclic_hrt_three_boundary_wormhole`)**:
   - Note that for consecutive intervals $A, B, C, D, E$ partitioning $S^1$, every consecutive pair ($AB, BC, CD, DE, EA$) and every consecutive triple ($ABC, BCD, CDE, DEA, EAB$) is a single connected interval (`consecutivePairArea` for $i \mapsto i + 2$, `consecutiveTripleArea` for $i \mapsto i + 3$), while $ABCDE$ is the full Boundary 1 circle (`circleCandidateArea`).
   - Since HRT geodesic lengths in $\widehat{\mathrm{AdS}_3}/\Gamma$ are discrete and attain their minima, the five-region cyclic inequality $\sum_{i=0}^4 S(\text{triple}_i) \ge \sum_{i=0}^4 S(\text{pair}_i) + S(ABCDE)$ is stated directly without `sInf` default-value conventions: there exist homologous candidates `pairCand : Fin 5 → IntervalCandidate` and `circleCand : BoundaryCircleCandidate` whose total regulated length is less than or equal to the total regulated length of any choice `tripleCand : Fin 5 → IntervalCandidate`.

---

## Submission format and verification

Submit a single Lean 4 file `Solution.lean` proving `five_region_cyclic_hrt_three_boundary_wormhole` against the shared Lean v4.35.0 + Mathlib + PhysLean environment. Verification is performed by `lake comparator`, which checks that `Solution.lean` compiles cleanly, matches all declaration types in `lean/Challenge.lean` identically, and depends only on the standard Lean axioms (`propext`, `Quot.sound`, `Classical.choice`).
