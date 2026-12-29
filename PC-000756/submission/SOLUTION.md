## Result

Within collisionless gyrokinetic and hot-plasma Vlasov–Maxwell theory—evaluated for isotropic Maxwellian, bi-Maxwellian ($T_{\perp e}/T_{\parallel e} \in [0.7, 1.4]$), multi-component core–halo, and zero-net-current drifting core–halo–strahl near-Sun electron velocity distribution functions (VDFs; Halekas et al. 2021, `arXiv:2010.10302`) at the Parker Solar Probe (PSP) parameters of Mondal, Chen & Manzini (`arXiv:2509.17061`: $\beta_i \simeq \beta_e \simeq 0.4$, $\tau \equiv T_i/T_e \simeq 1$, Fig. 4c interval mean $f_{\rho_e}/f_{d_e} \approx 1.74$ corresponding to $\beta_e \approx 0.33\text{--}0.40$)—we establish four results that constrain free linear wave survival, quantify an **observational degeneracy** at current PSP signal-to-noise ratio ($\mathrm{SNR}_B \simeq 50$), derive **closure-conditional** finite-$k_\perp\rho_e$ magnetic susceptibilities for the electron entropy cascade, and specify the high-SNR and polarization diagnostics required to break the degeneracy. **We explicitly do not claim to rule out nonlinearly driven residual electromagnetic fluctuations or to resolve the theoretical dichotomy of PC-000756 from current PSP spectra.**

1. **Linear free-mode damping audit (freely propagating linear waves only; does not exclude nonlinearly driven fluctuations):**
   - Solving the collisionless linear adiabatic-ion gyrokinetic dispersion relation (cross-checked to $3.32\times 10^{-3}$ against the full two-species mass-ratio gyrokinetic system and to $2.05\times 10^{-4}$ against the full non-relativistic Stix hot-plasma Vlasov–Maxwell tensor as $\theta \to 90^\circ$), the isotropic KAW branch at $\beta_e = 0.4, \tau = 1$ has $-\gamma/\omega_r = 0.4825$ at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.632$), $0.6635$ at $k_\perp\rho_e = 1$, crosses critical overdamping $-\gamma/\omega_r = 1$ at $k_\perp\rho_e = 1.918$, and reaches $1.2442$ at $k_\perp\rho_e = 3$.
   - Generalizing to multi-component bi-Maxwellian and zero-net-current drifting core–halo–strahl electrons (cross-checked to $\le 2.46\times 10^{-4}$ across 12 stationary points and $\le 2.15\times 10^{-4}$ across 8 drifting points against the full Stix Vlasov–Maxwell tensor at $\theta = 89.999^\circ$), across all six stationary near-Sun equilibria at fixed total $\beta_e = 0.4, \tau = 1$—isotropic, $A_e = 0.70$, $A_e = 1.40$, core–halo $95/5$ and $90/10$ ($T_h/T_c = 6$), and anisotropic core–halo ($A_c = 0.85, A_h = 1.15$)—as well as nominal current-balanced drifting core–halo–strahl ($3\%$ strahl at $+2.5\,v_{\mathrm{th},c}$, $5\%$ halo, $92\%$ sunward-drifting core) in both $\pm k_\parallel$ directions, the Argument Principle gives **zero** linear gyrokinetic roots with $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ or $3$ ($-\gamma/\omega_r \in [0.5488, 0.6749]$ at $k_\perp\rho_e = 1$ and $[1.0463, 1.3259]$ at $k_\perp\rho_e = 3$). Under strong strahl ($4\%$ at $+3.5\,v_{\mathrm{th},c}$), the KAW branch remains heavily damped ($-\gamma/\omega_r = 0.6717/0.5081$ at $k_\perp\rho_e = 1$ and $1.3147/0.9771$ at $k_\perp\rho_e = 3$), and the lone additional fast strahl-beam mode entering $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ ($\xi_e = 6.1265 - 2.9708i$, $-\gamma/\omega_r = 0.4849$) moves back above $0.5$ by $k_\perp\rho_e = 3$ ($N = 0$) and is magnetic-dominated ($(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0223 \ll 1$, $C_\parallel = 0.0132$). Asymptotically as $k_\perp\rho_e \to \infty$ for all $(\beta_e, \tau)$, every linear gyrokinetic root approaches the electrostatic $A(\xi_e) = 0$ Landau tower with $-\gamma/\omega_r \sim \frac{2}{\pi}\ln\!\left[\frac{1+\tau}{2\tau}k_\perp\rho_e/\sqrt{\ln(k_\perp\rho_e)}\right] \to \infty$ (verified to $0.89\%$ at $k_\perp\rho_e = 100$).
   - By an algebraic AM–GM bound on the cold-electron iKAW phase speed, $\max_{k_\perp\rho_e>0}\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$, a weakly damped cold-electron iKAW window requires both $\beta_e \ll 1$ and $\tau \gg 1$; at $\tau = 1$ it is bounded above by $1/\sqrt{2} = 0.707 < 1$ for all $\beta_e$ ($0.458$ at $\beta_e = 0.4$). Under the Howes et al. (2008) local critical-balance cascade balance for *freely decaying* KAWs, the surviving linear-KAW energy flux at $\beta_e = 0.4, \tau = 1$ is $\epsilon_{\mathrm{KAW}}/\epsilon_0 = 4.43\%$ at $k_\perp\rho_e = 1$ and $6.93\times 10^{-4}$ at $k_\perp\rho_e = 3$ for $C_1^{3/2}C_2 = 2$ ($8.72\times 10^{-5}$ and $3.33\times 10^{-10}$ at fiducial $C_1^{3/2}C_2 = 6$).
   - In the full Vlasov–Maxwell system at $\beta_e = 0.4, \tau = 1$, whistlers across $\theta \in [1^\circ, 87^\circ]$ satisfy $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$ ($\le 0.0021$ for $k\rho_e \ge 2$), while first-band electron Bernstein modes lie above $f_{ce}$ ($\omega/\Omega_e = 1.24\text{--}1.71$), violate Taylor's hypothesis ($\omega/(k_\perp V_{\mathrm{rl}}) \sim 4\text{--}17$), and have $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$.
   - **Crucial scope limitation:** Strong linear collisionless damping establishes that *free, undriven* linear electromagnetic wave packets cannot survive across $k_\perp\rho_e \gtrsim 1$, but it does **not** exclude **nonlinearly driven electromagnetic fluctuations**—such as nonlinearly forced KAW-like fluctuations, driven damped modes, or intermittent electron-scale current sheets / reconnection structures fed by the cascade from larger scales (Camporeale & Burgess 2011; TenBarge & Howes 2013; Grošelj et al. 2018, 2019).

2. **Quantitative observational degeneracy at PSP $\mathrm{SNR}_B = 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$):**
   - Substituting the **linear gyrokinetic KAW magnetic-to-density ratio** $R_{B/n}^{\mathrm{lin}}(k_\perp\rho_e)$ from our own linear dispersion relation directly into the identical Mondal et al. (`arXiv:2509.17061`) PSP noise-floor model and fitting pipeline ($\mathrm{SNR}_B = 50$ at $f_{d_e}$, which reproduces Mondal et al.'s Fig. 5 benchmark: $-3.11$ vs. $-3.09$ for $n$ and $-4.67$ vs. $-4.72$ for $B$) yields a fitted magnetic spectral slope of **$-3.81$** at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 1.97]$; 2-component $\theta = 90^\circ$ SCM trace: $-3.90$), **$-3.79$** at $\beta_e = 0.33$ ($k_\perp\rho_e \in [0.57, 1.81]$; 2-component: $-3.86$), and **$-3.78$** for a 95/5 core–halo VDF ($k_\perp\rho_e \in [0.63, 2.00]$)—virtually indistinguishable from the observed 76-interval mean $\alpha_{2,B} = -3.78 \pm 0.04$.
   - In the same pipeline at $\beta_e = 0.33$ ($\mathrm{SNR}_B = 50$), the linear GK KAW ratio yields normalized $|\delta\hat{n}^2/\delta\hat{b}^2|$ at $f/f_{d_e} = [1.0, 1.74, 2.0, 3.0, 4.0]$ of **`[1.00, 1.33, 1.44, 1.82, 1.91]`** (`2.04` at $f/f_{d_e} = 4$ for the 2-component $\theta = 90^\circ$ SCM trace), squarely inside Mondal et al. Fig. 4(c)'s observed mean $\approx 2.25$ ($\pm 1\sigma$ range $[1.8, 3.0]$) and lying *between* the conditional entropy-cascade closures (`1.78`–`2.32`).
   - Consequently, **at $\mathrm{SNR}_B = 50$ over $k_\perp\rho_e \lesssim 2\text{--}3$, magnetic spectral slopes and Fig. 4(c) $|\delta\hat{n}^2/\delta\hat{b}^2|$ ratios cannot discriminate between a finite-$k_\perp\rho_e$ electron entropy cascade and nonlinearly driven fluctuations carrying linear-KAW-like magnetic-to-density ratios.** (By contrast, a cold-electron fluid iKAW $-11/3$ spectrum gives $\alpha_{2,B} = -3.38$ and Fig. 4c ratio $1.24$ at $f/f_{d_e} = 4$, which is too shallow in both observables as well as theoretically excluded by the AM–GM bound at $\tau = 1$.)

3. **Closure-conditional finite-$k_\perp\rho_e$ entropy-cascade susceptibilities and transition-zone uncertainty:**
   - From the collisionless adiabatic-ion electron-scale gyrokinetic field equations and conserved generalized free energy $W$ (valid for all $k_\perp\rho_e > 0$ when $k_\perp\rho_i \gg 1$), we derive closed-form finite-$k_\perp\rho_e$ magnetic-to-density susceptibilities $R_{B/n}(k_\perp\rho_e) = \langle|\delta\mathbf{B}/B_0|^2\rangle/\langle|\delta n_e/n_0|^2\rangle$ and their multi-component core–halo generalizations **conditional on three assumed velocity-space closures**: (i) Gibbs free-energy equipartition ($W_{\mathrm{eff}}^{-1}$), (ii) canonical-$g_e$ 2D velocity-space white-noise inversion, and (iii) phase-mixed canonical-$g_e$ inversion with velocity correlation width $\ell_v = c_v/(k_\perp\rho_e)$ across exponential, Gaussian, and Lorentzian kernels.
   - Because the $\mathrm{SNR}_B = 50$ fit samples only the **non-asymptotic transition window** $k_\perp\rho_e \in [0.63, 1.83\text{--}2.07]$ at $\beta_e = 0.40$ ($[0.57, 1.69\text{--}1.94]$ at $\beta_e = 0.33$), well outside the asymptotic $k_\perp\rho_e \gg 1$ entropy-cascade regime, **the predicted susceptibilities and slopes depend substantially on the assumed velocity-space closure**: across $k_\perp\rho_e \in [0.63, 2.00]$, the three benchmark closures differ by up to a factor of **$1.994\times$** in absolute $R_{B/n}(k)$ (peak at $k_\perp\rho_e = 1.50$; **$2.277\times$** across all seven kernel/width variants; $1.661\times$ in normalized $R(k)/R(k_{d_e})$), the canonical-$g_e$ closures even exhibit slightly positive local slopes (`+0.134`, `+0.033`) at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.63$) where the electrostatic $g_e$-cascade ansatz is extrapolated into the KAW transition, and the resulting $\mathrm{SNR}_B = 50$ fitted slopes span **$-3.59$ to $-4.01$** (`-3.70` to `-4.01` single-Maxwellian $\beta_e = 0.40$; `-3.61` to `-3.96` at $\beta_e = 0.33$; `-3.59` to `-3.95` with a $5\text{--}10\%$ halo). These predictions are therefore **conditional sensitivity envelopes**, not a parameter-free explanation; determining which velocity-space closure (if any) applies at $k_\perp\rho_e \sim 1$ requires nonlinear 3D kinetic simulations or direct electron velocity-space measurements.

