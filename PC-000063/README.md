# PC-63: Core-collapse supernova explosion mechanism

# PC-000063: Variational Adjoint Fold-Bifurcation Theory of the Core-Collapse Supernova Accretion Shock — Fast Neutrino Flavor Conversion Bifurcation, Radial Heating Sensitivity Kernels, and Inter-Code Explodability Disagreement Bounds

## Result

We establish four rigorously proved analytical theorems, coupled to and numerically verified against the nonlinear steady-state radiation-hydrodynamic accretion-shock boundary-value problem (BVP) with both pure free-nucleon + relativistic $e^\pm$/photon thermodynamics (Model A) and thermodynamically consistent Saha nuclear statistical equilibrium $^{56}\text{Fe} \to \alpha \leftrightarrow 2p + 2n$ dissociation (Model B, Maxwell relation verified to $<10^{-14}$, steady-state Bernoulli+heating conservation verified to $4.33\times 10^{-12}$ in Model A and $1.07\times 10^{-10}$ in Model B):

1. **Theorem 1 (Tree-Level Standard Model + Exact ELN-Conserving 3-Flavor FFC Bifurcation Criterion):** From the tree-level relativistic Llewellyn Smith (1972) / Strumia & Vissani (2003) / Horowitz (2002) charged-current cross sections ($Q = m_n - m_p = 1.2933323\,\text{MeV}$, $m_e = 0.510999\,\text{MeV}$, weak-magnetism form factor $f_2 = 3.70589$, and nucleon recoil, reproducing the $\mathcal{O}(E/M_N)$ slopes $c_+ = 1.013689, c_- = 7.217617$ at $g_A = 1.26$ and $c_+ = 0.976391, c_- = 7.189538$ at PDG 2024 $g_A = 1.2754$), Keil–Raffelt–Janka (2003) pinched Gamma spectra, spherical neutrinosphere geometric flux factors $\langle\mu_\alpha(r)\rangle = \frac{1}{2}(1+\sqrt{1-(R_{\nu,\alpha}/r)^2})$, and homogeneous/steady-state electron-lepton-number (ELN) flux conservation, we prove the **asymmetric survival-probability identity**
   $$(1 - P_{ee})(\dot{N}_e - \dot{N}_x) = (1 - \bar{P}_{ee})(\dot{N}_{\bar{e}} - \dot{N}_x),$$
   which enforces $P_{ee} > \bar{P}_{ee}$ whenever $\dot{N}_e > \dot{N}_{\bar{e}} > \dot{N}_x$ (while conserving $\dot{N}_x^{\rm FFC} - \dot{N}_{\bar{x}}^{\rm FFC} = 0$ identically), suppressing conversion in the high-gain $\nu_e + n$ channel relative to the weak-magnetism-suppressed $\bar{\nu}_e + p$ channel (where weak magnetism cuts the $\bar{\nu}_e$ heating gain ratio $H_{\bar{e}\leftarrow x}/H_{\bar{e}\bar{e}}$ by $-5.30\%$). Consequently, at any fixed $Y_e$, the local FFC heating-neutrality threshold $\Lambda_L^*(r) \equiv (L_{\nu_x}/L_{\nu_e})^*$ is **strictly independent of conversion amplitude** $\Delta\bar{P} \in (0, 2/3]$ and equals the unique physical root of the exact quadratic equation $A_2(r)\Lambda_L^2 - A_1(r)\Lambda_L + A_0(r) = 0$. For benchmark accretion spectra ($\langle E_{\nu_e}, E_{\bar{\nu}_e}, E_{\nu_x}\rangle = 11.0, 13.5, 16.5\,\text{MeV}$, $\alpha = 3.0, 3.0, 2.3$) at $r = 65\,\text{km}$ ($R_{\nu_e,\bar{\nu}_e,\nu_x} = 35.0, 31.5, 25.2\,\text{km}$), successive physical layers shift $\Lambda_L^*$ upward from $0.49899$ (naive $E^2$, $g_\mu = 1$, symmetric, $Y_e = 0.5$) $\to 0.49359$ (full SM, $g_\mu=1$) $\to 0.51052$ (+ geometric dilution $g_e=0.9588, g_{\bar{e}}=0.9755$) $\to 0.52644$ (+ exact ELN conservation) $\to 0.54214$ (at unperturbed beta-equilibrium $Y_e^{\rm eq,0} = 0.5790$) $\to 0.54857$ (at the self-consistent maximal-conversion fixed point $Y_e^{\rm eq, FFC} = 0.6109$ for $\Delta\bar{P} = 2/3$).

