# PC-760: Experimental discrimination of stochastic quantum radiation reaction

## Result

We establish a rigorous information-theoretic and strong-field QED framework for discriminating **quantum-stochastic (QS)** radiation reaction (LCFA linear Boltzmann / discrete photon-recoil dynamics) from **quantum-continuous (QC)** radiation reaction (semiclassical continuous damping with the QED Gaunt factor $g(\chi)$) under unknown, shot-varying three-dimensional (3D) laser–electron overlap distributions $p(a)$ and correlated beam/spectrometer/theory uncertainties. Our construction yields four main results:

1. **Exact Non-Identifiability of Marginal Electron Spectra & Calibrated Straggling Bound (Theorem 1):** For a mono-energetic beam colliding with a linearly polarized Gaussian laser pulse, the QC energy-loss map $a \mapsto \Phi_{\rm QC}(\gamma_0; a)$ is a strictly decreasing $C^\infty$ diffeomorphism $[0,\infty)\to(0,\gamma_0]$. Consequently, for any QS post-collision electron distribution $f_e^{\rm QS}(\gamma_f)$, the unique pushforward intensity distribution $p_{\rm QC}^\star(a) = f_e^{\rm QS}(\Phi_{\rm QC}(\gamma_0; a))|\partial\Phi_{\rm QC}/\partial a|$ reproduces $f_e^{\rm QS}$ pointwise identically ($\inf_p D_{\rm KL}(f_e^{\rm QS}\|f_e^{\rm QC}[p]) = 0$). For $E_0=1\text{ GeV}$, $a_0=15$, $T=30\text{ fs}$, $p_{\rm QC}^\star(a)$ (median $a=14.43$, 95th percentile $a=26.86$) matches the QS electron spectrum to $L_1 = 7.16\times 10^{-4}$ and total bulk photon yield ($>10\text{ MeV}$) to $0.9904\times$, while leaving a $1.91\times$ ($>500\text{ MeV}$) and $5.35\times$ ($>600\text{ MeV}$) hard-gamma excess. For finite-spread beams ($\sigma_0/E_0=1\text{–}15\%$), marginal electron-only discriminability collapses to $\Delta_{\min,e}=0.000\sigma$ ($N_{5\sigma}=\infty$) once the allowed peak-field headroom reaches $\rho_a = a_{\max}/a_0 \gtrsim 4$; conversely, an independent peak-field calibration $a\le a_{\max}$ induces an overlap-invariant Data Processing Inequality lower bound $D_{\rm KL}\ge d_{\rm KL}(W_{\rm strag}(\gamma_c)\|q_{\max}(\gamma_c;a_{\max}))$ (yielding $1.3738\text{ nats/e}^-$ at $a_{\max}=16.5$, $\sigma_0=2\%$).

2. **Leading-Edge Radiative Capping & 2D Concave Envelope Violation (Theorem 2):** In a Gaussian pulse of duration $T$ (with $s_\phi = \omega_L T / \sqrt{4\ln 2}$), continuous leading-edge cooling strictly caps the maximum quantum parameter reachable by a continuous trajectory regardless of peak laser amplitude $a$: classically, $\chi_{\max}^{\rm CL}(a)$ satisfies an exact closed-form transcendental equation matching ODE integration to $<5\times 10^{-4}$ across $a\in[10,1000]$ and grows only as $(\ln a)^{1/4}$; under QC, Gaunt suppression $g(\chi)\propto \chi^{-4/3}$ relaxes this only to $\chi_{\max}^{\rm QC}(a)\propto (\ln a)^{3/4}$, whereas straggling QS electrons survive to the pulse peak with $\chi_0\propto a^1$ ($18.75\times$ higher than $\chi_{\max}^{\rm QC}$ at $a=1000$). Combined with kinematic dilution once $\gamma_{\rm QC}(\phi)<s_c\gamma_0$, every 3D QC overlap mixture $p(a)\in\mathcal{P}([0,a_{\max}])$ is confined beneath the upper concave envelope $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ in the $(\Delta E, N_\gamma(>s_c E_0))$ plane. For $\chi_0\ge 0.30$, QS strictly violates $\mathcal{U}_{\rm QC}$ even for unconstrained $a\in[0,100\text{–}200]$: $Y_{\rm QS}/\mathcal{U}_{\rm QC}^{\rm FREE} = 2.07\times$ (LWFA $1\text{ GeV}, a_0=25$), $1.54\times$ (LWFA $2\text{ GeV}, a_0=15$), $1.68\times$ (SLAC E-320 $10\text{ GeV}, a_0=6$), and $1.61\times$ (DESY LUXE $16.5\text{ GeV}, a_0=6$, where $Y_{\rm QC}(a)/\Delta E_{\rm QC}(a)$ peaks at $a^\star=8.57$, drops by $>15\%$ at higher $a$, and remains strictly below its $a^\star=8.57$ peak out to $a=200$).

3. **Minimax-Optimal Overlap-Invariant Linear Witness, Facility Phase Diagrams & Arbitrary-Chirp Phase Transition (Theorem 3):** Because the QC prediction set $\mathcal{C}_{\rm QC} = \{\boldsymbol{\mu}_{\rm QC}[p] : p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])\}$ is convex, exact Hilbert-space projection in the full correlated uncertainty metric $\Sigma_{\rm total}^{-1}$ (incorporating statistics, pre-collision $\delta\mu_0,\delta\sigma_0$, spectrometer $C_e E^2$, gamma normalization/energy-scale calibration, $\delta T=\pm 5\%$, and Blackburn 2025 NLO beyond-LCFA theory error) via Wolfe's Minimum-Norm-Point (MNP) algorithm yields a closed-form unit-variance linear witness $T(\mathbf{y})$ guaranteeing $\mathbb{E}_{{\rm QC},p}[T]\le 0$ for *every* shot-varying 3D overlap $\{p_t(a)\}_{t=1}^N$. Joint electron plus energy-resolved hard-gamma spectroscopy exhibits **super-additive synergy** that breaks the free-overlap degeneracy across all near-term facilities ($\Delta_{\min}^{\rm T3} = 2.760\sigma$ [$N_{5\sigma}=4$] at $1\text{ GeV}$ LWFA; $7.489\sigma$ [$N_{5\sigma}=1$] at $2\text{ GeV}$ LWFA; $9.702\sigma$ [$N_{5\sigma}=1$] at E-320; $11.414\sigma$ [$N_{5\sigma}=1$] at LUXE, even while electron-only gives $0.000\sigma$), survives severe 3D beam size ($\sigma_r/w_0=1.5\to 3.965\sigma, N_{5\sigma}=2$) and misalignment ($r_d/w_0=1.0\to 5.717\sigma, N_{5\sigma}=1$), and identifies a critical gamma-spectrometer upper reach $\omega_{\max}/E_0 \approx 0.55\text{–}0.65$ capturing $>98\%$ of overlap-invariant Fisher information. Extending Wolfe-MNP to the exact **Minkowski sum** over energy-slice overlaps $\pi(\gamma_0,a)$ reveals a sharp **arbitrary-chirp phase transition**: unconstrained energy-position chirp collapses broadband low-$\chi_0$ free-overlap discrimination to $0.000\sigma$ (Los 2026, $\sigma_0=7\%$) and $0.006\sigma$ (LWFA $1\text{ GeV}, \sigma_0=5\%$), but is defeated completely either by $10\%$ peak-$a_0$ calibration ($36.569\sigma$, $N_{5\sigma}=1$) or by operating at $\chi_0\gtrsim 0.35$ ($5.698\sigma$ at $2\text{ GeV}$ LWFA, $13.206\sigma$ at E-320, $10.857\sigma$ at LUXE; all $N_{5\sigma}=1$).

4. **Quantitative Audit of Los et al. (2026):** We separate the two causes of the inconclusive $B_{\rm QS/QC}=1.029$ ($B_{\rm QS/CL}=17.612$, $B_{\rm QC/CL}=17.123$) reported by Los et al. (*Nature Communications* 17, 1157, 2026): (i) physical headroom degeneracy ($\rho_a\approx 3.5$ flat prior $a_0\in[0.1,35]$ plus a bulk CsI calorimeter with no hard-gamma resolution gives $\Delta_{\min}^{\rm T2}=0.330\sigma$ unchirped and $0.000\sigma$ under arbitrary chirp, directly explaining why their QC fits inflated $\sigma_{a_0}$ by $1.6\text{–}3.1\times$ relative to QS on Shots 1, 5, and 9); and (ii) two defects in their published inference formulation (`arXiv:2406.19420` Eq. (9) and `Bayesian_Inference_RR2021.py` L718 & L749)—a sign error `(up + down)/2` inflating electron error to $94.9\%$ instead of $6.0\%$ at $800\text{ MeV}$, combined with `np.mean` averaging over spectral bins—which suppress the electron $\Delta\chi^2$ by $53.3\times$ per bin and $1067\times$ over 20 resolution elements.

## Claim

`partial result`

This work provides a rigorous theoretical, information-theoretic, and computational construction—including identifiability theorems, analytical radiative-capping asymptotics, minimax overlap-invariant witnesses, facility-calibrated experimental design bounds, and a quantitative audit of the 2026 Gemini benchmark—all validated against LCFA Boltzmann and independent carrier-resolved $\sin(\phi)$ Monte Carlo simulations. **Physical laboratory execution achieving $5\sigma$ experimental discrimination between QS and QC remains open**, as no new physical laser–electron beam experiment was performed.

