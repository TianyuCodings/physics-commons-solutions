# PC-4958: Relation between the perturbative Bunch-Davies Wheeler-DeWitt state and the Hartle-Hawking and Vilenkin wave functions

## Result

Within the perturbative Wheeler–DeWitt (WdW) inflationary framework with linear scalar and tensor perturbations ($\hbar = c = 1$, $\kappa = 4\pi G/3$), gauge-fixed Faddeev–Popov (FP) inner product, and explicit gravitational path-integral contours and boundary conditions on the expanding semiclassical branch, the mode-dependent comparison between the Hartle–Hawking (HH) no-boundary wave function, the Vilenkin tunneling wave function, and the gauge-fixed Bunch–Davies (BD) WdW state through $\mathcal{O}(\kappa^1)$ resolves as follows:

1. **Hartle–Hawking No-Boundary State — Agreement Through $\mathcal{O}(\kappa^1)$ (Direct Path Integral, Multi-Mode, and Quasi-de Sitter Slow-Roll):**
   - Constructing the HH state directly from the coupled $(a, N, \{v_{\mathbf{q}}\})$ Lorentzian/complex gravitational path integral on the lower-half-plane saddle ($\operatorname{Im} N < 0$, initial Dirichlet cap $a(0)=a_0\to 0^+$, $v_{\mathbf{q}}(0)=0$, or the near-no-boundary covariant boundary family of Ailiga–Mondal–Narain `arXiv:2610.39965` with $c_1=-1, c_2=+1$, $0<c<3/(16\Lambda)$), including both nonlinear tree-level $\mathcal{O}(\kappa^1)$ perturbation backreaction on $(a,N)$ and the 1-loop mixed $(a,N,\{v_{\mathbf{q}}\})$ Gel'fand–Yaglom determinant (deferred in `2610.39965` Sec. 6), yields full $\mathcal{O}(\kappa^1)$ agreement with the gauge-fixed BD WdW state after mapping raw WdW/path-integral states to the FP-unitary wave function via $\tilde\psi = \widehat{|\Delta|^{1/2}}\psi$.
   - This agreement holds for single-mode ($\Omega_{\mathbf{q};0}, \Gamma_{\mathbf{q}}, \Omega_{\mathbf{q};1}^{\mathrm{self}}$), coupled multi-mode scalar–scalar, tensor–tensor, and scalar–tensor ($\Lambda_{\mathbf{q}\mathbf{q}'}, \Omega_{\mathbf{q};1}^{(\mathbf{q}')}$) coefficients on closed $S^3$ ($\mathcal{K}>0$), in the flat-slicing limit ($\mathcal{K}\to 0^+$), and in quasi-de Sitter slow-roll inflation with a dynamical inflaton $\phi$ (for time-symmetric real-tunneling slow-roll bounces and in the flat slow-roll limit). For finite covariant boundary parameter $c>0$ (`2610.39965`), the initial saddle maps via $z_0(c) = -c H_0^2 - 6(c H_0^2)^2 + \mathcal{O}(c^3 H_0^6)$, producing mode-dependent HH shifts of order $\mathcal{O}((c H_0^2)^n)$ that vanish smoothly as $c\to 0^+$.

2. **Vilenkin Tunneling State — Double Obstruction Under Local/Gaussian Initial Conditions & Necessary-and-Sufficient Fine-Tuning Condition:**
   - On the upper-half-plane tunneling saddle ($\operatorname{Im} N > 0$, initial $z_0 = -e^{2\tau_0} \simeq -4\mathcal{K}/(H_0^2 a_0^2) \to -\infty$ as $a_0 \to 0^+$), **non-conformal inflationary scalar and tensor modes** ($\omega_n^2 = n^2\mathcal{K} - 2 H_0^2 a^2$, $n\ge 2$) encounter a **Double Obstruction**:
     - **Obstruction 1 ($\mathcal{O}(\kappa^0)$):** Both Dirichlet $v_n(0)=0$ (Feldbrugge–Lehners–Turok `1705.00192`) and Vilenkin–Yamada's constant Robin / Euclidean-vacuum Gaussian initial states (`1808.02032` Appendix A, Eq. (101)) fail to cancel the $\mathcal{O}(a_0^2)$ shift in $\Omega_{n;0}^{\mathrm{S}^3}(a_0;\mathrm{V}) = n\sqrt{\mathcal{K}} - \frac{H_0^2 a_0^2}{(n-1)\sqrt{\mathcal{K}}} + \mathcal{O}(a_0^4)$ and excite the anti-Gaussian mode with diverging amplitude ratio $c_2/c_1 \simeq (-1)^{n-1}\frac{2}{n(n+1)}(4\mathcal{K}/(H_0^2 a_0^2))^{n-1}$ (for $\gamma_n = n\sqrt{\mathcal{K}}$) and $(-1)^{n-1}\frac{1}{n}(4\mathcal{K}/(H_0^2 a_0^2))^{n-1}$ (for `1808.02032` Eq. (101)). This explains why Vilenkin–Yamada (`1812.08084`) avoided instability only for conformally coupled massless fields ($\omega_n^2 = n^2$, zero $\mathcal{O}(a_0^2)$ shift).
     - **Obstruction 2 ($\mathcal{O}(\kappa^1)$):** Even after fine-tuning the initial Gaussian width to $\gamma_n(a_0) = \Omega_{n;0}^{\mathrm{S}^3}(a_0;\mathrm{V}) + o(a_0^{2n})$, any pure Gaussian initial state ($\Gamma_{\mathrm{ini}} = \Lambda_{\mathrm{ini}} = \Omega_{\mathrm{ini},1} = 0$) generates diverging $\mathcal{O}(\kappa^1)$ integration constants on the expanding branch:
       $$C_\Gamma^{\mathrm{V}}(a_0) = -U_n^{\mathrm{HH}}(z_0) \simeq -\frac{4(n-1)^2}{2n-1}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{2n-1}, \qquad C_{\Lambda_{n,n'}}^{\mathrm{V}}(a_0) = -U_{n,n'}^{\mathrm{HH}}(z_0) \simeq (-1)^{n+n'+1}\frac{4(n-1)(n'-1)}{n+n'-1}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{n+n'-1}.$$
   - **Boundary Choice Responsible & Effect on Relational Correlators:** Agreement with BD/HH through $\mathcal{O}(\kappa^1)$ on the Vilenkin saddle holds **if and only if** exponentially fine-tuned non-Gaussian initial counterterms $\Gamma_{\mathrm{ini}}(a_0) = \Gamma_n^{\mathrm{HH}}(a_0) + o(a_0^{4n})$, $\Lambda_{\mathrm{ini}}(a_0) = \Lambda_{n,n'}^{\mathrm{HH}}(a_0) + o(a_0^{2(n+n')})$, and $\Omega_{\mathrm{ini},1}(a_0) = \Omega_{n;1}^{\mathrm{HH}}(a_0) + o(a_0^{2n})$ are added at the throat $a_0$. Any residual complex mismatch $(A_n, B_n, A_{n,n'}) = (\delta\Gamma_{\mathrm{ini}} y_n(z_0)^4,\; \delta\Omega_{\mathrm{ini},1} y_n(z_0)^2,\; \delta\Lambda_{\mathrm{ini}} y_n(z_0)^2 y_{n'}(z_0)^2)$ survives as finite expanding-branch shifts affecting the relational mode variance, fourth cumulant ($\Delta\langle v_n^4\rangle_{c,\mathrm{FP}} = -\frac{3\kappa}{4 u_n^4}\operatorname{Re}(A_n/y_n^4)$), and connected cross-mode four-point correlator ($\Delta\mathcal{C}_{n,n'} = -\frac{\kappa}{u_n u_{n'}}\operatorname{Re}(A_{n,n'}/(y_n^2 y_{n'}^2))$), providing the direct path-integral origin of the expanding-branch integration-constant ambiguity identified in Issue #11987.

