# PC-001045: Probing Topological Axial-Charge Fluctuations with Hyperon Pairs in Heavy-Ion Collisions

Revised solution package (Revision Round 2 for Physics Commons Issue `#11635`).

## Summary of Main Results

1. **9-Component Helicity-Basis Tomography & Cramér–Rao Optimality (Theorem 1):**
   - Under the strictly isotropic background model $\mathcal{B}_{\mathrm{iso}} = \{B(x)\,\delta_{ij}\}$, profiling $B(x)$ over all nine components gives per-pair Fisher information $I_{\mathrm{iso}}(A\mid\Theta_{12}) = \frac{\alpha_A^2\alpha_B^2}{9}(1 - \frac{1}{3}\cos^2\Theta_{12})$, saturated by the singularity-free estimator $\widehat{A}_{\mathrm{iso}}^{AB} = \hat{\mathcal{Q}}_{\mathrm{iso}}^{AB}/(1-\frac{1}{3}\cos^2\Theta_{12})$ (**$1.77\times$** higher Fisher information over $|\eta|<1$ than $\Delta_{\mathrm{hel}}$ and **$7.65\times$** higher than scalar $P_{AB}$).
   - Under the wider 3-parameter $\mathcal{B}_{\mathrm{SO(2)}}$ class spanning isotropic FSI, relativistic Wigner-rotated $0^-$ ($^1S_0$) $s\bar{s}$ pairs, and arbitrary $C_{nn}$ correlations, $\Delta_{\mathrm{hel}} = C_{hh,\mathrm{conn}} - C_{tt,\mathrm{conn}}$ is Cramér–Rao optimal ($I_{\mathrm{SO(2)}} = \alpha_A^2\alpha_B^2/18$). Thus $\widehat{A}_{\mathrm{iso}}^{\mathrm{SS}}$ is strictly optimal and single-$s\bar{s}$-free in same-sign pairs, while $\Delta_{\mathrm{hel}}^{\Lambda\bar{\Lambda}}/\Delta_{\mathrm{hel}}^{(+)}$ eliminates relativistic $0^-$ Wigner leakage identically.
   - Local fluid-rest-frame radial flow suppresses massive hadronic-equilibrium pair correlations by $3.11\times$ at $\langle p_T\rangle = 1.35\,\mathrm{GeV}/c$ with a steep $(h(3.5)/h(0.5))^2 = 19.79$ rise vs. $1.11$–$1.19$ for light/current quarks.

2. **Hadronization & Multi-Step Relativistic Feed-Down Spin Transfer (Theorem 2):**
   - Strong feed-down $\Sigma^*(1385)\to\Lambda\pi$ ($C_h = +0.9791$) rescues inclusive primary-vertex $\Lambda$ helicity transfer in SU(6) at $\kappa_s = 0$ to $\mathcal{T}_{\mathrm{eff}}^{\mathrm{SU(6)}}(0) = +0.3476$ ($\mathcal{T}_{\mathrm{eff}}^2 = 0.1208$), rising to $0.8903$ ($0.7926$) at $\kappa_s = 1$.
   - Using 2025–2026 CLS Lattice QCD + PDG 2024 octet axial charges ($\Delta\Sigma = 0.355$), pair transfer is suppressed by $10\times$ at $\kappa_s = 1$ ($\mathcal{T}_{\mathrm{eff}}^2 = 0.0999$, matching hadronic local equilibrium $0.0975$) and cancels nearly completely as $\kappa_s\to 0$.
   - Unpolarized weak $\Xi\to\Lambda\pi$ feed-down induces a connected $\Lambda\bar{\Lambda}$ bias of $-1.35\times 10^{-5}$ at $f_\Xi = 10\%$ ($-2.70\times 10^{-6}$ at $f_\Xi = 2\%$), absent in $\mathrm{SS}$.

3. **2D $(\Delta y,\Delta\phi)$ Cooper–Frye Kernel, Discrete Cells vs. Gaussian Audit, & Chronometer (Theorem 3):**
   - Discrete cubic cells of side $l_{\mathrm{cell}}$ (arXiv:2611.04970) map to Gaussian widths $\xi_{\mathrm{vol}} = l_{\mathrm{cell}}/\sqrt{2\pi} \approx 0.3989\,l_{\mathrm{cell}}$ and $\xi_{\mathrm{rms}} = l_{\mathrm{cell}}/\sqrt{6} \approx 0.4082\,l_{\mathrm{cell}}$.
   - While an instantaneous single-$p_T$ coalescence hypersurface overpredicts AMPT+CAT Fig. 4b ($\mathcal{R}_{SL}=3.52\text{--}3.62$ to $2.74\text{--}2.85$) by $24.5\%$–$47.7\%$ due to neglected rescattering, the kernel establishes a robust two-order-of-magnitude imprinting chronometer between partonic/pre-coalescence ($\mathcal{R}_{SL}\sim 2\text{--}5$) and late hadronic freeze-out ($\mathcal{R}_{SL}\sim 300\text{--}1029$).

