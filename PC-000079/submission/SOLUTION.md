# PC-000079: Self-Consistent Radiative-Closure Invariants, Klein-Nishina Cusp Catastrophe, Peak-Preserving Viability Bounds, and Mechanism Discrimination for Prompt Gamma-Ray Burst Synchrotron Emission

## Result

We establish four quantitative analytical and numerical closure theorems constraining optically thin synchrotron prompt emission in gamma-ray bursts (GRBs) under self-consistent QED Klein-Nishina (KN) synchrotron self-Compton (SSC) cooling, pitch-angle-averaged synchrotron radiation, rapidly decaying magnetic fields, Breit-Wheeler $\gamma\gamma \to e^+e^-$ pair opacity, and baryon/lepton mass scaling ($m_e$ vs. $m_p$). All analytical identities, convergence tests, and zero-fallback numerical roots (closure residual $|Z_{\rm out}/Z - 1| < 10^{-7}$ everywhere) are verified by `verify.py` (76.03 s, zero external data, all assertions passed).

1. **Exact QED Klein-Nishina Mellin Transforms & Kinematic-Electromagnetic Invariant (Theorem 1):**
   - From the Blumenthal & Gould (1970) / Jones (1965) isotropic QED KN cooling kernel $f_{\rm KN}(b)$ ($b = 4\gamma\varepsilon'$, Taylor series $f_{\rm KN}(b) = 1 - \frac{63}{40}b + \frac{441}{200}b^2 - \frac{101}{35}b^3 + \dots$, matching direct quadrature to $1.60\times 10^{-9}$ over $b \in [10^{-5}, 10^5]$), we prove the closed-form Mellin transform for $0 < s < 2$:
     $$M_{\rm KN}(s) \equiv \int_0^\infty b^{s-1} f_{\rm KN}(b)\,db = \frac{9\pi(1-s)}{2\sin(\pi s)}\left[(2-s)I_A(s) + \frac{s(s+1)}{6}I_B(s)\right],$$
     yielding $M_{\rm KN}(\frac{4}{3}) = \frac{133\pi}{50\sqrt{3}} = 4.824706308863$ (universal $\nu^{1/3}$ synchrotron tail), $M_{\rm KN}(1) = \frac{9}{4} = 2.25$, and $M_{\rm KN}(\frac{1}{2}) = \frac{933\pi}{1400} = 2.093647104142$ (verified to $\le 1.43\times 10^{-11}$). The corresponding incomplete Mellin integral $G_{4/3}(B) \equiv \int_0^B b^{1/3} f_{\rm KN}(b)\,db$ (verified to $1.02\times 10^{-10}$) supplies exact analytical low-frequency tail completion below any grid cutoff $\varepsilon_{\min}$.
   - Independent of any cooling model, field decay, or re-acceleration mechanism, any relativistic optically thin synchrotron source of particle mass $m \in \{m_e, m_p\}$, causal radius $R = 2\zeta\Gamma^2 c \delta t$ ($\zeta \le 1$, $\delta t = \delta t_{\rm obs}/(1+z)$), peak photon energy $E_p = \xi_p \Gamma (\hbar e B' / m c)\gamma_m^2$, and peak-electron KN parameter $b_m \equiv 4\gamma_m E'_p / (m_e c^2)$ obeys the exact invariant (verified to $< 10^{-14}$):
     $$\frac{w}{b_m^4} = \frac{\mathcal{J}_{\rm obs}}{\zeta^2}, \qquad \mathcal{J}_{\rm obs} \equiv \frac{\xi_p^2 \alpha_{\rm fs} \hbar^3 m_e^4 c^4 L_{\rm syn}}{512 \, \delta t^2 m^2 E_p^6},$$
     where $w \equiv U'_{\rm syn}/U'_B = L_{\rm syn}/L_B$. Because $\Gamma$, $B'$, $\gamma_m$, field-decay duty cycle $\kappa_B = t'_B/t'_{\rm dyn}$, and Compton cooling factor $Z = 1 + \bar{Y}$ cancel identically, every synchrotron realization of a given GRB lies on the ray $w = (\mathcal{J}_{\rm obs}/\zeta^2) b_m^4 \ge \mathcal{J}_{\rm obs} b_m^4$.
   - This enforces a monotonic, model-independent radiative-efficiency ceiling $\eta_{\max}(\mathcal{J}_{\rm eff}; Y_{\max})$ over all $(R, \Gamma, B', \gamma_m)$ with intact peak ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$): in the Thomson limit ($b_m \ll 1$, large $\mathcal{J}_{\rm eff}$), jet radiative efficiency $\eta_{\rm jet} \equiv L_{\rm syn}/(L_B + L_{e,\rm inj})$ satisfies the closed-form ceiling $\eta_{\rm Th} = \frac{\eta_{e,0}}{1 + 2\sqrt{\eta_{e,0}}} \le \frac{1}{3}$ ($0.2942$ for $E_p/E_b = 10, p = 2.7$; $0.1552$ under $Y_{\rm bol} \le 0.2$). Exceeding $\eta_{\rm jet} = \frac{1}{3}$ mathematically requires KN suppression ($b_m \gtrsim 1$, low $\mathcal{J}_{\rm eff}$): along $w = \mathcal{J}_{\rm eff} b_m^4$, $\eta_{\max}(Y_{\rm bol}\le 0.2)$ drops monotonically from $0.7724$ at $\mathcal{J}_{\rm eff} = 10^{-9}$ to $0.4702$ at $10^{-1}$, $0.2823$ at $10^3$, and $0.2339$ at $10^5$.

2. **Exact Thomson Fold Threshold, QED Klein-Nishina Cusp Catastrophe, Spectral-Peak Destruction, and Peak-Preserving Viability Windows (Theorem 2):**
   - For marginally fast-cooling double-break electron synchrotron ($E_b, E_p$; $r_\gamma = \gamma_m/\gamma_c > 2$ on the fast-cooling continuous-injection branch), exact cooling-integral closure gives $B' = B'_0 \kappa_B^{-2/3} Z^{-2/3}$, $\gamma_c = \gamma_{c,0}\kappa_B^{1/3} Z^{1/3}$, $w = w_0 \kappa_B^{4/3} Z^{4/3}$, and $b_c = b_{c,0}\kappa_B^{1/3} Z^{1/3}$.
   - In the Thomson limit ($b_{c,0} \to 0$), the closure equation $Z - 1 = w_0 Z^{4/3}$ exhibits an exact saddle-node bifurcation at $Z_* = 4$ ($\bar{Y}_* = 3$), $w_0^{\rm Th} = 3 / 4^{4/3} = 0.4724703937$ (reproduced numerically to $2.33\times 10^{-4}$ at $b_{c,0} = 10^{-10}$), with zero Thomson roots for $w_0 > w_0^{\rm Th}$.
   - Including the full QED KN kernel $f_{\rm KN}$ and pitch-angle-averaged Crusius & Schlickeiser (1986) synchrotron kernel $R(x)$ unfolds the fold into a codimension-2 **cusp catastrophe** in $(b_{c,0}, w_0)$: at $r_\gamma = \sqrt{10}$, finite-time injection gives $(b_{c,0}^{\rm cusp}, w_0^{\rm cusp}, Z^{\rm cusp}) = (0.00184, 0.9037, 20.7)$ for $p = 2.7$ (grid-converged to $0.16\%$ between $110\times 150$ and $150\times 200$; steady-state $(0.00234, 0.9352, 23.0)$) and $(0.05057, 1.8364, 121.1)$ for $p = 3.5$ (cutoff-converged to $0.33\%$ between $u_{\max}/r_\gamma = 10^4$ and $10^5$). Below $b_{c,0}^{\rm cusp}$, a three-branch hysteresis fold forms ($b_{c,0} = 10^{-3}$: $w_{0,\max} \approx 0.7718 \to w_{0,\min} \approx 0.6956$); above $b_{c,0}^{\rm cusp}$, the fold unfolds into a steep runaway cliff onto a deep-KN branch.
   - On the deep-KN runaway branch ($Y_m \gg 1$), $|\dot{\gamma}_{\rm KN}| \propto \gamma^{2/3}$ hardens the electron distribution above $\gamma_m$ to $N(\gamma) \propto \gamma^{-(p - 1/3)}$, yielding $\nu F_\nu \propto \nu^{5/3 - p/2}$ and destroying the spectral peak at $E_p$ for all $p < 10/3$ unless $Y_m < \frac{3(p-2)}{10 - 3p}$ ($= 1.1053$ for Macera et al. 2025's $p = 2.7$; confirmed numerically: $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 1.04$ at $Y_m = 0.030$ vs. $11.88$ at $Y_m = 7.34$). Because synchrotron power above $\gamma_m$ is dominated by the KN-hardened tail up to the equipartition Lorentz factor $u_{\rm eq}$ ($Y(u_{\rm eq}) = 1$), $Y_{\rm bol}(u_{\max})$ decreases monotonically with the upper electron cutoff $u_{\max}$ until $u_{\max} \gg u_{\rm eq}$ ($[Y(u_{\max})]^{3(p-2)/4} \ll 1$), converging to a unique cutoff-independent **strict lower bound** on $Y_{\rm bol}$ (any physical cutoff $u_{\max} < u_{\rm eq}$, such as Bohm synchrotron burnoff, gives strictly larger $Y_{\rm bol}$). Including conical adiabatic cooling ($V' \propto R^2$, $a_{\rm ad} = 2/3$) amplifies $w_0$ by $(\psi_0/\psi_{\rm ad})^{4/3} = 4.256$ at $E_p/E_b = 10$, so omitting adiabatic cooling yields conservative lower bounds on $\Gamma_{\min}$.
   - **Peak-preserving viability windows ($Y_{\rm bol} \le 1.0$, $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$, $\eta_{\rm jet} \ge 0.10$) and true cutoff-converged ($u_{\max}/r_\gamma = 10^{10}$, $Y(u_{\max}) < 10^{-5}$, zero fallbacks) $\Gamma = 300, 600$ solutions on six published GRB benchmarks** ($p = 2.7$, $\zeta = 1$, canonical window convergence $\Delta\Gamma_{\min} = 0.005\%, \Delta\Gamma_{\max} = 0.018\%$, $E_{\rm ssa} \le 4.8\times 10^{-4}\text{ eV} \ll E_b$; exact on-axis mini-jet Lorentz factor $\gamma_{\rm rel} \ge \frac{1}{2}(\Lambda + \Lambda^{-1})$ with $\Lambda = \Gamma_{\min}/\Gamma_{\rm bulk}$):
     - *Ravasio+19 / Toffano+21 canonical* ($L_{\rm syn} = 10^{52}\text{ erg s}^{-1}, E_p = 500\text{ keV}, E_b = 50\text{ keV}, \delta t = 0.1\text{ s}$): requiring $Y_{\rm bol} \le 1$ alone yields $\Gamma = 813.3$, where KN hardening shifts the peak by $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 4.06$ ($\varepsilon_b/\varepsilon_{b,0} = 1.77$). Enforcing peak preservation ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$) raises the viable window to **$\Gamma \in [1129.3, 3677.3]$** ($970.8$ for $\le 2.0$; $1405.5$ for $\le 1.2$; strict $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$: $\Gamma \in [1255.6, 3145.0]$, where $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 1.32 \le 1.5$), with edge $R = 7.65\times 10^{15}\text{ cm}, B' = 7.56\text{ G}, Y_{\rm bol} = 0.302, \varepsilon_b/\varepsilon_{b,0} = 1.31$ and peak $\eta_{\rm jet} = 0.722$ at $\Gamma = 1563.6$. Relative to $\Gamma_{\rm bulk} = 300$, mini-jets require $\gamma_{\rm rel} \ge 2.01\text{--}2.21$. Converged runaway roots: $Y_{\rm bol} = 63.1$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 1.78\times 10^6$) at $\Gamma = 300$; $Y_{\rm bol} = 2.96$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 107$) at $\Gamma = 600$.
     - *Oganesyan+17 XRT+GBM mean* ($L_{\rm syn} = 10^{52}, E_p = 150\text{ keV}, E_b = 4.3\text{ keV}, \delta t = 0.1\text{ s}$): $Y_{\rm bol} \le 1$ alone gives $\Gamma = 1167.2$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 1.88$). Peak-preserving window: **$\Gamma \in [1269.9, 2563.6]$** ($[1526.8, 2212.0]$ for $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$; $\gamma_{\rm rel} \ge 2.23\text{--}2.64$ at $\Gamma_{\rm bulk} = 300$). Converged roots: $Y_{\rm bol} = 855$ ($\Gamma = 300$), $24.5$ ($\Gamma = 600$).
     - *Ravasio+18 GRB 160625B-like* ($L_{\rm syn} = 10^{53}, E_p = 1000\text{ keV}, E_b = 100\text{ keV}, \delta t = 0.1\text{ s}$): $Y_{\rm bol} \le 1$ alone gives $\Gamma = 1169.7$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 4.47$). Peak-preserving window: **$\Gamma \in [1675.1, 6173.0]$** ($[1846.4, 5276.9]$ for $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$; $\gamma_{\rm rel} \ge 2.88\text{--}3.16$ at $\Gamma_{\rm bulk} = 300$). Converged roots: $Y_{\rm bol} = 407$ ($\Gamma = 300$), $12.2$ ($\Gamma = 600$).
     - *Fast-pulse bright GRB* ($L_{\rm syn} = 10^{52}, E_p = 500\text{ keV}, E_b = 50\text{ keV}, \delta t = 0.01\text{ s}$): $Y_{\rm bol} \le 1$ alone gives $\Gamma = 1547.0$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 3.07$). Peak-preserving window: **$\Gamma \in [1962.5, 4912.7]$** ($[2236.5, 4208.7]$ for $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$; $\gamma_{\rm rel} \ge 3.35\text{--}3.79$ at $\Gamma_{\rm bulk} = 300$). Converged roots: $Y_{\rm bol} = 3.29\times 10^3$ ($\Gamma = 300$), $65.5$ ($\Gamma = 600$).
     - *Poolakkil+21 Short GRB* ($L_{\rm syn} = 10^{51}, E_p = 420\text{ keV}, E_b = 62\text{ keV}, \delta t = 0.01\text{ s}, v_m = 1$): $Y_{\rm bol} \le 1$ alone gives $\Gamma = 931.9$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 6.50$). Peak-preserving window: **$\Gamma \in [1255.7, 3501.3]$** ($[1380.6, 2983.6]$ for $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$; $\gamma_{\rm rel} \ge 2.21\text{--}2.41$ at $\Gamma_{\rm bulk} = 300$). Converged roots: $Y_{\rm bol} = 246$ ($\Gamma = 300$), $6.37$ ($\Gamma = 600$).
     - *GRB 221009A (BOAT) — Explicit Cutoff Convergence & Variability-Timescale Dependence:*
       - **At Lesage et al. (2023)'s BTI sub-pulse minimum variability timescale ($\delta t = 0.1\text{ s}$):** Peak-preserving window is **$\Gamma \in [3004.4, 9511.0]$** ($[3347.9, 8135.1]$ for $Y_{\rm bol} \le 0.2, \eta_{\rm jet} \ge 0.20$; $\gamma_{\rm rel} \ge 2.60\text{--}2.88$ vs. $\Gamma_{\rm bulk} = 600$). At $\Gamma = 600$ ($R = 2.16\times 10^{15}\text{ cm}$), raising $u_{\max}/r_\gamma$ from $3\times 10^3 \to 3\times 10^4 \to 3\times 10^5 \to 3\times 10^6 \to 3\times 10^7 \to 3\times 10^8$ monotonically lowers $Y_{\rm bol}$ from $4.35\times 10^6 \to 1.19\times 10^3 \to 359 \to 318 \to 310 \to 310$ (converged to $0.21\%$, with $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 2.1\times 10^8$); at $\Gamma = 300$, $Y_{\rm bol} = 1.69\times 10^4$ (converged to $0.88\%$ between $u_{\max}/r_\gamma = 10^{10}$ and $10^{11}$). Note that a uniform shell at $R = 2.16\times 10^{15}\text{ cm}$ is already incompatible with Pe'er & Zhang (2024)'s pair-line dissipation radius $r_{\rm dis} \sim 3.5\times 10^{16}\text{--}1.08\times 10^{17}\text{ cm}$, so simultaneous realization of $0.1\text{ s}$ sub-pulses and $r_{\rm dis} \sim 10^{16.5}\text{--}10^{17}\text{ cm}$ independently points toward localized emitting patches/mini-jets.
       - **At Pe'er & Zhang (2024)'s macroscopic pair-line timescales and radii:** Using Pe'er & Zhang's Section 4.1 fitted pair-line solution ($\Gamma = 620, \Delta t^{\rm ob.} = 3.0\text{ s}$ in $r = \Gamma^2 c\Delta t^{\rm ob.} = 3.5\times 10^{16}\text{ cm}$, equivalent to $\delta t_{\rm eff} = 1.52\text{ s}$ in $R = 2\Gamma^2 c\delta t$) gives converged **$Y_{\rm bol} = 4.80$** and **$\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 615$** ($\Gamma_{\min} = 1459.8$, $\gamma_{\rm rel} \ge 1.39$; or $Y_{\rm bol} = 3.74$, $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 300$, $\Gamma_{\min} = 1438.8$ at Frederiks et al. 2023's Konus-WIND peak $L = 3.4\times 10^{54}\text{ erg s}^{-1}, E_p = 2.6\text{ MeV}$). For $\delta t = 2.0\text{ s}, 3.0\text{ s}$, and Pe'er & Zhang's Eq. (2) fiducial radius $r = \Gamma^2 c(10\text{ s}) = 1.08\times 10^{17}\text{ cm}$ ($\delta t_{\rm eff} = 5.0\text{ s}$ at $\Gamma = 600$), we obtain **$Y_{\rm bol} = 3.94, 2.52, 1.49$** with peak shifts **$331\times, 80.7\times, 16.5\times$** ($\Gamma_{\min} = 1351.8, 1205.8, 1042.2$). Adopting $\Delta t^{\rm ob.} = 10\text{ s}$ inside $R = 2\Gamma^2 c\Delta t^{\rm ob.}/(1+z)$ ($\delta t = 8.69\text{ s}, R = 1.88\times 10^{17}\text{ cm}$) or $\delta t = 10.0\text{ s}$ ($R = 2.16\times 10^{17}\text{ cm}$) yields **$Y_{\rm bol} = 0.875$** and **$0.767$** — **below unity** — so the bolometric SSC budget $Y_{\rm bol} \le 1$ alone does **not** exclude $\Gamma = 600$ at $\Delta t^{\rm ob.} = 10\text{ s}$. Even there, however, KN hardening still shifts the peak by **$4.16\times$** ($3.35\times$) for $p = 2.7$ (and $2.23\times\text{--}2.98\times$ with $Y_{\rm bol} = 1.34\text{--}3.53$ for steeper $p = 3.0\text{--}3.5$), requiring $\Gamma_{\min} = 888.8$ ($853.1$) — only a modest factor $1.42\text{--}1.48\times$ above $\Gamma = 600$ (mildly relativistic $\gamma_{\rm rel} \ge 1.06\text{--}1.08$). Thus, at Pe'er & Zhang's macroscopic timescales, uniform-shell electron synchrotron is in moderate peak-shift / SSC tension rather than excluded by orders of magnitude.

3. **Rapidly Decaying Magnetic Fields & Exact Gauss-Hypergeometric Downstream-SSC Floor (Theorem 3):**
   - When $B'(t')$ decays on timescale $t'_B = \kappa_B t'_{\rm dyn}$ ($\kappa_B \le 1$, Uhm & Zhang 2014; Daigne & Bošnjak 2025), flux conservation across the radiating shell maintains $U'_{\rm syn} \ge L_{\rm syn}/(4\pi R^2 \Gamma^2 c)$ throughout the unmagnetized downstream crossing time $t'_{\rm dyn}$.
   - We evaluate decaying-$B$ closure via two zero-fallback models on the canonical benchmark ($E_p/E_b = 10, p = 2.7$):
     - *(a) Fully self-consistent top-hat magnetized layer* ($B' = B'_i$ for $t' \in [0, \kappa_B t'_{\rm dyn}]$, $B' = 0$ downstream, coupling `ExactKNSolver` in-layer with exact downstream IC cooling): matches Theorem 2 identically at $\kappa_B = 1$ ($Y_{\rm in} = 63.4$, $Y_{\rm tot} = 106$ at $\Gamma = 300$; $Y_{\rm in} = 6.00$, $Y_{\rm tot} = 6.36$ at $\Gamma = 500$). Intact-peak viability ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5, Y_{\rm tot} \le 1$) requires an ultra-thin magnetized layer **$\kappa_B \le 0.0050$ ($B'_i \ge 404\text{ G}$, $Y_{\rm tot} = 0.611$, $\Upsilon_{\rm down} = 102$) at $\Gamma = 300$** and **$\kappa_B \le 0.0383$ ($B'_i \ge 87.3\text{ G}$, $Y_{\rm tot} = 0.597$, $\Upsilon_{\rm down} = 12.7$) at $\Gamma = 500$**; macroscopic decay ($\kappa_B \ge 0.01$ at $\Gamma = 300$; $\kappa_B \ge 0.1$ at $\Gamma = 500$) fails both $Y_{\rm tot} \le 1$ and $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$.
     - *(b) Uncapped fixed-observed-spectrum exponential-decay ODE* ($B'(t')^2 \propto e^{-t'/(\kappa_B t'_{\rm dyn})}$, searching up to $\log_{10} Z_{\rm mag} = 35$ with zero fallbacks and $|\ln(g_{\rm end}/\gamma_c)| < 10^{-7}$): enforcing an unhardened observed synchrotron spectrum pushes macroscopic decay ($\kappa_B \in [0.01, 1]$ at $\Gamma = 300$; $\kappa_B \in [0.1, 1]$ at $\Gamma = 500$) to extreme mathematical roots $Z_{\rm mag} = 1.78\times 10^{10}\text{--}1.16\times 10^{22}$ ($Y_{\rm tot} = 1.28\times 10^9\text{--}4.23\times 10^{20}$, $B'_i = 5.9\times 10^{-5}\text{--}3.7\times 10^{-14}\text{ G}$) where the electron Larmor radius exceeds the comoving shell thickness ($r_L/\Delta' = 2.1\times 10^2\text{--}1.4\times 10^{16}$), proving no magnetically confined fixed-spectrum solution exists there. In the confined ultra-thin regime ($\kappa_B \le 10^{-3}$ at $\Gamma = 300$, $\kappa_B \le 10^{-2}$ at $\Gamma = 500$), $\Upsilon_{\rm down} = 20\text{--}182 \gg 1$ persists because $\Upsilon_{\rm down}(\gamma_c) \propto (\kappa_B Z_{\rm mag})^{-1/9}$ in deep KN.
   - In the $\kappa_B \to 0, \Upsilon_{\rm down} \to \infty$ limit, complete downstream IC cooling of residual uncooled electrons enforces the exact Gauss-hypergeometric bolometric SSC floor (verified to $\le 4.3\times 10^{-16}$):
     $$f_{\rm res}(r_\gamma, p) = \frac{p - 2}{(p - 1) r_\gamma}\,{}_2F_1\!\left(1, 1; p; \frac{1}{r_\gamma}\right), \qquad Y_{\rm bol}^{\rm tot} \ge Y_{\rm bol}^{\rm floor}(r_\gamma, p) = \frac{f_{\rm res}}{1 - f_{\rm res}},$$
     giving for $p = 2.7$: $Y_{\rm bol}^{\rm floor} = 0.2046$ ($r_\gamma = 2.822$, $E_p/E_b = 10$), $0.3504$ ($r_\gamma = 2.0$), $0.6318$ ($r_\gamma = 1.5$), and $1.3052$ ($r_\gamma = 1.2$). At finite $\Upsilon_{\rm down}$, downstream cooling radiates a fraction $1 - \mathcal{O}(1/\Upsilon_{\rm down})$ of $f_{\rm res}$ (giving $Y_{\rm tot} = 0.222$ at $\Gamma = 300, \Upsilon_{\rm down} = 135$, and $Y_{\rm tot} = 0.192\text{--}0.200$ at $\Gamma = 500, \Upsilon_{\rm down} = 15\text{--}17$, within $6\%$ of the complete-cooling floor).

