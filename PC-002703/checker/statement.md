# Volume-uniform spectral flow for power-law spin interactions

This target formalizes the finite-volume spectral-flow question in part (i) over the range \(\alpha>2D+2\). It asks whether every uniformly gapped two-body spin path in that range admits exact ground-state transport by a generator with a positive polynomial interaction moment bounded independently of the box size.

**Published record.** Teufel and Wessel give a finite-volume spectral flow with this kind of locality for a two-body termwise exponent \(\alpha_{\mathrm{tb}}>3D+1\). The exponent here is the decay of each individual pair term, as in their introduction. The generator condition uses their interaction norm with support weight \(n=1\). A result for the target range would give, for example, a volume-uniform flow for \(\alpha=8.5\) in \(D=3\), where the cited guarantee is \(\alpha>10\). [arXiv:2507.03319, §1, Eq. (5), Theorem 9 and discussion](https://arxiv.org/abs/2507.03319)

## Spin path

For integers \(D,L\ge1\) and local dimension \(q\ge2\), use the box \(\Lambda=\{0,\ldots,L-1\}^D\) with open boundaries and nearest-neighbour graph distance \(d(x,y)=\sum_i\lvert x_i-y_i\rvert\). A configuration assigns a basis label in \(\{0,\ldots,q-1\}\) to each site. `Operator` consists of complex matrices on this configuration basis. `LocalOperator` uses the configuration basis of the support \(X\subseteq\Lambda\). Both use the Hilbert-space operator norm via Mathlib's `CStarMatrix`. `embed` tensors a local matrix with the identity on the complement, implemented by matching the two configurations there.

Let \(s\in[0,1]\) be a dimensionless path parameter. `TwoBodyPath` requires smooth self-adjoint terms \(\Phi_X(s)\) supported on singletons or pairs. Both \(\lVert\Phi_X(s)\rVert\) and \(\lVert\partial_s\Phi_X(s)\rVert\) are at most \(J(1+\operatorname{diam}X)^{-\alpha}\), with \(J>0\). The diameter of a singleton is zero. For pair distances \(r\ge1\), using \(1+r\) in place of \(r\) changes the allowable prefactor by at most \(2^\alpha\). `hamiltonian` is the sum of the embedded terms.

For each \(s\), `IsGappedGroundProjection` requires a self-adjoint idempotent \(P(s)\) of trace one and an energy \(E(s)\) with \(H(s)P(s)=E(s)P(s)\). It also requires \(H(s)-E(s)I-\Delta (I-P(s))\) to be positive semidefinite. Thus the ground state is unique up to phase, and every energy on the orthogonal complement is at least \(\Delta>0\) above it. The same gap lower bound applies throughout the path and in every volume.

## Connecting flow

`polynomial_flow_above_twoD_plus_two` fixes \(D,q,\alpha,J,\Delta\) and asks for \(\beta,C>0\) before quantifying over \(L\) and all admissible paths. Each path must admit continuous self-adjoint interactions \(\Psi_X(s)\), with possibly many-body supports, subject to `HasPolynomialMoment` at every \(x\in\Lambda\) and \(s\in[0,1]\).
\[
\sum_{X\ni x} |X|\,(1+\operatorname{diam}X)^\beta\,\|\Psi_X(s)\|\le C.
\]
This is the \(n=1\) polynomial moment that gives a volume-uniform polynomial Lieb–Robinson estimate on the unit time interval. `HasSpectralFlow` requires a unitary \(U(s)\) evolving by \(\partial_s U=-i(\sum_X\Psi_X^{\rm embedded}(s))U\) with \(U(0)=I\), in units with \(\hbar=1\). It transports the full ground projection, \(P(s)=U(s)P(0)U(s)^*\). Conjugation \(A\mapsto U(s)^* A U(s)\) is the associated automorphism of the finite-volume observable algebra. [arXiv:2507.03319, discussion after Theorem 9](https://arxiv.org/abs/2507.03319)

The target covers uniform estimates with open boundaries. Constructing a compatible infinite-volume automorphism and relating algebraically local flows to short-range local-unitary phase equivalence in part (ii) are further questions.
