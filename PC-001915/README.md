# PC-1915: Current- and temperature-driven material migration at thermoelectric generator contacts

## Result

We establish a unified theoretical and computational framework that separates and quantifies electromigration (EM) and thermomigration (TM) driving forces, interfacial reaction-diffusion degradation, and multi-constraint contact design across both major classes of thermoelectric generator (TEG) contacts: **Class I superionic mixed ionic-electronic conductors (MIECs)** ($\text{Cu}_{2-\delta}\text{S}$, $\text{Cu}_2\text{Se}$, $\text{Cu}_2\text{Se}/\text{SnSe}$) and **Class II interfacial-reaction-layer (IRL) / diffusion-barrier joints** ($\text{CoSb}_3$/Nb–Zr, half-Heusler $\text{ZrNiSn}$–$\text{ZrCoSb}$/Cr–AgCu, $\text{Bi}_2\text{Te}_3$/Ti–Ni, and $\text{Mg}_3(\text{Sb},\text{Bi})_2$/Ti). All quantitative models are anchored directly to experimental datasets from eight opened peer-reviewed papers (2012–2025) and verified in `verify.py`.

Our five main results are:

1. **Variable-Conductivity Wagner–Yokota Theorem & Universal $2RT/F$ Ceiling (Class I isothermal limit):** Solving the self-consistent isothermal Wagner–Yokota differential equation with composition-dependent hole conductivity $\sigma_e(\delta(x))$ and mass conservation $\frac{1}{L}\int_0^L \delta(x)\,dx = \delta_0$ proves that the measured critical current-length voltage $V_{\rm nom} \equiv J_c L / \sigma_e(\delta_0)$ satisfies a universal upper bound
   $$V_{\rm nom}(\delta_0, T) < \frac{2RT}{F} \quad (= 0.12926\text{ V at } 750\text{ K}),$$
   unlike the constant-$\sigma_e$ linear-profile formula of Qiu et al. (2018) Eq. (7), which diverges logarithmically with $\delta_0$. Against Qiu et al. (2018) Supplementary Table 1 ($\text{Cu}_{2-\delta}\text{S}$, $750\text{ K}$), this closed-form solution reduces the root-mean-square error from **$11.70\text{ mV}$ to $4.59\text{ mV}$ (60.8% reduction)**—matching the $\pm 3\text{–}5\text{ mV}$ measurement uncertainty—while recovering the Cu-rich critical stoichiometry $\delta_c = -0.00896$ directly matching the EPMA-measured $\text{Cu}_{2.009}\text{S}$ ($\delta = -0.009$) phase boundary (with $K_e = 4.14\times 10^{-4}$, $\Delta G_e = 0.503\text{ eV}$) and eliminating the unphysical phenomenological $\delta_c = -0.03$.

2. **Non-Isothermal Terminal-Voltage Identity, p/n Load-Point Duality, and Operating-Point EM/TM Decomposition (Class I):** For any non-isothermal MIEC leg with cation $M^{z_i+}$ ($z_i > 0$) and ion-blocking electrodes, regardless of nonlinear $\sigma_e(T)$, $S_e(T)$, $\kappa(T)$, Joule heating, or Thomson heating, the steady-state neutral-atom chemical potential difference obeys the thermodynamic identity
   $$\frac{\mu_M(\text{cold}) - \mu_M(\text{hot})}{z_i F} = \int_{T_c}^{T_h} S_i(T)\,dT - V_{\rm cold-hot} = \underbrace{\int_{T_c}^{T_h} \big(S_i(T) - S_e(T)\big)\,dT}_{V_{\rm TM}\text{ (open circuit)}} + \underbrace{\operatorname{sgn}(S_e)\int_0^L \frac{|J|}{\sigma_e(x)}\,dx}_{V_{\rm EM}\text{ (load current)}}.$$
   Under passive load ratio $m = R_{\rm load}/R_{\rm leg}$, this produces a sharp **p-type / n-type Load-Point Duality**:
   - In **p-type MIEC TEGs** ($S_e > 0$, e.g., $\text{Cu}_{2-\delta}\text{S}$, $\text{Cu}_2\text{Se}$), EM and TM **cooperate**; open circuit ($m \to \infty$) is safest and short circuit ($m = 0$) is most destructive. Solving the coupled nonlinear BVP for $\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$ ($L = 4\text{ mm}$, $T_h = 973\text{ K}$, $T_c = 400\text{ K}$, anchored to Ying et al. 2025 Fig. 2 & Qiu et al. 2018 SI Fig. 4) yields **22.5% EM ($33.25\text{ mV}$) and 77.5% TM ($114.60\text{ mV}$)** at maximum efficiency ($J = 65.81\text{ A cm}^{-2}$, $\mathcal{M}_1 = 1.666 > 1$, unstable unsegmented), rising to $\mathcal{M}_1 = 2.480$ at short circuit ($157.0\text{ A cm}^{-2}$). By contrast, at Ying et al. (2025) Fig. 6's testing regime ($T_h = 498\text{ K}$, $T_c = 298\text{ K}$, $J = 25\text{ A cm}^{-2}$), the superionic $\beta$-zone spans only $98\text{ K}$ and $\mathcal{M}_1 = 0.395 < 1$, quantitatively explaining observed stability at $498\text{ K}$ while predicting that full-temperature operation at peak $ZT$ ($973\text{ K}$) requires ion-blocking segmentation unless interfacial trapping lowers $S^*$ or elevates $\Delta\mu_{\rm Cu}^{\rm crit}$ by $>1.7\times$.
   - In **n-type cation-conducting MIEC TEGs** ($S_e < 0$, $z_i > 0$), EM **opposes** TM; open circuit ($m \to \infty$) is the most destructive state (the Seebeck field adds $+|S_e|\Delta T$ to $S_i\Delta T$) while short circuit ($m = 0$) is safest.

3. **Cold-End Bottleneck Theorem, Optimal Non-Uniform Ion-Blocking Segmentation, and Contact-Resistivity Ceiling $\rho_{c,\max}$ (Class I design):** In a series-connected segmented non-isothermal MIEC leg, equal-length segmentation fails prematurely at the coldest superionic segment where $V_{\rm iso}(T) \propto T$ is smallest. Equalizing the migration safety index $\mathcal{M}_k = \mathcal{M}^*$ across all $n$ segments via non-uniform barrier placement $0 = x_0^* < x_1^* < \dots < x_n^* = L$ (shorter segments toward the cold superionic transition) cuts the minimum barrier count $n_{\min}$:
   - For operating $\text{Cu}_{1.97}\text{S}$ ($750 \to 350\text{ K}$, $L = 6\text{ mm}$, $J = 5.90\text{ A cm}^{-2}$): uniform $n = 2$ fails ($\mathcal{M}_{\max} = 1.074$), whereas optimal non-uniform $n = 2$ ($3.623\text{ mm}$ hot + $2.377\text{ mm}$ cold) passes ($\mathcal{M}^* = 0.896$), halving internal blocking barriers.
   - For short-circuit-safe $\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$ ($973 \to 400\text{ K}$, $L = 4\text{ mm}$): optimal non-uniform placement reduces $n_{\min}$ from **$4$ (uniform) to $3$ ($1.827, 1.248, 0.925\text{ mm}$)**, relaxing the maximum allowable contact resistivity per interface for $\le 5\%$ efficiency loss from $\rho_{c,\max} = 5.10\ \mu\Omega\cdot\text{cm}^2$ to **$6.87\ \mu\Omega\cdot\text{cm}^2$ ($+34.7\%$)** (and $10.40\ \mu\Omega\cdot\text{cm}^2$ for $n = 2$ max-efficiency operation).

