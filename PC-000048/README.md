# PC-48: Universality of free fall for dark matter and ordinary matter

## Result

We establish tightened dark-sector Weak Equivalence Principle (WEP) bounds and resolve three coupled theoretical and empirical gaps left open by the 2025–2026 literature (`arXiv:2502.12843`, `arXiv:2510.00098`, `arXiv:2604.12032`, `arXiv:2609.17423`, `arXiv:2610.24618`) and earlier submission `#7455`:

1. **Tightened long-range minimal flat-potential dark fifth-force bounds via the Klein–Gordon first-integral conformal drag (correcting Desmond & Ferreira 2026 Sec. 6 by a factor of $2.41$):**
   For the minimal flat-potential conformally coupled dark-matter model ($V(\phi)=\Lambda$, $m_\chi(\phi)=\bar{m}_\chi e^{\beta\phi/M_{\rm Pl}}$, $\alpha \equiv \Delta G/G_N = 2\beta^2$ — the model constrained by Clini et al. 2026, Bottaro et al. 2024, Archidiacono et al. 2022, Costa et al. 2026, and `CDE_const` of Gómez-Valent et al. 2026), integrating the background Klein–Gordon equation $\frac{\mathrm{d}}{\mathrm{d}t}(a^3\dot\phi) = -\beta M_{\rm Pl}^{-1}a^3\bar\rho_\chi$ yields $\dot\phi_0/(M_{\rm Pl} H_0) = -3\beta\Omega_{\chi,0}(H_0 t_0) = -0.7550\beta$ (Planck 2018 flat $\Lambda$CDM+radiation). The resulting dark-matter conformal velocity-drag acceleration $\mathbf{a}_{\rm drag} = -\beta M_{\rm Pl}^{-1}\dot\phi_0\mathbf{v}_\chi$ has linear-theory ratio to the static massless fifth force $\mathbf{a}_5 = 2\beta^2(1-f_b)\mathbf{g}$ equal to the pure cosmological product
   $$\frac{\mathbf{a}_{\rm drag}}{\mathbf{a}_5} = +f_0\,(H_0 t_0) = +0.5005 \quad (\text{Planck 2018};\; 0.485\text{--}0.508 \text{ for } \Omega_{m,0}\in[0.28,0.33]),$$
   which is **$2.41\times$ larger** than Desmond & Ferreira's (`2610.24618` Sec. 6) slow-roll estimate of $21\%$ (which corresponds to dropping $\ddot\phi$ via $f_0/(3 - \frac{3}{2}\Omega_{m,0}) = 0.2079$). Accounting explicitly for quasi-linear/nonlinear velocity–gravity decorrelation through the Fourier projection factor $\kappa_{\rm proj} \in [0.45, 1.0]$ (pessimistic $0.32$), the net enhancement $\eta_{\rm drag} = 1 + \kappa_{\rm proj} f_0 H_0 t_0 \in [1.225, 1.5005]$ (pessimistic $1.160$) strictly tightens Desmond & Ferreira's $\lambda_C \ge 8\,\mathrm{Mpc}$ flat-potential 95% upper bounds to:
   - **Fiducial 95% CL:** $\Delta G/G_N < 5.10\times 10^{-4}$ unmasked / $4.86\times 10^{-4}$ Gaia-masked (linear-theory drag; $6.24\times 10^{-4}$ / $5.95\times 10^{-4}$ at conservative nonlinear $\kappa_{\rm proj}=0.45$; $6.59\times 10^{-4}$ / $6.28\times 10^{-4}$ at pessimistic $\kappa_{\rm proj}=0.32$), versus $7.65\times 10^{-4}$ / $7.29\times 10^{-4}$ static-only.
   - **Conservative (systematics-inflated) 95% CL:** $\Delta G/G_N < 1.10\times 10^{-3}$ ($|\beta| < 0.0234$, linear-theory drag; $< 1.34\times 10^{-3}$, $|\beta| < 0.0259$ at $\kappa_{\rm proj}=0.45$; $< 1.42\times 10^{-3}$ at $\kappa_{\rm proj}=0.32$), versus $1.65\times 10^{-3}$ ($|\beta|<0.0287$) static-only.
   *(Scope caveat: for purely static or screened phenomenological Yukawa forces with $\dot{m}_\chi = 0$, conformal drag vanishes and the static bound of Desmond & Ferreira 2026 remains unchanged.)*

2. **First self-consistent joint empirical bounds from Planck compressed CMB + DESI DR2 BAO + SDSS Galactic Warps:**
   Solving the full coupled-scalar background ODE and fitting DESI DR2 BAO (`2503.14738` Table IV, 13 points) + early-Universe compressed Planck CMB (`2503.14738` App. A Eqs. A.1–A.2) reproduces Clini et al.'s (`2609.17423` Table 1) cosmological preference ($\alpha_{\rm best} = 0.00424 \pm 0.00181$, $\Delta\chi^2 = -4.57$, $2.14\sigma$, $H_0 = 69.10$, $\Omega_m = 0.2932$, vs. published $0.0037 \pm 0.0015$, $\Delta\chi^2 = -4.7$). Combining this cosmological likelihood with the published heavy-tailed SDSS $8\,\mathrm{Mpc}$ warp posterior (`2610.24618` / Zenodo `10.5281/zenodo.23343105`) **completely eliminates the DESI fifth-force preference** ($\Delta\chi^2_{\rm joint} = 0.000$, global minimum at $\Delta G/G_N = 0$) and yields joint 95% CL upper bounds:
   - **Planck (compressed) + DESI DR2 BAO + SDSS Warps (linear-theory drag $\eta_{\rm drag}=1.5005$):** $\Delta G/G_N < 6.9\times 10^{-4}$ (fiducial; $8.4\times 10^{-4}$ with parametric Student-$t$ tail; $9.0\times 10^{-4}$ at $\kappa_{\rm proj}=0.45$) and $\Delta G/G_N < 1.93\times 10^{-3}$ (conservative; $2.31\times 10^{-3}$ Student-$t$ tail; $2.44\times 10^{-3}$ at $\kappa_{\rm proj}=0.45$).
   - **Clini et al. (2026) DESI DR1 FS + DR2 BAO (`0.0043 ± 0.0014`) + SDSS Warps (linear-theory drag):** $\Delta G/G_N < 9.8\times 10^{-4}$ (fiducial) and $< 2.82\times 10^{-3}$ (conservative, collapsing the static-only residual $\Delta\chi^2_{\rm joint} = -0.137$ to $0.000$).

3. **Two-branch coupled-quintessence warp theorem, exclusion of all six `Gómez-Valent et al. (2026)` coupled best-fits, discovery of a Branch II cancellation blind spot, and massive-scalar oscillating-drag amplification:**
   - For rolling coupled quintessence ($w_{\phi,0} > -1$), warps measure
     $$\alpha_{\rm eff}^{\rm warp}(\beta, w_{\phi,0}, \sigma) = 2\beta^2 - \sigma\,\kappa_{\rm proj}\,|\beta|\,C_{\rm drag}\sqrt{1+w_{\phi,0}}, \qquad C_{\rm drag} = \frac{2f_0\sqrt{3\Omega_{\phi,0}}}{3\Omega_{m,0}f_d} \simeq 1.902,$$
     where $\sigma \equiv \mathrm{sgn}(\dot{m}_\chi(z=0))$. This breaks the cosmological $\beta\leftrightarrow -\beta$ near-symmetry of Gómez-Valent, Zheng & Amendola (`2604.12032`). Direct background ODE reconstruction of all six coupled best-fits in Tables 5–6 of `2604.12032` (reproducing published $\tilde{w}_0$ to $\le 0.004$) shows all six are excluded at $13\text{--}107\sigma$ linear ($7.8\text{--}48\sigma$ even at pessimistic $\kappa_{\rm proj}=0.32$) against Desmond & Ferreira's two-sided Gaia-masked measurement $(-1.74\pm 3.09)\times 10^{-4}$ — including `DES: CDE_PR` ($\beta=-0.029$), whose static signal $2\beta^2 = 1.68\times 10^{-3}$ survived the static conservative bound but whose total signal reverses sign to $\alpha_{\rm eff}^{\rm warp} = -1.20\times 10^{-2}$ ($-38.1\sigma$ linear; $-8.1\sigma$ at $\kappa_{\rm proj}=0.32$).
   - Simultaneously, on **Branch II** ($\sigma = +1$, $\dot{m}_\chi > 0$), destructive static–drag cancellation opens a **cosmologically viable blind spot** around $1+w_{\phi,0} = 4\beta^2/(\kappa_{\rm proj}^2 C_{\rm drag}^2) \approx 1.11\beta^2/\kappa_{\rm proj}^2$: at $w_{\phi,0} = -0.999$ ($\kappa_{\rm proj}=1$) the conservative allowed interval expands to $|\beta| \le 0.0474$ ($\Delta G/G_N \le 4.50\times 10^{-3}$, $2.7\times$ weaker than the static bound), and at $w_{\phi,0}=-0.990$ ($\kappa_{\rm proj}=0.45$) to $|\beta| \le 0.0572$ ($\Delta G/G_N \le 6.54\times 10^{-3}$, $4.0\times$ weaker) — disproving Desmond & Ferreira's Sec. 6 claim that cancellation occurs only near $|\beta| \simeq 0.2$ and that neglecting drag is always conservative.
   - For massive oscillating scalars ($V = \frac{1}{2}m_\phi^2\phi^2 + \Lambda$, zero initial misalignment; Bottaro et al. 2025 regime), logarithmic matter-era rolling amplifies the present-day drag envelope to $4.0\text{--}10.7\times$ the static force across $m_\phi/H_0 \in [1, 300]$ ($\lambda_C \in [15, 4450]\,\mathrm{Mpc}$), with a negative sign-reversal window at $m_\phi/H_0 \in [1.5, 4.5]$ ($\text{drag}/\text{static} = -5.65$ at $2H_0$, $-7.89$ at $3H_0$; adiabatic disk response $\mathcal{R}_{\rm dyn}=1$) transitioning to harmonic-oscillator disk suppression $\mathcal{R}_{\rm dyn} \propto (m_\phi\tau_{\rm dyn})^{-2}$ below $\lambda_C \sim 5\,\mathrm{Mpc}$ ($\mathcal{R}_{\rm dyn} = 0.0067$ at $0.4\,\mathrm{Mpc}$).

