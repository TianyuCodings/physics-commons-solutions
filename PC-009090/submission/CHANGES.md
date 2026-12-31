# Summary of Revisions for PC-009090 (Issue #15198)

This revision directly addresses both numbered reviewer requests on GitHub issue `#15198`, replaces the inaccurate Eq. (18) with the exact two-break quadratic boundary-value solution (verified by two independent spectral solvers plus exact large-separation and contact-limit asymptotics), retracts the unconditional "zero fitted parameters / within 2.9% of Monash" claim in favor of a full parametric sensitivity audit, and strengthens numerical quadrature and consistency checks across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1
> *Please correct Eq. (18) (Section 4.1) and the hadron widths derived from it: the endpoint term (kappa/2) times the integral of (d z/d theta)^2 is not invariant under the bipolar conformal map, so 2+arccosh(...) is only a strict lower bound (for two radii 0.3/0.18 GeV^-1 at separation 0.85 fm, minimising the quadratic action numerically gives about 3.91 in place of 3.49, and near contact it does not tend to 2). Solving that boundary-value problem, or restating Eq. (18) as a large-separation approximation with its error, would settle it.*

### How it was addressed
1. **Corrected Eq. (18) into exact BVP Eqs. (18a)–(18g) in Section 4.1 and Result item 3:**
   - Derived explicitly why the bulk Dirichlet integral $\frac{\kappa}{2}\int_\Omega |\nabla z|^2 d^2x$ is conformally invariant under the bipolar map $\zeta = \sigma + i\eta = \ln\frac{u+c}{u-c}$, whereas the physical-angle endpoint terms $\frac{\kappa}{2}\sum_{i=1,2}\int_0^{2\pi}(\partial_{\theta_i} z)^2 d\theta_i$ are **not** conformally invariant because $|d\theta_i/d\eta| = \frac{\sinh\sigma_i}{\cosh\sigma_i - \cos\eta}$, transforming each endpoint term to $\int_{-\pi}^{\pi}(\coth\sigma_i - \operatorname{csch}\sigma_i\cos\eta)(\partial_\eta z)^2 d\eta$ (Eq. (18b)).
   - Proved strict two-sided analytic bounds for all finite separations $\ell_h > R_1 + R_2$ (Eq. (18c)):
     $$2 + \Sigma \;<\; \Lambda_{\rm had}(\ell_h; R_1, R_2) \;<\; \Sigma + \coth\sigma_1 + \coth\sigma_2, \qquad \Sigma \equiv \operatorname{arccosh}\!\left(\frac{\ell_h^2 - R_1^2 - R_2^2}{2 R_1 R_2}\right),$$
     since bulk equality ($\partial_\eta z = \text{const}$) and physical-angle Cauchy–Schwarz endpoint equality ($\partial_{\theta_i} z = \text{const}$) are mutually incompatible for all finite $\sigma_i < \infty$.
