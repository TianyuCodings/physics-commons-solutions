# Site percolation on locally finite planar graphs of minimum degree seven

Let \(G=(V,E)\) be an infinite, connected, locally finite simple undirected graph. Suppose every vertex has at least seven neighbors and \(G\) admits a planar drawing. In such a drawing the vertices occupy distinct points in \(\mathbb R^2\), each edge is a simple arc between its endpoint points, and any two edges meet only at common endpoints. An edge may contain vertex points only at its own endpoints. The drawing may have vertex or edge accumulation points.

For \(p\in[0,1]\), open each vertex independently with probability \(p\). For an open set \(\omega\subseteq V\), let \(G[\omega]\) be the graph induced by \(\omega\) and let \(A_G\) be the event that \(G[\omega]\) has an infinite connected component. The dimensionless critical probability is

\[
p_c(G)=\inf\{p\in[0,1]:\mathbb P_p(A_G)=1\}.
\]

The Lean target is the assertion that \(p_c(G)<1/2\) for every such graph. This is the threshold assertion of Conjecture 7, as restated in terms of the same almost-sure event by Glazman, Harel, and Zelesko. [Benjamini and Schramm, Conjecture 7, DOI 10.1214/ecp.v1-978](https://doi.org/10.1214/ecp.v1-978) · [arXiv:2508.20917, Sec. 1.1](https://arxiv.org/abs/2508.20917)

The **published benchmark for accumulation-point-free plane graphs** of minimum degree at least seven is \(p_c(G)\le (2+\varphi)/(4(1+\varphi))=(5-\sqrt{5})/8\approx 0.3454915\), where \(\varphi=(1+\sqrt{5})/2\). Haslegrave and Panagiotis give the embedding assumption in Sec. 2 and this bound in Sec. 4, Lemma 16 and Theorem 19. [arXiv:1905.09723](https://arxiv.org/abs/1905.09723) · [DOI 10.1002/rsa.20946](https://doi.org/10.1002/rsa.20946)

## Lean formulation

- `SimpleGraph V` encodes undirected adjacency with symmetry and no loops. `Infinite V`, `G.Connected`, and `G.LocallyFinite` give the graph hypotheses. `G.degree v` counts the finite neighbor set. Any connected locally finite graph is countable because the finite-radius balls about one vertex are finite and their countable union covers the graph. Thus `Countable V` is available throughout the stated class.
- `PlanarDrawing` uses an injective vertex placement and an injective continuous map of `[0,1]` per undirected edge. `edgeEndpoints` uses an unordered pair, so either direction of parameterization works. `vertexOnEdge` and `edgesMeetAtCommonVertex` enforce the incidence conditions. `IsPlanar` asks for the existence of such a drawing.
- `openCluster G ω u` consists of endpoints of finite walks from `u` whose entire vertex lists lie in `ω`. It is empty at a closed vertex. For an open vertex it is its component in the induced graph, as checked by `mem_openCluster_iff_reachable`. `infiniteClusterEvent` asks that at least one of these sets be infinite. `measurableSet_infiniteClusterEvent` checks measurability in the product sigma-algebra on configurations.
- `setBernoulli Set.univ p` is Mathlib's product measure on open sets with independent vertex probabilities `p`. `percolatingParameters` takes the real values of exactly the `p : unitInterval` for which the event has measure one. `one_mem_percolatingParameters` checks that this set contains `1` for an infinite connected graph. The real infimum is `sitePercolationThreshold`.

The registered theorem is `sitePercolationThreshold_lt_half` in `lean/Challenge.lean`. Submit a `Solution.lean` proving that theorem with the challenge definitions. The solver comparator checks the proof and its dependence on those definitions.
