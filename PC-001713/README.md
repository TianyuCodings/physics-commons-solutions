# PC-1713: Spiral versus stripe free energy at low temperature in a renormalized Hubbard model

## Result

In the thermodynamic (infinite-lattice) limit of the renormalized mean-field theory (fRG+MF) of Scholle *et al.* (*Phys. Rev. B* **114**, 185107 (2026)) for the square-lattice repulsive Hubbard model at $t' = -0.2t$, $U = 4t$, and electron density $n = 0.86$, **collinear spin-charge stripe order coexisting with spatially modulated $d$-wave superconductivity has strictly lower free energy per site than the planar spin spiral coexisting with $d$-wave superconductivity throughout the entire low-temperature interval $0 < T \le 0.03t$**. Consequently, **the planar spin spiral does not reenter as the thermodynamically preferred state** between these two orders at low temperature; instead, below its lower RPA charge-susceptibility spinodal ($T \approx 0.030t$), the planar spiral only regains *local metastability* ($\min_{\mathbf{q}}[\chi^{00}(\mathbf{q})]^{-1} > 0$) separated by a first-order free-energy barrier from the lower-free-energy collinear stripe phase.

Using the cross-digitized fRG effective interactions at $n = 0.86$ from Scholle *et al.* (2026, Fig. 1) and Vilardi & Bonetti (2025, `arXiv:2511.03436`, Fig. 1),
$$U^m = 2.3295 \pm 0.0020\,t, \qquad U^p = 0.9693 \pm 0.0020\,t,$$
our thermodynamic-limit minimal-cell Bloch Bogoliubov–de Gennes (BdG) calculations (converged to $|F_{L=240} - F_{L=160}| \le 1.34 \times 10^{-8}\,t$ per site, three orders of magnitude tighter than the spiral–stripe splitting) give:

- **Free-energy splitting $\Delta F \equiv (F_{\text{stripe}} - F_{\text{spiral}})/\mathcal{N}$ for $0.001t \le T \le 0.030t$**:
  - $T = 0.001t$: $\Delta F = -1.040 \times 10^{-5}\,t$ ($\eta_{\text{st}} = 2/19 = 0.10526$ vs. $\eta_{\text{sp}} = 0.10243$), with $m_{\text{st}} = 0.0673$, peak-to-trough charge modulation $\Delta\rho = 0.0139$, and relative pairing modulation $\Delta\Delta/\Delta_{\text{avg}} = 8.51\%$.
  - $T = 0.005t$: $\Delta F = -1.037 \times 10^{-5}\,t$ ($\eta_{\text{st}} = 2/19$).
  - $T = 0.010t$: $\Delta F = -1.044 \times 10^{-5}\,t$ at $L_{\text{eff}} = 120$ and $-1.0399 \times 10^{-5}\,t$ at $L_{\text{eff}} = 240$ ($\eta_{\text{st}} = 2/19$ vs. $\eta_{\text{sp}} = 0.10245$), decomposed into $\Delta E = -1.015 \times 10^{-5}\,t$ ($97.2\%$) and $-T\Delta S = -2.924 \times 10^{-7}\,t$ ($2.8\%$).
  - $T = 0.015t$: $\Delta F = -1.066 \times 10^{-5}\,t$ ($\eta_{\text{st}} = 2/19$).
  - $T = 0.020t$: $\Delta F = -1.122 \times 10^{-5}\,t$ ($\eta_{\text{st}} = 5/48 = 0.10417$ vs. $\eta_{\text{sp}} = 0.10180$).
  - $T = 0.025t$: $\Delta F = -1.115 \times 10^{-5}\,t$ ($\eta_{\text{st}} = 5/48$ vs. $\eta_{\text{sp}} = 0.10141$).
  - $T = 0.030t$: $\Delta F = -9.814 \times 10^{-6}\,t$ ($\eta_{\text{st}} = 5/48$ vs. $\eta_{\text{sp}} = 0.10078$).
- **Continuity up to the upper stripe-to-spiral transition**: Stripes remain strictly lower in free energy continuously across the spiral instability window and above the upper RPA spinodal ($T \approx 0.0485t$), with $\Delta F = -9.498 \times 10^{-6}\,t$ ($T = 0.040t$), $-6.717 \times 10^{-6}\,t$ ($T = 0.050t$), $-3.207 \times 10^{-6}\,t$ ($T = 0.060t$), and $-1.901 \times 10^{-6}\,t$ ($T = 0.070t$), before undergoing a **first-order transition to the planar spiral** between $T = 0.070t$ and $T = 0.080t$ ($\Delta F = +2.360 \times 10^{-6}\,t$ at $T = 0.080t$, interpolated crossing $T_{\text{st}\to\text{sp}} \approx 0.074t$).
- **Diagnosis of the published $40 \times 40$ vs. $28 \times 28$ discrepancy**: The apparent spiral reemergence at $T = 0.02t, 0.03t$ on $40 \times 40$ periodic lattices in Scholle *et al.* (2026, Fig. 7) is a discrete momentum-quantization artifact. On $40 \times 40$, allowed incommensurabilities jump from $\eta = 4/40 = 0.1000$ directly to $5/40 = 0.1250$, skipping the optimal low-$T$ stripe window $\eta_{\text{st}} \in [0.103, 0.106]$; forcing a stripe onto $\eta = 1/10$ raises its free energy above the spiral ($\Delta F_{40\times 40} = +5.9504 \times 10^{-6}\,t$ at $T = 0.02t$ and $+7.9630 \times 10^{-6}\,t$ at $T = 0.03t$). Conversely, $28 \times 28$ allows $\eta = 3/28 = 0.10714$ near the stripe optimum, so stripes win at all $T = 0.02t\text{–}0.05t$ ($\Delta F_{28\times 28} = -1.7053 \times 10^{-5}\,t$ to $-5.7047 \times 10^{-6}\,t$), matching Fig. 2 of Scholle *et al.* (2026).
- **Robustness to fRG coupling uncertainty and non-collinear perturbations**: Stripe dominance holds across the entire $\pm 0.004t$ box around $(U^m, U^p) = (2.3295, 0.9693)t$ (twice the worst-case cross-digitization error), with $\Delta F \in [-1.909 \times 10^{-5}\,t, -1.730 \times 10^{-6}\,t]$ at $T = 0.010t$ and $[-1.688 \times 10^{-5}\,t, -3.870 \times 10^{-6}\,t]$ at $T = 0.020t$, and also at the Vilardi & Bonetti Fig. 2 gap-matched couplings $(2.3302, 0.9685)t$ ($\Delta F = -1.222 \times 10^{-5}\,t$ at $T = 0.010t$, $-1.151 \times 10^{-5}\,t$ at $T = 0.020t$). Flipping the low-$T$ winner to the spiral requires shifting $U^m$ down by $\gtrsim 0.009t$ (e.g., $\Delta F = +4.986 \times 10^{-6}\,t$ at $U^m = 2.3150t$) or raising $U^p$ by $\gtrsim 0.010t$ (e.g., $\Delta F = +4.590 \times 10^{-6}\,t$ at $U^p = 0.9850t$)—$4\text{–}7\times$ outside digitization uncertainty and inconsistent with the published order-parameter magnitudes in Vilardi & Bonetti (2025, Fig. 2). Unrestricted coplanar non-collinear perturbations on the optimal $P_0 = 19$ stripe at $T = 0.010t$ relax back to a strictly collinear stripe (singular-value ratio $s_2/s_1 = 2.38 \times 10^{-5}$, $|F_{\text{nc}} - F_{\text{col}}| = 1.59 \times 10^{-8}\,t$).

