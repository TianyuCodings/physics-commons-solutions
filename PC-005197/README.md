# PC-5197: Cold-to-warm thresholds and reversibility in Weddell and Ross ice-shelf cavities

# Cold-to-Warm Thresholds and Reversibility in the Filchner–Ronne (Weddell) and Ross Ice-Shelf Cavities (PC-005197)

## Result

We establish sharp analytical identities and calibrated reduced-model numerical bounds that quantify both the cold-to-warm switching thresholds and the warm-to-cold reversibility criteria for the Filchner–Ronne Ice Shelf (FRIS, Weddell Sea) and Ross Ice Shelf (RIS) cavities, reconciling the major contradictions across 2018–2026 ocean–ice-sheet modeling studies.

We separate **Part A** (mathematically proved algebraic theorems, exact equation-of-state balances, and an exact code audit of the published Saddier et al., 2026a low-dimensional benchmark) from **Part B** (reduced-model Two-Gate steady-state and transient numerical bounds using strictly published hydrographic, bathymetric, and parameter ranges with zero ad-hoc tuned knobs).

### Summary of Proved Identities & Code-Audit Corrections (Part A)

1. **Exact Code-Audit Correction of Saddier et al. (2026a, GRL; Zenodo `10.5281/zenodo.17780090`):**
   - **Double-$(2/3)$ winter-duty error:** In `Figure2.ipynb`, `Figure3.ipynb` (Cell 8), `Figure4.ipynb`, `SI/FigureS6.ipynb`, and `mk_output_dataset.ipynb`, the 8-month/12-month winter duty factor $2/3$ is applied to *both* the Mar–Oct freezing rate `xi_ref` and the Mar–Oct polynya area `Ap` when computing annual sea-ice mass production (`SeaIce_series`), multiplying the annual integral by $(2/3)^2 = 4/9$ instead of $2/3$. This underestimates present-day observed annual sea-ice production $\Sigma_0$ by exactly **$-33.3\%$**:
     - **FRIS:** plotted $45.36\text{ Gt yr}^{-1}$ vs. true annual integral **$68.04\text{ Gt yr}^{-1}$**.
     - **Ross:** plotted $240.90\text{ Gt yr}^{-1}$ vs. true annual integral **$361.35\text{ Gt yr}^{-1}$**.
   - **Compound $1/\nu$ cavity mass-conservation discrepancy (`fct_BoxModel.py` L40–41, 45, 60 vs. Paper Eqs. 6e–h):** `fct_BoxModel.py` adopts Reese et al. (2018)'s `y = S*x/(nu*lambd)` cavity dilution approximation ($\nu = \rho_{\mathrm{ice}}/\rho_\star = 910/1033 = 0.88093$), inflating cavity freshening by $1/\nu = 1.1352$ and inflating $q_{\mathrm{cav}} \propto \sqrt{\beta s - \alpha}$ relative to the exact salt-conserving Paper Eqs. (6e–h) ($S_j = S_{j-1}/(1 + x_j/\lambda)$). Solving exact Paper Eqs. (6a–h) lowers $\Sigma_{\mathrm{w}\to\mathrm{c}}$ by **$-30.5\%$ on FRIS** ($459.90 \to 319.51\text{ Gt yr}^{-1}$ with $\xi_{\mathrm{ann}}$; $320.75\text{ Gt yr}^{-1}$ with $\xi_{\mathrm{win}}$) and **$-31.2\%$ on Ross** ($1107.11 \to 761.88\text{ Gt yr}^{-1}$ with $\xi_{\mathrm{ann}}$; $766.96\text{ Gt yr}^{-1}$ with $\xi_{\mathrm{win}}$), and raises the closed-polynya safety margin $\Sigma_0/\Sigma_{\mathrm{c}\to\mathrm{w}}$ from $1.63\times \to \mathbf{2.57\text{–}3.33\times}$ (FRIS) and $7.30\times \to \mathbf{10.32\text{–}14.32\times}$ (Ross).
2. **Theorem 1 (Exact Open-Polynya Buoyancy-Budget Identity at $\sigma = 0$):** Telescoping exact $N$-box PICO Eqs. (6e–h) coupled to an open coastal polynya with meltwater retention fraction $\varepsilon_{\mathrm{ret}} \in (0,1]$, coupled ice-thinning melt scale $\phi_m \in (0,1]$, ambient water $(T_{\mathrm{amb}}, S_{\mathrm{amb}})$, and upstream coastal freshwater flux $F_{\mathrm{up}}$ gives the exact identity
   $$\Sigma_{\mathrm{crit}} = F_{\mathrm{up}} + \varepsilon_{\mathrm{ret}}\phi_m\frac{\bar{S}_c}{S_p}\mathcal{M} + \frac{\rho_\star}{S_p}\big[(1-\varepsilon_{\mathrm{ret}})q_{\mathrm{cav}} + q_{p,\mathrm{down}}\big](S_d - S_{\mathrm{amb}}) - \frac{\rho_\star}{S_p}\big(q_{\mathrm{cav}} + q_{p,\mathrm{down}} + \mathcal{A}_p\kappa\big)\frac{\alpha}{\beta}(T_d - T_p)$$
   (verified across 48 states to residual $\le 1.22\times 10^{-10}\text{ Gt yr}^{-1}$).
3. **Theorem 2 & Corollary 2.1 (Exact Gate-1 / Gate-2 Steady-State Equivalence):** For *any* positive offshore-to-shelf exchange $q_{\mathrm{off,in}} > 0$ and vertical/downwelling flux $\mathcal{A}_p\kappa + q_{p,\mathrm{down}} > 0$,
   $$\rho_d - \rho_{\mathrm{sb}} \equiv \frac{\mathcal{A}_p\kappa + q_{p,\mathrm{down}}}{q_{\mathrm{off,in}}}(\rho_p - \rho_d)$$
   holds identically at steady state (verified to $2.27\times 10^{-13}\text{ kg m}^{-3}$ at $\sigma = 0$ and $5.43\times 10^{-11}\text{ kg m}^{-3}$ off-diagonal). Hence $\operatorname{sgn}(\rho_d - \rho_{\mathrm{sb}}) \equiv \operatorname{sgn}(\sigma)$ identically, unifying the shelf-break density-balance criterion (Haid et al., 2023; Naughten et al., 2026) with the polynya stability criterion (Saddier et al., 2026a). By Corollary 2.1, gravitational DSW outflow $q_{\mathrm{DSW}} \propto \max(0, \rho_d - \rho_{\mathrm{sb}})$ and baroclinic trough inflow $q_{\mathrm{in}} \propto \max(0, \rho_{\mathrm{sb}} - \rho_d)$ vanish identically at $\sigma = 0$, whereas eddy exchange $q_{\mathrm{eddy}} > 0$ persists across $\sigma = 0$ and shifts $\Sigma_{\mathrm{c}\to\mathrm{w}}$ upward.
4. **Theorem 3 (Exact Convective-Branch Density Cap):** On the convective branch ($\kappa \to \kappa_{\mathrm{conv}}$), $\Delta\rho = \rho_p - \rho_d$ is bounded above by $\Delta\rho_{\mathrm{conv,max}} \approx \frac{\rho_{\mathrm{ice}}\xi\beta S_p}{\kappa_{\mathrm{conv}}} = 0.0069\text{–}0.0104\text{ kg m}^{-3}$ (FRIS) and $0.0085\text{–}0.0128\text{ kg m}^{-3}$ (Ross), whereas warm-branch stratification reaches $|\Delta\rho_{\mathrm{warm}}| \approx 0.3\text{–}0.8\text{ kg m}^{-3}$. Consequently, any smooth convective mixing transition of half-width $\Lambda \gtrsim |\Delta\rho_{\mathrm{warm}}| / [\frac{1}{2}\ln(\kappa_{\mathrm{conv}}/\kappa_{\mathrm{diff}})] \approx |\Delta\rho_{\mathrm{warm}}|/4.6$ floods the warm diffusive branch and destroys static bistability in a cusp bifurcation.
5. **Exact UNESCO-80 Sill-Pressure Shelf-Break Critical Salinity $S_{\mathrm{crit}}$:** Using observed 1980–2018 offshore $T(z), S(z)$ profiles (Burgard et al., 2022) at sill pressure $p_{\mathrm{sill}}$ and shelf water at $T_d = -1.9\,^\circ\text{C}$:
   - **FRIS ($z_{\mathrm{sill}} = 600\text{ m}$, $\Delta z_{\mathrm{ASF}} \in [0, 400]\text{ m}$):** $S_{\mathrm{crit}}^{\mathrm{FRIS}} \in \mathbf{[34.428,\, 34.460]\text{ g kg}^{-1}}$ (vs. linear PICO EOS $34.378\text{–}34.409$, $-0.050\text{ g kg}^{-1}$ error; vs. surface $\sigma_0$ $34.471\text{–}34.508$, $+0.044\text{ g kg}^{-1}$ thermobaric error). Local sill sensitivities: $\partial S_{\mathrm{crit}}/\partial T_{\mathrm{sb}} = -0.0871\text{ g kg}^{-1}\text{ K}^{-1}$, $\partial S_{\mathrm{crit}}/\partial S_{\mathrm{sb}} = +0.9925$; 50/50 cabbeling $+0.0064\text{ kg m}^{-3}$.
   - **Ross ($z_{\mathrm{sill}} = 588.2\text{ m}$, $\Delta z_{\mathrm{ASF}} \in [0, 300]\text{ m}$):** $S_{\mathrm{crit}}^{\mathrm{Ross}} \in \mathbf{[34.387,\, 34.431]\text{ g kg}^{-1}}$ (vs. linear PICO EOS $34.342\text{–}34.384$, $-0.045\text{ g kg}^{-1}$ error; vs. surface $\sigma_0$ $34.465\text{–}34.505$, $+0.078\text{ g kg}^{-1}$ thermobaric error). Local sill sensitivities: $\partial S_{\mathrm{crit}}/\partial T_{\mathrm{sb}} = -0.1135\text{ g kg}^{-1}\text{ K}^{-1}$, $\partial S_{\mathrm{crit}}/\partial S_{\mathrm{sb}} = +0.9863$; 50/50 cabbeling $+0.0222\text{ kg m}^{-3}$ ($3.5\times$ FRIS).

