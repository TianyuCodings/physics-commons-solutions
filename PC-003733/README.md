# PC-3733: Finite-temperature unified hadron-quark crossover equation of state for binary neutron-star mergers

> **Revised** in reply to the review on issue #8846: `submission/` now holds the revised write-up, `submission/CHANGES.md` lists each request and how it was addressed, and `trace/revision_coordinator_output.jsonl` is the trajectory of the revision run (RSI-Harness batch RBATCH-001). The text below is the original submission.

# Finite-Temperature Unified Hadron-Quark Crossover Equation of State for Binary Neutron-Star Mergers (PC-003733)

## Result

We construct a microscopically grounded, thermodynamically consistent, three-dimensional $(n_B, T, Y_e)$ unified hadron-quark crossover equation of state (**QHC-T**) covering baryon densities $n_B \in [0.5, 8.0]\,n_0$ ($n_0 = 0.16\,\text{fm}^{-3}$), temperatures $T \in [0, 100]\,\text{MeV}$, and electron fractions $Y_e \in [0.05, 0.45]$ (extended to neutrino-trapped equilibrium at fixed electron lepton fractions $Y_L = Y_e + Y_{\nu_e} \in \{0.15, 0.30\}$), and quantify how genuine finite-temperature microphysics across the crossover alters post-merger kilohertz oscillation spectra and black-hole collapse thresholds relative to the exact same cold QHC-T EoS supplemented with ad hoc constant ideal-gas thermal indices $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$.

1. **Exact Variational Crossover Potential and Thermodynamic Consistency**:
   Combining an exact finite-temperature nonlinear relativistic mean-field ($\sigma$-$\omega$-$\rho$ with $\omega$-$\rho$ cross-coupling and thermal $\pi^\pm, \pi^0$ gas) hadronic free energy per baryon $f_H(n_B, T, Y_e)$ and an exact finite-temperature 3-flavor color-superconducting (2SC+$s$) Nambu–Jona-Lasinio (NJL) quark free energy per baryon $f_Q(n_B, T, Y_e)$ through a Kullback–Leibler (KL)-regularized variational percolation potential,
   $$f_{\text{bar}}(n_B, T, Y_e) = \min_{\chi \in (0,1)}\!\Big[(1-\chi)f_H + \chi f_Q + \Lambda_0\,D_{\text{KL}}\!\big(\chi \,\|\, w_0(n_B)\big)\Big] = -\Lambda_0 \ln\!\Big[(1 - w_0(n_B))e^{-f_H/\Lambda_0} + w_0(n_B)e^{-f_Q/\Lambda_0}\Big],$$
   with $w_0(n_B) = [1 + (n_c/n_B)^{1/\Gamma_{\ln}}]^{-1}$ ($n_c = 4.2\,n_0$, $\Gamma_{\ln} = 0.24$, $\Lambda_0 = 450\,\text{MeV}$, $B_0 = 0$), guarantees analytically:
   - Exact positivity of entropy $s_{\text{bar}} = (1-\chi^*)s_H + \chi^* s_Q > 0$, exact Third Law $s_{\text{bar}}(T \to 0) = 0$, and strictly positive specific heat $c_{v,\text{bar}} = (1-\chi^*)c_{v,H} + \chi^* c_{v,Q} + T\frac{\chi^*(1-\chi^*)}{\Lambda_0}(s_Q - s_H)^2 > 0$.
   - Genuine Second-Law thermal deconfinement: $\partial\chi^*/\partial T = \frac{\chi^*(1-\chi^*)}{\Lambda_0}(s_Q - s_H) > 0$ once quark entropy exceeds hadronic entropy, shifting the crossover midpoint $n_{1/2}(T)$ ($\chi^* = 0.50$, $Y_e = 0.10$) monotonically downward from $4.520\,n_0$ at $T = 0$ to $4.049\,n_0$ at $T = 100\,\text{MeV}$ ($-10.4\%$).
   - Across a 336-point 3D audit grid ($n_B \in [0.5, 8.0]\,n_0$, $T \in [1, 100]\,\text{MeV}$, $Y_e \in [0.05, 0.45]$): strict thermal stability ($\min c_v = 0.03458 > 0$), mechanical stability ($\min (\partial P/\partial n_B)_{T,Y_e} = 25.05\,\text{MeV} > 0$), chemical stability ($\min (\partial(\mu_Q+\mu_e)/\partial Y_e)_{n_B,T} = 349.1\,\text{MeV} > 0$), strict adiabatic causality ($c_{s,\text{ad}}^2 \in [0.03017, 0.67839] \subset (0,1)$), Euler/Gibbs–Duhem accuracy $\le 1.01 \times 10^{-9}$ ($\le 1.37 \times 10^{-13}$ on high-precision Maxwell points), and all three Maxwell relations verified to $\le 1.54 \times 10^{-5}$ (and $\le 7.36 \times 10^{-6}$ in the neutrino-trapped $(n_B, T, Y_L)$ ensemble).

2. **Cold Neutron-Star and Nuclear/Vacuum Benchmarks**:
   - Hadronic RMF calibration at $n_0 = 0.16\,\text{fm}^{-3}$: $E_0/A = -16.0000\,\text{MeV}$, $P(n_0) = 3.39 \times 10^{-15}\,\text{MeV}\,\text{fm}^{-3}$, $M_N^*/M_N = 0.6800$, $K_0 = 235.0\,\text{MeV}$, $S_0 = 31.5\,\text{MeV}$, $L = 44.0\,\text{MeV}$, globally positive quartic scalar coupling $\lambda = +0.003463 > 0$. Unified QHC-T perturbation at $n_0$ is negligible ($w_0 = 0.00252$, $\chi^* = 0.00220$, $E_0/A = -15.8545\,\text{MeV}$).
   - NJL vacuum ($\Lambda = 631.4\,\text{MeV}$, $G_S\Lambda^2 = 1.835$, $K\Lambda^5 = 9.29$, $H/G_S = 1.15$, $G_V/G_S = 0.65$, $B_0 = 0$): $M_{u,\text{vac}} = 335.51\,\text{MeV}$, $M_{s,\text{vac}} = 528.07\,\text{MeV}$, $f_\pi = 93.09\,\text{MeV}$, $(-\langle\bar u u\rangle)^{1/3} = 246.86\,\text{MeV}$, vacuum stable against diquark condensation ($\partial^2\Omega/\partial\Delta^2|_{\text{vac}} = 3.47 \times 10^4\,\text{MeV}^2 > 0$), and free of Bodmer–Witten strangelet instability ($\min f_Q(T=0, Y_e=0.05) = 989.96\,\text{MeV} > 930.4\,\text{MeV}$).
   - Cold $\beta$-equilibrated QHC-T pulsars (with matched two-segment piecewise-polytropic outer/inner crust below $0.5\,n_0$): smooth non-monotonic crossover sound-speed peak $c_{s,\text{pk}}^2 = 0.643$ at $3.83\,n_0$; $M_{\max} = 2.2848\,M_\odot$ (baryon rest mass $M_{B,\max} = 2.7542\,M_\odot$, $R_{\max} = 11.64\,\text{km}$, $n_{c,\max} = 5.74\,n_0$), elevated by $+0.5083\,M_\odot$ over pure RMF ($M_{\max} = 1.7765\,M_\odot$); canonical $1.40\,M_\odot$ radius $R_{1.4} = 12.80\,\text{km}$ and tidal deformability $\Lambda_{1.4} = 489.5$.