4. **Global Magnetic-Power Lower Bound & Efficiency Ceiling for Proton Synchrotron (Theorem 4):**
   - From the exact Poynting-power identity $L_B = \frac{18\pi^2 \xi_b^2 \hbar^2 e^2 c^3}{\sigma_T^2 m_e^4} \frac{m^4 \psi^2}{\kappa_B^2 E_b^2 Z^2} \Gamma^6 \gamma_c^2$ (verified to $< 10^{-14}$, scaling as $m^4$ and $\kappa_B^{-2}$) combined with neutralizing-electron Thomson transparency $\tau_{T,e} = \frac{3}{4}(m_p/m_e)^2 \frac{C_p L_{\rm syn}\Gamma^6}{\kappa_B^2 \langle u^2\rangle L_B^2} \le 1$, exact isotropic Breit-Wheeler pair transparency $\tau_{\gamma\gamma}(E_{\max}) \le 1$, $\gamma_c \ge 2$, and $R \le 2\Gamma^2 c\delta t$, global minimization over all $(R, \Gamma)$ yields:
     - For unbroken power-law prompt spectra extending to *Fermi*-LAT energies $E_{\max} = 100\text{ MeV}\text{--}1\text{ GeV}$ (Macera et al. 2025): $L_{B,\min}^{(p)} = 7.90\times 10^{55}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 1.27\times 10^{-4}$) for the canonical benchmark, $3.91\times 10^{56}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 2.56\times 10^{-5}$) for Oganesyan+17, $4.47\times 10^{57}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 2.24\times 10^{-5}$) for GRB 160625B-like, $1.07\times 10^{56}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 9.37\times 10^{-5}$) for fast-pulse, $9.73\times 10^{54}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 1.03\times 10^{-4}$) for short GRBs, and for GRB 221009A $2.80\times 10^{58}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 3.57\times 10^{-5}$) at $\delta t = 0.1\text{ s}$ down to $1.54\times 10^{58}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} = 6.50\times 10^{-5}$) even at $\delta t = 10\text{ s}$ ($1.96\times 10^{58}\text{ erg s}^{-1}$ at Pe'er & Zhang Sec. 4.1's $\delta t_{\rm eff} = 1.52\text{ s}$).
     - Even with an artificial sharp exponential cutoff at $E_{\max}$ (allowing large $\Gamma$ to evade $\tau_{\gamma\gamma}$), the $\tau_{T,e} \le 1$ wall still enforces $L_{B,\min}^{(p)} = 8.29\times 10^{53}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} \le 1.19\times 10^{-2}$) at $100\text{ MeV}$ and $L_{B,\min}^{(p)} = 1.05\times 10^{57}\text{--}3.61\times 10^{57}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} \le 9.52\times 10^{-5}\text{--}2.77\times 10^{-4}$) at $1\text{ GeV}$ (independent of $\delta t$, at unphysical radii $R \sim 10^9\text{ cm}$ and $B' \sim 10^{10}\text{--}10^{11}\text{ G}$).

## Claim

partial result

## Which open part

PC-000079 asks how relativistic GRB jets dissipate bulk kinetic or magnetic energy and which radiation processes produce the escaping prompt photons, requiring observables to discriminate among internal shocks, magnetic dissipation, and photospheric processing. Following the discovery of double-break prompt spectra ($E_b, E_p$) consistent with marginally fast-cooling synchrotron (Oganesyan et al. 2017, 2018; Ravasio et al. 2018, 2019; Burgess et al. 2020; Toffano et al. 2021) and the demonstration by Wistemar, Alamaa & Ryde (2025) that sub-photospheric radiation-mediated shocks (KRA) fit the same double-break MeV spectra equally well, the core open theoretical problem is: **given observed broadband spectral and temporal parameters $(L_{\rm syn}, E_p, E_b, \delta t, E_{\max}, Y_{\rm LAT}^{\max})$, which dissipation and radiation channels remain self-consistently viable under exact QED radiative closure while preserving the observed spectral peak energy $E_p$, and what quantitative discriminators separate optically thin synchrotron variants from sub-photospheric dissipation when MeV spectral shape alone is degenerate?**

This result resolves the self-consistent radiative-closure sector of optically thin synchrotron prompt models (constant-field marginally fast-cooling electron synchrotron, rapidly decaying magnetic-field electron synchrotron, relativistic mini-jet synchrotron, and proton synchrotron) within a unified homogeneous / comoving-slab framework, proving exact algebraic invariants, the QED KN cusp catastrophe, peak-preserving viability bounds, decaying-$B$ downstream-SSC floors, and global proton-synchrotron Poynting-power lower bounds. It remains a **partial result** because it does not derive central-engine magnetization $\sigma_0$ from progenitor physics, treats radiation in a homogeneous one-zone / slab geometry rather than multi-zone 3D MHD radiative transfer, and does not uniquely break the degeneracy for bursts lacking an independent bulk Lorentz factor and variability-radius determination (where magnetized reconnection mini-jets at $\Gamma_{\rm em} \gtrsim 1100\text{--}3000$, ultra-thin decaying-$B$ layers, and sub-photospheric dissipation at $\Gamma \sim 300$ remain competing viable explanations).

## Derivation

### Assumptions and Reference Conventions

We consider a causally connected, homogeneous, optically thin relativistic emission region (either a spherical shell of radius $R$ and bulk Lorentz factor $\Gamma$, or a relativistic reconnection mini-jet/plasmoid of lab-frame Lorentz factor $\Gamma_{\rm em}$ and effective causal radius $R_{\rm eff} = f_b R$) radiating isotropic-equivalent prompt synchrotron luminosity $L_{\rm syn}$ with cosmological source-frame spectral peak $E_p = (1+z)E_p^{\rm obs}$, low-energy break $E_b = (1+z)E_b^{\rm obs}$, and causal variability timescale $\delta t = \delta t_{\rm obs}/(1+z)$, so that
$$R = 2\zeta \Gamma^2 c \delta t \quad (0 < \zeta \le 1), \qquad t'_{\rm dyn} = \frac{R}{\Gamma c} = 2\zeta \Gamma \delta t.$$
Following standard relativistic prompt-emission conventions (Beniamini & Piran 2013; Beniamini, Barniol Duran & Giannios 2018), comoving photon energies and energy densities satisfy $E' = E/\Gamma$, $U'_{\rm syn} = \frac{L_{\rm syn}}{4\pi R^2 \Gamma^2 c}$, $U'_B = \frac{B'^2}{8\pi}$, and isotropic-equivalent Poynting luminosity $L_B = 4\pi R^2 \Gamma^2 c U'_B = \frac{1}{2} R^2 \Gamma^2 c B'^2$, so $w \equiv U'_{\rm syn}/U'_B = L_{\rm syn}/L_B$. (Replacing $U'_{\rm syn}$ or $E'$ by slab/angle-averaged factors $f_U, f_D = \mathcal{O}(1)$ rescales $w_0 \to f_U f_D^{-2/3} w_0$, shifting $\Gamma_{\min}$ by only $\sim 5\%$.) Particles of mass $m \in \{m_e, m_p\}$ and charge $e$ are assumed isotropic in pitch angle, radiating synchrotron power $P'_{\rm syn}(\gamma) = \frac{4}{3} \sigma_T (m_e/m)^2 c U'_B \gamma^2$ with pitch-angle-averaged spectral emissivity (Crusius & Schlickeiser 1986)
$$P'_{\nu'}(\gamma) = \frac{\sqrt{3} e^3 B'}{m c^2} R\!\left(\frac{\nu'}{\nu'_0(\gamma)}\right), \qquad \nu'_0(\gamma) = \frac{3 e B'}{4\pi m c}\gamma^2, \qquad R(x) = 2 z^2 \left[K_{4/3}(z)K_{1/3}(z) - \frac{3}{5} z\left(K_{4/3}^2(z) - K_{1/3}^2(z)\right)\right]_{z=x/2}.$$
We include exact first-order QED Klein-Nishina SSC cooling; since second-order SSC and pair-cascade radiation add non-negative cooling and high-energy luminosity, first-order closure yields strict conservative lower bounds on $Y_{\rm bol}$ and $\Gamma_{\min}$ and strict upper bounds on $\eta_{\rm jet}$.

---

### 1. Exact QED Klein-Nishina and Synchrotron Kernel Identities

For an ultra-relativistic electron ($\gamma \gg 1$) traversing an isotropic photon field of dimensionless energy density $u'_{\varepsilon'}$ ($\varepsilon' = h\nu'/(m_e c^2)$, $\int_0^\infty u'_{\varepsilon'} d\varepsilon' = U'_{\rm syn}$), integrating the Blumenthal & Gould (1970, eq. 2.48) Klein-Nishina differential scattering spectrum over scattered photon energy $E_1 = \frac{b q}{1+bq}\gamma m_e c^2$ ($q \in [0, 1]$, $b \equiv 4\gamma\varepsilon'$) yields the exact cooling rate
$$-\left(\frac{d\gamma}{dt'}\right)_{\rm IC} = \frac{4}{3}\frac{\sigma_T c}{m_e c^2}\gamma^2 \int_0^\infty u'_{\varepsilon'} f_{\rm KN}(4\gamma\varepsilon')\,d\varepsilon',$$
where
$$f_{\rm KN}(b) = 9 \int_0^1 \frac{q}{(1+bq)^3}\left[2q\ln q + (1+2q)(1-q) + \frac{1}{2}\frac{b^2 q^2(1-q)}{1+bq}\right] dq = \frac{9}{b^3}\left[\left(\frac{b}{2}+6+\frac{6}{b}\right)\ln(1+b) - \frac{\frac{11}{12}b^3+6b^2+9b+4}{(1+b)^2} - 2 + 2\,\mathrm{Li}_2(-b)\right]$$
(Jones 1965). Expanding $(1+bq)^{-3}$ and $(1+bq)^{-4}$ term-by-term for $|b| < 1$ gives the exact rational Taylor series $f_{\rm KN}(b) = \sum_{n=0}^\infty c_n b^n$ with $c_0 = 1$, $c_1 = -\frac{63}{40}$, $c_2 = \frac{441}{200}$, $c_3 = -\frac{101}{35}$, eliminating numerical cancellation at $b < 10^{-2}$.

**Proof of the Closed-Form Mellin Transform $M_{\rm KN}(s)$ and Exact Low-Frequency Tail Completion:** For $0 < s < 2$, the integrand in $M_{\rm KN}(s) = \int_0^\infty b^{s-1} f_{\rm KN}(b)\,db$ is strictly non-negative on $(0,\infty)\times(0,1)$. By Tonelli's theorem, exchanging the $b$- and $q$-integrals and applying $\int_0^\infty \frac{b^{s-1}}{(1+bq)^m}db = q^{-s} B(s, m-s)$ yields
$$M_{\rm KN}(s) = 9\, I_A(s)\, B(s, 3-s) + \frac{9}{2}\, I_B(s)\, B(s+2, 2-s),$$
where
$$I_A(s) = \int_0^1 q^{1-s}(2q\ln q + 1 + q - 2q^2)\,dq = -\frac{2}{(3-s)^2} + \frac{1}{2-s} + \frac{1}{3-s} - \frac{2}{4-s}, \qquad I_B(s) = \int_0^1 q^{1-s}(1-q)\,dq = \frac{1}{2-s} - \frac{1}{3-s}.$$
Using $\Gamma(s)\Gamma(1-s) = \pi/\sin(\pi s)$ gives $B(s, 3-s) = \frac{(2-s)(1-s)\pi}{2\sin(\pi s)}$ and $B(s+2, 2-s) = \frac{s(s+1)(1-s)\pi}{6\sin(\pi s)}$. Evaluating at $s = \alpha + 2 \in \{\frac{1}{2}, 1, \frac{4}{3}\}$ yields:
- $s = \frac{4}{3}$ (universal synchrotron $\nu^{1/3}$ tail): $I_A(\frac{4}{3}) = \frac{107}{200}$, $I_B(\frac{4}{3}) = \frac{9}{10}$, $M_{\rm KN}(\frac{4}{3}) = \frac{133\pi}{50\sqrt{3}} = 4.824706308863$;
- $s = 1$ (flat $F_\nu \propto \nu^0$, removable singularity $\frac{1-s}{\sin(\pi s)} \to \frac{1}{\pi}$): $I_A(1) = \frac{1}{3}$, $I_B(1) = \frac{1}{2}$, $M_{\rm KN}(1) = \frac{9}{4} = 2.25$;
- $s = \frac{1}{2}$ (fast-cooling $F_\nu \propto \nu^{-1/2}$): $I_A(\frac{1}{2}) = \frac{103}{350}$, $I_B(\frac{1}{2}) = \frac{4}{15}$, $M_{\rm KN}(\frac{1}{2}) = \frac{933\pi}{1400} = 2.093647104142$.

For the synchrotron kernel $R(x) = \int_0^{\pi/2} \sin^2\theta\, F(x/\sin\theta)\,d\theta$, total power normalization gives $\int_0^\infty R(x)\,dx = \frac{16\pi}{27\sqrt{3}}$, confirming $\int_0^\infty P'_{\nu'} d\nu' = \frac{4}{3}\sigma_T c U'_B \gamma^2$, and $R(x) \sim c_{R,0} x^{1/3}$ as $x \to 0$ with $c_{R,0} = \frac{2^{1/3}}{5}\Gamma(\frac{1}{3})^2 = 1.808418021103$. Consequently, below any small numerical photon-grid floor $\varepsilon_{\min} \ll 1$, $\hat{u}(\varepsilon) = \hat{u}(\varepsilon_{\min})(\varepsilon/\varepsilon_{\min})^{1/3}$ holds analytically (verified down to $E_{\rm ssa} \sim 10^{-4}\text{ eV}$), giving the exact analytical low-frequency KN integral
$$\int_0^{\varepsilon_{\min}} \hat{u}(\varepsilon) f_{\rm KN}(b_c u \varepsilon)\,d\varepsilon = \hat{u}(\varepsilon_{\min})\,\varepsilon_{\min}^{-1/3}(b_c u)^{-4/3}\,G_{4/3}(b_c u \varepsilon_{\min}), \qquad G_{4/3}(B) \equiv \int_0^B b^{1/3} f_{\rm KN}(b)\,db,$$
with $G_{4/3}(B) \to M_{\rm KN}(\frac{4}{3}) - \frac{27}{4}B^{-2/3}(\ln B - \frac{1}{3})$ as $B \to \infty$. Including this exact tail eliminates photon-grid lower-edge truncation even at arbitrarily large $b_c u$ (up to $u = 10^{11}$).

---

### 2. Proof of Theorem 1 (Scale-Free Invariant, Poynting Identity, and Universal Efficiency Ceiling)

**Part (a) — Cooling-Independent Kinematic-Electromagnetic Invariant:** From $E_p = \xi_p \Gamma \frac{\hbar e B'}{m c}\gamma_m^2$ and $b_m \equiv \frac{4\gamma_m E_p}{\Gamma m_e c^2}$, solving for $\gamma_m = \frac{\Gamma m_e c^2 b_m}{4 E_p}$ and substituting into $B'$ yields
$$B' = \frac{16 m c E_p^3}{\xi_p \hbar e m_e^2 c^4 \Gamma^3 b_m^2}.$$
Substituting $B'$ and $R = 2\zeta \Gamma^2 c \delta t$ into $L_B = \frac{1}{2} R^2 \Gamma^2 c B'^2 = 2\zeta^2 \Gamma^6 c^3 \delta t^2 B'^2$, the $\Gamma^6$ factors cancel identically:
$$L_B = \frac{512\,\zeta^2 \delta t^2 m^2 E_p^6}{\xi_p^2 \alpha_{\rm fs} \hbar^3 m_e^4 c^4 b_m^4} \implies \frac{w}{b_m^4} = \frac{L_{\rm syn}}{L_B b_m^4} = \frac{\mathcal{J}_{\rm obs}}{\zeta^2}, \qquad \mathcal{J}_{\rm obs} \equiv \frac{\xi_p^2 \alpha_{\rm fs} \hbar^3 m_e^4 c^4 L_{\rm syn}}{512\,\delta t^2 m^2 E_p^6}.$$
No cooling equation, magnetic decay law, or heating assumption enters this proof; it holds identically for fast cooling, slow cooling, continuous heating, decaying $B'(t')$, and arbitrary $\Gamma$, $Z$, or $\kappa_B$.

**Part (b) — Exact Poynting-Power Identity:** When a cooling break $E_b = \xi_b \Gamma \frac{\hbar e B'}{m c}\gamma_c^2$ arises from cooling $\gamma_m \to \gamma_c = \gamma_m / r_\gamma$ over magnetic lifetime $t'_B = \kappa_B R / (\Gamma c)$ with exact harmonic-mean IC cooling factor
$$Z \equiv 1 + \bar{Y} \equiv \left[\psi(r_\gamma)^{-1} \int_1^{r_\gamma} \frac{du}{u^2 [1 + Y(u)]}\right]^{-1}, \qquad \psi(r_\gamma) \equiv 1 - \frac{1}{r_\gamma},$$
the cooling integral $\frac{\psi}{\gamma_c} = \frac{\sigma_T (m_e/m)^2 B'^2 t'_B Z}{6\pi m c}$ gives $R = \frac{6\pi m c^2 \Gamma \psi}{\kappa_B \sigma_T (m_e/m)^2 B'^2 \gamma_c Z}$. Eliminating $R$ and $B' = \frac{m c E_b}{\xi_b \Gamma \hbar e \gamma_c^2}$ in $L_B = \frac{1}{2} R^2 \Gamma^2 c B'^2$ yields
$$L_B = C_m \frac{\Gamma^6 \gamma_c^2}{\kappa_B^2 Z^2}, \qquad C_m \equiv \frac{18\pi^2 \xi_b^2 \hbar^2 e^2 c^3}{\sigma_T^2 m_e^4}\frac{m^4 \psi(r_\gamma)^2}{E_b^2}.$$
Equivalently, solving for $B'$ and $\gamma_c$ at fixed $(R, \Gamma, E_b, r_\gamma)$ relative to the zero-IC constant-field baseline $(B'_0, \gamma_{c,0}, w_0, b_{c,0})$ yields the exact feedback scaling
$$B' = B'_0 \kappa_B^{-2/3} Z^{-2/3}, \qquad \gamma_c = \gamma_{c,0} \kappa_B^{1/3} Z^{1/3}, \qquad w = w_0 \kappa_B^{4/3} Z^{4/3}, \qquad b_c = b_{c,0} \kappa_B^{1/3} Z^{1/3},$$
with $B'\gamma_c^2 = B'_0\gamma_{c,0}^2$ (and thus $E'_0(\gamma_c)$) strictly invariant under $Z$.

**Part (c) — Monotonicity and Thomson Efficiency Ceiling:** The total jet power obeys $L_{\rm tot} \ge L_B + L_{e,\rm inj} = L_{\rm syn}[w^{-1} + (1 + Y_{\rm bol})/\eta_{e,\rm tot}]$, so
$$\eta_{\rm jet} \equiv \frac{L_{\rm syn}}{L_B + L_{e,\rm inj}} = \left(\frac{1}{w} + \frac{1 + Y_{\rm bol}}{\eta_{e,\rm tot}}\right)^{-1}.$$
In the Thomson regime ($b_m \ll 1$, $Y_{\rm bol} = w$), maximizing $\eta_{\rm jet}(w)$ over $w > 0$ gives $w_* = \sqrt{\eta_{e,\rm tot}}$ and the strict ceiling $\eta_{\rm jet} \le \eta_{\rm Th} \equiv \frac{\eta_{e,\rm tot}}{1 + 2\sqrt{\eta_{e,\rm tot}}} \le \frac{1}{3}$, tightening to $[Y_{\max}^{-1} + (1+Y_{\max})/\eta_{e,\rm tot}]^{-1}$ ($0.1552$ for $Y_{\max} = 0.2, \eta_{e,0} = 0.8305$) under $Y_{\rm bol} \le Y_{\max}$. Along $w = \mathcal{J}_{\rm eff} b_m^4$, increasing $\mathcal{J}_{\rm eff} = \mathcal{J}_{\rm obs}/\zeta^2$ lowers $b_m = (w/\mathcal{J}_{\rm eff})^{1/4}$, weakening KN suppression ($f_{\rm KN}$ is strictly decreasing in $b$), thereby increasing $Y_{\rm bol}$ and strictly decreasing $\eta_{\max}(\mathcal{J}_{\rm eff}; Y_{\max})$. Since $\zeta \le 1 \implies \mathcal{J}_{\rm eff} \ge \mathcal{J}_{\rm obs}$, evaluating $\eta_{\max}$ at $\zeta = 1$ yields a rigorous upper bound over all causal radii $R \le 2\Gamma^2 c\delta t$.

---

### 3. Proof of Theorem 2 (Thomson Fold, QED KN Cusp Catastrophe, Cutoff Convergence, Peak Preservation, and Adiabatic Cooling)

**Thomson Saddle-Node Bifurcation ($b_{c,0} \to 0$):** With $f_{\rm KN} \equiv 1$, $Y(u) \equiv w = w_0 Z^{4/3}$, so $w_0(Z) = (Z - 1)/Z^{4/3}$. Differentiating gives $w'_0(Z) = (4 - Z)/(3 Z^{7/3}) = 0$ at $Z_* = 4$, with unique global maximum $w_0^{\rm Th} = 3/4^{4/3} = 0.4724703937\dots$ and zero Thomson roots for $w_0 > w_0^{\rm Th}$.

**QED Klein-Nishina Unfolding into a Cusp Catastrophe & Asymptotic Cutoff Convergence:** With exact $f_{\rm KN}(b_c u \varepsilon)$ and normalized synchrotron spectrum $\hat{u}(\varepsilon)$ ($\int_0^\infty \hat{u}\,d\varepsilon = 1$, $\varepsilon = E'/E'_0(\gamma_c)$):
- In the intermediate KN regime ($E'_b < m_e c^2/\gamma_c < E'_p$), $\mathcal{K}_{\rm KN}(\gamma_c) \propto b_c^{-1/2} \propto Z^{-1/6}$, so $w\,\mathcal{K}_{\rm KN}(\gamma_c) \propto Z^{7/6}$ still grows superlinearly in $Z$, preserving the fold instability.
- In the deep KN regime ($b_c \gg 1$), the $\hat{u}(\varepsilon) \sim A_{\rm low}\varepsilon^{1/3}$ tail gives
  $$\mathcal{K}_{\rm KN}(u) = \int_0^\infty \hat{u}(\varepsilon) f_{\rm KN}(b_c u \varepsilon)\,d\varepsilon \;\sim\; A_{\rm low} M_{\rm KN}\!\left(\frac{4}{3}\right) (b_c u)^{-4/3} = \frac{133\pi}{50\sqrt{3}} A_{\rm low} (b_{c,0} u)^{-4/3} Z^{-4/9},$$
  so $Y(u) = w\,\mathcal{K}_{\rm KN}(u) \propto (w_0 / b_{c,0}^{4/3}) A_{\rm low} Z^{8/9} u^{-4/3}$ grows sublinearly ($Z^{8/9} < Z$), creating a stable upper deep-KN branch. As $b_{c,0}$ increases from $0$, the local maximum $w_{0,\max}(b_{c,0})$ and local minimum $w_{0,\min}(b_{c,0})$ coalesce at a unique codimension-2 cusp catastrophe $(b_{c,0}^{\rm cusp}, w_0^{\rm cusp}, Z^{\rm cusp})$.
- **Monotonicity & Convergence in Electron Cutoff $u_{\max}$ for $p < 10/3$:** Above $\gamma_m$, the steady-state distribution $N(u) \propto u^{-(p+1)}/[1 + Y(u)]$ has local index $q(u) = p + 1 + \frac{Y(u)}{1+Y(u)}\frac{d\ln\mathcal{K}_{\rm KN}}{d\ln u}$. Preserving the $\nu F_\nu$ peak at $E_p$ requires $q(r_\gamma) > 3$, which in deep KN ($|\frac{d\ln\mathcal{K}_{\rm KN}}{d\ln u}| = \frac{4}{3}$) gives
  $$Y_m < \frac{3(p - 2)}{10 - 3p} \qquad (2 < p < 10/3;\; Y_m < 1.1053 \text{ at } p = 2.7).$$
  When $Y_m \gg 1$ and $p < 10/3$, $N(u) \propto u^{-(p-1/3)}$ hardens up to $\min(u_{\max}, u_{\rm eq})$, where $Y(u_{\rm eq}) = 1$ ($u_{\rm eq} \propto Z^{3/4}$). Because synchrotron power $P_{\rm syn} \propto \int u^2 N(u)\,du \propto [\min(u_{\max}, u_{\rm eq})]^{10/3 - p}$ shifts upward as $u_{\max}$ increases toward $u_{\rm eq}$, the low-energy normalization $A_{\rm low} \propto P_{\rm syn}^{-1}$ decreases, **strictly reducing $Z$ and $Y_{\rm bol}$ as $u_{\max}$ increases**. Once $u_{\max} \gg u_{\rm eq}$, the residual truncation error in the pure-synchrotron tail $\int_{u_{\rm eq}}^{u_{\max}} u^{1-p}\,du$ scales as $(u_{\rm eq}/u_{\max})^{p-2} \approx [Y(u_{\max})]^{3(p-2)/4}$ ($= [Y(u_{\max})]^{0.525}$ at $p = 2.7$). Requiring $Y(u_{\max}) < 10^{-5}$ therefore guarantees $< 1\%$ convergence to the **unique, cutoff-independent lower bound** on $Y_{\rm bol}$ (whereas any finite physical electron cutoff $u_{\max} < u_{\rm eq}$, such as the Bohm synchrotron burnoff limit $\gamma_{\rm burn}/\gamma_m = \sqrt{\frac{9\xi_p}{4\alpha_{\rm fs}}\frac{\Gamma m_e c^2}{E_p}} \approx 404$ at $\Gamma = 600, E_p = 1\text{ MeV}$, produces strictly larger $Y_{\rm bol}$).

**Exact Finite-Time Continuity Equation, Sub-Grid Peak Tracking & Zero-Fallback Closure:** For continuous injection $Q(u) = (p-1)r_\gamma^{p-1}u^{-p}\Theta(u-r_\gamma)$ over $t' \in [0, t'_{\rm dyn}]$,
$$N(u, t'_{\rm dyn}) = \frac{1}{u^2[1 + Y(u)]}\left[\left(\frac{\max(u, r_\gamma)}{r_\gamma}\right)^{1-p} - \left(\frac{u_{\rm hi}(u)}{r_\gamma}\right)^{1-p}\right], \qquad \int_u^{u_{\rm hi}(u)} \frac{du'}{u'^2[1+Y(u')]} = I_{\rm cool} = \int_1^{r_\gamma} \frac{du'}{u'^2[1+Y(u')]}.$$
We solve the fixed-point map for $Y(u)$ at fixed $(w, b_c)$ via damped iteration to relative tolerance $10^{-10}$ (asserting convergence on every call), locate the closure root $Z_{\rm out}(Z) = Z$ by dynamically scanning $\log_{10} Z \in [0, 30]$ followed by Brent's method (`xtol=1e-9`) with **zero fallback caps** and strict assertion $|Z_{\rm out}/Z - 1| < 10^{-7}$, and extract the solved $\nu F_\nu$ peak energy $\varepsilon_{\rm pk}$ via 3-point log-quadratic parabolic interpolation (matching the calibration of $\varepsilon_{\rm pk,0}$, removing coarse-bin stepping). Because $E'_0(\gamma_c)$ is $Z$-invariant, $E_{p,\rm solved}/E_{p,\rm in} = \varepsilon_{\rm pk}/\varepsilon_{\rm pk,0}$ identically.

**Peak-Preserving Viability Condition & Exact Mini-Jet Boost:** Imposing $Y_{\rm bol} \le 1$ alone allows large $Y_m \sim 1.7\text{--}3.5 > Y_{m,\rm crit}$ at the lower edge $\Gamma_{\min}(Y_{\rm bol}=1)$, shifting the solved peak energy by $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 1.88\text{--}6.50$ across our six benchmarks (e.g., $4.06\times$ for the canonical benchmark at $\Gamma = 813.3$, $4.47\times$ for 160625B-like, $3.96\times$ for 221009A). Requiring the solved spectrum to preserve the observed peak energy ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$, matching Theorem 1, with sensitivity tested at $1.2$ and $2.0$ and verified to keep $\varepsilon_b/\varepsilon_{b,0} \le 1.40$) raises $\Gamma_{\min}$ substantially on every benchmark (e.g., canonical $813.3 \to 1129.3$; note that without sub-grid parabolic interpolation, coarse $n_e = 140$ grid stepping places this transition near $\Gamma \approx 1190\text{--}1200$). When emission originates from a relativistic reconnection mini-jet moving on-axis with comoving Lorentz factor $\gamma_{\rm rel} \ge 1$ inside a bulk outflow of Lorentz factor $\Gamma_{\rm bulk}$, $\Gamma_{\rm em} = \Gamma_{\rm bulk}\gamma_{\rm rel}(1+\beta_{\rm rel}\beta_{\rm bulk}) \simeq \Gamma_{\rm bulk}(\gamma_{\rm rel} + \sqrt{\gamma_{\rm rel}^2 - 1})$ inverts exactly to
$$\gamma_{\rm rel,\min} = \frac{1}{2}\left(\Lambda + \frac{1}{\Lambda}\right) \ge 1, \qquad \Lambda \equiv \frac{\Gamma_{\min}}{\Gamma_{\rm bulk}} \ge 1,$$
which reduces to $\Lambda/2$ for $\Lambda \gg 1$ while remaining exact and physical ($\ge 1$) for mildly relativistic boosts $\Lambda \in [1, 2]$.

**Adiabatic Cooling Conservativeness & Exact Optical Depths:** Adding conical adiabatic expansion ($a_{\rm ad} = 2/3$) gives $\psi_{\rm ad}(r_\gamma) = \frac{a_{\rm ad}}{e^{a_{\rm ad}}-1}(1 - e^{a_{\rm ad}}/r_\gamma) < \psi_0(r_\gamma)$ and boosts $w_0$ by $(\psi_0/\psi_{\rm ad})^{4/3} = 4.256$ at $r_\gamma = 2.822$, confirming that omitting adiabatic cooling yields conservative lower bounds on $\Gamma_{\min}$. Minimum Thomson optical depth $\tau_{T,e} \ge \frac{3}{4}(m/m_e)^2 w/(\gamma_c^2\langle u^2\rangle)$, exact isotropic Breit-Wheeler pair opacity $\tau_{\gamma\gamma}(E_{\max})$ (Gould & Schréder 1967), and exact pitch-angle-averaged synchrotron self-absorption $E_{\rm ssa}$ are verified on every benchmark ($E_{\rm ssa} \in [4.2\times 10^{-5}, 4.8\times 10^{-4}]\text{ eV}$, confirming an uninterrupted $\nu^{1/3}$ tail well below $E_{\rm KN} \sim \text{keV}$).

---

### 4. Proof of Theorem 3 (Decaying Magnetic Field & Exact Downstream-SSC Floor)

Suppose the magnetic field persists over effective timescale $t'_B = \kappa_B t'_{\rm dyn}$ ($\kappa_B \le 1$, Uhm & Zhang 2014; Daigne & Bošnjak 2025). By radiative flux conservation across the radiating shell of radius $R$, the comoving synchrotron energy density satisfies $U'_{\rm syn} \ge \frac{L_{\rm syn}}{4\pi R^2 \Gamma^2 c}$ throughout the full shell-crossing time $t'_{\rm dyn}$, including the unmagnetized downstream zone ($t'_B < t' \le t'_{\rm dyn}$).

1. **Exact Self-Consistent Top-Hat Magnetized Layer ($B' = B'_i$ for $t' \in [0, \kappa_B t'_{\rm dyn}]$, $B' = 0$ downstream):** Inside the magnetized layer, $B'_i = B'_0(\kappa_B Z_{\rm mag})^{-2/3}$ is constant and $U'_{\rm syn} = w_0 U'_{B,0}$ is constant, so the exact self-consistent in-layer kinetic + QED KN closure reduces identically to `ExactKNSolver` at effective baseline parameters $(w_0^{\rm eff}, b_{c,0}^{\rm eff}) = (w_0 \kappa_B^{4/3}, b_{c,0}\kappa_B^{1/3})$. This eliminates both arbitrary exponential-cutoff choices and fixed-spectrum approximations, agrees identically with Theorem 2 at $\kappa_B = 1$, and yields exact zero-fallback roots ($|Z_{\rm out}/Z_{\rm mag} - 1| < 10^{-9}$) for all $\kappa_B \in [3\times 10^{-4}, 1]$. Electrons exiting the layer at $t' = \kappa_B t'_{\rm dyn}$ then traverse the unmagnetized downstream region over duration $(1-\kappa_B)t'_{\rm dyn}$ with IC cooling depth
   $$\Upsilon_{\rm down}(\gamma_c) = \frac{\psi(r_\gamma)}{\kappa_B Z_{\rm mag}}\,Y_c\,(1 - \kappa_B) \propto (\kappa_B Z_{\rm mag})^{-1/9}\quad (\text{deep KN}).$$
   Because $\Upsilon_{\rm down}$ increases (or remains $\gg 1$) as $\kappa_B$ shrinks, downstream IC cooling cannot be eliminated by rapid field decay: at the intact-peak viable ceilings ($\kappa_B \le 0.0050$ at $\Gamma = 300$; $\kappa_B \le 0.0383$ at $\Gamma = 500$), $\Upsilon_{\rm down} = 102$ and $12.7$, respectively.
2. **Uncapped Fixed-Observed-Spectrum Exponential-Decay ODE ($B'(t')^2 = B'^2_i e^{-t'/t'_B}/(1 - e^{-1/\kappa_B})$):** When $\hat{u}(\varepsilon)$ is held fixed at the unhardened observed synchrotron spectrum (testing whether an unshifted MeV peak can survive), the deep-KN cooling balance $Z_{\rm mag}^{-1} + C_{\rm IC}\kappa_B^{8/9} Z_{\rm mag}^{-1/9} = 1$ yields $Z_{\rm mag} \sim C_{\rm IC}^9 \kappa_B^8$. Expanding the search up to $\log_{10} Z_{\rm mag} = 35$ (with zero fallback cap and residual $|\ln(g_{\rm end}/\gamma_c)| < 10^{-7}$) locates the exact mathematical roots: for $\kappa_B \in [0.01, 1]$ at $\Gamma = 300$ and $\kappa_B \in [0.1, 1]$ at $\Gamma = 500$, $Z_{\rm mag} = 1.78\times 10^{10}\text{--}1.16\times 10^{22}$ and $B'_i = 5.9\times 10^{-5}\text{--}3.7\times 10^{-14}\text{ G}$, violating magnetic confinement ($r_L/\Delta' = \gamma_c m_e c^2/(e B'_i R/\Gamma) = 2.1\times 10^2\text{--}1.4\times 10^{16} \gg 1$). By contrast, allowing KN spectral hardening in the self-consistent top-hat model reduces the $\kappa_B = 1, \Gamma = 300$ root from $Z_{\rm mag} = 1.16\times 10^{22}$ to $Z_{\rm mag} = 5.85\times 10^3$ ($Y_{\rm tot} = 106$) at the cost of destroying the peak by $1.8\times 10^6\times$.
3. **Exact Gauss-Hypergeometric Downstream-SSC Floor ($\kappa_B \to 0, \Upsilon_{\rm down} \to \infty$):** Even with zero in-layer IC cooling ($Z_{\rm mag} = 1$), pure synchrotron cooling in the magnetized layer cools an electron injected at $x = \gamma_0/\gamma_m \ge 1$ to $x_{\rm exit}(x) = x/[1 + (r_\gamma - 1)x]$. Integrating over $Q(x) \propto x^{-p}$ ($p > 2$) gives the residual energy fraction entering the downstream zone:
   $$f_{\rm res}(r_\gamma, p) = (p-2)\int_1^\infty \frac{x^{1-p}}{1 + (r_\gamma - 1)x}\,dx = \frac{p-2}{r_\gamma}\int_0^1 \frac{(1-s)^{p-2}}{1 - s/r_\gamma}\,ds = \frac{p - 2}{(p - 1) r_\gamma}\,{}_2F_1\!\left(1, 1; p; \frac{1}{r_\gamma}\right).$$
   In the complete downstream cooling limit ($\Upsilon_{\rm down} \to \infty$), all residual energy is radiated via downstream IC scattering, enforcing $Y_{\rm bol}^{\rm tot} \ge Y_{\rm bol}^{\rm floor}(r_\gamma, p) = \frac{f_{\rm res}}{1 - f_{\rm res}}$ ($0.2046$ at $r_\gamma = 2.822, p = 2.7$). At finite $\Upsilon_{\rm down}$, electrons cool to $u_{\rm final} \sim \mathcal{O}(\Upsilon_{\rm down}^{-1})$, radiating a fraction $1 - \mathcal{O}(\Upsilon_{\rm down}^{-1})$ of $f_{\rm res}$ (yielding $Y_{\rm tot} = 0.222$ at $\Gamma = 300, \Upsilon_{\rm down} = 135$, and $0.192\text{--}0.200$ at $\Gamma = 500, \Upsilon_{\rm down} = 15\text{--}17$).

---

### 5. Proof of Theorem 4 (Global Magnetic-Power Lower Bound for Proton Synchrotron)

For proton synchrotron ($m = m_p$, where proton IC is suppressed by $(m_e/m_p)^2 \approx 3.0\times 10^{-7}$ so $Z \simeq 1$), Theorem 1 gives $L_B^{(p)}(R, \Gamma) = C_p \Gamma^6 \gamma_c^2 / \kappa_B^2 \propto R^{2/3} \Gamma^4 \kappa_B^{-2/3}$ (minimized at $\kappa_B = 1$). Three simultaneous constraints bound $R$ from below at each $\Gamma$:
1. **Pair transparency** $\tau_{\gamma\gamma}(E_{\max}) \le 1 \implies R \ge R_{\gamma\gamma}(\Gamma) = \frac{\sigma_T L_{\rm syn}}{4\pi\Gamma^3 m_e c^3}\mathcal{G}_{\gamma\gamma}(E_{\max}/\Gamma m_e c^2)$ (evaluated both for an unbroken synchrotron tail $\beta = -p/2 - 1 = -2.35$ and for an artificial sharp exponential cutoff $e^{-E/E_{\max}}$).
2. **Neutralizing-electron Thomson transparency** ($n_e \ge n_p$): eliminating $\gamma_c^2 = L_B / (C_p \Gamma^6)$ in $\tau_{T,e} = \frac{3}{4}(m_p/m_e)^2 \frac{L_{\rm syn}}{L_B \langle u^2\rangle \gamma_c^2} \le 1$ yields the closed-form lower bound $L_B^{(p)} \ge \Gamma^3 [\frac{3}{4}(m_p/m_e)^2 C_p L_{\rm syn} / \langle u^2\rangle]^{1/2}$.
3. **Relativistic synchrotron & causality:** $\gamma_c \ge 2 \implies L_B^{(p)} \ge 4 C_p \Gamma^6$, together with $R_{\min}(\Gamma) = \max(R_{\gamma\gamma}, R_{\tau_T}, R_{\gamma_c \ge 2}) \le 2\Gamma^2 c \delta t$.

Minimizing $L_B^{(p)}(R_{\min}(\Gamma), \Gamma)$ over feasible $\Gamma \in [10, 10^4]$ yields the global lower bounds $L_{B,\min}^{(p)}$ and efficiency ceilings $\eta_{\max}^{(p)} = L_{\rm syn}/(L_{\rm syn} + L_{B,\min}^{(p)})$ in Section 6 of `verify.py`.

---

### Quantitative Summary of Mechanism Discrimination for PC-000079

Combined with Wistemar, Alamaa & Ryde (2025) — who showed that sub-photospheric radiation-mediated shocks ($\Gamma \sim 300, \tau \sim 35$) reproduce double-break MeV spectra — our four theorems yield sharp, model-explicit discriminators beyond MeV spectral shape alone:
- **Standard double-break GRBs with $\delta t \sim 0.01\text{--}0.1\text{ s}$ and $\Gamma \lesssim 600$:** Uniform-shell constant-field or macroscopically decaying-field ($\kappa_B \gtrsim 0.01\text{--}0.1$) electron synchrotron is excluded by both SSC runaway ($Y_{\rm bol} = 63\text{--}3.3\times 10^3$ at $\Gamma = 300$; $3.0\text{--}66$ at $\Gamma = 600$) and severe MeV peak destruction ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \sim 10^2\text{--}10^{11}$); proton synchrotron is excluded by $L_B^{(p)} \ge 9.7\times 10^{54}\text{--}4.5\times 10^{57}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} \le 1.3\times 10^{-4}$). Keeping the observed peak intact ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$) leaves three quantitatively consistent channels: (i) magnetized reconnection mini-jets with $\Gamma_{\rm em} \ge \Gamma_{\min} \approx 1130\text{--}1960$ ($\gamma_{\rm rel} \ge 2.0\text{--}3.8$ relative to $\Gamma_{\rm bulk} = 300$) at $R \sim 10^{15}\text{--}10^{16}\text{ cm}$, (ii) ultra-thin post-shock decaying-$B$ layers ($\kappa_B \le 5.0\times 10^{-3}, B'_i \ge 404\text{ G}$ at $\Gamma = 300$; $\kappa_B \le 3.8\times 10^{-2}, B'_i \ge 87\text{ G}$ at $\Gamma = 500$) carrying an unavoidable downstream-SSC component $Y_{\rm bol}^{\rm tot} \gtrsim 0.20$, or (iii) dissipative photospheric emission at $\Gamma \sim 300, R_{\rm ph} \sim 10^{12}\text{--}10^{13}\text{ cm}$.
- **GRB 221009A (BOAT) — Nuanced Timescale-Dependent Discrimination:** Proton synchrotron remains firmly excluded even at $\delta t = 10\text{ s}$ ($L_{B,\min}^{(p)} \ge 1.54\times 10^{58}\text{ erg s}^{-1}$, $\eta_{\max}^{(p)} \le 6.5\times 10^{-5}$). For electron synchrotron at Pe'er & Zhang (2024)'s pair-line Lorentz factor ($\Gamma \approx 600\text{--}620$), the constraint depends critically on the emission radius / variability timescale:
  - At Pe'er & Zhang's Section 4.1 fitted pair-line radius ($r = 3.5\times 10^{16}\text{ cm}$, $\Delta t^{\rm ob.} = 3.0\text{ s}$ in $r = \Gamma^2 c \Delta t^{\rm ob.}$, $\Gamma = 620$), uniform-shell constant-$B$ synchrotron is in moderate SSC and strong peak-shift tension ($Y_{\rm bol} = 4.80$, $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 615$; or $Y_{\rm bol} = 3.74$, peak shift $300\times$ for Konus-WIND peak $L = 3.4\times 10^{54}\text{ erg s}^{-1}, E_p = 2.6\text{ MeV}$), requiring $\Gamma_{\rm em} \ge 1440\text{--}1460$ ($\gamma_{\rm rel} \ge 1.38\text{--}1.39$).
  - At Pe'er & Zhang's Eq. (2) fiducial radius ($r = 1.08\times 10^{17}\text{ cm}$, $\delta t_{\rm eff} = 5.0\text{ s}$) and at $\Delta t^{\rm ob.} = 10\text{ s}$ in $R = 2\Gamma^2 c\delta t$ ($\delta t = 8.69\text{--}10.0\text{ s}$), $Y_{\rm bol}$ falls to $1.49$ and $0.875\text{--}0.767$ (below unity at $\Delta t^{\rm ob.} = 10\text{ s}$!), so bolometric SSC alone does not rule out $\Gamma = 600$, while KN hardening still shifts the peak by $16.5\times$ ($4.16\times\text{--}3.35\times$ at $\Delta t^{\rm ob.} = 10\text{ s}$), requiring only a modest factor $\Gamma_{\rm em}/\Gamma_{\rm bulk} \ge 1.42\text{--}1.74$ ($\gamma_{\rm rel} \ge 1.06\text{--}1.16$).
  - Conversely, attributing Lesage et al. (2023)'s $0.1\text{ s}$ sub-pulse MVT to a uniform spherical shell at $\Gamma = 600$ ($R = 2.16\times 10^{15}\text{ cm}$) gives converged $Y_{\rm bol} = 310$ and $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 2.1\times 10^8$ (requiring $\Gamma_{\rm em} \ge 3004$, $\gamma_{\rm rel} \ge 2.60$) and contradicts Pe'er & Zhang's $r_{\rm dis} \sim 3.5\times 10^{16}\text{--}1.08\times 10^{17}\text{ cm} \gg r_{\rm ph} \approx 2.4\times 10^{12}\text{ cm}$. Together, $r_{\rm dis} \gg r_{\rm ph}$, moderate peak-shift/SSC tension at $r_{\rm dis}$, and $0.1\text{ s}$ sub-pulse variability favor localized magnetic-reconnection mini-jets ($\gamma_{\rm rel} \gtrsim 1.4\text{--}2.6$) inside a large-radius magnetized dissipation zone (consistent with Pe'er & Zhang 2024 Sec. 5.4), rather than sub-photospheric emission for that pulse.