## Which open part

Problem **PC-000760** asks for a statistically significant experimental discrimination between stochastic quantum radiation reaction (QS) and continuous quantum-corrected energy loss (QC) in strong-field laser–electron collisions ($\chi\sim 0.1\text{–}1$) when shot-to-shot collision-overlap and pre-collision electron-spectrum uncertainties are present—the exact obstacle identified as open in the final discussion of Los et al. (2026) and earlier in Neitz & Di Piazza (2013), Blackburn et al. (2014), and Poder et al. (2018).

We resolve the **theoretical identifiability, statistical methodology, and quantitative experimental-design sub-problems**:
- We prove *why* marginal electron spectra and bulk calorimeters cannot separate QS from QC without independent peak-intensity bounds (reconciling optimistic 1D shot-count estimates such as Arran et al. 2019 with the inconclusive 3D result of Los et al. 2026).
- We construct an explicit, overlap-invariant, nuisance-marginalized optimal test statistic $T(\mathbf{y})$ with exact worst-case Type-I error control under arbitrary shot-varying 3D overlaps (and arbitrary energy-position chirps), bypassing parametric overlap-fitting degeneracies.
- We establish quantitative hardware specifications (headroom $\rho_a$, spectrometer reach $\omega_{\max}/E_0$, transverse overlap $\sigma_r/w_0$, pointing jitter $r_d/w_0$, beam spread $\sigma_0/E_0$, and minimum shot count $N_{5\sigma}$) for four real experimental platforms (Gemini-class LWFA, upgraded $1\text{–}2\text{ GeV}$ LWFA, SLAC E-320, and DESY LUXE).

The **remaining open part** is physical realization: deploying an energy-resolving hard-gamma spectrometer ($\omega_{\max}\gtrsim 0.55 E_0$) jointly with an electron spectrometer (or achieving $\le 10\%$ independent peak-$a_0$ calibration) on an operating high-$\chi$ laser–electron beamline and recording $N\ge N_{5\sigma}$ shots to observe $Z_N \ge 5$ in laboratory data.

## Derivation

### 1. Strong-Field QED LCFA Kinetic & Semiclassical Equations

Consider an ultrarelativistic electron ($\gamma \gg a_0 \gg 1$) colliding head-on with a linearly polarized Gaussian plane-wave pulse $a(\phi) = a_0 f_{\rm env}(\phi)\sin\phi$, where $\phi = k_L\cdot x$ is the laser phase, $f_{\rm env}(\phi) = \exp[-2\ln 2\,(\phi/\tau)^2]$ ($\tau = \omega_L T$ for intensity FWHM duration $T$), and the instantaneous quantum nonlinearity parameter is $\chi(\phi,\gamma) = 2(\hbar\omega_L/m_e c^2)\,|a(\phi)|\,\gamma$. Within the Local Constant Field Approximation (LCFA, $a_0\gg 1$, neglecting Breit–Wheeler pair creation for $\chi\lesssim 1$), the instantaneous differential photon emission probability per unit laser phase and fractional photon energy $s = \omega/(m_e c^2 \gamma) \in (0,1)$ is the Ritus–Nikishov rate:
$$\frac{d^2 P}{d\phi\,ds} = \frac{\alpha}{2\sqrt{3}\pi\,(\hbar\omega_L/m_e c^2)\,\gamma}\,F(\chi,s), \qquad F(\chi,s) = \left(1 - s + \frac{1}{1-s}\right)K_{2/3}(\xi) - \int_\xi^\infty K_{1/3}(t)\,dt,$$
with $\xi = \frac{2s}{3\chi(1-s)}$.

**Exact 1D Cycle-Averaging Factorization:** For a linearly polarized pulse with $\tau \gg 1$, averaging $F(\chi_{\rm peak}\sin\theta, s)$ over the carrier half-cycle $\theta\in[0,\pi/2]$ (where $\chi_{\rm peak}(\phi,\gamma) = 2(\hbar\omega_L/m_e c^2)\,a_0 f_{\rm env}(\phi)\,\gamma$) admits an exact separation because $(1-s+(1-s)^{-1})$ is independent of $\theta$:
$$\bar{F}(\chi_{\rm peak}, s) = \left(1 - s + \frac{1}{1-s}\right)\bar{K}_{2/3}(\xi_{\rm peak}) - \overline{\int K_{1/3}}(\xi_{\rm peak}), \qquad \xi_{\rm peak} = \frac{2s}{3\chi_{\rm peak}(1-s)},$$
where $\bar{K}_{2/3}(\xi_p) = \frac{2}{\pi}\int_0^{\pi/2} K_{2/3}(\xi_p/\sin\theta)\,d\theta$ and $\overline{\int K_{1/3}}(\xi_p) = \frac{2}{\pi}\int_0^{\pi/2}\!\int_{\xi_p/\sin\theta}^\infty K_{1/3}(t)\,dt\,d\theta$ depend solely on the single scalar $\xi_{\rm peak}$.

