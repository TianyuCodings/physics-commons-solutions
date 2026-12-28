# PC-756: Fluctuation composition across the electron-scale end of the solar-wind cascade

## Result

Within collisionless gyrokinetic and hot-plasma Vlasov–Maxwell theory—extended from isotropic Maxwellian electrons to realistic near-Sun bi-Maxwellian ($T_{\perp e}/T_{\parallel e} \in [0.7, 1.4]$), multi-component core–halo, and current-balanced drifting core–halo–strahl equilibria (Halekas et al. 2021, `arXiv:2010.10302`)—applied to the Parker Solar Probe (PSP) solar-wind parameters of Mondal, Chen & Manzini (`arXiv:2509.17061`: $\beta_i \simeq \beta_e \simeq 0.4$, $\tau \equiv T_i/T_e \simeq 1$, Fig. 4c interval mean $f_{\rho_e}/f_{d_e} \approx 1.74$ corresponding to $\beta_e \approx 0.33$–$0.40$), we establish four quantitative results that resolve the theoretical dichotomy posed in PC-000756 and close the $\approx 0.94$ spectral-slope discrepancy in `arXiv:2509.17061`:

1. **No weakly damped linear electromagnetic wave (KAW, iKAW, whistler, or inertial whistler) survives at or below $\rho_e$ for PSP parameters—whether electrons are isotropic Maxwellian, bi-Maxwellian ($A_e \in [0.7, 1.4]$), core–halo, or current-balanced drifting core–halo–strahl—nor asymptotically at $k_\perp\rho_e \gg 1$ for any $(\beta_e,\tau)$.**
   - Solving the collisionless linear adiabatic-ion gyrokinetic dispersion relation (verified to $3.32\times 10^{-3}$ against the full two-species mass-ratio system and to $2.05\times 10^{-4}$ against the full hot-plasma Vlasov–Maxwell dielectric tensor as $\theta \to 90^\circ$), the isotropic KAW branch at $\beta_e=0.4,\tau=1$ already has $-\gamma/\omega_r = 0.4825$ at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.632$), $0.6635$ at $k_\perp\rho_e = 1$, crosses critical overdamping $-\gamma/\omega_r = 1$ at $k_\perp\rho_e = 1.918$, and reaches $1.2442$ at $k_\perp\rho_e = 3$.
   - Generalizing to multi-component bi-Maxwellian and zero-net-current drifting core–halo–strahl electrons with the finite-Larmor-radius (FLR) parallel-Ampère firehose anisotropy term and Galilean species-rest-frame boost (cross-checked to $\le 2.46\times 10^{-4}$ across 12 stationary points and $\le 2.15\times 10^{-4}$ across 8 drifting points against the full non-relativistic Stix Vlasov–Maxwell tensor at $\theta=89.999^\circ$), across all six stationary near-Sun equilibria at fixed total $\beta_e=0.4,\tau=1$—isotropic, $A_e=0.70$, $A_e=1.40$, core–halo $95/5$ and $90/10$ ($T_h/T_c=6$), and anisotropic core–halo ($A_c=0.85, A_h=1.15$)—as well as nominal current-balanced drifting core–halo–strahl ($3\%$ strahl at $+2.5\,v_{\mathrm{th},c}$, $5\%$ halo, $92\%$ sunward-drifting core) in both $+k_\parallel$ and $-k_\parallel$ directions, the Argument Principle proves **zero** linear gyrokinetic roots with $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ or $3$ ($-\gamma/\omega_r \in [0.5488, 0.6749]$ at $k_\perp\rho_e=1$ and $[1.0463, 1.3259]$ at $k_\perp\rho_e=3$). Even under strong strahl ($4\%$ at $+3.5\,v_{\mathrm{th},c}$), the KAW branch stays heavily damped ($-\gamma/\omega_r = 0.6717/0.5081$ at $k_\perp\rho_e=1$ and $1.3147/0.9771$ at $k_\perp\rho_e=3$), and the lone additional fast strahl-beam mode entering $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e=1$ ($\xi_e = 6.1265 - 2.9708i$, $-\gamma/\omega_r = 0.4849$) is still heavily damped, pushed back above $0.5$ by $k_\perp\rho_e=3$ ($N=0$), and magnetic-dominated ($(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0223 \ll 1$, $C_\parallel = 0.0132$). For the isotropic baseline, there are zero roots with $-\gamma/\omega_r < 0.3$ for $k_\perp d_e \ge 1$ and zero with $-\gamma/\omega_r < 0.7$ for $k_\perp\rho_e \ge 1.5$. Asymptotically for all $(\beta_e,\tau)$, every linear gyrokinetic root connects to the electrostatic $A(\xi_e)=0$ Landau tower whose least-damped mode obeys $-\gamma/\omega_r \sim \frac{2}{\pi}\ln\!\left[\frac{1+\tau}{2\tau}k_\perp\rho_e/\sqrt{\ln(k_\perp\rho_e)}\right] \to \infty$ (verified to $0.89\%$ at $k_\perp\rho_e=100$).
   - By an algebraic AM–GM bound on the cold-electron iKAW phase speed, $\max_{k_\perp\rho_e>0}\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$, a weakly damped iKAW window requires **both** $\beta_e \ll 1$ and $\tau \gg 1$; at $\tau=1$ it is bounded above by $1/\sqrt{2}=0.707<1$ for all $\beta_e$, and even at $\beta_e\ll 1,\tau\gg 1$ it re-enters $\xi_e < (k_\perp\rho_e)^{-1} \le 1$ at $k_\perp\rho_e \sim 1$. Under the Howes et al. (2008) cascade balance, the surviving KAW energy flux at $\beta_e=0.4,\tau=1$ is $\epsilon_{\mathrm{KAW}}/\epsilon_0 = 4.43\%$ at $k_\perp\rho_e=1$ and $6.93\times 10^{-4}$ at $k_\perp\rho_e=3$ for $C_1^{3/2}C_2=2$ ($8.72\times 10^{-5}$ and $3.33\times 10^{-10}$ at fiducial $C_1^{3/2}C_2=6$).
   - In the full hot-plasma Vlasov–Maxwell system at $\beta_e=0.4,\tau=1$, whistlers across all angles $\theta\in[1^\circ,87^\circ]$ satisfy $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with normalized density-to-magnetic power $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$ ($\le 0.0021$ for $k\rho_e \ge 2$), incompatible with the observed $|\delta\hat{n}^2/\delta\hat{b}^2|>1$. Electron Bernstein modes ($n=1$) lie above $f_{ce}$ ($\omega/\Omega_e = 1.24$–$1.71$), violate Taylor's hypothesis ($\omega/(k_\perp V_{\mathrm{rl}})\sim 4$–$17$), and have $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$.

2. **The shallower magnetic spectrum observed by PSP over $k_\perp d_e \in [1, 4]$ ($k_\perp\rho_e \in [0.63, 2.53]$) is a direct, zero-free-parameter consequence of finite-$k_\perp\rho_e$ gyrokinetic magnetic susceptibility in the electron entropy cascade itself—NOT residual undamped waves.**
   - From the collisionless electron-scale gyrokinetic field equations and conserved generalized free energy $W$ (valid for all $k_\perp\rho_e > 0$ when $k_\perp\rho_i \gg 1$), we derive closed-form finite-$k_\perp\rho_e$ magnetic-to-density susceptibilities $R_{B/n}(k_\perp\rho_e) = \langle|\delta\mathbf{B}/B_0|^2\rangle/\langle|\delta n_e/n_0|^2\rangle$ under (i) gyrokinetic free-energy equipartition ($W_{\mathrm{eff}}^{-1}$), (ii) canonical-$g_e$ white-noise field inversion, and (iii) phase-mixed canonical-$g_e$ distributions ($\ell_v = c_v / (k_\perp\rho_e)$ across exponential, Gaussian, and Lorentzian kernels), together with their closed-form multi-component core–halo generalizations.
   - Over the PSP sub-electron fitting range $k_\perp d_e \in [1, 4]$ ($k_\perp\rho_e \in [0.63, 2.53]$), finite-$k_\perp\rho_e$ Bessel/FLR physics (the slow turnover of $2\tilde{v}_\perp^2 J_1(k_\perp\rho_e\tilde{v}_\perp)/(k_\perp\rho_e\tilde{v}_\perp)$ and $\Gamma_1(\alpha_e)$ in $\delta B_\parallel$, inertial-FLR screening $k_\perp^2\rho_e^2 + \beta_e\Gamma_0(\alpha_e)$ in $\delta B_\perp$, and $1 + Z/\tau - \Gamma_0(\alpha_e)$ in quasineutrality) flattens the noise-free spectral-index difference $\Delta\alpha = d\ln(E_B/E_n)/d\ln k_\perp$ from the asymptotic $-2.00$ to **$-1.210$** (Gibbs $W_{\mathrm{eff}}^{-1}$), **$-0.807$** (canonical-$g_e$ white-noise), and **$-0.874$ to $-0.925$** (phase-mixed $g_e$). Adding a realistic near-Sun suprathermal halo ($5$–$10\%$, $T_h/T_c=6$) shifts the colder-core gyroradius transition upward in $k_\perp\rho_{\mathrm{eff}}$, flattening the chord $\Delta\alpha$ slightly further to **$-1.127$ to $-1.073$** (Gibbs) and **$-0.697$ to $-0.618$** (canonical-$g_e$).
   - Replacing only Mondal et al.'s premature $-16/3$ break at $f_b \approx f_{d_e}$ with these zero-free-parameter susceptibilities under Mondal et al.'s PSP noise-floor protocol ($\mathrm{SNR}_B = 50$ at $f_{d_e}$, which reproduces Mondal et al.'s Fig. 5 benchmark: $-3.11$ vs $-3.09$ for $n$ and $-4.67$ vs $-4.72$ for $B$) shifts the predicted fitted slope from $-4.67$ to **$-3.96$ to $-4.01$** (Gibbs $W_{\mathrm{eff}}^{-1}$, or **$-3.92$ to $-3.95$** with a $5$–$10\%$ halo) and **$-3.61$ to $-3.73$** (canonical $g_e$, or **$-3.59$ to $-3.65$** with halo) across $\beta_e \in [0.33, 0.40]$—**tightly bracketing the observed 76-interval mean $\alpha_{2,B} = -3.78 \pm 0.04$**, spanning $[-3.12, -4.52]$ across $\mathrm{SNR}_B \in [10, 500]$ (matching Fig. 3b and Fig. 1's $-4.40$), and simultaneously bracketing the observed normalized $|\delta\hat{n}^2/\delta\hat{b}^2|(f/f_{d_e})$ curve in Mondal et al. Fig. 4(c).

3. **Asymptotic convergence to $-16/3$, monotonic Taylor-hypothesis validity, and true SNR threshold for future missions:**
   - In the near-Sun solar wind ($0.15$–$0.2\,\mathrm{au}$, $T_e \sim 25\,\mathrm{eV}$, $\beta_e \simeq 0.4$), the Debye cutoff $k_\perp\lambda_{De}=1$ lies at $k_\perp\rho_e = \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$ (below the collisional cutoff), leaving a $\sim 1.5$-decade collisionless quasineutral window $k_\perp\rho_e \in [3, 90]$ where the electron entropy cascade genuinely steepens to $R_{B/n} \propto (k_\perp\rho_e)^{-2}$ ($E_B \propto k_\perp^{-16/3}$ for $E_n \propto k_\perp^{-10/3}$) for both single-Maxwellian and multi-component core–halo electrons. Moreover, under $E_n \propto k_\perp^{-10/3}$, the nonlinear Taylor-hypothesis ratio $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) = (v_{\mathrm{th},e}/V_{\mathrm{rl}})(k_\perp\rho_e)^{1/2}(\delta n_k/n_0)$ scales as $(k_\perp\rho_e)^{-2/3}$ (dropping from $0.0655$ at $k_\perp\rho_e=1$ to $0.0315$ at $3$, $0.0141$ at $10$, and $0.0068$ at $30$), so Taylor's hypothesis improves monotonically deeper into the cascade.
   - However, because finite-$k_\perp\rho_e$ flattening persists up to $k_\perp\rho_e \approx 3$–$5$, **measuring $\alpha_B$ within $5\%$ of $-16/3$ ($\alpha_B \le -5.07$) requires (i) fitting only $k_\perp\rho_e \ge 3$ and (ii) $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1$–$3 \times 10^5$** (giving $\alpha_B = -5.09$ to $-5.13$ at $\mathrm{SNR}_B = 3\times 10^5$, whereas $\mathrm{SNR}_B = 10^3$ yields only $-4.25$ to $-4.39$), revised upward by $\sim 100$–$300\times$ relative to Mondal et al.'s $10^3$ estimate.

