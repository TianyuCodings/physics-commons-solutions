# Inner-Core Nucleation Supercooling, Mushy Recalescence, Growth-Law Separation, Fubini-CNT Audit, and Age-Conditional Early-Dynamo Bounds (PC-000810)

## Result

Within the 1D core–mantle and CNT framework of Davies (2015), Greenwood et al. (2021), Driscoll & Davies (2023), and Wilson et al. (2025a,b), we establish four results—comparing recalescence and no-recalescence under one growth law while isolating growth-law effects separately:

1. **Unified growth-law comparison, baseline bridge, & incomplete recalescence ($\eta\in[0,1]$):**
   - *Baseline bridge:* Code differences ($T_{m,\rm Fe}$, $P_{\rm liq}$, adiabat, Si) bridge Davies (2015) (60.9 K) to Leeds/Wilson et al. (2025a) (77 K, 4360 K) at $\delta\rho=0.6$ $\to$ **79.0 K** (4371 K).
   - *Unified Growth Law A (`Cr_tab`/`Tc_eq_rev`, $dT_m/dc\ne 0$, Table 5A):* All modes agree at 0 K (650–770, 790–980, 935–1120 Ma; 1 Myr diff 0 Myr). Omitting thermal recalescence (`no-rec(comp-eq)`) stays **$>300$ Ma** at 40–60 K for all compositions (305–335, 425–480 [swap 435–490], 520–590 Ma at 60 K vs. `rec(eta=1)` 440–495, 575–675, 705–795 Ma). Thus `>40 K -> <300 Ma` does **not** come solely from omitting recalescence. At $\delta\rho=0.8$, 60 K, 575–675 $\to$ 170–185 Ma separates into: (i) omitting thermal recalescence (-150 to -195 Myr, $>300$ Ma); (ii) omitting fast-phase solute export (`Fate B, eta=0`: -205 to -250 Myr to 220–230 Ma); (iii) switching to **Growth Law B** (`Cr_pre`/`Tc_pre_rev`, $dT_m/dc=0$, Table 5A-GL), shifting ages **-60 to -250 Myr at 0 K** and -45 to -50 Myr (170–185 Ma; 297 Ma at 50 K).
   - *Incomplete export ($\eta\in[0,1]$):* Local freezing ($\eta=0$, $L/c_p=1049$–$1401$ K) gives $\bar f_s=1.0$–$2.6\%$ ($\tau_{\rm cond}=37.8$–$626.2$ Myr; compaction 35.2 Myr), so $\eta=1$ is a convective/slurry end-member. On Leeds ($\delta\rho=0.8, P_{\rm liq}$), $\eta=0\to 1$ shifts $\delta T_{\max}$ from 71.8 to 211.4 K (Davies `dynP`: 43.7 to 200.6 K [201.9 K eq.]), $r_{\rm rapid}(60\text{ K})$ from 1085.4 to 724.0 km, and IMIC (300–750 km) from 5.6–32.1 to 7.8–65.3 K (Davies `dynP`: 6.8–22.1 to 8.3–56.7 K). Compaction (Fate A) keeps 575–695 Ma; uncompacted melt (Fate B) falls to 220–230 Ma.

2. **Fubini 2D CNT audit:** 1D Fubini reduction (err. $4.61\times 10^{-15}$) shrinks $\mathcal{I}_{\rm eff}$ by $3.6\times 10^3$–$9.6\times 10^3\times$, lifting $\text{Fe}_{0.90}\text{C}_{0.10}$ $\delta T_{\rm req}$ to **500.3/502.5 K** ($1\sigma$ lower edge **428.3/430.2 K** $>420$ K), $\ge 116.2$ K above its adiabatic ceiling (303.1–312.2 K at $\eta=1$; 182.4 K at $\eta=0$). Zhai et al.'s $\sim 250$ K exceeds all Alfè `dynP` ceilings (163.0–233.5 K).

3. **Age-conditional pre-ICN bounds & $k_{\rm crit}$:** Grönwall/Bernoulli $T_{\rm CMB}(3.5\text{ Ga})$ floors fall with $\tau_{\rm IC}$: $k=70+1.3$ TW $^{40}$K ($E_J\ge 0$) drops from 4601.4 (0.5 Ga) and 4580.3 (0.6 Ga) to 4499.4 (1.0 Ga) and 4406.5 K (1.5 Ga; $\tau_{\rm IC}^*=1.00$ Ga, WF 1.16 Ga); pure secular $k=70$ or $E_J\ge 200$ stay $>4500$ K to $\tau_{\rm IC}^*=1.90$–$2.52$ Ga. $\text{SiO}_2$ gives $\Lambda_{\rm ppt}=0.173$–$1.151$; $k_{\rm crit}=58.58$–$75.94$ W/m/K.

4. **Dual ceilings, joint IMIC+age windows, & early dynamo:** Coupled 7000 K caps confirm $k_{\rm crit}$ (118.0 vs. 201.9 K Davies `dynP`; 211.4 vs. 212.9 K Leeds). On Davies `dynP` ($\eta=1$), $r_{\rm rec}(60\text{ K})=767.3$ km (768.6 km 1 Myr) is **outside** 300–750 km; IMIC spans [8.3, 56.7] K, overlapping 530–565 Ma only on **[54.3, 56.7] K** (450–750 Ma: [12.2, 56.7] K). Only $\text{SiO}_2$ sustains $k=70, E_J\ge 200$ or $k=100, E_J\ge 0$; Driscoll & Davies's low-$T_m$ case fails for $E_J\ge 100$ MW/K.

## Claim

improvement of the published record

## Which open part

PC-000810 asks (i) *when Earth's solid inner core first nucleated* given supercooling kinetics and seismic/paleomagnetic constraints, and (ii) *what power sources sustained the pre-ICN geodynamo* back to $\ge 3.4$–$3.5$ Ga.

We advance three open gaps in the 2023–2026 literature:
1. **Recalescence, mushy export, & growth-law separation (Wilson et al., 2025a; Lasbleis et al., 2020; Zhai et al., 2026):** We reconcile Davies (2015) and Leeds `thermal_history`, compare recalescence vs. no-recalescence under one unified equilibrium growth law ($dT_m/dc\ne 0$) while isolating omitting $dT_m/dc$ in $C_r$, model incomplete export ($\eta\in[0,1]$) with Fate A/B compaction, and map exact joint IMIC+age intervals.
2. **Self-consistent 2D CNT audit (Wilson et al., 2025b; Zhai et al., 2026):** We replace the boxcar volume with the Fubini-reduced 2D spherical+temporal CNT integral and test each alloy against its own adiabatic recalescence ceiling ($\eta=1, 0$).
3. **Age-conditional pre-ICN bounds (Driscoll & Davies, 2023; Wilson et al., 2022, 2023b):** We derive closed-form pre-ICN $T_{\rm CMB}(3.5\text{ Ga})$ floors conditional on $\tau_{\rm IC}\in[0.5,1.5]$ Ga, prove the Critical Conductivity Theorem, and audit coupled DB14 feasibility for finite $E_{J,\min}>0$.

**Still open:** Identifying an Fe–Ni–light-element or heterogeneous pathway below $\sim 70$–$210$ K; constraining $\eta$ via 3D slurry/mush dynamics; narrowing core $k$ and mantle heat-flux history.

## Derivation

