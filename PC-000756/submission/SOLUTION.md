# PC-756: Sub-electron free-mode damping (kinetic-ion vs. unmagnetized adiabatic-ion regimes), PSP SNR = 50 degeneracy, and conditional entropy-cascade diagnostics

## Result

Within collisionless kinetic plasma theory—evaluated across isotropic Maxwellian, bi-Maxwellian ($T_{\perp e}/T_{\parallel e} \in [0.7, 1.4]$), multi-component core–halo, and zero-net-current drifting core–halo–strahl near-Sun electron velocity distribution functions (VDFs; Halekas et al. 2021, `arXiv:2010.10302`) at the Parker Solar Probe (PSP) parameters of Mondal, Chen & Manzini (`arXiv:2509.17061`: $\beta_i \simeq \beta_e \simeq 0.4$, $\tau \equiv T_i/T_e \simeq 1$, Fig. 4c interval mean $f_{\rho_e}/f_{d_e} \approx 1.74$ corresponding to $\beta_e \approx 0.33\text{--}0.40$)—we establish four bounded results that (i) quantify free linear wave damping consistently in **both** the exact two-species magnetized gyrokinetic regime (Howes et al. 2006) and the explicitly bounded unmagnetized, adiabatic-ion regime, (ii) establish an **observational degeneracy** at current PSP signal-to-noise ratio ($\mathrm{SNR}_B \simeq 50$), (iii) derive **closure-conditional** finite-$k_\perp\rho_e$ magnetic susceptibilities for the electron entropy cascade, and (iv) compute the high-SNR and polarization diagnostics required to break the degeneracy. **We explicitly do not claim to rule out nonlinearly driven residual electromagnetic fluctuations or to resolve the theoretical dichotomy of PC-000756 from current PSP spectra.**

