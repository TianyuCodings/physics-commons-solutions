## Result

We resolve the theoretical flux-balance, worldtube-regularization, hyperboloidal Schott-term, exact Kerr S-matrix phase-decomposition, and asymptotic slow-evolution-flux bottlenecks of the first post-adiabatic (1PA; second-order dissipative gravitational self-force) evolution problem for **generic (eccentric and inclined) bound orbits in Kerr spacetime**, and present the first numerical computations of Kerr 1PA slow-evolution fluxes (at both $\mathscr{I}^+$ and $\mathscr{H}^+$, including the non-Killing Carter constant $Q$ and superradiant horizon modes) and orbit-independent vacuum Kerr S-matrix Schott terms across arbitrary black-hole spins $a/M \in [0, 0.9]$, prograde and retrograde orbits, eccentricity, and inclination.

Specifically, we prove and computationally verify five main results:

1. **Correction of Two Published Mathematical Errors in the 1PA Pseudo-Hamiltonian Framework (`arXiv:2507.08081`):**
   - *Error 1 (Sector A2 orbit shift in Eqs. (155), (308), and (320) of Lewis, Kakehi, Pound, and Tanaka `2507.08081`):* Replacing $G^{(0)}_i + (\partial_{\mathring{\varphi}^k}\mathring{J}^{(1)}_i)\Omega^k_{(0)} = \langle G^{(0)}_i \rangle$ inside $(\mathring{\varphi}^j_{(1)}\partial_{\mathring{\varphi}^j} + \mathring{J}^{(1)}_j\partial_{\mathring{J}_j})(\cdots)$ conflates unprimed phase-space derivatives with total (unprimed + primed) coincidence derivatives, omitting the term
     $$\Delta K_i = +\bigl\langle\bigl[(\mathring{\varphi}^j_{(1)}\partial_{\mathring{\varphi}'^j} + \mathring{J}^{(1)}_j\partial_{\mathring{J}'_j}) G^{(0)}_i\bigr]\bigr\rangle.$$
     Omitting $\Delta K_i$ violates Sector A2 action and energy flux balance at $\mathcal{O}(1)$ (`max|res| = 5.1135e+01`, $|\Omega\cdot\mathrm{res}| = 7.4184\times 10^{1}$ in our multi-frequency spinning-horizon test), whereas the corrected $K_i^{\mathrm{corr}} = K_i^{\mathrm{2507}} + \Delta K_i$ restores Sector A2 balance for both Killing and non-Killing actions to `2.2737e-13`.
   - *Error 2 (2D stationary-phase coefficients in Eq. (171) of `2507.08081`):* The subleading $\mathcal{O}(\varepsilon)$ coefficients multiplying $(d\omega'_{k'}/d\tilde{t})\,\partial_\omega^2\hat{G}^{(0)}$ and $(d\mathring{J}'_i/d\tilde{t})\,\partial_{\mathring{J}'_i}\partial_\omega\hat{G}^{(0)}$ are $+\frac{i}{2}$ and $+i$, rather than the published $-i$ and $-2i$ (opposite sign and factor of $2$; verified against closed-form complex Gaussian quadrature to `1.61e-11` vs `5.95` discrepancy for the published values). Only the corrected $(+\frac{i}{2}, +i)$ coefficients match the multiscale slow-evolution wave operator $\delta\mathfrak{G}^{(1,1)}$ and yield the required local slow-evolution cancellation $-\vec{\partial}_{\mathcal V}\langle\mathring{J}^{(1)}_i\rangle$.

2. **Complete 1PA Action-Variable Flux-Balance Theorem for Generic Bound Kerr Orbits (All Three Actions $\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi$ and $(E, L_z, Q)$):**
   From the skeletonized densitized second-order multiscale Einstein equation $\delta\mathfrak{G}^{\alpha\beta}[h^{(2)}] = 8\pi\tilde{\mathfrak{T}}_{(2)}^{\alpha\beta} - \widehat{\delta^2\mathfrak{G}}^{\alpha\beta}[h^{(1)},h^{(1)}] - \delta\mathfrak{G}^{(1,1)\alpha\beta}[h^{(1)}]$ and the corrected 6D pseudo-Hamiltonian equations on a Kerr background $(M, a)$, we prove that on any hyperboloidal $v$-$t$-$u$ slice $\Sigma_s$ (with Bondi–Sachs asymptotic gauge at $\mathscr{I}^+$ and ingoing Newman–Unti gauge at $\mathscr{H}^+$):
   $$\left(\frac{d\mathring{J}_i}{dt}\right)^{(2)} + \vec{\partial}_{\mathcal V}\!\left(\delta J_i^{\mathrm{Schott}}[\Sigma_s]\right) = -\mathcal{F}^{(2),\infty}_i[\Sigma_s] - \mathcal{F}^{(2),\mathcal H}_i[\Sigma_s] - \mathcal{F}^{(2)\mathcal V,\infty}_i[\Sigma_s] - \mathcal{F}^{(2)\mathcal V,\mathcal H}_i[\Sigma_s] - \mathcal{F}^{(2),\mathcal H}_{i,\mathrm{cubic}}[\Sigma_s] - \mathcal{B}^{(3),\infty}_i[\Sigma_s],$$
   valid for **all three canonical actions** $i \in \{r, \theta, \phi\}$ and hence for $(E, L_z, Q)$ via the Kerr geodesic Jacobian $\partial(E, L_z, Q)/\partial(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$. In particular:
   - **Zero bulk remainder in the nonlinear cubic sector without any Killing vector:** Using the covariant cubic Lee–Wald identity $2(A_{\alpha\beta}\delta^2\mathfrak{G}^{\alpha\beta}[B,C] - B_{\alpha\beta}\delta^2\mathfrak{G}^{\alpha\beta}[A,C]) = -\nabla_\mu(\delta_C\omega^\mu_{\mathrm{LW}}[g; A, B])$ (verified in 4D GR to `rel = 4.617e-10`) together with torus-average integration by parts $\langle\partial_{\mathring{\varphi}^i}(\cdots)\rangle = 0$, the entire bulk integral difference between local 2GSF and asymptotic bilinear flux reduces strictly to boundary integrals on $\partial\mathcal{M} = \mathscr{I}^+ \cup \mathscr{H}^+ \cup \partial\Gamma_\epsilon$, even when $G_{\mathrm{ret}} \neq G_{\mathrm{adv}}$ and for non-Killing actions $(\mathring{J}_r, \mathring{J}_\theta)$ governing the Carter constant $Q$.
   - **Cancellation of all 4D General Relativity particle-worldtube singularities ($\partial\Gamma_\epsilon$):** Implementing the full 4D densitized Einstein tensor $\mathfrak{G}^{\alpha\beta} = \sqrt{-\mathsf{g}}\,G^{\alpha\beta}$, Lee–Wald current $\omega^\mu_{\mathrm{LW}}$, and Musaeus–Pound–Upton (`2609.10521` Eqs. (35), (52)–(53)) Lorenz-gauge singular fields $h^{\mathrm{SS}}, h^{\mathrm{SR}}$ and counterterm $T_Q^{\alpha\beta}$ in Fermi–Walker coordinates, we prove and verify that both the $\mathcal{O}(1/\epsilon)$ $h^{\mathrm{SS}}$ divergence (`+1.200667447278` vs `-1.200667447231`, sum `+4.676e-11`) and the $\mathcal{O}(\epsilon^0)$ finite asymmetry of $T_{Q,\mathrm{dens}}^{\alpha\beta\mu\nu}$ (`-0.037954629020` vs `+0.037954629020`, sum `+3.205e-13`) cancel identically against the cubic Lee–Wald worldtube current.
   - **Boundary structure at $\mathscr{I}^+$ and $\mathscr{H}^+$:** In Bondi–Sachs gauge (`2606.24816`), $\mathcal{B}^{(3),\infty}_i = \mathcal{O}(r^{-1}) \to 0$ with no IR divergence (while BMS supertranslations $\xi^u = \alpha(\theta^A)$ yield the memory-distortion shift $\frac{1}{2}\int_{\mathscr{I}^+}\alpha N_{AB}N^{AB}\,du\,d\Omega$). At the finite-radius horizon $\mathscr{H}^+$, $h^{\mathrm{adv}} + 2 h^{\mathrm{rad}} \equiv h^{\mathrm{ret}}$ eliminates $h^{\mathrm{adv}}$ identically (`2.22e-16`), yielding a purely retarded cubic horizon flux $\mathcal{F}^{(2),\mathcal H}_{i,\mathrm{cubic}}[h^{(1)\mathrm{ret}}]$ that matches Seraj (`2608.10093` Eqs. (5.52)–(5.54)) for $(E, L_z)$ and generalizes it to all three actions $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$; by the 2D traceless-matrix identity $\operatorname{Tr}(\gamma\sigma\tau) \equiv 0$ (`4.44e-16`), only the stationary ($\omega=0$) horizon area perturbation $\mu_{(1)}$ (plus evolving $\delta M_A$) contributes.
   - **Direct Teukolsky amplitude evaluation without bulk $h^{(2)}_{\alpha\beta}$ reconstruction:** Via Wald's identity $\mathcal{S}_4\delta\mathfrak{G} = \mathcal{O}_4\mathcal{T}_4$ and radiation-gauge reconstruction of $h^{(1)\mathrm{rad}}$, $\mathcal{F}^{(2),\infty}_i$ and $\mathcal{F}^{(2),\mathcal H}_i$ reduce to bilinear pairings of the first- and reduced second-order Teukolsky amplitudes $(Z^{(1)}_{\ell m k n}, Z^{(2)}_{\ell m k n})$ at $\mathscr{I}^+$ and $\mathscr{H}^+$.

3. **Closed-Form Wigner–Smith–Schott Identity, Exact Kerr S-Matrix Phase Decomposition, and Complete Generic Kerr 1PA Slow-Evolution Fluxes:**
   - On any hyperboloidal $v$-$t$-$u$ slice $\Sigma_s$, the gauge-invariant, UV- and IR-finite 1PA action Schott term equals
     $$\delta J_i^{\mathrm{Schott}}[\Sigma_s] := J_i^{\mathrm{field}}[\Sigma_s] - \langle\mathring{J}^{(1)}_i\rangle = +\sum_{\ell m k n}\Bigl(\mathcal{F}^{(1),\infty}_{i,\ell m k n}\,\tau^{\infty,\mathrm{fix}}_{W,\ell m k n}[\Sigma_s] + \mathcal{F}^{(1),\mathcal H}_{i,\ell m k n}\,\tau^{\mathcal H,\mathrm{fix}}_{W,\ell m k n}[\Sigma_s]\Bigr),$$
     where $\tau^{\mathrm{fix}}_{W,\ell m k n}[\Sigma_s] = \partial_\omega^{\mathrm{fix}}\arg(h^{(1)}_{\ell m k n})$ is the fixed-source Wigner–Smith scattering time delay (holding the metric stress-energy source $\mathfrak{T}^{(1)}_{\vec k}$ fixed in the linearized metric Green's function), valid for arbitrary complex moving sources and superradiant horizon modes $k_H = \omega_{mkn} - m\Omega_H < 0$. It transforms covariantly under slicing shifts $s \to s - c_\infty$ by $\Delta(\delta J_i^{\mathrm{Schott}}) = -c_\infty\mathcal{F}^{(1),\infty}_i$, reproduces all five terms of Trestini's 4PN circular binding-energy Schott formula (`2504.13245` Eq. (40a)) with canonical tortoise scale $b_0 = 2M/\sqrt{e}$, and matches the published Fujita–Iyer (`1005.2266` Eq. (4.3a)) 5.5PN coefficient $+\frac{428}{105}\pi = +12.80573\,M$ (`+12.78614 M`, `rel = 1.53e-3` at $r_0 = 400M$).
   - **Exact Kerr S-Matrix Phase Decomposition Theorem:** Because $h^{(1)\mathrm{rad}} = \frac{1}{2}(h^{(1)\mathrm{ret}} - h^{(1)\mathrm{adv}})$ is source-free and bound Kerr geodesics with turning point at $(q_r=0, q_\theta=0)$ are $\mathcal{PT}$-symmetric, the outgoing asymptotic amplitude at $\mathscr{I}^+$ decomposes **identically** across all Kerr spins $a/M \in [0, 1)$, eccentricities, inclinations, and superradiant modes as
     $$\arg\!\bigl(Z^\infty_{\ell m k n}(\mathcal{V})\bigr) \equiv \text{const} + \delta_{\ell m\omega,\pm}(\omega) + \phi^{\mathrm{src}}_{\ell m k n}(\mathcal{V}), \qquad \delta_{\ell m\omega,\pm}(\omega) := \frac{1}{2}\arg\!\bigl(R^{\mathrm{Kerr}}_{\ell m\omega,\pm}\bigr),$$
     where $R^{\mathrm{Kerr}}_{\ell m\omega,\pm} = \frac{B_{\mathrm{TS}} + (-1)^{\ell+m+k}\,12 i M\omega}{16\omega^4}\frac{B^{\mathrm{ref}}_{\ell m\omega}}{B^{\mathrm{inc}}_{\ell m\omega}}$ is the pure vacuum Kerr gravitational-wave reflection coefficient (zero orbit dependence) and the near-zone horizon-leakage phase $\phi^{\mathrm{src}}_{\ell m k n}$ satisfies the exact closed-form Kerr unitarity identity
     $$\sin^2\!\bigl(\phi^{\mathrm{src}}_{\ell m k n}\bigr) \equiv \frac{\bigl|1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|^2\bigr|\,\bigl|\mathcal{F}^{\mathcal H}_{\ell m k n}/\mathcal{F}^\infty_{\ell m k n}\bigr| - \bigl(1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|\bigr)^2}{4\,|R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|}$$
     (verified numerically to `1.41e-10`–`9.10e-08` across circular, retrograde, prograde superradiant down to $r_0 = 3M$, eccentric, and generic Kerr orbits).
   - **Non-circular Bondi-vs-Action evaluation & exact distinction between $\tau^{\mathrm{WS}}$, $\tau^{\infty,\mathrm{fix}}_W$, and $\tau^{\mathrm{along}}$:** Differentiating $\delta_{\ell m\omega,\pm}(\omega)$ yields the strictly orbit-independent vacuum Kerr Wigner–Smith half-S-matrix delay $\tau^{\mathrm{WS}}_{\ell m\omega,\pm} = \partial_\omega\delta_{\ell m\omega,\pm}$ and vacuum S-matrix Schott term $\delta J_i^{\mathrm{Schott,WS},\infty} = \sum \mathcal{F}^{(1),\infty}_{i,\vec k}\tau^{\mathrm{WS}}_{\vec k}$. Its Bondi-vs-Action residual
     $$\mathcal{R}_{\mathrm{WS}} := \frac{1}{2}\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}} + (\vec{\partial}_{\mathcal V}\Omega^i)\,\delta J_i^{\mathrm{Schott,WS},\infty} = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{E,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\ell m k n}$$
     is strictly non-circular (explicitly verified in Suite 3D-iv by injecting an arbitrary radius-dependent phase $\chi(r_0) = 0.05/r_0$, which leaves the old along-orbit residual unchanged by `0.000e+00` while shifting $\mathcal{R}_{\mathrm{WS}}$ by the exact analytic amount `-2.350772e-07`, `rel = 2.09e-11`) and directly measures the horizon-leakage phase derivative across every tabulated Kerr orbit (`4.12e-7` at $a=0, r_0=20M$ up to `9.71e-3` at $a=0.9, r_0=6M$). In Schwarzschild ($a=0$, Suite 3D-ii), we compute the exact fixed-source derivative $\tau^{\mathrm{fix}}_{\mathrm{RWZ}} = \partial_\omega^{\mathrm{fix}}\arg C^+_{\mathrm{RWZ}}$ directly in the gauge-invariant Regge–Wheeler/Zerilli formalism and prove numerically that $\tau^{\mathrm{fix}}_{\mathrm{RWZ}}$ lies strictly between $\tau^{\mathrm{WS}}$ and $\tau^{\mathrm{along}}$ for every tested radius and mode. In spinning Kerr ($a \neq 0$), computing the small residual fixed-source horizon-leakage correction $\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ requires solving the off-shell relaxed Lorenz-gauge metric perturbation equation $\delta E(\omega)[\bar{h}] = 8\pi T^{(1)}_{\vec k}$ (since off-shell $\nabla_\beta T^{\alpha\beta} \neq 0$ excites the pure-gauge sector of $\mathcal{S}_4^\dagger\Phi^{\mathrm{in}}$); accordingly, Tables A and B explicitly label all tabulated Schott values as **orbit-independent vacuum Kerr S-matrix Schott terms** $\delta(E, L_z, Q)^{\mathrm{Schott,WS},\infty}$ (and Table A also reports the along-orbit approximation $\delta E^{\mathrm{Schott,along},\infty}$ for direct comparison).
   - For arbitrary generic (eccentric and inclined) bound Kerr orbits, the asymptotic 1PA slow-evolution action fluxes at $\mathscr{I}^+$ and $\mathscr{H}^+$ are evaluated directly from total $\vec{\partial}_{\mathcal V}$ derivatives (requiring no Schott approximation):
     $$\mathcal{F}^{(2)\mathcal V,\infty}_i = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{i,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\arg\!\bigl(Z^\infty_{\ell m k n}\bigr), \qquad \mathcal{F}^{(2)\mathcal V,\mathcal H}_i = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\mathcal H}_{i,\ell m k n}}{k_{H,mkn}}\,\vec{\partial}_{\mathcal V}\arg\!\bigl(h^{\mathcal H}_{\ell m k n}\bigr),$$
     with Carter constant flux $\mathcal{F}^{(2)\mathcal V}_Q = \sum_{i\in\{r,\theta,\phi\}}(\partial Q/\partial\mathring{J}_i)\,\mathcal{F}^{(2)\mathcal V}_i$, Bondi energy flux $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}} = 2\Omega^i\mathcal{F}^{(2)\mathcal V,\infty}_i$, and the new **Kerr Hawking–Hartle horizon energy slow-evolution flux**
     $$\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,\mathrm{HH}} = -\sum_{\ell m k n}\mathcal{F}^{(1),\mathcal H}_{E,\ell m k n}\left(\frac{1}{k_{H,mkn}} + \frac{1}{\omega_{mkn}}\right)\vec{\partial}_{\mathcal V}\arg\!\bigl(h^{\mathcal H}_{\ell m k n}\bigr),$$
     where the physical Kerr horizon strain phase is converted from the $s=-2$ Teukolsky horizon amplitude $Z^{\mathcal H}_{\ell m k n}$ via the proven IRG/Darboux relation
     $$h^{\mathcal H}_{\ell m k n} \propto \frac{(4\varepsilon_{\mathrm{TP}} - i k_{H,mkn})(2\varepsilon_{\mathrm{TP}} - i k_{H,mkn})}{\sqrt{|\mathcal{C}_{\mathrm{TS}}|^2 - 144 M^2\omega_{mkn}^2} + (-1)^{\ell+m+k}\,12 i M\omega_{mkn}}\,Z^{\mathcal H}_{\ell m k n}.$$

