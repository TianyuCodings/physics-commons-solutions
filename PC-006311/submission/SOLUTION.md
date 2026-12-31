# Probability of AMOC Collapse Onset Before 2100: Observation-Constrained Dynamical Ensembles, Model-Expected Profile-Likelihood Audit of Ditlevsen et al. (2026) (Not Data-Derived CIs), and Onset-vs.-Arrival Sensitivity Analysis

## Result

We quantify the probability that an Atlantic Meridional Overturning Circulation (AMOC) collapse transition begins before 2100 across Shared Socioeconomic Pathways (SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP5-8.5), proving four mathematical/dynamical results (including **model-expected profile-likelihood approximations—rather than empirical confidence intervals obtained from the unavailable `AMOCp` data**—for Ditlevsen et al. 2026, and a distribution-free onset-vs.-arrival inequality with full `[360, 460] ppm` sensitivity analysis for PlaSim-LSG rather than a quantitative reconciliation of Börner et al. and Cini et al.) and deriving observation-constrained, Greenland-meltwater-coupled probability distributions across two calibrated physics-based model classes.

### Part A — Mathematical and Dynamical Theorems and Bounds (Assumption-Explicit)

1. **Theorem 1 (Model-Expected Fixed-Nuisance Slice-Likelihood Variance Collapse and 5-Parameter Profile-Likelihood Unboundedness in Ditlevsen et al. 2026, `rs-9180655` — Model-Expected Approximations, Not Empirical Data CIs).**
   *Data-availability caveat:* The ERDA data/code repository cited in Ditlevsen et al. (2026, `rs-9180655` v1, p. 13), `https://www.erda.dk/archives/e3cfe2b5af4a73c148bac99cc6ee333c/published-archive.html`, returns HTTP 404 Not Found on both `www.erda.dk` and `erda.ku.dk` (cached preview banner: *"THIS IS ONLY A DRAFT - EXPLICIT FREEZE IS STILL PENDING!"*; no `v2` exists on Research Square). Accordingly, all likelihood-ratio curves and intervals below are **model-expected (expected log-likelihood / Asimov) approximations** evaluated under Ditlevsen et al.'s published Table 1 MLE data-generating process, **not empirical confidence intervals computed from the `AMOCp` observational time series**.

   In Ditlevsen et al. (2026, Methods p. 12), confidence intervals for the critical threshold $[\mathrm{CO}_2]_c = 280\,\beta$ are computed by holding the four nuisance parameters $(A, m, \lambda_0, \sigma^2)$ fixed at their maximum-likelihood estimates (*slice likelihood*), rather than maximizing over nuisances (*profile likelihood*). Using deterministic Chang–Cooper Fokker–Planck marginal densities combined with 7-point Gauss–Hermite transition quadrature over 1870–2025 ($[\mathrm{CO}_2]\in[287.5, 426.0]\text{ ppm}$, $n=1860$ monthly steps) for Ditlevsen et al.'s discrete monthly 5-parameter Strang-splitting pseudo-likelihood (Eqs. 15–17, maximizing analytically over $\sigma^2$ via Eq. 17 and numerically over $(A, m, \lambda_0)$), cross-checked against the continuous-time Chang–Cooper Girsanov quadratic form $2 D_{\mathrm{KL}}(\theta_0 \,\|\, \theta) = \Delta c^\top G \Delta c$ obtained from the algebraic bijection $f(Z, u_t) = c_2 Z^2 + c_1 Z + c_0 + c_u u_t$ ($Z = x - m_0$), reproduces all four drift-parameter 90% slice half-widths of Ditlevsen et al. Table 1 to within $2.6\%$ (discrete Strang slice $2\Delta\mathbb{E}[\ell] = 2.709, 2.703$ at $653.4, 798.7\text{ ppm}$ vs. $\chi^2_1(0.90) = 2.706$) and establishes:
   - In the full $5\times 5$ discrete Strang Fisher information matrix (including $\sigma^2$), the Schur-complement variance inflation factor for $\beta$ is $\mathrm{VIF}_\beta = I_{\beta\beta}(I^{-1})_{\beta\beta} = 62.4$ ($\sqrt{\mathrm{VIF}_\beta} = 7.90\times$; virtually identical to the $4\times 4$ fixed-$\sigma^2$ value $62.4$ and continuous-time $63.5$, $7.97\times$, because $\mathrm{Corr}(\hat\beta, \hat\sigma^2) = +0.0045$ is near-orthogonal, with $\mathrm{VIF}_{\sigma^2} = 1.2$, $1.11\times$), while $\sqrt{\mathrm{VIF}} = 36.2\times\text{--}85.6\times$ for $(A, m, \lambda_0)$. Consequently, the model-expected asymptotic coverage of Ditlevsen et al.'s nominal **66% and 90% slice CIs** for $[\mathrm{CO}_2]_c$ is only **$9.6\%$** and **$16.5\%$** ($9.5\%$ and $16.4\%$ in continuous time), respectively.
   - Maximizing the expected 5-parameter discrete monthly Strang-splitting log-likelihood over **all four nuisance parameters $(A, m, \lambda_0, \sigma^2)$ including $\sigma^2$** at fixed $[\mathrm{CO}_2]_c$ yields $2\Delta\mathbb{E}[\ell_{\mathrm{prof}}] = 0.0459, 0.0410$ at $653.4, 798.7\text{ ppm}$ ($59\times\text{--}66\times$ smaller than $\chi^2_1(0.90)$; continuous-time $0.0452, 0.0404$), and in the non-tipping linear Ornstein–Uhlenbeck limit ($A \to 0, [\mathrm{CO}_2]_c \to +\infty$, profiling $\sigma^2$) gives $2\Delta\mathbb{E}[\ell_{\mathrm{OU}}] = 2.395 < \chi^2_1(0.90) = 2.706$ ($\sigma^{2*} = 22.512$, vs. fixed-$\sigma^2$ $2.396$ and continuous-time $2.359$). Therefore, under Ditlevsen et al.'s own $714.8\text{ ppm}$ fold SDE, the **model-expected 66% profile-likelihood approximation** for $[\mathrm{CO}_2]_c$ is **$[538.5,\, 2332.1]\text{ ppm}$** (continuous-time $[537.9, 2390.1]\text{ ppm}$; vs. Table 1 slice $[677.1, 760.0]\text{ ppm}$) and the **model-expected 90% profile-likelihood approximation** is one-sided unbounded: **$[486.5\text{ ppm},\, +\infty)$** (both with $\sigma^2$ profiled at $\sigma^{2*}=22.507$ and with $\sigma^2$ fixed; continuous-time $[485.9\text{ ppm}, +\infty)$; vs. Table 1 slice $[653.4, 798.7]\text{ ppm}$). Evaluating the forward Fokker–Planck PDE at the 5-parameter profile-optimized nuisance parameters $(A^*, m^*, \lambda_0^*, \sigma^{2*})$ yields model-expected 90% probability intervals before 2100 of **$[0.0\%, 57.7\%]$** (SSP1-1.9), **$[0.0\%, 99.7\%]$** (SSP1-2.6), and **$[0.0\%, 100.0\%]$** (SSP2-4.5, SSP3-7.0, SSP5-8.5), with even the model-expected 66% profile interval spanning **$[0.0\%, 100.0\%]$** across SSP2-4.5, SSP3-7.0, and SSP5-8.5.

2. **Theorem 2 (Information-Theoretic Non-Identifiability of Fold Tipping vs. Globally Monostable Cubic Dynamics on $[287.5, 426.0]\text{ ppm}$).**
   For a globally monostable cubic SDE $dX_t = [-\alpha_t(X_t - \mu_t) - A\mathbb{E}[\epsilon_t^2] - c_3(X_t - \mu_t)^3]\,dt + \sigma\,dW_t$ ($c_3 = 10^{-4} > 0$, zero tipping probability for all $[\mathrm{CO}_2]\in(0,\infty)$) matched in equilibrium $\mu_t$ and linear restoring rate $\alpha_t$ to Ditlevsen et al.'s fold model across 1870–2025, the Chang–Cooper Fokker–Planck Girsanov Kullback–Leibler divergence over the entire 155-year record is $D_{\mathrm{KL}}(\mathbb{P}_{\mathrm{fold}} \,\|\, \mathbb{P}_{\mathrm{mono}}) = 0.5909\text{ nats}$ ($2 D_{\mathrm{KL}} = 1.1817 \ll 2.706$). By the Bretagnolle–Huber inequality, $\mathrm{TV}(\mathbb{P}_{\mathrm{fold}}, \mathbb{P}_{\mathrm{mono}}) \le \sqrt{1 - e^{-D_{\mathrm{KL}}}} = 0.6679$, placing a Le Cam lower bound on optimal Bayes classification error of **$\ge 16.6\%$** from any single 155-year univariate trajectory. Hence purely univariate statistical extrapolation of `AMOCp` cannot bound 21st-century AMOC collapse onset without physical ocean-state and climate-model constraints.

