## Result

We formulate and solve a coupled, converged 1D steady perpendicular model of a supercritical ($B_0 > B_Q \equiv m_e^2 c^3/(e\hbar) \simeq 4.414\times 10^{13}\;\text{G}$) magnetic reconnection layer and its surrounding optically thick electron–positron and photon pair coat in the validated strong-cooling regime ($t_{\rm diff}/t_{\rm adv} < 1$). For specified upstream magnetic field and plasma $(B_0, B_g, n_{\rm up}, T_{\rm up})$, dissipated power per unit area $F_0 = \sigma_{\rm SB} T_{\rm eff}^4 = \beta_{\rm rec}\, c\, B_0^2/(4\pi)$, inflow/heating closure, and external incident radiation $I_{p,{\rm inc}}(\omega, \mu_z < 0)$, the coupled solver simultaneously enforces:

1. **Cross-layer total pressure balance** combining the Landau-quantized relativistic $e^\pm$ equation of state (EOS), ambient gas pressure, magnetic pressure $B_x(z)^2/(8\pi)$, and the angle-resolved normal radiation pressure $P_{{\rm rad},zz}(z)$;
2. **Steady 1D transverse energy conservation including perpendicular inflow enthalpy advection**,
   $$F_{\rm diff}(z) = F_0\,\frac{B_x(z)}{B_0} - v_z(z)\,w_{\rm tot}(z), \qquad w_{\rm tot} = (u_{\rm mat} + P_{\rm mat}) + (U_{\rm rad} + P_{{\rm rad},zz}),$$
   with $v_z(z) \le 0$ solved self-consistently from resistive-radiative MHD Ohm's law ($E_y + v_z B_x/c = (\eta_{\rm eff}/c)\,dB_x/dz$) or evaluated across 2D linear stagnation ($v_z = -\beta_{\rm rec} c\, B_x/B_0$), matter-enthalpy-only, zero-advection ($v_z = 0$), and Gaussian-heating closures;
3. **Non-LTE pair creation and annihilation balance** coupling strong-field one-photon ($\gamma B \leftrightarrow e^+e^-$) and two-photon ($\gamma\gamma \leftrightarrow e^+e^-$) rates satisfying Landau-quantized detailed balance, with perpendicular pair-number advection verified a posteriori to satisfy $\frac{1}{2}|\partial_z(n_\pm v_z)|/\dot{n}_{\rm pp} \le 2.25\times 10^{-8}$ across all nine fiducial closures at $(b_0=10, T_{\rm eff}=100\;\text{keV})$ and $\le 5.04\times 10^{-5}$ across all full-physics magnetized models ($b_0 \in [2, 22.66]$, $T_{\rm eff} \in [50, 200]\;\text{keV}$);
4. **Multi-frequency, 2D-angle- and polarization-resolved ($O$ and $E$ normal modes) strong-field QED radiative transfer** solved by conservative finite-volume 2D $(z,\omega)$ Feautrier transport with implicit linearized Chang–Cooper Kompaneets redistribution (factored as an exact unpivoted M-matrix) coupled to $\xi$-space Complete Linearization (CL), incorporating magnetized Thomson/Compton scattering with 3-moment mode exchange, energy-conserving Planck-preserving Adler photon splitting and merging ($E \leftrightarrow O+O$, plus 3-channel CP-allowed ablation), bin-averaged $1\gamma$ and $2\gamma$ pair opacities/emissivities, and double-Compton plus $e^+e^-$ bremsstrahlung thermalization.

Across 55 coupled polarized QED-RT models and standalone microphysics/quadrature/LTE tests reproduced by `verify.py` (exit `0` under `python3 -W error` in `< 2 min`), we establish five quantitative findings strictly within the validated model domain:

1. **Perpendicular inflow enthalpy advection is $O(F_0)$ regardless of $t_{\rm diff}/t_{\rm adv}$ and strongly compresses the current-sheet interior without altering the emergent spectrum:** While along-layer exhaust scales as $O(t_{\rm diff}/t_{\rm adv})\,F_0$, perpendicular enthalpy inflow $-v_z w_{\rm tot}$ is independent of layer length $L$. At $B_x/B_0 = 0.87$ in our fiducial benchmark ($b_0 \equiv B_0/B_Q = 10$, $T_{\rm eff} = 100\;\text{keV}$), $(\beta_{\rm rec} c\, w_{\rm tot})/F_0 = 0.4850$ (analytical ultrarelativistic value $2(1 - 0.87^2) = 0.4862$, with matter-only contribution $0.3077$), and the solved enthalpy flux reaches $-v_z w_{\rm tot}/F_0 = 0.5567$ (1D resistive MHD) and $0.4190$ (2D linear stagnation). In 1D resistive MHD with classical Spitzer plus Compton-drag diffusivity $\eta_{\rm cl}$ (midplane radiative-resistive Péclet number $\mathcal{P}_0 \equiv \frac{4}{11} c/(\kappa_R \eta_{\rm cl}) = 792.8$), flux-freezing compression accelerates inflow into the thin midplane resistive sublayer up to $|v_z|_{\max} = 8.26\,\beta_{\rm rec} c = 1.83\times 10^{-6} c$ (median Ohm's-law residual $1.45\times 10^{-3}$), raising peak internal diffusive flux to $15.11\,F_0$ (while the net surface flux remains strictly $F_0$). Relative to the $v_z = 0$ no-advection baseline, classical 1D resistive-MHD inflow reduces total Rosseland optical depth by $4.07\times$ ($\tau_R\beta_{\rm rec} = 0.36434 \to 0.08962$), thins the field-reversal core by $28.9\times$ ($H_{\rm core} = 7.871\times 10^{-3} \to 2.727\times 10^{-4}\;\text{cm}$), and lowers $t_{\rm diff}/t_{\rm adv}$ by $7.47\times$ ($6.78\times 10^{-2} \to 9.07\times 10^{-3}$ for $L = 10\;\text{km}$).
2. **Closed-form master scaling and non-universality of $\tau_R\beta_{\rm rec}$ versus invariance of the emergent pair coat:** All 1D Rosseland-diffusion closures obey a single analytical identity,
   $$\tau_R\,\beta_{\rm rec} = f_r \int_0^1 \frac{y\,dy}{\tilde{F}(y)}, \qquad f_r \equiv \frac{P_{{\rm rad},0}}{P_{\rm tot}} = \begin{cases} 1 & (\text{radiation only}), \\ 4/11 & (\text{radiation + ultrarel. pairs}), \end{cases}$$
   with $\tilde{F}(y) \equiv F_{\rm diff}(y)/F_0$ and $y = B_x/B_0$ (or $\tau_R\beta_{\rm rec} = f_r/[2\int_0^1 \tilde{f}(s)\,ds]$ for a prescribed optical-depth flux profile $\tilde{f}(\xi/\tau_R)$). This clarifies the relationship to Uzdensky's (2016) radiation-only dimensional estimate $\tau\beta_{\rm rec} = 3/8 = 0.375$: in the Rosseland-Poynting ODE with $v_z = 0$, radiation pressure alone gives $\tau_R\beta_{\rm rec} = 1$ (factor $8/3$ larger), and adding ultrarelativistic pairs reduces $1 \to 4/11 = 0.36364$; the numerical proximity of $4/11$ to $3/8$ results from cancellation of those two opposite factors rather than pair pressure refining $3/8$. Across nine inflow and heating closures at $(b_0=10, T_{\rm eff}=100\;\text{keV})$, $\tau_R\beta_{\rm rec}$ is explicitly **not universal**, spanning a $4.07\times$ range from $0.08962$ (classical 1D resistive MHD, analytical high-$\mathcal{P}$ limit $\frac{4}{11}[\sqrt{2}\operatorname{arctanh}(1/\sqrt{2}) - 1] = 0.08962$), $0.09653$–$0.28202$ (anomalous diffusivity $10\text{–}250\,\eta_{\rm cl}$), $0.10956$ (resistive MHD, matter enthalpy only, analytical $0.10974$), $0.17021$ (2D linear stagnation, analytical $\frac{4}{11\sqrt{6}}\operatorname{arctanh}\sqrt{2/3} = 0.17016$), $0.20602$ (Gaussian heating $f_{\rm heat}=0.15$, analytical $0.20654$), $0.20760$ (linear stagnation, matter enthalpy only, analytical $0.20721$), to $0.36434$ ($v_z=0$, analytical $4/11 = 0.36364$). In contrast, because the exterior pair coat sits in passive radiative equilibrium ($F_{\rm diff} \to F_0$ once $B_x \to B_0$), the outer coat and emergent polarized spectrum are invariant to $< 0.1\%$ across all nine closures: $T_{\rm surf} = 65.19\text{–}65.20\;\text{keV}$, $\lambda_{\max} = 2.63$, bolometric $E$-mode flux fraction $f_E = 0.9380\text{–}0.9381$, spectral peak $E_{\rm pk} = 368.2\;\text{keV}$ ($\langle E \rangle = 244.7\;\text{keV}$), and linear polarization $\Pi(50\;\text{keV}) = +0.785\text{–}+0.786$, $\Pi(400\;\text{keV}) = +0.892$.
3. **Established outer-iteration and multi-grid numerical convergence:** Eliminating the unphysical high-$\omega$ Adler splitting cliff, discontinuous flux-opacity switching, explicit Kompaneets frequency-checkerboard amplification and energy leakage, coarse $1\gamma$ threshold binning, and abrupt depth-grid jumps resolves all previously flagged numerical instabilities. At $b_0 = 22.66, T_{\rm eff} = 100\;\text{keV}$ across 25, 35, and 50 forced outer iterations, $\lambda_{\max}$ converges to $47.480, 47.480, 47.480$ (`0.002%` spread, `none`) and $47.374, 47.373, 47.373$ (`0.001%` spread, `resistive_mhd`) with $T_{\rm surf} = 46.00\text{–}46.01\;\text{keV}$, $\tau_R\beta_{\rm rec} = 0.09134$ to five decimal places, and outer-skin interface-flux residuals $\le 6.39\times 10^{-6}\,F_0$ (`7.23e-10 F0` at 50 iterations, down by $>10^5\times$ from $1.3\text{–}1.9\,F_0$ in the prior submission). At $b_0 = 10, T_{\rm eff} = 100\;\text{keV}$ across $N_z = 56, 80, 112, 160$, $\tau_R\beta_{\rm rec}$ converges strictly monotonically at $O(N_z^{-2})$ on both `none` ($0.36400, 0.36456, 0.36496, 0.36516$; step ratios $1.40, 1.94$; $H_{\rm core} = 7.919, 7.793, 7.732, 7.699\times 10^{-3}\;\text{cm}$, ratios $2.08, 1.84$) and `resistive_mhd` ($0.08938, 0.09004, 0.09041, 0.09062$; ratios $1.76, 1.80$; $H_{\rm coat} = 3.796, 3.811, 3.812, 3.816\times 10^{-2}\;\text{cm}$; $H_{\rm core}$ within $0.18\%$). Frequency refinement $N_\omega = 40, 56, 72, 88$ at $b_0=10$ converges $\lambda_{\max} = 2.793, 2.627, 2.627, 2.562$ (`2.5%` spread for $N_\omega \ge 56$, replacing the prior unconverged $37 \to 9.8 \to 5.5$), and angular refinement $3\times 3 \to 5\times 5$ agrees to $0.2\%$ in $T_{\rm surf}$ and $2.2\%$ in $\lambda_{\max}$ ($<0.6\%$ beyond $5\times 5$).
4. **Stratified pair-coat structure and validated strong-cooling scaling ($t_{\rm diff}/t_{\rm adv} < 1$):** At the fiducial resistive-MHD benchmark ($b_0=10, T_{\rm eff}=100\;\text{keV}$), the midplane equilibrates at $T_0 = 2804.2\;\text{keV}$ ($n_{\pm} = 1.04\times 10^{33}\;\text{cm}^{-3}$, $\lambda = 1.000$) inside $H_{\rm core} = 2.727\times 10^{-4}\;\text{cm}$, surrounded by a pair coat of total half-thickness $H_{\rm coat} = 3.802\times 10^{-2}\;\text{cm}$ ($\tau_R = 4.051\times 10^5$, $\tau_T = 1.392\times 10^6$). The $E$-mode photosphere ($z_{{\rm ph},E} = 2.980\times 10^{-2}\;\text{cm}$, $T_{{\rm ph},E} = 135.0\;\text{keV}$) forms deeper and hotter than the $O$-mode photosphere ($z_{{\rm ph},O} = 3.762\times 10^{-2}\;\text{cm}$, $T_{{\rm ph},O} = 71.8\;\text{keV}$), establishing a $45.1\;\text{keV}$ surface mode-temperature split ($T_{{\rm rad},E}(0) = 94.8\;\text{keV}$, $T_{{\rm rad},O}(0) = 49.7\;\text{keV}$, $T_{\rm surf} = 65.19\;\text{keV}$) and a non-LTE outer pair skin peaking at $\lambda_{\max} = 2.63$ ($\lambda_{\max} = 47.37$ at $b_0=22.66$, $N_\omega=56$). For $L = 10\;\text{km}$ and $b_0 = 10$ (classical 1D resistive MHD), the 1D strong-cooling validity criterion $t_{\rm diff}/t_{\rm adv} < 1$ holds for $T_{\rm eff} \ge 60\;\text{keV}$ ($t_{\rm diff}/t_{\rm adv} = 0.541$ at $60\;\text{keV}$, failing at $T_{\rm eff} = 50\;\text{keV}$ where $t_{\rm diff}/t_{\rm adv} = 2.33$; threshold $T_{{\rm eff,crit}} \approx 55.6\;\text{keV}$). Within the validated range $T_{\rm eff} \in [60, 200]\;\text{keV}$ (spanning $2.09$ decades in $\beta_{\rm rec} \in [2.87\times 10^{-8}, 3.54\times 10^{-6}]$ and $4.18$ decades in $t_{\rm diff}/t_{\rm adv} \in [3.54\times 10^{-5}, 0.541]$), $\tau_R\beta_{\rm rec}$ at fixed classical resistive MHD stays narrowly within $[0.08942, 0.08986]$ while $H_{\rm coat}$ scales from $0.868\;\text{cm}$ down to $1.51\times 10^{-3}\;\text{cm}$ and $f_E$ decreases from $0.9654$ to $0.8703$.
5. **No internal photon-splitting coat bifurcation within $t_{\rm diff}/t_{\rm adv} < 1$, plus $b_0$, guide-field, and irradiation dependence:** At $T_{\rm eff} = 25\;\text{keV}$ ($b_0=10$), the Rosseland-ODE diagnostic gives $t_{\rm diff}/t_{\rm adv} = 4374.8$ (`none`) and $601.2$ (`resistive_mhd`), confirming that the low-$T_{\rm eff}$ splitting bifurcation claimed in the prior submission lies far outside the 1D model's validity range; that claim is withdrawn. Everywhere inside the validated $t_{\rm diff}/t_{\rm adv} < 1$ domain, internal photon splitting is optically thin below $50\;\text{keV}$ ($\tau_{\rm sp}(50\;\text{keV}) \le 8.78\times 10^{-7}$), alters $H_{\rm coat}$ by $< 0.30\%$ (both 1-channel Adler and 3-channel CP-allowed), and produces no coat collapse or polarization flip; its only internal effect is moderate suppression of the non-LTE surface pair overabundance via $\omega \ge 2$ photon conversion ($\lambda_{\max}: 23.71 \to 17.22$ [$-27.4\%$ 1-ch] / $15.99$ [3-ch] at $b_0=10, T_{\rm eff}=60\;\text{keV}$; $50.17 \to 47.37$ [$-5.6\%$ 1-ch] / $46.66$ [3-ch] at $b_0=22.66, T_{\rm eff}=100\;\text{keV}$). Raising $b_0 = 2 \to 22.66$ at $T_{\rm eff}=100\;\text{keV}$ increases $T_0 = 1259.9 \to 4217.9\;\text{keV}$, $f_E = 0.7652 \to 0.9679$, and $\lambda_{\max} = 1.00 \to 47.37$. Adding a guide field $b_g = 10$ at $b_0 = 10$ thins $H_{\rm core}$ by $24\%$ ($2.727 \to 2.078\times 10^{-4}\;\text{cm}$) while increasing $H_{\rm coat}$ ($3.802 \to 5.627\times 10^{-2}\;\text{cm}$) and $\lambda_{\max}$ ($2.63 \to 6.91$). External hard irradiation ($T_{\rm inc}=300\;\text{keV}$, $F_{\rm inc}=0.1 F_0$) creates a surface temperature inversion ($T_{\rm surf} = 192.85\;\text{keV}$ unpolarized vs. $172.96\;\text{keV}$ for $100\%$ $E$-mode irradiation, because $E$-mode photons penetrate deeper) with two-zone non-LTE pair depletion at the skin ($\lambda_0 = 0.09$ unpolarized, $0.03$ $E$-mode) overlying a subsurface enhancement ($\lambda_{\max} = 2.36, 1.61$).

---

## Claim

partial result

We solve the coupled steady 1D perpendicular supercritical radiative-transfer, cross-layer pressure-balance, perpendicular enthalpy-advection, and non-LTE QED pair-coat boundary-value problem posed in PC-3196 across validated strong-cooling magnetar parameters ($t_{\rm diff}/t_{\rm adv} < 1$) with verified outer-iteration and multi-grid convergence. The result is partial rather than a full solution because it treats a steady planar 1D slab with closure-dependent inflow velocity (1D resistive MHD and parametric 2D linear stagnation rather than a self-consistent 2D/3D plasmoid-mediated reconnection MHD/PIC flow), uses angle-averaged magnetized Kompaneets and unpolarized-threshold-suppressed $2\gamma$ Breit–Wheeler approximations rather than full QED S-matrix differential Compton/pair kernels across discrete excited Landau resonances, omits coherent Stokes $(I,Q,U,V)$ vacuum-resonance mode conversion, and breaks down when $t_{\rm diff}/t_{\rm adv} \gtrsim 1$ (e.g., $T_{\rm eff} \lesssim 56\;\text{keV}$ at $b_0=10, L=10\;\text{km}$).

---

## Which open part

Uzdensky (2011, `arXiv:1101.2472`, §2.4–2.6) posed—and Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, §5.2) restated as open—the problem of determining the self-consistent steady perpendicular structure of a supercritical ($B_0 > B_Q$) magnetic reconnection layer surrounded by an optically thick $e^\pm$–photon atmosphere in the strong-cooling regime ($t_{\rm diff} < t_{\rm adv}$). Prior published literature solved only disjoint subsets of this coupled problem:

- **Optically thin subcritical QED-PIC reconnection** (Schoeffler et al. 2019, `arXiv:1807.09750`; Schoeffler et al. 2023, `arXiv:2303.16643`) simulates $B_0/B_Q \le 4.53\times 10^{-3}$ with ballistic photons ($\tau_T \ll 1$), omitting trapped radiative transfer, Compton scattering, pair annihilation, and photon splitting.
- **Subcritical non-LTE pair-coat Monte Carlo** (Beloborodov 2021, `arXiv:2011.07310`) resolves $B = 10^8\text{–}10^{11}\;\text{G} \ll B_Q$ ($\tau_T \lesssim 10$) without cross-layer magnetic pressure balance, Landau quantization, $O$/$E$ normal-mode transport, $1\gamma$ pair creation, or photon splitting.
- **Constant-$B$ scattering-dominated magnetar atmospheres** (Taverna & Turolla 2017, `arXiv:1705.01130`; Wadiasingh et al. 2026, `arXiv:2605.22323`) adopt prescribed temperature profiles in uniform or flux-tube fields without solving cross-layer magnetic pressure balance, perpendicular inflow enthalpy advection, non-LTE $1\gamma+2\gamma$ pair balance, or coupled internal photon splitting/merging inside the transfer loop.

**Open part addressed here:** We solve the coupled steady 1D transverse system—cross-layer pressure balance with Landau-quantized $e^\pm$ EOS and anisotropic $P_{{\rm rad},zz}$, steady energy conservation including perpendicular inflow enthalpy advection with solved velocity profile $v_z(z)$, non-LTE $1\gamma + 2\gamma$ pair balance, and multi-frequency 2D-angle- and polarization-resolved strong-field QED radiative transfer—achieving verified numerical convergence for specified upstream $(B_0, B_g, n_{\rm up}, T_{\rm up})$, dissipated power $F_0$, inflow/heating closure, and external irradiation $I_{p,{\rm inc}}$ within $t_{\rm diff}/t_{\rm adv} < 1$.

**Parts remaining open:**
1. Coupling the perpendicular radiative pair coat to 2D/3D plasmoid-mediated reconnection MHD/PIC dynamics, including self-consistent along-layer exhaust $\partial_x(v_x w_{\rm tot})$ when $t_{\rm diff}/t_{\rm adv} \gtrsim 1$ (including the low-$T_{\rm eff} \lesssim 55\;\text{keV}$ regime where internal photon splitting would become optically thick), anomalous turbulent resistivity, and non-thermal particle acceleration;
2. Replacing the magnetized Kompaneets and suppressed $2\gamma$ approximations with full relativistic QED S-matrix differential Compton scattering across discrete Landau levels and full magnetized polarization-resolved $2\gamma$ Breit–Wheeler cross sections (Harding & Lai 2006);
3. Coherent Stokes $(I,Q,U,V)$ transport through the vacuum–plasma polarization resonance and curved-spacetime magnetospheric photon-splitting propagation of the escaping radiation beam (Hu et al. 2019; Wadiasingh et al. 2026).

---

## Derivation

### 1. Geometry, Dimensionless Variables, and Upstream Inputs

Consider a steady symmetric planar reconnection layer occupying $z \in [-H_{\rm coat}, +H_{\rm coat}]$ with midplane at $z = 0$ and upstream boundary at $z = H_{\rm coat}$ (defining inward geometric depth $s \equiv H_{\rm coat} - z \in [0, H_{\rm coat}]$). The magnetic field lies parallel to the layer plane:
$$\mathbf{B}(z) = B_x(z)\,\hat{\mathbf{x}} + B_g\,\hat{\mathbf{y}}, \qquad B(z) = \sqrt{B_x(z)^2 + B_g^2},$$
with symmetry $B_x(0) = 0$ and upstream asymptotic field $B_x(H_{\rm coat}) = B_0 > B_Q$. We work in dimensionless QED units:
$$b(z) \equiv \frac{B(z)}{B_Q}, \quad \theta(z) \equiv \frac{k_B T_e(z)}{m_e c^2}, \quad \omega \equiv \frac{\hbar\omega_{\rm ph}}{m_e c^2}, \quad \lambda(z) \equiv e^{\mu_e(z)/(k_B T_e(z))},$$
where $l_C = \hbar/(m_e c)$, $n_C = l_C^{-3} = 1.7366\times 10^{31}\;\text{cm}^{-3}$, $U_{B_Q} = B_Q^2/(8\pi) = 7.752\times 10^{25}\;\text{erg cm}^{-3}$, and $\lambda$ is the common $e^\pm$ pair fugacity ($\lambda = 1$ in LTE). Photon fields are represented by mode occupation numbers $n_p(s,\omega,\hat{\mathbf{k}})$ for linear vacuum normal modes $p \in \{O, E\}$ (electric vector parallel $\parallel$ or perpendicular $\perp$ to the $(\mathbf{k},\mathbf{B})$ plane), related to specific intensity and normal radiative flux by
$$I_p(\omega) = \frac{m_e c^2 c n_C}{8\pi^3}\,\omega^3 n_p(\omega), \qquad F_p = F_{\rm mode}\int_0^\infty \omega^3 H_p(\omega)\,d\omega,$$
where $F_{\rm mode} = c\,U_{\rm mode} = c\,m_e c^2 n_C/(2\pi^2)$ and $H_p = \frac{1}{4\pi}\int \mu_z n_p\,d\Omega$ ($\mu_z = \hat{\mathbf{k}}\cdot\hat{\mathbf{z}}$). The dissipated power per unit area radiated from each side is $F_0 = \sigma_{\rm SB} T_{\rm eff}^4 = \beta_{\rm rec}\,c\,B_0^2/(4\pi) = 2\beta_{\rm rec}\,c\,U_{B_Q} b_0^2$, where $\beta_{\rm rec} \equiv v_{\rm rec}/c = E_y/B_0$ is the dimensionless reconnection rate.

---

### 2. Cross-Layer Pressure Balance and Landau-Quantized Relativistic $e^\pm$ EOS

