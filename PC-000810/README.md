# PC-810: Age of Earth’s inner core and power source of the early geodynamo

## Result

Within the standard coupled 1D hydrostatic, energy-entropy, and classical nucleation theory (CNT) framework of Davies (2015), Driscoll & Davies (2023), and Wilson et al. (2025a,b), we establish four coupled quantitative improvements to the published record on Earth's inner-core nucleation (ICN) supercooling $\delta T$, inner-core age $\tau_{\rm IC}$, and early geodynamo power budget:

1. **Global energy-, solute-, and pressure-conserving recalescence bounds (correcting Wilson et al., 2025a, *Nat. Rev. Earth Environ.*, Figs. 3 & 6, and resolving the discrepancy noted by Zhai et al., 2026):**
   - Verbatim audit of Wilson et al. (2025a, pp. 145, 149) and the Leeds `thermal_history` source code (`core_models/leeds/main.py` lines 488–515; `routines/profiles.py` lines 95–98) confirms that their coupled supercooling models omit both the finite recalescence energy release $\mathcal{L}(r_{\rm rec}) + \mathcal{G}(r_{\rm rec})$ and the accompanying compositional liquidus shift $\Delta T_m^{\rm comp}$, while holding $P(r)$ fixed to a static profile. For $\delta\rho = 0.8\text{ g cm}^{-3}$ ($\text{Fe}_{0.79}\text{O}_{0.13}\text{Si}_{0.08}$, $L = T_m\Delta S$), omitting recalescence discards up to $64.0\%$ ($1.49\times 10^{29}\text{ J}$) of the post-ICN energy budget $\Delta E_{\rm post}(0) = 2.327\times 10^{29}\text{ J}$, inverts the compositional ordering ($\delta\rho = 1.0$ yields the lowest static ceiling $53.0\text{ K}$ vs. $60.8\text{ K}$ and $65.8\text{ K}$ for $\delta\rho = 0.6$ and $0.8$), and prematurely collapses $\tau_{\rm IC}$.
   - Imposing global mass, solute, and energy conservation across rapid adiabatic recalescence ($\Delta t_{\rm rec} \ll \tau_{\rm cool}$, trapped melt fraction $\phi \in [0, 0.1]$) raises the core-thermodynamic ceiling $\delta T_{\max}^{\rm core}$ at $r_{\rm rec} = 1221\text{ km}$ ($\tau_{\rm IC} = 0$) from **$60.8, 65.8, 53.0\text{ K}$** (static-$P$ no-recalescence) to **$194.1, 231.7, 242.0\text{ K}$** on static $P(r)$ ($L = T_m\Delta S$; **$172.6, 210.3, 220.5\text{ K}$** for fixed $L = 0.75\text{ MJ kg}^{-1}$), restoring strictly increasing $\delta\rho$ ordering.
   - Incorporating self-consistent hydrostatic pressure evolution $P(r; r_i)$—where the pre-nucleation all-liquid central pressure $P_{\rm liq}(0) = 363.24\text{ GPa}$ is $3.95\text{ GPa}$ below present-day $P_{\rm now}(0) = 367.19\text{ GPa}$—lowers the central liquidus by $\delta T_P = -31.1, -29.8, -28.8\text{ K}$, tightening the self-consistent adiabatic ceiling to **$163.0, 201.9, 213.2\text{ K}$** ($\phi = 0$, $L = T_m\Delta S$; **$152.0, 189.0, 199.1\text{ K}$** at $\phi = 10\%$) or **$141.5, 180.4, 191.7\text{ K}$** ($L = 0.75\text{ MJ kg}^{-1}$; **$132.6, 169.7, 179.8\text{ K}$** at $\phi = 10\%$). Non-adiabatic inner-core excess thermal energy modifies these ceilings by at most $-1.37\text{ K}$, and adiabatic pressure work $(Q_P + Q_{PL})$ by $+4.25\text{ K}$.
   - Seismic innermost inner core (IMIC) radii of $300\text{–}750\text{ km}$ map to **$\delta T = 8.3\text{–}56.7\text{ K}$** ($\delta\rho = 0.8$, $L = T_m\Delta S$, dynamic $P$; $10.5\text{–}69.5\text{ K}$ on static $P$), widening the published $5\text{–}35\text{ K}$ estimate by $\sim 60\%$.

2. **Refutation of homogeneous $\text{Fe}_{0.90}\text{C}_{0.10}$ nucleation (Wilson et al., 2025b, *Nat. Commun.*) and tightening of the $\text{Fe}_{80}\text{Ni}_{20}$ bcc pathway (Zhai et al., 2026) via Fubini 2D spherical+temporal CNT integration and self-consistent recalescence:**
   - Reducing the 2D radial–temporal CNT nucleation integral over a cooling spherical core ($\delta T_{\rm loc}(r,t) = \delta T_c(t) - \Delta\beta\,r^2$) by Fubini's theorem to a single 1D integral (verified against 2D Gauss–Legendre quadrature to relative error $4.74\times 10^{-15}$) shows that exponential localization near $r=0$ shrinks the effective spacetime incubation volume $\mathcal{I}_{\rm eff}$ from Wilson et al.'s uniform boxcar $3.1\times 10^{34}\text{ s m}^3$ by **$3.6\times 10^3\times$** (adiabatic, $R_{\rm cool}=100\text{ K Gyr}^{-1}$, $N=2$) to **$9.6\times 10^3\times$** (isothermal). Using Wilson et al. (2025b) Table 1 verbatim, this raises $\delta T_{\rm req}(\text{Fe}_{0.90}\text{C}_{0.10})$ from $481.9\text{ K}$ (published $481\text{ K}$) to **$500.3\text{ K}$** (adiabatic) / **$502.5\text{ K}$** (isothermal), and raises the $1\sigma$ $h_f$ lower edge from $412.0\text{ K}$ (published $414\text{ K}$) to **$428.3\text{ K}$** (adiabatic) / **$430.2\text{ K}$** (isothermal)—eliminating the reported $<420\text{ K}$ overlap even without self-consistency.
   - Evaluated self-consistently on Wilson et al.'s own $\text{Fe}_{0.90}\text{C}_{0.10}$ melting curve ($T_m(360\text{ GPa})=5338\text{ K}$, $T_m(330\text{ GPa})=5000\text{ K}$, $k_D=4$, $\alpha_{c,\rm C}=1.282$), the full-core ($r_{\rm rec}=1221\text{ km}$) adiabatic recalescence ceiling is only **$303.2\text{–}312.2\text{ K}$**—at least **$116.1\text{ K}$ below** the $1\sigma$ lower edge ($428.3\text{ K}$)—while at the half-radius $r_{\rm rec}=610.5\text{ km}$ assumed in their incubation volume, the self-consistent ceiling is only **$62.1\text{–}63.2\text{ K}$** (adiabatic) or **$103.3\text{–}104.4\text{ K}$** (isothermal). Even in an extreme isothermal core at $1221\text{ km}$ ($489.5\text{ K}$ ceiling), reaching $430.2\text{ K}$ forces $\tau_{\rm IC}/\tau_{\rm IC}(0) \le 0.121$ ($\tau_{\rm IC} \lesssim 85\text{ Ma}$).
   - Zhai et al. (2026)'s $\text{Fe}_{80}\text{Ni}_{20}$ bcc + compositional-fluctuation threshold ($\sim 250\text{ K}$) still exceeds all self-consistent dynamic-$P$ adiabatic Alfè (2002) ceilings ($163.0\text{–}213.2\text{ K}$) by **$36.8\text{–}87.0\text{ K}$** and exceeds the coupled $k=70\text{ W m}^{-1}\text{K}^{-1}$ dynamo cap ($117.9\text{ K}$ dynamic-$P$ / $147.5\text{ K}$ static-$P$) by $>100\text{ K}$.