4. **Correction of the synchronous-gauge friction error in `Costa et al. (2026)` and `Gómez-Valent et al. (2026)`, finite-range Bardeen-potential non-cancellation, universal Euler–Warp identity, and derivative-free integral upgrade of `Grimm et al. (2025)`:**
   - We prove analytically and verify against full relativistic Newtonian- and synchronous-gauge Einstein–Klein–Gordon ODEs ($00$-constraint $<10^{-12}$, gauge invariance $<10^{-12}$) that the Yukawa factor $y_k = [1+(a m_{\rm eff}/k)^2]^{-1}$ multiplying conformal friction $\theta = \mathrm{d}\ln m_\chi/\mathrm{d}\tau$ in Costa et al. (`2510.00098`, *JCAP* 06 (2026) 055, Eqs. 2.13, 2.15, A.22) and Gómez-Valent et al. (`2604.12032`, *PRD* 114, 043540, Eqs. 16–17) is a synchronous-gauge quasistatic truncation artifact. In the true subhorizon limit, $\theta$ is unsuppressed at all $k \gg \mathcal{H}$, yielding $5.7\text{--}102.4\%$ errors (including the wrong sign for $\delta_r = \delta_{n_\chi} - \delta_b$ at $k \ll a m_{\rm eff}$) in the published analytic QSA equations, a finite-range Bardeen-potential decay law $\mathrm{d}\ln\Phi_B/\mathrm{d}\ln a = -\frac{3}{5}(1-y_k)f_\chi^2\alpha$ (versus $-(1-y_k)f_\chi^2\alpha$ from suppressed friction), and the linear-theory Euler–Warp identity $\Gamma_{\rm dm}^{\rm Euler}(z=0) = f_\chi \alpha_{\rm eff}^{\rm warp}(z=0)$ (and $\Gamma_m^{\rm Euler} = f_\chi^2 \alpha_{\rm eff}^{\rm warp}$).
   - Reformulating Grimm, Bonvin & Tutusaus's (`2502.12843`) cosmological Euler test as the derivative-free integral identity $U(z_1)-U(z_2) = \frac{3}{2}\int_{z_1}^{z_2}(1+\Gamma)\frac{E(z)\hat{J}(z)}{(1+z)^3}\mathrm{d}z$ ($U \equiv E\hat{f}/(1+z)^2$) reveals that their asymmetric $\Gamma = -0.070 \pm 0.143$ ($+7\%/-21\%$) headline is driven by correlated spline-derivative GLS negative weighting ($w_2 = -0.238$). On the identical 22+4 dataset, the derivative-free integral estimator yields $\Gamma = +0.023 \pm 0.156$ (3-subinterval GLS; $+0.019 \pm 0.165$ full interval), centered on GR and **$3.58\times$ more stable** under DESI DR2 $w_0 w_a$CDM backgrounds ($|\Delta\Gamma| = 0.012$ vs. $0.042$). Replacing overlapping SDSS-IV bins with independent DESI DR1 ShapeFit+BAO (`2411.12021`) yields $\Gamma = -0.081 \pm 0.145$ (differential) and $+0.052 \pm 0.168$ (integral), bounding the pure mass-drift rate at $\bar{z}=0.54$ to $\theta(\bar{z}) \in [-0.399, +0.344]$ (95% CL).

## Claim

improvement of the published record

## Which open part

Problem PC-000048 asks to empirically test whether dark matter violates the Weak Equivalence Principle relative to Standard Model baryons at any astrophysical or cosmological interaction range $\lambda$ (including dynamically evolving/screened regimes) or to establish tighter bounds on $|\eta(\lambda)|$ and $|\Delta G/G_N|$ across galactic and cosmological scales.

This submission directly advances four open gaps left unresolved by the 2025–2026 frontier literature and earlier accepted submission `#7455`:
1. **Closing Revision 2 of `#7455` and correcting 2026 finite-range perturbation theory:** Earlier submission `#7455` analyzed only fixed-background two-fluid Yukawa ODEs (omitting scalar background evolution, $\dot{m}_\chi/m_\chi$, conformal friction, and empirical likelihoods). Meanwhile, the analytic subhorizon growth equations of Costa et al. (`2510.00098`) and Gómez-Valent et al. (`2604.12032`) erroneously attached the Yukawa cutoff $y_k$ to conformal friction. We derive and verify the complete gauge-invariant finite-range two-fluid + rolling-scalar system.
2. **Reconciling the 2026 DESI vs. SDSS galaxy-warp tension via self-consistent conformal drag and joint likelihoods:** Clini et al. (`2609.17423`) reported a $2.2\text{--}3.1\sigma$ hint near $\Delta G/G_N \approx 0.004$ from Planck+DESI without incorporating galactic warps; Desmond & Ferreira (`2610.24618`) derived static warp bounds and underestimated flat-potential conformal drag by $2.41\times$ ($21\%$ vs. $50.05\%$) via slow roll while omitting a joint cosmological+warp likelihood and missing the Branch II negative-warp/blind-spot structure.
3. **Breaking the $\beta\leftrightarrow -\beta$ coupled dark-energy symmetry of Gómez-Valent et al. (`2604.12032`):** Cosmological probes alone exhibit near-symmetry between $\beta>0$ and phantom-crossing $\beta<0$ Peebles–Ratra models (`2604.12032` Tables 5–6). We show how present-day conformal drag in galactic warps breaks this symmetry, rules out all six published best-fits, and maps the $(\beta, w_{\phi,0}, \sigma)$ allowed phase diagram.
4. **Eliminating spline-derivative noise and updating the cosmological Euler test of Grimm, Bonvin & Tutusaus (`2502.12843`):** We replace noisy numerical differentiation $\mathrm{d}\hat{f}/\mathrm{d}z$ with a derivative-free integral estimator, quantify DESI DR2 $w_0 w_a$CDM background sensitivity, incorporate independent DESI DR1 ShapeFit+BAO data (`2411.12021`), and connect cosmological Euler bounds directly to galactic warps in the $(\alpha, \theta)$ plane.

## Derivation

### 1. Covariant Finite-Range Perturbation Theory and Resolution of the Synchronous-Gauge Friction Artifact

