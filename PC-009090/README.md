# PC-9090: Quark-pair production in a finite expanding confining flux tube

## Result

Within the $(3+1)$-dimensional semiclassical effective string theory (EST) of a confining QCD flux tube with massive quark endpoints and the lattice-observed worldsheet axion (`arXiv:2606.06668`, `arXiv:0808.1693`, `arXiv:2411.03435`), we determine the non-uniform, finite-length, and transverse-momentum-dependent pair-production rate and confront it against the uniform-field Lund/Schwinger kernel $\exp[-\pi(m_q^2+p_\perp^2)/\kappa]$ using published lattice-QCD ($\kappa_0 = 0.18\,\mathrm{GeV}^2$, $m_a = 1.85\sqrt{\kappa_0}$) and LEP/PYTHIA Monash 2013 (`StringPT:sigma = 0.335 GeV`, $a = 0.68$, $b = 0.98\,\mathrm{GeV}^{-2}$, $P(s:u/d) = 0.217$; `arXiv:2005.06219`) inputs. Our main quantitative findings are fourfold:

1. **Exact boundary reduction and all-orders-in-$m_a R$ worldsheet-axion bounce (closing the $m_a R \ll 1$ restriction of `arXiv:2606.06668`, Secs. 6–7):** Applying Green's second identity on the Euclidean Schwinger–Keldysh strip reduces Eq. (4.24) of `arXiv:2606.06668` identically for *any* hole boundary $\partial\mathcal{D}$ to
   $$\delta B_a[\partial\mathcal{D}] = -\frac{1}{2}\int_{\partial\mathcal{D}} ds\, a_E^{(b)}\,\partial_{n_{\rm out}} a_E^{(0)},$$
   proving contour-parameter $T$-independence identically for all $T/2 > \max_{\partial\mathcal{D}}|\tau|$. On a circular hole of radius $R$ with background expansion $a_E^{(0)}(r,\theta) = \sum_{n\in\mathbb{Z}} c_n I_{|n|}(m_a r) e^{in\theta}$, the Bessel Wronskian gives the closed-form all-orders identity
   $$\delta B_a(z) = \pi \sum_{n=-\infty}^{\infty} c_n c_{-n} \frac{I_{|n|}'(z)}{K_{|n|}'(z)}, \qquad z \equiv m_a R.$$
   For any traveling wave $a^{(0)}(t,x) = A\cos(kx-\omega_k t+\phi)$, worldsheet boost invariance cancels the rapidity $\eta_k = \operatorname{arcsinh}(k/m_a)$ identically, leaving $\delta B_a^{(\mathrm{trav})}(z,\phi) = \pi A^2[\mathcal{F}_{\rm avg}(z) + \cos(2\phi)\mathcal{F}_{\rm osc}(z)]$ with $\mathcal{F}_{\rm avg}(z) = \frac{1}{2}\sum_n (-1)^n I_{|n|}'(z)/K_{|n|}'(z) \sim \frac{1}{4}z^2$ ($z\ll 1$) and $\mathcal{F}_{\rm osc}(z) = \frac{1}{2}\sum_n I_{|n|}'(z)/K_{|n|}'(z) \sim -\frac{3}{4}z^2$ ($z\ll 1$) crossing over at large $z$ to exponential dynamical assistance $\mathcal{F}_{\rm osc}(z) \sim -\sqrt{z/(4\pi)}\,e^{2z}$. At realistic QCD $z = 1.85$ ($m_q = \sqrt{\kappa_0}$), the peak-phase circular enhancement is already $6.48\times$ the long-wavelength approximation of `arXiv:2606.06668`.

2. **Full nonlinear free-boundary bounce, Keldysh Gaussian-to-quasi-linear mass crossover, and finite-tube standing-wave catalysis:** Solving the fully coupled nonlinear free-boundary curvature equation $m_q k(s) = \kappa + \frac{1}{2}(\partial_s a_E^{(b)})^2 + \frac{1}{2}m_a^2 (a_E^{(b)})^2$ with a Kress spectral Nyström boundary-integral solver (verified to $3.7\times 10^{-14}$ on a circle, $1.1\times 10^{-10}$ against Hadamard shape derivatives on deformed curves, and $5.8\times 10^{-10}$ EOM residual at $M=128$) reveals three non-perturbative phenomena controlled by the worldsheet Keldysh parameter $\gamma_a \equiv m_a m_q / \kappa \approx 1.85\,m_q/\sqrt{\kappa}$:
   - *Self-regulating backreaction and Gaussian-to-quasi-linear crossover:* Fixed-radius perturbation theory overshoots to unphysical $B < 0$ at $A \gtrsim 0.30$ ($m_q=\sqrt{\kappa}$), whereas nonlinear boundary backreaction shrinks the nucleation half-separation $r(0)$ (saturating at $r(0)_{\max} \approx 0.7315/\sqrt{\kappa}$ near $m_q \approx 2\sqrt{\kappa}$ for $A=0.20$) and elongates the bounce along $\tau$ ($r(\pi/2)/r(0) = 1.76$ at $m_q=3\sqrt{\kappa}$). Consequently $B_{\rm NL}(m_q)$ crosses over from Lund-Gaussian $\pi m_q^2/\kappa$ at $\gamma_a \ll 1$ to quasi-linear multiphoton/Boltzmann-like scaling $B_{\rm NL}(m_q) \sim (4m_q/m_a)\ln[\text{const}\cdot\sqrt{m_q/m_a}/A]$ at $\gamma_a \gg 1$ (e.g., at $A=0.20, m_q=3\sqrt{\kappa}$: $B_0 = 28.274$, `2606.06668` LW gives $B_{\rm LW} = 26.463$, while the full nonlinear bounce gives $B_{\rm NL} = 13.905$, a $7.93\times$ larger exponent reduction).
   - *Finite-tube standing-wave enhancement:* On a finite tube of length $L$, quantized standing waves $k_1 = \pi/L$ break boost invariance and raise the effective Keldysh parameter to $\gamma_a(L) = \sqrt{m_a^2 + (\pi/L)^2}\,m_q/\kappa$, monotonically lowering $B_{\rm NL}$ as $L$ decreases ($2.5152 \to 2.2463$ from $L\sqrt{\kappa}=100$ to $2.0$ at $m_q=\sqrt{\kappa}, A=0.20$), whereas the local long-wavelength formula is blind to $L$.
   - *Destructive-phase saddle annihilation:* At the peak-suppression phase $\phi = \pi/2$ ($m_q=\sqrt{\kappa}, m_a=1.85\sqrt{\kappa}$), the real bounce expands and terminates in a saddle-node bifurcation near $A_{\rm crit} \approx 0.063$, localizing tunneling toward constructive phases.

3. **Exact nonlinear $(3+1)$-D Nambu–Goto helicoid bounce and finite-strip conformal theorem for transverse momentum $P_\perp$ (resolving the small-$p_\perp^2$ limitation noted in Footnote 8 of `arXiv:2606.06668`):** Expressing the fragment transverse-momentum probability distribution as the Fourier transform $\mathcal{P}(P_\perp) = \int \frac{d(\Delta z)}{2\pi} e^{-i P_\perp \Delta z} Z_{\rm bounce}(\Delta z)/Z_{\rm bounce}(0)$ of the Euclidean slit-twist partition function on a finite string of length $L$ with Neumann ends yields:
   - *Exact finite-strip quadratic theorem:* On the finite strip $|x| \le L/2$ punctured by a circular bounce of radius $R$, the quadratic effective tension factor $\lambda_{\rm strip}(L/R) = \pi\langle P_\perp^2\rangle_{\rm quad}/\kappa$ has an identically vanishing $\mathcal{O}((R/L)^2)$ correction and exact fourth-order coefficient $2/27$:
     $$\lambda_{\rm strip}\!\left(\frac{L}{R}\right) = 1 + \ln\!\left(\frac{2L}{\pi R}\right) + \frac{2}{27}\left(\frac{\pi R}{2L}\right)^4 + \mathcal{O}\!\left(\frac{R^6}{L^6}\right).$$
     For a two-break finite hadron segment of length $\ell_h$ bounded by quark breakup radii $R_1, R_2$ on an infinite string, the exact bipolar conformal modulus removes the IR cutoff completely: $\langle P_{\perp,h}^2\rangle = \frac{2\kappa}{\pi}\bigl[1 + \frac{1}{2}\operatorname{arccosh}\frac{\ell_h^2 - R_1^2 - R_2^2}{2 R_1 R_2}\bigr]$.
   - *Exact nonlinear minimal-surface helicoid saddle:* On the annulus $R \le r \le R_{\rm eff}$ ($R_{\rm eff} = 2L/\pi$), the imaginary helicoid $z(r,\theta) = -i a\theta$ solves the full nonlinear $(3+1)$-D Nambu–Goto + massive-endpoint Euler–Lagrange equations identically, giving $\kappa(R^2-a^2) = m_q R$ and $P_\perp(a) = \frac{m_q a}{\sqrt{R^2-a^2}} + \kappa a \ln\frac{R_{\rm eff}+\sqrt{R_{\rm eff}^2-a^2}}{R+\sqrt{R^2-a^2}}$ (with exact relativistic split between quark recoil and dragged string momentum). Its small-$P_\perp$ expansion proves exact non-Gaussianity and mass–$P_\perp$ non-factorization:
     $$B_{\rm NG}(m_q, P_\perp; L) = \frac{\pi m_q^2}{\kappa} + \frac{\pi P_\perp^2}{\kappa\lambda_{\rm eff}} + \frac{\pi\bigl[5+(R_0/R_{\rm eff})^2\bigr]}{8\kappa m_q^2 \lambda_{\rm eff}^4} P_\perp^4 + \mathcal{O}(P_\perp^6), \qquad \lambda_{\rm eff} = 1 + \ln\!\left(\frac{\kappa R_{\rm eff}}{m_q}\right),$$
     together with a finite-tube spinodal momentum ceiling $P_{\rm crit}(L)$ (e.g., $P_{\rm crit} = 0.707\,\mathrm{GeV}$ at $L = 2.0\,\mathrm{fm}$).