4. **Quantitative degeneracy-breaking observables, asymptotic SNR thresholds, and Taylor's hypothesis:**
   - **3-axis magnetic compressibility $C_\parallel \equiv |\delta B_\parallel|^2/|\delta B_\perp|^2$ (lowest-SNR discriminant):** While the linear kinetic KAW eigenmode predicts $C_\parallel \propto (k_\perp\rho_e)^{-2} \to 0$ (`0.052` at $k_\perp\rho_e = 2$, `0.0155` at $k_\perp\rho_e = 3$), all three conditional entropy-cascade closures predict $C_\parallel = O(1)$ rising above unity (`1.23`–`3.21` at $k_\perp\rho_e = 2$, `1.08`–`2.38` at $k_\perp\rho_e = 3$, approaching $\kappa_\perp/(2 r_\parallel) \in [1, 2]$ for Maxwellian $v_\parallel$ weighting $r_\parallel = 1/2$, and remaining $0.55\text{--}2.18$ at $k_\perp\rho_e = 3$ across $r_\parallel \in [0.25, 1.0]$). Modeling 3-axis isotropic magnetometer noise ($N_\parallel = N_B/3, N_\perp = 2 N_B/3$, pure-noise limit $C_\parallel^{\mathrm{noise}} = 0.500$), the two hypotheses separate cleanly onto **opposite sides of the $0.500$ noise baseline** already at **$\mathrm{SNR}_B(f_{d_e}) \ge 200$** at $k_\perp\rho_e = 2$ (`0.083` linear KAW vs. `1.10`–`2.67` EEC closures) and **$\mathrm{SNR}_B(f_{d_e}) \ge 500\text{--}1000$** at $k_\perp\rho_e = 3$ (`0.075`/`0.047` vs. `0.88`–`1.71` / `0.96`–`1.97`). (Nonlinear $J_\parallel$ current sheets typically remain $\delta B_\perp$-dominated with $C_\parallel \ll 1$ and high kurtosis/intermittency, whereas fluid cold-electron iKAWs with $C_\parallel \to 1$ fail to steepen $B$ relative to $n$.)
   - **High-SNR asymptotic slope over $k_\perp\rho_e \ge 3$:** In the near-Sun solar wind ($T_e \sim 25\,\mathrm{eV}, \beta_e \simeq 0.4$), the Debye cutoff $k_\perp\lambda_{De} = 1$ lies at $k_\perp\rho_e = \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$, leaving a collisionless quasineutral window $k_\perp\rho_e \in [3, 90]$ in which Taylor's hypothesis improves monotonically as $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) \propto (k_\perp\rho_e)^{-2/3}$ ($0.0655 \to 0.0315 \to 0.0141 \to 0.0068$ at $k_\perp\rho_e = 1, 3, 10, 30$). Fitting only $k_\perp\rho_e \ge 3$ under an ideal broadband flat high-frequency noise floor, **closure dependence collapses** (spread shrinks from $0.40$ at $\mathrm{SNR}_B = 50$ to $0.04$ at $3\times 10^5$): all three conditional EEC closures reach within $5\%$ of $-16/3$ ($\alpha_B = -5.09$ to $-5.13 \le -5.07$) at **$\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$** ($k_\perp\rho_e \lesssim 10.7\text{--}12.1$), revised upward by $100\text{--}300\times$ from Mondal et al.'s $10^3$ estimate. By contrast, nonlinearly driven linear-KAW polarization retains its logarithmic factor $R_{B/n}^{\mathrm{lin}} \propto \ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ ($\Delta\alpha_{\mathrm{lin}} \approx -2 + 1/\ln k$) and reaches only **$-4.83$** at $\mathrm{SNR}_B = 3\times 10^5$ (**$-4.88$** at $10^6$), while fluid iKAW stays at $-3.58$.
   - **Cross-coherence $\gamma^2(\delta n_e, \delta B_\parallel)$ and velocity-space diagnostics:** Under incoherent entropy-cascade closures, $\delta n_e$ ($J_0$ moment) and $\delta B_\parallel$ ($2\tilde{v}_\perp^2 J_1/(k\tilde{v}_\perp)$ moment) sample asymptotically decorrelated radial Bessel weights, causing $\gamma^2(\delta n_e, \delta B_\parallel)$ to fall as $(k_\perp\rho_e)^{-2}$ (`0.169`–`0.232` at $k_\perp\rho_e = 2$, `0.065`–`0.085` at $k_\perp\rho_e = 3$, `0.022`–`0.036` at $k_\perp\rho_e = 5$), in contrast to $\gamma^2 = 1$ for a single coherent linear eigenmode (with the caveat that nonlinear frequency broadening also lowers coherence in strong wave turbulence). Directly resolving electron velocity-space structure at $\delta v_\perp/v_{\mathrm{th},e} \sim (k_\perp\rho_e)^{-1}$ remains necessary to distinguish nonlinear phase mixing from forced current-sheet/wave dynamics.

## Claim

partial result

## Which open part

PC-000756 asks whether, once high-SNR measurements probe $k_\perp\rho_e \gg 1$ and resolve electron velocity-space structure, (a) the true sub-electron magnetic spectrum steepens to the $-16/3$ electron-entropy-cascade law, or (b) residual weakly damped electromagnetic fluctuations (such as persistent KAW/iKAW modes) near and below $\rho_e$ genuinely sustain a shallower magnetic spectrum than observed over $k_\perp\rho_e \lesssim 3$ in Mondal et al. (`arXiv:2509.17061`).

This submission contributes a **partial theoretical and diagnostic analysis** of PC-000756, establishing four bounded results while leaving the core nonlinear and empirical dichotomy open:
1. It characterizes **free linear collisionless mode damping** across isotropic, bi-Maxwellian, core–halo, and drifting core–halo–strahl electron VDFs at PSP parameters ($\beta_e = 0.4, \tau = 1$) and asymptotically for $k_\perp\rho_e \gg 1$, ruling out *freely propagating, weakly damped* linear KAW, cold-electron iKAW, whistler, and Bernstein wave packets—while explicitly noting that linear damping does **not** exclude *nonlinearly driven* electromagnetic fluctuations (forced damped modes or electron-scale current sheets).
2. It demonstrates a **quantitative observational degeneracy** at PSP's current $\mathrm{SNR}_B \simeq 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$): plugging our own linear GK KAW magnetic-to-density ratio into Mondal et al.'s noise model reproduces both the observed magnetic slope ($-3.79$ to $-3.81$ vs. $-3.78 \pm 0.04$) and Fig. 4(c) ratio ($1.91$ vs. $\approx 2.25$, inside $[1.8, 3.0]$), proving that current PSP spectral-slope and $n/B$ ratio comparisons cannot distinguish an electron entropy cascade from nonlinearly driven KAW-like fluctuations.
3. It derives closed-form finite-$k_\perp\rho_e$ magnetic susceptibilities for the electron entropy cascade **strictly conditional on three assumed velocity-space closures**, explicitly quantifying their factor-of-$\sim 2$ susceptibility spread and $-3.59$ to $-4.01$ slope range in the non-asymptotic window $k_\perp\rho_e \in [0.63, 2.0]$.
4. It computes quantitative **degeneracy-breaking thresholds** for future observations (3-axis noisy $C_\parallel$ at $\mathrm{SNR}_B(f_{d_e}) \ge 200\text{--}1000$ for $k_\perp\rho_e = 2\text{--}3$, high-SNR asymptotic slopes over $k_\perp\rho_e \ge 3$ at $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$, $\delta n_e$–$\delta B_\parallel$ cross-coherence collapse, and Taylor's hypothesis validity).

Resolving PC-000756 completely still requires (i) fully nonlinear 3D kinetic simulations at realistic mass ratio resolving $k_\perp\rho_e \sim 0.5\text{--}10$ to test whether nonlinearly driven KAW-like fluctuations or current sheets persist and to validate which (if any) velocity-space closure holds across $k_\perp\rho_e \sim 1$, and (ii) future high-SNR 3-axis sub-$\rho_e$ spacecraft measurements and direct electron velocity-space diagnostics.

## Derivation

### 1. Conventions and Collisionless Electron-Scale Gyrokinetic System ($k_\perp\rho_i \gg 1$)
We adopt the astrophysical gyrokinetic conventions of Howes et al. (2006) and Schekochihin et al. (2009) for a hydrogen plasma ($Z = 1$, $q_i = -q_e = e$, $n_{0i} = n_{0e} = n_0$): $v_{\mathrm{th},s} = \sqrt{2T_{0s}/m_s}$, $\rho_s = v_{\mathrm{th},s}/\Omega_s$, $d_s = c/\omega_{ps}$, $\beta_s = 8\pi n_0 T_{0s}/B_0^2 = \rho_s^2/d_s^2$, $\tau = T_{0i}/T_{0e} = \beta_i/\beta_e$, $\alpha_s = (k_\perp\rho_s)^2/2$, $\Gamma_0(\alpha) = I_0(\alpha)e^{-\alpha}$, $\Gamma_1(\alpha) = [I_0(\alpha) - I_1(\alpha)]e^{-\alpha}$, $\Gamma_2(\alpha) = 2\Gamma_1(\alpha)$, and plasma dispersion function $Z(\xi) = \pi^{-1/2}\int_L dx\,e^{-x^2}/(x - \xi) = i\sqrt{\pi}\,w(\xi)$. At PSP electron scales ($k_\perp\rho_e \ge 0.6$, $\tau \simeq 1$, $m_i/m_e = 1836.15$), $k_\perp\rho_i = \sqrt{\tau m_i/m_e}\,k_\perp\rho_e \ge 25.7$, so $\alpha_i \ge 330$ and $\Gamma_0(\alpha_i) \le 0.022$. Ions therefore respond adiabatically, $\delta n_i/n_0 = -(Z/\tau)(e\phi/T_e)$, which agrees numerically with the full two-species gyrokinetic dispersion relation to within $3.32\times 10^{-3}$ for $k_\perp\rho_e \in [0.6, 1.75]$.

In this limit, the adiabatic-ion electron-scale gyrokinetic field equations (Schekochihin et al. 2009, Section 7.10, Eqs. 243–245) hold for arbitrary $k \equiv k_\perp\rho_e \in (0, \infty)$:
$$
\left(1 + \frac{Z}{\tau}\right)\tilde{\phi}_\mathbf{k} = -\frac{1}{n_0}\int d^3\mathbf{v}\,J_0(k\tilde{v}_\perp)\,h_{e,\mathbf{k}}, \qquad \frac{\delta n_{e,\mathbf{k}}}{n_0} = -\frac{Z}{\tau}\tilde{\phi}_\mathbf{k},
\tag{1}
$$
$$
\frac{k^2}{2\beta_e}\tilde{A}_\mathbf{k} = -\frac{1}{n_0}\int d^3\mathbf{v}\,\tilde{v}_\parallel J_0(k\tilde{v}_\perp)\,h_{e,\mathbf{k}}, \qquad \tilde{B}_{\perp,\mathbf{k}} \equiv \frac{\delta B_{\perp,\mathbf{k}}}{B_0} = \frac{i k}{2}\tilde{A}_\mathbf{k},
\tag{2}
$$
$$
\tilde{B}_{\parallel,\mathbf{k}} \equiv \frac{\delta B_{\parallel,\mathbf{k}}}{B_0} = -\frac{\beta_e}{2}\frac{1}{n_0}\int d^3\mathbf{v}\,2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}\,h_{e,\mathbf{k}},
\tag{3}
$$
where $\tilde{v}_\perp = v_\perp/v_{\mathrm{th},e}$, $\tilde{v}_\parallel = v_\parallel/v_{\mathrm{th},e}$, $\tilde{\phi}_\mathbf{k} = e\phi_\mathbf{k}/T_e$, and $\tilde{A}_\mathbf{k} = e v_{\mathrm{th},e} A_{\parallel,\mathbf{k}}/(c T_e) = 2 A_{\parallel,\mathbf{k}}/(B_0\rho_e)$. The conserved generalized free energy per unit volume (normalized by $n_0 T_e/2$; Schekochihin et al. 2009, Eq. 36) is
$$
\frac{W}{n_0 T_e/2} = \sum_\mathbf{k}\left[\frac{1}{n_0}\int d^3\mathbf{v}\,\frac{|h_{e,\mathbf{k}}|^2}{F_{0e}} - \left(1+\frac{Z}{\tau}\right)|\tilde{\phi}_\mathbf{k}|^2 + \frac{2}{\beta_e}\left(|\tilde{B}_{\perp,\mathbf{k}}|^2 + |\tilde{B}_{\parallel,\mathbf{k}}|^2\right)\right].
\tag{4}
$$

### 2. Linear Free-Mode Damping Audit, AM–GM iKAW Bound, Non-Maxwellian VDFs, and Nonlinear-Driving Caveat

