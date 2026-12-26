# Noise-robust device-independent self-testing of arbitrary quantum unitary gates

Construct a test for every unitary \(U\) on \(N\ge 2\) qubits. This challenge checks the sub-question with **arbitrary finite physical dimensions**, using the independent-source topology below. A solution would give a dimension-uniform robustness theorem for every complex unitary target in that topology.

## Network and data

For each site \(i\), one source distributes a density matrix \(\rho_i\) on \(A_i\otimes Q_i\) and a second source distributes \(\sigma_i\) on \(R_i\otimes B_i\). The \(2N\) sources are independent. The central device acts on \(Q=\bigotimes_i Q_i\). The reference route passes \(Q\) through the identity, and the gate route passes it through an unknown completely positive trace-preserving map \(G:Q\to Q\). Both routes use the same labeled physical ports. A channel may move the state outside the support of the reference source.

For each setting, each reference laboratory measures \(A_i\), each repeater jointly measures \(Q_iR_i\), and one receiver jointly measures \(B=\bigotimes_i B_i\). The sources and measurement operators are shared between routes, and the gate has no access to the measurement settings. Each device has finitely many settings and outcomes. All outcomes are included in the statistics. The test chooses the setting and outcome counts and the ideal POVMs. The ideal source on each edge is the Bell pair \((|00\rangle+|11\rangle)/\sqrt{2}\). The ideal gate route applies \(U\) to the ideal \(Q\) ports.

Write \(\rho_{AQ}=\bigotimes_i\rho_i\) and \(\sigma_{RB}=\bigotimes_i\sigma_i\), with factors ordered by register. The conditional probability of joint outcome \(o\) at joint setting \(x\) on route \(G\) is

\[
p^G(o\mid x)=\operatorname{Re}\operatorname{tr}\left[
M_{x,o}\left((\mathrm{id}_A\otimes G)(\rho_{AQ})\otimes\sigma_{RB}\right)\right],
\]

where \(M_{x,o}\) is the tensor product of the chosen effects, after grouping factors by register. The same rule with \(G=\mathrm{id}_Q\) gives the reference probabilities. Let \(\varepsilon_0\) and \(\varepsilon_1\) be the maximum, over joint settings on each route, of the total variation distance \(\tfrac12\sum_o |p(o\mid x)-p_\mathrm{ideal}(o\mid x)|\) to its ideal table. The noise parameter is \(\varepsilon=\max(\varepsilon_0,\varepsilon_1)\). These distances and the fidelities are dimensionless.

With the ideal hardware fixed, equality of the complete gate-route tables for \(V\) and \(U\) must imply \(V=e^{i\theta}U\) for any other unitary \(V\). This is the phase-sensitivity requirement in the fixed ideal frame.

## Calibration and robustness

Let \(D=2^N\), \(|\Phi_D\rangle=D^{-1/2}\sum_x |x,x\rangle\), and \(J(C)=(\mathrm{id}\otimes C)(|\Phi_D\rangle\langle\Phi_D|)\) for an input of \(N\) qubits. Let \(|U\rangle=(I\otimes U)|\Phi_D\rangle\) and use root Choi fidelity \(F_U(C)=\sqrt{\langle U|J(C)|U\rangle}\). The basis for conjugation is the computational basis on all \(N\) qubits.

For each physical realization of the reference route, choose product CPTP maps \(L=\bigotimes_i L_i\) from \(A_i\) to a reference qubit at each site, \(I_{\mathrm{enc}}=\bigotimes_i I_i\) from ideal qubits to \(Q_i\), and \(O=\bigotimes_i O_i\) from \(Q_i\) to ideal output qubits. The choices may depend on the reference realization and the chosen test, and are fixed before quantifying over the physical gate \(G\).