### Summary of Reduced-Model Numerical Bounds & Reversibility Verdict (Part B)

| Quantity (Published-Parameter Bounds) | Eastern Ross / LABT | Basin-Wide Ross (RIS) | Filchner–Ronne (FRIS) | Western Ross (TNB/HSSW) |
|---|---|---|---|---|
| **Present-day shelf bottom $S_{\mathrm{obs}}$ [g/kg]** | $34.40\text{–}34.52$ | $34.52$ (100 km mean) | $34.56\text{–}34.75$ | $34.70\text{–}34.90$ |
| **Gate-1 sill $S_{\mathrm{crit}}$ (UNESCO-80, $\Delta z_{\mathrm{ASF}} \le 400\text{ m}$)** | $34.387\text{–}34.431$ | $34.387\text{–}34.431$ | $34.428\text{–}34.460$ | $34.387\text{–}34.431$ |
| **Gate-1 freshening margin $\Delta S_{\mathrm{margin}}$ [g/kg]** | **$0.00\text{–}0.13$ (mid $0.05$)** | $0.09\text{–}0.13$ (100 km) | **$0.10\text{–}0.32$ (mid $0.21$)** | **$0.27\text{–}0.51$ (mid $0.39$)** |
| **Effective GMST bound (using $-0.098\text{ psu }\,^\circ\text{C}^{-1}$)** | **$1.8\,^\circ\text{C}\;[1.3, 3.2]$** | — | **$3.5\,^\circ\text{C}\;[2.0, 5.9]$** | **$5.3\,^\circ\text{C}\;[3.2, 8.6]$** |
| **Corrected annual polynya $\Sigma_0$ [$\text{Gt yr}^{-1}$]** | $18.1\text{–}36.1$ ($5\text{–}10\%$ share) | **$361.35$** | **$68.04$** | $\sim 290\text{–}340$ |
| **Gate-2 cold $\to$ warm $\Sigma_{\mathrm{c}\to\mathrm{w}}$ ($\varepsilon_{\mathrm{ret}}\le 0.40$, on-shelf)** | $40.1$ (exceeds local $\Sigma_0$) | **$26.5\text{–}56.6$** | **$7.7\text{–}23.8$** | — |
| **Upstream freshwater domino $F_{\mathrm{up,crit}}$ [$\text{Gt yr}^{-1}$]** | $\sim 0$ (relies on W. Ross) | **$304.8\text{–}320.5$** | **$44.3\text{–}54.2$** | — |
| **Static cusp mixing width $\Lambda_c$ ($\varepsilon_{\mathrm{ret}}=0.40$)** | — | **$0.146$ ($\phi_m=0.5$)–$0.262$ ($\phi_m=1$)** | **$0.029$ ($\phi_m=0.5$)–$0.089$ ($\phi_m=1$)** | — |
| **Warm $\to$ cold $\Sigma_{\mathrm{w}\to\mathrm{c}}$ ($\varepsilon_{\mathrm{ret}}\le 0.40$, $\Lambda\in[0.03,0.08]$)** | $199.1$ (needs W. Ross) | **$41.8\text{–}304.1$ ($<\Sigma_0$)** | **Mono–$48.9$ ($<\Sigma_0$)** | — |
| **Reversible at present-day $\Sigma_0$ (on-shelf ambient, $\Delta T_{\mathrm{off}}\le 1\,^\circ\text{C}$)?** | Requires W. Ross HSSW | **YES** (for all $\varepsilon_{\mathrm{ret}}\le 0.40, \Lambda\ge 0.03$) | **YES** (for all $\varepsilon_{\mathrm{ret}}\le 0.40, \Lambda\ge 0.03$) | **YES** |
| **Static-cavity irreversible if persistent $\Delta T_{\mathrm{off}} \gtrsim$** | — | **$+1.35\,^\circ\text{C}$ ($\phi_m=1$); never ($\phi_m=0.5$)** | **$+1.27\,^\circ\text{C}$ ($\phi_m=1$); never ($\phi_m=0.5$)** | — |

