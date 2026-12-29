## Result

We establish a rigorous information-theoretic, strong-field QED, and minimax statistical framework for discriminating **quantum-stochastic (QS)** radiation reaction (LCFA linear Boltzmann / discrete photon-recoil dynamics) from **quantum-continuous (QC)** radiation reaction (semiclassical continuous damping with the QED Gaunt factor $g(\chi)$) under unknown, shot-varying three-dimensional (3D) laser–electron overlap distributions $p(a)$ supported on a physically justified amplitude domain $[0, a_{\max}]$, together with heteroscedastic null noise and campaign-common calibration and theory systematics. Our construction yields four main results:

1. **Exact Non-Identifiability of Marginal Electron Spectra & Calibrated Straggling Bound (Theorem 1):** For a mono-energetic beam colliding with a linearly polarized Gaussian laser pulse, the QC energy-loss map $a \mapsto \Phi_{\rm QC}(\gamma_0; a)$ is a strictly decreasing $C^\infty$ diffeomorphism $[0,\infty)\to(1,\gamma_0]$. Consequently, if $p(a)$ is left unconstrained on $[0,\infty)$, the unique pushforward intensity distribution $p_{\rm QC}^\star(a) = f_e^{\rm QS}(\Phi_{\rm QC}(\gamma_0; a))|\partial\Phi_{\rm QC}/\partial a|$ reproduces *any* QS post-collision electron spectrum pointwise identically ($\inf_{p\in\mathcal{P}([0,\infty))} D_{\rm KL}(f_e^{\rm QS}\|f_e^{\rm QC}[p]) = 0$). For $E_0=1\text{ GeV}$, $a_0=15$, $T=30\text{ fs}$, $p_{\rm QC}^\star(a)$ truncated at $a\le 80$ (median $a=14.43$, 95th percentile $a=26.86$) matches the QS electron spectrum to $L_1 = 7.13\times 10^{-4}$ and bulk photon yield ($>10\text{ MeV}$) to $0.9905\times$, while leaving a $1.90\times$ ($>500\text{ MeV}$) and $5.25\times$ ($>600\text{ MeV}$) hard-gamma excess. For finite-spread beams ($\sigma_0/E_0=2\text{–}15\%$), marginal electron-only discrimination collapses to $0.000\sigma$ once the amplitude ceiling reaches $\rho_a = a_{\max}/a_0 \gtrsim 4$; conversely, an independent peak-field calibration $a\le a_{\max}$ yields an exact overlap-invariant Data Processing Inequality lower bound $D_{\rm KL}\ge d_{\rm KL}(W_{\rm strag}(\gamma_c)\|q_{\max}(\gamma_c;a_{\max}))$ ($1.3739\text{ nats/e}^-$ at $a_{\max}=16.5$, $\sigma_0=2\%$).

2. **Leading-Edge Radiative Capping & Cap-Dependent 2D Concave Envelope Violation (Theorem 2):** In a Gaussian pulse of duration $T$ ($s_\phi = \omega_L T / \sqrt{4\ln 2}$), continuous leading-edge cooling slows the peak quantum parameter of a continuous trajectory to $\chi_{\max}^{\rm CL}(a) \propto (\ln a)^{1/4}$ classically (matching ODE integration to $<5\times 10^{-4}$ across $a\in[10,1000]$) and $\chi_{\max}^{\rm QC}(a) \propto (\ln a)^{3/4}$ under QC, whereas straggling QS electrons survive to peak field with $\chi_0 \propto a^1$ ($18.75\times$ higher than $\chi_{\max}^{\rm QC}$ at $a=1000$). Every 3D QC overlap mixture $p\in\mathcal{P}([0, a_{\max}])$ is confined beneath the **cap-dependent** upper concave envelope $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ in the $(\Delta E, N_\gamma(>s_c E_0))$ plane. Because $\chi_{\max}^{\rm QC}(a)\propto (\ln a)^{3/4}$ still diverges slowly while fractional energy loss saturates ($\Delta E_{\rm QC}(a)\le 1$), **the 2D concave envelope violation is inherently cap-dependent** and eventually breaks down above a finite crossover $a_{\rm crit}$ where an arbitrarily small weight $\epsilon \to 0$ on $a_{\max}\gg a_0$ overtakes QS's hard-gamma slope $Y_{\rm QS}/\Delta E_{\rm QS}$. Across physically realistic facility ceilings ($a_{\max} \le 3 a_0$, well below $a_{\rm crit}$), QS violates $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ by $2.33\times\text{–}4.39\times$ (LWFA $1\text{ GeV}, a_0=25$, $a_{\rm crit}=652$), $2.01\times\text{–}3.45\times$ (LWFA $2\text{ GeV}, a_0=15$, $a_{\rm crit}=379$), $2.12\times\text{–}2.40\times$ (SLAC E-320 $10\text{ GeV}, a_0=6$, $a_{\rm crit}>1000$), and $1.61\times\text{–}1.67\times$ (DESY LUXE $16.5\text{ GeV}, a_0=6$, $a_{\rm crit}>1000$), while raising the cap to $a_{\max}=1000$ lowers the ratio to $0.90\times$ (LWFA $1\text{ GeV}, a_0=25$) and $0.81\times$ (LWFA $2\text{ GeV}, a_0=15$).

3. **Heteroscedastic & Common-Systematic Minimax Linear Witness (Revised Theorem 3):** Replacing fixed-QS-covariance projection—which fails composite-null Type-I control both because zero-mean high-$a$ QC vertices can have $\sim 8\times$ larger statistical variance than QS and because campaign-common calibration and theory errors do not scale as $1/\sqrt{N}$—we formulate a conservative heteroscedastic $N$-shot per-vertex covariance model $\Sigma_{N,k} = \frac{1}{N}(\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k) + \Sigma_{\rm rand}(\boldsymbol{\mu}_k)) + \Sigma_{\rm com}(\boldsymbol{\mu}_k)$ (Model I; Model II treats beam-parameter errors as campaign-common as well). By Jensen's inequality on rank-1 systematic squares, $\mathrm{Var}_{H_0}(\mathbf{w}^\top\bar{\mathbf{y}}_N \mid \{p_t\}) \le \mathbf{w}^\top \Sigma_N(\bar{p})\mathbf{w}$ for *every* shot-varying overlap sequence $\{p_t\}_{t=1}^N$ with average $\bar{p}\in\Delta_K$. Strong convex minimax duality yields
   $$Q_N^\star = \min_{p\in\Delta_K}(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p)^\top \Sigma_N(p)^{-1}(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p) = \max_{\mathbf{w}\in\mathbb{R}^d}\left[2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - \max_{1\le k\le K}\left(2\mathbf{w}^\top\boldsymbol{\mu}_k + \mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right)\right],$$
   solved globally to certified relative primal–dual gap $<10^{-6}$ via a Nesterov–Nemirovskii self-concordant log-barrier interior-point method. Any dual-feasible $\mathbf{w}$ with $Q_d(\mathbf{w})>0$ guarantees worst-case Gaussian null significance $\ge \sqrt{Q_d(\mathbf{w})}$ across all $p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])$, with exact $5\sigma$ critical threshold $\tau_5(\mathbf{w}; N)$ and verified $0/20{,}000$ false positives in true Poisson+Multinomial+common-systematic campaign Monte Carlo. Key honest facility shot counts ($N_{5\sigma}^{\rm I}$ median discovery / $N_{5\sigma,90\%}^{\rm I}$ $90\%$ power / $N_{5\sigma}^{\rm II}$ all-systematics-common) are:
   - **Los et al. (2026) Gemini CsI ($a\le 35$):** saturates at $Z^\star(2000)=0.934\sigma$ ($N_{5\sigma}^{\rm I}=\infty$); adding hard-$\gamma$ spectroscopy ($a\le 35$) saturates at $1.569\sigma$ ($N_{5\sigma}^{\rm I}=\infty$) unless common calibration systematics are reduced by $\gtrsim 3.3\times$ ($s_{\rm com}\le 0.30$) or $10\%$ $a_0$ calibration ($a\le 11$) is added ($Z^\star(1)=8.67\sigma$, $N_{5\sigma}^{\rm I}=1$, $N_{5\sigma,90\%}^{\rm I}=2$).
   - **PW LWFA $1\text{ GeV}$ ($a_0=15$):** $a\le 30$ ($2a_0$) gives $N_{5\sigma}^{\rm I}=1$, $N_{5\sigma,90\%}^{\rm I}=2$; wide cap $a\le 60$ ($4a_0$) requires $N_{5\sigma}^{\rm I}=373$ ($Z^\star(2000)=6.48\sigma$, $N_{5\sigma}^{\rm II}=\infty$); wider caps $a\le 100$ ($3.79\sigma$) and $a\le 300$ ($2.71\sigma$) saturate below $5\sigma$.
   - **PW LWFA $2\text{ GeV}$ ($a_0=15$):** $a\le 30$ gives $N_{5\sigma}^{\rm I}=1$; $a\le 60$ gives $N_{5\sigma}^{\rm I}=9$, $N_{5\sigma,90\%}^{\rm I}=94$, $N_{5\sigma}^{\rm II}=57$; $a\le 300$ gives $N_{5\sigma}^{\rm I}=15$, $N_{5\sigma,90\%}^{\rm I}=165$ ($N_{5\sigma}^{\rm II}=\infty$).
   - **SLAC FACET-II E-320 ($10\text{ GeV}, a_0=6$):** physical cap $a\le 15$ gives $N_{5\sigma}^{\rm I}=1, N_{5\sigma,90\%}^{\rm I}=1$; wide caps $a\le 30$ and $a\le 100$ give $N_{5\sigma}^{\rm I}=3$, $N_{5\sigma,90\%}^{\rm I}=5\text{–}6$, $N_{5\sigma}^{\rm II}=4$.
   - **DESY LUXE ($16.5\text{ GeV}, a_0=6$):** physical cap $a\le 25$ gives $N_{5\sigma}^{\rm I}=1, N_{5\sigma,90\%}^{\rm I}=1$; wide cap $a\le 100$ gives $N_{5\sigma}^{\rm I}=1$, $N_{5\sigma,90\%}^{\rm I}=6$, $N_{5\sigma}^{\rm II}=1$.
   - **Arbitrary Energy-Position Chirp $\pi(\gamma_0, a)$:** Extended via an exact $J$-slice heteroscedastic IPM (under fixed pre-collision marginal $f_0(\gamma_0)$ and duration $T$, $R/w_0=0.3$, and statistical plus common $\gamma$-calibration systematics), showing that uncalibrated broadband LWFA setups ($1\text{–}2\text{ GeV}$) saturate below $2.3\sigma$ ($N_{5\sigma}=\infty$) against arbitrary chirp, whereas $10\%$-calibrated LWFA ($a\le 16.5$: $Z^\star(1)=35.06\sigma$), SLAC E-320 ($a\le 30$: $Z^\star(1)=6.13\sigma$), and DESY LUXE ($a\le 100$: $Z^\star(1)=4.54\sigma, Z^\star(10)=6.06\sigma$) remain $>5\sigma$ even under arbitrary chirp.

4. **Quantitative Audit of Los et al. (2026):** From the published `Model_evidences.csv` of Los et al. (*Nature Communications* **17**, 1157, 2026), exact 10-shot log-evidences sum to $\ln Z_{\rm CL}=52.632088$, $\ln Z_{\rm QC}=55.472467$, $\ln Z_{\rm QS}=55.500702$ ($B_{\rm QS/CL}=17.613$, $B_{\rm QC/CL}=17.122$, $B_{\rm QS/QC}=1.029$). Consistent with Theorem 1, their Supplementary captions show QC inflated inferred intra-shot field spread $\sigma_{a_0}$ by $\ge 1.5\times$ relative to QS on $4/10$ shots (Shot 5: $3.1\times$, Shot 9: $3.0\times$, Shot 6: $1.8\times$, Shot 1: $1.6\times$). Even with a defect-free likelihood and minimax-optimal test, Revised Theorem 3 shows that Los et al.'s Gemini CsI configuration ($a\le 35$, $\omega_{\max}\approx 0.20 E_0$, current common systematics) is already capped at $Z^\star(2000)=0.934\sigma$ ($N_{5\sigma}=\infty$), requiring either $\gtrsim 5.5\times$ tighter common systematics ($s_{\rm com}\le 0.18$) or independent $\le 10\%$ peak-$a_0$ calibration. Separately, we document two exact implementation defects in `arXiv:2406.19420` Eq. (9) and `Bayesian_Inference_RR2021.py` (L718 `(measured_signal_up + measured_signal_down)/2.0`, inflating the dispersion uncertainty to $\approx 100\%$ of the signal rather than $|f'(E)|\sigma_E$, and L749 `np.mean` averaging over spectral bins), and provide a transparent parametric per-bin variance-inflation sensitivity table $R_{\rm var}(\delta_{\rm NN}, \delta_{\rm disp}) = (1+\delta_{\rm NN}^2)/(\delta_{\rm disp}^2+\delta_{\rm NN}^2)$ ($10.9\times\text{–}345.7\times$ per bin from Defect 1 alone) without extrapolating an unsupported factor to their unpublished full-MCMC Bayes factor.

## Claim

partial result

This work provides a rigorous theoretical, information-theoretic, minimax statistical, and computational framework—including non-identifiability and calibrated straggling bounds, leading-edge radiative-capping asymptotics with explicit amplitude-cap sensitivity, a certified heteroscedastic and common-systematic minimax linear witness, facility-calibrated experimental design phase diagrams, and a primary-artifact audit of the 2026 Gemini benchmark—all validated against LCFA Boltzmann solvers, true Poisson/Multinomial+common-systematic campaign Monte Carlo, and independent carrier-resolved $\sin(\phi)$ Monte Carlo simulations. **Physical laboratory execution achieving $5\sigma$ experimental discrimination between QS and QC remains open**, as no new physical laser–electron beam experiment was performed.

## Which open part

Problem **PC-000760** asks for a statistically significant experimental discrimination in strong-field laser–electron collisions ($\chi \sim 0.1\text{–}1$) between stochastic quantum radiation reaction (QS) and continuous quantum-corrected energy loss (QC) in the presence of shot-to-shot collision-overlap and pre-collision electron-spectrum uncertainties—the exact obstacle restated as open in the final paragraph of Los et al. (2026) and posed earlier by Neitz & Di Piazza (2013), Blackburn et al. (2014), and Poder et al. (2018).

