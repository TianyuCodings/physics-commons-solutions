# PC-005543 · Exponential concentration at weak local depolarizing noise

The checked sub-question is the affirmative exponential tail bound for the collision excess at noise rate \(\gamma=\Theta(1/(n\ell))\). The catalogue problem also asks for the dependence at larger noise rates and the sampling cost of the noisy LXEB self-score.

## Circuit and observable

For every positive even integer \(n\), label the sites \(0,\ldots,n-1\) cyclically. Start in \(\rho_0=|0^n\rangle\langle 0^n|\). For a real depth coefficient \(c>0\), apply \(\ell=\lceil cn\rceil\) layers indexed by \(t=0,\ldots,\ell-1\). A layer consists of two-qubit gates on ordered pairs \((2j,2j+1)\) for even \(t\), and \((2j+1,(2j+2)\bmod n)\) for odd \(t\), for \(0\le j<n/2\). Draw a fresh gate from normalized Haar measure on \(\mathrm U(4)\) independently at every pair and layer. Write \(W_t\) for the tensor product of that layer's gates acting on their respective sites.

After each layer, apply the tensor product of the local channels. For \(0\le\gamma<1\) the update is

\[
\rho_{t+1}=\mathcal D_\gamma^{\otimes n}(W_t\rho_t W_t^\dagger),
\qquad
\mathcal D_\gamma(A)=(1-\gamma)A+\tfrac{\gamma}{2}\operatorname{Tr}(A)I_2.
\]

For the complete gate array \(U\), let \(q_U(x)=\langle x|\rho_\ell|x\rangle\) for \(x\in\{0,1\}^n\). Define \(C_U=2^n\sum_x q_U(x)^2-1\) and \(m=\mathbb E_U[C_U]\), with expectation over the same gate array law. These probabilities, channel parameters, and scores are dimensionless.

## Target

For every \(0<a\le b<\infty\), there exists \(c_0>0\) such that for all fixed \(c\ge c_0\) and all fixed \(0<\delta<1\), there exist \(\beta>0\) and an integer \(N\ge 0\) with the following property. For every even \(n\ge\max(2,N)\) and every \(0\le\gamma<1\) satisfying \(a\le\gamma n\ell\le b\), the mean \(m\) is positive and

\[
\Pr_U\bigl( |C_U-m|>\delta m\bigr)\le \exp(-\beta n).
\]

The constants \(\beta,N\) may depend on \(a,b,c,\delta\). Thus the bound is uniform in the noise rate within each given scaling band, with a positive exponent independent of system size.

## Lean correspondence and submission

`siteCount p = (p + 1) * 2` ranges over the positive even sizes. `Site` uses cyclic indices and `Basis` consists of all binary assignments to the sites. `layerSite` pairs the sites by the equivalence \((j,s)\mapsto 2j+s\), followed on odd layers by cyclic addition of one. `Gate` is the complex `Matrix.unitaryGroup` on the four two-bit basis states, `gateLaw` normalizes its Haar measure on the whole group, and `circuitLaw` takes the finite product over all layer and pair indices. `layerOperator` multiplies the gate matrix entries in the corresponding row and column bit pairs.

For the matrix unit \(|u\rangle\langle v|\), `depolarizingEntry` uses its trace \(\mathbf 1_{u=v}\) to form the noise term in entry \((x,y)\). The products of these entries over sites, summed against the input matrix coefficients, implement `depolarize`. `initialState` is the all-zero projector and `outputState` folds the layer updates in order. `outputProbability` takes the real part of the final diagonal entry, which is real for a density matrix. `collisionExcess`, `meanExcess`, and `layerCount` give \(C_U\), \(m\), and \(\ell\). The target compares the Haar product measure of the strict relative-deviation event with the exponential bound.

Submit `Solution.lean` using the definitions from `Challenge.lean` and a kernel-checked proof of `exponential_concentration_weak_noise`. Credit is for proving the exact elaborated statement.

## Record

**Published noisy result for the mean.** Set \(v=1-(1-\gamma)^2\). Dalzell, Hunter-Jones, and Brandão identify \(m=Z_2-1=\mathcal Z_v-1\). For the periodic layered architecture, their Lemma 1 gives \(B_v\le m\le B_v e^{K_v}\) for \(0<v\le c_5/n\) and \(n\ge n'_0\), with

\[
B_v=\frac{2^n-1}{2^n+1}\left(1-\frac{1-(1-3v/4)^n}{1-4^{-n}}\right)^\ell,
\qquad
K_v=c_0 n\ell v^2+c_1 nv d_{\rm AC}+c_2 e^{-c_3(\ell-d_{\rm AC})+2vn\ell}
      +c_4 nv\log(1/(nv)).
\]

The \(c_i,n'_0\) here are the source's architecture-dependent constants. The anti-concentration depth \(d_{\rm AC}=2s_{\rm AC}/n\) uses the first gate count \(s_{\rm AC}\) where \(Z_0=2^n\mathbb E_U\sum_x p_U(x)^2\) falls to \(4\cdot 2^n/(2^n+1)\) or below, with \(p_U\) the noiseless output at that gate count. To match the circuit conventions, the paper's extra ideal one-site end layers can be absorbed into the adjacent Haar gates by Haar invariance and local depolarizing covariance. Its Theorem 3 bounds expected distance to a white-noise mixture. [Communications in Mathematical Physics (2024)](https://doi.org/10.1007/s00220-024-04958-z) · [arXiv:2111.14907v1, Eq. (4), Eqs. (39)–(41), Appendix B.1 Eqs. (113)–(115), Eq. (128), and §3.3](https://arxiv.org/abs/2111.14907v1)

**Noiseless instance-wise benchmark.** For an ideal \(D^{-5}\)-approximate unitary 4-design on dimension \(D=2^n\), with error measured in the diamond norm of the four-copy channel, Hunter-Jones and Haferkamp give \(\Pr(|C_U-(D-1)/(D+1)|\ge\varepsilon)\le 5/(D\varepsilon^2)\) for \(\varepsilon>0\). This is their Eq. (9) scaled to \(C_U\). Their Outlook asks for concentration under local depolarizing noise, the regime of the target above. [arXiv:2602.22692v1, Definition 2, Proposition 1 and Outlook](https://arxiv.org/abs/2602.22692v1)
