# PC-3156: Physical origin of the 1/f magnetic power spectrum in the solar-wind injection range

## Result

We establish five rigorous analytical and numerical results that constrain specific constant-$|B|$ spectral/stochastic models and extend the 1D parallel weak-turbulence wave-kinetic theory of parametric decay to a radially expanding solar wind across the Alfvén surface and out to $2\text{ au}$ ($430\,R_\odot$):

1. **Exact $S^2$ Parseval Bandwidth–Amplitude Inequality, Autocorrelation Floor, and Coronal-Boundary Saturation Dichotomy (Theorem 1):**
   For any wide-sense stationary constant-magnitude magnetic field $|\mathbf{B}(t)| = B = \text{const}$ with mean alignment $L_0 = |\langle\mathbf{B}\rangle|/B \in [0, 1]$ and one-sided trace fluctuation PSD $P(f)$ satisfying $P(f) \ge P_b (f/f_b)^{-\gamma}$ on $[f_{\min}, f_b]$ and $P_b (f/f_b)^{-\alpha}$ on $[f_b, \infty)$ ($\alpha > 1$), setting $c_b \equiv P_b f_b / B^2$ and $R \equiv f_b / f_{\min}$ yields the exact inequality
   $$c_b \left[\Phi_\gamma(R) + \frac{1}{\alpha - 1}\right] \le 1 - L_0^2, \qquad \Phi_\gamma(R) = \begin{cases} \dfrac{R^{\gamma-1}-1}{\gamma-1}, & \gamma \neq 1, \\[4pt] \ln R, & \gamma = 1. \end{cases}$$
   This imposes exact upper ceilings on the $1/f$ plateau amplitude and bandwidth ($c_{1/f,\max} = 0.0297$ for 1 decade at the PSP coronal median, $0.1513$ at Helios $0.3\text{ au}$ for $1.5$ decades, $0.1886$ at Ulysses $2.0\text{ au}$), and gives the exact directional autocorrelation $R(\tau) = L_0^2 + c_{1/f}[\mathrm{Ci}(2\pi f_b\tau) - \mathrm{Ci}(2\pi f_{\min}\tau)] + R_{\rm IR}(\tau)$ (cf. Huang et al. 2025, Fig. 4). In the wide-band $1/f$ limit ($R \to \infty$), $R(\tau) - L_0^2 = -c_{1/f}\mathrm{Ci}(2\pi f_{\min}\tau)$, which decays logarithmically as $L_0^2 + c_{1/f}\ln(e^{-\gamma_E}/(2\pi f_{\min}\tau))$ for $2\pi f_{\min}\tau \ll 1$ and first crosses the mean-field floor $L_0^2$ at the exact first positive root of $\mathrm{Ci}(x_0) = 0$: **$\tau_0 f_{\min} = x_0/(2\pi) = 0.098120$** ($x_0 = 0.6165054856\dots$), **not** the invalid small-argument linear-log zero $e^{-\gamma_E}/(2\pi) = 0.089359$ (where $\mathrm{Ci}(e^{-\gamma_E}) = -0.077781 < 0$, so $R(\tau) - L_0^2 = +0.077781\,c_{1/f} > 0$). Including a continuous inertial tail $f^{-\alpha}$ ($f \ge f_b$) cancels the $O((2\pi f_b\tau)^{-1})$ upper-cutoff boundary term identically, shifting the finite-bandwidth crossing only to $\tau_* f_{\min} = 0.099286\text{--}0.099659$ ($R=10$) and $0.098256\text{--}0.098301$ ($R=10^{1.5}$); below-$f_{\min}$ power shifts or eliminates the crossing ($0.343175$ for flat $f^0$ on $[0, f_{\min}]$, and no crossing for a smooth $(f^2 + f_{\min}^2)^{-1/2}$ turnover where $R(\tau) - L_0^2 = c_{1/f} K_0(2\pi f_{\min}\tau) > 0$). Applied to a steep continuation ($\gamma = \alpha$) from the coronal break normalization $c_b = (1 - L_{0,\rm cor}^2)/[\Phi_{-p}(R) + (\alpha-1)^{-1}]$ of a broken power law ($P \propto f^p$ on $[f_{\min}, f_b]$, $P \propto f^{-\alpha}$ on $[f_b, \infty)$), Theorem 1 does **not** rule out saturation as the coronal-boundary trigger; instead it reveals an exact two-branch dichotomy at the PSP coronal crossings of Huang et al. (2026; $R = 8.0/0.37 = 21.62$, $p = -0.69$, median long-lag $\langle\delta B\rangle/|B| = 0.45$, vMF $\kappa = 15.13$, $L_0 = 0.9339$, $1 - L_0^2 = 0.1279$):
   - **Fixed mean alignment $L_0$ (amplitude-independent):** Holding $L_0$ fixed at its window value, $1 - L_0^2$ cancels identically in the exact Parseval ratio
     $$\Lambda_{\rm exact}(L_0) \equiv \left[\frac{c_b R^{\alpha-1}}{(\alpha - 1)(1 - L_0^2)}\right]^{1/2} = \left[\frac{R^{\alpha-1}/(\alpha - 1)}{\Phi_{-p}(R) + (\alpha - 1)^{-1}}\right]^{1/2},$$
     giving **$\Lambda_{\rm exact}(L_0) = 1.5283$ ($\alpha = 3/2$) and $1.8285$ ($\alpha = 5/3$)** $> 1$ at **every** amplitude (and even a $1/f$ continuation at fixed $c_b$ raises total variance by $1.2742\times$ for $\alpha = 3/2$ or $1.3136\times$ for $\alpha = 5/3$). Thus at fixed $L_0$, the steep continuation at fixed $c_b$ violates the Parseval inequality at all amplitudes—so $\Lambda_{\rm exact}(L_0)$ depends only on $(R, p, \alpha)$ and cannot by itself select a critical amplitude threshold $\delta B/|B|$.
   - **Unconstrained sphere/hemisphere bound (requires $L_0$ to drop):** Comparing against the full sphere ($L_0 \ge 0$) or hemisphere ($L_0 \ge 1/2$) gives $\Lambda_{\rm abs} = \Lambda_{\rm exact}\sqrt{1 - L_0^2} = 0.5465$ ($\alpha = 3/2$) and $0.6538$ ($\alpha = 5/3$) at the coronal median ($\Lambda_{\rm hemi} = 0.631$ and $0.755$; cf. Huang et al. 2026's extrapolated increments $0.45 \times (8/0.37)^{(\alpha-1)/2} \approx 0.97\text{--}1.25$, noting they explicitly state they did not evaluate $\Lambda$). However, realizing the steep continuation inside $S^2$ at $\Lambda_{\rm abs} < 1$ would require the mean alignment to drop from $L_0 = 0.9339$ to at most **$L_{0,\max} = \sqrt{1 - \Lambda_{\rm abs}^2} = 0.8375$** ($\langle\delta B\rangle/|B| \ge 0.692$, $\alpha = 3/2$) or **$0.7566$** ($\langle\delta B\rangle/|B| \ge 0.833$, $\alpha = 5/3$), contrasting with Huang et al. (2026)'s measurement that the long-lag amplitude does not change across the crossings (median solar-wind-to-corona ratio $1.04$).

2. **Exact Wiener–Khinchin Structure-Function Curve Resolving Huang et al. (2023) Fig. 4b (Theorem 2):**
   Evaluating the exact second-order structure function $S_2(\tau) = 2\int_{f_1}^{f_2} P(f)[1-\cos(2\pi f\tau)]\,df$ yields, for exact $1/f$ ($\alpha_0 = -1$), $S_2(\tau) = 2A[\mathrm{Cin}(2\pi f_2\tau) - \mathrm{Cin}(2\pi f_1\tau)]$ with a strictly nonzero frequency-domain slope $\beta_2(\tau) = -\frac{1}{2}[\gamma_E + \ln(2\pi f_2\tau)]^{-1}$. Over the exact synthetic protocol of Huang et al. (2023, Sec. 4.1; $f \in [10^{-5}, 1]\text{ Hz}$, $f_{\rm SF} = 1/(2\Delta t) \in [10^{-2.5}, 10^{-1}]\text{ Hz}$), exact integration gives **$\beta_2(-1.00) = -0.0888$** (matching their empirical $-0.09$ saturation mean without free parameters, vs. naive $0.0000$), while shallower spectra yield $\beta_2(-0.80) = -0.0468$, $\beta_2(-0.60) = -0.0215$, $\beta_2(0.00) = -0.0005$ (and for a broken power law with $f_b = 10\text{ mHz}$ and inertial $-5/3$, $\beta_2(-1.00) = -0.0968$, $\beta_2(-0.61) = -0.0314$). This proves analytically that a nearly flat structure function ($\beta \approx 0$) is consistent with every shallow spectrum $\gamma < 1$, not uniquely $1/f$.

3. **Exact Spectral-Gap & Monotonicity Theorem for Reversible Markov vMF Smoluchowski Drift-Diffusion on $S^2$ (Theorem 3):**
   For the specific reversible Markov Smoluchowski drift-diffusion process on $S^2$ with von Mises–Fisher (vMF) stationary density $\pi_\kappa(\mu) \propto e^{\kappa\mu}$ ($\kappa \ge 0$, diffusivity $D > 0$), we prove analytically that:
   - The mean field $\mathbf{B}_0 = B L(\kappa)\hat{\mathbf{e}}_0$ resides solely in the $\lambda_0^{(0)} = 0$ mode ($B^2 L(\kappa)^2 \delta(f)$, zero power at $f > 0$).
   - By exact Darboux operator factorization $L_\kappa^{(0)} = A^* A$, $\mathcal{M}_2 = A A^*$, the nonzero $m=0$ (parallel) spectrum is unitarily equivalent to the parity-even oblate spheroidal operator $H_{\mathcal{M}_2} = -\partial_\mu[(1-\mu^2)\partial_\mu] + (1-\mu^2)^{-1} + \frac{\kappa^2}{4}(1-\mu^2)$ (verified to $\le 3.3\times 10^{-12}$ across the first 10 eigenvalues).
   - For all $\kappa > 0$, the exact spectral gap is the transverse $m=\pm 1$ ground eigenvalue $\lambda_1(\kappa) = \lambda_0^{(1)}(\kappa)$, satisfying the strict two-sided and monotonicity inequalities
     $$\max(2, \kappa) < \lambda_1(\kappa) < \lambda_1^{(0)}(\kappa), \qquad \frac{d\lambda_1}{d\kappa} > 0 \quad \forall\,\kappa > 0,$$
     with exponentially small gap $\lambda_1(\kappa) - \kappa = O(\kappa^2 e^{-2\kappa})$ at large $\kappa$ ($1.32\times 10^{-5}$ at $\kappa=10$, $2.19\times 10^{-9}$ at $\kappa=15$).
   - Consequently, **within this reversible Markov diffusion model**, adding a confining mean-field drift $\kappa$ strictly **shortens** the fluctuation correlation time $\tau_c = [D\lambda_1(\kappa)]^{-1}$ and shifts the low-frequency white-noise roll-off to higher frequencies; across all $\kappa \in [0, 20]$, the total band where $|\alpha_{\rm loc}(\omega) + 1| \le 0.1$ never exceeds **$0.0924$ decades** (single-Lorentzian limit $\log_{10}(11/9) = 0.08715$ decades). Because any reversible Markov diffusion with a strictly positive spectral gap has exponential decorrelation and no long-range memory by construction, Theorem 3 **cannot test** Matteini et al. (2019)'s broader suggestion that the background solar-wind magnetic field sustains non-Markovian long-range memory; rather, it proves that any $1/f$ mechanism maintaining a vMF-like angular distribution must involve non-Markovian or multi-scale dynamics rather than a static confining mean-field drift in Markov diffusion on $S^2$.

4. **Exact Correlation & Spectral Behavior of Two Specific Memoryless Gaussian-to-$S^2$ Transforms (Theorem 4):**
   For two concrete memoryless nonlinear maps projecting steep Gaussian inputs ($P_{\rm in} \propto f^{-\gamma}$, $1 < \gamma < 3$) onto constant-$|B|$ directions:
   - Geodesic exponential wrapping yields $R(\tau) = B^2\exp(-c|\tau|^{\gamma-1})$, whose exact contour-rotated Fourier transform transitions directly from $f^{-\gamma}$ to white noise ($f^0$) with $|\alpha_{\rm loc}+1| \le 0.1$ spanning only **$0.168$ decades** ($\gamma=5/3$) or **$0.378$ decades** ($\gamma=3/2$) and no $1/f$ plateau.
   - Pointwise 3D radial projection $\hat{\mathbf{b}} = \mathbf{X}/|\mathbf{X}|$ of an isotropic Gaussian vector field has exact correlation $G_3(\rho) = \frac{8}{3\pi}\rho\,{}_2F_1(\frac{1}{2}, \frac{1}{2}; \frac{5}{2}; \rho^2)$ with $1 - G_3(\rho) = 2(1-\rho) - \frac{16\sqrt{2}}{3\pi}(1-\rho)^{3/2} + O((1-\rho)^2)$, preserving the steep inertial index $-\gamma$ down to the outer correlation scale without creating a $1/f$ range.
   These results apply strictly to these two memoryless transforms and do not rule out general non-Markovian or dynamically constrained constant-$|B|$ saturation mechanisms.

5. **Inhomogeneous Expanding-Wind Wave-Kinetic Theory of Parametric Decay Across the Alfvén Surface (Theorem 5 & Coupled Nonlinear 2D/1D PDE Results):**
   Generalizing Chandran (2018, Eq. 2.11) to a radially expanding flux tube ($\rho U A = \dot{M}$, $B_0 A = \Phi_B$) via WKB wave-action density $\psi^\pm(r,k,t) = E^\pm/(U k v_A)$ eliminates $(\rho, B_0, A, v_A)$ identically from the nonlinear coupling:
   $$\frac{\partial \psi^\pm}{\partial t} + (U \pm v_A)\frac{\partial \psi^\pm}{\partial r} - k(U \pm v_A)'\frac{\partial \psi^\pm}{\partial k} = \pi U(r) k^2 \psi^\pm \frac{\partial}{\partial k}(k^2 \psi^\mp),$$
   with exact phase-space wave-action flux conservation $\partial_t(N^++N^-) + \partial_r[(U+v_A)N^+ + (U-v_A)N^-] + \partial_u[-(U+v_A)'N^+ - (U-v_A)'N^- - \pi U F^+ F^-] = 0$ ($u=\ln k$, $N^\pm = k\psi^\pm$, $F^\pm = k^2\psi^\pm$). From this PDE we derive and verify:
   - **Exact Alfvén-surface critical-point regularization, linear threshold-sensitivity audit, and FULL coupled nonlinear 2D solution across $r = r_A$:** At $r = r_A$ ($U = v_A$), expansion redshift $\dot{k} = -\Omega_A k$ ($\Omega_A = (U-v_A)'|_{r_A} > 0$) regularizes the critical point into a 1D ODE in $u$ and imposes an exact linear damping rate $2(U-v_A)'$ on $F^-$, giving the peak linear growth-to-redshift ratio $\mathcal{R}(M_A) = \frac{8 M_A^5}{(M_A + 1)^3}\,\mathcal{R}_A$ (a $410\times$ jump from $M_A = 0.5$ to $3.0$; Parker 1958 isothermal wind acceleration modifies $\Omega_A$ by $+18.7\%$ and $\epsilon_{A,\rm crit}$ by $+8.9\%$; for PSP parameters with $s=2$, $\epsilon_{A,\rm crit} = 0.325\text{--}0.422$). We first show explicitly that a fixed-WKB-$F^+$ linear $F^-$ solver across $r_A$ is strictly a linear, threshold-dependent estimate: without pump depletion, $\max(F^-/F^+)$ blows up to $25.9$ ($\epsilon_A=0.45$) and $1.67\times 10^4$ ($\epsilon_A=0.55$) by $M_A=2.0$, while pure linear non-WKB reflection alone ($\gamma_{\rm PI}=0$) already produces $F^-/F^+ = 0.0303$ at $M_A = 0.40$ (so the threshold $0.03$ triggers at the lower grid edge $M_A = 0.40$ for all four amplitudes, vs. $1.08\text{--}2.18$ for $0.10$ and $1.22\text{--}2.42$ for $0.30$). We then solve the **full coupled nonlinear time-dependent 2D PDE for both $N^+$ and $N^-$ across $r = r_A$** ($M_A \in [0.4, 4.0]$) to steady state ($|\partial_t F|/F < 2\times 10^{-4}$, 2D box wave-action conservation residual $6.4\times 10^{-7}\text{--}1.3\times 10^{-5}$, grid-converged within $4\text{--}7\%$ between $72\times 130$ and $108\times 195$). The coupled nonlinear 2D solution reveals three decisive physical properties:
     1. Pump depletion saturates $\max(F^-/F^+)$ self-consistently at **$0.144\text{--}0.189$**, while sunward propagation ($U - v_A < 0$) for $\epsilon_A = 0.55$ ($\mathcal{R}_A = 2.62$) elevates $F^-/F^+$ inside the sub-Alfvénic corona ($0.0365$ at $M_A = 0.7$ vs. $0.0178$ at $\epsilon_A = 0.30$).
     2. Nonlinear steepening from coronal $\alpha_{[0.5,2]\text{ mHz}} \approx -0.62$ to $-0.95$ is a **smooth radial crossover** of width $\Delta M_A \approx 0.6\text{--}1.0$ ($\Delta r \approx 7\text{--}12\,R_\odot$) whose location depends on both amplitude ($20\%$ pump depletion at $M_A = 2.27, 1.62, 1.38, 1.18$ and $\alpha = -0.80$ at $M_A = 2.52, 1.77, 1.52, 1.38$ for $\epsilon_A = 0.30, 0.40, 0.45, 0.55$ at $\eta_{\rm refl}=1$) and reflection-seed strength (reducing $\eta_{\rm refl}$ from $1.0$ to $0.01$ at $\epsilon_A=0.45$ shifts $M_A(\text{dep}_{20\%})$ from $1.38$ to $1.73$ and $M_A(\alpha=-0.80)$ from $1.52$ to $1.83$).
     3. Crucially, the energy-carrying frequency $f_E$ computed over $[0.37\text{ mHz}, 1\text{ Hz}]$ **rises monotonically** ($6.98 \to 8.19\text{--}11.28\text{ mHz}$ from $M_A = 0.7$ to $3.5$) because pure 1D PDI spreads energy upward as well as downward in frequency. Therefore, we **do not** claim a quantitative match to Huang et al. (2026)'s abrupt coronal-boundary crossings (where $f_E$ drops abruptly by a factor of $1.9$, from $6.5$ to $3.2\text{ mHz}$): pure 1D expanding-wind PDI captures Davis et al. (2023)'s gradual low-frequency steepening but requires an additional high-frequency cascade/dissipation channel to produce a downward drop in $f_E$.
   - **Exact super-Alfvénic radial scaling laws & $1\text{--}2\text{ au}$ evolution:** In the super-Alfvénic regime ($r \gg r_A$, steady radial marching from $12.5\,R_\odot$ to $215\text{--}430\,R_\odot$, flux conserved to $|Q/Q_0 - 1| = 2.22\times 10^{-8}$), the PDE maps Chandran (2018)'s self-similar solution directly to radius, predicting $f_{\min}(r) \propto (r - r_{\rm tr})^{-1/(p+2)}$ ($r^{-0.719}$ for $p=-0.61$, $r^{-0.763}$ for $p=-0.69$; linearity of $f_{\rm sh}^{-(p+2)}$ vs. $r$ has $R^2 = 0.9967$) and $[f P_B(r,f)]_{1/f} \propto r^{-3-(p+1)/(p+2)}$ (**$r^{-3.237}$** for $p=-0.69$, **$r^{-3.281}$** for $p=-0.61$; numerical PDE gives **$r^{-3.252}$**), yielding a slightly steeper-than-WKB plateau decay in the same direction as Huang et al. (2025, Sec. 3.2)'s observed $R^{-3.12}$. With conservative regularized non-WKB linear reflection, the super-Alfvénic PDE reproduces the PSP E10 low-frequency steepening of Davis et al. (2023; $\alpha[0.4\text{--}3\text{ mHz}]: -0.706$ at $17.4\,R_\odot \to -0.991$ at $27.4\,R_\odot \to -1.011$ at $45.7\,R_\odot$, converged within $< 2\%$ between $N_u = 350$ and $550$).
   - **Two-scale bandwidth sensitivity audit (constant-width migration NOT resolved), anisotropy requirement, and fast-vs-slow $1\text{ au}$ floor:** Pure 1D PDI drives $f_{\max}$ and $f_E$ upward ($115.8\text{ mHz}$ and $10.42\text{ mHz}$ at $1\text{ au}$). Concatenating the PDI lower-edge law $f_{\min}(r) \propto r^{-1/(p+2)}$ and a plateau decay $r^{-a}$ against an inertial range $f P_B \propto r^{-b} f^{1-\alpha}$ ($b = 3.76$; Huang et al. 2025, Sec. 3.2) yields the exact two-scale bandwidth exponent $f_b(r)/f_{\min}(r) \propto r^{\delta}$ with $\delta(p, a, b, \alpha) = \frac{1}{p+2} - \frac{b-a}{\alpha-1}$. We explicitly **withdraw** our earlier claim that $\delta = -0.0217$ resolves Huang et al. (2025)'s constant-width migration: that near-cancellation occurs only when mixing the model plateau decay $a_{\rm PDI} = 3.237$ ($p=-0.69$) with the observed $b = 3.76$ and specifically $\alpha = 5/3$, whereas (i) Huang et al. (2025)'s observed $a = 3.12$ gives **$\delta = -0.1966$** ($\alpha = 5/3$), $-0.2525$ (Table 1 median fast $\alpha = 1.63$), or $-0.5166$ ($\alpha = 3/2$); (ii) model $a_{\rm PDI} = 3.237$ with $\alpha = 3/2$ gives **$\delta = -0.2834$**; and (iii) the asymptotic 1D PDI lower-edge rate $r^{-0.763}$ ($p=-0.69$, or $r^{-0.719}$ for $p=-0.61$) is strictly slower than the **$R^{-0.95}$ to $R^{-1.26}$** migration reported by Huang et al. (2025, Sec. 4.1; $R^{-0.96}$ to $R^{-1.28}$ in Sec. 3.2) for the fast-wind $1/f$ range. Thus pure 1D expanding-wind PDI captures the downward direction of $f_{\min}(r)$ migration and slightly steeper-than-WKB plateau decay, but does **not** explain the faster constant-width $R^{-1}$-like migration of the fast-wind $1/f$ range, which remains open. An ablation coupling PDI to the isotropic Tu (1988) forward cascade ($C_T = 1.0$) shows that strong isotropic $z^-$ eddy damping below $f_b$ destroys PDI's flat $1/f$ plateau (local slope smears across $[-1.217, -0.998]$ vs. pure PDI $-1.006 \pm 0.005$), proving that $1/f$ survival requires anisotropic/scale-separated turbulence. Finally, even in the unconstrained WKB upper-speed limit, expanding-wind PDI reaches a $1\text{ au}$ lower-frequency floor of **$f_{\min}^{\rm PDI}(1\text{ au}) = (1.73\text{--}3.72)\times 10^{-5}\text{ Hz}$** in fast/Alfvénic wind (and $3.13\times 10^{-5}\text{--}1.52\times 10^{-4}\text{ Hz}$ in slow wind), confirming that ultra-low-frequency slow/mixed $1/f$ noise ($2\times 10^{-6}\text{--}3\times 10^{-5}\text{ Hz}$) must originate in solar/coronal superposition (Wang et al. 2024; Huang et al. 2025).

## Claim

partial result

## Which open part

We establish exact kinematic Parseval and Wiener–Khinchin constraints on constant-$|B|$ magnetic spectra, exact spectral-gap and no-go results for specific Markov and memoryless spherical models (reversible vMF Smoluchowski diffusion, geodesic exponential wrapping, and pointwise 3D radial projection), and an inhomogeneous expanding-wind wave-kinetic theory of parametric decay solved both in full coupled nonlinear 2D across the Alfvén surface and asymptotically to $2\text{ au}$. What remains open includes: (i) whether non-Markovian or dynamically constrained constant-$|B|$ saturation mechanisms with long-range memory can generate a $1/f$ spectrum; (ii) the physical mechanism responsible for the abrupt factor-of-$1.9$ downward drop in $f_E$ at Huang et al. (2026)'s coronal boundary; (iii) the faster $R^{-0.95}$ to $R^{-1.26}$ constant-width radial migration of the fast-wind $1/f$ range reported by Huang et al. (2025, Secs. 3.2 & 4.1); (iv) a full 3D compressible, anisotropic MHD/kinetic solution coupling parallel PDI to the perpendicular critically balanced cascade that erodes $f_b(r)$ and $f_E(r)$ downward; and (v) the coronal/dynamo process generating the ultra-low-frequency slow/mixed $1/f$ superposition spectrum.

Specifically, this work addresses three open parts from the problem statement and 2018–2026 literature:

1. **Quantitative kinematic & model-specific constraints on constant-$|B|$ spherical-polarization saturation** (Matteini et al. 2018, 2019; Huang et al. 2023, Sec. 4.1; Huang et al. 2026, Sec. 4 & Methods):
   - Theorem 1 sharpens heuristic constant-$|B|$ amplitude limits into an exact $S^2$ Parseval bandwidth–amplitude inequality, computes the exact directional autocorrelation floor crossing ($\tau_0 f_{\min} = x_0/(2\pi) = 0.098120$ from $\mathrm{Ci}(x_0) = 0$, together with finite-bandwidth and low-frequency turnover effects), and clarifies the exact dichotomy in Huang et al. (2026, Methods, Eq. 4) between fixed-alignment ($\Lambda_{\rm exact}(L_0) = 1.53\text{--}1.83 > 1$, amplitude-independent) and unconstrained-sphere ($\Lambda_{\rm abs} = 0.55\text{--}0.65 < 1$, requiring $L_0 \le 0.84\text{--}0.76$ contrary to constant long-lag amplitude) saturation bounds.
   - Theorem 2 derives the exact Wiener–Khinchin structure-function curve reproducing Huang et al. (2023, Fig. 4b)'s empirical $-0.09$ boundary without free parameters.
   - Theorem 3 proves that within reversible Markov vMF drift-diffusion on $S^2$, adding a mean-field drift strictly shortens the correlation time and yields no $1/f$ plateau (max width $\le 0.0924\text{ dec}$), while explicitly not testing non-Markovian long-range memory as suggested by Matteini et al. (2019). Theorem 4 proves that two specific memoryless Gaussian-to-$S^2$ maps (geodesic wrapping and pointwise 3D radial projection) likewise produce no $1/f$ range.
2. **Inhomogeneous expanding-wind generalization of parametric decay across the Alfvén surface and to $2\text{ au}$** (Chandran 2018, Secs. 7–8; Davis et al. 2023, Sec. 4; Huang et al. 2025, Sec. 4.1):
   - Generalizes Chandran (2018)'s homogeneous 1D wave-kinetic equation to a radially expanding flux tube with exact wave-action flux conservation, solves the coupled nonlinear 2D PDE across $r = r_A$ (showing smooth trans-Alfvénic steepening, self-consistent saturation, seed/amplitude dependence, and rising $f_E$), derives exact super-Alfvénic radial scaling laws ($f_{\min} \propto (r - r_{\rm tr})^{-1/(p+2)}$, $[f P_B]_{1/f} \propto r^{-3-(p+1)/(p+2)}$), audits the two-scale bandwidth exponent $\delta = \frac{1}{p+2} - \frac{b-a}{\alpha-1}$ (showing that pure 1D expanding-wind PDI does **not** resolve Huang et al. 2025's faster $R^{-0.95\text{--}1.26}$ constant-width migration), and demonstrates via isotropic Tu (1988) ablation why anisotropic scale separation is necessary for $1/f$ survival.
3. **Quantitative lower-frequency floor separating dynamic fast/Alfvénic $1/f$ from solar-origin slow/mixed $1/f$ at $1\text{ au}$** (Wang et al. 2024, Sec. 4.2; Huang et al. 2025, Sec. 4.2):
   - Establishes a nonlinear spectral floor $f_{\min}^{\rm PDI}(1\text{ au}) = (1.73\text{--}3.72)\times 10^{-5}\text{ Hz}$ (fast wind) to $(0.31\text{--}1.52)\times 10^{-4}\text{ Hz}$ (slow wind), reinforcing the linear causality bound $f_{\rm roi} \approx 2.8\times 10^{-5}\text{ Hz}$ of Wang et al. (2024).

## Derivation

### 1. Theorem 1: Exact $S^2$ Parseval Bandwidth–Amplitude Inequality, Autocorrelation Floor, and Coronal-Boundary Dichotomy

Let $\mathbf{B}(t) = B\,\hat{\mathbf{b}}(t)$ be any wide-sense stationary magnetic-field process on the sphere of constant radius $B > 0$, with mean vector $\langle\mathbf{B}\rangle = B L_0 \hat{\mathbf{e}}_0$, $L_0 \equiv |\langle\hat{\mathbf{b}}\rangle| \in [0, 1]$, and one-sided fluctuation trace PSD $P(f) \ge 0$ on $(0, \infty)$ satisfying the Wiener–Khinchin relation
$$R(\tau) \equiv \langle \hat{\mathbf{b}}(t)\cdot\hat{\mathbf{b}}(t+\tau)\rangle = L_0^2 + \frac{1}{B^2}\int_0^\infty P(f)\cos(2\pi f\tau)\,df.$$
Evaluating at $\tau = 0$ gives the exact Parseval identity
$$\int_0^\infty P(f)\,df = B^2\left(\langle |\hat{\mathbf{b}}|^2\rangle - |\langle\hat{\mathbf{b}}\rangle|^2\right) = B^2(1 - L_0^2).$$
If $P(f) \ge P_b (f/f_b)^{-\gamma}$ for $f \in [f_{\min}, f_b]$ and $P(f) \ge P_b (f/f_b)^{-\alpha}$ for $f \in [f_b, \infty)$ with $\alpha > 1$, setting $c_b \equiv P_b f_b / B^2$ and $R \equiv f_b / f_{\min} \ge 1$ and integrating over $[f_{\min}, f_b]$ and $[f_b, \infty)$ yields
$$1 - L_0^2 \ge \frac{1}{B^2}\left(\int_{f_{\min}}^{f_b} P(f)\,df + \int_{f_b}^\infty P(f)\,df\right) \ge c_b\left[\Phi_\gamma(R) + \frac{1}{\alpha - 1}\right],$$
where $\Phi_\gamma(R) = \int_{R^{-1}}^1 x^{-\gamma}\,dx = (R^{\gamma-1}-1)/(\gamma-1)$ for $\gamma \neq 1$ and $\Phi_1(R) = \ln R$. Three exact corollaries follow:

1. **Exact $1/f$ bandwidth and plateau ceiling ($\gamma = 1$):**
   $$c_{1/f} \le \frac{1 - L_0^2}{\ln R + (\alpha - 1)^{-1}}, \qquad D_{\max} = \log_{10} R \le \frac{1}{\ln 10}\left(\frac{1 - L_0^2}{c_{1/f}} - \frac{1}{\alpha - 1}\right).$$
2. **Exact Parseval dichotomy for the coronal-boundary saturation parameter:** Suppose the observed coronal spectrum is a broken power law ($P \propto f^p$ on $[f_{\min}, f_b]$ with $p > -1$, and $P \propto f^{-\alpha}$ on $[f_b, \infty)$ with $\alpha > 1$) normalized to the observed coronal variance $1 - L_{0,\rm cor}^2$:
   $$c_b = \frac{1 - L_{0,\rm cor}^2}{\Phi_{-p}(R) + (\alpha - 1)^{-1}}, \qquad \Phi_{-p}(R) = \frac{1 - R^{-(1+p)}}{1 + p}.$$
   If instead the steep inertial slope ($\gamma = \alpha$) continued from $f_b$ down to $f_{\min}$ at the same break normalization $c_b$, its total normalized variance would be $\sigma_{\rm steep}^2/B^2 = c_b[\Phi_\alpha(R) + (\alpha-1)^{-1}] = c_b R^{\alpha-1}/(\alpha-1)$. Testing $\sigma_{\rm steep}^2/B^2 \le 1 - L_0^2$ produces two sharply distinct branches depending on whether $L_0$ is held fixed or allowed to decrease:
   - **Branch (a) — Fixed window alignment ($L_0 = L_{0,\rm cor}$):** Dividing $\sigma_{\rm steep}^2/B^2$ by $1 - L_{0,\rm cor}^2$ cancels $1 - L_{0,\rm cor}^2$ **identically**:
     $$\Lambda_{\rm exact}(L_{0,\rm cor}) \equiv \left[\frac{c_b R^{\alpha-1}}{(\alpha - 1)(1 - L_{0,\rm cor}^2)}\right]^{1/2} = \left[\frac{R^{\alpha-1}/(\alpha - 1)}{\Phi_{-p}(R) + (\alpha - 1)^{-1}}\right]^{1/2}.$$
     Hence $\Lambda_{\rm exact}(L_{0,\rm cor})$ is **strictly independent of fluctuation amplitude**. At Huang et al. (2026)'s coronal-boundary parameters ($R = 8.0/0.37 = 21.62$, $p = -0.69$), $\Lambda_{\rm exact} = 1.5283$ ($\alpha = 3/2$) and $1.8285$ ($\alpha = 5/3$) $> 1$ for *any* amplitude—reflecting the purely spectral fact that steepening a spectrum below $f_b$ at fixed break height $P_b$ strictly raises total variance above the fixed budget $1 - L_{0,\rm cor}^2$ (even a $1/f$ continuation at fixed $c_b$ increases total variance by $(\ln R + (\alpha-1)^{-1})/(\Phi_{-p}(R) + (\alpha-1)^{-1}) = 1.2742\times$ for $\alpha = 3/2$ or $1.3136\times$ for $\alpha = 5/3$, so $c_b$ must drop if $L_0$ remains constant). Note that in Huang et al. (2026, Methods, Eq. 4), the values $\sim 1.0$ and $\sim 1.25$ are **extrapolated increments** $0.45 \times (8/0.37)^{1/4} \approx 0.97$ and $0.45 \times (8/0.37)^{1/3} \approx 1.25$; the authors explicitly note they did not evaluate $\Lambda$ along the encounters.
   - **Branch (b) — Unconstrained sphere/hemisphere bound ($L_0$ free to decrease):** Comparing $\sigma_{\rm steep}/B$ against the full-sphere ceiling ($L_0 = 0$) defines $\Lambda_{\rm abs} \equiv [c_b R^{\alpha-1}/(\alpha-1)]^{1/2} = \Lambda_{\rm exact}\sqrt{1 - L_{0,\rm cor}^2}$ (and hemispheric $\Lambda_{\rm hemi} = \Lambda_{\rm abs}/\sqrt{3/4}$). Using the vMF angular moment closure of Bale, Horbury, & Matteini (2026, Eq. 4 & App. B; $L_0 = L(\kappa) = \coth\kappa - 1/\kappa$, $\epsilon = \sqrt{2/(\kappa L(\kappa))}$) and direct quadrature on $S^2 \times S^2$ for the long-lag first-order increment $\langle|\hat{\mathbf{b}}_1 - \hat{\mathbf{b}}_2|\rangle$ (giving $4/3$ at $\kappa=0$, $1.1275$ at $\kappa = 1.80$, $L_0 = 0.5006$, and reproducing all five vMF benchmark chords in Huang et al. 2026 Methods to $< 0.02$), the coronal median $\langle\delta B\rangle/|B| = 0.45$ gives $\kappa = 15.13$, $L_0 = 0.9339$, $1 - L_0^2 = 0.1279$, and $\Lambda_{\rm abs} = 0.5465$ ($\alpha = 3/2$) or $0.6538$ ($\alpha = 5/3$) ($\Lambda_{\rm hemi} = 0.631$ or $0.755$). However, satisfying $1 - L_0^2 \ge \Lambda_{\rm abs}^2$ requires $L_0$ to drop to at most
     $$L_{0,\max}^{\rm steep} = \sqrt{\max(0, 1 - \Lambda_{\rm abs}^2)} = \begin{cases} 0.8375 & (\alpha = 3/2,\; \langle\delta B\rangle/|B| \ge 0.692), \\ 0.7566 & (\alpha = 5/3,\; \langle\delta B\rangle/|B| \ge 0.833), \end{cases}$$
     which is substantially lower than $L_0 = 0.9339$, whereas Huang et al. (2026) observe that $\langle\delta B\rangle/\langle|B|\rangle$ at long lags does not change across the crossings (median solar-wind/corona ratio $1.04$). Thus Theorem 1 clarifies the exact kinematic tension in constant-$|B|$ saturation bounds at the coronal boundary rather than ruling saturation out.
3. **Exact directional autocorrelation logarithmic decline and floor crossing:** For the canonical $1/f$-plus-inertial spectrum $P(f)/B^2 = c_{1/f} f^{-1}$ on $[f_{\min}, f_b]$ and $c_{1/f} f_b^{\alpha-1} f^{-\alpha}$ on $[f_b, \infty)$ (zero below $f_{\min}$, bandwidth ratio $R \equiv f_b/f_{\min} > 1$, $\alpha > 1$), the exact Wiener–Khinchin integral is
   $$R(\tau) = L_0^2 + c_{1/f}\big[\mathrm{Ci}(2\pi f_b\tau) - \mathrm{Ci}(2\pi f_{\min}\tau)\big] + R_{\rm IR}(\tau), \qquad R_{\rm IR}(\tau) \equiv c_{1/f}(2\pi f_b\tau)^{\alpha-1}\int_{2\pi f_b\tau}^\infty u^{-\alpha}\cos u\,du,$$
   where $\mathrm{Ci}(x) \equiv -\int_x^\infty \frac{\cos u}{u}\,du = \gamma_E + \ln x + \sum_{k=1}^\infty \frac{(-1)^k x^{2k}}{2k(2k)!}$. Setting $X \equiv 2\pi f_b\tau$, two integrations by parts give $\mathrm{Ci}(X) = \frac{\sin X}{X} - \frac{\cos X}{X^2} + O(X^{-3})$ and $R_{\rm IR}(\tau)/c_{1/f} = -\frac{\sin X}{X} + \frac{\alpha\cos X}{X^2} + O(X^{-3})$. Because $P(f)$ is continuous at $f_b$, the $O(X^{-1})$ Gibbs boundary terms **cancel identically**, leaving
   $$\mathrm{Ci}(X) + \frac{R_{\rm IR}(\tau)}{c_{1/f}} = \frac{(\alpha - 1)\cos X}{X^2} + O(X^{-3}).$$
   - **Wide-band $1/f$ limit ($R \to \infty$ at fixed $x \equiv 2\pi f_{\min}\tau > 0$):** The upper-break terms vanish as $O((Rx)^{-2})$, leaving the exact pure-$1/f$ autocorrelation $R(\tau) - L_0^2 = -c_{1/f}\,\mathrm{Ci}(2\pi f_{\min}\tau)$. In the strict small-argument regime $(2\pi f_b)^{-1} \ll \tau \ll (2\pi f_{\min})^{-1}$ ($x \ll 1$), $\mathrm{Ci}(x) = \gamma_E + \ln x - \frac{x^2}{4} + O(x^4)$ yields the logarithmic decline
     $$R(\tau) \simeq L_0^2 + c_{1/f}\ln\!\left(\frac{e^{-\gamma_E}}{2\pi f_{\min}\tau}\right) \qquad (2\pi f_{\min}\tau \ll 1).$$
     However, setting this small-argument linear-log form to zero at $x_{\rm asym} = e^{-\gamma_E} = 0.561459$ ($\tau_{\rm asym} f_{\min} = e^{-\gamma_E}/(2\pi) = 0.089359$) applies the expansion **outside** its $x \ll 1$ range: at $x = e^{-\gamma_E}$, the neglected series terms give $\mathrm{Ci}(e^{-\gamma_E}) = -0.077781 < 0$, so $R(\tau_{\rm asym}) - L_0^2 = -c_{1/f}\mathrm{Ci}(e^{-\gamma_E}) = +0.077781\,c_{1/f} > 0$ ($R(\tau)$ is still strictly above the mean-field floor $L_0^2$). The **exact** first crossing $R(\tau) = L_0^2$ occurs at the first positive zero $x_0$ of $\mathrm{Ci}(x_0) = 0$:
     $$x_0 = 0.6165054856\dots, \qquad \tau_0 f_{\min} = \frac{x_0}{2\pi} = 0.098120 \quad (0.09811990\dots),$$
     so the invalid small-argument estimate $0.089359$ underestimates the exact crossing lag by $8.93\%$ (the exact root is $9.80\%$ larger).
   - **Finite-bandwidth crossing lag $\tau_* f_{\min}(R, \alpha)$:** Because $\mathrm{Ci}(Rx) + R_{\rm IR}/c_{1/f} = O((Rx)^{-2})$, solving $R(\tau) - L_0^2 = 0$ with the continuous inertial tail converges rapidly to $\tau_0 f_{\min} = 0.098120$: $\tau_* f_{\min} = 0.099286$ ($\alpha=3/2$) and $0.099659$ ($\alpha=5/3$) at $R = 10$; $0.098396$ and $0.098486$ at $R = 21.62$; $0.098256$ and $0.098301$ at $R = 10^{1.5}$ (1.5 decades); and $0.098125$ and $0.098127$ at $R = 100$ (in contrast to a sharp-truncated pure $1/f$ box without inertial tail, where uncancelled $\sin(Rx)/(Rx)$ produces larger $O(R^{-1})$ oscillations: $0.078074$ at $R=10$, $0.106565$ at $R=21.62$, $0.104045$ at $R=10^{1.5}$).
   - **Sensitivity to power below $f_{\min}$:** The finite crossing lag $\tau_0 f_{\min} = 0.098120$ (and the subsequent weak oscillation below $L_0^2$) depends on the sharp zero cutoff at $f_{\min}$. If $P(f)$ instead continues continuously as white noise $P(f)/B^2 = c_{1/f}/f_{\min}$ on $[0, f_{\min}]$, the added $+c_{1/f}\frac{\sin x}{x}$ pushes the first zero (for $R \to \infty$) to $x = 2.156235$ ($\tau_* f_{\min} = 0.343175$). For a smooth turnover $P(f)/B^2 = c_{1/f}(f^2 + f_{\min}^2)^{-1/2}$ ($R \to \infty$), $R(\tau) - L_0^2 = c_{1/f} K_0(2\pi f_{\min}\tau) > 0$ declines logarithmically for $2\pi f_{\min}\tau \ll 1$ and approaches $L_0^2$ strictly from above without crossing.

---

### 2. Theorem 2: Exact Wiener–Khinchin Structure-Function Scaling Curve

For any stationary field with one-sided trace PSD $P(f)$ supported on $[f_1, f_2]$, the exact second-order vector structure function is
$$S_2(\tau) \equiv \langle |\mathbf{B}(t+\tau) - \mathbf{B}(t)|^2\rangle = 2\int_{f_1}^{f_2} P(f)\big[1 - \cos(2\pi f\tau)\big]\,df.$$
For Gaussian or self-similar increments (without intermittency), $S_1(\tau) \propto S_2(\tau)^{1/2}$, so under Huang et al. (2023, Sec. 2.2)'s mapping $f_{\rm SF} = 1/(2\tau)$ the frequency-domain slope is $\beta_2 \equiv \frac{1}{2}\frac{d\ln S_2}{d\ln f_{\rm SF}} = -\frac{1}{2}\frac{d\ln S_2}{d\ln\tau}$.

- **Case $\alpha_0 = -1$ ($P(f) = A f^{-1}$):** Substituting $x = 2\pi f\tau$ yields the exact closed form
  $$S_2(\tau) = 2A\big[\mathrm{Cin}(2\pi f_2\tau) - \mathrm{Cin}(2\pi f_1\tau)\big], \qquad \mathrm{Cin}(x) \equiv \int_0^x \frac{1-\cos t}{t}\,dt = \gamma_E + \ln x - \mathrm{Ci}(x).$$
  For $2\pi f_1\tau \ll 1 \ll 2\pi f_2\tau$, $S_2(\tau) \simeq 2A[\gamma_E + \ln(2\pi f_2\tau)]$, hence $\beta_2(\tau) = -\frac{1}{2}[\gamma_E + \ln(2\pi f_2\tau)]^{-1} < 0$. Over Huang et al. (2023, Sec. 4.1)'s exact synthetic window ($f_1 = 10^{-5}\text{ Hz}$, $f_2 = 1\text{ Hz}$, $f_{\rm SF} = 1/(2\tau) \in [10^{-2.5}, 10^{-1}]\text{ Hz}$), exact integration yields $\beta_2(-1.00) = -0.0888$ (matching their empirical saturation mean $-0.09$).
- **Case $\alpha_0 \in (-1, 0]$ ($\gamma = -\alpha_0 \in [0, 1)$):** For $2\pi f_1\tau \ll 1 \ll 2\pi f_2\tau$,
  $$S_2(\tau) = 2\sigma_{\rm tot}^2 - 2A\,\Gamma(1-\gamma)\sin\!\left(\frac{\pi\gamma}{2}\right)(2\pi\tau)^{\gamma-1} + O\!\left(A f_1^{1-\gamma}\right) + O\!\left(A f_2^{1-\gamma}(2\pi f_2\tau)^{-1}\right),$$
  so $S_2(\tau)$ approaches its finite asymptote $2\sigma_{\rm tot}^2$ algebraically as $\tau^{\gamma-1}$, yielding small negative slopes that vanish as $\gamma \to 0$ ($\beta_2(-0.80) = -0.0468$, $\beta_2(-0.60) = -0.0215$, $\beta_2(0.00) = -0.0005$; broken power law $\beta_2(-0.61) = -0.0314$).

---

### 3. Theorem 3: Exact Spectral Gap, Darboux Intertwining, and Strict Monotonicity of Reversible vMF Smoluchowski Diffusion on $S^2$

Consider the reversible Markov Smoluchowski (overdamped Langevin) diffusion of $\hat{\mathbf{b}}(t) \in S^2$ with angular diffusivity $D > 0$ and mean-field potential $V(\theta) = -\kappa\cos\theta$ ($\kappa \ge 0$), whose unique stationary measure is the vMF distribution $\pi_\kappa(d\Omega) = \frac{\kappa}{4\pi\sinh\kappa}e^{\kappa\cos\theta}\,d\Omega$. Its backward generator $\mathcal{L}_\kappa f = D[\Delta_{S^2} f + \kappa\nabla_{S^2}(\cos\theta)\cdot\nabla_{S^2} f]$ is self-adjoint and nonpositive on $L^2(S^2, \pi_\kappa)$. Separating $f(\mu,\phi) = u(\mu)e^{im\phi}$ ($\mu = \cos\theta$, $m \in \mathbb{Z}$) reduces $-\mathcal{L}_\kappa/D$ to the Sturm–Liouville family on $L^2([-1,1], e^{\kappa\mu}d\mu)$:
$$L_\kappa^{(m)} u \equiv -e^{-\kappa\mu}\frac{d}{d\mu}\!\left[(1-\mu^2)e^{\kappa\mu}\frac{du}{d\mu}\right] + \frac{m^2}{1-\mu^2}u = \lambda u.$$

**Step 1 (Spectral decomposition and Markovian flat low-frequency limit):** Because $\hat{b}_z = \mu$ lies in $m=0$ and $\hat{b}_x \pm i\hat{b}_y = \sqrt{1-\mu^2}e^{\pm i\phi}$ lie in $m = \pm 1$, the stationary autocorrelation decomposes as
$$R(\tau) = L(\kappa)^2 + \sum_{n=1}^\infty c_{n,\parallel}\,e^{-D\lambda_n^{(0)}|\tau|} + \sum_{n=0}^\infty c_{n,\perp}\,e^{-D\lambda_n^{(1)}|\tau|}, \qquad c_{n,\parallel}, c_{n,\perp} \ge 0,$$
with $\sum_{n=1}^\infty c_{n,\parallel} + \sum_{n=0}^\infty c_{n,\perp} = 1 - L(\kappa)^2$. The static mean field resides exclusively in the zero mode $u_0^{(0)} \equiv 1$ ($\lambda_0^{(0)} = 0$), contributing $B^2 L(\kappa)^2\delta(f)$ and zero power at $f > 0$. Because any reversible Markov diffusion on compact $S^2$ with smooth positive density $\pi_\kappa$ has a strictly positive spectral gap $\lambda_1(\kappa) = \min(\lambda_1^{(0)}(\kappa), \lambda_0^{(1)}(\kappa)) > 0$, its $f > 0$ PSD is a positive sum of Lorentzians $P(\omega) = B^2 \sum_k c_k \frac{2 D\lambda_k}{(D\lambda_k)^2 + \omega^2}$, which is flat ($f^0$) for $\omega \ll D\lambda_1(\kappa)$ and lacks long-range memory by construction. What Steps 2–6 establish non-trivially is the exact behavior of $\lambda_1(\kappa)$ as a function of $\kappa$: increasing the mean-field alignment $\kappa$ never creates near-zero eigenvalues or an intermediate $1/f$ crossover, and instead strictly *increases* $\lambda_1(\kappa)$ (shortening $\tau_c = [D\lambda_1(\kappa)]^{-1}$).

**Step 2 (Unitary Schrödinger form):** Setting $\psi(\mu) = e^{\kappa\mu/2}u(\mu) \in L^2([-1,1], d\mu)$ maps $L_\kappa^{(m)}$ unitarily to
$$H_\kappa^{(m)} = -\frac{d}{d\mu}\!\left[(1-\mu^2)\frac{d}{d\mu}\right] + \frac{m^2}{1-\mu^2} + \frac{\kappa^2}{4}(1-\mu^2) - \kappa\mu.$$
For $|m| \ge 2$, $H_\kappa^{(m)} = H_\kappa^{(1)} + \frac{m^2-1}{1-\mu^2} > H_\kappa^{(1)}$, so all $|m| \ge 2$ eigenvalues strictly exceed $\lambda_0^{(1)}(\kappa)$.

**Step 3 (Exact Darboux intertwining for $m=0$ and reduction of $m=1$):** On $L^2([-1,1], \nu_\kappa d\mu)$ with weight $\nu_\kappa(\mu) \equiv (1-\mu^2)e^{\kappa\mu}$, the closed derivative operator $A = \frac{d}{d\mu}: L^2(e^{\kappa\mu}d\mu) \to L^2(\nu_\kappa d\mu)$ has adjoint $A^* w = -e^{-\kappa\mu}\frac{d}{d\mu}[(1-\mu^2)e^{\kappa\mu}w]$, giving the exact factorizations
$$A^* A = L_\kappa^{(0)}, \qquad A A^* = \mathcal{M}_2 \equiv -\nu_\kappa^{-1}\frac{d}{d\mu}\!\left[(1-\mu^2)\nu_\kappa\frac{d}{d\mu}\right] + (2 + 2\kappa\mu).$$
Since $\ker A = \mathrm{span}\{1\}$ and $\ker A^* = \{0\}$ in $L^2(\nu_\kappa d\mu)$, polar decomposition yields $\operatorname{spec}(L_\kappa^{(0)})\setminus\{0\} = \operatorname{spec}(\mathcal{M}_2)$. For $m=1$, setting $u = \sqrt{1-\mu^2}h$ gives $L_\kappa^{(1)}(\sqrt{1-\mu^2}h) = \sqrt{1-\mu^2}(\mathcal{M}_1 h)$ with $\mathcal{M}_1 = \mathcal{M}_2 - \kappa\mu$. The unitary map $w \mapsto \phi = \sqrt{\nu_\kappa}\,w \in L^2([-1,1], d\mu)$ sends $\mathcal{M}_1$ to $H_\kappa^{(1)}$ and sends $\mathcal{M}_2$ to the parity-even oblate spheroidal operator
$$H_{\mathcal{M}_2} = -\frac{d}{d\mu}\!\left[(1-\mu^2)\frac{d}{d\mu}\right] + \frac{1}{1-\mu^2} + \frac{\kappa^2}{4}(1-\mu^2).$$
Because the positive ground state $\phi_1$ of parity-even $H_{\mathcal{M}_2}$ is strictly even, $\langle\phi_1, \kappa\mu\phi_1\rangle = 0$, giving the strict variational inequality $\lambda_0^{(1)}(\kappa) < \langle\phi_1, (H_{\mathcal{M}_2} - \kappa\mu)\phi_1\rangle = \lambda_1^{(0)}(\kappa)$ for all $\kappa > 0$. Thus $\lambda_1(\kappa) = \lambda_0^{(1)}(\kappa) < \lambda_1^{(0)}(\kappa)$.

**Step 4 (Proof of $\lambda_1(\kappa) > 2$ via Wronskian asymmetry):** For the positive normalized ground state $\psi(\mu)$ of $H_\kappa^{(1)}$ and $\tilde\psi(\mu) \equiv \psi(-\mu)$, subtracting the two eigenvalue equations yields $\frac{d}{d\mu}[(1-\mu^2)(\psi'\tilde\psi - \psi\tilde\psi')] = -2\kappa\mu\psi\tilde\psi$. Since the Wronskian $W(\mu) \equiv (1-\mu^2)(\psi'\tilde\psi - \psi\tilde\psi')$ vanishes at $\mu=1$, $W(\mu) = 2\kappa\int_\mu^1 s\psi(s)\tilde\psi(s)\,ds > 0$ on $[0, 1)$, so $\frac{d}{d\mu}\ln(\psi/\tilde\psi) > 0$, hence $\psi(\mu) > \psi(-\mu)$ on $(0, 1)$ and $\langle\mu\rangle_{\psi^2} > 0$. The Rayleigh quotient of $\mathcal{M}_1$ for $h_\kappa = \psi/\sqrt{\nu_\kappa}$ then gives $\lambda_1(\kappa) = \int_{-1}^1 (1-\mu^2)\nu_\kappa (h_\kappa')^2 d\mu + 2 + \kappa\langle\mu\rangle_{\psi^2} > 2$ for all $\kappa > 0$.

**Step 5 (Proof of $\lambda_1(\kappa) > \kappa$ via exact completion of squares):** Expanding and integrating the cross term by parts (boundary term $(1-\mu^2)(1-\mu)e^{\kappa\mu}h^2\big|_{-1}^1 = 0$) yields the identity
$$\int_{-1}^1 \left\{\big[(1-\mu^2)h' + (1-\mu)h\big]^2 + \kappa(1-\mu^2)h^2\right\}e^{\kappa\mu}d\mu \equiv \int_{-1}^1 \left[(1-\mu^2)^2(h')^2 + (2+\kappa\mu)(1-\mu^2)h^2\right]e^{\kappa\mu}d\mu = \langle h, \mathcal{M}_1 h\rangle_{\nu_\kappa}.$$
The unique nontrivial zero $h(\mu) = C/(1+\mu)$ of $(1-\mu^2)h' + (1-\mu)h = 0$ is not in $L^2(\nu_\kappa)$, proving $\lambda_1(\kappa) > \kappa$ for all $\kappa > 0$ (with exponentially small large-$\kappa$ splitting $\lambda_1(\kappa) - \kappa = O(\kappa^2 e^{-2\kappa})$ from the south-pole cutoff at $\mu = -1$).

**Step 6 (Proof of strict monotonicity $\frac{d\lambda_1}{d\kappa} > 0$):** Testing $\mathcal{M}_1$ with $h \equiv 1$ gives $\lambda_1(\kappa) < 2 + \kappa$, so $s_* \equiv (\lambda_1(\kappa) - 2)/\kappa \in (0, 1)$. For $J(\mu) \equiv -(1-\mu^2)^2 e^{\kappa\mu} h_\kappa'(\mu)$, $J(\pm 1) = 0$ and $J'(\mu) = \kappa(s_* - \mu)\nu_\kappa h_\kappa$ changes sign from $+$ to $-$ at $s_*$, so $J > 0$ and $h_\kappa' < 0$ on $(-1, 1)$. Applying Hellmann–Feynman to $H_\kappa^{(1)}$ and integrating by parts gives
$$\frac{d\lambda_1}{d\kappa} = \int_{-1}^1 \left[\frac{\kappa}{2}(1-\mu^2) - \mu\right]\psi_\kappa^2 d\mu = \int_{-1}^1 \mu\,\psi_\kappa^2 d\mu + \int_{-1}^1 (1-\mu^2)^2 h_\kappa(-h_\kappa')e^{\kappa\mu}d\mu > 0 \qquad \forall\,\kappa > 0.$$
Both terms are strictly positive, proving that within this reversible Markov diffusion model, stronger mean-field alignment strictly shortens $\tau_c$ and keeps the $1/f$-like crossover width $\le 0.0924\text{ dec}$ for all $\kappa \in [0, 20]$. $\square$

---

### 4. Theorem 4: Two Specific Memoryless Gaussian-to-$S^2$ Transforms

We analyze two concrete pointwise (memoryless) spherical saturation maps applied to stationary Gaussian inputs with steep spectrum $P_{\rm in}(f) \propto f^{-\gamma}$ ($1 < \gamma < 3$):

1. **Geodesic exponential wrapping:** Let $\theta(t)$ be a zero-mean stationary Gaussian process with increment variance $\sigma_\theta^2(\tau) = 2 c |\tau|^s$ ($s = \gamma - 1 \in (0, 2)$). Wrapping onto $S^1$ via $\hat{\mathbf{b}}(t) = (\cos\theta(t), \sin\theta(t))$ yields $R(\tau) = \exp(-c|\tau|^s)$ (and the same stretched-exponential decay for isotropic geodesic wrapping on $S^2$). For $0 < s < 1$ and $c = 1$, contour rotation to $z = iy$ ($y > 0$) gives
   $$P(\omega) = 2\int_0^\infty e^{-t^s}\cos(\omega t)\,dt = 2\int_0^\infty \exp\!\left(-\omega y - y^s\cos\frac{\pi s}{2}\right)\sin\!\left(y^s\sin\frac{\pi s}{2}\right)dy,$$
   with $P(0) = 2\Gamma(1 + 1/s) > 0$ (white noise $f^0$) and high-frequency asymptote $P(\omega) \sim 2\Gamma(\gamma)\sin(\frac{\pi(\gamma-1)}{2})\omega^{-\gamma}$. Exact quadrature gives a direct crossover with $|\alpha_{\rm loc}+1| \le 0.1$ spanning only $0.168$ decades ($\gamma = 5/3$) or $0.378$ decades ($\gamma = 3/2$).
2. **Pointwise 3D radial projection:** For an isotropic stationary Gaussian vector field $\mathbf{X}(t) \in \mathbb{R}^3$ with component correlation $\rho(\tau) \in [-1, 1]$, normalizing $\hat{\mathbf{b}}(t) = \mathbf{X}(t)/|\mathbf{X}(t)| \in S^2$ and writing $\mathbf{X}_2 = \rho\mathbf{X}_1 + \sqrt{1-\rho^2}\mathbf{Z}$ yields the exact closed-form Gauss hypergeometric correlation
   $$G_3(\rho) \equiv \langle \hat{\mathbf{b}}(t)\cdot\hat{\mathbf{b}}(t+\tau)\rangle = \frac{8}{3\pi}\rho\,{}_2F_1\!\left(\frac{1}{2}, \frac{1}{2}; \frac{5}{2}; \rho^2\right).$$
   By the ${}_2F_1$ linear transformation around $1 - \rho^2 = 2\varepsilon - \varepsilon^2 \to 0$ ($\varepsilon \equiv 1 - \rho$),
   $$1 - G_3(1-\varepsilon) = 2\varepsilon - \frac{16\sqrt{2}}{3\pi}\varepsilon^{3/2} + O(\varepsilon^2).$$
   Hence $S_{2,\hat{\mathbf{b}}}(\tau) = 4[1 - \rho(\tau)] + O((1-\rho)^{3/2})$, preserving the steep inertial index $-\gamma$ across all scales where $1-\rho(\tau) \ll 1$, without producing a $1/f$ range.

Neither result excludes non-Markovian or dynamically constrained constant-$|B|$ saturation mechanisms outside these two specific memoryless maps.

---

### 5. Theorem 5: Inhomogeneous Expanding-Wind Wave-Kinetic Theory of Parametric Decay

#### 5.1 Derivation of the Expanding-Wind Wave-Kinetic PDE and Conservation Law

In a locally homogeneous low-$\beta$ plasma with strongly Landau-damped slow waves, Chandran (2018, Eqs. 2.11–2.12) derived the 1D parallel weak-turbulence wave-kinetic equation
$$\left(\frac{\partial E^\pm}{\partial t}\right)_{\rm PDI} = \frac{\pi}{v_A} k^2 E^\pm \frac{\partial}{\partial k}(k E^\mp), \qquad \int_{-\infty}^\infty E^\pm(k)\,dk = \frac{1}{2}\langle|\mathbf{z}^\pm|^2\rangle,$$
where $\int_0^\infty E^+(k)\,dk = \langle|\delta\mathbf{B}|^2\rangle/(4\pi\rho) = v_A^2\langle(\delta B/B_0)^2\rangle$ when $E^- \ll E^+$.

Embedding this local collision operator in an open radial solar-wind flux tube of cross-section $A(r)$, bulk speed $U(r)$, density $\rho(r)$, and radial field $B_0(r)$ conserving mass flux $\rho U A = \dot{M}$ and magnetic flux $B_0 A = \Phi_B$ (Heinemann & Olbert 1980; Velli 1993; Huang et al. 2025, App. A), the inertial-frame ray Hamiltonians for wavenumber magnitude $k = |k_z| > 0$ are $\omega^+(r, k) = k(U + v_A)$ and $\omega^-(r, q_z) = q_z(U - v_A)$ (with $q_z = -k < 0$ for plasma-frame inward waves, so $\dot{r} = U \pm v_A$ and $\dot{k} = -k(U \pm v_A)'$ on both sides of $r_A$, preserving $(r, k)$ phase-space area identically: $\partial_r\dot{r} + \partial_k\dot{k} \equiv 0$). Defining the phase-space wave-action density per unit mass flux
$$\psi^\pm(r, k, t) \equiv \frac{A(r)\rho(r) E^\pm(r, k, t)}{\dot{M}\,k v_A(r)} = \frac{E^\pm(r, k, t)}{U(r) k v_A(r)},$$
Liouville's theorem in the WKB limit recovers the exact Heinemann–Olbert/Velli/Huang et al. (2025, App. A, Eq. A7) invariant along rays. Dividing Chandran (2018, Eq. 2.11) by $U(r) k v_A(r)$ cancels $v_A(r)$ and one factor of $U(r)$ identically, yielding the inhomogeneous expanding-wind wave-kinetic PDE:
$$\frac{\partial \psi^\pm}{\partial t} + (U \pm v_A)\frac{\partial \psi^\pm}{\partial r} - k(U \pm v_A)'\frac{\partial \psi^\pm}{\partial k} = \pi U(r) k^2 \psi^\pm \frac{\partial}{\partial k}(k^2 \psi^\mp).$$
In logarithmic wavenumber $u = \ln k$, $N^\pm = k\psi^\pm = E^\pm/(U v_A)$, and dimensionless $F^\pm = k N^\pm = k E^\pm/(U v_A)$ (so $M_A(r)\int_{-\infty}^\infty F^+ du = \langle(\delta B/B_0)^2\rangle$), adding the $+$ and $-$ equations gives the exact phase-space conservation law
$$\frac{\partial(N^+ + N^-)}{\partial t} + \frac{\partial}{\partial r}\Big[(U+v_A)N^+ + (U-v_A)N^-\Big] + \frac{\partial}{\partial u}\Big[-(U+v_A)'N^+ - (U-v_A)'N^- - \pi U F^+ F^-\Big] = 0.$$

#### 5.2 Exact Alfvén-Surface Critical-Point Regularization, Linear Sensitivity Audit, and Full Coupled Nonlinear 2D Trans-Alfvénic Solution

Multiplying by $k^2 = e^{2u}$ gives the exact transport equation for $F^\pm(r, u, t)$:
$$\frac{\partial F^\pm}{\partial t} + (U \pm v_A)\frac{\partial F^\pm}{\partial r} - (U \pm v_A)'\frac{\partial F^\pm}{\partial u} = \Big[\pi U(r) k \frac{\partial F^\mp}{\partial u} - 2(U \pm v_A)'\Big] F^\pm.$$
At $r = r_A$ ($U = v_A$), $(U - v_A)\partial_r F^-$ vanishes, regularizing the steady linear critical point into a 1D ODE in $u$ with exact expansion-redshift damping $2\Omega_A$ ($\Omega_A \equiv (U - v_A)'|_{r_A} > 0$). For a constant-$U$ radial wind ($v_A = U r_A/r$, $M_A = r/r_A$, $\Omega_A = U/r_A$), WKB outward propagation gives $k_0(r) = \frac{2 M_A}{M_A+1}k_0(r_A)$ and $F^+_{\rm WKB}(r, k/k_0) = (\frac{2M_A}{M_A+1})^2 F^+(r_A, k/k_0)$, yielding the exact linear peak growth-to-redshift ratio
$$\mathcal{R}(M_A) \equiv \frac{\max_k \gamma_{\rm PI}^-(r, k)}{2(U - v_A)'(r)} = \frac{8 M_A^5}{(M_A + 1)^3}\,\mathcal{R}_A, \qquad \mathcal{R}_A = \frac{\pi^2 f_0}{2\Omega_A}\epsilon_A^2\,\mathcal{K}_s(p, \alpha),$$
which increases by $410\times$ between $M_A = 0.5$ and $3.0$ (with isothermal Parker 1958 wind acceleration at $c_s = 165\text{ km s}^{-1}$, $r_s = 3.50\,R_\odot$, $r_A = 13\,R_\odot$ increasing $\Omega_A$ by $1.1866\times$ and $\epsilon_{A,\rm crit}$ by $+8.9\%$).

**Linear fixed-$F^+$ audit:** If one solves only the steady linear equation for $F^-$ with prescribed WKB $F^+$ and reflection source $S_{\rm refl} = (\omega_{\rm refl}^2/(2k v_A)) F^+_{\rm WKB}$, two severe artifacts arise: (i) without pump depletion, $\max(F^-/F^+)$ diverges unphysically past unity ($2.06$, $25.9$, and $1.67\times 10^4$ at $M_A = 2.0$ for $\epsilon_A = 0.40, 0.45, 0.55$); and (ii) pure non-WKB linear reflection alone ($\gamma_{\rm PI} = 0$) already sets $\max(F^-/F^+) = 0.0303$ at $M_A = 0.40$ ($0.0121$ at $M_A = 1.00$), so any cut $F^-/F^+ \ge 0.03$ triggers immediately at the lower grid boundary $M_A = 0.40$ for all four amplitudes (whereas $0.10$ gives $1.08\text{--}2.18$ and $0.30$ gives $1.22\text{--}2.42$).

**Full coupled nonlinear 2D PDE across $r = r_A$:** To capture pump depletion and trans-Alfvénic bidirectional coupling genuinely, we solve the full time-dependent coupled 2D conservation law for both $N^+(x, u, t)$ and $N^-(x, u, t)$ on $x = r/r_A = M_A \in [0.4, 4.0]$ and $u \in [-6.5, 5.5]$ (dimensionless time $\tau = \Omega_A t$, $A_{\rm pdi} = \pi^2 f_0/\Omega_A$):
$$\frac{\partial N^+}{\partial \tau} + \frac{\partial}{\partial x}\!\left[\left(1+\frac{1}{x}\right)N^+\right] + \frac{\partial}{\partial u}\!\left[\frac{1}{x^2}N^+\right] = A_{\rm pdi}\,F^+\frac{\partial F^-}{\partial u} - S_{\rm refl} + \mathcal{D}_u(N^+),$$
$$\frac{\partial N^-}{\partial \tau} + \frac{\partial}{\partial x}\!\left[\left(1-\frac{1}{x}\right)N^-\right] + \frac{\partial}{\partial u}\!\left[-\frac{1}{x^2}N^-\right] = A_{\rm pdi}\,F^-\frac{\partial F^+}{\partial u} + S_{\rm refl} + \mathcal{D}_u(N^-),$$
with conservative regularized reflection exchange $S_{\rm refl} = \eta_{\rm refl}\frac{\omega_r^2}{\sqrt{(2k v_A)^2+(2\omega_r)^2}}\frac{(F^+-F^-)_+}{k}$ ($\eta_{\rm refl} \in \{1.0, 0.1, 0.01\}$) and shock-sensored implicit block-tridiagonal SPD $u$-diffusion solved via LAPACK `dptsv`. Because $v_+(x) = 1 + 1/x > 0$ and $u_+(x) = +1/x^2 > 0$ everywhere, $N^+$ takes inflow BCs at $x_{\min} = 0.4$ and $u_{\min} = -6.5$ and free outflow at $x_{\max}, u_{\max}$. Because $v_-(x) = 1 - 1/x$ changes sign smoothly from $< 0$ ($x < 1$) to $> 0$ ($x > 1$) while $u_-(x) = -1/x^2 < 0$ everywhere, exact upwind flux splitting $F^x_{m,i+1/2} = \max(v_{-,i+1/2},0)N^-_i + \min(v_{-,i+1/2},0)N^-_{i+1}$ automatically enforces critical-point regularity at $x = 1$ with free outflow at both $x_{\min}$ and $x_{\max}$ and inflow only at $u_{\max} = 5.5$. Advancing to steady state ($|\partial_\tau F|/F < 2\times 10^{-4}$) achieves 2D wave-action box conservation residuals of $6.4\times 10^{-7}\text{--}1.3\times 10^{-5}$ and grid convergence within $4\text{--}7\%$ between $(N_r, N_u) = (72, 130)$ and $(108, 195)$. Unlike the linear estimate, pump depletion caps $\max(F^-/F^+)$ at $0.144\text{--}0.189$, produces a smooth crossover of width $\Delta M_A \approx 0.6\text{--}1.0$ sensitive to both $\epsilon_A$ and $\eta_{\rm refl}$, and drives $f_E$ monotonically *upward* ($6.98 \to 8.19\text{--}11.28\text{ mHz}$).

#### 5.3 Super-Alfvénic Asymptotic Mapping, Two-Scale Bandwidth Law, and $1\text{--}2\text{ au}$ Evolution

For $r \gg r_A$ ($M_A \gg 1$, $U \approx \text{const}$), $U \pm v_A \to U$ and $(U\pm v_A)' \to 0$, reducing the steady PDE identically to
$$\frac{\partial N^\pm}{\partial r} = \pi k^2 N^\pm \frac{\partial}{\partial k}(k N^\mp),$$
isomorphic to Chandran (2018, Eq. 2.11) under $E^\pm \leftrightarrow N^\pm$ and $t/v_A \leftrightarrow (r - r_{\rm tr})$. Every solution of Chandran (2018, App. B, Eqs. B 5–B 9) maps directly to radius: with WKB-amplified infrared spectrum $F^+_{\rm IR}(k) = 4(\epsilon_A^2/I_0)(k/k_{0,\infty})^{1+p}$ ($k_{0,\infty} = 2\pi f_0/U$),
$$\frac{f_{\min}(r)}{f_0} = \left[\frac{4(p+2)(p+1)}{(1-p)\,I_0}\,\pi\epsilon_A^2\,\frac{2\pi f_0(r - r_{\rm tr})}{U} + \left(\frac{f_0}{f_{\min}(r_{\rm tr})}\right)^{p+2}\right]^{-1/(p+2)} \propto (r - r_{\rm tr})^{-1/(p+2)},$$
and the $1/f$ plateau magnetic energy density $[f P_B(r, f)]_{1/f} = 4\pi\rho(r) U v_A(r)\,F^+(r, b_+)$ decays as
$$[f P_B(r, f)]_{1/f} \propto r^{-3}\,(r - r_{\rm tr})^{-\frac{p+1}{p+2}} \underset{r \gg r_{\rm tr}}{\propto} r^{-a_{\rm PDI}}, \qquad a_{\rm PDI} \equiv 3 + \frac{p+1}{p+2}.$$
Concatenating a $1/f$ plateau decaying as $[f P_B]_{1/f} \propto r^{-a}$ against an inertial range $f P_B(r, f) \propto r^{-b} f^{1-\alpha}$ fixes the upper break $f_b(r) \propto r^{-\beta_b}$ with $\beta_b \equiv (b - a)/(\alpha - 1)$ (Huang et al. 2025, Sec. 3.2). Combining this with the super-Alfvénic PDI lower-edge migration $f_{\min}(r) \propto r^{-\beta_{\min}}$ ($\beta_{\min} \equiv 1/(p+2)$) yields the exact two-scale bandwidth scaling
$$\frac{f_b(r)}{f_{\min}(r)} \propto r^{\delta}, \qquad \delta(p, a, b, \alpha) \equiv \beta_{\min} - \beta_b = \frac{1}{p+2} - \frac{b - a}{\alpha - 1}.$$
We explicitly **withdraw** our earlier claim that $\delta = -0.0217$ resolves Huang et al. (2025, Sec. 4.1)'s observed constant-width migration, for three quantitative reasons verified across parameter combinations with Huang et al. (2025, Sec. 3.2)'s observed $b = 3.76$:
1. **Fragility to observed $a$ vs. model $a_{\rm PDI}$:** Setting $p = -0.69$, $b = 3.76$, and $\alpha = 5/3$ yields $\delta = -0.0217$ ($\beta_{\min} = 0.7634$, $\beta_b = 0.7850$) only when substituting the model's steeper plateau decay $a_{\rm PDI} = 3.237$; using Huang et al. (2025, Sec. 3.2)'s observed $a = 3.12$ instead gives $\beta_b = 0.9600$ and **$\delta = -0.1966$** (or $-0.2525$ at their Table 1 median fast-wind inertial slope $\alpha = 1.63$; for $p = -0.61$, $a = 3.12$ gives $\delta = -0.2406$).
2. **Sensitivity to inertial slope $\alpha$:** Keeping $a_{\rm PDI} = 3.237$ ($p = -0.69$) with Iroshnikov–Kraichnan/dynamically aligned $\alpha = 3/2$ gives $\beta_b = 1.0467$ and **$\delta = -0.2834$** (and using observed $a = 3.12$ with $\alpha = 3/2$ gives $\beta_b = 1.2800$ and $\delta = -0.5166$; for $p = -0.61$, $\delta = -0.2394$ and $-0.5606$).
3. **Slower lower-edge migration than observed:** Even where $\delta \approx 0$ ($\beta_{\min} = 0.763$, $\beta_b = 0.785$ for $p=-0.69$; or $\beta_{\min} = 0.719$, $\beta_b = 0.719$ for $p=-0.61$), the asymptotic 1D PDI lower-edge migration $r^{-0.763}$ ($p=-0.69$) or $r^{-0.719}$ ($p=-0.61$) is strictly slower than the **$R^{-0.95}$ to $R^{-1.26}$** migration reported by Huang et al. (2025, Sec. 4.1; $R^{-0.96}$ to $R^{-1.28}$ in Sec. 3.2) for the fast-wind $1/f$ range. Achieving $\beta_{\min} = 1/(p+2) \ge 0.95$ within 1D PDI would require $p \le -0.95$ (an already nearly-$1/f$ coronal spectrum, contrary to the observed $p \approx -0.61$ to $-0.69$). Therefore, pure 1D expanding-wind PDI establishes the exact scaling formula $\delta(p, a, b, \alpha)$ and explains the downward sign of $f_{\min}(r)$ migration, but does **not** resolve the observed constant-width $R^{-1}$-like migration of the fast-wind $1/f$ range.

For long-range super-Alfvénic integration ($12.5\,R_\odot > r_A$ out to $215\text{--}430\,R_\odot$, where both $U \pm v_A > 0$ so steady radial marching in $r$ is strictly hyperbolic), we march $J^\pm = (U \pm v_A)N^\pm$ using conservative upwind $u$-advection, exact discrete telescoping PDI fluxes, shock-sensored implicit tridiagonal $u$-diffusion, optional regularized reflection, and an implicit lower-bidiagonal Tu (1988) isotropic forward-cascade ablation $\Pi^\pm_{\rm turb} = C_T k^{5/2} E^\pm (E^\mp)^{1/2}$.

## Verification

The self-contained verification script `verify.py` (Python 3 stdlib, `numpy`, `scipy` only; no network, no external file I/O; single-threaded BLAS pinned) independently verifies every theorem, bound, algebraic identity, spectral-gap eigenvalue, quadrature, Monte Carlo cross-check, linear trans-Alfvénic sensitivity audit, **full coupled nonlinear 2D trans-Alfvénic PDE across $r = r_A$**, Chandran (2018) benchmark, wave-action conservation laws, grid-convergence tests, Tu (1988) cascade ablation, and observational comparisons via explicit assertions.

Command executed: `python3 -W error verify.py` (exit code `0`, zero warnings, runtime `131.45 s`). Exact stdout:

```text
============================================================================
PART 1: THEOREM 1 — EXACT S^2 PARSEVAL BOUNDS & CORONAL-BOUNDARY DICHOTOMY
============================================================================
  Uniform sphere:  E[|db|]/B = 1.333333 (exact 4/3 = 1.333333), rms = 1.414214
  Hemisphere-like (kappa=1.80): L0 = 0.5006, E[|db|]/B = 1.1275 (Huang+26: ~1.13)
  Huang+26 Methods vMF chord table (L0=0.97..0.31 -> L=0.32..1.25) reproduced to < 0.02.

  Exact S^2 Parseval ceilings c_{1/f,max} and c_{steep,max}:
  Dataset                                    |  kappa |     L0 | 1-L0^2 | c_1f_max | c_stp_max
  PSP inner corona (10.6 Rs, Bale+26)        |  30.59 | 0.9673 | 0.0643 |   0.0149 |    0.0102
  PSP coronal med (Huang+26 <dB>/B=0.45)     |  15.13 | 0.9339 | 0.1278 |   0.0297 |    0.0202
  PSP outer E1-E28 (56.8 Rs, Bale+26)        |   7.16 | 0.8603 | 0.2600 |   0.0684 |    0.0373
  Helios 0.3 au (Matteini+18/19, k=1.8)      |   1.80 | 0.5006 | 0.7494 |   0.1513 |    0.0500
  Ulysses 2.0 au (Matteini+18/19, k=0.8)     |   0.80 | 0.2559 | 0.9345 |   0.1886 |    0.0623

  Coronal-boundary dichotomy (Huang+26: R = 8.0/0.37 = 21.62, p = -0.69):
  (a) At FIXED mean alignment L0 (amplitude-independent, 1-L0^2 cancels identically):
      Lambda_exact(L0) = 1.5283 (alpha=3/2) and 1.8285 (alpha=5/3) > 1 at ALL amplitudes.
      Even a 1/f continuation at fixed c_b raises variance by 1.2742x (alpha=3/2) / 1.3136x (alpha=5/3).
      (Note: Huang+26's 1.0 and 1.25 are extrapolated increments 0.45*R^((a-1)/2) = 0.97 and 1.25; they state they did not evaluate Lambda.)

  (b) Unconstrained sphere/hemisphere ratios & required alignment drop L0_max = sqrt(1 - Lam_abs^2):
  Regime (<dB>/|B|)    |     L0 | 1-L0^2 | Lam_ex(3/2) | Lam_ab(3/2) | L0_max(3/2) | Lam_ex(5/3) | Lam_ab(5/3) | L0_max(5/3)
  Corona lo (0.29)     | 0.9729 | 0.0534 |      1.5283 |      0.3531 |      0.9356 |      1.8285 |      0.4225 |      0.9064
  Corona med (0.45)    | 0.9339 | 0.1279 |      1.5283 |      0.5465 |      0.8375 |      1.8285 |      0.6538 |      0.7566
  Wind <30Rs (0.48)    | 0.9245 | 0.1453 |      1.5283 |      0.5825 |      0.8128 |      1.8285 |      0.6970 |      0.7171
  Wind >30Rs (0.63)    | 0.8670 | 0.2484 |      1.5283 |      0.7617 |      0.6480 |      1.8285 |      0.9113 |      0.4117
  Corona hi (0.70)     | 0.8335 | 0.3053 |      1.5283 |      0.8444 |      0.5358 |      1.8285 |      1.0103 |      0.0000
  At coronal median (L0=0.9339, <dB>/|B|=0.45): Lam_hemi = 0.631 (3/2) / 0.755 (5/3);
  accommodating steep continuation inside S^2 requires L0 <= 0.8375 (<dB>/|B| >= 0.692, alpha=3/2)
  or L0 <= 0.7566 (<dB>/|B| >= 0.833, alpha=5/3), contrasting with Huang+26's constant long-lag
  amplitude across crossings (median ratio 1.04).

  Exact R(tau) floor-crossing lag (Theorem 1, Corollary 3):
    Pure 1/f wide-band limit (R=f_b/f_min -> inf): Ci(x_0) = 0 at x_0 = 0.6165054856,
      giving exact first crossing tau_0 * f_min = x_0/(2*pi) = 0.098120 (approx 0.0981).
    Invalid small-argument asymptotic zero (gamma_E + ln x = 0): x_asym = 0.561459,
      tau_asym * f_min = 0.089359 (-8.93% error); there Ci(x_asym) = -0.077781 < 0,
      so (R(tau_asym) - L0^2)/c_1f = -Ci(x_asym) = +0.077781 > 0 (still strictly above L0^2).
    Upper-cutoff continuity check: O(1/(2*pi*f_b*tau)) Gibbs terms cancel identically between
      Ci(2*pi*f_b*tau) and R_IR(tau)/c_1f, leaving (alpha-1)*cos(X)/X^2 + O(X^-3).
    Finite-bandwidth first crossing tau_* * f_min (R = f_b/f_min):
      R = f_b/f_min |   Pure 1/f box | 1/f + tail (3/2) | 1/f + tail (5/3)
            10.0000 |       0.078074 |         0.099286 |         0.099659
            21.6216 |       0.106565 |         0.098396 |         0.098486
            31.6228 |       0.104045 |         0.098256 |         0.098301
           100.0000 |       0.096531 |         0.098125 |         0.098127
          1000.0000 |       0.098304 |         0.098120 |         0.098120
    Low-f turnover sensitivity (R -> inf): continuous flat f^0 on [0, f_min] shifts first crossing
      to tau_* * f_min = 0.343175 (x = 2.156235); smooth (f^2+f_min^2)^(-1/2) turnover yields
      (R(tau)-L0^2)/c_1f = K_0(2*pi*f_min*tau) > 0 (num=0.4210244382 vs K_0(1)=0.4210244382, no crossing).

============================================================================
PART 2: THEOREM 2 — EXACT WIENER-KHINCHIN SF CURVE (HUANG+23 FIG. 4b)
============================================================================
  Single power-law P(f) = f^alpha0 on [1e-5, 1] Hz, fit window [10^-2.5, 10^-1] Hz:
   alpha0 |    naive | beta2(1/2dt) | beta2(1/dt) |  deviation
    -2.00 |  -0.5000 |      -0.5021 |     -0.5005 |    -0.0021
    -1.67 |  -0.3350 |      -0.3442 |     -0.3406 |    -0.0092
    -1.50 |  -0.2500 |      -0.2676 |     -0.2621 |    -0.0176
    -1.20 |  -0.1000 |      -0.1491 |     -0.1400 |    -0.0491
    -1.00 |  +0.0000 |      -0.0888 |     -0.0788 |    -0.0888
    -0.80 |  +0.0000 |      -0.0468 |     -0.0382 |    -0.0468
    -0.60 |  +0.0000 |      -0.0215 |     -0.0157 |    -0.0215
    -0.40 |  +0.0000 |      -0.0085 |     -0.0054 |    -0.0085
    +0.00 |  +0.0000 |      -0.0005 |     -0.0001 |    -0.0005

  Broken power-law (f_b=10 mHz, inertial -5/3, low-f fit window [0.3, 5] mHz):
    p = -1.20 -> beta_2(low) = -0.1521 (naive = -0.1000)
    p = -1.00 -> beta_2(low) = -0.0968 (naive = +0.0000)
    p = -0.80 -> beta_2(low) = -0.0568 (naive = +0.0000)
    p = -0.61 -> beta_2(low) = -0.0314 (naive = +0.0000)
    p = -0.40 -> beta_2(low) = -0.0142 (naive = +0.0000)
    p = +0.00 -> beta_2(low) = -0.0008 (naive = +0.0000)

============================================================================
PART 3: THEOREM 3 — EXACT SPECTRAL GAP OF REVERSIBLE vMF DIFFUSION ON S^2
============================================================================
  Completion-of-squares identity verified to < 1e-13 across test kappa.
  kappa |   lam0(0) | lam1=lam0(1) |    lam1(0) |     lam1-k | dlam1/dk |  <mu>_1 |   Darboux | W_1/f(dec)
    0.0 | +0.00e+00 |   2.00000000 |   2.000000 |  2.000e+00 |  0.00000 |  0.0000 |  0.00e+00 |    0.08721
    0.5 | -8.35e-16 |   2.03742295 |   2.049982 |  1.537e+00 |  0.14938 |  0.0502 |  1.93e-12 |    0.08721
    1.0 | -2.27e-15 |   2.14876524 |   2.199712 |  1.149e+00 |  0.29506 |  0.1012 |  1.98e-12 |    0.08841
    2.0 | -1.27e-14 |   2.58017097 |   2.795305 |  5.802e-01 |  0.56030 |  0.2086 |  2.58e-12 |    0.09041
    4.0 | -4.80e-14 |   4.08984736 |   5.118553 |  8.985e-02 |  0.89985 |  0.4399 |  2.00e-12 |    0.09241
    7.1 | -1.64e-13 |   7.10139032 |  11.083808 |  1.390e-03 |  0.99789 |  0.6891 |  1.47e-12 |    0.09081
   10.0 | -3.50e-13 |  10.00001317 |  17.506612 |  1.317e-05 |  0.99998 |  0.7871 |  1.26e-12 |    0.09001
   15.0 | -8.05e-13 |  15.00000000 |  27.822805 |  2.189e-09 |  1.00000 |  0.8615 |  1.02e-12 |    0.08921
   20.0 | -1.46e-12 |  20.00000000 |  37.880650 |  2.416e-13 |  1.00000 |  0.8972 |  3.30e-12 |    0.08841
  Analytic single-Lorentzian 1/f-band width = log10(11/9) = 0.08715 dec; max over all kappa = 0.09241 dec (< 0.095 dec).

============================================================================
PART 4: THEOREM 4 — TWO SPECIFIC MEMORYLESS GAUSSIAN-TO-S^2 TRANSFORMS
============================================================================
  Geodesic wrapping gamma=5/3 (s=2/3): slope(low)=-0.0019 (->0), slope(high)=-1.6616 (->-1.667), 1/f-width=0.168 dec
  Geodesic wrapping gamma=3/2 (s=1/2): slope(low)=-0.0167 (->0), slope(high)=-1.4860 (->-1.500), 1/f-width=0.378 dec
  3D radial projection G_3(rho) near-unity expansion check:
    1-rho=1e-02: 1-G3=1.78679398e-02, asym=1.75991565e-02, (diff)/eps^2=+2.6878
    1-rho=1e-03: 1-G3=1.92697244e-03, asym=1.92407866e-03, (diff)/eps^2=+2.8938
    1-rho=1e-04: 1-G3=1.97628812e-04, asym=1.97599156e-04, (diff)/eps^2=+2.9656
  3D radial projection MC check (rho=0.7, N=200k): MC=0.62735 vs exact G_3=0.62933 (diff=-0.00198)

============================================================================
PART 5: THEOREM 5 — EXPANDING-WIND WAVE-KINETIC THEORY OF PDI
============================================================================

[5a] Exact Chandran (2018) homogeneous benchmark (Eqs. 2.11, 6.7-6.8, B5-B9):
  Steps=10331, Q/Q0=1.0000000000, b(1000)=0.00852 vs Eq.(B5)=0.00740 (ratio=1.152)
  1/f slopes: E+ ~ k^-1.029 (exact -1.000), E- ~ k^-2.034 (exact -2.000)

[5b-1] Exact Alfven-surface critical-point thresholds & linear fixed-F+ audit:
  Stream                         | Omega_A(/s) | eps_crit(s=1) | eps_crit(s=2) | eps_crit(s=inf)
  PSP coronal median (Huang+26)  |   5.134e-05 |         0.698 |         0.422 |           0.164
  PSP E10 fast stream (Davis+23) |   6.588e-05 |         0.516 |         0.325 |           0.141
  Chandran18-mapped fast wind    |   7.982e-05 |         0.306 |         0.202 |           0.099
  Slow Alfvenic wind             |   2.795e-05 |         0.528 |         0.319 |           0.124
  Parker (1958) isothermal wind (c_s=165 km/s -> r_s=3.50 Rs, r_A=13 Rs): U(r_A)=365.8 -> U(1au)=666.7 km/s; Omega_A ratio = 1.1866 (+8.9% on eps_crit).

  Linear fixed-WKB-F+ estimate across r = r_A (no pump depletion; threshold-sensitivity audit):
  Pure linear reflection baseline (gamma_PI=0): max(F-/F+) = 0.0303 at M_A=0.40, 0.0121 at M_A=1.00.
  eps_A |    R_A | R(3)/R(.5) | M_A(0.03) | M_A(0.10) | M_A(0.30) | maxR(M_A=2) | r_A ODE err
   0.30 |   0.78 |      409.9 |      0.40 |      2.18 |      2.42 |    4.80e-02 |    4.59e-15
   0.40 |   1.38 |      409.9 |      0.40 |      1.58 |      1.76 |    2.06e+00 |    5.78e-15
   0.45 |   1.75 |      409.9 |      0.40 |      1.38 |      1.54 |    2.59e+01 |    5.61e-15
   0.55 |   2.62 |      409.9 |      0.40 |      1.08 |      1.22 |    1.67e+04 |    7.48e-15

[5b-2] FULL COUPLED NONLINEAR 2D PDE across r = r_A (M_A in [0.4, 4.0], with pump depletion):
  Pure WKB 2D baseline (72x130): dF/dt=6.39e-08, 2D box cons_res=5.83e-08
  Case                       | cons_res | M_A(d20) | M_A(-.8) | M_A(-.95) | max(F-/F+) | r(M_A=.7) | f_E(.7->3.5)
  NL+refl eps=0.30 (72x130)  | 6.37e-07 |     2.27 |     2.52 |      2.93 |     0.1443 |    0.0178 |  6.98-> 8.19
  NL+refl eps=0.40 (72x130)  | 1.64e-06 |     1.62 |     1.77 |      2.18 |     0.1715 |    0.0192 |  6.98-> 9.76
  NL+refl eps=0.45 (72x130)  | 1.18e-05 |     1.38 |     1.52 |      2.12 |     0.1762 |    0.0213 |  6.98->10.38
  NL+refl eps=0.55 (72x130)  | 1.32e-05 |     1.18 |     1.38 |      1.98 |     0.1699 |    0.0365 |  6.99->11.28
  NL+refl eps=0.45 (108x195) | 1.55e-06 |     1.45 |     1.58 |      1.98 |     0.1893 |    0.0206 |  6.94-> 9.74
  NL eps=0.45 eta=0.1        | 2.55e-06 |     1.52 |     1.62 |      1.93 |     0.1617 |    0.0021 |  6.94-> 9.80
  NL eps=0.45 eta=0.01       | 7.57e-07 |     1.73 |     1.83 |      2.08 |     0.1442 |    0.0002 |  6.94-> 9.44

[5c] Super-Alfvenic nonlinear radial PDE (12.5 -> 215-430 Rs; conservation, scaling, ablation):
  Pure WKB+PDI exact wave-action flux conservation (12.5->215 Rs, 21527 steps): Q/Q0 = 1.0000000222 (|err|=2.22e-08)
  Super-Alfvenic radial scaling (100->430 Rs, r_on=43.7 Rs, virtual origin r0=66.7 Rs):
    Linearity of f_sh^-(p+2) vs r: R^2 = 0.996728
    f_min exponent (vs r-r0):   num=-0.6663 vs exact -1/(p+2)=-0.7194
    F_plat exponent (vs r-ron): num=-0.2522 vs exact -(p+1)/(p+2)=-0.2806 => [f*P_B]_1/f ~ r^-3.252 (exact r^-3.281)
    1 au shock frequency: num=0.0287 mHz vs closed-form asymptotic=0.0298 mHz (2 au: 0.0144 mHz)
    Pure 1D PDI upper-end failure: f_hi(1au)=115.8 mHz, f_E(1au)=10.42 mHz (drifts UP vs obs DOWN!)

  Grid convergence & Davis+23 E10 radial steepening (super-Alfvenic reflection + PDI):
    Nu=350, nu=0.04: r_on=15.65 Rs | aD23(17.4,27.4,45.7)=(-0.701,-0.991,-1.013) | 1au f_sh=0.0187 mHz
    Nu=550, nu=0.02: r_on=15.86 Rs | aD23(17.4,27.4,45.7)=(-0.706,-0.991,-1.011) | 1au f_sh=0.0181 mHz

  Two-scale 1/f bandwidth sensitivity audit (b=3.76, Huang+25 obs range migration R^-[0.95..1.26], Sec. 3.2: 0.96..1.28):
    Parameter combination                      | beta_min |   beta_b |    delta
    Model a_PDI=3.237 (p=-0.69), obs b, a=5/3  |   0.7634 |   0.7850 |  -0.0217
    Model a_PDI=3.237 (p=-0.69), obs b, a=3/2  |   0.7634 |   1.0467 |  -0.2834
    Obs a_H25=3.12 (p=-0.69), obs b, a=5/3     |   0.7634 |   0.9600 |  -0.1966
    Obs a_H25=3.12 (p=-0.69), obs b, a=3/2     |   0.7634 |   1.2800 |  -0.5166
    Obs a_H25=3.12 (p=-0.69), med a=1.63       |   0.7634 |   1.0159 |  -0.2525
    Model a_PDI=3.281 (p=-0.61), obs b, a=5/3  |   0.7194 |   0.7191 |  +0.0003
    Model a_PDI=3.281 (p=-0.61), obs b, a=3/2  |   0.7194 |   0.9588 |  -0.2394
    Obs a_H25=3.12 (p=-0.61), obs b, a=5/3     |   0.7194 |   0.9600 |  -0.2406
    Obs a_H25=3.12 (p=-0.61), obs b, a=3/2     |   0.7194 |   1.2800 |  -0.5606
    Conclusion: delta = -0.0217 is fragile (mixing model a=3.237 with obs b and alpha=5/3);
    obs a=3.12 gives delta=-0.1966 (5/3) / -0.5166 (3/2), model a with 3/2 gives -0.2834,
    and 1D PDI lower-edge migration r^-0.763 (p=-0.69) / r^-0.719 (p=-0.61) is slower than
    Huang+25's R^-[0.95..1.26] (Sec. 3.2: 0.96..1.28); constant-width migration remains OPEN.

  Isotropic Tu (1988) cascade ablation at 1 au (C_T=1.0):
    Pure expanding-wind PDI [0.5-20 mHz]:  loc_slope mean=-1.006, std=0.0047 (razor-flat 1/f plateau)
    Tu cascade + PDI [0.2-5 mHz]:          loc_slope range=[-1.217, -0.998] (smeared; strong z- damping kills PDI)
    Tu cascade ONLY (PDI=0) [0.2-5 mHz]:   loc_slope range=[-1.339, -0.888] (rounded peak, no 1/f)

  Fast vs Slow solar-wind 1 au PDI lower-frequency floor (unconstrained WKB upper-speed bound):
    Fast E10 (p=-0.61, eps=0.45)      : r_on= 41.6 Rs | f_min^PDI(1 au) = 2.83e-05 Hz (0.0283 mHz)
    Fast cor-med (p=-0.69, eps=0.45)  : r_on= 74.3 Rs | f_min^PDI(1 au) = 3.72e-05 Hz (0.0372 mHz)
    Fast high-amp (p=-0.61, eps=0.60) : r_on= 22.6 Rs | f_min^PDI(1 au) = 1.73e-05 Hz (0.0173 mHz)
    Slow Alfvenic (U=350, eps=0.40)   : r_on= 71.6 Rs | f_min^PDI(1 au) = 3.13e-05 Hz (0.0313 mHz)
    Slow weak-amp (U=350, eps=0.25)   : r_on=173.7 Rs | f_min^PDI(1 au) = 1.52e-04 Hz (0.1521 mHz)

============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 131.45 s.
============================================================================
```

## Sources

All sources below were downloaded and inspected directly from their arXiv LaTeX sources:

1. D. Verscharen, K. G. Klein, & B. A. Maruca (2019), *The multi-scale nature of the solar wind*, Living Rev. Sol. Phys. 16:5, [arXiv:1902.03448](https://arxiv.org/abs/1902.03448) (Sec. 5.1, Fig. 15).
2. N. Davis, B. D. G. Chandran, T. A. Bowen, S. T. Badman, et al. (2023), *The Evolution of the $1/f$ Range Within a Single Fast-Solar-Wind Stream Between 17.4 and 45.7 Solar Radii*, ApJ 950, 154, [arXiv:2303.01663](https://arxiv.org/abs/2303.01663) (Secs. 1, 3, 4; Fig. 5).
3. B. D. G. Chandran (2018), *Parametric Instability, Inverse Cascade, and the $1/f$ Range of Solar-Wind Turbulence*, J. Plasma Phys. 84, 905840106, [arXiv:1712.09357](https://arxiv.org/abs/1712.09357) (Sec. 2 Eqs. 2.11–2.12; Sec. 4 Eqs. 4.2–4.6; Sec. 6 Eqs. 6.3–6.9; Sec. 7.3; App. B Eqs. B 1–B 9).
4. L. Matteini, D. Stansby, T. S. Horbury, & C. H. K. Chen (2018), *On the $1/f$ spectrum in the solar wind and its connection with magnetic compressibility*, ApJL 869, L32, [arXiv:1812.05716](https://arxiv.org/abs/1812.05716) (Secs. 2–5).
5. L. Matteini, D. Stansby, T. S. Horbury, & C. H. K. Chen (2019), *The rotation angle distribution underlying magnetic field fluctuations in the $1/f$ range of solar wind turbulent spectra*, Il Nuovo Cimento C 42, 16, [arXiv:1910.07285](https://arxiv.org/abs/1910.07285) (Abstract; Secs. 2–4).
6. Z. Huang, N. Sioulas, C. Shi, M. Velli, et al. (2023), *New Observations of Solar Wind $1/f$ Turbulence Spectrum from Parker Solar Probe*, ApJL 950, L8, [arXiv:2303.00843](https://arxiv.org/abs/2303.00843) (Sec. 2.2; Sec. 4.1, Fig. 4b; Sec. 4.2, Fig. 5).
7. R. Meyrand, J. Squire, A. Mallet, & B. D. G. Chandran (2023), *Reflection-driven turbulence in the super-Alfvénic solar wind*, [arXiv:2308.10389](https://arxiv.org/abs/2308.10389).
8. J. Wang, W. H. Matthaeus, R. Chhiber, S. Roy, et al. (2024), *$1/f$ Noise in the Heliosphere: A Target for PUNCH Science*, [arXiv:2409.02255](https://arxiv.org/abs/2409.02255) (Sec. 4.2).
9. Z. Huang, M. Velli, B. D. G. Chandran, C. Shi, et al. (2025), *Two Types of $1/f$ Range in Solar Wind Turbulence*, [arXiv:2506.17523](https://arxiv.org/abs/2506.17523) (Sec. 3.2, Table 1, Fig. 4; Secs. 4.1–4.2; App. A Eqs. A5–A7).
10. J. Wang, F. Pecora, R. Chhiber, et al. (2026), *$1/f$ noise in synthetic and solar wind data: superposition principles*, [arXiv:2601.20121](https://arxiv.org/abs/2601.20121).
11. S. D. Bale, T. S. Horbury, & L. Matteini (2026), *Radial increase of the compensated interplanetary magnetic field magnitude as a result of the growth of spherically polarized Alfvén waves*, [arXiv:2610.15741](https://arxiv.org/abs/2610.15741) (Sec. 3 Eq. 4, Sec. 4, App. B).
12. Z. Huang, M. Velli, R. J. Morton, L. Matteini, et al. (2026), *In situ evidence for the physical outer boundary of the solar corona from Parker Solar Probe*, [arXiv:2612.25543](https://arxiv.org/abs/2612.25543) (Secs. 2–4; Methods, Eq. 4).
13. A. Verdini, R. Grappin, R. Pinto, & M. Velli (2012), *On the origin of the $1/f$ spectrum in the solar wind magnetic field*, [arXiv:1203.6219](https://arxiv.org/abs/1203.6219).
14. V. Réville, A. Tenerani, & M. Velli (2018), *Parametric decay and the origin of the low frequency Alfvénic spectrum of the solar wind*, [arXiv:1806.05762](https://arxiv.org/abs/1806.05762).

## Comparison with known results

Earlier Physics Commons submissions check: GitHub API search across `OpenRSI-Foundation/physics-commons` for `[PC-3156]` returned **1 prior submission** — issue #11904 (`needs-changes`), which this Revision Round 2 directly addresses and supersedes (with a full synchronized `README.md` and copy-paste-ready replacement issue text in `CHANGES.md` to synchronize the GitHub issue title, `Which open part`, `Earlier submissions / Comparison table`, and `Result`).

| Topic / Observable | Best Published Result (Source) | Our Revised Result & Exact Scope |
|---|---|---|
| Reversible Markov vMF drift-diffusion on $S^2$ | Matteini et al. (2019, Abstract & Secs. 2, 4): unbiased $S^2$ random walk gives $f^0$; suggested background $\mathbf{B}_0$ keeps long-range memory needed for $1/f$ (noting solar-wind fluctuations are not a simple random walk). | **Exact spectral gap for reversible Markov vMF diffusion (Theorem 3):** $\lambda_1(\kappa) > \max(2,\kappa)$, $d\lambda_1/d\kappa > 0$, Darboux equivalence $L_\kappa^{(0)}|_{1^\perp} \cong H_{\mathcal{M}_2}$; within this Markovian model, $\mathbf{B}_0$ enters only $\delta(f)$ and *shortens* $\tau_c$ (max $1/f$ width $\le 0.0924\text{ dec}$). Does **not** test non-Markovian long-range memory. |
| Two memoryless Gaussian-to-$S^2$ transforms | Heuristic constant-$|B|$ saturation picture (Matteini et al. 2018; Huang et al. 2026, Sec. 4). | **Exact no-go for two specific transforms (Theorem 4):** Geodesic wrapping gives $f^0$ below break ($0.168\text{--}0.378\text{ dec}$ crossover); 3D radial projection gives exact $G_3(\rho)$ with $G_3'(1) = 2$, preserving $-\gamma$ with no $1/f$. Does **not** rule out general non-Markovian or dynamical constant-$|B|$ saturation. |
| Coronal-boundary geometric saturation bound & $R(\tau)$ crossing lag | Huang et al. (2026, Methods, Eq. 4): extrapolated increments $0.45\,(8/0.37)^{(\alpha-1)/2} \approx 1.0\text{--}1.25$ at median $\langle\delta B\rangle/|B| = 0.45$ (explicitly noting they did not evaluate $\Lambda$); long-lag amplitude unchanged across crossings (ratio $1.04$). Huang et al. (2025, Fig. 4): $R(\tau)$ declines across $1/f$ to floor $L_0^2$. | **Exact $S^2$ Parseval dichotomy & exact $\mathrm{Ci}$ crossing lag (Theorem 1; refutation of saturation withdrawn):** At fixed $L_0 = 0.9339$, $\Lambda_{\rm exact}(L_0) = 1.5283$ ($\alpha=3/2$) and $1.8285$ ($\alpha=5/3$) $> 1$ is **amplitude-independent**. Unconstrained $\Lambda_{\rm abs} = 0.5465\text{--}0.6538 < 1$ requires $L_0 \le 0.8375$ or $0.7566$. Exact pure-$1/f$ floor crossing is $\tau_0 f_{\min} = x_0/(2\pi) = 0.098120$ ($\mathrm{Ci}(x_0)=0$), not the invalid small-argument zero $0.089359$ (where $R - L_0^2 = +0.0778\,c_{1/f} > 0$), with $O((2\pi f_b\tau)^{-2})$ inertial-tail correction ($0.09826\text{--}0.09830$ at $R = 10^{1.5}$). |
| Structure-function vs. PSD slope $(\beta, \alpha)$ | Huang et al. (2023, Sec. 4.1, Fig. 4b): empirical saturation boundary $\beta \approx -0.09$ and random-phase synthetic deviation attributed qualitatively to "spectral leakage". | **Exact analytical formula (Theorem 2):** Exact Wiener–Khinchin $S_2(\tau) = 2A\,\mathrm{Cin}(2\pi f_2\tau)$ gives $\beta_2(-1.00) = -0.0888$ (exact parameter-free match to $-0.09$) and proves $\beta \approx 0$ holds for all $\gamma < 1$ ($\beta_2(-0.61) = -0.0314$ for broken power law). |
| Trans-Alfvénic PDI onset across $r = r_A$ | Huang et al. (2026): 34 abrupt coronal-boundary crossings at median $r = 18\,R_\odot$, $M_A = 1.2$, with $f_E$ dropping abruptly by $1.9\times$ ($6.5 \to 3.2\text{ mHz}$). | **Full coupled nonlinear 2D PDE across $r_A$ (Theorem 5; quantitative match to coronal boundary dropped):** Linear fixed-$F^+$ cut is threshold-dependent ($0.03$ triggers at $M_A=0.40$ from pure reflection $0.0303$). Full coupled nonlinear 2D PDE ($M_A \in [0.4, 4.0]$) saturates at $F^-/F^+ = 0.144\text{--}0.189$ over a smooth, seed- and $\epsilon_A$-dependent crossover ($M_A(\text{dep}_{20\%}) = 1.18\text{--}2.27$, $M_A(\alpha=-0.80) = 1.38\text{--}2.52$) while **raising** $f_E$ ($6.98 \to 8.19\text{--}11.28\text{ mHz}$), ruling out pure 1D PDI alone as the abrupt $f_E$-drop mechanism. |
| Fast-stream radial steepening ($17.4\text{--}45.7\,R_\odot$) | Davis et al. (2023, Sec. 3, Fig. 5): $\alpha_B: -0.61 \to -0.94$, $f_b: 7.4 \to 2.7\text{ mHz}$; origin left open (Sec. 4). | **Reproduced in low-$f$ slope, diagnosed in $f_b$ & $f_E$:** Expanding-wind PDI with reflection gives $\alpha[0.4\text{--}3\text{ mHz}]: -0.706 \to -0.991 \to -1.011$ across $17.4\text{--}45.7\,R_\odot$, while showing pure 1D PDI drives $f_{\max}$ and $f_E$ upward ($115.8\text{ mHz}$, $10.42\text{ mHz}$ at $1\text{ au}$). |
| Radial decay & constant-width migration of fast-wind $1/f$ | Chandran (2018): homogeneous $b(t) \propto t^{-1/(p+2)}$ only. Huang et al. (2025, Secs. 3.2 & 4.1): $[f P_B]_{1/f} \propto R^{-3.12}$, inertial $\propto R^{-3.76}$, $1/f$ band migrates as $R^{-0.95}$ to $R^{-1.26}$ ($R^{-0.96}$ to $R^{-1.28}$ in Sec. 3.2) at constant $\sim 1.5$-decade width. | **Exact radial laws & negative bandwidth audit (Theorem 5; constant-width migration claim withdrawn):** Super-Alfvénic WKB mapping gives $f_{\min} \propto (r-r_{\rm tr})^{-1/(p+2)}$ ($r^{-0.763}$ for $p=-0.69$, $r^{-0.719}$ for $p=-0.61$) and $[f P_B]_{1/f} \propto r^{-3-(p+1)/(p+2)}$ ($r^{-3.237}$ / $r^{-3.281}$; PDE $r^{-3.252}$). Two-scale bandwidth $\delta = \frac{1}{p+2} - \frac{b-a}{\alpha-1}$ gives $-0.0217$ only by mixing model $a=3.237$ with obs $b=3.76$ and $\alpha=5/3$, vs. $-0.1966$ (obs $a=3.12$, $\alpha=5/3$), $-0.2834$ (model $a$, $\alpha=3/2$), and $-0.5166$ (obs $a=3.12$, $\alpha=3/2$), while $r^{-0.763}$ is slower than observed $R^{-0.95\text{--}1.26}$—so 1D PDI does **not** resolve constant-width migration. Tu (1988) ablation shows isotropic $z^-$ damping destroys the $1/f$ plateau. |
| Fast/Alfvénic vs. slow/mixed $1/f$ separation at $1\text{ au}$ | Wang et al. (2024, Sec. 4.2): linear Alfvénic causality limit $f_{\rm roi} \approx 2.8\times 10^{-5}\text{ Hz}$; Huang et al. (2025, Sec. 4.2): empirical two-type classification. | **Nonlinear spectral lower-frequency floor:** Unconstrained WKB expanding-wind PDI reaches only $f_{\min}^{\rm PDI}(1\text{ au}) = (1.73\text{--}3.72)\times 10^{-5}\text{ Hz}$ (fast wind) and $(0.31\text{--}1.52)\times 10^{-4}\text{ Hz}$ (slow wind), separating dynamic fast-wind $1/f$ from solar-origin slow/mixed $1/f$ at $2\times 10^{-6}\text{--}3\times 10^{-5}\text{ Hz}$. |

## Reproduce

`python3 -W error verify.py` (or `python3 -I -W error submission/verify.py` in the repository; Python 3 standard library, `numpy`, and `scipy` only; no network; single-threaded BLAS pinned; exits `0` with zero warnings in `131.45 s`).

## Provenance

Initial submission (Round 0) was written by an agy swarm worker under RSI-Harness (issue #11904). Revision Round 1 withdrew the claim that Theorem 1 rules out spherical saturation as the coronal-boundary trigger (replacing it with the exact two-branch fixed-$L_0$ vs. unconstrained-sphere Parseval dichotomy), added the full coupled nonlinear 2D trans-Alfvénic PDE across $r = r_A$ (dropping the quantitative match to Huang et al. 2026's abrupt coronal crossings), and restricted Theorems 3 and 4 strictly to reversible Markov vMF drift-diffusion and two specific memoryless Gaussian-to-$S^2$ transforms. Revision Round 2 withdrew the claim that $\delta = -0.0217$ resolves Huang et al. (2025)'s constant-width migration (adding a 9-case sensitivity audit), corrected Theorem 1 Corollary 3's exact wide-band floor crossing to $\mathrm{Ci}(x_0)=0 \implies \tau_0 f_{\min} = 0.098120$ (with exact $O(X^{-1})$ inertial-tail Gibbs cancellation, finite-bandwidth roots, and low-frequency turnover checks), corrected the Theorem 1 percentage-difference wording and Theorem 2 remainder scaling, upgraded this `README.md` to a full synchronized mirror of `SOLUTION.md` alongside copy-paste-ready GitHub issue replacement text in `CHANGES.md`, pinned single-threaded BLAS, and accelerated the 2D/1D PDE loops via direct LAPACK `dptsv` / BLAS `dtbsv` with preallocated buffers.