4. **Independent Strong-Field & 5.5PN Analytic Verification of Circular Schwarzschild $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ (`2609.08995` Eq. (212)):**
   Because Leather et al. (`2609.08995`) do not separately tabulate numerical values of Eq. (212) $\mathcal{F}^{(2)\mathcal V}_{\ell m}$, Suite 3C independently verifies our evaluation of Eq. (212) for $(2,1)$ and $(2,2)$ across $r_0 \in \{10.0, 12.5, 20.0, 50.0, 100.0\}M$ against **two independent comparators**:
   - A completely independent strong-field **Regge–Wheeler/Zerilli solver** (Hopper & Evans `1006.4907`, computing both the $(2,1)$ odd / $(2,2)$ even amplitudes and the full $\ell \le 6$ total 0PA flux $F_\Omega^{(0)}$ with zero Teukolsky/SN/SWSH code), agreeing to `4.48e-9`–`3.11e-8` at $r_0 = 10\text{--}50M$ and `5.43e-8`–`2.76e-7` at $r_0 = 100M$;
   - The **published analytic 5.5PN waveforms** of Fujita & Iyer (`1005.2266` Eqs. (4.3a)–(4.3b), (4.11)–(4.12)) combined with the **published 4.5PN test-mass total flux** of Warburton et al. (`2407.00366` Eqs. (292), (224)), exhibiting clean $\mathcal{O}(y^5)$ convergence from `-9.63e-3` / `-1.14e-2` at $10M$ down to `-3.62e-8` (`(2,1)`) and `-2.96e-7` (`(2,2)`) at $100M$, while the leading 4PN expansion of $\mathcal{F}^{(2)\mathcal V}_{22}$ (single $m>0$) matches all five published coefficients of Trestini (`2504.13245` Eq. (51)) for $\mathcal{F}^\infty_E(y) - \Omega\mathcal{F}^\infty_J(y)$ identically.

5. **First Numerical Tables of Relativistic Kerr 1PA Vacuum S-Matrix Schott Terms and Asymptotic Slow-Evolution Fluxes Across Arbitrary Spin, Eccentricity, Inclination, and Generic 3-Frequency Orbits:**
   Validated at 0PA against Table I of Cunningham, Dolan, and Wardell (`2612.31488`) across all five orbital classes:
   - **Table A (Circular Equatorial Kerr, $\ell\le 6$, prograde & retrograde $a/M \in \{0, 0.5, 0.6, 0.9\}$, $r_0/M \in \{6, 10, 20\}$):** Demonstrates a $7.4\times$ retrograde-to-prograde amplification of $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ at $r_0=10M$ (`+2.6239e-06` at $a=0.9, x=-1$ vs `+3.5502e-07` at $a=0.9, x=+1$), $72.5\%$ strong-field relativistic suppression of $\delta E^{\mathrm{Schott,WS},\infty}$ relative to Trestini 4PN at $a=0.9, r_0=6M$ (`-1.8854e-04` vs `-6.8469e-04`; along-orbit approximation `-1.9228e-04`, differing by `1.98e-2`), a **strong-field sign reversal** of $\vec{\partial}_{\mathcal V}(\delta E^{\mathrm{Schott,WS},\infty})$ from `-3.9396e-07` at $r_0=10M$ to `+1.0636e-05` at $r_0=6M$ ($2.50\times$ larger than $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$), and non-circular horizon-leakage residuals $|\mathcal{R}_{\mathrm{WS}}/\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}|$ ranging from `4.12e-7` at $a=0, r_0=20M$ to `9.71e-3` at $a=0.9, r_0=6M$.
   - **Table B (Eccentric Schwarzschild, Eccentric Equatorial Kerr, Inclined Spherical Kerr, and Generic Eccentric-Inclined Kerr):** Presents the first numerical 1PA slow-evolution fluxes $\mathcal{F}^{(2)\mathcal V,\infty}_{E, L_z, Q, J_r, J_\theta}$ and $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E, L_z, Q, J_r, J_\theta}$ and vacuum Kerr S-matrix Schott terms $\delta(E, L_z, Q, J_r, J_\theta)^{\mathrm{Schott,WS},\infty}$, including the first 1PA Carter-constant slow-evolution fluxes ($\mathcal{F}^{(2)\mathcal V,\infty}_Q = +1.1984\times 10^{-4}$, $\mathcal{F}^{(2)\mathcal V,\mathcal H}_Q = +5.6732\times 10^{-8}$ on inclined spherical $a=0.6, p=8, e=0, x=0.6$; and $\mathcal{F}^{(2)\mathcal V,\infty}_Q = +2.8490\times 10^{-5}$, $\mathcal{F}^{(2)\mathcal V,\mathcal H}_Q = +1.5258\times 10^{-8}$ on generic eccentric-inclined $a=0.6, p=8, e=0.1, x=0.9$), with non-circular Bondi-vs-Action residuals $|\mathcal{R}_{\mathrm{WS}}/\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}| \in [1.05\times 10^{-4}, 3.80\times 10^{-4}]$.

## Claim

partial result

*(We rigorously prove the complete 1PA action-variable flux-balance theorem for all three canonical actions and $(E, L_z, Q)$ on generic bound Kerr orbits, correct two published errors in `2507.08081`, prove 4D GR worldtube cancellation, derive the closed-form Wigner–Smith–Schott identity, the exact Kerr S-matrix phase-decomposition theorem, and the generic Kerr $\mathscr{I}^+/\mathscr{H}^+$ slow-evolution flux formulas, independently verify circular Schwarzschild $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ against Regge–Wheeler/Zerilli and published 5.5PN theory, and compute the first Kerr 1PA slow-evolution fluxes and orbit-independent vacuum Kerr S-matrix Schott terms across spin, eccentricity, and inclination. Computing the nonlinear bulk second-order Kerr Teukolsky amplitudes $Z^{(2)\infty}_{\ell m k n}, Z^{(2)\mathcal H}_{\ell m k n}$ sourced by $-\widehat{\delta^2\mathfrak{G}}[h^{(1)}, h^{(1)}]$, evaluating the subdominant off-shell Lorenz-gauge horizon-leakage shift $\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ in spinning Kerr, and generating full 1PA Kerr waveforms remain open.)*

## Which open part

Physics Commons problem **PC-33 (PC-000033)** asks to solve the regularized second-order Einstein perturbation equations on a Kerr background and compute the resulting 1PA dissipative evolution rates and waveforms across generic bound (eccentric and inclined) Kerr orbits. As documented in the LISA Waveform Working Group *Living Reviews in Relativity* white paper (`2311.01300`, Sec. 4.3.5), Lewis–Kakehi–Pound–Tanaka (`2507.08081`, Secs. VI–VIII), Trestini–Nasipak–Pound (`2601.05223`, Secs. IV.C–V), Leather et al. (`2609.08995`, Sec. VI), Nishimura et al. (`2611.05259`), and Cunningham–Dolan–Wardell (`2612.31488`), this frontier problem splits into two distinct bottlenecks:

1. **Bottleneck I (Resolved here — 1PA Action-Variable Flux-Balance Law, Worldtube Regularization, Hyperboloidal Schott Terms, Exact Kerr S-Matrix Phase Decomposition, and Generic Kerr Slow-Evolution Fluxes):**
   - Expressing the torus-averaged 1PA dissipative rates $(d\mathring{J}_i/dt)^{(2)}$ for **all three actions** $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$ — and hence $(E, L_z, Q)$, **including the non-Killing Carter constant $Q$** — strictly in terms of asymptotic Teukolsky amplitudes at $\mathscr{I}^+$ and $\mathscr{H}^+$ without reconstructing $h^{(2)}_{\alpha\beta}$ in the bulk, proving zero bulk remainder from $-\widehat{\delta^2\mathfrak{G}}[h^{(1)},h^{(1)}]$ when $G_{\mathrm{ret}}\neq G_{\mathrm{adv}}$ and proving complete cancellation of all singular worldtube terms on $\partial\Gamma_\epsilon$.
   - Fixing the Sector A2 orbit-shift and stationary-phase errors in the 6D pseudo-Hamiltonian framework (`2507.08081` Eqs. (155), (171), (308), (320)).
   - Obtaining a gauge-invariant, UV/IR-finite formula for the 1PA action Schott terms $\delta J_i^{\mathrm{Schott}}[\Sigma_s]$ (explicitly left open even for eccentric Schwarzschild in `2601.05223` Eq. (100) and Sec. V), proving the exact Kerr S-matrix decomposition separating the orbit-independent vacuum scattering delay $\tau^{\mathrm{WS}}_{\ell m\omega,\pm}$ from the exact horizon-leakage phase $\phi^{\mathrm{src}}_{\ell m k n}$, and computing the first generic Kerr 1PA asymptotic slow-evolution fluxes $\mathcal{F}^{(2)\mathcal V}_{E, L_z, Q}$ at both $\mathscr{I}^+$ and $\mathscr{H}^+$ (previously written only for circular Schwarzschild energy flux at $\mathscr{I}^+$ in `2609.08995` Eq. (212), with no published numerical table for $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ alone).

2. **Bottleneck II (Still open — Numerical Bulk Integration of the Reduced Second-Order Kerr Teukolsky Equation & Off-Shell Kerr Lorenz Metric Delay):**
   - Constructing the full quadratic source $-\mathcal{S}_4\widehat{\delta^2\mathfrak{G}}[h^{(1)\mathrm{Lor/GHZ}}, h^{(1)\mathrm{Lor/GHZ}}]$ in 4D Kerr (building on the first-order generic Kerr Lorenz perturbations of `2611.03888`, `2611.05259`, and `2612.31488` and the source separation of `2305.19332`, `2402.00604`), solving the reduced second-order Kerr Teukolsky radial ODE for $Z^{(2)\infty}_{\ell m k n}, Z^{(2)\mathcal H}_{\ell m k n}$, evaluating the subdominant off-shell relaxed Lorenz-gauge horizon-leakage correction $\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ (and $\delta J_i^{\mathrm{Schott},\mathcal H}$) for rapidly spinning strong-field Kerr orbits, and assembling full 1PA Kerr inspiral waveforms (including transient orbital resonances). Our theorem reduces the dissipative 1PA orbital evolution of $(E, L_z, Q)$ directly to those asymptotic amplitudes once computed.

## Derivation

Throughout we set $G = c = M = 1$ (restoring $M$ where illuminating) with metric signature $(-,+,+,+)$, Kerr parameters $(M, a)$ with $a \in [0, M)$, horizon radii $r_\pm = M \pm \sqrt{M^2 - a^2}$, horizon angular velocity $\Omega_H = a/(2 M r_+)$, surface gravity $\kappa_H = 2\varepsilon_{\mathrm{TP}} = (r_+ - r_-)/(4 M r_+)$, and mass ratio $\varepsilon = m/M \ll 1$.

### 1. Multiscale Second-Order Einstein Equations and Corrections to `2507.08081`

Following Miller and Pound (`2006.11263`), Lewis–Kakehi–Pound–Tanaka (`2507.08081`), and Musaeus–Pound–Upton (`2609.10521`), we work on a family of hyperboloidal $v$-$t$-$u$ slices $\Sigma_s$ ($s = t - k(r_*)$ with $k'(r_*) \to +1$ at $\mathscr{I}^+$ and $k'(r_*) \to -1$ at $\mathscr{H}^+$, and $k = 0$ on the orbital support) with canonical action-angle coordinates $(\mathring{\varphi}^i, \mathring{J}_i)$ ($i \in \{r, \theta, \phi\}$) and slowly evolving parameters $\mathcal{V} = (\mathring{J}_i, \delta M_A)$ satisfying $d\mathring{\varphi}^i/ds = \Omega^i_{(0)}(\mathring{J}) + \varepsilon\Omega^i_{(1)}(\mathring{J}) + \mathcal{O}(\varepsilon^2)$ and $d\mathcal{V}^I/ds = \varepsilon\mathcal{V}^{(1)I}(\mathcal{V}) + \mathcal{O}(\varepsilon^2)$. Writing $\vec{\partial}_{\mathcal V} := \mathcal{V}^{(1)I}\partial_{\mathcal V^I}$, the skeletonized densitized Einstein equation $\mathfrak{G}^{\alpha\beta}[g+h] = 8\pi\tilde{\mathfrak{T}}^{\alpha\beta}$ (where $\mathfrak{G}^{\alpha\beta} := \sqrt{-\mathsf{g}}\,G^{\alpha\beta}$ is the exact Euler–Lagrange variation of the Einstein–Hilbert action $-\frac{1}{16\pi}\int\sqrt{-\mathsf{g}}\,R\,d^4x$) expands to second order as
$$\delta\mathfrak{G}^{\alpha\beta}[h^{(1)}] = 8\pi\mathfrak{T}_{(1)}^{\alpha\beta},$$
$$\delta\mathfrak{G}^{\alpha\beta}[h^{(2)}] = 8\pi\tilde{\mathfrak{T}}_{(2)}^{\alpha\beta} - \widehat{\delta^2\mathfrak{G}}^{\alpha\beta}[h^{(1)}, h^{(1)}] - \delta\mathfrak{G}^{(1,1)\alpha\beta}[h^{(1)}] - \delta\mathfrak{G}^{\alpha\beta}_{\delta M}[\delta M_A, h^{(1)}],$$
where $\widehat{\delta^2\mathfrak{G}}^{\alpha\beta}[h^{(1)}, h^{(1)}] = \mathrm{Pf}\,\delta^2\mathfrak{G}^{\alpha\beta}[h^{(1)}, h^{(1)}] + 8\pi\mathfrak{T}^{\alpha\beta}_{Q,\mathrm{dens}}$ is the Hadamard partie-finie distributional promotion (`2609.10521` Eqs. (35), (52)–(53)), and $\delta\mathfrak{G}^{(1,1)}$ collects the $\mathcal{O}(\varepsilon)$ slow-time derivatives from $\partial_s = \Omega^i\partial_{\mathring{\varphi}^i} + \varepsilon\vec{\partial}_{\mathcal V}$.