Under **quantum-stochastic (QS)** dynamics, the electron density $f(\gamma,\phi)$ obeys the linear Boltzmann equation (Neitz & Di Piazza 2013; Niel et al. 2018)
$$\frac{\partial f(\gamma,\phi)}{\partial\phi} = \int_\gamma^\infty d\gamma'\,W(\gamma'\to\gamma;\phi)\,f(\gamma',\phi) - f(\gamma,\phi)\int_0^\gamma d\omega\,W(\gamma\to\gamma-\omega;\phi),$$
with $W(\gamma'\to\gamma;\phi) = \frac{\alpha}{2\sqrt{3}\pi(\hbar\omega_L/m_e c^2)\gamma'^2}\bar{F}(\chi_{\rm peak}(\phi,\gamma'), 1-\gamma/\gamma')$, and emitted photon spectrum
$$\frac{dN_\gamma^{\rm QS}}{d\omega} = \int_{-\infty}^\infty d\phi \int_{\omega}^\infty d\gamma\, f(\gamma,\phi)\,W(\gamma\to\gamma-\omega;\phi).$$
Under **quantum-continuous (QC)** dynamics, discrete jumps are replaced by deterministic drift with the exact QED Gaunt factor $g(\chi) = \frac{\sqrt{3}}{2\pi\chi^2}\int_0^1 s F(\chi,s)\,ds = \tilde{M}_1(\chi)$ (Blackburn 2024 Eq. (9)):
$$\frac{d\gamma}{d\phi} = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\,\bar{P}_{\rm cyc}(\chi_{\rm peak}(\phi,\gamma)), \qquad \bar{P}_{\rm cyc}(\chi_p) = \frac{2}{\pi}\int_0^{\pi/2} (\chi_p\sin\theta)^2 g(\chi_p\sin\theta)\,d\theta,$$
defining a deterministic flow map $\gamma_f = \Phi_{\rm QC}(\gamma_0; a)$ and continuous photon emission along the deterministic trajectory $\gamma_{\rm QC}(\phi;\gamma_0,a)$:
$$\frac{dN_\gamma^{\rm QC}}{d\omega}(\gamma_0;a) = \int_{-\infty}^\infty d\phi\,W\!\left(\gamma_{\rm QC}(\phi)\to\gamma_{\rm QC}(\phi)-\omega;\,\phi,a\right)\,\mathbf{1}\{\omega < \gamma_{\rm QC}(\phi)\}.$$
A 3D collision geometry (finite beam radius $\sigma_r$, transverse offset $r_d$, longitudinal focal offset $Z_d$, bunch duration $\tau_e$) induces an intra-shot probability distribution $p(a)\in\mathcal{P}([0,a_{\max}])$ over effective peak amplitudes experienced by individual electrons. For an unchirped beam with initial spectrum $f_0(\gamma_0)$, the observable expectations are linear convex mixtures of fixed-$a$ responses:
$$f_e^{\rm QC}[p](\gamma_f) = \int_0^{a_{\max}} f_e^{\rm QC}(\gamma_f;a)\,dp(a), \qquad \frac{dN_\gamma^{\rm QC}[p]}{d\omega} = \int_0^{a_{\max}} \frac{dN_\gamma^{\rm QC}}{d\omega}(a)\,dp(a).$$

---

### 2. Proof of Theorem 1 (Electron-Only Non-Identifiability & Calibrated Straggling Bound)

**Theorem 1(a) (Exact Non-Identifiability):** *Fix $\gamma_0 > 1$ and laser pulse duration $T>0$. Let $f_e^{\rm QS}(\gamma_f)$ be any continuous post-collision electron PDF supported on $(1,\gamma_0)$ generated by QS dynamics. Under QC dynamics with unconstrained intra-shot amplitude distribution $p\in\mathcal{P}([0,\infty))$, there exists a unique probability density $p_{\rm QC}^\star(a)$ such that $f_e^{\rm QC}[p_{\rm QC}^\star](\gamma_f) = f_e^{\rm QS}(\gamma_f)$ identically for all $\gamma_f\in(1,\gamma_0)$; hence $\inf_{p\in\mathcal{P}([0,\infty))} D_{\rm KL}(f_e^{\rm QS}\,\|\,f_e^{\rm QC}[p]) = 0$.*

*Proof:* Because $\bar{P}_{\rm cyc}(\chi_p) > 0$ is smooth and strictly increasing in $\chi_p$ for all $\chi_p > 0$ (since $d[\chi^2 g(\chi)]/d\chi > 0$ everywhere—asymptotically $2\chi$ for $\chi\ll 1$ and $\propto \chi^{-1/3}>0$ for $\chi\gg 1$), differentiating the QC ODE with respect to $a$ gives the variational equation
$$\frac{d}{d\phi}\left(\frac{\partial\gamma}{\partial a}\right) = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\,\bar{P}_{\rm cyc}'(\chi_p)\,\left[2\frac{\hbar\omega_L}{m_e c^2} f_{\rm env}(\phi)\left(\gamma + a\frac{\partial\gamma}{\partial a}\right)\right], \qquad \left.\frac{\partial\gamma}{\partial a}\right|_{\phi=-\infty}=0.$$
By the integrating-factor solution, $\frac{\partial\gamma}{\partial a}(\phi) < 0$ strictly for all $\phi$ with $f_{\rm env}>0$ and all $a>0$. Moreover $\Phi_{\rm QC}(\gamma_0;0) = \gamma_0$ and $\lim_{a\to\infty}\Phi_{\rm QC}(\gamma_0;a) = 1$ (ultra-relativistic floor). Thus $a \mapsto \Phi_{\rm QC}(\gamma_0;a)$ is a strictly decreasing $C^\infty$ diffeomorphism $[0,\infty)\to(1,\gamma_0]$ with smooth inverse $a = \Phi_{\rm QC}^{-1}(\gamma_f;\gamma_0)$. The pushforward of the probability measure $f_e^{\rm QS}(\gamma_f)\,d\gamma_f$ through $\Phi_{\rm QC}^{-1}$ defines the unique valid density
$$p_{\rm QC}^\star(a) = f_e^{\rm QS}\!\big(\Phi_{\rm QC}(\gamma_0;a)\big)\,\left|\frac{\partial\Phi_{\rm QC}(\gamma_0;a)}{\partial a}\right| \ge 0, \qquad \int_0^\infty p_{\rm QC}^\star(a)\,da = \int_1^{\gamma_0} f_e^{\rm QS}(\gamma_f)\,d\gamma_f = 1,$$
whose image under $\Phi_{\rm QC}(\gamma_0;\cdot)$ equals $f_e^{\rm QS}(\gamma_f)$ identically. $\blacksquare$

**Finite-Spread Extension:** For a smooth pre-collision distribution $f_0(\gamma_0)$ with CDF $F_0$, the exact continuum electron bin mass of QC at fixed $a$ is
$$e_i^{\rm QC}(a) = F_0\!\big(\Phi_{\rm QC}^{-1}(e_{i+1}; a)\big) - F_0\!\big(\Phi_{\rm QC}^{-1}(e_i; a)\big),$$
where $\gamma_0\mapsto \Phi_{\rm QC}(\gamma_0;a)$ is strictly increasing ($\partial\Phi_{\rm QC}/\partial\gamma_0 > 0$). Although finite initial spread $\sigma_0>0$ imposes a minimum width on each atom $f_e^{\rm QC}(\cdot;a)$ via radiative narrowing, stochastic broadening *increases* the post-collision width relative to every single QC atom. Consequently, $f_e^{\rm QS}$ lies strictly inside the convex hull $\mathrm{conv}\{f_e^{\rm QC}(\cdot;a) : a\in[0,a_{\max}]\}$ once $a_{\max}$ provides sufficient headroom ($\rho_a = a_{\max}/a_0 \gtrsim 3.5\text{–}4.0$), making marginal electron-only discrimination vanish numerically ($\Delta_{\min,e}=0.000\sigma$) across all realistic beam spreads ($\sigma_0/E_0=1\text{–}15\%$). Furthermore, because energy conservation fixes $\int \omega\,(dN_\gamma/d\omega)\,d\omega = \langle\gamma_0-\gamma_f\rangle$ and total photon count scales roughly linearly with energy loss for moderate $\chi$, $p_{\rm QC}^\star(a)$ automatically matches bulk calorimeter moments to $\sim 1\%$, explaining why Tier 2 ($e^-$ + bulk $\gamma$) collapses alongside Tier 1!

**Theorem 1(b) (Calibrated Straggling Lower Bound):** *If an independent diagnostic certifies $a\le a_{\max}$ for every electron in the beam, then for any low-energy threshold $\gamma_c < \gamma_0$, define the QS straggling mass $W_{\rm strag}(\gamma_c) = \mathbb{P}_{\rm QS}(\gamma_f \le \gamma_c)$ and the worst-case QC mass $q_{\max}(\gamma_c; a_{\max}) = F_0(\Phi_{\rm QC}^{-1}(\gamma_c; a_{\max}))$. Whenever $W_{\rm strag}(\gamma_c) > q_{\max}(\gamma_c; a_{\max})$, every 3D QC overlap $p\in\mathcal{P}([0,a_{\max}])$ obeys the exact overlap-invariant KL divergence lower bound*
$$\inf_{p\in\mathcal{P}([0,a_{\max}])} D_{\rm KL}\!\big(f_e^{\rm QS}\,\|\,f_e^{\rm QC}[p]\big) \ge d_{\rm KL}\!\big(W_{\rm strag}(\gamma_c)\,\|\,q_{\max}(\gamma_c;a_{\max})\big),$$
*where $d_{\rm KL}(u\|v) = u\ln(u/v) + (1-u)\ln((1-u)/(1-v))$.*

*Proof:* Because $\Phi_{\rm QC}(\gamma_0;a)$ is strictly decreasing in $a$, $\mathbb{P}_{{\rm QC},a}(\gamma_f\le\gamma_c) = F_0(\Phi_{\rm QC}^{-1}(\gamma_c;a)) \le q_{\max}(\gamma_c;a_{\max})$ for all $a\in[0,a_{\max}]$. By linearity, the same inequality holds for every mixture $p\in\mathcal{P}([0,a_{\max}])$: $q[p] = \int \mathbb{P}_{{\rm QC},a}(\gamma_f\le\gamma_c)\,dp(a) \le q_{\max}$. Applying the Data Processing Inequality to the binary indicator $\mathbf{1}\{\gamma_f\le\gamma_c\}$ and using the fact that $v\mapsto d_{\rm KL}(u\|v)$ is strictly decreasing on $(0,u)$ yields $D_{\rm KL}(f_e^{\rm QS}\|f_e^{\rm QC}[p]) \ge d_{\rm KL}(W_{\rm strag}\|q[p]) \ge d_{\rm KL}(W_{\rm strag}\|q_{\max})$. $\blacksquare$

---

### 3. Proof of Theorem 2 (Leading-Edge Radiative Cap & 2D Concave Envelope Violation)

Why cannot QC evade joint electron–photon discrimination by assigning small weight to ultra-high amplitudes $a\gg a_0$ to manufacture hard gamma rays? Two physical mechanisms cap QC's hard-gamma efficiency per unit electron energy loss:

**Proposition 2(a) (Exact Classical & Quantum Leading-Edge Radiative Cap):** *For an electron of initial Lorentz factor $\gamma_0$ entering a Gaussian pulse $f_{\rm env}(\phi) = \exp(-\phi^2/(2s_\phi^2))$ with $s_\phi = \tau/\sqrt{4\ln 2}$ and classical radiation-reaction parameter $R_c = 2\alpha(\hbar\omega_L/m_e c^2) a^2 \gamma_0$:*
1. *Under classical continuous RR ($g\equiv 1$), $\gamma_{\rm CL}(\phi)/\gamma_0 = \left[1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x)\right]^{-1}$ where $x = -\phi/s_\phi$ and $C_{\rm CL} = R_c s_\phi / 3$. The peak quantum parameter experienced along the trajectory is achieved at the unique positive root $x_\star$ of*
   $$x_\star\!\left[1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x_\star)\right] = C_{\rm CL}\,e^{-x_\star^2}, \qquad \chi_{\max}^{\rm CL}(a) = \chi_0\,\frac{e^{-x_\star^2/2}}{1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x_\star)}.$$
   *As $a\to\infty$, $x_\star \sim \sqrt{\ln(C_{\rm CL}/2)}$ and $\chi_0 / \sqrt{R_c} = \sqrt{2\gamma_0(\hbar\omega_L/m_e c^2)/\alpha}$ is **independent of $a$**, yielding the strict logarithmic ceiling*
   $$\chi_{\max}^{\rm CL}(a) \sim \sqrt{\frac{3\gamma_0(\hbar\omega_L/m_e c^2)}{\alpha s_\phi}}\,\left[\ln\!\left(\frac{R_c s_\phi}{6}\right)\right]^{1/4} \propto (\ln a)^{1/4}.$$
2. *Under QC damping, the Gaunt factor satisfies $g(\chi)\sim c_g\chi^{-4/3}$ for $\chi\gg 1$. Replacing $C_{\rm CL}\to C_{\rm CL} g_{\rm eff}(\chi_{\max}^{\rm QC})$ yields $\chi_{\max}^{\rm QC}\sqrt{g_{\rm eff}(\chi_{\max}^{\rm QC})}\sim (\ln a)^{1/4}$, whence*
   $$\chi_{\max}^{\rm QC}(a) \propto (\ln a)^{3/4} \qquad (a\to\infty).$$
