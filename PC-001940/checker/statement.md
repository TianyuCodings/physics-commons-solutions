# Weak-coupling exactness for local electromagnetic extinction bounds

The checked sub-question is whether there is a dimension-independent weak-coupling condition for exact extinction bounds in the unmodified, fully pixel-local conservation-law QCQP. The scope is single-frequency reciprocal scattering with one scalar polarization degree of freedom per pixel and vacuum or one prescribed material at each pixel. The objective is extinction, a linear special case of the quadratic objectives in PC-001940.

Use the time convention \(e^{-i\omega t}\) and an orthonormal, spatially localized real basis. For \(n\geq 1\) pixels let \(b\in\mathbb C^n\) be the incident field, \(x\in\mathbb C^n\) the polarization, and \(U=X_\bullet^{-1}-G_0\) the inverse full-material susceptibility minus the outgoing background Green matrix. Both real and imaginary parts of each pixel balance are imposed. In the notation of Eq. (2) the witnesses \(Q_i\) are the individual coordinate projectors. [Molesky et al., arXiv:2504.14083, Eq. (2)](https://arxiv.org/abs/2504.14083)

Use dimensionless inputs by dividing the physical \(U\) by a positive reference diagonal loss \(u_0\), dividing the incident field by a positive amplitude \(b_0\), and multiplying the physical polarization by \(u_0/b_0\). At fixed frequency the physical extinguished power is \(\omega b_0^2 f(x)/(2u_0)\). [Kuang and Miller, arXiv:2008.13325, Eq. (S23)](https://arxiv.org/abs/2008.13325)

The original QCQP maximizes

\[
f(x)=\operatorname{Im}\sum_{i=1}^n \overline{b_i}x_i
\qquad\text{subject to}\qquad
r_i(x)=\overline{x_i}\bigl(b_i-(Ux)_i\bigr)=0\quad(1\leq i\leq n).
\]

`localPowerResidual` and `extinction` are \(r_i\) and \(f\). The full-material field satisfying \(Ux=b\) is feasible. In general each equality permits either vacuum polarization \(x_i=0\) or the full-material field equation at that pixel.

`lagrangian` is \(f(x)+\operatorname{Re}\sum_i\overline{\mu_i}r_i(x)\) for \(\mu\in\mathbb C^n\). The dual value is the infimum over \(\mu\) of its supremum over all \(x\in\mathbb C^n\). For the SDP, `LiftedFeasible` requires a Hermitian positive semidefinite \((n+1)\times(n+1)\) matrix \(Y\) with constant coordinate \(0\) (`none`) and field coordinates \(1,\dots,n\) (`some i`), satisfying

\[
Y_{00}=1,\qquad b_iY_{0i}=\sum_j U_{ij}Y_{ji}\quad(1\leq i\leq n).
\]

`liftedExtinction` is \(\operatorname{Im}\sum_i\overline{b_i}Y_{i0}\). The rank-one lift \(Y=(1,x)(1,x)^*\) recovers both the original constraints and score. The relaxation allows arbitrary rank.

## Lean target

For every real \(M\geq 1\), `weak_coupling_extinction_exact` asks for a radius \(0<\eta<1\), depending on \(M\) only, such that for every \(n\geq 1\) and inputs satisfying

\[
U^\mathsf T=U,\qquad 1\leq -\operatorname{Im}U_{ii},\qquad |U_{ii}|\leq M,\qquad
\sum_{j\ne i}|U_{ij}|\leq\eta,\qquad 1\leq |b_i|\leq2\quad(1\leq i\leq n),
\]

there exist a full-material field \(x_0\) with \(Ux_0=b\) and multipliers \(\mu\) such that the Lagrangian is bounded by \(f(x_0)\) on every field and the lifted objective is bounded by \(f(x_0)\) on every SDP-feasible matrix. The field, rank-one lift and multipliers then certify the same attained optimum in the QCQP, SDP and dual. Reciprocity uses the ordinary transpose and the row sum uses only off-diagonal entries. A proof would give a sufficient condition in terms of input data alone, usable for arbitrarily many coupled pixels.

Submit `Solution.lean` with a proof of the named target and the same elaborated statement and definitions.

## Published benchmarks

Lemma 4 of arXiv:2504.14083 gives exactness when a Sion maximizer reaches the boundary of a compact positive-definite constraint. The chordal result of arXiv:2303.17691, Sec. I.2, gives a relaxation rank bound from a clique size for sparse differential-equation formulations. The 2026 tutorial discusses the open question of when the constraints at the finest spatial resolution suffice. [Molesky et al., arXiv:2504.14083, Lemma 4](https://arxiv.org/abs/2504.14083) · [Gertler et al., arXiv:2303.17691, Secs. I.2–I.3](https://arxiv.org/abs/2303.17691) · [Miller and Monticone, arXiv:2605.24738, Sec. 5.3](https://arxiv.org/abs/2605.24738)