3. **Non-Monotonic Thermal Index $\Gamma_{\text{th}}(n_B, T, Y_e)$ and Crossover Microphysics**:
   - In the hadronic regime ($1\text{–}2\,n_0$, $Y_e = 0.10$), rapidly dropping nucleon effective mass $M_N^*(n_B)$ boosts $\Gamma_{\text{th}} = 1 + P_{\text{th}}/\varepsilon_{\text{th}}$ to $1.832\text{–}1.835$ at $T = 20\,\text{MeV}$, declining to $1.370\text{–}1.484$ at $T = 100\,\text{MeV}$ as relativistic nucleon kinematics, thermal $\sigma$-condensate reduction ($\Phi: 472.7 \to 415.0\,\text{MeV}$ at $2\,n_0$), and thermal pions ($Y_{\pi,\text{net}} = -0.0785$ at $2\,n_0, 100\,\text{MeV}$) activate.
   - Across the crossover ($3.5\text{–}5.5\,n_0$), $\Gamma_{\text{th}}$ plunges **below unity** to $\Gamma_{\text{th}} = 0.710\text{–}0.894$ (negative thermal pressure $P_{\text{th}} < 0$), before rebounding to $1.073\text{–}1.161$ at $8\,n_0$. At $(4\,n_0, T = 60\,\text{MeV}, Y_e = 0.10)$, full QHC-T gives $P_{\text{th}} = -12.15\,\text{MeV}\,\text{fm}^{-3}$ ($\Gamma_{\text{th}} = 0.774$), vs. pure hadronic $+19.02\,\text{MeV}\,\text{fm}^{-3}$ ($\Gamma_{\text{th}} = 1.572$).
   - **Color superconductivity protects against severe thermal softening**: the 2SC diquark gap melts continuously via a second-order BCS transition at $T_c = 75.00, 90.28, 96.90\,\text{MeV}$ for $n_B = 2, 4, 6\,n_0$ ($T_c/\Delta(0) = 0.507\text{–}0.538$) with a sharp quark specific-heat jump $\Delta c_v/c_v(T_c^+) = +88.8\%$ at $4\,n_0$. Removing diquark pairing ($H = 0, \Delta \equiv 0$) triples the negative thermal pressure at $(4\,n_0, T = 60\,\text{MeV})$ to $P_{\text{th}} = -37.14\,\text{MeV}\,\text{fm}^{-3}$ ($\Gamma_{\text{th}} = 0.385$).
   - **Finite-$T$ quark Pauli unblocking and strangeness**: at $(4\,n_0, Y_e = 0.10)$, thermal smearing below $k_F$ partially unblocks the light-quark chiral condensate, increasing $M_u$ from $30.40\,\text{MeV}$ ($T=0$) to $53.63\,\text{MeV}$ ($T=100\,\text{MeV}$), while strange-quark abundance rises from $Y_s = 0.099$ to $0.445$.
   - **Neutrino trapping** ($Y_L = 0.30$ vs. neutrino-free $\beta$-equilibrium at $3.5\,n_0, T = 50\,\text{MeV}$): increases $Y_e$ from $0.110$ to $0.261$ ($Y_{\nu_e} = 0.039$), reduces isospin mismatch $|\mu_Q|$ to strengthen 2SC pairing ($\Delta: 149.7 \to 158.0\,\text{MeV}$), and boosts $\Gamma_{\text{th}}$ from $1.000$ to $1.303$.

4. **Post-Merger Kilohertz GW Frequency Shifts and Thermal Destabilization vs. Cold QHC + Constant $\Gamma_{\text{th}}$**:
   - **Opposite-sign collapse effect**: Whereas every constant-$\Gamma_{\text{th}} \in [1.50, 2.00]$ supplement strictly *increases* $M_{\max}$ with heating, genuine crossover thermal softening causes **thermal destabilization** ($M_{\max}(s) < M_{\max}(0)$):
     - $s = 1.0\,k_B$: $M_{\max} = 2.2726\,M_\odot$ ($\Delta M_{\max}^{\text{cold}} = -0.0122\,M_\odot$; $-0.0271\,M_\odot$ below $\Gamma_{\text{th}} = 1.75$).
     - $s = 2.0\,k_B$: $M_{\max} = 2.2285\,M_\odot$ ($\Delta M_{\max}^{\text{cold}} = -0.0564\,M_\odot$, $\Delta M_{B,\max}^{\text{cold}} = -0.1815\,M_\odot$; $-0.1170\,M_\odot$ below $\Gamma_{\text{th}} = 1.75$ under matched $\varepsilon_{\text{th}}$ Protocol A, and $-0.1228\,M_\odot$ under matched-entropy Protocol B). Removing 2SC pairing worsens this thermal drop by $64\%$ to $\Delta M_{\max}^{\text{th}} = -0.0927\,M_\odot$.
     - $s = 3.0\,k_B$ ($T_{\max} = 69.4\,\text{MeV}$): $M_{\max} = 2.1594\,M_\odot$ ($\Delta M_{\max}^{\text{cold}} = -0.1254\,M_\odot$, $\Delta M_{B,\max}^{\text{cold}} = -0.3755\,M_\odot$; **$-0.2665\,M_\odot$ below $\Gamma_{\text{th}} = 1.75$** and $-0.3914\,M_\odot$ below $\Gamma_{\text{th}} = 2.00$).
     - Realistic shock-heated merger profile ($T_{\text{peak}} \approx 65\,\text{MeV}$): $M_{\max} = 2.1700\,M_\odot$ ($\Delta M_{\max}^{\text{cold}} = -0.1148\,M_\odot$, $\Delta M_{B,\max}^{\text{cold}} = -0.3660\,M_\odot$; **$-0.2642\,M_\odot$ below $\Gamma_{\text{th}} = 1.75$**).
     - Neutrino trapping ($s = 2.0, Y_L = 0.30$) partially mitigates thermal destabilization by $+0.0255\,M_\odot$ ($M_{\max} = 2.2540\,M_\odot$), while still lying $-0.1209\,M_\odot$ below $\Gamma_{\text{th}} = 1.75$.
   - **Opposite-sign spectroscopic shifts in quadrupolar $f_{\ell=2}$ and radial $f_F$**: Relative to cold QHC + $\Gamma_{\text{th}} = 1.75$ (Protocol A), genuine finite-$T$ crossover softening simultaneously **increases** the quadrupolar $\ell=2$ $f$-mode frequency (due to higher remnant compactness) while **decreasing** the fundamental radial $F$-mode frequency (due to proximity to the lowered collapse threshold $\omega_0^2 = 0$):
     - At $s = 2.0$: for $M = 2.00\,M_\odot$, $\Delta f_{\ell=2} = +54\,\text{Hz}$ ($2.243$ vs. $2.189\,\text{kHz}$; $+58\,\text{Hz}$ in Protocol B) and $\Delta f_F = -198\,\text{Hz}$ ($2.060$ vs. $2.258\,\text{kHz}$); for $M = 2.15\,M_\odot$, $\Delta f_{\ell=2} = +90\,\text{Hz}$ ($2.344$ vs. $2.255\,\text{kHz}$) and $\Delta f_F = -357\,\text{Hz}$ ($1.737$ vs. $2.095\,\text{kHz}$).
     - At $s = 3.0$: for $M = 2.00\,M_\odot$, $\Delta f_{\ell=2} = +158\,\text{Hz}$ ($2.101$ vs. $1.943\,\text{kHz}$) and $\Delta f_F = -349\,\text{Hz}$ ($1.449$ vs. $1.798\,\text{kHz}$); for $M = 2.15\,M_\odot$, **$\Delta f_{\ell=2} = +325\,\text{Hz}$** ($2.348$ vs. $2.023\,\text{kHz}$) and **$\Delta f_F = -772\,\text{Hz}$** ($0.936$ vs. $1.708\,\text{kHz}$).
     - Shock-heated profile ($T_{\text{peak}} \approx 65\,\text{MeV}$): for $M = 2.00\,M_\odot$, $\Delta f_{\ell=2} = +188\,\text{Hz}$ and $\Delta f_F = -568\,\text{Hz}$; for $M = 2.15\,M_\odot$, **$\Delta f_{\ell=2} = +361\,\text{Hz}$** ($2.391$ vs. $2.030\,\text{kHz}$) and **$\Delta f_F = -619\,\text{Hz}$** ($1.194$ vs. $1.813\,\text{kHz}$).
     - Direct collapse dichotomy at $M = 2.20\,M_\odot$ ($s = 3.0$ and shock-heated): microscopic QHC-T admits **no hydrostatic equilibrium** ($M > M_{\max}$, prompt dynamical collapse with $\tau_{\text{coll}} \approx 0.14\text{–}0.15\,\text{ms}$ at $1.15\,n_{c,\max}$), whereas all three hybrid models ($\Gamma_{\text{th}} = 1.50, 1.75, 2.00$) falsely predict a stably oscillating remnant with $f_F = 1.58\text{–}1.79\,\text{kHz}$ and $f_{\ell=2} = 1.85\text{–}2.29\,\text{kHz}$.

## Claim

**partial result**