1. **Linear free-mode damping audit in BOTH exact two-species kinetic-ion gyrokinetics and the unmagnetized, adiabatic-ion regime (freely propagating linear waves only; does not exclude nonlinearly driven fluctuations):**
   - **Regime separation in $k_\parallel/k_\perp$ and breakdown of adiabatic ions inside magnetized gyrokinetics above $k_\perp\rho_e \approx 1.9$:** At PSP electron scales ($k_\perp\rho_e \gtrsim 1$, $k_\perp\rho_i \approx 42.85\,k_\perp\rho_e \gg 1$), magnetized gyrokinetics (Howes et al. 2006, `arXiv:astro-ph/0511812`) requires $|\omega| \ll \Omega_i$, i.e. $k_\parallel/k_\perp \ll \frac{m_e}{m_i}[(k_\perp\rho_e)|\xi_e|]^{-1} \approx 5.42\times 10^{-4}$ at $k_\perp\rho_e = 1$ ($1.23\times 10^{-4}$ at $k_\perp\rho_e = 3$). In that magnetized-ion system, the ion parallel phase-speed parameter is $\xi_i = \sqrt{m_i/(m_e\tau)}\,\xi_e \approx 42.85\,\xi_e$: for $k_\perp\rho_e \lesssim 1.90$ ($-\gamma/\omega_r < 1$), $\mathrm{Re}(-\xi_i^2) < 0$ and the adiabatic-ion approximation agrees with exact two-species gyrokinetics to $\le 3.59\times 10^{-3}$ (for $k_\perp\rho_e \in [0.6, 1.75]$; $7.30\times 10^{-4}$ at $k_\perp\rho_e = 1.90$). Above $k_\perp\rho_e \approx 1.92$, however, adiabatic-ion roots attempt to cross the Stokes line $-\gamma/\omega_r = 1$, where the omitted magnetized-ion analytic-continuation factor $|e^{-\xi_i^2}|$ explodes (reaching $e^{866.13} = 10^{376.15}$ at the adiabatic-ion $k_\perp\rho_e = 3$ root $\xi_e = 0.9277 - 1.1543i$). Consequently, high-$k$ ($k_\perp\rho_e \gtrsim 1.9$) linear properties split into two distinct ion regimes:
     - **Regime I — Exact two-species magnetized gyrokinetics with kinetic ions (Howes et al. 2006; $\omega \ll \Omega_i$, $k_\parallel/k_\perp \ll 10^{-4}$):** Cross-checked to $\le 2.19\times 10^{-5}$ (`5.15e-7` at $k_\perp\rho_e = 2$, `1.75e-7` at $k_\perp\rho_e = 3$) against the **full magnetized Stix hot-plasma Vlasov–Maxwell tensor retaining all ion cyclotron harmonics** at $\theta = 89.999^\circ$, the isotropic KAW branch at $\beta_e = 0.4, \tau = 1$ has $-\gamma/\omega_r = 0.4804$ at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.632$) and $0.6614$ at $k_\perp\rho_e = 1$, then bends sharply at $k_\perp\rho_e \approx 1.92$ onto the ion Landau Stokes line $-\gamma/\omega_r \approx 1.000$ ($0.99924$ at $k_\perp\rho_e = 2.0$, crossing $1.00000$ at $k_\perp\rho_e = 2.922$, and reaching $1.00002$ at $k_\perp\rho_e = 3.0$). Asymptotically as $k_\perp\rho_e \to \infty$ (at fixed $\omega \ll \Omega_i$), $\Gamma_0(\alpha_i)\xi_i Z(\xi_i) \to -(1+\tau)$ pins the branch tightly to $-\gamma/\omega_r \simeq 1 + \frac{\ln[(1+\tau)k_\perp\rho_i/(2|\xi_i|)]}{2 x_i^2}$ (`1.00134` at $k_\perp\rho_e = 100$, `1.00206` at $k_\perp\rho_e = 1000$, verified to $5.1\times 10^{-6}$ and $2.6\times 10^{-6}$), with $R_{B/n}^{(2\mathrm{sp})}$ peaking at $1.272$ near $k_\perp\rho_e = 3$ (where $1 + \Gamma_0(\alpha_i)\xi_i Z(\xi_i)$ passes near zero) before decaying as $(1+\tau)^2\beta_e^2|\xi_*|^2/k^2 \approx 1.12/k^2$ without a $\ln k$ factor, and with $C_\parallel^{(2\mathrm{sp})} \propto k_\perp^{-4}$ (`0.0480` at $k_\perp\rho_e = 2$, `0.00621` at $k_\perp\rho_e = 3$).
     - **Regime II — Unmagnetized, adiabatic-ion regime (magnetized gyrokinetic electrons + unmagnetized Boltzmann ions):** In the near-Sun solar wind ($\rho_i/L_0 \sim 10^{-4}\text{--}10^{-5}$), KAW critical balance yields $k_\parallel/k_\perp \sim (0.8\text{--}8)\times 10^{-3}$ at $k_\perp\rho_e \sim 1\text{--}3$, where $|\omega|/\Omega_i \sim 2\text{--}40 \gg 1$, violating the magnetized ion-gyrokinetic ordering $\omega \ll \Omega_i$ (Schekochihin et al. 2009, §7.11, Eq. 255). Unmagnetized kinetic ions with $\zeta_i = \omega/(k v_{\mathrm{th},i}) = \sqrt{m_i/(m_e\tau)}(k_\parallel/k)\xi_e$ obey the adiabatic (Boltzmann) approximation ($|\zeta_i| \ll 1$, so $e^{-\zeta_i^2} = O(1)$ never blows up) while electrons remain magnetized gyrokinetic ($|\omega| \ll \Omega_e$) across the explicit anisotropy window
       $$\frac{m_e}{m_i}\frac{1}{(k_\perp\rho_e)|\xi_e|} \;\ll\; \frac{k_\parallel}{k_\perp} \;\ll\; \min\!\left(\sqrt{\frac{m_e\tau}{m_i}},\,\frac{1}{k_\perp\rho_e}\right)\frac{1}{|\xi_e|},$$
       i.e. $5.42\times 10^{-4} \ll k_\parallel/k_\perp \ll 2.32\times 10^{-2}$ at $k_\perp\rho_e = 1$ and $1.23\times 10^{-4} \ll k_\parallel/k_\perp \ll 1.58\times 10^{-2}$ at $k_\perp\rho_e = 3$ (valid for wave-packet decay over $t \ll 2\pi/\Omega_i$ since $|\gamma|/\Omega_i \gg 1$ and whenever $\rho_i$-scale turbulent field variations $k_\perp\delta r_\perp \sim (\delta B/B_0)k_\perp\rho_i \gg 1$ or ion collisionality above $\rho_e$ destroy coherent $t = 2\pi m/\Omega_i$ ion gyro-echoes; we explicitly note that in idealized uniform-$\mathbf{B}_0$ collisionless $t \to \infty$ linear theory, gyro-echoes vanish only for $k_\parallel/k_\perp > \frac{2}{\pi\tau}y_e/(k_\perp\rho_e) = 0.245$ where $|\zeta_i| \gg 1$). In this **unmagnetized adiabatic-ion** limit at $\beta_e = 0.4, \tau = 1$, $-\gamma/\omega_r$ is $0.4825$ at $k_\perp d_e = 1$, $0.6635$ at $k_\perp\rho_e = 1$, crosses $1.000$ at $k_\perp\rho_e = 1.918$, reaches $1.2442$ at $k_\perp\rho_e = 3$, and obeys the electron Landau-tower asymptote $-\gamma/\omega_r \sim \frac{2}{\pi}\ln\!\left[\frac{1+\tau}{2\tau}k_\perp\rho_e/\sqrt{\ln(k_\perp\rho_e)}\right]$ (verified to $8.92\times 10^{-3}$ at $k_\perp\rho_e = 100$, applicable up to $k_\perp\rho_e \ll \min[(k_\parallel/k_\perp)^{-1}|\xi_e|^{-1}, 89.4]$), with $R_{B/n}^{\mathrm{lin,ad}} \propto \ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ and $C_\parallel^{\mathrm{lin,ad}} \propto (k_\perp\rho_e)^{-2}$ (`0.0520` at $k_\perp\rho_e = 2$, `0.0155` at $k_\perp\rho_e = 3$). Directly solving **unmagnetized kinetic-ion Stix Vlasov–Maxwell** (retaining full $\zeta_i Z(\zeta_i)$ and $\chi_{i,T}$) inside the solar-wind critical-balance window confirms agreement with unmagnetized adiabatic-ion GK to $0.35\%, 1.12\%, 3.46\%, 6.37\%$ across $k_\perp\rho_e \in [0.63, 10]$ at $k_\parallel/k_\perp = 3\times 10^{-4}, 10^{-3}, 3\times 10^{-3}, 5\times 10^{-3}$ (with slightly *stronger* damping: $-\gamma/\omega_r = 1.2627, 1.3025$ at $k_\perp\rho_e = 3$ and crossing $-\gamma/\omega_r = 1$ at $k_\perp\rho_e = 1.859, 1.737$ for $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$).
   - **All 10 near-Sun non-Maxwellian electron VDFs in BOTH ion regimes:** Generalizing to bi-Maxwellian, core–halo, and zero-net-current drifting core–halo–strahl equilibria at fixed total $\beta_e = 0.4, \tau = 1$ (cross-checked across 15 points at $k_\perp\rho_e = 1, 2, 3$ to $\le 6.23\times 10^{-5}$ between exact two-species magnetized GK and full magnetized Stix Vlasov–Maxwell with all ion harmonics at $\theta = 89.999^\circ$), the Argument Principle with kinetic ions gives **zero** roots with $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ or $3$ across all six stationary equilibria and nominal drifting core–halo–strahl ($\pm k_\parallel$). Across those eight equilibria, $-\gamma/\omega_r$ spans $[0.5470, 0.6732]$ at $k_\perp\rho_e = 1$ and pins to $[0.9996, 1.0001]$ at $k_\perp\rho_e = 3$ in **exact two-species magnetized GK** (versus $[0.5488, 0.6749]$ at $k_\perp\rho_e = 1$ and $[1.0463, 1.3259]$ at $k_\perp\rho_e = 3$ in the **unmagnetized adiabatic-ion** limit). Under strong strahl ($4\%$ at $+3.5\,v_{\mathrm{th},c}$), the KAW branch gives $0.6691/0.5065$ ($k_\perp\rho_e = 1$) and $1.0002/0.9763$ ($k_\perp\rho_e = 3$) with magnetized kinetic ions (vs. $0.6717/0.5081$ and $1.3147/0.9771$ unmagnetized adiabatic-ion), while the lone fast beam root entering $-\gamma/\omega_r < 0.5$ at $k_\perp\rho_e = 1$ ($\xi_e = 6.1266 - 2.9708i$, $-\gamma/\omega_r = 0.4849$, identical in both ion regimes) exits by $k_\perp\rho_e = 3$ ($N = 0$) and is magnetic-dominated ($(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0221$, $C_\parallel = 0.0133$).
   - **AM–GM iKAW bound, Howes (2008) flux survival in BOTH ion regimes, and full Vlasov–Maxwell wave audit:** By the algebraic AM–GM bound $\max_{k_\perp\rho_e>0}\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$ ($0.458$ at $\beta_e = 0.4, \tau = 1$; $\le 0.707$ for all $\beta_e$ at $\tau = 1$), weakly damped cold-electron iKAWs require both $\beta_e \ll 1$ and $\tau \gg 1$. Under the Howes et al. (2008) local critical-balance cascade balance for *freely decaying* KAWs at $\beta_e = 0.4, \tau = 1$, the surviving linear-KAW energy flux is:
     - **Exact two-species magnetized GK:** $\epsilon_{\mathrm{KAW}}/\epsilon_0 = 4.57\%$ at $k_\perp\rho_e = 1$ and $8.98\times 10^{-4}$ at $k_\perp\rho_e = 3$ for $C_1^{3/2}C_2 = 2$ ($9.57\times 10^{-5}$ and $7.23\times 10^{-10}$ at fiducial $C_1^{3/2}C_2 = 6$);
     - **Unmagnetized adiabatic-ion GK:** $4.43\%$ at $k_\perp\rho_e = 1$ and $6.93\times 10^{-4}$ at $k_\perp\rho_e = 3$ for $C = 2$ ($8.70\times 10^{-5}$ and $3.32\times 10^{-10}$ at $C = 6$), and $4.12\%/3.54\%$ ($k_\perp\rho_e = 1$) and $5.95\times 10^{-4}/4.34\times 10^{-4}$ ($k_\perp\rho_e = 3$, $C = 2$) in unmagnetized kinetic-ion VM at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$.
     In full Vlasov–Maxwell theory at $\beta_e = 0.4, \tau = 1$ (where high-frequency modes satisfy $\omega \gg \Omega_i, k v_{\mathrm{th},i}$ so ions are unmagnetized and immobile to $O(m_e/m_i)$), whistlers across $\theta \in [1^\circ, 87^\circ]$ have $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$, first-band electron Bernstein modes lie above $f_{ce}$ ($\omega/\Omega_e = 1.24\text{--}1.71$, violating Taylor's hypothesis with $\omega/(k_\perp V_{\mathrm{rl}}) \sim 4\text{--}17$, $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$), and the oblique lower-hybrid / ion-acoustic branch appearing outside the adiabatic-ion window at $k_\parallel/k_\perp \approx 0.02$ ($\theta \approx 88.9^\circ$, $|\zeta_i| \sim 1.6\text{--}1.7$) has $-\gamma/\omega_r = 0.266, 0.320$ at $k_\perp\rho_e = 2, 3$ but is overwhelmingly electrostatic ($(\delta n/\delta B)^2_{\mathrm{norm}} = 102.8, 607.6 \gg 1$).
   - **Crucial scope limitation:** Strong linear collisionless damping in *all* regimes establishes that *free, undriven* linear electromagnetic wave packets cannot survive across $k_\perp\rho_e \gtrsim 1$, but does **not** exclude **nonlinearly driven electromagnetic fluctuations**—such as nonlinearly forced KAW-like fluctuations or electron-scale current sheets / reconnection layers fed by the sub-ion cascade (Camporeale & Burgess 2011; TenBarge & Howes 2013; Grošelj et al. 2018, 2019).

2. **Quantitative observational degeneracy at PSP $\mathrm{SNR}_B = 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$):**
   - Substituting the **unmagnetized adiabatic-ion linear KAW** magnetic-to-density ratio $R_{B/n}^{\mathrm{lin,ad}}(k_\perp\rho_e)$ directly into the Mondal et al. (`arXiv:2509.17061`) PSP noise-floor pipeline ($\mathrm{SNR}_B = 50$ at $f_{d_e}$, which reproduces Mondal et al.'s Fig. 5 benchmark: $-3.11$ vs. $-3.09$ for $n$ and $-4.67$ vs. $-4.72$ for $B$) yields a fitted magnetic slope of **$-3.81$** at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 1.97]$; 2-component $\theta = 90^\circ$ SCM trace: $-3.90$), **$-3.79$** at $\beta_e = 0.33$ ($k_\perp\rho_e \in [0.57, 1.81]$; 2-component: $-3.86$), and **$-3.78$** for a 95/5 core–halo VDF ($k_\perp\rho_e < 2.00$)—virtually identical to the observed 76-interval mean $\alpha_{2,B} = -3.78 \pm 0.04$. Retaining full **unmagnetized kinetic ions** at solar-wind critical-balance anisotropies $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$ gives **$-3.84, -3.89$** ($\beta_e = 0.40$) and **$-3.81, -3.86$** ($\beta_e = 0.33$). In the **exact two-species magnetized GK** limit ($\omega \ll \Omega_i$), the fit at $\beta_e = 0.33$ terminates below the Stokes bend ($k_\perp\rho_e < 1.80$) and still yields **$-3.79$**, whereas at $\beta_e = 0.40$ the $k_\perp\rho_e \approx 2\text{--}3$ ion-Stokes-line peak in $R_{B/n}^{(2\mathrm{sp})}$ extends the $\mathrm{SNR} \ge 2.5$ window to $k_\perp\rho_e = 3.36$ and flattens the fitted slope to **$-2.40$**.
   - In the same pipeline at $\beta_e = 0.33$ ($\mathrm{SNR}_B = 50$), normalized $|\delta\hat{n}^2/\delta\hat{b}^2|$ at $f/f_{d_e} = [1.0, 1.74, 2.0, 3.0, 4.0]$ is **`[1.00, 1.33, 1.44, 1.82, 1.91]`** for the unmagnetized adiabatic-ion linear KAW (`2.04` for the 2-component $\theta = 90^\circ$ trace) and **`[1.00, 1.34, 1.47, 1.87, 1.95]` / `[1.00, 1.38, 1.52, 1.97, 2.04]`** for unmagnetized kinetic-ion VM at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$—squarely inside Mondal et al. Fig. 4(c)'s observed mean $\approx 2.25$ ($\pm 1\sigma$ range $[1.8, 3.0]$) and lying *between* the conditional entropy-cascade closures (`1.78`–`2.32`). (In exact two-species magnetized GK, Fig. 4c tracks `[1.00, 1.33, 1.45, 1.84]` through $f/f_{d_e} = 3$ before dipping to `0.99` at $f/f_{d_e} = 4$ due to the ion-Stokes density minimum.)
   - Consequently, **at $\mathrm{SNR}_B = 50$ over $k_\perp\rho_e \lesssim 2\text{--}3$, magnetic spectral slopes and Fig. 4(c) $|\delta\hat{n}^2/\delta\hat{b}^2|$ ratios cannot discriminate between a finite-$k_\perp\rho_e$ electron entropy cascade and nonlinearly driven fluctuations carrying unmagnetized-ion linear-KAW polarization.** (Cold-electron fluid iKAW $-11/3$ gives $\alpha_{2,B} = -3.38$ and Fig. 4c ratio $1.24$, which is too shallow in both observables as well as theoretically excluded by the AM–GM bound at $\tau = 1$.)

3. **Closure-conditional finite-$k_\perp\rho_e$ entropy-cascade susceptibilities and transition-zone uncertainty:**
   - From the adiabatic-ion electron-scale gyrokinetic field equations and conserved generalized free energy $W$ (Schekochihin et al. 2009, §7.10, valid when $k_\perp\rho_i \gg 1$ and ion non-Boltzmann fluctuations $h_i$ are gyro-averaged/collisionally damped above $\rho_e$ or unmagnetized adiabatic in the low-frequency real-$\omega_{\mathrm{nl}}$ cascade), we derive closed-form finite-$k_\perp\rho_e$ magnetic-to-density susceptibilities $R_{B/n}(k_\perp\rho_e)$ and their multi-component core–halo generalizations **strictly conditional on three assumed velocity-space closures**: (i) Gibbs free-energy equipartition ($W_{\mathrm{eff}}^{-1}$), (ii) canonical-$g_e$ 2D velocity-space white-noise inversion, and (iii) phase-mixed canonical-$g_e$ inversion with velocity correlation width $\ell_v = c_v/(k_\perp\rho_e)$ across exponential, Gaussian, and Lorentzian kernels.
   - Because the $\mathrm{SNR}_B = 50$ fit samples only the **non-asymptotic transition window** $k_\perp\rho_e \in [0.63, 1.83\text{--}2.07]$ at $\beta_e = 0.40$ ($[0.57, 1.69\text{--}1.94]$ at $\beta_e = 0.33$), well outside $k_\perp\rho_e \gg 1$, **predicted susceptibilities and slopes depend substantially on the assumed velocity-space closure**: across $k_\perp\rho_e \in [0.63, 2.00]$, the three benchmark closures differ by up to **$1.994\times$** in absolute $R_{B/n}(k)$ (peak at $k_\perp\rho_e = 1.50$; **$2.277\times$** across all seven kernel/width variants; $1.661\times$ in normalized $R(k)/R(k_{d_e})$), the canonical-$g_e$ closures have slightly positive local slopes (`+0.134`, `+0.033`) at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.63$) where the electrostatic $g_e$-cascade ansatz is extrapolated into the KAW transition, and the resulting $\mathrm{SNR}_B = 50$ fitted slopes span **$-3.59$ to $-4.01$** (`-3.70` to `-4.01` single-Maxwellian $\beta_e = 0.40$; `-3.61` to `-3.96` at $\beta_e = 0.33$; `-3.59` to `-3.95` with a $5\text{--}10\%$ halo). Determining which velocity-space closure (if any) applies at $k_\perp\rho_e \sim 1$ requires nonlinear 3D kinetic simulations or direct electron velocity-space measurements.

4. **Quantitative degeneracy-breaking observables, asymptotic SNR thresholds, and Taylor's hypothesis:**
   - **3-axis magnetic compressibility $C_\parallel \equiv |\delta B_\parallel|^2/|\delta B_\perp|^2$ (lowest-SNR discriminant, robust in BOTH ion regimes):** Linear kinetic KAW eigenmodes collapse to $C_\parallel \ll 1$ in *both* ion regimes—**unmagnetized adiabatic-ion** gives $C_\parallel \propto (k_\perp\rho_e)^{-2}$ (`0.0520` at $k_\perp\rho_e = 2$, `0.0155` at $k_\perp\rho_e = 3$; unmagnetized kinetic-ion VM at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$ gives `0.0150, 0.0140` at $k_\perp\rho_e = 3$), while **exact two-species magnetized GK** collapses even faster as $C_\parallel \propto (k_\perp\rho_e)^{-4}$ (`0.0480` at $k_\perp\rho_e = 2$, `0.00621` at $k_\perp\rho_e = 3$). By contrast, all three conditional entropy-cascade closures predict $C_\parallel = O(1)$ (`1.23`–`3.21` at $k_\perp\rho_e = 2$, `1.08`–`2.38` at $k_\perp\rho_e = 3$, remaining `0.545`–`2.180` across $r_\parallel \in [0.25, 1.0]$). Under isotropic 3-axis magnetometer noise ($N_\parallel = N_B/3, N_\perp = 2 N_B/3$, noise limit $0.500$), linear KAWs and EEC closures separate cleanly onto **opposite sides of $0.500$** already at **$\mathrm{SNR}_B(f_{d_e}) \ge 200$** at $k_\perp\rho_e = 2$ (`0.083` ad-ion / `0.073` 2sp-GK vs. `1.10`–`2.67` EEC) and **$\mathrm{SNR}_B(f_{d_e}) \ge 500\text{--}1000$** at $k_\perp\rho_e = 3$ (`0.075`/`0.047` ad-ion and `0.013`/`0.010` 2sp-GK vs. `0.88`–`1.71` / `0.96`–`1.97` EEC).
   - **High-SNR asymptotic slope over $k_\perp\rho_e \ge 3$:** Within the near-Sun collisionless quasineutral window $k_\perp\rho_e < \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$ ($T_e \sim 25\,\mathrm{eV}, \beta_e = 0.4$), where Taylor's hypothesis improves monotonically as $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) \propto (k_\perp\rho_e)^{-2/3}$ ($0.0655 \to 0.0315 \to 0.0141 \to 0.0068$ at $k_\perp\rho_e = 1, 3, 10, 30$), fitting $k_\perp\rho_e \ge 3$ under an ideal flat high-frequency noise floor collapses EEC closure spread from $0.40$ to $0.04$: all three conditional EEC closures reach within $5\%$ of $-16/3$ ($\alpha_B = -5.09$ to $-5.13 \le -5.07$) at **$\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$** ($k_\perp\rho_e \lesssim 10.7\text{--}12.1$), revised upward by $100\text{--}300\times$ from Mondal et al.'s $10^3$ estimate. By contrast, linear-KAW polarization separates cleanly in *both* ion regimes: **unmagnetized adiabatic-ion** linear KAW retains its $\ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ factor and stays shallower at **$-4.83$** ($\mathrm{SNR}_B = 3\times 10^5$) and **$-4.88$** ($10^6$) (with **unmagnetized kinetic-ion VM** at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$ giving **$-4.85, -4.88$** at $3\times 10^5$ and **$-4.91, -4.95$** at $10^6$), whereas **exact two-species magnetized GK** plunges down from its $k_\perp\rho_e \approx 3$ ion-Stokes density minimum to give a much *steeper* fitted slope of **$-6.62$** at $3\times 10^5$ and **$-6.49$** at $10^6$ (or $-5.98 / -5.94$ over $k_\perp\rho_e \ge 5$), and fluid iKAW stays at $-3.58$.
   - **Cross-coherence $\gamma^2(\delta n_e, \delta B_\parallel)$ and velocity-space diagnostics:** Under incoherent entropy-cascade closures, $\gamma^2(\delta n_e, \delta B_\parallel)$ falls as $(k_\perp\rho_e)^{-2}$ (`0.169`–`0.232` at $k_\perp\rho_e = 2$, `0.065`–`0.085` at $k_\perp\rho_e = 3$, `0.022`–`0.036` at $k_\perp\rho_e = 5$) versus $\gamma^2 = 1$ for a single coherent linear eigenmode (noting that nonlinear broadening also lowers coherence in strong wave turbulence). Directly resolving electron velocity-space structure at $\delta v_\perp/v_{\mathrm{th},e} \sim (k_\perp\rho_e)^{-1}$ remains necessary to distinguish nonlinear phase mixing from forced current-sheet/wave dynamics.

## Claim

partial result

## Which open part

PC-000756 asks whether, once high-SNR measurements probe $k_\perp\rho_e \gg 1$ and resolve electron velocity-space structure, (a) the true sub-electron magnetic spectrum steepens to the $-16/3$ electron-entropy-cascade law, or (b) residual weakly damped electromagnetic fluctuations (such as persistent KAW/iKAW modes) near and below $\rho_e$ genuinely sustain a shallower magnetic spectrum than observed over $k_\perp\rho_e \lesssim 3$ in Mondal et al. (`arXiv:2509.17061`).

This submission contributes a **partial theoretical and diagnostic analysis** of PC-000756, establishing four bounded results while leaving the core nonlinear and empirical dichotomy open:
1. It characterizes **free linear collisionless mode damping** across isotropic, bi-Maxwellian, core–halo, and drifting core–halo–strahl electron VDFs at PSP parameters ($\beta_e = 0.4, \tau = 1$) and large $k_\perp\rho_e$ in **both** the exact two-species magnetized gyrokinetic regime (Howes et al. 2006; $\omega \ll \Omega_i$, where the root pins to the ion Landau Stokes line $-\gamma/\omega_r \approx 1.000$ above $k_\perp\rho_e \approx 1.92$) and the explicitly bounded **unmagnetized, adiabatic-ion regime** ($k_\parallel/k_\perp \sim 3\times 10^{-4}\text{--}5\times 10^{-3}$, containing PSP critical-balance anisotropy, where $-\gamma/\omega_r$ crosses $1$ at $k_\perp\rho_e = 1.918$ and reaches $1.2442$ at $k_\perp\rho_e = 3$), ruling out *freely propagating, weakly damped* linear KAW, cold-electron iKAW, whistler, and Bernstein wave packets—while explicitly noting that linear damping does **not** exclude *nonlinearly driven* electromagnetic fluctuations (forced damped modes or electron-scale current sheets).
2. It demonstrates a **quantitative observational degeneracy** at PSP's current $\mathrm{SNR}_B \simeq 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$): plugging the unmagnetized-ion linear KAW magnetic-to-density ratio (both adiabatic-ion GK and unmagnetized kinetic-ion Vlasov–Maxwell at solar-wind $k_\parallel/k_\perp = 10^{-3}\text{--}3\times 10^{-3}$) into Mondal et al.'s noise model reproduces both the observed magnetic slope ($-3.79$ to $-3.89$ vs. $-3.78 \pm 0.04$) and Fig. 4(c) ratio ($1.91$–$2.04$ vs. $\approx 2.25$, inside $[1.8, 3.0]$), proving that current PSP spectral-slope and $n/B$ ratio comparisons cannot distinguish an electron entropy cascade from nonlinearly driven KAW-like fluctuations.
3. It derives closed-form finite-$k_\perp\rho_e$ magnetic susceptibilities for the electron entropy cascade **strictly conditional on three assumed velocity-space closures**, explicitly quantifying their factor-of-$\sim 2$ susceptibility spread and $-3.59$ to $-4.01$ slope range in the non-asymptotic window $k_\perp\rho_e \in [0.63, 2.0]$.
4. It computes quantitative **degeneracy-breaking thresholds** for future observations (3-axis noisy $C_\parallel$ at $\mathrm{SNR}_B(f_{d_e}) \ge 200\text{--}1000$ for $k_\perp\rho_e = 2\text{--}3$ in both ion regimes, high-SNR asymptotic slopes over $k_\perp\rho_e \ge 3$ at $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$, $\delta n_e$–$\delta B_\parallel$ cross-coherence collapse, and Taylor's hypothesis validity).

Resolving PC-000756 completely still requires (i) fully nonlinear 3D kinetic simulations at realistic mass ratio resolving $k_\perp\rho_e \sim 0.5\text{--}10$ to test whether nonlinearly driven KAW-like fluctuations or current sheets persist and to validate which (if any) velocity-space closure holds across $k_\perp\rho_e \sim 1$, and (ii) future high-SNR 3-axis sub-$\rho_e$ spacecraft measurements and direct electron velocity-space diagnostics.

## Derivation

### 1. Conventions and Ion Regimes at Electron Scales ($k_\perp\rho_i \gg 1$)
We adopt the astrophysical gyrokinetic conventions of Howes et al. (2006, `arXiv:astro-ph/0511812`) and Schekochihin et al. (2009, `arXiv:0704.0044`) for a hydrogen plasma ($Z = 1$, $q_i = -q_e = e$, $n_{0i} = n_{0e} = n_0$, $m_i/m_e = 1836.15267343$): $v_{\mathrm{th},s} = \sqrt{2T_{0s}/m_s}$, $\rho_s = v_{\mathrm{th},s}/\Omega_s$, $d_s = c/\omega_{ps}$, $\beta_s = 8\pi n_0 T_{0s}/B_0^2 = \rho_s^2/d_s^2$, $\tau = T_{0i}/T_{0e} = \beta_i/\beta_e$, $\alpha_s = (k_\perp\rho_s)^2/2$, $\Gamma_0(\alpha) = I_0(\alpha)e^{-\alpha}$, $\Gamma_1(\alpha) = [I_0(\alpha) - I_1(\alpha)]e^{-\alpha}$, $\Gamma_2(\alpha) = 2\Gamma_1(\alpha)$, and plasma dispersion function $Z(\xi) = \pi^{-1/2}\int_L dx\,e^{-x^2}/(x - \xi) = i\sqrt{\pi}\,w(\xi)$. At PSP electron scales ($k_\perp\rho_e \ge 0.6$, $\tau \simeq 1$), $k_\perp\rho_i = \sqrt{\tau m_i/m_e}\,k_\perp\rho_e \ge 25.7$, so $\alpha_i \ge 330$ and $\Gamma_0(\alpha_i) \le 0.022$.

Crucially, however, smallness of $\Gamma_0(\alpha_i)$ alone does **not** guarantee adiabatic (Boltzmann) ions for strongly damped linear modes in **magnetized** gyrokinetics. Because the frequency normalized to the ion cyclotron frequency is
$$
\frac{\omega}{\Omega_i} = \frac{k_\parallel v_{\mathrm{th},e}}{\Omega_i}\,\xi_e = \frac{m_i}{m_e}\left(\frac{k_\parallel}{k_\perp}\right)(k_\perp\rho_e)\,\xi_e, \qquad \xi_e \equiv \frac{\omega}{|k_\parallel|v_{\mathrm{th},e}},
\tag{1}
$$
two physically distinct ion regimes arise at $k_\perp\rho_e \sim 1\text{--}10$ depending on the wavevector anisotropy $k_\parallel/k_\perp$:

1. **Regime I — Exact two-species magnetized gyrokinetics (Howes et al. 2006):** Valid strictly for $|\omega| \ll \Omega_i$, i.e.,
   $$
   \frac{k_\parallel}{k_\perp} \ll \frac{m_e}{m_i}\,\frac{1}{(k_\perp\rho_e)|\xi_e|} \approx \frac{5.45\times 10^{-4}}{(k_\perp\rho_e)|\xi_e|} \quad (\approx 5.42\times 10^{-4}\text{ at }k_\perp\rho_e = 1,\; 1.23\times 10^{-4}\text{ at }k_\perp\rho_e = 3).
   \tag{2}
   $$
   Here ions remain strictly magnetized ($n = 0$ parallel Landau resonance only), so the ion parallel phase-speed parameter is $\xi_i = \omega/(|k_\parallel|v_{\mathrm{th},i}) = \sqrt{m_i/(m_e\tau)}\,\xi_e \approx 42.85\,\xi_e$. Writing $\xi_i = x_i - i y_i$ ($x_i, y_i > 0$), the lower-half-plane analytic continuation $Z(\xi_i) = 2i\sqrt{\pi}e^{-\xi_i^2} - Z(-\xi_i)$ carries the exponential factor $|e^{-\xi_i^2}| = \exp(y_i^2 - x_i^2) = \exp\!\left[\frac{m_i}{m_e\tau}(y_e^2 - x_e^2)\right]$.
   - For $-\gamma/\omega_r = y_e/x_e < 1$ ($k_\perp\rho_e \lesssim 1.90$ at PSP parameters), $\mathrm{Re}(-\xi_i^2) < 0$, so $|\Gamma_0(\alpha_i)\xi_i Z(\xi_i)| \simeq \Gamma_0(\alpha_i) \le 0.022$ and adiabatic ions agree with the exact two-species system to $\le 3.59\times 10^{-3}$ for $k_\perp\rho_e \in [0.6, 1.75]$ ($7.30\times 10^{-4}$ at $k_\perp\rho_e = 1.90$).
   - Once $-\gamma/\omega_r > 1$, $|e^{-\xi_i^2}|$ explodes: at the adiabatic-ion $k_\perp\rho_e = 3$ root ($\xi_e = 0.9277 - 1.1543i$), $\xi_i = 39.7520 - 49.4606i$, giving $\mathrm{Re}(-\xi_i^2) = 866.13$ and $|e^{-\xi_i^2}| = 10^{376.15}$. Thus, **above $k_\perp\rho_e \approx 1.9$, adiabatic-ion roots are NOT roots of the Howes et al. (2006) two-species dispersion relation**, and kinetic ions must be retained explicitly in Regime I.

2. **Regime II — Unmagnetized, adiabatic-ion regime (magnetized gyrokinetic electrons + unmagnetized Boltzmann ions):** In the near-Sun solar wind ($\rho_i/L_0 \sim 10^{-4}\text{--}10^{-5}$, $(k_\parallel/k_\perp)|_{\rho_i} \sim 0.02\text{--}0.1$), KAW critical-balance scaling $k_\parallel/k_\perp \propto k_\perp^{-2/3}$ yields $k_\parallel/k_\perp \sim (0.8\text{--}8)\times 10^{-3}$ at $k_\perp\rho_e \sim 1\text{--}3$, where $|\omega|/\Omega_i \sim 2\text{--}40 \gg 1$ and the magnetized ion-gyrokinetic ordering $\omega \ll \Omega_i$ is already violated (Schekochihin et al. 2009, §7.11, Eq. 255 requires $\rho_i/L_0 \ll \beta_i^{3/2}(1+\beta_i)(m_e/m_i)^2 \sim 10^{-7}$ to keep $\omega \ll \Omega_i$ down to $\rho_e$). For unmagnetized straight-line ion orbits, the isotropic kinetic ion susceptibility is $\chi_{i,L} = \frac{2\omega_{pi}^2}{k^2 v_{\mathrm{th},i}^2}[1 + \zeta_i Z(\zeta_i)]$, $\chi_{i,T} = \frac{\omega_{pi}^2}{\omega^2}\zeta_i Z(\zeta_i)$ with 3D argument
   $$
   \zeta_i \equiv \frac{\omega}{k v_{\mathrm{th},i}} = \sqrt{\frac{m_i}{m_e\tau}}\,\frac{k_\parallel}{k}\,\xi_e.
   \tag{3}
   $$
   Simultaneously requiring (a) $|\omega| \gg \Omega_i$ (unmagnetized ion dynamics over the wave/damping time), (b) $|\zeta_i| \ll 1$ (adiabatic/Boltzmann unmagnetized ions, $1 + \zeta_i Z(\zeta_i) \simeq 1$, so $e^{-\zeta_i^2} = 1 + O(\zeta_i^2)$ **never blows up** even for $-\gamma/\omega_r > 1$), and (c) $|\omega| \ll \Omega_e$ (magnetized gyrokinetic electrons) defines the explicit anisotropy window
   $$
   \frac{m_e}{m_i}\,\frac{1}{(k_\perp\rho_e)|\xi_e|} \;\ll\; \frac{k_\parallel}{k_\perp} \;\ll\; \min\!\left(\sqrt{\frac{m_e\tau}{m_i}},\,\frac{1}{k_\perp\rho_e}\right)\frac{1}{|\xi_e|}.
   \tag{4}
   $$
   At PSP parameters ($\beta_e = 0.4, \tau = 1$), Eq. (4) evaluates to $5.42\times 10^{-4} \ll k_\parallel/k_\perp \ll 2.32\times 10^{-2}$ at $k_\perp\rho_e = 1$, $2.03\times 10^{-4} \ll k_\parallel/k_\perp \ll 1.74\times 10^{-2}$ at $k_\perp\rho_e = 2$, and $1.23\times 10^{-4} \ll k_\parallel/k_\perp \ll 1.58\times 10^{-2}$ at $k_\perp\rho_e = 3$—a $\sim 100\times$-wide window centered squarely on the solar-wind critical-balance anisotropy $k_\parallel/k_\perp \sim (0.8\text{--}8)\times 10^{-3}$.
   - *Explicit Gordeyev gyro-echo scope note:* In the exact magnetized collisionless Gordeyev integral $1 + i(\omega/\Omega_i)\int_0^\infty d\tau\,\exp[i(\omega/\Omega_i)\tau - \frac{1}{4}(k_\parallel\rho_i)^2\tau^2 - \frac{1}{2}(k_\perp\rho_i)^2(1-\cos\tau)]$, the $m = 0$ short-time peak ($\tau \ll 2\pi$) gives identically the unmagnetized response $1 + \zeta_i Z(\zeta_i)$. For a strongly damped mode ($|\gamma|/\Omega_i \sim 5\text{--}40 \gg 1$), an initial perturbation decays by $e^{-2\pi|\gamma|/\Omega_i} \ll 10^{-14}$ well before $t = 2\pi/\Omega_i$, and in solar-wind turbulence ($\delta B(\rho_i)/B_0 \sim 0.1$ on the $\rho_i$ scale), magnetic-field inhomogeneity over a single ion Larmor orbit shifts the ion position by $k_\perp\delta r_\perp \sim (\delta B/B_0)k_\perp\rho_i \sim 4\text{--}13 \gg 1$, destroying coherent $m \ge 1$ gyro-echoes at $t = 2\pi m/\Omega_i$ (as does ion collisionality when the ion-entropy collisional cutoff lies above $\rho_e$, Schekochihin et al. 2009, §7.10). In an idealized, strictly uniform-$\mathbf{B}_0$, zero-collision $t \to \infty$ linear Laplace-pole problem with no orbit decorrelation, $m \ge 1$ echoes vanish only if $\pi(k_\parallel\rho_i) > 2 y_i$, i.e. $k_\parallel/k_\perp > \frac{2}{\pi\tau}y_e/(k_\perp\rho_e) = 0.245$ at $k_\perp\rho_e = 3$ (where $|\zeta_i| \gg 1$). The unmagnetized adiabatic-ion dispersion relation (Regime II) therefore governs the physical finite-time ($t \ll 2\pi/\Omega_i$) or orbit-decorrelated/collisionally-damped-$h_i$ solar-wind response across Eq. (4), while Regime I governs strictly uniform-$\mathbf{B}_0$, $\omega \ll \Omega_i$ two-species gyrokinetics.

In the adiabatic-ion electron-scale gyrokinetic system (Schekochihin et al. 2009, §7.10, Eqs. 243–245; used in Section 3 for the real-$\omega_{\mathrm{nl}}$ electron entropy cascade where $h_i$ is gyro-averaged/collisionally damped above $\rho_e$), the field equations hold for arbitrary $k \equiv k_\perp\rho_e > 0$:
$$
\left(1 + \frac{Z}{\tau}\right)\tilde{\phi}_\mathbf{k} = -\frac{1}{n_0}\int d^3\mathbf{v}\,J_0(k\tilde{v}_\perp)\,h_{e,\mathbf{k}}, \qquad \frac{\delta n_{e,\mathbf{k}}}{n_0} = -\frac{Z}{\tau}\tilde{\phi}_\mathbf{k},
\tag{5}
$$
$$
\frac{k^2}{2\beta_e}\tilde{A}_\mathbf{k} = -\frac{1}{n_0}\int d^3\mathbf{v}\,\tilde{v}_\parallel J_0(k\tilde{v}_\perp)\,h_{e,\mathbf{k}}, \qquad \tilde{B}_{\perp,\mathbf{k}} \equiv \frac{\delta B_{\perp,\mathbf{k}}}{B_0} = \frac{i k}{2}\tilde{A}_\mathbf{k},
\tag{6}
$$
$$
\tilde{B}_{\parallel,\mathbf{k}} \equiv \frac{\delta B_{\parallel,\mathbf{k}}}{B_0} = -\frac{\beta_e}{2}\frac{1}{n_0}\int d^3\mathbf{v}\,2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}\,h_{e,\mathbf{k}},
\tag{7}
$$
with conserved generalized free energy (normalized by $n_0 T_e/2$; Schekochihin et al. 2009, Eq. 36)
$$
\frac{W}{n_0 T_e/2} = \sum_\mathbf{k}\left[\frac{1}{n_0}\int d^3\mathbf{v}\,\frac{|h_{e,\mathbf{k}}|^2}{F_{0e}} - \left(1+\frac{Z}{\tau}\right)|\tilde{\phi}_\mathbf{k}|^2 + \frac{2}{\beta_e}\left(|\tilde{B}_{\perp,\mathbf{k}}|^2 + |\tilde{B}_{\parallel,\mathbf{k}}|^2\right)\right].
\tag{8}
$$

---

### 2. Linear Free-Mode Damping Audit in Both Ion Regimes, AM–GM iKAW Bound, Non-Maxwellian VDFs, & Nonlinear-Driving Caveat

#### 2.1 Exact Two-Species Magnetized Gyrokinetics (Regime I) vs. Unmagnetized Adiabatic-Ion Limit (Regime II)
In the basis $\mathbf{u} = (\tilde{\phi},\, \tilde{\psi},\, \tilde{B}_\parallel)^T$ with $\tilde{\phi} = e\phi/T_{\mathrm{ref}}$, $\tilde{\psi} = (e/T_{\mathrm{ref}})(\omega A_\parallel/(k_\parallel c))$ (so $\tilde{B}_\perp = i\frac{k}{2\xi_e}\tilde{\psi}$), and $\tilde{B}_\parallel = \delta B_\parallel/B_0$, the linear collisionless two-species gyrokinetic matrix (Howes et al. 2006, Eqs. C15–C22) is $\mathbf{M}(\xi_e; k) = \mathbf{M}_{\mathrm{ion}} + \mathbf{M}_{\mathrm{elec}} + \mathrm{diag}(0, -\frac{k^2}{2\beta_e\xi_e^2}, -\frac{2}{\beta_e})$, where for isotropic kinetic ions ($\alpha_i = \frac{1}{2}k^2\tau m_i/m_e$, $\xi_i = \xi_e\sqrt{m_i/(m_e\tau)}$, $xZ_i \equiv \xi_i Z(\xi_i)$)
$$
\mathbf{M}_{\mathrm{ion}} = \begin{pmatrix}
(1 + \Gamma_{0i}xZ_i)/\tau & -\Gamma_{0i}(1 + xZ_i)/\tau & +\Gamma_{1i}xZ_i \\
-\Gamma_{0i}(1 + xZ_i)/\tau & +\Gamma_{0i}(1 + xZ_i)/\tau & -\Gamma_{1i}(1 + xZ_i) \\
+\Gamma_{1i}xZ_i & -\Gamma_{1i}(1 + xZ_i) & +2\tau\Gamma_{1i}xZ_i
\end{pmatrix}.
\tag{9}
$$
For isotropic Maxwellian electrons, $\xi_e^2\det\mathbf{M}$ is an entire function of $\xi_e$ satisfying the exact algebraic identity $A(\xi_e)\,\tau\,\xi_e^2\det\mathbf{M} = \mathcal{D}_{\mathrm{Howes}}$ (Howes et al. 2006, Eq. 28; verified to $1.88\times 10^{-16}$), while removing the spurious $A(\xi_e) = 0$ roots of $\mathcal{D}_{\mathrm{Howes}}$. Setting $\Gamma_{0i} = \Gamma_{1i} = 0$ in Eq. (9) recovers the unmagnetized adiabatic-ion limit ($\mathbf{M}_{\mathrm{ion}} = \mathrm{diag}(1/\tau, 0, 0)$).

**Large-$k_\perp\rho_e$ asymptotics in the two ion regimes:**
- **Regime I (Exact two-species magnetized GK, $\omega \ll \Omega_i$, $k_\perp\rho_e \gg 1$):** As $k \to \infty$, $\Gamma_{0e} \sim (\sqrt{\pi}k)^{-1}$ and $\Gamma_{0i} \sim (\sqrt{\pi}k_\perp\rho_i)^{-1}$. Because $|\xi_i| = \sqrt{m_i/(m_e\tau)}|\xi_e| \gg |\xi_e|$, the ion analytic-continuation exponential $2i\sqrt{\pi}\Gamma_{0i}\xi_i e^{-\xi_i^2}$ activates *immediately* as $-\gamma/\omega_r$ approaches $1$ ($\arg\xi_e \to -\pi/4$), before the electron Landau term can grow. Driving $A(\xi_e) = 1 + \Gamma_{0i}\xi_i Z(\xi_i) + \tau(1 + \Gamma_{0e}\xi_e Z(\xi_e)) \to 0$ therefore pins the root to the **ion Landau Stokes line** with $\Gamma_{0i}\xi_i Z(\xi_i) \to -(1 + \tau)$ while $\Gamma_{0e}\xi_e Z(\xi_e) \to 0$, yielding $|\xi_e| \approx \mathrm{const}$ ($\xi_* \approx 0.935 - 0.936i$ for PSP parameters, $x_i \approx 40.0$) and
  $$
  -\frac{\gamma}{\omega_r} = \frac{y_i}{x_i} \simeq 1 + \frac{\ln\!\left(\frac{1+\tau}{2}\frac{k_\perp\rho_i}{|\xi_i|}\right)}{2 x_i^2}, \qquad
  R_{B/n}^{(2\mathrm{sp})}(k) \sim \frac{(1+\tau)^2\beta_e^2|\xi_*|^2}{(k_\perp\rho_e)^2}, \qquad
  C_\parallel^{(2\mathrm{sp})}(k) \propto (k_\perp\rho_e)^{-4}.
  \tag{10}
  $$
  Equation (10) agrees with the numerical two-species root to $5.1\times 10^{-6}$ at $k_\perp\rho_e = 100$ (`1.001343` vs. `1.001348`) and $2.6\times 10^{-6}$ at $k_\perp\rho_e = 1000$ (`1.002065` vs. `1.002067`), with $k^2 R_{B/n}^{(2\mathrm{sp})}(1000) = 1.1253$ vs. $(1+\tau)^2\beta_e^2|\xi_*|^2 = 1.1199$. Moreover, as $\Gamma_{0i}\xi_i Z(\xi_i)$ transitions smoothly from $0$ ($k_\perp\rho_e \approx 1.9$) to $-(1+\tau) = -2$ ($k_\perp\rho_e \gg 10$), it passes close to $-1$ at $k_\perp\rho_e \approx 3.0$, causing $|\delta n_e/n_0| = |\delta n_i/n_0| \approx |1 + \Gamma_{0i}\xi_i Z(\xi_i)|\,|\tilde{\phi}|/\tau$ to pass through a minimum and producing a resonant bump $R_{B/n}^{(2\mathrm{sp})}(3) = 1.2723$ before the $k^{-2}$ falloff, while $C_\parallel^{(2\mathrm{sp})} \propto k^{-4}$ because $\Gamma_{1e}\xi_e Z(\xi_e) \propto k^{-3}$ (with bounded $\xi_e Z(\xi_e) = O(1)$) versus $\delta B_\perp \propto k^{-1}$.
- **Regime II (Unmagnetized adiabatic-ion GK, valid within Eq. 4 up to $k_\perp\rho_e \ll \min[(k_\parallel/k_\perp)^{-1}|\xi_e|^{-1}, \sqrt{2\beta_e}\,c/v_{\mathrm{th},e}]$):** With $\Gamma_{0i} = \Gamma_{1i} = 0$, both $|\xi_e| \gg 1$ and $|\xi_e| = O(1)$ with $\mathrm{Im}\,\xi_e \ge -\mathrm{Re}\,\xi_e$ fail to cancel the $O(k^2)$ term in $\det\mathbf{M}$, forcing the electron Landau condition $A(\xi_e) = 1 + \tau[1 + \Gamma_0(\alpha_e)\xi_e Z(\xi_e)] \to 0$, i.e. $\xi_e Z(\xi_e) = -K$ with $K = (1+\tau)/[\tau\Gamma_0(\alpha_e)] \sim \frac{1+\tau}{\tau}\sqrt{\pi}k$. Matching modulus and phase of $2i\sqrt{\pi}(x-iy)e^{(y^2-x^2)+2ixy} \simeq -(K-1)$ gives the least-damped ($m=0$) electron Landau-tower branch
  $$
  y \sim \sqrt{\ln\!\left(\frac{1+\tau}{2\tau}\,k_\perp\rho_e\right)}, \qquad x \sim \frac{\pi}{2y}, \qquad -\frac{\gamma}{\omega_r} \sim \frac{2}{\pi}\ln\!\left(\frac{1+\tau}{2\tau}\frac{k_\perp\rho_e}{\sqrt{\ln(k_\perp\rho_e)}}\right),
  \tag{11}
  $$
  verified to $8.92\times 10^{-3}$ at $k_\perp\rho_e = 100$ (`3.0375`), with eigenmode ratios
  $$
  R_{B/n}^{\mathrm{lin,ad}}(k_\perp\rho_e) \sim (1+\tau)^2\beta_e^2\frac{|\xi_e|^2}{(k_\perp\rho_e)^2} \propto \frac{\ln(k_\perp\rho_e)}{(k_\perp\rho_e)^2}, \qquad C_\parallel^{\mathrm{lin,ad}}(k_\perp\rho_e) \propto (k_\perp\rho_e)^{-2} \to 0.
  \tag{12}
  $$

**Argument Principle in BOTH regimes:** Inside any weakly damped wedge $-\gamma/\omega_r < r_{\max} < 1$, $\mathrm{Re}(-\xi_i^2) < 0$ everywhere along the contour, so $\xi_e^2\det\mathbf{M}$ is entire and non-overflowing for both kinetic and adiabatic ions. Evaluating $(2\pi i)^{-1}\oint (\mathcal{D}'/\mathcal{D})\,d\xi_e$ confirms **identically** in both regimes: $N(-\gamma/\omega_r < 0.3) = 1$ at $k_\perp\rho_e = 0.3$ and $0$ at $k_\perp d_e = 1$; $N(-\gamma/\omega_r < 0.5) = 0$ at $k_\perp\rho_e = 1, 3, 10$; and $N(-\gamma/\omega_r < 0.7) = 0$ at $k_\perp\rho_e = 1.5, 5$.

#### 2.2 Algebraic AM–GM Upper Bound on Cold-Electron iKAW Phase Speed & Flux Survival
In the cold-electron iKAW dispersion relation of Chen & Boldyrev (2017, Eqs. 5 & A10),
$$
\left(\xi_e^{\mathrm{iKAW}}\right)^2 = \frac{k^2}{(\beta_e + k^2)(\beta_e + 2/\tau + k^2)},
\tag{13}
$$
applying the AM–GM inequality to $(\beta_e + k^2)(\beta_e + 2/\tau + k^2) \ge k^2(\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau})^2$ gives the global upper bound
$$
\max_{k_\perp\rho_e > 0}\xi_e^{\mathrm{iKAW}} = \frac{1}{\sqrt{\beta_e} + \sqrt{\beta_e + 2/\tau}}, \qquad \text{attained at } k_\perp\rho_e = \left[\beta_e\left(\beta_e + \frac{2}{\tau}\right)\right]^{1/4}.
\tag{14}
$$
Weak electron Landau damping ($\xi_e \gg 1$) therefore requires both $\beta_e \ll 1$ and $\tau \gg 1$; at $\tau = 1$, $\max\xi_e^{\mathrm{iKAW}} \le 1/\sqrt{2} = 0.707 < 1$ for all $\beta_e$ ($0.458$ at $\beta_e = 0.4$). Integrating the Howes et al. (2008) local critical-balance cascade damping $\epsilon(k)/\epsilon_0 = \exp\!\left(-2 C_1^{3/2}C_2\int_{0.02}^k (-\gamma/\omega_r)\,d\ln k'\right)$ across all nine $(\beta_e, \tau)$ regimes (Verification Section [2]) confirms strong suppression of *freely decaying* KAW energy flux in **both** ion regimes: at PSP ($\beta_e = 0.4, \tau = 1$), $\epsilon(k)/\epsilon_0$ at $k_\perp\rho_e = 1, 3$ is **`4.57e-2, 8.98e-4`** ($C = 2$) and **`9.57e-5, 7.23e-10`** ($C = 6$) in exact two-species magnetized GK, versus **`4.43e-2, 6.93e-4`** ($C = 2$) and **`8.70e-5, 3.32e-10`** ($C = 6$) in unmagnetized adiabatic-ion GK (and `4.12e-2, 5.95e-4` / `3.54e-2, 4.34e-4` for unmagnetized kinetic-ion VM at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$).

#### 2.3 Multi-Component Bi-Maxwellian, Core–Halo, & Drifting-Strahl Audit (Both Ion Regimes)
Representing near-Sun PSP electron VDFs (Halekas et al. 2021, `arXiv:2010.10302`) as a sum of zero-net-current ($\sum_a f_a v_{da} = 0$) drifting bi-Maxwellian components normalized to fixed total effective temperature $\sum_a f_a(\theta_{\parallel a} + 2\theta_{\perp a})/3 = 1$ ($\beta_e = 0.4, \tau = 1$), the electron matrix block is $\mathbf{M}_{\mathrm{elec}} = \sum_a \mathbf{T}_a^T \mathbf{M}_a^{\mathrm{rest}}(\xi_e - v_{da})\mathbf{T}_a$ with $\mathbf{T}_a = \left(\begin{smallmatrix} 1 & -v_{da}/\xi_e & 0 \\ 0 & 1 - v_{da}/\xi_e & 0 \\ 0 & 0 & 1 \end{smallmatrix}\right)$ and rest-frame entries ($\alpha_a = \frac{1}{2}k^2\theta_{\perp a}$, $A_a = \theta_{\perp a}/\theta_{\parallel a}$, $\xi_a = (\xi_e - v_{da})/\sqrt{\theta_{\parallel a}}$, $xZ_a \equiv \xi_a Z(\xi_a)$):
$$
r_{00} = \frac{f_a}{\theta_{\perp a}}(1 - \Gamma_{0a}) + \frac{f_a}{\theta_{\parallel a}}\Gamma_{0a}(1 + xZ_a), \qquad
r_{01} = -\frac{f_a}{\theta_{\parallel a}}\Gamma_{0a}(1 + xZ_a),
\tag{15}
$$
$$
r_{02} = -f_a\Gamma_{1a}\left[A_a(1 + xZ_a) - 1\right], \quad
r_{12} = +f_a\Gamma_{1a} A_a(1 + xZ_a), \quad
r_{22} = 2 f_a\theta_{\perp a}\Gamma_{1a}\left[A_a(1 + xZ_a) - 1\right],
$$
$$
r_{11} = -r_{01} - \frac{f_a}{2(\xi_e - v_{da})^2}\left(1 - \frac{1}{A_a}\right)(1 - \Gamma_{0a}).
$$
Adding $\mathbf{M}_{\mathrm{ion}}$ from Eq. (9) yields the **exact two-species magnetized kinetic-ion** system; setting $\Gamma_{0i} = \Gamma_{1i} = 0$ gives the **unmagnetized adiabatic-ion** limit. Cross-checking the exact two-species magnetized GK roots against the **full magnetized Stix bi-Maxwellian/drifting Vlasov–Maxwell tensor retaining all ion cyclotron harmonics** (verified against the MHD firehose relation to $1.92\times 10^{-4}$ and the analytical bi-Maxwellian electrostatic response to $6.50\times 10^{-11}$) across 15 test points (five stationary and drifting VDFs at $k_\perp\rho_e = 1, 2, 3$ and $\theta = 89.999^\circ$) yields a maximum relative discrepancy of **$6.23\times 10^{-5}$** (and $1.2\text{--}6.5\times 10^{-7}$ at the Stokes-pinned $k_\perp\rho_e = 3$ roots). Across all 10 equilibria (Verification Section [6]), whenever the adiabatic-ion damping exceeds $1$ ($k_\perp\rho_e = 2$ for isotropic, $A_e = 0.70$, strong strahl $+k_\parallel$; $k_\perp\rho_e = 3$ for 9 of 10 equilibria), exact two-species magnetized GK pins tightly to $-\gamma/\omega_r \in [0.9992, 1.0002]$, while the Argument Principle with kinetic ions confirms $N(-\gamma/\omega_r < 0.5) = 0$ at $k_\perp\rho_e = 1, 3$ for all six stationary and both nominal drifting cases (with the lone strong-strahl $+k_\parallel$ beam mode at $k_\perp\rho_e = 1$, $\xi_e = 6.1266 - 2.9708i$, $-\gamma/\omega_r = 0.4849$, exiting by $k_\perp\rho_e = 3$ and remaining magnetic-dominated, $(\delta n/\delta B)^2_{\mathrm{norm}} = 0.0221, C_\parallel = 0.0133$).

#### 2.4 Full Hot-Plasma Stix Vlasov–Maxwell Benchmarks (Explicit Ion Models) & High-Frequency Mode Audit
Replacing any silent large-$\lambda_i$ shortcut with an explicit `ion_mode` selector (`"magnetized"` retaining all significant ion cyclotron harmonics up to $|n| \le \max(40, 8\sqrt{\lambda_i} + 2|\omega|/\Omega_i + 30)$ vs. `"unmagnetized"` retaining exact $\zeta_i Z(\zeta_i)$ and $\chi_{i,T}$) and using row-equilibrated determinants eliminates numerical underflow and verifies both regimes cleanly:
1. **Magnetized ions ($\theta = 89.999^\circ$, $|\omega|/\Omega_i \le 0.08 \ll 1$):** Full magnetized Stix Vlasov–Maxwell reproduces **exact two-species magnetized GK** at $k_\perp\rho_e = 1, 2, 3$ to `2.19e-5`, `5.15e-7`, and `1.75e-7`, confirming Stokes-line pinning (`-g/w = 0.99924` at $k_\perp\rho_e = 2$, `1.00002` at $k_\perp\rho_e = 3$) directly in full magnetized Vlasov–Maxwell theory.
2. **Unmagnetized kinetic ions inside Eq. (4):** At solar-wind critical-balance anisotropies $k_\parallel/k_\perp = 3\times 10^{-4}, 10^{-3}, 3\times 10^{-3}, 5\times 10^{-3}$, unmagnetized kinetic-ion Stix Vlasov–Maxwell agrees with unmagnetized adiabatic-ion GK across $k_\perp\rho_e \in [0.63, 10]$ to $0.35\%, 1.12\%, 3.46\%, 6.37\%$ in $\xi_e$, with slightly *stronger* damping ($-\gamma/\omega_r = 1.2499, 1.2627, 1.3025, 1.3490$ at $k_\perp\rho_e = 3$, crossing $-\gamma/\omega_r = 1$ at $k_\perp\rho_e = 1.859, 1.737$ for $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$), and converges formally to unmagnetized adiabatic-ion GK as $\theta \to 90^\circ$ (`1.96e-2, 1.95e-3, 2.05e-4` at $89.9^\circ, 89.99^\circ, 89.999^\circ$).
3. **Whistlers, electron Bernstein, and oblique lower-hybrid/ion-acoustic modes:** At high frequencies $\omega \gg \Omega_i, k v_{\mathrm{th},i}$, ions are unmagnetized and immobile to $O(m_e/m_i)$. Whistlers across $\theta \in [1^\circ, 87^\circ]$ satisfy $\min_\theta(-\gamma/\omega_r) = 0.301, 0.505, 0.658, 0.800$ at $k\rho_e = 1.0, 1.5, 2.0, 2.5$ with $(\delta n/\delta B)^2_{\mathrm{norm}} \le 0.059$. First-band electron Bernstein modes at $\theta = 89.9^\circ$ have $\omega/\Omega_e = 1.71, 1.39, 1.24$ at $k_\perp\rho_e = 1, 2, 3$, violate Taylor's hypothesis ($\omega/(k_\perp V_{\mathrm{rl}}) \sim 4\text{--}17$), and have $(\delta n/\delta B)^2_{\mathrm{norm}} \le 3.5\times 10^{-4}$. Above the upper boundary of Eq. (4) ($k_\parallel/k_\perp \approx 0.02, \theta \approx 88.9^\circ$, $|\zeta_i| \sim 1.6\text{--}1.7$), an oblique lower-hybrid / ion-acoustic branch appears at $\omega/\Omega_e = 0.0745 - 0.0198i$ ($k_\perp\rho_e = 2$, $-\gamma/\omega_r = 0.266$) and $0.1071 - 0.0342i$ ($k_\perp\rho_e = 3$, $-\gamma/\omega_r = 0.320$), but it is overwhelmingly electrostatic ($(\delta n/\delta B)^2_{\mathrm{norm}} = 102.8$ and $607.6 \gg 1$) and therefore cannot sustain a shallow magnetic spectrum.

#### 2.5 Why Linear Damping Alone Does Not Exclude Nonlinearly Driven Electromagnetic Fluctuations
Linear dispersion theory determines the decay rate of *unforced* eigenmodes, not the steady-state amplitude of fluctuations continuously supplied by nonlinear couplings from $k_\perp\rho_e \lesssim 1$. In strongly nonlinear kinetic turbulence, both **nonlinearly forced damped fluctuations** (Camporeale & Burgess 2011, `arXiv:1101.6032`) and **coherent electron-scale current sheets / reconnection layers** (TenBarge & Howes 2013, `arXiv:1304.2958`; Grošelj et al. 2018, 2019, `arXiv:1710.03581`, `arXiv:1806.05741`; Arrò et al. 2022, `arXiv:2112.12753`) can sustain electromagnetic power at $k_\perp\rho_e \sim 1\text{--}3$ despite $-\gamma/\omega_r \sim 0.5\text{--}1.3$. Our linear damping audit therefore excludes freely propagating undamped linear wave packets (and cold-electron fluid iKAWs at $\tau = 1$), but **cannot by itself rule out nonlinearly driven electromagnetic fluctuations near $\rho_e$**.

---

### 3. Conditional Finite-$k_\perp\rho_e$ Magnetic Susceptibilities of the Electron Entropy Cascade

The asymptotic $k_\perp\rho_e \gg 1$ entropy-cascade theory of Schekochihin et al. (2009) and Plunk et al. (2010) establishes $E_n \propto k_\perp^{-10/3}$ and $E_B \propto k_\perp^{-16/3}$ under the adiabatic-ion electron-scale gyrokinetic equations (5)–(8) (where real nonlinear turnover frequencies $\omega_{\mathrm{nl}}$ avoid linear Landau Stokes-line blowup and $h_i$ is gyro-averaged/collisionally damped above $\rho_e$), but does **not** fix the velocity-space two-point correlation function of $h_{e,\mathbf{k}}(\mathbf{v})$ or $g_{e,\mathbf{k}}(\mathbf{v})$ in the transitional regime $k_\perp\rho_e \sim 0.6\text{--}2.5$. To map out finite-$k_\perp\rho_e$ FLR effects and quantify **closure uncertainty**, we derive closed-form susceptibilities under three explicit velocity-space closures—**all results in this section are strictly conditional on the assumed closure.**

#### 3.1 Closure 1: Gyrokinetic Free-Energy Equipartition ($W_{\mathrm{eff}}^{-1}$)
At fixed $\mathbf{k}$, decomposing $h_{e,\mathbf{k}}(\mathbf{v}) = h_e^{\mathrm{proj}} + h_e^\perp$ onto the field-kernel subspace $\mathrm{span}\{\psi_0, \psi_\parallel, \psi_\perp\}$ ($\psi_0 = J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\parallel = \tilde{v}_\parallel J_0(k\tilde{v}_\perp)F_{0e}$, $\psi_\perp = 2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}F_{0e}$) gives the block-diagonal Gram matrix $G_{\mathrm{even}} = \left(\begin{smallmatrix} \Gamma_0 & \Gamma_1 \\ \Gamma_1 & 2\Gamma_1 \end{smallmatrix}\right)$, $G_{\parallel\parallel} = \frac{1}{2}\Gamma_0$. Substituting Eqs. (5)–(7) into Eq. (8) decouples $h_e^\perp$ identically and yields $W_{\mathrm{eff}} = \frac{n_0 T_e}{2}\sum_\mathbf{k}[\mathbf{x}_{\mathrm{even}}^\dagger H_{\mathrm{even}}\mathbf{x}_{\mathrm{even}} + H_{B_\perp}|\tilde{B}_\perp|^2]$, where $s \equiv 1 + Z/\tau$, $b \equiv 2/\beta_e$, $H_{B_\perp} = b(1 + k^2/(\beta_e\Gamma_0))$, and
$$
H_{\mathrm{even}} = \frac{1}{2\Gamma_0 - \Gamma_1}\begin{pmatrix} s(2s - 2\Gamma_0 + \Gamma_1) & -s b \\ -s b & b(b\Gamma_0/\Gamma_1 + 2\Gamma_0 - \Gamma_1) \end{pmatrix}, \qquad
\Delta(\alpha_e) \equiv (s - \Gamma_0)(b + 2\Gamma_1) + \Gamma_1^2 > 0.
\tag{16}
$$
**Conditional on** the Gibbs equipartition ansatz $P[h_{e,\mathbf{k}}] \propto \exp(-W_\mathbf{k}/T_*(k))$, inverting $H_{\mathrm{even}}$ and $H_{B_\perp}$ (verified to $1.11\times 10^{-16}$) yields
$$
\frac{\langle|\delta n_e/n_0|^2\rangle_W}{T_*} = \left(\frac{Z}{\tau}\right)^2\frac{\Gamma_0(b + 2\Gamma_1) - \Gamma_1^2}{s\,\Delta(\alpha_e)}, \qquad
\frac{\langle|\delta B_\parallel/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_1[2(s-\Gamma_0)+\Gamma_1]}{b\,\Delta(\alpha_e)},
\tag{17}
$$
$$
\frac{\langle|\delta B_\perp/B_0|^2\rangle_W}{T_*} = \frac{\Gamma_0}{b\,(k^2/\beta_e + \Gamma_0)}, \qquad
\frac{\langle(\delta n_e/n_0)(\delta B_\parallel^*/B_0)\rangle_W}{T_*} = -\frac{Z}{\tau}\frac{\Gamma_1}{\Delta(\alpha_e)} < 0,
\tag{18}
$$
with $k_\perp\rho_e \to \infty$ asymptotics $R_{B/n}^{(W)}(k) \sim (1 + \tau/Z)^2\beta_e^2/k^2$, $C_\parallel^{(W)} \to 1$, and $\gamma^2_W(\delta n_e, \delta B_\parallel) \sim \frac{1}{2}k^{-2} \to 0$.

#### 3.2 Closures 2 & 3: Canonical-$g_e$ Field Inversion (White-Noise and Phase-Mixed)
In terms of the canonical non-adiabatic distribution $g_e \equiv h_e + \frac{e F_{0e}}{T_e}\langle\chi_e\rangle_{\mathbf{R}_e}$ (Plunk et al. 2010), Eqs. (5)–(7) yield the exact kinematic field-inversion system (verified to $1.55\times 10^{-14}$ by Gauss–Laguerre–Hermite quadrature):
$$
\begin{pmatrix} s - \Gamma_0 & \Gamma_1 \\ -\Gamma_1 & b + 2\Gamma_1 \end{pmatrix}\begin{pmatrix}\tilde{\phi}_\mathbf{k} \\ \tilde{B}_{\parallel,\mathbf{k}}\end{pmatrix} = \begin{pmatrix}-M_0(\mathbf{k}) \\ -M_\perp(\mathbf{k})\end{pmatrix}, \qquad \tilde{B}_{\perp,\mathbf{k}} = \frac{-i\,\beta_e\,k}{k^2 + \beta_e\Gamma_0(\alpha_e)}\,M_\parallel(\mathbf{k}),
\tag{19}
$$
where $M_0 = n_0^{-1}\int d^3\mathbf{v}\,J_0 g_e$, $M_\parallel = n_0^{-1}\int d^3\mathbf{v}\,\tilde{v}_\parallel J_0 g_e$, and $M_\perp = n_0^{-1}\int d^3\mathbf{v}\,2\tilde{v}_\perp^2\frac{J_1(k\tilde{v}_\perp)}{k\tilde{v}_\perp}g_e = -\frac{2}{k}\partial_p M_0(p)|_{p=k}$ (Hankel-derivative identity verified to $1.14\times 10^{-11}$). Defining $r_\parallel \equiv \langle|M_\parallel|^2\rangle/\langle|M_0|^2\rangle$ and $\kappa_\perp \equiv \lim_{k\to\infty}\frac{k^2}{2}\langle|M_\perp|^2\rangle/\langle|M_0|^2\rangle$, Eq. (19) yields $R_{B/n}(k) \sim (1+\tau/Z)^2\beta_e^2(r_\parallel + \kappa_\perp/2)k^{-2}$ and $C_\parallel \to \kappa_\perp/(2 r_\parallel)$:
- **Closure 2 (2D white-noise in $g_e$, $r_\parallel = 1/2$):** Gives $\kappa_\perp = 1$, $C_\parallel \to 1$, and $C_\parallel(3) = 1.090$ (varying $r_\parallel \in [0.25, 1.0]$ shifts $C_\parallel(3)$ over $[0.545, 2.180]$).
- **Closure 3 (Phase-mixed $g_e$ with $\ell_v = c_v/(k_\perp\rho_e)$, $r_\parallel = 1/2$):** Gives $\kappa_\perp = 2$, $R_{B/n} \sim \frac{3}{2}(1+\tau/Z)^2\beta_e^2 k^{-2}$, $C_\parallel \to 2$, and chord $\Delta\alpha \in [-0.925, -0.874]$ over $k_\perp d_e \in [1, 4]$ across exponential/Gaussian/Lorentzian kernels and $c_v \in [0.5, 2.0]$.

#### 3.3 Multi-Component Core–Halo Generalization & Non-Asymptotic Closure Spread
For an isotropic multi-Maxwellian core–halo equilibrium $F_{0e} = \sum_a f_a F_{0a}$ ($\sum_a f_a = \sum_a f_a\theta_a = 1$, $\alpha_a = \frac{1}{2}k^2\theta_a$), Closures 1 and 2 (verified to $1.52\times 10^{-14}$ field residual and $3.77\times 10^{-15}$ free-energy identity) generalize via $\Gamma_0^{(0)} = \sum_a (f_a/\theta_a)\Gamma_0(\alpha_a)$, $\Gamma_1^{(1)} = \sum_a f_a\Gamma_1(\alpha_a)$, $\Gamma_2^{(2)} = 2\sum_a f_a\theta_a\Gamma_1(\alpha_a)$, $\Gamma_0^{(1)} = \sum_a f_a\Gamma_0(\alpha_a)$, $s_{\mathrm{eff}} = Z/\tau + \sum_a f_a/\theta_a$, giving $R_{B/n}^{(W)}(k) \sim (1 + \frac{\tau}{Z}\sum_a f_a/\theta_a)^2\beta_e^2\frac{\sum_a f_a\theta_a^{-1/2}}{\sum_a f_a\theta_a^{-3/2}}k^{-2}$ and $C_\parallel^{(W)} \to 1$.

Over the non-asymptotic PSP $\mathrm{SNR}_B = 50$ fit window $k_\perp\rho_e \in [0.63, 2.0]$ ($\beta_e = 0.40$):
- Closures 1–3 diverge by up to **$1.994\times$** in absolute $R_{B/n}(k)$ (peak at $k_\perp\rho_e = 1.50$; **$2.277\times$** across all seven kernel/width variants; **$1.661\times$** in normalized $R(k)/R(k_{d_e})$).
- Closures 2 and 3 have slightly *positive* local slopes (`+0.134`, `+0.033`) at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.632$), confirming extrapolation outside their formal $k_\perp\rho_e \gg 1$ regime.
- Over $k_\perp d_e \in [1, 4]$ ($k_\perp\rho_e \in [0.63, 2.53]$), the noise-free chord $\Delta\alpha$ spans $-0.807$ to $-1.210$ across Closures 1–3 ($-0.618$ to $-1.127$ with a $5\text{--}10\%$ halo), while the **unmagnetized adiabatic-ion linear KAW** has chord $\Delta\alpha = \mathbf{-0.856}$, directly inside the closure envelope.