#### Proof of Error #1 in `2507.08081` Eqs. (155), (308), and (320)

In `2507.08081` Sec. IV.C, the exact 6D phase-space equations of motion for the osculating variables $(\varphi^{*i}, J^*_i)$ are $d\varphi^{*i}/dt = \Omega^i_{(0)}(J^*) + \varepsilon[\partial\mathcal{H}_{(1)}/\partial J^*_i]$ and $dJ^*_i/dt = -\varepsilon[\partial\mathcal{H}_{(1)}/\partial\varphi^{*i}] \equiv \varepsilon G^{(0)}_i(\varphi^*, J^*; \gamma_{\mathrm{6D}})$, where $[\cdots]$ denotes coincidence evaluation on the perturbed worldline $\gamma_{\mathrm{6D}}$. Performing the canonical near-identity transformation $\mathring{J}_i = J^*_i + \varepsilon\mathring{J}^{(1)}_i(\varphi^*, J^*) + \mathcal{O}(\varepsilon^2)$, $\mathring{\varphi}^i = \varphi^{*i} + \varepsilon\mathring{\varphi}^i_{(1)}(\varphi^*, J^*) + \mathcal{O}(\varepsilon^2)$, Eq. (148) of `2507.08081` correctly contains at $\mathcal{O}(\varepsilon^2)$ the Taylor-expansion term
$$-\left(\mathring{\varphi}^j_{(1)}\frac{\partial}{\partial\mathring{\varphi}^j} + \mathring{J}^{(1)}_j\frac{\partial}{\partial\mathring{J}_j}\right)^{\mathrm{unp}}\! G^{(0)}_i - \left(\mathring{\varphi}^j_{(1)}\frac{\partial}{\partial\mathring{\varphi}^j} + \mathring{J}^{(1)}_j\frac{\partial}{\partial\mathring{J}_j}\right)^{\mathrm{tot}}\!\left(\frac{\partial\mathring{J}^{(1)}_i}{\partial\mathring{\varphi}^k}\Omega^k_{(0)}\right).$$
Crucially, as stated in `2507.08081` Sec. IV.D (below Eq. (180)), the primed-slot perturbation $(\mathring{\varphi}'^j_{(1)}, \mathring{J}'^{(1)}_j)$ of $\gamma_{\mathrm{6D}}$ inside $G^{(0)}_i$ is **already placed inside $\mathring{\mathcal{H}}_{(2)}$** (via the perturbed second-order stress-energy $\mathfrak{T}_{(2)}^{\mathrm{orb}}$). Hence in the first term above, $\partial/\partial\mathring{\varphi}^j$ and $\partial/\partial\mathring{J}_j$ act **exclusively on the unprimed slot** of $G^{(0)}_i(\varphi, J; \varphi', J')$, whereas $(\partial_{\mathring{\varphi}^k}\mathring{J}^{(1)}_i)\Omega^k_{(0)} = -[G^{(0)}_i]_{\mathrm{coinc}} + \langle G^{(0)}_i\rangle$ is a coincidence function whose derivatives are **total** (unprimed + primed). Combining them as in `2507.08081` Eq. (155) erroneously cancels the unprimed-only derivative against the total derivative and drops the primed-slot remainder
$$\Delta K_i := +\left\langle\left[\left(\mathring{\varphi}^j_{(1)}\frac{\partial}{\partial\mathring{\varphi}'^j} + \mathring{J}^{(1)}_j\frac{\partial}{\partial\mathring{J}'_j}\right) G^{(0)}_i\right]\right\rangle.$$
Equivalently, inverting directly to $J^*_i = \mathring{J}_i - \varepsilon\mathring{J}^{(1)}_i(\mathring{\varphi}, \mathring{J}) + \mathcal{O}(\varepsilon^2)$ and using $\langle(\Omega^j_{(0)} + \varepsilon\Omega^j_{(1)})\partial_{\mathring{\varphi}^j}\mathring{J}^{(1)}_i\rangle \equiv 0$, the exact $\mathcal{O}(\varepsilon^2)$ Sector A2 + C1 local action-evolution contribution is
$$K_i^{\mathrm{corr}} = K_i^{\mathrm{2507}} + \Delta K_i = \vec{\partial}_{\mathcal V}\langle\mathring{J}^{(1)}_i\rangle + \left\langle\left[\left(\mathring{\varphi}^j_{(1)}\frac{\partial}{\partial\mathring{\varphi}^j} + \mathring{J}^{(1)}_j\frac{\partial}{\partial\mathring{J}_j}\right)^{\mathrm{unp}}\!\frac{\partial\mathring{\mathcal{H}}_{(1)}}{\partial\mathring{\varphi}^i}\right]\right\rangle.$$
With this correction, oscillatory orbit shifts combine cleanly with $\mathfrak{T}_{(2)}^{\mathrm{orb}}$ and the 1SF conservative frequency shift $\Omega^j_{(1)}$ to satisfy exact Sector A2 flux balance for both Killing and non-Killing actions (verified in Suite 1A to `2.2737e-13`, while `2507.08081` Eq. (308) leaves an $\mathcal{O}(1)$ residual `5.1135e+01`).

#### Proof of Error #2 in `2507.08081` Eq. (171)

In the 2D stationary-phase expansion of the localized pseudo-Hamiltonian (`2507.08081` Eqs. (170)–(171)), expanding
$$I(\varepsilon) = \int \frac{d\omega\,dt'}{2\pi}\,\exp\!\Bigl\{i\Bigl[\omega(t'-t) - \int_t^{t'}\omega'_{k'}(\varepsilon t'')\,dt''\Bigr]\Bigr\}\,\hat{G}^{(0)}(\omega, \mathring{J}'(\varepsilon t'))$$
around $(t' = t, \omega = \omega'_{k'}(t))$ with $u = t' - t$, $w = \omega - \omega'_{k'}(t)$, phase $i[wu - \frac{1}{2}\varepsilon\dot{\omega}'_{k'} u^2 + \mathcal{O}(\varepsilon^2)]$, and distributional identities $\int\frac{du}{2\pi} u\,e^{iwu} = -i\delta'(w)$ and $\int\frac{du}{2\pi} u^2 e^{iwu} = -\delta''(w)$ yields
$$I(\varepsilon) = \hat{G}^{(0)} + \varepsilon\left[+\frac{i}{2}\frac{d\omega'_{k'}}{d\tilde{t}}\frac{\partial^2\hat{G}^{(0)}}{\partial\omega^2} + i\frac{d\mathring{J}'_i}{d\tilde{t}}\frac{\partial^2\hat{G}^{(0)}}{\partial\mathring{J}'_i\partial\omega}\right] + \mathcal{O}(\varepsilon^2).$$
Equivalently, with Hessian $A = \begin{pmatrix} 0 & 1 \\ 1 & -\dot{\omega}'_{k'} \end{pmatrix}$ (`2507.08081` Eq. (170)), $A^{-1} = \begin{pmatrix} \dot{\omega}'_{k'} & 1 \\ 1 & 0 \end{pmatrix}$, and $\frac{i}{2}\nabla^T A^{-1}\nabla = +\frac{i}{2}\dot{\omega}'_{k'}\partial_\omega^2 + i\partial_\omega\partial_u$ gives $(+\frac{i}{2}, +i)$ directly—matching the exact multiscale slow-evolution wave operator $\mathcal{E}^{(1,1)}_k[h_k] = i(\partial_\omega\mathcal{E})\vec{\partial}_{\mathcal V} h_k + \frac{i}{2}(\vec{\partial}_{\mathcal V}\omega_k)(\partial_\omega^2\mathcal{E}) h_k$ and cancelling $\vec{\partial}_{\mathcal V}\langle\mathring{J}^{(1)}_i\rangle$ in Sector C. By contrast, `2507.08081` Eq. (171) prints $(-i, -2i)$, which has the wrong sign and a spurious factor of $2$ (verified in Suite 1B to `1.61e-11` vs `5.95` error for the published coefficients).

### 2. Proof of the Generic Kerr 1PA Action-Variable Flux-Balance Theorem and 4D GR Worldtube Cancellation

Splitting the first-order metric perturbation into time-symmetric and radiative parts $h^{(1)} = h^{(1)\mathrm{sym}} + h^{(1)\mathrm{rad}}$ with $h^{(1)\mathrm{sym}} = \frac{1}{2}(h^{(1)\mathrm{ret}} + h^{(1)\mathrm{adv}})$, $h^{(1)\mathrm{rad}} = \frac{1}{2}(h^{(1)\mathrm{ret}} - h^{(1)\mathrm{adv}})$, the local 1PA dissipative action evolution splits into three sectors:

- **Sector A (Orbit shift, 1SF frequency shift $\Omega^j_{(1)}$, and Detweiler $\tilde{\mathfrak{T}}^{\mathrm{metric}}_{(2)}$):** With the corrected $K_i^{\mathrm{corr}}$, all oscillatory orbit shifts cancel between local and primed terms, leaving the asymptotic bilinear flux $\mathcal{F}^{(2),A}_i$ plus the particle-worldline quadratic metric coupling $\tilde{\mathfrak{T}}^{\mathrm{metric}}_{(2)}$.
- **Sector B (Nonlinear cubic sector $-\widehat{\delta^2\mathfrak{G}}[h^{(1)}, h^{(1)}]$):** Pairing the smooth-inside-$\Gamma_\epsilon$ effective source $S^{\mathrm{eff}(2)} = 8\pi\tilde{\mathfrak{T}}_{(2)} - \widehat{\delta^2\mathfrak{G}}[h^{(1)},h^{(1)}] - \delta\mathfrak{G}[h^{\mathrm{P}(2)}]$ against $\partial_{\mathring{\varphi}^i} h^{(1)\mathrm{adv}}$ (local 2GSF) and against $-2\partial_{\mathring{\varphi}^i} h^{(1)\mathrm{rad}}$ (asymptotic bilinear flux) leaves on the excised exterior $\mathcal{M}_{>\epsilon} = \mathcal{M}\setminus\Gamma_\epsilon$:
  $$\mathrm{LOCAL}_{h^{\mathrm{R}(2)}} - \mathrm{FLUX}_{(2)} = \frac{1}{16\pi}\lim_{\epsilon\to 0}\int_{\mathcal{M}_{>\epsilon}}\bigl(\partial_{\mathring{\varphi}^i} h^{(1)\mathrm{ret}}\bigr)_{\alpha\beta}\Bigl(-\delta^2\mathfrak{G}^{\alpha\beta}[h^{(1)},h^{(1)}] - \delta\mathfrak{G}^{\alpha\beta}[h^{\mathrm{P}(2)}]\Bigr)d^4x,$$
  because $(h^{\mathrm{sym}} - h^{\mathrm{rad}}) - (-2 h^{\mathrm{rad}}) = h^{\mathrm{sym}} + h^{\mathrm{rad}} \equiv h^{\mathrm{ret}}$. Applying the **covariant cubic Lee–Wald identity** (obtained by varying $A_{\alpha\beta}\delta\mathfrak{G}^{\alpha\beta}[B] - B_{\alpha\beta}\delta\mathfrak{G}^{\alpha\beta}[A] = -\nabla_\mu\omega^\mu_{\mathrm{LW}}[g; A, B]$ with respect to $g \to g + \lambda C$):
  $$2\Bigl(A_{\alpha\beta}\delta^2\mathfrak{G}^{\alpha\beta}[B, C] - B_{\alpha\beta}\delta^2\mathfrak{G}^{\alpha\beta}[A, C]\Bigr) = -\nabla_\mu\!\left(\delta_C\omega^\mu_{\mathrm{LW}}[g; A, B]\right),$$
  and setting $C(A; B, C) := \int_{\mathcal{M}_{>\epsilon}} A_{\alpha\beta}\delta^2\mathfrak{G}^{\alpha\beta}[B, C]\,d^4x$, the torus Leibniz rule $\langle\partial_{\mathring{\varphi}^i} C(h^{\mathrm{ret}}; h^{\mathrm{ret}}, h^{\mathrm{ret}})\rangle = 0$ collapses the entire bulk cubic integral to pure boundary integrals:
  $$-3\bigl\langle C(\partial_i h^{\mathrm{ret}}; h^{\mathrm{ret}}, h^{\mathrm{ret}})\bigr\rangle = \bigl\langle 2 C(h^{\mathrm{ret}}; \partial_i h^{\mathrm{ret}}, h^{\mathrm{ret}}) - 2 C(\partial_i h^{\mathrm{ret}}; h^{\mathrm{ret}}, h^{\mathrm{ret}})\bigr\rangle = +\int_{\partial\mathcal{M}_{>\epsilon}}\bigl\langle\delta_{h^{\mathrm{ret}}}\omega^\mu_{\mathrm{LW}}[g; h^{\mathrm{ret}}, \partial_i h^{\mathrm{ret}}]\bigr\rangle d\Sigma_\mu.$$
  Thus **zero bulk remainder** arises in the cubic sector for **all three actions** $i \in \{r, \theta, \phi\}$ (including the non-Killing Carter constant $Q$), regardless of $G_{\mathrm{ret}} \neq G_{\mathrm{adv}}$, and $h^{\mathrm{adv}} + 2 h^{\mathrm{rad}} \equiv h^{\mathrm{ret}}$ eliminates $h^{\mathrm{adv}}$ identically from all three boundaries $\partial\mathcal{M}_{>\epsilon} = \mathscr{I}^+ \cup \mathscr{H}^+ \cup \partial\Gamma_\epsilon$:
  1. *Particle worldtube $\partial\Gamma_\epsilon$ ($\rho = \epsilon \to 0$):* In local Fermi–Walker coordinates with Musaeus–Pound–Upton (`2609.10521` Eqs. (35), (52)–(53)) Lorenz-gauge singular fields $h^{\mathrm{SS}}, h^{\mathrm{SR}}$ and densitized counterterm $\mathfrak{T}_{Q,\mathrm{dens}}^{\alpha\beta\mu\nu}$ (Suite 2B):
     - The $\mathcal{O}(1/\epsilon)$ integral $-\frac{1}{16\pi}\oint_{\rho=\epsilon}\omega^\mu_{\mathrm{LW}}[\partial_i h^{\mathrm{R}}, h^{\mathrm{SS}}]\,dS_\mu$ (`+1.200667447278`) cancels $+\frac{1}{32\pi}\oint_{\rho=\epsilon}\delta_{h^{\mathrm{S}(1)}}\omega^\mu_{\mathrm{LW}}[h^{\mathrm{S}(1)}, \partial_i h^{\mathrm{R}}]\,dS_\mu$ (`-1.200667447231`) to `4.676e-11`.
     - The $\mathcal{O}(\epsilon^0)$ finite asymmetry of $\mathfrak{T}_{Q,\mathrm{dens}}^{\alpha\beta\mu\nu}$ (`-0.037954629020`, matching $-\frac{1}{8}(u^\alpha u^\beta P^{\mu\nu} - u^\mu u^\nu P^{\alpha\beta})H^{\mathrm{sym}}_{\alpha\beta}\partial_i H^{\mathrm{rad}}_{\mu\nu}$ to 12 digits) cancels the exact opposite finite residue from the symplectic closedness/Jacobi combination (`+0.037954629020`) to `3.205e-13`.
  2. *Future null infinity $\mathscr{I}^+$:* In Bondi–Sachs gauge (`2606.24816`), $h^{(1)\mathrm{ret}}_{AB} = \mathcal{O}(r^{-1})$ and $\mathcal{B}^{(3),\infty}_i = \mathcal{O}(r^{-1}) \to 0$ with no IR divergence, while BMS supertranslations $\xi^u = \alpha(\theta^A)$ yield the memory-distortion shift $\frac{1}{2}\int_{\mathscr{I}^+}\alpha N_{AB}N^{AB}\,du\,d\Omega$.
  3. *Future event horizon $\mathscr{H}^+$:* At finite radius $r_+ < \infty$, the purely retarded cubic horizon boundary integral
     $$\mathcal{F}^{(2),\mathcal H}_{i,\mathrm{cubic}} = \frac{1}{16\pi}\int_{\mathscr{H}^+}\bigl\langle\delta_{h^{(1)\mathrm{ret}}}\omega^\mu_{\mathrm{LW}}[g; h^{(1)\mathrm{ret}}, \partial_{\mathring{\varphi}^i} h^{(1)\mathrm{ret}}]\bigr\rangle\,d\Sigma_\mu$$
     evaluates in ingoing Newman–Unti (INU) gauge (`2608.10093`) to $\frac{1}{2}\mu_{(1)}\sigma^{(1)}_{AB}\sigma^{(1)AB} - 2\gamma^{(1)AC}\sigma^{(1)}_{AB}\sigma^{(1)B}{}_C$, matching Seraj (`2608.10093` Eqs. (5.52)–(5.54)) for $(E, L_z)$ and generalizing it to all three actions $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$. By the 2D traceless-matrix identity $\operatorname{Tr}(\gamma\sigma\tau) \equiv 0$ (Suite 2C: `4.44e-16`), oscillating traceless $\gamma^{(1)}_{AB}$ drops out identically and only stationary ($\omega=0$) horizon area perturbations $\mu_{(1)}$ (plus evolving $\delta M_A$) contribute.
  4. *Evolving primary mass and spin $\delta M_A(\varepsilon s)$ ($\ell=0, 1$):* Axisymmetric stationary perturbations are independent of $\mathring{\varphi}^i$, so $\langle\partial_{\mathring{\varphi}^i}\mathcal{H}^{(2),\mathrm{BH}}\rangle \equiv 0$, while $\dot{M}_A\,\partial E_{(0)}/\partial M_A$ enters $\dot{E}$ cleanly via the chain rule.
  5. *Direct Teukolsky-amplitude reduction without $h^{(2)}_{\alpha\beta}$ reconstruction:* Expressing $h^{(1)\mathrm{rad}} = 2\operatorname{Re}\mathcal{S}_4^\dagger\Phi^{(1)\mathrm{rad}}$ in radiation gauge and applying Wald's identity $\mathcal{S}_4\delta\mathfrak{G} = \mathcal{O}_4\mathcal{T}_4$ (`2305.19332` Eq. (52)), the pairing $\langle\partial_i h^{(1)\mathrm{rad}}, S^{\mathrm{eff}(2)}\rangle$ integrates by parts directly to the asymptotic bilinear Teukolsky cross-fluxes $\mathcal{F}^{(2),\infty}_i[\Sigma_s]$ and $\mathcal{F}^{(2),\mathcal H}_i[\Sigma_s]$ evaluated solely from $(Z^{(1)}_{\ell m k n}, Z^{(2)}_{\ell m k n})$ at $\mathscr{I}^+$ and $\mathscr{H}^+$.