4. **Order-$10^2$ model-discriminating observable ($C_\parallel \equiv |\delta B_\parallel|^2/|\delta B_\perp|^2$ at $k_\perp\rho_e \in [1.5, 5]$):**
   - Residual linear KAW/iKAW modes predict $C_\parallel$ **collapses** toward zero ($0.231 \to 0.174 \to 0.052 \to 0.0155 \to 0.0042$ at $k_\perp\rho_e = 0.632, 1, 2, 3, 5$).
   - The electron entropy cascade predicts $C_\parallel$ **rises above unity** ($C_\parallel = 1.083$ for single-Maxwellian Gibbs/$g_e$-white-noise, $1.116$–$1.168$ with a $5$–$10\%$ suprathermal halo, and $2.381$ for phase-mixed $g_e$ at $k_\perp\rho_e=3$, approaching $C_\parallel \to 1$–$2$ as $k_\perp\rho_e \to \infty$ even for arbitrary core–halo equilibria)—a **$70\times$ to $154\times$ separation at $k_\perp\rho_e=3$** cleanly measurable with a 3-axis magnetometer well below the $\mathrm{SNR}\sim 10^5$ threshold needed for $-16/3$ slope fitting.

## Claim

partial result

## Which open part

PC-000756 poses a combined theoretical and observational question: once high-SNR measurements probe $k_\perp\rho_e \gg 1$ and resolve electron velocity-space structure, (a) does the true sub-electron magnetic spectrum steepen to the $-16/3$ electron-entropy-cascade scaling, or (b) do residual weakly damped electromagnetic fluctuations (such as persistent KAW/iKAW modes) near and below $\rho_e$ genuinely sustain a shallower magnetic spectrum (as observed over $k_\perp\rho_e \lesssim 3$ in Mondal et al., `arXiv:2509.17061`)?

This submission resolves the **collisionless kinetic and gyrokinetic theoretical part** of PC-000756—proving linear-mode overdamping across all branches at PSP parameters (including bi-Maxwellian temperature anisotropy, multi-component core–halo, and zero-net-current drifting core–halo–strahl electron VDFs) and asymptotically for $k_\perp\rho_e \gg 1$, deriving closed-form finite-$k_\perp\rho_e$ magnetic susceptibilities of the electron entropy cascade under Gibbs free-energy equipartition and canonical-$g_e$ inversion (for both single-Maxwellian and core–halo equilibria), quantitatively explaining both the measured magnetic slope ($-3.78 \pm 0.04$) and Fig. 4(c) ratio curve of `arXiv:2509.17061`, verifying monotonic Taylor-hypothesis validity, and establishing quantitative SNR and $C_\parallel$ predictions for $k_\perp\rho_e \gg 1$. It is classified as a `partial result` rather than a `full solution` because final empirical confirmation still requires (i) future high-SNR 3-axis sub-$\rho_e$ spacecraft measurements ($\mathrm{SNR}_B(f_{d_e}) \gtrsim 10^5$ for $-16/3$ or $\sim 10^2$–$10^3$ for the $C_\parallel$ test) and direct electron velocity-space diagnostics, and (ii) fully nonlinear 3D kinetic simulations testing intermittent sub-$\rho_e$ current sheets/reconnection, strongly non-gyrotropic/kappa electron distributions, and nonlinear phase-mixing suppression at realistic mass ratio down to $k_\perp\rho_e \gtrsim 10$.

## Derivation

### 1. Conventions and Collisionless Electron-Scale Gyrokinetic System ($k_\perp\rho_i \gg 1$)
We adopt the standard astrophysical gyrokinetic conventions of Howes et al. (2006) and Schekochihin et al. (2009) for a hydrogen plasma ($Z=1$, $q_i=-q_e=e$, $n_{0i}=n_{0e}=n_0$): $v_{\mathrm{th},s} = \sqrt{2T_{0s}/m_s}$, $\rho_s = v_{\mathrm{th},s}/\Omega_s$, $d_s = c/\omega_{ps}$, $\beta_s = 8\pi n_0 T_{0s}/B_0^2 = \rho_s^2/d_s^2$, $\tau = T_{0i}/T_{0e} = \beta_i/\beta_e$, $\alpha_s = (k_\perp\rho_s)^2/2$, $\Gamma_0(\alpha) = I_0(\alpha)e^{-\alpha}$, $\Gamma_1(\alpha) = [I_0(\alpha)-I_1(\alpha)]e^{-\alpha}$, $\Gamma_2(\alpha) = 2\Gamma_1(\alpha)$, and plasma dispersion function $Z(\xi) = \pi^{-1/2}\int_L dx\,e^{-x^2}/(x-\xi) = i\sqrt{\pi}\,w(\xi)$. At PSP electron scales ($k_\perp\rho_e \ge 0.6$, $\tau \simeq 1$, $m_i/m_e = 1836.15$), $k_\perp\rho_i = \sqrt{\tau m_i/m_e}\,k_\perp\rho_e \ge 25.7$, so $\alpha_i \ge 330$ and $\Gamma_0(\alpha_i) \le 0.022$. Thus ions respond adiabatically, $\delta n_i/n_0 = -(Z/\tau)(e\phi/T_e)$, which we verify numerically agrees with the full two-species gyrokinetic dispersion relation to within $3.32\times 10^{-3}$ for $k_\perp\rho_e \in [0.6, 1.75]$.

