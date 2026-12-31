# [PC-5929] Solution: Causal Crab flare bounds (18.5 mG Hillas, 444 mG Poynting at 5% eff., unbeamed), bulk boosting delta_D~4-6, and Maxwell 3D beaming

## Result

Analytical and numerical framework for super-burnoff ($>160$ MeV) Crab Nebula reconnection flares, verified deterministically by `verify.py` (`python3 -W error`, `132.85 s`):

1. **Causal Observability & Magnetization Pinch (Pillar 1, Tables 1–2):**
   - **Binding unbeamed floors:** For a stationary causal sheet $A_{\rm causal}'=(ct_{\rm var})^2$ ($\eta_{\rm rec}=0.1$, Apr 2011 peak $L_{\rm iso,>160}=3.5\times10^{36}$ erg s$^{-1}$, $E_{\rm peak}=375$ MeV, $t_{\rm var}=8$ hr, $t_{\rm dec}=14.4$ hr), binding floors are **$B_{\rm Hillas}'=18.50$ mG** and **$B_{\rm Poynt}'=443.6$ mG** at $\eta_{>160}=5\%$ ($99.20$ mG at $100\%$; $B_{\rm cool}'=1.83$ mG; catalog: $12.34$–$29.37$ mG Hillas, $79.0$–$670.7$ mG Poynting; $B_{\rm gm}'=5.81$ mG is non-binding).
   - **Causal island (Thms. 1.3b–1.4):** 2D retarded convolution shows $L_{\rm sheet}'=(1$–$3)\times10^{16}$ cm smears an 8 hr pulse to $\mathrm{FWHM}_{\rm obs}=83.7$–$251.0$ hr ($9.83$–$29.31\times$ dilution); $100\%$ dump of compressed ($C_B=2.5$) energy in $R_{\rm pl}'=\delta_D ct_{\rm var}$ beats causal Poynting inflow by $\le65.45\times$. Under $A_{\rm causal}'=(\delta_D ct_{\rm var})^2$ and $f_\Omega\le50$, **stationary ($\delta_D=1$) mG sheets fail the 8 hr peak** ($3$ mG: $B_{\rm Hillas}'=13.63$ mG, $f_{\rm kb}=2.19\times10^4$; stationary needs $B_0'\ge63$ mG, viable only for the 9-day envelope). Localized $B_0'=3$–$5$ mG layers succeed **only with bulk boosting $\delta_D=4$–$6$ ($p_D=4$, $f_{\Omega,s}=25$–$36$)**, lowering our $(B_0',L_{\rm sheet}')$-invariant 3D magnetization floor from $\sigma_h\ge278.3$–$379.3$ (ruled-out $\delta_D=1$) to **$\sigma_h\ge1.89$–$3.48$** (driven, $\zeta_{\rm up}=1$) or $18.9$–$34.8$ (steady).

2. **Maxwell 3D Dynamics, 2-Fluid RDKI, & Guide-Field Window (Pillar 2, Table 3):**
   - Potential-derived 3D fields satisfy $|\nabla\cdot\tilde{\mathbf{B}}|\le2.22\times10^{-10}$ and $|\nabla\times\tilde{\mathbf{E}}+\partial_\tau\tilde{\mathbf{B}}|\le6.94\times10^{-11}$, verifying two-branch exhaust ejection (Thm. 2.1, $<0.9^\circ$) and kink punch-through $\mathcal{K}_{\rm kink}=r_L A_{\rm kink}k_z^2\gtrsim1$ (Thm. 2.2).
   - Solving Zenitani & Hoshino's (2007 App. B) exact 2-fluid $b_g=0$ RDKI eigenproblem at $k_z\delta=0.67$ fixes their small-$\beta_d$ breakdown ($\alpha_0=-0.124$ at $\beta_d=0.60$), giving $\alpha_0^{\rm 2F}=0.219$ ($\beta_d=0.30$) and $0.226$ ($\beta_d=0.60$, matching Cerutti+14 2DYZ PIC $0.222$ to $1.9\%$). At $k_z\delta=0.67$, 1-zone tension yields $b_{g,\rm crit}=0.333$–$0.347$ ($\beta_d=0.30$; $0.341$ via ZH07 Eq. 25) and $0.410$ ($\beta_d=0.60$), vs. PIC inputs ($0.50$ ZH08/C14 crossover; $0.70$ C14 2DYZ cutoff). Since flat-sheet yield falls monotonically ($59.8\times$ $\tilde{\Phi}$ ON; $14.3\times$ OFF), $b_{g,\rm opt}\approx b_{g,\rm crit}^+$ ($0.35,0.45,0.50,0.70$), giving conditional window **$b_g\approx0.35$–$0.75$**.

3. **Retarded Light Curves & Macroscopic Survival (Pillar 3, Table 4):**
   - Steady-drive runs (`D1` $b_g=0.50$, `D1b` $0.35$, `D2` $\tilde{\Phi}$ OFF) yield $R_{p99}=34.5$–$42.9\times$ ($1.28$–$1.57\times$ retardation boost), comoving $t_d=1.3$–$1.7$ hr, $\Omega_{50}/4\pi:23$–$30\%\to2.0$–$2.5\%$ ($1\to500$ MeV), and $\alpha_{\rm obs}=1.56$–$1.91$, separated from assumed drive/sway (`A1`,`A2`). Thm. 3.2 proves scale-invariant beaming ($N_{\rm eff}=3N_{\rm top}$) for 3D UV plasmoids vs. kink washout, sustaining rapid variability **without replacing $\delta_D=4$–$6$ at $B_0'=3$–$5$ mG.**

## Claim

partial result

## Which open part

Addresses the open questions of **PC-5929** (Guo et al. 2024 Sec. 1.1; Cerutti et al. 2014; Chernoglazov et al. 2023 Sec. VI; Sironi et al. 2025 Sec. 5.2.2.1) and earlier submission **#10602**:

1. **Strict causal observability across Crab fields, enthalpy, and magnetization:** Extends #10602's single-point unbeamed bounds to the Fermi-LAT catalog and 7D causal manifold, proves via 2D retarded convolution why extended stationary sheets fail 8 hr causality, rules out stationary milligauss sheets while identifying the bulk-boosted island ($B_0'=3\text{--}5\text{ mG},\delta_D=4\text{--}6$), and proves the $(B_0',L_{\rm sheet}')$-invariant 3D magnetization pinch theorem.
2. **Maxwell-consistent 3D orbits & 2-fluid RDKI:** Replaces #10602's small-box 2D $\sigma_h=25$ PIC with potential-derived Maxwell-consistent 3D fields at true Crab burnoff scales, proves two-branch exhaust ejection, solves Zenitani & Hoshino's exact 2-fluid $b_g=0$ RDKI eigenvalue problem, and maps the conditional $b_g\approx0.35\text{--}0.75$ window across tension and PIC cutoffs.
3. **Retarded $L_{4\pi}(t)$ vs. directional beaming:** Separates steady-drive retarded beaming from assumed drive/sway inputs and proves scale-invariant monster-plasmoid beaming ($N_{\rm eff}=3N_{\rm top}$) vs. kink washout.

**Open:** Macroscopic 3D radiative PIC ($L/d_{e,\rm rel}\gtrsim10^4$), nebular origin of $B_0'\sim3\text{--}5\text{ mG}$ with $\delta_D\sim4\text{--}6$, and multi-wavelength localization.

## Derivation

### 1. Classical Synchrotron Scales and Crab Nebula Baseline

In CGS-Gaussian units, an ultrarelativistic electron or positron ($\gamma \gg 1$) in fields $(\mathbf{E}, \mathbf{B})$ experiences the Lorentz-invariant effective perpendicular field (Cerutti et al. 2014; Chernoglazov et al. 2023)
$$\tilde{B}_\perp = \sqrt{(\mathbf{E} + \boldsymbol{\beta}\times\mathbf{B})^2 - (\boldsymbol{\beta}\cdot\mathbf{E})^2},$$
radiating instantaneous classical synchrotron power $P_{\rm syn} = \frac{2}{3} r_e^2 c\,\gamma^2 \tilde{B}_\perp^2$ (valid for $\chi_e = \gamma \tilde{B}_\perp/B_Q \ll 1$; for Crab PeV pairs in $5\text{ mG}$, $\chi_e \approx 3\times 10^{-7}$) with differential spectrum
$$\frac{dP_{\rm syn}}{d\epsilon} = \frac{\sqrt{3}}{2\pi}\frac{e^3\tilde{B}_\perp}{\hbar m_e c^2}\,F\!\left(\frac{\epsilon}{\epsilon_c}\right), \qquad F(x) = x\int_x^\infty K_{5/3}(u)\,du, \qquad \epsilon_c = \frac{3}{2}\hbar\frac{e\tilde{B}_\perp}{m_e c}\gamma^2,$$
where $\int_0^\infty F(x)\,dx = \frac{8\pi}{9\sqrt{3}}$. Numerical optimization (`verify.py` Sec. 0) gives the peak of $F(x)$ at $x_F = 0.285812$, the $\nu F_\nu \propto x F(x)$ peak (perpendicular field) at $x_p = 1.328195$, and the pitch-angle-averaged $x G(x)$ peak at $x_{p,\rm iso} = 1.149339$ (Hadasch & Khangulyan 2026).

Two standard burnoff conventions are kept strictly distinct:
- **Absolute ideal-MHD burnoff ($E = \tilde{B}_\perp = B_0$, Uzdensky et al. 2011; Cerutti et al. 2013/2014):**
  $$\gamma_{\rm rad,0}(B_0) = \sqrt{\frac{3e}{2 r_e^2 B_0}} = 3.0122\times 10^9\,B_{0,-3}^{-1/2}, \qquad \epsilon_{\rm rad,0} = \frac{9}{4}\frac{m_e c^2}{\alpha_F} = 157.5568\text{ MeV}, \qquad x_p \epsilon_{\rm rad,0} = 209.2662\text{ MeV}.$$
- **Reconnection-rate burnoff ($E_{\rm rec} = \eta_{\rm rec} B_0$, $\tilde{B}_\perp = B_0$, Chernoglazov et al. 2023; Sironi et al. 2025 Eqs. 13–14):**
  $$\gamma_{\rm syn}(B_0,\eta_{\rm rec}) = \eta_{\rm rec}^{1/2}\gamma_{\rm rad,0}(B_0) = 9.5253\times 10^8\,\eta_{\rm rec,-1}^{1/2}\,B_{0,-3}^{-1/2}, \qquad \epsilon_{\rm syn} = \eta_{\rm rec}\epsilon_{\rm rad,0} = 15.7557\,\eta_{\rm rec,-1}\text{ MeV}.$$

At $d = 2.0\text{ kpc}$ ($4\pi d^2 = 4.7860\times 10^{44}\text{ cm}^2$), the off-pulse quiescent Crab synchrotron nebula ($F_S = 6.1\times 10^{-7}\text{ cm}^{-2}\text{ s}^{-1}$, $\gamma_S = 3.59$; Buehler et al. 2012) has $L_{\rm quies,>100} = 7.619\times 10^{34}\text{ erg s}^{-1}$ and $L_{\rm quies,>160} = 3.609\times 10^{34}\text{ erg s}^{-1}$, and the termination-shock equipartition field at $R_{\rm ts}=0.15\text{ pc}$ ($L_{\rm sd}=4.6\times 10^{38}\text{ erg s}^{-1}$; Mayer et al. 2013; Hadasch & Khangulyan 2026) is $B_{\rm eq} = 267.6\,\mu\text{G}$. For the April 2011 peak (BB7, $\Gamma_F = 1.27$, $E_{\rm peak} = (2-\Gamma_F)E_c = 375\text{ MeV} \Rightarrow E_c = 513.7\text{ MeV}$, $L_{\rm iso,>100} \approx 4\times 10^{36}\text{ erg s}^{-1}$), the energy fraction above $160\text{ MeV}$ is $0.8482$, yielding $L_{\rm iso,>160} \approx 3.5\times 10^{36}\text{ erg s}^{-1}$ ($0.7606$ for March 2013 BB4; $0.8704$ for Arakawa et al. 2020 Small Flare 7b).

---

### 2. Pillar 1: Strict Causal Observability Manifold, Retarded-Time Extended-Sheet Proof, and Universal Hot-Magnetization Pinch Theorem

Consider a reconnection region moving with bulk Lorentz factor $\Gamma_{\rm bulk}$ and Doppler factor $\delta_D = [\Gamma_{\rm bulk}(1-\beta_{\rm bulk}\cos\theta_{\rm obs})]^{-1}$. In its comoving frame, the upstream reconnecting field is $B_0'$, guide field $B_g' = b_g B_0'$, reconnection electric field $E_{\rm rec}' = \eta_{\rm rec} B_0'$, downstream compressed radiating field $B_{\rm rad}' = C_B B_0'$ ($C_B \ge 1$), acceleration length $L_{\rm acc}' = \xi_{\rm acc}\delta_D c t_{\rm var}$, and emitting sheet area $A' = \mathcal{A}(\delta_D c t_{\rm var})^2$.

#### Theorem 1.1 (Generalized Relativistic Hillas–Compression Bound)
Linear acceleration across $L_{\rm acc}'$ gives $\gamma_{\max}' = e\eta_{\rm rec} B_0' L_{\rm acc}'/(m_e c^2)$ and observed $\nu F_\nu$ synchrotron peak $E_{\rm peak} = \delta_D x_p \frac{3}{2}\hbar \frac{e C_B B_0'}{m_e c}(\gamma_{\max}')^2$, yielding:
$$B_0' \;\ge\; B_{\rm Hillas}' \equiv \left(\frac{2 m_e^3 c^3 E_{\rm peak}}{3 x_p \hbar e^3}\right)^{1/3} \eta_{\rm rec}^{-2/3}\, C_B^{-1/3}\, \xi_{\rm acc}^{-2/3}\, \delta_D^{-1}\, t_{\rm var}^{-2/3}. \tag{1.1}$$