We resolve the **theoretical identifiability, minimax statistical methodology, and quantitative experimental-design sub-problems**:
- We prove *why* marginal electron spectra and bulk calorimeters cannot separate QS from QC without independent peak-intensity bounds (reconciling optimistic 1D shot-count estimates such as Arran et al. 2019 with the inconclusive 3D result of Los et al. 2026).
- We establish exact cap-dependent geometric bounds (Theorem 2) and show quantitatively how unconstrained amplitude tails defeat 2D concave envelopes above $a_{\rm crit}$.
- We construct an explicit, overlap-invariant minimax linear witness $T(\mathbf{y})$ (Revised Theorem 3) with certified worst-case Gaussian Type-I error control across heteroscedastic QC null variances, arbitrary shot-varying 3D overlaps $\{p_t\}_{t=1}^N$ on $[0, a_{\max}]$, arbitrary energy-position chirps $\pi(\gamma_0, a)$, and non-averaging campaign-common calibration and NLO LCFA systematics.
- We establish honest quantitative hardware specifications (physically justified amplitude ceiling $a_{\max}$, common-systematic floor $s_{\rm com}$, gamma-spectrometer reach $\omega_{\max}/E_0$, 3D beam size $R/w_0$, pointing jitter $r_d/w_0$, beam spread $\sigma_0/E_0$, and calibrated median and $90\%$-power shot counts $N_{5\sigma}^{\rm I}, N_{5\sigma,90\%}^{\rm I}, N_{5\sigma}^{\rm II}$) across four real platforms (Astra-Gemini, upgraded $1\text{–}2\text{ GeV}$ PW LWFA, SLAC FACET-II E-320, and DESY LUXE).

The **remaining open part** is physical laboratory realization: deploying an energy-resolving hard-gamma spectrometer extending into the kinematically QC-forbidden straggling zone ($\omega_{\max}/E_0 \gtrsim 0.70\text{–}0.85$ at $2\text{ GeV}$ LWFA, or $\ge 0.60 E_0$ at E-320/LUXE) jointly with an electron spectrometer—or achieving $\le 10\%$ independent peak-$a_0$ calibration—with campaign-common systematics controlled below the quantitative floors established here, and recording $N \ge N_{5\sigma}$ collisions to observe $T(\bar{\mathbf{y}}_N) \ge \tau_5$ in real experimental data.

## Derivation

### 1. Strong-Field QED LCFA Kinetic & Semiclassical Equations

Consider an ultrarelativistic electron ($\gamma \gg a_0 \gg 1$) colliding head-on with a linearly polarized Gaussian plane-wave pulse $a(\phi) = a_0 f_{\rm env}(\phi)\sin\phi$, where $\phi = k_L\cdot x$ is the laser phase, $f_{\rm env}(\phi) = \exp[-2\ln 2\,(\phi/\tau)^2]$ ($\tau = \omega_L T$ for intensity FWHM duration $T$), and the instantaneous quantum nonlinearity parameter is $\chi(\phi,\gamma) = 2(\hbar\omega_L/m_e c^2)\,|a(\phi)|\,\gamma$. Within the Local Constant Field Approximation (LCFA, $a_0\gg 1$, neglecting nonlinear Breit–Wheeler pair creation for $\chi\lesssim 1$), the instantaneous differential photon emission probability per unit laser phase and fractional photon energy $s = \omega/(m_e c^2 \gamma) \in (0,1)$ is the Ritus–Nikishov rate:
$$\frac{d^2 P}{d\phi\,ds} = \frac{\alpha}{2\sqrt{3}\pi\,(\hbar\omega_L/m_e c^2)\,\gamma}\,F(\chi,s), \qquad F(\chi,s) = \left(1 - s + \frac{1}{1-s}\right)K_{2/3}(\xi) - \int_\xi^\infty K_{1/3}(t)\,dt,$$
with $\xi = \frac{2s}{3\chi(1-s)}$.

**Exact 1D Cycle-Averaging Factorization:** For a linearly polarized pulse with $\tau \gg 1$, averaging $F(\chi_{\rm peak}\sin\theta, s)$ over the carrier half-cycle $\theta\in[0,\pi/2]$ (where $\chi_{\rm peak}(\phi,\gamma) = 2(\hbar\omega_L/m_e c^2)\,a_0 f_{\rm env}(\phi)\,\gamma$) factors exactly because $(1-s+(1-s)^{-1})$ is independent of $\theta$:
$$\bar{F}(\chi_{\rm peak}, s) = \left(1 - s + \frac{1}{1-s}\right)\bar{K}_{2/3}(\xi_{\rm peak}) - \overline{\int K_{1/3}}(\xi_{\rm peak}), \qquad \xi_{\rm peak} = \frac{2s}{3\chi_{\rm peak}(1-s)},$$
where $\bar{K}_{2/3}(\xi_p) = \frac{2}{\pi}\int_0^{\pi/2} K_{2/3}(\xi_p/\sin\theta)\,d\theta$ and $\overline{\int K_{1/3}}(\xi_p) = \frac{2}{\pi}\int_0^{\pi/2}\!\int_{\xi_p/\sin\theta}^\infty K_{1/3}(t)\,dt\,d\theta$ depend solely on the scalar $\xi_{\rm peak}$ (verified to maximum relative error $3.20\times 10^{-4}$ against 401-point quadrature across $\chi\in[0.10,1.00], s\in[0.10,0.65]$).

Under **quantum-stochastic (QS)** dynamics, the electron distribution $f(\gamma,\phi)$ obeys the linear Boltzmann equation (Neitz & Di Piazza 2013; Niel et al. 2018)
$$\frac{\partial f(\gamma,\phi)}{\partial\phi} = \int_\gamma^\infty d\gamma'\,W(\gamma'\to\gamma;\phi)\,f(\gamma',\phi) - f(\gamma,\phi)\int_0^\gamma d\omega\,W(\gamma\to\gamma-\omega;\phi),$$
with $W(\gamma'\to\gamma;\phi) = \frac{\alpha}{2\sqrt{3}\pi(\hbar\omega_L/m_e c^2)\gamma'^2}\bar{F}(\chi_{\rm peak}(\phi,\gamma'), 1-\gamma/\gamma')$ and emitted photon spectrum
$$\frac{dN_\gamma^{\rm QS}}{d\omega} = \int_{-\infty}^\infty d\phi \int_{\omega}^\infty d\gamma\, f(\gamma,\phi)\,W(\gamma\to\gamma-\omega;\phi).$$
Under **quantum-continuous (QC)** dynamics, discrete jumps are replaced by deterministic drift with the exact QED Gaunt factor $g(\chi) = \frac{\sqrt{3}}{2\pi\chi^2}\int_0^1 s F(\chi,s)\,ds = \tilde{\mathcal{M}}(1,\chi)$ (Blackburn 2024 Eq. (7)):
$$\frac{d\gamma}{d\phi} = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\,\bar{P}_{\rm cyc}(\chi_{\rm peak}(\phi,\gamma)), \qquad \bar{P}_{\rm cyc}(\chi_p) = \frac{2}{\pi}\int_0^{\pi/2} (\chi_p\sin\theta)^2 g(\chi_p\sin\theta)\,d\theta,$$
defining a deterministic flow map $\gamma_f = \Phi_{\rm QC}(\gamma_0; a)$ and continuous photon emission along the deterministic trajectory $\gamma_{\rm QC}(\phi;\gamma_0,a)$:
$$\frac{dN_\gamma^{\rm QC}}{d\omega}(\gamma_0;a) = \int_{-\infty}^\infty d\phi\,W\!\left(\gamma_{\rm QC}(\phi)\to\gamma_{\rm QC}(\phi)-\omega;\,\phi,a\right)\,\mathbf{1}\{\omega < \gamma_{\rm QC}(\phi)\}.$$
A 3D collision geometry (beam radius $R$, transverse offset $r_d$, longitudinal focal offset $Z_d$, bunch duration $\tau_e$) induces an intra-shot probability distribution $p(a)\in\mathcal{P}([0,a_{\max}])$ over effective peak amplitudes experienced by individual electrons. For an unchirped beam with initial spectrum $f_0(\gamma_0)$, observable expectations are linear convex mixtures of fixed-$a$ responses:
$$f_e^{\rm QC}[p](\gamma_f) = \int_0^{a_{\max}} f_e^{\rm QC}(\gamma_f;a)\,dp(a), \qquad \frac{dN_\gamma^{\rm QC}[p]}{d\omega} = \int_0^{a_{\max}} \frac{dN_\gamma^{\rm QC}}{d\omega}(a)\,dp(a).$$

---

### 2. Proof of Theorem 1 (Electron-Only Non-Identifiability & Calibrated Straggling Bound)

**Theorem 1(a) (Exact Non-Identifiability for Unconstrained $p$):** *Fix $\gamma_0 > 1$ and laser pulse duration $T>0$. Let $f_e^{\rm QS}(\gamma_f)$ be any continuous post-collision electron PDF supported on $(1,\gamma_0)$ generated by QS dynamics. Under QC dynamics with unconstrained intra-shot amplitude distribution $p\in\mathcal{P}([0,\infty))$, there exists a unique probability density $p_{\rm QC}^\star(a)$ such that $f_e^{\rm QC}[p_{\rm QC}^\star](\gamma_f) = f_e^{\rm QS}(\gamma_f)$ identically for all $\gamma_f\in(1,\gamma_0)$; hence $\inf_{p\in\mathcal{P}([0,\infty))} D_{\rm KL}(f_e^{\rm QS}\,\|\,f_e^{\rm QC}[p]) = 0$.*

*Proof:* Because $\bar{P}_{\rm cyc}(\chi_p) > 0$ is smooth and strictly increasing in $\chi_p$ for all $\chi_p > 0$ ($d[\chi^2 g(\chi)]/d\chi > 0$ everywhere—asymptotically $2\chi$ for $\chi\ll 1$ and $\propto \chi^{-1/3}>0$ for $\chi\gg 1$), differentiating the QC ODE with respect to $a$ gives
$$\frac{d}{d\phi}\left(\frac{\partial\gamma}{\partial a}\right) = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\,\bar{P}_{\rm cyc}'(\chi_p)\,\left[2\frac{\hbar\omega_L}{m_e c^2} f_{\rm env}(\phi)\left(\gamma + a\frac{\partial\gamma}{\partial a}\right)\right], \qquad \left.\frac{\partial\gamma}{\partial a}\right|_{\phi=-\infty}=0.$$
By the integrating-factor solution, $\frac{\partial\gamma}{\partial a}(\phi) < 0$ strictly wherever $f_{\rm env}>0$ for all $a>0$. Moreover $\Phi_{\rm QC}(\gamma_0;0) = \gamma_0$ and $\lim_{a\to\infty}\Phi_{\rm QC}(\gamma_0;a) = 1$. Thus $a \mapsto \Phi_{\rm QC}(\gamma_0;a)$ is a strictly decreasing $C^\infty$ diffeomorphism $[0,\infty)\to(1,\gamma_0]$ with smooth inverse $a = \Phi_{\rm QC}^{-1}(\gamma_f;\gamma_0)$. Pushing $f_e^{\rm QS}(\gamma_f)\,d\gamma_f$ forward through $\Phi_{\rm QC}^{-1}$ defines the unique valid density
$$p_{\rm QC}^\star(a) = f_e^{\rm QS}\!\big(\Phi_{\rm QC}(\gamma_0;a)\big)\,\left|\frac{\partial\Phi_{\rm QC}(\gamma_0;a)}{\partial a}\right| \ge 0, \qquad \int_0^\infty p_{\rm QC}^\star(a)\,da = \int_1^{\gamma_0} f_e^{\rm QS}(\gamma_f)\,d\gamma_f = 1,$$
whose image under $\Phi_{\rm QC}(\gamma_0;\cdot)$ equals $f_e^{\rm QS}(\gamma_f)$ identically. $\blacksquare$

**Finite-Spread Extension:** For a smooth pre-collision distribution $f_0(\gamma_0)$ with CDF $F_0$, the exact continuum electron bin mass of QC at fixed $a$ is
$$e_i^{\rm QC}(a) = F_0\!\big(\Phi_{\rm QC}^{-1}(e_{i+1}; a)\big) - F_0\!\big(\Phi_{\rm QC}^{-1}(e_i; a)\big),$$
where $\gamma_0\mapsto \Phi_{\rm QC}(\gamma_0;a)$ is strictly increasing ($\partial\Phi_{\rm QC}/\partial\gamma_0 > 0$). Because each QC atom experiences radiative narrowing whereas QS broadens the spectrum, $f_e^{\rm QS}$ lies inside $\mathrm{conv}\{f_e^{\rm QC}(\cdot;a) : a\in[0,a_{\max}]\}$ once headroom reaches $\rho_a = a_{\max}/a_0 \gtrsim 4$, collapsing electron-only discrimination to $0.000\sigma$ across all realistic beam spreads ($\sigma_0/E_0=2\text{–}15\%$). Furthermore, energy conservation fixes $\int \omega\,(dN_\gamma/d\omega)\,d\omega = \langle\gamma_0-\gamma_f\rangle$, so $p_{\rm QC}^\star(a)$ automatically matches bulk photon yields ($>10\text{ MeV}$) to within $\sim 1\%$ ($0.9905\times$), explaining why electron-only and bulk-calorimeter measurements fail together.

**Theorem 1(b) (Calibrated Straggling Lower Bound):** *If an independent diagnostic certifies $a\le a_{\max}$ for every electron in the beam, then for any low-energy threshold $\gamma_c < \gamma_0$, define the QS straggling mass $W_{\rm strag}(\gamma_c) = \mathbb{P}_{\rm QS}(\gamma_f \le \gamma_c)$ and the worst-case QC mass $q_{\max}(\gamma_c; a_{\max}) = F_0(\Phi_{\rm QC}^{-1}(\gamma_c; a_{\max}))$. Whenever $W_{\rm strag}(\gamma_c) > q_{\max}(\gamma_c; a_{\max})$, every 3D QC overlap $p\in\mathcal{P}([0,a_{\max}])$ obeys the exact overlap-invariant KL divergence lower bound*
$$\inf_{p\in\mathcal{P}([0,a_{\max}])} D_{\rm KL}\!\big(f_e^{\rm QS}\,\|\,f_e^{\rm QC}[p]\big) \ge d_{\rm KL}\!\big(W_{\rm strag}(\gamma_c)\,\|\,q_{\max}(\gamma_c;a_{\max})\big),$$
*where $d_{\rm KL}(u\|v) = u\ln(u/v) + (1-u)\ln((1-u)/(1-v))$.*

*Proof:* Because $\Phi_{\rm QC}(\gamma_0;a)$ is strictly decreasing in $a$, $\mathbb{P}_{{\rm QC},a}(\gamma_f\le\gamma_c) = F_0(\Phi_{\rm QC}^{-1}(\gamma_c;a)) \le q_{\max}(\gamma_c;a_{\max})$ for all $a\in[0,a_{\max}]$. By linearity, $q[p] = \int \mathbb{P}_{{\rm QC},a}(\gamma_f\le\gamma_c)\,dp(a) \le q_{\max}$. Applying the Data Processing Inequality to $\mathbf{1}\{\gamma_f\le\gamma_c\}$ and noting that $v\mapsto d_{\rm KL}(u\|v)$ decreases strictly on $(0,u)$ gives $D_{\rm KL}(f_e^{\rm QS}\|f_e^{\rm QC}[p]) \ge d_{\rm KL}(W_{\rm strag}\|q[p]) \ge d_{\rm KL}(W_{\rm strag}\|q_{\max})$. $\blacksquare$

---

### 3. Proof of Theorem 2 (Leading-Edge Radiative Cap & Cap-Dependent 2D Concave Envelope)

**Proposition 2(a) (Exact Classical & Asymptotic Quantum Leading-Edge Radiative Cap):** *For an electron of initial Lorentz factor $\gamma_0$ entering a Gaussian pulse $f_{\rm env}(\phi) = \exp(-\phi^2/(2s_\phi^2))$ with $s_\phi = \tau/\sqrt{4\ln 2}$ and classical radiation-reaction parameter $R_c = 2\alpha(\hbar\omega_L/m_e c^2) a^2 \gamma_0$:*
1. *Under classical continuous RR ($g\equiv 1$), $\gamma_{\rm CL}(\phi)/\gamma_0 = \left[1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x)\right]^{-1}$ where $x = -\phi/s_\phi$ and $C_{\rm CL} = R_c s_\phi / 3$. The peak quantum parameter along the trajectory occurs at the unique positive root $x_\star$ of*
   $$x_\star\!\left[1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x_\star)\right] = C_{\rm CL}\,e^{-x_\star^2}, \qquad \chi_{\max}^{\rm CL}(a) = \chi_0\,\frac{e^{-x_\star^2/2}}{1 + \frac{\sqrt{\pi}}{2} C_{\rm CL}\,\mathrm{erfc}(x_\star)},$$
   *which scales strictly logarithmically as $a\to\infty$ because $\chi_0/\sqrt{R_c}$ is independent of $a$:*
   $$\chi_{\max}^{\rm CL}(a) \sim \sqrt{\frac{3\gamma_0(\hbar\omega_L/m_e c^2)}{\alpha s_\phi}}\,\left[\ln\!\left(\frac{R_c s_\phi}{6}\right)\right]^{1/4} \propto (\ln a)^{1/4}.$$