In this regime, the adiabatic-ion electron-scale gyrokinetic field equations (Schekochihin et al. 2009, Eqs. 243–245) hold for **arbitrary** $k \equiv k_\perp\rho_e \in (0,\infty)$:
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

### 2. Linear Collisionless Overdamping Theorem, AM–GM iKAW Bound, Non-Maxwellian VDF Extension, and Full Vlasov–Maxwell Mode Audit

#### 2.1 Adiabatic-Ion Gyrokinetic Dispersion & $k_\perp\rho_e \to \infty$ No-Go Theorem
Setting $\Gamma_0(\alpha_i)=\Gamma_1(\alpha_i)=0$ in Howes et al. (2006) Eqs. (28)–(33) and (C22) eliminates $m_i/m_e$ identically when written in terms of $\xi_e = \omega/(|k_\parallel|v_{\mathrm{th},e})$ via $\alpha_i/\overline{\omega}^2 = \alpha_e\tau/(\beta_e\xi_e^2)$:
$$
\mathcal{D}_{\mathrm{GK}}(\xi_e; k, \beta_e, \tau) \equiv \left[\frac{\alpha_e\tau}{\beta_e}A + \xi_e^2(B^2 - AB)\right]\left(\frac{2A}{\tau\beta_e} - AD + C^2\right) - \xi_e^2(AE + BC)^2 = 0,
\tag{5}
$$
with $A = 1 + \tau[1 + \Gamma_0(\alpha_e)\xi_e Z(\xi_e)]$, $B = 1 + \tau[1-\Gamma_0(\alpha_e)]$, $C = -\Gamma_1(\alpha_e)\xi_e Z(\xi_e)$, $D = (2/\tau)\Gamma_1(\alpha_e)\xi_e Z(\xi_e)$, and $E = -\Gamma_1(\alpha_e)$. Because $\mathcal{D}_{\mathrm{GK}}$ is an entire function of $\xi_e \in \mathbb{C}$, the Argument Principle $(2\pi i)^{-1}\oint (\mathcal{D}'_{\mathrm{GK}}/\mathcal{D}_{\mathrm{GK}})\,d\xi_e$ counts its zeros rigorously in any closed region.

**Proof of asymptotic overdamping ($k_\perp\rho_e \gg 1$) for arbitrary $(\beta_e,\tau)$:** As $k \to \infty$, $\Gamma_0(\alpha_e) \sim (\sqrt{\pi}k)^{-1}$ and $\Gamma_1(\alpha_e) \sim (\sqrt{\pi}k^3)^{-1}$. Suppose a weakly damped root ($|\mathrm{Im}\,\xi_e| \le \mathrm{Re}\,\xi_e$) existed.
- *Case 1 ($|\xi_e| \gg 1$):* Then $\xi_e Z(\xi_e) \simeq -1 - \frac{1}{2\xi_e^2}$, so $A \simeq B - \tau\Gamma_0/(2\xi_e^2)$, $AE+BC \simeq O(\Gamma_1/\xi_e^2)$, the second factor is $2B/(\tau\beta_e) + (2B/\tau)\Gamma_1 + \Gamma_1^2 > 0$, and the first factor is $\tau B[\alpha_e/\beta_e + \Gamma_0/2] > 0$: strictly positive, no cancellation possible.
- *Case 2 ($|\xi_e| = O(1)$ with $\mathrm{Im}\,\xi_e \ge -\mathrm{Re}\,\xi_e$):* On the upper half-plane and near the real axis, $|\xi_e Z(\xi_e)| = O(1)$, so $A = 1+\tau + O(k^{-1}) > 1$ and the first factor scales as $(\alpha_e\tau/\beta_e)(1+\tau) \propto k^2 \to +\infty$, which cannot vanish.

Hence every root for $k_\perp\rho_e \gg 1$ must force $A(\xi_e) \to 0$, i.e. $\xi_e Z(\xi_e) = -K$ with $K \equiv (1+\tau)/[\tau\Gamma_0(\alpha_e)] \sim \frac{1+\tau}{\tau}\sqrt{\pi}\,k \gg 1$. In the lower half-plane $\xi_e = x - i y$ ($y > x > 0$), $Z(\xi_e) = 2i\sqrt{\pi}e^{-\xi_e^2} - Z(-\xi_e) \sim 2i\sqrt{\pi}e^{(y^2-x^2)+2ixy} - \xi_e^{-1}$, giving
$$
2i\sqrt{\pi}(x - iy)e^{(y^2-x^2) + 2ixy} \simeq -(K - 1).
\tag{6}
$$
Matching phase and modulus yields $2xy = \frac{\pi}{2} + \arctan(y/x) + 2\pi m$ ($m=0,1,2,\dots$) and $y^2 - x^2 = \ln\!\left[(K-1)/(2\sqrt{\pi}\sqrt{x^2+y^2})\right]$. The least-damped ($m=0$) branch therefore satisfies
$$
y \sim \sqrt{\ln\!\left(\frac{1+\tau}{2\tau}\,k_\perp\rho_e\right)}, \qquad x \sim \frac{\pi}{2\sqrt{\ln\!\left(\frac{1+\tau}{2\tau}\,k_\perp\rho_e\right)}}, \qquad -\frac{\gamma}{\omega_r} = \frac{y}{x} \sim \frac{2}{\pi}\ln\!\left(\frac{1+\tau}{2\tau}\frac{k_\perp\rho_e}{\sqrt{\ln(k_\perp\rho_e)}}\right) \to +\infty.
\tag{7}
$$
On this same linear eigenmode as $k \to \infty$, row 2 of Howes et al. (2006) Eq. (C22) yields $|\delta B_\perp/\delta n_e|^2 \sim (1+\tau)^2\beta_e^2|\xi_e|^2/k^2 \propto \ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ and $C_\parallel = |\delta B_\parallel|^2/|\delta B_\perp|^2 \propto (k_\perp\rho_e)^{-2} \to 0$.

#### 2.2 Algebraic AM–GM Upper Bound on iKAW Phase Speed
In the cold-electron iKAW dispersion relation of Chen & Boldyrev (2017, Eq. A10),
$$
\left(\xi_e^{\mathrm{iKAW}}\right)^2 = \frac{k_\perp^2 d_e^2}{\beta_e(1 + k_\perp^2 d_e^2)(1 + 2/\beta_i + k_\perp^2 d_e^2)} = \frac{k^2}{(\beta_e + k^2)(\beta_e + 2/\tau + k^2)},
\tag{8}
$$
where $k = k_\perp\rho_e$ and $\beta_i = \tau\beta_e$. Applying the AM–GM inequality to the denominator $(\beta_e + k^2)(\beta_e + 2/\tau + k^2) = k^2\left[\frac{\beta_e(\beta_e+2/\tau)}{k^2} + k^2 + 2\beta_e + \frac{2}{\tau}\right] \ge k^2\left(\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau}\right)^2$ gives the global upper bound
$$
\max_{k_\perp\rho_e > 0}\xi_e^{\mathrm{iKAW}} = \frac{1}{\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau}}, \qquad \text{attained at } k_\perp\rho_e = \left[\beta_e\left(\beta_e + \frac{2}{\tau}\right)\right]^{1/4}.
\tag{9}
$$
Weak electron Landau damping of an iKAW requires $\xi_e \gg 1$, which by Eq. (9) demands **both** $\beta_e \ll 1$ **and** $\tau \gg 1$. For $\tau = 1$, $\max \xi_e^{\mathrm{iKAW}} \le 1/\sqrt{2} = 0.707$ even as $\beta_e \to 0$ (and $= 0.458$ at PSP $\beta_e = 0.4$; the warm-electron kinetic solution has $\max\mathrm{Re}\,\xi_e = 0.936 < 1$). Moreover, for *any* $(\beta_e,\tau)$, Eq. (8) obeys $\xi_e^{\mathrm{iKAW}} < (k_\perp\rho_e)^{-1}$, forcing Landau damping at $k_\perp\rho_e \sim 1$.