### 3. Wigner–Smith–Schott Identity, Exact Kerr S-Matrix Phase Decomposition, and Generic Kerr Slow-Evolution Fluxes

#### Four-Line Proof of the Wigner–Smith–Schott Identity

In Sector C (slow evolution $\delta\mathfrak{G}^{(1,1)}[h^{(1)}]$), the hyperboloidal multiscale wave equation on $\Sigma_s$ for mode $\vec{k} = (n, k, m)$ is $\mathcal{E}_0(\omega_{\vec k})\psi_{\vec k} = S_{\vec k}(\mathcal{V})$ at 0PA and $\mathcal{E}_0(\omega_{\vec k})\psi^{(2)\mathrm{slow}}_{\vec k} = -\mathcal{E}^{(1,1)}_{\vec k}[\psi_{\vec k}]$ at 1PA, where $\mathcal{E}^{(1,1)}_{\vec k}[\psi] = i(\partial_\omega\mathcal{E}_0)\vec{\partial}_{\mathcal V}\psi + \frac{i}{2}(\vec{\partial}_{\mathcal V}\omega_{\vec k})(\partial_\omega^2\mathcal{E}_0)\psi$. Integrating $\langle\psi_{\vec k}|\mathcal{E}^{(1,1)}_{\vec k}|\psi_{\vec k}\rangle$ by parts on $\Sigma_s$ gives
$$\mathcal{F}^{(2),\mathrm{loc,slow}}_i - \vec{\partial}_{\mathcal V}\langle\mathring{J}^{(1)}_i\rangle = \mathcal{F}^{(2),\mathrm{slow}}_i + \mathcal{F}^{(2)\mathcal V}_i + \vec{\partial}_{\mathcal V}\!\Bigl(J^{\mathrm{field}}_i[\Sigma_s] - \langle\mathring{J}^{(1)}_i\rangle\Bigr),$$
where $J^{\mathrm{field}}_i[\Sigma_s] = -\frac{1}{4}\sum_{\vec k} k_i \operatorname{Re}\langle\psi_{\vec k}|\partial_\omega\mathcal{E}_0|\psi_{\vec k}\rangle$ and $\langle\mathring{J}^{(1)}_i\rangle = +\frac{1}{4}\sum_{\vec k} k_i \operatorname{Re}\langle S_{\vec k}|\partial_\omega^{\mathrm{fix}}\psi_{\vec k}\rangle$. Differentiating $\mathcal{E}_0(\omega)\psi_{\vec k} = S_{\vec k}$ with respect to $\omega$ **holding the source $S_{\vec k}$ fixed** gives $(\partial_\omega\mathcal{E}_0)\psi_{\vec k} + \mathcal{E}_0(\partial_\omega^{\mathrm{fix}}\psi_{\vec k}) = 0$. Pairing with $\psi_{\vec k}^*$, taking the real part, and integrating by parts using exact hyperboloidal Sommerfeld boundary conditions at $\mathscr{I}^+$ (outgoing $\omega$) and $\mathscr{H}^+$ (ingoing $k_H = \omega - m\Omega_H$, valid for both $k_H > 0$ and superradiant $k_H < 0$) leaves purely boundary terms:
$$\delta J_i^{\mathrm{Schott}}[\Sigma_s] := J_i^{\mathrm{field}}[\Sigma_s] - \langle\mathring{J}^{(1)}_i\rangle = +\sum_{\ell m k n}\Bigl(\mathcal{F}^{(1),\infty}_{i,\ell m k n}\,\tau^{\infty,\mathrm{fix}}_{W,\ell m k n}[\Sigma_s] + \mathcal{F}^{(1),\mathcal H}_{i,\ell m k n}\,\tau^{\mathcal H,\mathrm{fix}}_{W,\ell m k n}[\Sigma_s]\Bigr).$$
Key properties:
1. *UV/IR finiteness, gauge invariance, and exact slicing covariance:* $h^{\mathrm{S}(1)}$ cancels between $J^{\mathrm{field}}_i$ and $\langle\mathring{J}^{(1)}_i\rangle$, and shifting $s \to s - c_\infty$ shifts $\tau^{\infty,\mathrm{fix}}_W \to \tau^{\infty,\mathrm{fix}}_W - c_\infty$ and $\Delta(\delta J_i^{\mathrm{Schott}}) = -c_\infty\mathcal{F}^{(1),\infty}_i$ (verified to `1.03e-24` in Suite 3B).
2. *Exact 4PN Trestini and 5.5PN Fujita–Iyer weak-field limit:* In Schwarzschild weak field ($y = M/r_0 \ll 1$, canonical tortoise $u = t - r_*$, $b_0 = 2M/\sqrt{e}$), the quadrupole phase of Fujita & Iyer (`1005.2266` Eq. (4.3a)) yields
   $$\tau^{\mathrm{WS}}_{22}(\omega_2) = 2M\left(\frac{3}{2}\ln y + 2\ln 2 + \ln\frac{b_0}{M} + \gamma_E + \frac{1}{12}\right) + \frac{428}{105}\pi M y^{3/2} - \frac{3}{4} c_{9,22} M (2 y^{3/2})^2 + \mathcal{O}(y^{5/2}),$$
   multiplying $\mathcal{F}^{(1),\infty}_{E,22} = \frac{32}{5}y^5[1 - \frac{107}{21}y + \mathcal{O}(y^{3/2})]$ to reproduce **all five coefficients** of Trestini (`2504.13245` Eq. (40a)) identically and matching the exact 5.5PN coefficient $+\frac{428}{105}\pi = +12.80573\,M$ (`+12.78614 M`, `rel = 1.53e-3` at $r_0 = 400M$ in Suite 3B).

#### Exact Kerr S-Matrix Phase Decomposition Theorem and Non-Circular Bondi-vs-Action Evaluation

For any generic bound geodesic in Kerr spacetime $(a, p, e, x)$ with turning point at $(q_r = 0, q_\theta = 0)$, the $\mathcal{PT}$ isometry $(t, \phi) \to (-t, -\phi)$ maps the retarded emitted wave vector $\mathbf{a}^{\mathrm{ret}} = (a^\infty, a^{\mathcal H})^T$ (flux-normalized so $|a^\infty|^2 = \mathcal{F}^\infty_{\vec k}$ and $\operatorname{sgn}(k_H)|a^{\mathcal H}|^2 = \mathcal{F}^{\mathcal H}_{\vec k}$) to the advanced absorbed wave vector $\mathbf{a}^{\mathrm{adv}} = \eta (\mathbf{a}^{\mathrm{ret}})^*$ ($\eta = \pm 1$). Because the radiative field $h^{(1)\mathrm{rad}} = \frac{1}{2}(h^{(1)\mathrm{ret}} - h^{(1)\mathrm{adv}})$ is a **source-free** vacuum perturbation of Kerr, its outgoing data on $\mathscr{I}^+ \cup \mathscr{H}^+$ equals the exact $2\times 2$ vacuum Kerr gravitational-wave scattering matrix $\mathbf{S}_{\ell m\omega,\pm}$ acting on its incoming data $-\mathbf{a}^{\mathrm{adv}}$:
$$\mathbf{a}^{\mathrm{ret}} = -\eta\,\mathbf{S}_{\ell m\omega,\pm}\,\bigl(\mathbf{a}^{\mathrm{ret}}\bigr)^*.$$
Writing the $\mathscr{I}^+ \to \mathscr{I}^+$ reflection entry as $R^{\mathrm{Kerr}}_{\ell m\omega,\pm} = |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}| e^{2i\delta_{\ell m\omega,\pm}}$ (constructed purely from homogeneous vacuum $s=-2$ Teukolsky scattering data and the Teukolsky–Starobinsky constant,
$$R^{\mathrm{Kerr}}_{\ell m\omega,\pm} := \frac{B_{\mathrm{TS}} + (-1)^{\ell+m+k}\,12 i M\omega}{16\omega^4}\,\frac{B^{\mathrm{ref}}_{\ell m\omega}}{B^{\mathrm{inc}}_{\ell m\omega}}, \qquad B_{\mathrm{TS}} = \sqrt{|\mathcal{C}_{\mathrm{TS}}|^2 - 144 M^2\omega^2},$$
with $|R^{\mathrm{Kerr}}|^2 + \frac{k_H}{\omega}|T^{\mathrm{Kerr}}|^2 = 1$, so $|R^{\mathrm{Kerr}}| > 1$ for superradiant $k_H < 0$), the first row of $\mathbf{a}^{\mathrm{ret}} = -\eta\,\mathbf{S}_{\ell m\omega,\pm}(\mathbf{a}^{\mathrm{ret}})^*$ yields the **exact phase decomposition**:
$$\arg\!\bigl(Z^\infty_{\ell m k n}(\mathcal{V})\bigr) \equiv \text{const} + \delta_{\ell m\omega,\pm}(\omega) + \phi^{\mathrm{src}}_{\ell m k n}(\mathcal{V}),$$
where the near-zone horizon-leakage phase $\phi^{\mathrm{src}}_{\ell m k n}$ satisfies the exact closed-form Kerr unitarity identity (taking modulus squared of $e^{i\phi^{\mathrm{src}}} - |R|e^{-i\phi^{\mathrm{src}}}$):
$$\sin^2\!\bigl(\phi^{\mathrm{src}}_{\ell m k n}\bigr) \equiv \frac{\bigl|1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|^2\bigr|\,\bigl|\mathcal{F}^{\mathcal H}_{\ell m k n}/\mathcal{F}^\infty_{\ell m k n}\bigr| - \bigl(1 - |R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|\bigr)^2}{4\,|R^{\mathrm{Kerr}}_{\ell m\omega,\pm}|}.$$
Suite 3D-i verifies this identity to `1.41e-10`–`9.10e-08` across Schwarzschild, retrograde Kerr, prograde superradiant Kerr (down to $r_0 = 3M$ at $a = 0.9$), eccentric equatorial Kerr, and generic eccentric-inclined Kerr!

This theorem resolves the Bondi-vs-Action evaluation cleanly and non-circularly:
1. Multiplying the action balance law by $\Omega^i$ and using $\Omega^i\vec{\partial}_{\mathcal V}\delta J_i^{\mathrm{Schott}} = \vec{\partial}_{\mathcal V}(\delta E^{\mathrm{Schott}}) - (\vec{\partial}_{\mathcal V}\Omega^i)\delta J_i^{\mathrm{Schott}}$ gives the exact Bondi-vs-Action Identity 2 (verified in Suite 1C to `rel = 1.84e-6`):
   $$\frac{1}{2}\mathcal{F}^{(2)\mathcal V}_{E,\mathrm{Bondi}} + (\vec{\partial}_{\mathcal V}\Omega^i)\,\delta J_i^{\mathrm{Schott}} = -\sum_{\vec k}\frac{\mathcal{F}^{(1)}_{E,\vec k}}{\omega_{\vec k}}\,\vec{\partial}_{\mathcal V}^{\mathrm{fixed}\,\omega}\arg(h_{\vec k}) = \frac{1}{4}\operatorname{Re}\bigl\langle S\big|\vec{\partial}_{\mathcal V}^{\mathrm{fixed}\,\omega}\psi\bigr\rangle - \frac{1}{4}\operatorname{Re}\bigl\langle\vec{\partial}_{\mathcal V} S\big|\psi\bigr\rangle.$$