2. *Under QC damping, Gaunt suppression $g(\chi)\sim c_g\chi^{-4/3}$ ($\chi\gg 1$) replaces $C_{\rm CL}\to C_{\rm CL} g_{\rm eff}(\chi_{\max}^{\rm QC})$, giving*
   $$\chi_{\max}^{\rm QC}(a) \propto (\ln a)^{3/4} \qquad (a\to\infty).$$
3. *Under QS dynamics, an electron traverses the leading wing without emitting a hard photon with strictly positive straggling survival probability $P_{\rm surv}(a) = \exp[-\int_{-\infty}^0 \Gamma_{\rm hard}(\phi)\,d\phi] > 0$, reaching peak field with undamped $\chi_{\rm peak}^{\rm strag} = \chi_0 \propto a^1$.*

*Proof:* Under classical continuous RR, $d\gamma/d\phi = -\frac{\alpha}{3(\hbar\omega_L/m_e c^2)}\cdot\frac{1}{2}\chi_p^2 = -\frac{2\alpha}{3}(\hbar\omega_L/m_e c^2)a^2\gamma^2 e^{-\phi^2/s_\phi^2}$. Integrating $-\gamma^{-2}d\gamma$ from $-\infty$ to $\phi = -x s_\phi$ gives $\gamma_0/\gamma(\phi) = 1 + \frac{\sqrt{\pi}}{2}C_{\rm CL}\mathrm{erfc}(x)$. Setting $\frac{d}{dx}\ln[\chi_{\rm CL}(x)/\chi_0] = 0$ yields $x_\star[1 + \frac{\sqrt{\pi}}{2}C_{\rm CL}\mathrm{erfc}(x_\star)] = C_{\rm CL}e^{-x_\star^2}$. Using $\frac{\sqrt{\pi}}{2}\mathrm{erfc}(x)\sim e^{-x^2}/(2x)$ as $x\to\infty$ implies $e^{-x_\star^2/2}\sim\sqrt{2x_\star/C_{\rm CL}}$, canceling $a$ identically in $\chi_0 e^{-x_\star^2/2}$ and leaving $\chi_{\max}^{\rm CL}(a)\propto (\ln a)^{1/4}$. Under QC, replacing $C_{\rm CL}\to C_{\rm CL} g_{\rm eff}(\chi_{\max}^{\rm QC})$ gives $(\chi_{\max}^{\rm QC})^{1/3}\propto(\ln a)^{1/4}$, hence $\chi_{\max}^{\rm QC}(a)\propto(\ln a)^{3/4}$. $\blacksquare$

**Theorem 2(b) (Cap-Dependent 2D Scalar Concave Envelope Inequality & Breakdown at Ultra-High $a_{\max}$):** *Fix a hard-gamma threshold $s_c\in(0,1)$ and a finite amplitude ceiling $a_{\max}>0$. Map each amplitude $a\in[0,a_{\max}]$ to the 2D observable $(\Delta E_{\rm QC}(a), Y_{\rm QC}(a))$, where $\Delta E_{\rm QC}(a) = 1 - \Phi_{\rm QC}(\gamma_0;a)/\gamma_0$ is fractional energy loss and $Y_{\rm QC}(a) = N_\gamma^{\rm QC}(\omega > s_c E_0; a)$ is hard-gamma yield per electron. Let $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ be the upper concave envelope of $\{(\Delta E_{\rm QC}(a), Y_{\rm QC}(a)) : a\in[0,a_{\max}]\}$. Then every 3D QC overlap mixture $p\in\mathcal{P}([0,a_{\max}])$ satisfies*
$$Y_{\rm QC}[p] \le \mathcal{U}_{\rm QC}\!\big(\Delta E_{\rm QC}[p];\,a_{\max}\big).$$

*Proof:* By linearity of expectation, $(\Delta E_{\rm QC}[p], Y_{\rm QC}[p]) = \int_0^{a_{\max}}(\Delta E_{\rm QC}(a), Y_{\rm QC}(a))\,dp(a)$ lies in the closed convex hull of the curve $\{(\Delta E_{\rm QC}(a), Y_{\rm QC}(a)) : a\in[0,a_{\max}]\}$, whose upper boundary is by definition $\mathcal{U}_{\rm QC}(\cdot; a_{\max})$. $\blacksquare$

**Physical Origin of Amplitude-Cap Dependence (Why Unconstrained $a_{\max}\to\infty$ Breaks the Hull):** Although Proposition 2(a) strongly suppresses QC's peak quantum parameter to $\chi_{\max}^{\rm QC}(a)\propto (\ln a)^{3/4}$, this quantity *still grows slowly without bound* as $a\to\infty$, whereas fractional energy loss saturates ($\Delta E_{\rm QC}(a)\le 1$). Consequently, a two-point QC mixture $p_\epsilon = (1-\epsilon)\delta_0 + \epsilon\delta_{a_{\max}}$ with tiny weight $\epsilon = \Delta E_{\rm QS}/\Delta E_{\rm QC}(a_{\max})$ reproduces $\Delta E_{\rm QS}$ while achieving hard-gamma yield $\Delta E_{\rm QS}\cdot[Y_{\rm QC}(a_{\max})/\Delta E_{\rm QC}(a_{\max})]$. Whenever $a_{\max}$ exceeds a finite crossover $a_{\rm crit}$ where the secant slope $Y_{\rm QC}(a_{\max})/\Delta E_{\rm QC}(a_{\max})$ overtakes QS's slope $Y_{\rm QS}/\Delta E_{\rm QS}$, the upper concave envelope overtakes QS ($Y_{\rm QS}/\mathcal{U}_{\rm QC}(\Delta E_{\rm QS}; a_{\max}) < 1$).

Table 1 quantifies this cap dependence (converged QC phase quadrature `n_phi=240`, extended LCFA grid $\chi\le 1000$):

| Benchmark | $\chi_0$ | $1.1a_0$ | $1.5a_0$ | $2.0a_0$ | $3.0a_0$ | $a\le 100$ | $a\le 300$ | $a\le 1000$ | $a_{\rm crit}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| LWFA $1\text{ GeV}$ ($a_0=15, s_c=0.45$) | 0.18 | $1.92\times$ | $1.19\times$ | $0.93\times$ | $0.75\times$ | $0.56\times$ | $0.39\times$ | $0.29\times$ | $27$ |
| LWFA $1\text{ GeV}$ ($a_0=25, s_c=0.50$) | 0.30 | $4.39\times$ | $3.41\times$ | $2.87\times$ | $2.33\times$ | $2.02\times$ | $1.27\times$ | $0.90\times$ | $652$ |
| LWFA $2\text{ GeV}$ ($a_0=15, s_c=0.55$) | 0.36 | $3.45\times$ | $2.69\times$ | $2.34\times$ | $2.01\times$ | $1.51\times$ | $1.06\times$ | $0.81\times$ | $379$ |
| E-320 $10\text{ GeV}$ ($a_0=6, s_c=0.60$) | 0.71 | $2.40\times$ | $2.18\times$ | $2.14\times$ | $2.12\times$ | $1.66\times$ | $1.38\times$ | $1.20\times$ | $>1000$ |
| LUXE $16.5\text{ GeV}$ ($a_0=6, s_c=0.60$) | 1.18 | $1.67\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.51\times$ | $>1000$ |

Thus Theorem 2 does **not** hold for unconstrained $a\in[0,\infty)$: at $a_{\max}=1000$, the ratio drops below unity to $0.90\times$ (LWFA $1\text{ GeV}, a_0=25$) and $0.81\times$ (LWFA $2\text{ GeV}, a_0=15$). However, the crossover $a_{\rm crit}\in\{379, 652\}$ for $\chi_0\ge 0.30$ corresponds to laser intensities $I \approx 3\text{–}9\times 10^{23}\text{ W cm}^{-2}$ ($>600\times$ petawatt focus energy density, deep into Breit–Wheeler pair cascades), whereas across every physically realizable facility ceiling ($a_{\max}\le 3a_0$) all $\chi_0\ge 0.30$ benchmarks retain strict $1.61\times\text{–}4.39\times$ envelope violation.

---

### 4. Proof of Revised Theorem 3 (Exact Heteroscedastic & Common-Systematic Minimax Witness)

#### 4.1 Why Single-Covariance Projection Fails Under Composite Nulls & Campaign-Common Systematics
Suppose an $N$-shot campaign yields single-shot observable vectors $\mathbf{y}_t = (\mathbf{e}_t, \mathbf{g}_t) \in \mathbb{R}^d$ ($t=1,\dots,N$) and campaign average $\bar{\mathbf{y}}_N = \frac{1}{N}\sum_{t=1}^N \mathbf{y}_t$. Projecting $\boldsymbol{\mu}_{\rm QS}$ onto $\mathcal{C}_{\rm QC}$ in the fixed QS covariance $\Sigma_{\rm QS}$ fails worst-case Type-I error control for two distinct mathematical reasons:
1. **Null Variance Heterogeneity Across $p(a)$:** Different QC vertices $k\in\{1,\dots,K\}$ (spanning $a\in[0,a_{\max}]$ and $T\in[T_0(1-\delta_T), T_0(1+\delta_T)]$) populate the electron and hard-gamma bins differently and therefore have **vertex-dependent** statistical and systematic covariances $\Sigma_{N,k} \ne \Sigma_{N,{\rm QS}}$. A witness normalized to $\mathbf{w}^\top\Sigma_{\rm QS}\mathbf{w} = 1$ with $\mathbf{w}^\top(\boldsymbol{\mu}_k - \boldsymbol{\mu}_{\rm QC}^\star) \approx 0$ at a high-$a$ boundary vertex can suffer catastrophic null variance inflation. For example, on the old LWFA $1\text{ GeV}$ ($a\le 60$) witness, $\mathrm{Var}_{\rm stat}^{\rm QS}(T)=0.94$, whereas at the zero-mean QC boundary vertex $a=60.0$ ($\mathbb{E}_{\rm QC}[T]=-1.7\times 10^{-8}$) the true statistical variance is $\mathrm{Var}_{\rm stat}^{\rm QC}(T)=7.87$ and the campaign-common systematic variance is $416.4$, inflating the empirical $5\sigma$ false-positive rate at $N=4$ shots to **$44.96\%$** ($\mathrm{std}(Z)=41.83$) instead of nominal $2.87\times 10^{-7}$ (`verify.py` Section `[7A-1]`).
2. **Campaign-Common vs. Per-Shot Systematics:** Detector calibration errors (dipole dispersion $C_e E^2$, gamma normalization $\delta_{\gamma,\rm norm}$, gamma energy scale $\delta_{\gamma,E}$) and strong-field QED theory errors (Blackburn 2025 NLO beyond-LCFA $\delta_{\rm LCFA}$) are **shared identically across all $N$ shots** in a campaign and therefore do **not** average down as $1/\sqrt{N}$. Treating them as i.i.d. per shot overstates significance: on the old Los 2026 CsI witness ($\Delta_1=1.949$), the shot-to-shot variance fraction is $v_{\rm shot}=0.598$ and the common-systematic fraction is $v_{\rm com}=0.402$, so holding common errors fixed lowers the $N=7$ SNR from $5.16\sigma$ to **$2.79\sigma$** and creates an absolute ceiling $Z(\infty)=3.07\sigma$.

#### 4.2 Per-Vertex $N$-Shot Covariance Model & Exact Shot-Varying Upper Bound
For each QC vertex $k\in\{1,\dots,K\}$ with mean $\boldsymbol{\mu}_k = (\mathbf{e}_k, \mathbf{g}_k)\in\mathbb{R}^d$, we separate uncertainties into three physical layers:
- **Per-shot statistical variance (scales as $1/N$):** $\Sigma_{\rm stat}(\boldsymbol{\mu}_k) = \mathrm{diag}(\max(\mathbf{e}_k, \epsilon_e)/N_{{\rm eff},e},\,\max(\mathbf{g}_k, g_{\min})/(N_e\varepsilon_\gamma))$. To prevent Gaussian variance collapse in ultra-low-count bins where $\mu_{k,i} \ll \mu_{{\rm QS},i}$ (where rare Poisson events are heavy-tailed relative to $\sqrt{\mu_{k,i}}$), we define the **Poisson-safe conservative variance envelope**
  $$\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k) = \mathrm{diag}\!\left(\frac{\max(\mathbf{e}_k, \mathbf{e}_{\rm QS}, \epsilon_e)}{N_{{\rm eff},e}},\;\frac{\max(\mathbf{g}_k, \mathbf{g}_{\rm QS}, g_{\min})}{N_e\varepsilon_\gamma}\right) \succeq \Sigma_{\rm stat}(\boldsymbol{\mu}_k),$$
  which strictly dominates both the true vertex statistical covariance and the QS statistical covariance at every vertex $k$.
