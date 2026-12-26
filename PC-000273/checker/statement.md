# Two-dimensional exact codes for two errors in dimension six

Let $E$ be any complex linear subspace of the $6\times6$ complex
matrices of complex dimension two. Matrices act on column vectors in
$\mathbb C^6$ with its standard Hermitian inner product, and $A^\dagger$
denotes conjugate transpose. A code $C$ with orthogonal projector $P$
corrects $E$ if, for every $A,B\in E$, there is a scalar
$\lambda_{A,B}\in\mathbb C$ with

$$
P A^\dagger B P = \lambda_{A,B} P.
$$

Write $\alpha(E)$ for the largest dimension of such a code and
$c(e,n)$ for the minimum of $\alpha(E)$ over all $e$-dimensional
complex error spaces in dimension $n$. The target
`twoErrorCodeInDimensionSix` asks whether every such $E$ in
dimension six has a two-dimensional correcting code. A proof establishes
$c(2,6)=2$ using the upper bound below. The hypothesis on $E$ is only
its complex dimension, so the quantifier also includes error spaces
with no trace-preserving Kraus normalization.

**Record.** The documented bounds are $1\le c(2,6)\le 2$.
Theorem 1.1 and §4 give this pair explicitly, and §3 gives the upper-bound
family. The source is Zhang's 13 November 2026 review draft with
independent review pending. [Scalar compressions and asymptotically optimal tough error models](https://yuxuanzhang1995.github.io/assets/pdf/agentic/tough-error-models-v1.pdf)

## Lean correspondence

`Operator` is the complex $6\times6$ matrix space and `ErrorSpace` is
its type of complex submodules. `Module.finrank ℂ errors` is the
dimension of the submodule itself. A Hermitian idempotent $P$ is the
orthogonal projector onto its image, so `P.rank = 2` specifies the
dimension of the code. `Corrects errors P` checks the displayed
Knill–Laflamme equation, with the scalar in the same field as the
matrices and with both error operators quantified independently over
$E$. Any larger correcting subspace restricts to a correcting
two-dimensional subspace by compressing the same equation again.

Submit `Solution.lean` with the same definitions and the target
statement proved. The challenge covers the $c(2,6)=2$ branch of the
rounding problem.