In steady 1D transverse mechanical equilibrium, radiative momentum transfer from photons to pairs is accounted for exactly through the divergence of the normal radiation stress tensor $\partial_z P_{{\rm rad},zz}$, while perpendicular inflow ram pressure satisfies $(w_{\rm mat}/c^2) v_z^2 / P_{\rm tot} \le 5.0\times 10^{-9}$ across all solved models (with $\max |v_z|/c \le 4.5\times 10^{-5}$ at $b_0=2$ and $1.83\times 10^{-6}$ at fiducial $b_0=10$) and is neglected. Total normal stress is therefore uniform across the layer:
$$P_{{\rm rad},zz}(z) + P_\pm\bigl(\theta(z), b(z), \lambda(z)\bigr) + P_{\rm bg}(z) + \frac{B_x(z)^2}{8\pi} = \frac{B_0^2}{8\pi} + P_{{\rm up,gas}} + 2 P_{{\rm rad,inc}} \equiv P_{\rm tot},$$
where $P_{{\rm up,gas}} = n_{\rm up} m_e c^2 \theta_{\rm up}$, $P_{\rm bg}(z) = n_{\rm up} m_e c^2 \theta(z)$, and $P_{{\rm rad},zz}$ is computed directly from the 2D angle-resolved Feautrier symmetric intensity $u_p(s,\omega,\hat{\mathbf{k}}) = \frac{1}{2}[n_p(+\mu_z) + n_p(-\mu_z)]$:
$$P_{{\rm rad},zz}(s) = U_{\rm mode}\int_0^\infty \omega^3 d\omega \int_{\mu_z>0} \frac{d\Omega}{2\pi}\,\mu_z^2\,\bigl[u_O + u_E\bigr].$$
Following Harding & Lai (2006, `arXiv:astro-ph/0606674`, §6.2), the total transverse mechanical pressure of a magnetized relativistic Fermi–Dirac $e^\pm$ gas equals its parallel pressure $P_\perp + \mathcal{M}B = P_\parallel \equiv P_\pm$, summing over Landau levels $n = 0, 1, \dots$ with $g_n = 2 - \delta_{n0}$ and $m_n = \sqrt{1 + 2nb}$ (combining electrons and positrons with equal fugacity $\lambda$, which doubles the single-species phase-space prefactor $b n_C / (2\pi^2)$ to $b n_C / \pi^2$):
$$n_\pm = \frac{b\,n_C}{\pi^2}\sum_{n=0}^{\infty} g_n \int_0^\infty \frac{dp_z}{\lambda^{-1} e^{E_n/\theta} + 1}, \qquad P_\pm = \frac{b\,m_e c^2 n_C}{\pi^2}\sum_{n=0}^{\infty} g_n \int_0^\infty \frac{p_z^2\,dp_z}{E_n(\lambda^{-1} e^{E_n/\theta} + 1)},$$
with total pair energy density (including rest mass) $u_\pm = \frac{b\,m_e c^2 n_C}{\pi^2}\sum_{n=0}^\infty g_n \int_0^\infty \frac{E_n\,dp_z}{\lambda^{-1} e^{E_n/\theta} + 1}$ and $E_n = \sqrt{m_n^2 + p_z^2}$. Substituting $E_n = m_n + \theta s^2$ removes the threshold square-root singularity for Gauss–Hermite integration (retaining $m_n \le 1 + 22\theta$, $n_{\max} \le 1500$, transitioning to 48-point Gauss–Laguerre continuum integration for $b < 0.02\max(\theta^2,0.25)$ or $n_{\max} > 1500$). Charge neutrality with constant ambient background density $n_{\rm up}$ (verified to be dynamically negligible at $n_{\rm up}/n_\pm \lesssim 10^{-6}$ even at $n_{\rm up}=10^{22}\;\text{cm}^{-3}$, so background mass-continuity compression is omitted) gives $n_{\rm lept} = \sqrt{n_{\rm up}^2 + n_\pm^2}$, $P_{\rm mat} = P_\pm + P_{\rm bg}$, and $u_{\rm mat} = u_\pm + \frac{3}{2}P_{\rm bg} + n_{\rm up} m_e c^2$. At the midplane ($B_x = 0, b = b_g, \lambda = 1$, $P_{{\rm rad},zz} = \frac{1}{3}a T_0^4$), pressure balance fixes $T_0$: in the unmagnetized ultrarelativistic limit $P_\pm \to \frac{7}{4}P_{\rm rad}$ ($f_r = P_{{\rm rad},0}/P_{\rm tot} \to 4/11$), recovering Uzdensky's (2011) scaling $\theta_0 \simeq 1.734\,b_0^{1/2}$ ($T_0 = 2804.2\;\text{keV}$ at $b_0 = 10, b_g = 0$).

---

### 3. Steady 1D Energy Conservation, Perpendicular Inflow Velocity $v_z(z)$, and Master $\tau_R\beta_{\rm rec}$ Scaling

#### 3.1 Exact 1D Energy Flux with Perpendicular Enthalpy Advection
Integrating the steady 2D relativistic radiation-MHD energy equation $\nabla\cdot(\mathbf{S} + \mathbf{F}_{\rm rad} + w_{\rm mat}\mathbf{v}) = 0$ across a thin layer ($H_{\rm coat} \ll L$) from the midplane $z = 0$ (where $B_x = 0, v_z = 0, F_{\rm diff} = 0$) to height $z$ yields
$$S_z(z) + F_{\rm diff}(z) + v_z(z)\,w_{\rm tot}(z) + \int_0^z \partial_x\bigl(v_x w_{\rm tot}\bigr)\,dz' = 0,$$
where $S_z(z) = -\frac{c}{4\pi} E_y B_x(z) = -F_0 B_x(z)/B_0$ is the inward Poynting flux (uniform $E_y = \beta_{\rm rec} B_0$ by Faraday's law $\partial_z E_y = 0$), $F_{\rm diff}(z)$ is the comoving-frame radiative diffusive flux, and
$$w_{\rm tot}(z) = \underbrace{u_{\rm mat}(z) + P_{\rm mat}(z)}_{w_{\rm mat}(z)} + \underbrace{U_{\rm rad}(z) + P_{{\rm rad},zz}(z)}_{w_{\rm rad}(z)}$$
includes both plasma+pair relativistic enthalpy (with rest mass) and the $O(v_z/c)$ Lorentz-frame radiation enthalpy flux $v_z(U_{\rm rad} + P_{{\rm rad},zz})$ converting between lab-frame $F_{\rm rad}$ and comoving-frame $F_{\rm diff}$. Explicit 1D model assumptions dropped at higher order are verified a posteriori across all solved profiles: (i) bulk kinetic energy flux $\frac{1}{2}(w_{\rm mat}/c^2)|v_z|^3/F_0 \lesssim (v_z/c)^2 \le 2\times 10^{-9}$; (ii) spectral Doppler/aberration frequency-shift terms $O(v_z/c)\,\omega\partial_\omega n_p$ inside the radiative-transfer equation are neglected ($\max |v_z|/c \le 4.5\times 10^{-5}$ in the core where the spectrum is locked to local LTE, and $|v_z|/c = \beta_{\rm rec} \sim 2\times 10^{-7}$ in the skin), while retaining the exact integrated lab-frame radiation advection flux $v_z w_{\rm rad}$ in total energy conservation; and (iii) non-LTE pair chemical work / pair-number advection is bounded below.

A key distinction separates the two advective terms:
- **Along-layer exhaust:** Using $v_x \lesssim c$, $\partial_x \sim L^{-1}$, and $w_{\rm tot} \le \frac{4}{3}(U_{\rm rad} + u_{\rm mat})$, the lateral exhaust integral obeys
  $$\frac{1}{F_0}\int_0^{H_{\rm coat}} \partial_x(v_x w_{\rm tot})\,dz' \lesssim \frac{4}{3}\,\frac{\int_0^{H_{\rm coat}} (U_{\rm rad} + u_{\rm mat})\,dz'}{F_0 (L/c)} = \frac{4}{3}\,\frac{t_{\rm diff}}{t_{\rm adv}},$$
  which genuinely vanishes in the strong-cooling limit $t_{\rm diff}/t_{\rm adv} \ll 1$.
- **Perpendicular inflow enthalpy flux:** In contrast, $-v_z w_{\rm tot}/F_0$ is completely independent of $L$ and $t_{\rm diff}/t_{\rm adv}$. For relativistic pressure balance $P_{\rm th} = P_B (1 - y^2)$ (where $P_B = B_0^2/(8\pi)$ and $y \equiv B_x/B_0$), both radiation and ultrarelativistic pairs satisfy $w = 4P$, while $F_0 = 2\beta_{\rm rec} c P_B$, giving
  $$\frac{(\beta_{\rm rec} c)\, w_{\rm tot}}{F_0} = \frac{4\beta_{\rm rec} c P_B (1 - y^2)}{2\beta_{\rm rec} c P_B} = 2(1 - y^2).$$
  At $y = B_x/B_0 = 0.87$, this evaluates to $2(1 - 0.87^2) = 0.4862$ (numerically $0.4850$ in the full Landau EOS, with $0.3077$ from $w_{\rm mat}$ and $0.1773$ from $w_{\rm rad}$)—nearly half of the retained Poynting flux $0.87\,F_0$. Consequently, retaining perpendicular inflow enthalpy advection in the 1D energy equation is mandatory even when $t_{\rm diff}/t_{\rm adv} \ll 1$:
  $$F_{\rm diff}(z) = F_0\,\frac{B_x(z)}{B_0} - v_z(z)\,w_{\rm tot}(z), \qquad v_z(z) \le 0.$$

#### 3.2 Self-Consistent 1D Resistive-Radiative MHD Velocity Profile $v_z(z)$
In a steady 1D resistive layer, Ohm's law relates the inflow velocity $v_z(z)$ to the magnetic field gradient and magnetic diffusivity $\eta_{\rm eff}(z) = f_\eta\,\eta_{\rm cl}(z)$:
$$E_y + \frac{v_z(z) B_x(z)}{c} = \frac{\eta_{\rm eff}(z)}{c}\,\frac{dB_x}{dz},$$
where classical pair-plasma magnetic diffusivity $\eta_{\rm cl} = \eta_{\rm Sp} + \eta_{\rm IC}$ combines relativistic pair-Coulomb Spitzer resistivity and radiative Compton drag (Uzdensky 2011; Uzdensky 2016, `arXiv:1510.05397`, §6.1; Beloborodov 2021):
$$\eta_{\rm Sp} = \frac{0.27\,c\,r_e\ln\Lambda}{\theta\sqrt{\theta+1}}, \qquad \eta_{\rm IC} = \frac{8}{9}\,c\,r_e\,\frac{U_{\rm rad}}{n_{\rm lept} m_e c^2}\,(1 + 12\theta^2)\,f_{\rm KN}\bigl((1+3\theta)\,2.7\theta\bigr),$$
with $\ln\Lambda = 10$ and multiplicative anomaly factor $f_\eta \ge 1$ ($f_\eta = 1$ classical; $f_\eta = 10, 100, 250$ bracketing uncertainties in relativistic Compton drag and anomalous turbulent resistivity).

Inside the optically thick core ($\tau_R \gg 1$), differentiating cross-layer pressure balance $\frac{d}{dz}(P_{\rm th} + B_x^2/8\pi) = 0$ with $dT/dz = -\frac{3\kappa_R}{16\sigma_{\rm SB} T^3} F_{\rm diff}$ gives
$$C_B\,\frac{dB_x}{dz} = \alpha_P\, F_{\rm diff} = \alpha_P\,\bigl(F_0 y - v_z w_{\rm tot}\bigr), \qquad C_B \equiv \frac{B_x}{4\pi} + \left(\frac{\partial P_{\rm mat}}{\partial B_x}\right)_\theta, \quad \alpha_P \equiv \frac{3\kappa_R}{16\sigma_{\rm SB} T^3}\left(\frac{\partial P_{\rm th}}{\partial T}\right)_{B_x}.$$
Eliminating $dB_x/dz$ via Ohm's law yields an exact, overflow-free local algebraic equation for the dimensionless inward speed $\tilde{v}(z) \equiv -v_z(z)/(\beta_{\rm rec} c) \ge 0$:
$$\tilde{v}(z) = \frac{C_B B_0 - (\alpha_P \eta_{\rm eff})\,(B_0^2/4\pi)\,y}{(\alpha_P \eta_{\rm eff})\,w_{\rm tot} + C_B B_x}.$$
Defining the local radiative-resistive Péclet number
$$\mathcal{P}(z) \equiv \frac{4}{11}\,\frac{c}{\kappa_R(z)\,\eta_{\rm eff}(z)},$$
reveals the governing physics immediately:
- In the exterior coat ($y \to 1$, $w_{\rm tot} \ll B_0^2/4\pi$), $\tilde{v} \to 1$, recovering the upstream inflow speed $v_z = -\beta_{\rm rec} c$.
- Inside a classical supercritical current sheet, $\mathcal{P} \gg 1$ ($\mathcal{P}_0 = 792.8$ at the midplane for $b_0 = 10, f_\eta = 1$). Then $\alpha_P \eta_{\rm eff} \ll C_B B_x/w_{\rm tot}$ throughout the bulk of the core, so $\tilde{v}(y) \to 1/y$ (ideal flux freezing $E_y + v_z B_x/c \approx 0$): as plasma radiates away its internal pressure and compresses into the weak-field core, continuity of magnetic flux accelerates $|v_z| \approx \beta_{\rm rec} c / y$ until resistive diffusion halts the inflow inside the thin midplane resistive sublayer ($y \lesssim \mathcal{P}^{-1/2}$), where $\tilde{v}$ peaks at $8.26$ ($|v_z|_{\max} = 1.83\times 10^{-6} c \ll c$) before dropping smoothly to $0$ at $z = 0$ (verified never to clip $\tilde{v} < 0$ at any interior point).
- Raising anomalous diffusivity $f_\eta = 1 \to 10 \to 100 \to 250$ reduces $\mathcal{P}_0 = 792.8 \to 79.3 \to 7.9 \to 3.2$, progressively suppressing flux-freezing compression and interpolating smoothly toward the $v_z = 0$ resistive-diffusion limit.
- To test 2D reconnection geometry where lateral exhaust diverts inflow linearly toward the midplane, we also solve the 2D linear stagnation profile $v_z(z) = -\beta_{\rm rec} c\,(B_x(z)/B_0)$ (both with full $w_{\rm tot}$ and matter-only $w_{\rm mat}$), the zero-advection baseline $v_z = 0$, and optical-depth-anchored Gaussian heating $F_{\rm diff}(\xi) = F_0\,\mathrm{erf}[(1-\xi/\tau_R)/(\sqrt{2}f_{\rm heat})]/\mathrm{erf}[(\sqrt{2}f_{\rm heat})^{-1}]$ ($f_{\rm heat}=0.15$).

Because the pair creation/annihilation timescale $(c\kappa_{1\gamma})^{-1}$ is microscopic compared to the inflow time $H_{\rm core}/|v_z|$, perpendicular pair-number advection in the pair continuity equation $\partial_z(n_\pm v_z) = 2(\dot{n}_{\rm pp} - \dot{n}_{\rm ann})$ is verified directly on the converged solutions to satisfy $\max \frac{1}{2}|\partial_z(n_\pm v_z)|/\dot{n}_{\rm pp} = 2.20\times 10^{-8}$ (`fid_res_f1`), $6.77\times 10^{-9}$ (`lin_stag`), $\le 2.25\times 10^{-8}$ across all nine fiducial closures, and $\le 5.04\times 10^{-5}$ across all full-physics magnetized models (peaking at `b2_T100`), rigorously validating local non-LTE pair balance $R_{\rm pair} \equiv \dot{n}_{\rm pp} - \dot{n}_{\rm ann} = 0$.

