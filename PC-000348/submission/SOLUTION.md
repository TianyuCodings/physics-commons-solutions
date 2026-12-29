## Result

We extend the weak-value and operational-clock reconciliation of Maier *et al.* (2026) (*Commun. Phys.* **9**, 135; `arXiv:2503.07859v2`) from a 1D static zero-range $\delta$-potential to realistic three-dimensional (3D) Coulomb-bound and 3D Yukawa-bound atomic hydrogen and ultrashort pulsed strong fields with broad photoelectron energy distributions, and quantitatively evaluate near-exit spatial-phase and weak-field interferometry protocols against published atomic H (Sainadh *et al.* 2019; Torlina *et al.* 2015), He (Hofmann *et al.* 2019), and Xe (Wang *et al.* 2021) attoclock benchmarks.

Six core analytical and computational results are established and verified in `verify.py` (all units atomic unless marked as attoseconds, $1\text{ a.u.} = 24.188843\text{ as}$):

1. **Exact 1D Airy Larmor closed forms and strictly like-for-like 3D static Coulomb vs. 3D Yukawa Larmor weak values:**
   - In the 1D static triangular barrier of Maier *et al.* (2026), the real and imaginary local Larmor weak values admit exact closed-form primitives for all $\chi_0 = I_p/\beta = \kappa^{2/3} > 0$ ($\beta = (F^2/2)^{1/3}$, $\ell_F = (2F)^{-1/3}$):
     $$\tau_{\rm L}^{y,(1D)} = \frac{\pi}{\beta}\left([\mathrm{Ai}'(0)]^2 - [\mathrm{Ai}'(\chi_0)]^2 + \chi_0[\mathrm{Ai}(\chi_0)]^2\right) \xrightarrow{\kappa\gg 1} C_y F^{-2/3}, \qquad C_y = 2^{1/3}\pi[\mathrm{Ai}'(0)]^2 = 0.2651471\text{ a.u.} = 6.4136\text{ as}\cdot\text{a.u.}^{2/3},$$
     $$\tau_{\rm L}^{z,(1D)} = \frac{\pi}{\beta}\left(\chi_0\mathrm{Ai}(\chi_0)\mathrm{Bi}(\chi_0) - \mathrm{Ai}'(\chi_0)\mathrm{Bi}'(\chi_0) + \mathrm{Ai}'(0)\mathrm{Bi}'(0)\right) \xrightarrow{\kappa\gg 1} \frac{\sqrt{2I_p}}{F} - \sqrt{3}\,\tau_{\rm L}^{y,(1D)} + O(F/I_p^{5/2}).$$
     In deep tunneling, $\tau_{\rm L}^{y,(1D)}$ is **independent of $I_p$** and localized entirely within the exit Airy layer of thickness $\ell_F$.
   - For any axisymmetric 3D central potential $V(r)$ in a static uniform electric field $\mathbf{F} = -F\hat{z}$, expanding in the exact discrete orthonormal parabolic transverse basis $\{\chi_{1,m}(\xi)\}$ (eigenvalues $\beta_{1,m}(E,F) > 0$ of the field-confined $\xi$-operator) places **3D Coulomb H** ($V_C = -1/r$, exact 1-channel separation with $Z_1 = \beta_{1,0}$, $Z_2 = 1 - Z_1$) and **3D Yukawa H** ($V_Y = -Z_Y e^{-r}/r$, $Z_Y = 1.90831, a = 1$, coupled-channel potential $-\frac{Z_Y e^{-\eta/2}}{\eta} C_{mn}$, with **$99.9882\%$** of the outgoing 3D tunneling flux exiting in channel $m=0$) on the **exact same 3D parabolic footing**. For 3D Coulomb, this yields the exact longitudinal–transverse decomposition tied identically by the Hellmann–Feynman theorem:
     $$\tau_{\rm L}^{(3D)} = \frac{1}{2}\int_{\eta_1}^{\eta_2} d\eta\, u(\eta)\big[u(\eta) - i v(\eta)\big]\left(1 + \frac{\langle\xi\rangle_{\rm tr}(F)}{\eta}\right), \qquad \langle\xi\rangle_{\rm tr}(F) \equiv \frac{\int_0^\infty |\chi_1|^2\,d\xi}{\int_0^\infty |\chi_1|^2\xi^{-1}\,d\xi} = -2\left.\frac{\partial Z_1}{\partial E}\right|_F.$$
   - Putting both potentials on this **strictly like-for-like 3D parabolic barrier definition** across the Sainadh *et al.* (2019) H intensity range ($I = 1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$, $F_{\max} = 0.0525\text{--}0.0807\text{ a.u.}$):
     - **3D Coulomb** yields $\tau_{\rm L}^{y,(3D)} = 55.08 \to 42.34\text{ as}$ ($53.21\text{ as}$ at $1.95\times 10^{14}\text{ W/cm}^2$) vs. **3D Yukawa** $\tau_{\rm L}^{y,(3D)} = 44.94 \to 33.60\text{ as}$ ($42.46\text{ as}$ at $1.95\times 10^{14}\text{ W/cm}^2$), i.e., **$+22.6\%$ to $+29.7\%$** larger for 3D Coulomb ($+15.5\%$ at $1.00\times 10^{14}\text{ W/cm}^2$, $61.59$ vs. $53.30\text{ as}$). Physically, both potentials share the 3D transverse Jacobian $(1+\langle\xi\rangle_{\rm tr}/\eta)$ and repulsive 3D transverse zero-point kinetic barrier $+\beta_{1,0}/\eta \approx +0.53/\eta$; in 3D Coulomb the $-1/\eta$ tail yields net attractive $-Z_2/\eta \approx -0.46/\eta$ that **flattens** the exit slope ($F_{\rm exit}^{\rm Coul}/F = 0.870 \to 0.777$), whereas in 3D Yukawa $V_Y$ is exponentially negligible at $\eta_2$ and $+\beta_{1,0}/\eta$ **steepens** the exit slope ($F_{\rm exit}^{\rm Yuk}/F = 1.087 \to 1.120$).
     - Conversely, for the imaginary barrier time $\tau_{\rm L}^{z,(3D)}$, **3D Yukawa is larger** ($384.47 \to 242.91\text{ as}$; $351.78\text{ as}$ at $1.95\times 10^{14}$) than **3D Coulomb** ($373.69 \to 196.24\text{ as}$; $335.82\text{ as}$ at $1.95\times 10^{14}$) across $1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$ because the repulsive $+\beta_{1,0}/\eta$ makes the 3D Yukawa barrier thicker ($\eta_2 = 19.42$ vs. $15.62\text{ a.u.}$ at $1.95\times 10^{14}$).
     - An independent **non-adiabatic 6-channel 3D real-space Robin Gamow–Siegert variational calculation** ($-\partial\ln A_{\rm exit}/\partial(\delta V)$, zero adiabatic approximation, zero complex scaling of the probe) at $I = 1.95\times 10^{14}\text{ W/cm}^2$ confirms both numbers on each potential's own 3D outer barrier (`[6, 15.62]` vs. `[6, 19.42]`): $\tau_{\rm L}^y = 52.23\text{ as}$ (Coulomb) vs. $42.66\text{ as}$ (Yukawa, $+22.4\%$, matching adiabatic 3D parabolic to $1.8\%$ / $0.47\%$) and $\tau_{\rm L}^z(\Gamma) = 268.10\text{ as}$ vs. $297.32\text{ as}$. On identical fixed 3D radial Gaussians $M_G(r) = \exp(-((r-r_c)/1.5)^2)$, the ratio depends strongly on whether $r_c$ sits inside Yukawa's barrier or at Coulomb's exit ($r_c=5.5$: $\tau_{\rm L}^y = 16.60$ vs. $1.26\text{ as}$, $\tau_{\rm L}^z = 133.57$ vs. $90.66\text{ as}$, cross-checked against converged `Lmax=22` 3D spherical-harmonic complex scaling to $0.06\text{ as}$; $r_c=9.5$: $\tau_{\rm L}^z = 121.11$ vs. $160.01\text{ as}$).
     - **Diagnostic caveat on 1D axial reductions and pulsed probe dependence:** Putting both potentials on a naive 1D axial barrier $V(0,0,z)-Fz$ (omitting 3D transverse zero-point confinement) collapses Coulomb over the barrier at $F_{\rm OBI}^{(1D)} \approx 0.064\text{ a.u.}$ ($I \approx 2.45\times 10^{14}\text{ W/cm}^2$), reversing the 1D axial difference from $+29.4\%$ ($1.00\times 10^{14}$) and $+15.5\%$ ($1.65\times 10^{14}$) to $-19.8\%$ ($1.95\times 10^{14}$). Moreover, in pulsed broad-bandwidth TDSE (2D rotating and 3D linearly polarized), the sign of Coulomb minus Yukawa $\tau_{\rm L}^y$ depends on probe choice, gating, and exit-layer alignment. What is **universal and probe-independent** across all 1D, 2D, and 3D static and pulsed calculations is that **both 3D Coulomb and 3D Yukawa possess large, nonzero local barrier Larmor weak values ($\tau_{\rm L}^y$ and $\tau_{\rm L}^z$)** even when Yukawa's asymptotic attoclock offset vanishes.

2. **Deep-tunneling breakdown of Maier *et al.* (2026) Eq. (39):**
   - Maier *et al.* evaluated their position-resolved attoclock formula Eq. (39) only at $\kappa = 3$ (for He, $F = 0.405\text{ a.u.}$, above the over-the-barrier field). We prove by exact parity decomposition and all-orders $1/\kappa$ integration by parts at $u'=0$ that at realistic atomic tunneling strengths ($\kappa = 8.76$ for Sainadh H; $\kappa = 12.14\text{--}15.18$ for Hofmann He), all perturbative $1/\kappa$ endpoint terms are purely real in the denominator ($-\kappa^{-2} - 20\kappa^{-4} + \dots$, un-ionized bound-state polarization) and purely imaginary in the numerator ($+2i\kappa^{-3} + \dots$). Consequently, $\tau_{\rm A}(u=0)$ collapses exponentially,
     $$\tau_{\rm A}(u=0) = \tilde{\tau}\,\frac{\sqrt{\pi}}{4}\kappa^{5/2} e^{-2\kappa/3}\left(1 - \frac{\sqrt{\pi}}{2\sqrt{\kappa}} + O(\kappa^{-1})\right)$$
     ($40.16\text{ as}$ at $\kappa=8.76 \to 3.53\text{ as}$ at $\kappa=15.18$), while destructive interference between the algebraic bound-state tail and the exponentially small tunneling wave around $u_{\rm crit} \sim \big(\frac{2}{\sqrt{\pi}\kappa^{3/2}} e^{2\kappa/3}\big)^{1/5}$ produces giant anomalous spikes up to $|\tau_{\rm A}|_{\max} = 4602.7\text{ as}$ ($x = 24.7\text{ a.u.}$, $\kappa=8.76$) and $4094.2\text{ as}$ ($x = 112.9\text{ a.u.}$, $\kappa=15.18$).

3. **3D pulsed rotating-field attoclock weak values and universal quasistatic Coulomb law:**
   - Beyond the saddle-point approximation (SPA), exact reflection symmetry of the 3D length-gauge SFA integrand for any symmetric pulse and short-range $1s$ state forces $\mathrm{Re}\,\langle t'\rangle_{\rm w}^{\rm ion}(\mathbf{p}_{\rm peak}; \infty) = 0$ identically at $\theta = 0^\circ$ for arbitrary Keldysh parameter $\gamma$ and pulse bandwidth (verified to $-2.46\times 10^{-9}\text{ as}$ for the Sainadh 6 fs, 770 nm, $\epsilon=0.84$, $\gamma=1.04$ pulse, vs. $\mp 327.17\text{ as}$ at $\theta = \pm 5^\circ$).
   - Within 3D Analytical R-Matrix (ARM) theory, we prove that the continuum Coulomb delay approaches a field-independent universal quasistatic limit $|\Delta t_i^C|_{\gamma\to 0} = Z_{\rm eff}\pi/(2I_p)^{3/2}$ ($75.99\text{ as}$ for H, $31.28\text{ as}$ for He, $60.96\text{ as}$ for Ar, $90.27\text{ as}$ for Xe). At $\theta = 0^\circ$, $\mathrm{Re}\,\Delta t_{\rm sub}^C = 0.00\text{ as}$ identically, while the position-resolved attoclock weak value $\tau_{\rm A}(r)$ **grows** monotonically in the continuum—the opposite spatial profile of Maier *et al.*'s short-range decay curve. For Sainadh H at $I = 1.95\times 10^{14}\text{ W/cm}^2$, $\tau_{\rm A}(r)$ rises from $0.00\text{ as}$ at $r_{\rm exit} = 7.53\text{ a.u.}$ to $53.41\text{ as}$ ($70.4\%$) at $r = 11.7\text{ a.u.}$, $69.35\text{ as}$ ($91.4\%$) at $r = 24.3\text{ a.u.}$, and $75.91\text{ as}$ ($11.00^\circ$) asymptotically (matching Sainadh's measured $10.87^\circ \pm 1.42^\circ$), whereas 3D Yukawa stays $\le 0.217^\circ$ ($1.41\text{ as}$) across all intensities (within Sainadh's $0.25^\circ / 1.8\text{ as}$ bound). For Wang *et al.*'s (2021) Xe ATI rings ($45\text{ TW/cm}^2$, 800 nm, 40 fs, $\gamma=1.91$), $\mathrm{Re}\,\Delta t_{\rm sub}^C = 0.00\text{ as}$ while $|\Delta t_{\rm cont}^C(E)|$ varies from $111.44\text{ as}$ ($22.34^\circ$) at $E=1.5\text{ eV}$ to $89.14\text{ as}$ ($7.29^\circ$) at $E=9.0\text{ eV}$.
   - Thus the three strong-field clock families obey three incompatible $(Z_{\rm eff}, I_p, F)$ scaling laws: far-field attoclock $|\Delta t_i^C| \propto Z_{\rm eff} I_p^{-3/2}$ (continuum), real Larmor $\tau_{\rm L}^y \propto F_{\rm exit}^{-2/3}$ (exit Airy layer), and imaginary Larmor / transverse squeezing $\tau_{\rm L}^z \approx \mathrm{Im}\,t_s \sim \sqrt{2I_p}/F - \sqrt{3}\tau_{\rm L}^y$ (barrier bulk).

4. **Exact broad-bandwidth Two-State-Vector (TSV) weak-value framework verified against direct Pauli-TDSE in 1D, 2D rotating, and 3D linearly polarized pulses:**
   - Without assuming fixed energy, fixed turning points, or an ad-hoc flux normalization $\sigma$, the linear spin response of a post-selected photoelectron state $|\psi_{\mathbf{p}}^{(-)}(t_f)\rangle$ to any weak localized probe $\hat{H}_{\rm probe} = \Omega_{\rm L}\hat{M}(\mathbf{r},t)\hat{S}_z$ obeys the exact time-dependent identity
     $$\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M}) = \tau_{\rm L}^y(\mathbf{p}; \hat{M}) - i\tau_{\rm L}^z(\mathbf{p}; \hat{M}) = \frac{\int_{t_0}^{t_f} dt\, \langle \Phi_{\mathbf{p}}^{(-)}(t)|\hat{M}(\mathbf{r},t)|\Psi_0^{(+)}(t)\rangle}{\langle \psi_{\mathbf{p}}^{(-)}(t_f)|\Psi_0^{(+)}(t_f)\rangle}, \qquad \int d^d r\, w_{\rm L}(\mathbf{r},t;\mathbf{p}) = 1\ \forall t,$$
     where $|\Phi_{\mathbf{p}}^{(-)}(t)\rangle = \hat{U}(t,t_f)|\psi_{\mathbf{p}}^{(-)}(t_f)\rangle$ is backward-propagated under the full pulsed Hamiltonian. It also exposes a bound-state Zeeman dwell offset $P_{\rm bound}(\mathcal{B})(t_{\rm ion}-t_0)$ whenever the probe overlaps the bound-state tail.
   - Using an exact discrete Strang-splitting vertex formulation, we verify $\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M})$ against direct two-component Pauli-TDSE with zero free parameters across three dimensionalities:
     - **1D pulsed TDSE** (5 broad-bandwidth ATI energies, Pöschl–Teller and soft-Coulomb): agreement $1.7\times 10^{-7}\text{--}2.3\times 10^{-4}\text{ as}$, unit sum rule error $\le 3.1\times 10^{-12}$.
     - **Unitary 2D rotating elliptical attoclock TDSE** ($770\text{ nm}, \epsilon=0.84, F_{\max}=0.050\text{ a.u.}, 1.4\text{ cycles}$, $E_0 = -0.5000\text{ a.u.}$):
       * **2D Yukawa ($a=1$):** $\theta_{\rm off} = +0.04^\circ$ ($\tau_{\rm A} = +0.30\text{ as}$, vanishing), yet simultaneous local barrier Larmor time is large and nonzero: $\tau_{\rm L}^y(M_{\rm loc}) = 85.7713\text{ as}$, $\tau_{\rm L}^z(M_{\rm loc}) = 134.3580\text{ as}$ (Pauli-TDSE agreement $3.06\times 10^{-8}$ and $2.21\times 10^{-6}\text{ as}$; identical fixed probe $M_{\rm fixed}$: $40.7113, 92.4714\text{ as}$; squeezing $\tilde{\tau}_{\rm sq} = 442.0\text{ as}$).
       * **2D Coulomb:** $\theta_{\rm off} = +23.24^\circ$ ($\tau_{\rm A} = +165.79\text{ as}$), with local Larmor time $\tau_{\rm L}^y(M_{\rm loc}) = 78.6753\text{ as}$, $\tau_{\rm L}^z(M_{\rm loc}) = 93.2403\text{ as}$ (Pauli-TDSE agreement $1.89\times 10^{-6}$ and $2.78\times 10^{-6}\text{ as}$; identical fixed probe $M_{\rm fixed}$: $85.1441, 92.3307\text{ as}$; squeezing $\tilde{\tau}_{\rm sq} = 497.6\text{ as}$). Notice that the Coulomb/Yukawa ratio reverses between $M_{\rm loc}$ ($0.917$) and $M_{\rm fixed}$ ($2.091$) because $M_{\rm fixed}$ ($x=-5.5$) sits on Coulomb's exit layer ($r_{\rm out}=7$) but deep inside Yukawa's barrier ($r_{\rm out}=10$).
     - **Unitary 3D pulsed axisymmetric (linearly polarized) spherical-harmonic TDSE** ($770\text{ nm}, F_0 = 0.057084\text{ a.u.}, 1.5\text{ cycles}$, exact unsoftened 3D $-1/r$ Coulomb H and exact unsoftened 3D Yukawa H $Z_Y=1.90831, a=1$, `Norm = 1.000000000000`, `SR_err <= 6.5e-13`):
       * **3D Coulomb H ($p_{\rm pk} = 0.90\text{ a.u.}$):** ungated fixed probe $M_{\rm mid}$ ($z=6.5, w_z=1.5, w_\rho=4.0$): $\mathcal{T}_{\rm L} = (64.898, 32.951)\text{ as}$ (3D Pauli-TDSE agreement $3.3\times 10^{-7}, 1.9\times 10^{-7}\text{ as}$); peak-gated 3D parabolic outer barrier $M_{\rm own}$ ($\eta \in [5, 15.62]$): $(158.013, 43.623)\text{ as}$ (agreement $6.4\times 10^{-6}, 1.7\times 10^{-5}\text{ as}$); peak-gated fixed probes $M_{\rm in}$ ($z=5.5$), $M_{\rm mid}$ ($z=6.5$), $M_{\rm out}$ ($z=8.5$): $(56.75, 41.94)$, $(65.88, 35.27)$, $(78.08, 6.74)\text{ as}$.
       * **3D Yukawa H ($p_{\rm pk} = 0.89\text{ a.u.}$):** ungated $M_{\rm mid}$: $(84.475, 54.480)\text{ as}$ (3D Pauli-TDSE agreement $6.2\times 10^{-7}, 1.4\times 10^{-6}\text{ as}$); peak-gated $M_{\rm own}$ ($\eta \in [5, 19.42]$): $(164.480, 213.156)\text{ as}$ (agreement $1.0\times 10^{-5}, 7.8\times 10^{-7}\text{ as}$); peak-gated fixed probes $M_{\rm in}, M_{\rm mid}, M_{\rm out}$: $(55.44, 63.17)$, $(73.81, 51.48)$, $(95.87, 5.90)\text{ as}$.