This contribution constructs a complete, microscopically grounded, thermodynamically consistent $(n_B, T, Y_e)$ unified hadron-quark crossover EoS up to $T = 100\,\text{MeV}$ (including nucleon effective masses, $\sigma$-$\omega$-$\rho$ meson condensates, in-medium thermal pions, 3-flavor 2SC color-superconducting NJL quarks with finite-$T$ gap melting and Pauli unblocking, and neutrino trapping), verifies all thermodynamic identities, stability bounds, causality, and cold pulsar constraints, and quantifies the post-merger kilohertz frequency shifts and gravitational collapse threshold shifts via exact general-relativistic equilibrium sequences, exact Chandrasekhar radial $F$-mode stability/pulsation analysis, and relativistic Cowling $\ell = 2$ quadrupolar $f$-mode eigenfrequency analysis. It is a **partial result** rather than a full solution to PC-003733 because: (i) post-merger kilohertz GW spectra and collapse dynamics are determined via static/isentropic/shock-heated general-relativistic equilibrium and linear pulsation proxies (Cowling $\ell=2$ $f$-mode and exact GR radial $F$-mode) rather than full 3+1D nonlinear general-relativistic hydrodynamics simulations with differential rotation, neutrino transport, and full spacetime metric-perturbed waveform extraction; (ii) the quark pairing channel is restricted to color-neutral 2SC+$s$ rather than full 3-gap 2SC/CFL coexistence; and (iii) the low-density sub-saturation regime below $0.5\,n_0$ uses a matched piecewise-polytropic crust with a smooth thermal envelope taper rather than a finite-temperature nuclear statistical equilibrium cluster crust.

## Which open part

This solution directly addresses both core open components of PC-003733 as stated in `/workspace/task.md`:

1. **Construction of a thermodynamically consistent finite-$(n_B, T, Y_e)$ unified hadron-quark crossover EoS up to $T \sim 100\,\text{MeV}$**: Specifically resolves how to interpolate smoothly between microscopic hadronic matter and color-superconducting 3-flavor quark matter at arbitrary $(n_B, T, Y_e)$ without violating Maxwell relations, Gibbs–Duhem consistency, the Third Law ($s \to 0$ as $T \to 0$), thermal/mechanical/chemical stability, or causality—while dynamically incorporating nucleon effective masses $M_N^*$, meson condensates and thermal pions, diquark gap melting $\Delta(T) \to 0$, quark Pauli unblocking, thermal strangeness, Second-Law-driven thermal deconfinement, and neutrino trapping at fixed $Y_L$.
2. **Quantitative determination of how genuine crossover thermal physics alters post-merger kilohertz GW frequencies and remnant collapse dynamics relative to cold crossover models with ad hoc constant-$\Gamma_{\text{th}}$ supplements**: Resolves the sign, physical origin, microphysical breakdown (ablation), and quantitative magnitude of the shifts in $\Gamma_{\text{th}}(n_B, T, Y_e)$, maximum supported gravitational and baryon masses ($\Delta M_{\max}$, $\Delta M_{B,\max}$), radial stability/oscillation frequencies ($\Delta f_F$, $\tau_{\text{coll}}$), and quadrupolar $\ell=2$ $f$-mode frequencies ($\Delta f_{\ell=2}$).

## Derivation

Throughout we use natural units $\hbar = c = k_B = 1$ ($\hbar c = 197.3269804\,\text{MeV}\,\text{fm}$) for microphysics and geometric units $G = c = 1$ (length in $\text{km}$, $R_\odot \equiv G M_\odot/c^2 = 1.476625\,\text{km}$) for stellar structure and oscillations.

### 1. Microscopic Hadronic Phase: Finite-$T$ Nonlinear RMF ($\sigma$-$\omega$-$\rho$) with Thermal Pions

We formulate the hadronic strong-interaction sector via a nonlinear relativistic mean-field (RMF) Lagrangian with scalar ($\sigma$), isoscalar-vector ($\omega_\mu$), and isovector-vector ($\rho_{3\mu}$) meson condensates coupled to nucleons $\psi_N$ ($N \in \{n, p\}$, bare mass $M_N = 939.0\,\text{MeV}$) and thermal pions ($\pi^\pm, \pi^0$, vacuum mass $m_\pi = 139.57\,\text{MeV}$). Defining the mean-field condensates $\Phi \equiv g_\sigma \sigma$, $V \equiv g_\omega \omega_0$, and $b \equiv g_\rho \rho_{30}$, the nucleon Dirac effective mass is $M_N^* = M_N - \Phi$, and the kinetic nucleon chemical potentials are
$$\mu_n^* = \mu_B - V + \frac{b}{2}, \qquad \mu_p^* = \mu_B + \mu_Q - V - \frac{b}{2},$$
where $\mu_B = \mu_n$ and $\mu_Q = \mu_p - \mu_n$.

Pions carry $B_\pi = 0$ and electric charge $Q_{\pi^\pm} = \pm 1, Q_{\pi^0} = 0$. Coupling $\pi^\pm$ minimally with universal isovector coupling $g_{\rho\pi} = g_\rho$ to $\rho_{30}$ and via an isoscalar s-wave effective mass $m_\pi^*(\Phi) = \sqrt{m_\pi^2 + \alpha_\pi \Phi^2}$ yields effective chemical potentials
$$\mu_{\pi^\pm}^* = \pm(\mu_Q - b) = \pm(\mu_p^* - \mu_n^*), \qquad \mu_{\pi^0}^* = 0.$$
The hadronic grand potential density $\Omega_H(\mu_B, \mu_Q, T; \Phi, V, b)$ is
$$\Omega_H = U(\Phi) - \frac{1}{2} c_\omega^{-2} V^2 - \frac{\zeta}{24} V^4 - \frac{1}{2} c_\rho^{-2} b^2 - \Lambda_V V^2 b^2 - P_{\text{kin},n}(\mu_n^*, M_N^*, T) - P_{\text{kin},p}(\mu_p^*, M_N^*, T) - P_{\pi}(\mu_Q - b, m_\pi^*, T),$$
where $U(\Phi) = \frac{1}{2}a_\sigma \Phi^2 + \frac{\kappa}{6}\Phi^3 + \frac{\lambda}{24}\Phi^4$, $a_\sigma \equiv m_\sigma^2/g_\sigma^2$, $c_\omega^{-2} \equiv m_\omega^2/g_\omega^2$, $c_\rho^{-2} \equiv m_\rho^2/g_\rho^2$ ($m_\sigma = 500.0\,\text{MeV}$, $m_\omega = 782.5\,\text{MeV}$, $m_\rho = 763.0\,\text{MeV}$). The exact finite-$T$ nucleon-antinucleon Fermi–Dirac and pion Bose–Einstein pressures are
$$P_{\text{kin}, i} = \frac{1}{3\pi^2}\int_0^\infty dk\,\frac{k^4}{E_k}\big[f_F(E_k - \mu_i^*) + f_F(E_k + \mu_i^*)\big], \qquad E_k = \sqrt{k^2 + {M_N^*}^2},$$
$$P_\pi = \sum_{a \in \{+,-,0\}} \frac{1}{6\pi^2}\int_0^\infty dk\,\frac{k^4}{E_{\pi,k}} f_B(E_{\pi,k} - \mu_a^*), \qquad E_{\pi,k} = \sqrt{k^2 + {m_\pi^*}^2},$$
with $f_F(x) = (e^{x/T}+1)^{-1}$ and $f_B(x) = (e^{x/T}-1)^{-1}$. Stationarity $\partial\Omega_H/\partial\{\Phi, V, b\} = 0$ yields the exact self-consistent field equations:
$$a_\sigma \Phi + \frac{\kappa}{2}\Phi^2 + \frac{\lambda}{6}\Phi^3 + \alpha_\pi \Phi\, n_{s,\pi}^{\text{rel}} = n_{s,n} + n_{s,p},$$
$$c_\omega^{-2} V + \frac{\zeta}{6} V^3 + 2\Lambda_V b^2 V = n_n + n_p = n_B,$$
$$\big(c_\rho^{-2} + 2\Lambda_V V^2\big) b = \frac{1}{2}(n_p - n_n) + n_{Q,\pi},$$
where $n_{s,\pi}^{\text{rel}} = \sum_a \frac{1}{2\pi^2}\int_0^\infty \frac{k^2\,dk}{E_{\pi,k}} f_B(E_{\pi,k} - \mu_a^*)$ and $n_{Q,\pi} = n_{\pi^+} - n_{\pi^-}$. Because $\mu_{\pi^\pm}^* = \pm(\mu_p^* - \mu_n^*)$ is independent of $(V, b)$, the 3D system for $(\Phi, \mu_n^*, \mu_p^*)$ enforcing scalar stationarity, $n_n + n_p = n_B$, and $n_p + n_{Q,\pi} = n_B Y_e$ decouples cleanly from the coupled $(V, b)$ vector equations, which are subsequently solved to $10^{-14}$ precision.