#### 2.1 Adiabatic-Ion Gyrokinetic Dispersion & Asymptotic $k_\perp\rho_e \to \infty$ Overdamping
Setting $\Gamma_0(\alpha_i) = \Gamma_1(\alpha_i) = 0$ in Howes et al. (2006) Eqs. (28)–(33) and (C22) eliminates $m_i/m_e$ identically when written in terms of $\xi_e = \omega/(|k_\parallel|v_{\mathrm{th},e})$ via $\alpha_i/\overline{\omega}^2 = \alpha_e\tau/(\beta_e\xi_e^2)$:
$$
\mathcal{D}_{\mathrm{GK}}(\xi_e; k, \beta_e, \tau) \equiv \left[\frac{\alpha_e\tau}{\beta_e}A + \xi_e^2(B^2 - AB)\right]\left(\frac{2A}{\tau\beta_e} - AD + C^2\right) - \xi_e^2(AE + BC)^2 = 0,
\tag{5}
$$
with $A = 1 + \tau[1 + \Gamma_0(\alpha_e)\xi_e Z(\xi_e)]$, $B = 1 + \tau[1 - \Gamma_0(\alpha_e)]$, $C = -\Gamma_1(\alpha_e)\xi_e Z(\xi_e)$, $D = (2/\tau)\Gamma_1(\alpha_e)\xi_e Z(\xi_e)$, and $E = -\Gamma_1(\alpha_e)$. Because $\mathcal{D}_{\mathrm{GK}}$ is an entire function of $\xi_e \in \mathbb{C}$, the Argument Principle $(2\pi i)^{-1}\oint (\mathcal{D}'_{\mathrm{GK}}/\mathcal{D}_{\mathrm{GK}})\,d\xi_e$ counts its zeros in any closed region.

**Asymptotic overdamping of free linear modes ($k_\perp\rho_e \gg 1$) for arbitrary $(\beta_e, \tau)$:** As $k \to \infty$, $\Gamma_0(\alpha_e) \sim (\sqrt{\pi}k)^{-1}$ and $\Gamma_1(\alpha_e) \sim (\sqrt{\pi}k^3)^{-1}$. Suppose a weakly damped root ($|\mathrm{Im}\,\xi_e| \le \mathrm{Re}\,\xi_e$) existed.
- *Case 1 ($|\xi_e| \gg 1$):* Then $\xi_e Z(\xi_e) \simeq -1 - \frac{1}{2\xi_e^2}$, so $A \simeq B - \tau\Gamma_0/(2\xi_e^2)$, $AE + BC \simeq O(\Gamma_1/\xi_e^2)$, the second factor is $2B/(\tau\beta_e) + (2B/\tau)\Gamma_1 + \Gamma_1^2 > 0$, and the first factor is $\tau B[\alpha_e/\beta_e + \Gamma_0/2] > 0$, forbidding cancellation.
- *Case 2 ($|\xi_e| = O(1)$ with $\mathrm{Im}\,\xi_e \ge -\mathrm{Re}\,\xi_e$):* Here $|\xi_e Z(\xi_e)| = O(1)$, so $A = 1 + \tau + O(k^{-1}) > 1$ and the first factor scales as $(\alpha_e\tau/\beta_e)(1+\tau) \propto k^2 \to +\infty$, which cannot vanish.

Hence every linear root for $k_\perp\rho_e \gg 1$ must force $A(\xi_e) \to 0$, i.e. $\xi_e Z(\xi_e) = -K$ with $K \equiv (1+\tau)/[\tau\Gamma_0(\alpha_e)] \sim \frac{1+\tau}{\tau}\sqrt{\pi}\,k \gg 1$. In the lower half-plane $\xi_e = x - i y$ ($y > x > 0$), $Z(\xi_e) = 2i\sqrt{\pi}e^{-\xi_e^2} - Z(-\xi_e) \sim 2i\sqrt{\pi}e^{(y^2-x^2)+2ixy} - \xi_e^{-1}$, giving
$$
2i\sqrt{\pi}(x - iy)e^{(y^2-x^2) + 2ixy} \simeq -(K - 1).
\tag{6}
$$
Matching phase and modulus yields $2xy = \frac{\pi}{2} + \arctan(y/x) + 2\pi m$ ($m = 0, 1, 2, \dots$) and $y^2 - x^2 = \ln[(K - 1)/(2\sqrt{\pi}\sqrt{x^2+y^2})]$. The least-damped ($m = 0$) linear branch therefore satisfies
$$
y \sim \sqrt{\ln\!\left(\frac{1+\tau}{2\tau}\,k_\perp\rho_e\right)}, \qquad x \sim \frac{\pi}{2\sqrt{\ln\!\left(\frac{1+\tau}{2\tau}\,k_\perp\rho_e\right)}}, \qquad -\frac{\gamma}{\omega_r} = \frac{y}{x} \sim \frac{2}{\pi}\ln\!\left(\frac{1+\tau}{2\tau}\frac{k_\perp\rho_e}{\sqrt{\ln(k_\perp\rho_e)}}\right) \to +\infty.
\tag{7}
$$
Critically for our observational degeneracy analysis below, on this linear eigenmode as $k \to \infty$, row 2 of Howes et al. (2006) Eq. (C22) yields
$$
R_{B/n}^{\mathrm{lin}}(k_\perp\rho_e) = \frac{|\delta B_\perp|^2 + |\delta B_\parallel|^2}{|\delta n_e/n_0|^2} \sim (1+\tau)^2\beta_e^2\frac{|\xi_e|^2}{(k_\perp\rho_e)^2} \propto \frac{\ln(k_\perp\rho_e)}{(k_\perp\rho_e)^2}, \qquad C_\parallel^{\mathrm{lin}} = \frac{|\delta B_\parallel|^2}{|\delta B_\perp|^2} \propto (k_\perp\rho_e)^{-2} \to 0.
\tag{8}
$$
Thus the linear kinetic KAW eigenmode already becomes progressively electrostatic at $k_\perp\rho_e \gtrsim 1$ (declining nearly as $k_\perp^{-2}$ with a logarithmic correction $\Delta\alpha_{\mathrm{lin}} \approx -2 + 1/\ln(k_\perp\rho_e)$), while its magnetic compressibility $C_\parallel^{\mathrm{lin}}$ collapses toward zero.

#### 2.2 Algebraic AM–GM Upper Bound on Cold-Electron iKAW Phase Speed
In the cold-electron iKAW dispersion relation of Chen & Boldyrev (2017, Eqs. 5 & A10),
$$
\left(\xi_e^{\mathrm{iKAW}}\right)^2 = \frac{k_\perp^2 d_e^2}{\beta_e(1 + k_\perp^2 d_e^2)(1 + 2/\beta_i + k_\perp^2 d_e^2)} = \frac{k^2}{(\beta_e + k^2)(\beta_e + 2/\tau + k^2)},
\tag{9}
$$
where $k = k_\perp\rho_e$ and $\beta_i = \tau\beta_e$. Applying the AM–GM inequality to the denominator $(\beta_e + k^2)(\beta_e + 2/\tau + k^2) = k^2\left[\frac{\beta_e(\beta_e+2/\tau)}{k^2} + k^2 + 2\beta_e + \frac{2}{\tau}\right] \ge k^2\left(\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau}\right)^2$ gives the global upper bound
$$
\max_{k_\perp\rho_e > 0}\xi_e^{\mathrm{iKAW}} = \frac{1}{\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau}}, \qquad \text{attained at } k_\perp\rho_e = \left[\beta_e\left(\beta_e + \frac{2}{\tau}\right)\right]^{1/4}.
\tag{10}
$$
Weak electron Landau damping of a cold-electron iKAW requires $\xi_e \gg 1$, which by Eq. (10) demands both $\beta_e \ll 1$ and $\tau \gg 1$ (as in the Earth's magnetosheath, $\beta_e \approx 0.087, \tau \approx 9.1$; Chen & Boldyrev 2017; Roytershteyn et al. 2019). For PSP parameters ($\tau = 1, \beta_e = 0.4$), $\max\xi_e^{\mathrm{iKAW}} = 0.458 < 1$ (bounded above by $1/\sqrt{2} = 0.707$ even as $\beta_e \to 0$; warm-electron kinetic solution has $\max\mathrm{Re}\,\xi_e = 0.936 < 1$), and for any $(\beta_e, \tau)$ Eq. (9) obeys $\xi_e^{\mathrm{iKAW}} < (k_\perp\rho_e)^{-1}$.

#### 2.3 Multi-Component Bi-Maxwellian, Core–Halo, & Drifting-Strahl Dispersion Audit
Near-Sun PSP electron VDFs consist of a weakly anisotropic bi-Maxwellian core, a hotter suprathermal halo, and a field-aligned strahl balanced by a sunward core drift (Halekas et al. 2021, `arXiv:2010.10302`). Representing the equilibrium as a sum of bi-Maxwellian components $a$ with density fractions $f_a$ ($\sum_a f_a = 1$) and temperatures $\theta_{\parallel a} = T_{\parallel a}/T_{\mathrm{ref}}$, $\theta_{\perp a} = T_{\perp a}/T_{\mathrm{ref}}$, $A_a = \theta_{\perp a}/\theta_{\parallel a}$ (normalized to fixed total effective temperature $\sum_a f_a(\theta_{\parallel a} + 2\theta_{\perp a})/3 = 1$, so $\beta_e = 0.4, \tau = 1$), the $\omega/\Omega_e \to 0, k_\parallel/k_\perp \to 0$ limit of the standard non-relativistic bi-Maxwellian hot-plasma dielectric tensor yields the symmetric $3\times 3$ adiabatic-ion gyrokinetic matrix $\mathbf{M}(\xi_e; k)$ ($\alpha_a = \frac{1}{2}k^2\theta_{\perp a}$, $\xi_a = \xi_e/\sqrt{\theta_{\parallel a}}$, $xZ_a \equiv \xi_a Z(\xi_a)$):
$$
M_{00} = \frac{1}{\tau} + \sum_a\left[\frac{f_a}{\theta_{\perp a}}(1 - \Gamma_0(\alpha_a)) + \frac{f_a}{\theta_{\parallel a}}\Gamma_0(\alpha_a)(1 + xZ_a)\right], \qquad
M_{01} = -\sum_a\frac{f_a}{\theta_{\parallel a}}\Gamma_0(\alpha_a)(1 + xZ_a),
\tag{11}
$$
$$
M_{02} = -\sum_a f_a\Gamma_1(\alpha_a)\left[A_a(1 + xZ_a) - 1\right], \quad
M_{12} = +\sum_a f_a\Gamma_1(\alpha_a) A_a(1 + xZ_a), \quad
M_{22} = -\frac{2}{\beta_e} + 2\sum_a f_a\theta_{\perp a}\Gamma_1(\alpha_a)\left[A_a(1 + xZ_a) - 1\right],
$$
$$
M_{11} = -M_{01} - \frac{1}{\xi_e^2}\left[\frac{k^2}{2\beta_e} + \frac{1}{2}\sum_a f_a\left(1 - \frac{1}{A_a}\right)(1 - \Gamma_0(\alpha_a))\right],
$$
where the second term in $M_{11}$ is the FLR parallel-Ampère firehose anisotropy correction. Cross-checking against the full Stix bi-Maxwellian Vlasov–Maxwell tensor (verified against the MHD Alfvén firehose dispersion relation to $1.92\times 10^{-4}$ and the analytical bi-Maxwellian electrostatic response to $6.50\times 10^{-11}$) across 12 stationary test points at $\theta = 89.999^\circ$ gives a maximum relative discrepancy of $2.46\times 10^{-4}$.

Adding an antisunward strahl balanced by a sunward core drift ($\sum_a f_a v_{da} = 0$, $J_{\parallel 0} = 0$) maps each drifting component via the Galilean potential-basis transform $\mathbf{M}_a(\xi_e) = \mathbf{T}_a^T \mathbf{M}_a^{\mathrm{rest}}(\xi_e - v_{da})\mathbf{T}_a$ with $\mathbf{T}_a = \left(\begin{smallmatrix} 1 & -v_{da}/\xi_e & 0 \\ 0 & 1 - v_{da}/\xi_e & 0 \\ 0 & 0 & 1 \end{smallmatrix}\right)$ (verified to $\le 2.15\times 10^{-4}$ across 8 drifting points against the boosted Stix tensor). The Argument Principle applied to $\xi_e^2\det\mathbf{M}$ confirms zero roots with $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ or $3$ across all six stationary equilibria and nominal drifting core–halo–strahl ($\pm k_\parallel$). Under strong strahl ($4\%$ at $+3.5\,v_{\mathrm{th},c}$), the lone beam mode inside $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ ($\xi_e = 6.1265 - 2.9708i$, $-\gamma/\omega_r = 0.4849$) exits by $k_\perp\rho_e = 3$ ($N = 0$) and is magnetic-dominated ($(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0223$, $C_\parallel = 0.0132$).

#### 2.4 Full Hot-Plasma Vlasov–Maxwell Audit (Whistlers & Electron Bernstein Modes)
Solving $\det[\mathbf{n}\mathbf{n} - n^2\mathbf{I} + \mathbf{K}(\omega, \mathbf{k})] = 0$ using the non-relativistic isotropic Maxwellian Stix dielectric tensor with $N_{\mathrm{harm}} = 15\text{--}20$ electron cyclotron harmonics ($v_{\mathrm{th},e}/c = 0.01$) converges to the adiabatic-ion gyrokinetic root as $\theta \to 90^\circ$ (`rel_diff = 1.96e-2, 1.95e-3, 2.05e-4` at $\theta = 89.9^\circ, 89.99^\circ, 89.999^\circ$). Whistlers across $\theta \in [1^\circ, 87^\circ]$ at $\beta_e = 0.4, \tau = 1$ satisfy $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$ ($\le 0.0021$ for $k\rho_e \ge 2$). First-band electron Bernstein modes at $\theta = 89.9^\circ$ have $\omega/\Omega_e = 1.71, 1.39, 1.24$ at $k_\perp\rho_e = 1, 2, 3$, violate Taylor's hypothesis ($\omega/(k_\perp V_{\mathrm{rl}}) \sim 4\text{--}17$), and have $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$.

#### 2.5 Why Linear Damping Alone Does Not Exclude Nonlinearly Driven Electromagnetic Fluctuations
Linear dispersion theory determines the decay rate of *unforced* eigenmodes, not the steady-state amplitude of fluctuations continuously supplied by nonlinear couplings from larger scales ($k_\perp\rho_e \lesssim 1$). In strongly nonlinear kinetic turbulence, two mechanisms can sustain electromagnetic power at $k_\perp\rho_e \sim 1\text{--}3$ despite $-\gamma/\omega_r \sim 0.5\text{--}1.2$:
1. **Nonlinearly forced damped fluctuations:** As highlighted by fully kinetic PIC simulations at realistic mass ratio (Camporeale & Burgess 2011, `arXiv:1101.6032`), heavily damped kinetic modes can remain populated at $k_\perp\rho_e \gtrsim 1$ when continuously driven by nonlinear triad interactions from the sub-ion KAW cascade, with steady-state spectral ratios set by the balance between nonlinear driving and collisionless dissipation rather than free linear propagation.
2. **Coherent electron-scale structures (current sheets and reconnection layers):** 3D gyrokinetic and fully kinetic PIC simulations (TenBarge & Howes 2013, `arXiv:1304.2958`; Grošelj et al. 2018, `arXiv:1710.03581`; Grošelj et al. 2019, `arXiv:1806.05741`; Arrò et al. 2022, `arXiv:2112.12753`) demonstrate that thin current sheets ($J_\parallel$ structures with width $\sim d_e$ or $\rho_e$) form self-consistently in KAW turbulence and coexist with electron Landau damping.

Accordingly, our linear damping results exclude freely propagating undamped linear wave packets (and cold-electron fluid iKAWs at $\tau = 1$), but **cannot by themselves rule out nonlinearly driven electromagnetic fluctuations near $\rho_e$**.

---

### 3. Conditional Finite-$k_\perp\rho_e$ Magnetic Susceptibilities of the Electron Entropy Cascade

The asymptotic $k_\perp\rho_e \gg 1$ entropy-cascade theory of Schekochihin et al. (2009) and Plunk et al. (2010) establishes $E_n \propto k_\perp^{-10/3}$ and $E_B \propto k_\perp^{-16/3}$, but does **not** fix the velocity-space two-point correlation function of $h_{e,\mathbf{k}}(\mathbf{v})$ or $g_{e,\mathbf{k}}(\mathbf{v})$ in the transitional regime $k_\perp\rho_e \sim 0.6\text{--}2.5$ where finite-Larmor-radius (FLR) Bessel kernels and electromagnetic coupling are still order unity. To map out how finite-$k_\perp\rho_e$ FLR physics modifies $R_{B/n}(k_\perp\rho_e)$ and to quantify the resulting **closure uncertainty**, we derive closed-form finite-$k_\perp\rho_e$ susceptibilities under three explicit velocity-space closures—**all results in this section are strictly conditional on the assumed closure.**

#### 3.1 Closure 1: Gyrokinetic Free-Energy Equipartition ($W_{\mathrm{eff}}^{-1}$)
At fixed $\mathbf{k}$, decompose $h_{e,\mathbf{k}}(\mathbf{v}) = h_e^{\mathrm{proj}} + h_e^\perp$ into the 3-dimensional subspace $\mathrm{span}\{\psi_0, \psi_\parallel, \psi_\perp\}$ defined by the field-equation kernels $\psi_0 = J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\parallel = \tilde{v}_\parallel J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\perp = 2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}F_{0e}$, and its orthogonal complement $h_e^\perp$ under $\langle f_1, f_2\rangle = n_0^{-1}\int d^3\mathbf{v}\,f_1^* f_2 / F_{0e}$. By the Weber–Sonine Bessel integrals (Howes et al. 2006, Eq. C14), the $3\times 3$ Gram matrix is block-diagonal:
$$
G = \begin{pmatrix} \Gamma_0 & 0 & \Gamma_1 \\ 0 & \frac{1}{2}\Gamma_0 & 0 \\ \Gamma_1 & 0 & 2\Gamma_1 \end{pmatrix}, \qquad \det G_{\mathrm{even}} = \Gamma_1(2\Gamma_0 - \Gamma_1) > 0\quad \forall \alpha_e \ge 0.
\tag{12}
$$
Equations (1)–(3) fix $\langle\psi_0, h_e\rangle = -s\tilde{\phi}$, $\langle\psi_\perp, h_e\rangle = -b\tilde{B}_\parallel$, and $\langle\psi_\parallel, h_e\rangle = (i k/\beta_e)\tilde{B}_\perp$, where $s \equiv 1 + Z/\tau$ and $b \equiv 2/\beta_e$. Substituting $h_e = h_e^{\mathrm{proj}} + h_e^\perp$ into Eq. (4) decouples $h_e^\perp$ identically and yields the effective field free energy $W_{\mathrm{eff}} = \frac{n_0 T_e}{2}\sum_\mathbf{k}[\mathbf{x}_{\mathrm{even}}^\dagger H_{\mathrm{even}}\mathbf{x}_{\mathrm{even}} + H_{B_\perp}|\tilde{B}_\perp|^2]$, where $\mathbf{x}_{\mathrm{even}} = (\tilde{\phi}, \tilde{B}_\parallel)^T$, $H_{B_\perp} = b(1 + k^2/(\beta_e\Gamma_0))$, and
$$
H_{\mathrm{even}} = \begin{pmatrix} s & 0 \\ 0 & b \end{pmatrix} G_{\mathrm{even}}^{-1}\begin{pmatrix} s & 0 \\ 0 & b \end{pmatrix} + \begin{pmatrix} -s & 0 \\ 0 & b \end{pmatrix} = \frac{1}{2\Gamma_0 - \Gamma_1}\begin{pmatrix} s(2s - 2\Gamma_0 + \Gamma_1) & -s b \\ -s b & b(b\Gamma_0/\Gamma_1 + 2\Gamma_0 - \Gamma_1) \end{pmatrix}.
\tag{13}
$$
In $\det H_{\mathrm{even}}$, $(2\Gamma_0 - \Gamma_1)$ cancels identically, giving
$$
\det H_{\mathrm{even}} = \frac{s b}{\Gamma_1(2\Gamma_0 - \Gamma_1)}\,\Delta(\alpha_e), \qquad \Delta(\alpha_e) \equiv (s - \Gamma_0)(b + 2\Gamma_1) + \Gamma_1^2 > 0.
\tag{14}
$$
**Conditional on** the maximum-entropy Gibbs equipartition ansatz $P[h_{e,\mathbf{k}}] \propto \exp(-W_\mathbf{k}/T_*(k))$ (in which the unknown per-shell amplitude $T_*(k)$ cancels in field ratios), inverting $H_{\mathrm{even}}$ and $H_{B_\perp}$ yields
$$
\frac{\langle|\delta n_e/n_0|^2\rangle_W}{T_*} = \left(\frac{Z}{\tau}\right)^2\frac{\Gamma_0(b + 2\Gamma_1) - \Gamma_1^2}{s\,\Delta(\alpha_e)}, \qquad
\frac{\langle|\delta B_\parallel/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_1[2(s-\Gamma_0)+\Gamma_1]}{b\,\Delta(\alpha_e)},
\tag{15}
$$
$$
\frac{\langle|\delta B_\perp/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_0}{b\,(k^2/\beta_e + \Gamma_0)}, \qquad
\frac{\langle(\delta n_e/n_0)(\delta B_\parallel^*/B_0)\rangle_W}{T_*} = -\frac{Z}{\tau}\frac{\Gamma_1}{\Delta(\alpha_e)} < 0.
\tag{16}
$$
As $k_\perp\rho_e \to \infty$ ($\Gamma_0 \sim (\sqrt{\pi}k)^{-1}$, $\Gamma_1 \sim (\sqrt{\pi}k^3)^{-1}$, $\Delta \to s b$), this closure yields
$$
R_{B/n}^{(W)}(k_\perp\rho_e) \sim \left(1 + \frac{\tau}{Z}\right)^2\frac{\beta_e^2}{(k_\perp\rho_e)^2}, \qquad C_\parallel^{(W)} \to 1, \qquad \gamma^2_W(\delta n_e, \delta B_\parallel) \sim \frac{1}{2(k_\perp\rho_e)^2} \to 0.
\tag{17}
$$

#### 3.2 Closures 2 & 3: Canonical-$g_e$ Field Inversion (White-Noise and Phase-Mixed)
In terms of the canonical non-adiabatic distribution $g_e \equiv h_e + \frac{e F_{0e}}{T_e}\langle\chi_e\rangle_{\mathbf{R}_e}$ (Plunk et al. 2010), substituting $h_{e,\mathbf{k}} = g_{e,\mathbf{k}} + [-J_0\tilde{\phi} + \tilde{v}_\parallel J_0\tilde{A} + 2\tilde{v}_\perp^2\frac{J_1}{k\tilde{v}_\perp}\tilde{B}_\parallel]F_{0e}$ into Eqs. (1)–(3) yields the algebraic field-inversion system (verified to $1.55\times 10^{-14}$ by Gauss–Laguerre–Hermite quadrature):
$$
\begin{pmatrix} s - \Gamma_0 & \Gamma_1 \\ -\Gamma_1 & b + 2\Gamma_1 \end{pmatrix}\begin{pmatrix}\tilde{\phi}_\mathbf{k} \\ \tilde{B}_{\parallel,\mathbf{k}}\end{pmatrix} = \begin{pmatrix}-M_0(\mathbf{k}) \\ -M_\perp(\mathbf{k})\end{pmatrix}, \qquad \tilde{B}_{\perp,\mathbf{k}} = \frac{-i\,\beta_e\,k}{k^2 + \beta_e\Gamma_0(\alpha_e)}\,M_\parallel(\mathbf{k}),
\tag{18}
$$
where $M_0 = n_0^{-1}\int d^3\mathbf{v}\,J_0 g_e$, $M_\parallel = n_0^{-1}\int d^3\mathbf{v}\,\tilde{v}_\parallel J_0 g_e$, and $M_\perp = n_0^{-1}\int d^3\mathbf{v}\,2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}g_e = -\frac{2}{k}\partial_p M_0(p)|_{p=k}$ (Hankel-derivative identity verified to $1.14\times 10^{-11}$). The $2\times 2$ determinant is identically $\Delta(\alpha_e)$ from Eq. (14).