5. **Quantitative evaluation of near-exit spatial-phase interferometry and weak-field probes:**
   - **Exact factor-of-3 spatial-phase identity & universal ~89% atomic-scale collapse:** For the exact 1D outgoing Airy tunneling wave $\psi_E(x) \propto \mathrm{Ai}(\chi)-i\mathrm{Bi}(\chi)$, the local near-exit spatial-phase energy derivative (identically equal to $v_{\rm Bohm}(x)/F$) satisfies
     $$\tau_{\rm phase}(x_0) \equiv \left.\frac{\partial\arg\psi_E(x_0)}{\partial E}\right|_{E=-I_p} = \frac{1}{4\pi[\mathrm{Ai}(0)]^2\beta} = 3\,\tau_{\rm L}^{y,(1D)}(\infty)$$
     via Euler's reflection identity $\Gamma(\frac{1}{3})\Gamma(\frac{2}{3}) = 2\pi/\sqrt{3}$. In 3D parabolic Coulomb H at Sainadh intensities ($F_{\max} = 0.0525\text{--}0.0807\text{ a.u.}$), the corresponding ratio at $\eta_2$ is $2.86\text{--}3.10$ ($\tau_{\rm phase}^{(3D)}(\eta_2) = 152.10\text{ as}$ vs. $\tau_{\rm L}^{y,(3D)} = 53.21\text{ as}$ at $I = 1.95\times 10^{14}\text{ W/cm}^2$). Crucially, the excess over classical flight time $\tau_{\rm phase}(x)-t_{\rm cl}(x)$ collapses by essentially the **same ~89% in both 1D and 3D** within a single exit Airy length $\ell_F \approx 2.1\text{ a.u.} \approx 0.11\text{ nm}$: exactly **$89.00\%$** in 1D (universal Airy drop from $3.0000\,\tau_{\rm L}^y$ at $x_0$ to $0.3300\,\tau_{\rm L}^y$ at $x_0 + \ell_F$, i.e. $(3.0000-0.3300)/3.0000 = 89.00\%$) and **$89.28\%\text{--}89.72\%$** in 3D parabolic Coulomb ($152.10 \to 16.22\text{ as}$ at $+1\ell_F$, $1.99\text{ as}$ at $+3\ell_F$, $-0.0002\text{ as}$ asymptotically at $I = 1.95\times 10^{14}\text{ W/cm}^2$), because both are governed locally by the universal Airy exit-layer connection formula (with $< 1\%$ subleading Coulomb curvature). Thus near-exit spatial-phase interferometry does **not** directly equal $\tau_{\rm L}^y$ (it yields $\approx 3\tau_{\rm L}^y$ at $x_0$) and requires sub-nanometer spatial localization ($\Delta r \lesssim \ell_F \approx 0.1\text{ nm}$, unreachable by optical dipole fields with $\lambda_{\rm IR}/\ell_F \sim 7\times 10^3$, pointing instead toward atomic-scale localized probes such as neighboring-atom/dimer core perturbations at bond length $R \sim r_{\rm exit}$).
   - **Two-color ($\omega + 2\omega$) weak-field interferometry:** By the TSV identity, a weak second-harmonic field $\varepsilon\,\mathbf{r}\cdot\mathbf{F}_{2\omega}(t)$ probes $\int dt\int d^dr\,(\mathbf{r}\cdot\mathbf{F}_{2\omega}) w_{\rm L}(\mathbf{r},t;\mathbf{p})$. In our unitary 2D rotating-field TDSE, the real part (phase shift) is continuum-dominated with **opposite sign** to the barrier contribution (Yukawa: $\text{Bar}=-46.7$, $\text{Cont}=+108.6$, $\text{Tot}=+60.9$; Coulomb: $\text{Bar}=-13.7$, $\text{Cont}=+43.0$, $\text{Tot}=+25.9$), whereas the imaginary part (yield modulation) is barrier-dominated (Yukawa: $\text{Bar}=+105.9$, $\text{Cont}=-23.5$, $\text{Tot}=+89.7$; Coulomb: $\text{Bar}=+51.2$, $\text{Cont}=-11.9$, $\text{Tot}=+43.0$), probing the imaginary traversal time $\tau_{\rm L}^z$ rather than $\tau_{\rm L}^y$.

## Claim

`partial result`

We provide an analytical and high-precision computational extension of Maier *et al.*'s (2026) weak-value reconciliation to static 3D Coulomb and 3D Yukawa atoms, pulsed 1D / 2D rotating-field / 3D linearly polarized single-active-electron TDSE local weak values (verified directly against Pauli-TDSE), 3D pulsed rotating-field non-SPA SFA and ARM attoclock benchmarks for H, He, and Xe, and quantitative calibration of near-exit spatial-phase and two-color interferometric observables. Both the full 3D pulsed *rotating-field* (elliptical/circular) local TSV/Pauli-TDSE calculation and the laboratory experimental test asked for in the problem statement (*"test experimentally whether near-exit spatial-phase interferometry or a comparable protocol can isolate a well-defined local barrier-traversal time in strong-field ionization"*) remain open, making this strictly a `partial result`.

## Which open part

This solution addresses specific theoretical and quantitative-modeling components of PC-348 left open by Maier *et al.* (2026), Hofmann *et al.* (2019), and Wang *et al.* (2021), strictly within the single-active-electron (SAE) non-relativistic electric-dipole framework:

1. **Like-for-like 3D static-field extension from 1D $\delta$-potentials to 3D Coulomb H ($-1/r$) and 3D Yukawa H ($Z_Y=1.90831, a=1$):** Exact 3D parabolic separation (Coulomb) and 6-channel coupled parabolic formulation (Yukawa, $99.9882\%$ of outgoing flux in $m=0$), cross-checked by independent non-adiabatic 6-channel 3D real-space Robin Gamow–Siegert variational derivatives and converged `Lmax=22` 3D spherical-harmonic complex scaling.
2. **Pulsed broad-bandwidth local weak-value formulation (TSV == Pauli-TDSE):** Eliminates fixed-energy turning points and Maier *et al.*'s ad-hoc flux normalization $\sigma$ via the exact time-dependent Two-State-Vector theorem, verified numerically against direct two-component Pauli-TDSE in:
   - **1D** linearly polarized pulses (Pöschl–Teller and soft-Coulomb, 5 ATI momenta),
   - **2D** rotating elliptical attoclock pulses (simultaneous attoclock offset, Larmor weak values, momentum squeezing, and $\omega+2\omega$ spatial decomposition for 2D Yukawa and 2D Coulomb), and
   - **3D** linearly polarized axisymmetric pulses (exact unsoftened 3D $-1/r$ Coulomb H and 3D Yukawa H, ungated and peak-gated fixed and barrier-adapted 3D probes).