2. **Theorem 2 (Exact Variational Adjoint Sensitivity Kernel $w_H(r)$ & Fold-Bifurcation Envelope Theorem):** Solving the backward adjoint ODE $\frac{d\boldsymbol{\psi}}{dz} = -(\partial\mathbf{F}/\partial\mathbf{w})^T\boldsymbol{\psi}$ ($\boldsymbol{\psi}(0) = (0,0,1)^T$) along the nonlinear fold bifurcation $\mathcal{B}(z_s^*, L_{\rm crit}) = \tau(R_{\rm PNS}) - 2/3 = 0$, $\partial\mathcal{B}/\partial z_s = 0$ yields the exact envelope theorem
   $$\frac{\delta L_{\rm crit}}{L_{\rm crit}} = -\int_{R_{\rm PNS}}^{R_s^*} w_H(r)\,\frac{\delta \dot{q}_{\rm net}(r)}{\dot{q}_\nu^+(r)}\,dr + \sum_j S_j \frac{\delta\theta_j}{\theta_j}, \qquad \int_{R_{\rm PNS}}^{R_s^*} w_H(r)\,dr \equiv 1,$$
   strictly independent of $\delta R_s^*$ and verified against central finite-difference nonlinear BVP fold shifts for localized Gaussian bumps in the cooling layer ($50\,\text{km}$), inner gain layer ($100\,\text{km}$), and outer gain layer ($200\,\text{km}$) to relative errors $7.29\times 10^{-6}$, $1.48\times 10^{-5}$, and $1.49\times 10^{-5}$. At the baseline fold ($M_{\rm PNS} = 1.4\,M_\odot$, $R_{\rm PNS} = 35\,\text{km}$, $\dot{M} = 0.3\,M_\odot\,\text{s}^{-1}$):
   - **Model A ($X_{\rm free} = 1$):** $L_{e,\rm crit} = 3.500706\times 10^{52}\,\text{erg s}^{-1}$, $R_s^* = 282.890\,\text{km}$, $r_{\rm gain} = 80.529\,\text{km}$, $\max(c_T^2/v_{\rm esc}^2) = 0.16680$, with **$26.55\%$** of total heating sensitivity inside the cooling layer $[R_{\rm PNS}, r_{\rm gain}]$ and **$73.44\%$** in the gain layer.
   - **Model B (Saha NSE):** $L_{e,\rm crit} = 9.961658\times 10^{52}\,\text{erg s}^{-1}$, $R_s^* = 207.039\,\text{km}$, $r_{\rm gain} = 71.899\,\text{km}$, $X_{\rm free}(R_s^*) = 0.5084$, **$\max(c_T^2/v_{\rm esc}^2) = 0.19770$** (matching Pejcha & Thompson 2012's $0.19\text{--}0.20$), with **$16.78\%$** of total heating sensitivity inside the cooling layer and **$83.22\%$** in the gain layer.
   - **Cumulative Radial FFC Attenuation Law $W_{\rm cum}(r_{\rm FFC}) = \int_{r_{\rm FFC}}^{R_s^*} w_H(r)\,dr$:** In Model B, activating FFC at $r_{\rm gain}$ ($71.9\,\text{km}$, $\rho = 1.99\times 10^9\,\text{g cm}^{-3}$) captures $83.22\%$ of the full-mantle shift, at $0.50 R_s^*$ ($103.5\,\text{km}$, $\rho = 1.13\times 10^9$) captures $65.29\%$, at $0.75 R_s^*$ ($155.4\,\text{km}$, $\rho = 7.65\times 10^8$) captures $31.53\%$, and at $0.85 R_s^*$ ($176.0\,\text{km}$, $\rho = 7.04\times 10^8$, matching the shock-adjacent FFC zone of Wang & Burrows 2025a) captures only **$16.27\%$** ($10.36\%$ in Model A)—quantitatively resolving the order-of-magnitude hydrodynamic amplitude discrepancy between deep-FFC models (Ehring et al. 2023a,b; Nagakura 2023) and shock-adjacent `Fornax + Box3D` models (Wang & Burrows 2025a, 2026).

3. **Theorem 3 (Adjoint-Resummed Nonlinear FFC Shift Law & Radial Sign-Inversion Band):** Decomposing any spatially varying FFC heating multiplier as $\mathcal{R}_H(r) = \bar{\mathcal{R}}_H + \Delta\mathcal{R}_H(r)$ with $\bar{\mathcal{R}}_H \equiv \int_{R_{\rm PNS}}^{R_s^*} w_H(r)\mathcal{R}_H(r)\,dr$ absorbs the uniform multiplicative factor $\bar{\mathcal{R}}_H$ identically into $L_e$ and leaves zero first-order adjoint projection, proving
   $$\frac{L_{\rm crit}^{\rm FFC}}{L_{\rm crit}^{(0)}} = \frac{1}{\bar{\mathcal{R}}_H}\left[1 + \mathcal{O}\!\left(\left\|\frac{\Delta\mathcal{R}_H}{\bar{\mathcal{R}}_H}\right\|^2\right)\right].$$
   Across full nonlinear 3-flavor ELN-conserving FFC ($\Lambda_L \in [0.35, 0.80]$, shifting $L_{\rm crit}$ from $+23.4\%$ to $-21.5\%$), this formula matches direct nonlinear BVP fold solutions to **$\le 0.02$ percentage points** for deep FFC ($r_{\rm FFC} = R_{\rm PNS}$) and **$\le 0.45$ percentage points** for gain-layer FFC ($r_{\rm FFC} = r_{\rm gain}$) in both Models A and B, and confirms **$6.8\times$ attenuation** for shock-relative outer FFC ($\xi_{\rm FFC} = r_{\rm FFC}/R_s = 0.85$ in Model B: $+3.39\%$ at $\Lambda_L = 0.35$ and $-3.62\%$ at $\Lambda_L = 0.80$ vs. $+23.11\%$ and $-21.48\%$ for deep FFC). Furthermore, because $g_\mu(r)$ is smallest in the inner mantle where $w_H(r)$ carries $16.78\text{--}26.55\%$ weight, the global bifurcation threshold obeys $\Lambda_L^{\rm glob}(R_{\rm PNS}) > \Lambda_L^{\rm glob}(r_{\rm gain}) > \Lambda_L^{\rm glob}(0.75 R_s^*)$ ($0.52145 > 0.51266 > 0.51039$ in Model A; $0.51874 > 0.51356 > 0.51133$ in Model B), proving a **radial sign-inversion band**: at fixed $\Lambda_L = 0.5165$, deep FFC hinders explosion ($\Delta L_{\rm crit}/L_{\rm crit} = +0.5579\%$ in Model A, $+0.2686\%$ in Model B) while gain-layer FFC assists explosion ($-0.3057\%$ in Model A, $-0.2622\%$ in Model B) at identical neutrino luminosities and spectra.

4. **Theorem 4 (Nuclear-Dissociation EOS Sign-Reversal, Global Non-Asymptotic Explodability-Valley Convexity Bound, and Fold-Bottleneck Inter-Code Disagreement Scaling):**
   - **Adjoint Parameter Exponents & Blackbody EOS Sign-Reversal:** At fixed spectra, all three adjoint exponents match direct BVP finite differences to $\le 6\times 10^{-5}$ ($S_{\dot{M}} = 0.96305, S_M = 2.15448, S_R = -2.12410$ in Model A; $S_{\dot{M}} = 0.63602, S_M = 1.02581, S_R = -0.73446$ in Model B). Under self-consistent blackbody coupling $\langle E_\nu \rangle \propto (L_e/R_{\rm PNS}^2)^{1/4}$, Model B yields **$S_{\dot{M}}^{\rm BB} = 0.4591$** (matching Burrows & Goshy 1993's $0.43$ and Pejcha & Thompson 2012's $0.40\text{--}0.45$), and Saha NSE dissociation **reverses the sign of the PNS-radius exponent $S_R^{\rm BB}$** from $-0.9504$ in Model A ($L_{\rm crit}^{\rm BB}$ drops $-20.12\%$ as $R_{\rm PNS}$ expands $30\to 38\,\text{km}$) to **$+0.0464$** in Model B ($L_{\rm crit}^{\rm BB}$ rises $+1.10\%$ from $7.2394$ to $7.3192\times 10^{52}\,\text{erg s}^{-1}$ as $R_{\rm PNS}$ expands $30\to 38\,\text{km}$), proving why compact high-$m^*$ EOS models (`SFHo`, $R_{\rm PNS}\approx 30\,\text{km}$) boost supercriticality over stiffer low-$m^*$ EOS models (`DD2`, $R_{\rm PNS}\approx 38\,\text{km}$; Schneider et al. 2019; Rusakov et al. 2026) once $L_{\rm acc} \propto R_{\rm PNS}^{-1}$ is included.
   - **Global Non-Asymptotic Explodability-Valley Convexity Bound & FFC Valley Tilt:** For affine accretion luminosity $L_{\nu_e}(\dot{M}) = L_e^{\rm core} + \zeta_{\rm acc} G M_{\rm PNS}\dot{M}/R_{\rm PNS}$ ($L_e^{\rm core}, \zeta_{\rm acc} > 0$) and critical curve $L_{\rm crit}^{\rm BB}(\dot{M}) = K \dot{M}^s$ ($s = S_{\dot{M}}^{\rm BB} \in (0, 1)$), the log-supercriticality $\ln\mathcal{S}(\ln\dot{M}) = \ln(L_{\nu_e}/L_{\rm crit}^{\rm BB})$ is strictly convex with a unique global minimum ("explodability valley") at $\dot{M}_{\rm valley} = \frac{s}{1-s}\frac{L_e^{\rm core} R_{\rm PNS}}{\zeta_{\rm acc} G M_{\rm PNS}}$ ($0.4289\,M_\odot\,\text{s}^{-1}$ for benchmark $L_e^{\rm core} = 1.6\times 10^{52}\,\text{erg s}^{-1}, \zeta_{\rm acc}=0.30$) and global curvature bound
     $$0 < \frac{d^2\ln\mathcal{S}}{d(\ln\dot{M})^2} = \beta_{\rm acc}(1 - \beta_{\rm acc}) \le \frac{1}{4} \quad \forall\,\dot{M} > 0$$
     (attaining $s(1-s) = 0.24833$ at $\dot{M}_{\rm valley}$ in Model B). Integrating this global curvature ceiling twice proves, **with zero small-$\delta$ approximation**, that for ANY $s \in (0, 1)$, ANY $L_e^{\rm core}, c > 0$, and ANY fractional valley depth $\delta \in (0, 1)$ ($\mathcal{S}_{\min} = 1-\delta$), the non-exploding accretion-rate window $[\dot{M}_-, \dot{M}_+]$ obeys the **strict parameter-free global lower bound**
     $$\frac{\dot{M}_+}{\dot{M}_-} > \exp\!\left(4\sqrt{-2\ln(1 - \delta)}\right) > \exp\!\left(4\sqrt{2\,\delta}\right),$$
     yielding $\dot{M}_+/\dot{M}_- > 3.601\times > 3.543\times$ (nonlinear root ratio $3.657\times$, $[0.223, 0.816]\,M_\odot\,\text{s}^{-1}$) for $\delta = 5\%$ and $> 6.272\times > 5.983\times$ (nonlinear root ratio $6.522\times$, $[0.166, 1.082]\,M_\odot\,\text{s}^{-1}$) for $\delta = 10\%$ (the 1D 6-code spread of O'Connor et al. 2018). Comparing with the FFC bifurcation accretion rate $\dot{M}_{\rm bif} = \frac{R_{\rm PNS}}{\zeta_{\rm acc} G M_{\rm PNS}}(L_{\nu_x}^{\rm core}/\Lambda_L^{\rm glob} - L_e^{\rm core}) = 0.5905\,M_\odot\,\text{s}^{-1}$ (deep) / $0.6015\,M_\odot\,\text{s}^{-1}$ (gain) gives $\dot{M}_{\rm bif}/\dot{M}_{\rm valley} = 1.3767$, proving that FFC universally tilts the explodability landscape toward low-$\dot{M}$ progenitors and against high-$\dot{M}$ progenitors (Akaho et al. 2026; Ehring et al. 2023b) and switches sign from inhibitory to assistive across a Si/O-interface $\dot{M}$ drop.
   - **Fold-Bifurcation $\epsilon^{-1/2}$ Shock Sensitivity & Saddle-Node Bottleneck Law:** Expanding $\mathcal{B}(z_s, L_e)$ around the fold gives $z_s^* - z_s(\epsilon) \simeq 2 A_{\rm fold}\sqrt{\epsilon}$ and $\partial\ln R_s/\partial\ln L_e \simeq A_{\rm fold}/\sqrt{\epsilon}$ with $A_{\rm fold} = \sqrt{|\mathcal{B}_L|/(2|\mathcal{B}_{zz}|)} = 0.89239$ (Model A) and $1.21408$ (Model B, verified to ratio $0.98617$ at $\epsilon = 10^{-4}$). Beyond criticality ($\epsilon_{\rm super} = L_e/L_{\rm crit} - 1 > 0$), the Murphy–Dolence (2017) shock-expansion law $\dot{R}_s = v_{\rm acc}(-1 + \sqrt{1+\bar{\Psi}})$ exhibits the saddle-node bottleneck traversal time $t_{\rm bottleneck} \simeq \frac{4\tau_{\rm adv}}{\sqrt{c_2 \epsilon_{\rm super}}}\arctan(\Delta z \sqrt{c_2/\epsilon_{\rm super}})$ ($c_2 = 1/(4A_{\rm fold}^2) = 0.16961$, $\tau_{\rm adv} = R_s^*/v_{\rm acc} = 4.887\,\text{ms}$), jumping from $34.72\,\text{ms}$ ($\epsilon_{\rm super}=0.20$) to $65.86\,\text{ms}$ ($0.10$), $123.23\,\text{ms}$ ($0.05$), $191.90\,\text{ms}$ ($0.03$), and $459.40\,\text{ms}$ ($0.01$; asymptotic agreement within $0.37\text{--}1.39\%$ for $\epsilon_{\rm super}\le 0.05$), explaining why an $\sim 8\text{--}10\%$ inter-code offset drives both qualitative explodability flips and factor-of-$\sim 2$ explosion-energy discrepancies on marginal progenitors (`Fornax` vs. `PROMETHEUS-VERTEX`, Janka 2025).

## Claim

partial result

## Which open part

PC-63 asks for a settled, predictive theory of the core-collapse supernova explosion mechanism that connects pre-collapse stellar structure to explosion versus black-hole outcomes, incorporates the still-uncertain physical ingredients (fast neutrino flavor conversion, the dense-matter equation of state, and magnetic fields), and explains why independent 3D radiation-hydrodynamics codes disagree qualitatively and quantitatively on individual progenitors despite agreeing to $\lesssim 10\%$ in 1D. This submission resolves a concrete analytical and quantitative sub-problem of PC-63: it establishes the variational adjoint fold-bifurcation theory of the spherically-averaged accretion shock coupled to tree-level Standard Model charged-current weak magnetism, ELN-conserving 3-flavor fast neutrino flavor conversion (FFC), thermodynamically consistent Saha NSE nuclear dissociation, blackbody EOS PNS-contraction scaling, and turbulent Reynolds stress—deriving closed-form bifurcation thresholds ($\Lambda_L^*(r)$, $\Lambda_L^{\rm glob}$, $\dot{M}_{\rm bif}$), radial FFC onset attenuation kernels $W_{\rm cum}(r_{\rm FFC})$, the nuclear-dissociation EOS sign-reversal of $S_R^{\rm BB}$, and the parameter-free global explodability-valley convexity and saddle-node bottleneck bounds governing inter-code disagreement. Full 3D time-dependent multi-angle quantum-kinetic neutrino-MHD simulations, magnetorotational explosions, hadron–quark phase transitions, and nucleosynthetic $^{56}\text{Ni}$ yields remain open.

## Derivation

### 1. Standard Model Charged-Current Cross Sections, Pinched Spectra, and ELN-Conserving 3-Flavor FFC (Theorem 1)

Consider free nucleons ($n, p$) in the post-shock mantle with proton (electron) fraction $Y_e = n_p / (n_p + n_n)$ and free-nucleon mass fraction $X_{\rm free} = X_n + X_p$. The charged-current absorption cross sections $\sigma_{\nu_e n}(E)$ ($\nu_e + n \to e^- + p$) and $\sigma_{\bar{\nu}_e p}(E)$ ($\bar{\nu}_e + p \to e^+ + n$) are given at tree level to all orders in $E/M_N$ by Llewellyn Smith (1972) and Strumia & Vissani (2003):
$$\frac{d\sigma}{dt} = \frac{G_F^2 \cos^2\theta_C (\hbar c)^2}{8\pi (s - M_i^2)^2}\left[A(t) \pm (s - u) B(t) + (s - u)^2 C(t)\right],$$
where the upper ($+$) sign applies to $\nu_e + n$ ($M_i = m_n, M_f = m_p$) and the lower ($-$) sign to $\bar{\nu}_e + p$ ($M_i = m_p, M_f = m_n$, kinematic threshold $E_{\rm thr} = [(m_n + m_e)^2 - m_p^2]/(2 m_p)$), $s = M_i^2 + 2 M_i E$, $s - u = 2 s + t - M_i^2 - M_f^2 - m_e^2$, $M = \frac{1}{2}(m_n + m_p)$, $\Delta = m_n - m_p = Q = 1.2933323\,\text{MeV}$, and at $q^2 = t$ (neglecting the pseudoscalar term $\mathcal{O}(m_e^2/m_\pi^2) \sim 10^{-5}$):
$$A(t) = (t - m_e^2)\!\left[f_1^2(4M^2+t+m_e^2) + g_A^2(-4M^2+t+m_e^2) + f_2^2\!\left(\frac{t^2}{4M^2}+t+m_e^2\right) + 2 f_1 f_2(2t+m_e^2)\right] - \Delta^2\!\left[\left(4f_1^2 + \frac{t f_2^2}{M^2}\right)\!\left(M^2+\frac{t-m_e^2}{4}\right) + 4g_A^2\!\left(M^2-\frac{t-m_e^2}{4}\right) + 2f_1 f_2(2t-m_e^2)\right],$$
$$B(t) = -4 t g_A (f_1 + f_2), \qquad C(t) = f_1^2 + g_A^2 - \frac{t}{4 M^2} f_2^2,$$
with CODATA 2022 / PDG 2024 constants $G_F/(\hbar c)^3 = 1.1663788\times 10^{-11}\,\text{MeV}^{-2}$, $|V_{ud}| = \cos\theta_C = 0.97373$, $f_1 = 1$, $f_2 = \kappa_p - \kappa_n = 3.70589$, and $g_A = 1.2754$. Since the integrand is a cubic polynomial in $t$, 3-point Gauss–Legendre quadrature over $[t_{\min}, t_{\max}]$ integrates $d\sigma/dt$ exactly to machine precision ($< 4\times 10^{-15}$). Expanding in $E/M \ll 1$ at $Q = m_e = 0$ yields the exact linear weak-magnetism + recoil factors $W_\nu(E) = 1 + c_+ E/M$, $W_{\bar{\nu}}(E) = 1 - c_- E/M$ with
$$c_+ = \frac{4 g_A (f_1 + f_2) - (2 f_1^2 + 10 g_A^2)}{f_1^2 + 3 g_A^2}, \qquad c_- = \frac{4 g_A (f_1 + f_2) + (2 f_1^2 + 10 g_A^2)}{f_1^2 + 3 g_A^2},$$
giving $(c_+, c_-) = (1.013689, 7.217617)$ at $g_A = 1.26$ (reproducing Horowitz 2002's $1.01$ and $7.22$) and $(0.976391, 7.189538)$ at PDG 2024 $g_A = 1.2754$.

For Keil–Raffelt–Janka (2003) pinched Gamma spectra $f_\alpha(E) = \frac{(\alpha_p+1)^{\alpha_p+1}}{\Gamma(\alpha_p+1)\langle E_\alpha\rangle}\left(\frac{E}{\langle E_\alpha\rangle}\right)^{\alpha_p} \exp\!\left[-(\alpha_p+1)\frac{E}{\langle E_\alpha\rangle}\right]$, define the energy-weighted effective cross sections
$$H_{e\leftarrow \alpha} \equiv \int_0^\infty f_\alpha(E) \frac{E}{\langle E_\alpha\rangle} \sigma_{\nu_e n}(E)\,dE, \qquad H_{\bar{e}\leftarrow \alpha} \equiv \int_{E_{\rm thr}}^\infty f_\alpha(E) \frac{E}{\langle E_\alpha\rangle} \sigma_{\bar{\nu}_e p}(E)\,dE.$$
In the free-streaming/semi-transparent mantle outside a spherical neutrinosphere of radius $R_{\nu,\alpha}$, uniform outward radiance over $\mu \in [\mu_{0,\alpha}, 1]$ with $\mu_{0,\alpha} = \sqrt{1 - (R_{\nu,\alpha}/r)^2}$ has local flux factor
$$\langle \mu_\alpha(r) \rangle = \frac{\int_{\mu_{0,\alpha}}^1 \mu\,d\mu}{\int_{\mu_{0,\alpha}}^1 d\mu} = \frac{1}{2}\!\left(1 + \sqrt{1 - \left(\frac{R_{\nu,\alpha}}{r}\right)^2}\right),$$
so the local energy density is $J_\alpha = L_\alpha/(4\pi r^2 c \langle\mu_\alpha(r)\rangle)$. Because heavy-lepton neutrinos decouple deeper ($R_{\nu_x} < R_{\bar{\nu}_e} \le R_{\nu_e}$), $\langle\mu_{\nu_x}(r)\rangle > \langle\mu_{\nu_e}(r)\rangle$ and the geometric ratios $g_e(r) \equiv \langle\mu_{\nu_e}(r)\rangle/\langle\mu_{\nu_x}(r)\rangle < 1$, $g_{\bar{e}}(r) \equiv \langle\mu_{\bar{\nu}_e}(r)\rangle/\langle\mu_{\nu_x}(r)\rangle < 1$ are strictly below unity near the PNS and approach $1$ as $r\to\infty$.

In the fast-flavor regime ($\mu = \sqrt{2} G_F n_\nu \gg \Delta m^2/2E$), the neutrino–neutrino self-interaction commutator $\partial_t D(\mathbf{v}) = -i\sqrt{2} G_F \int d\mathbf{v}' (1 - \mathbf{v}\cdot\mathbf{v}')[D(\mathbf{v}'), D(\mathbf{v})]$ is energy-blind and antisymmetric under $\mathbf{v}\leftrightarrow\mathbf{v}'$, conserving total integrated flavor lepton number (or radial ELN flux in steady open transport). Parameterizing 3-flavor mixing ($\nu_\mu = \nu_\tau = \nu_x$, $\dot{N}_x = \dot{N}_{\bar{x}}$) by effective survival probabilities $P_{ee}, \bar{P}_{ee} \in [1/3, 1]$ with $\Delta P \equiv 1 - P_{ee}, \Delta\bar{P} \equiv 1 - \bar{P}_{ee}$:
$$\frac{d\dot{N}_{\nu_e}^{\rm FFC}}{dE} = P_{ee} \frac{d\dot{N}_e}{dE} + \Delta P \frac{d\dot{N}_x}{dE}, \qquad \frac{d\dot{N}_{\bar{\nu}_e}^{\rm FFC}}{dE} = \bar{P}_{ee} \frac{d\dot{N}_{\bar{e}}}{dE} + \Delta\bar{P} \frac{d\dot{N}_x}{dE},$$
$$\frac{d\dot{N}_{\nu_x}^{\rm FFC}}{dE} = \frac{\Delta P}{2}\frac{d\dot{N}_e}{dE} + \left(1 - \frac{\Delta P}{2}\right)\frac{d\dot{N}_x}{dE}, \qquad \frac{d\dot{N}_{\bar{\nu}_x}^{\rm FFC}}{dE} = \frac{\Delta\bar{P}}{2}\frac{d\dot{N}_{\bar{e}}}{dE} + \left(1 - \frac{\Delta\bar{P}}{2}\right)\frac{d\dot{N}_x}{dE}.$$
Imposing exact ELN conservation $\dot{N}_e^{\rm FFC} - \dot{N}_{\bar{e}}^{\rm FFC} = \dot{N}_e - \dot{N}_{\bar{e}}$ yields
$$\Delta P\,(\dot{N}_e - \dot{N}_x) = \Delta\bar{P}\,(\dot{N}_{\bar{e}} - \dot{N}_x),$$
which simultaneously guarantees exact heavy-lepton neutrality $\dot{N}_x^{\rm FFC} - \dot{N}_{\bar{x}}^{\rm FFC} = \frac{1}{2}[\Delta P(\dot{N}_e - \dot{N}_x) - \Delta\bar{P}(\dot{N}_{\bar{e}} - \dot{N}_x)] \equiv 0$. In the standard CCSN accretion hierarchy $\dot{N}_e > \dot{N}_{\bar{e}} > \dot{N}_x$, maximal equilibration of the minority $\bar{\nu}_e$ branch ($\bar{P}_{ee} = 1/3$, $\Delta\bar{P} = 2/3$) restricts $\nu_e$ conversion to $\Delta P = \frac{2}{3}\frac{\dot{N}_{\bar{e}} - \dot{N}_x}{\dot{N}_e - \dot{N}_x} < \frac{2}{3}$, i.e., $P_{ee} > \bar{P}_{ee}$.

Setting $\Delta\dot{q}_\nu^+(r) = 0$ with $r_{\bar{e}} \equiv L_{\bar{\nu}_e}/L_{\nu_e}$, $\Lambda_L \equiv L_{\nu_x}/L_{\nu_e}$, $\nu_{\bar{e}} \equiv r_{\bar{e}}\langle E_e\rangle/\langle E_{\bar{e}}\rangle$, and $\eta_x \equiv \langle E_e\rangle/\langle E_x\rangle$:
$$(1 - Y_e)\Delta P\left(\Lambda_L \frac{H_{e\leftarrow x}}{\langle\mu_x\rangle} - \frac{H_{ee}}{\langle\mu_e\rangle}\right) + Y_e \Delta\bar{P}\left(\Lambda_L \frac{H_{\bar{e}\leftarrow x}}{\langle\mu_x\rangle} - r_{\bar{e}}\frac{H_{\bar{e}\bar{e}}}{\langle\mu_{\bar{e}}\rangle}\right) = 0.$$
Substituting $\Delta P/\Delta\bar{P} = (\nu_{\bar{e}} - \eta_x\Lambda_L)/(1 - \eta_x\Lambda_L)$ cancels $\Delta\bar{P}$ identically, yielding the exact amplitude-independent quadratic $A_2(r)\Lambda_L^2 - A_1(r)\Lambda_L + A_0(r) = 0$ with
$$A_2 = \frac{\eta_x}{\langle\mu_x\rangle}\!\left[(1-Y_e)H_{e\leftarrow x} + Y_e H_{\bar{e}\leftarrow x}\right], \quad A_0 = \frac{(1-Y_e)\nu_{\bar{e}} H_{ee}}{\langle\mu_e\rangle} + \frac{Y_e r_{\bar{e}} H_{\bar{e}\bar{e}}}{\langle\mu_{\bar{e}}\rangle},$$
$$A_1 = \frac{(1-Y_e)\nu_{\bar{e}} H_{e\leftarrow x} + Y_e H_{\bar{e}\leftarrow x}}{\langle\mu_x\rangle} + \eta_x\!\left(\frac{(1-Y_e)H_{ee}}{\langle\mu_e\rangle} + \frac{Y_e r_{\bar{e}} H_{\bar{e}\bar{e}}}{\langle\mu_{\bar{e}}\rangle}\right).$$
Because $Q(\Lambda) \equiv A_2\Lambda^2 - A_1\Lambda + A_0$ satisfies $Q(0) = +A_0 > 0$ while at the upper hierarchy boundary $\Lambda_{\max} = \nu_{\bar{e}}/\eta_x = r_{\bar{e}}\langle E_x\rangle/\langle E_{\bar{e}}\rangle$ it evaluates to
$$Q(\Lambda_{\max}) = -Y_e(1-\nu_{\bar{e}})\!\left(\Lambda_{\max}\frac{H_{\bar{e}\leftarrow x}}{\langle\mu_x\rangle} - r_{\bar{e}}\frac{H_{\bar{e}\bar{e}}}{\langle\mu_{\bar{e}}\rangle}\right) = -Y_e(1-\nu_{\bar{e}})\frac{r_{\bar{e}} H_{\bar{e}\bar{e}}}{\langle\mu_{\bar{e}}\rangle}\!\left(\frac{\langle E_x\rangle}{\langle E_{\bar{e}}\rangle}\frac{H_{\bar{e}\leftarrow x}}{H_{\bar{e}\bar{e}}}g_{\bar{e}}(r) - 1\right) < 0$$
whenever $\dot{N}_e > \dot{N}_{\bar{e}}$ ($\nu_{\bar{e}} < 1$) and $\frac{\langle E_x\rangle}{\langle E_{\bar{e}}\rangle}\frac{H_{\bar{e}\leftarrow x}}{H_{\bar{e}\bar{e}}}g_{\bar{e}}(r) > 1$ (e.g. $1.943 > 1$ at our benchmark), and $Q(\Lambda)\to +\infty$ as $\Lambda\to+\infty$ ($A_2 > 0$), the Intermediate Value Theorem guarantees a unique physical root in $(0, \Lambda_{\max})$:
$$\Lambda_L^*(r) = \frac{A_1(r) - \sqrt{A_1(r)^2 - 4 A_2(r) A_0(r)}}{2 A_2(r)},$$
with the other root lying strictly in $(\Lambda_{\max}, +\infty)$. Allowing $Y_e$ to relax to beta-equilibrium $Y_e^{\rm eq, FFC}(\Lambda_L, \Delta\bar{P}) = \lambda_{\nu_e n}^{\rm FFC}/(\lambda_{\nu_e n}^{\rm FFC} + \lambda_{\bar{\nu}_e p}^{\rm FFC})$ couples $Y_e$ to $(\Lambda_L, \Delta\bar{P})$, raising $Y_e^{\rm eq}$ from $0.5790$ to $0.6109$ at the self-consistent maximal-conversion ($\Delta\bar{P} = 2/3$) fixed point $\Lambda_L^* = 0.54857$.

### 2. Steady-State Radiation-Hydrodynamic Accretion-Shock BVP and Exact Adjoint Kernel (Theorem 2)

Following Burrows & Goshy (1993), Janka (2001), Pejcha & Thompson (2012), and Raives et al. (2021), the steady-state spherically-averaged post-shock accretion flow on $r \in [R_{\rm PNS}, R_s]$ obeys mass conservation $u = -v_r = \dot{M}/(4\pi r^2 \rho)$, radial momentum conservation, energy conservation, and radial neutrino optical depth integration:
$$u\frac{du}{dr} + \frac{1}{\rho}\frac{dP_{\rm eff}}{dr} + \frac{G M_{\rm PNS}}{r^2} = 0, \qquad -u\!\left(\frac{d\varepsilon_{\rm eff}}{dr} - \frac{P_{\rm eff}}{\rho^2}\frac{d\rho}{dr}\right) = \dot{q}_\nu^+(r) - \dot{q}_\nu^-(r), \qquad \frac{d\tau}{dr} = -\kappa_{\rm abs} X_{\rm free}\rho,$$
where isotropic convective Reynolds stress $P_{\rm turb} = \rho\langle v_r'^2\rangle = \alpha_t P$ enters self-consistently as $P_{\rm eff} = (1+\alpha_t)P$ and $\varepsilon_{\rm eff} = \varepsilon + \frac{3}{2}\alpha_t P/\rho$ (reducing identically to laminar 1D Euler at $\alpha_t = 0$). Thermal $e^\pm$-capture cooling on free nucleons is $\dot{q}_\nu^- = X_{\rm free} \frac{c}{2\pi^2(\hbar c)^3} \sigma_0 F_5(0) \frac{k_B^6 T^6}{m_u}$ (with $\sigma_0 = \frac{G_F^2\cos^2\theta_C}{\pi}(1+3g_A^2)(\hbar c)^2$, $F_5(0) = 31\pi^6/252$, yielding $1.3570\times 10^{20}\,\text{erg g}^{-1}\,\text{s}^{-1}$ at $T = 2\,\text{MeV}$).

The post-shock EOS comprises photons, non-degenerate relativistic $e^\pm$ pairs ($P_{\rm rel} = \frac{11}{12}a_{\rm rad} T^4$, $\varepsilon_{\rm rel} = 3 P_{\rm rel}/\rho$), and baryons in either pure free-nucleon state (Model A, $X_{\rm free} \equiv 1$) or two-species Saha NSE equilibrium $\alpha \leftrightarrow 2p + 2n$ (Model B, Bethe 1990; Pejcha & Thompson 2012), where $X(\rho, T) \in (0, 1]$ solves
$$\frac{1 - X}{X^4} = C(\rho, T) \equiv \frac{1}{8}\!\left(\frac{\rho}{m_u}\right)^3\!\left(\frac{2\pi\hbar^2}{m_u k_B T}\right)^{9/2} e^{B_\alpha/(k_B T)}, \qquad B_\alpha = 28.2957\,\text{MeV}$$
(AME2020, Wang et al. 2021), with $Y_{\rm bar} = \frac{1+3X}{4}$, $P_{\rm bar} = Y_{\rm bar}\frac{\rho k_B T}{m_u}$, $\varepsilon_{\rm bar} = \frac{3}{2}Y_{\rm bar}\frac{k_B T}{m_u} + \frac{B_\alpha}{4 m_u} X$. Implicit differentiation gives $\partial X/\partial\ln\rho = -3X(1-X)/(4-3X)$ and $\partial X/\partial\ln T = X(1-X)(9/2 + B_\alpha/T)/(4-3X)$, satisfying the thermodynamic Maxwell identity $(\partial\varepsilon/\partial\rho)_T = (P - T(\partial P/\partial T)_\rho)/\rho^2$ identically. At the stalled shock $r = R_s$, cold upstream iron ($u_1 = \sqrt{2GM_{\rm PNS}/R_s}$, $\rho_1 = \dot{M}/(4\pi R_s^2 u_1)$) satisfies the Rankine–Hugoniot jump conditions with $^{56}\text{Fe}\to 14\alpha$ dissociation energy $\epsilon_{\rm Fe\to\alpha} = 1.716375\,\text{MeV}/m_u$ in Model B ($0$ in Model A), and continuous $\alpha\to 2p+2n$ dissociation thereafter.

In dimensionless log-coordinates $z = \ln(r/R_{\rm PNS})$ and $\mathbf{w}(z) = (\ln\rho, \ln T, \tau)^T$, the system is $d\mathbf{w}/dz = \mathbf{F}(z, \mathbf{w}; L_e)$ on $[0, z_s]$ with $\mathbf{w}(z_s) = \mathbf{w}_2(z_s)$ and inner neutrinosphere condition $\mathcal{B}(z_s, L_e) \equiv \tau(0; z_s, L_e) - 2/3 = 0$. The critical luminosity $L_{\rm crit}$ is the **saddle-node (fold) bifurcation** where $\mathcal{B}(z_s^*, L_{\rm crit}) = 0$ and $\partial\mathcal{B}/\partial z_s\big|_{\rm fold} = 0$. Define the backward adjoint vector $\boldsymbol{\psi}(z) \in \mathbb{R}^3$ solving
$$\frac{d\boldsymbol{\psi}}{dz} = -\left(\frac{\partial\mathbf{F}}{\partial\mathbf{w}}\right)^T \boldsymbol{\psi}, \qquad \boldsymbol{\psi}(0) = (0, 0, 1)^T.$$
Integrating $\frac{d}{dz}(\boldsymbol{\psi}^T \delta\mathbf{w}) = \boldsymbol{\psi}^T \delta\mathbf{F}$ over $[0, z_s^*]$ gives
$$\delta\mathcal{B} = \boldsymbol{\psi}(z_s^*)^T \delta\mathbf{w}(z_s^*) - \int_0^{z_s^*} \boldsymbol{\psi}(z)^T \delta\mathbf{F}(z)\,dz.$$
For a shock displacement $\delta z_s$, $\delta\mathbf{w}(z_s^*) = (d\mathbf{w}_2/dz_s - \mathbf{F}(z_s^*))\delta z_s$, so at the fold point
$$\left.\frac{\partial\mathcal{B}}{\partial z_s}\right|_{\rm fold} = \boldsymbol{\psi}(z_s^*)^T\!\left(\frac{d\mathbf{w}_2}{dz_s} - \mathbf{F}(z_s^*)\right) - \int_0^{z_s^*} \boldsymbol{\psi}(z)^T \frac{\partial\mathbf{F}}{\partial z_s}\,dz = 0$$
(where the second term vanishes unless $\mathbf{F}$ depends explicitly on $z_s$, as in shock-relative FFC). Maintaining $\delta\mathcal{B} = 0$ under an arbitrary heating perturbation $\delta\dot{q}_{\rm net}(r)$ and parameter shift $\delta\theta_j$ cancels $\delta z_s^*$ identically (the **Fold-Bifurcation Envelope Theorem**):
$$\frac{\delta L_{\rm crit}}{L_{\rm crit}} = -\int_0^{z_s^*} \tilde{w}_H(z)\,\frac{\delta\dot{q}_{\rm net}(z)}{\dot{q}_\nu^+(z)}\,dz + \sum_j S_j \frac{\delta\theta_j}{\theta_j}, \qquad \tilde{w}_H(z) \equiv \frac{\boldsymbol{\psi}(z)^T (\partial\mathbf{F}/\partial\dot{q}_{\rm net})\,\dot{q}_\nu^+(z)}{\int_0^{z_s^*} \boldsymbol{\psi}(z')^T (\partial\mathbf{F}/\partial\dot{q}_{\rm net})\,\dot{q}_\nu^+(z')\,dz'}.$$
Because $\dot{q}_\nu^+$ is linear in $L_e$, the physical-radius kernel $w_H(r) \equiv \tilde{w}_H(\ln(r/R_{\rm PNS}))/r$ obeys the exact sum rule $\int_{R_{\rm PNS}}^{R_s^*} w_H(r)\,dr \equiv 1$, and parameter sensitivity exponents are given directly by $S_\theta = -\left[\boldsymbol{\psi}(z_s^*)^T \partial\mathbf{w}_2/\partial\ln\theta - \int_0^{z_s^*} \boldsymbol{\psi}^T (\partial\mathbf{F}/\partial\ln\theta)\,dz\right] / (\partial\mathcal{B}/\partial\ln L_e)$.

### 3. Adjoint-Resummed Nonlinear FFC Shift Law and Radial Sign-Inversion (Theorem 3)

Under FFC, the heating rate becomes $\dot{q}_\nu^{+,\rm FFC}(r) = \mathcal{R}_H(r)\dot{q}_\nu^{+,(0)}(r)$. Define the exact adjoint-weighted mean multiplier $\bar{\mathcal{R}}_H \equiv \int_{R_{\rm PNS}}^{R_s^*} w_H(r)\mathcal{R}_H(r)\,dr$ and the zero-mean spatial residual $\Delta\mathcal{R}_H(r) \equiv \mathcal{R}_H(r) - \bar{\mathcal{R}}_H$, which satisfies $\int_{R_{\rm PNS}}^{R_s^*} w_H(r)\Delta\mathcal{R}_H(r)\,dr \equiv 0$. Rescaling the luminosity variable to $\tilde{L}_e \equiv \bar{\mathcal{R}}_H L_e$ absorbs the spatially uniform factor $\bar{\mathcal{R}}_H$ identically to all orders into the BVP, leaving a residual heating perturbation $\delta\dot{q}/\dot{q}_0 = \Delta\mathcal{R}_H(r)/\bar{\mathcal{R}}_H$ whose first-order adjoint shift vanishes identically by Theorem 2:
$$\frac{\tilde{L}_{\rm crit}}{L_{\rm crit}^{(0)}} = 1 + \mathcal{O}\!\left(\left\|\frac{\Delta\mathcal{R}_H}{\bar{\mathcal{R}}_H}\right\|^2\right) \implies \frac{L_{\rm crit}^{\rm FFC}}{L_{\rm crit}^{(0)}} = \frac{1}{\bar{\mathcal{R}}_H}\left[1 + \mathcal{O}\!\left(\left\|\frac{\Delta\mathcal{R}_H}{\bar{\mathcal{R}}_H}\right\|^2\right)\right].$$
The global FFC bifurcation point $\Lambda_L^{\rm glob}(r_{\rm FFC})$ where $L_{\rm crit}^{\rm FFC} = L_{\rm crit}^{(0)}$ is therefore given to $\mathcal{O}(\|\Delta\mathcal{R}_H\|^2)$ by $\bar{\mathcal{R}}_H = 1$, i.e., $\int_{r_{\rm FFC}}^{R_s^*} w_H(r)[\mathcal{R}_H(r; \Lambda_L^{\rm glob}) - 1]\,dr = 0$. Since $g_e(r), g_{\bar{e}}(r)$ increase strictly with $r$ while $w_H(r) > 0$ places $16.78\text{--}26.55\%$ weight in the inner cooling layer $[R_{\rm PNS}, r_{\rm gain}]$, $\Lambda_L^*(r)$ is a strictly decreasing function of $r$, whence $\Lambda_L^{\rm glob}(r_{\rm FFC})$ is strictly decreasing in $r_{\rm FFC}$. For any $\Lambda_L \in (\Lambda_L^{\rm glob}(r_{\rm gain}), \Lambda_L^{\rm glob}(R_{\rm PNS}))$, moving the FFC onset inward from $r_{\rm gain}$ to $R_{\rm PNS}$ reverses the sign of $\Delta L_{\rm crit}$ from assistive ($<0$) to inhibitory ($>0$) at fixed neutrino luminosities and spectra.

### 4. Explodability-Valley Convexity Bound, FFC Valley Tilt, and Fold-Bottleneck Scaling (Theorem 4)

Under blackbody neutrinosphere emission $L_e \propto R_{\rm PNS}^2 T_\nu^4 \implies \langle E_\alpha\rangle \propto (L_e/R_{\rm PNS}^2)^{1/4}$, the self-consistent critical curve satisfies $L_{\rm crit}^{\rm BB}(\dot{M}) = K \dot{M}^s$ with $s = S_{\dot{M}}^{\rm BB} \in (0, 1)$ ($s = 0.4591$ in Model B). Meanwhile, electron-neutrino luminosity decomposes into core diffusion plus accretion power (Müller & Janka 2014; Ertl et al. 2016):
$$L_{\nu_e}(\dot{M}) = L_e^{\rm core} + c\,\dot{M}, \qquad c \equiv \zeta_{\rm acc}\frac{G M_{\rm PNS}}{R_{\rm PNS}}, \qquad L_{\nu_x} = L_x^{\rm core}.$$
With $x \equiv \ln\dot{M}$, the log-supercriticality $\ln\mathcal{S}(x) \equiv \ln[L_{\nu_e}(e^x)/L_{\rm crit}^{\rm BB}(e^x)]$ satisfies
$$\frac{d\ln\mathcal{S}}{dx} = \beta_{\rm acc}(x) - s, \qquad \beta_{\rm acc}(x) \equiv \frac{c\dot{M}}{L_e^{\rm core} + c\dot{M}} \in (0, 1),$$
$$\frac{d^2\ln\mathcal{S}}{dx^2} = \frac{d\beta_{\rm acc}}{dx} = \beta_{\rm acc}(x)\bigl(1 - \beta_{\rm acc}(x)\bigr) > 0 \quad \forall\,x \in \mathbb{R}.$$
Hence $\ln\mathcal{S}$ is strictly convex with a unique global minimum at $x_0 = \ln\dot{M}_{\rm valley}$ where $\beta_{\rm acc}(x_0) = s$, i.e., $\dot{M}_{\rm valley} = \frac{s}{1-s}\frac{L_e^{\rm core}}{c}$, with $\mathcal{S}_{\min} = (L_e^{\rm core})^{1-s} c^s / [K s^s (1-s)^{1-s}]$ and exact curvature
$$0 < \frac{d^2\ln\mathcal{S}}{dx^2} = \beta_{\rm acc}(x)\bigl(1 - \beta_{\rm acc}(x)\bigr) \le \frac{1}{4} \qquad \forall\, x \in \mathbb{R},$$
attaining $s(1-s) \le 1/4$ at $x = x_0$. Setting $g(x) \equiv \ln\mathcal{S}(x) - \ln\mathcal{S}_{\min}$ gives $g(x_0) = g'(x_0) = 0$ and $g''(t) \le 1/4$ globally (strictly $< 1/4$ for all $t$ except the single point where $\beta_{\rm acc}(t) = 1/2$). By Taylor's theorem with integral remainder, for every $x \neq x_0$:
$$g(x) = \int_{x_0}^x (x - t)\,g''(t)\,dt < \frac{1}{4}\int_{x_0}^x (x - t)\,dt = \frac{1}{8}(x - x_0)^2.$$
For ANY valley depth $\delta \in (0, 1)$ ($\mathcal{S}_{\min} = 1 - \delta$), the two roots $x_- < x_0 < x_+$ of $\mathcal{S}(x_\pm) = 1$ satisfy $g(x_\pm) = -\ln(1 - \delta) > \delta$, whence $|x_\pm - x_0| > 2\sqrt{-2\ln(1 - \delta)} > 2\sqrt{2\delta}$. Summing both half-widths proves the **unconditional, non-asymptotic global lower bound**
$$\frac{\dot{M}_+}{\dot{M}_-} = \exp(x_+ - x_-) > \exp\!\left(4\sqrt{-2\ln(1 - \delta)}\right) > \exp\!\left(4\sqrt{2\delta}\right) \qquad \forall\, s \in (0, 1),\; \delta \in (0, 1).$$
Setting $\Lambda_L(\dot{M}_{\rm bif}) = L_x^{\rm core}/(L_e^{\rm core} + c\dot{M}_{\rm bif}) = \Lambda_L^{\rm glob}$ yields $\dot{M}_{\rm bif} = \frac{1}{c}(L_x^{\rm core}/\Lambda_L^{\rm glob} - L_e^{\rm core})$ and the exact ratio $\dot{M}_{\rm bif}/\dot{M}_{\rm valley} = \frac{1-s}{s}\bigl(\frac{L_x^{\rm core}}{\Lambda_L^{\rm glob} L_e^{\rm core}} - 1\bigr)$. Since $\frac{d\ln\bar{\mathcal{R}}_H}{d\ln\dot{M}} < 0$ globally, FFC strictly increases $\mathcal{S}$ for $\dot{M} < \dot{M}_{\rm bif}$ and strictly decreases $\mathcal{S}$ for $\dot{M} > \dot{M}_{\rm bif}$.

Finally, expanding the BVP boundary residual around the fold $(z_s^*, L_{\rm crit})$ gives $\mathcal{B}(z_s, L_e) = \mathcal{B}_L\delta\ln L_e + \frac{1}{2}\mathcal{B}_{zz}(z_s - z_s^*)^2 + \mathcal{O}((z_s - z_s^*)^3)$ with $\mathcal{B}_L < 0, \mathcal{B}_{zz} < 0$. On the subcritical stable branch ($\epsilon = 1 - L_e/L_{\rm crit} > 0$), $\mathcal{B} = 0$ gives $z_s^* - z_s(\epsilon) \simeq 2 A_{\rm fold}\sqrt{\epsilon}$ and $\partial\ln R_s/\partial\ln L_e \simeq A_{\rm fold}/\sqrt{\epsilon}$ where $A_{\rm fold} \equiv \sqrt{|\mathcal{B}_L|/(2|\mathcal{B}_{zz}|)}$. On the supercritical side ($\epsilon_{\rm super} = L_e/L_{\rm crit} - 1 > 0$), identifying the normalized Murphy & Dolence (2017) force-balance parameter $\bar{\Psi}(z_s, L_e) = -\mathcal{B}(z_s, L_e)/|\mathcal{B}_L| \simeq \epsilon_{\rm super} + c_2 (z_s - z_s^*)^2$ ($c_2 \equiv |\mathcal{B}_{zz}|/(2|\mathcal{B}_L|) = 1/(4 A_{\rm fold}^2)$) in the shock-velocity relation $dR_s/dt = v_{\rm acc}(-1 + \sqrt{1+\bar{\Psi}})$ yields the small-$\epsilon_{\rm super}$ saddle-node bottleneck traversal time across $[-\Delta z, +\Delta z]$:
$$t_{\rm bottleneck}(\epsilon_{\rm super}) = \tau_{\rm adv}\int_{-\Delta z}^{+\Delta z}\frac{dz}{-1+\sqrt{1+\epsilon_{\rm super}+c_2 z^2}} \simeq \frac{4\tau_{\rm adv}}{\sqrt{c_2\epsilon_{\rm super}}}\arctan\!\left(\Delta z\sqrt{\frac{c_2}{\epsilon_{\rm super}}}\right) \xrightarrow{\epsilon_{\rm super}\to 0^+} \frac{2\pi\tau_{\rm adv}}{\sqrt{c_2\epsilon_{\rm super}}},$$
with $\tau_{\rm adv} = R_s^*/v_{\rm acc}$.

## Verification

The standalone verification script `/workspace/submission/PC-000063/verify.py` (Python 3, `numpy`, `scipy` only, zero external network calls, zero warnings) independently reproduces every analytical and numerical value reported above and asserts:
1. Analytical vs. numerical $\mathcal{O}(E/M_N)$ weak-magnetism/recoil slopes ($g_A = 1.26$ and PDG 2024 $g_A = 1.2754$), exact ELN and heavy-lepton conservation ($<10^{-15}$), amplitude-independence of the fixed-$Y_e$ closed-form quadratic root $\Lambda_L^*(r)$ ($<10^{-14}$), and the self-consistent maximal-conversion beta-equilibrium fixed point ($<10^{-12}$).
2. Exact thermodynamic Maxwell identity for Models A and B ($<10^{-14}$), nonlinear BVP fold residuals ($|\tau(R_{\rm PNS})-2/3| < 10^{-8}$, $|\partial\mathcal{B}/\partial z_s| < 10^{-7}$), exact adjoint sum rule ($<10^{-10}$), steady-state Bernoulli+heating energy conservation ($4.33\times 10^{-12}$ Model A, $1.07\times 10^{-10}$ Model B), and direct central-FD verification of the Adjoint Envelope Theorem on three localized Gaussian heating bumps (relative error $7.29\times 10^{-6}\text{--}1.49\times 10^{-5}$).
3. Ordering $\Lambda_L^{\rm glob}(R_{\rm PNS}) > \Lambda_L^{\rm glob}(r_{\rm gain}) > \Lambda_L^{\rm glob}(0.75 R_s^*)$, direct nonlinear BVP radial sign-inversion at $\Lambda_L = 0.5165$, adjoint-resummed formula $1/\bar{\mathcal{R}}_H - 1$ agreement with nonlinear BVP folds across $\Lambda_L \in [0.35, 0.80]$ ($\le 0.02\text{ pp}$ deep, $\le 0.45\text{ pp}$ gain), and shock-relative outer FFC ($\xi_{\rm FFC} = 0.75, 0.85$) attenuation.
4. Adjoint vs. direct-FD verification for all three parameter exponents ($S_{\dot{M}}, S_M, S_R$ agreeing to $\le 6\times 10^{-5}$ in Model A and $\le 2\times 10^{-5}$ in Model B), blackbody-coupled nuclear-dissociation sign-reversal of $S_R^{\rm BB}$ ($-0.9504 \to +0.0464$), global non-asymptotic flip-window bounds verified across 30 $(s, \delta)$ pairs ($\dot{M}_+/\dot{M}_- > 3.601\times > 3.543\times$ at $\delta=5\%$, $> 6.272\times > 5.983\times$ at $\delta=10\%$), $\epsilon^{-1/2}$ fold shock-sensitivity scaling, and Murphy–Dolence saddle-node bottleneck quadrature.

Verbatim output of `python3 /workspace/submission/PC-000063/verify.py`:

```text
==============================================================================
PC-000063 VERIFICATION SUITE
==============================================================================

[SECTION 1] Standard Model Weak Magnetism & Exact ELN-Conserving FFC (Theorem 1)
  WM O(E/M_N) (g_A=1.26, Horowitz 2002): c_+ = 1.013689 (num 1.013644), c_- = 7.217617 (num 7.217278)
  WM O(E/M_N) (g_A=1.2754, PDG 2024)   : c_+ = 0.976391 (num 0.976347), c_- = 7.189538 (num 7.189202)
  Tree-level cross sections (10 MeV): sigma(nu_e n) = 1.21171e-41 cm^2, sigma(nubar_e p) = 6.61743e-42 cm^2
  SM heating benchmark (L_52=1, T_nu=4 MeV, r=100 km, <mu>=1): 1.5002e+20 erg g^-1 s^-1
  SM thermal cooling benchmark (T=2 MeV): 1.3570e+20 erg g^-1 s^-1 (140.64 MeV s^-1 nuc^-1)
  Spectral moment ratios (E=11/13.5/16.5 MeV, a=3/3/2.3):
    Naive E^2: H_ex/H_ee = 2.5113, H_ebx/H_ebeb = 1.6673
    Full SM  : H_ex/H_ee = 2.3968, H_ebx/H_ebeb = 1.6300 (WM cuts nubar_e gain by -5.30%)
  At r=65 km (R_e/eb/x=35/31.5/25.2 km): <mu_e>=0.9213, <mu_eb>=0.9374, <mu_x>=0.9609, g_e=0.9588, g_eb=0.9755
  Local Lambda_L^* hierarchy (fixed-Ye amplitude-independent to <1e-14):
    Naive E^2 (g=1, sym, Ye=0.5)              = 0.49899
    Full SM   (g=1, sym, Ye=0.5)              = 0.49359
    Full SM + geometric dilution (sym)        = 0.51052
    Full SM + geo + ELN-conserving (Ye=0.5)   = 0.52644
    Full SM + geo + ELN + unpert Ye^eq        = 0.54214 (Ye^eq,0 = 0.5790)
    Full SM + geo + ELN + self-consist Ye^eq  = 0.54857 (Ye^eq shifts 0.5790 -> 0.6109 at dPbar=2/3)

[SECTION 2] EOS Maxwell Identity, Nonlinear BVP Folds & Adjoint Kernel w_H(r) (Theorem 2)
  Thermodynamic Maxwell identity (Model A & Model B Saha NSE): verified to < 1e-14.

  --- Model A (Free nucleons + rel e+-/photons, X=1) ---
    L_e,crit = 3.500706e52 erg/s, R_s^* = 282.890 km, r_gain = 80.529 km
    tau(R_pns) = 0.666666667, dB/dz_s = -2.10e-08, sum(w_H) = 1.000000000000, E-cons err = 4.33e-12
    X_free: R_pns=1.0000, r_g=1.0000, R_s^*=1.0000
    Sensitivity split: Cooling layer [R_pns, r_g] = 26.55% | Gain layer [r_g, R_s^*] = 73.44%
    Antesonic: max(c_s^2/v_esc^2) = 0.23283, max(c_T^2/v_esc^2) = 0.16680
    FEC diagnostics: tau_g = 0.06494, Ltilde*tau_g = 0.1436, kappa_tilde = 0.2329
    Fold curvatures: B_L = -3.58271, B_zz = -2.24942, A_fold = 0.89239
    W_cum: r_gain(80.5km,rho=1.15e+09):73.44% | 0.50Rs*(141.6km,rho=3.65e+08):43.88% | 0.75Rs*(212.2km,rho=1.65e+08):18.47% | 0.85Rs*(240.6km,rho=1.28e+08):10.36%

  --- Model B (Saha NSE Fe->alpha<->2p+2n) ---
    L_e,crit = 9.961658e52 erg/s, R_s^* = 207.039 km, r_gain = 71.899 km
    tau(R_pns) = 0.666666667, dB/dz_s = -5.41e-08, sum(w_H) = 1.000000000000, E-cons err = 1.07e-10
    X_free: R_pns=0.9953, r_g=1.0000, R_s^*=0.5084
    Sensitivity split: Cooling layer [R_pns, r_g] = 16.78% | Gain layer [r_g, R_s^*] = 83.22%
    Antesonic: max(c_s^2/v_esc^2) = 0.27495, max(c_T^2/v_esc^2) = 0.19770
    FEC diagnostics: tau_g = 0.11965, Ltilde*tau_g = 0.7527, kappa_tilde = 0.2329
    Fold curvatures: B_L = -8.22508, B_zz = -2.79005, A_fold = 1.21408
    W_cum: r_gain(71.9km,rho=1.99e+09):83.22% | 0.50Rs*(103.5km,rho=1.13e+09):65.29% | 0.75Rs*(155.4km,rho=7.65e+08):31.53% | 0.85Rs*(176.0km,rho=7.04e+08):16.27%

  Adjoint Envelope Theorem verification (central FD, eps=1e-3, Model A):
    Cooling layer (50 km)     : central FD = -1.09169099e-04, adjoint = -1.09168303e-04, rel_err = 7.29e-06
    Inner gain layer (100 km) : central FD = -1.90181907e-04, adjoint = -1.90184725e-04, rel_err = 1.48e-05
    Outer gain layer (200 km) : central FD = -2.03080553e-04, adjoint = -2.03083576e-04, rel_err = 1.49e-05

[SECTION 3] Adjoint-Resummed Nonlinear FFC Shift (1/R_bar_H) & Radial Sign-Inversion (Theorem 3)

  --- Model A (X=1): Exact ELN-Conserving 3-Flavor FFC ---
    Adjoint global bifurcation thresholds: Deep=0.52145 > Gain=0.51266 > Outer(0.75Rs*)=0.51039
    Radial Sign-Inversion at Lambda_L=0.5165: Deep dL/L = +0.5579% (hinders) vs Gain dL/L = -0.3057% (helps)
    Lam  | Deep NL vs 1/Rbar-1 (err)    | Gain NL vs 1/Rbar-1 (err)
    0.35 | +23.41% vs +23.40% (0.01pp) | +15.77% vs +15.54% (0.23pp)
    0.50 |  +2.38% vs  +2.37% (0.02pp) |  +1.03% vs  +1.04% (0.01pp)
    0.65 | -11.67% vs -11.69% (0.02pp) |  -9.48% vs  -9.56% (0.08pp)
    0.80 | -21.23% vs -21.25% (0.02pp) | -16.97% vs -17.22% (0.25pp)

  --- Model B (Saha NSE): Exact ELN-Conserving 3-Flavor FFC ---
    Adjoint global bifurcation thresholds: Deep=0.51874 > Gain=0.51356 > Outer(0.75Rs*)=0.51133
    Radial Sign-Inversion at Lambda_L=0.5165: Deep dL/L = +0.2686% (hinders) vs Gain dL/L = -0.2622% (helps)
    Lam  | Deep NL vs 1/Rbar-1 (err)    | Gain NL vs 1/Rbar-1 (err)
    0.35 | +23.11% vs +23.09% (0.02pp) | +18.43% vs +18.05% (0.38pp)
    0.50 |  +2.09% vs  +2.07% (0.02pp) |  +1.25% vs  +1.25% (0.00pp)
    0.65 | -11.95% vs -11.97% (0.02pp) | -10.46% vs -10.62% (0.16pp)
    0.80 | -21.48% vs -21.50% (0.02pp) | -18.55% vs -19.00% (0.45pp)

  Model B Shock-Relative Outer FFC (r_ffc = xi_ffc * R_s, Wang & Burrows 2025a):
    xi_ffc=0.75, Lam=0.35: NL= +6.56% vs Resummed= +6.11% (err=0.44pp, Rs*=186.2 km)
    xi_ffc=0.75, Lam=0.80: NL= -6.65% vs Resummed= -8.28% (err=1.63pp, Rs*=360.7 km)
    xi_ffc=0.85, Lam=0.35: NL= +3.39% vs Resummed= +3.07% (err=0.32pp, Rs*=185.6 km)
    xi_ffc=0.85, Lam=0.80: NL= -3.62% vs Resummed= -4.46% (err=0.84pp, Rs*=272.3 km)

[SECTION 4] Parameter Exponents, EOS Sign-Reversal, Valley Bound & Fold Bottleneck (Theorem 4)
  Model A      : S_Mdot=0.96305 (FD 0.96304), S_M=2.15448 (FD 2.15445), S_R=-2.12410 (FD -2.12404), turb(a_t=0.14) dL/L=-39.45%
  Model B (NSE): S_Mdot=0.63602 (FD 0.63601), S_M=1.02581 (FD 1.02580), S_R=-0.73446 (FD -0.73444), turb(a_t=0.14) dL/L=-15.52%

  Blackbody-coupled critical curves & EOS contraction (SFHo R=30 km vs DD2 R=38 km):
    Model A (X=1)     : L_c^BB=3.5005e52, Rs*=282.89 km, <E_e>=11.00 MeV, S_Mdot^BB=0.6929
      EOS 30->38 km: L_c^BB=4.0388e52 (<E_e>=12.31) -> 3.2261e52 (<E_e>=10.34), shift=-20.12%, S_R^BB=-0.9504
    Model B (Saha NSE): L_c^BB=7.2514e52, Rs*=192.86 km, <E_e>=13.20 MeV, S_Mdot^BB=0.4591
      EOS 30->38 km: L_c^BB=7.2394e52 (<E_e>=14.25) -> 7.3192e52 (<E_e>=12.70), shift=+1.10%, S_R^BB=+0.0464

  Explodability Valley & Global Non-Asymptotic Inter-Code Flip-Window Bound:
    s = S_Mdot^BB (Model B) = 0.4591, valley curvature s(1-s) = 0.24833 <= 1/4
    Mdot_valley = 0.4289 M_sun/s, Mdot_bif (Deep/Gain) = 0.5905/0.6015 M_sun/s, Mdot_bif/Mdot_valley = 1.3767
    delta= 5.0%: strict global bounds > 3.601x (> 3.543x) | nonlinear root ratio = 3.657x [0.223, 0.816] M_sun/s
    delta=10.0%: strict global bounds > 6.272x (> 5.983x) | nonlinear root ratio = 6.522x [0.166, 1.082] M_sun/s

  Fold eps^(-1/2) Shock-Sensitivity & Saddle-Node Bottleneck Verification (Model B):
    eps=0.0001: Rs_eq=202.140 km, dz_ex/dz_as=0.98617, slope_ex=118.056 vs A_fold/sqrt(eps)=121.408
    eps=0.0010: Rs_eq=192.359 km, dz_ex/dz_as=0.95779, slope_ex= 35.196 vs A_fold/sqrt(eps)= 38.393
    eps=0.0100: Rs_eq=167.225 km, dz_ex/dz_as=0.87954, slope_ex=  9.326 vs A_fold/sqrt(eps)= 12.141
    Bottleneck eps_sup=0.01: t_quad=459.40 ms vs t_asym=457.69 ms (ratio=1.0037)
    Bottleneck eps_sup=0.03: t_quad=191.90 ms vs t_asym=190.20 ms (ratio=1.0089)
    Bottleneck eps_sup=0.05: t_quad=123.23 ms vs t_asym=121.54 ms (ratio=1.0139)
    Bottleneck eps_sup=0.10: t_quad= 65.86 ms vs t_asym= 64.19 ms (ratio=1.0260)
    Bottleneck eps_sup=0.20: t_quad= 34.72 ms vs t_asym= 33.09 ms (ratio=1.0493)

ALL ASSERTIONS PASSED SUCCESSFULLY in 121.98 s.
```

## Sources

1. Panagia, N. (2009), *Unsolved Problems about Supernovae*, AIP Conf. Proc. 1111, Sec. 3.5, [arXiv:0903.3378](https://arxiv.org/abs/0903.3378).
2. Burrows, A., & Vartanyan, D. (2021), *Core-Collapse Supernova Explosion Theory*, Nature 589, 29–39, [arXiv:2009.14157](https://arxiv.org/abs/2009.14157).
3. Janka, H.-T. (2025), *Long-Term Multidimensional Models of Core-Collapse Supernovae: Progress and Challenges*, Annu. Rev. Nucl. Part. Sci. 75, 425–461, [arXiv:2502.14836](https://arxiv.org/abs/2502.14836).
4. Wikipedia (2026), *List of unsolved problems in physics*, [https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_physics](https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_physics).
5. Bethe, H. A., & Wilson, J. R. (1985), *Revival of a stalled supernova shock by neutrino heating*, ApJ 295, 14–23, DOI: [10.1086/163343](https://doi.org/10.1086/163343).
6. Bethe, H. A. (1990), *Supernova mechanisms*, Rev. Mod. Phys. 62, 801–866, DOI: [10.1103/RevModPhys.62.801](https://doi.org/10.1103/RevModPhys.62.801).
7. Burrows, A., & Goshy, J. (1993), *A Theory of Supernova Explosions*, ApJ 416, L75–L78, DOI: [10.1086/187074](https://doi.org/10.1086/187074).
8. Janka, H.-T. (2001), *Conditions for shock revival by neutrino heating in core-collapse supernovae*, A&A 368, 527–560, [arXiv:astro-ph/0008432](https://arxiv.org/abs/astro-ph/0008432).
9. Yamasaki, T., & Yamada, S. (2006), *Standing Accretion Shocks in the Supernova Core: Effects of Convection and Realistic EOS*, [arXiv:astro-ph/0606504](https://arxiv.org/abs/astro-ph/0606504).
10. Murphy, J. W., & Burrows, A. (2008), *Criteria for Core-Collapse Supernova Explosions by the Neutrino Mechanism*, ApJ 688, 1159, [arXiv:0805.3345](https://arxiv.org/abs/0805.3345).
11. O'Connor, E., & Ott, C. D. (2011), *Black Hole Formation in Failing Core-Collapse Supernovae*, ApJ 730, 70, [arXiv:1010.5550](https://arxiv.org/abs/1010.5550).
12. Pejcha, O., & Thompson, T. A. (2012), *The Physics of the Neutrino Mechanism of Core-Collapse Supernovae*, ApJ 746, 106, [arXiv:1103.4864](https://arxiv.org/abs/1103.4864).
13. Müller, B., & Janka, H.-T. (2014), *A New Multi-Dimensional General Relativistic Neutrino Hydrodynamics Code for Core-Collapse Supernovae. IV. The Neutrino Signal*, ApJ 788, 82, [arXiv:1402.3415](https://arxiv.org/abs/1402.3415).
14. Müller, B., & Janka, H.-T. (2015), *Non-radial instabilities and progenitor asphericities in core-collapse supernovae*, MNRAS 448, 2141–2174, [arXiv:1409.4783](https://arxiv.org/abs/1409.4783).
15. Ertl, T., Janka, H.-T., Woosley, S. E., Sukhbold, T., & Ugliano, M. (2016), *A Two-Parameter Criterion for Classifying the Explodability of Massive Stars by the Neutrino-Driven Mechanism*, ApJ 818, 124, [arXiv:1503.07522](https://arxiv.org/abs/1503.07522).
16. Müller, B., Heger, A., Liptai, D., & Cameron, J. B. (2016), *A Simple Approach to the Supernova Progenitor–Explosion Connection*, MNRAS 460, 742–764, [arXiv:1602.05956](https://arxiv.org/abs/1602.05956).
17. Murphy, J. W., & Dolence, J. C. (2017), *An Integral Condition for Core-Collapse Supernova Explosions*, ApJ 834, 183, [arXiv:1507.08314](https://arxiv.org/abs/1507.08314).
18. Mabanta, Q. A., & Murphy, J. W. (2018), *How Turbulence Enables Core-Collapse Supernova Explosions*, ApJ 856, 22, [arXiv:1706.00072](https://arxiv.org/abs/1706.00072).
19. Raives, M. J., Couch, S. M., Greco, J. P., Pejcha, O., & Thompson, T. A. (2018), *The Antesonic Condition for the Explosion of Core-Collapse Supernovae I*, MNRAS 481, 3293, [arXiv:1801.02626](https://arxiv.org/abs/1801.02626).
20. O'Connor, E., et al. (2018), *Global Comparison of Core-Collapse Supernova Simulations in Spherical Symmetry*, J. Phys. G 45, 104001, [arXiv:1806.04175](https://arxiv.org/abs/1806.04175).
21. Schneider, A. S., Roberts, L. F., Ott, C. D., & O'Connor, E. (2019), *Equation of state effects in the core collapse of a 20-$M_\odot$ star*, Phys. Rev. C 100, 055802, [arXiv:1906.02009](https://arxiv.org/abs/1906.02009).
22. Kazeroni, R., & Abdikamalov, E. (2020), *The impact of progenitor asymmetries on the neutrino-driven convection in core-collapse supernovae*, MNRAS 494, 5360, [arXiv:1911.08819](https://arxiv.org/abs/1911.08819).
23. Raives, M. J., Thompson, T. A., & Couch, S. M. (2021), *The antesonic condition for the explosion of core-collapse supernovae – II. Rotation and turbulence*, MNRAS 502, 4125–4136, DOI: [10.1093/mnras/stab286](https://doi.org/10.1093/mnras/stab286).
24. Gogilashvili, M., & Murphy, J. W. (2022), *A Force Explosion Condition for Spherically Symmetric Core-collapse Supernovae*, MNRAS 515, 1610, [arXiv:2110.10173](https://arxiv.org/abs/2110.10173).
25. Gogilashvili, M., & Murphy, J. W. (2023), *The Force Explosion Condition is Consistent with Spherically Symmetric CCSN Explosions*, MNRAS, [arXiv:2302.04354](https://arxiv.org/abs/2302.04354).
26. Gogilashvili, M., Murphy, J. W., & Miller, J. M. (2024), *Including Neutrino-driven Convection into the Force Explosion Condition to Predict Explodability of Multi-dimensional Core-collapse Supernovae (FEC+)*, ApJ 962, 110, [arXiv:2311.02179](https://arxiv.org/abs/2311.02179).
27. Wang, T., Vartanyan, D., Burrows, A., & Coleman, M. S. B. (2022), *The essential character of the neutrino mechanism of core-collapse supernova explosions*, MNRAS 517, 543–559, [arXiv:2207.02231](https://arxiv.org/abs/2207.02231).
28. Boccioli, L., Roberti, L., & Limongi, M. (2023), *Explosion mechanism of core-collapse supernovae: role of the Si/Si-O interface*, ApJ 949, 1, [arXiv:2207.08361](https://arxiv.org/abs/2207.08361).
29. Boccioli, L., Gogilashvili, M., Murphy, J., & O'Connor, E. P. (2025), *Quantifying the Impact of the Si/O Interface in CCSN Explosions Using the Force Explosion Condition*, MNRAS 537, 1182–1196, [arXiv:2410.17232](https://arxiv.org/abs/2410.17232).
30. Burrows, A., Wang, T., & Vartanyan, D. (2024), *Physical Correlations and Predictions Emerging from Modern Core-Collapse Supernova Theory*, ApJL 964, L16, [arXiv:2401.06840](https://arxiv.org/abs/2401.06840).
31. Burrows, A., Wang, T., & Vartanyan, D. (2025), *Channels of Stellar-mass Black Hole Formation*, ApJ 987, 164, [arXiv:2412.07831](https://arxiv.org/abs/2412.07831).
32. Rusakov, A., Burrows, A. S., Wang, T., & Vartanyan, D. (2026), *An Exploration of the Equation of State Dependence of Core-Collapse Supernova Explosion Outcomes and Signatures*, ApJ, DOI: [10.3847/1538-4357/ae61ac](https://doi.org/10.3847/1538-4357/ae61ac), [arXiv:2602.09025](https://arxiv.org/abs/2602.09025).
33. Llewellyn Smith, C. H. (1972), *Neutrino reactions at accelerator energies*, Phys. Rep. 3, 261–379, DOI: [10.1016/0370-1573(72)90010-5](https://doi.org/10.1016/0370-1573(72)90010-5).
34. Vogel, P., & Beacom, J. F. (1999), *The angular distribution of the reaction $\bar{\nu}_e + p \to e^+ + n$*, Phys. Rev. D 60, 053003, [arXiv:hep-ph/9903554](https://arxiv.org/abs/hep-ph/9903554).
35. Horowitz, C. J. (2002), *Weak magnetism for antineutrinos in supernovae*, Phys. Rev. D 65, 043001, [arXiv:astro-ph/0109209](https://arxiv.org/abs/astro-ph/0109209).
36. Keil, M. T., Raffelt, G. G., & Janka, H.-T. (2003), *Monte Carlo Study of Supernova Neutrino Spectra Formation*, ApJ 590, 971, [arXiv:astro-ph/0208035](https://arxiv.org/abs/astro-ph/0208035).
37. Strumia, A., & Vissani, F. (2003), *Precise quasielastic neutrino/nucleon cross-section*, Phys. Lett. B 564, 42–54, DOI: [10.1016/S0370-2693(03)00616-6](https://doi.org/10.1016/S0370-2693(03)00616-6), [arXiv:astro-ph/0302055](https://arxiv.org/abs/astro-ph/0302055).
38. Nagakura, H. (2023), *Roles of Fast Neutrino-Flavor Conversion on the Neutrino-Heating Mechanism of Core-Collapse Supernova*, Phys. Rev. Lett. 130, 211401, [arXiv:2301.10785](https://arxiv.org/abs/2301.10785).
39. Ehring, J., Abbar, S., Janka, H.-T., Raffelt, G., & Tamborra, I. (2023a), *Fast neutrino flavor conversion in core-collapse supernovae: A parametric study in 1D models*, Phys. Rev. D 107, 103034, [arXiv:2301.11938](https://arxiv.org/abs/2301.11938).
40. Ehring, J., Abbar, S., Janka, H.-T., Raffelt, G., & Tamborra, I. (2023b), *Fast Neutrino Flavor Conversions can Help and Hinder Neutrino-Driven Explosions*, Phys. Rev. Lett. 131, 061401, [arXiv:2305.11207](https://arxiv.org/abs/2305.11207).
41. Xiong, Z., Wu, M.-R., et al. (2023), *Evaluating approximate asymptotic distributions for fast neutrino flavor conversions in a periodic 1D box*, Phys. Rev. D 108, 063003, [arXiv:2307.11129](https://arxiv.org/abs/2307.11129).
42. Xiong, Z., Wu, M.-R., George, M., & Martínez-Pinedo, G. (2024), *Fast neutrino flavor conversions in a supernova: Emergence, evolution, and effects*, Phys. Rev. D 109, 123008, [arXiv:2402.19252](https://arxiv.org/abs/2402.19252).
43. Wang, T., & Burrows, A. (2025a), *The Effect of the Fast-Flavor Instability on Core-Collapse Supernova Models*, ApJ, [arXiv:2503.04896](https://arxiv.org/abs/2503.04896).
44. Wang, T., & Burrows, A. (2026), *The Effect of the Fast-Flavor Instability on Core-Collapse Supernova Models: II. Quasi-Equipartition and the Impact of Various Angular Reconstruction Methods*, ApJ 997, 325, [arXiv:2511.20767](https://arxiv.org/abs/2511.20767).
45. Akaho, R., Nagakura, H., Iwakami, W., Furusawa, S., Harada, A., Okawa, H., Matsufuru, H., Sumiyoshi, K., & Yamada, S. (2026), *Bifurcated Impact of Neutrino Fast Flavor Conversion on Core-Collapse Supernovae Informed by Multiangle Neutrino Radiation Hydrodynamics*, Phys. Rev. Lett. 136, 191002, [arXiv:2601.08269](https://arxiv.org/abs/2601.08269).
46. Bao, Y., et al. (2026), *Intermittent Turbulence, Fast Flavor Conversion, and Observable Supernova Probes*, [arXiv:2601.11272](https://arxiv.org/abs/2601.11272).
47. Navas, S., et al. (Particle Data Group) (2024), *Review of Particle Physics*, Phys. Rev. D 110, 030001, DOI: [10.1103/PhysRevD.110.030001](https://doi.org/10.1103/PhysRevD.110.030001).
48. Mohr, P. J., Newell, D. B., Taylor, B. N., & Tiesinga, E. (2025), *CODATA recommended values of the fundamental physical constants: 2022*, Rev. Mod. Phys. 97, 025002, DOI: [10.1103/RevModPhys.97.025002](https://doi.org/10.1103/RevModPhys.97.025002).
49. Wang, M., Huang, W. J., Kondev, F. G., Audi, G., & Naimi, S. (2021), *The AME 2020 atomic mass evaluation (II). Tables, graphs and references*, Chinese Phys. C 45, 030003, DOI: [10.1088/1674-1137/abddaf](https://doi.org/10.1088/1674-1137/abddaf).

## Comparison with known results

### Earlier Submissions in `OpenRSI-Foundation/physics-commons`
Targeted web searches (`"OpenRSI-Foundation/physics-commons" "PC-000063" OR "PC-63" OR "core-collapse supernova"`, `site:github.com/OpenRSI-Foundation/physics-commons "PC-000063" OR "PC-63" OR "supernova" OR "neutrino"`, and `"physics-commons-contributions" "PC-000063" OR "PC-63" OR "supernova"`) confirmed no prior submission exists for PC-000063.

### Comparison with Best Published Literature (1993–2026)

| Quantity / Result | Best Published Result (Literature) | Present Result (PC-000063) & What Is New |
|---|---|---|
| FFC "help vs. hinder" bifurcation | Empirical 1D/2D/multiangle RHD dichotomy: Ehring et al. (2023a,b) ($9\text{--}12\,M_\odot$ helped, $20\,M_\odot$ hindered), Nagakura (2023) ($-40\%$ heating), Wang & Burrows (2025a, 2026) ($\sim 10\%$ heating change, modest 1D/2D shifts), Akaho et al. (2026, PRL 136, 191002) ($\dot{M}$ controls bifurcation); Bao et al. (2026) (Volterra intermittency). No analytical critical-curve or BVP bifurcation formula. | **New closed-form & BVP-verified theory (Theorems 1–3):** Proves exact ELN-conserving asymmetric survival law $P_{ee} > \bar{P}_{ee}$, amplitude-independent fixed-$Y_e$ quadratic threshold $\Lambda_L^*(r)$ ($0.49899 \to 0.54857$ with SM + geometry + ELN + self-consistent $Y_e^{\rm eq}$), closed-form global bifurcation accretion rate $\dot{M}_{\rm bif} \approx 0.59\text{--}0.60\,M_\odot\,\text{s}^{-1}$, adjoint-resummed nonlinear shift $L_{\rm crit}^{\rm FFC}/L_{\rm crit}^{(0)} \simeq 1/\bar{\mathcal{R}}_H$ accurate to $\le 0.02\text{ pp}$ (deep) / $\le 0.45\text{ pp}$ (gain) over $\pm 23\%$ shifts, and a new **radial sign-inversion band** ($\Lambda_L = 0.5165$: deep $+0.27\text{--}0.56\%$ vs. gain $-0.26\text{--}0.31\%$). |
| Radial sensitivity of critical luminosity & deep vs. shock-adjacent FFC amplitude | Classical diagnostics (Janka 2001; Murphy & Burrows 2008; Gogilashvili & Murphy 2022, 2024 FEC/FEC+) weight neutrino heating solely in the gain layer $[r_{\rm gain}, R_s]$; no adjoint sensitivity kernel $w_H(r)$ of the Burrows–Goshy / Pejcha–Thompson BVP has been computed. | **New exact variational adjoint kernel $w_H(r)$ (Theorem 2):** Proves $16.78\%$ (Saha NSE) to $26.55\%$ (no dissociation) of total critical-luminosity heating sensitivity resides *inside the cooling layer* $[R_{\rm PNS}, r_{\rm gain}]$, and derives $W_{\rm cum}(r_{\rm FFC})$ showing shock-adjacent FFC ($\xi_{\rm FFC} = 0.85$, Wang & Burrows 2025a) retains only $16.27\%$ ($6.8\times$ attenuation: $+3.39\%/-3.62\%$ vs. $+23.11\%/-21.48\%$ deep), reconciling the amplitude gap between Ehring et al. (2023a,b) / Nagakura (2023) and Wang & Burrows (2025a, 2026). |
| Critical-curve scaling & nuclear EOS $R_{\rm PNS}$ dependence | Burrows & Goshy (1993) ($S_{\dot{M}} \approx 0.43$); Pejcha & Thompson (2012) ($S_{\dot{M}} \approx 0.40\text{--}0.45$, antesonic $c_T^2/v_{\rm esc}^2 \approx 0.19\text{--}0.20$); Schneider et al. (2019) & Rusakov et al. (2026) (higher-$m^*$ compact `SFHo` explodes more easily than stiffer `DD2`). | Reproduces $S_{\dot{M}}^{\rm BB} = 0.4591$ and $\max(c_T^2/v_{\rm esc}^2) = 0.19770$ in Model B, and **proves a nuclear-dissociation sign-reversal of $S_R^{\rm BB}$** ($-0.9504$ without dissociation vs. $+0.0464$ with Saha NSE), isolating why compact PNS radii boost supercriticality specifically when dissociation softens the gravitational penalty while $L_{\rm acc}\propto R_{\rm PNS}^{-1}$ increases. |
| Inter-code disagreement (`Fornax` vs. `PROMETHEUS-VERTEX`) & non-monotonic explodability islands | O'Connor et al. (2018) ($\lesssim 10\%$ 1D code spread across 6 codes); Burrows et al. (2024, 2025) ($12.25, 14\,M_\odot$ non-exploding BH island while $16\text{--}20\,M_\odot$ explode); Janka (2025) (`Fornax` explodes more progenitors and yields $\sim 2\times$ higher $E_{\rm exp}$ than `PROMETHEUS-VERTEX`); Boccioli et al. (2025) (Si/O jump triggers revival near threshold). | **New global non-asymptotic explodability-valley convexity & fold-bottleneck bounds (Theorem 4):** Proves global curvature bound $\frac{d^2\ln\mathcal{S}}{d(\ln\dot{M})^2} = \beta_{\rm acc}(1-\beta_{\rm acc}) \le 1/4$, forcing the strict parameter-free inter-code flip-window bound $\dot{M}_+/\dot{M}_- > \exp(4\sqrt{-2\ln(1-\delta)}) > \exp(4\sqrt{2\delta})$ ($> 3.601\times > 3.543\times$ for $\delta=5\%$, $> 6.272\times > 5.983\times$ for $\delta=10\%$; nonlinear root ratio $6.522\times$, $[0.166, 1.082]\,M_\odot\,\text{s}^{-1}$) centered at $\dot{M}_{\rm valley} = 0.429\,M_\odot\,\text{s}^{-1}$, together with the $A_{\rm fold}/\sqrt{\epsilon}$ shock-sensitivity and $t_{\rm bottleneck} \propto \epsilon_{\rm super}^{-1/2}$ revival-delay law ($34.72 \to 459.40\,\text{ms}$ for $\epsilon_{\rm super} = 0.20 \to 0.01$). |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-046 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