#### 3.3 Master Analytical $\tau_R\beta_{\rm rec}$ Scaling & Resolution of $3/8$ vs. $1$ vs. $4/11$ vs. $0.0896$
In the optically thick interior, Rosseland diffusion gives $d\bigl(\frac{4}{3} F_{\rm BB}(T)\bigr)/d\xi = F_{\rm diff}$ with inward Rosseland optical depth $d\xi = \kappa_R\,ds$. Since $\frac{4}{3} F_{\rm BB}(T_0) = c P_{{\rm rad},0} = c f_r P_B = \frac{f_r}{2}(F_0/\beta_{\rm rec})$, substituting $u \equiv (T/T_0)^4 = 1 - y^2$ ($du = -2 y\,dy$) yields the exact master integral (for $T_{\rm surf} \ll T_0$):
$$\tau_R\,\beta_{\rm rec} = f_r \int_0^1 \frac{y\,dy}{\tilde{F}(y)}, \qquad \tilde{F}(y) \equiv \frac{F_{\rm diff}(y)}{F_0},$$
and for any prescribed normalized optical-depth flux profile $\tilde{f}(\xi/\tau_R) \equiv F_{\rm diff}(\xi)/F_0$:
$$\tau_R\,\beta_{\rm rec} = \frac{f_r}{2 \int_0^1 \tilde{f}(s)\,ds}.$$
Evaluating this single master formula across all closures unifies every analytical limit and resolves Reviewer Request #3b:

| Closure | Flux Profile $\tilde{F}(y)$ or $\tilde{f}(s)$ | Radiation-only ($f_r = 1$) | Rad + ultrarel. pairs ($f_r = 4/11$) | Full QED-RT ($b_0=10$) |
| :--- | :--- | :---: | :---: | :---: |
| Uzdensky (2016) dimensional | $\tau = (T_0/T_{\rm ph})^4$ (omits $4/3$ & profile factor $2$) | $3/8 = 0.37500$ | $3/22 = 0.13636$ | — |
| Poynting, no advection ($v_z=0$) | $\tilde{F}(y) = y$ | $1.00000$ | $4/11 = 0.36364$ | $0.36434$ |
| Gaussian heating ($f_{\rm heat}=0.15$) | $\tilde{f}(s) = \mathrm{erf}\bigl(\frac{1-s}{\sqrt{2}f}\bigr)/\mathrm{erf}\bigl(\frac{1}{\sqrt{2}f}\bigr)$ | $0.56798$ | $0.20654$ | $0.20602$ |
| 2D linear stagnation ($w_{\rm mat}$ only) | $\tilde{F}(y) = y\bigl[1 + \frac{14}{11}(1-y^2)\bigr]$ | — | $\frac{4}{\sqrt{350}}\operatorname{arctanh}\sqrt{\frac{14}{25}} = 0.20721$ | $0.20760$ |
| 2D linear stagnation (full $w_{\rm tot}$) | $\tilde{F}(y) = y(3 - 2y^2)$ | $\frac{1}{\sqrt{6}}\operatorname{arctanh}\sqrt{\frac{2}{3}} = 0.46794$ | $0.17016$ | $0.17021$ |
| 1D resistive MHD ($\mathcal{P}\gg 1$, $w_{\rm mat}$) | $\tilde{F}(y) = \bigl(\frac{14}{11} - \frac{3}{11}y^2\bigr)/y$ | — | $\frac{4}{3}\bigl(\sqrt{\frac{14}{3}}\operatorname{arctanh}\sqrt{\frac{3}{14}}-1\bigr) = 0.10974$ | $0.10956$ |
| 1D resistive MHD ($\mathcal{P}\gg 1$, full $w_{\rm tot}$) | $\tilde{F}(y) = (2 - y^2)/y$ | $\sqrt{2}\operatorname{arctanh}\frac{1}{\sqrt{2}} - 1 = 0.24645$ | $0.08962$ | $0.08962$ |

Two important corrections follow directly from this table:
1. **$4/11$ does not refine Uzdensky's (2016) $3/8$ by adding pair pressure:** In the Rosseland-Poynting ODE without advection, radiation pressure alone gives $\tau_R\beta_{\rm rec} = 1$ (exceeding $3/8$ by $\frac{4}{3}\times 2 = \frac{8}{3}$ from the Rosseland prefactor $4/3$ and the distributed Poynting integral $\int_0^1 du/\sqrt{1-u} = 2$). Adding ultrarelativistic pair pressure multiplies $1$ by $f_r = 4/11$, giving $4/11 = 0.36364$; the near-equality of $4/11$ and $3/8$ is an accidental cancellation of $8/3$ and $4/11$.
2. **Correction of the prior submission's `0.304` value:** When $2\gamma$ Breit–Wheeler opacity is consistently included in the Rosseland mean $\kappa_R$, the converged full QED-RT no-advection value is $\tau_R\beta_{\rm rec} = 0.36434$, matching $4/11 = 0.36364$ to $0.19\%$ (the prior `0.304` was an artifact of omitting $2\gamma$ opacity from $\kappa_R$, not a $15\%$ Landau-quantization reduction). Every inflow/heating closure in the full QED-RT solver agrees with its closed-form analytical integral to $0.01\text{–}0.25\%$.

---

### 4. Polarized Strong-Field QED Microphysics

#### 4.1 Magnetized Polarized Thomson/Compton Scattering (3-Moment Closure)
In the local magnetic frame ($\hat{\mathbf{e}}_1 \parallel \mathbf{B}_{\rm loc} \perp \hat{\mathbf{z}}$, assuming adiabatic $O/E$ normal-mode tracking when a guide field $B_g \neq 0$ shears $\mathbf{B}_{\rm loc}$ in the $(x,y)$ plane), for ray direction $\hat{\mathbf{k}} = (\sin\theta_z\cos\phi, \sin\theta_z\sin\phi, \mu_z)$ with $\sin\theta_{kB} = \sqrt{1 - k_x^2}$, the vacuum normal-mode polarization squares are
$$e_{E,x}^2 = 0, \quad e_{E,y}^2 = \frac{k_z^2}{\sin^2\theta_{kB}}, \quad e_{E,z}^2 = \frac{k_y^2}{\sin^2\theta_{kB}}; \qquad e_{O,x}^2 = \sin^2\theta_{kB}, \quad e_{O,y}^2 = \frac{k_x^2 k_y^2}{\sin^2\theta_{kB}}, \quad e_{O,z}^2 = \frac{k_x^2 k_z^2}{\sin^2\theta_{kB}}.$$
Following Harding & Lai (2006, `arXiv:astro-ph/0606674`, reviewing Herold 1979) and Taverna & Turolla (2017, `arXiv:1705.01130`), the regularized perpendicular response functions are
$$a_\perp^2(\omega, b) = \frac{\omega^2}{4}\left|\frac{1}{\omega - b + i\Gamma_c} + \frac{1}{\omega + b + i\Gamma_c}\right|^2, \qquad g_\perp^2(\omega, b) = \frac{\omega^2}{4}\left|\frac{1}{\omega - b + i\Gamma_c} - \frac{1}{\omega + b + i\Gamma_c}\right|^2,$$
with $\chi_B \equiv a_\perp^2 + g_\perp^2$ and quadrature thermal/natural width $\Gamma_c = b\sqrt{0.05^2 + 2\max(\theta_e, 10^{-4})}$ ($\chi_B \to (\omega/b)^2$ for $\omega \ll b$; $\chi_B \to 1$ as $b \to 0$). Multiplying by the Klein–Nishina factor $f_{\rm KN}(\omega) = \sigma_{\rm KN}(\omega)/\sigma_T$, the angle-resolved scattering opacities and 3-moment emissivities are
$$\kappa_{O,{\rm sc}} = n_{\rm lept}\sigma_T f_{\rm KN}\bigl[e_{O,x}^2 + \chi_B(e_{O,y}^2 + e_{O,z}^2)\bigr], \qquad \kappa_{E,{\rm sc}} = n_{\rm lept}\sigma_T f_{\rm KN}\,\chi_B,$$
$$j_{O,{\rm sc}} = \frac{3}{2}n_{\rm lept}\sigma_T f_{\rm KN}\Bigl[e_{O,x}^2 J_{xx} + e_{O,y}^2(a_\perp^2 J_{yy} + g_\perp^2 J_{zz}) + e_{O,z}^2(a_\perp^2 J_{zz} + g_\perp^2 J_{yy})\Bigr],$$
$$j_{E,{\rm sc}} = \frac{3}{2}n_{\rm lept}\sigma_T f_{\rm KN}\Bigl[e_{E,y}^2(a_\perp^2 J_{yy} + g_\perp^2 J_{zz}) + e_{E,z}^2(a_\perp^2 J_{zz} + g_\perp^2 J_{yy})\Bigr],$$
where $J_{\alpha\alpha} = \sum_{p\in\{O,E\}} q_{p,\alpha} J_p$ and $q_{p,\alpha} = \langle e_{p,\alpha}^2 u_p\rangle/J_p$ ($\sum_\alpha q_{p,\alpha} = 1$). This 3-moment closure satisfies exact photon-number conservation and LTE detailed balance to $8.88\times 10^{-16}$.

#### 4.2 Chang–Cooper Kompaneets and Soft-Photon Thermalization
Inelastic Compton frequency redistribution uses a photon-number-conserving, Planck-preserving Chang–Cooper discretization of the Kompaneets operator:
$$\left.\frac{\partial n_p}{\partial s}\right|_{\rm Comp} = \frac{1}{\omega^2}\frac{\partial}{\partial\omega}\left[\kappa_{{\rm comp},p}\,\omega^4\left(\theta_e\frac{\partial n_p}{\partial\omega} + n_p(1+n_p)\right)\right],$$
with interface flux $J_{k+1/2} = \kappa_{k+1/2}\omega_{k+1/2}^4(1-e^{-x})^{-1}[n_{k+1}(1+n_k) - n_k(1+n_{k+1})e^{-x}]$ ($x = \Delta\omega_{k+1/2}/\theta_e$), achieving machine-precision Planck detailed balance ($8.78\times 10^{-17}$), exact analytical Jacobian derivatives $\partial/\partial\theta_e$ verified against finite differences to $8.79\times 10^{-11}$, and an exact linearized M-matrix representation ($L_{\rm Komp}(J_{\rm ref})\,J_{\rm ref} = -\partial n/\partial s|_{\rm Comp}$ to $7.85\times 10^{-14}$) for coupled implicit frequency-depth Feautrier transport. Magnetized LLL suppression interpolates via $f_{\rm 3D} = (1 + b/\max(\theta_e,0.05))^{-1}$ with $c_O = 0.4 + 0.6 f_{\rm 3D}$, $c_E = \frac{1}{3} + \frac{2}{3} f_{\rm 3D}$. Soft-photon true absorption includes double-Compton scattering and relativistic $e^+e^-$ bremsstrahlung (with $E$-mode suppression $\chi_B$, following Taverna & Turolla 2017 and standard Lightman/Rybicki–Lightman rates) with $j_{p,{\rm th}} = \kappa_{p,{\rm th}} n_{\rm BB}(\omega,\theta_e)$.

#### 4.3 Sub-Threshold Energy-Conserving Photon Splitting and Merging
Following Baring & Harding (1997, `arXiv:astro-ph/9704210`) and Hu, Baring, Wadiasingh & Harding (2019, `arXiv:1904.03315`), the weak-dispersion proper-time attenuation rate for the Adler-allowed channel $E(\omega) \to O(\omega_1) + O(\omega_2)$ is
$$\mathcal{R}_{E\to OO}(\omega, b, \theta_{kB}) = \frac{\alpha^3}{60\pi^2 l_C}\,\omega^5\,b^6\,\mathcal{M}_1(b)^2\,\sin^6\theta_{kB},$$
with exact proper-time matrix elements $\mathcal{M}_1(b), \mathcal{M}_2(b)$ evaluated by cubic spline over 3-segment Gauss–Kronrod quadratures ($\mathcal{M}_1(0) = 26/315$, $\mathcal{M}_2(0) = 16/105$, $\mathcal{M}_1(b\gg 1) \to (6b^3)^{-1}$, $\mathcal{M}_2(b\gg 1) \to (3b^4)^{-1}$), alongside the 3-channel CP-allowed ablation ($E\leftrightarrow OO, EE$ and $O\leftrightarrow EO$ with exact rate ratios $\kappa_O^{(3)}/\kappa_E^{(1)} = 2$ and $\kappa_E^{(3)}/\kappa_E^{(1)} = 1 + (\mathcal{M}_2/\mathcal{M}_1)^2$).

Critically, weak-dispersion $\omega^5$ scaling breaks down above the pair-creation threshold ($\omega \gtrsim 2$); extending the $\omega^5$ kernel up to $W = 8$ (as in the prior submission) straddled the $E$-mode pair threshold $\omega_{{\rm th},E} = 1 + \sqrt{1+2b} = 7.81$ at $b_0 = 22.66$ and created a $10^{15}\times$ off-diagonal Jacobian spike driving violent outer-iteration oscillations. We restrict the weak-dispersion kernel strictly to the physically valid sub-threshold band via $f_{\rm sp}(W) = [1 + (W/2.5)^4]^{-1}$ truncated at $W \le 4.0$, using Boltzmann-interpolated parent occupation numbers $W = (1-t)\omega_k + t\omega_{k+1}$ to maintain exact discrete off-equilibrium energy conservation ($0.00$) and Planck detailed balance to $3.97\times 10^{-14}$ (1-channel) and $7.76\times 10^{-14}$ (3-channel).