#### Theorem 1.2 (Synchrotron Cooling Floor and Auxiliary $\hbar$-Free Geometric-Mean Identity)
Requiring comoving cooling time $t_{\rm cool}' = 3 m_e c / [2 r_e^2 \gamma_{\rm peak}' (C_B B_0')^2]$ for electrons radiating at $E_{\rm peak}$ to satisfy $t_{\rm cool}'/\delta_D \le t_{\rm cool,max}$ yields:
$$B_0' \;\ge\; B_{\rm cool}' \equiv \left(\frac{27 x_p \hbar e m_e c}{8 r_e^4}\right)^{1/3} E_{\rm peak}^{-1/3}\, t_{\rm cool,max}^{-2/3}\, C_B^{-1}\, \delta_D^{-1/3}. \tag{1.2}$$
Multiplying and dividing Eqs. (1.1)–(1.2) eliminates $\hbar$ and $E_{\rm peak}$ identically:
$$B_0' \;\ge\; \max(B_{\rm Hillas}', B_{\rm cool}') \;\ge\; B_{\rm gm}' \equiv \sqrt{B_{\rm Hillas}' B_{\rm cool}'} = \left(\frac{9 m_e^4 c^4}{4 e^2 r_e^4}\right)^{1/6} \eta_{\rm rec}^{-1/3}\, C_B^{-2/3}\, \xi_{\rm acc}^{-1/3}\, \delta_D^{-2/3}\, (t_{\rm var} t_{\rm cool,max})^{-1/3}, \tag{1.3}$$
$$\frac{B_{\rm Hillas}'}{B_{\rm cool}'} = \left(\frac{E_{\rm peak}}{x_p \epsilon_{\rm rad,0}}\,\frac{C_B\, t_{\rm cool,max}}{\eta_{\rm rec}\,\xi_{\rm acc}\,\delta_D\, t_{\rm var}}\right)^{2/3}. \tag{1.4}$$
Because $B_{\rm Hillas}'/B_{\rm cool}' = 10.1$ for the unbeamed causal April 2011 peak ($18.50\text{ mG}$ vs $1.83\text{ mG}$), the binding unbeamed acceleration floor is $B_{\rm Hillas}' = 18.50\text{ mG}$, whereas $B_{\rm gm}' = 5.81\text{ mG}$ is only an auxiliary non-binding identity.

#### Theorem 1.3a (Generalized Causal Poynting Power Bound)
Two-sided Poynting inflow into comoving area $A' = \mathcal{A}(\delta_D c t_{\rm var})^2$ is $P_{\rm Poynt}' = \frac{\eta_{\rm rec} c}{2\pi}(B_0')^2 A'$. With super-burnoff radiative efficiency $\eta_{>160} \equiv L_{4\pi,>160}'/P_{\rm Poynt}'$, comoving kinetic beaming factor $f_{\rm kb} \equiv 4\pi(dL'/d\Omega')/L_{4\pi}'$, and bulk Doppler exponent $p_D = 3$ (quasi-steady sheet/pattern) or $p_D = 4$ (discrete moving blob/plasmoid), $L_{\rm iso,>160} = \delta_D^{p_D} f_{\rm kb} \eta_{>160} P_{\rm Poynt}'$ yields
$$B_0' \;\ge\; B_{\rm Poynt}' \equiv \left(\frac{2\pi L_{\rm iso,>160}}{\eta_{\rm rec} c^3 t_{\rm var}^2}\right)^{1/2} \eta_{>160}^{-1/2}\, f_{\rm kb}^{-1/2}\, \mathcal{A}^{-1/2}\, \delta_D^{-(1 + p_D/2)}. \tag{1.5}$$
For an unbeamed causal square sheet ($\mathcal{A} = \delta_D = f_{\rm kb} = 1$, $\eta_{\rm rec} = 0.1$) powering the April 2011 peak ($L_{\rm iso,>160} = 3.5\times 10^{36}\text{ erg s}^{-1}$, $t_{\rm var} = 8\text{ hr}$), Eq. (1.5) gives the binding Poynting floor $B_{\rm Poynt}' = 99.20\text{ mG}$ at $\eta_{>160} = 100\%$ and **$443.6\text{ mG}$ at $\eta_{>160} = 5\%$**.

#### Theorem 1.3b (Light-Travel-Delay Area Ceiling and Causal Stored-Energy Limit)
Can an extended stationary sheet of size $L_{\rm sheet}' = \xi_L c t_{\rm var} \gg c t_{\rm var}$ ($\mathcal{A} = \xi_L^2 \gg 1$, e.g., $L_{\rm sheet}' = (1\text{--}3)\times 10^{16}\text{ cm} \Rightarrow \xi_L = 11.58\text{--}34.75$ for $t_{\rm var} = 8\text{ hr}$) supply its full Poynting flux to an 8-hour flare? We prove two strict obstructions:
1. **Retarded-time geometric smearing:** In relativistic reconnection, kinetic beams lie near the current-sheet plane ($|\phi| \lesssim 15^\circ$, $\lambda \approx \pm\arctan(1/b_g) = \pm 63.4^\circ$ at $b_g=0.5$). Photons emitted simultaneously across a square sheet $[-L_{\rm sheet}'/2, L_{\rm sheet}'/2]^2$ arrive spread across the retarded geometric delay kernel $t_{\rm geom}(x,z) = -(\hat{n}_x x + \hat{n}_z z)/(\delta_D c)$, whose total span is
   $$\Delta t_{\rm geom} = \frac{\cos\phi\,(|\sin\lambda| + |\cos\lambda|)}{\delta_D c}\,L_{\rm sheet}'. \tag{1.6a}$$
   At $\phi=0^\circ, \lambda=63.43^\circ, \delta_D=1$, $\Delta t_{\rm geom} = 1.342\,L_{\rm sheet}'/c = 124.3\text{ hr}$ ($L_{\rm sheet}' = 10^{16}\text{ cm}$) to $372.9\text{ hr}$ ($3\times 10^{16}\text{ cm}$). Direct numerical 2D convolution with an intrinsic 8 hr Gaussian pulse (`verify.py` Sec. 1) stretches the observed pulse to $\mathrm{FWHM}_{\rm obs} = 83.7\text{ hr}$ ($10^{16}\text{ cm}$) and $251.0\text{ hr}$ ($3\times 10^{16}\text{ cm}$) while diluting peak luminosity by $9.83\times$ and $29.31\times$. Moreover, causal synchronization across the transverse sheet dimension at signal speed $\beta_s c \le c$ independently requires $L_\perp' \le \delta_D c t_{\rm var}$. Thus a coherent flare varying by $O(1)$ on $t_{\rm var}$ cannot tap an extended stationary sheet area $\mathcal{A} \gg 1$; it is restricted to the causal area $A_{\rm causal}' = (\delta_D c t_{\rm var})^2$ ($\mathcal{A} = 1$). (By contrast, the slow 9-day flare *envelope* has $c T_{\rm env} = 2.33\times 10^{16}\text{ cm} > 10^{16}\text{ cm}$, so an extended stationary sheet *can* power the multi-day baseline, but not the 8-hour doubling peaks.)