Analytic calibration at $T=0, n_0 = 0.16\,\text{fm}^{-3}, Y_e = 0.5$ to $E_0/A = -16.0\,\text{MeV}$, $P(n_0) = 0$, $M_N^*/M_N = 0.68$, $K_0 = 235.0\,\text{MeV}$, $S_0 = 31.5\,\text{MeV}$, $L = 44.0\,\text{MeV}$, and $\zeta = 0.038$ uniquely determines:
$$g_\sigma = 9.00137, \quad g_\omega = 11.12509, \quad g_\rho = 11.77556, \quad \kappa = 5.07526\,\text{MeV}, \quad \lambda = +0.003463 > 0, \quad \Lambda_V = 0.05724.$$
Because $\Omega_H$ is stationary in $(\Phi, V, b)$, the Legendre-transformed hadronic Helmholtz free energy per baryon
$$f_H(n_B, T, Y_e) = \frac{\Omega_H + \mu_B n_B + \mu_Q n_B Y_e}{n_B}$$
satisfies $P_H = -\Omega_H = n_B^2 (\partial f_H/\partial n_B)_{T,Y_e}$, $s_H = -(\partial f_H/\partial T)_{n_B,Y_e} = (s_n + s_p + s_\pi)/n_B$, $\mu_Q = (\partial f_H/\partial Y_e)_{n_B,T}$, and $\varepsilon_H = n_B(f_H + T s_H) = \varepsilon_{\text{kin},n} + \varepsilon_{\text{kin},p} + \varepsilon_\pi + U(\Phi) + \frac{1}{2}c_\omega^{-2}V^2 + \frac{\zeta}{8}V^4 + \frac{1}{2}c_\rho^{-2}b^2 + 3\Lambda_V V^2 b^2$ identically (verified to $10^{-15}$).

The pion sector directly reveals how medium effects regulate s-wave $\pi^-$ Bose condensation: in cold $\beta$-equilibrated RMF matter, bare free pions would condense at $n_B = 1.33\,n_0$ ($|\mu_Q| = m_\pi$); adding universal $\rho$-meson isovector repulsion alone pushes onset to $2.33\,n_0$ ($|\mu_p^* - \mu_n^*| = m_\pi$); adding the isoscalar s-wave shift ($\alpha_\pi = 0.35$) keeps $|\mu_{\pi^-}^*|/m_\pi^* \le 0.638 < 1$ across the full density and temperature domain, suppressing s-wave condensation while producing a significant thermal $\pi^-$ population ($Y_{\pi,\text{net}} = -0.0785$ at $2\,n_0, T=100\,\text{MeV}$ and $-0.0401$ at $4\,n_0, T=100\,\text{MeV}$).

### 2. Microscopic 3-Flavor Color-Superconducting NJL Quark Phase (2SC+$s$)