4. **Electro-Thermo-Chemical Deal–Grove (ETC-DG) Kinetics & Interface Thermal-Runaway Theorem (Class II):** Generalizing the isothermal Deal–Grove model of Chu et al. (2020) to simultaneous EM+TM drift across a growing IRL gives the closed-form drift-diffusion-reaction ODE
   $$\frac{dx}{dt} = \frac{1 - \gamma e^{-\mathrm{Pe}}}{1 - \gamma}\left[\frac{e^{-\mathrm{Pe}}}{k_0(T_{\rm int})} + \frac{1 - e^{-\mathrm{Pe}}}{\mathrm{Pe}}\frac{x}{k_1(T_{\rm int})}\right]^{-1}, \qquad \mathrm{Pe}(x) = \frac{x}{k_B T_{\rm int}}\left(e Z^*_{\rm IRL}\rho_{\rm IRL} J_{\rm dir} - \frac{Q^*_{\rm IRL}}{T_{\rm int}}\nabla T_{\rm IRL}\right),$$
   coupled to local interfacial Joule/thermal-impedance heating $T_{\rm int}(x) = T_0 + r_{\rm th,par} J^2 (R_C + \rho_{\rm eff} x)$. This yields two analytical laws:
   - **Direct Péclet regime:** Forward cooperative drift ($\mathrm{Pe} \gg 1$) converts parabolic self-limiting growth into linear runaway ($dx/dt \to \frac{k_1}{1-\gamma}\frac{F_d}{k_B T}$), while opposing drift ($\mathrm{Pe} < 0$) produces Blech–Wagner thermodynamic stall at $x_{\rm stall} = |\Delta G_r|/|F_d|$.
   - **Indirect Electro-Thermal Runaway Theorem:** Linearizing the Arrhenius exponent yields a closed-form finite blow-up time $t_{\rm run} = \frac{1 + \lambda_{\rm FB} x_0}{k_1(T_{\rm int,0})\lambda_{\rm FB}^2}$ and critical current density $J_{\rm run}(\tau) = \left[\frac{R T_0^2}{E_1 r_{\rm th,par} \rho_{\rm eff}\sqrt{k_1(T_0)\tau}}\right]^{1/2}$. Anchored to Chu et al. (2020) at $873\text{ K}$, direct EM/TM drift is a $<2\text{–}5\%$ perturbation in defect-free bulk TEGs ($J = 50\text{ A cm}^{-2}$), whereas local current crowding ($500\text{ A cm}^{-2}$) drives $\text{Zr}/\text{CoSb}_3$ into $2.3\times$ accelerated growth ($111.6 \to 258.2\ \mu\text{m}$ in 100 d; $J_{\rm run}(100\text{ d}) = 544.4\text{ A cm}^{-2}$, $J_{\rm run}(1000\text{ d}) = 306.1\text{ A cm}^{-2}$), and micro-TEG flux ($3000\text{ A cm}^{-2}$) triggers thermal runaway in $\text{Zr}/\text{CoSb}_3$ while $\text{Nb}/\text{CoSb}_3$ remains bounded ($18.86\ \mu\text{m}$; $J_{\rm run}(100\text{ d}) = 1296.3\text{ A cm}^{-2}$).

