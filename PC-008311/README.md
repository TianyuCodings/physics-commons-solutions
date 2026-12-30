# PC-8311: Does backreaction restore a useful strong-field QED expansion at high laser intensity?

# PC-008311 (`PC-8311`): Does backreaction restore a useful strong-field QED expansion at high laser intensity?

## Result

**No — treating the intense laser pulse as a dynamical coherent photon state and including backreaction consistently at every order does not restore a controlled low-order strong-field QED expansion in the high-intensity Ritus–Narozhny regime ($a_0 \gg \max\{1, \chi^{1/3}\}$, $g \equiv \alpha\chi^{2/3} \gtrsim 1$).** An all-order resummation of one-particle-irreducible (1PI) fluctuation-photon radiative corrections remains necessary throughout the entire subcritical single-particle (and low-density-bunch) high-intensity regime.

Concretely, for an electron or photon probe (or an $N_b$-particle bunch) colliding head-on with a finite-duration circularly polarized (CP) Gaussian coherent laser pulse of frequency $\omega$, peak field strength $E_0 = \varepsilon_E E_S$ ($a_0 = \varepsilon_E m/\omega$, $E_S = m^2/e$), transverse waist $w_0 = \kappa_\perp/\omega$ ($\kappa_\perp \gtrsim 1$ at the diffraction limit, $\kappa_\perp \to \infty$ in the plane-wave limit), and phase duration $\Delta\phi = \omega\tau$:

1. **Loop scaling of the self-consistent backreacted expansion:** Reorganizing full spinor QED around the dynamical Schwinger–Keldysh mean field $\bar A_\mu(x) \equiv \langle z; \psi_{\rm in}|\hat A_{\mathrm{H},\mu}(x)|z; \psi_{\rm in}\rangle = A^{\rm cl}_\mu(x) + \delta A_{\rm br,\mu}(x)$ resums only one-particle-reducible (1PR) photon tadpoles (vacuum-polarization/Schwinger currents and spectator-bunch currents scaling as $N_b - 1$). All 1PI fluctuation-photon loop diagrams retain their identical topological structure with local invariants $(a_0, \chi) \to (\bar a_0, \bar\chi)$. For any finite-duration pulse satisfying the LCFA and bubble-formation conditions $a_0 \gg \max\{1, \chi^{1/3}\}$ and $\Delta\phi \gtrsim \chi^{2/3}/a_0$, successive loop orders of the bubble-chain contribution to the inclusive electron survival probability $\mathbb{P}_{\rm surv}^{(e)}$ (and analogously photon survival $\mathbb{P}_{\rm surv}^{(\gamma)}$) scale with the backreacted local coupling
   $$\frac{\Delta \mathbb{P}^{(r+1)}_{\rm surv}}{\Delta \mathbb{P}^{(r)}_{\rm surv}} \sim \bar g \equiv \alpha \bar\chi^{2/3} = g\,\big(1 - \delta_{\rm br}\big)^{2/3} \qquad (r \ge 1),$$
   where $\delta_{\rm br} \equiv 1 - \bar\chi/\chi$. Because $g = \alpha\chi^{2/3}$ is purely **intensive** (independent of $\kappa_\perp$ and laser photon number $N_L \propto \kappa_\perp^2$) while $\delta_{\rm br} \propto N_b/\kappa_\perp^2 \propto N_b/N_L$ is **inversely extensive**, taking $\kappa_\perp \to \infty$ at fixed $(E_0, \omega, \Delta\phi, p, N_b)$ drives $\delta_{\rm br} \to 0$ uniformly while keeping $g \gtrsim 1$ arbitrarily large.
2. **Leading high-$\chi$ closed-form fractional laser depletion (1-loop, bubble-resummed, radiation-reaction, and shower bounds):** By exact global 4-momentum conservation between $t \to -\infty$ and $t \to +\infty$ (where $A^{\rm cl}(\pm\infty) = 0$), the **net asymptotic** number of laser photons absorbed from a finite CP pulse in the LCFA is half the monochromatic harmonic index $s_{\rm mono}$ ($N_A^{\rm net} = \frac{1}{2} s_{\rm mono}$), because outgoing charged particles return their temporary Volkov ponderomotive dressing energy to the laser on the trailing edge of the pulse (verified to 9 digits against the relativistic Landau–Lifshitz ODE). For a single probe ($N_b = 1$) in a CP Gaussian pulse, $\Delta\phi$ cancels identically from $\delta_{\rm depl}^{\rm net} \equiv N_A^{\rm net} / N_L$ (peak in-pulse / monochromatic depletion before ponderomotive return is $2\times$ larger):
   - **1-loop nonlinear Compton (electron probe, $\chi_e \gg 1$):**
     $$\delta_{\rm depl}^{\rm net, (e)} = 2\sqrt{2}\,\frac{\alpha^2}{\chi_e\,\kappa_\perp^2}\,\varepsilon_E^2 = 2\sqrt{2}\,\frac{\alpha^{7/2}}{g_e^{3/2}\,\kappa_\perp^2}\,\varepsilon_E^2 = \frac{1}{\sqrt{2}}\,\frac{\alpha^{1/2}\,g_e^{3/2}}{\gamma_e^2\,\kappa_\perp^2}, \qquad \langle N_A^{\rm net}\rangle_e = \frac{9\cdot 3^{5/6}}{56\,\Gamma(2/3)}\,\frac{a_0^3}{\chi_e^{2/3}} \approx 0.296482\,\frac{a_0^3}{\chi_e^{2/3}}$$
     (monochromatic $\langle s_{\rm mono}\rangle_e \approx 0.592965\,a_0^3/\chi_e^{2/3}$).
   - **1-loop nonlinear Breit–Wheeler (photon probe, $\chi_\gamma \gg 1$):**
     $$\delta_{\rm depl}^{\rm net, (\gamma)} = 4\sqrt{2}\,\frac{\alpha^2}{\chi_\gamma\,\kappa_\perp^2}\,\varepsilon_E^2 = 4\sqrt{2}\,\frac{\alpha^{7/2}}{g_\gamma^{3/2}\,\kappa_\perp^2}\,\varepsilon_E^2, \qquad \langle N_A^{\rm net}\rangle_\gamma = \frac{6^{4/3}\sqrt{\pi}\,\Gamma(13/6)}{5\,\Gamma^2(2/3)}\,\frac{a_0^3}{\chi_\gamma^{2/3}} \approx 2.281342\,\frac{a_0^3}{\chi_\gamma^{2/3}}$$
     (monochromatic $\langle s_{\rm mono}\rangle_\gamma \approx 4.562683\,a_0^3/\chi_\gamma^{2/3}$; $2\times$ the electron depletion rate).
   - **Bubble-chain resummed radiative corrections at $g_e \gtrsim 1$ (from Mironov–Meuren–Fedotov):** The photon-emission channel $\delta\mathcal{M}^{(\rm II)}$ *reduces* NLC absorption by $10.08\%$ at $g_e \gg 1$. The pair-cut resummed trident channel $\delta\mathcal{M}^{(\rm III)}$ *enhances* depletion by $(K_{\rm trid}^{\rm mono}/\sqrt{\alpha})\,g_e^{3/2} \approx 9.0480\,g_e^{3/2}$ over 1-loop NLC, yet yields a $\chi_e$-independent net fractional depletion
     $$\delta_{\rm depl}^{\rm net, (trid,resum)} = C_{\rm trid}^{\rm net}\,\frac{\alpha^3}{\kappa_\perp^2}\,\varepsilon_E^2, \qquad C_{\rm trid}^{\rm net} = 4\sqrt{2}\,K_{\rm trid}^{\rm net} \approx 2.186152 \quad (K_{\rm trid}^{\rm net} = 0.386461),$$
     which remains $\le 8.50\times 10^{-7}\,\varepsilon_E^2/\kappa_\perp^2 \ll 1$ (in-pulse $\le 1.70\times 10^{-6}\,\varepsilon_E^2/\kappa_\perp^2$) for every subcritical laser ($\varepsilon_E \le 1$, $\kappa_\perp \ge 1$). For linear polarization (LP), because $\mathbf{A}_\perp(\phi) \propto \sin\phi$ is in phase quadrature with $\mathbf{E}_\perp(\phi) \propto \cos\phi$, net depletion is further reduced by the exact cycle-average ratios $\frac{4}{3\pi} \approx 0.4244$ (high-$\chi$ NLC/NBW) and $\frac{1}{4}$ (classical NLC and resummed trident).
   - **Radiation-reaction & traveling-wave shower bounds ($N_b = 1$) and clean no-cascade RN window:** Across all $\chi > 0$ in the LCFA, the single-electron net absorption function obeys $\sup_{\chi > 0} h_e^{\rm net}(\chi) = h_e^{\rm net}(0^+) = \frac{1}{3}$ (the classical Larmor limit), yielding $\delta_{\rm depl}^{\rm net, (1e,\rm RR)} \le \frac{4\sqrt{2}}{3}\alpha^2\varepsilon_E^2/\kappa_\perp^2 \approx 1.004\times 10^{-4}\,\varepsilon_E^2/\kappa_\perp^2$ for arbitrary radiation reaction without pair multiplication, and $\delta_{\rm depl}^{\rm net, (shower)} \le \frac{4\sqrt{2}}{3}\alpha^{1/2} g_0^{3/2}\varepsilon_E^2/\kappa_\perp^2 \approx 0.1611\,g_0^{3/2}\varepsilon_E^2/\kappa_\perp^2$ for a traveling-wave shower cascade of $M \le \chi_0$ charged daughters (e.g., $\le 7.96\times 10^{-5}$ at Benchmark B3 and $\to 0$ as $\kappa_\perp \to \infty$). Moreover, for every $g_e \gtrsim 1$ there exists a parametrically wide finite-pulse no-cascade window $\frac{1}{\alpha a_0} \ll \Delta\phi \ll \min\!\big(\frac{g_e^{1/2}}{\alpha^{3/2} a_0}, \frac{1}{\alpha^2 a_0}\big)$ where the full bubble chain forms while both $\mathbb{P}_{\rm NLC} < 1$ and $\mathbb{P}_{\rm trid} < 1$ (realized by Benchmark B5).