2. **Why the along-orbit Schott approximation makes the circular residual tautological:** On any 1-parameter family such as circular equatorial Kerr orbits, approximating $\tau^{\infty,\mathrm{fix}}_{W,\ell m}$ by the along-orbit derivative $\tau^{\mathrm{along}}_{\ell m} := (\partial_{r_0}\arg Z^\infty_{\ell m})/(\partial_{r_0}\omega_m)$ causes $(\vec{\partial}_{\mathcal V}\Omega_\phi)\sum (m\mathcal{F}^{(1),\infty}_{E,\ell m}/\omega_m)\tau^{\mathrm{along}}_{\ell m} \equiv -\frac{1}{2}\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ to cancel identically—even if an arbitrary radius-dependent phase $\chi(r_0)$ is added to $Z^\infty_{\ell m}$ (confirmed in Suite 3D-iv: shift `= 0.000e+00`).
3. **Non-circular evaluation via the orbit-independent vacuum Kerr S-matrix delay $\tau^{\mathrm{WS}}_{\ell m\omega,\pm}$:** Because $\delta_{\ell m\omega,\pm}(\omega) = \frac{1}{2}\arg R^{\mathrm{Kerr}}_{\ell m\omega,\pm}$ depends **exclusively** on $(\ell, m, a, \omega)$ and equatorial parity $(-1)^{\ell+m+k}$ (with zero orbit or $Z^\infty$ dependence), $\partial_\omega^{\mathrm{fix}}\delta_{\ell m\omega,\pm} \equiv \partial_\omega\delta_{\ell m\omega,\pm} =: \tau^{\mathrm{WS}}_{\ell m\omega,\pm}$ and $\vec{\partial}_{\mathcal V}^{\mathrm{fixed}\,\omega}\delta_{\ell m\omega,\pm} \equiv 0$. Forming the orbit-independent vacuum S-matrix Schott term $\delta J_i^{\mathrm{Schott,WS},\infty} := \sum_{\vec k}\mathcal{F}^{(1),\infty}_{i,\vec k}\,\tau^{\mathrm{WS}}_{\vec k}$ yields the **non-circular Bondi-vs-Action residual**
   $$\mathcal{R}_{\mathrm{WS}} := \frac{1}{2}\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}} + (\vec{\partial}_{\mathcal V}\Omega^i)\,\delta J_i^{\mathrm{Schott,WS},\infty} = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{E,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\ell m k n},$$
   which shifts by the exact analytic amount $-\sum (\mathcal{F}^{(1),\infty}_{E,\vec k}/\omega_{\vec k})\,\vec{\partial}_{\mathcal V}\chi$ under arbitrary orbit-dependent phase injection $Z^\infty_{\vec k} \to e^{i\chi(\mathcal{V})}Z^\infty_{\vec k}$ (verified in Suite 3D-iv to `rel = 2.09e-11`) and directly measures the total horizon-leakage phase variation across every orbit in Tables A and B!
4. **Relationship between $\tau^{\mathrm{WS}}$, exact fixed-source $\tau^{\infty,\mathrm{fix}}_W$, and $\tau^{\mathrm{along}}$:** Writing $\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\vec k} = (\vec{\partial}_{\mathcal V}\omega_{\vec k})\,\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k} + \vec{\partial}_{\mathcal V}^{\mathrm{fixed}\,\omega}\phi^{\mathrm{src}}_{\vec k}$, the true fixed-source delay in our theorem is $\tau^{\infty,\mathrm{fix}}_{W,\vec k} = \tau^{\mathrm{WS}}_{\ell m\omega,\pm} + \partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$.
   - In **Schwarzschild** ($a = 0$), the gauge-invariant Regge–Wheeler and Zerilli master equations have purely real source weights $(c_\psi(r_0), c_{\psi'}(r_0))$ (`1006.4907`), allowing direct evaluation of $\tau^{\mathrm{fix}}_{\mathrm{RWZ}} := \partial_\omega^{\mathrm{fix}}\arg C^+_{\mathrm{RWZ}}(r_0, \omega)$ at fixed $r_0$ and fixed source weights. Suite 3D-ii verifies directly across $r_0 \in \{6, 10, 12.5, 20\}M$ for both $(2,2)$ and $(2,1)$ that $\tau^{\mathrm{fix}}_{\mathrm{RWZ}}$ lies **strictly between** $\tau^{\mathrm{WS}}$ and $\tau^{\mathrm{along}}$ (e.g., at $r_0 = 10M$ $(2,2)$: $\tau^{\mathrm{WS}} = -1.98018461$, $\tau^{\mathrm{fix}}_{\mathrm{RWZ}} = -1.98010624$, $\tau^{\mathrm{along}} = -1.97998110$; at $r_0 = 20M$ $(2,2)$: $|\tau^{\mathrm{fix}}_{\mathrm{RWZ}} - \tau^{\mathrm{WS}}| = 1.13\times 10^{-6} < |\tau^{\mathrm{along}} - \tau^{\mathrm{WS}}| = 3.49\times 10^{-6}$).
   - In **spinning Kerr** ($a \neq 0$), naive off-shell differentiation of the $s=-2$ Teukolsky source integral $Z^\infty_{\ell m}(\omega; \text{fixed } \mathcal{V})$ does *not* equal $\tau^{\infty,\mathrm{fix}}_W$, because off-shell $\nabla_\beta T^{\alpha\beta} \propto (\omega - \omega_{\vec k}) \neq 0$ fails to annihilate the complex pure-gauge part of the radiation-gauge operator $\mathcal{S}_4^\dagger\Phi^{\mathrm{in}}$; evaluating the exact horizon-leakage shift $\partial_\omega^{\mathrm{fix}}\phi^{\mathrm{src}}_{\vec k}$ in spinning Kerr requires solving the off-shell relaxed Lorenz-gauge metric perturbation equation $\delta E(\omega)[\bar{h}] = 8\pi T^{(1)}_{\vec k}$. Nevertheless, $\delta J_i^{\mathrm{Schott,WS},\infty}$ is rigorously orbit-independent and differs from $\delta J_i^{\mathrm{Schott,along},\infty}$ by only `8.24e-7` at $a=0, r_0=20M$, `8.56e-5`–`3.21e-3` across $r_0 = 10M$ ($a/M \in [0, 0.9]$, prograde and retrograde), and `1.98e-2` in the strong-field superradiant regime ($a=0.9, r_0=6M$), where $|\mathcal{R}_{\mathrm{WS}}/\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}| = 9.71\times 10^{-3}$ directly demonstrates that near-zone horizon-leakage / moving-source phase effects reach $\sim 1\%$ in strong-field rapidly spinning Kerr.

#### Analytic Generic Kerr Slow-Evolution Fluxes and Horizon Strain Conversion

At $\mathscr{I}^+$, $h^{(1)\infty}_{\ell m k n} = -\frac{2}{\omega_{\vec k}^2}Z^\infty_{\ell m k n}$ with $\partial_u(h^{(1)\infty}_{\vec k}e^{-i\vec k\cdot\mathring{\varphi}}) = (-i\omega_{\vec k} h^{(1)\infty}_{\vec k} + \varepsilon\vec{\partial}_{\mathcal V} h^{(1)\infty}_{\vec k})e^{-i\vec k\cdot\mathring{\varphi}}$ and $\partial_{\mathring{\varphi}^i} \to -i k_i$. Taking the torus average of $\operatorname{Re}[(\partial_u h)^*(\partial_{\mathring{\varphi}^i} h)]$ vs $|\partial_u h|^2$ yields
$$\mathcal{F}^{(2)\mathcal V,\infty}_i = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{i,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\arg\!\bigl(Z^\infty_{\ell m k n}\bigr), \qquad \mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}} = -2\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\infty}_{E,\ell m k n}}{\omega_{mkn}}\,\vec{\partial}_{\mathcal V}\arg\!\bigl(Z^\infty_{\ell m k n}\bigr) = 2\Omega^i\mathcal{F}^{(2)\mathcal V,\infty}_i.$$
At $\mathscr{H}^+$, the null generator is $\ell^\mu = \partial_v + \Omega_H\partial_\phi$ ($\ell^\mu\partial_\mu \to -i k_{H,mkn} + \varepsilon\vec{\partial}_{\mathcal V}$) while $\partial_v \to -i\omega_{mkn} + \varepsilon\vec{\partial}_{\mathcal V}$, giving
$$\mathcal{F}^{(2)\mathcal V,\mathcal H}_i = -\sum_{\ell m k n}\frac{\mathcal{F}^{(1),\mathcal H}_{i,\ell m k n}}{k_{H,mkn}}\,\vec{\partial}_{\mathcal V}\arg\!\bigl(h^{\mathcal H}_{\ell m k n}\bigr), \qquad \mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,\mathrm{HH}} = -\sum_{\ell m k n}\mathcal{F}^{(1),\mathcal H}_{E,\ell m k n}\left(\frac{1}{k_{H,mkn}} + \frac{1}{\omega_{mkn}}\right)\vec{\partial}_{\mathcal V}\arg\!\bigl(h^{\mathcal H}_{\ell m k n}\bigr),$$
valid uniformly across the superradiant threshold $k_{H,mkn} < 0$. Via IRG Hertz-potential reconstruction (`2305.19332`), $\zeta^4\psi_4 = \frac{1}{4}(\mathcal{L}^{\dagger 4}\bar\Phi - 12 M\partial_t\Phi)$, $\psi_0 = \frac{1}{4}\mathcal{D}_0^4\bar\Phi$, and the Hawking–Hartle equation $(-i k_H - 2\varepsilon_{\mathrm{TP}})\sigma^{\mathcal H} = \psi_{0,\mathrm{HH}}$ with $\sigma^{\mathcal H} = \frac{i}{2} k_H h^{\mathcal H}$, the factors $(-i k_H - 2\varepsilon_{\mathrm{TP}})(-i k_H)$ cancel identically, leaving
$$h^{\mathcal H}_{\ell m k n} \propto \frac{(4\varepsilon_{\mathrm{TP}} - i k_{H,mkn})(2\varepsilon_{\mathrm{TP}} - i k_{H,mkn})}{B_{\mathrm{TS}} + (-1)^{\ell+m+k}\,12 i M\omega_{mkn}}\,Z^{\mathcal H}_{\ell m k n}, \qquad B_{\mathrm{TS}} = \sqrt{|\mathcal{C}_{\mathrm{TS}}|^2 - 144 M^2\omega_{mkn}^2}.$$
Note that $\mathcal{F}^{(2)\mathcal V,\infty}_{E,L_z,Q}$ and $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,L_z,Q}$ are evaluated directly from total $\vec{\partial}_{\mathcal V}$ derivatives (with no Schott approximation beyond multipolar/harmonic truncation), whereas the subdominant horizon Schott term $\delta J_i^{\mathrm{Schott},\mathcal H}$ carries an $\mathcal{O}(1)$ near-zone phase in $R^{\mathrm{Up}}(r_p)$ when $|k_H|$ is large and requires the off-shell metric Green's function; accordingly, Tables A and B report both $\mathcal{F}^{(2)\mathcal V,\infty}$ and $\mathcal{F}^{(2)\mathcal V,\mathcal H}$ alongside the orbit-independent $\mathscr{I}^+$ vacuum S-matrix Schott term $\delta(E, L_z, Q)^{\mathrm{Schott,WS},\infty}$.

### 4. Summary of New Kerr 1PA Numerical Tables (Reproduced by `verify.py`)

#### Table A — Circular Equatorial Kerr 1PA Vacuum S-Matrix Schott Terms, Slow-Evolution Fluxes, and Non-Circular Bondi-vs-Action Residuals ($\ell \le 6$, canonical tortoise $u = t - r_*$, $b_0 = 2M/\sqrt{e}$)

| $a/M$ | $x$ | $r_0/M$ | $\mathcal{F}^{(1),\infty}_E$ | $\mathcal{F}^{(1),\mathcal H}_E$ | $\delta E^{\mathrm{Schott,WS},\infty}$ | Ratio to 4PN | $\vec{\partial}_{\mathcal V}\delta E^{\mathrm{Schott,WS},\infty}$ | $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ | $\mathcal{F}^{(2)\mathcal V,\infty}_{L_z}$ | $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,\mathrm{HH}}$ | $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{L_z}$ | $\frac{|\mathcal{R}_{\mathrm{WS}}|}{|\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}|}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.9$ | $-1$ | $10.0$ | $+7.9272\times 10^{-5}$ | $+5.5783\times 10^{-7}$ | $-1.5325\times 10^{-4}$ | $0.91762$ | $-3.0542\times 10^{-6}$ | $+2.6239\times 10^{-6}$ | $-4.0306\times 10^{-5}$ | $-1.1764\times 10^{-8}$ | $+3.1082\times 10^{-8}$ | $1.61\times 10^{-3}$ |
| $0.6$ | $-1$ | $10.0$ | $+7.2377\times 10^{-5}$ | $+2.2734\times 10^{-7}$ | $-1.4331\times 10^{-4}$ | $0.87914$ | $-1.6546\times 10^{-6}$ | $+1.4420\times 10^{-6}$ | $-2.2367\times 10^{-5}$ | $-1.6669\times 10^{-9}$ | $+7.2116\times 10^{-9}$ | $6.78\times 10^{-4}$ |
| $0.5$ | $-1$ | $10.0$ | $+7.0315\times 10^{-5}$ | $+1.6078\times 10^{-7}$ | $-1.4029\times 10^{-4}$ | $0.86760$ | $-1.4135\times 10^{-6}$ | $+1.2370\times 10^{-6}$ | $-1.9249\times 10^{-5}$ | $-6.8222\times 10^{-10}$ | $+3.4415\times 10^{-9}$ | $4.84\times 10^{-4}$ |
| $0.0$ | $+1$ | $10.0$ | $+6.1499\times 10^{-5}$ | $+1.2591\times 10^{-8}$ | $-1.2723\times 10^{-4}$ | $0.81884$ | $-7.7238\times 10^{-7}$ | $+6.8745\times 10^{-7}$ | $+1.0870\times 10^{-5}$ | $+1.3546\times 10^{-10}$ | $+2.1419\times 10^{-9}$ | $4.28\times 10^{-5}$ |
| $0.5$ | $+1$ | $10.0$ | $+5.4738\times 10^{-5}$ | $-3.5635\times 10^{-8}$ | $-1.1705\times 10^{-4}$ | $0.78363$ | $-5.0747\times 10^{-7}$ | $+4.5609\times 10^{-7}$ | $+7.3255\times 10^{-6}$ | $-5.6794\times 10^{-11}$ | $+7.9196\times 10^{-10}$ | $8.44\times 10^{-5}$ |
| $0.6$ | $+1$ | $10.0$ | $+5.3588\times 10^{-5}$ | $-5.0489\times 10^{-8}$ | $-1.1531\times 10^{-4}$ | $0.77808$ | $-4.7355\times 10^{-7}$ | $+4.2607\times 10^{-7}$ | $+6.8646\times 10^{-6}$ | $-4.5829\times 10^{-11}$ | $+4.3814\times 10^{-10}$ | $1.24\times 10^{-4}$ |
| $0.9$ | $+1$ | $10.0$ | $+5.0488\times 10^{-5}$ | $-1.2234\times 10^{-7}$ | $-1.1064\times 10^{-4}$ | $0.76420$ | $-3.9396\times 10^{-7}$ | $+3.5502\times 10^{-7}$ | $+5.7731\times 10^{-6}$ | $+9.9232\times 10^{-11}$ | $-3.9394\times 10^{-10}$ | $3.21\times 10^{-4}$ |
| $0.9$ | $+1$ | $6.0$ | $+5.6555\times 10^{-4}$ | $-4.1774\times 10^{-6}$ | $-1.8854\times 10^{-4}$ | $0.27537$ | $+1.0636\times 10^{-5}$ | $+4.2573\times 10^{-6}$ | $+3.3200\times 10^{-5}$ | $-1.3692\times 10^{-9}$ | $+7.3944\times 10^{-9}$ | $9.71\times 10^{-3}$ |
| $0.0$ | $+1$ | $20.0$ | $+1.8714\times 10^{-6}$ | $+1.6167\times 10^{-11}$ | $-8.2366\times 10^{-6}$ | $0.91371$ | $-2.9430\times 10^{-9}$ | $+2.0708\times 10^{-9}$ | $+9.2609\times 10^{-8}$ | $+9.9382\times 10^{-15}$ | $+4.4445\times 10^{-13}$ | $4.12\times 10^{-7}$ |