2. **Causal stored-energy ceiling:** Even if a larger sheet pre-accumulates energy into a compact causal plasmoid of radius $R_{\rm pl}' = \delta_D c t_{\rm var}$ with compressed field $C_B B_0'$, the total magnetic energy inside the plasmoid is $E_{B,\rm pl}' = \frac{1}{6} C_B^2 (B_0')^2 R_{\rm pl}'^3$. Dissipating $100\%$ of it in one comoving light-crossing time $t_{\rm var}' = R_{\rm pl}'/c$ caps the comoving power at $P_{\rm stored,\max}' = \frac{1}{6} c C_B^2 (B_0')^2 (\delta_D c t_{\rm var})^2$, exceeding $P_{\rm Poynt,causal}'$ by at most
   $$\frac{P_{\rm stored,\max}'}{P_{\rm Poynt,causal}'} = \frac{\pi C_B^2}{3\eta_{\rm rec}} = 65.45\left(\frac{C_B}{2.5}\right)^2\left(\frac{0.1}{\eta_{\rm rec}}\right). \tag{1.6b}$$
   At $B_0' = 3\text{ mG}, \delta_D = 1, \eta_{>160} = 5\%$, even this extreme 100%-dump limit reduces required $f_{\rm kb}$ only from $21{,}867$ to $334.1$, still violating the single-site duty-cycle bound $f_\Omega \lesssim 50$ by $6.7\times$.

#### Theorem 1.4 (Universal $(B_0', L_{\rm sheet}')$-Invariant 3D Hot-Magnetization Pinch Theorem)
For relativistically hot upstream pairs ($h_{\rm up} = \frac{4}{3}\langle\gamma\rangle_{\rm up}$, $\sigma_c = h_{\rm up}\sigma_h$; Sironi et al. 2025 Sec. 2.3), combining upstream radiative survival over advection time $\zeta_{\rm up} L_{\rm sheet}'/c$ ($\zeta_{\rm up} \approx 1$ for freshly driven coalescence, Mora et al. 2026; $\zeta_{\rm up} \approx \eta_{\rm rec}^{-1} = 10$ for steady inflow),
$$\langle\gamma\rangle_{\rm up} \;\le\; \gamma_{\rm cool,up}' = \frac{9 m_e c^2}{4 r_e^2 (B_0')^2 (1+b_g^2)\,\zeta_{\rm up} L_{\rm sheet}'}, \tag{1.7}$$
with the Chernoglazov et al. (2023) 3D strong-cooling cutoff scaling ($\gamma_{\max}' = \kappa_{\rm 3D}\sigma_c$, $E_{\rm peak} \le \delta_D x_p \epsilon_{\rm syn}\kappa_{\rm 3D}\sigma_c/\gamma_{\rm syn}$),
$$\sigma_c \;\ge\; \sigma_{c,\min}^{\rm 3D} = \frac{1}{\kappa_{\rm 3D}}\left(\frac{E_{\rm peak}}{\delta_D x_p \epsilon_{\rm syn}}\right)\gamma_{\rm syn}(B_0'), \tag{1.8}$$
yields $\sigma_h \ge \frac{3\sigma_{c,\min}^{\rm 3D}}{4\gamma_{\rm cool,up}'} \propto (E_{\rm peak}/\delta_D)(B_0')^{3/2} L_{\rm sheet}'$. Substituting the necessary Hillas inequality $(B_0')^{3/2} L_{\rm sheet}' \ge [2 m_e^3 c^5 E_{\rm peak}/(3 x_p \hbar e^3 \delta_D C_B \eta_{\rm rec}^2)]^{1/2}$ eliminates $B_0'$, $L_{\rm sheet}'$, $m_e$, $c$, $e$, $r_e$, and $\hbar$ identically:
$$\sigma_h \;\ge\; \sigma_{h,\min}^{\rm univ} \;=\; \frac{1}{2\kappa_{\rm 3D}}\,\frac{(1+b_g^2)\,\zeta_{\rm up}}{\eta_{\rm rec}^{3/2}\,C_B^{1/2}}\left(\frac{E_{\rm peak}}{\delta_D x_p \epsilon_{\rm rad,0}}\right)^{3/2}. \tag{1.9}$$
Notice that for any causal sheet $L_{\rm sheet}' = L_{\rm causal}' = \delta_D c t_{\rm var}$, the explicit pinch bound $\sigma_{h,\min}^{\rm pinch}(B_0', L_{\rm causal}')$ is independent of $\delta_D$ at fixed $B_0'$ and satisfies $\sigma_{h,\min}^{\rm pinch} \ge \sigma_{h,\min}^{\rm univ}(\delta_D)$ whenever $B_0' \ge B_{\rm Hillas}'$.

#### Duty-Cycle, Bulk Sky-Covering, and TeV IC Constraints
- **Sky-covering & duty-cycle bound (Arakawa et al. 2020):** With observed major-flare duty cycle $\mathcal{D}_{\rm maj} \approx 2\%$, a single persistent reconnection site ($N_{\rm site}=1, \mathcal{D}_{\rm int}\le 1$) must satisfy total sky-covering factor $f_\Omega = \max(1, f_{\rm kb})\,f_{\Omega,\rm bulk} \le \mathcal{D}_{\rm maj}^{-1} \approx 50$. For a relativistic emitter with Doppler factor $\delta_D \approx 2\Gamma_{\rm bulk}$ viewed within $\theta \le 1/\Gamma_{\rm bulk}$ (solid angle $\pi/\Gamma_{\rm bulk}^2$), the bulk sky-covering factor is $f_{\Omega,\rm bulk} \approx 4\Gamma_{\rm bulk}^2 \approx \delta_D^2$ for a single-sided jet/blob ($f_{\Omega,s}$) or $\frac{1}{2}\delta_D^2$ for symmetric bipolar outflows ($f_{\Omega,b}$; with $f_{\Omega,\rm bulk} = 1$ at $\delta_D = 1$). Because $\mathcal{D}_{\rm maj} L_{\rm iso,maj} = 3.00\times 10^{34}\text{ erg s}^{-1} = 0.83\,L_{\rm quies,>160}$, off-beam emission must also satisfy $\epsilon_{\rm floor}\mathcal{D}_{\rm maj} L_{\rm iso,maj} f_{\Omega,\rm bulk}/\delta_D^{p_D} \le L_{\rm quies,>160}$.
- **VERITAS/H.E.S.S. TeV IC non-detection:** With Klein–Nishina-suppressed ambient photon density $U_{\rm rad,eff} = 0.354\text{ eV cm}^{-3}$, $(U_{\rm rad,eff}/U_{B,\rm rad})(\gamma_{\rm TeV}/\gamma_{\rm PeV})^{2-p} < 8.6\times 10^{-3}$ requires only $B_{\rm rad}' \ge 0.013\text{ mG}$ ($p=1.5$) to $0.129\text{ mG}$ ($p=2.5$), automatically satisfied by all milligauss models.

---

### 3. Pillar 2: Strictly Maxwell-Consistent 3D Covariant Landau–Lifshitz Dynamics and Exact 2-Fluid RDKI Analysis

Normalizing momenta to $\gamma_{\rm rad,0}$, lengths to $R_{\rm rad} = \gamma_{\rm rad,0} m_e c^2/(e B_0)$ ($9.881\times 10^{14}\text{ cm} = 9.16\text{ lt-hr}$ at $B_0 = 3.0\text{ mG}$), time to $T_{\rm rad} = R_{\rm rad}/c$, and fields to $B_0$, the ultrarelativistic covariant Landau–Lifshitz equation is
$$\frac{d\tilde{\mathbf{u}}}{d\tau} = s_q(\tilde{\mathbf{E}} + \boldsymbol{\beta}\times\tilde{\mathbf{B}}) - \tilde{\gamma}\,\tilde{b}_\perp^2\,\tilde{\mathbf{u}}, \qquad \frac{d\tilde{\mathbf{r}}}{d\tau} = \boldsymbol{\beta}, \qquad \frac{\epsilon_c}{\epsilon_{\rm rad,0}} = \tilde{b}_\perp \tilde{\gamma}^2, \qquad \frac{d\mathcal{E}_{\rm rad}/d\tau}{\gamma_{\rm rad,0} m_e c^2} = \tilde{\gamma}^2\tilde{b}_\perp^2, \tag{2.1}$$
with $s_q = \pm 1$ for $e^\pm$.

#### 3.1 Strictly Maxwell-Consistent 3D Electromagnetic Potentials
To satisfy both homogeneous Maxwell equations ($\nabla\cdot\tilde{\mathbf{B}} \equiv 0$ and $\nabla\times\tilde{\mathbf{E}} + \partial_\tau\tilde{\mathbf{B}} \equiv \mathbf{0}$) identically everywhere in space and time (while inhomogeneous equations define the background Harris/plasmoid currents and guide-field charge separation), we derive $(\tilde{\mathbf{E}}, \tilde{\mathbf{B}})$ from $C^\infty$ time-dependent electromagnetic potentials $(\tilde{\Phi}(\tilde{\mathbf{r}},\tau), \tilde{\mathbf{A}}(\tilde{\mathbf{r}},\tau))$:
$$\tilde{A}_x = 0, \qquad \tilde{A}_y = b_g \tilde{x}, \qquad \tilde{A}_z(\tilde{x},\tilde{y},\tilde{z},\tau) = -\tilde{\delta}\ln\cosh\!\left(\frac{\eta}{\tilde{\delta}}\right)\big[1 + (C_B-1)S_{\rm pl}(\tilde{x})\big] - \mathcal{F}(\tau)\,W(\tilde{x}) + \tilde{\psi}_{\rm init}(\tilde{x}), \tag{2.2a}$$
$$\tilde{\Phi}(\tilde{x},\tilde{y},\tilde{z},\tau) = -\phi_{\rm sc}\,\eta_{\rm rec}(\tau)\,b_g\,\tilde{x}_{\rm sat}\tanh\!\left(\frac{\tilde{x}}{\tilde{x}_{\rm sat}}\right)\tanh\!\left(\frac{\eta}{\tilde{\delta}}\right), \tag{2.2b}$$
where $\eta = \tilde{y} - \tilde{A}_{\rm kink}\sin(\tilde{k}_z \tilde{z})$, $W(\tilde{x}) = 1 - S_{\rm pl}(\tilde{x}) = \frac{1}{2}\big[\tanh((\tilde{x}+\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr}) - \tanh((\tilde{x}-\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr})\big]$ is a $C^\infty$ X-point window, $\mathcal{F}(\tau) = \int_0^\tau \eta_{\rm rec}(s)\,ds$ is the cumulative reconnected flux ($\dot{\mathcal{F}} = \eta_{\rm rec}(\tau)$), and $\tilde{\psi}_{\rm init}(\tilde{x}) = g_y\tilde{x}_{\rm dump}\ln\cosh(\tilde{x}/\tilde{x}_{\rm dump}) + \frac{1}{2}B_{\rm pl,0}\tilde{w}_{\rm tr}[\ln\cosh((\tilde{x}-\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr}) + \ln\cosh((\tilde{x}+\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr})]$.

Computing $\tilde{\mathbf{B}} = \nabla\times\tilde{\mathbf{A}}$ and $\tilde{\mathbf{E}} = -\nabla\tilde{\Phi} - \partial_\tau\tilde{\mathbf{A}}$ yields:
$$\tilde{B}_x = -\tanh(\eta/\tilde{\delta})\big[1+(C_B-1)S_{\rm pl}\big], \qquad \tilde{B}_y = \tilde{\delta}\ln\cosh(\eta/\tilde{\delta})(C_B-1)S_{\rm pl}' + \mathcal{F}(\tau) W'(\tilde{x}) - g_y\tanh(\tilde{x}/\tilde{x}_{\rm dump}) - B_{\rm pl,0} P(\tilde{x}), \qquad \tilde{B}_z = b_g, \tag{2.3a}$$
$$\tilde{E}_x = \phi_{\rm sc}\,\eta_{\rm rec} b_g \operatorname{sech}^2(\tilde{x}/\tilde{x}_{\rm sat})\tanh(\eta/\tilde{\delta}), \qquad \tilde{E}_y = \phi_{\rm sc}\,v_x(\tilde{x})\,b_g\operatorname{sech}^2(\eta/\tilde{\delta}), \qquad \tilde{E}_z = -\tilde{E}_y \tilde{A}_{\rm kink}\tilde{k}_z\cos(\tilde{k}_z\tilde{z}) + \eta_{\rm rec}(\tau)\,W(\tilde{x}), \tag{2.3b}$$
where $P(\tilde{x}) = \frac{1}{2}[\tanh((\tilde{x}-\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr}) + \tanh((\tilde{x}+\tilde{x}_{\rm dump})/\tilde{w}_{\rm tr})]$ and $v_x(\tilde{x}) \equiv (\eta_{\rm rec}\tilde{x}_{\rm sat}/\tilde{\delta})\tanh(\tilde{x}/\tilde{x}_{\rm sat})$ is the local $\mathbf{E}\times\mathbf{B}$ exhaust outflow speed saturating at $v_{\rm out} = \eta_{\rm rec}\tilde{x}_{\rm sat}/\tilde{\delta} = 0.65/\sqrt{1+b_g^2} < c$ (matching Zenitani & Hoshino 2008). Physically:
1. The spatial falloff of $\tilde{E}_z^{\rm ind} = \eta_{\rm rec}(\tau) W(\tilde{x})$ into the flanking plasmoids is coupled through Faraday's law $\partial_\tau \tilde{B}_y = \partial_x \tilde{E}_z^{\rm ind} = \eta_{\rm rec}(\tau) W'(\tilde{x})$ to continuous magnetic flux pileup at $|\tilde{x}| \approx \tilde{x}_{\rm dump}$.
2. Because $\nabla\times\tilde{\mathbf{E}}_\perp = \mathbf{0}$, including the upstream inflow electric field $\tilde{E}_x$ near $\tilde{x}=0$ necessarily generates the charge-separation/outflow exhaust electric field $\tilde{E}_y = v_x(\tilde{x}) b_g \operatorname{sech}^2(\eta/\tilde{\delta})$ observed in PIC by Cerutti et al. (2013, Fig. 14).
3. Setting $\phi_{\rm sc} = 0$ yields a purely inductive Maxwell-consistent field ($\tilde{E}_x = \tilde{E}_y = 0$, $\tilde{E}_z = \eta_{\rm rec}(\tau) W(\tilde{x})$) used as our electric-field sensitivity control. For $\tilde{A}_{\rm kink}=0$, Eqs. (2.3) obey exact $e^\pm$ charge-conjugation symmetry $(s_q, x, y, z, u_x, u_y, u_z) \mapsto (-s_q, x, -y, -z, u_x, -u_y, -u_z)$.

#### Theorem 2.1 (Two-Branch Guide-Field Ejection Theorem with Exhaust $\tilde{E}_y$)
In the flat layer ($\tilde{A}_{\rm kink}=0, S_{\rm pl}=0$), a positron ($s_q=+1$) at $(\tilde{x}, \tilde{y})$ with in-plane direction $\boldsymbol{\beta} = (\sin\lambda, 0, \cos\lambda)$ experiences the transverse force
$$F_y(u;\lambda,\tilde{x}) = \tilde{E}_y + (\boldsymbol{\beta}\times\tilde{\mathbf{B}})_y = v_x(\tilde{x})\,b_g\,(1 - u^2) - \cos\lambda\,u - b_g\sin\lambda, \qquad u \equiv \tanh(\tilde{y}/\tilde{\delta}) \in (-1, 1). \tag{2.4}$$
Because $F_y(\pm 1) = \mp\cos\lambda - b_g\sin\lambda$ are independent of $v_x(\tilde{x})$, the equilibrium $F_y(u_{\rm eq})=0$ satisfies the quadratic $v_x b_g u^2 + \cos\lambda\,u + b_g(\sin\lambda - v_x) = 0$, whose stable confining root ($F_y'(u_+) = -\sqrt{\Delta} < 0$) and unstable barrier root ($u_-$) are
$$u_\pm(\lambda,\tilde{x}) = \frac{-\cos\lambda \pm \sqrt{\Delta(\lambda,\tilde{x})}}{2 v_x(\tilde{x})\,b_g}, \qquad \Delta(\lambda,\tilde{x}) = \cos^2\lambda + 4 v_x(\tilde{x})\,b_g^2\big(v_x(\tilde{x}) - \sin\lambda\big). \tag{2.5}$$
Evaluating the parabola vertex $u_{\rm vert} = -\cos\lambda/(2 v_x b_g)$ at the boundary-zero angle $\lambda_0 = \arctan(1/b_g)$ ($\cos\lambda_0 = b_g/\sqrt{1+b_g^2}$) separates confinement loss into two exact continuous branches:
1. **Boundary-exit branch ($v_x \le \frac{1}{2\sqrt{1+b_g^2}}$):** Here $u_{\rm vert}(\lambda_0) \le -1$, so $u_+$ exits through $u = -1$ ($\tilde{y}_{\rm eq}\to -\infty$) at $|\lambda_{\rm ej}| = \arctan(1/b_g)$, injecting particles parallel to $\mathbf{B}_{\rm up} = (\hat{\mathbf{x}} + b_g\hat{\mathbf{z}})/\sqrt{1+b_g^2}$ ($63.43^\circ$ at $b_g=0.5$, matching Cerutti et al. 2014's $-63.6^\circ$ hotspot).
2. **Interior saddle-node branch ($v_x > \frac{1}{2\sqrt{1+b_g^2}}$):** Here $u_{\rm vert}(\lambda_0) \in (-1, 0)$, so the exhaust field $\tilde{E}_y$ preserves a finite confining well past $\lambda_0$ until $u_+$ and $u_-$ collide at $\Delta(\lambda_{\rm sn}, \tilde{x}) = 0$, giving the exact saddle-node escape angle
   $$\sin\lambda_{\rm sn}(b_g, v_x) = \sqrt{1 + 4 v_x^2 b_g^2(1+b_g^2)} - 2 v_x b_g^2 \;>\; \frac{1}{\sqrt{1+b_g^2}}. \tag{2.6}$$
   Escaping at $\lambda_{\rm sn} > \lambda_0$ injects particles into $\mathbf{B}_{\rm up}$ with finite pitch angle $\Delta\alpha \sim \lambda_{\rm sn} - \lambda_0 > 0$, triggering immediate helical gyration and enhanced synchrotron cooling at strong guide fields ($b_g \gtrsim 1$).

#### Theorem 2.2 (3D Drift-Kink Punch-Through Criterion)
For $b_g = 0$ and 3D RDKI corrugation $\tilde{y}_0(\tilde{z}) = \tilde{A}_{\rm kink}\sin(\tilde{k}_z\tilde{z})$, transforming the transverse Speiser equation into $\tilde{\eta} = \tilde{y} - \tilde{y}_0(\tilde{z})$ ($\beta_z \approx 1$) gives $\ddot{\tilde{\eta}} + \tilde{\gamma}^{-1}\tanh(\tilde{\eta}/\tilde{\delta}) = \tilde{A}_{\rm kink}\tilde{k}_z^2\sin(\tilde{k}_z\tilde{z})$. Because $|\tanh| < 1$ saturates strictly at unity, confinement fails once
$$\mathcal{K}_{\rm kink}(\gamma) \equiv r_L(\gamma)\,A_{\rm kink}\,k_z^2 \gtrsim 1 \;\Longleftrightarrow\; \gamma \gtrsim \gamma_{\rm kink} = \frac{1}{(A_{\rm kink}/\delta)(k_z\delta)^2}\frac{\delta}{\rho_c}, \tag{2.7}$$
yielding the three-regime scaling $\tilde{\gamma}_{\max} \simeq \max(\sqrt{\eta_{\rm rec}}, \min(\tilde{\gamma}_{\rm Hillas}, \mathcal{K}_c\tilde{\gamma}_{\rm kink}))$ ($\mathcal{K}_c \approx 1.0\text{--}1.3$) unifying coherent Speiser acceleration ($A/\delta \lesssim 0.1$), Chernoglazov et al.'s (2023) $\gamma_{\max} \sim \sigma_c$ cap ($\delta \sim r_L(\sigma_c)$), and collapse onto the classical upstream burnoff floor $\sqrt{\eta_{\rm rec}}$ ($A/\delta \gtrsim 1.5$).

#### 3.2 Exact Relativistic Two-Fluid RDKI Eigenvalues, 1-Zone Magnetic-Tension Threshold vs PIC Inputs, and Restated Guide-Field Window

In Revision Round 1, the linear $b_g = 0$ RDKI drive $\alpha_0 \equiv \gamma_{\rm KI,0}/(k_z c)$ was written using Zenitani & Hoshino's (2007, Sec. 4.3, Eq. 25) perturbative analytical estimate,
$$\alpha_0^{\rm pert}(k_z\delta) \approx \beta_d\left[1 - \gamma_d\left(\frac{mc^2}{T} + \frac{\Gamma}{\Gamma-1}\right)\beta_d^2\,(k_z\delta)\right] \;\xrightarrow{T\gg mc^2,\,\Gamma=4/3}\; \beta_d\big[1 - 4\gamma_d\beta_d^2(k_z\delta)\big], \tag{2.8}$$
while $b_{g,\rm crit} = 0.48$ was evaluated in the long-wavelength ($k_z\delta \to 0$) limit. Direct audit shows two strict limitations of Eq. (2.8):
1. Zenitani & Hoshino (2007, Sec. 4.3) derive Eq. (2.8) **only in the long-wavelength, small-drift limit** ($\beta_d \ll 1$, $k_z\delta \ll [4\gamma_d\beta_d^2]^{-1}$). At our scan wavenumber $k_z\delta = 0.67$, for $\beta_d = 0.30$ ($\gamma_d = 1.0483$), Eq. (2.8) yields $\alpha_0^{\rm pert} = 0.2241$ ($T\gg mc^2$; $0.2052$ for $T=mc^2$), NOT $\beta_d = 0.30$. For Cerutti et al.'s (2014) $\beta_d = 0.60$ ($\gamma_d = 1.25$), $4\gamma_d\beta_d^2(0.67) = 1.206 > 1$, so Eq. (2.8) breaks down and gives an unphysical **negative** $\alpha_0^{\rm pert} = -0.1236$.
2. To obtain exact finite-$k_z\delta$, finite-$\beta_d$ linear growth rates at $b_g = 0$ without small-$\beta_d$ approximations, we solve Zenitani & Hoshino's (2007, Appendix B) **exact** linearized relativistic two-fluid + Maxwell Harris-sheet eigenvalue problem ($\Gamma = 4/3$, $k_x = 0, b_g = 0$, decoupled 9-variable RDKI parity block in relative density variables $\tilde{D}_\pm = \hat{D}_\pm/\operatorname{sech}^2(y/\delta)$ to eliminate $1/f$ singularities) via Chebyshev-Gauss-Lobatto spectral collocation (`verify.py` Sec. 2.3, $N = 28, L = 6\delta$). This reproduces Zenitani & Hoshino's (2007 Fig. 20; 2008 Fig. 1) published eigenvalues quantitatively ($\beta_d = 0.30, T = mc^2$: $\tau_c\omega_i = 0.1113$ at $k_z\delta = 0.50$, $0.1465$ at $0.67$, $0.1520$ at $0.70$ [ZH08 Fig. 1: $0.153$], $0.1946$ at $1.00$ [ZH07: $0.19$]) and gives at $k_z\delta = 0.67$:
   - **$\beta_d = 0.30$:** $\tau_c\omega_i = 0.1468$ ($T\gg mc^2$) $\implies \alpha_0^{\rm 2F} = \mathbf{0.2192}$ (and $\tau_c\omega_i = 0.1465 \Rightarrow \alpha_0^{\rm 2F} = \mathbf{0.2186}$ at $T = mc^2$).
   - **$\beta_d = 0.60, T\gg mc^2$ (Cerutti et al. 2014):** $\tau_c\omega_i = \mathbf{0.1514} \implies \alpha_0^{\rm 2F} = \mathbf{0.2259}$, completely fixing the $-0.1236$ perturbative breakdown and matching Cerutti et al.'s (2014, Sec. 3.2, $\delta/\rho_0 \approx 2.7$) measured 2DYZ PIC growth rate ($\gamma_{\rm KI}\omega_0^{-1} \approx 0.055 \Rightarrow \tau_c\gamma_{\rm KI} = 0.1485 \Rightarrow \alpha_0^{\rm PIC} = \mathbf{0.2216}$) to **$1.9\%$** (and their 3D0 rate $0.060\omega_0 \Rightarrow \alpha_0^{\rm PIC} = \mathbf{0.2418}$).

**1-Zone Harris Midplane Magnetic-Tension Estimate vs Published PIC Stabilization Inputs:**
In a pressure-balanced Harris midplane ($2 p_0 = B_0^2/(8\pi)$, two-species proper enthalpy density $e_{\rm tot} + p_{\rm tot} = 2 h_{\rm half}\cdot (2p_0)$ where $h_{\rm half} = 2$ for $T\gg mc^2$ and $h_{\rm half} = \frac{1}{2}(mc^2/T) K_3(mc^2/T)/K_2(mc^2/T) = 2.185$ for Synge–Jüttner $T = mc^2$), balancing uniform-sheet guide-field Alfvén tension $\omega_{A,g}^2 = k_z^2 c^2 b_g^2 / (h_{\rm half}\gamma_d^2 + b_g^2)$ against the $b_g = 0$ linear drive $\gamma_{\rm KI,0} = \alpha_0 k_z c$ yields the **1-zone midplane tension estimate**
$$\gamma_{\rm KI}(k_z, b_g) = \sqrt{\max\!\left(0,\;\gamma_{\rm KI,0}^2(k_z) - k_z^2 c^2\frac{b_g^2}{h_{\rm half}\gamma_d^2 + b_g^2}\right)}, \qquad b_{g,\rm crit}^{\rm tension}(k_z\delta) = \sqrt{h_{\rm half}}\,\gamma_d\,\frac{\alpha_0(k_z\delta)}{\sqrt{1 - \alpha_0^2(k_z\delta)}}. \tag{2.9}$$
Evaluated **consistently at $k_z\delta = 0.67$**, Eq. (2.9) predicts:
- **$\beta_d = 0.30, k_z\delta = 0.67$:** $b_{g,\rm crit}^{\rm tension} = \mathbf{0.333}$ (exact 2-fluid, $T\gg mc^2$), **$\mathbf{0.347}$** (exact 2-fluid, Synge–Jüttner $T = mc^2$), and **$\mathbf{0.341}$** (using ZH07 Eq. 25's $\alpha_0^{\rm pert} = 0.2241, T\gg mc^2$) — significantly below the $k_z\delta \to 0$ limit $\sqrt{h_{\rm half}}\gamma_d^2\beta_d = 0.466\text{--}0.487$.
- **$\beta_d = 0.60, k_z\delta = 0.67$ (Cerutti et al. 2014):** $b_{g,\rm crit}^{\rm tension} = \mathbf{0.410}$ (exact 2-fluid $\alpha_0^{\rm 2F} = 0.2259$; or **$0.402\text{--}0.441$** using Cerutti et al.'s 2DYZ/3D0 PIC $\alpha_0^{\rm PIC}$).

As Zenitani & Hoshino (2008, Sec. 6) emphasize, no closed-form analytical formula gives the exact inhomogeneous kinetic Harris-sheet RDKI cutoff: Eq. (2.9) is a 1-zone midplane approximation that omits spatial $\operatorname{sech}^2(y/\delta)$ density profiles, counter-streaming centrifugal/firehose destabilization along bent guide-field lines ($b_{g,\rm firehose} = \sqrt{h_{\rm half}}\gamma_d\beta_d \approx 0.44\text{--}0.50$ at $\beta_d=0.30$ and $1.06$ at $\beta_d=0.60$), and kinetic gyro-averaging/tearing competition. Accordingly, we treat published PIC stabilization thresholds as **explicitly labeled PIC-calibrated inputs** alongside our 1-zone tension estimates (`verify.py` Sec. 2.3):
- **`C1` ($b_{g,\rm crit} = 0.341$):** 1-zone tension balance at $k_z\delta = 0.67, \beta_d = 0.30$ (equivalent on the $0.05$-step grid to exact 2-fluid $0.333\text{--}0.347$).
- **`C2` ($b_{g,\rm crit} = 0.410$):** 1-zone tension balance at $k_z\delta = 0.67, \beta_d = 0.60$ (exact 2-fluid $\alpha_0^{\rm 2F} = 0.2259$).
- **`C3` ($b_{g,\rm crit} = 0.500$):** Published PIC input from Zenitani & Hoshino (2008, Sec. 3.1 & Fig. 1, complete cutoff $0.45\text{--}0.50$) and Cerutti et al. (2014, Sec. 3.2–3.3, 3D tearing-over-kink crossover $\gamma_{\rm TI} \gtrsim \gamma_{\rm KI}$ at $b_g \approx 0.50\text{--}0.55$, run `3D050`).
- **`C4` ($b_{g,\rm crit} = 0.700$):** Published PIC input from Cerutti et al. (2014, Sec. 3.1–3.2 & Fig. 5, complete 2DYZ linear RDKI vanishing between $b_g = 0.60$ and $0.75$).

Adopting the supercritical Landau saturation closure $A_{\rm kink}(b_g) = A_{\rm sat,0}\gamma_{\rm KI}(b_g)/\gamma_{\rm KI,0}$ (with $A_{\rm sat,0}/\delta$ an explicit PIC-calibrated fold-over input), Schoeffler et al.'s (2023) 3D compression $C_B(b_g)$ (also cross-checked against fixed $C_B = 2.0$), and $\eta_{\rm rec}(b_g) = \eta_0/\sqrt{1+b_g^2}$, we scan a dense 15-point grid $b_g \in \{0.00, 0.10, 0.20, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.65, 0.70, 0.80, 1.00, 1.30, 1.60\}$ across all four cutoffs `C1`–`C4` and both $\tilde{\Phi}$ ON/OFF plus flat ($A_{\rm kink} = 0$) baselines (Table 3). Because flat-sheet yield decreases monotonically with $b_g$ ($59.8\times$ drop for $\tilde{\Phi}$ ON, $14.3\times$ for $\tilde{\Phi}$ OFF by $b_g = 1.60$) while RDKI punch-through (Theorem 2.2) quenches super-burnoff emission sharply whenever $A_{\rm kink}/\delta \gtrsim 0.3$, **the peak always sits immediately above the active kink cutoff ($b_{g,\rm opt} \approx b_{g,\rm crit}^+$)**: moving cleanly from $b_g = 0.35$ (`C1`) $\to 0.45$ (`C2`) $\to 0.50$ (`C3`) $\to 0.70$ (`C4`) identically for $\tilde{\Phi}$ ON, $\tilde{\Phi}$ OFF, and fixed $C_B = 2.0$. We therefore restate the super-burnoff window accurately as **$b_g \approx 0.35\text{--}0.75$** (peaking at $b_{g,\rm opt} \approx b_{g,\rm crit}^+$, with the upper decline above $b_g \gtrsim 0.7\text{--}0.8$ intrinsic to Maxwell-consistent orbits and the lower cutoff controlled by 3D RDKI stabilization).

---

### 4. Pillar 3: Maxwell-Consistent Retarded Full-Sky Light Curves and Macroscopic Overlap-Dilution Theorem

#### 4.1 Separating Purely Dynamical Steady-Drive Features from Assumed Macroscopic Envelopes
We inject $N = 3600$ hot relativistic $e^\pm$ pairs (equal $e^+$ and $e^-$; $\langle\tilde{\gamma}_0\rangle = 0.075$, i.e. $\langle\gamma_0\rangle = 1.3\times 10^8$ at $B_0' = 3\text{ mG}$) across $\tau_{\rm inj} \in [0.5, 22.0]$ into the strictly Maxwell-consistent potentials Eqs. (2.2)–(2.3), binning $>100\text{ MeV}$, $>160\text{ MeV}$, and 7-channel ($1\text{--}500\text{ MeV}$) synchrotron emission onto $N_{\rm obs} = 400$ equal-area sky pixels at both emission time $\tau_{\rm em}$ and retarded observer time $\tau_{\rm obs} = \tau_{\rm em} - \hat{\mathbf{n}}_{\rm obs}\cdot\tilde{\mathbf{r}}_{\rm em}$.

To separate dynamical outputs from assumed macroscopic temporal profiles and verify robustness across our restated $b_g \approx 0.35\text{--}0.75$ window, we run six configurations (Table 4):
- **Purely dynamical steady-drive benchmarks (`D1` $b_g=0.50, \tilde{\Phi}$ ON [Cerutti+14 `3D050` benchmark]; `D1b` $b_g=0.35, \tilde{\Phi}$ ON [`C1` tension peak]; `D2` $b_g=0.50, \tilde{\Phi}$ OFF; `D3` RDKI-disrupted $b_g=0$):** Constant reconnection rate $\eta_{\rm rec} = \eta_0/\sqrt{1+b_g^2}$ over $\tau \in [0, 22]$ (smooth tanh turnoff, analytic $\mathcal{F}(\tau)$), with **zero** imposed Gaussian pulses and **zero** imposed flux-rope sway. All variability and angular sweeping arise dynamically from Faraday flux pileup $\tilde{B}_y(\tilde{x},\tau) = \mathcal{F}(\tau) W'(\tilde{x})$, Speiser acceleration, beam-dump cooling, and relativistic light-travel retardation ($d\tau_{\rm obs}/d\tau_{\rm em} = 1 - \hat{\mathbf{n}}_{\rm obs}\cdot\boldsymbol{\beta} \ll 1$).
- **Explicitly labeled assumed macroscopic drive/sway cases (`A1` assumed two-Gaussian Mora-like drive, `A2` assumed two-Gaussian drive + assumed $18^\circ$ macroscopic flux-rope sway):** Demonstrates directly how the multi-day envelope duration $\mathrm{FWHM}_{4\pi}$ and single-observer pulse width follow the assumed macroscopic drive/sway inputs, whereas kinetic beaming ($\Omega_{50}(E)$, $bf(E)$, $R_{p99}$), retardation boost, and rising doubling time $t_d$ are intrinsic to the Maxwell-consistent kinetic emission.

All comoving times scale with $T_{\rm rad}' = R_{\rm rad}'/c = 9.16\text{ hr}\,(B_0'/3\text{ mG})^{-3/2}$. Under the bulk relativistic Doppler boosting $\delta_D \approx 4\text{--}6$ required by Pillar 1 for $B_0' = 3\text{--}5\text{ mG}$, observer-frame durations compress by $1/\delta_D$ (e.g., $T_{\rm rad}'/\delta_D = 1.83\text{ hr}$ at $B_0'=3\text{ mG}, \delta_D=5$, compressing the steady-drive median observer FWHM from $42.1\text{--}51.5\text{ hr}$ comoving to $\sim 8.4\text{--}10.3\text{ hr}$ observed without needing imposed sway).

#### Theorem 3.2 (Macroscopic Multi-Plasmoid Overlap-Dilution Theorem)
For a macroscopic sheet containing active emitters with elementary kinetic beaming $f_{\rm kb,1}$ aimed within a macroscopic emission belt $\Omega_{\rm belt} = 4\pi/f_{\rm belt}$ ($p_{\rm hit} = f_{\rm belt}/f_{\rm kb,1}$) and super-burnoff luminosities $L_j$, define the inverse participation ratio $N_{\rm eff} \equiv (\sum_j L_j)^2 / \sum_j L_j^2$ and angular overlap $\mathcal{N}_{\rm ov} \equiv N_{\rm eff} p_{\rm hit}$.
1. For $N_{\rm seg}$ uniform fragmented patches, exact binomial moments give $\sigma/\mu = \sqrt{(1-p_{\rm hit})/\mathcal{N}_{\rm ov}}$.
2. For a scale-free Poisson plasmoid hierarchy $\lambda(w) = C_N w^{-\alpha_p}$ on $[w_{\min}, w_{\max}]$ with $L(w) \propto w^{\beta_P}$ ($\alpha_p=2$) and mean top-scale count $N_{\rm top} \equiv C_N w_{\max}^{1-\alpha_p}/(\alpha_p - 1)$, Campbell's theorem gives exact unconditional fractional RMS $\sigma/\mu = \mathcal{N}_{\rm ov}^{-1/2}$ with $N_{\rm eff} = I_1^2/I_2$. Whenever $\beta_P > \alpha_p - 1$:
   $$N_{\rm eff} = N_{\rm top}\,\frac{(\alpha_p-1)(2\beta_P-\alpha_p+1)}{(\beta_P-\alpha_p+1)^2}\left[1 + O\!\left((w_{\min}/w_{\max})^{\beta_P-\alpha_p+1}\right)\right] \xrightarrow{\alpha_p=2,\,\beta_P=2} 3\,N_{\rm top} \quad (\text{independent of } L/\delta). \tag{3.1}$$
   Thus UV-dominated monster plasmoids preserve kinetic beaming contrast to $L/\delta \to \infty$, whereas 3D kink fragmentation ($N_{\rm seg} \gtrsim 30\text{--}100$) dilutes it to the belt floor.

---

## Verification

All analytical bounds, retarded-time light-travel convolutions, Maxwell checks ($\max|\nabla\cdot\tilde{\mathbf{B}}| \le 2.22\times 10^{-10}$, $\max|\nabla\times\tilde{\mathbf{E}} + \partial_\tau\tilde{\mathbf{B}}| \le 6.94\times 10^{-11}$), Theorem 2.1 two-branch tests, Theorem 2.2 scans, exact 9-variable Chebyshev 2-fluid RDKI eigenvalues, dense multi-cutoff guide-field sensitivity tables, Pillar 3 full-sky retarded light curves (`D1`, `D1b`, `D2`, `D3`, `A1`, `A2`), and Theorem 3.2 Campbell Monte Carlo checks are verified deterministically by `verify.py` (Python 3 + `numpy` + `scipy` only, single-threaded BLAS, passing under `python3 -W error` with exit code `0` in `132.85 s`).

### Summary Tables

**Table 1: Binding Unbeamed Causal Square-Sheet Bounds ($C_B = \delta_D = f_{\rm kb} = \xi_{\rm acc} = \mathcal{A} = 1$, $\eta_{\rm rec} = 0.1$)**

| Crab Flare Benchmark | $L_{\rm iso,>160}$ [erg s$^{-1}$] | $E_{\rm peak}$ / $E_c$ [MeV] | $t_{\rm var}$ / $t_{\rm dec}$ [hr] | Binding $B_{\rm Hillas}'$ [mG] | $B_{\rm cool}'$ [mG] | Aux. $B_{\rm gm}'$ [mG] | Binding $B_{\rm Poynt}'(1)$ [mG] | Binding $B_{\rm Poynt}'(5\%)$ [mG] | Power Deficit @ $0.3\text{ mG}$ / $3\text{ mG}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2011 Apr Peak (BB7, Buehler+12) | $3.5\times 10^{36}$ | 375 | 8.0 / 14.4 | **18.50** | 1.83 | 5.81 | 99.20 | **443.6** | $2.19\times 10^6$ / $2.19\times 10^4$ |
| 2011 Apr Sub-flare 1 ($t_d=4\text{ h}$) | $2.0\times 10^{36}$ | 375 | 4.0 / 36.0 | **29.37** | 0.99 | 5.40 | 149.97 | **670.7** | $5.00\times 10^6$ / $5.00\times 10^4$ |
| 2011 Apr (`#10602` benchmark) | $2.0\times 10^{36}$ | 380 | 8.0 / 8.0 | **18.59** | 2.69 | 7.07 | 74.99 | **335.3** | $1.25\times 10^6$ / $1.25\times 10^4$ |
| 2013 Mar Peak (BB4, Mayer+13) | $1.4\times 10^{36}$ | 484 | 5.0 / 12.0 | **27.56** | 1.89 | 7.23 | 100.38 | **448.9** | $2.24\times 10^6$ / $2.24\times 10^4$ |
| 2010 Sep Flare (Arakawa+20) | $1.0\times 10^{36}$ | 250 | 12.0 / 24.0 | **12.34** | 1.49 | 4.28 | 35.35 | **158.1** | $2.78\times 10^5$ / $2.78\times 10^3$ |
| Small Flare 7b (Arakawa+20) | $3.6\times 10^{35}$ | 398 | 14.4 / 14.4 | **12.76** | 1.79 | 4.78 | 17.67 | **79.0** | $6.94\times 10^4$ / $6.94\times 10^2$ |

**Table 2: Strict Causal Area $A_{\rm causal}' = (\delta_D c t_{\rm var})^2$ Feasibility Manifold — April 2011 Peak ($L_{\rm iso,>160}=3.5\times 10^{36}\text{ erg s}^{-1}$, $E_{\rm peak}=375\text{ MeV}$, $t_{\rm var}=8\text{ hr}$, $t_{\rm dec}=14.4\text{ hr}$, $C_B=2.5$, $b_g=0.4$, $\eta_{\rm rec}=0.1$, $\eta_{>160}=0.05$)**

| $B_0'$ [mG] | $\delta_D$ | $L_{\rm causal}'$ [cm] | $B_{\rm Hillas}'$ [mG] | $B_{\rm cool}'$ [mG] | $f_{\rm kb}$ ($p_D=3$) | $f_{\rm kb}$ ($p_D=4$) | $f_{\Omega,b}$ ($p=3/4$) | $f_{\Omega,s}$ ($p=3/4$) | $\sigma_{h,\min}^{\rm pinch}$ ($\zeta_{\rm up}=1$) | Causal Verdict ($f_\Omega \le 50$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0.3 | 1.0 | $8.63\times 10^{14}$ | 13.63 (N) | 0.73 (N) | $2.19\times 10^6$ | $2.19\times 10^6$ | $2.2\times 10^6$ | $2.2\times 10^6$ | 0.09 | No (Hillas, cool, $f_\Omega>50$) |
| 0.3 | 10.0 | $8.63\times 10^{15}$ | 1.36 (N) | 0.34 (N) | 21.9 | 2.2 | 1093 / 109 | 2187 / 219 | 0.09 | No (Hillas, cool, $f_\Omega>50$) |
| 1.0 | 1.0 | $8.63\times 10^{14}$ | 13.63 (N) | 0.73 (Y) | $1.97\times 10^5$ | $1.97\times 10^5$ | $2.0\times 10^5$ | $2.0\times 10^5$ | 0.55 | No (Hillas, $f_\Omega>50$) |
| 1.0 | 10.0 | $8.63\times 10^{15}$ | 1.36 (N) | 0.34 (Y) | 2.0 | 0.2 | 98 / 50 | 197 / 100 | 0.55 | No (Hillas) |
| 2.0 | 3.0 | $2.59\times 10^{15}$ | 4.54 (N) | 0.51 (Y) | 202.5 | 67.5 | 911 / 304 | 1822 / 607 | 1.56 | No (Hillas, $f_\Omega>50$) |
| 2.0 | 8.0 | $6.91\times 10^{15}$ | 1.70 (Y) | 0.37 (Y) | 1.5 | 0.2 | 48 / 32 | 96 / 64 | 1.56 | Borderline (bipolar $p=4$) |
| 3.0 | 1.0 | $8.63\times 10^{14}$ | 13.63 (N) | 0.73 (Y) | 21867.0 | 21867.0 | $2.2\times 10^4$ | $2.2\times 10^4$ | 2.87 | No (Hillas, $f_\Omega>50$) |
| 3.0 | 2.0 | $1.73\times 10^{15}$ | 6.82 (N) | 0.58 (Y) | 683.3 | 341.7 | 1367 / 683 | 2733 / 1367 | 2.87 | No (Hillas, $f_\Omega>50$) |
| 3.0 | 3.0 | $2.59\times 10^{15}$ | 4.54 (N) | 0.51 (Y) | 90.0 | 30.0 | 405 / 135 | 810 / 270 | 2.87 | No (Hillas, $f_\Omega>50$) |
| 3.0 | 4.0 | $3.45\times 10^{15}$ | 3.41 (N) | 0.46 (Y) | 21.4 | 5.3 | 171 / 43 | 342 / 85 | 2.87 | No (Hillas) |
| 3.0 | 5.0 | $4.32\times 10^{15}$ | 2.73 (Y) | 0.43 (Y) | 7.0 | 1.4 | 87 / 17 | 175 / 35 | 2.87 | **Yes ($p=4$ only)** |
| 3.0 | 6.0 | $5.18\times 10^{15}$ | 2.27 (Y) | 0.40 (Y) | 2.8 | 0.5 | 51 / 18 | 101 / 36 | 2.87 | **Yes ($p=4$ only)** |
| 3.0 | 8.0 | $6.91\times 10^{15}$ | 1.70 (Y) | 0.37 (Y) | 0.7 | 0.1 | 32 / 32 | 64 / 64 | 2.87 | Borderline (bipolar $p=4$) |
| 5.0 | 1.0 | $8.63\times 10^{14}$ | 13.63 (N) | 0.73 (Y) | 7872.1 | 7872.1 | 7872 / 7872 | 7872 / 7872 | 6.18 | No (Hillas, $f_\Omega>50$) |
| 5.0 | 3.0 | $2.59\times 10^{15}$ | 4.54 (Y) | 0.51 (Y) | 32.4 | 10.8 | 146 / 49 | 292 / 97 | 6.18 | Borderline (bipolar $p=4$) |
| 5.0 | 4.0 | $3.45\times 10^{15}$ | 3.41 (Y) | 0.46 (Y) | 7.7 | 1.9 | 62 / 15 | 123 / 31 | 6.18 | **Yes ($p=4$ only)** |
| 5.0 | 5.0 | $4.32\times 10^{15}$ | 2.73 (Y) | 0.43 (Y) | 2.5 | 0.5 | 31 / 12 | 63 / 25 | 6.18 | **Yes ($p=4$; bip $p=3$)** |
| 15.0 | 1.0 | $8.63\times 10^{14}$ | 13.63 (Y) | 0.73 (Y) | 874.7 | 874.7 | 875 / 875 | 875 / 875 | 32.11 | No ($f_\Omega>50$) |
| 63.0 | 1.0 | $8.63\times 10^{14}$ | 13.63 (Y) | 0.73 (Y) | 49.6 | 49.6 | 50 / 50 | 50 / 50 | 276.38 | **Yes ($p=3$ & $p=4$)** |

**Table 3: Dense Guide-Field Scan Across 1-Zone Tension Cutoffs (`C1`, `C2`), PIC-Calibrated Inputs (`C3`, `C4`), and Flat Baselines ($k_z\delta = 0.67$, $A_{\rm sat,0}/\delta = 1.5$)**

| RDKI Cutoff Calibration | Source / Status at $k_z\delta = 0.67$ | $b_{g,\rm crit}$ | Peak $b_{g,\rm opt}$ ($\tilde{\Phi}$ ON / OFF) | Peak $E_{>160}$ ($\tilde{\Phi}$ ON / OFF) | Peak $f_{>160}$ / $E_{c,99}$ ($\tilde{\Phi}$ ON) | $\ge 50\%$ Window ($\tilde{\Phi}$ ON / OFF) | Contrast vs $b_g=0$ / $b_g=1.6$ ($\tilde{\Phi}$ ON) |
|---|---|---:|---:|---:|---:|---:|---:|
| **C1: 1-zone tension ($\beta_d=0.30$)** | Exact 2F $\alpha_0=0.219$ ($0.333\text{--}0.347$); ZH07 Eq. 25 ($0.341$) | **0.341** | **0.35 / 0.35** | 100.59 / 103.03 | $25.9\%$ / $246.9\text{ MeV}$ | **$0.35\text{--}0.70$** / $0.35\text{--}0.80$ | $2763\times$ / $35.8\times$ |
| **C2: 1-zone tension ($\beta_d=0.60$)** | Exact 2F $\alpha_0=0.226$ (C14 PIC $\alpha_0=0.222\text{--}0.242$) | **0.410** | **0.45 / 0.45** | 90.65 / 99.59 | $24.4\%$ / $249.9\text{ MeV}$ | **$0.45\text{--}0.70$** / $0.45\text{--}0.80$ | $2490\times$ / $32.2\times$ |
| **C3: PIC crossover input** | Chosen PIC input: ZH08 ($0.45\text{--}0.50$), C14 $\gamma_{\rm TI}>\gamma_{\rm KI}$ ($\sim 0.50$) | **0.500** | **0.50 / 0.50** | 83.26 / 94.21 | $23.3\%$ / $252.4\text{ MeV}$ | **$0.50\text{--}0.70$** / $0.50\text{--}1.00$ | $2287\times$ / $29.6\times$ |
| **C4: PIC 2DYZ linear cutoff** | Chosen PIC input: C14 Fig. 5 ($\gamma_{\rm KI}\to 0$ at $0.60\text{--}0.75$) | **0.700** | **0.70 / 0.70** | 53.55 / 73.20 | $17.2\%$ / $202.1\text{ MeV}$ | **$0.70\text{--}0.80$** / $0.70\text{--}1.00$ | $1471\times$ / $19.0\times$ |
| **Flat baseline ($A_{\rm kink}=0, C_B=2$)** | Pure Maxwell orbit control (no 3D RDKI) | 0 | **0.00 / 0.10** | 118.07 / 118.35 | $28.2\%$ / $270.2\text{ MeV}$ | $0.00\text{--}0.65$ / $0.00\text{--}0.80$ | — / $59.8\times$ |

*(Fixed-$C_B = 2.0$ verification confirms identical peaks at $b_g = 0.35$ for `C1` and $b_g = 0.45$ for `C2`, proving peak tracking is not an artifact of the empirical $C_B(b_g)$ compression profile.)*

**Table 4: Strictly Maxwell-Consistent Pillar 3 Light Curves (Comoving $B_0' = 3.0\text{ mG}$, $T_{\rm rad}' = 9.16\text{ hr}$; divide durations by $\delta_D$ in observer frame)**

| Configuration (Dynamical vs Assumed Inputs) | $f_{>160}$ | $\mathrm{FWHM}_{4\pi}$ / $t_{d,4\pi}$ [hr] | Retarded $R_{\rm pk}$ / $R_{p99}$ / $R_{p95}$ | Unret. $R_{p99}$ (Ret Boost) | Top-15 Med FWHM / $t_d$ [hr] | $P(>10 L_{4\pi})$ | Polar Floor | $\alpha_{\rm obs}$ vs $\alpha_{4\pi}$ | $\Omega_{50}/4\pi$ ($1\to 160\to 500\text{ MeV}$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **D1: Steady drive** ($b_g=0.50$, $\tilde{\Phi}$ ON, no sway) [C14 Bench] | $7.79\%$ | 67.9 / 6.7 | $55.2\times$ / $42.9\times$ / $15.1\times$ | $27.4\times$ ($1.57\times$) | 51.5 / 1.3 | 10.5% | 0.272 | 1.91 vs 2.73 | $23.8\% \to 7.5\% \to 2.5\%$ |
| **D1b: Steady drive** ($b_g=0.35$, $\tilde{\Phi}$ ON, no sway) [C1 Peak] | $9.90\%$ | 91.2 / 8.0 | $58.2\times$ / $41.3\times$ / $15.1\times$ | $30.0\times$ ($1.38\times$) | 42.1 / 1.6 | 9.0% | 0.136 | 1.56 vs 2.43 | $30.2\% \to 6.8\% \to 2.2\%$ |
| **D2: Steady drive** ($b_g=0.50$, $\tilde{\Phi}$ OFF, no sway) [$\tilde{\Phi}$ sens.] | $9.76\%$ | 84.2 / 7.2 | $65.7\times$ / $34.5\times$ / $10.8\times$ | $27.0\times$ ($1.28\times$) | 53.8 / 1.7 | 6.5% | 0.236 | 1.62 vs 2.63 | $23.2\% \to 6.2\% \to 2.0\%$ |
| **D3: Steady RDKI** ($b_g=0.00$, $A/\delta=1.5$, $\tilde{\Phi}$ ON) [Quench] | $0.015\%$ | 98.3 / 5.4 | $16.9\times$ / $14.4\times$ / $8.7\times$ | $10.5\times$ ($1.37\times$) | 7.0 / 2.1 | 4.2% | 1.467 | — | $42.0\% \to 25.0\% \to 3.0\%$ |
| *A1: Assumed 2-Gauss drive* ($b_g=0.50$, $\tilde{\Phi}$ ON, no sway) | $2.18\%$ | 70.2 / 5.0 | $86.5\times$ / $45.9\times$ / $14.9\times$ | $26.6\times$ ($1.73\times$) | 37.4 / 1.7 | 9.2% | 0.514 | 2.03 vs 4.10 | $15.5\% \to 7.8\% \to 2.5\%$ |
| *A2: Assumed 2-Gauss + $18^\circ$ sway* ($b_g=0.50$, $\tilde{\Phi}$ ON) | $2.18\%$ | 70.2 / 5.0 | $89.5\times$ / $61.1\times$ / $21.0\times$ | $30.6\times$ ($2.00\times$) | 9.4 / 1.6 | 10.8% | 0.561 | 2.20 vs 4.10 | $18.0\% \to 10.8\% \to 3.5\%$ |

*(In `D1`'s time-resolved table below, the retarded peak occurs at $t_{\rm obs} = 74.9\text{ hr}$ vs $t_{\rm em} = 184.9\text{ hr}$ for $L_{4\pi}$ because the emitting beam-dump wall lies $\sim 12\,R_{\rm rad}$ closer to the observer along $\hat{\mathbf{n}}_{\rm obs}$ than the coordinate origin, shifting $t_{\rm obs} = t_{\rm em} - \hat{\mathbf{n}}_{\rm obs}\cdot\mathbf{r}_{\rm em}/c$ earlier by $\sim 110\text{ hr}$ while compressing and amplifying the smoothed peak from $17.79$ unretarded to $39.15$ retarded.)*

### Verbatim Output of `python3 -W error verify.py`

```text
================================================================================
SECTION 0: EXACT SYNCHROTRON CONSTANTS & CRAB NEBULA BASELINE
================================================================================
eps_rad0 (E=B_perp) = 157.5568 MeV | x_p*eps_rad0 = 209.2662 MeV
eps_syn  (eta=0.1)  = 15.7557 MeV | x_p*eps_syn  = 20.9266 MeV
x_F = 0.285812, x_p (perp B) = 1.328195, x_p_iso (iso B) = 1.149339
Phi(>1.0) table = 0.499969 vs exact = 0.499995 (rel err = 5.13e-05)
B_eq(R_ts=0.15 pc) = 267.6 uG | Quiescent L(>100) = 7.619e+34, L(>160) = 3.609e+34 erg/s
Spectrum >160/>100 fractions: Apr2011(Ec=513.7MeV)=0.8482, Mar2013=0.7606, SF7b=0.8704

================================================================================
SECTION 1 (PILLAR 1): CAUSAL OBSERVABILITY MANIFOLD, LIGHT-TRAVEL DELAYS & SIGMA_H PINCH
================================================================================
Verified: geometric-mean identity sqrt(B_Hillas*B_cool) == B_gm (<1e-14), ratio identity (<1e-14),
and (B0, L_sheet)-invariant Universal Hot-Magnetization Pinch Theorem (<1e-13).

Table 1: Binding Unbeamed Causal Square-Sheet Bounds (C_B=delta_D=f_kb=xi_acc=A=1, eta_rec=0.1)
Flare                              |    B_Hil |  B_cool |  B_gm* |   B_P(1) |  B_P(5%) |  Def@0.3mG |   Def@3mG
2011 Apr Peak (BB7, Buehler+12)    |  18.50mG |  1.83mG | 5.81mG |  99.20mG |  443.6mG |   2.19e+06 |  2.19e+04
2011 Apr Sub-flare 1 (t_d=4h)      |  29.37mG |  0.99mG | 5.40mG | 149.97mG |  670.7mG |   5.00e+06 |  5.00e+04
2011 Apr (#10602 benchmark)        |  18.59mG |  2.69mG | 7.07mG |  74.99mG |  335.3mG |   1.25e+06 |  1.25e+04
2013 Mar Peak (BB4, Mayer+13)      |  27.56mG |  1.89mG | 7.23mG | 100.38mG |  448.9mG |   2.24e+06 |  2.24e+04
2010 Sep Flare (Arakawa+20)        |  12.34mG |  1.49mG | 4.28mG |  35.35mG |  158.1mG |   2.78e+05 |  2.78e+03
Small Flare 7b (Arakawa+20)        |  12.76mG |  1.79mG | 4.78mG |  17.67mG |   79.0mG |   6.94e+04 |  6.94e+02

Theorem 1.3b Verification: Extended-Sheet Light-Travel-Delay Smearing (t_var=8 hr, delta_D=1, beam phi=0 deg, lam=63.43 deg)
  L=8.63e+14 cm ( 1.00 c*t_var) | dt_geom=  10.7 hr | FWHM_obs=  9.9 hr | peak_dilution=0.8135 (1/1.23x)
  L=1.00e+16 cm (11.58 c*t_var) | dt_geom= 124.3 hr | FWHM_obs= 83.7 hr | peak_dilution=0.1018 (1/9.83x)
  L=3.00e+16 cm (34.75 c*t_var) | dt_geom= 372.9 hr | FWHM_obs=251.0 hr | peak_dilution=0.0341 (1/29.31x)
  Causal stored-energy ceiling (C_B=2.5, eta_rec=0.1): P_stored/P_Poynt,causal = pi*C_B^2/(3*eta_rec) = 65.45x
  At B0=3 mG, delta_D=1: causal Poynting needs f_kb=21867.0 (2.19e4); even 100% causal stored-energy dump needs f_kb=334.1 >> 50.

Table 2 (STRICT CAUSAL AREA A'=(delta_D c t_var)^2): April 2011 Peak (L>160=3.5e36, Epk=375MeV, t_var=8h, t_dec=14.4h, C_B=2.5, b_g=0.4, eta_rec=0.1, eta_>160=0.05)
B0[mG] |  d_D |  L_c[cm] |    B_Hil |  B_cool |  fkb(p=3) |  fkb(p=4) | fOm_b(p3/4) | fOm_s(p3/4) | sh(z=1) | Causal Verdict
   0.3 |  1.0 | 8.63e+14 | 13.63(N) | 0.73(N) | 2186695.5 | 2186695.5 |     2.2e+06 |     2.2e+06 |    0.09 | No (Hillas, cool, f_Om>50)
   0.3 |  6.0 | 5.18e+15 |  2.27(N) | 0.40(N) |     281.2 |      46.9 |  5062/844   |     1.0e+04 |    0.09 | No (Hillas, cool, f_Om>50)
   0.3 | 10.0 | 8.63e+15 |  1.36(N) | 0.34(N) |      21.9 |       2.2 |  1093/109   |  2187/219   |    0.09 | No (Hillas, cool, f_Om>50)
   1.0 |  1.0 | 8.63e+14 | 13.63(N) | 0.73(Y) |  196802.6 |  196802.6 |     2.0e+05 |     2.0e+05 |    0.55 | No (Hillas, f_Om>50)
   1.0 |  6.0 | 5.18e+15 |  2.27(N) | 0.40(Y) |      25.3 |       4.2 |   456/76    |   911/152   |    0.55 | No (Hillas, f_Om>50)
   1.0 | 10.0 | 8.63e+15 |  1.36(N) | 0.34(Y) |       2.0 |       0.2 |    98/50    |   197/100   |    0.55 | No (Hillas)
   2.0 |  1.0 | 8.63e+14 | 13.63(N) | 0.73(Y) |   49200.6 |   49200.6 |     4.9e+04 |     4.9e+04 |    1.56 | No (Hillas, f_Om>50)
   2.0 |  3.0 | 2.59e+15 |  4.54(N) | 0.51(Y) |     202.5 |      67.5 |   911/304   |  1822/607   |    1.56 | No (Hillas, f_Om>50)
   2.0 |  5.0 | 4.32e+15 |  2.73(N) | 0.43(Y) |      15.7 |       3.1 |   197/39    |   394/79    |    1.56 | No (Hillas)
   2.0 |  8.0 | 6.91e+15 |  1.70(Y) | 0.37(Y) |       1.5 |       0.2 |    48/32    |    96/64    |    1.56 | Borderline (bip p=4)
   3.0 |  1.0 | 8.63e+14 | 13.63(N) | 0.73(Y) |   21867.0 |   21867.0 |     2.2e+04 |     2.2e+04 |    2.87 | No (Hillas, f_Om>50)
   3.0 |  2.0 | 1.73e+15 |  6.82(N) | 0.58(Y) |     683.3 |     341.7 |  1367/683   |  2733/1367  |    2.87 | No (Hillas, f_Om>50)
   3.0 |  3.0 | 2.59e+15 |  4.54(N) | 0.51(Y) |      90.0 |      30.0 |   405/135   |   810/270   |    2.87 | No (Hillas, f_Om>50)
   3.0 |  4.0 | 3.45e+15 |  3.41(N) | 0.46(Y) |      21.4 |       5.3 |   171/43    |   342/85    |    2.87 | No (Hillas)
   3.0 |  5.0 | 4.32e+15 |  2.73(Y) | 0.43(Y) |       7.0 |       1.4 |    87/17    |   175/35    |    2.87 | Yes (p=4 only)
   3.0 |  6.0 | 5.18e+15 |  2.27(Y) | 0.40(Y) |       2.8 |       0.5 |    51/18    |   101/36    |    2.87 | Yes (p=4 only)
   3.0 |  8.0 | 6.91e+15 |  1.70(Y) | 0.37(Y) |       0.7 |       0.1 |    32/32    |    64/64    |    2.87 | Borderline (bip p=4)
   5.0 |  1.0 | 8.63e+14 | 13.63(N) | 0.73(Y) |    7872.1 |    7872.1 |  7872/7872  |  7872/7872  |    6.18 | No (Hillas, f_Om>50)
   5.0 |  2.0 | 1.73e+15 |  6.82(N) | 0.58(Y) |     246.0 |     123.0 |   492/246   |   984/492   |    6.18 | No (Hillas, f_Om>50)
   5.0 |  3.0 | 2.59e+15 |  4.54(Y) | 0.51(Y) |      32.4 |      10.8 |   146/49    |   292/97    |    6.18 | Borderline (bip p=4)
   5.0 |  4.0 | 3.45e+15 |  3.41(Y) | 0.46(Y) |       7.7 |       1.9 |    62/15    |   123/31    |    6.18 | Yes (p=4 only)
   5.0 |  5.0 | 4.32e+15 |  2.73(Y) | 0.43(Y) |       2.5 |       0.5 |    31/12    |    63/25    |    6.18 | Yes (p=4; bip p=3)
  15.0 |  1.0 | 8.63e+14 | 13.63(Y) | 0.73(Y) |     874.7 |     874.7 |   875/875   |   875/875   |   32.11 | No (f_Om>50)
  63.0 |  1.0 | 8.63e+14 | 13.63(Y) | 0.73(Y) |      49.6 |      49.6 |    50/50    |    50/50    |  276.38 | Yes (p=3 & p=4)

Multi-day Envelope Check (T_env=9 d => c*T_env=2.33e+16 cm > L_sheet=1e16 cm, L_env,>160=1e36 erg/s, delta_D=1, B0=3 mG):
  Causally connected on 9-day envelope: B_Hillas=2.66 mG <= 3 mG, f_kb=46.6 <= 50 (stationary sheet can power 9-day envelope, NOT 8-hr peak!).

Universal 3D Hot-Magnetization Pinch Floor sigma_h,min^univ (April 2011 Epk=375 MeV, eta_rec=0.1, kappa_3D=1):
  dD=1, C_B=1.0, b_g=0.0, z=10 (steady): sigma_h >= 379.29
  dD=1, C_B=2.5, b_g=0.4, z=10 (steady): sigma_h >= 278.26
  dD=1, C_B=2.5, b_g=0.4, z=1  (driven): sigma_h >= 27.83
  dD=3, C_B=2.5, b_g=0.4, z=1  (driven): sigma_h >= 5.36
  dD=4, C_B=2.5, b_g=0.4, z=1  (driven): sigma_h >= 3.48
  dD=5, C_B=2.5, b_g=0.4, z=1  (driven): sigma_h >= 2.49
  dD=5, C_B=2.5, b_g=0.4, z=10 (steady): sigma_h >= 24.89
  dD=6, C_B=2.5, b_g=0.4, z=1  (driven): sigma_h >= 1.89

VERITAS TeV IC bound (U_rad,eff=0.354 eV/cm^3): B_rad >= 0.013 mG (p=1.5), 0.129 mG (p=2.5)
Quiescent floor check: D_maj * L_iso,maj = 3.00e+34 erg/s = 0.83 * L_quies(>160 MeV)

================================================================================
SECTION 2 (PILLAR 2): STRICTLY MAXWELL-CONSISTENT 3D LANDAU-LIFSHITZ DYNAMICS
================================================================================
  Maxwell check [Constant drive, b_g=0.65, Phi=ON]: max|div B|=2.22e-10, max|curl E + dB/dtau|=4.75e-11 (|dB/dtau|=9.34e-02)
  Maxwell check [Constant drive, b_g=0.00, Phi=ON]: max|div B|=2.22e-10, max|curl E + dB/dtau|=6.94e-11 (|dB/dtau|=9.34e-02)
  Maxwell check [Constant drive, b_g=0.65, Phi=OFF]: max|div B|=2.22e-10, max|curl E + dB/dtau|=6.94e-11 (|dB/dtau|=9.34e-02)
  Maxwell check [Time-varying 2-Gauss, b_g=0.50  ]: max|div B|=1.11e-10, max|curl E + dB/dtau|=3.64e-11 (|dB/dtau|=6.97e-02)
  Verified: exact e+/e- charge-conjugation symmetry with exhaust potential Phi (<1e-14).

Theorem 2.1 Verification: Two-Branch Guide-Field Ejection with Maxwell-Consistent Exhaust E_y = v_x b_g sech^2(y/delta)
  [Exhaust speed v_x = 0.00]
    b_g=0.25 | branch=boundary    | lam0=75.96 deg | Pred=75.96 deg | Sim=75.82 deg (diff=-0.15 deg)
    b_g=0.50 | branch=boundary    | lam0=63.43 deg | Pred=63.43 deg | Sim=63.18 deg (diff=-0.25 deg)
    b_g=0.75 | branch=boundary    | lam0=53.13 deg | Pred=53.13 deg | Sim=52.84 deg (diff=-0.29 deg)
    b_g=1.00 | branch=boundary    | lam0=45.00 deg | Pred=45.00 deg | Sim=44.65 deg (diff=-0.35 deg)
    b_g=1.50 | branch=boundary    | lam0=33.69 deg | Pred=33.69 deg | Sim=33.40 deg (diff=-0.29 deg)
  [Exhaust speed v_x = 0.30]
    b_g=0.25 | branch=boundary    | lam0=75.96 deg | Pred=75.96 deg | Sim=75.89 deg (diff=-0.07 deg)
    b_g=0.50 | branch=boundary    | lam0=63.43 deg | Pred=63.43 deg | Sim=63.38 deg (diff=-0.06 deg)
    b_g=0.75 | branch=boundary    | lam0=53.13 deg | Pred=53.13 deg | Sim=53.12 deg (diff=-0.01 deg)
    b_g=1.00 | branch=boundary    | lam0=45.00 deg | Pred=45.00 deg | Sim=45.03 deg (diff=+0.03 deg)
    b_g=1.50 | branch=saddle-node | lam0=33.69 deg | Pred=33.77 deg | Sim=33.91 deg (diff=+0.14 deg)
  [Exhaust speed v_x = 0.70]
    b_g=0.25 | branch=saddle-node | lam0=75.96 deg | Pred=77.31 deg | Sim=78.17 deg (diff=+0.86 deg)
    b_g=0.50 | branch=saddle-node | lam0=63.43 deg | Pred=66.90 deg | Sim=67.71 deg (diff=+0.81 deg)
    b_g=0.75 | branch=saddle-node | lam0=53.13 deg | Pred=59.60 deg | Sim=60.27 deg (diff=+0.67 deg)
    b_g=1.00 | branch=saddle-node | lam0=45.00 deg | Pred=54.90 deg | Sim=55.34 deg (diff=+0.44 deg)
    b_g=1.50 | branch=saddle-node | lam0=33.69 deg | Pred=49.97 deg | Sim=50.14 deg (diff=+0.17 deg)

Theorem 2.2 Verification: 3D Drift-Kink Punch-Through K_kink = r_L(gamma) A_kink k_z^2 in Maxwell-Consistent Fields
  A/d=0.00 | g_kink_pred=   inf | g99= 3.17 | K(g99)= 0.00 | Ec99=326.9 MeV | f_>160=3.0919e-01
  A/d=0.05 | g_kink_pred=  6.68 | g99= 3.00 | K(g99)= 0.45 | Ec99=314.3 MeV | f_>160=2.8373e-01
  A/d=0.10 | g_kink_pred=  3.34 | g99= 2.70 | K(g99)= 0.81 | Ec99=266.1 MeV | f_>160=2.3539e-01
  A/d=0.20 | g_kink_pred=  1.67 | g99= 1.72 | K(g99)= 1.03 | Ec99=164.7 MeV | f_>160=1.6863e-01
  A/d=0.40 | g_kink_pred=  0.84 | g99= 0.99 | K(g99)= 1.18 | Ec99= 91.3 MeV | f_>160=7.4592e-02
  A/d=0.70 | g_kink_pred=  0.48 | g99= 0.57 | K(g99)= 1.20 | Ec99= 42.6 MeV | f_>160=8.9209e-04
  A/d=1.00 | g_kink_pred=  0.33 | g99= 0.43 | K(g99)= 1.30 | Ec99= 28.7 MeV | f_>160=4.1038e-04
  A/d=1.50 | g_kink_pred=  0.22 | g99= 0.41 | K(g99)= 1.82 | Ec99= 25.1 MeV | f_>160=3.0953e-04
  A/d=2.00 | g_kink_pred=  0.17 | g99= 0.39 | K(g99)= 2.36 | Ec99= 23.5 MeV | f_>160=1.7610e-04

Section 2.3: Exact Relativistic 2-Fluid RDKI Eigenvalues (ZH07 App. B), 1-Zone Tension vs PIC Cutoffs & Dense b_g Scan
  Exact 2-fluid RDKI eigenvalue benchmark (b_g=0, ZH07 App. B Chebyshev solver):
    ZH07/08 (beta_d=0.30, T=mc^2): tau_c*w_i = 0.1113 (k*d=0.50), 0.1465 (0.67), 0.1520 (0.70; ZH08 Fig.1: 0.153), 0.1946 (1.00; ZH07: 0.19)
    ZH08-UR (beta_d=0.30, T>>mc^2, k*d=0.67): tau_c*w_i = 0.1468 => alpha0_2F = 0.2192 (vs ZH07 Eq.25 small-beta_d: 0.2241)
    C14     (beta_d=0.60, T>>mc^2, k*d=0.67): tau_c*w_i = 0.1514 => alpha0_2F = 0.2259 (matches C14 2DYZ PIC 0.2216 to 1.9%; C14 3D0: 0.2418; vs broken ZH07 Eq.25: -0.1236!)
  1-zone Harris midplane magnetic-tension threshold b_{g,crit} = sqrt(h_half)*gamma_d*alpha0/sqrt(1-alpha0^2) at k_z*d=0.67:
    beta_d=0.30 (k*d=0.67): 0.333 (2F, T>>mc^2), 0.347 (2F, SJ T=mc^2), 0.341 (ZH07 Eq.25, T>>mc^2) [NOTE: long-wavelength k*d->0 limit was 0.466-0.487]
    beta_d=0.60 (k*d=0.67): 0.410 (2F, T>>mc^2), 0.402-0.441 (from C14 2DYZ/3D0 PIC alpha0)
  Published PIC stabilization inputs (explicitly distinguished from 1-zone tension estimates):
    ZH08 PIC/eigenmode (beta_d=0.30, T=mc^2): b_{g,crit} = 0.45-0.50 | C14 3D tearing-over-kink crossover: b_g ~ 0.50-0.55 | C14 2DYZ linear cutoff: b_g ~ 0.65-0.75

  === Dense b_g Scan Across All 4 RDKI Cutoffs & Flat Baselines (k_z*delta = 0.67, A_sat0/delta = 1.5) ===

  [Phi=ON] Flat baseline (A_kink=0, fixed C_B=2.0): peak b_g=0.00 | E_160=118.07 -> 1.98 (59.8x high-b_g drop)
    C1: 1-zone tension (beta_d=0.30, k*d=0.67; exact 2F/ZH07) | b_c=0.341 | peak b_g=0.35 | E_160=100.59 | f_>160=2.588e-01 | Ec99=246.9 MeV | >=50% win=[0.35,0.70] | vs0= 2763x | vs1.6=35.8x
    C2: 1-zone tension (beta_d=0.60, k*d=0.67; exact 2F C14) | b_c=0.410 | peak b_g=0.45 | E_160= 90.65 | f_>160=2.444e-01 | Ec99=249.9 MeV | >=50% win=[0.45,0.70] | vs0= 2490x | vs1.6=32.2x
    C3: PIC input (ZH08 cutoff / C14 3D tearing crossover)   | b_c=0.500 | peak b_g=0.50 | E_160= 83.26 | f_>160=2.329e-01 | Ec99=252.4 MeV | >=50% win=[0.50,0.70] | vs0= 2287x | vs1.6=29.6x
    C4: PIC input (C14 2DYZ complete linear RDKI cutoff)     | b_c=0.700 | peak b_g=0.70 | E_160= 53.55 | f_>160=1.723e-01 | Ec99=202.1 MeV | >=50% win=[0.70,0.80] | vs0= 1471x | vs1.6=19.0x

  [Phi=OFF] Flat baseline (A_kink=0, fixed C_B=2.0): peak b_g=0.10 | E_160=118.35 -> 8.25 (14.3x high-b_g drop)
    C1: 1-zone tension (beta_d=0.30, k*d=0.67; exact 2F/ZH07) | b_c=0.341 | peak b_g=0.35 | E_160=103.03 | f_>160=2.704e-01 | Ec99=276.3 MeV | >=50% win=[0.35,0.80] | vs0= 2830x | vs1.6= 8.7x
    C2: 1-zone tension (beta_d=0.60, k*d=0.67; exact 2F C14) | b_c=0.410 | peak b_g=0.45 | E_160= 99.59 | f_>160=2.689e-01 | Ec99=271.4 MeV | >=50% win=[0.45,0.80] | vs0= 2736x | vs1.6= 8.4x
    C3: PIC input (ZH08 cutoff / C14 3D tearing crossover)   | b_c=0.500 | peak b_g=0.50 | E_160= 94.21 | f_>160=2.624e-01 | Ec99=268.3 MeV | >=50% win=[0.50,1.00] | vs0= 2588x | vs1.6= 7.9x
    C4: PIC input (C14 2DYZ complete linear RDKI cutoff)     | b_c=0.700 | peak b_g=0.70 | E_160= 73.20 | f_>160=2.311e-01 | Ec99=240.5 MeV | >=50% win=[0.70,1.00] | vs0= 2011x | vs1.6= 6.2x
  Verified: fixed C_B=2.0 (no compression bump) gives identical peaks (b_g=0.35 for C1, b_g=0.45 for C2).

  Detailed Dense Scan Table (Maxwell Phi=ON, k_z*delta=0.67, A_sat0/delta=1.5):
   b_g |  C_B |   eta | Flat(C=2) |  C1(0.34) |  C2(0.41) |  C3(0.50) |  C4(0.70) | Ec99(C1)
  0.00 | 1.40 | 0.150 |    118.07 |      0.04 |      0.04 |      0.04 |      0.04 |   24.4MeV
  0.10 | 1.64 | 0.149 |    116.17 |      0.04 |      0.04 |      0.04 |      0.04 |   25.6MeV
  0.20 | 1.97 | 0.147 |    108.08 |      0.07 |      0.06 |      0.05 |      0.05 |   27.8MeV
  0.30 | 2.27 | 0.144 |    103.91 |      0.22 |      0.12 |      0.09 |      0.07 |   34.3MeV
  0.35 | 2.37 | 0.142 |     99.90 |    100.59 |      0.22 |      0.14 |      0.09 |  246.9MeV
  0.40 | 2.40 | 0.139 |     96.30 |     97.15 |      6.14 |      0.18 |      0.11 |  246.3MeV
  0.45 | 2.37 | 0.137 |     89.94 |     90.65 |     90.65 |      0.34 |      0.13 |  249.9MeV
  0.50 | 2.27 | 0.134 |     82.75 |     83.26 |     83.26 |     83.26 |      0.16 |  252.4MeV
  0.60 | 1.97 | 0.129 |     68.23 |     68.17 |     68.17 |     68.17 |      0.23 |  228.3MeV
  0.65 | 1.80 | 0.126 |     61.45 |     61.11 |     61.11 |     61.11 |      0.43 |  218.0MeV
  0.70 | 1.64 | 0.123 |     54.11 |     53.55 |     53.55 |     53.55 |     53.55 |  202.1MeV
  0.80 | 1.40 | 0.117 |     40.26 |     39.80 |     39.80 |     39.80 |     39.80 |  203.3MeV
  1.00 | 1.22 | 0.106 |     18.35 |     19.46 |     19.46 |     19.46 |     19.46 |  172.1MeV
  1.30 | 1.20 | 0.091 |      7.92 |      9.18 |      9.18 |      9.18 |      9.18 |  131.5MeV
  1.60 | 1.20 | 0.079 |      1.98 |      2.81 |      2.81 |      2.81 |      2.81 |  103.4MeV

  RDKI closure sensitivity at b_g=0 (vs C1 peak E_160(0.35)=100.59, C3 peak E_160(0.50)=83.26):
    A_sat0/delta=0.0: b_g=0 E_160=118.07, f_>160=2.824e-01 | E(0.35)/E(0)=   0.85x | E(0.50)/E(0)=   0.71x
    A_sat0/delta=0.5: b_g=0 E_160=  6.34, f_>160=1.799e-02 | E(0.35)/E(0)=  15.88x | E(0.50)/E(0)=  13.14x
    A_sat0/delta=1.0: b_g=0 E_160=  0.07, f_>160=2.727e-04 | E(0.35)/E(0)=1531.61x | E(0.50)/E(0)=1267.77x
    A_sat0/delta=1.5: b_g=0 E_160=  0.04, f_>160=1.765e-04 | E(0.35)/E(0)=2763.44x | E(0.50)/E(0)=2287.41x

================================================================================
SECTION 3 (PILLAR 3): MAXWELL-CONSISTENT RETARDED LIGHT CURVES & OVERLAP-DILUTION
================================================================================
Physical scale calibration (comoving B0' = 3.0 mG): R_rad = 9.881e+14 cm, T_rad = R_rad/c = 9.16 hr
  (Note: with bulk Doppler factor delta_D, observer timescales compress by 1/delta_D, e.g. T_rad/delta_D = 1.83 hr at delta_D=5.)

--- D1:  Steady drive (b_g=0.50, Phi=ON, no sway) [C14 BENCH] ---
  Global f_>160 = 7.7885e-02 | FWHM_4pi = 67.9 hr, t_d,4pi = 6.7 hr | Polar off-beam/L4pi = 0.272
  Retarded  top15: R_pk=55.2x, R_p99=42.9x, R_p95=15.1x | med FWHM=51.5 hr, med t_d=1.3 hr
  Unretarded top15: R_pk=38.6x, R_p99=27.4x | med FWHM=37.4 hr | Ret/Unret p99 boost = 1.57x
  Sky visibility  : P(>3 L4pi)=19.8%, P(>10 L4pi)=10.5%, P(>20 L4pi)=4.0%
  Flux-Ec slope   : alpha_obs(top15 med) = 1.91 (IQR 1.56-2.07) vs alpha_4pi = 2.73
  Mehlhaff+2020(E): 1MeV:Om50=23.8%,bf=4%,R=3.4x | 10MeV:Om50=23.0%,bf=0%,R=3.0x | 100MeV:Om50=10.5%,bf=50%,R=9.7x | 160MeV:Om50=7.5%,bf=59%,R=13.5x | 300MeV:Om50=4.0%,bf=74%,R=21.0x | 500MeV:Om50=2.5%,bf=83%,R=31.0x
  Time-resolved >160 MeV light curves [D1 Steady Drive, purely dynamical] (3-bin ~6h smoothed, norm to L_4pi,pk; peak obs phi=-2.9d, lam=-117.0d; 95th-pct phi=-8.6d, lam=-117.0d):
     t [hr] |   L_4pi | L_pk(ret) | L_pk(unr) | L_p95(ret) |  L_polar
       39.8 |   0.000 |      8.64 |      0.00 |       0.90 |    0.000
       60.9 |   0.001 |     11.34 |      0.00 |       0.50 |    0.000
       72.6 |   0.003 |     28.80 |      0.01 |       9.07 |    0.005
       74.9 |   0.004 |     39.15 |      0.01 |       5.25 |    0.007
       79.6 |   0.006 |     24.28 |      0.00 |       2.21 |    0.008
       89.0 |   0.017 |     24.27 |      0.01 |       4.39 |    0.018
      184.9 |   0.935 |      0.00 |     17.79 |       0.00 |    0.093
      210.6 |   0.618 |      0.00 |     11.00 |       0.00 |    0.086
      259.8 |   0.175 |      0.00 |      1.22 |       0.00 |    0.032

--- D1b: Steady drive (b_g=0.35, Phi=ON, no sway) [C1 PEAK] ---
  Global f_>160 = 9.8965e-02 | FWHM_4pi = 91.2 hr, t_d,4pi = 8.0 hr | Polar off-beam/L4pi = 0.136
  Retarded  top15: R_pk=58.2x, R_p99=41.3x, R_p95=15.1x | med FWHM=42.1 hr, med t_d=1.6 hr
  Unretarded top15: R_pk=42.2x, R_p99=30.0x | med FWHM=51.5 hr | Ret/Unret p99 boost = 1.38x
  Sky visibility  : P(>3 L4pi)=16.2%, P(>10 L4pi)=9.0%, P(>20 L4pi)=3.8%
  Flux-Ec slope   : alpha_obs(top15 med) = 1.56 (IQR 1.44-2.08) vs alpha_4pi = 2.43
  Mehlhaff+2020(E): 1MeV:Om50=30.2%,bf=0%,R=2.3x | 10MeV:Om50=25.0%,bf=9%,R=3.4x | 100MeV:Om50=9.0%,bf=62%,R=9.3x | 160MeV:Om50=6.8%,bf=70%,R=13.1x | 300MeV:Om50=4.0%,bf=80%,R=21.5x | 500MeV:Om50=2.2%,bf=86%,R=32.6x

--- D2:  Steady drive (b_g=0.50, Phi=OFF, no sway) [PHI SENS] ---
  Global f_>160 = 9.7602e-02 | FWHM_4pi = 84.2 hr, t_d,4pi = 7.2 hr | Polar off-beam/L4pi = 0.236
  Retarded  top15: R_pk=65.7x, R_p99=34.5x, R_p95=10.8x | med FWHM=53.8 hr, med t_d=1.7 hr
  Unretarded top15: R_pk=52.3x, R_p99=27.0x | med FWHM=51.5 hr | Ret/Unret p99 boost = 1.28x
  Sky visibility  : P(>3 L4pi)=15.0%, P(>10 L4pi)=6.5%, P(>20 L4pi)=3.0%
  Flux-Ec slope   : alpha_obs(top15 med) = 1.62 (IQR 1.44-1.90) vs alpha_4pi = 2.63
  Mehlhaff+2020(E): 1MeV:Om50=23.2%,bf=1%,R=3.2x | 10MeV:Om50=20.5%,bf=9%,R=3.7x | 100MeV:Om50=9.0%,bf=61%,R=10.7x | 160MeV:Om50=6.2%,bf=67%,R=15.0x | 300MeV:Om50=3.5%,bf=78%,R=23.8x | 500MeV:Om50=2.0%,bf=88%,R=34.6x

--- D3:  Steady RDKI (b_g=0.00, A/d=1.5, Phi=ON) [RDKI QUENCH] ---
  Global f_>160 = 1.4637e-04 | FWHM_4pi = 98.3 hr, t_d,4pi = 5.4 hr | Polar off-beam/L4pi = 1.467
  Retarded  top15: R_pk=16.9x, R_p99=14.4x, R_p95=8.7x | med FWHM=7.0 hr, med t_d=2.1 hr
  Unretarded top15: R_pk=11.9x, R_p99=10.5x | med FWHM=21.1 hr | Ret/Unret p99 boost = 1.37x
  Sky visibility  : P(>3 L4pi)=35.0%, P(>10 L4pi)=4.2%, P(>20 L4pi)=0.0%
  Flux-Ec slope   : alpha_obs(top15 med) = nan (IQR nan-nan) vs alpha_4pi = nan
  Mehlhaff+2020(E): 1MeV:Om50=42.0%,bf=0%,R=1.5x | 10MeV:Om50=40.5%,bf=0%,R=1.6x | 100MeV:Om50=30.8%,bf=0%,R=2.2x | 160MeV:Om50=25.0%,bf=2%,R=3.3x | 300MeV:Om50=14.2%,bf=30%,R=8.0x | 500MeV:Om50=3.0%,bf=66%,R=22.3x

--- A1:  Assumed 2-Gauss drive (b_g=0.50, Phi=ON, no sway) ---
  Global f_>160 = 2.1836e-02 | FWHM_4pi = 70.2 hr, t_d,4pi = 5.0 hr | Polar off-beam/L4pi = 0.514
  Retarded  top15: R_pk=86.5x, R_p99=45.9x, R_p95=14.9x | med FWHM=37.4 hr, med t_d=1.7 hr
  Unretarded top15: R_pk=56.0x, R_p99=26.6x | med FWHM=37.4 hr | Ret/Unret p99 boost = 1.73x
  Sky visibility  : P(>3 L4pi)=24.2%, P(>10 L4pi)=9.2%, P(>20 L4pi)=3.2%
  Flux-Ec slope   : alpha_obs(top15 med) = 2.03 (IQR 1.72-2.26) vs alpha_4pi = 4.10
  Mehlhaff+2020(E): 1MeV:Om50=15.5%,bf=35%,R=4.7x | 10MeV:Om50=15.0%,bf=33%,R=5.0x | 100MeV:Om50=11.5%,bf=42%,R=8.9x | 160MeV:Om50=7.8%,bf=54%,R=13.7x | 300MeV:Om50=3.8%,bf=75%,R=24.5x | 500MeV:Om50=2.5%,bf=87%,R=36.1x

--- A2:  Assumed 2-Gauss + 18deg sway (b_g=0.50, Phi=ON) ---
  Global f_>160 = 2.1836e-02 | FWHM_4pi = 70.2 hr, t_d,4pi = 5.0 hr | Polar off-beam/L4pi = 0.561
  Retarded  top15: R_pk=89.5x, R_p99=61.1x, R_p95=21.0x | med FWHM=9.4 hr, med t_d=1.6 hr
  Unretarded top15: R_pk=56.0x, R_p99=30.6x | med FWHM=23.4 hr | Ret/Unret p99 boost = 2.00x
  Sky visibility  : P(>3 L4pi)=27.8%, P(>10 L4pi)=10.8%, P(>20 L4pi)=5.2%
  Flux-Ec slope   : alpha_obs(top15 med) = 2.20 (IQR 1.68-2.74) vs alpha_4pi = 4.10
  Mehlhaff+2020(E): 1MeV:Om50=18.0%,bf=23%,R=3.9x | 10MeV:Om50=18.5%,bf=22%,R=3.9x | 100MeV:Om50=14.5%,bf=32%,R=6.8x | 160MeV:Om50=10.8%,bf=43%,R=9.8x | 300MeV:Om50=5.5%,bf=66%,R=18.1x | 500MeV:Om50=3.5%,bf=82%,R=27.8x

Theorem 3.2 Verification: Macroscopic Multi-Plasmoid Overlap-Dilution Theorem
Parameters: f_belt=4.0, f_kb,1=60.0, p_hit=Delta_Omega_1/Omega_belt=0.0667
Regime                             |  N_eff |  N_ov |  RMS_th |  RMS_MC |  R_p99 |  P(>10)
Fragmented uniform (N_seg=  1)     |    1.0 |  0.07 |   3.742 |   3.808 |  60.0x |   1.61%
Fragmented uniform (N_seg=  3)     |    3.0 |  0.20 |   2.160 |   2.169 |  40.0x |   4.63%
Fragmented uniform (N_seg= 10)     |   10.0 |  0.67 |   1.183 |   1.175 |  18.0x |   3.53%
Fragmented uniform (N_seg= 30)     |   30.0 |  2.00 |   0.683 |   0.685 |  12.0x |   0.34%
Fragmented uniform (N_seg=100)     |  100.0 |  6.67 |   0.374 |   0.372 |   7.8x |   0.01%
3D UV Plasmoids (b=2, L/d=1e4)     |   3.00 |  0.20 |   2.236 |   2.232 |  35.8x |   3.06%  [cond RMS: 1.798 vs 1.804]
3D UV Plasmoids (b=2, L/d=1e6)     |   3.00 |  0.20 |   2.236 |   2.230 |  35.7x |   3.02%  [cond RMS: 1.804 vs 1.802]
2D Burn-Cut (b=1, w_max/w_b=10)    |   5.89 |  0.39 |   1.596 |   1.604 |  26.9x |   3.57%  [cond RMS: 1.562 vs 1.564]

ALL ASSERTIONS PASSED SUCCESSFULLY! Total verification runtime: 132.85 s
```

## Sources

All 16 sources verified directly against arXiv:
1. Guo, Liu, Zenitani, & Hoshino (2024), *Magnetic Reconnection and Associated Particle Acceleration in High-energy Astrophysics*, SSRv, arXiv:2309.13382 (Sec. 1.1–1.2).
2. Cerutti, Werner, Uzdensky, & Begelman (2014), *Three-dimensional relativistic pair plasma reconnection with radiative feedback in the Crab Nebula*, ApJ 782:104, arXiv:1311.2605.
3. Chernoglazov, Hakobyan, & Philippov (2023), *High-Energy Radiation and Ion Acceleration in Three-dimensional Relativistic Magnetic Reconnection with Strong Synchrotron Cooling*, ApJ, arXiv:2305.02348 (Sec. VI).
4. Sironi, Uzdensky, & Giannios (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, ARA&A, arXiv:2506.02101 (Sec. 2.3, 5.2.2.1).
5. Uzdensky, Cerutti, & Begelman (2011), *Reconnection-Powered Linear Accelerator and Gamma-Ray Flares in the Crab Nebula*, ApJL 737:L40, arXiv:1105.0942.
6. Cerutti, Werner, Uzdensky, & Begelman (2013), *Simulations of particle acceleration beyond the classical synchrotron burnoff limit in magnetic reconnection: An explanation of the Crab flares*, ApJ 770:147, arXiv:1302.6247.
7. Zenitani & Hoshino (2005), *Three Dimensional Evolution of a Relativistic Current Sheet : Triggering of Magnetic Reconnection by the Guide Field*, PRL 95:095001, arXiv:astro-ph/0505493.
8. Zenitani & Hoshino (2007), *Particle Acceleration and Magnetic Dissipation in Relativistic Current Sheet of Pair Plasmas*, ApJ 670:702, arXiv:0708.1000 (Sec. 4.3, App. B).
9. Zenitani & Hoshino (2008), *The Role of the Guide Field in Relativistic Pair Plasma Reconnection*, ApJ 677:530, arXiv:0712.2016 (Sec. 2–3, 6).
10. Mehlhaff, Werner, Uzdensky, & Begelman (2020), *Kinetic Beaming in Radiative Relativistic Magnetic Reconnection: A Mechanism for Rapid Gamma-Ray Flares in Jets*, MNRAS 498:799, arXiv:2002.07243.
11. Schoeffler, Grismayer, Uzdensky, & Silva (2023), *High-energy synchrotron flares powered by strongly radiative relativistic magnetic reconnection: 2D and 3D PIC simulations*, MNRAS, arXiv:2303.16643 (Sec. 6.1).
12. Mora, Bacchini, Granier, & Grošelj (2026), *Rapid Variability of Radiative Signatures from Driven Relativistic Reconnection*, arXiv:2610.28034.
13. Hadasch & Khangulyan (2026), *Extreme Transients in Gamma Rays*, NewAR 102:101749, arXiv:2605.31089.
14. Buehler et al. (2012), *Gamma-ray Activity in the Crab Nebula: The Exceptional Flare of April 2011*, ApJ 749:26, arXiv:1112.1979.
15. Mayer et al. (2013), *Rapid Gamma-ray flux variability during the 2013 March Crab Nebula flare*, ApJL 775:L37, arXiv:1308.6698.
16. Arakawa, Hayashida, Khangulyan, & Uchiyama (2020), *Detection of Small Flares from the Crab Nebula with Fermi-LAT*, ApJ 897:33, arXiv:2005.07958.

## Comparison with known results

1. **Direct comparison with earlier Physics Commons submission #10602:**
   - **Macroscopic observability bounds:** Earlier submission `#10602` computed single-point unbeamed causal bounds ($t_{\rm var}=8\text{ hr}, L_{\rm iso}=2\times 10^{36}\text{ erg s}^{-1}, E_{\rm peak}=380\text{ MeV}$), obtaining $B_{\rm Hillas} \ge 18.61\text{ mG}$ and $B_{\rm Poynt} \ge 74.99\text{ mG}\,\eta_{>160}^{-1/2}$. Our `verify.py` reproduces that benchmark ($18.59\text{ mG}$ with $x_p=1.328195$ and $74.99\text{ mG}\,\eta_{>160}^{-1/2}$) and extends it across the multi-flare Fermi-LAT catalog (Buehler et al.'s April 2011 peak raises the binding unbeamed Poynting bound to $99.20\text{ mG}\,\eta_{>160}^{-1/2} = 443.6\text{ mG}$ at $5\%$ efficiency), proves via 2D retarded-time light-travel convolution why extended stationary sheets cannot power 8 hr peaks, establishes the strict causal feasibility island requiring bulk Doppler boosting $\delta_D = 4\text{--}6$ at $B_0' = 3\text{--}5\text{ mG}$ (or $B_0' \ge 63\text{ mG}$ stationary), and derives the $(B_0', L_{\rm sheet}')$-invariant Universal 3D Hot-Magnetization Pinch Theorem ($\sigma_h \ge 278.3\text{--}379.3$ at the ruled-out $\delta_D=1, \zeta_{\rm up}=10$ limit, dropping to $\sigma_h \ge 1.89\text{--}3.48$ at $\delta_D=4\text{--}6, \zeta_{\rm up}=1$).
   - **3D Maxwell-consistent dynamics vs `#10602`'s finite-box 2D PIC:** `#10602` ran finite-box 2D3V PIC at $\sigma_h=25, L_x/d_{e,\rm rel}\le 112$ without 3D RDKI. Our Pillars 2–3 operate directly at true Crab burnoff scales ($\gamma_{\rm rad,0} = 1.74\times 10^9$ at $3\text{ mG}$) using strictly Maxwell-consistent 3D time-dependent potentials, solve Zenitani & Hoshino's exact 2-fluid RDKI eigenvalue problem at $b_g = 0$, map how the conditional super-burnoff window ($b_g \approx 0.35\text{--}0.75$) tracks $b_{g,\rm crit}^+$ across both 1-zone tension ($0.34, 0.41$) and PIC-calibrated ($0.50, 0.70$) cutoffs, separate steady-drive retarded light curves from assumed drive profiles, and prove scale-invariant survival of monster-plasmoid kinetic beaming via Theorem 3.2.

2. **Comparison with published 3D radiative PIC and analytical studies:**
   - **Cerutti et al. (2013, `1302.6247`; 2014, `1311.2605`) and Zenitani & Hoshino (2005/2007/2008):** Cerutti et al. (2014) found 3D $b_g=0$ RDKI destroys $>160\text{ MeV}$ acceleration while $b_g=0.5$ restores it with a radiation hotspot at $\lambda = -63.6^\circ$ and unretarded variability. Our Theorem 2.1 proves why the boundary-exit angle remains $\arctan(1/0.5) = 63.43^\circ$ with Maxwell-consistent exhaust $\tilde{E}_y$ (while predicting an interior saddle-node shift and finite exit pitch angle at high $v_x$ and $b_g \gtrsim 1$); our exact 2-fluid Chebyshev eigenvalue solver reproduces ZH07 Fig. 20 / ZH08 Fig. 1 and matches Cerutti et al.'s $\beta_d = 0.60, k_z\delta = 0.67$ 2DYZ PIC growth rate to $1.9\%$ ($\alpha_0 = 0.2259$ vs $0.2216$); our dense guide-field scan reconciles Schoeffler et al.'s (2023) $b_g \approx 0.4$ optimum (`C1`/`C2` peaks at $0.35\text{--}0.45$) with Cerutti et al.'s (2014) $b_g = 0.5$ (`C3` peak at $0.50$) within a unified $b_g \approx 0.35\text{--}0.75$ window; and Pillar 3 restores light-travel retardation under steady drive ($1.28\text{--}1.57\times$ peak boost across $b_g = 0.35\text{--}0.50$).
   - **Chernoglazov, Hakobyan & Philippov (2023, `2305.02348`):** Found pairs in 3D $b_g=0$ strong cooling cap at $\gamma_{\max}\sim\sigma_c$ and concluded Crab $>160\text{ MeV}$ flares need $\sigma_h \gtrsim 1000\,(\gamma_{\rm syn}/10^9)(\langle\gamma\rangle/10^7)^{-1}$. Our Theorem 2.2 identifies RDKI curvature punch-through ($\gamma_{\rm kink} \sim (1\text{--}2)\sigma_c$ when $A_{\rm kink}\sim\delta\sim r_L(\sigma_c)$) as the orbit mechanism behind that $b_g=0$ cap, and Theorem 1.4 shows that the bulk Doppler boosting $\delta_D = 4\text{--}6$ forced by Pillar 1 causality reduces the required $\sigma_h$ down to $1.9\text{--}3.5$ (driven) or $19\text{--}35$ (steady).
   - **Mehlhaff et al. (2020, `2002.07243`), Schoeffler et al. (2023, `2303.16643`), Mora et al. (2026, `2610.28034`), and Guo et al. (2024, `2309.13382` Sec. 1.1):** Pillar 3 extends Mehlhaff et al.'s $\Omega_{50}(E)$ and $bf(E)$ metrics to strictly Maxwell-consistent 3D retarded $>160\text{ MeV}$ synchrotron emission (confirming $\Omega_{50}/4\pi$ shrinks $9.5\text{--}13.7\times$ from $1$ to $500\text{ MeV}$ under steady drive at $b_g = 0.35\text{--}0.50$), separates intrinsic dynamical features from assumed Mora-like drive profiles, and answers Guo et al. (2024 Sec. 1.1) by proving via Theorem 3.2 that kinetic beaming survives to $L/\delta \to \infty$ through UV-dominated monster plasmoids ($N_{\rm eff} = 3 N_{\rm top}$) when RDKI is stabilized, while Pillar 1 proves that kinetic beaming alone cannot overcome the causal Poynting deficit at $B_0' = 3\text{--}5\text{ mG}$ without bulk relativistic Doppler boosting $\delta_D \approx 4\text{--}6$.