3. *By contrast, under QS dynamics, an electron traverses the leading wing without emitting a hard photon with strictly positive straggling survival probability $P_{\rm surv}(a) = \exp[-\int_{-\infty}^0 \Gamma_{\rm hard}(\phi)\,d\phi] > 0$, reaching the pulse peak with un-damped $\chi_{\rm peak}^{\rm strag} = \chi_0 \propto a^1$.*

*Proof:* For classical continuous RR, $d\gamma/d\phi = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\cdot\frac{1}{2}\chi_p^2 = -\frac{2\alpha}{3}(\hbar\omega_L/m_e c^2)a^2\gamma^2 e^{-\phi^2/s_\phi^2}$. Dividing by $\gamma^2$ and integrating from $-\infty$ to $\phi = -x s_\phi$ yields $\gamma_0/\gamma(\phi) = 1 + \frac{R_c s_\phi}{3}\int_x^\infty e^{-t^2}\,dt = 1 + \frac{\sqrt{\pi}}{2}C_{\rm CL}\mathrm{erfc}(x)$. Differentiating $\ln[\chi_{\rm CL}(x)/\chi_0] = -\frac{1}{2}x^2 - \ln[1 + \frac{\sqrt{\pi}}{2}C_{\rm CL}\mathrm{erfc}(x)]$ and setting the derivative to zero immediately produces $x_\star[1 + \frac{\sqrt{\pi}}{2}C_{\rm CL}\mathrm{erfc}(x_\star)] = C_{\rm CL} e^{-x_\star^2}$. Using $\frac{\sqrt{\pi}}{2}\mathrm{erfc}(x)\sim e^{-x^2}/(2x)$ as $x\to\infty$ gives $\frac{C_{\rm CL}}{2x_\star}e^{-x_\star^2}\to 1$, so $e^{-x_\star^2/2}\sim \sqrt{2x_\star/C_{\rm CL}}$, canceling $a$ identically in $\chi_0 e^{-x_\star^2/2}$ and leaving $\chi_{\max}^{\rm CL}(a) \sim \chi_0\sqrt{2x_\star/C_{\rm CL}}/2 = \sqrt{3\gamma_0(\hbar\omega_L/m_e c^2) x_\star/(\alpha s_\phi)} \propto (\ln a)^{1/4}$. Under QC, the radiated power $\propto \chi^2 g(\chi)\propto \chi^{2/3}$ reduces the effective damping parameter $C_{\rm CL}\to C_{\rm CL} g_{\rm eff}(\chi_{\max}^{\rm QC})$, giving $(\chi_{\max}^{\rm QC})^{1/3}\propto (\ln a)^{1/4}$, i.e., $\chi_{\max}^{\rm QC}(a)\propto (\ln a)^{3/4}$. $\blacksquare$

**Theorem 2(b) (2D Scalar Concave Envelope Inequality & Kinematic Dilution):** *Fix a hard-gamma threshold $s_c\in(0,1)$ and map each amplitude $a\in[0,a_{\max}]$ to the 2D observable $(\Delta E_{\rm QC}(a), Y_{\rm QC}(a))$, where $\Delta E_{\rm QC}(a) = 1 - \Phi_{\rm QC}(\gamma_0;a)/\gamma_0$ is fractional energy loss and $Y_{\rm QC}(a) = N_\gamma^{\rm QC}(\omega > s_c E_0; a)$ is hard-gamma yield per electron. Let $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ be the upper concave envelope of the curve $\{(\Delta E_{\rm QC}(a), Y_{\rm QC}(a)) : a\in[0,a_{\max}]\}$. Then every 3D QC overlap mixture $p\in\mathcal{P}([0,a_{\max}])$ satisfies*
$$Y_{\rm QC}[p] \le \mathcal{U}_{\rm QC}\!\big(\Delta E_{\rm QC}[p];\,a_{\max}\big).$$
*Proof:* By linearity of expectation, $(\Delta E_{\rm QC}[p], Y_{\rm QC}[p]) = \int (\Delta E_{\rm QC}(a), Y_{\rm QC}(a))\,dp(a)$ belongs to the closed convex hull of the curve $\{(\Delta E_{\rm QC}(a), Y_{\rm QC}(a)) : a\in[0,a_{\max}]\}$. By definition, the upper boundary of the convex hull of a planar curve is its upper concave envelope $\mathcal{U}_{\rm QC}$. $\blacksquare$

Physically, because $\gamma_{\rm QC}(\phi)$ crosses $s_c\gamma_0$ progressively earlier on the pulse leading wing as $a$ increases, photons with $\omega > s_c E_0$ become kinematically forbidden before the electron ever reaches the peak field (**kinematic dilution**). For LUXE ($16.5\text{ GeV}$, $s_c=0.60$), the hard-gamma efficiency $Y_{\rm QC}(a)/\Delta E_{\rm QC}(a)$ attains its global maximum over $a\in[0,200]$ at $a^\star=8.57$, drops by $>15\%$ at larger $a$ as kinematic dilution sets in, and remains strictly below its $a^\star=8.57$ peak all the way to $a=200$, allowing QS to exceed $\mathcal{U}_{\rm QC}^{\rm FREE}$ by $1.61\times$ regardless of $p(a)$.

---

### 4. Proof of Theorem 3 (Minimax-Optimal Overlap-Invariant Linear Witness & Arbitrary-Chirp Minkowski Extension)

Let $\mathbf{y} = (\mathbf{e}, \mathbf{g})\in\mathbb{R}^d$ denote the joint single-shot observable vector consisting of $n_e$ electron-spectrometer bin fractions and $n_\gamma$ energy-resolved photon-spectrometer yields per electron (retaining bins with expected count $\ge 1$ per shot), with total single-shot covariance matrix
$$\Sigma_{\rm total} = \Sigma_{\rm stat} + \mathbf{v}_{\mu_0}\mathbf{v}_{\mu_0}^\top + \mathbf{v}_{\sigma_0}\mathbf{v}_{\sigma_0}^\top + \mathbf{v}_{C_e}\mathbf{v}_{C_e}^\top + \mathbf{v}_{\gamma,\rm norm}\mathbf{v}_{\gamma,\rm norm}^\top + \mathbf{v}_{\gamma,E}\mathbf{v}_{\gamma,E}^\top + \mathbf{v}_{\rm LCFA}\mathbf{v}_{\rm LCFA}^\top,$$
capturing (1) multinomial/Poisson statistics, (2) correlated pre-collision mean/width uncertainties $(\delta\mu_0,\delta\sigma_0)$ computed via multi-RHS Boltzmann finite differences, (3) dipole electron-spectrometer dispersion error $\delta E = C_e E^2$, (4) gamma normalization ($\delta_{\rm norm}=5\%$) and energy-scale ($\delta_{E_\gamma}=3\%$) calibration errors, and (5) Blackburn (2025) NLO beyond-LCFA systematic theory uncertainty ($\delta_{\rm LCFA,\gamma}(s) = 0.21[(\chi_0/a_0^3)(1-s)/s]^{2/3}$, which notably **vanishes in the hard-gamma straggling tail $s\to 1$** where stochasticity concentrates!).

Let $\mathcal{C}_{\rm QC} = \mathrm{conv}\{\boldsymbol{\mu}_{\rm QC}(a,T) : a\in[0,a_{\max}],\,T\in[T_0(1-\delta_T), T_0(1+\delta_T)]\}$ be the compact convex set of all possible QC mean predictions under arbitrary intra-shot 3D overlap and $\pm\delta_T$ pulse-duration uncertainty.

**Theorem 3 (Minimax Linear Witness & Exact Worst-Case Type-I Control):** *Let $\boldsymbol{\mu}_{\rm QC}^\star = \arg\min_{\boldsymbol{\mu}\in\mathcal{C}_{\rm QC}} \|\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}\|_{\Sigma_{\rm total}^{-1}}$ be the unique $\Sigma_{\rm total}^{-1}$-orthogonal projection of $\boldsymbol{\mu}_{\rm QS}$ onto the closed convex set $\mathcal{C}_{\rm QC}$, with Mahalanobis separation $\Delta_{\min} = \|\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_{\rm QC}^\star\|_{\Sigma_{\rm total}^{-1}} > 0$. Define the linear witness*
$$T(\mathbf{y}) = \mathbf{w}^\top\mathbf{y} - c, \qquad \mathbf{w} = \frac{\Sigma_{\rm total}^{-1}(\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_{\rm QC}^\star)}{\Delta_{\min}}, \qquad c = \mathbf{w}^\top\boldsymbol{\mu}_{\rm QC}^\star.$$
*Then:*
1. ***Unit variance & exact signal:*** $\mathrm{Var}[T(\mathbf{y})] = \mathbf{w}^\top\Sigma_{\rm total}\mathbf{w} = 1$ and $\mathbb{E}_{\rm QS}[T(\mathbf{y})] = \Delta_{\min}$.
2. ***Exact universal worst-case Type-I error control:*** *For **every** overlap–duration distribution $p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])$,*
   $$\mathbb{E}_{{\rm QC},p}[T(\mathbf{y})] \le 0,$$
   *so for any $N$-shot campaign with arbitrarily shot-varying unknown 3D overlaps $\{p_t\}_{t=1}^N$, the combined statistic $Z_N = N^{-1/2}\sum_{t=1}^N T(\mathbf{y}_t)$ satisfies $\sup_{\{p_t\}}\mathbb{P}_{{\rm QC},\{p_t\}}(Z_N \ge z_\alpha) \le \Phi(-z_\alpha)$ in the Gaussian limit ($5\sigma$ control at $z_\alpha=5$, $\alpha=2.87\times 10^{-7}$; exact finite-sample Poisson control is given by the RIPr e-value remark below), while achieving median $5\sigma$ discovery in $N_{5\sigma} = \lceil 25/\Delta_{\min}^2\rceil$ shots ($90\%$ power in $\lceil (5+z_{0.90})^2/\Delta_{\min}^2\rceil = \lceil 39.46/\Delta_{\min}^2\rceil$ shots).*