---

### 4. Observational Degeneracy at PSP $\mathrm{SNR}_B = 50$ & Degeneracy-Breaking Predictions

#### 4.1 Direct Degeneracy Test in Mondal et al.'s (`arXiv:2509.17061`) Noise-Floor Pipeline
Modeling PSP's DFB ADC flat noise ($N_n = \mathrm{SNR}_n^{-1}$) and SCM noise floor $N_{\mathrm{SCM}}(f) \propto (f/280\,\mathrm{Hz})^{-2} + 1 + (f/3500\,\mathrm{Hz})^2$ normalized to $\mathrm{SNR}_B^{-1}$ at $f_b = f_{d_e} = 100\,\mathrm{Hz}$, and fitting $P_{\mathrm{sig}}(f) + N_0(f)$ over $f_b \le f \le f_{\mathrm{SNR}=2.5}$, reproduces Mondal et al.'s Fig. 5 benchmark (`-3.11` vs. `-3.09` for $n$ at $\mathrm{SNR}_n = 500, s = 0.2$; `-4.67` vs. `-4.72` for $B$ at $\mathrm{SNR}_B = 50, s = 0.2$). Evaluating $P_B(f) = P_n(f)[R_{B/n}(k_\perp\rho_e)/R_{B/n}(k_\perp\rho_e|_{f_b})]$ across all ion models and EEC closures yields:
- **Fitted $\alpha_{2,B}$ at $\mathrm{SNR}_B = 50$ (observed: $-3.78 \pm 0.04$):**
  - **Linear KAW (unmagnetized adiabatic-ion):** **$-3.81$** at $\beta_e = 0.40$ ($k_\perp\rho_e \in [0.63, 1.97]$; 2-component $\theta = 90^\circ$: $-3.90$), **$-3.79$** at $\beta_e = 0.33$ ($k_\perp\rho_e \in [0.57, 1.81]$; 2-component: $-3.86$), and **$-3.78$** for 95/5 core–halo ($k_\perp\rho_e < 2.00$).
  - **Linear KAW (unmagnetized kinetic-ion VM at solar-wind $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$):** **$-3.84, -3.89$** at $\beta_e = 0.40$ ($k_\perp\rho_e < 1.95, 1.91$) and **$-3.81, -3.86$** at $\beta_e = 0.33$ ($k_\perp\rho_e < 1.79, 1.76$).
  - **Linear KAW (exact two-species magnetized GK, $\omega \ll \Omega_i$):** **$-3.79$** at $\beta_e = 0.33$ ($k_\perp\rho_e < 1.80$, stopping below the $k_\perp\rho_e \approx 1.92$ Stokes bend), whereas at $\beta_e = 0.40$ the $k_\perp\rho_e \approx 2\text{--}3$ ion-Stokes $R_{B/n}$ bump extends the window to $k_\perp\rho_e = 3.36$ and flattens the fit to **$-2.40$**.
  - **Conditional EEC closures:** **$-4.01$** (Gibbs; $-3.95/-3.92$ with $5\text{--}10\%$ halo), **$-3.73$** ($g_e$-wn; $-3.65/-3.59$ with halo), **$-3.70$** ($g_e$-pm) at $\beta_e = 0.40$, and **$-3.96, -3.67, -3.61$** at $\beta_e = 0.33$.
  - **Fluid cold-electron iKAW ($-11/3$):** **$-3.38$** at $\beta_e = 0.40$ (reaching only $-3.49$ at $\mathrm{SNR}_B = 500$).
