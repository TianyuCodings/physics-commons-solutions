# Polynomial mixing of the heat-bath coloring chain

Fix integers \(\Delta\ge 2\) and \(q\ge\Delta+2\). Let \(G\) be a finite
simple graph on \(n\ge 1\) vertices with maximum degree at most \(\Delta\).
Write \(\Omega_q(G)\) for all functions from its vertices to the \(q\)
colors that assign different colors to the ends of every edge, and let
\(\pi(\tau)=1/|\Omega_q(G)|\) on this space.

For a coloring \(\sigma\) and vertex \(v\), let \(A_\sigma(v)\) be the set
of colors absent from the neighbors of \(v\). A discrete-time step selects a
uniform vertex \(v\) and samples its new color uniformly from
\(A_\sigma(v)\), which includes the present color. The transition probability
from \(\sigma\) to \(\tau\) is

\[
 P_{\sigma\tau}=\frac{1}{n}\sum_{v\in V(G)}
 \frac{\mathbf{1}\{\sigma|_{V(G)\setminus\{v\}}=
 \tau|_{V(G)\setminus\{v\}},\ \tau(v)\in A_\sigma(v)\}}{|A_\sigma(v)|}.
\]

The units of \(t\) are single vertex updates. At integer time \(t\ge 0\)
the total-variation distance from the uniform law started at \(\sigma\) is
\(\tfrac12\sum_{\tau\in\Omega_q(G)} |(P^t)_{\sigma\tau}-\pi(\tau)|\).
The uniform law is stationary because whenever two states agree off \(v\)
they have the same available colors at \(v\), so the contribution to
\(P_{\sigma\tau}\) at \(v\) is symmetric in the two states.

## Checked sub-question

Prove that for every fixed \(\Delta,q\) as above there are integers
\(C\ge 1\) and \(k\ge 0\), depending only on \(\Delta,q\), for which the
distance at time \(Cn^k\) is at most \(1/4\) for every such \(G\) and every
initial proper coloring \(\sigma\). Distance to stationarity is
nonincreasing under further steps, so the bound is equivalent to a
polynomial upper bound on the worst-start mixing time at error \(1/4\).
The sharp strong spatial mixing threshold for pinned graphs is a separate
equilibrium question.

**Published record.** For fixed \(\Delta\ge 125\) and \(q\ge 1.809\Delta\),
Carlson and Vigoda give a \(C_{\Delta,q}n\log n\) upper bound on the
mixing time of the single-site chain on arbitrary \(n\)-vertex graphs with
\(n\ge 2\) and maximum degree at most \(\Delta\).
[SODA 2025, DOI 10.1137/1.9781611978322.71](https://doi.org/10.1137/1.9781611978322.71),
[arXiv:2407.04870v3, Corollary 1.2](https://arxiv.org/abs/2407.04870v3).

**Latest public preprint threshold.** Yang reports polynomial mixing for
every fixed \(\gamma>0\), all \(\Delta\ge\Delta_0(\gamma)\), and
\(q\ge (1+1/\mathrm e+\gamma)\Delta\). At error \(1/4\) the bound stated
in the preprint is \(n(n\log q+\log 4)/\kappa_\gamma\), with
\(\kappa_\gamma>0\). This lowers the sufficient color ratio at high degree.
[arXiv:2611.04699v1, Theorem 1](https://arxiv.org/abs/2611.04699v1).

## Lean representation

- `SimpleGraph (Fin n)` covers all labeled \(n\)-vertex simple graphs.
  `G.maxDegree` is its maximum degree and `G.Coloring (Fin q)` is the
  finite state space of proper colorings.
- `availableColors` implements \(A_\sigma(v)\).
  `heatBath` computes the displayed matrix with exact real entries.
  The same expression covers both recolorings and self-loops.
- `uniformMass` implements \(\pi(\tau)\), and
  `distanceFromUniform` sums over the entire state space using the
  corresponding row of the \(t\)-th matrix power.
- `glauberColoring_rapid_mixing` puts the witnesses \(C,k\) after \(\Delta,q\)
  and before \(n,G,\sigma\). Submit its proof in `Solution.lean`.