#### 2.3 Multi-Component Bi-Maxwellian & Core–Halo Gyrokinetic Dispersion Audit
Near-Sun PSP electron VDFs comprise an anisotropic bi-Maxwellian thermal core plus a hotter suprathermal halo (and field-aligned strahl; Halekas et al. 2021, `arXiv:2010.10302`). Representing the equilibrium as a sum of bi-Maxwellian components $a$ with density fractions $f_a$ ($\sum_a f_a = 1$) and temperatures $\theta_{\parallel a} = T_{\parallel a}/T_{\mathrm{ref}}$, $\theta_{\perp a} = T_{\perp a}/T_{\mathrm{ref}}$, $A_a = \theta_{\perp a}/\theta_{\parallel a}$ (normalized to fixed total effective temperature $\sum_a f_a(\theta_{\parallel a} + 2\theta_{\perp a})/3 = 1$, so $\beta_e = 0.4, \tau = 1$), taking the $\omega/\Omega_e \to 0, k_\parallel/k_\perp \to 0$ limit of the full Stix (1992) bi-Maxwellian hot-plasma dielectric tensor yields the symmetric $3\times 3$ adiabatic-ion gyrokinetic matrix $\mathbf{M}(\xi_e; k)$ with entries ($\alpha_a = \frac{1}{2}k^2\theta_{\perp a}$, $\xi_a = \xi_e/\sqrt{\theta_{\parallel a}}$, $xZ_a \equiv \xi_a Z(\xi_a)$):
$$
M_{00} = \frac{1}{\tau} + \sum_a\left[\frac{f_a}{\theta_{\perp a}}(1 - \Gamma_0(\alpha_a)) + \frac{f_a}{\theta_{\parallel a}}\Gamma_0(\alpha_a)(1 + xZ_a)\right], \qquad
M_{01} = -\sum_a\frac{f_a}{\theta_{\parallel a}}\Gamma_0(\alpha_a)(1 + xZ_a),
\tag{5b}
$$
$$
M_{02} = -\sum_a f_a\Gamma_1(\alpha_a)\left[A_a(1 + xZ_a) - 1\right], \quad
M_{12} = +\sum_a f_a\Gamma_1(\alpha_a) A_a(1 + xZ_a), \quad
M_{22} = -\frac{2}{\beta_e} + 2\sum_a f_a\theta_{\perp a}\Gamma_1(\alpha_a)\left[A_a(1 + xZ_a) - 1\right],
$$
$$
M_{11} = -M_{01} - \frac{1}{\xi_e^2}\left[\frac{k^2}{2\beta_e} + \frac{1}{2}\sum_a f_a\left(1 - \frac{1}{A_a}\right)(1 - \Gamma_0(\alpha_a))\right],
$$
where the second term in $M_{11}$ is the FLR parallel-Ampère firehose anisotropy correction (recovering $\frac{k^2}{2\beta_e}[1 + \frac{\beta_e}{2}\sum_a f_a(\theta_{\perp a} - \theta_{\parallel a})]$ as $k\to 0$). Cross-checking against the full Stix bi-Maxwellian Vlasov–Maxwell tensor (itself verified against the MHD Alfvén firehose dispersion relation to $1.92\times 10^{-4}$ and the analytical bi-Maxwellian electrostatic response to $6.50\times 10^{-11}$) across 12 test points (`A=0.7, 1.4`, `Core+Halo 92/8`, `Core A=0.85 + Halo A=1.15` at $k\in\{0.5, 1.0, 2.0\}$ and $\theta = 89.999^\circ$) yields a maximum relative discrepancy of $2.46\times 10^{-4}$.

To incorporate an antisunward field-aligned electron strahl balanced by a sunward core drift ($\sum_a f_a v_{da} = 0$, $J_{\parallel 0} = 0$), each drifting component contributes $\mathbf{M}_a(\xi_e) = \mathbf{T}_a^T \mathbf{M}_a^{\mathrm{rest}}(\xi_e - v_{da}) \mathbf{T}_a$ with the Galilean potential-basis transform $\mathbf{T}_a = \left(\begin{smallmatrix} 1 & -v_{da}/\xi_e & 0 \\ 0 & 1 - v_{da}/\xi_e & 0 \\ 0 & 0 & 1 \end{smallmatrix}\right)$ (and analogously $\boldsymbol{\chi}_a = (\omega'_a/\omega)\mathbf{G}_{J,a}\boldsymbol{\chi}_a^{\mathrm{rest}}(\omega'_a)\mathbf{G}_{E,a}$ in the full Stix tensor), verified to $\le 2.15\times 10^{-4}$ across 8 drifting test points ($+k_\parallel$ and $-k_\parallel$ at $k=1,2$). Applying the Argument Principle to the pole-free determinant $\xi_e^2\det\mathbf{M}$ confirms **zero** roots with $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ or $3$ across all six stationary equilibria ($-\gamma/\omega_r \in [0.5625, 0.6749]$ at $k_\perp\rho_e = 1$ and $[1.0805, 1.3259]$ at $k_\perp\rho_e = 3$) and across nominal drifting core–halo–strahl ($3\%$ strahl at $+2.5\,v_{\mathrm{th},c}$, $5\%$ halo, $92\%$ core; $-\gamma/\omega_r = 0.6361/0.5488$ at $k_\perp\rho_e=1$ and $1.2244/1.0463$ at $k_\perp\rho_e=3$ for $\pm k_\parallel$). Even under strong strahl ($4\%$ at $+3.5\,v_{\mathrm{th},c}$), the lone beam root entering $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ ($\xi_e = 6.1265 - 2.9708i$, $-\gamma/\omega_r = 0.4849$) is pushed back outside by $k_\perp\rho_e = 3$ ($N=0$) and is magnetic-dominated ($(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0223 \ll 1$, $C_\parallel = 0.0132$).

#### 2.4 Full Hot-Plasma Vlasov–Maxwell Audit (Whistlers & Electron Bernstein Modes)
To rule out high-frequency non-gyrokinetic electromagnetic modes ($\omega \gtrsim \Omega_i$ up to $\omega \gtrsim \Omega_e$), we solve $\det[\mathbf{n}\mathbf{n} - n^2\mathbf{I} + \mathbf{K}(\omega,\mathbf{k})] = 0$ using the standard non-relativistic isotropic Maxwellian hot-plasma dielectric tensor summing $N_{\mathrm{harm}} = 15$–$20$ electron cyclotron harmonics (with unmagnetized Maxwellian ions at $k_\perp\rho_i \gg 1$ and $v_{\mathrm{th},e}/c = 0.01$). As $\theta \to 90^\circ$ at $k_\perp\rho_e = 1$, this full Vlasov–Maxwell root converges linearly in $\cot\theta$ to the adiabatic-ion gyrokinetic root (`rel_diff = 1.96e-2, 1.95e-3, 2.05e-4` at $\theta = 89.9^\circ, 89.99^\circ, 89.999^\circ$). Scanning whistlers across $\theta \in [1^\circ, 87^\circ]$ at $\beta_e = 0.4, \tau = 1$ yields $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$ ($\le 0.0021$ for $k\rho_e \ge 2$). First-band electron Bernstein modes at $\theta = 89.9^\circ$ have $\omega/\Omega_e = 1.71, 1.39, 1.24$ at $k_\perp\rho_e = 1, 2, 3$ (above $f_{ce} \sim 2.2\,\mathrm{kHz}$, outside PSP's broadband $f \lesssim 1\,\mathrm{kHz}$ fit window, violating Taylor's hypothesis with $\omega/(k_\perp V_{\mathrm{rl}}) \sim 4$–$17$, and magnetic-dominated with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$).

### 3. Finite-$k_\perp\rho_e$ Magnetic Susceptibility of the Electron Entropy Cascade

#### 3.1 Gyrokinetic Free-Energy Equipartition ($W_{\mathrm{eff}}^{-1}$)
At fixed Fourier wavenumber $\mathbf{k}$, decompose $h_{e,\mathbf{k}}(\mathbf{v}) = h_e^{\mathrm{proj}} + h_e^\perp$ into the 3-dimensional subspace $\mathrm{span}\{\psi_0, \psi_\parallel, \psi_\perp\}$ defined by the field-equation kernels $\psi_0 = J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\parallel = \tilde{v}_\parallel J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\perp = 2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}F_{0e}$, and its orthogonal complement $h_e^\perp$ under the free-energy inner product $\langle f_1, f_2\rangle = n_0^{-1}\int d^3\mathbf{v}\,f_1^* f_2 / F_{0e}$. By the standard Weber–Sonine Bessel integrals (Howes et al. 2006, Eq. C14), the $3\times 3$ Gram matrix is block-diagonal between even- and odd-$\tilde{v}_\parallel$ sectors:
$$
G = \begin{pmatrix} \Gamma_0 & 0 & \Gamma_1 \\ 0 & \frac{1}{2}\Gamma_0 & 0 \\ \Gamma_1 & 0 & 2\Gamma_1 \end{pmatrix}, \qquad \det G_{\mathrm{even}} = \Gamma_1(2\Gamma_0 - \Gamma_1) > 0\quad \forall \alpha_e \ge 0.
\tag{10}
$$
Equations (1)–(3) fix the projections $\langle\psi_0, h_e\rangle = -s\tilde{\phi}$, $\langle\psi_\perp, h_e\rangle = -b\tilde{B}_\parallel$, and $\langle\psi_\parallel, h_e\rangle = (i k/\beta_e)\tilde{B}_\perp$, where $s \equiv 1 + Z/\tau$ and $b \equiv 2/\beta_e$. Substituting $h_e = h_e^{\mathrm{proj}} + h_e^\perp$ into Eq. (4) decouples $h_e^\perp$ identically and yields the effective field free energy $W_{\mathrm{eff}} = \frac{n_0 T_e}{2}\sum_\mathbf{k}\left[\mathbf{x}_{\mathrm{even}}^\dagger H_{\mathrm{even}}\mathbf{x}_{\mathrm{even}} + H_{B_\perp}|\tilde{B}_\perp|^2\right]$, where $\mathbf{x}_{\mathrm{even}} = (\tilde{\phi}, \tilde{B}_\parallel)^T$, $H_{B_\perp} = b\left(1 + \frac{k^2}{\beta_e\Gamma_0}\right)$, and
$$
H_{\mathrm{even}} = \begin{pmatrix} s & 0 \\ 0 & b \end{pmatrix} G_{\mathrm{even}}^{-1}\begin{pmatrix} s & 0 \\ 0 & b \end{pmatrix} + \begin{pmatrix} -s & 0 \\ 0 & b \end{pmatrix} = \frac{1}{2\Gamma_0 - \Gamma_1}\begin{pmatrix} s(2s - 2\Gamma_0 + \Gamma_1) & -s b \\ -s b & b(b\Gamma_0/\Gamma_1 + 2\Gamma_0 - \Gamma_1) \end{pmatrix}.
\tag{11}
$$
An algebraic cancellation occurs in $\det H_{\mathrm{even}}$: the factor $(2\Gamma_0 - \Gamma_1)$ cancels identically, yielding
$$
\det H_{\mathrm{even}} = \frac{s b}{\Gamma_1(2\Gamma_0 - \Gamma_1)}\,\Delta(\alpha_e), \qquad \Delta(\alpha_e) \equiv (s - \Gamma_0)(b + 2\Gamma_1) + \Gamma_1^2 > 0.
\tag{12}
$$
Inverting $H_{\mathrm{even}}$ and $H_{B_\perp}$ gives closed-form zero-free-parameter free-energy equipartition variances (Gibbs measure $\propto \exp(-W/T_*(k))$, where the unknown cascade spectral amplitude $T_*(k)$ cancels identically in every field ratio):
$$
\frac{\langle|\delta n_e/n_0|^2\rangle_W}{T_*} = \left(\frac{Z}{\tau}\right)^2\frac{\Gamma_0(b + 2\Gamma_1) - \Gamma_1^2}{s\,\Delta(\alpha_e)}, \qquad
\frac{\langle|\delta B_\parallel/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_1[2(s-\Gamma_0)+\Gamma_1]}{b\,\Delta(\alpha_e)},
\tag{13}
$$
$$
\frac{\langle|\delta B_\perp/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_0}{b\,(k^2/\beta_e + \Gamma_0)}, \qquad
\frac{\langle(\delta n_e/n_0)(\delta B_\parallel^*/B_0)\rangle_W}{T_*} = -\frac{Z}{\tau}\frac{\Gamma_1}{\Delta(\alpha_e)} < 0.
\tag{14}
$$
Every variance is strictly positive for all $\alpha_e \ge 0$ (since $\Gamma_0(b+2\Gamma_1)-\Gamma_1^2 = b\Gamma_0 + \Gamma_1(2\Gamma_0-\Gamma_1) > 0$), $\delta n_e$ and $\delta B_\parallel$ are strictly anti-correlated at all scales, and as $k_\perp\rho_e \to \infty$ ($\Gamma_0 \sim (\sqrt{\pi}k)^{-1}$, $\Gamma_1 \sim (\sqrt{\pi}k^3)^{-1}$, $\Delta \to s b$):
$$
R_{B/n}^{(W)}(k_\perp\rho_e) \equiv \frac{\langle|\delta\mathbf{B}/B_0|^2\rangle_W}{\langle|\delta n_e/n_0|^2\rangle_W} \sim \left(1 + \frac{\tau}{Z}\right)^2\frac{\beta_e^2}{(k_\perp\rho_e)^2}, \qquad C_\parallel^{(W)} \equiv \frac{\langle|\delta B_\parallel|^2\rangle_W}{\langle|\delta B_\perp|^2\rangle_W} \to 1.
\tag{15}
$$