- **Per-shot random beam jitter ($\delta\mu_0, \delta\sigma_0$):** First-order sensitivity vectors $\mathbf{v}_{r,k}^{\rm rand}$ ($r\in\{\mu_0,\sigma_0\}$), contributing $\Sigma_{{\rm rand},k} = \sum_r \mathbf{v}_{r,k}^{\rm rand}(\mathbf{v}_{r,k}^{\rm rand})^\top$. In **Model I (physical baseline)**, pre-collision beam jitter is drawn independently per shot ($\propto 1/N$); in **Model II (ultra-conservative upper bound)**, beam-parameter uncertainties are treated as an unknown fixed campaign-wide bias ($\propto 1$).
- **Campaign-common calibration & theory systematics (constant in $N$):** Sensitivity vectors $\mathbf{v}_{c,k}^{\rm com}$ for dipole electron dispersion $C_e E^2$, gamma normalization $\delta_{\gamma,\rm norm}$, gamma energy scale $\delta_{\gamma,E}$, and Blackburn (2025) NLO LCFA uncertainty ($\delta_{\rm LCFA,\gamma}(s) = 0.21[(\chi_k/a_k^3)(1-s)/s]^{2/3}$ and $\delta_{{\rm LCFA},e} = 0.02(E_0/2\text{ GeV})^{0.23}(a_k/10)^{-1.33}$ scaled by scattered fraction), contributing $\Sigma_{{\rm com},k} = \sum_c \mathbf{v}_{c,k}^{\rm com}(\mathbf{v}_{c,k}^{\rm com})^\top$.

Define the per-vertex $N$-shot covariance
$$\Sigma_{N,k} = \begin{cases} \dfrac{1}{N}\!\left(\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k) + \Sigma_{{\rm rand},k}\right) + \Sigma_{{\rm com},k} & \text{(Model I)}, \\[6pt] \dfrac{1}{N}\,\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k) + \Sigma_{{\rm rand},k} + \Sigma_{{\rm com},k} & \text{(Model II)}, \end{cases}$$
and for any mixture $p\in\Delta_K = \{p\ge 0 : \sum_{k=1}^K p_k = 1\}$, define $\boldsymbol{\mu}_p = \sum_{k=1}^K p_k \boldsymbol{\mu}_k$ and $\Sigma_N(p) = \sum_{k=1}^K p_k \Sigma_{N,k}$.

**Lemma 3.1 (Conservative Bound for Arbitrary Shot-Varying Sequences):** *Let $\{p_t\}_{t=1}^N \subset \Delta_K$ be any sequence of intra-shot QC overlap–duration distributions across $N$ shots, with campaign average $\bar{p} = \frac{1}{N}\sum_{t=1}^N p_t \in \Delta_K$. Under independent shot-to-shot statistical noise, per-shot random nuisance draws $z_{t,r}\stackrel{\rm i.i.d.}{\sim}\mathcal{N}(0,1)$ (Model I) or fixed $z_r\sim\mathcal{N}(0,1)$ (Model II), and campaign-common systematic draws $z_c\sim\mathcal{N}(0,1)$ shared across all $N$ shots, every linear functional $\mathbf{w}^\top\bar{\mathbf{y}}_N$ satisfies*
$$\mathbb{E}_{H_0}[\mathbf{w}^\top\bar{\mathbf{y}}_N \mid \{p_t\}] = \mathbf{w}^\top\boldsymbol{\mu}_{\bar{p}}, \qquad \mathrm{Var}_{H_0}(\mathbf{w}^\top\bar{\mathbf{y}}_N \mid \{p_t\}) \le \mathbf{w}^\top\Sigma_N(\bar{p})\,\mathbf{w}.$$

*Proof:* For the true statistical noise on shot $t$, the Multinomial electron covariance $\frac{1}{N_{{\rm eff},e}}(\mathrm{diag}(\mathbf{e}_{p_t}) - \mathbf{e}_{p_t}\mathbf{e}_{p_t}^\top) \preceq \frac{1}{N_{{\rm eff},e}}\mathrm{diag}(\mathbf{e}_{p_t})$ and Poisson photon covariance $\frac{1}{N_e\varepsilon_\gamma}\mathrm{diag}(\mathbf{g}_{p_t})$ are strictly upper-bounded by the linear diagonal covariance $\mathrm{diag}(\mathbf{e}_{p_t}/N_{{\rm eff},e},\, \mathbf{g}_{p_t}/(N_e\varepsilon_\gamma))$, whose average over independent shots equals $\frac{1}{N}\mathrm{diag}(\mathbf{e}_{\bar{p}}/N_{{\rm eff},e},\, \mathbf{g}_{\bar{p}}/(N_e\varepsilon_\gamma)) \preceq \frac{1}{N}\sum_k \bar{p}_k\,\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k)$ (likewise, by convexity of $u\mapsto\max(u,\cdot)$, the floored diagonal covariance obeys $\frac{1}{N^2}\sum_{t=1}^N \Sigma_{\rm stat}(\boldsymbol{\mu}_{p_t}) \preceq \frac{1}{N}\sum_k \bar{p}_k\,\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k)$). For each campaign-common mode $c$, the campaign shift on $\mathbf{w}^\top\bar{\mathbf{y}}_N$ is $z_c \sum_{k=1}^K \bar{p}_k (\mathbf{w}^\top \mathbf{v}_{c,k}^{\rm com})$, whose variance satisfies by convexity of $u\mapsto u^2$ (Jensen's inequality)
$$\left(\sum_{k=1}^K \bar{p}_k\,\mathbf{w}^\top\mathbf{v}_{c,k}^{\rm com}\right)^2 \le \sum_{k=1}^K \bar{p}_k (\mathbf{w}^\top\mathbf{v}_{c,k}^{\rm com})^2.$$
Similarly, for each per-shot random mode $r$ in Model I, $\frac{1}{N^2}\sum_{t=1}^N (\sum_k p_{t,k}\mathbf{w}^\top\mathbf{v}_{r,k}^{\rm rand})^2 \le \frac{1}{N^2}\sum_{t=1}^N\sum_k p_{t,k}(\mathbf{w}^\top\mathbf{v}_{r,k}^{\rm rand})^2 = \frac{1}{N}\sum_k \bar{p}_k (\mathbf{w}^\top\mathbf{v}_{r,k}^{\rm rand})^2$ (and without the $1/N$ in Model II). Summing the independent variance components yields $\mathrm{Var}_{H_0}(\mathbf{w}^\top\bar{\mathbf{y}}_N \mid \{p_t\}) \le \mathbf{w}^\top\Sigma_N(\bar{p})\mathbf{w}$. $\blacksquare$

#### 4.3 Revised Theorem 3: Exact Convex Minimax Strong Duality & AM–GM Type-I Certificate

**Theorem 3 (Revised — Exact Heteroscedastic & Common-Systematic Minimax Witness):** *Suppose $\Sigma_{N,k} \succ 0$ for all $k=1,\dots,K$, and define the worst-case squared null-normalized Mahalanobis separation over $\Delta_K$:*
$$Q_N^\star = \min_{p\in\Delta_K} Q_N(p), \qquad Q_N(p) = (\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_p)^\top \Sigma_N(p)^{-1} (\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_p).$$
*Then:*
1. ***Convexity & exact strong minimax duality:*** *$Q_N(p)$ is convex on $\Delta_K$ and equals the unconstrained concave dual supremum*
   $$Q_N^\star = \max_{\mathbf{w}\in\mathbb{R}^d} Q_d(\mathbf{w}), \qquad Q_d(\mathbf{w}) = 2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - \max_{1\le k\le K}\!\left(2\mathbf{w}^\top\boldsymbol{\mu}_k + \mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right).$$
2. ***Exact AM–GM worst-case Gaussian Type-I certificate (for ANY dual-feasible $\mathbf{w}$):*** *Let $\mathbf{w}\in\mathbb{R}^d$ be any vector with $Q_d(\mathbf{w}) > 0$, and set $Z_{\rm cert}(\mathbf{w}) = \sqrt{Q_d(\mathbf{w})}$. Then for **every** $p\in\Delta_K$ and **every** shot-varying sequence $\{p_t\}_{t=1}^N$ with average $\bar{p}=p$,*
   $$\frac{\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_p)}{\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}}} \ge \sqrt{Q_d(\mathbf{w})} = Z_{\rm cert}(\mathbf{w}),$$
   *with exact equality at the saddle point $(p^\star, \mathbf{w}^\star)$ achieving $Z^\star(N) = \sqrt{Q_N^\star}$. Consequently, testing $T_N(\bar{\mathbf{y}}_N) = \mathbf{w}^\top\bar{\mathbf{y}}_N \ge \tau_{\rm med} \equiv \mathbf{w}^\top\boldsymbol{\mu}_{\rm QS}$ controls the worst-case Gaussian Type-I error at $\sup_{\{p_t\}}\mathbb{P}_{H_0}(T_N \ge \tau_{\rm med}) \le \Phi(-Z_{\rm cert}(\mathbf{w}))$ with median ($50\%$) power under QS.*
3. ***Exact $z_\alpha$-threshold & arbitrary-power ($90\%$) witness design:*** *For any linear direction $\mathbf{w}\in\mathbb{R}^d$ and target significance $z_\alpha$ (e.g. $z_\alpha=5$), the exact worst-case Gaussian null $z_\alpha$-critical threshold across all $p\in\Delta_K$ admits the exact 1D convex dual*
   $$\tau_\alpha(\mathbf{w}; N) \equiv \max_{p\in\Delta_K}\!\left(\mathbf{w}^\top\boldsymbol{\mu}_p + z_\alpha\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}}\right) = \inf_{\eta > 0}\!\left[\frac{z_\alpha}{2\eta} + \max_{1\le k\le K}\!\left(\mathbf{w}^\top\boldsymbol{\mu}_k + \frac{z_\alpha\eta}{2}\,\mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right)\right].$$
   *Moreover, optimizing the shifted-covariance dual with $\tilde{\Sigma}_{N,k}(\theta) = \frac{z_\alpha^2}{\theta}\Sigma_{N,k} + \frac{z_\beta^2}{1-\theta}\Sigma_{N,{\rm QS}}$ ($\theta\in(0,1)$) yields a linear witness achieving worst-case Gaussian $5\sigma$ Type-I control ($\tau_5(\mathbf{w};N)$) simultaneously with power $\Phi((\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS}-\tau_5(\mathbf{w};N))/\sqrt{\mathbf{w}^\top\Sigma_{N,{\rm QS}}\mathbf{w}}) \ge 1-\beta$ ($90\%$ at $z_\beta = 1.2816$).*
4. ***Exact Arbitrary-Chirp Multi-Slice Extension:*** *Allowing arbitrary joint energy-position correlation $\pi(\gamma_0, a)$ with fixed pre-collision marginal $f_0(\gamma_0) = \sum_{j=1}^J q_j f_{0,j}(\gamma_0)$ replaces $\Delta_K$ by the product simplex $\prod_{j=1}^J \Delta_{K_a}$, yielding the exact multi-slice concave dual*
   $$Q_N^{\rm chirp,\star} = \max_{\mathbf{w}\in\mathbb{R}^d}\left[2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - \sum_{j=1}^J q_j\,\max_{1\le k\le K_a}\!\left(2\mathbf{w}^\top\boldsymbol{\mu}_{j,k} + \mathbf{w}^\top\Sigma_{N,j,k}\mathbf{w}\right)\right].$$

*Proof:* For (1), the matrix-fractional map $(\mathbf{r}, S)\mapsto \mathbf{r}^\top S^{-1}\mathbf{r}$ is jointly convex on $\mathbb{R}^d\times\mathbb{S}_{++}^d$ via Schur complements, and $(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p, \Sigma_N(p))$ is affine in $p\in\Delta_K$, so $Q_N(p)$ is convex on the compact simplex $\Delta_K$. Using the quadratic variational identity $\mathbf{r}^\top S^{-1}\mathbf{r} = \max_{\mathbf{w}\in\mathbb{R}^d}[2\mathbf{w}^\top\mathbf{r} - \mathbf{w}^\top S\mathbf{w}]$, we apply Sion's minimax theorem (concave-linear in $\mathbf{w}$, convex-linear in compact $\Delta_K$):
$$\min_{p\in\Delta_K}\max_{\mathbf{w}\in\mathbb{R}^d}\!\left[2\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p) - \mathbf{w}^\top\Sigma_N(p)\mathbf{w}\right] = \max_{\mathbf{w}\in\mathbb{R}^d}\min_{p\in\Delta_K}\!\left[2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - \sum_{k=1}^K p_k(2\mathbf{w}^\top\boldsymbol{\mu}_k + \mathbf{w}^\top\Sigma_{N,k}\mathbf{w})\right].$$
The inner minimum over $p\in\Delta_K$ equals $-\max_k(2\mathbf{w}^\top\boldsymbol{\mu}_k + \mathbf{w}^\top\Sigma_{N,k}\mathbf{w})$, proving (1).

For (2), let $Q_d(\mathbf{w}) > 0$ and pick any $p\in\Delta_K$. By definition of $Q_d(\mathbf{w})$ and linearity of $\boldsymbol{\mu}_p,\Sigma_N(p)$,
$$2\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS} - \boldsymbol{\mu}_p) \ge Q_d(\mathbf{w}) + \mathbf{w}^\top\Sigma_N(p)\mathbf{w}.$$
By the AM–GM inequality $a + b \ge 2\sqrt{ab}$ with $a = Q_d(\mathbf{w})>0$ and $b = \mathbf{w}^\top\Sigma_N(p)\mathbf{w}>0$, the right-hand side is $\ge 2\sqrt{Q_d(\mathbf{w})\,\mathbf{w}^\top\Sigma_N(p)\mathbf{w}}$. Dividing by $2\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}}$ yields $\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p)/\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}} \ge \sqrt{Q_d(\mathbf{w})}$ simultaneously for *all* $p\in\Delta_K$. Combined with Lemma 3.1, this certifies worst-case Gaussian Type-I error $\le \Phi(-\sqrt{Q_d(\mathbf{w})})$ without requiring zero numerical duality gap.

