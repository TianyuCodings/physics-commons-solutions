# First-moment criterion for small-error coherence cost

Let $S$ have arbitrary positive finite dimension, Hermitian Hamiltonian $H$, and inverse temperature $\beta>0$. Energies use a common unit, with $k_{\mathrm B}=\hbar=1$. Define $\tau_X=e^{-\beta H_X}/\operatorname{Tr}(e^{-\beta H_X})$. Let $\Lambda:S\to S$ be represented by any finite Kraus family $(K_i)_i$, with

$$
\Lambda(A)=\sum_i K_i A K_i^\dagger,\qquad
\sum_i K_i^\dagger K_i=I,\qquad \Lambda(\tau_S)=\tau_S .
$$

For the coherence cost, allow any positive finite dimensions for the Gibbs bath $B$ and the resource $R$, with arbitrary Hermitian $H_B,H_R$. An implementation has a density matrix $\eta_R$, a unitary $U$ commuting with $H_{\rm tot}=H\otimes I_{BR}+I_S\otimes H_B\otimes I_R+I_{SB}\otimes H_R$, and action

$$
\widetilde\Lambda(A)=\operatorname{Tr}_{BR}\!\big[U(A\otimes\tau_B\otimes\eta_R)U^\dagger\big].
$$

The worst-case error is the supremum of $D_F((\mathrm{id}\otimes\widetilde\Lambda)(\rho),(\mathrm{id}\otimes\Lambda)(\rho))$ over density matrices $\rho$ on $S$ and any finite reference. The state distance is $D_F(A,B)=\sqrt{1-f(A,B)^2}$, where $f(A,B)=\operatorname{Tr}\sqrt{\sqrt A\,B\,\sqrt A}$ is root fidelity. With $\eta_R=\sum_i p_i |e_i\rangle\langle e_i|$, the resource cost is

$$
F(\eta_R,H_R)=
2\sum_{i,j:\,p_i+p_j>0} \frac{(p_i-p_j)^2}{p_i+p_j}
\big|\langle e_i|H_R|e_j\rangle\big|^2 .
$$

It has units of energy squared. $F_c^\epsilon(\Lambda)$ is the infimum of this cost over implementations with worst-case error at most $\epsilon$, with infimum $+\infty$ for an empty feasible set.

## Target

Test whether a Hermitian matrix $X$ on the Kraus index space satisfies the following equation.

$$
\sum_i K_i^\dagger H K_i+\sum_{i,j} X_{ij}K_i^\dagger K_j=H .
$$

Equivalently, $V\psi=\sum_i K_i\psi\otimes |i\rangle$ is a Stinespring isometry and $V^\dagger(H\otimes I+I\otimes X)V=H$. Feasibility is independent of the chosen Kraus family. Every such dilation is obtained from a minimal one by an environment isometry $W$. A solution compresses by $W^\dagger X W$ to the minimal environment, and a solution on the minimal environment lifts by $X\mapsto W X W^\dagger$.

The Lean target asks for both implications. If the equation is feasible, every sufficiently small $\epsilon>0$ admits an implementation with $F(\eta_R,H_R)\le C/\epsilon$. If it is infeasible, every sufficiently small $\epsilon>0$ admits an implementation with $F(\eta_R,H_R)\le C/\epsilon^2$ and every implementation with that error tolerance has $F(\eta_R,H_R)\ge c/\epsilon^2$. The constants $c,C$ and the error window are positive and may depend on the channel, Hamiltonian and temperature. This is the small-positive-error coherence sub-question for arbitrary same-system Gibbs-preserving channels and unbounded finite register sizes. The broader problem also asks for the exact finite-cost criterion in the feasible branch, optimal constants, costs at other errors and battery work accounting.

**Published benchmark.** For two orthogonal density matrices $\mathbb P=\{\rho_1,\rho_2\}$ recoverable by a common channel after $\Lambda$, Tajima and Takagi's Theorem 1, Eq. (8), gives $\sqrt{F_c^\epsilon}\ge\mathcal C(\Lambda,\mathbb P)/\epsilon-4\Delta(H)$ in the same-system case. Here $\mathcal C$ is the Hilbert–Schmidt norm of $\sqrt{\rho_1}(H-\Lambda^\dagger(H))\sqrt{\rho_2}$ and $\Lambda^\dagger$ is the trace dual. Their general upper bound in Theorem 5, Eq. (13), is $\sqrt{F_c^\epsilon}\le\Delta(H_{\rm dil}-U_{\rm dil}^\dagger H_{\rm dil}U_{\rm dil})/(2\epsilon)+\sqrt{2}\,\Delta(H_{\rm dil})$. Here $U_{\rm dil}$ is a unitary dilation of $\Lambda$ with the environment initialized in a pure energy eigenstate, $H_{\rm dil}$ is the Hamiltonian of the system plus that environment, and $\Delta$ is the largest eigenvalue minus the smallest. The paper uses the closure convention in note [42]. [Tajima and Takagi, arXiv:2404.03479v3](https://arxiv.org/html/2404.03479v3)

## Lean correspondence

- `krausChannel` and `IsTracePreserving` express complete positivity by Kraus form and trace preservation by the Kraus sum. The theorem hypothesis `hGP` fixes the normalized Gibbs matrix computed by `gibbsState`.
- `AchievableCoherence` quantifies over all finite bath and resource sizes, their Hamiltonians, the resource density matrix and the implementing unitary. `totalHamiltonian`, `assistedChannel` and `partialTraceRight` express the conserved observable and the induced channel in $S\otimes(B\otimes R)$ coordinates.
- `ChannelErrorAtMost` evaluates every reference block of each channel and uses Mathlib's positive-semidefinite predicate to specify the unique square roots in `PurifiedDistanceAtMost`. `HasQuantumFisherInformation` evaluates the spectral formula with the zero-denominator terms omitted.
- `HasFirstMomentMatch` is the equation above. `CoherenceUpperBound` requires an actual feasible implementation and `QuadraticCoherenceLowerBound` ranges over all feasible implementations. This expresses the bounds without an attainment assumption for the infimum.