#### 3.2 Canonical-$g_e$ Field Inversion and Hankel-Derivative Identity
In the nonlinear gyrokinetic equation (Plunk et al. 2010), the canonical non-adiabatic distribution $g_e \equiv h_e + \frac{e F_{0e}}{T_e}\langle\chi_e\rangle_{\mathbf{R}_e}$ removes the adiabatic response and satisfies advection by $\{\langle\chi_e\rangle_{\mathbf{R}_e}, g_e\}$. Substituting $h_{e,\mathbf{k}} = g_{e,\mathbf{k}} + \left[-J_0\tilde{\phi} + \tilde{v}_\parallel J_0\tilde{A} + 2\tilde{v}_\perp^2\frac{J_1}{k\tilde{v}_\perp}\tilde{B}_\parallel\right]F_{0e}$ into Eqs. (1)–(3) yields the closed-form finite-$k_\perp\rho_e$ inverted field system (verified to $1.55\times 10^{-14}$ by Gauss–Laguerre–Hermite quadrature):
$$
\begin{pmatrix} s - \Gamma_0 & \Gamma_1 \\ -\Gamma_1 & b + 2\Gamma_1 \end{pmatrix}\begin{pmatrix}\tilde{\phi}_\mathbf{k} \\ \tilde{B}_{\parallel,\mathbf{k}}\end{pmatrix} = \begin{pmatrix}-M_0(\mathbf{k}) \\ -M_\perp(\mathbf{k})\end{pmatrix}, \qquad \tilde{B}_{\perp,\mathbf{k}} = \frac{-i\,\beta_e\,k}{k^2 + \beta_e\Gamma_0(\alpha_e)}\,M_\parallel(\mathbf{k}),
\tag{16}
$$
where $M_0 = n_0^{-1}\int d^3\mathbf{v}\,J_0 g_e$, $M_\parallel = n_0^{-1}\int d^3\mathbf{v}\,\tilde{v}_\parallel J_0 g_e$, and $M_\perp = n_0^{-1}\int d^3\mathbf{v}\,2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}g_e$. Using $\partial_p J_0(p\tilde{v}_\perp) = -\tilde{v}_\perp J_1(p\tilde{v}_\perp)$ gives the algebraic Hankel-space identity $M_\perp(k) = -\frac{2}{k}\left.\frac{\partial M_0(p)}{\partial p}\right|_{p=k}$ (verified to $1.14\times 10^{-11}$). The $2\times 2$ determinant is identically the same $\Delta(\alpha_e)$ as Eq. (12).

