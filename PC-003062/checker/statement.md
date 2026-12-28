# A uniform local-norm obstruction for exact PXP parents

Prove `pxpFixedRangeNormObstruction`. For every integer interaction range $r\ge 0$ and spacing floor $g>0$, find $c(r,g)>0$ and a length $L_0(r,g)$ such that every admissible exact parent on every even ring of length $L\ge\max(2,L_0)$ has local interaction norm at least $c(r,g)$. Both constants are independent of the length and of the choice of interaction. This is the obstruction sub-question of PC-003062. It would rule out sequences of parents at fixed range with vanishing interaction norm and uniformly positive tower spacing, even along a subsequence of lengths.

## Hamiltonian and norm

Use the ring sites $0,\ldots,L-1$ with indices modulo $L$. The Hilbert space has an orthonormal basis of bit strings with no adjacent ones, including across the seam. A bit 1 is a Rydberg excitation. In energy units of the bare flip amplitude, $H_{\mathrm{PXP}}=\sum_j P_{j-1}X_jP_{j+1}$, where $P=|0\rangle\langle0|$ and $X$ flips the bit. The Lean matrix `hPXP` has one unit contribution when the column configuration can make the single-site flip to the row configuration with both neighbors in state 0.

`Interaction` assigns a complex matrix $h_B$ to the bit strings on each site subset $B$. `onChain` extends it by the identity outside $B$, so its matrix element is zero if the bit strings disagree there. `IsAdmissible` requires Hermitian terms, supported on nonempty $B$ for which all pairs have shortest ring distance at most $r$ in lattice spacings. The full sum `deformation` must preserve the blockaded space. Individual terms may mix sectors as long as the sum preserves the constraint. Taking the Hermitian part of each local term preserves a Hermitian sum and weakly decreases each norm. An empty-support scalar can be absorbed into the energy origin. `parent` restricts the deformation to the blockaded space and adds `hPXP`.

The cost represented by `interactionNorm` is

$$
\max_{j\in\mathbb Z/L\mathbb Z}\ \sum_{B\ni j}\|h_B\|_{\mathrm{op}}.
$$

The norm is induced by the Euclidean norm in the local tensor-product basis on $B$, equivalently the operator norm of the tensor extension on the full spin space. Decompositions and couplings may vary by length and position.

## Exact tower

Write $N_0=|1010\cdots\rangle$ and $N_1=|0101\cdots\rangle$, represented by `neel L 0` and `neel L 1`. `cyclicSubspace` is the complex span of $(H^*)^kN_0$ for all $k\ge0$. `HasExactNeelTower` requires $L+1$ nonzero eigenvectors of $H^*$, with real energies $E_0+k\Delta$, $0\le k\le L$, for a single $\Delta\ge g>0$. The energies are distinct, so the eigenvectors are linearly independent. Their span must equal the cyclic subspace and contain $N_1$.

Submit `Solution.lean` with the challenge definitions and the same target declaration, replacing its `sorry` with a proof. The parent construction, optimal dependence of the bound on $r$ and $g$, and leakage under $H_{\mathrm{PXP}}$ remain separate questions.

**Published record.** Sec. VII of Omiya and Müller leaves convergence of the Hermitian deformation schemes open. Their analytic benchmark is a strictly local non-Hermitian projected-pseudospin tower with spacing $\sqrt{2}$ in the flip units, given by Eq. (11) and the projector embedding in Eq. (27), with the 1D deformation in Eqs. (28)–(29). [Omiya and Müller, arXiv:2203.00658, Secs. IV, VI and VII](https://arxiv.org/abs/2203.00658)

A Hermitian finite-size benchmark is Choi et al.'s perturbation in Eq. (2), with coupling $h_2=1/2-1/\sqrt{5}$ from Eq. (S22) and reported first-revival fidelity $g(\tau)\simeq0.998$ at 32 sites. [Choi et al., arXiv:1812.05561, Eqs. (2) and (S22)](https://arxiv.org/abs/1812.05561)
