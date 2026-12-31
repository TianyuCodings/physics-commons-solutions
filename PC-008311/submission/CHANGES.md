# Changes Addressing Reviewer Requests on Issue #15168 (PC-008311 / PC-8311)

## Reviewer Request 1: Repair Sec. 1 (self-interaction double counting for $N_b = 1$, explicit current specification for $\bar A$, and local field change $\delta_{\rm br}^{\rm loc}$ at the probe)

**Reviewer comment:**
> 1. Please repair Sec. 1: your mean field includes `<J_probe>`, yet the same probe is then dressed with `S[A-bar]` and keeps all its self-energy loops, which counts its own field twice for `N_b = 1`. Please define which currents enter `A-bar` and show that the local field change at the probe (not only the global absorbed-to-initial photon ratio) behaves as you claim for `delta_br`, or drop the reorganised-expansion claim and state what the displacement identity alone gives.

**How addressed in `SOLUTION.md` (Result item 1, Sec. 1(a)–(c), Sec. 3(e), Sec. 5) and `verify.py` (Test 4c–d):**

1. **Separated what the exact displacement identity alone gives (Sec. 1(a)):**
   - Stated explicitly that for any $N_b \ge 1$ and any asymptotic observable $\hat O$ acting on matter or off-beam photon modes disjoint from $\mathrm{supp}(z)$ ($[\hat O, \mathcal{D}[z]] = 0$), the exact operator identity $\bra{\mathrm{out}}\hat O\ket{\mathrm{out}} = \bra{\psi_{\rm in}}S^\dagger[\hat A + A^{\rm cl}]\,\hat O\,S[\hat A + A^{\rm cl}]\ket{\psi_{\rm in}}$ immediately proves that expanding the full dynamical coherent-state theory order-by-order in $\alpha$ around $\ket{z}$ reproduces the fixed-background Furry expansion in $A^{\rm cl}$ **term-by-term**, including the full $(\alpha\chi^{2/3})^r$ Ritus–Narozhny bubble-chain scaling, with zero background shift and zero double counting.

2. **Eliminated self-interaction double counting via explicit Keldysh counterterm & external-current definition (Sec. 1(b)):**
   - Derived the exact shifted Schwinger–Keldysh Lagrangian $\mathcal{L}_{\rm int} = -\delta\hat A_\nu(\hat J^\nu - J_{\rm shift}^\nu)$ with linear counterterm $J_{\rm shift}^\nu \equiv \partial_\mu \bar F^{\mu\nu}$, showing via the exact Keldysh Gaussian integral over $\delta\hat A$ why omitting the counterterm or putting particle $i$'s own current $\langle \hat J_i^\nu\rangle$ into $\bar A_{(i)}$ while retaining its self-energy loops double-counts its own electromagnetic self-field.
   - Defined the self-interaction-free background source entering $\bar A_{(i)}$ for probe particle $i$ in an $N_b$-particle state to include **only currents external to particle $i$**:
     $$J_{\rm shift,(i)}^\nu(x) \equiv J_{{\rm ext},(i)}^\nu(x) = \langle \hat J_{\rm vac}^\nu(x)\rangle_{\rm in-in}[\bar A] + \sum_{j \ne i}^{N_b} \langle \hat J_j^\nu(x)\rangle_{\rm in-in}[\bar A],$$
     explicitly excluding $\langle \hat J_i^\nu\rangle$. The counterterm cancels all 1PR vacuum-tadpole and spectator-Hartree bridges from the fluctuation series while leaving particle $i$'s connected 1PI self-energy loops (and radiation-reaction cuts) intact with zero double counting.
   - For $N_b = 1$ (in the no-cascade RN window, e.g. Benchmark B5), the spectator sum is identically empty ($N_b - 1 = 0$), so **only $\langle \hat J_{\rm vac}^\nu\rangle$ enters $\bar A$**; the single probe's own backreaction on the outgoing laser pulse $\delta z_\sigma(k)$ is computed solely from the asymptotic laser-mode observables $\bra{\mathrm{out}}a_\sigma\ket{\mathrm{out}}$ and $\bra{\mathrm{out}}\hat N_{\rm laser}\ket{\mathrm{out}}$.