3. **Mantle-independent Grönwall and Wiedemann–Franz Bernoulli lower bounds on $T_{\rm CMB}(3.5\text{ Ga})$, unified exsolution leverage $\Lambda_{\rm ppt}$, and the Critical Conductivity Theorem:**
   - For **any** mantle heat-flux history $Q_{\rm CMB}(t)$ sustaining pre-ICN Ohmic dissipation $E_J(t) \ge E_{J,\min}$ over $s \in [\tau_{\rm IC}, t_{\rm pm}]$, the Davies (2015) pre-ICN core entropy inequality yields closed-form lower bounds on $T_{\rm CMB}(t_{\rm pm})$ for both constant $k$ (linear Grönwall ODE, verified against RK45 to $1.03\times 10^{-13}$) and Wiedemann–Franz $k(T) = k_0(T_o/T_{o,\rm ref})$ (Bernoulli ODE, verified to $6.13\times 10^{-15}$).
   - For $\delta\rho=0.8$, $\tau_{\rm IC}=0.6\text{ Ga}$, and radial $k(r)$: pure secular cooling requires $T_{\rm CMB}(3.5\text{ Ga}) \ge \mathbf{4835.8\text{ K}}$ ($k=70, E_J\ge 0$; WF: $4906.3\text{ K}$), $\ge \mathbf{5225.2\text{ K}}$ ($k=70, E_J\ge 200\text{ MW K}^{-1}$; WF: $5339.0\text{ K}$), and $\ge \mathbf{5568.9\text{ K}}$ ($k=100, E_J\ge 200\text{ MW K}^{-1}$; WF: $5800.2\text{ K}$). Adding the ab initio upper limit of core $^{40}$K ($250\text{ ppm} \approx 1.3\text{ TW}$, Wilson et al., 2023b) still forces $T_{\rm CMB}(3.5\text{ Ga}) \ge \mathbf{4580.3\text{ K}}$ ($k=70, E_J\ge 0$) to $\mathbf{5299.0\text{ K}}$ ($k=100, E_J\ge 200\text{ MW K}^{-1}$)—exceeding the lower-mantle pyrolite solidus ($3570\text{–}4180\text{ K}$) and rheological melt transition ($\sim 4500\text{ K}$) under **all** possible mantle histories.
   - CMB chemical exsolution modifies the effective secular entropy capacity to $S_{\rm eff} = S_0(1 + \Lambda_{\rm ppt})$ with dimensionless leverage $\Lambda_{\rm ppt} = \alpha_{\rm ppt} C_{\rm ppt} \int |\psi|\rho\,dV / S_0$: for $\text{SiO}_2$ ($C_{\rm Si} = 3\times 10^{-6}, 1\times 10^{-5}, 2\times 10^{-5}\text{ K}^{-1}$, Wilson et al., 2022), $\Lambda_{\rm ppt} = \mathbf{0.173, 0.575, 1.151}$, reducing the $k=100, E_J\ge 200\text{ MW K}^{-1}$ floor by $559\text{–}918\text{ K}$ (to $4650.8\text{ K}$ at $C_{\rm Si}=2\times 10^{-5}\text{ K}^{-1}$ plus $1.3\text{ TW}$ $^{40}$K). By contrast, Insixiengmay & Stixrude (2025)'s bottom-up MgO exsolution ($dT_c/dP = 24 > 7\text{ K GPa}^{-1}$) stably stratifies the core ($\Lambda_{\rm MgO}^{\rm eff} \le 0$).
   - Combining the Grönwall bound with the conserved post-ICN energy law yields the **Critical Conductivity Theorem**: $\partial T_{\rm CMB}^{\min}(-t_{\rm pm})/\partial \delta T$ flips sign at $E_{\rm tot,crit} = (S_{\rm eff}/C_{\rm cmb})(\bar Q_{\rm CMB}^{\rm post}/T_o^{\rm pre}) = 321.22\text{ MW K}^{-1}$, i.e., **$k_{\rm crit} = 58.58\text{ W m}^{-1}\text{K}^{-1}$** (Davies radial $k$) or **$67.27\text{ W m}^{-1}\text{K}^{-1}$** (uniform $k$) at $\bar Q_{\rm CMB}^{\rm post}=9.2\text{ TW}$, $E_J=0$. Above $k_{\rm crit}$, finite supercooling *increases* the minimum required early CMB temperature; below $k_{\rm crit}$, it slightly *decreases* it.

4. **Coupled DB14 + Davies (2015) verification, discovery of the dual supercooling ceiling, and refutation of the $\delta T > 40\text{ K} \implies \tau_{\rm IC} < 300\text{ Ma}$ bound:**
   - Direct apples-to-apples coupled DB14+D15 integration ($\delta\rho=0.8$, $k=70\text{ W m}^{-1}\text{K}^{-1}$, $T_{\rm CMB}(4.5\text{ Ga}) \le 7000\text{ K}$, $T_m(0)=2320\pm 50\text{ K}$, $Q_{\rm surf}(0)=38\pm 2\text{ TW}$, $r_{\rm ic}(0)=1221\text{ km}$, $E_J \ge 0$ over $3.5\text{ Ga}$) reproduces NREE's static no-recalescence collapse ($\delta T_{\max}^{\rm dyn} = 50.0\text{ K}$, $\tau_{\rm IC}=310\text{ Ma}$, $r_{\rm rec}=1037.9\text{ km}$; $\delta T=60\text{ K}$ infeasible). Restoring recalescence conservation yields **$\tau_{\rm IC} = 540\text{ Ma}$** (dynamic $P$) / **$665\text{ Ma}$** (static $P$) and **$r_{\rm rec} = 772.0\text{ km}$** / **$709.0\text{ km}$** at $\delta T = 60\text{ K}$—reconciling $\delta T \approx 50\text{–}60\text{ K}$ with both the Ediacaran–Cambrian dynamo renewal ($530\text{–}565\text{ Ma}$) and the seismic IMIC ($300\text{–}750\text{ km}$), while keeping $\tau_{\rm IC} > 300\text{ Ma}$ up to **$\delta T \approx 118\text{ K}$** (dynamic $P$; $147.5\text{ K}$ static $P$), nearly $3\times$ higher than NREE's $40\text{ K}$ limit.
   - Because $k = 70 > k_{\rm crit}$, the coupled early-dynamo constraint ($T_{\rm CMB,0} \le 7000\text{ K}$) imposes a **dual ceiling**: the coupled dynamo cap **$\delta T_{\max}^{\rm dyn} = 117.9\text{ K}$** (dynamic $P$) / **$147.5\text{ K}$** (static $P$) is strictly tighter than the core-thermodynamic ceiling $\delta T_{\max}^{\rm core} = 201.9\text{ K}$ / $231.7\text{ K}$.
   - In the coupled model at $k=70$, both pure secular cooling and the Driscoll & Davies (2023) Fig. 10 low-$T_m$ hot-core scenario ($T_{m,\rm cen} = 5545\text{ K}$) survive only for marginal $E_{J,\min} = 0$ and fail completely for $E_{J,\min} \ge 100\text{ MW K}^{-1}$ or $k = 100\text{ W m}^{-1}\text{K}^{-1}$ (even with $1.3\text{ TW}$ $^{40}$K); only $\text{SiO}_2$ precipitation ($C_{\rm Si} = 10^{-5}\text{ K}^{-1}$) restores feasibility at both $k=70, E_J \ge 200\text{ MW K}^{-1}$ and $k=100, E_J \ge 0$ (including at $\delta T = 60\text{ K}$).

## Claim

improvement of the published record

## Which open part

PC-810 asks two coupled questions: (i) *when Earth's solid inner core first nucleated* given mineral-physics supercooling requirements and seismic/paleomagnetic constraints, and (ii) *what combination of secular cooling, core radiogenic heating, mantle heat-flux evolution, or chemical exsolution supplied the entropy production of the pre-ICN geodynamo* back to at least $3.4\text{–}3.5\text{ Ga}$.