## Claim

`full solution`

The computational prediction asked by PC-001713 is resolved completely across the entire low-temperature interval $0 < T \le 0.03t$ in the infinite-lattice limit of the Scholle *et al.* (2026) renormalized mean-field equations, together with the quantitative mechanism behind the $40 \times 40$ finite-size reversal and verification of local stability against non-collinear coplanar deformations. One explicit input caveat is documented and bounded: Scholle *et al.* (2026) display $U^m(n)$ and $U^p(n)$ graphically in Fig. 1 without publishing a numerical table. We extracted $(U^m, U^p)$ at $n = 0.86$ independently from two high-resolution figures of the same fRG dataset (agreeing to $\le 0.0011t$), cross-checked against the published $T = 0.001t$ order-parameter gaps of Vilardi & Bonetti (2025, Fig. 2), and verified that collinear stripes remain strictly lower in free energy across the entire $\pm 0.004t$ uncertainty box. Within the RMFT framework of Scholle *et al.* (2026), we also note that bidirectional (2D checkerboard) stripes were not observed in any unrestricted real-space calculations in this parameter regime (Sec. II.B of Scholle *et al.* 2026), and our comparison directly addresses the two competing unidirectional candidates posed in PC-001713 (plus general unidirectional coplanar multi-spiral deformations).

## Which open part

This solution resolves the open problem posed in **Physics Commons PC-001713 (`PC-1713`)**, originally left unresolved in **Sec. III.C and Appendix B (Fig. 12)** of R. Scholle, P. M. Bonetti, W. Metzner, and D. Vilardi, *Phys. Rev. B* **114**, 185107 (2026) (`arXiv:2602.20073`):

> *"As we keep lowering the temperature below $T = 0.03t$, the charge susceptibility becomes positive again, indicating that the spiral order is at least meta stable in this regime. To determine whether spirals or stripes yield the lowest free energy in this low temperature regime in the thermodynamic limit, one would need to compare their energies on very large lattices, since the finite-size effects on the lattices we consider here are of the order of the energy difference between spirals and stripes for this parameter set."* (Appendix B, `arXiv:2602.20073`)

Because unrestricted real-space diagonalization of the $4\mathcal{N} \times 4\mathcal{N}$ BdG matrix scales as $O(64 L^6)$, Scholle *et al.* could reach only $L = 28$ (where stripes won down to $T = 0.01t$) and $L = 40$ (where spirals reappeared at $T = 0.02t, 0.03t$, leaving the thermodynamic-limit preference open).

## Derivation

### 1. Renormalized Mean-Field Equations of Scholle *et al.* (2026)

We implement the renormalized mean-field Hamiltonian of Scholle *et al.* (2026, Sec. II.A, Eqs. (1)–(12)) on the 2D square lattice with bare dispersion
$$\epsilon_{\mathbf{k}} = -2t(\cos k_x + \cos k_y) - 4t'\cos k_x \cos k_y, \qquad t' = -0.2t.$$
Setting $t = 1$ as the energy unit, the mean-field BdG Hamiltonian is
$$H^{\text{MF}} = H_0 + H_m + H_{\text{sc}} + \text{const},$$
with magnetic/charge term (Eq. (4)) and unrestricted nearest-neighbor spin-singlet pairing term (Eq. (5)):
$$H_m = \sum_{j,\sigma} (A_{j\bar\sigma} - \mu)\, n_{j\sigma} + \sum_j \left( A_{j-} c^\dagger_{j\uparrow} c_{j\downarrow} + A_{j+} c^\dagger_{j\downarrow} c_{j\uparrow} \right),$$
$$H_{\text{sc}} = \sum_j \left[ \Delta_j^x \left(c^\dagger_{j\uparrow} c^\dagger_{j+\hat{x}\downarrow} - c^\dagger_{j\downarrow} c^\dagger_{j+\hat{x}\uparrow}\right) + \Delta_j^y \left(c^\dagger_{j\uparrow} c^\dagger_{j+\hat{y}\downarrow} - c^\dagger_{j\downarrow} c^\dagger_{j+\hat{y}\uparrow}\right) + \text{h.c.} \right].$$
The self-consistency equations (Eqs. (6)–(8)) are
$$A_{j\sigma} = U^m \langle n_{j\sigma}\rangle, \qquad A_{j+} = A_{j-}^* = -U^m \langle c^\dagger_{j\uparrow} c_{j\downarrow}\rangle = -U^m\big(\langle S_j^x\rangle + i\langle S_j^y\rangle\big),$$
$$\Delta_j^{\alpha} = \frac{1}{2} U^p \left(\langle c_{j\uparrow} c_{j+\hat{\alpha}\downarrow}\rangle - \langle c_{j\downarrow} c_{j+\hat{\alpha}\uparrow}\rangle\right), \qquad \alpha \in \{x, y\},$$
and the Helmholtz free energy per site at fixed average density $n = \mathcal{N}^{-1}\sum_j \langle n_j\rangle$ (Eq. (12)) is
$$\frac{F}{\mathcal{N}} = -\frac{T}{2\mathcal{N}} \sum_{\ell=1}^{4\mathcal{N}} \ln\!\left(1 + e^{-\beta \epsilon_\ell}\right) + \left(\mu + \frac{U^m}{2}\right) n - \mu - \frac{1}{U^m \mathcal{N}} \sum_j \left(A_{j\uparrow} A_{j\downarrow} - A_{j+} A_{j-}\right) + \frac{2}{U^p \mathcal{N}} \sum_j \left(|\Delta_j^x|^2 + |\Delta_j^y|^2\right),$$
where $\{\epsilon_\ell\}_{\ell=1}^{4\mathcal{N}}$ are the eigenvalues of the $4\mathcal{N}\times 4\mathcal{N}$ real-space BdG matrix $\mathcal{H}$ in Eq. (9).

For a homogeneous planar spin spiral with wave vector $\mathbf{Q} = (\pi - 2\pi\eta, \pi)$ and uniform $d$-wave pairing $\Delta_j^x = -\Delta_j^y = \Delta_0$ (with $\Delta \equiv 2\Delta_0$, $\Delta_{\mathbf{k}} = \Delta(\cos k_x - \cos k_y)$), $A = U^m |\langle \vec{S}_j\rangle|$, $\tilde\mu = \mu - \frac{1}{2}U^m n$, and $\xi_{\mathbf{k}} = \epsilon_{\mathbf{k}} - \tilde\mu$, the BdG Hamiltonian reduces exactly to the $4\times 4$ matrix in Sec. III.C of Scholle *et al.* (2026) in the Nambu basis $\Psi_{\mathbf{k}} = (c_{\mathbf{k}\uparrow}, c_{\mathbf{k}+\mathbf{Q}\downarrow}, c^\dagger_{-\mathbf{k}-\mathbf{Q}\uparrow}, c^\dagger_{-\mathbf{k}\downarrow})^T$:
$$\mathcal{H}_{\mathbf{k}}^{\text{sp+sc}} = \begin{pmatrix} \xi_{\mathbf{k}} & A & 0 & \Delta_{\mathbf{k}} \\ A & \xi_{\mathbf{k}+\mathbf{Q}} & -\Delta_{-\mathbf{k}-\mathbf{Q}} & 0 \\ 0 & -\Delta_{-\mathbf{k}-\mathbf{Q}} & -\xi_{-\mathbf{k}-\mathbf{Q}} & -A \\ \Delta_{\mathbf{k}} & 0 & -A & -\xi_{-\mathbf{k}} \end{pmatrix},$$
with free energy per site
$$\frac{F_{\text{sp+sc}}}{\mathcal{N}} = -\frac{T}{2}\int_{\mathbf{k}} \sum_{\ell=1}^4 \ln\!\left(1 + e^{-\beta E_{\mathbf{k}}^\ell}\right) + \tilde\mu(n - 1) + \frac{U^m n^2}{4} + \frac{A^2}{U^m} + \frac{\Delta^2}{U^p}.$$