Consider flat FLRW spacetime with canonical real scalar $\phi$ ($M_{\rm Pl} = (8\pi G_N)^{-1/2}$, $\kappa = M_{\rm Pl}^{-1}$), bare potential $V(\phi)$, uncoupled Standard Model baryons $b$, and conformally coupled cold dark matter $\chi$ with mass $m_\chi(\phi) = \bar{m}_\chi e^{C(\phi)}$ and dimensionless coupling $g(\phi) \equiv M_{\rm Pl} C_{,\phi}$ (so static fifth-force strength is $\alpha = \Delta G/G_N = 2g^2 = 2\beta^2$, matching Desmond & Ferreira 2026 and Gómez-Valent et al. 2026; in Costa et al. 2026's normalization $\phi = \sqrt{2}M_{\rm Pl}\varphi$, $\alpha = (\partial_\varphi\ln m_\chi)^2$). Denote conformal time derivatives by primes, $\mathcal{H} = aH$, $N = \ln a$, conformal mass-variation rate $\theta \equiv \mathrm{d}\ln m_\chi/\mathrm{d}N = \kappa g\,\mathrm{d}\bar\phi/\mathrm{d}N$, and $m_{\rm eff}^2 \equiv V_{,\phi\phi} + \bar\rho_\chi C_{,\phi\phi}$.

#### 1.1 Exact Linearized Gauge Map Between Conformal Newtonian and Synchronous Gauges

In conformal Newtonian gauge ($\mathrm{d}s^2 = a^2[-(1+2\Phi_N)\mathrm{d}\tau^2 + (1-2\Psi_N)\delta_{ij}\mathrm{d}x^i\mathrm{d}x^j]$, with $\Phi_N = \Psi_N$ for zero anisotropic stress $\pi^S = 0$), the linearized dark-matter number-density contrast $\delta_{n_\chi} = \delta_\chi - \delta\ln m_\chi$, velocity potential $v_{\chi,i} = a\partial_i\delta u_\chi$, baryon variables $(\delta_b, \delta u_b)$, and scalar perturbation $\delta\phi$ satisfy:
$$\delta_{n_\chi}^{(N)}{}' - k^2\delta u_\chi^{(N)} - 3\Phi_N' = 0, \qquad \delta u_\chi^{(N)}{}' + (\mathcal{H} + \mathcal{H}\theta)\delta u_\chi^{(N)} + \Phi_N + C_{,\phi}\delta\phi^{(N)} = 0, \tag{1}$$
$$\delta_b^{(N)}{}' - k^2\delta u_b^{(N)} - 3\Phi_N' = 0, \qquad \delta u_b^{(N)}{}' + \mathcal{H}\delta u_b^{(N)} + \Phi_N = 0, \tag{2}$$
$$\delta\phi^{(N)}{}'' + 2\mathcal{H}\delta\phi^{(N)}{}' + (k^2 + a^2 m_{\rm eff}^2)\delta\phi^{(N)} = -a^2 C_{,\phi}\bar\rho_\chi(\delta_{n_\chi}^{(N)} + C_{,\phi}\delta\phi^{(N)}) + 4\bar\phi'\Phi_N' - 2a^2(V_{,\phi} + C_{,\phi}\bar\rho_\chi)\Phi_N. \tag{3}$$
Transforming to baryon-comoving synchronous gauge ($\mathrm{d}s^2 = a^2[-\mathrm{d}\tau^2 + (\delta_{ij}+h_{ij})\mathrm{d}x^i\mathrm{d}x^j]$, $\delta u_b^{(S)} = 0$, $\psi \equiv h'/2$) via the time shift $\tau_S = \tau_N + \xi^0$ with $\xi^0 = -\alpha_g \equiv -\delta u_b^{(N)}$ (which satisfies $\alpha_g' + \mathcal{H}\alpha_g = -\Phi_N$) gives the exact linearized gauge map:
$$\delta_{n_I}^{(S)} = \delta_{n_I}^{(N)} - 3\mathcal{H}\alpha_g, \qquad \delta u_\chi^{(S)} = \delta u_\chi^{(N)} - \delta u_b^{(N)}, \qquad \delta\phi^{(S)} = \delta\phi^{(N)} + \bar\phi'\alpha_g, \qquad \psi^{(S)} = -\delta_b^{(S)}{}'. \tag{4}$$
Notice that $\delta_r \equiv \delta_{n_\chi} - \delta_b$ and $\delta u_r \equiv \delta u_\chi - \delta u_b = \delta u_\chi^{(S)}$ are strictly gauge-invariant. In Section 1 of `verify.py`, integrating the full relativistic Newtonian and synchronous systems independently confirms both $00$-Einstein constraint conservation ($\le 8.4\times 10^{-13}$) and exact Newtonian–synchronous equivalence ($\le 1.2\times 10^{-12}$ on $\delta_{n_\chi}, \delta_b, \delta_r, \delta\phi$).

#### 1.2 Origin of the Spurious Yukawa Friction Suppression in Synchronous Gauge

In Newtonian gauge, on subhorizon scales ($k \gg \mathcal{H}$), $\Phi_N \sim (\mathcal{H}/k)^2\delta_m$, so $3\Phi_N'$, $4\bar\phi'\Phi_N'$, and $2a^2 V_{,\phi}\Phi_N$ are all $\mathcal{O}(\mathcal{H}^2/k^2)$-suppressed. Eliminating $\delta u_\chi^{(N)} \simeq k^{-2}\delta_{n_\chi}^{(N)}{}'$ from Eq. (1) and taking the quasistatic limit $\delta\phi^{(N)} \simeq -a^2 C_{,\phi}\bar\rho_\chi\delta_{n_\chi}^{(N)}/(k^2 + a^2 m_{\rm eff}^2)$ from Eq. (3) yields the **corrected gauge-invariant subhorizon growth system** for all $k/(a m_{\rm eff})$:
$$\delta_{n_\chi}'' + \big(\mathcal{H} + \mathcal{H}\theta\big)\delta_{n_\chi}' = \frac{a^2}{2M_{\rm Pl}^2}\Big[\bar\rho_\chi\big(1 + \alpha\, y_k\big)\delta_{n_\chi} + \bar\rho_b\delta_b\Big], \qquad \delta_b'' + \mathcal{H}\delta_b' = \frac{a^2}{2M_{\rm Pl}^2}\big[\bar\rho_\chi\delta_{n_\chi} + \bar\rho_b\delta_b\big], \tag{5}$$
where $y_k \equiv k^2 / (k^2 + a^2 m_{\rm eff}^2) = [1 + (a m_{\rm eff}/k)^2]^{-1}$. Physically, the spatial gradient force $-\nabla\delta\ln m_\chi$ is Yukawa-screened by $y_k$, whereas the homogeneous conformal drag $-\frac{\dot{m}_\chi}{m_\chi}\mathbf{v}_\chi$ follows directly from momentum conservation $\frac{\mathrm{d}}{\mathrm{d}t}(a m_\chi\mathbf{v}_\chi) = -m_\chi\nabla(\Phi_N + \delta\ln m_\chi)$ and acts **without** $y_k$ suppression on all subhorizon scales $k \gg \mathcal{H}$.

By contrast, in synchronous gauge, substituting $\delta\phi^{(S)} = \delta\phi^{(N)} + \bar\phi'\alpha_g$ into the exact synchronous Klein–Gordon equation
$$\delta\phi^{(S)}{}'' + 2\mathcal{H}\delta\phi^{(S)}{}' + (k^2 + a^2 m_{\rm eff}^2)\delta\phi^{(S)} + a^2 C_{,\phi}\bar\rho_\chi\delta_\chi^{(S)} + \bar\phi'\psi^{(S)} = 0 \tag{6}$$
produces two $\mathcal{O}(a^2 m_{\rm eff}^2)$ contributions on the gauge shift $\bar\phi'\alpha_g$: $+a^2 m_{\rm eff}^2(\bar\phi'\alpha_g)$ from the mass term and $-a^2 m_{\rm eff}^2(\bar\phi'\alpha_g)$ inside $(\bar\phi'\alpha_g)''$ via the time-differentiated background Klein–Gordon equation $\bar\phi''' + 2\mathcal{H}\bar\phi'' + 2\mathcal{H}'\bar\phi' = -a^2 m_{\rm eff}^2\bar\phi' + \dots$, which **identically cancel**, while $+k^2(\bar\phi'\alpha_g)$ cancels $+\bar\phi'\psi^{(S)} \simeq -\bar\phi'\delta_b' \simeq +k^2\bar\phi'\alpha_g$. Dropping $\delta\phi^{(S)}{}'' + 2\mathcal{H}\delta\phi^{(S)}{}'$ in synchronous gauge (Costa et al. 2026 Eq. 2.10) breaks this exact cancellation, leaving an orphaned $a^2 m_{\rm eff}^2$ denominator on $\bar\phi'\psi^{(S)}$:
- Dropping the remaining $\delta u_\chi^{(S)}$ term yields Costa et al.'s (`2510.00098` Eqs. 2.13, 2.15, A.22) equation with spurious friction $\mathcal{H}\theta\,y_k\,\delta_{n_\chi}'$;
- Retaining $\delta u_\chi^{(S)}$ yields Gómez-Valent et al.'s (`2604.12032` Eqs. 16–17) equation with friction $\mathcal{H}\theta\delta_{n_\chi}' - \mathcal{H}\theta(1-y_k)\delta_b'$, which likewise cancels conformal friction on the adiabatic mode $\delta_{n_\chi}' \simeq \delta_b'$ when $y_k \ll 1$.

Note that the numerical Boltzmann solvers (`CLASS`) in both papers integrate the full perturbed Klein–Gordon equation, leaving their MCMC posteriors unaffected; the correction applies specifically to their published analytic subhorizon growth equations and to Costa et al.'s Sec. 2.2 claim that conformal friction is cut off at $k < a m_{\rm eff}$.

#### 1.3 Complete Finite-Range $(\delta_m, \delta_r, \Phi_B)$ System and Universal Euler–Warp Identity

Converting Eq. (5) to $N = \ln a$, subtracting the baryon equation from the dark-matter equation yields the leading-order evolution of the gauge-invariant baryon–DM relative perturbation $\delta_r = \delta_{n_\chi} - \delta_b$ and total matter perturbation $\delta_m = f_\chi\delta_{n_\chi} + f_b\delta_b$ (noting $f_\chi'\delta_r = f_\chi f_b\theta\delta_r = \mathcal{O}(\theta^2, \alpha\theta)$ is second order):
$$\delta_r'' + \left(2 + \frac{\mathrm{d}\ln H}{\mathrm{d}N}\right)\delta_r' = \frac{3}{2}\Omega_{\chi b} f_\chi\,\alpha_{\rm eff}(k,z)\,\delta_m, \qquad \delta_m'' + \left(2 + \frac{\mathrm{d}\ln H}{\mathrm{d}N}\right)\delta_m' - \frac{3}{2}\Omega_{\chi b}\delta_m = \frac{3}{2}\Omega_{\chi b} f_\chi^2\,\alpha_{\rm eff}(k,z)\,\delta_m, \tag{7}$$
governed by a single universal effective WEP coupling
$$\alpha_{\rm eff}(k, z) \equiv \alpha(z)\,y_k(z) - \frac{2 f(z)}{3\Omega_{\chi b}(z) f_\chi(z)}\,\theta(z), \qquad f(z) \equiv \frac{\mathrm{d}\ln\delta_m}{\mathrm{d}\ln a}. \tag{8}$$
In an Einstein–de Sitter (EdS) background with constant coupling $\alpha$, mass-drift $\theta = -f_\chi\alpha$, and nonclustering scalar kinetic fraction $f_\phi = \frac{1}{3}f_\chi^2\alpha$ ($w_\phi = +1$, $\Omega_{\chi b} = 1 - f_\phi$, $\mathrm{d}\ln H/\mathrm{d}N = -\frac{3}{2}(1+f_\phi)$), substituting $\delta_m \propto a^{1+\delta p}$ and $\delta_r \propto a$ into Eq. (7) yields at $\mathcal{O}(\alpha)$:
$$\delta p(y_k) = \left(\frac{2}{5} + \frac{3}{5}y_k\right)f_\chi^2\alpha, \qquad \frac{\delta_r}{\delta_m} = \left(\frac{2}{3} + y_k\right)f_\chi\alpha, \qquad \frac{\mathrm{d}\ln\Phi_B}{\mathrm{d}\ln a} = \delta p(y_k) + f_\chi\theta = -\frac{3}{5}(1 - y_k)f_\chi^2\alpha. \tag{9}$$
Eq. (9) generalizes and unifies prior results:
- At $y_k = 1$: recovers Bottaro et al. (2024) ($\delta p = f_\chi^2\alpha$, $\delta_r/\delta_m = \frac{5}{3}f_\chi\alpha$) and Costa et al. (2026)'s leading-order Bardeen-potential cancellation ($\mathrm{d}\ln\Phi_B/\mathrm{d}\ln a = 0$);
- At $\theta = 0, f_\phi = 0$: recovers Creminelli et al. (2014, cited via `#7455`), Archidiacono et al. (2022) ($\frac{3}{5}f_\chi^2\alpha$), and fixed-background `#7455` ($\delta_r/\delta_m = f_\chi\alpha y_k$);
- At $y_k < 1$: establishes a **finite-range Bardeen/Weyl potential non-cancellation law** $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$, showing that suppressed friction (`Costa 2026` Eq. 2.13) would overestimate the decay rate by $5/3$ (giving $-(1-y_k)f_\chi^2\alpha$).

Finally, comparing the subhorizon Euler equation for dark-matter halos $\mathbf{v}_\chi' + \mathcal{H}\mathbf{v}_\chi = -(1 + \Gamma_{\rm dm}^{\rm Euler})\nabla\Psi_N$ (using linear $\mathbf{v}_\chi = -\frac{2f}{3\mathcal{H}\Omega_{\chi b}}\nabla\Psi_N$ and $-\nabla\delta\ln m_\chi = -f_\chi\alpha y_k\nabla\Psi_N$) with the relative halo–disk acceleration driving galactic warps $\Delta\mathbf{a}_{\rm warp} \equiv \mathbf{a}_\chi - \mathbf{a}_b = f_\chi\alpha_{\rm eff}^{\rm warp}\mathbf{g}_N$ yields the linear-theory **Universal Euler–Warp Identity**:
$$\Gamma_{\rm dm}^{\rm Euler}(k, z=0) = f_\chi\,\alpha_{\rm eff}(k, z=0) = f_\chi\,\alpha_{\rm eff}^{\rm warp}(k, z=0), \qquad \Gamma_{m}^{\rm Euler}(k, z=0) = f_\chi^2\,\alpha_{\rm eff}^{\rm warp}(k, z=0), \tag{10}$$
where $\Gamma_{\rm dm}^{\rm Euler}$ applies when galaxy tracers follow halo velocities $\mathbf{v}_\chi$ and $\Gamma_m^{\rm Euler}$ applies to the mass-weighted total matter velocity $\mathbf{v}_m = f_\chi\mathbf{v}_\chi + f_b\mathbf{v}_b$.

### 2. Flat-Potential Conformal Velocity Drag, Nonlinear Decorrelation, and Massive Oscillating Scalars

#### 2.1 Flat-Potential Klein–Gordon First Integral ($2.41\times$ Correction to Desmond & Ferreira 2026)

For a flat potential $V(\phi) = \Lambda$ with $m_\chi(\phi) = \bar{m}_\chi e^{\beta\kappa\phi}$, the background Klein–Gordon equation is an exact total time derivative:
$$\frac{\mathrm{d}}{\mathrm{d}t}\!\left(a^3\dot\phi\right) = -\beta\kappa\,a^3\bar\rho_\chi(t) = -\beta\kappa\,\bar\rho_{\chi,0}\big(1 + \mathcal{O}(\beta^2)\big). \tag{11}$$
Integrating from $t = 0$ ($a^3\dot\phi \to 0$) to $t_0$ ($a=1$) gives:
$$\frac{\kappa\dot\phi_0}{H_0} = -3\beta\,\Omega_{\chi,0}\,(H_0 t_0), \qquad \theta_0 = \beta\frac{\kappa\dot\phi_0}{H_0} = -3\beta^2\,\Omega_{m,0}f_\chi\,(H_0 t_0) < 0. \tag{12}$$
Because $\theta_0$ is unconditionally negative for both signs of $\beta$, the conformal drag acceleration $\mathbf{a}_{\rm drag} = -\theta_0 H_0\mathbf{v}_\chi$ always points parallel to $\mathbf{v}_\chi$ and reinforces the static attractive fifth force $\mathbf{a}_5 = 2\beta^2 f_\chi \mathbf{g}$. Substituting Eq. (12) into Eq. (8) ($y_k = 1$), all factors of $2, 3, \Omega_{m,0}, f_\chi$, and $\beta$ cancel identically:
$$\frac{\mathbf{a}_{\rm drag}}{\mathbf{a}_5} = \frac{-\frac{2f_0}{3\Omega_{m,0}f_\chi}\theta_0}{2\beta^2} = +f_0\,(H_0 t_0). \tag{13}$$
For Planck 2018 flat $\Lambda$CDM+radiation ($\omega_b = 0.02237, \omega_c = 0.1200, h = 0.6736, T_{\rm CMB}=2.7255\,\mathrm{K}, N_{\rm eff}=3.046$), $f_0 = 0.525924$ and $H_0 t_0 = 0.951647$, giving $f_0(H_0 t_0) = 0.500494$ (and varying only across $[0.4847, 0.5078]$ over $\Omega_{m,0}\in[0.28,0.33]$ because $f_0$ and $H_0 t_0$ shift oppositely). Full nonlinear coupled Klein–Gordon ODE integration confirms $0.500494$ at $\beta = 10^{-4}$ and rises slightly to $0.503684$ at $\beta = 0.05$ because $\bar\rho_\chi(t)a^3 > \bar\rho_{\chi,0}$ at earlier times. By contrast, dropping $\ddot\phi$ in $\phi'' + (3+\frac{\mathrm{d}\ln H}{\mathrm{d}N})\phi' = -3\beta\Omega_\chi$ gives the slow-roll ratio $f_0/(3-\frac{3}{2}\Omega_{m,0}) = 0.2079 \approx 21\%$ quoted in Desmond & Ferreira (`2610.24618` Sec. 6), underestimating the true drag by $2.41\times$.

#### 2.2 Fourier-Space Velocity–Force Projection and Nonlinear Decorrelation Bracket

When regressing total warp signal $w_1^{\rm tot} = \alpha_{\rm stat} t(\lambda_C) + \alpha_{\rm drag} u$ (with $u$ normalized to equal $t(\infty)$ in linear theory) onto the static finite-range template $t(\lambda_C)$ of Desmond & Ferreira, orthogonal projection yields $\hat{\alpha}_{\rm eff} = \alpha_{\rm stat} + \kappa_{\rm proj}(\lambda_C)\,\alpha_{\rm drag}$, where
$$\kappa_{\rm proj}(\lambda_C) \equiv \frac{\langle \mathbf{u}\cdot\mathbf{t}(\lambda_C)\rangle}{\langle |\mathbf{t}(\lambda_C)|^2\rangle} = \frac{\int k^3\,(k^2 + \lambda_C^{-2})^{-1}\,P_{\theta\delta}(k)\,W^2(k R_s)\,\mathrm{d}\ln k}{\int k^3\,k^2(k^2 + \lambda_C^{-2})^{-2}\,P_{\delta\delta}(k)\,W^2(k R_s)\,\mathrm{d}\ln k}. \tag{14}$$
Two opposing effects compete at $\lambda_C = 8\,\mathrm{Mpc}$: (i) in pure linear theory ($P_{\theta\delta} = P_{\delta\delta} = P_{\rm lin}$), $(k^2+\lambda_C^{-2})^{-1} > k^2(k^2+\lambda_C^{-2})^{-2}$ strictly for every $k>0$, forcing $\kappa_{\rm proj}(\lambda_C) > 1$ ($1.91$ at $R_s = 1.0\,h^{-1}\mathrm{Mpc}$ and $2.45$ at the BORG grid scale $R_s = 2.7\,h^{-1}\mathrm{Mpc}$ using the zero-baryon Eisenstein–Hu transfer function as implemented in Desmond & Ferreira's Zenodo script `calc_screening.py`); (ii) on quasi-linear/nonlinear scales ($k \gtrsim 0.2\text{--}0.3\,h\,\mathrm{Mpc}^{-1}$), nonlinear clustering boosts $P_{\delta\delta}$ while shell-crossing damps $P_{\theta\delta} = P_{\rm lin} e^{-(k/k_v)^2}$. Evaluating Eq. (14) with a nonlinear density boost $P_{\rm NL} = P_{\rm lin}[1+(k/0.25)^{1.4}/(1+(k/2.0)^{0.8})]$ over $R_s \in \{1.0, 2.7\}\,h^{-1}\mathrm{Mpc}$ and $k_v \in [0.20, 0.50]\,h\,\mathrm{Mpc}^{-1}$ gives $\kappa_{\rm proj}(8\,\mathrm{Mpc}) \in [0.32, 1.17]$ and $\kappa_{\rm proj}(\infty) \in [0.58, 0.80]$. We therefore report all drag-corrected bounds across the explicit bracket $\kappa_{\rm proj} = 1.0$ (linear-theory benchmark), $\kappa_{\rm proj} = 0.45$ (conservative nonlinear benchmark, $R_s=1.0\,h^{-1}\mathrm{Mpc}, k_v=0.30\,h\,\mathrm{Mpc}^{-1}$), and $\kappa_{\rm proj} = 0.32$ (pessimistic nonlinear bound, $R_s=1.0\,h^{-1}\mathrm{Mpc}, k_v=0.20\,h\,\mathrm{Mpc}^{-1}$).

#### 2.3 Massive Oscillating Scalars and Disk Dynamical Response

For a massive quadratic potential $V(\phi) = \frac{1}{2}m_\phi^2\phi^2 + \Lambda$ with zero initial misalignment ($\phi_i = \dot\phi_i = 0$; Bottaro et al. 2025), defining $u \equiv -\kappa\phi/\beta$ gives $u'' + (3+\frac{\mathrm{d}\ln H}{\mathrm{d}N})u' + (m_\phi/H)^2 u = 3\Omega_\chi(a)$ to $\mathcal{O}(\beta^2)$. During matter domination ($H \gg m_\phi$), $u$ grows logarithmically by $\Delta u \approx 2 f_\chi\ln(a_{\rm osc}/a_{\rm eq})$; once $3H \lesssim m_\phi$, $u$ oscillates around $u_{\rm eq} = 3\Omega_\chi(H/m_\phi)^2$ with present-day velocity envelope $u'_{\rm env} = [u_0'^2 + m_\phi^2(u_0-u_{\rm eq})^2]^{1/2} \sim 6\text{--}16$, amplifying $|\mathbf{a}_{\rm drag}/\mathbf{a}_5|_{\rm env}$ to $4.0\text{--}10.7\times$ across $m_\phi/H_0 \in [1, 300]$ ($\lambda_C \in [15, 4450]\,\mathrm{Mpc}$). For $m_\phi/H_0 \in [1.5, 4.5]$ ($\lambda_C \approx 1.0\text{--}3.0\,\mathrm{Gpc}$, $T_{\rm osc} = 2\pi/m_\phi \approx 20\text{--}60\,\mathrm{Gyr} \gg \tau_{\rm dyn} \sim 0.1\,\mathrm{Gyr}$), the scalar is on its first return swing ($u_0' < 0$), reversing the warp sign ($\text{drag}/\text{static} = -5.65$ at $2H_0$, $-7.89$ at $3H_0$) while the disk responds adiabatically. For shorter ranges, modeling the stellar disk's vertical displacement as a damped harmonic oscillator of natural period $\tau_{\rm dyn} \simeq 0.1\,\mathrm{Gyr}$ and damping ratio $\zeta \simeq 0.5$ gives amplitude transfer function $\mathcal{R}_{\rm dyn}(\lambda_C) = [(1 - (\tau_{\rm dyn}/T_{\rm osc})^2)^2 + (2\zeta\tau_{\rm dyn}/T_{\rm osc})^2]^{-1/2}$, which transitions from adiabatic ($\mathcal{R}_{\rm dyn} = 1.006$ at $44.5\,\mathrm{Mpc}$) through a mild resonance near $8\,\mathrm{Mpc}$ ($T_{\rm osc}=0.164\,\mathrm{Gyr}, \mathcal{R}_{\rm dyn}=1.14$) to strong suppression $\mathcal{R}_{\rm dyn} = 0.181$ at $2.0\,\mathrm{Mpc}$ and $0.0067$ at $0.4\,\mathrm{Mpc}$.

### 3. Two-Branch Coupled-Quintessence Warp Theorem and `Gómez-Valent et al. (2026)` Reconstruction

For any canonical rolling coupled-quintessence field with present-day equation of state $w_{\phi,0} = (\frac{1}{2}\dot\phi_0^2 - V_0)/(\frac{1}{2}\dot\phi_0^2 + V_0) > -1$, the identity $\kappa|\dot\phi_0|/H_0 = \sqrt{3\Omega_{\phi,0}(1+w_{\phi,0})}$ gives $\theta_0 = \sigma\,|\beta|\sqrt{3\Omega_{\phi,0}(1+w_{\phi,0})}$, where $\sigma \equiv \mathrm{sgn}(\dot{m}_\chi(z=0)) = \mathrm{sgn}(\theta_0) \in \{-1, +1\}$. Substituting into Eq. (8) with projection factor $\kappa_{\rm proj}$ gives the **Two-Branch Coupled-Quintessence Warp Identity**:
$$\alpha_{\rm eff}^{\rm warp}(\beta, w_{\phi,0}, \sigma) = 2\beta^2 - \sigma\,\kappa_{\rm proj}\,|\beta|\,C_{\rm drag}\sqrt{1+w_{\phi,0}}, \qquad C_{\rm drag} \equiv \frac{2f_0\sqrt{3\Omega_{\phi,0}}}{3\Omega_{m,0}f_\chi} = 1.90205 \;\;(\text{Planck 2018}). \tag{15}$$
- **Branch I ($\sigma = -1$, dark matter losing mass today):** Drag reinforces static fifth-force warps constructively. For $|\alpha_{\rm eff}^{\rm warp}| \le \alpha_{\max}$, $|\beta| \le \frac{1}{4}(-s + \sqrt{s^2 + 8\alpha_{\max}})$ where $s \equiv \kappa_{\rm proj} C_{\rm drag}\sqrt{1+w_{\phi,0}}$.
- **Branch II ($\sigma = +1$, dark matter gaining mass today; phantom-crossing `CDE_PR` $\beta<0$ in Gómez-Valent et al. 2026):** Drag opposes the static fifth force. Whenever $|\beta| < \beta_{\rm cancel} \equiv s/2$, the net warp reverses sign ($\alpha_{\rm eff}^{\rm warp} < 0$), invalidating one-sided $\Delta G/G_N \ge 0$ priors and requiring Desmond & Ferreira's two-sided Gaia-masked measurement $(-1.74\pm 3.09)\times 10^{-4}$. For $s^2 > 8\alpha_{\max}$ (i.e., $1+w_{\phi,0} > 8\alpha_{\max}/(\kappa_{\rm proj}^2 C_{\rm drag}^2)$), the allowed region splits into $[0, \beta_1] \cup [\beta_2, \beta_3]$ with $\beta_{1,2} = \frac{1}{4}(s \mp \sqrt{s^2 - 8\alpha_{\max}})$ and $\beta_3 = \frac{1}{4}(s + \sqrt{s^2 + 8\alpha_{\max}})$. When $s^2 \le 8\alpha_{\max}$ (e.g., $w_{\phi,0} = -0.999$ at $\kappa_{\rm proj}=1$ or $w_{\phi,0}=-0.990$ at $\kappa_{\rm proj}=0.45$), the allowed interval expands continuously up to $\beta_3 = 0.0474\text{--}0.0572$ ($\Delta G/G_N = 4.50\text{--}6.54\times 10^{-3}$), creating a cosmologically viable warp-cancellation blind spot.

To test the actual coupled-dark-energy best-fits of Gómez-Valent, Zheng & Amendola (`2604.12032` Tables 5–6, where $m_{\rm dm} \propto e^{-\beta\kappa\phi}$, $V(\phi) = V_0(\phi/\phi_{\rm ini})^{-\alpha_{\rm PR}}$, and $\varphi_{\rm ini} = \kappa\phi_{\rm ini}/\sqrt{3}$), we shoot $(V_0, \phi(z=0))$ in the coupled background ODE (including radiation and one $0.06\,\mathrm{eV}$ massive neutrino) from $a = 10^{-5}$ to $a = 1$. Reproducing their published effective CPL parameters $\tilde{w}_0$ within $\le 0.004$ across all six models validates the reconstruction, and Eq. (15) holds identically to $<10^{-12}$. Every one of the six models is excluded at $13.1\text{--}106.9\sigma$ linear ($7.8\text{--}48.4\sigma$ even at $\kappa_{\rm proj} = 0.32$), with both $\beta<0$ models flipping sign to large negative warp amplitudes ($-1.92\times 10^{-2}$ and $-1.20\times 10^{-2}$).

### 4. Self-Consistent Joint Empirical Likelihood: Planck Compressed CMB + DESI DR2 BAO + SDSS Warps

In the minimal massless flat-potential model ($\alpha = \Delta G/G_N = 2\beta^2 \ge 0$), parameterizing by $(\alpha, \omega_b, \omega_{\chi,{\rm ini}}, \omega_V)$ allows a single forward integration of the coupled Klein–Gordon equation from $a_i = 10^{-6}$ to $a = 1$ with zero shooting:
$$E_{100}^2(a) = \frac{\omega_{\rm ur}a^{-4} + \omega_\nu(a) + \omega_b a^{-3} + \omega_{\chi,{\rm ini}}a^{-3}e^{\beta\kappa\phi(a)} + \omega_V}{1 - \frac{1}{6}(\kappa\mathrm{d}\phi/\mathrm{d}N)^2}, \qquad \kappa\phi'' + \left(3+\frac{\mathrm{d}\ln H}{\mathrm{d}N}\right)\kappa\phi' = -\frac{3\beta\omega_\chi(a)}{E_{100}^2(a)}. \tag{16}$$
As established in Costa et al. (2026) and DESI DR2 (`2503.14738` App. A), the early-Universe compressed Planck `CamSpec` Gaussian likelihood on $(\theta_*, \omega_b, \omega_{bc})$ (`2503.14738` Eqs. A.1–A.2) constrains the physical matter density **at recombination** $\omega_{bc}(z_*) = \omega_b + \omega_\chi(z_*)$ and the acoustic angle $\theta_* = r_s(z_*)/D_M(z_*)$, while DESI DR2 BAO (`2503.14738` Table IV, 13 distance measurements with published intra-bin correlations $r_{M,H}$) probes $D_M(z)/r_d, D_H(z)/r_d, D_V(z)/r_d$ at $z \in [0.295, 2.330]$. Sound horizons $r_s(z_*)$ and $r_d$ are computed via 64-point Gauss–Legendre quadrature using Hu & Sugiyama (1996) $z_*(\omega_b,\omega_{bc}(z_*)), z_d(\omega_b,\omega_{bc}(z_*))$ calibrated at $\alpha=0$ to Planck 2018 CAMB ($r_s(z_*)=144.43\,\mathrm{Mpc}, r_d = 147.09\,\mathrm{Mpc}$; calibration factors $1.001134, 0.975749$). The 281-step RK4 + CubicSpline solver agrees with adaptive `DOP853` (`rtol=1e-11`) to $|\Delta\chi^2| = 5.86\times 10^{-6}$ at $\alpha = 0.004$.

Profiling over $(\omega_b, \omega_{\chi,{\rm ini}}, \omega_V)$ reproduces Clini et al.'s (`2609.17423` Table 1) Planck+ACTlens+DESI DR2 BAO result closely: $\alpha_{\rm best} = 0.00424$ ($\text{mean } 0.00424\pm 0.00181$, $\Delta\chi^2 = -4.57$, $2.14\sigma$, $H_0 = 69.10\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m = 0.2932$, versus Clini et al.'s $0.0037\pm 0.0015$, $\Delta\chi^2 = -4.7$, $H_0 = 68.92\pm 0.41$, $\Omega_m = 0.2956\pm 0.0045$). Because Desmond & Ferreira's marginalized $8\,\mathrm{Mpc}$ warp posterior (`corner_8mpc.npz`, Zenodo `10.5281/zenodo.23343105`) is heavy-tailed rather than Gaussian, we combine $\chi^2_{\rm cosmo}(\alpha)$ directly with the published 17-point log-posterior $-2\ln p_{\rm warp}(\eta_{\rm drag}\alpha)$ (interpolated with linear tail beyond $0.0016$, plus cross-checks against a parametric Student-$t$ tail $\nu=3.957$, conservative $2.199\times$ systematic scaling to $q_{95} = 1.65\times 10^{-3}$, and Clini et al.'s published Gaussian DR2 BAO and DR1 FS+DR2 BAO posteriors). Caveat: the compressed CMB likelihood omits multipole-level ISW and CMB-lensing spectra, which accounts for the slight $0.2\sigma$ difference between our compressed-CMB+BAO profile ($0.00424\pm 0.00181$) and Clini et al.'s full Boltzmann MCMC ($0.0037\pm 0.0015$).

### 5. Derivative-Free Integral Cosmological Euler Test and DESI DR1/DR2 Upgrade

In Grimm, Bonvin & Tutusaus (`2502.12843`), the subhorizon cosmological Euler equation in terms of $\hat{f}(z) = f(z)\sigma_8(z)$ and the Weyl-potential amplitude $\hat{J}(z) = \Omega_m(z)\frac{D_\Phi+D_\Psi}{2 D_1}\sigma_8(z)$ reads
$$\left(\frac{\mathcal{H}'}{\mathcal{H}} + 1\right)\hat{f}(z) - (1+z)\frac{\mathrm{d}\hat{f}}{\mathrm{d}z} = \frac{3}{2}\big[1 + \Gamma(z)\big]\hat{J}(z). \tag{17}$$
Define the rescaled momentum-flux variable $U(z) \equiv \frac{E(z)\hat{f}(z)}{(1+z)^2} = a\mathcal{H}\hat{f}(a)/H_0$. Using $\mathrm{d}/\mathrm{d}\ln a = -(1+z)\mathrm{d}/\mathrm{d}z$ and $\frac{\mathcal{H}'}{\mathcal{H}} = 1 + \frac{\mathrm{d}\ln E}{\mathrm{d}\ln a}$, Eq. (17) is an exact total derivative:
$$\frac{\mathrm{d}U}{\mathrm{d}z} = -\frac{3}{2}\big[1 + \Gamma(z)\big]\frac{E(z)\hat{J}(z)}{(1+z)^3} \quad\Longrightarrow\quad U(z_1) - U(z_2) = \frac{3}{2}\int_{z_1}^{z_2}\big[1+\Gamma(z)\big]\frac{E(z)\hat{J}(z)}{(1+z)^3}\,\mathrm{d}z. \tag{18}$$
For constant $\Gamma$ across $[z_1, z_2]$, Eq. (18) yields a **strictly derivative-free** estimator $\hat{\Gamma}_{\rm int}(z_1, z_2) = \frac{U(z_1) - U(z_2)}{\frac{3}{2}\int_{z_1}^{z_2} E(z)\hat{J}(z)(1+z)^{-3}\mathrm{d}z} - 1$. Evaluated on exact $\Lambda$CDM ($\Gamma=0$), Eq. (18) holds to relative precision $2.43\times 10^{-15}$.

Because a not-a-knot cubic spline through Grimm et al.'s 4 DES Y3 MagLim knots $z_J = (0.295, 0.467, 0.626, 0.771)$ is a unique degree-3 polynomial (linear in the 4 knot values), closed-form linear GLS reproduces Grimm et al.'s 22-point fit analytically with zero optimizer noise, yielding $\Gamma = -0.0701 \pm 0.1430$ (matching published $-0.07 \pm 0.14$). Crucially, the correlated spline-derivative covariance assigns a negative GLS weight $w_2 = -0.238$ to the positive $z=0.467$ bin ($+0.041$), dragging the differential estimate below three of the four bins. Applying Eq. (18) to the identical 22 $\hat{f}$ and 4 $\hat{J}$ measurements eliminates spline differentiation and yields $\Gamma_{\rm int} = +0.0188 \pm 0.1645$ (full interval $[0.295, 0.771]$) and $+0.0228 \pm 0.1563$ (3-subinterval GLS). Evaluating background-kernel sensitivity across DESI DR2 Table V $w_0 w_a$CDM cosmologies (noting as a caveat that published DES Y3 $\hat{J}(z)$ is held fixed rather than re-extracted from raw $3\times 2$pt vectors) demonstrates that the integral estimator shifts by only $|\Delta\Gamma| = 0.0117$ from Planck $\Lambda$CDM to DESI DR2+CMB $w_0 w_a$CDM, compared to $0.0418$ for the differential estimator ($3.58\times$ more robust). Finally, replacing the 9 overlapping SDSS-IV MGS/BOSS/eBOSS points with the 6 independent DESI DR1 ShapeFit+BAO $f\sigma_{s8}$ points (`2411.12021`, noting $\sigma_{s8}/\sigma_8 \simeq 1$ at Planck cosmology) yields 19 independent measurements giving $\Gamma = -0.0813 \pm 0.1453$ (differential) and $+0.0520 \pm 0.1675$ (integral 3-subinterval GLS), consistent with GR.

## Verification

The standalone offline script `verify.py` (Python 3 with only stdlib, `numpy`, and `scipy`; runtime $18.2\,\mathrm{s}$; exit code `0`) reproduces and asserts all calculations in Sections 1–5. Actual stdout from running `python3 verify.py`:

```text
==============================================================================
SECTION 1: COVARIANT FINITE-RANGE PERTURBATIONS & SYNCHRONOUS-GAUGE PROOF
==============================================================================
  A. Massive oscillating (half-cycle, m=2000, k=100, yk=0.0099)
    00-constr=1.2e-15, N<->S err: dnc=0.0e+00, dr=0.0e+00
    dr exact=-7.452256e-10 | Corr err=+7.187e-04 | Costa26 err=+1.024e+00 | GV26 err=+1.024e+00
  B. Massive oscillating (~25 cycles, m=200, k=50, yk=0.20->0.06)
    00-constr=9.3e-15, N<->S err: dnc=1.1e-15, dr=3.2e-13
    dr exact=+4.035736e-06 | Corr err=+7.016e-05 | Costa26 err=-1.173e-01 | GV26 err=-1.172e-01
  C. Monotonic Ratra-Peebles (g=+0.3, k=50)
    00-constr=5.3e-13, N<->S err: dnc=8.8e-15, dr=1.2e-12
    dr exact=-7.488038e-06 | Corr err=-2.502e-02 | Costa26 err=+1.844e-01 | GV26 err=+1.849e-01
  D. Monotonic Ratra-Peebles (g=-0.3, k=50)
    00-constr=8.4e-13, N<->S err: dnc=4.1e-15, dr=3.5e-13
    dr exact=+2.944919e-05 | Corr err=+2.751e-03 | Costa26 err=-5.726e-02 | GV26 err=-5.668e-02

  EdS finite-range growth & Bardeen/Weyl potential non-cancellation (alpha=1e-4, fd=0.843):
    y_k=0.00: dp/(fd^2 a)=0.40002 (ana 0.40000), dr/(dm*fd*a)=0.66601 (ana 0.66667), dlnPhi/(fd^2 a)=-0.59998 (ana -0.60000)
    y_k=0.25: dp/(fd^2 a)=0.55002 (ana 0.55000), dr/(dm*fd*a)=0.91575 (ana 0.91667), dlnPhi/(fd^2 a)=-0.44998 (ana -0.45000)
    y_k=0.50: dp/(fd^2 a)=0.70002 (ana 0.70000), dr/(dm*fd*a)=1.16548 (ana 1.16667), dlnPhi/(fd^2 a)=-0.29998 (ana -0.30000)
    y_k=0.75: dp/(fd^2 a)=0.85002 (ana 0.85000), dr/(dm*fd*a)=1.41520 (ana 1.41667), dlnPhi/(fd^2 a)=-0.14998 (ana -0.15000)
    y_k=1.00: dp/(fd^2 a)=1.00002 (ana 1.00000), dr/(dm*fd*a)=1.66491 (ana 1.66667), dlnPhi/(fd^2 a)=+0.00002 (ana -0.00000)

==============================================================================
SECTION 2: CONFORMAL VELOCITY DRAG, FOURIER PROJECTION & MASSIVE SCALARS
==============================================================================
  Planck 2018 flat LCDM+rad: Om0=0.313772, fd0=0.842874, f0=0.525924, H0*t0=0.951647
  First-integral drag/static = f0*(H0*t0) = 0.500494 (enhancement factor 1+ratio = 1.500494)
  Slow-roll (DF26 Sec. 6)    = 0.207929 (~21%); first-integral/slow-roll = 2.4070x
    Full KG ODE beta=0.0001: (-phip1/beta)=0.755048 (ana 0.755048), drag/static=0.500494
    Full KG ODE beta=0.0100: (-phip1/beta)=0.754535 (ana 0.755048), drag/static=0.500622
    Full KG ODE beta=0.0300: (-phip1/beta)=0.750443 (ana 0.755048), drag/static=0.501642
    Full KG ODE beta=0.0500: (-phip1/beta)=0.742310 (ana 0.755048), drag/static=0.503684
  Om0 insensitivity of f0*H0*t0: 0.280->0.4847, 0.296->0.4923, 0.303->0.4956, 0.311->0.4995, 0.315->0.5013, 0.330->0.5078

  Fourier velocity-force projection kappa_proj at lambda_C = 8.0 Mpc:
    R_s=1.0 Mpc/h, k_v=0.20 h/Mpc: lin=1.907, NL(8Mpc)=0.320, NL(massless)=0.584
    R_s=1.0 Mpc/h, k_v=0.30 h/Mpc: lin=1.907, NL(8Mpc)=0.450, NL(massless)=0.644
    R_s=1.0 Mpc/h, k_v=0.50 h/Mpc: lin=1.907, NL(8Mpc)=0.597, NL(massless)=0.697
    R_s=2.7 Mpc/h, k_v=0.20 h/Mpc: lin=2.445, NL(8Mpc)=0.722, NL(massless)=0.695
    R_s=2.7 Mpc/h, k_v=0.30 h/Mpc: lin=2.445, NL(8Mpc)=0.956, NL(massless)=0.754
    R_s=2.7 Mpc/h, k_v=0.50 h/Mpc: lin=2.445, NL(8Mpc)=1.168, NL(massless)=0.798

  Tightened flat-potential warp bounds (lambda_C >= 8 Mpc):
    Static only (DF26)         (eta=1.0000): fid_unm=0.000765, fid_mask=0.000729, cons=0.001646 (|b|<0.0287)
    Pessimistic NL (kp=0.32)   (eta=1.1602): fid_unm=0.000659, fid_mask=0.000628, cons=0.001418 (|b|<0.0266)
    Conservative NL (kp=0.45)  (eta=1.2252): fid_unm=0.000624, fid_mask=0.000595, cons=0.001343 (|b|<0.0259)
    Linear drag (kp=1.00)      (eta=1.5005): fid_unm=0.000510, fid_mask=0.000486, cons=0.001097 (|b|<0.0234)

  Massive oscillating scalar (V=0.5*m^2*phi^2+Lambda, phi_i=0, dphi_i=0):
    m/H0=  0.0 (lam=    inf Mpc, T=   inf Gyr): drag/stat(t0)= +0.500, env= 0.500, R_dyn=1.000
    m/H0=  1.0 (lam= 4450.6 Mpc, T= 91.19 Gyr): drag/stat(t0)= -1.509, env= 6.934, R_dyn=1.000
    m/H0=  2.0 (lam= 2225.3 Mpc, T= 45.60 Gyr): drag/stat(t0)= -5.652, env=10.694, R_dyn=1.000
    m/H0=  3.0 (lam= 1483.5 Mpc, T= 30.40 Gyr): drag/stat(t0)= -7.892, env= 9.229, R_dyn=1.000
    m/H0=  5.0 (lam=  890.1 Mpc, T= 18.24 Gyr): drag/stat(t0)= +0.260, env= 6.527, R_dyn=1.000
    m/H0= 10.0 (lam=  445.1 Mpc, T=  9.12 Gyr): drag/stat(t0)= -6.160, env= 6.222, R_dyn=1.000
    m/H0= 50.0 (lam=   89.0 Mpc, T=  1.82 Gyr): drag/stat(t0)= -4.887, env= 5.053, R_dyn=1.002
    m/H0=100.0 (lam=   44.5 Mpc, T=  0.91 Gyr): drag/stat(t0)= +3.510, env= 4.638, R_dyn=1.006
    m/H0=300.0 (lam=   14.8 Mpc, T=  0.30 Gyr): drag/stat(t0)= -3.279, env= 4.033, R_dyn=1.052
  Disk vertical harmonic-oscillator response R_dyn(lambda_C) for tau_dyn=0.1 Gyr, zeta=0.5:
    lam=44.5Mpc(T=0.912Gyr)->1.0060, lam=14.8Mpc(T=0.303Gyr)->1.0523, lam= 8.0Mpc(T=0.164Gyr)->1.1423, lam= 4.5Mpc(T=0.091Gyr)->0.8966, lam= 2.0Mpc(T=0.041Gyr)->0.1811, lam= 0.4Mpc(T=0.008Gyr)->0.0067

==============================================================================
SECTION 3: TWO-BRANCH COUPLED QUINTESSENCE & GOMEZ-VALENT (2026) BEST-FITS
==============================================================================
  Model                     wt0(pub)   w_phi0    theta0     2b^2  a_eff(lin)   z_lin  z_NL45  z_NL32
  PP: CDE_const       -1.002(-1.002)  -0.9996  -0.00104 +0.00289    +0.00431  +14.5s  +12.0s  +11.4s
  PP: CDE_PR (b>0)    -0.960(-0.960)  -0.9574  -0.01167 +0.00304    +0.01894  +61.8s  +33.5s  +26.9s
  PP: CDE_PR (b<0)    -0.934(-0.934)  -0.9381  +0.01827 +0.00520    -0.01917  -61.4s  -18.1s   -7.8s
  DES: CDE_const      -1.001(-1.001)  -0.9997  -0.00094 +0.00259    +0.00387  +13.1s  +10.8s  +10.3s
  DES: CDE_PR (b>0)   -0.947(-0.943)  -0.9418  -0.01955 +0.00627    +0.03286 +106.9s  +59.6s  +48.4s
  DES: CDE_PR (b<0)   -0.943(-0.942)  -0.9414  +0.01014 +0.00168    -0.01197  -38.1s  -13.9s   -8.1s

  Two-branch exclusion & Branch II blind spot (C_drag = 1.90205, conservative threshold 1.6455e-3):
    kappa_proj = 1.00:
      w_phi0=-0.999: Branch I |b|<=0.0173 (2b^2<=6.02e-04) | Branch II [0, 0.0474] (2b^2<=4.50e-03, cancel=0.0301)
      w_phi0=-0.990: Branch I |b|<=0.0080 (2b^2<=1.27e-04) | Branch II [0, 0.0096] U [0.0855, 0.1031] (cancel=0.0951)
      w_phi0=-0.950: Branch I |b|<=0.0038 (2b^2<=2.89e-05) | Branch II [0, 0.0039] U [0.2087, 0.2165] (cancel=0.2127)
      w_phi0=-0.900: Branch I |b|<=0.0027 (2b^2<=1.47e-05) | Branch II [0, 0.0028] U [0.2980, 0.3035] (cancel=0.3007)
    kappa_proj = 0.45:
      w_phi0=-0.999: Branch I |b|<=0.0227 (2b^2<=1.03e-03) | Branch II [0, 0.0362] (2b^2<=2.63e-03, cancel=0.0135)
      w_phi0=-0.990: Branch I |b|<=0.0144 (2b^2<=4.14e-04) | Branch II [0, 0.0572] (2b^2<=6.54e-03, cancel=0.0428)
      w_phi0=-0.950: Branch I |b|<=0.0079 (2b^2<=1.26e-04) | Branch II [0, 0.0096] U [0.0861, 0.1036] (cancel=0.0957)
      w_phi0=-0.900: Branch I |b|<=0.0058 (2b^2<=6.79e-05) | Branch II [0, 0.0064] U [0.1290, 0.1412] (cancel=0.1353)

==============================================================================
SECTION 4: JOINT LIKELIHOOD (PLANCK COMPRESSED CMB + DESI DR2 BAO + SDSS WARPS)
==============================================================================
  Calibration (Planck18 CAMB): cal_rs=1.001134, cal_rd=0.975749; RK4 vs DOP853 |dchi2|=5.86e-06
  Cosmo-only (CMB+DESI DR2 BAO): alpha_best=0.00424, mean=0.00424+/-0.00181, dchi2=-4.57 (2.14s), H0=69.10, Om0=0.2932
  [Clini et al. 2026 Table 1 published: 0.0037 +/- 0.0015, dchi2=-4.7 (2.2s), H0=68.92 +/- 0.41, Om=0.2956 +/- 0.0045]

  Joint Upper Bounds (68% & 95% CL) and Joint Delta chi2 vs LCDM:
  Cosmo + Warp Setup                           Drag         |   Warp95  Joint68  Joint95  dchi2_j
  CMB+DR2 BAO (ODE) + Fiducial                 static 1.00  |  0.00078  0.00038  0.00118   +0.000
  CMB+DR2 BAO (ODE) + Fiducial                 NL 1.225     |  0.00064  0.00030  0.00090   +0.000
  CMB+DR2 BAO (ODE) + Fiducial                 lin 1.5005   |  0.00052  0.00023  0.00069   +0.000
  CMB+DR2 BAO (ODE) + Conservative             static 1.00  |  0.00172  0.00110  0.00301   +0.000
  CMB+DR2 BAO (ODE) + Conservative             NL 1.225     |  0.00140  0.00084  0.00244   +0.000
  CMB+DR2 BAO (ODE) + Conservative             lin 1.5005   |  0.00114  0.00064  0.00193   +0.000
  Clini26 DR2 BAO + Fiducial                   static 1.00  |  0.00078  0.00046  0.00143   +0.000
  Clini26 DR2 BAO + Fiducial                   NL 1.225     |  0.00064  0.00035  0.00109   +0.000
  Clini26 DR2 BAO + Fiducial                   lin 1.5005   |  0.00052  0.00026  0.00082   +0.000
  Clini26 DR2 BAO + Conservative               static 1.00  |  0.00172  0.00141  0.00326   +0.000
  Clini26 DR2 BAO + Conservative               NL 1.225     |  0.00140  0.00109  0.00275   +0.000
  Clini26 DR2 BAO + Conservative               lin 1.5005   |  0.00114  0.00081  0.00225   +0.000
  Clini26 FS+DR2 + Fiducial                    static 1.00  |  0.00078  0.00060  0.00176   +0.000
  Clini26 FS+DR2 + Fiducial                    NL 1.225     |  0.00064  0.00042  0.00131   +0.000
  Clini26 FS+DR2 + Fiducial                    lin 1.5005   |  0.00052  0.00030  0.00098   +0.000
  Clini26 FS+DR2 + Conservative                static 1.00  |  0.00172  0.00220  0.00395   -0.137
  Clini26 FS+DR2 + Conservative                NL 1.225     |  0.00140  0.00172  0.00340   +0.000
  Clini26 FS+DR2 + Conservative                lin 1.5005   |  0.00114  0.00123  0.00282   +0.000
  CMB+DR2 BAO (ODE) + Fiducial t-tail          lin 1.5005   |      ---  0.00023  0.00084   +0.000
  CMB+DR2 BAO (ODE) + Conservative t-tail      lin 1.5005   |      ---  0.00064  0.00231   +0.000

==============================================================================
SECTION 5: DERIVATIVE-FREE INTEGRAL EULER TEST & DESI DR1/DR2 UPGRADE
==============================================================================
  Exact LCDM integral Euler identity: LHS=0.102641685543, RHS=0.102641685543, rel_err=2.43e-15
  Grimm25 baseline (Planck LCDM)               | Diff=-0.0701+/-0.1430 (w2=-0.238) | IntFull=+0.0188+/-0.1645 | Int3Sub=+0.0228+/-0.1563
  Grimm25 + DESI DR2+CMB LCDM                  | Diff=-0.0571+/-0.1433 (w2=-0.229) | IntFull=+0.0312+/-0.1647 | Int3Sub=+0.0360+/-0.1566
  Grimm25 + DESI DR2+CMB+PP w0wa               | Diff=-0.0492+/-0.1432 (w2=-0.223) | IntFull=+0.0569+/-0.1650 | Int3Sub=+0.0533+/-0.1567
  Grimm25 + DESI DR2+CMB+DESY5 w0wa            | Diff=-0.0599+/-0.1428 (w2=-0.230) | IntFull=+0.0569+/-0.1648 | Int3Sub=+0.0470+/-0.1564
  Grimm25 + DESI DR2+CMB w0wa                  | Diff=-0.1119+/-0.1409 (w2=-0.259) | IntFull=+0.0480+/-0.1642 | Int3Sub=+0.0111+/-0.1547
  Non-SDSS + DESI DR1 SF+BAO (LCDM)            | Diff=-0.0813+/-0.1453 (w2=-0.499) | IntFull=+0.1078+/-0.2104 | Int3Sub=+0.0520+/-0.1675
  Non-SDSS + DESI DR1 SF+BAO (DR2+PP w0wa)     | Diff=-0.0688+/-0.1457 (w2=-0.474) | IntFull=+0.1466+/-0.2113 | Int3Sub=+0.0727+/-0.1684
  Background shift (Planck LCDM -> DESI DR2+CMB w0wa): |dGamma_diff|=0.0418 vs |dGamma_int3|=0.0117 (3.58x more stable)
  Euler-Warp coefficients at z_bar=0.54 (Om(z)=0.6225, f(z)=0.7709): Gamma_dm = 0.843*alpha - 0.826*theta(z_bar)
  Pure mass-drift (alpha=0) 95% bound from Int3Sub (+0.023+/-0.157): theta(z_bar) in [-0.399, +0.344]

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 18.20 s
==============================================================================
```

## Sources

Every source below was downloaded and opened during this work:

1. **Kesden & Kamionkowski (2006)**, *Galilean Equivalence for Galactic Dark Matter*, Phys. Rev. Lett. **97**, 131303 / Phys. Rev. D **74**, 083007 (2006), `arXiv:astro-ph/0606566`, <https://arxiv.org/abs/astro-ph/0606566>.
2. **Mohapi, Hees & Larena (2016)**, *Test of the Equivalence Principle in the Dark Sector on Galactic Scales*, JCAP **03** (2016) 032, `arXiv:1510.06198`, <https://arxiv.org/abs/1510.06198>.
3. **Archidiacono et al. (2022)**, *Unveiling dark fifth forces with linear cosmology*, JCAP **10** (2022) 074, `arXiv:2204.08484`, <https://arxiv.org/abs/2204.08484>.
4. **Bottaro et al. (2024)**, *Unveiling dark forces with measurements of the Large Scale Structure of the Universe*, Phys. Rev. Lett. **132**, 201002 (2024), `arXiv:2309.11496`, <https://arxiv.org/abs/2309.11496>.
5. **Bogorad, Graham & Ramani (2025)**, *Coherent Self-Interactions of Dark Matter in the Bullet Cluster*, JCAP **03** (2025) 067, `arXiv:2311.07648`, <https://arxiv.org/abs/2311.07648>.
6. **Tutusaus et al. (2024)**, *Measurement of the Weyl potential evolution from the first three years of Dark Energy Survey data*, `arXiv:2312.06434`, <https://arxiv.org/abs/2312.06434>.
7. **Grimm et al. (2024)**, *Testing General Relativity through the $E_G$ Statistic Using the Weyl Potential and Galaxy Velocities*, `arXiv:2403.13709`, <https://arxiv.org/abs/2403.13709>.
8. **Bottaro et al. (2025)**, *From 100 kpc to 10 Gpc: Dark Matter self-interactions before and after DESI*, Phys. Rev. D **112**, 023525 (2025), `arXiv:2407.18252`, <https://arxiv.org/abs/2407.18252>.
9. **DESI Collaboration (2024)**, *DESI 2024 V: Full-Shape Galaxy Clustering from Galaxies and Quasars*, `arXiv:2411.12021`, <https://arxiv.org/abs/2411.12021>.
10. **Grimm, Bonvin & Tutusaus (2025)**, *Comparing the motion of dark matter and standard model particles on cosmological scales*, Nature Communications **16**, 9399 (2025), `doi:10.1038/s41467-025-65100-8`, `arXiv:2502.12843`, <https://www.nature.com/articles/s41467-025-65100-8>; Zenodo data/code `doi:10.5281/zenodo.17078450`, <https://zenodo.org/records/17078450>.
11. **DESI Collaboration (2025)**, *DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and Cosmological Constraints*, `arXiv:2503.14738`, <https://arxiv.org/abs/2503.14738>.
12. **Zamlung & Nusser (2026)**, *Probing the Dark Sector using the Fornax Satellite*, Phys. Rev. D **113**, 023511 (2026), `arXiv:2509.01713`, <https://arxiv.org/abs/2509.01713>.
13. **Costa, Creque-Sarbinowski, Simon & Weiner (2026)**, *Dark forces suppress structure growth*, JCAP **06** (2026) 055, `arXiv:2510.00098`, <https://arxiv.org/abs/2510.00098>.
14. **Gómez-Valent, Zheng & Amendola (2026)**, *Constraints on Coupled Dark Energy in the DESI Era*, Phys. Rev. D **114**, 043540 (2026), `arXiv:2604.12032`, <https://arxiv.org/abs/2604.12032>.
15. **Clini, Zhang, Castorina & Archidiacono (2026)**, *The Equivalence Principle in the Dark Sector in light of DESI*, `arXiv:2609.17423`, <https://arxiv.org/abs/2609.17423>.
16. **Desmond & Ferreira (2026)**, *Galactic warps constrain equivalence-principle violation in the dark sector*, `arXiv:2610.24618`, <https://arxiv.org/abs/2610.24618>; Zenodo release `doi:10.5281/zenodo.23343105`, <https://zenodo.org/records/23343105>.
17. **Kegel, Zheng & Amendola (2026)**, *Tests of equivalence principle violation in doubly coupled dark energy*, `arXiv:2610.42056`, <https://arxiv.org/abs/2610.42056>.
18. **Earlier Physics Commons submission `#7455`** (accepted 2026-12-26; reviewed with all 8 comments from the local issue archive), <https://github.com/OpenRSI-Foundation/physics-commons/issues/7455>.

## Comparison with known results

| Probe / Study | Regime / Model | Published Record (95% CL or 68% CI) | What This Work Establishes / Improves |
|---|---|---|---|
| **Desmond & Ferreira (2026)** `2610.24618` | SDSS warps ($\lambda_C \ge 8\,\mathrm{Mpc}$), flat potential ($V=\Lambda$) | Static only: $<7.65\times 10^{-4}$ fid. ($7.29\times 10^{-4}$ Gaia-masked), $<1.65\times 10^{-3}$ cons. ($|\beta|<0.0287$). Quoted slow-roll drag: $21\%$. | **Corrects flat-potential drag by $2.41\times$** to $+f_0 H_0 t_0 = +50.05\%$. Tightens bounds to **$<5.10\times 10^{-4}$** fid. (**$4.86\times 10^{-4}$** masked) and **$<1.10\times 10^{-3}$** cons. ($|\beta|<0.0234$) in linear theory (or $6.24\times 10^{-4}$ fid. / $1.34\times 10^{-3}$ cons. at conservative NL $\kappa_{\rm proj}=0.45$). |
| **Clini et al. (2026)** `2609.17423` | Minimal massless fifth force, Planck+ACTlens + DESI | DR2 BAO: $0.0037\pm 0.0015$ ($\Delta\chi^2=-4.7, 2.2\sigma$); DR1 FS+DR2 BAO: $0.0043\pm 0.0014$ ($2.8\text{--}3.1\sigma$). No warp combination. | **First joint CMB + DESI DR2 BAO + SDSS Warp likelihood** (validated ODE reproduces $0.00424\pm 0.00181, \Delta\chi^2=-4.57$): collapses DESI hint to **$\Delta\chi^2_{\rm joint}=0.000$** and sets joint 95% bounds **$<6.9\times 10^{-4}$** fid. / **$<1.93\times 10^{-3}$** cons. (linear-theory drag; $<9.8\times 10^{-4}$ / $<2.82\times 10^{-3}$ with Clini FS+DR2). |
| **Gómez-Valent et al. (2026)** `2604.12032` | Coupled DE (`CDE_const`, `CDE_PR` $\beta\gtrless 0$), Planck PR4+DESI DR2+SNe | $|\beta|\approx 0.031\text{--}0.042$ ($\Delta G/G_N \approx 1.7\text{--}3.5\times 10^{-3}$), near-symmetric in $\beta\leftrightarrow -\beta$; `DES CDE_PR` ($\beta=-0.029$) has $2\beta^2=1.68\times 10^{-3}$. Analytic Eq. 16 suppresses friction by $y_k$. | **Breaks $\beta\leftrightarrow -\beta$ symmetry via two-branch warp theorem**: all 6 best-fits excluded at $13\text{--}107\sigma$ linear ($7.8\text{--}48\sigma$ at $\kappa_{\rm proj}=0.32$), including `DES CDE_PR` ($\beta=-0.029$) which reverses sign to $-1.20\times 10^{-2}$ ($-38.1\sigma$). Identifies **Branch II blind spot** ($1+w_{\phi,0}\approx 1.11\beta^2/\kappa_{\rm proj}^2$, up to $4\times$ weaker than static bound). Corrects Eq. 16–17 friction artifact. |
| **Bottaro et al. (2025)** `2407.18252` | Massive oscillating scalar ($V=\frac{1}{2}m_\phi^2\phi^2$) | Cosmology: $\lesssim 7\times 10^{-4}$ ($45\,\mathrm{Mpc}$), $9.8\times 10^{-4}$ ($8\,\mathrm{Mpc}$), $2.5\times 10^{-3}$ ($0.4\,\mathrm{Mpc}$). | Shows logarithmic rolling amplifies galactic warp drag envelope to **$4.0\text{--}10.7\times$ static** for $\lambda_C \in [15, 4450]\,\mathrm{Mpc}$, reverses warp sign in $m_\phi/H_0\in[1.5,4.5]$, and transitions to disk suppression $\mathcal{R}_{\rm dyn}\propto (m_\phi\tau_{\rm dyn})^{-2}$ below $5\,\mathrm{Mpc}$. |
| **Costa et al. (2026)** `2510.00098` | Subhorizon linear growth & lensing potential | Massless $\Phi_B$ cancellation ($k\gg a m_{\rm eff}$); omits $\delta_r$; Eqs. 2.13/2.15/A.22 attach $y_k$ to conformal friction. | **Proves synchronous-gauge friction artifact** against full Newtonian & synchronous relativistic ODEs ($10^{-12}$); derives corrected finite-range $(\delta_m, \delta_r, \Phi_B)$ system and Bardeen decay $-\frac{3}{5}(1-y_k)f_\chi^2\alpha$ (showing suppressed friction overestimates decay by $5/3$ and gives wrong sign for $\delta_r$ at $k\ll a m_{\rm eff}$). |
| **Grimm, Bonvin & Tutusaus (2025)** `2502.12843` | Model-independent cosmological Euler test (22 $\hat{f}$ + 4 DES Y3 $\hat{J}$) | Differential spline GLS: $\Gamma = -0.07\pm 0.14$ (68% $[-0.21,+0.07]$), fixed Planck $\Lambda$CDM, $\theta=0$. | **Derivative-free integral Euler estimator**: proves $-0.070$ stems from negative GLS weight $w_2=-0.238$; integral gives **$+0.023\pm 0.156$** ($3.58\times$ more stable under DESI DR2 $w_0 w_a$CDM). Independent DESI DR1 SF+BAO update gives $+0.052\pm 0.168$ and bounds $\theta(0.54)\in[-0.399,+0.344]$ (95%); linear Euler–Warp identity $\Gamma_{\rm dm}^{\rm Euler}(0) = f_\chi\alpha_{\rm eff}^{\rm warp}(0)$. |
| **Earlier submission `#7455`** (Dec 2026) | Fixed-background two-fluid Yukawa ODEs | Fixed-background rederivations of Creminelli 2014 & Archidiacono 2022, repulsive $\alpha_{\rm osc}$, fixed-bg EdS closed form & audit; no background evolution, no friction, no real data. | **Directly resolves Revision 2 Comment 5 of `#7455`**: incorporates full self-consistent scalar background evolution, conformal friction $\theta$, nonclustering kinetic energy $f_\phi$, finite-range Bardeen non-cancellation, and empirical likelihood fits to DESI DR2 BAO, DESI DR1 ShapeFit, Planck compressed CMB, DES Y3 $\hat{J}$, and SDSS galactic warps. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-025 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
