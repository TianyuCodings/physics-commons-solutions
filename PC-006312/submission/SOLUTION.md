## Result

We establish four proved analytical theorems governing how spatial surface freshwater flux and salinity biases shift the AMOC multistable coexistence region $[H_{\mathrm{off}}, H_{\mathrm{on}}]$ and hysteresis width $W = H_{\mathrm{on}} - H_{\mathrm{off}}$ in published GCM-calibrated low-order frameworks (the Wood et al. 2019 / Alkhayuon et al. 2019 / Chapman et al. 2024 5-box global ocean model, the CESM-calibrated 5-box E-CCM of van Westen et al. 2024b, 2025, and the CESM-calibrated reduced Atlantic freshwater-budget model of van Westen, Vanderborght & Dijkstra 2025), and apply them—with zero invented parameters—across **10 calibrated dynamical models** (9 coupled AOGCM/reanalysis 5-box calibrations + CESM E-CCM, plus raw Table S3 baselines for CMIP6 `HadGEM3-GC3.1-LL/MM`) and **39 CMIP6 coupled models + HR-CESM + LR-CESM** (van Westen & Dijkstra 2024, Table A1) to quantify how far the coexistence boundaries move under climatological coupled-model biases:

1. **Multi-model magnitude of coexistence-boundary shifts under CMIP-scale climatological biases (calibrated coupled-model bounds):**
   - **39-model CMIP6 ensemble vs. GLORYS12V1 Reanalysis ($\Psi_0 = 16.3\text{ Sv}, F_{\mathrm{ovS}} = -0.10\text{ Sv}$):** The CMIP6 ensemble is **bimodally biased** rather than uniformly over-stable:
     - **All 39 CMIP6 models:** mean upper saddle-node shift $\Delta F_H^c = +0.104\text{ Sv}$ (243-point feedback-parameter range $[+0.080, +0.124]\text{ Sv}$; median $+0.069\text{ Sv}$, IQR $[-0.075, +0.244]\text{ Sv}$, full range $[-0.228, +0.570]\text{ Sv}$); mean $F_{\mathrm{ovS}}=0$ bistability-onset shift $\Delta F_H^{(0)} = +0.194\text{ Sv}$ (median $+0.209\text{ Sv}$, IQR $[+0.037, +0.368]\text{ Sv}$); mean reduced-budget width shift $\Delta W_{\mathrm{red}} = -0.090\text{ Sv}$.
     - **26 positive-$F_{\mathrm{ovS}}$-biased CMIP6 models ($F_{\mathrm{ovS}} \ge -0.05\text{ Sv}$, mean AMOC $17.4\text{ Sv}$):** systematically **over-stabilized**, with mean $\Delta F_H^c = +0.213\text{ Sv}$ (median $+0.203\text{ Sv}$, IQR $[+0.074, +0.371]\text{ Sv}$, feedback-parameter range $[+0.160, +0.272]\text{ Sv}$) and mean $\Delta F_H^{(0)} = +0.316\text{ Sv}$ (feedback range $[+0.249, +0.367]\text{ Sv}$), with 22/39 models having $F_{\mathrm{ovS}} > 0$ ($F_H^{(0)} > 0$, monostable under the $F_{\mathrm{ovS}} > 0$ overturning-feedback criterion relative to the bistable GLORYS12V1 baseline $F_H^{(0)} = -0.131\text{ Sv}$).
     - **13 realistic-$F_{\mathrm{ovS}}$ CMIP6 models ($F_{\mathrm{ovS}} < -0.05\text{ Sv}$, mean AMOC $12.6\text{ Sv}$):** achieve realistic $F_{\mathrm{ovS}}$ via **error cancellation** (weak AMOC and too-saline AAIW offsetting too-fresh ASW and too-saline NADW), shifting their upper collapse boundary **too close** by mean $\Delta F_H^c = -0.114\text{ Sv}$ (IQR $[-0.168, -0.066]\text{ Sv}$).
   - **Quadratic Shapley water-mass decomposition across 39 CMIP6 models (proved algebraic identity for the reduced budget):** Too-fresh Atlantic Surface Water (ASW, sourced from Indian Ocean freshening / Agulhas leakage) contributes mean **$+0.099\text{ Sv}$** (median $+0.078\text{ Sv}$, up to $+0.390\text{ Sv}$) and too-saline North Atlantic Deep Water (NADW, subpolar North Atlantic flux bias) contributes mean **$+0.054\text{ Sv}$** (median $+0.052\text{ Sv}$, up to $+0.299\text{ Sv}$), for a combined $+0.153\text{ Sv}$ over-stabilization ($+0.214\text{ Sv}$ in the 26 positive-biased models). However, underestimated/too-saline Antarctic Intermediate Water (AAIW) contributes mean **$-0.044\text{ Sv}$** (median $-0.052\text{ Sv}$), **masking $\approx 29\%$ of the combined ASW+NADW bias**.
   - **Direct diagnosed surface freshwater flux bias analysis in 5 pre-industrial coupled AOGCMs (`FAMOUS_A`, `FAMOUS_B`, `HadGEM2-AO` from Wood et al. 2019 Table 1; CMIP6 `HadGEM3-GC3.1-LL`, `HadGEM3-GC3.1-MM` using directly diagnosed fluxes from Chapman et al. 2024 Table S3, excluding Table S4's 3-box MLE tuning offsets) relative to DePreSys (1999–2008) ocean reanalysis ($\mathbf{F}^{\mathrm{diag}} \to \mathbf{F}^{\mathrm{DePreSys}}$):**
     - **Sign and range of diagnosed Atlantic flux biases:** Across all 5 models, the Atlantic surface freshwater flux difference $\Delta F_{\mathrm{Atl}} = (F_N + F_T)_{\mathrm{model}} - (F_N + F_T)_{\mathrm{DePreSys}}$ has **mixed sign**, spanning **$\Delta F_{\mathrm{Atl}} \in [-0.136, +0.059]\text{ Sv}$**: **4/5 models** (`FAMOUS_A`, `FAMOUS_B`, `HadGEM2-AO`, `HadGEM3-GC3.1-LL`) exhibit excess Atlantic evaporation ($\Delta F_{\mathrm{Atl}} = -0.136, -0.127, -0.133, -0.061\text{ Sv}$), whereas **1/5** (`HadGEM3-GC3.1-MM`) has a **positive** Atlantic freshwater bias ($\Delta F_{\mathrm{Atl}} = +0.059\text{ Sv}$, because its Northern-box excess freshwater input $\Delta F_N = +0.069\text{ Sv}$ outweighs its small tropical bias $\Delta F_T = -0.010\text{ Sv}$).
     - **Saddle-node shift ranges:** Replacing $\mathbf{F}^{\mathrm{diag}}$ by $\mathbf{F}^{\mathrm{DePreSys}}$ within each model's own 5-box parameters shows that each model's diagnosed surface-flux difference shifts its boundaries by **$\Delta H_{\mathrm{usn}} = -0.068\text{ to }+0.236\text{ Sv}$** (mean $+0.125\text{ Sv}$: $+0.202, +0.236, +0.199, +0.058, -0.068\text{ Sv}$) and **$\Delta H_{\mathrm{lsn}} = -0.070\text{ to }+0.406\text{ Sv}$** (mean $+0.190\text{ Sv}$: $+0.322, +0.406, +0.258, +0.033, -0.070\text{ Sv}$). Restricting to the **3 native 5-box Wood et al. (2019) AOGCMs** (`FAMOUS_A`, `FAMOUS_B`, `HadGEM2-AO`, all with $\Delta F_{\mathrm{Atl}} \in [-0.136, -0.127]\text{ Sv}$ and common $20^\circ$–$50^\circ\text{N}$ hosing geometry), the shifts are uniformly positive: **$\Delta H_{\mathrm{usn}} = +0.199\text{ to }+0.236\text{ Sv}$** (mean $+0.212\text{ Sv}$) and **$\Delta H_{\mathrm{lsn}} = +0.258\text{ to }+0.406\text{ Sv}$** (mean $+0.329\text{ Sv}$). Two robustness checks confirm these shifts: (i) holding Chapman et al. Table S4's structural 3-box MLE offset fixed while removing only the diagnosed Table S3 flux difference gives nearly identical shifts for `HadGEM3-GC3.1-LL` ($+0.058/+0.034\text{ Sv}$) and `HadGEM3-GC3.1-MM` ($-0.067/-0.070\text{ Sv}$); (ii) injecting all 5 diagnosed flux vectors $\mathbf{F}^{\mathrm{diag}}$ into the single common `DePreSys_1999_2008` ocean calibration yields $\Delta H_{\mathrm{usn}} \in [-0.077, +0.196]\text{ Sv}$ (mean $+0.111\text{ Sv}$) and $\Delta H_{\mathrm{lsn}} \in [-0.098, +0.222]\text{ Sv}$ (mean $+0.118\text{ Sv}$).
     - **$H=0$ regime changes and compensating ocean-parameter biases (DePreSys monostability audit):** Only **1/5 models** (`FAMOUS_A`, or **1/3** of the Wood et al. 2019 subset) shifts across $H_{\mathrm{lsn}}=0$ from monostable ON ($H_{\mathrm{lsn}} = +0.113\text{ Sv}$) to bistable ($H_{\mathrm{lsn}} = -0.210\text{ Sv}, H_{\mathrm{usn}} = +0.177\text{ Sv}$) when $\mathbf{F}^{\mathrm{DePreSys}}$ is substituted; neither `HadGEM3-GC3.1-LL` nor `HadGEM3-GC3.1-MM` crosses $H_{\mathrm{lsn}}=0$ (under either raw Table S3 or MLE-anchored removal), and in **2/5 models** (`FAMOUS_B`, `HadGEM2-AO`), substituting $\mathbf{F}^{\mathrm{DePreSys}}$ pushes even the *upper* saddle-node negative ($H_{\mathrm{usn}} = -0.015, -0.032\text{ Sv}$, yielding an OFF-only state at $H=0$). Crucially, the **`DePreSys_1999_2008` 5-box reference calibration itself has $H_{\mathrm{lsn}} = +0.127\text{ Sv} > 0$ ($B_{\mathrm{ov}} = +0.036\text{ Sv}$), which is monostable ON at $H=0$** by the $H_{\mathrm{lsn}} > 0$ criterion (driven by its large calibrated northern gyre exchange $K_N = 17.07\text{ Sv}$ vs. $4.73\text{–}6.58\text{ Sv}$ in the AOGCMs; $H_{\mathrm{lsn}}$ in DePreSys crosses zero only if $K_N$ is reduced below $K_N^* = 11.11\text{ Sv}$). Accordingly, the 5-box DePreSys flux swap does **not** demonstrate that flux biases turn intrinsically bistable models into spuriously monostable ones relative to DePreSys (injecting any of the 5 diagnosed flux vectors into DePreSys's own ocean parameters keeps 5/5 monostable ON, $H_{\mathrm{lsn}} \in [+0.029, +0.349]\text{ Sv}$); rather, it isolates the large boundary displacements caused by diagnosed surface-flux errors and exposes **strong compensating biases between surface freshwater fluxes and internal ocean gyre/transport parameters** ($K_N, K_S, T_S - T_0, \lambda, \gamma$).
   - **Standardized CMIP6-scale opposite-sign biases (`+IO, -AO`) across 6 pre-industrial 5-box calibrations & CESM E-CCM (including dynamic pycnocline, thermal coupling $\lambda_a$, and sea-ice insulation):** Under global surface compensation (`SCOMP`, standard global-ocean Atlantic fraction $\phi_A = 0.24$, consistent with Chapman Table S3 compensating ratios and bracketed across $\phi_A \in [0.20, 0.28]$), CMIP6-median biases (`+0.5 mm/d IO`, `-0.5 mm/d AO`) shift $(\Delta H_{\mathrm{usn}}, \Delta H_{\mathrm{lsn}}, \Delta W)$ by **$(+0.061, +0.050, +0.011)\text{ Sv}$** (ranges $[+0.040, +0.069]$, $[+0.020, +0.066]\text{ Sv}$); CMIP6-strong biases (`+1.5 mm/d IO`, `-1.5 mm/d AO`) shift $(\Delta H_{\mathrm{usn}}, \Delta H_{\mathrm{lsn}}, \Delta W)$ by **$(+0.182, +0.148, +0.034)\text{ Sv}$** in the 5-box AOGCM suite (varying by $\le 0.0027\text{ Sv}$ between raw Table S3 and MLE-adjusted HadGEM3 baselines) and **$(+0.105\text{ to }+0.131,\; +0.058\text{ to }+0.089,\; +0.042\text{ to }+0.047)\text{ Sv}$** in the CESM-calibrated E-CCM ($\xi \in [0, 0.5]$). Hopf instability tracks $H_{\mathrm{usn}}$ within $0.007\text{ Sv}$, and adding interactive thermal and sea-ice feedbacks in E-CCM alters freshwater-bias sensitivities by $< 3.5\%$ on $E_A^1$ and $0\%$ (proved invariance) on $E_A^2$.

2. **Four proved structural mechanisms resolving existing paradoxes in the published literature:**
   - **Compensation-Protocol Decomposition (Theorem 2):** In global-ocean salt-conserving experiments, uniform global surface compensation (`SCOMP`) of an Indian Ocean bias $\Delta F_I = +0.24\text{ Sv}$ injects $-\phi_A \Delta F_I \approx -0.058\text{ Sv}$ directly into the Atlantic surface boxes, generating a nearly rigid shift $\Delta H_{\mathrm{usn}} \approx +0.063\text{ Sv}$ ($+0.053\text{ to }+0.074\text{ Sv}$ for $\phi_A \in [0.20, 0.28]$) and $\Delta H_{\mathrm{lsn}} \approx +0.061\text{ Sv}$. Volume compensation (`VCOMP`) cuts $\Delta H_{\mathrm{usn}}$ by $\sim 3\times$ ($+0.011\text{ to }+0.030\text{ Sv}$) because the deep box $B$ absorbs $\sim 69\%$ of compensation with tiny ON-branch weight $w_B^+ \ll 1$, while non-Atlantic compensation (`PCOMP`) reduces $|\Delta H_{\mathrm{usn}}|$ by $7\times$–$>100\times$. This explains Dijkstra & van Westen (2024)'s $7.58\times$ ($L_1$) and $21.5\times$ ($L_2$) global-vs.-Pacific compensation ratio.
   - **Tropical-Atlantic Width Asymmetry (Theorems 1–3):** Because reversed overturning ($q<0$) routes flow $N \to T$ rather than $T \to N$, Tropical Atlantic freshwater transport weight drops from $w_T^+ = 1$ (ON) to $w_T^- < 1$ (OFF) in Wood's 5-box model and from $-0.598$ to $-0.317$ ($1.89\times$ ratio) in CESM E-CCM, explaining why Atlantic dipole biases change hysteresis width $W$ in Boot & Dijkstra (2025) whereas globally compensated Indian Ocean biases shift both boundaries nearly rigidly.
   - **Basin-Transmission Sign-Reversal Law $(2\chi - 1)$ (Theorem 4):** In the reduced Atlantic budget (van Westen et al. 2025), an uncompensated ASW salinity anomaly $\delta S_\rightarrow$ at $34^\circ\text{S}$ with North-Atlantic/NADW transmission $\chi = \delta S_\leftarrow / \delta S_\rightarrow$ obeys $\Delta\sqrt{F_H^c} \propto (2\chi - 1)\,\delta S_\rightarrow$ while $\Delta W_{\mathrm{red}}$ is strictly independent of $\chi$. Freshening ASW ($\delta S_\rightarrow < 0$) *increases* $F_H^c$ when $\chi < 1/2$ (CMIP6/CESM regime: fresh ASW with saline NADW), *decreases* $F_H^c$ when $\chi > 1/2$ (uniform basin freshening as in Wood 5-box `PCOMP`), and cancels identically at $\chi = 1/2$ (explaining the near-zero Pacific-compensation shift in Dijkstra & van Westen 2024).
   - **$F_{\mathrm{ovS}}$ ($B_{\mathrm{ov}}$) Insufficiency Jacobian:** Computing $(\partial H_{\mathrm{usn}}/\partial p)/(\partial B_{\mathrm{ov}}/\partial p)$ across models and parameters demonstrates quantitatively why $F_{\mathrm{ovS}}$ tracks single-basin freshwater shifts well within one model yet fails across multi-parameter AOGCM differences (ratios span $-85.8$ to $+32.9$ across $F_N, F_T, F_{IP}, K_N, K_S, T_S-T_0, \gamma$), reconciling Wood et al. (2019) with van Westen & Dijkstra (2024).

3. **Explicit scope boundary & residual coupled-GCM uncertainties:** The four analytical theorems are proved exact identities for their respective published model equations (verified numerically to $10^{-9}\text{–}10^{-18}$). The multi-model shifts for comprehensive coupled AOGCMs are **calibrated reduced-order bounds**, not full 3D coupled hysteresis sweeps; omitted coupled processes carry additional uncertainties of $\pm 0.08\text{ Sv}$ from interactive atmospheric $P-E$ feedbacks (Wood et al. 2019, Sect. 5.1), $\pm 0.04\text{ Sv}$ from decadal calibration variability (Wood et al. 2019, Sect. 5.4), $[-0.20, +0.12]\text{ Sv}$ structural offset between $F_H^{(0)}$ and true reversed-cell recovery $S_2$ (CESM1.0.5 vs. E-CCM), and potential non-local Rossby-wave/gyre reorganizations (e.g., Boot & Dijkstra 2026 POP2 `IA(-1.50)`).

## Claim

improvement of the published record

## Which open part

The problem asks: *"In comprehensive coupled ocean–atmosphere–sea-ice models, determine how systematic errors in the mean surface freshwater exchange and ocean salinity shift the region of forcing parameters in which those states coexist. ... How far do the boundaries of the coexistence region move for biases of the magnitude and pattern seen in coupled model climatologies?"*

Previously settled work covered only: (i) single-model hysteresis shifts in a $5^\circ$ EMIC (Boot & Dijkstra 2025, CLIMBER-X), forward-only collapse shifts in a $1^\circ$ ocean-only model (Boot & Dijkstra 2026, POP2), and Indian-Ocean-only shifts in a $4^\circ$ implicit ocean+EBM (Dijkstra & van Westen 2024); (ii) one flux-adjustment bistability switch in CCSM3 (Liu et al. 2014); (iii) radiative-ramp tipping at fixed freshwater backgrounds in CESM (van Westen et al. 2026, arXiv:2602.09964); and (iv) a single CESM-vs.-observations upper-threshold estimate ($0.44 \to 0.22\text{ Sv}$) in van Westen et al. (2025).

This work advances the open question on four fronts:
1. Proves **closed-form equilibrium reductions and bifurcation-sensitivity theorems** (including compensation-protocol decomposition across `SCOMP`/`VCOMP`/`PCOMP`, E-CCM southern-entrance invariance, perfect-square reduced coexistence width, and the $(2\chi-1)$ sign-reversal law) for all three published GCM-calibrated frameworks.
2. Computes the first **multi-model coexistence-boundary shift distribution** across 9 coupled AOGCM/reanalysis 5-box calibrations + CESM E-CCM, including direct diagnosed-flux comparison of 5 pre-industrial AOGCMs (Wood et al. 2019 Table 1 + Chapman et al. 2024 Table S3) relative to DePreSys ocean reanalysis while separating diagnosed surface-flux biases from both 3-box MLE offsets (Table S4) and compensating internal ocean-parameter biases (notably $K_N$).
3. Quantifies the **water-mass-decomposed shift distribution across all 39 CMIP6 coupled models + HR-CESM + LR-CESM**, identifying the bimodal bias structure (26 over-stabilized vs. 13 weak-AMOC under-stabilized models) and the $\approx 29\%$ AAIW error-masking effect.
4. Cross-validates all predictions quantitatively against all 5 published 3D model datasets (CLIMBER-X, POP2, $4^\circ$ implicit ocean, CCSM3/AR4, CESM1.0.5/FAMOUS), while explicitly bounding what remains open for future full 3D coupled CMIP6 hysteresis experiments (interactive atmospheric moisture/wind feedbacks, eddy-resolving Agulhas leakage, and reversed-cell lower-branch geometry).

## Derivation

We strictly separate **Part A** (proved mathematical identities for the published calibrated dynamical systems) from **Part B** (multi-model numerical evaluation and uncertainty quantification for coupled CMIP5/CMIP6 models).

### Part A: Proved Analytical Theorems for Published Calibrated Frameworks

#### Theorem 1 (Closed-Form Reduction, Salt-Content Invariance, and VCOMP Weights of the 5-Box Global Ocean Model)

Consider the 5-box global ocean model of Wood et al. (2019, Eqs. 1–12, 15) and Alkhayuon et al. (2019, Eqs. 2.1–2.2), generalized to permit an arbitrary globally balanced 5-box freshwater forcing vector $\mathbf{F}_5 = (F_N, F_T, F_S, F_{IP}, F_B)$ satisfying $\sum_{i} F_i = 0$ (where $F_B = 0$ for surface compensation `SCOMP`/`PCOMP`, and $F_B \neq 0$ for volume compensation `VCOMP`). Overturning strength obeys the linear density closure
$$q = \frac{\lambda\big[\alpha(T_S - T_0) + \beta(S_N - S_S)\big]}{1 + \lambda\alpha\mu} \iff S_N - S_S = \frac{(1 + \lambda\alpha\mu)q - \lambda\alpha(T_S - T_0)}{\lambda\beta}. \tag{1}$$

**Statement:**
1. *(Salt-Content Shift Invariance)* Because every advective and gyre exchange term in all five ODEs is linear in pairwise salinity differences $(S_i - S_j)$ and $q$ depends solely on $(S_N - S_S)$, the full 5-box system (unlike its 3-box reduction with frozen $S_S, S_B$) is strictly invariant under $S_i \mapsto S_i + c$ for any $c \in \mathbb{R}$. Consequently, all steady-state overturning rates $q$ and all bifurcations $(H_{\mathrm{lsn}}, H_{\mathrm{Hopf}}, H_{\mathrm{usn}})$ are **identically independent** of total ocean salt content $C = \sum_i V_i S_i$.
2. *(Closed-Form Scalar Master Equilibrium Equation)* Defining relative salinities $x_i = S_i - S_S$ ($x_S \equiv 0$), the steady-state equations reduce **identically without approximation** to a single scalar equation on each branch:
   $$\mathcal{G}_\pm(q) = \mathcal{F}_\pm(q; \mathbf{F}_5) \equiv \sum_{k \in \{N,T,S,IP,B\}} w_k^\pm(q)\, F_k. \tag{2}$$
   - **ON branch ($q \ge 0$):** From the $B$-box, $(q+\eta)x_B = q x_N - F_B S_0$; from the $N$-box, $x_T = x_N + F_N S_0 / (q + K_N)$; from the $IP$-box, $[(1-\gamma)q + K_{IP}]x_{IP} = (1-\gamma)q x_B - F_{IP} S_0$. Summing the $N$- and $T$-box budgets,
     $$q\big[(1-\gamma)x_{IP} - x_N\big] - K_S x_T = (F_N + F_T)S_0,$$
     and substituting $(x_T, x_{IP}, x_B)$ eliminates all salinities linearly, giving:
     $$\mathcal{G}_+(q) = \frac{\mathcal{D}_+(q)}{\lambda\beta S_0}\Big[\lambda\alpha(T_S - T_0) - (1+\lambda\alpha\mu)q\Big], \qquad \mathcal{D}_+(q) = q + K_S - \frac{(1-\gamma)^2 q^3}{(q+\eta)\big((1-\gamma)q + K_{IP}\big)} > 0, \tag{3}$$
     with ON-branch freshwater transport weights:
     $$w_N^+(q) = 1 + \frac{K_S}{q + K_N}, \quad w_T^+(q) = 1, \quad w_S^+(q) = 0, \quad w_{IP}^+(q) = \frac{(1-\gamma)q}{(1-\gamma)q + K_{IP}}, \quad w_B^+(q) = \frac{(1-\gamma)^2 q^2}{(q+\eta)\big((1-\gamma)q + K_{IP}\big)}. \tag{4}$$
   - **OFF / reversed branch ($q = -m < 0$, $m > 0$):** From the $T$-box, $x_T = [(m+K_N)x_N - F_T S_0]/(m+K_N+K_S)$; from the $IP$-box, $x_{IP} = \alpha_{IP} x_T - F_{IP}S_0/[(1-\gamma)m + K_{IP}]$; from the $B$-box, $x_B = \alpha_B x_{IP} - F_B S_0/(m+\eta)$, where $\alpha_B = \frac{(1-\gamma)m}{m+\eta}$ and $\alpha_{IP} = \frac{(1-\gamma)m}{(1-\gamma)m + K_{IP}}$. Substituting into the $N$-box balance $(m+K_N)x_N - m x_B - K_N x_T = -F_N S_0$ yields:
     $$\mathcal{G}_-(m) = \frac{\mathcal{D}_-(m)}{\lambda\beta S_0}\Big[\lambda\alpha(T_S - T_0) + (1+\lambda\alpha\mu)m\Big], \qquad \mathcal{D}_-(m) = \frac{(m+K_N)\big[m(1-\alpha_B\alpha_{IP}) + K_S\big]}{m + K_N + K_S} > 0, \tag{5}$$
     with OFF-branch freshwater transport weights:
     $$w_N^-(m) = 1, \quad w_T^-(m) = \frac{K_N + m\alpha_B\alpha_{IP}}{m + K_N + K_S}, \quad w_S^-(m) = 0, \quad w_{IP}^-(m) = \frac{m\alpha_B}{(1-\gamma)m + K_{IP}}, \quad w_B^-(m) = \frac{m}{m+\eta}. \tag{6}$$
   Because $\mathbf{F}_5 = \mathbf{F}_5^0 + \Delta\mathbf{F}_5 + H\mathbf{A}_5$ enters linearly, the entire equilibrium bifurcation curve is given in closed form by
   $$H(q) = \frac{\mathcal{G}_\pm(q) - \mathbf{w}^\pm(q)\cdot(\mathbf{F}_5^0 + \Delta\mathbf{F}_5)}{\mathbf{w}^\pm(q)\cdot\mathbf{A}_5}. \tag{7}$$
   *Proof verification:* Residuals of the full 5-box ODEs evaluated at Eq. (7) are $\le 1.04\times 10^{-18}\text{ yr}^{-1}$ (surface forcing + $5\text{ psu}$ uniform shift) and $\le 6.53\times 10^{-19}\text{ yr}^{-1}$ (VCOMP with $F_B \ne 0$) across all 9 calibrated models. $\square$

#### Theorem 2 (Implicit-Function Saddle-Node Sensitivity & Compensation-Protocol Decomposition)

At any smooth saddle-node bifurcation $(q_*, H_*)$ on either branch ($H_{\mathrm{usn}} = \max_{q>0} H(q)$ or $H_{\mathrm{lsn}} = \min_{q<0} H(q)$), the stationarity condition $\partial_q H(q_*) = 0$ holds identically. Applying the envelope theorem to Eq. (7) eliminates the $\delta q_*$ variation identically, yielding the **first-order bifurcation-boundary sensitivity vector**:
$$\left.\frac{\partial H_*}{\partial \Delta F_k}\right|_{\text{comp. in }S} = -\frac{w_k^\pm(q_*)}{W_A^\pm(q_*)}, \qquad W_A^\pm(q_*) \equiv \mathbf{w}^\pm(q_*)\cdot\mathbf{A}_5 \quad (k \in \{N, T, IP, B\}). \tag{8}$$

**Corollary 2a (Compensation-Protocol Decomposition for Non-Atlantic Biases):** Consider a freshwater bias $+\Delta F_I$ imposed in box $IP$ and compensated globally with fractions $\boldsymbol{\phi} = (\phi_N, \phi_T, \phi_S, \phi_{IP}, \phi_B)$ ($\sum \phi_i = 1$), so $\Delta\mathbf{F}_5 = \Delta F_I (\mathbf{e}_{IP} - \boldsymbol{\phi})$. By Eq. (8), the first-order shift decomposes into two additive pieces:
$$\frac{\partial H_*}{\partial \Delta F_I} = \underbrace{+\frac{w_N^\pm(q_*)\phi_N + w_T^\pm(q_*)\phi_T + w_B^\pm(q_*)\phi_B}{W_A^\pm(q_*)}}_{\text{compensation-injected shift }(>0)} \;-\; \underbrace{\frac{w_{IP}^\pm(q_*)(1 - \phi_{IP})}{W_A^\pm(q_*)}}_{\text{direct oceanic WWP shift }(<0)}. \tag{9}$$
Three immediate consequences follow:
1. **Under `SCOMP` ($\phi_B=0$, $\phi_N+\phi_T \equiv \phi_A \approx 0.20\text{–}0.28$):** Because $w_{IP}^+(q_*) = \frac{(1-\gamma)q_*}{(1-\gamma)q_* + K_{IP}} \in [0.0003, 0.048]$ is tiny for all AOGCMs ($K_{IP} \approx 90\text{–}1030\text{ Sv}$), the Atlantic surface-compensation term dominates by $7\times$ to $>100\times$, yielding $\partial H_{\mathrm{usn}}/\partial \Delta F_I \approx +0.29\text{ to }+0.31\text{ Sv/Sv}$ (for $20^\circ$–$50^\circ\text{N}$ hosing) and $+0.18\text{ to }+0.25\text{ Sv/Sv}$ (for high-latitude subpolar hosing), shifting both $H_{\mathrm{usn}}$ and $H_{\mathrm{lsn}}$ nearly rigidly ($\Delta W \approx 0$).
2. **Under `VCOMP` ($\phi_i = V_i/V_{\mathrm{tot}}$, $\phi_B \approx 0.69$, $\phi_N+\phi_T \approx 0.08$):** Because $w_B^+(q_*) \ll 1$ on the ON branch while $w_B^-(m_*) = m_*/(m_*+\eta)$ is substantially larger on the OFF branch, $\Delta H_{\mathrm{usn}}$ drops by $\sim 3\times$ relative to `SCOMP`, whereas $\Delta H_{\mathrm{lsn}}$ drops less, shrinking the coexistence width $W$.
3. **Under `PCOMP` (non-Atlantic compensation, $\phi_N=\phi_T=\phi_B=0$):** The compensation term vanishes identically, leaving only $-w_{IP}^\pm(q_*)/W_A^\pm(q_*) \in [-0.049, -0.0003]$, i.e., $7\times$ to $>100\times$ smaller in magnitude.

**Corollary 2b (Tropical-Atlantic Width Asymmetry):** Because $w_T^+(q_*) = 1$ whereas $w_T^-(m_*) = \frac{K_N + m_*\alpha_B\alpha_{IP}}{m_* + K_N + K_S} < 1$ (reversed overturning flows $N \to T$ rather than $T \to N$, so Tropical Atlantic anomalies reach box $N$ only via the northern gyre $K_N$ and weak deep recirculation), a Tropical Atlantic freshwater bias $\Delta F_T$ shifts $H_{\mathrm{usn}}$ systematically more than $H_{\mathrm{lsn}}$ (by $1.12\times$–$2.05\times$ across AOGCMs), directly modifying the hysteresis width $W$.

#### Theorem 3 (E-CCM Closed-Form Reduction & Southern-Entrance Invariance)

In the CESM-calibrated 5-box E-CCM (Cimatoribus et al. 2014; Castellana et al. 2019; van Westen et al. 2024b, 2025) with dynamic pycnocline depth $D$, ocean–atmosphere thermal relaxation ($\lambda_a = 3.5\times 10^{-6}\text{ m s}^{-1}$), and sea-ice insulation factor $q_{\mathrm{fac}}(T_n)$, steady states on the ON branch ($q_N > 0$) obey $q_N(D) = q_U(D) + q_S(D) = \kappa A/D + q_{Ek} - A_{GM} L_{xA} D/L_y$. For any fixed $D$:
1. All 5 box temperatures $\mathbf{T}(D)$ solve a nonsingular $5\times 5$ linear system independent of freshwater forcing.
2. All 4 relative salinities $\mathbf{x} = (S_t - S_d, S_{ts} - S_d, S_n - S_d, S_s - S_d)^T$ solve $\mathbf{A}(D)\mathbf{x} = S_0(\mathbf{F}_{\mathrm{base}} + E_A \mathbf{a}_\xi + \Delta\mathbf{E})$, where $\mathbf{a}_\xi = (\xi, 0, 1-\xi, -1)^T$. Defining $\mathbf{u}(D) = \mathbf{A}(D)^{-T}(0, -1, 1, 0)^T$ yields the closed-form equilibrium forcing
   $$E_A(D) = \frac{dS_{\mathrm{req}}(D)/S_0 - \mathbf{u}(D)\cdot(\mathbf{F}_{\mathrm{base}} + \Delta\mathbf{E})}{\mathbf{u}(D)\cdot\mathbf{a}_\xi}, \qquad dS_{\mathrm{req}}(D) = \frac{q_N(D)/(q_{\mathrm{fac}}(T_n)\eta D^2) - \alpha(T_{ts}-T_n)}{\beta}, \tag{10}$$
   with saddle-node sensitivities $\partial E_A^i/\partial \Delta E_k = -(u_k - u_s)/(\mathbf{u}_{\mathrm{rel}}\cdot\mathbf{a}_\xi)$ at $D = D_1$ (upper saddle-node $E_A^1 = \max_D E_A(D)$) and at $D = D_{\mathrm{off}}$ (lower saddle-node $E_A^2$ where $q_U(D_{\mathrm{off}}) + q_S(D_{\mathrm{off}}) = 0$, independent of $\lambda_a$ and sea ice).
3. *(Southern-Entrance Invariance on the ON Branch)* Whenever $q_S(D) > 0$, summing the `ts`-box and `s`-box steady salt budgets gives
   $$-q_S(S_{ts} - S_d) + r_S(S_t - S_{ts}) = (F_{ts} + F_s)S_0,$$
   in which $S_s$ cancels identically ($+q_{Ek} S_s - q_{Ek} S_s = 0$). Because $S_s$ appears in neither the `t`-box nor the `n`-box equations, $(S_t-S_d, S_{ts}-S_d, S_n-S_d)$ depend solely on $(F_t, F_n, F_{ts}+F_s)$, proving $u_{ts}(D) \equiv u_s(D)$ and hence
   $$\frac{\partial E_A^1}{\partial \Delta E_{ts}}\bigg|_{\Delta E_s = -\Delta E_{ts}} \equiv 0 \qquad \text{identically to all nonlinear orders whenever } q_S(D_1) > 0. \tag{11}$$
   Verified numerically to $1.67\times 10^{-16}\text{ Sv}$ for a finite $+0.25\text{ Sv}$ perturbation. On the OFF branch ($D = D_{\mathrm{off}}$, $q_S = -q_U < 0$), $q_S S_s$ does not cancel, producing a tiny non-zero sensitivity $\partial E_A^2/\partial \Delta E_{ts} = +0.0062$ ($\xi=0$) to $+0.0094$ ($\xi=0.5$). Moreover, because $D_{\mathrm{off}}$ is fixed solely by wind/eddy/diffusive volume balance, $\partial E_A^2/\partial \Delta E_k$ is **identically invariant** to both thermal coupling $\lambda_a$ and sea-ice insulation. $\square$

#### Theorem 4 (Reduced-Budget Coexistence Identities, $(2\chi-1)$ Sign-Reversal Theorem, and Quadratic Shapley Attribution)

Starting from the reduced Atlantic ($34^\circ\text{S}$–$65^\circ\text{N}$) freshwater budget of van Westen, Vanderborght & Dijkstra (2025, Eqs. 2–15):
$$F_{\mathrm{ovS}} = -\frac{S_\rightleftarrows}{S_0}\Psi, \qquad \Psi = \Psi_0 + c_2(1-c_1)\big(S_\rightleftarrows(0) - S_\rightleftarrows\big), \qquad -\delta F_{\mathrm{ovS}} + (n_1+g_1)\delta S_\rightleftarrows = \eta_{\mathrm{eff}}\,\delta F_H, \tag{12}$$
let $C_0 \equiv c_2(1-c_1)S_0$, $A \equiv \Psi_0 + (n_1+g_1)S_0$, and $B \equiv C_0 F_{\mathrm{ovS}}(0)/\Psi_0 = -c_2(1-c_1)S_\rightleftarrows(0)$.

1. *($F_{\mathrm{ovS}}=0$ Onset & Perfect-Square Coexistence Width)* Integrating Eq. (12) from $S_\rightleftarrows(0)$ to $S_\rightleftarrows = 0$ ($F_{\mathrm{ovS}} = 0$) yields the closed-form bistability onset $F_H^{(0)}$ and reduced coexistence width $W_{\mathrm{red}} \equiv F_H^c - F_H^{(0)}$:
   $$F_H^c = \frac{(A + B)^2}{4\eta_{\mathrm{eff}} C_0}, \qquad F_H^{(0)} = \frac{1}{\eta_{\mathrm{eff}}}\left(1 + \frac{(n_1+g_1)S_0}{\Psi_0}\right)F_{\mathrm{ovS}}(0) = \frac{AB}{\eta_{\mathrm{eff}} C_0}, \qquad W_{\mathrm{red}} = \frac{(A - B)^2}{4\eta_{\mathrm{eff}} C_0} \ge 0, \tag{13}$$
   with sensitivity ratio
   $$\frac{\partial F_H^c / \partial F_{\mathrm{ovS}}(0)}{\partial F_H^{(0)} / \partial F_{\mathrm{ovS}}(0)} = \frac{1}{2}\left(1 + \frac{B}{A}\right). \tag{14}$$
   Near $F_{\mathrm{ovS}}(0) = 0$ ($B=0$), the $F_{\mathrm{ovS}}=0$ bistability boundary shifts **twice as fast** as the upper saddle-node $F_H^c$ (e.g., for GLORYS12V1 $\Psi_0=16.3, F_{\mathrm{ovS}}=-0.10$, the ratio is $0.444$; for CESM $\Psi_0=16.0, F_{\mathrm{ovS}}=+0.22$, it is $0.628$).
2. *($(2\chi-1)$ Basin-Transmission Sign-Reversal Theorem)* Consider an upper-limb ASW salinity perturbation $\delta S_\rightarrow$ at $34^\circ\text{S}$ (e.g., Indian Ocean freshening $\delta S_\rightarrow < 0$) that transmits a fraction $\chi \equiv \delta S_\leftarrow / \delta S_\rightarrow \in [0, 1]$ into North Atlantic sinking / NADW, so $\delta\Psi_0 = c_2(1-c_1)\chi\,\delta S_\rightarrow$ and $\delta S_\rightleftarrows(0) = (1-\chi)\,\delta S_\rightarrow$. Substituting into $A \pm B = \Psi_0 + (n_1+g_1)S_0 \mp c_2(1-c_1)S_\rightleftarrows(0)$ yields two algebraic identities:
   $$\Delta(A + B) = c_2(1-c_1)\,(2\chi - 1)\,\delta S_\rightarrow, \qquad \Delta(A - B) = +c_2(1-c_1)\,\delta S_\rightarrow \quad (\text{strictly independent of }\chi). \tag{15}$$
   Therefore, freshening ASW ($\delta S_\rightarrow < 0$):
   - **Always shrinks $W_{\mathrm{red}}$ identically regardless of $\chi$** (e.g., $\Delta W_{\mathrm{red}} = -0.0943\text{ Sv}$ for $\delta S_\rightarrow = -0.30\text{ g kg}^{-1}$ across all $\chi \in [0, 1]$);
   - **Reverses sign in $\Delta F_H^c$ identically at $\chi = 1/2$**: $\Delta F_H^c > 0$ (over-stabilizes AMOC) when $\chi < 1/2$ (CMIP6/CESM bias regime: fresh ASW paired with saline/unmodified NADW), $\Delta F_H^c \equiv 0$ at $\chi = 1/2$ (near-cancellation as in Dijkstra & van Westen 2024 Pacific compensation), and $\Delta F_H^c < 0$ (destabilizes AMOC) when $\chi > 1/2$ (uniform Atlantic freshening, as in Wood 5-box `PCOMP` where $S_B$ tracks $S_N$).
3. *(Quadratic Shapley Attribution for Water Masses)* At fixed $\Psi_0$, $F_H^c(\Psi_0, F_{\mathrm{ovS}}^{\mathrm{re}} + X) - F_H^c(\Psi_0, F_{\mathrm{ovS}}^{\mathrm{re}}) = a X + b X^2$ is purely quadratic in $X = \sum_{m} \Delta F_m$ ($m \in \{\mathrm{ASW, AAIW, NADW, AABW}\}$). For any quadratic function of a sum, the cooperative-game Shapley value of component $m$ simplifies identically to $\Phi_m = \frac{\Delta F_m}{X}(a X + b X^2) = (a + bX)\Delta F_m$, providing a unique, order-independent, exact algebraic decomposition of the nonlinear $F_{\mathrm{ovS}}$-induced shift. $\square$

---

### Part B: Multi-Model Calibrated Evaluation for Coupled AOGCMs

1. **Wood (2019) / Alkhayuon (2019) / Chapman (2024) 9-Model Calibrated Library:** Using verbatim Table 1 parameters of Wood et al. (2019) (7 states: `FAMOUS_A 1x`, `FAMOUS_B 1x/2x`, `HadGEM2-AO 1x/2x/4x`, `DePreSys 1999–2008`) and verbatim Table S3 parameters of Chapman et al. (2024) for CMIP6 `HadGEM3-GC3.1-LL` and `HadGEM3-GC3.1-MM` — **strictly separating** directly diagnosed Table S3 surface freshwater fluxes $\mathbf{F}^{\mathrm{S3}}$ from Table S4's 3-box maximum-likelihood tuning offsets $\boldsymbol{\delta}^{\mathrm{MLE}}$ — we apply Eqs. (2)–(9) to compute:
   - Reproduction of Alkhayuon et al. (2019) Table 2 (`FAMOUS_B 1xCO2`) and Wood et al. (2019) Fig. 5 transient ramp-up $H_{\mathrm{crit}}$ ($5\times 10^{-4}\text{ Sv yr}^{-1}$);
   - Protocol dependence (`SCOMP` with standard global-ocean area partition $\phi_{\mathrm{SCOMP}} = (0.057, 0.183, 0.213, 0.547, 0)$, $\phi_A = 0.24$, checked across $\phi_A \in [0.20, 0.28]$ and consistent with Chapman Table S3 compensating ratios $-A_T:-A_S:-A_{IP}$, vs. `VCOMP` and `PCOMP`);
   - Nonlinear shifts for Boot & Dijkstra (2025, 2026) benchmarks (`I(±1.5) = ±0.24 Sv`, `A(±1.5) = ±0.15 Sv` net dipole, `IA(+1.5)`) and CMIP6 realistic opposite-sign combinations (`+0.5I/-0.5A` and `+1.5I/-1.5A`), evaluated on Chapman et al.'s operating MLE baselines ($q(0) = 11.82, 15.18\text{ Sv}$) and verified to differ from raw Table S3 baselines by $\le 0.0027\text{ Sv}$;
   - **Direct diagnosed-flux bias analysis (Table 3a & Table 3b):** Comparing each pre-industrial AOGCM's directly diagnosed surface freshwater fluxes $\mathbf{F}^{\mathrm{diag}}$ (Wood Table 1 for `FAMOUS_A`, `FAMOUS_B`, `HadGEM2-AO`; Chapman Table S3 **without** Table S4 MLE offsets for `HadGEM3-GC3.1-LL/MM`) against $\mathbf{F}^{\mathrm{DePreSys}}$, accompanied by: (i) MLE-anchored diagnosed-bias sensitivity for HadGEM3-LL/MM ($\mathbf{F}^{\mathrm{MLE}} \to \mathbf{F}^{\mathrm{MLE}} - (\mathbf{F}^{\mathrm{S3}} - \mathbf{F}^{\mathrm{DePreSys}})$), (ii) common-ocean injection of all 5 diagnosed flux vectors into `DePreSys_1999_2008`, and (iii) a DePreSys $K_N$ audit explaining why `DePreSys_1999_2008` itself is monostable ON at $H=0$ ($H_{\mathrm{lsn}} = +0.1271\text{ Sv}, K_N = 17.07\text{ Sv}$, crossing $H_{\mathrm{lsn}}=0$ at $K_N^* = 11.11\text{ Sv}$);
   - $B_{\mathrm{ov}}$ ($F_{\mathrm{ovS}}$) insufficiency Jacobian ratios $(\partial H_{\mathrm{usn}}/\partial p)/(\partial B_{\mathrm{ov}}/\partial p)$.
2. **CESM-Calibrated E-CCM (van Westen et al. 2024b, 2025):** Using verbatim official parameters (`MOC_box_model_lambda_a_0_0000035.txt`, `ice_params = [20, 0.020]`), we reproduce AUTO-07p bifurcations to all 5 digits ($E_A^1 = 0.48612, E_A^2 = 0.18570$ at $\xi=0$; $E_A^1 = 0.83495$ at $\xi=1$; $\Delta T_n^a = +5^\circ\text{C} \implies W = 0.2224\text{ Sv}$), compute nonlinear bias shifts across isothermal, thermally coupled, and sea-ice-coupled configurations (with `IO(+1.5) SCOMP` and `CMIP6_hi` including a $+0.06\text{ Sv}$ Agulhas-entry exchange between boxes `ts` and `s`, to which $E_A^1$ is verified invariant to $<10^{-13}\text{ Sv}$ by Theorem 3), and evaluate the Cimatoribus (2014) offset $\Delta_E = E_A^2 - E_A(F_{\mathrm{ovS}}=0)$ ($-0.0057\text{ Sv}$ isothermal vs. $+0.1203\text{ Sv}$ thermally coupled).
3. **39-Model CMIP6 + HR/LR-CESM Ensemble (van Westen & Dijkstra 2024, Table A1):** Using verbatim present-day (1994–2020) AMOC, $F_{\mathrm{ovS}}$, ASW, AAIW, NADW, and AABW values for all 39 CMIP6 models + HR-CESM + LR-CESM vs. GLORYS12V1 Reanalysis ($16.3\text{ Sv}, -0.10\text{ Sv}$), we apply Theorem 4 with CESM feedback parameters ($c_1=0.52, c_2=20, g_1=0.032, n_1=0.025, S_0=35, \eta_{\mathrm{eff}}=0.86$) and propagate structural feedback uncertainty across a 243-point grid ($c_1 \in [0.42, 0.62], c_2 \in [16, 24], g_1 \in [0.01, 0.06], n_1 \in [0, 0.04], \eta_{\mathrm{eff}} \in [0.80, 1.00]$). The split $F_{\mathrm{ovS}} \ge -0.05\text{ Sv}$ (26 models, mean AMOC $17.42\text{ Sv}$) vs. $F_{\mathrm{ovS}} < -0.05\text{ Sv}$ (13 models, mean AMOC $12.57\text{ Sv}$) reproduces van Westen & Dijkstra (2024, p. 559) verbatim.

## Verification

All theorems, published reproductions, tables, uncertainty sweeps, diagnosed-flux bias audits, and cross-validation assertions are verified by the self-contained script `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no `numba`; no network; zero warnings under `-W error`; completes in **9.97 s** with exit code 0).

Command executed: `python3 -W error /workspace/submission/PC-006312/verify.py`

Verified output (verbatim):
```text
================================================================================
SECTION 1: 5-BOX MASTER EQUILIBRIUM, VCOMP & SENSITIVITY THEOREMS (1 & 2)
================================================================================
Theorem 1 max ODE residual (F_B=0 & +5 psu shift): 1.038e-18 yr^-1
Theorem 1 max ODE residual (VCOMP, F_B != 0)     : 6.532e-19 yr^-1

Baseline 5-Box Bifurcations & Published Reproductions (Operating Calibrations + Raw Table S3):
Model                    q(0)    B_ov    H_lsn   H_Hopf    H_usn    W_eq  H_crit_tr  H=0 state
FAMOUS_A_1xCO2          17.50  +0.017  +0.1125  +0.3726  +0.3787  0.2661     0.4809    ON-only
FAMOUS_B_1xCO2          15.54  -0.029  -0.0797  +0.2190  +0.2214  0.3011     0.3461   BISTABLE
FAMOUS_B_2xCO2          15.27  +0.074  -0.4110  +0.4522  +0.4894  0.9004     0.5802   BISTABLE
HadGEM2_AO_1xCO2        14.39  +0.095  -0.1495  +0.1643  +0.1668  0.3163     0.2877   BISTABLE
HadGEM2_AO_2xCO2        11.91  +0.104  +0.3597  +0.3754  +0.3754  0.0156     0.5636    ON-only
HadGEM2_AO_4xCO2        10.35  +0.117  +0.5285  +0.5287  +0.5287  0.0002     0.7267    ON-only
DePreSys_1999_2008      16.94  +0.036  +0.1271  +0.2098  +0.2098  0.0827     0.3612    ON-only
HadGEM3_GC31_LL_MLE     11.82  +0.162  +0.0553  +0.2178  +0.2211  0.1658     0.2823    ON-only
HadGEM3_GC31_MM_MLE     15.18  +0.163  +0.0116  +0.1714  +0.1718  0.1601     0.2522    ON-only
HadGEM3_GC31_LL_S3       9.16  +0.081  -0.0807  +0.0972  +0.1019  0.1826     0.1728   BISTABLE
HadGEM3_GC31_MM_S3       none     n/a  -0.3478  -0.2245  -0.2243  0.1236        n/a   OFF-only

Theorem 2 Implicit-Function Sensitivity Vector (comp. in box S, w_S=0):
Model                   dHusn/dFN  dHusn/dFT  dHusn/dFIP |  dHlsn/dFN  dHlsn/dFT  dHlsn/dFIP |  max_err
FAMOUS_A_1xCO2            -1.4473    -1.2335    -0.03043 |    -2.1351    -0.9839    -0.00279 | 2.39e-10
FAMOUS_B_1xCO2            -1.7434    -1.2042    -0.04884 |    -2.7977    -1.0712    -0.00249 | 1.57e-10
FAMOUS_B_2xCO2            -1.4892    -1.1904    -0.04189 |    -3.3639    -0.8100    -0.00782 | 2.35e-10
HadGEM2_AO_1xCO2          -1.7648    -1.1307    -0.00265 |    -2.5861    -0.9924    -0.00050 | 7.85e-09
HadGEM2_AO_2xCO2          -1.5094    -1.0922    -0.00057 |    -1.5382    -1.0759    -0.00000 | 5.14e-11
HadGEM2_AO_4xCO2          -1.5601    -1.1174    -0.00030 |    -1.5629    -1.1163    -0.00000 | 9.36e-10
DePreSys_1999_2008        -1.4068    -1.2149    -0.02233 |    -1.5988    -1.1369    -0.00274 | 5.89e-10
HadGEM3_GC31_LL_MLE       -1.1972    -0.9461    -0.01298 |    -1.1218    -0.5350    -0.00971 | 1.07e-10
HadGEM3_GC31_MM_MLE       -1.1570    -0.6949    -0.01575 |    -1.0818    -0.3384    -0.00303 | 3.55e-10
Max Theorem 2 error across all 9 models (N, T, IP, B): 7.848e-09

Table 1 — Compensation-Protocol Shifts for I(+1.50 mm/d = +0.24 Sv):
Model                  | SCOMP dHu SCOMP dHl | VCOMP dHu VCOMP dHl | PCOMP dHu PCOMP dHl
FAMOUS_A_1xCO2         |   +0.0707   +0.0721 |   +0.0160   +0.0449 |   -0.0071   -0.0007
FAMOUS_B_1xCO2         |   +0.0715   +0.0850 |   +0.0190   +0.0501 |   -0.0115   -0.0006
FAMOUS_B_2xCO2         |   +0.0681   +0.0807 |   +0.0140   +0.0883 |   -0.0099   -0.0019
HadGEM2_AO_1xCO2       |   +0.0735   +0.0789 |   +0.0292   +0.0594 |   -0.0006   -0.0001
HadGEM2_AO_2xCO2       |   +0.0686   +0.0683 |   +0.0292   +0.0294 |   -0.0001   +0.0000
HadGEM2_AO_4xCO2       |   +0.0704   +0.0704 |   +0.0300   +0.0300 |   -0.0001   +0.0000
DePreSys_1999_2008     |   +0.0702   +0.0715 |   +0.0236   +0.0508 |   -0.0052   -0.0007
HadGEM3_GC31_LL_MLE    |   +0.0566   +0.0375 |   +0.0151   +0.0987 |   -0.0030   -0.0024
HadGEM3_GC31_MM_MLE    |   +0.0447   +0.0292 |   +0.0111   +0.0353 |   -0.0037   -0.0007

Atlantic-Area Sensitivity of SCOMP I(+1.50 = +0.24 Sv) across 5 PI AOGCMs:
  phi_A=0.20: dH_usn mean=+0.0526 [+0.0371, +0.0612], dH_lsn mean=+0.0504 [+0.0243, +0.0708] Sv
  phi_A=0.24: dH_usn mean=+0.0634 [+0.0447, +0.0735], dH_lsn mean=+0.0605 [+0.0292, +0.0850] Sv
  phi_A=0.28: dH_usn mean=+0.0742 [+0.0524, +0.0858], dH_lsn mean=+0.0707 [+0.0341, +0.0992] Sv
Max HadGEM3 standardized-perturbation difference (Table S3 vs MLE baseline): 0.0027 Sv

Table 2 — Standardized Bias Suite (SCOMP, phi_A=0.24) Across 6 PI Calibrations:
  I(+0.5) [CMIP6 med]     : dH_usn=+0.0215 [+0.0149,+0.0245] | dH_lsn=+0.0208 [+0.0098,+0.0283] | dW=+0.0007 [-0.0045,+0.0063] Sv
  I(+1.5) [Boot +1.5]     : dH_usn=+0.0645 [+0.0447,+0.0735] | dH_lsn=+0.0624 [+0.0292,+0.0850] | dW=+0.0022 [-0.0135,+0.0190] Sv
  I(-1.5) [Boot -1.5]     : dH_usn=-0.0645 [-0.0735,-0.0445] | dH_lsn=-0.0625 [-0.0851,-0.0295] | dW=-0.0019 [-0.0184,+0.0137] Sv
  A(+1.5) [Boot +1.5]     : dH_usn=-0.1167 [-0.1363,-0.0730] | dH_lsn=-0.0876 [-0.1258,-0.0328] | dW=-0.0291 [-0.0473,-0.0092] Sv
  A(-1.5) [CMIP6 -1.5]    : dH_usn=+0.1172 [+0.0749,+0.1363] | dH_lsn=+0.0862 [+0.0312,+0.1251] | dW=+0.0310 [+0.0100,+0.0514] Sv
  IA(+1.5) [same-sign]    : dH_usn=-0.0523 [-0.0655,-0.0289] | dH_lsn=-0.0249 [-0.0543,-0.0029] | dW=-0.0273 [-0.0348,-0.0105] Sv
  CMIP6_med (+0.5I,-0.5A) : dH_usn=+0.0605 [+0.0397,+0.0690] | dH_lsn=+0.0497 [+0.0203,+0.0656] | dW=+0.0109 [+0.0026,+0.0232] Sv
  CMIP6_hi (+1.5I,-1.5A)  : dH_usn=+0.1819 [+0.1202,+0.2070] | dH_lsn=+0.1484 [+0.0599,+0.1965] | dW=+0.0335 [+0.0080,+0.0718] Sv
Max Hopf-to-saddle-node gap shift under CMIP6_hi across 5 PI AOGCMs: 0.00719 Sv

Table 3a — Direct Diagnosed Surface Freshwater Flux Bias Effect (F_diag vs. F_DePreSys):
Model                   dF_N    dF_T   dF_Atl    dF_IP |   Hu(m)   Hu(o)     dHu |   Hl(m)   Hl(o)     dHl |      dW | H=0 (m -> o)
FAMOUS_A_1xCO2       -0.1560 +0.0200  -0.1360  -0.0290 | +0.3787 +0.1768 +0.2018 | +0.1125 -0.2096 +0.3221 | -0.1203 | ON-only -> BISTABLE
FAMOUS_B_1xCO2       -0.1470 +0.0200  -0.1270  -0.1020 | +0.2214 -0.0146 +0.2360 | -0.0797 -0.4859 +0.4062 | -0.1702 | BISTABLE -> OFF-only
HadGEM2_AO_1xCO2     -0.0780 -0.0550  -0.1330  +0.0810 | +0.1668 -0.0324 +0.1992 | -0.1495 -0.4079 +0.2583 | -0.0592 | BISTABLE -> OFF-only
HadGEM3_GC31_LL_S3   -0.0014 -0.0592  -0.0606  +0.0008 | +0.1019 +0.0442 +0.0577 | -0.0807 -0.1137 +0.0330 | +0.0246 | BISTABLE -> BISTABLE
HadGEM3_GC31_MM_S3   +0.0686 -0.0097  +0.0589  -0.3359 | -0.2243 -0.1564 -0.0679 | -0.3478 -0.2777 -0.0701 | +0.0022 | OFF-only -> OFF-only
Summary (all 5 diagnosed-flux AOGCMs): dF_Atl in [-0.1360, +0.0589] Sv (4/5 negative, 1/5 positive)
  dH_usn: mean=+0.1254, range=[-0.0679, +0.2360] Sv
  dH_lsn: mean=+0.1899, range=[-0.0701, +0.4062] Sv
  H=0 regime changes (F_diag -> F_DePreSys): 1/5 ON-only->BISTABLE (FAMOUS_A only), 2/5 BISTABLE->OFF-only (FAMOUS_B, HadGEM2-AO)
Summary (3 native Wood 2019 5-box AOGCMs): dF_Atl in [-0.1360, -0.1270] Sv (3/3 negative)
  dH_usn: mean=+0.2123, range=[+0.1992, +0.2360] Sv
  dH_lsn: mean=+0.3289, range=[+0.2583, +0.4062] Sv; 1/3 ON-only->BISTABLE

Table 3b — Robustness Checks & DePreSys Reference Monostability Audit (Request 2):
  (i) MLE-anchored diagnosed-bias removal (F_MLE -> F_MLE - (F_S3 - F_DePreSys)):
      HadGEM3_GC31_LL_MLE   : Hu +0.2211->+0.1636 (dHu=+0.0575) | Hl +0.0553->+0.0218 (dHl=+0.0336) | ON-only -> ON-only
      HadGEM3_GC31_MM_MLE   : Hu +0.1718->+0.2392 (dHu=-0.0674) | Hl +0.0116->+0.0815 (dHl=-0.0699) | ON-only -> ON-only
  (ii) Common-ocean injection of diagnosed F_diag into DePreSys_1999_2008 (baseline H_lsn=+0.1271, H_usn=+0.2098, ON-only):
      DePreSys + F_diag(FAMOUS_A_1xCO2    ): Hu=+0.4056 (dHu=+0.1958) | Hl=+0.3490 (dHl=+0.2219) | ON-only
      DePreSys + F_diag(FAMOUS_B_1xCO2    ): Hu=+0.3946 (dHu=+0.1848) | Hl=+0.3352 (dHl=+0.2082) | ON-only
      DePreSys + F_diag(HadGEM2_AO_1xCO2  ): Hu=+0.3846 (dHu=+0.1748) | Hl=+0.3134 (dHl=+0.1864) | ON-only
      DePreSys + F_diag(HadGEM3_GC31_LL_S3): Hu=+0.2837 (dHu=+0.0739) | Hl=+0.1966 (dHl=+0.0695) | ON-only
      DePreSys + F_diag(HadGEM3_GC31_MM_S3): Hu=+0.1330 (dHu=-0.0768) | Hl=+0.0287 (dHl=-0.0983) | ON-only
      Common-ocean range: dH_usn=[-0.0768, +0.1958] (mean +0.1105), dH_lsn=[-0.0983, +0.2219] (mean +0.1175) Sv; 0/5 cross H_lsn=0
  (iii) DePreSys K_N audit: K_N=17.07 Sv (Wood Table 1) gives H_lsn=+0.1271 Sv (ON-only, W=0.0827 Sv);
        H_lsn crosses 0 at K_N*=11.11 Sv; at AOGCM-like K_N=5.50 Sv, DePreSys has H_lsn=-0.3238, H_usn=+0.1166, W=0.4404 Sv (BISTABLE).

Table 4 — Jacobian Ratio (dH_usn/dp) / (dB_ov/dp) in FAMOUS_A, FAMOUS_B, HadGEM2-AO:
  FAMOUS_A_1xCO2    : FN= +6.22, FT= +5.74, FIP(PCOMP)= -0.51, FIP(SCOMP)= +3.70, KN=+30.71, KS= +6.53, dT= +15.20, gamma= -0.65
  FAMOUS_B_1xCO2    : FN=+12.19, FT=+10.60, FIP(PCOMP)= -0.62, FIP(SCOMP)= +4.60, KN=+32.88, KS=+10.92, dT= -85.78, gamma= -0.71
  HadGEM2_AO_1xCO2  : FN= +1.76, FT= +1.53, FIP(PCOMP)= -2.17, FIP(SCOMP)= +1.59, KN= +3.90, KS= +1.62, dT=  +3.58, gamma= -2.37

================================================================================
SECTION 2: CESM-CALIBRATED 5-BOX E-CCM REDUCTION & INVARIANCE (THEOREM 3)
================================================================================
E-CCM AUTO-07p check (egusphere-2025-14): xi=0 E1=0.48612 (0.4861), E2=0.18570 (0.1857); xi=1 E1=0.83495 (0.83495); dT=+5C W=0.2224 (0.22)
Theorem 3 Southern-Entrance Invariance |E1(dE_ts=+0.25 Sv) - E1(0)| = 1.665e-16 Sv (exact zero)

Table 5 — E-CCM Sensitivities & Coupled-Feedback Shifts (xi=0.0, 0.5):
  Isothermal CCM    xi=0.0: E2=0.0597, E1=0.3532, W=0.2934 | dE1/d(t,ts,n)=(-0.6204,-0.0000,-1.0000) | dE2/d(t,ts,n)=(-0.3169,+0.0062,-1.0000)
  Isothermal CCM    xi=0.5: E2=0.0907, E1=0.4366, W=0.3459 | dE1/d(t,ts,n)=(-0.7614,-0.0000,-1.2386) | dE2/d(t,ts,n)=(-0.4813,+0.0094,-1.5187)
  E-CCM (+Temp)     xi=0.0: E2=0.1857, E1=0.4861, W=0.3004 | dE1/d(t,ts,n)=(-0.5983,+0.0000,-1.0000) | dE2/d(t,ts,n)=(-0.3169,+0.0062,-1.0000)
  E-CCM (+Temp)     xi=0.5: E2=0.2820, E1=0.6102, W=0.3282 | dE1/d(t,ts,n)=(-0.7405,-0.0000,-1.2595) | dE2/d(t,ts,n)=(-0.4813,+0.0094,-1.5187)
  E-CCM (+Temp+Ice) xi=0.0: E2=0.1857, E1=0.4832, W=0.2975 | dE1/d(t,ts,n)=(-0.6018,-0.0000,-1.0000) | dE2/d(t,ts,n)=(-0.3169,+0.0062,-1.0000)
  E-CCM (+Temp+Ice) xi=0.5: E2=0.2820, E1=0.6047, W=0.3227 | dE1/d(t,ts,n)=(-0.7454,-0.0000,-1.2546) | dE2/d(t,ts,n)=(-0.4813,+0.0094,-1.5187)
  Cimatoribus offset (Isothermal CCM): E2=0.05973, E(FovS=0)=0.06544, Delta_E=-0.00571 Sv
  Cimatoribus offset (CESM E-CCM (+Temp)): E2=0.18570, E(FovS=0)=0.06544, Delta_E=+0.12026 Sv
  E-CCM xi=0.0 A(+1.5): +0.15t: Temp (dE1=-0.0894, dE2=-0.0475, dW=-0.0419) | +Ice (dE1=-0.0900, dE2=-0.0475)
  E-CCM xi=0.0 IO(+1.5) SCOMP : Temp (dE1=+0.0400, dE2=+0.0280, dW=+0.0120) | +Ice (dE1=+0.0401, dE2=+0.0280)
  E-CCM xi=0.0 CMIP6_hi       : Temp (dE1=+0.1051, dE2=+0.0583, dW=+0.0469) | +Ice (dE1=+0.1056, dE2=+0.0583)
  E-CCM xi=0.5 A(+1.5): +0.15t: Temp (dE1=-0.1109, dE2=-0.0722, dW=-0.0387) | +Ice (dE1=-0.1117, dE2=-0.0722)
  E-CCM xi=0.5 IO(+1.5) SCOMP : Temp (dE1=+0.0498, dE2=+0.0425, dW=+0.0073) | +Ice (dE1=+0.0499, dE2=+0.0425)
  E-CCM xi=0.5 CMIP6_hi       : Temp (dE1=+0.1300, dE2=+0.0885, dW=+0.0415) | +Ice (dE1=+0.1307, dE2=+0.0885)

================================================================================
SECTION 3: REDUCED-BUDGET IDENTITIES, (2*chi-1) THEOREM & 39 CMIP6 MODELS
================================================================================
van Westen et al. (2025) check: CESM FH_c=0.4425 (0.44), FH_0=0.2877, W_red=0.1548
Arumi-Planas Obs (17.0, -0.15): FH_c=0.2223 (0.22), FH_0=-0.1949, W_red=0.4172
GLORYS12V1 Rean. (16.3, -0.10): FH_c=0.2280, FH_0=-0.1305, W_red=0.3585

Theorem 4 — Exact (2*chi - 1) Basin-Transmission Sign-Reversal (dS_in = -0.30 g/kg from GLORYS12V1):
  chi=0.00: Psi0=16.30, FovS=+0.0397 | dFH_c=+0.0881, dFH_0=+0.1823, dW_red=-0.0943 Sv
  chi=0.25: Psi0=15.58, FovS=+0.0046 | dFH_c=+0.0422, dFH_0=+0.1365, dW_red=-0.0943 Sv
  chi=0.50: Psi0=14.86, FovS=-0.0275 | dFH_c=-0.0000, dFH_0=+0.0943, dW_red=-0.0943 Sv
  chi=0.75: Psi0=14.14, FovS=-0.0564 | dFH_c=-0.0387, dFH_0=+0.0556, dW_red=-0.0943 Sv
  chi=1.00: Psi0=13.42, FovS=-0.0823 | dFH_c=-0.0737, dFH_0=+0.0205, dW_red=-0.0943 Sv

Table 6 — 39-Model CMIP6 Ensemble Coexistence Shifts & Quadratic Shapley Decomposition (vs GLORYS12V1):
  All 39 CMIP6 (N=39):
    dFH_c : mean=+0.1039, med=+0.0689, IQR=[-0.0747, +0.2440], range=[-0.2275, +0.5699]
    dFH_0 : mean=+0.1938, med=+0.2089, IQR=[+0.0369, +0.3676], range=[-0.2148, +0.7787]
    dW_red: mean=-0.0899, med=-0.1092, IQR=[-0.1430, -0.0189], range=[-0.3356, +0.1000]
    ASW   : mean=+0.0993, med=+0.0779, IQR=[+0.0444, +0.1346], range=[-0.0211, +0.3900]
    NADW  : mean=+0.0537, med=+0.0519, IQR=[+0.0204, +0.0736], range=[-0.0704, +0.2992]
    AAIW  : mean=-0.0439, med=-0.0518, IQR=[-0.0592, -0.0340], range=[-0.0739, +0.0143]
    AABW  : mean=+0.0047, med=+0.0054, IQR=[+0.0000, +0.0119], range=[-0.0074, +0.0293]
    Psi_0 : mean=-0.0033, med=-0.0336, IQR=[-0.0821, +0.0383], range=[-0.1536, +0.3053]
  26 pos-biased (FovS>=-0.05) (N=26):
    dFH_c : mean=+0.2126, med=+0.2032, IQR=[+0.0740, +0.3709], range=[-0.0956, +0.5699]
    dFH_0 : mean=+0.3164, med=+0.2809, IQR=[+0.2119, +0.4138], range=[+0.0625, +0.7787]
    dW_red: mean=-0.1039, med=-0.1126, IQR=[-0.1487, -0.0789], range=[-0.3356, +0.1000]
    ASW   : mean=+0.1359, med=+0.1181, IQR=[+0.0785, +0.1695], range=[+0.0418, +0.3900]
    NADW  : mean=+0.0779, med=+0.0631, IQR=[+0.0520, +0.0788], range=[+0.0319, +0.2992]
    AAIW  : mean=-0.0403, med=-0.0511, IQR=[-0.0588, -0.0212], range=[-0.0716, +0.0143]
    AABW  : mean=+0.0030, med=+0.0030, IQR=[-0.0051, +0.0070], range=[-0.0074, +0.0179]
    Psi_0 : mean=+0.0431, med=+0.0152, IQR=[-0.0382, +0.0994], range=[-0.1255, +0.3053]
  13 realistic (FovS<-0.05) (N=13):
    dFH_c : mean=-0.1135, med=-0.1180, IQR=[-0.1682, -0.0664], range=[-0.2275, -0.0008]
    dFH_0 : mean=-0.0514, med=-0.0142, IQR=[-0.1451, +0.0258], range=[-0.2148, +0.0502]
    dW_red: mean=-0.0621, med=-0.0483, IQR=[-0.1166, -0.0126], range=[-0.1704, +0.0620]
    ASW   : mean=+0.0260, med=+0.0232, IQR=[+0.0000, +0.0469], range=[-0.0211, +0.0772]
    NADW  : mean=+0.0052, med=+0.0115, IQR=[+0.0054, +0.0174], range=[-0.0704, +0.0317]
    AAIW  : mean=-0.0512, med=-0.0521, IQR=[-0.0653, -0.0488], range=[-0.0739, +0.0059]
    AABW  : mean=+0.0080, med=+0.0054, IQR=[+0.0000, +0.0119], range=[+0.0000, +0.0293]
    Psi_0 : mean=-0.0960, med=-0.1049, IQR=[-0.1430, -0.0337], range=[-0.1536, -0.0125]

Selected Individual Coupled Models (vs GLORYS12V1 Reanalysis):
  Model              AMOC   FovS   FH_c   dFH_c    FH_0   dFH_0      dW |    ASW   NADW   AAIW    Psi
  HR-CESM            16.6  +0.09  0.361  +0.133  +0.117  +0.248  -0.115 | +0.097 +0.058 -0.032 +0.009
  LR-CESM            17.5  +0.05  0.362  +0.134  +0.065  +0.195  -0.061 | +0.108 +0.038 -0.038 +0.039
  CanESM5            10.9  -0.06  0.106  -0.122  -0.083  +0.048  -0.170 | +0.077 +0.006 -0.065 -0.146
  CESM2              17.4  +0.18  0.453  +0.225  +0.233  +0.364  -0.139 | +0.164 +0.075 -0.034 +0.034
  FGOALS-f3-L        14.5  +0.49  0.671  +0.443  +0.648  +0.779  -0.336 | +0.390 +0.151 -0.072 -0.027
  GFDL-CM4           16.2  +0.06  0.327  +0.099  +0.078  +0.209  -0.110 | +0.083 +0.032 -0.019 -0.003
  HadGEM3-GC31-LL    14.7  +0.11  0.319  +0.091  +0.145  +0.276  -0.185 | +0.125 +0.072 -0.059 -0.047
  HadGEM3-GC31-MM    15.2  +0.01  0.262  +0.034  +0.013  +0.144  -0.109 | +0.081 +0.043 -0.050 -0.034
  MPI-ESM1-2-HR      13.2  -0.06  0.162  -0.066  -0.080  +0.050  -0.117 | +0.042 +0.030 -0.053 -0.090
  NESM3               8.4  -0.24  0.001  -0.227  -0.345  -0.215  -0.013 | -0.021 +0.032 -0.074 -0.154
  NorESM2-LM         22.3  +0.23  0.667  +0.439  +0.291  +0.422  +0.017 | +0.140 +0.098 -0.007 +0.208
  TaiESM1            20.2  +0.34  0.671  +0.443  +0.434  +0.565  -0.122 | +0.267 +0.089 -0.015 +0.117

243-Point Feedback Parameter Uncertainty Bounds:
  All 39 mean dFH_c     : [+0.0803, +0.1238] Sv
  26 pos-bias mean dFH_c: [+0.1603, +0.2721] Sv
  26 pos-bias mean dFH_0: [+0.2491, +0.3665] Sv
  CESM1.0.5 vs Obs dFH_c: [+0.1553, +0.2719] Sv

================================================================================
SECTION 4: QUANTITATIVE CROSS-VALIDATION AGAINST PUBLISHED 3D MODELS
================================================================================
  POP2 I(+1.50)  : reduced pred dFH_c=+0.0406 Sv | published dS1=+0.0300 Sv (same sign; ratio=1.35)
  POP2 I(-1.50)  : reduced pred dFH_c=-0.0580 Sv | published dS1=-0.0400 Sv (same sign; ratio=1.45)
  POP2 A(+1.50)  : reduced pred dFH_c=-0.1142 Sv | published dS1=-0.0500 Sv (same sign; ratio=2.28)
  CXS  I(+1.50)  : reduced pred dFH_c=+0.0375 Sv | published dS1=+0.0900 Sv (same sign; ratio=0.42)
  CXS  I(-1.50)  : reduced pred dFH_c=-0.0666 Sv | published dS1=-0.1000 Sv (same sign; ratio=0.67)
  CXS  A(+1.50)  : reduced pred dFH_c=-0.1167 Sv | published dS1=-0.1050 Sv (same sign; ratio=1.11)
  Dijkstra & van Westen (2024) 0.52 Sv IO bias: Global/Pacific ratio = 7.58x (L1), 21.5x (L2)
  Liu et al. (2014) CCSM3 CTL->ADJ: dFH_c=-0.093 Sv, dFH_0=-0.203 Sv
  Liu et al. (2014) AR4 nonFA->FA : dFH_c=-0.109 Sv, FH_0: +0.113 -> -0.105 Sv

ALL ASSERTIONS PASSED SUCCESSFULLY in 9.97 s.
```

## Sources

Every source cited below was directly downloaded/opened and verified verbatim:

1. **Dijkstra, H. A. & van Westen, R. M. (2026)**, *"The Probability of an AMOC Collapse Onset in the Twenty-First Century"*, *Annu. Rev. Mar. Sci.* 18:23–46. DOI: `https://doi.org/10.1146/annurev-marine-040324-024822`; open PDF: `https://research-portal.uu.nl/ws/files/281914632/annurev-marine-040324-024822.pdf`.
2. **Boot, A. A. & Dijkstra, H. A. (2025)**, *"Physics of AMOC multistable regime shifts due to freshwater biases in an EMIC"*, *Earth Syst. Dynam.* 16:1221–1235. DOI: `https://doi.org/10.5194/esd-16-1221-2025`; official XML/PDF: `https://esd.copernicus.org/articles/16/1221/2025/`.
3. **Boot, A. A. & Dijkstra, H. A. (2026)**, *"The effect of freshwater biases on AMOC stability across the model complexity spectrum"*, *Climate Dynamics* 64:409. DOI: `https://doi.org/10.1007/s00382-026-08356-0`; open access full text: `https://link.springer.com/article/10.1007/s00382-026-08356-0`.
4. **Dijkstra, H. A. & van Westen, R. M. (2024)**, *"The Effect of Indian Ocean Surface Freshwater Flux Biases on the Multi-Stable Regime of the AMOC"*, *Tellus A* 76(1):90–100. DOI: `https://doi.org/10.16993/tellusa.3246`; arXiv: `https://arxiv.org/abs/2308.11751`.
5. **Liu, W., Liu, Z. & Brady, E. C. (2014)**, *"Why Is the AMOC Monostable in Coupled General Circulation Models?"*, *J. Clim.* 27:2427–2443. DOI: `https://doi.org/10.1175/JCLI-D-13-00264.1`; PDF: `https://aos.wisc.edu/~zliu/publications/14_JC_LiuWetal_AMOCbias.pdf`.
6. **van Westen, R. M. & Dijkstra, H. A. (2024)**, *"Persistent climate model biases in the Atlantic Ocean's freshwater transport"*, *Ocean Sci.* 20:549–567 (Table A1, p. 565). DOI: `https://doi.org/10.5194/os-20-549-2024`.
7. **van Westen, R. M., Vanderborght, E. & Dijkstra, H. A. (2025)**, *"A Saddle-Node Bifurcation is Causing the AMOC Collapse in the Community Earth System Model"*, *EGUsphere* preprint (Eqs. 2–15, Sect. 3–4). DOI: `https://doi.org/10.5194/egusphere-2025-14`; official E-CCM code & initialization parameters: `https://github.com/RenevanWesten/E-CCM` (`Data/E-CCM/Initalisation/MOC_box_model_lambda_a_0_0000035.txt`, `Program/E-CCM/MOC_model.py`).
8. **Vanderborght, E., van Westen, R. M. & Dijkstra, H. A. (2025)**, *"Feedback Processes causing an AMOC Collapse in the Community Earth System Model"*, *J. Clim.* 38(19):5083–5102. DOI: `https://doi.org/10.1175/JCLI-D-24-0570.1`; arXiv: `https://arxiv.org/abs/2410.03236`.
9. **van Westen, R. M., Börner, R. & Dijkstra, H. A. (2026)**, *"Failure to track a stable AMOC state under rapid climate change"*, arXiv: `https://arxiv.org/abs/2602.09964`.
10. **Wood, R. A., Rodríguez, J. M., Smith, R. S., Jackson, L. C. & Hawkins, E. (2019)**, *"Observable, low-order dynamical controls on thresholds of the Atlantic meridional overturning circulation"*, *Clim. Dyn.* 53:6815–6834 (Table 1, Eqs. 1–18). DOI: `https://doi.org/10.1007/s00382-019-04956-1`; open AAM PDF: `https://centaur.reading.ac.uk/87278/1/clim_dyn_V4_RESUB_notrack_190717.pdf`.
11. **Alkhayuon, H., Ashwin, P., Jackson, L. C., Quinn, C. & Wood, R. A. (2019)**, *"Basin bifurcations, oscillatory instability and rate-induced thresholds for Atlantic meridional overturning circulation in a global oceanic box model"*, *Proc. R. Soc. A* 475:20190051 (Tables 1–6). DOI: `https://doi.org/10.1098/rspa.2019.0051`; arXiv: `https://arxiv.org/abs/1901.10111`.
12. **Chapman, R., Ashwin, P., Baker, J. & Wood, R. A. (2024)**, *"Quantifying risk of a noise-induced AMOC collapse from northern and tropical Atlantic Ocean variability"*, *Environ. Res. Commun.* 6(11):111003 (Supporting Information Tables S2–S4, Eq. S7). DOI: `https://doi.org/10.1088/2515-7620/ad8f98`; arXiv: `https://arxiv.org/abs/2405.10929`.
13. **Cimatoribus, A. A., Drijfhout, S. S. & Dijkstra, H. A. (2014)**, *"Meridional overturning circulation: stability and ocean feedbacks in a box model"*, *Clim. Dyn.* 42:311–328 (Eqs. 10–11, Appendix). DOI: `https://doi.org/10.1007/s00382-012-1576-9`; arXiv: `https://arxiv.org/abs/1211.1289`.

## Comparison with known results

1. **Quantitative comparison with Dijkstra & van Westen (2024, *Tellus A*, $4^\circ$ implicit ocean + EBM):** They found that a $+0.52\text{ Sv}$ Indian Ocean bias shifts $(L_1, L_2)$ by $(+0.091, +0.086)\text{ Sv}$ ($+0.175, +0.165\text{ Sv/Sv}$) under global compensation versus $(+0.012, +0.004)\text{ Sv}$ ($+0.023, +0.008\text{ Sv/Sv}$) under Pacific compensation—a $7.58\times$ ($L_1$) and $21.5\times$ ($L_2$) disparity with no analytical formula provided. Theorem 2 explains this quantitatively: uniform global surface compensation injects $-\phi_A \gamma_I$ directly into the Atlantic, yielding $+\phi_A/\eta_{\mathrm{eff}} \approx +0.18\text{ to }+0.25\text{ Sv/Sv}$ for high-latitude hosing (and $+0.29\text{ to }+0.31\text{ Sv/Sv}$ for $20^\circ$–$50^\circ\text{N}$ hosing) with nearly rigid shifts of both $L_1$ and $L_2$; Theorem 4's $(2\chi-1)$ law simultaneously explains why Pacific-compensated Indian Ocean freshening produces a near-zero $+0.023\text{ Sv/Sv}$ shift when $\chi \approx 0.45\text{–}0.50$.
2. **Quantitative comparison with Boot & Dijkstra (2025, *ESD*, CLIMBER-X) & Boot & Dijkstra (2026, *Clim. Dyn.*, $1^\circ$ POP2 vs. CLIMBER-X):**
   - *Literature erratum noted from direct full-text audit:* Boot & Dijkstra (2026, Abstract) prints *"negative (positive) biases in the Indian Ocean tend to stabilize (destabilize) the AMOC"*, which is inverted relative to their actual simulations in Sect. 3.1, Sect. 3.2, Fig. 3a,c,e, and Sect. 4, where `I(+1.50)` (freshening) stabilizes ($\Delta S_1 \approx +0.03\text{ Sv}$ in POP2, $+0.09\text{ Sv}$ in CXS, $+0.11\text{ Sv}$ in CXF) and `I(-1.50)` (salinifying) destabilizes ($\Delta S_1 \approx -0.04\text{ Sv}$ in POP2, $-0.10\text{ Sv}$ in CXS, $-0.08\text{ Sv}$ in CXF), matching Boot & Dijkstra (2025).
   - *Quantitative cross-validation:* For `I(+1.50) = +0.24 Sv` under `SCOMP`, our 5-box AOGCM suite predicts $\Delta H_{\mathrm{usn}} = +0.065\text{ Sv}$ ($[+0.045, +0.074]\text{ Sv}$; E-CCM $+0.040\text{ to }+0.050\text{ Sv}$), cleanly bracketing POP2 ($+0.03\text{ Sv}$) and CLIMBER-X ($+0.09\text{ Sv}$), with nearly rigid shift $\Delta H_{\mathrm{lsn}} = +0.062\text{ Sv}$ matching CLIMBER-X ($\Delta S_2 \approx +0.07\text{ Sv}$). For Atlantic dipole `A(+1.50)` (net $+0.15\text{ Sv}$), our 5-box suite predicts $\Delta H_{\mathrm{usn}} = -0.117\text{ Sv}$ (E-CCM $-0.089\text{ to }-0.111\text{ Sv}$; reduced model $-0.117\text{ Sv}$), matching CLIMBER-X ($-0.11\text{ Sv}$) and shrinking hysteresis width ($\Delta W = -0.029\text{ to }-0.042\text{ Sv}$), whereas POP2 shows a smaller $-0.05\text{ Sv}$ shift due to its uncoupled atmosphere and destabilizing gyre response (Boot & Dijkstra 2026, Fig. 5). Applying Theorem 4 directly to the Fig. 2b $(\Delta\Psi_0, \Delta F_{\mathrm{ovS}})$ shifts reproduces the same sign across all 6 single-basin POP2 and CXS experiments (within factors $1.35\times\text{–}2.28\times$ for POP2 and $0.42\times\text{–}1.11\times$ for CXS), while POP2's anomalous `IA(-1.50)` South Atlantic Rossby-wave reorganization ($\Delta S_1 \approx -0.11\text{ Sv}$) confirms a genuine eddy/gyre mechanism outside reduced-order models.
3. **Quantitative comparison with Liu, Liu & Brady (2014, *J. Clim.*, CCSM3 & 12 AR4 CGCMs):** Flux adjustment in CCSM3 shifted $M_{\mathrm{ovS}}$ from $-0.013$ to $-0.170\text{ Sv}$ ($\Delta M_{\mathrm{ov}}$ from $+0.114$ to $-0.108\text{ Sv}$), converting CCSM3 from monostable to bistable; across 12 AR4 models, flux adjustment shifted mean $M_{\mathrm{ovS}}$ from $+0.087$ to $-0.081\text{ Sv}$. Theorem 4 yields $\Delta F_H^{(0)} = -0.203\text{ Sv}$ ($\Delta F_H^c = -0.093\text{ Sv}$) for CCSM3 and moves the AR4 ensemble $F_H^{(0)}$ across zero from $+0.113$ to $-0.105\text{ Sv}$. By contrast, in the 5-box diagnosed-flux analysis (Table 3a–b), replacing $\mathbf{F}^{\mathrm{diag}} \to \mathbf{F}^{\mathrm{DePreSys}}$ shifts $H_{\mathrm{lsn}}$ across zero from monostable ON to bistable in only 1/5 coupled AOGCMs (`FAMOUS_A`; 1/3 in Wood et al. 2019), while pushing `FAMOUS_B` and `HadGEM2-AO` to $H_{\mathrm{usn}} < 0$ (OFF-only) and leaving `DePreSys_1999_2008` itself monostable ON ($H_{\mathrm{lsn}} = +0.127\text{ Sv}$) due to its large $K_N = 17.07\text{ Sv}$—demonstrating that in Wood's 5-box calibrations, internal ocean-transport parameter biases strongly compensate surface freshwater flux biases.
4. **Extension beyond Wood et al. (2019), Alkhayuon et al. (2019), Chapman et al. (2024), and van Westen et al. (2025):**
   - We reproduce Alkhayuon et al. (2019) Table 2 (`FAMOUS_B 1xCO2` $H_{\mathrm{lsn}}, H_{\mathrm{Hopf}}, H_{\mathrm{usn}}$ within $3\times 10^{-4}\text{ Sv}$), Wood et al. (2019) Fig. 5 transient $H_{\mathrm{crit}}$ across all 7 calibrations within $\le 0.012\text{ Sv}$, and van Westen et al. (2025) E-CCM AUTO-07p bifurcations ($E_A^1 = 0.48612, E_A^2 = 0.18570, E_A^1(\xi=1) = 0.83495\text{ Sv}$) and reduced-budget CESM/obs thresholds ($0.4425 / 0.2223\text{ Sv}$) to all published digits.
   - Beyond these single-state checks, we provide: (i) proved closed-form master equations and sensitivity theorems (Theorems 1–4); (ii) the first multi-model 5-box & E-CCM shift tables under `SCOMP`/`VCOMP`/`PCOMP` and diagnosed-flux comparison against DePreSys (also revealing `HadGEM2-AO 4xCO2`'s near-cusp collapse $W_{\mathrm{eq}} = 0.0002\text{ Sv}$, DePreSys's $K_N$-driven monostability $H_{\mathrm{lsn}} = +0.127\text{ Sv}$, and the $+0.120\text{ Sv}$ thermal Cimatoribus offset in E-CCM); (iii) the $B_{\mathrm{ov}}$ insufficiency Jacobian reconciling Wood et al. (2019) and van Westen & Dijkstra (2024); and (iv) the first full 39-model CMIP6 coexistence-boundary shift distribution and quadratic Shapley water-mass decomposition, uncovering both the bimodal bias split (26 over-stabilized vs. 13 weak-AMOC under-stabilized models) and the $\approx 29\%$ AAIW bias-masking effect.
