# Polynomial non-integrability of planar magnetic billiards

Let $\Omega$ be a bounded, connected, open subset of the Euclidean plane whose frontier is a smooth simple closed curve $\gamma$. Suppose $\gamma$ is noncircular. For every field magnitude $\beta>0$, prove that every polynomial first integral is constant on the transverse collision phase space defined below. The theorem quantifies over every finite polynomial degree.

**Record.** Bhandari proves circular rigidity throughout the strong-field regime $0<r=1/\beta<r_0(\gamma)/2$, where $r_0(\gamma)$ is the maximal embedded tubular radius of the boundary. This covers general smooth Jordan tables in that regime and removes the possible strong-field exceptions in the 2020 result. Earlier weak-field work excludes all but finitely many magnitudes in the convex weak-field setting $0<\beta<\min_\gamma\kappa$, with $\kappa$ the positively oriented boundary curvature. [Bhandari, arXiv:2609.18937v2, §1, Eq. (1.2) and Theorem 1.1](https://arxiv.org/abs/2609.18937v2), [Bialy, Mironov and Shalom, arXiv:2001.02119, §1 and Corollary 1.2](https://arxiv.org/abs/2001.02119), [Bialy and Mironov, arXiv:1605.03372, §§1.1 and 1.4, Corollary 1.6](https://arxiv.org/abs/1605.03372).

## Definitions and correspondence with Lean

- $\mathbb C$ denotes the Euclidean plane with coordinates $(\operatorname{Re},\operatorname{Im})$, and a `PhasePoint` is a pair $(x,v)$ of position and velocity. `Table` requires $\gamma:\mathbb R\to\mathbb C$ to be smooth, regular, 1-periodic, and injective on $[0,1)$, with image equal to the frontier of $\Omega$. This is a parametrization of a smooth Jordan boundary. `Circular` means the boundary equals a Euclidean circle of positive radius.
- `quarterTurn` is $Jv=iv$, a counterclockwise quarter turn. Length and time units are chosen so the speed is 1 and $\beta$ is the angular speed, with Larmor radius $1/\beta$ and angle in radians. The orientation of the plane can be chosen so the field turns $v$ counterclockwise. For signed time $t$, `freeFlow` sends $(x,v)$ to

  $$
  v_t=e^{i\beta t}v,\qquad x_t=x+\beta^{-1}(Jv-Jv_t).
  $$

  The center $x+\beta^{-1}Jv$ stays fixed. `dot` is the real Euclidean dot product.
- At $x=\gamma(s)$, let $w=\gamma'(s)$. `RegularImpact` requires $|v|=1$ and $v\cdot Jw\ne0$. `reflect` gives $2(v\cdot w)w/(w\cdot w)-v$, the specular reflection across the tangent line. This rule applies for either orientation of the boundary parametrization.
- `ArcFromImpact` follows the free flow from a transverse impact to a second point, in either time direction. Every intermediate position lies in the open table, and the endpoint is interior or transverse, with time zero allowed. Thus `collisionPhase` includes transverse impact states and the interior states linked to a transverse impact along a free arc. In particular, it includes the interior portion adjacent to a transverse impact even if the opposite end of that flight grazes the boundary. `sweptRegion` is the position projection of `collisionPhase`.
- For $N\in\mathbb N$, `polynomialValue` evaluates $\Phi(x,v)=\sum_{i+j\le N}a_{ij}(x)(\operatorname{Re}v)^i(\operatorname{Im}v)^j$. Smoothness up to the swept boundary is expressed by `ContDiffOn ℝ ∞` on the closure of `sweptRegion` for every coefficient in the sum. `IsFirstIntegral` requires equality of $\Phi$ at each arc endpoint with its value at the anchoring impact and equality of the pre- and post-reflection values. Comparing all endpoints to their impact gives constancy along each free arc.

`polynomial_integral_constant_of_noncircular` asks for pairwise equality of $\Phi$ on the entire collision phase space. It uses every positive $\beta$ and every smooth Jordan table. For background on the collision and polynomial conventions, see [Bialy, Mironov and Shalom, arXiv:2001.02119, §§2.2–2.3, Definition 2.2 and Eq. (4)](https://arxiv.org/abs/2001.02119).

To submit a solution, provide `Solution.lean` with the same definitions and theorem statement and replace the theorem's proof placeholder with a Lean proof. The Lean comparator checks the declarations and the proof.