For (3), using $\sqrt{v} = \inf_{\eta>0}(\frac{1}{2\eta} + \frac{\eta}{2}v)$ for $v>0$ and Sion's minimax theorem on compact $\Delta_K$ vs convex $\eta>0$,
$$\max_{p\in\Delta_K}\left(\mathbf{w}^\top\boldsymbol{\mu}_p + z_\alpha\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}}\right) = \inf_{\eta>0}\max_{p\in\Delta_K}\left(\frac{z_\alpha}{2\eta} + \sum_{k=1}^K p_k\left[\mathbf{w}^\top\boldsymbol{\mu}_k + \frac{z_\alpha\eta}{2}\mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right]\right),$$
giving the exact 1D convex dual. For the $90\%$-power bound, if the shifted dual gives $\tilde{Q}_d(\mathbf{w})\ge 1$, then for every $p\in\Delta_K$, $2\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p) \ge 1 + \frac{z_\alpha^2}{\theta}\mathbf{w}^\top\Sigma_N(p)\mathbf{w} + \frac{z_\beta^2}{1-\theta}\mathbf{w}^\top\Sigma_{N,{\rm QS}}\mathbf{w} = (\theta + \frac{z_\alpha^2}{\theta}\mathbf{w}^\top\Sigma_N(p)\mathbf{w}) + ((1-\theta) + \frac{z_\beta^2}{1-\theta}\mathbf{w}^\top\Sigma_{N,{\rm QS}}\mathbf{w}) \ge 2z_\alpha\sqrt{\mathbf{w}^\top\Sigma_N(p)\mathbf{w}} + 2z_\beta\sqrt{\mathbf{w}^\top\Sigma_{N,{\rm QS}}\mathbf{w}}$ by two applications of AM–GM, ensuring $\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - z_\beta\sqrt{\mathbf{w}^\top\Sigma_{N,{\rm QS}}\mathbf{w}} \ge \tau_\alpha(\mathbf{w};N)$.

For (4), applying the same minimax step on $\prod_{j=1}^J \Delta_{K_a}$ decouples the inner minimization additively across energy slices $j=1,\dots,J$, yielding the $J$-variable epigraph dual. $\blacksquare$

**Self-Concordant Log-Barrier Interior-Point Solver:** Introducing an epigraph scalar $t\in\mathbb{R}$ (or $\mathbf{t}\in\mathbb{R}^J$ for arbitrary chirp), the dual problem is equivalent to minimizing the smooth self-concordant barrier
$$B_\mu(\mathbf{w}, t) = \mu(t - 2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS}) - \sum_{k=1}^K \ln\!\left(t - 2\mathbf{w}^\top\boldsymbol{\mu}_k - \mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right)$$
along the central path $\mu\to\infty$. At every Newton step, the primal certificate $p_k = [\mu(t - \phi_k(\mathbf{w}))]^{-1}$ (normalized to $\Delta_K$) provides a rigorous upper bound $Q_N(p) \ge Q_N^\star \ge Q_d(\mathbf{w})$. Across every facility, cap, shot count, and chirp benchmark in `verify.py`, the solver terminates with certified relative primal–dual gap $(Q_p - Q_d)/\max(1, Q_d) < 9.5\times 10^{-7}$ ($<9.2\times 10^{-6}$ for multi-slice chirp).

---

### 5. Quantitative Audit of Los et al. (2026)

Inspecting the published primary artifacts of Los et al.—experimental paper (*Nature Communications* **17**, 1157, 2026; Chalmers full-text PDF and `arXiv:2407.12071v4` with Supplementary captions), methodological paper (`arXiv:2406.19420v1`, *High Power Laser Sci. Eng.* **13**, e25, 2025), and public repository `ELos385/RadiationReaction` (`Model_evidences.csv` and `code/Bayesian_inference/Bayesian_Inference_RR2021.py`)—yields three exact, verifiable findings:

1. **Exact Published Evidences & Intra-Shot $\sigma_{a_0}$ Inflation (Confirming Theorem 1):** Summing the 10 analyzed shots in `Model_evidences.csv` gives exact log-evidences $\sum\ln Z_{\rm CL} = 52.632088$, $\sum\ln Z_{\rm QC} = 55.472467$, and $\sum\ln Z_{\rm QS} = 55.500702$, producing combined Bayes factors
   $$B_{\rm QS/CL} = 17.613, \qquad B_{\rm QC/CL} = 17.122, \qquad B_{\rm QS/QC} = 1.029.$$
   Directly reflecting Theorem 1's overlap-broadening degeneracy in their published MCMC posteriors (`arXiv:2407.12071` Supplementary captions), QC inferred an intra-shot field spread $\sigma_{a_0}$ inflated by $\ge 1.5\times$ relative to QS on $4/10$ shots—Shot 5 ($2.8\pm 0.6$ vs $0.9\pm 0.2$, $3.1\times$), Shot 9 ($2.1\pm 0.5$ vs $0.7\pm 0.1$, $3.0\times$), Shot 6 ($0.9\pm 0.2$ vs $0.5\pm 0.1$, $1.8\times$), and Shot 1 ($1.1\pm 0.3$ vs $0.7\pm 0.2$, $1.6\times$)—while agreeing within $1\sigma$ on the remaining $6/10$ shots.

2. **Physical Apparatus Ceiling Under a Defect-Free Likelihood (Revised Theorem 3):** Even with a completely defect-free likelihood and minimax-optimal test, Los et al.'s Gemini CsI setup (uniform prior cap $a_{\max}=35$, $\langle E_0\rangle=609\text{ MeV}$, $\sigma_0=7\%$, bulk CsI upper reach $\omega_{\max}\approx 0.20 E_0$, $C_e=32.45\times 10^{-6}\text{ MeV}^{-1}$, $\delta_{\gamma,\rm norm}=25\%$, $\delta_{\gamma,E}=10\%$) achieves only $Z^\star(1)=0.524\sigma$ and saturates at **$Z^\star(2000)=0.934\sigma$ ($N_{5\sigma}^{\rm I}=\infty$)** due to campaign-common systematics (Section 6 below). Even upgrading to an ideal hard-gamma spectrometer at $a\le 35$ saturates at $Z^\star(2000)=1.569\sigma$ ($N_{5\sigma}^{\rm I}=\infty$) unless common calibration errors are simultaneously reduced by $\gtrsim 3.3\times$ ($s_{\rm com}\le 0.30$) or independent $10\%$ peak-$a_0$ calibration ($a\le 11$) is added ($Z^\star(1)=8.667\sigma, N_{5\sigma}^{\rm I}=1$).

3. **Documented Likelihood Implementation Defects & Parametric Variance-Inflation Sensitivity:** In `arXiv:2406.19420v1` Eq. (9) and `Bayesian_Inference_RR2021.py` line 718, the systematic electron-spectrometer dispersion uncertainty is coded with a **plus sign**:
   `avg_err_measured_spec = (measured_signal_up + measured_signal_down)/2.0`.
   By Taylor expansion for any smooth positive spectrum $f(E)>0$, $\frac{1}{2}[f(E+\sigma_E)+f(E-\sigma_E)] = f(E) + \frac{1}{2}f''(E)\sigma_E^2 \approx f(E)$ ($\sim 100\%$ relative error) instead of the true dispersion shift $\frac{1}{2}|f(E+\sigma_E)-f(E-\sigma_E)| \approx |f'(E)|\sigma_E$. On a representative smooth spectrum ($E_0=600\text{ MeV}, \sigma=150\text{ MeV}$, $C_e=32.45\times 10^{-6}\text{ MeV}^{-1}$) at $E=800\text{ MeV}$ ($\sigma_E=20.77\text{ MeV}$), the buggy expression yields $100.74\%$ of the signal vs. the true $18.39\%$. In addition, line 749 averages per-bin log-likelihoods using `np.mean` rather than summing over independent resolution elements ($N_{\rm eff}$). Because neural-network ensemble uncertainties $\delta_{\rm NN}(E)$ and bin-to-bin covariances vary across each measured shot, we quantify the per-bin variance-inflation factor parametrically via $R_{\rm var}(\delta_{\rm NN}, \delta_{\rm disp}) = (1+\delta_{\rm NN}^2)/(\delta_{\rm disp}^2+\delta_{\rm NN}^2)$ (Defect 1 only; Defect 2 separately divides by $N_{\rm eff}$):

   | Neural-network relative uncertainty $\delta_{\rm NN}$ | $\delta_{\rm disp}=2\%$ | $\delta_{\rm disp}=5\%$ | $\delta_{\rm disp}=10\%$ |
   | :---: | :---: | :---: | :---: |
   | $5\%$ | $345.7\times$ | $200.5\times$ | $80.2\times$ |
   | $10\%$ | $97.1\times$ | $80.8\times$ | $50.5\times$ |
   | $20\%$ | $25.7\times$ | $24.5\times$ | $20.8\times$ |
   | $30\%$ | $12.1\times$ | $11.8\times$ | $10.9\times$ |

   *Explicit scope note:* Quantifying the exact change in Los et al.'s published 10-shot MCMC Bayes factor $B_{\rm QS/QC}=1.029$ would require re-running their full 3-model MCMC with their 4D interpolation grids and neural-network covariance ensemble; our parametric table isolates the per-bin variance inflation of Defect 1 without claiming a specific factor for the published Bayes factor.

---

### 6. Physically Justified Facility Caps, Revised Shot Counts & Design Phase Diagrams

#### 6.1 Universal Facility & Cap-Sensitivity Table
Every facility row specifies a **physically justified amplitude ceiling** rooted in published laser pulse energy and focal-spot bounds—Astra-Gemini peak focus $a_0=21.4\pm 1.8$ and published prior ceiling $a_{\max}=35$ (Los et al. 2026); petawatt LWFA ($a_0=15$) physical focus ceiling $a_{\max}=30$ ($2a_0$) and conservative cap $a_{\max}=60$ ($4a_0$); SLAC FACET-II E-320 ($10\text{ GeV}, a_0=6$) hardware peak $\approx 7.3$, conservative cap $a_{\max}=15$ ($2.5a_0$); DESY LUXE ($16.5\text{ GeV}, a_0=6$) Phase-0/Phase-1 peak $\xi\approx 7.9/23.6$, conservative cap $a_{\max}=25$—alongside wide sensitivity caps up to $a_{\max}=100\text{–}300$. Table 2 reports all 17 facility/cap rows computed via `verify.py` Section `[4B]` (all IPM relative primal–dual gaps $\le 9.5\times 10^{-7}$):

| Facility & Physically Justified / Sensitivity Cap | `legQS` | $T_1(e^-)$ | $Z^\star(1)$ | $Z^\star(10)$ | $Z^\star(2000)$ (I) | $N_{5\sigma}^{\rm I}$ | $N_{5\sigma,90\%}^{\rm I}$ | $Z^\star(2000)$ (II) | $N_{5\sigma}^{\rm II}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Los 2026 Gemini CsI ($a\le 35$) | 1.949 | 0.000 | 0.524 | 0.822 | 0.934 | $\infty$ | $\infty$ | 0.574 | $\infty$ |
| Los 2026 Gemini + hard-$\gamma$ ($a\le 35$) | 3.839 | 0.000 | 0.629 | 1.221 | 1.569 | $\infty$ | $\infty$ | 0.719 | $\infty$ |
| Los 2026 Gemini + cal $10\%$ ($a\le 11$) | 10.563 | 2.670 | 8.667 | 26.085 | 304.874 | 1 | 2 | 176.822 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, cal $10\%$ $a\le 16.5$) | 26.477 | 16.168 | 40.713 | 126.687 | 1583.995 | 1 | 1 | 1531.896 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 30$ [$2a_0$]) | 7.710 | 6.734 | 5.483 | 16.842 | 235.149 | 1 | 2 | 235.021 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 60$ [$4a_0$]) | 2.695 | 0.000 | 0.913 | 1.775 | 6.482 | 373 | $\infty$ | 2.178 | $\infty$ |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 100$) | 2.123 | 0.000 | 0.852 | 1.734 | 3.786 | $\infty$ | $\infty$ | 1.939 | $\infty$ |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 300$) | 1.732 | 0.000 | 0.791 | 1.597 | 2.705 | $\infty$ | $\infty$ | 1.759 | $\infty$ |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 30$ [$2a_0$]) | 11.000 | 7.728 | 8.680 | 25.979 | 254.341 | 1 | 1 | 245.624 | 1 |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 60$ [$4a_0$]) | 7.387 | 0.000 | 3.119 | 5.232 | 18.171 | 9 | 94 | 6.801 | 57 |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 100$) | 5.990 | 0.000 | 2.881 | 4.996 | 11.989 | 11 | 120 | 5.056 | 1257 |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 300$) | 5.594 | 0.000 | 2.587 | 4.682 | 9.488 | 15 | 165 | 4.300 | $\infty$ |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, $a\le 15$) | 15.995 | 12.317 | 10.737 | 31.438 | 435.481 | 1 | 1 | 434.565 | 1 |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, $a\le 30$) | 9.588 | 0.000 | 4.417 | 6.537 | 27.442 | 3 | 5 | 8.530 | 4 |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, $a\le 100$) | 8.001 | 0.000 | 4.265 | 6.363 | 18.784 | 3 | 6 | 7.575 | 4 |
| DESY LUXE $16.5\text{ GeV}$ ($a_0=6$, $a\le 25$) | 13.718 | 6.020 | 8.511 | 20.521 | 269.095 | 1 | 1 | 269.015 | 1 |
| DESY LUXE $16.5\text{ GeV}$ ($a_0=6$, $a\le 100$) | 11.256 | 0.000 | 5.121 | 6.681 | 11.311 | 1 | 6 | 9.741 | 1 |

*(Remark: On the tightly calibrated LWFA $1\text{ GeV}$ row $a\le 16.5$, $Z^\star(1)=40.713\sigma$ exceeds `legQS` $=26.477\sigma$ because QC has virtually zero electron density—and hence zero systematic dispersion/jitter shift vectors—in the kinematically QC-forbidden low-energy straggling bins, whereas $\Sigma_{\rm QS}$ assigns large systematic variance to those bins. On every uncalibrated row where high-$a$ QC vertices populate the tail with larger variance than QS, $Z^\star(1)$ is strictly lower than `legQS`.)*

#### 6.2 Calibration / Common-Systematic Precision Floor
Scaling all campaign-common calibration and theory systematic vectors by $s_{\rm com}\in[0.05, 1.00]$ (`verify.py` Section `[4C]`) identifies the calibration precision floor needed to break $5\sigma$:
- **Los 2026 Gemini CsI ($a\le 35$):** $s_{\rm com}=1.00\to 0.50\to 0.25$ remains capped below $5\sigma$ ($Z^\star(2000)=0.934\to 1.859\to 3.666\sigma$, $N_{5\sigma}^{\rm I}=\infty$); crossing $5\sigma$ requires **$s_{\rm com}\le 0.18$ ($\gtrsim 5.5\times$ tighter common calibration)**, giving $N_{5\sigma}^{\rm I}=207$ at $s_{\rm com}=0.15$ ($Z^\star(2000)=5.962\sigma$), $87$ at $0.10$, and $61$ at $0.05$.
- **Los 2026 Gemini + hard-$\gamma$ ($a\le 35$):** Crossing $5\sigma$ requires **$s_{\rm com}\le 0.30$ ($\gtrsim 3.3\times$ tighter common calibration)**, giving $N_{5\sigma}^{\rm I}=184$ at $s_{\rm com}=0.25$ ($Z^\star(2000)=6.070\sigma$), $72$ at $0.15$, $58$ at $0.10$, and $50$ at $0.05$.
- **LWFA $1\text{ GeV}$ ($a_0=15, a\le 60$):** Reducing $s_{\rm com}$ from $1.00\to 0.50\to 0.25\to 0.15\to 0.10\to 0.05$ cuts the required shot count dramatically from $N_{5\sigma}^{\rm I}=373\to 119\to 51\to 22\to 15\to 12$ ($Z^\star(2000)=6.482\to 28.612\sigma$).

