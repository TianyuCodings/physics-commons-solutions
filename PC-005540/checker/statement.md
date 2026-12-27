# Joint log-free Rényi entropy upper bounds for finite-range chains

This package asks whether the logarithmic factors in the joint upper bounds can be removed for strictly finite-range chains. Fix a local dimension $d\ge2$ and an interaction range $r\ge0$. For the static and driven classes respectively, the two target bounds are

$$
E_\alpha(t)\le K_{\rm st}(d,r)\bigl(t+\alpha^{-1}\bigr),
\qquad
E_\alpha(t)\le K_{\rm dr}(d,r)\bigl(t/\alpha+\alpha^{-2}\bigr).
$$

Each constant must be positive and uniform in chain length, cut, Hamiltonian, input product state, time $t\ge0$, and index $0<\alpha<1/2$. These are candidate upper bounds on the supremum in the original problem. Their matching lower bounds are a separate open part of the problem.

## Model and Lean correspondence

Take the open chain $\{0,\ldots,a+b-1\}$ with $a,b\ge1$ and the cut between sites $a-1$ and $a$. A basis configuration is a function from the sites to $\{0,\ldots,d-1\}$ (`Configurations`). `State` gives the complex amplitudes in this basis. For each nonempty subset $X$ there is a Hermitian matrix $h_X$ on the product basis of $X$ (`LocalTerms`). `embedTerm` acts with $h_X$ on $X$ and the identity outside $X$. `hamiltonian` sums these matrices. `BoundedInteraction` requires $h_\varnothing=0$, every nonzero $h_X$ to have $\max X-\min X\le r$, and

$$
\sum_{X\ni j}\|h_X\|_{2\to2}\le1\qquad\text{for every site } j.
$$

We set $\hbar=1$ and measure time in inverse units of a positive local-strength bound $J$. This replaces physical $Jt$ by $t$ and uses the normalized Hamiltonian $H/J$. The omitted empty support is a scalar energy shift, with only a global phase in the evolved state. A one-dimensional on-site space gives zero entropy.

`normalizedSites` enforces unit Euclidean norm for each site vector $\phi_j$. `productState` computes $\psi_0(x)=\prod_j\phi_j(x_j)$. `staticState` uses the matrix exponential $\psi(t)=e^{-itH}\psi_0$. In `DrivenEvolution` the terms $h_X(u)$ are measurable in time and satisfy `BoundedInteraction` at each $u\ge0$. The state is continuous and satisfies the integral Schrödinger equation

$$
\psi(t)=\psi_0-i\int_0^t H(u)\psi(u)\,du
$$

componentwise. Bounded spatial strength on each finite chain and continuity of the state give integrability on every compact time interval. This includes bounded drives with discontinuities and arbitrarily many switches.

`coefficients` uses `Fin.append` to form the matrix $M_{xy}=\psi(t)_{xy}$ with left and right configuration indices. Then $\rho_A=MM^\dagger$, the partial trace over the right side. `renyiEntropy` sums $p_j^\alpha$ over the real eigenvalues $p_j$ of $MM^\dagger$ with multiplicities and computes $\log(\sum_j p_j^\alpha)/(1-\alpha)$ in nats. Zero eigenvalues contribute zero for positive $\alpha$.

## Literature bounds

**Published record.** For static finite-range chains, Lemma 22, Eq. (402), gives $E_\alpha(t)\le(C T/\alpha)[\log((2+T)/\alpha)]^2$ on product inputs for $0<\alpha\le1/2$, where $T=\max(1,|t|)$. The paper poses the sharp joint scaling question in Sec. X, item (8). [Kim et al., Phys. Rev. X 16, 041035, DOI 10.1103/8fcr-5tf4](https://harvest.aps.org/v2/journals/articles/10.1103/8fcr-5tf4/fulltext)

**Later joint bounds.** Write $B=\max(1,|\partial\Lambda|)$ and $A_t=1+B+\bar g_1Bt$ as in Eq. (690). Eqs. (707)–(708) give the following bounds, with $C$ depending only on the fixed local data.

$$
\begin{aligned}
E_\alpha^{\rm st}(t)&\le\frac{C}{1-\alpha}\left[1+A_t\log(e+A_t)
 +\frac{B}{\alpha}\log^2\!\left(e+A_t+\frac{B}{\alpha}\right)\right],\\
E_\alpha^{\rm dr}(t)&\le\frac{C}{1-\alpha}\left[1+A_t\log(e+A_t)
 +\frac{A_t}{\alpha}\log^2\!\left(e+A_t+\frac{A_t}{\alpha}\right)
 +\frac{B}{\alpha^2}\log^3\!\left(e+A_t+\frac{B}{\alpha^2}\right)\right].
\end{aligned}
$$

For a single cut in a fixed-range chain, $B$ and $\bar g_1$ are bounded by the fixed local data. The targets give the corresponding joint upper bounds with the logarithmic losses removed in this model. The static and driven small-index lower constructions in Lemma 39 and Theorem 9 of the same work use exponentially decaying couplings over growing distances. [Mackay et al., arXiv:2609.27497, Sec. VIII, Theorem 6 and Remark 7](https://arxiv.org/abs/2609.27497)

Submit `Solution.lean` with the definitions and target statements from `lean/Challenge.lean` and complete proofs of the submitted targets.