3. **Explicitly computed the local field change $\delta_{\rm br}^{\rm loc}(x)$ at the probe (Sec. 1(c) & Test 4c–d of `verify.py`):**
   - **$N_b = 1$ (vacuum current only):** $\delta_{\rm br}^{\rm loc} \equiv 0$ identically in any plane wave ($\kappa_\perp \to \infty$); in any subcritical focused 3D pulse, purely dispersive Heisenberg–Euler vacuum polarization scales as $\delta_{\rm vac}^{\rm loc} \sim \frac{\alpha}{45\pi}\varepsilon_E^2 \approx 5.16\times 10^{-5}\varepsilon_E^2$ ($5.16\times 10^{-7}$ at $\varepsilon_E = 0.1$) plus exponentially suppressed Schwinger decay $\sim e^{-\pi\kappa_\perp/\varepsilon_E}$.
   - **$N_b \ge 2$ (3D paraxial retarded Maxwell equation $(4\partial_+\partial_- - \nabla_\perp^2)\Delta\mathbf{A}_\perp = \mathbf{J}_{\perp,\rm spec}$):**
     - Derived the exact on-axis paraxial diffraction kernel $1/(1 + i s/(\omega R_{\rm eff}^2))$ (verified against 2D Fourier quadrature to 12 digits in Test 4c) and closed-form peak local dissipative field change at probe $i$ (accounting for $\Delta x^+ = L_b$, since a laser wavefront crosses a head-on relativistic bunch of lab length $L_b$ in lab distance $\Delta z = L_b/2$):
       $$\delta_{\rm br}^{\rm loc, max} = \sqrt{\frac{p}{2}}\,\frac{w_0^2}{2 R_b^2}\,\frac{\arctan(\xi_D)}{\xi_D}\,\frac{N_b - 1}{N_b}\,\delta_{\rm depl}^{\rm net}, \qquad \xi_D = \frac{L_b}{\omega R_{\rm eff}^2}, \quad R_{\rm eff}^{-2} = R_b^{-2} + \frac{p-1}{w_0^2},$$
       with $p = 3$ (high-$\chi$ NLC/NBW) and $p = 4$ (resummed trident / classical Larmor).
     - **Laser-matched short bunch ($R_b = w_0/\sqrt{2}$, $L_b/2 \ll z_{R,\rm eff}$):** $\delta_{\rm br}^{\rm loc, max} = \sqrt{\frac{p}{2}}\frac{N_b-1}{N_b}\delta_{\rm depl}^{\rm net} \propto (N_b-1)/\kappa_\perp^2 \to 0$ as $\kappa_\perp \to \infty$ (verified in Test 4d: for $N_b = 100, \varepsilon_E = 0.1, \omega L_b = 10$, $\delta_{\rm br}^{\rm loc}$ drops from $1.10\times 10^{-8}$ at $\kappa_\perp = 10$ to $1.19\times 10^{-12}$ at $\kappa_\perp = 1000$, with $\delta_{\rm br}^{\rm loc}/\delta_{\rm glob} \to 1.4001 = \sqrt{2}\cdot 99/100$).
     - **Arbitrarily narrow bunch ($R_b \to 0$ at fixed $L_b$):** 3D diffraction caps $\delta_{\rm br}^{\rm loc, max}$ at the finite Fresnel limit $\frac{\pi}{4}\sqrt{\frac{p}{2}}\frac{\kappa_\perp^2}{\omega L_b}\frac{N_b-1}{N_b}\delta_{\rm depl}^{\rm net} \approx 9.44\times 10^{-7}\frac{(N_b-1)\varepsilon_E^2}{\omega L_b}$ (verified across $R_b/w_0 \in [10^{-4}, 1/\sqrt{2}]$ in Test 4d, saturating at $1.487\times 10^{-7}$ for $N_b = 100, \varepsilon_E = 0.1, \omega L_b = 2\pi$).
     - **Space-charge and tree-level Volkov fields:** Verified explicitly that co-propagating space-charge forces cancel to $\mathcal{O}(\gamma_e^{-2})$ in $\chi_i$ ($\Delta\chi_{\rm sc}/\chi = 6.12\times 10^{-13}$ even at the $10\,$nC Benchmark B7) and tree-level Volkov currents are $90^\circ$ out of phase with $\mathbf{E}^{\rm cl}$ (purely dispersive $\Delta\varphi_{\rm disp} = 4.47\times 10^{-3}$ and reversible ponderomotive dip $\delta_{\rm pond}^{\rm loc} = 3.56\times 10^{-5}$ at B7).
     - **Single-probe traveling-wave shower ($M \le \chi_0$ daughters):** Added the diffraction-limited local bound ($\kappa_{\rm eff} \ge 1$) in Sec. 3(e) & Test 6 ($\le 3.14\times 10^{-7}$ at B1 even at $\kappa_{\rm eff} = 1$, and $\le 7.96\times 10^{-5}$ at B3 where $R_{\rm sh} > w_0$ gives $\kappa_{\rm eff} \ge 2\pi$).

