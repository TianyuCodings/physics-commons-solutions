# Conditional Bayesian Bound on the QGP Resolution Length Under Prompt Smooth Thermal Screening and Cross-Model Evidence Assessment (PC-000198)

## Result

We establish converged fine-grid (`49 c_q x 121 R_res`, $\Delta R_{\rm res} = 0.025$), correlated-systematic Bayesian constraints on the quark–gluon plasma (QGP) parton-shower resolution length $L_{\rm res}(T) = \frac{R_{\rm res}\hbar c}{\pi T_{\rm ref}}(T_{\rm ref}/T)^{\gamma}$ ($T_{\rm ref} = 0.30\text{ GeV}$), its temperature-scaling exponent $\gamma$, and the critical decoherence angle $\theta_{\rm res}(p_T, T, L)$ across four independent $\sqrt{s_{NN}} = 5.02\text{ TeV}$ LHC jet-substructure measurements (**236 data points** total, plus an independent **166-point HEPData-only** dataset excluding vector-digitized data), together with cross-model Bayesian evidence comparisons, a 126-cell multi-factor systematic matrix, exact dataset-tension diagnostics, closed-form expanding-medium decoherence relations, and a four-stage selection-bias decomposition.

**All headline values for $R_{\rm res}$ below are strictly conditional on the assumed prompt smooth-screening ($\gamma = 1$) model.** As quantified in Result 2, while current LHC Run-2 data decisively exclude both fully coherent ($L_{\rm res} = \infty$) and fully incoherent ($L_{\rm res} = 0$) quenching, global Bayesian evidence across both the 236-point and 166-point datasets favors the fixed invariant-mass cutoff ($Q_{\rm med}$, no spatial resolution length) and constant-$L_{\rm res}$ ($\gamma = 0$) variants over prompt smooth screening ($\gamma = 1$).

1. **Model-Conditional Fine-Grid Bayesian Bound on $L_{\rm res}(T) = R_{\rm res}/(\pi T)$ (Conditional on Prompt Smooth Thermal Screening, $\gamma = 1$):**
   - **Combined 4-experiment fit (236 points: ATLAS `2211.11470` + ATLAS `2504.04805` + ALICE `2107.12984` + CMS `2405.02737`, running thermal coupling $\alpha_s(2\pi T)$, correlated systematics $\rho_{\rm sys} = 0.5$, conditional on prompt smooth screening $r_\perp(t) = \theta t$):**
     $$R_{\rm res} \equiv \pi T L_{\rm res}(T) = 1.314^{+0.082}_{-0.078}\ \text{(68\% stat+exp)},\qquad [1.165,\, 1.477]\ \text{(95\% stat+exp)}, \qquad \chi^2/\mathrm{dof} = 288.0/234 = 1.23$$
     ($\chi^2/\mathrm{dof} = 219.1/234 = 0.94$ for $\rho_{\rm sys} = 0$), corresponding at $T = 0.30\text{ GeV}$ to
     $$L_{\rm res}(T = 0.30\text{ GeV}) = 0.275^{+0.017}_{-0.016}\ \text{(stat+exp, conditional on prompt smooth screening)}\text{ fm}.$$
     Grid-convergence checks across `11x25`, `25x61`, `49x121`, and `97x241` ($\Delta R_{\rm res} = 0.0125$) verify that the `49x121` production quantiles are converged to $\max|\Delta\text{quantile}| = 0.0025$ and $|\Delta\ln Z| = 10^{-5}$.
   - **Independent HEPData-only extraction (166 points: ATLAS `2211.11470` + ALICE `2107.12984` + CMS `2405.02737`, excluding `2504.04805`):**
     - Prompt separation ($r_\perp = \theta t$):
       $$R_{\rm res} = 1.013^{+0.100}_{-0.090}\ \text{(68\%)},\qquad [0.844,\, 1.217]\ \text{(95\%)},\qquad L_{\rm res}(0.30\text{ GeV}) = 0.212^{+0.021}_{-0.019}\text{ fm},\qquad \chi^2/\mathrm{dof} = 191.9/164 = 1.17.$$
     - Formation-time-delayed separation ($r_\perp = \theta\max(t - t_f, 0)$):
       $$R_{\rm res} = 0.663^{+0.154}_{-0.172}\ \text{(68\%)},\qquad [0.283,\, 0.959]\ \text{(95\%)},\qquad L_{\rm res}(0.30\text{ GeV}) = 0.139^{+0.032}_{-0.036}\text{ fm},\qquad \chi^2/\mathrm{dof} = 204.4/164 = 1.25.$$
   - **Multi-Factor Systematic Envelopes ($\gamma = 1$, fine `49x121` grid, unclipped $c_q$ priors):**
     Changing one setting at a time (OAT) around the 236-point prompt baseline underestimates the combined systematic uncertainty because dataset selection, dipole-separation prescription, systematic-correlation modeling ($\rho_{\rm sys}$), and medium parameters shift $R_{\rm res}$ additively. We therefore report explicit tiered envelopes:
     - **One-at-a-time (OAT) 20-variant range only** (around `ALL_236` prompt, $\rho_{\rm sys}=0.5$): $R_{\rm res} \in [1.013, 1.625]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.212, 0.340]\text{ fm}$). *Not* a full systematic envelope.
     - **Fixed-medium multi-factor 10-cell grid** (5 dataset subsets $\times$ Prompt/Delayed at nominal medium, $\rho_{\rm sys}=0.5$):
       $$R_{\rm res} \in [0.645,\, 1.625] \quad \Longleftrightarrow \quad L_{\rm res}(0.30\text{ GeV}) \in [0.135,\, 0.340]\text{ fm},$$
       which explicitly encompasses the HEPData-only delayed fit ($R_{\rm res} = 0.663$, 95% $[0.283, 0.959]$) and the ATLAS `2211.11470`-only delayed fit ($R_{\rm res} = 0.645$, 95% $[0.275, 0.942]$).
     - **Multi-experiment multi-factor grid** (`ALL_236` and `HEP_166` $\times$ Prompt/Delayed $\times$ 13 medium/QCD/vacuum variations at $\rho_{\rm sys}=0.5$):
       $$R_{\rm res} \in [0.371,\, 1.554] \quad \Longleftrightarrow \quad L_{\rm res}(0.30\text{ GeV}) \in [0.078,\, 0.325]\text{ fm},$$
       spanning `HEP_166 + Delayed + tau0 = 0.4 fm` ($0.371$, 95% $[0.078, 0.645]$) to `ALL_236 + Prompt + tau0 = 0.8 fm` ($1.554$, 95% $[1.383, 1.742]$).
     - **126-cell multi-factor grid** (the union of **30** cells `[5 dataset subsets × Prompt/Delayed × ρ_sys ∈ {0.0, 0.5, 0.75}]` at nominal medium plus **96** cells `[4 dataset subsets (excluding LOO_2211) × Prompt/Delayed × 12 shifted medium/QCD/vacuum variations]` at $\rho_{\rm sys} = 0.5$):
       $$R_{\rm res} \in [0.303,\, 1.941] \quad \Longleftrightarrow \quad L_{\rm res}(0.30\text{ GeV}) \in [0.064,\, 0.406]\text{ fm},$$
       spanning `ATLAS 2211 + Delayed + rho_sys = 0.0` ($0.303$, 95% $[0.065, 0.760]$; `HEP_166 + Delayed + rho_sys = 0.0` gives $0.331$) to `ATLAS 2504 + Prompt + tau0 = 0.8 fm` ($1.941$, 95% $[1.637, 2.298]$). *(Note: this 126-cell design does not form the full $5\times 2\times 3\times 13 = 390$-cell Cartesian product; simultaneously combining shifted media with non-nominal $\rho_{\rm sys}$ widens the extremes further, down to $R_{\rm res} \approx 0.16$ for `ATLAS 2211`/`HEP_166 + Delayed + tau0 = 0.4 fm + rho_sys = 0.0` and up to $\approx 2.04$ for `ATLAS 2504 + Prompt + tau0 = 0.8 fm + rho_sys = 0.75`.)*
     - **Strong-coupling Holographic Kernel B cross-check** exhibits the exact same multi-factor shift: $R_{\rm res} = 1.632$ (`ALL_236` prompt), $1.252$ (`ALL_236` delayed), $1.224$ (`HEP_166` prompt), and $0.711$ (`HEP_166` delayed).
   - **Mutual Tension Between Single-Dataset Fits (ATLAS `2504.04805` vs. ATLAS `2211.11470`):**
     Under the shared two-prong smooth-screening ($\gamma=1$) framework at $\rho_{\rm sys}=0.5$, the two ATLAS measurements yield **non-overlapping 95% credible intervals** under both dipole-separation prescriptions:
     - **Prompt:** ATLAS `2504.04805`-only ($70$ pts) gives $R_{\rm res} = 1.620$, 68% $[1.489, 1.756]$, **95% $[1.369, 1.891]$** (rising to $1.656$, 95% $[1.384, 1.982]$ on an unclipped $c_q \in [15, 36]$ prior), whereas ATLAS `2211.11470`-only ($144$ pts) gives $R_{\rm res} = 1.030$, 68% $[0.937, 1.131]$, **95% $[0.856, 1.237]$** — a non-overlapping 95% gap of $+0.132$, **$3.60\sigma$** 1D tension, $P(R_{2504} \le R_{2211}) = 1.75 \times 10^{-4}$, and joint 2D tension $\Delta\chi^2_{\rm 2D} = 27.4$ for 2 shared parameters.
     - **Delayed:** ATLAS `2504.04805`-only gives $R_{\rm res} = 1.409$, **95% $[1.147, 1.687]$**, versus ATLAS `2211.11470`-only $R_{\rm res} = 0.645$, **95% $[0.275, 0.942]$** — still non-overlapping (gap $+0.206$, **$3.60\sigma$**, $P(R_{2504} \le R_{2211}) = 6.36 \times 10^{-5}$, $\Delta\chi^2_{\rm 2D} = 19.6$).
     - Physically, ATLAS `2504.04805` measures reclustered large-$R$ ($R=1.0$) jets built from $R=0.2$ ($p_T > 35\text{ GeV}$) subjets with charged-track Soft Drop ($z_{\rm cut}=0.15$), whereas `2211.11470` measures inclusive $R=0.4$ jets ($z_{\rm cut}=0.2$); mapping both onto a single shared two-prong $(c_q, R_{\rm res})$ parameterization creates genuine dataset-model tension.
   - **No Model-Independent Agreement with the Debye Screening Length:**
     Relative to the 1-loop thermal QCD Debye length $\lambda_D(T) = [g(2\pi T)\,T\sqrt{1+N_f/6}]^{-1} = 0.258\text{ fm}$ at $T = 0.30\text{ GeV}$, the conditional 236-point prompt baseline sits at $L_{\rm res}/\lambda_D = 1.07$, whereas the HEPData-only delayed fit gives $L_{\rm res}(0.30\text{ GeV}) = 0.139\text{ fm} = 0.54\,\lambda_D$ (about half of $\lambda_D$), the fixed-medium 10-cell envelope spans $0.52\text{--}1.32\,\lambda_D$, and the 126-cell multi-factor envelope spans $0.25\text{--}1.58\,\lambda_D$ (widening further if medium and $\rho_{\rm sys}$ shifts are combined simultaneously). Thus, any close numerical agreement with $\lambda_D$ is highly model- and dataset-dependent and is **not** robustly established.