*(The $(a=0.6, r_0=10M, x=\pm 1)$ 0PA totals match Table I of `2612.31488` to relative error $6.80\times 10^{-5}$ prograde and $1.08\times 10^{-4}$ retrograde at $\ell\le 6$. The along-orbit approximation $\delta E^{\mathrm{Schott,along},\infty}$ is printed alongside $\delta E^{\mathrm{Schott,WS},\infty}$ in `verify.py` below, differing by $8.24\times 10^{-7}$ at $a=0, r_0=20M$, $8.56\times 10^{-5}$ to $3.21\times 10^{-3}$ across $r_0=10M$, and $1.98\times 10^{-2}$ at $a=0.9, r_0=6M$. Note the superradiant sign reversal $\mathcal{F}^{(1),\mathcal H}_E < 0$ for prograde Kerr $a > 0$, the $7.4\times$ retrograde enhancement of $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ at $r_0=10M$, and the strong-field sign flip of $\vec{\partial}_{\mathcal V}\delta E^{\mathrm{Schott,WS},\infty}$ to $+1.0636\times 10^{-5}$ at $a=0.9, r_0=6M$.)*

#### Table B — Eccentric, Inclined Spherical, and Generic Eccentric-Inclined Kerr 1PA Fluxes, Vacuum S-Matrix Schott Terms, and Non-Circular Residuals (Including Non-Killing Carter Constant $Q$)

| Orbit $(a, p, e, x)$ | Truncation | $\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}$ | $\mathcal{F}^{(2)\mathcal V,\infty}_{L_z}$ | $\mathcal{F}^{(2)\mathcal V,\infty}_{Q}$ | $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{E,\mathrm{HH}}$ | $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{L_z}$ | $\mathcal{F}^{(2)\mathcal V,\mathcal H}_{Q}$ | $\delta E^{\mathrm{Schott,WS},\infty}$ | $\delta L_z^{\mathrm{Schott,WS},\infty}$ | $\delta Q^{\mathrm{Schott,WS},\infty}$ | $\frac{|\mathcal{R}_{\mathrm{WS}}|}{|\mathcal{F}^{(2)\mathcal V,\infty}_{E,\mathrm{Bondi}}|}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: Ecc. Schw. $(0.0, 10, 0.2, 1.0)$ | $\ell\le 5, |n|\le 5$ | $+7.0376\times 10^{-7}$ | $+1.1019\times 10^{-5}$ | $0$ | $+2.2079\times 10^{-10}$ | $+2.9034\times 10^{-9}$ | $0$ | $-1.2176\times 10^{-4}$ | $-3.7443\times 10^{-3}$ | $0$ | $1.05\times 10^{-4}$ |
| B2: Ecc. Eq. Kerr $(0.5, 8, 0.2, 1.0)$ | $\ell\le 5, |n|\le 5$ | $+2.1025\times 10^{-6}$ | $+2.5063\times 10^{-5}$ | $0$ | $-5.6541\times 10^{-10}$ | $+2.2288\times 10^{-8}$ | $0$ | $-1.8894\times 10^{-4}$ | $-4.4491\times 10^{-3}$ | $0$ | $3.80\times 10^{-4}$ |
| B3: Incl. Sph. Kerr $(0.6, 8, 0.0, 0.6)$ | $\ell\le 5, |k|\le 5$ | $+2.5104\times 10^{-6}$ | $+1.8531\times 10^{-5}$ | $+1.1984\times 10^{-4}$ | $-1.6192\times 10^{-10}$ | $+7.7730\times 10^{-9}$ | $+5.6732\times 10^{-8}$ | $-2.2242\times 10^{-4}$ | $-3.2456\times 10^{-3}$ | $-2.1404\times 10^{-2}$ | $1.73\times 10^{-4}$ |
| B4: Generic Kerr $(0.6, 8, 0.1, 0.9)$ | $\ell\le 4, |n|+|k|\le 3$ | $+2.0662\times 10^{-6}$ | $+2.1976\times 10^{-5}$ | $+2.8490\times 10^{-5}$ | $-5.8152\times 10^{-10}$ | $+9.5823\times 10^{-9}$ | $+1.5258\times 10^{-8}$ | $-2.0834\times 10^{-4}$ | $-4.4080\times 10^{-3}$ | $-5.7866\times 10^{-3}$ | $3.67\times 10^{-4}$ |

*(All 0PA benchmarks for B2, B3, B4 agree with `2612.31488` Table I within truncation error: `1.69e-3` for B2, `1.06e-3` for B3, `5.85e-3` for B4; Hamilton Jacobian $|\partial E/\partial\mathring{J}_i - \Omega^i| \le 3.6\times 10^{-10}$ across all four orbits; canonical action components $\mathcal{F}^{(2)\mathcal V}_{J_r, J_\theta}$ and $\delta J_{r,\theta}^{\mathrm{Schott,WS},\infty}$ are printed verbatim in `## Verification` below.)*

## Verification

The self-contained script `verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; no network access; zero warnings under `python3 -W error`) independently executes and asserts all four verification suites:

- **Suite 1:** Demonstrates both errors in `2507.08081` (Eqs. (155)/(308)/(320) and Eq. (171)), verifies corrected Sector A2 flux balance to `2.2737e-13` with $\Omega_H = 0.22$, verifies the hyperboloidal Wigner–Smith–Schott identity with a moving complex source and superradiant horizon mode $k_H = -0.6 < 0$ (`rel = 2.19e-5`), verifies Bondi-vs-Action Identity 2 (`rel = 1.84e-6`), and verifies $h^{\mathrm{adv}} + 2h^{\mathrm{rad}} \equiv h^{\mathrm{ret}}$ (`2.22e-16`).
- **Suite 2:** Implements the 4D densitized Einstein tensor $\mathfrak{G}^{\alpha\beta}$ and Lee–Wald current $\omega^\mu_{\mathrm{LW}}$ directly, verifies the 4D covariant cubic Lee–Wald identity (`rel = 4.617e-10`), verifies the Musaeus–Pound–Upton (`2609.10521` Eqs. (35), (52)–(53)) Lorenz-gauge singular fields $h^{\mathrm{SR}}, h^{\mathrm{SS}}$ (`7.5e-10`, Lorenz divergence `2.75e-10`), verifies 11–13 digit worldtube cancellation of both $\mathcal{O}(1/\epsilon)$ $h^{\mathrm{SS}}$ (`+4.676e-11`) and $\mathcal{O}(\epsilon^0)$ $T_{Q,\mathrm{dens}}$ asymmetry (`+3.205e-13`), and verifies $\operatorname{Tr}(\gamma\sigma\tau) \equiv 0$ (`4.44e-16`).
- **Suite 3:**
  - *3A:* Verifies generic Kerr geodesic identities (`4.32e-12`, `7.11e-15`), Hamilton's $\partial E/\partial\mathring{J}_i = \Omega^i$ (`5.86e-10`), SWSH ODE residual (`1.78e-15`), Teukolsky Wronskian (`3.23e-9`), and generic Kerr conjugation symmetry (`1.88e-13`).
  - *3B:* Verifies weak-field convergence of pure-$\omega$ vacuum $\tau^{\mathrm{WS}}$ to Trestini (`2504.13245` Eq. (40a)) 4PN Schott, exact slicing covariance (`1.03e-24`), and exact 5.5PN Fujita–Iyer (`1005.2266` Eq. (4.3a)) coefficient $+\frac{428}{105}\pi = +12.80573\,M$ (`rel = 1.53e-3` at $r_0=400M$).
  - *3C:* Independently verifies circular Schwarzschild $\mathcal{F}^{(2)\mathcal V}_{(2,1),(2,2)}$ (`2609.08995` Eq. (212)) across $r_0 \in \{10, 12.5, 20, 50, 100\}M$ against (i) an independent Regge–Wheeler/Zerilli solver (`1006.4907`, including $\ell\le 6$ total $F_\Omega^{(0)}$, agreeing to `4.48e-9`–`2.76e-7`) and (ii) the published analytic Fujita–Iyer 5.5PN waveforms (`1005.2266`) + Warburton et al. 4.5PN test-mass flux (`2407.00366`) (converging smoothly as $\mathcal{O}(y^5)$ to `-3.62e-8` / `-2.96e-7` at $100M$), plus Trestini (`2504.13245` Eq. (51)) at leading 4PN.
  - *3D:* Verifies the exact Kerr S-matrix phase identity across 8 Kerr orbits (`1.41e-10`–`9.10e-08`), verifies exact fixed-source RW/Zerilli $\tau^{\mathrm{fix}}_{\mathrm{RWZ}}$ lies strictly between $\tau^{\mathrm{WS}}$ and $\tau^{\mathrm{along}}$ on circular Schwarzschild ($r_0 \in \{6, 10, 12.5, 20\}M$), verifies eccentric Schwarzschild RW/Zerilli $\tau^{\mathrm{WS}}$ vs Teukolsky $\tau_p$ (`2.56e-7`–`5.35e-4`), and proves strict non-circularity of $\mathcal{R}_{\mathrm{WS}}$ via arbitrary radius-dependent phase injection on $(a=0.9, r_0=6M)$ (`rel = 2.09e-11`, vs `0.000e+00` tautological invariance of the old along-orbit residual).
- **Suite 4:** Reproduces all entries of Tables A and B, validating 0PA totals against `2612.31488` Table I across all five orbital classes, computing orbit-independent vacuum Kerr S-matrix Schott terms $\delta(E, L_z, Q)^{\mathrm{Schott,WS},\infty}$ (and comparing with along-orbit $\delta E^{\mathrm{Schott,along},\infty}$ in Table A), and asserting exact agreement of the non-circular residual $\mathcal{R}_{\mathrm{WS}}$ with $-\sum(\mathcal{F}^{(1),\infty}_{E,\vec k}/\omega_{\vec k})\vec{\partial}_{\mathcal V}\phi^{\mathrm{src}}_{\vec k}$ (`4.06e-11`–`1.67e-6` in Table A, `6.46e-6`–`2.95e-4` in Table B).

Verbatim output of running `cd /tmp && python3 -W error /workspace/submission/PC-000033/verify.py` (exit code `0`, runtime `186.43s`):

```text
PC-000033 Verification Suite (Revision 1) — Generic Kerr 1PA Action Balance & Fluxes

==============================================================================
SUITE 1: 2507.08081 CORRECTIONS, 1PA ACTION BALANCE & WIGNER-SMITH-SCHOTT
==============================================================================

[1A] 2507.08081 Error #1 (Eqs. 155/308/320) — Sector A2 Orbit Shift (Omega_H=0.22):
  2507.08081 Eq. (308) residual (omitting Delta K): max|res| = 5.1135e+01, |Om.res| = 7.4184e+01
  Corrected K_i^corr   residual (exact unprimed):   max|res| = 2.2737e-13, |Om.res| = 2.1657e-13

[1B] 2507.08081 Error #2 (Eq. 171) — 2D Stationary-Phase Coefficients:
  Exact O(eps) integral derivative:            +0.0000000000+1.9850000000j
  Corrected (+i/2, +i) prediction:             +0.0000000000+1.9850000000j  (err=1.61e-11)
  Published (-i, -2i) in 2507.08081 Eq. (171): +0.0000000000-3.9700000000j  (err=5.95e+00)

[1C] Hyperboloidal Wigner-Smith-Schott (Superradiant k_H = -0.6 < 0) & Identity 2:
  Superradiant horizon flux F1_J^- = -7.663884e-04 (< 0!), F1_J^+ = +7.908412e-01
  J_field - <J1> = +9.7931765404e-01 vs F1_J*tau_W = +9.7929615880e-01 (rel=2.19e-05)
  Bondi-vs-Action Identity 2: LHS=-6.0068877849e-01 vs RHS=-6.0068988222e-01 (rel=1.84e-06)
  Retarded-only cubic horizon identity |h^adv + 2 h^rad - h^ret| = 2.22e-16
  --> SUITE 1 PASSED!

==============================================================================
SUITE 2: EXACT 4D GR WORLDTUBE CANCELLATION (2609.10521) & HORIZON CUBIC
==============================================================================

[2A] Exact 4D covariant cubic Lee-Wald identity residual: rel = 4.617e-10

[2B] Exact 4D Lorenz-gauge singular fields h^SR and h^SS (2609.10521):
  |dGfrak[h^SR] + 2 d2Gfrak[H, h^S1]| = 7.506e-10  (Lorenz |div hbar^SR| = 2.750e-10)
  |dGfrak[h^SS] + d2Gfrak[h^S1, h^S1]|= 6.556e-10
  O(1/R) cancellation: W_hSS=+1.200667447278, W_cub_SS=-1.200667447231, SUM=+4.676e-11
  O(R^0) cancellation: W_hSR_asym=-0.037954629020 (exact -asym=-0.037954629020),
                       W_cub_SR  =+0.037954629020, TOTAL=+3.205e-13

[2C] Exact 2D horizon traceless cubic identity max|Tr(gamma*sigma*tau)| = 4.44e-16
  --> SUITE 2 PASSED!

==============================================================================
SUITE 3: BENCHMARKS VS TRESTINI, FUJITA-IYER 5.5PN, RW/ZERILLI & KERR S-MATRIX
==============================================================================

[3A] Generic Kerr Geodesic, SWSH & Teukolsky Self-Checks:
  Geodesic R/Theta err = (4.32e-12, 7.11e-15), Hamilton |dE/dJ - Om| = 5.86e-10
  SWSH (-2,2,2,c=0.45) ODE residual = 1.78e-15, Wronskian err = 3.23e-09
  Generic Kerr conjugation symmetry |Z(-m,-n,-k)/Z^* - (-1)^(l+k)| = 1.88e-13

[3B] Weak-Field Convergence to Trestini 4PN Schott (2504.13245 Eq. 40a) & Fujita-Iyer 5.5PN (12.80573):
    r0/M | Teukolsky dE_Schott^(2,2) |     Trestini 4PN |    Rel(dE) | tau_WS (Kerr) | tau_W (1.5PN) | d(tau)/y^(3/2)
    20.0 | -7.628716526726e-06     | -9.0144314817e-06 | -1.537e-01 |   -4.35917687 |   -4.50721574 |      +13.24100
    50.0 | -1.378895018847e-07     | -1.4860468094e-07 | -7.211e-02 |   -7.21956679 |   -7.25608794 |      +12.91217
   100.0 | -5.736711406174e-09     | -5.9747388660e-09 | -3.984e-02 |   -9.32268693 |   -9.33552948 |      +12.84255
   200.0 | -2.234080766309e-10     | -2.2829942040e-10 | -2.143e-02 |  -11.41044206 |  -11.41497102 |      +12.80984
   400.0 | -8.338878076083e-12     | -8.4340078509e-12 | -1.128e-02 |  -13.49281429 |  -13.49441256 |      +12.78614
  Slicing covariance check (b0 -> b0*e^(c/2)): |Delta E_Schott - c*F1_E| = 1.03e-24
  5.5PN coefficient at r0=400M: +12.78614 vs exact (428/105)*pi = +12.80573 (rel=1.53e-03)

