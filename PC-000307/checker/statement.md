# Amortized circuit cost of preparing many copies of a quantum state

Write \([m]=\{0,\dots,m-1\}\). An \(m\)-qubit pure state is a ket with amplitudes \(\psi(z)\in\mathbb C\) for \(z\in\{0,1\}^{[m]}\), normalized by \(\sum_z |\psi(z)|^2=1\). To prepare \(r\) copies with \(a\) ancillas, use output wires indexed by \([r]\times[m]\) and ancilla wires indexed by a disjoint copy of \([a]\). All wires start in the computational all-zero ket.

A circuit is a finite list, applied from first gate to last. It may apply any matrix in \(U(2)\) to any wire at zero cost, or a CNOT at cost one to any ordered pair of distinct wires. CNOT flips the target bit exactly when the control bit is 1. The output must equal \(\psi^{\otimes r}\otimes |0\rangle^{\otimes a}\) as a ket. This is equivalent in CNOT cost to equality up to global phase. A scalar single-qubit unitary can correct the phase on any wire, using an extra clean wire when the register is empty.

Let \(C_\psi(r)\) be the minimum CNOT count over all such circuits and all finite \(a\geq 0\). The cost is a dimensionless gate count. The proof target is the affirmative answer to the uniform polynomial-bound question

\[
\exists K,d\in\mathbb N\quad \forall m\in\mathbb N\quad \forall\psi\text{ as above},\qquad
\limsup_{r\to\infty}\frac{C_\psi(r)}{r}\leq K(m+1)^d.
\]

The limit takes positive integer copy counts with \(m\) and \(\psi\) fixed. The same \(K,d\) apply to every \(m\) and \(\psi\). The form \(K(m+1)^d\) suffices for any polynomial upper bound on nonnegative integers. For a polynomial of degree \(d\), one can choose \(K\) at least the sum of the absolute values of its coefficients.

**Published record.** Kretschmer proves \(C_\psi(r)\leq (1+o(1))2^m\) for arbitrary \(m\)-qubit \(\psi\) when \(\log_2 r=o(m/\log m)\) as \(m\to\infty\). This is a bound on the total count. For unrestricted \(r\) at fixed \(m\), independent preparation gives \(C_\psi(r)\leq rC_\psi(1)\), and §5 asks about mass production for much larger \(r\). [Kretschmer, arXiv:2212.14399v2, Theorem 1](https://arxiv.org/abs/2212.14399), [TQC 2023, §4 Theorem 1 and §5](https://doi.org/10.4230/LIPIcs.TQC.2023.10)

## Lean correspondence

| Lean definition | Mathematical meaning |
| --- | --- |
| `Ket`, `PureState` | Computational-basis amplitude functions on Boolean strings, with unit squared norm for input states. |
| `Wire`, `zeroKet` | The disjoint output and ancilla index sets and the basis ket with every wire zero. |
| `Gate` | A one-wire unitary matrix, or a CNOT with distinct control and target. |
| `Gate.apply` | At output string \(x\), a single-wire gate on \(q\) sums the two input amplitudes at \(x[q\leftarrow b]\), weighted by \(U_{x(q),b}\). A CNOT uses the amplitude at the unique preimage of \(x\) under the controlled flip. |
| `cleanCopyKet` | The product of the \(r\) block amplitudes when every ancilla bit is zero, and zero at all other strings. |
| `Gate.isCnot`, `cnotCost` | Count the CNOT constructors in each finite gate list. The cost is the infimum of those natural counts over all lists whose forward action on `zeroKet` equals `cleanCopyKet` and over all \(a\). |
| `uniform_polynomial_amortized_cnot_cost` | `Filter.limsup` along `Filter.atTop`, using \(r+1\) to index every positive copy count. The polynomial value is computed in \(\mathbb N\) and cast into the cost domain. |

The cost domain is the extended nonnegative reals. A nonempty set of natural counts attains its least value, and an empty feasible set has cost \(+\infty\). In the circuit model, exact state synthesis and independent preparation give a finite bound \(C_\psi(1)\) on the cost per copy for fixed \(\psi\), so the limsup agrees with the usual real one. [Kretschmer, TQC 2023, §4 Theorem 1 and its state-preparation construction](https://doi.org/10.4230/LIPIcs.TQC.2023.10)