Supply a computable nonnegative integer threshold function \(m(N,k)\) for all precisions \(k\ge 0\). For \(\varepsilon_0\le 2^{-(m(N,k)+k)}\), the trace distance between \(J(I_{\mathrm{enc}})\) and \((L\otimes\mathrm{id}_Q)(\rho_{AQ})\) must be at most \(2^{-k}\), and \(F_{I_D}(O\circ I_{\mathrm{enc}})\) must be at least \(1-2^{-k}\). These conditions tie the encoding to the reference source and check the identity in the same extracted frame. For every gate \(G\) and every \(k\) with \(\varepsilon\le 2^{-(m(N,k)+k)}\), require

\[
\max_{W\in\{U,\overline{U}\}}
F_W(O\circ G\circ I_{\mathrm{enc}})\;\ge\;1-2^{-k}.
\]

Equivalently the error bound \(g_N(\varepsilon)\) is the minimum of \(1\) and the eligible \(2^{-k}\), with \(g_N(0)=0\). For positive \(\varepsilon\), eligibility implies \(2^{-k}\ge\varepsilon\), so only finitely many \(k\) need checking. Each fixed \(k\) becomes eligible for sufficiently small \(\varepsilon\), hence \(g_N(\varepsilon)\to 0\) as \(\varepsilon\to 0\). The modulus is uniform in \(U\), the physical dimensions and the physical realization.

## Lean correspondence

| Definition | Physical meaning |
| --- | --- |
| `Register`, `Qubits`, `Dimensions` | Product bases for unbounded positive integer port dimensions and for the ideal qubits |
| `Density`, `POVM`, `Channel` | Positive unit-trace states, positive effects summing to identity, and Kraus matrices with \(\sum_j K_j^\dagger K_j=I\) |
| `Sources`, `inputState`, `auxiliaryState` | Independently distributed pairs and their tensor products |
| `TestSize`, `Measurements`, `jointEffect`, `correlations` | Finite settings and outcomes, the local and joint detectors, and the Born-rule table |
| `idealSources`, `unitaryOutput`, `ResolvesPhases` | Ideal Bell sources, the ideal gate route, and identification of a unitary up to overall phase in the ideal frame |
| `maxTV` | Maximum total variation distance over all settings with every joint outcome included |
| `Interfaces`, `encodedChoi`, `effectiveChoi` | Product reference extraction, encoding and decoding, and their action on a normalized Choi input |
| `TraceDistanceAtMost`, `choiFidelity` | Trace distance as the supremum of absolute probability differences over effects \(0\preceq M\preceq I\), and root fidelity to the pure target Choi state |
| `robust_unitary_network` | The computable modulus, phase-sensitive test, reference calibration, and uniform gate guarantee. `u.map star` conjugates every matrix entry of a single full-register unitary. |

## Literature benchmark

**Published arbitrary-gate benchmark.** Sarkar's Theorem 2 in the full DI network is an ideal-data result. Its Appendix B, Eq. (40), states identification of the target gate or its conjugate on the certified support, corresponding to unit Choi fidelity at exact identification. The Outlook poses robustness to imperfect statistics. [Sarkar, Phys. Rev. Lett. (2026), DOI 10.1103/m1tx-9mx1](https://doi.org/10.1103/m1tx-9mx1), [arXiv:2508.20185, Theorem 2 and Outlook](https://arxiv.org/abs/2508.20185).

**Robust special case.** Han et al. give a gate-level root Choi-fidelity lower bound for Boolean-phase gates in Sec. IV.3, Eq. (49). It is \(\max(0,\cos(\arccos\sqrt{1-c_Z\delta_0}+\arccos\sqrt{1-c_Z\delta_1}))\) when both square roots are defined, with \(c_Z=3(1+\sqrt2)/8\) from Eq. (27) and Bell deficits \(\delta_0,\delta_1\) from Eqs. (37)–(38). Sec. V.3, Eq. (58), uses \(c_{\rm CCZ}=(4+5\sqrt2)/16\) for CCZ. Both benchmarks are specific to a structured family of real diagonal gates and the Bell deficits of their experiment. [Han et al., arXiv:2609.09836](https://arxiv.org/abs/2609.09836).
