# PC-001975 · A conditional bound on the next positive-spin glueball pole

Consider the leading planar amplitude for elastic scattering of four identical scalar glueballs in four spacetime dimensions. Let their mass be $m>0$. Divide the Mandelstam variables and all exchanged squared masses by $m^2$, so that $s+t+u=4$ and a pole at $s=z$ has mass $m\sqrt z$. The bootstrap inputs are full permutation crossing, simple channel poles with nonnegative even-spin residue coefficients, and the fixed-transfer Regge bound with two subtractions as used in §5.1. The Lean statement starts from the resulting dispersive sum rules, which are necessary conditions on this amplitude. [Bocchia and Guerrieri, arXiv:2610.31578, §§5.1–5.2 and Appendix F](https://arxiv.org/abs/2610.31578)

Write $a,b,c$ for input squared masses with $21/10<a<4<b<c$. The states below a proposed squared-mass gap $L>c$ may include spin two at $a$, $b$ or $c$, and spin four at $c$. Spin-zero exchanges can have arbitrary masses allowed by the elastic channel. All other positive-spin poles must have $z\ge L$. Here a state is counted only when it couples to the external pair. Coincident exchanges of the same spin contribute to the same weight, and allowing spin two at $c$ also permits degeneracy with the spin-four pole. The masses and spins of the poles above this input sector are free.

## Exact spectral conditions

In Lean, `Pole` is a pair $(z,J)$ of a real squared mass and a natural-number spin. `GlueballPoleData.weight` is the coefficient $w_{z,J}\ge0$ of $P_J(1+2t/(z-4))/(z-s)$, with $P_J(1)=1$. The support of the weights in `GlueballPoleData` is finite below each squared-mass bound. `permittedPole` encodes the input masses, the gap, and the restriction to positive even spins. `legendreResidue` evaluates $P_J(1+2t/(z-4))$ using the coefficients $\binom{J}{k}\binom{J+k}{k}$ of $(t/(z-4))^k$. [Bocchia and Guerrieri, arXiv:2610.31578, Eqs. (80)–(81)](https://arxiv.org/abs/2610.31578)

Set $\sigma=4/3$ and $t_*=21/10$. With $u=4-s-t$, `dispersionKernel` represents

$$
K(z;s,t)=\frac1{z-s}+\frac1{z-u}-\frac1{z-\sigma}-\frac1{z-(4-t-\sigma)}.
$$

Writing $R_J(z,t)=P_J(1+2t/(z-4))$, `crossingKernel` represents

$$
F_J(z;s,t)=R_J(z,t)K(z;s,t)-R_J(z,u)K(z;s,u)
 +R_J(z,\sigma)\bigl(K(z;t,\sigma)-K(z;u,\sigma)\bigr).
$$

The crossing field requires $\sum_{z,J}w_{z,J}F_J(z;s,t)=0$ at every real point in the patch $s,t,u\in(1,5/3)$. The formula follows by subtracting at $s=\sigma$ at fixed transfer and using permutation crossing to express the subtraction function. Both this sum and the normalization below use `HasSum` over the entire spectrum. [Bocchia and Guerrieri, arXiv:2610.31578, Eq. (88) and Eqs. (136)–(139)](https://arxiv.org/abs/2610.31578)

The `normalizationKernel` is $H(z,J)=2R_J(z,t_*)/(z-2+t_*/2)^3$. The normalization field requires $\sum_{z,J}w_{z,J}H(z,J)=1$, by rescaling the positive-spin part of the coefficient of $(s-u)^2/4$ at $t=t_*$. At a spin-two bound state with $z\in(t_*,4)$ the Legendre argument is below $-1$. Above threshold it is greater than $1$. The denominator is positive on the support, so a nonzero spin-four weight gives positive normalization. The explicit scalar exchange $1/(z-s)+1/(z-t)+1/(z-u)$ has zero crossing defect. For $z\ge1$ its normalization kernel at $t_*$ is positive since $z-2+t_*/2=z-19/20$. Thus the spin-four fraction after removing scalar contributions is at least its fraction relative to the full coefficient. [Bocchia and Guerrieri, arXiv:2610.31578, Eqs. (82)–(87)](https://arxiv.org/abs/2610.31578)

## Theorem target

`glueballSpinFourGapBound` asks for a positive integer $C$ depending only on the input triple $(a,b,c)$ such that every $L>c$ and every normalized spectrum above satisfy

$$
L\,\gamma \le C,\qquad \gamma=w_{c,4}H(c,4).
$$

For $\gamma>0$ this gives an upper bound $m\sqrt{C/\gamma}$ on the mass of the next coupled positive-spin pole, under the stated low-energy inputs. Taking $L$ to be the squared mass of that pole gives the inequality. If the input poles exhaust the spectrum, every $L>c$ is admissible, which would force $\gamma=0$. The target gives a mass constraint conditional on the spin-four fraction. It leaves the spin of the next pole unspecified apart from positivity and even parity.

**Published numerical benchmark.** At $n_{\max}=16$ with input squared masses $2.24$, $4.59$ and $5.45$ as displayed in Fig. 10, the reported upper coupling curve is near $0.174$ on a plateau ending at $\Lambda^2\simeq6.31$ in units of $m^2$. Section 6 uses the gap as a scan parameter and describes the spin-six state at the kink as an extremal-spectrum extraction. The Lean target asks for a uniform rate beyond that finite numerical scan and uses proof-based acceptance. [Bocchia and Guerrieri, arXiv:2610.31578, §6, Figs. 10–11 and Appendix C, Table 1](https://arxiv.org/abs/2610.31578)