- **Mondal et al. Fig. 4(c) normalized $|\delta\hat{n}^2/\delta\hat{b}^2|$ at $f/f_{d_e} = [1.0, 1.74, 2.0, 3.0, 4.0]$ ($\beta_e = 0.33, \mathrm{SNR}_B = 50$):**
  - Observed mean: `[1.00, ~1.18, ~1.28, ~1.75, ~2.25]` ($\pm 1\sigma$ at $4.0$: `[1.8, 3.0]`).
  - **Linear KAW (unmagnetized adiabatic-ion, noisy):** **`[1.00, 1.33, 1.44, 1.82, 1.91]`** (2-component: `2.04`).
  - **Linear KAW (unmagnetized kinetic-ion VM, $10^{-3}, 3\times 10^{-3}$, noisy):** **`[1.00, 1.34, 1.47, 1.87, 1.95]`** and **`[1.00, 1.38, 1.52, 1.97, 2.04]`**.
  - **Linear KAW (exact two-species magnetized GK, noisy):** `[1.00, 1.33, 1.45, 1.84, 0.99]` (matching through $f/f_{d_e} = 3$ before the $k_\perp\rho_e \approx 2.3$ ion-Stokes density dip).
  - **Conditional EEC closures (noisy):** Gibbs `[1.00, 1.44, 1.60, 2.19, 2.32]`; $g_e$-wn `[1.00, 1.06, 1.13, 1.50, 1.78]`; $g_e$-pm `[1.00, 1.05, 1.09, 1.42, 1.82]` (2-component: `1.79`).
  - Fluid iKAW ($-11/3$, noisy): `[1.00, 1.13, 1.16, 1.24, 1.24]`.