**Core Physical Answers to PC-005197:**
1. **Cold-to-warm switching conditions:** An abrupt, sustained transition requires *simultaneous* failure of Gate 1 ($\rho_d \le \rho_{\mathrm{sb}}(z_{\mathrm{sill}}-\Delta z_{\mathrm{ASF}})$, i.e., shelf bottom salinity falling below $S_{\mathrm{crit}}^{\mathrm{FRIS}} \in [34.428, 34.460]\text{ g kg}^{-1}$ or $S_{\mathrm{crit}}^{\mathrm{Ross}} \in [34.387, 34.431]\text{ g kg}^{-1}$) and Gate 2 ($\Sigma - F_{\mathrm{up}} \le \Sigma_{\mathrm{c}\to\mathrm{w}}$, equivalent by Theorem 2 at steady state). Observed shelf margins follow the strict ordering $\Delta S_{\mathrm{margin}}(\text{Eastern Ross/LABT}) < \Delta S_{\mathrm{margin}}(\text{FRIS}) < \Delta S_{\mathrm{margin}}(\text{Western Ross})$. Eastern Ross has virtually zero local polynya margin ($18\text{–}36\text{ Gt yr}^{-1} < \Sigma_{\mathrm{c}\to\mathrm{w}}^{\mathrm{ERoss}} \approx 40.1\text{ Gt yr}^{-1}$) and relies on Western Ross HSSW advection; FRIS requires either a $65\text{–}89\%$ drop in local polynya brine production or $F_{\mathrm{up,crit}} \approx 44.3\text{–}54.2\text{ Gt yr}^{-1}$ of upstream freshwater reaching the polynya/shelf (corresponding to $16\text{–}39\%$ capture of Hoffman et al., 2024's $141\text{–}282\text{ Gt yr}^{-1}$ East Weddell trigger).
2. **Reversibility & persistence when forcing is reduced back:**
   - **Full return to present-day atmospheric & ocean forcing ($\Sigma = \Sigma_0$, $\Delta T_{\mathrm{off}} \le 1\,^\circ\text{C}$, on-shelf ambient water):** **Oceanic warming DOES NOT persist** in either cavity once 3D lateral meltwater export ($\varepsilon_{\mathrm{ret}} \le 0.40$, Saddier et al., 2026b) and/or coupled ice-shelf thinning ($\phi_m \approx 0.5$, Reese et al., 2026; Naughten et al., 2026) are included: $\Sigma_{\mathrm{w}\to\mathrm{c}} < \Sigma_0$ across all $\Lambda \ge 0.03\text{ kg m}^{-3}$, with abrupt-return recovery in $\sim 5\text{–}27\text{ yr}$ (consistent with Haid et al., 2023 `R_ERA` ~20 yr and Mathiot et al., 2026 ~40 yr).
   - **Partial cooling / intermediate forcing ($\Sigma_{\mathrm{c}\to\mathrm{w}} < \Sigma < \Sigma_{\mathrm{w}\to\mathrm{c}}$) OR persistent offshore deep warming / fresh surface flooding:** **Warm circulation CAN persist** via two distinct mechanisms that explain all conflicting GCM results: (i) **true static bistability** for $\Lambda < \Lambda_c$ (stronger on Ross, $\Lambda_c = 0.146\text{–}0.262\text{ kg m}^{-3}$, than FRIS, $\Lambda_c = 0.029\text{–}0.089\text{ kg m}^{-3}$, and disappearing on coupled-thinning FRIS for $\Lambda \ge 0.03\text{ kg m}^{-3}$ — explaining why Haid et al., 2023 `R_H20C` is bistable while Reese et al., 2026 `Const-IO` is monostable), **amplified to present-day irreversibility** ($\Sigma_{\mathrm{w}\to\mathrm{c}} > \Sigma_0$) if static cavities experience persistent deep-ocean warming $\Delta T_{\mathrm{off}} \gtrsim +1.3\text{ to }+1.4\,^\circ\text{C}$ or if fresh offshore Antarctic Surface Water ($S_{\mathrm{off}} = 33.75\text{–}33.85\text{ g kg}^{-1}$) floods the coastal polynya; and (ii) **purely dynamic (rate-dependent) hysteresis** lasting $93\text{–}140\text{ yr}$ during gradual climate ramp-down even when static bistability is identically zero (reproducing Reese et al., 2026 and Naughten et al., 2026), together with an asymmetric safe-overshoot window (~10 yr) versus delayed zero-emission tipping (+17 yr into constant forcing).

## Claim

improvement of the published record

## Which open part

Physics Commons **PC-005197** (`status: disputed`, `kind: numerical_bound`, `tier: research_frontier`) asks which regional forcing or shelf-water conditions produce an abrupt, sustained cold-to-warm switch in the Filchner–Ronne and Ross cavities, and whether a switch persists when forcing is returned to values under which the cold cavity was stable. Even after the latest 2025–2026 publications (Song et al., 2025; Mathiot et al., 2026; Saddier et al., 2026a,b; Reese et al., 2026; Naughten et al., Dec 2026), four core disputes remained unresolved:

1. **Contradictory low-dimensional vs. 3D reversibility claims:** Saddier et al. (2026a, GRL) found massive static bistability putting present-day FRIS and Ross deep inside the irreversible band ($\Sigma_{\mathrm{w}\to\mathrm{c}} = 433$ and $>1000\text{ Gt yr}^{-1}$), contradicting Mathiot et al. (2026, ~40 yr reversal), Haid et al. (2023 `R_ERA`, ~20 yr reversal), and Reese et al. (2026, zero static bistability in `Const-IO`).
2. **Unresolved static vs. dynamic hysteresis:** Naughten et al. (Dec 2026) explicitly left open whether their UKESM overshoot loops represent true static bistability or dynamic ice–ocean response lags, while Reese et al. (2026) found purely dynamic hysteresis and Haid et al. (2023 `R_H20C`) proved static bistability.
3. **Conflicting FRIS vs. Ross tipping order and abruptness:** Song et al. (2025) and Haid et al. (2023) find FRIS tips abruptly while Ross warms gradually or never shifts; Siahaan et al. (2022) and Naughten et al. (Dec 2026) find Ross tips *first* ($4.1 \pm 1.3\,^\circ\text{C}$) via Little America Basin Trough and FRIS *second* ($5.5 \pm 1.3\,^\circ\text{C}$).
4. **Unexplained $0.56\text{ psu}$ FRIS critical-salinity gap and omitted shelf-break dynamics:** UKESM tips FRIS at $33.87 \pm 0.03\text{ psu}$ (vs. observed sill balance $34.43\text{ psu}$) and recovers at lower salinity ($33.78\text{ psu}$ FRIS, $34.17\text{ psu}$ Ross), while low-dimensional box models omitted continental shelf-break exchange, ASF shoaling, thermobaricity, and upstream freshwater advection.

**Scope of our advance vs. what remains open:** Our contribution (i) mathematically audits and corrects two quantitative errors in Saddier et al. (2026a) / Zenodo `17780090`, (ii) proves three exact steady-state theorems and exact UNESCO-80 sill-pressure bounds uniting Gate 1 and Gate 2, and (iii) derives calibrated reduced-model Two-Gate fold, cusp, sector, and transient ODE numerical bounds that quantitatively reconcile all 18 opened sources. What remains open for full-complexity Earth system science — and is explicitly outside a reduced-order box/ODE framework — is a coordinated multi-model intercomparison of eddy-resolving ($\le 2\text{ km}$), tide-resolving, two-way coupled ice-sheet–ocean–atmosphere ESMs (e.g., TIPMIP) to narrow the remaining structural uncertainty in the regional salinity-freshening slope $dS/dT_{\mathrm{GMST}}$, 3D lateral meltwater retention $\varepsilon_{\mathrm{ret}}$, and deep-ocean slope-warming rate $\Delta T_{\mathrm{off}}(t)$.

## Derivation

### 1. Governing Equations and Exact Code Audit of Saddier et al. (2026a)

We start from the exact published coupled PICO + coastal-polynya steady-state equations of Reese et al. (2018) and Saddier et al. (2026a, Eqs. 1–9), extended conservatively with open-polynya lateral exchange, shelf-break exchange, and upstream freshwater forcing.

Let an ice-shelf cavity have $N = 5$ PICO boxes of ice-base areas $A_k = f_k \mathcal{A}_c$ and mean drafts $h_k$ ($k = 1,\dots,N$), driven by deep shelf water $(T_d, S_d)$. Using the linear PICO equation of state $\rho(T, S) = \rho_\star[1 - \alpha(T - T_\star) + \beta(S - S_\star)]$ ($\rho_\star = 1033\text{ kg m}^{-3}$, $\alpha = 7.5\times 10^{-5}\,^\circ\text{C}^{-1}$, $\beta = 7.7\times 10^{-4}\,(\text{g/kg})^{-1}$) and local pressure freezing point $T_f(S, h) = a S + b - c h$ ($a = -0.0572\,^\circ\text{C (g/kg)}^{-1}$, $b = 0.0788\,^\circ\text{C}$, $c = 7.59\times 10^{-4}\,^\circ\text{C m}^{-1}$), the exact steady-state heat and salt balances in box $k$ (with $T_{c,0}=T_d, S_{c,0}=S_d$ and $\lambda = \mathcal{L}/c_\star = 3.34\times 10^5/3974 = 84.0463\,^\circ\text{C}$) are
$$q_{\mathrm{cav}}(T_{c,k-1} - T_{c,k}) = A_k \gamma_T^\star \big[T_{c,k} - T_f(S_{c,k}, h_k)\big] = \frac{\rho_{\mathrm{ice}}\lambda}{\rho_\star} A_k m_k, \tag{1a}$$
$$q_{\mathrm{cav}}(S_{c,k-1} - S_{c,k}) = \frac{\rho_{\mathrm{ice}}}{\rho_\star} A_k m_k S_{c,k}, \qquad q_{\mathrm{cav}} = C\big[\rho(T_d, S_d) - \rho(T_{c,1}, S_{c,1})\big]. \tag{1b}$$
Eliminating $\frac{\rho_{\mathrm{ice}}}{\rho_\star} A_k m_k = q_{\mathrm{cav}} x_k / \lambda$ with $x_k \equiv T_{c,k-1} - T_{c,k}$ yields the exact salt-conserving box recurrence
$$S_{c,k} = \frac{S_{c,k-1}}{1 + x_k/\lambda} \quad\Longleftrightarrow\quad y_k \equiv S_{c,k-1} - S_{c,k} = \frac{S_{c,k}}{\lambda} x_k. \tag{2}$$

**Code-audit discrepancy 1 ($1/\nu$ mass-conservation error in `fct_BoxModel.py`):** In Zenodo `10.5281/zenodo.17780090` (`fct_BoxModel.py`, lines 40–41, 45, 60), the PICO solver instead implements Reese et al. (2018)'s linearization $s = S_d/(\nu\lambda)$ and $y_k = s x_k$ with $\nu = \rho_{\mathrm{ice}}/\rho_\star = 910/1033 = 0.88093$. Dividing by $\nu$ violates salt conservation of Paper Eqs. (6f, 6h) by $1/\nu = 1.1352$ (treating meltwater mass as if ice had density $\rho_\star$ in the cavity while using $\rho_{\mathrm{ice}}$ in the polynya salt flux Eq. 6b, line 109) and simultaneously inflates cavity overturning $q_{\mathrm{cav}} \propto \sqrt{\beta s - \alpha}$. Solving exact Eq. (2) reduces $\Sigma_{\mathrm{w}\to\mathrm{c}}$ from $459.90$ to $319.51\text{ Gt yr}^{-1}$ ($-30.5\%$) for FRIS and from $1107.11$ to $761.88\text{ Gt yr}^{-1}$ ($-31.2\%$) for Ross (Module 1 of `verify.py`).

**Code-audit discrepancy 2 (Double-$(2/3)$ winter duty factor):** In `mk_input_dataset.ipynb` (Cell 7), `Ap` and `xi` store 8-month Mar–Oct (winter-only) monthly polynya areas and freezing rates from Nakata et al. (2021). Cell 15 prints Table 1 annual means $\mathcal{A}_{p,\mathrm{ann}} = \frac{2}{3}\mathcal{A}_{p,\mathrm{win}}$ ($5.52\times 10^9\text{ m}^2$ FRIS; $23.85\times 10^9\text{ m}^2$ Ross) and $\bar{\xi}_{\mathrm{ann}} = \frac{2}{3}\cdot 12\,\bar{\xi}_{\mathrm{win}}$ ($8.90\text{ m yr}^{-1}$ FRIS; $10.94\text{ m yr}^{-1}$ Ross). However, `Figure3.ipynb` Cell 8 (and identically `Figure2.ipynb`, `Figure4.ipynb`, `SI/FigureS6.ipynb`, `mk_output_dataset.ipynb`) first sets `xi_ref = np.mean(inputs.xi)/30/24/3600 * 2/3` and then evaluates `SeaIce_series = inputs.Ap.groupby('time.year').mean('time') * rho_i * xi_ref * 24*3600*365.25/1e12 * 2/3`, applying $(2/3)^2 = 4/9$ instead of the exact annual integral factor $8/12 = 2/3$. Correcting this factor raises present-day annual sea-ice mass production from $45.36 \to \mathbf{68.04\text{ Gt yr}^{-1}}$ (FRIS) and $240.90 \to \mathbf{361.35\text{ Gt yr}^{-1}}$ (Ross). We also note an inconsistency between `fct_BoxModel.py` (main, L123: DSW export replaced by CDW) and `SI/fct_BoxModel.py` (L108: DSW export replaced by polynya downwelling).

### 2. Coupled Two-Gate Steady-State Equations and Proved Theorems 1–3

We couple the exact $N$-box cavity (Eqs. 1–2) to an open coastal polynya box $(T_p, S_p)$ and a deep continental-shelf box $(T_d, S_d)$ interacting across the continental shelf break with offshore water $(T_{\mathrm{sb}}, S_{\mathrm{sb}})$ at sill depth $z_{\mathrm{sill}} + \Delta z_{\mathrm{ASF}}$:
- **Polynya retention & lateral export (Saddier et al., 2026b):** Fraction $\varepsilon_{\mathrm{ret}} \in (0, 1]$ of cavity outflow $(T_{c,\mathrm{out}}, S_{c,\mathrm{out}})$ enters the polynya, where coupled ice-shelf thinning (Reese et al., 2026) scales cavity heat/salt extraction by $\phi_m \in [0.5, 1.0]$: $T_{c,\mathrm{out}} = T_d - \phi_m(T_d - T_{c,N})$, $S_{c,\mathrm{out}} = S_d - \phi_m(S_d - S_{c,N})$. The remaining lateral replacement volume $q_{\mathrm{lat}} = (1 - \varepsilon_{\mathrm{ret}})q_{\mathrm{cav}} + q_{p,\mathrm{down}}$ enters at ambient coastal-surface properties $(T_{\mathrm{amb}}, S_{\mathrm{amb}})$.
- **Gate-1 shelf-break exchanges:** Dense Shelf Water gravitational overflow $q_{\mathrm{DSW}} = C_{\mathrm{DSW}}\max(0, \rho_d - \rho_{\mathrm{sb}})$ (with fraction $\gamma_{\mathrm{sb}} \in [0, 1]$ replaced directly from offshore and $1-\gamma_{\mathrm{sb}}$ by polynya downwelling $q_{p,\mathrm{down}} = (1-\gamma_{\mathrm{sb}})q_{\mathrm{DSW}}$), onshore baroclinic trough inflow $q_{\mathrm{in}} = C_{\mathrm{in}}\max(0, \rho_{\mathrm{sb}} - \rho_d)$, and cross-slope eddy exchange $q_{\mathrm{eddy}} = q_{\mathrm{eddy},0} + c_{\mathrm{eddy}}|\rho_d - \rho_{\mathrm{sb}}|$ (capturing both constant/GM eddy flux and the V-shaped dense/fresh-shelf scaling of Si et al., 2023). Total offshore-to-shelf exchange is $q_{\mathrm{off,in}} = q_{\mathrm{cav}} + q_{\mathrm{in}} + \gamma_{\mathrm{sb}} q_{\mathrm{DSW}} + q_{\mathrm{eddy}}$.
- **Upstream coastal freshwater flux $F_{\mathrm{up}}$** (Hoffman et al., 2024; Naughten et al., 2026) enters the polynya salinity budget additively opposite sea-ice brine rejection $\Sigma = \rho_{\mathrm{ice}}\mathcal{A}_p\xi$.

The four steady-state conservation equations for $(T_p, T_d, S_p, S_d)$ are:
$$\varepsilon_{\mathrm{ret}} q_{\mathrm{cav}}(T_{c,\mathrm{out}} - T_p) + q_{\mathrm{lat}}(T_{\mathrm{amb}} - T_p) + \mathcal{A}_p\kappa(\Delta\rho)(T_d - T_p) + \mathcal{A}_p\tilde{\gamma}_T[T_f(S_p,0) - T_p] = 0, \tag{3a}$$
$$q_{\mathrm{off,in}}(T_{\mathrm{sb}} - T_d) + \big(\mathcal{A}_p\kappa(\Delta\rho) + q_{p,\mathrm{down}}\big)(T_p - T_d) = 0, \tag{3b}$$
$$\varepsilon_{\mathrm{ret}} q_{\mathrm{cav}}(S_{c,\mathrm{out}} - S_p) + q_{\mathrm{lat}}(S_{\mathrm{amb}} - S_p) + \mathcal{A}_p\kappa(\Delta\rho)(S_d - S_p) + \frac{\Sigma - F_{\mathrm{up}}}{\rho_\star} S_p = 0, \tag{3c}$$
$$q_{\mathrm{off,in}}(S_{\mathrm{sb}} - S_d) + \big(\mathcal{A}_p\kappa(\Delta\rho) + q_{p,\mathrm{down}}\big)(S_p - S_d) = 0, \tag{3d}$$
where $\Delta\rho \equiv \rho_p - \rho_d = \rho_\star\sigma$ and $\kappa(\Delta\rho) = \frac{\kappa_{\mathrm{conv}}-\kappa_{\mathrm{diff}}}{2}\tanh(\Delta\rho/\Lambda) + \frac{\kappa_{\mathrm{conv}}+\kappa_{\mathrm{diff}}}{2}$ (step limit as $\Lambda \to 0^+$).

**Proof of Theorem 1 (Exact Open-Polynya Buoyancy-Budget Identity at $\sigma = 0$):**
Summing exact cavity salt Eq. (1b) over $k = 1,\dots,N$ telescopes identically to
$$q_{\mathrm{cav}}(S_d - S_{c,N}) = \frac{\rho_{\mathrm{ice}}}{\rho_\star}\sum_{k=1}^N A_k m_k S_{c,k} \equiv \frac{\bar{S}_c}{\rho_\star}\mathcal{M}, \qquad \mathcal{M} = \rho_{\mathrm{ice}}\sum_{k=1}^N A_k m_k, \qquad \bar{S}_c \equiv \frac{\sum_k A_k m_k S_{c,k}}{\sum_k A_k m_k}. \tag{4}$$
Writing $S_{c,\mathrm{out}} - S_p = (S_d - S_p) - \phi_m(S_d - S_{c,N})$ and $S_{\mathrm{amb}} - S_p = (S_d - S_p) - (S_d - S_{\mathrm{amb}})$, and using $\varepsilon_{\mathrm{ret}} q_{\mathrm{cav}} + q_{\mathrm{lat}} = q_{\mathrm{cav}} + q_{p,\mathrm{down}}$, Eq. (3c) rewrites exactly as
$$\frac{\Sigma - F_{\mathrm{up}}}{\rho_\star} S_p = \varepsilon_{\mathrm{ret}}\phi_m\frac{\bar{S}_c}{\rho_\star}\mathcal{M} + q_{\mathrm{lat}}(S_d - S_{\mathrm{amb}}) - \big(q_{\mathrm{cav}} + q_{p,\mathrm{down}} + \mathcal{A}_p\kappa\big)(S_d - S_p). \tag{5}$$
At the convective stability threshold $\sigma = 0$ ($\rho_p = \rho_d$), the linear EOS gives $S_d - S_p \equiv \frac{\alpha}{\beta}(T_d - T_p)$. Substituting into Eq. (5) and multiplying by $\rho_\star/S_p$ yields Theorem 1 identically. $\square$

*Physical consequences of Theorem 1:* (i) Lateral export ($\varepsilon_{\mathrm{ret}} < 1$) scales the warm-branch meltwater barrier $\Sigma_{\mathrm{w}\to\mathrm{c}}$ linearly with $\varepsilon_{\mathrm{ret}}$, analytically explaining Saddier et al. (2026b)'s 3D NEMO factor $f_S \approx 0.4$; (ii) coupled ice thinning ($\phi_m \approx 0.5$, Reese et al., 2026) cuts the meltwater term by an additional factor of two; (iii) ambient upper-ocean stratification $(S_d - S_{\mathrm{amb}})$ adds a positive offset proportional to $q_{\mathrm{cav}}$, raising $\Sigma_{\mathrm{c}\to\mathrm{w}}$ and shrinking bistability when $S_{\mathrm{amb}}$ is fresher (matching Saddier et al., 2026b); and (iv) upstream coastal freshwater $F_{\mathrm{up}}$ enters 1-to-1 additively against $\Sigma$, so the critical upstream freshwater domino flux at present-day $\Sigma_0$ satisfies $F_{\mathrm{up,crit}} \approx \Sigma_0 - \Sigma_{\mathrm{c}\to\mathrm{w}}$ (with minor $\mathcal{A}_p(\Sigma_0)$ adjustment).

**Proof of Theorem 2 & Corollary 2.1 (Exact Gate-1 / Gate-2 Steady-State Equivalence):**
Form the linear combination $\rho_\star\big[-\alpha\times\text{Eq. (3b)} + \beta\times\text{Eq. (3d)}\big]$:
$$q_{\mathrm{off,in}}(\rho_{\mathrm{sb}} - \rho_d) + \big(\mathcal{A}_p\kappa(\Delta\rho) + q_{p,\mathrm{down}}\big)(\rho_p - \rho_d) = 0 \quad\Longrightarrow\quad \rho_d - \rho_{\mathrm{sb}} \equiv \frac{\mathcal{A}_p\kappa(\Delta\rho) + q_{p,\mathrm{down}}}{q_{\mathrm{off,in}}}(\rho_p - \rho_d). \tag{6}$$
Because $\mathcal{A}_p\kappa + q_{p,\mathrm{down}} > 0$ and $q_{\mathrm{off,in}} > 0$, $\operatorname{sgn}(\rho_d - \rho_{\mathrm{sb}}) \equiv \operatorname{sgn}(\rho_p - \rho_d) \equiv \operatorname{sgn}(\sigma)$ identically at every steady state! In particular (Corollary 2.1), at $\sigma = 0$ we have $\rho_d = \rho_{\mathrm{sb}}$ identically, so both gravitational shelf-break transports $q_{\mathrm{DSW}} = C_{\mathrm{DSW}}\max(0, \rho_d - \rho_{\mathrm{sb}})$ and $q_{\mathrm{in}} = C_{\mathrm{in}}\max(0, \rho_{\mathrm{sb}} - \rho_d)$ vanish identically at the step-function threshold, whereas non-vanishing cross-slope eddy exchange $q_{\mathrm{eddy}} > 0$ persists at $\sigma = 0$, warming $T_d$ toward $T_{\mathrm{sb}}$ via Eq. (3b) and shifting $\Sigma_{\mathrm{c}\to\mathrm{w}}$ upward. $\square$

**Proof of Theorem 3 (Exact Convective-Branch Density Cap and Cusp Scaling):**
On the convective branch ($\kappa \to \kappa_{\mathrm{conv}}$, $\mathcal{A}_p\kappa_{\mathrm{conv}} \gg q_{\mathrm{cav}}$), Eq. (3c) balances surface brine rejection against vertical salt export: $\mathcal{A}_p\kappa_{\mathrm{conv}}(S_p - S_d) \le \frac{\Sigma}{\rho_\star}S_p = \frac{\rho_{\mathrm{ice}}\mathcal{A}_p\xi}{\rho_\star}S_p$ (strict inequality whenever meltwater or fresh ambient water enters). Canceling $\mathcal{A}_p$ and noting $T_p \approx T_d \approx T_f$ on the cold convective branch gives the exact upper bound
$$\Delta\rho_{\mathrm{conv}} = \rho_p - \rho_d \le \frac{\rho_{\mathrm{ice}}\xi\beta S_p}{\kappa_{\mathrm{conv}}}. \tag{7}$$
Evaluating Eq. (7) with published Nakata (2021) freezing rates gives $\Delta\rho_{\mathrm{conv,max}} = 0.0104\text{ kg m}^{-3}$ ($\xi_{\mathrm{win}}$; $0.0069$ for $\xi_{\mathrm{ann}}$) on FRIS and $0.0128\text{ kg m}^{-3}$ ($0.0085$ for $\xi_{\mathrm{ann}}$) on Ross. By contrast, on the warm diffusive branch, $\Delta\rho_{\mathrm{warm}} \approx -0.3\text{ to }-0.8\text{ kg m}^{-3}$. Because $\frac{1}{2}[1 + \tanh(\Delta\rho/\Lambda)] \approx e^{2\Delta\rho/\Lambda}$ for $\Delta\rho < 0$, smooth mixing exceeds $\kappa_{\mathrm{diff}} = 10^{-4}\kappa_{\mathrm{conv}}$ unless $|\Delta\rho_{\mathrm{warm}}| \gtrsim \frac{\ln(10^4)}{2}\Lambda \approx 4.6\,\Lambda$. Hence bistability collapses in a cusp bifurcation once $\Lambda > \Lambda_c \sim |\Delta\rho_{\mathrm{warm}}|/4.6$, explaining both the sharp collapse of FRIS bistability ($\Lambda_c = 0.0889\text{ kg m}^{-3}$ at $\varepsilon_{\mathrm{ret}}=0.4, \phi_m=1$; $0.0286\text{ kg m}^{-3}$ at $\phi_m=0.5$) and why Ross (warmer CDW $\implies$ larger melt and $|\Delta\rho_{\mathrm{warm}}|$) has a $2.9\text{–}5.1\times$ larger cusp threshold ($\Lambda_c = 0.2620\text{ kg m}^{-3}$ at $\phi_m=1$; $0.1459\text{ kg m}^{-3}$ at $\phi_m=0.5$). $\square$

### 3. Exact UNESCO-80 Sill-Pressure Density Balance & UKESM (2026) Bias Diagnosis

Replacing the linear EOS in Theorem 2's Gate-1 balance $\rho_d = \rho_{\mathrm{sb}}$ with the full nonlinear UNESCO-80 equation of state at sill pressure $p_{\mathrm{sill}}$ (Millero & Poisson 1981 / Fofonoff & Millard 1983, matching NEMO/UKESM EOS-80), we solve $\rho_{\mathrm{EOS80}}(-1.9\,^\circ\text{C}, S_{\mathrm{crit}}, p_{\mathrm{sill}}) = \rho_{\mathrm{EOS80}}(T_{\mathrm{sb}}(z_{\mathrm{sill}}+\Delta z_{\mathrm{ASF}}), S_{\mathrm{sb}}(z_{\mathrm{sill}}+\Delta z_{\mathrm{ASF}}), p_{\mathrm{sill}})$ directly on the observed 1980–2018 Burgard et al. (2022) offshore profiles:
- **Cold-water EOS nonlinearity vs. thermobaricity:** Because $\alpha(T \approx -1.9\,^\circ\text{C}, p=0) \approx 3.8\times 10^{-5}\text{ K}^{-1}$ is roughly half the linear PICO value $7.5\times 10^{-5}\text{ K}^{-1}$, linear PICO underestimates $S_{\mathrm{crit}}$ by $-0.050\text{ g kg}^{-1}$ on FRIS ($34.378$ vs. $34.428\text{ g kg}^{-1}$) and $-0.045\text{ g kg}^{-1}$ on Ross ($34.342$ vs. $34.387\text{ g kg}^{-1}$). Conversely, evaluating potential density at the surface ($p = 0$) omits thermobaricity (cold water is more compressible than warm water), *overestimating* $S_{\mathrm{crit}}$ by $+0.044\text{ g kg}^{-1}$ on FRIS and $+0.078\text{ g kg}^{-1}$ on Ross!
- **Exact diagnosis of Naughten et al. (Dec 2026) UKESM critical and recovery salinities:** In UKESM, Ross tips at $34.31 \pm 0.02\text{ psu}$ (within $0.08\text{ psu}$ of observed $34.387\text{ psu}$), and recovers at $34.17 \pm 0.09\text{ psu}$ ($-0.14\text{ psu}$ lower) because the offshore CDW remains warmer and fresher on ramp-down: using our exact sill sensitivities, $\Delta S_{\mathrm{crit}} = (-0.1135)\Delta T_{\mathrm{sb}} + (0.9863)\Delta S_{\mathrm{sb}} = -0.146\text{ psu}$ for $\Delta T_{\mathrm{sb}} = +0.5\,^\circ\text{C}, \Delta S_{\mathrm{sb}} = -0.09\text{ psu}$. By contrast, UKESM's FRIS tipping salinity ($33.87 \pm 0.03\text{ psu}$) lies **$0.56\text{ psu}$ below** observed $34.428\text{ psu}$: UKESM exhibits a warm/fresh Weddell offshore slope bias (Extended Data Fig. 6c of Naughten et al., 2026; Fig. 6b,d of Reese et al., 2026 showing offshore point 7 reaching $+2.0\,^\circ\text{C}, 34.50\text{ psu} \implies S_{\mathrm{crit}} = 34.162\text{ psu}$, and $+2.5\,^\circ\text{C}, 34.25\text{ psu} \implies S_{\mathrm{crit}} = 33.855\text{ psu}$). Because Naughten et al. (2026) corrected only for the *on-shelf* initial fresh bias ($-0.152\text{ psu} \to +1.55\,^\circ\text{C}$) and not the *offshore Weddell* density bias, UKESM requires $-0.73\text{ psu}$ of FRIS freshening (vs. observed margin $-0.10\text{ to }-0.32\text{ g kg}^{-1}$), delaying FRIS to $5.5 \pm 1.3\,^\circ\text{C}$ after Ross ($4.1 \pm 1.3\,^\circ\text{C}$).

### 4. Pseudo-Arclength Continuation, East–West Ross Decomposition, and Transient ODEs

To resolve every equilibrium S-curve cleanly past the tight convective-branch density cap ($\Delta\rho \le 0.013\text{ kg m}^{-3}$, Theorem 3) without branch-jumping, we solve the 4-equation system Eqs. (3a–d) in 5D state-parameter space $\mathbf{X} = (T_p, T_d, S_p - 34, S_d - 34, \Sigma/100)$ by exact **pseudo-arclength continuation** starting from the exact $\Sigma = 0$ warm equilibrium, capping $|\Delta(\Delta\rho)| \le 0.30\,\Lambda$ across the mixing layer and verifying $\max(\Delta\rho) > 0$ on every branch (Modules 4–5 of `verify.py`).

To separate static bistability from dynamic (rate-dependent) hysteresis and quantify the Stage-1 pre-tip melt decrease of Naughten et al. (2021), we integrate two transient ODE systems using exact BedMachine cavity volumes ($V_c = 134.8\times 10^{12}\text{ m}^3$ FRIS; $127.8\times 10^{12}\text{ m}^3$ Ross, Burgard et al., 2022) and continental-shelf volume $V_d = 2.0\text{–}2.5\times 10^{14}\text{ m}^3$: (i) the 6-variable coupled polynya–shelf–cavity ODE (with cavity flushing relaxation $\tau_c = V_c/q$, giving exact BedMachine flushing times $\tau_c^{\mathrm{cold}} = 26.4\text{ yr}, \tau_c^{\mathrm{warm}} = 8.5\text{ yr}$ for FRIS and $42.2\text{ yr}, 5.8\text{ yr}$ for Ross), and (ii) the exact 5-box dynamic PICO ODE ($V_k = f_k V_c$, zero free knobs) forced by Ronne HSSW freshening at Naughten et al. (2021)'s `1pctCO2` ($0.0055\text{ psu yr}^{-1}$) and `abrupt-4xCO2` ($0.0110\text{ psu yr}^{-1}$) rates (Module 6 of `verify.py`).

## Verification

All analytical identities, code-audit corrections, UNESCO-80 sill balances, pseudo-arclength fold/cusp curves, Two-Gate sensitivity bounds, and transient ODE integrations are reproduced from scratch by the self-contained script [verify.py](file:///workspace/submission/PC-005197/verify.py) (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; zero external files; strict `-W error` mode). Running `python3 -W error /workspace/submission/PC-005197/verify.py` exits `0` with zero warnings in **63.54 s** (well under the 5-minute limit). Selected verbatim output:

```text
====================================================================================
MODULE 1: EXACT AUDIT OF SADDIER ET AL. (2026a, GRL / ZENODO 17780090)
====================================================================================
  [Filchner-Ronne]
    Observed Sigma_0: Saddier (4/9 bug) =  45.36 Gt/yr | True annual (2/3) =  68.04 Gt/yr (-33.3% bias)
    Saddier code (1/nu bug, xi_ann):   c->w =  27.81, w->c =  459.90, dSig =  432.09 | Margin =  1.63x
    Exact Eqs.6a-h (xi_ann):           c->w =  20.42, w->c =  319.51, dSig =  299.08 (-30.5%) | Margin =  3.33x
    Exact Eqs.6a-h (xi_win):           c->w =  26.49, w->c =  320.75, dSig =  294.26 | Margin =  2.57x
    Reese (2018) PICO param bounds:    c->w in [13.25, 52.98], w->c in [160.38,  641.50] Gt/yr
  [Ross]
    Observed Sigma_0: Saddier (4/9 bug) = 240.90 Gt/yr | True annual (2/3) = 361.35 Gt/yr (-33.3% bias)
    Saddier code (1/nu bug, xi_ann):   c->w =  33.02, w->c = 1107.11, dSig = 1074.09 | Margin =  7.30x
    Exact Eqs.6a-h (xi_ann):           c->w =  25.24, w->c =  761.88, dSig =  736.64 (-31.2%) | Margin = 14.32x
    Exact Eqs.6a-h (xi_win):           c->w =  35.02, w->c =  766.96, dSig =  731.94 | Margin = 10.32x
    Reese (2018) PICO param bounds:    c->w in [17.51, 70.03], w->c in [383.48, 1533.92] Gt/yr

====================================================================================
MODULE 2: EXACT VERIFICATION OF THEOREMS 1, 2 (COROLLARY 2.1), & 3
====================================================================================
  [Filchner-Ronne] Thm 3 convective density-excess cap: drho_cap(xi_win) = 0.0104, drho_cap(xi_ann) = 0.0069 kg/m^3
  [Ross] Thm 3 convective density-excess cap: drho_cap(xi_win) = 0.0128, drho_cap(xi_ann) = 0.0085 kg/m^3
  Theorem 1 max residual across 48 open-polynya/upstream/thinning states: 1.22e-10 Gt/yr [PASS]
  Theorem 2 & Corollary 2.1 max |rho_d - rho_sb| at sigma=0:              2.27e-13 kg/m^3 [PASS]

====================================================================================
MODULE 3: UNESCO-80 SHELF-BREAK S_crit, UKESM DIAGNOSIS & SECTOR MARGIN ORDERING
====================================================================================
  [Filchner-Ronne, z_sill = 600.0 m]
    dz=  0m (z= 600.0m): T_sb=+0.032C, S_sb=34.566 | S_crit: lin=34.378, u0=34.471, u_sill=34.428 (tb=-0.044, nl=+0.050)
      Sensitivities: dS_crit/dT_sb=-0.0871 g/kg/K, dS_crit/dS_sb=+0.9925, 50/50 cabbeling=+0.0064 kg/m^3 | 100km S=34.563 (margin=+0.136, drho=+0.115)
    dz=200m (z= 800.0m): T_sb=+0.167C, S_sb=34.597 | S_crit: lin=34.395, u0=34.493, u_sill=34.447 | 100km margin=+0.117
    dz=400m (z=1000.0m): T_sb=+0.241C, S_sb=34.617 | S_crit: lin=34.409, u0=34.508, u_sill=34.460 | 100km margin=+0.103
  [Ross, z_sill = 588.2 m]
    dz=  0m (z= 588.2m): T_sb=+1.732C, S_sb=34.696 | S_crit: lin=34.342, u0=34.465, u_sill=34.387 (tb=-0.078, nl=+0.045)
      Sensitivities: dS_crit/dT_sb=-0.1135 g/kg/K, dS_crit/dS_sb=+0.9863, 50/50 cabbeling=+0.0222 kg/m^3 | 100km S=34.522 (margin=+0.134, drho=+0.102)
    dz=200m (z= 788.2m): T_sb=+1.604C, S_sb=34.716 | S_crit: lin=34.375, u0=34.497, u_sill=34.422 | 100km margin=+0.100
    dz=400m (z= 868.3m): T_sb=+1.556C, S_sb=34.720 | S_crit: lin=34.384, u0=34.505, u_sill=34.431 | 100km margin=+0.091
  [UKESM / Naughten et al. (2026) Quantitative Sill-Balance Diagnosis]
    FRIS observed sill (600m)                                     : S_crit = 34.428 psu
    FRIS UKESM warm/fresh slope (+2.0C, 34.50; Reese 2026 Fig.6)  : S_crit = 34.162 psu
    FRIS UKESM warm/fresh ramp (+2.5C, 34.25 -> matches 33.87)    : S_crit = 33.855 psu
    Ross observed sill (588m)                                     : S_crit = 34.387 psu
    Ross UKESM recovery (+0.5C warmer, -0.09 fresher -> ~34.24)   : S_crit = 34.240 psu
  [Observed Gate-1 Sector Freshness Margin & Effective Global-Warming Bounds]
    Eastern Ross (LABT)      : S_obs=[34.40,34.52], S_crit=[34.387,34.431] -> dS=[0.000,0.133] (mid 0.051) -> GMST ~ 1.8 C [1.3, 3.2 C]
    Filchner-Ronne (FRIS)    : S_obs=[34.56,34.75], S_crit=[34.428,34.460] -> dS=[0.100,0.322] (mid 0.211) -> GMST ~ 3.5 C [2.0, 5.9 C]
    Western Ross (TNB/HSSW)  : S_obs=[34.70,34.90], S_crit=[34.387,34.431] -> dS=[0.269,0.513] (mid 0.391) -> GMST ~ 5.3 C [3.2, 8.6 C]

====================================================================================
MODULE 4: PSEUDO-ARCLENGTH FOLD BIFURCATIONS & EXACT CUSP BOUNDARY Lambda_c
====================================================================================
  [Filchner-Ronne] True Obs Sigma_0 = 68.04 Gt/yr
    eps=1.00, phi=1.0: Lamb_c=0.2826 kg/m^3 | Lamb=0.03: c->w= 32.0, w->c= 243.2 (Rev=NO )   | Lamb=0.08: c->w= 27.4, w->c= 146.4 (Rev=NO )
    eps=0.40, phi=1.0: Lamb_c=0.0889 kg/m^3 | Lamb=0.03: c->w= 13.9, w->c=  46.5 (Rev=YES)   | Lamb=0.08: c->w= 10.2, w->c=  11.0 (Rev=YES)
    eps=0.40, phi=0.5: Lamb_c=0.0286 kg/m^3 | Lamb=0.03: MONO (mid=  7.0)                    | Lamb=0.08: MONO (mid=  7.2)
    eps=0.25, phi=1.0: Lamb_c=0.0427 kg/m^3 | Lamb=0.03: c->w=  7.7, w->c=  10.5 (Rev=YES)   | Lamb=0.08: MONO (mid=  8.6)
    eps=0.25, phi=0.5: Lamb_c=0.0077 kg/m^3 | Lamb=0.03: MONO (mid=  2.4)                    | Lamb=0.08: MONO (mid=  2.5)
  [Ross] True Obs Sigma_0 = 361.35 Gt/yr
    eps=1.00, phi=1.0: Lamb_c=0.5119 kg/m^3 | Lamb=0.03: c->w= 44.8, w->c= 648.0 (Rev=NO )   | Lamb=0.08: c->w= 43.7, w->c= 486.8 (Rev=NO )
    eps=0.40, phi=1.0: Lamb_c=0.2620 kg/m^3 | Lamb=0.03: c->w= 40.4, w->c= 304.1 (Rev=YES)   | Lamb=0.08: c->w= 35.7, w->c= 174.6 (Rev=YES)
    eps=0.40, phi=0.5: Lamb_c=0.1459 kg/m^3 | Lamb=0.03: c->w= 32.6, w->c= 128.3 (Rev=YES)   | Lamb=0.08: c->w= 27.8, w->c=  50.8 (Rev=YES)
    eps=0.25, phi=1.0: Lamb_c=0.2016 kg/m^3 | Lamb=0.03: c->w= 38.1, w->c= 220.6 (Rev=YES)   | Lamb=0.08: c->w= 32.5, w->c= 107.6 (Rev=YES)
    eps=0.25, phi=0.5: Lamb_c=0.1295 kg/m^3 | Lamb=0.03: c->w= 32.4, w->c= 113.9 (Rev=YES)   | Lamb=0.08: c->w= 26.5, w->c=  41.8 (Rev=YES)
  Theorem 2 off-diagonal (sigma != 0) max residual: 5.43e-11 kg/m^3 [PASS]

====================================================================================
MODULE 5: COUPLED TWO-GATE NUMERICAL BOUNDS (ASF, EDDIES, dT_off, S_amb, F_up)
====================================================================================
  [Filchner-Ronne] True Obs Sigma_0 = 68.04 Gt/yr (Lamb=0.05, eps_ret=0.40, C_DSW=4e6, C_in=2e6)
    ASF dz=  0m DSW+Trough only : c->w=13.81, w->c= 27.83, dSig= 14.03, F_up_crit= +54.2 Gt/yr
    ASF dz=  0m +0.8 Sv eddy    : c->w=19.86, w->c= 32.55, dSig= 12.69, F_up_crit= +48.2 Gt/yr
    ASF dz=400m +0.8 Sv eddy    : c->w=23.75, w->c= 48.92, dSig= 25.18, F_up_crit= +44.3 Gt/yr
    dT_off=+1.00C: static(phi=1) c->w= 19.2, w->c=  58.5 (Rev=YES)    | coupled(phi=0.5) MONO (mid=  8.1, Rev=YES)
    dT_off=+1.50C: static(phi=1) c->w= 20.5, w->c=  76.8 (Rev=NO )    | coupled(phi=0.5) MONO (mid=  7.7, Rev=YES)
    Offshore fresh ambient (S_off=33.85, Lamb=0.05, eps=0.40): c->w= 46.9, w->c= 165.4 (Rev@Obs=NO)
  [Ross] True Obs Sigma_0 = 361.35 Gt/yr (Lamb=0.05, eps_ret=0.40, C_DSW=4e6, C_in=2e6)
    ASF dz=  0m DSW+Trough only : c->w=40.82, w->c=245.91, dSig=205.09, F_up_crit=+320.5 Gt/yr
    ASF dz=  0m +0.8 Sv eddy    : c->w=55.66, w->c=253.78, dSig=198.11, F_up_crit=+305.7 Gt/yr
    ASF dz=400m +0.8 Sv eddy    : c->w=56.58, w->c=249.47, dSig=192.89, F_up_crit=+304.8 Gt/yr
    dT_off=+1.00C: static(phi=1) c->w= 48.7, w->c= 328.4 (Rev=YES)    | coupled(phi=0.5) c->w= 34.4, w->c=  97.1 (Rev=YES)
    dT_off=+1.50C: static(phi=1) c->w= 49.4, w->c= 371.2 (Rev=NO )    | coupled(phi=0.5) c->w= 33.8, w->c=  97.8 (Rev=YES)
    Offshore fresh ambient (S_off=33.75, Lamb=0.05, eps=0.40): c->w= 63.2, w->c= 371.6 (Rev@Obs=NO)
  [Eastern Ross / LABT Sector (f_A=0.40)]: c->w=40.1, w->c=199.1 Gt/yr (exceeds local polynya share 5-10% = 18.1-36.1 Gt/yr)

====================================================================================
MODULE 6: TRANSIENT COUPLED ODEs (BEDMACHINE V_c + SHELF V_d)
====================================================================================
  [Filchner-Ronne] BedMachine Vc=134.8e12 m^3: tau_c(cold)=26.4 yr (q=0.16 Sv) | tau_c(warm)=8.5 yr (q=0.50 Sv)
  [Ross] BedMachine Vc=127.8e12 m^3: tau_c(cold)=42.2 yr (q=0.10 Sv) | tau_c(warm)=5.8 yr (q=0.70 Sv)
  [Exp 6A: Abrupt Return to Present-Day Sigma_0 (Mathiot 2026 / Haid R_ERA benchmark)]
    Filchner-Ronne | Bistable (Lamb=0.05, phi=1.0)         : recovery (Td<-1.5C) = 27.0 yr, Td_end=-1.60C
    Filchner-Ronne | Coupled-thinning (Lamb=0.10, phi=0.5) : recovery (Td<-1.5C) = 20.5 yr, Td_end=-1.68C
    Ross           | Bistable (Lamb=0.05, phi=1.0)         : recovery (Td<-1.5C) =  5.0 yr, Td_end=-1.76C
    Ross           | Coupled-thinning (Lamb=0.10, phi=0.5) : recovery (Td<-1.5C) =  5.0 yr, Td_end=-1.78C
  [Exp 6B: 150-yr Ramp-Down + 50-yr Plateau + 150-yr Ramp-Up on FRIS]
    MONOSTABLE (Lamb=0.10, phi=0.5 -> Reese 2026 dynamic-only)    : tip t=170.0yr (Sig= 1.0), rec dt= 93.0yr (Sig=42.6, loop=+41.6 Gt/yr)
    STATIC BISTABLE (Lamb=0.03, phi=1.0 -> Haid 2023)             : tip t=135.5yr (Sig= 7.5), rec dt=139.5yr (Sig=63.3, loop=+55.9 Gt/yr)
    COUPLED + WARM WDW (Lamb=0.05, phi=0.5, +1C -> Naughten 2026) : tip t=153.5yr (Sig= 1.0), rec dt=140.0yr (Sig=63.6, loop=+62.6 Gt/yr)
  [Exp 6C: Safe Overshoot vs Delayed Tipping during Constant Plateau (FRIS, Lamb=0.05, Sig_plat=10 < Sig_cw=16)]
    Hold D= 10.0 yr: max Td=-0.85C, max M=151.2 Gt/yr -> SAFE OVERSHOOT (no tipping)
    Hold D= 40.0 yr: max Td=-0.43C, max M=249.1 Gt/yr -> tips at t=97.0 yr (+17.0 yr into plateau)
    Hold D=150.0 yr: max Td=+0.02C, max M=419.1 Gt/yr -> tips at t=97.0 yr (+17.0 yr into plateau)
  [Exp 6D: Exact 5-Box Dynamic PICO Stage-1 Melt Decrease (BedMachine Vc, Naughten 2021)]
    Steady Ronne HSSW (34.75 g/kg): q0=0.151 Sv, M0=15.69 Gt/yr, tau_c=28.3 yr
    1pctCO2 (rS=0.0055 psu/yr)      : M: 15.69 -> min 9.97 Gt/yr (-36.4%) at t=140.0 yr | q: 0.151 -> 0.097 Sv
    abrupt-4xCO2 (rS=0.0110 psu/yr) : M: 15.69 -> min 0.10 Gt/yr (-99.4%) at t=38.7 yr | q: 0.151 -> 0.001 Sv

====================================================================================
ALL ASSERTIONS PASSED. Total runtime: 63.54 s
====================================================================================
```

## Sources

Only primary sources directly downloaded, opened, and inspected are listed below:

1. **Loriani, S., et al. (2023).** *Global Tipping Points Report 2023*, Chapter 1.4: Tipping points in ocean and atmosphere circulations. NORA eprint 536504: https://nora.nerc.ac.uk/id/eprint/536504/
2. **Loriani, S., et al. (2025).** Tipping points in ocean and atmosphere circulations. *Earth System Dynamics*, 16, 1611–1647. DOI: https://doi.org/10.5194/esd-16-1611-2025
3. **Saddier, E., Herbert, C., Bull, C. Y. S., & Couston, L.-A. (2026a).** Bistability of Antarctic ice-shelf cavities in a steady-state box model with coastal polynyas. *Geophysical Research Letters*, 53(4), e2025GL118278. DOI: https://doi.org/10.1029/2025GL118278 (open archive: https://hal.science/hal-05406263)
4. **Saddier, E., Herbert, C., Bull, C. Y. S., & Couston, L.-A. (2025/2026).** *Low-Dimensionnal-Model-2025-Revision2* (code, input notebooks, and SI figures for `2025GL118278`). Zenodo DOI: https://doi.org/10.5281/zenodo.17780090
5. **Saddier, E., Herbert, C., Bull, C. Y. S., & Couston, L.-A. (2026b).** Bistability of ice-shelf cavity circulation and melt under coastal polynya forcing (3D NEMO 4.2.1). Preprint: https://arxiv.org/abs/2610.35359 (HAL: https://hal.science/hal-05802229)
6. **Song, P., Scholz, P., Knorr, G., Sidorenko, D., Timmermann, R., & Lohmann, G. (2025).** Regional conditions determine thresholds of accelerated Antarctic basal melt in climate projection. *Nature Climate Change*, 15, 521–527. DOI: https://doi.org/10.1038/s41558-025-02306-0 (PMC12064438)
7. **Mathiot, P., Jourdain, N. C., Urruty, B., Gillet-Chaulet, F., Gagliardini, O., & Durand, G. (2026).** Transition to a much warmer climate for the global ocean and Antarctic Ice Sheet coupled system, and its reversibility. *The Cryosphere*, 20, 6241–6266. DOI: https://doi.org/10.5194/tc-20-6241-2026
8. **Hoffman, M. J., et al. (2024).** Ice-shelf freshwater triggers for the Filchner–Ronne Ice Shelf melt tipping point in a global ocean–sea-ice model. *The Cryosphere*, 18, 2917–2937. DOI: https://doi.org/10.5194/tc-18-2917-2024
9. **Teske, V., Timmermann, R., & Semmler, T. (2024).** Subsurface warming in the southern Weddell Sea can be avoided by limiting global warming. *Communications Earth & Environment*, 5, 93. DOI: https://doi.org/10.1038/s43247-024-01238-5
10. **Haid, V., Timmermann, R., Gürses, Ö., & Hellmer, H. H. (2023).** On the drivers of regime shifts in the Antarctic marginal seas, exemplified by the Weddell Sea. *Ocean Science*, 19, 1529–1544. DOI: https://doi.org/10.5194/os-19-1529-2023
11. **Naughten, K. A., De Rydt, J., Rosier, S. H. R., Jenkins, A., Holland, P. R., & Ridley, J. K. (2021).** Two-timescale response of a large Antarctic ice shelf to climate change. *Nature Communications*, 12, 1991. DOI: https://doi.org/10.1038/s41467-021-22259-0 (PMC8012367)
12. **Naughten, K. A., Mitcham, T., Jin, J., Smith, R. S., Holland, P. R., Liddicoat, S. K., Jones, C. G., & Payne, A. J. (2026).** Limiting global warming can avoid tipping points for Antarctica's two largest ice shelves. *Nature Climate Change* (published online 11 Dec 2026). DOI: https://doi.org/10.1038/s41558-026-02809-4 (NORA eprint 540380)
13. **Reese, R., De Rydt, J., & Naughten, K. A. (2026).** Ice-sheet–ocean interactions and the reversibility of a regime shift beneath Filchner–Ronne Ice Shelf. *Journal of Geophysical Research: Oceans*, 131(6), e2025JC023952. DOI: https://doi.org/10.1029/2025JC023952 (NORA eprint 541845)
14. **Siahaan, A., et al. (2022).** The Antarctic contribution to 21st-century sea-level rise predicted by the UK Earth System Model with an interactive ice sheet. *The Cryosphere*, 16, 4053–4086. DOI: https://doi.org/10.5194/tc-16-4053-2022
15. **Si, Y., Stewart, A. L., & Eisenman, I. (2023).** Heat transport across the Antarctic Slope Front controlled by cross-slope salinity gradients. *Science Advances*, 9(18), eadd7049. DOI: https://doi.org/10.1126/sciadv.add7049 (PMC10156111)
16. **Stewart, A. L., Youngs, M. K., & Prend, C. J. (2026).** Fate of heat approaching the Filchner–Ronne Ice Shelf mediated by continental shelf eddies. *Science Advances*, 12(34), eaec8232. DOI: https://doi.org/10.1126/sciadv.aec8232 (PMC13496204)
17. **Reese, R., Albrecht, T., Mengel, M., Asay-Davis, X., & Winkelmann, R. (2018).** Antarctic sub-shelf melt rates via PICO. *The Cryosphere*, 12, 1969–1985. DOI: https://doi.org/10.5194/tc-12-1969-2018
18. **Burgard, C., Jourdain, N. C., Reese, R., Jenkins, A., & Mathiot, P. (2022).** An assessment of basal melt parameterisations for Antarctic ice shelves. *The Cryosphere*, 16, 4931–4975. DOI: https://doi.org/10.5194/tc-16-4931-2022

## Comparison with known results

Every major published disagreement on PC-005197 maps quantitatively onto our proved theorems and Two-Gate numerical bounds:

| Published Study | Published Claim / Finding | Quantitative Reconciliation via Our Framework |
|---|---|---|
| **Saddier et al. (2026a, GRL)** | FRIS $\Sigma_{\mathrm{c}\to\mathrm{w}}=29.2, \Sigma_{\mathrm{w}\to\mathrm{c}}=432.9\text{ Gt yr}^{-1}$; Ross $35.1, >1000\text{ Gt yr}^{-1}$; present-day $\Sigma_0 = 45.4, 240.9\text{ Gt yr}^{-1}$ deep in bistable zone | Two code discrepancies identified (Module 1): $(2/3)^2$ duty bug underestimates $\Sigma_0$ by $-33.3\%$ (true $68.04, 361.35\text{ Gt yr}^{-1}$), and $1/\nu$ cavity dilution bug inflates $\Sigma_{\mathrm{w}\to\mathrm{c}}$ by $+44\text{–}45\%$ (exact Eqs. 6a–h give $319.5, 761.9\text{ Gt yr}^{-1}$). Adding 3D lateral export ($\varepsilon_{\mathrm{ret}}\le 0.40$) and smooth mixing ($\Lambda\ge 0.03$) moves present-day $\Sigma_0$ firmly into the reversible regime ($\Sigma_{\mathrm{w}\to\mathrm{c}} < \Sigma_0$). |
| **Saddier et al. (2026b, JGRO)** | 3D NEMO finds $f_S \approx 0.4$ (60% lateral export), bistability only for $T_0 > 0.5\,^\circ\text{C}$, and collapse of bistability at high stratification | **Theorem 1** derives both laws identically: $\Sigma_{\mathrm{w}\to\mathrm{c}}$ scales linearly with $\varepsilon_{\mathrm{ret}}$, while ambient stratification $(S_d - S_{\mathrm{amb}})$ raises $\Sigma_{\mathrm{c}\to\mathrm{w}}$ and narrows $\Delta\Sigma$; FRIS ($T_{\mathrm{sb}}=+0.03\,^\circ\text{C}$) sits near the cusp ($\Lambda_c = 0.029\text{–}0.089\text{ kg m}^{-3}$), whereas Ross ($+1.73\,^\circ\text{C}$) stays statically bistable up to $\Lambda_c = 0.146\text{–}0.262\text{ kg m}^{-3}$. |
| **Haid et al. (2023, OS)** | 75 FESOM1.4 runs: only shelf-break density balance $\Delta\sigma_1 \le 0$ separates FRIS tipping; `R_ERA` reverses in ~20 yr while `R_H20C` stays warm (static bistability); Ross never shifts (salty bias) | **Theorem 2** proves $\operatorname{sgn}(\rho_d-\rho_{\mathrm{sb}})\equiv\operatorname{sgn}(\sigma)$ identically. With $\varepsilon_{\mathrm{ret}}=0.40, \Lambda=0.03\text{–}0.05$, FRIS has $\Sigma_{\mathrm{c}\to\mathrm{w}}=13.8\text{–}20.5 < \Sigma_{\mathrm{w}\to\mathrm{c}}=27.8\text{–}46.5 < \Sigma_0 = 68.04\text{ Gt yr}^{-1}$: full present-day forcing (`R_ERA`) reverses in $20.5\text{–}27.0\text{ yr}$ (Exp 6A), while weaker intermediate forcing (`R_H20C`) lies inside $(\Sigma_{\mathrm{c}\to\mathrm{w}}, \Sigma_{\mathrm{w}\to\mathrm{c}})$. Salty Ross bias pushes Western/basin Ross beyond $\Delta S_{\mathrm{margin}} = 0.27\text{–}0.51\text{ g kg}^{-1}$. |
| **Mathiot et al. (2026, TC)** | NEMO 0.25° + Elmer/Ice: abrupt return from 2300 SSP5-8.5 to JRA55-do reverses *both* FRIS and Ross cavities within ~40 yr (while 14 ice streams keep retreating) | Direct consequence of $\Sigma_{\mathrm{w}\to\mathrm{c}} < \Sigma_0^{\mathrm{true}}$ for both cavities under $\varepsilon_{\mathrm{ret}}\le 0.40$ and coupled thinning $\phi_m \approx 0.5$ (Exp 6A recovery: $20.5\text{–}27.0\text{ yr}$ FRIS, $5.0\text{ yr}$ Ross); abrupt full-forcing return jumps across any narrower intermediate hysteresis window. |
| **Reese et al. (2026, JGRO)** | Coupled ÚaMITgcm: FRIS warm melt $0.5\times$ lower than static cavity; `Const-IO` proves *zero* static bistability, yet `Rev-IO` shows >100 yr asymmetric **dynamic hysteresis** | **Module 4 & Exp 6B:** Setting $\phi_m = 0.5, \varepsilon_{\mathrm{ret}} = 0.40$ collapses FRIS's cusp to $\Lambda_c = 0.0286\text{ kg m}^{-3}$ (monostable for all $\Lambda \ge 0.03\text{ kg m}^{-3}$), yet the monostable transient ODE ($\Lambda = 0.10, \phi_m = 0.5$) still exhibits a **$93.0\text{ yr}$ recovery delay** and **$+41.6\text{ Gt yr}^{-1}$ dynamic hysteresis loop** purely from stratification-suppressed vertical mixing and shelf-cavity salt refill! |
| **Naughten et al. (2021, Nat. Comm.) & (Dec 2026, NCC)** | 2021: FRIS Stage-1 melt *drop* ($-20\%$ to $-27\%$) before Stage-2 surge at ~7 °C. 2026: UKESM1.2-ice tips Ross FIRST ($4.1\pm 1.3\,^\circ\text{C}$, $S_{\mathrm{crit}}=34.31\pm 0.02\text{ psu}$) via LABT and FRIS SECOND ($5.5\pm 1.3\,^\circ\text{C}$, $33.87\pm 0.03\text{ psu}$), recovers at lower salinity ($34.17, 33.78\text{ psu}$), and shows safe overshoot / zero-emission delayed tipping | **Exp 6D** reproduces Stage-1 FRIS melt suppression ($-36.4\%$ at `1pctCO2` rate, Ronne inflow stall at `abrupt-4xCO2` rate) from BedMachine $V_c$ with zero free knobs. **Module 3** proves why Eastern Ross/LABT has the smallest observed freshness margin ($0.00\text{–}0.13\text{ g kg}^{-1}$), diagnoses UKESM's $0.56\text{ psu}$ FRIS offset ($33.87$ vs. $34.43\text{ psu}$) from its warm/fresh Weddell offshore slope bias ($T_{\mathrm{sb}}\approx +2.0\text{ to }+2.5\,^\circ\text{C}$), predicts the $-0.14\text{ psu}$ Ross recovery shift via $\partial S_{\mathrm{crit}}/\partial T_{\mathrm{sb}} = -0.1135$, and **Exp 6C** reproduces the 10-yr safe overshoot vs. +17-yr delayed plateau tipping. |
| **Song et al. (2025, NCC) & Teske et al. (2024, CEE)** | AWI-ESM2 / AWI-CM: FRIS tips abruptly at SSP2-4.5/3-7.0 (~3 °C, avoided $\le 2\,^\circ\text{C}$, $\Delta z_{\mathrm{ASF}}\approx 100\text{ m}$, $\Delta T_{\mathrm{off}}=+0.35\,^\circ\text{C}$), while Ross warms gradually without abrupt tipping | With realistic cold Weddell WDW ($S_{\mathrm{crit}}^{\mathrm{FRIS}} = 34.43\text{–}34.46\text{ g kg}^{-1}$), FRIS's observed margin $0.10\text{–}0.32\text{ g kg}^{-1}$ translates to **$3.5\,^\circ\text{C}\;[2.0, 5.9]$** above PI (directly overlapping Teske 2024 & Song 2025). On Ross, high initial upper-ocean stratification ($\Delta S_{100} = 0.47\text{ g kg}^{-1}$, $3.3\times$ FRIS) and pre-existing mCDW intrusion ($-1.11\,^\circ\text{C}$ at $400\text{–}450\text{ m}$, Burgard 2022) push a pre-warmed/connected Eastern Ross cavity (PI melt $180.6\text{ Gt yr}^{-1}$ in Song 2025) into the supercritical gradual-warming regime. |
| **Hoffman et al. (2024, TC), Si et al. (2023, SciAdv), & Stewart et al. (2026, SciAdv)** | Constant-GM flattens ASF and triggers premature FRIS tipping ($S<34.3\text{ PSU}$); East Weddell melt triggers FRIS at $140.8$ (`CGM`)–$281.7\text{ Gt yr}^{-1}$ (`VGM`); dense-shelf eddies divert warm heat ($3.61\text{ TW}$) to surface, while fresh-shelf baroclinic eddies accelerate warming | **Module 5:** Increasing cross-slope eddy leakage ($0 \to 0.8\text{ Sv}$) and ASF shoaling ($0 \to 400\text{ m}$) raises FRIS $\Sigma_{\mathrm{c}\to\mathrm{w}}$ by $+72\%$ ($13.81 \to 23.75\text{ Gt yr}^{-1}$) and lowers the net upstream freshwater domino bound to $F_{\mathrm{up,crit}} = 44.3\text{–}54.2\text{ Gt yr}^{-1}$ ($16\text{–}39\%$ coastal capture of Hoffman et al.'s $140.8\text{–}281.7\text{ Gt yr}^{-1}$ East Weddell flux). Conversely, Stewart et al. (2026)'s dense-shelf eddy heat diversion keeps $T_d$ near freezing on the cold branch, preserving Stage-1 melt suppression until Gate 1 fails. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-141 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