All governing equations and parameters are taken verbatim from Davies (2015, Tables 1–4 & OSF `core_model.f90` / `th_drho={0.6,0.8,1.0}.in` / `E.in`), Davies, Pozzo, Gubbins & Alfè (2015, Table 1), Greenwood, Davies & Mound (2021, Tables 1–2, Eq. 9) and the Leeds `thermal_history` codebase (`tests/davies_greenwood21_params.py`, `core_models/leeds/main.py`, `routines/{profiles,chemistry,energy}.py`, `mantle_models/driscol_bercovici14/main.py`), Lasbleis, Kervazo & Choblet (2020), Driscoll & Davies (2023), Wilson et al. (2022, 2023a,b, 2025a + SI Note 6, 2025b Table 1 & Author Correction Eqs. 7–16), Mita et al. (2024), Insixiengmay & Stixrude (2024), and Zhai et al. (2026).

### 1. Reconciling Core Baselines and Separating the Inner-Core Growth Law

Both 1D spherically symmetric core models solve global mass, solute, energy, and entropy conservation on $0 \le r \le r_o = 3480\text{ km}$ ($r_{i,\rm now} = 1221\text{ km}$, $P_{\rm CMB} = 139\text{ GPa}$, $c_p = 715\text{ J kg}^{-1}\text{K}^{-1}$) for the three Fe–O–Si compositions matching Masters & Gubbins (2003) $\delta\rho = 0.6, 0.8, 1.0\text{ g cm}^{-3}$: $(x_{\rm O}, x_{\rm Si}) = (0.08, 0.10)$, $(0.13, 0.08)$, and $(0.17, 0.02)$.

**Step-by-step parameter bridge (Table 1A):** Four verified code differences account for the static no-recalescence ceiling difference at $\delta\rho = 0.6$ ($60.9\text{ K}$, $T_{\rm CMB}(0)=4349\text{ K}$ in Davies 2015 `th_drho=0.6.in` vs. $77\text{ K}$, $T_{\rm CMB}(0)=4360\text{ K}$ in Wilson et al., 2025a, p. 145):
1. **Pure-Fe melting polynomial $T_{m,\rm Fe}(P)$:** Switching from Davies (2015)'s 4th-order fit ($1445.18 + 34.5262 P - 0.131194 P^2 + 3.07266\times 10^{-4} P^3 - 2.73634\times 10^{-7} P^4$) to the Leeds 3rd-order Alfè (2002) fit ($1498.55 + 27.3351 P - 0.0664736 P^2 + 7.94628\times 10^{-5} P^3$, $P$ in GPa) adds $+51.6\text{ K}$ ($\to 112.4\text{ K}$).
2. **Static pressure profile $P(r)$:** Leeds `routines/profiles.py` integrates $P(r)$ once at initialization with $r_i = 0$, holding static all-liquid $P_{\rm liq}(r)$ ($\Delta P = 31.90\text{ GPa}$ vs. $34.99\text{ GPa}$ on $P_{\rm now}$), shifting the ceiling by $-32.6\text{ K}$ ($\to 79.8\text{ K}$). Consequently, dynamic hydrostatic pressure evolution $P(r; r_i)$ shifts the $\eta = 1$ ceiling by only $-5.6\text{ to }-7.2\text{ K}$ relative to Leeds static $P_{\rm liq}$, versus $-28.8\text{ to }-31.3\text{ K}$ relative to Davies static $P_{\rm now}$ ($P_{\rm liq}(0)=363.24\text{ GPa}$ vs. $P_{\rm now}(0)=367.19\text{ GPa}$, $\Delta P = -3.95\text{ GPa}$).
3. **Adiabat $f_{\rm ad}(r) = T_a(r)/T_c$:** Switching to the Leeds universal cubic adiabat ($f_{\rm ad}(1221) = 0.96383$, $f_{\rm ad}(3480) = 0.72739$) shifts the ceiling by $-2.5\text{ K}$ ($\to 77.3\text{ K}$, $T_{\rm CMB}(0)=4303\text{ K}$) and makes static ceilings strictly decrease with $\delta\rho$ ($79.0 > 71.8 > 66.2\text{ K}$, whereas Davies `th_drho=0.8.in` has positive linear $T_1$ and peaks at $65.8\text{ K}$).
4. **Si chemical potentials & latent heat:** Using `davies_greenwood21_params.py` Si potentials ($\Delta\mu_{\rm Si}=-0.25$, $\lambda_{\rm Si}^l=3.5$, $\lambda_{\rm Si}^s=0\text{ eV}$, $\text{mm}=[56,16,28]$) adds $+1.7\text{ K}$ (**$79.0\text{ K}$**, $T_{\rm CMB}(0)=4371\text{ K}$); Wilson et al. (2025a, SI Note 6) adopt $L = 750\text{ kJ kg}^{-1}$ (we report both $L = 750\text{ kJ kg}^{-1}$ and $L = T_m\Delta S$).

**Explicit separation of the two post-ICN inner-core growth laws:** In slow equilibrium growth, differentiating the ICB freezing condition $T_c f_{\rm ad}(r_i) = T_m(P(r_i), c_{\rm oc}(r_i))$ with respect to $T_c$ yields:
$$C_r \equiv \frac{dr_i}{dT_c} = \left[\left.\frac{\partial T_m}{\partial r}\right|_{r_i} + \sum_X \frac{\partial T_m}{\partial c_X^l} C_c^X - \left.\frac{\partial T_a}{\partial r}\right|_{r_i}\right]^{-1} f_{\rm ad}(r_i), \qquad C_c^X = \frac{dc_X^l}{dr_i}.$$
Direct inspection of the published codebases reveals two distinct formulations:
- **Growth Law A (Equilibrium growth law, `Cr_tab` & `Tc_eq_rev`, $dT_m/dc \ne 0$):** Retains the outer-core compositional liquidus depression $\sum_X (\partial T_m/\partial c_X^l) C_c^X < 0$ in the denominator of $C_r$ and in the equilibrium ICB temperature $T_c^{\rm eq}(r_i)$, matching Leeds `thermal_history` with `use_new_Cr = True` (`routines/energy.py`). Because compositional enrichment depresses $T_m(r_i)$ as $r_i$ grows, $|C_r|$ is smaller and the core must cool further to freeze $1221\text{ km}$, producing **older** inner cores even at $\delta T = 0\text{ K}$.
- **Growth Law B (Non-depressing growth law, `Cr_pre` & `Tc_pre_rev`, $dT_m/dc = 0$):** Sets $\partial T_m/\partial c_X^l = 0$ in $C_r$ and $T_c(r_i)$, matching Davies (2015, Eq. 3 & `core_model.f90`), Greenwood, Davies & Mound (2021, Eq. 9), and the default Leeds `thermal_history` flag `use_new_Cr = False`. Because $|C_r|$ is larger, the inner core grows faster for a given $Q_{\rm CMB}$, shortening $\tau_{\rm IC}$ by **$-60\text{ to }-250\text{ Myr}$ even at $\delta T = 0\text{ K}$** (where there is nothing to recalesce).

In Revision Round 1, `run_coupled` inadvertently paired `recalescence` with Growth Law A and `no_recalescence` with Growth Law B, conflating the $-60\text{ to }-250\text{ Myr}$ growth-law offset with recalescence. Here we enforce **one unified growth law** in every recalescence vs. no-recalescence comparison (Growth Law A in Tables 5A, 5B, 5C, 5D, 5E; Growth Law B in Table 5A-GL) and report the growth-law shift separately.

### 2. Pillar 1: Energy- and Solute-Conserving Two-Zone Mushy-Zone Recalescence Model ($\eta \in [0, 1]$)