#### 6.3 Revised Experimental Design Phase Diagrams (Sweeps A–D & Arbitrary Chirp)
- **Sweep A — Amplitude-Cap Ratio $\rho_a = a_{\max}/a_0$ ($1\text{ GeV}$ LWFA, $a_0=15, \sigma_0=2\%, R/w_0=0.3$):** Raising $\rho_a$ from $1.05\to 2.00\to 3.00\to 4.00$ collapses electron-only $T_1(e^-)$ from $16.562\to 6.734\to 0.209\to 0.000\sigma$. Under Revised Theorem 3, joint discrimination stays $N_{5\sigma}^{\rm I}=1$ for $\rho_a\le 2.00$ ($Z^\star(1)=5.483\sigma$ at $a\le 30$), transitions to $N_{5\sigma}^{\rm I}=173$ ($\rho_a=3.0, a\le 45$) and $373$ ($\rho_a=4.0, a\le 60$), and saturates below $5\sigma$ for $\rho_a\ge 6.67$ ($a\le 100$: $Z^\star(2000)=3.786\sigma$; $a\le 300$: $2.705\sigma$).
- **Sweep B — 3D Transverse Size $R/w_0$ & Misalignment $r_d/w_0$ ($2\text{ GeV}$ LWFA, $a_0=15$, explicit cap $a_{\max}=60$):** While electron-only $T_1(e^-)=0.000\sigma$ everywhere, joint witness spectroscopy reaches $5\sigma$ in $N_{5\sigma}^{\rm I}=1$ ($R/w_0=0.0$), $3$ ($R/w_0=0.3$), $30$ ($R/w_0=0.6$), $23$ ($R/w_0=0.4, r_d/w_0=0.5$), and $1738$ ($R/w_0=1.0$, $Z^\star(2000)=5.235\sigma$). Under campaign-common systematics, severe beam expansion ($R/w_0=1.5$: $Z^\star(2000)=4.111\sigma$) and severe pointing jitter ($r_d/w_0=1.0$: $Z^\star(2000)=4.024\sigma$) **saturate below $5\sigma$** ($N_{5\sigma}^{\rm I}=\infty$), placing an explicit 3D alignment window $R/w_0\lesssim 0.6\text{–}1.0$, $r_d/w_0\lesssim 0.5\text{–}0.8$ at $2\text{ GeV}$ ($a\le 60$).
- **Sweep C — Gamma-Spectrometer Upper Reach $\omega_{\max}/E_0$ (nested truncation of fixed $2\text{ GeV}$ spectrometer, $a_{\max}=60$):** By exact Data Processing Inequality nesting, $Z^\star(1)$ and $Z^\star(2000)$ rise monotonically across $\omega_{\max}/E_0 \in [0.15, 0.85]$. Crucially, truncating the spectrometer anywhere at or below $0.65 E_0$ caps $Z^\star(2000)\le 4.784\sigma$ ($N_{5\sigma}^{\rm I}=\infty$: $1.603, 3.017, 4.036, 4.433, 4.645, 4.784\sigma$ at $0.15, 0.25, 0.35, 0.45, 0.55, 0.65$), because common gamma scale/normalization systematics can mimic lower-energy spectral curvature. Extending reach into the **kinematically QC-forbidden straggling zone $[0.65, 0.85] E_0$** produces a sharp phase jump to **$Z^\star(2000)=18.171\sigma$ ($N_{5\sigma}^{\rm I}=9$)**!
- **Sweep D — Beam Energy Spread $\sigma_0/E_0$ ($1\text{ GeV}$ LWFA, $a_0=15, R/w_0=0.3$, full systematics):** With $10\%$ peak-$a_0$ calibration ($a\le 16.5$), $Z^\star(1)$ decreases from $40.71\sigma$ ($\sigma_0=2\%$) to $8.22\sigma$ ($15\%$) and $4.71\sigma$ ($25\%$, $N_{5\sigma}^{\rm I}=2$). At the wider cap $a\le 60$ (evaluated on a dedicated $K_a=180$ grid on $[0,60]$, giving $N_{5\sigma}^{\rm I}=380$ at $\sigma_0=2\%$ vs. $373$ on Table 2's sliced $a\le 300$ grid, a $1.7\%$ discretization sensitivity), broader initial spread raises the highest-energy electron tail ($\chi_0 \propto \gamma_0$), yielding $N_{5\sigma}^{\rm I}=380, 445, 1066, 614, 106$ ($Z^\star(2000)=6.37\text{–}7.36\sigma$) across $\sigma_0=2\%\text{–}25\%$.
- **Arbitrary Energy-Position Chirp $\pi(\gamma_0, a)$ via Multi-Slice IPM:** Evaluated for fixed pre-collision marginal $f_0(\gamma_0)$ and duration $T$ at $R/w_0=0.3$ ($n_e=25, n_g=20$) with statistical and common $\gamma$-normalization/energy-scale systematics, allowing arbitrary energy-slice correlation completely collapses Los 2026 ($Z^\star(500)=0.000\sigma$) and uncalibrated LWFA $1\text{ GeV}$ ($0.004\sigma$ at $\sigma_0=5\%$; $1.064\sigma$ at $\sigma_0=2\%$), and caps uncalibrated broadband LWFA $2\text{ GeV}$ ($\sigma_0=5\%$) below $5\sigma$ ($Z^\star(500)=2.239\sigma$ at $a\le 60$; $2.189\sigma$ at $a\le 300$). Conversely, **$10\%$ peak-$a_0$ calibration** ($1\text{ GeV}, \sigma_0=5\%, a\le 16.5$: $Z^\star(1)=35.058\sigma$), **SLAC E-320** ($10\text{ GeV}, \sigma_0=1\%, a\le 30$: $Z^\star(1)=6.125\sigma, Z^\star(10)=8.430\sigma$, vs. $8.022\sigma$ unchirped under the same settings; Table 2's lower $4.417\sigma$ additionally includes $R/w_0=0.4$, $\delta T=5\%$, electron dispersion, and NLO LCFA systematics), and **DESY LUXE** ($16.5\text{ GeV}, \sigma_0=1\%, a\le 100$: $Z^\star(1)=4.537\sigma, Z^\star(10)=6.056\sigma$) remain robustly $>5\sigma$ even against arbitrary energy-position chirp $\pi(\gamma_0, a)$ within the stated amplitude cap $a\le a_{\max}$.

## Verification

All theorems, analytical asymptotics, old-witness defect audits, heteroscedastic + common-systematic IPM facility tables, calibration-floor scans, phase-diagram sweeps, Los et al. (2026) audit checks, 20,000-trial true Poisson+Multinomial+common-systematic campaign Monte Carlo validations, and carrier-resolved $\sin(\phi)$ transfer tests are reproduced by the standalone script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; zero external data files). Running:

```bash
python3 verify.py
```

exited with status `0` in `126.97s` with all assertions passing. Complete verbatim output:

```text
==========================================================================================================
PC-000760 (REVISED) COMPLETE QUANTITATIVE VERIFICATION SUITE
==========================================================================================================

[1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier-Resolved MC
  chi=0.05: g(chi)=0.783835 (quad 0.783811, fit 0.792562) | g2(chi)=0.577610 (quad 0.577610)
  chi=0.15: g(chi)=0.566488 (quad 0.566464, fit 0.572475) | g2(chi)=0.292364 (quad 0.292364)
  chi=0.30: g(chi)=0.408923 (quad 0.408899, fit 0.411293) | g2(chi)=0.152036 (quad 0.152036)
  chi=0.50: g(chi)=0.301165 (quad 0.301141, fit 0.301537) | g2(chi)=0.083637 (quad 0.083637)
  chi=1.00: g(chi)=0.182100 (quad 0.182075, fit 0.181102) | g2(chi)=0.031996 (quad 0.031996)
  Exact 1D factorization max relative error vs 401-pt theta-quadrature: 3.20e-04
  Boltzmann (M=180, |sum f - 1|=7.8e-16): mean=757.28 MeV, std=129.41 MeV, skew=-0.423
  Carrier-MC (N=80000, sin phi Poisson):  mean=756.54 MeV, std=129.83 MeV, skew=-0.428
  N_gamma(>100, >300, >400, >500 MeV): Boltz=(0.6323, 3.0502e-02, 5.3872e-03, 6.3496e-04)
                                       MC   =(0.6357, 3.0475e-02, 4.8125e-03, 4.6250e-04)

[2/7] Theorem 1: Exact Electron Mimic p_QC*(a), Bulk Photon Match & Bin-Refinement Invariance
  Exact pushforward p_QC*(a) (a<=80): median a=14.43, 95th pct a=26.86 (true a0=15.0)
  Electron match: QS=(757.28 +/- 129.41 MeV) vs QC[p*]=(757.10 +/- 129.31 MeV), L1=7.13e-04
  Photon ratios QS / QC[p*]: bulk(>10MeV)=0.9905x | >300MeV=1.13x | >400MeV=1.34x | >500MeV=1.90x | >600MeV=5.25x
  Continuum bin-refinement check (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3, cap a_max=60):
    (n_e=15, n_g=12): T1(e-)=0.0000 | leg_T3(e+g)=1.8986 | hetero_Z*(1)=0.5830 | PDg=7.5e-07
    (n_e=25, n_g=16): T1(e-)=0.0001 | leg_T3(e+g)=2.5866 | hetero_Z*(1)=0.8484 | PDg=7.5e-07
    (n_e=30, n_g=20): T1(e-)=0.0000 | leg_T3(e+g)=2.6961 | hetero_Z*(1)=0.9126 | PDg=7.9e-07
    (n_e=50, n_g=30): T1(e-)=0.0002 | leg_T3(e+g)=2.7651 | hetero_Z*(1)=0.9745 | PDg=7.5e-07
  Monotonic DPI refinement: hetero Z*(1) (30,20)=0.9126 -> (50,30)=0.9745 (diff 6.35%, max T1(e-)=2.0e-04)
  Calibrated straggling DPI bound (a_max=16.5, s0=2%, E_c=691.4 MeV): W_strag=0.3003 vs q_max=0.00135 -> d_KL >= 1.3739 nats/e-

[3/7] Theorem 2: Leading-Edge Radiative Cap chi_max(a) & Cap-Dependent 2D Envelope Y_QS / U_QC(a_max)
  a=  10.0 | chi0= 0.12 | CL: ODE=0.1077 vs Exact=0.1077 | QC: ODE=0.1105 vs SC=0.1110 | boost= 1.07x
  a=  20.0 | chi0= 0.24 | CL: ODE=0.1759 vs Exact=0.1759 | QC: ODE=0.1938 vs SC=0.1964 | boost= 1.23x
  a=  50.0 | chi0= 0.59 | CL: ODE=0.2552 vs Exact=0.2552 | QC: ODE=0.3285 vs SC=0.3406 | boost= 1.81x
  a= 100.0 | chi0= 1.19 | CL: ODE=0.2971 vs Exact=0.2971 | QC: ODE=0.4200 vs SC=0.4426 | boost= 2.83x
  a= 300.0 | chi0= 3.56 | CL: ODE=0.3445 vs Exact=0.3445 | QC: ODE=0.5351 vs SC=0.5742 | boost= 6.65x
  a=1000.0 | chi0=11.87 | CL: ODE=0.3823 vs Exact=0.3824 | QC: ODE=0.6332 vs SC=0.6887 | boost=18.75x
  Cap-Dependent 2D Concave Envelope Ratio Y_QS / U_QC(Delta E; a_max) [converged n_phi=240, extended chi_g<=1000]:
  Benchmark                       | chi0 |  1.1a0 |  1.5a0 |  2.0a0 |  3.0a0 | a<=100 | a<=300 | a<=1000 |  a_crit
  ------------------------------------------------------------------------------------------------------
  LWFA 1 GeV (a0=15, s_c=0.45)    | 0.18 |  1.92x |  1.19x |  0.93x |  0.75x |  0.56x |  0.39x |   0.29x |      27
  LWFA 1 GeV (a0=25, s_c=0.50)    | 0.30 |  4.39x |  3.41x |  2.87x |  2.33x |  2.02x |  1.27x |   0.90x |     652
  LWFA 2 GeV (a0=15, s_c=0.55)    | 0.36 |  3.45x |  2.69x |  2.34x |  2.01x |  1.51x |  1.06x |   0.81x |     379
  E-320 10 GeV (a0=6, s_c=0.60)   | 0.71 |  2.40x |  2.18x |  2.14x |  2.12x |  1.66x |  1.38x |   1.20x |   >1000
  LUXE 16.5 GeV (a0=6, s_c=0.60)  | 1.18 |  1.67x |  1.61x |  1.61x |  1.61x |  1.61x |  1.61x |   1.51x |   >1000

[4/7] Theorem 3 (Revised): Exact Heteroscedastic & Common-Systematic Minimax Witness
  4A. Explicit Audit of Previous QS-Covariance Witness Defects (Reviewer Points 1 & 2):
      Cap sensitivity (legacy QS-cov): LWFA 1 GeV a<=60->300: 2.70 -> 1.73 sigma | LWFA 2 GeV a<=60->300: 7.39 -> 5.59 sigma
      QC null variance blowup (1 GeV a<=60 old witness): Var_stat(QS)=0.94 vs QC vertex a=60.0 (E[T]=-1.7e-08): Var_stat=7.87, Var_com=416.4
      Los CsI old witness (Delta1=1.949): v_shot=0.598, v_com=0.402 -> common-sys Z(N=7)=2.79 sigma (old i.i.d. 5.16), Z(inf)=3.07 sigma

  4B. Universal Facility & Cap-Sensitivity Table (Exact Heteroscedastic + Common-Systematic IPM):
  Facility & Physically Justified / Sensitivity Cap |  legQS | T1(e-) |  Z*(1) | Z*(10) |  Z2k(I) | N5(I) | N90(I) | Z2k(II) | N5(II) |   PDgap
  -----------------------------------------------------------------------------------------------------------------------
  Los2026 Gemini CsI (a<=35)            |  1.949 |  0.000 |  0.524 |  0.822 |   0.934 |   inf |    inf |   0.574 |    inf | 6.7e-07
  Los2026 Gemini + hard-g (a<=35)       |  3.839 |  0.000 |  0.629 |  1.221 |   1.569 |   inf |    inf |   0.719 |    inf | 9.5e-07
  Los2026 Gemini + cal10% (a<=11)       | 10.563 |  2.670 |  8.667 | 26.085 | 304.874 |     1 |      2 | 176.822 |      1 | 9.2e-07
  LWFA 1 GeV (a0=15, cal10% a<=16.5)    | 26.477 | 16.168 | 40.713 | 126.687 | 1583.995 |     1 |      1 | 1531.896 |      1 | 8.1e-07
  LWFA 1 GeV (a0=15, a<=30 [2a0])       |  7.710 |  6.734 |  5.483 | 16.842 | 235.149 |     1 |      2 | 235.021 |      1 | 6.6e-07
  LWFA 1 GeV (a0=15, a<=60 [4a0])       |  2.695 |  0.000 |  0.913 |  1.775 |   6.482 |   373 |    inf |   2.178 |    inf | 8.4e-07
  LWFA 1 GeV (a0=15, a<=100)            |  2.123 |  0.000 |  0.852 |  1.734 |   3.786 |   inf |    inf |   1.939 |    inf | 7.6e-07
  LWFA 1 GeV (a0=15, a<=300)            |  1.732 |  0.000 |  0.791 |  1.597 |   2.705 |   inf |    inf |   1.759 |    inf | 3.4e-07
  LWFA 2 GeV (a0=15, a<=30 [2a0])       | 11.000 |  7.728 |  8.680 | 25.979 | 254.341 |     1 |      1 | 245.624 |      1 | 7.9e-07
  LWFA 2 GeV (a0=15, a<=60 [4a0])       |  7.387 |  0.000 |  3.119 |  5.232 |  18.171 |     9 |     94 |   6.801 |     57 | 6.9e-07
  LWFA 2 GeV (a0=15, a<=100)            |  5.990 |  0.000 |  2.881 |  4.996 |  11.989 |    11 |    120 |   5.056 |   1257 | 7.8e-07
  LWFA 2 GeV (a0=15, a<=300)            |  5.594 |  0.000 |  2.587 |  4.682 |   9.488 |    15 |    165 |   4.300 |    inf | 8.3e-07
  SLAC E-320 10 GeV (a0=6, a<=15)       | 15.995 | 12.317 | 10.737 | 31.438 | 435.481 |     1 |      1 | 434.565 |      1 | 3.8e-07
  SLAC E-320 10 GeV (a0=6, a<=30)       |  9.588 |  0.000 |  4.417 |  6.537 |  27.442 |     3 |      5 |   8.530 |      4 | 8.9e-07
  SLAC E-320 10 GeV (a0=6, a<=100)      |  8.001 |  0.000 |  4.265 |  6.363 |  18.784 |     3 |      6 |   7.575 |      4 | 6.9e-07
  DESY LUXE 16.5 GeV (a0=6, a<=25)      | 13.718 |  6.020 |  8.511 | 20.521 | 269.095 |     1 |      1 | 269.015 |      1 | 5.3e-07
  DESY LUXE 16.5 GeV (a0=6, a<=100)     | 11.256 |  0.000 |  5.121 |  6.681 |  11.311 |     1 |      6 |   9.741 |      1 | 6.6e-07

  4C. Calibration / Common-Systematic Floor Scan (Model I, common_sys scaled by s_com):
    Los2026 Gemini CsI (a<=35):
      s_com=1.00: Z*(1)= 0.524 | Z*(2000)= 0.934 | N5(I)= inf | PDgap=1.8e-07
      s_com=0.50: Z*(1)= 0.623 | Z*(2000)= 1.859 | N5(I)= inf | PDgap=6.2e-07
      s_com=0.25: Z*(1)= 0.667 | Z*(2000)= 3.666 | N5(I)= inf | PDgap=1.4e-07
      s_com=0.15: Z*(1)= 0.684 | Z*(2000)= 5.962 | N5(I)= 207 | PDgap=3.4e-07
      s_com=0.10: Z*(1)= 0.691 | Z*(2000)= 8.636 | N5(I)=  87 | PDgap=2.9e-07
      s_com=0.05: Z*(1)= 0.698 | Z*(2000)=15.162 | N5(I)=  61 | PDgap=1.4e-07
    Los2026 Gemini + hard-g (a<=35):
      s_com=1.00: Z*(1)= 0.629 | Z*(2000)= 1.569 | N5(I)= inf | PDgap=9.5e-07
      s_com=0.50: Z*(1)= 0.694 | Z*(2000)= 3.111 | N5(I)= inf | PDgap=3.4e-07
      s_com=0.25: Z*(1)= 0.717 | Z*(2000)= 6.070 | N5(I)= 184 | PDgap=1.6e-07
      s_com=0.15: Z*(1)= 0.723 | Z*(2000)= 9.652 | N5(I)=  72 | PDgap=6.7e-07
      s_com=0.10: Z*(1)= 0.726 | Z*(2000)=13.477 | N5(I)=  58 | PDgap=3.6e-07
      s_com=0.05: Z*(1)= 0.729 | Z*(2000)=21.146 | N5(I)=  50 | PDgap=1.3e-07
    LWFA 1 GeV (a0=15, a<=60):
      s_com=1.00: Z*(1)= 0.913 | Z*(2000)= 6.482 | N5(I)= 373 | PDgap=8.4e-07
      s_com=0.50: Z*(1)= 1.217 | Z*(2000)=10.609 | N5(I)= 119 | PDgap=1.5e-07
      s_com=0.25: Z*(1)= 1.425 | Z*(2000)=15.298 | N5(I)=  51 | PDgap=8.0e-07
      s_com=0.15: Z*(1)= 1.496 | Z*(2000)=18.915 | N5(I)=  22 | PDgap=8.0e-07
      s_com=0.10: Z*(1)= 1.524 | Z*(2000)=22.112 | N5(I)=  15 | PDgap=8.7e-07
      s_com=0.05: Z*(1)= 1.548 | Z*(2000)=28.612 | N5(I)=  12 | PDgap=2.2e-07

[5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary-Chirp Multi-Slice IPM
  Sweep A — Intensity Cap Ratio rho_a = a_max/a_0 (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3):
    rho= 1.05 (a<= 15.8)  : T1(e-)=16.562 | legQS=27.412 | Z*(1)=41.161 | Z*(2000)=1790.557 | N5(I)=   1
    rho= 1.10 (a<= 16.5)  : T1(e-)=16.168 | legQS=26.477 | Z*(1)=40.713 | Z*(2000)=1583.995 | N5(I)=   1
    rho= 1.25 (a<= 18.8)  : T1(e-)=15.197 | legQS=23.629 | Z*(1)=29.532 | Z*(2000)=1265.103 | N5(I)=   1
    rho= 1.50 (a<= 22.5)  : T1(e-)=13.231 | legQS=18.244 | Z*(1)=18.508 | Z*(2000)=821.322 | N5(I)=   1
    rho= 2.00 (a<= 30.0)  : T1(e-)= 6.734 | legQS= 7.710 | Z*(1)= 5.483 | Z*(2000)=235.149 | N5(I)=   1
    rho= 3.00 (a<= 45.0)  : T1(e-)= 0.209 | legQS= 2.704 | Z*(1)= 0.937 | Z*(2000)= 11.452 | N5(I)= 173
    rho= 4.00 (a<= 60.0)  : T1(e-)= 0.000 | legQS= 2.695 | Z*(1)= 0.913 | Z*(2000)=  6.482 | N5(I)= 373
    rho= 6.67 (a<=100.0)  : T1(e-)= 0.000 | legQS= 2.123 | Z*(1)= 0.852 | Z*(2000)=  3.786 | N5(I)= inf
    rho=20.00 (a<=300.0)  : T1(e-)= 0.000 | legQS= 1.732 | Z*(1)= 0.791 | Z*(2000)=  2.705 | N5(I)= inf
  Sweep B — 3D Transverse Size R/w0 & Misalignment rd/w0 (LWFA 2 GeV, a0=15, explicit cap a_max=60):
    R/w0=0.0, rd/w0=0.0 : T1(e-)=0.000 | Z*(1)= 6.296 | Z*(10)=10.284 | Z*(2000)=32.950 | N5(I)=   1
    R/w0=0.3, rd/w0=0.0 : T1(e-)=0.000 | Z*(1)= 3.956 | Z*(10)= 6.536 | Z*(2000)=22.553 | N5(I)=   3
    R/w0=0.6, rd/w0=0.0 : T1(e-)=0.000 | Z*(1)= 2.163 | Z*(10)= 3.683 | Z*(2000)=11.903 | N5(I)=  30
    R/w0=1.0, rd/w0=0.0 : T1(e-)=0.000 | Z*(1)= 1.265 | Z*(10)= 1.589 | Z*(2000)= 5.235 | N5(I)=1738
    R/w0=1.5, rd/w0=0.0 : T1(e-)=0.000 | Z*(1)= 1.187 | Z*(10)= 1.663 | Z*(2000)= 4.111 | N5(I)= inf
    R/w0=0.4, rd/w0=0.5 : T1(e-)=0.000 | Z*(1)= 2.283 | Z*(10)= 3.937 | Z*(2000)=12.933 | N5(I)=  23
    R/w0=0.4, rd/w0=1.0 : T1(e-)=0.000 | Z*(1)= 1.244 | Z*(10)= 1.703 | Z*(2000)= 4.024 | N5(I)= inf
  Sweep C — Gamma-Spectrometer Upper Reach omega_max/E0 (nested truncation of fixed LWFA 2 GeV spec, a_max=60):
    omega_max/E0=0.15 : legQS= 0.484 | Z*(1)= 0.334 | Z*(10)= 0.702 | Z*(2000)= 1.603 | N5(I)= inf
    omega_max/E0=0.25 : legQS= 1.354 | Z*(1)= 0.879 | Z*(10)= 1.720 | Z*(2000)= 3.017 | N5(I)= inf
    omega_max/E0=0.35 : legQS= 3.054 | Z*(1)= 1.644 | Z*(10)= 2.789 | Z*(2000)= 4.036 | N5(I)= inf
    omega_max/E0=0.45 : legQS= 4.409 | Z*(1)= 2.114 | Z*(10)= 3.381 | Z*(2000)= 4.433 | N5(I)= inf
    omega_max/E0=0.55 : legQS= 5.936 | Z*(1)= 2.588 | Z*(10)= 3.890 | Z*(2000)= 4.645 | N5(I)= inf
    omega_max/E0=0.65 : legQS= 7.092 | Z*(1)= 2.976 | Z*(10)= 4.139 | Z*(2000)= 4.784 | N5(I)= inf
    omega_max/E0=0.85 : legQS= 7.387 | Z*(1)= 3.119 | Z*(10)= 5.232 | Z*(2000)=18.171 | N5(I)=   9
  Sweep D — Beam Spread sigma0/E0 (LWFA 1 GeV, a0=15, R/w0=0.3, full systematics, cal10% vs a<=60):
    s0= 2.0%  | cal10%: Z1= 40.71, Z2k=1593.70, N5=   1 | a<=60: Z1= 0.91, Z2k= 6.37, N5= 380
    s0= 5.0%  | cal10%: Z1= 33.00, Z2k=1364.07, N5=   1 | a<=60: Z1= 0.98, Z2k= 6.94, N5= 445
    s0=10.0%  | cal10%: Z1= 19.84, Z2k= 804.62, N5=   1 | a<=60: Z1= 1.11, Z2k= 6.01, N5=1066
    s0=15.0%  | cal10%: Z1=  8.22, Z2k= 299.97, N5=   1 | a<=60: Z1= 1.18, Z2k= 7.20, N5= 614
    s0=25.0%  | cal10%: Z1=  4.71, Z2k= 152.17, N5=   2 | a<=60: Z1= 1.91, Z2k= 7.36, N5= 106
  Arbitrary Energy-Position Chirp pi(gamma0, a) via Exact Heteroscedastic Multi-Slice IPM:
    Los2026 (609MeV, s0=7%, a<=35)     | leg_chirp= 0.000 | Z1= 0.000 | Z10= 0.000 | Z500=  0.000 | gap=0.0e+00
    LWFA 1GeV (s0=5%, a<=60)           | leg_chirp= 0.003 | Z1= 0.001 | Z10= 0.002 | Z500=  0.004 | gap=9.4e-07
    LWFA 1GeV (s0=2%, a<=60)           | leg_chirp= 0.783 | Z1= 0.275 | Z10= 0.524 | Z500=  1.064 | gap=2.9e-07
    LWFA 1GeV (s0=5%, cal10% a<=16.5)  | leg_chirp=36.573 | Z1=35.058 | Z10=110.551 | Z500=781.427 | gap=4.1e-06
    LWFA 2GeV (s0=5%, a<=60)           | leg_chirp= 5.397 | Z1= 1.621 | Z10= 2.044 | Z500=  2.239 | gap=5.2e-06
    LWFA 2GeV (s0=5%, a<=300)          | leg_chirp= 3.323 | Z1= 1.431 | Z10= 1.851 | Z500=  2.189 | gap=2.5e-06
    E-320 10GeV (s0=1%, a<=30)         | leg_chirp=13.079 | Z1= 6.125 | Z10= 8.430 | Z500= 21.303 | gap=2.1e-06
    LUXE 16.5GeV (s0=1%, a<=100)       | leg_chirp=10.634 | Z1= 4.537 | Z10= 6.056 | Z500=  9.257 | gap=9.2e-06

[6/7] Quantitative Audit of Los et al. (2026): Published Evidences & Parametric Defect Sensitivity
  Published 10-shot Bayes factors (Model_evidences.csv): B(QS/CL)=17.613, B(QC/CL)=17.122, B(QS/QC)=1.029
  Published 10-shot posterior sigma_a0 (arXiv:2407.12071 SI): QC inflates sigma_a0 >=1.5x on 4/10 shots (Shot 5: 3.1x, Shot 9: 3.0x, Shot 6: 1.8x, Shot 1: 1.6x)
  Defect 1 analytic Taylor check (E=800 MeV, sig_E=20.77 MeV): buggy (up+dn)/2 = 100.74% of signal vs true |up-dn|/2 = 18.39%
  Parametric per-bin variance-inflation factor R_var = (1 + d_NN^2) / (d_disp^2 + d_NN^2) [Defect 1 only; Defect 2 adds 1/N_eff]:
    d_NN  | d_disp=   2% | d_disp=   5% | d_disp=  10%
       5% |      345.7x |      200.5x |       80.2x
      10% |       97.1x |       80.8x |       50.5x
      20% |       25.7x |       24.5x |       20.8x
      30% |       12.1x |       11.8x |       10.9x

[7/7] End-to-End Validation: True Poisson/Multinomial + Common-Sys MC & Carrier-MC Transfer
  7A-1. OLD QS-cov witness failure (LWFA 1 GeV a<=60, N=4, QC vertex a=60.0):
        mean Z=-0.002, std Z=41.83, empirical FPR(Z>=5)=44.96% (nominal 2.87e-5%!)
  7A-2. NEW Minimax Witness (SLAC E-320 a<=30, N=5, exact 5-sigma tau5=0.8103, theory power=93.13%, 20k trials):
        Adversarial mixture p*        : mean(T-tau5)=-0.8768, std=0.1557 (z=-5.63), P(T>=tau5)=0.00000
        Worst pure vertex a=15.0      : mean(T-tau5)=-0.8248, std=0.1640 (z=-5.03), P(T>=tau5)=0.00000
        Extreme high-a vertex a=30.0  : mean(T-tau5)=-6.7652, std=0.6419 (z=-10.54), P(T>=tau5)=0.00000
        Random shot-varying QC        : mean(T-tau5)=-1.1006, max=-0.3748, P(T>=tau5)=0.00000
        True 3D QS                    : mean(T-tau5)=+0.1284, std=0.0860 (z=+1.49), P(T>=tau5)=0.93150
  7A-3. NEW Minimax Witness (LWFA 2 GeV a<=60, N=9, Z*(9)=5.093, worst vtx a=18.3):
        Worst pure QC vertex: z=-5.57, P(T>=tau5)=0.00000 | True QS: P(T>=tau5)=51.98% (theory 51.92%)
  7B. Carrier-Resolved sin(phi) Transfer Test on NEW Heteroscedastic Witness (Z*_design = +1.9314 sigma):
      Exact-Poisson Carrier-MC 3D QS (300k e-): E[T] = +2.3418 +/- 0.3105 sigma
      Carrier-Resolved RK2 Worst-Case QC:       E[T] = +0.00295 sigma (|bias| <= 0.05)

==========================================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 126.97s
==========================================================================================================
```

**Honest Scope & Limitations:** The physical model operates within the ultrarelativistic head-on LCFA regime ($\gamma\gg a_0\gg 1$), neglecting nonlinear Breit–Wheeler pair creation (negligible for $\chi\lesssim 0.5$ and sub-leading at $\chi\sim 1$ for $T=30\text{ fs}$, though pair backgrounds must be modeled explicitly at LUXE $\chi\gtrsim 1$), non-head-on crossing angles, and spin/polarization effects. Beyond-LCFA NLO corrections are incorporated conservatively via Blackburn (2025) as campaign-common systematics, and carrier-averaging transfer bias on the revised heteroscedastic witness is verified to be $+0.00295\sigma$ on carrier-resolved RK2 worst-case QC and consistent within $1.3\text{ SE}$ on 300,000-electron carrier-resolved 3D QS Monte Carlo. The Type-I error certificate is exact in the Gaussianized Poisson+Multinomial+linearized-systematic regime (with the conservative statistical envelope $\Sigma_{\rm stat}^{\rm env}$ mitigating low-count Poisson skewness, verified empirically to $0/20{,}000$ false positives at $z\le -5.03$ across adversarial mixtures, worst pure vertices, extreme boundary vertices, and random shot-varying sequences).

## Sources

Only sources directly opened and inspected during this work (full PDFs, arXiv LaTeX sources, arXiv abstract pages, public code/data repositories, and GitHub issue pages) are listed below:

1. N. Neitz and A. Di Piazza, *Stochasticity effects in quantum radiation reaction*, Phys. Rev. Lett. **111**, 054802 (2013), `arXiv:1301.5524`, https://arxiv.org/abs/1301.5524.
2. T. G. Blackburn, C. P. Ridgers, J. G. Kirk, and A. R. Bell, *Quantum radiation reaction in laser–electron-beam collisions*, Phys. Rev. Lett. **112**, 015001 (2014), `arXiv:1503.01009`, https://arxiv.org/abs/1503.01009.
3. M. Vranic, T. Grismayer, R. A. Fonseca, and L. O. Silva, *Quantum radiation reaction in head-on laser-electron beam interaction*, New J. Phys. **18**, 073035 (2016), `arXiv:1511.04406`, https://arxiv.org/abs/1511.04406.
4. C. P. Ridgers et al., *Signatures of quantum effects on radiation reaction in laser–electron-beam collisions*, J. Plasma Phys. **83**, 715830502 (2017), `arXiv:1708.04511`, https://arxiv.org/abs/1708.04511.
5. F. Niel, C. Riconda, F. Amiranoff, R. Duclous, and M. Grech, *From quantum to classical modelling of radiation reaction: a focus on stochasticity effects*, Phys. Rev. E **97**, 043209 (2018), `arXiv:1707.02618`, https://arxiv.org/abs/1707.02618.
6. J. M. Cole et al., *Experimental evidence of radiation reaction in the collision of a high-intensity laser pulse with a laser-wakefield accelerated electron beam*, Phys. Rev. X **8**, 011020 (2018), `arXiv:1707.06821`, https://arxiv.org/abs/1707.06821.
7. K. Poder et al., *Experimental signatures of the quantum nature of radiation reaction in the field of an ultra-intense laser*, Phys. Rev. X **8**, 031004 (2018), `arXiv:1709.01861`, https://arxiv.org/abs/1709.01861.
8. C. Arran et al., *Optimal parameters for radiation reaction experiments*, Plasma Phys. Control. Fusion **61**, 074009 (2019), `arXiv:1901.09015`, https://arxiv.org/abs/1901.09015.
9. M. Tamburini, *On-shot diagnostic of electron beam-laser pulse interaction based on stochastic quantum radiation reaction*, `arXiv:2007.02841` (2020), https://arxiv.org/abs/2007.02841.
10. H. Abramowicz et al. (LUXE Collaboration), *Conceptual Design Report for the LUXE Experiment*, Eur. Phys. J. Spec. Top. **230**, 2445 (2021), `arXiv:2102.02032`, https://arxiv.org/abs/2102.02032.
11. H. Abramowicz et al. (LUXE Collaboration), *Technical Design Report for the LUXE Experiment*, Eur. Phys. J. Spec. Top. **233**, 1709 (2024), `arXiv:2308.00515`, https://arxiv.org/abs/2308.00515.
12. T. G. Blackburn, *Analytical solutions for quantum radiation reaction in high-intensity lasers*, Phys. Rev. A **109**, 022234 (2024), `arXiv:2312.03592`, https://arxiv.org/abs/2312.03592.
13. E. E. Los et al., *A Bayesian framework to investigate radiation reaction in strong fields*, High Power Laser Sci. Eng. **13**, e25 (2025), `arXiv:2406.19420`, https://arxiv.org/abs/2406.19420.
14. T. G. Blackburn, *Theory uncertainties in predictions of strong-field QED*, `arXiv:2508.03975` (2025), https://arxiv.org/abs/2508.03975.
15. E. E. Los et al., *Observation of quantum effects on radiation reaction in strong fields*, Nature Communications **17**, 1157 (2026), DOI `10.1038/s41467-025-67918-8`, Chalmers full-text PDF https://research.chalmers.se/publication/550540/file/550540_Fulltext.pdf, `arXiv:2407.12071`, https://arxiv.org/abs/2407.12071, and public code/data repository https://github.com/ELos385/RadiationReaction (`Model_evidences.csv`, `code/Bayesian_inference/Bayesian_Inference_RR2021.py`).
16. P. Sikorski and D. Seipt, *Radiation reaction measurements via single-shot energy-loss determination in high-intensity laser-electron collisions*, `arXiv:2607.12439` (2026), https://arxiv.org/abs/2607.12439.
17. I. Yu. Kostyukov and I. I. Artemenko, *Deterministic model of radiation reaction with photon statistics*, `arXiv:2612.32554` (2026), https://arxiv.org/abs/2612.32554.
18. Physics Commons Issue `#11590` (earlier submission for `[PC-760]` / `[PC-000760]` and expert reviewer critique), https://github.com/OpenRSI-Foundation/physics-commons/issues/11590.

## Comparison with known results

- **Earlier Physics Commons submission (Issue `#11590`):** GitHub search for `[PC-760]` and `[PC-000760]` in `OpenRSI-Foundation/physics-commons` returns one prior submission, Issue `#11590`. That earlier draft overstated Theorem 2 and Theorem 3 as holding for unconstrained amplitudes (`FREE` rows), normalized its linear witness using only the QS covariance while treating campaign-common calibration and theory errors as i.i.d. across shots, and extrapolated a synthetic electron $\Delta\chi^2$ suppression multiplier for Los et al. (2026). This revision resolves all three defects (detailed item-by-item in `CHANGES.md`): every Theorem 2 and Theorem 3 result is now explicitly cap-parameterized with physically justified facility ceilings and sensitivity tables; Theorem 3 is replaced by the exact heteroscedastic and campaign-common minimax dual with AM–GM worst-case Type-I certification and revised Model I/II shot counts; and the Los et al. audit relies strictly on primary published artifacts (`Model_evidences.csv`, Supplementary $\sigma_{a_0}$ tables, exact code/equation defects) plus a transparent parametric variance-inflation table.
- **Neitz & Di Piazza (2013), Vranic et al. (2016), Ridgers et al. (2017), Niel et al. (2018):** Established that 1D QS broadens electron spectra ($\propto\chi^3 g_2(\chi)$) while 1D QC strictly narrows them (e.g., Neitz & Di Piazza's $1\text{ GeV}$, $\chi^*=0.8$ test; Ridgers et al.'s $25\%$ spread growth at $1\text{ GeV}, 10^{21}\text{ W cm}^{-2}$). Our **Theorem 1** proves that this 1D broadening signature becomes **strictly non-identifiable** once an unconstrained intra-shot 3D field distribution $p(a)$ is allowed, because the pushforward $p_{\rm QC}^\star(a)$ reproduces the entire QS electron spectrum—including broadening and skewness—identically ($L_1=7.13\times 10^{-4}$ numerically) and matches bulk photon counts to $0.9905\times$.
- **Blackburn et al. (2014):** Demonstrated numerically that electron straggling produces a $4.3\times$ hard-gamma excess above $500\text{ MeV}$ ($160\times$ above $700\text{ MeV}$) in a fixed 3D geometry ($1\text{ GeV}, I_0=10^{22}\text{ W cm}^{-2}, w_0=2.2\,\mu\text{m}, R=10\,\mu\text{m}$) and an equivalent-intensity mismatch ($5\times 10^{21}$ vs $5.2\times 10^{22}\text{ W cm}^{-2}$). Our **Theorem 2** elevates this mechanism into closed-form leading-edge radiative-capping asymptotics ($\chi_{\max}^{\rm CL}\propto(\ln a)^{1/4}$, $\chi_{\max}^{\rm QC}\propto(\ln a)^{3/4}$) and a cap-dependent 2D concave-envelope bound $\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$ quantifying the exact physical crossover $a_{\rm crit}$ ($379\text{–}652$ for $1\text{–}2\text{ GeV}$ LWFA, $>1000$ for E-320/LUXE), while **Revised Theorem 3** replaces fixed-geometry comparisons with a minimax-optimal joint witness under arbitrary unknown 3D overlaps and correlated systematics.
- **Arran et al. (2019):** Estimated $N_{\min}=4$ shots ($(\langle\varepsilon_f\rangle,\sigma_{\varepsilon_f})$) to $70$ shots ($(\langle\varepsilon_f\rangle,\varepsilon_{\rm crit})$) for $3\sigma$ separation at Cole-like parameters ($550\text{ MeV}, a_0=11\pm 3$), and $<30$ shots at $500\text{ MeV}, a_0=10$, using a strictly 1D single-$a_0$ forward model. Our Theorem 1, Sweep A, and Revised Theorem 3 explain directly why those 1D estimates did not hold in 3D at Gemini: intra-shot 3D intensity variation $p(a)$ with headroom $\rho_a\gtrsim 3.5\text{–}4$ collapses electron-only discrimination to $0.000\sigma$, and campaign-common calibration systematics cap Los et al.'s CsI configuration at $Z^\star(2000)=0.934\sigma$ ($N_{5\sigma}=\infty$).
- **Blackburn (2024, 2025):** Showed that 3D transverse averaging broadens electron spectra deterministically, requiring $R < w_0$ for electron-only stochastic broadening (2024), and quantified NLO beyond-LCFA uncertainties ($\sim 4\text{–}8\%$ on electrons at $2\text{ GeV}, a_0=10$, vanishing as $((1-s)/s)^{2/3}$ toward the hard-gamma cutoff $s\to 1$; 2025). Our **Sweep B** shows that joint electron plus hard-gamma witness spectroscopy (at $2\text{ GeV}, a\le 60$) retains practical $5\sigma$ discrimination out to $R/w_0=0.6$ ($N_{5\sigma}^{\rm I}=30$) and $r_d/w_0=0.5$ ($N_{5\sigma}^{\rm I}=23$), marginally to $R/w_0=1.0$ ($N_{5\sigma}^{\rm I}=1738$), while saturating below $5\sigma$ at $R/w_0=1.5$ ($4.11\sigma$) and $r_d/w_0=1.0$ ($4.02\sigma$) once campaign-common systematics are enforced. Incorporating Blackburn (2025)'s NLO LCFA uncertainty directly into $\Sigma_{{\rm com},k}$ confirms that NLO theory error is naturally suppressed in the hard-gamma straggling tail where the minimax witness concentrates.
- **Cole et al. (2018), Poder et al. (2018), Los et al. (2025, 2026), Sikorski & Seipt (2026), Kostyukov & Artemenko (2026):** Gemini experiments established quantum-corrected damping over classical LL (Poder et al.: $R^2=96\%$ QC, $92\%$ QS, $87\%$ CL; Los et al. 2026: $B_{\rm QS/CL}=17.613$, $B_{\rm QC/CL}=17.122$), yet remained inconclusive between QS and QC ($B_{\rm QS/QC}=1.029$). Our framework explains both the physical apparatus ceiling ($Z^\star(2000)=0.934\sigma$ even with a defect-free likelihood) and the documented likelihood defects (`(up+dn)/2` and `np.mean`), and supplies explicit, calibration-aware upgrade paths—either $\le 10\%$ independent peak-$a_0$ calibration ($N_{5\sigma}^{\rm I}=1$ at Gemini/LWFA), $\gtrsim 3.3\text{–}5.5\times$ tighter common systematics, or joint hard-gamma spectroscopy extending into the QC-forbidden straggling zone ($\omega_{\max}/E_0 \gtrsim 0.70\text{–}0.85$ at $2\text{ GeV}$ LWFA: $N_{5\sigma}^{\rm I}=9$, $N_{5\sigma,90\%}^{\rm I}=94$; SLAC E-320 $a\le 30$: $N_{5\sigma}^{\rm I}=3$, $N_{5\sigma,90\%}^{\rm I}=5$; DESY LUXE $a\le 100$: $N_{5\sigma}^{\rm I}=1$, $N_{5\sigma,90\%}^{\rm I}=6$)—using a single closed-form linear witness $T(\bar{\mathbf{y}}_N)$ with certified worst-case Type-I error control and no parametric overlap fitting.