Equation (18) itself is purely kinematic (following directly from Maxwell's equations and quasineutrality); turning it into a prediction for $R_{B/n}(k)$, $C_\parallel(k)$, and $\gamma^2(\delta n_e, \delta B_\parallel)$ requires **assuming a velocity-space covariance closure** for $g_{e,\mathbf{k}}(\mathbf{v})$. Defining $r_\parallel \equiv \langle|M_\parallel|^2\rangle/\langle|M_0|^2\rangle$ ($= 1/2$ for Maxwellian $v_\parallel$ weighting) and $\kappa_\perp \equiv \lim_{k\to\infty}\frac{k^2}{2}\langle|M_\perp|^2\rangle/\langle|M_0|^2\rangle$, Eq. (18) yields the asymptotic $k_\perp\rho_e \to \infty$ scalings $R_{B/n}(k) \sim (1+\tau/Z)^2\beta_e^2(r_\parallel + \kappa_\perp/2)k^{-2}$ and $C_\parallel \to \kappa_\perp/(2 r_\parallel)$. We evaluate two canonical-$g_e$ closures:
- **Closure 2 (2D velocity-space white-noise in $g_e$):** Assuming $\langle g_e(\tilde{v}_\perp)g_e^*(\tilde{v}'_\perp)\rangle \propto F_{0e}(\tilde{v}_\perp)\frac{\delta(\tilde{v}_\perp-\tilde{v}'_\perp)}{2\tilde{v}_\perp}$ and $r_\parallel = 1/2$ gives $\langle|M_0|^2\rangle \propto \Gamma_0$, $\langle M_0 M_\perp^*\rangle \propto \Gamma_1$, $\langle|M_\perp|^2\rangle \propto 2\Gamma_1$, hence $\kappa_\perp = 1$ and the same asymptotic $k_\perp\rho_e \to \infty$ limit as Eq. (17) ($C_\parallel \to 1$), but a substantially different finite-$k_\perp\rho_e$ curve (see Section 3.4).
- **Closure 3 (Phase-mixed canonical $g_e$):** Assuming perpendicular phase mixing with correlation width $\ell_v = c_v / (k_\perp\rho_e)$ (Schekochihin et al. 2009; Plunk et al. 2010), $\langle g_e(\tilde{v}_\perp)g_e^*(\tilde{v}'_\perp)\rangle \propto e^{-(\tilde{v}_\perp^2+\tilde{v}'^2_\perp)/2} C(|\tilde{v}_\perp-\tilde{v}'_\perp|/\ell_v)$ and $r_\parallel = 1/2$, gives $\kappa_\perp = 2$ (hence $R_{B/n}(k) \sim \frac{3}{2}(1+\tau/Z)^2\beta_e^2 k^{-2}$ and $C_\parallel \to 2$ as $k_\perp\rho_e \to \infty$). Varying the correlation kernel (exponential, Gaussian, Lorentzian) and width ($c_v \in [0.5, 2.0]$) varies the chord $\Delta\alpha$ over $k_\perp d_e \in [1, 4]$ between $-0.874$ and $-0.925$, while changing $r_\parallel \in [0.25, 1.0]$ shifts $C_\parallel(k_\perp\rho_e = 3)$ from $2.180$ to $0.545$ in Closure 2 (keeping $C_\parallel = O(1)$ asymptotically).

#### 3.3 Multi-Component Core–Halo Generalization of Closures 1 & 2
For an isotropic multi-Maxwellian core–halo equilibrium $F_{0e} = \sum_a f_a F_{0a}$ ($\theta_a = T_a/T_{\mathrm{eff}}$, $\sum_a f_a = \sum_a f_a\theta_a = 1$, $\alpha_a = \frac{1}{2}k^2\theta_a$), both Closures 1 and 2 (verified to $1.52\times 10^{-14}$ field residual and $3.77\times 10^{-15}$ free-energy identity) generalize via the multi-component Gram moments
$$
\Gamma_0^{(0)} = \sum_a\frac{f_a}{\theta_a}\Gamma_0(\alpha_a), \qquad
\Gamma_1^{(1)} = \sum_a f_a\Gamma_1(\alpha_a), \qquad
\Gamma_2^{(2)} = 2\sum_a f_a\theta_a\Gamma_1(\alpha_a), \qquad
\Gamma_0^{(1)} = \sum_a f_a\Gamma_0(\alpha_a),
\tag{19}
$$
with $s_{\mathrm{eff}} = Z/\tau + \sum_a f_a/\theta_a$, yielding the asymptotic $k_\perp\rho_{\mathrm{eff}} \to \infty$ scaling
$$
R_{B/n}^{(W)}(k) \sim \left(1 + \frac{\tau}{Z}\sum_a\frac{f_a}{\theta_a}\right)^2\beta_e^2\,\frac{\sum_a f_a\theta_a^{-1/2}}{\sum_a f_a\theta_a^{-3/2}}\,\frac{1}{k^2}, \qquad C_\parallel^{(W)} \to 1.
\tag{20}
$$
Adding a $5\text{--}10\%$ halo ($T_h/T_c = 6$) shifts the colder-core FLR turnover upward in $k_\perp\rho_{\mathrm{eff}}$, flattening the chord $\Delta\alpha$ over $k_\perp d_e \in [1, 4]$ slightly (`-1.210 -> -1.127 / -1.073` under Closure 1; `-0.807 -> -0.697 / -0.618` under Closure 2) and raising $C_\parallel(3)$ from $1.083 \to 1.116 / 1.150$ (Closure 1) and $1.090 \to 1.127 / 1.168$ (Closure 2).

#### 3.4 Quantifying the Closure Spread in the Non-Asymptotic Window $k_\perp\rho_e \in [0.63, 2.0]$
Over the wavenumber interval $k_\perp\rho_e \in [0.63, 2.0]$ actually covered by the PSP $\mathrm{SNR}_B = 50$ fits ($\beta_e = 0.40$), the asymptotic $k_\perp\rho_e \gg 1$ regime has **not** been reached:
- In absolute $R_{B/n}(k)$, Closures 1–3 diverge by up to a factor of **$1.994\times$** (at $k_\perp\rho_e = 0.632$ and $1.50$), and across all seven kernel/width variants ($c_v \in [0.5, 2.0]$, exponential/Gaussian/Lorentzian) by up to **$2.277\times$**; even in normalized $R(k)/R(k_{d_e})$, Closures 1–3 diverge by up to **$1.661\times$** by $k_\perp\rho_e = 2.0$.
- Moreover, at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.632$), Closures 2 and 3 have *slightly positive* local slopes ($\Delta\alpha = +0.134$ and $+0.033$) before steepening near $k_\perp\rho_e \sim 1$—a direct signature that extrapolating a canonical-$g_e$ phase-mixing ansatz down to $k_\perp\rho_e < 1$ is outside its formal $k_\perp\rho_e \gg 1$ domain of validity, where full electromagnetic advection $\{\langle\chi_e\rangle_{\mathbf{R}_e}, g_e\}$ remains coupled to KAW dynamics.
- Over $k_\perp d_e \in [1, 4]$ ($k_\perp\rho_e \in [0.63, 2.53]$), the noise-free chord $\Delta\alpha$ spans **$-0.807$ to $-1.210$** across Closures 1–3 (and $-0.618$ to $-1.127$ with a $5\text{--}10\%$ halo), while the **linear GK KAW eigenmode** itself has chord $\Delta\alpha = \mathbf{-0.856}$, lying right in the middle of the closure envelope!