Let nucleation occur at $T_c^{\rm pre} = T_m(P_{\rm liq}(0), c_{\rm pre}) - \delta T$ from bulk composition $c_{\rm pre}^X = (M_{\rm oc,now} c_{\rm now}^X + M_{\rm ic,now} c_s^X)/M_c$. Because the Stefan temperature $L/c_p = 1049.0\text{ K}$ ($L=750\text{ kJ kg}^{-1}$) to $1401.2\text{ K}$ ($L=T_m\Delta S$) far exceeds $\delta T$, purely local adiabatic recalescence freezes only $f_{s,\rm loc}(r) = c_p [T_m(r) - T_a^{\rm pre}(r)]/L(r)$ ($9.5\text{–}19.1\%$ or $7.1\text{–}14.3\%$ at $r=0$ for $\delta T = 100\text{–}200\text{ K}$, and only $\bar f_s = 1.0\text{–}2.6\%$ averaged over $r \le r_{\rm sc}$). Conductive heat export over $300\text{–}1221\text{ km}$ requires $\tau_{\rm cond} = r^2/(\pi^2\kappa_{\rm th}) = 37.8\text{–}626.2\text{ Myr}$ ($\kappa_{\rm th} = 7.65\times 10^{-6}\text{ m}^2\text{s}^{-1}$ at $k = 70\text{ W m}^{-1}\text{K}^{-1}$, diffusion length $0.16\text{–}4.91\text{ km}$ in $10^2\text{–}10^5\text{ yr}$), and viscous two-phase compaction requires $R_{\rm ic}/V_D \approx 35.2\text{ Myr}$ (Lasbleis, Kervazo & Choblet, 2020). Full core-wide redistribution on $10^2\text{–}10^5\text{ yr}$ ($\eta = 1$) therefore requires vigorous turbulent buoyant slurry/plume convection and is treated strictly as an **explicit upper end-member assumption**.

Partitioning the post-recalescence core into an inner mush/solid sphere $0 \le r \le r_{\rm rapid}$ (mean solid fraction $\bar f_s$, trapped melt $\bar\phi = 1 - \bar f_s$, self-consistent hydrostatic pressure $P(r; r_{\rm rapid}, \bar f_s)$ from $\rho_{\rm mush} = \bar f_s\rho_{\rm ic} + (1-\bar f_s)\rho_{\rm oc}$) and an adiabatic outer core $r_{\rm rapid} \le r \le r_o$ ($C_{\rm oc} = \int_{r_{\rm rapid}}^{r_o} 4\pi r^2\rho c_p f_{\rm ad}\,dr$), let $\eta \in [0, 1]$ be the fast-phase outer-core heat/solute export efficiency (minimum melt $\phi_{\rm min} \in [0, 0.1]$). Then $c_{\rm oc}^X = [M_c c_{\rm pre}^X - \eta(1-\phi_{\rm min}) M_{\rm rapid} c_s^X]/[M_c - \eta(1-\phi_{\rm min}) M_{\rm rapid}]$, $T_c^{\rm post} = T_m(P(r_{\rm rapid}; r_{\rm rapid}, \bar f_s), c_{\rm oc})/f_{\rm ad}(r_{\rm rapid})$, and exact two-zone energy conservation reads:
$$C_{\rm oc}\bigl(T_c^{\rm post} - T_c^{\rm pre}\bigr) = \eta\Bigl[(1 - \phi_{\rm min})\bigl(\mathcal{L}(r_{\rm rapid}) + \mathcal{G}(r_{\rm rapid})\bigr) - \Delta U_{\rm mush}(T_c^{\rm pre})\Bigr],$$
with $\Delta U_{\rm mush}(T_c^{\rm pre}) = \int_0^{r_{\rm rapid}} 4\pi r^2\rho c_p [T_m^{\rm post}(r) - T_c^{\rm pre} f_{\rm ad}(r)]\,dr$, $\bar f_{s,\rm loc} = \Delta U_{\rm mush}/\mathcal{L}(r_{\rm rapid})$, and $\bar f_s = \bar f_{s,\rm loc} + \eta(1 - \phi_{\rm min} - \bar f_{s,\rm loc})$.
- **At $\eta = 0$:** $T_c^{\rm post} = T_c^{\rm pre}$, $c_{\rm oc} = c_{\rm pre}$, $r_{\rm rapid} = r_{\rm sc}(\delta T)$, $\bar f_s = 1.0\text{–}2.6\%$, reproducing the exact static no-recalescence ceilings.
- **At $\eta = 1$:** Recovers the global state-function balance up to the non-adiabatic inner-core excess $\Delta U_{\rm ic,ex}/C_{\rm cen} \le 1.37\text{ K}$. Direct evaluation of hydrostatic pressure work $\int \alpha_T T_a (P_{\rm now} - P_{\rm liq})\,dV / C_{\rm cen}$ ($\alpha_T = 1.35\times 10^{-5}\text{ K}^{-1}$, Davies 2015 Table 1) gives $+1.17\text{ K}$ (consistent with Davies 2015 Table 4, where adding pressure heating $Q_P + Q_{PL} = 1.06\text{ TW}$ adds $+26\text{ Myr}$, $451 \to 477\text{ Myr}$). Setting $r_{\rm rapid} = 1221\text{ km}$ yields the five-term additive decomposition $\delta T_{\max}^{\rm core} = \delta T_{\rm no-rec,stat} + \delta T_{\rm comp} + \delta T_L + \delta T_g + \delta T_{P,\rm hyd}$ (Table 1B).

For subsequent evolution at $\eta < 1$ under unified Growth Law A, we test two bounding fates for the trapped melt $1 - \bar f_s(\eta)$: **Fate A** (eventual solidification/compaction to $\phi_{\rm now} \le 0.1$, releasing residual $E_{\rm mush,rem}$ and preserving $\tau_{\rm IC}(\delta T)$ across $\eta \in [0, 1]$ whenever $\delta T \le \delta T_{\max}(\eta)$) and **Fate B** (frozen-in uncompacted melt $\phi_{\rm now} = 1 - \bar f_s(\eta)$, omitting fast-phase energy and solute release inside $r_{\rm rapid}$ while retaining Growth Law A in the outer shell $r_{\rm rapid} \to 1221\text{ km}$).

### 3. Pillar 2: Exact Fubini Reduction of the 2D Spherical+Temporal CNT Nucleation Integral

Using CNT (Wilson et al., 2025b, Eqs. 7–16 after Author Correction `10.1038/s41467-025-66094-z`, Table 1), the local nucleation waiting time is $\tau_w(\delta T) = \tau_0\exp[\Delta G^*/(k_B(T_m - \delta T))]$ with $\Delta G^* = \frac{16\pi}{3}\gamma^3/(g^{sl})^2$ and $g^{sl} = h_f(\delta T/T_m)(1 - h_c\,\delta T)$. For a spherical core cooling centrally at rate $R_{\rm cool}$ with local supercooling $\delta T_{\rm loc}(r, t) = R_{\rm cool} t - \Delta\beta\,r^2$, changing variables to $u = R_{\rm cool} t \in [0, \delta T_p]$ and $x = u - \Delta\beta\,r^2$ and applying Fubini's theorem reduces the 2D radial–temporal expected nucleus count identically to a 1D integral:
$$N_{\rm nuc}(\delta T_p) = \int_0^{\delta T_p/R_{\rm cool}} dt \int_0^{\min(\sqrt{R_{\rm cool} t/\Delta\beta},\, r_{\rm cap})} \frac{4\pi r^2}{\tau_w(R_{\rm cool} t - \Delta\beta\,r^2)}\,dr = \frac{4\pi}{3\,R_{\rm cool}\,\Delta\beta^{3/2}} \int_0^{\delta T_p} \frac{[\min(\delta T_p - x,\;\Delta\beta\,r_{\rm cap}^2)]^{3/2}}{\tau_w(x)}\,dx.$$
Exponential localization near $r = 0$ shrinks $\mathcal{I}_{\rm eff} = N_{\rm nuc}\tau_w(\delta T_p)$ by $3.6\times 10^3\text{–}9.6\times 10^3\times$ relative to the uniform boxcar $3.1\times 10^{34}\text{ s m}^3$ (verified against 2D Gauss–Legendre quadrature to $4.61\times 10^{-15}$), raising $\text{Fe}_{0.90}\text{C}_{0.10}$ $\delta T_{\rm req}$ to $500.3/502.5\text{ K}$ and its $1\sigma$ lower edge to $428.3/430.2\text{ K}$ ($> 420\text{ K}$), $\ge 116.2\text{ K}$ above its self-consistent adiabatic ceiling ($303.1\text{–}312.2\text{ K}$ at $\eta=1$; $182.4\text{ K}$ at $\eta=0$).