3. ***Minimax optimality:*** *Among all linear statistics $\tilde{T}(\mathbf{y}) = \tilde{\mathbf{w}}^\top\mathbf{y} - \tilde{c}$ with $\tilde{\mathbf{w}}^\top\Sigma_{\rm total}\tilde{\mathbf{w}}=1$ and $\sup_{\boldsymbol{\mu}\in\mathcal{C}_{\rm QC}}\mathbb{E}_{\boldsymbol{\mu}}[\tilde{T}]\le 0$, $T(\mathbf{y})$ uniquely maximizes $\mathbb{E}_{\rm QS}[\tilde{T}]$ (attaining $\Delta_{\min}$).*
4. ***Arbitrary Energy-Position Chirp Extension (Minkowski-Sum Projection):*** *Allowing an arbitrary joint phase-space correlation $\pi(\gamma_0,a)$ with fixed pre-collision marginal $f_0(\gamma_0) = \sum_{j=1}^J q_j f_{0,j}(\gamma_0)$ enlarges the QC mean set to the **Minkowski sum** $\mathcal{C}_{\rm QC}^{\rm chirp} = \sum_{j=1}^J q_j\,\mathrm{conv}\{\boldsymbol{\mu}_{{\rm QC},j}(a): a\in[0,a_{\max}]\}$, which remains compact and convex. Its exact projection $\Delta_{\min}^{\rm chirp}$ is computed to machine precision via Wolfe's MNP algorithm using the decoupled linear minimization oracle $\mathbf{v}^\star(\mathbf{x}) = \sum_{j=1}^J q_j \arg\min_k (\mathbf{m}_{j,k}^\top\mathbf{x})$—implicitly optimizing over all $K^J$ extreme chirp vertices in $O(d^2)$ time per iteration.*

*Proof:* Let $L L^\top = \Sigma_{\rm total}$ be the Cholesky factorization and whiten coordinates $\tilde{\mathbf{y}} = L^{-1}\mathbf{y}$, $\tilde{\mathcal{C}} = L^{-1}\mathcal{C}_{\rm QC}$. By the Hilbert projection theorem onto a closed convex set, $\tilde{\boldsymbol{\mu}}^\star = \arg\min_{\tilde{\boldsymbol{\mu}}\in\tilde{\mathcal{C}}} \|\tilde{\boldsymbol{\mu}}_{\rm QS} - \tilde{\boldsymbol{\mu}}\|_2$ exists, is unique, and satisfies the variational inequality
$$(\tilde{\boldsymbol{\mu}}_{\rm QS} - \tilde{\boldsymbol{\mu}}^\star)^\top (\tilde{\boldsymbol{\mu}} - \tilde{\boldsymbol{\mu}}^\star) \le 0 \qquad \forall\,\tilde{\boldsymbol{\mu}}\in\tilde{\mathcal{C}}.$$
Dividing by $\Delta_{\min} = \|\tilde{\boldsymbol{\mu}}_{\rm QS} - \tilde{\boldsymbol{\mu}}^\star\|_2$ and un-whitening gives $\mathbf{w}^\top(\boldsymbol{\mu} - \boldsymbol{\mu}_{\rm QC}^\star) \le 0$ for all $\boldsymbol{\mu}\in\mathcal{C}_{\rm QC}$, proving (1) and (2). For (3), any admissible unit-variance linear statistic $\tilde{T}$ obeys $\tilde{\mathbf{w}}^\top\boldsymbol{\mu}_{\rm QC}^\star \le \tilde{c}$, so $\mathbb{E}_{\rm QS}[\tilde{T}] \le \tilde{\mathbf{w}}^\top(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_{\rm QC}^\star) = (L^\top\tilde{\mathbf{w}})^\top(\tilde{\boldsymbol{\mu}}_{\rm QS}-\tilde{\boldsymbol{\mu}}^\star) \le \|L^\top\tilde{\mathbf{w}}\|_2\,\Delta_{\min} = \Delta_{\min}$ by Cauchy–Schwarz, with equality uniquely at $L^\top\tilde{\mathbf{w}} = (\tilde{\boldsymbol{\mu}}_{\rm QS}-\tilde{\boldsymbol{\mu}}^\star)/\Delta_{\min}$. For (4), the Minkowski sum of compact convex sets is compact and convex, and every linear functional minimizes additively over a Minkowski sum: $\min_{\mathbf{v}\in\sum_j q_j\mathcal{K}_j} \mathbf{x}^\top\mathbf{v} = \sum_j q_j \min_{\mathbf{v}_j\in\mathcal{K}_j}\mathbf{x}^\top\mathbf{v}_j$. $\blacksquare$

*(Remark on exact finite-sample Poisson statistics: Replacing Euclidean distance by Poisson KL divergence yields the exact Reverse Information Projection $\boldsymbol{\mu}_{\rm RIPr}\in\mathcal{C}_{\rm QC}$ via Csiszár's theorem, giving an anytime-valid e-value $E_t = \prod_i (\mu_{{\rm QS},i}/\mu_{{\rm RIPr},i})^{n_{t,i}} e^{-(\mu_{{\rm QS},i}-\mu_{{\rm RIPr},i})}$ satisfying $\mathbb{E}_{{\rm QC},p}[E_t]\le 1$ without Gaussian approximation.)*

---

### 5. Quantitative Audit of Los et al. (2026)

Inspecting the published primary code (`ELos385/RadiationReaction/Bayesian_Inference_RR2021.py`), published methodological paper (`arXiv:2406.19420v1`, *High Power Laser Sci. Eng.* 13, e25, 2025), and experimental paper (`arXiv:2407.12071v4`, *Nature Communications* 17, 1157, 2026) identifies two distinct, compounding causes for their inconclusive Bayes factor $B_{\rm QS/QC} = 1.029$ ($\ln Z_{\rm CL}=52.6321$, $\ln Z_{\rm QC}=55.4725$, $\ln Z_{\rm QS}=55.5007 \implies B_{\rm QS/CL}=17.612$, $B_{\rm QC/CL}=17.123$):

1. **Physical Headroom & Bulk-Calorimeter Degeneracy (Theorem 1):** Using a broad uniform prior $a_0\in[0.1,35]$ ($\rho_a\approx 3.5$ above inferred $\langle\tilde{a}_0\rangle\approx 7\text{–}13$) coupled with a CsI calorimeter sensitive only to bulk exponential deposition ($\omega\lesssim 0.2 E_0$) places the experiment deep inside the Theorem 1 degenerate regime ($\Delta_{\min}^{\rm T1}=0.000\sigma$, $\Delta_{\min}^{\rm T2}=0.330\sigma$, and $\Delta_{\min}^{\rm chirp}=0.000\sigma$). Confirming Theorem 1 directly in their published data, Los et al.'s Supplementary captions show that QC systematically inflated the inferred intra-shot field spread $\sigma_{a_0}$ by $1.6\text{–}3.1\times$ relative to QS to mimic stochastic broadening: Shot 5 (QC $\sigma_{a_0}=2.8\pm 0.6$ vs QS $0.9\pm 0.2$), Shot 9 (QC $2.1\pm 0.5$ vs QS $0.7\pm 0.1$), and Shot 1 (QC $1.1\pm 0.3$ vs QS $0.7\pm 0.2$).
2. **Likelihood Implementation Defects:** In `arXiv:2406.19420` Eq. (9) and `Bayesian_Inference_RR2021.py` line 718, the systematic electron-spectrometer error is written with a **plus sign** (`avg_err_measured_spec = (measured_signal_up + measured_signal_down)/2.0`) instead of the finite-difference derivative `abs(up - down)/2.0`. Because $dN/d\gamma \ge 0$, this sets the relative error to $\approx 100\%$ of the signal itself (evaluated on a synthetic Shot-2 spectrum with $C_e=32.45\times 10^{-6}\text{ MeV}^{-1}$ at $800\text{ MeV}$: $94.9\%$ vs true $6.0\%$), suppressing per-bin electron $\Delta\chi^2$ by $53.3\times$; combined with `np.mean` averaging over spectral bins at line 749 (instead of summing over $\sim 20$ independent resolution elements), electron spectral discrimination power is suppressed by $1067\times$, matching their observation that electron spectra contributed identically across all models.

---

### 6. Summary of Facility Benchmarks & Experimental Design Thresholds

Using our continuum-CDF + PCHIP-rebinned multi-RHS LCFA Boltzmann + exact Wolfe-MNP engine with full correlated $\Sigma_{\rm total}$, $\delta T = \pm 5\%$, and Blackburn (2025) NLO LCFA uncertainty, we obtain the universal facility table (all KKT residuals $\le 4.3\times 10^{-7}$):

| Facility / Diagnostic Regime | $\Delta_{\min}^{\rm T1}$ ($e^-$) | $\Delta_{\min}^{\rm T2}$ ($e^-$+bulk $\gamma$) | $\Delta_{\min}^{\rm T3b}$ (hard $\gamma$) | $\Delta_{\min}^{\rm T3}$ (joint $e^-$+hard $\gamma$) | $N_{5\sigma}$ (T3) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Los 2026 Gemini realistic CsI ($a\le 35$) | 0.000 | 0.330 | 0.000 | 1.948 | 7 |
| Los 2026 Gemini + hard-$\gamma$ spec ($a\le 35$) | 0.000 | 1.052 | 0.000 | 3.833 | 2 |
| Los 2026 Gemini + cal $10\%$ ($a\le 11$) | 2.670 | 9.099 | 0.032 | 10.562 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, FREE $a\le 60$) | 0.000 | 0.000 | 0.537 | 2.760 | 4 |
| LWFA $1\text{ GeV}$ ($a_0=15$, cal $10\%$, $a\le 16.5$) | 16.171 | 22.081 | 2.465 | 26.479 | 1 |
| LWFA $2\text{ GeV}$ ($a_0=15$, FREE $a\le 60$) | 0.000 | 0.317 | 2.801 | 7.489 | 1 |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, FREE $a\le 30$) | 0.000 | 0.368 | 4.567 | 9.702 | 1 |
| DESY LUXE $16.5\text{ GeV}$ ($a_0=6$, FREE $a\le 100$) | 0.000 | 0.833 | 7.627 | 11.414 | 1 |