[3C] Independent Verification of 2609.08995 Eq. (212) F^(2)V_lm (single m>0):
     Comparators: (i) Independent RW/Zerilli solver (1006.4907), (ii) Published FI 5.5PN (1005.2266 + 2407.00366)
  r0= 10.0M (2,1): Teuk=+2.14068280e-09 | RWZ=+2.14068286e-09 (rel=3.11e-08) | FI-5.5PN=+2.16150701e-09 (rel=-9.63e-03)
  r0= 10.0M (2,2): Teuk=+2.87210352e-07 | RWZ=+2.87210356e-07 (rel=1.39e-08) | FI-5.5PN=+2.90511437e-07 (rel=-1.14e-02)
  r0= 12.5M (2,1): Teuk=+2.22775835e-10 | RWZ=+2.22775839e-10 (rel=1.74e-08) | FI-5.5PN=+2.23564039e-10 (rel=-3.53e-03)
  r0= 12.5M (2,2): Teuk=+4.66614135e-08 | RWZ=+4.66614128e-08 (rel=1.54e-08) | FI-5.5PN=+4.68444812e-08 (rel=-3.91e-03)
  r0= 20.0M (2,1): Teuk=+2.22691153e-12 | RWZ=+2.22691152e-12 (rel=4.48e-09) | FI-5.5PN=+2.22777182e-12 (rel=-3.86e-04)
  r0= 20.0M (2,2): Teuk=+9.58990998e-10 | RWZ=+9.58990980e-10 (rel=1.85e-08) | FI-5.5PN=+9.59387962e-10 (rel=-4.14e-04)
  r0= 50.0M (2,1): Teuk=+3.14341066e-16 | RWZ=+3.14341080e-16 (rel=4.63e-08) | FI-5.5PN=+3.14342447e-16 (rel=-4.39e-06)
  r0= 50.0M (2,2): Teuk=+4.20370237e-13 | RWZ=+4.20370234e-13 (rel=7.22e-09) | FI-5.5PN=+4.20372214e-13 (rel=-4.70e-06)
  r0=100.0M (2,1): Teuk=+3.76982173e-19 | RWZ=+3.76982193e-19 (rel=5.43e-08) | FI-5.5PN=+3.76982187e-19 (rel=-3.62e-08)
  r0=100.0M (2,2): Teuk=+1.09112237e-15 | RWZ=+1.09112267e-15 (rel=2.76e-07) | FI-5.5PN=+1.09112269e-15 (rel=-2.96e-07)
  Trestini 4PN Eq. (51) at r0=100M: F2V_(2,2)=+1.09112253e-15 vs Eq.(51)=+1.14714986e-15 (rel=-4.884e-02, O(y) 1PN remainder)

[3D-i] Exact Kerr S-Matrix Phase Decomposition Identity across Spin, Eccentricity & Inclination:
       sin^2(phi_src) == (|1 - |R_Kerr|^2| * |F_H/F_inf| - (1 - |R_Kerr|)^2) / (4 |R_Kerr|)
  a=0.0 p=10.0 e=0.0 x=+1.0 (2,2,0,0): |phi_src|=2.579498e-06 vs exact=2.579498e-06 (rel=2.82e-08)
  a=0.0 p= 6.0 e=0.0 x=+1.0 (2,2,0,0): |phi_src|=1.680500e-04 vs exact=1.680500e-04 (rel=1.41e-10)
  a=0.9 p=10.0 e=0.0 x=-1.0 (2,2,0,0): |phi_src|=1.085796e-04 vs exact=1.085796e-04 (rel=2.75e-08)
  a=0.9 p=10.0 e=0.0 x=+1.0 (2,2,0,0): |phi_src|=3.007266e-05 vs exact=3.007267e-05 (rel=9.10e-08)
  a=0.9 p= 6.0 e=0.0 x=+1.0 (2,2,0,0): |phi_src|=3.231500e-04 vs exact=3.231500e-04 (rel=8.70e-09)
  a=0.9 p= 3.0 e=0.0 x=+1.0 (2,2,0,0): |phi_src|=6.149020e-03 vs exact=6.149020e-03 (rel=6.70e-10)
  a=0.5 p= 8.0 e=0.2 x=+1.0 (2,2,1,0): |phi_src|=4.446262e-05 vs exact=4.446262e-05 (rel=2.35e-08)
  a=0.6 p= 8.0 e=0.1 x=+0.9 (2,2,0,1): |phi_src|=7.370028e-04 vs exact=7.370028e-04 (rel=1.36e-08)

[3D-ii] Exact Fixed-Source RW/Zerilli tau_fix vs Vacuum tau_WS vs Along-Orbit tau_along (Schwarzschild):
  r0= 6.0M (2,2): tau_WS=+0.21627373 | tau_fix(RWZ)=+0.22032248 | tau_along=+0.22379106 | |fix-WS|=4.05e-03 < |al-WS|=7.52e-03
  r0=10.0M (2,2): tau_WS=-1.98018461 | tau_fix(RWZ)=-1.98010624 | tau_along=-1.97998110 | |fix-WS|=7.84e-05 < |al-WS|=2.04e-04
  r0=10.0M (2,1): tau_WS=-4.10154084 | tau_fix(RWZ)=-4.10159208 | tau_along=-4.10176564 | |fix-WS|=5.12e-05 < |al-WS|=2.25e-04
  r0=12.5M (2,2): tau_WS=-2.78649826 | tau_fix(RWZ)=-2.78647997 | tau_along=-2.78644547 | |fix-WS|=1.83e-05 < |al-WS|=5.28e-05
  r0=20.0M (2,2): tau_WS=-4.35917701 | tau_fix(RWZ)=-4.35917587 | tau_along=-4.35917352 | |fix-WS|=1.13e-06 < |al-WS|=3.49e-06

[3D-iii] Eccentric Schwarzschild (p=10, e=0.2): Exact RW/Zerilli tau_WS vs Teukolsky tau_p:
  (2,2,+0) [even]: tau_WS(RW/Z)=-2.08548828 | tau_p(Teuk)=-2.08531946 | diff=+1.69e-04
  (2,2,+1) [even]: tau_WS(RW/Z)=-1.38269920 | tau_p(Teuk)=-1.38216410 | diff=+5.35e-04
  (2,1,+0) [odd ]: tau_WS(RW/Z)=-4.19557558 | tau_p(Teuk)=-4.19578648 | diff=-2.11e-04
  (3,3,+0) [even]: tau_WS(RW/Z)=-2.71587472 | tau_p(Teuk)=-2.71587446 | diff=+2.56e-07

[3D-iv] Non-Circularity Proof (Arbitrary Radius-Dependent Phase Injection Z -> e^{i*chi(r)} Z on a=0.9, r0=6M):
  Pure-omega tau_WS vs vacuum stencil: -0.18542043 vs -0.18542034 (rel=5.19e-07)
  Old along-orbit residual: unperturbed=+0.000e+00, perturbed=+0.000e+00, |shift|=0.000e+00 (TAUTOLOGICAL!)
  New vacuum-WS residual:   unperturbed=+4.119726e-08, perturbed=-1.938799e-07
    Observed shift=-2.350772e-07 vs analytic -F1*dV(chi)/om=-2.350772e-07 (rel=2.09e-11)
  --> SUITE 3 PASSED!

==============================================================================
SUITE 4: KERR 1PA TABLES A & B (VACUUM KERR S-MATRIX SCHOTT & NON-CIRCULAR R_WS)
==============================================================================

--- TABLE A: Circular Equatorial Kerr 1PA Schott & Slow-Evolution Fluxes (l<=6) ---

[a=0.9, x=-1, r0=10.0M] (6.6s, ham=1.0e-10, flux=3.2e-09):
  0PA:         F1_E^inf=+7.92719423e-05, F1_E^H=+5.57832641e-07, pdot=-5.56266242e-02
  Schott(WS):  dE^inf=-1.53247941e-04 (4PN=-1.67005901e-04, ratio=0.91762), d_V(dE)=-3.05418315e-06
  Schott(al):  dE^inf=-1.52756062e-04 (|al-WS|/|WS|=3.21e-03), d_V(dE)=-3.02437949e-06
  1PA F2V(inf): E_Bondi=+2.62386781e-06, Lz=-4.03062523e-05
  1PA F2V(H+):  E_HH   =-1.17643210e-08, Lz=+3.10820217e-08
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 1.61e-03 (id_err vs -sum F1*dV(phi_src)/om = 2.18e-10)

[a=0.6, x=-1, r0=10.0M] (6.0s, ham=6.7e-11, flux=2.1e-09) [2612.31488 rel_E=1.08e-04, rel_L=1.08e-04]:
  0PA:         F1_E^inf=+7.23774639e-05, F1_E^H=+2.27336153e-07, pdot=-3.29483674e-02
  Schott(WS):  dE^inf=-1.43307613e-04 (4PN=-1.63008880e-04, ratio=0.87914), d_V(dE)=-1.65455680e-06
  Schott(al):  dE^inf=-1.43113514e-04 (|al-WS|/|WS|=1.35e-03), d_V(dE)=-1.64764630e-06
  1PA F2V(inf): E_Bondi=+1.44196638e-06, Lz=-2.23669004e-05
  1PA F2V(H+):  E_HH   =-1.66685083e-09, Lz=+7.21157652e-09
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 6.78e-04 (id_err vs -sum F1*dV(phi_src)/om = 9.52e-10)

[a=0.5, x=-1, r0=10.0M] (6.0s, ham=6.6e-11, flux=2.0e-09):
  0PA:         F1_E^inf=+7.03147274e-05, F1_E^H=+1.60784101e-07, pdot=-2.89537311e-02
  Schott(WS):  dE^inf=-1.40294696e-04 (4PN=-1.61703958e-04, ratio=0.86760), d_V(dE)=-1.41349530e-06
  Schott(al):  dE^inf=-1.40159086e-04 (|al-WS|/|WS|=9.67e-04), d_V(dE)=-1.40926004e-06
  1PA F2V(inf): E_Bondi=+1.23699719e-06, Lz=-1.92493936e-05
  1PA F2V(H+):  E_HH   =-6.82222678e-10, Lz=+3.44146340e-09
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 4.84e-04 (id_err vs -sum F1*dV(phi_src)/om = 3.72e-09)

[a=0.0, x=+1, r0=10.0M] (5.9s, ham=5.6e-11, flux=1.8e-09):
  0PA:         F1_E^inf=+6.14985616e-05, F1_E^H=+1.25912943e-08, pdot=-1.80123730e-02
  Schott(WS):  dE^inf=-1.27229178e-04 (4PN=-1.55377549e-04, ratio=0.81884), d_V(dE)=-7.72375991e-07
  Schott(al):  dE^inf=-1.27218281e-04 (|al-WS|/|WS|=8.56e-05), d_V(dE)=-7.72159071e-07
  1PA F2V(inf): E_Bondi=+6.87450940e-07, Lz=+1.08695538e-05
  1PA F2V(H+):  E_HH   =+1.35464849e-10, Lz=+2.14188733e-09
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 4.28e-05 (id_err vs -sum F1*dV(phi_src)/om = 2.98e-08)

[a=0.5, x=+1, r0=10.0M] (6.0s, ham=5.5e-11, flux=1.8e-09):
  0PA:         F1_E^inf=+5.47378072e-05, F1_E^H=-3.56352559e-08, pdot=-1.31918430e-02
  Schott(WS):  dE^inf=-1.17049056e-04 (4PN=-1.49367001e-04, ratio=0.78363), d_V(dE)=-5.07474689e-07
  Schott(al):  dE^inf=-1.17068822e-04 (|al-WS|/|WS|=1.69e-04), d_V(dE)=-5.07682858e-07
  1PA F2V(inf): E_Bondi=+4.56094567e-07, Lz=+7.32551195e-06
  1PA F2V(H+):  E_HH   =-5.67943416e-11, Lz=+7.91961893e-10
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 8.44e-05 (id_err vs -sum F1*dV(phi_src)/om = 1.94e-08)

[a=0.6, x=+1, r0=10.0M] (6.0s, ham=3.1e-12, flux=9.9e-11) [2612.31488 rel_E=6.80e-05, rel_L=6.80e-05]:
  0PA:         F1_E^inf=+5.35883877e-05, F1_E^H=-5.04885405e-08, pdot=-1.25470224e-02
  Schott(WS):  dE^inf=-1.15312341e-04 (4PN=-1.48201129e-04, ratio=0.77808), d_V(dE)=-4.73547176e-07
  Schott(al):  dE^inf=-1.15340857e-04 (|al-WS|/|WS|=2.47e-04), d_V(dE)=-4.73832912e-07
  1PA F2V(inf): E_Bondi=+4.26071162e-07, Lz=+6.86459794e-06
  1PA F2V(H+):  E_HH   =-4.58286701e-11, Lz=+4.38137758e-10
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 1.24e-04 (id_err vs -sum F1*dV(phi_src)/om = 9.96e-09)

[a=0.9, x=+1, r0=10.0M] (15.1s, ham=1.4e-11, flux=4.7e-10):
  0PA:         F1_E^inf=+5.04877927e-05, F1_E^H=-1.22336597e-07, pdot=-1.09937236e-02
  Schott(WS):  dE^inf=-1.10635520e-04 (4PN=-1.44773388e-04, ratio=0.76420), d_V(dE)=-3.93957535e-07
  Schott(al):  dE^inf=-1.10706647e-04 (|al-WS|/|WS|=6.43e-04), d_V(dE)=-3.94580028e-07
  1PA F2V(inf): E_Bondi=+3.55019452e-07, Lz=+5.77310916e-06
  1PA F2V(H+):  E_HH   =+9.92320935e-11, Lz=-3.93935819e-10
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 3.21e-04 (id_err vs -sum F1*dV(phi_src)/om = 2.01e-09)

[a=0.9, x=+1, r0= 6.0M] (6.5s, ham=1.2e-11, flux=1.9e-10):
  0PA:         F1_E^inf=+5.65548264e-04, F1_E^H=-4.17736300e-06, pdot=-4.69940557e-02
  Schott(WS):  dE^inf=-1.88544553e-04 (4PN=-6.84687033e-04, ratio=0.27537), d_V(dE)=+1.06362191e-05
  Schott(al):  dE^inf=-1.92278476e-04 (|al-WS|/|WS|=1.98e-02), d_V(dE)=+1.04160275e-05
  1PA F2V(inf): E_Bondi=+4.25726927e-06, Lz=+3.32001834e-05
  1PA F2V(H+):  E_HH   =-1.36917459e-09, Lz=+7.39438036e-09
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 9.71e-03 (id_err vs -sum F1*dV(phi_src)/om = 4.06e-11)

[a=0.0, x=+1, r0=20.0M] (6.5s, ham=2.8e-11, flux=2.5e-09):
  0PA:         F1_E^inf=+1.87144914e-06, F1_E^H=+1.61665965e-11, pdot=-1.67610844e-03
  Schott(WS):  dE^inf=-8.23655933e-06 (4PN=-9.01443148e-06, ratio=0.91371), d_V(dE)=-2.94301788e-09
  Schott(al):  dE^inf=-8.23655255e-06 (|al-WS|/|WS|=8.24e-07), d_V(dE)=-2.94302656e-09
  1PA F2V(inf): E_Bondi=+2.07080329e-09, Lz=+9.26091383e-08
  1PA F2V(H+):  E_HH   =+9.93815993e-15, Lz=+4.44448024e-13
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 4.12e-07 (id_err vs -sum F1*dV(phi_src)/om = 1.67e-06)

--- TABLE B: Eccentric, Inclined Spherical & GENERIC Kerr 1PA Fluxes (E, Lz, Q) ---

[B1: Ecc Schwarzschild: a=0.0, p=10.0, e=0.2, x=1.0] (19.4s, 80/174 active, ham=2.6e-11):
  0PA vel:       pdot=-1.792886e-02, edot=-5.359178e-04, xdot=+0.000000e+00
  0PA (inf):     E=+6.794778e-05, Lz=+1.971555e-03, Q=+0.000000e+00 | Jr=+4.280176e-04, Jth=+0.000000e+00
  0PA (H+):      E=+2.467778e-08, Lz=+6.113138e-07, Q=+0.000000e+00 | Jr=+3.213555e-07, Jth=+0.000000e+00
  1PA F2V (inf): E_B=+7.037640e-07, Lz=+1.101877e-05, Q=+0.000000e+00 | Jr=+9.355642e-07, Jth=+0.000000e+00
  1PA F2V (H+):  E_H=+2.207891e-10, Lz=+2.903363e-09, Q=+0.000000e+00 | Jr=+1.170345e-09, Jth=+0.000000e+00
  Schott (WS):   E=-1.217619e-04, Lz=-3.744254e-03, Q=+0.000000e+00 | Jr=-4.323703e-04, Jth=+0.000000e+00
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 1.05e-04 (id_err=2.62e-05)