Defining the dimensionless asymptotic velocity-moment ratios $r_\parallel \equiv \langle|M_\parallel|^2\rangle/\langle|M_0|^2\rangle$ ($= \langle\tilde{v}_\parallel^2\rangle = 1/2$ for Maxwellian $v_\parallel$ weighting) and $\kappa_\perp \equiv \lim_{k\to\infty}\frac{k^2}{2}\langle|M_\perp|^2\rangle/\langle|M_0|^2\rangle$, Eq. (16) gives the universal asymptotic $k_\perp\rho_e \to \infty$ form $R_{B/n}(k) \sim (1+\tau/Z)^2\beta_e^2(r_\parallel + \kappa_\perp/2)k^{-2}$ and $C_\parallel \to \kappa_\perp/(2 r_\parallel)$. Evaluating Eq. (16) for:
- **(a) 2D velocity-space white-noise free-energy variance** ($\langle g_e(\tilde{v}_\perp)g_e^*(\tilde{v}'_\perp)\rangle \propto F_{0e}(\tilde{v}_\perp)\frac{\delta(\tilde{v}_\perp-\tilde{v}'_\perp)}{2\tilde{v}_\perp}$, $r_\parallel = 1/2$), where $\langle|M_0|^2\rangle \propto \Gamma_0$, $\langle M_0 M_\perp^*\rangle \propto \Gamma_1$, $\langle|M_\perp|^2\rangle \propto 2\Gamma_1$, gives $\kappa_\perp = \lim_{k\to\infty} k^2\Gamma_1/\Gamma_0 = 1$, yielding a second closed-form susceptibility converging to the identical asymptotic limit Eq. (15) ($r_\parallel + \kappa_\perp/2 = 1$, $C_\parallel \to 1$).
- **(b) Nonlinear phase-mixed distributions** with velocity correlation width $\ell_v = c_v / (k_\perp\rho_e)$ (Schekochihin et al. 2009; Plunk et al. 2010), $\langle g_e(\tilde{v}_\perp)g_e^*(\tilde{v}'_\perp)\rangle \propto e^{-(\tilde{v}_\perp^2+\tilde{v}'^2_\perp)/2} C(|\tilde{v}_\perp-\tilde{v}'_\perp|/\ell_v)$, gives $\kappa_\perp = 2$ (from $4\int_0^\infty \tilde{v}_\perp^3 e^{-\tilde{v}_\perp^2}d\tilde{v}_\perp / [2\int_0^\infty \tilde{v}_\perp e^{-\tilde{v}_\perp^2}d\tilde{v}_\perp] = 2$), hence $R_{B/n}(k) \sim (1+\tau/Z)^2\beta_e^2(r_\parallel + 1)k^{-2}$ and $C_\parallel \to 1/r_\parallel = 2$. Across $c_v \in [0.5, 2.0]$ and exponential, Gaussian, and Lorentzian kernels, the noise-free chord slope difference $\Delta\alpha = d\ln R_{B/n}/d\ln k$ over $k_\perp d_e \in [1, 4]$ ($k_\perp\rho_e \in [0.63, 2.53]$) varies by only $0.05$ (`-0.874` to `-0.925`), demonstrating robustness to velocity-space detail.

#### 3.3 Multi-Component Core–Halo Generalization of Gibbs & Canonical-$g_e$ Susceptibilities
Treating an isotropic multi-Maxwellian core–halo electron equilibrium $F_{0e} = \sum_a f_a F_{0a}$ ($\theta_a = T_a/T_{\mathrm{eff}}$, $\sum_a f_a = \sum_a f_a\theta_a = 1$, $\alpha_a = \frac{1}{2}k^2\theta_a$) as separate gyrokinetic electron species of charge $-e$ preserves the conserved free energy $W = \frac{n_0 T_{\mathrm{eff}}}{2}\sum_{\mathbf{k}}[\sum_a \frac{\theta_a}{f_a n_0}\int d^3\mathbf{v}\,|h_a|^2/F_{0a} - s_{\mathrm{eff}}|\tilde{\phi}|^2 + \frac{2}{\beta_e}(|\tilde{B}_\perp|^2+|\tilde{B}_\parallel|^2)]$ with $s_{\mathrm{eff}} \equiv Z/\tau + \sum_a f_a/\theta_a$. Both Gibbs free-energy equipartition ($H_{\mathrm{even}} = C G_{\mathrm{even}}^{-1} C + \mathrm{diag}(-s_{\mathrm{eff}}, b)$) and canonical-$g_a$ field inversion (verified to $1.52\times 10^{-14}$ field residual and $3.77\times 10^{-15}$ free-energy identity by Gauss–Laguerre–Hermite quadrature) share the identical multi-component Gram moments
$$
\Gamma_0^{(0)} = \sum_a\frac{f_a}{\theta_a}\Gamma_0(\alpha_a), \qquad
\Gamma_1^{(1)} = \sum_a f_a\Gamma_1(\alpha_a), \qquad
\Gamma_2^{(2)} = 2\sum_a f_a\theta_a\Gamma_1(\alpha_a), \qquad
\Gamma_0^{(1)} = \sum_a f_a\Gamma_0(\alpha_a).
\tag{17}
$$
As $k_\perp\rho_{\mathrm{eff}} \to \infty$, $\Gamma_0(\alpha_a) \sim (\sqrt{\pi}k\sqrt{\theta_a})^{-1}$ and $\Gamma_1(\alpha_a) \sim (\sqrt{\pi}k^3\theta_a^{3/2})^{-1}$, proving that for **arbitrary** multi-component isotropic core–halo equilibria,
$$
R_{B/n}^{(W)}(k) \sim \left(1 + \frac{\tau}{Z}\sum_a\frac{f_a}{\theta_a}\right)^2\beta_e^2\,\frac{\sum_a f_a\theta_a^{-1/2}}{\sum_a f_a\theta_a^{-3/2}}\,\frac{1}{k^2}, \qquad C_\parallel^{(W)} \to 1 \text{ identically.}
\tag{18}
$$
At finite $k_\perp\rho_{\mathrm{eff}} \in [0.63, 2.53]$, because the colder core ($\theta_c < 1$) shifts its FLR turnover to larger $k_\perp\rho_{\mathrm{eff}} = k_\perp\rho_c/\sqrt{\theta_c}$, adding a $5$–$10\%$ halo ($T_h/T_c=6$) flattens the noise-free chord $\Delta\alpha$ slightly further (`-1.210 -> -1.127 / -1.073` Gibbs; `-0.807 -> -0.697 / -0.618` canonical-$g_e$) and increases $C_\parallel(k_\perp\rho_e = 3)$ from $1.083 \to 1.116 / 1.150$ (Gibbs) and $1.090 \to 1.127 / 1.168$ ($g_e$-wn).

### 4. Quantitative Resolution of Mondal et al. (`arXiv:2509.17061`), Taylor's Hypothesis, & High-SNR Predictions
Modeling PSP's DFB ADC flat noise ($N_n = \mathrm{SNR}_n^{-1}$) and SCM noise floor $N_{\mathrm{SCM}}(f) \propto (f/280\,\mathrm{Hz})^{-2} + 1 + (f/3500\,\mathrm{Hz})^2$ normalized to $\mathrm{SNR}_B^{-1}$ at $f_b = f_{d_e} = 100\,\mathrm{Hz}$ reproduces Mondal et al.'s Fig. 5 benchmark (`-3.11` vs `-3.09` for $n$ at $\mathrm{SNR}_n=500, s=0.2$; `-4.67` vs `-4.72` for $B$ at $\mathrm{SNR}_B=50, s=0.2$). Replacing only their premature abrupt $-16/3$ transition at $f_b = f_{d_e}$ with $P_B(f) = P_n(f)\,[R_{B/n}(k_\perp\rho_e)/R_{B/n}(k_\perp\rho_e|_{f_b})]$ (where $k_\perp\rho_e = \sqrt{\beta_e}\,f/f_{d_e}$) yields:
- At $\mathrm{SNR}_B = 50$: $\alpha_{2,B} = -4.01$ (Gibbs; $-3.95 / -3.92$ with $5$–$10\%$ halo), $-3.73$ ($g_e$-wn; $-3.65 / -3.59$ with halo), $-3.70$ ($g_e$-pm) for $\beta_e=0.40$ (and $-3.96, -3.67, -3.61$ for Fig. 4c's $\beta_e=0.33$), tightly bracketing the observed 76-interval mean $-3.78 \pm 0.04$.
- Over $\mathrm{SNR}_B \in [10, 500]$: $\alpha_{2,B} \in [-3.12, -4.52]$, accounting for both the Fig. 3b spread and high-SNR Fig. 1 interval ($-4.40$).
- Normalized $|\delta\hat{n}^2/\delta\hat{b}^2|$ at $f/f_{d_e} = [1.0, 1.74, 2.0, 3.0, 4.0]$: `[1.00, 1.44, 1.60, 2.19, 2.32]` (Gibbs) and `[1.00, 1.05, 1.09, 1.42, 1.82]` (phase-mixed $g_e$), bracketing Mondal et al. Fig. 4(c) (`[1.00, ~1.18, ~1.28, ~1.75, ~2.25]`), whereas premature $-16/3$ gives `[1.00, 2.35, 3.07, 6.87, 12.13]` (clean). Accounting for PSP's 2-component SCM trace ($B_y^2+B_z^2$) introduces at most a minor additional flattening (`1.79` vs `1.82` at $f/f_{d_e}=4$ in the worst-case $\hat{\mathbf{b}}_0\perp\hat{\mathbf{x}}$ orientation, and zero bias in the isotropic average).
- **Taylor's hypothesis audit:** Following Mondal et al. (`arXiv:2509.17061`, Para. 12) and Schekochihin et al. (2009), the electron-entropy-cascade nonlinear turnover rate $\tau_{\mathrm{nl}}^{-1} \sim k_\perp v_{\mathrm{th},e}(k_\perp\rho_e)^{1/2}(\delta n_k/n_0)$ obeys $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) = (v_{\mathrm{th},e}/V_{\mathrm{rl}})(k_\perp\rho_e)^{1/2}(\delta n_k/n_0)$. Under $E_n(k_\perp) \propto k_\perp^{-10/3}$ ($\delta n_k/n_0 \propto (k_\perp\rho_e)^{-7/6}$), this ratio decreases as $(k_\perp\rho_e)^{-2/3}$: for $V_{\mathrm{rl}}/v_{\mathrm{th},e}=0.10$ and $(\delta n/n)_{\rho_i=1}=0.15$ (cascading as $k_\perp^{-5/6}$ to $(\delta n/n)_{\rho_e=1}=6.55\times 10^{-3}$), $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) = 0.0655, 0.0315, 0.0141, 0.0068$ at $k_\perp\rho_e = 1, 3, 10, 30$—confirming that Taylor's hypothesis becomes progressively stronger deeper in the entropy cascade, unlike electron Bernstein modes ($\omega/(k_\perp V_{\mathrm{rl}}) \sim 4$–$17$).
- Fitting only the asymptotic window $k_\perp\rho_e \ge 3$ with an ideal broadband flat high-frequency floor shows that $\mathrm{SNR}_B(f_{d_e}) = 10^3$ yields only $\alpha_B = -4.25$ to $-4.39$, while achieving within $5\%$ of $-16/3$ ($\alpha_B \le -5.07$) across all three models requires $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1$–$3\times 10^5$ (resolving $k_\perp\rho_e \lesssim 9$–$12$, well inside the quasineutral window $k_\perp\rho_e < \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$).

## Verification

`verify.py` (Python 3 with `numpy` and `scipy` only; no network; runtime `6.22 s` under `python3 -W error` from `/tmp`; exit code `0`) verifies and asserts every analytical identity, dispersion root, Argument-Principle zero count, Vlasov–Maxwell benchmark, whistler/Bernstein scan, finite-$k_\perp\rho_e$ susceptibility, PSP slope/Fig. 4c comparison, high-SNR convergence threshold, multi-component bi-Maxwellian/core–halo/drifting-strahl extension, and Taylor-hypothesis scaling:

```text
==============================================================================
VERIFICATION SUITE FOR PC-000756 (SUB-ELECTRON SOLAR-WIND TURBULENCE)
==============================================================================

[1] Exact Gyrokinetic Field-Inversion & Gibbs Free-Energy Identities
  Closed-form Gibbs W_eff^-1 matrix identity max error: 1.11e-16  [PASS]
  Asymptotic k=50: Gibbs k^2*R=0.63645, g-wn k^2*R=0.63286 (exact=0.64000); C_par=1.00020 (exact=1.0)  [PASS]
  Exact Hankel identity error: 1.14e-11; canonical g_e field-eq residual: 1.55e-14; W identity err: 9.10e-15  [PASS]
  Sub-ion KAW (beta_e=0.4, tau=1): R_Bn=0.7200 (1/R=1.3889), C_par=0.2857  [PASS]

[2] Exact Linear Collisionless Gyrokinetic Dispersion & No-Go Theorem
  PSP (beta_e=0.4, tau=1) KAW root (max |det|=1.8e-13):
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
  Adiabatic-ion vs exact 2-species GK max rel diff (k_re in [0.6, 1.75]): 3.32e-03  [PASS]

  (beta_e, tau) Phase Diagram & Howes (2008) KAW Cascade Survival (C_1^(3/2)*C_2 = 2 & 6):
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

[4] Finite-(k_perp rho_e) Electron Entropy Cascade Susceptibility & C_par Diagnostic
  k_rhoe  k_de | da(Gibbs) Cpar(G) | da(g-wn) Cpar(gw) | da(g-pm) Cpar(gp) | Cpar(KAW)
   0.632  1.00 |    -0.560   0.623 |    0.134    1.153 |    0.043    2.243 |    0.2311
   1.000  1.58 |    -0.853   0.914 |   -0.373    1.145 |   -0.299    2.535 |    0.1744
   1.500  2.37 |    -1.354   1.212 |   -1.030    1.293 |   -1.018    3.348 |    0.1035
   2.000  3.16 |    -1.851   1.233 |   -1.617    1.263 |   -2.032    3.214 |    0.0520
   3.000  4.74 |    -1.980   1.083 |   -1.852    1.090 |   -2.005    2.381 |    0.0155
   5.000  7.91 |    -1.959   1.023 |   -1.893    1.024 |   -1.951    2.143 |    0.0042
  10.000 15.81 |    -1.975   1.005 |   -1.946    1.005 |   -1.964    2.039 |    0.0009
  25.000 39.53 |    -1.989   1.001 |   -1.978    1.001 |   -1.982    2.007 |    0.0001
  C_par separation at k_re=3.0 (EEC / linear KAW): Gibbs=69.9x, phase-mixed=153.6x  [PASS]
  Noise-free chord Delta_alpha over k_de in [1, 4] (k_re in [0.63, 2.53]):
    Gibbs=-1.210, g-wn=-0.807, phase-mixed(exp/gauss/lor, c_v=0.5..2)=[-0.889, -0.898, -0.874, -0.925, -0.905]  [PASS]

[5] Direct Comparison with Mondal, Chen & Manzini (arXiv:2509.17061)
  Mondal Fig. 5 benchmark: n(SNR=500,s=0.2)=-3.11 (pub: -3.09), B(SNR=50,s=0.2)=-4.67 (pub: -4.72)  [PASS]
  Predicted fitted alpha_2,B at beta_e=0.40 (f_rhoe/f_de=1.58), PSP noise:
    Gibbs W_eff^-1  : SNR=10->-3.56, SNR=50->-4.01 (k_re<1.83), SNR=500->-4.52 (k_re<3.03)
    g_e white-noise : SNR=10->-3.19, SNR=50->-3.73 (k_re<2.07), SNR=500->-4.31 (k_re<3.43)
    g_e phase-mixed : SNR=10->-3.15, SNR=50->-3.70 (k_re<2.05), SNR=500->-4.41 (k_re<3.30)
  Predicted fitted alpha_2,B at beta_e=0.33 (f_rhoe/f_de=1.74), PSP noise:
    Gibbs W_eff^-1  : SNR=10->-3.55, SNR=50->-3.96 (k_re<1.69), SNR=500->-4.46 (k_re<2.81)
    g_e white-noise : SNR=10->-3.17, SNR=50->-3.67 (k_re<1.92), SNR=500->-4.24 (k_re<3.18)
    g_e phase-mixed : SNR=10->-3.12, SNR=50->-3.61 (k_re<1.94), SNR=500->-4.31 (k_re<3.10)

  Mondal Fig. 4(c) normalized |dn^2/dB^2| at f/f_de = [1.0, 1.74, 2.0, 3.0, 4.0]:
    Observed mean (Fig. 4c):      [1.00, ~1.18, ~1.28, ~1.75, ~2.25]  (+-1sig at 4.0: [1.8, 3.0])
    Premature -16/3 (clean)     : [1.0, 2.35, 3.07, 6.87, 12.13]
    Gibbs W_eff^-1 (noisy)      : [1.0, 1.44, 1.6, 2.19, 2.32]
    g_e white-noise (noisy)     : [1.0, 1.06, 1.13, 1.5, 1.78]
    g_e phase-mixed (noisy)     : [1.0, 1.05, 1.09, 1.42, 1.82]
    g_e phase-mixed (2c th=90)  : [1.0, 1.03, 1.06, 1.35, 1.79]

  High-SNR asymptotic fit over k_perp*rho_e >= 3.0 (beta_e=0.4, ideal broadband flat floor above 2.8 f_de):
    Gibbs W_eff^-1  : SNR=1e3->-4.25, 1e4->-4.83, 1e5->-5.06(k<8.7), 3e5->-5.12(k<10.7), 1e6->-5.16(k<13.4)
    g_e white-noise : SNR=1e3->-4.36, 1e4->-4.83, 1e5->-5.03(k<9.8), 3e5->-5.09(k<12.1), 1e6->-5.13(k<15.3)
    g_e phase-mixed : SNR=1e3->-4.39, 1e4->-4.88, 1e5->-5.07(k<9.4), 3e5->-5.13(k<11.6), 1e6->-5.16(k<14.6)

  Physical quasineutrality cutoff (k_perp lambda_De = 1, T_e~25 eV, b_e=0.4): k_perp*rho_e = 89.4  [PASS]

[6] Non-Maxwellian Electron VDF Audit (Bi-Maxwellian & Core-Halo, Halekas+21)
  Stix bi-Maxwellian checks: firehose err=1.92e-04, electrostatic err=6.50e-11, GK-vs-VM max rel diff (12 pts)=2.46e-04  [PASS]
  Linear overdamping & Argument-Principle count across near-Sun VDFs (fixed beta_e=0.4, tau=1):
    Isotropic Maxwellian           : -g/w(de=1,re=1,2,3)=(0.4825,0.6635,1.0239,1.2442) | N(-g/w<0.5; k=1,3)=(0.00,-0.00)
    Bi-Max A_e=0.70 (T_perp<T_par) : -g/w(de=1,re=1,2,3)=(0.4722,0.6749,1.0797,1.3259) | N(-g/w<0.5; k=1,3)=(0.00,0.00)
    Bi-Max A_e=1.40 (T_perp>T_par) : -g/w(de=1,re=1,2,3)=(0.4877,0.6362,0.9526,1.1528) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
    Core+Halo (95/5, Th/Tc=6)      : -g/w(de=1,re=1,2,3)=(0.4451,0.6060,0.9341,1.1521) | N(-g/w<0.5; k=1,3)=(-0.00,-0.00)
    Core+Halo (90/10, Th/Tc=6)     : -g/w(de=1,re=1,2,3)=(0.4182,0.5625,0.8633,1.0805) | N(-g/w<0.5; k=1,3)=(-0.00,-0.00)
    Core(A=.85)+Halo(A=1.15) 95/5  : -g/w(de=1,re=1,2,3)=(0.4375,0.6023,0.9393,1.1670) | N(-g/w<0.5; k=1,3)=(-0.00,0.00)
  Core+Halo GK field-eq residual: 1.52e-14; W_h-W_g err: 3.77e-15  [PASS]
  Core+Halo EEC susceptibility & Mondal SNR=50 slope (beta_e=0.40, tau=1):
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
ALL ASSERTIONS PASSED in 6.22 s.
==============================================================================
```

## Sources

- S. Mondal, C. H. K. Chen, and D. Manzini, *The Nature of Turbulence at Sub-Electron Scales in the Solar Wind*, `arXiv:2509.17061` (v1 2025, v2 2026), <https://arxiv.org/abs/2509.17061>
- C. H. K. Chen, S. Boldyrev, Q. Xia, and J. C. Perez, *The Nature of Subproton Scale Turbulence in the Solar Wind*, Phys. Rev. Lett. **110**, 225002 (2013), `arXiv:1305.2950`, DOI: `10.1103/PhysRevLett.110.225002`, <https://arxiv.org/abs/1305.2950>
- A. A. Schekochihin, S. C. Cowley, W. Dorland, G. W. Hammett, G. G. Howes, E. Quataert, and T. Tatsuno, *Astrophysical Gyrokinetics: Kinetic and Fluid Turbulent Cascades in Magnetized Weakly Collisional Plasmas*, ApJS **182**, 310 (2009), `arXiv:0704.0044`, DOI: `10.1088/0067-0049/182/1/310`, <https://arxiv.org/abs/0704.0044>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *Astrophysical Gyrokinetics: Basic Equations and Linear Theory*, ApJ **651**, 590 (2006), `arXiv:astro-ph/0511812`, DOI: `10.1086/506172`, <https://arxiv.org/abs/astro-ph/0511812>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *A Model of Turbulence in Magnetized Plasmas: Implications for the Dissipation Range in the Solar Wind*, JGR **113**, A05103 (2008), `arXiv:0707.3147`, DOI: `10.1029/2007JA012665`, <https://arxiv.org/abs/0707.3147>
- G. G. Plunk, S. C. Cowley, A. A. Schekochihin, and T. Tatsuno, *Two-dimensional gyrokinetic turbulence*, J. Fluid Mech. **664**, 407 (2010), `arXiv:0904.0243`, <https://arxiv.org/abs/0904.0243>
- C. H. K. Chen and S. Boldyrev, *Nature of Kinetic Scale Turbulence in the Earth's Magnetosheath*, ApJ **842**, 122 (2017), `arXiv:1705.08558`, DOI: `10.3847/1538-4357/aa74e0`, <https://arxiv.org/abs/1705.08558>
- T. Passot, P. L. Sulem, and E. Tassi, *Electron-scale reduced fluid models with gyroviscous effects*, J. Plasma Phys. **83**, 715830402 (2017), `arXiv:1704.02576`, DOI: `10.1017/S0022377817000514`, <https://arxiv.org/abs/1704.02576>
- T. Passot, P. L. Sulem, and E. Tassi, *Fluid and gyrofluid modeling of low-$\beta_e$ plasmas: phenomenology of kinetic Alfvén wave turbulence*, Phys. Plasmas **25**, 042107 (2018), `arXiv:1801.06120`, DOI: `10.1063/1.5022528`, <https://arxiv.org/abs/1801.06120>
- V. Roytershteyn, S. Boldyrev, G. L. Delzanno, C. H. K. Chen, D. Grošelj, and N. F. Loureiro, *Numerical Study of Inertial Kinetic-Alfvén Turbulence*, ApJ **870**, 103 (2019), `arXiv:1810.12428`, <https://arxiv.org/abs/1810.12428>
- J. M. TenBarge and G. G. Howes, *Current Sheets and Collisionless Damping in Kinetic Plasma Turbulence*, ApJL **771**, L27 (2013), `arXiv:1304.2958`, <https://arxiv.org/abs/1304.2958>
- C. H. K. Chen, K. G. Klein, and G. G. Howes, *Evidence for Electron Landau Damping in Space Plasma Turbulence*, Nature Commun. **10**, 740 (2019), `arXiv:1902.05785`, <https://arxiv.org/abs/1902.05785>
- J. S. Halekas, P. L. Whittlesey, D. E. Larson, D. McGinnis, S. D. Bale, et al., *Electron heat flux in the near-Sun environment*, Astron. Astrophys. **650**, A15 (2021), `arXiv:2010.10302`, DOI: `10.1051/0004-6361/202039256`, <https://arxiv.org/abs/2010.10302>
- V. Shrivastav, M. K. Chettri, B. Singh, H. D. Singh, and R. Mukherjee, *Linear-wave bound on electromagnetic energy equipartition at sub-electron scales in non-relativistic plasmas*, `arXiv:2604.18472` (2026), <https://arxiv.org/abs/2604.18472>

## Comparison with known results

- **Prior submissions (`earlier_submissions.json`):** None (`[]`).
- **Mondal, Chen & Manzini (`arXiv:2509.17061`, 2025/2026):** Measured PSP sub-electron slopes $\alpha_{2,n} = -3.20 \pm 0.03$ and $\alpha_{2,B} = -3.78 \pm 0.04$ ($\Delta\alpha = -0.58 \pm 0.05$; Fig. 1 high-SNR interval $-3.39$ and $-4.40$) and normalized $|\delta\hat{n}^2/\delta\hat{b}^2|(f/f_{d_e})$ rising to $\approx 2.25$ at $f/f_{d_e}=4$. Their empirical SNR model (Eq. 2, Fig. 5) assumed an immediate transition to asymptotic $-16/3$ at $f_b \approx f_{d_e}$, predicting $\alpha_{2,B} = -4.72$ at $\mathrm{SNR}_B = 50, s = 0.2$ (leaving an unexplained $\approx 0.94$ gap to $-3.78$) and estimating $\mathrm{SNR}_B \gtrsim 10^3$ to recover $-16/3$. **What is new here:** Replacing only their premature $-16/3$ break with our zero-free-parameter finite-$k_\perp\rho_e$ gyrokinetic susceptibilities (for both single-Maxwellian and near-Sun core–halo electron VDFs) closes the entire $\approx 0.94$ gap (predicting $-3.59$ to $-4.01$ at $\mathrm{SNR}_B=50$, bracketing both $-3.78\pm 0.04$ and Fig. 4c), demonstrates monotonic $(k_\perp\rho_e)^{-2/3}$ improvement of Taylor's hypothesis deeper into the cascade, and revises the required SNR for measuring $-16/3$ within $5\%$ upward by $100$–$300\times$ to $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1$–$3\times 10^5$ with fit restricted to $k_\perp\rho_e \ge 3$.
- **Schekochihin et al. (2009, `arXiv:0704.0044`) & Plunk et al. (2010, `arXiv:0904.0243`):** Derived the asymptotic $k_\perp\rho_e \gg 1$ scalings $E_n \propto k_\perp^{-10/3}$, $E_B \propto k_\perp^{-16/3}$ (order-of-magnitude $\delta B_\perp/B_0 \sim \delta B_\parallel/B_0 \sim (\beta_e/k_\perp\rho_e)(e\phi/T_e)$) and the 2D electrostatic canonical-$g$ formalism, without computing finite-$k_\perp\rho_e$ electromagnetic susceptibilities, asymptotic $O(1)$ prefactors, core–halo generalizations, or $C_\parallel$. **What is new here:** Closed-form finite-$k_\perp\rho_e$ magnetic susceptibility and compressibility formulas (Eqs. 13–18), closed-form asymptotic prefactors for both single-Maxwellian and multi-component core–halo electrons with $C_\parallel \to 1$–$2$, and the algebraic Hankel-derivative relation $M_\perp(k) = -(2/k)\partial_p M_0(p)|_{p=k}$.
- **Howes et al. (2006, 2008), Chen & Boldyrev (2017), Passot et al. (2017, 2018), Roytershteyn et al. (2019), & Halekas et al. (2021, `arXiv:2010.10302`):** Characterized sub-ion KAWs, linear Landau damping, low-$\beta_e$/high-$\tau$ iKAWs ($d_e^{-1} < k_\perp < \rho_e^{-1}$), and near-Sun PSP non-Maxwellian core–halo–strahl electron VDFs, without establishing an asymptotic no-go theorem at $k_\perp\rho_e \gg 1$ or testing bi-Maxwellian/core–halo/drifting-strahl linear survival at PSP sub-$\rho_e$ scales. **What is new here:** Proof of universal linear gyrokinetic overdamping $-\gamma/\omega_r \sim \frac{2}{\pi}\ln[\frac{1+\tau}{2\tau}k_\perp\rho_e/\sqrt{\ln(k_\perp\rho_e)}]$ (confirmed via Argument Principle, full hot-plasma Vlasov–Maxwell whistler/Bernstein audit, and multi-component bi-Maxwellian/core–halo/drifting-strahl extensions verified to $\le 2.46\times 10^{-4}$ against full Stix Vlasov–Maxwell), the algebraic iKAW bound $\max\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$ excluding undamped iKAWs at $\tau\simeq 1$, and the $70\times$–$154\times$ $C_\parallel$ diagnostic separating residual KAWs ($C_\parallel \to 0$) from the electron entropy cascade ($C_\parallel \to 1$–$2$) at $k_\perp\rho_e = 3$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-078 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
