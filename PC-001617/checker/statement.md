# Nazarov–Sodin nodal counts from Berry local limits

Let $d\ge 3$ and let $\Omega\subset\mathbb R^d$ be smooth, bounded and open,
with Lebesgue volume one. Let $\phi_n$ be real orthonormal Dirichlet
eigenfunctions in $L^2(\Omega)$, with $-h_n^2\Delta\phi_n=\phi_n$ and
$0<h_n\to0$. Thus $h_n$ is an inverse wavenumber in the original spatial
coordinates. Extend $\phi_n$ continuously by zero on $\Omega^c$.

Choose $X$ uniformly in $\Omega$ and use the continuous field

$$f_{n,X}(z)=\phi_n(X+h_n z)\,\chi\bigl(h_n\|z\|/\operatorname{dist}(X,\Omega^c)\bigr),$$

where $\chi(t)=\operatorname{smoothTransition}(2-4t)$ is one for $t\le 1/4$
and zero for $t\ge 1/2$. Here `Real.smoothTransition` is Mathlib's smooth
transition from zero at arguments $\le 0$ to one at arguments $\ge 1$.
On every fixed ball $\|z\|\le R$, the cutoff is one whenever
$\operatorname{dist}(X,\Omega^c)>4h_nR$. The probability of the complementary
boundary layer tends to zero. This choice of cutoff therefore gives the same
compact-open local limit as any cutoff of the form in Ingremeau's Definition
2.1. [Ingremeau, arXiv:1712.03431, §2.1](https://arxiv.org/abs/1712.03431)

Suppose these laws converge weakly on $C(\mathbb R^d,\mathbb R)$ with its
compact-open topology to the real centered Gaussian field $F$ with covariance

$$\mathbb E[F(z)F(z')]=\int_{S^{d-1}}\cos((z-z')\cdot\theta)\,d\sigma(\theta),$$

where $\sigma$ is uniform surface probability on the unit sphere. Antipodal
symmetry removes the imaginary part of the complex exponential in the
problem. The difference dependence gives stationarity because the
finite-dimensional laws are centered Gaussian.

Let $\mathcal N(\phi_n)$ count the connected components of
$\{x\in\Omega:\phi_n(x)\ne0\}$. Let $N_F(R)$ count the connected components of
$\{z\in\mathbb R^d:F(z)\ne0\}$ contained in the open Euclidean ball $B(0,R)$.
Set $c_{\rm NS}=\lim_{R\to\infty}\mathbb E[N_F(R)]/\operatorname{vol}(B(0,R))$.
Prove $h_n^d\mathcal N(\phi_n)\to c_{\rm NS}$. This is the full conditional
convergence question for $d\ge 3$.

## Published record

$\liminf_{n\to\infty}h_n^d\mathcal N(\phi_n)\ge c_{\rm NS}$ under the local
limit hypothesis. Ingremeau obtains this by establishing convergence for the
counts with a fixed cutoff on the diameter in units of $h_n$, then increasing
the cutoff. His planar upper-bound argument combines with the later nodal
measure bound $\mathcal H^{d-1}(\{\phi_n=0\}\cap\Omega)\le C(\Omega)/h_n$
to give equality in $d=2$. [Ingremeau, arXiv:1712.03431, §5.3, Proposition 5.3 and Corollaries 6–7](https://arxiv.org/abs/1712.03431) · [Logunov et al., arXiv:2104.09012, §1, Theorem 1](https://arxiv.org/abs/2104.09012)

## Lean statement

- `Space` is Euclidean $\mathbb R^d$. `Field` is the space of continuous real
  fields with the compact-open topology and its Borel sets. `HasSmoothBoundary`
  uses a local smooth defining function with nonzero derivative. The domain is
  its negative side. `IsDirichletEigenfunction` uses Mathlib's Euclidean
  Laplacian inside $\Omega$ and specifies zero extension outside it.
- `sphereProbability` normalizes the surface measure obtained by polar
  decomposition of Euclidean Lebesgue measure. `berryCovariance` integrates
  the displayed kernel. `IsBerryLaw` requires Gaussian finite-dimensional
  distributions, mean zero and exactly this covariance.
- `localField` is the displayed rescaling and cutoff. `localLaw` is its
  push-forward of Lebesgue measure restricted to $\Omega$. The volume-one
  hypothesis makes this a probability measure. `Tendsto` of these probability
  measures uses Mathlib's weak topology.
- `nodalDomains` takes the set of distinct components of the open nonzero
  locus in the specified domain. `containedNodalCount` keeps full-space
  components lying entirely inside the ball. `expectedNodalDensity` divides
  the expected count by the actual ball volume. It uses the nonnegative
  integral and extended counts to preserve infinite counts, with a finite
  nonnegative limit $c_{\rm NS}$ supplied by its defining convergence. A
  finite limit in the extended nonnegative reals yields the ordinary real
  limit for the scaled finite counts of Dirichlet eigenfunction domains.

Submit `Solution.lean` with a Lean proof of
`nodal_density_of_berry_local_limit` and the matching
definitions.