[B2: Ecc Equat Kerr: a=0.5, p=8.0, e=0.2, x=1.0] (18.8s, 76/174 active, ham=3.5e-11) [2612.31488 rel_E=1.69e-03, rel_L=1.49e-03]:
  0PA vel:       pdot=-2.752673e-02, edot=-1.070838e-03, xdot=+0.000000e+00
  0PA (inf):     E=+1.801940e-04, Lz=+3.839748e-03, Q=+0.000000e+00 | Jr=+7.911804e-04, Jth=+0.000000e+00
  0PA (H+):      E=-2.062165e-07, Lz=-4.251819e-06, Q=+0.000000e+00 | Jr=-1.126941e-06, Jth=+0.000000e+00
  1PA F2V (inf): E_B=+2.102525e-06, Lz=+2.506344e-05, Q=+0.000000e+00 | Jr=+4.760261e-07, Jth=+0.000000e+00
  1PA F2V (H+):  E_H=-5.654066e-10, Lz=+2.228845e-08, Q=+0.000000e+00 | Jr=+1.076108e-08, Jth=+0.000000e+00
  Schott (WS):   E=-1.889401e-04, Lz=-4.449141e-03, Q=+0.000000e+00 | Jr=-1.717560e-04, Jth=+0.000000e+00
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 3.80e-04 (id_err=6.73e-06)

[B3: Incl Spher Kerr: a=0.6, p=8.0, e=0.0, x=0.6] (23.3s, 105/174 active, ham=3.6e-10) [2612.31488 rel_E=1.06e-03, rel_L=9.88e-04]:
  0PA vel:       pdot=-3.065765e-02, edot=+0.000000e+00, xdot=-4.047591e-05
  0PA (inf):     E=+1.698785e-04, Lz=+2.493038e-03, Q=+1.628575e-02 | Jr=+0.000000e+00, Jth=+1.418359e-03
  0PA (H+):      E=-1.464110e-07, Lz=-6.807553e-06, Q=+6.444853e-06 | Jr=+0.000000e+00, Jth=+3.669538e-06
  1PA F2V (inf): E_B=+2.510366e-06, Lz=+1.853118e-05, Q=+1.198434e-04 | Jr=+0.000000e+00, Jth=+1.036346e-05
  1PA F2V (H+):  E_H=-1.619156e-10, Lz=+7.773033e-09, Q=+5.673246e-08 | Jr=+0.000000e+00, Jth=+5.304496e-09
  Schott (WS):   E=-2.224180e-04, Lz=-3.245557e-03, Q=-2.140396e-02 | Jr=+0.000000e+00, Jth=-1.876471e-03
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 1.73e-04 (id_err=2.95e-04)

[B4: GENERIC Kerr: a=0.6, p=8.0, e=0.1, x=0.9] (39.5s, 144/261 active, ham=1.9e-11) [2612.31488 rel_E=5.85e-03, rel_L=5.37e-03]:
  0PA vel:       pdot=-2.643715e-02, edot=-5.203329e-04, xdot=-1.153736e-05
  0PA (inf):     E=+1.648389e-04, Lz=+3.407883e-03, Q=+4.436780e-03 | Jr=+1.844187e-04, Jth=+3.327275e-04
  0PA (H+):      E=-2.325457e-07, Lz=-5.840969e-06, Q=+6.581115e-07 | Jr=-3.572999e-07, Jth=+6.805137e-07
  1PA F2V (inf): E_B=+2.066176e-06, Lz=+2.197603e-05, Q=+2.849032e-05 | Jr=+1.477454e-07, Jth=+2.127074e-06
  1PA F2V (H+):  E_H=-5.815219e-10, Lz=+9.582253e-09, Q=+1.525755e-08 | Jr=+1.485211e-09, Jth=+1.357008e-09
  Schott (WS):   E=-2.083420e-04, Lz=-4.407956e-03, Q=-5.786601e-03 | Jr=-5.391545e-05, Jth=-4.375561e-04
  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = 3.67e-04 (id_err=6.46e-06)

  --> SUITE 4 PASSED!

==============================================================================
ALL 4 VERIFICATION SUITES PASSED IN 186.43s (EXIT 0)
==============================================================================
```

## Sources

Every source listed below was directly opened and verified in the relevant technical sections:

1. T. Hinderer and É. É. Flanagan, *Two timescale analysis of extreme mass ratio inspirals in Kerr. I. Orbital Motion*, Phys. Rev. D **78**, 064028 (2008), `arXiv:0805.3337`, <https://arxiv.org/abs/0805.3337>
2. R. Fujita and B. R. Iyer, *Spherical harmonic modes of 5.5 post-Newtonian gravitational wave polarizations and associated factorized resummed waveforms for a particle in circular orbit around a Schwarzschild black hole*, Phys. Rev. D **82**, 044051 (2010), `arXiv:1005.2266`, <https://arxiv.org/abs/1005.2266>
3. S. Hopper and C. R. Evans, *Gravitational perturbations and metric reconstruction: Method of extended homogeneous solutions applied to eccentric orbits on a Schwarzschild black hole*, Phys. Rev. D **82**, 084010 (2010), `arXiv:1006.4907`, <https://arxiv.org/abs/1006.4907>
4. J. Miller and A. Pound, *Two-timescale evolution of extreme-mass-ratio inspirals: waveform generation scheme for quasicircular orbits in Schwarzschild spacetime*, Phys. Rev. D **103**, 064048 (2021), `arXiv:2006.11263`, <https://arxiv.org/abs/2006.11263>
5. N. Warburton, A. Pound, B. Wardell, J. Miller, and L. Durkan, *Gravitational-Wave Energy Flux for Compact Binaries through Second Order in the Mass Ratio*, Phys. Rev. Lett. **127**, 151102 (2021), `arXiv:2107.01298`, <https://arxiv.org/abs/2107.01298>
6. A. Spiers, A. Pound, and J. Moxon, *Second-order Teukolsky formalism in Kerr spacetime: formulation and nonlinear source*, `arXiv:2305.19332`, <https://arxiv.org/abs/2305.19332>
7. LISA Consortium Waveform Working Group, *Waveform Modelling for the Laser Interferometer Space Antenna*, Living Rev. Relativ. **28**, 2 (2025), `arXiv:2311.01300`, <https://arxiv.org/abs/2311.01300>
8. A. Spiers, *Analytically Separating the Source of the Teukolsky Equation*, `arXiv:2402.00604`, <https://arxiv.org/abs/2402.00604>
9. N. Warburton, B. Wardell, O. Long, S. Upton, P. Lynch, Z. Nasipak, L. C. Stein, L. Blanchet, G. Faye, Q. Henry, F. Larrouturou, and D. Trestini, *Comparison of 4.5PN and 2SF gravitational energy fluxes from quasicircular compact binaries*, `arXiv:2407.00366`, <https://arxiv.org/abs/2407.00366>
10. D. Trestini, *Schott term in the binding energy for compact binaries on circular orbits at fourth post-Newtonian order*, `arXiv:2504.13245`, <https://arxiv.org/abs/2504.13245>
11. J. Lewis, T. Kakehi, A. Pound, and T. Tanaka, *Post-adiabatic dynamics and waveform generation in self-force theory: an invariant pseudo-Hamiltonian framework*, `arXiv:2507.08081`, <https://arxiv.org/abs/2507.08081>
12. S. D. Upton, B. Wardell, A. Pound, N. Warburton, and L. Barack, *Effective source for second-order self-force calculations: quasicircular orbits in Schwarzschild spacetime*, `arXiv:2508.00087`, <https://arxiv.org/abs/2508.00087>
13. D. Trestini, Z. Nasipak, and A. Pound, *Constants of motion in gravitational self-force theory*, `arXiv:2601.05223`, <https://arxiv.org/abs/2601.05223>
14. A. Spiers, A. Pound, and J. Moxon, *The Bondi–Sachs gauge, BMS frames, and memory in black hole perturbation theory*, `arXiv:2606.24816`, <https://arxiv.org/abs/2606.24816>
15. A. Seraj, *Horizon flux-balance laws in the multiscale perturbation*, `arXiv:2608.10093`, <https://arxiv.org/abs/2608.10093>
16. B. Leather, A. Spiers, A. Pound, S. D. Upton, B. Wardell, L. Durkan, and N. Warburton, *Second-order Teukolsky calculations for nonspinning, quasicircular binaries*, `arXiv:2609.08995`, <https://arxiv.org/abs/2609.08995>
17. J. Musaeus, A. Pound, and S. D. Upton, *Point particles in general relativity: beyond linear perturbation theory*, `arXiv:2609.10521`, <https://arxiv.org/abs/2609.10521>
18. B. Leather, S. D. Upton, P. Bourg, K. O. Cunningham, S. R. Dolan, C. Dyson, Z. Nasipak, N. Nishimura, A. Spiers, M. van de Meent, and B. Wardell, *Kerr metric perturbations for second-order self-force theory*, `arXiv:2611.03888`, <https://arxiv.org/abs/2611.03888>
19. N. Nishimura, N. L. Vu, A. Gispert-Fernández, C. Kelly, L. E. Kidder, B. Leather, T. Osburn, J. E. Thompson, S. D. Upton, and B. Wardell, *Kerr metric perturbations in Lorenz gauge via numerical relativity methods*, `arXiv:2611.05259`, <https://arxiv.org/abs/2611.05259>
20. K. Cunningham, S. R. Dolan, and B. Wardell, *Gravitational self-force in Lorenz gauge on Kerr spacetime: Precessing and eccentric bound orbits*, `arXiv:2612.31488`, <https://arxiv.org/abs/2612.31488>

## Comparison with known results

- **Prior Physics Commons submissions:** There are **0** earlier Physics Commons submissions for PC-33 / PC-000033 (verified against the Physics Commons GitHub issues record; issue `#11459` is the submission being revised here).
- **Versus Lewis, Kakehi, Pound, and Tanaka (`2507.08081`):** `2507.08081` formulated the 6D pseudo-Hamiltonian framework for 1PA evolution but did not prove a complete 1PA action-variable flux-balance theorem for generic Kerr orbits (including the cubic $-\widehat{\delta^2\mathfrak{G}}[h^{(1)},h^{(1)}]$ sector and 4D GR worldtube cancellation) and contained two algebraic errors: omitting $\Delta K_i$ in Eqs. (155), (308), and (320) and printing $(-i, -2i)$ instead of $(+\frac{i}{2}, +i)$ in Eq. (171). We prove corrections to both errors and complete the 1PA action-variable balance theorem across all three actions $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$ including the non-Killing Carter constant $Q$.
- **Versus Musaeus, Pound, and Upton (`2609.10521`):** `2609.10521` established $\widehat{\delta^2\mathfrak{G}} = \mathrm{Pf}\,\delta^2\mathfrak{G} + 8\pi T_Q$ with explicit $T_Q^{\alpha\beta}$ (Eqs. (52)–(53)) and singular-regular decomposition (Eq. (35)). We use their closed-form $h^{\mathrm{SR}}, h^{\mathrm{SS}}$ and $T_Q^{\alpha\beta}$ directly in 4D Fermi–Walker coordinates to prove and verify 11–13 digit cancellation of both the $\mathcal{O}(1/\epsilon)$ and $\mathcal{O}(\epsilon^0)$ worldtube residues in the 1PA action-balance law.
- **Versus Seraj (`2608.10093`) and Spiers, Pound, and Moxon (`2606.24816`):** `2608.10093` derived third-order horizon flux-balance laws (Eqs. (5.52)–(5.54)) for Killing/BMS horizon charges $(E, L_z)$ alone, and `2606.24816` analyzed Bondi–Sachs asymptotic falloff and memory at $\mathscr{I}^+$. We connect both boundary structures directly to the particle's local 1PA orbital evolution for all three canonical actions $(\mathring{J}_r, \mathring{J}_\theta, \mathring{J}_\phi)$ (including $Q$), prove exact $h^{\mathrm{adv}}$ elimination via $h^{\mathrm{adv}} + 2h^{\mathrm{rad}} \equiv h^{\mathrm{ret}}$, and prove via $\operatorname{Tr}(\gamma\sigma\tau) \equiv 0$ that only stationary $\omega=0$ horizon area perturbations $\mu_{(1)}$ enter the cubic horizon flux.
- **Versus Trestini (`2504.13245`), Trestini, Nasipak, and Pound (`2601.05223`), Fujita & Iyer (`1005.2266`), and Hopper & Evans (`1006.4907`):** `2504.13245` computed the circular binding-energy Schott term to 4PN (Eq. (40a)) and the circular flux difference $\mathcal{F}^\infty_E - \Omega\mathcal{F}^\infty_J$ (Eq. (51)), while `2601.05223` left $\delta P_A^{\mathrm{Schott}}$ (Eq. (100) and Sec. V) explicitly uncomputed even for eccentric Schwarzschild orbits. Our Wigner–Smith–Schott identity and exact Kerr S-matrix phase-decomposition theorem provide an orbit-independent, gauge-invariant, UV/IR-finite formula valid in strong-field Kerr across spin, eccentricity, inclination, and superradiant modes, reproducing all five terms of `2504.13245` Eq. (40a), matching the published 5.5PN phase delay coefficient $+\frac{428}{105}\pi$ of `1005.2266` Eq. (4.3a) (`rel = 1.53e-3` at $r_0 = 400M$), verifying directly against exact fixed-source Regge–Wheeler/Zerilli delays (`1006.4907`) in Schwarzschild, and revealing both the $72.5\%$ strong-field suppression and sign reversal of $\vec{\partial}_{\mathcal V}\delta E^{\mathrm{Schott,WS},\infty}$ at $a=0.9M, r_0=6M$ alongside explicit eccentric Schwarzschild and generic Kerr Schott tables.
- **Versus Warburton et al. (`2107.01298`, `2407.00366`), Leather et al. (`2609.08995`, `2611.03888`), Nishimura et al. (`2611.05259`), and Cunningham, Dolan, and Wardell (`2612.31488`):** Prior second-order self-force computations exist solely for quasicircular Schwarzschild orbits (`2107.01298`, `2407.00366`, `2609.08995`), and `2609.08995` Eq. (212) gave $\mathcal{F}^{(2)\mathcal V}_{\ell m}$ only for circular Schwarzschild energy flux at $\mathscr{I}^+$ without separately tabulating its numerical values; meanwhile `2611.03888`, `2611.05259`, and `2612.31488` computed *first-order* Kerr metric perturbations only. We validate our circular Schwarzschild evaluation of `2609.08995` Eq. (212) independently against both a separate strong-field Regge–Wheeler/Zerilli solver (`1006.4907`, agreeing to `4.48e-9`–`2.76e-7`) and the published analytic Fujita–Iyer 5.5PN (`1005.2266`) + Warburton et al. 4.5PN (`2407.00366`) expansion (converging as $\mathcal{O}(y^5)$ to `-3.62e-8` / `-2.96e-7` at $r_0=100M$) and Trestini Eq. (51); validate our generic Kerr 0PA totals against all five orbital classes of `2612.31488` Table I; derive the general Kerr $\mathscr{I}^+$ and $\mathscr{H}^+$ slow-evolution flux formulas (including the new Kerr Hawking–Hartle factor $\frac{1}{k_H} + \frac{1}{\omega}$ and horizon strain phase conversion); and provide the first numerical 1PA slow-evolution fluxes, orbit-independent vacuum Kerr S-matrix Schott terms, and non-circular Bondi-vs-Action horizon-leakage residuals across spinning circular, eccentric equatorial, inclined spherical, and generic eccentric-inclined Kerr orbits (including $Q$).
