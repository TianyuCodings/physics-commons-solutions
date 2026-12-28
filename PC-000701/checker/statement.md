# An unstable nonresonant elliptic equilibrium in an analytic two-degree Hamiltonian

In canonical coordinates $z=(q,p)\in\mathbb R^2\times\mathbb R^2$, use the form $\sum_i dq_i\wedge dp_i$ and Hamilton's equations $\dot q_i=\partial_{p_i}H$, $\dot p_i=-\partial_{q_i}H$. Is there a real-analytic autonomous Hamiltonian $H$ on an open neighborhood of zero with $dH(0)=0$, quadratic term

$$
\frac12\sum_{i=1}^2 \omega_i(q_i^2+p_i^2),
\qquad
\sum_{i=1}^2 k_i\omega_i\ne 0\quad\text{for every }k\in\mathbb Z^2\setminus\{0\},
$$

and a Lyapunov unstable equilibrium at zero in positive time? The $\omega_i$ are signed angular frequencies in the time coordinate of Hamilton's equations. The quadratic term gives the linearized blocks $\dot q_i=\omega_i p_i$, $\dot p_i=-\omega_i q_i$, so the linearized eigenvalues are $\pm\mathrm{i}\omega_i$. The full existential statement allows either sign for each frequency.

## Lean correspondence

- `PhaseSpace` is the product of two pairs of real numbers, ordered as $(q,p)$. Its product norm is equivalent to the Euclidean norm on $\mathbb R^4$. The target asks for analyticity on an open ball $B_r(0)$, $r>0$, using `AnalyticOnNhd`. Any analytic germ at zero has a representative on such a ball. A Lean function is total and only its restriction to that ball is used.
- `fderiv ℝ H 0 = 0` gives the equilibrium. `HasOscillatorHessian` fixes the bilinear second derivative at zero. The displayed Taylor term is half of this Hessian evaluated on $(z,z)$. `Nonresonant` checks all nonzero integer pairs.
- `hamiltonianField` evaluates $dH$ on the individual momentum and coordinate basis directions with the canonical signs. Because $H$ has no time argument, the vector field is autonomous.
- `UnstableOn` requires one radius $0<\varepsilon<r$. For every $\delta>0$ it requires a positive time $T$ and an exact solution on $[0,T]$ with $\|\gamma(0)\|<\delta$, $\|\gamma(T)\|\geq\varepsilon$, and $\gamma(t)\in B_r(0)$ throughout. `HasDerivWithinAt` requires the Hamiltonian velocity at all times in the interval, with the derivative taken within the interval at the endpoints. Balls form a neighborhood basis. A trajectory that leaves a fixed neighborhood also crosses the boundary of a sufficiently small ball inside that neighborhood, and its segment up to the first crossing stays inside the analytic domain.

**Record.** Fayad constructs a real-entire unstable example with a nonresonant frequency triple. For every nonresonant frequency pair he also constructs a real-entire Hamiltonian whose Birkhoff normal form at zero diverges. For each Gevrey order $s>1$, Trujillo constructs a two-degree Lyapunov unstable example for any prescribed frequency pair of opposite signs. The Lean target requires actual instability and analyticity together in two degrees of freedom. [Fayad, DOI 10.1090/jams/997, §2, Theorems A and B](https://doi.org/10.1090/jams/997), [Trujillo, DOI 10.3934/jmd.2023010, Theorem 4.1](https://arxiv.org/abs/1912.12851)