---

## Reviewer Request 2: Correct precision claims for the Landau–Lifshitz ODE check of the factor $1/2$ (Result item 2 and Sec. 3(a))

**Reviewer comment:**
> 2. Please correct the statement (Result item 2 and Sec. 3(a)) that the factor 1/2 is verified to 9 digits against the Landau-Lifshitz ODE: `verify_output.txt` shows agreement of about 0.2% (CP) and 0.6% (LP), with a 1% tolerance in `verify.py`; the close agreement is only between your energy, momentum and work balances.

**How addressed in `SOLUTION.md` (Result item 2, Sec. 3(a), Verification) and `verify.py` (Test 1c):**

1. **Removed the inaccurate "verified to 9 digits" wording** for the leading $a_0^4$ asymptotic factor $1/2$, and separated all precision claims cleanly in Result item 2, Sec. 3(a), and Test 1c of `verify.py`:
   - **Energy-momentum-work conservation ($N_A(E) = N_A(P_z) = W_{\rm work}$):** Verified to $|E-P|/E = 9.18\times 10^{-12}$, $|E-W|/E = 5.04\times 10^{-12}$ (CP) and $|E-P|/E = 4.38\times 10^{-11}$, $|E-W|/E = 2.23\times 10^{-11}$ (LP) at $(a_0 = 50, \Delta\phi = 20, \tau_0 = 10^{-9})$ (10–11 digits; assertions tightened to `< 1e-9`).
   - **Exact $\mathcal{O}(\alpha)$ finite-pulse classical LL formula:** Derived from the exact LL identity $\frac{d(1/ku)}{d\phi} = \tau_0\mathbf{a}'^2$ (with dimensionless $\tau_0 = \frac{2}{3}\alpha\frac{\omega}{m}$):
     $$N_A^{\rm net, (LL)} = \frac{1}{3}\alpha\int_{-\infty}^\infty \mathbf{a}'(\phi)^2\big(2 + \mathbf{a}(\phi)^2\big)\,d\phi + \mathcal{O}(\alpha^2) = \frac{2}{3}\alpha\int \mathbf{a}'^2\,d\phi + \frac{1}{3}\alpha\int \mathbf{a}'^2\mathbf{a}^2\,d\phi + \mathcal{O}(\alpha^2),$$
     which explicitly separates the un-halved linear Thomson term ($\frac{2}{3}\alpha\int\mathbf{a}'^2$) from the halved strong-field term ($\frac{1}{3}\alpha\int\mathbf{a}'^2\mathbf{a}^2$). Against this exact $\mathcal{O}(\alpha)$ integral, the full nonlinear LL ODE agrees to $+9.78\times 10^{-9}$ (CP) and $+3.23\times 10^{-9}$ (LP) at $(a_0 = 50, \Delta\phi = 20, \tau_0 = 10^{-9})$ (assertion `< 1e-7`).
   - **Leading $a_0 \gg 1, \Delta\phi \gg 1$ asymptote ($\frac{1}{3}\alpha I_4$ CP, $\frac{1}{24}\alpha I_4$ LP):** Reported honestly as $+0.176\%$ (CP, ratio `1.001758`) and $+0.641\%$ (LP, ratio `0.125801` vs `0.125`) at $(a_0 = 50, \Delta\phi = 20)$, quantitatively matched to 4 significant digits by the analytic finite-$a_0$ Thomson and finite-$\Delta\phi$ envelope-derivative corrections ($\frac{2\sqrt{2}}{a_0^2} + \frac{1}{4\Delta\phi^2} = +1.756\times 10^{-3}$ CP; $\frac{8\sqrt{2}}{a_0^2} + \frac{3}{4\Delta\phi^2} = +6.400\times 10^{-3}$ LP). Added a high-$a_0$, long-pulse convergence check at $(a_0 = 500, \Delta\phi = 100, \tau_0 = 10^{-10})$ showing convergence to $+3.632\times 10^{-5}$ (CP, ratio `1.00003632`, analytic `+3.631e-05`) and $+1.202\times 10^{-4}$ (LP, ratio `0.12501502`, analytic `+1.203e-04`), with assertion tightened to `< 1.5e-4`.
   - **Local peak instantaneous work rate at $\phi = 0$:** Verified `dW/dphi(0) = 6.300390e-03` vs monochromatic $\tau_0 a_0^4 = (\omega/m)\cdot\frac{2}{3}\alpha a_0^4 = 6.250000\times 10^{-3}$ (ratio `1.008062`, i.e. $2\times$ the net rate), confirming directly that the factor $1/2$ is returned on the trailing edge and justifying the factor of $2$ in the local paraxial field equation.