5. **Unified Four-Constraint $(\mathcal{M}, \mathcal{E}, \mathcal{C}, \mathcal{S})$ Contact-Design Inequalities:** Combining migration stability ($\mathcal{M} \le 1$), efficiency penalty ($\Delta\eta/\eta \le 5\%$), chemical/kinetic passivity (including porous-barrier reaction-percolation limits contrasting Sun et al. 2023 vs Fu et al. 2024), and Hutchinson–Suo elastic-plastic/sliding fracture driving force $G_{\rm ss} = \frac{(1-\nu_b^2)t_b}{2 E_b}\min(\sigma_b^{\rm el}, \sigma_{y,b}^{\rm eff})^2 \le \Gamma_c$ (whose harmonic compliance reproduces Sun et al. 2023's 3D ABAQUS FEM within 11.1% and shows 673Ti particle sliding cuts $G_{\rm ss}$ by $169\times$ from $57.4$ to $0.34\text{ J m}^{-2}$, while thin $25\text{–}30\ \mu\text{m}$ Nb, Cr, and Ti foils keep $G_{\rm ss} = 2.6\text{–}4.6\text{ J m}^{-2}$) quantitatively classifies 14 published and predicted TEG contact architectures.

## Claim

partial result

## Which open part

PC-1915 asks (i) for the separate and combined contributions of electromigration and thermomigration to material redistribution and contact degradation under TEG operating conditions, and (ii) for the remaining open question: *"Which contact designs suppress that redistribution while keeping electrical resistance low and the joint chemically and mechanically stable?"*

This submission provides a unified analytical and computational framework answering both questions across Class I (superionic MIEC) and Class II (reaction-diffusion barrier) TEG contacts, anchored to published experimental parameters and verified numerically. It is classified as a **partial result** (rather than a full solution) because: (a) experimental synthesis and high-temperature ($973\text{ K}$) module validation of the predicted optimal non-uniformly segmented $\text{Cu}_2\text{Se}/\text{SnSe}$ contact architecture remain to be performed; (b) experimental measurements of effective charge $Z^*_{\rm IRL}$ and heat of transport $Q^*_{\rm IRL}$ inside specific thermoelectric intermetallics ($\text{NbSb}_2, \text{ZrSb}_2, \text{TiTe}_2, \text{MgTiSb}$) are not yet available in the opened literature (our ETC-DG bulk-TEG runaway results depend only on measured Deal–Grove $k_0, k_1, E_1, \rho_{\rm eff}$, while direct-drift micro-TEG curves use representative metallic/IMC values $|Z^*|=10, |Q^*|=0.5\text{ eV}$); and (c) $S^*(T)$ of $\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$ above $700\text{ K}$ has not yet been directly measured.

## Derivation

### 1. Variable-Conductivity Wagner–Yokota Theorem for Isothermal MIECs

In a p-type copper chalcogenide MIEC $\text{Cu}_{2-\delta}X$ ($X = \text{S}, \text{Se}$) with ion-blocking electrodes ($J_{\rm Cu^+} = 0$) at uniform temperature $T$, local electronic-ionic equilibrium $\mu_{\rm Cu} = \tilde{\mu}_{\rm Cu^+} + \tilde{\mu}_{e^-}$ and Wagner linear transport give
$$\frac{d\mu_{\rm Cu}}{dx} = F\frac{J}{\sigma_e(x)}, \qquad x \in [0, L],$$
where $x = 0$ is the anode and $x = L$ is the cathode (Qiu et al. 2018, SI Note 1 Eq. 9 at $\nabla T = 0$). Under the Yokota–Korte ideal defect equilibrium $x_p - x_n = \delta$, $x_p x_n = K_e(T) = \exp(-\Delta G_e / RT)$, defining the dimensionless reduced chemical potential $u(x) \equiv -(\mu_{\rm Cu}(x) - \mu_{\rm Cu}^{\rm ref}(T))/(RT)$ yields
$$x_p(u) = \sqrt{K_e}\,e^u, \qquad x_n(u) = \sqrt{K_e}\,e^{-u}, \qquad \delta(u) = 2\sqrt{K_e}\sinh u.$$
Unlike Qiu et al. (2018), which held $\sigma_e$ spatially constant and assumed linear $\delta(x)$, the local hole concentration varies strongly across $[0, L]$ (by $>200\times$ across $\delta \in [0, 0.10]$ in Qiu et al. SI Table 1). Writing $\sigma_e(u) = \sigma_i(e^u + b\,e^{-u})$ with $b = \mu_n/\mu_p \ge 0$, the steady-state ODE separates directly:
$$\sigma_e(u)\,du = -\frac{F J}{RT}\,dx.$$
Integrating from anode ($x = 0, u = u_a$) to cathode ($x = L, u = u_c = \operatorname{arsinh}(\delta_c/(2\sqrt{K_e}))$) at the onset of cathodic Cu deposition gives
$$\frac{F J_c L}{RT} = \int_{u_c}^{u_a} \sigma_e(u)\,du = \sigma_i\Big[(e^{u_a} - e^{u_c}) - b(e^{-u_a} - e^{-u_c})\Big].$$
Conserving total Cu inside the closed ion-blocking segment, $\frac{1}{L}\int_0^L \delta(x)\,dx = \delta_0$, yields the exact implicit equation for $u_a$:
$$\sqrt{K_e}\left[\frac{e^{2u_a} - e^{2u_c}}{2} + (b - 1)(u_a - u_c) + \frac{b}{2}(e^{-2u_a} - e^{-2u_c})\right] = \delta_0\Big[(e^{u_a} - e^{u_c}) - b(e^{-u_a} - e^{-u_c})\Big].$$
Crucially, two distinct voltages emerge:
1. The **true polarized voltage** across the specimen, $V_{\rm true} = \int_0^L \frac{J_c}{\sigma_e(x)}\,dx = \frac{RT}{F}(u_a - u_c)$, which exceeds $J_c L/\sigma_e(\delta_0)$ because hole depletion near the Cu-rich cathode raises local resistivity.
2. The **nominal critical voltage** $V_{\rm nom} \equiv \frac{J_c L}{\sigma_e(\delta_0)}$ computed from the initial conductivity $\sigma_e(\delta_0)$ (the experimental quantity plotted in Qiu et al. 2018 Fig. 2d & Methods p. 7):
   $$V_{\rm nom}(\delta_0, T) = \frac{RT}{F}\,\frac{(e^{u_a} - e^{u_c}) - b(e^{-u_a} - e^{-u_c})}{e^{u_0} + b\,e^{-u_0}}, \qquad u_0 = \operatorname{arsinh}\!\left(\frac{\delta_0}{2\sqrt{K_e}}\right).$$

**Proof of the Universal $2RT/F$ Ceiling:** For dominant hole conduction ($b = 0$) and $\delta_0 \gg \sqrt{K_e}$, $e^{u_0} \approx \delta_0/\sqrt{K_e}$ and mass conservation simplifies to $\frac{1}{2}(e^{u_a} + e^{u_c}) = \frac{\delta_0}{\sqrt{K_e}} + \frac{u_a - u_c}{e^{u_a} - e^{u_c}} \to \frac{\delta_0}{\sqrt{K_e}}$ (meaning $x_p(x)$ becomes linear in $x$ because $\sigma_e \propto x_p$ cancels $1/x_p$ in $d\mu_{\rm Cu}/dx$!). Hence $e^{u_a} - e^{u_c} < 2\frac{\delta_0}{\sqrt{K_e}} - 2 e^{u_c}$, giving
$$V_{\rm nom}(\delta_0, T) = \frac{RT}{F}\frac{e^{u_a} - e^{u_c}}{e^{u_0}} < \frac{2RT}{F}\left(1 - \frac{x_p(\delta_c)}{\delta_0}\right) < \frac{2RT}{F}.$$
At $T = 750\text{ K}$, $2RT/F = 0.12926\text{ V}$, directly explaining the experimental saturation $V_c \le 0.11\text{–}0.12\text{ V}$ across all $\text{Cu}_{2-\delta}\text{S}$, $\text{Cu}_2\text{Se}$, and $\text{Cu}_{1.90}\text{Fe}_x\text{S}$ alloys (Qiu et al. 2018 Fig. 2b; Mao et al. 2020 Fig. 3a) and the linear-$T$ scaling $V_{\rm iso}(T) = 0.750\,(2RT/F)$ of $\text{Cu}_2\text{Se}$ in Qiu et al. (2018) SI Fig. 4.

---

### 2. Non-Isothermal Terminal-Voltage Identity, Load-Point Duality, and Coupled Nonlinear BVP

Consider a 1D TE leg $x \in [0, L]$ with $T(0) = T_h > T(L) = T_c$ ($dT/dx < 0$) and conventional current density $J$ in $+x$. Using electron electrochemical potential $\tilde{\mu}_{e^-}$ ($z_{e^-} = -1$) and standard Seebeck coefficient $S_e$ ($>0$ for p-type, $<0$ for n-type):
$$J = \sigma_e(T)\left[\frac{1}{F}\frac{d\tilde{\mu}_{e^-}}{dx} - S_e(T)\frac{dT}{dx}\right] \implies \frac{1}{F}\frac{d\tilde{\mu}_{e^-}}{dx} = \frac{J}{\sigma_e(T)} + S_e(T)\frac{dT}{dx}.$$
For mobile cations $M^{z_i+}$ ($z_i > 0$) with ion-blocking interfaces ($J_i = 0$) and ionic partial thermopower $S_i(T) = (\mathcal{S}_i + Q_i^*/T)/(z_i F)$:
$$\frac{1}{z_i F}\frac{d\tilde{\mu}_{M^{z_i+}}}{dx} = -S_i(T)\frac{dT}{dx}.$$
Combining via $\mu_M = \tilde{\mu}_{M^{z_i+}} + z_i \tilde{\mu}_{e^-}$ and integrating across $[0, L]$ gives two equivalent exact identities:
$$\frac{\mu_M(L) - \mu_M(0)}{z_i F} = \int_{T_c}^{T_h} S_i(T)\,dT - V_{\rm cold-hot} = \int_{T_c}^{T_h} \underbrace{\big(S_i(T) - S_e(T)\big)}_{S^*(T)}\,dT + \int_0^L \frac{J}{\sigma_e(x)}\,dx,$$
where $V_{\rm cold-hot} = -\frac{1}{F}[\tilde{\mu}_{e^-}(L) - \tilde{\mu}_{e^-}(0)]$ is the external terminal voltage (cold lead minus hot lead). Under a passive load $R_{\rm load} = m R_{\rm leg}$ ($m \ge 0$):
- **p-type TEG ($S_e > 0, J > 0$):** $V_{\rm cold-hot} = +\frac{m}{1+m}V_{\rm OC}$ and $\int_0^L \frac{J}{\sigma_e}\,dx = +\frac{1}{1+m}V_{\rm OC}$, giving
  $$\frac{\mu_M(L) - \mu_M(0)}{z_i F} = \int_{T_c}^{T_h} \left[S_i(T) - \frac{m}{1+m}S_e(T)\right] dT = V_{\rm TM} + V_{\rm EM}.$$
  EM and TM **cooperate**; migration drive rises monotonically as $m$ decreases from open circuit ($m \to \infty$) to short circuit ($m = 0$).
- **n-type cation-conducting TEG ($S_e < 0, J < 0$):** $V_{\rm cold-hot} = -\frac{m}{1+m}|V_{\rm OC}|$ and $\int_0^L \frac{J}{\sigma_e}\,dx = -\frac{1}{1+m}|V_{\rm OC}|$, giving
  $$\frac{\mu_M(L) - \mu_M(0)}{z_i F} = \int_{T_c}^{T_h} \left[S_i(T) + \frac{m}{1+m}|S_e(T)|\right] dT = V_{\rm TM} - |V_{\rm EM}|.$$
  EM **opposes** TM; open circuit ($m \to \infty$) maximizes migration stress while short circuit ($m = 0$) minimizes it.

**Coupled Nonlinear Thermal-Transport BVP:** The local temperature profile $T(x)$ and conductive heat flux $q_{\rm cond}(x) = -\kappa(T)\,dT/dx$ satisfy
$$\frac{dT}{dx} = -\frac{q_{\rm cond}}{\kappa(T)}, \qquad \frac{dq_{\rm cond}}{dx} = \frac{J^2}{\sigma_e(T)} - T\frac{dS_e}{dT}J\frac{dT}{dx}, \qquad T(0) = T_h,\; T(L) = T_c,$$
with hot-side heat input $q_h = q_{\rm cond}(0) + S_e(T_h)T_h J$ (Peltier absorption) and electrical output power density $P_{\rm out} = J(V_{\rm OC} - \int_0^L \frac{J}{\sigma_e}\,dx - 2 n \rho_c J)$ for an $n$-segment leg (2 end contacts + $2(n-1)$ internal blocking interfaces = $2n$ interfaces). Note that in oxidizing environments (air), surface formation of $\text{Cu}_2\text{O}$ via $2\text{Cu} + \frac{1}{2}\text{O}_2 \rightleftharpoons \text{Cu}_2\text{O}$ pins the exposed surface chemical potential at $\mu_{\rm Cu}^{\rm surf}(T, p_{\rm O_2}) = \mu_{\rm Cu}^\circ(T) + \frac{1}{2}\Delta G_f^\circ(\text{Cu}_2\text{O}, T) - \frac{RT}{4}\ln(p_{\rm O_2}/p^\circ) < \mu_{\rm Cu}^\circ$, creating a radial chemical sink that depletes Cu even below the vacuum axial threshold $V_c$ and necessitates oxygen-impermeable encapsulation alongside axial barriers.

---

### 3. Cold-End Bottleneck Theorem, Equal-Margin Non-Uniform Segmentation, and Contact-Resistivity Ceiling

Let $x_{\rm sup} \le L$ denote the superionic phase boundary $T(x_{\rm sup}) = T_{\rm tr}$ ($350\text{ K}$ for $\text{Cu}_{1.97}\text{S}$, $400\text{ K}$ for $\text{Cu}_2\text{Se}$). Partitioning $[0, x_{\rm sup}]$ into $n$ ion-blocking segments $[x_{k-1}, x_k]$ ($k = 1, \dots, n$), each segment experiences the cumulative chemical-potential drive
$$\Delta V_k = \int_{x_{k-1}}^{x_k} \left[\frac{J}{\sigma_e(T(x))} + S^*(T(x))\left(-\frac{dT}{dx}\right)\right] dx$$
against its temperature-dependent critical budget $V_{{\rm iso},k} = V_{\rm iso}(\bar{T}_k)$ ($\bar{T}_k = \frac{1}{2}[T(x_{k-1}) + T(x_k)]$, anchored to $V_{\rm iso}(T) = \alpha_V T$ with $\alpha_V = 120.0\ \mu\text{V K}^{-1}$ for $\text{Cu}_{1.97}\text{S}$ and $129.26\ \mu\text{V K}^{-1}$ for $\text{Cu}_2\text{Se}$). Because every segment carries the same series current $J$, the leg is stable if and only if
$$\mathcal{M}_{\rm leg} \equiv \max_{k=1,\dots,n} \mathcal{M}_k \le 1, \qquad \mathcal{M}_k \equiv \frac{\Delta V_k}{V_{{\rm iso},k}}.$$

**Minimax Optimality (Equal-Margin Theorem):** Since $\Delta V_k(x_{k-1}, x_k)$ is strictly increasing in $x_k$ and strictly decreasing in $x_{k-1}$, and $V_{\rm iso}(\bar{T}_k)$ is strictly positive, the unique minimax partition $0 = x_0^* < x_1^* < \dots < x_n^* = x_{\rm sup}$ minimizing $\max_k \mathcal{M}_k$ satisfies the equal-margin condition
$$\mathcal{M}_1 = \mathcal{M}_2 = \dots = \mathcal{M}_n = \mathcal{M}^*(n).$$
Because $V_{\rm iso}(T)$ decreases strongly toward the cold end (e.g., $2.43\times$ lower at $400\text{ K}$ than $973\text{ K}$), equal-length segments always under-stress the hot segment and bottleneck at the cold superionic segment; optimal placement concentrates barriers toward the cold end ($L_1^* > L_2^* > \dots > L_n^*$).

**Contact-Resistivity Ceiling $\rho_{c,\max}$:** Adding $n$ segments introduces $2n$ interfaces with electrical resistance $2n\rho_c$ and thermal resistance $2n r_{\rm th}$ (dimensionless ratios $\lambda_e = 2n\rho_c / R_{\rm leg}A$, $\lambda_{\rm th} = 2n r_{\rm th}/R_{\rm th,leg}$). Requiring both $\mathcal{M}^*(n) \le 1$ ($n \ge n_{\min}$) and relative efficiency loss $\Delta\eta/\eta_0 \le \epsilon_\eta$ imposes an upper bound $\rho_c \le \rho_{c,\max}(L, n_{\min}, \epsilon_\eta)$ scaling inversely with $n_{\min}$:
$$\rho_{c,\max} \approx \frac{R_{\rm leg} A}{2 n_{\min}}\,\lambda_{e,\max}(\epsilon_\eta, ZT),$$
confirmed against the full nonlinear segmented BVP with interfacial Joule heating and thermal resistance ($r_{\rm th} = 10^{-6}\text{ m}^2\text{ K W}^{-1}$).

---

### 4. Electro-Thermo-Chemical Deal–Grove (ETC-DG) Kinetics & Interface Runaway Theorem (Class II)

Consider a Class II barrier contact where a diffusing species $A$ (e.g., Sb in $\text{CoSb}_3$/Nb or Zr, Chu et al. 2020) crosses a growing IRL $y \in [0, x(t)]$ ($y=0$ at TE/DL interface, $y=x$ at reaction front with barrier) under simultaneous chemical gradient, EM force, and TM force:
$$J_A = -D_{\rm IRL}(T_{\rm int})\left[\frac{\partial C_A}{\partial y} - g\,C_A\right], \qquad g \equiv \frac{F_d}{k_B T_{\rm int}}, \qquad F_d = e Z^*_{\rm IRL}\rho_{\rm IRL} J_{\rm dir} - \frac{Q^*_{\rm IRL}}{T_{\rm int}}\left(\frac{dT}{dy}\right)_{\rm IRL}.$$
Solving $\partial J_A/\partial y = 0$ on $[0, x]$ with fixed source $C_A(0) = C_0$ and first-order reaction boundary condition $J_A = k_{\rm rxn}(C_A(x) - C_{\rm eq})$ ($\gamma \equiv C_{\rm eq}/C_0 = \exp(-|\Delta G_r|/RT_{\rm int})$) via the integrating factor $e^{-gy}$ yields
$$C_A(x) = C_0 e^{gx} - \frac{J_A}{D_{\rm IRL}}\frac{e^{gx}-1}{g} = C_{\rm eq} + \frac{J_A}{k_{\rm rxn}} \implies J_A = \frac{C_0 - C_{\rm eq}e^{-gx}}{\frac{e^{-gx}}{k_{\rm rxn}} + \frac{1 - e^{-gx}}{g D_{\rm IRL}}}.$$
Identifying the isothermal Deal–Grove constants $k_0 = \Omega_r k_{\rm rxn}(C_0 - C_{\rm eq})$ and $k_1 = \Omega_r D_{\rm IRL}(C_0 - C_{\rm eq})$ and Péclet number $\mathrm{Pe} \equiv g x$, the growth rate $\frac{dx}{dt} = \Omega_r J_A$ becomes the closed-form **ETC-DG law**:
$$\frac{dx}{dt} = \frac{1 - \gamma e^{-\mathrm{Pe}}}{1 - \gamma}\left[\frac{e^{-\mathrm{Pe}}}{k_0(T_{\rm int})} + \frac{1 - e^{-\mathrm{Pe}}}{\mathrm{Pe}}\frac{x}{k_1(T_{\rm int})}\right]^{-1}.$$
Limiting behaviors:
1. $\mathrm{Pe} \to 0$: reduces identically to Chu et al. (2020) Eq. (1), $t = \frac{x-x_0}{k_0} + \frac{x^2-x_0^2}{2k_1}$.
2. $\mathrm{Pe} \gg 1$ (strong cooperative drift, $F_d > 0$): transitions from parabolic ($x \propto \sqrt{t}$) to **linear runaway** $dx/dt \to \frac{k_1}{1-\gamma}\frac{F_d}{k_B T_{\rm int}}$ beyond crossover thickness $x_{\rm run} = k_B T_{\rm int}/F_d$.
3. $\mathrm{Pe} < 0$ (antagonistic drift, $F_d < 0$): numerator vanishes at the **Blech–Wagner stall thickness**
   $$x_{\rm stall} = \frac{1}{|g|}\ln\!\left(\frac{1}{\gamma}\right) = \frac{|\Delta G_r|}{|F_{\rm EM} + F_{\rm TM}|},$$
   producing polarity-asymmetric self-passivation on one leg type (p vs n hot joint) while accelerating growth on the opposite leg type.

**Indirect Electro-Thermal Runaway Theorem:** As the IRL and porous decomposition layer grow, total interfacial electrical resistivity rises linearly as $R_{\rm total}(x) = R_C + \rho_{\rm eff} x$ ($\rho_{\rm eff} = \rho_{\rm IRL} + \beta\rho_{\rm DL}$, Chu et al. 2020 SI Note 2). Local Joule heating $q_J(x) = J^2 R_{\rm total}(x)$ across parallel interface-to-reservoir thermal resistance $r_{\rm th,par} = (r_{\rm ext}^{-1} + R_{\rm th,leg}^{-1})^{-1}$ shifts the interface temperature to $T_{\rm int}(x) = T_0 + r_{\rm th,par} J^2 (R_C + \rho_{\rm eff} x)$. In the diffusion-controlled regime ($x \gg x_{1/2}$) with Frank–Kamenetskii linearized Arrhenius exponent $\frac{E_1}{R}\left(\frac{1}{T_{\rm int,0}} - \frac{1}{T_{\rm int}}\right) \approx \lambda_{\rm FB}(x - x_0)$ where $\lambda_{\rm FB} = \frac{E_1}{R T_{\rm int,0}^2} r_{\rm th,par} J^2 \rho_{\rm eff}$:
$$x\frac{dx}{dt} = k_1(T_{\rm int,0})e^{\lambda_{\rm FB}(x - x_0)} \implies t_{\rm run} = \frac{1}{k_1(T_{\rm int,0})}\int_{x_0}^{\infty} x\,e^{-\lambda_{\rm FB}(x-x_0)}\,dx = \frac{1 + \lambda_{\rm FB} x_0}{k_1(T_{\rm int,0})\,\lambda_{\rm FB}^2} < \infty.$$
(Under a constant-heat-flux boundary such as an RTG, thermal-impedance feedback adds $+q_h(\kappa_{\rm IRL}^{-1} + \beta\kappa_{\rm DL}^{-1})$ inside $\lambda_{\rm FB}$.) Setting $t_{\rm run} > \tau$ yields the runaway current threshold $J_{\rm run}(\tau) = \left[\frac{R T_0^2}{E_1 r_{\rm th,par}\rho_{\rm eff}\sqrt{k_1(T_0)\tau}}\right]^{1/2}$.

---

### 5. Unified Four-Constraint Contact-Design Framework $(\mathcal{M}, \mathcal{E}, \mathcal{C}, \mathcal{S})$

A viable TEG contact architecture must simultaneously satisfy:
- **Migration stability ($\mathcal{M} \le 1$):** Class I: $\max_k \Delta V_k / V_{{\rm iso},k} \le 1$ (plus air-barrier encapsulation); Class II: $\max(x(\tau)/t_b, R_{\rm total}(\tau)/R_{\lim}, \tau/t_{\rm run}) \le 1$.
- **Electrical/thermal efficiency penalty ($\mathcal{E}$):** $\Delta\eta/\eta_0 \le 5\%$ ($\rho_c \le \rho_{c,\max}$).
- **Chemical bonding & kinetic passivity ($\mathcal{C}$):** Negative or near-zero $E_{\rm IR}$ (adhesion) paired with either ultra-high $E_{\rm Mig}$ (direct inert bonding, Liu et al. 2022; self-passivating IRL, Chu et al. 2020) or large sintering-vs-service Arrhenius contrast $k_1(T_s)/k_1(T_o) \gg 10^3$ (Fu et al. 2024; Sun et al. 2023). Crucially, porous compliant barriers are chemically stable **only** when $T_o < T_{\rm act}$ (avoiding internal pore reaction percolation observed in porous Ti/$\text{Mg}_3\text{Sb}_2$ at $798\text{ K}$, Fu et al. 2024).
- **Thermomechanical fracture resistance ($\mathcal{S}$):** For a barrier of thickness $t_b$, Young's modulus $E_b$, Poisson ratio $\nu_b$, and CTE $\alpha_b$ bonded to a TE leg ($\bar{E}_{\rm TE} = E_{\rm TE}/(1-\nu_{\rm TE})$, active edge height $H_{\rm eff} = \min(H, W)$), the steady-state plane-strain interfacial energy release rate (Hutchinson–Suo form with elastic-plastic / particle-sliding stress cap $\sigma_{y,b}^{\rm eff}$) is
  $$G_{\rm ss} = \frac{(1 - \nu_b^2)\,t_b}{2 E_b}\,\min\!\left(\frac{\bar{E}_b\,|\Delta\alpha|\,\Delta T}{1 + \frac{\bar{E}_b t_b}{\bar{E}_{\rm TE} H_{\rm eff}}},\; \sigma_{y,b}^{\rm eff}\right)^2 \le \Gamma_c.$$
  This single inequality unifies all four mechanical stabilization routes: (i) CTE matching ($\text{Nb}/\text{CoSb}_3$), (ii) ultra-thin yield-capped metal foil $G_{\rm ss} \propto t_b$ ($25\ \mu\text{m}$ Cr/HH, $30\ \mu\text{m}$ Ti/$\text{Mg}_3\text{Sb}_2$), (iii) compliant porous sliding layer ($\sigma_{y,b}^{\rm eff} = \tau_{\rm slide} = 11.2\text{ MPa}$ in 673Ti/$\text{Bi}_2\text{Te}_3$), and (iv) ductile/plastic TE matrix ($\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$, 12% compressive strain).

## Verification

All analytical derivations, nonlinear BVPs/ODEs, convergence checks, and experimental benchmarks are independently verified in [`verify.py`](./verify.py) (runtime **2.48 s**, exit code 0, Python 3 + `numpy` + `scipy` only, `OPENBLAS_NUM_THREADS=1`, no network):

1. **Variable-Conductivity Wagner–Yokota Theorem & $2RT/F$ Ceiling:**
   - Fits Qiu et al. (2018) SI Table 1 ($\text{Cu}_{2-\delta}\text{S}$ at $750\text{ K}$) with **RMSE = $4.59\text{ mV}$** vs **$11.70\text{ mV}$** for Qiu Eq. (7) (**60.8% reduction**), recovering $\delta_c = -0.00896$ (vs EPMA $\text{Cu}_{2.009}\text{S}$: $-0.009$) and identical $4.59\text{ mV}$ RMSE even in a 1-parameter fit locked to $\delta_c = -0.009$.
   - Independent spatial ODE integration for $\text{Cu}_{1.97}\text{S}$ matches endpoint $u(1)$ to $2.13\times 10^{-12}$ and conserves Cu mass to $10^{-8}$ ($\bar{\delta} = 0.03000000$). Asymptotic sweep confirms $V_{\rm nom} < 2RT/F = 0.12926\text{ V}$ for all $\delta_0$ ($V_{\rm nom}(\delta_0 = 10) = 0.12905\text{ V}$).

2. **Coupled Nonlinear MIEC BVP, Load-Point Duality, Optimal Segmentation & Pareto Ceiling:**
   - Mesh refinement (41 vs 161 initial nodes, `tol=1e-7` vs `1e-10`) confirms $\max|T_{\rm coarse}-T_{\rm fine}| = 1.48\times 10^{-7}\text{ K}$.
   - Equal-margin shooting achieves segment spread $\max_k \mathcal{M}_k - \min_k \mathcal{M}_k < 10^{-6}$ and strictly improves upon uniform segmentation for every $n \ge 2$:
     - $\text{Cu}_{1.97}\text{S}$ ($750 \to 350\text{ K}, L = 6\text{ mm}, J = 5.90\text{ A cm}^{-2}$): $n = 2$ uniform fails ($\mathcal{M} = 1.074$), optimal non-uniform ($3.623 + 2.377\text{ mm}$) passes ($\mathcal{M} = 0.896$).
     - $\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$ ($973 \to 400\text{ K}, L = 4\text{ mm}$): max-efficiency EM/TM split is **22.5% / 77.5%** ($\mathcal{M}_1 = 1.666$); short-circuit-safe minimum segments drop from **$n = 4$ (uniform) to $n = 3$ (optimal: $1.827, 1.248, 0.925\text{ mm}$, $\mathcal{M}^* = 0.798$)**, increasing $\rho_{c,\max}$ (for $\le 5\%$ efficiency loss) by **+34.7%** ($5.10 \to 6.87\ \mu\Omega\cdot\text{cm}^2$).
     - Ying et al. (2025) Fig. 6 condition ($498 \to 298\text{ K}, 25\text{ A cm}^{-2}$) gives $\mathcal{M}_1 = 0.395 < 1$.

3. **ETC-DG Kinetics & Electro-Thermal Runaway Theorem:**
   - $\mathrm{Pe} \to 0$ limit matches Chu et al. (2020) closed-form Deal–Grove quadratic to $6.4\times 10^{-11}$ (Nb) and $2.0\times 10^{-11}$ (Zr), reproducing 100-day $873\text{ K}$ resistances $10.2\ \mu\Omega\cdot\text{cm}^2$ (Nb, published $<10$) and $77.9\ \mu\Omega\cdot\text{cm}^2$ (Zr, published $\approx 80$).
   - Direct quadrature confirms the Frank–Kamenetskii blow-up integral to $10^{-10}$; for $\text{Zr}/\text{CoSb}_3$ at $800\text{ A cm}^{-2}$, analytical $t_{\rm run} = 21.33\text{ d}$ agrees in scale with full nonlinear Arrhenius $T_{\rm int} \to 1300\text{ K}$ failure at $31.18\text{ d}$. Blech–Wagner stall thickness $x_{\rm stall} = 90.15\ \mu\text{m}$ for micro-TEG $\text{Nb}/\text{CoSb}_3$ is verified by sign change of $dx/dt$.

4. **Thermomechanical Compliance & 14-Entry Four-Constraint Scorecard:**
   - Harmonic biaxial compliance reproduces all four 3D ABAQUS FEM von Mises peak stresses of Sun et al. (2023) ($289.5, 189.0, 251.4, 159.4\text{ MPa}$) within **11.1%** ($K_{\rm edge} = 2.42$).
   - Particle-sliding stress cap ($11.2\text{ MPa}$, Sun et al. 2023 SI Table 2) drops $G_{\rm ss}$ by **$169\times$** ($57.4 \to 0.34\text{ J m}^{-2}$); thin $25\text{–}30\ \mu\text{m}$ foils give $G_{\rm ss} = 2.64\text{ J m}^{-2}$ ($\text{Nb}/\text{CoSb}_3$), $3.85\text{ J m}^{-2}$ ($\text{Cr}/\text{HH}$), and $4.64\text{ J m}^{-2}$ ($\text{Ti}/\text{Mg}_3\text{Sb}_2$, vs $38.7\text{ J m}^{-2}$ for $250\ \mu\text{m}$ Ti).

| Architecture | Class | $\mathcal{M}$ | $\Delta\eta/\eta_0$ (%) | Chemical/Kinetic ($\mathcal{C}$) | Mechanics ($\mathcal{S}: G_{\rm ss}$) | Verdict |
|---|---|---:|---:|---|---|---|
| 1. Unsegmented $\text{Cu}_{1.97}\text{S}$ ($750/350\text{ K}$) [Qiu18] | I-MIEC | 1.73 | 0.2 | PASS (inert C/Ni) | N/A | FAIL ($\mathcal{M}$) |
| 2. Uniform 2-seg $\text{Cu}_{1.97}\text{S}$ ($750/350\text{ K}$) [Qiu18] | I-MIEC | 1.07 | 0.3 | PASS | N/A | FAIL ($\mathcal{M}$) |
| 3. Optimal 2-seg $\text{Cu}_{1.97}\text{S}$ ($3.62+2.38\text{ mm}$) [This work] | I-MIEC | 0.90 | 0.3 | PASS | N/A | **PASS ALL 4** |
| 4. $\text{Cu}_2\text{Se}/5\%\text{SnSe}$ unseg. @$498\text{ K}$ [Ying25] | I-MIEC | 0.40 | 1.3 | PASS (SnSe trap) | plastic (12%) | PASS @$498\text{ K}$ |
| 5. $\text{Cu}_2\text{Se}/5\%\text{SnSe}$ unseg. @$973\text{ K}$ [Ying25 ext.] | I-MIEC | 1.67 | 1.3 | PASS (vacuum only) | plastic (12%) | FAIL @$973\text{ K}$ ($\mathcal{M}$) |
| 6. Optimal 3-seg $\text{Cu}_2\text{Se}/5\%\text{SnSe}$ (SC-safe) [This work] | I-MIEC | 0.80 | 3.7 | PASS (+$\text{O}_2$ seal) | plastic (12%) | **PASS ALL 4** |
| 7. $\text{Zr}(25\ \mu\text{m})/\text{CoSb}_3$ @$873\text{ K}$, 100 d [Chu20] | II-IRL | 4.46 | 16.2 | FAIL ($E_{\rm Mig}=0.56\text{ eV}$) | $7.69\text{ J m}^{-2}$ | FAIL ($\mathcal{M},\mathcal{E},\mathcal{C}$) |
| 8. $\text{Nb}(25\ \mu\text{m})/\text{CoSb}_3$ @$873\text{ K}$, 100 d [Chu20] | II-IRL | 0.41 | 2.6 | PASS ($E_{\rm Mig}=0.88\text{ eV}$) | $2.64\text{ J m}^{-2}$ | **PASS ALL 4** |
| 9a. $\text{Ag-Cu}/\text{HH}$ @$1000\text{ K}$ [Liu22 ref.] | II-Inert | 1.20 | 7.7 | FAIL (reacts) | moderate | FAIL ($\mathcal{M},\mathcal{E},\mathcal{C}$) |
| 9b. $\text{Cr}(25\ \mu\text{m})/\text{HH}$ @$1073\text{ K}$ [Liu22] | II-Inert | 0.04 | 0.3 | PASS ($E_{\rm Mig}>6\text{ eV}$) | $3.85\text{ J m}^{-2}$ | **PASS ALL 4** |
| 10a. $\text{Ni}/\text{BiTeSe}$ @$523\text{ K}$, 45 d [Sun23] | II-Kin | 2.08 | 14.8 | FAIL (Ni-Te cracks) | fractured | FAIL ($\mathcal{M},\mathcal{E},\mathcal{C},\mathcal{S}$) |
| 10b. Dense $1173\text{Ti}/\text{BiSbTe}$ @$523\text{ K}$ [Sun23] | II-Kin | 0.10 | 1.4 | PASS ($\text{TiTe}_2$ frozen) | $86.9\text{ J m}^{-2}$ | FAIL ($\mathcal{S}$: crack) |
| 10c. Loose $673\text{Ti}/\text{BiSbTe}$ @$523\text{ K}$ [Sun23] | II-Kin | 0.10 | 1.4 | PASS ($T_o < T_{\rm act}$) | $0.34\text{ J m}^{-2}$ | **PASS ALL 4** |
| 10d. Dense $\text{Ti}(30\ \mu\text{m})/\text{Mg}_3\text{Sb}_2$ @$748\text{ K}$ [Fu24] | II-Kin | 0.60 | 1.4 | PASS ($T_s \gg T_o$) | $4.64\text{ J m}^{-2}$ | **PASS ALL 4** |

## Sources

Only directly opened primary sources are listed below:

1. M. Zebarjadi, K. Esfarjani, M. S. Dresselhaus, Z. F. Ren, and G. Chen, "Perspectives on Thermoelectrics: From Fundamentals to Device Applications," *Energy & Environmental Science* **5**, 5147–5162 (2012). DOI: `https://doi.org/10.1039/c1ee02497c`; DSpace@MIT author manuscript: `http://hdl.handle.net/1721.1/86883`.
2. P. Qiu, M. T. Agne, Y. Liu, Y. Zhu, H. Chen, T. Mao, J. Yang, W. Zhang, S. M. Haile, W. G. Zeier, J. Janek, C. Uher, X. Shi, L. Chen, and G. J. Snyder, "Suppression of atom motion and metal deposition in mixed ionic electronic conductors," *Nature Communications* **9**, 2910 (2018) and Supplementary Information. DOI: `https://doi.org/10.1038/s41467-018-05248-8`.
3. T. Mao, P. Qiu, P. Hu, X. Du, K. Zhao, T.-R. Wei, J. Xiao, X. Shi, and L. Chen, "Decoupling Thermoelectric Performance and Stability in Liquid-Like Thermoelectric Materials," *Advanced Science* **7**, 1901598 (2020). DOI: `https://doi.org/10.1002/advs.201901598` (PMC6947709).
4. J. Chu, J. Huang, R. Liu, J. Liao, X. Xia, Q. Zhang, C. Wang, M. Gu, S. Bai, X. Shi, and L. Chen, "Electrode interface optimization advances conversion efficiency and stability of thermoelectric devices," *Nature Communications* **11**, 2723 (2020) and Supplementary Information. DOI: `https://doi.org/10.1038/s41467-020-16508-x`.
5. R. Liu, Y. Xing, J. Liao, X. Xia, C. Wang, C. Zhu, F. Xu, Z.-G. Chen, L. Chen, J. Huang, and S. Bai, "Thermal-inert and ohmic-contact interface for high performance half-Heusler based thermoelectric generator," *Nature Communications* **13**, 7738 (2022) and Supplementary Information. DOI: `https://doi.org/10.1038/s41467-022-35290-6`.
6. Y. Sun, F. Guo, Y. Feng, C. Li, Y. Zou, J. Cheng, X. Dong, H. Wu, Q. Zhang, W. Liu, Z. Liu, W. Cai, Z. Ren, and J. Sui, "Performance boost for bismuth telluride thermoelectric generator via barrier layer based on low Young's modulus and particle sliding," *Nature Communications* **14**, 8085 (2023) and Supplementary Information. DOI: `https://doi.org/10.1038/s41467-023-43879-8`.
7. Y. Fu, X. Ai, Z. Hu, S. Zhao, X. Lu, J. Huang, A. Huang, L. Wang, Q. Zhang, and W. Jiang, "Interface kinetic manipulation enabling efficient and reliable $\text{Mg}_3\text{Sb}_2$ thermoelectrics," *Nature Communications* **15**, 9355 (2024). DOI: `https://doi.org/10.1038/s41467-024-53598-3`.
8. P. Ying, Q. Jian, Y. Gong, T. Song, Y. Yang, Y. Geng, J. Huang, R. Sun, C. Chen, T. Shen, Y. Li, W. Dou, C. Liang, Y. Liu, D. Xiang, T. Feng, X. Fei, Y. Zhang, K. Song, Y. Zhang, H. Wu, and G. Tang, "Matrix plainification leads to high thermoelectric performance in plastic $\text{Cu}_2\text{Se}/\text{SnSe}$ composites," *Nature Communications* **16**, 3305 (2025) and Supplementary Information. DOI: `https://doi.org/10.1038/s41467-025-58484-0`.

## Comparison with known results

- **Versus Qiu et al. (2018) and Mao et al. (2020) (MIEC stability):** Qiu et al. formulated a constant-$\sigma_e$, linear-$\delta(x)$ isothermal model (Eq. 7) and uniform segmentation ($V_{{\rm leg},c} = n V_{{\rm seg},c}$). By solving the self-consistent variable-$\sigma_e(\delta)$ mass-conserved Wagner–Yokota problem, we uncover the universal $2RT/F$ ceiling on $J_c L/\sigma_0$, cut the 750 K $\text{Cu}_{2-\delta}\text{S}$ fit RMSE by 60.8% ($11.70 \to 4.59\text{ mV}$), eliminate the phenomenological $\delta_c = -0.03$ in favor of the measured EPMA boundary $\delta_c = -0.009$, prove the p-type/n-type operating-load duality, and show that optimal non-uniform barrier placement removes the cold-segment bottleneck—cutting $n_{\min}$ (e.g., $3 \to 2$ for $\text{Cu}_{1.97}\text{S}$ at $750/350\text{ K}$, $4 \to 3$ for short-circuit-safe $\text{Cu}_2\text{Se}/5\text{ wt.}\%\text{SnSe}$ at $973/400\text{ K}$) and relaxing $\rho_{c,\max}$ by +34.7%.
- **Versus Ying et al. (2025) ($\text{Cu}_2\text{Se}/\text{SnSe}$ composites):** Ying et al. demonstrated $ZT = 3.3$ at $973\text{ K}$ and 333-min pulsed-$25\text{ A cm}^{-2}$ stability at $T_h = 498\text{ K}, T_c = 298\text{ K}$. Our coupled BVP audit shows that at $498/298\text{ K}$ the superionic driving index is $\mathcal{M}_1 = 0.395 < 1$, whereas at peak-$ZT$ $973/400\text{ K}$ operation $\mathcal{M}_1 = 1.666$ (max efficiency) to $2.480$ (short circuit), showing that matrix plainification alone does not eliminate the need for axial ion-blocking segmentation and oxygen encapsulation at full $973\text{ K}$ service unless $S^*$ is suppressed or $\Delta\mu_c$ is elevated proportionally.
- **Versus Chu et al. (2020), Liu et al. (2022), Sun et al. (2023), and Fu et al. (2024) (Class II diffusion barriers):** All four studies screened barriers using two-axis criteria ($E_{\rm IR}$–$E_{\rm Mig}$, CTE–$E$, or $T_s$–$T_o$) and modeled IRL growth strictly under isothermal zero-current aging ($J = 0, \nabla T = 0$). Our ETC-DG ODE and Frank–Kamenetskii runaway theorem rigorously incorporate direct EM+TM Péclet drift and indirect interfacial Joule/thermal-impedance heating, establishing when isothermal aging suffices (defect-free bulk TEGs at $\le 50\text{ A cm}^{-2}$) versus when current crowding ($500\text{ A cm}^{-2}$) or micro-TEG flux ($3000\text{ A cm}^{-2}$) triggers polarity-asymmetric growth and finite-time thermal runaway in low-$E_{\rm Mig}$ barriers ($\text{Zr}/\text{CoSb}_3$) while sparing high-$E_{\rm Mig}$ barriers ($\text{Nb}/\text{CoSb}_3$, $\text{Cr}/\text{HH}$). Our unified $(\mathcal{M}, \mathcal{E}, \mathcal{C}, \mathcal{S})$ framework further resolves the apparent contradiction between porous Ti succeeding on $\text{Bi}_2\text{Te}_3$ at $523\text{ K}$ (Sun et al. 2023) yet failing on $\text{Mg}_3\text{Sb}_2$ at $798\text{ K}$ (Fu et al. 2024) via coupled fracture-energy reduction ($G_{\rm ss} \propto t_b \sigma_{y,\rm eff}^2 / E_b$) and kinetic reaction-percolation constraints ($T_o < T_{\rm act}$).
- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for both `PC-1915` and `PC-001915` on 2026-12-29 returned zero prior submissions or issues.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-104 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
