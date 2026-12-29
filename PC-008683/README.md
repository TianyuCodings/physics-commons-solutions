# PC-8683: Effect of the temporary historical sea-surface warming pattern on peak warming after all emissions cease

# Effect of the Temporary Historical Sea-Surface Warming Pattern on Peak Warming After All Emissions Cease (PC-008683)

## Result

We quantify how explicitly representing the temporary historical sea-surface temperature (SST) warming pattern—and its uncertain split into forced vs. unforced components, post-cutoff relaxation timescales, and stochastic future internal realizations—shifts post-cutoff peak warming ($T_{\text{peak}}$), additional post-cutoff warming ($\Delta T_{\text{add}} = T_{\text{peak}} - T(t_c)$), end-of-century temperature ($T_{2100}$), and Paris exceedance probabilities $P(>1.5\,^\circ\text{C})$ and $P(>2.0\,^\circ\text{C})$ in the abrupt all-emissions-cutoff ("emissions-commitment") scenario, while strictly enforcing consistency with observed historical warming ($\Delta T_{2006\text{--}2018} = 1.03 \pm 0.10\text{ K}$) and Earth's energy imbalance ($N_{2006\text{--}2018} = 0.79 \pm 0.16\text{ W m}^{-2}$).

Our central physical finding is a **dual-sign, timescale-desynchronization mechanism** governed by the historical energy-budget trade-off between the pattern effect ($P_{\text{ref}} < 0$) and uncertain present-day aerosol forcing ($F_{\text{aer,h}} < 0$). Because both terms cooled the historical climate, adding a cooling pattern effect shifts part of the inferred historical cooling from aerosols to the SST pattern ($\text{corr}(P_{\text{ref}}, F_{\text{aer,h}}) = -0.484$, shifting posterior $F_{\text{aer,h}}$ from $-1.04$ to $-0.83\text{ W m}^{-2}$ and $S$ from $2.94$ to $3.31\text{ K}$). Upon abrupt cessation of all emissions, **aerosol cooling vanishes instantaneously** ($t' = 0$), whereas **pattern-effect cooling relaxes gradually** on a timescale $\tau$ while methane ($\tau_{\text{CH}_4} \approx 11\text{ yr}$) and CO$_2$ are already drawing down. Consequently, the sign and magnitude of the peak-warming shift depend fundamentally on **which baseline is used** and **how fast and stochastically the pattern relaxes**:

1. **Relative to a single constant-feedback, physical-ocean Bayesian model (`Model 0`, $P \equiv 0$, IPCC AR6/S20 process+paleo $\lambda_{\text{lt}}$ prior, Bellouin/AR6 aerosol prior, CMIP5/6 physical ocean $\gamma = 0.67 \pm 0.18\text{ W m}^{-2}\text{ K}^{-1}$)** at a 2020 cutoff (temperatures relative to 1850 unless noted):
   - **Mean-reverting full-prior mixture (`Model P`, $f_{\text{forced}} \sim U[0,1]$, $\tau_u \in [5,40]\text{ yr}$, $\tau_f \in [25,200]\text{ yr}$, $\tau_{fa} \in [5,25]\text{ yr}$)**: Converting instantaneous aerosol unmasking into delayed pattern relaxation **lowers** median peak warming from **$1.444$ to $1.372\text{ K}$ ($\Delta T_{\text{peak}} = -0.072\text{ K}$; $\Delta(\Delta T_{\text{add}}) = -0.062\text{ K}$)** and reduces $P(>1.5\,^\circ\text{C})$ from **$38.1\%$ to $26.9\%$ ($-11.2\text{ pp}$)** and $P(>2.0\,^\circ\text{C})$ from **$1.71\%$ to $1.42\%$ ($-0.29\text{ pp}$)**, while **raising** $T_{2100}$ from **$0.968$ to $1.021\text{ K}$ ($+0.053\text{ K}$)**. (Relative to the 1861–1880 baseline, $T_{\text{peak}}$ shifts identically by $-0.080\text{ K}$ from $1.546$ to $1.466\text{ K}$, and $P_{1870}(>1.5\,^\circ\text{C})$ drops from $59.2\%$ to $44.0\%$.)
   - **Conditional mechanistic regime dependence (COM20 vs. `Model 0`)**:
     - *Forced GHG-thermostat pattern* ($f_{\text{forced}} = 1$, $P_{f,1} = -\alpha_f(T - T_p)$, $\tau_f = 30\text{--}150\text{ yr}$): strongly **negative** peak shift ($\Delta T_{\text{peak}} = -0.109$ to $-0.126\text{ K}$; $P(>1.5\,^\circ\text{C})$ drops from $38.1\%$ to **$17.5\text{--}20.2\%$**, $-17.8$ to $-20.6\text{ pp}$; $P(>2.0\,^\circ\text{C})$ drops to **$0.48\text{--}0.76\%$**), because $-\alpha_f(T-T_p)$ enters the system damping impedance and actively damps the immediate post-cutoff warming spike.
     - *Fast unforced* ($\tau_u = 10\text{ yr}$) or *aerosol-forced* ($\tau_{fa} = 10\text{ yr}$) relaxation: near-cancellation on the median ($\Delta T_{\text{peak}} = -0.020$ and $-0.033\text{ K}$; $P(>1.5\,^\circ\text{C}) = 36.3\%$ and $34.6\%$), while **nearly doubling $P(>2.0\,^\circ\text{C})$** from $1.71\%$ to **$3.16\%$ ($+1.44\text{ pp}$)** and **$2.81\%$ ($+1.09\text{ pp}$)**. For very rapid unforced reversal ($\tau_u = 5\text{ yr}$, crossing the analytical threshold $\phi_{\text{rel}}(t'_*) > \phi_{\text{crit}} \approx 0.65$), the median shift turns **positive** ($+0.022\text{ K}$, $P(>1.5\,^\circ\text{C}) = 43.8\%$, $P(>2.0\,^\circ\text{C}) = 4.44\%$).
     - *Stochastic post-cutoff unforced pattern realizations (Ornstein–Uhlenbeck $\sigma_{\text{OU}} = 0.30\text{ W m}^{-2}$)*: Apples-to-apples comparison against `Model 0 + OU` ($1.466\text{ K}$, $43.3\%$, $2.95\%$, which isolates the $+0.022\text{ K}$ / $+5.2\text{ pp}$ Jensen-inequality uplift of $\max_t T(t)$ from zero-mean noise alone) shows that `Model P + OU` still shifts the median and $1.5\,^\circ\text{C}$ risk downward ($1.417\text{ K}$, $-0.049\text{ K}$; $P(>1.5\,^\circ\text{C}) = 35.3\%$, $-8.0\text{ pp}$) while **reversing sign on the $2.0\,^\circ\text{C}$ tail** ($3.26\%$ full prior, $+0.31\text{ pp}$ above `Model 0 + OU`; **$5.52\%$** for pure unforced + OU, $+2.57\text{ pp}$ or $1.87\times$ above `Model 0 + OU` and $3.23\times$ above deterministic `Model 0`).
   - **Analytical crossover criterion**: The shift in peak warming turns positive if and only if the fraction of historical pattern cooling released by peak time $t'_*$ exceeds $\phi_{\text{crit}} \approx 1 - |\delta\lambda_{\text{lt}}|\Delta T_{\text{obs}}/|P_{\text{ref}}|$ ($\approx 0.65$ under process+paleo-anchored ECS vs. $\approx 0.31$ under an unanchored historical-only flat ECS prior).

2. **Relative to the posing study's inflated-$(\gamma, c_l)$ two-layer proxy (Sherwood, Sen Gupta & Schwartz 2022, `Model S22`)**:
   - We prove an **exact algebraic isomorphism** showing that inflating $(\gamma, c_l) \to (\varepsilon\gamma, \varepsilon c_l)$ at $\varepsilon = 1$ yields identical $T(t)$ to Geoffroy et al. (2013b)'s efficacy model—implicitly locking 100% of the pattern effect into the slowest thermal-disequilibrium mode ($\tau_f = c_l/\gamma \approx 113\text{ yr}$), over-damping the 10-yr step response by **$-23.4\%$** ($0.370$ vs. $0.484\text{ K (W m}^{-2})^{-1}$), and overshooting IPCC AR6 observed EEI ($N_{2006\text{--}2018} = 1.177\,[0.86\text{--}1.47]$ vs. $0.79\,[0.52\text{--}1.06]\text{ W m}^{-2}$).
   - Replacing `Model S22`'s inflated ocean with physical CMIP5/6 ocean parameters plus explicit $P(t)$ while preserving the Sherwood et al. (2020) joint posterior $P_{\text{S20}}(S, F_{\text{aer,h}})$ (`Model P-S20`) automatically recovers IPCC AR6 EEI ($N = 0.764\text{ W m}^{-2}$) and $P_{\text{ref}} = -0.436\text{ W m}^{-2}$, and **strictly increases** committed warming across every cutoff year:
     - **2020 cutoff**: $\Delta T_{\text{add}}$ rises from $0.108\text{ K}$ (`S22`) to **$0.144\text{ K}$** (`P-S20` mean-rev), **$0.197\text{ K}$** (unforced $\tau_u=10\text{ yr}$), and **$0.231\text{ K}$** (unforced+OU); $P(>1.5\,^\circ\text{C})$ rises from **$15.1\%$** to **$18.4\%$** (mean-rev) and **$34.1\%$** (unforced+OU); $T_{\text{peak}}(1861\text{--}1880)$ rises from $1.364$ to $1.412$ / $1.509\text{ K}$.
     - **2026 cutoff**: $P(>1.5\,^\circ\text{C})$ rises from **$37.7\%$** (`S22`) to **$47.0\%$** (`P-S20` mean-rev) and **$64.7\%$** (`P-S20` unforced+OU); $P(>2.0\,^\circ\text{C})$ shifts from $3.37\%$ to $2.58\%$ (det) / **$6.29\%$** (OU).
     - **2030 cutoff**: $P(>1.5\,^\circ\text{C})$ rises from **$58.7\%$** to **$68.5\%$** / **$82.2\%$**; $P(>2.0\,^\circ\text{C})$ shifts from $5.69\%$ to $5.36\%$ / **$11.71\%$**.
     - **2040 cutoff**: $P(>1.5\,^\circ\text{C})$ rises from **$92.1\%$** to **$96.0\%$** / **$98.6\%$**; $P(>2.0\,^\circ\text{C})$ rises from **$17.15\%$** to **$20.88\%$** / **$34.07\%$**.

3. **Variance decomposition (`Model P` COM20)**: Deterministic $\text{SD}(T_{\text{peak}}) = 0.206\text{ K}$ is governed primarily by correlated $(S, F_{\text{aer,h}})$ ($\eta^2 = 52.2\%, 45.4\%$; for $\Delta T_{\text{add}}$, $F_{\text{aer,h}}$ alone explains $75.3\%$), ocean mixing $\gamma$ ($15.3\%$), and historical pattern magnitude $P_{\text{ref}}$ ($4.0\%$). Uncertainty in pattern-evolution parameters $(f_{\text{forced}}, f_{\text{aer}}, \tau_u, \tau_f)$ contributes $2.7\%$ incremental deterministic variance (yet drives a **$0.148\text{ K}$ / $26.3\text{ pp}$ conditional median spread** between slow forced F1 and fast unforced $\tau_u=5\text{ yr}$), while stochastic future unforced pattern realizations ($\sigma_{\text{OU}} = 0.30\text{ W m}^{-2}$) inflate $\text{Var}(T_{\text{peak}})$ by **$+34.8\%$** ($\text{SD}: 0.206 \to 0.240\text{ K}$).

---

## Claim

**partial result** — We establish an analytical stability, isomorphism, and timescale-crossover theory and deliver a complete, observationally constrained Bayesian quantification of how an explicit temporary historical SST pattern effect shifts post-cutoff peak warming and Paris exceedance probabilities across $(f_{\text{forced}}, \tau_u, \tau_f, \tau_{fa}, \sigma_{\text{OU}})$, SST datasets, prior choices, and cutoff years (2020–2040), reproduced by a self-contained numerical verification script (`verify.py`).

This is classified as a **partial result** rather than a full solution of the physical climate problem because the forward model is a globally aggregated three-state energy-balance model coupled to Sherwood et al. (2022)'s four ZECMIP-spanning carbon-cycle trajectories, rather than a large ensemble of coupled atmosphere–ocean general circulation models (AOGCMs) that resolve Pacific trade-wind/thermocline dynamics, interactive cloud–SST feedbacks, spatial aerosol efficacy, state-dependent feedbacks, carbon-cycle–climate feedbacks (e.g., permafrost/biome tipping), or potential co-variation between ocean heat uptake efficiency $\kappa$ and radiative feedback $\lambda$ (Andrews et al. 2022 Sec. 4.2; Newsom et al. 2020). All analytical identities (isomorphism, energy conservation, positive-real stability) are proved rigorously; all numerical shifts and probabilities are conditional on the documented published priors, forcing histories, and linear-relaxation / stationary-OU pattern-evolution parameterizations.

---

## Which open part

This work directly addresses the open question posed in **Sherwood, Sen Gupta & Schwartz (2022)** (*Environ. Res. Lett.* **17**, 064022, Sec. 1–2) and formulated in **PC-008683**:

- **What was previously settled**:
  - **Zhou et al. (2021)** (*Nat. Clim. Change* **11**, 132–136) introduced an explicit pattern-effect term $P$ into the global energy budget ($N = F - \lambda_{\text{lt}}\Delta T + P$) and showed that equilibrium committed warming under *constant present-day forcing* rises from $1.31\text{ K}$ to $2.31\text{ K}$ (AMIP-piForcing) or $1.69\text{ K}$ (HadISST), and centennial warming under *constant long-lived forcing* rises from $1.32\text{ K}$ to $1.75\text{ K}$ ($1.62\text{ K}$ HadISST). They did not simulate an abrupt all-emissions cutoff (CO$_2$, CH$_4$, N$_2$O drawdown), dynamical pattern relaxation timescales $\tau$, the forced vs. unforced split $f_{\text{forced}}$, joint Bayesian aerosol–pattern conditioning under process+paleo constraints, or Paris peak-exceedance probabilities.
  - **Sherwood et al. (2022)** (*ERL* **17**, 064022) and **Dvorak et al. (2022)** (*Nat. Clim. Change* **12**, 547–552) computed probabilistic peak committed warming after abrupt cessation of all anthropogenic emissions, but used two-layer EBMs without an explicit historical pattern-effect state variable—Sherwood et al. (2022) mimicking the pattern effect only by inflating $(\gamma, c_l)$ beyond CMIP ranges, and Dvorak et al. (2022) explicitly noting that their two-layer efficacy $\varepsilon$ acts on multi-century timescales and omits future destabilizing SST pattern evolution.
  - **Andrews et al. (2022)** (*JGR: Atmospheres* **127**, e2022JD036675) and **Armour et al. (2024)** (*PNAS* **121**, e2312093121) quantified the historical pattern effect magnitude ($\Delta\lambda = 0.48\text{--}0.70\text{ W m}^{-2}\text{ K}^{-1}$), post-1980 emergence, and post-2014 waning, but did not analyze the all-emissions-cutoff scenario.
- **What remained open and is addressed here**: Quantifying, within an observationally constrained Bayesian emissions-commitment model that preserves physical ocean heat uptake ($N_{\text{obs}}$) and historical warming ($\Delta T_{\text{obs}}$), how explicit evolution of the temporary SST pattern effect—decomposed across uncertain forced fraction $f_{\text{forced}} \in [0,1]$, forced mechanism (slow GHG-thermostat vs. fast aerosol-driven), relaxation timescales ($\tau_u, \tau_f, \tau_{fa}$), and stochastic unforced future variability—shifts $T_{\text{peak}}$, $\Delta T_{\text{add}}$, $T_{2100}$, $P(>1.5\,^\circ\text{C})$, and $P(>2.0\,^\circ\text{C})$, while resolving the trade-off against uncertain present-day aerosol forcing and diagnosing the biases of the posing study's inflated-$(\gamma, c_l)$ proxy.

---

## Derivation

### 1. Diagnosis and Exact Algebraic Isomorphism of Sherwood et al. (2022)'s Proxy

Sherwood et al. (2022, Appendix Eqs. A.1–A.2) integrate a two-layer ocean EBM with upper-ocean temperature $T_u$, deep-ocean temperature $T_l$, and global-mean surface temperature $T = 1.11\,T_u$:
$$c_u \frac{dT_u}{dt} = F(t) - \lambda T_u - \gamma(T_u - T_l), \qquad c_l \frac{dT_l}{dt} = \gamma(T_u - T_l), \tag{1}$$
with $S = 1.11 F_{2\times}/\lambda$ ($F_{2\times} = 5.35\ln 2 = 3.7083\text{ W m}^{-2}$). Because Eq. (1) has a single constant feedback $\lambda$, Sherwood et al. (2022) expanded the uniform ocean priors to $\gamma \in [0.02, 2.32]\text{ W m}^{-2}\text{ K}^{-1}$ and $c_l \in [26, 290]\text{ W yr m}^{-2}\text{ K}^{-1}$, citing Geoffroy et al. (2013b)'s efficacy model:
$$c_u \frac{dT_u}{dt} = F(t) - \lambda T_u - \varepsilon \gamma_0 (T_u - T_l), \qquad c_{l,0} \frac{dT_l}{dt} = \gamma_0 (T_u - T_l). \tag{2}$$

**Proposition 1 (Exact algebraic isomorphism and EEI bias).** *Setting $(\tilde{\gamma}, \tilde{c}_l) = (\varepsilon\gamma_0, \varepsilon c_{l,0})$ in Eq. (1) produces the exact same surface-temperature trajectory $T_u(t)$ and deep-ocean temperature $T_l(t)$ for any forcing history $F(t)$ as Eq. (2), while multiplying diagnosed planetary heat uptake $N(t) = c_u \dot{T}_u + \tilde{c}_l \dot{T}_l$ by $\varepsilon$ in the deep-ocean term:*
$$N_{\text{S22}}(t) = c_u\dot{T}_u + \varepsilon c_{l,0}\dot{T}_l = N_{\text{phys}}(t) + (\varepsilon - 1)\gamma_0(T_u - T_l). \tag{3}$$
*Proof.* Substituting $\tilde{\gamma} = \varepsilon\gamma_0$ and $\tilde{c}_l = \varepsilon c_{l,0}$ into Eq. (1) leaves the first equation identical to Eq. (2) and cancels $\varepsilon$ from both sides of the second equation ($\varepsilon c_{l,0}\dot{T}_l = \varepsilon\gamma_0(T_u - T_l) \iff c_{l,0}\dot{T}_l = \gamma_0(T_u - T_l)$). Hence $(T_u(t), T_l(t))$ are identically preserved, whereas total heat storage becomes $c_u\dot{T}_u + \varepsilon c_{l,0}\dot{T}_l = c_u\dot{T}_u + c_{l,0}\dot{T}_l + (\varepsilon - 1)\gamma_0(T_u - T_l)$. $\square$

Three consequences follow immediately and are verified numerically in `verify.py`:
1. **EEI overshoot**: Reproducing Sherwood et al. (2022)'s rejection-sampling ensemble from their published `ECS_RF_joint_distribution.txt` and Table 1 priors gives posterior medians $\gamma = 1.454\text{ W m}^{-2}\text{ K}^{-1}$ (vs. CMIP5/6 physical mean $0.67\text{ W m}^{-2}\text{ K}^{-1}$, $\varepsilon \approx 2.17$) and $c_l = 164.7\text{ W yr m}^{-2}\text{ K}^{-1}$, producing a 2006–2018 planetary energy imbalance of $N_{2006\text{--}2018} = 1.177\text{ W m}^{-2}$ (17–83%: $0.86\text{--}1.47\text{ W m}^{-2}$), exceeding IPCC AR6 observed EEI ($0.79\,[0.52\text{--}1.06]\text{ W m}^{-2}$, Forster et al. 2021) by $+0.39\text{ W m}^{-2}$ because radiative pattern-effect cooling to space is misrouted into deep-ocean heat storage.
2. **Implicit forced-mode lock-in**: Eq. (2) corresponds to setting $P(t) = -(\varepsilon - 1)\gamma_0(T_u - T_l)$, i.e., forcing 100% of the pattern effect into a slow thermal-disequilibrium mode with relaxation time $\tau_f = c_{l,0}/\gamma_0 \approx 113\text{--}165\text{ yr}$ and zero unforced or fast aerosol-driven component.
3. **Short-term over-damping of aerosol unmasking**: At $\lambda = 1.20\text{ W m}^{-2}\text{ K}^{-1}$ and $C_u = 8.2\text{ W yr m}^{-2}\text{ K}^{-1}$, inflating $\gamma$ from $0.67$ to $1.45\text{ W m}^{-2}\text{ K}^{-1}$ reduces the 10-yr step response to abrupt aerosol removal from $0.484$ to $0.370\text{ K (W m}^{-2})^{-1}$ (**$-23.4\%$**), artificially suppressing post-cutoff peak warming whenever the real pattern effect is wholly or partly unforced or aerosol-driven.

### 2. Three-State Explicit Pattern-Effect Energy-Balance Model

To represent both physical ocean heat uptake and all proposed mechanisms of the historical SST pattern effect (Andrews et al. 2022 Sec. 5.3; Zhou et al. 2021 Eq. 4; Heede & Fedorov 2021; Armour et al. 2024), we formulate a three-state energy-balance model in global-mean surface temperature $T(t)$ (matching Geoffroy et al. 2013a,b and Dvorak et al. 2022, with $\lambda_{\text{lt}} = F_{2\times}/S$):
$$C_u \frac{dT}{dt} = F(t) - \lambda_{\text{lt}} T - \gamma(T - T_d) + P_u(t) + P_{f,1}(t) + P_{f,2}(t), \tag{4}$$
$$C_d \frac{dT_d}{dt} = \gamma(T - T_d), \tag{5}$$
$$\tau_f \frac{dT_p}{dt} = T - T_p, \qquad P_{f,1}(t) = -\alpha_f\big(T(t) - T_p(t)\big), \tag{6}$$
$$\tau_{fa} \frac{dP_{f,2}}{dt} = \beta_a F_{\text{aer}}(t) - P_{f,2}(t), \tag{7}$$
where $F(t) = F_{\text{non-aer}}(t) + F_{\text{aer}}(t)$ is the Sherwood et al. (2022) annual forcing suite (CO$_2$ across all 4 ZECMIP-spanning carbon-cycle parameterizations, nonlinear OH-feedback CH$_4$, exponential $\tau=109\text{ yr}$ N$_2$O, RCP8.5 halogens, O$_3$, volcanic, solar, and scaled anthropogenic aerosols) and $P(t) = P_u(t) + P_{f,1}(t) + P_{f,2}(t)$ decomposes the total historical pattern effect into three distinct physical mechanisms with total 2006–2018 minus 1861–1880 reference anomaly $P_{\text{ref}}$:
1. **Unforced multidecadal variability $P_u(t)$** (share $1 - f_{\text{forced}}$): Emerges smoothly over 1980–2006 via a raised-cosine ramp consistent with Andrews et al. (2022, Sec. 3.2) showing weak pre-1980 ($\Delta\lambda_{1871\text{--}1980} = 0.19\text{ W m}^{-2}\text{ K}^{-1}$) and strong post-1980 ($\Delta\lambda_{1981\text{--}2010} = 1.38\text{ W m}^{-2}\text{ K}^{-1}$) pattern effects (plus a sensitivity test with 25% post-2014 waning from Andrews et al. 2022 Table 4). After cutoff $t_c$, $P_u(t)$ evolves either via deterministic mean reversion,
   $$P_u(t) = P_u(t_c)\,e^{-(t - t_c)/\tau_u} \qquad (t \ge t_c), \tag{8a}$$
   or via an annual discrete-time stationary Ornstein–Uhlenbeck (AR(1)) process initialized at $P_u(t_c)$,
   $$P_u(t_{k+1}) = e^{-1/\tau_u} P_u(t_k) + \sigma_{\text{OU}}\sqrt{1 - e^{-2/\tau_u}}\,\eta_k, \qquad \eta_k \sim \mathcal{N}(0,1), \tag{8b}$$
   with stationary standard deviation $\sigma_{\text{OU}} \in \{0.20, 0.30\}\text{ W m}^{-2}$ motivated by decadal unforced TOA radiative variability in CERES/piControl and AMIP-piForcing (Dessler et al. 2018 Figs. 3, 6; Zhou et al. 2021 Fig. 1a, Table 1).
2. **Forced GHG-thermostat / ocean-disequilibrium mode $P_{f,1}(t)$** (share $f_{\text{forced}}(1 - f_{\text{aer}})$): Represents delayed warming in the eastern equatorial Pacific and Southern Ocean driven by cold upwelling (Clement et al. 1996; Proistosescu & Huybers 2017; Heede & Fedorov 2021; Armour et al. 2024), proportional to the disequilibrium $T - T_p$ with relaxation timescale $\tau_f \in [25, 200]\text{ yr}$. For each ensemble member, $\alpha_f$ is calibrated over 1850–2019 (2 fixed-point iterations, residual $< 1.3 \times 10^{-4}\text{ W m}^{-2}$) so that $\Delta P_{f,1,2006\text{--}2018} = f_{\text{forced}}(1 - f_{\text{aer}}) P_{\text{ref}}$.
3. **Forced aerosol-driven Pacific pattern mode $P_{f,2}(t)$** (share $f_{\text{forced}} f_{\text{aer}}$): Represents Pacific trade-wind acceleration driven by interhemispheric/regional aerosol cooling (Takahashi & Watanabe 2016; Heede & Fedorov 2021; Andrews et al. 2022 Sec. 5.3), relaxing on an upper-ocean adjustment timescale $\tau_{fa} \in [5, 25]\text{ yr}$ once $F_{\text{aer}}(t)$ drops to zero at $t_c$.

**Proposition 2 (Exact energy conservation and unconditional positive-real stability).** *Summing Eqs. (4) and (5) gives the exact global energy budget of Zhou et al. (2021, Eq. 4):*
$$N(t) \equiv C_u \frac{dT}{dt} + C_d \frac{dT_d}{dt} = F(t) - \lambda_{\text{lt}} T(t) + P(t), \tag{9}$$
*and the Laplace-domain thermal impedance linking exogenous forcing $\tilde{F}_{\text{ex}}(s) = \tilde{F}(s) + \tilde{P}_u(s) + \tilde{P}_{f,2}(s)$ to $\tilde{T}(s)$ is*
$$Z(s) = \frac{\tilde{F}_{\text{ex}}(s)}{\tilde{T}(s)} = C_u s + \lambda_{\text{lt}} + \frac{\gamma C_d s}{C_d s + \gamma} + \frac{\alpha_f \tau_f s}{\tau_f s + 1}. \tag{10}$$
*For all $C_u, C_d, \lambda_{\text{lt}}, \gamma, \tau_f > 0$ and $\alpha_f \ge 0$, $\text{Re}\,Z(s) \ge \lambda_{\text{lt}} > 0$ throughout the closed right half-plane $\text{Re}\,s \ge 0$; hence $Z(s)$ is strictly positive-real and all poles of $Z(s)^{-1}$ lie strictly in $\text{Re}\,s < 0$ (unconditional asymptotic stability).*

*Proof.* Write $s = \sigma + i\omega$ with $\sigma \ge 0$. For any $a, b > 0$, $\text{Re}\!\left(\frac{ab s}{b s + a}\right) = \frac{ab\,[a\sigma + b(\sigma^2+\omega^2)]}{(a + b\sigma)^2 + (b\omega)^2} \ge 0$. Applying this to both fractional terms in Eq. (10) yields $\text{Re}\,Z(s) \ge C_u\sigma + \lambda_{\text{lt}} \ge \lambda_{\text{lt}} > 0$ for all $\text{Re}\,s \ge 0$, so $Z(s)$ has no zeros in $\text{Re}\,s \ge 0$. $\square$

Equation (10) immediately exposes the **fundamental structural asymmetry** between mechanisms: $P_u(t)$ and $P_{f,2}(t)$ enter purely as additive post-cutoff forcing terms in $\tilde{F}_{\text{ex}}(s)$, whereas $P_{f,1}(t)$ enters the **denominator impedance $Z(s)$** via $\frac{\alpha_f \tau_f s}{\tau_f s + 1}$, raising the high-frequency damping from $\lambda_{\text{lt}} + \gamma$ to $\lambda_{\text{lt}} + \gamma + \alpha_f$ during the immediate post-cutoff aerosol-unmasking spike ($|s| \gg \tau_f^{-1}$) before relaxing toward $\lambda_{\text{lt}}$ only on timescale $\tau_f$.

### 3. Bayesian Inference, Aerosol–Pattern Trade-Off, and the Analytical Sign-Flip Criterion

Over the historical reference window (2006–2018 minus 1861–1880), the exact energy balance Eq. (9) rearranges to
$$(-F_{\text{aer,h}}) + (-P_{\text{ref}}) = F_{\text{non-aer,h}} - \lambda_{\text{lt}}\Delta T_{\text{obs}} - N_{\text{obs}}. \tag{11}$$
Because $F_{\text{non-aer,h}}$, $\Delta T_{\text{obs}} = 1.03 \pm 0.10\text{ K}$, and $N_{\text{obs}} = 0.79 \pm 0.16\text{ W m}^{-2}$ are fixed by observations, introducing a negative pattern effect $P_{\text{ref}} < 0$ relative to a constant-feedback model (`Model 0`, $P \equiv 0$, feedback $\lambda_0$, aerosol forcing $F_{\text{aer},0}$) must be absorbed jointly by a **weaker inferred aerosol cooling** ($\delta(-F_{\text{aer,h}}) < 0$) and a **smaller inferred long-term feedback** ($\delta\lambda_{\text{lt}} = \lambda_0 - \lambda_{\text{lt}} > 0$, i.e., higher ECS):
$$\delta(-F_{\text{aer,h}}) = -|P_{\text{ref}}| + \delta\lambda_{\text{lt}}\,\Delta T_{\text{obs}}. \tag{12}$$

After emissions cease at $t_c$, aerosol forcing vanishes at $t' = 0$ (releasing $-F_{\text{aer,h}}$ immediately), while only a fraction $\phi_{\text{rel}}(t'_*) \in [0,1]$ of the pattern-effect cooling $|P_{\text{ref}}|$ has relaxed by peak time $t'_* \approx 6\text{--}11\text{ yr}$ (for exponential unforced decay, $\phi_{\text{rel}}(t'_*) \approx 1 - e^{-t'_*/\tau_u}$). Combining Eq. (12) with the released pattern forcing $+\phi_{\text{rel}}(t'_*)|P_{\text{ref}}|$ gives the net change in effective post-cutoff forcing at $t'_*$ (neglecting the small additional $Z(s)$ damping when $P_{f,1} = 0$):
$$\delta F_{\text{eff}}(t'_*) \approx \delta\lambda_{\text{lt}}\,\Delta T_{\text{obs}} - |P_{\text{ref}}|\big(1 - \phi_{\text{rel}}(t'_*)\big). \tag{13}$$
Therefore, for exogenous relaxation ($P_u$ or $P_{f,2}$), peak warming shifts **upward** relative to `Model 0` if and only if
$$\phi_{\text{rel}}(t'_*) > \phi_{\text{crit}} \equiv 1 - \frac{\delta\lambda_{\text{lt}}\,\Delta T_{\text{obs}}}{|P_{\text{ref}}|}. \tag{14}$$
This explains both the counter-intuitive negative shift under multi-evidence priors and its reconciliation with Zhou et al. (2021):
- **Under IPCC AR6 / Sherwood et al. (2020) process+paleo priors** ($\lambda_{\text{lt}} \sim \mathcal{N}(1.20, 0.35^2)\text{ W m}^{-2}\text{ K}^{-1}$, Forster et al. 2021 / Andrews et al. 2022; $F_{\text{aer,h}} \sim \mathcal{N}(-1.05, 0.40^2)\text{ W m}^{-2}$, Bellouin et al. 2020), process and paleoclimate evidence strongly anchor $\lambda_{\text{lt}}$, so only $\sim 35\%$ of $|P_{\text{ref}}|$ goes into lowering $\lambda_{\text{lt}}$ ($S: 2.94 \to 3.31\text{ K}$) while $\sim 65\%$ goes into weakening aerosol cooling ($F_{\text{aer,h}}: -1.04 \to -0.83\text{ W m}^{-2}$). Thus $\phi_{\text{crit}} \approx 0.65$: unless the pattern relaxes faster than $\tau_u \lesssim 7\text{ yr}$ (so $1 - e^{-t'_*/\tau_u} > 0.65$ before methane drawdown pulls temperature down), **mean-reverting peak warming decreases**, even as late-century temperature $T_{2100}$ (where $\phi_{\text{rel}} \to 1 > \phi_{\text{crit}}$) **increases**.
- **Under a historical-only flat ECS prior** (no process/paleo anchoring, as in Zhou et al. 2021), $\lambda_{\text{lt}}$ absorbs a much larger share ($S: 3.41 \to 4.53\text{ K}$), dropping $\phi_{\text{crit}}$ to $0.31$ so that unforced relaxation shifts $T_{\text{peak}}$ **positively** across $\tau_u \le 40\text{ yr}$—and when forcing is held constant rather than cut off, $T_{\text{eq}}$ surges from $2.06\text{ K}$ to $2.94\text{ K}$ ($+0.88\text{ K}$), smoothly bridging to Zhou et al. (2021).
- **Relative to Sherwood et al. (2022)'s `Model S22`**, the S20 joint posterior $P_{\text{S20}}(S, F_{\text{aer,h}})$ *already* incorporates the weakened aerosol forcing (median $-0.70\text{ W m}^{-2}$) and higher ECS ($3.09\text{ K}$). Thus there is no further aerosol-weakening offset when moving from `Model S22` to our surgical replacement `Model P-S20`: removing `S22`'s $-23.4\%$ artificial step-response over-damping and allowing explicit post-cutoff pattern relaxation **unambiguously increases** $\Delta T_{\text{add}}$ and $P(>1.5\,^\circ\text{C})$.

### 4. Published Parameter Priors and Bayesian Likelihood

Every prior and observational constraint in our main Bayesian ensemble (`Model 0` vs. `Model P`, $M = 30{,}000$ importance-weighted samples, effective sample size $\text{ESS} = 10{,}946$ and $7{,}166$) is taken directly from opened published assessments:
- Long-term radiative feedback: $\lambda_{\text{lt}} \sim \mathcal{N}(1.20, 0.35^2)\text{ W m}^{-2}\text{ K}^{-1}$ truncated to $[0.45, 3.0]$ (IPCC AR6 Ch. 7 / Forster et al. 2021 process+paleo $-1.16 \pm 0.65$ [5–95%, $\sigma = 0.39$]; Sherwood et al. 2020).
- Historical aerosol ERF (2006–2018 minus 1861–1880): $F_{\text{aer,h}} \sim \mathcal{N}(-1.05, 0.40^2)\text{ W m}^{-2}$ truncated to $[-2.5, 0.2]$ (Bellouin et al. 2020; IPCC AR6 $-1.1\,[-1.7, -0.4]$ [66%]).
- Physical two-layer ocean parameters: $C_u \sim \mathcal{N}(8.2, 1.4^2)\text{ W yr m}^{-2}\text{ K}^{-1}$, $C_d \sim \mathcal{N}(110, 45^2)\text{ W yr m}^{-2}\text{ K}^{-1}$, $\gamma \sim \mathcal{N}(0.67, 0.18^2)\text{ W m}^{-2}\text{ K}^{-1}$ (Geoffroy et al. 2013a CMIP5 calibration; Dvorak et al. 2022 Methods).
- Historical pattern effect: $\Delta\lambda \sim \mathcal{N}(0.50, 0.30^2)\text{ W m}^{-2}\text{ K}^{-1}$ (Sherwood et al. 2020 & IPCC AR6 Ch. 7: $0.5 \pm 0.5$ [5–95%]), mapping to $P_{\text{ref}} = -\Delta\lambda \times 1.03\text{ W m}^{-2}$; tested against Zhou et al. (2021) HadISST ($-0.33 \pm 0.15\text{ W m}^{-2}$), Zhou et al. (2021) AMIP-piForcing ($-0.63 \pm 0.27\text{ W m}^{-2}$), and Andrews et al. (2022) AMIP-II ($\Delta\lambda = 0.70 \pm 0.29\text{ W m}^{-2}\text{ K}^{-1}$).
- Pattern-evolution priors: $f_{\text{forced}} \sim U[0,1]$ (deep structural uncertainty, Andrews et al. 2022 Sec. 5.3), aerosol share of forced component $f_{\text{aer}} \sim U[0, 0.5]$, log-uniform relaxation times $\tau_u \in [5, 40]\text{ yr}$, $\tau_f \in [25, 200]\text{ yr}$, $\tau_{fa} \in [5, 25]\text{ yr}$.
- Joint Gaussian likelihood on observations (2006–2018 vs. 1861–1880): $\Delta T_{\text{obs}} = 1.03 \pm 0.10\text{ K}$ (IPCC AR6 / Sherwood et al. 2022 likely range $0.89\text{--}1.17\text{ K}$) and $N_{\text{obs}} = 0.79 \pm 0.16\text{ W m}^{-2}$ (IPCC AR6 Ch. 7 very likely $0.52\text{--}1.06\text{ W m}^{-2}$).
- Delayed 2026 cutoff (`COM26`): constructed from Sherwood et al. (2022)'s constant-2020-emissions pathway through 2025, followed by Sherwood Appendix Eqs. (A.11)–(A.16) for nonlinear CH$_4$ decay ($\tau_{\text{CH}_4,0} = 7.8865\text{ yr}, \alpha = -0.1538$), exponential N$_2$O decay ($\tau = 109\text{ yr}$), blended post-cutoff CO$_2$ drawdown between COM20 and COM30, and instantaneous zeroing of O$_3$ and aerosol forcings at 2026.
- Surgical replacement (`Model P-S20`): to avoid double-counting historical observations already embedded in $P_{\text{S20}}(S, F_{\text{aer,h}})$, for each of $M_{\text{PS}} = 25{,}000$ draws from $P_{\text{S20}}$ and physical ocean parameters, a two-step secant solve determines $P_{\text{ref}}$ so that the run matches a target historical warming $\Delta T_{\text{target}} \sim \mathcal{N}(1.03, 0.085^2)$ truncated to $[0.89, 1.17]\text{ K}$, preserving $P_{\text{S20}}(S, F_{\text{aer,h}})$ without re-weighting.

### 5. Quantitative Results Tables (Reproduced by `verify.py`)

#### Table 1: Main COM20 Bayesian Comparison (`Model 0` vs. `Model P`) and Apples-to-Apples Stochastic OU Decomposition ($M = 30{,}000$)

| Configuration (COM20) | ESS | $T_{\text{peak}}$ rel. 1850 (K) | $T_{\text{peak}}$ rel. 1861–80 (K) | $\Delta T_{\text{add}}$ (K) | $P(>1.5\,^\circ\text{C})$ | $P(>2.0\,^\circ\text{C})$ | $T_{2100}$ (K) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Model 0` (det, $P\equiv 0$) | 10,946 | $1.444 \pm 0.002$ | $1.546$ | $0.276$ | $38.1 \pm 0.4\%$ | $1.71 \pm 0.17\%$ | $0.968$ |
| `Model P` (det, full prior) | 7,166 | $1.372 \pm 0.002$ | $1.466$ | $0.214$ | $26.9 \pm 0.3\%$ | $1.42 \pm 0.30\%$ | $1.021$ |
| `Model 0 + OU` ($\sigma_{\text{OU}}=0.20$) | 10,946 | $1.452 \pm 0.001$ | $1.555$ | $0.285$ | $40.3 \pm 0.1\%$ | $2.14 \pm 0.21\%$ | $0.970$ |
| `Model P + OU` ($\sigma_{\text{OU}}=0.20$) | 7,166 | $1.390 \pm 0.001$ | $1.485$ | $0.234$ | $30.5 \pm 0.3\%$ | $2.05 \pm 0.37\%$ | $1.026$ |
| `Model P unf + OU` ($\sigma_{\text{OU}}=0.20$) | 7,127 | $1.435 \pm 0.001$ | $1.536$ | $0.273$ | $38.5 \pm 0.2\%$ | $3.76 \pm 0.41\%$ | $1.053$ |
| `Model 0 + OU` ($\sigma_{\text{OU}}=0.30$) | 10,946 | $1.466 \pm 0.000$ | $1.570$ | $0.299$ | $43.3 \pm 0.0\%$ | $2.95 \pm 0.16\%$ | $0.970$ |
| `Model P + OU` ($\sigma_{\text{OU}}=0.30$) | 7,166 | $1.417 \pm 0.001$ | $1.512$ | $0.261$ | $35.3 \pm 0.3\%$ | $3.26 \pm 0.17\%$ | $1.025$ |
| `Model P unf + OU` ($\sigma_{\text{OU}}=0.30$) | 7,127 | $1.465 \pm 0.002$ | $1.567$ | $0.305$ | $43.8 \pm 0.2\%$ | $5.52 \pm 0.45\%$ | $1.051$ |

*Posterior parameter shifts (`Model 0` $\to$ `Model P`)*: $S$: $2.94\,[2.15\text{--}4.57] \to 3.31\,[2.31\text{--}5.92]\text{ K}$ (5–95%); $F_{\text{aer,h}}$: $-1.04\,[-1.28, -0.79] \to -0.83\,[-1.11, -0.56]\text{ W m}^{-2}$ (17–83%); $P_{\text{ref}} = -0.399\,[-0.67, -0.14]\text{ W m}^{-2}$; $N_{0618}$: $0.798 \to 0.766\text{ W m}^{-2}$; $\text{corr}(S, F_{\text{aer,h}})$ weakens from $-0.722$ to $-0.446$ as $\text{corr}(P_{\text{ref}}, F_{\text{aer,h}}) = -0.484$ opens the aerosol–pattern trade-off. Uncertainties on medians and exceedance probabilities are split-half Monte Carlo standard errors.

#### Table 2: Conditional Mechanistic Regime Sweep at COM20 (Shifts Relative to Deterministic `Model 0`)

| Pattern-Evolution Regime (COM20) | $T_{\text{peak}}$ (K) | $\Delta T_{\text{peak}}$ (K) | $\Delta T_{\text{add}}$ (K) | $P(>1.5\,^\circ\text{C})$ ($\Delta$pp) | $P(>2.0\,^\circ\text{C})$ ($\Delta$pp) | $T_{2100}$ ($\Delta$K) |
|---|---:|---:|---:|---:|---:|---:|
| Pure unforced ($\tau_u = 5\text{ yr}$) | 1.466 | $+0.022$ | 0.312 | 43.8% ($+5.8$) | 4.44% ($+2.73$) | 1.057 ($+0.089$) |
| Pure unforced ($\tau_u = 10\text{ yr}$) | 1.424 | $-0.020$ | 0.269 | 36.3% ($-1.7$) | 3.16% ($+1.44$) | 1.056 ($+0.088$) |
| Pure unforced ($\tau_u = 20\text{ yr}$) | 1.390 | $-0.053$ | 0.233 | 30.6% ($-7.5$) | 2.09% ($+0.37$) | 1.047 ($+0.078$) |
| Pure unforced ($\tau_u = 40\text{ yr}$) | 1.375 | $-0.069$ | 0.215 | 27.5% ($-10.5$) | 1.46% ($-0.25$) | 1.009 ($+0.041$) |
| Pure unforced + OU ($\tau_u=15\text{ yr}, \sigma_{\text{OU}}=0.30$) | 1.459 | $+0.015$ | 0.303 | 42.9% ($+4.8$) | 5.17% ($+3.45$) | 1.061 ($+0.093$) |
| 50/50 split ($\tau_u=15\text{ yr}$ / F1 $\tau_f=60\text{ yr}$) | 1.357 | $-0.087$ | 0.200 | 24.1% ($-14.0$) | 0.93% ($-0.78$) | 1.024 ($+0.056$) |
| Pure forced F1 GHG ($\tau_f = 30\text{ yr}$) | 1.335 | $-0.109$ | 0.172 | 20.2% ($-17.8$) | 0.76% ($-0.96$) | 1.050 ($+0.082$) |
| Pure forced F1 GHG ($\tau_f = 60\text{ yr}$) | 1.325 | $-0.119$ | 0.168 | 18.5% ($-19.6$) | 0.54% ($-1.17$) | 0.999 ($+0.031$) |
| Pure forced F1 GHG ($\tau_f = 150\text{ yr}$) | 1.318 | $-0.126$ | 0.166 | 17.5% ($-20.6$) | 0.48% ($-1.24$) | 0.927 ($-0.041$) |
| Pure forced F2 aerosol ($\tau_{fa} = 10\text{ yr}$) | 1.411 | $-0.033$ | 0.261 | 34.6% ($-3.4$) | 2.81% ($+1.09$) | 1.037 ($+0.069$) |
| Full prior mixture (mean-rev) | 1.372 | $-0.072$ | 0.214 | 26.9% ($-11.2$) | 1.42% ($-0.29$) | 1.021 ($+0.053$) |

#### Table 3: Multi-Cutoff Projections Across 2020, 2026, 2030, and 2040 (`Model S22`, Surgical `P-S20`, `Model 0`, `Model P`)

| Cutoff | Model | $T_{\text{peak}}(1850)$ (K) | $T_{\text{peak}}(1861\text{--}80)$ (K) | $\Delta T_{\text{add}}$ (K) | $P(>1.5\,^\circ\text{C})$ | $P(>2.0\,^\circ\text{C})$ | $T_{2100}$ (K) |
|---:|---|---:|---:|---:|---:|---:|---:|
| **2020** | `S22` (inflated $\gamma, c_l$) | 1.298 | 1.364 | 0.108 | 15.1% | 1.47% | 0.947 |
| | `P-S20` (full mean-rev) | 1.329 | 1.412 | 0.144 | 18.4% | 0.67% | 0.978 |
| | `P-S20` (unforced+OU) | 1.416 | 1.509 | 0.231 | 34.1% | 1.87% | 1.007 |
| | `Model 0` ($P\equiv 0$) | 1.444 | 1.546 | 0.276 | 38.1% | 1.71% | 0.968 |
| | `Model P` (full mean-rev) | 1.372 | 1.466 | 0.214 | 26.9% | 1.42% | 1.021 |
| | `Model P` (full+OU 0.30) | 1.417 | 1.512 | 0.261 | 35.3% | 3.26% | 1.025 |
| | `Model P` (unforced+OU) | 1.465 | 1.567 | 0.305 | 43.8% | 5.52% | 1.051 |
| **2026** | `S22` (inflated $\gamma, c_l$) | 1.446 | 1.512 | 0.098 | 37.7% | 3.37% | 1.095 |
| | `P-S20` (full mean-rev) | 1.487 | 1.571 | 0.127 | 47.0% | 2.58% | 1.135 |
| | `P-S20` (unforced+OU) | 1.575 | 1.669 | 0.205 | 64.7% | 6.29% | 1.172 |
| | `Model 0` ($P\equiv 0$) | 1.605 | 1.708 | 0.257 | 70.9% | 6.22% | 1.129 |
| | `Model P` (full mean-rev) | 1.536 | 1.631 | 0.196 | 57.4% | 4.92% | 1.185 |
| | `Model P` (full+OU 0.30) | 1.576 | 1.671 | 0.236 | 63.3% | 8.21% | 1.192 |
| | `Model P` (unforced+OU) | 1.629 | 1.731 | 0.275 | 70.7% | 12.71% | 1.224 |
| **2030** | `S22` (inflated $\gamma, c_l$) | 1.536 | 1.603 | 0.093 | 58.7% | 5.69% | 1.188 |
| | `P-S20` (full mean-rev) | 1.582 | 1.666 | 0.119 | 68.5% | 5.36% | 1.233 |
| | `P-S20` (unforced+OU) | 1.669 | 1.762 | 0.188 | 82.2% | 11.71% | 1.272 |
| | `Model 0` ($P\equiv 0$) | 1.702 | 1.805 | 0.246 | 85.2% | 12.98% | 1.228 |
| | `Model P` (full mean-rev) | 1.636 | 1.731 | 0.187 | 75.4% | 9.71% | 1.287 |
| | `Model P` (full+OU 0.30) | 1.671 | 1.766 | 0.223 | 78.7% | 14.14% | 1.289 |
| | `Model P` (unforced+OU) | 1.727 | 1.831 | 0.259 | 84.7% | 20.07% | 1.327 |
| **2040** | `S22` (inflated $\gamma, c_l$) | 1.741 | 1.808 | 0.083 | 92.1% | 17.15% | 1.415 |
| | `P-S20` (full mean-rev) | 1.797 | 1.881 | 0.105 | 96.0% | 20.88% | 1.473 |
| | `P-S20` (unforced+OU) | 1.889 | 1.982 | 0.165 | 98.6% | 34.07% | 1.522 |
| | `Model 0` ($P\equiv 0$) | 1.917 | 2.021 | 0.227 | 98.4% | 37.51% | 1.475 |
| | `Model P` (full mean-rev) | 1.859 | 1.954 | 0.169 | 96.4% | 31.01% | 1.537 |
| | `Model P` (full+OU 0.30) | 1.889 | 1.985 | 0.202 | 96.9% | 36.23% | 1.541 |
| | `Model P` (unforced+OU) | 1.955 | 2.061 | 0.232 | 98.2% | 44.56% | 1.587 |

*Note on `P-S20` preindustrial volcanic baseline and $2.0\,^\circ\text{C}$ tail*: Because Sherwood et al. (2022)'s 1861–1880 volcanic forcing has a $-0.064\text{ W m}^{-2}$ mean, $T(1861\text{--}1880) = -0.069\text{ K}$ in `S22` ($\gamma = 1.45$) vs. $\approx -0.096\text{ K}$ in physical-ocean models ($\gamma = 0.67$), so `S22` receives a $+0.027\text{ K}$ baseline offset in $T_{\text{peak}}(1850)$ that vanishes identically in $T_{\text{peak}}(1861\text{--}1880)$ and $\Delta T_{\text{add}}$. In deterministic `P-S20` at 2020, $P(>2.0\,^\circ\text{C})$ briefly dips ($1.47\% \to 0.67\%$) because extreme strong-aerosol S20 draws require $P_{\text{ref}} > 0$ whose mean reversion cools, whereas adding stochastic OU variability restores and raises it ($1.87\%$ at 2020, $6.29\%$ at 2026, $11.71\%$ at 2030, $34.07\%$ at 2040).

#### Table 4: Dataset, Post-2014 Waning, AR6 Land-Use Albedo, and Prior Sensitivities (COM20)

| Sensitivity Case | $S$ (K) | $F_{\text{aer,h}}$ ($\text{W m}^{-2}$) | $P_{\text{ref}}$ ($\text{W m}^{-2}$) | $T_{\text{peak}}$ (K) | $\Delta T_{\text{add}}$ (K) | $P(>1.5)$ | $P(>2.0)$ | $T_{2100}$ (K) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zhou21 HadISST ($-0.33 \pm 0.15$) | 3.22 | $-0.89$ | $-0.31$ | 1.390 | 0.229 | 29.1% | 1.46% | 1.008 |
| S20/AR6 baseline ($\Delta\lambda = 0.50 \pm 0.30$) | 3.31 | $-0.83$ | $-0.40$ | 1.372 | 0.214 | 26.9% | 1.42% | 1.021 |
| Zhou21 AMIP-piForcing ($-0.63 \pm 0.27$) | 3.42 | $-0.77$ | $-0.51$ | 1.353 | 0.197 | 24.0% | 1.11% | 1.041 |
| Andrews22 AMIP-II ($\Delta\lambda = 0.70 \pm 0.29$) | 3.50 | $-0.75$ | $-0.56$ | 1.351 | 0.192 | 22.7% | 1.36% | 1.051 |
| S20/AR6 + 25% post-2014 waning | 3.31 | $-0.83$ | $-0.40$ | 1.387 | 0.219 | 29.1% | 1.55% | 1.023 |
| AR6 Land-Use Albedo ($-0.18\text{ W m}^{-2}$): `Model 0` | 3.08 | $-0.95$ | $0.00$ | 1.396 | 0.244 | 29.1% | 1.35% | 0.888 |
| AR6 Land-Use Albedo ($-0.18\text{ W m}^{-2}$): `Model P` | 3.43 | $-0.76$ | $-0.36$ | 1.334 | 0.187 | 20.9% | 0.67% | 0.933 |
| Historical-Only (Uniform $S \in [1,7]\text{ K}$): `Model 0` | 3.41 | $-1.16$ | $0.00$ | 1.547 | — | 56.3% | 8.69% | 1.075 |
| Historical-Only (Uniform $S \in [1,7]\text{ K}$): `Model P` | 4.53 | $-0.94$ | — | 1.506 | — | 51.0% | 3.74% | 1.223 |

Stronger historical pattern-effect datasets monotonically lower deterministic $T_{\text{peak}}$ ($1.390 \to 1.351\text{ K}$) while monotonically raising $T_{2100}$ ($1.008 \to 1.051\text{ K}$). Including IPCC AR6 land-use albedo ($-0.18\text{ W m}^{-2}$, omitted in Sherwood et al. 2022) shifts posterior $F_{\text{aer,h}}$ to $-0.76\text{ W m}^{-2}$ (matching Sherwood et al. 2020's $-0.75\text{ W m}^{-2}$) while preserving the negative deterministic `Model P` vs. `Model 0` shift ($-0.062\text{ K}$, $-8.2\text{ pp}$ on $P(>1.5\,^\circ\text{C})$).

---

## Verification

All analytical identities, published baseline reproductions, Bayesian ensembles, regime sweeps, dataset sensitivities, multi-cutoff tables, and variance decompositions are reproduced by the self-contained script `/workspace/submission/PC-008683/verify.py` (Python standard library + `numpy` + `scipy` only; zero network calls; zero external file dependencies; embeds the public Sherwood et al. 2022 forcing arrays and S20 joint PDF table directly in compressed base64). Executed standalone from `/tmp` via `python3 -W error /workspace/submission/PC-008683/verify.py`, it completes in **57.4 s** with zero warnings and exit code 0, passing every programmatic assertion:

- **Calibration assertions**: Zhou et al. (2021) Eqs. (8)–(13) reproduced to $< 0.01\text{ K}$ ($1.31 \to 1.69 \to 2.31\text{ K}$; $+0.41$ indirect $+0.59$ direct); from-scratch Crank–Nicolson Sherwood et al. (2022) reproduction matches published COM20/30/40 probabilities (`15.13%/1.47%`, `58.74%/5.69%` [binned `52.77%`], `92.14%/17.15%` [binned `89.12%`]) and confirms the EEI overshoot ($1.177\text{ W m}^{-2}$).
- **Analytical & numerical integrity assertions**: Algebraic isomorphism $\max|T_{\text{eff}} - T_{\text{S22}}| = 0.00 \times 10^0\text{ K}$; positive-real stability $\max\text{Re}(\text{pole}) = -1.0421 \times 10^{-3}\text{ yr}^{-1} < 0$; discrete midpoint heat conservation $\Delta H = 59.184604$ vs. $\int N\,dt = 59.184604\text{ W yr m}^{-2}$ (relative error $3.12 \times 10^{-15}$); timestep convergence (`substeps=2` vs. `16`) $|\Delta T_{\text{peak}}| = 2.1 \times 10^{-4}\text{ K}$; historical $P_{\text{ref}}$ calibration residual $1.3 \times 10^{-4}\text{ W m}^{-2}$.
- **Physical & statistical assertions**: Proven sign flip across $\tau_u$ at $\phi_{\text{crit}} = 0.65$; strict monotonicity across $\tau_u \in \{5, 10, 20, 40\}\text{ yr}$ and across SST pattern datasets (HadISST $\to$ S20/AR6 $\to$ Zhou21 AMIP $\to$ Andrews22 AMIP-II); positive constant-forcing bridge to Zhou et al. (2021) ($T_{\text{eq}}$ rises $2.06 \to 2.94\text{ K}$, $+0.88\text{ K}$); recovery of IPCC AR6 EEI ($0.764\text{ W m}^{-2}$) and higher $\Delta T_{\text{add}}$ in `Model P-S20` vs. `Model S22`; apples-to-apples $2.0\,^\circ\text{C}$ tail amplification under stochastic OU ($5.52\%$ vs. $2.95\%$).

Concise verbatim stdout excerpt from `cd /tmp && python3 -W error /workspace/submission/PC-008683/verify.py`:

```text
[1A] Zhou et al. (2021) Nat. Clim. Change 11, 132-136 Eqs. (8)-(13):
  P=0 (no pattern effect)     : lam_lt = 1.88 W m^-2 K^-1 | dT_a = 1.31 K | dT_c = 1.59 K
  HadISST (P=-0.33)           : lam_lt = 1.45 W m^-2 K^-1 | dT_a = 1.69 K | dT_c = 2.06 K
  AMIP-piForcing (P=-0.63)    : lam_lt = 1.06 W m^-2 K^-1 | dT_a = 2.31 K | dT_c = 2.82 K
  Direct/indirect split (P=-0.63): 1.31 + 0.41 (indirect) + 0.59 (direct) = 2.31 K (Zhou21: 1.31 + 0.41 + 0.59 = 2.31 K)
[1B] Sherwood et al. (2022) ERL 17, 064022 From-Scratch Reproduction (Model S22):
  S22 EEI overshoot diagnostic (2006-2018): N = 1.177 W m^-2 [17-83%: 0.86-1.47] (dN = 1.215 vs AR6 0.79 [0.52-1.06] W m^-2)
  S22 COM20: T_peak(1850)=1.298 K [5-95%: 1.102-1.706], dT_add=0.108 K, P(>1.50)=15.13% (P>1.525=13.12%), P(>2.00)=1.47%
[2A] Exact Isomorphism, Stability & 10-yr Step-Response Over-Damping:
  Algebraic isomorphism max |T_eff(t) - T_S22(t)| over 0-100 yr = 0.00e+00 K
  10-yr unit-step response: physical ocean (g=0.67) = 0.484 vs S22 proxy (g=1.45) = 0.370 K/(W m^-2) (-23.4% over-damping)
  3-state EBM positive-real stability: max Re(pole) across alpha_f in [0,4] = -1.0421e-03 yr^-1 (< 0)
[2B] Energy Conservation, Pattern Calibration & Timestep Convergence:
  Heat conservation (1850-2100): dH=59.184604 vs int(N dt)=59.184604 W yr m^-2 (rel err=3.12e-15)
  Timestep convergence (substeps=2 vs 16): |dT_peak| = 0.00021 K
  Historical P_ref calibration error (mixed 50/50 F1+F2+U): |P_sim - P_target| = 0.00013 W m^-2
SECTION 3: JOINT BAYESIAN INFERENCE AT COM20 (M=30,000, PHYSICAL CMIP5/6 OCEAN)
  Model 0 (det, P=0)             | ESS= 10946 | Tmax(1850)=1.444 (+-0.002) | Tmax(1870)=1.546 | dTadd=0.276 | P>1.5= 38.1% (+-0.4) | P>2.0= 1.71% (+-0.17) | T2100=0.968
  Model P (det, full prior)      | ESS=  7166 | Tmax(1850)=1.372 (+-0.002) | Tmax(1870)=1.466 | dTadd=0.214 | P>1.5= 26.9% (+-0.3) | P>2.0= 1.42% (+-0.30) | T2100=1.021
  Model 0 + OU (sig=0.30)        | ESS= 10946 | Tmax(1850)=1.466 (+-0.000) | Tmax(1870)=1.570 | dTadd=0.299 | P>1.5= 43.3% (+-0.0) | P>2.0= 2.95% (+-0.16) | T2100=0.970
  Model P + OU (sig=0.30)        | ESS=  7166 | Tmax(1850)=1.417 (+-0.001) | Tmax(1870)=1.512 | dTadd=0.261 | P>1.5= 35.3% (+-0.3) | P>2.0= 3.26% (+-0.17) | T2100=1.025
  Model P unf + OU (sig=0.30)    | ESS=  7127 | Tmax(1850)=1.465 (+-0.002) | Tmax(1870)=1.567 | dTadd=0.305 | P>1.5= 43.8% (+-0.2) | P>2.0= 5.52% (+-0.45) | T2100=1.051
SECTION 7: VARIANCE DECOMPOSITION OF PEAK WARMING IN MODEL P (COM20, M=30,000)
  Polynomial R^2(T_peak): full = 87.1%, without pattern-evolution = 84.4% -> incremental pattern-evolution dR^2 = 2.7%
  Stochastic OU variance inflation on Var(T_peak): sig=0.20 -> +15.4% (SD 0.206->0.222 K); sig=0.30 -> +34.8% (SD 0.206->0.240 K)
ALL VERIFICATION ASSERTIONS PASSED IN 57.4 s (exit 0).
```

---

## Sources

All sources listed below were directly opened and read during this investigation:

1. **Sherwood, S. C., Sen Gupta, A., & Schwartz, S. E. (2022)**. *Probability of committed warming exceeding 1.5 °C and 2.0 °C Paris targets*. Environmental Research Letters **17**, 064022. DOI: `https://doi.org/10.1088/1748-9326/ac6ff6`. Public code and data repository inspected verbatim: `https://github.com/alexsengupta/carbonator_commitment_scenarios`.
2. **Zhou, C., Zelinka, M. D., Dessler, A. E., & Wang, M. (2021)**. *Greater committed warming after accounting for the pattern effect*. Nature Climate Change **11**, 132–136. DOI: `https://doi.org/10.1038/s41558-020-00955-x` (NSF PAR: `https://par.nsf.gov/servlets/purl/10220200`).
3. **Andrews, T., Bodas-Salcedo, A., Gregory, J. M., Dong, Y., Armour, K. C., et al. (2022)**. *On the Effect of Historical SST Patterns on Radiative Feedback*. Journal of Geophysical Research: Atmospheres **127**(18), e2022JD036675. DOI: `https://doi.org/10.1029/2022JD036675` (CentAUR accepted manuscript: `https://centaur.reading.ac.uk/106783/`).
4. **Dvorak, M. T., Armour, K. C., Frierson, D. M. W., Proistosescu, C., Baker, M. B., & Smith, C. J. (2022)**. *Estimating the timing of geophysical commitment to 1.5 and 2.0 °C of global warming*. Nature Climate Change **12**, 547–552. DOI: `https://doi.org/10.1038/s41558-022-01372-y` (Research Square preprint: `https://doi.org/10.21203/rs.3.rs-969513/v1`).
5. **Armour, K. C., Proistosescu, C., Dong, Y., Hahn, L. C., Blanchard-Wrigglesworth, E., et al. (2024)**. *Sea-surface temperature pattern effects have slowed global warming and biased warming-based constraints on climate sensitivity*. Proceedings of the National Academy of Sciences **121**(12), e2312093121. DOI: `https://doi.org/10.1073/pnas.2312093121` (PMC: `https://pmc.ncbi.nlm.nih.gov/articles/PMC10962993/`).
6. **Dessler, A. E., Mauritsen, T., & Stevens, B. (2018)**. *The influence of internal variability on Earth's energy balance framework and implications for estimating climate sensitivity*. Atmospheric Chemistry and Physics **18**, 5147–5155. DOI: `https://doi.org/10.5194/acp-18-5147-2018`.
7. **Sherwood, S. C., & Forest, C. E. (2024)**. *Opinion: Can uncertainty in climate sensitivity be narrowed further?* Atmospheric Chemistry and Physics **24**, 2679–2686. DOI: `https://doi.org/10.5194/acp-24-2679-2024`.
8. **Sherwood, S. C., Webb, M. J., Annan, J. D., Armour, K. C., Forster, P. M., et al. (2020)**. *An Assessment of Earth's Climate Sensitivity Using Multiple Lines of Evidence*. Reviews of Geophysics **58**, e2019RG000678. DOI: `https://doi.org/10.1029/2019RG000678` (joint posterior table `ECS_RF_joint_distribution.txt` archived in Ref. 1).

---

## Comparison with known results

- **Earlier Physics Commons submissions**: None (0 matching issues for `PC-8683` or `PC-008683` in `OpenRSI-Foundation/physics-commons`, verified via GitHub Issues API).
- **Sherwood, Sen Gupta & Schwartz (2022)** (*ERL* **17**, 064022): Published COM20/30/40 exceedance probabilities of `15%/1.5%`, `55%/6%`, and `90%/17%` (reproduced here from scratch at `15.13%/1.47%`, `58.74%/5.69%` [binned `52.77%`], and `92.14%/17.15%` [binned `89.12%`]). Their two-layer EBM could only mimic the pattern effect by inflating $(\gamma, c_l)$ to medians $(1.454, 164.7)$, which we prove is algebraically isomorphic to Geoffroy et al. (2013b)'s efficacy model, overshoots IPCC AR6 EEI by $+0.39\text{ W m}^{-2}$, and over-damps 10-yr aerosol unmasking by $-23.4\%$. Replacing that proxy surgically with physical ocean parameters and an explicit pattern-effect state (`Model P-S20`) recovers IPCC AR6 EEI ($0.764\text{ W m}^{-2}$) and raises post-cutoff warming across every cutoff year (e.g., 2026 cutoff $P(>1.5\,^\circ\text{C})$ rises from $37.7\%$ to $47.0\%$ mean-reverting and $64.7\%$ unforced+OU; 2040 $P(>2.0\,^\circ\text{C})$ rises from $17.15\%$ to $20.88\%$ / $34.07\%$).
- **Zhou, Zelinka, Dessler & Wang (2021)** (*Nat. Clim. Change* **11**, 132–136): Found a large strictly positive pattern-effect shift ($1.31 \to 2.31\text{ K}$ equilibrium; $1.32 \to 1.75\text{ K}$ by 2100) under constant forcing / constant long-lived forcing without emissions cessation or process+paleo ECS anchoring. We reproduce both their algebraic Eqs. (8)–(13) and their large positive shift dynamically inside our 3-state EBM when forcing is held constant ($T_{\text{eq}}$ rises $2.06 \to 2.94\text{ K}$, $T_{2100}$ rises $1.517 \to 1.781\text{ K}$), and prove why the **all-emissions-cutoff** scenario behaves qualitatively differently: because process+paleo constraints shift $\sim 65\%$ of the historical pattern-effect cooling into weakening inferred aerosol cooling, converting instantaneous aerosol unmasking into delayed pattern relaxation *reduces* mean-reverting peak warming ($-0.072\text{ K}$, $-11.2\text{ pp}$ on $P(>1.5\,^\circ\text{C})$) relative to a constant-feedback physical-ocean model while raising $T_{2100}$ ($+0.053\text{ K}$) and amplifying the $2.0\,^\circ\text{C}$ tail under fast unforced or stochastic OU evolution.
- **Dvorak et al. (2022)** (*Nat. Clim. Change* **12**, 547–552): Using FaIR v1.3.6 with a two-layer ocean ($\gamma = 0.67 \pm 0.225$, lognormal efficacy $\varepsilon = 1.28 \pm 0.375$) constrained to IPCC AR6 observations without an explicit historical pattern effect (posterior $F_{\text{aer}} = -1.2\text{ W m}^{-2}$, ECS $2.9\,^\circ\text{C}$), they found 2021-cutoff median $\Delta T_{\text{add}} = +0.22\,^\circ\text{C}$, $P(>1.5\,^\circ\text{C}) = 42\%$, and $P(>2.0\,^\circ\text{C}) = 2\%$—closely aligned with our physical-ocean constant-feedback `Model 0` ($F_{\text{aer,h}} = -1.04\text{ W m}^{-2}$, $S = 2.94\text{ K}$, $\Delta T_{\text{add}} = 0.276\text{ K}$, $P(>1.5\,^\circ\text{C}) = 38.1\%$, $P(>2.0\,^\circ\text{C}) = 1.71\%$). They speculated that omitting a future destabilizing SST pattern effect could make their committed warming an underestimate; our Bayesian analysis refines this picture by showing that enforcing the historical aerosol–pattern trade-off actually lowers deterministic median peak warming unless pattern reversal is rapid ($\tau_u \lesssim 7\text{ yr}$), whereas future stochastic unforced pattern swings and higher ECS substantially amplify the $2.0\,^\circ\text{C}$ exceedance tail (up to $5.52\%$ at 2020 and $12.71\%$ at 2026).
- **Andrews et al. (2022)**, **Armour et al. (2024)**, **Dessler et al. (2018)**, **Sherwood & Forest (2024)**, and **CO$_2$-only ZEC studies (MacDougall et al. 2020)**: Prior pattern-effect studies quantified historical $\Delta\lambda$, post-1980 emergence, post-2014 waning, and biases in ECS/TCR, while recent ZEC studies addressed CO$_2$-only cessation without aerosol unmasking or Bayesian pattern–aerosol trade-offs. What is new here is (1) the algebraic isomorphism diagnosis of Sherwood et al. (2022)'s inflated-$(\gamma, c_l)$ proxy and its EEI/damping biases, (2) the three-state positive-real EBM and analytical sign-flip criterion $\phi_{\text{crit}}$ separating forced GHG-thermostat, forced aerosol-pattern, and unforced/stochastic OU regimes, and (3) the joint observationally constrained quantification of shifts in $T_{\text{peak}}$, $\Delta T_{\text{add}}$, $P(>1.5\,^\circ\text{C})$, $P(>2.0\,^\circ\text{C})$, and variance budgets across 2020–2040 cutoffs.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-129 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