---

## Additional Verification, Numerical Hardening & Citation Cleanup

- **Fixed equation-number citations to prior literature:** Replaced `.tex` source line numbers inadvertently cited as equation numbers in the previous draft with verified printed equation numbers across all cited papers:
  - `arXiv:2411.06203`: Eqs. (8), (10)–(11), (38), (67) (previously `Eq. (595)`).
  - `arXiv:1605.00633`: Eqs. (2), (6), (8) (previously `Eq. (133)`).
  - `arXiv:1901.00317`: Eq. (8) (previously `Eq. (189)`).
  - `arXiv:2003.06909`: Eqs. (15), (50), (53)–(55), Appendix Eq. (A2) (previously `Eq. (277)`, `Eq. (630)–(631)`, `Eq. (671)–(688)`, `Eq. (812)`).
  - `arXiv:1709.10085`: Eq. (20) (previously `Eq. (284)`).
  - `arXiv:2512.21122`: Eqs. (101) & (114) (previously `Eq. (723)/(1215)`).
- **Numerical hardening in `verify.py`:** Replaced `scipy.special.itairy` and asymptotic patching in `ai1_exact_vec` with Gauss–Legendre quadrature using `special.airy`/`special.airye` (improving Test 2d NBW optical-theorem agreement to `1.000000000` across all $\chi_l \in [0.5, 1000]$) and included the analytic $\chi_l > 10^5$ upper tail in `R_pair` (Test 3d, giving $R_{\rm pair} = 1.112583$, i.e. $94.69\%$ of $-\mathrm{Im}\,C^{(\rm III)}$, and $\langle N_A^{\rm net}\rangle_{\rm trid}/a_0^3 = 0.347355$; $K_{\rm trid}^{\rm net} = 0.386461$, $C_{\rm trid}^{\rm net} = 2.186154$).
- **Updated `## Comparison with known results`** to reflect issue `#15168` on `OpenRSI-Foundation/physics-commons`.