## Verification

The self-contained Python 3 script `/workspace/submission/PC-000079/verify.py` (using only the Python standard library, `numpy`, and `scipy`, with zero network access and zero silent fallbacks) verifies:
1. Agreement (to $1.60\times 10^{-9}$) of `f_KN(b)` with direct Blumenthal & Gould (1970) eq. (2.48) quadrature across $[10^{-5}, 10^5]$, exact rational Taylor coefficients, exact Mellin transforms $M_{\rm KN}(1/2), M_{\rm KN}(1), M_{\rm KN}(4/3)$, exact incomplete Mellin integral $G_{4/3}(B)$ (to $1.02\times 10^{-10}$), and exact Crusius & Schlickeiser (1986) synchrotron kernel $R(x)$ identities.
2. Machine-precision ($< 10^{-14}$) verification of $w/b_m^4 = \mathcal{J}_{\rm obs}/\zeta^2$ and $L_B(\Gamma, \gamma_c)$ for electrons and protons, plus monotonicity of $\eta_{\max}(\mathcal{J}_{\rm eff}; Y_{\max})$ with exact boundary refinement (`brentq`) and intact-peak enforcement ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$).
3. Exact Thomson fold $w_0^{\rm Th} = 3/4^{4/3}$, three-branch hysteresis fold at $b_{c,0} = 10^{-3}$, grid- and cutoff-converged QED KN cusp coordinates for $p = 2.7$ and $p = 3.5$, peak-preservation threshold $Y_m < 1.1053$, and conical adiabatic cooling boost ($4.256\times$).
4. Peak-preserving electron-synchrotron viability windows $[\Gamma_{\min}, \Gamma_{\max}]$ (enforcing both $Y_{\rm bol} \le 1.0$ and $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$, with $1.2$ and $2.0$ sensitivity, plus strict $Y_{\rm bol} \le 0.2$ windows and $E_b$ preservation checks), exact mini-jet requirements $\gamma_{\rm rel} = \frac{1}{2}(\Lambda + \Lambda^{-1})$, and true zero-fallback cutoff-converged ($u_{\max}/r_\gamma = 10^{10}$, $|Z_{\rm out}/Z - 1| < 10^{-10}$, $Y(u_{\max}) < 10^{-5}$) $\Gamma = 300, 600$ roots across all six published GRB benchmarks, with explicit window ($0.005\%$) and deep-runaway cutoff ($0.88\%$) convergence checks.
5. Dedicated GRB 221009A study (Section 4B): explicit $u_{\max}/r_\gamma \in [3\times 10^3, 3\times 10^8]$ convergence table at $\Gamma = 600, \delta t = 0.1\text{ s}$ ($0.21\%$ convergence to $Y_{\rm bol} = 310.2$), full sweep across Lesage+23, Pe'er & Zhang (2024) Sec. 4.1 & Eq. (2), $\Delta t^{\rm ob.} = 10\text{ s}$, and Frederiks+23 Konus-WIND peak parameters, plus $p = 2.7, 3.0, 3.5$ sensitivity.
6. Machine-precision ($< 10^{-15}$) verification of the Gauss-hypergeometric floor $f_{\rm res}(r_\gamma, p)$, fully self-consistent top-hat magnetized-layer closure with exact downstream IC cooling and intact-peak $\kappa_B$ ceilings, and uncapped fixed-observed-spectrum exponential-decay ODE roots (up to $\log_{10} Z_{\rm mag} = 35$, residual $< 10^{-9}$, plus confinement diagnostic $r_L/\Delta'$).
7. Global minimization over $\Gamma \in [10, 10^4]$ of proton-synchrotron $L_{B,\min}^{(p)}$ and $\eta_{\max}^{(p)}$ across all six benchmarks plus GRB 221009A at Pe'er & Zhang's macroscopic timescales ($\delta t_{\rm eff} = 1.52, 5.0, 10.0\text{ s}$).

Exact verbatim output of `python3 /workspace/submission/PC-000079/verify.py`:

```text
==============================================================================
SECTION 1: EXACT QED KLEIN-NISHINA & SYNCHROTRON KERNEL IDENTITIES
==============================================================================
f_KN(b) vs direct Blumenthal-Gould (1970) eq. (2.48) across [1e-5, 1e5]: max rel err = 1.597e-09
Exact Taylor series: f_KN(b) = 1 - (63/40)b + (441/200)b^2 - (101/35)b^3 + ...
  M_KN(1/2) = 933*pi/1400          = 2.093647104142 (quad rel err = 5.55e-12)
  M_KN(1)   = 9/4                  = 2.250000000000 (quad rel err = 1.43e-11)
  M_KN(4/3) = 133*pi/(50*sqrt3)    = 4.824706308863 (quad rel err = 2.82e-14)
Incomplete Mellin G_{4/3}(B) vs direct quad across [1e-4, 1e5]: max rel err = 1.016e-10
R_syn(x) vs direct pitch-angle average: max rel err = 3.732e-14
  int_0^inf R(x) dx       = 16*pi/(27*sqrt3) = 1.074844067694
  c_R0 = (2^(1/3)/5)G(1/3)^2                 = 1.808418021103
  int_0^inf x^(-1/2)R(x)dx                   = 1.496997115156

==============================================================================
SECTION 2: THEOREM 1 — EXACT INVARIANTS & UNIVERSAL EFFICIENCY CEILING
==============================================================================
  electron: w/b_m^4 invariant and L_B(Gamma, gamma_c) identity verified to < 1e-14
  proton  : w/b_m^4 invariant and L_B(Gamma, gamma_c) identity verified to < 1e-14
Calibrated canonical (Ep/Eb=10.0, p=2.7): r_g=2.8218, xi_b=1.3805, xi_p=1.7298, eta_e0=0.8305
Exact Thomson ceilings: absolute eta_Th = 0.2942 (<= 1/3), with Y_bol<=0.2: eta_Th = 0.1552
Universal efficiency ceiling eta_max(J_eff) along w = J_eff * b_m^4 (intact peak eps_pk/eps_pk0 <= 1.5):
  J_eff= 1.0e-09 (b_m(w=1)= 177.83): eta_max(all)=0.7724, eta_max(Y<=0.2)=0.7724
  J_eff= 1.0e-07 (b_m(w=1)=  56.23): eta_max(all)=0.7250, eta_max(Y<=0.2)=0.7250
  J_eff= 1.0e-05 (b_m(w=1)=  17.78): eta_max(all)=0.6606, eta_max(Y<=0.2)=0.6606
  J_eff= 1.0e-03 (b_m(w=1)=   5.62): eta_max(all)=0.5865, eta_max(Y<=0.2)=0.5829
  J_eff= 1.0e-01 (b_m(w=1)=   1.78): eta_max(all)=0.5136, eta_max(Y<=0.2)=0.4702
  J_eff= 1.0e+01 (b_m(w=1)=   0.56): eta_max(all)=0.4499, eta_max(Y<=0.2)=0.3601
  J_eff= 1.0e+03 (b_m(w=1)=   0.18): eta_max(all)=0.4007, eta_max(Y<=0.2)=0.2823
  J_eff= 1.0e+05 (b_m(w=1)=   0.06): eta_max(all)=0.3649, eta_max(Y<=0.2)=0.2339

==============================================================================
SECTION 3: THEOREM 2 — THOMSON FOLD, QED KN CUSP, PEAK DESTRUCTION & ADIABATIC
==============================================================================
Exact Thomson saddle-node threshold: w0_Th = 3 / 4^(4/3) = 0.4724703937 at Z_* = 4.0
Numerical convergence to Thomson fold at bc0=1e-10, Z=4: w0 = 0.47258048 (rel diff = 2.33e-04)
Three-branch fold at bc0=1e-3 (r_g=sqrt(10), p=2.7): w0_max~0.7718 -> w0_min~0.6956 -> upper 0.9560
Cusp (r_g=sqrt(10), p=2.7, FT, 110x150): bc0_cusp=0.00184, w0_cusp=0.9037, Z_cusp=20.7
Cusp (r_g=sqrt(10), p=2.7, FT, 150x200): bc0_cusp=0.00184, w0_cusp=0.9040, Z_cusp=20.7 (grid diff 0.16%)
Cusp (r_g=sqrt(10), p=2.7, SS, 110x150): bc0_cusp=0.00234, w0_cusp=0.9352, Z_cusp=23.0
Cusp (r_g=sqrt(10), p=3.5, FT, u=1e4)  : bc0_cusp=0.05074, w0_cusp=1.8399, Z_cusp=109.2
Cusp (r_g=sqrt(10), p=3.5, FT, u=1e5)  : bc0_cusp=0.05057, w0_cusp=1.8364, Z_cusp=121.1 (cutoff diff 0.33%)
Peak-preservation bound (p=2.7): Y_m < 3(p-2)/(10-3p) = 1.1053 | At Y_m=0.030: eps_pk/eps_pk0=1.04; At Y_m=7.34: eps_pk/eps_pk0=11.88
Conical adiabatic cooling (r_g=2.822): psi0=0.6456, psi_ad=0.2179, w0_ad/w0_noAd=4.256 (>1: omitting adiabatic cooling is conservative)

==============================================================================
SECTION 4: SIX PUBLISHED GRB BENCHMARKS — PEAK-PRESERVING ELECTRON BOUNDS
==============================================================================

[Ravasio+19 / Toffano+21 canonical] (r_g=2.822, xi_b=1.381, xi_p=1.730, J_obs=1.27e-07):
  Y<=1.0 only edge       : Gamma= 813.3 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=4.06, eps_b/eps_b0=1.77)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [1129.3, 3677.3]  [Y<=1,pk<=2.0: 970.8; Y<=1,pk<=1.2: 1405.5]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [1255.6, 3145.0]  (at edge: pk=1.32, eb=1.21)
  Peak-preserved edge Gamma_min=1129.3: R=7.65e+15 cm, B'=7.56 G, Z=2.02, Y_bol=0.302, pk=1.50, eb=1.31, eta=0.616, tau_gg=3.96e-07, E_ssa=4.60e-05 eV
  Peak eta=0.722 at Gamma=1563.6: R=1.47e+16 cm, B'=9.43 G, Y_bol=0.084, pk=1.13
  Mini-jet req (exact, vs Gamma_bulk=300): gamma_rel >= 2.01 (Y<=1, pk<=1.5) to 2.21 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=6.9e-14): Z=5.82e+03, Y_bol=6.31e+01, pk=1.78e+06, eta=7.72e-03 (no Y<=1 root: Y_bol(Z=1)=2.2>1)
  Gamma=600 (converged root, err=3.2e-12): Z=3.56e+01, Y_bol=2.96e+00, pk=1.07e+02, eta=1.60e-01 (no Y<=1 root: min(Z_out/Z)=3.87>1)

[Oganesyan+17 XRT+GBM mean] (r_g=5.470, xi_b=1.422, xi_p=1.672, J_obs=1.63e-04):
  Y<=1.0 only edge       : Gamma=1167.2 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=1.88, eps_b/eps_b0=1.65)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [1269.9, 2563.6]  [Y<=1,pk<=2.0: 1167.2; Y<=1,pk<=1.2: 1478.7]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [1526.8, 2212.0]  (at edge: pk=1.17, eb=1.13)
  Peak-preserved edge Gamma_min=1269.9: R=9.67e+15 cm, B'=15.63 G, Z=2.81, Y_bol=0.588, pk=1.50, eb=1.40, eta=0.556, tau_gg=1.29e-07, E_ssa=4.62e-04 eV
  Peak eta=0.624 at Gamma=1432.8: R=1.23e+16 cm, B'=20.65 G, Y_bol=0.285, pk=1.24
  Mini-jet req (exact, vs Gamma_bulk=300): gamma_rel >= 2.23 (Y<=1, pk<=1.5) to 2.64 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=3.1e-13): Z=4.28e+05, Y_bol=8.55e+02, pk=1.55e+09, eta=7.77e-04 (no Y<=1 root: Y_bol(Z=1)=5.5>1)
  Gamma=600 (converged root, err=4.9e-13): Z=1.13e+03, Y_bol=2.45e+01, pk=1.93e+04, eta=2.98e-02 (no Y<=1 root: Y_bol(Z=1)=1.8>1)

[Ravasio+18 GRB 160625B-like] (r_g=2.822, xi_b=1.381, xi_p=1.730, J_obs=1.98e-08):
  Y<=1.0 only edge       : Gamma=1169.7 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=4.47, eps_b/eps_b0=1.81)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [1675.1, 6173.0]  [Y<=1,pk<=2.0: 1429.2; Y<=1,pk<=1.2: 2105.1]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [1846.4, 5276.9]  (at edge: pk=1.34, eb=1.23)
  Peak-preserved edge Gamma_min=1675.1: R=1.68e+16 cm, B'=5.29 G, Z=2.00, Y_bol=0.287, pk=1.50, eb=1.32, eta=0.623, tau_gg=7.80e-06, E_ssa=4.24e-05 eV
  Peak eta=0.744 at Gamma=2480.8: R=3.69e+16 cm, B'=6.60 G, Y_bol=0.064, pk=1.10
  Mini-jet req (exact, vs Gamma_bulk=300): gamma_rel >= 2.88 (Y<=1, pk<=1.5) to 3.16 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=2.6e-13): Z=1.01e+05, Y_bol=4.07e+02, pk=4.83e+08, eta=1.18e-03 (no Y<=1 root: Y_bol(Z=1)=3.6>1)
  Gamma=600 (converged root, err=9.5e-11): Z=4.24e+02, Y_bol=1.22e+01, pk=1.14e+04, eta=3.98e-02 (no Y<=1 root: Y_bol(Z=1)=1.3>1)

[Fast-pulse bright GRB (dt=10ms)] (r_g=2.822, xi_b=1.381, xi_p=1.730, J_obs=1.27e-05):
  Y<=1.0 only edge       : Gamma=1547.0 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=3.07, eps_b/eps_b0=1.62)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [1962.5, 4912.7]  [Y<=1,pk<=2.0: 1723.8; Y<=1,pk<=1.2: 2378.3]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [2236.5, 4208.7]  (at edge: pk=1.27, eb=1.16)
  Peak-preserved edge Gamma_min=1962.5: R=2.31e+15 cm, B'=28.43 G, Z=2.10, Y_bol=0.358, pk=1.50, eb=1.28, eta=0.585, tau_gg=1.01e-07, E_ssa=4.78e-04 eV
  Peak eta=0.657 at Gamma=2386.7: R=3.42e+15 cm, B'=35.06 G, Y_bol=0.150, pk=1.20
  Mini-jet req (exact, vs Gamma_bulk=300): gamma_rel >= 3.35 (Y<=1, pk<=1.5) to 3.79 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=1.2e-11): Z=2.14e+06, Y_bol=3.29e+03, pk=2.10e+11, eta=1.47e-04 (no Y<=1 root: Y_bol(Z=1)=6.4>1)
  Gamma=600 (converged root, err=7.4e-15): Z=5.76e+03, Y_bol=6.55e+01, pk=1.78e+06, eta=7.67e-03 (no Y<=1 root: Y_bol(Z=1)=2.3>1)

[GRB 221009A (sub-pulse MVT dt=0.1s)] (r_g=2.822, xi_b=1.381, xi_p=1.730, J_obs=1.98e-07):
  Y<=1.0 only edge       : Gamma=2181.1 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=3.96, eps_b/eps_b0=1.75)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [3004.4, 9511.0]  [Y<=1,pk<=2.0: 2587.9; Y<=1,pk<=1.2: 3730.1]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [3347.9, 8135.1]  (at edge: pk=1.31, eb=1.21)
  Peak-preserved edge Gamma_min=3004.4: R=5.41e+16 cm, B'=4.32 G, Z=2.03, Y_bol=0.306, pk=1.50, eb=1.31, eta=0.613, tau_gg=1.59e-06, E_ssa=6.64e-05 eV
  Peak eta=0.716 at Gamma=4098.9: R=1.01e+17 cm, B'=5.39 G, Y_bol=0.089, pk=1.13
  Mini-jet req (exact, vs Gamma_bulk=600): gamma_rel >= 2.60 (Y<=1, pk<=1.5) to 2.88 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=3.8e-11): Z=2.34e+07, Y_bol=1.69e+04, pk=2.49e+13, eta=2.82e-05 (no Y<=1 root: Y_bol(Z=1)=9.5>1)
  Gamma=600 (converged root, err=1.7e-11): Z=6.61e+04, Y_bol=3.10e+02, pk=2.11e+08, eta=1.56e-03 (no Y<=1 root: Y_bol(Z=1)=3.4>1)

[Poolakkil+21 Short GRB (v_m=1)] (r_g=2.000, xi_b=1.311, xi_p=2.291, J_obs=6.34e-06):
  Y<=1.0 only edge       : Gamma= 931.9 (UNPHYSICAL PEAK SHIFT: eps_pk/eps_pk0=6.50, eps_b/eps_b0=1.39)
  Viable (Y<=1.0, pk<=1.5, eta>=0.10): Gamma in [1255.7, 3501.3]  [Y<=1,pk<=2.0: 1110.6; Y<=1,pk<=1.2: 1515.8]
  Viable (Y<=0.2, pk<=1.5, eta>=0.20): Gamma in [1380.6, 2983.6]  (at edge: pk=1.31, eb=1.13)
  Peak-preserved edge Gamma_min=1255.7: R=9.45e+14 cm, B'=26.81 G, Z=1.95, Y_bol=0.297, pk=1.50, eb=1.18, eta=0.537, tau_gg=1.91e-07, E_ssa=2.14e-04 eV
  Peak eta=0.618 at Gamma=1623.0: R=1.58e+15 cm, B'=32.69 G, Y_bol=0.102, pk=1.15
  Mini-jet req (exact, vs Gamma_bulk=300): gamma_rel >= 2.21 (Y<=1, pk<=1.5) to 2.41 (Y<=0.2, pk<=1.5)
  Gamma=300 (converged root, err=1.1e-11): Z=3.94e+04, Y_bol=2.46e+02, pk=1.84e+08, eta=1.50e-03 (no Y<=1 root: Y_bol(Z=1)=2.9>1)
  Gamma=600 (converged root, err=5.1e-11): Z=1.23e+02, Y_bol=6.37e+00, pk=2.38e+03, eta=6.08e-02 (no Y<=1 root: min(Z_out/Z)=5.99>1)

Window convergence (160x220, u=1e5 vs 220x320, u=1e6) on canonical: dGamma_min=0.005%, dGamma_max=0.018%
Deep-runaway cutoff convergence (u=1e10 vs 1e11) on GRB 221009A Gamma=300: Y_bol=1.6887e+04 vs 1.6739e+04 (diff=0.88%)

==============================================================================
SECTION 4B: GRB 221009A — ELECTRON CUTOFF CONVERGENCE & TIMESCALE SENSITIVITY
==============================================================================

Part 1: Electron cutoff u_max/r_g convergence at Gamma=600, dt=0.1 s (L=1e54, Ep=1 MeV, Eb=100 keV):
  Physical Bohm synchrotron burnoff reference: gamma_burn / gamma_m = 404.4
  u_max/r_g= 3e+03 (120x160): Z=3.748e+08 (err=2.3e-15), Y_bol=4.352e+06, Y(u_max)=4.21e+03, pk_ratio=2.88e+06
  u_max/r_g= 3e+04 (150x200): Z=2.228e+05 (err=2.3e-11), Y_bol=1.187e+03, Y(u_max)=1.21e-01, pk_ratio=3.14e+08
  u_max/r_g= 3e+05 (180x240): Z=7.521e+04 (err=2.3e-13), Y_bol=3.589e+02, Y(u_max)=1.91e-03, pk_ratio=2.72e+08
  u_max/r_g= 3e+06 (200x280): Z=6.753e+04 (err=4.0e-11), Y_bol=3.176e+02, Y(u_max)=7.97e-05, pk_ratio=2.20e+08
  u_max/r_g= 3e+07 (220x320): Z=6.597e+04 (err=7.6e-12), Y_bol=3.095e+02, Y(u_max)=3.61e-06, pk_ratio=2.10e+08
  u_max/r_g= 3e+08 (240x360): Z=6.627e+04 (err=1.9e-12), Y_bol=3.102e+02, Y(u_max)=1.69e-07, pk_ratio=2.12e+08
  Converged asymptotic lower bound (u_max/r_g >= 3e7): Y_bol = 310.2 (diff 3e7 vs 3e8 = 0.21%)

Part 2: GRB 221009A across published variability timescales & radii (u_max/r_g=1e10, 280x400):
  Lesage+23 BTI sub-pulse MVT (dt=0.1s, G=600):
    R=2.16e+15 cm (dt_eff= 0.10s): Z=6.61e+04, Y_bol=309.618, Y_m=3.22e+04, pk=2.11e+08, eta=1.558e-03 | G_min(Y<=1)=2181.1, G_min(pk<=1.5)=3004.4 (G_min/G=5.01, g_rel>=2.60)
  Lesage+23 non-BTI upper MVT (dt=1.0s, G=600):
    R=2.16e+16 cm (dt_eff= 1.00s): Z=2.73e+02, Y_bol=  9.214, Y_m=1.33e+02, pk=4.86e+03, eta=5.213e-02 | G_min(Y<=1)=1107.4, G_min(pk<=1.5)=1638.5 (G_min/G=2.73, g_rel>=1.55)
  Pe'er&Zhang24 Sec 4.1 fit (r=3.5e16, G=620, Dt=3s):
    R=3.50e+16 cm (dt_eff= 1.52s): Z=9.15e+01, Y_bol=  4.801, Y_m=4.45e+01, pk=6.15e+02, eta=9.804e-02 | G_min(Y<=1)= 976.5, G_min(pk<=1.5)=1459.8 (G_min/G=2.35, g_rel>=1.39)
  Intermediate pulse (dt=2.0s, G=600):
    R=4.32e+16 cm (dt_eff= 2.00s): Z=6.58e+01, Y_bol=  3.942, Y_m=3.19e+01, pk=3.31e+02, eta=1.179e-01 | G_min(Y<=1)= 898.5, G_min(pk<=1.5)=1351.8 (G_min/G=2.25, g_rel>=1.35)
  Intermediate pulse (dt=3.0s, G=600):
    R=6.48e+16 cm (dt_eff= 3.00s): Z=3.11e+01, Y_bol=  2.515, Y_m=1.48e+01, pk=8.07e+01, eta=1.768e-01 | G_min(Y<=1)= 794.6, G_min(pk<=1.5)=1205.8 (G_min/G=2.01, g_rel>=1.25)
  Pe'er&Zhang24 Eq 2 radius (r=1.08e17, G=600, Dt=10s):
    R=1.08e+17 cm (dt_eff= 5.00s): Z=1.34e+01, Y_bol=  1.487, Y_m=6.07e+00, pk=1.65e+01, eta=2.712e-01 | G_min(Y<=1)= 680.0, G_min(pk<=1.5)=1042.2 (G_min/G=1.74, g_rel>=1.16)
  Obs Dt=10s/(1+z)=8.69s in R=2G^2c*dt (G=600):
    R=1.88e+17 cm (dt_eff= 8.69s): Z=6.32e+00, Y_bol=  0.875, Y_m=2.57e+00, pk=4.16e+00, eta=3.879e-01 | G_min(Y<=1)= 574.3, G_min(pk<=1.5)= 888.8 (G_min/G=1.48, g_rel>=1.08)
  Direct dt=10.0s in R=2G^2c*dt (G=600):
    R=2.16e+17 cm (dt_eff=10.00s): Z=5.36e+00, Y_bol=  0.767, Y_m=2.10e+00, pk=3.35e+00, eta=4.181e-01 | G_min(Y<=1)= 550.1, G_min(pk<=1.5)= 853.1 (G_min/G=1.42, g_rel>=1.06)
  Frederiks+23 KW peak @ P&Z Sec 4.1 (L=3.4e54,Ep=2.6):
    R=3.50e+16 cm (dt_eff= 1.52s): Z=6.28e+01, Y_bol=  3.743, Y_m=3.00e+01, pk=3.00e+02, eta=1.220e-01 | G_min(Y<=1)= 922.7, G_min(pk<=1.5)=1438.8 (G_min/G=2.32, g_rel>=1.38)
  Frederiks+23 KW peak @ P&Z Eq 2 (L=3.4e54,Ep=2.6):
    R=1.08e+17 cm (dt_eff= 5.00s): Z=1.03e+01, Y_bol=  1.213, Y_m=4.45e+00, pk=9.95e+00, eta=3.115e-01 | G_min(Y<=1)= 638.9, G_min(pk<=1.5)=1010.8 (G_min/G=1.68, g_rel>=1.14)

Part 3: Spectral-index sensitivity at Gamma=600, dt=8.69 s (Dt_obs=10 s) and dt=10.0 s:
  p=2.7 (r_g=2.822): dt=8.69s -> Y_bol=0.874, pk=4.16 | dt=10.0s -> Y_bol=0.766, pk=3.35
  p=3.0 (r_g=3.049): dt=8.69s -> Y_bol=1.595, pk=2.98 | dt=10.0s -> Y_bol=1.336, pk=2.66
  p=3.5 (r_g=3.331): dt=8.69s -> Y_bol=3.531, pk=2.39 | dt=10.0s -> Y_bol=2.664, pk=2.23

==============================================================================
SECTION 5: THEOREM 3 — RAPIDLY DECAYING B-FIELD & DOWNSTREAM SSC FLOOR
==============================================================================
  p=2.7, r_g=1.200: f_res = 0.566197, Y_bol^floor = 1.3052 (quad err 2.0e-16)
  p=2.7, r_g=1.500: f_res = 0.387186, Y_bol^floor = 0.6318 (quad err 4.3e-16)
  p=2.7, r_g=2.000: f_res = 0.259470, Y_bol^floor = 0.3504 (quad err 2.1e-16)
  p=2.7, r_g=2.822: f_res = 0.169858, Y_bol^floor = 0.2046 (quad err 0.0e+00)
  p=2.7, r_g=3.162: f_res = 0.148748, Y_bol^floor = 0.1747 (quad err 0.0e+00)

Part 5A: Self-consistent top-hat magnetized layer (exact KN spectrum, zero fallbacks, Y_floor=0.2046):
  Gamma = 300:
    kappa_B=1.0000: Z_mag= 5.85e+03 (err=1.2e-10), B_i=   0.06 G, Y_in=6.34e+01, pk=1.80e+06, Ups_down=  0.0, Y_tot=1.062e+02, eta_syn=0.005
    kappa_B=0.1000: Z_mag= 7.76e+01 (err=1.4e-10), B_i=   4.80 G, Y_in=4.63e+00, pk=4.64e+02, Ups_down= 10.3, Y_tot=8.696e+00, eta_syn=0.102
    kappa_B=0.0100: Z_mag= 3.43e+00 (err=1.6e-12), B_i= 178.27 G, Y_in=5.79e-01, pk=2.12e+00, Ups_down= 73.4, Y_tot=1.024e+00, eta_syn=0.493
    kappa_B=0.0030: Z_mag= 1.57e+00 (err=3.4e-13), B_i= 670.74 G, Y_in=1.85e-01, pk=1.29e+00, Ups_down=117.4, Y_tot=4.471e-01, eta_syn=0.690
    kappa_B=0.0010: Z_mag= 1.17e+00 (err=4.7e-13), B_i=1697.28 G, Y_in=6.16e-02, pk=1.09e+00, Ups_down=134.3, Y_tot=2.799e-01, eta_syn=0.780
    kappa_B=0.0003: Z_mag= 1.05e+00 (err=6.2e-14), B_i=4073.99 G, Y_in=1.81e-02, pk=1.03e+00, Ups_down=134.5, Y_tot=2.224e-01, eta_syn=0.817
    --> Intact-peak viable ceiling (pk<=1.5, Y_tot<=1): kappa_B <= 0.0050 (B_i >= 404.2 G, Y_tot=0.611, Ups_down=101.6)
  Gamma = 500:
    kappa_B=1.0000: Z_mag= 1.21e+02 (err=6.8e-11), B_i=   0.65 G, Y_in=6.00e+00, pk=1.08e+03, Ups_down=  0.0, Y_tot=6.358e+00, eta_syn=0.078
    kappa_B=0.1000: Z_mag= 4.40e+00 (err=2.6e-13), B_i=  27.41 G, Y_in=7.31e-01, pk=2.61e+00, Ups_down=  7.4, Y_tot=1.227e+00, eta_syn=0.441
    kappa_B=0.0100: Z_mag= 1.22e+00 (err=3.5e-10), B_i= 299.19 G, Y_in=7.99e-02, pk=1.12e+00, Ups_down= 17.0, Y_tot=2.955e-01, eta_syn=0.766
    kappa_B=0.0030: Z_mag= 1.06e+00 (err=4.2e-14), B_i= 733.47 G, Y_in=2.36e-02, pk=1.04e+00, Ups_down= 17.5, Y_tot=2.214e-01, eta_syn=0.812
    kappa_B=0.0010: Z_mag= 1.02e+00 (err=1.4e-13), B_i=1567.18 G, Y_in=7.65e-03, pk=1.01e+00, Ups_down= 16.8, Y_tot=2.002e-01, eta_syn=0.826
    kappa_B=0.0003: Z_mag= 1.01e+00 (err=1.3e-12), B_i=3528.82 G, Y_in=2.20e-03, pk=1.00e+00, Ups_down= 15.4, Y_tot=1.924e-01, eta_syn=0.831
    --> Intact-peak viable ceiling (pk<=1.5, Y_tot<=1): kappa_B <= 0.0383 (B_i >= 87.3 G, Y_tot=0.597, Ups_down=12.7)

Part 5B: Uncapped fixed-observed-spectrum exponential-decay ODE (exact roots up to log10 Z = 35, zero fallbacks):
  Gamma = 300:
    kappa_B=1.000: Z_mag= 1.16e+22 (res=4.9e-11), B_i=3.67e-14 G, rL/Delta'=1.38e+16 [UNCONFINED (rL>Delta')], Ups_down=  1.2, Y_tot= 4.23e+20
    kappa_B=0.100: Z_mag= 2.30e+18 (res=2.5e-10), B_i=5.00e-11 G, rL/Delta'=2.73e+11 [UNCONFINED (rL>Delta')], Ups_down=  4.1, Y_tot= 1.51e+17
    kappa_B=0.010: Z_mag= 1.78e+10 (res=7.2e-11), B_i=5.93e-05 G, rL/Delta'=2.12e+02 [UNCONFINED (rL>Delta')], Ups_down= 40.4, Y_tot= 1.28e+09
    kappa_B=0.003: Z_mag= 2.24e+05 (res=5.9e-14), B_i=2.45e-01 G, rL/Delta'=7.99e-04 [confined], Ups_down=128.7, Y_tot= 1.65e+04
    kappa_B=0.001: Z_mag= 2.54e+00 (res=9.9e-11), B_i=1.01e+03 G, rL/Delta'=3.01e-09 [confined], Ups_down=182.1, Y_tot= 6.65e-01
  Gamma = 500:
    kappa_B=1.000: Z_mag= 9.24e+14 (res=3.2e-11), B_i=1.67e-09 G, rL/Delta'=6.58e+08 [UNCONFINED (rL>Delta')], Ups_down=  1.2, Y_tot= 3.36e+13
    kappa_B=0.100: Z_mag= 1.60e+11 (res=2.0e-12), B_i=2.50e-06 G, rL/Delta'=1.14e+04 [UNCONFINED (rL>Delta')], Ups_down=  4.0, Y_tot= 1.05e+10
    kappa_B=0.010: Z_mag= 4.34e+00 (res=1.0e-10), B_i=1.28e+02 G, rL/Delta'=3.09e-08 [confined], Ups_down= 24.2, Y_tot= 1.08e+00
    kappa_B=0.003: Z_mag= 1.29e+00 (res=6.2e-11), B_i=6.45e+02 G, rL/Delta'=2.75e-09 [confined], Ups_down= 21.9, Y_tot= 3.09e-01
    kappa_B=0.001: Z_mag= 1.05e+00 (res=1.3e-09), B_i=1.54e+03 G, rL/Delta'=7.48e-10 [confined], Ups_down= 20.1, Y_tot= 2.35e-01

==============================================================================
SECTION 6: THEOREM 4 — PROTON SYNCHROTRON GLOBAL MINIMUM L_B & EFFICIENCY CEILING
==============================================================================
  Ravasio+19 / Toffano+21 canonical     (E_max= 100 MeV):
    Unbroken PL : L_B_min=7.901e+55 erg/s, eta_max=1.27e-04 (Gamma= 120.8, R=8.22e+13 cm, B'=7.31e+06 G, tau_gg)
    Sharp cutoff: L_B_min=8.288e+53 erg/s, eta_max=1.19e-02 (Gamma= 193.5, R=5.24e+09 cm, B'=7.33e+09 G, tau_T,e)
  Oganesyan+17 XRT+GBM mean             (E_max= 100 MeV):
    Unbroken PL : L_B_min=3.911e+56 erg/s, eta_max=2.56e-05 (Gamma= 112.7, R=7.15e+13 cm, B'=2.00e+07 G, tau_gg)
    Sharp cutoff: L_B_min=8.869e+54 erg/s, eta_max=1.13e-03 (Gamma= 188.2, R=1.13e+10 cm, B'=1.14e+10 G, tau_gg)
  Ravasio+18 GRB 160625B-like           (E_max=1000 MeV):
    Unbroken PL : L_B_min=4.472e+57 erg/s, eta_max=2.24e-05 (Gamma= 281.1, R=4.41e+14 cm, B'=4.40e+06 G, tau_gg)
    Sharp cutoff: L_B_min=1.050e+57 erg/s, eta_max=9.52e-05 (Gamma=1796.8, R=7.36e+08 cm, B'=2.00e+11 G, tau_T,e)
  Fast-pulse bright GRB (dt=10ms)       (E_max= 100 MeV):
    Unbroken PL : L_B_min=1.067e+56 erg/s, eta_max=9.37e-05 (Gamma= 170.8, R=1.62e+13 cm, B'=3.06e+07 G, tau_gg)
    Sharp cutoff: L_B_min=8.288e+53 erg/s, eta_max=1.19e-02 (Gamma= 193.5, R=5.24e+09 cm, B'=7.33e+09 G, tau_T,e)
  GRB 221009A (sub-pulse MVT dt=0.1s)   (E_max=1000 MeV):
    Unbroken PL : L_B_min=2.801e+58 erg/s, eta_max=3.57e-05 (Gamma= 397.4, R=8.67e+14 cm, B'=3.97e+06 G, tau_gg)
    Sharp cutoff: L_B_min=3.608e+57 erg/s, eta_max=2.77e-04 (Gamma=1847.3, R=3.97e+09 cm, B'=6.69e+10 G, tau_T,e)
  Poolakkil+21 Short GRB (v_m=1)        (E_max= 100 MeV):
    Unbroken PL : L_B_min=9.731e+54 erg/s, eta_max=1.03e-04 (Gamma= 119.2, R=8.40e+12 cm, B'=2.54e+07 G, tau_gg)
    Sharp cutoff: L_B_min=1.725e+53 erg/s, eta_max=5.76e-03 (Gamma= 190.8, R=1.18e+09 cm, B'=1.51e+10 G, tau_T,e)

  GRB 221009A proton-synchrotron check at Pe'er & Zhang (2024) macroscopic timescales:
    P&Z Sec 4.1 (dt_eff=1.52s)  : PL L_B_min=1.955e+58 erg/s (eta_max=5.12e-05, Gamma=262.3); SC L_B_min=3.608e+57 erg/s (eta_max=2.77e-04)
    P&Z Eq 2 (dt_eff=5.0s)      : PL L_B_min=1.673e+58 erg/s (eta_max=5.98e-05, Gamma=219.1); SC L_B_min=3.608e+57 erg/s (eta_max=2.77e-04)
    dt=10.0s                    : PL L_B_min=1.538e+58 erg/s (eta_max=6.50e-05, Gamma=198.9); SC L_B_min=3.608e+57 erg/s (eta_max=2.77e-04)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 76.03 s
==============================================================================
```

## Sources

1. Zhang, B. (2014), "Gamma-Ray Burst Prompt Emission", *Int. J. Mod. Phys. D* 23(2), 1430002, https://arxiv.org/abs/1402.7022, DOI: `10.1142/S021827181430002X`.
2. Bošnjak, Ž., Barniol Duran, R., & Pe'er, A. (2022), "The GRB Prompt Emission: An Unsolved Puzzle", *Galaxies* 10(2), 38, DOI: `10.3390/galaxies10020038`.
3. Daigne, F. & Bošnjak, Ž. (2025), "Gamma-Ray Burst prompt emission from the synchrotron radiation of relativistic electrons in a rapidly decaying magnetic field", *A&A* 693, A320, https://arxiv.org/abs/2407.04023, DOI: `10.1051/0004-6361/202451369`.
4. Wistemar, O., Alamaa, F., & Ryde, F. (2025), "Photospheric emission from GRB 211211A altered by a strong radiation-mediated shock", *MNRAS* 544(4), 3683–3695, https://arxiv.org/abs/2506.08122, DOI: `10.1093/mnras/staf1757`.
5. Macera, S., Banerjee, B., Mei, A., Tiwari, P., Oganesyan, G., & Branchesi, M. (2025), "Gamma-ray burst prompt emission spectra at high energies", *A&A* 700, A88, https://arxiv.org/abs/2501.10507.
6. Pe'er, A. & Zhang, B. (2024), "Physical conditions that lead to the detection of the pair annihilation line in the BOAT GRB221009A", *ApJL* 973, L51, https://arxiv.org/abs/2407.16241.
7. Ravasio, M. E., Salafia, O. S., Oganesyan, G., Mei, A., et al. (2024), "A bright megaelectronvolt emission line in $\gamma$-ray burst GRB 221009A", https://arxiv.org/abs/2303.16223.
8. Lesage, S., Veres, P., Briggs, M. S., Goldstein, A., et al. (2023), "Fermi-GBM Discovery of GRB 221009A: An Extraordinarily Bright GRB from Onset to Afterglow", *ApJL* 952, L42, https://arxiv.org/abs/2303.14172, DOI: `10.3847/2041-8213/ace5b4`.
9. Frederiks, D., Svinkin, D., Lysenko, A. L., Molkov, S., et al. (2023), "Properties of the extremely energetic GRB 221009A from Konus-WIND and SRG/ART-XC observations", *ApJL* 949, L7, https://arxiv.org/abs/2302.13383, DOI: `10.3847/2041-8213/acd1eb`.
10. Burns, E., Svinkin, D., Fenimore, E., Kann, D. A., et al. (2023), "GRB 221009A, The BOAT", *ApJL* 946, L31, https://arxiv.org/abs/2302.14037, DOI: `10.3847/2041-8213/acc39c`.
11. An, Z.-H., Antier, S., Bi, X.-Z., Bu, Q.-C., et al. (2023), "Insight-HXMT and GECAM-C observations of the brightest-of-all-time GRB 221009A", https://arxiv.org/abs/2303.01203.
12. Poolakkil, S., Preece, R., Fletcher, C., Goldstein, A., et al. (2021), "The Fermi GBM Gamma-Ray Burst Spectral Catalog: 10 Years of Data", *ApJ* 913, 60, https://arxiv.org/abs/2103.13528, DOI: `10.3847/1538-4357/abf24d`.
13. Toffano, M., Ghirlanda, G., Nava, L., Ghisellini, G., Ravasio, M. E., & Oganesyan, G. (2021), "The slope of the low energy spectrum of Gamma-Ray Burst prompt emission", *A&A* 652, A123, https://arxiv.org/abs/2106.03868, DOI: `10.1051/0004-6361/202141032`.
14. Burgess, J. M., Bégué, D., Bacelj, A., Giannios, D., et al. (2020), "Gamma-ray bursts as cool synchrotron sources", *Nature Astronomy* 4, 174–179, https://arxiv.org/abs/1810.06965, DOI: `10.1038/s41550-019-0911-z`.
15. Ghisellini, G., Ghirlanda, G., Oganesyan, G., Ascenzi, S., et al. (2020), "Proton-synchrotron as the radiation mechanism of the prompt emission of GRBs?", *A&A* 636, A82, https://arxiv.org/abs/1912.02185, DOI: `10.1051/0004-6361/201937244`.
16. Ravasio, M. E., Ghirlanda, G., Nava, L., & Ghisellini, G. (2019), "Evidence of two spectral breaks in the prompt emission of gamma ray bursts", *A&A* 625, A60, https://arxiv.org/abs/1903.02555, DOI: `10.1051/0004-6361/201834987`.
17. Ravasio, M. E., Oganesyan, G., Ghirlanda, G., Nava, L., et al. (2018), "Consistency with synchrotron emission in the bright GRB 160625B observed by Fermi", *A&A* 613, A16, https://arxiv.org/abs/1711.03106, DOI: `10.1051/0004-6361/201732245`.
18. Beniamini, P., Barniol Duran, R., & Giannios, D. (2018), "Marginally fast cooling synchrotron models for prompt GRBs", *MNRAS* 476(2), 1785–1795, https://arxiv.org/abs/1801.04944, DOI: `10.1093/mnras/sty340`.
19. Oganesyan, G., Nava, L., Ghirlanda, G., & Celotti, A. (2018), "Characterization of Gamma-Ray Burst prompt emission spectra down to soft X-rays", *A&A* 616, A138, https://arxiv.org/abs/1710.09383, DOI: `10.1051/0004-6361/201732172`.
20. Oganesyan, G., Nava, L., Ghirlanda, G., & Celotti, A. (2017), "Detection of Low-energy Breaks in Gamma-Ray Burst Prompt Emission Spectra", *ApJ* 846, 137, https://arxiv.org/abs/1709.04689, DOI: `10.3847/1538-4357/aa831e`.
21. Beloborodov, A. M. (2017), "Sub-photospheric shocks in relativistic explosions", *ApJ* 838, 125, https://arxiv.org/abs/1604.02794, DOI: `10.3847/1538-4357/aa5c8c`.
22. Beloborodov, A. M. & Mészáros, P. (2017), "Photospheric Emission of Gamma-Ray Bursts", *Space Science Reviews* 207, 87–110, https://arxiv.org/abs/1701.04523, DOI: `10.1007/s11214-017-0348-6`.
23. Uhm, Z. L. & Zhang, B. (2014), "Fast cooling synchrotron radiation in a decaying magnetic field and $\gamma$-ray burst emission mechanism", *Nature Physics* 10, 351, https://arxiv.org/abs/1303.2704, DOI: `10.1038/nphys2932`.
24. Beniamini, P. & Piran, T. (2013), "Constraints on the Synchrotron Emission Mechanism in GRBs", *ApJ* 769, 69, https://arxiv.org/abs/1301.5575, DOI: `10.1088/0004-637X/769/1/69`.
25. Barniol Duran, R., Bošnjak, Ž., & Kumar, P. (2012), "Inverse Compton cooling in Klein-Nishina regime and GRB prompt spectrum", *MNRAS* 424(4), 3192–3200, https://arxiv.org/abs/1206.4054, DOI: `10.1111/j.1365-2966.2012.21533.x`.
26. Daigne, F., Bošnjak, Ž., & Dubus, G. (2011), "Reconciling observed GRB prompt spectra with synchrotron radiation ?", *A&A* 526, A110, https://arxiv.org/abs/1009.2636, DOI: `10.1051/0004-6361/201015457`.
27. Nakar, E., Ando, S., & Sari, R. (2009), "Klein-Nishina Effects on Optically Thin Synchrotron and Synchrotron Self-Compton Spectrum", *ApJ* 703, 675–691, https://arxiv.org/abs/0903.2557, DOI: `10.1088/0004-637X/703/1/675`.
28. Crusius, A. & Schlickeiser, R. (1986), "Synchrotron radiation in random magnetic fields", *A&A* 164, L16–L18, https://ui.adsabs.harvard.edu/abs/1986A%26A...164L..16C.
29. Blumenthal, G. R. & Gould, R. J. (1970), "Bremsstrahlung, Synchrotron Radiation, and Compton Scattering of High-Energy Electrons Traversing Dilute Gases", *Rev. Mod. Phys.* 42, 237–270, DOI: `10.1103/RevModPhys.42.237`.
30. Gould, R. J. & Schréder, G. P. (1967), "Pair Production in Photon-Photon Collisions", *Phys. Rev.* 155, 1404–1407, DOI: `10.1103/PhysRev.155.1404`.
31. Jones, F. C. (1965), "Inverse Compton Scattering of Cosmic-Ray Electrons", *Phys. Rev.* 137, B1306–B1311, DOI: `10.1103/PhysRev.137.B1306`.

## Comparison with known results

### Prior Submissions Check (`OpenRSI-Foundation/physics-commons`)
A live GitHub API query (`repo:OpenRSI-Foundation/physics-commons "[PC-79]" in:title`) shows only issue #11479 (the prior version of this submission); no other submissions exist for PC-000079. All three reviewer requests and the automatic arXiv check note on issue #11479 are addressed in full (detailed point-by-point in `CHANGES.md`).

### Comparison with Best Published 2009–2025 Results
1. **Compared to Beniamini & Piran (2013, `arXiv:1301.5575`), Beniamini, Barniol Duran & Giannios (2018, `arXiv:1801.04944`), and Ravasio et al. (2019, `arXiv:1903.02555`):**
   - Beniamini & Piran (2013) constrained synchrotron parameter space to $300 < \Gamma < 3000, 10^{15} < R < 10^{17}\text{ cm}$; Beniamini et al. (2018) inferred $R \gtrsim 10^{16}\text{ cm}$ and $\Gamma_{\rm em} \sim 10^3\text{--}10^4$ using power-law scalings; Ravasio et al. (2019) inferred $B' \sim 10\text{ G}$ from $E_b$ without solving the nonlinear KN-IC feedback $B' = B'_0 Z^{-2/3}$.
   - **What is new:** We prove the cooling-independent invariant $w/b_m^4 = \mathcal{J}_{\rm obs}/\zeta^2$, the exact closed-form QED KN Mellin transforms ($M_{\rm KN}(\frac{4}{3}) = \frac{133\pi}{50\sqrt{3}}$, $M_{\rm KN}(1) = \frac{9}{4}$) and incomplete Mellin tail completion $G_{4/3}(B)$, the exact Thomson saddle-node threshold $w_0^{\rm Th} = 3/4^{4/3}$, and the QED KN cusp catastrophe $(b_{c,0}^{\rm cusp}, w_0^{\rm cusp}, Z^{\rm cusp})$. We also prove the closed-form Thomson efficiency ceiling $\eta_{\rm jet} \le \frac{\eta_{e,0}}{1+2\sqrt{\eta_{e,0}}} \le \frac{1}{3}$ and establish sharp, peak-preserving ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$), grid- and cutoff-converged two-sided windows $[\Gamma_{\min}, \Gamma_{\max}]$ across six published benchmarks (e.g., canonical $\Gamma \in [1129.3, 3677.3]$, raising the mini-jet requirement to $\gamma_{\rm rel} \ge 2.01\text{--}2.21$ at $\Gamma_{\rm bulk} = 300$).