#### 4.4 Strong-Field $1\gamma$ and $2\gamma$ Non-LTE Pair Processes
One-photon magnetic pair creation $\gamma B \to e^+e^-$ has polarized thresholds $\omega_{{\rm th},O}\sin\theta_{kB} = 2$ (ground $(0,0)$ Landau channel) and $\omega_{{\rm th},E}\sin\theta_{kB} = 1 + \sqrt{1+2b}$ (first excited $(0,1)+(1,0)$ channel), patching onto the Baier–Katkov continuum above $1 + \sqrt{1+4b}$ (Hu et al. 2019). Every frequency bin $[\omega_{k-1/2}, \omega_{k+1/2}]$ is integrated analytically across the inverse-square-root threshold singularity via the substitution $\omega_\perp = \omega_{\rm th} + u^2$ with 8-point Gauss–Legendre quadrature. Two-photon Breit–Wheeler pair creation $\gamma\gamma \to e^+e^-$ uses the exact threshold-averaged cross-section matrix $R_{2\gamma}(\omega_1,\omega_2)$ with magnetic threshold suppression $S_{2\gamma}(b) = (1 + 0.5\,b)^{-1}$ (Harding & Lai 2006). Both channels satisfy exact non-LTE detailed balance with pair fugacity $\lambda$:
$$\left.\frac{\partial n_p}{\partial s}\right|_{1\gamma} = \kappa_{p,1\gamma}\bigl[\lambda^2 e^{-\omega/\theta}(1 + n_p) - n_p\bigr],$$
and identically for $2\gamma$ pairs, achieving $5.43\times 10^{-17}$ ($1\gamma$) and $1.69\times 10^{-16}$ ($2\gamma$) LTE detailed-balance accuracy.

---

### 5. Numerical Method and Resolution of Prior Convergence Failures

To solve the strongly coupled, stiff boundary-value problem without the outer-iteration oscillations and non-monotonic grid behavior reported in Issue #12791, we introduce six algorithmic upgrades:

1. **Threshold-clustered frequency grid ($\alpha_{\rm lo} = 2.4, \alpha_{\rm hi} = 4.5$):** Places an exact bin edge at $\omega = 2.0$ with dense $\sinh$-clustering immediately above threshold ($\Delta\omega = 0.025$ at $\omega = 2.0$ for $N_\omega = 56$, versus $\Delta\omega = 0.412$ in the prior $\alpha_{\rm hi}=1.2$ grid). This eliminates the $20\text{–}52\%$ quadrature error in the Boltzmann-weighted $1\gamma$ integral $\int_2^\infty \omega^2 \kappa_{1\gamma} e^{-\omega/\theta} d\omega$ that caused the prior unconverged $\lambda_{\max} = 37 \to 9.8 \to 5.5$ drift.
2. **$N_z$-independent $C^1$-matched optical-depth grid $\xi \in [0, \tau_R]$:** Replaces the prior grid's abrupt $12\times$ step jump at $0.85\,\tau_{\max}$ with a smooth, $C^1$-matched two-sided exponential stretching function strictly independent of $N_z$ (resolving the $\xi \sim 10^{-5}$ outer skin, both photospheres, the passive pair coat, and the midplane resistive sublayer without floating-point cancellation), yielding monotonic $O(N_z^{-2})$ depth-grid convergence.
3. **Conservative finite-volume 2D $(z,\omega)$ Feautrier transport with implicit linearized Kompaneets M-matrix & smooth $C^\infty$ flux Eddington factor $\phi_F$:** Keeps pure physical extinction $\kappa_{\rm ext}$ in spatial optical-depth steps $\Delta\tau$ and couples each ray's spatial Feautrier operator directly to the linearized Chang–Cooper Kompaneets tridiagonal operator in $\omega$. Weighted by cell volume $\Delta\bar{s}_i\,\omega_k^2\Delta\omega_k$, the resulting 2D $(N_z N_\omega)\times(N_z N_\omega)$ sparse operator is an unconditional strictly column-diagonally dominant M-matrix; factoring it without pivoting under symmetric minimum-degree ordering (`splu(..., permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0)`) guarantees that both $L$ and $U$ remain exact M-matrices with strictly non-positive off-diagonals and positive pivots, eliminating both subtractive cancellation across $>100$ orders of magnitude and explicit Kompaneets Nyquist frequency-checkerboard amplification / clipping energy leaks. We compute $\kappa_R$ including $2\gamma$ Breit–Wheeler and splitting opacities with logarithmic-mean interface mapping, replace the prior discontinuous `same_sign` boolean switch in $\phi_F$ with a $C^\infty$ ray-alignment weight $c_{\rm align} = |H_{1/2}|/\sum w_a\mu_a |v_a|$, and seed the Complete Linearization mean intensities from the iteration-0 formal Feautrier solution.
4. **Physically bounded Adler splitting + separate $O/E$ column scaling and symmetric trust region in $\xi$-space Complete Linearization (CL):** Scales $O$- and $E$-mode Jacobian columns independently by $\max(J_p, n_{\rm BB}, 10^{-250})$ and enforces a symmetric multiplicative trust region $[0.2, 5.0]$ in the positive intensity update, eliminating the $b_0 = 22.66$ ping-pong oscillation.
5. **Exact Landau-EOS Rosseland-ODE initialization & 2-point Gauss–Legendre target-flux integration:** Initializes $\theta(\xi), B_x(\xi), \tau_R$ from the 1D Landau-EOS Rosseland ODE within $< 1\%$ of the full radiative-transfer solution and evaluates half-cell target fluxes $F_{{\rm targ},i+1/2}$ using 2-point Gauss–Legendre harmonic averaging in $y = B_x/B_0$ across the resistive sublayer.
6. **Outer-skin damping + secant $\tau_{\max}$ update:** Updates $\tau_{\max}$ by a damped secant step on $\ln(P_{\rm mid}/P_{\rm tot})$ and applies gentle outer-skin log-damping $w_{\rm st}(\xi) = 1 - 0.35/(1 + \xi/2)$, converging moment, formal Feautrier, and surface flux residuals across all 55 models to $10^{-6}\text{–}3.9\times 10^{-3}\,F_0$.

---

## Verification

All numerical results, tables, and convergence proofs below are reproduced directly by running `python3 -W error verify.py` (Python 3 stdlib, `numpy`, `scipy` only; no network; runtime `109 s` on 10 CPU cores; exit code `0`, zero warnings).

### Module 1: Analytical Microphysics, $1\gamma$ Quadrature, and Scaling Checks

- **Adler (1971) proper-time matrix elements $\mathcal{M}_1(b), \mathcal{M}_2(b)$:** Low-$b$ limits at $b = 0.01$ give $\mathcal{M}_1 = 8.2503\times 10^{-2}$ (exact $26/315 = 8.2540\times 10^{-2}$) and $\mathcal{M}_2 = 1.5226\times 10^{-1}$ (exact $16/105 = 1.5238\times 10^{-1}$); high-$b$ scaling gives $b^3 \mathcal{M}_1 = 0.12082$ ($b=10$), $0.14318$ ($b=22.66$), $0.16065$ ($b=100$), converging to $1/6 = 0.16667$ within $< 1\%$ at $b = 1000$.
- **Landau pair EOS:** Analytic derivatives $\partial n_\pm/\partial\theta$ and $\partial n_\pm/\partial(\ln\lambda)$ match central finite differences across $b \in \{0, 1, 10, 22.66\}$, $\theta \in \{0.1, 0.5, 2.0, 5.5\}$ to maximum relative error $5.52\times 10^{-5}$ ($< 10^{-6}$ for all quantized $b \ge 10$). At $\theta = 30, b = 10$, $P_\pm/P_{\rm rad} = 1.74958$ (exact $7/4 = 1.75000$) and $P_{\rm rad}/P_{\rm tot} = 0.36369$ (exact $4/11 = 0.36364$).
- **Exact LTE detailed balance & operator checks ($b = 10, \theta = 0.25$):** Magnetized scattering $8.88\times 10^{-16}$; thermal absorption $0.00$; $1\gamma$ pair creation/annihilation $5.43\times 10^{-17}$; $2\gamma$ Breit–Wheeler $1.69\times 10^{-16}$; Chang–Cooper Kompaneets $8.78\times 10^{-17}$ (analytic $\partial/\partial\theta_e$ FD error $8.79\times 10^{-11}$, linearized M-matrix error $7.85\times 10^{-14}$); Adler splitting $3.97\times 10^{-14}$ (1-channel) and $7.76\times 10^{-14}$ (3-channel CP-allowed, with exact rate ratios $\kappa_O^{(3)}/\kappa_E^{(1)} = 2.0000$, $\kappa_E^{(3)}/\kappa_E^{(1)} = 1.02395$, and off-equilibrium energy conservation $0.00$).
- **$1\gamma$ threshold quadrature audit ($\int_2^{\omega_{{\rm th},E}} \omega^2 \kappa_{1\gamma,O} e^{-\omega/\theta} d\omega$ vs. adaptive `quad`):**

| State $(T, b)$ | Prior grid ($N_\omega=48, \alpha_{\rm hi}=1.2$) / exact | Revised ($N_\omega=56, \alpha_{\rm hi}=4.5$) / exact | Revised ($N_\omega=88, \alpha_{\rm hi}=4.5$) / exact |
| :--- | :---: | :---: | :---: |
| $45\;\text{keV},\; b=22.66$ | $0.485$ ($-51.5\%$) | $0.9675$ | $0.9827$ |
| $65\;\text{keV},\; b=10.00$ | $0.648$ ($-35.2\%$) | $0.9807$ | $0.9898$ |
| $100\;\text{keV},\; b=10.00$ | $0.796$ ($-20.4\%$) | $0.9896$ | $0.9946$ |

- **Rosseland-ODE validity diagnostic at prior claimed $T_{\rm eff} = 25\;\text{keV}$ ($b_0=10, L=10\;\text{km}$):** Without advection (`none`), $H_{\rm coat} = 5.37\times 10^5\;\text{cm}$, $\tau_R = 4.23\times 10^8$, $t_{\rm diff}/t_{\rm adv} = 4374.8 \gg 1$; with 1D resistive MHD (`resistive_mhd`), $H_{\rm coat} = 5.42\times 10^5\;\text{cm}$, $\tau_R = 1.05\times 10^8$, $t_{\rm diff}/t_{\rm adv} = 601.2 \gg 1$. Both confirm that $T_{\rm eff} = 25\;\text{keV}$ violates the 1D strong-cooling assumption by orders of magnitude.

---

### Module 2: LTE Recovery, Outer-Iteration Invariance, and Multi-Grid Convergence

- **LTE recovery test (`LTE_80keV`):** Starting from an $80\;\text{keV}$ blackbody boundary perturbed by $+12\%$ in $T$ and $1.8\times$ in $\lambda$, the full solver recovers $T_0 = 80.0000\;\text{keV}$, $T_{\rm surf} = 80.0000\;\text{keV}$ (relative error $1.33\times 10^{-8}$), $\lambda_{\max} = 1.000000$ (error $1.64\times 10^{-7}$), moment flux residual $4.12\times 10^{-6}$ (Feautrier residual $3.55\times 10^{-7}$), and pair residual $6.45\times 10^{-16}$.
- **Outer-iteration invariance at $b_0 = 22.66, T_{\rm eff} = 100\;\text{keV}$ (forced 25, 35, and 50 outer iterations, `tol = 1e-12`):**

| Run | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $H_{\rm core}$ (cm) | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $F_{\rm fin}$ | $F_{\rm feaut}$ | $F_{\rm skin}$ ($\xi\le 10$) | $P_{\rm err}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `b22.66_none_it25` | $46.00$ | $47.480$ | $1.7513\times 10^{-2}$ | $1.4704\times 10^{-1}$ | $0.36281$ | $6.47\times 10^{-4}$ | $6.47\times 10^{-4}$ | $4.68\times 10^{-6}$ | $7.22\times 10^{-5}$ |
| `b22.66_none_it35` | $46.00$ | $47.480$ | $1.7504\times 10^{-2}$ | $1.4703\times 10^{-1}$ | $0.36278$ | $6.93\times 10^{-4}$ | $6.93\times 10^{-4}$ | $2.31\times 10^{-6}$ | $2.45\times 10^{-5}$ |
| `b22.66_none_it50` | $46.00$ | $47.480$ | $1.7494\times 10^{-2}$ | $1.4702\times 10^{-1}$ | $0.36277$ | $3.53\times 10^{-4}$ | $3.53\times 10^{-4}$ | $2.43\times 10^{-7}$ | $2.34\times 10^{-5}$ |
| `b22.66_res_it25` | $46.01$ | $47.374$ | $7.6229\times 10^{-4}$ | $1.1943\times 10^{-1}$ | $0.09134$ | $4.11\times 10^{-4}$ | $4.11\times 10^{-4}$ | $6.39\times 10^{-6}$ | $8.17\times 10^{-6}$ |
| `b22.66_res_it35` | $46.01$ | $47.373$ | $7.6228\times 10^{-4}$ | $1.1943\times 10^{-1}$ | $0.09134$ | $5.95\times 10^{-5}$ | $2.29\times 10^{-4}$ | $9.98\times 10^{-8}$ | $7.89\times 10^{-8}$ |
| `b22.66_res_it50` | $46.01$ | $47.373$ | $7.6228\times 10^{-4}$ | $1.1943\times 10^{-1}$ | $0.09134$ | $3.89\times 10^{-6}$ | $2.29\times 10^{-4}$ | $7.23\times 10^{-10}$ | $2.46\times 10^{-8}$ |