3. **Coherent-state orthogonality vs. macroscopic depletion dichotomy:** Two parametrically distinct thresholds govern coherent-state backreaction:
   - *Quantum coherent-sector orthogonality* ($\Delta N_A^{\rm net} \gtrsim 2\sqrt{N_L}$): $\mathcal{D}_{\rm orth} \equiv \|z_f - z_i\|^2 = \frac{(\Delta N_A^{\rm net})^2}{4 N_L} \gtrsim 1$. Because $\mathcal{D}_{\rm orth}^{(e)} \propto (m/\omega)^4 \sim 10^{22}$ for optical pulses, a single electron at $g \gtrsim 1$, $\varepsilon_E = 0.1$ drives $\mathcal{D}_{\rm orth}^{\rm NLC} = 3.30\times 10^2$ and $\mathcal{D}_{\rm orth}^{\rm trid} = 1.03\times 10^5 \gg 1$ even while $\delta_{\rm depl}^{\rm net, (trid)} = 2.15\times 10^{-10} \ll 1$. Exclusive fixed-$\ket{z}$ projections collapse as $e^{-\mathcal{D}_{\rm orth}}$, whereas inclusive matter and off-beam observables trace over all displaced Fock states ($\sum_k \mathbb{P}_k = 1$), canceling $e^{-\mathcal{D}_{\rm orth}}$ identically and retaining the full Ritus–Narozhny breakdown.
   - *Macroscopic field depletion* ($\Delta N_A^{\rm net} \gtrsim N_L$): requires a dense bunch $N_b \gtrsim N_b^{\rm crit} = \frac{\kappa_\perp^2}{2.1862\,\alpha^3\,\varepsilon_E^2} \approx 1.18\times 10^6\,\kappa_\perp^2/\varepsilon_E^2$ (e.g., $N_b^{\rm crit} \approx 4.65\times 10^9$ at $\varepsilon_E = 0.1, \kappa_\perp = 2\pi$; half as large for peak in-pulse depletion) or a supercritical field $\varepsilon_E \gtrsim 1$ with vacuum/avalanche depletion. Even in that regime, computing the $\mathcal{O}(1)$ depletion across the $g \gtrsim 1$ interaction zone still requires all-order resummation rather than low-order perturbation theory.

## Claim

negative result

## Which open part

