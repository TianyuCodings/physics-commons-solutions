## Result

Within the standard coupled 1D hydrostatic, energy–entropy, and classical nucleation theory (CNT) framework of Davies (2015), Greenwood, Davies & Mound (2021), Driscoll & Davies (2023), and Wilson et al. (2025a,b), we establish four quantitative improvements to the published record on Earth's inner-core nucleation (ICN) supercooling $\delta T$, inner-core age $\tau_{\rm IC}$, and early geodynamo power budget—reconciling both the Leeds `thermal_history` / Wilson et al. (2025a) Review baseline and the Davies (2015) `th_drho` baseline, explicitly testing incomplete latent-heat redistribution across mushy-zone recalescence ($\eta \in [0, 1]$), and stating all thermal-floor and joint seismic/age conclusions strictly within the regimes verified by calculation:

1. **Reconciled baseline with Wilson et al. (2025a) Review and energy-/solute-conserving two-zone incomplete latent-heat redistribution ($\eta \in [0, 1]$):**
   - **Baseline reconciliation (Davies 2015 vs. Wilson et al., 2025a / Leeds `thermal_history`):** The static no-recalescence ceiling discrepancy at $\delta\rho = 0.6\text{ g cm}^{-3}$ ($60.9\text{ K}$ in Davies 2015 `th_drho=0.6.in` vs. $77\text{ K}$, $T_{\rm CMB}(0) = 4360\text{ K}$ in Wilson et al., 2025a, p. 145) is reconciled step-by-step from the opened Leeds `thermal_history` codebase (`davies_greenwood21_params.py`, `routines/profiles.py`): replacing Davies's 4th-order Alfè melting curve with the Leeds 3rd-order Alfè fit adds $+51.6\text{ K}$ ($112.4\text{ K}$), switching static $P(r)$ from $P_{\rm now}$ to all-liquid $P_{\rm liq}(r)$ ($\Delta P = 31.90\text{ GPa}$) shifts it by $-32.6\text{ K}$ ($79.8\text{ K}$), switching to the Leeds universal cubic adiabat ($f_{\rm ad}(1221\text{ km}) = 0.96383$) shifts it by $-2.5\text{ K}$ ($77.3\text{ K}$, $T_{\rm CMB}(0) = 4303\text{ K}$), and using the `davies_greenwood21_params.py` Si chemical potentials shifts it by $+1.7\text{ K}$ (**$79.0\text{ K}$**, $T_{\rm CMB}(0) = 4371\text{ K}$). In coupled DB14 evolution ($k = 70\text{ W m}^{-1}\text{K}^{-1}$, $L = 750\text{ kJ kg}^{-1}$, static $P_{\rm liq}$), this reconciled Leeds no-recalescence baseline reproduces **both** Wilson et al.'s successful history at $\delta T = 77\text{ K}$ for $\delta\rho = 0.6$ ($r_{\rm sc} = 1204.6\text{ km}$, $\tau_{\rm IC} = 25\text{ Ma}$, $T_{\rm CMB}(0) = 4383\text{ K}$) **and** their published $\delta T > 40\text{ K} \implies \tau_{\rm IC} < 300\text{ Ma}$ collapse across all three compositions at $\delta T = 50\text{ K}$ ($\tau_{\rm IC} = 290, 298\,[1\text{ Myr}], 285\text{ Ma}$ for $\delta\rho = 0.6, 0.8, 1.0$) and $\delta T = 60\text{ K}$ ($\tau_{\rm IC} = 200, 170, 125\text{ Ma}$). Because Wilson et al. (2025a, p. 149) explicitly acknowledge that rapid-growth latent heat and gravitational energy release are omitted in their Fig. 6, we treat the results below as **extending** (rather than correcting an unacknowledged error in) their baseline.
   - **Complete core-wide redistribution as an explicit end-member assumption ($\eta = 1$) vs. purely local mushy freezing ($\eta = 0$):** With $L/c_p = 1049.0\text{ K}$ ($L = 750\text{ kJ kg}^{-1}$) to $1401.2\text{ K}$ ($L = T_m\Delta S$), purely local adiabatic recalescence solidifies only $f_{s,\rm center} = c_p\,\delta T/L = 9.5\text{–}19.1\%$ ($L=750$) or $7.1\text{–}14.3\%$ ($L=T_m\Delta S$) at $\delta T = 100\text{–}200\text{ K}$—and only **$\bar f_s = 1.0\text{–}2.6\%$** averaged over the quadratically supercooled sphere $r \le r_{\rm sc}$ (leaving **$97.4\text{–}99.0\%$ trapped melt**). Because conductive heat export over $300\text{–}1221\text{ km}$ requires $\tau_{\rm cond} = r^2/(\pi^2\kappa_{\rm th}) = 37.8\text{–}626.2\text{ Myr}$ ($k = 70\text{ W m}^{-1}\text{K}^{-1}$, diffusion length only $0.16\text{–}4.91\text{ km}$ in $10^2\text{–}10^5\text{ yr}$) and viscous compaction requires $R_{\rm ic}/V_D \approx 35.2\text{ Myr}$ (Lasbleis, Kervazo & Choblet, 2020), core-wide redistribution within $10^2\text{–}10^5\text{ yr}$ leaving $\le 10\%$ trapped melt is an **unproven convective/slurry upper end-member ($\eta = 1$)**, not an established result.
   - **Two-zone sensitivity across $\eta \in [0, 1]$:** Introducing the fast-phase outer-core heat/solute export efficiency $\eta \in [0, 1]$ with self-consistent mush density and hydrostatic pressure shows continuous monotonic sensitivity on both baselines. On the reconciled Leeds baseline ($\delta\rho = 0.8$, $L = 750\text{ kJ kg}^{-1}$, $P_{\rm liq}$), as $\eta$ varies over $\{0.00, 0.25, 0.50, 0.75, 1.00\}$:
     - the core-thermodynamic supercooling ceiling $\delta T_{\max}(r_{\rm rapid}=1221\text{ km})$ rises from **$71.8\text{ K}$** ($\bar f_s = 2.3\%$, $r_{\rm eq} = 345.5\text{ km}$) $\to 107.5 \to 142.7 \to 177.3 \to$ **$211.4\text{ K}$** ($212.9\text{ K}$ with equilibrated IC; $206.5\text{ K}$ on dynamic $P$, $195.9\text{ K}$ at $\phi = 10\%$; on Davies 2015 `dynP` $L=T_m\Delta S$: **$43.7 \to 84.1 \to 123.6 \to 162.5 \to 200.6\text{ K}$**, or $201.9\text{ K}$ equilibrated);
     - the rapidly frozen/mushy radius at $\delta T = 60\text{ K}$ shrinks from **$1085.4\text{ km}$** ($\eta=0$) $\to 911.4 \to 824.4 \to 766.7 \to$ **$724.0\text{ km}$** ($\eta=1$; on Davies 2015 `dynP`: $>1221 \to 1046.3 \to 904.7 \to 823.5 \to 768.1\text{ km}$);
     - the seismic innermost-inner-core (IMIC, $300\text{–}750\text{ km}$) supercooling window widens smoothly from **$5.6\text{–}32.1\text{ K}$** ($\eta=0$, matching Wilson et al.'s $5\text{–}35\text{ K}$) $\to 6.2\text{–}40.5 \to 6.7\text{–}48.8 \to 7.2\text{–}57.0 \to$ **$7.8\text{–}65.3\text{ K}$** ($\eta=1$, $P_{\rm liq}$; $6.7\text{–}60.5\text{ K}$ on Leeds `dynP`; $8.3\text{–}56.5\text{ K}$ [$56.7\text{ K}$ equilibrated] on Davies 2015 `dynP`).
   - **Two late-time age fates under incomplete redistribution:** If the trapped mush subsequently freezes and compacts to $\phi_{\rm now} \le 10\%$ by the present day (**Fate A**, required by seismic observations), global energy conservation still yields $\tau_{\rm IC}(60\text{ K}) = 575\text{–}695\text{ Ma}$ across all $\eta \in [0, 1]$ on reconciled Leeds ($\delta\rho=0.8$, $k=70$) for $\delta T \le \delta T_{\max}(\eta)$. Only if the trapped melt never releases its residual latent/gravitational energy (**Fate B**, leaving $\phi_{\rm now} = 1 - \bar f_s \gg 10\%$) does $\tau_{\rm IC}(60\text{ K})$ collapse continuously from $575\text{–}675\text{ Ma}$ ($\eta=1$) down to **$220\text{–}230\text{ Ma}$** ($\eta=0$; and further to $170\text{–}185\text{ Ma}$ in the `no-recalescence` baseline that additionally omits outer-shell compositional depression in $C_r$, matching Leeds `use_new_Cr = False`).

2. **Refutation of homogeneous $\text{Fe}_{0.90}\text{C}_{0.10}$ nucleation (Wilson et al., 2025b) and tightening of the $\text{Fe}_{80}\text{Ni}_{20}$ bcc pathway (Zhai et al., 2026) via Fubini 2D spherical+temporal CNT integration:**
   - Reducing the 2D radial–temporal CNT nucleation integral over a cooling spherical core by Fubini's theorem to a single 1D integral (verified against 2D Gauss–Legendre quadrature to relative error $4.61\times 10^{-15}$) shrinks the effective incubation spacetime volume $\mathcal{I}_{\rm eff}$ from Wilson et al.'s uniform boxcar $3.1\times 10^{34}\text{ s m}^3$ by **$3.6\times 10^3\times$** (adiabatic, $R_{\rm cool}=100\text{ K Gyr}^{-1}$, $N=2$) to **$9.6\times 10^3\times$** (isothermal). This raises $\delta T_{\rm req}(\text{Fe}_{0.90}\text{C}_{0.10})$ from $481.9\text{ K}$ (published $481\text{ K}$) to **$500.3\text{ K}$** (adiabatic) / **$502.5\text{ K}$** (isothermal), and raises the $1\sigma$ $h_f$ lower edge from $412.0\text{ K}$ (published $414\text{ K}$) to **$428.3\text{ K}$** (adiabatic) / **$430.2\text{ K}$** (isothermal)—removing the reported $<420\text{ K}$ overlap even without self-consistency.
   - Evaluated self-consistently on Wilson et al.'s own $\text{Fe}_{0.90}\text{C}_{0.10}$ melting curve, even under the **optimistic $\eta = 1$ full-redistribution end-member**, the full-core ($1221\text{ km}$) adiabatic ceiling is only **$303.1\text{–}312.2\text{ K}$** (dropping to **$182.4\text{ K}$** at $\eta = 0$)—at least **$116.2\text{ K}$ below** the $1\sigma$ lower edge ($428.3\text{ K}$)—and at the half-radius $610.5\text{ km}$ assumed in their boxcar volume, the ceiling is only **$62.0\text{–}63.2\text{ K}$** (adiabatic) / **$103.2\text{–}104.4\text{ K}$** (isothermal). Incomplete redistribution ($\eta < 1$) strictly increases this impossibility deficit.
   - Zhai et al. (2026)'s $\text{Fe}_{80}\text{Ni}_{20}$ bcc threshold ($\sim 250\text{ K}$) still exceeds all adiabatic Alfè (2002) dynamic-$P$ ceilings even at $\eta = 1$ ($163.0\text{–}213.2\text{ K}$ Davies 2015; $171.1\text{–}228.4\text{ K}$ Leeds $L=750$; $185.0\text{–}233.5\text{ K}$ Leeds $L=T_m\Delta S$), and exceeds them by $>170\text{ K}$ at $\eta = 0$.

3. **Age-conditional pre-ICN Grönwall & Wiedemann–Franz Bernoulli lower bounds on $T_{\rm CMB}(3.5\text{ Ga})$, exsolution leverage $\Lambda_{\rm ppt}$, and the Critical Conductivity Theorem:**
   - **Conditional on any specified inner-core age $\tau_{\rm IC}$** (which itself depends on post-ICN mantle heat flow), the pre-ICN core entropy inequality over $s \in [\tau_{\rm IC}, t_{\rm pm}]$ is independent of the pre-ICN mantle heat-flux trajectory $Q_{\rm CMB}(s)$ and integrates analytically to exact lower bounds on $T_{\rm CMB}(t_{\rm pm})$ for both constant $k$ (Grönwall ODE, verified against RK45 to $1.03\times 10^{-13}$) and Wiedemann–Franz $k \propto T$ (Bernoulli ODE, verified to $6.98\times 10^{-15}$).
   - **Explicit dependence on $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$ (Davies 2015 $\delta\rho=0.8$, radial $k$):** Because $T_{\rm CMB}^{\min}(3.5\text{ Ga})$ decreases monotonically with $\tau_{\rm IC}$, early-core floors do **not** exceed the $\sim 4500\text{ K}$ lower-mantle rheological melt transition for every mantle history unless $\tau_{\rm IC} < \tau_{\rm IC}^*(4500\text{ K})$:
     - For $k = 70\text{ W m}^{-1}\text{K}^{-1} + 1.3\text{ TW}$ $^{40}$K ($250\text{ ppm}$ upper limit, Wilson et al., 2023b) at marginal $E_J \ge 0$, the constant-$k$ floor falls from **$4601.4\text{ K}$** ($\tau_{\rm IC}=0.5\text{ Ga}$) and **$4580.3\text{ K}$** ($0.6\text{ Ga}$) to **$4499.4\text{ K}$** ($1.0\text{ Ga}$) and **$4406.5\text{ K}$** ($1.5\text{ Ga}$), crossing $4500\text{ K}$ at **$\tau_{\rm IC}^* = 1.00\text{ Ga}$** (WF: $1.16\text{ Ga}$).
     - By contrast, the floor remains strictly above $4500\text{ K}$ across **all** $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$ (all mantle histories yielding $\tau_{\rm IC} \le 1.5\text{ Ga}$) for pure secular cooling at $k = 70, E_J \ge 0$ ($4860.7 \to 4617.8\text{ K}$, $\tau_{\rm IC}^* = 2.00\text{ Ga}$), for $k = 70 + 1.3\text{ TW}$ $^{40}$K with realistic $E_J \ge 200\text{ MW K}^{-1}$ ($4998.8 \to 4655.1\text{ K}$, $\tau_{\rm IC}^* = 2.02\text{ Ga}$), and for $k = 100 + 1.3\text{ TW}$ $^{40}$K even at $E_J \ge 0$ ($4925.9 \to 4610.0\text{ K}$, $\tau_{\rm IC}^* = 1.90\text{ Ga}$). All floors remain conditional on the assumed present-day $T_{\rm CMB}$ (a lower-liquidus Fe–H/C core shifts floors proportionally downward).
   - CMB $\text{SiO}_2$ exsolution ($C_{\rm Si} = 3\times 10^{-6}\text{–}2\times 10^{-5}\text{ K}^{-1}$, Wilson et al., 2022) adds dimensionless entropy leverage $\Lambda_{\rm ppt} = \mathbf{0.173, 0.575, 1.151}$, reducing $\tau_{\rm IC}^*(4500\text{ K})$ at $k=70, E_J\ge 0$ from $2.00\text{ Ga}$ to $1.14\text{ Ga}$ (at $C_{\rm Si}=10^{-5}\text{ K}^{-1}$); bottom-up MgO exsolution (Insixiengmay & Stixrude, 2025) yields $\Lambda_{\rm MgO}^{\rm eff} \le 0$.
   - The **Critical Conductivity Theorem** gives the exact sign-flip threshold of $\partial T_{\rm CMB}^{\min}/\partial \delta T$ at $E_{\rm tot,crit} = (S_{\rm eff}/C_{\rm cmb})(\bar Q_{\rm CMB}^{\rm post}/T_o^{\rm nuc})$: at $\bar Q_{\rm CMB}^{\rm post} = 9.2\text{ TW}$ ($E_J = 0$), **$k_{\rm crit} = 58.58\text{ W m}^{-1}\text{K}^{-1}$** (Davies radial $k$) / **$67.27\text{ W m}^{-1}\text{K}^{-1}$** (Davies uniform $k$) and **$75.94\text{ W m}^{-1}\text{K}^{-1}$** (Leeds uniform $k$).

4. **Coupled DB14 dual-ceiling audit, exact joint IMIC + age supercooling intervals, and early-dynamo feasibility:**
   - **Dual ceiling confirmed across both baselines ($\delta\rho=0.8$, $k=70$, $T_{\rm CMB}(4.5\text{ Ga}) \le 7000\text{ K}$, $\eta=1$):** On Davies (2015) where $k = 70 > k_{\rm crit} = 67.27\text{ W m}^{-1}\text{K}^{-1}$, the coupled $7000\text{ K}$ early-dynamo cap tightly restricts supercooling to **$\delta T_{\max}^{\rm dyn} = 118.0\text{ K}$** (`dynP`, vs. $201.9\text{ K}$ core ceiling) and **$147.9\text{ K}$** (`statP`, vs. $231.9\text{ K}$ core ceiling). On Reconciled Leeds where $k = 70 < k_{\rm crit} = 75.94\text{ W m}^{-1}\text{K}^{-1}$, the early-dynamo cap barely binds before the core ceiling (**$211.4\text{ K}$** vs. $212.9\text{ K}$), directly confirming the Critical Conductivity Theorem in nonlinear coupled evolution.
   - **Exact joint IMIC ($300\text{–}750\text{ km}$) + inner-core age supercooling intervals ($\delta\rho=0.8$, $k=70$):**
     - On **Davies (2015) `dynP` ($\eta=1$, $L=T_m\Delta S$)**: $r_{\rm rec} \in [300, 750]\text{ km}$ holds strictly for **$\delta T \in [8.3, 56.7]\text{ K}$** (at $60\text{ K}$, $r_{\rm rec} = 767.3\text{ km}$ [$768.6\text{ km}$ in 1 Myr coupled runs] lies **outside** the $300\text{–}750\text{ km}$ IMIC range!). Combined with 1 Myr coupled ages, the exact joint overlap with the narrow Ediacaran–Cambrian renewal window ($530\text{–}565\text{ Ma}$) is only **$\delta T \in [54.3, 56.7]\text{ K}$** ($\tau_{\rm IC} = 565 \to 555\text{ Ma}$, $r_{\rm rec} = 737.9 \to 750.6\text{ km}$), and with the broader $450\text{–}750\text{ Ma}$ window is **$\delta T \in [12.2, 56.7]\text{ K}$**.
     - On **Reconciled Leeds `P_liq` ($L=750\text{ kJ kg}^{-1}$)**: the IMIC interval shifts monotonically with redistribution efficiency $\eta$: **$\delta T \in [5.6, 32.1]\text{ K}$** at $\eta=0$ (Fate A $\tau_{\rm IC} = 680\text{–}955\text{ Ma}$; Fate B $570\text{–}940\text{ Ma}$; `no-rec` baseline $465\text{–}770\text{ Ma}$), **$[6.7, 48.8]\text{ K}$** at $\eta=0.50$ (Fate A $\tau_{\rm IC} = 620\text{–}950\text{ Ma}$; Fate B $565\text{–}940\text{ Ma}$), and **$[7.8, 65.3]\text{ K}$** at $\eta=1.00$ ($\tau_{\rm IC} = 560\text{–}940\text{ Ma}$; at $60\text{ K}$, $r_{\rm rec} = 724.0\text{–}728.7\text{ km} \le 750\text{ km}$ does remain inside the IMIC range).
   - **Coupled power-source & Driscoll–Davies (2023) Fig. 10 audit:** At $k=70$, both pure secular cooling and Driscoll & Davies (2023)'s low-$T_m$ hot-core scenario ($T_{m,\rm cen} = 5545\text{ K}$) survive only for marginal $E_{J,\min} = 0$ and fail for $E_{J,\min} \ge 100\text{ MW K}^{-1}$ or $k=100\text{ W m}^{-1}\text{K}^{-1}$ (even with $1.3\text{ TW}$ $^{40}$K); only $\text{SiO}_2$ precipitation ($C_{\rm Si} = 10^{-5}\text{ K}^{-1}$) restores feasibility at $k=70, E_J \ge 200\text{ MW K}^{-1}$ and $k=100, E_J \ge 0$ (both at $\delta T = 0$ and inside the IMIC window at $\delta T = 55\text{ K}$).

## Claim

improvement of the published record

## Which open part

PC-000810 asks two coupled questions: (i) *when Earth's solid inner core first nucleated* given mineral-physics supercooling requirements and seismic/paleomagnetic constraints, and (ii) *what combination of secular cooling, core radiogenic heating, mantle heat-flux evolution, or chemical exsolution supplied the entropy production of the pre-ICN geodynamo* back to at least $3.4\text{–}3.5\text{ Ga}$.

Within this open frontier, our work advances three specific open gaps in the 2023–2026 literature:
1. **Reconciling thermal-history supercooling bounds with rapid-recalescence energetics and incomplete mushy-zone heat export (left open by Wilson et al., 2025a, p. 149; Lasbleis et al., 2020; Zhai et al., 2026):** We reconcile the Davies (2015) and Wilson et al. (2025a) / Leeds `thermal_history` no-recalescence baselines parameter-by-parameter, formulate an energy- and solute-conserving two-zone mush + outer-core model spanning purely local adiabatic mushy freezing ($\eta = 0$) to full core-wide redistribution ($\eta = 1$), distinguish late-time compaction (Fate A) from uncompacted trapped melt (Fate B), and map the resulting supercooling ceilings, frozen radii, and joint IMIC+age intervals.
2. **Self-consistent evaluation of 2025–2026 homogeneous nucleation claims ($\text{Fe}_{0.90}\text{C}_{0.10}$ in Wilson et al., 2025b; $\text{Fe}_{80}\text{Ni}_{20}$ bcc in Zhai et al., 2026):** We replace the uniform boxcar incubation volume with the exact 2D spherical+temporal CNT integral (reduced via Fubini's theorem) and compare against each alloy's self-consistent recalescence ceiling at both $\eta = 1$ (optimistic upper bound) and $\eta = 0$.
3. **Age-conditional pre-ICN core-entropy lower bounds and the "new core paradox" (Driscoll & Davies, 2023; Wilson et al., 2022, 2023b):** We derive closed-form pre-ICN lower bounds on $T_{\rm CMB}(3.5\text{ Ga})$ as explicit functions of $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$ (for constant $k$ and Wiedemann–Franz $k \propto T$), identify exact $4500\text{ K}$ crossover ages $\tau_{\rm IC}^*$, prove the Critical Conductivity Theorem governing supercooling feedback on early $T_{\rm CMB}$, and audit coupled DB14 power-source feasibility under finite $E_{J,\min} > 0$.

**What remains genuinely open for Earth:** Identifying a multicomponent Fe–Ni–(O, Si, S, C, H) nucleation pathway or heterogeneous catalyst triggering ICN below $\sim 70\text{–}210\text{ K}$; determining the actual fast-phase redistribution efficiency $\eta \in [0, 1]$ via 3D turbulent slurry/dendritic mush simulations; resolving ab initio vs. experimental uncertainties in core $k$ ($30\text{–}100+\text{ W m}^{-1}\text{K}^{-1}$); constraining actual post-ICN mantle heat flux and basal magma ocean evolution; and conclusively distinguishing Ediacaran ($\sim 0.55\text{ Ga}$) from Mesoproterozoic ($\sim 1.0\text{–}1.5\text{ Ga}$) inner-core ages from paleointensity data.

## Derivation

All governing equations and parameters are taken verbatim from Davies (2015, Tables 1–3 & OSF `core_model.f90` / `th_drho={0.6,0.8,1.0}.in`), Greenwood, Davies & Mound (2021, Tables 1–2) and the Leeds `thermal_history` codebase (`tests/davies_greenwood21_params.py`, `core_models/leeds/main.py`, `routines/{profiles,chemistry,energy}.py`, `mantle_models/driscol_bercovici14/main.py`), Lasbleis, Kervazo & Choblet (2020), Driscoll & Davies (2023), Wilson et al. (2022, 2023a,b, 2025a + SI Note 6, 2025b Table 1), Mita et al. (2024), Insixiengmay & Stixrude (2025), and Zhai et al. (2026).

### 1. Reconciling the Davies (2015) and Leeds / Wilson et al. (2025a) Core Baselines

Both 1D spherically symmetric core models solve global mass, solute, energy, and entropy conservation on $0 \le r \le r_o = 3480\text{ km}$ ($r_{i,\rm now} = 1221\text{ km}$, $P_{\rm CMB} = 139\text{ GPa}$, $c_p = 715\text{ J kg}^{-1}\text{K}^{-1}$) for the three Fe–O–Si compositions matching Masters & Gubbins (2003) $\delta\rho = 0.6, 0.8, 1.0\text{ g cm}^{-3}$: $(x_{\rm O}, x_{\rm Si}) = (0.08, 0.10)$, $(0.13, 0.08)$, and $(0.17, 0.02)$. Direct comparison of the two codebases reveals four parameter differences that completely account for the $60.9\text{ K}$ vs. $77\text{ K}$ static ceiling difference at $\delta\rho = 0.6$ (Table 1A):
1. **Pure-Fe melting polynomial $T_{m,\rm Fe}(P)$:** Davies (2015) `th_drho=*.in` uses a 4th-order fit ($1445.18 + 34.5262 P - 0.131194 P^2 + 3.07266\times 10^{-4} P^3 - 2.73634\times 10^{-7} P^4$, $P$ in GPa), whereas Leeds `davies_greenwood21_params.py` uses a 3rd-order Alfè (2002) fit ($1498.55 + 27.3351 P - 0.0664736 P^2 + 7.94628\times 10^{-5} P^3$, $P$ in GPa), which is $+47.4\text{ K}$ steeper over the present-day inner-core pressure span ($+51.6\text{ K}$ shift in static $\delta T_{\max}$).
2. **Static pressure profile $P(r)$:** Leeds `routines/profiles.py` (line 98) integrates $P(r)$ once at initialization with $r_i = 0$, holding static **all-liquid** $P_{\rm liq}(r)$ ($P_{\rm liq}(0) = 362.16\text{ GPa}$, $P_{\rm liq}(1221) = 330.27\text{ GPa}$, $\Delta P = 31.90\text{ GPa}$), whereas static $P_{\rm now}(r)$ has $\Delta P = 34.99\text{ GPa}$ ($-32.6\text{ K}$ shift). Consequently, dynamic hydrostatic pressure evolution $P(r; r_i)$ shifts the $\eta=1$ ceiling by only $-5.6\text{ to }-7.2\text{ K}$ relative to Leeds static $P_{\rm liq}$, versus $-28.8\text{ to }-31.3\text{ K}$ relative to Davies static $P_{\rm now}$ (where $P_{\rm liq}(0) = 363.24\text{ GPa}$ lies $3.95\text{ GPa}$ below $P_{\rm now}(0) = 367.19\text{ GPa}$).
3. **Adiabat $f_{\rm ad}(r) = T_a(r)/T_c$:** Leeds uses the universal cubic `core_adiabat_params` ($f_{\rm ad}(1221) = 0.96383$, $f_{\rm ad}(3480) = 0.72739$), giving a $-2.5\text{ K}$ shift at $\delta\rho = 0.6$ and strictly decreasing no-recalescence ceilings with $\delta\rho$ ($79.0 > 71.8 > 66.2\text{ K}$), whereas Davies `th_drho=0.8.in` has a small positive linear coefficient $T_1 = +3.00531\times 10^{-6}\text{ km}^{-1}$ ($f_{\rm ad}(1221) = 0.96574$) that causes its static ceiling to peak at $\delta\rho = 0.8$ ($65.8\text{ K}$ vs. $60.9$ and $53.0\text{ K}$).
4. **Si chemical potentials & latent heat:** Leeds `davies_greenwood21_params.py` sets $(\Delta\mu_{\rm Si}, \lambda_{\rm Si}^l, \lambda_{\rm Si}^s) = (-0.25, 3.5, 0)\text{ eV}$, $\text{mm} = [56, 16, 28]$ ($+1.7\text{ K}$ shift, yielding $\delta T_{\max}^{\rm no-rec} = 79.0\text{ K}$ and $T_{\rm CMB}(0) = 4371\text{ K}$ vs. Wilson et al.'s $77\text{ K}$, $4360\text{ K}$; Greenwood 2021 Table 2 Si potentials give $77.3\text{ K}$, $4303\text{ K}$), and Wilson et al. (2025a, SI Note 6) adopt $L = 750\text{ kJ kg}^{-1}$ (we report both $L = 750\text{ kJ kg}^{-1}$ and $L = T_m\Delta S$).

In `core_models/leeds/main.py` (`update()`, lines 488–515), no-recalescence supercooling advances $T_c$ and resets $r_i$ to the unheated static intercept of $T_a(r)$ with $T_m(r, c_{\rm pre})$, omitting rapid-growth latent heat, gravitational energy, and solute enrichment (explicitly noted by Wilson et al., 2025a, p. 149).

### 2. Pillar 1: Energy- and Solute-Conserving Two-Zone Mushy-Zone Recalescence Model ($\eta \in [0, 1]$)

Let nucleation occur at $T_c^{\rm pre} = T_m(P_{\rm liq}(0), c_{\rm pre}) - \delta T$ from bulk composition $c_{\rm pre}^X = (M_{\rm oc,now} c_{\rm now}^X + M_{\rm ic,now} c_s^X)/M_c$. Because the Stefan temperature $L/c_p = 1049.0\text{ K}$ ($L=750\text{ kJ kg}^{-1}$) to $1401.2\text{ K}$ ($L=T_m\Delta S$) is an order of magnitude larger than $\delta T$, purely local adiabatic recalescence inside a supercooled fluid parcel freezes only $f_{s,\rm loc}(r) = c_p\,[T_m(r) - T_a^{\rm pre}(r)]/L(r) \ll 1$ before raising local temperature back to the liquidus. Exporting the remaining latent heat over $r = 300\text{–}1221\text{ km}$ by pure conduction takes $\tau_{\rm cond} = r^2/(\pi^2\kappa_{\rm th}) = 37.8\text{–}626.2\text{ Myr}$ ($\kappa_{\rm th} = k/(\rho c_p) = 7.65\times 10^{-6}\text{ m}^2\text{s}^{-1}$ at $k = 70\text{ W m}^{-1}\text{K}^{-1}$), and viscous two-phase compaction requires $R_{\rm ic}/V_D \approx 35.2\text{ Myr}$ ($\dot R_{\rm ic} < 0.03 V_D$ to keep $\langle\phi\rangle < 10\%$, Lasbleis et al., 2020). Rapid core-wide export within $10^2\text{–}10^5\text{ yr}$ therefore requires vigorous turbulent buoyant slurry/plume convection and must be treated as an **explicit parameterized assumption**.

We partition the core right after the fast recalescence phase into an inner mush/solid sphere $0 \le r \le r_{\rm rapid}$ (with mean solid fraction $\bar f_s$, trapped melt $\bar\phi = 1 - \bar f_s$, and self-consistent hydrostatic pressure $P(r; r_{\rm rapid}, \bar f_s)$ from mush density $\rho_{\rm mush} = \bar f_s \rho_{\rm ic} + (1-\bar f_s)\rho_{\rm oc}$) and an adiabatic outer core $r_{\rm rapid} \le r \le r_o$ (heat capacity $C_{\rm oc} = \int_{r_{\rm rapid}}^{r_o} 4\pi r^2 \rho c_p f_{\rm ad}\,dr$). Let $\eta \in [0, 1]$ denote the fraction of the remaining liquid $(1 - \phi_{\rm min} - \bar f_{s,\rm loc})$ inside $r_{\rm rapid}$ whose solidification exports its latent+gravitational energy and rejected solute to the outer core during the fast phase (with minimum residual melt $\phi_{\rm min} \in [0, 0.1]$). Then the outer-core composition is $c_{\rm oc}^X = (M_c c_{\rm pre}^X - \eta(1-\phi_{\rm min}) M_{\rm rapid} c_s^X)/(M_c - \eta(1-\phi_{\rm min}) M_{\rm rapid})$, the outer-core post-recalescence adiabat satisfies $T_c^{\rm post} = T_m(P(r_{\rm rapid}; r_{\rm rapid}, \bar f_s), c_{\rm oc})/f_{\rm ad}(r_{\rm rapid})$, and exact two-zone energy conservation reads:
$$C_{\rm oc}\bigl(T_c^{\rm post} - T_c^{\rm pre}\bigr) = \eta\Bigl[(1 - \phi_{\rm min})\bigl(\mathcal{L}(r_{\rm rapid}) + \mathcal{G}(r_{\rm rapid})\bigr) - \Delta U_{\rm mush}(T_c^{\rm pre})\Bigr],$$
where $\Delta U_{\rm mush}(T_c^{\rm pre}) = \int_0^{r_{\rm rapid}} 4\pi r^2 \rho c_p [T_m^{\rm post}(r) - T_c^{\rm pre} f_{\rm ad}(r)]\,dr$, $\bar f_{s,\rm loc} = \Delta U_{\rm mush}/\mathcal{L}(r_{\rm rapid})$, and $\bar f_s = \bar f_{s,\rm loc} + \eta(1 - \phi_{\rm min} - \bar f_{s,\rm loc})$. Solving linearly for $T_c^{\rm pre}$ (with 3 fixed-point updates of $P(r; r_{\rm rapid}, \bar f_s)$) satisfies the First Law identically across all $\eta \in [0, 1]$:
- **At $\eta = 0$ (purely local mushy freezing):** $T_c^{\rm post} = T_c^{\rm pre}$, $c_{\rm oc} = c_{\rm pre}$, $r_{\rm rapid} = r_{\rm sc}(\delta T)$, $\bar f_s = \bar f_{s,\rm loc} \approx 1.0\text{–}2.6\%$, and $\delta T_{\max}(1221\text{ km})$ reproduces the exact static no-recalescence ceiling.
- **At $\eta = 1$ (full core-wide redistribution end-member):** $C_{\rm oc}(T_c^{\rm post} - T_c^{\rm pre}) + \Delta U_{\rm mush} = (1-\phi_{\rm min})(\mathcal{L} + \mathcal{G})$, matching the global state-function conservation balance up to the non-adiabatic inner-core excess $\Delta U_{\rm ic,ex}/C_{\rm cen} \le 1.37\text{ K}$ (while adiabatic pressure work $(Q_P + Q_{PL})/Q_L = 4.97\%$ from Davies 2015 Table 3 shifts $\delta T_L$ by $+4.25\text{ K}$). Setting $r_{\rm rapid} = 1221\text{ km}$ yields the five-term additive decomposition $\delta T_{\max}^{\rm core} = \delta T_{\rm no-rec,stat} + \delta T_{\rm comp} + \delta T_L + \delta T_g + \delta T_{P,\rm hyd}$ (Table 1B).

For subsequent evolution from $t = -\tau_{\rm IC}^+$ to $t = 0$ at $\eta < 1$, we test two bounding fates for the trapped melt $1 - \bar f_s(\eta)$ inside $r_{\rm rapid}$:
- **Fate A (eventual compaction/solidification to $\phi_{\rm now} = \phi_{\rm min} \le 0.1$ by $t = 0$):** As the core cools over $10^7\text{–}10^8\text{ yr}$, the trapped melt freezes and releases its residual latent and gravitational energy $E_{\rm mush,rem} = (1-\phi_{\rm min})(\mathcal{L} + \mathcal{G}) - C_{\rm cen}(T_c^{\rm eq}(r_{\rm rapid}) - T_c^{\rm pre})$ (with gravitational fraction $f_g = \mathcal{G}/(\mathcal{L}+\mathcal{G})$ powering the dynamo at efficiency $1/T_{\rm CMB}$). By global energy conservation, $\Delta E_{\rm post}(\delta T) = \Delta E_{\rm post}(0) - C_{\rm cen}\delta T$ still holds for all $\delta T \le \delta T_{\max}(\eta)$, preserving $\tau_{\rm IC}(\delta T)$ whenever the mush does not already overrun $1221\text{ km}$ at nucleation.
- **Fate B (frozen-in uncompacted melt $\phi_{\rm now} = 1 - \bar f_s(\eta)$):** Residual latent heat, gravitational energy, and solute inside $r_{\rm rapid}$ are never released (leaving a constant liquidus offset $T_c^{\rm post} - T_c^{\rm eq}(r_{\rm rapid})$ while subsequent slow outer-shell growth $r_{\rm rapid} \to 1221\text{ km}$ rejects solute normally), reducing $\Delta E_{\rm post}$ continuously as $\eta \to 0$ ($\tau_{\rm IC}(60\text{ K}) \to 220\text{–}230\text{ Ma}$; dropping further to $170\text{–}185\text{ Ma}$ in the `no-recalescence` baseline that additionally omits outer-shell compositional depression in $C_r$, as in Leeds `use_new_Cr = False`), at the cost of violating the seismic $\langle\phi\rangle < 10\%$ constraint whenever $\bar f_s < 0.90$.

### 3. Pillar 2: Exact Fubini Reduction of the 2D Spherical+Temporal CNT Nucleation Integral

In CNT (Wilson et al., 2025b, Eqs. 10–16, Table 1), the local nucleation rate is $\tau_w(\delta T)^{-1}$ with $\tau_w(\delta T) = \tau_0\exp[\Delta G^*/(k_B(T_m - \delta T))]$, $\Delta G^* = \frac{16\pi}{3}\gamma^3/(g^{sl})^2$, and $g^{sl} = h_f(\delta T/T_m)(1 - h_c\,\delta T)$. For a spherical core cooling centrally at rate $R_{\rm cool}$ with local supercooling $\delta T_{\rm loc}(r, t) = R_{\rm cool} t - \Delta\beta\,r^2$ ($\Delta\beta = [dT_m/dP - dT_a/dP]\,[P_{\rm liq}(0) - P_{\rm liq}(r_{i,\rm now})]/r_{i,\rm now}^2$), changing variables to $u = R_{\rm cool} t \in [0, \delta T_p]$ and $x = u - \Delta\beta\,r^2$ and applying Fubini's theorem reduces the 2D spherical+temporal expected nucleus count identically to a 1D integral:
$$N_{\rm nuc}(\delta T_p) = \int_0^{\delta T_p/R_{\rm cool}} dt \int_0^{\min(\sqrt{R_{\rm cool} t/\Delta\beta},\, r_{\rm cap})} \frac{4\pi r^2}{\tau_w(R_{\rm cool} t - \Delta\beta\,r^2)}\,dr = \frac{4\pi}{3\,R_{\rm cool}\,\Delta\beta^{3/2}} \int_0^{\delta T_p} \frac{[\min(\delta T_p - x,\;\Delta\beta\,r_{\rm cap}^2)]^{3/2}}{\tau_w(x)}\,dx.$$
Exponential localization within $r_{\rm eff} \sim (\Delta\beta\,\lambda_p)^{-1/2} \approx 88\text{–}140\text{ km}$ and $\Delta t_{\rm eff} \sim 20\text{ Myr}$ shrinks $\mathcal{I}_{\rm eff} = N_{\rm nuc}\tau_w(\delta T_p)$ by $3.6\times 10^3\text{–}9.6\times 10^3\times$ relative to the uniform boxcar volume $3.1\times 10^{34}\text{ s m}^3$.

### 4. Pillar 3: Age-Conditional Pre-ICN Grönwall & Bernoulli Lower Bounds and Critical Conductivity Theorem

Prior to ICN ($r_i = 0$, $s = -t \in [\tau_{\rm IC}, t_{\rm pm}]$), requiring $E_J(s) \ge E_{J,\min}$ eliminates the pre-ICN mantle heat flux $Q_{\rm CMB}(s)$ from the Davies (2015) entropy balance:
$$(S_0 + P_{\rm ppt})\frac{1}{T_o}\frac{dT_o}{ds} + \frac{R_0 Q_{r,0} e^{\lambda_K s}}{T_o} \ge E_k(T_o) + E_a + E_{J,\min},$$
where $S_{\rm eff} = S_0(1 + \Lambda_{\rm ppt})$ and $\Lambda_{\rm ppt} = \alpha_{\rm ppt} C_{\rm ppt}\int_0^{r_o} 4\pi r^2\rho|\psi|\,dr / S_0$.
- **Constant $k$ (Grönwall bound):** With $\gamma = (E_k + E_a + E_{J,\min})/S_{\rm eff}$ and $\beta_r = R_0 Q_{r,0}/S_{\rm eff}$, integrating from $s = \tau_{\rm IC}$ (where $T_o(\tau_{\rm IC}^+) = T_o^{\rm pre}(\delta T) = T_o^{\rm nuc}(0) - f_{\rm ad}(r_o)\delta T$) to $t_{\rm pm}$ gives:
  $$T_o(t_{\rm pm}) \ge T_o^{\rm pre}(\delta T)\,e^{\gamma(t_{\rm pm} - \tau_{\rm IC})} - \frac{\beta_r}{\lambda_K - \gamma}\Bigl[e^{\lambda_K t_{\rm pm}} - e^{\gamma(t_{\rm pm} - \tau_{\rm IC}) + \lambda_K \tau_{\rm IC}}\Bigr].$$
  Crucially, because $\tau_{\rm IC}$ itself depends on post-ICN mantle heat flow $Q_{\rm CMB}(t)$ for $t \in [-\tau_{\rm IC}, 0]$, this lower bound is **conditional on $\tau_{\rm IC}$** (decreasing monotonically as $\tau_{\rm IC}$ increases, Table 4B) and strictly independent of the pre-ICN heat-flux trajectory on $s \in [\tau_{\rm IC}, t_{\rm pm}]$.
- **Wiedemann–Franz $k(T_o) = k_0(T_o/T_{o,\rm ref})$ (Bernoulli bound):** Setting $a = (E_a + E_{J,\min})/S_{\rm eff}$ and $b = E_{k,0}/(S_{\rm eff} T_{o,\rm ref})$ yields $dT_o/ds \ge a T_o + b T_o^2 - \beta_r e^{\lambda_K s}$, integrating for $Q_{r,0} = 0$ to $T_o(t_{\rm pm}) \ge T_o^{\rm pre} e^{a\Delta s}/[1 - (b/a)T_o^{\rm pre}(e^{a\Delta s} - 1)]$ (strictly higher than constant $k$, confirming constant $k$ as the conservative floor; $Q_{r,0} > 0$ integrated via RK45).
- **Critical Conductivity Theorem:** Substituting $T_o^{\rm pre}(\delta T) = T_o^{\rm nuc} - f_{\rm ad}(r_o)\delta T$ and $\tau_{\rm IC}(\delta T) = \tau_{\rm IC}(0)(1 - \delta T/\delta T_{\max}^{\rm core})$ with $\tau_{\rm IC}(0)/\delta T_{\max}^{\rm core} = f_{\rm ad}(r_o) C_{\rm cmb}/\bar Q_{\rm CMB}^{\rm post}$ into $T_o^{\min}(t_{\rm pm})$ ($Q_{r,0}=0$) yields:
  $$\left.\frac{\partial \ln T_o^{\min}(t_{\rm pm})}{\partial \delta T}\right|_{\delta T=0} = f_{\rm ad}(r_o)\left[\gamma\frac{C_{\rm cmb}}{\bar Q_{\rm CMB}^{\rm post}} - \frac{1}{T_o^{\rm nuc}}\right] \gtrless 0 \iff E_k + E_a + E_{J,\min} \gtrless \frac{S_{\rm eff}}{C_{\rm cmb}}\frac{\bar Q_{\rm CMB}^{\rm post}}{T_o^{\rm nuc}},$$
  defining $k_{\rm crit} = E_{\rm tot,crit}/(E_k/k)$ identically independent of $\delta T_{\max}^{\rm core}$.

### 5. Pillar 4: Coupled DB14 Forward Thermal Evolution on Both Core Baselines

We couple both the **Reconciled Leeds core baseline** ($L = 750\text{ kJ kg}^{-1}$, static $P_{\rm liq}$, $g_m = 10\text{ m s}^{-2}$, $Q_{r0,m} = 15\text{ TW}$, $\tau_{\rm rad} = 2.50\text{ Gyr}$ calibrated so $T_m(0) = 2320\pm 50\text{ K}$ and $Q_{\rm surf}(0) = 38\pm 2\text{ TW}$) and the **Davies (2015) core baseline** ($L = T_m\Delta S$, `statP` and `dynP`, $g_m = 9.8\text{ m s}^{-2}$, $Q_{r0,m} = 13\text{ TW}$, $\tau_{\rm rad} = 2.30\text{ Gyr}$) to the Driscoll & Bercovici (2014) mobile-lid mantle model ($T_m(4.5\text{ Ga}) = 3400\text{ K}$ for $\delta\rho=0.6, 0.8$; $3000\text{ K}$ for $\delta\rho=1.0$; $f_\nu \in [1, 20]$; $T_{\rm CMB}(4.5\text{ Ga}) \le 7000\text{ K}$). A monotonicity-based root-finder locates both endpoints of the feasible $f_\nu$ window along the $r_i(0) = 1221\text{ km}$ manifold (rejecting last-step overshoots with $r_{\rm rec} > 1221\text{ km}$), with 1 Myr step polishing used to verify exact `< 300 Ma` no-recalescence ages and exact joint IMIC+age boundaries.

## Verification

`verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; zero network or external file I/O) reproduces every number in this document and executes automated `assert` checks verifying:
1. Davies (2015) Table 3 and `E.in` benchmarks ($\rho_{0,\rm oc}(0) = 12606.643\text{ kg m}^{-3}$, $E_k = 542.23\text{ MW K}^{-1}$, $|\tilde Q_s| = 1.6229\times 10^{27}\text{ J K}^{-1}$), recalescence energy residual ($1.00\times 10^{-14} < 10^{-10}$), and the step-by-step parameter bridge from $60.9\text{ K}$ to $77.3\text{–}79.0\text{ K}$ at $\delta\rho=0.6$.
2. Additive $\delta T_{\max}^{\rm core}$ decompositions across both Leeds and Davies baselines, exact monotonicity of the two-zone incomplete redistribution model across $\eta \in [0, 1]$, endpoint consistency at $\eta = 0$ ($< 0.2\text{ K}$ match to static no-recalescence ceilings and $\bar f_s < 5\%$), and multi-alloy melting-curve ceilings at $\eta = 1$ vs. $\eta = 0$.
3. Exact reproduction of Wilson et al. (2025b) Table 1 boxcar CNT thresholds ($< 1.5\text{ K}$), verification of the 1D Fubini reduction against 2D Gauss–Legendre quadrature ($4.61\times 10^{-15} < 10^{-12}$), and confirmation that $1\sigma$ 2D CNT thresholds exceed $420\text{ K}$ and exceed self-consistent adiabatic $\text{Fe}_{0.90}\text{C}_{0.10}$ ceilings by $\ge 116.2\text{ K}$.
4. Verification of closed-form Grönwall ($1.03\times 10^{-13}$) and Wiedemann–Franz Bernoulli ($6.98\times 10^{-15}$) bounds against RK45, age-conditional $T_{\rm CMB}(3.5\text{ Ga})$ floors across $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$ (explicitly confirming $4580.3 \to 4499.4 \to 4406.5\text{ K}$ for $k=70 + 1.3\text{ TW}$ $^{40}$K), and the Critical Conductivity sign-flip.
5. Coupled DB14 reproduction of Wilson et al. (2025a)'s $77\text{ K}$ ($\delta\rho=0.6$) ceiling and $<300\text{ Ma}$ collapse at $50\text{ K}$ across all three compositions (including 1 Myr step convergence check: $298\text{ Ma}$ at $\delta\rho=0.8$), coupled Fate A vs. Fate B age sweeps across $\eta \in [0, 1]$, dual-ceiling verification on both baselines, exact 1 Myr joint IMIC+age intervals, coupled power-source feasibility matrix, and Driscoll & Davies (2023) Fig. 10 low-$T_m$ audit.

Command and verbatim stdout (`cd /tmp && python3 -W error /workspace/submission/PC-000810/verify.py`, exit code `0`, zero warnings, runtime `69.85 s`):

```text
================================================================================
SECTION 1: BENCHMARKS & RECONCILIATION WITH WILSON ET AL. (2025a) REVIEW
================================================================================
Total core mass M_c          = 1.939533e+24 kg  (M_ic = 9.831137e+22 kg, 5.07%)
All-liquid rho0_oc(0)        = 12606.643 kg/m^3  (Davies 2015 E.in: 12606.643)
Davies (2015) Table 3 Ek     = 542.23 MW/K  (published: 542 MW/K; k_cmb=98.88 W/m/K)
Davies (2015) Table 3 |Qs~|  = 1.6229e27 J/K  (published: 1.62e27 J/K)
Hydrostatic pressure shift   = P_now(0)=367.19 GPa vs P_liq(0)=363.24 GPa (dP = -3.95 GPa)
Recalescence energy residual = 1.00e-14 (< 1e-10 verified)
Non-adiabatic IC excess dT   = 1.37 K | Pressure-work sensitivity = +4.25 K

Table 1A — Step-by-step parameter reconciliation for drho=0.6 static no-recalescence ceiling:
  Step 0 (Davies 2015: 4th-ord Tm, P_now, D15 adiabat, G21 Si):   60.9 K  (dTmFe=303.2 K, Tcmb0=4349 K)
  Step 1 (+ Leeds 3rd-order Alfe 2002 Tm_Fe polynomial):         112.4 K  (+51.6 K, dTmFe=350.6 K)
  Step 2 (+ Leeds static all-liquid P_liq(r), dP=31.90 GPa):      79.8 K  (-32.6 K, dTmFe=315.8 K)
  Step 3 (+ Leeds universal cubic adiabat f_ad(1221)=0.96383):    77.3 K  ( -2.5 K, Tcmb0=4303 K)
  Step 4 (+ Leeds DG21 Si chem potentials & mm=[56,16,28]):       79.0 K  ( +1.7 K, Tcmb0=4371 K)
  Published Wilson et al. (2025a, p. 145) drho=0.6 ceiling:       77   K  (Tcmb0 = 4360 K)

Table 1B — Additive decomposition of dT_max at r_rec = 1221 km (eta = 1 end-member vs eta = 0):

  [Leeds / Wilson25 (L=750, P_liq -> dynP)]
  Comp     | NoRec_st | dT_comp |   dT_L |   dT_g | Rec_statP | dT_Phyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |     79.0 |   +17.4 |  +63.6 |  +18.3 |     178.4 |    -7.2 |    171.1 |   162.9 |    389.1
  drho=0.8 |     71.8 |   +35.0 |  +63.6 |  +42.4 |     212.9 |    -6.4 |    206.5 |   195.9 |    410.0
  drho=1.0 |     66.2 |   +47.5 |  +63.6 |  +56.8 |     234.2 |    -5.8 |    228.4 |   216.4 |    420.9

  [Leeds / Wilson25 (L=Tm*dS, P_liq -> dynP)]
  Comp     | NoRec_st | dT_comp |   dT_L |   dT_g | Rec_statP | dT_Phyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |     79.0 |   +17.4 |  +77.4 |  +18.3 |     192.1 |    -7.1 |    185.0 |   175.5 |    403.0
  drho=0.8 |     71.8 |   +35.0 |  +72.4 |  +42.4 |     221.6 |    -6.3 |    215.3 |   203.9 |    418.9
  drho=1.0 |     66.2 |   +47.5 |  +68.5 |  +56.8 |     239.1 |    -5.6 |    233.5 |   221.0 |    425.9

  [Davies 2015 (L=Tm*dS, P_now -> dynP)]
  Comp     | NoRec_st | dT_comp |   dT_L |   dT_g | Rec_statP | dT_Phyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |     60.9 |   +22.6 |  +85.7 |  +25.2 |     194.3 |   -31.3 |    163.0 |   151.9 |    382.4
  drho=0.8 |     65.8 |   +36.9 |  +85.6 |  +43.7 |     231.9 |   -30.0 |    201.9 |   189.0 |    400.4
  drho=1.0 |     53.0 |   +48.0 |  +85.7 |  +55.4 |     242.2 |   -29.0 |    213.2 |   199.1 |    411.1

  [Davies 2015 (L=750, P_now -> dynP)]
  Comp     | NoRec_st | dT_comp |   dT_L |   dT_g | Rec_statP | dT_Phyd | Rec_dynP | phi=10% | Iso_dynP
  drho=0.6 |     60.9 |   +22.6 |  +64.1 |  +25.2 |     172.6 |   -31.1 |    141.5 |   132.6 |    360.9
  drho=0.8 |     65.8 |   +36.9 |  +64.0 |  +43.7 |     210.3 |   -29.9 |    180.4 |   169.6 |    378.9
  drho=1.0 |     53.0 |   +48.0 |  +64.1 |  +55.4 |     220.5 |   -28.8 |    191.7 |   179.7 |    389.6

================================================================================
SECTION 2: INCOMPLETE LATENT-HEAT REDISTRIBUTION & MUSHY-ZONE SENSITIVITY
================================================================================
Stefan temperature L/c_p: 1049.0 K (L=750 kJ/kg) | 1401.2 K (L=Tm*dS, avg 1002 kJ/kg)
Purely local adiabatic center solid fraction f_s = c_p*dT/L:
  at dT=100 K: 9.5% (L=750) / 7.1% (L=Tm*dS)
  at dT=200 K: 19.1% (L=750) / 14.3% (L=Tm*dS)
Thermal diffusivity kappa_th = 7.65e-06 (k=70) to 1.09e-05 m^2/s (k=100)
Conductive timescale r^2/(pi^2*kappa) [k=70]: 37.8 Myr (300 km), 236.3 Myr (750 km), 626.2 Myr (1221 km)
Conductive length sqrt(kappa*t) [k=70]: 0.16 km (10^2 yr) to 4.91 km (10^5 yr)
Lasbleis et al. (2020) viscous compaction scale R_ic/V_D = 35.2 Myr (requires dR_ic/dt < 0.03*V_D for phi < 10%)

Table 2A — Incomplete fast-phase latent-heat redistribution (two-zone conservation model, eta in [0, 1]):

  [Reconciled Leeds drho=0.6 (L=750, P_liq)]
   eta | dT_max(1221) | f_s(1221) | phi_mush | r_eq(1221) |  IMIC 300-750 km dT | r_mush(50K) | r_mush(60K)
  0.00 |       79.0 K |     2.6% |   97.4% |   360.0 km |    5.9 -   34.2 K |    927.6 km |   1031.7 km
  0.25 |      104.1 K |    28.3% |   71.7% |   801.8 km |    6.3 -   40.0 K |    838.7 km |    919.8 km
  0.50 |      128.8 K |    53.1% |   46.9% |   988.8 km |    6.6 -   45.8 K |    781.4 km |    851.6 km
  0.75 |      153.0 K |    77.0% |   23.0% |  1119.1 km |    7.0 -   51.6 K |    739.3 km |    802.7 km
  1.00 |      176.7 K |   100.0% |    0.0% |  1221.0 km |    7.4 -   57.4 K |    706.2 km |    764.8 km

  [Reconciled Leeds drho=0.8 (L=750, P_liq)]
   eta | dT_max(1221) | f_s(1221) | phi_mush | r_eq(1221) |  IMIC 300-750 km dT | r_mush(50K) | r_mush(60K)
  0.00 |       71.8 K |     2.3% |   97.7% |   345.5 km |    5.6 -   32.1 K |    969.3 km |   1085.4 km
  0.25 |      107.5 K |    28.5% |   71.5% |   803.7 km |    6.2 -   40.5 K |    832.6 km |    911.4 km
  0.50 |      142.7 K |    53.5% |   46.5% |   991.3 km |    6.7 -   48.8 K |    758.7 km |    824.4 km
  0.75 |      177.3 K |    77.3% |   22.7% |  1120.7 km |    7.2 -   57.0 K |    708.4 km |    766.7 km
  1.00 |      211.4 K |   100.0% |    0.0% |  1221.0 km |    7.8 -   65.3 K |    670.5 km |    724.0 km

  [Reconciled Leeds drho=1.0 (L=750, P_liq)]
   eta | dT_max(1221) | f_s(1221) | phi_mush | r_eq(1221) |  IMIC 300-750 km dT | r_mush(50K) | r_mush(60K)
  0.00 |       66.2 K |     2.0% |   98.0% |   333.4 km |    5.4 -   30.5 K |   1008.7 km |   1138.5 km
  0.25 |      108.8 K |    28.6% |   71.4% |   804.4 km |    6.1 -   40.5 K |    831.5 km |    909.4 km
  0.50 |      150.8 K |    53.7% |   46.3% |   992.7 km |    6.7 -   50.4 K |    747.5 km |    811.0 km
  0.75 |      192.1 K |    77.5% |   22.5% |  1121.6 km |    7.4 -   60.2 K |    692.7 km |    748.7 km
  1.00 |      232.9 K |   100.0% |    0.0% |  1221.0 km |    8.0 -   70.1 K |    652.6 km |    703.6 km

  [Reconciled Leeds drho=0.8 (L=750, dynP)]
   eta | dT_max(1221) | f_s(1221) | phi_mush | r_eq(1221) |  IMIC 300-750 km dT | r_mush(50K) | r_mush(60K)
  0.00 |       73.7 K |     2.4% |   97.6% |   350.3 km |    5.8 -   33.0 K |    953.8 km |   1067.2 km
  0.25 |      107.2 K |    28.8% |   71.2% |   806.1 km |    6.0 -   39.9 K |    837.1 km |    915.5 km
  0.50 |      140.2 K |    53.8% |   46.2% |   993.1 km |    6.2 -   46.8 K |    772.4 km |    837.7 km
  0.75 |      172.5 K |    77.5% |   22.5% |  1121.7 km |    6.4 -   53.7 K |    727.6 km |    785.7 km
  1.00 |      204.4 K |   100.0% |    0.0% |  1221.0 km |    6.7 -   60.5 K |    694.2 km |    747.2 km

  [Davies 2015      drho=0.8 (L=Tm*dS, dynP)]
   eta | dT_max(1221) | f_s(1221) | phi_mush | r_eq(1221) |  IMIC 300-750 km dT | r_mush(50K) | r_mush(60K)
  0.00 |       43.7 K |     1.0% |   99.0% |   258.6 km |    6.8 -   22.1 K |   >1221 km  |   >1221 km 
  0.25 |       84.1 K |    27.5% |   72.5% |   794.1 km |    7.1 -   30.8 K |    959.1 km |   1046.3 km
  0.50 |      123.6 K |    52.8% |   47.2% |   987.0 km |    7.5 -   39.4 K |    835.2 km |    904.7 km
  0.75 |      162.5 K |    77.0% |   23.0% |  1119.0 km |    7.9 -   48.0 K |    763.0 km |    823.5 km
  1.00 |      200.6 K |   100.0% |    0.0% |  1221.0 km |    8.3 -   56.5 K |    713.1 km |    768.1 km

Table 2B — Self-consistent ceilings across published melting curves (dynP, eta=1 vs eta=0):
  Alloy / Melting Curve                  | Ad(1221,e=1) | Ad(1221,e=0) | Iso(1221,e=1) | Ad(610.5,e=1) |  dT_L+g
  Sinmyo (2019) + 13 mol% O (L=0.75)     |      270.8 K |      151.1 K |       464.0 K |        55.1 K | +103.3K
  Fe0.90C0.10 (Wilson 2025b, L=0.75)     |      303.1 K |      182.4 K |       480.4 K |        62.0 K |  +84.2K
  Fe0.90C0.10 (Wilson 2025b, L=Tm*dS)    |      312.2 K |      182.4 K |       489.5 K |        63.2 K |  +93.2K
  Fe0.85C0.15 (extrap, L=0.75)           |      359.0 K |      204.7 K |       513.3 K |        71.1 K |  +95.9K
  Fe-FeH eutectic (Mita 2024, D_H=1)     |      170.4 K |      115.6 K |       337.1 K |        37.8 K |  +64.0K

================================================================================
SECTION 3: PILLAR 2 — EXACT FUBINI-CNT AUDIT OF WILSON (2025b) & ZHAI (2026)
================================================================================
Boxcar CNT reproduction (Fe0.95C0.05): 581.0 (+108.2/-78.7) K [lo=502.3 K] | Published: 580 (+97/-71) K
Boxcar CNT reproduction (Fe0.90C0.10): 481.9 (+98.7/-69.9) K [lo=412.0 K] | Published: 481 (+95/-67) K
Fubini 1D vs 2D Gauss-Legendre check (dT=500 K): rel_err = 4.61e-15 (< 1e-12 verified)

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

Self-consistency audit (even at optimistic eta=1 end-member; eta<1 only increases deficit):
  Fe0.90C0.10 adiabatic ceiling (1221 km): 303.1..312.2 K (eta=1) / 182.4 K (eta=0) vs 1-sig 2D CNT 428.3 K (deficit >= 116.2 K)
  Fe0.90C0.10 half-radius (610.5 km, eta=1): 62.0..63.2 K (ad) / 103.2..104.4 K (iso)
  Fe0.90C0.10 extreme isothermal ceiling (1221 km, eta=1): 489.5 K -> reaching 430.2 K forces tau_IC/tau_IC(0) <= 0.121 (<= 85 Ma)
  Zhai et al. (2026) Fe80Ni20 bcc (~250 K): exceeds dynP adiabatic ceilings (D15: 163.0..213.2 K; Leeds L=750: 171.1..228.4 K)

================================================================================
SECTION 4: PILLAR 3 — AGE-CONDITIONAL GRONWALL & BERNOULLI BOUNDS + k_crit
================================================================================
All-liquid structural constants (Davies 2015 drho=0.8):
  S0 = 2.3617e+26 J/K | C_cmb = 1.6229e+27 J/K | R0 = 0.13827 | int|psi|rho dV = 1.5621e+31 J
  Ek/k_CMB = 4.7749 (uniform k) / 5.4839 (Davies radial k) MW/K per (W/m/K)
  To_now = 4116.2 K | To_nuc(dT=0, dynP) = 4167.8 K

Dimensionless exsolution leverage Lambda_ppt = P_ppt / S0 (Si: alpha_ppt=0.87, Wilson 2022):
  C_Si = 3.0e-06 K^-1 -> P_ppt = 4.0771e+25 J/K -> Lambda_ppt = 0.173
  C_Si = 1.0e-05 K^-1 -> P_ppt = 1.3590e+26 J/K -> Lambda_ppt = 0.575
  C_Si = 2.0e-05 K^-1 -> P_ppt = 2.7181e+26 J/K -> Lambda_ppt = 1.151

Analytical vs RK45 verification: Gronwall rel_err = 1.03e-13, Bernoulli WF rel_err = 6.98e-15

Table 4A — Pre-ICN mantle-independent lower bounds conditional on tau_IC = 0.6 Ga [drho=0.8, radial k]:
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
  k=100 + SiO2(2e-5) + 40K(1.3), Ej>=200   |       4650.8 K |      4686.5 K |       4736.9 K

Table 4B — Age-conditional T_CMB(3.5 Ga) lower bounds across tau_IC in [0.5, 1.5] Ga (const k, radial k):
  Scenario                           | 0.5 Ga | 0.6 Ga | 0.8 Ga | 1.0 Ga | 1.2 Ga | 1.5 Ga | tau*(4500K) | WF tau*(4500)
  k=50,  pure secular, Ej>=0         | 4651.7 | 4634.7 | 4600.9 | 4567.3 | 4534.0 | 4484.5 |     1.41 Ga |       1.51 Ga
  k=70,  pure secular, Ej>=0         | 4860.7 | 4835.8 | 4786.5 | 4737.7 | 4689.3 | 4617.8 |     2.00 Ga |       2.08 Ga
  k=70,  pure secular, Ej>=200       | 5266.1 | 5225.2 | 5144.4 | 5064.8 | 4986.4 | 4871.1 |     2.52 Ga |       2.55 Ga
  k=70  + 40K(1.3 TW), Ej>=0         | 4601.4 | 4580.3 | 4539.1 | 4499.4 | 4461.1 | 4406.5 |     1.00 Ga |       1.16 Ga
  k=70  + 40K(1.3 TW), Ej>=200       | 4998.8 | 4962.0 | 4889.9 | 4820.0 | 4752.3 | 4655.1 |     2.02 Ga |       2.08 Ga
  k=100, pure secular, Ej>=0         | 5191.8 | 5153.9 | 5079.0 | 5005.1 | 4932.4 | 4825.2 |     2.45 Ga |       2.50 Ga
  k=100 + 40K(1.3 TW), Ej>=0         | 4925.9 | 4892.0 | 4825.8 | 4761.6 | 4699.3 | 4610.0 |     1.90 Ga |       2.00 Ga
  k=100 + 40K(1.3 TW), Ej>=200       | 5350.6 | 5299.0 | 5198.2 | 5100.5 | 5005.8 | 4869.8 |     2.42 Ga |       2.47 Ga
  k=70  + SiO2(1e-5), Ej>=0          | 4595.2 | 4580.2 | 4550.5 | 4521.0 | 4491.7 | 4448.1 |     1.14 Ga |       1.26 Ga
  k=100 + SiO2(1e-5), Ej>=200        | 5041.4 | 5009.6 | 4946.4 | 4884.1 | 4822.5 | 4731.6 |     2.29 Ga |       2.34 Ga

Critical Conductivity Theorem (Q_cmb_post = 9.2 TW, drho=0.8, pure secular, Ej=0):
  Davies (2015): E_tot,crit = 321.22 MW/K -> k_crit = 58.58 (radial k) / 67.27 W/m/K (uniform k)
  Leeds  (2025): E_tot,crit = 290.87 MW/K -> k_crit = 75.94 W/m/K (uniform k)
  dT_3.5^min/d(dT) check: at k_crit-10: -0.134, at k_crit: -0.0001, at k_crit+10: +0.139

================================================================================
SECTION 5: PILLAR 4 — COUPLED DB14 EVOLUTION (RECONCILED LEEDS & DAVIES 2015)
================================================================================
Table 5A — Reconciled Leeds + DB14 sweep (k=70, L=750, P_liq, Trad=2.50 Gyr, Qr0_m=15 TW):
  Reproducing Wilson et al. (2025a) 77 K ceiling (drho=0.6) AND '>40 K -> <300 Ma' at 50-60 K,
  directly contrasted with conserving recalescence (eta=1) on the EXACT SAME baseline:
  Comp / Mode                 | dT(K) | tau_IC window (Ma) | r_rec(km) |   Qcmb0(TW) | T3.5(K) | Tcmb0(K)
  drho=0.6 no-rec             |     0 |     590 -   690 Ma |      87.8 | 8.19 - 9.59 |    5266 |     4383
  drho=0.6 no-rec             |    40 |     365 -   405 Ma |     821.1 | 8.53 - 9.44 |    5387 |     4383
  drho=0.6 no-rec             |    50 |     290 -   315 Ma |     928.7 | 8.63 - 9.37 |    5433 |     4383
  drho=0.6 no-rec             |    60 |     200 -   210 Ma |    1038.4 | 8.73 - 9.28 |    5491 |     4383
  drho=0.6 no-rec             |    77 |      25 -    25 Ma |    1204.6 | 8.92 - 9.08 |    5607 |     4383
  drho=0.6 rec(e=1)           |     0 |     650 -   770 Ma |     114.4 | 8.04 - 9.58 |    5226 |     4371
  drho=0.6 rec(e=1)           |    40 |     510 -   585 Ma |     645.8 | 8.35 - 9.58 |    5285 |     4371
  drho=0.6 rec(e=1)           |    50 |     475 -   540 Ma |     710.2 | 8.42 - 9.59 |    5301 |     4371
  drho=0.6 rec(e=1)           |    60 |     440 -   495 Ma |     768.3 | 8.50 - 9.59 |    5317 |     4371
  drho=0.6 rec(e=1)           |    80 |     370 -   410 Ma |     865.6 | 8.66 - 9.60 |    5350 |     4371
  drho=0.6 rec(e=1)           |   100 |     295 -   320 Ma |     956.6 | 8.82 - 9.61 |    5386 |     4371
  drho=0.6 rec(e=1)           |   120 |     220 -   235 Ma |    1034.6 | 8.99 - 9.63 |    5422 |     4371
  drho=0.8 no-rec             |     0 |     665 -   805 Ma |      87.9 | 7.86 - 9.49 |    4876 |     4106
  drho=0.8 no-rec             |    40 |     395 -   450 Ma |     853.8 | 8.14 - 9.17 |    5025 |     4106
  drho=0.8 no-rec             |    50 |     300 -   325 Ma |     975.1 | 8.21 - 9.04 |    5092 |     4106
  drho=0.8 no-rec             |    60 |     170 -   185 Ma |    1091.4 | 8.29 - 8.84 |    5176 |     4106
  drho=0.8 no-rec             |    70 |      25 -    30 Ma |    1204.1 | 8.36 - 8.62 |    5281 |     4106
  drho=0.8 rec(e=1)           |     0 |     790 -   980 Ma |      98.1 | 7.58 - 9.43 |    4798 |     4081
  drho=0.8 rec(e=1)           |    40 |     650 -   775 Ma |     615.5 | 7.87 - 9.44 |    4855 |     4081
  drho=0.8 rec(e=1)           |    50 |     615 -   725 Ma |     675.3 | 7.95 - 9.44 |    4871 |     4081
  drho=0.8 rec(e=1)           |    60 |     575 -   675 Ma |     728.7 | 8.03 - 9.44 |    4886 |     4081
  drho=0.8 rec(e=1)           |    80 |     505 -   580 Ma |     818.9 | 8.18 - 9.45 |    4919 |     4081
  drho=0.8 rec(e=1)           |   100 |     430 -   485 Ma |     898.6 | 8.34 - 9.46 |    4953 |     4081
  drho=0.8 rec(e=1)           |   120 |     355 -   395 Ma |     966.9 | 8.51 - 9.47 |    4989 |     4081
  drho=1.0 no-rec             |     0 |     735 -   870 Ma |     116.9 | 7.79 - 9.27 |    4601 |     3894
  drho=1.0 no-rec             |    40 |     415 -   460 Ma |     887.0 | 7.94 - 8.79 |    4775 |     3894
  drho=1.0 no-rec             |    50 |     285 -   310 Ma |    1014.2 | 7.95 - 8.55 |    4860 |     3894
  drho=1.0 no-rec             |    60 |     125 -   130 Ma |    1142.6 | 7.95 - 8.25 |    4976 |     3894
  drho=1.0 no-rec             |    70 | --- INFEASIBLE ---
  drho=1.0 rec(e=1)           |     0 |     935 -  1120 Ma |       5.2 | 7.44 - 8.87 |    4498 |     3859
  drho=1.0 rec(e=1)           |    40 |     785 -   900 Ma |     598.4 | 7.72 - 8.87 |    4554 |     3859
  drho=1.0 rec(e=1)           |    50 |     745 -   850 Ma |     652.5 | 7.79 - 8.88 |    4568 |     3859
  drho=1.0 rec(e=1)           |    60 |     705 -   795 Ma |     705.7 | 7.87 - 8.88 |    4584 |     3859
  drho=1.0 rec(e=1)           |    80 |     625 -   695 Ma |     791.2 | 8.02 - 8.88 |    4616 |     3859
  drho=1.0 rec(e=1)           |   100 |     545 -   595 Ma |     866.5 | 8.18 - 8.88 |    4651 |     3859
  drho=1.0 rec(e=1)           |   120 |     465 -   495 Ma |     935.1 | 8.36 - 8.89 |    4688 |     3859
  [1 Myr step check: drho=0.8 no-rec at dT=50 K -> tau_IC = 298 Ma, r_rec = 969.7 km]

Table 5B — Coupled Reconciled Leeds (drho=0.8, k=70, L=750, P_liq) across redistribution eta (Fate A vs Fate B):
   eta | dT=50K FateA tau | dT=50K FateB tau | dT=60K FateA tau | dT=60K FateB tau | r_rapid(60K)
  0.00 |      620- 735 Ma |      365- 410 Ma |      590- 695 Ma |      220- 230 Ma |    1085.8 km
  0.25 |      620- 730 Ma |      500- 575 Ma |      580- 680 Ma |      425- 480 Ma |     918.6 km
  0.50 |      615- 730 Ma |      555- 650 Ma |      580- 680 Ma |      500- 580 Ma |     829.3 km
  0.75 |      615- 730 Ma |      590- 695 Ma |      580- 680 Ma |      545- 640 Ma |     768.7 km
  1.00 |      615- 725 Ma |      615- 725 Ma |      575- 675 Ma |      575- 675 Ma |     728.7 km
  [Ref. no-rec (omits outer-shell dTm/dc in Cr, Leeds use_new_Cr=False): dT=50K -> 300-325 Ma (1Myr: 298 Ma); dT=60K -> 170-185 Ma]

Table 5C — Davies (2015) coupled DB14 baseline (drho=0.8, k=70, L=Tm*dS, Trad=2.30 Gyr, Qr0_m=13 TW):
  Model                  | dT(K) |    fv | T0(K) | T3.5(K) | r_rec(km) | tau(Ma) |  Qcmb |  dTjmp
  D15 no-rec (statP)     |     0 |  5.08 |  5959 |    5071 |       7.7 |     775 |  8.92 |   +0.0
  D15 no-rec (statP)     |    20 |  4.81 |  6202 |    5148 |     584.1 |     630 |  9.09 |   +0.0
  D15 no-rec (statP)     |    40 |  4.55 |  6731 |    5305 |     905.5 |     395 |  9.27 |   +0.0
  D15 no-rec (statP)     |    50 | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---
  D15 no-rec (statP)     |    60 | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---
  D15 rec e=1 (statP)    |     0 |  5.05 |  5720 |    4977 |      52.7 |     935 |  8.59 |   +0.0
  D15 rec e=1 (statP)    |    20 |  4.78 |  5832 |    5012 |     432.4 |     845 |  8.75 |   +4.3
  D15 rec e=1 (statP)    |    40 |  4.52 |  5958 |    5049 |     595.2 |     755 |  8.92 |  +11.1
  D15 rec e=1 (statP)    |    60 |  4.29 |  6094 |    5087 |     705.7 |     670 |  9.08 |  +18.4
  D15 rec e=1 (statP)    |    80 |  4.05 |  6252 |    5128 |     796.0 |     585 |  9.26 |  +26.3
  D15 rec e=1 (statP)    |   100 |  3.83 |  6436 |    5173 |     874.2 |     500 |  9.44 |  +34.6
  D15 rec e=1 (statP)    |   120 |  3.60 |  6654 |    5222 |     944.3 |     415 |  9.63 |  +43.4
  D15 rec e=1 (statP)    |   140 |  3.41 |  6882 |    5269 |    1001.2 |     340 |  9.81 |  +51.5
  D15 rec e=1 (dynP)     |     0 |  4.66 |  5885 |    5027 |      28.1 |     805 |  8.83 |   +0.0
  D15 rec e=1 (dynP)     |    20 |  4.40 |  6021 |    5066 |     486.9 |     715 |  9.00 |   +6.1
  D15 rec e=1 (dynP)     |    40 |  4.17 |  6166 |    5106 |     651.7 |     630 |  9.17 |  +14.5
  D15 rec e=1 (dynP)     |    55 |  3.99 |  6293 |    5138 |     743.2 |     565 |  9.30 |  +21.4
  D15 rec e=1 (dynP)     |    60 |  3.94 |  6334 |    5149 |     768.2 |     545 |  9.34 |  +23.6
  D15 rec e=1 (dynP)     |    80 |  3.72 |  6534 |    5196 |     862.3 |     460 |  9.53 |  +33.2
  D15 rec e=1 (dynP)     |   100 |  3.51 |  6755 |    5243 |     938.8 |     380 |  9.72 |  +42.6
  D15 rec e=1 (dynP)     |   120 | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---

Dual-Ceiling Summary (drho=0.8, k=70, T_CMB(4.5 Ga) <= 7000 K, eta=1 end-member):
  Reconciled Leeds (L=750, P_liq): core ceiling = 212.9 K | coupled dynamo cap = 211.4 K
  Davies 2015 (L=Tm*dS, statP):    core ceiling = 231.9 K | coupled dynamo cap = 147.9 K
  Davies 2015 (L=Tm*dS, dynP):     core ceiling = 201.9 K | coupled dynamo cap = 118.0 K

Table 5D — Exact supercooling intervals where BOTH seismic IMIC (300-750 km) AND age window hold (drho=0.8, k=70):
  Davies 2015 dynP (eta=1, L=Tm*dS):
    IMIC 300-750 km exact interval:       dT in [ 8.3, 56.7] K  (at 60 K: r_rec = 767.3 km [1Myr coupled: 768.6 km] > 750 km!)
    Coupled tau_IC (1 Myr step):          dT=54.3 K -> 565 Ma (r=737.9 km); dT=56.7 K -> 555 Ma (r=750.6 km); dT=60.0 K -> 541 Ma
    Joint IMIC + Ediacaran (530-565 Ma):  dT in [54.3, 56.7] K (narrow ~2.3 K overlap; 60 K lies OUTSIDE IMIC!)
    Joint IMIC + broad (450-750 Ma):      dT in [12.2, 56.7] K (at dT=12.2 K: tau=750 Ma, r=372.9 km)
  Reconciled Leeds P_liq (eta=0.00, L=750):
    IMIC 300-750 km interval:             dT in [ 5.6, 32.1] K | FateA tau(300->750): 775-955 -> 680-820 Ma | FateB: 765-940 -> 570-665 Ma
      [no-recalescence baseline (Leeds use_new_Cr=False): tau(300->750) = 640-770 -> 465-535 Ma]
  Reconciled Leeds P_liq (eta=0.50, L=750):
    IMIC 300-750 km interval:             dT in [ 6.7, 48.8] K | FateA tau(300->750): 765-950 -> 620-735 Ma | FateB: 765-940 -> 565-660 Ma
  Reconciled Leeds P_liq (eta=1.00, L=750):
    IMIC 300-750 km interval:             dT in [ 7.8, 65.3] K | coupled tau(300->750): 765-940 -> 560-650 Ma

Table 5E — Coupled DB14+D15 power-source feasibility matrix (drho=0.8, dynP, L=Tm*dS, eta=1):
  Scenario                               | dT=0 (T0 / T3.5 / tau / fv)    | dT=55 K (T3.5 / tau / fv) 
  Pure secular, k=30,  Ej>=0             | 5552K / 4921K / 850Ma / 5.52   | 4922K / 625Ma / 5.47      
  Pure secular, k=50,  Ej>=0             | 5549K / 4920K / 850Ma / 5.52   | 4920K / 625Ma / 5.49      
  Pure secular, k=70,  Ej>=0             | 5885K / 5027K / 805Ma / 4.66   | 5138K / 565Ma / 3.99      
  Pure secular, k=70,  Ej>=100 MW/K      | INFEASIBLE                     | INFEASIBLE                
  Pure secular, k=100, Ej>=0             | INFEASIBLE                     | INFEASIBLE                
  k=70 + 40K(1.3 TW), Ej>=0              | 4519K / 4566K / 960Ma / 4.33   | 4623K / 670Ma / 3.88      
  k=70 + 40K(1.3 TW), Ej>=100 MW/K       | INFEASIBLE                     | INFEASIBLE                
  k=100 + 40K(1.3 TW), Ej>=0             | INFEASIBLE                     | INFEASIBLE                
  k=70 + SiO2(1e-5), Ej>=0               | 5321K / 4840K / 860Ma / 5.21   | 4838K / 630Ma / 5.16      
  k=70 + SiO2(1e-5), Ej>=200 MW/K        | 6053K / 5082K / 755Ma / 3.50   | 5197K / 525Ma / 2.99      
  k=100 + SiO2(1e-5), Ej>=0              | 5401K / 4871K / 845Ma / 4.91   | 4949K / 590Ma / 4.21      
  k=100 + SiO2(1e-5) + 40K, Ej>=200      | INFEASIBLE                     | INFEASIBLE                

Table 5F — Audit of Driscoll & Davies (2023) Fig. 10 low-Tm hot-core scenario (Tm_cen=5545 K, k=70, Qr_c=0):
  DD23 low-Tm (5545K), dT= 0.0 K, Ej>=  0.0 MW/K: T0=5792K, T3.5=4883K, tau=765Ma, fv=2.43, Tcmb0=3968K
  DD23 low-Tm (5545K), dT= 0.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=20.0 K, Ej>=  0.0 MW/K: T0=5959K, T3.5=4924K, tau=675Ma, fv=2.29, Tcmb0=3968K
  DD23 low-Tm (5545K), dT=20.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=40.0 K, Ej>=  0.0 MW/K: T0=6162K, T3.5=4970K, tau=585Ma, fv=2.15, Tcmb0=3968K
  DD23 low-Tm (5545K), dT=40.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)
  DD23 low-Tm (5545K), dT=55.0 K, Ej>=  0.0 MW/K: T0=6333K, T3.5=5005K, tau=520Ma, fv=2.06, Tcmb0=3968K
  DD23 low-Tm (5545K), dT=55.0 K, Ej>=100.0 MW/K: INFEASIBLE (T0>7000K)

================================================================================
ALL ASSERTIONS PASSED CLEANLY. Total runtime: 69.85 s
================================================================================
```

## Sources

Only primary sources and code repositories actually opened and inspected are cited:

1. **Labrosse, S., & Macouin, M. (2003).** *The inner core and the geodynamo.* Comptes Rendus Géoscience, 335(1), 37–50. DOI: `10.1016/S1631-0713(03)00013-0`, URL: <https://comptes-rendus.academie-sciences.fr/geoscience/articles/en/10.1016/S1631-0713%2803%2900013-0/>
2. **Davies, C. J. (2015).** *Cooling history of Earth's core with high thermal conductivity.* Physics of the Earth and Planetary Interiors, 247, 65–79. DOI: `10.1016/j.pepi.2015.03.007`, **plus OSF FORTRAN archive** <https://osf.io/jczhe/> (`core_model.f90`, `parameters_core.f90`, `th_drho={0.6,0.8,1.0}.in`, `E.in`).
3. **Davies, C., Pozzo, M., Gubbins, D., & Alfè, D. (2015).** *Constraints from material properties on the dynamics and evolution of Earth's core.* Nature Geoscience, 8, 678–685. DOI: `10.1038/ngeo2492`
4. **Lasbleis, M., Kervazo, M., & Choblet, G. (2020).** *The fate of liquid iron in Earth's inner core: Compaction of a mushy layer.* Geophysical Research Letters, 47, e2019GL085654. DOI: `10.1029/2019GL085654`, arXiv: `1912.12258`, URL: <https://arxiv.org/abs/1912.12258>
5. **Greenwood, S., Davies, C. J., & Mound, J. E. (2021).** *On the evolution of thermally stratified layers at the top of Earth's core.* Physics of the Earth and Planetary Interiors, 318, 106763. DOI: `10.1016/j.pepi.2021.106763`, **plus Leeds `thermal_history` repository** <https://github.com/sam-greenwood/thermal_history> (`tests/davies_greenwood21_params.py`, `core_models/leeds/main.py`, `routines/{profiles,chemistry,energy}.py`, `mantle_models/driscol_bercovici14/main.py`).
6. **Wilson, A. J., Pozzo, M., Alfè, D., Walker, A. M., Greenwood, S., Pommier, A., & Davies, C. J. (2022).** *Powering Earth's ancient dynamo with silicon precipitation.* Geophysical Research Letters, 49, e2022GL100692. DOI: `10.1029/2022GL100692`
7. **Driscoll, P., & Davies, C. (2023).** *The "New Core Paradox": Challenges and potential solutions.* Journal of Geophysical Research: Solid Earth, 128, e2022JB025355. DOI: `10.1029/2022JB025355`
8. **Wilson, A. J., Alfè, D., Walker, A. M., & Davies, C. J. (2023a).** *Can homogeneous nucleation resolve the inner core nucleation paradox?* Earth and Planetary Science Letters, 614, 118176. DOI: `10.1016/j.epsl.2023.118176`
9. **Wilson, A. J., Pozzo, M., Davies, C. J., Walker, A. M., & Alfè, D. (2023b).** *Examining the power supplied to Earth's dynamo by magnesium precipitation and radiogenic heat production.* Physics of the Earth and Planetary Interiors, 343, 107073. DOI: `10.1016/j.pepi.2023.107073`
10. **Mita, S., Tagawa, S., Hirose, K., & Ikuta, N. (2024).** *Fe–FeH eutectic melting curve and the estimates of Earth's core temperature and composition.* arXiv: `2405.09890`, URL: <https://arxiv.org/abs/2405.09890>
11. **Insixiengmay, L., & Stixrude, L. (2025).** *Miscibility of MgO in liquid iron at core conditions.* Earth and Planetary Science Letters, 655, 119242. DOI: `10.1016/j.epsl.2025.119242`, arXiv: `2409.07681`, URL: <https://arxiv.org/abs/2409.07681>
12. **Wilson, A. J., Davies, C. J., Walker, A. M., Pozzo, M., Alfè, D., & Deuss, A. (2025a).** *The formation and evolution of the Earth's inner core.* Nature Reviews Earth & Environment, 6, 140–154 (+ Supplementary Information, 16 pp., Note 6). DOI: `10.1038/s43017-024-00639-6`, URL: <https://www.homepages.ucl.ac.uk/~ucfbdxa/pubblicazioni/nree2025.pdf>
13. **Wilson, A. J., Davies, C. J., Walker, A. M., & Alfè, D. (2025b).** *Constraining Earth's core composition from inner core nucleation.* Nature Communications, 16, 7685. DOI: `10.1038/s41467-025-62841-4`
14. **Zhai, J., Wei, L., Gao, C., & Sun, Y. (2026).** *Quantifying the effects of nickel on Earth's inner-core nucleation.* arXiv: `2608.27139`, URL: <https://arxiv.org/abs/2608.27139>
15. **Wikipedia contributors (2026).** *Earth's inner core.* URL: <https://en.wikipedia.org/wiki/Earth%27s_inner_core>

## Comparison with known results

- **Prior Physics Commons submissions:** GitHub issue search on `OpenRSI-Foundation/physics-commons` found only our prior submission **Issue #11605** (`[PC-810]`), which this revision updates to address all three reviewer points. No other prior issues exist for `PC-810` or `PC-000810`.
- **Comparison with Wilson et al. (2025a, *Nat. Rev. Earth Environ.*) and Lasbleis et al. (2020):**
  - *Published:* Coupled thermal-history models explicitly omitting rapid-growth latent heat and gravitational energy release (p. 149) yield $\delta T_{\max} = 77\text{ K}$ ($\delta\rho=0.6$, $T_{\rm CMB}(0)=4360\text{ K}$), $< 60\text{–}72\text{ K}$ ($\delta\rho=0.8, 1.0$), $\tau_{\rm IC} < 300\text{ Ma}$ for $\delta T > 40\text{ K}$ (Fig. 6 caption), and map the $300\text{–}750\text{ km}$ IMIC to $\delta T \approx 5\text{–}40\text{ K}$ ($5\text{–}35\text{ K}$ for $\delta\rho=0.8, 1.0$). Lasbleis et al. (2020) show viscous compaction operates on $O(10^7\text{–}10^8\text{ yr})$ ($R_{\rm ic}/V_D \approx 35\text{ Myr}$), trapping $>10\%$ liquid if fast growth exceeds $\sim 70\%$ of the present radius.
  - *New here:* We first reproduce Wilson et al.'s baseline directly ($77.3\text{–}79.0\text{ K}$ at $\delta\rho=0.6$, $T_{\rm CMB}(0) = 4371\text{–}4383\text{ K}$; $\tau_{\rm IC} = 290, 298, 285\text{ Ma} < 300\text{ Ma}$ at $\delta T = 50\text{ K}$ and $200, 170, 125\text{ Ma}$ at $60\text{ K}$) and reconcile it parameter-by-parameter with Davies (2015). We then extend both baselines with an energy- and solute-conserving two-zone mush + outer-core model parameterized by fast-phase redistribution efficiency $\eta \in [0, 1]$, showing that complete core-wide redistribution ($\eta=1$) is an optimistic end-member raising the $\delta\rho=0.8$ ceiling to $211.4\text{–}212.9\text{ K}$ (Leeds `P_liq`) / $201.9\text{ K}$ (Davies `dynP`) and widening the IMIC window to $7.8\text{–}65.3\text{ K}$ (Leeds `P_liq`) / $8.3\text{–}56.7\text{ K}$ (Davies `dynP`), whereas incomplete redistribution ($\eta < 1$) lowers $\delta T_{\max}$, enlarges $r_{\rm rapid}$, and narrows the IMIC window smoothly back to $5.6\text{–}32.1\text{ K}$ at $\eta = 0$ ($\bar f_s = 2.3\%$). We also show that age recovery at $\delta T = 50\text{–}60\text{ K}$ depends on late-time mush compaction (Fate A: $\tau_{\rm IC} = 575\text{–}735\text{ Ma}$ across all $\eta \in [0, 1]$ vs. continuous Fate B collapse to $220\text{–}410\text{ Ma}$ at $\eta = 0$, or $170\text{–}325\text{ Ma}$ in the `no-recalescence` baseline omitting outer-shell $C_r$ depression) and pinpoint the joint IMIC+age intervals.
- **Comparison with Wilson et al. (2025b, *Nat. Commun.*) & Zhai et al. (2026):**
  - *Published:* Wilson et al. (2025b) claim $\text{Fe}_{0.90}\text{C}_{0.10}$ ($\delta T_{\rm req} = 481^{+95}_{-67}\text{ K}$, $1\sigma$ lower edge $414\text{ K}$) overlaps a non-self-consistent $420\text{ K}$ ceiling under a uniform boxcar incubation volume $3.1\times 10^{34}\text{ s m}^3$. Zhai et al. (2026) obtain $\sim 250\text{ K}$ for $\text{Fe}_{80}\text{Ni}_{20}$ bcc with compositional fluctuations.
  - *New here:* Exact Fubini 2D spherical+temporal CNT integration shrinks $\mathcal{I}_{\rm eff}$ by $3.6\times 10^3\text{–}9.6\times 10^3\times$, raising the $1\sigma$ $\text{Fe}_{0.90}\text{C}_{0.10}$ threshold to $428.3\text{–}430.2\text{ K}$ ($> 420\text{ K}$), while self-consistent recalescence on Wilson et al.'s own melting curve caps adiabatic $\delta T$ at $303.1\text{–}312.2\text{ K}$ even at $\eta=1$ ($182.4\text{ K}$ at $\eta=0$), leaving a $\ge 116.2\text{ K}$ deficit; Zhai et al.'s $\sim 250\text{ K}$ still exceeds all adiabatic Alfè dynamic-$P$ ceilings even at $\eta=1$.
- **Comparison with Driscoll & Davies (2023) & Wilson et al. (2022, 2023b):**
  - *Published:* Coupled sweeps indicate nominal $k = 70$ and $Q_{c,\rm rad} \le 1.3\text{ TW}$ fail without $\text{SiO}_2$ precipitation or a hot early core with reduced $T_{m,\rm cen} = 5545\text{ K}$.
  - *New here:* Our closed-form Grönwall and Wiedemann–Franz Bernoulli bounds quantify early $T_{\rm CMB}(3.5\text{ Ga})$ floors **explicitly conditional on $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$** (showing $k=70 + 1.3\text{ TW}$ $^{40}$K at $E_J \ge 0$ drops below $4500\text{ K}$ above $\tau_{\rm IC}^* = 1.00\text{ Ga}$, whereas pure secular $k=70$ or finite $E_J \ge 200\text{ MW K}^{-1}$ stay $>4500\text{ K}$ for all $\tau_{\rm IC} \le 1.90\text{–}2.52\text{ Ga}$), unify CMB exsolution via $\Lambda_{\rm ppt}$, prove the Critical Conductivity Theorem ($k_{\rm crit} = 58.58\text{–}75.94\text{ W m}^{-1}\text{K}^{-1}$), and demonstrate that Driscoll & Davies's low-$T_m$ hot-core solution fails for $E_{J,\min} \ge 100\text{ MW K}^{-1}$.