Thus, in the solar-wind-relevant unmagnetized-ion regime, **linear-KAW polarization and the conditional finite-$k_\perp\rho_e$ EEC closures are completely degenerate in both $\alpha_{2,B}$ and Fig. 4(c) at $\mathrm{SNR}_B = 50$.**

#### 4.2 Quantitative Degeneracy-Breaking Predictions for Future High-SNR Measurements
1. **3-axis magnetic compressibility $C_\parallel(k_\perp\rho_e)$ under isotropic 3-axis noise:**
   Modeling isotropic 3-axis magnetometer noise ($N_\parallel = N_B/3, N_\perp = 2N_B/3$, pure-noise limit $C_\parallel^{\mathrm{noise}} = 0.500$),
   $$
   C_\parallel^{\mathrm{meas}}(k) = \frac{P_{B_\parallel}(k) + N_B(k)/3}{P_{B_\perp}(k) + 2 N_B(k)/3},
   \tag{20}
   $$
   separates linear KAW polarization cleanly *below* $0.500$ from all conditional EEC closures *above* $0.500$ in **both** ion regimes ($\beta_e = 0.40$):
   - At $k_\perp\rho_e = 2.0$ ($f/f_{d_e} = 3.16$), by **$\mathrm{SNR}_B(f_{d_e}) = 200$**: `0.083` (unmag ad-ion KAW) and `0.073` (exact 2sp GK) vs. **`1.104`–`2.673`** (conditional EEC closures).
   - At $k_\perp\rho_e = 3.0$ ($f/f_{d_e} = 4.74$), by **$\mathrm{SNR}_B(f_{d_e}) = 500\text{--}1000$**: `0.075`/`0.047` (unmag ad-ion KAW) and `0.013`/`0.010` (exact 2sp GK) vs. **`0.884`–`1.710`** / **`0.963`–`1.973`** (conditional EEC closures).
   - Combining 3-axis $C_\parallel$ with $|\delta\hat{n}^2/\delta\hat{b}^2|$ and scale-dependent kurtosis also separates $J_\parallel$ current sheets ($C_\parallel \ll 1$, high kurtosis) and cold-electron fluid iKAWs ($C_\parallel \to 1$, no $B/n$ steepening).