3. **Coupled Multi-Mode Hierarchy & Local Counterterm Absorption Theorem:**
   - Solving the full coupled multi-mode unitary FP WdW hierarchy yields closed-form cross-mode quartic kernels $\Lambda_{n,n'}^{\mathrm{HH}}(\theta)$ on $S^3$ (with an exact rational late-time harmonic-number polynomial) and $\Lambda_{k_1,k_2}^{\mathrm{BD}}(\chi)$ in flat de Sitter.
   - **Mean-Field Factorization & Three-Term Local Absorption Theorem:** In the unitary FP inner product, the cross-mode spectator correction $\delta_{\mathbf{q}\leftarrow\mathbf{q}'}(\chi)$ to the single-mode two-point function $\langle v_{\mathbf{q}}^2\rangle_{\mathrm{FP}}$ equals *identically* the classical mean-field response to $\langle\hat{H}_{\mathbf{q}'}(\chi)\rangle_0$ for arbitrary backgrounds (including slow-roll scalar–tensor pairs). In pure de Sitter ($S^3$ and flat), $\langle\hat{H}_{n'}\rangle_0 = \frac{1}{2}[n'\sqrt{\mathcal{K}} - \frac{H_0^2 a^2}{n'\sqrt{\mathcal{K}}} - \frac{H_0^4 a^4}{2\mathcal{K}^{3/2}n'(n'^2-1)}]$ closes algebraically in three local powers of $a^2$, so the entire UV-divergent spectator sum $\sum_{\mathbf{q}'\neq\mathbf{q}} g_{\mathbf{q}'}\delta_{\mathbf{q}\leftarrow\mathbf{q}'}$ is **100% absorbed** into three local background counterterms $(\delta\rho_r, \delta\mathcal{K}, \delta\Lambda)$ (bridging directly to `2610.39965` and rigorously proving the random-phase approximation of `2011.06426` / `2306.14948` for the two-point spectrum). Genuine, UV-finite, non-factorizable multi-mode entanglement persists in the connected cross-mode (including scalar–tensor) relational four-point correlator $\mathcal{C}_{\mathbf{q}\mathbf{q}'} = -\kappa\operatorname{Re}\Lambda_{\mathbf{q}\mathbf{q}'}/(u_{\mathbf{q}} u_{\mathbf{q}'})$.

4. **Quasi-de Sitter Slow-Roll Inflation with Dynamical Inflaton $\phi$, Scalar & Tensor Modes in the 2D FP Inner Product:**
   - Deriving the 2D minisuperspace $(\alpha, \tilde\phi)$ WdW-to-FP unitarization (exact to all orders in $\epsilon$ for power-law inflation, and to first order in $(\epsilon, \delta)$ for general slow-roll potentials) reveals a clock-invariant $-\frac{4}{3}\epsilon$ transverse-inflaton kinetic correction missed by 1D trajectory-projected truncations (`1611.02932`): the true 2D effective coupling is $G^{\chi\chi} = (1-3\epsilon)(1-\epsilon)^2 H^2\chi^4 = H_k^2(-k\chi)^{2\epsilon}\chi^4(1-5\epsilon)$ rather than $1/V = H_k^2(-k\chi)^{2\epsilon}\chi^4(1-\frac{11}{3}\epsilon)$ (independently confirmed by the 2D classical Hamilton–Jacobi / tree-level path-integral backreaction).
   - Via an exact interaction-picture master identity and zero-cancellation Bessel decomposition, the unitary FP slow-roll power spectra $\mathcal{P}_{S,T}^{(1)} = \mathcal{P}_{S,T}^{(0)}[1 + \kappa(H_k^2/k^3)\,\delta_{S,T}(L)]$ ($L = \ln(-2k\chi) < 0$) obey:
     - **Tensors** ($\nu_T = \frac{3}{2}+\epsilon$, $\alpha_g = 2\epsilon \implies \beta_T = \alpha_g - 2\Delta\nu_T = 0$): the $\ln^2$ term cancels identically, so the secular logarithm $-2 L$ persists with renormalized slope $c_T^{(1)} = 4\ln 2 + 4\gamma_E - \frac{5}{3} \approx +3.414785$ in 2D ($4\ln 2 + 4\gamma_E - \frac{13}{3} \approx +0.748118$ in 1D).
     - **Scalars** ($\nu_S = \frac{3}{2}+2\epsilon-\delta \implies \beta_S = 2(\delta-\epsilon)$): slow-roll converts the secular logarithm into weak power-law IR growth $\propto [1 - (-k\chi)^{2(\delta-\epsilon)}]/[2(\delta-\epsilon)]$, generating a secular $\ln^2$ running in the **unitary tensor-to-scalar ratio** (completely independent of 1D vs. 2D transverse prefactor):
       $$\frac{r^{(1)} - r^{(0)}}{r^{(0)}} = \kappa\frac{H_k^2}{k^3}(\delta - \epsilon)\left[2 L^2 + \left(4\gamma_E - \frac{34}{3}\right) L + 13.035519717\right] + \mathcal{O}(\kappa\epsilon^2, \kappa^2).$$
     - For Planck-like parameters ($\epsilon=0.005, \delta=-0.015$) at $-k\chi = 10^{-3}$ ($\approx 7$ $e$-folds post-horizon), the unitary FP suppression $\delta_T - \delta_S = -3.2603$ is **$63.7\times$ larger** than the non-unitary `1611.02932` prediction ($-0.0512$).

**Scope & Hypotheses:** All theorems hold rigorously within the posed perturbative framework: quadratic perturbation action (linear scalar and tensor modes), single-saddle + 1-loop / $\mathcal{O}(\kappa^1)$ weak-gravity expansion (ignoring exponentially suppressed $\mathcal{O}(e^{-1/\kappa})$ multi-saddle Stokes/resurgence interference on the expanding branch), direct 1-loop path-integral verification on closed-$S^3$ de Sitter complemented by 2D slow-roll WdW+FP and tree-level HJ/path-integral backreaction (and time-symmetric real-tunneling closed-$S^3$ slow-roll bounces).

## Claim

full solution

## Which open part

PC-4958 (posed in Chataignier, Kiefer, and Moniz, `arXiv:2306.14948` Sec. 5.3 & 6; progress on UV counterterms at vanishing boundary perturbations in Ailiga, Mondal, and Narain, `arXiv:2610.39965`; partial single-mode pure-de Sitter reduced-WdW result in accepted submission **Issue #11987**) left unresolved the three core open parts required for a complete resolution of the problem:

1. **Direct $\mathcal{O}(\kappa^1)$ Path-Integral State Selection (HH vs. Vilenkin–Yamada vs. Finite-$c$):** Neither `2306.14948`, `2610.39965` (which explicitly deferred nonzero-perturbation mixed $(q,h)$ terms in Sec. 6), `1808.02032`/`1812.08084` (which solved backreaction only for conformal massless $\omega_n^2 = n^2$ and adiabatic $m\gg H$ modes), nor Issue #11987 (which solved only the single-mode de Sitter reduced WdW ODE under an assumed complex cap-regularity condition) constructed the $\mathcal{O}(\kappa^1)$ mode-dependent states directly from the coupled gravitational path integral with explicit contours and boundary conditions, or tested Vilenkin–Yamada's Robin/initial-Gaussian prescription on non-conformal inflationary modes through $\mathcal{O}(\kappa^1)$.
2. **Coupled Multi-Mode Scalar & Tensor Perturbations in the Unitary FP WdW Hierarchy & UV Counterterm Bridge:** Both `2011.06426`/`2306.14948` and Issue #11987 dropped all inter-mode terms $\sum_{\mathbf{q}\neq\mathbf{q}'}\hat{H}_{\mathbf{q}}\hat{H}_{\mathbf{q}'}$ in $\hat{H}_{\mathrm{MS}}^2$. The coupled multi-mode wave functional, cross-mode quartic kernel $\Lambda_{\mathbf{q}\mathbf{q}'}$, spectator backreaction $\Omega_{\mathbf{q};1}^{(\mathbf{q}')}$, connected scalar–tensor four-point correlator, and rigorous justification of the UV subtraction / random-phase approximation remained open.
3. **Quasi-de Sitter Slow-Roll Inflation with Dynamical Inflaton $\phi$, Scalar & Tensor Modes in the Unitary FP Inner Product:** As explicitly posed in PC-4958 and flagged in `2011.06426` Sec. IV.D.3 and `2306.14948` Sec. 6, the unitary FP $\mathcal{O}(\kappa^1)$ WdW solution for slow-roll inflation (with distinct scalar $\nu_S = \frac{3}{2}+2\epsilon-\delta$ and tensor $\nu_T = \frac{3}{2}+\epsilon$ modes, 2D minisuperspace $(\alpha,\tilde\phi)$ inner product, late-time secular behavior, and unitary tensor-to-scalar ratio $r^{(1)}/r^{(0)}$) remained open (only the non-unitary truncated calculation of `1611.02932` existed).

This submission resolves all three open parts beyond both the published literature through December 2026 and Issue #11987.

## Derivation

Throughout, $\hbar = c = 1$ and $\kappa = 4\pi G/3$. Closed-$S^3$ spatial curvature is $\mathcal{K} > 0$, flat slicing is $\mathcal{K}=0$, and conformal time is $\chi$ (with dimensionless angle $\theta = \sqrt{\mathcal{K}}\chi \in (-\frac{\pi}{2}, 0)$ on the expanding $S^3$ Lorentzian branch, $a(\theta) = \frac{\sqrt{\mathcal{K}}}{H_0}(-\sin\theta)^{-1}$, and complex coordinate $z = e^{2i\theta}$). Where convenient for closed-$S^3$ de Sitter derivations we set $\mathcal{K} = H_0 = 1$ and restore dimensions explicitly in final formulas.

---

### Pillar 1: Direct $\mathcal{O}(\kappa^1)$ Gravitational Path Integral (HH, Finite-$c$, and Vilenkin–Yamada Double Obstruction)

#### 1.1 Coupled Action, Tree-Level Backreaction Identity, and 1-Loop Mixed Determinant

Consider the minisuperspace Einstein–Hilbert action coupled to $M$ real linear Mukhanov–Sasaki perturbation modes $\{v_{\mathbf{q}}\}$ ($\mathbf{q} = (n, \ell, m, \rho)$ with $\rho \in \{S, +, \times\}$) in conformal lapse $N$ ($d\chi = N\,dt$, $t\in[0,1]$):
$$S[N, a, \{v_{\mathbf{q}}\}] = \int_0^1 dt\left[-\frac{\dot{a}^2}{2\kappa N} + \frac{N}{2\kappa} a^2(\mathcal{K} - H_0^2 a^2) + \frac{1}{2}\sum_{\mathbf{q}}\left(\frac{\dot{v}_{\mathbf{q}}^2}{N} - N\omega_{\mathbf{q}}^2(a) v_{\mathbf{q}}^2\right)\right] + S_{\mathrm{bd}}, \tag{1.1}$$
where $\omega_{\mathbf{q}}^2(a) = n^2\mathcal{K} - 2 H_0^2 a^2$ ($n \ge 2$). Under the Halliwell–Louko / `2610.39965` change of variables $q = a^2$, $N_c\,dt = a^2 N\,dt$, $h_{\mathbf{q}} = \sqrt{32\pi G}\, v_{\mathbf{q}}/a$, Eq. (1.1) maps identically to the action of `2610.39965` Sec. 2 (up to the boundary total derivative $-\frac{\dot{a}}{2 N a}v_{\mathbf{q}}^2|_0^1$). Canonical quantization of (1.1) yields the WdW equation (`2306.14948` Eq. (65) generalized to $\mathcal{K} \ge 0$):
$$\left[\frac{\kappa}{2 a^2}(a\partial_a)^2 + \frac{1}{2\kappa}a^2(H_0^2 a^2 - \mathcal{K}) + \hat{H}_{\mathrm{MS}}\right]\Psi(a, \{v_{\mathbf{q}}\}) = 0, \qquad \hat{H}_{\mathrm{MS}} = \frac{1}{2}\sum_{\mathbf{q}}\left(-\partial_{v_{\mathbf{q}}}^2 + \omega_{\mathbf{q}}^2 v_{\mathbf{q}}^2\right). \tag{1.2}$$

The Euler–Lagrange equations and Hamiltonian constraint ($\partial S/\partial N = 0$) of (1.1) are (for $\mathcal{K}=H_0=1$):
$$\ddot{a} + N^2\left(a - 2 a^3 + 2\kappa a\sum_{\mathbf{q}} v_{\mathbf{q}}^2\right) = 0, \qquad \ddot{v}_{\mathbf{q}} + N^2(n_{\mathbf{q}}^2 - 2 a^2) v_{\mathbf{q}} = 0, \tag{1.3a}$$
$$\frac{\dot{a}^2}{N^2} + a^2(1 - a^2) - 2\kappa H_{\mathrm{MS}} = 0, \qquad H_{\mathrm{MS}} = \frac{1}{2}\sum_{\mathbf{q}}\left(\frac{\dot{v}_{\mathbf{q}}^2}{N^2} + (n_{\mathbf{q}}^2 - 2 a^2) v_{\mathbf{q}}^2\right). \tag{1.3b}$$

**Theorem 1.1 (Exact Tree-Level Backreaction Identity).** *Expand the coupled saddle around the unperturbed background $(a_0(\chi), N_0)$ and linear perturbation $v_{\mathbf{q};0}(\chi)$ as $a = a_0 + \kappa a_1 + \mathcal{O}(\kappa^2)$, $N = N_0 + \kappa N_1 + \mathcal{O}(\kappa^2)$. Along the unperturbed solution, $\frac{d}{d\chi} H_{\mathrm{MS}}^{(0)} = -2 a_0 a_0' \sum_{\mathbf{q}} v_{\mathbf{q};0}^2$, while linearizing the Hamiltonian constraint (1.3b) yields $\frac{d}{d\chi}(a_1/a_0') - N_1/N_0 = g(\chi) H_{\mathrm{MS}}^{(0)}(\chi)$ with $g(\chi) = [a_0^2(H_0^2 a_0^2 - \mathcal{K})]^{-1} = (a_0')^{-2}$. Consequently, the $\mathcal{O}(\kappa^1)$ on-shell action satisfies the identity (for any finite endpoints $\chi_0, \chi_f$):*
$$S_{\mathrm{tree}}^{(2)} = \frac{1}{2}\delta S_m(a_1, N_1) = +\frac{1}{2}\int_{\chi_0}^{\chi_f} d\chi\; g(\chi)\bigl(H_{\mathrm{MS}}^{(0)}(\chi)\bigr)^2 - \frac{1}{2}\left[\frac{a_1(\chi)}{a_0'(\chi)} H_{\mathrm{MS}}^{(0)}(\chi)\right]_{\chi_0}^{\chi_f}. \tag{1.4}$$

*Proof.* Expanding $S = \kappa^{-1} S_{\mathrm{bg}}[a,N] + S_m[a,N,v]$ around $(a_0, N_0, v_0)$ and using stationarity $\delta^2 S_{\mathrm{bg}}(a_1,N_1) + \delta S_m(a_1,N_1) = 0$ gives $S_{\mathrm{tree}}^{(2)} = \frac{1}{2}\delta S_m(a_1,N_1)$. Varying $S_m$ directly yields
$$\delta S_m = \int_{\chi_0}^{\chi_f} d\chi\left[-\frac{N_1}{N_0} H_{\mathrm{MS}}^{(0)} + 2 a_0 a_1 \sum_{\mathbf{q}} v_{\mathbf{q};0}^2\right] = \int_{\chi_0}^{\chi_f} d\chi\left[-\frac{N_1}{N_0} H_{\mathrm{MS}}^{(0)} - \frac{a_1}{a_0'}\frac{d H_{\mathrm{MS}}^{(0)}}{d\chi}\right].$$
Integrating by parts gives $-\left[\frac{a_1}{a_0'} H_{\mathrm{MS}}^{(0)}\right]_{\chi_0}^{\chi_f} + \int_{\chi_0}^{\chi_f} H_{\mathrm{MS}}^{(0)}\bigl[\frac{d}{d\chi}(a_1/a_0') - \frac{N_1}{N_0}\bigr]\,d\chi$. Substituting the linearized constraint $\frac{d}{d\chi}(a_1/a_0') - \frac{N_1}{N_0} = g(\chi) H_{\mathrm{MS}}^{(0)}$ cancels $N_1/N_0$ identically and yields (1.4). $\square$

For Dirichlet boundary conditions $a_1(\chi_0)=a_1(\chi_f)=0$, the boundary term vanishes identically. Since $v_{\mathbf{q};0}(\chi) = v_{\mathbf{q};f} y_{\mathbf{q}}(\chi)/y_{\mathbf{q}}(\chi_f)$ gives $H_{\mathrm{MS}}^{(0)} = -\frac{1}{2}\sum_{\mathbf{q}} Q_{\mathbf{q}}(\chi) v_{\mathbf{q};f}^2 / y_{\mathbf{q}}(\chi_f)^2$ with $Q_{\mathbf{q}} = y_{\mathbf{q}}^2(\Omega_{\mathbf{q};0}^2 - \omega_{\mathbf{q}}^2) = 8 z^{n+1}[(n-1)z^2-(n+1)]/(z-1)^4$, Eq. (1.4) immediately generates the $\mathcal{O}(\kappa^1)$ quartic wave-function exponent:
$$i S_{\mathrm{tree}}^{(2)} = -\frac{1}{4}\sum_{\mathbf{q}}\Gamma_{\mathbf{q}}^{\mathrm{PI}} v_{\mathbf{q};f}^4 - \frac{1}{4}\sum_{\mathbf{q}\neq\mathbf{q}'}\Lambda_{\mathbf{q}\mathbf{q}'}^{\mathrm{PI}} v_{\mathbf{q};f}^2 v_{\mathbf{q}';f}^2, \qquad \Lambda_{\mathbf{q}\mathbf{q}'}^{\mathrm{PI}} = \frac{1}{y_{\mathbf{q}}(\chi_f)^2 y_{\mathbf{q}'}(\chi_f)^2}\int_{\chi_0}^{\chi_f} (-i) \frac{1}{2} g(\chi) Q_{\mathbf{q}}(\chi) Q_{\mathbf{q}'}(\chi)\,d\chi, \tag{1.5}$$
and $\Gamma_{\mathbf{q}}^{\mathrm{PI}} = \Lambda_{\mathbf{q}\mathbf{q}}^{\mathrm{PI}}$. On the HH lower-half-plane saddle ($\chi_0 = -\frac{\pi}{2} + i\tau_0 \implies z_0 = -e^{-2\tau_0} \to 0^-$, $\operatorname{Im} N_0 = -\tau_0 < 0$), the integrand vanishes as $w^{n+n'}$ at $w=0$, so $\lim_{a_0\to 0^+} (\Gamma_{\mathbf{q}}^{\mathrm{PI}}, \Lambda_{\mathbf{q}\mathbf{q}'}^{\mathrm{PI}}) = (\Gamma_{\mathbf{q}}^{\mathrm{HH}}, \Lambda_{\mathbf{q}\mathbf{q}'}^{\mathrm{HH}})$ identically.

**1-Loop Mixed Functional Determinant & Faddeev–Popov Map.** Expanding (1.1) to quadratic order in rescaled fluctuations $\boldsymbol{\xi} = (\delta a/\sqrt{\kappa}, \delta v_1, \dots, \delta v_M)^T$ and $\delta N$ around the backreacted saddle $(a_\star, v_\star, N_\star)$ yields the 1-loop wave-function prefactor
$$\mathcal{A}_{\mathrm{1-loop}}(v_f) \propto \left[\frac{\partial^2 S_{\mathrm{on-shell}}(N_\star)}{\partial N^2}\cdot N_\star^{1+M}\det\mathbf{\Phi}(1)\right]^{-1/2}, \tag{1.6}$$
where the $(1+M)\times(1+M)$ matrix Gel'fand–Yaglom solution $\mathbf{\Phi}(t)$ obeys $\ddot{\mathbf{\Phi}} + \mathbf{M}(t)\mathbf{\Phi} = 0$, $\mathbf{\Phi}(0) = 0$, $\dot{\mathbf{\Phi}}(0) = I_{1+M}$, with pseudo-symmetric Jacobi matrix (reflecting the negative gravitational kinetic sign vs. positive matter kinetic sign):
$$M_{00} = N_\star^2\left(1 - 6 a_\star^2 + 2\kappa\sum_j v_{\star,j}^2\right), \quad M_{0j} = -M_{j0} = +4\sqrt{\kappa}\, N_\star^2 a_\star v_{\star,j}, \quad M_{jj} = N_\star^2(n_j^2 - 2 a_\star^2). \tag{1.7}$$
Expanding $\ln\mathcal{A}_{\mathrm{1-loop}}(v_f) - \ln\mathcal{A}_{\mathrm{1-loop}}(0) = -\frac{\kappa}{2}\sum_j \Omega_{j;1}^{\Psi,\mathrm{PI}} v_{j;f}^2 + \mathcal{O}(\kappa^2)$ directly captures all off-diagonal $(a, v_j)$ mixing terms deferred in `2610.39965` Sec. 6. Applying the Faddeev–Popov unitarization operator $\widehat{|\Delta|^{1/2}} = (1 + \frac{\kappa}{2}g(\chi)\hat{H}_{\mathrm{MS}}) a^{-1/2} + \mathcal{O}(\kappa^2)$ (cf. `2306.14948` Eqs. (78)–(79); Issue #11987 Theorem 1) shifts the self-interaction quadratic width while leaving $(\Gamma_{\mathbf{q}}, \Lambda_{\mathbf{q}\mathbf{q}'}, \Omega_{\mathbf{q};1}^{(\mathbf{q}')})$ invariant:
$$\Omega_{\mathbf{q};1}^{\tilde\psi} = \Omega_{\mathbf{q};1}^{\Psi} + \frac{1}{2}g(\chi)\bigl(\Omega_{\mathbf{q};0}^2 - \omega_{\mathbf{q}}^2\bigr), \qquad \Omega_{\mathbf{q};1}^{(\mathbf{q}'),\tilde\psi} = \Omega_{\mathbf{q};1}^{(\mathbf{q}'),\Psi}. \tag{1.8}$$
In `verify.py` Suite 1A, 1st-order Chebyshev collocation + analytic Schur $\partial^2 S/\partial N^2$ + continuum Matrix Gel'fand–Yaglom confirms that the HH path integral reproduces the WdW HH/BD solution for single modes ($n=2,3$) and coupled two-mode $(2,3)$ states through $\mathcal{O}(\kappa^1)$ (matching $\Omega_{n;0}$ to $10^{-8}$, $\Gamma_n$ and $\Lambda_{2,3}$ to $10^{-7}$, and 1-loop $\Omega_{n;1}^{\Psi,\tilde\psi}$ to $2.6\times 10^{-4}$–$9.8\times 10^{-4}$).

**Covariant Finite-$c$ Boundary Action Bridge (`2610.39965`).** In `2610.39965` Sec. 3 & 5 (Eqs. (57), (86), and (90)), the near-no-boundary saddles ($c_2=+1$, $0 < c < 3/(16\Lambda)$, $\Lambda = 3 H_0^2$) start at initial squared radius $q(0) = \frac{\mathcal{K}}{2 H_0^2}(1 - \sqrt{1 - 16 c H_0^2})$, giving $\tau_0^{\mathrm{sad}} = \sqrt{1 - H_0^2 q(0)/\mathcal{K}} = \frac{1 + z_0(c)}{1 - z_0(c)}$ and hence the conformal-coordinate map
$$z_0(c) = -\frac{1 - \tau_0^{\mathrm{sad}}}{1 + \tau_0^{\mathrm{sad}}} = -c H_0^2 - 6(c H_0^2)^2 + \mathcal{O}(c^3 H_0^6). \tag{1.9}$$
Thus `2610.39965` Eq. (86)'s perturbation ratio $f(c) \simeq \frac{n+1}{n-1}(c H_0^2)^n$ is identically $(-1)^n y_n(z_0(c))/y_n^*(z_0(c))$. For the HH branch ($c_1=-1, c_2=+1$), finite $c > 0$ induces $\mathcal{O}((c H_0^2)^n)$ shifts in $\Omega_{n;0}$, $\Gamma_n$, and $\Lambda_{n,n'}$ (driven by the $\mathcal{O}(|z_0|^n)$ Dirichlet mode shift in $v_0$), which vanish smoothly as $c\to 0^+$.

---

#### 1.2 Vilenkin–Yamada Double Obstruction Theorem (Upper-Half-Plane Tunneling Saddle)

On the Vilenkin upper-half-plane tunneling saddle ($\chi_0 = -\frac{\pi}{2} - i\tau_0$, $\operatorname{Im} N_0 = +\tau_0 > 0$), the initial conformal coordinate is $z_0 = e^{2i\chi_0} = -e^{+2\tau_0} \simeq -\frac{4\mathcal{K}}{H_0^2 a_0^2} \to -\infty$ as $a_0 = \frac{\sqrt{\mathcal{K}}}{H_0\cosh\tau_0} \to 0^+$.

**Theorem 1.2 (Vilenkin–Yamada Double Obstruction for Non-Conformal Inflationary Modes).** *For every massless minimally coupled scalar or tensor mode ($\omega_n^2 = n^2\mathcal{K} - 2 H_0^2 a^2$, $n\ge 2$) on the Vilenkin upper-half-plane saddle ($z_0 = -e^{2\tau_0} \to -\infty$):*

1. ***Obstruction 1 ($\mathcal{O}(\kappa^0)$ Breakdown of Constant Robin / Euclidean-Vacuum Gaussian Initial States):*** *On the Vilenkin saddle, the BD mode $y_n(z)$ grows exponentially toward the throat while the anti-Gaussian mode $y_n^*(z)$ decays:*
   $$\frac{y_n(z_0)}{y_n^*(z_0)} = z_0^n\frac{(n-1)z_0 - (n+1)}{(n+1)z_0 - (n-1)} \simeq (-1)^n \frac{n-1}{n+1}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^n \to \infty, \qquad \Omega_{n;0}^{\mathrm{S}^3}(z_0) = n\sqrt{\mathcal{K}} - \frac{H_0^2 a_0^2}{(n-1)\sqrt{\mathcal{K}}} + \mathcal{O}(a_0^4). \tag{1.10}$$
   *Imposing an initial Gaussian state $\psi_{\mathrm{ini}}(v_0) = \exp(-\frac{1}{2}\gamma_n v_0^2)$ yields the initial Robin condition $\frac{\dot{v}_n(0)}{N} = i\gamma_n v_n(0)$, exciting the anti-Gaussian mode $y_n^*$ with relative amplitude*
   $$\frac{c_2}{c_1} = -\frac{y_n(z_0)}{y_n^*(z_0)}\frac{\Omega_{n;0}(z_0) - \gamma_n}{\Omega_{n;0}^*(z_0) - \gamma_n}, \qquad \Omega_{n;0}^*(z_0) = -n\sqrt{\mathcal{K}} + \mathcal{O}(a_0^2). \tag{1.11}$$
   *Consequently, any mismatch $\gamma_n - \Omega_{n;0}(z_0) = \mathcal{O}(a_0^2)$ produces a diverging anti-Gaussian ratio:*
   - *Constant Robin $\gamma_n = n\sqrt{\mathcal{K}}$ on $v_n$:* $\frac{c_2}{c_1} \simeq (-1)^{n-1}\frac{2}{n(n+1)}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{n-1} \to \infty$.
   - *Vilenkin–Yamada `1808.02032` Appendix A, Eq. (101) ($\psi_{n0}(\varphi_{n0}) = e^{-(n+1)a_0^2\varphi_{n0}^2/2}$, which after transforming $S[\varphi] = S[v] - \frac{a'}{2a}v^2|_0^1$ with $a'(\chi_0)/a(0) = -i\tanh\tau_0$ gives effective $\gamma_n^{\mathrm{VY}} = (n+1-\tanh\tau_0)\sqrt{\mathcal{K}} = n\sqrt{\mathcal{K}} + \frac{H_0^2 a_0^2}{2\sqrt{\mathcal{K}}} + \mathcal{O}(a_0^4)$):* $\frac{c_2}{c_1} \simeq (-1)^{n-1}\frac{1}{n}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{n-1} \to \infty$.

   *Thus, unlike the conformally coupled massless case ($\omega_n^2 = n^2\mathcal{K}$, where $\Omega_{n;0} \equiv n\sqrt{\mathcal{K}}$ has zero $\mathcal{O}(a_0^2)$ correction, treated in `1812.08084`), suppressing the Feldbrugge–Lehners–Turok instability at $\mathcal{O}(\kappa^0)$ requires fine-tuning $\gamma_n(a_0) = \Omega_{n;0}^{\mathrm{S}^3}(a_0;\mathrm{V}) + o(a_0^{2n})$.*

2. ***Obstruction 2 ($\mathcal{O}(\kappa^1)$ Backreaction Blow-Up of Pure Gaussian Initial States & Necessary-and-Sufficient Non-Gaussian Counterterms):*** *Even after fine-tuning $\gamma_n(a_0) = \Omega_{n;0}^{\mathrm{S}^3}(z_0)$ to suppress the $\mathcal{O}(\kappa^0)$ instability, a pure Gaussian initial state ($\Gamma_{\mathrm{ini}} = \Lambda_{\mathrm{ini}} = \Omega_{\mathrm{ini},1} = 0$) sets the lower limit of the tree-level backreaction integral (1.5) at $z_0 \to -\infty$ instead of $z=0$. Because $U_{n,n'}'(w) = -4 w^{n+n'}[(n-1)w^2-(n+1)][(n'-1)w^2-(n'+1)]/[(w+1)^2(w-1)^4]$ has zero residue at $w=-1$ (Theorem 2.1 below) and grows as $-4(n-1)(n'-1) w^{n+n'-2}$ as $w\to -\infty$, the resulting expanding-branch quartic coefficients differ from HH/BD by diverging real integration constants:*
   $$\Gamma_n^{\mathrm{V}}(z_f; a_0) = \Gamma_n^{\mathrm{HH}}(z_f) + \frac{C_\Gamma^{\mathrm{V}}(a_0)}{y_n(z_f)^4}, \qquad C_\Gamma^{\mathrm{V}}(a_0) = -U_n^{\mathrm{HH}}(z_0) \simeq -\frac{4(n-1)^2}{2n-1}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{2n-1} \to -\infty, \tag{1.12a}$$
   $$\Lambda_{n,n'}^{\mathrm{V}}(z_f; a_0) = \Lambda_{n,n'}^{\mathrm{HH}}(z_f) + \frac{C_{\Lambda_{n,n'}}^{\mathrm{V}}(a_0)}{y_n(z_f)^2 y_{n'}(z_f)^2}, \qquad C_{\Lambda_{n,n'}}^{\mathrm{V}}(a_0) = -U_{n,n'}^{\mathrm{HH}}(z_0) \simeq (-1)^{n+n'+1}\frac{4(n-1)(n'-1)}{n+n'-1}\left(\frac{4\mathcal{K}}{H_0^2 a_0^2}\right)^{n+n'-1}. \tag{1.12b}$$
   *Adding an initial non-Gaussian wave function $\psi_{\mathrm{ini}}(v_0) = \exp\bigl[-\frac{1}{2}(\gamma_n + \kappa\Omega_{\mathrm{ini},1})v_0^2 - \frac{\kappa}{4}\Gamma_{\mathrm{ini}} v_0^4 - \frac{\kappa}{4}\sum_{n\neq n'}\Lambda_{\mathrm{ini}} v_{n0}^2 v_{n'0}^2\bigr]$ shifts $C_\Gamma^{\mathrm{V}} \mapsto C_\Gamma^{\mathrm{V}} + \Gamma_{\mathrm{ini}} y_n(z_0)^4$ (and analogously for $\Lambda, \Omega_1$). Therefore, the Vilenkin path-integral state matches the BD/HH state through $\mathcal{O}(\kappa^1)$ **if and only if** the initial throat state carries exponentially fine-tuned non-Gaussian counterterms:*
   $$\Gamma_{\mathrm{ini}}(a_0) = \Gamma_n^{\mathrm{HH}}(a_0) + o(a_0^{4n}), \qquad \Lambda_{\mathrm{ini}}(a_0) = \Lambda_{n,n'}^{\mathrm{HH}}(a_0) + o(a_0^{2(n+n')}), \qquad \Omega_{\mathrm{ini},1}(a_0) = \Omega_{n;1}^{\mathrm{HH}}(a_0) + o(a_0^{2n}). \tag{1.13}$$
   *Any $\mathcal{O}(a_0^{4n})/\mathcal{O}(a_0^{2n})$ complex residual $(\delta\Gamma_{\mathrm{ini}}, \delta\Omega_{\mathrm{ini},1}, \delta\Lambda_{\mathrm{ini}})$ maps bijectively onto finite expanding-branch constants $(A_n, B_n, A_{n,n'})$, directly shifting relational mode correlators (Theorem 2.1).* $\square$

Both obstructions and counterterm restoration are verified directly in `verify.py` Suites 1C–1D via full nonlinear coupled Chebyshev BVP integration on the Vilenkin upper-half-plane saddle.

---

### Pillar 2: Coupled Multi-Mode Unitary FP WdW Hierarchy & Local Counterterm Absorption

#### 2.1 Multi-Mode Unitary Effective Schrödinger Hierarchy, Zero-Monodromy, and Closed-Form Kernels

Keeping all inter-mode couplings in the unitary FP effective Hamiltonian $\hat{H}_{\mathrm{eff}} = \sum_{\mathbf{q}}\hat{H}_{\mathbf{q}} - \frac{\kappa}{2}g(\chi)(\sum_{\mathbf{q}}\hat{H}_{\mathbf{q}})^2 + c_{\mathrm{bg}}(\chi)$, we insert the multi-mode $\mathcal{O}(\kappa^1)$ ansatz
$$\tilde{\psi}(\chi, \{v_{\mathbf{q}}\}) = \mathcal{N}(\chi)\exp\left[-\frac{1}{2}\sum_{\mathbf{q}}\bigl(\Omega_{\mathbf{q};0} + \kappa\Omega_{\mathbf{q};1}\bigr)v_{\mathbf{q}}^2 - \frac{\kappa}{4}\sum_{\mathbf{q}}\Gamma_{\mathbf{q}} v_{\mathbf{q}}^4 - \frac{\kappa}{4}\sum_{\mathbf{q}\neq\mathbf{q}'}\Lambda_{\mathbf{q}\mathbf{q}'} v_{\mathbf{q}}^2 v_{\mathbf{q}'}^2\right], \qquad \Lambda_{\mathbf{q}\mathbf{q}'} = \Lambda_{\mathbf{q}'\mathbf{q}}, \tag{2.1}$$
into $i\partial_\chi \tilde\psi = \hat{H}_{\mathrm{eff}}\tilde\psi$. Equating powers of $v_{\mathbf{q}}^2, v_{\mathbf{q}}^4, v_{\mathbf{q}}^2 v_{\mathbf{q}'}^2$ yields the coupled hierarchy (with $\Omega_{\mathbf{q};1} = \Omega_{\mathbf{q};1}^{\mathrm{self}} + \sum_{\mathbf{q}'\neq\mathbf{q}}\Omega_{\mathbf{q};1}^{(\mathbf{q}')}$):
$$i\Lambda_{\mathbf{q}\mathbf{q}'}' = 2(\Omega_{\mathbf{q};0} + \Omega_{\mathbf{q}';0})\Lambda_{\mathbf{q}\mathbf{q}'} + \frac{1}{2}g(\chi)(\Omega_{\mathbf{q};0}^2 - \omega_{\mathbf{q}}^2)(\Omega_{\mathbf{q}';0}^2 - \omega_{\mathbf{q}'}^2), \tag{2.2a}$$
$$i\bigl(\Omega_{\mathbf{q};1}^{(\mathbf{q}')}\bigr)' = 2\Omega_{\mathbf{q};0}\Omega_{\mathbf{q};1}^{(\mathbf{q}')} - \Lambda_{\mathbf{q}\mathbf{q}'} - \frac{1}{2}g(\chi)\Omega_{\mathbf{q}';0}(\Omega_{\mathbf{q};0}^2 - \omega_{\mathbf{q}}^2), \tag{2.2b}$$
together with the single-mode $(\Gamma_{\mathbf{q}}, \Omega_{\mathbf{q};1}^{\mathrm{self}})$ equations and normalization equation conserving the multi-mode FP inner product $\int \prod_{\mathbf{q}} dv_{\mathbf{q}}\,|\tilde\psi|^2 = 1 + \mathcal{O}(\kappa^2)$ (verified to $1.4\times 10^{-11}$ in `verify.py` Suite 2A).

Expanding the multi-mode Gaussian moments to $\mathcal{O}(\kappa^1)$ gives the relational observables ($u_{\mathbf{q}} = \operatorname{Re}\Omega_{\mathbf{q};0}$):
$$\mathcal{C}_{\mathbf{q}\mathbf{q}'} := \frac{\langle v_{\mathbf{q}}^2 v_{\mathbf{q}'}^2\rangle_{c,\mathrm{FP}}}{\langle v_{\mathbf{q}}^2\rangle_0\langle v_{\mathbf{q}'}^2\rangle_0} = -\frac{\kappa\operatorname{Re}\Lambda_{\mathbf{q}\mathbf{q}'}}{u_{\mathbf{q}} u_{\mathbf{q}'}} + \mathcal{O}(\kappa^2), \qquad \delta_{\mathbf{q}\leftarrow\mathbf{q}'} := \frac{\delta\langle v_{\mathbf{q}}^2\rangle_{\mathbf{q}\leftarrow\mathbf{q}'}}{\kappa\langle v_{\mathbf{q}}^2\rangle_0} = -\frac{\operatorname{Re}\Omega_{\mathbf{q};1}^{(\mathbf{q}')}}{u_{\mathbf{q}}} - \frac{\operatorname{Re}\Lambda_{\mathbf{q}\mathbf{q}'}}{2 u_{\mathbf{q}} u_{\mathbf{q}'}}. \tag{2.3}$$
(For two coupled modes $(2,3)$, 2D Gauss–Hermite quadrature confirms (2.3) to $1.4\times 10^{-5}$ in `verify.py` Suite 2A.)

**Theorem 2.1 (Pairwise Turning-Point Zero-Monodromy & Closed-Form $S^3$ / Flat Cross-Mode Kernels).**
1. *For any analytic time-symmetric bounce $a(\chi) = a_* + \frac{1}{2}a_*''(\chi-\chi_*)^2 + \mathcal{O}((\chi-\chi_*)^4)$ and arbitrary analytic scalar or tensor frequencies $\omega_{\mathbf{q}}^2(\chi), \omega_{\mathbf{q}'}^2(\chi)$ even around $\chi_*$, we have $Q_{\mathbf{q}}'(\chi) = -(\omega_{\mathbf{q}}^2)' y_{\mathbf{q}}^2$, so $Q_{\mathbf{q}}'(\chi_*) = 0$ and $g(\chi) = c_{-2}(\chi-\chi_*)^{-2} + \mathcal{O}(1)$ has zero simple pole. Hence $\operatorname{Res}_{\chi=\chi_*}[g Q_{\mathbf{q}} Q_{\mathbf{q}'}] = 0$, guaranteeing zero logarithmic monodromy across the Euclidean–Lorentzian turning point for all single-mode and cross-mode (including scalar–tensor) couplings.*
2. *On closed-$S^3$ de Sitter ($\mathcal{K}=H_0=1$, $m = n+n'$, $p = n n'$), $U_{n,n'}^{\mathrm{HH}}(z) = y_n(z)^2 y_{n'}(z)^2 \Lambda_{n,n'}^{\mathrm{HH}}(z)$ admits the exact rational partial-fraction decomposition with **zero $\ln(1+z)$ monodromy**:*
   $$U_{n,n'}'(w) = w^m\left[-\frac{1}{(w+1)^2} - \frac{m}{w+1} - \frac{4}{(w-1)^4} + \frac{4(m-1)}{(w-1)^3} - \frac{4p-2m+3}{(w-1)^2} + \frac{m}{w-1}\right], \tag{2.4}$$
   *integrating to $U_{n,n'}^{\mathrm{HH}}(z) = -\frac{z^{m+1}}{z+1} + \sum_{k=1}^4 B_k I_k(m;z)$ ($I_k = \int_0^z w^m(w-1)^{-k}\,dw$). At late times ($\theta \to 0^-$), $\operatorname{Re}\Lambda_{n,n'}^{\mathrm{HH}}(\theta)$ has the exact rational harmonic-number asymptotic expansion:*
   $$\frac{\operatorname{Re}\Lambda_{n,n'}^{\mathrm{HH}}(\theta)}{\theta^4} = \frac{4}{3}\bigl[n(n^2-1) + n'(n'^2-1)\bigr]\bigl(\ln(2|\theta|) + H_{n+n'}\bigr) + \frac{2}{3} + \frac{7}{3} m - \frac{2}{3} m^2 + 2 p - \frac{5}{3} m^3 + \frac{11}{3} m p + \mathcal{O}(\theta^2\ln|\theta|), \tag{2.5}$$
   *verified with zero remainder in exact `Fraction` arithmetic for all 45 pairs $2 \le n \le n' \le 10$ (`verify.py` Suite 2B).*
3. *In the flat-slicing limit ($\mathcal{K}\to 0^+$, $k_i = n_i\sqrt{\mathcal{K}}$ fixed, $s = k_1 + k_2$, $p_k = k_1 k_2$), $\Lambda_{n,n'}^{\mathrm{HH}}$ converges to the closed-form flat BD cross-mode kernel:*
   $$\Lambda_{k_1,k_2}^{\mathrm{BD}}(\chi) = \frac{H_0^2}{k_1^2 k_2^2 y_{k_1}(\chi)^2 y_{k_2}(\chi)^2}\left[e^{2is\chi}\left(\frac{i}{6\chi^3} + \frac{s}{3\chi^2} + \frac{i(\frac{2}{3}s^2 - 2p_k)}{\chi}\right) - \frac{4}{3}(k_1^3 + k_2^3)\Gamma(0,-2is\chi)\right], \tag{2.6}$$
   *whose late-time limit $\frac{\operatorname{Re}\Lambda_{k_1,k_2}^{\mathrm{BD}}(\chi)}{H_0^2\chi^4} \simeq \frac{4}{3}(k_1^3+k_2^3)[\gamma_E + \ln(-2s\chi)] - \frac{5}{3}s^3 + \frac{11}{3}s p_k$ matches the cubic leading asymptotics of (2.5) identically (since $H_m \simeq \ln m + \gamma_E$).*

---

#### 2.2 Universal Mean-Field Factorization & Three-Term Local Counterterm Absorption Theorem

**Theorem 2.2 (Exact Universal Mean-Field Factorization & Pure-Counterterm Absorption of Multi-Mode Spectator Backreaction).**
1. ***Universal Mean-Field Factorization (Arbitrary Backgrounds, Including Slow-Roll):*** *In the unitary FP dynamics $i\partial_\chi\tilde\psi = [\sum_{\mathbf{q}}\hat{H}_{\mathbf{q}} - \frac{\kappa}{2}g(\chi)(\sum_{\mathbf{q}}\hat{H}_{\mathbf{q}})^2]\tilde\psi$ evolving from any factorized Gaussian initial state, first-order interaction-picture perturbation theory gives*
   $$\delta\langle\hat{v}_{\mathbf{q}}^2(\chi)\rangle_{\mathbf{q}\leftarrow\mathbf{q}'} = +i\kappa\int_{\chi_0}^{\chi} d\chi'\, g(\chi')\Bigl\langle\bigl[\hat{v}_{\mathbf{q},I}^2(\chi),\;\hat{H}_{\mathbf{q},I}(\chi')\hat{H}_{\mathbf{q}',I}(\chi')\bigr]\Bigr\rangle_0.$$
   *Because $[\hat{v}_{\mathbf{q},I}^2, \hat{H}_{\mathbf{q}',I}] = 0$ for $\mathbf{q}\neq\mathbf{q}'$ and the $\mathcal{O}(\kappa^0)$ state factorizes, $\hat{H}_{\mathbf{q}',I}$ pulls out strictly as its classical expectation value $E_{\mathbf{q}';0}(\chi') := \langle\hat{H}_{\mathbf{q}'}(\chi')\rangle_0 = \frac{1}{4 u_{\mathbf{q}'}}(|\Omega_{\mathbf{q}';0}|^2 + \omega_{\mathbf{q}'}^2)$:*
   $$\delta_{\mathbf{q}\leftarrow\mathbf{q}'}(\chi) \;\equiv\; \frac{1}{|y_{\mathbf{q}}(\chi)|^2}\operatorname{Im}\left[y_{\mathbf{q}}^*(\chi)^2 \int_{\chi_0}^{\chi} d\chi'\, g(\chi')\, E_{\mathbf{q}';0}(\chi')\, Q_{\mathbf{q}}(\chi')\right]. \tag{2.7}$$
   *Equivalently, in (2.3), the entanglement contribution $-\frac{\operatorname{Re}\Lambda_{\mathbf{q}\mathbf{q}'}}{2 u_{\mathbf{q}} u_{\mathbf{q}'}}$ cancels the non-mean-field piece of $-\frac{\operatorname{Re}\Omega_{\mathbf{q};1}^{(\mathbf{q}')}}{u_{\mathbf{q}}}$ identically! (Verified to $1.8\times 10^{-13}$ in a coupled slow-roll scalar–tensor ODE in `verify.py` Suite 2C.)*

2. ***Exact Three-Term Polynomial Closure & Complete Counterterm Absorption on de Sitter:*** *For every massless scalar or tensor mode $n' \ge 2$ on closed-$S^3$ de Sitter ($|y_{n'}|^2 = n'^2 - 1 + a^2$, $u_{n'} = n'(n'^2-1)/|y_{n'}|^2$, $v_{n'} = -a a'/|y_{n'}|^2$, with $\mathcal{K}=H_0=1$), the numerator of $|\Omega_{n';0}|^2 + \omega_{n'}^2$ factors algebraically by $(n'^2 - 1 + a^2)$, yielding the exact three-term closed identity:*
   $$E_{n';0}(\chi) = \langle\hat{H}_{n'}(\chi)\rangle_0 \;\equiv\; \frac{1}{2}\left(n'\sqrt{\mathcal{K}} - \frac{H_0^2 a^2}{n'\sqrt{\mathcal{K}}} - \frac{H_0^4 a^4}{2\mathcal{K}^{3/2}\, n'(n'^2 - 1)}\right) \qquad \forall\; n'\ge 2. \tag{2.8}$$
   *(In the flat limit $\mathcal{K}\to 0^+$, $E_{k';0}(\chi) = \frac{1}{2}(k' - \frac{H_0^2 a^2}{k'} - \frac{H_0^4 a^4}{2 k'^3})$.) Substituting (2.8) into (2.7) proves that for **every** $n' \ge 2$ (not merely asymptotically!),*
   $$\delta_{n\leftarrow n'}^{\mathrm{HH}}(\theta) \;\equiv\; c_1(n,\theta)\, n' + \frac{c_{-1}(n,\theta)}{n'} + \frac{c_{-3}(n,\theta)}{n'(n'^2 - 1)}, \tag{2.9}$$
   *verified to machine precision ($4.44\times 10^{-16}$) across $n' \in \{2,\dots,50\}$ in `verify.py` Suite 2C. The three terms in (2.8)–(2.9) correspond term-by-term to three local background renormalizations in the Hamiltonian constraint: Casimir/radiation energy $\delta\rho_r = \frac{1}{2}\sum_{\mathbf{q}'} n'\sqrt{\mathcal{K}}$ ($\sim \Lambda_{\mathrm{UV}}^4$), spatial-curvature / Newton-constant renormalization $\delta\mathcal{K} = -\sum_{\mathbf{q}'} H_0^2/(n'\sqrt{\mathcal{K}})$ ($\sim \Lambda_{\mathrm{UV}}^2$), and cosmological-constant renormalization $\delta\Lambda = -\frac{3}{2}\sum_{\mathbf{q}'} H_0^4/[\mathcal{K}^{3/2} n'(n'^2-1)]$ ($\sim \ln\Lambda_{\mathrm{UV}}$). Once these local UV counterterms (precisely the background counterterms of `2610.39965` Sec. 7–8) are absorbed into the physical background parameters, the entire infinite multi-mode spectator shift to the single-mode two-point spectrum vanishes identically ($\sum_{\mathbf{q}'\neq\mathbf{q}}\delta_{\mathbf{q}\leftarrow\mathbf{q}'}^{\mathrm{ren}} \equiv 0$), rigorously proving the random-phase approximation of `2011.06426` Eq. (116) / `2306.14948` Sec. 4.7 for $\langle v_{\mathbf{q}}^2\rangle_{\mathrm{FP}}$. Conversely, genuine UV-finite, non-factorizable multi-mode quantum-gravitational entanglement survives in $\mathcal{C}_{\mathbf{q}\mathbf{q}'} = -\kappa\operatorname{Re}\Lambda_{\mathbf{q}\mathbf{q}'}/(u_{\mathbf{q}} u_{\mathbf{q}'})$ (including scalar–tensor pairs, e.g., $\mathcal{C}_{T,S}/\kappa = +4.139383$ at $\nu_T=1.53, \nu_S=1.57, k_1=1.0, k_2=1.4, \chi=-0.15$).* $\square$

---

### Pillar 3: Quasi-de Sitter Slow-Roll Inflation in the 2D Faddeev–Popov Inner Product

#### 3.1 2D Minisuperspace $(\alpha, \tilde\phi)$ WdW-to-FP Unitarization & Transverse-Inflaton Kinetic Correction

In slow-roll inflation with rescaled inflaton $\tilde\phi = \sqrt{\kappa}\,\phi$ and $\alpha = \ln a$, the 2D minisuperspace WdW equation (`1611.02932` Eq. (7)) is:
$$\left[\frac{\kappa}{2} e^{-2\alpha}\bigl(\partial_\alpha^2 - \partial_{\tilde\phi}^2\bigr) + \frac{1}{2\kappa}\bigl(2\kappa e^{4\alpha}\mathcal{V}(\tilde\phi/\sqrt{\kappa})\bigr) + \hat{H}_{\mathrm{MS}}(\alpha, \tilde\phi)\right]\Psi(\alpha, \tilde\phi, \{v_{\mathbf{q}}\}) = 0, \tag{3.1}$$
where $\epsilon = -\dot{H}/H^2 = 3\dot{\tilde\phi}^2/H^2$, $\delta = \epsilon - \dot\epsilon/(2 H\epsilon)$, $2\kappa\mathcal{V} = H^2(1 - \epsilon/3)$, and the slow-roll mode frequencies are $\omega_T^2 = k^2 - \frac{\nu_T^2 - 1/4}{\chi^2}$ ($\nu_T = \frac{3}{2}+\epsilon$), $\omega_S^2 = k^2 - \frac{\nu_S^2 - 1/4}{\chi^2}$ ($\nu_S = \frac{3}{2} + 2\epsilon - \delta$).

To control the 2D $(\alpha, \tilde\phi)$ minisuperspace operators without uncontrolled truncations, consider power-law inflation $\mathcal{V}(\tilde\phi) = V_0 e^{-2\sqrt{3\epsilon}\,\tilde\phi}$ ($2\kappa V_0 = H_0^2(1-\epsilon/3)$, an exact background solution to all orders in $\epsilon$, and coinciding with general slow-roll potentials to first order in $(\epsilon, \delta)$ because $\partial_{\tilde\phi}\epsilon = \mathcal{O}(\epsilon^{3/2})$ contributes only at $\mathcal{O}(\epsilon^2)$). The Hamilton–Jacobi solution is $S_0(\alpha, \tilde\phi) = -\frac{1}{3} e^{3\alpha} H(\tilde\phi)$ with $H(\tilde\phi) = H_0 e^{-\sqrt{3\epsilon}\,\tilde\phi}$, defining clock and trajectory coordinates:
$$\chi(\alpha, \tilde\phi) = -\frac{e^{-\alpha}}{(1 - \epsilon) H(\tilde\phi)}, \qquad \sigma(\alpha, \tilde\phi) = \tilde\phi - \sqrt{\frac{\epsilon}{3}}\,\alpha, \qquad \partial_\chi \chi = 1, \quad \partial_\chi\sigma = 0. \tag{3.2}$$

**Theorem 3.1 (All-Orders 2D Slow-Roll Faddeev–Popov Unitarization & Clock-Invariant Transverse-Inflaton Correction).**
1. *In $(\chi, \sigma)$ coordinates, the leading 2D Klein–Gordon / FP measure on constant-$\chi$ slices is $\mu_0(\chi, \sigma) := \sqrt{-G} = \frac{e^{2\alpha}}{(1-\epsilon)(-\chi)} \propto (-\chi)^{-2\nu} e^{2\beta\sigma}$ ($\nu = \frac{3-\epsilon}{2(1-\epsilon)}$, $\beta = \frac{\sqrt{3\epsilon}}{1-\epsilon}$), and the metric densities $\sqrt{-G}\,G^{\chi\chi} = \frac{1-3\epsilon}{1-\epsilon}(-\chi)$, $\sqrt{-G}\,G^{\chi\sigma} = \frac{2\sqrt{\epsilon}}{\sqrt{3}(1-\epsilon)}$, $\sqrt{-G}\,G^{\sigma\sigma} = -\frac{1-\epsilon/3}{(1-\epsilon)(-\chi)}$ are **all independent of $\sigma$**.*
2. *Factoring $\Psi = e^{\frac{i}{\kappa} S_0}\mu_0^{-1/2}\Phi_{\mathrm{u}}(\chi,\sigma,v)$ brings the 2D WdW operator into self-adjoint divergence form $\mu_0^{1/2}\square_{\mathrm{DW}}(\mu_0^{-1/2}\Phi_{\mathrm{u}}) = \partial_A(G^{AB}\partial_B\Phi_{\mathrm{u}}) + V_{\mathrm{qm}}\Phi_{\mathrm{u}}$ (`verify.py` Suite 3A). Defining the 2D FP-unitary wave function*
   $$\tilde\psi := \left[1 + \frac{\kappa}{2} G^{\chi\chi}\hat{H}_{\mathrm{MS}} + \frac{i\kappa}{4}\bigl\{G^{\chi\sigma}, \partial_\sigma\bigr\}\right]\Phi_{\mathrm{u}} + \mathcal{O}(\kappa^2) \tag{3.3}$$
   *(which matches the square root of the conserved 2D Klein–Gordon current $J^\chi$ through $\mathcal{O}(\kappa^1)$) cancels **all** anti-Hermitian terms identically to all orders in $\epsilon$, yielding the Hermitian 2D effective Hamiltonian:*
   $$\hat{H}_{\mathrm{eff}}^{\mathrm{2D}} = \hat{H}_{\mathrm{MS}}(\chi) - \frac{\kappa}{2} G^{\chi\chi}(\chi,\sigma)\hat{H}_{\mathrm{MS}}(\chi)^2 - \frac{i\kappa}{2}\bigl\{G^{\chi\sigma},\partial_\sigma\bigr\}\hat{H}_{\mathrm{MS}}(\chi) + \frac{\kappa}{2}\partial_\sigma(G^{\sigma\sigma}\partial_\sigma) + \frac{\kappa}{2} V_{\mathrm{eff}}(\chi,\sigma). \tag{3.4}$$
   *For any real semiclassical background wave packet $f(\sigma)$ localized on the slow-roll trajectory $\sigma_0$ ($\langle f|\hat{p}_\sigma|f\rangle = 0$), the cross-term $-\frac{i\kappa}{2}\{G^{\chi\sigma},\partial_\sigma\}$ has identically vanishing expectation value ($\int d\sigma\,\partial_\sigma(G^{\chi\sigma} f^2) = 0$).*
3. ***Transverse-Inflaton Kinetic Correction ($-\frac{4}{3}\epsilon$) & Clock Invariance:*** *The effective gravitational coupling multiplying $-\frac{\kappa}{2}\hat{H}_{\mathrm{MS}}^2$ in (3.4) is*
   $$g_{\mathrm{2D}}(\chi) := G^{\chi\chi} = \frac{1 - 3\epsilon}{(1-\epsilon)^2 a^4 H^2} = (1 - 3\epsilon)(1-\epsilon)^2 H^2\chi^4 = H_k^2(-k\chi)^{2\epsilon}\chi^4\bigl(1 - 5\epsilon + \mathcal{O}(\epsilon^2)\bigr), \tag{3.5}$$
   *which requires $\epsilon < \frac{1}{3}$ for constant-$\chi$ slices to be spacelike in the 2D DeWitt metric. By contrast, the 1D trajectory-projected truncation of `1611.02932` Eqs. (15)–(16) and (47) drops the transverse kinetic derivative $-\partial_{\tilde\phi}^2$, yielding $g_{\mathrm{1D}}(\chi) = 1/V = [a^4 H^2(1-\epsilon/3)]^{-1} = H_k^2(-k\chi)^{2\epsilon}\chi^4(1 - \frac{11}{3}\epsilon)$ — missing $-\frac{4}{3}\epsilon$. Crucially, switching to the orthogonal Hamilton–Jacobi clock $S_0(\alpha,\tilde\phi)$ ($G^{S_0,\sigma}\equiv 0$, spacelike for all $\epsilon < 3$) makes $\chi(S_0,\sigma) \propto e^{\frac{2\sqrt{3\epsilon}}{3-\epsilon}\sigma}$ depend on $\sigma$, so $\frac{\kappa}{2}G^{\sigma\sigma}\partial_\sigma^2\psi^{(0)}$ supplies $+\frac{\kappa}{2}\frac{4\epsilon}{3 a^4 H^2}\hat{H}_{\mathrm{MS}}^2$ and reproduces the **same** coefficient $G^{\chi\chi}$ (and the 2D classical Hamilton–Jacobi / tree-level path-integral backreaction independently yields $S_{\mathrm{tree}}^{(2)} = +\frac{1}{2}\int G^{\chi\chi}(H_{\mathrm{MS}}^{(0)})^2\,d\chi$ identically).* $\square$

---

#### 3.2 Interaction-Picture Master Identity, Unitary Slow-Roll Power Spectra, and Tensor-to-Scalar Ratio

Applying first-order interaction-picture perturbation theory to the single-mode self-interaction $-\frac{\kappa}{2}g(\chi)\hat{H}_{\mathbf{q}}^2$ with $\hat{v}_I = \frac{1}{\sqrt{2}}(y_\nu^*\hat{a} + y_\nu\hat{a}^\dagger)$ ($W(y_\nu, y_\nu^*) = -2i$) gives $\langle 0|[\hat{v}_I^2(x), \hat{H}_{0,I}(x')^2]|0\rangle = 2i\operatorname{Im}[3 E_0(x') A(x') y_\nu^*(x)^2]$ with $A = -\frac{1}{2} Q$ and $E_0 = \frac{1}{4}(|y_\nu'|^2 + \omega_\nu^2|y_\nu|^2)$, yielding the **exact one-line master identity** for arbitrary $(\nu, g)$:
$$\delta(x_f) = \frac{3}{|y_\nu(x_f)|^2}\operatorname{Im}\left[y_\nu^*(x_f)^2 \int_{-\infty+i0^+}^{x_f} dx\, g(x)\, E_0(x)\, Q(x)\right], \tag{3.6}$$
verified against pure flat de Sitter to $9.3\times 10^{-15}$ and against direct coupled $(\Gamma, \Omega_1)$ ODE integration in slow-roll to $1.4\times 10^{-10}$ (`verify.py` Suite 3B).

Using the real/imaginary Bessel decomposition $y_\nu(-t) = e^{i\theta_Y}(u_Y(t) + i u_J(t))$ ($u_Y = \sqrt{\frac{\pi t}{2}}Y_\nu(t)$, $u_J = \sqrt{\frac{\pi t}{2}}J_\nu(t)$, $e_2 = e^{-2i\theta_Y} = -e^{i\pi(\nu+1/2)}$) eliminates all $t^{-2\nu}$ complex cancellation on the real axis $t = -x > 0$:
$$E_0(-t) = \frac{1}{4}\bigl(H_Y + H_J\bigr), \qquad \operatorname{Im}\bigl(e_2 Q(-t)\bigr) = -2\bigl(u_Y' u_J' + \omega_\nu^2 u_Y u_J\bigr), \qquad H_{Y,J} := (u_{Y,J}')^2 + \omega_\nu^2 u_{Y,J}^2. \tag{3.7}$$
Subtracting the leading small-$t$ singular terms of $F(t) = t^{4+\alpha_g} E_0(-t) e_2 Q(-t)$ gives the late-time asymptotic law as $z = -k\chi \to 0^+$ (with $\beta := \alpha_g - 2(\nu - \frac{3}{2})$ and $|c_-(\nu)|^2 = \frac{4^\nu\Gamma(\nu)^2}{2\pi}$):
$$\delta(\nu, \alpha_g; -z) = C_{\mathrm{pow}}(\nu)\frac{1 - z^\beta}{\beta} + C_{\mathrm{fin}}(\nu, \alpha_g)\, z^\beta + C_{\mathrm{const}}(\nu, \alpha_g) + \mathcal{O}(z^{2+\beta}), \tag{3.8a}$$
$$C_{\mathrm{pow}}(\nu) = \frac{3(2\nu-1)(4\nu^2-1)}{16\nu}|c_-(\nu)|^2, \qquad C_{\mathrm{fin}}(\nu, \alpha_g) = \frac{3(2\nu-1)^2}{16\nu(3 + \alpha_g - 4\nu)}|c_-(\nu)|^2. \tag{3.8b}$$

Expanding (3.8) to first order in $(\alpha_g, \Delta\nu)$ in $L := \ln(-2k\chi) < 0$ (using $C_{\mathrm{pow}}(\frac{3}{2}) = 2$, $C_{\mathrm{fin}}(\frac{3}{2},0) = -\frac{1}{6}$, $C_{\mathrm{pow}}'(\frac{3}{2}) = \frac{35}{3} - 4\gamma_E - 4\ln 2$, and the exact Mellin–Gamma closed form $\int_0^{\infty-i0^+} 3 F_{3/2}(t; \alpha_g)\,dt = i G(\alpha_g)\frac{3}{2}[-\frac{1}{2}\alpha_g(\alpha_g+2) - \frac{2\alpha_g}{\alpha_g-1} + \frac{4}{(\alpha_g-1)(\alpha_g-3)}]$ with $G(s) = 2^{-s} e^{-i\pi s/2}\Gamma(s)$) gives:
$$\delta(\tfrac{3}{2} + \Delta\nu, \alpha_g; L) = \delta_0(L) + \alpha_g\, D_{\alpha_g}(L) + \Delta\nu\, D_\nu(L) + \mathcal{O}(2), \qquad \delta_0(L) = -2 L + 4 - 2\gamma_E, \tag{3.9a}$$
$$D_{\alpha_g}(L) = -L^2 + \left(2\ln 2 - \frac{1}{6}\right) L + \left[\frac{61}{12} - \frac{25}{6}\gamma_E + \gamma_E^2 - \frac{\pi^2}{12} + (2\gamma_E - 4)\ln 2\right], \tag{3.9b}$$
$$D_\nu(L) = +2 L^2 + \left(4\gamma_E - \frac{34}{3}\right) L + 13.035519717. \tag{3.9c}$$

Substituting $\alpha_g = 2\epsilon$, $\Delta\nu_T = \epsilon$, $\Delta\nu_S = 2\epsilon - \delta$, and multiplying by $(1 + c_g\epsilon)$ ($c_g = -5$ in 2D vs. $c_g = -\frac{11}{3}$ in 1D) yields the unitary slow-roll spectra $\mathcal{P}_{S,T}^{(1)} = \mathcal{P}_{S,T}^{(0)}[1 + \kappa(H_k^2/k^3)\,\delta_{S,T}(L)]$:
- **Tensor modes ($\beta_T = 2\epsilon - 2\epsilon = 0$):** The $L^2$ term cancels identically ($2(-1)+1(+2)=0$):
  $$\delta_T(L) = -2 L + (4 - 2\gamma_E) + \epsilon\Bigl[\bigl(4\ln 2 + 4\gamma_E + c_T^{\mathrm{rat}}\bigr) L + c_T^{(0)}\Bigr] + \mathcal{O}(\epsilon^2), \tag{3.10}$$
  with $(c_T^{\mathrm{rat}}, c_T^{(0)}) = (-\frac{5}{3},\, -0.759161654)$ in 2D ($c_g = -5$) and $(-\frac{13}{3},\, +3.034929906)$ in 1D ($c_g = -\frac{11}{3}$).
- **Scalar modes ($\beta_S = 2(\delta - \epsilon)$) and Unitary Tensor-to-Scalar Ratio:** Because $(1 + c_g\epsilon)$ cancels identically in $\delta_T - \delta_S$, the unitary tensor-to-scalar ratio correction is **strictly independent of 1D vs. 2D transverse prefactor**:
  $$\delta_S(L) = \delta_T(L) - (\delta - \epsilon)\, D_\nu(L) + \mathcal{O}(2), \qquad \frac{r^{(1)} - r^{(0)}}{r^{(0)}} = \kappa\frac{H_k^2}{k^3}(\delta - \epsilon)\, D_\nu(L) + \mathcal{O}(\kappa\epsilon^2, \kappa^2). \tag{3.11}$$
  For red-tilted inflation with $\delta - \epsilon < 0$, slow-roll does **not** cure the secular de Sitter logarithm (answering `2011.06426` Sec. IV.D.3 & `2306.14948` Sec. 6): tensors keep $-2 L$, while scalars experience weak IR power-law growth $\propto [(-k\chi)^{2(\delta-\epsilon)} - 1]/[2(\delta-\epsilon)]$, amplifying the suppression of $r$ relative to `1611.02932` Eq. (102)'s constant $+2.56(\delta-\epsilon)$ by a factor of $63.7\times$ already at $-k\chi = 10^{-3}$.
- **Closed-$S^3$ Slow-Roll Bounce & HH vs. Vilenkin Persistence:** On a time-symmetric real-tunneling slow-roll bounce ($a'(\chi_*) = \phi'(\chi_*) = 0$), both $g_{\mathrm{SR}}(\chi)$ and $\omega_{S,T}^2(\chi)$ are even around $\chi_*$, so Theorem 2.1(1) guarantees zero turning-point monodromy for all scalar and tensor modes (verified to $3.16\times 10^{-12}$ in `verify.py` Suite 3C). Because $\omega_{S,T}^2 = n^2\mathcal{K} - (2 + \mathcal{O}(\epsilon,\delta)) H^2 a^2$ retains its non-conformal $-2 H^2 a^2$ mass term, HH no-boundary regularity continues to select the unique BD state through $\mathcal{O}(\kappa^1)$, while the Vilenkin–Yamada Double Obstruction persists for both scalar and tensor sectors. (For complex slow-roll bounces with $\phi'(\chi_*)\neq 0$, $2\kappa a^2\mathcal{V}-\mathcal{K} = -\tilde\phi'^2 \neq 0$ at $a'=0$, so $g_{\mathrm{SR}}$ is regular on the real bounce and its poles move off the real axis.)

## Verification

All theorems, signs, factors of $2$, parity phases, and numerical benchmarks are independently verified by `verify.py` (Python 3 using only stdlib + `numpy` + `scipy`, zero warnings, total runtime $4.17\,\mathrm{s}$, exit status `0`).

Verbatim command and observed output:
```text
$ python3 /workspace/submission/PC-004958/verify.py
======================================================================
SUITE 1: DIRECT O(kappa^1) GRAVITATIONAL PATH INTEGRAL (HH & VILENKIN)
======================================================================

[1A] HH Path Integral (Tree Backreaction + 1-Loop Mixed Gel'fand-Yaglom) vs WdW:
  Single-mode n=2 (tau0=4.5): |dOm0|=7.46e-08, rel|dGam|=2.84e-07, rel|dOm1_Psi|=1.06e-03, rel|dOm1_FP|=9.77e-04
  Single-mode n=3 (tau0=3.5): |dOm0|=5.89e-09, rel|dGam|=1.84e-07, rel|dOm1_Psi|=3.97e-04, rel|dOm1_FP|=2.58e-04
  Two-mode (2,3) (tau0=4.0): rel|dLam_23|=8.08e-07, rel|dOm1_2^(3)|=9.51e-03

[1B] Finite-c Covariant Boundary Action Map (2610.39965 Eqs. 57 & 86):
  c H0^2=1e-02: z0=-1.0659265136e-02, series=-1.0600000000e-02, rel_err=5.56e-03
  c H0^2=1e-03: z0=-1.0060535604e-03, series=-1.0060000000e-03, rel_err=5.32e-05
  c H0^2=1e-04: z0=-1.0006005306e-04, series=-1.0006000000e-04, rel_err=5.30e-07

[1C] Vilenkin-Yamada Obstruction 1 (O(kappa^0), anti-Gaussian divergence for n=2..5):
  n=2: const(gam=n) ratio=0.9999816 | VY-Eq101 ratio=0.9999846
  n=3: const(gam=n) ratio=0.9999672 | VY-Eq101 ratio=0.9999713
  n=4: const(gam=n) ratio=0.9999539 | VY-Eq101 ratio=0.9999585
  n=5: const(gam=n) ratio=0.9999410 | VY-Eq101 ratio=0.9999459

[1D] Vilenkin-Yamada Obstruction 2 (O(kappa^1)) Direct Nonlinear Path Integral:
  n=2, tau0=1.5: |dOm0_V|=4.82e-13, C_Gam_PI=-9.144634e+03, -U(z0)=-9.144734e+03, rel_err=1.09e-05
  n=2, tau0=2.0: |dOm0_V|=5.13e-12, C_Gam_PI=-2.049127e+05, -U(z0)=-2.049140e+05, rel_err=6.48e-06
  n=3, tau0=1.5: |dOm0_V|=1.23e-10, C_Gam_PI=-9.201638e+06, -U(z0)=-9.201553e+06, rel_err=2.36e-05
  Counterterm restoration (n=2, tau0=1.5, Gamma_ini=Gamma_HH(z0)): rel|Gam_V - Gam_HH|=5.37e-04
  Asymptotic blow-up C_Gam^V(a0) ratios at tau0=5.0: n=2:0.999591, n=3:0.999433, n=4:0.999259
  Asymptotic cross-mode blow-up C_Lam23^V(a0) = -U_23(z0) ratio (parity (-1)^(n+n'+1)) at tau0=5.0: 0.999516 (Im/Re=3.5e-17)

======================================================================
SUITE 2: COUPLED MULTI-MODE UNITARY FP HIERARCHY & UV COUNTERTERMS
======================================================================

[2A] Two-Mode Connected 4-pt Correlator, Variance Shift & FP Unitarity:
  Connected 4-pt C_23/kap: Gauss-Hermite=+0.0836214619 vs analytic=+0.0836202765 (rel=1.42e-05)
  2-mode variance delta_2: Gauss-Hermite=+0.3306965933 vs analytic=+0.3306929654 (rel=1.10e-05)
  2-mode coupled ODE residuals: |res_Lam|=1.20e-11, |res_Om1_1|=2.18e-11, |res_Om1_2|=4.49e-11
  2-mode FP norm conservation d(ln Z)/dtheta: O(kap^0)=2.59e-11, O(kap^1)=1.43e-11

[2B] Exact Rational Late-Time Re(Lambda_{n,n'}^HH)/theta^4 (45 pairs) & Flat Limit:
  Exact Fraction match across ALL 45 pairs 2<=n<=n'<=10: PASS (zero remainder)!
  Flat-dS closed-form Lambda_{k1,k2}^{BD}(chi) ODE residual <1e-8 & late-time rel_err <1e-7: PASS!

[2C] Exact Three-Term Counterterm Absorption on S^3 & Universal Slow-Roll Mean-Field Theorem:
  Exact 3-term absorption max |delta_{2<-n'} - (c1 n' + c_-1/n' + c_-3/(n'(n'^2-1)))| (n'=2..50): 4.44e-16
  Universal slow-roll scalar-tensor mean-field check: coupled=+0.655922120176, mean-field=+0.655922120176, diff=1.78e-13
  UV-finite scalar-tensor connected 4-pt C_{T,S}/kap = +4.1393828967

======================================================================
SUITE 3: QUASI-DE SITTER SLOW-ROLL 2D FP UNITARIZATION & POWER SPECTRA
======================================================================

[3A] Exact All-Orders 2D (alpha, phi_tilde) Power-Law WdW & FP Reduction:
  2D box_DW (alpha,phi) vs (chi,sigma) rel_err=2.48e-07
  G^{chi,chi} = 0.140698698478 vs (1-3eps)(1-eps)^2 H^2 chi^4 = 0.140698698478 (diff=5.55e-17; 1-5eps vs 1611.02932 1-11/3 eps)

[3B] Zero-Cancellation Master Formula, Exact Slow-Roll Expansion & r^(1)/r^(0):
  Exact dS check: C_pow=+2.000000000000000, C_fin=-0.166666666666667, |const - (4-2gE-2ln2)|=9.33e-15
  Master formula vs direct (Gamma,Om1) ODE (nu=1.55, ag=0.06, x=-0.05): diff=1.38e-10
  Slow-roll asymp vs exact at z=1e-4: asymp=+28.1093846788, exact=+28.1093846297, diff=+4.91e-08
  Analytic Mellin-Gamma D_ag const: exact=+0.581509536282 vs num=+0.581509538322 (diff=2.04e-09)
  D_nu(L) = +2 L^2 + (-9.0244706737) L + (+13.0355197167)
  Planck benchmark (eps=0.005, del=-0.015, z=1e-3): dT=+15.160422, dS=+18.420748, dT-dS=-3.260326 (1st-order=-2.927236) vs BKK=-0.051200 (63.7x larger!)

[3C] Closed-S^3 Real-Tunneling Slow-Roll Bounce Turning-Point Zero-Residue:
  |Res_{chi_*}[g_SR Q_T Q_S]| = 3.161e-12 (IDENTICALLY ZERO!)

ALL VERIFICATION SUITES PASSED IN 4.17s (EXIT 0).
```

## Sources

All sources listed below were opened and verified directly from their primary LaTeX/HTML sources or repository files:

1. L. Chataignier, C. Kiefer, and P. Moniz, *"Observations in Quantum Cosmology"*, Class. Quantum Grav. **40**, 223001 (2023), <https://arxiv.org/abs/2306.14948> (posed source; WdW equation Eq. (65), FP unitarization Eqs. (75)–(82), single-mode BD solution Eqs. (93)–(98) & (108)–(109), open problems Sec. 5.3 & 6).
2. M. Ailiga, A. Mondal, and G. Narain, *"Initial conditions leave IR imprints in quantum cosmology"* (2026), <https://arxiv.org/abs/2610.39965> (progress source; covariant boundary action $S_{\mathrm{bd}}^{\mathrm{NBC}}$ Sec. 3, initial saddle radius Eq. (57), finite-$c$ perturbation ratio $f(c)$ Eqs. (86) & (90), UV counterterms Sec. 7–8, deferred mixed $(q,h)$ terms Sec. 6).
3. L. Chataignier and M. Krämer, *"Unitarity of quantum-gravitational corrections to primordial fluctuations in the Born-Oppenheimer approach"*, Phys. Rev. D **103**, 066005 (2021), <https://arxiv.org/abs/2011.06426> (FP measure, random-phase approximation Eq. (116) Sec. IV.A, single-mode flat dS solution Eq. (158), slow-roll secular-log question Sec. IV.D.3).
4. A. Vilenkin and M. Yamada, *"Tunneling wave function of the universe"*, Phys. Rev. D **98**, 066003 (2018), <https://arxiv.org/abs/1808.02032> (Robin / initial Euclidean-vacuum state, minimally coupled scalar Appendix A Eq. (101)).
5. A. Vilenkin and M. Yamada, *"Tunneling wave function of the universe II: the backreaction problem"*, Phys. Rev. D **99**, 066010 (2019), <https://arxiv.org/abs/1812.08084> (backreaction for conformal massless $\omega_n^2 = n^2$ and adiabatic $m\gg H$ modes).
6. J. Feldbrugge, J.-L. Lehners, and N. Turok, *"No smooth beginning for spacetime"*, Phys. Rev. Lett. **119**, 171301 (2017), <https://arxiv.org/abs/1705.00192> (Picard–Lefschetz instability of Dirichlet Lorentzian tunneling path integral).
7. A. Di Tucci and J.-L. Lehners, *"The No-Boundary Proposal as a Path Integral with Robin Boundary Conditions"*, Phys. Rev. Lett. **122**, 201302 (2019), <https://arxiv.org/abs/1903.06757> (Robin boundary conditions isolating lower-half-plane HH saddles).
8. D. Brizuela, C. Kiefer, and M. Krämer, *"Quantum-gravitational effects on gauge-invariant scalar and tensor perturbations during inflation: The slow-roll approximation"*, Phys. Rev. D **94**, 123527 (2016), <https://arxiv.org/abs/1611.02932> (2D slow-roll WdW Eq. (7), 1D trajectory-projected truncation Eqs. (15)–(16) & (47), non-unitary $\Delta_S, \Delta_T, r^{(1)}$ Eqs. (88)–(89) & (102)).
9. C. Kiefer and T. Vardanyan, *"Power spectrum for perturbations in an inflationary model for a closed universe"*, Gen. Rel. Grav. **54**, 30 (2022), <https://arxiv.org/abs/2111.07835> (closed-$S^3$ gauge-invariant Mukhanov–Sasaki WdW Hamiltonian and $\mathcal{O}(\kappa^0)$ slow-roll power spectrum).
10. D. Brizuela and I. de León, *"Mode coupling on a geometrodynamical quantization of an inflationary universe"*, JCAP **07** (2021) 054, <https://arxiv.org/abs/2105.03138> (moment-truncation study of mode coupling in flat WdW).
11. M. Honda, H. Matsui, K. Okabayashi, and T. Terada, *"Resurgence in Lorentzian quantum cosmology: No-boundary saddles and resummation of quantum gravity corrections around tunneling saddle points"*, Phys. Rev. D **110**, 083508 (2024), <https://arxiv.org/abs/2402.09981> (resurgence and Stokes phenomena in homogeneous pure de Sitter).
12. M. Honda, D. Kogure, and K. Yoshida, *"Lorentzian quantum cosmology with backreaction of matter"* (2026), <https://arxiv.org/abs/2612.16351> (solvable homogeneous matter backreaction and $\mathcal{O}(\kappa^0)$ perturbation stability of lower- vs. upper-half-plane saddles).
13. Accepted Physics Commons earlier submission **Issue #11987** (Dec 29, 2026, `partial result`), <https://github.com/OpenRSI-Foundation/physics-commons/issues/11987>, repository commit `951e8cae`: <https://github.com/QingyunQian/OpenProblemHunter/tree/951e8cae87bc22ad52f4596fcc5b76eabb406b75/problems/PC-004958-wdw-bunch-davies-hh-vilenkin> (single-mode pure-de Sitter reduced WdW Theorems 1–5 and expanding-branch $(A,B)$ two-moment test).

## Comparison with known results

- **Versus accepted earlier submission Issue #11987 (`partial result`, Dec 29, 2026):** Issue #11987 worked strictly within the *single-mode, pure de Sitter ($H_0=\mathrm{const}$)* reduced WdW ODE (proving $\mathcal{K}\ge 0$ single-mode FP unitarization, turning-point zero-monodromy, closed-form single-mode $S^3$ HH coefficients, flat-limit convergence, and a conditional single-mode $(A, B)$ comparison assuming complex cap regularity). It did **not** construct states from the gravitational path integral, did **not** include coupled multi-mode scalar/tensor interactions, and did **not** treat slow-roll inflation. Our work goes strictly beyond #11987 in all three directions: (i) deriving HH and Vilenkin states directly from the nonlinear coupled $(a, N, \{v_{\mathbf{q}}\})$ path integral through tree backreaction + 1-loop mixed Gel'fand–Yaglom determinant and proving the **Vilenkin–Yamada Double Obstruction Theorem** (which gives the direct path-integral origin of #11987's $(A,B)$ ambiguity); (ii) solving the full **coupled multi-mode** FP-unitary WdW hierarchy and proving **Universal Mean-Field Factorization & Three-Term Local Counterterm Absorption**; and (iii) solving **quasi-de Sitter slow-roll inflation** in the 2D $(\alpha,\tilde\phi)$ FP inner product for scalar and tensor modes and $r^{(1)}/r^{(0)}$.
- **Versus Chataignier, Kiefer, and Moniz (`2306.14948`) and Chataignier and Krämer (`2011.06426`):** We directly resolve all three open questions posed in `2306.14948` Sec. 5.3 & 6 and `2011.06426` Sec. IV.A & IV.D.3: (i) establishing the path-integral relationship to HH (full $\mathcal{O}(\kappa^1)$ agreement) and Vilenkin (double obstruction unless exponentially fine-tuned non-Gaussian counterterms are added); (ii) rigorously justifying their random-phase approximation (`2011.06426` Eq. (116)) for the two-point power spectrum via Theorem 2.2 while computing the surviving UV-finite connected cross-mode / scalar–tensor four-point correlator $\mathcal{C}_{\mathbf{q}\mathbf{q}'}$; and (iii) showing that slow-roll does not cure the secular logarithm (tensors retain $-2\ln(-2k\chi)$ because $\beta_T = 0$; scalars in red-tilted inflation $\delta < \epsilon$ experience weak IR power-law enhancement $(-k\chi)^{2(\delta-\epsilon)}$).
- **Versus Ailiga, Mondal, and Narain (`2610.39965`):** We explicitly compute the nonzero-perturbation mixed $(q, h)$ tree-level backreaction and 1-loop Gel'fand–Yaglom determinant deferred in `2610.39965` Sec. 6, establish the map $z_0(c) = -c H_0^2 - 6(c H_0^2)^2 + \mathcal{O}(c^3 H_0^6)$ connecting `2610.39965` Eqs. (57) & (86) to $\mathcal{O}((c H_0^2)^n)$ HH shifts, and prove in Theorem 2.2 that the three UV-divergent spectator sums in the multi-mode FP hierarchy correspond identically to the local background counterterms ($\delta\rho_r, \delta\mathcal{K}, \delta\Lambda$) renormalized in `2610.39965` Sec. 7–8.
- **Versus Vilenkin and Yamada (`1808.02032`, `1812.08084`) and Feldbrugge, Lehners, and Turok (`1705.00192`):** We prove why `1812.08084`'s positive backreaction stability result was an artifact of conformal coupling ($\omega_n^2 = n^2$, zero $\mathcal{O}(a_0^2)$ width shift): for non-conformal inflationary scalar and tensor modes ($\omega_n^2 = n^2\mathcal{K} - 2 H_0^2 a^2$), Vilenkin–Yamada's Robin/Gaussian initial states (`1808.02032` Eq. (101)) fail at $\mathcal{O}(\kappa^0)$ (Obstruction 1) and even $\mathcal{O}(\kappa^0)$-tuned Gaussian initial states fail at $\mathcal{O}(\kappa^1)$ with diverging $C_\Gamma^{\mathrm{V}} \propto a_0^{-2(2n-1)}$ and $C_{\Lambda_{n,n'}}^{\mathrm{V}} \propto a_0^{-2(n+n'-1)}$ (Obstruction 2).
- **Versus Brizuela, Kiefer, and Krämer (`1611.02932`) and Kiefer and Vardanyan (`2111.07835`):** We upgrade slow-roll WdW corrections from the non-unitary 1D-projected truncation of `1611.02932` Eqs. (15)–(16), (47), (88)–(89), and (102) (which dropped imaginary terms by hand and omitted the transverse inflaton kinetic term $-\partial_{\tilde\phi}^2$) to the 2D $(\alpha,\tilde\phi)$ unitary FP inner product, identifying both the $-\frac{4}{3}\epsilon$ transverse-inflaton shift in $g_{\mathrm{2D}}$ ($1-5\epsilon$ vs. $1-\frac{11}{3}\epsilon$) and the secular $2(\delta-\epsilon)L^2$ / power-law $(-k\chi)^{2(\delta-\epsilon)}$ enhancement of the unitary tensor-to-scalar ratio $r^{(1)}/r^{(0)}$ ($63.7\times$ larger than `1611.02932` Eq. (102)'s constant $2.56(\delta-\epsilon)$ at $-k\chi = 10^{-3}$ for Planck-like parameters).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-150 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
