# Can an exact catalyst activate genuinely bound multiqubit magic?

For $n$ qubits, use the computational basis $\{0,1\}^n$. A state is a positive semidefinite complex matrix of trace one on that basis. It is pure exactly when it is idempotent. The signed Hermitian Paulis are the tensor products of $I,X,Y,Z$ with overall sign $\pm 1$. On one qubit, $I$ is the identity, $X$ exchanges the two basis states, $Y=iXZ$, and $Z=\operatorname{diag}(1,-1)$. A Clifford is a unitary whose conjugation permutes this signed set. The stabilizer polytope is the real convex hull of the projectors onto $U|0^n\rangle$ for Clifford $U$. A state outside this polytope is nonstabilizer.

A protocol is a finite circuit with adaptive classical control. Each step can apply a Clifford, append a stabilizer state, discard a register by partial trace, or make a signed Pauli measurement with projectors $(I\pm P)/2$. Both measurement outcomes have continuations. A terminal leaf emits a classical label. The unnormalized output $B_b$ for label $b$ is the sum of the leaf operators for that label, and its probability is $p_b=\operatorname{tr}(B_b)$. One can retain the full transcript by using distinct labels. A shared label represents outcomes that are classically discarded. A heralded success is a designated label with $p_b>0$.

A mixed state $\rho$ of at least two qubits is **asymptotically bound** if it is nonstabilizer and for every fixed pure nonstabilizer qubit target $T$ there is a real $u_T<1$ such that for every copy count $m$ and every nonzero-probability output of a stabilizer protocol on $\rho^{\otimes m}$ that outputs one qubit,

$$
    \operatorname{tr}(T B_b) \le u_T p_b .
$$

Dividing by $p_b>0$ gives the bound on the squared fidelity of the normalized output to the pure target. The bound is uniform over copy counts, protocols, and outcomes, and can depend on $T$.

**Target theorem.** For every asymptotically bound $\rho$, every fixed nonstabilizer catalyst $\eta$ on a finite qubit register, and every pure nonstabilizer qubit target $T$, the following protocol sequence is impossible. For each positive $m$ the protocol takes $\rho^{\otimes m}\otimes\eta$, and there are output qubit states $\sigma_m$ with $\sigma_m\to T$. The success branch has $B_s=p_s(\sigma_m\otimes\eta)$ with $p_s>0$. Every recorded branch $b$ with $p_b>0$, including failure, has $B_b=p_b(\omega_b\otimes\eta)$ for some qubit state $\omega_b$. This equality fixes the entire catalyst state and enforces independence from both the output qubit and the classical label.

Extra quantum outputs can be discarded, and a failure with no output qubit can append a fresh stabilizer qubit. A sequence defined on a strictly increasing subsequence of copy counts can discard extra input copies between those counts. For the finitely many smaller counts, it can return the catalyst alongside a fresh stabilizer qubit. The theorem allows the success probabilities to tend to zero.

## Lean correspondence

- `Bits`, `Operator`, `State`, and `IsPure` encode the computational basis, matrix space, density operator, and purity. `tensor` and `tensorPower` use Kronecker products with concatenated bit strings. `partialTraceRight` sums over the common basis index of the trailing register.
- `pauliFactor`, `pauliString`, and `IsSignedPauli` implement the four local matrices and their signed tensor products. `IsClifford` uses Mathlib's unitary condition and normalization of this set. `zeroProjector`, `stabilizerPolytope`, and `IsPureNonstabilizer` define the Clifford orbit and its real convex hull.
- `Protocol.branch` propagates unnormalized operators through both continuations of each measurement and collects the requested terminal label. Clifford swaps permit operations on any wire location. `branchProbability` is the real trace, which is real and nonnegative on these outputs.
- `IsAsymptoticallyBound` quantifies over all unaided protocols. `ReturnsExactly` tests the product identity on each nonzero branch. `CatalyticallyDistills` fixes the catalyst before choosing the sequence, counts copies as $i+1$, and expresses convergence in the matrix topology. In fixed finite dimension, this is equivalent to convergence in trace norm.
- `noExactCatalyticActivation` is the universal impossibility alternative. A `Solution.lean` proof must have this elaborated type and its definitions for `lake comparator`.

**Published record.** Kitzinger, Eisert and Kunjwal construct genuinely bound multiqubit states and prove a uniform fidelity gap for their family. Their Discussion asks about catalytic activation. Campbell's earlier Theorem 1 gives exact catalysis for a different input, while Theorems 3 and 4 use consumed activators. [arXiv:2611.34872, Theorem 2, Eq. (16), Proposition 5 and Discussion](https://arxiv.org/abs/2611.34872), [arXiv:1010.0104, Theorems 1, 3 and 4](https://arxiv.org/abs/1010.0104)
