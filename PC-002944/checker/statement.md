# Variance of the empirical energy in pinned harmonic chains

For each perturbation below, show that for every smooth real periodic test function $\phi$ and every fixed macroscopic time $t\ge 0$,

$$
\lim_{N\to\infty}\operatorname{Var}[\pi_N(t)(\phi)]=0
$$

for the stated class of initial laws on the normalized energy shell. Variance includes the randomness of the initial law and, for the Brownian model, the driving Brownian motions.

## Shared assumptions

The sites are $x\in\mathbb Z/N\mathbb Z$, represented by $0,\ldots,N-1$. Use unit particle mass and nearest-neighbor spring stiffness, microscopic time $s$, pinning frequency $\omega_0>0$ and macroscopic position $x/N$ on $\mathbb T=\mathbb R/\mathbb Z$. Let $q_x,p_x$ be scalar in the Brownian chain and two-dimensional in the chaotic chain. With the left bond assigned to $x$, set

$$
 e_x(z)=\tfrac12\bigl(|p_x|^2+|q_x-q_{x-1}|^2+\omega_0^2|q_x|^2\bigr),\qquad
 \pi_N(t)(\phi)=\tfrac1N\sum_x\phi(x/N)e_x(z(N^2t)),
$$

where $z=(q,p)$. The initial law $\mu_N$ of $z$ has $\sum_x e_x(z)=N$ almost surely, $\sup_{N,x}\mathbb E_{\mu_N} e_x(z)^2<\infty$, and $\pi_N(0)(\phi)\to\int_{\mathbb T}\phi\,d\mathcal E_0$ in probability for every continuous periodic $\phi$, for some deterministic probability measure $\mathcal E_0$. On this shell, uniform approximation by smooth periodic tests makes the two test classes equivalent for initial concentration.

## Chaotic site rotations

Let $F$ be a smooth lift of the circle map $f$, with $F(u+1)=F(u)+d$ for some integer $d$ and $F'(u)\ge\lambda>1$. Let $b$ be smooth and one-periodic. Under the invariant probability density of $f$, $b$ is centered and $m^{-1}\int(\sum_{k=0}^{m-1} b\circ f^k)^2\,d\rho_\star$ tends to $\sigma_b^2>0$. Independently of $z(0)$, draw the initial phases $\theta_x$ independently from positive $C^1$ periodic densities $\rho_{x,N}$ with $|\rho'_{x,N}|\le C\rho_{x,N}$ for one common $C$. Take $0<\varepsilon_N<1$ with $\varepsilon_N\le N^{-\alpha}$ for a fixed $\alpha>6$. The equations at microscopic time $s$ are

$$
 \dot q_x=p_x,\qquad
 \dot p_x=q_{x+1}+q_{x-1}-(2+\omega_0^2)q_x+
   \varepsilon_N^{-1/2} b(f^{\lfloor s/\varepsilon_N\rfloor}(\theta_x))
     \begin{pmatrix}0&1\\-1&0\end{pmatrix}p_x.
$$

In Lean, `PhaseDensity.measure` puts the density on $[0,1)$, and `ChaoticForcing` states invariance, centering and the Birkhoff-sum variance limit. The lift gives the same forcing because $b$ is periodic. `phaseStepMatrix` is the matrix of the vector field during one interval of length $\varepsilon_N$. `fullSteps` applies its exponential in chronological order, and `evolve` applies one more exponential for the remaining fraction of an interval. `initialJointLaw` forms the product of $\mu_N$ and the site phase laws.

## Brownian bond rotations

Let $A$ be the Hamiltonian drift in the displayed equations with the rotation term removed. Write $B_x z$ for the vector with $p_{x+1}$ in the $p_x$ coordinate and $-p_x$ in the $p_{x+1}$ coordinate, with these contributions added if the coordinates coincide. Let $W_x$ be independent standard Brownian motions, independent of the initial state. Use the Stratonovich equation $dz=Az\,ds+\sqrt{a}\sum_x B_xz\circ dW_x$ with a fixed rate $a>0$ per bond per unit microscopic time.

The formalization specifies the exact moments of this SDE. For a matrix $M$, `tensorAction` gives $M^{[r]}$, the sum of its actions on each of the $r$ factors of $z^{\otimes r}$. The Stratonovich chain rule gives this lift for $A$ and each $B_x$. Conversion to Itô form gives the moment drift $G_r=A^{[r]}+(a/2)\sum_x(B_x^{[r]})^2$. Energy conservation and positive pinning bound the coordinates for each fixed $N$, so the stochastic integrals of the tensor coordinates have mean zero. `brownianMoments` is therefore $\exp(sG_r)\mathbb E_{\mu_N}[z^{\otimes r}]$. `energyCoefficient` obtains the symmetric quadratic coefficients of $\pi_N$ by polarization, and `brownianVariance` contracts their products with the fourth moments and subtracts the square of the contraction with the second moments.

`Site` uses $N=n+1$ for sequence index $n$. `Coordinate` distinguishes positions and momenta with a Boolean, and `energy`, `empiricalEnergy` and `InitialEnergy` implement the shared assumptions above. The two registered theorems take the variance limit at $s=N^2t$. Each is a fixed-time fluctuation result on the normalized shell. Combined with a mean limit under the same assumptions, it gives the law of large numbers by Chebyshev's inequality.

**Published record.** For the chaotic chain, Theorem 2.7 gives mean convergence uniformly in $t$ with finite-size term $N^{-\min(1,\alpha/6-1)}(\log N)^2$ in addition to the initial-profile error in Eq. (2.12). The heat diffusivity in Eq. (2.14) is $D/\sigma_b^2$, with $D=2/(2+\omega_0^2+\omega_0\sqrt{\omega_0^2+4})$. Section 2.1 identifies the fluctuation estimate as the missing step. The later Poisson-flip result proves $L^1$ convergence when tested against continuous compactly supported space-time functions under Assumption 2.3, which includes the Fourier fourth-moment bound (2.12). Its introduction identifies both continuous exchanges and chaotic forcing as extensions. [Canestrari, Liverani and Olla, DOI 10.1007/s00222-026-01429-1, §2.1 and Theorem 2.7](https://doi.org/10.1007/s00222-026-01429-1), [Komorowski, Olla and Simon, arXiv:2609.11229, §1, Theorem 2.7 and Corollary 2.8](https://arxiv.org/abs/2609.11229).

For Brownian bond rotations, the earlier stationary open-chain benchmark with thermostats at $T_l,T_r$ is $\lim_{N\to\infty}N\langle j\rangle=\tfrac12(a+a^{-1})(T_l-T_r)$. The bond generator in (3)–(4) fixes the rate convention above. For unpinned periodic dynamics, Komorowski, Olla and Simon §1 cite Bernardin's convergence-in-probability result at $a=1$. These benchmarks have different hypotheses from fixed-time variance on the pinned periodic chain. [Bernardin and Olla, DOI 10.1007/s10955-005-7578-9, Eqs. (3)–(4) and Theorem 1](https://doi.org/10.1007/s10955-005-7578-9), [Komorowski, Olla and Simon, arXiv:2609.11229, §1 and reference 2](https://arxiv.org/abs/2609.11229).