3. **Theorem 3 (E-CCM Equilibrium Competition Criterion $\gamma_{\mathrm{crit}}$ and Triple Observational Margin Convergence).**
   - *(3a)* In the CESM-calibrated 5-box Extended Cimatoribus–Castellana Model (E-CCM; van Westen et al. 2025 ESD `10.5194/esd-16-2063-2025`; van Westen, Börner & Dijkstra 2026 `arXiv:2602.09964`) with polar warming $\Delta T_n^a(t)$ and state-dependent evaporation feedback $E_A(t) = \overline{E_A} - \gamma \Delta T_n(t) + F_{\mathrm{GrIS}}(t)$, the upper saddle-node threshold shifts linearly with warming at $\lambda_T \equiv -\partial E_A^1 / \partial \Delta T_n^a = 0.02881\text{ Sv K}^{-1}$ ($0.48612\text{ Sv}$ at $0^\circ\mathrm{C}$ to $0.34205\text{ Sv}$ at $+5^\circ\mathrm{C}$), while equilibrium subpolar ocean warming scales as $\alpha_n = \partial T_n^{\mathrm{eq}}/\partial \Delta T_n^a = 0.6322$ (at observationally calibrated $\overline{E_A} = 0.2309\text{ Sv}$). This yields the critical competition threshold:
     $$\gamma_{\mathrm{crit}} = \frac{\lambda_T}{\alpha_n} = 0.0456\text{ Sv K}^{-1}.$$
     For $\gamma - f_{\mathrm{GrIS}}/\alpha_n < \gamma_{\mathrm{crit}}$, warming destroys the ON equilibrium (bifurcation-induced B-tipping); for $\gamma - f_{\mathrm{GrIS}}/\alpha_n > \gamma_{\mathrm{crit}}$ (as in CESM's slow-ramp $\gamma \approx 0.069\text{ Sv K}^{-1}$ without Greenland meltwater), the ON equilibrium persists arbitrarily far and collapse before 2100 requires rate-induced (R-tipping) or noise-induced (N-tipping) basin-boundary crossing.
   - *(3b)* At observational present-day conditions ($F_{\mathrm{ovS}}^{\mathrm{obs}} = -0.15\pm 0.09\text{ Sv}$ and RAPID $\Psi_{26\mathrm{N}}^{\mathrm{obs}} = 16.9\pm 1.2\text{ Sv}$, as compiled in van Westen et al. 2024 `arXiv:2407.19909` and Dijkstra & van Westen 2026), three independent observation-calibrated dynamical formulations converge on a pre-industrial freshwater stability margin of **$0.21\text{--}0.26\text{ Sv}$**: (i) Wood et al. (2019) DePreSys 1999–2008 5-box saddle-node $H_{\mathrm{usn}} = 0.2098\text{ Sv}$ ($q_0 = 16.94\text{ Sv}$); (ii) van Westen et al. (2025 ESD, Eq. 15) reduced analytical saddle-node $F_H^c = 0.2191\text{ Sv}$ (reduced from $0.4425\text{ Sv}$ in positive-$F_{\mathrm{ovS}}$-biased CESM PI, with analytical sensitivity $\partial F_H^c / \partial F_{\mathrm{ovS}}(0) = 0.547$ at observations); and (iii) E-CCM directly calibrated to $M_{\mathrm{ov}} = -0.15\text{ Sv}$, giving $\Delta E_A^c = 0.2553\text{ Sv}$ ($q_N = 16.19\text{ Sv}$). By contrast, aligning $F_{\mathrm{ovS}} = -0.15\text{ Sv}$ to CESM's weaker-AMOC $\overline{F_H}=0.45\text{ Sv}$ state ($q\approx 12\text{ Sv}$) yields a $3\times$ smaller margin ($\Delta F_H^c \approx 0.075\text{ Sv}$).

4. **Theorem 4 (Onset-vs.-Arrival Lag Inequality and PlaSim-LSG `[360, 460] ppm` Sensitivity Analysis — Quantitative Tail-Fit Reconciliation Withdrawn).**
   For any metastable or post-crisis transition with onset time $T_{\mathrm{onset}}$ and weak-state arrival time $T_{\mathrm{arr}} = T_{\mathrm{onset}} + \tau_{\mathrm{lag}}$ ($\tau_{\mathrm{lag}} \ge 0$),
   $$P(T_{\mathrm{arr}} \le 2100) = \int_0^{2100} F_{\tau_{\mathrm{lag}} \mid T_{\mathrm{onset}}=t}(2100 - t)\,dF_{\mathrm{onset}}(t) \le P(T_{\mathrm{onset}} \le 2100),$$
   with strict suppression $P(T_{\mathrm{arr}} \le 2100) \ll P(T_{\mathrm{onset}} \le 2100)$ whenever $\tau_{\mathrm{lag}}$ is predominantly centennial. In PlaSim-LSG, Cini et al. (2026, Table 1) establish this centennial transit delay **model-freely** without assuming any crisis date or lag distribution: under SSP5-8.5, $\mathrm{CO}_2$ reaches $1135.2\text{ ppm}$ by 2100 (exceeding $500\text{ ppm}$ in $2039.7$), yet $P_{\mathrm{TAMS}}(<2100) = 4.10\times 10^{-5}$, whereas SSP4-6.0 by 2200 ($783.9\text{ ppm}$, $351.3\text{ ppm}$ *lower*) yields $3.69\times 10^{-2}$ (**$900\times$ higher**), SSP2-4.5 by 2200 ($643.1\text{ ppm}$, $492.1\text{ ppm}$ *lower*) yields $2.20\times 10^{-2}$ (**$537\times$ higher**), and constant $500\text{ ppm}$ over 150 yr yields $1.30\times 10^{-2}$ (**$317\times$ higher**; implied constant-$\mathrm{CO}_2$ mean ghost escape times are $11{,}463\text{ yr}$ at $500\text{ ppm}$ and $1{,}924\text{ yr}$ at $600\text{ ppm}$). Furthermore, integrating a zero-lag quasi-steady chaotic-crisis hazard $h(C) = A(C - C_c)^\gamma$ matched to constant $500$ and $600\text{ ppm}$ predicts $P_{\text{SSP5-8.5}}(<2100) \in [10.3\%, 29.3\%]$ across $C_c \in [360, 460]\text{ ppm}$ ($2{,}514\times\text{--}7{,}151\times$ above $4.10\times 10^{-5}$), confirming that finite-time dynamical transit delay is essential.

   *Sensitivity to the `[360, 460] ppm` crisis bracket and withdrawal of quantitative reconciliation:* Because Börner et al. (2025/2026, p. 17) locate the PlaSim-LSG boundary crisis only somewhere within $\mathrm{CO}_{2,c} \in [360, 460]\text{ ppm}$, the crisis-crossing date $t_c$ under SSP5-8.5 is uncertain over **$[1994.4,\, 2031.7]$** (a $37.3\text{ yr}$ span; $[1994.4, 2034.6]$ under SSP4-6.0 and $[1994.4, 2034.9]$ under SSP2-4.5), so $2031.7$ is strictly an upper endpoint, not an established start date. Fitting two-point lag distributions to Cini et al.'s SSP5-8.5 arrival quantiles at 2150 ($20.5\%$) and 2200 ($95.5\%$) across the full $[360, 460]\text{ ppm}$ bracket shows that the implied median arrival lag ranges from **$170.4\text{ yr}$** ($360\text{ ppm}$) to **$132.7\text{ yr}$** ($460\text{ ppm}$), while the extrapolated pre-2100 tail probability spans **more than three orders of magnitude** across parametric families and fails to quantitatively reproduce $4.10\times 10^{-5}$:
   - **Lognormal:** $P(<2100) \in [1.02\times 10^{-6},\, 7.50\times 10^{-6}]$ ($5.5\times$ to $40.3\times$ *below* $4.10\times 10^{-5}$ across $[360, 460]\text{ ppm}$);
   - **Gamma:** $P(<2100) \in [1.22\times 10^{-5},\, 3.61\times 10^{-5}]$ ($1.1\times$ to $3.4\times$ *below* $4.10\times 10^{-5}$);
   - **Gaussian** ($t_c$-independent): $P(<2100) = 4.14\times 10^{-4}$ ($10.1\times$ *above* $4.10\times 10^{-5}$);
   - **Weibull:** $P(<2100) \in [3.96\times 10^{-3},\, 6.11\times 10^{-3}]$ ($97\times$ to $149\times$ *above* $4.10\times 10^{-5}$).

   We therefore **withdraw** any claim that two-point lag deconvolution from $2031.7$ quantitatively reconciles Börner et al. and Cini et al.'s $4.10\times 10^{-5}$ figure. What holds rigorously—independent of $t_c$ and parametric shape—is that Cini et al.'s $4.10\times 10^{-5}$ quantifies *weak-state arrival* ($<9.4\text{ Sv}$), which is separated by a centennial transit lag from *transition onset* and cannot be directly equated with pre-2100 onset probabilities.

---

### Part B — Observation-Constrained, GrIS-Coupled Multi-Model Probabilities Across SSPs (< 2100)

Strictly separating two explicit, physical onset criteria and propagating observational ($F_{\mathrm{ovS}}$, RAPID $\Psi_{26\mathrm{N}}$ & variance, SODA3.15.2 $B_{\mathrm{surf}}$), climate-warming (Meinshausen et al. 2020 Table 7), Greenland Ice Sheet meltwater (Goelzer et al. 2020 ISMIP6; Mehling et al. 2025 CESM2-CISM2), and structural feedback ($\gamma \in [0, 0.069]\text{ Sv K}^{-1}$) uncertainties yields:

| Scenario | **E-CCM 5-Box Dynamical Commitment Onset** (irreversible basin-boundary crossing; +GrIS, RAPID noise; direct $M_{\mathrm{ov}}$ $\to$ CESM-aligned, $\gamma\in[0,0.069]$) | **CMIP6 24-Model $B_{\mathrm{surf}}$ Emergent Constraint** (40°–60°N surface buoyancy sign change; +GrIS; SODA3.15.2 $\to$ indirect $(F_{\mathrm{ovS}},\mathrm{AMOC})\mid B<0$) | **Wood DePreSys + Chapman RAPID Noise** (freshwater-only lower bound; omits thermal stratification) | **Model-Expected 5-Param Profile Audit of Ditlevsen (2026)** (90% model-expected approximation, not data CI; Theorem 1) |
|---|---|---|---|---|
| **SSP1-2.6** | **2.8% – 29.9%** *(direct $M_{\mathrm{ov}}$: 2.8%; CESM-aligned: 28.1–29.9%)* | **9.0% – 47.3%** *(no GrIS: 7.5–43.1%)* | **< 0.1%** | 0.0% `[0.0%, 99.7%]` |
| **SSP2-4.5** | **4.8% – 58.7%** *(direct $M_{\mathrm{ov}}$: 4.8–9.7%; CESM-aligned: 40.9–58.7%)* | **52.6% – 84.6%** *(no GrIS: 44.8–79.5%)* | **< 0.1%** | 0.4% `[0.0%, 100.0%]` |
| **SSP3-7.0** | **12.1% – 84.3%** *(direct $M_{\mathrm{ov}}$: 12.1–29.3%; CESM-aligned: 54.9–84.3%)* | **86.0% – 96.7%** *(no GrIS: 79.1–94.1%)* | **< 0.1%** | 100.0% `[0.0%, 100.0%]` |
| **SSP5-8.5** | **18.9% – 94.3%** *(direct $M_{\mathrm{ov}}$: 18.9–53.1%; CESM-aligned: 62.9–94.3%)* | **94.4% – 98.8%** *(no GrIS: 90.5–97.4%)* | **< 0.1%** (at $H_{\mathrm{GrIS}}=0.09\text{ Sv}$) | 100.0% `[0.0%, 100.0%]` |

Key quantitative findings from the calibrated hierarchy:
- **Greenland Ice Sheet meltwater impact:** Adding physical GrIS surface buoyancy ($\Delta B_{\mathrm{surf}}^{\mathrm{GrIS}} = +0.010$ to $+0.049\text{ J kg}^{-1}$) raises SODA3.15.2-constrained $B_{\mathrm{surf}}$ onset probabilities by $+1.5$ to $+7.8$ percentage points across SSPs (e.g., SSP2-4.5: $44.8\% \to 52.6\%$; SSP3-7.0: $79.1\% \to 86.0\%$; SSP5-8.5: $90.5\% \to 94.4\%$). In E-CCM (`direct_Mov`, $\gamma \sim U[0,0.069]$, RAPID noise), GrIS meltwater **more than doubles** SSP5-8.5 commitment onset probability ($8.3\% \to 18.9\%$) and SSP3-7.0 ($5.5\% \to 12.1\%$) because it directly counteracts the stabilizing evaporation feedback $\gamma$.
- **Residual epistemic uncertainty:** Even after diagnosing univariate proxy overconfidence (Theorems 1–2), removing CMIP6 pre-industrial bias via LOMOCV-validated emergent constraints ($R^2_{\mathrm{LOO}} = 0.798$, Brier Skill Scores $+0.464$ on SSP2-4.5 and $+0.384$ on SSP5-8.5), and separating weak-state arrival from transition onset (Theorem 4), two irreducible physical uncertainties govern the remaining probability range: (1) the present-day stability/buoyancy margin ($B_{\mathrm{surf}}(2000) = -0.23\text{ J kg}^{-1}$ in SODA3.15.2 & $\Delta F_H^c \approx 0.21\text{--}0.26\text{ Sv}$ in DePreSys/E-CCM/Eq. 15 vs. $-0.127\text{ J kg}^{-1}$ in indirect CMIP6 regression & $0.075\text{ Sv}$ in CESM $\overline{F_H}=0.45\text{ Sv}$), and (2) whether the real Atlantic evaporation-warming feedback $\gamma$ lies below or above $\gamma_{\mathrm{crit}} = 0.0456\text{ Sv K}^{-1}$.

## Claim

improvement of the published record

## Which open part

Physics Commons problem PC-006311 asks: *"For a specified twenty-first-century greenhouse-forcing scenario, such as a Shared Socioeconomic Pathway, what is the probability that this transition has begun before 2100? The prediction should use an onset criterion that distinguishes departure towards a collapsed state from ordinary weakening and variability, and should quantify uncertainty using observations of the present circulation and the uncertainties of the modeled ocean and climate response, including freshwater forcing."*

The published record as of December 2026 left four unresolved open gaps that this work directly addresses:
1. **Unresolved four-orders-of-magnitude divergence across 2026 frameworks:** Published SSP probabilities before 2100 spanned $4.10\times 10^{-5}$ (Cini et al. 2026 PlaSim-LSG TAMS weak-state arrival) to $100\%$ (Ditlevsen et al. 2026 `rs-9180655`) for SSP5-8.5, and $\ll 10^{-4}$ to $64\%$ (van Westen et al. 2025 unweighted CMIP6) for SSP2-4.5, without systematic separation of onset vs. arrival definitions, statistical slice-vs.-profile likelihood approximations, and dynamical parameter uncertainties.
2. **Unidentified fixed-nuisance slice-likelihood issue and monostable non-identifiability in Ditlevsen et al. (2026):** No prior audit had evaluated whether the narrow Table 1 confidence intervals (`653.4–798.7 ppm`) of the new $\log[\mathrm{CO}_2]$-forced cointegration model `rs-9180655` accounted for 5-parameter nuisance covariance (including $\sigma^2$) or monostable cubic alternatives.
3. **Unweighted, biased, ice-sheet-free CMIP6 $B_{\mathrm{surf}}$ counts:** van Westen et al. (2025 JGR) reported raw CMIP6 model counts ($16/25$ SSP2-4.5, $22/25$ SSP5-8.5) mixing pre-industrial already-positive-$B_{\mathrm{surf}}$ models, strongly positive-$F_{\mathrm{ovS}}$ biased models, and zero Greenland Ice Sheet meltwater, without SSP1-2.6 or SSP3-7.0 probabilistic projections.
4. **Lack of unified observation-constrained B-, R-, and N-tipping probabilities:** Rate-dependent E-CCM coupling ($E_A = \overline{E_A} - \gamma\Delta T_n$, van Westen, Börner & Dijkstra 2026 `arXiv:2602.09964`) and Wood (2019)/Chapman (2024) calibrated stochastic box models had not been jointly conditioned on observational $F_{\mathrm{ovS}}$ and RAPID variability under full SSP radiative + Greenland meltwater trajectories to separate bifurcation-, rate-, and noise-induced onset probabilities before 2100.

## Derivation

All model equations, observational constraints, forcing pathways, and parameter sets are taken from directly opened published sources with zero invented parameters.

### 1. Proof of Theorems 1 & 2 (Model-Expected Audit of Ditlevsen et al. 2026, `rs-9180655`)

#### 1.1 Repository Availability Check and Verbatim Likelihood Procedure
Ditlevsen et al. (2026, Eqs. 2–3, p. 4) model their cointegrated 7-fingerprint HadISST1 proxy `AMOCp` ($X_t$, monthly $\Delta = 1/12\text{ yr}$, 1870–2025, $n = 1860$ transitions) by the 1D quadratic saddle-node SDE:
$$dX_t = -\bigl[A(X_t - m)^2 + \lambda_t\bigr]\,dt + \sigma\,dW_t, \qquad \lambda_t = \lambda_0\!\left(1 - \frac{u_t}{\ln\beta}\right), \qquad u_t = \ln\!\left(\frac{[\mathrm{CO}_2]_t}{280\text{ ppm}}\right),$$
obtaining Table 1 MLE $\hat\theta = (\hat\beta = 714.8/280, \hat A = 0.064, \hat m = -19.84, \hat\lambda_0 = -30.47, \hat\sigma^2 = 22.54)$. In Data/Code Availability (p. 13), they cite `https://www.erda.dk/archives/e3cfe2b5af4a73c148bac99cc6ee333c/published-archive.html`; direct HTTP checks (31 December 2026) return **404 Not Found** on both `www.erda.dk` and `erda.ku.dk` (including `published-files.json`, `published-doi.json`, and individual CSV/Rmd paths), while the cached preview page carries the ERDA draft banner *"THIS IS ONLY A DRAFT - EXPLICIT FREEZE IS STILL PENDING!"* and no `v2` exists on Research Square. Because the 2026 `AMOCp` time series is unavailable (and `rs-9180655` omits the VEC lag order $k$, deterministic specification, spatial polygon mask, and scaling constant needed to reconstruct `AMOCp` uniquely from raw HadISST1), we compute **model-expected (Asimov) likelihood-ratio approximations** under Ditlevsen et al.'s published Table 1 MLE rather than empirical data CIs.

In Methods (p. 12), Ditlevsen et al. write verbatim:
> *"Confidence intervals are likelihood based. For each parameter, the other parameters are fixed at their estimated values, and the likelihood function is calculated as a function of the relevant parameter in a neighbourhood around the estimate. The boundaries for the confidence intervals are then found as the two points where two times the log-likelihood equals the maximum minus the relevant quantile (66% or 90%) of the $\chi$-square distribution with one degree of freedom."*

Fixing the four nuisance parameters $\eta = (A, m, \lambda_0, \sigma^2)$ defines a **slice likelihood** $\ell_{\mathrm{slice}}(\beta) = \ell(\beta, \hat\eta)$, not the profile likelihood $\ell_{\mathrm{prof}}(\beta) = \max_\eta \ell(\beta, \eta)$. Letting $\mathcal{I}(\theta)$ denote the full $5\times 5$ Fisher information matrix partitioned into $(\beta, \eta)$, the asymptotic variance of $\hat\beta$ from the slice likelihood is $(\mathcal{I}_{\beta\beta})^{-1}$, whereas valid profile/joint inference obeys the Schur-complement variance:
$$\mathrm{Var}_{\mathrm{prof}}(\hat\beta) = \bigl(\mathcal{I}^{-1}\bigr)_{\beta\beta} = \Bigl(\mathcal{I}_{\beta\beta} - \mathcal{I}_{\beta\eta}\,\mathcal{I}_{\eta\eta}^{-1}\,\mathcal{I}_{\eta\beta}\Bigr)^{-1} = \mathrm{VIF}_\beta \cdot (\mathcal{I}_{\beta\beta})^{-1}, \qquad \mathrm{VIF}_\beta = \frac{1}{1 - R^2_{\beta\mid\eta}} \ge 1.$$
Consequently, a nominal $(1-\alpha)$ two-sided slice CI with critical value $z_{\alpha/2} = \sqrt{\chi^2_1(1-\alpha)}$ achieves model-expected asymptotic coverage $C_{\mathrm{true}} = 2\Phi(z_{\alpha/2}/\sqrt{\mathrm{VIF}_\beta}) - 1$.

#### 1.2 Full 5-Parameter Discrete Monthly Strang-Splitting Expected Profile (Including $\sigma^2$) and Continuous-Time Bijection
For Ditlevsen et al.'s discrete monthly ($\Delta = 1/12\text{ yr}$) Strang-splitting pseudo-log-likelihood (Eqs. 15–17 of `rs-9180655`):
$$-\ell_n(\beta, A, m, \lambda_0, \sigma^2) = \frac{n}{2}\ln\sigma^2 + \frac{1}{2}\sum_{i=1}^n \ln\tilde\omega_i + \frac{1}{2\sigma^2}\sum_{i=1}^n \frac{Z_i^2}{\tilde\omega_i} + 2\sum_{i=1}^n \ln\!\left(1 - A\frac{\Delta}{2}(Y_i - \mu_i)\right),$$
where $\tilde\omega_i = (1 - e^{-2\alpha_i\Delta})/(2\alpha_i)$, $\alpha_i = 2\sqrt{A|\lambda_{i-1}|}$, $\mu_i = m + \sqrt{|\lambda_{i-1}|/A}$, and $Z_i = (\phi^{(2)}_{\Delta/2})^{-1}(Y_i) - e^{-\alpha_i\Delta}\phi^{(2)}_{\Delta/2}(Y_{i-1}) - \mu_i(1 - e^{-\alpha_i\Delta})$. Taking expectation under the Table 1 MLE transition distribution $\mathbb{P}_{\hat\theta}$ and maximizing analytically over $\sigma^2$ yields the closed-form concentrated expected variance (the population counterpart of Eq. 17):
$$\sigma^{2*}(\beta, A, m, \lambda_0) = \frac{1}{n}\sum_{i=1}^n \frac{\mathbb{E}_{\hat\theta}[Z_i(\beta, A, m, \lambda_0)^2]}{\tilde\omega_i(\beta, A, m, \lambda_0)},$$
reducing the 5-parameter expected profile negative log-likelihood to $\mathbb{E}_{\hat\theta}[-\ell_n^{\mathrm{conc}}] = \frac{n}{2}(1 + \ln\sigma^{2*}) + \frac{1}{2}\sum_i \ln\tilde\omega_i + 2\sum_i \mathbb{E}_{\hat\theta}[\ln(1 - A\frac{\Delta}{2}(Y_i - \mu_i))]$. We evaluate all expectations deterministically (zero Monte Carlo noise) by evolving the non-Gaussian marginal density $p(y, t)$ via the positivity-preserving Chang–Cooper discretization of $\partial_t p = -\partial_x(fp) + \frac{\sigma^2}{2}\partial_{xx} p$ over 1870–2025 (survival mass $> 0.99999$ at 2025) and integrating each Strang transition over $(Y_{i-1}, W_i)$ using the unbinned spatial grid on active support paired with 7-point Gauss–Hermite quadrature in $W_i \sim \mathcal{N}(0, 1)$ across 62 monthly strata (verified to $<0.05\%$ against 124 strata, with expected score $<10^{-6}$ in all five components at $\hat\theta$).

Independently, introducing $Z = x - \hat m$ and $\delta m = m - \hat m$ establishes an algebraic bijection onto a 4-parameter linear drift basis:
$$f(Z, u_t; \theta) = c_2 Z^2 + c_1 Z + c_0 + c_u u_t, \qquad \begin{cases} c_2 = -A < 0, & c_1 = 2A\delta m, \\ c_0 = -A(\delta m)^2 - \lambda_0, & c_u = \lambda_0 / \ln\beta, \end{cases}$$
whose continuous-time expected Girsanov log-likelihood ratio at fixed $\sigma^2 = \hat\sigma^2$ is the quadratic form $2 D_{\mathrm{KL}}(\mathbb{P}_{\hat\theta} \,\|\, \mathbb{P}_\theta) = (c - c_{\hat\theta})^\top G_{\mathrm{FP}} (c - c_{\hat\theta})$ with $G_{\mathrm{FP}} = \frac{1}{\hat\sigma^2}\int_{1870}^{2025}\mathbb{E}_{\hat\theta}[\phi(Z_t, u_t)\phi(Z_t, u_t)^\top]\,dt$, $\phi = (Z^2, Z, 1, u)^\top$.

Both formulations closely agree: the $5\times 5$ discrete Strang Fisher matrix gives $\mathrm{VIF}_\beta = 62.4$ ($\sqrt{\mathrm{VIF}_\beta} = 7.90\times$, matching the $4\times 4$ fixed-$\sigma^2$ block $62.4$ and CT-FP $63.5$, $7.97\times$), because $\mathrm{Corr}(\hat\beta, \hat\sigma^2) = +0.0045$ ($\mathrm{VIF}_{\sigma^2} = 1.2$, $1.11\times$). Maximizing over $(A, m, \lambda_0, \sigma^2)$ yields $2\Delta\mathbb{E}[\ell_{\mathrm{prof}}] = 0.0459, 0.0410$ at $653.4, 798.7\text{ ppm}$ (vs. slice $2.709, 2.703$) and $2\Delta\mathbb{E}[\ell_{\mathrm{OU}}] = 2.395 < 2.706$ ($\sigma^{2*} = 22.512$, vs. fixed-$\sigma^2$ $2.396$ and CT-FP $2.359$) in the non-tipping linear OU limit ($A \to 0, [\mathrm{CO}_2]_c \to +\infty$). Thus the model-expected 66% profile interval is $[538.5, 2332.1]\text{ ppm}$ (CT-FP $[537.9, 2390.1]\text{ ppm}$) and the 90% model-expected profile interval is $[486.5\text{ ppm}, +\infty)$ (CT-FP $[485.9\text{ ppm}, +\infty)$). Forward Fokker–Planck integration from 2025 to 2200 using Meinshausen et al. (2020, Table 5) SSP $\mathrm{CO}_2(t)$ trajectories at the 5-parameter profile-optimized $(A^*, m^*, \lambda_0^*, \sigma^{2*})$ yields the intervals in Part A and Section 1D.

#### 1.3 Proof of Theorem 2 (Monostable Cubic Non-Identifiability)
Write $\epsilon_t = X_t - \mu_t$, where $\mu_t = \hat m + \sqrt{|\lambda_t|/\hat A}$ and $\alpha_t = 2\sqrt{\hat A|\lambda_t|}$. In these coordinates, the quadratic fold drift is $f_{\mathrm{fold}}(X_t, t) = -\alpha_t \epsilon_t - \hat A \epsilon_t^2$. Compare against the globally monostable cubic SDE:
$$f_{\mathrm{mono}}(X_t, t) = -\alpha_t \epsilon_t - \hat A\,\mathbb{E}_{\hat\theta}[\epsilon_t^2] - c_3 \epsilon_t^3 \qquad (c_3 > 0),$$
which has a unique globally attracting fixed point for all $t \in [1870, 2025]$ and, when $\alpha(u)$ smoothly saturates above $u_{\max} = \ln(426/280)$ at any positive floor $\alpha_{\min} > 0$, has identically zero tipping probability for all future $[\mathrm{CO}_2]$. Over 1870–2025, $\Delta f = f_{\mathrm{fold}} - f_{\mathrm{mono}} = -\hat A(\epsilon_t^2 - \mathbb{E}[\epsilon_t^2]) + c_3\epsilon_t^3$. Evaluating the Girsanov KL divergence with the Chang–Cooper Fokker–Planck density $p(x,t)$ at $c_3 = 10^{-4}$ gives:
$$D_{\mathrm{KL}}(\mathbb{P}_{\mathrm{fold}} \,\|\, \mathbb{P}_{\mathrm{mono}}) = \frac{1}{2\hat\sigma^2}\int_{1870}^{2025}\mathbb{E}_{\hat\theta}\!\left[\Delta f(X_t, t)^2\right] dt = 0.5909\text{ nats}.$$
By the Bretagnolle–Huber inequality, $\mathrm{TV}(\mathbb{P}_{\mathrm{fold}}, \mathbb{P}_{\mathrm{mono}}) \le \sqrt{1 - \exp(-D_{\mathrm{KL}})} = 0.6679$, so any hypothesis test separating the fold from the globally monostable cubic process from one 1870–2025 trajectory has minimum Bayes error $\frac{1}{2}(1 - \mathrm{TV}) \ge 16.6\%$.

---

### 2. Observation-Constrained Hierarchical Bayesian Emergent Constraint on the 24-Model CMIP6 $B_{\mathrm{surf}}$ Ensemble + GrIS Meltwater

#### 2.1 Onset Criterion and 24-Model Regression Structure
Following van Westen et al. (2024 `arXiv:2407.19909` Eq. 3b, p. 15; 2025 JGR Eq. 5), the annual-sum North Atlantic ($40^\circ\text{N}\text{--}60^\circ\text{N}$) surface buoyancy input is:
$$B_{\mathrm{surf}} = \frac{g\alpha}{\rho_0 C_p} Q_{\mathrm{heat}} + \beta g S_{\mathrm{surf}} Q_{\mathrm{fresh}} = B_{\mathrm{surf}}^T + B_{\mathrm{surf}}^S \quad [\mathrm{J\,kg^{-1}\,yr^{-1}}],$$
where a sign change from $B_{\mathrm{surf}} < 0$ (net winter surface buoyancy loss sustaining deep-water isopycnal outcropping) to $B_{\mathrm{surf}} > 0$ marks the loss of adiabatic North Atlantic Deep Water pathways ($\Psi_{\mathrm{NADW}} \to 0$) and collapse onset—validated in van Westen et al. (2025 JGR, Sec. 4.2) against extended-to-2300 CMIP6 collapses in Drijfhout et al. (2025).

From the complete 24-model CMIP6 dataset in `arXiv:2407.19909` Table S1 (p. 30; means $B_{\mathrm{surf},0} = -0.141\text{ J kg}^{-1}$, $\mathrm{AMOC}_0 = 15.2\text{ Sv}$, $\Delta B_{245} = 0.25$, $\Delta B_{585} = 0.37\text{ J kg}^{-1}$), univariate regressions reproduce the published $R^2(B_0, F_{\mathrm{ovS}}) = 0.657$ and $R^2(B_0, \mathrm{AMOC}) = 0.687$. Combining both observable ocean-state predictors in a joint linear model yields:
$$B_{\mathrm{surf},0} = 0.1970 - 0.4798\,F_{\mathrm{ovS},0} - 0.0221\,\mathrm{AMOC}_0 + \varepsilon_0, \qquad R^2 = 0.845, \quad s_0 = 0.0660\text{ J kg}^{-1}.$$
Because CMIP6 $B_{\mathrm{surf}}$ remains nearly constant prior to year 2000 ($\Delta T_{2000} \approx 0.70\text{ K}$) due to historical aerosol compensation and increases linearly with post-2000 warming thereafter, we diagnose each model's post-2000 buoyancy-warming sensitivity from its Table S1 $+3^\circ\mathrm{C}$ value as $\kappa_{\mathrm{post}} = (B_{\mathrm{surf}}(+3^\circ\mathrm{C}) - B_{\mathrm{surf},0}) / (3.0 - 0.7)\text{ J kg}^{-1}\text{ K}^{-1}$. Contrary to the assumption of mean-state independence, $\kappa_{\mathrm{post}}$ correlates positively with $\mathrm{AMOC}_0$ ($R^2 = 0.442$, slope $+0.0080\text{ J kg}^{-1}\text{ K}^{-1}\text{ Sv}^{-1}$, $s_\kappa = 0.0354$) because stronger overturning supplies more heat to $40^\circ\text{--}60^\circ\mathrm{N}$. Leave-one-model-out cross-validation (LOMOCV) across all 24 models yields $R^2_{\mathrm{LOO}}(B_0) = 0.798$ ($\mathrm{RMSE} = 0.0703$ vs. raw SD $0.1599\text{ J kg}^{-1}$) and out-of-sample binary sign-change accuracies of **$87.5\%$** ($\mathrm{BSS} = +0.464$) on SSP2-4.5 and **$91.7\%$** ($\mathrm{BSS} = +0.384$) on SSP5-8.5.

#### 2.2 Observational Conditioning and Physical Greenland Meltwater Buoyancy Forcing
To quantify observational structural uncertainty transparently, we contrast two empirical priors for $B_{\mathrm{surf}}(2000)$:
- **(A) Indirect Ocean-State Emergent Constraint:** Posterior predictive Student-$t_{21}$ draw from $(F_{\mathrm{ovS}}^{\mathrm{obs}} \sim \mathcal{N}(-0.15, 0.09^2)\text{ Sv},\, \mathrm{AMOC}^{\mathrm{obs}} \sim \mathcal{N}(16.9, 1.2^2)\text{ Sv})$ conditioned on the physically observed negative present-day buoyancy state ($B_{\mathrm{surf}}(2000) < 0$), giving $B_{\mathrm{surf}}(2000) = -0.127 \pm 0.074\text{ J kg}^{-1}$.
- **(B) Direct Reanalysis Buoyancy Constraint:** SODA3.15.2 (1980–2022, mean AMOC $16.8\text{ Sv}$; `arXiv:2407.19909` p. 8) directly yields $B_{\mathrm{surf}}(2000) = -0.230 \pm 0.050\text{ J kg}^{-1}$ (propagating $\pm 0.05\text{ J kg}^{-1}$ reanalysis spread).

Radiative buoyancy gain over 2000–2100 is computed as $\Delta B_{\mathrm{rad}}(\mathrm{SSP}) = \kappa_{\mathrm{post}}(\mathrm{AMOC}^{\mathrm{obs}}) \cdot (\mathrm{GMT}_{2081\text{--}2100}(\mathrm{SSP}) - 0.70)$ using Meinshausen et al. (2020, Table 7) median and 5–95% probabilistic GMSAT distributions (`SSP1-2.6`: $1.6\,[1.0,2.4]$, `SSP2-4.5`: $2.6\,[1.7,3.8]$, `SSP3-7.0`: $3.8\,[2.6,5.7]$, `SSP5-8.5`: $5.0\,[3.3,7.6]\text{ K}$). The missing CMIP6 Greenland Ice Sheet freshwater buoyancy input is computed directly from Eq. (3b) of `arXiv:2407.19909` (p. 15):
$$\Delta B_{\mathrm{surf}}^{\mathrm{GrIS}} = \phi_T f_{\mathrm{NA}}\,\frac{\beta g S_{\mathrm{surf}}\,10^6\,\tau_{\mathrm{yr}}}{A_{\mathrm{NA}}}\,F_{\mathrm{GrIS}} = (1.019\text{ J kg}^{-1}\text{ Sv}^{-1})\,\phi_T f_{\mathrm{NA}} F_{\mathrm{GrIS}},$$
with $\beta = 8\times 10^{-4}\text{ kg g}^{-1}$, $g = 9.8\text{ m s}^{-2}$, $S_{\mathrm{surf}} = 35\text{ g kg}^{-1}$, $\tau_{\mathrm{yr}} = 3.1558\times 10^7\text{ s}$, and $A_{\mathrm{NA}} = 8.5\times 10^{12}\text{ m}^2$ (verified against CESM's $0.45\text{ Sv}$ hosing over $20^\circ\text{--}50^\circ\mathrm{N}$, where $\approx 0.135\text{ Sv}$ falls in $40^\circ\text{--}60^\circ\mathrm{N}$, predicting $B_{\mathrm{surf}}^S = 0.138\text{ J kg}^{-1}$ vs. $47\% \times 0.28 = 0.132\text{ J kg}^{-1}$ in `arXiv:2407.19909` p. 4). Propagating end-of-century GrIS meltwater anomalies $F_{\mathrm{GrIS}}$ spanning ISMIP6 (Goelzer et al. 2020: $32\pm 17\text{ mm}$ SLE under RCP2.6, $90\pm 50\text{ mm}$ under RCP8.5) to coupled CESM2-CISM2 (Mehling et al. 2025: $0.090\text{ Sv}$ total / $0.077\text{ Sv}$ anomaly by 2100 under SSP5-8.5), subpolar delivery fraction $f_{\mathrm{NA}} \sim U[0.5, 1.0]$, and conservative thermal-feedback amplification $\phi_T \sim U[1.0, 1.5]$ (below CESM's quasi-equilibrium $2.13\times$) adds $+0.010, +0.022, +0.038, +0.049\text{ J kg}^{-1}$ across SSP1-2.6 through SSP5-8.5, producing the posterior onset probabilities in Part B.

---

### 3. Proof of Theorem 3 and Unified B-, R-, and N-Tipping Dynamical Hierarchy

#### 3.1 E-CCM 5-Box Competition Criterion ($\gamma_{\mathrm{crit}}$) and Dynamical Commitment Criterion
We implement the 10-ODE (plus salt conservation) CESM-calibrated E-CCM 5-box model (van Westen et al. 2025 ESD `10.5194/esd-16-2063-2025`; van Westen, Börner & Dijkstra 2026 `arXiv:2602.09964`) with thermal restoring $\lambda_a = 3.5\times 10^{-6}\text{ m s}^{-1}$ and polar warming $\Delta T_n^a(t)$ applied identically to $T_n^a$ and $T_s^a$ as specified in `arXiv:2602.09964` Fig. S10. Root continuation reproduces the published saddle-node thresholds: $E_A^1(0^\circ\mathrm{C}) = 0.48612\text{ Sv}$ and $E_A^1(+5^\circ\mathrm{C}) = 0.34205\text{ Sv}$ (published: $0.486, 0.342\text{ Sv}$), giving linear thermal slope $\lambda_T = 0.02881\text{ Sv K}^{-1}$. With state-dependent evaporation coupling $E_A(t) = \overline{E_A} - \gamma(T_n(t) - T_{n,\mathrm{ref}}) + F_{\mathrm{GrIS}}(t)$ (`arXiv:2602.09964` Fig. 6, pp. 15–16), we reproduce the Fig. 6 rate-tipping benchmark ($\overline{E_A}=0.45\text{ Sv}, \gamma=0.04\text{ Sv K}^{-1}$: $+0.01\text{ K yr}^{-1}$ tracks ON at $q_N = 10.89\text{ Sv}$, while $+0.05\text{ K yr}^{-1}$ undergoes pure R-tipping to $0.00\text{ Sv}$). Because equilibrium subpolar ocean warming scales as $\Delta T_n^{\mathrm{eq}} = \alpha_n \Delta T_n^a$ ($\alpha_n = 0.6322$ at $\overline{E_A} = 0.2309\text{ Sv}$), the net equilibrium distance to the saddle-node changes with warming at rate $(\gamma \alpha_n - \lambda_T) - f_{\mathrm{GrIS}}$, proving Theorem 3a ($\gamma_{\mathrm{crit}} = \lambda_T/\alpha_n = 0.0456\text{ Sv K}^{-1}$).

#### 3.2 Triple Observational Margin Convergence (Theorem 3b) and SSP Commitment Ensembles
At observational ($F_{\mathrm{ovS}} = -0.15\text{ Sv}, \Psi_{26\mathrm{N}} = 16.9\text{ Sv}$):
1. Evaluating van Westen et al. (2025 ESD, Eq. 15, p. 13) yields $F_H^c = \frac{1}{0.86\,c_2(1-c_1)S_0}\bigl(\frac{\Psi_0^2 + c_2(1-c_1)S_0 F_{\mathrm{ovS}}(0) + (n_1+g_1)S_0\Psi_0}{2\Psi_0}\bigr)^2 = 0.2191\text{ Sv}$ (vs. $0.4425\text{ Sv}$ for CESM PI $\Psi_0=16\text{ Sv}, F_{\mathrm{ovS}}=+0.22\text{ Sv}$), with $\partial F_H^c / \partial F_{\mathrm{ovS}}(0) = 0.547$.
2. Root continuation of the Wood et al. (2019, Table 1) 5-box model calibrated to DePreSys 1999–2008 ocean reanalysis yields $q_0 = 16.94\text{ Sv}$ and equilibrium saddle-node $H_{\mathrm{usn}} = 0.2098\text{ Sv}$.
3. Inverting E-CCM's equilibrium $M_{\mathrm{ov}}(\overline{E_A})$ curve at $M_{\mathrm{ov}} = -0.15\text{ Sv}$ yields $\overline{E_A} = 0.2309\text{ Sv}$, simultaneous $q_N = 16.19\text{ Sv}$, and margin $\Delta E_A^c = 0.2553\text{ Sv}$.

We run $N = 1500$-member vectorized E-CCM ensembles from 1950 to 2100 under Meinshausen (2020) Table 7 SSP warming trajectories (polar amplification $c_{\mathrm{pol}} \sim U[1.0, 1.2]$), GrIS meltwater $F_{\mathrm{GrIS}}(t)$, $\gamma \sim U[0, 0.069]\text{ Sv K}^{-1}$ (plus $\gamma=0$ upper bound), and RAPID-calibrated additive freshwater noise $\sigma_E = 0.10\text{ Sv yr}^{1/2}$. **Dynamical commitment onset before 2100** is defined strictly by freezing all external forcings and noise at $t = 2100$ and integrating 300 yr autonomously: a member has begun irreversible collapse iff $q_N(2400) < 2\text{ Sv}$. Comparing against a noise-free twin and a 400-yr slow adiabatic twin cleanly separates B-tipping, R-tipping, and N-tipping. We evaluate both ON-state-admissible observational calibrations: `direct_Mov` ($\Delta E_A^c = 0.255\text{ Sv}$ at mean $F_{\mathrm{ovS}}=-0.15\text{ Sv}$) and `cesm_aligned` ($\Delta E_A^c = 0.075\text{ Sv}$, truncated to $F_{\mathrm{ovS}} > -0.21\text{ Sv}$). Finally, integrating the Wood (2019) DePreSys 5-box model over 100 yr with R. Chapman et al. (2024, Table 1, p. 8) decadal salinity noise matrices $\mathbf{B}$ (`HadGEM3MM`, `CanESM5`, `MPI`) scaled by $\sqrt{3.0/0.71} = 2.055$ to match RAPID variance ($3.0\text{ Sv}^2$) under high-end $H_{\mathrm{GrIS}} = 0.09\text{ Sv}$ yields $P(q < 5\text{ Sv}) = 0.00\%$ across all three noise matrices, confirming that freshwater forcing + noise alone (without transient thermal stratification) gives a $< 0.1\%$ lower bound.

---

### 4. Proof of Theorem 4 and Full `[360, 460] ppm` PlaSim-LSG Sensitivity Analysis

For any transition with onset time $T_{\mathrm{onset}}$ and weak-state arrival time $T_{\mathrm{arr}} = T_{\mathrm{onset}} + \tau_{\mathrm{lag}}$ where $\tau_{\mathrm{lag}} \ge 0$, conditioning on $T_{\mathrm{onset}}$ yields:
$$P(T_{\mathrm{arr}} \le 2100) = \int_0^{2100} P(\tau_{\mathrm{lag}} \le 2100 - t \mid T_{\mathrm{onset}} = t)\,dF_{\mathrm{onset}}(t) \le \int_0^{2100} dF_{\mathrm{onset}}(t) = P(T_{\mathrm{onset}} \le 2100).$$

In PlaSim-LSG, Cini et al. (2026, Table 1, p. 7) define the target state as `< 9.4 Sv` (weak-state arrival, explicitly noting on p. 5 that reaching `< 9.4 Sv` is distinct from onset and from final OFF `< 6 Sv`). Model-free evidence directly within Cini et al. Table 1 demonstrates a centennial transit delay: under constant $\mathrm{CO}_2$, 150-yr TAMS probabilities ($1.3\%$ at $500\text{ ppm}$, $7.5\%$ at $600\text{ ppm}$) correspond to mean ghost-state escape times $\bar\tau = -150/\ln(1-p) = 11{,}463\text{ yr}$ and $1{,}924\text{ yr}$; under SSP forcing, SSP5-8.5 reaches $1135.2\text{ ppm}$ by 2100 yet has $P_{\mathrm{TAMS}}(<2100) = 4.10\times 10^{-5}$, whereas SSP4-6.0 by 2200 ($783.9\text{ ppm}$, $351.3\text{ ppm}$ lower) reaches $3.69\times 10^{-2}$ ($900\times$ higher), SSP2-4.5 by 2200 ($643.1\text{ ppm}$, $492.1\text{ ppm}$ lower) reaches $2.20\times 10^{-2}$ ($537\times$ higher), and constant $500\text{ ppm}$ over 150 yr reaches $1.30\times 10^{-2}$ ($317\times$ higher). Integrating an instantaneous quasi-steady chaotic-crisis power-law hazard $h(C) = A(C - C_c)^\gamma$ fitted to constant $500$ and $600\text{ ppm}$ over SSP5-8.5 gives $P(<2100) = 29.3\%$ ($C_c = 360\text{ ppm}$, $\gamma = 3.31$), $21.0\%$ ($400\text{ ppm}$), $15.3\%$ ($430\text{ ppm}$), and $10.3\%$ ($460\text{ ppm}$, $\gamma = 1.42$)—$2{,}514\times$ to $7{,}151\times$ higher than Cini et al.'s $4.10\times 10^{-5}$—proving that a zero-lag equilibrium escape rate cannot reproduce the pre-2100 suppression and that finite-time dynamical transit delay is essential.

Börner et al. (2025/2026, `arXiv:2504.20002` Sec. V, p. 17) tested only three constant-$\mathrm{CO}_2$ levels ($285, 360, 460\text{ ppm}$) and placed the boundary crisis only somewhere within $\mathrm{CO}_{2,c} \in [360, 460]\text{ ppm}$. Interpolating Meinshausen et al. (2020, Table 5) across the entire $[360, 460]\text{ ppm}$ bracket maps $\mathrm{CO}_{2,c}$ to a $37.3\text{ yr}$ window of crisis-crossing dates $t_c$ under SSP5-8.5 ($[1994.4, 2031.7]$) and shows how two-point lag fits to Cini et al.'s SSP5-8.5 quantiles at 2150 ($20.5\%$) and 2200 ($95.5\%$) depend sensitively on both $t_c$ and the assumed tail family:

| $\mathrm{CO}_{2,c}$ (ppm) | $t_c$ (SSP5-8.5) | $t_c$ (SSP4-6.0) | $t_c$ (SSP2-4.5) | Median lag (LN, yr) | $P_{\mathrm{LN}}(<2100)$ [vs. $4.10\times 10^{-5}$] | $P_{\mathrm{Gamma}}(<2100)$ [vs. Cini] | $P_{\mathrm{Normal}}(<2100)$ | $P_{\mathrm{Weibull}}(<2100)$ |
|---|---|---|---|---|---|---|---|---|
| **360** | 1994.4 | 1994.4 | 1994.4 | 170.4 | $7.50\times 10^{-6}$ ($5.5\times$ low) | $3.61\times 10^{-5}$ ($1.1\times$ low) | $4.14\times 10^{-4}$ | $6.11\times 10^{-3}$ |
| **380** | 2005.1 | 2005.1 | 2005.1 | 159.7 | $4.92\times 10^{-6}$ ($8.3\times$ low) | $2.85\times 10^{-5}$ ($1.4\times$ low) | $4.14\times 10^{-4}$ | $5.56\times 10^{-3}$ |
| **400** | 2015.0 | 2015.0 | 2015.0 | 149.6 | $3.04\times 10^{-6}$ ($13.5\times$ low) | $2.19\times 10^{-5}$ ($1.9\times$ low) | $4.14\times 10^{-4}$ | $5.00\times 10^{-3}$ |
| **420** | 2021.8 | 2022.3 | 2022.1 | 142.8 | $2.06\times 10^{-6}$ ($19.9\times$ low) | $1.77\times 10^{-5}$ ($2.3\times$ low) | $4.14\times 10^{-4}$ | $4.59\times 10^{-3}$ |
| **440** | 2027.1 | 2028.7 | 2028.6 | 137.4 | $1.45\times 10^{-6}$ ($28.4\times$ low) | $1.47\times 10^{-5}$ ($2.8\times$ low) | $4.14\times 10^{-4}$ | $4.26\times 10^{-3}$ |
| **460** | 2031.7 | 2034.6 | 2034.9 | 132.7 | $1.02\times 10^{-6}$ ($40.3\times$ low) | $1.22\times 10^{-5}$ ($3.4\times$ low) | $4.14\times 10^{-4}$ | $3.96\times 10^{-3}$ |

*(Under SSP1-2.6, $\mathrm{CO}_2$ crosses $[360, 460]\text{ ppm}$ during $[1994.4, 2040.4]$, briefly peaks at $471.0\text{ ppm}$ in 2075, and returns to $445.6\text{ ppm}$ by 2100.)* Because two-point extrapolation from $(2150, 2200)$ into the far left tail at $2100$ varies over $3.5+$ orders of magnitude across families—and under the lognormal fit remains $5.5\times$ to $40.3\times$ below $4.10\times 10^{-5}$ across the entire $[360, 460]\text{ ppm}$ bracket—we withdraw the claim that such a lag fit quantitatively reconciles Börner et al. and Cini et al.'s $4.10\times 10^{-5}$ figure.

## Verification

Executed `python3 -W error /workspace/submission/PC-006311/verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network, zero external file reads, zero warnings, exit code `0`, runtime `35.46 s`):

```text
==============================================================================
PC-006311 VERIFICATION SUITE (REVISED)
==============================================================================

[SECTION 1] Theorems 1 & 2: Model-Expected Audit of Ditlevsen et al. (2026)
------------------------------------------------------------------------------
  1A. Model-Expected 5x5 Discrete Strang Fisher (incl. sigma^2) vs 4x4 CT-FP:
    beta: Table1 90%-hw=0.2600 vs Strang-slice=0.2534 | Strang-5x5 sqrt(VIF)= 7.90x (VIF=  62.4, 4x4=  62.4) | CT-FP sqrt(VIF)= 7.97x (VIF=  63.5)
    A   : Table1 90%-hw=0.0015 vs Strang-slice=0.0015 | Strang-5x5 sqrt(VIF)=44.78x (VIF=2005.7, 4x4=2000.9) | CT-FP sqrt(VIF)=45.18x (VIF=2041.0)
    m   : Table1 90%-hw=0.2450 vs Strang-slice=0.2451 | Strang-5x5 sqrt(VIF)=85.64x (VIF=7334.2, 4x4=7334.1) | CT-FP sqrt(VIF)=86.49x (VIF=7480.3)
    lam0: Table1 90%-hw=0.7400 vs Strang-slice=0.7401 | Strang-5x5 sqrt(VIF)=36.23x (VIF=1312.6, 4x4=1306.5) | CT-FP sqrt(VIF)=36.49x (VIF=1331.8)
    sig2: Table1 90%-hw=2.3300 vs Strang-slice=1.2157 | Strang-5x5 sqrt(VIF)= 1.11x (VIF=   1.2, 4x4=   N/A) | CT-FP N/A (fixed in CT)
    Fisher-inverse Corr(beta, sigma^2) = +0.0045 (near-orthogonal: VIF_beta 5x5=62.42 vs 4x4=62.42)
    Model-expected asymptotic coverage of nominal 66% / 90% slice CI for CO2_c:
      5-param discrete Strang: 9.6% / 16.5% | 4-param CT-FP: 9.5% / 16.4%
  1B. Model-Expected Profile Log-Likelihood Ratio (NOT empirical data CIs):
    Table 1 90% slice bounds (653.4 / 798.7 ppm):
      5-param discrete Strang slice 2*dE[ell] = 2.709 / 2.703 (chi2_90=2.706)
      5-param discrete Strang prof (incl. sigma^2) = 0.0459 / 0.0410 (59x / 66x smaller)
      4-param CT-FP slice = 2.714 / 2.708 | CT-FP prof = 0.0452 / 0.0404
    Non-tipping Linear OU limit (CO2_c -> +inf):
      5-param Strang (sigma^2 profiled): 2*dE[ell] = 2.395 (s2*=22.512) < 2.706
      4-param Strang (sigma^2 fixed):    2*dE[ell] = 2.396 | CT-FP: 2*D_KL = 2.359
    Model-expected 66% profile interval for CO2_c:
      5-param Strang (incl. sigma^2): [538.5, 2332.1] ppm (s2*=22.528, 22.531) | CT-FP: [537.9, 2390.1] ppm
    Model-expected 90% profile interval for CO2_c:
      5-param Strang (incl. sigma^2): [486.5, +infinity) ppm (s2*=22.507; fix s2: 486.5) | CT-FP: [485.9, +infinity) ppm
  1C. Theorem 2 — Girsanov KL vs Globally Monostable Cubic Drift (1870-2025):
    Unshifted (-alpha*eps):            D_KL = 0.8733 nats (2*D_KL = 1.7467)
    Mean-matched cubic (c3=1e-4 > 0):  D_KL = 0.5909 nats (2*D_KL = 1.1817 < 2.706)
    Bretagnolle-Huber TV <= 0.6679  =>  Optimal Bayes error >= 16.6%
  1D. Fokker-Planck SSP Probabilities: Table 1 Slice vs 5-Param Model-Expected Profile (<2100 | <2200):
    SSP1-1.9: MLE= 0.00% | Slice90=[ 0.00%,  0.00%] | ExpProf66=[ 0.00%,  1.16%] | ExpProf90=[ 0.00%, 57.65%] (<2200 MLE=  0.0%)
    SSP1-2.6: MLE= 0.00% | Slice90=[ 0.00%,  0.00%] | ExpProf66=[ 0.00%, 25.60%] | ExpProf90=[ 0.00%, 99.73%] (<2200 MLE=  0.0%)
    SSP2-4.5: MLE= 0.39% | Slice90=[ 0.00%, 13.20%] | ExpProf66=[ 0.00%,100.00%] | ExpProf90=[ 0.00%,100.00%] (<2200 MLE= 25.4%)
    SSP3-7.0: MLE=99.99% | Slice90=[87.42%,100.00%] | ExpProf66=[ 0.00%,100.00%] | ExpProf90=[ 0.00%,100.00%] (<2200 MLE=100.0%)
    SSP5-8.5: MLE=100.00% | Slice90=[100.00%,100.00%] | ExpProf66=[ 0.00%,100.00%] | ExpProf90=[ 0.00%,100.00%] (<2200 MLE=100.0%)

[SECTION 2] CMIP6 24-Model B_surf Emergent Constraint + GrIS Meltwater
------------------------------------------------------------------------------
  2A. Joint Regression B_surf,0 ~ 1 + F_ovS + AMOC: R^2 = 0.845 (univariate: F_ovS 0.657, AMOC 0.687)
      LOMOCV B_surf,0: R^2_LOO = 0.798, RMSE = 0.0703 J/kg (raw SD = 0.1599)
      LOMOCV Sign-Change Classification: SSP2-4.5 Acc=87.5% (BSS=+0.464), SSP5-8.5 Acc=91.7% (BSS=+0.384)
      Post-2000 sensitivity kappa_post ~ 1 + AMOC: R^2 = 0.442, slope = +0.0080 J/kg/K/Sv
  2B. Observational B_surf(2000) Priors: (A) Indirect (F_ovS,AMOC)|B<0 = -0.127+/-0.074 | (B) SODA3.15.2 = -0.230+/-0.050 J/kg
  2C. Observation-Constrained P(B_surf sign-change onset < 2100) [No GrIS -> +GrIS]:
    SSP1-2.6: (B) SODA3.15.2 =   7.5% ->   9.0% | (A) F_ovS+AMOC EC =  43.1% ->  47.3% | dB_rad=+0.109, dB_GrIS=+0.010 J/kg
    SSP2-4.5: (B) SODA3.15.2 =  44.8% ->  52.6% | (A) F_ovS+AMOC EC =  79.5% ->  84.6% | dB_rad=+0.227, dB_GrIS=+0.022 J/kg
    SSP3-7.0: (B) SODA3.15.2 =  79.1% ->  86.0% | (A) F_ovS+AMOC EC =  94.1% ->  96.7% | dB_rad=+0.375, dB_GrIS=+0.038 J/kg
    SSP5-8.5: (B) SODA3.15.2 =  90.5% ->  94.4% | (A) F_ovS+AMOC EC =  97.4% ->  98.8% | dB_rad=+0.519, dB_GrIS=+0.049 J/kg

[SECTION 3] Theorem 3 & Process-Based Dynamical-Stochastic Hierarchy
------------------------------------------------------------------------------
  3A. E-CCM Saddle-Nodes: E_A^1(0C)=0.48612 Sv, E_A^1(+5C)=0.34205 Sv (pub: 0.486, 0.342 Sv)
      Theorem 3a Competition Law: lambda_T=0.02881 Sv/K, alpha_n=0.6322 => gamma_crit=0.0456 Sv/K
      arXiv:2602.09964 Fig. 6 check (bar_E_A=0.45, gamma=0.04): +0.01 K/yr -> 10.89 Sv (ON); +0.05 K/yr -> 0.00 Sv (R-tipped)
  3B. Theorem 3b — Triple Observational Margin Convergence (F_ovS=-0.15 Sv, Psi=16.9 Sv):
      Wood (2019) DePreSys 1999-2008 5-box:       H_usn = 0.2098 Sv (q0 = 16.94 Sv)
      van Westen et al. (2025 ESD Eq. 15):        F_H^c = 0.2191 Sv (CESM PI: 0.4425 Sv; dF_H^c/dF_ovS = 0.547)
      E-CCM 5-box direct M_ov=-0.15 Sv calib:     dE_A^c= 0.2553 Sv (q_N = 16.19 Sv)
      Equilibrium CO2 stabilization in Wood AOGCMs: FAMOUS_B 0.221->0.489 Sv; HadGEM2 0.167->0.375->0.528 Sv
  3C. Observation-Constrained E-CCM Commitment Onset Probabilities (<2100, N=1500):
    [direct_Mov | gam~U[0,0.069], RAPID noise, no GrIS]
      SSP1-2.6: Total=  2.2%  (B=  0.7%, R= 0.1%, N= 1.4%)
      SSP2-4.5: Total=  2.7%  (B=  1.6%, R= 0.1%, N= 1.1%)
      SSP3-7.0: Total=  5.5%  (B=  3.9%, R= 0.3%, N= 1.3%)
      SSP5-8.5: Total=  8.3%  (B=  6.1%, R= 0.7%, N= 1.9%)
    [direct_Mov | gam~U[0,0.069], RAPID noise, +GrIS]
      SSP1-2.6: Total=  2.8%  (B=  1.2%, R= 0.1%, N= 1.5%)
      SSP2-4.5: Total=  4.8%  (B=  3.4%, R= 0.2%, N= 1.3%)
      SSP3-7.0: Total= 12.1%  (B=  9.1%, R= 1.4%, N= 1.7%)
      SSP5-8.5: Total= 18.9%  (B= 15.1%, R= 2.0%, N= 2.2%)
    [direct_Mov | gam=0 (upper B/R bound), +GrIS]
      SSP1-2.6: Total=  2.8%  (B=  2.6%, R= 0.2%, N= 0.0%)
      SSP2-4.5: Total=  9.7%  (B=  9.3%, R= 0.5%, N= 0.0%)
      SSP3-7.0: Total= 29.3%  (B= 26.5%, R= 2.8%, N= 0.0%)
      SSP5-8.5: Total= 53.1%  (B= 47.9%, R= 5.2%, N= 0.0%)
    [cesm_align | gam~U[0,0.069], RAPID noise, +GrIS]
      SSP1-2.6: Total= 28.1%  (B= 16.9%, R= 0.7%, N=11.1%)
      SSP2-4.5: Total= 40.9%  (B= 31.2%, R= 0.7%, N= 9.9%)
      SSP3-7.0: Total= 54.9%  (B= 46.1%, R= 1.7%, N= 8.3%)
      SSP5-8.5: Total= 62.9%  (B= 53.4%, R= 3.1%, N= 8.2%)
    [cesm_align | gam=0 (upper B/R bound), +GrIS]
      SSP1-2.6: Total= 29.9%  (B= 28.9%, R= 1.0%, N= 0.0%)
      SSP2-4.5: Total= 58.7%  (B= 57.9%, R= 0.7%, N= 0.0%)
      SSP3-7.0: Total= 84.3%  (B= 82.8%, R= 1.5%, N= 0.0%)
      SSP5-8.5: Total= 94.3%  (B= 93.1%, R= 1.2%, N= 0.0%)
  3D. Wood (2019) DePreSys + Chapman (2024) RAPID-Scaled Noise (Freshwater-Only Lower Bound):
    HadGEM3MM x RAPID  | H_GrIS=0.09 Sv (100 yr): P(q<5 Sv) =  0.00%, SD(q) = 0.38 Sv
    CanESM5 x RAPID    | H_GrIS=0.09 Sv (100 yr): P(q<5 Sv) =  0.00%, SD(q) = 1.12 Sv
    MPI x RAPID        | H_GrIS=0.09 Sv (100 yr): P(q<5 Sv) =  0.00%, SD(q) = 2.82 Sv

[SECTION 4] Theorem 4: Onset-vs-Arrival Inequality & PlaSim-LSG [360, 460] ppm Sensitivity
------------------------------------------------------------------------------
  4A. Model-Free Direct Delay Evidence in Cini et al. (2026) Table 1:
    Constant-CO2 ghost escape times (150-yr TAMS): 500 ppm (1.3%) -> 11463 yr; 600 ppm (7.5%) -> 1924 yr
    SSP5-8.5 (<2100): CO2(2100)=1135.2 ppm (exceeds 500 ppm in 2039.7), P_TAMS = 4.10e-05
    SSP4-6.0 (<2200): CO2(2200)= 783.9 ppm (-351.3 ppm lower), P_TAMS = 3.69e-02 (900x higher)
    SSP2-4.5 (<2200): CO2(2200)= 643.1 ppm (-492.1 ppm lower), P_TAMS = 2.20e-02 (537x higher)
    Const 500 ppm (150 yr):                                     P_TAMS = 1.30e-02 (317x higher)
  4B. Full [360, 460] ppm Crisis-Bracket Sensitivity (2-pt fit to SSP5-8.5 2150=20.5%, 2200=95.5%):
    CO2_c | t_c(585) | t_c(460) | t_c(245) | Med_LN | P_LN(<2100) [vs Cini] | P_Gam(<2100) [vs Cini] | P_Norm(<2100) | P_Weib(<2100)
      360 |   1994.4 |   1994.4 |   1994.4 |  170.4 |    7.50e-06 ( 5.5x lo) |     3.61e-05 (1.1x lo) |      4.14e-04 |      6.11e-03
      380 |   2005.1 |   2005.1 |   2005.1 |  159.7 |    4.92e-06 ( 8.3x lo) |     2.85e-05 (1.4x lo) |      4.14e-04 |      5.56e-03
      400 |   2015.0 |   2015.0 |   2015.0 |  149.6 |    3.04e-06 (13.5x lo) |     2.19e-05 (1.9x lo) |      4.14e-04 |      5.00e-03
      420 |   2021.8 |   2022.3 |   2022.1 |  142.8 |    2.06e-06 (19.9x lo) |     1.77e-05 (2.3x lo) |      4.14e-04 |      4.59e-03
      440 |   2027.1 |   2028.7 |   2028.6 |  137.4 |    1.45e-06 (28.4x lo) |     1.47e-05 (2.8x lo) |      4.14e-04 |      4.26e-03
      460 |   2031.7 |   2034.6 |   2034.9 |  132.7 |    1.02e-06 (40.3x lo) |     1.22e-05 (3.4x lo) |      4.14e-04 |      3.96e-03
    SSP1-2.6 crosses [360, 460] ppm in [1994.4, 2040.4] (brief peak 471.0 ppm in 2075, 445.6 ppm in 2100)
  4C. Quasi-Steady Crisis Hazard h(C)=A*(C-C_c)^gamma Matched to Const 500 & 600 ppm (Zero Transit Lag):
    C_c=360 ppm (gamma=3.31): SSP5-8.5 P(<2100)= 29.3% ( 7151x Cini), P(<2150)= 99.1%, P(<2200)=100.0% | SSP4-6.0(<2200)=23.7%, SSP2-4.5(<2200)= 8.8%
    C_c=400 ppm (gamma=2.57): SSP5-8.5 P(<2100)= 21.0% ( 5127x Cini), P(<2150)= 89.0%, P(<2200)= 99.9% | SSP4-6.0(<2200)=20.9%, SSP2-4.5(<2200)= 8.6%
    C_c=430 ppm (gamma=2.01): SSP5-8.5 P(<2100)= 15.3% ( 3744x Cini), P(<2150)= 68.5%, P(<2200)= 96.3% | SSP4-6.0(<2200)=18.3%, SSP2-4.5(<2200)= 8.4%
    C_c=460 ppm (gamma=1.42): SSP5-8.5 P(<2100)= 10.3% ( 2514x Cini), P(<2150)= 41.5%, P(<2200)= 72.5% | SSP4-6.0(<2200)=15.3%, SSP2-4.5(<2200)= 8.2%

[SECTION 5] Unified Observation-Constrained SSP Synthesis (<2100)
------------------------------------------------------------------------------
  SSP       | E-CCM B+R+N (+GrIS)    | CMIP6 B_surf (+GrIS)   | Combined Physics Range
  ------------------------------------------------------------------------------------
  SSP1-2.6  |   2.8% -  29.9%       |   9.0% -  47.3%       |   2.8% -  47.3%
  SSP2-4.5  |   4.8% -  58.7%       |  52.6% -  84.6%       |   4.8% -  84.6%
  SSP3-7.0  |  12.1% -  84.3%       |  86.0% -  96.7%       |  12.1% -  96.7%
  SSP5-8.5  |  18.9% -  94.3%       |  94.4% -  98.8%       |  18.9% -  98.8%

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Runtime: 35.46 s
==============================================================================
```

## Sources

Only directly opened and read primary sources are cited (every title, author list, and identifier verified against the opened PDF):

1. **Dijkstra, H. A., & van Westen, R. M. (2026).** *The Probability of an AMOC Collapse Onset in the Twenty-First Century*. Annual Review of Marine Science, 18, 23–46. DOI: `10.1146/annurev-marine-040324-024822` · URL: <https://dspace.library.uu.nl/handle/1874/477914>
2. **Cini, M., Dijkstra, H. A., Jacques-Dumas, V., & Zappa, G. (2026).** *Assessing the probability of CO₂-driven AMOC transitions using a rare event algorithm in PlaSim-LSG*. Journal of Physics: Complexity, 7, 02LT02. DOI: `10.1088/2632-072X/ae6854` · URL: <https://doi.org/10.1088/2632-072X/ae6854>
3. **Ditlevsen, S., Rahbek, A., Damsholt, G. N., & Ditlevsen, P. (2026).** *Estimating the critical level of CO₂ causing a collapse of the Atlantic Meridional Overturning Circulation*. Research Square Preprint (posted 2 April 2026). DOI: `10.21203/rs.3.rs-9180655/v1` · URL: <https://www.researchsquare.com/article/rs-9180655/v1> *(cited ERDA repository <https://www.erda.dk/archives/e3cfe2b5af4a73c148bac99cc6ee333c/published-archive.html> checked directly: HTTP 404 Not Found)*
4. **Dijkstra, H. A., et al. (2026).** *Multi-Stability of the Present-Day Atlantic Meridional Overturning Circulation*. WIREs Climate Change, 17, e70049. DOI: `10.1002/wcc.70049` · URL: <https://doi.org/10.1002/wcc.70049>
5. **van Westen, R. M., Vanderborght, E., Kliphuis, M., & Dijkstra, H. A. (2025).** *Physics-Based Indicators for the Onset of an AMOC Collapse Under Climate Change*. Journal of Geophysical Research: Oceans, 130(8), e2025JC022651. DOI: `10.1029/2025JC022651` · URL: <https://doi.org/10.1029/2025JC022651>
6. **van Westen, R. M., Vanderborght, E. Y. P., Kliphuis, M., & Dijkstra, H. A. (2024).** *Substantial Risk of 21st Century AMOC Tipping even under Moderate Climate Change* (24-model CMIP6 Table S1, Eq. 3b, and SODA3.15.2 diagnostics). arXiv: `2407.19909` · URL: <https://arxiv.org/abs/2407.19909>
7. **van Westen, R. M., Börner, R., & Dijkstra, H. A. (2026).** *Failure to track a stable AMOC state under rapid climate change*. arXiv: `2602.09964` · URL: <https://arxiv.org/abs/2602.09964>
8. **van Westen, R. M., Vanderborght, E., & Dijkstra, H. A. (2025).** *A saddle-node bifurcation may be causing the AMOC collapse in the Community Earth System Model*. Earth System Dynamics, 16, 2063–2085 (E-CCM equations and Eq. 15 reduced model). DOI: `10.5194/esd-16-2063-2025` · URL: <https://doi.org/10.5194/esd-16-2063-2025>
9. **Drijfhout, S., Angevaare, J., Mecking, J. V., van Westen, R. M., & Rahmstorf, S. (2025).** *Shutdown of northern Atlantic overturning after 2100 following deep mixing collapse in CMIP6 projections*. Environmental Research Letters, 20(9), 094062. DOI: `10.1088/1748-9326/adfa3b` · URL: <https://doi.org/10.1088/1748-9326/adfa3b>
10. **Börner, R., Mehling, O., von Hardenberg, J., & Lucarini, V. (2025/2026).** *Global stability of the Atlantic overturning circulation: Edge state, long transients and boundary crisis under CO₂ forcing*. Phil. Trans. R. Soc. A. DOI: `10.1098/rsta.2025.0087` · arXiv: `2504.20002` · URL: <https://arxiv.org/abs/2504.20002>
11. **Wood, R. A., Rodríguez, J. M., Smith, R. S., Jackson, L. C., & Hawkins, E. (2019).** *Observable, low-order dynamical controls on thresholds of the Atlantic meridional overturning circulation*. Climate Dynamics, 53(11), 6815–6834. DOI: `10.1007/s00382-019-04956-1` · URL: <https://centaur.reading.ac.uk/87278/>
12. **Chapman, R., Ashwin, P., Baker, J., & Wood, R. A. (2024).** *Quantifying risk of a noise-induced AMOC collapse from northern and tropical Atlantic Ocean variability* (Table 1 decadal noise matrices and RAPID vs. CMIP6 variance comparison). Environmental Research Communications, 6, 111003. arXiv: `2405.10929` · URL: <https://arxiv.org/abs/2405.10929>
13. **Meinshausen, M., et al. (2020).** *The shared socio-economic pathway (SSP) greenhouse gas concentrations and their extensions to 2500* (Tables 5 & 7). Geoscientific Model Development, 13, 3571–3605. DOI: `10.5194/gmd-13-3571-2020` · URL: <https://gmd.copernicus.org/articles/13/3571/2020/>
14. **Goelzer, H., et al. (2020).** *The future sea-level contribution of the Greenland ice sheet: a multi-model ensemble study of ISMIP6*. The Cryosphere, 14, 3071–3096. DOI: `10.5194/tc-14-3071-2020` · URL: <https://tc.copernicus.org/articles/14/3071/2020/>
15. **Mehling, O., Bellomo, K., Fabiano, F., Devilliers, M., Petrini, M., Corti, S., & von Hardenberg, J. (2025).** *Limited impact of Greenland meltwater on abruptness and reversibility of future Atlantic overturning changes*. arXiv: `2509.24858` · URL: <https://arxiv.org/abs/2509.24858>
16. **Ben-Yami, M., Morr, A., Bathiany, S., & Boers, N. (2024).** *Uncertainties too large to predict tipping times of major Earth system components from historical data*. Science Advances, 10(31), eadl4841. DOI: `10.1126/sciadv.adl4841` · arXiv: `2309.08521` · URL: <https://arxiv.org/abs/2309.08521>
17. **Morr, A., Ben-Yami, M., Groenke, B., Schötz, C., Cotronei, A., Myrvoll-Nilsen, E., Bathiany, S., Rypdal, M., & Boers, N. (2026).** *Extrapolation from historical data cannot reliably predict the time of a potential AMOC collapse*. arXiv: `2604.20341` · URL: <https://arxiv.org/abs/2604.20341>

## Comparison with known results

1. **Versus Ditlevsen et al. (2026, `rs-9180655` Table 1):** Ditlevsen et al. reported narrow 90% CIs (`653.4–798.7 ppm`) yielding sharp 21st-century tipping probabilities (`SSP1-2.6: 0% [0–0%]`, `SSP2-4.5: 0.55% [0–13.4%]`, `SSP3-7.0: 100% [87.0–100%]`, `SSP5-8.5: 100% [100–100%]`). Because the cited ERDA repository (`e3cfe2b5af4a73c148bac99cc6ee333c`) returns HTTP 404, Theorem 1 evaluates **model-expected (Asimov) approximations rather than empirical confidence intervals obtained from the `AMOCp` data**: maximizing the expected 5-parameter discrete monthly Strang-splitting log-likelihood over all four nuisances $(A, m, \lambda_0, \sigma^2)$ (including $\sigma^2$) shows that Ditlevsen et al.'s fixed-nuisance slices suffer $\mathrm{VIF}_\beta = 62.4$ ($9.6\%$–$16.5\%$ model-expected asymptotic coverage), explains why their own Fig. 3h joint-re-estimation simulation study spans `<500` to `>10,000 ppm`, and gives an unbounded-above 90% model-expected profile approximation (`[486.5 ppm, +∞)`), expanding their model-expected SSP2-4.5/3-7.0/5-8.5 intervals to `[0%, 100%]`. Theorem 2 extends the cubic-vs.-quadratic critique of Morr et al. (2026, `arXiv:2604.20341`) from DD23 to the $\log[\mathrm{CO}_2]$-forced model via a Chang–Cooper Fokker–Planck Girsanov bound ($D_{\mathrm{KL}} = 0.5909\text{ nats}$, Bayes error $\ge 16.6\%$).
2. **Versus Cini et al. (2026, `ae6854` Table 1) & Börner et al. (2025/2026, `arXiv:2504.20002`):** Cini et al. estimated SSP5-8.5 probability $<2100$ as $4.10\times 10^{-5}$ (rising to $20.5\%$ by 2150 and $95.5\%$ by 2200) using the fixed weak-state arrival threshold `<9.4 Sv` without Greenland meltwater. Rather than claiming a quantitative reconciliation of $4.10\times 10^{-5}$ via a two-point lag fit from $2031.7$ (claim withdrawn), Theorem 4 proves the distribution-free onset-vs.-arrival inequality, documents model-free centennial delay ratios directly inside Cini et al. Table 1 (`SSP4-6.0 <2200` is $900\times$ higher than `SSP5-8.5 <2100` despite $351.3\text{ ppm}$ lower $\mathrm{CO}_2$), and maps the full `[360, 460] ppm` boundary-crisis bracket of Börner et al. ($t_c \in [1994.4, 2031.7]$, median lognormal lag $132.7\text{--}170.4\text{ yr}$), showing that 2-point tail extrapolations span $1.02\times 10^{-6}$ to $6.11\times 10^{-3}$ across families (with Lognormal $5.5\times\text{--}40.3\times$ below $4.10\times 10^{-5}$). This clarifies qualitatively why Cini et al.'s weak-state arrival probability is not directly comparable to pre-2100 physical onset probabilities (`18.9%–94.3%` in E-CCM; `94.4%–98.8%` in $B_{\mathrm{surf}}$).
3. **Versus van Westen et al. (2025 JGR) & Drijfhout et al. (2025 ERL):** van Westen et al. reported unweighted, ice-sheet-free CMIP6 $B_{\mathrm{flux}}$ counts of `64%` (`16/25`) under SSP2-4.5 and `88%` (`22/25`) under SSP5-8.5; Drijfhout et al. reported extended-run shutdown fractions of `21%` (SSP1-2.6), `30%` (SSP2-4.5), and `67%` (SSP5-8.5) by 2300. Our LOMOCV-validated hierarchical Bayesian emergent constraint ($R^2 = 0.845, R^2_{\mathrm{LOO}} = 0.798$) corrects historical $(F_{\mathrm{ovS}}, \mathrm{AMOC}, B_{\mathrm{surf},0})$ biases, incorporates physical Greenland meltwater surface buoyancy ($+0.010$ to $+0.049\text{ J kg}^{-1}$), extends predictions to all four SSPs, and reveals why SODA3.15.2 (`9.0% / 52.6% / 86.0% / 94.4%`) sits systematically below indirect $(F_{\mathrm{ovS}}, \mathrm{AMOC})$ regression (`47.3% / 84.6% / 96.7% / 98.8%`).
4. **Versus van Westen, Börner & Dijkstra (2026, `arXiv:2602.09964`) & Wood (2019) / R. Chapman et al. (2024):** While `arXiv:2602.09964` demonstrated rate-induced tipping in E-CCM at $\overline{E_A}=0.45\text{ Sv}$ and R. Chapman et al. (2024) quantified freshwater-only noise-induced tipping in 3-box models, our Theorem 3 derives the equilibrium competition boundary $\gamma_{\mathrm{crit}} = 0.0456\text{ Sv K}^{-1}$, establishes triple observational convergence on the pre-industrial freshwater margin ($0.210\text{--}0.255\text{ Sv}$), and delivers observation-constrained B-, R-, and N-tipping commitment onset ensembles across all four SSPs with interactive GrIS meltwater and RAPID-scaled variability (`2.8–29.9%` SSP1-2.6, `4.8–58.7%` SSP2-4.5, `12.1–84.3%` SSP3-7.0, `18.9–94.3%` SSP5-8.5).