Within this open frontier, our work resolves three specific open gaps identified in the 2023–2026 literature:
1. **Reconciling the $<100\text{ K}$ thermal-history supercooling bound with the $\sim 420\text{ K}$ mineral-physics bound (explicitly left open by Wilson et al., 2025a, p. 149, and Zhai et al., 2026, p. 6):** We quantify the effect of the omitted recalescence energy/solute conservation and dynamic hydrostatic pressure evolution on $\delta T_{\max}$ and $\tau_{\rm IC}(\delta T)$, revealing a dual-ceiling structure ($\delta T_{\max}^{\rm dyn} < \delta T_{\max}^{\rm core}$) and showing that the published $\delta T > 40\text{ K} \implies \tau_{\rm IC} < 300\text{ Ma}$ constraint is an artifact of omitting recalescence.
2. **Self-consistent evaluation of the 2025–2026 homogeneous nucleation claims ($\text{Fe}_{0.90}\text{C}_{0.10}$ in Wilson et al., 2025b; $\text{Fe}_{80}\text{Ni}_{20}$ bcc in Zhai et al., 2026):** We replace the uniform boxcar incubation volume with the 2D spherical+temporal CNT integral (reduced via Fubini's theorem) and enforce self-consistency with each alloy's own melting curve and recalescence budget.
3. **Separating mantle-model artifacts from mantle-independent core-entropy impossibilities in the "new core paradox" (Driscoll & Davies, 2023; Wilson et al., 2022, 2023b):** We derive closed-form mantle-independent lower bounds on $T_{\rm CMB}(3.5\text{ Ga})$ (for both constant $k$ and Wiedemann–Franz $k \propto T$), identify the critical conductivity $k_{\rm crit}$ controlling how supercooling feeds back onto early-dynamo viability, and audit coupled DB14+D15 feasibility (including Driscoll & Davies's low-$T_m$ hot-core solution) under finite $E_{J,\min} > 0$ and $\delta T > 0$.

**What remains open for Earth:** Identifying a physical nucleation pathway (ternary/quaternary Fe–Ni–C–O–H–S kinetics, compositional heterogeneity, or a dense insoluble heterogeneous catalyst) that triggers nucleation below $\sim 120\text{–}200\text{ K}$; resolving laboratory vs. ab initio discrepancies in core thermal conductivity $k$ ($30\text{–}100+\text{ W m}^{-1}\text{K}^{-1}$); constraining the true core-mantle boundary heat flux and basal magma ocean (BMO) evolution; and determining the actual early-Earth multi-element exsolution inventory.

## Derivation

All governing equations and material parameters are taken verbatim from Davies (2015, Tables 1–3 & OSF `core_model.f90` / `th_drho={0.6,0.8,1.0}.in`), Driscoll & Davies (2023, Eqs. 1–3 & Appendix A), Wilson et al. (2022, Eqs. 6–8), Wilson et al. (2023b, Eqs. 16–18), Wilson et al. (2025a, pp. 144–149), Wilson et al. (2025b, Eqs. 8–17 & Table 1), and the public Leeds `thermal_history` implementation (`driscol_bercovici14/main.py`, `core_models/leeds/main.py`, `routines/profiles.py`).

### 1. Core Hydrostatic Profiles, Governing Equations, and Audit of Omitted Recalescence

In the Davies (2015) / Driscoll & Davies (2023) 1D spherically symmetric core model ($r_o = 3480\text{ km}$, present inner-core radius $r_{i,\rm now} = 1221\text{ km}$, $P_{\rm CMB} = 139\text{ GPa}$, $c_p = 715\text{ J kg}^{-1}\text{K}^{-1}$, $G = 6.67259\times 10^{-11}\text{ m}^3\text{kg}^{-1}\text{s}^{-2}$), the density profiles are the PREM polynomials $\rho_{\rm ic}(r) = 13088 - 2.17528\times 10^{-4} r_{\rm km}^2$ and $\rho_{\rm oc}(r) = \rho_{0,\rm oc}(r_i) - 0.198444\,r_{\rm km} - 8.94481\times 10^{-5} r_{\rm km}^2 - 2.14483\times 10^{-8} r_{\rm km}^3$, where $\rho_{0,\rm oc}(r_i)$ is determined uniquely at each inner-core radius $r_i$ to conserve total core mass $M_c = 1.939533\times 10^{24}\text{ kg}$ ($M_{\rm ic}(1221\text{ km}) = 9.831137\times 10^{22}\text{ kg} = 5.07\%$ of $M_c$; $\rho_{0,\rm oc}(0) = 12606.643\text{ kg m}^{-3}$, matching `E.in`). Integrating $g(r) = G M_{\rm enc}(r)/r^2$, $\psi(r) = -\int_r^{r_o} g(r')\,dr'$ ($\psi(r_o) = 0$), and $P(r; r_i) = P_{\rm CMB} + \int_r^{r_o} \rho(r'; r_i) g(r'; r_i)\,dr'$ gives $P_{\rm now}(0) = 367.19\text{ GPa}$ versus the all-liquid central pressure $P_{\rm liq}(0) = 363.24\text{ GPa}$, a hydrostatic shift of $\Delta P(0) = -3.95\text{ GPa}$.

The adiabatic temperature profile is $T_a(r) = T_c f_{\rm ad}(r)$ with $f_{\rm ad}(0) = 1$ and $T_o \equiv T_a(r_o) = T_c f_{\rm ad}(r_o)$, using each composition's polynomial $f_{\rm ad}(r)$ from `th_drho={0.6,0.8,1.0}.in` ($\text{Fe}_{0.82}\text{O}_{0.08}\text{Si}_{0.10}$, $\text{Fe}_{0.79}\text{O}_{0.13}\text{Si}_{0.08}$, $\text{Fe}_{0.81}\text{O}_{0.17}\text{Si}_{0.02}$). The melting temperature combines the Alfè et al. (2002) pure-Fe 4th-degree polynomial $T_{m,\rm Fe}(P)$ and melting entropy $\Delta S(P)/k_B$ with light-element depression $\Delta T_m(P, x_l) = (T_{m,\rm Fe}/\Delta S)\sum_{X\in\{\rm O,Si\}}(x_s^X - x_l^X)$, where solid-liquid partitioning $x_s^X(x_l^X)$ solves the Alfè et al. (2002) chemical-potential balance (`core_model.f90`). Global core energy and entropy conservation (neglecting pressure heating $Q_P + Q_{PL}$, separately bounded below) are:
$$Q_{\rm CMB} - Q_r = \bigl(\tilde Q_s + \tilde Q_L + \tilde Q_g + \tilde Q_{\rm ppt}\bigr)\frac{dT_o}{dt}, \qquad E_J + E_k + E_a = \bigl(\tilde E_s + \tilde E_L + \tilde E_g + \tilde E_{\rm ppt}\bigr)\frac{dT_o}{dt} + E_r,$$
where $\tilde Q_s = -C_{\rm cmb} = -C_{\rm cen}/f_{\rm ad}(r_o)$, $C_{\rm cen} = \int_0^{r_o} 4\pi r^2 \rho c_p f_{\rm ad}\,dr$, $\tilde E_s = -S_0/T_o$ with $S_0 = \int_0^{r_o} 4\pi r^2 \rho c_p (f_{\rm ad}/f_{\rm ad}(r_o) - 1)\,dr$, $E_r = R_0 Q_r/T_o$ with $R_0 = M_c^{-1}\int_0^{r_o} 4\pi r^2 \rho(1 - f_{\rm ad}(r_o)/f_{\rm ad})\,dr$, $E_k = \int_0^{r_o} 4\pi r^2 k(r)(f'_{\rm ad}/f_{\rm ad})^2\,dr$, and CMB precipitation enters with $\tilde Q_{\rm ppt} = -P_{\rm ppt}$, $\tilde E_{\rm ppt} = -P_{\rm ppt}/T_o$, $P_{\rm ppt} = \alpha_{\rm ppt} C_{\rm ppt} \int_0^{r_o} 4\pi r^2 \rho|\psi|\,dr$.

**Audit of NREE (2025) & Leeds `thermal_history`:** In Wilson et al. (2025a, p. 149), the authors explicitly note that *"release of latent heat and gravitational energy from chemical partitioning (which is not included in the models in Fig. 6)"* is omitted. Inspection of the public Leeds `thermal_history` code confirms the specific numerical mechanism: `core_models/leeds/main.py` (`update()`, lines 488–515) advances `core.Tcen += model.dt*core.dT_dt` and `core.conc_l += model.dt*core.dc_dt` (with $C_r = 0$ prior to nucleation) and then resets `core.ri = prof.ic_radius(...)` to the static intersection of the unheated adiabat with the unshifted melting curve, while `routines/profiles.py` (lines 95–98) computes $P(r)$ only once during initialization (`#Pressure. Doesn't update with each iteration`). Consequently, the entire latent heat $\mathcal{L}(r_{\rm rec})$, gravitational energy $\mathcal{G}(r_{\rm rec})$, and solute enrichment $\Delta c_l^{\rm rec}$ of the rapidly frozen sphere $0 \le r \le r_{\rm rec}$ are discarded.

### 2. Pillar 1: Global Energy-, Solute-, and Pressure-Conserving Recalescence Law

Let nucleation occur at central temperature $T_c^{\rm pre} = T_m(P_{\rm liq}(0), c_{\rm pre}) - \delta T$ from an all-liquid core ($r_i = 0$) whose pre-nucleation bulk mass fractions $c_{\rm pre}^X = (M_{\rm oc,now} c_{\rm now}^X + M_{\rm ic,now} c_s^X)/M_c$ are fixed by global solute conservation from the present-day core. Because rapid solidification of the supercooled region completes on timescale $\Delta t_{\rm rec} \sim 10^2\text{–}10^5\text{ yr} \ll \tau_{\rm cool} \sim 10^8\text{–}10^9\text{ yr}$ (Wilson et al., 2025a, pp. 145–146), heat loss to the mantle during recalescence satisfies $\int_{\Delta t_{\rm rec}} (Q_{\rm CMB} - Q_r)\,dt / \Delta E_{\rm post} \lesssim 10^{-4}$ and is negligible. Integrating the global core energy equation across the adiabatic recalescence jump from $(r_i = 0, T_c^{\rm pre}, c_{\rm pre})$ to equilibrium $(r_{\rm rec}, T_c^{\rm eq}(r_{\rm rec}), c_l(r_{\rm rec}))$ with uniform trapped melt fraction $\phi \in [0, 0.1]$ yields the **algebraic state-function conservation balance** of the 1D Davies (2015) model (neglecting the $<0.3\%$ variation of $C_{\rm cen}$ with $r_i$):
$$C_{\rm cen}\bigl(T_c^{\rm eq}(r_{\rm rec}) - T_c^{\rm pre}\bigr) = (1 - \phi)\bigl[\mathcal{L}(r_{\rm rec}) + \mathcal{G}(r_{\rm rec})\bigr] - \Delta U_{\rm ic,ex},$$
where:
$$\mathcal{L}(r_{\rm rec}) = \int_0^{r_{\rm rec}} 4\pi r^2 \rho_{\rm ic}(r) L(r)\,dr, \qquad \mathcal{G}(r_{\rm rec}) = \int_0^{r_{\rm rec}} \sum_X \alpha_{c,X} C_{c,X}(r)\left[\int_r^{r_o} 4\pi r'^2 \rho\psi\,dr' - M_{\rm oc}(r)\psi(r)\right]dr,$$
$$T_c^{\rm eq}(r_{\rm rec}) = \frac{T_m\bigl(P(r_{\rm rec}; r_{\rm rec}),\, c_l(r_{\rm rec})\bigr)}{f_{\rm ad}(r_{\rm rec})}, \qquad c_l^X(r_{\rm rec}) = \frac{M_c c_{\rm pre}^X - (1-\phi) M_{\rm ic}(r_{\rm rec}) c_s^X}{M_c - (1-\phi) M_{\rm ic}(r_{\rm rec})}.$$
The term $\Delta U_{\rm ic,ex}$ bounds the excess thermal energy if the rapidly frozen inner core retains $T_m(r)$ instead of equilibrating to $T_a^{\rm post}(r)$; direct integration over $r \le 1221\text{ km}$ gives $\Delta U_{\rm ic,ex}/C_{\rm cen} \le 1.37\text{ K}$. Including adiabatic pressure work $(Q_P + Q_{PL})/Q_L = 4.97\%$ (Davies, 2015, Table 3) increases $\delta T_L$ by $+4.25\text{ K}$.

Setting $r_{\rm rec} = r_{i,\rm now} = 1221\text{ km}$ ($\tau_{\rm IC} = 0$) decomposes the thermodynamic ceiling $\delta T_{\max}^{\rm core}$ additively into five distinct physical terms:
$$\delta T_{\max}^{\rm core} = \underbrace{\left[T_m(P_{\rm now}(0), c_{\rm pre}) - \frac{T_m(P_{\rm now}(r_{i,\rm now}), c_{\rm pre})}{f_{\rm ad}(r_{i,\rm now})}\right]}_{\delta T_{\rm NREE,stat}} + \underbrace{\frac{T_m(P_{\rm now}(r_{i,\rm now}), c_{\rm pre}) - T_m(P_{\rm now}(r_{i,\rm now}), c_{\rm now})}{f_{\rm ad}(r_{i,\rm now})}}_{\delta T_{\rm comp} > 0} + \underbrace{\frac{(1-\phi)\mathcal{L}}{C_{\rm cen}}}_{\delta T_L > 0} + \underbrace{\frac{(1-\phi)\mathcal{G}}{C_{\rm cen}}}_{\delta T_g > 0} + \underbrace{\left[T_m(P_{\rm liq}(0), c_{\rm pre}) - T_m(P_{\rm now}(0), c_{\rm pre})\right]}_{\delta T_{P,\rm hyd} < 0}.$$
Furthermore, because the recalescence energy is conservative, integrating the core energy balance from pre-nucleation ($t = -\tau_{\rm IC}^-$) to the present ($t = 0$, assuming complete compaction $\phi_{\rm now}=0$) yields the **post-ICN conserved energy law**:
$$\Delta E_{\rm post}(\delta T) = \int_{-\tau_{\rm IC}}^0 \bigl[Q_{\rm CMB}(t) - Q_r(t)\bigr]\,dt = \Delta E_{\rm post}(0) - C_{\rm cen}\,\delta T = C_{\rm cen}\bigl(\delta T_{\max}^{\rm core} - \delta T\bigr),$$
giving the closed-form inner-core age scaling $\tau_{\rm IC}(\delta T)/\tau_{\rm IC}(0) = [\bar Q_{\rm CMB}^{\rm post}(0)/\bar Q_{\rm CMB}^{\rm post}(\delta T)](1 - \delta T/\delta T_{\max}^{\rm core})$.

### 3. Pillar 2: Exact Fubini Reduction of the 2D Spherical+Temporal CNT Nucleation Integral

In CNT (Wilson et al., 2025b, Eqs. 10–16, Table 1), the local nucleation rate per unit volume is $I(\delta T_{\rm loc}) = \tau_w(\delta T_{\rm loc})^{-1}$ with $\tau_w(\delta T) = \tau_0 \exp[\Delta G^*(r_c)/(k_B(T_m - \delta T))]$, $\Delta G^*(r_c) = \frac{16\pi}{3}\gamma^3/(g^{sl})^2$, and $g^{sl} = h_f(\delta T/T_m)(1 - h_c \delta T)$. Rather than assuming a uniform half-radius volume supercooled at constant peak $\delta T$ for $1\text{ Gyr}$ ($\mathcal{I}_{\rm box} = 3.1\times 10^{34}\text{ s m}^3$), consider a spherical core cooling at central rate $\dot T_c = -R_{\rm cool}$, so $\delta T_c(t) = R_{\rm cool} t$ reaches peak $\delta T_p$ at $t_p = \delta T_p/R_{\rm cool}$. Near the center, hydrostatic pressure varies quadratically as $P(0) - P(r) \propto r^2$, so local supercooling is $\delta T_{\rm loc}(r, t) = \delta T_c(t) - \Delta\beta\,r^2$ for $r \le \min(r_{\rm sc}(t), r_{\rm cap})$, where $\Delta\beta = [dT_m/dP - dT_a/dP]\,(P_{\rm liq}(0) - P_{\rm liq}(r_{i,\rm now}))/r_{i,\rm now}^2$.

The expected number of critical nuclei formed prior to reaching $\delta T_p$ is the 2D integral:
$$N_{\rm nuc}(\delta T_p) = \int_0^{\delta T_p / R_{\rm cool}} dt \int_0^{\min(\sqrt{R_{\rm cool}t/\Delta\beta},\, r_{\rm cap})} \frac{4\pi r^2}{\tau_w\bigl(R_{\rm cool} t - \Delta\beta\,r^2\bigr)}\,dr.$$
Changing variables to $u = R_{\rm cool} t \in [0, \delta T_p]$ and $x = u - \Delta\beta\,r^2$ (so $r^2\,dr = \frac{1}{2}\Delta\beta^{-3/2}\sqrt{u - x}\,dx$) and exchanging the order of integration via Fubini's theorem yields the **exact 1D reduction**:
$$N_{\rm nuc}(\delta T_p) = \frac{4\pi}{3\,R_{\rm cool}\,\Delta\beta^{3/2}} \int_0^{\delta T_p} \frac{\bigl[\min(\delta T_p - x,\; \Delta\beta\,r_{\rm cap}^2)\bigr]^{3/2}}{\tau_w(x)}\,dx.$$
Because $B(x) = \Delta G^*(x)/[k_B(T_m - x)]$ has steep slope $\lambda_p = |B'(\delta T_p)| \approx 0.5\text{ K}^{-1}$, Laplace's method gives an effective spacetime volume $\mathcal{I}_{\rm eff} = N_{\rm nuc}\tau_w(\delta T_p) \sim \pi^{3/2}/[R_{\rm cool}(\Delta\beta\,\lambda_p)^{3/2}\lambda_p]$, localized within $r_{\rm eff} \sim (\Delta\beta\,\lambda_p)^{-1/2} \approx 140\text{ km}$ (adiabatic) or $88\text{ km}$ (isothermal) and $\Delta t_{\rm eff} \sim 20\text{ Myr}$—shrinking $\mathcal{I}_{\rm eff}$ by $3.6\times 10^3\text{–}9.6\times 10^3\times$ relative to $\mathcal{I}_{\rm box}$.

### 4. Pillar 3: Mantle-Independent Grönwall & Wiedemann–Franz Bernoulli Bounds and Critical Conductivity Theorem

Prior to ICN ($r_i = 0$), let $s = -t \in [\tau_{\rm IC}, t_{\rm pm}]$ denote age before present, so $dT_o/dt = -dT_o/ds$. Requiring $E_J(s) \ge E_{J,\min}$ eliminates $Q_{\rm CMB}(s)$ completely from the core entropy balance:
$$(S_0 + P_{\rm ppt})\frac{1}{T_o}\frac{dT_o}{ds} + \frac{R_0 Q_{r,0} e^{\lambda_K s}}{T_o} \ge E_k(T_o) + E_a + E_{J,\min}.$$
- **Case A (constant conductivity $k$, $E_k = \text{const}$):** Multiplying by $T_o / S_{\rm eff}$ ($S_{\rm eff} = S_0 + P_{\rm ppt} = S_0(1 + \Lambda_{\rm ppt})$) yields the linear differential inequality $dT_o/ds - \gamma T_o \ge -\beta_r e^{\lambda_K s}$, with $\gamma = (E_k + E_a + E_{J,\min})/S_{\rm eff}$ and $\beta_r = R_0 Q_{r,0}/S_{\rm eff}$. Integrating with integrating factor $e^{-\gamma s}$ from $\tau_{\rm IC}$ (where $T_o(\tau_{\rm IC}^+) = T_o^{\rm pre}(\delta T) = T_o^{\rm nuc}(0) - f_{\rm ad}(r_o)\delta T$) to $t_{\rm pm}$ yields the **exact mantle-independent Grönwall lower bound**:
  $$T_o(t_{\rm pm}) \ge T_o^{\rm pre}(\delta T)\,e^{\gamma(t_{\rm pm} - \tau_{\rm IC})} - \frac{\beta_r}{\lambda_K - \gamma}\Bigl[e^{\lambda_K t_{\rm pm}} - e^{\gamma(t_{\rm pm} - \tau_{\rm IC}) + \lambda_K \tau_{\rm IC}}\Bigr].$$
- **Case B (Wiedemann–Franz constant-$\sigma$ scaling $k(T_o) = k_0(T_o/T_{o,\rm ref})$):** Setting $a = (E_a + E_{J,\min})/S_{\rm eff}$ and $b = E_{k,0}/(S_{\rm eff} T_{o,\rm ref})$ yields the Bernoulli inequality $dT_o/ds \ge a T_o + b T_o^2 - \beta_r e^{\lambda_K s}$. For $Q_{r,0} = 0$, the substitution $w = T_o^{-1}$ integrates in closed form to:
  $$T_o(t_{\rm pm}) \ge \frac{T_o^{\rm pre}\,e^{a(t_{\rm pm} - \tau_{\rm IC})}}{1 - \frac{b}{a} T_o^{\rm pre}\bigl(e^{a(t_{\rm pm} - \tau_{\rm IC})} - 1\bigr)} \quad \left(\xrightarrow{a\to 0} \frac{T_o^{\rm pre}}{1 - b\,T_o^{\rm pre}(t_{\rm pm} - \tau_{\rm IC})}\right),$$
  which strictly exceeds the constant-$k$ bound (by $+70.5$ to $+231.3\text{ K}$ for $k_0 = 70\text{–}100\text{ W m}^{-1}\text{K}^{-1}$), proving that constant-$k$ provides the conservative lower bound.
- **Critical Conductivity Theorem:** Substituting $T_o^{\rm pre}(\delta T) = T_o^{\rm nuc} - f_{\rm ad}(r_o)\delta T$ and $\tau_{\rm IC}(\delta T) = \tau_{\rm IC}(0)(1 - \delta T/\delta T_{\max}^{\rm core})$ with $\tau_{\rm IC}(0)/\delta T_{\max}^{\rm core} = C_{\rm cen}/\bar Q_{\rm CMB}^{\rm post} = f_{\rm ad}(r_o) C_{\rm cmb}/\bar Q_{\rm CMB}^{\rm post}$ into $T_o^{\min}(t_{\rm pm}) = T_o^{\rm pre}(\delta T) e^{\gamma(t_{\rm pm} - \tau_{\rm IC}(\delta T))}$ ($Q_{r,0}=0$) and differentiating at $\delta T = 0$ gives:
  $$\left.\frac{\partial \ln T_o^{\min}(t_{\rm pm})}{\partial \delta T}\right|_{\delta T=0} = f_{\rm ad}(r_o)\left[\gamma\frac{C_{\rm cmb}}{\bar Q_{\rm CMB}^{\rm post}} - \frac{1}{T_o^{\rm nuc}}\right] \gtrless 0 \iff E_k + E_a + E_{J,\min} \gtrless \frac{S_{\rm eff}}{C_{\rm cmb}}\frac{\bar Q_{\rm CMB}^{\rm post}}{T_o^{\rm nuc}}.$$
  Because $C_{\rm cen}$ and $\delta T_{\max}^{\rm core}$ cancel identically, the sign-flip conductivity $k_{\rm crit} = E_{\rm tot,crit}/(E_k/k)$ depends only on core structure, $\bar Q_{\rm CMB}^{\rm post}$, and $T_o^{\rm nuc}$.

### 5. Pillar 4: Coupled DB14 + Davies (2015) Forward Thermal Evolution

We couple the Davies (2015) core model (comparing `no_recalescence` on static $P$ against energy+solute-conserving `recalescence` on both static and dynamic $P$) to the Leeds `driscol_bercovici14` mobile-lid boundary-layer mantle parameterization ($M_m = 4.06\times 10^{24}\text{ kg}$, $c_m = 1265\text{ J kg}^{-1}\text{K}^{-1}$, $k_{\rm UM}=4.2$, $k_{\rm LM}=10\text{ W m}^{-1}\text{K}^{-1}$, $Ra_c=660$, $A_v=300\text{ kJ mol}^{-1}$, $Q_{r0,m}=13\text{ TW}$, $\tau_{\rm rad}=2.30\text{ Gyr}$, $\nu_{\rm ref}$ calibrated to $Q_{\rm surf}=38\text{ TW}$ at $T_m=2320\text{ K}$, $T_m(4.5\text{ Ga})=3400\text{ K}$ for $\delta\rho=0.6, 0.8$ and $3000\text{ K}$ for $\delta\rho=1.0$). Along the $r_{\rm ic}(0) = 1221\text{ km}$ manifold, $T_{\rm CMB}(4.5\text{ Ga})$ and $\min_{3.5\rm Ga} E_J$ are strictly decreasing functions of viscosity ratio $f_\nu \in [1, 20]$; a monotonicity-based 1D root-finder locates the feasibility window within the four NREE (2025) constraints ($r_{\rm ic}=1221\text{ km}$, $T_m(0)=2320\pm 50\text{ K}$, $Q_{\rm surf}(0)=38\pm 2\text{ TW}$, $E_J \ge E_{J,\min}$ over the past $3.5\text{ Gyr}$, and $T_{\rm CMB}(4.5\text{ Ga}) \le 7000\text{ K}$) without grid-skipping.

## Verification

`verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; zero network calls) reproduces every number in this document and executes automated `assert` checks verifying:
1. Davies (2015) Table 3 and `E.in` benchmarks ($\rho_{0,\rm oc}(0) = 12606.643\text{ kg m}^{-3}$, $E_k = 542.23\text{ MW K}^{-1}$ vs. $542\text{ MW K}^{-1}$, $|\tilde Q_s| = 1.6229\times 10^{27}\text{ J K}^{-1}$ vs. $1.62\times 10^{27}\text{ J K}^{-1}$) and recalescence energy conservation residual ($1.15\times 10^{-16} < 10^{-10}$).
2. Additive decomposition of $\delta T_{\max}^{\rm core}$ across $\delta\rho \in \{0.6, 0.8, 1.0\}$ and both $L$ models, confirming the inverted static $\delta\rho$ ordering versus restored monotonic recalescence ordering, plus IMIC mapping and multi-alloy melting-curve ceilings.
3. Reproduction of Wilson et al. (2025b) Table 1 boxcar CNT thresholds to $<1.5\text{ K}$, verification of the 1D Fubini integral against direct 2D Gauss–Legendre quadrature ($4.74\times 10^{-15} < 10^{-12}$), and confirmation that even $1\sigma$ 2D CNT thresholds exceed $420\text{ K}$ and exceed self-consistent adiabatic $\text{Fe}_{0.90}\text{C}_{0.10}$ ceilings by $>116\text{ K}$.
4. Verification of closed-form Grönwall ($1.03\times 10^{-13}$) and Wiedemann–Franz Bernoulli ($6.13\times 10^{-15}$) bounds against `scipy.integrate.solve_ivp` (RK45), mantle-independent $T_{\rm CMB}(3.5\text{ Ga})$ bounds, and the derivative sign-flip at $k_{\rm crit}$.
5. Coupled DB14+D15 reproduction of NREE (2025) Fig. 3, apples-to-apples no-recalescence vs. conserving recalescence sweep, dual-ceiling determination, coupled power-source feasibility matrix (confirming the $k_{\rm crit}$ sign-flip in nonlinear coupled evolution), and Driscoll & Davies (2023) Fig. 10 low-$T_m$ audit.

Command and verbatim stdout (`python3 verify.py`, exit code `0`, runtime `36.66 s`):

```text
================================================================================
SECTION 1: DAVIES (2015) BENCHMARK & GLOBAL CONSERVATION CHECKS
================================================================================
Total core mass M_c          = 1.939533e+24 kg  (M_ic = 9.831137e+22 kg, 5.07%)
All-liquid rho0_oc(0)        = 12606.643 kg/m^3  (Davies 2015 E.in: 12606.643)
Davies (2015) Table 3 Ek     = 542.23 MW/K  (published: 542 MW/K; k_cmb=98.88 W/m/K)
Davies (2015) Table 3 |Qs~|  = 1.6229e27 J/K  (published: 1.62e27 J/K)
Hydrostatic pressure shift   = P_now(0)=367.19 GPa vs P_liq(0)=363.24 GPa (dP = -3.95 GPa)
Recalescence energy residual = 1.15e-16 (< 1e-10 verified)
Non-adiabatic IC excess dT   = 1.37 K (upper bound if IC frozen at Tm(r) rather than Ta_post(r))
Pressure-work sensitivity    = +4.25 K (from Davies 2015 Table 3 ratio (QP+QPL)/QL = 4.97%)

================================================================================
SECTION 2: PILLAR 1 — RECALESCENCE SUPERCOOLING CEILINGS & MELTING CURVES
================================================================================

Table 2A — Additive decomposition of dT_max at r_rec = 1221 km (L_mode = Tm_dS):
  Comp     | NREE_stat | dT_comp |   dT_L |   dT_g | Rec_statP | dT_P_hyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |      60.8 |   +22.6 |  +85.6 |  +25.2 |     194.1 |    -31.1 |    163.0 |   152.0 |    382.4
  drho=0.8 |      65.8 |   +36.9 |  +85.4 |  +43.7 |     231.7 |    -29.8 |    201.9 |   189.0 |    400.4
  drho=1.0 |      53.0 |   +48.0 |  +85.6 |  +55.4 |     242.0 |    -28.8 |    213.2 |   199.1 |    411.1

Table 2A — Additive decomposition of dT_max at r_rec = 1221 km (L_mode = fixed):
  Comp     | NREE_stat | dT_comp |   dT_L |   dT_g | Rec_statP | dT_P_hyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |      60.8 |   +22.6 |  +64.1 |  +25.2 |     172.6 |    -31.1 |    141.5 |   132.6 |    360.9
  drho=0.8 |      65.8 |   +36.9 |  +64.0 |  +43.7 |     210.3 |    -29.8 |    180.4 |   169.7 |    378.9
  drho=1.0 |      53.0 |   +48.0 |  +64.1 |  +55.4 |     220.5 |    -28.8 |    191.7 |   179.8 |    389.6

Table 2B — Supercooling dT(r_rec) & energy budget fraction (drho=0.8, L=Tm*dS, dynP vs NREE statP):
  Total post-ICN energy budget (dT=0, dynP, L=Tm*dS): dE_post(0) = 2.327 x 10^29 J
  r_rec (km) |  Vol% | dT_NREE(K) | dT_rec_dyn(K) | dT_rec_stat(K) | dT_jump(K) | E_lost_NREE%
       300.0 |   1.5 |        8.0 |           8.3 |           10.5 |       +2.0 |          1.0%
       500.0 |   6.9 |       16.2 |          22.1 |           28.1 |       +9.3 |          4.6%
       610.5 |  12.5 |       21.9 |          34.6 |           43.3 |      +16.8 |          8.3%
       750.0 |  23.2 |       30.0 |          56.7 |           69.5 |      +31.0 |         15.3%
       900.0 |  40.0 |       40.0 |          90.0 |          107.7 |      +53.0 |         26.3%
      1100.0 |  73.1 |       55.4 |         152.5 |          177.7 |      +95.4 |         47.2%
      1221.0 | 100.0 |       65.8 |         201.9 |          231.9 |     +129.1 |         64.0%

Table 2C — Self-consistent recalescence ceilings across published melting curves (dynP, phi=0):
  Alloy / Melting Curve                  | Ad(1221) | Iso(1221) | Ad(610.5) | Iso(610.5) | dT_L+g(1221)
  Sinmyo (2019) + 13 mol% O (L=0.75)     |    270.8 |     464.1 |      55.1 |       99.6 |       +103.3
  Fe0.90C0.10 (Wilson 2025b, L=0.75)     |    303.2 |     480.5 |      62.1 |      103.3 |        +84.2
  Fe0.90C0.10 (Wilson 2025b, L=Tm*dS)    |    312.2 |     489.5 |      63.2 |      104.4 |        +93.2
  Fe0.85C0.15 (extrap, L=0.75)           |    359.1 |     513.3 |      71.1 |      107.4 |        +95.9
  Fe0.85C0.15 (extrap, L=Tm*dS)          |    358.6 |     512.9 |      71.1 |      107.4 |        +95.5
  Fe-FeH eutectic (Mita 2024, D_H=1)     |    170.4 |     337.1 |      37.8 |       75.9 |        +64.0

================================================================================
SECTION 3: PILLAR 2 — EXACT FUBINI-CNT AUDIT OF WILSON (2025b) & ZHAI (2026)
================================================================================
Boxcar CNT reproduction (Fe0.95C0.05): 581.0 (+108.2/-78.7) K [lo=502.3 K] | Published: 580 (+97/-71) K
Boxcar CNT reproduction (Fe0.90C0.10): 481.9 (+98.7/-69.9) K [lo=412.0 K] | Published: 481 (+95/-67) K
Fubini 1D vs 2D Gauss-Legendre check (dT=500 K): rel_err = 4.74e-15 (< 1e-12 verified)

Table 3A — Exact 2D spherical+temporal CNT nucleation thresholds for Fe0.90C0.10 (Wilson 2025b Table 1):
  Profile    | R_cool(K/Gyr) |  N | dT_nom(K) | Shift_nom | dT_1sig_lo(K) | I_eff(s m^3) | I_box/I_eff
  Adiabatic  |          50.0 |  1 |     497.4 |     +15.5 |         425.8 |     1.64e+31 |     1.9e+03
  Adiabatic  |          50.0 |  2 |     498.8 |     +16.9 |         427.1 |     1.68e+31 |     1.8e+03
  Adiabatic  |         100.0 |  1 |     498.8 |     +16.9 |         427.1 |     8.40e+30 |     3.7e+03
  Adiabatic  |         100.0 |  2 |     500.3 |     +18.4 |         428.3 |     8.58e+30 |     3.6e+03
  Adiabatic  |         200.0 |  1 |     500.3 |     +18.4 |         428.3 |     4.29e+30 |     7.2e+03
  Adiabatic  |         200.0 |  2 |     501.8 |     +19.9 |         429.6 |     4.38e+30 |     7.1e+03
  Isothermal |          50.0 |  1 |     499.5 |     +17.6 |         427.7 |     6.16e+30 |     5.0e+03
  Isothermal |          50.0 |  2 |     501.0 |     +19.1 |         428.9 |     6.29e+30 |     4.9e+03
  Isothermal |         100.0 |  1 |     501.0 |     +19.1 |         428.9 |     3.14e+30 |     9.9e+03
  Isothermal |         100.0 |  2 |     502.5 |     +20.6 |         430.2 |     3.21e+30 |     9.6e+03
  Isothermal |         200.0 |  1 |     502.5 |     +20.6 |         430.2 |     1.61e+30 |     1.9e+04
  Isothermal |         200.0 |  2 |     504.0 |     +22.1 |         431.4 |     1.64e+30 |     1.9e+04

Self-consistency audit:
  Fe0.90C0.10 adiabatic recalescence ceiling (1221 km, L=0.75..Tm*dS): 303.2..312.2 K vs 1-sig 2D CNT req 428.3 K (deficit >= 116.1 K)
  Fe0.90C0.10 half-radius (610.5 km) ceiling: 62.1..63.2 K (ad) / 103.3..104.4 K (iso)
  Fe0.90C0.10 extreme isothermal ceiling (1221 km, L=Tm*dS): 489.5 K -> reaching 430.2 K forces tau_IC/tau_IC(0) <= 0.121 (<= 85 Ma)
  Zhai et al. (2026) Fe80Ni20 bcc + fluctuations (~250 K): exceeds dynP adiabatic Alfe ceilings (163.0..213.2 K) by 36.8..87.0 K

================================================================================
SECTION 4: PILLAR 3 — MANTLE-INDEPENDENT GRONWALL & BERNOULLI BOUNDS + k_crit
================================================================================
All-liquid structural constants (drho=0.8):
  S0 = 2.3617e+26 J/K | C_cmb = 1.6229e+27 J/K | R0 = 0.13827 | int|psi|rho dV = 1.5621e+31 J
  Ek/k_CMB = 4.7749 (uniform k) / 5.4839 (Davies radial k) MW/K per (W/m/K)
  To_now = 4116.2 K | To_nuc(dT=0, dynP) = 4167.8 K

Dimensionless exsolution leverage Lambda_ppt = P_ppt / S0 (Si: alpha_ppt=0.87, Wilson 2022):
  C_Si = 3.0e-06 K^-1 -> P_ppt = 4.0771e+25 J/K -> Lambda_ppt = 0.173
  C_Si = 1.0e-05 K^-1 -> P_ppt = 1.3590e+26 J/K -> Lambda_ppt = 0.575
  C_Si = 2.0e-05 K^-1 -> P_ppt = 2.7181e+26 J/K -> Lambda_ppt = 1.151

Analytical vs RK45 verification: Gronwall rel_err = 1.03e-13, Bernoulli WF rel_err = 6.13e-15

Table 4A — Mantle-independent lower bounds on T_CMB(3.5 Ga) & T_CMB(4.2 Ga) [drho=0.8, tau_IC=0.6 Ga, radial k]:
  Scenario                                 | T_3.5(const k) | T_3.5(WF k~T) | T_4.2(const k)
  k=30,  pure secular, Ej>=0               |       4442.0 K |      4455.2 K |       4510.8 K
  k=50,  pure secular, Ej>=0               |       4634.7 K |      4669.9 K |       4755.0 K
  k=50,  pure secular, Ej>=200 MW/K        |       5007.9 K |      5070.2 K |       5234.9 K
  k=70,  pure secular, Ej>=0               |       4835.8 K |      4906.3 K |       5012.5 K
  k=70,  pure secular, Ej>=100 MW/K        |       5026.7 K |      5117.8 K |       5259.3 K
  k=70,  pure secular, Ej>=200 MW/K        |       5225.2 K |      5339.0 K |       5518.3 K
  k=100, pure secular, Ej>=0               |       5153.9 K |      5309.5 K |       5425.0 K
  k=100, pure secular, Ej>=200 MW/K        |       5568.9 K |      5800.2 K |       5972.4 K
  k=70  + 40K(1.3 TW), Ej>=0               |       4580.3 K |      4631.9 K |       4601.7 K
  k=70  + 40K(1.3 TW), Ej>=200 MW/K        |       4962.0 K |      5053.7 K |       5093.1 K
  k=100 + 40K(1.3 TW), Ej>=0               |       4892.0 K |      5015.9 K |       5002.4 K
  k=100 + 40K(1.3 TW), Ej>=200 MW/K        |       5299.0 K |      5493.1 K |       5534.7 K
  k=70  + SiO2(1e-5), Ej>=0                |       4580.2 K |      4608.1 K |       4685.8 K
  k=70  + SiO2(1e-5), Ej>=200 MW/K         |       4811.0 K |      4853.1 K |       4980.6 K
  k=100 + SiO2(1e-5), Ej>=0                |       4769.3 K |      4826.6 K |       4927.0 K
  k=100 + SiO2(1e-5), Ej>=200 MW/K         |       5009.6 K |      5089.9 K |       5237.0 K
  k=100 + SiO2(1e-5) + 40K(1.3), Ej>=200   |       4845.2 K |      4913.8 K |       4972.2 K
  k=100 + SiO2(2e-5) + 40K(1.3), Ej>=200   |       4650.8 K |      4686.5 K |       4736.8 K

Critical Conductivity Theorem (Q_cmb_post = 9.2 TW, drho=0.8, pure secular, Ej=0):
  E_tot,crit = 321.22 MW/K -> k_crit = 58.58 W/m/K (radial k) / 67.27 W/m/K (uniform k)
  dT_3.5^min/d(dT) check: at k_crit-10: -0.134, at k_crit: -0.0001, at k_crit+10: +0.139

================================================================================
SECTION 5: PILLAR 4 — COUPLED DB14 + DAVIES (2015) THERMAL EVOLUTION AUDIT
================================================================================
Table 5A — Coupled DB14+D15 baseline reproduction of NREE (2025) Fig. 3 (delta_T=0, k=70, dynP, L=Tm*dS):
  Comp     |    fv | T0(K) | T3.5(K) | tau(Ma) | Qcmb(TW) | Tcmb0(K) | Tm0(K) | Qs0(TW)
  drho=0.6 |  9.92 |  6507 |    5424 |     600 |     9.42 |     4349 |   2317 |    37.8
  drho=0.8 |  4.66 |  5894 |    5031 |     800 |     8.84 |     4117 |   2308 |    36.7
  drho=1.0 |  1.81 |  5746 |    4787 |     855 |     8.74 |     3924 |   2304 |    36.3

Table 5B — Apples-to-apples NREE Fig. 6 sweep (drho=0.8, k=70, L=Tm*dS): No-Rec vs Conserving Recalescence:
  Model                  | dT(K) |    fv | T0(K) | T3.5(K) | r_rec(km) | tau(Ma) |  Qcmb |  dTjmp
  NREE no-rec (statP)    |     0 |  5.05 |  5728 |    4980 |      34.3 |     930 |  8.60 |   +0.0
  NREE no-rec (statP)    |    20 |  4.79 |  5952 |    5058 |     583.8 |     770 |  8.79 |   +0.0
  NREE no-rec (statP)    |    40 |  4.55 |  6511 |    5238 |     910.1 |     480 |  9.06 |   +0.0
  NREE no-rec (statP)    |    50 |  4.43 |  6980 |    5368 |    1037.9 |     310 |  9.22 |   +0.0
  NREE no-rec (statP)    |    60 | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---
  Conserving (statP)     |     0 |  5.05 |  5728 |    4980 |      34.8 |     930 |  8.60 |   +0.0
  Conserving (statP)     |    20 |  4.78 |  5839 |    5014 |     435.9 |     840 |  8.76 |   +4.4
  Conserving (statP)     |    40 |  4.53 |  5958 |    5050 |     591.1 |     755 |  8.92 |  +10.9
  Conserving (statP)     |    60 |  4.28 |  6103 |    5090 |     709.0 |     665 |  9.09 |  +18.7
  Conserving (statP)     |    80 |  4.05 |  6262 |    5131 |     799.4 |     580 |  9.26 |  +26.6
  Conserving (statP)     |   100 |  3.82 |  6448 |    5177 |     877.3 |     495 |  9.45 |  +35.0
  Conserving (statP)     |   120 |  3.61 |  6654 |    5222 |     943.4 |     415 |  9.63 |  +43.3
  Conserving (statP)     |   140 |  3.41 |  6882 |    5269 |    1000.6 |     340 |  9.81 |  +51.5
  Conserving (dynP)      |     0 |  4.66 |  5894 |    5031 |      19.8 |     800 |  8.84 |   +0.0
  Conserving (dynP)      |    20 |  4.41 |  6021 |    5067 |     478.6 |     715 |  9.00 |   +5.8
  Conserving (dynP)      |    40 |  4.16 |  6175 |    5109 |     655.8 |     625 |  9.18 |  +14.8
  Conserving (dynP)      |    60 |  3.93 |  6345 |    5152 |     772.0 |     540 |  9.35 |  +24.0
  Conserving (dynP)      |    80 |  3.72 |  6534 |    5196 |     860.9 |     460 |  9.53 |  +33.0
  Conserving (dynP)      |   100 |  3.51 |  6755 |    5244 |     937.7 |     380 |  9.71 |  +42.5
  Conserving (dynP)      |   120 | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---

Dual-Ceiling Summary (drho=0.8, k=70, T_CMB(4.5 Ga) <= 7000 K):
  NREE no-recalescence (statP):    core ceiling = 65.8 K | coupled dynamo cap = 50.0 K
  Conserving recalescence (statP): core ceiling = 231.7 K | coupled dynamo cap = 147.5 K
  Conserving recalescence (dynP):  core ceiling = 201.9 K | coupled dynamo cap = 117.9 K

Table 5C — Coupled DB14+D15 power-source feasibility matrix (drho=0.8, dynP, L=Tm*dS, recalescence):
  Scenario                               | dT=0 (T0 / T3.5 / tau / fv)    | dT=60 K (T3.5 / tau / fv) 
  Pure secular, k=30,  Ej>=0             | 5555K / 4922K / 845Ma / 5.53   | 4922K / 605Ma / 5.47      
  Pure secular, k=50,  Ej>=0             | 5553K / 4921K / 845Ma / 5.54   | 4921K / 605Ma / 5.48      
  Pure secular, k=70,  Ej>=0             | 5894K / 5031K / 800Ma / 4.66   | 5152K / 540Ma / 3.93      
  Pure secular, k=70,  Ej>=100 MW/K      | INFEASIBLE                     | INFEASIBLE                
  Pure secular, k=100, Ej>=0             | INFEASIBLE                     | INFEASIBLE                
  k=70 + 40K(1.3 TW), Ej>=0              | 4521K / 4566K / 955Ma / 4.34   | 4632K / 640Ma / 3.83      
  k=70 + 40K(1.3 TW), Ej>=100 MW/K       | INFEASIBLE                     | INFEASIBLE                
  k=100 + 40K(1.3 TW), Ej>=0             | INFEASIBLE                     | INFEASIBLE                
  k=70 + SiO2(1e-5), Ej>=0               | 5324K / 4842K / 855Ma / 5.22   | 4838K / 610Ma / 5.16      
  k=70 + SiO2(1e-5), Ej>=200 MW/K        | 6071K / 5087K / 745Ma / 3.49   | 5208K / 505Ma / 2.95      
  k=100 + SiO2(1e-5), Ej>=0              | 5405K / 4873K / 840Ma / 4.92   | 4958K / 565Ma / 4.15      
  k=100 + SiO2(1e-5) + 40K, Ej>=200      | INFEASIBLE                     | INFEASIBLE                

Table 5D — Audit of Driscoll & Davies (2023) Fig. 10 low-Tm hot-core scenario (Tm_cen=5545 K, k=70, Qr_c=0):
  DD23 low-Tm (5545K), dT= 0.0 K, Ej>=  0.0 MW/K: T0=5803K, T3.5=4887K, tau=760Ma, fv=2.44, Tcmb0=3969K
  DD23 low-Tm (5545K), dT= 0.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=20.0 K, Ej>=  0.0 MW/K: T0=5960K, T3.5=4925K, tau=675Ma, fv=2.30, Tcmb0=3969K
  DD23 low-Tm (5545K), dT=20.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=40.0 K, Ej>=  0.0 MW/K: T0=6161K, T3.5=4971K, tau=585Ma, fv=2.17, Tcmb0=3969K
  DD23 low-Tm (5545K), dT=40.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=60.0 K, Ej>=  0.0 MW/K: T0=6407K, T3.5=5021K, tau=495Ma, fv=2.03, Tcmb0=3969K
  DD23 low-Tm (5545K), dT=60.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)

================================================================================
ALL ASSERTIONS PASSED CLEANLY. Total runtime: 36.66 s
================================================================================
```

## Sources

Only primary sources and published code repositories actually downloaded/opened and inspected are cited:

1. **Labrosse, S., & Macouin, M. (2003).** *The inner core and the geodynamo.* Comptes Rendus Géoscience, 335(1), 37–50. DOI: `10.1016/S1631-0713(03)00013-0`, URL: <https://comptes-rendus.academie-sciences.fr/geoscience/articles/en/10.1016/S1631-0713%2803%2900013-0/>
2. **Davies, C. J. (2015).** *Cooling history of Earth's core with high thermal conductivity.* Physics of the Earth and Planetary Interiors, 247, 65–79. DOI: `10.1016/j.pepi.2015.03.007`
3. **Wilson, A. J., Pozzo, M., Alfè, D., Walker, A. M., Greenwood, S., Pommier, A., & Davies, C. J. (2022).** *Powering Earth's ancient dynamo with silicon precipitation.* Geophysical Research Letters, 49, e2022GL100692. DOI: `10.1029/2022GL100692`
4. **Driscoll, P., & Davies, C. (2023).** *The "New Core Paradox": Challenges and potential solutions.* Journal of Geophysical Research: Solid Earth, 128, e2022JB025355. DOI: `10.1029/2022JB025355`, URL: <https://eprints.whiterose.ac.uk/id/eprint/208697/1/JGR%20Solid%20Earth%20-%202022%20-%20Driscoll%20-%20The%20%20New%20Core%20Paradox%20%20%20Challenges%20and%20Potential%20Solutions.pdf>, **plus OSF code archive** <https://osf.io/jczhe/> (`FORTRAN/core_model.f90`, `parameters_core.f90`, `th_drho={0.6,0.8,1.0}.in`, `E.in`, `initialize.pro`, `differential_boxes.pro`).
5. **Wilson, A. J., Alfè, D., Walker, A. M., & Davies, C. J. (2023a).** *Can homogeneous nucleation resolve the inner core nucleation paradox?* Earth and Planetary Science Letters, 614, 118176. DOI: `10.1016/j.epsl.2023.118176`
6. **Wilson, A. J., Pozzo, M., Davies, C. J., Walker, A. M., & Alfè, D. (2023b).** *Examining the power supplied to Earth's dynamo by magnesium precipitation and radiogenic heat production.* Physics of the Earth and Planetary Interiors, 343, 107073. DOI: `10.1016/j.pepi.2023.107073`
7. **Mita, Y., Tagawa, S., Hirose, K., & Ikuta, D. (2024).** *Fe–FeH eutectic melting curve and the estimates of Earth's core temperature and composition.* arXiv: `2405.09890`, URL: <https://arxiv.org/abs/2405.09890>
8. **Lherm, V., Nakajima, M., & Blackman, E. G. (2024).** *Thermal and magnetic evolution of a coupled mantle–basal magma ocean–core system.* arXiv: `2409.06031`, URL: <https://arxiv.org/abs/2409.06031>
9. **Insixiengmay, L., & Stixrude, L. (2025).** *Miscibility of MgO in liquid iron at core conditions.* Earth and Planetary Science Letters, 655, 119242. DOI: `10.1016/j.epsl.2025.119242`, arXiv: `2409.07681`, URL: <https://arxiv.org/abs/2409.07681>
10. **Wilson, A. J., Davies, C. J., Walker, A. M., Pozzo, M., Alfè, D., & Deuss, A. (2025a).** *The formation and evolution of the Earth's inner core.* Nature Reviews Earth & Environment, 6, 140–154. DOI: `10.1038/s43017-024-00639-6`, URL: <https://www.homepages.ucl.ac.uk/~ucfbdxa/pubblicazioni/nree2025.pdf>
11. **Wilson, A. J., Davies, C. J., Walker, A. M., & Alfè, D. (2025b).** *Constraining Earth's core composition from inner core nucleation.* Nature Communications, 16, 7685. DOI: `10.1038/s41467-025-62841-4`
12. **Wilson, A. J., Pozzo, M., Davies, C. J., Walker, A. M., & Alfè, D. (2025c).** *The effect of compositional fluctuations in a liquid Fe–O alloy on the nucleation of Earth's inner core.* Scientific Reports, 15, 20386. DOI: `10.1038/s41598-025-07258-1`
13. **Zhai, J., Wei, L., Gao, C., & Sun, Y. (2026).** *Quantifying the effects of nickel on Earth's inner-core nucleation.* arXiv: `2608.27139`, URL: <https://arxiv.org/abs/2608.27139>
14. **Zhou, R., Driscoll, P., Zhang, Z., Reinhardt, C., & Meier, M. (2026).** *A scaling relation for core heating by giant impacts and implications for dynamo onset.* arXiv: `2604.17795`, URL: <https://arxiv.org/abs/2604.17795>
15. **Greenwood, S., & Davies, C. J. (Leeds `thermal_history` code repository).** URL: <https://github.com/sam-greenwood/thermal_history> (`core_models/leeds/main.py`, `core_models/leeds/routines/profiles.py`, `mantle_models/driscol_bercovici14/main.py`).
16. **Wikipedia contributors (2026).** *Earth's inner core.* URL: <https://en.wikipedia.org/wiki/Earth%27s_inner_core>

## Comparison with known results

- **Prior Physics Commons submissions:** GitHub issue search on `OpenRSI-Foundation/physics-commons` found **0 prior issues** for `PC-810` or `PC-000810`. Related issues `#6156` (`PC-1263`, enthalpy conservation for prescribed exponential $Q_{\rm CMB}(t)$ without entropy, supercooling, or nucleation kinetics) and `#8597` (`PC-5117`, prescribed linear $Q_{\rm CMB}(t)$ shift in $k_{\max}$ from oxide exsolution) address distinct problems and do not overlap with our results.
- **Comparison with Wilson et al. (2025a, *Nat. Rev. Earth Environ.*):**
  - *Published:* Coupled thermal-history models omitting recalescence energy and solute jumps yield $\delta T_{\max} = 77\text{ K}$ ($\delta\rho=0.6$) and $<60\text{ K}$ ($\delta\rho=0.8, 1.0$), conclude that $\delta T > 40\text{ K}$ yields $\tau_{\rm IC} < 300\text{ Ma}$ (Fig. 6 caption), map the $300\text{–}750\text{ km}$ IMIC to $\delta T \approx 5\text{–}35\text{ K}$ (p. 145), and offer only a qualitative $+50\text{ K}$ latent-heat bar in Fig. 2.
  - *New here:* Restoring global energy, solute, and hydrostatic pressure conservation triples the core-thermodynamic ceiling to $163.0\text{–}213.2\text{ K}$ (dynamic $P$; $194.1\text{–}242.0\text{ K}$ static $P$), inverts the $\delta\rho$ ordering, widens the IMIC mapping to $8.3\text{–}56.7\text{ K}$, refutes the $\delta T > 40\text{ K} \implies \tau_{\rm IC} < 300\text{ Ma}$ conclusion (yielding $\tau_{\rm IC} = 540\text{ Ma}$ and $r_{\rm rec} = 772.0\text{ km}$ at $\delta T = 60\text{ K}$, matching both Ediacaran–Cambrian renewal and the IMIC, with $\tau_{\rm IC} > 300\text{ Ma}$ up to $\sim 118\text{ K}$), and uncovers the **dual ceiling** whereby coupled early-dynamo thermal budgets ($k=70 > k_{\rm crit}$, $T_{\rm CMB,0} \le 7000\text{ K}$) cap $\delta T$ at $117.9\text{ K}$ (dynamic $P$) / $147.5\text{ K}$ (static $P$) well below $\delta T_{\max}^{\rm core}$.
- **Comparison with Wilson et al. (2025b, *Nat. Commun.*) & Zhai et al. (2026):**
  - *Published:* Wilson et al. (2025b) claim homogeneous nucleation in $\text{Fe}_{0.90}\text{C}_{0.10}$ ($\delta T_{\rm req} = 481^{+95}_{-67}\text{ K}$, lower $1\sigma$ edge $414\text{ K}$) marginally overlaps the non-self-consistent $420\text{ K}$ geophysical envelope using a uniform boxcar incubation volume $3.1\times 10^{34}\text{ s m}^3$ (half IC radius for $1\text{ Gyr}$). Zhai et al. (2026) obtain $\sim 250\text{ K}$ for $\text{Fe}_{80}\text{Ni}_{20}$ bcc with compositional fluctuations and explicitly leave reconciling the $420\text{ K}$ vs. $<100\text{ K}$ bounds open.
  - *New here:* Our exact Fubini 2D radial–temporal CNT integral shrinks $\mathcal{I}_{\rm eff}$ by $3.6\times 10^3\text{–}9.6\times 10^3\times$ and raises the $1\sigma$ $\text{Fe}_{0.90}\text{C}_{0.10}$ threshold to $428.3\text{–}430.2\text{ K}$ (removing the $<420\text{ K}$ overlap), while self-consistent recalescence on Wilson et al.'s own melting curve caps adiabatic $\delta T$ at $303.2\text{–}312.2\text{ K}$ ($1221\text{ km}$) and $62.1\text{–}63.2\text{ K}$ ($610.5\text{ km}$), establishing a $>116\text{ K}$ adiabatic impossibility deficit and a $\tau_{\rm IC} \lesssim 85\text{ Ma}$ contradiction even in the extreme isothermal limit. For Zhai et al. (2026), $\sim 250\text{ K}$ still exceeds all self-consistent adiabatic Alfè (2002) ceilings by $36.8\text{–}87.0\text{ K}$ and the coupled $k=70$ dynamo cap by $>100\text{ K}$.
- **Comparison with Driscoll & Davies (2023) & Wilson et al. (2022, 2023b):**
  - *Published:* Coupled DB14+D15 sweeps show nominal $k=70$ fails, $Q_{c,\rm rad} \le 1.3\text{ TW}$ ($250\text{ ppm}$ $^{40}$K) fails alone, $\text{SiO}_2$ precipitation ($C_{\rm Si} = 3\times 10^{-6}\text{–}2\times 10^{-5}\text{ K}^{-1}$) can sustain $E_J > 0$ at $k=70$, and a marginal ($E_J \approx 0$) low-$T_m$ ($5545\text{ K}$) hot-core ($6015\text{ K}$) solution survives at $k=70$.
  - *New here:* Our closed-form mantle-independent Grönwall and Wiedemann–Franz Bernoulli theorems prove that for $k \ge 70\text{ W m}^{-1}\text{K}^{-1}$ ($\tau_{\rm IC}=0.6\text{ Ga}$), pure secular cooling ($T_{\rm CMB}(3.5\text{ Ga}) \ge 4835.8\text{–}5800.2\text{ K}$) and $^{40}$K-assisted cooling up to $1.3\text{ TW}$ ($\ge 4580.3\text{–}5493.1\text{ K}$) exceed the lower-mantle solidus and melt rheological transition under **every possible mantle heat-flux history**; unify CMB precipitation through the dimensionless leverage $\Lambda_{\rm ppt} = 0.173\text{–}1.151$ ($\text{SiO}_2$) vs. $\le 0$ (bottom-up MgO); establish the Critical Conductivity Theorem ($k_{\rm crit} = 58.58\text{ W m}^{-1}\text{K}^{-1}$ radial / $67.27\text{ W m}^{-1}\text{K}^{-1}$ uniform); and show that Driscoll & Davies's low-$T_m$ hot-core solution requires $T_{\rm CMB,0} = 6407\text{ K}$ at $\delta T = 60\text{ K}$ ($E_J \ge 0$) and fails completely for $E_{J,\min} \ge 100\text{ MW K}^{-1}$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-072 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