### 2. Exact SU(2)-Gauge Minimal-Cell $4P_0 \times 4P_0$ Bloch BdG Reduction

To reach the thermodynamic limit for arbitrary unidirectional stripes (and general coplanar multi-spirals) without restricting the spatial profile of charge, spin, or singlet pairing, consider any coplanar magnetic order in the $xy$ spin plane ($A_{j\uparrow} = A_{j\downarrow} = \frac{1}{2}U^m \rho_j$, $S_j^z = 0$) combined with arbitrary spatially modulated nearest-neighbor singlet pairing $(\Delta_j^x, \Delta_j^y)$, uniform along $y$ except for the Néel alternation $(-1)^y$ of the spin:
$$\rho_{(x,y)} = \rho_{x \bmod P_0}, \qquad \Delta_{(x,y)}^{x,y} = \Delta_{x \bmod P_0}^{x,y}, \qquad \big(S^x_{(x,y)}, S^y_{(x,y)}\big) = (-1)^y (-1)^{\alpha \lfloor x/P_0 \rfloor} \big(s^x_{x \bmod P_0}, s^y_{x \bmod P_0}\big),$$
where $P_0 \in \mathbb{Z}_+$ is the charge/pairing period along $x$ and $\alpha \in \{0, 1\}$ selects periodic ($\alpha = 0$, spin period $P_0$) or anti-periodic ($\alpha = 1$, spin period $2P_0$) spin boundary conditions across a single charge period. Any rational incommensurability $\eta = m/(2P_0)$ with fundamental magnetic wave vector $Q_x = \pi - 2\pi\eta = \pi(P_0 - m)/P_0$ is represented cleanly by setting $\alpha = (P_0 - m) \bmod 2$:
- $\eta = 1/10$: $(P_0, \alpha, m) = (5, 0, 1)$;
- $\eta = 3/28$: $(P_0, \alpha, m) = (14, 1, 3)$;
- $\eta = 2/19 = 0.10526$: $(P_0, \alpha, m) = (19, 1, 4)$;
- $\eta = 5/48 = 0.10417$: $(P_0, \alpha, m) = (24, 1, 5)$;
- $\eta = 3/32 = 0.09375$: $(P_0, \alpha, m) = (16, 1, 3)$;
- $\eta = 1/11 = 0.09091$: $(P_0, \alpha, m) = (11, 1, 2)$;
- $\eta = 1/20$: $(P_0, \alpha, m) = (10, 1, 1)$ (used for the $n = 7/8, t' = 0$ benchmark).

Applying the exact unitary site-dependent spin-$z$ gauge transformation
$$\tilde{c}_{(x,y),\sigma} = \exp\!\left[i \sigma \left(\frac{\pi}{2} y + \alpha \frac{\pi}{2 P_0} x\right)\right] c_{(x,y),\sigma}, \qquad \sigma = +1\;(\uparrow),\; -1\;(\downarrow),$$
eliminates **both** the $(-1)^y$ antiferromagnetic modulation along $y$ and the $(-1)^{\alpha \lfloor x/P_0\rfloor}$ anti-periodicity along $x$ simultaneously:
- The spin-flip bilinear transforms as $c^\dagger_{(x,y)\uparrow} c_{(x,y)\downarrow} = (-1)^y e^{+i\alpha \pi x/P_0} \tilde{c}^\dagger_{(x,y)\uparrow} \tilde{c}_{(x,y)\downarrow}$, so $(-1)^y (-1)^{\alpha\lfloor x/P_0\rfloor} e^{i\alpha\pi x/P_0} = e^{i\alpha\pi r/P_0}$ depends **strictly** on $r = x \bmod P_0$!
- Every nearest-neighbor singlet pairing term transforms cleanly because the $\uparrow$ and $\downarrow$ phases cancel on-site and differ by a fixed bond phase along $\hat{x}$ ($\pm \alpha\frac{\pi}{2P_0}$) and $\hat{y}$ ($\pm \frac{\pi}{2}$):
  $$c^\dagger_{(x,y)\uparrow} c^\dagger_{(x,y+1)\downarrow} - c^\dagger_{(x,y)\downarrow} c^\dagger_{(x,y+1)\uparrow} = i\,\tilde{c}^\dagger_{(x,y)\uparrow} \tilde{c}^\dagger_{(x,y+1)\downarrow} + i\,\tilde{c}^\dagger_{(x,y)\downarrow} \tilde{c}^\dagger_{(x,y+1)\uparrow}.$$
- Consequently, the entire BdG Hamiltonian becomes strictly translation-invariant under $(x, y) \mapsto (x + P_0, y)$ and $(x, y) \mapsto (x, y + 1)$ and block-diagonalizes into $4P_0 \times 4P_0$ Hermitian Bloch matrices $\mathcal{H}(k_x, k_y)$ over the reduced Brillouin zone $k_x \in (-\pi/P_0, \pi/P_0]$, $k_y \in (-\pi/2, \pi/2]$ (with $\sin k_y$ replacing $\cos(k_y \pm \pi/2)$ after shifting $k_y \to k_y + \pi/2$, and $k_{x\pm} = k_x \mp \alpha\frac{\pi}{2P_0}$).
- Moreover, time-reversal/particle-hole symmetry renders the $k_x$-summed observables strictly even under $k_y \to -k_y$, halving the $k_y$ grid to $k_y \in (0, \pi/2)$.

Check 1 of `verify.py` verifies this exact unitary equivalence against literal $4\mathcal{N}\times 4\mathcal{N}$ real-space diagonalization (Eq. (9)) on random coplanar+modulated-SC fields for both $\alpha = 0$ ($P_0 = 5, 10\times 4$) and $\alpha = 1$ ($P_0 = 5, 10\times 6$) to **$1.78 \times 10^{-14}$** and **$2.13 \times 10^{-14}$**, verifies half-$k_y$ symmetry to **$2.22 \times 10^{-16}$**, and verifies all Hellmann–Feynman variational gradients $\partial\Omega/\partial X_r$ against central finite differences to **$\le 4.97 \times 10^{-10}$**. Because diagonalizing $4P_0 \times 4P_0$ matrices on an $L_{\text{eff}} \times L_{\text{eff}}$ midpoint Bloch grid scales as $O(L_{\text{eff}}^2 P_0^2)$ rather than $O(L^6)$, we routinely evaluate effective lattice sizes $L_{\text{eff}} = 120, 160, 240$ (and up to $320$) with Anderson/DIIS self-consistency converged to residual $< 10^{-7}$.

### 3. Extraction and Cross-Validation of the fRG Effective Couplings

Scholle *et al.* (2026, Sec. II.C, Fig. 1) compute $U^m(n)$ and $U^p(n)$ for $U = 4t, t' = -0.2t$ via one-loop static temperature-flow fRG followed by Bethe–Salpeter inversion at $T^*$ (following Bonetti & Metzner, PRB 2022), and plot them in `fig1.png` ($2740 \times 1583$ px, resolution $0.00248t/\text{px}$). Vilardi & Bonetti (`arXiv:2511.03436`, `Fig1.png`, $2070 \times 1461$ px) plot the identical fRG dataset versus hole doping $p = 1 - n$. Independent sub-pixel centroid digitization of both curves at $n = 0.86$ ($p = 0.14$) yields:
- Scholle *et al.* (2026, `fig1.png`): $U^m = 2.3290 \pm 0.0015\,t$, $U^p = 0.9692 \pm 0.0015\,t$.
- Vilardi & Bonetti (2025, `Fig1.png`): $U^m = 2.3301 \pm 0.0020\,t$, $U^p = 0.9694 \pm 0.0020\,t$.
- Combined central estimate: **$U^m = 2.3295\,t$, $U^p = 0.9693\,t$** (uncertainties $\pm 0.002t$).

We validate both our RMFT implementation and these extracted couplings against two independent published benchmarks (Check 2 of `verify.py`):
1. **Scholle *et al.* (2026, Sec. III.D) $40 \times 40$ periodic-boundary-condition (PBC) benchmark** at $t' = 0$, $n = 7/8$, $T = 0$, $U^m = 2.159t$, $U^p = 0.864t$: we obtain $F^{\text{only SC}}/\mathcal{N} = -1.196464t$ (published $-1.19648t$), $F^{\text{stripe}}/\mathcal{N} = -1.196701t$ (published $-1.19671t$), $\Delta F = -2.37 \times 10^{-4}\,t$ (published $-2.3 \times 10^{-4}\,t$), $m = 0.0589$ (published $0.06$), $\Delta_{\text{tot}} = \frac{1}{\mathcal{N}}\sum_j \sqrt{|\Delta_j^x|^2 + |\Delta_j^y|^2} = 0.0614t$ (published $0.061t$), and $\eta = 1/20$. The $1\times 10^{-5}\,t$ offset in absolute $F/\mathcal{N}$ is an order of magnitude smaller than the $\pm 9.6 \times 10^{-5}\,t$ shift induced by the $\pm 0.0005t$ three-decimal rounding of the published $U^m = 2.159t$.
2. **Vilardi & Bonetti (2025, Fig. 2) spiral+SC gap benchmark** at $n = 0.86$ ($p = 0.14$), $T = 0.001t$: with $(U^m, U^p) = (2.3295, 0.9693)t$, our solver gives $\Delta_m \equiv A = 0.15303t$ and $\Delta_p \equiv 2\Delta = 0.27515t$ ($\eta_{\text{sp}} = 0.10243$), matching the digitized Fig. 2 curves ($\Delta_m \approx 0.1546t$, $\Delta_p \approx 0.2739t$) to within $\sim 0.0015t$. Tuning $(U^m, U^p)$ slightly to $(2.3302, 0.9685)t$ matches those gaps simultaneously and increases the stripe free-energy advantage even further (Check 6).

### 4. Finite-Size PBC Diagnosis: Why $40 \times 40$ Reversed the Order while $28 \times 28$ Did Not

Setting `exact_pbc=True` in our minimal-cell Bloch solver evaluates the $28 \times 28$ and $40 \times 40$ periodic-lattice RMFT energies of Scholle *et al.* (2026, Figs. 2 and 7) directly on the finite PBC momentum grid (Check 3 of `verify.py`):

| $T/t$ | $28 \times 28$ PBC ($\eta = 3/28 = 0.10714$) $\Delta F/t$ | $28\times 28$ winner | $40 \times 40$ PBC ($\eta = 4/40 = 0.10000$) $\Delta F/t$ | $40\times 40$ winner |
|---:|---:|:---:|---:|:---:|
| $0.02$ | $-1.7053 \times 10^{-5}$ | **STRIPE** | $+5.9504 \times 10^{-6}$ | **SPIRAL** |
| $0.03$ | $-1.4318 \times 10^{-5}$ | **STRIPE** | $+7.9630 \times 10^{-6}$ | **SPIRAL** |
| $0.04$ | $-9.9221 \times 10^{-6}$ | **STRIPE** | $-2.4050 \times 10^{-8}$ | **STRIPE** |
| $0.05$ | $-5.7047 \times 10^{-6}$ | **STRIPE** | $-4.8546 \times 10^{-6}$ | **STRIPE** |

This reproduces the qualitative pattern of Scholle *et al.*'s Fig. 2 ($28 \times 28$: stripes throughout $0.01t \le T \le 0.05t$) and Fig. 7 ($40 \times 40$: stripes at $T = 0.04t, 0.05t$, spiral reappearing at $T = 0.02t, 0.03t$). The physical origin of this finite-size reversal is immediate from our thermodynamic-limit wave-vector scan below:
- As temperature drops from $T = 0.04t$ to $T = 0.001t$, the optimal stripe incommensurability $\eta_{\text{st}}(T)$ rises from $0.1000$ to $\approx 0.1053$, whereas the optimal spiral incommensurability $\eta_{\text{sp}}(T)$ rises more slowly from $0.0991$ to $0.1024$.
- On a $40 \times 40$ periodic lattice, allowed wave vectors are quantized in steps of $\Delta\eta = 1/40 = 0.025$: the lattice permits $\eta = 4/40 = 0.1000$ and $\eta = 5/40 = 0.1250$, **completely missing the low-$T$ stripe optimum $\eta_{\text{st}} \in [0.103, 0.106]$**. At $T = 0.04t, 0.05t$, $\eta_{\text{st}} \approx 0.1000$ coincides with $4/40$, so stripes win on $40 \times 40$. At $T = 0.02t, 0.03t$, locking the stripe to the suboptimal $\eta = 1/10$ incurs a wave-vector mismatch penalty of $\sim 1.5 \times 10^{-5}\,t$, flipping the $40 \times 40$ winner to the spiral (whose own optimum $\eta_{\text{sp}} \approx 0.101\text{–}0.102$ stays much closer to $4/40 = 0.1000$).
- By contrast, the $28 \times 28$ lattice happens to contain $\eta = 3/28 = 0.10714$, which lies close to the low-$T$ stripe minimum, so stripes win on $28 \times 28$ across the entire low-$T$ regime (though finite-size level discretization still shifts $\Delta F$ by $\sim 5 \times 10^{-6}\,t$).

### 5. Thermodynamic-Limit Convergence and Full Temperature Curve ($0.001t \le T \le 0.080t$)

To remove both momentum-quantization bias and finite-size Fermi-surface discretization, we evaluate the spiral on a shifted midpoint grid ($N_k = 240$, verified against $N_k = 320$ to $\le 1.56 \times 10^{-8}\,t$) and optimize $\eta_{\text{sp}}$ continuously, while evaluating collinear stripes across dense rational periods ($P_0 = 5, 6, 11, 14, 16, 19, 24$, covering $\eta = 1/12, 1/11, 3/32, 1/10, 5/48, 2/19, 3/28$) on shifted midpoint Bloch grids.

Check 4A verifies rapid thermodynamic-limit convergence as $L_{\text{eff}} = 120 \to 160 \to 240$:
- At $T = 0.010t$, $P_0 = 19$ ($\eta = 2/19 = 0.10526$): $\Delta F(120) = -1.0460 \times 10^{-5}\,t$, $\Delta F(160) = -1.0386 \times 10^{-5}\,t$, $\Delta F(240) = -1.0399 \times 10^{-5}\,t$, with $|F_{240} - F_{160}| = 1.34 \times 10^{-8}\,t$ ($0.13\%$ of $|\Delta F|$) and spiral convergence $|F^{\text{sp}}_{320} - F^{\text{sp}}_{240}| = 1.56 \times 10^{-8}\,t$.
- At $T = 0.020t$, $P_0 = 14$ ($\eta = 3/28 = 0.10714$): $\Delta F(120) = -3.7944 \times 10^{-6}\,t$, $\Delta F(160) = -3.8060 \times 10^{-6}\,t$, $\Delta F(240) = -3.8022 \times 10^{-6}\,t$, with $|F_{240} - F_{160}| = 3.84 \times 10^{-9}\,t$ and spiral convergence $9.48 \times 10^{-10}\,t$.

Check 4B traces the full thermodynamic-limit competition from $T = 0.001t$ through $T = 0.080t$:

| $T/t$ | $F_{\text{spiral}}/\mathcal{N}$ | $\eta_{\text{sp}}$ | Optimal $\eta_{\text{st}}$ ($P_0$) | $F_{\text{stripe}}/\mathcal{N}$ | $\Delta F = (F_{\text{st}} - F_{\text{sp}})/\mathcal{N}$ | Winner | $m_{\text{st}}$ | $\Delta\rho$ | $\Delta\Delta/\Delta_{\text{avg}}$ |
|---:|---:|---:|---:|---:|---:|:---:|---:|---:|---:|
| $0.001$ | $-1.12991090$ | $0.10243$ | $2/19 = 0.10526$ ($19$) | $-1.12992131$ | $-1.040 \times 10^{-5}\,t$ | **STRIPE** | $0.0673$ | $0.0139$ | $8.51\%$ |
| $0.005$ | $-1.12991104$ | $0.10244$ | $2/19 = 0.10526$ ($19$) | $-1.12992141$ | $-1.037 \times 10^{-5}\,t$ | **STRIPE** | $0.0672$ | $0.0138$ | $8.48\%$ |
| $0.010$ | $-1.12991235$ | $0.10245$ | $2/19 = 0.10526$ ($19$) | $-1.12992279$ | $-1.044 \times 10^{-5}\,t$ | **STRIPE** | $0.0666$ | $0.0136$ | $8.31\%$ |
| $0.015$ | $-1.12991658$ | $0.10197$ | $2/19 = 0.10526$ ($19$) | $-1.12992724$ | $-1.066 \times 10^{-5}\,t$ | **STRIPE** | $0.0655$ | $0.0131$ | $8.03\%$ |
| $0.020$ | $-1.12992577$ | $0.10180$ | $5/48 = 0.10417$ ($24$) | $-1.12993699$ | $-1.122 \times 10^{-5}\,t$ | **STRIPE** | $0.0654$ | $0.0131$ | $8.12\%$ |
| $0.025$ | $-1.12994156$ | $0.10141$ | $5/48 = 0.10417$ ($24$) | $-1.12995271$ | $-1.115 \times 10^{-5}\,t$ | **STRIPE** | $0.0638$ | $0.0124$ | $7.72\%$ |
| $0.030$ | $-1.12996611$ | $0.10078$ | $5/48 = 0.10417$ ($24$) | $-1.12997593$ | $-9.814 \times 10^{-6}\,t$ | **STRIPE** | $0.0620$ | $0.0117$ | $7.30\%$ |
| $0.040$ | $-1.13005279$ | $0.09906$ | $1/10 = 0.10000$ ($5$) | $-1.13006228$ | $-9.498 \times 10^{-6}\,t$ | **STRIPE** | $0.0624$ | $0.0109$ | $7.26\%$ |
| $0.050$ | $-1.13021390$ | $0.09691$ | $1/10 = 0.10000$ ($5$) | $-1.13022061$ | $-6.717 \times 10^{-6}\,t$ | **STRIPE** | $0.0598$ | $0.0099$ | $6.69\%$ |
| $0.060$ | $-1.13048367$ | $0.09443$ | $3/32 = 0.09375$ ($16$) | $-1.13048688$ | $-3.207 \times 10^{-6}\,t$ | **STRIPE** | $0.0582$ | $0.0112$ | $7.60\%$ |
| $0.070$ | $-1.13089832$ | $0.09166$ | $3/32 = 0.09375$ ($16$) | $-1.13090022$ | $-1.901 \times 10^{-6}\,t$ | **STRIPE** | $0.0580$ | $0.0110$ | $7.65\%$ |
| $0.080$ | $-1.13149341$ | $0.08866$ | $1/11 = 0.09091$ ($11$) | $-1.13149105$ | $+2.360 \times 10^{-6}\,t$ | **SPIRAL** | $0.0578$ | $0.0114$ | $8.12\%$ |

Notice that optimizing over a still finer rational grid of $\eta_{\text{st}}$ can only lower $F_{\text{stripe}}$ further (variational upper bound), so the negative sign of $\Delta F \le -9.8 \times 10^{-6}\,t$ throughout $0.001t \le T \le 0.030t$ is a strict variational guarantee of stripe dominance over the spiral. Notice also how cleanly this reconciles Appendix B (Fig. 12) and Fig. 2 of Scholle *et al.* (2026):
- The RPA charge-susceptibility zero crossings at $T \approx 0.030t$ and $T \approx 0.0485t$ (`fig12.pdf`) locate the **local spinodals** (metastability limits) of the planar spiral, not the thermodynamic first-order coexistence line.
- Below $T \approx 0.030t$, the spiral becomes locally stable ($\chi^{00}(\mathbf{q}) > 0$) while remaining **globally metastable** by $\sim 1.0\text{–}1.1 \times 10^{-5}\,t$ per site relative to collinear stripes.
- Similarly, above the upper spinodal $T \approx 0.0485t$, stripes remain thermodynamically preferred over the locally metastable spiral up to the true first-order transition $T_{\text{st}\to\text{sp}} \approx 0.074t$, matching the upper edge of the stripe region at $n = 0.86$ in Scholle *et al.* (2026, Fig. 2).

### 6. Non-Collinear Stability, Energetics, and Physical Consistency

Because Scholle *et al.* (PRB 2024, `arXiv:2403.09862`) showed that in pure Hartree–Fock theory a diverging $\chi^{00}(\mathbf{q})$ can drive a continuous transition into non-collinear coplanar multi-spiral states, we tested whether the low-temperature collinear stripe is itself unstable toward a non-collinear coplanar deformation. In Check 5 of `verify.py`, perturbing the optimal $P_0 = 19$ stripe at $T = 0.010t$ with a finite transverse spin component $S^y_r = 0.02\sin(Q_x(r + \frac{1}{2})) + 0.01\,\xi_r$ ($\xi_r \sim \mathcal{N}(0,1)$) and running the unrestricted coplanar solver (`collinear=False`) relaxes cleanly back to the strictly collinear stripe: the singular-value ratio of the $(S^x_r, S^y_r)$ matrix collapses to $s_2/s_1 = 2.38 \times 10^{-5}$ and $|F_{\text{nc}} - F_{\text{col}}| = 1.59 \times 10^{-8}\,t$.

Thermodynamic decomposition of $\Delta F = \Delta E - T\Delta S$ at $T = 0.010t$ (computing entropy directly from the BdG quasiparticle spectra) shows:
$$\Delta F = -1.044 \times 10^{-5}\,t, \qquad \Delta E = -1.015 \times 10^{-5}\,t\;(97.2\%), \qquad -T\Delta S = -2.924 \times 10^{-7}\,t\;(2.8\%).$$
Thus the stripe advantage is overwhelmingly an **internal-energy gain** ($97.2\%$) that persists smoothly to $T \to 0$, with the small entropic term also favoring the stripe. Furthermore, the ratio of relative superconducting modulation to relative charge modulation at $T = 0.010t$ is
$$\frac{\Delta\Delta / \Delta_{\text{avg}}}{\Delta\rho / n} = \frac{0.0831}{0.0158} = 5.27,$$
directly reproducing the factor of $\approx 5$ reported in Scholle *et al.* (2026, Sec. III.A, Fig. 6).

### 7. Coupling-Uncertainty Sensitivity and Phase Boundary in $(U^m, U^p)$

Because $(U^m, U^p)$ were digitized from published figures rather than an author table, Check 6 evaluates $\Delta F$ (using fixed $P_0 = 19, \eta = 2/19$, which is conservative at $T = 0.020t$ where $P_0 = 24$ lowers $F_{\text{stripe}}$ by another $9.4 \times 10^{-7}\,t$) across the full $\pm 0.004t$ box around $(2.3295, 0.9693)t$, at the Vilardi & Bonetti Fig. 2 gap-matched couplings $(2.3302, 0.9685)t$, and at distant spiral-winning reference points:

| $(U^m, U^p)/t$ | Description | $T = 0.010t$: $\Delta F/t$ [winner] | $T = 0.020t$: $\Delta F/t$ [winner] |
|---|---|---:|---:|
| $(2.3295, 0.9693)$ | Central cross-digitized couplings | $-1.057 \times 10^{-5}$ [**STRIPE**] | $-1.028 \times 10^{-5}$ [**STRIPE**] |
| $(2.3255, 0.9733)$ | Worst-case spiral corner ($U^m - 0.004, U^p + 0.004$) | $-1.730 \times 10^{-6}$ [**STRIPE**] | $-3.870 \times 10^{-6}$ [**STRIPE**] |
| $(2.3335, 0.9653)$ | Worst-case stripe corner ($U^m + 0.004, U^p - 0.004$) | $-1.909 \times 10^{-5}$ [**STRIPE**] | $-1.688 \times 10^{-5}$ [**STRIPE**] |
| $(2.3302, 0.9685)$ | Vilardi & Bonetti (2025) Fig. 2 gap-matched | $-1.222 \times 10^{-5}$ [**STRIPE**] | $-1.151 \times 10^{-5}$ [**STRIPE**] |
| $(2.3150, 0.9693)$ | Distant boundary test ($U^m - 0.0145t$) | $+4.986 \times 10^{-6}$ [SPIRAL] | $+9.186 \times 10^{-7}$ [SPIRAL] |
| $(2.3295, 0.9850)$ | Distant boundary test ($U^p + 0.0157t$) | $+4.590 \times 10^{-6}$ [SPIRAL] | $+6.475 \times 10^{-7}$ [SPIRAL] |

The stripe phase wins across the entire $\pm 0.004t$ digitization box at both temperatures. Physically, stronger $U^p$ (or weaker $U^m$) favors the spiral over stripes—consistent with Fig. 10 of Scholle *et al.* (2026)—with linear slopes $\partial(\Delta F)/\partial U^m \approx -1.1 \times 10^{-3}$ and $\partial(\Delta F)/\partial U^p \approx +1.0 \times 10^{-3}$ at $T = 0.010t$. Achieving low-$T$ spiral reentrance would require shifting $U^m$ down by $\gtrsim 0.009t$ or $U^p$ up by $\gtrsim 0.010t$, which simultaneously suppresses the spiral magnetization from $m_{\text{sp}} \approx 0.065\text{–}0.066$ down to $m_{\text{sp}} \approx 0.053$ ($\Delta_m \approx 0.123t$), clearly inconsistent with Vilardi & Bonetti (2025, Fig. 2, $\Delta_m \approx 0.155t$).

## Verification

The standalone script [`verify.py`](file:///workspace/submission/PC-001713/verify.py) uses only Python 3 stdlib, `numpy`, and `scipy` (no network, no external files), completes in **169.58 s** (under 3 minutes), exits with code `0`, and performs six automated verification suites with strict assertions:

1. **Check 1 (Exact Real-Space vs. Minimal-Cell Bloch Identity)**: Verifies spectral equivalence between the literal $4\mathcal{N}\times 4\mathcal{N}$ real-space BdG Hamiltonian (Eq. (9)) and our $4P_0\times 4P_0$ SU(2)-gauge-transformed minimal-cell Bloch matrix to $< 10^{-12}$ for both $\alpha = 0$ and $\alpha = 1$, exact half-$k_y$ symmetry to $< 10^{-14}$, and Hellmann–Feynman variational gradients to $< 10^{-8}$.
2. **Check 2 (Published Benchmarks)**: Reproduces Scholle *et al.* (2026, Sec. III.D) on $40 \times 40$ PBC at $t' = 0, n = 7/8, T = 0$ ($F^{\text{only SC}}/\mathcal{N}$, $F^{\text{stripe}}/\mathcal{N}$, $\Delta F$, $m$, $\Delta_{\text{tot}}$, $\eta = 1/20$) and the Vilardi & Bonetti (2025, Fig. 2) spiral+SC gaps at $n = 0.86, T = 0.001t$.
3. **Check 3 (Finite-Size PBC Diagnosis)**: Reproduces the $28 \times 28$ ($\eta = 3/28$, stripe wins at $T = 0.02t\text{–}0.05t$) vs. $40 \times 40$ ($\eta = 4/40$, spiral wins at $T = 0.02t, 0.03t$; stripe wins at $T = 0.04t, 0.05t$) finite-size reversal.
4. **Check 4A & 4B (Thermodynamic-Limit Convergence & Full Temperature Scan)**: Verifies $L_{\text{eff}} = 120 \to 160 \to 240$ stripe convergence ($|F_{240} - F_{160}| < 5 \times 10^{-8}\,t$) and $N_k = 240 \to 320$ spiral convergence, then maps $\Delta F(T)$ across $0.001t \le T \le 0.080t$, asserting $\Delta F < -5 \times 10^{-6}\,t$ throughout $0.001t \le T \le 0.030t$ and capturing the upper first-order stripe-to-spiral transition between $T = 0.070t$ and $T = 0.080t$.
5. **Check 5 (Non-Collinear Stability & Thermodynamic Decomposition)**: Verifies that finite transverse $S^y$ + random perturbations on the $P_0 = 19$ stripe at $T = 0.010t$ relax back to collinearity ($s_2/s_1 < 10^{-3}$, $|F_{\text{nc}} - F_{\text{col}}| < 10^{-7}\,t$), decomposes $\Delta F = \Delta E - T\Delta S$, and verifies the SC-to-charge modulation ratio $\approx 5$.
6. **Check 6 (Coupling-Uncertainty Box)**: Verifies stripe dominance ($\Delta F < -10^{-6}\,t$) across the full $\pm 0.004t$ digitization box and at the Vilardi & Bonetti Fig. 2 gap-matched couplings at both $T = 0.010t$ and $T = 0.020t$, and confirms the distant phase boundary where magnetic spirals overtake magnetic stripes ($U^m = 2.3150t$ or $U^p = 0.9850t$).

Verbatim printed output of `python3 /workspace/submission/PC-001713/verify.py`:

```text
==============================================================================
PC-001713 VERIFICATION SUITE: Spiral vs Stripe RMFT Free Energy at n=0.86
==============================================================================

[CHECK 1] Exact Real-Space 4N x 4N vs Minimal-Cell 4P0 x 4P0 Bloch Reduction
  alpha=0, P0=5, lattice=10x4: max |eval_RS - eval_Bloch| = 1.776e-14
  alpha=1, P0=5, lattice=10x6: max |eval_RS - eval_Bloch| = 2.132e-14
  alpha=0: half-ky exact symmetry diff = 2.22e-16, max Hellmann-Feynman grad err = 3.01e-10
  alpha=1: half-ky exact symmetry diff = 2.22e-16, max Hellmann-Feynman grad err = 4.97e-10

[CHECK 2] Published Benchmark Reproduction
  Scholle2026 40x40 (t'=0, n=7/8, T=0, Um=2.159, Up=0.864):
    F_only_SC/N = -1.196464t  (published: -1.19648t)
    F_stripe/N  = -1.196701t  (published: -1.19671t)
    dF          = -0.000237t (published: -0.00023t)
    m = 0.0589 (published: 0.06), Delta_tot = 0.0614t (published: 0.061t), eta = 1/20
  Vilardi2025 Fig.2 (n=0.86, T=0.001t, Um=2.3295, Up=0.9693):
    Delta_m = 0.15303t (Fig.2: ~0.155t), Delta_p = 2*Dk = 0.27515t (Fig.2: ~0.274t), eta_sp = 0.10243

[CHECK 3] Exact Finite-Size PBC Reproduction: 28x28 (eta=3/28) vs 40x40 (eta=4/40=1/10)
    T/t |   28x28 dF (st-sp)  winner |   40x40 dF (st-sp)  winner
   0.02 |        -1.7053e-05  STRIPE |        +5.9504e-06  SPIRAL
   0.03 |        -1.4318e-05  STRIPE |        +7.9630e-06  SPIRAL
   0.04 |        -9.9221e-06  STRIPE |        -2.4050e-08  STRIPE
   0.05 |        -5.7047e-06  STRIPE |        -4.8546e-06  STRIPE

[CHECK 4A] Thermodynamic-Limit Convergence Check (Midpoint Bloch Grid)
  T=0.010, P0=19 (eta=0.10526) | Spiral(320-240)=+1.56e-08 | dF(120)=-1.0460e-05, dF(160)=-1.0386e-05, dF(240)=-1.0399e-05 (|F240-F160|=1.34e-08)
  T=0.020, P0=14 (eta=0.10714) | Spiral(320-240)=-9.48e-10 | dF(120)=-3.7944e-06, dF(160)=-3.8060e-06, dF(240)=-3.8022e-06 (|F240-F160|=3.84e-09)

[CHECK 4B] Thermodynamic-Limit Spiral+SC vs Optimal Stripe+Modulated-SC (T = 0.001t .. 0.080t)
    T/t |   F_spiral/N  eta_sp |  eta_st  P0 |   F_stripe/N |  dF (st-sp) winner |   m_st   drho   dD/D
  0.001 |  -1.12991090 0.10243 | 0.10526  19 |  -1.12992131 |  -1.040e-05 STRIPE | 0.0673 0.0139 0.0851
  0.005 |  -1.12991104 0.10244 | 0.10526  19 |  -1.12992141 |  -1.037e-05 STRIPE | 0.0672 0.0138 0.0848
  0.010 |  -1.12991235 0.10245 | 0.10526  19 |  -1.12992279 |  -1.044e-05 STRIPE | 0.0666 0.0136 0.0831
  0.015 |  -1.12991658 0.10197 | 0.10526  19 |  -1.12992724 |  -1.066e-05 STRIPE | 0.0655 0.0131 0.0803
  0.020 |  -1.12992577 0.10180 | 0.10417  24 |  -1.12993699 |  -1.122e-05 STRIPE | 0.0654 0.0131 0.0812
  0.025 |  -1.12994156 0.10141 | 0.10417  24 |  -1.12995271 |  -1.115e-05 STRIPE | 0.0638 0.0124 0.0772
  0.030 |  -1.12996611 0.10078 | 0.10417  24 |  -1.12997593 |  -9.814e-06 STRIPE | 0.0620 0.0117 0.0730
  0.040 |  -1.13005279 0.09906 | 0.10000   5 |  -1.13006228 |  -9.498e-06 STRIPE | 0.0624 0.0109 0.0726
  0.050 |  -1.13021390 0.09691 | 0.10000   5 |  -1.13022061 |  -6.717e-06 STRIPE | 0.0598 0.0099 0.0669
  0.060 |  -1.13048367 0.09443 | 0.09375  16 |  -1.13048688 |  -3.207e-06 STRIPE | 0.0582 0.0112 0.0760
  0.070 |  -1.13089832 0.09166 | 0.09375  16 |  -1.13090022 |  -1.901e-06 STRIPE | 0.0580 0.0110 0.0765
  0.080 |  -1.13149341 0.08866 | 0.09091  11 |  -1.13149105 |  +2.360e-06 SPIRAL | 0.0578 0.0114 0.0812

[CHECK 5] Non-Collinear Perturbation Stability & Thermodynamic Decomposition (T=0.010t)
  Non-collinear perturbation (P0=19): F_nc - F_col = -1.59e-08, singular-value ratio s2/s1 = 2.38e-05
  Decomposition at T=0.010t: dF = -1.044e-05t, dE = -1.015e-05t (97.2%), -T*dS = -2.924e-07t
  Modulation ratio (dDelta/Delta_avg) / (drho/n) = 0.0831 / 0.0158 = 5.27 (Scholle2026 Fig.6: ~5)

[CHECK 6] Coupling-Uncertainty Robustness Box around (Um, Up) = (2.3295, 0.9693)t
  --- T = 0.010t ---
    Um=2.3295, Up=0.9693 [center (cross-digitized)                           ]: dF=-1.057e-05 [STRIPE] (m_st=0.0666, m_sp=0.0649)
    Um=2.3255, Up=0.9733 [tight worst-case spiral corner (Um-0.004, Up+0.004)]: dF=-1.730e-06 [STRIPE] (m_st=0.0611, m_sp=0.0591)
    Um=2.3335, Up=0.9653 [tight worst-case stripe corner (Um+0.004, Up-0.004)]: dF=-1.909e-05 [STRIPE] (m_st=0.0706, m_sp=0.0703)
    Um=2.3302, Up=0.9685 [Vilardi2025 Fig.2 gap-matched (Um, Up)             ]: dF=-1.222e-05 [STRIPE] (m_st=0.0674, m_sp=0.0659)
    Um=2.3150, Up=0.9693 [distant boundary test (Um-0.0145 -> spiral wins)   ]: dF=+4.986e-06 [SPIRAL] (m_st=0.0528, m_sp=0.0527)
    Um=2.3295, Up=0.9850 [distant boundary test (Up+0.0157 -> spiral wins)   ]: dF=+4.590e-06 [SPIRAL] (m_st=0.0537, m_sp=0.0532)
  --- T = 0.020t ---
    Um=2.3295, Up=0.9693 [center (cross-digitized)                           ]: dF=-1.028e-05 [STRIPE] (m_st=0.0641, m_sp=0.0646)
    Um=2.3255, Up=0.9733 [tight worst-case spiral corner (Um-0.004, Up+0.004)]: dF=-3.870e-06 [STRIPE] (m_st=0.0580, m_sp=0.0582)
    Um=2.3335, Up=0.9653 [tight worst-case stripe corner (Um+0.004, Up-0.004)]: dF=-1.688e-05 [STRIPE] (m_st=0.0687, m_sp=0.0701)
    Um=2.3302, Up=0.9685 [Vilardi2025 Fig.2 gap-matched (Um, Up)             ]: dF=-1.151e-05 [STRIPE] (m_st=0.0650, m_sp=0.0657)
    Um=2.3150, Up=0.9693 [distant boundary test (Um-0.0145 -> spiral wins)   ]: dF=+9.186e-07 [SPIRAL] (m_st=0.0496, m_sp=0.0505)
    Um=2.3295, Up=0.9850 [distant boundary test (Up+0.0157 -> spiral wins)   ]: dF=+6.475e-07 [SPIRAL] (m_st=0.0505, m_sp=0.0510)

==============================================================================
ALL CHECKS PASSED SUCCESSFULLY in 169.58s (exit 0)
==============================================================================
```

## Sources

All sources listed below were directly downloaded and inspected:

1. **R. Scholle, P. M. Bonetti, W. Metzner, and D. Vilardi**, *Coexisting magnetic, charge, and superconducting orders in the two-dimensional Hubbard model*, Phys. Rev. B **114**, 185107 (2026). DOI: <https://doi.org/10.1103/8ck6-482h>, arXiv: <https://arxiv.org/abs/2602.20073> (LaTeX e-print source `main.tex`, `fig1.png`, `fig12.pdf`, and PDF opened in full).
2. **R. Scholle, W. Metzner, D. Vilardi, and P. M. Bonetti**, *Spiral to stripe transition in the two-dimensional Hubbard model*, Phys. Rev. B **109**, 235149 (2024). DOI: <https://doi.org/10.1103/PhysRevB.109.235149>, arXiv: <https://arxiv.org/abs/2403.09862> (LaTeX e-print source opened).
3. **D. Vilardi and P. M. Bonetti**, *SC\* Superconductivity and Spin Stiffnesses in the SU(2) Gauge Theory of the Two-Dimensional Hubbard Model*, arXiv: <https://arxiv.org/abs/2511.03436> (2025) (LaTeX e-print source, `Fig1.png`, and `Fig2.png` opened).
4. **P. M. Bonetti and W. Metzner**, *SU(2) gauge theory of the pseudogap phase in the two-dimensional Hubbard model*, Phys. Rev. B **106**, 205152 (2022). DOI: <https://doi.org/10.1103/PhysRevB.106.205152>, arXiv: <https://arxiv.org/abs/2207.00829> (LaTeX e-print source and `Fig2.png` opened).
5. **P. M. Bonetti, D. Vilardi, and W. Metzner**, *SU(2) gauge theory of fluctuating stripe order in the two-dimensional Hubbard model*, arXiv: <https://arxiv.org/abs/2603.13071> (2026) (LaTeX e-print source opened).
6. **R. Scholle**, `Zoo_Of_States` real-space Hartree–Fock reference implementation: <https://github.com/RoScholle/Zoo_Of_States/blob/main/RealSpace_HartreeFock_HubbardModel.py> (opened).
7. **OpenRSI Physics Commons PC-001713 problem page and prior-submissions check**: <https://openrsi.foundation/openrsi-physics/#commons/p/PC-1713> and GitHub Issues search on `OpenRSI-Foundation/physics-commons` (<https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22%5BPC-1713%5D%22+in:title>), returning **0 prior submissions**.

## Comparison with known results

- **Best published results**:
  - **Scholle *et al.* (PRB 2026, `arXiv:2602.20073`)** evaluated the thermodynamic-limit spiral+SC state and its RPA static charge susceptibility $\chi^{00}(\mathbf{q})$ at $n = 0.86$ (Appendix B, Fig. 12: $\min_{\mathbf{q}}[\chi^{00}(\mathbf{q})]^{-1} > 0$ for $T \ge 0.05t$, $< 0$ on $0.03t \le T \le 0.045t$, and positive again for $T < 0.03t$), and performed unrestricted real-space RMFT on finite $28 \times 28$ (Fig. 2: stripes down to $T = 0.01t$ with $\eta = 3/28$) and $40 \times 40$ (Fig. 7: stripes at $T = 0.04t\text{–}0.06t$, spiral reemerging at $T = 0.02t, 0.03t$, "strange order" at $T = 0.01t$) lattices. Because finite-size shifts at $L = 28, 40$ are $\sim 10^{-5}\,t$—comparable to the spiral–stripe splitting—they explicitly left the thermodynamic-limit free-energy comparison for $T < 0.03t$ open.
  - **Scholle *et al.* (PRB 2024, `arXiv:2403.09862`)** and **Bonetti, Vilardi & Metzner (2026, `arXiv:2603.13071`)** treated thermodynamic-limit stripes in momentum space only *without* superconductivity ($U^p = 0$), whereas **Vilardi & Bonetti (2025, `arXiv:2511.03436`)** treated coexisting magnetism and superconductivity in the thermodynamic limit only for planar spirals.
- **Earlier Physics Commons submissions**: **0** prior submissions for `PC-1713` / `PC-001713` in `OpenRSI-Foundation/physics-commons`.
- **What is new here**:
  1. An exact SU(2)-gauge-transformed minimal-cell $4P_0 \times 4P_0$ Bloch BdG reduction for coexisting arbitrary coplanar unidirectional magnetic order and spatially modulated singlet superconductivity (verified to $\sim 2 \times 10^{-14}$ against Eq. (9)), enabling thermodynamic-limit stripe+modulated-SC free energies converged to $\sim 10^{-8}\,t$ per site ($L_{\text{eff}} = 120\text{–}240$).
  2. The thermodynamic-limit free-energy comparison $\Delta F(T) = (F_{\text{stripe}} - F_{\text{spiral}})/\mathcal{N}$ at $n = 0.86$ from $T = 0.001t$ to $T = 0.080t$, establishing that collinear stripes with modulated $d$-wave superconductivity remain strictly lower in free energy by $\sim 1.0\text{–}1.1 \times 10^{-5}\,t$ throughout $0.001t \le T \le 0.030t$ (no low-temperature spiral reentrance; the spiral is locally metastable below $T \approx 0.030t$ and becomes thermodynamically preferred only above $T_{\text{st}\to\text{sp}} \approx 0.074t$).
  3. Direct quantitative explanation and finite-size PBC reproduction of the $28 \times 28$ vs. $40 \times 40$ reversal via discrete wave-vector quantization ($\eta = 4/40 = 0.1000$ missing the low-$T$ stripe optimum $\eta_{\text{st}} \approx 0.104\text{–}0.1053$).
  4. Verification of collinear stripe stability against unrestricted non-collinear coplanar perturbations, internal-energy vs. entropy decomposition ($\Delta E$ provides $97.2\%$ of $\Delta F$ at $T = 0.010t$), and coupling-uncertainty robustness across the full $\pm 0.004t$ digitization box together with the distant $(U^m, U^p)$ phase boundary where spiral order would overtake stripes.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-103 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