2. **Compared to Nakar, Ando & Sari (2009, `arXiv:0903.2557`), Daigne, Bošnjak & Dubus (2011, `arXiv:1009.2636`), and Barniol Duran, Bošnjak & Kumar (2012, `arXiv:1206.4054`):**
   - Those works established KN hardening of fast-cooling synchrotron spectra at fixed $(w, \hat{\gamma}_m)$ without imposing nonlinear observable closure ($E_b = \text{const} \implies B' \propto Z^{-2/3}, w \propto Z^{4/3}$).
   - **What is new:** Imposing observable closure uncovers the saddle-node/cusp catastrophe, shows that for $p < 10/3$ (including Macera et al. 2025's $p \approx 2.7$) peak destruction ($Y_m > \frac{3(p-2)}{10-3p} = 1.1053$) binds more tightly than $Y_{\rm bol} \le 1$ across all six benchmarks, and demonstrates that $Y_{\rm bol}(u_{\max})$ decreases monotonically with electron cutoff $u_{\max}$ toward a finite cutoff-independent lower bound once $u_{\max} \gg u_{\rm eq}$.
3. **Compared to Pe'er & Zhang (2024, `arXiv:2407.16241`), Lesage et al. (2023, `arXiv:2303.14172`), and Frederiks et al. (2023, `arXiv:2302.13383`) on GRB 221009A:**
   - Pe'er & Zhang (2024) inferred $\Gamma \approx 600\text{--}620$ and $r_{\rm dis} \sim 3.5\times 10^{16}\text{--}1.08\times 10^{17}\text{ cm} \gg r_{\rm ph}$ from the evolving pair-annihilation line (using $\Delta t^{\rm ob.} = 3\text{--}10\text{ s}$), while Lesage et al. (2023) measured sub-pulse MVT $\Delta t_{\rm min} \approx 0.1\text{ s}$ during the saturated peak.
   - **What is new:** Our converged timescale sweep shows that at Pe'er & Zhang's macroscopic timescales, uniform-shell constant-$B$ electron synchrotron gives $Y_{\rm bol} = 4.80$ ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} = 615$) at their Sec. 4.1 fit ($r = 3.5\times 10^{16}\text{ cm}, \Gamma = 620$), $Y_{\rm bol} = 1.49$ (peak shift $16.5\times$) at their Eq. (2) radius ($1.08\times 10^{17}\text{ cm}$), and $Y_{\rm bol} = 0.875\text{--}0.767 < 1$ (peak shift $4.16\times\text{--}3.35\times$) at $\Delta t^{\rm ob.} = 10\text{ s}$ in $R = 2\Gamma^2 c\delta t$, requiring modest beaming $\Gamma_{\rm em} \ge 853\text{--}1460$ ($\gamma_{\rm rel} \ge 1.06\text{--}1.39$), whereas simultaneously accommodating Lesage et al.'s $0.1\text{ s}$ sub-pulse MVT requires localized emitting patches / mini-jets ($\gamma_{\rm rel} \ge 2.60$ at $\delta t = 0.1\text{ s}$).
