# Semirelativistic Heating Partition, Helicity-Barrier Collapse, Anisotropy Regulation, and Equilibration Bounds in RIAFs — Confirming and Extending the Issue #10085 (2026-12-27) Review Slow-Mode Estimate (PC-005785)

## Result

Using the linear relativistic bi-Maxwell–Jüttner Vlasov–Maxwell susceptibility tensor (with Maxwell–Jüttner thermodynamic moments, Landau/transit-time and cyclotron poles, and Poynting-conserving species energy balance) together with a local critical-balance cascade closure, instability-pinned viscous stress closure, electromagnetic finite-$\beta_i$ lower-hybrid drift (LHDI) dispersion, and the Stepney–Guilbert relativistic Coulomb rate, we obtain four quantitative results on direct electron–ion turbulent heating and collisionless equilibration across the $(\beta_i, \sigma_i, T_i/T_e, \Delta_i, \Delta_e)$ parameter space of jet-producing radiatively inefficient accretion flows (RIAFs):

1. **Closed-form semirelativistic slow/Barnes-mode theory, parameter-space dependence, and relativistic mirror stability boundary (confirming and refining the 2026-12-27 Issue #10085 review comment).**
   - **Credit and confirmation of prior review estimate:** The 2026-12-27 review comment on Physics Commons Issue #10085 already identified the weakly damped, $\delta B_\parallel$-dominated aperiodic slow/Barnes-mode roots at $\beta_i = 10, \tau \equiv T_i/T_e = 1$—reporting $\omega/(k_\parallel v_{ti}) \approx -0.053i$ at $\theta_e = 0.001$ and $-0.046i$ at $\theta_e = 19.13$ (consistent with Eq. 190 of Schekochihin et al. 2009)—together with estimated low-frequency electron damping shares of about $0.02$ and $0.16$. Our full Vlasov–Maxwell calculation **confirms and refines** those estimates: the review comment's shares $\approx 0.02$ and $\approx 0.16$ match the pure transit-time-damping (TTD) limit ($f_{e,\rm TTD} = 0.02283$ and $0.15945$), while retaining the quasineutral parallel electric field $\delta E_\parallel$ in full Vlasov–Maxwell refines the roots and direct electron heating fractions to $\omega/(k_\parallel v_{ti}) = -0.053121i$, $f_{e,S} = 0.01117$ ($\theta_e = 10^{-3}$) and $\omega/(k_\parallel v_{ti}) = -0.045286i$, $f_{e,S} = 0.15013$ ($\theta_i = 1/96, \theta_e = 19.13$, a $13.44\times$ ratio over the nonrelativistic value).
   - **New results beyond the Issue #10085 review comment:**
     - We prove closed-form Maxwell–Jüttner $u_\parallel = 0$ Bessel moment identities $L_0(\theta) = \frac{1+2\theta+2\theta^2}{2 K_2^{\rm sc}(1/\theta)}$, $L_1(\theta) = \frac{\theta(1+3\theta+3\theta^2)}{K_2^{\rm sc}(1/\theta)}$, $L_2(\theta) \equiv 4\theta L_1(\theta)$, and $\langle u_\perp^4/\gamma \rangle \equiv 8\theta^2 h(\theta)$ (where $K_2^{\rm sc}(x) = e^x K_2(x)$ and $h(\theta) = K_3(1/\theta)/K_2(1/\theta)$), yielding a closed-form $O(G)$ relativistic slow/Barnes-mode dispersion relation for $\omega = -i |k_\parallel| G$:
       $$1 - B_0 G - B_1 G^2 + \frac{A_q G^2}{1 + \pi G L_{0,\rm eff}} = 0,$$
       with $B_0 = \sum_s \beta_s X_s$, $B_1 = \sum_s \beta_s h_s / \theta_s$, $X_s = \frac{\pi}{2} L_1(\theta_s)/\theta_s$, and $A_q = \frac{\beta_i}{2}(X_i - X_e)^2/(1+\tau)$, plus its Poynting-conserving $O(G)$ species energy partition Eq. (13). Across $\beta_i \in [3, 100]$, $\theta_i \in [5.45\times 10^{-7}, 0.25]$, $\theta_e \in [10^{-3}, 459]$, and $\tau \in [1, 10]$, this zero-free-parameter formula reproduces the full Vlasov–Maxwell damping rate to relative error $2.4\times 10^{-6}$ ($\beta_i=100$), $4.1\times 10^{-4}$ ($\beta_i=10, \theta_e=19.13$), $1.5\times 10^{-4}$ (nonrelativistic $\beta_i=10$), and $5.5\times 10^{-3}$ ($\beta_i=3$).
     - In the semirelativistic high-$\beta_i$ TTD limit ($\theta_e \gg 1$, $\theta_i \ll 1$), we derive the asymptotic scaling law
       $$\left(\frac{Q_e}{Q_i}\right)_{S,\mathrm{TTD}} = \frac{3\sqrt{2\pi}}{4}\,\frac{T_e}{T_i}\sqrt{\theta_i} \approx 1.880\,\frac{T_e}{T_i}\sqrt{\theta_i} = 1.329\,\frac{T_e}{T_i}\sqrt{\beta_i\sigma_i},$$
       independent of $m_i/m_e$ once electrons are relativistic. Mapping the full $(\beta_i, \theta_i, \tau)$ dependence shows $f_{e,S}$ rises to $0.279\text{--}0.422$ in hot inner RIAFs ($\beta_i=10, \theta_i=0.05\text{--}0.25, \tau=1$), $0.195$ at $(\theta_i=0.25, \tau=3)$, $0.049\text{--}0.067$ at $(\theta_i=0.10\text{--}0.25, \tau=10)$, and $0.228\text{--}0.310$ at the turbulent-stage states ($t/P_0 \in [8.5, 14.0]$) of Gorbunov et al. (2025).
     - We derive the relativistic bi-Maxwell–Jüttner Hasegawa–Kunz mirror stability boundary $\Lambda_{\rm mirror}^{\rm rel} = 0$, verified against full Vlasov–Maxwell to $6.2\times 10^{-4}\text{--}4.4\times 10^{-3}$ across $\theta_i \in [0, 0.25]$ and $\theta_e \in [10^{-3}, 459]$, and show how background anisotropy modifies linear slow-mode work $P_e/(P_i+P_e)$ from $+0.441$ near mirror $(\Delta_i,\Delta_e)=(+0.04,+0.04)$ to $-0.424$ near firehose $(-0.08,-0.08)$.

2. **Relativistic light-cone and electron-FLR collapse of the imbalanced low-$\beta_i$ helicity barrier.**
   - Combining $\mu\beta_e/\theta_e \equiv 2/\sigma_i$ ($\mu = m_i/m_e$) with the linear relativistic generalized-helicity-to-free-energy ratio $|H_{\mathbf{k}}|/W_{\mathbf{k}} = v_A / v_{\rm ph}(k_\perp)$ (retaining the displacement current in $\varepsilon_{xx} = 1 + \chi_{xx}$), finite magnetization $\sigma_i$ replaces the nonrelativistic helicity-barrier half-plane $\beta_e > \beta_e^{\rm crit} = \frac{2}{1+\tau}\frac{m_e}{m_i}\sigma_\varepsilon^{-2}$ of Schwarz, Adkins, Meyrand & Squire (2025) with a **bounded wedge in $(\beta_i, \sigma_i)$** limited from above by two relativistic mechanisms:
     1. **Light-cone pinning ($v_{\rm ph,max} \approx c$):** Across 28 low-$\beta_i$ states ($\beta_i \in [0.03, 1.0]$, $\sigma_i \in [10^{-5}, 2.0]$, $\tau \in \{1, 10\}$), Vlasov–Maxwell KAW tracing gives $v_{\rm ph,max}/c \in [0.941, 1.026]$ for $\theta_e \gtrsim 1$ and $\rho_i/\rho_e^{\rm R} \gtrsim 4$, collapsing $\mathcal{R}_{\max} \equiv \max_{k_\perp}[v_{\rm ph}/v_A]$ from its nonrelativistic value $\sqrt{\frac{1+\tau}{2}\mu\beta_e} \sim 5.5\text{--}23.5$ down to $c/v_A = \sqrt{1 + (h_i + \mu^{-1} h_e)/\sigma_i}$. Necessary barrier formation ($\mathcal{R}_{\max} > \sigma_\varepsilon^{-1}$) therefore requires $\sigma_\varepsilon > v_A/c$, defining an **upper critical magnetization** $\sigma_i^{\rm crit}(\sigma_\varepsilon, \beta_i, \tau)$ via $\sigma_i = \frac{\sigma_\varepsilon^2}{1-\sigma_\varepsilon^2}[h_i(\theta_i) + \mu^{-1}h_e(\theta_e)]$ whenever $\sigma_\varepsilon < v_{A,\max}/c \equiv [1 + 2\beta_i(1+\tau^{-1})]^{-1/2}$. At $\beta_i = 0.10$, $\sigma_i^{\rm crit} = 0.102$ ($\tau=1$) and $0.100$ ($\tau=10$) for $\sigma_\varepsilon = 0.30$, and $0.374$ ($\tau=1$) and $0.350$ ($\tau=10$) for $\sigma_\varepsilon = 0.50$.
     2. **Relativistic electron-FLR / pair-symmetry collapse:** When $\rho_i/\rho_e^{\rm R} \lesssim 2.5$ ($\tau \sim 1$, $\beta_i \gtrsim 0.3$, $\theta_e \gtrsim 90$), relativistic electron mass growth collapses $\mathcal{R}_{\rm VM}$ well below $c/v_A$: at $(\beta_i = 0.30, \sigma_i = 0.50, \tau = 1, \rho_i/\rho_e^{\rm R} = 2.00)$, $\mathcal{R}_{\rm VM} = 1.134$ vs $c/v_A = 2.00$ ($v_{\rm ph,max}/c = 0.567$, requiring $\sigma_\varepsilon > 0.882$); at $(\beta_i = 1.00, \sigma_i = 0.10, \tau = 1, \rho_i/\rho_e^{\rm R} = 2.38)$, $\mathcal{R}_{\rm VM} = 1.567$ vs $c/v_A = 3.78$ ($v_{\rm ph,max}/c = 0.415$). Nonrelativistic helicity-barrier suppressions extrapolated up to $\sigma_i \sim 1$ in MAD jet sheaths (Wong & Arzamasskiy 2023) therefore break down once $\sigma_i > \sigma_i^{\rm crit}$, restoring direct sub-ion electron heating.

3. **Pressure-anisotropy-regulated semirelativistic heating partition and corrected time-matched comparison with Gorbunov et al. (2025).**
   - **Relativistic compression of Kunz et al.'s (2018) cascade anisotropy swing:** Extending the local critical-balance KAW cascade with anti-Hermitian resonant damping $\boldsymbol{\chi}_s^{(a)}(\omega_r + i0^+)$ to semirelativistic bi-Maxwell–Jüttner plasmas at $\beta_i = 10, \tau = 1$, the nonrelativistic firehose-to-mirror swing is **$7.86\times$** ($Q_i/Q_e = 2.734$ at $\Delta_i=\Delta_e=-0.07$ to $21.482$ at $\Delta_i=+0.07, \Delta_e=+0.03$, vs isotropic $8.974$). Relativistic electron enthalpy compresses this swing by $4.9\text{--}5.9\times$ to **$1.59\times$** at $\theta_i = 1/96, \theta_e = 19.13$ ($1.358 \to 2.017 \to 2.161$) and **$1.34\times$** at $\theta_i = 0.05, \theta_e = 91.81$ ($0.733 \to 0.900 \to 0.980$).
   - **Relativistic reduction of instability-pinned viscous heating $Q_{V,i}/Q_{V,e}$:** Evaluating $Q_{V,i}/Q_{V,e} = (\beta_{i\parallel,\rm phys}\Delta_i^{\rm Mir})/(\beta_{e\parallel,\rm phys}\Delta_e^{\rm Wh})$ using relativistic ion-mirror and parallel electron-whistler thresholds at matched growth rate ($\gamma/\Omega_{ci} = 3\times 10^{-3}$, $\gamma/(\Omega_{ce}/h_e) = 3\times 10^{-3}$) lowers $Q_{V,i}/Q_{V,e}$ from nonrelativistic $2.713$ ($\approx 3$ in Sharma et al. 2007) to **$1.498$** ($\theta_e = 19.13$) and **$1.080$** ($\theta_e = 91.81$) at $\beta_i = 10, \tau = 1$, and at $\tau = 10$ to **$3.76\text{--}4.73$** across $\beta_i \in [5, 30], \theta_e \in [4.59, 27.54]$ (vs Sharma et al.'s $9.49$).
   - **Withdrawal of the `2.109` / "within 2.5%" / `2.16–2.53` reconciliation and corrected time-matched comparison with Gorbunov et al. (2025, `arXiv:2410.02872v2`):**
     - The value `2.109` does **not** appear in `arXiv:2410.02872v2`. It originated in Issue #10085 (and was repeated in Issue #11950) by evaluating Gorbunov et al.'s empirical fit Eq. (8), $Q_i/Q_e = 1.3(\langle\rho_i\rangle/\langle\rho_e\rangle)^{1/3}\exp(-1/(2\beta_i))$, at an internally inconsistent state mixing $t=0$ temperatures ($\theta_{i,0} = 1/96, T_{i,0}/T_{e,0} = 1, \theta_{e,0} = 19.13$, where $\beta_0 = 620$), a nominal $\beta_i = 10$, and the enthalpy Larmor-radius ratio $\rho_i/\rho_e^{\rm R} = 4.9620$ ($1.3\times 4.9620^{1/3}\exp(-1/20) = 2.1092$), whereas Gorbunov et al.'s own initial definition gives $\rho_{i,0}/\rho_{e,0} \approx 3.3$ (Eq. 8: $1.841$). We therefore **withdraw** both the "within 2.5%" agreement (`2.161` vs `2.109`) and the `2.16–2.53` three-channel reconciliation.
     - Comparing instead at **self-consistent, time-matched simulation parameters** extracted from Figs. 1(d), 2(d,f), 3(a,b), and 4 of `arXiv:2410.02872v2` across $t/P_0 \in [8.5, 14.0]$—where $T_i/T_e \in [1.93, 2.23]$, $\beta_i \in [3.11, 9.15]$, $\theta_i$ heats from $0.132$ to $0.759$, $\theta_e$ heats from $126$ to $683$, $\langle\rho_i\rangle/\langle\rho_e\rangle$ drops from $3.46$ to $2.26$, $f_{\rm visc}^{\rm PIC} \equiv \langle A_{xy}\rangle/(\langle M_{xy}\rangle+\langle A_{xy}\rangle) \in [0.22, 0.34]$, $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle \in [1.92, 2.45]$, and measured $Q_i/Q_e^{\rm PIC} \in [1.57, 1.93]$ (Eq. 8: $1.52\text{--}1.80$)—reveals a clear physical discrepancy for pure linear Alfvénic theory:
       - Linear KAW cascade theory alone **underpredicts** the PIC heating ratio by $1.9\text{--}4.6\times$, yielding $Q_i/Q_e = 0.355\text{--}0.863$ (isotropic) and $0.459\text{--}0.855$ (mirror-pinned at $0.5\Delta_{\rm crit}$), and even varying the cascade constant up to $K_{\rm casc} = 10$ at $t = 10.5 P_0$ yields only $1.153 < 1.83$.
       - Relativistic instability-pinned viscous heating gives $Q_{V,i}/Q_{V,e} = 1.480\text{--}1.913$, much closer to the PIC anisotropic stress ratio $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle = 1.92\text{--}2.45$ than Sharma et al.'s nonrelativistic $4.17\text{--}4.48$, though still $\sim 15\text{--}30\%$ below it (consistent with Fig. 2(g,h) showing ion mirror overshoot at $\omega_{ci}/\Omega_0 = 8$).
       - Combining measured $f_{\rm visc}^{\rm PIC}$ with mirror-pinned KAW cascade ($P_S/P_A = 0$) still gives $Q_i/Q_e = 0.658\text{--}0.992$, well below the PIC measurements. Adding compressive slow-mode heating ($f_{e,S} = 0.228\text{--}0.310$) yields $Q_i/Q_e = 1.181\text{--}1.533$ at $P_S/P_A = 1$ and $1.414\text{--}1.861$ at $P_S/P_A = 2$, which reaches the lower end of the PIC band at early times ($t = 8.5\text{--}10.5 P_0$) for $P_S/P_A \approx 2$ but remains below PIC at late times ($t \ge 12 P_0$) and retains stronger $\beta_i$ swings than Fig. 3(b). This directly quantifies the gap between linear thermal-cascade closures and the nonlinear PIC MRI run (which features nonthermal power-law tails, recurring channel-flow reconnection, mirror overshoot, and modest scale separation $\omega_{ci}/\Omega_0 = 8$).

4. **Collisionless equilibration channels (full-$\sigma_i$ relativistic EM finite-$\beta_i$ LHDI, parallel/oblique firehose) and Stepney–Guilbert accretion-rate bounds.**
   - **Relativistic EM finite-$\beta_i$ LHDI (Begelman & Chiueh 1988 test) — corrected full-$\sigma_i$ behavior and explicit $\sigma_i \ge 0.05$ restriction:** We derive the $2\times 2$ relativistic Maxwell–Jüttner electromagnetic LHDI determinant in total pressure balance ($\epsilon_B = -\frac{1}{2}(\beta_i+\beta_e)\epsilon_n$), verified against both nonrelativistic ($v_{\rm fm} = v_A\sqrt{1+\beta_e}$) and ultrarelativistic ($v_{\rm fm} = v_A\sqrt{1+\frac{4}{5}\beta_e}$) cold-ion fast magnetosonic limits to $2.5\times 10^{-3}$. For $\theta_e \gg 1$, the mass ratio cancels identically from $\omega_{\rm LH}^{\rm R}/\Omega_{ci} = \sqrt{\tau/(2\beta_i\sigma_i)}$ and $k_y\rho_i \propto \tau/\sqrt{\beta_i\sigma_i}$, yielding the ultrarelativistic scaling law $\gamma_{\rm LHDI}/\Omega_{ci} = (\rho_i/L_n)^2 (\beta_i\sigma_i)^{-1/2} g(\beta_i, \tau)$ (verified to $1.9996$ vs $2.0000$ between $\sigma_i = 0.05$ and $0.20$).
     - Because $\gamma_{\rm LHDI}/\Omega_{ci} \propto \sigma_i^{-1/2}$ increases as $\sigma_i$ decreases, the bound $\gamma_{\rm LHDI}/\Omega_{ci} < 0.30$ holds **only in the restricted magnetization range $\sigma_i \ge 0.05$** (across our tested $\beta_i \ge 0.05, \tau \in [1, 10], \rho_i/L_n \le 1$, where $\gamma_{\rm LHDI}/\Omega_{ci} \in [0.0001, 0.2937]$), and does **not** hold across all lower-$\sigma_i$ RIAF states.
     - Extending the sweep down to $\sigma_i = 10^{-5}$ at $(\beta_i = 0.20, \tau = 1, \rho_i/L_n = 1)$ gives $\gamma_{\rm LHDI}/\Omega_{ci} = 0.220$ ($\sigma_i = 0.05$), **$0.348$** ($\sigma_i = 0.02$, $\theta_e = 3.67$), **$0.491$** ($\sigma_i = 0.01$, $\theta_e = 1.84$), **$1.040$** ($\sigma_i = 0.002$, $\theta_e = 0.37$), and $2.978$ ($\sigma_i = 10^{-5}$), crossing $0.30$ at $\sigma_i = 0.0270$ ($\theta_e = 4.95$) and $1.00$ at $\sigma_i = 0.0022$ ($\theta_e = 0.40$). Across all tested $(\beta_i, \tau, \rho_i/L_n)$, $\gamma_{\rm LHDI}/\Omega_{ci} \ge 1$ is recovered only when electrons are subrelativistic ($\theta_e \le 0.40$), $\beta_i \lesssim 0.5$, and gradients are steep ($\rho_i/L_n \approx 1$), whereas at $\sigma_i \ge 0.05$ (or for $\rho_i/L_n \le 0.5$ at $\beta_i \ge 0.5, \tau = 10$, where $\gamma_{\rm LHDI}/\Omega_{ci} < 1$ for all $\sigma_i$ and $< 0.30$ for $\sigma_i > 0.0023$), $\gamma_{\rm LHDI} < \Omega_{ci}$ invalidates the unmagnetized-ion Begelman–Chiueh ordering ($\gamma \gg \Omega_{ci}$).
   - **Relativistic parallel and oblique firehose ($\Delta_i < 0$) energy exchange:** At matched supercriticality ($1.15|A_{\rm crit}|$ above $\gamma_{\rm crit} = 3\times 10^{-3}\Omega_{ci}$), aperiodic oblique firehose has a lower threshold than parallel right-hand firehose for $\beta_i \ge 10$ ($|\Delta_o| = 0.145, 0.098, 0.051$ vs $|\Delta_p| = 0.167, 0.129, 0.075$ at $\beta_i = 10, 15, 30$). In two-temperature RIAFs ($\tau = 10$), right-hand parallel firehose has zero linear electron cyclotron resonance ($\eta_{e,\rm res} = 0.0000$; reactive $\eta_p = 0.0005\text{--}0.0414$, $\nu_p/\Omega_{\rm in} = 0.0027\text{--}0.283$), leaving aperiodic oblique firehose ($n=0$ Landau/TTD, $\eta_o = 0.0020\text{--}0.0050$, $\nu_o/\Omega_{\rm in} = 0.0030\text{--}0.0342 \ll 1$) as the sole irreversible linear channel—preserving two-temperature flows. Linear electron cyclotron resonance on parallel firehose switches on only for near-equipartition ultrarelativistic electrons ($\tau = 1, \theta_e \gtrsim 90$, reaching $\eta_{e,\rm res} = 0.1409$ out of $\eta_p = 0.2216$ and $\nu_p/\Omega_{\rm in} = 1.32$ at $\beta_i = 5, \sigma_i = 0.10, \theta_e = 459$).
   - **Stepney–Guilbert Coulomb inflow invariant and critical accretion rate $\dot{m}_{\rm crit}$:** Under standard ADAF/RIAF scaling ($\dot{M}_{\rm Edd} = 40\pi G M m_p/(\sigma_T c)$, $v_r = \alpha(H/R)^2 v_K$), $M$ and $R/r_g$ cancel identically from the relativistic Coulomb-to-inflow ratio at fixed $(\theta_i, \theta_e)$:
     $$\frac{\nu_{\rm Coul}}{\Omega_{\rm in}} = \frac{10\,\dot{m}}{\alpha^2 (H/R)^5}\frac{m_e}{m_i}\left(1 - \frac{1}{\tau}\right)\ln\Lambda\,F_{\rm SG}(\theta_i, \theta_e).$$
     Combined with the Cauchy–Schwarz shear-work ceiling $|f_B| \le 1/2$, this defines an explicit critical Eddington ratio $\dot{m}_{\rm crit}(\beta_i, \sigma_i, \tau)$ separating Coulomb-dominated ($\dot{m} > \dot{m}_{\rm crit}$) from collisionless-dominated ($\dot{m} < \dot{m}_{\rm crit}$) equilibration. At $(\beta_i = 0.5, \sigma_i = 0.01, \tau = 30, \theta_e = 0.153)$, $\nu_{\rm Coul}/\Omega_{\rm in} = 1.388\times 10^{-2}$ for M87* ($\dot{m} = 10^{-6}$) vs $1.388\times 10^{-4}$ for Sgr A* ($\dot{m} = 10^{-8}$), explaining why Issue #10085's M87* estimate fell below Coulomb ($0.34\times$) while Sgr A* lies in the collisionless-dominated yet sub-inflow regime ($\dot{m}_{\rm crit}^{\rm FH} \sim 7\times 10^{-5}\text{--}3\times 10^{-4}$ for $\beta_i = 5\text{--}30, \sigma_i = 0.01, \tau = 10$).

## Claim

partial result

## Which open part

PC-5785 asks two coupled plasma-physics questions for jet-producing RIAFs in which $t_{\rm in} < t_{\rm Coul,ei}$: (A) how direct turbulent dissipation partitions between electrons and ions as a function of magnetization $\sigma_i$ and ion plasma beta $\beta_i$, and (B) whether collective collisionless processes transfer thermal energy between species faster than Coulomb collisions or on the inflow timescale, and how that exchange rate depends on $(\beta_i, \sigma_i)$.

Published work (`2009.08057`, `2311.09478`, `2410.02872`, `2201.12608`, `2004.04922`, `2402.14089`, `1712.02269`, `2207.05189`, `2312.16172`, `2504.16177`, `2501.12448`) and earlier Physics Commons Issue #10085 (including its 2026-12-27 review comment) left four concrete linear-kinetic and local-closure questions open:

1. **Compressive slow-mode heating with relativistic electrons:** Nonrelativistic hybrid/gyrokinetic slow-mode prescriptions (`2004.04922`, `2402.14089`) assume isothermal fluid electrons ($f_{e,S} = 0$). Issue #10085 filtered out the true aperiodic $\delta B_\parallel$ Barnes/slow mode (`min_re = 0.05`) and misreported $f_{e,S} = 0.26\text{--}0.75$. Its 2026-12-27 review comment identified the true aperiodic roots ($\approx -0.053i, -0.046i$) and estimated low-frequency electron shares ($\approx 0.02, 0.16$) at $\beta_i = 10, \tau = 1$. Still missing were a refined full-Vlasov–Maxwell evaluation, a closed-form relativistic dispersion and partition formula, the asymptotic scaling law and $(\beta_i, \theta_i, \theta_e, T_i/T_e)$ parameter dependence, and the relativistic bi-Maxwell–Jüttner mirror stability boundary.
2. **Imbalanced low-$\beta_i$ turbulence (helicity barrier) at finite $\sigma_i$:** Nonrelativistic KREHM theory (`2504.16177`) gives a half-plane criterion $\beta_e > \beta_e^{\rm crit} \propto (m_e/m_i)\sigma_\varepsilon^{-2}$ independent of $\sigma_i$, and GRMHD subgrid models (`2312.16172`) extrapolated this barrier up to $\sigma_i \sim 1$ without accounting for relativistic electron enthalpy, displacement current, or electron-FLR collapse.
3. **Pressure-anisotropy-regulated semirelativistic heating and time-matched PIC comparison:** Gorbunov et al. (2025, `2410.02872v2` Sec. 3.2 & footnote 4) and Arzamasskiy et al. (2023, `2207.05189`) highlighted pressure anisotropy as a major dissipation channel missing from isotropic prescriptions, while Kunz et al. (2018, `1712.02269`) and Sharma et al. (2007, `astro-ph/0703572`) treated nonrelativistic electrons ($\theta_e \ll 1$). Moreover, earlier comparisons against `2410.02872v2` evaluated Eq. (8) at inconsistent $t=0$ temperatures rather than time-matched $t/P_0 \ge 8$ turbulent parameters.
4. **Collisionless equilibration channels and accretion-rate crossover:** Begelman & Chiueh's (1988) inhomogeneous LHDI mechanism had not been evaluated across the full $(\beta_i, \sigma_i, T_i/T_e)$ plane with relativistic Maxwell–Jüttner finite-$\beta_i$ electromagnetic dispersion; firehose-driven ($\Delta_i < 0$) transfer had not been quantified in semirelativistic RIAFs; and Issue #10085 lacked an explicit $\dot{m}_{\rm crit}(\beta_i, \sigma_i, T_i/T_e)$ Coulomb crossover boundary.

This contribution addresses these four linear-kinetic and local-closure problems. What remains genuinely open—and why the claim is `partial result` rather than `full solution`—is fully nonlinear 3D relativistic PIC saturation at astrophysical scale separation ($r_g/\rho_i \gg 10^4$), nonthermal power-law acceleration tails, mirror-overshoot saturation, and intermittent reconnection inside global 3D MAD turbulence (all highlighted by the discrepancy we find in our corrected time-matched comparison with Gorbunov et al. 2025).

## Derivation

We work in Gaussian CGS units with $\mathbf{B}_0 = B_0\hat{z}$, wavevector $\mathbf{k} = (k_\perp, 0, k_\parallel)$, charge $q_s = \varepsilon_s e$ ($\varepsilon_i = +1$, $\varepsilon_e = -1$), rest-mass cyclotron frequencies $\Omega_{cs} = e B_0 / (m_s c)$, plasma frequencies $\omega_{ps}^2 = 4\pi n e^2 / m_s$, mass ratio $\mu = m_i / m_e = 1836.15267343$, dimensionless temperatures $\theta_s = T_s / (m_s c^2)$, temperature ratio $\tau = T_i / T_e$, cold ion magnetization $\sigma_i = B_0^2 / (4\pi n m_i c^2) = \Omega_{ci}^2/\omega_{pi}^2$, and ion/electron plasma beta $\beta_s = 8\pi n T_s / B_0^2$. These satisfy the exact thermodynamic identities
$$\theta_i = \frac{1}{2}\beta_i \sigma_i, \qquad \theta_e = \frac{\mu \theta_i}{\tau} = \frac{\mu \beta_e \sigma_i}{2}, \qquad \frac{\mu \beta_e}{\theta_e} \equiv \frac{2}{\sigma_i}. \tag{1}$$
For a relativistic bi-Maxwell–Jüttner equilibrium distribution
$$f_{0s}(u_\perp, u_\parallel) = \frac{n}{4\pi \theta_{\perp s} K_2(1/\theta_{\parallel s})} \exp\!\left(-\frac{\tilde{\gamma}_s}{\theta_{\parallel s}}\right), \qquad \tilde{\gamma}_s \equiv \sqrt{1 + \frac{u_\perp^2}{1+A_s} + u_\parallel^2}, \tag{2}$$
where $\mathbf{u} = \mathbf{p}/(m_s c)$, $\gamma = \sqrt{1 + u_\perp^2 + u_\parallel^2}$, $\theta_{\perp s} = (1+A_s)\theta_{\parallel s}$, and the physical pressure anisotropy is $\Delta_s \equiv P_{\perp s}/P_{\parallel s} - 1$ (with $P_{\parallel s} = n T_{\parallel s} \hat{P}_\parallel(\theta_{\parallel s}, A_s)$ reducing to $\Delta_s = A_s$ for $\theta_{\parallel s} \ll 1$, and enthalpy $h_s(\theta_s) = K_3(1/\theta_s)/K_2(1/\theta_s)$ at $A_s = 0$), the linear relativistic Vlasov–Maxwell dispersion tensor is $\mathbf{D}(\omega, \mathbf{k}) = \mathbf{N}(\omega, \mathbf{k}) + \mathbf{I} + \sum_s \boldsymbol{\chi}_s(\omega, \mathbf{k})$, where $N_{ij} = (k_i k_j - k^2 \delta_{ij})c^2/\omega^2$.

Using the Bessel sum rule $\sum_{n=-\infty}^\infty J_n^2(z) = 1$, the zero-frequency anisotropic term $\chi_{zz}^{\rm extra}$ folds algebraically into the cyclotron harmonic sum without $1/\omega^2$ cancellation:
$$\boldsymbol{\chi}_s(\omega,\mathbf{k}) = \frac{\omega_{ps}^2}{\omega^2}\sum_{n=-\infty}^{\infty} \int d^3 u \frac{\mathbf{S}_{s,n}(u_\perp, u_\parallel)}{\gamma\omega - k_\parallel u_\parallel c - n\Omega_{cs}}, \tag{3}$$
where $S_{s,n}^{ij} = U_s a_{s,n}^i (a_{s,n}^j)^*$ for $(i,j) \ne (z,z)$ with $\mathbf{a}_{s,n} = \bigl(\frac{n J_n(z_s)}{z_s}u_\perp, -i\varepsilon_s J_n'(z_s)u_\perp, J_n(z_s)u_\parallel\bigr)$, $z_s = k_\perp u_\perp c/\Omega_{cs}$,
$$U_s = -\frac{f_{0s}}{n\,\tilde{\gamma}_s}\!\left[\frac{\gamma\omega}{\theta_{\perp s}} + k_\parallel u_\parallel c\!\left(\frac{1}{\theta_{\parallel s}} - \frac{1}{\theta_{\perp s}}\right)\right], \qquad S_{s,n}^{zz} = -\frac{f_{0s}}{n\,\tilde{\gamma}_s}\!\left[\frac{\gamma\omega}{\theta_{\parallel s}} - n\Omega_{cs}\!\left(\frac{1}{\theta_{\parallel s}} - \frac{1}{\theta_{\perp s}}\right)\right] u_\parallel^2 J_n^2(z_s). \tag{4}$$
Analytic continuation into $\mathrm{Im}\,\omega \le 0$ uses residue evaluation at the two relativistic rapidity poles $u_\parallel^\pm$ solving $\gamma\omega - k_\parallel u_\parallel c = n\Omega_{cs}$ (in coordinates $u_\perp, y$ with $m_\perp = \sqrt{1+u_\perp^2}$, $u_\parallel = m_\perp \sinh y$, $\gamma = m_\perp \cosh y$). For any eigenmode $\mathbf{D}\mathbf{E} = \mathbf{0}$, Poynting's theorem enforces
$$P_i + P_e + P_{\rm EM} = 0, \quad P_s \equiv \mathrm{Im}\!\left(\omega\,\mathbf{E}^\dagger \boldsymbol{\chi}_s \mathbf{E}\right), \quad P_{\rm EM} \equiv \mathrm{Im}(\omega)\left(|\mathbf{E}|^2 + |\mathbf{B}|^2\right), \tag{5}$$
where $\mathbf{B} = (c/\omega)\mathbf{k}\times\mathbf{E}$.

---

### 1. Semirelativistic Slow/Barnes-Mode Theory and Relativistic Mirror Boundary

#### 1.1 Exact Maxwell–Jüttner $u_\parallel = 0$ Moment Identities
For an isotropic Maxwell–Jüttner distribution ($A_s = 0$), let $K_2^{\rm sc}(1/\theta) \equiv e^{1/\theta} K_2(1/\theta)$ and $m_\perp = \sqrt{1+u_\perp^2} = 1 + E$ ($E \ge 0$, $u_\perp^2 = E(E+2)$, $u_\perp du_\perp = (1+E)dE$). At the $n=0$ Landau/TTD resonance $u_\parallel \to 0$, each $z$-polarization factor contributes $u_\parallel \propto m_\perp$ while each $y$-polarization factor contributes $J_0'(z_s)u_\perp \propto u_\perp^2$, defining the three $u_\parallel = 0$ transverse moments ($k = 0, 1, 2$):
$$L_k(\theta) \equiv \frac{1}{2\theta K_2^{\rm sc}(1/\theta)} \int_0^\infty u_\perp^{2k+1} m_\perp^{1-k} e^{-(m_\perp - 1)/\theta}\,du_\perp = \frac{1}{2\theta K_2^{\rm sc}(1/\theta)} \int_0^\infty [E(E+2)]^k (1+E)^{2-k} e^{-E/\theta}\,dE. \tag{6}$$
Evaluating the elementary gamma integrals $\int_0^\infty E^m e^{-E/\theta} dE = m!\,\theta^{m+1}$ gives exact closed forms for all $\theta > 0$:
$$L_0(\theta) = \frac{1 + 2\theta + 2\theta^2}{2 K_2^{\rm sc}(1/\theta)}, \qquad L_1(\theta) = \frac{\theta(1 + 3\theta + 3\theta^2)}{K_2^{\rm sc}(1/\theta)}, \qquad X_s(\theta_s) \equiv \frac{\pi}{2}\frac{L_1(\theta_s)}{\theta_s} = \frac{\pi}{2}\frac{1 + 3\theta_s + 3\theta_s^2}{K_2^{\rm sc}(1/\theta_s)}, \tag{7}$$
and for $k = 2$, $\int_0^\infty [E(E+2)]^2 e^{-E/\theta} dE = 8\theta^3(1 + 3\theta + 3\theta^2) = 4\theta \int_0^\infty E(E+2)(1+E)e^{-E/\theta}dE$, proving
$$L_2(\theta) \equiv 4\theta L_1(\theta) \qquad \forall\,\theta > 0. \tag{8}$$
Integrating over 3D momentum space ($\langle u_\perp^4/\gamma\rangle = \frac{8}{15}\langle u^4/\gamma\rangle$) via the Bessel recurrence $K_3(x) = K_1(x) + \frac{4}{x}K_2(x)$ proves the exact 3D moment identity
$$\left\langle \frac{u_\perp^4}{\gamma} \right\rangle = 8\theta^2 h(\theta) \qquad \left(\text{equivalently } \left\langle \frac{u^4}{\gamma}\right\rangle = 15\theta^2 h(\theta)\right), \tag{9}$$
verified numerically to $< 2\times 10^{-6}$ across $\theta \in [10^{-4}, 19.13]$ in `verify.py`.

#### 1.2 Closed-Form $O(G)$ Semirelativistic Slow/Barnes-Mode Dispersion Relation
In the long-wavelength gyrokinetic compressive ordering ($k_\perp \rho_s \ll 1$, $k_\parallel \ll k_\perp$, $|\omega| \ll k_\parallel v_{ti} \ll \Omega_{ci}$), the slow/Barnes mode is purely aperiodic ($\omega = -i |k_\parallel| G$, $G > 0$, polarized in $(E_y, E_z)$ with $\delta B_\parallel = (k_\perp c/\omega) E_y \gg \delta B_\perp$). Expanding the $n=0$ Vlasov–Maxwell susceptibility block $(\chi_{yy}, \chi_{yz}, \chi_{zz})$ to $O(G)$—retaining the $u_\parallel = 0$ Landau/TTD poles (Eqs. 7–8) and the $O(G^2)$ principal-value $\langle u_\perp^4/\gamma\rangle$ term (Eq. 9), while noting that the static $\langle u_\perp^2\rangle/(2\theta_s) = 1$ contributions to $\chi_{yz}$ cancel across species by charge neutrality—yields
$$\frac{\omega^2}{k_\perp^2 c^2}\chi_{yy} = -\sum_s \beta_s X_s \frac{G}{c} - \sum_s \beta_s \frac{h_s}{\theta_s}\frac{G^2}{c^2} + O(G^3), \tag{10a}$$
$$\chi_{yz} = -\chi_{zy} = -\frac{4\pi n e}{B_0}\frac{k_\perp}{k_\parallel^2}(X_i - X_e) + O(G), \qquad \chi_{zz} = \frac{1}{k_\parallel^2 \lambda_{Di}^2}\left[\bigl(1 + \pi\frac{G}{c}L_0(\theta_i)\bigr) + \tau\bigl(1 + \pi\frac{G}{c}L_0(\theta_e)\bigr)\right] + O(G^2). \tag{10b}$$

Eliminating $E_z = -(D_{zy}/D_{zz}) E_y = (\chi_{yz}/\chi_{zz}) E_y$ from the $2\times 2$ $(y,z)$ determinant $D_{yy} - D_{yz}D_{zy}/D_{zz} = 0$ (multiplying by $-\omega^2/(k_\perp^2 c^2) = +k_\parallel^2 G^2/(k_\perp^2 c^2)$ and using $\frac{4\pi n T_i}{B_0^2} = \frac{\beta_i}{2}$) yields the closed-form $O(G)$ semirelativistic Barnes/slow-mode equation (in units $c = 1$):
$$1 - B_0 G - B_1 G^2 + \frac{A_q G^2}{1 + \pi G L_{0,\rm eff}} = 0, \tag{11}$$
where
$$B_0 = \beta_i X_i + \beta_e X_e, \qquad B_1 = \beta_i \frac{h_i}{\theta_i} + \beta_e \frac{h_e}{\theta_e}, \qquad A_q = \frac{\beta_i}{2}\frac{(X_i - X_e)^2}{1 + \tau}, \qquad L_{0,\rm eff} = \frac{L_0(\theta_i) + \tau L_0(\theta_e)}{1 + \tau}. \tag{12}$$
In the nonrelativistic limit ($\theta_i, \theta_e \ll 1$), $K_2^{\rm sc}(1/\theta) \to \sqrt{\pi\theta/2}$, so $X_s \to \sqrt{\pi/(2\theta_s)} = \sqrt{\pi}/v_{ts}$, $B_0 \to \sqrt{\pi}\beta_i/v_{ti}$, and $G \approx 1/B_0 = v_{ti}/(\sqrt{\pi}\beta_i)$, recovering Schekochihin et al. (2009, Eq. 190).

Because $\chi_{s,yz} = -\chi_{s,zy}$ and $E_z / E_y$ are purely real at $\omega = -i |k_\parallel| G$, the $(y,z)$ cross term in $\mathbf{E}^\dagger \boldsymbol{\chi}_s \mathbf{E}$ vanishes identically ($E_y^* \chi_{s,yz} E_z + E_z^* \chi_{s,zy} E_y = 0$), while $\chi_{s,zz} > 0$ gives a negative parallel-electric-field contribution to $\mathrm{Im}(\omega \chi_{s,zz} |E_z|^2) = -|k_\parallel| G \chi_{s,zz} |E_z|^2$. Normalizing by $\frac{k_\perp^2 c^2}{|k_\parallel| G} |E_y|^2$ yields the Poynting-conserving $O(G)$ species dissipation partition (matching `analytic_barnes_O1` in `verify.py` and summing identically to $P_i^{\rm (rel)} + P_e^{\rm (rel)} = 1/G$ by Eq. 11):
$$P_s^{\rm (rel)} = \beta_s\!\left(X_s + G\,\frac{h_s}{\theta_s}\right) - \frac{1}{2}\beta_i G\,\hat{\tau}_s\!\left(1 + \pi G L_0(\theta_s)\right) e_z^2, \qquad e_z \equiv -\frac{X_i - X_e}{(1+\tau)(1 + \pi G L_{0,\rm eff})}, \tag{13}$$
where $\hat{\tau}_i = 1$ and $\hat{\tau}_e = \tau$. (Note: Eq. 13 corrects a typographical cross-term error in the earlier Issue #11950 text while matching the exact algebra and `verify.py` implementation.)

In the high-$\beta_i$ pure TTD limit ($G \to 0$):
$$\left(\frac{Q_e}{Q_i}\right)_{S,\mathrm{TTD}} = \frac{\beta_e X_e}{\beta_i X_i} = \frac{1}{\tau}\frac{X(\theta_e)}{X(\theta_i)}. \tag{14}$$
Using $K_2^{\rm sc}(1/\theta) \to \sqrt{\pi\theta/2}$ for $\theta \ll 1$ and $K_2^{\rm sc}(1/\theta) \to 2\theta^2$ for $\theta \gg 1$:
- **Nonrelativistic ($\theta_i, \theta_e \ll 1$):** $X_e/X_i = \sqrt{\tau/\mu}$, giving $f_{e,\rm TTD} = [1 + \sqrt{\tau\mu}]^{-1} = 0.02283$ at $\tau = 1$ (which matches the $\approx 0.02$ estimate in the 2026-12-27 Issue #10085 review comment); retaining the quasineutral $\delta E_\parallel$ term in Eq. (13) reduces this to $f_{e,O(1)} = 0.01239$ and full Vlasov–Maxwell $f_{e,S} = 0.01117$ (at $\omega/(k_\parallel v_{ti}) = -0.053121i$, confirming and refining the review comment's $-0.053i$).
- **Semirelativistic ($\theta_e \gg 1$, $\theta_i \ll 1$):** $X(\theta_e) \to \frac{3\pi}{4}$ (independent of $\theta_e$ and $m_e$) while $X(\theta_i) \to \sqrt{\pi/(2\theta_i)}$, giving the asymptotic law
  $$\left(\frac{Q_e}{Q_i}\right)_{S,\mathrm{TTD}} \longrightarrow \frac{3\sqrt{2\pi}}{4}\,\frac{T_e}{T_i}\sqrt{\theta_i} \approx 1.880\,\frac{T_e}{T_i}\sqrt{\theta_i} = 1.329\,\frac{T_e}{T_i}\sqrt{\beta_i \sigma_i}. \tag{15}$$
  At $(\beta_i = 10, \theta_i = 1/96, \theta_e = 19.13, \tau = 1)$, Eq. (14) gives $f_{e,\rm TTD} = 0.15945$ (matching the $\approx 0.16$ estimate in the 2026-12-27 Issue #10085 review comment), while Eq. (13) gives $f_{e,O(1)} = 0.15081$ and full Vlasov–Maxwell refines this to $f_{e,S} = 0.15013$ at $\omega/(k_\parallel v_{ti}) = -0.045286i$ (confirming and refining the review comment's $-0.046i$). Physically, once electrons become relativistic, their parallel speed saturates at $c$ instead of growing as $\sqrt{T_e/m_e}$, replacing the nonrelativistic suppression $v_{ti}/v_{te} \propto \sqrt{m_e/m_i}$ with $v_{ti}/c \sim \sqrt{\theta_i}$.

#### 1.3 Relativistic Hasegawa–Kunz Mirror Stability Boundary
For an anisotropic bi-Maxwell–Jüttner plasma ($A_s \ne 0$) in the gyrokinetic limit $k_\perp\rho_s \ll |\omega|/(k_\parallel v_{ti}) \ll 1$, taking the $\omega \to i0^+$ limit of the $2\times 2$ $(y,z)$ block $D_{yy} - D_{yz} D_{zy}/D_{zz}$ gives the relativistic mirror stability parameter
$$\Lambda_{\rm mirror}^{\rm rel} \equiv 1 - \sum_{s=i,e} \beta_{\parallel s}(1 + A_s) A_s\,\mathcal{M}_s(\theta_{\parallel s}, A_s) + \frac{\frac{1}{2}\beta_{\parallel i}(A_i - A_e)^2}{\mathcal{Z}_i + \tau_\parallel \mathcal{Z}_e} > 0, \tag{16}$$
where $\mathcal{Z}_s = \langle \gamma/\tilde{\gamma}_s \rangle$, $\mathcal{M}_s = \frac{1}{8\theta_{\perp s}^2}\langle u_\perp^4/(\gamma\tilde{\gamma}_s)\rangle$, and $\beta_{\parallel s}$ uses $T_{\parallel s}$ (with physical pressure ratio $\beta_{\parallel s,\rm phys} = \beta_{\parallel s} \hat{P}_\parallel$). For $\theta_{\parallel s} \ll 1$, $\mathcal{Z}_s \to 1$, $\mathcal{M}_s \to 1$, and $A_s \to \Delta_s$, recovering the nonrelativistic Hasegawa–Kunz criterion. Across 7 states ($\beta_i \in [1.5, 10]$, $\theta_i \in [0, 0.25]$, $\tau \in \{1, 10\}$), Eq. (16) reproduces full Vlasov–Maxwell to $6.2\times 10^{-4}\text{--}4.4\times 10^{-3}$.

---

### 2. Relativistic Collapse of the Low-$\beta_i$ Helicity Barrier

In imbalanced low-$\beta_i$ magnetized turbulence (Wong & Arzamasskiy 2023; Schwarz, Adkins, Meyrand & Squire 2025), simultaneous conservation of free energy $W$ and generalized helicity $H$ produces a helicity barrier at $k_\perp\rho_i \sim 1$ whenever the energy-flux imbalance $\sigma_\varepsilon \equiv |\varepsilon_H / \varepsilon_W|$ exceeds the minimum achievable helicity-per-energy ratio at the dissipative scale. In linear relativistic Vlasov–Maxwell theory,
$$\frac{|H_{\mathbf{k}}|}{W_{\mathbf{k}}} = \frac{v_A}{v_{\rm ph}(k_\perp)}, \qquad v_A = \frac{c}{\sqrt{1 + \frac{h_i(\theta_i) + \mu^{-1} h_e(\theta_e)}{\sigma_i}}}, \tag{17}$$
so a necessary condition for barrier formation is
$$\mathcal{R}_{\max} \equiv \max_{k_\perp}\!\left[\frac{v_{\rm ph}(k_\perp)}{v_A}\right] > \frac{1}{\sigma_\varepsilon} \quad \Longleftrightarrow \quad \sigma_\varepsilon > \sigma_{\min} \equiv \frac{1}{\mathcal{R}_{\max}}. \tag{18}$$
In nonrelativistic KREHM ($\theta_e \ll 1$, no displacement current), $v_{\rm ph}/v_A$ saturates at $k_\perp d_e \sim 1$ at
$$\mathcal{R}_{\rm NR} = \sqrt{\frac{1 + \tau}{2}\,\mu\beta_e}, \tag{19}$$
yielding Schwarz et al.'s (2025) $\sigma_i$-independent half-plane $\beta_e > \beta_e^{\rm crit} = \frac{2}{1+\tau}\frac{m_e}{m_i}\sigma_\varepsilon^{-2}$.

In a semirelativistic RIAF, Eq. (1) drives $\theta_e = \frac{1}{2}\mu\beta_e\sigma_i \gtrsim 1$ as soon as $\sigma_i \gtrsim 2/(\mu\beta_e)$. Retaining the displacement current in $\varepsilon_{xx} = 1 + \chi_{xx}$ and relativistic electron inertia $\chi_{e,zz} \to -\alpha_{\rm in}(\theta_e)\omega_{pe}^2/\omega^2$ ($\alpha_{\rm in}(\theta) = \frac{1}{3\theta}\langle u^2/\gamma^2\rangle \to \frac{1}{3\theta}$ for $\theta \gg 1$) limits the barrier from above by two mechanisms:

1. **Relativistic Light-Cone Bound ($\sigma_i < \sigma_i^{\rm crit}$):** Displacement current and relativistic electron inertia cap $v_{\rm ph}(k_\perp) \lesssim c$ (within $\le 2.6\%$ overshoot across all $\theta_e \ge 1$ states tested). Hence $\mathcal{R}_{\max} \lesssim c/v_A$, imposing
   $$\sigma_\varepsilon > \frac{v_A}{c} \quad \Longleftrightarrow \quad \sigma_i < \sigma_i^{\rm crit}(\sigma_\varepsilon, \beta_i, \tau), \tag{20}$$
   where $\sigma_i^{\rm crit}$ solves
   $$\sigma_i = \frac{\sigma_\varepsilon^2}{1 - \sigma_\varepsilon^2}\left[h_i\!\left(\tfrac{1}{2}\beta_i\sigma_i\right) + \frac{1}{\mu}\,h_e\!\left(\frac{\mu\beta_i\sigma_i}{2\tau}\right)\right]. \tag{21}$$
   Because $h_s(\theta_s) \to 4\theta_s$ as $\theta_s \to \infty$, $v_A/c$ has an asymptotic ceiling at fixed $(\beta_i, \tau)$:
   $$\frac{v_A}{c} < \frac{v_{A,\max}}{c} \equiv \frac{1}{\sqrt{1 + 2\beta_i(1 + \tau^{-1})}} \qquad \forall\,\sigma_i > 0, \tag{22}$$
   so Eq. (21) yields a finite light-cone cutoff $\sigma_i^{\rm crit}$ whenever $\sigma_\varepsilon < v_{A,\max}/c$.

2. **Relativistic Electron-FLR / Pair-Symmetry Collapse:** The relativistic Larmor-radius ratio
   $$\frac{\rho_i}{\rho_e^{\rm R}} = \mu\sqrt{\frac{\theta_i h_i(\theta_i)}{\theta_e h_e(\theta_e)}} \xrightarrow{\theta_e \gg 1, \theta_i \ll 1} \sqrt{\frac{\tau}{4\theta_i}} = \sqrt{\frac{\tau}{2\beta_i \sigma_i}} \tag{23}$$
   drops below $\sim 2.5$ when $\tau \sim 1$ and $\beta_i \sigma_i \gtrsim 0.1$, causing electron FLR damping to overlap $k_\perp\rho_i \sim 1$ and crush $\mathcal{R}_{\rm VM}$ well below $c/v_A$ (e.g., $\mathcal{R}_{\rm VM} = 1.134$ vs $c/v_A = 2.00$ at $\beta_i=0.30, \sigma_i=0.50, \tau=1$, and $1.567$ vs $3.78$ at $\beta_i=1.00, \sigma_i=0.10, \tau=1$).

---

### 3. Pressure-Anisotropy-Regulated Semirelativistic Heating & Time-Matched Comparison with Gorbunov et al. (2025)

#### 3.1 Anisotropic Semirelativistic Alfvén/KAW Cascade
We integrate the local critical-balance cascade equation (Howes 2010; Kunz et al. 2018) along the bi-Maxwell–Jüttner KAW branch $\omega(k_\perp) = \omega_r(k_\perp) + i\gamma(k_\perp)$:
$$\frac{d\varepsilon}{d\ln k_\perp} = -K_{\rm casc}\,\frac{|\gamma(k_\perp)|}{\omega_r(k_\perp)}\,\varepsilon(k_\perp), \qquad Q_s = \int d\ln k_\perp\, K_{\rm casc}\frac{|\gamma|}{\omega_r}\,\varepsilon(k_\perp)\,f_{s,\rm loc}(k_\perp), \tag{24}$$
with $K_{\rm casc} = 2 C_1^{3/2} C_2 = 5.9818$ ($C_1 = 1.9632, C_2 = 1.0906$; residual sub-electron-scale flux $\varepsilon(k_{\rm end})$ assigned to electrons). To separate irreversible resonant heating from reversible wave-energy decay in anisotropic backgrounds, $f_{s,\rm loc}$ is computed from the anti-Hermitian resonant susceptibility $\boldsymbol{\chi}_s^{(a)}(\omega_r + i0^+)$:
$$f_{i,\rm loc}(k_\perp) = \frac{\mathbf{E}^\dagger \boldsymbol{\chi}_i^{(a)}(\omega_r)\mathbf{E}}{\mathbf{E}^\dagger [\boldsymbol{\chi}_i^{(a)}(\omega_r) + \boldsymbol{\chi}_e^{(a)}(\omega_r)]\mathbf{E}}. \tag{25}$$
At $\beta_i = 10, \tau = 1$, shrinking the relativistic scale separation from $\rho_i/\rho_e = 42.8$ ($\theta_e = 10^{-3}$) to $\rho_i/\rho_e^{\rm R} = 4.96$ ($\theta_e = 19.13$) and $2.24$ ($\theta_e = 91.81$) brings relativistic electron damping into direct overlap with ion-scale damping ($k_\perp\rho_i \sim 1\text{--}4$), compressing Kunz et al.'s (2018) firehose-to-mirror cascade swing by $4.9\text{--}5.9\times$ (from $7.86\times$ down to $1.59\times$ and $1.34\times$).

#### 3.2 Relativistic Instability-Pinned Viscous Heating Closure
In a shearing-box or Keplerian flow, large-scale pressure-anisotropy viscous heating obeys $Q_{V,s} = f_B s\Omega_K P_{\parallel s}\Delta_s$ (Sharma et al. 2007; Arzamasskiy et al. 2023; Gorbunov et al. 2025). When ion-mirror and parallel electron-whistler microinstabilities pin $\Delta_i = \Delta_i^{\rm Mir}$ and $\Delta_e = \Delta_e^{\rm Wh}$ at matched normalized growth rate ($\gamma/\Omega_{ci} = 3\times 10^{-3}$, $\gamma/(\Omega_{ce}/h_e) = 3\times 10^{-3}$),
$$\frac{Q_{V,i}}{Q_{V,e}} = \frac{\beta_{\parallel i,\rm phys}\,\Delta_i^{\rm Mir}}{\beta_{\parallel e,\rm phys}\,\Delta_e^{\rm Wh}}. \tag{26}$$
Relativistic electron inertia raises $\Delta_e^{\rm Wh}$ by $44\text{--}194\%$ for $\theta_e = 9\text{--}92$, lowering $Q_{V,i}/Q_{V,e}$ by $1.8\text{--}2.5\times$ relative to Sharma et al.'s (2007) nonrelativistic scaling $3\sqrt{T_i/T_e}$. Combining large-scale viscous fraction $f_{\rm visc}$ with Alfvénic and compressive slow-mode cascade channels gives the three-channel linear model
$$f_{e,\rm tot} = f_{\rm visc}\,f_{e,V} + (1 - f_{\rm visc})\frac{f_{e,A} + (P_S/P_A) f_{e,S}}{1 + P_S/P_A}, \qquad \frac{Q_i}{Q_e} = \frac{1 - f_{e,\rm tot}}{f_{e,\rm tot}}. \tag{27}$$

#### 3.3 Origin of `2.109` and Corrected Time-Matched Comparison with Gorbunov et al. (2025)
In Issues #10085 and #11950, the nominal value `2.109` was cited as the Gorbunov et al. (2025) PIC heating ratio. Direct audit of `arXiv:2410.02872v2` confirms that `2.109` never appears in that paper. Instead, it arose by plugging an inconsistent hybrid parameter set—the $t=0$ temperatures ($\theta_{i,0} = 1/96, T_{i,0}/T_{e,0} = 1, \theta_{e,0} = 19.13$, where $\beta_0 = 620$), a nominal turbulent $\beta_i = 10$, and the enthalpy Larmor-radius ratio $\rho_i/\rho_e^{\rm R} = 4.9620$—into Gorbunov et al.'s Eq. (8): $1.3 \times (4.9620)^{1/3}\exp(-1/20) = 2.1092$. Even at $t=0$, Gorbunov et al.'s particle-averaged definition gives $\rho_{i,0}/\rho_{e,0} \approx 3.3$ (Eq. 8: $1.841$).

During statistically steady-state MRI turbulence ($t/P_0 \ge 8$, after pre-turbulence radiation-reaction cooling turns off at $t = 5.6 P_0$), Figs. 1(d), 2(d,f), 3(a,b), and 4 of `arXiv:2410.02872v2` show that both species heat substantially ($\theta_i \approx 0.10\text{--}0.88$, $\theta_e \approx 104\text{--}802$ from inverting $\langle\gamma_s\rangle = K_3(1/\theta_s)/K_2(1/\theta_s) - \theta_s$ on Fig. 1(d)'s vector curves, independently reproducing Fig. 3(a)'s $T_i/T_e$ and $\langle\rho_i\rangle/\langle\rho_e\rangle$ to $0.1\text{--}0.3\%$), settling at $T_i/T_e \approx 1.78\text{--}2.23$ (median $2.12$), oscillating $\beta_i \approx 2.13\text{--}11.9$ (median $6.0$), decreasing $\langle\rho_i\rangle/\langle\rho_e\rangle \approx 3.56 \to 2.18$, measured $Q_i/Q_e \approx 1.52\text{--}1.97$ (median $1.65$; Eq. 8 gives $1.52\text{--}1.82$ in Fig. 4), anisotropic viscous stress fraction $f_{\rm visc}^{\rm PIC} = \langle A_{xy}\rangle / (\langle M_{xy}\rangle + \langle A_{xy}\rangle) \approx 0.21\text{--}0.36$ (median $0.25$), and ion-to-electron anisotropic stress ratio $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle \approx 1.90\text{--}2.45$ (median $2.02$).

Evaluating our linear Vlasov–Maxwell models at six self-consistent snapshots ($t/P_0 = 8.5, 10.5, 11.4, 12.0, 13.0, 14.0$; Section 3C of `verify.py`) yields:
- **Linear KAW cascade fails to match the PIC heating ratio:** Because $\theta_i = 0.13\text{--}0.76$ shrinks $\rho_i/\rho_e^{\rm R}$ to $2.18\text{--}3.10$, the KAW cascade gives $Q_i/Q_e = 0.355\text{--}0.863$ (isotropic) and $0.459\text{--}0.855$ (mirror-pinned at $0.5\Delta_{\rm crit}$), underpredicting PIC ($1.57\text{--}1.93$) by $1.9\text{--}4.6\times$. Even varying $K_{\rm casc}$ from $3$ to $10$ at $t = 10.5 P_0$ gives $0.517\text{--}1.153 < 1.83$.
- **Instability-pinned viscous heating:** Relativistic mirror/whistler thresholds give $Q_{V,i}/Q_{V,e} = 1.480\text{--}1.913$, much closer to the measured $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle = 1.92\text{--}2.45$ than Sharma et al.'s $4.17\text{--}4.48$ (and closer than symmetric $\gamma = 0^+$ mirror thresholds, which give $1.031$ at $t = 10.5 P_0$; Fig. 2(g,h) shows ions overshoot the mirror line at $\omega_{ci}/\Omega_0 = 8$).
- **Three-channel combination:** Using measured $f_{\rm visc}^{\rm PIC}$, pure Alfvénic + viscous heating ($P_S/P_A = 0$) gives only $Q_i/Q_e = 0.658\text{--}0.992$, still well below PIC. Including compressive slow-mode power ($f_{e,S} = 0.228\text{--}0.310$) yields $1.181\text{--}1.533$ ($P_S/P_A = 1$) and $1.414\text{--}1.861$ ($P_S/P_A = 2$)—still below PIC at $t \ge 12 P_0$ for $P_S/P_A = 1$, and exhibiting strong $\beta_i$ dips (e.g., at $t = 11.4, 14.0 P_0$) absent in Fig. 3(b). This demonstrates quantitatively that nonlinear PIC physics absent from thermal linear cascade theory—nonthermal power-law tails ($f(\gamma)\propto\gamma^{-3}$), recurring channel-flow reconnection preferentially heating ions, mirror overshoot, and modest scale separation ($\omega_{ci}/\Omega_0 = 8$)—plays an essential role in Gorbunov et al.'s $Q_i/Q_e \approx 1.5\text{--}2.0$.

---

### 4. Collisionless Equilibration Channels & Accretion-Rate Bounds

#### 4.1 Relativistic Electromagnetic Finite-$\beta_i$ LHDI (Test of the Begelman–Chiueh Mechanism)
Consider a pressure-balanced density/magnetic gradient along $\hat{x}$ ($\epsilon_n = n^{-1}dn/dx = -L_n^{-1}$, $\epsilon_B = -\frac{1}{2}(\beta_i+\beta_e)\epsilon_n$), purely perpendicular wavevector $\mathbf{k} = k_y\hat{y}$, unmagnetized ions ($\gamma, \omega \gg \Omega_{ci}$, $k_y\rho_i \gg 1$) drifting at $v_{Di} = \frac{1}{2}v_{ti}(\rho_i/L_n)$, and magnetized relativistic Maxwell–Jüttner electrons ($\omega \ll \Omega_{ce}/h_e$). From the linearized guiding-center perturbation energy $\delta\mathcal{H}_e = T_e[-J_0(z_e)\hat\phi + M_e\hat b]$ ($z_e = k_y u_\perp c/\Omega_{ce}$, $M_e = \frac{u_\perp^2}{2\gamma\theta_e}\frac{2 J_1(z_e)}{z_e}$), adiabatic $\mathbf{E}\times\mathbf{B}$ and diamagnetic electron currents cancel in Ampère's law, yielding the $2\times 2$ relativistic electromagnetic LHDI determinant (generalizing the standard nonrelativistic finite-$\beta$ electromagnetic LHDI determinant to Maxwell–Jüttner electrons, testing the inhomogeneous lower-hybrid drift equilibration mechanism of Begelman & Chiueh 1988 as reviewed in Blackman & Lebedev 2022 `2009.08057` Sec. 2.3 and Sironi & Narayan 2015 `1411.5685`):
$$\mathcal{D}_{\rm EM}(W) = \left[k_y^2\lambda_{De}^2 + \frac{1}{\tau}\bigl(1 + \zeta_i Z(\zeta_i)\bigr) + 1 - I_{00}\right]\!\left(1 + \frac{\beta_e}{2}I_{11}\right) + \frac{\beta_e}{2} I_{01}^2 = 0, \tag{28}$$
where $W \equiv \omega/(k_y v_{Di})$, $\zeta_i = \frac{1}{2}(W-1)(\rho_i/L_n)$, $Z(\zeta_i) = i\sqrt{\pi}\,\mathrm{wofz}(\zeta_i)$, $\hat\omega_{Be} = \frac{u_\perp^2}{2\gamma\theta_e}\cdot\frac{1}{2}\beta_e(1 + \tau^{-1})$, and
$$I_{ab}(W) \equiv \left\langle \frac{W + \tau^{-1}}{W - \hat\omega_{Be}}\,J_0(z_e)^{2-a-b}\,M_e^{a+b} \right\rangle_{f_{0e}}. \tag{29}$$

**Limiting checks, ultrarelativistic scaling, and corrected magnetization domain:**
1. *Cold-ion fast magnetosonic limit* ($z_e \to 0, \rho_i/L_n \to 0, \beta_i \ll \beta_e$): $I_{01} \to 1$ for all $\theta_e$, $I_{11} \to 2$ (NR) and $8/5$ (UR), recovering $v_{\rm fm} = v_A\sqrt{1+\beta_e}$ (NR) and $v_A\sqrt{1+\frac{4}{5}\beta_e}$ (UR) to $2.5\times 10^{-3}$.
2. *Ultrarelativistic mass-ratio cancellation:* Writing $z_e = (k_y\rho_i)(u_\perp/\theta_e)\sqrt{\beta_i\sigma_i}/(2\tau)$, $\mu$ cancels identically from $I_{ab}$ for $\theta_e \gg 1$, giving $k_y\rho_i \propto \tau/\sqrt{\beta_i\sigma_i}$, $\omega_{\rm LH}^{\rm R}/\Omega_{ci} \to \sqrt{\tau/(2\beta_i\sigma_i)}$, and the scaling law
   $$\frac{\gamma_{\rm LHDI}}{\Omega_{ci}} = \left(\frac{\rho_i}{L_n}\right)^2 (\beta_i \sigma_i)^{-1/2}\,g(\beta_i, \tau) \qquad (\theta_e \gg 1). \tag{30}$$
3. *Corrected $\sigma_i$-dependence and domain of $\gamma_{\rm LHDI}/\Omega_{ci} < 0.30$:* Because Eq. (30) scales as $\sigma_i^{-1/2}$, $\gamma_{\rm LHDI}/\Omega_{ci}$ **grows** as $\sigma_i$ decreases. Consequently, the earlier Issue #11950 claim that $\gamma_{\rm LHDI}/\Omega_{ci} < 0.30$ across the entire hot RIAF parameter space is **withdrawn** and restricted strictly to the magnetized range **$\sigma_i \ge 0.05$** (where $\gamma_{\rm LHDI}/\Omega_{ci} \in [0.0001, 0.2937] < 0.30$ across all tested $\beta_i \ge 0.05, \tau \in [1, 10], \rho_i/L_n \le 1$). At lower magnetization, sweeping $(\beta_i = 0.20, \tau = 1, \rho_i/L_n = 1)$ yields $\gamma_{\rm LHDI}/\Omega_{ci} = 0.284$ ($\sigma_i = 0.03$), **$0.348$** ($\sigma_i = 0.02, \theta_e = 3.67$), **$0.491$** ($\sigma_i = 0.01, \theta_e = 1.84$), $0.688$ ($\sigma_i = 0.005, \theta_e = 0.92$), and **$1.040$** ($\sigma_i = 0.002, \theta_e = 0.37$), crossing $0.30$ at $\sigma_i = 0.0270$ ($\theta_e = 4.95$) and $1.00$ at $\sigma_i = 0.0022$ ($\theta_e = 0.40$). Across all tested states, $\gamma_{\rm LHDI}/\Omega_{ci} \ge 1$ (approaching the unmagnetized-ion Begelman–Chiueh regime) requires subrelativistic electrons ($\theta_e \le 0.40$), low $\beta_i \lesssim 0.5$, and steep gradients ($\rho_i/L_n \approx 1$), whereas at $\sigma_i \ge 0.05$ (or $\rho_i/L_n \le 0.5$ at $\beta_i \ge 0.5, \tau = 10$, where $\gamma_{\rm LHDI}/\Omega_{ci} < 1$ at all $\sigma_i$ and $< 0.30$ for $\sigma_i > 0.0023$), $\gamma_{\rm LHDI} < \Omega_{ci}$ invalidates the unmagnetized-ion ordering of Eq. (28).

#### 4.2 Relativistic Firehose Transfer and Shear-Work / Coulomb Crossover Bounds
For ion-anisotropy-driven instabilities ($\Delta_i < 0$: parallel right-hand firehose and aperiodic oblique firehose) at $1.15 |A_{\rm crit}|$ above $\gamma_{\rm crit} = 3\times 10^{-3}\Omega_{ci}$, Poynting balance Eq. (5) gives $\eta_{i\to e} \equiv P_e / (-P_i)$ and its irreversible resonant part $\eta_{e,\rm res} \equiv \omega_r \mathbf{E}^\dagger \boldsymbol{\chi}_e^{(a)}(\omega_r)\mathbf{E} / (-P_i)$. In steady Keplerian shear ($\dot{\Delta}_i = s\Omega_K f_B$, $s = 3/2$, Cauchy–Schwarz ceiling $|f_B| \le 1/2$),
$$\frac{\nu_{i\to e}}{\Omega_{\rm in}} = \frac{\frac{2}{3} s f_B |\Delta_{\rm crit}|}{\bigl(1 - \frac{2}{3}|\Delta_{\rm crit}|\bigr)\,\alpha (H/R)^2}\,\eta_{i\to e} \le \frac{\frac{1}{2}|\Delta_{\rm crit}|}{\bigl(1 - \frac{2}{3}|\Delta_{\rm crit}|\bigr)\,\alpha (H/R)^2}\,\eta_{i\to e}, \tag{31}$$
evaluated at fiducial RIAF parameters $f_B = 0.3, \alpha = 0.1, H/R = 0.4$ ($\alpha(H/R)^2 = 0.016$).

Comparing against the relativistic Coulomb rate (Stepney & Guilbert 1983, as formulated in Salas et al. 2024 `2411.09556` and Chael 2025 `2501.12448`):
$$q^C = \frac{3}{2}\frac{m_e}{m_i} n^2 \sigma_T c \ln\Lambda\, k_B(T_i - T_e)\,F_{\rm SG}(\theta_i, \theta_e), \quad F_{\rm SG} = \frac{\frac{2(\theta_i+\theta_e)^2+1}{\theta_i+\theta_e}K_1(1/\theta_m) + 2 K_0(1/\theta_m)}{K_2(1/\theta_i)K_2(1/\theta_e)}, \tag{32}$$
with $\theta_m^{-1} = \theta_i^{-1} + \theta_e^{-1}$, dividing $\nu_{\rm Coul} = q^C/(\frac{3}{2}n T_i)$ by $\Omega_{\rm in} = \alpha(H/R)^2 v_K/R$ and substituting $\dot{M} = 4\pi R H n m_p v_r = \dot{m}\cdot 40\pi G M m_p/(\sigma_T c)$ causes $M$ and $R/r_g$ to cancel identically:
$$\frac{\nu_{\rm Coul}}{\Omega_{\rm in}} = \frac{10\,\dot{m}}{\alpha^2 (H/R)^5}\,\frac{m_e}{m_i}\left(1 - \frac{1}{\tau}\right)\ln\Lambda\,F_{\rm SG}(\theta_i, \theta_e). \tag{33}$$
Equating Eqs. (31) and (33) yields the critical Eddington accretion rate $\dot{m}_{\rm crit}(\beta_i, \sigma_i, \tau)$ separating Coulomb-dominated ($\dot{m} > \dot{m}_{\rm crit}$) from collisionless-dominated ($\dot{m} < \dot{m}_{\rm crit}$) regimes.

## Verification

All analytical identities, limiting-case benchmarks, quantitative tables, assertions, and multi-axis convergence checks are reproduced by the self-contained Python script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero external file reads, `ProcessPoolExecutor` capped at `min(8, os.cpu_count())` workers with `OPENBLAS_NUM_THREADS=1`), executed cleanly from an isolated directory (`python3 -u verify.py`, exit code `0`, runtime `42.84 s`).

### Verbatim Output of `verify.py`

```text
============================================================================================
PC-005785 INDEPENDENT VERIFICATION SUITE (Revised Submission — Pure Python + NumPy + SciPy)
============================================================================================

[SECTION 0] Limiting-Case & Mathematical Identity Validations
  Stix bi-Maxwellian [Damped isotropic      ]: max rel err = 9.177e-07
  Stix bi-Maxwellian [Aperiodic Barnes-like ]: max rel err = 6.037e-07
  Stix bi-Maxwellian [Growing anisotropic   ]: max rel err = 5.846e-06
  Rel Alfven chi_xx -> h(theta= 0.000): h=1.000250, rel_err=4.173e-09
  Rel Alfven chi_xx -> h(theta= 1.000): h=4.370441, rel_err=2.967e-07
  Rel Alfven chi_xx -> h(theta=19.127): h=76.534031, rel_err=5.038e-07
  Rel Alfven chi_xx -> h(theta=50.000): h=200.009992, rel_err=6.890e-06
  Rel inertia chi_zz -> -alpha_in/w^2 (th= 0.001): alpha_in=0.997503, err=3.492e-06
  Rel inertia chi_zz -> -alpha_in/w^2 (th= 1.000): alpha_in=0.277200, err=1.003e-06
  Rel inertia chi_zz -> -alpha_in/w^2 (th=19.127): alpha_in=0.017405, err=2.013e-07
  Rel inertia chi_zz -> -alpha_in/w^2 (th=100.000): alpha_in=0.003333, err=1.875e-07
  Exact Maxwell-Juttner moment identity <u_perp^4/gamma> = 8*theta^2*h(theta): PASSED (< 2e-6)
  Stepney-Guilbert NR err = 1.26e-05, UR(th_e=100) err = 1.00e-02: PASSED
  EM-LHDI fast magnetosonic [NR         ]: v_fm=3.882462e-03 vs pred=3.872983e-03 (err=2.45e-03): PASSED
  EM-LHDI fast magnetosonic [UR(th_e=50)]: v_fm=3.914646e-01 vs pred=3.905032e-01 (err=2.46e-03): PASSED

[SECTION 1] Result 1: Semirelativistic Slow/Barnes Mode & Relativistic Mirror Boundary
  (Confirms & refines 2026-12-27 Issue #10085 review comment roots -0.053i, -0.046i & shares ~0.02, ~0.16)
  beta_i     th_i    th_e  tau |  G_VM/vti  G_O1/vti     errG |   fe_VM   fe_O1  fe_TTD    poynt
    10.0 5.45e-07    0.00  1.0 |  0.053121  0.053129 1.45e-04 | 0.01117 0.01239 0.02283  2.4e-14
    10.0 1.04e-02   19.13  1.0 |  0.045286  0.045304 4.14e-04 | 0.15013 0.15081 0.15945  4.6e-16
    10.0 5.00e-02   91.81  1.0 |  0.036954  0.036976 5.95e-04 | 0.27859 0.27894 0.28467  3.7e-15
    10.0 1.00e-01  183.62  1.0 |  0.031970  0.031991 6.63e-04 | 0.34404 0.34426 0.34826  5.1e-15
    10.0 1.00e-01   18.36 10.0 |  0.045465  0.045562 2.14e-03 | 0.04879 0.04899 0.05074  9.3e-14
    10.0 2.50e-01  459.04  1.0 |  0.024596  0.024614 7.27e-04 | 0.42184 0.42194 0.42381  7.7e-15
    10.0 2.50e-01  153.01  3.0 |  0.033759  0.033810 1.54e-03 | 0.19487 0.19503 0.19691  6.9e-15
    10.0 2.50e-01   45.90 10.0 |  0.038790  0.038874 2.18e-03 | 0.06748 0.06758 0.06852  3.4e-15
     3.0 5.00e-02   91.81  1.0 |  0.114651  0.115278 5.46e-03 | 0.26533 0.26840 0.28467  6.3e-14
    30.0 1.04e-02   19.13  1.0 |  0.015443  0.015444 4.53e-05 | 0.15628 0.15636 0.15945  1.5e-15
   100.0 1.04e-02   19.13  1.0 |  0.004671  0.004671 2.41e-06 | 0.15849 0.15850 0.15945  1.5e-11
  => Confirmation/refinement of Issue #10085 (2026-12-27) review estimate:
     th_e=1e-3 : review (-0.053i, ~0.02) -> TTD 0.02283, full VM (-0.053121i, 0.01117)
     th_e=19.13: review (-0.046i, ~0.16) -> TTD 0.15945, full VM (-0.045286i, 0.15013), ratio 13.44x

  Finite-k_perp and Anisotropic Barnes/Slow Mode at (beta_i=10, th_i=1/96, tau=1):
    Iso kr=0.05              | w/(kz v_ti)=-0.04537j | P_e/(P_i+P_e)=+0.15037 | dBp/dBprp= 62.5 | poy=0.0e+00
    Iso kr=0.20              | w/(kz v_ti)=-0.04662j | P_e/(P_i+P_e)=+0.15404 | dBp/dBprp= 15.5 | poy=1.6e-16
    Iso kr=0.50              | w/(kz v_ti)=-0.05422j | P_e/(P_i+P_e)=+0.17542 | dBp/dBprp=  5.9 | poy=0.0e+00
    Near-Mir (+0.05, 0)      | w/(kz v_ti)=-0.02086j | P_e/(P_i+P_e)=+0.06293 | dBp/dBprp=157.4 | poy=5.7e-16
    Near-Mir (+0.04,+0.04)   | w/(kz v_ti)=-0.00738j | P_e/(P_i+P_e)=+0.44078 | dBp/dBprp=443.0 | poy=0.0e+00
    Near-FH (-0.08, 0)       | w/(kz v_ti)=-0.08616j | P_e/(P_i+P_e)=+0.29656 | dBp/dBprp= 23.7 | poy=3.0e-15
    Near-FH (-0.08,-0.08)    | w/(kz v_ti)=-0.12707j | P_e/(P_i+P_e)=-0.42411 | dBp/dBprp=  9.1 | poy=2.2e-14

  Exact Relativistic Hasegawa-Kunz Mirror Stability Boundary (Lambda_mirror^rel = 0):
    bi=10.0, si=2.0e-07, tau= 1.0, th_i=0.000 | A_an=0.093452, A_VM=0.093645 (err=2.07e-03), Del_c=0.09345
    bi=10.0, si=2.1e-03, tau= 1.0, th_i=0.010 | A_an=0.094601, A_VM=0.094828 (err=2.39e-03), Del_c=0.09358
    bi=10.0, si=5.0e-02, tau= 1.0, th_i=0.250 | A_an=0.108785, A_VM=0.109259 (err=4.35e-03), Del_c=0.09499
    bi=10.0, si=5.0e-02, tau=10.0, th_i=0.250 | A_an=0.106387, A_VM=0.106694 (err=2.88e-03), Del_c=0.09291
    bi= 5.0, si=1.0e-01, tau= 1.0, th_i=0.250 | A_an=0.209781, A_VM=0.210284 (err=2.39e-03), Del_c=0.18189
    bi= 5.0, si=1.0e-01, tau=10.0, th_i=0.250 | A_an=0.201761, A_VM=0.202097 (err=1.66e-03), Del_c=0.17504
    bi= 1.5, si=1.0e-01, tau=10.0, th_i=0.075 | A_an=0.511124, A_VM=0.511441 (err=6.19e-04), Del_c=0.47212

[SECTION 2] Result 2: Relativistic Light-Cone & Electron-FLR Collapse of the Helicity Barrier
     bi      si  tau    th_e rhoi/re |   vA/c   c/vA   R_NR   R_VM  vph/c sig_min    poynt
   0.03 1.0e-05  1.0    0.00   42.84 |  0.003 316.32   7.42  8.928  0.028   0.112  3.9e-14
   0.03 5.0e-02  1.0    1.38   17.80 |  0.218   4.59   7.42  4.324  0.941   0.231  1.5e-15
   0.03 1.0e-01  1.0    2.75   12.84 |  0.300   3.33   7.42  3.169  0.951   0.316  5.4e-16
   0.03 5.0e-01  1.0   13.77    5.83 |  0.568   1.76   7.42  1.688  0.959   0.592  1.3e-11
   0.03 1.0e+00  1.0   27.54    4.16 |  0.690   1.45   7.42  1.439  0.994   0.695  1.8e-09
   0.03 1.0e-05 10.0    0.00  135.50 |  0.003 316.32   5.50  5.546  0.018   0.180  3.4e-13
   0.03 3.0e-01 10.0    0.83   70.61 |  0.478   2.09   5.50  2.017  0.964   0.496  1.3e-15
   0.03 1.0e+00 10.0    2.75   41.28 |  0.699   1.43   5.50  1.394  0.975   0.718  3.7e-16
   0.10 1.0e-05  1.0    0.00   42.80 |  0.003 316.32  13.55 14.565  0.046   0.069  6.2e-15
   0.10 1.0e-02  1.0    0.92   21.27 |  0.099  10.07  13.55 10.332  1.026   0.097  4.6e-13
   0.10 5.0e-02  1.0    4.59   10.00 |  0.217   4.62  13.55  4.449  0.963   0.225  3.6e-16
   0.10 1.0e-01  1.0    9.18    7.11 |  0.297   3.37  13.55  3.328  0.989   0.300  8.0e-12
   0.10 3.0e-01  1.0   27.54    4.16 |  0.463   2.16  13.55  2.141  0.992   0.467  5.1e-12
   0.10 5.0e-01  1.0   45.90    3.26 |  0.548   1.82  13.55  1.819  0.997   0.550  2.4e-14
   0.10 1.0e+00  1.0   91.81    2.38 |  0.655   1.53  13.55  1.534  1.005   0.652  6.7e-08
   0.10 2.0e+00  1.0  183.62    1.78 |  0.739   1.35  13.55  1.352  0.999   0.739  5.0e-15
   0.10 1.0e-05 10.0    0.00  135.49 |  0.003 316.32  10.05  9.144  0.029   0.109  1.5e-13
   0.10 5.0e-02 10.0    0.46   87.57 |  0.217   4.60  10.05  3.789  0.824   0.264  1.5e-15
   0.10 3.0e-01 10.0    2.75   41.28 |  0.472   2.12  10.05  2.073  0.979   0.482  1.7e-15
   0.10 1.0e+00 10.0    9.18   23.75 |  0.682   1.47  10.05  1.463  0.998   0.684  2.6e-15
   0.10 2.0e+00 10.0   18.36   17.79 |  0.778   1.29  10.05  1.259  0.979   0.794  1.7e-15
   0.30 1.0e-02  1.0    2.75   12.84 |  0.099  10.10  23.47  9.651  0.956   0.104  5.8e-15
   0.30 1.0e-01  1.0   27.54    4.16 |  0.289   3.46  23.47  3.412  0.986   0.293  1.0e-13
   0.30 5.0e-01  1.0  137.71    2.00 |  0.500   2.00  23.47  1.134  0.567   0.882  3.9e-14
   0.30 5.0e-02 10.0    1.38   56.78 |  0.216   4.63  17.41  4.498  0.971   0.222  2.3e-14
   0.30 3.0e-01 10.0    8.26   24.88 |  0.457   2.19  17.41  2.128  0.973   0.470  2.3e-15
   0.30 1.0e+00 10.0   27.54   15.34 |  0.636   1.57  17.41  1.568  0.998   0.638  4.9e-13
   1.00 1.0e-01  1.0   91.81    2.38 |  0.264   3.78  42.85  1.567  0.415   0.638  3.0e-15

  Relativistic Helicity-Barrier Upper Critical Magnetization sigma_i^crit(sigma_eps, beta_i, tau):
    beta_i=0.10, tau= 1.0 (vAmax/c=0.845): se=0.30->si_c=0.102,  se=0.50->si_c=0.374,  se=0.65->si_c=0.964,  se=0.75->si_c=2.256
    beta_i=0.30, tau= 1.0 (vAmax/c=0.674): se=0.30->si_c=0.110,  se=0.50->si_c=0.499,  se=0.65->si_c=3.313,  se=0.75->no_LC(vAmax=0.674)
    beta_i=0.10, tau=10.0 (vAmax/c=0.905): se=0.30->si_c=0.100,  se=0.50->si_c=0.350,  se=0.65->si_c=0.821,  se=0.75->si_c=1.598
    beta_i=0.30, tau=10.0 (vAmax/c=0.776): se=0.30->si_c=0.103,  se=0.50->si_c=0.392,  se=0.65->si_c=1.121,  se=0.75->si_c=4.176

[SECTION 3] Result 3: Anisotropic Cascade, Viscous Heating & Time-Matched Gorbunov+25 Audit
  3A. Anisotropic Alfvén/KAW Cascade Swing at beta_i=10, T_i/T_e=1:
    NR (th_e=1e-3)             | Iso= 8.974, Mir(+0.05,+0.05)=19.105, Mir(+0.07,+0.03)=21.482 (2.39x), FH(-0.10,0)=5.228, FH(-0.07,-0.07)=2.734 | swing=7.86x (poy<6.2e-10)
    Semirel ref (th_e=19.13)   | Iso= 2.017, Mir(+0.05,+0.05)= 2.098, Mir(+0.07,+0.03)= 2.161 (1.07x), FH(-0.10,0)=1.658, FH(-0.07,-0.07)=1.358 | swing=1.59x (poy<1.7e-11)
    Hot RIAF (th_e=91.81)      | Iso= 0.900, Mir(+0.05,+0.05)= 0.963, Mir(+0.07,+0.03)= 0.980 (1.09x), FH(-0.10,0)=0.760, FH(-0.07,-0.07)=0.733 | swing=1.34x (poy<1.4e-11)

  Origin of erroneous '2.109' (NOT in arXiv:2410.02872v2):
    Eq.(8) at inconsistent t=0 temps (th_i=1/96, tau=1) + beta_i=10 + enthalpy rho_i/rho_e^R=4.9620: 2.1092
    Eq.(8) at Gorbunov t=0 rho_i0/rho_e0=3.30 + beta_i=10: 1.8411 (actual t/P0>=8 PIC range: 1.52-1.97)

  3B. Relativistic Instability-Pinned Viscous Heating Ratio Q_{V,i}/Q_{V,e} (Mirror vs Rel. Electron Whistler):
     bi      si  tau   th_e | Del_i,Mir   bi*Di | Del_e,Wh   be*De | QV_i/QV_e Sharma07
   10.0 2.0e-07  1.0   0.00 |    0.1694  1.6940 |   0.0624  0.6243 |     2.713     3.00
   10.0 2.1e-03  1.0  19.13 |    0.1773  1.7694 |   0.1216  1.1809 |     1.498     3.00
   10.0 1.0e-02  1.0  91.81 |    0.1912  1.8963 |   0.1834  1.7560 |     1.080     3.00
   10.0 2.0e-07 10.0   0.00 |    0.1664  1.6639 |   0.2793  0.2793 |     5.957     9.49
   10.0 1.0e-02 10.0   9.18 |    0.1738  1.7251 |   0.4397  0.3989 |     4.324     9.49
   10.0 3.0e-02 10.0  27.54 |    0.1872  1.8377 |   0.4950  0.4442 |     4.137     9.49
    5.0 1.0e-02 10.0   4.59 |    0.2747  1.3650 |   0.6626  0.2885 |     4.732     9.49
    5.0 5.0e-02 10.0  22.95 |    0.3014  1.4688 |   0.7365  0.3161 |     4.646     9.49
   30.0 1.0e-02 10.0  27.54 |    0.0920  2.7358 |   0.2575  0.7275 |     3.760     9.49

  3C. Time-Matched Comparison with Gorbunov et al. (2025, arXiv:2410.02872v2) at t/P_0 in [8.5, 14.0]:
  t/P0    bi  tau  th_i  th_e ri/re |  PIC  Eq8 fvPIC AvPIC | KAWiso KAWmir     poy  fe_S QVi/e | 3ch(0) 3ch(1) 3ch(2)
   8.5  4.89 1.93 0.132   126  3.46 | 1.93 1.78  0.22  2.45 |  0.631  0.729 6.9e-12 0.228 1.728 |  0.881  1.531  1.861
  10.5  9.15 2.15 0.237   202  3.13 | 1.83 1.80  0.26  2.12 |  0.863  0.855 7.5e-12 0.249 1.521 |  0.992  1.533  1.784
  11.4  3.11 2.23 0.343   282  2.91 | 1.62 1.58  0.24  2.26 |  0.355  0.459 4.8e-12 0.259 1.913 |  0.658  1.266  1.582
  12.0  7.97 2.16 0.429   365  2.67 | 1.66 1.69  0.25  1.92 |  0.634  0.665 8.0e-12 0.279 1.528 |  0.820  1.333  1.575
  13.0  9.02 2.13 0.563   485  2.48 | 1.65 1.66  0.34  1.92 |  0.618  0.647 5.5e-12 0.292 1.480 |  0.859  1.305  1.505
  14.0  4.42 2.04 0.759   683  2.26 | 1.57 1.52  0.27  2.09 |  0.374  0.483 4.7e-12 0.310 1.714 |  0.690  1.181  1.414
  At t=10.5 P0: KAW_iso Qi/Qe = 0.517 (K_casc=3), 0.863 (K_casc=5.98), 1.153 (K_casc=10) [all < PIC 1.83]
  At t=10.5 P0: gamma=0+ mirror boundaries Del_i=0.1022, Del_e=0.2215 -> QV(Mir/Mir)=1.031, QV(Mir/Wh)=1.521 (vs PIC Axy_i/Axy_e=2.12, Sharma07=4.40)

[SECTION 4] Result 4: Collisionless Equilibration Channels & Critical Accretion Rate
  4A-i. Full sigma_i Sweep of Relativistic EM Finite-beta LHDI at (beta_i=0.20, tau=1, rho_i/L_n=1):
    sigma_i     th_i    th_e rhoi/re |  ky*rhoi  wr/w_LH  gam/wLH  gam/Oci
    1.0e-05 1.00e-06   0.002   42.75 |    57.63   0.2936   0.0697   2.9780
    1.0e-03 1.00e-04   0.184   34.85 |    32.08   0.2339   0.0397   1.3833
    2.0e-03 2.00e-04   0.367   29.58 |    22.50   0.2170   0.0351   1.0396
    5.0e-03 5.00e-04   0.918   21.26 |    16.17   0.2042   0.0324   0.6881
    1.0e-02 1.00e-03   1.836   15.56 |    11.84   0.2006   0.0315   0.4905
    2.0e-02 2.00e-03   3.672   11.13 |     8.47   0.1994   0.0312   0.3475
    3.0e-02 3.00e-03   5.508    9.11 |     6.93   0.1992   0.0312   0.2839
    5.0e-02 5.00e-03   9.181    7.07 |     5.37   0.1991   0.0311   0.2199
    1.0e-01 1.00e-02  18.362    5.00 |     3.80   0.1990   0.0311   0.1555
    2.0e-01 2.00e-02  36.723    3.54 |     2.69   0.1990   0.0311   0.1100
    5.0e-01 5.00e-02  91.808    2.24 |     1.70   0.1990   0.0311   0.0696

  4A-ii. Parameter-Space Survey of Relativistic EM Finite-beta LHDI (NR vs low-sigma vs sigma_i >= 0.05):
     bi      si  tau rhoi/Ln    th_e |  ky*rhoi  wr/w_LH  gam/wLH  gam/Oci
   0.05 1.0e-05  1.0    1.00    0.00 |    57.73   0.2496   0.0811   3.4748
   0.05 1.0e-02  1.0    1.00    0.46 |    14.33   0.1188   0.0231   0.6390
   0.05 5.0e-02  1.0    1.00    2.30 |     6.00   0.1095   0.0210   0.2937
   0.05 2.0e-01  1.0    1.00    9.18 |     3.03   0.1085   0.0208   0.1469
   0.20 1.0e-05  1.0    1.00    0.00 |    57.63   0.2936   0.0697   2.9780
   0.20 2.0e-03  1.0    1.00    0.37 |    22.50   0.2170   0.0351   1.0396
   0.20 1.0e-02  1.0    1.00    1.84 |    11.84   0.2006   0.0315   0.4905
   0.20 2.0e-02  1.0    1.00    3.67 |     8.47   0.1994   0.0312   0.3475
   0.20 5.0e-02  1.0    1.00    9.18 |     5.37   0.1991   0.0311   0.2199
   0.20 2.0e-01  1.0    1.00   36.72 |     2.69   0.1990   0.0311   0.1100
   0.50 1.0e-05  1.0    1.00    0.00 |    57.44   0.3907   0.0392   1.6712
   0.50 1.0e-02  1.0    1.00    4.59 |    11.11   0.3317   0.0235   0.2341
   0.50 5.0e-02  1.0    1.00   22.95 |     3.40   0.2872   0.0230   0.1027
   0.50 2.0e-01  1.0    1.00   91.81 |     1.70   0.2871   0.0231   0.0516
   1.00 1.0e-05  1.0    1.00    0.01 |    83.65   0.4370   0.0227   0.9607
   1.00 1.0e-02  1.0    1.00    9.18 |     9.53   0.5268   0.0116   0.0819
   1.00 5.0e-02  1.0    1.00   45.90 |     4.26   0.5116   0.0127   0.0403
   1.00 2.0e-01  1.0    1.00  183.62 |     2.13   0.5085   0.0129   0.0203
   3.00 5.0e-02  1.0    0.50  137.71 |     0.44   0.0565   0.0000   0.0001
   0.50 1.0e-05 10.0    1.00    0.00 |    70.32   0.3936   0.0659   2.8240
   0.50 1.0e-02 10.0    1.00    0.46 |    17.46   0.1408   0.0203   0.5602
   0.50 5.0e-02 10.0    1.00    2.30 |     8.85   0.1238   0.0168   0.2351
   0.50 2.0e-01 10.0    1.00    9.18 |     4.47   0.1225   0.0165   0.1168
   0.50 1.0e-05 10.0    0.50    0.00 |    70.32   0.1903   0.0173   0.7425
   0.50 1.0e-02 10.0    0.50    0.46 |    17.46   0.0684   0.0053   0.1474
   0.50 5.0e-02 10.0    0.50    2.30 |     8.85   0.0601   0.0044   0.0619
   0.50 2.0e-01 10.0    0.50    9.18 |     4.47   0.0595   0.0043   0.0307
   2.00 1.0e-05 10.0    0.50    0.00 |    70.20   0.2528   0.0113   0.4810
   2.00 5.0e-02 10.0    0.50    9.18 |     6.55   0.1394   0.0059   0.0414
   2.00 2.0e-01 10.0    0.50   36.72 |     3.27   0.1393   0.0059   0.0207
  => Exact UR scaling gam(0.05)/gam(0.20) = 1.9996 (pred 2.000); ALL tested sigma_i >= 0.05 satisfy gam/Oci < 0.30: PASSED

  4A-iii. Exact LHDI Crossover Magnetization sigma_i where gamma/Omega_ci = 1.00 and 0.30:
    bi=0.05, tau= 1.0, r/Ln=1.0 | gam=1.00 -> si=0.0039 (th_i=9.83e-05, th_e=0.18) | gam=0.30 -> si=0.0463 (th_i=1.16e-03, th_e=2.13)
    bi=0.20, tau= 1.0, r/Ln=1.0 | gam=1.00 -> si=0.0022 (th_i=2.18e-04, th_e=0.40) | gam=0.30 -> si=0.0270 (th_i=2.70e-03, th_e=4.95)
    bi=0.50, tau= 1.0, r/Ln=1.0 | gam=1.00 -> si=0.0003 (th_i=7.11e-05, th_e=0.13) | gam=0.30 -> si=0.0064 (th_i=1.60e-03, th_e=2.94)
    bi=0.50, tau=10.0, r/Ln=1.0 | gam=1.00 -> si=0.0030 (th_i=7.45e-04, th_e=0.14) | gam=0.30 -> si=0.0313 (th_i=7.82e-03, th_e=1.44)
    bi=0.50, tau=10.0, r/Ln=0.5 | gam=1.00 -> NEVER (NR max=0.742) | gam=0.30 -> si=0.0023 (th_i=5.73e-04, th_e=0.11)
    bi=2.00, tau=10.0, r/Ln=0.5 | gam=1.00 -> NEVER (NR max=0.446) | gam=0.30 -> si=0.0005 (th_i=5.42e-04, th_e=0.10)

  4B. Relativistic Parallel & Oblique Firehose Transfer (1.15*|A_crit|) & Critical Accretion Rate mdot_crit:
     bi      si  tau   th_e |  |Dp|  eta_p   eres nup/Oin |  |Do|  eta_o nuo/Oin | md_c(dom)    C_M87
    5.0 1.0e-04 10.0   0.05 | 0.258 0.0005 0.0000  0.0027 | 0.282 0.0020  0.0132 |  3.52e-08 7.76e-02
    5.0 1.0e-02 10.0   4.59 | 0.266 0.0095 0.0000  0.0578 | 0.284 0.0025  0.0166 |  2.85e-04 2.03e-04
    5.0 1.0e-01 10.0  45.90 | 0.293 0.0414 0.0000  0.2828 | 0.292 0.0050  0.0342 |  2.29e-03 1.50e-05
    5.0 1.0e-01  1.0 459.04 | 0.262 0.2216 0.1409  1.3195 | 0.292 0.0379  0.2574 |       inf 0.00e+00
   10.0 1.0e-02  1.0  91.81 | 0.146 0.0849 0.0062  0.2568 | 0.144 0.0136  0.0408 |       inf 0.00e+00
   10.0 1.0e-02 10.0   9.18 | 0.167 0.0103 0.0000  0.0363 | 0.145 0.0023  0.0070 |  7.19e-05 9.72e-05
   15.0 1.0e-02 10.0  13.77 | 0.129 0.0097 0.0000  0.0256 | 0.098 0.0025  0.0049 |  7.91e-05 6.24e-05
   30.0 1.0e-02 10.0  27.54 | 0.075 0.0228 0.0000  0.0337 | 0.051 0.0031  0.0030 |  1.07e-04 2.82e-05

  4C. Exact Stepney-Guilbert Coulomb vs Inflow & Critical Accretion Rate for M87* & Sgr A*:
    bi= 0.5, si= 0.01, tau=30.0 (th_e= 0.153): nuC/Oin(1e-8)=1.388e-04, nuC/Oin(1e-6)=1.388e-02, mdot_(C=Oin)=7.21e-05
    bi= 0.5, si= 0.01, tau=10.0 (th_e= 0.459): nuC/Oin(1e-8)=2.832e-05, nuC/Oin(1e-6)=2.832e-03, mdot_(C=Oin)=3.53e-04
    bi= 0.5, si= 0.10, tau=10.0 (th_e= 4.590): nuC/Oin(1e-8)=2.029e-06, nuC/Oin(1e-6)=2.029e-04, mdot_(C=Oin)=4.93e-03
    bi= 5.0, si= 0.01, tau=10.0 (th_e= 4.590): nuC/Oin(1e-8)=2.029e-06, nuC/Oin(1e-6)=2.029e-04, mdot_(C=Oin)=4.93e-03
    bi=10.0, si= 0.01, tau=10.0 (th_e= 9.181): nuC/Oin(1e-8)=9.716e-07, nuC/Oin(1e-6)=9.716e-05, mdot_(C=Oin)=1.03e-02

[SECTION 5] Numerical Convergence Checks (Baseline vs Refined Quadrature & Grid)
  Conv 1 (Barnes bi=10,th_i=1/96, (32,20)->(52,32)): f_eS = 0.1501263 -> 0.1501263 (diff=5.92e-10)
  Conv 2 (Helicity barrier bi=0.1,si=0.3, (38,28,18)->(60,44,28)): Rmax = 2.14118 -> 2.14840 (rel=3.36e-03)
  Conv 3a (Aniso cascade bi=10,th_i=1/96 Mir, (40,30,18)->(64,44,28)): Qi/Qe = 2.16071 -> 2.15768 (rel=1.41e-03)
  Conv 3b (Time-matched Gorbunov t=10.5 Iso, (36,28,18)->(60,40,26)): Qi/Qe = 0.86294 -> 0.86372 (rel=9.03e-04, poy=1.2e-11)
  Conv 4a (EM-LHDI bi=0.2,si=0.05, (28,14)->(48,24)): W = 0.580654+0.090866j -> 0.580632+0.090846j (rel=4.91e-05)
  Conv 4b (EM-LHDI bi=0.2,si=0.01, (28,14)->(48,24)): W = 0.527399+0.082852j -> 0.527440+0.082841j (rel=8.00e-05)

============================================================================================
ALL ASSERTIONS PASSED! Total verification runtime: 42.84 s
============================================================================================
```

## Sources

Every source below was opened and verified directly during this investigation:

1. **Blackman, E. G. & Lebedev, S. V. (2022)**, *Persistent mysteries of jet engines, formation, propagation, and particle acceleration: have they been addressed experimentally?*, New Astron. Rev. 95, 101661 (Sec. 2.3). arXiv:2009.08057 — <https://arxiv.org/abs/2009.08057>
2. **Event Horizon Telescope Collaboration (2022)**, *First Sagittarius A\* Event Horizon Telescope Results. V. Testing Astrophysical Models of the Galactic Center Black Hole*, ApJL 930, L16 (Sec. 2.3 & Sec. 6.2). arXiv:2311.09478 — <https://arxiv.org/abs/2311.09478>
3. **Gorbunov, E. A., Bacchini, F., Zhdankin, V., Werner, G. R., Begelman, M. C. & Uzdensky, D. A. (2025)**, *First-principles Measurement of Ion and Electron Energization in Collisionless Accretion Flows*, ApJL 982, L28 (Sec. 2.2, Sec. 3–4, Figs. 1–4, Eq. 8). arXiv:2410.02872v2 — <https://arxiv.org/abs/2410.02872v2>
4. **Mizuno, Y. (2022)**, *GRMHD Simulations and Modeling for Jet Formation and Acceleration Region in AGNs*, Universe 8, 85 (Sec. 4–7). arXiv:2201.12608 — <https://arxiv.org/abs/2201.12608>
5. **Schekochihin, A. A., Cowley, S. C., Dorland, W., Hammett, G. W., Howes, G. G., Quataert, E. & Tatsuno, T. (2009)**, *Astrophysical Gyrokinetics: Kinetic and Fluid Turbulent Cascades in Magnetized Weakly Collisional Plasmas*, ApJS 182, 310 (Sec. 6.2, Eq. 190). arXiv:0704.0044 — <https://arxiv.org/abs/0704.0044>
6. **Sharma, P., Quataert, E., Hammett, G. W. & Stone, J. M. (2007)**, *Electron Heating in Hot Accretion Flows*, ApJ 667, 714. arXiv:astro-ph/0703572 — <https://arxiv.org/abs/astro-ph/0703572>
7. **Howes, G. G. (2010)**, *A prescription for the turbulent heating of astrophysical plasmas*, MNRAS 409, L104. arXiv:1009.4212 — <https://arxiv.org/abs/1009.4212>
8. **Sironi, L. & Narayan, R. (2015)**, *Electron Heating by the Ion Cyclotron Instability in Collisionless Accretion Flows. I.*, ApJ 800, 88. arXiv:1411.5685 — <https://arxiv.org/abs/1411.5685>
9. **Kunz, M. W., Abel, I. G., Klein, K. G. & Schekochihin, A. A. (2018)**, *Astrophysical gyrokinetics: Turbulence in pressure-anisotropic plasmas at ion scales and beyond*, J. Plasma Phys. 84, 715840201. arXiv:1712.02269 — <https://arxiv.org/abs/1712.02269>
10. **Kawazura, Y., Schekochihin, A. A., Barnes, M., TenBarge, J. M., Tong, Y., Klein, K. G. & Dorland, W. (2020)**, *Ion versus electron heating in compressively driven astrophysical gyrokinetic turbulence*, Phys. Rev. X 10, 041050. arXiv:2004.04922 — <https://arxiv.org/abs/2004.04922>
11. **Zhdankin, V. (2021)**, *Particle Energization in Relativistic Plasma Turbulence: Solenoidal versus Compressive Driving*, ApJ 922, 172. arXiv:2106.00743 — <https://arxiv.org/abs/2106.00743>
12. **Arzamasskiy, L., Kunz, M. W., Squire, J., Quataert, E. & Schekochihin, A. A. (2023)**, *Kinetic Turbulence in Collisionless High-Beta Plasmas*, Phys. Rev. X 13, 021014. arXiv:2207.05189 — <https://arxiv.org/abs/2207.05189>
13. **Wong, G. N. & Arzamasskiy, L. (2023)**, *Balanced Turbulence and the Helicity Barrier in Black Hole Accretion*, ApJ 977, 173 (2024). arXiv:2312.16172 — <https://arxiv.org/abs/2312.16172>
14. **Satapathy, K., Psaltis, D. & Özel, F. (2024)**, *The Origin of the Slow-to-Alfvén Wave Cascade Power Ratio and its Implications for Particle Heating in Accretion Flows*, ApJ 969, 100. arXiv:2402.14089 — <https://arxiv.org/abs/2402.14089>
15. **Salas, L. D. S., Markoff, S., Chatterjee, K., Liska, M., Davelaar, J., Yoon, D. & Porth, O. (2024)**, *Two-temperature treatments in magnetically arrested disk GRMHD simulations more accurately predict light curves of Sagittarius A\** (Stepney & Guilbert 1983 Coulomb equation). arXiv:2411.09556 — <https://arxiv.org/abs/2411.09556>
16. **Chael, A. (2025)**, *Survey of Radiative, Two-Temperature Magnetically Arrested Simulations of the Black Hole M87\* I: Turbulent Electron Heating*. arXiv:2501.12448 — <https://arxiv.org/abs/2501.12448>
17. **Schwarz, G., Adkins, T., Meyrand, R. & Squire, J. (2025)**, *Turbulent heating in collisionless low-beta plasmas: imbalance, Landau damping, and electron-ion energy partition*. arXiv:2504.16177 — <https://arxiv.org/abs/2504.16177>
18. **OpenRSI Physics Commons Issue #10085** (`Schuture`, 2026-12-27, including the 2026-12-27 review comment) — <https://github.com/OpenRSI-Foundation/physics-commons/issues/10085>
19. **OpenRSI Physics Commons Issue #11950** (2026-12-28, including the 2026-12-29 review comment) — <https://github.com/OpenRSI-Foundation/physics-commons/issues/11950>

## Comparison with known results

| Topic / Previous Work | Previous Result or Limitation | This Work (Confirmation, Correction, or New Advance) |
|---|---|---|
| **2026-12-27 Review Comment on Physics Commons Issue #10085** | Already identified the weakly damped $\delta B_\parallel$-dominated aperiodic slow/Barnes-mode roots at $\beta_i=10, \tau=1$: $\omega/(k_\parallel v_{ti}) \approx -0.053i$ ($\theta_e=0.001$) and $-0.046i$ ($\theta_e=19.13$), with estimated low-frequency electron shares $\approx 0.02$ and $\approx 0.16$ (correcting Issue #10085's spurious $0.26\text{--}0.75$). | **Confirms and refines** those estimates: the review's $\approx 0.02$ and $\approx 0.16$ match the pure-TTD limit ($0.02283, 0.15945$), while full Vlasov–Maxwell with quasineutral $\delta E_\parallel$ refines the roots and shares to $-0.053121i$ ($f_{e,S}=0.01117$) and $-0.045286i$ ($f_{e,S}=0.15013$). **Novel beyond the review comment:** closed-form Maxwell–Jüttner Bessel moment identities & $O(G)$ dispersion/partition Eqs. (7–13) (matching VM to $2.4\times 10^{-6}\text{--}5.5\times 10^{-3}$), asymptotic law $(Q_e/Q_i)_{S,\rm TTD} = 1.880(T_e/T_i)\sqrt{\theta_i}$, systematic $(\beta_i, \theta_i, \theta_e, T_i/T_e)$ dependence (rising to $f_{e,S}=0.28\text{--}0.42$ at $\theta_i=0.05\text{--}0.25, \tau=1$), finite-$k_\perp$ / anisotropic diagnostics, and relativistic mirror boundary $\Lambda_{\rm mirror}^{\rm rel}=0$. |
| **Compressive slow/Barnes heating in literature** (Schekochihin et al. 2009; Kawazura et al. 2020; Satapathy et al. 2024) | Nonrelativistic isothermal fluid electrons give $f_{e,S}=0$ (100% ion heating from compressive slow-mode cascade). | Replaces $f_{e,S}=0$ with the closed-form semirelativistic slow-mode partition Eq. (13) and scaling Eq. (15), showing $f_{e,S}$ depends on $\sqrt{\theta_i}(T_e/T_i)$ independently of $m_i/m_e$ once $\theta_e \gg 1$, reaching $0.23\text{--}0.31$ at Gorbunov+25 turbulent states and $0.05\text{--}0.42$ across hot inner RIAFs. |
| **Imbalanced low-$\beta_i$ helicity barrier** (Schwarz et al. 2025 `2504.16177`; Wong & Arzamasskiy 2023 `2312.16172`) | Nonrelativistic KREHM gives a $\sigma_i$-independent half-plane $\beta_e > \beta_e^{\rm crit} \propto (m_e/m_i)\sigma_\varepsilon^{-2}$; GRMHD subgrid model applied barrier suppression up to $\sigma \sim 1$. | Shows light-cone pinning ($v_{\rm ph,max}\approx c$) plus electron-FLR collapse replaces the half-plane with a bounded wedge having upper critical magnetization $\sigma_i^{\rm crit}(\sigma_\varepsilon, \beta_i, \tau) \approx 0.10$ ($\sigma_\varepsilon=0.3$) to $0.35\text{--}0.50$ ($\sigma_\varepsilon=0.5$) and asymptotic Alfvén ceiling $v_{A,\max}/c = [1+2\beta_i(1+\tau^{-1})]^{-1/2}$. |
| **Pressure-anisotropic cascade, viscous heating & Gorbunov et al. (2025, `2410.02872v2`)** (Sharma et al. 2007; Kunz et al. 2018; Arzamasskiy et al. 2023; Issues #10085 & #11950) | Kunz+18 ($\theta_e\ll 1$) found strong anisotropy swing; Sharma+07 found $Q_{V,i}/Q_{V,e}\approx 3\sqrt{\tau}$; Issues #10085 & #11950 evaluated Gorbunov+25 Eq. (8) at inconsistent $t=0$ temperatures + $\beta_i=10$ + enthalpy $\rho_i/\rho_e^{\rm R}=4.962$ to get a spurious `2.109` (not in `2410.02872v2`). | Compresses Kunz+18's cascade swing $5\times$ ($7.86\times \to 1.59\times$ at $\theta_e=19.13$, $1.34\times$ at $\theta_e=91.81$) and reduces Sharma+07's viscous ratio to $1.498$ ($\tau=1, \theta_e=19.13$) and $3.76\text{--}4.73$ ($\tau=10$). **Withdraws** the `2.109` / "within 2.5%" / `2.16–2.53` reconciliation; at time-matched `2410.02872v2` states ($t/P_0=8.5\text{--}14.0$, $Q_i/Q_e^{\rm PIC}=1.57\text{--}1.93$), linear KAW cascade alone strongly underpredicts PIC ($0.36\text{--}0.86$), relativistic viscous $Q_{V,i}/Q_{V,e}=1.48\text{--}1.91$ tracks PIC $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle=1.92\text{--}2.45$ much better than Sharma+07 ($4.2\text{--}4.5$), and even three-channel thermal closures ($0.66\text{--}0.99$ at $P_S/P_A=0$; $1.18\text{--}1.86$ at $P_S/P_A=1\text{--}2$) fall short at late times—quantifying the role of nonthermal tails, mirror overshoot, and channel-flow reconnection. |
| **Begelman & Chiueh (1988) LHDI equilibration** | Proposed unmagnetized-ion ($\gamma \gg \Omega_{ci}$) LHDI waves couple ions and electrons faster than Coulomb collisions in RIAFs. | Relativistic EM finite-$\beta_i$ LHDI dispersion proves ultrarelativistic mass-ratio cancellation $\gamma_{\rm LHDI}/\Omega_{ci} = (\rho_i/L_n)^2(\beta_i\sigma_i)^{-1/2} g(\beta_i,\tau)$. Restricts $\gamma_{\rm LHDI}/\Omega_{ci} < 0.30$ strictly to $\sigma_i \ge 0.05$ (tested $\beta_i \ge 0.05, \rho_i/L_n \le 1$); at lower $\sigma_i$, $(\beta_i=0.2, \tau=1, \rho_i/L_n=1)$ rises to $0.348$ ($\sigma_i=0.02$), $0.491$ ($0.01$), and $1.040$ ($0.002$), crossing $0.30$ at $\sigma_i=0.0270$ ($\theta_e=4.95$) and $1.00$ at $\sigma_i=0.0022$ ($\theta_e=0.40$). Unmagnetized-ion LHDI is thus broken at $\sigma_i \ge 0.05$ (or $\rho_i/L_n \le 0.5$ at $\beta_i \ge 0.5$), while persisting only in weakly magnetized, subrelativistic-electron ($\theta_e \le 0.40$) steep gradients. |
| **Firehose equilibration & Coulomb crossover** (Sironi & Narayan 2015; Arzamasskiy et al. 2023; Issue #10085 Review Comment Item 2) | Firehose ($\Delta_i < 0$) transfer was uncomputed in semirelativistic RIAFs; Issue #10085 lacked an explicit $\dot{m}_{\rm crit}$ Coulomb crossover. | Quantifies parallel and oblique firehose transfer: zero linear electron cyclotron resonance at $\tau=10$ ($\nu_o/\Omega_{\rm in} \le 0.034 \ll 1$, preserving two-temperature RIAFs; cyclotron resonance activates only at $\tau\sim 1, \theta_e \gtrsim 90$). Derives $M$- and $R$-independent Stepney–Guilbert invariant $\nu_{\rm Coul}/\Omega_{\rm in}$ and explicit $\dot{m}_{\rm crit}$ separating M87* ($\dot{m}=10^{-6}$) and Sgr A* ($\dot{m}=10^{-8}$) regimes. |