2. **High-SNR asymptotic magnetic slope over $k_\perp\rho_e \ge 3$:**
   Restricting spectral fits to $k_\perp\rho_e \ge 3$ under an ideal flat high-frequency noise floor above $2.8\,f_{d_e}$ (within the near-Sun collisionless quasineutral window $k_\perp\rho_e < \sqrt{2\beta_e}\,c/v_{\mathrm{th},e} \approx 89.4$ at $T_e \sim 25\,\mathrm{eV}, \beta_e = 0.4$):
   - **Conditional EEC closures converge together:** The closure spread collapses from $0.40$ (at $\mathrm{SNR}_B = 50$) to **$0.04$** at $\mathrm{SNR}_B(f_{d_e}) = 3\times 10^5$, giving $\alpha_B = \mathbf{-5.12}$ (Gibbs), $\mathbf{-5.09}$ ($g_e$-wn), and $\mathbf{-5.13}$ ($g_e$-pm)—within $5\%$ of $-16/3 = -5.33$ ($\le -5.07$, $k_\perp\rho_e \in [3, 10.7\text{--}12.1]$), vs. only $-4.25$ to $-4.39$ at $\mathrm{SNR}_B = 10^3$.
   - **Unmagnetized-ion linear KAW polarization stays shallower:** Retaining its $\ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ factor, unmagnetized adiabatic-ion KAW reaches only **$-4.83$** at $3\times 10^5$ and **$-4.88$** at $10^6$ (unmagnetized kinetic-ion VM at $k_\parallel/k_\perp = 10^{-3}, 3\times 10^{-3}$: **$-4.85, -4.88$** at $3\times 10^5$ and **$-4.91, -4.95$** at $10^6$).
   - **Exact two-species magnetized GK linear KAW is steeper over $k_\perp\rho_e \ge 3$:** Plunging down from its $k_\perp\rho_e \approx 3$ ion-Stokes density minimum (`R_Bn = 1.272`) toward $1.12/k^2$, it yields **$-6.62$** at $3\times 10^5$ and **$-6.49$** at $10^6$ (or **$-5.98, -5.94$** over $k_\perp\rho_e \ge 5$, approaching $-16/3$ from below at $k_\perp\rho_e \gg 10$). Fluid iKAW ($-11/3$) remains near $-3.58$.
3. **Cross-coherence $\gamma^2(\delta n_e, \delta B_\parallel)$ and Taylor's hypothesis:**
   Under all three incoherent entropy-cascade closures, $\gamma^2(\delta n_e, \delta B_\parallel)$ drops as $(k_\perp\rho_e)^{-2}$ (`0.501`–`0.809` at $k_\perp d_e = 1$, `0.169`–`0.232` at $k_\perp\rho_e = 2$, `0.065`–`0.085` at $k_\perp\rho_e = 3$, `0.022`–`0.036` at $k_\perp\rho_e = 5$) versus $\gamma^2 = 1$ for a single coherent linear eigenmode (with the caveat that nonlinear broadening also lowers coherence in strong driven wave turbulence). Under $E_n \propto k_\perp^{-10/3}$ ($\delta n_k/n_0 \propto (k_\perp\rho_e)^{-7/6}$), the electron-entropy-cascade Taylor-hypothesis ratio $\omega_{\mathrm{nl}}/(k_\perp V_{\mathrm{rl}}) = (v_{\mathrm{th},e}/V_{\mathrm{rl}})(k_\perp\rho_e)^{1/2}(\delta n_k/n_0) \propto (k_\perp\rho_e)^{-2/3}$ improves monotonically from $0.0655$ at $k_\perp\rho_e = 1$ to $0.0315, 0.0141, 0.0068$ at $k_\perp\rho_e = 3, 10, 30$ (for $V_{\mathrm{rl}}/v_{\mathrm{th},e} = 0.10, (\delta n/n)_{\rho_i=1} = 0.15$).

## Verification