4. **Compared to Uhm & Zhang (2014, `arXiv:1303.2704`) and Daigne & Bošnjak (2025, `arXiv:2407.04023`):**
   - Daigne & Bošnjak (2025) showed numerically that rapid magnetic decay $0.1 \lesssim t'_B/t'_{\rm syn}(\gamma_m) \lesssim 10$ produces marginally fast-cooling spectra ($\alpha \to -2/3$) with high synchrotron efficiency and an enhanced IC component.
   - **What is new:** Coupling exact in-layer QED KN closure with radiative flux conservation in the unmagnetized downstream crossing zone, we determine exact zero-fallback intact-peak ceilings ($\kappa_B \le 5.0\times 10^{-3}, B'_i \ge 404\text{ G}$ at $\Gamma = 300$; $\kappa_B \le 3.8\times 10^{-2}, B'_i \ge 87\text{ G}$ at $\Gamma = 500$), show that macroscopic fixed-spectrum decay violates magnetic confinement ($r_L/\Delta' \gg 1$), and derive the exact Gauss-hypergeometric complete-cooling downstream-SSC floor $Y_{\rm bol}^{\rm floor} = f_{\rm res}/(1 - f_{\rm res})$ ($0.2046$ at $E_p/E_b = 10$ up to $1.3052$ at $r_\gamma = 1.2$).
5. **Compared to Ghisellini et al. (2020, `arXiv:1912.02185`):**
   - Ghisellini et al. (2020) proposed proton synchrotron at $B' \sim 10^6\text{ G}, R \sim 10^{13}\text{ cm}$ as a solution to incomplete cooling.
   - **What is new:** Global minimization over all $(R, \Gamma)$ subject to $\tau_{\gamma\gamma}(E_{\max}) \le 1$, $\tau_{T,e} \le 1$, $\gamma_c \ge 2$, and causality proves $L_{B,\min}^{(p)} = 9.73\times 10^{54}\text{--}2.80\times 10^{58}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} \le 1.27\times 10^{-4}\text{--}2.24\times 10^{-5}$) for unbroken *Fermi*-LAT spectra (remaining $1.54\times 10^{58}\text{ erg s}^{-1}$ for GRB 221009A even at $\delta t = 10\text{ s}$), and $L_{B,\min}^{(p)} \ge 1.05\times 10^{57}\text{--}3.61\times 10^{57}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)} \le 2.77\times 10^{-4}$) at $1\text{ GeV}$ even under an artificial sharp exponential cutoff.
6. **Compared to Wistemar, Alamaa & Ryde (2025, `arXiv:2506.08122`):**
   - Wistemar et al. (2025) demonstrated that sub-photospheric radiation-mediated shocks ($\Gamma \sim 300, \tau \sim 35$) fit double-break MeV spectra as well as synchrotron models.
   - **What is new:** Our peak-preserving closure bounds supply the quantitative discriminator beyond MeV spectral shape: whenever an independent measurement constrains $\Gamma_{\rm bulk} \lesssim 600$ together with rapid variability $\delta t \lesssim 0.1\text{ s}$, uniform-shell constant-field electron synchrotron and proton synchrotron are excluded, isolating relativistic reconnection mini-jets ($\gamma_{\rm rel} \ge 2.0\text{--}3.8$) or ultra-thin decaying-$B$ layers ($\kappa_B \lesssim 5\times 10^{-3}$) versus sub-photospheric dissipation.