2. **Bayesian Model Selection Across Mechanisms and Extreme Limits (Fine Grids, Consistent $c_q \in [15, 27]$ Prior, $\rho_{\rm sys} = 0.5$):**
   - **Extreme coherent and incoherent limits are decisively disfavored:**
     - **Fully coherent quenching ($L_{\rm res} = \infty$):** $\chi^2/\mathrm{dof} = 1167.3/235$ ($\Delta\ln Z = -437.22$, $\Delta\mathrm{BIC} = +873.9$) on 236 pts; $630.9/165$ ($\Delta\ln Z = -217.30$, $\Delta\mathrm{BIC} = +433.9$) on 166 pts; and $1378.1/235$ vs. $552.5/234$ ($816.7/165$ vs. $352.8/164$) in Holographic Kernel B.
     - **Fully incoherent quenching ($L_{\rm res} = 0$):** $\chi^2/\mathrm{dof} = 1831.1/235$ ($\Delta\ln Z = -769.30$ prompt) and $427.0/235$ ($\Delta\ln Z = -67.19$ delayed) on 236 pts; $1084.1/165$ ($\Delta\ln Z = -444.08$ prompt) and $215.7/165$ ($\Delta\ln Z = -9.63$ delayed) on 166 pts; and $808.0/235$ vs. $552.5/234$ ($563.8/165$ vs. $344.1/164$) in Kernel B.
     - **Self-consistent 1-parameter expanding BDMPS-Z ($\xi_{\rm dec} = 1$):** $\chi^2/\mathrm{dof} = 323.3/235$ delayed ($\Delta\ln Z = -15.03$ vs. prompt smooth screening, outperforming $L_{\rm res}=0$ delayed by $\Delta\ln Z = +52.16$ and $L_{\rm res}=\infty$ by $+422.19$).
   - **Global Bayesian evidence does NOT favor prompt smooth screening ($\gamma = 1$) over competing finite-resolution models:**
     - **Fixed invariant-mass cutoff $Q_{\rm med}$** (`2611.27324`, $\theta_{\rm res} \propto 1/p_T$, **no spatial resolution length**): With delayed activation ($t_{\rm act} = t_f$), `Fixed Q_med` is **globally favored** over prompt smooth screening ($\gamma=1$) by **$\Delta\ln Z = +8.88$** on the 236-point dataset ($Q_{\rm med} = 10.69\text{ GeV}$, $\chi^2/\mathrm{dof} = 271.1/234 = 1.16$) and **$\Delta\ln Z = +9.06$** on the 166-point HEPData-only dataset ($Q_{\rm med} = 7.54\text{ GeV}$, $\chi^2/\mathrm{dof} = 174.7/164 = 1.06$). With prompt activation ($t_{\rm act} = 0$), its global advantage increases to $\Delta\ln Z = +15.83$ (236 pts) and $+15.88$ (166 pts).
     - **Delayed, constant-$L_{\rm res}$ smooth screening ($\gamma = 0$):** Also **globally favored** over prompt smooth screening ($\gamma = 1$) by **$\Delta\ln Z = +7.76$** on 236 pts ($R_{\rm res} = 0.978$, $L_{\rm res} = 0.205\text{ fm}$, $\chi^2/\mathrm{dof} = 272.9/234$) and **$\Delta\ln Z = +3.57$** on 166 pts ($R_{\rm res} = 0.649$, $L_{\rm res} = 0.136\text{ fm}$, $\chi^2/\mathrm{dof} = 185.5/164$).
     - **Sharp-threshold constant-$L_{\rm res}$ (`StepDebye`, prompt $\gamma = 0$):** Also **globally favored** over prompt smooth screening ($\gamma = 1$) by **$\Delta\ln Z = +11.67$** on 236 pts ($R_{\rm res} = 1.014$, $\chi^2/\mathrm{dof} = 263.6/234$) and **$\Delta\ln Z = +8.54$** on 166 pts ($R_{\rm res} = 0.842$, $\chi^2/\mathrm{dof} = 174.2/164$), whereas sharp-threshold $\gamma = 1$ is strongly disfavored ($\Delta\ln Z = -14.44$ to $-12.17$, collapsing to $R_{\rm res} = 0.131$ on delayed HEPData-only).
     - **Delayed smooth screening ($\gamma = 1$):** Mildly favored on 236 pts ($\Delta\ln Z = +1.97$, $R_{\rm res} = 1.072$) and disfavored on 166 pts ($\Delta\ln Z = -5.63$, $R_{\rm res} = 0.663$).
   - **Per-experiment $\chi^2$ trade-off (why CMS alone does not establish global model preference):**
     On the 236-point fit, `Fixed Q_med (delayed)` improves ATLAS `2211.11470` ($155.4$ vs. $178.4$) and ALICE ($4.4$ vs. $9.2$) while performing worse on the 8-point CMS $\gamma$+jet subset ($29.2$ vs. $17.7$, and $27.3$ vs. $14.7$ on 166 pts, because $\theta_{\rm res} \propto 1/p_T$ suppresses decoherence inside CMS's $R=0.2$ cone at $p_T^\gamma \approx 115\text{ GeV}$). Similarly, `SmoothDebye (delayed, g=0)` improves ATLAS `2211` ($163.0$ vs. $178.4$), ATLAS `2504` ($78.8$ vs. $82.7$), and ALICE ($7.3$ vs. $9.2$) while worsening CMS ($23.8$ vs. $17.7$). Because the CMS subset contains only 8 points, its tension with `Fixed Q_med` **does not** overturn the global $\Delta\ln Z \approx +9$ preference for `Fixed Q_med` (or $+7.8$ for delayed constant-$L_{\rm res}$, or $+11.7$ for prompt `StepDebye` $\gamma=0$). Current LHC Run-2 data therefore robustly establish *partial* resolution ($0 < L_{\rm res} < \infty$) but **do not yet uniquely select a thermal $L_{\rm res} \propto 1/(\pi T)$ smooth-screening law over fixed-$Q_{\rm med}$ or constant-$L_{\rm res}$ mechanisms**.
   - **Direct quantitative audit of `2509.08881` Fig. 2** (Kudinoor, Pablos, Rajagopal) on ATLAS `2504.04805` $0\text{--}10\%$ gives $\chi^2/15$ ($\rho_{\rm sys} = 0\;/\;0.5$) of $31.80\;/\;36.33$ ($L_{\rm res}=0$), $16.78\;/\;19.33$ ($1/(\pi T)$), $20.25\;/\;32.72$ ($2/(\pi T)$), and $162.39\;/\;282.42$ ($\infty$), quantitatively anchoring `2509.08881`'s visual comparison.

3. **Temperature-Dependence Exponent $\gamma$ in $L_{\rm res}(T) \propto T^{-\gamma}$ and the Peripheral $(t_f, \gamma)$ Degeneracy (Fine 3D Grid):**
   - Conditional on prompt smooth screening ($r_\perp(t) = \theta t$), every individual dataset favors positive $\gamma$:
     - Combined 236 pts: $\gamma = +1.34^{+0.45}_{-0.38}$ (68% $[+0.96, +1.79]$, 95% $[+0.64, +2.28]$), $\Delta\ln Z(\gamma=1\text{ vs }0) = +7.96$.
     - HEPData-only 166 pts: $\gamma = +0.62^{+0.40}_{-0.38}$ (68% $[+0.24, +1.02]$, 95% $[-0.11, +1.47]$), $\Delta\ln Z(\gamma=1\text{ vs }0) = +0.79$.
     - ATLAS `2211.11470` only (144 pts): $\gamma = +0.71^{+0.43}_{-0.40}$ (68% $[+0.31, +1.14]$, 95% $[-0.06, +1.62]$), $\Delta\ln Z(\gamma=1\text{ vs }0) = +1.30$.
     - ATLAS `2504.04805` only (70 pts): $\gamma = +1.96^{+0.39}_{-0.57}$ (68% $[+1.39, +2.35]$, 95% $[+0.83, +2.48]$), $\Delta\ln Z(\gamma=1\text{ vs }0) = +4.57$.
   - **Critical model systematic:** Switching to formation-time-delayed separation $r_\perp(t) = \theta\max(t-t_f,0)$ reverses the sign of $\gamma$ on the combined and HEPData-only sets to $\gamma = -0.95^{+0.45}_{-0.35}$ (95% $[-1.47, -0.03]$, 236 pts) and $\gamma = -1.33^{+0.24}_{-0.12}$ (95% $[-1.49, -0.76]$, 166 pts, hitting the lower prior edge $-1.5$), while ATLAS `2504.04805` alone stays positive ($\gamma = +1.58^{+0.61}_{-0.73}$). In peripheral `50–80%` ($\langle L\rangle = 1.76\text{ fm}$, $\langle T\rangle = 218\text{ MeV}$ vs. $263\text{ MeV}$ in `0–10%`), subtracting $t_f \sim 0.8\text{ fm}$ already pushes resolution toward the plasma boundary. Consequently, **current LHC Run-2 data do not establish the temperature-scaling exponent $\gamma$ independently of the dipole formation-time and screening-profile prescriptions**.

4. **Closed-Form Expanding-Medium Relations & Four-Stage Selection-Bias Decomposition:**
   - We prove and verify numerically (to $<10^{-13}$) the expanding-medium two-prong Laplace integration-by-parts identity, the Mellin–Laplace power-law convolution identity, the exact Cardano depressed-cubic Bjorken resolution time $t_{\rm res}$ ($\gamma=1$), the exact Bjorken BDMPS-Z decoherence integral $\Phi(t,\theta)$, and the closed-form critical angle
     $$\theta_{\rm res}(p_T, z; T(L), L) = \frac{L_{\rm res}(T(L))}{2L} + \sqrt{\left(\frac{L_{\rm res}(T(L))}{2L}\right)^2 + \frac{2\hbar c}{z(1-z)p_T L}}.$$
     In LHC `0–10%` ($\langle L\rangle = 4.66\text{ fm}$, $\langle T\rangle = 263\text{ MeV}$, $225\text{--}500\text{ GeV}$), this yields $\theta_{\rm res} = 0.077\text{--}0.087\text{ rad}$ ($L_{\rm res}/\langle L\rangle = 0.067$) at the prompt baseline ($R_{\rm res} = 1.314$) and $\theta_{\rm res} = 0.050\text{--}0.062\text{ rad}$ ($L_{\rm res}/\langle L\rangle = 0.034$) at the HEPData-delayed fit ($R_{\rm res} = 0.663$) — bracketing the independent Sept 2026 small-angle EEC extraction $\theta_c = 0.057 \pm 0.005\,(\text{fit})\,^{+0.014}_{-0.008}\,(\text{syst})\text{ rad}$ of Bossi, Larose, and Mehtar-Tani (`2609.05609`). At RHIC `0–10%` ($15\text{--}30\text{ GeV}$), the formation-time floor $\theta_f = 0.113\text{--}0.160\text{ rad}$ dominates ($\theta_{\rm res} = 0.152\text{--}0.197\text{ rad}$ prompt, $0.131\text{--}0.178\text{ rad}$ delayed), explaining STAR's null angular dependence (`2109.09793`).
   - Decomposing the narrow-to-wide suppression drop into (i) measured $p_T$-spectrum slope variation $n(p_T, r_g)$, (ii) vacuum $q/g$ flavor shift $f_q^{\rm pp}(\theta)$, and (iii) genuine QGP color decoherence is stable across both the fine-grid prompt baseline ($c_q=20.50, R_{\rm res}=1.300$) and the HEPData-delayed fit ($c_q=18.50, R_{\rm res}=0.675$):
     - **ATLAS `2211` `0–10%` ($233\text{ GeV}$):** $17.6\%$ slope, $40.1\%$ $q/g$, $42.3\%$ decoherence (delayed HEPData: $16.5\% / 37.1\% / 46.4\%$).
     - **ATLAS `2504` `0–10%` ($221\text{ GeV}$):** $20.6\%$ slope, $32.4\%$ $q/g$, $47.0\%$ decoherence (delayed HEPData: $19.8\% / 30.8\% / 49.4\%$).
     - **ALICE `2107` `0–10%` ($95\text{ GeV}$):** $37.9\%$ slope, $35.0\%$ $q/g$, $27.1\%$ decoherence (delayed HEPData: $39.0\% / 35.8\% / 25.2\%$).
     - **CMS `2405` $\gamma$+jet ($x_{J\gamma}>0.8$):** $0.0\%$ slope, $38.0\%$ $q/g$, **$62.0\%$ decoherence** (delayed HEPData: $0.0\% / 36.7\% / 63.3\%$), confirming that photon-tagged high-$x_{J\gamma}$ selection isolates dynamical decoherence in a quark-rich sample.

## Claim

improvement of the published record

This work establishes converged fine-grid Bayesian bounds on $R_{\rm res} = \pi T L_{\rm res}(T)$ **conditional on the assumed prompt smooth-screening ($\gamma=1$) model** (and across delayed, constant-$L_{\rm res}$, sharp-threshold, holographic, and fixed-$Q_{\rm med}$ alternatives), quantifies the 126-cell multi-factor systematic envelope and the $3.60\sigma$ non-overlapping dataset tension between ATLAS `2504.04805` and ATLAS `2211.11470`, and demonstrates via exact Bayesian evidence that while extreme limits ($L_{\rm res} \in \{0, \infty\}$) are decisively excluded, current LHC Run-2 data favor fixed-$Q_{\rm med}$ and constant-$L_{\rm res}$ variants globally over prompt smooth screening ($\gamma=1$).

## Which open part

Problem **PC-000198** asks to determine the length or angular scale ($L_{\rm res}$ or $\theta_c$) at which the QGP resolves two nearby parton-shower branches as independent quenching sources for a specified jet energy and medium evolution, determine its dependence on plasma temperature $T$, and account for measured jet suppression, substructure, and selection bias.

Prior published benchmarks achieved partial progress while leaving major quantitative gaps:
- **Kudinoor, Pablos, and Rajagopal (`2509.08881`, PRD 2026)** visually compared four discrete values ($L_{\rm res} = 0, 1/(\pi T), 2/(\pi T), \infty$) within a single Monte Carlo framework (the Hybrid Model) against `0–10%` central ALICE (`2107.12984`) and ATLAS (`2301.05606`, `2504.04805`) measurements at a single $p_T$ slice ($200\text{--}251\text{ GeV}$), explicitly leaving open: (i) continuous Bayesian extraction with quantified uncertainties, (ii) joint multi-centrality and multi-$p_T$ constraints across experiments, (iii) testing the temperature exponent $\gamma$ rather than assuming $\gamma = 1$, (iv) comparing weak-coupling BDMPS-Z vs. strong-coupling holographic and fixed-virtuality ($Q_{\rm med}$) frameworks, and (v) quantitative reconciliation of selection bias with photon-tagged CMS $\gamma$+jet data (`2405.02737`).
- **Apolinário, Costa, and Soto-Ontoso (`2601.13310`, Jan 2026)** applied the BDMPS-Z two-prong weight $P_2^R$ in a static $L=4\text{ fm}$ brick on `0–10%` ALICE and ATLAS `2211.11470` data, finding deviations from coherent $P_1^R$ not statistically significant within their setup.
- **Bossi, Larose, and Mehtar-Tani (`2609.05609`, Sept 2026)** extracted an effective `0–10%` resolution angle $\theta_c = 0.057 \pm 0.005\,^{+0.014}_{-0.008}\text{ rad}$ from small-angle ($R_L < 0.07$) CMS EEC + ATLAS inclusive $R_{AA}$, without multi-centrality $L_{\rm res}(T)$ extraction, groomed-radius datasets, or cross-model Bayesian evidence testing.
- **Duan et al. (`2603.22014`) and Hu et al. (`2611.27324`, 2026)** fitted fixed virtuality / invariant-mass cutoffs ($Q_0 = 35\text{ GeV}$, $Q_{\rm med} = 10\text{--}20\text{ GeV}$) to `0–10%` ATLAS data without Bayesian comparison against thermal $L_{\rm res}(T)$ models or tests on CMS $\gamma$+jet.

This work closes open gaps (i), (ii), and (v) on a converged fine Bayesian grid (`49 x 121`) across 236 data points (and 166 HEPData-only points) with an exact 4-stage selection-bias decomposition, and provides an honest, quantitative diagnosis of open gaps (iii) and (iv): conditional on prompt smooth screening ($\gamma=1$), $R_{\rm res}$ is tightly constrained statistically ($1.314^{+0.082}_{-0.078}$), but multi-factor systematics widen the range to $[0.303, 1.941]$ ($[0.645, 1.625]$ at fixed medium, $\rho_{\rm sys}=0.5$), ATLAS `2504.04805` and `2211.11470` sit in $3.60\sigma$ mutual tension, and global Bayesian evidence does not yet distinguish $L_{\rm res}(T) \propto 1/(\pi T)$ from constant-$L_{\rm res}$ or fixed-$Q_{\rm med}$ virtuality resolution — precisely defining what Run-3/4, O+O, high-statistics $\gamma$+jet, and sPHENIX measurements must resolve.

## Derivation

### 1. Exact Expanding-Medium Two-Prong Quenching & Decoherence Identities

In the Mehtar-Tani–Tywoniuk two-prong energy-loss framework (`1706.06047`, Eqs. (24), (53), (94)), the Laplace transform $\mathcal{Q}_2^R(\nu; \theta) \equiv \int_0^\infty d\epsilon\, e^{-\nu\epsilon} P_2^R(\epsilon; \theta)$ of the energy-loss distribution for a hard color-$R$ splitting ($R \in \{F, A\}$) with opening angle $\theta$ factorizes at large $N_c$ (with exact finite-$N_c$ Casimirs $C_F = 4/3, C_A = 3$ for the single-prong emitters and the extra resolved gluon of color $C_A$, plus the Altarelli–Parisi $g \to q\bar{q}$ fraction $f_{g\to q\bar{q}}$ which carries negligible extra color $2C_F - C_A = -1/3$) as
$$\mathcal{Q}_2^R(\nu; \theta) = \mathcal{Q}_1^R(\nu; \tau_0, L)\,\mathcal{Q}_{\rm sing}(\nu; \theta, \tau_0, L).$$
For an arbitrary space-time-varying medium profile $T(t)$ along a trajectory from thermalization $\tau_0$ to freezeout exit $L$ ($T(t) \ge T_c$), the finite-$\omega_c$ BDMPS-Z single-parton quenching factor from time $t$ to $L$ is
$$\mathcal{Q}_1^R(\nu; t, L) = \exp\!\left[-\frac{2\alpha_s^{\rm med} C_R}{\pi}\,\mathcal{F}_{\rm BDMPS}\!\bigl(\nu\,\omega_c(t, L)\bigr)\right], \qquad \omega_c(t, L) = \frac{1}{(\hbar c)^2}\int_t^L (s - t)\,\hat{q}_A(T(s))\,ds,$$
where $\hat{q}_A(T) = c_q [\alpha_s(2\pi T)/\alpha_s(2\pi T_{\rm ref})]^2 T^3$ (or conformal $\hat{q}_A = c_q T^3$) in natural units ($\text{GeV}^3$), and $\mathcal{F}_{\rm BDMPS}(\xi)$ is the exact finite-$\omega_c$ universal Laplace exponent:
$$\mathcal{F}_{\rm BDMPS}(\xi) = \int_0^\infty \frac{dx}{x}\,\ln\!\left|\cos\!\left(\frac{1+i}{\sqrt{2x}}\right)\right|\bigl(1 - e^{-\xi x}\bigr).$$
Using $\ln|\cos((1+i)a)| = \frac{1}{2}\ln[\frac{1}{2}(\cosh 2a + \cos 2a)]$, this bridges the thin-medium/high-$p_T$ linear limit $\mathcal{F}_{\rm BDMPS}(\xi) = \frac{\pi}{4}\xi + O(\xi^2)$ ($\xi \ll 1$, verified to $6.81 \times 10^{-5}$ at $\xi = 10^{-4}$) to the multiple-soft-emission LPM limit $\mathcal{F}_{\rm BDMPS}(\xi) = \sqrt{2\pi\xi} - \ln 2\,(\ln\xi + \gamma_E) + C_0 + O(\xi^{-1/2})$ ($\xi \gg 1$), with exact finite-$x$ remainder $C_0 = \int_0^1 \frac{dx}{x}[w(x)-(2x)^{-1/2}+\ln 2] + \int_1^\infty \frac{dx}{x}[w(x)-(2x)^{-1/2}] = -1.4413537715$ (verified to $7.20 \times 10^{-5}$ at $\xi = 10^4$).

Let $\Delta_{\rm med}(t; \theta) \in [0, 1]$ be any monotonically non-decreasing cumulative probability that the dipole has decohered by time $t \in [\tau_0, L]$, and let $\mathcal{Q}_{\rm ex}(\nu; t, L) \equiv \mathcal{Q}_1^A(\nu; t, L)$ (satisfying $\mathcal{Q}_{\rm ex}(\nu; L, L) = 1$). Integrating the expanding-medium Mehtar-Tani–Tywoniuk evolution integral by parts yields the **exact expanding-medium two-prong Laplace identity**:
$$\mathcal{Q}_{\rm sing}(\nu; \theta) = \mathcal{Q}_{\rm ex}(\nu; \tau_0, L) + \int_{\tau_0}^L dt\,\bigl(1 - \Delta_{\rm med}(t; \theta)\bigr)\frac{\partial \mathcal{Q}_{\rm ex}(\nu; t, L)}{\partial t} = \Delta_{\rm med}(\tau_0;\theta)\,\mathcal{Q}_{\rm ex}(\nu;\tau_0,L) + \bigl(1 - \Delta_{\rm med}(L;\theta)\bigr) + \int_{\tau_0}^L dt\,\frac{\partial \Delta_{\rm med}(t;\theta)}{\partial t}\,\mathcal{Q}_{\rm ex}(\nu; t, L). \tag{1}$$
Verified numerically in `verify.py` Section 1B to $|\text{LHS} - \text{RHS}| = 7.66 \times 10^{-15}$. Eq. (1) unifies all physical resolution mechanisms evaluated in our model-selection table:
1. **Smooth thermal screening (`SmoothDebye`):** $\Delta_{\rm med}(t;\theta) = 1 - \exp\!\bigl[-\max_{s \in [\tau_0, t]} (r_\perp(s)/L_{\rm res}(T(s)))^2\bigr]$, with $L_{\rm res}(T) = \frac{R_{\rm res}\hbar c}{\pi T_{\rm ref}}(T_{\rm ref}/T)^\gamma$.
2. **Sharp thermal threshold (`StepDebye`):** $\Delta_{\rm med}(t;\theta) = \Theta(t - t_{\rm res})$, where $t_{\rm res}$ is the first crossing of $r_\perp(t) = L_{\rm res}(T(t))$ (interpolated linearly across the 81-point time-grid cells).
3. **Expanding pQCD BDMPS-Z decoherence (`BDMPS-Z`):** $\Delta_{\rm med}(t;\theta) = 1 - \exp[-\Phi(t;\theta)]$, with $\Phi(t;\theta) = \frac{\xi_{\rm dec}}{4(\hbar c)^3}\int_{\tau_0}^t ds\,\hat{q}_A(T(s))\,r_\perp(s)^2$ (`1706.06047` Eq. (19)/(75), $\xi_{\rm dec} = 1$ self-consistent).
4. **Fixed virtuality/invariant-mass cutoff (`Fixed Q_med`, `2611.27324` Eq. (23)):** $\Delta_{\rm med} = \exp[-(Q_{\rm med}/Q_{12})^2]\,\Theta(t - \max(\tau_0, t_{\rm act}))$ with $Q_{12} = \sqrt{z(1-z)}\,p_T\theta$, evaluated for both delayed ($t_{\rm act} = t_f$) and prompt ($t_{\rm act} = 0$) activation.
5. **Extreme limits:** Coherent `Coh` ($\Delta_{\rm med} \equiv 0$, $L_{\rm res} = \infty$) and Incoherent `Inc` ($\Delta_{\rm med} \equiv \Theta(t - t_{\rm act})$, $L_{\rm res} = 0$).

We evaluate both dipole-separation prescriptions across all datasets and systematic combinations: **prompt** $r_\perp(t) = \theta t$ (`1706.06047`) and **formation-time-delayed** $r_\perp(t) = \theta\max(t - t_f, 0)$ with $t_f = \frac{2\hbar c}{z(1-z)p_T\theta^2}$ (`1707.05245`).

### 2. Exact Power-Law Convolution, Photon-Tagged Threshold CDF, and Closed-Form Bjorken Scaling Laws

For a locally power-law differential cross section $d^2\sigma_{\rm vac}^R/(dp_T\,d\theta) \propto p_T^{-n_R(p_T, \theta)}$, the **exact Mellin–Laplace identity** $(1 + \epsilon/p_T)^{-n} = \frac{1}{\Gamma(n)}\int_0^\infty du\, u^{n-1} e^{-u} e^{-(u/p_T)\epsilon}$ gives
$$R_{AA}^R(p_T, \theta) = \int_0^\infty d\epsilon\,P_2^R(\epsilon;\theta)\left(1 + \frac{\epsilon}{p_T}\right)^{-n_R} = \frac{1}{\Gamma(n_R)}\int_0^\infty du\, u^{n_R - 1} e^{-u}\,\mathcal{Q}_2^R\!\left(\frac{u}{p_T}; \theta\right), \tag{2}$$
verified to $2.84 \times 10^{-14}$ against direct $\epsilon$-integration of the Lévy distribution in Section 1C, with 14-point log-$u$ quadrature accurate to $1.44 \times 10^{-7}$.

For **photon-tagged jets** (CMS `2405.02737`, $p_T^\gamma > 100\text{ GeV}$, $x_{J\gamma} \equiv p_T^{\rm jet}/p_T^\gamma > x_{\min} \in \{0.4, 0.8\}$), a jet with vacuum balance $x_J$ survives the cut if $\epsilon < E_{\max}(x_J) = p_T^\gamma (x_J - x_{\min})$. Its cumulative survival probability $F(E_{\max}) = \mathcal{L}^{-1}[\mathcal{Q}_2^R(s)/s](E_{\max})$ is evaluated directly from the real-axis Laplace transform via Stehfest $N=6$ inversion, $F(E_{\max}) \approx \sum_{k=1}^6 (V_k/k)\,\mathcal{Q}_2^R(k\ln 2 / E_{\max})$ (verified to $\max|\text{err}| = 0.0030$ on the exact Lévy CDF $\mathrm{erfc}(\sqrt{2\pi\omega_s/E_{\max}})$ across $E_{\max} \in [15, 70]\text{ GeV}$ in Section 1F), and averaged over the $R=0.2$ vacuum $x_J$ distribution ($\mu = 0.92, \sigma = 0.15$).

In a 1D Bjorken-expanding medium $T(t) = T_0(\tau_0/t)^{1/3}$ of exit length $L$:
- **Cardano closed-form resolution time ($\gamma = 1$):** Setting $r_\perp(t_{\rm res}) = \theta(t_{\rm res} - t_f) = \frac{R_{\rm res}\hbar c}{\pi T_0}(t_{\rm res}/\tau_0)^{1/3}$ and $u \equiv t_{\rm res}^{1/3}$ gives the depressed cubic
  $$u^3 - p u - q = 0, \qquad p = \frac{R_{\rm res}\hbar c}{\pi T_0 \tau_0^{1/3}\theta}, \qquad q = t_f, \tag{3}$$
  whose unique positive Cardano root reproduces Brent's numerical root to $3.41 \times 10^{-13}\text{ fm}$ (Section 1D).
- **Exact critical resolution angle (arbitrary $\gamma$):** Setting $t_{\rm res} = L$ yields a quadratic in $\theta$ with exact positive root
  $$\theta_{\rm res}(p_T, z; T(L), L) = \frac{L_{\rm res}(T(L))}{2L} + \sqrt{\left(\frac{L_{\rm res}(T(L))}{2L}\right)^2 + \frac{2\hbar c}{z(1-z)p_T L}}, \tag{4}$$
  verified to $1.39 \times 10^{-17}$ against Brent root-finding (Section 1D). Eq. (4) explicitly exhibits the transition from the **formation-time-limited** regime $\theta_{\rm res} \approx \theta_f \propto p_T^{-1/2} L^{-1/2}$ at RHIC ($15\text{--}30\text{ GeV}$) to the **medium-resolution-limited** regime $\theta_{\rm res} \approx L_{\rm res}(T(L))/L \propto T_0^{-\gamma} L^{-(1-\gamma/3)}$ at LHC ($175\text{--}500\text{ GeV}$).
- **Closed-form Bjorken BDMPS-Z decoherence integral:** With $\hat{q}_A(t) = \hat{q}_0(\tau_0/t)$ and $t_1 = \max(\tau_0, t_f)$,
  $$\Phi(t;\theta) = \frac{\hat{q}_0 \tau_0 \theta^2}{4(\hbar c)^3}\left[\frac{t^2 - t_1^2}{2} - 2t_f(t - t_1) + t_f^2 \ln\!\left(\frac{t}{t_1}\right)\right] \implies \theta_c^{\rm Bjorken} \simeq \sqrt{\frac{8(\hbar c)^3}{\hat{q}_0\tau_0(L^2 - \tau_0^2)}} \propto T_0^{-3/2} L^{-1}, \tag{5}$$
  verified against numerical quadrature to $1.78 \times 10^{-15}$ (Section 1E).

### 3. 2D Optical Glauber + Bjorken Geometry, Data-Driven Vacuum Baseline, and Dual Quenching Kernels

Hard production points $(x_0, y_0)$ and azimuths $\phi$ are sampled per centrality class via 2D Woods–Saxon Optical Glauber geometry ($A = 208, R_A = 6.62\text{ fm}, a = 0.546\text{ fm}, \sigma_{NN} = 6.76\text{ fm}^2$), reproducing ATLAS `2211.11470` Table 1 $\langle T_{AA}\rangle$ within $1.8\%$ (`0–10%`: $23.64$ vs. $23.21\text{ mb}^{-1}$) and $2.3\%$ (`10–30%`: $11.30$ vs. $11.57\text{ mb}^{-1}$) with zero free parameters (Section 2). Local temperature evolves via Bjorken cooling from TRENTo $p=0$ initial entropy $s_0(\mathbf{x}) \propto \sqrt{T_A(\mathbf{x}+\mathbf{b}/2) T_A(\mathbf{x}-\mathbf{b}/2)}$ (and wounded-nucleon $n_{\rm part}(\mathbf{x})$ as a systematic variation), with nominal $T_{\max} = 0.485\text{ GeV}$, $\tau_0 = 0.6\text{ fm}$, and $T_c = 0.155\text{ GeV}$.

The vacuum Soft-Drop baseline uses MLL+CMW Sudakov resummation convolved with a Casimir-scaled Gamma non-perturbative shape function calibrated strictly to **pure $pp$ data** (ATLAS `2211.11470` Table 2, achieving shape correlation $r = 0.9918$ at $200\text{--}315\text{ GeV}$ and agreeing with PYTHIA 8's $f_q^{\rm pp}(dR_{12})$ from `2509.08881` Fig. 3 to $\max|\Delta f_q| = 0.063$ over $dR_{12} \in [0.076, 0.53]$). For ATLAS `2211.11470`, the flavor-averaged spectral slope $f_q n_q + (1-f_q)n_g$ is anchored directly to the exact measured right-hand $pp$ slopes $n_{\rm exp}(p_T + \Delta E, r_g)$ from Table 2.

To test energy-loss-kernel systematics, we additionally implement **Kernel B**, the strong-coupling holographic Chesler–Rajagopal rate (`1707.05245`, Eqs. (2)–(3)),
$$\left.\frac{dE}{dx}\right|_{\rm sc} = -\frac{4}{\pi} E_{\rm in}\frac{x^2}{x_{\rm stop}^2\sqrt{x_{\rm stop}^2 - x^2}}, \qquad x_{\rm stop}(T) = \frac{\hbar c}{2\kappa_{{\rm sc}, R}}\frac{E_{\rm in}^{1/3}}{T^{4/3}}, \qquad \kappa_{{\rm sc}, g} = \left(\frac{C_A}{C_F}\right)^{1/3}\kappa_{{\rm sc}, q},$$
integrated along the exact same 2D Glauber+Bjorken trajectories across both the 236-point and 166-point datasets, for both prompt and delayed dipole separation.

### 4. Correlated Covariance Matrix, Converged Fine-Grid Inference, and Tension Diagnostics

For ATLAS (`2211.11470`, `2504.04805`) and ALICE (`2107.12984`), we construct the bin-to-bin covariance matrix per dataset slice:
$$\Sigma_{ij} = \delta_{ij}\sigma_{{\rm stat},i}^2 + \rho_{\rm sys}\sigma_{{\rm sys},i}\sigma_{{\rm sys},j} + (1 - \rho_{\rm sys})\delta_{ij}\sigma_{{\rm sys},i}^2 + (y_i \delta_{T_{AA}})(y_j \delta_{T_{AA}}) + (y_i \delta_{\rm lumi})(y_j \delta_{\rm lumi}),$$
taking $\rho_{\rm sys} = 0.5$ nominally and crossing $\rho_{\rm sys} \in \{0.0, 0.5, 0.75\}$ with dataset subsets and dipole-separation prescriptions. For CMS `2405.02737`, we use the published RooUnfold statistical correlation matrices (`Data_stats_covariance_matrix` for PbPb and $pp$, plus MC response statistics) combined with the published signed systematic nuisance vectors.

All marginal posteriors and Bayesian evidences $Z = \int d\boldsymbol{\theta}\,\pi(\boldsymbol{\theta})\,\exp[-\frac{1}{2}\chi^2(\boldsymbol{\theta})]$ are evaluated deterministically by exact trapezoidal integration over uniform priors — using consistent $c_q \in [15, 27]$ across all baseline 2D models (`SmoothDebye`, `StepDebye` with $R_{\rm res} \in [0.05, 3.05]$, and `Fixed Q_med` with $Q_{\rm med} \in [2, 22]\text{ GeV}$), unclipped widened $c_q$ priors for shifted medium/QCD systematic variants, and $\gamma \in [-1.5, 2.5]$ for 3D fits. Using an algebraically exact batched BLAS factorization of the $c_q$-dependent quenching tensors from the $(R_{\rm res}, \gamma)$-dependent decoherence weights (verified to $|{\rm diff}| = 2.67 \times 10^{-12}$ against direct `predict_bdmps`), all 2D posteriors and all 126 multi-factor systematic cells are evaluated on a converged **`49 c_q x 121 R_res`** grid ($\Delta c_q = 0.25$, $\Delta R_{\rm res} = 0.025$), audited directly against `11 x 25`, `25 x 61`, and `97 x 241` ($\Delta R_{\rm res} = 0.0125$, $\max|\Delta\text{quantile}| = 0.0025$, $|\Delta\ln Z| = 10^{-5}$). All 3D free-$\gamma$ posteriors are evaluated on a `25 c_q x 61 R_res x 33 gamma` grid ($\Delta\gamma = 0.125$, verified identical to `49 x 121 x 33` to $<0.001$ on every $\gamma$ quantile and $\ln Z$). Mutual dataset tension between ATLAS `2504.04805` and ATLAS `2211.11470` is quantified directly from the normalized 1D marginals $p_{2504}(R)$ and $p_{2211}(R)$ via the 95% interval gap, Gaussian-equivalent 1D significance $(\mu_{2504}-\mu_{2211})/\sqrt{\sigma_{2504}^2+\sigma_{2211}^2}$, exact crossing probability $P(R_{2504} \le R_{2211}) = \int dR\,F_{2504}(R)\,p_{2211}(R)$, and joint 2D goodness-of-fit penalty $\Delta\chi^2_{\rm 2D} = \chi^2_{\min}(2504+2211) - [\chi^2_{\min}(2504) + \chi^2_{\min}(2211)]$.

## Verification

The self-contained verification script [verify.py](file:///workspace/submission/PC-000198/verify.py) (Python 3 stdlib, `numpy`, and `scipy` only; zero external file reads or network calls; all four experimental datasets and `2509.08881` benchmark curves embedded verbatim) was executed cleanly via `env -i PATH="/usr/local/bin:/usr/bin:/bin" python3 -B -W error /workspace/submission/PC-000198/verify.py`. It exited with status `0` in **61.5 s** with zero warnings and all assertions passing. Actual verbatim output:

```text
============================================================================================
SECTION 1: EXACT ANALYTICAL IDENTITIES & CLOSED-FORM SCALING VERIFICATION
============================================================================================
  [1A] F_BDMPS(1e-4) = 7.85344680e-05 vs (pi/4)*xi = 7.85398163e-05 (rel err = 6.81e-05)
  [1A] F_BDMPS(1e4)  = 242.419799 vs sqrt(2pi*xi)-ln2(ln xi+gE)+C0 = 242.437257 (rel err = 7.20e-05)
  [1B] Expanding-medium Laplace IBP identity: LHS = 0.253964781623, RHS = 0.253964781623 (|diff| = 7.66e-15)
  [1C] Mellin-Laplace identity: direct=0.2157760102, Mellin=0.2157760102 (|diff|=2.84e-14), 14-pt=0.2157759 (|diff|=1.44e-07)
  [1D] Cardano Bjorken t_res: closed=2.499408905113 fm, Brent=2.499408905114 fm (|diff|=3.41e-13)
  [1D] Exact critical angle theta_res (gamma=0.76): closed=0.087078469570, Brent=0.087078469570 (|diff|=1.39e-17)
  [1E] Bjorken BDMPS-Z Phi(L, theta): closed=6.304494816110, quad=6.304494816110 (|diff|=1.78e-15)
  [1F] Stehfest N=6 CDF vs exact Levy erfc(sqrt(2pi*ws/E)) across [15..70] GeV: max |err| = 0.0030

============================================================================================
SECTION 2: OPTICAL GLAUBER GEOMETRY & PURE-pp VACUUM BASELINE AUDITS
============================================================================================
  Glauber 0-10% : <T_AA> = 23.64 mb^-1 (ATLAS Table 1: 23.21) | <L> = 4.66 fm | <T> = 263 MeV
  Glauber 10-30%: <T_AA> = 11.30 mb^-1 (ATLAS Table 1: 11.57) | <L> = 3.76 fm | <T> = 259 MeV
  Glauber 30-50%: <T_AA> =  3.52 mb^-1 (ATLAS Table 1:  3.92) | <L> = 2.75 fm | <T> = 245 MeV
  Glauber 50-80%: <T_AA> =  0.55 mb^-1 (ATLAS Table 1:  0.73) | <L> = 1.76 fm | <T> = 218 MeV
  Pure-pp Table 2 (200-315 GeV) shape correlation (MLL+CMW+NP vs ATLAS): r = 0.9918
  PYTHIA8 fq (2509.08881 Fig. 3) vs MLL+CMW+NP over dR in [0.076, 0.53]: max |diff| = 0.063

============================================================================================
SECTION 3: EXACT CHI2 AUDIT OF 2509.08881 FIG. 2 HYBRID MODEL CURVES (ATLAS 2504 0-10%)
============================================================================================
  Hybrid L_res=0      | chi2(15, rho=0)= 31.80 | chi2(15, rho=0.5)= 36.33 | chi2(6 trans)=28.97 | incl. band=32.12
  Hybrid L_res=1/piT  | chi2(15, rho=0)= 16.78 | chi2(15, rho=0.5)= 19.33 | chi2(6 trans)= 9.31 | incl. band=16.81
  Hybrid L_res=2/piT  | chi2(15, rho=0)= 20.25 | chi2(15, rho=0.5)= 32.72 | chi2(6 trans)= 6.98 | incl. band=18.39
  Hybrid L_res=inf    | chi2(15, rho=0)=162.39 | chi2(15, rho=0.5)=282.42 | chi2(6 trans)=68.27 | incl. band=132.97

============================================================================================
SECTION 4: GRID CONVERGENCE AUDIT, FINE-GRID 2D/3D POSTERIORS & DATASET TENSION
============================================================================================
  --- 4A. Grid Convergence Audit (ALL_236 Prompt SmoothDebye, gamma=1, rho_sys=0.5) ---
  BLAS vs direct predict_bdmps exactness check at (20.50, 1.300): |diff| = 2.67e-12
    11 x  25 (prev coarse)   (dR=0.1250) | c2=288.55 | R=1.3175 68%=[1.2063,1.4167] 95%=[1.0978,1.5305] | lnZ=-148.8764
    25 x  61 (medium)        (dR=0.0500) | c2=288.00 | R=1.3145 68%=[1.2313,1.3977] 95%=[1.1577,1.4864] | lnZ=-148.8654
    49 x 121 (PRODUCTION)    (dR=0.0250) | c2=288.00 | R=1.3140 68%=[1.2361,1.3956] 95%=[1.1649,1.4773] | lnZ=-148.8658
    97 x 241 (ultra-fine)    (dR=0.0125) | c2=287.98 | R=1.3140 68%=[1.2375,1.3947] 95%=[1.1674,1.4760] | lnZ=-148.8658
    Convergence 49x121 vs 97x241: max |Delta quantile| = 0.0025, |Delta lnZ| = 0.00001

  --- 4B. Fine-Grid 2D (49 c_q x 121 R_res) & 3D (25x61x33) Posteriors (rho_sys = 0.5) ---
  [ALL_236_PROMPT] (N=236)
    gamma=1 (1/piT) | c2=288.0/234 (1.23) | R_res=1.314 68%=[1.236,1.396] 95%=[1.165,1.477] | L(0.30)=0.275 fm | lnZ=-148.87
    gamma=0 (const) | c2=304.1/234 (1.30) | R_res=1.369 68%=[1.283,1.462] 95%=[1.205,1.556] | L=0.287 fm | lnZ=-156.83 (dlnZ_1vs0=+7.96)
    free gamma (3D) | c2=287.4/233 | gamma=+1.34 68%=[+0.96,+1.79] 95%=[+0.64,+2.28] | dc2(0,1,2)=(+16.7,+0.6,+2.8) | lnZ=-149.99
  [ALL_236_DELAYED] (N=236)
    gamma=1 (1/piT) | c2=284.4/234 (1.22) | R_res=1.072 68%=[0.983,1.164] 95%=[0.901,1.253] | L(0.30)=0.224 fm | lnZ=-146.90
    gamma=0 (const) | c2=272.9/234 (1.17) | R_res=0.978 68%=[0.884,1.077] 95%=[0.799,1.176] | L=0.205 fm | lnZ=-141.11 (dlnZ_1vs0=-5.79)
    free gamma (3D) | c2=268.4/233 | gamma=-0.95 68%=[-1.30,-0.50] 95%=[-1.47,-0.03] | dc2(0,1,2)=(+4.6,+16.2,+31.4) | lnZ=-140.19
  [HEP_166_PROMPT] (N=166)
    gamma=1 (1/piT) | c2=191.9/164 (1.17) | R_res=1.013 68%=[0.923,1.113] 95%=[0.844,1.217] | L(0.30)=0.212 fm | lnZ=-100.61
    gamma=0 (const) | c2=193.6/164 (1.18) | R_res=1.100 68%=[1.003,1.206] 95%=[0.919,1.319] | L=0.230 fm | lnZ=-101.40 (dlnZ_1vs0=+0.79)
    free gamma (3D) | c2=190.9/163 | gamma=+0.62 68%=[+0.24,+1.02] 95%=[-0.11,+1.47] | dc2(0,1,2)=(+2.8,+1.2,+9.6) | lnZ=-101.49
  [HEP_166_DELAYED] (N=166)
    gamma=1 (1/piT) | c2=204.4/164 (1.25) | R_res=0.663 68%=[0.491,0.817] 95%=[0.283,0.959] | L(0.30)=0.139 fm | lnZ=-106.24
    gamma=0 (const) | c2=185.5/164 (1.13) | R_res=0.649 68%=[0.529,0.775] 95%=[0.418,0.905] | L=0.136 fm | lnZ=-97.04 (dlnZ_1vs0=-9.20)
    free gamma (3D) | c2=168.3/163 | gamma=-1.33 68%=[-1.45,-1.09] 95%=[-1.49,-0.76] | dc2(0,1,2)=(+17.2,+36.1,+48.5) | lnZ=-91.28
  [A2504_70_PROMPT] (N=70)
    gamma=1 (1/piT) | c2= 66.1/68 (0.97) | R_res=1.620 68%=[1.489,1.756] 95%=[1.369,1.891] | L(0.30)=0.339 fm | lnZ=-36.76
    gamma=0 (const) | c2= 75.1/68 (1.10) | R_res=1.680 68%=[1.526,1.842] 95%=[1.384,2.005] | L=0.352 fm | lnZ=-41.33 (dlnZ_1vs0=+4.57)
    free gamma (3D) | c2= 62.3/67 | gamma=+1.96 68%=[+1.39,+2.35] 95%=[+0.83,+2.48] | dc2(0,1,2)=(+12.8,+3.8,+0.6) | lnZ=-36.39
  [A2504_70_DELAYED] (N=70)
    gamma=1 (1/piT) | c2= 60.5/68 (0.89) | R_res=1.409 68%=[1.273,1.549] 95%=[1.147,1.687] | L(0.30)=0.295 fm | lnZ=-33.89
    gamma=0 (const) | c2= 64.8/68 (0.95) | R_res=1.413 68%=[1.250,1.581] 95%=[1.100,1.748] | L=0.296 fm | lnZ=-35.92 (dlnZ_1vs0=+2.03)
    free gamma (3D) | c2= 59.6/67 | gamma=+1.58 68%=[+0.85,+2.19] 95%=[+0.13,+2.45] | dc2(0,1,2)=(+5.2,+0.9,+0.0) | lnZ=-34.36
  [A2211_144_PROMPT] (N=144)
    gamma=1 (1/piT) | c2=167.4/142 (1.18) | R_res=1.030 68%=[0.937,1.131] 95%=[0.856,1.237] | L(0.30)=0.216 fm | lnZ=-88.25
    gamma=0 (const) | c2=170.1/142 (1.20) | R_res=1.113 68%=[1.014,1.222] 95%=[0.928,1.338] | L=0.233 fm | lnZ=-89.55 (dlnZ_1vs0=+1.30)
    free gamma (3D) | c2=166.7/141 | gamma=+0.71 68%=[+0.31,+1.14] 95%=[-0.06,+1.62] | dc2(0,1,2)=(+3.3,+0.7,+7.8) | lnZ=-89.31
  [A2211_144_DELAYED] (N=144)
    gamma=1 (1/piT) | c2=172.3/142 (1.21) | R_res=0.645 68%=[0.474,0.799] 95%=[0.275,0.942] | L(0.30)=0.135 fm | lnZ=-90.13
    gamma=0 (const) | c2=154.8/142 (1.09) | R_res=0.639 68%=[0.519,0.766] 95%=[0.409,0.895] | L=0.134 fm | lnZ=-81.68 (dlnZ_1vs0=-8.45)
    free gamma (3D) | c2=139.3/141 | gamma=-1.31 68%=[-1.45,-1.05] 95%=[-1.49,-0.69] | dc2(0,1,2)=(+15.5,+33.0,+45.1) | lnZ=-76.64
  [LOO_2211_PROMPT] (N=92)
    gamma=1 (1/piT) | c2= 96.0/90 (1.07) | R_res=1.625 68%=[1.494,1.762] 95%=[1.376,1.896] | L(0.30)=0.340 fm | lnZ=-51.69
    gamma=0 (const) | c2=104.8/90 (1.16) | R_res=1.698 68%=[1.542,1.860] 95%=[1.402,2.022] | L=0.355 fm | lnZ=-56.04 (dlnZ_1vs0=+4.35)
    free gamma (3D) | c2= 92.8/89 | gamma=+1.90 68%=[+1.31,+2.33] 95%=[+0.76,+2.47] | dc2(0,1,2)=(+12.0,+3.2,+0.4) | lnZ=-51.53
  [LOO_2211_DELAYED] (N=92)
    gamma=1 (1/piT) | c2= 93.0/90 (1.03) | R_res=1.423 68%=[1.287,1.562] 95%=[1.161,1.698] | L(0.30)=0.298 fm | lnZ=-50.14
    gamma=0 (const) | c2= 97.0/90 (1.08) | R_res=1.432 68%=[1.267,1.601] 95%=[1.117,1.769] | L=0.300 fm | lnZ=-51.98 (dlnZ_1vs0=+1.84)
    free gamma (3D) | c2= 92.4/89 | gamma=+1.49 68%=[+0.76,+2.14] 95%=[+0.02,+2.44] | dc2(0,1,2)=(+4.6,+0.7,+0.1) | lnZ=-50.69

  --- 4C. Exact Mutual Tension: ATLAS 2504.04805 (70 pts) vs ATLAS 2211.11470 (144 pts) ---
    [PROMPT ] A2504 95%=[1.369,1.891] vs A2211 95%=[0.856,1.237] | 95% gap=+0.132 (NON-OVERLAPPING)
             mean+/-sd: 1.622+/-0.132 vs 1.034+/-0.096 | 1D tension=3.60 sigma | P(R2504<=R2211)=1.75e-04 | 2D dchi2=27.4
    [DELAYED] A2504 95%=[1.147,1.687] vs A2211 95%=[0.275,0.942] | 95% gap=+0.206 (NON-OVERLAPPING)
             mean+/-sd: 1.411+/-0.137 vs 0.636+/-0.166 | 1D tension=3.60 sigma | P(R2504<=R2211)=6.36e-05 | 2D dchi2=19.6
    [Unclipped c_q in [15,36] check] A2504 PROMPT: R=1.656 95%=[1.384,1.982] | DELAYED: R=1.437 95%=[1.157,1.766]

============================================================================================
SECTION 5: FULL FINE-GRID BAYESIAN MODEL SELECTION, PER-EXP CHI2 & HOLOGRAPHIC CROSS-CHECK
============================================================================================

  [ALL 236 pts] (ref = SmoothDebye prompt g=1: c2=288.0, lnZ=-148.87)
    Coh (L_res = inf)           | k=1 | c2/dof=1167.3/235 (4.97) | dAIC= +877.3 | dBIC= +873.9 | lnZ=-586.08 | dlnZ=-437.22 | c_q=35.75 | 2211=659.9 2504=472.2 AL= 7.1 CMS=28.1
    Inc (L_res = 0, prompt)     | k=1 | c2/dof=1831.1/235 (7.79) | dAIC=+1541.1 | dBIC=+1537.7 | lnZ=-918.17 | dlnZ=-769.30 | c_q=15.10
    Inc (L_res = 0, delayed)    | k=1 | c2/dof= 427.0/235 (1.82) | dAIC= +137.0 | dBIC= +133.6 | lnZ=-216.05 | dlnZ= -67.19 | c_q=16.96
    BDMPS-Z (xi=1, delayed)     | k=1 | c2/dof= 323.3/235 (1.38) | dAIC=  +33.3 | dBIC=  +29.9 | lnZ=-163.90 | dlnZ= -15.03 | c_q=23.50
    BDMPS-Z (xi=1, prompt)      | k=1 | c2/dof= 372.6/235 (1.59) | dAIC=  +82.6 | dBIC=  +79.2 | lnZ=-188.71 | dlnZ= -39.84 | c_q=21.25
    SmoothDebye (prompt, g=1)   | k=2 | c2/dof= 288.0/234 (1.23) | dAIC=   +0.0 | dBIC=   +0.0 | lnZ=-148.87 | dlnZ=  +0.00 | R=1.314 | 2211=178.4 2504=82.7 AL= 9.2 CMS=17.7
    SmoothDebye (prompt, g=0)   | k=2 | c2/dof= 304.1/234 (1.30) | dAIC=  +16.1 | dBIC=  +16.1 | lnZ=-156.83 | dlnZ=  -7.96 | R=1.369 | 2211=183.6 2504=94.5 AL= 9.9 CMS=16.1
    SmoothDebye (delayed, g=1)  | k=2 | c2/dof= 284.4/234 (1.22) | dAIC=   -3.6 | dBIC=   -3.6 | lnZ=-146.90 | dlnZ=  +1.97 | R=1.072 | 2211=182.1 2504=70.3 AL= 6.5 CMS=25.5
    SmoothDebye (delayed, g=0)  | k=2 | c2/dof= 272.9/234 (1.17) | dAIC=  -15.1 | dBIC=  -15.1 | lnZ=-141.11 | dlnZ=  +7.76 | R=0.978 | 2211=163.0 2504=78.8 AL= 7.3 CMS=23.8
    StepDebye (prompt, g=1)     | k=2 | c2/dof= 316.6/234 (1.35) | dAIC=  +28.6 | dBIC=  +28.6 | lnZ=-163.31 | dlnZ= -14.44 | R=1.184 | 2211=211.6 2504=71.5 AL= 8.6 CMS=25.0
    StepDebye (prompt, g=0)     | k=2 | c2/dof= 263.6/234 (1.13) | dAIC=  -24.4 | dBIC=  -24.4 | lnZ=-137.19 | dlnZ= +11.67 | R=1.014 | 2211=158.7 2504=76.6 AL=11.8 CMS=16.5
    StepDebye (delayed, g=1)    | k=2 | c2/dof= 317.6/234 (1.36) | dAIC=  +29.6 | dBIC=  +29.6 | lnZ=-163.64 | dlnZ= -14.77 | R=0.971 | 2211=214.9 2504=69.2 AL= 6.5 CMS=27.0
    StepDebye (delayed, g=0)    | k=2 | c2/dof= 277.3/234 (1.19) | dAIC=  -10.7 | dBIC=  -10.7 | lnZ=-143.73 | dlnZ=  +5.13 | R=0.850 | 2211=176.3 2504=69.7 AL= 7.0 CMS=24.4
    Fixed Q_med (delayed)       | k=2 | c2/dof= 271.1/234 (1.16) | dAIC=  -16.9 | dBIC=  -16.9 | lnZ=-139.99 | dlnZ=  +8.88 | Q=10.69GeV | 2211=155.4 2504=82.1 AL= 4.4 CMS=29.2
    Fixed Q_med (prompt)        | k=2 | c2/dof= 256.7/234 (1.10) | dAIC=  -31.3 | dBIC=  -31.3 | lnZ=-133.04 | dlnZ= +15.83 | Q=10.32GeV | 2211=140.3 2504=83.3 AL= 4.4 CMS=28.8

  [HEP 166 pts] (ref = SmoothDebye prompt g=1: c2=191.9, lnZ=-100.61)
    Coh (L_res = inf)           | k=1 | c2/dof= 630.9/165 (3.82) | dAIC= +437.0 | dBIC= +433.9 | lnZ=-317.91 | dlnZ=-217.30 | c_q=26.71 | 2211=595.3 AL= 5.6 CMS=30.0
    Inc (L_res = 0, prompt)     | k=1 | c2/dof=1084.1/165 (6.57) | dAIC= +890.2 | dBIC= +887.1 | lnZ=-544.69 | dlnZ=-444.08 | c_q=11.02
    Inc (L_res = 0, delayed)    | k=1 | c2/dof= 215.7/165 (1.31) | dAIC=  +21.8 | dBIC=  +18.7 | lnZ=-110.24 | dlnZ=  -9.63 | c_q=15.21
    BDMPS-Z (xi=1, delayed)     | k=1 | c2/dof= 236.1/165 (1.43) | dAIC=  +42.1 | dBIC=  +39.0 | lnZ=-120.09 | dlnZ= -19.48 | c_q=22.00
    BDMPS-Z (xi=1, prompt)      | k=1 | c2/dof= 237.0/165 (1.44) | dAIC=  +43.0 | dBIC=  +39.9 | lnZ=-120.70 | dlnZ= -20.09 | c_q=19.50
    SmoothDebye (prompt, g=1)   | k=2 | c2/dof= 191.9/164 (1.17) | dAIC=   +0.0 | dBIC=   +0.0 | lnZ=-100.61 | dlnZ=  +0.00 | R=1.013 | 2211=167.5 AL= 9.8 CMS=14.7
    SmoothDebye (prompt, g=0)   | k=2 | c2/dof= 193.6/164 (1.18) | dAIC=   +1.7 | dBIC=   +1.7 | lnZ=-101.40 | dlnZ=  -0.79 | R=1.100 | 2211=170.2 AL= 9.4 CMS=14.1
    SmoothDebye (delayed, g=1)  | k=2 | c2/dof= 204.4/164 (1.25) | dAIC=  +12.5 | dBIC=  +12.5 | lnZ=-106.24 | dlnZ=  -5.63 | R=0.663 | 2211=172.4 AL= 7.5 CMS=24.5
    SmoothDebye (delayed, g=0)  | k=2 | c2/dof= 185.5/164 (1.13) | dAIC=   -6.5 | dBIC=   -6.5 | lnZ= -97.04 | dlnZ=  +3.57 | R=0.649 | 2211=154.9 AL= 7.8 CMS=22.8
    StepDebye (prompt, g=1)     | k=2 | c2/dof= 218.1/164 (1.33) | dAIC=  +26.2 | dBIC=  +26.2 | lnZ=-114.10 | dlnZ= -13.49 | R=0.710 | 2211=187.4 AL=15.3 CMS=15.5
    StepDebye (prompt, g=0)     | k=2 | c2/dof= 174.2/164 (1.06) | dAIC=  -17.7 | dBIC=  -17.7 | lnZ= -92.07 | dlnZ=  +8.54 | R=0.842 | 2211=148.3 AL=12.0 CMS=13.9
    StepDebye (delayed, g=1)    | k=2 | c2/dof= 214.9/164 (1.31) | dAIC=  +23.0 | dBIC=  +23.0 | lnZ=-112.78 | dlnZ= -12.17 | R=0.131 | 2211=183.3 AL=10.2 CMS=21.4
    StepDebye (delayed, g=0)    | k=2 | c2/dof= 196.6/164 (1.20) | dAIC=   +4.7 | dBIC=   +4.7 | lnZ=-102.59 | dlnZ=  -1.98 | R=0.532 | 2211=165.5 AL= 8.0 CMS=23.1
    Fixed Q_med (delayed)       | k=2 | c2/dof= 174.7/164 (1.06) | dAIC=  -17.3 | dBIC=  -17.3 | lnZ= -91.55 | dlnZ=  +9.06 | Q=7.54GeV | 2211=142.8 AL= 4.5 CMS=27.3
    Fixed Q_med (prompt)        | k=2 | c2/dof= 160.1/164 (0.98) | dAIC=  -31.8 | dBIC=  -31.8 | lnZ= -84.73 | dlnZ= +15.88 | Q=8.38GeV | 2211=128.3 AL= 4.2 CMS=27.6

  --- Kernel B: Strong-Coupling Holographic Chesler-Rajagopal Cross-Check (rho_sys=0.5) ---
    [ALL_236] Holo Coh (L_res=inf)      | p=[0.652]            | c2/dof=1378.1/235 (5.86)
    [ALL_236] Holo Inc (L_res=0, del)   | p=[0.557]            | c2/dof= 808.0/235 (3.44)
    [ALL_236] Holo Debye (g=1, prm)     | p=[0.55  1.632 1.   ] | c2/dof= 552.5/234 (2.36)
    [ALL_236] Holo Debye (g=1, del)     | p=[0.562 1.252 1.   ] | c2/dof= 500.0/234 (2.14)
    [ALL_236] Holo Const-L (g=0, prm)   | p=[0.55  2.152 0.   ] | c2/dof= 559.5/234 (2.39)
    [HEP_166] Holo Coh (L_res=inf)      | p=[0.593]            | c2/dof= 816.7/165 (4.95)
    [HEP_166] Holo Inc (L_res=0, del)   | p=[0.547]            | c2/dof= 563.8/165 (3.42)
    [HEP_166] Holo Debye (g=1, prm)     | p=[0.521 1.224 1.   ] | c2/dof= 352.8/164 (2.15)
    [HEP_166] Holo Debye (g=1, del)     | p=[0.545 0.711 1.   ] | c2/dof= 344.1/164 (2.10)
    [HEP_166] Holo Const-L (g=0, prm)   | p=[0.521 1.667 0.   ] | c2/dof= 353.4/164 (2.15)

============================================================================================
SECTION 6: EXACT 4-STAGE SELECTION-BIAS DECOMPOSITION (FINE-GRID BEST FIT & DELAYED CHECK)
============================================================================================
  -- ALL_236 PROMPT (c_q=20.50, R_res=1.300) --
    ATLAS 2211 0-10% (233 GeV)  | obs=+0.367 mod=+0.394 | slope= 17.6%, q/g= 40.1%, decoh= 42.3% | coh=[0.74->0.51] full=[0.74->0.34]
    ATLAS 2504 0-10% (221 GeV)  | obs=+0.477 mod=+0.402 | slope= 20.6%, q/g= 32.4%, decoh= 47.0% | coh=[0.72->0.51] full=[0.71->0.31]
    ALICE 2107 0-10% (95 GeV)   | obs=+0.754 mod=+1.042 | slope= 37.9%, q/g= 35.0%, decoh= 27.1% | coh=[1.41->0.65] full=[1.51->0.47]
    CMS 2405 g+jet xJ>0.4       | obs=+0.000 mod=+0.280 | slope=  0.0%, q/g= 34.8%, decoh= 65.2% | coh=[1.04->0.95] full=[1.10->0.82]
    CMS 2405 g+jet xJ>0.8       | obs=+0.661 mod=+0.522 | slope=  0.0%, q/g= 38.0%, decoh= 62.0% | coh=[1.06->0.86] full=[1.15->0.62]
  -- HEP_166 DELAYED (c_q=18.50, R_res=0.675) --
    ATLAS 2211 0-10% (233 GeV)  | obs=+0.367 mod=+0.413 | slope= 16.5%, q/g= 37.1%, decoh= 46.4% | coh=[0.75->0.53] full=[0.75->0.34]
    ATLAS 2504 0-10% (221 GeV)  | obs=+0.477 mod=+0.411 | slope= 19.8%, q/g= 30.8%, decoh= 49.4% | coh=[0.74->0.53] full=[0.74->0.33]
    ALICE 2107 0-10% (95 GeV)   | obs=+0.754 mod=+0.966 | slope= 39.0%, q/g= 35.8%, decoh= 25.2% | coh=[1.39->0.66] full=[1.43->0.46]
    CMS 2405 g+jet xJ>0.4       | obs=+0.000 mod=+0.254 | slope=  0.0%, q/g= 33.5%, decoh= 66.5% | coh=[1.04->0.95] full=[1.08->0.82]
    CMS 2405 g+jet xJ>0.8       | obs=+0.661 mod=+0.510 | slope=  0.0%, q/g= 36.7%, decoh= 63.3% | coh=[1.06->0.87] full=[1.11->0.60]

============================================================================================
SECTION 7: FINE-GRID (49x121) OAT & MULTI-FACTOR SYSTEMATIC MATRICES (gamma = 1)
============================================================================================
  --- 7A. Core 30-Cell Multi-Factor Matrix (5 Subsets x 2 Separation x 3 rho_sys, Nominal Medium) ---
    ALL_236    | PROMPT  | rho=0.00 | R=1.233 68%=[1.142,1.330] 95%=[1.059,1.430] | L(0.30)=0.258 fm | c2=219.1/234
    ALL_236    | PROMPT  | rho=0.50 | R=1.314 68%=[1.236,1.396] 95%=[1.165,1.477] | L(0.30)=0.275 fm | c2=288.0/234
    ALL_236    | PROMPT  | rho=0.75 | R=1.377 68%=[1.313,1.444] 95%=[1.254,1.511] | L(0.30)=0.288 fm | c2=411.4/234
    ALL_236    | DELAYED | rho=0.00 | R=0.941 68%=[0.832,1.052] 95%=[0.730,1.163] | L(0.30)=0.197 fm | c2=212.2/234
    ALL_236    | DELAYED | rho=0.50 | R=1.072 68%=[0.983,1.164] 95%=[0.901,1.253] | L(0.30)=0.224 fm | c2=284.4/234
    ALL_236    | DELAYED | rho=0.75 | R=1.154 68%=[1.082,1.227] 95%=[1.014,1.299] | L(0.30)=0.242 fm | c2=406.5/234
    HEP_166    | PROMPT  | rho=0.00 | R=0.973 68%=[0.871,1.089] 95%=[0.783,1.214] | L(0.30)=0.204 fm | c2=149.7/164
    HEP_166    | PROMPT  | rho=0.50 | R=1.013 68%=[0.923,1.113] 95%=[0.844,1.217] | L(0.30)=0.212 fm | c2=191.9/164
    HEP_166    | PROMPT  | rho=0.75 | R=1.054 68%=[0.976,1.137] 95%=[0.907,1.222] | L(0.30)=0.221 fm | c2=269.5/164
    HEP_166    | DELAYED | rho=0.00 | R=0.331 68%=[0.129,0.583] 95%=[0.064,0.791] | L(0.30)=0.069 fm | c2=150.5/164
    HEP_166    | DELAYED | rho=0.50 | R=0.663 68%=[0.491,0.817] 95%=[0.283,0.959] | L(0.30)=0.139 fm | c2=204.4/164
    HEP_166    | DELAYED | rho=0.75 | R=0.797 68%=[0.683,0.911] 95%=[0.571,1.020] | L(0.30)=0.167 fm | c2=292.5/164
    A2504_70   | PROMPT  | rho=0.00 | R=1.537 68%=[1.379,1.712] 95%=[1.239,1.898] | L(0.30)=0.322 fm | c2= 52.5/68
    A2504_70   | PROMPT  | rho=0.50 | R=1.620 68%=[1.489,1.756] 95%=[1.369,1.891] | L(0.30)=0.339 fm | c2= 66.1/68
    A2504_70   | PROMPT  | rho=0.75 | R=1.652 68%=[1.553,1.754] 95%=[1.459,1.855] | L(0.30)=0.346 fm | c2= 88.4/68
    A2504_70   | DELAYED | rho=0.00 | R=1.280 68%=[1.115,1.459] 95%=[0.966,1.645] | L(0.30)=0.268 fm | c2= 45.5/68
    A2504_70   | DELAYED | rho=0.50 | R=1.409 68%=[1.273,1.549] 95%=[1.147,1.687] | L(0.30)=0.295 fm | c2= 60.5/68
    A2504_70   | DELAYED | rho=0.75 | R=1.473 68%=[1.370,1.577] 95%=[1.272,1.679] | L(0.30)=0.308 fm | c2= 82.5/68
    A2211_144  | PROMPT  | rho=0.00 | R=0.975 68%=[0.870,1.095] 95%=[0.780,1.222] | L(0.30)=0.204 fm | c2=124.3/142
    A2211_144  | PROMPT  | rho=0.50 | R=1.030 68%=[0.937,1.131] 95%=[0.856,1.237] | L(0.30)=0.216 fm | c2=167.4/142
    A2211_144  | PROMPT  | rho=0.75 | R=1.068 68%=[0.989,1.151] 95%=[0.918,1.238] | L(0.30)=0.224 fm | c2=242.1/142
    A2211_144  | DELAYED | rho=0.00 | R=0.303 68%=[0.130,0.548] 95%=[0.065,0.760] | L(0.30)=0.064 fm | c2=118.9/142
    A2211_144  | DELAYED | rho=0.50 | R=0.645 68%=[0.474,0.799] 95%=[0.275,0.942] | L(0.30)=0.135 fm | c2=172.3/142
    A2211_144  | DELAYED | rho=0.75 | R=0.786 68%=[0.672,0.898] 95%=[0.559,1.008] | L(0.30)=0.164 fm | c2=257.4/142
    LOO_2211   | PROMPT  | rho=0.00 | R=1.524 68%=[1.371,1.692] 95%=[1.236,1.871] | L(0.30)=0.319 fm | c2= 80.1/90
    LOO_2211   | PROMPT  | rho=0.50 | R=1.625 68%=[1.494,1.762] 95%=[1.376,1.896] | L(0.30)=0.340 fm | c2= 96.0/90
    LOO_2211   | PROMPT  | rho=0.75 | R=1.671 68%=[1.572,1.773] 95%=[1.478,1.873] | L(0.30)=0.350 fm | c2=123.2/90
    LOO_2211   | DELAYED | rho=0.00 | R=1.289 68%=[1.127,1.464] 95%=[0.980,1.646] | L(0.30)=0.270 fm | c2= 76.7/90
    LOO_2211   | DELAYED | rho=0.50 | R=1.423 68%=[1.287,1.562] 95%=[1.161,1.698] | L(0.30)=0.298 fm | c2= 93.0/90
    LOO_2211   | DELAYED | rho=0.75 | R=1.486 68%=[1.383,1.590] 95%=[1.284,1.692] | L(0.30)=0.311 fm | c2=118.7/90
    --> Fixed-medium 10-cell (rho=0.5, 5 subsets x Prompt/Delayed) envelope: R_res in [0.645, 1.625] (L(0.30) in [0.135, 0.340] fm)
    --> Fixed-medium 30-cell (5 subsets x Prompt/Delayed x rho=0,0.5,0.75) : R_res in [0.303, 1.671] (L(0.30) in [0.064, 0.350] fm)

  --- 7B. 12 Medium/QCD/Vacuum Variations x 4 Dataset Subsets x 2 Separation (96 Multi-Factor Cells, rho=0.5) ---
    Conformal medium (qhat/T^3=const)   | ALL236_P=1.258[1.183,1.337] | ALL236_D=1.011[0.926,1.099] | HEP166_P=0.978[0.891,1.073] | HEP166_D=0.591[0.401,0.747]
    Wounded-nucleon entropy (n_part)    | ALL236_P=1.361[1.280,1.445] | ALL236_D=1.110[1.017,1.204] | HEP166_P=1.060[0.970,1.160] | HEP166_D=0.691[0.525,0.847]
    Lower T_max = 0.450 GeV             | ALL236_P=1.198[1.127,1.273] | ALL236_D=0.972[0.890,1.056] | HEP166_P=0.922[0.840,1.013] | HEP166_D=0.576[0.401,0.723]
    Higher T_max = 0.520 GeV            | ALL236_P=1.428[1.344,1.517] | ALL236_D=1.171[1.076,1.269] | HEP166_P=1.101[1.003,1.210] | HEP166_D=0.749[0.574,0.911]
    Lower T_c = 0.145 GeV               | ALL236_P=1.333[1.255,1.416] | ALL236_D=1.093[1.004,1.185] | HEP166_P=1.034[0.947,1.133] | HEP166_D=0.700[0.539,0.850]
    Higher T_c = 0.170 GeV              | ALL236_P=1.283[1.206,1.363] | ALL236_D=1.040[0.952,1.129] | HEP166_P=0.988[0.901,1.085] | HEP166_D=0.607[0.413,0.766]
    Earlier thermalization tau0=0.4fm   | ALL236_P=1.035[0.970,1.102] | ALL236_D=0.770[0.693,0.848] | HEP166_P=0.801[0.728,0.882] | HEP166_D=0.371[0.194,0.516]
    Later thermalization tau0=0.8fm     | ALL236_P=1.554[1.465,1.647] | ALL236_D=1.329[1.229,1.431] | HEP166_P=1.191[1.085,1.306] | HEP166_D=0.874[0.692,1.043]
    Lower alpha_s^med = 0.24            | ALL236_P=1.324[1.246,1.407] | ALL236_D=1.090[1.001,1.182] | HEP166_P=1.020[0.928,1.121] | HEP166_D=0.704[0.539,0.855]
    Higher alpha_s^med = 0.36           | ALL236_P=1.306[1.229,1.388] | ALL236_D=1.058[0.970,1.149] | HEP166_P=1.008[0.918,1.105] | HEP166_D=0.630[0.451,0.787]
    PYTHIA8 fq (2509 Fig. 3) on 2504    | ALL236_P=1.275[1.202,1.352] | ALL236_D=0.999[0.913,1.088] | HEP166_P=1.013[0.923,1.113] | HEP166_D=0.663[0.491,0.817]
    2504 stat-floor sensitivity 0.012   | ALL236_P=1.281[1.203,1.365] | ALL236_D=1.036[0.944,1.130] | HEP166_P=1.013[0.923,1.113] | HEP166_D=0.663[0.491,0.817]

  --- 7C. Updated 20 One-at-a-Time (OAT) Variants on Fine Grid (49x121, explicitly OAT-only) ---
    Nominal (ALL 236, SmoothDebye PROMPT, run, rho=0.5)  | R=1.314 68%=[1.236,1.396] 95%=[1.165,1.477] | L(0.30)=0.275 | c2=288.0/234
    Delayed r_perp = theta*max(t-t_f, 0)                 | R=1.072 68%=[0.983,1.164] 95%=[0.901,1.253] | L(0.30)=0.224 | c2=284.4/234
    HEPData-ONLY (166 pts, NO 2504.04805)                | R=1.013 68%=[0.923,1.113] 95%=[0.844,1.217] | L(0.30)=0.212 | c2=191.9/164
    ATLAS 2504.04805 ONLY (70 pts)                       | R=1.620 68%=[1.489,1.756] 95%=[1.369,1.891] | L(0.30)=0.339 | c2= 66.1/68
    ATLAS 2211.11470 ONLY (144 pts)                      | R=1.030 68%=[0.937,1.131] 95%=[0.856,1.237] | L(0.30)=0.216 | c2=167.4/142
    Leave-out ATLAS 2211 (2504+ALICE+CMS, 92 pts)        | R=1.625 68%=[1.494,1.762] 95%=[1.376,1.896] | L(0.30)=0.340 | c2= 96.0/90
    Uncorrelated sys (rho_sys = 0.0)                     | R=1.233 68%=[1.142,1.330] 95%=[1.059,1.430] | L(0.30)=0.258 | c2=219.1/234
    High correlated sys (rho_sys = 0.75)                 | R=1.377 68%=[1.313,1.444] 95%=[1.254,1.511] | L(0.30)=0.288 | c2=411.4/234
    Conformal medium (qhat/T^3=const)                    | R=1.258 68%=[1.183,1.337] 95%=[1.115,1.416] | L(0.30)=0.263 | c2=295.4/234
    Wounded-nucleon entropy (n_part)                     | R=1.361 68%=[1.280,1.445] 95%=[1.206,1.530] | L(0.30)=0.285 | c2=292.6/234
    Lower T_max = 0.450 GeV                              | R=1.198 68%=[1.127,1.273] 95%=[1.061,1.348] | L(0.30)=0.251 | c2=293.8/234
    Higher T_max = 0.520 GeV                             | R=1.428 68%=[1.344,1.517] 95%=[1.267,1.605] | L(0.30)=0.299 | c2=284.4/234
    Lower T_c = 0.145 GeV                                | R=1.333 68%=[1.255,1.416] 95%=[1.183,1.498] | L(0.30)=0.279 | c2=284.5/234
    Higher T_c = 0.170 GeV                               | R=1.283 68%=[1.206,1.363] 95%=[1.136,1.444] | L(0.30)=0.269 | c2=294.9/234
    Earlier thermalization tau0=0.4fm                    | R=1.035 68%=[0.970,1.102] 95%=[0.911,1.171] | L(0.30)=0.217 | c2=296.2/234
    Later thermalization tau0=0.8fm                      | R=1.554 68%=[1.465,1.647] 95%=[1.383,1.742] | L(0.30)=0.325 | c2=285.0/234
    Lower alpha_s^med = 0.24                             | R=1.324 68%=[1.246,1.407] 95%=[1.175,1.491] | L(0.30)=0.277 | c2=284.4/234
    Higher alpha_s^med = 0.36                            | R=1.306 68%=[1.229,1.388] 95%=[1.158,1.469] | L(0.30)=0.274 | c2=290.9/234
    PYTHIA8 fq (2509 Fig. 3) on 2504                     | R=1.275 68%=[1.202,1.352] 95%=[1.134,1.430] | L(0.30)=0.267 | c2=298.5/234
    2504 stat-floor sensitivity 0.012                    | R=1.281 68%=[1.203,1.365] 95%=[1.130,1.448] | L(0.30)=0.268 | c2=279.1/234

  --- 7D. Tiered Systematic Envelopes (SmoothDebye gamma=1, 49x121 Fine Grid) ---
    Tier 1 (20-variant OAT only, around ALL_236 Prompt)            : R_res in [1.013, 1.625] -> L(0.30) in [0.212, 0.340] fm
    Tier 2 (Fixed-medium 10-cell: 5 subsets x Prompt/Del, rho=0.5) : R_res in [0.645, 1.625] -> L(0.30) in [0.135, 0.340] fm
    Tier 3a (Multi-exp ALL236/HEP166 x P/D x 13 medium, rho=0.5)   : R_res in [0.371, 1.554] -> L(0.30) in [0.078, 0.325] fm
      min: Earlier thermalization tau0=0.4fm | HEP166 | D (R=0.371, 95%=[0.078,0.645])
      max: Later thermalization tau0=0.8fm | ALL236 | P (R=1.554, 95%=[1.383,1.742])
    Tier 3b (Full 126-cell multi-factor: all subsets/sep/rho/med)  : R_res in [0.303, 1.941] -> L(0.30) in [0.064, 0.406] fm
      min: Nominal | A2211_144 | DELAYED | rho=0.00 (R=0.303, 95%=[0.065,0.760])
      max: Later thermalization tau0=0.8fm | A2504 | P (R=1.941, 95%=[1.637,2.298])

============================================================================================
SECTION 8: CONDITIONAL BOUNDS L_res(T) [fm], DEBYE-LENGTH RATIO & CRITICAL ANGLE theta_res
============================================================================================
  Conditional baseline (ALL_236 Prompt SmoothDebye g=1): R_res = 1.314 (68% [1.236, 1.396], 95% [1.165, 1.477])
  HEPData-only + Delayed SmoothDebye g=1               : R_res = 0.663 (68% [0.491, 0.817], 95% [0.283, 0.959])
  T [GeV] | L(nom,P) | L(HEP,D) | Fixed-med env [fm] | Full MF env [fm]  | 1-loop lam_D | L/lam_D (nom / HEP,D / Full MF)
   0.180  |  0.459 fm|  0.231 fm| [0.225, 0.567] fm | [0.106, 0.677] fm |   0.371 fm   | 1.24 / 0.62 / [0.29, 1.82]
   0.220  |  0.375 fm|  0.189 fm| [0.184, 0.464] fm | [0.087, 0.554] fm |   0.323 fm   | 1.16 / 0.59 / [0.27, 1.71]
   0.260  |  0.317 fm|  0.160 fm| [0.156, 0.393] fm | [0.073, 0.469] fm |   0.287 fm   | 1.11 / 0.56 / [0.26, 1.64]
   0.300  |  0.275 fm|  0.139 fm| [0.135, 0.340] fm | [0.064, 0.406] fm |   0.258 fm   | 1.07 / 0.54 / [0.25, 1.58]
   0.350  |  0.236 fm|  0.119 fm| [0.116, 0.292] fm | [0.054, 0.348] fm |   0.229 fm   | 1.03 / 0.52 / [0.24, 1.52]
   0.400  |  0.206 fm|  0.104 fm| [0.101, 0.255] fm | [0.048, 0.305] fm |   0.207 fm   | 1.00 / 0.50 / [0.23, 1.48]
   0.485  |  0.170 fm|  0.086 fm| [0.083, 0.210] fm | [0.039, 0.251] fm |   0.177 fm   | 0.96 / 0.48 / [0.22, 1.42]

  Closed-form critical resolution angle theta_res(pT, cent) [rad] (z_eff=0.33, comparing formation floor theta_f):
  -- Prompt baseline R=1.314 --
    0-10%  (<L>=4.66fm,<T>=263MeV, Lr/L=0.067):  15G:0.197(tf:0.160) |  30G:0.152(tf:0.113) |  95G:0.106(tf:0.064) | 174G:0.092(tf:0.047) | 225G:0.087(tf:0.041) | 364G:0.081(tf:0.032) | 500G:0.077(tf:0.028)
    10-30% (<L>=3.76fm,<T>=259MeV, Lr/L=0.085):  15G:0.225(tf:0.178) |  30G:0.175(tf:0.126) |  95G:0.125(tf:0.071) | 174G:0.110(tf:0.052) | 225G:0.105(tf:0.046) | 364G:0.098(tf:0.036) | 500G:0.095(tf:0.031)
    30-50% (<L>=2.75fm,<T>=245MeV, Lr/L=0.122):  15G:0.278(tf:0.208) |  30G:0.220(tf:0.147) |  95G:0.164(tf:0.083) | 174G:0.148(tf:0.061) | 225G:0.143(tf:0.054) | 364G:0.136(tf:0.042) | 500G:0.132(tf:0.036)
    50-80% (<L>=1.76fm,<T>=218MeV, Lr/L=0.215):  15G:0.389(tf:0.260) |  30G:0.321(tf:0.184) |  95G:0.257(tf:0.103) | 174G:0.240(tf:0.076) | 225G:0.234(tf:0.067) | 364G:0.227(tf:0.053) | 500G:0.224(tf:0.045)
  -- HEPData delayed R=0.663 --
    0-10%  (<L>=4.66fm,<T>=263MeV, Lr/L=0.034):  15G:0.178(tf:0.160) |  30G:0.131(tf:0.113) |  95G:0.083(tf:0.064) | 174G:0.067(tf:0.047) | 225G:0.062(tf:0.041) | 364G:0.054(tf:0.032) | 500G:0.050(tf:0.028)
    10-30% (<L>=3.76fm,<T>=259MeV, Lr/L=0.043):  15G:0.201(tf:0.178) |  30G:0.149(tf:0.126) |  95G:0.095(tf:0.071) | 174G:0.078(tf:0.052) | 225G:0.072(tf:0.046) | 364G:0.063(tf:0.036) | 500G:0.059(tf:0.031)
    30-50% (<L>=2.75fm,<T>=245MeV, Lr/L=0.062):  15G:0.241(tf:0.208) |  30G:0.181(tf:0.147) |  95G:0.119(tf:0.083) | 174G:0.099(tf:0.061) | 225G:0.093(tf:0.054) | 364G:0.083(tf:0.042) | 500G:0.078(tf:0.036)
    50-80% (<L>=1.76fm,<T>=218MeV, Lr/L=0.109):  15G:0.320(tf:0.260) |  30G:0.246(tf:0.184) |  95G:0.171(tf:0.103) | 174G:0.148(tf:0.076) | 225G:0.141(tf:0.067) | 364G:0.130(tf:0.053) | 500G:0.125(tf:0.045)

============================================================================================
ALL ASSERTIONS PASSED. Verification completed cleanly in 61.5 s (exit 0).
============================================================================================
```

## Sources

All sources listed below were directly downloaded and inspected (full arXiv HTML/PDF texts or arXiv abstract records):

1. A. S. Kudinoor, D. Pablos, and K. Rajagopal, *Constraining the Resolution Length of Quark-Gluon Plasma with New Jet Substructure Measurements*, Phys. Rev. D (2026), arXiv:2509.08881 — https://arxiv.org/abs/2509.08881 (companion proceedings: *First Demonstration that Quark-Gluon Plasma has a Nonzero Resolution Length*, arXiv:2510.03390 — https://arxiv.org/abs/2510.03390).
2. P. Achenbach et al., *The Present and Future of QCD* (QCD Town Meeting White Paper, §3.2.3), Nucl. Phys. A 1047, 122874 (2024), arXiv:2303.02579 — https://arxiv.org/abs/2303.02579.
3. Nuclear Science Advisory Committee (NSAC), *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (§3.3.1.4 & Sidebar 3.4), 2023 — https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf.
4. ATLAS Collaboration, *Measurement of substructure-dependent jet suppression in Pb+Pb collisions at 5.02 TeV with the ATLAS detector*, Phys. Rev. C 107, 054909 (2023), arXiv:2211.11470 — https://arxiv.org/abs/2211.11470 (HEPData record `ins2512925`, Tables 1, 2, 15–18).
5. ATLAS Collaboration, *Measurement of substructure-dependent suppression of large-radius jets with charged particles in Pb+Pb collisions with ATLAS*, Phys. Lett. B 871, 139929 (2025), arXiv:2504.04805 — https://arxiv.org/abs/2504.04805.
6. ALICE Collaboration, *Measurement of the groomed jet radius and momentum splitting fraction in pp and Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV*, Phys. Rev. Lett. 128, 102001 (2022), arXiv:2107.12984 — https://arxiv.org/abs/2107.12984 (HEPData record `ins1893479`, Tables 8, 9, 11, 12).
7. CMS Collaboration, *Girth and groomed radius of jets recoiling against isolated photons in lead-lead and proton-proton collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV*, Phys. Lett. B 861, 139088 (2025), arXiv:2405.02737 — https://arxiv.org/abs/2405.02737 (HEPData record `ins2783507`).
8. ATLAS Collaboration, *Measurement of suppression of large-radius jets and its dependence on substructure in Pb+Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV with the ATLAS detector*, Phys. Rev. Lett. 131, 172301 (2023), arXiv:2301.05606 — https://arxiv.org/abs/2301.05606.
9. STAR Collaboration, *Differential measurements of jet substructure and partonic energy loss in Au+Au collisions at $\sqrt{s_{\rm NN}} = 200$ GeV*, Phys. Rev. C 105, 044906 (2022), arXiv:2109.09793 — https://arxiv.org/abs/2109.09793.
10. Y. Mehtar-Tani and K. Tywoniuk, *Radiative energy loss of neighboring subjets*, Nucl. Phys. A 979, 165 (2018), arXiv:1706.06047 — https://arxiv.org/abs/1706.06047; and *Sudakov suppression of jets in QCD media*, Phys. Rev. D 98, 051501(R) (2018), arXiv:1707.07361 — https://arxiv.org/abs/1707.07361.
11. Z. Hulcher, D. Pablos, and K. Rajagopal, *Resolution Effects in the Hybrid Strong/Weak Coupling Model*, JHEP 03 (2018) 010, arXiv:1707.05245 — https://arxiv.org/abs/1707.05245.
12. J. Casalderrey-Solana, Y. Mehtar-Tani, C. A. Salgado, and K. Tywoniuk, *New picture of jet quenching dictated by color coherence*, Phys. Lett. B 725, 357 (2013), arXiv:1210.7765 — https://arxiv.org/abs/1210.7765.
13. P. Caucal, E. Iancu, and G. Soyez, *Deciphering the $z_g$ distribution in ultrarelativistic heavy ion collisions*, JHEP 10 (2019) 273, arXiv:1907.04866 — https://arxiv.org/abs/1907.04866; P. Caucal, A. Soto-Ontoso, and A. Takacs, *Dynamically groomed jet radius in heavy-ion collisions*, Phys. Rev. D 105, 114046 (2022), arXiv:2111.14768 — https://arxiv.org/abs/2111.14768.
14. F. Domínguez, J. G. Milhano, C. A. Salgado, K. Tywoniuk, and V. Vila, *Mapping collinear in-medium parton splittings*, Eur. Phys. J. C 80, 11 (2020), arXiv:1907.03653 — https://arxiv.org/abs/1907.03653; S. Abreu, X. Mayo López, G. Milhano, and A. Soto-Ontoso, *A generalized picture of colour decoherence in dense QCD media*, arXiv:2410.24135 — https://arxiv.org/abs/2410.24135; M. V. Kuzmin and J. M. Silva, *QCD antenna radiative spectrum in dense media within the Improved Opacity Expansion*, JHEP 12 (2025) 022, arXiv:2507.00143 — https://arxiv.org/abs/2507.00143.
15. L. Apolinário, D. Costa, and A. Soto-Ontoso, *Bottom-up approach to describe groomed jet data in heavy-ion collisions*, arXiv:2601.13310 (2026) — https://arxiv.org/abs/2601.13310.
16. X.-P. Duan, L. Chen, G.-L. Ma, C. A. Salgado, and B. Wu, *Jet quenching and its substructure dependence due to color decoherence*, arXiv:2603.22014 (2026) — https://arxiv.org/abs/2603.22014.
17. H. Bossi, M. Larose, and Y. Mehtar-Tani, *The Colors of Jet Quenching*, arXiv:2609.05609 (2026) — https://arxiv.org/abs/2609.05609 (companion theory paper: Y. Mehtar-Tani, arXiv:2609.05614 — https://arxiv.org/abs/2609.05614).
18. P.-H. Hu, Z. Gao, L. Chen, L. Zhu, and H. Zhang, *A resolution-based framework for coherent and decoherent jet energy loss in NLO pQCD*, arXiv:2611.27324 (2026) — https://arxiv.org/abs/2611.27324.

## Comparison with known results

**Earlier submissions:** As of 2026-12-29, only our prior submission (issue `#11528`, https://github.com/OpenRSI-Foundation/physics-commons/issues/11528) exists for `PC-198` / `PC-000198` in `OpenRSI-Foundation/physics-commons`. This revision directly addresses all three reviewer requests on `#11528`: (1) replacing the one-at-a-time systematic envelope with a 126-cell multi-factor systematic matrix (including HEPData-only + delayed separation, $R_{\rm res} = 0.663$, 95% $[0.283, 0.959]$), explicitly quantifying the non-overlapping $3.60\sigma$ tension between ATLAS `2504.04805` and `2211.11470`, and dropping the claimed 7% Debye-length agreement; (2) stating the headline bound everywhere as conditional on the assumed prompt smooth-screening model while transparently highlighting that `Fixed Q_med` ($\Delta\ln Z = +8.88 / +9.06$) and constant-$L_{\rm res}$ variants (`SmoothDebye` delayed $\gamma=0$: $+7.76 / +3.57$; `StepDebye` prompt $\gamma=0$: $+11.67 / +8.54$) are globally favored over prompt smooth screening; and (3) recomputing all credible intervals and evidences on converged fine grids (`49 x 121`, audited against `97 x 241`).

| Study / Benchmark | Data Scope & Method | Resolution Scale Reported | Temperature Scaling $\gamma$ | Selection Bias & Cross-Model Evidence |
|---|---|---|---|---|
| **Kudinoor, Pablos, Rajagopal (`2509.08881`, PRD 2026)** | 4 discrete Hybrid Model values on `0–10%` ALICE (`2107.12984`) & ATLAS (`2301.05606`, `2504.04805`, single $p_T$ slice); visual comparison | Qualitative: $L_{\rm res} \sim (1\text{--}2)/(\pi T)$ (our $\chi^2$ audit of Fig. 2 gives $16.8$ vs. $20.3$ for $1/(\pi T)$ vs. $2/(\pi T)$ at $\rho=0$, and $19.3$ vs. $32.7$ at $\rho=0.5$) | Assumed $\gamma = 1$ a priori (not tested) | PYTHIA 8 $q/g$ check only; single holographic model; no CMS $\gamma$+jet |
| **Apolinário, Costa, Soto-Ontoso (`2601.13310`, Jan 2026)** | POWHEG+PYTHIA 8 + static brick ($L=4\text{ fm}$) $P_2^R$ vs. $P_1^R$ on `0–10%` ALICE & ATLAS `2211.11470` | Static $\hat{q} \in [0.13, 0.40]$ (ALICE) / $[0.18, 0.28]\text{ GeV}^2/\text{fm}$ (ATLAS); deviations between $P_2^R$ and coherent $P_1^R$ not statistically significant | Static constant brick (no $T(t)$ or centrality scan) | Notes $p_T$ selection bias and $14\text{--}27\%$ NLO vacuum sensitivity; no ATLAS `2504` or CMS $\gamma$+jet |
| **Bossi, Larose, Mehtar-Tani (`2609.05609`, Sept 2026)** | Joint fit to `0–10%` CMS PbPb EEC ($R_L < 0.07$) + ATLAS inclusive jet $R_{AA}$ across 4 $p_T$ windows | Effective `0–10%` angle $\theta_c = 0.057 \pm 0.005\,(\text{fit})\,^{+0.014}_{-0.008}\,(\text{syst})\text{ rad}$ (restores Casimir scaling) | Single centrality `0–10%` (no $L_{\rm res}(T)$ or $\gamma$ extraction) | Small-angle EEC + inclusive $R_{AA}$; no groomed-radius / multi-centrality / cross-model Bayesian evidence |
| **Duan et al. (`2603.22014`) & Hu et al. (`2611.27324`, 2026)** | DLA / NLOJet++ + fixed virtuality / invariant-mass cutoff on `0–10%` ATLAS inclusive/subjet data | $Q_0 = 35\text{ GeV}$ (`2603.22014`), $Q_{\rm med} = 10\text{--}20\text{ GeV}$ (`2611.27324`, $\theta_{\rm res} \propto 1/p_T$) | $T$-independent cutoff (no spatial $L_{\rm res}(T)$) | Not tested against CMS $\gamma$+jet (where we find $\chi^2_{\rm CMS} = 29.2/8$, yet globally `Fixed Q_med` still wins by $\Delta\ln Z \approx +9$ on 236 & 166 pts) |
| **This Work (`PC-000198`, Rev. 2)** | Exact expanding-medium Laplace/Mellin formalism + 2D Glauber+Bjorken + converged fine-grid (`49 x 121`) correlated-systematic Bayesian inference on **236 pts across 4 LHC experiments** (8 centralities, $95\text{--}501\text{ GeV}$) + **166-pt HEPData-only** + **126-cell multi-factor systematics** + **Kernel B cross-check** | **Conditional on prompt smooth screening ($\gamma=1$):** $R_{\rm res} = \mathbf{1.314^{+0.082}_{-0.078}}$ (68% $[1.236, 1.396]$, 95% $[1.165, 1.477]$); HEPData-only prompt **$1.013^{+0.100}_{-0.090}$**, delayed **$0.663^{+0.154}_{-0.172}$** (95% $[0.283, 0.959]$). Multi-factor envelopes: $[0.645, 1.625]$ (fixed medium, $\rho=0.5$), $[0.371, 1.554]$ (multi-exp $\times$ medium), $[0.303, 1.941]$ (all 126 cells; $L_{\rm res}/\lambda_D = 0.25\text{--}1.58$ at $0.30\text{ GeV}$ — no robust Debye-length match). Diagnoses non-overlapping **$3.60\sigma$ tension** between ATLAS `2504` ($[1.369, 1.891]$) and `2211` ($[0.856, 1.237]$). `0–10%` $\theta_{\rm res} = 0.050\text{--}0.087\text{ rad}$ brackets `2609.05609`. | Conditional prompt smooth: $\gamma = +1.34^{+0.45}_{-0.38}$ (236 pts), $+0.62^{+0.40}_{-0.38}$ (HEPData); shifts to $\gamma = -0.95$ / $-1.33$ under delayed separation, proving $\gamma$ is degenerate with $t_f$ on Run-2 data | Decisively excludes $L_{\rm res}=\infty$ ($\Delta\ln Z = -437.2 / -217.3$) and $L_{\rm res}=0$ ($\Delta\ln Z = -67.2\text{ to }-769.3$), **yet shows prompt smooth screening ($\gamma=1$) is NOT globally preferred**: `Fixed Q_med` ($\Delta\ln Z = +8.88 / +9.06$), delayed constant-$L_{\rm res}$ ($+7.76 / +3.57$), and prompt `StepDebye` $\gamma=0$ ($+11.67 / +8.54$) are globally favored across both datasets despite CMS tension with `Fixed Q_med`. Exact 4-stage decomposition (ATLAS: $42\text{--}49\%$ decoherence; ALICE: $25\text{--}27\%$; CMS $x_{J\gamma}>0.8$: $62\text{--}63\%$) |