---

### 4. Observational Degeneracy at PSP $\mathrm{SNR}_B = 50$ & Degeneracy-Breaking Predictions

#### 4.1 Direct Degeneracy Test in Mondal et al.'s (`arXiv:2509.17061`) Noise-Floor Pipeline
Modeling PSP's DFB ADC flat noise ($N_n = \mathrm{SNR}_n^{-1}$) and SCM noise floor $N_{\mathrm{SCM}}(f) \propto (f/280\,\mathrm{Hz})^{-2} + 1 + (f/3500\,\mathrm{Hz})^2$ normalized to $\mathrm{SNR}_B^{-1}$ at $f_b = f_{d_e} = 100\,\mathrm{Hz}$, and fitting $P_{\mathrm{sig}}(f) + N_0(f)$ over $f_b \le f \le f_{\mathrm{SNR}=2.5}$, reproduces Mondal et al.'s Fig. 5 benchmark (`-3.11` vs. `-3.09` for $n$ at $\mathrm{SNR}_n = 500, s = 0.2$; `-4.67` vs. `-4.72` for $B$ at $\mathrm{SNR}_B = 50, s = 0.2$).

To test whether Mondal et al.'s sub-electron slope ($\alpha_{2,B} = -3.78 \pm 0.04$) and Fig. 4(c) ratio ($\approx 2.25$ at $f/f_{d_e} = 4$, $\pm 1\sigma$ range $[1.8, 3.0]$) distinguish the electron entropy cascade from residual/driven linear-KAW-like electromagnetic fluctuations, we evaluate $P_B(f) = P_n(f)[R_{B/n}(k_\perp\rho_e)/R_{B/n}(k_\perp\rho_e|_{f_b})]$ (with $k_\perp\rho_e = \sqrt{\beta_e}\,f/f_{d_e}$) using **both** our linear GK KAW ratio $R_{B/n}^{\mathrm{lin}}(k)$ and our conditional EEC closures (plus a cold-electron fluid iKAW $-11/3$ reference):
- **Fitted $\alpha_{2,B}$ at $\mathrm{SNR}_B = 50$:**
  - **Linear GK KAW (total $B$):** **$-3.81$** at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 1.97]$; 2-component $\theta = 90^\circ$ SCM: $-3.90$), **$-3.79$** at $\beta_e = 0.33$ ($k_\perp\rho_e \in [0.57, 1.81]$; 2-component: $-3.86$), and **$-3.78$** for 95/5 core–halo ($k_\perp\rho_e \in [0.63, 2.00]$).
  - **Conditional EEC closures:** **$-4.01$** (Gibbs; $-3.95/-3.92$ with $5\text{--}10\%$ halo), **$-3.73$** ($g_e$-wn; $-3.65/-3.59$ with halo), **$-3.70$** ($g_e$-pm) at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 1.83\text{--}2.07]$), and **$-3.96, -3.67, -3.61$** at $\beta_e = 0.33$ ($k_\perp\rho_e \in [0.57, 1.69\text{--}1.94]$).
  - **Fluid cold-electron iKAW ($-11/3$):** **$-3.38$** at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 2.39]$), significantly shallower than $-3.78 \pm 0.04$ (and reaching only $-3.49$ at $\mathrm{SNR}_B = 500$ vs. Fig. 1's $-4.40$).
- **Mondal et al. Fig. 4(c) normalized $|\delta\hat{n}^2/\delta\hat{b}^2|$ at $f/f_{d_e} = [1.0, 1.74, 2.0, 3.0, 4.0]$ ($\beta_e = 0.33, \mathrm{SNR}_B = 50$):**
  - Observed mean: `[1.00, ~1.18, ~1.28, ~1.75, ~2.25]` ($\pm 1\sigma$ at $4.0$: `[1.8, 3.0]`).
  - **Linear GK KAW (noisy):** **`[1.00, 1.33, 1.44, 1.82, 1.91]`** (2-component $\theta = 90^\circ$ SCM: `[1.00, 1.37, 1.50, 1.96, 2.04]`).
  - **Conditional EEC closures (noisy):** Gibbs `[1.00, 1.44, 1.60, 2.19, 2.32]`; $g_e$-wn `[1.00, 1.06, 1.13, 1.50, 1.78]`; $g_e$-pm `[1.00, 1.05, 1.09, 1.42, 1.82]` (2-component: `1.79`).
  - Fluid iKAW ($-11/3$, noisy): `[1.00, 1.13, 1.16, 1.24, 1.24]` (clearly below `[1.8, 3.0]`).

**Conclusion of the degeneracy test:** Both the linear GK KAW magnetic-to-density ratio and the conditional finite-$k_\perp\rho_e$ EEC closures sit right on top of the observed PSP $\mathrm{SNR}_B = 50$ slope and Fig. 4(c) ratio. Even at $\mathrm{SNR}_B = 500$ (fitting from $f_{d_e}$), linear GK KAW gives $-4.16$ (2-component $-4.25$) vs. $-4.31$ to $-4.52$ for EEC closures. These two observables at current PSP SNR **do not break the degeneracy** between an electron entropy cascade and nonlinearly driven fluctuations with linear-KAW-like polarization.

#### 4.2 Quantitative Degeneracy-Breaking Predictions for Future High-SNR Measurements
1. **3-axis magnetic compressibility $C_\parallel(k_\perp\rho_e)$ under realistic isotropic noise:**
   Because an isotropic 3-axis magnetometer noise floor ($N_\parallel = N_B/3, N_\perp = 2 N_B/3$) drives measured compressibility toward $C_\parallel^{\mathrm{noise}} = 0.500$ (Chen & Boldyrev 2017), the linear GK KAW ($C_\parallel^{\mathrm{lin}} \ll 0.5$) and the conditional EEC closures ($C_\parallel^{\mathrm{EEC}} > 1$) lie on **opposite sides of the noise floor**:
   $$
   C_\parallel^{\mathrm{meas}}(k) = \frac{P_{B_\parallel}(k) + N_B(k)/3}{P_{B_\perp}(k) + 2 N_B(k)/3}.
   \tag{21}
   $$
   At $\beta_e = 0.40$:
   - At $k_\perp\rho_e = 2.0$ ($f/f_{d_e} = 3.16$), already at **$\mathrm{SNR}_B(f_{d_e}) = 200$**, $C_\parallel^{\mathrm{meas}} = \mathbf{0.083}$ (linear GK KAW) vs. **`1.104`–`2.673`** (conditional EEC closures)—a $13\times\text{--}32\times$ noisy separation cleanly straddling $0.500$ (even at $\mathrm{SNR}_B = 50$, `0.153` vs. `0.894`–`1.863` if 3-axis SCM data were available).
   - At $k_\perp\rho_e = 3.0$ ($f/f_{d_e} = 4.74$), by **$\mathrm{SNR}_B(f_{d_e}) = 500\text{--}1000$**, $C_\parallel^{\mathrm{meas}} = \mathbf{0.075}$ / $\mathbf{0.047}$ (linear GK KAW) vs. **`0.884`–`1.710`** / **`0.963`–`1.973`** (conditional EEC closures)—a $12\times\text{--}42\times$ noisy separation.
   - *Discrimination against coherent structures and fluid iKAWs:* Thin field-aligned current sheets ($J_\parallel$ sheets) are predominantly $\delta B_\perp$-polarized ($C_\parallel \ll 1$) and strongly intermittent (high scale-dependent kurtosis), whereas cold-electron fluid iKAWs ($C_\parallel \to 1$) fail to steepen $B$ relative to $n$. Combining 3-axis $C_\parallel$ with $|\delta\hat{n}^2/\delta\hat{b}^2|$ and kurtosis therefore separates all three scenarios at $\mathrm{SNR}_B(f_{d_e}) \sim 200\text{--}1000$, two orders of magnitude below the slope-asymptote requirement.

2. **High-SNR asymptotic magnetic slope over $k_\perp\rho_e \ge 3$:**
   Restricting spectral fits to $k_\perp\rho_e \ge 3$ under an ideal broadband flat noise floor above $2.8\,f_{d_e}$ (within the near-Sun collisionless quasineutral window $k_\perp\rho_e < \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$ at $T_e \sim 25\,\mathrm{eV}, \beta_e = 0.4$):
   - **Conditional EEC closures converge together:** The closure-to-closure slope spread collapses from $0.40$ (at $\mathrm{SNR}_B = 50$) to **$0.04$** at $\mathrm{SNR}_B(f_{d_e}) = 3\times 10^5$, yielding $\alpha_B = \mathbf{-5.12}$ (Gibbs), $\mathbf{-5.09}$ ($g_e$-wn), and $\mathbf{-5.13}$ ($g_e$-pm)—within $5\%$ of $-16/3 = -5.33$ ($\le -5.07$, fitting $k_\perp\rho_e \in [3, 10.7\text{--}12.1]$), whereas $\mathrm{SNR}_B = 10^3$ yields only $-4.25$ to $-4.39$.
   - **Nonlinearly driven linear-KAW polarization stays measurably shallower:** Because $R_{B/n}^{\mathrm{lin}}(k) \propto \ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ has local slope $\Delta\alpha_{\mathrm{lin}} = -1.408, -1.600, -1.724$ at $k_\perp\rho_e = 3, 5, 10$, it reaches only **$-4.83$** at $\mathrm{SNR}_B = 3\times 10^5$ ($k_\perp\rho_e < 13.2$) and **$-4.88$** at $\mathrm{SNR}_B = 10^6$ ($k_\perp\rho_e < 16.7$), remaining $\approx 0.25\text{--}0.30$ shallower than the entropy-cascade closures even at $\mathrm{SNR}_B = 10^6$.
   - **Fluid iKAW ($-11/3$)** stays near $-3.58$ at $\mathrm{SNR}_B = 3\times 10^5$.

3. **Density–compressive-magnetic cross-coherence $\gamma^2(\delta n_e, \delta B_\parallel)$ and Taylor's hypothesis:**
   For a single coherent linear KAW eigenmode, $\delta n_e$ and $\delta B_\parallel$ are phase-locked ($\gamma^2 = 1$, phase $\approx -168^\circ$ to $-180^\circ$). Under all three incoherent entropy-cascade closures, $\gamma^2(\delta n_e, \delta B_\parallel) = |\langle\delta n_e \delta B_\parallel^*\rangle|^2/(\langle|\delta n_e|^2\rangle\langle|\delta B_\parallel|^2\rangle)$ drops rapidly as $(k_\perp\rho_e)^{-2}$: from `0.501`–`0.809` at $k_\perp d_e = 1$ to `0.169`–`0.232` at $k_\perp\rho_e = 2$, `0.065`–`0.085` at $k_\perp\rho_e = 3$, and `0.022`–`0.036` at $k_\perp\rho_e = 5$ (noting that nonlinear frequency broadening in strong driven wave turbulence also reduces coherence below unity, so $\gamma^2$ is complementary to $C_\parallel$ and direct velocity-space diagnostics). Finally, following Mondal et al. (`arXiv:2509.17061`, Para. 12) and Schekochihin et al. (2009), under $E_n \propto k_\perp^{-10/3}$ ($\delta n_k/n_0 \propto (k_\perp\rho_e)^{-7/6}$), the electron-entropy-cascade Taylor-hypothesis parameter $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) = (v_{\mathrm{th},e}/V_{\mathrm{rl}})(k_\perp\rho_e)^{1/2}(\delta n_k/n_0) \propto (k_\perp\rho_e)^{-2/3}$ improves monotonically from $0.0655$ at $k_\perp\rho_e = 1$ to $0.0315, 0.0141, 0.0068$ at $k_\perp\rho_e = 3, 10, 30$ (for $V_{\mathrm{rl}}/v_{\mathrm{th},e} = 0.10, (\delta n/n)_{\rho_i=1} = 0.15$).

