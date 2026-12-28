# Joint long-time Gibbs limit after a quench in a short-range spin glass

Fix a spatial dimension \(d\ge 1\), a temperature \(T>0\), and a Gaussian bond variance \(v>0\). Use units with \(k_B=1\) and write \(\beta=1/T\). The sites are \(\mathbb Z^d\). The index \((x,i)\) denotes the undirected nearest-neighbor bond from \(x\) to \(x+e_i\), where \(e_i\) is the positive unit vector in coordinate \(i\). Let \(\nu_v\) be the product law of independent \(N(0,v)\) variables on these bonds. A spin configuration \(\omega\) has one spin \(\omega_x\in\{-1,1\}\) at each site.

For a finite region \(\Lambda\), let \(E_\Lambda\) consist of all bonds with at least one endpoint in \(\Lambda\). Given exterior spins, the probability of an interior pattern \(a\) is proportional to

\[
\exp\!\left(\beta\sum_{\{x,y\}\in E_\Lambda} J_{\{x,y\}}\omega'_x\omega'_y\right),
\]

where \(\omega'\) has interior pattern \(a\) and the given exterior spins. This is the Gibbs kernel \(\gamma_\Lambda\) at inverse temperature \(\beta\). The normalization sums the displayed weight over all interior patterns. A probability measure \(\rho\) is Dobrushin–Lanford–Ruelle (DLR) Gibbs if \(\rho\gamma_\Lambda=\rho\) for every finite \(\Lambda\). Equivalently, the two sides have equal probabilities on every cylinder event specifying a pattern on a finite set of sites.

Initially the spins are independent and fair. Each site has an independent rate-one Poisson clock. At each ring its spin is redrawn from the single-site Gibbs kernel for the current neighboring spins and the fixed couplings \(J\). Write \(\rho_{J,t}\) for the spin law averaging over the initial spins, clocks, and redraws. Let \(P_t\) be the pushforward of \(\nu_v\) by \(J\mapsto(J,\rho_{J,t})\). Give bond configurations and spin configurations their product topologies, with discrete topology for the individual spins. Give spin probability measures the weak topology. Take weak convergence of the joint laws on the product of the bond space and the spin-measure space.

## Theorem targets

- `EAQuench.exists_gibbs_time_limit` asserts that some deterministic sequence of real times \(t_n\to+\infty\) gives \(P_{t_n}\Rightarrow P\) with the support of \(P\) contained in the set of pairs \((J,\rho)\) satisfying the DLR condition at \(J\) and \(\beta\).
- `EAQuench.joint_time_limit_unique` asserts that any two weak limits of the joint law along deterministic sequences tending to infinity coincide. The family of joint laws is tight because the first marginal is fixed and the spin-measure space is compact. With existence, this uniqueness gives the full time limit.

The limiting law has disorder marginal \(\nu_v\). Disintegrating it over \(J\) and taking the conditional barycenter of the spin measure gives the maturation metastate-average state.

**Record line.** Read formulates the joint subsequential limit and identifies an “unsolved question of uniqueness of the limit.” The same section proves equality of the maturation and equilibrium averages under its relative weak mixing and absolute-continuity hypotheses. The limit targets are qualitative. [Read, arXiv:2406.13071, §VII.5 and Eq. (168)](https://arxiv.org/abs/2406.13071)

## Correspondence with the Lean definitions

- `Site`, `Bond`, `Couplings`, and `Spins` specify the lattice and the product spaces. `true` represents \(+1\). `disorderLaw` is the infinite product of the mean-zero Gaussian with variance `variance`. `SpinMeasure` and `JointLaw` use Mathlib's probability measures with the weak topology. A spin measure as an outcome is equipped with the Borel σ-algebra of that topology.
- `touchingBonds`, `boltzmannWeight`, and `blockProbability` implement the finite-region Gibbs kernel above. `replace` fills the region with a new pattern and keeps the exterior. `IsDLR` integrates the resampled cylinder indicator against the state and compares it with the original cylinder probability, for all resampling regions and observed patterns. The DLR set is closed in the product topology because these tests use finitely many bonds and depend on finitely many spins. Gibbs support can thus be stated using the topological support of the joint law.
- `boxGenerator` uses the boxes \([-n,n]^d\) with exterior spins frozen at \(+1\). In row convention its generator is \(\sum_{x\in\Lambda}(K_x-I)\), where \(K_x\) resamples the spin at \(x\) using `siteProbability`. `boxCylinderProbability` evaluates the cylinder by propagating the uniform initial law on box patterns with the exact matrix exponential of \(t\) times this generator.
- `Quench` specifies the finite-time infinite-volume law by taking the box-radius limit of every cylinder probability at each fixed \(J,t\). Couple the boxes by using common initial spins, clocks, and uniform marks. Boundary influence on a finite observed set \(A\) by a fixed time \(t\) at graph distance \(r\) requires a time-ordered path of at least \(r\) rings. Counting paths and using the Poisson factorial moments bounds its probability by \(|A|(2dt)^r/r!\). As the radius grows this tends to zero. The same bound couples the finite-volume dynamics to the infinite-volume graphical construction. Each cylinder probability is therefore fixed by the requested quench. The finite-box cylinder probabilities are continuous in finitely many couplings. Their limits give measurable evaluations. The countable cylinder evaluations generate the weak topology because finite-spin functions approximate continuous functions uniformly on the compact spin space.
- `jointLaw` pushes forward the Gaussian disorder to the pair of disorder and quenched spin measure. `IsTimeLimit` chooses a single time sequence independently of the coupling argument and expresses weak convergence of the resulting joint probability measures.