2. **Solved the exact two-break quadratic BVP to machine precision by two independent methods (`verify.py` Suite 3b):**
   - **Method A (Exact Bipolar Spectral Tridiagonal Solver):** Minimizes the exact closed-form symmetric positive-definite block-tridiagonal Fourier functional $\Lambda[x, y]$ (Eq. (18d)), converging to 15 digits by $N=20$.
   - **Method B (Independent Euclidean-Plane Multipole/Laurent Solver):** Solves $\nabla^2 z = 0$ and $(\partial_{\theta_i}^2 + R_i\partial_{r_i})z = \operatorname{Im}(-R_i^2 e^{2i\theta_i} H''(u)) = 0$ directly on both circles without bipolar coordinates (EOM residual $\le 2.3\times 10^{-11}$).
   - **Exact cross-check (including the reviewer's benchmark):** Both solvers agree to $\le 1.8\times 10^{-15}$ on all 7 test geometries. For $R_1 = R_2 = 0.30/0.18\,\mathrm{GeV}^{-1}$ at $\ell_h = 0.85\,\mathrm{fm}$:
     - Exact BVP: $\Lambda_{\rm had} = 3.907544171215$ (matching the reviewer's $\approx 3.91$) vs. lower bound $3.494120$ (reviewer's $3.49$) and upper bound $4.651724$.
     - At $\ell_\rho = 0.775/0.18\,\mathrm{GeV}^{-1} = 0.8496\,\mathrm{fm}$: $\Lambda_{\rm had} = 3.906624577706$ vs. lower bound $3.492642$.
3. **Derived both exact large-separation asymptotics and exact contact limit (`verify.py` Suite 3b):**
   - **Large separation ($\ell_h \gg R_1, R_2$):** Proved $\Lambda_{\rm had} - (2+\Sigma) = \frac{R_1^2+R_2^2}{\ell_h^2} + \frac{\frac{2}{3}(R_1^4+R_2^4)+2R_1^2R_2^2}{\ell_h^4} + \mathcal{O}(\ell_h^{-6})$ (Eq. (18e)), and that combining with $\Sigma$ cancels **both** the $\mathcal{O}(R^2/\ell_h^2)$ term and the $R_1^2 R_2^2/\ell_h^4$ cross-term identically, yielding
     $$\Lambda_{\rm had}(\ell_h; R_1, R_2) = 2 + \ln\!\left(\frac{\ell_h^2}{R_1 R_2}\right) + \frac{R_1^4 + R_2^4}{6\,\ell_h^4} + \mathcal{O}\!\left(\frac{R^6}{\ell_h^6}\right) \qquad \text{(Eq. (18f))}.$$
   - **Near contact ($\ell_h \to (R_1 + R_2)^+$):** Proved via the $c \to 0^+$ continuum limit that $\Lambda_{\rm had}$ does **not** tend to $2$, instead solving a continuum Riccati ODE $u'(q) = u(q)^2 - (1 + 2\tanh q / q)$ ($u(\infty) = 1$) for equal radii (Eq. (18g)), giving
     $$\Lambda_{\rm had}(2R^+; R, R) = 2 u(0) = 3.410227190540 \in (2,\, 2\sqrt{3})$$
     (cross-checked at $\ell_h = 2R + 10^{-3}R$: $3.411180$), and for unequal radii via a singularity-free rotated $(+,-)$ Neumann-to-Dirichlet $2\times 2$ Riccati ODE ($3.4470$ [$3.44696207$] at $R_2/R_1 = m_s/m_u = 1.4045$; $3.5625$ [$3.56246948$] at $R_2/R_1 = 2.0$, matching the scalar equal-radii ODE to $1.9\times 10^{-13}$ and bipolar $\epsilon = 10^{-3}$ cross-check).
4. **Recomputed all two-break hadron widths (`verify.py` Suite 4c; $\kappa_0 = 0.18\,\mathrm{GeV}^2$, fiducial $m_u = 0.30\,\mathrm{GeV}$, $m_s = 0.4214\,\mathrm{GeV}$):**

   | Hadron | $\ell_h$ (fm) | Old $\Lambda_{\rm LB}$ | Corrected $\Lambda_{\rm ex}$ | LB error in $\Lambda$ | Old $\sqrt{\langle p_{\perp,h}^2\rangle}$ (GeV) | Corrected $\sqrt{\langle p_{\perp,h}^2\rangle}$ (GeV) |
   |---|---:|---:|---:|---:|---:|---:|
   | $\rho(770)\,[u\bar u]$ | 0.850 | 3.4926 | **3.9066** | $-10.60\%$ | 0.4473 | **0.4731** |
   | $K^*(892)\,[u\bar s]$ | 0.978 | 3.3669 | **3.8523** | $-12.60\%$ | 0.4392 | **0.4698** |
   | $\phi(1020)\,[s\bar s]$ | 1.117 | 3.2721 | **3.7773** | $-13.38\%$ | 0.4330 | **0.4652** |
   | $a_2(1320)\,[u\bar u]$ | 1.445 | 4.8474 | **4.9611** | $-2.29\%$ | 0.5270 | **0.5332** |
   | $\rho_3(1690)\,[u\bar u]$ | 1.852 | 5.3899 | **5.4566** | $-1.22\%$ | 0.5557 | **0.5591** |

   We also added the explicit $m_u$-dependence of these exact two-break hadron widths ($m_u = 0.10, 0.20, 0.30, 0.33, 0.45\,\mathrm{GeV}$), noting that non-overlapping classical breakup disks require $m_u < m_\rho/2 = 0.388\,\mathrm{GeV}$ for $\rho(770)$.

---

## Reviewer Request 2
> *Please revise the claim of agreement with Monash within 2.9% with zero fitted parameters (Result item 4): rerunning verify.py with the light-quark mass m_u = 0.10, 0.20 and 0.45 GeV in place of 0.30 gives u/d widths of about 0.375, 0.359 and 0.328 GeV. Please state this dependence, or give an independent reason that fixes m_u.*

### How it was addressed
1. **Retracted the unconditional "zero fitted parameters / within 2.9% of Monash" claim** across `Result` (item 4), `Which open part`, `Derivation` (Sec. 5), and `Comparison with known results`.
2. **Stated plainly why $m_u$ is not fixed within EST:** Following `arXiv:2606.06668` (Sec. 2) and `arXiv:2005.06219` (Sec. 3), the endpoint mass $m_q$ is an external, scheme-dependent dressed quark-plus-gluonic-endpoint matching parameter not fixed from first principles within EST alone (and the expanding-tube average also uses Monash Lund kinematic parameters $a = 0.68, b = 0.98\,\mathrm{GeV}^{-2}$ and static lattice tension $\kappa_0 = 0.18\,\mathrm{GeV}^2$). While semiclassical thin-wall reliability ($B_0 = \pi m_u^2/\kappa_0 \gtrsim 1$) favors $m_u \gtrsim 0.24\,\mathrm{GeV}$ and non-overlapping $\rho(770)$ breakup disks require $m_u < 0.388\,\mathrm{GeV}$, this brackets only a phenomenological window rather than fixing a unique value.
3. **Upgraded expanding-tube quadrature and added a full $m_u$ and $\kappa_0$ sensitivity audit (`verify.py` Suite 4b):** Replaced the coarse uniform $\Gamma$-grid and uniform-$a$ trapezoidal quadrature with converged nested Gauss–Legendre quadrature in $(u = \sqrt{\Gamma}, a)$ using the analytic Jacobian $dP_\perp/da$ (with exact root-finding split-domain tail evaluation), confirming the exact reviewer numbers and mapping the full dependence at $\kappa_0 = 0.18\,\mathrm{GeV}^2$:

   | $m_u$ (GeV) | $B_0 = \pi m_u^2/\kappa_0$ | $R_0$ (fm) | $\sqrt{\langle P_\perp^2\rangle_{\rm NL}}$ (GeV) | vs. Monash `0.335 GeV` | $\gamma_2^{\rm NL}$ | $m_s(m_u)$ (GeV) | $\sqrt{\langle P_\perp^2\rangle_{\rm NL,s}}$ (GeV) | $s/u$ width ratio |
   |---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | 0.050 | 0.044 | 0.055 | 0.3822 | $+14.08\%$ | $-0.0413$ | 0.3001 | 0.3451 | 0.9031 |
   | 0.100 | 0.175 | 0.110 | **0.3750** | $+11.95\%$ | $-0.0304$ | 0.3123 | 0.3435 | 0.9160 |
   | 0.200 | 0.698 | 0.219 | **0.3595** | $+7.33\%$ | $-0.0101$ | 0.3571 | 0.3378 | 0.9396 |
   | 0.250 | 1.091 | 0.274 | 0.3521 | $+5.11\%$ | $-0.0021$ | 0.3873 | 0.3342 | 0.9492 |
   | 0.300 | 1.571 | 0.329 | **0.3451** | $+3.03\%$ | $+0.0042$ | 0.4214 | 0.3304 | 0.9573 |
   | 0.330 | 1.901 | 0.362 | 0.3412 | $+1.85\%$ | $+0.0070$ | 0.4432 | 0.3281 | 0.9616 |
   | 0.380 | 2.520 | 0.417 | 0.3351 | $+0.02\%$ | $+0.0104$ | 0.4816 | 0.3243 | 0.9677 |
   | 0.450 | 3.534 | 0.493 | **0.3274** | $-2.27\%$ | $+0.0125$ | 0.5386 | 0.3191 | 0.9747 |

   - Exact Monash crossing occurs at $m_u^* = 0.3806\,\mathrm{GeV}$ ($B_0 = 2.529$).
   - Threshold sensitivity at $m_u = 0.30\,\mathrm{GeV}$: $R_{\rm eff} > 1.25 R_0 \implies 0.3451\,\mathrm{GeV}$ vs. $R_{\rm eff} > 1.01 R_0 \implies 0.3443\,\mathrm{GeV}$.
   - Static tension sensitivity at $m_u = 0.30\,\mathrm{GeV}$: $\kappa_0 = 0.16, 0.18, 0.20\,\mathrm{GeV}^2 \implies \sqrt{\langle P_\perp^2\rangle_{\rm NL}} = 0.3288, 0.3451, 0.3601\,\mathrm{GeV}$.
   - Also added flavor-ratio sensitivity at $A = 0.20$ (`verify.py` Suite 5): $(s/u)_{\rm NL} = 0.2933, 0.3203, 0.3706$ ($1.35\times, 1.48\times, 1.71\times$ baseline) for $m_u = 0.20, 0.30, 0.45\,\mathrm{GeV}$, and $0.3151$ ($1.45\times$) at the updated $SU(3)$ lattice axion mass fit $m_a = 1.812\sqrt{\kappa_0}$ (`arXiv:2411.03435`).
   - Narrowed the headline claim cleanly: dynamical Nambu–Goto drag robustly bridges the $-28.5\%$ gap between static-lattice uniform-field Lund ($\sigma_0 = 0.239\,\mathrm{GeV}$) and the Monash scale (`0.335 GeV`), giving $0.327\text{--}0.375\,\mathrm{GeV}$ across $m_u \in [0.10, 0.45]\,\mathrm{GeV}$ (and $0.327\text{--}0.352\,\mathrm{GeV}$ across the semiclassical window $m_u \in [0.25, 0.45]\,\mathrm{GeV}$), with exact agreement dependent on the external dressed light-quark mass $m_u$.

---

## Additional Precision Fixes & Quality Improvements
- **Exact destructive-phase fold bifurcation (Result item 2, Sec. 3, Suite 2):** Replaced the earlier unverified estimate $A_{\rm crit} \approx 0.063$ with exact mean-radius ($c_0$) continuation at $M=128, K=20$, locating the true saddle-node fold bifurcation at $A_{\rm crit} = 0.07271$ ($B_{\rm crit} = 3.4608$, $r(0) = 2.102/\sqrt{\kappa}$, $r(\pi/2) = 1.255/\sqrt{\kappa}$, EOM residual $1.6\times 10^{-10}$) and verifying the breathing-mode Jacobian eigenvalue sign reversal across the turning point.
- **Singularity-free contact-limit ODE, nested Gauss–Legendre helicoid quadrature, and charm convergence (`verify.py` Suites 3b, 4a–4b, 5):** Eliminated the $\mathcal{O}(k_{\min})$ truncation/cancellation error in the unequal-radii contact limit by switching to the rotated $(+,-)$ Neumann-to-Dirichlet $2\times 2$ Riccati ODE (matching the scalar equal-radii ODE to $1.9\times 10^{-13}$), upgraded helicoid momentum integrals to exact-Jacobian Gauss–Legendre quadrature with exact root-finding tails, and added an $M=128/K=24$ spectral convergence cross-check for the hardest charm bounce ($|B_{96} - B_{128}| = 1.46\times 10^{-13}$).
- **Exact helicoid energy conservation statement (Section 4.2 & Suite 3c):** Replaced the approximate $\mathcal{O}(a^2)$ finite-strip energy-balance remark with the exact all-orders relativistic helicoid identity $\Delta E = \frac{2[m_q R_\star - \kappa(R_\star^2 - a^2)]}{\sqrt{R_\star^2 - a^2}} + 2\kappa(\sqrt{R_{\rm eff}^2 - a^2} - R_{\rm eff})$ (verified to $1.15\times 10^{-16}$ as $R_{\rm eff} \to \infty$).
- **Primary-source citations, equation numbers, and portability:** Corrected all cited equation numbers against the primary arXiv LaTeX sources (`arXiv:2606.06668` Eqs. (2.15), (4.28), (6.6)/(6.8), (6.18); `arXiv:2005.06219` Eq. (5)), corrected the Kress $K_1(u)$ singularity splitting to include the $1/u$ pole, added explicit Monash 2013 citation (`arXiv:1404.5630`), noted the updated $SU(3)$ lattice axion mass $m_a = 1.812(16)\sqrt{\kappa_0}$ alongside $1.85\sqrt{\kappa_0}$ from `arXiv:2411.03435`, clarified the $gE = \kappa_0$ vs. $gE = 2\sigma$ convention in Wong–Wang–Wu (`arXiv:hep-ph/9412357`), removed all absolute local paths, and updated the GitHub prior-submissions record to reference issue `#15198`.