## Verification

`verify.py` (Python 3 with stdlib, `numpy`, and `scipy` only; no network; deterministic; runtime `6.70 s` on a single CPU core under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error`; exit code `0`) reproduces and asserts every algebraic identity, linear dispersion root, Argument-Principle zero count, Vlasov–Maxwell benchmark, conditional closure spread, explicit linear-KAW $\mathrm{SNR}_B = 50$ degeneracy test, high-SNR convergence threshold, 3-axis noisy $C_\parallel$ separation, cross-coherence collapse, non-Maxwellian VDF audit, and Taylor-hypothesis scaling:

```text
==============================================================================
VERIFICATION SUITE FOR PC-000756 (SUB-ELECTRON SOLAR-WIND TURBULENCE)
==============================================================================

[1] Algebraic Gyrokinetic Field-Inversion, Gibbs, & Cross-Coherence Identities
  Closed-form Gibbs W_eff^-1 matrix error: 1.11e-16; dn-dB_par coherence error: 3.33e-16  [PASS]
  Asymptotic k=50: Gibbs k^2*R=0.63645, g-wn k^2*R=0.63286 (limit=0.64000); C_par=1.00020 (limit=1.0)  [PASS]
  Hankel identity error: 1.14e-11; canonical g_e field-eq residual: 1.55e-14; W identity err: 9.10e-15  [PASS]
  Sub-ion KAW (beta_e=0.4, tau=1): R_Bn=0.7200 (1/R=1.3889), C_par=0.2857  [PASS]

[2] Linear Collisionless Gyrokinetic Dispersion & Free-Mode Overdamping
  PSP (beta_e=0.4, tau=1) KAW root (max |det|=2.3e-13):
    k_de=1 (k_re=0.63)  : xi=0.6677-0.3222i | -g/w=0.4825 | (dn/dB)^2_n=1.348 | C_par=0.2311
    k_re=1.0            : xi=0.8373-0.5555i | -g/w=0.6635 | (dn/dB)^2_n=1.747 | C_par=0.1744
    k_re=2.0            : xi=0.9362-0.9585i | -g/w=1.0239 | (dn/dB)^2_n=3.294 | C_par=0.0520
    k_re=3.0            : xi=0.9277-1.1543i | -g/w=1.2442 | (dn/dB)^2_n=5.571 | C_par=0.0155
    k_re=5.0            : xi=0.8970-1.3435i | -g/w=1.4978 | (dn/dB)^2_n=12.068 | C_par=0.0042
    k_re=10.0           : xi=0.8413-1.5460i | -g/w=1.8375 | (dn/dB)^2_n=38.426 | C_par=0.0009
    k_re=100            : xi=0.6817-2.0706i | -g/w=3.0375 | (dn/dB)^2_n=2380.813 | C_par=0.0000
    Overdamping crossing (-gamma/omega_r = 1) at k_perp*rho_e = 1.918
    Asymptotic A(xi_e)=0 formula at k_re=100: 0.6744-2.0886i (rel err=8.92e-03)  [PASS]
  Argument-principle zero count: N(-g/w<0.3, k=0.3)=1.00; N(-g/w<0.3, k_de=1)=0.00; N(-g/w<0.5, k=1,3,10)=(0.00,-0.00,-0.00); N(-g/w<0.7, k=1.5,5)=(0.00,-0.00)  [PASS]
  Adiabatic-ion vs 2-species GK max rel diff (k_re in [0.6, 1.75]): 3.32e-03  [PASS]

  (beta_e, tau) Phase Diagram & Howes (2008) Free-KAW Flux Survival (C_1^(3/2)*C_2 = 2 & 6):
    PSP mean (Mondal+25)   (b_e=0.40, tau= 1.0): xi_AMGM=0.458, -g/w(de=1,re=1,re=3)=(0.482,0.663,1.244), surv[C=2](re=1,3)=(4.43e-02,6.93e-04)
    PSP Fig 4c mean        (b_e=0.33, tau= 1.0): xi_AMGM=0.476, -g/w(de=1,re=1,re=3)=(0.462,0.674,1.245), surv[C=2](re=1,3)=(3.98e-02,6.05e-04)
    PSP low-beta_e         (b_e=0.20, tau= 1.0): xi_AMGM=0.518, -g/w(de=1,re=1,re=3)=(0.419,0.694,1.245), surv[C=2](re=1,3)=(2.85e-02,4.20e-04)
    PSP high-beta_e        (b_e=0.60, tau= 1.0): xi_AMGM=0.419, -g/w(de=1,re=1,re=3)=(0.533,0.636,1.237), surv[C=2](re=1,3)=(5.32e-02,9.08e-04)
    1 AU solar wind        (b_e=1.00, tau= 1.0): xi_AMGM=0.366, -g/w(de=1,re=1,re=3)=(0.602,0.602,1.215), surv[C=2](re=1,3)=(5.99e-02,1.21e-03)
    Low-b, tau=1           (b_e=0.05, tau= 1.0): xi_AMGM=0.604, -g/w(de=1,re=1,re=3)=(0.363,0.686,1.237), surv[C=2](re=1,3)=(9.90e-03,1.54e-04)
    Very low-b, tau=1      (b_e=0.01, tau= 1.0): xi_AMGM=0.659, -g/w(de=1,re=1,re=3)=(0.347,0.660,1.234), surv[C=2](re=1,3)=(3.19e-03,5.31e-05)
    Corona (low-b,hi-tau)  (b_e=0.02, tau= 5.0): xi_AMGM=1.267, -g/w(de=1,re=1,re=3)=(0.158,0.374,0.988), surv[C=2](re=1,3)=(9.92e-02,5.05e-03)
    Magnetosheath (CB17)   (b_e=0.04, tau=10.0): xi_AMGM=1.449, -g/w(de=1,re=1,re=3)=(0.107,0.340,0.947), surv[C=2](re=1,3)=(1.96e-01,1.20e-02)
  PSP fiducial C=6 survival: re=1 -> 8.72e-05, re=3 -> 3.33e-10  [PASS]

[3] Full Hot-Plasma Vlasov-Maxwell Benchmark, Whistler & Bernstein Audit
  VM vs GK convergence at k_re=1 (theta=89.9, 89.99, 89.999 deg): rel_diff = (1.96e-02, 1.95e-03, 2.05e-04)  [PASS]
  Whistler min(-g/w) at k*rho_e=1.0: 0.301 (theta=87 deg), (dn/dB)^2_n=0.0590
  Whistler min(-g/w) at k*rho_e=1.5: 0.505 (theta=87 deg), (dn/dB)^2_n=0.0547
  Whistler min(-g/w) at k*rho_e=2.0: 0.658 (theta=80 deg), (dn/dB)^2_n=0.0004
  Whistler min(-g/w) at k*rho_e=2.5: 0.800 (theta=83 deg), (dn/dB)^2_n=0.0021
  Electron Bernstein (n=1, k_re=1.0): w/Omega_e=1.7093, (dn/dB)^2_n=2.93e-07, w/(k_perp V_rl)~17.1
  Electron Bernstein (n=1, k_re=2.0): w/Omega_e=1.3900, (dn/dB)^2_n=1.83e-06, w/(k_perp V_rl)~6.9
  Electron Bernstein (n=1, k_re=3.0): w/Omega_e=1.2362, (dn/dB)^2_n=3.50e-04, w/(k_perp V_rl)~4.1

[4] Conditional Finite-(k_perp rho_e) EEC Closures & Closure-Spread Audit
  k_rhoe  k_de |  da(G)  C(G) | da(gw) C(gw) | da(gp) C(gp) | da(KAW) C(KAW) | max/min R
   0.632  1.00 | -0.560  0.62 |  0.134  1.15 |  0.033  2.24 |  -0.455 0.2311 |    1.994x
   1.000  1.58 | -0.853  0.91 | -0.373  1.14 | -0.287  2.54 |  -0.680 0.1744 |    1.906x
   1.500  2.37 | -1.354  1.21 | -1.030  1.29 | -1.006  3.35 |  -0.953 0.1035 |    1.994x
   2.000  3.16 | -1.851  1.23 | -1.617  1.26 | -2.045  3.21 |  -1.172 0.0520 |    1.879x
   3.000  4.74 | -1.980  1.08 | -1.852  1.09 | -1.991  2.38 |  -1.408 0.0155 |    1.618x
   5.000  7.91 | -1.959  1.02 | -1.893  1.02 | -1.951  2.14 |  -1.600 0.0042 |    1.552x
  10.000 15.81 | -1.975  1.01 | -1.946  1.01 | -1.964  2.04 |  -1.724 0.0009 |    1.515x
  25.000 39.53 | -1.989  1.00 | -1.978  1.00 | -1.982  2.01 |  -1.789 0.0001 |    1.503x
  Closure spread over SNR=50 window k_re in [0.63, 2.00]: abs R_B/n max/min = 1.994x (3 closures, peak at k=1.50), 2.277x (7 variants); normalized R/R(k_de) max/min = 1.661x  [PASS]
  Noise-free C_par separation at k_re=3.0 (EEC / linear KAW): Gibbs=69.9x, phase-mixed=153.6x  [PASS]
  Canonical-g_e r_par sensitivity (non-Maxwellian v_par spread): r_par=0.25->C_par(3)=2.180, r_par=0.50->C_par(3)=1.090, r_par=1.00->C_par(3)=0.545
  Noise-free chord Delta_alpha over k_de in [1, 4] (k_re in [0.63, 2.53]):
    Linear GK KAW=-0.856 | Gibbs=-1.210, g-wn=-0.807, g-pm(5 variants)=[-0.889, -0.898, -0.874, -0.925, -0.905]  [PASS]
  Squared cross-coherence gamma^2(dn_e, dB_par) (coherent linear KAW = 1.000):
    k_re= 0.63: Gibbs=0.501, g-wn=0.583, g-pm=0.809
    k_re= 1.00: Gibbs=0.422, g-wn=0.486, g-pm=0.689
    k_re= 2.00: Gibbs=0.169, g-wn=0.189, g-pm=0.232
    k_re= 3.00: Gibbs=0.065, g-wn=0.071, g-pm=0.085
    k_re= 5.00: Gibbs=0.022, g-wn=0.023, g-pm=0.036

[5] PSP SNR=50 Observational Degeneracy Test & Degeneracy-Breaking Predictions
  Mondal Fig. 5 benchmark: n(SNR=500,s=0.2)=-3.11 (pub: -3.09), B(SNR=50,s=0.2)=-4.67 (pub: -4.72)  [PASS]
  Fitted alpha_2,B at beta_e=0.40 (f_rhoe/f_de=1.58), PSP noise (observed: -3.78 +- 0.04):
    Linear GK KAW (total B)  : SNR=10->-3.45, SNR=50->-3.81 (k_re in [0.63,1.97]), SNR=500->-4.16 (k_re<3.48)
    Linear GK KAW (2c th=90) : SNR=10->-3.51, SNR=50->-3.90 (k_re in [0.63,1.91]), SNR=500->-4.25 (k_re<3.36)
    Gibbs W_eff^-1 [cond.]   : SNR=10->-3.56, SNR=50->-4.01 (k_re in [0.63,1.83]), SNR=500->-4.52 (k_re<3.03)
    g_e white-noise [cond.]  : SNR=10->-3.19, SNR=50->-3.73 (k_re in [0.63,2.07]), SNR=500->-4.31 (k_re<3.43)
    g_e phase-mixed [cond.]  : SNR=10->-3.15, SNR=50->-3.70 (k_re in [0.63,2.05]), SNR=500->-4.41 (k_re<3.30)
    Fluid iKAW (-11/3)       : SNR=10->-3.18, SNR=50->-3.38 (k_re in [0.63,2.39]), SNR=500->-3.49 (k_re<4.82)
  Fitted alpha_2,B at beta_e=0.33 (f_rhoe/f_de=1.74), PSP noise (observed: -3.78 +- 0.04):
    Linear GK KAW (total B)  : SNR=10->-3.43, SNR=50->-3.79 (k_re in [0.57,1.81]), SNR=500->-4.14 (k_re<3.19)
    Linear GK KAW (2c th=90) : SNR=10->-3.47, SNR=50->-3.86 (k_re in [0.57,1.76]), SNR=500->-4.23 (k_re<3.08)
    Gibbs W_eff^-1 [cond.]   : SNR=10->-3.55, SNR=50->-3.96 (k_re in [0.57,1.69]), SNR=500->-4.46 (k_re<2.81)
    g_e white-noise [cond.]  : SNR=10->-3.17, SNR=50->-3.67 (k_re in [0.57,1.92]), SNR=500->-4.24 (k_re<3.18)
    g_e phase-mixed [cond.]  : SNR=10->-3.12, SNR=50->-3.61 (k_re in [0.57,1.94]), SNR=500->-4.31 (k_re<3.10)

  Mondal Fig. 4(c) normalized |dn^2/dB^2| at f/f_de = [1.0, 1.74, 2.0, 3.0, 4.0] (beta_e=0.33):
    Observed mean (Fig. 4c):        [1.00, ~1.18, ~1.28, ~1.75, ~2.25]  (+-1sig at 4.0: [1.8, 3.0])
    Premature -16/3 (clean)         : [1.0, 2.35, 3.07, 6.87, 12.13]
    Linear GK KAW (noisy SNR=50)    : [1.0, 1.33, 1.44, 1.82, 1.91]
    Linear GK KAW (2c th=90, noisy) : [1.0, 1.37, 1.5, 1.96, 2.04]
    Fluid iKAW -11/3 (noisy SNR=50) : [1.0, 1.13, 1.16, 1.24, 1.24]
    Gibbs W_eff^-1 (noisy SNR=50)   : [1.0, 1.44, 1.6, 2.19, 2.32]
    g_e white-noise (noisy SNR=50)  : [1.0, 1.06, 1.13, 1.5, 1.78]
    g_e phase-mixed (noisy SNR=50)  : [1.0, 1.05, 1.09, 1.42, 1.82]
    g_e phase-mixed (2c th=90)      : [1.0, 1.03, 1.06, 1.35, 1.79]
  [DEGENERACY CONFIRMED]: Linear GK KAW (-3.79/-3.81, Fig. 4c=1.91) and conditional EEC closures
    (-3.61..-4.01, Fig. 4c=1.78..2.32) are indistinguishable at SNR=50.  [PASS]

  Degeneracy-Breaking Prediction 1: High-SNR fit over k_perp*rho_e >= 3.0 (beta_e=0.4, flat high-f floor):
    Linear GK KAW (log-corr.): 1e3->-4.05, 1e4->-4.54, 1e5->-4.77(k<10.6), 3e5->-4.83(k<13.2), 1e6->-4.88(k<16.7)
    Gibbs W_eff^-1           : 1e3->-4.25, 1e4->-4.83, 1e5->-5.06(k<8.7), 3e5->-5.12(k<10.7), 1e6->-5.16(k<13.4)
    g_e white-noise          : 1e3->-4.36, 1e4->-4.83, 1e5->-5.03(k<9.8), 3e5->-5.09(k<12.1), 1e6->-5.13(k<15.3)
    g_e phase-mixed          : 1e3->-4.39, 1e4->-4.88, 1e5->-5.07(k<9.4), 3e5->-5.13(k<11.6), 1e6->-5.16(k<14.6)
    Fluid iKAW (-11/3)       : 3e5->-3.58 | EEC closure spread at 3e5 shrinks to 0.04  [PASS]

  Degeneracy-Breaking Prediction 2: 3-axis Noisy C_par (isotropic noise limit = 0.500, beta_e=0.40):
    At k_perp*rho_e = 2.0 (f/f_de = 3.16):
      Linear GK KAW   : clean=0.052, SNR50=0.153, SNR200=0.083, SNR500=0.065, SNR1000=0.058, SNR3000=0.054
      Gibbs W_eff^-1  : clean=1.233, SNR50=0.894, SNR200=1.104, SNR500=1.175, SNR1000=1.203, SNR3000=1.223
      g_e white-noise : clean=1.263, SNR50=1.001, SNR200=1.175, SNR500=1.225, SNR1000=1.244, SNR3000=1.257
      g_e phase-mixed : clean=3.210, SNR50=1.863, SNR200=2.673, SNR500=2.967, SNR1000=3.083, SNR3000=3.167
    At k_perp*rho_e = 3.0 (f/f_de = 4.74):
      Linear GK KAW   : clean=0.016, SNR50=0.298, SNR200=0.141, SNR500=0.075, SNR1000=0.047, SNR3000=0.027
      Gibbs W_eff^-1  : clean=1.083, SNR50=0.594, SNR200=0.753, SNR500=0.884, SNR1000=0.963, SNR3000=1.037
      g_e white-noise : clean=1.090, SNR50=0.651, SNR200=0.841, SNR500=0.957, SNR1000=1.015, SNR3000=1.063
      g_e phase-mixed : clean=2.383, SNR50=0.787, SNR200=1.287, SNR500=1.710, SNR1000=1.973, SNR3000=2.223
    3-axis C_par cleanly separates opposite sides of 0.500 noise baseline by SNR>=200 (k=2) / SNR>=500 (k=3)  [PASS]

  Physical quasineutrality cutoff (k_perp lambda_De = 1, T_e~25 eV, b_e=0.4): k_perp*rho_e = 89.4  [PASS]

[6] Non-Maxwellian Electron VDF Audit (Bi-Maxwellian, Core-Halo & Strahl, Halekas+21)
  Stix bi-Maxwellian checks: firehose err=1.92e-04, electrostatic err=6.50e-11, GK-vs-VM max rel diff (12 pts)=2.46e-04  [PASS]
  Linear free-mode overdamping & Argument-Principle count (fixed beta_e=0.4, tau=1):
    Isotropic Maxwellian           : -g/w(de=1,re=1,2,3)=(0.4825,0.6635,1.0239,1.2442) | N(-g/w<0.5; k=1,3)=(0.00,-0.00)
    Bi-Max A_e=0.70 (T_perp<T_par) : -g/w(de=1,re=1,2,3)=(0.4722,0.6749,1.0797,1.3259) | N(-g/w<0.5; k=1,3)=(0.00,0.00)
    Bi-Max A_e=1.40 (T_perp>T_par) : -g/w(de=1,re=1,2,3)=(0.4877,0.6362,0.9526,1.1528) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
    Core+Halo (95/5, Th/Tc=6)      : -g/w(de=1,re=1,2,3)=(0.4451,0.6060,0.9341,1.1521) | N(-g/w<0.5; k=1,3)=(-0.00,-0.00)
    Core+Halo (90/10, Th/Tc=6)     : -g/w(de=1,re=1,2,3)=(0.4182,0.5625,0.8633,1.0805) | N(-g/w<0.5; k=1,3)=(-0.00,-0.00)
    Core(A=.85)+Halo(A=1.15) 95/5  : -g/w(de=1,re=1,2,3)=(0.4375,0.6023,0.9393,1.1670) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
  Core+Halo 95/5 linear KAW SNR=50 degeneracy check: alpha_2,B=-3.78 (k_re<2.00)  [PASS]
  Core+Halo GK field-eq residual: 1.52e-14; W_h-W_g err: 3.77e-15  [PASS]
  Conditional Core+Halo EEC susceptibility & Mondal SNR=50 slope (beta_e=0.40, tau=1):
    Single Maxwellian         : Gibbs(da=-1.210, a2B=-4.01, Cpar3=1.083, k2R50=0.6365 [asy=0.6400]) | g-wn(da=-0.807, a2B=-3.73, Cpar3=1.090)
    Core+Halo 95/5 (Th/Tc=6)  : Gibbs(da=-1.127, a2B=-3.95, Cpar3=1.116, k2R50=0.6251 [asy=0.6294]) | g-wn(da=-0.697, a2B=-3.65, Cpar3=1.127)
    Core+Halo 90/10 (Th/Tc=6) : Gibbs(da=-1.073, a2B=-3.92, Cpar3=1.150, k2R50=0.6194 [asy=0.6242]) | g-wn(da=-0.618, a2B=-3.59, Cpar3=1.168)
  Drifting Core+Halo+Strahl (J_par=0, beta_e=0.40, tau=1, both +-k_par):
    Nominal 3% @ +2.5vtc (+k_par)  : -g/w(de=1,re=1,2,3)=(0.4737,0.6361,0.9817,1.2244) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
    Nominal 3% @ +2.5vtc (-k_par)  : -g/w(de=1,re=1,2,3)=(0.3926,0.5488,0.8487,1.0463) | N(-g/w<0.5; k=1,3)=(0.00,-0.00)
    Strong  4% @ +3.5vtc (+k_par)  : -g/w(de=1,re=1,2,3)=(0.5032,0.6717,1.0447,1.3147) | N(-g/w<0.5; k=1,3)=(1.00,-0.00)
    Strong  4% @ +3.5vtc (-k_par)  : -g/w(de=1,re=1,2,3)=(0.3486,0.5081,0.7945,0.9771) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
    Drifting GK-vs-VM max rel diff (8 pts)=2.15e-04; strong-strahl k=1 beam root: xi=6.1265-2.9708i (-g/w=0.4849), (dn/dB)^2_n=0.0223, C_par=0.0132  [PASS]

[7] Quantitative Taylor's Hypothesis Scaling Audit (EEC vs Whistler/Bernstein)
  EEC at k_perp*rho_e= 1.0: (dn/n)_k=6.55e-03, omega_nl/(k_perp V_rl)=0.0655 (scales as k^(-2/3))
  EEC at k_perp*rho_e= 3.0: (dn/n)_k=1.82e-03, omega_nl/(k_perp V_rl)=0.0315 (scales as k^(-2/3))
  EEC at k_perp*rho_e=10.0: (dn/n)_k=4.46e-04, omega_nl/(k_perp V_rl)=0.0141 (scales as k^(-2/3))
  EEC at k_perp*rho_e=30.0: (dn/n)_k=1.24e-04, omega_nl/(k_perp V_rl)=0.0068 (scales as k^(-2/3))
  Taylor's hypothesis improves monotonically deeper into EEC (vs Bernstein w/(kV)~4-17)  [PASS]

==============================================================================
ALL ASSERTIONS PASSED in 6.70 s.
==============================================================================
```

## Sources

- S. Mondal, C. H. K. Chen, and D. Manzini, *The Nature of Turbulence at Sub-Electron Scales in the Solar Wind*, `arXiv:2509.17061` (v1 2025, v2 2026), <https://arxiv.org/abs/2509.17061>
- C. H. K. Chen, S. Boldyrev, Q. Xia, and J. C. Perez, *The Nature of Subproton Scale Turbulence in the Solar Wind*, Phys. Rev. Lett. **110**, 225002 (2013), `arXiv:1305.2950`, DOI: `10.1103/PhysRevLett.110.225002`, <https://arxiv.org/abs/1305.2950>
- A. A. Schekochihin, S. C. Cowley, W. Dorland, G. W. Hammett, G. G. Howes, E. Quataert, and T. Tatsuno, *Astrophysical Gyrokinetics: Kinetic and Fluid Turbulent Cascades in Magnetized Weakly Collisional Plasmas*, ApJS **182**, 310 (2009), `arXiv:0704.0044`, DOI: `10.1088/0067-0049/182/1/310`, <https://arxiv.org/abs/0704.0044>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *Astrophysical Gyrokinetics: Basic Equations and Linear Theory*, ApJ **651**, 590 (2006), `arXiv:astro-ph/0511812`, DOI: `10.1086/506172`, <https://arxiv.org/abs/astro-ph/0511812>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *A Model of Turbulence in Magnetized Plasmas: Implications for the Dissipation Range in the Solar Wind*, JGR **113**, A05103 (2008), `arXiv:0707.3147`, DOI: `10.1029/2007JA012665`, <https://arxiv.org/abs/0707.3147>
- G. G. Plunk, S. C. Cowley, A. A. Schekochihin, and T. Tatsuno, *Two-dimensional gyrokinetic turbulence*, `arXiv:0904.0243`, DOI: `10.1017/S002211201000371X`, <https://arxiv.org/abs/0904.0243>
- E. Camporeale and D. Burgess, *The Dissipation of Solar Wind Turbulent Fluctuations at Electron Scales*, ApJ **730**, 114 (2011), `arXiv:1101.6032`, DOI: `10.1088/0004-637X/730/2/114`, <https://arxiv.org/abs/1101.6032>
- J. M. TenBarge and G. G. Howes, *Current Sheets and Collisionless Damping in Kinetic Plasma Turbulence*, `arXiv:1304.2958`, DOI: `10.1088/2041-8205/771/2/L27`, <https://arxiv.org/abs/1304.2958>
- C. H. K. Chen and S. Boldyrev, *Nature of Kinetic Scale Turbulence in the Earth's Magnetosheath*, ApJ **842**, 122 (2017), `arXiv:1705.08558`, DOI: `10.3847/1538-4357/aa74e0`, <https://arxiv.org/abs/1705.08558>
- T. Passot, P. L. Sulem, and E. Tassi, *Electron-scale reduced fluid models with gyroviscous effects*, J. Plasma Phys. **83**, 715830402 (2017), `arXiv:1704.02576`, DOI: `10.1017/S0022377817000514`, <https://arxiv.org/abs/1704.02576>
- D. Grošelj, A. Mallet, N. F. Loureiro, and F. Jenko, *Fully Kinetic Simulation of 3D Kinetic Alfvén Turbulence*, Phys. Rev. Lett. **120**, 105101 (2018), `arXiv:1710.03581`, DOI: `10.1103/PhysRevLett.120.105101`, <https://arxiv.org/abs/1710.03581>
- T. Passot, P. L. Sulem, and E. Tassi, *Fluid and gyrofluid modeling of low-$\beta_e$ plasmas: phenomenology of kinetic Alfvén wave turbulence*, Phys. Plasmas **25**, 042107 (2018), `arXiv:1801.06120`, DOI: `10.1063/1.5022528`, <https://arxiv.org/abs/1801.06120>
- D. Grošelj, C. H. K. Chen, A. Mallet, R. Samtaney, K. Schneider, and F. Jenko, *Kinetic Turbulence in Astrophysical Plasmas: Waves and/or Structures?*, Phys. Rev. X **9**, 031037 (2019), `arXiv:1806.05741`, DOI: `10.1103/PhysRevX.9.031037`, <https://arxiv.org/abs/1806.05741>
- V. Roytershteyn, S. Boldyrev, G. L. Delzanno, C. H. K. Chen, D. Grošelj, and N. F. Loureiro, *Inertial Kinetic-Alfvén Turbulence*, `arXiv:1810.12428` (2018/2019), <https://arxiv.org/abs/1810.12428>
- C. H. K. Chen, K. G. Klein, and G. G. Howes, *Evidence for Electron Landau Damping in Space Plasma Turbulence*, Nature Commun. **10**, 740 (2019), `arXiv:1902.05785`, DOI: `10.1038/s41467-019-08435-3`, <https://arxiv.org/abs/1902.05785>
- J. S. Halekas, P. L. Whittlesey, D. E. Larson, D. McGinnis, S. D. Bale, et al., *Electron heat flux in the near-Sun environment*, Astron. Astrophys. **650**, A15 (2021), `arXiv:2010.10302`, DOI: `10.1051/0004-6361/202039256`, <https://arxiv.org/abs/2010.10302>
- G. Arrò, F. Califano, and G. Lapenta, *Spectral properties and energy transfer at kinetic scales in collisionless plasma turbulence*, Astron. Astrophys. **668**, A33 (2022), `arXiv:2112.12753`, DOI: `10.1051/0004-6361/202243352`, <https://arxiv.org/abs/2112.12753>

## Comparison with known results

- **Mondal, Chen & Manzini (`arXiv:2509.17061`, 2025/2026):** Measured PSP sub-electron slopes $\alpha_{2,n} = -3.20 \pm 0.03$ and $\alpha_{2,B} = -3.78 \pm 0.04$ (Fig. 1 high-SNR interval: $-3.39$ and $-4.40$) and normalized $|\delta\hat{n}^2/\delta\hat{b}^2|(f/f_{d_e})$ rising to $\approx 2.25$ ($\pm 1\sigma$ band $[1.8, 3.0]$) at $f/f_{d_e} = 4$. Their empirical Eq. (2) assumed an abrupt transition to $-16/3$ at $f_b \approx f_{d_e}$, predicting $\alpha_{2,B} = -4.72$ at $\mathrm{SNR}_B = 50, s = 0.2$ and estimating $\mathrm{SNR}_B \gtrsim 10^3$ to recover $-16/3$. **What is new here:** We show quantitatively that at $\mathrm{SNR}_B = 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$), **both** the linear GK KAW magnetic-to-density ratio ($\alpha_{2,B} = -3.79$ to $-3.81$, Fig. 4c ratio $1.91$) and finite-$k_\perp\rho_e$ electron-entropy-cascade closures (conditional span $\alpha_{2,B} \in [-4.01, -3.59]$, Fig. 4c ratio $1.78\text{--}2.32$) match the PSP observations and are statistically degenerate, whereas cold-electron fluid iKAW ($-11/3$) is too shallow ($-3.38$, ratio $1.24$). We revise the SNR needed to recover $-16/3$ within $5\%$ under the entropy-cascade closures upward by $100\text{--}300\times$ to $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$ (with fit restricted to $k_\perp\rho_e \ge 3$), demonstrate that linear-KAW polarization stays $\approx 0.25\text{--}0.30$ shallower even at $\mathrm{SNR}_B = 10^6$ due to its $\ln(k_\perp\rho_e)/k_\perp^2$ factor, and show that 3-axis $C_\parallel$ breaks the degeneracy at much lower $\mathrm{SNR}_B(f_{d_e}) \ge 200\text{--}1000$.
- **Schekochihin et al. (2009, `arXiv:0704.0044`) & Plunk et al. (2010, `arXiv:0904.0243`):** Derived the asymptotic $k_\perp\rho_e \gg 1$ scalings $E_n \propto k_\perp^{-10/3}$, $E_B \propto k_\perp^{-16/3}$ and the 2D electrostatic canonical-$g$ formalism without finite-$k_\perp\rho_e$ electromagnetic susceptibilities, $O(1)$ prefactors, $C_\parallel$, or $\delta n_e$–$\delta B_\parallel$ cross-coherence. **What is new here:** Closed-form finite-$k_\perp\rho_e$ magnetic susceptibilities, compressibility $C_\parallel$, and $\gamma^2(\delta n_e, \delta B_\parallel)$ formulas conditional on three explicit velocity-space closures (and multi-component core–halo generalizations), together with explicit quantification of the factor-of-$\sim 2$ closure uncertainty over $k_\perp\rho_e \in [0.63, 2.0]$ and its collapse for $k_\perp\rho_e \ge 3$.
- **Howes et al. (2006, 2008), Chen et al. (2013), Chen & Boldyrev (2017), Passot et al. (2017, 2018), Roytershteyn et al. (2019), & Halekas et al. (2021):** Characterized sub-ion KAWs, linear Landau damping, low-$\beta_e$/high-$\tau$ iKAWs, reduced fluid/gyrofluid closures, and near-Sun PSP electron VDFs. **What is new here:** Asymptotic free-mode gyrokinetic overdamping proof $-\gamma/\omega_r \sim \frac{2}{\pi}\ln[\frac{1+\tau}{2\tau}k_\perp\rho_e/\sqrt{\ln(k_\perp\rho_e)}]$, Argument-Principle and full Stix Vlasov–Maxwell verification across bi-Maxwellian/core–halo/drifting-strahl near-Sun VDFs, and the algebraic AM–GM bound $\max\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$ showing cold-electron iKAWs require both $\beta_e \ll 1$ and $\tau \gg 1$.
- **Camporeale & Burgess (2011, `arXiv:1101.6032`), TenBarge & Howes (2013, `arXiv:1304.2958`), Grošelj et al. (2018, 2019, `arXiv:1710.03581`, `arXiv:1806.05741`), & Arrò et al. (2022, `arXiv:2112.12753`):** Demonstrated in nonlinear kinetic simulations that current sheets and nonlinearly forced damped modes coexist with Landau damping at electron scales, reinforcing our explicit scope boundary that linear free-mode overdamping alone does not exclude nonlinearly driven electromagnetic fluctuations and that nonlinear 3D kinetic simulations are needed to validate any transition-zone velocity-space closure at $k_\perp\rho_e \sim 1$.
