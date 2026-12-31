# Summary of Revisions for PC-001695 (Issue #12731)

This document records every change made in `/workspace/submission/PC-001695/SOLUTION.md` and `/workspace/submission/PC-001695/verify.py` in response to the three numbered reviewer requests on GitHub issue #12731, together with additional mathematical refinements identified during the full audit.

---

## Reviewer Request 1: Narrow the title, `## Result`, and `## Which open part` claims regarding WGC/extremality selection

**Reviewer request:**
> 1. Please narrow the title, Result and open-part claim that positivity selects WGC/extremality bounds, because your electric results show destabilisation by strictly subextremal, self-attractive particles (z_crit<z<1) at eta=alpha/2 and by any z>0 at eta>alpha/2, and no semiclassical violation for alpha>=alpha_th; state the WGC-not-RFC conclusion only for the cases where you show it (such as eta<alpha/2 with alpha<alpha_th, and the diagonal dyonic test with 0<alpha<1).

**Changes made:**
- **Title narrowed:**
  - *Old (`SOLUTION.md` / issue #12731):* `Constrained Euclidean Wormholes, Gravitational Path Integral Positivity, and the Weak Gravity vs. Repulsive Force Conjectures in Einstein–Maxwell–Dilaton and Multi-Scalar Gravity` (issue title: `Constrained-wormhole positivity in Einstein-Maxwell-dilaton gravity selects extremality (WGC) bounds, not the repulsive force conjecture`).
  - *New (`SOLUTION.md`):* `Constrained Euclidean Wormholes and Necessary Worldline-Destabilization Bounds in Einstein–Maxwell–Dilaton and Multi-Scalar Gravity: Phase Structure, Vanishing-Area Weakening, and Regime-Dependent WGC vs. RFC Separation`.
- **`## Result` Item 1 restructured into explicit positive and negative regimes:**
  - *Old:* Stated broadly *"Constrained-wormhole GPI positivity selects extremality (WGC-type) bounds rather than self-repulsiveness (RFC); it neither implies the RFC nor is restored by the RFC alone."*
  - *New:* Explicitly separates:
    1. **Regimes where the necessary worldline-destabilization condition selects WGC / directional-CHC bounds rather than the RFC:** (a) purely electric $D \ge 4$ EMD in Phases I–II ($0 < \alpha < \alpha_{\rm th}(D)$) **restricted to $\eta < \alpha/2$** ($z \ge 1$); (b) the 4D diagonal dyonic test with $0 < \alpha < 1$ at $\Phi_e = \Phi_m = (1+\delta)/\kappa_4$ ($0 < \delta < \sqrt{\gamma}-1$), selecting the directional CHC along the diagonal $\frac{|q_e|+|q_m|}{m(\phi_\infty)} \ge \kappa_4$; and (c) multi-scalar EFTs with a neutral spectator modulus $\chi$ ($\partial_\chi \mathfrak{f}_{ab} = 0$, $V(\chi) = 0$).
    2. **Regimes where purely electric EMD constrained wormholes do *not* yield WGC / extremality bounds:** (a) Phase III ($\alpha \ge \alpha_{\rm th}(D)$, including 4D KK $\alpha = \sqrt{3}$), where no cutoff-independent semiclassical IR positivity violation occurs at all (imposing neither WGC nor RFC); (b) Phases I–II ($0 < \alpha < \alpha_{\rm th}(D)$) at $\eta = \alpha/2$, where strictly subextremal, strictly self-attractive particles destabilize the dominant wormhole down to $z_{\rm crit}(D,\alpha) < 1$ and all positivity-violating wormholes down to $z_{\rm crit}^{\max}(D,\alpha) < 1$ (e.g., at $D=4, \alpha=1$: $z_{\rm crit} = 0.368785$, $z_{\rm crit}^{\max} = 0.765644$); and (c) Phases I–II at $\eta > \alpha/2$, where bulk scalarization gives $I_p < 0$ at finite radius for every $z > 0$ (even at $\Phi \le \Phi_{\rm ext}^{\rm EMD}$).
- **`## Which open part`, `## Derivation` Sec. 5, and `## Comparison with known results` narrowed consistently:**
  - Removed all blanket claims that constrained-wormhole positivity selects WGC/extremality bounds across all of EMD; stated the WGC-not-RFC selection strictly for the proven regimes ($\eta < \alpha/2$ with $0 < \alpha < \alpha_{\rm th}(D)$, the 4D diagonal dyonic test with $0 < \alpha < 1$, and spectator-modulus EFTs).
- **`verify.py` (`TEST 3D`, `TEST 4C`):**
  - Added explicit Phase III verification (`TEST 3D`: $p_{\rm th} \le 0$ and $\nu_1(D,\alpha) \ge \frac{(D-1)(D-2)}{2}$ at $\alpha \ge \alpha_{\rm th}(D)$ for $D=4,5$).
  - Added explicit verification (`TEST 4C`) at $D=4, \alpha=1, \eta=0.5=\alpha/2$ that a strictly subextremal, strictly self-attractive particle ($z=0.85 < 1 = z_{\rm RFC}$) destabilizes *every* positivity-violating wormhole across $\hat q \in [0.05, 0.99]\,\delta/c_I$ ($\max_{\hat q} \min_u I_p/(\beta m_0) = -2.29503\times 10^{-5} < 0$), and at $\eta=1.5 > \alpha/2, z=0.50$ destabilizes even at $\delta = 0$ ($\min I_p/(\beta m_0) = -0.062497$).

---

## Reviewer Request 2: Necessary condition only (not sufficiency/equivalence to GPI positivity) & two-species superextremality correction

**Reviewer request:**
> 2. Please remove or prove the statements that a spectrum obeys GPI positivity, or that positivity is equivalent to the WGC bound (including the two-species spectator-modulus example), since evading the worldline argument gives only a necessary condition and Sec. 6 of arXiv:2611.33415 says restoration of positivity has not been shown; also correct the Result sentence saying both species are superextremal everywhere, as your Verification section shows only that at least one is.

**Changes made:**
- **Removed all sufficiency / equivalence claims for GPI positivity:**
  - Explicitly cited `arXiv:2611.33415` Sec. 6 verbatim (*"We have not shown that positivity is restored once this backreaction is accounted for"*) in `## Result`, `## Which open part`, `## Derivation` Sec. 5, and `## Comparison with known results`.
  - Replaced *"(hence WGC and constrained-wormhole GPI positivity)"* (`## Result` Item 1), *"GPI positivity at every $\chi \in \mathbb{R}$ is equivalent to the $\chi$-independent WGC bound"* (`## Derivation` Sec. 5.3), *"fail to restore positivity"* (`## Result` Item 1), *"while obeying WGC and GPI positivity everywhere"* (`## Comparison with known results`), and `WGC+GPI EVERYWHERE` (`verify.py`) with precise **necessary-condition** language: worldline destabilization is a *necessary condition to evade the semiclassical constrained-wormhole GPI positivity obstruction*, and restoration of positivity once worldline backreaction is accounted for remains unproved.
- **Corrected the two-species spectator-modulus superextremality statement (`## Result`, `## Derivation` Sec. 5.3, `## Verification`, `verify.py` `TEST 5D`):**
  - *Old (`## Result` line 10):* Implied both species $m_1(\chi) = M_1\sin(c\chi)$, $m_2(\chi) = M_1\cos(c\chi)$ satisfy strict superextremality everywhere.
  - *New:* Explicitly states that **at least one** species is strictly superextremal at every $\chi \in \mathbb{R}$ ($\min(|m_1(\chi)|, |m_2(\chi)|) \le M_1/\sqrt{2} < M_0$), while **neither** species alone is superextremal everywhere ($\max_\chi |m_1| = \max_\chi |m_2| = M_1 > M_0$). Gives the exact superextremal domains in terms of $\theta_* = \arcsin(M_0/M_1) \in (\frac{\pi}{4}, \frac{\pi}{2})$: species 1 on $c\chi \pmod\pi \in (-\theta_*, \theta_*)$ (fraction $2\theta_*/\pi = 0.627141$ at $M_1/M_0 = 1.2$), species 2 on $(\frac{\pi}{2}-\theta_*, \frac{\pi}{2}+\theta_*)$, overlapping on intervals of width $2\theta_* - \frac{\pi}{2}$ around $c\chi = \frac{\pi}{4} + \frac{n\pi}{2}$ (fraction $4\theta_*/\pi - 1 = 0.254282$ where both are superextremal), while **both** species are strictly self-attractive everywhere ($\mathcal{F}_{ii}(\chi) \le k_N(M_0^2 - M_1^2) < 0$).
  - Added explicit assertions in `verify.py` `TEST 5D` confirming $\max |m_1| = \max |m_2| = 1.2 > M_0 = 1$, exact per-species superextremal fraction (`0.627100` vs analytic `0.627141`), and overlap fraction (`0.254200` vs analytic `0.254282`), alongside $\max_\chi \min(|m_1|, |m_2|) = 0.848528 < 1$ and $\max_{i,\chi}\mathcal{F}_{ii} = -0.440000 < 0$.

---

## Reviewer Request 3: Diagonal dyonic example — extremality vs. directional convex hull condition (CHC)

**Reviewer request:**
> 3. In the diagonal dyonic example, please correct the description of all particles with 1/sqrt(2) <= |q|/(kappa_4 m) < 1 as subextremal, because by your own extremality formula a purely electric or magnetic particle with |q|/(kappa_4 m) >= sqrt((1+alpha^2)/2) is superextremal; restrict the range or say that what fails is the convex hull condition along the diagonal, and name (|q_e|+|q_m|)/m >= kappa_4 as that directional condition rather than the exact WGC bound.

**Changes made:**
- **Renamed $\frac{|q_e|+|q_m|}{m(\phi_\infty)} \ge \kappa_4$ consistently across all sections:**
  - *Old:* Called **"exact WGC bound"** in `## Result` Item 1 and **"exact WGC"** in `## Derivation` Sec. 5.1.
  - *New:* Consistently named the **directional convex hull condition (CHC) along the diagonal $Q_e = Q_m$** (equivalently, the supporting-hyperplane condition $|Z_e| + |Z_m| \ge 1$ ensuring $\operatorname{conv}\{\pm\vec z_i\}$ contains the diagonal extremal black hole $(\frac{1}{2}, \frac{1}{2}) \in \partial\mathcal{B}_{\rm BH}(\alpha)$, which coincides with exact dyonic extremality only on the diagonal $q_e = q_m$, not along arbitrary charge directions).
- **Corrected the classification of purely electric/magnetic $\eta = 0$ particles on $\frac{1}{\sqrt{2}} \le \frac{|q_{e,m}|}{\kappa_4 m} < 1$:**
  - *Old:* Described all such particles as *"strictly self-repulsive subextremal spectra ($\eta = 0$, $\frac{1}{\sqrt{2}} \le \frac{|q_{e,m}|}{\kappa_4 m} < 1$)"*.
  - *New:* Split explicitly using the exact purely electric/magnetic extremality threshold $|Z_{\rm axis}(\alpha)| = \frac{1}{\sqrt{\gamma}} = \sqrt{\frac{1+\alpha^2}{2}} \in (\frac{1}{\sqrt{2}}, 1)$ (for $0 < \alpha < 1$):
    - $\frac{1}{\sqrt{2}} \le \frac{|q_{e,m}|}{\kappa_4 m} < \sqrt{\frac{1+\alpha^2}{2}}$: individually self-repulsive and **strictly subextremal** (relative to purely electric/magnetic extremal BHs), failing both individual superextremality and the diagonal directional CHC;
    - $\sqrt{\frac{1+\alpha^2}{2}} \le \frac{|q_{e,m}|}{\kappa_4 m} < 1$: individually self-repulsive and **individually superextremal** (relative to purely electric/magnetic extremal BHs), yet still **failing the directional CHC along the diagonal $Q_e = Q_m$**;
    - Throughout both sub-ranges ($\frac{1}{\sqrt{2}} \le \frac{|q_{e,m}|}{\kappa_4 m} < 1$), these particles fail to destabilize the diagonal dyonic wormholes for sufficiently small $\delta > 0$.
- **Added an analytic 3-line proof and numerical verification of the exact 4D dyonic black-hole-region sandwich (`## Derivation` Sec. 4, `verify.py` `TEST 5B`–`5C`):**
  - Proved from the Cremonini–Cvetič–Pope–Saha (`arXiv:2304.04791`) ODE $f(x)^2 + f'(x)^2 = \cosh(2\alpha x)$ that for every $0 < \alpha < 1$, $\mathcal{B}_{\rm RN} = \{Z_e^2 + Z_m^2 \le \frac{1}{2}\} \subsetneq \mathcal{B}_{\rm BH}(\alpha) \subsetneq \{|Z_e| + |Z_m| \le 1\}$, tangent only at $(\pm\frac{1}{2},\pm\frac{1}{2})$, with axis intercepts $\sqrt{(1+\alpha^2)/2}$.
  - Verified numerically in `TEST 5B` down to $Q_m/Q_e = 1.13\times 10^{-7}$ (cross-checked against the 4D bulk radial ODE to `diff = 6.55e-14`), and added explicit 4D diagonal dyonic worldline tests in `TEST 5C` at $\alpha = 0.5$ ($Z_{\rm axis} = 0.790569$, $\delta = 10^{-4}$): $Z_e = 0.75$ (subextremal, self-repulsive: $\min I_p/(\beta m) = +6.50071\times 10^{-3} > 0$), $Z_e = 0.90$ (individually superextremal, self-repulsive, failing diagonal CHC: $\min I_p/(\beta m) = +4.22314\times 10^{-3} > 0$), diagonal dyon $Z_e = Z_m = 0.50, \eta = 1$ (self-attractive, saturating diagonal CHC: $\min I_p/(\beta m) = -1.00000\times 10^{-4} < 0$), and $Z_e = 1.05, \eta = 2$ (self-attractive, exceeding diagonal CHC: $\min I_p/(\beta m) = -5.01050\times 10^{-2} < 0$).

---

## Additional Mathematical Corrections Identified During Audit

1. **4D dyonic extremal horizon radius normalization factor ($\sqrt{4\pi} \to 4\pi$):**
   - *Old (`SOLUTION.md` lines 30, 134, 141):* Wrote $R_0 = \frac{\kappa_4 Q}{\sqrt{4\pi}}$ and $R_{\rm ext} = \frac{\kappa_4}{\sqrt{4\pi}}\sqrt{|Q_e Q_m|}$.
   - *New:* Corrected to $R_0 = \frac{\kappa_4 Q}{4\pi} = \sqrt{\frac{G_4}{4\pi}}\sqrt{2}\,Q$ and $R_{\rm ext} = \frac{\kappa_4}{4\pi}\sqrt{|Q_e Q_m|}$ (consistent with $R(u) = e^{-\tilde\psi}/(\Omega_2 S_k(u))$, $\Omega_2 = 4\pi$, and `arXiv:2611.33415` Sec. 5.4), and updated `TEST 1` and `TEST 5A` in `verify.py` to include the explicit $\Omega_2 = 4\pi$ factor (`R_ext = 0.159155`, `dI_2/dzeta = 2.95816203 = -lam` to `rel err = 3.85e-10`).
2. **Phase III cutoff-ratio refinement (`## Derivation` Sec. 3):**
   - Derived explicitly the UV-cutoff ratio $R_{Q,\max,2}/R_{Q,\max,1} = C_R^{-1}\bigl(\frac{4\pi C_b}{D-3}\frac{K_R}{K_b^{\rm eff}}\bigr)^{\frac{(D-2)\alpha^2}{2(D-3)^2}}$ for $\alpha \ge \alpha_{\rm th}(D)$, showing precisely why both $\kappa_1^{\rm IR}$ and $\kappa_2^{\rm IR}$ share the identical Planck-curvature-cutoff exponent $\nu_1(D,\alpha)$ and yield no cutoff-independent semiclassical IR positivity violation (and $(\kappa_1^{\rm IR})^2 \gg \kappa_2^{\rm IR}$ whenever $K_b^{\rm eff}$ dominates $K_R$).
3. **Minor notation & cross-reference cleanups:**
   - Replaced `(3+1)` with `((D-1)+1)` ADM canonical decomposition in `## Derivation` Sec. 2 (for general $D \ge 4$), replaced undefined 2D-reduction symbols in Sec. 2 with the explicit $D$-dimensional fixed-flux dilaton potential $+\frac{1}{2}Q^2 e^{\alpha\phi}/(\Omega_{D-2}^2 R^{2D-4})$, replaced `Eq. (5.45)` with invariant section reference `Secs. 5.3–5.4` of `arXiv:2611.33415`, and noted the single sign-changing Dirac fermion bound $\frac{\pi}{\sqrt{k_N}}$ alongside the positive-mass bound $\frac{\pi}{2\sqrt{k_N}}$ in Sec. 5.3.