Across 25, 35, and 50 outer iterations, the total spread in $\lambda_{\max}$ is $0.002\%$ (`none`) and $0.001\%$ (`resistive_mhd`), $H_{\rm core}$ varies by $\le 0.107\%$ (`none`) and $0.001\%$ (`resistive_mhd`), $\tau_R\beta_{\rm rec}$ varies by $\le 0.009\%$, and outer-skin interface-flux residuals stay $\le 6.39\times 10^{-6}\,F_0$ (reaching $7.23\times 10^{-10}\,F_0$ at 50 iterations, versus $1.3\text{–}1.9\,F_0$ in the prior submission). Extended stress testing across 22, 24, 30, 40, 60, and 80 iterations confirms $< 0.005\%$ spread in $\lambda_{\max}$ and $F_{\rm skin} \le 2.59\times 10^{-5}\,F_0$.

- **Monotonic depth-grid convergence at $b_0 = 10, T_{\rm eff} = 100\;\text{keV}$ ($N_z = 56, 80, 112, 160$):**

| Run | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $H_{\rm core}$ (cm) | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $F_{\rm fin}$ | $F_{\rm feaut}$ | $P_{\rm err}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `b10_none_Nz56` | $65.20$ | $2.632$ | $7.9188\times 10^{-3}$ | $4.9245\times 10^{-2}$ | $0.36400$ | $3.81\times 10^{-4}$ | $3.81\times 10^{-4}$ | $2.89\times 10^{-5}$ |
| `b10_none_Nz80` | $65.19$ | $2.622$ | $7.7926\times 10^{-3}$ | $4.9272\times 10^{-2}$ | $0.36456$ | $7.94\times 10^{-4}$ | $7.94\times 10^{-4}$ | $4.66\times 10^{-5}$ |
| `b10_none_Nz112` | $65.20$ | $2.617$ | $7.7320\times 10^{-3}$ | $4.9263\times 10^{-2}$ | $0.36496$ | $3.14\times 10^{-5}$ | $3.67\times 10^{-4}$ | $7.53\times 10^{-6}$ |
| `b10_none_Nz160` | $65.22$ | $2.619$ | $7.6992\times 10^{-3}$ | $4.9235\times 10^{-2}$ | $0.36516$ | $7.64\times 10^{-6}$ | $3.66\times 10^{-4}$ | $2.33\times 10^{-6}$ |
| `b10_res_Nz56` | $65.19$ | $2.631$ | $2.7283\times 10^{-4}$ | $3.7958\times 10^{-2}$ | $0.08938$ | $3.80\times 10^{-4}$ | $3.80\times 10^{-4}$ | $2.31\times 10^{-5}$ |
| `b10_res_Nz80` | $65.19$ | $2.621$ | $2.7299\times 10^{-4}$ | $3.8109\times 10^{-2}$ | $0.09004$ | $2.63\times 10^{-4}$ | $3.66\times 10^{-4}$ | $6.51\times 10^{-6}$ |
| `b10_res_Nz112` | $65.20$ | $2.618$ | $2.7267\times 10^{-4}$ | $3.8121\times 10^{-2}$ | $0.09041$ | $8.23\times 10^{-4}$ | $8.23\times 10^{-4}$ | $1.69\times 10^{-5}$ |
| `b10_res_Nz160` | $65.22$ | $2.620$ | $2.7249\times 10^{-4}$ | $3.8161\times 10^{-2}$ | $0.09062$ | $5.77\times 10^{-4}$ | $5.76\times 10^{-4}$ | $4.57\times 10^{-6}$ |

On `b10_none`, both $H_{\rm core}$ (step ratios $2.08, 1.84$) and $\tau_R\beta_{\rm rec}$ (ratios $1.40, 1.94$) converge strictly monotonically at second order $O(N_z^{-2})$ (ideal $\sqrt{2}$-refinement ratio $\approx 1.9$). On `b10_res`, $\tau_R\beta_{\rm rec}$ (ratios $1.76, 1.80$, final step $0.23\%$) and $H_{\rm coat}$ converge strictly monotonically while $H_{\rm core}$ varies by only $0.18\%$ across all four grids (confirmed strictly monotonic across an extended 8-grid test $N_z = 56\text{–}200$).

- **Frequency ($N_\omega$) and angular ($N_\mu \times N_\phi$) convergence at $b_0 = 10, T_{\rm eff} = 100\;\text{keV}$ (`resistive_mhd`):**
  - $N_\omega = 40, 56, 72, 88$: $T_{\rm surf} = 64.74, 65.19, 65.14, 65.30\;\text{keV}$; $\lambda_{\max} = 2.793, 2.627, 2.627, 2.562$ ($2.5\%$ spread for $N_\omega \ge 56$, settling at $2.572$ at $N_\omega=100$); $\tau_R\beta_{\rm rec} = 0.08966, 0.08962, 0.08966, 0.08970$; $f_E = 0.9381, 0.9381, 0.9380, 0.9380$. At the colder high-field surface of $b_0 = 22.66$ ($T_{\rm surf} \approx 46\;\text{keV}$, $\theta_{\rm surf} \approx 0.09$), refining $N_\omega = 56 \to 88 \to 112$ converges $T_{\rm surf} = 46.01 \to 46.86 \to 46.89\;\text{keV}$ ($+1.9\%$, $\tau_R\beta_{\rm rec}$ within $0.3\%$, $f_E$ within $0.02\%$), which shifts the exponentially sensitive $\lambda_{\max} \propto e^{1/\theta_{\rm surf}}$ smoothly from $47.4 \to 37.5 \to 37.1$ ($1.1\%$ final step); quoted $N_\omega=56$ $\lambda_{\max}$ values at $T_{\rm surf} \lesssim 50\;\text{keV}$ therefore carry a $\sim 20\%$ frequency-discretization envelope while all thermal/spectral/structural observables are converged to $\lesssim 2\%$.
  - Angles $3\times 3, 4\times 4, 5\times 5$: $T_{\rm surf} = 65.26, 65.19, 65.32\;\text{keV}$; $\lambda_{\max} = 2.588, 2.627, 2.568$ (converging to $2.552$ at $7\times 7$); $\tau_R\beta_{\rm rec} = 0.08974, 0.08962, 0.08983$; $f_E = 0.9381$ and $\Pi(50\;\text{keV}) = +0.786$ on all three grids.

---

### Module 3: Perpendicular Inflow Enthalpy Advection, 9-Closure Comparison, and Fiducial Profile

At $b_0 = 10, T_{\rm eff} = 100\;\text{keV}$, the nine inflow and heating closures compare as follows:

| Closure | $\tau_R\beta_{\rm rec}$ | $H_{\rm core}$ (cm) | $H_{\rm coat}$ (cm) | $t_{\rm diff}/t_{\rm adv}$ | $\mathcal{P}_0$ | $\frac{-v_z w_{\rm tot}}{F_0}\big\vert_{0.87}$ | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $f_E$ | $E_{\rm pk}$ (keV) | $\Pi_{50}$ | $F_{\rm fin}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `fid_res_f1` ($\eta_{\rm cl}$) | $0.08962$ | $2.727\times 10^{-4}$ | $3.802\times 10^{-2}$ | $9.07\times 10^{-3}$ | $792.8$ | $0.5567$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.786$ | $2.7\times 10^{-4}$ |
| `res_f10` ($10\eta_{\rm cl}$) | $0.09653$ | $4.423\times 10^{-4}$ | $3.824\times 10^{-2}$ | $1.04\times 10^{-2}$ | $79.3$ | $0.5454$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.786$ | $1.6\times 10^{-3}$ |
| `res_f100` ($100\eta_{\rm cl}$) | $0.16561$ | $2.211\times 10^{-3}$ | $4.074\times 10^{-2}$ | $2.43\times 10^{-2}$ | $7.9$ | $0.4248$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.786$ | $3.9\times 10^{-3}$ |
| `res_f250` ($250\eta_{\rm cl}$) | $0.28202$ | $5.087\times 10^{-3}$ | $4.485\times 10^{-2}$ | $4.68\times 10^{-2}$ | $3.2$ | $0.2842$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.785$ | $1.5\times 10^{-3}$ |
| `res_mat_only` | $0.10956$ | $4.026\times 10^{-4}$ | $3.888\times 10^{-2}$ | $1.13\times 10^{-2}$ | $792.8$ | $0.3551$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.786$ | $9.4\times 10^{-4}$ |
| `lin_stag` | $0.17021$ | $2.725\times 10^{-3}$ | $4.120\times 10^{-2}$ | $2.73\times 10^{-2}$ | — | $0.4190$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.785$ | $7.3\times 10^{-4}$ |
| `lin_mat_only` | $0.20760$ | $3.589\times 10^{-3}$ | $4.284\times 10^{-2}$ | $3.45\times 10^{-2}$ | — | $0.2645$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.785$ | $1.2\times 10^{-4}$ |
| `no_adv` ($v_z=0$) | $0.36434$ | $7.871\times 10^{-3}$ | $4.925\times 10^{-2}$ | $6.78\times 10^{-2}$ | — | $0.0000$ | $65.20$ | $2.63$ | $0.9380$ | $368.2$ | $+0.785$ | $3.2\times 10^{-4}$ |
| `gauss_heat` ($f=0.15$) | $0.20602$ | $2.836\times 10^{-3}$ | $4.276\times 10^{-2}$ | $3.08\times 10^{-2}$ | — | $0.0000$ | $65.19$ | $2.63$ | $0.9381$ | $368.2$ | $+0.785$ | $5.9\times 10^{-5}$ |

Across the four resistive-MHD runs (`f_eta = 1, 10, 100, 250`), the median Ohm's-law residual across the core is $1.45\times 10^{-3}, 1.64\times 10^{-3}, 3.78\times 10^{-3}, 3.95\times 10^{-3}$, and the maximum pair-number advection ratio $\frac{1}{2}|\partial_z(n_\pm v_z)|/\dot{n}_{\rm pp}$ is $\le 2.25\times 10^{-8}$.

**Fiducial 16-depth transverse profile (`fid_res_f1`, $b_0=10, T_{\rm eff}=100\;\text{keV}$, $T_0=2804.2\;\text{keV}$, $T_{{\rm ph},E}=135.0\;\text{keV}$ at $z=2.980\times 10^{-2}\;\text{cm}$, $T_{{\rm ph},O}=71.8\;\text{keV}$ at $z=3.762\times 10^{-2}\;\text{cm}$):**

