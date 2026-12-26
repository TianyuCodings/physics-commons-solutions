# Euclidean rigidity of totally integrable Minkowski billiards

Let $K\subset\mathbb R^2$ be compact and strictly convex, have a regular
$C^2$ boundary, and contain the origin in its interior. Its gauge is

$$N_K(v)=\inf\{r>0:v\in rK\}.$$

Take a regular, once-around boundary parametrization $\gamma$ of period $1$.
The phase space consists of ordered distinct boundary impacts. For a phase
point $(s,t)$, the stationary reflection law sends it to $(t,u)$ when the
derivative at $w=t$ of
$N_K(\gamma(w)-\gamma(s))+N_K(\gamma(u)-\gamma(w))$ vanishes. This is the
stationarity equation for the sum of chord lengths with respect to that
interior impact parameter. Suppose the stationary relation gives a
homeomorphism of the whole phase annulus and that the annulus admits a
topological foliation by continuous embedded circles, each invariant under
that homeomorphism and winding once around the annulus.

**Conjecture.** There exists a symmetric positive-definite real $2\times 2$
matrix $Q$ such that $N_K(v)=\sqrt{v^{\mathsf T}Qv}$ for every
$v\in\mathbb R^2$. Equivalently,
$K=\{v\in\mathbb R^2:v^{\mathsf T}Qv\le1\}$ is an ellipse centered at the
origin.

**Published record.** Bialy and Tsodikovich proved the rigidity implication
under a finite-order linear symmetry of order $k\ge3$ and a $C^1$ foliation
by rotational invariant curves on the whole phase cylinder.
[IMRN 2023, no. 5, pp. 3970–4003, DOI 10.1093/imrn/rnab366, § 1.3, Theorem 5](https://doi.org/10.1093/imrn/rnab366),
[arXiv:2106.06956](https://arxiv.org/abs/2106.06956)

The target covers the full $C^2$ conjecture above, with possibly
nonreversible gauges and arbitrary continuous essential leaves. Jin's
Theorem 1.1 treats reversible, smooth, strongly convex norms. Alvarez's
Corollary 1.4 treats possibly asymmetric gauges of $C^\infty$ bodies with a
foliation by continuous invariant graphs over the boundary coordinate.
[Jin, Theorem 1.1](https://raw.githubusercontent.com/MColbrook/AIM/24edaadc6bb272737d8da0745c662c992db07b22/research/solutions/252-self-ball-minkowski-integrability/paper/minkowski_integrability.pdf),
[Alvarez, Corollary 1.4 and Definition 5.1](https://zenodo.org/records/23206923/files/alternating_symplectic_rigidity_AOM_source-3.pdf?download=1)

## Lean correspondence

- `Plane` is Euclidean $\mathbb R^2$. `gauge K` is Mathlib's infimum over
  positive dilations. `IsCompact K`, `StrictConvex ℝ K` and
  `0 ∈ interior K` give the body hypotheses.
- `BoundaryCircle` is $\mathbb R/\mathbb Z$. `BoundaryParametrization K`
  is a homeomorphism from that circle onto `frontier K`. Its ambient
  point map is `boundaryPoint`, and `boundaryLift` precomposes that map
  with reduction modulo $1$. `IsRegularC2` requires this periodic lift
  to be $C^2$ with nonzero first derivative. The period is a parameter
  normalization.
- `Phase` consists of pairs of unequal circle parameters. The boundary
  homeomorphism identifies it with the physical ordered impacts. In phase
  coordinates $([s],[t]-[s])$, the second coordinate ranges over the
  punctured circle and the first coordinate measures winding.
- `IsBilliardMap` equates the graph of a phase homeomorphism with the
  stationary relation. It enforces the shift from the second to the first
  impact and uses `HasDerivAt` at a lift of the middle parameter. The
  action is periodic in this parameter, so the derivative condition is
  independent of the chosen lift.
- `HasInvariantFoliation` assigns to each phase point its leaf, requires
  a partition of the full phase space and setwise invariance, and gives a
  local product chart at each point whose horizontal plaques lie in
  leaves. `WindsOnce` represents each leaf by a circle embedding with a
  continuous real lift $a$ of its first phase coordinate satisfying
  $a(t+1)=a(t)+1$. The leaf parametrization can be oriented to give
  winding number $+1$.
- `Q.PosDef` requires symmetry and strict positivity on nonzero real
  vectors. The conclusion of `selfMinkowskiRigidity` applies
  the square root of this quadratic form to every vector.