We formulate the deconfined 3-flavor quark sector via a local NJL Lagrangian with bare masses $(m_u, m_d, m_s) = (5.5, 5.5, 135.7)\,\text{MeV}$, four-quark scalar coupling $G_S$, six-quark Kobayashi–Maskawa–'t Hooft determinant coupling $K$, repulsive isoscalar vector coupling $G_V$, and attractive color-antitriplet ($\bar 3_c$) flavor-antisymmetric scalar diquark coupling $H$:
$$\mathcal{L}_Q = \bar q(i\not\!\partial - \hat m + \hat\mu\gamma^0)q + G_S\sum_{a=0}^8\big[(\bar q\lambda_a q)^2 + (\bar q i\gamma_5\lambda_a q)^2\big] - K\big[\det_f\bar q(1+\gamma_5)q + \det_f\bar q(1-\gamma_5)q\big] - G_V(\bar q\gamma^\mu q)^2 + H\sum_{A,A'=2,5,7}(\bar q i\gamma_5\tau_A\lambda_{A'}C\bar q^T)(q^T C i\gamma_5\tau_A\lambda_{A'}q).$$
We adopt the 3-momentum UV cutoff $\Lambda = 631.4\,\text{MeV}$, $G_S\Lambda^2 = 1.835$, $K\Lambda^5 = 9.29$, strong diquark pairing $H/G_S = 1.15$, repulsive vector stiffness $G_V/G_S = 0.65$, and zero phenomenological bag offset $B_0 = 0$.

In the 2SC+$s$ phase ($\Delta \equiv \Delta_{ud} \ge 0$ pairing red and green $u, d$ quarks; blue $u, d$ and all three colors of $s$ quarks unpaired), color $SU(2)_{rg}$ symmetry sets $\mu_3 = 0$, leaving $\mu_8$ to enforce exact color neutrality ($n_8 = \frac{1}{\sqrt{3}}(n_r + n_g - 2 n_b) = 0$). The effective quark chemical potentials are
$$\tilde\mu_{cf} = \tilde\mu_q + Q_f \mu_Q + T_{8c}\mu_8, \qquad \tilde\mu_q = \frac{\mu_B}{3} - 2 G_V n_q, \qquad n_q = 3 n_B,$$
with $Q_u = +2/3$, $Q_d = Q_s = -1/3$, and $T_{8r} = T_{8g} = +1/\sqrt{3}$, $T_{8b} = -2/\sqrt{3}$. The dynamical quark masses obey
$$M_u = m_u - 4 G_S\sigma_u + 2 K\sigma_d\sigma_s, \qquad M_d = m_d - 4 G_S\sigma_d + 2 K\sigma_s\sigma_u, \qquad M_s = m_s - 4 G_S\sigma_s + 2 K\sigma_u\sigma_d,$$
with chiral condensates $\sigma_f = \partial\Omega_{\text{ferm}}/\partial M_f$.

For each of the two identical paired blocks $(ru, gd)$ and $(gu, rd)$ with unequal masses $(M_u, M_d)$ and mismatched chemical potentials $(\tilde\mu_{ru}, \tilde\mu_{rd})$, the exact spin-projected $4 \times 4$ Hermitian Nambu–Gorkov Bogoliubov–de Gennes (BdG) Hamiltonian at momentum $k \in [0, \Lambda]$ is
$$H_{\text{BdG}}(k) = \begin{pmatrix} M_u - \tilde\mu_{ru} & k & 0 & -\Delta \\ k & -M_u - \tilde\mu_{ru} & \Delta & 0 \\ 0 & \Delta & M_d + \tilde\mu_{rd} & k \\ -\Delta & 0 & k & -M_d + \tilde\mu_{rd} \end{pmatrix},$$
whose four real eigenvalues $\{\lambda_j(k)\}_{j=1}^4$ and orthonormal eigenvectors $\{v_j(k)\}$ yield the exact paired grand potential contribution
$$\Omega_{\text{pair}}^{\text{ferm}} = -4 \int_0^\Lambda \frac{k^2\,dk}{2\pi^2}\sum_{j=1}^4 \left[\frac{1}{2}|\lambda_j(k)| + T\ln\!\left(1 + e^{-|\lambda_j(k)|/T}\right)\right]$$
and exact Hellmann–Feynman derivatives using the smooth identity $\frac{\partial}{\partial\lambda}[\frac{1}{2}|\lambda| + T\ln(1+e^{-|\lambda|/T})] = \frac{1}{2}\tanh(\frac{\lambda}{2T})$. To avoid artificial high-$T$ cutoff truncation of the thermal tail while maintaining exact thermodynamic consistency from a single potential, the interaction switches off above $k = \Lambda$ so momenta $k > \Lambda$ contribute as vacuum-subtracted free current-mass quarks ($m_f, \Delta = 0$) independent of $(M_f, \Delta)$. Combining the five unpaired states ($bu, bd, rs, gs, bs$) and subtracting the vacuum potential $\Omega_{\text{vac}}$, the total quark grand potential is
$$\Omega_Q = \Omega_{\text{ferm}} + 2 G_S(\sigma_u^2 + \sigma_d^2 + \sigma_s^2) - 4 K\sigma_u\sigma_d\sigma_s + \frac{\Delta^2}{4 H} - G_V n_q^2 - \Omega_{\text{vac}}.$$
At each $(n_B, T, Y_e)$, we solve the self-consistent gap and neutrality equations $\partial\Omega_Q/\partial\{M_u, M_d, M_s, \Delta\} = 0$, $n_q = 3n_B$, $n_Q = n_B Y_e$, $n_8 = 0$, check $\partial^2\Omega_Q/\partial\Delta^2 > 0$ (rejecting unstable Sarma branches), and select the global minimum of $f_Q(n_B, T, Y_e) = (\Omega_Q + \mu_B n_B + \mu_Q n_B Y_e)/n_B$ between paired ($\Delta > 0$) and unpaired ($\Delta = 0$) solutions.

### 3. Thermodynamically Consistent Unified Crossover: KL-Regularized Variational Percolation

Interpolating $P(n_B, T, Y_e)$ directly breaks Maxwell relations, whereas imposing an arbitrary temperature-dependent weight $w(n_B, T)$ in $f_{\text{bar}} = (1-w)f_H + w f_Q$ yields an entropy shift $-\frac{\partial w}{\partial T}(f_Q - f_H)$ that can violate $s > 0$, $c_v > 0$, and the Third Law whenever $\partial w/\partial T > 0$ in regions where $f_Q > f_H$.

We eliminate this pathology rigorously by introducing a dynamical quark fraction $\chi \in (0,1)$ determined variationally by minimizing a KL-regularized percolation Helmholtz free energy per baryon:
$$\tilde f(n_B, T, Y_e; \chi) = (1-\chi)f_H(n_B, T, Y_e) + \chi f_Q(n_B, T, Y_e) + \Lambda_0\left[\chi\ln\frac{\chi}{w_0(n_B)} + (1-\chi)\ln\frac{1-\chi}{1-w_0(n_B)}\right],$$
where $w_0(n_B) = [1 + e^{-\xi(n_B)}]^{-1}$ with $\xi(n_B) = \Gamma_{\ln}^{-1}\ln(n_B/n_c)$ is the smooth geometric baryon-overlap percolation prior ($n_c = 4.2\,n_0$, $\Gamma_{\ln} = 0.24$) and $\Lambda_0 = 450\,\text{MeV} \sim N_c\Lambda_{\text{QCD}}$ is the per-baryon hadronization stiffness scale.

**Theorem (Exact Variational Solution and Thermal Stability)**. Setting $\partial\tilde f/\partial\chi = 0$ yields the unique global minimizer ($\partial^2\tilde f/\partial\chi^2 = \frac{\Lambda_0}{\chi(1-\chi)} > 0$):
$$\chi^*(n_B, T, Y_e) = \frac{w_0(n_B)\,e^{-f_Q/\Lambda_0}}{[1 - w_0(n_B)]\,e^{-f_H/\Lambda_0} + w_0(n_B)\,e^{-f_Q/\Lambda_0}} = \frac{1}{1 + \exp\!\big(-\xi(n_B) + (f_Q - f_H)/\Lambda_0\big)},$$
and the closed-form unified baryonic Helmholtz free energy per baryon
$$f_{\text{bar}}(n_B, T, Y_e) = f_H + \Lambda_0\Big[\ln\!\big(1 + e^{\xi(n_B)}\big) - \ln\!\big(1 + e^{\xi(n_B) - (f_Q - f_H)/\Lambda_0}\big)\Big].$$
By the envelope theorem ($\partial\tilde f/\partial\chi|_{\chi^*} = 0$), every thermodynamic observable follows analytically:
1. **Entropy and Third Law**: $s_{\text{bar}} = -(\partial f_{\text{bar}}/\partial T)_{n_B,Y_e} = (1-\chi^*)s_H + \chi^* s_Q > 0$, with $s_{\text{bar}} \to 0$ identically as $T \to 0$.
2. **Thermal Deconfinement and Specific Heat**: Differentiating $\chi^*$ gives
   $$\left(\frac{\partial\chi^*}{\partial T}\right)_{n_B,Y_e} = \frac{\chi^*(1-\chi^*)}{\Lambda_0}(s_Q - s_H), \qquad c_{v,\text{bar}} = (1-\chi^*)c_{v,H} + \chi^* c_{v,Q} + T\frac{\chi^*(1-\chi^*)}{\Lambda_0}(s_Q - s_H)^2 > 0.$$
   Thus $c_{v,\text{bar}} > 0$ is strictly guaranteed everywhere, with a positive latent-heat-like crossover enhancement, and $\chi^*$ automatically increases with $T$ wherever $s_Q > s_H$ (Second-Law thermal deconfinement).
3. **Crossover Pressure and Thermal Softening Mechanism**:
   $$P_{\text{bar}} = n_B^2\left(\frac{\partial f_{\text{bar}}}{\partial n_B}\right)_{T,Y_e} = (1-\chi^*)P_H + \chi^* P_Q + \Delta P_{\text{xover}}, \qquad \Delta P_{\text{xover}} = \frac{\Lambda_0}{\Gamma_{\ln}}\,n_B\big[w_0(n_B) - \chi^*(n_B, T, Y_e)\big].$$
   At $T = 0$, $f_Q > f_H$ implies $\chi^* < w_0$, so $\Delta P_{\text{xover}} > 0$ produces the characteristic quark-hadron crossover stiffening and non-monotonic sound-speed peak $c_s^2 > 1/3$ required to support $M_{\max} > 2.2\,M_\odot$ pulsars. At finite $T$, however, thermal excitation raises $\chi^*(T)$ toward and above $\chi^*(0)$ whenever $s_Q > s_H$, so the thermal crossover pressure shift
   $$\Delta P_{\text{th,xover}} = \frac{\Lambda_0}{\Gamma_{\ln}}\,n_B\big[\chi^*(n_B, 0, Y_e) - \chi^*(n_B, T, Y_e)\big] < 0$$
   is **negative**—an exact consequence of the Maxwell relation $(\partial P/\partial T)_{n_B,Y_e} = -n_B^2(\partial s/\partial n_B)_{T,Y_e}$ whenever liberating deconfined quark degrees of freedom increases entropy with density. In the limit $\Lambda_0 \to \infty$ (rigid density percolation $\chi^* \to w_0$), $\Delta P_{\text{xover}} \to n_B^2 w_0'(f_Q - f_H)$ and $\Delta P_{\text{th,xover}} \to n_B^2 w_0' \int_0^T (s_H - s_Q)\,dT'$.
4. **Chemical Potentials and Euler Relation**: $\mu_Q = (1-\chi^*)\mu_{Q,H} + \chi^*\mu_{Q,Q}$, $\varepsilon_{\text{bar}} = n_B(f_{\text{bar}} + T s_{\text{bar}})$, and $\mu_B = f_{\text{bar}} + P_{\text{bar}}/n_B - Y_e\mu_Q$.

Adding exact relativistic Fermi–Dirac $e^\pm$ ($m_e = 0.51099895\,\text{MeV}$) and thermal photons ($\Omega_\gamma = -P_\gamma = -\frac{\pi^2}{45}T^4$) yields the total stellar matter free energy $f_{\text{tot}}(n_B, T, Y_e) = f_{\text{bar}} + f_e + f_\gamma$. Neutrino-free $\beta$-equilibrium solves $\mu_Q + \mu_e = 0$. In the neutrino-trapped regime at fixed $Y_L = Y_e + Y_{\nu_e}$, we include exact massless Fermi–Dirac $\nu_e, \bar\nu_e$ ($n_{\nu_e} = \frac{\mu_{\nu_e}}{6\pi^2}(\mu_{\nu_e}^2 + \pi^2 T^2)$, $P_{\nu_e} = \frac{1}{24\pi^2}(\mu_{\nu_e}^4 + 2\pi^2 T^2 \mu_{\nu_e}^2 + \frac{7\pi^4}{15}T^4)$) and thermal heavy-lepton neutrinos $\nu_{\mu,\tau}, \bar\nu_{\mu,\tau}$ ($P_{\nu_x} = \frac{7\pi^2}{180}T^4$), solving $\mu_{\nu_e} = \mu_e + \mu_Q$ and $Y_e + n_{\nu_e}/n_B = Y_L$ variationally so that all Maxwell relations hold in $(n_B, T, Y_L)$ with $\mu_L = \mu_{\nu_e}$.

### 4. Relativistic Structure, Tidal Deformability, Radial $F$-Mode, and Cowling $\ell=2$ $f$-Mode

Below $n_{\text{cc}} = 0.08\,\text{fm}^{-3}$ ($0.5\,n_0$), we match continuously in $(P, \varepsilon, n_B)$ to a thermodynamically consistent two-segment piecewise-polytropic crust (outer relativistic-electron polytrope $\Gamma_{\text{out}} = 4/3$ below neutron drip $n_{\text{drip}} = 2.6 \times 10^{-4}\,\text{fm}^{-3}$, $P_{\text{drip}} = 4.9 \times 10^{-4}\,\text{MeV}\,\text{fm}^{-3}$, and inner crust polytrope up to $n_{\text{cc}}$). For hot post-merger sequences—isentropes $s \in \{1.0, 2.0, 3.0\}\,k_B$ ($\beta$-eq and trapped $Y_L = 0.30$) and a shock-heated merger profile $T_{\text{shock}}(n_B)$ peaking near $65\,\text{MeV}$ in the $2\text{–}3.5\,n_0$ shear/shock region—the thermal profile is tapered smoothly via $w_{\text{env}}(n_B) = \frac{1}{2}[1 + \tanh((n_B - 0.115)/0.030)]$ into the cool crust to avoid an unphysical dilute radiation halo, while keeping the entire supranuclear core ($n_B \ge 1.2\,n_0$) strictly at the target entropy/temperature profile. Monotonicity-preserving PCHIP interpolation on $(\ln P, \ln\varepsilon)$ eliminates spline overshoot in $c_s^2$.

In static spherical spacetime $ds^2 = -e^{2\Phi(r)}dt^2 + e^{2\Lambda(r)}dr^2 + r^2 d\Omega^2$ ($e^{-2\Lambda} = 1 - 2m/r$), we integrate the TOV equations alongside the conserved baryon rest mass $M_B = m_N \int_0^R 4\pi r^2 e^{\Lambda} n_B\,dr$ and the exact quadrupolar tidal Riccati ODE for $y(r)$ to obtain $k_2$ and $\Lambda = \frac{2}{3} k_2 C^{-5}$ ($C = M/R$). To probe collapse dynamics and kilohertz GW spectra directly, we solve two linear general-relativistic eigenvalue problems on every stellar background (for the non-barotropic shock-heated profile, we use the equilibrium-barotropic $c_s^2 = dP/d\varepsilon$):

1. **Exact General-Relativistic Radial Oscillation ($F$-mode, $\ell = 0$)**: Writing $\xi \equiv \xi_r/r$ and Lagrangian pressure perturbation $\Delta P$, the exact first-order form of the relativistic Sturm–Liouville radial pulsation equation is
   $$\frac{d\xi}{dr} = -\frac{1}{r}\left(3\xi + \frac{\Delta P}{\Gamma_1 P}\right) + \Phi'\xi,$$
   $$\frac{d(\Delta P)}{dr} = \left[\omega^2 e^{2(\Lambda-\Phi)}(\varepsilon+P)r - 4 P' - 8\pi e^{2\Lambda}(\varepsilon+P)P r + (\varepsilon+P)r(\Phi')^2\right]\xi - \left[\Phi' + 4\pi(\varepsilon+P)r e^{2\Lambda}\right]\Delta P,$$
   with $\Gamma_1 P = (\varepsilon + P)c_s^2$, center regularity $\Delta P(0) = -3\Gamma_1(0)P(0)\xi(0)$, and surface condition $\Delta P(R) = 0$. The fundamental nodeless mode obeys the exact turning-point stability theorem $\omega_0^2(n_{c,\max}) = 0$, transitioning from stable oscillations $f_F = \frac{c}{2\pi}\sqrt{\omega_0^2}$ ($n_c < n_{c,\max}$) to dynamical gravitational collapse with $e$-folding timescale $\tau_{\text{coll}} = (c\sqrt{-\omega_0^2})^{-1}$ ($n_c > n_{c,\max}$).

2. **Relativistic Cowling Quadrupolar Oscillation ($f$-mode, $\ell = 2$)**: With $\xi^r = e^{-\Lambda} r^{\ell-1}\tilde W Y_{\ell m}$ and $\delta P = (\varepsilon + P)\omega^2 e^{-2\Phi} r^\ell \tilde V Y_{\ell m}$, fluid conservation $\nabla_\mu \delta T^{\mu\nu} = 0$ in fixed background metric gives the regular system
   $$\frac{d\tilde W}{dr} = \frac{\ell+1}{r}\big(\ell e^\Lambda\tilde V - \tilde W\big) + \frac{1}{c_s^2}\big(\Phi'\tilde W - \omega^2 r e^{\Lambda-2\Phi}\tilde V\big), \qquad \frac{d\tilde V}{dr} = \frac{1}{r}\big(e^\Lambda\tilde W - \ell\tilde V\big) + 2\Phi'\tilde V,$$
   with $\tilde W(0) = \ell\tilde V(0)$ and surface condition $\omega^2 e^{-2\Phi(R)}\tilde V(R) - \frac{\Phi'(R)}{R}e^{-\Lambda(R)}\tilde W(R) = 0$. Note that the Cowling approximation neglects metric perturbations and therefore systematically overestimates absolute full-GR $f$-mode frequencies by $\sim 15\text{–}25\%$, while faithfully tracking relative frequency shifts $\Delta f_{\ell=2}$ across EoS treatments.

3. **Apples-to-Apples Hybrid Constant-$\Gamma_{\text{th}}$ Baselines**: Using the exact same cold QHC-T EoS $(P_{\text{cold}}, \varepsilon_{\text{cold}})$, we test two standard hybrid constructions for $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$:
   - **Protocol A (Matched local $\varepsilon_{\text{th}}$, mimicking GRHD merger codes)**: $\varepsilon_{\text{th}}(n_B) = \max(\varepsilon_{\text{micro}} - \varepsilon_{\text{cold}}, 0)$, $P_{\text{hyb}} = P_{\text{cold}} + (\Gamma_{\text{th}} - 1)\varepsilon_{\text{th}}$.
   - **Protocol B (Calibrated ideal-gas isentrope)**: $\varepsilon_{\text{th}}(n_B) = K_{\text{th}} n_B^{\Gamma_{\text{th}}} w_{\text{env}}(n_B)$ with $K_{\text{th}}$ calibrated to match $\varepsilon_{\text{th}}^{\text{micro}}$ at nuclear saturation $n_B = n_0$.

### 5. Quantitative Summary Tables

#### Table 1: Microscopic $\Gamma_{\text{th}}(n_B, T, Y_e=0.10)$, Quark Fraction $\chi^*$, and 2SC Gap $\Delta$ (MeV)

| $n_B / n_0$ | $\chi^*(0)$ | $\Delta(0)$ [MeV] | $M_N^*(0)$ [MeV] | $T = 20\,\text{MeV}$ | $T = 40\,\text{MeV}$ | $T = 60\,\text{MeV}$ | $T = 80\,\text{MeV}$ | $T = 100\,\text{MeV}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1.0$ | $0.00$ | $101.6$ | $642.2$ | $1.832$ ($\chi=0.00$) | $1.766$ ($\chi=0.00$) | $1.663$ ($\chi=0.00$) | $1.561$ ($\chi=0.00$) | $1.484$ ($\chi=0.00$) |
| $2.0$ | $0.04$ | $139.4$ | $466.3$ | $1.835$ ($\chi=0.04$) | $1.737$ ($\chi=0.04$) | $1.614$ ($\chi=0.04$) | $1.475$ ($\chi=0.05$) | $1.370$ ($\chi=0.06$) |
| $3.0$ | $0.17$ | $163.6$ | $361.3$ | $1.528$ ($\chi=0.17$) | $1.346$ ($\chi=0.17$) | $1.192$ ($\chi=0.18$) | $1.056$ ($\chi=0.20$) | $0.950$ ($\chi=0.24$) |
| $4.0$ | $0.38$ | $178.0$ | $296.9$ | $0.894$ ($\chi=0.38$) | $0.847$ ($\chi=0.39$) | $0.774$ ($\chi=0.41$) | $0.741$ ($\chi=0.44$) | $0.710$ ($\chi=0.49$) |
| $5.0$ | $0.60$ | $185.9$ | $254.7$ | $0.788$ ($\chi=0.60$) | $0.814$ ($\chi=0.61$) | $0.761$ ($\chi=0.62$) | $0.758$ ($\chi=0.65$) | $0.772$ ($\chi=0.69$) |
| $6.0$ | $0.75$ | $190.7$ | $225.1$ | $0.911$ ($\chi=0.75$) | $0.953$ ($\chi=0.76$) | $0.909$ ($\chi=0.77$) | $0.891$ ($\chi=0.79$) | $0.909$ ($\chi=0.82$) |
| $8.0$ | $0.90$ | $195.0$ | $186.0$ | $1.161$ ($\chi=0.90$) | $1.131$ ($\chi=0.90$) | $1.090$ ($\chi=0.91$) | $1.073$ ($\chi=0.92$) | $1.086$ ($\chi=0.93$) |

#### Table 2: Microphysical Ablation at $n_B = 4.0\,n_0, Y_e = 0.10$ and Stellar Thermal Shift ($s = 2.0$ vs. $s = 0$)

| Model Variant | $P_{\text{th}}(60\,\text{MeV})$ [$\text{MeV}\,\text{fm}^{-3}$] | $\Gamma_{\text{th}}(60\,\text{MeV})$ | $P_{\text{th}}(85\,\text{MeV})$ [$\text{MeV}\,\text{fm}^{-3}$] | $\Gamma_{\text{th}}(85\,\text{MeV})$ | $\Delta M_{\max}^{\text{th}}(s=2)$ [$M_\odot$] | $\Delta M_{B,\max}^{\text{th}}(s=2)$ [$M_\odot$] |
|---|---:|---:|---:|---:|---:|---:|
| Full QHC-T ($\Lambda_0=450$, 2SC, pions) | $-12.15$ | $0.774$ | $-36.86$ | $0.740$ | $-0.0564$ | $-0.1815$ |
| Rigid percolation ($\Lambda_0 \to \infty$) | $-15.50$ | $0.721$ | $-43.49$ | $0.688$ | $-0.0607$ | $-0.1876$ |
| Unpaired NJL ($H = 0, \Delta \equiv 0$) | $-37.14$ | $0.385$ | $-76.60$ | $0.423$ | $-0.0927$ | $-0.2347$ |
| No thermal pions | $-12.38$ | $0.768$ | $-38.91$ | $0.719$ | — | — |
| Pure hadronic RMF + pions | $+19.02$ | $1.572$ | $+36.91$ | $1.524$ | — | — |

#### Table 3: Post-Merger Remnant Collapse Thresholds and Kilohertz Modes (Microscopic QHC-T vs. Cold + Constant $\Gamma_{\text{th}}$)

| Thermal Regime & Model | $M_{\max}$ [$M_\odot$] | $M_{B,\max}$ [$M_\odot$] | $\Delta M_{\max}^{\text{mic-hyb}}$ [$M_\odot$] | $R_{2.0}$ [km] | $f_F(2.0)$ [kHz] ($\Delta f_F$) | $f_{\ell=2}(2.0)$ [kHz] ($\Delta f_{\ell=2}$) | $f_F(2.15)$ [kHz] ($\Delta f_F$) | $f_{\ell=2}(2.15)$ [kHz] ($\Delta f_{\ell=2}$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Cold QHC-T ($s=0$)** | $2.2848$ | $2.7542$ | — | $12.47$ | $2.669$ | $2.362$ | $2.301$ | $2.406$ |
| **$s=1.0$ ($\beta$-eq) Micro** | $2.2726$ | $2.7094$ | — | $12.65$ | $2.506$ | $2.330$ | $2.157$ | $2.386$ |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.75$ | $2.2998$ | $2.7513$ | $-0.0271$ | $12.68$ | $2.575$ ($-69\,\text{Hz}$) | $2.322$ ($+7\,\text{Hz}$) | $2.269$ ($-112\,\text{Hz}$) | $2.372$ ($+14\,\text{Hz}$) |
| **$s=2.0$ ($\beta$-eq) Micro** | $2.2285$ | $2.5727$ | — | $13.14$ | $2.060$ | $2.243$ | $1.737$ | $2.344$ |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.50$ | $2.2913$ | $2.6659$ | $-0.0628$ | $12.91$ | $2.383$ ($-323\,\text{Hz}$) | $2.284$ ($-40\,\text{Hz}$) | $2.125$ ($-388\,\text{Hz}$) | $2.347$ ($-3\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.75$ | $2.3454$ | $2.7479$ | $-0.1170$ | $13.41$ | $2.258$ ($-198\,\text{Hz}$) | $2.189$ ($+54\,\text{Hz}$) | $2.095$ ($-357\,\text{Hz}$) | $2.255$ ($+90\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=2.00$ | $2.4004$ | $2.8310$ | $-0.1720$ | $13.93$ | $2.133$ ($-73\,\text{Hz}$) | $2.097$ ($+147\,\text{Hz}$) | $2.021$ ($-283\,\text{Hz}$) | $2.163$ ($+182\,\text{Hz}$) |
| $\quad$ Prot B $\Gamma_{\text{th}}=1.75$ | $2.3512$ | $2.7463$ | $-0.1228$ | $13.52$ | $2.264$ ($-204\,\text{Hz}$) | $2.185$ ($+58\,\text{Hz}$) | — | $2.252$ ($+93\,\text{Hz}$) |
| **$s=2.0$ ($Y_L=0.30$) Micro** | $2.2540$ | $2.5745$ | — | $13.17$ | $2.172$ | $2.266$ | $1.885$ | $2.356$ |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.75$ | $2.3749$ | $2.7547$ | $-0.1209$ | $15.40$ | $1.938$ ($+234\,\text{Hz}$) | $2.032$ ($+234\,\text{Hz}$) | $1.885$ ($+0\,\text{Hz}$) | $2.128$ ($+228\,\text{Hz}$) |
| **$s=3.0$ ($\beta$-eq) Micro** | $2.1594$ | $2.3787$ | — | $13.94$ | $1.449$ | $2.101$ | $0.936$ | $2.348$ |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.50$ | $2.3059$ | $2.5831$ | $-0.1465$ | $13.59$ | $2.026$ ($-578\,\text{Hz}$) | $2.162$ ($-61\,\text{Hz}$) | $1.882$ ($-946\,\text{Hz}$) | $2.249$ ($+99\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.75$ | $2.4259$ | $2.7575$ | $-0.2665$ | $14.87$ | $1.798$ ($-349\,\text{Hz}$) | $1.943$ ($+158\,\text{Hz}$) | $1.708$ ($-772\,\text{Hz}$) | $2.023$ ($+325\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=2.00$ | $2.5508$ | $2.9382$ | $-0.3914$ | $16.05$ | $1.741$ ($-292\,\text{Hz}$) | $1.770$ ($+331\,\text{Hz}$) | $1.621$ ($-685\,\text{Hz}$) | $1.828$ ($+520\,\text{Hz}$) |
| **Shock ($T_{\text{pk}}\approx 65\,\text{MeV}$) Micro** | $2.1700$ | $2.3882$ | — | $13.67$ | $1.385$ | $2.150$ | $1.194$ | $2.391$ |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.50$ | $2.3070$ | $2.5703$ | $-0.1369$ | $13.55$ | $2.038$ ($-653\,\text{Hz}$) | $2.168$ ($-18\,\text{Hz}$) | $1.870$ ($-677\,\text{Hz}$) | $2.254$ ($+137\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=1.75$ | $2.4342$ | $2.7517$ | $-0.2642$ | $14.76$ | $1.953$ ($-568\,\text{Hz}$) | $1.963$ ($+188\,\text{Hz}$) | $1.813$ ($-619\,\text{Hz}$) | $2.030$ ($+361\,\text{Hz}$) |
| $\quad$ Prot A $\Gamma_{\text{th}}=2.00$ | $2.5709$ | $2.9459$ | $-0.4009$ | $15.76$ | $1.942$ ($-557\,\text{Hz}$) | $1.812$ ($+339\,\text{Hz}$) | $1.829$ ($-635\,\text{Hz}$) | $1.861$ ($+530\,\text{Hz}$) |

Notice the structural breakdown of *any* single constant-$\Gamma_{\text{th}}$ approximation: matching the hadronic mantle ($\Gamma_{\text{th}} \approx 1.75\text{–}1.85$) dramatically overestimates $M_{\max}$ (by $+0.12\text{ to }+0.27\,M_\odot$) and underestimates $f_{\ell=2}$ (by $54\text{–}361\,\text{Hz}$), whereas lowering $\Gamma_{\text{th}}$ to $1.50$ still overestimates $M_{\max}$ (by $+0.06\text{ to }+0.15\,M_\odot$) and underestimates $f_{\ell=2}$ of heavy hot remnants ($M = 2.15\,M_\odot, s = 3.0$ or shock-heated) by $99\text{–}137\,\text{Hz}$ while now *overestimating* $f_{\ell=2}$ of $2.0\,M_\odot$ remnants by $18\text{–}61\,\text{Hz}$ due to insufficient thermal expansion in the hadronic mantle.

## Verification

All numerical results and theoretical assertions are independently reproduced from first principles by `/workspace/submission/PC-003733/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; deterministic; no network access). Executing `python3 /workspace/submission/PC-003733/verify.py` exits with status `0` in `157.1 s` and checks the following assertions:

1. **Microscopic Calibration & Meson/Vacuum Checks (`[1]`)**:
   - RMF saturation exactness: $E_0/A = -16.000000\,\text{MeV}$, $P(n_0) = 3.39 \times 10^{-15}\,\text{MeV}\,\text{fm}^{-3}$, $M_N^*/M_N = 0.680000$, $K_0 = 235.0000\,\text{MeV}$, $S_0 = 31.5000\,\text{MeV}$, $L = 43.9997\,\text{MeV}$, $\lambda = +0.003463 > 0$.
   - NJL vacuum: $M_{u,\text{vac}} = 335.511\,\text{MeV}$, $M_{s,\text{vac}} = 528.070\,\text{MeV}$, $f_\pi = 93.085\,\text{MeV}$, $\partial^2\Omega/\partial\Delta^2|_{\text{vac}} = 34672.4 > 0$, Bodmer–Witten bound $\min f_Q(T=0, Y_e=0.05) = 989.96\,\text{MeV} > 930.4\,\text{MeV}$.
   - Meson condensates ($\Phi, V, b$) and s-wave $\pi^-$ condensation suppression verified ($\max |\mu_{\pi^-}^*|/m_\pi^* = 0.638 < 1$).
2. **3D Thermodynamic Audit (`[2]`)**:
   - Over all 336 points of $(n_B \in [0.5, 8.0]\,n_0 \times T \in [1, 100]\,\text{MeV} \times Y_e \in [0.05, 0.45])$: Third Law $\max |s(T=0)| = 0.00$; $\min c_v = 0.03458 > 0$; $\min (\partial P/\partial n_B)_{T,Y_e} = 25.05\,\text{MeV} > 0$; $\min (\partial(\mu_Q+\mu_e)/\partial Y_e)_{n_B,T} = 349.1\,\text{MeV} > 0$; $c_{s,\text{ad}}^2 \in [0.03017, 0.67839] \subset (0, 1)$; max Euler error $1.01 \times 10^{-9}$ ($1.37 \times 10^{-13}$ on high-precision Maxwell points).
   - All three Maxwell relations verified over 12 diverse 3D points: $\max M_1 = 1.54 \times 10^{-5}$, $\max M_2 = 6.19 \times 10^{-6}$, $\max M_3 = 1.64 \times 10^{-6}$; neutrino-trapped $(n_B, T, Y_L)$ Maxwell check at $(3.5\,n_0, 50\,\text{MeV}, Y_L=0.30)$: $M_{1,\text{trap}} = 7.36 \times 10^{-6}$, $M_{2,\text{trap}} = 1.76 \times 10^{-7}$.
3. **Thermal Microphysics, BCS Melting, Ablation & Neutrino Trapping (`[3A]`–`[3E]`)**:
   - Reproduces Table 1, Table 2, exact BCS critical temperatures ($T_c = 75.00, 90.28, 96.90\,\text{MeV}$ at $2, 4, 6\,n_0$) and positive specific-heat jumps ($+15.6\%, +88.8\%, +79.0\%$), quark Pauli unblocking ($M_u: 30.40 \to 53.63\,\text{MeV}$), thermal deconfinement shift ($n_{1/2}: 4.520 \to 4.049\,n_0$), and neutrino-trapped $Y_L \in \{0.15, 0.30\}$ shifts.
4. **GR Pulsation Benchmarks, Cold Pulsars & Post-Merger Comparisons (`[4A]`–`[4E]`)**:
   - Analytic Newtonian incompressible-sphere Cowling $\ell=2$ benchmark ($C = 10^{-4}$): $\omega_{\text{num}}^2 = 1.999372 \times 10^{-6}$ vs. exact $2 M/R^3 = 2.000000 \times 10^{-6}$ (relative error $3.14 \times 10^{-4}$).
   - Exact Chandrasekhar turning-point theorem $\omega_0^2(n_{c,\max}) = 0$ verified on **every** cold and hot sequence: $|\omega_0^2(n_{c,\max})| \le 7.3 \times 10^{-7}\,\text{km}^{-2}$ across all 6 microscopic sequences ($s = 0, 1, 2, 3$, trapped $Y_L = 0.30$, shock-heated).
   - Grid convergence checked in development ($N_{\text{core}} = 39$ vs. $69$): $\Delta M_{\max} = 9 \times 10^{-6}\,M_\odot$, $\Delta R_{1.4} = 10^{-4}\,\text{km}$, $\Delta\Lambda_{1.4} < 0.01$, $\Delta f_F(2.0) = 0.4\,\text{Hz}$, $\Delta f_{\ell=2}(2.0) = 0.04\,\text{Hz}$.
   - Reproduces Table 3, the apples-to-apples $s=2$ vs. $s=0$ thermal ablations, and the fixed-mass $M = 2.20\,M_\odot$ collapse dichotomy (`[4E]`).

## Sources

Outbound network access was disabled in this offline environment, so external papers could not be downloaded or opened. Only `/workspace/task.md` was opened directly. The two literature references listed for PC-003733 inside `/workspace/task.md` (whose full texts were not accessed offline) are:

1. `/workspace/task.md` (local problem specification file opened directly).
2. *From hadrons to quarks in neutron stars: a review*, Reports on Progress in Physics 81 (2018) 056902, 2017, <https://arxiv.org/abs/1707.04966> (listed in `/workspace/task.md` as `[posed]`, Sec. VIII; full text not accessed offline).
3. *Merger and post-merger of binary neutron stars with a quark-hadron crossover equation of state*, Phys. Rev. Lett. 129, 181101 (2022), <https://arxiv.org/abs/2203.04528> (listed in `/workspace/task.md` as `[restated as open]`, Conclusions; full text not accessed offline).

## Comparison with known results

As described in `/workspace/task.md` (citing `arXiv:1707.04966`, Sec. VIII and `arXiv:2203.04528`, Conclusions), previous quark-hadron crossover (QHC) equations of state constructed for $\ge 2\,M_\odot$ neutron stars and applied to binary neutron-star merger simulations were formulated at zero temperature in cold $\beta$-equilibrium and supplemented with ad hoc constant ideal-gas thermal indices ($\Gamma_{\text{th}}$) during merger evolution, leaving the construction of a microscopically grounded, thermodynamically consistent finite-$(n_B, T, Y_e)$ crossover EoS and the quantification of genuine thermal crossover effects on post-merger kilohertz spectra and collapse dynamics open.

Relative to that cold-crossover + constant-$\Gamma_{\text{th}}$ state of the art described in `/workspace/task.md`, this work contributes:

1. **A closed-form, thermodynamically airtight 3D $(n_B, T, Y_e)$ crossover construction** via KL-regularized variational percolation connecting finite-$T$ nonlinear RMF (+ in-medium pions) and 3-flavor 2SC NJL quark matter (with zero bag shift $B_0 = 0$), proving exact positivity of $s$ and $c_v$, the Third Law, Second-Law thermal deconfinement, and global causality/stability up to $T = 100\,\text{MeV}$ and $8\,n_0$—resolving the thermodynamic inconsistencies inherent in naive pressure or ad hoc $w(n_B, T)$ interpolations.
2. **Microphysical decomposition of the strong non-monotonicity of $\Gamma_{\text{th}}(n_B, T, Y_e)$**: Demonstrating quantitatively how $\Gamma_{\text{th}}$ drops from $1.83$ in the nucleon-effective-mass-dominated hadronic mantle ($1\text{–}2\,n_0$) down to $0.71\text{–}0.89$ ($P_{\text{th}} < 0$) across the $3.5\text{–}5.5\,n_0$ crossover before rebounding above $6\,n_0$, and isolating via controlled ablations that 2SC color superconductivity *mitigates* thermal softening (cutting negative thermal pressure by $>3\times$ at $4\,n_0, T=60\,\text{MeV}$ and reducing the $s=2$ drop in $M_{\max}$ by $39\%$), while neutrino trapping ($Y_L = 0.30$) further strengthens pairing and raises $\Gamma_{\text{th}}$ by $+0.30$ in the crossover.
3. **Quantitative prediction of opposite-sign GW mode shifts and thermal destabilization**: Showing via exact GR radial $F$-mode and Cowling $\ell=2$ $f$-mode calculations that genuine finite-$T$ crossover physics *reduces* $M_{\max}$ with heating (by $-0.056$ to $-0.125\,M_\odot$, and $M_{B,\max}$ by $-0.182$ to $-0.376\,M_\odot$), lying $-0.12$ to $-0.27\,M_\odot$ below standard constant-$\Gamma_{\text{th}} = 1.75$ supplements—causing prompt collapse of $2.20\,M_\odot$ hot remnants that constant-$\Gamma_{\text{th}}$ models falsely classify as stable—while shifting quadrupolar $f_{\ell=2}$ upward by $+54\text{ to }+361\,\text{Hz}$ and radial $f_F$ downward by $-198\text{ to }-772\,\text{Hz}$. Full 3+1D nonlinear numerical-relativity hydrodynamics simulations with our $(n_B, T, Y_e)$ table remain the natural next step to confirm these linear-pulsation and static-threshold predictions in differentially rotating merger remnants.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-008 of problems without a machine checker; reviewed by Claude Code (Claude Opus 5.5) before posting. The coordinator's trajectory is in `trace/` and `log.md`.