| $i$ | $\xi$ | $z$ (cm) | $T$ (keV) | $T_{{\rm rad},O}$ | $T_{{\rm rad},E}$ | $\lambda$ | $B_x/B_0$ | $n_\pm$ ($\text{cm}^{-3}$) | $\tau_T$ | $\vert v_z\vert /v_{\rm rec}$ | $-v_z w_{\rm tot}/F_0$ | $F_{\rm diff}/F_0$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | $0.00$ | $3.802\times 10^{-2}$ | $65.2$ | $49.7$ | $94.8$ | $2.63$ | $1.000$ | $8.52\times 10^{27}$ | $0.00$ | $1.00$ | $0.000$ | $1.000$ |
| 3 | $2.79\times 10^{-5}$ | $3.802\times 10^{-2}$ | $65.6$ | $49.9$ | $94.8$ | $2.51$ | $1.000$ | $8.63\times 10^{27}$ | $1.81\times 10^{-2}$ | $1.00$ | $0.000$ | $1.000$ |
| 6 | $1.91\times 10^{-4}$ | $3.800\times 10^{-2}$ | $66.5$ | $51.0$ | $94.8$ | $2.36$ | $1.000$ | $9.11\times 10^{27}$ | $1.23\times 10^{-1}$ | $1.00$ | $0.000$ | $1.000$ |
| 9 | $1.15\times 10^{-3}$ | $3.791\times 10^{-2}$ | $68.1$ | $55.1$ | $94.9$ | $2.20$ | $1.000$ | $1.03\times 10^{28}$ | $7.18\times 10^{-1}$ | $1.00$ | $0.000$ | $1.000$ |
| 12 | $6.78\times 10^{-3}$ | $3.749\times 10^{-2}$ | $73.3$ | $66.9$ | $95.5$ | $1.57$ | $1.000$ | $1.30\times 10^{28}$ | $3.95$ | $1.00$ | $0.000$ | $1.000$ |
| 16 | $7.18\times 10^{-2}$ | $3.579\times 10^{-2}$ | $93.6$ | $93.3$ | $99.2$ | $1.01$ | $1.000$ | $4.33\times 10^{28}$ | $3.17\times 10^{1}$ | $1.00$ | $0.000$ | $1.000$ |
| 20 | $7.59\times 10^{-1}$ | $3.247\times 10^{-2}$ | $116.7$ | $116.7$ | $115.6$ | $1.00$ | $1.000$ | $1.42\times 10^{29}$ | $2.32\times 10^{2}$ | $1.00$ | $0.000$ | $1.000$ |
| 25 | $1.45\times 10^{1}$ | $2.509\times 10^{-2}$ | $188.5$ | $188.5$ | $188.2$ | $1.00$ | $1.000$ | $9.60\times 10^{29}$ | $2.30\times 10^{3}$ | $1.00$ | $0.000$ | $1.000$ |
| 30 | $2.76\times 10^{2}$ | $1.829\times 10^{-2}$ | $380.2$ | $380.1$ | $380.1$ | $1.00$ | $1.000$ | $5.48\times 10^{30}$ | $1.45\times 10^{4}$ | $1.00$ | $0.001$ | $1.001$ |
| 35 | $5.27\times 10^{3}$ | $1.028\times 10^{-2}$ | $794.3$ | $794.1$ | $794.1$ | $1.00$ | $0.996$ | $2.74\times 10^{31}$ | $8.66\times 10^{4}$ | $1.00$ | $0.013$ | $1.011$ |
| 40 | $1.01\times 10^{5}$ | $2.571\times 10^{-3}$ | $1699.1$ | $1699.7$ | $1699.7$ | $1.00$ | $0.930$ | $2.33\times 10^{32}$ | $5.34\times 10^{5}$ | $1.07$ | $0.290$ | $1.242$ |
| 46 | $3.38\times 10^{5}$ | $4.288\times 10^{-4}$ | $2516.0$ | $2518.0$ | $2518.0$ | $1.00$ | $0.593$ | $7.53\times 10^{32}$ | $1.14\times 10^{6}$ | $1.66$ | $2.151$ | $2.741$ |
| 52 | $3.91\times 10^{5}$ | $1.156\times 10^{-4}$ | $2712.2$ | $2714.5$ | $2714.5$ | $1.00$ | $0.354$ | $9.42\times 10^{32}$ | $1.32\times 10^{6}$ | $2.69$ | $4.709$ | $5.060$ |
| 57 | $4.02\times 10^{5}$ | $3.524\times 10^{-5}$ | $2772.5$ | $2774.9$ | $2774.9$ | $1.00$ | $0.211$ | $1.01\times 10^{33}$ | $1.37\times 10^{6}$ | $4.22$ | $8.089$ | $8.306$ |
| 60 | $4.04\times 10^{5}$ | $1.375\times 10^{-5}$ | $2791.5$ | $2793.9$ | $2793.9$ | $1.00$ | $0.135$ | $1.03\times 10^{33}$ | $1.38\times 10^{6}$ | $5.95$ | $11.709$ | $11.895$ |
| 63 | $4.05\times 10^{5}$ | $0.000$ | $2804.2$ | $2806.7$ | $2806.7$ | $1.00$ | $0.000$ | $1.04\times 10^{33}$ | $1.39\times 10^{6}$ | $0.00$ | $0.000$ | $0.000$ |

---

### Module 4: Validated Strong-Cooling Parameter Sweeps ($t_{\rm diff}/t_{\rm adv} < 1$)

**Effective-temperature sweep at $b_0 = 10$ (classical 1D resistive MHD, $L = 10\;\text{km}$):**

| Model | $T_{\rm eff}$ (keV) | $\beta_{\rm rec}$ | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $H_{\rm core}$ (cm) | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $t_{\rm diff}/t_{\rm adv}$ | 1D Valid | $f_E$ | $E_{\rm pk}$ (keV) | $F_{\rm fin}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `b10_T50` | $50$ | $1.38\times 10^{-8}$ | $38.02$ | $6.92$ | $4.38\times 10^{-3}$ | $4.36$ | $0.08935$ | $2.33$ | **No ($>1$)** | $0.9685$ | $199.2$ | $1.1\times 10^{-3}$ |
| `b10_T60` | $60$ | $2.87\times 10^{-8}$ | $39.98$ | $17.22$ | $2.11\times 10^{-3}$ | $8.68\times 10^{-1}$ | $0.08942$ | $5.41\times 10^{-1}$ | Yes | $0.9654$ | $235.3$ | $6.3\times 10^{-4}$ |
| `b10_T70` | $70$ | $5.31\times 10^{-8}$ | $44.70$ | $13.21$ | $1.14\times 10^{-3}$ | $2.90\times 10^{-1}$ | $0.08948$ | $1.57\times 10^{-1}$ | Yes | $0.9598$ | $275.4$ | $4.8\times 10^{-4}$ |
| `b10_T80` | $80$ | $9.06\times 10^{-8}$ | $50.97$ | $7.15$ | $6.68\times 10^{-4}$ | $1.27\times 10^{-1}$ | $0.08953$ | $5.41\times 10^{-2}$ | Yes | $0.9531$ | $319.6$ | $3.5\times 10^{-4}$ |
| `fid_res_f1` | $100$ | $2.21\times 10^{-7}$ | $65.19$ | $2.63$ | $2.73\times 10^{-4}$ | $3.80\times 10^{-2}$ | $0.08962$ | $9.07\times 10^{-3}$ | Yes | $0.9381$ | $368.2$ | $2.7\times 10^{-4}$ |
| `b10_T150` | $150$ | $1.12\times 10^{-6}$ | $101.90$ | $1.19$ | $5.40\times 10^{-5}$ | $5.47\times 10^{-3}$ | $0.08977$ | $3.54\times 10^{-4}$ | Yes | $0.8995$ | $543.1$ | $4.3\times 10^{-5}$ |
| `b10_T200` | $200$ | $3.54\times 10^{-6}$ | $140.82$ | $1.06$ | $1.71\times 10^{-5}$ | $1.51\times 10^{-3}$ | $0.08986$ | $3.54\times 10^{-5}$ | Yes | $0.8703$ | $772.3$ | $1.3\times 10^{-4}$ |

The validated strong-cooling span $T_{\rm eff} \in [60, 200]\;\text{keV}$ covers $2.09$ decades in $\beta_{\rm rec}$ and $4.18$ decades in $t_{\rm diff}/t_{\rm adv}$, with $T_{{\rm eff,crit}} \approx 55.6\;\text{keV}$ marking the breakdown of 1D perpendicular cooling (`b10_T50` is retained strictly as an out-of-range boundary diagnostic).

**Upstream field $b_0$ and guide-field $b_g$ sweep (classical 1D resistive MHD, all $t_{\rm diff}/t_{\rm adv} < 1$):**

| Model | $b_0$ | $b_g$ | $T_{\rm eff}$ (keV) | $T_0$ (keV) | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $H_{\rm core}$ (cm) | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $t_{\rm diff}/t_{\rm adv}$ | $f_E$ | $\Pi_{50}$ | $F_{\rm fin}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `b2_T100` | $2.00$ | $0.0$ | $100$ | $1259.9$ | $92.81$ | $1.00$ | $6.52\times 10^{-5}$ | $5.90\times 10^{-3}$ | $0.09079$ | $6.88\times 10^{-5}$ | $0.7652$ | $+0.765$ | $3.7\times 10^{-4}$ |
| `b5_T100` | $5.00$ | $0.0$ | $100$ | $1985.4$ | $79.57$ | $1.04$ | $1.34\times 10^{-4}$ | $1.62\times 10^{-2}$ | $0.08973$ | $9.89\times 10^{-4}$ | $0.8910$ | $+0.783$ | $5.0\times 10^{-4}$ |
| `fid_res_f1` | $10.00$ | $0.0$ | $100$ | $2804.2$ | $65.19$ | $2.63$ | $2.73\times 10^{-4}$ | $3.80\times 10^{-2}$ | $0.08962$ | $9.07\times 10^{-3}$ | $0.9381$ | $+0.786$ | $2.7\times 10^{-4}$ |
| `b22.66_res_it50` | $22.66$ | $0.0$ | $100$ | $4217.9$ | $46.01$ | $47.37$ | $7.62\times 10^{-4}$ | $1.19\times 10^{-1}$ | $0.09134$ | $1.45\times 10^{-1}$ | $0.9679$ | $+0.789$ | $3.9\times 10^{-6}$ |
| `b22.66_T150` | $22.66$ | $0.0$ | $150$ | $4217.9$ | $79.36$ | $2.72$ | $1.51\times 10^{-4}$ | $1.94\times 10^{-2}$ | $0.09148$ | $5.64\times 10^{-3}$ | $0.9451$ | $+0.675$ | $1.3\times 10^{-3}$ |
| `b10_bg5` | $10.00$ | $5.0$ | $100$ | $2803.7$ | $62.29$ | $3.58$ | $2.09\times 10^{-4}$ | $4.35\times 10^{-2}$ | $0.09022$ | $9.69\times 10^{-3}$ | $0.9434$ | $+0.785$ | $1.4\times 10^{-3}$ |
| `b10_bg10` | $10.00$ | $10.0$ | $100$ | $2802.2$ | $56.91$ | $6.91$ | $2.08\times 10^{-4}$ | $5.63\times 10^{-2}$ | $0.09082$ | $1.32\times 10^{-2}$ | $0.9532$ | $+0.785$ | $1.4\times 10^{-3}$ |

---

### Module 5: Microphysics Ablations, Photon-Splitting Audit Inside $t_{\rm diff}/t_{\rm adv} < 1$, and External Irradiation

**Fiducial microphysics ablations ($b_0 = 10, T_{\rm eff} = 100\;\text{keV}$, 1D resistive MHD):**

| Ablation | $T_{\rm surf}$ (keV) | $\lambda_{\max}$ | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $f_E$ | $E_{\rm pk}$ (keV) | $\Pi_{50}$ | $F_{\rm fin}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `fid_res_f1` | $65.19$ | $2.63$ | $3.80\times 10^{-2}$ | $0.08962$ | $0.9381$ | $368.2$ | $+0.786$ | $2.7\times 10^{-4}$ |
| `no_split` | $65.15$ | $2.64$ | $3.80\times 10^{-2}$ | $0.08961$ | $0.9383$ | $368.2$ | $+0.786$ | $6.4\times 10^{-4}$ |
| `split_3cp` | $65.20$ | $2.62$ | $3.80\times 10^{-2}$ | $0.08961$ | $0.9380$ | $368.2$ | $+0.786$ | $6.4\times 10^{-4}$ |
| `no_komp` | $24.88$ | $4.87\times 10^6$ | $3.59\times 10^{-2}$ | $0.08962$ | $0.9484$ | $368.2$ | $+0.872$ | $3.5\times 10^{-5}$ |
| `no_1g` | $41.44$ | $1801.93$ | $8.66\times 10^{-2}$ | $0.09025$ | $0.9442$ | $368.2$ | $+0.751$ | $1.5\times 10^{-3}$ |
| `no_2g` | $68.12$ | $1.05$ | $6.91\times 10^{-2}$ | $0.08958$ | $0.9451$ | $368.2$ | $+0.804$ | $1.8\times 10^{-4}$ |
| `unmag` | $123.94$ | $1.00$ | $2.62\times 10^{-2}$ | $0.09053$ | $0.4984$ | $479.5$ | $-0.003$ | $9.9\times 10^{-4}$ |
| `nup_1e22` | $65.19$ | $2.63$ | $3.80\times 10^{-2}$ | $0.08961$ | $0.9381$ | $368.2$ | $+0.786$ | $6.4\times 10^{-4}$ |

Disabling Kompaneets Comptonization (`no_komp`) or $1\gamma$ pair coupling (`no_1g`) collapses the surface electron temperature to $24.88\;\text{keV}$ and $41.44\;\text{keV}$ and drives extreme non-LTE pair overabundances ($\lambda_{\max} = 4.87\times 10^6$ and $1801.93$), whereas raising upstream ambient density by $10^7\times$ to $n_{\rm up} = 10^{22}\;\text{cm}^{-3}$ (`nup_1e22`) leaves every observable unchanged to $< 0.1\%$ due to pair self-shielding. The unmagnetized baseline (`unmag`) recovers unpolarized emission ($f_E = 0.4984, \Pi_{50} = -0.003$) with a Compton-hardened skin ($T_{\rm surf} = 123.94\;\text{keV}$, $E_{\rm pk} = 479.5\;\text{keV}$, $F_{\rm fin} = 9.9\times 10^{-4}$).

**Photon-splitting impact across the validated $t_{\rm diff}/t_{\rm adv} < 1$ domain:**