3. **3D pulsed rotating-field attoclock weak values and deep-tunneling correction of Maier *et al.* Eq. (39):** Exact non-SPA 3D pulsed symmetry for short-range $1s$ states, proof of the universal quasistatic ARM Coulomb delay $Z_{\rm eff}\pi/(2I_p)^{3/2}$ and continuum spatial growth curves for H, He, and Xe, and analytical/numerical proof that Maier *et al.*'s Eq. (39) breaks down at deep-tunneling $\kappa = 8.76\text{--}15.18$.
4. **Quantitative calibration of near-exit spatial-phase interferometry and weak optical probes:** Exact factor-of-3 identity $\tau_{\rm phase}(x_0) = 3\tau_{\rm L}^{y,(1D)}$ ($\approx 2.86\text{--}3.10\tau_{\rm L}^{y,(3D)}$ in 3D parabolic Coulomb), matched ~89% collapse ($89.00\%$ in 1D, $89.28\%\text{--}89.72\%$ in 3D) within one exit Airy length $\ell_F \approx 0.11\text{ nm}$, and core/barrier/continuum decomposition of $\omega+2\omega$ probes in 2D rotating TDSE.

**What remains open:**
- **3D pulsed rotating-field (elliptical/circular) local weak values:** Direct 3D time-dependent TSV and two-component Pauli-TDSE evaluation of local barrier Larmor times in a *rotating* elliptical/circular 3D laser pulse (our 3D pulsed local weak-value TDSE here is linearly polarized axisymmetric $m=0$, while our pulsed rotating-field local weak-value TDSE is in the 2D polarization plane and our 3D rotating-field attoclock calculations use non-SPA SFA and 3D ARM).
- **Beyond SAE / non-relativistic dipole physics:** Multielectron correlation, core polarization, spin–orbit coupling, and non-dipole/relativistic effects in noble gases (He, Ar, Xe).
- **Laboratory experimental realization:** Experimental implementation of an atomic-scale near-exit probe (e.g., dimer neighbor-core perturbation or sub-Ångström spatial-phase interferometry) to directly measure $\tau_{\rm L}^y$ or $\tau_{\rm phase}(x_0)$ in strong-field ionization.

## Derivation

Throughout this section we strictly distinguish **exact analytical identities** (proved directly from the stated Hamiltonians/integrals) from **asymptotic expansions**, **single-active-electron (SAE)** models, **Analytical R-Matrix (ARM)** perturbation theory, and **numerical ODE/PDE/TDSE** evaluations.

### 1. Exact Closed-Form 1D Airy Larmor Identities and Asymptotics

