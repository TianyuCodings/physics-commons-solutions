# Annular rotation domains for real conservative Hénon maps

Fix a positive integer $k$ and an ordered list of degrees $d_0,\ldots,d_{k-1}\ge 2$. For each $i$, choose real coefficients $a_{i,0},\ldots,a_{i,d_i}$ with $a_{i,d_i}\ne 0$, and choose $b_i\in\mathbb R\setminus\{0\}$. Set

$$
P_i(x)=\sum_{m=0}^{d_i} a_{i,m}x^m,\qquad
H_i(x,y)=(P_i(x)-b_i y,x),\qquad f=H_0\circ\cdots\circ H_{k-1}.
$$

Each factor has inverse $(u,v)\mapsto(v,(P_i(v)-u)/b_i)$ and Jacobian determinant $b_i$. The conservative coefficient space is the subset given by $|\prod_i b_i|=1$ and the above nonzero constraints. It carries the Euclidean subspace topology in the coordinates $(a_{i,m},b_i)$. The absolute value permits both orientations.

An annular rotation domain of $f$ is an open subset $A$ of the real plane homeomorphic to the annulus $1<x^2+y^2<4$, with $f(A)=A$ and $f^n(z)\ne z$ for every $z\in A$ and every integer $n\ge 1$.

## Lean targets

- `PC001578.exists_annular_rotation_domain` asks for some positive $k$, degree list, and conservative coefficient tuple whose map has an annular rotation domain.
- `PC001578.exists_open_annular_rotation_domain_family` asks for a positive $k$ and one fixed degree list such that a nonempty relatively open subset of its conservative coefficient space consists entirely of tuples with this property. The annulus may depend on the tuple.

`Coefficients` is the finite product of coefficient arrays and the $b_i$. `IsConservative` tests exact degrees and the absolute determinant condition. `ConservativeCoefficients` is the subtype with the product subspace topology. `factor` evaluates the displayed polynomial sum and `henon` applies the factors in the displayed composition order. `OpenAnnulus` carries its real-plane subspace topology. `HasAnnularRotationDomain` requires openness, a homeomorphism with that annulus, equality of the image with the domain, and aperiodicity at all positive iterates.

Submit `Solution.lean` with the definitions and proofs of the named targets. These are affirmative targets for the two parts of the question. The openness target implies existence by choosing any tuple in the open set. A proof of existence alone answers the first part.

**Published status.** Berger poses these two questions in §2.3, Question 4. Krikorian's related construction in §2, Theorems A and A′, has complex Jacobian $e^{2\pi i\beta}$ for real $\beta$ near $1/3$ and gives domains in $\mathbb C^2$. [Hénon maps: a list of open problems, arXiv:2312.03907](https://arxiv.org/abs/2312.03907), [Krikorian, arXiv:2511.01044](https://arxiv.org/abs/2511.01044).