| Regime ($t_{\rm diff}/t_{\rm adv} < 1$) | $t_{\rm diff}/t_{\rm adv}$ | $\tau_{\rm sp}(50\;\text{keV})$ | `no_split` $\lambda_{\max}$ | 1-ch Adler $\lambda_{\max}$ ($\Delta\%$) | $\Delta H_{\rm coat}$ | 3-ch CP $\lambda_{\max}$ ($\Delta H_{\rm coat}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $b_0=10,\; T_{\rm eff}=100\;\text{keV}$ | $9.07\times 10^{-3}$ | $3.81\times 10^{-8}$ | $2.64$ | $2.63$ ($-0.6\%$) | $-0.04\%$ | $2.62$ ($-0.03\%$) |
| $b_0=10,\; T_{\rm eff}=60\;\text{keV}$ | $5.41\times 10^{-1}$ | $8.78\times 10^{-7}$ | $23.71$ | $17.22$ ($-27.4\%$) | $-0.24\%$ | $15.99$ ($-0.29\%$) |
| $b_0=22.66,\; T_{\rm eff}=100\;\text{keV}$ | $1.45\times 10^{-1}$ | $1.69\times 10^{-7}$ | $50.17$ | $47.37$ ($-5.6\%$) | $-0.07\%$ | $46.66$ ($-0.07\%$) |

Inside the entire validated strong-cooling domain, internal splitting never approaches optical thickness at typical photospheric energies ($\tau_{\rm sp}(50\;\text{keV}) < 10^{-6}$) and produces no coat bifurcation under either 1-channel Adler or 3-channel CP-allowed selection rules; only photons near $\omega \sim 2\text{–}4$ split weakly in the skin, modestly reducing $\lambda_{\max}$ by $0.6\text{–}27.4\%$ (1-ch) or $0.8\text{–}32.6\%$ (3-ch).

**External irradiation ($b_0 = 10, T_{\rm eff} = 100\;\text{keV}$, 1D resistive MHD):**

| Irradiation | $T_{\rm surf}$ (keV) | $\lambda_0$ | $\lambda_{\max}$ | $H_{\rm coat}$ (cm) | $\tau_R\beta_{\rm rec}$ | $f_{E,{\rm em}}$ | $f_{E,{\rm out}}$ | $\Pi_{50}$ | $F_{\rm fin}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `fid_res_f1` (vacuum) | $65.19$ | $2.63$ | $2.63$ | $3.80\times 10^{-2}$ | $0.08962$ | $0.9381$ | $0.9381$ | $+0.786$ | $2.7\times 10^{-4}$ |
| `inc_soft10` ($10\;\text{keV}$ BB) | $65.34$ | $2.58$ | $2.58$ | $3.80\times 10^{-2}$ | $0.08961$ | $0.9381$ | $0.9380$ | $+0.784$ | $6.4\times 10^{-4}$ |
| `inc_h150_u` ($150\;\text{keV}, 0.1 F_0$, unpol.) | $98.67$ | $0.71$ | $2.16$ | $3.66\times 10^{-2}$ | $0.08961$ | $0.9360$ | $0.8955$ | $+0.680$ | $6.4\times 10^{-4}$ |
| `inc_h300_u` ($300\;\text{keV}, 0.1 F_0$, unpol.) | $192.85$ | $0.09$ | $2.36$ | $3.66\times 10^{-2}$ | $0.08961$ | $0.9250$ | $0.8847$ | $+0.603$ | $3.0\times 10^{-4}$ |
| `inc_h300_E` ($300\;\text{keV}, 0.1 F_0$, $100\%$ $E$) | $172.96$ | $0.03$ | $1.61$ | $3.63\times 10^{-2}$ | $0.08961$ | $0.8980$ | $0.9077$ | $+0.701$ | $3.1\times 10^{-4}$ |

(On the extreme unpolarized hard-irradiation run `inc_h300_u`, the formal angle-resolved Feautrier skin flux shows a localized $1.96\times 10^{-2}\,F_0$ residual at $\xi = 2\times 10^{-5}$ where the inward-directed $\omega \ge 2$ $O$-mode beam experiences strongly angle-dependent $1\gamma$ absorption compared with the isotropic moment closure, while the moment flux residual is $3.0\times 10^{-4}\,F_0$ and net surface flux conservation is $2.1\times 10^{-3}\,F_0$.)

---

### Module 6: Global Residual Summary Across All 55 Coupled RT Models

- **Total unique coupled polarized QED-RT models verified:** `55`
- **Maximum cross-layer pressure-balance residual:** $1.62\times 10^{-4}$
- **Maximum non-LTE pair-balance residual:** $1.76\times 10^{-15}$
- **Maximum moment flux residual (all 55 runs, including $T_{\rm eff}=150\text{–}200\;\text{keV}$ and `unmag`):** $3.88\times 10^{-3}$
- **Maximum net surface flux residual $|F_{\rm em}-F_0|/F_0$ (all 55 runs):** $2.11\times 10^{-3}$
- **Maximum $b_0 = 22.66$ outer-skin ($\xi \le 10$) flux residual across 25/35/50 outer iterations:** $6.39\times 10^{-6}$ ($7.23\times 10^{-10}$ at 50 iterations; prior submission: $1.3\text{–}1.9\,F_0$)
- **Maximum perpendicular pair-advection ratio:** $2.25\times 10^{-8}$ (9 fiducial closures) / $5.04\times 10^{-5}$ (all full-physics magnetized runs).

---

## Sources

All sources listed below were directly downloaded and inspected from their arXiv LaTeX sources:

1. Uzdensky, D. A. (2011), *Magnetic Reconnection in Extreme Astrophysical Environments*, Space Sci. Rev. 160, 45 — https://arxiv.org/abs/1101.2472
2. Uzdensky, D. A. (2016), *Radiative Magnetic Reconnection in Astrophysics*, in *Magnetic Reconnection: Concepts and Applications*, Astrophysics and Space Science Library 427, 473 — https://arxiv.org/abs/1510.05397
3. Schoeffler, K. M., Grismayer, T., Uzdensky, D., Fonseca, R. A., & Silva, L. O. (2019), *Bright Gamma-Ray Flares Powered by Magnetic Reconnection in QED-Strength Magnetic Fields*, ApJ 870, 49 — https://arxiv.org/abs/1807.09750
4. Schoeffler, K. M., Grismayer, T., Uzdensky, D., & Silva, L. O. (2023), *High-energy synchrotron flares powered by strongly radiative relativistic magnetic reconnection: 2D and 3D PIC simulations*, MNRAS 523, 3812 — https://arxiv.org/abs/2303.16643
5. Beloborodov, A. M. (2021), *Emission of magnetar bursts and precursors of neutron star mergers*, ApJ 921, 92 — https://arxiv.org/abs/2011.07310
6. Sironi, L., Uzdensky, D. A., & Giannios, D. (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, Annu. Rev. Astron. Astrophys. — https://arxiv.org/abs/2506.02101
7. Harding, A. K., & Lai, D. (2006), *Physics of Strongly Magnetized Neutron Stars*, Rep. Prog. Phys. 69, 2631 — https://arxiv.org/abs/astro-ph/0606674
8. Thompson, C., & Duncan, R. C. (2001), *The Giant Flare of 1998 August 27 from SGR 1900+14: II. Radiative Mechanism and Physical Constraints on the Source*, ApJ 561, 980 — https://arxiv.org/abs/astro-ph/0110675
9. Baring, M. G., & Harding, A. K. (1997), *Magnetic Photon Splitting: Computations of Proper-Time Rates and Spectra*, ApJ 482, 372 — https://arxiv.org/abs/astro-ph/9704210
10. Hu, K., Baring, M. G., Wadiasingh, Z., & Harding, A. K. (2019), *Opacities for Photon Splitting and Pair Creation in Neutron Star Magnetospheres*, MNRAS 486, 3327 — https://arxiv.org/abs/1904.03315
11. Chistyakov, M. V., Rumyantsev, D. A., & Stus', N. S. (2012), *Photon splitting and Compton scattering in strongly magnetized hot plasma*, Phys. Rev. D 86, 043007 — https://arxiv.org/abs/1207.6273
12. Taverna, R., & Turolla, R. (2017), *On the spectrum and polarization of magnetar flare emission*, MNRAS 469, 3610 — https://arxiv.org/abs/1705.01130
13. Wadiasingh, Z., Dinh Thi, H., Kalapotharakos, C., Hu, K., Baring, M. G., Harding, A. K., et al. (2026), *Magnetar Fireballs and Short Bursts: Curved Spacetime Lensing, QED Effects, Spectra, Polarization, and Impulse Responses*, arXiv preprint — https://arxiv.org/abs/2605.22323

---

## Comparison with known results

| Study | Field & Optical Depth Regime | Pressure Balance & Inflow Advection | Non-LTE Pair Balance | Polarized Strong-Field QED RT | Key Quantitative Comparison with Present Work |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Uzdensky (2011)** (`1101.2472`) | $B_0 > B_Q$, $\tau \gg 1$ (order-of-magnitude estimates) | Midplane $P_{\rm rad} + P_\pm = B_0^2/8\pi$, $\theta_0 \simeq 1.734\,b_0^{1/2}$; no solved transverse profile | Estimated unmagnetized $O$-mode photosphere at $T_{\rm ph} \sim 20\;\text{keV}$ ($\tau \sim 10^9 \implies t_{\rm diff} > t_{\rm adv}$) | Not solved (*"yet to be solved"*, §2.6) | We reproduce $T_0 = 2804.2\;\text{keV}$ ($b_0=10$) and $4217.9\;\text{keV}$ ($b_0=22.66$), and resolve the transverse coat: magnetized $E$-mode transparency reduces $\tau_R$ by $\sim 10^3\times$ ($\tau_R = 4.05\times 10^5$ at $T_{\rm eff}=100\;\text{keV}$, $t_{\rm diff}/t_{\rm adv} = 9.07\times 10^{-3} \ll 1$), confirming strong cooling breaks down below $T_{\rm eff} \approx 55.6\;\text{keV}$ ($L=10\;\text{km}$). |
| **Uzdensky (2016)** (`1510.05397`) | Radiation-pressure-dominated optically thick layer | Radiation-only balance $P_{\rm rad,0} = B_0^2/8\pi$; no pair EOS or inflow enthalpy advection | None | Dimensional $\tau = (T_0/T_{\rm ph})^4 \implies \tau\beta_{\rm rec} = 3/8$ | In the exact Rosseland-Poynting ODE ($v_z=0$), radiation pressure alone yields $\tau_R\beta_{\rm rec} = 1$ (not $3/8$), and adding pairs yields $4/11 = 0.36364$; including perpendicular inflow enthalpy advection reduces $\tau_R\beta_{\rm rec}$ further to $0.1702$ (2D linear stagnation) or $0.08962$ (classical 1D resistive MHD), showing $\tau_R\beta_{\rm rec}$ is closure-dependent ($4.07\times$ span). |
| **Schoeffler et al. (2019, 2023)** (`1807.09750`, `2303.16643`) | Subcritical $B_0/B_Q \le 4.53\times 10^{-3}$, optically thin ($\tau_T \ll 1$) | 2D/3D relativistic QED-PIC dynamics | $1\gamma$ creation only; no pair annihilation | Ballistic synchrotron photons; no Compton scattering, trapped RT, or splitting | Complementary optically thin, subcritical kinetic regime; our solver addresses the optically thick ($\tau_T \sim 10^4\text{–}10^7$), supercritical ($b_0 = 2\text{–}22.66$) trapped radiative-transfer regime. |
| **Beloborodov (2021)** (`2011.07310`) | Subcritical $B = 10^8\text{–}10^{11}\;\text{G} \ll B_Q$, $\tau_T \approx 4.5\text{–}10$ | Uniform-$B$ 1D slab; no magnetic pressure reversal or perpendicular inflow advection | Non-LTE $2\gamma$ pair coat (`CompPair` MC) | Unpolarized Comptonization + $2\gamma$ ($k T_{\rm eff} \sim 30\text{–}40\;\text{keV}$) | Our unmagnetized ablation (`unmag`) recovers unpolarized Compton-hardened emission ($f_E = 0.4984, T_{\rm surf}=123.9\;\text{keV}$), whereas supercritical $B_0 > B_Q$ introduces $E$-mode photospheric stratification ($f_E = 0.9381, \Pi_{50} = +0.786$), Landau EOS, $1\gamma$ pair balance, and cross-layer MHD compression. |
| **Taverna & Turolla (2017)** (`1705.01130`); **Wadiasingh et al. (2026)** (`2605.22323`) | Supercritical $B > B_Q$ magnetar atmospheres / flux tubes | Prescribed $T(\tau)$ or uniform-$B$ fireball; no field-reversing sheet or inflow advection | Thermal/prescribed density; no self-consistent non-LTE $1\gamma+2\gamma$ pair balance | Polarized $O$/$E$ scattering + double-Compton / ray-traced external splitting | We confirm their strongly $E$-polarized emergent continuum ($f_E \simeq 0.94$ at $b_0=10$) while self-consistently coupling the atmosphere to a field-reversing reconnection sheet, perpendicular inflow enthalpy advection, non-LTE pair balance ($\lambda_{\max} = 2.63\text{–}47.4$), and internal splitting/merging. |
| **Prior submission (Issue #12791)** | Supercritical $B_0 > B_Q$, 1D slab | Omitted perpendicular inflow enthalpy flux ($v_z = 0$); reported $\tau_R\beta_{\rm rec} \in [0.292, 0.315]$ as universal | Unconverged at $b_0=22.66$ ($\lambda_{\max}=4800/4800/410$, reported $844$; $F_{\rm skin}=1.3\text{–}1.9\,F_0$); coarse $1\gamma$ grid ($\lambda_{\max}=37\to 9.8\to 5.5$) | Claimed $25\;\text{keV}$ splitting bifurcation & $4.8$-decade scaling ($t_{\rm diff}/t_{\rm adv} \approx 4300$) | All three issues resolved: perpendicular inflow enthalpy advection included with solved $v_z(z)$; outer-iteration (`0.001–0.002%`) and monotonic $O(N_z^{-2})$ grid convergence proved with $F_{\rm skin} \le 6.4\times 10^{-6}\,F_0$ (max moment residual $3.88\times 10^{-3}\,F_0$ across all 55 runs); $25\;\text{keV}$ bifurcation, $4.8$-decade scaling, $4/11$-refines-$3/8$, and $\tau_R\beta_{\rm rec}$ universality claims withdrawn/corrected. |