### 4. Pillar 3: Age-Conditional Pre-ICN Grönwall & Bernoulli Bounds and Critical Conductivity Theorem

Prior to ICN ($r_i = 0$, $s = -t \in [\tau_{\rm IC}, t_{\rm pm}]$), requiring $E_J(s) \ge E_{J,\min}$ eliminates the pre-ICN mantle heat flux $Q_{\rm CMB}(s)$ from the Davies (2015) entropy balance:
$$(S_0 + P_{\rm ppt})\frac{1}{T_o}\frac{dT_o}{ds} + \frac{R_0 Q_{r,0} e^{\lambda_K s}}{T_o} \ge E_k(T_o) + E_a + E_{J,\min},$$
where $S_{\rm eff} = S_0(1 + \Lambda_{\rm ppt})$ and $\Lambda_{\rm ppt} = \alpha_{\rm ppt} C_{\rm ppt}\int_0^{r_o} 4\pi r^2\rho|\psi|\,dr / S_0$ ($\Lambda_{\rm ppt} = 0.173, 0.575, 1.151$ for CMB $\text{SiO}_2$ at $C_{\rm Si} = 3\times 10^{-6}, 10^{-5}, 2\times 10^{-5}\text{ K}^{-1}$, Wilson et al., 2022; whereas bottom-up MgO exsolution gives $\Lambda_{\rm MgO}^{\rm eff} \le 0$, Insixiengmay & Stixrude, 2024).
- **Constant $k$ (Grönwall bound, rel. err. $1.03\times 10^{-13}$ vs. RK45):** With $\gamma = (E_k + E_a + E_{J,\min})/S_{\rm eff}$ and $\beta_r = R_0 Q_{r,0}/S_{\rm eff}$,
  $$T_o(t_{\rm pm}) \ge T_o^{\rm pre}(\delta T)\,e^{\gamma(t_{\rm pm} - \tau_{\rm IC})} - \frac{\beta_r}{\lambda_K - \gamma}\Bigl[e^{\lambda_K t_{\rm pm}} - e^{\gamma(t_{\rm pm} - \tau_{\rm IC}) + \lambda_K \tau_{\rm IC}}\Bigr].$$
  Because $\tau_{\rm IC}$ depends on post-ICN mantle heat flow, this bound is **explicitly conditional on $\tau_{\rm IC}$** (decreasing monotonically with $\tau_{\rm IC}$, Table 4B) and strictly independent of the pre-ICN heat-flux path on $[\tau_{\rm IC}, t_{\rm pm}]$.
- **Wiedemann–Franz $k \propto T_o$ (Bernoulli bound, rel. err. $6.98\times 10^{-15}$):** Strictly tighter than constant $k$ (Table 4A, 4B), confirming constant $k$ as the conservative floor.
- **Critical Conductivity Theorem:** Differentiating $\ln T_o^{\min}(t_{\rm pm})$ at $\delta T = 0$ with $\tau_{\rm IC}(\delta T) = \tau_{\rm IC}(0)(1 - \delta T/\delta T_{\max}^{\rm core})$ yields the exact sign-flip threshold:
  $$\left.\frac{\partial \ln T_o^{\min}(t_{\rm pm})}{\partial \delta T}\right|_{\delta T=0} \gtrless 0 \iff E_k + E_a + E_{J,\min} \gtrless \frac{S_{\rm eff}}{C_{\rm cmb}}\frac{\bar Q_{\rm CMB}^{\rm post}}{T_o^{\rm nuc}},$$
  giving $k_{\rm crit} = 58.58$ (Davies radial $k$) / $67.27$ (Davies uniform $k$) / $75.94\text{ W m}^{-1}\text{K}^{-1}$ (Leeds uniform $k$) at $\bar Q_{\rm CMB}^{\rm post} = 9.2\text{ TW}$, $E_J = 0$.

### 5. Pillar 4: Coupled DB14 Forward Evolution — Unified Growth-Law Comparison and Separate Growth-Law Audit

We couple both the **Reconciled Leeds baseline** ($L = 750\text{ kJ kg}^{-1}$, static $P_{\rm liq}$, $g_m = 10\text{ m s}^{-2}$, $Q_{r0,m} = 15\text{ TW}$, $\tau_{\rm rad} = 2.50\text{ Gyr}$) and the **Davies (2015) baseline** ($L = T_m\Delta S$, `statP` and `dynP`, $g_m = 9.8\text{ m s}^{-2}$, $Q_{r0,m} = 13\text{ TW}$, $\tau_{\rm rad} = 2.30\text{ Gyr}$) to the Driscoll & Bercovici (2014) mobile-lid mantle model ($f_\nu \in [1, 20]$, $T_{\rm CMB}(4.5\text{ Ga}) \le 7000\text{ K}$, $T_m(0) = 2320 \pm 50\text{ K}$, $Q_{\rm surf}(0) = 38 \pm 2\text{ TW}$, $r_i(0) = 1221\text{ km}$, $E_J \ge E_{J,\min}$ for $3.5\text{ Gyr}$).