In the 1D static $\delta$-potential model of Maier *et al.* (2026), $\hat{H} = -\frac{1}{2}\partial_x^2 - \tilde{\kappa}\delta(x) - Fx$ with $E = -I_p$, $\tilde{\kappa} = \sqrt{2I_p}$, $x_0 = I_p/F$, $\kappa = I_p\tilde{\kappa}/F$, $\beta = (F^2/2)^{1/3}$, $\ell_F = (2F)^{-1/3}$, and $\chi(x) = (x_0 - x)/\ell_F$ ($\chi_0 = \chi(0) = I_p/\beta = \kappa^{2/3}$), the outgoing tunneling wave for $x > 0$ normalized to unit probability flux $J = \mathrm{Im}[\psi^*\psi'] = 1$ is
$$\psi(x) = u(x) - i v(x) = \sqrt{\pi\ell_F}\big(\mathrm{Ai}(\chi) - i\mathrm{Bi}(\chi)\big), \qquad \ell_F^2 = (2F)^{-2/3} = \frac{1}{2\beta}.$$
With $\psi_{\rm f}(x) = u(x)$ matching the real decaying branch and noting $2\ell_F^2 = 1/\beta$, the complex Larmor weak value integrated across the classically forbidden barrier $x \in [0, x_0]$ ($\chi \in [0, \chi_0]$) is
$$\tau_{\rm L}^{(1D)} = \tau_{\rm L}^{y,(1D)} - i\tau_{\rm L}^{z,(1D)} = 2\int_0^{x_0} u(x)\big[u(x) - i v(x)\big]\,dx = \frac{\pi}{\beta}\int_0^{\chi_0} \mathrm{Ai}(\chi)\big[\mathrm{Ai}(\chi) - i\mathrm{Bi}(\chi)\big]\,d\chi.$$
Using the exact Airy differential equation $y'' = \chi y$, direct differentiation gives for any two solutions $y_1, y_2 \in \{\mathrm{Ai}, \mathrm{Bi}\}$:
$$\frac{d}{d\chi}\Big[\chi y_1(\chi) y_2(\chi) - y_1'(\chi) y_2'(\chi)\Big] = y_1 y_2 + \chi(y_1' y_2 + y_1 y_2') - (y_1'' y_2' + y_1' y_2'') = y_1(\chi) y_2(\chi).$$
Evaluating the exact antiderivative between $\chi = 0$ and $\chi = \chi_0$ yields the **exact closed-form identities**:
$$\tau_{\rm L}^{y,(1D)} = \frac{\pi}{\beta}\Big([\mathrm{Ai}'(0)]^2 - [\mathrm{Ai}'(\chi_0)]^2 + \chi_0[\mathrm{Ai}(\chi_0)]^2\Big), \tag{1}$$
$$\tau_{\rm L}^{z,(1D)} = \frac{\pi}{\beta}\Big(\chi_0\mathrm{Ai}(\chi_0)\mathrm{Bi}(\chi_0) - \mathrm{Ai}'(\chi_0)\mathrm{Bi}'(\chi_0) + \mathrm{Ai}'(0)\mathrm{Bi}'(0)\Big). \tag{2}$$
Using $\mathrm{Ai}'(0) = -3^{-1/3}/\Gamma(\frac{1}{3})$, $\mathrm{Bi}'(0) = -\sqrt{3}\,\mathrm{Ai}'(0)$, and the large-$\chi_0$ expansions $\mathrm{Ai}(\chi_0) \sim \frac{1}{2\sqrt{\pi}}\chi_0^{-1/4} e^{-\frac{2}{3}\chi_0^{3/2}}$, $\mathrm{Bi}(\chi_0) \sim \frac{1}{\sqrt{\pi}}\chi_0^{-1/4} e^{+\frac{2}{3}\chi_0^{3/2}}$, we obtain the deep-tunneling ($\kappa = \chi_0^{3/2} \gg 1$) asymptotic laws:
$$\tau_{\rm L}^{y,(1D)} = C_y F^{-2/3} + O\!\left(\frac{e^{-4\kappa/3}}{\beta\sqrt{\chi_0}}\right), \qquad C_y = 2^{1/3}\pi[\mathrm{Ai}'(0)]^2 = \frac{2^{1/3}\pi}{3^{2/3}[\Gamma(1/3)]^2} = 0.26514709\text{ a.u.} = 6.41360\text{ as}\cdot\text{a.u.}^{2/3}, \tag{3}$$
$$\tau_{\rm L}^{z,(1D)} = \frac{\sqrt{2I_p}}{F} - \sqrt{3}\,\tau_{\rm L}^{y,(1D)} + O\!\left(\frac{F}{I_p^{5/2}}\right). \tag{4}$$
Three physical consequences follow immediately: (i) in deep tunneling, $\tau_{\rm L}^{y,(1D)}$ is strictly independent of $I_p$ because $[\mathrm{Ai}(\chi)]^2$ decays as $e^{-\frac{4}{3}\chi^{3/2}}$ inside the barrier, confining the entire real Larmor dwell density to the exit Airy layer of width $\ell_F = (2F)^{-1/3}$; (ii) $\tau_{\rm L}^{y,(1D)}$ matches Maier *et al.*'s Fig. 2b Steinberg values ($54.836\text{ as}$ at $F=0.04\text{ a.u.}$ and $26.362\text{ as}$ at $F=0.12\text{ a.u.}$ for He); (iii) the leading quantum Airy correction to the Keldysh/Büttiker–Landauer imaginary traversal time $\tau_{\rm K} = \sqrt{2I_p}/F$ in $\tau_{\rm L}^{z,(1D)}$ is exactly $-\sqrt{3}\,\tau_{\rm L}^{y,(1D)}$.

### 2. Unified 3D Parabolic Coupled-Channel Larmor Theory for 3D Coulomb and 3D Yukawa

Consider **any** 3D central atomic potential $V(r)$ in a static uniform electric field $\mathbf{F} = -F\hat{z}$ ($\hat{H} = -\frac{1}{2}\nabla^2 + V(r) - Fz$, tunneling toward $z > 0$). In parabolic coordinates $\xi = r - z \ge 0$, $\eta = r + z \ge 0$, $\varphi \in [0, 2\pi)$ with $r = \frac{\xi+\eta}{2}$, $z = \frac{\eta-\xi}{2}$, and $d^3r = \frac{\xi+\eta}{4}\,d\xi\,d\eta\,d\varphi$, write the exact $m=0$ 3D wavefunction as $\psi(\xi, \eta) = (2\pi\xi\eta)^{-1/2}\Phi(\xi,\eta)$. The exact 3D Schrödinger equation is
$$\left[-\xi\left(\partial_\xi^2 + \frac{1}{4\xi^2} - \frac{F}{4}\xi + \frac{E}{2}\right) - \eta\left(\partial_\eta^2 + \frac{1}{4\eta^2} + \frac{F}{4}\eta + \frac{E}{2}\right) + \frac{\xi+\eta}{2}V\!\left(\frac{\xi+\eta}{2}\right)\right]\Phi(\xi, \eta) = 0. \tag{5}$$
Because the electric-field term $+\frac{F}{4}\xi$ confines $\xi$ for **all** $F > 0$ independently of $V(r)$, the transverse operator $\hat{\mathcal{L}}_\xi \equiv -\partial_\xi^2 - \frac{1}{4\xi^2} + \frac{F}{4}\xi - \frac{E}{2}$ has a purely discrete, positive-definite spectrum $\{\beta_{1,m}(E,F) > 0\}$ orthonormal with weight $1/\xi$:
$$\hat{\mathcal{L}}_\xi \chi_{1,m}(\xi) = \frac{\beta_{1,m}(E,F)}{\xi}\,\chi_{1,m}(\xi), \qquad \int_0^\infty \frac{\chi_{1,m}(\xi)\chi_{1,n}(\xi)}{\xi}\,d\xi = \delta_{mn}. \tag{6}$$
At $F \to 0$ with $E = -I_p$, substituting $\xi = s^2$ maps Eq. (6) to a 2D isotropic harmonic oscillator of frequency $\sqrt{2I_p}$, giving $\beta_{1,0}(0) = \frac{1}{2}\sqrt{2I_p} = \frac{1}{2}$ for $I_p = 0.5$. Expanding $\Phi(\xi, \eta) = \sum_{m=0}^{N_{\rm ch}-1} \chi_{1,m}(\xi) f_m(\eta)$ transforms the exact 3D problem Eq. (5) into the symmetric coupled-channel ODE system:
$$-f_m''(\eta) + \left(-\frac{E}{2} - \frac{1}{4\eta^2} - \frac{F}{4}\eta + \frac{\beta_{1,m}}{\eta}\right)f_m(\eta) + \sum_{n=0}^{N_{\rm ch}-1} W_{mn}(\eta)\,f_n(\eta) = 0, \tag{7}$$
where $W_{mn}(\eta) \equiv \frac{1}{\eta}\int_0^\infty \frac{\chi_{1,m}(\xi)\chi_{1,n}(\xi)}{\xi}\frac{\xi+\eta}{2}V\!\left(\frac{\xi+\eta}{2}\right)d\xi$. Remarkably, both potentials of interest simplify cleanly:
- **3D Coulomb** ($V_C(r) = -1/r = -2/(\xi+\eta)$): $W_{mn}^{\rm Coul}(\eta) = -\frac{1}{\eta}\delta_{mn}$ is **identically diagonal**, so $N_{\rm ch}=1$ is exact with $Z_1 \equiv \beta_{1,0}$ and $Z_2 \equiv 1 - \beta_{1,0} \approx +0.46 > 0$ (net **attractive** $-Z_2/\eta$ in the $\eta$-barrier).
- **3D Yukawa** ($V_Y(r) = -Z_Y e^{-r}/r$, $Z_Y = 1.90831, a=1$): the $\eta$-dependence **factors out analytically**,
  $$W_{mn}^{\rm Yuk}(\eta) = -\frac{Z_Y e^{-\eta/2}}{\eta}\,C_{mn}, \qquad C_{mn} \equiv \int_0^\infty \frac{\chi_{1,m}(\xi)\chi_{1,n}(\xi)}{\xi}\,e^{-\xi/2}\,d\xi. \tag{8}$$
  For $\eta \gg 2$, $W^{\rm Yuk}(\eta)$ vanishes exponentially and the channels decouple completely, leaving the **repulsive** 3D transverse zero-point kinetic barrier $+\beta_{1,m}/\eta$ ($+\beta_{1,0}/\eta \approx +0.53/\eta$ in the lowest channel). Because higher channels carry much larger barriers ($\beta_{1,1} \approx 1.67, \beta_{1,2} \approx 2.91, \dots$), our full 6-channel 3D Robin Gamow–Siegert solution confirms that **$99.9882\%$** of the outgoing 3D Yukawa tunneling current exits in channel $m=0$!

Computing the exact 3D probability current through a paraboloid of constant $\eta$ ($dS_\eta(\hat{e}_\eta\cdot\nabla) = \eta\partial_\eta\,d\xi\,d\varphi$) gives $J_\eta = \sum_m \mathrm{Im}[f_m^*(\eta) f_m'(\eta)]$, while integrating a barrier projector $\mathbf{1}_{[\eta_1, \eta_2]}(\eta)$ over $d^3r = \frac{\xi+\eta}{4}\,d\xi\,d\eta\,d\varphi$ inserts the exact transverse Jacobian matrix $\frac{1}{4}(\delta_{mn} + X_{mn}/\eta)$ with $X_{mn} = \int_0^\infty \chi_{1,m}\chi_{1,n}\,d\xi$. Differentiating Eq. (6) with respect to $E$ at fixed $F$ proves the **exact Hellmann–Feynman identity** for the $m=0$ transverse expectation value:
$$\langle\xi\rangle_{\rm tr}(F) \equiv X_{00} = \frac{\int_0^\infty |\chi_{1,0}(\xi)|^2\,d\xi}{\int_0^\infty |\chi_{1,0}(\xi)|^2\,\xi^{-1}\,d\xi} = -2\left.\frac{\partial \beta_{1,0}}{\partial E}\right|_F, \tag{9}$$
which equals $1$ identically at $F=0$ and contracts smoothly with $F$ ($0.90590$ at $F=0.057084\text{ a.u.}$).

For the dominant $m=0$ / lowest adiabatic parabolic channel ($c_0(\eta)$ minimizing the local eigenvalue of the symmetric matrix $U_{mn}(\eta)$ in Eq. (7); exact 1-channel for Coulomb, and agreeing with full 6-channel non-adiabatic 3D variational calculations to $0.47\%$ for Yukawa), writing the unit-Wronskian outgoing wave as $f(\eta) = u(\eta) - i v(\eta)$ gives the **strictly like-for-like 3D parabolic Larmor weak value** across each potential's 3D parabolic barrier $[\eta_1, \eta_2]$:
$$\tau_{\rm L}^{(3D)} = \tau_{\rm L}^{y,(3D)} - i\tau_{\rm L}^{z,(3D)} = \frac{1}{2}\int_{\eta_1}^{\eta_2} d\eta\, u(\eta)\big[u(\eta) - i v(\eta)\big]\left(1 + \frac{\langle\xi\rangle_{\rm ad}(\eta)}{\eta}\right), \qquad \langle\xi\rangle_{\rm ad}(\eta) = \mathbf{c}_0(\eta)^T \mathbf{X}\,\mathbf{c}_0(\eta). \tag{10}$$
Near the outer turning point $\eta_2$, linearizing $k_\eta^2(\eta) \approx \frac{1}{4} F_{\rm exit}(\eta - \eta_2)$ yields the local exit-Airy scaling law $\tau_{\rm L}^{y,(3D)} \approx C_y F_{\rm exit}^{-2/3}(1 + \langle\xi\rangle_{\rm tr}/\eta_2)$ with
$$F_{\rm exit}^{\rm Coul} = F - \frac{4 Z_2}{\eta_2^2} - \frac{2}{\eta_2^3} < F, \qquad F_{\rm exit}^{\rm Yuk} \approx F + \frac{4 \beta_{1,0}}{\eta_2^2} - \frac{2}{\eta_2^3} > F. \tag{11}$$
Equation (11) explains the **true like-for-like 3D static contrast**:
1. Because $F_{\rm exit}^{\rm Coul} < F < F_{\rm exit}^{\rm Yuk}$ while both potentials share comparable transverse Jacobians $(1 + \langle\xi\rangle_{\rm tr}/\eta_2)$, 3D Coulomb gives a **$+22.6\%$ to $+29.7\%$** larger $\tau_{\rm L}^{y,(3D)}$ than 3D Yukawa across Sainadh intensities ($1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$; $+15.5\%$ at $1.00\times 10^{14}$), while 3D Yukawa's repulsive $+\beta_{1,0}/\eta$ makes its 3D barrier thicker and yields a **larger** $\tau_{\rm L}^{z,(3D)}$ ($384.5 \to 242.9\text{ as}$ vs. Coulomb's $373.7 \to 196.2\text{ as}$).
2. By contrast, a naive **1D axial slice** $V(0,0,z) - Fz$ omits the 3D transverse zero-point kinetic energy $+\beta_{1,0}/\eta$: for Coulomb $-1/z - Fz$, the 1D barrier peak $-2\sqrt{F}$ collapses over the barrier at $F_{\rm OBI}^{(1D)} = E_r^2/4 \approx 0.064\text{ a.u.}$ ($I \approx 2.45\times 10^{14}\text{ W/cm}^2$), causing the 1D axial Coulomb vs. Yukawa $\tau_{\rm L}^y$ difference to swing from $+29.4\%$ ($1.00\times 10^{14}$) and $+15.5\%$ ($1.65\times 10^{14}$) to $-19.8\%$ ($1.95\times 10^{14}$) before vanishing entirely at higher Sainadh intensities.

To verify Eq. (10) completely independently of any adiabatic approximation, we solve the **full non-adiabatic 6-channel 3D parabolic BVP** on $\eta \in [0, \eta_R]$ ($\eta_R = 45\text{ a.u.}$, where $e^{-\eta_R/2} = 1.7\times 10^{-10}$) with exact outgoing radiation Robin boundary conditions at $\eta_R$ and real-space perturbations $V \to V + \delta V\,M(\xi, \eta)$ (zero complex scaling of $M$). Extracting both the Gamow–Siegert resonance energy $E_{\rm res}(\delta V) = E_r - i\Gamma/2$ and the WKB-referenced outgoing channel-0 exit amplitude $A_{\rm exit}(\delta V) = f_0(\eta_R)\sqrt{k_0(\eta_R)}\,e^{-i\Phi_{\rm WKB}(\eta_2\to\eta_R; E_{\rm res})}$ (normalized at $\psi(0) = 1$) gives directly:
$$\tau_{\rm L}^{z,(3D)}(\Gamma) = -\frac{1}{2}\frac{\partial\ln\Gamma}{\partial(\delta V)}, \qquad \tau_{\rm L}^{y,(3D)} - i\tau_{\rm L}^{z,(3D)} = i\frac{\partial\ln A_{\rm exit}}{\partial(\delta V)}. \tag{12}$$
This non-adiabatic 3D calculation matches Eq. (10) to $1.8\%$ (Coulomb, $52.23$ vs. $53.21\text{ as}$) and $0.47\%$ (Yukawa, $42.66$ vs. $42.46\text{ as}$) on each potential's 3D outer barrier, and agrees to $0.06\text{ as}$ ($90.66$ vs. $90.60\text{ as}$) with an independent converged `Lmax=22` 3D spherical-harmonic complex-scaling solver on the identical radial Gaussian $M_G(r) = \exp(-((r-5.5)/1.5)^2)$.

### 3. Deep-Tunneling Breakdown of Maier *et al.* (2026) Eq. (39)

In Maier *et al.* (2026) Eq. (39), the position-resolved attoclock delay is defined via the upper-half-line momentum integral truncated at $u' = -u$ (mapping $x = x_0(1+u^2)$):
$$\tau_{\rm A}(u) = \tilde{\tau}\,\mathrm{Re}\left[\frac{N(u)}{D(u)}\right], \qquad N(u) = \int_{-u}^\infty g_2(u')\,du', \qquad D(u) = \int_{-u}^\infty g_1(u')\,du', \qquad g_m(u') \equiv \frac{(u')^m}{(u'^2+1)^2} e^{-i\kappa(u'^3/3 + u')}. \tag{13}$$
At $u = 0$ (the tunnel exit $x = x_0$), note that $g_m(-u') = (-1)^m g_m(u')^*$. Hence the **exact parity identities** hold:
$$\mathrm{Re}\,N(0) = \frac{1}{2} N(\infty), \qquad \mathrm{Im}\,D(0) = \frac{1}{2}\mathrm{Im}\,D(\infty), \tag{14}$$
where $N(\infty)$ is purely real and $D(\infty)$ is purely imaginary. Expanding $(1+u'^2)^{-2} e^{-i\kappa u'^3/3} = \sum_{j,n \ge 0} c_j \frac{(-i\kappa)^n}{3^n n!} u'^{2j+3n}$ and integrating against $e^{-i\kappa u'}$ via $\int_0^\infty u'^p e^{-i\kappa u'}\,du' = p!/(i\kappa)^{p+1}$ shows:
- For $N(0)$ ($m=2$, $p = 2j+3n+2$): phase $(-i)^n (i)^{-(2j+3n+3)} = (-1)^j i$, **purely imaginary to all orders in $1/\kappa$** ($+2i\kappa^{-3} + O(\kappa^{-5})$).
- For $D(0)$ ($m=1$, $p = 2j+3n+1$): phase $(-i)^n (i)^{-(2j+3n+2)} = (-1)^{j+1}$, **purely real to all orders in $1/\kappa$** ($-\kappa^{-2} - 20\kappa^{-4} + O(\kappa^{-6})$).

Therefore, $\mathrm{Re}\,N(0)$ and $\mathrm{Im}\,D(0)$ are **100% non-perturbative**. Evaluating the steepest-descent integral through the double pole at $u' = -i$ (including both the principal-value Gaussian term and the clockwise half-residue) yields:
$$N(\infty) = -\frac{\sqrt{\pi\kappa}}{2}\left(1 - \frac{\sqrt{\pi}}{2\sqrt{\kappa}} + O(\kappa^{-1})\right)e^{-2\kappa/3}, \qquad \tau_{\rm A}(0) = \tilde{\tau}\,\frac{\sqrt{\pi}}{4}\kappa^{5/2} e^{-2\kappa/3}\left(1 - \frac{\sqrt{\pi}}{2\sqrt{\kappa}} + O(\kappa^{-1})\right). \tag{15}$$
Physically, the $-\kappa^{-2}$ real part of $D(0)$ is un-ionized bound-state polarization introduced by the abrupt lower cutoff $u' = 0$ in Eq. (13). At $\kappa = 3$ (Maier *et al.* Fig. 3, where $e^{-2\kappa/3} = 0.135 \sim \kappa^{-2} = 0.111$), the two terms happen to be comparable, producing a smooth $28.88\text{ as}$ decay. At realistic deep-tunneling parameters ($\kappa = 8.76\text{--}15.18$), the algebraic polarization tail $|D_{\rm tail}(u)| \sim u/[\kappa(u^2+1)^3]$ overwhelms the exponentially tiny tunneling amplitude $|D(\infty)| \sim \frac{\sqrt{\pi\kappa}}{2} e^{-2\kappa/3}$ out to
$$u_{\rm crit}(\kappa) \sim \left(\frac{2}{\sqrt{\pi}\kappa^{3/2}} e^{2\kappa/3}\right)^{1/5}, \tag{16}$$
where destructive interference drives $D(u)$ near zero and creates anomalous multi-femtosecond spikes ($|\tau_{\rm A}|_{\max} = 4602.7\text{ as}$ at $x=24.7\text{ a.u.}$ for Sainadh H; $4094.2\text{ as}$ at $x=112.9\text{ a.u.}$ for Hofmann He).

### 4. Exact Non-SPA 3D Pulsed Symmetry and Universal Quasistatic ARM Coulomb Law

#### 4.1 Exact Non-SPA 3D Pulsed Rotating-Field Symmetry (Short-Range $1s$)
Consider a 3D short-range $1s$ bound state $\phi_0(\mathbf{q}) = f(q^2)$ ionized by a symmetric rotating elliptical pulse $\mathbf{A}(t) = A_{\max} f(t)\big(-\sin(\omega t)\hat{x} + \epsilon\cos(\omega t)\hat{y}\big)$ with even envelope $f(-t) = f(t)$ and $\mathbf{E}(t) = -\dot{\mathbf{A}}(t)$. In the length-gauge SFA amplitude (without SPA), $a(\mathbf{p}) = \int_{-T}^{T} dt'\,\xi(\mathbf{p},t')$ with $\xi(\mathbf{p},t') \propto \big[(\mathbf{p}+\mathbf{A}(t'))\cdot\mathbf{E}(t')\big]\,h\big((\mathbf{p}+\mathbf{A}(t'))^2\big)\exp\big(i S_V(\mathbf{p},t') + i I_p t'\big)$, where $S_V(\mathbf{p},t') = \frac{1}{2}\int_0^{t'} (\mathbf{p}+\mathbf{A}(\tau))^2\,d\tau$. Along the zero-offset axis $\theta = 0$ ($\mathbf{p} = (0, -p)$):
- $A_x(-t) = -A_x(t)$, $A_y(-t) = +A_y(t)$, $E_x(-t) = +E_x(t)$, $E_y(-t) = -E_y(t)$;
- $(\mathbf{p}+\mathbf{A}(-t))^2 = (\mathbf{p}+\mathbf{A}(t))^2$ is even, so $S_V(\mathbf{p},-t) = -S_V(\mathbf{p},t)$ is odd;
- $(\mathbf{p}+\mathbf{A}(-t))\cdot\mathbf{E}(-t) = -\big[(\mathbf{p}+\mathbf{A}(t))\cdot\mathbf{E}(t)\big]$ is odd.

Hence $\xi(\mathbf{p},-t) = -\xi(\mathbf{p},t)^*$ identically. Consequently, $a(\mathbf{p}) = \int_{-T}^T \xi\,dt'$ is **purely imaginary** while $\int_{-T}^T t'\,\xi\,dt'$ is **purely real**, proving **exactly beyond SPA** for arbitrary pulse duration, ellipticity $\epsilon$, and Keldysh parameter $\gamma$:
$$\tau_{\rm A}^{\rm SR}(\theta = 0) \equiv \mathrm{Re}\,\langle t'\rangle_{\rm w}^{\rm ion}(\mathbf{p}; \infty) = \mathrm{Re}\left[\frac{\int_{-T}^T t'\,\xi(\mathbf{p},t')\,dt'}{\int_{-T}^T \xi(\mathbf{p},t')\,dt'}\right] = 0. \tag{17}$$

#### 4.2 Universal Quasistatic Limit and Spatial Growth of 3D Pulsed ARM Coulomb Delay
In 3D ARM theory (Torlina *et al.* 2015, SM; Maier *et al.* 2026, App. A.2), the potential $U(r)$ introduces the complex eikonal action $W_C(t_{\rm obs}, \mathbf{p}, t_s^0) = W_C^{\rm sub} + W_C^{\rm cont}(t_{\rm obs})$ integrated along the complex SFA saddle trajectory $\mathbf{r}_s(\tau) = \int_{t_s^0}^\tau (\mathbf{p}+\mathbf{A}(\tau'))\,d\tau'$ from $t_s^0 - i\tilde{\kappa}^{-2}$ to $t_i = \mathrm{Re}\,t_s^0$ (sub-barrier) and from $t_i$ to $t_{\rm obs}$ (continuum), shifting the attoclock weak value by $\Delta t_s^C(t_{\rm obs}) = -\big(\partial W_C/\partial I_p\big)_{\tilde{\kappa}=\text{const}}$.

At $\theta = 0$ ($t_i = 0$, $t_s^0 = i\tau_T$), along the vertical sub-barrier contour $\tau = i s$ ($s \in [0, \tau_T - \tilde{\kappa}^{-2}]$), $r_{s,x}(is)$ is real, $r_{s,y}(is)$ is imaginary, $r_s^2(is) > 0$, and $d\tau = i\,ds$ makes $W_C^{\rm sub}$ **purely imaginary**, so $\mathrm{Re}\,\Delta t_{\rm sub}^C = 0$ identically at $\theta = 0$. In the quasistatic limit ($\gamma \to 0$, $\mathbf{E}(t) \approx F\hat{x}$), $r_s(t) = \frac{I_p}{F} + \frac{1}{2} F t^2$ along $t \ge 0$. Differentiating $W_C^{\rm cont}(T) = \int_0^T \frac{-Z_{\rm eff}}{I_p/F + \frac{1}{2} F t^2}\,dt$ with respect to $I_p$ gives the **exact quasistatic closed form**:
$$\Delta t_{\rm cont}^C(T)\Big|_{\gamma\to 0} = -\frac{\partial}{\partial I_p}\left[-Z_{\rm eff}\sqrt{\frac{2}{I_p}}\arctan\!\left(\frac{F T}{\sqrt{2I_p}}\right)\right] \xrightarrow{T\to\infty} -\frac{Z_{\rm eff}\pi}{(2I_p)^{3/2}}. \tag{18}$$
Thus $|\Delta t_i^C|_{\gamma\to 0} = Z_{\rm eff}\pi/(2I_p)^{3/2}$ is **strictly independent of laser field strength $F$** ($75.99\text{ as}$ for H, $31.28\text{ as}$ for He, $60.96\text{ as}$ for Ar, $90.27\text{ as}$ for Xe), while the position-resolved ARM delay $\tau_{\rm A}(r)$ is zero at $r_{\rm exit}$ and grows monotonically across the continuum. Converting time delay to angular offset gives $\theta_{\rm off} = \frac{F_{\max}}{p_{\rm peak}}|\mathrm{Re}\,\Delta t_s^C|$, reducing to $\omega(\epsilon + \frac{1-\epsilon^2}{\epsilon})|\Delta t_s^C|$ adiabatically (Hofmann *et al.* 2019).

### 5. Exact Broad-Bandwidth Two-State-Vector (TSV) Weak-Value Theorem for Pulsed TDSE

In ultrashort laser pulses, energy is not conserved and no fixed pair of turning points exists. Let $\hat{H}_0(t) = \frac{1}{2}\hat{\mathbf{p}}^2 + V(\mathbf{r}) + \mathbf{r}\cdot\mathbf{E}(t)$ be the full time-dependent atomic Hamiltonian on $[t_0, t_f]$ with initial bound state $|\Psi_0^{(+)}(t_0)\rangle = |\phi_0\rangle$ and unitary propagator $\hat{U}(t, t')$. Add a weak localized Larmor perturbation $\hat{H}_{\rm L}(t) = \Omega_{\rm L}\hat{M}(\mathbf{r},t)\hat{S}_z$ for a spin initially polarized along $+x$, $|\chi_i\rangle = \frac{1}{\sqrt{2}}(|\uparrow\rangle + |\downarrow\rangle)$.

By first-order time-dependent perturbation theory in $\Omega_{\rm L} \to 0$, the exact spin-projected ionization amplitudes onto any post-selected asymptotic state $|\psi_{\mathbf{p}}^{(-)}(t_f)\rangle$ are
$$a_\pm(\mathbf{p}) = \langle\psi_{\mathbf{p}}^{(-)}(t_f)|\Psi_\pm(t_f)\rangle = a_0(\mathbf{p})\left[1 \mp \frac{i\Omega_{\rm L}}{2}\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M}) + O(\Omega_{\rm L}^2)\right], \tag{19}$$
where $|\Phi_{\mathbf{p}}^{(-)}(t)\rangle \equiv \hat{U}(t, t_f)|\psi_{\mathbf{p}}^{(-)}(t_f)\rangle$ is backward-propagated from $t_f$ to $t$, and
$$\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M}) \equiv \int_{t_0}^{t_f} dt\,\frac{\langle\Phi_{\mathbf{p}}^{(-)}(t)|\hat{M}(\mathbf{r},t)|\Psi_0^{(+)}(t)\rangle}{\langle\psi_{\mathbf{p}}^{(-)}(t_f)|\Psi_0^{(+)}(t_f)\rangle} = \int_{t_0}^{t_f} dt\int d^d r\, M(\mathbf{r},t)\, w_{\rm L}(\mathbf{r},t;\mathbf{p}). \tag{20}$$
Hence the Larmor precession angle $\phi_y = \arg(a_-/a_+)$ and spin-alignment shift $\phi_z = \ln|a_-/a_+|$ satisfy the **exact identities**:
$$\tau_{\rm L}^y(\mathbf{p}; \hat{M}) \equiv \lim_{\Omega_{\rm L}\to 0}\frac{\phi_y}{\Omega_{\rm L}} = \mathrm{Re}\,\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M}), \qquad \tau_{\rm L}^z(\mathbf{p}; \hat{M}) \equiv \lim_{\Omega_{\rm L}\to 0}\frac{\phi_z}{\Omega_{\rm L}} = -\mathrm{Im}\,\mathcal{T}_{\rm L}(\mathbf{p}; \hat{M}), \tag{21}$$
with the **exact unit sum rule** at every instant $t \in [t_0, t_f]$ guaranteed by unitarity of $\hat{U}(t, t_f)$:
$$\int d^d r\, w_{\rm L}(\mathbf{r},t;\mathbf{p}) = \frac{\langle\Phi_{\mathbf{p}}^{(-)}(t)|\Psi_0^{(+)}(t)\rangle}{\langle\psi_{\mathbf{p}}^{(-)}(t_f)|\Psi_0^{(+)}(t_f)\rangle} = 1. \tag{22}$$
**Bound-state Zeeman dwell shift & temporal gating:** For an ungated probe $M(\mathbf{r})$ overlapping the bound-state tail, pre-ionization evolution contributes a real offset $\Delta\tau_{\rm L}^y \approx P_{\rm bound}(M)(t_{\rm ion}-t_0)$ proportional to wait duration (absent in two-lead BEC scattering, Ramos *et al.* 2020), which is eliminated either by placing $M$ outside the bound core or by gating $M(\mathbf{r}, t) = g(t)M(\mathbf{r})$ around the ionization peak.