`verify.py` (Python 3 with stdlib, `numpy`, and `scipy` only; no network; deterministic; runtime `36.62 s` on a single CPU core under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error`; exit code `0`) reproduces and asserts every algebraic identity, exact two-species magnetized kinetic-ion GK root, unmagnetized adiabatic-ion GK root, unmagnetized kinetic-ion Stix Vlasov–Maxwell validity check, full magnetized Stix Vlasov–Maxwell benchmark (retaining all ion cyclotron harmonics), Argument-Principle zero count, conditional closure spread, explicit $\mathrm{SNR}_B = 50$ degeneracy test, high-SNR convergence threshold, 3-axis noisy $C_\parallel$ separation, cross-coherence collapse, non-Maxwellian VDF audit in both ion regimes, and Taylor-hypothesis scaling:

```text
================================================================================
VERIFICATION SUITE FOR PC-000756 (REVISION ROUND 2)
================================================================================

[1] Algebraic Gyrokinetic Field-Inversion, Gibbs, Cross-Coherence, & 2-Species Matrix Identities
  Howes (2006) Eq.(28) == A*tau*xi_e^2*det(M_2sp) rel err: 1.88e-16  [PASS]
  Closed-form Gibbs W_eff^-1 matrix error: 1.11e-16; dn-dB_par coherence error: 3.33e-16  [PASS]
  Asymptotic k=50: Gibbs k^2*R=0.63645, g-wn k^2*R=0.63286 (limit=0.64000); C_par=1.00020 (limit=1.0)  [PASS]
  Hankel identity error: 1.14e-11; canonical g_e field-eq residual: 1.55e-14; W identity err: 9.10e-15  [PASS]
  Sub-ion KAW (beta_e=0.4, tau=1): R_Bn=0.7200 (1/R=1.3889), C_par=0.2857  [PASS]

[2] Linear Collisionless Gyrokinetic Dispersion: Exact 2-Species Kinetic Ions vs. Unmagnetized Adiabatic Ions
  Omitted magnetized-ion factor at adiabatic k_re=3 root: xi_i=39.7520-49.4606i, Re(-xi_i^2)=866.13, |exp(-xi_i^2)|=10^376.15  [PASS]
  PSP (beta_e=0.4, tau=1) KAW branch comparison (max |det|: ad=1.4e-14, 2sp=1.2e-11):
        k_re |  2sp -g/w  2sp R_Bn 2sp C_par |  ad -g/w   ad R_Bn  ad C_par
        de=1 |  0.480402   0.54228   0.23213 |  0.48250   0.53394   0.23114
         1.0 |  0.661448   0.41639   0.17484 |  0.66345   0.41204   0.17442
        1.75 |  0.946444   0.25566   0.07443 |  0.94794   0.25401   0.07432
        1.90 |  0.993267   0.23334   0.06015 |  0.99468   0.23194   0.06007
         2.0 |  0.999243   0.27525   0.04803 |  1.02388   0.21861   0.05201
         2.5 |  0.999842   0.79174   0.01540 |  1.14813   0.16563   0.02643
         3.0 |  1.000021   1.27231   0.00621 |  1.24423   0.12925   0.01550
         5.0 |  1.000311   0.16509   0.00063 |  1.49778   0.05966   0.00424
        10.0 |  1.000585   0.01929   0.00004 |  1.83755   0.01874   0.00085
       100.0 |  1.001343   0.00012   0.00000 |  3.03745   0.00030   0.00001
      1000.0 |  1.002065   0.00000   0.00000 |  4.32249   0.00000   0.00000
    Crossing -g/w = 1.000: unmagnetized adiabatic-ion at k_re = 1.918; exact 2-species magnetized GK at k_re = 2.922 (pinned near 1.000 for k_re >= 1.92)
    Below Stokes bend: max rel diff in [0.6, 1.75] = 3.59e-03; at k_re=1.90 = 7.30e-04  [PASS]
    Large-k asymptotics: adiabatic A(xi_e)=0 @k=100 err=8.92e-03; 2sp Stokes-line @k=100,1000 err=(5.1e-06,2.6e-06); 2sp k^2*R(1000)=1.1253 (pred 1.1199)  [PASS]
  Argument-Principle (2-species kinetic ions): N(<0.3; k=0.3,de=1)=(1.00,-0.00), N(<0.5; k=1,3,10)=(0.00,-0.00,0.00), N(<0.7; k=1.5,5)=(-0.00,-0.00)  [PASS]
  Argument-Principle (unmag adiabatic ions): N(<0.3; k=0.3,de=1)=(1.00,-0.00), N(<0.5; k=1,3,10)=(0.00,0.00,-0.00), N(<0.7; k=1.5,5)=(0.00,0.00)  [PASS]

  (beta_e, tau) Phase Diagram & Howes (2008) Free-KAW Flux Survival [2-species kinetic vs. adiabatic]:
    PSP mean (Mondal+25)  (b=0.40,t= 1.0) xi_AMGM=0.458 | 2sp: -g/w=(0.480,0.661,1.000) S[C=2]=(4.57e-02,8.98e-04) | ad: -g/w(3)=1.244 S[C=2](3)=6.93e-04
    PSP Fig 4c mean       (b=0.33,t= 1.0) xi_AMGM=0.476 | 2sp: -g/w=(0.459,0.672,1.000) S[C=2]=(4.13e-02,7.94e-04) | ad: -g/w(3)=1.245 S[C=2](3)=6.05e-04
    PSP low-beta_e        (b=0.20,t= 1.0) xi_AMGM=0.518 | 2sp: -g/w=(0.416,0.691,1.000) S[C=2]=(3.02e-02,5.63e-04) | ad: -g/w(3)=1.245 S[C=2](3)=4.20e-04
    PSP high-beta_e       (b=0.60,t= 1.0) xi_AMGM=0.419 | 2sp: -g/w=(0.531,0.635,1.000) S[C=2]=(5.37e-02,1.13e-03) | ad: -g/w(3)=1.237 S[C=2](3)=9.07e-04
    1 AU solar wind       (b=1.00,t= 1.0) xi_AMGM=0.366 | 2sp: -g/w=(0.601,0.601,1.000) S[C=2]=(5.79e-02,1.37e-03) | ad: -g/w(3)=1.215 S[C=2](3)=1.21e-03
    Low-b, tau=1          (b=0.05,t= 1.0) xi_AMGM=0.604 | 2sp: -g/w=(0.356,0.682,1.000) S[C=2]=(1.11e-02,2.16e-04) | ad: -g/w(3)=1.237 S[C=2](3)=1.54e-04
    Very low-b, tau=1     (b=0.01,t= 1.0) xi_AMGM=0.659 | 2sp: -g/w=(0.329,0.657,1.000) S[C=2]=(4.07e-03,8.24e-05) | ad: -g/w(3)=1.234 S[C=2](3)=5.23e-05
    Corona (low-b,hi-tau) (b=0.02,t= 5.0) xi_AMGM=1.267 | 2sp: -g/w=(0.153,0.384,0.989) S[C=2]=(1.05e-01,5.23e-03) | ad: -g/w(3)=0.990 S[C=2](3)=4.94e-03
    Magnetosheath (CB17)  (b=0.04,t=10.0) xi_AMGM=1.449 | 2sp: -g/w=(0.105,0.340,0.949) S[C=2]=(2.00e-01,1.20e-02) | ad: -g/w(3)=0.949 S[C=2](3)=1.17e-02
  PSP fiducial C=6 survival: 2sp=(9.57e-05, 7.23e-10); ad=(8.70e-05, 3.32e-10)  [PASS]

[3] Full Stix Vlasov-Maxwell Benchmarks (Magnetized vs. Unmagnetized Ions) & Mode Audit
  [3A] Full MAGNETIZED Stix VM (all ion harmonics) vs 2-species GK at theta=89.999 deg (w<<Omi): k_re=(1,2,3) rel_diff=(2.19e-05, 5.15e-07, 1.75e-07)  [PASS]
  [3B] Unmagnetized Adiabatic-Ion Validity Window vs Unmagnetized Kinetic-Ion Stix VM:
    k_re=1.0 (|xi_ad|=1.005): 5.42e-04 << k_par/k_perp << 2.32e-02
    k_re=2.0 (|xi_ad|=1.340): 2.03e-04 << k_par/k_perp << 1.74e-02
    k_re=3.0 (|xi_ad|=1.481): 1.23e-04 << k_par/k_perp << 1.58e-02
    k_par/k_perp=3.0e-04: max rel_err(xi vs ad, k in [0.63,10])=0.35%; at k_re=3: |w|/Omi= 2.45, |zeta_i|=0.019, -g/w=1.2499, C_par=0.0153
    k_par/k_perp=1.0e-03: max rel_err(xi vs ad, k in [0.63,10])=1.12%; at k_re=3: |w|/Omi= 8.22, |zeta_i|=0.064, -g/w=1.2627, C_par=0.0150
    k_par/k_perp=3.0e-03: max rel_err(xi vs ad, k in [0.63,10])=3.46%; at k_re=3: |w|/Omi=25.09, |zeta_i|=0.195, -g/w=1.3025, C_par=0.0140
    k_par/k_perp=5.0e-03: max rel_err(xi vs ad, k in [0.63,10])=6.37%; at k_re=3: |w|/Omi=42.65, |zeta_i|=0.332, -g/w=1.3490, C_par=0.0129
    Formal unmag-ion VM -> ad-GK at k_re=1 (89.9,89.99,89.999 deg): (1.96e-02, 1.95e-03, 2.05e-04); uniform-B0 gyro-echo threshold k_par/k_perp=0.245  [PASS]
  [3C] Whistler min(-g/w) at k*rho_e=1.0: 0.301 (theta=87 deg), (dn/dB)^2_n=0.0590
  [3C] Whistler min(-g/w) at k*rho_e=1.5: 0.505 (theta=87 deg), (dn/dB)^2_n=0.0547
  [3C] Whistler min(-g/w) at k*rho_e=2.0: 0.658 (theta=80 deg), (dn/dB)^2_n=0.0004
  [3C] Whistler min(-g/w) at k*rho_e=2.5: 0.800 (theta=85 deg), (dn/dB)^2_n=0.0417
  [3C] Electron Bernstein (n=1, k_re=1.0): w/Omega_e=1.7093, (dn/dB)^2_n=2.93e-07, w/(k_perp V_rl)~17.1
  [3C] Electron Bernstein (n=1, k_re=2.0): w/Omega_e=1.3900, (dn/dB)^2_n=1.83e-06, w/(k_perp V_rl)~6.9
  [3C] Electron Bernstein (n=1, k_re=3.0): w/Omega_e=1.2362, (dn/dB)^2_n=3.50e-04, w/(k_perp V_rl)~4.1
  [3C] Oblique lower-hybrid/IA (k_re=2.0, k_par/k_perp=0.02): w/Omega_e=0.0745-0.0198i, -g/w=0.266, (dn/dB)^2_n=102.8 (electrostatic)  [PASS]
  [3C] Oblique lower-hybrid/IA (k_re=3.0, k_par/k_perp=0.02): w/Omega_e=0.1071-0.0342i, -g/w=0.320, (dn/dB)^2_n=607.6 (electrostatic)  [PASS]

[4] Conditional Finite-(k_perp rho_e) EEC Closures & Closure-Spread Audit
  k_rhoe  k_de |  da(G)  C(G) | da(gw) C(gw) | da(gp) C(gp) |  da(ad)  C(ad) |  C(2sp) | max/min R
   0.632  1.00 | -0.560  0.62 |  0.134  1.15 |  0.033  2.24 |  -0.450 0.2311 | 0.23211 |    1.994x
   1.000  1.58 | -0.853  0.91 | -0.373  1.14 | -0.287  2.54 |  -0.675 0.1744 | 0.17482 |    1.906x
   1.500  2.37 | -1.354  1.21 | -1.030  1.29 | -1.006  3.35 |  -0.940 0.1035 | 0.10367 |    1.994x
   2.000  3.16 | -1.851  1.23 | -1.617  1.26 | -2.045  3.21 |  -1.172 0.0520 | 0.04804 |    1.879x
   3.000  4.74 | -1.980  1.08 | -1.852  1.09 | -1.991  2.38 |  -1.407 0.0155 | 0.00621 |    1.618x
   5.000  7.91 | -1.959  1.02 | -1.893  1.02 | -1.951  2.14 |  -1.600 0.0042 | 0.00063 |    1.552x
  10.000 15.81 | -1.975  1.01 | -1.946  1.01 | -1.964  2.04 |  -1.724 0.0009 | 0.00004 |    1.515x
  25.000 39.53 | -1.989  1.00 | -1.978  1.00 | -1.982  2.01 |  -1.789 0.0001 | 0.00000 |    1.503x
  Closure spread over SNR=50 window k_re in [0.63, 2.00]: abs R_B/n max/min = 1.994x (3 closures, peak at k=1.50), 2.277x (7 variants); normalized R/R(k_de) max/min = 1.661x  [PASS]
  Noise-free C_par separation at k_re=3.0 (EEC / linear KAW): vs ad-ion (Gibbs=69.9x, pm=153.6x); vs 2sp-GK (Gibbs=174.4x, pm=383.1x)  [PASS]
  Canonical-g_e r_par sensitivity: r_par=0.25->C_par(3)=2.180, r_par=0.50->C_par(3)=1.090, r_par=1.00->C_par(3)=0.545
  Noise-free chord Delta_alpha over k_de in [1, 4] (k_re in [0.63, 2.53]):
    Linear KAW (unmag ad-ion)=-0.856 | Gibbs=-1.210, g-wn=-0.807, g-pm(5 variants)=[-0.889, -0.898, -0.874, -0.925, -0.905]  [PASS]
  Squared cross-coherence gamma^2(dn_e, dB_par) (coherent linear KAW = 1.000):
    k_re= 0.63: Gibbs=0.501, g-wn=0.583, g-pm=0.809
    k_re= 1.00: Gibbs=0.422, g-wn=0.486, g-pm=0.689
    k_re= 2.00: Gibbs=0.169, g-wn=0.189, g-pm=0.232
    k_re= 3.00: Gibbs=0.065, g-wn=0.071, g-pm=0.085
    k_re= 5.00: Gibbs=0.022, g-wn=0.023, g-pm=0.036

[5] PSP SNR=50 Observational Degeneracy Test & Degeneracy-Breaking Predictions
  Mondal Fig. 5 benchmark: n(SNR=500,s=0.2)=-3.11 (pub: -3.09), B(SNR=50,s=0.2)=-4.67 (pub: -4.72)  [PASS]
  Unmag kinetic-ion VM (k_par/k_perp=1e-3): k_cross(-g/w=1)=1.859, surv[C=2](re=1,3)=(4.12e-02,5.95e-04)
  Unmag kinetic-ion VM (k_par/k_perp=3e-3): k_cross(-g/w=1)=1.737, surv[C=2](re=1,3)=(3.54e-02,4.34e-04)
  Fitted alpha_2,B at beta_e=0.40 (f_rhoe/f_de=1.58), PSP noise (observed: -3.78 +- 0.04):
    Lin KAW (unmag ad-ion)   : SNR=10->-3.45, SNR=50->-3.81 (k_re in [0.63,1.97]), SNR=500->-4.16 (k_re<3.48)
    Lin KAW (ad-ion, 2c 90d) : SNR=10->-3.51, SNR=50->-3.90 (k_re in [0.63,1.91]), SNR=500->-4.25 (k_re<3.36)
    Lin KAW (unmag VM 1e-3)  : SNR=10->-3.47, SNR=50->-3.84 (k_re in [0.63,1.95]), SNR=500->-4.19 (k_re<3.44)
    Lin KAW (unmag VM 3e-3)  : SNR=10->-3.51, SNR=50->-3.89 (k_re in [0.63,1.91]), SNR=500->-4.25 (k_re<3.36)
    Lin KAW (2sp mag GK)     : SNR=10->-3.45, SNR=50->-2.40 (k_re in [0.63,3.36]), SNR=500->-2.95 (k_re<4.55)
    Gibbs W_eff^-1 [cond.]   : SNR=10->-3.56, SNR=50->-4.01 (k_re in [0.63,1.83]), SNR=500->-4.52 (k_re<3.03)
    g_e white-noise [cond.]  : SNR=10->-3.19, SNR=50->-3.73 (k_re in [0.63,2.07]), SNR=500->-4.31 (k_re<3.43)
    g_e phase-mixed [cond.]  : SNR=10->-3.15, SNR=50->-3.70 (k_re in [0.63,2.05]), SNR=500->-4.41 (k_re<3.30)
    Fluid iKAW (-11/3)       : SNR=10->-3.18, SNR=50->-3.38 (k_re in [0.63,2.39]), SNR=500->-3.49 (k_re<4.82)
  Fitted alpha_2,B at beta_e=0.33 (f_rhoe/f_de=1.74), PSP noise (observed: -3.78 +- 0.04):
    Lin KAW (unmag ad-ion)   : SNR=10->-3.43, SNR=50->-3.79 (k_re in [0.57,1.81]), SNR=500->-4.14 (k_re<3.19)
    Lin KAW (ad-ion, 2c 90d) : SNR=10->-3.47, SNR=50->-3.86 (k_re in [0.57,1.76]), SNR=500->-4.23 (k_re<3.08)
    Lin KAW (unmag VM 1e-3)  : SNR=10->-3.45, SNR=50->-3.81 (k_re in [0.57,1.79]), SNR=500->-4.17 (k_re<3.15)
    Lin KAW (unmag VM 3e-3)  : SNR=10->-3.49, SNR=50->-3.86 (k_re in [0.57,1.76]), SNR=500->-4.23 (k_re<3.08)
    Lin KAW (2sp mag GK)     : SNR=10->-3.44, SNR=50->-3.79 (k_re in [0.57,1.80]), SNR=500->-2.81 (k_re<4.40)
    Gibbs W_eff^-1 [cond.]   : SNR=10->-3.55, SNR=50->-3.96 (k_re in [0.57,1.69]), SNR=500->-4.46 (k_re<2.81)
    g_e white-noise [cond.]  : SNR=10->-3.17, SNR=50->-3.67 (k_re in [0.57,1.92]), SNR=500->-4.24 (k_re<3.18)
    g_e phase-mixed [cond.]  : SNR=10->-3.12, SNR=50->-3.61 (k_re in [0.57,1.94]), SNR=500->-4.31 (k_re<3.10)

  Mondal Fig. 4(c) normalized |dn^2/dB^2| at f/f_de = [1.0, 1.74, 2.0, 3.0, 4.0] (beta_e=0.33):
    Observed mean (Fig. 4c):        [1.00, ~1.18, ~1.28, ~1.75, ~2.25]  (+-1sig at 4.0: [1.8, 3.0])
    Premature -16/3 (clean)         : [1.0, 2.35, 3.07, 6.87, 12.13]
    Lin KAW (unmag ad-ion, SNR50)   : [1.0, 1.33, 1.44, 1.82, 1.91]
    Lin KAW (ad-ion 2c 90d, SNR50)  : [1.0, 1.36, 1.5, 1.96, 2.04]
    Lin KAW (unmag VM 1e-3, SNR50)  : [1.0, 1.34, 1.47, 1.87, 1.95]
    Lin KAW (unmag VM 3e-3, SNR50)  : [1.0, 1.38, 1.52, 1.97, 2.04]
    Lin KAW (2sp mag GK, SNR50)     : [1.0, 1.33, 1.45, 1.84, 0.99]
    Fluid iKAW -11/3 (noisy SNR50)  : [1.0, 1.13, 1.16, 1.24, 1.24]
    Gibbs W_eff^-1 (noisy SNR50)    : [1.0, 1.44, 1.6, 2.19, 2.32]
    g_e white-noise (noisy SNR50)   : [1.0, 1.06, 1.13, 1.5, 1.78]
    g_e phase-mixed (noisy SNR50)   : [1.0, 1.05, 1.09, 1.42, 1.82]
    g_e phase-mixed (2c th=90)      : [1.0, 1.03, 1.06, 1.35, 1.79]

  Degeneracy-Breaking Prediction 1: High-SNR fit over k_perp*rho_e >= 3.0 (beta_e=0.4, flat high-f floor):
    Lin KAW (unmag ad-ion)   : 1e3->-4.05, 1e4->-4.54, 1e5->-4.77(k<10.6), 3e5->-4.83(k<13.2), 1e6->-4.88(k<16.7)
    Lin KAW (unmag VM 1e-3)  : 1e3->-4.06, 1e4->-4.56, 1e5->-4.78(k<10.4), 3e5->-4.85(k<12.9), 1e6->-4.91(k<16.3)
    Lin KAW (unmag VM 3e-3)  : 1e3->-4.07, 1e4->-4.59, 1e5->-4.82(k<10.1), 3e5->-4.88(k<12.5), 1e6->-4.95(k<15.7)
    Lin KAW (2sp mag GK)     : 1e3->-7.11, 1e4->-7.04, 1e5->-6.75(k<10.5), 3e5->-6.62(k<12.7), 1e6->-6.49(k<15.7)
    Gibbs W_eff^-1           : 1e3->-4.25, 1e4->-4.83, 1e5->-5.06(k<8.7), 3e5->-5.12(k<10.7), 1e6->-5.16(k<13.4)
    g_e white-noise          : 1e3->-4.36, 1e4->-4.83, 1e5->-5.03(k<9.8), 3e5->-5.09(k<12.1), 1e6->-5.13(k<15.3)
    g_e phase-mixed          : 1e3->-4.39, 1e4->-4.88, 1e5->-5.07(k<9.4), 3e5->-5.13(k<11.6), 1e6->-5.16(k<14.6)
    2sp GK (k_re>=5)         : 3e5->-5.98, 1e6->-5.94 | Fluid iKAW 3e5->-3.58 | EEC spread at 3e5 = 0.04  [PASS]

  Degeneracy-Breaking Prediction 2: 3-axis Noisy C_par (isotropic noise limit = 0.500, beta_e=0.40):
    At k_perp*rho_e = 2.0 (f/f_de = 3.16):
      Lin KAW (ad-ion) : clean=0.0520, SNR50=0.153, SNR200=0.083, SNR500=0.065, SNR1000=0.058, SNR3000=0.054
      Lin KAW (2sp GK) : clean=0.0480, SNR50=0.134, SNR200=0.073, SNR500=0.058, SNR1000=0.053, SNR3000=0.050
      Gibbs W_eff^-1   : clean=1.2333, SNR50=0.894, SNR200=1.104, SNR500=1.175, SNR1000=1.203, SNR3000=1.223
      g_e white-noise  : clean=1.2633, SNR50=1.001, SNR200=1.175, SNR500=1.225, SNR1000=1.244, SNR3000=1.257
      g_e phase-mixed  : clean=3.2105, SNR50=1.863, SNR200=2.673, SNR500=2.967, SNR1000=3.083, SNR3000=3.167
    At k_perp*rho_e = 3.0 (f/f_de = 4.74):
      Lin KAW (ad-ion) : clean=0.0155, SNR50=0.298, SNR200=0.141, SNR500=0.075, SNR1000=0.047, SNR3000=0.027
      Lin KAW (2sp GK) : clean=0.0062, SNR50=0.068, SNR200=0.023, SNR500=0.013, SNR1000=0.010, SNR3000=0.007
      Gibbs W_eff^-1   : clean=1.0832, SNR50=0.594, SNR200=0.753, SNR500=0.884, SNR1000=0.963, SNR3000=1.037
      g_e white-noise  : clean=1.0901, SNR50=0.651, SNR200=0.841, SNR500=0.957, SNR1000=1.015, SNR3000=1.063
      g_e phase-mixed  : clean=2.3830, SNR50=0.787, SNR200=1.287, SNR500=1.710, SNR1000=1.973, SNR3000=2.223
    3-axis C_par cleanly separates opposite sides of 0.500 in BOTH ion regimes by SNR>=200 (k=2) / SNR>=500 (k=3)  [PASS]
  Physical quasineutrality cutoff (k_perp lambda_De = 1, T_e~25 eV, b_e=0.4): k_perp*rho_e = 89.4  [PASS]

[6] Non-Maxwellian Electron VDF Audit (Bi-Maxwellian, Core-Halo & Strahl; BOTH Ion Regimes)
  Stix bi-Maxwellian/drifting checks: firehose err=1.92e-04, electrostatic err=6.50e-11, Full MAGNETIZED VM vs 2sp-GK (15 pts, k=1,2,3)=6.23e-05  [PASS]
  All 10 near-Sun electron VDFs (fixed beta_e=0.4, tau=1) [2-species kinetic ions | unmag adiabatic ions]:
    Isotropic Maxwellian           : 2sp=(0.4804,0.6614,0.9992,1.0000) ad=(0.4825,0.6635,1.0239,1.2442) | N_2sp(<0.5;1,3)=(0.00,-0.00)
    Bi-Max A_e=0.70 (T_perp<T_par) : 2sp=(0.4706,0.6732,0.9996,1.0001) ad=(0.4722,0.6749,1.0797,1.3259) | N_2sp(<0.5;1,3)=(0.00,-0.00)
    Bi-Max A_e=1.40 (T_perp>T_par) : 2sp=(0.4850,0.6339,0.9512,0.9999) ad=(0.4877,0.6362,0.9526,1.1528) | N_2sp(<0.5;1,3)=(0.00,0.00)
    Core+Halo (95/5, Th/Tc=6)      : 2sp=(0.4429,0.6040,0.9327,0.9999) ad=(0.4451,0.6060,0.9341,1.1521) | N_2sp(<0.5;1,3)=(0.00,0.00)
    Core+Halo (90/10, Th/Tc=6)     : 2sp=(0.4159,0.5604,0.8620,0.9997) ad=(0.4182,0.5625,0.8633,1.0805) | N_2sp(<0.5;1,3)=(-0.00,-0.00)
    Core(A=.85)+Halo(A=1.15) 95/5  : 2sp=(0.4354,0.6004,0.9380,1.0000) ad=(0.4375,0.6023,0.9393,1.1670) | N_2sp(<0.5;1,3)=(-0.00,-0.00)
    Nominal 3% @ +2.5vtc (+k_par)  : 2sp=(0.4710,0.6338,0.9803,1.0001) ad=(0.4737,0.6361,0.9817,1.2244) | N_2sp(<0.5;1,3)=(-0.00,0.00)
    Nominal 3% @ +2.5vtc (-k_par)  : 2sp=(0.3908,0.5470,0.8475,0.9996) ad=(0.3926,0.5488,0.8487,1.0463) | N_2sp(<0.5;1,3)=(0.00,0.00)
    Strong  4% @ +3.5vtc (+k_par)  : 2sp=(0.5002,0.6691,0.9992,1.0002) ad=(0.5032,0.6717,1.0447,1.3147) | N_2sp(<0.5;1,3)=(1.00,-0.00)
    Strong  4% @ +3.5vtc (-k_par)  : 2sp=(0.3473,0.5065,0.7934,0.9763) ad=(0.3486,0.5081,0.7945,0.9771) | N_2sp(<0.5;1,3)=(-0.00,-0.00)
    Strong-strahl k=1 beam root (2sp kinetic ions): xi=6.1266-2.9708i (-g/w=0.4849), (dn/dB)^2_n=0.0221, C_par=0.0133  [PASS]
  Core+Halo 95/5 linear KAW (unmag ad-ion) SNR=50 check: alpha_2,B=-3.78 (k_re<2.00)  [PASS]
  Core+Halo GK field-eq residual: 1.52e-14; W_h-W_g err: 3.77e-15  [PASS]
  Conditional Core+Halo EEC susceptibility & Mondal SNR=50 slope (beta_e=0.40, tau=1):
    Single Maxwellian         : Gibbs(da=-1.210, a2B=-4.01, Cpar3=1.083, k2R50=0.6365 [asy=0.6400]) | g-wn(da=-0.807, a2B=-3.73, Cpar3=1.090)
    Core+Halo 95/5 (Th/Tc=6)  : Gibbs(da=-1.127, a2B=-3.95, Cpar3=1.116, k2R50=0.6251 [asy=0.6294]) | g-wn(da=-0.697, a2B=-3.65, Cpar3=1.127)
    Core+Halo 90/10 (Th/Tc=6) : Gibbs(da=-1.073, a2B=-3.92, Cpar3=1.150, k2R50=0.6194 [asy=0.6242]) | g-wn(da=-0.618, a2B=-3.59, Cpar3=1.168)

[7] Quantitative Taylor's Hypothesis Scaling Audit (EEC vs Whistler/Bernstein)
  EEC at k_perp*rho_e= 1.0: (dn/n)_k=6.55e-03, omega_nl/(k_perp V_rl)=0.0655 (scales as k^(-2/3))
  EEC at k_perp*rho_e= 3.0: (dn/n)_k=1.82e-03, omega_nl/(k_perp V_rl)=0.0315 (scales as k^(-2/3))
  EEC at k_perp*rho_e=10.0: (dn/n)_k=4.46e-04, omega_nl/(k_perp V_rl)=0.0141 (scales as k^(-2/3))
  EEC at k_perp*rho_e=30.0: (dn/n)_k=1.24e-04, omega_nl/(k_perp V_rl)=0.0068 (scales as k^(-2/3))
  Taylor's hypothesis improves monotonically deeper into EEC (vs Bernstein w/(kV)~4-17)  [PASS]

================================================================================
ALL ASSERTIONS PASSED in 36.62 s.
================================================================================
```

## Sources

- S. Mondal, C. H. K. Chen, and D. Manzini, *The Nature of Turbulence at Sub-Electron Scales in the Solar Wind*, `arXiv:2509.17061` (v1 2025, v2 2026), <https://arxiv.org/abs/2509.17061>
- C. H. K. Chen, S. Boldyrev, Q. Xia, and J. C. Perez, *The Nature of Subproton Scale Turbulence in the Solar Wind*, Phys. Rev. Lett. **110**, 225002 (2013), `arXiv:1305.2950`, DOI: `10.1103/PhysRevLett.110.225002`, <https://arxiv.org/abs/1305.2950>
- A. A. Schekochihin, S. C. Cowley, W. Dorland, G. W. Hammett, G. G. Howes, E. Quataert, and T. Tatsuno, *Astrophysical Gyrokinetics: Kinetic and Fluid Turbulent Cascades in Magnetized Weakly Collisional Plasmas*, ApJS **182**, 310 (2009), `arXiv:0704.0044`, DOI: `10.1088/0067-0049/182/1/310`, <https://arxiv.org/abs/0704.0044>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *Astrophysical Gyrokinetics: Basic Equations and Linear Theory*, ApJ **651**, 590 (2006), `arXiv:astro-ph/0511812`, DOI: `10.1086/506172`, <https://arxiv.org/abs/astro-ph/0511812>
- G. G. Howes, S. C. Cowley, W. Dorland, G. W. Hammett, E. Quataert, and A. A. Schekochihin, *A Model of Turbulence in Magnetized Plasmas: Implications for the Dissipation Range in the Solar Wind*, JGR **113**, A05103 (2008), `arXiv:0707.3147`, DOI: `10.1029/2007JA012665`, <https://arxiv.org/abs/0707.3147>
- G. G. Plunk, S. C. Cowley, A. A. Schekochihin, and T. Tatsuno, *Two-dimensional gyrokinetic turbulence*, J. Fluid Mech. **664**, 407 (2010), `arXiv:0904.0243`, DOI: `10.1017/S002211201000371X`, <https://arxiv.org/abs/0904.0243>
- E. Camporeale and D. Burgess, *The Dissipation of Solar Wind Turbulent Fluctuations at Electron Scales*, ApJ **730**, 114 (2011), `arXiv:1101.6032`, DOI: `10.1088/0004-637X/730/2/114`, <https://arxiv.org/abs/1101.6032>
- J. M. TenBarge and G. G. Howes, *Current Sheets and Collisionless Damping in Kinetic Plasma Turbulence*, ApJL **771**, L27 (2013), `arXiv:1304.2958`, DOI: `10.1088/2041-8205/771/2/L27`, <https://arxiv.org/abs/1304.2958>
- C. H. K. Chen and S. Boldyrev, *Nature of Kinetic Scale Turbulence in the Earth's Magnetosheath*, ApJ **842**, 122 (2017), `arXiv:1705.08558`, DOI: `10.3847/1538-4357/aa74e0`, <https://arxiv.org/abs/1705.08558>
- T. Passot, P. L. Sulem, and E. Tassi, *Electron-scale reduced fluid models with gyroviscous effects*, J. Plasma Phys. **83**, 715830402 (2017), `arXiv:1704.02576`, DOI: `10.1017/S0022377817000514`, <https://arxiv.org/abs/1704.02576>
- D. Grošelj, A. Mallet, N. F. Loureiro, and F. Jenko, *Fully Kinetic Simulation of 3D Kinetic Alfvén Turbulence*, Phys. Rev. Lett. **120**, 105101 (2018), `arXiv:1710.03581`, DOI: `10.1103/PhysRevLett.120.105101`, <https://arxiv.org/abs/1710.03581>
- T. Passot, P. L. Sulem, and E. Tassi, *Fluid and gyrofluid modeling of low-$\beta_e$ plasmas: phenomenology of kinetic Alfvén wave turbulence*, Phys. Plasmas **25**, 042107 (2018), `arXiv:1801.06120`, DOI: `10.1063/1.5022528`, <https://arxiv.org/abs/1801.06120>
- D. Grošelj, C. H. K. Chen, A. Mallet, R. Samtaney, K. Schneider, and F. Jenko, *Kinetic Turbulence in Astrophysical Plasmas: Waves and/or Structures?*, Phys. Rev. X **9**, 031037 (2019), `arXiv:1806.05741`, DOI: `10.1103/PhysRevX.9.031037`, <https://arxiv.org/abs/1806.05741>
- V. Roytershteyn, S. Boldyrev, G. L. Delzanno, C. H. K. Chen, D. Grošelj, and N. F. Loureiro, *Inertial Kinetic-Alfvén Turbulence*, ApJ **870**, 103 (2019), `arXiv:1810.12428`, <https://arxiv.org/abs/1810.12428>
- C. H. K. Chen, K. G. Klein, and G. G. Howes, *Evidence for Electron Landau Damping in Space Plasma Turbulence*, Nature Commun. **10**, 740 (2019), `arXiv:1902.05785`, DOI: `10.1038/s41467-019-08435-3`, <https://arxiv.org/abs/1902.05785>
- J. S. Halekas, P. L. Whittlesey, D. E. Larson, D. McGinnis, S. D. Bale, et al., *Electron heat flux in the near-Sun environment*, Astron. Astrophys. **650**, A15 (2021), `arXiv:2010.10302`, DOI: `10.1051/0004-6361/202039256`, <https://arxiv.org/abs/2010.10302>
- G. Arrò, F. Califano, and G. Lapenta, *Spectral properties and energy transfer at kinetic scales in collisionless plasma turbulence*, Astron. Astrophys. **668**, A33 (2022), `arXiv:2112.12753`, DOI: `10.1051/0004-6361/202243352`, <https://arxiv.org/abs/2112.12753>

## Comparison with known results

- **Mondal, Chen & Manzini (`arXiv:2509.17061`, 2025/2026):** Measured PSP sub-electron slopes $\alpha_{2,n} = -3.20 \pm 0.03$ and $\alpha_{2,B} = -3.78 \pm 0.04$ (Fig. 1 high-SNR interval: $-3.39$ and $-4.40$) and normalized $|\delta\hat{n}^2/\delta\hat{b}^2|(f/f_{d_e})$ rising to $\approx 2.25$ ($\pm 1\sigma$ band $[1.8, 3.0]$) at $f/f_{d_e} = 4$. Their empirical Eq. (2) assumed an abrupt transition to $-16/3$ at $f_b \approx f_{d_e}$, predicting $\alpha_{2,B} = -4.72$ at $\mathrm{SNR}_B = 50, s = 0.2$ and estimating $\mathrm{SNR}_B \gtrsim 10^3$ to recover $-16/3$. **What is new here:** We show quantitatively that at $\mathrm{SNR}_B = 50$ ($k_\perp\rho_e \lesssim 2\text{--}3$), **both** unmagnetized-ion linear KAW polarization ($\alpha_{2,B} = -3.79$ to $-3.89$, Fig. 4c ratio $1.91\text{--}2.04$) and closure-conditional finite-$k_\perp\rho_e$ electron-entropy-cascade models ($\alpha_{2,B} \in [-4.01, -3.59]$, Fig. 4c ratio $1.78\text{--}2.32$) match the PSP observations and are statistically degenerate, whereas cold-electron fluid iKAW ($-11/3$) is too shallow ($-3.38$, ratio $1.24$). We revise the SNR needed to recover $-16/3$ within $5\%$ under the entropy-cascade closures upward by $100\text{--}300\times$ to $\mathrm{SNR}_B(f_{d_e}) \gtrsim 1\text{--}3\times 10^5$ (fit restricted to $k_\perp\rho_e \ge 3$), show how linear-KAW high-SNR slopes differ in both ion regimes ($-4.83$ to $-4.95$ unmagnetized-ion vs. $-6.62$ to $-6.49$ in exact two-species magnetized GK), and demonstrate that 3-axis $C_\parallel$ breaks the degeneracy in *both* ion regimes at much lower $\mathrm{SNR}_B(f_{d_e}) \ge 200\text{--}1000$.
- **Schekochihin et al. (2009, `arXiv:0704.0044`) & Plunk et al. (2010, `arXiv:0904.0243`):** Derived the asymptotic $k_\perp\rho_e \gg 1$ scalings $E_n \propto k_\perp^{-10/3}$, $E_B \propto k_\perp^{-16/3}$, the 2D electrostatic canonical-$g$ formalism, and the breakdown criterion for $\omega \ll \Omega_i$ in the solar-wind KAW cascade (§7.11, Eq. 255), without computing finite-$k_\perp\rho_e$ electromagnetic susceptibilities, $O(1)$ prefactors, $C_\parallel$, or $\delta n_e$–$\delta B_\parallel$ cross-coherence. **What is new here:** Closed-form finite-$k_\perp\rho_e$ magnetic susceptibilities, compressibility $C_\parallel$, and $\gamma^2(\delta n_e, \delta B_\parallel)$ formulas strictly conditional on three explicit velocity-space closures (and multi-component core–halo generalizations), together with explicit quantification of the factor-of-$\sim 2$ closure uncertainty over $k_\perp\rho_e \in [0.63, 2.0]$ and its collapse for $k_\perp\rho_e \ge 3$.
- **Howes et al. (2006, 2008), Chen et al. (2013), Chen & Boldyrev (2017), Passot et al. (2017, 2018), Roytershteyn et al. (2019), & Halekas et al. (2021):** Characterized sub-ion KAWs, two-species linear gyrokinetic dispersion and Landau damping, low-$\beta_e$/high-$\tau$ iKAWs, reduced fluid/gyrofluid models, and near-Sun PSP electron VDFs. **What is new here:** Explicit separation and direct side-by-side computation of the **exact two-species magnetized gyrokinetic** regime (showing ion-Stokes-line pinning $-\gamma/\omega_r \simeq 1 + \frac{\ln[(1+\tau)k_\perp\rho_i/(2|\xi_i|)]}{2 x_i^2} \approx 1.000$, $C_\parallel \propto k_\perp^{-4}$, and $10^{376.15}$ failure of adiabatic ions above $k_\perp\rho_e \approx 1.9$, verified against full magnetized Stix Vlasov–Maxwell with all ion harmonics) versus the **unmagnetized, adiabatic-ion** regime (deriving its exact $k_\parallel/k_\perp$ validity window Eq. 4, Gordeyev gyro-echo scope, and electron Landau-tower asymptote), extended across 10 near-Sun bi-Maxwellian/core–halo/drifting-strahl VDFs, together with the algebraic AM–GM bound $\max\xi_e^{\mathrm{iKAW}} = (\sqrt{\beta_e}+\sqrt{\beta_e+2/\tau})^{-1}$.
- **Camporeale & Burgess (2011, `arXiv:1101.6032`), TenBarge & Howes (2013, `arXiv:1304.2958`), Grošelj et al. (2018, 2019, `arXiv:1710.03581`, `arXiv:1806.05741`), & Arrò et al. (2022, `arXiv:2112.12753`):** Demonstrated in nonlinear kinetic simulations that current sheets and nonlinearly forced damped modes coexist with Landau damping at electron scales, reinforcing our explicit scope boundary that linear free-mode overdamping alone does not exclude nonlinearly driven electromagnetic fluctuations and that nonlinear 3D kinetic simulations are needed to validate any transition-zone velocity-space closure at $k_\perp\rho_e \sim 1$.