To isolate recalescence cleanly from the growth law, `run_coupled` accepts independent `growth_law` (`'eq'` = Growth Law A vs. `'pre'` = Growth Law B) and `rec_mode` arguments:
1. **Unified Growth Law A comparisons (Tables 5A, 5B, 5C):** On Reconciled Leeds (`Cr_tab` / `Tc_eq_rev`, Table 5A), we compare four physically distinct branches on the **same** growth law:
   - `rec(eta=1)`: energy- and solute-conserving recalescence ($\eta = 1$);
   - `no-rec(comp-eq)`: omits thermal recalescence only ($T_c$ stays at $T_c^{\rm pre}$ with equilibrium solute rejection to $r_{\rm eq}$, then grows under `Cr_tab`);
   - `no-rec(stall-cl)`: omits thermal recalescence with zero fast-phase solute export ($r_{\rm init} = r_{\rm sc}$, pure thermal stall with $dr_i/dt = 0$ until $T_c$ cools to $T_c^{\rm eq}(r_{\rm sc})$, then grows under `Cr_tab`);
   - `no-rec(FateB e=0)`: two-zone $\eta = 0$ uncompacted-melt limit (no fast-phase energy or solute release inside $r_{\rm sc}$; subsequent outer-shell growth $r_{\rm sc} \to 1221\text{ km}$ under `Cr_tab`).
   - We also run the reviewer's exact direct-swap variant (`no_recalescence_stall_swap`: replacing `Cr_pre`/`Tc_pre_rev` directly with `Cr_tab`/`Tc_eq_rev` at $r_{\rm init} = r_{\rm sc}$).
   At $\delta T = 0\text{ K}$, **every branch agrees identically** (within $\pm 5\text{ Myr}$ step quantization; exact `0 Myr` difference at 1 Myr step: `980 Ma` vs. `980 Ma` at $\delta\rho = 0.8$). Crucially, omitting thermal recalescence alone (`no-rec(comp-eq)`) stays **strictly $> 300\text{ Ma}$** at $40, 50, 60\text{ K}$ across all three compositions ($\delta\rho = 0.6$: `440–500`, `375–415`, `305–335 Ma`; $\delta\rho = 0.8$: `570–670`, `500–575`, `425–480 Ma` [direct swap: `435–490 Ma` at $60\text{ K}$, reproducing the reviewer's `~430–490 Ma`]; $\delta\rho = 1.0$: `675–785`, `600–690`, `520–590 Ma`). Even `no-rec(FateB e=0)` remains $> 300\text{ Ma}$ at $40\text{–}50\text{ K}$ (`320–355`, `365–410`, `375–405 Ma` at $50\text{ K}$) and crosses $< 300\text{ Ma}$ only at $60\text{ K}$ (`230–245`, `220–230`, `160–165 Ma`). On Davies (2015) unified Growth Law A (Table 5C), all modes agree identically at $0\text{ K}$ (`935 Ma` `statP`, `805 Ma` `dynP`), and `no-rec(comp-eq)` reaches `435 Ma` at $60\text{ K}$ (`statP`) and `400 Ma` at $40\text{ K}$ (`dynP`).
2. **Isolated Growth Law B sensitivity (Table 5A-GL & Table 5C note):** Switching separately from Growth Law A to Growth Law B (`Cr_pre` / `Tc_pre_rev`, $dT_m/dc = 0$) shifts $\tau_{\rm IC}$ downward **already at $\delta T = 0\text{ K}$** by **$-60\text{ to }-80\text{ Myr}$** ($\delta\rho = 0.6$: `590–690 Ma`), **$-120\text{ to }-175\text{ Myr}$** ($\delta\rho = 0.8$: `670–805 Ma`), and **$-200\text{ to }-250\text{ Myr}$** ($\delta\rho = 1.0$: `735–870 Ma`) on Reconciled Leeds, and by **$-160\text{ Myr}$** (`statP`, `775 Ma`) / **$-125\text{ Myr}$** (`dynP`, `680 Ma`) on Davies (2015). Within Growth Law B, `rec_pre(eta=1)` and `no-rec_pre` again agree at $0\text{ K}$ and `rec_pre(eta=1)` remains $> 300\text{ Ma}$ at $60\text{ K}$ (`380–420`, `450–510`, `500–565 Ma`), whereas `no-rec_pre` crosses $< 300\text{ Ma}$ at $50\text{ K}$ (`285–310`, `300–325 [1 Myr: 297]`, `285–315 Ma`) and $60\text{ K}$ (`200–210`, `170–185`, `125 Ma`). We therefore **withdraw** the earlier claim that Wilson et al. (2025a)'s `>40 K -> <300 Ma` result comes solely from omitting recalescence and report the exact three-factor separation at $\delta\rho = 0.8, 60\text{ K}$ (`575–675 -> 170–185 Ma`): (i) omitting thermal recalescence alone at fixed Growth Law A (`-150 to -195 Myr`, staying $>300\text{ Ma}$); (ii) additionally omitting fast-phase solute export (`Fate B, eta=0`: `-205 to -250 Myr` to `220–230 Ma`); (iii) switching Growth Law A $\to$ B (`-45 to -50 Myr`, or `-125 to -165 Myr` with recalescence), compounded in Wilson et al. (2025a) by higher post-ICN $Q_{\rm CMB}(0) = 9.1\text{–}9.9\text{ TW}$.
3. **Dual ceilings, exact joint IMIC+age intervals, & power-source audit (Tables 5D–5F):** Coupled $7000\text{ K}$ caps directly confirm the Critical Conductivity Theorem (Davies `dynP`: $k = 70 > k_{\rm crit} = 67.27 \implies \delta T_{\max}^{\rm dyn} = 118.0\text{ K}$ vs. $201.9\text{ K}$ core ceiling; Leeds: $k = 70 < k_{\rm crit} = 75.94 \implies 211.4\text{ K}$ vs. $212.9\text{ K}$). Table 5D pins down the exact 1 Myr overlap between IMIC (`300–750 km`) and age windows: on Davies `dynP` ($\eta = 1$), $r_{\rm rec}(60\text{ K}) = 767.3\text{ km}$ (`768.6 km` coupled 1 Myr)—like the earlier Round-0 `772.0 km` figure—lies strictly **outside** `300–750 km`; exact IMIC holds on $[8.3, 56.7]\text{ K}$, overlapping Ediacaran renewal (`530–565 Ma`) only on $[54.3, 56.7]\text{ K}$ and `450–750 Ma` on $[12.2, 56.7]\text{ K}$. Tables 5E–5F confirm only $\text{SiO}_2$ exsolution sustains $k = 70, E_J \ge 200\text{ MW K}^{-1}$ or $k = 100, E_J \ge 0$, while Driscoll & Davies (2023)'s low-$T_m$ scenario fails for $E_J \ge 100\text{ MW K}^{-1}$.

## Verification

`verify.py` (Python 3 using only the standard library, `numpy`, and `scipy`; zero network or external file I/O) reproduces every number in this write-up and runs automated `assert` checks verifying:
1. Davies (2015) Table 3 and `E.in` benchmarks ($\rho_{0,\rm oc}(0) = 12606.643\text{ kg m}^{-3}$, $E_k = 542.23\text{ MW K}^{-1}$, $|\tilde Q_s| = 1.6229\times 10^{27}\text{ J K}^{-1}$), recalescence energy residual ($1.00\times 10^{-14}$), direct hydrostatic pressure-work integral ($+1.17\text{ K}$), and the four-step reconciliation bridge ($60.9 \to 77.3\text{–}79.0\text{ K}$).
2. Additive $\delta T_{\max}^{\rm core}$ decompositions, two-zone incomplete redistribution monotonicity across $\eta \in [0, 1]$, endpoint agreement at $\eta = 0$, and multi-alloy melting-curve ceilings.
3. Exact Wilson et al. (2025b) Table 1 boxcar reproduction, 1D Fubini vs. 2D Gauss–Legendre check ($4.61\times 10^{-15}$), and $\ge 116.2\text{ K}$ self-consistency impossibility deficit.
4. Closed-form Grönwall ($1.03\times 10^{-13}$) and Wiedemann–Franz Bernoulli ($6.98\times 10^{-15}$) bounds vs. RK45, age-conditional $T_{\rm CMB}(3.5\text{ Ga})$ floors across $\tau_{\rm IC} \in [0.5, 1.5]\text{ Ga}$, and Critical Conductivity sign-flip.
5. Coupled DB14 evolution with **strictly unified Growth Law A** (`Table 5A`, `Table 5B`, `Table 5C`) asserting exact $0\text{ K}$ agreement across all modes (1 Myr diff `0 Myr`), `no-rec(comp-eq)` $> 300\text{ Ma}$ at $40\text{–}60\text{ K}$ across all three compositions, reviewer direct-swap reproduction (`435–490 Ma` at $\delta\rho = 0.8, 60\text{ K}$), separate **Growth Law B** isolation (`Table 5A-GL`) with 3-factor decomposition, dual-ceiling verification, exact 1 Myr joint IMIC+age intervals (`Table 5D`, confirming $60\text{ K}$ lies outside `300–750 km` on Davies `dynP`), power-source feasibility (`Table 5E`), and Driscoll & Davies (2023) low-$T_m$ audit (`Table 5F`).

Command and verbatim stdout (`python3 -W error verify.py`, invoked from an isolated working directory, exit code `0`, zero warnings, runtime `106.01 s`):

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
Non-adiabatic IC excess dT   = 1.37 K | Hydrostatic P-work int(aT*Ta*dP*dV)/C_cen = +1.17 K (Davies 2015 Table 4: Q_P+Q_PL=1.06 TW -> +26 Myr)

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
SECTION 5: PILLAR 4 — COUPLED DB14 EVOLUTION (UNIFIED GROWTH LAW & ISOLATION)
================================================================================
Table 5A — UNIFIED Equilibrium Growth Law A (Cr_tab & Tc_eq_rev, dTm/dc != 0) on Reconciled Leeds
  (k=70, L=750, P_liq, Trad=2.50 Gyr, Qr0_m=15 TW): pure recalescence vs. no-recalescence comparison
  Comp     |  dT |       rec(eta=1) |  no-rec(comp-eq) | no-rec(stall-cl) | no-rec(FateB e=0) |  r_rec/r_eq/r_sc (km)
  drho=0.6 |   0 |    650 -  770 Ma |    650 -  770 Ma |    650 -  770 Ma |     650 -  770 Ma |   114/  117/  114
  drho=0.6 |  40 |    510 -  585 Ma |    440 -  500 Ma |    425 -  475 Ma |     405 -  460 Ma |   646/  771/  820
  drho=0.6 |  50 |    475 -  540 Ma |    375 -  415 Ma |    350 -  380 Ma |     320 -  355 Ma |   710/  870/  931
  drho=0.6 |  60 |    440 -  495 Ma |    305 -  335 Ma |    265 -  280 Ma |     230 -  245 Ma |   768/  952/ 1033
  drho=0.6 |  77 |    380 -  420 Ma |    175 -  180 Ma |     85 -   95 Ma |      25 -   25 Ma |   855/ 1089/ 1207
    [rec(eta=1) high-dT] 80K: 370-410 Ma (r=866 km) | 100K: 295-320 Ma (r=957 km) | 120K: 220-235 Ma (r=1035 km)
  drho=0.8 |   0 |    790 -  980 Ma |    790 -  980 Ma |    790 -  980 Ma |     790 -  980 Ma |    98/   96/  102
  drho=0.8 |  40 |    650 -  775 Ma |    570 -  670 Ma |    530 -  605 Ma |     485 -  560 Ma |   616/  752/  855
  drho=0.8 |  50 |    615 -  725 Ma |    500 -  575 Ma |    430 -  480 Ma |     365 -  410 Ma |   675/  842/  972
  drho=0.8 |  60 |    575 -  675 Ma |    425 -  480 Ma |    310 -  340 Ma |     220 -  230 Ma |   729/  920/ 1092
    [rec(eta=1) high-dT] 80K: 505-580 Ma (r=819 km) | 100K: 430-485 Ma (r=899 km) | 120K: 355-395 Ma (r=967 km)
  drho=1.0 |   0 |    935 - 1120 Ma |    935 - 1115 Ma |    935 - 1115 Ma |     935 - 1115 Ma |     5/  122/  118
  drho=1.0 |  40 |    785 -  900 Ma |    675 -  785 Ma |    605 -  690 Ma |     530 -  615 Ma |   598/  743/  880
  drho=1.0 |  50 |    745 -  850 Ma |    600 -  690 Ma |    485 -  530 Ma |     375 -  405 Ma |   652/  824/ 1017
  drho=1.0 |  60 |    705 -  795 Ma |    520 -  590 Ma |    330 -  335 Ma |     160 -  165 Ma |   706/  899/ 1148
    [rec(eta=1) high-dT] 80K: 625-695 Ma (r=791 km) | 100K: 545-595 Ma (r=866 km) | 120K: 465-495 Ma (r=935 km)
  [Reviewer direct-swap check, drho=0.8 (Cr_tab/Tc_eq + r_sc): 0K: 790-980 Ma | 40K: 570-670 Ma | 50K: 505-585 Ma | 60K: 435-490 Ma]
  [1 Myr unity check at dT=0 K, drho=0.8 (fv=5.82): rec(e=1) = 980 Ma vs no-rec(comp-eq) = 980 Ma (diff = 0 Myr)]

Table 5A-GL — Growth-Law Effect Isolated: Non-Depressing Growth Law B (Cr_pre & Tc_pre_rev, dTm/dc = 0)
  Comparing rec_pre(eta=1) vs. no-rec_pre on Growth Law B AND quantifying the 0 K shift vs. Growth Law A:
  Comp     |  dT |   rec_pre(eta=1) |       no-rec_pre |   0K shift (B - A) | r_rec_pre/r_sc (km)
  drho=0.6 |   0 |    590 -  690 Ma |    590 -  690 Ma |     -60 to -80 Myr |    95 /    92
  drho=0.6 |  40 |    450 -  510 Ma |    365 -  405 Ma |         ---        |   659 /   820
  drho=0.6 |  50 |    415 -  465 Ma |    285 -  310 Ma |         ---        |   728 /   934
  drho=0.6 |  60 |    380 -  420 Ma |    200 -  210 Ma |         ---        |   791 /  1038
  drho=0.6 |  77 |    315 -  345 Ma |     20 -   25 Ma |         ---        |   884 /  1205
  drho=0.8 |   0 |    670 -  805 Ma |    670 -  805 Ma |   -120 to -175 Myr |    89 /    88
  drho=0.8 |  40 |    525 -  610 Ma |    395 -  445 Ma |         ---        |   641 /   859
  drho=0.8 |  50 |    485 -  560 Ma |    300 -  325 Ma |         ---        |   709 /   975
  drho=0.8 |  60 |    450 -  510 Ma |    170 -  185 Ma |         ---        |   770 /  1091
  drho=1.0 |   0 |    735 -  870 Ma |    735 -  870 Ma |   -200 to -250 Myr |   115 /   117
  drho=1.0 |  40 |    580 -  665 Ma |    415 -  460 Ma |         ---        |   634 /   887
  drho=1.0 |  50 |    540 -  610 Ma |    285 -  315 Ma |         ---        |   703 /  1010
  drho=1.0 |  60 |    500 -  565 Ma |    125 -  125 Ma |         ---        |   754 /  1146
  [1 Myr check, drho=0.8 no-rec_pre at dT=50 K: tau_IC = 297 Ma, r_sc = 970.7 km]

  Factor decomposition at drho=0.8, dT=60 K (from rec(e=1) 575-675 Ma to no-rec_pre 170-185 Ma):
    (1) Omit thermal recalescence only (fixed Growth Law A):  575-675 -> 425-480 Ma  (-150 to -195 Myr; stays >300 Ma)
    (2) Also omit fast-phase solute export (Fate B, eta=0):   425-480 -> 220-230 Ma  (-205 to -250 Myr; crosses <300 Ma at 60 K)
    (3) Also switch Growth Law A -> B (omit dTm/dc in Cr):    220-230 -> 170-185 Ma  (-45 to -50 Myr; or -125 to -165 Myr with rec)

Table 5B — Coupled Reconciled Leeds (drho=0.8, k=70, L=750, P_liq, UNIFIED Growth Law A) across eta:
   eta | dT=50K FateA tau | dT=50K FateB tau | dT=60K FateA tau | dT=60K FateB tau | r_rapid(60K)
  0.00 |    620 -  735 Ma |    365 -  410 Ma |    590 -  695 Ma |    220 -  230 Ma |    1085.8 km
  0.25 |    620 -  730 Ma |    500 -  575 Ma |    580 -  680 Ma |    425 -  480 Ma |     918.6 km
  0.50 |    615 -  730 Ma |    555 -  650 Ma |    580 -  680 Ma |    500 -  580 Ma |     829.3 km
  0.75 |    615 -  730 Ma |    590 -  695 Ma |    580 -  680 Ma |    545 -  640 Ma |     768.7 km
  1.00 |    615 -  725 Ma |    615 -  725 Ma |    575 -  675 Ma |    575 -  675 Ma |     728.7 km

Table 5C — Davies (2015) coupled DB14 baseline (drho=0.8, k=70, L=Tm*dS, Trad=2.30 Gyr, Qr0_m=13 TW):
  UNIFIED Growth Law A (Cr_tab & Tc_eq_rev) across statP and dynP (all modes agree at dT = 0 K):
  Model (Growth Law A)      | dT(K) |    fv | T0(K) | T3.5(K) | r_rec(km) | tau(Ma) |  Qcmb |  dTjmp
  D15 statP rec(e=1)        |     0 |  5.05 |  5720 |    4977 |      52.7 |     935 |  8.59 |   +0.0
  D15 statP rec(e=1)        |    20 |  4.78 |  5832 |    5012 |     432.4 |     845 |  8.75 |   +4.3
  D15 statP rec(e=1)        |    40 |  4.52 |  5958 |    5049 |     595.2 |     755 |  8.92 |  +11.1
  D15 statP rec(e=1)        |    50 |  4.40 |  6028 |    5069 |     657.0 |     710 |  9.00 |  +14.9
  D15 statP rec(e=1)        |    60 |  4.29 |  6094 |    5087 |     705.7 |     670 |  9.08 |  +18.4
  D15 statP rec(e=1)        |    80 |  4.05 |  6252 |    5128 |     796.0 |     585 |  9.26 |  +26.3
  D15 statP rec(e=1)        |   100 |  3.83 |  6436 |    5173 |     874.2 |     500 |  9.44 |  +34.6
  D15 statP rec(e=1)        |   120 |  3.60 |  6654 |    5222 |     944.3 |     415 |  9.63 |  +43.4
  D15 statP rec(e=1)        |   140 |  3.41 |  6882 |    5269 |    1001.2 |     340 |  9.81 |  +51.5
  D15 statP no-rec(comp-eq) |     0 |  5.05 |  5720 |    4977 |      52.7 |     935 |  8.59 |   +0.0
  D15 statP no-rec(comp-eq) |    20 |  4.79 |  5894 |    5036 |     528.5 |     805 |  8.75 |   +0.0
  D15 statP no-rec(comp-eq) |    40 |  4.54 |  6187 |    5131 |     770.7 |     630 |  8.91 |   +0.0
  D15 statP no-rec(comp-eq) |    50 |  4.42 |  6380 |    5189 |     864.4 |     535 |  8.99 |   +0.0
  D15 statP no-rec(comp-eq) |    60 |  4.30 |  6615 |    5256 |     948.4 |     435 |  9.08 |   +0.0
  D15 statP no-rec(FateB0)  |     0 |  5.05 |  5720 |    4977 |      53.7 |     935 |  8.59 |   +0.0
  D15 statP no-rec(FateB0)  |    20 |  4.79 |  5944 |    5055 |     580.2 |     775 |  8.78 |   +0.0
  D15 statP no-rec(FateB0)  |    40 |  4.55 |  6499 |    5234 |     907.1 |     485 |  9.05 |   +0.0
  D15 statP no-rec(FateB0)  |    50 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 statP no-rec(FateB0)  |    60 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 dynP  rec(e=1)        |     0 |  4.66 |  5885 |    5027 |      28.1 |     805 |  8.83 |   +0.0
  D15 dynP  rec(e=1)        |    20 |  4.40 |  6021 |    5066 |     486.9 |     715 |  9.00 |   +6.1
  D15 dynP  rec(e=1)        |    40 |  4.17 |  6166 |    5106 |     651.7 |     630 |  9.17 |  +14.5
  D15 dynP  rec(e=1)        |    55 |  3.99 |  6293 |    5138 |     743.2 |     565 |  9.30 |  +21.4
  D15 dynP  rec(e=1)        |    60 |  3.94 |  6334 |    5149 |     768.2 |     545 |  9.34 |  +23.6
  D15 dynP  rec(e=1)        |    80 |  3.72 |  6534 |    5196 |     862.3 |     460 |  9.53 |  +33.2
  D15 dynP  rec(e=1)        |   100 |  3.51 |  6755 |    5243 |     938.8 |     380 |  9.72 |  +42.6
  D15 dynP  rec(e=1)        |   120 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 dynP  no-rec(comp-eq) |     0 |  4.66 |  5885 |    5027 |      28.1 |     805 |  8.83 |   +0.0
  D15 dynP  no-rec(comp-eq) |    20 |  4.42 |  6162 |    5116 |     656.3 |     640 |  8.99 |   +0.0
  D15 dynP  no-rec(comp-eq) |    40 |  4.19 |  6705 |    5275 |     941.5 |     400 |  9.16 |   +0.0
  D15 dynP  no-rec(comp-eq) |    50 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 dynP  no-rec(comp-eq) |    60 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 dynP  no-rec(FateB0)  |     0 |  4.66 |  5885 |    5027 |      28.8 |     805 |  8.83 |   +0.0
  D15 dynP  no-rec(FateB0)  |    20 |  4.42 |  6229 |    5139 |     710.2 |     605 |  9.02 |   +0.0
  D15 dynP  no-rec(FateB0)  |    40 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  D15 dynP  no-rec(FateB0)  |    50 | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---
  [Separate Growth Law B (Cr_pre/Tc_pre) shift on D15 at dT=0 K: statP 775 Ma (-160 Myr vs Law A); dynP 680 Ma (-125 Myr)]
  [D15 statP no-rec_pre (Law B): 40 K -> 395 Ma (r=905.4 km); 50 K -> INFEASIBLE]

Dual-Ceiling Summary (drho=0.8, k=70, T_CMB(4.5 Ga) <= 7000 K, eta=1 end-member):
  Reconciled Leeds (L=750, P_liq): core ceiling = 212.9 K | coupled dynamo cap = 211.4 K
  Davies 2015 (L=Tm*dS, statP):    core ceiling = 231.9 K | coupled dynamo cap = 147.9 K
  Davies 2015 (L=Tm*dS, dynP):     core ceiling = 201.9 K | coupled dynamo cap = 118.0 K

Table 5D — Exact supercooling intervals where BOTH seismic IMIC (300-750 km) AND age window hold (drho=0.8, k=70):
  Davies 2015 dynP (eta=1, L=Tm*dS):
    IMIC 300-750 km exact interval:       dT in [ 8.3, 56.7] K  (at 60 K: r_rec = 767.3 km [1Myr coupled: 768.6 km] > 750 km -> OUTSIDE IMIC)
    Coupled tau_IC (1 Myr step):          dT=54.3 K -> 565 Ma (r=737.9 km); dT=56.7 K -> 555 Ma (r=750.6 km); dT=60.0 K -> 541 Ma
    Joint IMIC + Ediacaran (530-565 Ma):  dT in [54.3, 56.7] K (narrow ~2.3 K overlap; 60 K lies OUTSIDE IMIC)
    Joint IMIC + broad (450-750 Ma):      dT in [12.2, 56.7] K (at dT=12.2 K: tau=750 Ma, r=372.9 km)
  Reconciled Leeds P_liq (eta=0.00, L=750, Growth Law A):
    IMIC 300-750 km interval:             dT in [ 5.6, 32.1] K | FateA tau(300->750): 775-955 -> 680-820 Ma | FateB: 765-940 -> 570-665 Ma
      [no-rec(comp-eq, Law A): tau(300->750) = 765-945 -> 620-740 Ma]
      [no-rec_pre (Law B, dTm/dc=0): tau(300->750) = 640-770 -> 465-535 Ma]
  Reconciled Leeds P_liq (eta=0.50, L=750, Growth Law A):
    IMIC 300-750 km interval:             dT in [ 6.7, 48.8] K | FateA tau(300->750): 765-950 -> 620-735 Ma | FateB: 765-940 -> 565-660 Ma
  Reconciled Leeds P_liq (eta=1.00, L=750, Growth Law A):
    IMIC 300-750 km interval:             dT in [ 7.8, 65.3] K | coupled tau(300->750): 765-940 -> 560-650 Ma

Table 5E — Coupled DB14+D15 power-source feasibility matrix (drho=0.8, dynP, L=Tm*dS, eta=1, Growth Law A):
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
ALL ASSERTIONS PASSED CLEANLY. Total runtime: 106.01 s
================================================================================
```

## Sources

Only directly opened and verified primary sources and code repositories are cited:

1. **Labrosse & Macouin (2003).** *The inner core and the geodynamo.* C. R. Geosci. 335(1), 37–50. `10.1016/S1631-0713(03)00013-0`
2. **Davies (2015).** *Cooling history of Earth's core with high thermal conductivity.* PEPI 247, 65–79 (`10.1016/j.pepi.2015.03.007`), + OSF <https://osf.io/jczhe/> (`core_model.f90`, `th_drho=*.in`, `E.in`).
3. **Davies, Pozzo, Gubbins & Alfè (2015).** *Constraints from material properties on the dynamics and evolution of Earth's core.* Nat. Geosci. 8, 678–685. `10.1038/ngeo2492`
4. **Lasbleis, Kervazo & Choblet (2020).** *The fate of liquids trapped during the Earth's inner core growth.* GRL 47, e2019GL085654. `10.1029/2019GL085654`, `arXiv:1912.12258`
5. **Greenwood, Davies & Mound (2021).** *On the evolution of thermally stratified layers at the top of Earth's core.* PEPI 318, 106763 (`10.1016/j.pepi.2021.106763`), + Leeds `thermal_history` <https://github.com/sam-greenwood/thermal_history>.
6. **Wilson et al. (2022).** *Powering Earth's ancient dynamo with silicon precipitation.* GRL 49, e2022GL100692. `10.1029/2022GL100692`
7. **Driscoll & Davies (2023).** *The "New Core Paradox": Challenges and potential solutions.* JGR Solid Earth 128, e2022JB025355. `10.1029/2022JB025355`
8. **Wilson, Alfè, Walker & Davies (2023a).** *Can homogeneous nucleation resolve the inner core nucleation paradox?* EPSL 614, 118176. `10.1016/j.epsl.2023.118176`
9. **Wilson, Pozzo, Davies, Walker & Alfè (2023b).** *Examining the power supplied to Earth's dynamo by magnesium precipitation and radiogenic heat production.* PEPI 343, 107073. `10.1016/j.pepi.2023.107073`
10. **Mita, Tagawa, Hirose & Ikuta (2024).** *Fe–FeH eutectic melting curve and the estimates of Earth's core temperature and composition.* `arXiv:2405.09890`
11. **Insixiengmay & Stixrude (2024).** *MgO miscibility in liquid iron.* `arXiv:2409.07681`
12. **Wilson, Davies, Walker, Pozzo, Alfè & Deuss (2025a).** *The formation and evolution of the Earth's inner core.* Nat. Rev. Earth Environ. 6, 140–154 (+ SI Note 6). `10.1038/s43017-024-00639-6`, <https://www.homepages.ucl.ac.uk/~ucfbdxa/pubblicazioni/nree2025.pdf>
13. **Wilson, Davies, Walker & Alfè (2025b).** *Constraining Earth's core composition from inner core nucleation.* Nat. Commun. 16, 7685 (`10.1038/s41467-025-62841-4`); Author Correction: Nat. Commun. 16, 9875 (`10.1038/s41467-025-66094-z`).
14. **Zhai, Wei, Gao & Sun (2026).** *Quantifying the effects of nickel on Earth's inner-core nucleation.* `arXiv:2608.27139`
15. **Wikipedia contributors (2026).** *Earth's inner core.* <https://en.wikipedia.org/wiki/Earth%27s_inner_core>

*(Secondary parameterizations mentioned in text—Alfè 2002, Masters & Gubbins 2003, Driscoll & Bercovici 2014, Sinmyo 2019—are taken as implemented/reviewed inside the opened sources above.)*

## Comparison with known results

- **Prior Physics Commons submissions:** Only our prior submission **Issue #11605** (`PC-810`), updated in Revision Round 2 to unify the growth law across recalescence comparisons and synchronize every field with the revised write-up.
- **Wilson et al. (2025a, *Nat. Rev. Earth Environ.*) & Lasbleis et al. (2020):**
  - *Published:* Models omitting rapid-growth latent/gravitational energy (p. 149) yield $\delta T_{\max}=77$ K ($\delta\rho=0.6$), $<60$–$72$ K ($\delta\rho=0.8,1.0$), $\tau_{\rm IC}<300$ Ma for $\delta T>40$ K (Fig. 6), and IMIC (300–750 km) at 5–40 K. Lasbleis et al. (2020) show viscous compaction takes $O(10^7$–$10^8\text{ yr})$.
  - *New here:* Reconciling Leeds and Davies baselines (79.0 K at $\delta\rho=0.6$), we compare recalescence and no-recalescence under **one unified Equilibrium Growth Law A** (`Cr_tab`/`Tc_eq_rev`, $dT_m/dc\ne 0$): all modes agree at 0 K, and omitting thermal recalescence alone stays $>300$ Ma at 40–60 K for all three compositions ($\delta\rho=0.8$, 60 K: 425–480 Ma, direct swap 435–490 Ma vs. 575–675 Ma with $\eta=1$ recalescence). We withdraw the attribution of `>40 K -> <300 Ma` solely to omitted recalescence and separately quantify omitted fast-phase solute export (`Fate B, eta=0`: 220–230 Ma at 60 K) and Growth Law B (`Cr_pre`/`Tc_pre_rev`, $dT_m/dc=0$, shifting ages -60 to -250 Myr at 0 K and reaching 170–185 Ma at 60 K). Across $\eta\in[0,1]$, IMIC windows widen continuously (5.6–32.1 to 7.8–65.3 K on Leeds `P_liq`; 6.8–22.1 to 8.3–56.7 K on Davies `dynP`, where 60 K gives 767.3–768.6 km $>750$ km outside IMIC and Ediacaran+IMIC overlap is [54.3, 56.7] K).
- **Wilson et al. (2025b) & Zhai et al. (2026):** Fubini 2D CNT lifts $\text{Fe}_{0.90}\text{C}_{0.10}$ $1\sigma$ thresholds to 428.3–430.2 K ($>420$ K), leaving $\ge 116.2$ K deficit above its adiabatic ceiling (303.1–312.2 K at $\eta=1$, 182.4 K at $\eta=0$); Zhai et al.'s $\sim 250$ K exceeds all Alfè `dynP` adiabatic ceilings (163.0–233.5 K).
- **Driscoll & Davies (2023) & Wilson et al. (2022, 2023b):** Age-conditional Grönwall/Bernoulli bounds map $T_{\rm CMB}(3.5\text{ Ga})$ across $\tau_{\rm IC}\in[0.5,1.5]$ Ga ($\tau_{\rm IC}^*=1.00$ Ga for $k=70+1.3$ TW $^{40}$K, $E_J\ge 0$), prove $k_{\rm crit}=58.58$–$75.94$ W/m/K, and show the low-$T_m$ scenario fails for $E_J\ge 100$ MW/K.
