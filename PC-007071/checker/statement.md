# Ontological model with no exclusive positive-probability preparation event

The target asks whether **at least one** integer dimension \(d\ge 3\) admits the model below. A proof would give an existence result for the full pure-state and basis-measurement fragment in an allowed dimension. The classification of dimensions and the general no-go direction remain outside this target.

## Model

Let the Hilbert space be \(\mathbb C^d\) with the usual Hermitian inner product. A pure ray is a one-dimensional complex subspace. Write \([v]\) for the ray of a nonzero vector \(v\). A measurement \(M\) is the set of the \(d\) distinct rays of an orthonormal basis \(b_1,\ldots,b_d\), with each ray an outcome. The response for a given outcome ray may vary between measurements containing it.

An ontological model consists of a measurable space \((\Lambda,\Sigma)\), a probability measure \(\mu_\psi\) on it for each ray \(\psi\), and measurable response functions \(\xi_{M,i}\) from \(\Lambda\) into \([0,1]\) for the outcomes \([b_i]\) of every \(M\). They obey \(\sum_i \xi_{M,i}(\omega)=1\) at every \(\omega\in\Lambda\). For every unit vector \(v\), every orthonormal basis, and every outcome, the dimensionless probabilities obey

$$
\int_\Lambda \xi_{M,i}(\omega)\,d\mu_{[v]}(\omega)=|\langle b_i,v\rangle|^2.
$$

There must be distinct rays \(\psi,\phi\) with \(\mu_\psi\) and \(\mu_\phi\) not mutually singular. Mutual singularity means that some measurable \(D\) has \(\mu_\psi(D)=0\) and \(\mu_\phi(D^c)=0\). In addition, for every ray \(\psi\) and measurable event \(D\) with \(\mu_\psi(D)>0\), there must be a ray \(\phi\ne\psi\) with \(\mu_\phi(D)>0\). The ray \(\phi\) may depend on the event and on \(\psi\).

## Lean correspondence

| Declaration | Meaning |
| --- | --- |
| `Ket`, `Ray` | Mathlib's complex Euclidean space on \(\mathrm{Fin}(d)\) and its projectivization, which identifies vectors related by nonzero complex scaling. |
| `QuantumBasis`, `basisRay`, `basisRays` | Orthonormal bases, the ray of a particular basis vector, and the finite set of all their rays. |
| `BasisMeasurement`, `measurementOfBasis`, `outcomeOfBasis` | Finite ray sets arising from orthonormal bases, with outcomes indexed by members of the ray set. Rephasing or reordering a basis gives the same measurement. |
| `OntologicalModel` | A family of Mathlib probability measures and measurable real response functions. Nonnegativity and the finite sum condition bound each response by one, so the Born integrals are integrable against every preparation. |
| `bornRule` | Squared complex inner-product norm for every unit representative and every basis outcome. Every ray has a unit representative. |
| `overlappingPair`, `noExclusiveEvent` | Measure-theoretic overlap for some distinct pair and positive-probability sharing for every ray and measurable event. |
| `exists_model_without_exclusive_events` | Existential quantification over the dimension, ontic type in Lean's \(\mathrm{Type}\) universe, and its measurable space, with a witness of the model structure. |

An implementation with ordered basis vectors induces these response functions by choosing a representative orthonormal basis for each ray set and transporting its outcome labels. The squared inner product depends only on the preparation and outcome rays.

## Published record

Aaronson, Bouland, Chua, and Lowther construct a model in every finite dimension with overlap for every distinct nonorthogonal pair. Their §4 asks for a model without uniquely identifying ontic events. The ABCL1 construction still has exclusive regions, and shared-support constructions are known for stabilizer subtheories. These are qualitative benchmarks for weaker or restricted requirements. [arXiv:1303.2834, §§2 and 4](https://arxiv.org/abs/1303.2834), [arXiv:1409.1570, §13](https://arxiv.org/abs/1409.1570), [arXiv:1812.08218, §§4.2.4 and 4.3.2](https://arxiv.org/abs/1812.08218)