4. **Physical breakup diagnostics testing uniform-field Lund accuracy:**
   - *Resolution of the static-lattice vs. Monash $p_\perp$-width discrepancy:* Using the *static lattice tension* $\kappa_0 = 0.18\,\mathrm{GeV}^2$ alone (where uniform-field Lund yields $\sigma_0 = \sqrt{\kappa_0/\pi} = 0.2394\,\mathrm{GeV}$, $-28.5\%$ below LEP/Monash `0.335 GeV`) and averaging our nonlinear helicoid distribution over the expanding-tube Lund proper-time distribution $P(\Gamma) \propto \Gamma^a e^{-b\Gamma}$ ($a=0.68, b=0.98\,\mathrm{GeV}^{-2}$, $L(\tau)=2\sqrt{\Gamma}/\kappa_0$) yields $\sqrt{\langle P_\perp^2\rangle_{\rm NL}} = 0.3448\,\mathrm{GeV}$ ($\kappa_{\rm eff}^{(p_\perp)} = 0.3734\,\mathrm{GeV}^2$) for $u/d$ with **zero fitted $p_\perp$ parameters** — within $2.9\%$ of PYTHIA Monash (`0.335 GeV`, $\kappa_{\rm tune} = 0.3526\,\mathrm{GeV}^2$). Moreover, fixed-$L$ platykurtic steepening ($\gamma_2 = -0.267$ at $L=1.0\,\mathrm{fm}$ to $-0.058$ at $3.0\,\mathrm{fm}$) nearly cancels expanding-tube length-mixing leptokurtosis ($\gamma_2^{\rm quad} = +0.0273$), leaving a near-Gaussian inclusive $u/d$ spectrum ($\gamma_2^{\rm NL} = +0.0062$) while producing $+39\%$ to $+59\%$ non-Gaussian tail excesses at $P_\perp = 1.2\,\mathrm{GeV}$ for strange quarks and breaking mass–$P_\perp$ factorization ($\sqrt{\langle P_\perp^2\rangle_s}/\sqrt{\langle P_\perp^2\rangle_u} = 0.958$ from ground-state drag alone, opposite in sign to axion/early-time selection).
   - *Identified-hadron and flavor-ratio diagnostics:* Two-break bipolar widths predict mass-ordered hadronic $\sqrt{\langle p_{\perp,h}^2\rangle}$ rising from $0.447\,\mathrm{GeV}$ ($\rho(770)$) and $0.433\,\mathrm{GeV}$ ($\phi(1020)$) to $0.556\,\mathrm{GeV}$ ($\rho_3(1690)$). Under lattice worldsheet axions ($m_a = 1.85\sqrt{\kappa_0}$, $A = 0.20$), nonlinear Keldysh assistance enhances strangeness $s/u$ from $0.217 \to 0.320$ ($1.48\times$ vs. $1.10\times$ in `2606.06668` LW), diquark-scale $qq/u$ ($m_{qq}=0.70\,\mathrm{GeV}$) by $12.89\times$ (vs. $1.56\times$ LW), and charm-scale $\log_{10}(c/u)$ from $-11.54 \to -5.44$ (vs. $-10.80$ LW). Thus the uniform-field kernel with a single rescaled $\kappa_{\rm tune}$ mimics inclusive light-hadron $p_\perp$ widths in $e^+e^-$ fragmentation due to a near-cancellation between nonlinear helicoid steepening and length averaging, but systematically fails for flavor-dependent $p_\perp$, high-mass/baryon/strangeness scaling under worldsheet excitations, and fixed-length/early-time breakups.

## Claim

partial result

## Which open part

PC-9090 asks, for a finite expanding confining flux tube with transverse extent and dynamical quarks, to determine the effective pair-production rate and its mass and transverse-momentum dependence as the tube evolves, and to test the uniform-field Lund kernel $\exp[-\pi(m_q^2+p_\perp^2)/\kappa]$ against physical breakup diagnostics. Within the semiclassical $(3+1)$-dimensional effective string theory of QCD flux tubes, this work resolves three explicit open gaps in the published record:

1. **Beyond the $m_a R \ll 1$ long-wavelength regime of `arXiv:2606.06668` (Secs. 6–7):** `arXiv:2606.06668` explicitly noted that lattice QCD gives $m_a \approx 1.85\sqrt{\kappa}$, placing realistic QCD strings at $m_a R_0 \gtrsim 1$ outside its perturbative long-wavelength analysis, and left the $m_a R \sim \mathcal{O}(1)$ nonlinear bounce shape and decay exponent open. We solve this regime both analytically (exact all-orders Bessel series via Green's identity) and numerically (Kress spectral Nyström free-boundary solver for arbitrary $m_a R$, finite-tube standing waves $k = \pi/L$, and destructive-phase bifurcations).
2. **Transverse-momentum distribution beyond the small-$p_\perp^2$ uniform-field replacement (`arXiv:2606.06668` Footnote 8 and Sec. 7):** `arXiv:2606.06668` suppressed $p_\perp$ entirely, noting that $m_q^2 \to m_q^2 + p_\perp^2$ is not exact in effective string theory and deferring it to an unpublished companion paper (`[TransverseMomentum]`, not posted as of Dec 2026). We derive the exact finite-strip conformal theorem (including the $2/27$ fourth-order constant), the two-break bipolar conformal hadron distribution, and the exact nonlinear $(3+1)$-D Nambu–Goto helicoid minimal-surface bounce at arbitrary $P_\perp$ below the finite-tube spinodal ceiling.
3. **Physical breakup diagnostics across expanding flux tubes:** Bridging effective-string bounce dynamics with static lattice inputs (`arXiv:2411.03435`, `arXiv:2005.06219`), finite-tube transverse confinement (`arXiv:hep-ph/9412357`), and Lund expanding-tube kinematics (`arXiv:2005.06219`, `arXiv:2611.00214`), we quantitatively audit where and why the uniform-field kernel succeeds or fails on $\sqrt{\langle P_\perp^2\rangle}$, kurtosis/tails, mass–$p_\perp$ factorization, and flavor ratios ($s/u$, $qq/u$, $c/u$).

*Remaining open parts (why this is a `partial result`, not a `full solution`):* Our derivation operates within the semiclassical $(3+1)$-D effective string theory (thin-wall/long-string expansion below the UV scale $\Lambda \sim \sqrt{2\pi\kappa}$, neglecting the extrinsic-curvature interaction $S_{\rm int}$ for straight backgrounds, one-loop prefactor corrections around deformed non-circular bounces, explicit endpoint spin/Dirac structure, and real-time non-Abelian gauge-field backreaction/multi-break quantum entanglement). A full nonperturbative real-time $(3+1)$-D lattice or quantum-simulation computation of dynamical QCD string breaking with quark spin, gluonic core formation, and hadron-state projection remains open (`arXiv:2611.00214`).

## Derivation

### 1. Effective-String Action and Exact Boundary Reduction for the Worldsheet Axion

Following `arXiv:2606.06668` (Secs. 2–4) and `arXiv:0808.1693` (Sec. 2), the Euclidean action of an open $(3+1)$-D confining string worldsheet $\mathcal{W}$ with massive quark endpoints of effective mass $m_q$, bare tension $\kappa$, transverse embedding coordinates $X_\perp(\xi)$, and worldsheet axion $a(\xi)$ is
$$S_E = \int_{\mathcal{W}} d^2\xi\,\sqrt{h}\left(\kappa + \frac{1}{2} h^{\alpha\beta}\partial_\alpha a \partial_\beta a + \frac{1}{2} m_a^2 a^2\right) + m_q \int_{\partial\mathcal{W}} ds, \tag{1}$$
where $h_{\alpha\beta} = \delta_{\mu\nu}\partial_\alpha X^\mu \partial_\beta X^\nu$ is the induced Euclidean metric and we omit the topological self-intersection coupling $S_{\rm int}$ (which vanishes on straight and purely planar-bending backgrounds). For a straight string ($X_\perp = 0$) punctured by a nucleated hole $\mathcal{D}$ with boundary $\gamma = \partial\mathcal{D}$ in the Schwinger–Keldysh Euclidean strip $\Omega = \{(\tau,x): |\tau| < T/2\} \setminus \mathcal{D}$ (`arXiv:2606.06668` Sec. 4), the coherent initial axion state $a^{(0)}(t,x)$ continues to $a_E^{(0)}(\tau,x) = a^{(0)}(-i\tau,x)$, and the bounce field $a_E^{(b)} = a_E^{(0)} + \Delta_a$ satisfies
$$(\nabla^2 - m_a^2)a_E^{(0)} = 0, \qquad (\nabla^2 - m_a^2)\Delta_a = 0 \quad \text{in }\Omega, \qquad \partial_{n_{\rm out}} \Delta_a = -\partial_{n_{\rm out}} a_E^{(0)} \quad \text{on }\gamma, \tag{2}$$
together with the strip coherent-state boundary conditions $\partial_\tau \Delta_a(\pm T/2, x) = \mp\sqrt{-\partial_x^2 + m_a^2}\,\Delta_a(\pm T/2, x)$. The exact axion shift to the bounce exponent (Eq. (4.24) of `arXiv:2606.06668`) is
$$\delta B_a = \frac{1}{2}\int_{-\infty}^\infty dx \left(a_E^{(0)}\partial_\tau \Delta_a - \Delta_a \partial_\tau a_E^{(0)}\right)\Big|_{\tau=+T/2} - \frac{1}{2}\int_{-\infty}^\infty dx \left(a_E^{(0)}\partial_\tau \Delta_a - \Delta_a \partial_\tau a_E^{(0)}\right)\Big|_{\tau=-T/2}. \tag{3}$$

**Theorem 1 (Exact boundary reduction and $T$-independence for arbitrary hole geometry).** Applying Green's second identity to $a_E^{(0)}$ and $\Delta_a$ over $\Omega$ (whose outward normal is $+\hat{\tau}$ at $\tau=+T/2$, $-\hat{\tau}$ at $\tau=-T/2$, and $-\hat{n}_{\rm out}$ on $\gamma$, with spatial boundary terms vanishing as $x\to\pm\infty$ since $\Delta_a \sim K_0(m_a r)$ decays exponentially):
$$0 = \int_\Omega d\tau\,dx\left[a_E^{(0)}(\nabla^2-m_a^2)\Delta_a - \Delta_a(\nabla^2-m_a^2)a_E^{(0)}\right] = 2\,\delta B_a - \int_\gamma ds\left(a_E^{(0)}\partial_{n_{\rm out}}\Delta_a - \Delta_a\partial_{n_{\rm out}} a_E^{(0)}\right). \tag{4}$$
Substituting the exact Neumann condition $\partial_{n_{\rm out}}\Delta_a = -\partial_{n_{\rm out}} a_E^{(0)}$ on $\gamma$ collapses Eq. (3) identically to
$$\delta B_a[\gamma] = -\frac{1}{2}\int_\gamma ds\, a_E^{(b)}\,\partial_{n_{\rm out}} a_E^{(0)}, \tag{5}$$
and the full nonlinear bounce action for any smooth closed curve $\gamma \subset \{|\tau| < T/2\}$ is
$$B_{\rm full}[\gamma] = m_q \operatorname{Length}(\gamma) - \kappa \operatorname{Area}(\gamma) - \frac{1}{2}\int_\gamma ds\, a_E^{(b)}\,\partial_{n_{\rm out}} a_E^{(0)}. \tag{6}$$
Equation (5) is manifestly independent of $T$ for every $T/2 > \max_\gamma |\tau|$ and every non-circular boundary $\gamma$. Varying Eq. (6) with respect to a normal boundary displacement $\delta n(s)$ via the Hadamard shape derivative of the exterior Neumann Helmholtz problem recovers the exact boundary curvature equation of motion (`arXiv:2606.06668` Eq. (2.16)):
$$\delta B_{\rm full}[\gamma] = \int_\gamma ds\,\delta n(s)\left[m_q k(s) - \kappa - \frac{1}{2}(\partial_s a_E^{(b)})^2 - \frac{1}{2}m_a^2 (a_E^{(b)})^2\right] = 0. \tag{7}$$

### 2. Exact All-Orders-in-$(m_a R, kR)$ Bessel Series on the Circular Bounce

For a circular hole $r = R$, any smooth solution of $(\nabla^2 - m_a^2)a_E^{(0)} = 0$ regular inside $r \le R$ admits the Fourier–Bessel expansion $a_E^{(0)}(r,\theta) = \sum_{n=-\infty}^\infty c_n I_{|n|}(m_a r) e^{in\theta}$. The decaying exterior solution satisfying Eq. (2) and the strip BCs for $T/2 > R$ is $\Delta_a(r,\theta) = -\sum_n c_n [I_{|n|}'(z)/K_{|n|}'(z)] K_{|n|}(m_a r) e^{in\theta}$ with $z \equiv m_a R$. Using the Wronskian $I_n(z)K_n'(z) - I_n'(z)K_n(z) = -1/z$, the total boundary field simplifies to
$$a_E^{(b)}(R,\theta) = -\frac{1}{z}\sum_{n=-\infty}^\infty \frac{c_n}{K_{|n|}'(z)} e^{in\theta}, \tag{8}$$
and inserting Eq. (8) together with $\partial_r a_E^{(0)}(R,\theta) = m_a \sum_m c_m I_{|m|}'(z)e^{im\theta}$ into Eq. (5) gives the exact all-orders identity:
$$\delta B_a(z) = \pi \sum_{n=-\infty}^{\infty} c_n c_{-n} \frac{I_{|n|}'(z)}{K_{|n|}'(z)}. \tag{9}$$
For a general traveling plane wave $a^{(0)}(t,x) = A\cos(kx - \omega_k t + \phi)$ with rapidity $\eta_k = \operatorname{arcsinh}(k/m_a)$ ($\omega_k = m_a\cosh\eta_k$, $k = m_a\sinh\eta_k$), writing $ikx - \omega_k\tau = -m_a r \sin(\theta - i\eta_k)$ and applying the Jacobi–Anger generating function $e^{\mp z\sin\alpha} = \sum_{n\in\mathbb{Z}}(\pm i)^n I_{|n|}(z)e^{in\alpha}$ gives $c_n = A e^{n\eta_k}\cos(\phi + n\pi/2)$. In the product $c_n c_{-n}$, the boost factor $e^{n\eta_k}e^{-n\eta_k} = 1$ cancels identically, yielding
$$\delta B_a^{(\mathrm{trav})}(z,\phi) = \pi A^2\left[\mathcal{F}_{\rm avg}(z) + \cos(2\phi)\,\mathcal{F}_{\rm osc}(z)\right], \tag{10}$$
$$\mathcal{F}_{\rm avg}(z) \equiv \frac{1}{2}\sum_{n=-\infty}^\infty (-1)^n \frac{I_{|n|}'(z)}{K_{|n|}'(z)} > 0, \qquad \mathcal{F}_{\rm osc}(z) \equiv \frac{1}{2}\sum_{n=-\infty}^\infty \frac{I_{|n|}'(z)}{K_{|n|}'(z)} < 0. \tag{11}$$
Because $I_n'(z)/K_n'(z) \sim -2(z/2)^{2n}/[n!(n-1)!]$ as $n\to\infty$, both sums converge super-exponentially for all $z>0$.
- *Small-$z$ limit ($z \ll 1$):* Keeping $n = 0, \pm 1$ ($I_0'/K_0' \simeq -z^2/2$, $I_1'/K_1' \simeq -z^2/2$) gives $\mathcal{F}_{\rm avg}(z) = \frac{1}{4}z^2 + \mathcal{O}(z^4\ln z)$ and $\mathcal{F}_{\rm osc}(z) = -\frac{3}{4}z^2 + \mathcal{O}(z^4\ln z)$, so $\delta B_a^{(\mathrm{trav})} = \pi A^2 m_a^2 R^2(\frac{1}{4} - \frac{3}{4}\cos 2\phi) = -\pi R^2(a_x^2 - a_t^2 + \frac{1}{2}m_a^2 a_\star^2)$, reproducing Eq. (6.17) of `arXiv:2606.06668` exactly.
- *Large-$z$ limit ($z \gg 1$):* For $n \sim \sqrt{z}$, Debye asymptotics give $I_n'(z)/K_n'(z) \sim -\frac{1}{\pi}e^{2z}e^{-n^2/z}$. Summing over $n$ yields $\mathcal{F}_{\rm osc}(z) \sim -\frac{1}{2\pi}e^{2z}\sqrt{\pi z} = -\sqrt{\frac{z}{4\pi}}\,e^{2z}$, while the alternating signs in $\mathcal{F}_{\rm avg}(z)$ cancel the $e^{2z}$ saddle, leaving linear growth $\mathcal{F}_{\rm avg}(z) \sim \mathcal{O}(z)$.
- *Standing waves on a finite tube of length $L$:* For $a^{(0)}(t,x) = A\cos(kx+\phi_x)\cos(\omega_k t+\phi_t)$ (with $k_j = \pi j/L$), cross terms between $+k$ and $-k$ retain $e^{\pm 2n\eta_k}$ in $c_n c_{-n}$, shifting the large-$z$ saddle to $n_\star = z\sinh\eta_k$ and raising the dynamical-assistance exponent from $2 m_a R$ to $2\omega_k R = 2 R\sqrt{m_a^2 + k^2}$.

### 3. Full Nonlinear Free-Boundary Solution via Kress Spectral Nyström BIE

At realistic QCD parameters ($m_a = 1.85\sqrt{\kappa}$, `arXiv:2411.03435`), the worldsheet Keldysh parameter $\gamma_a \equiv m_a R_0 = m_a m_q/\kappa \approx 1.85\,m_q/\sqrt{\kappa}$ is $\mathcal{O}(1\text{--}5)$. Because $e^{2\gamma_a} \gg 1$, fixed-radius perturbation theory breaks down even at modest $A \sim 0.2$ (overshooting to $B < 0$). To solve the exact coupled free-boundary system Eqs. (2) and (7) without small-deformation or circular-hole assumptions, we parameterize $\gamma$ by $r(\theta) = \sum_{j=0}^{K-1} c_j \cos(2j\theta)$ (for time- and space-symmetric phases $\phi = 0, \pi/2$) and represent $\Delta_a$ as a single-layer Helmholtz potential (`arXiv:2606.06668` Eq. (6.7)):
$$\Delta_a(\vec{x}) = \frac{1}{2\pi}\int_0^{2\pi} K_0\bigl(m_a |\vec{x}-\vec{x}(t')|\bigr)\tilde{\sigma}(t')\,dt'. \tag{12}$$
Imposing the exterior jump condition $\bigl(-\frac{1}{2} + \mathcal{K}'\bigr)\tilde{\sigma} = -(\frac{ds}{dt})\partial_{n_{\rm out}}a_E^{(0)}$ and splitting off the exact logarithmic singularities $K_0(u) = -\frac{1}{2}I_0(u)\ln(4\sin^2\frac{t-t'}{2}) + \text{smooth}$ and $K_1(u) = \frac{1}{2}I_1(u)\ln(4\sin^2\frac{t-t'}{2}) + \text{smooth}$ via the exact Martensen–Kussmaul/Kress trigonometric quadrature weights $R_d = -\frac{1}{M}\bigl[2\sum_{m=1}^{M/2-1}\frac{1}{m}\cos\frac{2\pi md}{M} + \frac{2}{M}\cos(\pi d)\bigr]$ yields an exponentially convergent linear system for $\tilde{\sigma}$ and $a_E^{(b)}|_\gamma$. We then solve the Fourier projection of Eq. (7) by damped Newton–Raphson with smooth continuation in $(A, m_q, k)$.

**Self-regulating Keldysh crossover:** As $m_q$ grows at fixed $A > 0$, the Euclidean axion field $a_E^{(0)} \sim A\cosh(m_a\tau)$ creates an exponential effective-tension wall at $\tau_{\max} \sim \frac{1}{m_a}\ln(\text{const}\cdot\sqrt{m_q/m_a}/A)$. Backreaction pins the nucleation half-separation $r(0)$ below a saturation maximum ($r(0)_{\max} \approx 0.7315/\sqrt{\kappa}$ at $A = 0.20$) while elongating the bounce along $\tau$ into a narrow slit of half-height $r(\pi/2) = \tau_{\max}$. Because the perimeter approaches $4\tau_{\max}$ and the enclosed area becomes subleading, the bounce exponent crosses over from Gaussian Lund scaling $B_0 = \pi m_q^2/\kappa$ ($\gamma_a \ll 1$) to quasi-linear multiphoton/Boltzmann-like scaling $B_{\rm NL}(m_q) \sim 4 m_q \tau_{\max} \sim \frac{4 m_q}{m_a}\ln(\text{const}\cdot\sqrt{m_q/m_a}/A)$ ($\gamma_a \gg 1$), directly paralleling the Brézin–Itzykson/Popov Keldysh crossover of oscillating-field QED Schwinger pair production. Conversely, at the destructive phase $\phi = \pi/2$, $a_E^{(0)} = -i A\sinh(m_a\tau)$ makes $\varepsilon_s < 0$, expanding the bounce until the real saddle annihilates in a fold bifurcation near $A_{\rm crit} \approx 0.063$ ($m_q=\sqrt{\kappa}, m_a=1.85\sqrt{\kappa}$).

### 4. Exact $(3+1)$-D Nambu–Goto Transverse-Momentum Distribution and Finite-Strip Conformal Theorem

Consider an unexcited $(3+1)$-D confining flux tube of finite length $L$ spanning $x \in [-L/2, L/2]$ with free (Neumann) receding endpoints $\partial_x z(\pm L/2, \tau) = 0$. Upon string breaking at $t=0$, the right string fragment $\mathcal{F}_R = [R, L/2]$ (endpoint quark at $x=R$ plus right bulk string) and left fragment $\mathcal{F}_L = [-L/2, -R]$ carry equal and opposite conserved total transverse momenta $+P_\perp$ and $-P_\perp$ (oriented along $\hat{z}$ by transverse $O(2)$ symmetry). Since $\hat{P}_{z,R}$ generates a rigid transverse shift of $\mathcal{F}_R$, the exact conditional transverse-momentum probability distribution given a break is
$$\mathcal{P}(P_\perp; L) = \int_{-\infty}^{\infty} \frac{d(\Delta z)}{2\pi}\, e^{-i P_\perp \Delta z}\, \frac{Z_{\rm bounce}(\Delta z)}{Z_{\rm bounce}(0)}, \tag{13}$$
where $Z_{\rm bounce}(\Delta z)$ is evaluated with the full Euclidean Nambu–Goto + massive-endpoint action
$$S_E[z, \gamma] = \kappa\int_{\mathcal{W}_L} dx\,d\tau\,\sqrt{1 + (\partial_x z)^2 + (\partial_\tau z)^2} + m_q\int_{\partial\mathcal{D}}\sqrt{dx^2 + d\tau^2 + dz^2} \tag{14}$$
subject to the slit jump $z(x, 0^+) - z(x, 0^-) = \Delta z$ across $x \in [R, L/2]$ (and zero jump across $x \in [-L/2, -R]$), $\partial_x z(\pm L/2, \tau) = 0$, and $\nabla z \to 0$ as $|\tau|\to\infty$. Notice that turning off the bulk string in Eq. (14) leaves $S_E^{\rm end}(R,\Delta z) = 2\pi m_q\sqrt{R^2 + (\Delta z/2\pi)^2} - \pi\kappa R^2$, whose saddle in $(\Delta z, R)$ at $\Delta z = -2\pi i a$ reproduces the exact uniform-field Schwinger exponent $B_{\rm Schw}(P_\perp) = \pi(m_q^2 + P_\perp^2)/\kappa$ to all orders in $P_\perp$.

#### 4.1 Exact finite-strip quadratic conformal theorem and two-break bipolar hadron width

At small $P_\perp$ ($\Delta z$ small), Eq. (14) reduces to the quadratic action $\frac{\kappa}{2}\int_{\mathcal{W}_L}|\nabla z|^2 d^2x + \frac{\kappa}{2}\int_0^{2\pi}(\partial_\theta z)^2 d\theta$ (using $m_q/R_0 = \kappa$) with boundary condition $(\partial_\theta^2 + R\partial_r)z = 0$ on $|u|=R$ ($u = x + i\tau$). The conformal map
$$w(u) = \tan\!\left(\frac{\pi u}{2L}\right) \tag{15}$$
maps the finite strip $|x| < L/2$ bijectively onto the unit disk $|w| < 1$ with exact Neumann boundary condition $\partial_{|w|} z = 0$ on $|w|=1$ and maps the right slit $[R, L/2]$ to $[\tan\alpha, 1]$ ($\alpha \equiv \pi R/(2L)$). The leading vortex solution $z_0 = -\frac{\Delta z}{2\pi}\arg w(u)$ satisfies $\nabla^2 z_0 = 0$, $\partial_x z_0(\pm L/2,\tau) = 0$, and the exact slit jump. Expanding on $|u|=R$:
$$z_0 = -\frac{\Delta z}{2\pi}\left(\theta + \frac{1}{3}\alpha^2\sin 2\theta + \mathcal{O}(\alpha^4)\right), \qquad R\partial_r z_0 = \frac{\Delta z}{2\pi}\operatorname{Im}\!\left(-\frac{2\alpha e^{i\theta}}{\sin(2\alpha e^{i\theta})}\right) = -\frac{\Delta z}{2\pi}\left(\frac{2}{3}\alpha^2\sin 2\theta + \frac{14}{45}\alpha^4\sin 4\theta + \cdots\right). \tag{16}$$
Adding the Neumann-preserving image harmonics $h_m(w) = \operatorname{Im}(w^m - w^{-m}) = (|w|^m + |w|^{-m})\sin(m\phi)$ gives the leading $m=2$ relaxation amplitude $\tilde{b}_2 = +\frac{1}{9}\alpha^2$ (solving $-(2^2+2)\tilde{b}_2 + \frac{2}{3}\alpha^2 = 0$). Evaluating the total quadratic Dirichlet plus endpoint action $S_E^{(2)}(\Delta z) = \frac{\kappa}{4\pi}\lambda_{\rm strip}(L/R)(\Delta z)^2$ via integration by parts yields exact cancellations of both $-\frac{1}{3}\alpha^2$ and $-\frac{7}{90}\alpha^4$ from $\ln\cot\alpha$ against the hole integral $\int_0^{2\pi}(-\theta)R\partial_r z_0\,d\theta$, leaving the remaining fourth-order contributions $+\frac{2}{9}$ (endpoint $(z_0')^2$), $-\frac{1}{9}$ (hole cross term), and $-\frac{1}{27}$ ($m=2$ image relaxation):
$$\lambda_{\rm strip}\!\left(\frac{L}{R}\right) = 1 + \ln\!\left(\frac{2L}{\pi R}\right) + \left(\frac{2}{9} - \frac{1}{9} - \frac{1}{27}\right)\left(\frac{\pi R}{2L}\right)^4 + \mathcal{O}\!\left(\frac{R^6}{L^6}\right) = 1 + \ln\!\left(\frac{2L}{\pi R}\right) + \frac{2}{27}\left(\frac{\pi R}{2L}\right)^4 + \mathcal{O}\!\left(\frac{R^6}{L^6}\right). \tag{17}$$
By Eq. (13), in two transverse dimensions $\langle P_\perp^2\rangle_{\rm quad} = \frac{\kappa}{\pi}\lambda_{\rm strip}(L/R)$. This precisely mirrors the canonical ground-state NGB phonon mode sum $\langle 0|(\int_0^{L/2}\pi_z\,dx)^2|0\rangle = \frac{\kappa}{\pi}\sum_{n=0}^{n_{\rm max}}\frac{1}{2n+1} \approx \frac{\kappa}{2\pi}\ln(L/R)$ per transverse component, and is directly dual to coordinate-space Lüscher flux-tube broadening $\langle r_\perp^2\rangle_{\rm L\ddot{u}scher}(L) = w_0^2 + \frac{1}{\pi\kappa}\ln(L/L_0)$: both share the universal coefficient $\frac{1}{\pi}\ln L$ (with $\kappa^{-1}$ vs. $\kappa$).

For a **finite hadron segment** $[x_1, x_2]$ of length $\ell_h = x_2 - x_1$ bounded by two breakup holes of radii $R_1 = m_{q_1}/\kappa$ and $R_2 = m_{q_2}/\kappa$ on an *infinite* string, the dipole slit $z_{\rm had} = -\frac{\Delta z}{2\pi}[\arg(u-x_1) - \arg(u-x_2)]$ decays as $1/r$ at infinity and is completely IR-finite. The exact conformal modulus of the complement of two disjoint disks of radii $R_1, R_2$ separated by $\ell_h > R_1 + R_2$ (bipolar coordinates) yields the exact two-break quadratic hadron width:
$$\langle P_{\perp, h}^2\rangle = \frac{2\kappa}{\pi}\left[1 + \frac{1}{2}\operatorname{arccosh}\!\left(\frac{\ell_h^2 - R_1^2 - R_2^2}{2 R_1 R_2}\right)\right] \xrightarrow{\ell_h \gg R_1, R_2} \frac{2\kappa}{\pi}\left[1 + \ln\!\left(\frac{\ell_h}{\sqrt{R_1 R_2}}\right)\right], \tag{18}$$
smoothly recovering the uniform-field Lund limit $2\kappa/\pi$ as $\ell_h \to R_1 + R_2$.

#### 4.2 Exact nonlinear $(3+1)$-D Nambu–Goto helicoid minimal-surface bounce

Because Eq. (17) proves that the finite strip matches a circular annulus $R \le r \le R_{\rm eff}$ with $R_{\rm eff} = 2L/\pi$ up to $\mathcal{O}((R/L)^4)$, we evaluate the **full nonlinear** Nambu–Goto + massive-endpoint action Eq. (14) on the annulus at the imaginary saddle $\Delta z = -2\pi i a$ ($0 \le a < R < R_{\rm eff}$). Remarkably, the imaginary helicoid $z(r,\theta) = -i a\theta$ has $|\nabla(a\theta)| = a/r$ (purely azimuthal and dependent only on $r$), so it satisfies the full nonlinear $(2+1)$-D Born–Infeld minimal-surface equation $\nabla\cdot\bigl[\nabla(a\theta)/\sqrt{1-(\nabla(a\theta))^2}\bigr] \equiv 0$ **identically**, together with $\partial_r z = 0$ and $\partial_\theta^2 z = 0$ on both $r=R$ and $r=R_{\rm eff}$. Integrating $2\pi\kappa\int_R^{R_{\rm eff}}\sqrt{r^2-a^2}\,dr - \pi\kappa R_{\rm eff}^2$ in closed form gives the exact nonlinear bounce functional
$$\mathcal{B}(R, a; P_\perp) = 2\pi P_\perp a + 2\pi m_q\sqrt{R^2 - a^2} + \pi\kappa\left[R_{\rm eff}\sqrt{R_{\rm eff}^2 - a^2} - R_{\rm eff}^2 - R\sqrt{R^2 - a^2} - a^2\ln\!\left(\frac{R_{\rm eff}+\sqrt{R_{\rm eff}^2-a^2}}{R+\sqrt{R^2-a^2}}\right)\right]. \tag{19}$$
Extremizing $\mathcal{B}(R, a; P_\perp)$ over $R$ and $a$ gives the exact nonlinear coupled saddle equations (which coincide identically with the exact radial and transverse Euler–Lagrange equations of Eq. (14)):
$$\frac{\partial\mathcal{B}}{\partial R} = 0 \implies \kappa(R^2 - a^2) = m_q R \implies R_\star(a) = \frac{m_q + \sqrt{m_q^2 + 4\kappa^2 a^2}}{2\kappa}, \tag{20}$$
$$\frac{\partial\mathcal{B}}{\partial a} = 0 \implies P_\perp(a) = \underbrace{\frac{m_q a}{\sqrt{R_\star^2 - a^2}}}_{p_\perp^{(\mathrm{quark})}} + \underbrace{\kappa a \ln\!\left(\frac{R_{\rm eff}+\sqrt{R_{\rm eff}^2-a^2}}{R_\star+\sqrt{R_\star^2-a^2}}\right)}_{P_\perp^{(\mathrm{string})}}. \tag{21}$$
Analytically continuing $t = -i\tau$ yields real initial data at $t=0$: $z(0,x)=0$ and strictly subluminal transverse velocity $v_\perp(x) = \pm a/|x|$ on $|x|\in[R_\star, R_{\rm eff}]$. The two terms in Eq. (21) are literally the exact relativistic transverse momentum of the nucleated quark endpoint ($m_q v_q / \sqrt{1-v_q^2}$) and the integrated Nambu–Goto momentum density of the dragged string segment ($\int_{R_\star}^{R_{\rm eff}} \frac{\kappa v_\perp(x)}{\sqrt{1-v_\perp(x)^2}}\,dx$), while on the full finite strip ($v_\perp(x) = \frac{\pi a}{L\sin(\pi x/L)}$) total energy conservation $\Delta E = (-2m_q - \frac{2\kappa a^2}{R_0}) + (2m_q + \frac{\kappa a^2}{R_0}) + \frac{\kappa a^2}{R_0} = 0$ holds identically at $\mathcal{O}(a^2)$.

Expanding Eqs. (20)–(21) at small $a/R_0$ gives $P_\perp(a) = \kappa a\bigl[\lambda_{\rm eff} - (\frac{5}{4} + \frac{R_0^2}{4 R_{\rm eff}^2})\frac{a^2}{R_0^2} + \mathcal{O}(a^4)\bigr]$ with $\lambda_{\rm eff} = 1 + \ln(R_{\rm eff}/R_0)$. Inverting for $a(P_\perp)$ and integrating the exact Legendre relation $dB_{\rm NG}/dP_\perp = 2\pi a(P_\perp)$ yields the exact quartic non-Gaussianity and non-factorization formula:
$$B_{\rm NG}(m_q, P_\perp; L) = \frac{\pi m_q^2}{\kappa} + \frac{\pi P_\perp^2}{\kappa\lambda_{\rm eff}} + \frac{\pi\bigl[5 + (R_0/R_{\rm eff})^2\bigr]}{8\kappa m_q^2 \lambda_{\rm eff}^4} P_\perp^4 + \mathcal{O}(P_\perp^6). \tag{22}$$
Because $\lambda_{\rm eff} = 1 + \ln(\kappa R_{\rm eff}/m_q)$ decreases with $m_q$, the $+P_\perp^4$ coefficient is strictly positive, and $P_\perp(a)$ reaches a spinodal maximum $P_{\rm crit}(L)$ at $dP_\perp/da = 0$ before $R_\star(a)$ hits $R_{\rm eff}$: at fixed tube length $L$, the $P_\perp$ distribution is platykurtic ($\gamma_2 < 0$) and kinematically bounded by $P_{\rm crit}(L)$.

### 5. Expanding-Tube Evolution and Physical Breakup Diagnostics

To test the uniform-field Lund kernel against physical breakup diagnostics without invented parameters, we adopt the published lattice static tension $\kappa_0 = 0.18\,\mathrm{GeV}^2$ ($\sqrt{\kappa_0} = 0.4243\,\mathrm{GeV}$), lattice worldsheet axion mass $m_a = 1.85\sqrt{\kappa_0} = 0.785\,\mathrm{GeV}$ (`arXiv:2411.03435`), and PYTHIA Monash 2013 ($e^+e^-$ LEP baseline, `arXiv:2005.06219`) parameters: `StringPT:sigma = 0.335 GeV` ($\kappa_{\rm tune} = \pi\sigma^2 = 0.3526\,\mathrm{GeV}^2$), $a = 0.68$, $b = 0.98\,\mathrm{GeV}^{-2}$, and $P(s:u/d) = 0.217$. Setting dressed light-quark mass $m_u = 0.30\,\mathrm{GeV}$ fixes the baseline strange-quark mass matching $P(s:u/d) = 0.217$ at $\kappa_0$ to $m_s = \sqrt{m_u^2 + \frac{\kappa_0}{\pi}\ln(1/0.217)} = 0.4214\,\mathrm{GeV}$ (we also check constituent $m_s^* = 0.50\,\mathrm{GeV}$, diquark $m_{qq} = 0.70\,\mathrm{GeV}$, and charm $m_c = 1.27\,\mathrm{GeV}$).

Averaging the normalized conditional nonlinear helicoid distribution $\mathcal{P}_{\rm NG}(P_\perp \mid m_q, L(\tau))$ over the Lund expanding-tube breakup proper-time distribution $P(\Gamma) = \frac{b^{a+1}}{\Gamma(a+1)}\Gamma^a e^{-b\Gamma}$ (`arXiv:2005.06219` Eq. (2.5)) with $L(\tau) = 2\tau = 2\sqrt{\Gamma}/\kappa_0$ (above the tube threshold $R_{\rm eff} > 1.25 R_0$) directly yields the expanding-tube RMS widths, 2D excess kurtosis $\gamma_2 \equiv \langle P_\perp^4\rangle/(2\langle P_\perp^2\rangle^2) - 1$, tail ratios relative to a variance-matched 2D Gaussian, and flavor ratios reported in `## Verification`. Simultaneously, comparing coordinate-space Lüscher broadening $w_\perp(L) = \sqrt{w_0^2 + \frac{1}{\pi\kappa_0}\ln(L/L_0)}$ against the static transverse-confinement threshold of Wong–Wang–Wu (`arXiv:hep-ph/9412357`, $m_{\perp,0} = \sqrt{m_0^2 + (j_{0,1}/w_\perp)^2}$, $L_{\rm th} = 2 m_{\perp,0}/\kappa_0$) demonstrates that transverse confinement delays onset at short lengths ($L \lesssim 2\,\mathrm{fm}$), whereas once $L > L_{\rm th}$ the dynamical Nambu–Goto bulk drag broadens fragment transverse momentum from $\sigma_0 = 0.239\,\mathrm{GeV}$ to $0.345\,\mathrm{GeV}$.

## Verification

All analytic identities, numerical solvers, convergence tests, and breakup diagnostics are independently verified by `/workspace/submission/PC-009090/verify.py` (Python 3 + `numpy`/`scipy`, offline, zero warnings, exit code 0 in `90.21 s`). Exact verbatim output:

```text
==============================================================================
SUITE 1: Worldsheet-Axion Boundary Reduction, T-Independence & Bessel Series
==============================================================================
Jacobi-Anger expansion error: 8.01e-16
  T=4.0: strip = +1.945802152937, exact Bessel = +1.945802152937, diff = 2.62e-16
  T=6.0: strip = +1.945802152937, exact Bessel = +1.945802152937, diff = 2.62e-16
  T=8.0: strip = +1.945802152937, exact Bessel = +1.945802152937, diff = 1.83e-15
Small-z check (z=1e-3): F_avg/z^2 = 0.249998 (exact 0.25), F_osc/z^2 = -0.750000 (exact -0.75)
  z=0.50: F_avg= +0.047362, F_osc=      -0.2112, (F_avg+F_osc)/(-0.5 z^2)=   1.311, F_osc/asymp=0.38957
  z=1.00: F_avg= +0.142435, F_osc=      -1.2340, (F_avg+F_osc)/(-0.5 z^2)=   2.183, F_osc/asymp=0.59201
  z=1.85: F_avg= +0.340614, F_osc=     -11.4328, (F_avg+F_osc)/(-0.5 z^2)=   6.482, F_osc/asymp=0.73668
  z=2.50: F_avg= +0.506464, F_osc=     -52.3930, (F_avg+F_osc)/(-0.5 z^2)=  16.604, F_osc/asymp=0.79147
  z=4.00: F_avg= +0.911881, F_osc=   -1443.3057, (F_avg+F_osc)/(-0.5 z^2)= 180.299, F_osc/asymp=0.85818
  z=8.00: F_avg= +2.059014, F_osc=-6542845.5868, (F_avg+F_osc)/(-0.5 z^2)=204463.860, F_osc/asymp=0.92282
SUITE 1 PASSED.

==============================================================================
SUITE 2: Kress BIE Accuracy, Hadamard Shape Derivative & Nonlinear Bounce
==============================================================================
Kress BIE vs exact Bessel (circle M=64, z=2.405): diff = 3.73e-14
  Hadamard mode m=0: FD=-3.5365292608, Analytic=-3.5365292606, diff=1.64e-10
  Hadamard mode m=2: FD=+2.3446861759, Analytic=+2.3446861760, diff=1.08e-10
  Hadamard mode m=4: FD=-0.7380681897, Analytic=-0.7380681895, diff=1.36e-10
  Hadamard mode m=6: FD=+0.6912150423, Analytic=+0.6912150421, diff=2.58e-10

Quark-mass Keldysh crossover (m_a = 1.85 sqrt(kappa), A = 0.20, phi = 0):
m_q/sqrt(k) | gamma_a |       B_0 |      B_LW |      B_NL | dB_NL/dB_LW |    r(0) | r(pi/2) |  max|eom|
       0.40 |   0.740 |   0.50265 |   0.47045 |   0.45521 |       1.473 |  0.3475 |  0.3558 |  1.30e-15
       0.60 |   1.110 |   1.13097 |   1.05852 |   0.99072 |       1.936 |  0.4810 |  0.5087 |  3.77e-15
       0.80 |   1.480 |   2.01062 |   1.88181 |   1.68904 |       2.497 |  0.5787 |  0.6397 |  7.17e-12
       1.00 |   1.850 |   3.14159 |   2.94033 |   2.51531 |       3.112 |  0.6441 |  0.7496 |  2.73e-12
       1.20 |   2.220 |   4.52389 |   4.23407 |   3.43982 |       3.740 |  0.6851 |  0.8411 |  8.50e-11
       1.50 |   2.775 |   7.06858 |   6.61574 |   4.96301 |       4.650 |  0.7171 |  0.9516 |  7.61e-09
       2.00 |   3.700 |  12.56637 |  11.76131 |   7.75276 |       5.979 |  0.7315 |  1.0871 |  5.05e-07
       2.50 |   4.625 |  19.63495 |  18.37705 |  10.75433 |       7.060 |  0.7270 |  1.1853 |  5.17e-06
       3.00 |   5.550 |  28.27433 |  26.46295 |  13.90521 |       7.933 |  0.7168 |  1.2612 |  1.77e-05

Spectral convergence at m_q=2.0, A=0.20: B64=7.7527648573 (eom=3.3e-05), B96=7.7527648573 (eom=5.0e-07), B128=7.7527648573 (eom=5.8e-10)

Finite-tube standing-wave enhancement (k=pi/L, m_q=1.0, m_a=1.85, A=0.20):
  L*sqrt(k)= 100.0, w_k/m_a=1.0001: B_NL=2.515221, r(0)=0.6441, r(pi/2)=0.7495, eom=2.9e-12
  L*sqrt(k)=  10.0, w_k/m_a=1.0143: B_NL=2.505793, r(0)=0.6371, r(pi/2)=0.7466, eom=4.5e-12
  L*sqrt(k)=   6.0, w_k/m_a=1.0393: B_NL=2.488259, r(0)=0.6248, r(pi/2)=0.7408, eom=1.4e-11
  L*sqrt(k)=   4.0, w_k/m_a=1.0864: B_NL=2.452259, r(0)=0.6013, r(pi/2)=0.7284, eom=3.2e-10
  L*sqrt(k)=   3.0, w_k/m_a=1.1491: B_NL=2.399423, r(0)=0.5703, r(pi/2)=0.7091, eom=4.5e-09
  L*sqrt(k)=   2.0, w_k/m_a=1.3118: B_NL=2.246272, r(0)=0.4952, r(pi/2)=0.6517, eom=2.9e-07

Destructive phase phi = pi/2 (m_q=1.0, m_a=1.85):
  A=0.020: B_NL=3.156687 (B_LW=3.145899), r(0)=1.0139, r(pi/2)=1.0074, eom=2.0e-14
  A=0.040: B_NL=3.206150 (B_LW=3.158891), r(0)=1.0641, r(pi/2)=1.0327, eom=1.1e-13
  A=0.050: B_NL=3.248618 (B_LW=3.168705), r(0)=1.1142, r(pi/2)=1.0558, eom=6.9e-13
  A=0.060: B_NL=3.310112 (B_LW=3.180783), r(0)=1.2042, r(pi/2)=1.0924, eom=8.5e-12
  A=0.062: B_NL=3.325850 (B_LW=3.183475), r(0)=1.2321, r(pi/2)=1.1026, eom=2.5e-11
SUITE 2 PASSED.

==============================================================================
SUITE 3: Nonlinear Nambu-Goto Helicoid Bounce & Finite-Strip 2/27 Theorem
==============================================================================
Finite-strip conformal theorem check: (lam_exact - [1 + ln(2L/(pi R))]) / alpha^4 -> 2/27:
  L/R= 4.0: lam_exact=1.9364681837, 1+ln(2L/piR)=1.9347116558, coeff=0.0738610557 (2/27=0.0740740741)
  L/R= 8.0: lam_exact=2.6279689171, 1+ln(2L/piR)=2.6278588364, coeff=0.0740613606 (2/27=0.0740740741)
  L/R=16.0: lam_exact=3.3210128981, 1+ln(2L/piR)=3.3210060170, coeff=0.0740732818 (2/27=0.0740740741)
  L/R=32.0: lam_exact=4.0141536276, 1+ln(2L/piR)=4.0141531975, coeff=0.0740740245 (2/27=0.0740740741)

Small-P^4 expansion (L=2.0 fm, m_u=0.30 GeV, kappa0=0.18 GeV^2):
  c2_num = 7.4154722054, c2_ana = 7.4154722054, rel_err = 1.66e-14
  c4_num = 4.0023726441, c4_ana = 4.0023722097, rel_err = 1.09e-07
  Direct dB check at P=0.00635 GeV: exact=2.9944361496e-04, Taylor(P^4)=2.9944361493e-04, rel_err=7.53e-11
  Saddle stationarity at P=0.400 GeV: |dB/dR|=2.22e-09, |dB/da|=2.22e-09
SUITE 3 PASSED.

==============================================================================
SUITE 4: Expanding-Tube Breakup Diagnostics & Two-Break Bipolar Hadrons
==============================================================================
Fixed-length tube (kappa0 = 0.18 GeV^2; naive Lund sigma0 = 0.2394 GeV; Monash = 0.335 GeV):
 L (fm) | sig_quad(u) | sig_NL(u) |  kurt(u) | P_crit(u) | sig_NL(s0) | s/u sig
   1.00 |      0.3084 |    0.1939 |  -0.2671 |    0.3044 |     0.1673 |  0.8625
   1.50 |      0.3440 |    0.2790 |  -0.1828 |    0.5071 |     0.2582 |  0.9255
   2.00 |      0.3672 |    0.3255 |  -0.1088 |    0.7069 |     0.3071 |  0.9436
   2.50 |      0.3842 |    0.3510 |  -0.0724 |    0.9050 |     0.3336 |  0.9502
   3.00 |      0.3976 |    0.3683 |  -0.0584 |    1.1017 |     0.3513 |  0.9538
   4.00 |      0.4178 |    0.3928 |  -0.0465 |    1.4930 |     0.3763 |  0.9582

Expanding tube averaged over Lund P(Gamma) (a=0.68, b=0.98 GeV^-2, kappa0=0.18 GeV^2):
  u/d (0.300 GeV): sqrt(<P^2>)_NL=0.3448 GeV (kappa_eff=0.3734 GeV^2), kurt_NL=+0.0062, kurt_Q=+0.0273, tail(0.9/1.2 GeV)=1.019/0.967
  s   (0.421 GeV): sqrt(<P^2>)_NL=0.3303 GeV (kappa_eff=0.3427 GeV^2), kurt_NL=+0.0127, kurt_Q=+0.0302, tail(0.9/1.2 GeV)=1.135/1.393
  s*  (0.500 GeV): sqrt(<P^2>)_NL=0.3233 GeV (kappa_eff=0.3284 GeV^2), kurt_NL=+0.0091, kurt_Q=+0.0296, tail(0.9/1.2 GeV)=1.163/1.586

Two-break finite hadron spectra (exact bipolar conformal modulus, kappa0=0.18 GeV^2):
  rho(770)  [u ubar]: ell=0.85 fm, lam_bip=1.7463, sig_q=0.3163 GeV, sqrt(<pT_h^2>)=0.4473 GeV
  K*(892)   [u sbar]: ell=0.98 fm, lam_bip=1.6834, sig_q=0.3106 GeV, sqrt(<pT_h^2>)=0.4392 GeV
  phi(1020) [s sbar]: ell=1.12 fm, lam_bip=1.6361, sig_q=0.3062 GeV, sqrt(<pT_h^2>)=0.4330 GeV
  a2(1320)  [u ubar]: ell=1.44 fm, lam_bip=2.4237, sig_q=0.3727 GeV, sqrt(<pT_h^2>)=0.5270 GeV
  rho3(1690)[u ubar]: ell=1.85 fm, lam_bip=2.6950, sig_q=0.3929 GeV, sqrt(<pT_h^2>)=0.5557 GeV

Luscher transverse broadening vs Wong-Wang-Wu transverse confinement threshold (m_0=0.005 GeV):
  L=0.6 fm: w_perp(L)=0.415 fm, m_perp0(WWW)=1.142 GeV, L_th(WWW)=2.50 fm
  L=1.0 fm: w_perp(L)=0.456 fm, m_perp0(WWW)=1.041 GeV, L_th(WWW)=2.28 fm
  L=2.0 fm: w_perp(L)=0.505 fm, m_perp0(WWW)=0.939 GeV, L_th(WWW)=2.06 fm
  L=3.0 fm: w_perp(L)=0.532 fm, m_perp0(WWW)=0.891 GeV, L_th(WWW)=1.95 fm
SUITE 4 PASSED.

==============================================================================
SUITE 5: Flavor-Ratio Diagnostics under Realistic Lattice Worldsheet Axions
==============================================================================
All 25 nonlinear bounces converged (max |eom| = 9.20e-05):
    A | (s/u)_NL (s/u)_LW  enh_s/u | (qq/u)_NL (qq/u)_LW   enh_qq | log10(c/u)_NL log10(c/u)_LW
 0.00 |   0.2170   0.2170    1.00x |   0.00093   0.00093    1.00x |       -11.543       -11.543
 0.10 |   0.2571   0.2227    1.18x |   0.00422   0.00104    4.54x |        -6.785       -11.349
 0.15 |   0.2888   0.2296    1.33x |   0.00760   0.00120    8.18x |        -6.002       -11.115
 0.20 |   0.3203   0.2393    1.48x |   0.01198   0.00145   12.89x |        -5.436       -10.804
 0.25 |   0.3503   0.2515    1.61x |   0.01729   0.00182   18.61x |        -4.994       -10.428
 0.30 |   0.3785   0.2661    1.74x |   0.02348   0.00236   25.27x |        -4.632       -10.003
SUITE 5 PASSED.

==============================================================================
ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in 90.21 s.
==============================================================================
```

## Sources

1. E. Carragher and J. March-Russell, *A more effective QCD string at colliders: Decay of excited strings and the worldsheet axion*, [arXiv:2606.06668](https://arxiv.org/abs/2606.06668) (2026).
2. IQuS Workshop White Paper, *Quantum Simulation of Hadronization: From String Breaking to Event Generation*, [arXiv:2611.00214](https://arxiv.org/abs/2611.00214) (2026).
3. R. A. Janik, M. A. Nowak, M. M. Rams, and I. Zahed, *Collective Organization of String Fragmentation*, [arXiv:2610.20793](https://arxiv.org/abs/2610.20793) (2026).
4. S. Christiansen Murguizur, D. D'Ascanio, P. Pisani, and U. Wainstein Haimovichi, *Schwinger Effect with a Transversal Boundary*, [arXiv:2611.05530](https://arxiv.org/abs/2611.05530) / [INSPIRE 3222923](https://inspirehep.net/api/literature/3222923) (2026).
5. D. Spitz and J. Berges, *Schwinger pair production and string breaking in non-Abelian gauge theory from real-time lattice improved Hamiltonians*, Phys. Rev. D **99**, 036020 (2019), DOI: [10.1103/PhysRevD.99.036020](https://doi.org/10.1103/PhysRevD.99.036020), [arXiv:1812.05835](https://arxiv.org/abs/1812.05835) (INSPIRE file `3afd6963349a281e50ec1104cacb3fe2`).
6. A. Monin and M. B. Voloshin, *The Spontaneous breaking of a metastable string*, Phys. Rev. D **78**, 065048 (2008), DOI: [10.1103/PhysRevD.78.065048](https://doi.org/10.1103/PhysRevD.78.065048), [arXiv:0808.1693](https://arxiv.org/abs/0808.1693).
7. C.-Y. Wong, R.-C. Wang, and J.-S. Wu, *Schwinger Particle-Production Mechanism for a Finite-Length Flux Tube with Transverse Confinement*, Phys. Rev. D **51**, 3940 (1995), DOI: [10.1103/PhysRevD.51.3940](https://doi.org/10.1103/PhysRevD.51.3940), [arXiv:hep-ph/9412357](https://arxiv.org/abs/hep-ph/9412357).
8. A. Athenodorou, S. Dubovsky, C. Luo, and M. Teper, *Confining Strings and the Worldsheet Axion from the Lattice*, [arXiv:2411.03435](https://arxiv.org/abs/2411.03435) (2024).
9. N. Hunt-Smith and P. Skands, *String fragmentation with a time-dependent tension*, Eur. Phys. J. C **80**, 1073 (2020), DOI: [10.1140/epjc/s10052-020-08654-9](https://doi.org/10.1140/epjc/s10052-020-08654-9), [arXiv:2005.06219](https://arxiv.org/abs/2005.06219).

## Comparison with known results

- **Earlier GitHub submissions check:** Queries to `OpenRSI-Foundation/physics-commons` (`PC-9090 in:title` and `PC-009090 in:title`) on 2026-12-29 returned `total_count: 0` for both; a broader query for `9090` returned only 4 unrelated issues for other problems. Likewise, arXiv queries through 2026-12-29 confirmed that neither prospective companion paper (`[StringsII]`, `[TransverseMomentum]`) cited as in preparation in `arXiv:2606.06668` has appeared.
- **Comparison with `arXiv:2606.06668` (Carragher & March-Russell 2026):** `2606.06668` derived the effective tension $\kappa_{\rm eff} = \kappa + (\partial_x a^{(0)})^2 - (\partial_t a^{(0)})^2 + \frac{1}{2}m_a^2 (a^{(0)})^2$ strictly in the long-wavelength limit $\omega_k R \ll 1$ and suppressed $p_\perp$ entirely. Our Theorem 1–2 and Kress-BIE nonlinear free-boundary solver recover Eq. (6.17) of `2606.06668` identically as $z = m_a R \to 0$, and extend it across the realistic lattice-QCD regime $m_a = 1.85\sqrt{\kappa} \implies \gamma_a \in [1, 5.5]$, demonstrating $3.1\times\text{--}7.9\times$ larger exponent reductions at $A=0.20$, a Gaussian-to-quasi-linear Keldysh crossover in quark mass, finite-tube standing-wave enhancement, and a destructive-phase fold bifurcation at $A_{\rm crit}\approx 0.063$. Simultaneously, our finite-strip conformal theorem and exact nonlinear $(3+1)$-D Nambu–Goto helicoid bounce supply the non-Gaussian, mass–$P_\perp$ non-factorizing transverse-momentum distribution explicitly left open in Footnote 8 of `2606.06668`.
- **Comparison with `arXiv:0808.1693` (Monin & Voloshin 2008):** Monin & Voloshin computed the integrated $(3+1)$-D one-loop transverse NGB prefactor $F(0)^2 = e^2/(4\pi)$ around the circular ground-state bounce without resolving the transverse momentum distribution $d\Gamma/d^2 P_\perp$. Our slit-twist characteristic function $Z_{\rm bounce}(\Delta z)/Z_{\rm bounce}(0)$ preserves the integrated ground-state exponent $B_0 = \pi m_q^2/\kappa$ at $\Delta z = 0$ while demonstrating that the same bulk string-drag mechanism (`n^2 + n`) logarithmically broadens fragment $\langle P_\perp^2\rangle$ by $\lambda_{\rm strip}(L/R) = 1 + \ln(2L/\pi R) + \frac{2}{27}(\frac{\pi R}{2L})^4 + \cdots$ and produces nonlinear $+P_\perp^4$ steepening and a finite-tube spinodal ceiling $P_{\rm crit}(L)$.
- **Comparison with `arXiv:2610.20793` (Janik et al. 2026) and `arXiv:1812.05835` / PRD 99, 036020 (Spitz & Berges 2019):** Both real-time Hamiltonian studies are strictly $(1+1)$-dimensional (massive Schwinger model and $1+1$D $SU(2)$), probing longitudinal survival laws ($\mathcal{S}(t) = e^{-b_L\kappa^2 t^2}$ with screening $E_{\rm eff} = |E|-g/2$) and four-fermion correlators without transverse extent, NGB drag, or worldsheet axions. Our $(3+1)$-D effective-string results complement these $1+1$D real-time benchmarks by quantifying specifically the transverse-extent, $p_\perp$, and worldsheet-axion mechanisms absent in $1+1$D.
- **Comparison with `arXiv:2611.05530` (Christiansen Murguizur et al. 2026) and `arXiv:hep-ph/9412357` (Wong, Wang, Wu 1995):** `2611.05530` treats a perturbative instantaneous Abelian delta-pulse normal to a hard reflecting wall, and `hep-ph/9412357` imposes a static external transverse potential $m(r)$ on an Abelian flux tube of fixed length $L$. Here the flux tube is a dynamical $(3+1)$-D confining Nambu–Goto worldsheet whose transverse fluctuations broaden logarithmically with $L$, producing an analytic duality between coordinate-space Lüscher broadening and momentum-space helicoid broadening while naturally reconciling the static lattice tension $\kappa_0 = 0.18\,\mathrm{GeV}^2$ with the PYTHIA Monash `StringPT:sigma = 0.335 GeV` tune (`arXiv:2005.06219`) without phenomenological tension rescaling.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-143 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
