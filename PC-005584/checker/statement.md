# PC-005584 · Particle-number-independent semiclassical kinetic-energy upper bounds

Fix spatial dimension $d\ge2$ and spin multiplicity $q\ge1$. Space has Lebesgue measure and each spin label has counting measure. Use $\hbar=m=1$, so the one-particle kinetic operator is $-\Delta/2$. Let $\rho\ge0$ have $u=\sqrt\rho\in H^1(\mathbb R^d)$ and integer mass $N=\int\rho\ge1$. Define

$$
c_{\rm TF}(d)=\frac{2\pi^2d}{d+2}\left(\frac{d}{|\mathbb S^{d-1}|}\right)^{2/d},\qquad
F(\rho)=(1+\varepsilon)q^{-2/d}c_{\rm TF}(d)\int\rho^{1+2/d}
   +B\int |\nabla u|^2.
$$

The two Lean targets ask for the upper bound $T_S[\rho]\le F(\rho)$ and for $T[\rho]\le F(\rho)$, respectively. In each target, for every $\varepsilon>0$ one $B\ge0$ must work for all $N$ and $\rho$ at the given $d,q$. The functionals are infima of the following trial energies with the spatial density fixed to $\rho$ almost everywhere.

- For $T_S$, the trials are normalized Slater determinants of $N$ orthonormal $H^1(\mathbb R^d;\mathbb C^q)$ orbitals $\phi_j$. Their spatial density is $\sum_{j=1}^N\sum_{s=1}^q|\phi_j(x,s)|^2$, and their energy is $\frac12\sum_{j=1}^N\sum_{s=1}^q\int |\nabla\phi_j(x,s)|^2\,dx$.
- For $T$, the trials are normalized antisymmetric $N$-particle wavefunctions $\Psi$ with square-integrable spatial weak gradients. Their spatial density is $N$ times the marginal of $|\Psi|^2$ in the first spatial coordinate, summing over all spin labels. Their energy is $\tfrac12\sum_{j=1}^N\|\nabla_j\Psi\|_{L^2}^2$ with the $L^2$ norm over all positions and spins.

**Published benchmarks.** The canonical Slater upper estimate in Eq. (46) has the form $C N^{2/d}\int|\nabla\sqrt\rho|^2$. In the relaxation to one-body density matrices $0\le\gamma\le1$, Theorem 14, Eq. (47) gives the same Thomas–Fermi coefficient as the target and a gradient coefficient $\kappa'(d)(1+\varepsilon)/\varepsilon$. [Lewin, Lieb and Seiringer, arXiv:1912.10424, §4.3](https://arxiv.org/abs/1912.10424)

## Lean correspondence

- `H1` requires the function and every coordinate derivative to belong to $L^2$, with the distributional integration-by-parts identity against all smooth compactly supported test functions. `gradientEnergy` sums the squared $L^2$ norms of the partial derivatives. The scalar field is real for $u$ and complex for the orbitals and wavefunctions.
- The density is `u.value²`, with almost-everywhere nonnegativity of `u.value` and exact mass. `thomasFermiConstant` uses $\mathrm{vol}(B_1)=|\mathbb S^{d-1}|/d$. `densityPowerIntegral` uses the nonnegative Lebesgue integral, and `semiclassicalBound` implements $F$. For $u\in H^1$, Sobolev embedding and interpolation give $u\in L^{2+4/d}$, so the density integral is finite.
- `orbitalInner`, `slaterDensity` and `slaterEnergy` implement the counted spin inner product and the summed density and kinetic energy of the Slater trial. Orthonormality is the Kronecker-delta equation for every orbital pair.
- `Wavefunction` stores the $H^1(\mathbb R^{Nd})$ components for all spin configurations. `Antisymmetric` permutes positions and spins together and multiplies by the permutation sign. `wavefunctionDensity` introduces the first spatial position and integrates the remaining $n=N-1$ positions. The $n=0$ integral is over the singleton zero-dimensional space of volume one. `wavefunctionNormSq` and `wavefunctionEnergy` sum the squared norm and all spatial derivative energies over spin configurations.
- An energy upper bound on an infimum is equivalent to the availability, for every $\delta>0$, of an admissible trial with energy at most $F(\rho)+\delta$. The approximation parameter affects the energy only. Both targets require exact density almost everywhere.

Submit `Solution.lean` proving one or both of `PC005584.slater_semiclassical_upper_bound` and `PC005584.pure_semiclassical_upper_bound` at the types in `lean/Challenge.lean`. A proof for the Slater class also implies the pure-state upper bound mathematically, since the Slater class is included in the pure antisymmetric class.
