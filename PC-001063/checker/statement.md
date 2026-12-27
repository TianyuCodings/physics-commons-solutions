# Amortized CNOT count for many parallel copies of a unitary

For an $m$-qubit unitary $V$, let $C(V)$ be the least number of CNOT gates in any finite circuit that implements $V$ exactly up to one global phase. The gate set contains every single-qubit unitary and CNOT on every ordered pair of distinct wires. Only CNOTs contribute to the count. An arbitrary finite number of ancillary qubits may be used. They start in $|0\rangle$ and must all be returned to $|0\rangle$ for every data input.

Does there exist a polynomial $p$ such that for every $n$ and every $U\in U(2^n)$,

$$
  \lim_{r\to\infty}\frac{C(U^{\otimes r})}{r} \le p(n)?
$$

Here $r$ runs over the positive integers and $n,U$ are held fixed. The circuit acts jointly on all $r$ data registers and its ancillary wires. The count is dimensionless.

## Lean statement

`BitString n` indexes the computational basis by functions from `Fin n` to `Bool`. `Gate` and `gateMatrix` embed a unitary on one wire or the CNOT basis permutation on two wires. `circuitMatrix` composes a finite list of these gates and `cnotCount` counts its CNOT constructors. `parallelPower` gives each entry of $U^{\otimes r}$ as the product of the corresponding entries on the $r$ registers.

`cleanImplements` compares every entry in the columns with zero ancillary input. It requires the amplitudes to vanish in rows with nonzero ancillary output and to agree with the target times a single unit-modulus scalar in the remaining rows. Linearity gives the same rule on arbitrary superpositions. `cnotCost` takes the infimum over natural-number counts of these circuits in the extended nonnegative reals. A nonempty set of counts has a least element, and an empty set has cost infinity. Exact universality ensures the set is nonempty for the unitaries in the problem. [Shende, Bullock and Markov, *Synthesis of Quantum-Logic Circuits*, DOI 10.1109/TCAD.2005.855930](https://doi.org/10.1109/TCAD.2005.855930)

The full target `amortized_cnot_polynomial` asks for natural constants `K` and `d` before quantifying over `n` and `U`. Every polynomial bound on nonnegative integers is dominated by some $K(n+1)^d$. The sequence indexed by `r + 1` runs through the positive copy counts, and the displayed bound forces the limit to be finite. Submit `Solution.lean` with the matching definitions and a proof of that theorem for the Lean comparator.

## Published benchmark

Kretschmer's Theorem 2 gives a total count of at most $(5/2+o(1))4^n$ CNOTs for $r=2^{o(n/\log n)}$ as $n\to\infty$. Section 5 asks about larger copy counts. [arXiv:2212.14399, Theorem 2 and §5](https://arxiv.org/abs/2212.14399) · [TQC 2023 proceedings, DOI 10.4230/LIPIcs.TQC.2023.10](https://doi.org/10.4230/LIPIcs.TQC.2023.10)