4. **Cramér–Rao Identifiability, Exact 1D/2D Transverse-Vorticity Theorems, & Conditional Attribution Budget (Theorem 4):**
   - At STAR Au+Au 200 GeV ($\epsilon=0.05\text{--}0.10$) and ALICE Run 3 Pb+Pb ($4\times 10^9$ 20–60% events), $\widehat{A}_{\mathrm{iso}}^{(+)}$ reaches $5\sigma$ coherent sensitivity down to $C_{5\sigma} = (4.73\text{--}9.46)\times 10^{-4}$ (STAR) and $2.86\times 10^{-4}$ (ALICE) (equal-weight $\mathrm{SS}$: $(6.74\text{--}13.5)\times 10^{-4}$ STAR, $4.04\times 10^{-4}$ ALICE), with up to **$37.8\times$** Glasma-vs-3D separation gain over 1D $P(\Delta R)$, while sub-fm domain radii remain Cramér–Rao degenerate at low $p_T$.
   - Seven competing mechanisms—including event-by-event longitudinal vortex pairing (arXiv:1605.04024 Fig. 3b with $4\times$ spin-to-polarization conversion, strictly negative in $\Delta_{\mathrm{hel}}$ and $\widehat{A}_{\mathrm{iso}}$) and both $\eta$-odd (MUSIC arXiv:2407.02212, thermal vorticity) and arbitrary 2D circular vortex rings ($C_{hh}\equiv 0$, $\langle\widehat{A}_{\mathrm{iso}}^{\phi\phi}\rangle_{\mathrm{opt}} \le 0$ regardless of amplitude)—are eliminated unconditionally by algebraic, sign, and tensor criteria.
   - For the single symmetry-degenerate background—event-by-event radial vorticity / fluid kinetic-helicity fluctuations $C_{rr}^{\mathrm{ebe}}$—exact Parseval/Bochner ($r_0\le c_1$, unconditional even with arbitrary $C_{r\phi}$) and 1D/2D Gudermannian ($\langle\widehat{A}_{\mathrm{iso}}^\perp\rangle_{\mathrm{opt}} \le +0.70629\,r_0$ for any $\eta$-independent field with arbitrary $C_{r\phi}$, and $\le +0.71763\,\langle\bar{P}_r(\eta)^2\rangle_{|\eta|<1}$ for any arbitrary 2D field) theorems yield model-independent conditional $5\sigma$ exclusion thresholds requiring $P_{r,\mathrm{rms}} \ll 2.01\%$–$3.67\%$ (ALICE) and $2.59\%$–$4.72\%$ (STAR $\epsilon=0.10$). Because no published event-by-event 3+1D hydro+shear simulation currently reports $C_{rr}^{\mathrm{ebe}}$ at midrapidity Au+Au 200 GeV, the $5\sigma$ exclusion is stated explicitly as **conditional** on $\langle P_r^2\rangle \ll \langle P_r^2\rangle_{\mathrm{crit}}$, satisfied by $4.0\times$ to $>3\times 10^3\times$ across polarization-normalized vorticity-only extrapolations, forward-rapidity $|Y|\in[2,3]$ ceilings (arXiv:1605.04024 Fig. 3a), and explicit stress-test assumptions ($5.0\times 10^{-5}$ to $1.0\times 10^{-4}$).

## Files in This Package

- `SOLUTION.md` — Full theoretical derivation, 8-mechanism attribution budget, verification transcript, sources, and comparison with known results.
- `verify.py` — Standalone deterministic/MC verification script (Python 3 stdlib + `numpy` + `scipy`; zero network or disk I/O; runtime $\sim 8\,\mathrm{s}$).
- `CHANGES.md` — Detailed Revision Round 2 summary addressing Issue `#11635` Point 1, $4\times$ spin-vs-polarization convention audit, 1D/2D Gudermannian theorems, old-vs-new Table 4.2 and $5\sigma$ margins, and four complete synchronized replacement issue-text blocks.
- `README.md` — This overview.

## Reproducing All Numerical Results

```bash
env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -I -W error -B verify.py
```

Exits with status `0` (zero warnings) and reproduces every analytical identity, extracted hydrodynamic curve projection, conditional radial-vorticity threshold, Cramér–Rao bound, and Table 4.2 entry in `SOLUTION.md` and `CHANGES.md`.