Key design thresholds verified by Sweeps A–D and the Minkowski-sum chirp analysis:
- **Headroom collapse transition (Sweep A, $1\text{ GeV}$ LWFA):** Raising $\rho_a = a_{\max}/a_0$ from $1.05\to 4.00$ collapses $\Delta_{\min}^{\rm T1}$ from $16.583\to 0.449\text{ ($\rho_a=3$)}\to 0.000\text{ ($\rho_a=4$)}$ and $\Delta_{\min}^{\rm T2}$ from $22.751\to 0.000$, while $\Delta_{\min}^{\rm T3}$ plateaus strictly positive at $2.757\sigma$ ($N_{5\sigma}=4$).
- **3D robustness (Sweep B, $2\text{ GeV}$ LWFA FREE):** Joint T3 retains $4.128\sigma$ at $\sigma_r/w_0=1.0$, $3.965\sigma$ at $\sigma_r/w_0=1.5$ ($N_{5\sigma}=2$), and $5.717\sigma$ at $r_d/w_0=1.0$ ($N_{5\sigma}=1$), lifting the electron-only requirement $\sigma_r < w_0$ (Blackburn 2024).
- **Critical gamma-spectrometer reach (Sweep C, $2\text{ GeV}$ LWFA FREE):** $\Delta_{\min}^{\rm T3}$ rises from $0.505\sigma$ ($N_{5\sigma}=98$) at $\omega_{\max}/E_0=0.15$ to $6.626\sigma$ at $0.55$ and $7.421\sigma$ at $0.65$ ($99.1\%$ of the $0.85$ asymptote $7.489\sigma$).
- **Arbitrary-chirp immunity:** While unconstrained $\pi(\gamma_0,a)$ collapses broadband low-$\chi_0$ free-overlap setups (Los 2026 $\sigma_0=7\%$: $10.948\to 0.000\sigma$; LWFA $1\text{ GeV}, \sigma_0=5\%$: $3.989\to 0.006\sigma$; LWFA $1\text{ GeV}, \sigma_0=2\%$: $3.740\to 0.880\sigma$, $N_{5\sigma}=33$), either $10\%$ $a_0$ calibration ($36.569\sigma$, $N_{5\sigma}=1$) or $\chi_0\ge 0.35$ ($5.698\sigma$ at $2\text{ GeV}$ LWFA $\sigma_0=5\%$; $13.206\sigma$ at E-320; $10.857\sigma$ at LUXE; all $N_{5\sigma}=1$) completely eliminates chirp mimicry.

## Verification

All theorems, analytical asymptotics, facility tables, phase-diagram sweeps, Los et al. (2026) audit calculations, and Monte Carlo validations are reproduced by the standalone script `/workspace/submission/PC-000760/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; zero external data files). Running:

```bash
python3 /workspace/submission/PC-000760/verify.py
```

exited with status `0` in `120.95s` with all assertions passing. Complete verbatim output:

```text
==================================================================================================
PC-000760 VERIFICATION SUITE — Exact Strong-Field QED Overlap-Invariant Discrimination
==================================================================================================

