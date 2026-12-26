# Projective versus POVM steering from Alice to Bob

Find positive integers \(d_A,d_B\) and a bipartite state \(\rho_{AB}\) on
\(\mathbb C^{d_A}\otimes\mathbb C^{d_B}\) with marginals satisfying
\(\rho_A\ne I_{d_A}/d_A\) or \(\rho_B\ne I_{d_B}/d_B\). The same
state must admit one local hidden-state model for all Alice projective
measurements and have a family of Alice POVMs whose assemblage rules out
every local hidden-state model. Each setting acts on a single copy of the
state and has finitely many outcomes. The family may contain arbitrarily
many settings.

## Definitions and Lean correspondence

- `Operator` uses complex matrices in orthonormal bases, with a pair of
  indices \((a,b)\) for the product basis. `DensityOperator` requires
  positive semidefiniteness and trace one. `traceOutAlice` and `traceOutBob`
  sum over the repeated index of the traced-out subsystem. In
  `HasNonmaximallyMixedMarginal`, each marginal is compared with the identity
  divided by the dimension of its ambient subsystem.
- `Measurement` is a positive operator-valued measure (POVM) with
  outcomes indexed by `Fin outcomeCount`.
  Its effects \(M_{a|x}\) are positive semidefinite and sum to the identity.
  `Measurement.IsProjective` requires idempotence and pairwise orthogonality.
  Hermiticity is included in positive semidefiniteness. Projections may
  have any rank, including zero for a padded outcome.
- `assemblage` uses the Kronecker product in Alice–Bob order and computes
  \(\sigma_{a|x}=\operatorname{Tr}_A[(M_{a|x}\otimes I_B)\rho_{AB}]\).
  The matrices are unnormalized. Their traces are outcome probabilities.
- `HasLocalHiddenStateModel` quantifies over one Borel probability measure
  \(\mu\) on the normalized Bob states \(\tau\) for the whole family of
  measurements. For each setting \(x\), the real-valued functions
  \(p(a\mid x,\tau)\) are measurable, lie in \([0,1]\), and sum to one
  over \(a\) at each \(\tau\). The model requires
  \(\sigma_{a|x}=\int p(a\mid x,\tau)\,\tau\,d\mu(\tau)\) for every
  outcome and setting. The Lean predicate states the equality entry by
  entry and requires integrability. The entries of a positive semidefinite
  trace-one matrix have modulus at most one, so this integrability holds
  for measurable responses on a probability space. The usual Bob marginal
  condition follows by summing the equations over the outcomes of any
  setting, since the effects sum to the identity.

An ensemble with hidden labels \(\lambda\) and probability law \(\nu\)
gives a measure \(\mu\) by pushing \(\nu\) forward under
\(\lambda\mapsto\tau_\lambda\). For each setting and outcome, push forward
the weighted measure \(p(a\mid x,\lambda)\,d\nu(\lambda)\) by the same map.
These measures are dominated by \(\mu\) and sum to \(\mu\) for each
setting. Their Radon–Nikodym derivatives give the response probabilities
on Bob states and reproduce the same integrals. For each setting the
probabilities can be normalized on a null set by assigning probability one
to one outcome there. This permits arbitrary hidden-label spaces and
continuous ensembles.

## Target and published benchmark

The registered theorem `exists_projective_povm_steering_separation`
states the affirmative answer. Its projective clause uses the set of all
projective measurements. Its POVM clause negates the entire model
predicate for a single family, so it quantifies over every possible Bob
measure and response. Submit `Solution.lean` with matching definitions
and a proof of the registered theorem. The negative answer would be the
logical negation of this existential statement.

For comparison, the two-qubit Werner family
\(\rho_W(r)=r|\Psi^-\rangle\langle\Psi^-|+(1-r)I_4/4\) with
\(0\le r\le 1\) has the exact common PVM and POVM unsteerability bound
\(r\le 1/2\). The visibility \(r\) is dimensionless. Both Werner marginals
equal \(I_2/2\). The registered theorem asks for an existence proof in the
asymmetric case. [Zhang and Chitambar, arXiv:2309.09960, §I, Figure 1 and Lemma 1](https://arxiv.org/abs/2309.09960)
