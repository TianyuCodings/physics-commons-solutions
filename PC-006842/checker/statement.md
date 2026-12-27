# Uniform ground-state splitting for the toric code in a boson box

Fix real energies $t>0$, $J>0$, and $A\ne0$. For each positive even integer $L$, set
$P=\{0,\ldots,L-1\}^2$ and $B=\{0,\ldots,3L-1\}^3$, with lattice spacing one. Let
$b(x,y)=(L+x,L+y,L+L/2)$ embed the code into the bath. This takes the upper of the two central bath planes. The lower plane is equivalent by reflection. Bath neighbors have Manhattan distance one in the ordinary integer coordinates of $B$. Spin coordinates, including plaquette corners, are taken modulo $L$.

Use the standard Pauli matrices with $Z|0\rangle=|0\rangle$, $Z|1\rangle=-|1\rangle$, and $Y|0\rangle=\mathrm{i}|1\rangle$, $Y|1\rangle=-\mathrm{i}|0\rangle$. The operator $W_p$ applies $Z,Y,Z,Y$ counterclockwise starting at $p$, the lower-left corner. On $\ell^2(\{0,1\}^P\times\mathbb N^B)$, write $a_r$ for annihilation at bath site $r$, with the usual $\sqrt{m_r}$ coefficient on an occupation state $m$. For real site couplings $\varepsilon_i$ the Hamiltonian is

$$
H_L(\varepsilon)=
\sum_{r,s\in B} (6t\delta_{rs}-t\mathbf{1}_{r\sim s})a_r^\dagger a_s
- J\sum_{p\in P}W_p
+ A\sum_{p\in P}W_p(a_{b(p)}+a_{b(p)}^\dagger)
+ \sum_{i\in P}\varepsilon_i X_i(a_{b(i)}+a_{b(i)}^\dagger).
$$

Write $E_1\le E_2\le\cdots$ for the eigenvalues of this finite-volume Hamiltonian, counted with multiplicity. The target is the affirmative answer to the problem. For each fixed $t,A,J$, prove that there is an $\varepsilon_0>0$ such that for every integer $n\ge0$ there is a $C_n\ge0$ with

$$
E_4-E_1\le C_n L^{-n}
\qquad\text{for every even } L\ge2\text{ and every }\varepsilon
\text{ with } |\varepsilon_i|\le\varepsilon_0\text{ at every site}.
$$

The constants $C_n$ may depend on $t,A,J,n$, and the single $\varepsilon_0$ applies to every $n$.

**Published comparison.** At zero perturbation the code degeneracy is exact, with $E_4-E_1=0$. Pedrocchi et al. diagonalize the unperturbed displacement-coupled model by a polaron transformation. Section VII discusses the stability question, and Landon-Cardinal et al. give a heuristic for exponentially small splitting in a related weak-field regime. [Pedrocchi et al., arXiv:1309.0621, §§II.2, VII](https://arxiv.org/abs/1309.0621) · [Landon-Cardinal et al., arXiv:1501.04112, §§V, VII.1, Eqs. (26)–(27)](https://arxiv.org/abs/1501.04112)

## Lean definitions

`CodeSite` and `BathSite` give $P$ and $B$. `periodicSuccessor` wraps the spin coordinates, `layerSite` gives $b$, and `adjacent` uses the open-box distance. `CoreState` is the space of complex amplitudes of finite support in the spin and occupation basis. Each occupation is an unrestricted natural number. `spinX` flips a bit, and `plaquette` flips the two bits at the $Y$ corners and multiplies the amplitude by the four Pauli phases. `annihilate` lowers one occupation and multiplies by its square root, with zero at the vacuum of that site.

`inner` is conjugate-linear in its first argument, and `normSquared` gives the squared Hilbert norm. `energyForm` evaluates $q(\psi)=\langle\psi,H_L(\varepsilon)\psi\rangle$ on the core. It uses $\langle a_r\psi,a_s\psi\rangle$ for the ordered hopping sum. For a spin operator $S=W_p$ or $X_i$, the corresponding displacement expectation is $2\operatorname{Re}\langle S\psi,a_{b(i)}\psi\rangle$, since $S=S^\dagger$ and it commutes with the bath operators.

`eigenvalue k` takes the infimum of all real upper bounds on the Rayleigh quotient on some span of $k$ orthonormal core vectors. Its bound is tested on every complex linear combination of the frame, with the squared norm moved to the right-hand side. The theorem uses $k=1,4$ and quantifies $\varepsilon_0,C_n,L,\varepsilon$ in the order above.

## Why the core gives the full spectrum at the bottom

Let $K=6tI-t\operatorname{Adj}$ on the bath sites. Its quadratic form is the sum of $t|f_r-f_s|^2$ over unordered edges plus $t(6-\deg r)|f_r|^2$ at each site. The connected box has sites with $\deg r<6$, so $K$ is positive definite. The constant trial vector gives an upper bound $6t/(3L)$ on the lowest frequency. Thus positivity at each finite $L$ is compatible with a vanishing bath gap.

Let $Q_N(\psi)=\sum_{r\in B}\|a_r\psi\|^2$, which weights each basis amplitude squared by the total occupation. The free-bath form is between $\lambda_{\min}(K)Q_N$ and $\|K\|Q_N$. A spin term is bounded by its coefficient times $\|\psi\|^2$, and the absolute value of each displacement expectation is at most $2\|\psi\|\|a_r\psi\|$. Cauchy–Schwarz and Young's inequality then give a bound $\eta Q_N+c_{\eta,L,\varepsilon}\|\psi\|^2$ on the absolute value of all added terms for every $\eta>0$. At fixed $L,\varepsilon$, the shifted form norm is therefore equivalent to $(\|\psi\|^2+Q_N(\psi))^{1/2}$. Its closure has the corresponding weighted $\ell^2$ domain and defines the semibounded Hamiltonian by the representation theorem for closed forms.

This form realization also agrees with the self-adjoint closure of the operator on the occupation core. On the sector of total occupation $m$, the free Hamiltonian is at least $m\lambda_{\min}(K)$, and the norm of either $a_r$ or $a_r^\dagger$ from that sector is at most $\sqrt{m+1}$. Thus the displacement terms have arbitrarily small relative operator bound with respect to the free Hamiltonian, and Kato–Rellich applies. The form domain embeds compactly into the Hilbert space because the subspaces of bounded occupation are finite dimensional and the squared norm of the tail above occupation $M$ is at most $Q_N/(M+1)$. Hence the Hamiltonian has compact resolvent.

The min–max principle gives $E_k$ on this domain. Restricting the trial subspaces to finite support can only increase the infimum. Conversely, project the first $k$ eigenvectors onto occupations of total size at most $M$. They converge in the form norm. Their Gram and energy matrices converge to the identity and $\operatorname{diag}(E_1,\ldots,E_k)$, respectively, so their span is eventually $k$-dimensional and its largest Rayleigh quotient tends to $E_k$. This proves equality with the infimum in `eigenvalue`.
