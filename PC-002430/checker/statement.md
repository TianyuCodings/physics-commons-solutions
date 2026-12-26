# Lower hyperviscosity for inertial manifolds of two-dimensional Navier–Stokes flow

**Record.** Guo's Theorem 2.2 establishes an inertial manifold for the prepared equation (3.44) for every $\beta>17/12$ with $f\in H^{1/6}$. The published bound is strict. [Guo, Indiana University Mathematics Journal, DOI 10.1512/iumj.2026.75.60612](https://doi.org/10.1512/iumj.2026.75.60612), [arXiv:2401.14642, Theorem 2.2](https://arxiv.org/abs/2401.14642)

## Target

Prove that there is a single real exponent $1<\beta\le17/12$ such that for every viscosity $\nu>0$ and every time-independent force in the stated $H^{1/6}$ class, the original and a prepared Navier–Stokes equation have the solution flows specified below. The preparation must agree with the original dynamics on a bounded, forward-invariant absorbing set of the original equation. The prepared flow must have an inertial manifold.

The target is the affirmative existence question for preparations of the form $A^{1/2}F$ with $F$ bounded and globally Lipschitz in the velocity space, and graphs over complete low Stokes eigenspaces. This permits any such $F$, including a different preparation from Guo's Fourier cutoff. These requirements use the order-reduced nonlinearity of (3.47) and the graph and tracking properties of Definition 2.1. [Guo, arXiv:2401.14642, Definition 2.1 and §3.3](https://arxiv.org/abs/2401.14642)

## Fourier conventions and the Lean statement

- **Phase space.** Use the square torus with period $2\pi$ in each direction, basis $e^{ik\cdot x}$, $k\in\mathbb Z^2$, and normalized measure $dx/(2\pi)^2$. In Lean, `Mode` is the wavevector index, `FourierVector` is $\mathbb C^2$ with its Euclidean norm and `FourierSequence` is the space of all square-summable sequences of such coefficients. By Parseval its norm is the normalized $L^2$ norm. The real submodule `velocitySpace` and its carrier `Velocity` impose $\hat u_0=0$, $\hat u_{-k}=\overline{\hat u_k}$ and $k\cdot\hat u_k=0$. The function `modeDot` uses the bilinear dot product. The positive Stokes operator $A$ has multiplier $\lambda_k=|k|^2$, defined by `eigenvalue`. The condition `hasForceRegularity` requires $\sum_k\lambda_k^{1/6}\|\hat f_k\|^2<\infty$ on the same mean-zero, divergence-free real space.
- **Advection.** The original term $B(u)=P_\sigma\operatorname{div}(u\otimes u)$ uses the Leray projection $P_kz=z-k(k\cdot z)/\lambda_k$ for $k\ne0$. The coefficient in `advection` is $P_k i\sum_{\ell\in\mathbb Z^2}(k\cdot\hat u_\ell)\hat u_{k-\ell}$, with zero coefficient at $k=0$. For fixed $k$ the convolution is absolutely convergent by Cauchy–Schwarz on the two square-summable coefficient sequences, since $\ell\mapsto k-\ell$ permutes the lattice. Incompressibility makes this the projection of $(u\cdot\nabla)u$ in the distributional sense. The projection eliminates the pressure. The replacement `preparedAdvection F` multiplies each coefficient of $F(u)$ by $\sqrt{\lambda_k}$.
- **Dynamics.** `IsTrajectory` imposes continuity in $L^2$ on $t\ge0$ with the given initial value. Every component of every mode satisfies the time-integrated equation $\partial_t\hat u_k=\hat f_k-\nu\lambda_k^\beta\hat u_k-\widehat{B(u)}_k$, using the original or prepared term. Each integral is required to exist. `IsSolutionSemigroup` gives a jointly continuous, identity-preserving and composition-preserving flow whose trajectory from each datum is the unique such trajectory.
- **Preparation.** `IsAbsorbingSet` requires that the original flow keeps $K$ forward invariant and that each $L^2$ ball of initial data enters and stays in $K$ after a time uniform on that ball. The theorem requires both $A^{1/2}F=B$ on $K$ and equality of the two flows for all $t\ge0$ from data in $K$. The viscosity and the force are shared by both equations.
- **Inertial manifold.** For a positive integer $N$, `LowModes` and `HighModes` are the spectral subspaces supported on $\lambda_k\le N$ and $\lambda_k>N$, respectively. The low space is finite-dimensional because the first region contains finitely many lattice indices. The function `graph` gives all $p+\Phi(p)$ for low modes $p$. `HasInertialManifold` requires that $\Phi$ be Lipschitz in the $L^2$ norm, that the forward image of its graph equal the graph at every time, and that there be $C,\alpha>0$ such that for every initial velocity $u_0$ some single graph point $v_0$ satisfies

  $$
  \|S_{\rm prep}(t)u_0-S_{\rm prep}(t)v_0\|_2
    \le C e^{-\alpha t}\|u_0-v_0\|_2 \qquad (t\ge0).
  $$

## Proof submission

Submit `Solution.lean` for the Lean comparator with the same definitions and a proof of `lower_hyperviscosity`. A proof of this target would extend the strict threshold to an exponent in the requested interval for the full force class.
