# PC-000043: Covariant Equilibrium for Systems with a Fluctuating Gravitational Field (Revision Round 2)

**Claim:** `partial result` (Issue `#11461`)

This directory contains the Round 2 revised submission for **PC-000043** (*Covariant equilibrium for systems with a fluctuating gravitational field*).

## Files

- [`submission/SOLUTION.md`](submission/SOLUTION.md) — Complete write-up, theorem statements, full analytical derivations, verification summary, primary-source bibliography, and literature comparison.
- [`submission/verify.py`](submission/verify.py) — Standalone numerical and operator-algebraic verification suite covering all four theorems, both Round 2 reviewer counterexamples, and all revised bounds (Python 3 standard library, `numpy`, and `scipy` only; no network access; runs in `< 10 s`).
- [`submission/CHANGES.md`](submission/CHANGES.md) — Detailed point-by-point Round 2 revision log, summary table of withdrawn vs. revised results, primary-source citation audit, and ready-to-paste replacement blocks for GitHub Issue `#11461`.

## Summary of Main Results (Revision Round 2)

1. **Theorem 1 (Off-Shell Momentum-Map and Narrowed Static Compact-Manifold Obstructions):**
   - Proves $\Omega = \emptyset$ identically for the off-shell covariant momentum-map partition function of Chirco–Laudato–Mele (`arXiv:1911.06224`, Secs. 4.2–4.4).
   - Establishes the $(-,+,+,+,+,+)$ signature of the 4D ADM DeWitt supermetric, the exact static compact Komar/Lichnerowicz identity $\int_\Sigma N[4\pi G_N(\rho + q^{ij}T_{ij}) - \Lambda]\,dV_q = 0$, the flat-$T^3$ second-order Taub-charge obstruction, and the Eddington breathing instability of the barotropic SEC Einstein Static Universe ($\mathbb{R}\times S^3$, $\Lambda > 0$)—explicitly narrowed to these static benchmarks (excluding inhomogeneous $\Lambda > 0$, SEC-violating, or non-barotropic models).
2. **Theorem 2 (Gravitational Type $\mathrm{II}_1$/$\mathrm{II}_\infty$ Equilibrium Classification & Selection Principle):**
   - Proves a four-way equivalence on the observer-dressed $\mathrm{dS}_4$ Type $\mathrm{II}_1$ crossed-product factor $\widehat{\mathcal{A}}_1$: $\beta_{\mathrm{eff}}$-KMS with respect to $\tilde{\alpha}_t$ $\iff$ geometric Connes–Rovelli modular flow $\sigma_s^\rho = \tilde{\alpha}_{-\beta_{\mathrm{eff}} s}$ $\iff$ constrained maximum Type $\mathrm{II}_1$ von Neumann entropy at fixed $\bar{q} = (\beta_0 - \beta_{\mathrm{eff}})^{-1}$ $\iff$ canonical Gibbs operator $\rho_{\beta_{\mathrm{eff}}} = \frac{\beta_0-\beta_{\mathrm{eff}}}{\beta_0}e^{\beta_{\mathrm{eff}}\hat{q}}\Pi$ ($\beta_{\mathrm{eff}} < \beta_0$).
   - Proves three-way temperature agreement (Clausius = Modular = Unruh–DeWitt), thermal-time freezing at $\beta_{\mathrm{eff}} = 0$ and reversal for $\beta_{\mathrm{eff}} < 0$, non-existence of faithful normal KMS states on Type $\mathrm{II}_\infty$ $\widehat{\mathcal{A}}_\infty$, and the shifted Laplace-transform criterion generalizing `arXiv:2403.11973` Thm. 5.5 & Cor. 5.7.
3. **Theorem 3 (Exact Modular Flow, Boundary Identity, and Fisher–Cramér–Rao Semiclassical Criteria):**
   - Derives the exact shifted modular generator $\Delta K_P(\hat{q}; H_\xi)$, closed-form Gaussian and Type $\mathrm{II}_1$ Gamma/Tricomi $U$ modular correlation kernels, the boundary-cancellation identity $\int_0^\infty P\Phi_P''\,dq = I_F[P] + P'(0^+)$ separating exact-geometric exponential clocks from smooth boundary-vanishing states $\mathcal{C}_0$, and the double bound $\sigma_E^{-2} \le I_F[P] \le 4(\Delta t_{\mathrm{clock}})^2$.
4. **Theorem 4 (Horizonless-Observer 4D SdS Backreaction, Cross-Sector Time-Normalization Law, and Normalization-Invariant Trade-Offs):**
   - Scoped explicitly to a regular horizonless compact observer/clock of radius $R_{\mathrm{obs}} > r_{\mathrm{BH}}(M_{\max})$ (excluding two-horizon non-equilibrium vacuum SdS black holes, `arXiv:gr-qc/0404091`).
   - Withdraws all Round 1 "total deviation" claims relative to $T_0$ ($C^{\mathrm{tot}}$, $\mathcal{T}_{\bar{g}} > T_0$, $0.845/S_{\mathrm{dS}}$) and all Kottler-normalization-dependent single-point positivity, $r_* = \ell/\sqrt{3}$ minimum, and $1.57/S_{\mathrm{dS}}$, $0.88/S_{\mathrm{dS}}$ bounds, proving the exact factored cross-sector normalization law for arbitrary $t = \gamma(M)\tilde{t}$ and explicitly verifying both Round 2 counterexamples ($\mathrm{Gamma}(\alpha=3)$ / compact $\mathrm{Beta}(3,\beta)$ in $\mathcal{C}_0$, and observer-surface proper time at $R_{\mathrm{obs}} = 0.3\ell$).
   - Establishes strictly $\gamma(M)$-invariant results: two-point operational Tolman redshift anomalies $\Delta_{Z_0}$, $\Delta_{\langle Z\rangle}$, $\Delta_{\sqrt{\langle Z^2\rangle}}$ (vanishing identically to all orders on conjugate pairs $g(r_1/\ell) = g(r_2/\ell)$); the **exact non-perturbative all-mass local-temperature variance bound** $\mathrm{Var}_M(\ln T_{\mathrm{loc}}(r;M)) \ge (\frac{1}{u(1-u^2)} - 2)^2(G_N\sigma_M/\ell)^2 \ge (\frac{43}{4}-6\sqrt{3})(G_N\sigma_M/\ell)^2 \approx 0.357695(G_N\sigma_M/\ell)^2$; strictly $\gamma$-invariant UDW finite-frequency non-Planckian thermometry; and the **normalization-invariant perturbative crossed-product class-$\mathcal{C}_0$ trade-off** $\varepsilon_{\mathrm{mod}} + \mathrm{Var}_M(\ln T_{\mathrm{loc}}) \ge \frac{3\sqrt{3}-4}{2\sqrt{2}}S_{\mathrm{dS}}^{-1} \approx 0.422904\,S_{\mathrm{dS}}^{-1}$ (contrasted with Theorem 2 exponential clocks, for which no $O(S_{\mathrm{dS}}^{-1})$ floor applies relative to $T_{\mathrm{eff}}$).

## Reproducing the Verification

```bash
cd /tmp && python3 -W error -I /path/to/submission/verify.py
```

Exits with status `0` and zero warnings in `< 10 s` (standard library, `numpy`, and `scipy` only).