**Exact discrete Strang-splitting realization (1D, 2D, and 3D spherical harmonics):** For any unitary symmetric split step $\hat{U}_n(\varepsilon) = e^{-i\frac{\Delta t}{2}(\hat{V}_{{\rm L},n} + \varepsilon\hat{M}_{n+1})}\hat{U}_{\rm kin/at}(\Delta t)e^{-i\frac{\Delta t}{2}(\hat{V}_{{\rm L},n} + \varepsilon\hat{M}_n)}$ (using FFT kinetic propagation in 1D/2D and exact unitary Crank–Nicolson on a stretched finite-volume symmetric tridiagonal radial grid + orthogonal Gauss–Legendre DVR in $\cos\theta$ for 3D axisymmetric $m=0$ spherical harmonics), exact differentiation produces the discrete trapezoidal sum on vertices $t_n$, guaranteeing both Eq. (22) and TSV == Pauli-TDSE agreement to $O(\Omega_{\rm L}^2)$.

### 6. Exact Factor-of-3 Near-Exit Spatial-Phase Identity and Universal ~89% Collapse

For the exact 1D static triangular-barrier outgoing wave $\psi_E(x) = \sqrt{\pi\ell_F}\big(\mathrm{Bi}(\chi) + i\mathrm{Ai}(\chi)\big)$ (where $\arg\psi_E(x) \sim \Phi_{\rm WKB}(x_0 \to x) + \frac{\pi}{4}$ as $x \to \infty$), differentiating $\arg\psi_E(x)$ with respect to $E$ using $\partial_E\chi = -1/\beta$ and the Airy Wronskian $\mathrm{Ai}\,\mathrm{Bi}' - \mathrm{Ai}'\,\mathrm{Bi} = 1/\pi$ gives:
$$\tau_{\rm phase}(x) \equiv \left.\frac{\partial\arg\psi_E(x)}{\partial E}\right|_{E=-I_p} = \frac{1}{\pi\beta\big([\mathrm{Ai}(\chi)]^2 + [\mathrm{Bi}(\chi)]^2\big)}, \qquad v_{\rm Bohm}(x) = F\,\tau_{\rm phase}(x). \tag{23}$$
At the tunnel exit $x = x_0$ ($\chi = 0$), using $\mathrm{Bi}(0) = \sqrt{3}\,\mathrm{Ai}(0)$ and Euler's reflection identity $\Gamma(\frac{1}{3})\Gamma(\frac{2}{3}) = 2\pi/\sqrt{3}$:
$$\frac{\tau_{\rm phase}(x_0)}{\tau_{\rm L}^{y,(1D)}(\infty)} = \frac{1/(4\pi[\mathrm{Ai}(0)]^2\beta)}{\pi[\mathrm{Ai}'(0)]^2/\beta} = \frac{9}{4\pi^2}\big[\Gamma(\tfrac{1}{3})\Gamma(\tfrac{2}{3})\big]^2 = 3. \tag{24}$$
Outside the exit, subtracting the classical flight time $t_{\rm cl}(x) = \sqrt{2(x-x_0)/F} = \sqrt{-\chi}/\beta$ gives the **universal 1D Airy excess collapse** at $x = x_0 + \ell_F$ ($\chi = -1$), independent of $F$ and $I_p$:
$$1 - \frac{\tau_{\rm phase}(x_0+\ell_F) - t_{\rm cl}(x_0+\ell_F)}{\tau_{\rm phase}(x_0)} = 1 - \frac{\frac{1}{\pi([\mathrm{Ai}(-1)]^2 + [\mathrm{Bi}(-1)]^2)} - 1}{\frac{1}{4\pi[\mathrm{Ai}(0)]^2}} = 1 - \frac{0.3300}{3.0000} = 89.00\%. \tag{25}$$
In 3D parabolic Coulomb H, computing $\tau_{\rm phase}^{(3D)}(\eta) = \mathrm{Im}\big[\partial_E\chi_2^{\rm out}/\chi_2^{\rm out}\big]_F$ with the exact parabolic classical flight time $t_{\rm cl}(\eta) = \int_{\eta_2}^\eta \frac{1}{4}(1+\langle\xi\rangle_{\rm tr}/\eta')\,d\eta'/k_\eta(\eta')$ yields virtually the **same collapse** within $1\,\ell_F^{\rm exit} = (2F_{\rm exit})^{-1/3} \approx 2.1\text{ a.u.} \approx 0.11\text{ nm}$: **$89.28\%\text{--}89.72\%$** across $I = 1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$ (within $<1\%$ of Eq. (25) because the local turning-point wave is universally Airy-governed).

Finally, applying the TSV theorem Eq. (20) to a weak second-harmonic optical probe $\delta\hat{H}(t) = \varepsilon\,\mathbf{r}\cdot\mathbf{F}_{2\omega}(t)$ yields the exact linear response $\partial_\varepsilon\ln a(\mathbf{p})|_0 = -i\int dt\int d^dr\,(\mathbf{r}\cdot\mathbf{F}_{2\omega}(t))\,w_{\rm L}(\mathbf{r},t;\mathbf{p})$, enabling an exact additive decomposition into atomic core, barrier, and continuum regions.

## Verification

All analytical identities, benchmarks, and 1D/2D/3D TDSE calculations are independently reproduced by the self-contained Python 3 script `/workspace/submission/PC-000348/verify.py` (dependencies: Python 3 stdlib, `numpy`, and `scipy` only; zero network calls). Executed via `python3 /workspace/submission/PC-000348/verify.py`, it exits with code `0` in **58.97 s** and passes all assertions across all seven verification modules:

- **Section 1 (1D Airy & Factor-of-3):** Verifies Eqs. (1)–(4) against adaptive quadrature to $\le 3.4\times 10^{-14}\text{ a.u.}$, Eq. (24) ($\tau_{\rm phase}(x_0)/\tau_{\rm L}^{y,(1D)}(\infty) = 3.000000000000000$), and Eq. (25) (exact universal 1D Airy collapse of $89.00\%$ from $3.0000$ to $0.3300\,\tau_{\rm L}^y$ within $1\,\ell_F$).
- **Section 2 (Like-for-Like 3D Parabolic Coulomb vs. 3D Yukawa, Non-Adiabatic 6-Channel 3D Robin Variational Check, Matched 1D Axial Diagnostic & 3D Phase):** Verifies $Z_1(0) = 0.5$, $\langle\xi\rangle_{\rm tr}(0) = 1.0$, Hellmann–Feynman Eq. (9) ($1.94\times 10^{-8}$), 10–13 digit 3D spherical-harmonic vs. parabolic Coulomb Stark resonance agreement, full strictly like-for-like 3D parabolic Coulomb vs. 3D Yukawa table ($+15.5\%$ at $1.00\times 10^{14}$, $+22.6\%\text{--}+29.7\%$ across $1.65\text{--}3.90\times 10^{14}$ for $\tau_{\rm L}^{y,(3D)}$; 3D Yukawa $\tau_{\rm L}^{z,(3D)} >$ 3D Coulomb), matched 1D axial diagnostic ($+29.4\%, +15.5\%, -19.8\%$ and 1D OBI collapse at $2.65\times 10^{14}$), independent non-adiabatic 6-channel 3D real-space Robin Gamow–Siegert variational checks ($m=0$ flux $99.9882\%$; outer-barrier $\tau_{\rm L}^y = 52.23$ vs. $42.66\text{ as}$; identical fixed Gaussians $r_c = 5.5, 7.5, 9.5$; converged `Lmax=22` SphCS cross-check to $0.06\text{ as}$), and 3D parabolic spatial-phase collapse ($89.28\%\text{--}89.72\%$, within $<1\%$ of 1D's $89.00\%$).
- **Section 3 (Maier Eq. 39 Breakdown):** Reproduces Maier *et al.* Fig. 3 ($28.88\text{ as}$ at $\kappa=3$), verifies exact parity Eqs. (14) to $<10^{-11}$, and confirms exponential suppression of $\tau_{\rm A}(0)$ and multi-femtosecond spikes at $\kappa = 6.2\text{--}15.18$.
- **Section 4 (3D Pulsed Rotating-Field Attoclock Weak Values):** Verifies non-SPA symmetry Eq. (17) ($-2.46\times 10^{-9}\text{ as}$ at $\theta=0^\circ$), quasistatic Coulomb limit Eq. (18) ($76.00\text{ as}$ at 4000 nm vs. $75.99\text{ as}$ exact), and full Sainadh H (Coulomb + Yukawa + spatial growth), Torlina H, Hofmann He, and Wang Xe benchmarks.
- **Section 5 (1D Pulsed Broad-Bandwidth TDSE):** Verifies TSV vs. direct two-component Pauli-TDSE to $1.7\times 10^{-7}\text{--}2.3\times 10^{-4}\text{ as}$ and unit sum rule to $\le 3.1\times 10^{-12}$ across 5 ATI momenta.
- **Section 6 (Unitary 2D Rotating Elliptical Attoclock TDSE):** Converged FFT-Lanczos ground states (residual $\le 5.3\times 10^{-13}$), norm conservation ($1.000000000000$), unit sum rule ($\le 3.57\times 10^{-13}$), TSV vs. Pauli-TDSE agreement ($3.06\times 10^{-8}\text{--}2.78\times 10^{-6}\text{ as}$), and explicit probe-dependence summary (`M_loc` Coul/Yuk $= 0.917$ vs. `M_fixed` $= 2.091$).
- **Section 7 (Exact Unitary 3D Pulsed Axisymmetric Spherical-Harmonic TDSE):** Exact unsoftened 3D $-1/r$ Coulomb H and 3D Yukawa H ($Z_Y=1.90831, a=1$) in a 1.5-cycle 770 nm pulse at $F_0 = 0.057084\text{ a.u.}$; strict unitarity (`Norm = 1.000000000000`), radial/angular convergence (`edge/yld <= 7.3e-4`, `topL/yld <= 4.6e-7`), 3D unit sum rule ($\le 6.52\times 10^{-13}$), and direct 3D two-component Pauli-TDSE agreement ($1.9\times 10^{-7}\text{--}1.7\times 10^{-5}\text{ as}$) on both ungated fixed and peak-gated 3D parabolic barrier probes.

Verbatim output of `python3 /workspace/submission/PC-000348/verify.py`:

```text
================================================================================
SECTION 1: EXACT 1D AIRY LARMOR & FACTOR-OF-3 SPATIAL-PHASE IDENTITIES
================================================================================
Universal 1D prefactor C_y = 2^(1/3)*pi*Ai'(0)^2 = 0.2651470927 au = 6.413601 as*au^(2/3)
Exact ratio Bi'(0)/Ai'(0) = -1.732050807568877 (exact -sqrt(3) = -1.732050807568877)
Exact factor-of-3 identity tau_phase(x0)/tau_L^y(inf) = 3.000000000000000 [PASS]
  He (Maier Fig.2a, k=3)    : tau_y=11.667 as (asymp=11.719, err=2.2e-16) | tau_z= 59.684 as (asymp= 60.014, err=2.8e-14)
  He (Maier Fig.2b, F=0.04) : tau_y=54.836 as (asymp=54.836, err=1.3e-15) | tau_z=717.920 as (asymp=717.948, err=1.1e-14)
  He (Maier Fig.2b, F=0.12) : tau_y=26.362 as (asymp=26.362, err=6.7e-16) | tau_z=225.231 as (asymp=225.315, err=5.3e-15)
  H  (Sainadh 1.95e14)      : tau_y=43.261 as (asymp=43.261, err=1.6e-15) | tau_z=348.635 as (asymp=348.812, err=3.4e-14)

1D Spatial-phase excess tau_phase(x) - t_cl(x) at F=0.057084 au (x0=8.759 au, ell_F=2.061 au, tau_L^y=43.26 as):
  x = x0  -1.0*ell_F (  6.70 au): tau_phase=  44.33 as, excess= +44.33 as (excess/tau_L^y=+1.0246)
  x = x0  +0.0*ell_F (  8.76 au): tau_phase= 129.78 as, excess=+129.78 as (excess/tau_L^y=+3.0000)
  x = x0  +0.5*ell_F (  9.79 au): tau_phase= 176.38 as, excess= +31.02 as (excess/tau_L^y=+0.7171)
  x = x0  +1.0*ell_F ( 10.82 au): tau_phase= 219.84 as, excess= +14.27 as (excess/tau_L^y=+0.3300)
  x = x0  +2.0*ell_F ( 12.88 au): tau_phase= 295.13 as, excess=  +4.42 as (excess/tau_L^y=+0.1022)
  x = x0  +5.0*ell_F ( 19.07 au): tau_phase= 460.22 as, excess=  +0.56 as (excess/tau_L^y=+0.0129)
  x = x0 +50.0*ell_F (111.83 au): tau_phase=1453.56 as, excess=  +0.00 as (excess/tau_L^y=+0.0000)
Universal 1D Airy collapse within +1*ell_F: (3.0000 -> 0.3300)*tau_L^y = 89.00% drop [PASS]
Section 1 assertions: ALL PASSED.

================================================================================
SECTION 2: LIKE-FOR-LIKE 3D PARABOLIC COULOMB VS 3D YUKAWA, 3D VARIATIONAL & 3D PHASE
================================================================================
F=0 parabolic check: Z1=0.499999999999983 (err=1.7e-14), <xi>_tr=1.000000000000003 (err=3.3e-15) [PASS]
Hellmann-Feynman check at F=0.057084: <xi>_tr=0.9059007103, -2*dZ1/dE=0.9059006909 (diff=1.94e-08) [PASS]

Independent 3D H 1s Stark Resonance Cross-Check (3D Spherical-Harmonic CS vs 3D Parabolic CS):
  F=0.06: SphCS=-0.50920345 - i*2.575387e-04 | ParCS=-0.50920345 - i*2.575387e-04 | diff=7.21e-13 [PASS]
  F=0.08: SphCS=-0.51756062 - i*2.269829e-03 | ParCS=-0.51756062 - i*2.269829e-03 | diff=1.92e-11 [PASS]
  F=0.10: SphCS=-0.52741818 - i*7.269057e-03 | ParCS=-0.52741817 - i*7.269057e-03 | diff=4.92e-10 [PASS]

Strictly Like-for-Like 3D Parabolic Coulomb H vs 3D Parabolic Yukawa H (Z_Y=1.90831, a=1) vs 1D Delta H:
I(1e14)   F_max | 3D Coul ty   (par/perp) F_exC/F |  3D Yuk ty F_exY/F  Diff%   1D ty |  3D C tz  3D Y tz    1D tz
   1.00 0.04087 |    61.59as (58.9/2.7)  0.9033 |    53.30as  1.0703 +15.5% 54.05as | 502.94as 501.37as 498.05as
   1.65 0.05250 |    55.08as (51.9/3.2)  0.8697 |    44.94as  1.0867 +22.6% 45.74as | 373.69as 384.47as 381.32as
   1.95 0.05708 |    53.21as (49.8/3.4)  0.8557 |    42.46as  1.0928 +25.3% 43.26as | 335.82as 351.78as 348.68as
   2.65 0.06654 |    49.47as (45.7/3.7)  0.8255 |    38.26as  1.1046 +29.3% 39.06as | 271.09as 298.71as 295.68as
   3.00 0.07080 |    47.60as (43.8/3.8)  0.8113 |    36.69as  1.1095 +29.7% 37.48as | 246.33as 279.55as 276.54as
   3.40 0.07537 |    45.34as (41.4/3.9)  0.7957 |    35.17as  1.1145 +28.9% 35.94as | 222.05as 261.44as 258.45as
   3.90 0.08072 |    42.34as (38.4/3.9)  0.7767 |    33.60as  1.1200 +26.0% 34.34as | 196.24as 242.91as 239.93as

Diagnostic: Matched 1D Axial Barrier V(0,0,z) - F*z (omitting 3D transverse zero-point confinement):
  I=1.00e14 (F=0.04087): 1D-ax Coul=[2.49,9.84] ty=69.95as tz=417.26as | 1D-ax Yuk=[1.23,12.25] ty=54.06as tz=457.19as | diff=+29.4%
  I=1.65e14 (F=0.05250): 1D-ax Coul=[2.77,6.89] ty=52.92as tz=221.73as | 1D-ax Yuk=[1.25,9.55] ty=45.81as tz=339.48as | diff=+15.5%
  I=1.95e14 (F=0.05708): 1D-ax Coul=[2.94,5.97] ty=34.80as tz=144.03as | 1D-ax Yuk=[1.26,8.79] ty=43.38as tz=306.42as | diff=-19.8%
  I=2.65e14 (F=0.06654): 1D-ax Coul OVER THE BARRIER (2*sqrt(F)=0.5159 > |E_c|=0.5117)

Independent Non-Adiabatic 3D Real-Space Robin Gamow-Siegert Variational Check (I=1.95e14, F=0.057084 au):
  3D Coulomb Robin vs SphCS: E=-0.508214552-i*1.599788e-04 (diff=7.65e-08, eta2=15.625)
  3D Yukawa  Robin vs SphCS: E=-0.501528178-i*4.112006e-07 (diff=3.78e-06, eta2=19.426, m=0 flux=99.9882%)
  Own 3D outer bar Coul [6,15.62] : P_b=+4.04e-02 | tz(Gamma)=268.10 as | A_exit: ty= 52.23 as, tz=274.89 as
  Own 3D outer bar Yuk  [6,19.42] : P_b=+2.69e-03 | tz(Gamma)=297.32 as | A_exit: ty= 42.66 as, tz=296.88 as
  Identical fixed 3D radial Gaussian probes M_G(r) = exp(-((r - r_c)/1.5)^2):
    r_c=5.5 | 3D Coulomb H        : P_b=+3.39e-02 | tz(Gamma)=133.57 as | A_exit: ty= 16.60 as, tz=138.26 as
    r_c=5.5 | 3D Yukawa  H        : P_b=+3.51e-03 | tz(Gamma)= 90.66 as | A_exit: ty=  1.26 as, tz= 90.91 as
    r_c=7.5 | 3D Coulomb H        : P_b=+5.02e-03 | tz(Gamma)=179.26 as | A_exit: ty= 81.77 as, tz=180.50 as
    r_c=7.5 | 3D Yukawa  H        : P_b=+1.29e-04 | tz(Gamma)=124.79 as | A_exit: ty= 14.13 as, tz=124.77 as
    r_c=9.5 | 3D Coulomb H        : P_b=-7.74e-05 | tz(Gamma)=121.11 as | A_exit: ty=191.06 as, tz=120.91 as
    r_c=9.5 | 3D Yukawa  H        : P_b=+1.20e-05 | tz(Gamma)=160.01 as | A_exit: ty= 78.01 as, tz=159.98 as
  Converged 3D SphCS cross-check (r_c=5.5, w=1.5): Coul tz=133.58 as, Yuk tz=90.60 as (vs Robin 90.66 as, diff=0.06 as) [PASS]

3D Parabolic Coulomb Near-Exit Spatial-Phase Excess vs Universal 1D Airy (89.00% at +1*ell_F):
  I=1.65e14 (F=0.05250, l_F=2.22 au): tau_Ly_3D=55.08 as | tau_phase(eta2)=158.43 as (ratio=2.876) | +1*lF=16.98 as (drop=89.28%) | +3*lF=2.10 as | inf=-0.0002 as
  I=1.95e14 (F=0.05708, l_F=2.17 au): tau_Ly_3D=53.21 as | tau_phase(eta2)=152.10 as (ratio=2.859) | +1*lF=16.22 as (drop=89.34%) | +3*lF=1.99 as | inf=-0.0002 as
  I=2.65e14 (F=0.06654, l_F=2.09 au): tau_Ly_3D=49.47 as | tau_phase(eta2)=141.78 as (ratio=2.866) | +1*lF=14.94 as (drop=89.46%) | +3*lF=1.80 as | inf=-0.0002 as
  I=3.90e14 (F=0.08072, l_F=2.00 au): tau_Ly_3D=42.34 as | tau_phase(eta2)=131.26 as (ratio=3.100) | +1*lF=13.50 as (drop=89.72%) | +3*lF=1.57 as | inf=-0.0001 as
Section 2 assertions: ALL PASSED.

================================================================================
SECTION 3: DEEP-TUNNELING BREAKDOWN OF MAIER ET AL. (2026) EQ. (39)
================================================================================
  Maier Fig.3 (He, OBI)  (kap= 3.00, x0= 2.23 au): tau_A(0)= 28.88 as (asymp= 36.66 as) | max|tau_A|=   29.0 as at u=0.10 (x=   2.3 au, u_crit=1.10)
  H (Sainadh high I)     (kap= 6.20, x0= 6.20 au): tau_A(0)= 54.55 as (asymp=131.34 as) | max|tau_A|=  892.5 as at u=0.85 (x=  10.7 au, u_crit=1.35)
  H (Sainadh 1.95e14)    (kap= 8.76, x0= 8.76 au): tau_A(0)= 40.16 as (asymp= 86.92 as) | max|tau_A|= 4602.7 as at u=1.35 (x=  24.7 au, u_crit=1.72)
  He (Hofmann F=0.10)    (kap=12.14, x0= 9.03 au): tau_A(0)= 10.02 as (asymp= 16.85 as) | max|tau_A|= 2564.6 as at u=2.10 (x=  48.9 au, u_crit=2.44)
  He (Hofmann F=0.08)    (kap=15.18, x0=11.29 au): tau_A(0)=  3.53 as (asymp=  5.03 as) | max|tau_A|= 4094.2 as at u=3.00 (x= 112.9 au, u_crit=3.43)
Section 3 assertions: ALL PASSED.

================================================================================
SECTION 4: 3D PULSED ROTATING-FIELD ATTOCLOCK WEAK VALUES (NON-SPA + ARM)
================================================================================
Exact Non-SPA 3D Pulsed SFA Temporal-Delay Weak Value (Sainadh 1.95e14, 6 fs, 770 nm, eps=0.84, gamma=1.04):
  theta= +0.0 deg: Re<t'>_w =  -2.46e-09 as ( -0.0000 as), Im<t'>_w = -926.70 as
  theta= +5.0 deg: Re<t'>_w =  -3.27e+02 as (-327.1730 as), Im<t'>_w = -837.27 as
  theta= -5.0 deg: Re<t'>_w =  +3.27e+02 as (+327.1730 as), Im<t'>_w = -837.27 as
  theta=+10.0 deg: Re<t'>_w =  -5.48e+02 as (-548.1432 as), Im<t'>_w = -629.06 as

Universal Quasistatic Coulomb Attoclock Limit |Delta t_i^C| = Z_eff*pi/(2*Ip)^(3/2):
  H  (Ip=0.50000 au): |Delta t_i^C|_qs =  75.99 as
  He (Ip=0.90357 au): |Delta t_i^C|_qs =  31.28 as
  Ar (Ip=0.57915 au): |Delta t_i^C|_qs =  60.96 as
  Xe (Ip=0.44576 au): |Delta t_i^C|_qs =  90.27 as
  Numerical ARM check for H at lambda=4000 nm (gamma=0.19): ARM=76.00 as vs exact pi=75.99 as [PASS]

Sainadh et al. (2019) Atomic H (770 nm, 6 fs FWHM, eps=0.84): 3D Coulomb vs 3D Yukawa (Z_Y=1.90831, a=1):
  I=1.65e14 (F_max=0.0525, gam=1.13, r_ex=8.01 au, Im_ts=405.1 as): Coul=75.96 as (10.79 deg) | Yuk=0.160 as (0.023 deg)
  I=1.95e14 (F_max=0.0571, gam=1.04, r_ex=7.53 au, Im_ts=378.6 as): Coul=75.91 as (11.00 deg) | Yuk=0.253 as (0.037 deg)
    Spatial growth curve tau_A(r) for H Coulomb at I=1.95e14 (exp 10.87 +- 1.42 deg):
      r=   7.5 au: tau_A(r)=  0.00 as ( 0.00 deg,   0.0%)
      r=   7.8 au: tau_A(r)= 17.47 as ( 2.53 deg,  23.0%)
      r=   8.6 au: tau_A(r)= 32.75 as ( 4.74 deg,  43.1%)
      r=  11.7 au: tau_A(r)= 53.41 as ( 7.74 deg,  70.4%)
      r=  24.3 au: tau_A(r)= 69.35 as (10.05 deg,  91.4%)
      r=  58.8 au: tau_A(r)= 74.42 as (10.78 deg,  98.0%)
      r=  98.8 au: tau_A(r)= 75.47 as (10.93 deg,  99.4%)
      r= 192.0 au: tau_A(r)= 75.79 as (10.98 deg,  99.8%)
      r=1041.8 au: tau_A(r)= 75.91 as (11.00 deg, 100.0%)
  I=2.65e14 (F_max=0.0665, gam=0.89, r_ex=6.68 au, Im_ts=333.1 as): Coul=75.86 as (11.34 deg) | Yuk=0.561 as (0.084 deg)
  I=3.00e14 (F_max=0.0708, gam=0.84, r_ex=6.35 au, Im_ts=315.8 as): Coul=75.85 as (11.46 deg) | Yuk=0.762 as (0.115 deg)
  I=3.40e14 (F_max=0.0754, gam=0.79, r_ex=6.03 au, Im_ts=299.1 as): Coul=75.85 as (11.58 deg) | Yuk=1.028 as (0.157 deg)
  I=3.90e14 (F_max=0.0807, gam=0.73, r_ex=5.69 au, Im_ts=281.5 as): Coul=75.86 as (11.70 deg) | Yuk=1.408 as (0.217 deg)

Torlina et al. (2015) Single-Cycle Circular H (800 nm, eps=1.0, cos^4):
  I=1.0e14 (F_max=0.0377, r_ex=9.38 au): sub=+0.00 as, |dt_cont|=78.26 as
  I=1.5e14 (F_max=0.0462, r_ex=8.31 au): sub=+0.00 as, |dt_cont|=77.36 as
  I=2.0e14 (F_max=0.0534, r_ex=7.57 au): sub=+0.00 as, |dt_cont|=76.92 as
  I=3.0e14 (F_max=0.0654, r_ex=6.54 au): sub=+0.00 as, |dt_cont|=76.50 as

Hofmann et al. (2019) Helium (735 nm, 6 fs, eps=0.87, Ip=0.90357 au):
  F_max=0.05 au (gam=1.67, r_ex=13.42 au): ARM |dt_C|=31.55 as (sub=+0.00), Im_ts=519.6 as, 1D tau_L^y=47.26 as
  F_max=0.06 au (gam=1.39, r_ex=11.96 au): ARM |dt_C|=31.37 as (sub=+0.00), Im_ts=455.6 as, 1D tau_L^y=41.85 as
  F_max=0.08 au (gam=1.04, r_ex=9.74 au): ARM |dt_C|=31.24 as (sub=+0.00), Im_ts=363.7 as, 1D tau_L^y=34.54 as
  F_max=0.10 au (gam=0.83, r_ex=8.16 au): ARM |dt_C|=31.22 as (sub=+0.00), Im_ts=301.2 as, 1D tau_L^y=29.77 as
  F_max=0.12 au (gam=0.69, r_ex=6.99 au): ARM |dt_C|=31.23 as (sub=+0.00), Im_ts=256.3 as, 1D tau_L^y=26.36 as

Wang et al. (2021) Xenon ATI Rings (800 nm, 40 fs, eps=0.79, 45 TW/cm^2 => F_max=0.0281 au, gamma=1.91):
  ATI E= 1.5 eV (p=0.332 au, r_ex=13.31 au): Im_ts=672.0 as | dt_sub=+0.00 as, |dt_cont|=111.44 as (22.34 deg)
  ATI E= 3.0 eV (p=0.470 au, r_ex=11.58 au): Im_ts=633.9 as | dt_sub=+0.00 as, |dt_cont|= 95.52 as (13.54 deg)
  ATI E= 4.5 eV (p=0.575 au, r_ex=10.76 au): Im_ts=614.4 as | dt_sub=+0.00 as, |dt_cont|= 91.43 as (10.58 deg)
  ATI E= 6.0 eV (p=0.664 au, r_ex=10.34 au): Im_ts=603.9 as | dt_sub=+0.00 as, |dt_cont|= 89.97 as ( 9.02 deg)
  ATI E= 7.5 eV (p=0.742 au, r_ex=10.13 au): Im_ts=598.6 as | dt_sub=+0.00 as, |dt_cont|= 89.38 as ( 8.01 deg)
  ATI E= 9.0 eV (p=0.813 au, r_ex=10.05 au): Im_ts=596.5 as | dt_sub=+0.00 as, |dt_cont|= 89.14 as ( 7.29 deg)
Section 4 assertions: ALL PASSED.

================================================================================
SECTION 5: EXACT 1D PULSED BROAD-BANDWIDTH TDSE (TSV == PAULI-TDSE)
================================================================================
1D Exact FFT-Lanczos Ground States (L=440.0, Nx=1024): Poschl-Teller E0=-0.5000002629, Soft-Coulomb E0=-0.5000000011

  1D Short-Range (Poschl-Teller) (F0=0.055, 770 nm, 2 cyc, barrier=[1.29,9.02], P_bound=4.91e-02):
    p=0.257 (E=0.033 au, P=4.30e-04): TSV=(356.671, 238.799) as | Pauli=(356.671, 238.799) as | diff=(8.8e-05, 4.0e-05) as | SR_err=4.2e-13
    p=0.457 (E=0.104 au, P=2.24e-04): TSV=(166.416, 186.744) as | Pauli=(166.416, 186.744) as | diff=(8.5e-05, 1.3e-04) as | SR_err=4.7e-13
    p=0.200 (E=0.020 au, P=5.00e-04): TSV=(226.750, 205.271) as | Pauli=(226.750, 205.271) as | diff=(1.4e-05, 9.6e-05) as | SR_err=4.8e-13
    p=0.757 (E=0.286 au, P=2.05e-05): TSV=(278.685,  74.941) as | Pauli=(278.685,  74.941) as | diff=(2.3e-04, 2.2e-04) as | SR_err=2.4e-12
    p=1.000 (E=0.500 au, P=3.61e-06): TSV=(  2.047, 279.232) as | Pauli=(  2.047, 279.233) as | diff=(1.4e-04, 2.1e-04) as | SR_err=3.1e-12

  1D Soft-Coulomb (F0=0.055, 770 nm, 2 cyc, barrier=[2.58,6.02], P_bound=1.59e-02):
    p=0.257 (E=0.033 au, P=3.15e-02): TSV=(123.628,  92.849) as | Pauli=(123.628,  92.849) as | diff=(4.5e-06, 5.2e-06) as | SR_err=8.4e-14
    p=0.457 (E=0.104 au, P=6.79e-03): TSV=( 25.389, 173.430) as | Pauli=( 25.389, 173.430) as | diff=(2.3e-06, 7.1e-06) as | SR_err=7.2e-14
    p=0.157 (E=0.012 au, P=4.04e-02): TSV=( 69.945,  63.228) as | Pauli=( 69.945,  63.228) as | diff=(3.9e-07, 3.3e-06) as | SR_err=4.8e-14
    p=0.757 (E=0.286 au, P=3.00e-03): TSV=( 64.463, -36.966) as | Pauli=( 64.463, -36.966) as | diff=(5.8e-06, 5.2e-06) as | SR_err=1.9e-13
    p=1.000 (E=0.500 au, P=4.96e-03): TSV=( 45.439,  30.595) as | Pauli=( 45.439,  30.595) as | diff=(2.8e-06, 1.7e-07) as | SR_err=1.3e-13
Section 5 assertions: ALL PASSED.

================================================================================
SECTION 6: UNITARY 2D ROTATING-FIELD ATTOCLOCK TDSE RECONCILIATION
================================================================================
Init (0.40s, N=256, L=256.0, dx=1.0): 2D Coul a_c=0.816664 (E0=-0.50000096, res=5.3e-13) | 2D Yuk Z_y=1.997168 (E0=-0.50003409, res=5.1e-13)

  === 2D Short-Range Yukawa (a=1) (19.5s) | barrier=[2,10], Norm=1.000000000000, yield=9.640e-05, edge/yld=1.06e-02, SR_err=3.57e-13 ===
    ATTOCLOCK: theta_off= +0.04 deg (tau_A= +0.30 as) | SQUEEZING: tau_sq=442.0 as
    LARMOR (M_loc):   TSV=(85.7713, 134.3580) as | Pauli=(85.7713, 134.3580) as | diff=(3.06e-08, 2.21e-06) as
    LARMOR (M_fixed): TSV=(40.7113,  92.4714) as (identical Gaussian at x=-5.5, w=1.5)
    2w PROBE: Core=(-1.0,+7.3), Bar=(-46.7,+105.9), Cont=(+108.6,-23.5), Tot=(+60.9,+89.7)

  === 2D Long-Range Coulomb (17.4s) | barrier=[3,7], Norm=1.000000000000, yield=3.606e-02, edge/yld=1.39e-04, SR_err=3.78e-14 ===
    ATTOCLOCK: theta_off=+23.24 deg (tau_A=+165.79 as) | SQUEEZING: tau_sq=497.6 as
    LARMOR (M_loc):   TSV=(78.6753,  93.2403) as | Pauli=(78.6753,  93.2403) as | diff=(1.89e-06, 2.78e-06) as
    LARMOR (M_fixed): TSV=(85.1441,  92.3307) as (identical Gaussian at x=-5.5, w=1.5)
    2w PROBE: Core=(-3.4,+3.6), Bar=(-13.7,+51.2), Cont=(+43.0,-11.9), Tot=(+25.9,+43.0)

  2D Pulsed Probe-Dependence Summary: M_loc (barrier-adapted) Coul/Yuk = 0.917 vs M_fixed (x=-5.5, w=1.5) Coul/Yuk = 2.091 (both >40 as; sign depends on probe).
Section 6 assertions: ALL PASSED.

================================================================================
SECTION 7: EXACT UNITARY 3D PULSED AXISYMMETRIC TDSE (3D TSV == 3D PAULI-TDSE)
================================================================================
3D Spherical-Harmonic Grid (Nr=360, R_max=120.0, Lmax=26): Exact 3D Coul E0=-0.50013477 | Exact 3D Yuk E0=-0.50015421

  === 3D Exact Coulomb H (-1/r) (7.1s) | Norm=1.000000000000, yld=1.042e-02, edge/yld=3.78e-04, topL/yld=4.61e-07, SR_err=8.48e-14, p_pk=0.90 ===
    [Ungated] M_mid (z=6.5, P_b=2.0e-04): TSV=( 64.898,  32.951) as | Pauli=( 64.898,  32.951) as | diff=(3.3e-07, 1.9e-07) as
    [Gated  ] M_own (eta<=15.6, P_b=2.5e-02): TSV=(158.013,  43.623) as | Pauli=(158.013,  43.623) as | diff=(6.4e-06, 1.7e-05) as
    [Gated  ] M_in (z=5.5)=( 56.75,  41.94) | M_mid (z=6.5)=( 65.88,  35.27) | M_out (z=8.5)=( 78.08,   6.74) as

  === 3D Exact Yukawa  H (Z_Y=1.90831, a=1) (7.0s) | Norm=1.000000000000, yld=4.109e-05, edge/yld=7.31e-04, topL/yld=3.46e-07, SR_err=6.52e-13, p_pk=0.89 ===
    [Ungated] M_mid (z=6.5, P_b=1.9e-05): TSV=( 84.475,  54.480) as | Pauli=( 84.475,  54.480) as | diff=(6.2e-07, 1.4e-06) as
    [Gated  ] M_own (eta<=19.4, P_b=4.0e-03): TSV=(164.480, 213.156) as | Pauli=(164.480, 213.156) as | diff=(1.0e-05, 7.8e-07) as
    [Gated  ] M_in (z=5.5)=( 55.44,  63.17) | M_mid (z=6.5)=( 73.81,  51.48) | M_out (z=8.5)=( 95.87,   5.90) as

Section 7 assertions: ALL PASSED (14.10 s).

================================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY (Total wall time: 58.97 s)
================================================================================
```

## Sources

Only sources directly opened and read in full (or Crossref API metadata verified directly where noted) are listed below:

1. **Maier, Patchkovskii, Ivanov, and Smirnova (2026)** — *Unifying attoclock and Larmor measurements through position-resolved weak values*, *Communications Physics* **9**, 135 (2026), DOI: `10.1038/s42005-026-02615-6` (Crossref API metadata verified directly) and open arXiv preprint *In Search of Lost Tunneling Time*, `arXiv:2503.07859v2`, <https://arxiv.org/abs/2503.07859> (full LaTeX source read).
2. **Hofmann, Landsman, and Keller (2019)** — *Attoclock revisited on electron tunnelling time*, *Journal of Modern Optics* **66**, 1052–1070 (2019), `arXiv:1901.07015v2`, <https://arxiv.org/abs/1901.07015> (full LaTeX source read).
3. **Wang *et al.* (2021)** — *Decoding electron tunnelling delay time by embracing wave-particle duality*, `arXiv:2104.06144v1`, <https://arxiv.org/abs/2104.06144> (main text and Supplementary Information LaTeX sources read).
4. **Sainadh *et al.* (2019)** — *Attosecond angular streaking and tunnelling time in atomic hydrogen*, *Nature* **568**, 75–77 (2019), `arXiv:1707.05445v2`, <https://arxiv.org/abs/1707.05445> (full PDF read).
5. **Torlina *et al.* (2015)** — *Interpreting attoclock measurements of tunnelling times*, *Nature Physics* **11**, 503–508 (2015), `arXiv:1402.5620v2`, <https://arxiv.org/abs/1402.5620> (main text and Supplementary Material LaTeX sources read).
6. **Ramos, Spierings, Racicot, and Steinberg (2020)** — *Measuring the time a tunnelling atom spends in the barrier* (*Nature* **583**, 529–532, 2020), `arXiv:1907.13523v1`, <https://arxiv.org/abs/1907.13523> (LaTeX source read).
7. **Steinberg (1995)** — *How much time does a tunneling particle spend in the barrier region?*, *Phys. Rev. Lett.* **74**, 2405 (1995), `quant-ph/9501015`, <https://arxiv.org/abs/quant-ph/9501015> (LaTeX source read).
8. **Kaushal, Morales, Torlina, Ivanov, and Smirnova (2015)** — *Spin-orbit Larmor clock for ionization times in one-photon and strong-field regimes*, *J. Phys. B* **48**, 234002 (2015), `arXiv:1508.00112v3`, <https://arxiv.org/abs/1508.00112> (LaTeX source read).
9. **Klaiber, Bakucz Canário, and Hatsagortsyan (2022)** — *Sub-barrier recollisions and the three classes of tunneling time delays in strong-field ionization*, `arXiv:2208.10946v2`, <https://arxiv.org/abs/2208.10946> (LaTeX source read).
10. **Klaiber, Hatsagortsyan, and Keitel (2026)** — *Time delay in nonadiabatic tunneling ionization*, `arXiv:2610.08609v1`, <https://arxiv.org/abs/2610.08609> (LaTeX source read).
11. **Dubois, Rico, Lévêque, Caillat, and Taïeb (2025)** — *Attosecond tunneling time measurements through momentum squeezing in strong field ionization*, `arXiv:2506.17483v1`, <https://arxiv.org/abs/2506.17483> (LaTeX source read).

## Comparison with known results

### Earlier Physics Commons Submissions
A search of `OpenRSI-Foundation/physics-commons` via the GitHub Issues API for `"[PC-348]"` and `"PC-000348"` returned only our own prior submission issue `#11547` (labeled `needs-changes`, whose three reviewer points are addressed in full in this revision) and no other submissions on PC-348.

### Quantitative Comparison with Published Literature

| Work | Model / Scope | Key Published Result | What Is New Here |
|---|---|---|---|
| **Maier *et al.* (2026)** (*Commun. Phys.* **9**, 135; `arXiv:2503.07859v2`) | 1D static $\delta$-potential; single fixed energy; ad-hoc flux factor $\sigma$; $\tau_{\rm A}(u)$ plotted only at $\kappa=3$ ($F=0.405\text{ a.u.}$ for He). | Reconciled far-field $\tau_{\rm A}(\infty)=0$ with local $\tau_{\rm L}^y = 54.8 \to 26.4\text{ as}$ (He, $F=0.04\text{--}0.12\text{ a.u.}$) and $\tau_{\rm A}(x_0)=28.9\text{ as}$ at $\kappa=3$; conjectured near-exit spatial-phase interferometry accesses local delay. | (1) Exact closed-form Airy primitives Eqs. (1)–(4) showing $I_p$-independent $\tau_{\rm L}^y = C_y F^{-2/3}$ and $\tau_{\rm L}^z \sim \tau_{\rm K} - \sqrt{3}\tau_{\rm L}^y$; (2) Strictly like-for-like 3D parabolic coupled-channel theory + non-adiabatic 6-channel 3D Robin Gamow–Siegert variational checks comparing 3D Coulomb vs. 3D Yukawa ($+22.6\%\text{--}+29.7\%$ on 3D parabolic $\tau_{\rm L}^y$, while 3D Yukawa has larger $\tau_{\rm L}^z$, and demonstrating why 1D axial slices fail and why pulsed/fixed-probe signs are probe-dependent); (3) Proof that Eq. (39) breaks down at deep-tunneling $\kappa = 8.76\text{--}15.18$ ($\tau_{\rm A}(0) \to 3.5\text{ as}$, spikes $4.1\text{--}4.6\text{ fs}$); (4) Exact pulsed broad-bandwidth TSV framework Eq. (20) eliminating $\sigma$ and fixed turning points, verified against Pauli-TDSE in 1D, 2D rotating elliptical, and 3D linearly polarized pulses; (5) Exact factor-of-3 identity $\tau_{\rm phase}(x_0) = 3\tau_{\rm L}^{y,(1D)}$ ($\approx 2.86\text{--}3.10$ in 3D Coulomb) and proof of matched ~89% collapse ($89.00\%$ 1D, $89.28\%\text{--}89.72\%$ 3D) within $\ell_F \approx 0.11\text{ nm}$. |
| **Sainadh *et al.* (2019)** (*Nature* **568**, 75) & **Torlina *et al.* (2015)** (*Nat. Phys.* **11**, 503) | 3D H attoclock (770 nm, 6 fs, $\epsilon=0.84$; 800 nm circular) + 3D Yukawa ($Z_Y=1.90831, a=1$). | Measured $\theta_{\rm off} = 10.87^\circ \pm 1.42^\circ$ at $1.95\times 10^{14}\text{ W/cm}^2$; Yukawa $\le 0.25^\circ$ ($\tau_{\rm A} \le 1.8\text{ as}$); concluded Larmor time is ruled out. | Reproduces Sainadh's Coulomb ($11.00^\circ, 75.91\text{ as}$) and Yukawa ($\le 0.217^\circ, 1.41\text{ as}$) bounds and Torlina's flat ARM curve ($\approx 76.5\text{--}78.3\text{ as}$), proving the universal quasistatic limit $Z_{\rm eff}\pi/(2I_p)^{3/2} = 75.99\text{ as}$ and full continuum spatial growth $\tau_{\rm A}(r)$. Proves that Yukawa's vanishing attoclock offset does **not** rule out local Larmor time: like-for-like 3D static calculations ($\tau_{\rm L}^y = 42.46\text{ as}, \tau_{\rm L}^z = 351.78\text{ as}$ Yukawa vs. $53.21, 335.82\text{ as}$ Coulomb at $1.95\times 10^{14}$), unitary 2D rotating-field TDSE ($\theta_{\rm off}=+0.04^\circ$ Yukawa alongside $\tau_{\rm L}^y = 85.77\text{ as}, \tau_{\rm L}^z = 134.36\text{ as}$), and exact 3D pulsed linearly polarized TDSE ($\tau_{\rm L}^y = 84.48\text{ as}$ ungated / $164.48\text{ as}$ gated Yukawa vs. $64.90 / 158.01\text{ as}$ Coulomb) all show large local Larmor times in both potentials. |
| **Hofmann *et al.* (2019)** (*J. Mod. Opt.* **66**, 1052) | He attoclock (735 nm, 6 fs, $\epsilon=0.87$); CTMC Coulomb subtraction + static Larmor comparison. | Residual He delay $\sim 40\text{--}100\text{ as}$ across $F \approx 0.04\text{--}0.10\text{ a.u.}$, close numerically to static $\tau_{\rm LM}$. | Demonstrates quantitatively that He's ARM Coulomb continuum delay is nearly field-independent ($31.22\text{--}31.55\text{ as}$ across $F_{\max}=0.05\text{--}0.12\text{ a.u.}$, matching $\pi/(2I_p)^{3/2} = 31.28\text{ as}$) with $\mathrm{Re}\,\Delta t_{\rm sub}^C = 0$, whereas $\tau_{\rm L}^y \propto F^{-2/3}$ ($47.26 \to 26.36\text{ as}$) and $\mathrm{Im}\,t_s$ ($519.6 \to 256.3\text{ as}$) follow distinct scaling laws—showing numerical proximity near $F\sim 0.08\text{ a.u.}$ is an accidental crossing of unrelated observables ($Z_{\rm eff} I_p^{-3/2}$ vs. $F_{\rm exit}^{-2/3}$). |
| **Wang *et al.* (2021)** (`arXiv:2104.06144v1`) | Energy-resolved Xe ATI rings (800 nm, 40 fs, $\epsilon=0.79$, $45\text{ TW/cm}^2$, $\gamma=1.91$); TCCSFA exit-time difference. | Attributed 24–58 as energy-dependent offsets to sub-barrier Coulomb interaction, arguing short-range potentials hide tunneling delay. | Shows in 3D pulsed ARM that at $\theta=0^\circ$, $\mathrm{Re}\,\Delta t_{\rm sub}^C = 0.00\text{ as}$ across all Xe ATI energies ($1.5\text{--}9.0\text{ eV}$), while $|\Delta t_{\rm cont}^C(E)|$ varies from $111.44\text{ as}$ ($22.34^\circ$) to $89.14\text{ as}$ ($7.29^\circ$); furthermore, our like-for-like 3D static, 2D rotating TDSE, and 3D pulsed TDSE calculations prove Yukawa does **not** eliminate local barrier Larmor dwell time (it only eliminates the long-range continuum attoclock deflection). |
| **Ramos *et al.* (2020)** (*Nature* **583**, 529), **Kaushal *et al.* (2015)** (*J. Phys. B* **48**, 234002), **Dubois *et al.* (2025)** (`arXiv:2506.17483v1`), **Klaiber *et al.* (2022, 2026)** | BEC scattering Larmor clock; Kr$^+$ spin-orbit hole clock; transverse momentum squeezing $\tau(\theta) = \mathrm{Im}\,t_s$; 1D sub-barrier recollision negative shifts. | Measured $\tau_y, \tau_z$ in BEC scattering; mapped global $\tau_{\rm SI} = -\partial\phi^c/\partial I_p$; linked far-field $p_z$ width to $\mathrm{Im}\,t_s$; computed small negative 1D recollision delays. | Unifies all four within our pulsed TSV weak-value framework: distinguishes localized barrier clocks ($\tau_{\rm L}^y$ vs. $\tau_{\rm L}^z$, identifying the atomic bound-state Zeeman dwell shift $P_{\rm bound}(M)(t_{\rm ion}-t_0)$ absent in BEC scattering) from global energy-derivative clocks ($\tau_{\rm A} = \tau_{\rm SI}$), confirms in 2D rotating TDSE that momentum squeezing ($\tilde{\tau}_{\rm sq} = 442\text{--}498\text{ as}$) and two-color yield modulation probe the imaginary traversal sector ($\tau_{\rm L}^z \sim \mathrm{Im}\,t_s$) while two-color phase shifts are continuum-dominated. |