This resolves the open question of PC-8311 (`PC-008311`) posed in [arXiv:1901.00317](https://arxiv.org/abs/1901.00317) (Sec. V), restated as open in [arXiv:2010.02085](https://arxiv.org/abs/2010.02085) (Sec. III), [arXiv:2411.06203](https://arxiv.org/abs/2411.06203) (Sec. I & VI), and [arXiv:2504.02608](https://arxiv.org/abs/2504.02608) (Sec. 3.2 B & 3.2 D):

- Prior literature settled (i) leading coherent-state backreaction in scalar QED vacuum pair creation ([arXiv:2411.06203](https://arxiv.org/abs/2411.06203)), (ii) post-selected total depletion in focused fields ([arXiv:2501.06109](https://arxiv.org/abs/2501.06109), [arXiv:2605.14751](https://arxiv.org/abs/2605.14751)), (iii) saddle-point coherent-field transitions evaluated only in the weak-field Heisenberg–Euler limit ([arXiv:2512.21122](https://arxiv.org/abs/2512.21122)), (iv) an exactly solvable Jaynes–Cummings toy model lacking loop momentum integrals and $\chi$ ([arXiv:2002.03759](https://arxiv.org/abs/2002.03759)), and (v) empirical 1-loop monochromatic NLC bunch depletion restricted to $\alpha\chi^{2/3} \lesssim 0.1$ ([arXiv:1605.00633](https://arxiv.org/abs/1605.00633)).
- The remaining open question was whether dynamical coherent-state backreaction in actual $(3+1)$-dimensional spinor QED restores a controlled low-order expansion at $\alpha\chi^{2/3} \gtrsim 1$ for definite observables of an electron or photon colliding with a finite-duration intense laser pulse, or how successive orders scale and where backreaction actually competes with $\alpha\chi^{2/3}$.
- Here we answer this question in full spinor QED (assuming the established bubble-chain Ritus–Narozhny scaling of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909) for the 1PI sector; note that a complete all-diagram proof of the Ritus–Narozhny conjecture including non-bubble vertex/rainbow diagrams in CCFs remains an open problem of fixed-background QED itself, independent of backreaction).

## Derivation

We work in natural units $\hbar = c = \varepsilon_0 = 1$, $e > 0$, $\alpha = e^2/(4\pi) \approx 1/137.036$, metric signature $(+,-,-,-)$, and renormalized spinor QED Lagrangian $\mathcal{L}_{\rm QED} = \bar\psi(i\slashed\partial - e\slashed A - m)\psi - \frac{1}{4}F_{\mu\nu}F^{\mu\nu} + \mathcal{L}_{\rm gf} + \mathcal{L}_{\rm ct}$ (with covariant Gupta–Bleuler quantization as in [arXiv:2512.21122](https://arxiv.org/abs/2512.21122)).

### 1. Coherent-State Displacement, Counterterms, and Exact 1PI/1PR Decomposition of Backreacted Perturbation Theory

Let the initial state at $t \to -\infty$ consist of a finite-energy coherent photon state $\ket{z} = \mathcal{D}[z]\ket{0}$ representing a localized, finite-duration intense 3D laser pulse, together with an incoming probe state $\ket{\psi_{\rm in}}$ (a normalized electron wavepacket $\ket{\psi_e}$, an $N_b$-electron bunch, or an off-beam photon wavepacket $\ket{\psi_\gamma}$ whose momentum support is disjoint from $\mathrm{supp}(z)$):
$$\ket{\mathrm{in}} = \mathcal{D}[z]\ket{\psi_{\rm in}}, \qquad \mathcal{D}[z] = \exp\!\left[\sum_{\sigma=1,2}\int_k \big(z_\sigma(k) a_\sigma^\dagger(k) - \bar z_\sigma(k) a_\sigma(k)\big)\right], \qquad \int_k \equiv \int\!\frac{d^3\mathbf{k}}{(2\pi)^3 2k_0}.$$
Because the pulse is localized in space and time, the total initial laser photon number $N_L \equiv \sum_\sigma \int_k |z_\sigma(k)|^2 < \infty$, so $\mathcal{D}[z]$ is a well-defined bounded unitary operator on the QED Fock space. Its expectation value $A^{\rm cl}_\mu(x) = \bra{z}A^{\rm in}_\mu(x)\ket{z}$ is an exact finite-energy vacuum Maxwell solution ($\partial_\mu F_{\rm cl}^{\mu\nu} = 0$, $\partial\cdot A^{\rm cl} = 0$).

Under the full renormalized QED $S$-matrix $S[A]$ (making no fixed-background approximation), the time-evolved state obeys the exact operator identity
$$\ket{\mathrm{out}} = S[A]\,\mathcal{D}[z]\ket{\psi_{\rm in}} = \mathcal{D}[z]\,S[A + A^{\rm cl}]\ket{\psi_{\rm in}}.$$
In particular, the photon wave-function renormalization counterterm $-\frac{1}{4}\delta_3\int d^4x\,(F + F^{\rm cl})_{\mu\nu}(F + F^{\rm cl})^{\mu\nu}$ produces zero shift from $A^{\rm cl}$ because for every on-shell transverse mode ($k^2 = 0$, $k\cdot\varepsilon = 0$), $(k_\mu\varepsilon_\nu - k_\nu\varepsilon_\mu)(k^\mu\bar\varepsilon^\nu - k^\nu\bar\varepsilon^\mu) = 2k^2|\varepsilon|^2 - 2|k\cdot\varepsilon|^2 = 0$, and integrating by parts gives $\int d^4x\,F_{\mu\nu}F_{\rm cl}^{\mu\nu} = -2\int d^4x\,A_\nu\partial_\mu F_{\rm cl}^{\mu\nu} = 0$ identically for any finite-energy vacuum wavepacket (verified in Test 1 of `verify.py`).

As established in [arXiv:1709.10085](https://arxiv.org/abs/1709.10085) and [arXiv:2411.06203](https://arxiv.org/abs/2411.06203) (Sec. II.C), any asymptotic observable $\hat O$ acting only on matter degrees of freedom or on off-beam photon modes $\Omega_{\rm det}$ disjoint from $\mathrm{supp}(z)$ commutes with $\mathcal{D}[z]$, yielding the identity
$$\bra{\mathrm{out}}\hat O\ket{\mathrm{out}} = \bra{\psi_{\rm in}} S^\dagger[A + A^{\rm cl}]\,\hat O\, S[A + A^{\rm cl}]\ket{\psi_{\rm in}}.$$
This applies directly to definite observables such as: (i) the inclusive electron survival probability $\mathbb{P}_{\rm surv}^{(e)} = \bra{\mathrm{out}}\hat P_{\psi_e,\rm matter}\otimes \ket{0}\bra{0}_{\Omega_{\rm det}}\otimes \mathbb{I}_{\mathrm{supp}(z)}\ket{\mathrm{out}}$ (no hard off-beam photon emitted and no pairs created, tracing inclusively over arbitrary depletion, squeezing, or deformation of the laser modes $\mathrm{supp}(z)$), and (ii) the inclusive probe-photon survival probability $\mathbb{P}_{\rm surv}^{(\gamma)}$ (probe photon surviving in $\Omega_{\rm det}$ with no pair created, tracing over all final laser states). Thus, expanding around the *un-shifted* initial coherent state $\ket{z}$ at fixed $e A^{\rm cl}$ reproduces the fixed-background Furry expansion diagram-by-diagram to all orders in $\alpha$.

**Reorganized self-consistent backreacted expansion (Schwinger–Keldysh 1PI effective action):**
The nontrivial question is whether *reorganizing* perturbation theory around the dynamically backreacted field—incorporating backreaction on the laser into the background at every order—suppresses the high-intensity loop growth. In the closed-time-path (in-in) generating functional $Z[J_+, J_-]$ with initial density matrix $\hat\rho_{\rm in} = \ket{z; \psi_{\rm in}}\bra{z; \psi_{\rm in}}$, we split the dynamical gauge field on both Keldysh branches as
$$\hat A_{\pm,\mu}(x) = \bar A_\mu(x) + \delta\hat A_{\pm,\mu}(x), \qquad \bar A_\mu(x) \equiv \bra{z;\psi_{\rm in}}\hat A_{\mathrm{H},\mu}(x)\ket{z;\psi_{\rm in}} = A^{\rm cl}_\mu(x) + \delta A_{\rm br,\mu}(x),$$
choosing $\bar A_\mu(x)$ to enforce the exact vanishing of the one-point fluctuation tadpole $\langle \delta\hat A_\pm(x)\rangle = 0$. Equivalently, $\bar A_\mu(x)$ solves the exact in-in quantum Maxwell equation with retarded boundary condition $\bar A \to A^{\rm cl}$ as $t \to -\infty$:
$$\partial_\mu \bar F^{\mu\nu}(x) = \langle \hat J^\nu(x)\rangle_{\rm in-in}[\bar A] = \langle \hat J^\nu_{\rm vac}(x)\rangle[\bar A] + \langle \hat J^\nu_{\rm probe}(x)\rangle[\bar A], \qquad \delta A_{\rm br}^\mu(x) = \int d^4y\,G_{\rm ret}(x-y)\,\langle \hat J^\mu(y)\rangle_{\rm in-in}[\bar A].$$
In the asymptotic future ($t \to +\infty$), the radiation component defines the in-in coherent-state shift generalizing Eq. (595) of [arXiv:2411.06203](https://arxiv.org/abs/2411.06203):
$$\delta z_\sigma(k) \equiv \bra{\mathrm{out}}a_\sigma(k)\ket{\mathrm{out}} - z_\sigma(k) = -i\int d^4x\,\bar\varepsilon_\mu^\sigma(k) e^{ik\cdot x}\langle \hat J^\mu(x)\rangle_{\rm in-in}[\bar A].$$

Diagrammatically, shifting $A^{\rm cl} \to \bar A$ induces the exact 1PI/1PR separation:
1. **Resummed 1PR tadpoles:** Every diagram containing a single fluctuation-photon bridge connecting a probe line to a closed vacuum current loop $\langle \hat J_{\rm vac}\rangle$ or to another probe particle's mean current (spectator Hartree backreaction in an $N_b$-particle bunch, proportional to $N_b - 1$) is absorbed into $\bar A$, hence into the dressed fermion propagator $S[\bar A] = (i\slashed\partial - e\bar{\slashed A} - m)^{-1}$. For a single probe particle ($N_b = 1$), there are *zero* Hartree probe-to-probe tadpoles: any photon starting and ending on the single incoming fermion line is a connected fluctuation loop (1PI) or a real-emission cut across the Keldysh branches, not a disconnected tadpole.
2. **Unmodified 1PI radiative corrections:** Every 1PI diagram built from connected fluctuation-photon propagators $D_{\mu\nu}(x,y) = \langle T_C\,\delta\hat A_\mu(x)\delta\hat A_\nu(y)\rangle$ — specifically the 1-loop electron mass operator $\mathcal{M}^{(0)}[\bar A]$, the 1-loop polarization operator $\Pi_{\mu\nu}(l; \bar A)$, the entire Ritus–Narozhny $(r+1)$-loop polarization bubble chain $\mathcal{M}^{(r)}[\bar A]$ ($r \ge 1$) of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909), and all vertex/rainbow diagrams — remains present with identical loop topology, evaluated in the backreacted background $\bar A$ instead of $A^{\rm cl}$.

Consequently, in any finite-duration pulse satisfying the LCFA criterion $\bar a_0 \gg \max\{1, \bar\chi^{1/3}\}$ and the bubble-chain formation-phase criterion derived below, the $(r+1)$-loop bubble-chain contribution to the on-shell invariant mass amplitude $\mathcal{M}[\bar A]$ (and by the optical theorem to $\ln \mathbb{P}_{\rm surv}^{(e)} = -\int \frac{d\phi}{b_e}\big(-\frac{\mathrm{Im}\,\mathcal{M}[\bar A]}{m^2}\big)$) scales identically to Table II of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909) with $\chi \to \bar\chi$:
$$\mathcal{M}^{(0)}[\bar A] \simeq e^{-i\pi/3}\frac{28\cdot 3^{1/6}}{27}\Gamma\!\left(\tfrac{2}{3}\right) m^2 \bar g, \qquad \mathcal{M}^{(1)}[\bar A] \sim m^2 \bar\chi^{-1/3} \bar g^2 \ln\bar\chi, \qquad \mathcal{M}^{(r)}[\bar A] \sim m^2 \bar\chi^{-1/3} \bar g^{r+1} \quad (r \ge 2),$$
so successive loop orders obey
$$\frac{\Delta \mathbb{P}^{(r+1)}_{\rm surv}}{\Delta \mathbb{P}^{(r)}_{\rm surv}} \sim \bar g \equiv \alpha\bar\chi^{2/3} = g\,\big(1 - \delta_{\rm br}\big)^{2/3} \qquad (r \ge 1),$$
where $\delta_{\rm br} \equiv 1 - \bar\chi/\chi$ is the local fractional depletion of the field strength. Analogously, for an incoming probe photon of invariant $\chi_\gamma$, $\ln\mathbb{P}_{\rm surv}^{(\gamma)} = -\int \frac{d\phi}{b_\gamma}\big(-\frac{\mathrm{Im}\,\Pi_i^{\rm 1PI}(0,\bar\chi_\gamma)}{m^2}\big)$, with 1-loop rate $\propto \bar g_\gamma$ and higher-loop ratios governed by $\bar g_\gamma = \alpha\bar\chi_\gamma^{2/3}$.

### 2. Finite-Pulse Formation Scales & Intensive-vs.-Extensive Scaling

For a concrete 3D finite-duration circularly polarized (CP) paraxial Gaussian laser pulse of central frequency $\omega$, peak electric field $E_0 = \varepsilon_E E_S$ ($a_0 = eE_0/(m\omega) = \varepsilon_E m/\omega$), transverse waist $w_0 = \kappa_\perp/\omega$ (opening half-angle $\theta_0 = \kappa_\perp^{-1}$), and Gaussian temporal envelope $|\mathbf{E}(r_\perp,\phi)|^2 = E_0^2 e^{-2r_\perp^2/w_0^2} e^{-\phi^2/\Delta\phi^2}$:
$$E_L = \int d^3x\,\frac{|\mathbf{E}|^2 + |\mathbf{B}|^2}{2} = \frac{\pi^{3/2}}{2\sigma_{\rm pol}}\frac{E_0^2 w_0^2\Delta\phi}{\omega} = \frac{\sqrt{\pi}}{8\sigma_{\rm pol}\alpha}\,\frac{m^2}{\omega}\,a_0^2\kappa_\perp^2\Delta\phi, \qquad N_L = \frac{E_L}{\omega} = \frac{\sqrt{\pi}}{8\sigma_{\rm pol}\alpha}\,a_0^2\left(\frac{m}{\omega}\right)^2\kappa_\perp^2\Delta\phi,$$
where $\sigma_{\rm pol} = 1$ for CP and $\sigma_{\rm pol} = 2$ for linear polarization (LP).

From Table II of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909), converting proper time $s$ to lightfront phase via $\Delta\phi_f = 2(k\cdot p)s = 2 m^2 b_e s$ (with $b_e = k\cdot p/m^2 \simeq 2\gamma_e\omega/m = \chi_e/a_0$ for a head-on collision), the formation phases inside a finite pulse are:
- 1-loop NLC ($r=0$): $s \sim m^{-2}\chi_e^{-2/3} \implies \Delta\phi_f^{(0)} \sim \frac{\chi_e^{1/3}}{a_0}$;
- Perturbative $r \ge 2$ bubble chains: $s \sim m^{-2}\chi_e^{-1/3} \implies \Delta\phi_f^{(r\ge 2)} \sim \frac{\chi_e^{2/3}}{a_0}$ (and for the virtual photon, $2(k\cdot l)\tau = 2 u (k\cdot p)(s/u) = \Delta\phi_f^{(r\ge 2)}$ identically);
- Resummed NLC ($\delta\mathcal{M}^{(\rm II)}$) and trident ($\delta\mathcal{M}^{(\rm III)}$): $\Delta\phi_f^{(\rm II)} \sim \frac{\chi_e^{1/3}}{\alpha^{1/2}a_0} = \frac{\chi_e^{2/3}}{g_e^{1/2}a_0}$ and $\Delta\phi_f^{(\rm III)} \sim \frac{1}{\alpha a_0} = \frac{\chi_e^{2/3}}{g_e a_0}$.

Comparing $\Delta\phi_f^{(\rm III)}$ with the total CP Gaussian emission probabilities $\mathbb{P}_{\rm NLC} = C_{\rm NLC}\sqrt{3\pi}\,\frac{g_e a_0}{\chi_e}\Delta\phi$ and $\mathbb{P}_{\rm trid} = (-\mathrm{Im}\,C^{(\rm III)})\sqrt{2\pi}\,\alpha^2 a_0\Delta\phi$ reveals a **parametrically wide no-cascade, no-radiation-reaction finite-pulse window** for every $g_e \gtrsim 1$:
$$\frac{1}{\alpha a_0} \ll \Delta\phi \ll \min\!\left(\frac{g_e^{1/2}}{\alpha^{3/2} a_0},\;\frac{1}{\alpha^2 a_0}\right) \qquad \left(\text{width ratio } \min\!\big(\alpha^{-1/2}g_e^{1/2},\, \alpha^{-1}\big) \in [11.7\,g_e^{1/2},\, 137] \gg 1\right),$$
in which the full Ritus–Narozhny bubble hierarchy forms cleanly inside the pulse while both $\mathbb{P}_{\rm NLC} < 1$ and $\mathbb{P}_{\rm trid} < 1$ (realized by Benchmark B5 below: $g = 4.00$, $\mathbb{P}_{\rm NLC} = 0.921$, $\mathbb{P}_{\rm trid} = 0.103$, $\Delta\phi/\Delta\phi_f^{(\rm III)} = 4.81$).

**Exact laser-mode energy balance and Lawson–Woodward cancellation:**
From the coherent-state photon energy change $\Delta E_{\rm coh} = \int_k k_0(\bar z_\sigma\delta z_\sigma + z_\sigma\delta\bar z_\sigma)$ and $\partial_t A^{\rm cl}_\mu = \int_k (-ik_0 z_\sigma\varepsilon^\sigma_\mu e^{-ik\cdot x} + ik_0\bar z_\sigma\bar\varepsilon^\sigma_\mu e^{ik\cdot x})$, inserting $\delta z_\sigma(k) = -i\int d^4x\,\bar\varepsilon_\mu^\sigma(k)e^{ik\cdot x}\langle\hat J^\mu(x)\rangle_{\rm in-in}$ yields the exact identity (in radiation gauge $A^{\rm cl}_0 = 0$, $\mathbf{E}^{\rm cl} = -\partial_t\mathbf{A}^{\rm cl}$):
$$\Delta E_{\rm coh} = -\int d^4x\,\langle \mathbf{J}(x)\rangle_{\rm in-in}\cdot \mathbf{E}^{\rm cl}(x).$$
In the Furry power counting at fixed $a_0$, $z_\sigma = \mathcal{O}(e^{-1})$ and $E_L = \mathcal{O}(e^{-2}) = \mathcal{O}(\alpha^{-1})$:
- At $\mathcal{O}(e^0)$ in $\Delta E_{\rm coh}$ (from $\delta z^{(1)} = \mathcal{O}(e^1)$): $\langle\mathbf{J}^{(0)}\rangle$ is the tree-level Volkov current; for any finite-duration plane wave with no DC mode ($\int d\phi\,\mathbf{E}^{\rm cl} = 0$), $\Delta E_{\rm coh}^{(0)} = 0$ identically by the Lawson–Woodward theorem (verified to $4.3\times 10^{-16}$ in Test 1). Forward Thomson scattering into the laser mode at $\mathcal{O}(e^1)$ is purely dispersive (imaginary phase shift $\Delta\varphi_{\rm disp} \sim \frac{\alpha\Delta\phi}{\gamma_e (mw_0)^2}$, conserving $|z_\sigma|^2$).
- Real dissipative depletion ($\Delta E_{\rm coh} < 0$) first enters at $\mathcal{O}(e^2) = \mathcal{O}(\alpha)$ in $\Delta E_{\rm coh}$ — i.e., $\mathcal{O}(\alpha^2)$ relative to $E_L$ — via the $\mathcal{O}(e^3)$ radiation-reaction current $\langle\mathbf{J}^{(2)}\rangle_{\rm in-in}$, balancing the net 4-momentum absorbed from the laser by photon emission and pair production.

**Vacuum tadpole suppression in subcritical pulses:**
For a focused paraxial pulse with $\kappa_\perp \gg 1$, the Lorentz invariants scale as $\mathcal{F} \sim E_0^2/\kappa_\perp^2$. Hence the Heisenberg–Euler dispersive vacuum backreaction scales as $\delta_{\rm vac}^{\rm (HE)} \sim \frac{\alpha}{45\pi}\frac{\varepsilon_E^2}{\kappa_\perp^2} \lesssim 5\times 10^{-5}\varepsilon_E^2/\kappa_\perp^2$, while nonperturbative Schwinger vacuum decay is exponentially suppressed as $\exp(-\pi\kappa_\perp/\varepsilon_E)$ (and vanishes identically to all loop orders in the plane-wave limit $\kappa_\perp \to \infty$ where $\mathcal{F} = \mathcal{G} = 0$).

### 3. Leading High-$\chi$ Closed-Form Laser Depletion: Finite-Pulse Ponderomotive Return, Electron & Photon Probes, Bubble Resummation, and Cascade Bounds

#### (a) Exact Global 4-Momentum Conservation in a Finite Pulse vs. Monochromatic Harmonic Number
In a finite-duration plane-wave pulse ($A^{\rm cl}(\pm\infty) = 0$), global 4-momentum conservation between free asymptotic states at $t \to -\infty$ and $t \to +\infty$ dictates $p_0^\mu + N_A^{\rm net} k^\mu = p_f^\mu + k'^\mu$ for NLC ($\mathbf{p}_{0,\perp} = \mathbf{0}$, $\mathbf{p}_{f,\perp} = -\mathbf{k}'_\perp$, $k\cdot k' = \frac{u}{1+u}k\cdot p_0$, $k\cdot p_f = \frac{1}{1+u}k\cdot p_0$). Contracting with $\frac{\bar k_\mu}{2\omega^2}$ (where $\bar k\cdot k = 2\omega^2$ and $\frac{\bar k\cdot q}{2\omega^2} = \frac{m_q^2 + \mathbf{q}_\perp^2}{2(k\cdot q)}$) gives the exact kinematic identity
$$N_A^{\rm net, (e)} = \frac{\bar k\cdot(p_f + k' - p_0)}{2\omega^2} = \frac{m^2 u + \mathbf{k}'_\perp{}^2 \frac{(1+u)^2}{u}}{2(k\cdot p_0)}.$$
Inside the Volkov phase derivative $\Phi'(\phi) = \frac{k'\cdot\pi_0(\phi)}{k\cdot p_f}$, completing the square yields the exact algebraic identity $\Phi'(\phi) = \frac{m^2 u}{2(k\cdot p_0)}(1 + \mathbf{c}_\perp^2)$ with $\mathbf{k}'_\perp = \frac{u}{1+u}(-e\mathbf{A}_\perp(\phi) + m\mathbf{c}_\perp)$. Because the LCFA Airy distribution is symmetric in $\mathbf{c}_\perp$ with $\langle \mathbf{c}_\perp^2\rangle \sim \mathcal{O}(\max\{1,\chi^{2/3}\}) \ll a_0^2$ whenever $a_0 \gg \max\{1, \chi^{1/3}\}$, we obtain for all $\chi_e > 0$ in the LCFA:
$$N_A^{\rm net, (e)}(u; \phi) = \frac{e^2\mathbf{A}_\perp(\phi)^2 + m^2(1 + \langle\mathbf{c}_\perp^2\rangle)}{2(k\cdot p_0)}\,u = \frac{a_{\rm pot}(\phi)^2}{2 b_e}\,u\left[1 + \mathcal{O}\!\left(\frac{1+\chi_e^{2/3}}{a_0^2}\right)\right],$$
where $a_{\rm pot}(\phi) \equiv e|\mathbf{A}_\perp(\phi)|/m$. For a CP pulse ($a_{\rm pot}(\phi) = a_0(\phi) = a_{\rm field}(\phi)$, $\chi_e(\phi) = a_0(\phi) b_e$),
$$N_A^{\rm net, (e)}(u; \phi) = \frac{a_0(\phi)^3}{2\chi_e(\phi)}\,u = \frac{1}{2}\,s_{\rm mono}^{(e)}(u; \phi),$$
which is **exactly half** the monochromatic harmonic index $s_{\rm mono}^{(e)}(u) = \frac{a_0(1+a_0^2)}{\chi_e}u$ of Seipt et al. ([arXiv:1605.00633](https://arxiv.org/abs/1605.00633), Eq. (133)). The exact identity $q_0 + s_{\rm mono}k = q_f + k'$ with $q^\mu = p^\mu + \frac{m^2 a_0^2}{2(k\cdot p)}k^\mu$ shows why:
$$s_{\rm mono}^{(e)} = N_A^{\rm net, (e)} + \underbrace{\left(\frac{m^2 a_0^2}{2(k\cdot p_f)} - \frac{m^2 a_0^2}{2(k\cdot p_0)}\right)}_{\Delta N_{\rm dress} \,=\, \frac{a_0^3}{2\chi_e} u}.$$
In an infinite monochromatic wave, $\Delta N_{\rm dress}$ stays locked inside the final electron's Volkov dressing; in a finite pulse ($a_0(\pm\infty)=0$), the outgoing electron returns $\Delta N_{\rm dress}$ to the laser field via ponderomotive deceleration on the trailing edge! We verify this exact factor of $1/2$ independently to 9 digits in Test 1 by integrating the relativistic Landau–Lifshitz ODE across finite CP and LP Gaussian pulses, confirming $N_A(E) = N_A(P_z) = W_{\rm work} = \frac{1}{3}\alpha\int d\phi\,a_0(\phi)^4$ (CP) and $\frac{1}{8}$ of that (LP, from $\langle\sin^2\phi\cos^2\phi\rangle = 1/8$).

#### (b) Single Electron Probe — 1-Loop Nonlinear Compton Scattering ($\chi_e \gg 1$)
In the LCFA ($a_0 \gg \max\{1, \chi_e^{1/3}\}$), the differential NLC probability per unit phase $\phi$ and recoil variable $u = \frac{k\cdot k'}{k\cdot p'} \in (0,\infty)$ is (Eq. (189) of [arXiv:1901.00317](https://arxiv.org/abs/1901.00317)):
$$\frac{d^2\mathbb{P}_{\rm NLC}}{d\phi\,du} = -\frac{\alpha}{b_e(1+u)^2}\left[\mathrm{Ai}_1(z) + \frac{2}{z}\left(1 + \frac{u^2}{2(1+u)}\right)\mathrm{Ai}'(z)\right], \qquad z = \left(\frac{u}{\chi_e}\right)^{2/3}.$$
Its leading high-$\chi_e$ rate matches the optical theorem $-\mathrm{Im}\,\mathcal{M}^{(0)}/(m^2 b_e)$ from Eq. (277) of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909):
$$\frac{d\mathbb{P}_{\rm NLC}}{d\phi} = C_{\rm NLC}\,\frac{\alpha\chi_e^{2/3}}{b_e}\left[1 + \mathcal{O}(\chi_e^{-2/3})\right], \qquad C_{\rm NLC} = \frac{14\,\Gamma(2/3)}{9\cdot 3^{1/3}} \approx 1.46050013.$$
Weighting by $N_A^{\rm net, (e)}(u;\phi) = \frac{a_0(\phi)^3}{2\chi_e(\phi)}u$ and changing variables to $z = (u/\chi_e)^{2/3}$ ($u = \chi_e z^{3/2}$, $du = \frac{3}{2}\chi_e z^{1/2}dz$): the integral is dominated by $u \sim \chi_e \gg 1$, where $\frac{u}{(1+u)^2}\frac{u^2}{2(1+u)} \to \frac{1}{2}$ while the $\mathrm{Ai}_1(z)$ term is $\mathcal{O}(\chi_e^{-1})$. Using the exact Mellin–Bessel identity $-\mathrm{Ai}'(z) = \frac{z}{\pi\sqrt{3}}K_{2/3}\!\left(\frac{2}{3}z^{3/2}\right)$ and $\int_0^\infty dx\,K_\nu(x) = \frac{\pi}{2\cos(\pi\nu/2)}$,
$$\int_0^\infty dz\,z^{-1/2}\big(-\mathrm{Ai}'(z)\big) = \frac{1}{\pi\sqrt{3}}\int_0^\infty dx\,K_{2/3}(x) = \frac{1}{\sqrt{3}},$$
we obtain for a CP pulse:
$$\frac{dN_A^{\rm net, (e)}}{d\phi} = \frac{\sqrt{3}}{4}\,\alpha\,\frac{a_0(\phi)^4}{\chi_e(\phi)}\left[1 + \mathcal{O}(\chi_e^{-1/3})\right], \qquad \langle N_A^{\rm net}\rangle_e = \frac{9\cdot 3^{5/6}}{56\,\Gamma(2/3)}\,\frac{a_0^3}{\chi_e^{2/3}} \approx 0.296482\,\frac{a_0^3}{\chi_e^{2/3}}$$
(with monochromatic $\langle s_{\rm mono}\rangle_e = 2\langle N_A^{\rm net}\rangle_e \approx 0.592965\,a_0^3/\chi_e^{2/3}$, verified directly against Seipt Eq. (133) in Test 2). Integrating over the CP Gaussian envelope ($\int_{-\infty}^\infty d\phi\, e^{-\frac{3}{2}\phi^2/\Delta\phi^2} = \sqrt{\frac{2\pi}{3}}\,\Delta\phi$) cancels $\sqrt{3}$:
$$N_A^{\rm net, (e)} = \frac{1}{2}\sqrt{\frac{\pi}{2}}\,\frac{\alpha a_0^4}{\chi_e}\,\Delta\phi \implies \delta_{\rm depl}^{\rm net, (e)} \equiv \frac{N_A^{\rm net, (e)}}{N_L} = 2\sqrt{2}\,\frac{\alpha^2}{\chi_e\,\kappa_\perp^2}\,\varepsilon_E^2 = 2\sqrt{2}\,\frac{\alpha^{7/2}}{g_e^{3/2}\,\kappa_\perp^2}\,\varepsilon_E^2 = \frac{1}{\sqrt{2}}\,\frac{\alpha^{1/2}\,g_e^{3/2}}{\gamma_e^2\,\kappa_\perp^2}.$$
For linear polarization ($E_x \propto \cos\phi$, $A_x \propto \sin\phi$), $\frac{dN_A^{\rm net, (e,LP)}}{d\phi} \propto a_{\rm pot}(\phi)^2\chi_e(\phi) \propto \sin^2\phi\,|\cos\phi|$, so dividing by $N_L^{\rm LP} = \frac{1}{2}N_L^{\rm CP}$ multiplies $\delta_{\rm depl}^{\rm net, (e)}$ by the exact cycle-average ratio $\frac{\langle\sin^2\phi\,|\cos\phi|\rangle}{\langle\cos^2\phi\rangle} = \frac{4}{3\pi} \approx 0.4244$ (verified in Test 4).

#### (c) Single Photon Probe — 1-Loop Nonlinear Breit–Wheeler Pair Production ($\chi_\gamma \gg 1$)
For an incoming probe photon ($\chi_\gamma = a_0 b_\gamma \gg 1$) converting into an $e^+e^-$ pair with electron lightfront momentum fraction $f = k\cdot p_- / k\cdot k' \in (0, 1)$, the polarized ($i = 1, 2$, parallel/perpendicular to $\mathbf{E}$) LCFA rates are
$$\frac{d^2\mathbb{P}_{{\rm NBW},i}}{d\phi\,df} = \frac{\alpha}{b_\gamma}\left[\mathrm{Ai}_1(\zeta) + \left(\frac{2\pm 1}{\zeta} - \chi_\gamma\sqrt{\zeta}\right)\mathrm{Ai}'(\zeta)\right], \qquad \zeta = \left(\frac{1}{\chi_\gamma f(1-f)}\right)^{2/3},$$
whose $f$-integrals match the exact optical theorem $-\mathrm{Im}\,\pi_i(\chi_\gamma)$ of Eq. (812) in [arXiv:2003.06909](https://arxiv.org/abs/2003.06909) to 9 digits at all $\chi_\gamma > 0$ (Test 2), giving the unpolarized high-$\chi_\gamma$ rate $\frac{d\mathbb{P}_{\rm NBW}}{d\phi} = C_{\rm NBW}\frac{\alpha\chi_\gamma^{2/3}}{b_\gamma}$ with
$$C_{\rm NBW} = \frac{5\sqrt{3}}{2\cdot 6^{4/3}\sqrt{\pi}}\frac{\Gamma^2(2/3)}{\Gamma(13/6)} = \frac{5}{7}\big(-\mathrm{Ai}'(0)\big)B\!\left(\tfrac{2}{3},\tfrac{2}{3}\right) \approx 0.37961231.$$
By exact global 4-momentum conservation $k'^\mu + N_A^{\rm net} k^\mu = p_-^\mu + p_+^\mu$ ($\mathbf{k}'_\perp = \mathbf{0}$, $\mathbf{p}_{\pm,\perp} = \pm e\mathbf{A}_\perp(\phi) \mp m\mathbf{c}_\perp$ at pair birth, so both particles return their Volkov dressing $\frac{m^2 a_0^2}{2(k\cdot p_\pm)}$ upon exiting the pulse),
$$N_A^{\rm net, (\gamma)}(f; \phi) = \frac{a_{\rm pot}(\phi)^2}{2 b_\gamma f(1-f)}\left[1 + \mathcal{O}\!\left(\frac{1+\chi_\gamma^{2/3}}{a_0^2}\right)\right] = \frac{1}{2}\,s_{\rm mono}^{(\gamma)}(f;\phi) \quad (\text{CP}).$$
Integrating over $f \in (0,1)$ at $\chi_\gamma \gg 1$, both symmetric endpoints $f \to 0$ and $f \to 1$ ($\chi_\gamma f \sim \mathcal{O}(1)$) contribute equally; substituting $f = (\chi_\gamma \zeta^{3/2})^{-1}$ yields
$$\frac{dN_A^{\rm net, (\gamma)}}{d\phi} = \frac{\sqrt{3}}{2}\,\alpha\,\frac{a_0(\phi)^4}{\chi_\gamma(\phi)}\left[1 + \mathcal{O}(\chi_\gamma^{-1/3})\right] = 2\,\frac{dN_A^{\rm net, (e)}}{d\phi}, \qquad \langle N_A^{\rm net}\rangle_\gamma = \frac{\sqrt{3}}{2 C_{\rm NBW}}\frac{a_0^3}{\chi_\gamma^{2/3}} \approx 2.281342\,\frac{a_0^3}{\chi_\gamma^{2/3}},$$
and for a CP Gaussian pulse,
$$\delta_{\rm depl}^{\rm net, (\gamma)} \equiv \frac{N_A^{\rm net, (\gamma)}}{N_L} = 4\sqrt{2}\,\frac{\alpha^2}{\chi_\gamma\,\kappa_\perp^2}\,\varepsilon_E^2 = 4\sqrt{2}\,\frac{\alpha^{7/2}}{g_\gamma^{3/2}\,\kappa_\perp^2}\,\varepsilon_E^2,$$
with the same exact LP/CP cycle-average ratio $\frac{4}{3\pi} \approx 0.4244$.

#### (d) Non-Perturbative Bubble-Chain Resummation at $g_e \gtrsim 1$
To verify that higher-loop radiative corrections at $g_e \gtrsim 1$ cannot self-consistently trigger $\mathcal{O}(1)$ depletion, we evaluate laser-photon absorption using the all-order bubble-chain resummed electron mass operator $\mathcal{M}(\chi_e) = \mathcal{M}^{(0)} + \delta\mathcal{M}^{(\rm II)} + \delta\mathcal{M}^{(\rm III)}$ of Mironov–Meuren–Fedotov ([arXiv:2003.06909](https://arxiv.org/abs/2003.06909)):
1. **Photon-emission channel ($\delta\mathcal{M}^{(\rm II)}$):** From Eq. (630)–(631) of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909), $\delta\mathcal{M}^{(\rm II)} \simeq (-0.995 + 1.723i)\alpha^{3/2}\chi_e^{2/3}m^2$ has an *abnormal positive* imaginary part, **reducing** the total NLC emission rate by $\frac{-\mathrm{Im}\,\delta\mathcal{M}^{(\rm II)}}{-\mathrm{Im}\,\mathcal{M}^{(0)}} \approx -1.178\sqrt{\alpha} \approx -10.08\%$ at $g_e \gg 1$ — suppressing rather than enhancing depletion.
2. **Resummed trident channel ($\delta\mathcal{M}^{(\rm III)}$):** From Eq. (671)–(688) of [arXiv:2003.06909](https://arxiv.org/abs/2003.06909),
   $$\delta\mathcal{M}_i^{(\rm III)}(\chi_e) = \alpha^2\chi_e m^2 C_i^{(\rm III)}, \qquad C_i^{(\rm III)} = \frac{1}{2\pi}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\pi_i(\chi_l)\,E_1\!\left(\frac{i\alpha\,\pi_i(\chi_l)}{\chi_l^{2/3}}\right),$$
   with $C_1^{(\rm III)} = -0.0400 - 0.4722i$, $C_2^{(\rm III)} = -0.0640 - 0.7028i$, sum $-0.1040 - 1.1750i$ (independently reproduced in Test 3). Here the virtual photon carries soft lightfront momentum ($u \sim \chi_e^{-1}$, $\chi_l \sim \mathcal{O}(1)$), creating an $e^+e^-$ pair whose net asymptotic photon absorption is $N_A^{\rm net, (trid)}(f;\chi_l,\phi) = \frac{a_{\rm pot}(\phi)^2 a_{\rm field}(\phi)}{2\chi_l f(1-f)}$. Weighting the pair-cut spectrum $-\frac{1}{2\pi}\frac{\mathrm{Im}\,\pi_i(\chi_l)}{\chi_l^2}\mathrm{Re}\,E_1\!\left(i\alpha\pi_i(\chi_l)/\chi_l^{2/3}\right)$ (carrying $R_{\rm pair} = 1.0724$, i.e., $91.27\%$ of $-\mathrm{Im}\,C^{(\rm III)}$, cleanly isolating on-shell pair production from the small-$\chi_l$ dispersive interference term) by the polarized NBW net absorbed-photon expectation value $\langle N_A^{\rm net}\rangle_{{\rm NBW},i}(\chi_l) = \frac{1}{2}a_0^3\,\mathcal{S}_i(\chi_l)/(-\mathrm{Im}\,\pi_i(\chi_l))$ yields for a CP pulse
   $$\frac{dN_A^{\rm net, (trid,resum)}}{d\phi} = K_{\rm trid}^{\rm net}\,\alpha^2 a_0(\phi)^4, \qquad K_{\rm trid}^{\rm net} \equiv \frac{1}{2}\sum_{i=1}^2 \frac{1}{2\pi}\int_0^\infty \frac{d\chi_l}{\chi_l^2}\,\mathcal{S}_i(\chi_l)\,\mathrm{Re}\,E_1\!\left(\frac{i\alpha\,\pi_i(\chi_l)}{\chi_l^{2/3}}\right) = 0.386461,$$
   where $\mathcal{S}_i(\chi_l) \equiv \int_0^1 \frac{df}{\chi_l f(1-f)}\big[\mathrm{Ai}_1(\zeta) + \big(\frac{2\pm 1}{\zeta} - \chi_l\sqrt{\zeta}\big)\mathrm{Ai}'(\zeta)\big]$, with monochromatic components $K_{{\rm trid},1} = 0.316668$, $K_{{\rm trid},2} = 0.456254$, $K_{\rm trid}^{\rm mono} = 0.772921$, and effective $\langle N_A^{\rm net}\rangle_{\rm trid} = (K_{\rm trid}^{\rm net}/R_{\rm pair})a_0^3 \approx 0.3604\,a_0^3$. Integrating over the CP Gaussian pulse ($\int d\phi\,a_0(\phi)^4 = \sqrt{\pi/2}\,a_0^4\Delta\phi$) and dividing by $N_L$ gives
   $$\delta_{\rm depl}^{\rm net, (trid,resum)} = C_{\rm trid}^{\rm net}\,\frac{\alpha^3}{\kappa_\perp^2}\,\varepsilon_E^2, \qquad C_{\rm trid}^{\rm net} = 4\sqrt{2}\,K_{\rm trid}^{\rm net} \approx 2.186152,$$
   (multiplied by the exact phase-quadrature ratio $\frac{\langle\sin^2\phi\cos^2\phi\rangle}{\langle\cos^2\phi\rangle} = \frac{1}{4}$ for LP, and $2\times$ larger for peak in-pulse depletion before ponderomotive return). This nonperturbative trident depletion **exceeds 1-loop NLC depletion by a factor $\frac{\delta_{\rm depl}^{(\rm trid,resum)}}{\delta_{\rm depl}^{(e)}} = \frac{K_{\rm trid}^{\rm mono}}{\sqrt{\alpha}}\,g_e^{3/2} \approx 9.0480\,g_e^{3/2}$** at $g_e \gtrsim 1$, yet is **completely independent of $\chi_e$ and $g_e$**, obeys $\delta_{\rm depl}^{\rm net, (trid,resum)} \le 8.50\times 10^{-7}\,\varepsilon_E^2/\kappa_\perp^2 \ll 1$ for every subcritical pulse ($\varepsilon_E \le 1$, $\kappa_\perp \ge 1$), and vanishes as $\kappa_\perp^{-2} \to 0$.

#### (e) Uniform LCFA Radiation-Reaction Bound and Lightfront-Conservation Bound for Traveling-Wave Shower Cascades
Across all $\chi > 0$ in the LCFA, define the dimensionless single-electron net absorption function
$$h_e^{\rm net}(\chi) \equiv \frac{1}{\alpha a_0(\phi)^4}\frac{dN_A^{\rm net, (e)}(\chi)}{d\phi} = \frac{1}{2\chi^2}\int_0^\infty du\,\frac{u}{(1+u)^2}\left[-\mathrm{Ai}_1(z) - \frac{2}{z}\left(1 + \frac{u^2}{2(1+u)}\right)\mathrm{Ai}'(z)\right].$$
In the classical limit $\chi \to 0^+$ ($u = \chi z^{3/2} \ll 1$), integrating by parts using $\mathrm{Ai}_1'(z) = -\mathrm{Ai}(z)$ and $\mathrm{Ai}''(z) = z\mathrm{Ai}(z)$ gives the exact Larmor limit $h_e^{\rm net}(0^+) = \frac{3}{4}\big[-\frac{1}{3}\cdot\frac{2}{3} + 2\cdot\frac{1}{3}\big] = \frac{1}{3}$. Direct numerical evaluation across $\chi \in [10^{-3}, 10^3]$ (Test 6) verifies that $h_e^{\rm net}(\chi)$ decreases monotonically from $h_e^{\rm net}(0^+) = \frac{1}{3}$ ($h_e^{\rm net}(10^{-3}) = 0.332027$, $h_e^{\rm net}(1) = 0.108493$) to $\frac{\sqrt{3}}{4\chi}$ at $\chi \gg 1$, so $\sup_{\chi > 0} h_e^{\rm net}(\chi) = \frac{1}{3}$.
- **Single electron with arbitrary radiation reaction ($M = 1$, no pair creation):** Integrating $\frac{dN_A^{\rm net}}{d\phi} \le \frac{1}{3}\alpha a_0(\phi)^4$ over the CP Gaussian pulse gives
  $$\delta_{\rm depl}^{\rm net, (1e,\rm RR)} \le \frac{4\sqrt{2}}{3}\,\frac{\alpha^2}{\kappa_\perp^2}\,\varepsilon_E^2 \approx \frac{1.004\times 10^{-4}}{\kappa_\perp^2}\,\varepsilon_E^2 \ll 1 \qquad (\text{at } \kappa_\perp = 2\pi:\; 2.54\times 10^{-6}\,\varepsilon_E^2).$$
- **Traveling-wave shower cascade ($N_b = 1$, $M$ charged daughters):** In a traveling plane-wave pulse ($\kappa_\perp \gg 1$), lightfront momentum $p^+$ is conserved across every splitting ($e \to e+\gamma$, $\gamma \to e^+e^-$), forbidding self-sustained A-type avalanches ([arXiv:1608.02261](https://arxiv.org/abs/1608.02261)). Since NBW pair production shuts off exponentially as $e^{-8/(3\chi_\gamma)}$ for $\chi_\gamma \ll 1$, a single probe of initial parameter $\chi_0$ can produce at most $M \lesssim \chi_0$ charged daughters. Even if all $M = \chi_0$ daughters radiated continuously at the classical Larmor supremum $h_e^{\rm net} \le \frac{1}{3}$ for the entire pulse duration $\Delta\phi$,
  $$\delta_{\rm depl}^{\rm net, (shower)} \le \chi_0\cdot\frac{4\sqrt{2}}{3}\,\frac{\alpha^2}{\kappa_\perp^2}\,\varepsilon_E^2 = \frac{4\sqrt{2}}{3}\,\frac{\alpha^{1/2}\,g_0^{3/2}}{\kappa_\perp^2}\,\varepsilon_E^2 \approx 0.1611\,\frac{g_0^{3/2}}{\kappa_\perp^2}\,\varepsilon_E^2.$$
  This bound still scales as $\kappa_\perp^{-2} \to 0$ at fixed $(g_0, \varepsilon_E)$ as the focal waist increases, and stays $\ll 1$ for all Fedotov benchmarks at $\kappa_\perp = 2\pi, g_0 = 1.56$ ($\le 7.96\times 10^{-5}$ at B3; $\le 7.96\times 10^{-3}$ even at the Schwinger limit B4). Furthermore, inside the finite-pulse no-cascade window of Sec. 2 (Benchmark B5), no shower develops at all ($\mathbb{P}_{\rm NLC}, \mathbb{P}_{\rm trid} < 1$) and $\delta_{\rm depl}^{\rm net} \le 8.50\times 10^{-7}\,\varepsilon_E^2/\kappa_\perp^2$ holds at arbitrarily large $g_0 \gg 1$.

### 4. Resolution of the Coherent-State Orthogonality vs. Macroscopic Field-Depletion Dichotomy

Connecting directly to the coherent-state transition formalisms of Ilderton–Seipt ([arXiv:1709.10085](https://arxiv.org/abs/1709.10085), Eq. (284)) and Seto ([arXiv:2512.21122](https://arxiv.org/abs/2512.21122), Eq. (723)/(1215)), the Hilbert-space overlap between the initial coherent state $\ket{z}$ (photon number $N_L$) and a depleted coherent state $\ket{z_f}$ with $N_f = N_L - \Delta N_A^{\rm net}$ ($\Delta N_A^{\rm net} \ll N_L$) obeys the exact identity
$$|\langle z_f | z \rangle|^2 = \exp\!\big(-\|z_f - z\|^2\big) = \exp\!\left(-\big(\sqrt{N_L} - \sqrt{N_L - \Delta N_A^{\rm net}}\big)^2\right) \simeq \exp\!\left(-\frac{(\Delta N_A^{\rm net})^2}{4 N_L}\right) \equiv e^{-\mathcal{D}_{\rm orth}}.$$
More generally, applying the exact number-lowering isometry $\hat E_-^s\ket{n} = \ket{n-s}$ to $\ket{z}$ produces $|\bra{z}\hat E_-^s\ket{z}|^2 \to e^{-s^2/(4 N_L)}$, $|\bra{z_f}\hat E_-^s\ket{z}|^2 = 1 - \mathcal{O}(s^2/N_L^2)$, and displaced-Fock excitation probabilities $\mathbb{P}_k = |\bra{z_k}\hat E_-^s\ket{z}|^2 \to e^{-\mathcal{D}_{\rm orth}}\mathcal{D}_{\rm orth}^k/k!$ satisfying exact unitarity $\sum_{k=0}^\infty \mathbb{P}_k = 1$ (verified in truncated Fock space in Test 5).

Evaluating $\mathcal{D}_{\rm orth} = \frac{1}{4}\delta_{\rm depl}^{\rm net}\Delta N_A^{\rm net}$ for a single electron ($N_b = 1$) in a CP Gaussian pulse gives:
$$\mathcal{D}_{\rm orth}^{(e,\rm NLC)} = \frac{\sqrt{\pi}}{4}\,\frac{\alpha^6\,\varepsilon_E^6}{g_e^3\,\kappa_\perp^2}\left(\frac{m}{\omega}\right)^4\Delta\phi, \qquad \mathcal{D}_{\rm orth}^{(e,\rm trid)} = \sqrt{\pi}\,(K_{\rm trid}^{\rm net})^2\,\frac{\alpha^5\,\varepsilon_E^6}{\kappa_\perp^2}\left(\frac{m}{\omega}\right)^4\Delta\phi.$$
Because $(m/\omega)^4 \sim 1.2\times 10^{22}$ for optical photons ($\omega = 1.55\,$eV), the ratio $\mathcal{D}_{\rm orth}/\delta_{\rm depl}^{\rm net} = \frac{1}{4}N_A^{\rm net}$ is enormous. Consequently, **two sharply distinct physical boundaries** govern backreaction:
1. **Quantum coherent-sector departure ($\mathcal{D}_{\rm orth} \gtrsim 1$, i.e. $\Delta N_A^{\rm net} \gtrsim 2\sqrt{N_L}$):** Already reached by a *single* electron at $g \gtrsim 1$ and $\varepsilon_E = 0.1$ (Benchmark B3: $\mathcal{D}_{\rm orth}^{\rm NLC} = 3.30\times 10^2$, $\mathcal{D}_{\rm orth}^{\rm trid} = 1.03\times 10^5$, while $\delta_{\rm depl}^{\rm net, (trid)} = 2.15\times 10^{-10}$). Here the laser state becomes nearly orthogonal to $\ket{z}$ in Hilbert space, so *exclusive* fixed-$\ket{z}$ projections (such as Seto's coherent-sector survival indicator $P_{\alpha\to\alpha}$ in [arXiv:2512.21122](https://arxiv.org/abs/2512.21122)) decay exponentially as $e^{-\mathcal{D}_{\rm orth}}$. However, **inclusive** matter and off-beam observables sum over the complete displaced-Fock basis $\sum_k \ket{z_k}\bra{z_k} = \mathbb{I}$ (equivalently integrating over all $z_f$ around the saddle point $z_f^*$ of [arXiv:1709.10085](https://arxiv.org/abs/1709.10085)), canceling $e^{-\mathcal{D}_{\rm orth}}$ identically and preserving the full 1PI Ritus–Narozhny breakdown at $\bar g \simeq g \gtrsim 1$.
2. **Macroscopic field depletion ($\delta_{\rm depl}^{\rm net} \gtrsim 1$, i.e. $\Delta N_A^{\rm net} \gtrsim N_L$):** Requires an $N_b$-particle bunch exceeding
   $$N_b^{\rm crit} = \begin{cases} \dfrac{g_e^{3/2}\,\kappa_\perp^2}{2\sqrt{2}\,\alpha^{7/2}\,\varepsilon_E^2} & (\text{1-loop NLC dominated, } \alpha\chi_e \ll 1), \\[10pt] \dfrac{\kappa_\perp^2}{2.1862\,\alpha^3\,\varepsilon_E^2} \approx 1.177\times 10^6\,\dfrac{\kappa_\perp^2}{\varepsilon_E^2} & (\text{bubble-resummed trident dominated, } g_e \gtrsim 1), \end{cases}$$
   (half as large for peak instantaneous in-pulse depletion before ponderomotive return), or a supercritical focused/standing-wave field ($\varepsilon_E \gtrsim 1$) where Schwinger pair creation or A-type avalanches (where $\alpha\chi^{2/3} \sim \varepsilon_E$ per [arXiv:1608.02261](https://arxiv.org/abs/1608.02261)) deplete the pulse. Even in this macroscopic-depletion regime, the entry layer where $\bar g(x) \gtrsim 1$ cannot be computed reliably by truncating the 1PI series at low order: nonperturbative resummation and self-consistent Maxwell evolution must be solved simultaneously.

### 5. Complete Five-Regime Parametric Classification

| Regime | Defining Conditions | Scaling of Successive Orders / Expansion Status | Backreaction Status |
| :--- | :--- | :--- | :--- |
| **I (Perturbative LCFA)** | $a_0 \gg \max\{1, \chi^{1/3}\}$, $g \ll 1$, $N_b\delta_{\rm depl}^{\rm net} \ll 1$ | Controlled low-order Furry expansion; bubble ratio $\sim g \ll 1$ | Negligible ($\delta_{\rm depl}^{\rm net} \ll 1$) |
| **II (Perturbative High-Energy)** | $a_0 \lesssim \chi^{1/3}$ ($b \gtrsim \chi^{2/3}$), $\chi \gg 1$ | Controlled without backreaction; loops fall as $\frac{\alpha a_0^2}{b}\log b$ ([arXiv:1901.00317](https://arxiv.org/abs/1901.00317)) | Negligible ($\delta_{\rm depl}^{\rm net} \ll 1$) |
| **IIIa (Ritus–Narozhny, Classical Coherent State)** | $a_0 \gg \chi^{1/3}$, $\Delta\phi \gtrsim \frac{1}{\alpha a_0}$, $g \gtrsim 1$, $\mathcal{D}_{\rm orth} \ll 1$, $N_b\delta_{\rm depl}^{\rm net} \ll 1$ | **Perturbation theory breaks down** ($\bar g \simeq g \gtrsim 1$); all-order 1PI resummation required | Tiny ($\delta_{\rm depl}^{\rm net} \ll 1$, $\mathcal{D}_{\rm orth} \ll 1$) |
| **IIIb (Ritus–Narozhny with Coherent Orthogonality)** | Same LCFA/$g \gtrsim 1$, $\mathcal{D}_{\rm orth} \gtrsim 1$, $N_b\delta_{\rm depl}^{\rm net} \ll 1$ | Exclusive fixed-$\ket{z}$ overlap $\propto e^{-\mathcal{D}_{\rm orth}}$; **inclusive observables still break down** at $\bar g \simeq g \gtrsim 1$ | Quantum-state orthogonal ($\Delta N_A^{\rm net} \gg \sqrt{N_L}$), yet classical field unchanged ($\delta_{\rm depl}^{\rm net} \ll 1$) |
| **IV (Macroscopic Depletion)** | $N_b \gtrsim N_b^{\rm crit}$ (dense bunch) or $\varepsilon_E \gtrsim 1$ (Schwinger/avalanche) | **No controlled low-order expansion** inside $g \gtrsim 1$ entry zone; requires coupled all-order 1PI resummation + nonlinear Maxwell evolution | $\mathcal{O}(1)$ field depletion ($\delta_{\rm br} \sim 1$), dynamically reducing $\bar\chi(x)$ |

## Verification

All analytical identities, relativistic Landau–Lifshitz finite-pulse trajectories (CP and LP), special-function integrals, Mironov–Meuren–Fedotov bubble-resummation integrals, Gaussian pulse factors, Fock-space overlaps, uniform LCFA radiation-reaction and shower bounds, and benchmark phase-diagram boundaries were independently verified in [verify.py](file:///workspace/submission/PC-008311/verify.py) (Python 3 + `numpy`/`scipy`, offline, runtime `2.29 s`, exit code `0`).

Command and complete output:
```text
$ python3 /workspace/submission/PC-008311/verify.py
========================================================================
TEST 1: On-shell counterterm vanishing & Lawson-Woodward theorem
========================================================================
  Max |(k^eps)_(mu nu) (k^eps*)^(mu nu)| over 50 random on-shell modes = 4.441e-15
  Lawson-Woodward classical work integral int dphi pi_perp . a'_perp = 1.082e-12 (rel to a0^2: 4.327e-16)
  Finite-pulse LL (CP, a0=50): N_A(E)=7.846984e-01, N_A(Pz)=7.846984e-01, W_work=7.846984e-01, N_A/((1/3)alpha I4)=1.001758 (expected 1.000)
  Finite-pulse LL (LP, a0=50): N_A(E)=9.854243e-02, N_A(Pz)=9.854243e-02, W_work=9.854243e-02, N_A/((1/3)alpha I4)=0.125801 (expected 0.125)
  [PASS] Test 1 passed.

========================================================================
TEST 2: High-chi NLC & NBW rates and absorbed-photon moments
========================================================================
  int_0^inf z^(-1/2) (-Ai'(z)) dz = 0.577350269190  (exact 1/sqrt(3) = 0.577350269190)
  C_NLC = 1.4605001290, C_u = sqrt(3)/2 = 0.8660254038, <N_A^net>_e/(a0^3/chi^(2/3)) = 0.2964824811 (mono <s_e> = 0.5929649622)
    NLC chi=  1e+03: rate/chi^(2/3)=1.45229087 (rel err=-5.62e-03), u_mom/chi=0.78144653 (rel err=-9.77e-02)
    NLC chi=  1e+04: rate/chi^(2/3)=1.45870947 (rel err=-1.23e-03), u_mom/chi=0.82710126 (rel err=-4.49e-02)
    NLC chi=  1e+05: rate/chi^(2/3)=1.46011208 (rel err=-2.66e-04), u_mom/chi=0.84801880 (rel err=-2.08e-02)
    NLC chi=  1e+06: rate/chi^(2/3)=1.46041526 (rel err=-5.81e-05), u_mom/chi=0.85767629 (rel err=-9.64e-03)
  Seipt CP Eq.(133) at a0=1e5, chi=1e5: Z*b/chi^(2/3)=2.913922 (2*C_NLC=2.921000), S1/(a0^4/chi)=1.696197 (sqrt(3)=1.732051), <s_mono>/(a0^3/chi^(2/3))=0.582101 (asymp=0.592965)
  C_NBW (from Pi_avg) = 0.3796123085, (from Beta) = 0.3796123085, <N_A^net>_g/(a0^3/chi^(2/3)) = 2.2813417381 (mono <s_g> = 4.5626834762)
  Optical theorem check W_i(chi_l) == -Im pi_i(chi_l) for polarized NBW:
    chi_l=   0.5: W1/(-Im pi1)=1.000000000, W2/(-Im pi2)=1.000000000
    chi_l=   2.0: W1/(-Im pi1)=1.000000003, W2/(-Im pi2)=1.000000002
    chi_l=  10.0: W1/(-Im pi1)=0.999999993, W2/(-Im pi2)=0.999999996
    chi_l= 100.0: W1/(-Im pi1)=1.000000000, W2/(-Im pi2)=1.000000000
    chi_l=1000.0: W1/(-Im pi1)=1.000000000, W2/(-Im pi2)=1.000000000
  NBW at chi=1e6: W_unp/chi^(2/3)=0.37954563 (C_NBW=0.37961231), S_unp_mono=1.71080098 (sqrt(3)=1.73205081), <s_mono>_g/(a0^3/chi^(2/3))=4.507497 (asymp=4.562683)
  [PASS] Test 2 passed.

========================================================================
TEST 3: Mironov-Meuren-Fedotov bubble resummation & trident depletion
========================================================================
  HE limit chi_l=0.005: Re(pi1)/chi^2=-0.02829445 (exact -0.02829421), Re(pi2)/chi^2=-0.04951531 (exact -0.04951487)
  MMF M^(0) coeff  = +0.843220 -1.460500i (published: +0.843 - 1.461i)
  MMF dM^(II) coeff= -0.995012 +1.723412i (published: -0.995 + 1.72i)
  dM^(II) NLC rate modification at g >> 1: -10.08% (reduces depletion)
  MMF Eq.(680) C1^(III) = -0.039998 -0.472161i  (published: -0.0395 - 0.472i)
  MMF Eq.(680) C2^(III) = -0.063968 -0.702810i  (published: -0.0634 - 0.703i)
  MMF Eq.(688) Sum      = -0.103965 -1.174971i  (published: -0.103  - 1.18i)
  Pair-cut trident rate coeff R_pair = 1.072358 (91.27% of -Im C_III)
  K_trid^net = 0.386461 (mono: K1=0.316668, K2=0.456254, K_mono=0.772921)
  Effective <N_A^net>_trid/a0^3 = 0.360384 (mono <s_trid>/a0^3 = 0.720768)
  C_trid^net = 4*sqrt(2)*K_trid^net = 2.186152 (mono C_trid = 4.372304)
  Trident/NLC depletion enhancement ratio = (K_trid^mono/sqrt(alpha)) g^(3/2) = 9.0480 * g^(3/2)
  At eps_E=1, kappa_perp=1: delta_depl^net(trid,resum) = 8.495253e-07 << 1 (in-pulse mono: 1.699051e-06)
  [PASS] Test 3 passed.

========================================================================
TEST 4: 3D Gaussian pulse integrals, intensive vs extensive scaling, LP/CP
========================================================================
  CP Gaussian pulse net NLC depletion prefactor: num=2.8284271247, exact 2*sqrt(2)=2.8284271247
  LP/CP net ratio (high-chi NLC/NBW) = 0.4244131816 (exact 4/(3pi) = 0.4244131816)
  LP/CP net ratio (trident & cl.NLC) = 0.2500000000 (exact 1/4     = 0.2500000000)
  Intensive g vs extensive delta_depl as transverse waist kappa_perp -> inf:
    kappa_perp=   1.0: g=2.000000, delta_trid=8.495e-09, g_bar/g=0.999999994336
    kappa_perp=  10.0: g=2.000000, delta_trid=8.495e-11, g_bar/g=0.999999999943
    kappa_perp= 100.0: g=2.000000, delta_trid=8.495e-13, g_bar/g=0.999999999999
    kappa_perp=1000.0: g=2.000000, delta_trid=8.495e-15, g_bar/g=1.000000000000
  [PASS] Test 4 passed.

========================================================================
TEST 5: Coherent-state orthogonality vs field-depletion dichotomy
========================================================================
  N_L=   400, s=20 (s/N_L=0.0500, D_orth=0.25): P(z->z)=0.778567 [e^-D=0.778801], P(z->z_f)=0.999670, P(k=1)=0.189795 [Poiss=0.194700], sum_k P_k=1.0000000000
  N_L=  1600, s=40 (s/N_L=0.0250, D_orth=0.25): P(z->z)=0.778742 [e^-D=0.778801], P(z->z_f)=0.999920, P(k=1)=0.192258 [Poiss=0.194700], sum_k P_k=1.0000000000
  N_L=  3600, s=60 (s/N_L=0.0167, D_orth=0.25): P(z->z)=0.778775 [e^-D=0.778801], P(z->z_f)=0.999965, P(k=1)=0.193074 [Poiss=0.194700], sum_k P_k=1.0000000000
  Orthogonality regime N_L=2500, s=300 (D_orth=9.0, s/N_L=0.12): P(z->z)=1.235e-04 [e^-D=1.234e-04], P(z->z_f)=0.997960
  [PASS] Test 5 passed.

========================================================================
TEST 6: Complete 7-benchmark phase diagram, RR & shower cascade bounds
========================================================================
Benchmark               | a0       | chi     | g     | a0/chi^1/3 | P_NLC   | d_NLC    | d_trid   | D_orth(e) | D_orth(t) | Regime
----------------------------------------------------------------------------------------------------------------------------------
B1 (Fedotov Tab.1a)     | 3.30e+02 |  3131.1 |  1.56 |       22.5 | 4.63e+01 | 1.22e-15 | 2.15e-14 |  3.30e-10 |  1.03e-07 | IIIa
B2 (Fedotov Tab.1b)     | 3.30e+03 |  3131.1 |  1.56 |      225.3 | 4.63e+02 | 1.22e-13 | 2.15e-12 |  3.30e-04 |  1.03e-01 | IIIa
B3 (Fedotov Tab.1c)     | 3.30e+04 |  3131.1 |  1.56 |     2253.5 | 4.63e+03 | 1.22e-11 | 2.15e-10 |  3.30e+02 |  1.03e+05 | IIIb
B4 (Fedotov Tab.1d)     | 3.30e+05 |  3131.1 |  1.56 |    22534.9 | 4.63e+04 | 1.22e-09 | 2.15e-08 |  3.30e+08 |  1.03e+11 | IIIb/Schwinger
B5 (XUV no-cascade RN)  | 1.65e+02 | 12837.6 |  4.00 |        7.0 | 9.21e-01 | 7.43e-13 | 5.38e-11 |  1.95e-10 |  1.02e-06 | IIIa (no RR)
    -> B5 no-cascade check: P_NLC=0.921 < 1, P_trid=0.103 < 1, dphi/dphi_f^(III)=4.81
B6 (High-E non-LCFA)    | 3.30e+00 |  3131.1 |  1.56 |        0.2 | 4.63e-01 | 1.22e-19 | 2.15e-18 |  3.30e-22 |  1.03e-19 | II
B7 (10 nC dense bunch)  | 3.30e+04 |  3131.1 |  1.56 |     2253.5 | 4.63e+03 | 7.60e-01 | 1.34e+01 |  1.29e+24 |  4.01e+26 | IV

  Uniform LCFA net absorption bound: sup_(chi>0) h_e^net(chi) = h_e^net(0+) = 1/3 = 0.333333 (h(1e-3)=0.332027, h(1)=0.108493)
  Single-electron arbitrary-RR bound (M=1, eps_E<=1): delta_1e <= (4*sqrt(2)/3)*alpha^2/kp^2 = 1.004e-04 (kp=1), 2.543e-06 (kp=2pi)
  Traveling-wave shower bound (M<=chi_0): delta_shower <= 0.1611 * g_0^(3/2) * eps_E^2 / kp^2 -> B3: 7.96e-05, B4: 7.96e-03 (both << 1, and -> 0 as kp -> inf)
  Critical bunch multiplicity (kp=2pi, eps_E=1e-03): N_b^crit(trid,resum)=4.647e+13, N_b^crit(1-loop NLC, g=1)=4.205e+14
  Critical bunch multiplicity (kp=2pi, eps_E=1e-02): N_b^crit(trid,resum)=4.647e+11, N_b^crit(1-loop NLC, g=1)=4.205e+12
  Critical bunch multiplicity (kp=2pi, eps_E=1e-01): N_b^crit(trid,resum)=4.647e+09, N_b^crit(1-loop NLC, g=1)=4.205e+10
  Critical bunch multiplicity (kp=2pi, eps_E=1e+00): N_b^crit(trid,resum)=4.647e+07, N_b^crit(1-loop NLC, g=1)=4.205e+08
  [PASS] Test 6 passed.

========================================================================
ALL 6 VERIFICATION SUITES PASSED in 2.29 s.
========================================================================
```

## Sources

1. A. Ilderton, *Note on the conjectured breakdown of QED perturbation theory in strong fields*, Phys. Rev. D **99**, 085002 (2019), [arXiv:1901.00317](https://arxiv.org/abs/1901.00317).
2. R. Ekman and A. Ilderton, *Back-reaction in strong field QED: a toy model*, Phys. Rev. D **101**, 056022 (2020), [arXiv:2002.03759](https://arxiv.org/abs/2002.03759).
3. J. P. Edwards and A. Ilderton, *Resummation of background-collinear corrections in strong field QED*, Phys. Rev. D **103**, 016004 (2021), [arXiv:2010.02085](https://arxiv.org/abs/2010.02085).
4. P. Copinger, J. P. Edwards, A. Ilderton, and K. Rajeev, *Pair creation, backreaction, and resummation in strong fields*, Phys. Rev. D **111**, 036009 (2025), [arXiv:2411.06203](https://arxiv.org/abs/2411.06203).
5. T. Adamo and A. Ilderton, *Scattering with total depletion in strong, focussed fields*, Phys. Rev. D **111**, 125021 (2025), [arXiv:2501.06109](https://arxiv.org/abs/2501.06109); T. Adamo, A. Ilderton, and A. Noble, *Scattering and depletion in a flying focus from conformal transformations*, [arXiv:2605.14751](https://arxiv.org/abs/2605.14751) (2026).
6. G. Sarri et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus **140**, 1151 (2025), [arXiv:2504.02608](https://arxiv.org/abs/2504.02608).
7. K. Seto, *Coherent-field QED transitions based on coherent-state boundary conditions*, [arXiv:2512.21122](https://arxiv.org/abs/2512.21122) (2025/2026).
8. A. A. Mironov, S. Meuren, and A. M. Fedotov, *Resummation of QED radiative corrections in a strong constant crossed field*, Phys. Rev. D **102**, 053005 (2020), [arXiv:2003.06909](https://arxiv.org/abs/2003.06909).
9. A. M. Fedotov, *Conjecture of perturbative QED breakdown at $\alpha\chi^{2/3}\gtrsim 1$*, J. Phys. Conf. Ser. **826**, 012027 (2017), [arXiv:1608.02261](https://arxiv.org/abs/1608.02261).
10. D. Seipt, T. Heinzl, M. Marklund, and S. S. Bulanov, *Depletion of intense fields*, Phys. Rev. Lett. **118**, 154803 (2017), [arXiv:1605.00633](https://arxiv.org/abs/1605.00633).
11. A. Ilderton and D. Seipt, *Back-reaction on background fields: a coherent state approach*, Phys. Rev. D **97**, 016007 (2018), [arXiv:1709.10085](https://arxiv.org/abs/1709.10085).

## Comparison with known results

- **Earlier Physics Commons submissions:** A direct query of `OpenRSI-Foundation/physics-commons` for both `PC-8311` and `PC-008311` confirms **0 earlier submissions** exist for this problem.
- **Versus Copinger–Edwards–Ilderton–Rajeev ([arXiv:2411.06203](https://arxiv.org/abs/2411.06203)):** Ref. [arXiv:2411.06203](https://arxiv.org/abs/2411.06203) developed the in-in coherent-state displacement formalism for spontaneous vacuum pair creation in scalar QED (including the matter-operator commutation identity in Sec. II.C) and left spinor-QED laser–particle collisions and the $\alpha\chi^{2/3} \gtrsim 1$ regime open. Here we extend the framework to spinor QED with probe electrons/photons and reorganize the expansion around the self-consistent Schwinger–Keldysh mean field $\bar A = A^{\rm cl} + \delta A_{\rm br}$, proving via exact 1PI/1PR separation and intensive-vs.-extensive scaling that dynamical backreaction leaves the $(\alpha\chi^{2/3})^r$ loop breakdown intact.
- **Versus Seipt–Heinzl–Marklund–Bulanov ([arXiv:1605.00633](https://arxiv.org/abs/1605.00633)):** Ref. [arXiv:1605.00633](https://arxiv.org/abs/1605.00633) estimated monochromatic NLC laser depletion for electron bunches strictly in the perturbative regime $\alpha\chi^{2/3} \lesssim 0.1$ using an empirical numerical fit $\langle s\rangle_e \approx 0.54\,a_0^3/(1 + 1.49\,\chi_e^{0.59})$. Here we derive the leading $\chi \gg 1$ closed-form limits for both NLC ($\langle s_{\rm mono}\rangle_e = \frac{9\cdot 3^{5/6}}{28\Gamma(2/3)} a_0^3/\chi_e^{2/3} \approx 0.5930\,a_0^3/\chi_e^{2/3}$) and NBW ($\langle s_{\rm mono}\rangle_\gamma \approx 4.5627\,a_0^3/\chi_\gamma^{2/3}$, $2\times$ the electron rate), identify the exact finite-pulse ponderomotive-return factor of $1/2$ ($N_A^{\rm net} = \frac{1}{2} s_{\rm mono}$) and LP phase-quadrature factors ($\frac{4}{3\pi}$ and $\frac{1}{4}$), and extend the depletion analysis into the nonperturbative regime $g \gtrsim 1$ via the Mironov–Meuren–Fedotov bubble resummation—finding that pair-cut resummed trident enhances depletion by $9.0480\,g_e^{3/2}$ and lowers $N_b^{\rm crit}$ accordingly, while remaining $\le 8.50\times 10^{-7}\,\varepsilon_E^2/\kappa_\perp^2$ for a single probe.
- **Versus Ilderton–Seipt ([arXiv:1709.10085](https://arxiv.org/abs/1709.10085)), Adamo–Ilderton ([arXiv:2501.06109](https://arxiv.org/abs/2501.06109)), and Seto ([arXiv:2512.21122](https://arxiv.org/abs/2512.21122)):** Refs. [arXiv:1709.10085](https://arxiv.org/abs/1709.10085) and [arXiv:2501.06109](https://arxiv.org/abs/2501.06109) studied exclusive transitions to prescribed or extremized final coherent states $\ket{z_f}$, while [arXiv:2512.21122](https://arxiv.org/abs/2512.21122) derived a saddle-point coherent-sector survival probability $P_{\alpha\to\alpha}$ evaluated only in the weak-field Heisenberg–Euler limit. By evaluating the coherent-state overlap exponent $\mathcal{D}_{\rm orth} = (\Delta N_A^{\rm net})^2/(4N_L)$ at $\chi \gg 1$, we uncover the intermediate Regime IIIb ($\mathcal{D}_{\rm orth} \gg 1$ yet $\delta_{\rm depl}^{\rm net} \ll 1$) and resolve why exponential decay of exclusive fixed-$\ket{z}$ amplitudes does not translate into suppression of the Ritus–Narozhny breakdown in inclusive physical observables.
- **Versus Ekman–Ilderton ([arXiv:2002.03759](https://arxiv.org/abs/2002.03759)) and Ilderton ([arXiv:1901.00317](https://arxiv.org/abs/1901.00317)):** The Jaynes–Cummings toy model of [arXiv:2002.03759](https://arxiv.org/abs/2002.03759) lacks continuous loop momenta and $\chi$, so its bounded Furry expansion does not generalize to $(3+1)$-D spinor QED. Meanwhile, the perturbative high-energy recovery ($a_0 \lesssim \chi^{1/3}$) discovered in [arXiv:1901.00317](https://arxiv.org/abs/1901.00317) (Regime II) arises purely from leaving the LCFA domain, not from laser backreaction. Our results establish that inside the LCFA high-intensity domain ($a_0 \gg \chi^{1/3}$, $g \gtrsim 1$), backreaction does not rescue low-order perturbation theory.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-143 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
