# A continuum fixed point for the Newtonian disk in Figure 1

Prove that the flat axially symmetric Vlasov–Poisson disk of Andréasson and Rein, Figure 1, admits a fixed point of their mass-preserving density update. Use the paper's units with gravitational constant $G=1$, mass $M=3/10$, specific energy cutoff $E_0=-1/10$, and ansatz (4.1) with $k=0$, $l=1$, and $Q=2$. With amplitude left for the normalization step, the profile is

$$\Phi(E,L)=\begin{cases}\max(0,1-2|L|),& E<E_0,\\0,& E\ge E_0.\end{cases}$$

Here $x=(x_1,x_2)$ and $v=(v_1,v_2)$ are in the Euclidean plane, $E=|v|^2/2+U_\rho(x)$, and $L=x_1v_2-x_2v_1$ is the signed axial component of specific angular momentum. The strict cutoff in energy is the convention of Eq. (2.3), including when $k=0$. [arXiv:1406.7163, §§2, 4–5, Eq. (4.1) and Figure 1](https://arxiv.org/abs/1406.7163)

The function space consists of continuous radial functions $\rho\colon\mathbb R^2\to\mathbb R$ of compact support with $\rho\ge0$ and $\int\rho\,dx=M$. All integrals use planar Lebesgue measure. The potential uses the three-dimensional Newtonian kernel evaluated in the plane.

$$
U_\rho(x)=-\int_{\mathbb R^2}\frac{\rho(y)}{|x-y|}\,dy,
\qquad
\widetilde\rho(x)=\int_{\mathbb R^2}\Phi\bigl(|v|^2/2+U_\rho(x),x_1v_2-x_2v_1\bigr)\,dv.
$$

The value of the integrand at $y=x$ is set to zero on that measure-zero singleton. The domain also requires the displayed integrands to be integrable for each $x$, and $m=\int_{\mathbb R^2}\widetilde\rho(x)\,dx$ to be finite and strictly positive. The assertion is that some $\rho$ in this domain satisfies $\rho(x)=(M/m)\widetilde\rho(x)$ for every $x$. The distribution at the fixed point has amplitude $M/m$.

`Plane` is Mathlib's Euclidean space of dimension two with its Lebesgue volume. `angularMomentum` uses its coordinates indexed by `0` and `1`. `profile`, `potential`, `phaseDensity`, `unnormalizedDensity`, and `unnormalizedMass` implement the quantities above. `AdmissibleDensity` requires the specified regularity, symmetry, mass, and integrability. `figure_one_fixed_point` equates `massUpdate ρ` with `ρ` as functions on the entire plane.

**Published record.** Andréasson, Kunze and Rein proved the spherical Newtonian fixed-point theorem for isotropic polytropes $-1<k<1/2$ in three spatial dimensions with mass $M=1$, support radius $R=1$, and cutoff $E_0=-1$. Their §1 identifies proving the existence of the disks computed by Andréasson and Rein as an extension of that result. Figure 1 supplies the numerical benchmark for this particular disk. The target covers its exact continuum fixed point. Other disk parameters and the spherical and nonspherical Einstein–Vlasov updates lie outside this target. [arXiv:2412.01544, §§1 and 3, Theorem 5.2](https://arxiv.org/abs/2412.01544), [arXiv:1406.7163, Figure 1](https://arxiv.org/abs/1406.7163), [arXiv:2310.00776, §3.1](https://arxiv.org/abs/2310.00776)