[1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier-Resolved MC
  chi=0.01: g(chi)=0.944831 (quad 0.944721, fit 0.948835) | g2(chi)=0.875857 (quad 0.875879)
  chi=0.10: g(chi)=0.654956 (quad 0.654974, fit 0.662761) | g2(chi)=0.394465 (quad 0.394481)
  chi=0.50: g(chi)=0.301140 (quad 0.301145, fit 0.301537) | g2(chi)=0.083637 (quad 0.083638)
  chi=1.00: g(chi)=0.182075 (quad 0.182077, fit 0.181102) | g2(chi)=0.031996 (quad 0.031996)
  chi=5.00: g(chi)=0.040148 (quad 0.040148, fit 0.039613) | g2(chi)=0.001965 (quad 0.001965)
  Exact 1D factorization max relative error vs 401-pt theta-quadrature: 3.45e-04
  Boltzmann (M=180, |sum f - 1|=3.3e-16): mean=757.28 MeV, std=129.42 MeV, skew=-0.423
  Carrier-MC (N=80000, sin phi Poisson):  mean=756.75 MeV, std=129.33 MeV, skew=-0.413
  N_gamma(>100, >300, >400, >500 MeV): Boltz=(0.6323, 3.0505e-02, 5.3879e-03, 6.3507e-04)
                                       MC   =(0.6347, 2.9900e-02, 5.8750e-03, 6.0000e-04)

[2/7] Theorem 1: Exact Electron Mimic p_QC*(a), Bulk Photon Match & Bin-Refinement Invariance
  Exact pushforward p_QC*(a): median a=14.43, 95th pct a=26.86 (true a0=15.0)
  Electron match: QS=(757.28 +/- 129.42 MeV) vs QC[p*]=(757.10 +/- 129.31 MeV), L1=7.16e-04
  Photon ratios QS / QC[p*]: bulk(>10MeV)=0.9904x | >300MeV=1.13x | >400MeV=1.34x | >500MeV=1.91x | >600MeV=5.35x
  Continuum bin-refinement invariance (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3, FREE a<=60):
    (n_e=15, n_g=12): T1(e-)=0.0000 | T2(e+b)=0.0000 | T3b(g)=0.3828 | T3(e+g)=1.9743 | KKT=8.1e-08
    (n_e=25, n_g=16): T1(e-)=0.0001 | T2(e+b)=0.0001 | T3b(g)=0.4943 | T3(e+g)=2.6536 | KKT=1.0e-07
    (n_e=30, n_g=20): T1(e-)=0.0000 | T2(e+b)=0.0000 | T3b(g)=0.5375 | T3(e+g)=2.7595 | KKT=9.3e-08
    (n_e=50, n_g=30): T1(e-)=0.0002 | T2(e+b)=0.0015 | T3b(g)=0.5580 | T3(e+g)=2.8290 | KKT=1.4e-07
  Monotonic DPI convergence: T3(30,20)=2.7595 -> T3(50,30)=2.8290 (continuum gap 2.46%, max T1(e-)=2.1e-04)
  Calibrated straggling DPI bound (a_max=16.5, s0=2%, E_c=691.4 MeV): W_strag=0.3002 vs q_max=0.00135 -> d_KL >= 1.3738 nats/e-

[3/7] Theorem 2: Leading-Edge Radiative Cap chi_max(a) & 2D Concave Envelope Violation
  a=  10.0 | chi0= 0.12 | CL: ODE=0.1077 vs Exact=0.1077 | QC: ODE=0.1105 vs SC=0.1110 | boost= 1.07x
  a=  20.0 | chi0= 0.24 | CL: ODE=0.1759 vs Exact=0.1759 | QC: ODE=0.1938 vs SC=0.1964 | boost= 1.23x
  a=  50.0 | chi0= 0.59 | CL: ODE=0.2552 vs Exact=0.2552 | QC: ODE=0.3285 vs SC=0.3406 | boost= 1.81x
  a= 100.0 | chi0= 1.19 | CL: ODE=0.2971 vs Exact=0.2971 | QC: ODE=0.4200 vs SC=0.4426 | boost= 2.83x
  a= 300.0 | chi0= 3.56 | CL: ODE=0.3445 vs Exact=0.3445 | QC: ODE=0.5352 vs SC=0.5742 | boost= 6.65x
  a=1000.0 | chi0=11.87 | CL: ODE=0.3823 vs Exact=0.3824 | QC: ODE=0.6332 vs SC=0.6887 | boost=18.75x
  2D Scalar Concave Envelope U_QC(Delta E) Violation (Y = N_gamma(> s_c * E0)):
    LWFA 1 GeV (a0=15, s_c=0.45)    | chi0=0.18 | a*_peak=100.00 | Y_QS/U_QC(cal10%)= 1.99x | Y_QS/U_QC(FREE)= 0.57x
    LWFA 1 GeV (a0=25, s_c=0.50)    | chi0=0.30 | a*_peak=100.00 | Y_QS/U_QC(cal10%)= 4.46x | Y_QS/U_QC(FREE)= 2.07x
    LWFA 2 GeV (a0=15, s_c=0.55)    | chi0=0.36 | a*_peak=100.00 | Y_QS/U_QC(cal10%)= 3.53x | Y_QS/U_QC(FREE)= 1.54x
    E-320 10 GeV (a0=6, s_c=0.60)   | chi0=0.71 | a*_peak=100.00 | Y_QS/U_QC(cal10%)= 2.42x | Y_QS/U_QC(FREE)= 1.68x
    LUXE 16.5 GeV (a0=6, s_c=0.60)  | chi0=1.18 | a*_peak= 8.57 | Y_QS/U_QC(cal10%)= 1.69x | Y_QS/U_QC(FREE)= 1.61x

[4/7] Theorem 3: Universal Facility Table (Full Correlated Sigma_total, dT=5%, NLO LCFA)
  Facility / Diagnostic Regime               | T1(e-) | T2(e+b) | T3b(g) | T3(e+g) | N5(T3) |   maxKKT
  ------------------------------------------------------------------------------------------------
  Los2026 Gemini realistic CsI (a<=35)       |  0.000 |   0.330 |  0.000 |   1.948 |      7 |  4.1e-07
  Los2026 Gemini + hard-g spec (a<=35)       |  0.000 |   1.052 |  0.000 |   3.833 |      2 |  4.3e-07
  Los2026 Gemini + cal 10% (a<=11)           |  2.670 |   9.099 |  0.032 |  10.562 |      1 |  2.6e-12
  LWFA 1 GeV (a0=15, FREE a<=60)             |  0.000 |   0.000 |  0.537 |   2.760 |      4 |  9.3e-08
  LWFA 1 GeV (a0=15, cal 10% a<=16.5)        | 16.171 |  22.081 |  2.465 |  26.479 |      1 |  6.9e-11
  LWFA 2 GeV (a0=15, FREE a<=60)             |  0.000 |   0.317 |  2.801 |   7.489 |      1 |  8.3e-08
  SLAC E-320 10 GeV (a0=6, FREE a<=30)       |  0.000 |   0.368 |  4.567 |   9.702 |      1 |  1.7e-08
  DESY LUXE 16.5 GeV (a0=6, FREE a<=100)     |  0.000 |   0.833 |  7.627 |  11.414 |      1 |  1.4e-09

[5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary-Chirp Minkowski Bounds
  Sweep A — Intensity Headroom rho_a = a_max/a_0 (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3):
    rho_a=1.05 (a_max= 15.8): T1(e-)=16.583 | T2(e+b)=22.751 | T3b(g)= 2.786 | T3(e+g)=27.470 (N5=1)
    rho_a=1.10 (a_max= 16.5): T1(e-)=16.373 | T2(e+b)=22.414 | T3b(g)= 2.536 | T3(e+g)=26.959 (N5=1)
    rho_a=1.25 (a_max= 18.8): T1(e-)=15.211 | T2(e+b)=20.293 | T3b(g)= 1.892 | T3(e+g)=23.671 (N5=1)
    rho_a=1.50 (a_max= 22.5): T1(e-)=13.362 | T2(e+b)=16.803 | T3b(g)= 1.252 | T3(e+g)=18.548 (N5=1)
    rho_a=2.00 (a_max= 30.0): T1(e-)= 6.799 | T2(e+b)= 7.278 | T3b(g)= 0.796 | T3(e+g)= 7.803 (N5=1)
    rho_a=3.00 (a_max= 45.0): T1(e-)= 0.449 | T2(e+b)= 0.449 | T3b(g)= 0.537 | T3(e+g)= 2.794 (N5=4)
    rho_a=4.00 (a_max= 60.0): T1(e-)= 0.000 | T2(e+b)= 0.000 | T3b(g)= 0.537 | T3(e+g)= 2.757 (N5=4)
  Sweep B — 3D Transverse Size sigma_r/w_0 & Misalignment r_d/w_0 (LWFA 2 GeV, a0=15, FREE a<=60):
    R/w0=0.0, rd/w0=0.0: T1(e-)= 0.000 | T3b(g)= 4.064 | T3(e+g)= 9.544 (N5=1)
    R/w0=0.3, rd/w0=0.0: T1(e-)= 0.000 | T3b(g)= 3.174 | T3(e+g)= 7.920 (N5=1)
    R/w0=0.6, rd/w0=0.0: T1(e-)= 0.000 | T3b(g)= 2.102 | T3(e+g)= 6.651 (N5=1)
    R/w0=1.0, rd/w0=0.0: T1(e-)= 0.000 | T3b(g)= 0.999 | T3(e+g)= 4.128 (N5=2)
    R/w0=1.5, rd/w0=0.0: T1(e-)= 0.000 | T3b(g)= 1.122 | T3(e+g)= 3.965 (N5=2)
    R/w0=0.4, rd/w0=0.5: T1(e-)= 0.000 | T3b(g)= 2.218 | T3(e+g)= 6.820 (N5=1)
    R/w0=0.4, rd/w0=1.0: T1(e-)= 0.000 | T3b(g)= 0.526 | T3(e+g)= 5.717 (N5=1)
  Sweep C — Gamma-Spectrometer Upper Reach omega_max/E0 (LWFA 2 GeV, a0=15, FREE a<=60):
    omega_max/E0=0.15: T3b(g)= 0.000 | T3(e+g)= 0.505 (N5= 98)
    omega_max/E0=0.25: T3b(g)= 0.034 | T3(e+g)= 1.310 (N5= 15)
    omega_max/E0=0.35: T3b(g)= 0.284 | T3(e+g)= 2.858 (N5=  4)
    omega_max/E0=0.45: T3b(g)= 0.934 | T3(e+g)= 4.867 (N5=  2)
    omega_max/E0=0.55: T3b(g)= 1.960 | T3(e+g)= 6.626 (N5=  1)
    omega_max/E0=0.65: T3b(g)= 2.682 | T3(e+g)= 7.421 (N5=  1)
    omega_max/E0=0.85: T3b(g)= 2.801 | T3(e+g)= 7.489 (N5=  1)
  Sweep D — Truncated-Gaussian Beam Spread sigma_0/E0 (LWFA 1 GeV, a0=15, R/w0=0.3):
    s0/E0= 2.0% | cal10%: e-=48.90, e+g=50.27 | FREE: e-= 0.00, e+g= 3.73
    s0/E0= 5.0% | cal10%: e-=43.64, e+g=44.80 | FREE: e-= 0.00, e+g= 3.93
    s0/E0=10.0% | cal10%: e-=32.91, e+g=33.70 | FREE: e-= 0.00, e+g= 4.09
    s0/E0=15.0% | cal10%: e-=24.10, e+g=24.83 | FREE: e-= 0.00, e+g= 4.45
    s0/E0=25.0% | cal10%: e-=12.80, e+g=13.96 | FREE: e-= 0.22, e+g= 5.42
  Arbitrary Energy-Position Chirp pi(gamma0, a) via Exact Wolfe-MNP Minkowski Sum:
    Los2026 (609MeV, s0=7%, FREE)  | Unchirped=10.948 | ArbChirp= 0.000 (N5= inf) | gap=1.4e-06
    LWFA 1GeV (s0=5%, FREE a<=60)  | Unchirped= 3.989 | ArbChirp= 0.006 (N5= inf) | gap=3.5e-11
    LWFA 1GeV (s0=2%, FREE a<=60)  | Unchirped= 3.740 | ArbChirp= 0.880 (N5=  33) | gap=3.5e-11
    LWFA 1GeV (s0=5%, cal 10%)     | Unchirped=44.108 | ArbChirp=36.569 (N5=   1) | gap=2.9e-11
    LWFA 2GeV (s0=5%, FREE a<=60)  | Unchirped=15.795 | ArbChirp= 5.698 (N5=   1) | gap=4.4e-11
    E-320 10GeV (s0=1%, FREE)      | Unchirped=15.714 | ArbChirp=13.206 (N5=   1) | gap=5.1e-11
    LUXE 16.5GeV (s0=1%, FREE)     | Unchirped=13.390 | ArbChirp=10.857 (N5=   1) | gap=1.2e-10

[6/7] Quantitative Audit of Los et al. (2026) Published Evidences & Likelihood Defect
  Published 10-shot Bayes factors: B(QS/CL)=17.612, B(QC/CL)=17.123, B(QS/QC)=1.029
  Shot-2 audit (mean=594.3 MeV, a0=6.7, E=800 MeV): err_buggy=94.9% vs err_fixed=6.0%
  Electron delta-chi2 suppression: per-bin=53.3x, combined w/ np.mean(20 res bins)=1067x

[7/7] End-to-End Validation of Minimax Linear Witness T(y)
  7A. Campaign MC (LWFA 1 GeV FREE a<=60, dT=5%, Delta=2.757, N=6 shots, 10000 trials):
      Exact witness: Var[T]=1.0000000000, E_QS[T]=+2.7574, max_{a<=60, dT<=5%} E_QC[T]=+4.56e-08
      Adversarial Worst-Case QC: mean Z=+0.016, std Z=1.006, P(Z>=5)=0.0e+00
      Random Shot-Varying QC:    mean Z=-2.519, std Z=2.225, P(Z>=5)=0.0e+00
      True 3D QS:                mean Z=+6.744, std Z=1.002, P(Z>=5)=96.02% (theory 96.03%)
  7B. Carrier-Resolved sin(phi) Transfer Test (Boltzmann Delta_design = +3.7286 sigma):
      Exact-Poisson Carrier-MC 3D QS (300k e-): E[T] = +3.0581 +/- 0.3983 sigma
      Carrier-Resolved RK2 Worst-Case QC:       E[T] = +0.04005 sigma (|bias| <= 0.05)

==================================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 120.95s
==================================================================================================
```

**Honest Scope & Limitations:** The analysis operates within the ultrarelativistic head-on LCFA regime ($\gamma\gg a_0\gg 1$), neglecting nonlinear Breit–Wheeler pair creation (negligible for $\chi\lesssim 0.5$ and sub-leading at $\chi\sim 1$ for $T=30\text{ fs}$, though pair-spectrometer backgrounds must be modeled explicitly at LUXE $\chi\gtrsim 1$), non-head-on crossing angles, and spin/polarization effects. Beyond-LCFA NLO corrections are bounded conservatively via Blackburn (2025), and finite-pulse carrier-averaging transfer bias is verified to be $\le 0.04\sigma$ on worst-case QC and consistent within $1.7\text{ SE}$ on carrier-resolved 3D QS Monte Carlo.

## Sources

All sources listed below were directly opened and read (PDFs, arXiv LaTeX sources, and public code/data repositories):

1. N. Neitz and A. Di Piazza, *Stochasticity effects in quantum radiation reaction*, Phys. Rev. Lett. **111**, 054802 (2013), `arXiv:1301.5524`.
2. T. G. Blackburn, C. P. Ridgers, J. G. Kirk, and A. R. Bell, *Quantum radiation reaction in laser–electron-beam collisions*, Phys. Rev. Lett. **112**, 015001 (2014), `arXiv:1503.01009`.
3. M. Vranic, T. Grismayer, R. A. Fonseca, and L. O. Silva, *Quantum radiation reaction in head-on laser-electron beam interaction*, New J. Phys. **18**, 073035 (2016), `arXiv:1511.04406`.
4. C. P. Ridgers et al., *Signatures of quantum effects on radiation reaction in laser–electron-beam collisions*, J. Plasma Phys. **83**, 715830502 (2017), `arXiv:1708.04511`.
5. F. Niel, C. Riconda, F. Amiranoff, R. Duclous, and M. Grech, *From quantum to classical modelling of radiation reaction: a focus on stochasticity effects*, Phys. Rev. E **97**, 043209 (2018), `arXiv:1707.02618`.
6. J. M. Cole et al., *Experimental evidence of radiation reaction in the collision of a high-intensity laser pulse with a laser-wakefield accelerated electron beam*, Phys. Rev. X **8**, 011020 (2018), `arXiv:1707.06821`.
7. K. Poder et al., *Experimental signatures of the quantum nature of radiation reaction in the field of an ultra-intense laser*, Phys. Rev. X **8**, 031004 (2018), `arXiv:1709.01861`.
8. C. Arran et al., *Optimal parameters for radiation reaction experiments*, Plasma Phys. Control. Fusion **61**, 074009 (2019), `arXiv:1901.09015`.
9. M. Tamburini, *Asymmetric transverse momentum spread from quantum radiation reaction*, `arXiv:2007.02841` (2020).
10. T. G. Blackburn, *Analytical solutions for quantum radiation reaction in high-intensity lasers*, Phys. Rev. A **109**, 022234 (2024), `arXiv:2312.03592`.
11. E. E. Los et al., *A Bayesian framework to investigate radiation reaction in strong fields*, High Power Laser Sci. Eng. **13**, e25 (2025), `arXiv:2406.19420v1`.
12. T. G. Blackburn, *Theory uncertainties in predictions of strong-field QED*, `arXiv:2508.03975` (2025).
13. E. E. Los et al., *Observation of quantum effects on radiation reaction in strong fields*, Nature Communications **17**, 1157 (2026), `arXiv:2407.12071v4`; Chalmers repository PDF (`550540_Fulltext.pdf`) and public code/data repository `https://github.com/ELos385/RadiationReaction`.
14. A. Sikorski et al., *Radiation reaction measurements via single-shot energy-loss determination in high-intensity laser–electron collisions*, `arXiv:2607.12439` (2026).
15. I. Yu. Kostyukov and I. I. Artemenko, *Deterministic model of radiation reaction with photon statistics*, `arXiv:2612.32554` (2026).

## Comparison with known results

- **Earlier Physics Commons submissions:** None (`0` prior issues found for `PC-760` / `PC-000760`).
- **Neitz & Di Piazza (2013), Vranic et al. (2016), Ridgers et al. (2017), Niel et al. (2018):** Established that 1D QS induces spectral broadening ($\propto\chi^3 g_2(\chi)$) and skewness while 1D QC strictly narrows the beam. We prove (Theorem 1) that this 1D signature is **non-identifiable** once an unconstrained intra-shot 3D field distribution $p(a)$ is allowed, because the pushforward $p_{\rm QC}^\star(a)$ reproduces the entire QS electron spectrum—including broadening and skewness—pointwise identically.
- **Blackburn et al. (2014):** Numerically demonstrated hard-gamma straggling excess ($4.3\times$ above $500\text{ MeV}$) and an equivalent-intensity mismatch between $>100\text{ MeV}$ and $>400\text{–}500\text{ MeV}$ yields at $1\text{ GeV}$, $I_0=10^{22}\text{ W cm}^{-2}$, while noting that shot-to-shot variation makes electron broadening ambiguous. We elevate this phenomenon to an **overlap-invariant geometric theorem** (Theorem 2: closed-form logarithmic leading-edge capping $\chi_{\max}^{\rm CL}\propto(\ln a)^{1/4}$, $\chi_{\max}^{\rm QC}\propto(\ln a)^{3/4}$, kinematic dilution, and strict 2D concave-envelope violation $\mathcal{U}_{\rm QC}(\Delta E)$ for all $p(a)\in\mathcal{P}([0,a_{\max}])$) and construct the minimax-optimal joint linear witness $T(\mathbf{y})$ (Theorem 3).
- **Arran et al. (2019):** Estimated $<30$ shots at $500\text{ MeV}$, $a_0=10$, $\sigma_0<25\%$ for $3\sigma$ QS–QC discrimination using a strictly 1D single-$a_0$ forward model. Our Theorem 1 and Sweep A explain directly why their 1D estimate failed to materialize in 3D at Gemini (Los et al. 2026): introducing intra-shot 3D inhomogeneity $p(a)$ with headroom $\rho_a\gtrsim 3.5$ drives electron-only separation to $0.000\sigma$ and bulk-calorimeter separation to $0.330\sigma$ ($N_{5\sigma}\approx 230$ shots even without chirp or likelihood bugs).
- **Blackburn (2024, 2025):** Showed that 3D transverse averaging broadens electron spectra even classically, requiring $\sigma_r < w_0$ to observe stochastic broadening in electrons alone, and quantified NLO beyond-LCFA uncertainties ($\sim 4\text{–}8\%$ at $2\text{ GeV}, a_0=10$). Our Sweep B proves that joint electron plus hard-gamma witness spectroscopy **overcomes the $\sigma_r < w_0$ barrier**, achieving $5\sigma$ discrimination in $1\text{–}2$ shots even at $\sigma_r/w_0=1.5$ or $r_d/w_0=1.0$; furthermore, incorporating Blackburn (2025)'s spectral NLO uncertainty directly into $\Sigma_{\rm total}$ confirms that NLO LCFA error vanishes as $((1-s)/s)^{2/3}$ in the hard-gamma tail where the optimal witness concentrates.
- **Poder et al. (2018), Cole et al. (2018), Los et al. (2025, 2026), Sikorski et al. (2026):** Experimental campaigns at Gemini confirmed quantum-corrected energy loss over classical LL ($B_{\rm QS/CL}=17.612$, $B_{\rm QC/CL}=17.123$ in Los et al. 2026) but achieved only $B_{\rm QS/QC}=1.029$. Our quantitative audit separates the physical origin (headroom $\rho_a\approx 3.5$, bulk CsI calorimeter, and broadband chirp degeneracy—confirmed by QC's $1.6\text{–}3.1\times$ $\sigma_{a_0}$ inflation in their Supplementary data) from the two code/formulation defects (`(up + down)/2` and `np.mean`, suppressing electron $\Delta\chi^2$ by $1067\times$), and gives quantitative upgrades (hard-gamma spectrometer to $\omega_{\max}\ge 0.55 E_0$ at $\chi_0\ge 0.35$, or independent $\le 10\%$ peak-$a_0$ calibration) reaching $5\sigma$ in $1\text{–}4$ shots via a single closed-form witness $T(\mathbf{y})$ requiring no MCMC overlap fitting.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-041 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
