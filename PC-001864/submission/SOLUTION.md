# PC-001864: Quantitative Survival-Hazard Bounds, Quartic-Fold Hysteron Theory, and Finite-Size Crossover for the Event-Free Elastic Interval in Annealed and Ultrastable Glasses

## Result

We establish quantitative finite-size numerical bounds, an intensive cumulative-hazard $N$-homogeneity audit across system size $N$, and three supporting analytical propositions for the first plastic rearrangement strain $\gamma_1(N)$ under athermal quasistatic simple shear (AQS) in canonical 2D and 3D swap-equilibrated polydisperse inverse-power-law ($r^{-12}$) glasses (Ninarello, Berthier, and Coslovich, 2017; Berthier et al., 2019), spanning from high-temperature liquid quenches down to deeply ultrastable glasses below the experimental glass transition proxy ($T_p = 1.00, 0.20, 0.12, 0.08, 0.06, 0.05$ in 2D at $\rho = 1.0$, where $T_{\mathrm{MCT}} = 0.123$ and $T_g \approx 0.082$, across $N \in [64, 4096]$, $9{,}630$ independent realizations; and $T_p = 0.50, 0.20, 0.08$ in 3D at $\rho = 1.0$, where $T_{\mathrm{MCT}} = 0.104$ and $T_g \approx 0.072$, across $N \in [128, 512]$, $1{,}080$ realizations with bilateral $\pm xy$ shear; in 2D, all ensembles except $T_p = 1.00, N = 4096$ have bilateral $\pm xy$ shear).

1. **Intensive Cumulative Hazard $h_N(\gamma; T_p) \equiv -\frac{1}{N}\ln \mathbb{P}(\gamma_1^+(N) > \gamma)$: Where $N$-Homogeneity Holds and Where Deviations Occur.**
   In deeply annealed and ultrastable glasses well below $T_{\mathrm{MCT}}$—even where the sample-mean decay slope $\beta_{\mathrm{eff}} = -\mathrm{d}\ln\langle\gamma_1^+\rangle / \mathrm{d}\ln N$ appears nearly flat ($\beta_{\mathrm{eff}} \approx 0.15\text{--}0.40$)—the intensive cumulative hazard $h_N(\gamma; T_p)$ is strictly positive and passes all likelihood-ratio $N$-homogeneity tests (LRTs) across $N \ge 128$ in **2D $T_p = 0.08$**, **2D $T_p = 0.06$**, and **3D $T_p = 0.08$**, while being marginal at $\gamma = 0.040$ in sparse **2D $T_p = 0.05$** ($4$ unilateral events). By contrast, $N$-homogeneity does **not** hold uniformly across all $T_p \le 0.20$: statistically significant deviations ($p < 0.05$) appear in high-temperature / near-$T_{\mathrm{MCT}}$ ensembles (2D $T_p = 1.00$, 2D $T_p = 0.20$ bilateral, 2D $T_p = 0.12$ unilateral at $\gamma \ge 0.030$, and 3D $T_p = 0.20 \approx 1.9\,T_{\mathrm{MCT}}$). All 42 tested $(\text{dim}, T_p, \gamma_0)$ rows (unilateral $+$ and bilateral $\pm$) are reported in full in Table B. Specifically:
   - **2D well-annealed glass ($T_p = 0.08 \approx T_g$, $N \in \{128, 256, 512, 1024, 2048\}$, $e_{\mathrm{IS}} \approx 0.1663$, $G_0 \approx 6.53$):** all 6 unilateral ($p^+ \in [0.286, 0.989]$) and all 6 bilateral ($p^\pm \in [0.554, 0.924]$) tests pass:
     - $h^+(0.005) = 0.43\,[0.31,\,0.59]\times 10^{-4}\ \text{particle}^{-1}$ ($p^+ = 0.286$, $p^\pm = 0.889$),
     - $h^+(0.010) = 0.93\,[0.73,\,1.15]\times 10^{-4}$ ($p^+ = 0.378$, $p^\pm = 0.820$),
     - $h^+(0.020) = 1.99\,[1.69,\,2.32]\times 10^{-4}$ ($p^+ = 0.524$, $p^\pm = 0.554$),
     - $h^+(0.030) = 3.72\,[3.29,\,4.19]\times 10^{-4}$ ($p^+ = 0.546$, $p^\pm = 0.924$),
     - $h^+(0.040) = 6.27\,[5.67,\,6.92]\times 10^{-4}$ ($p^+ = 0.989$, $p^\pm = 0.916$),
     - $h^+(0.055) = 15.64\,[14.47,\,16.88]\times 10^{-4}$ ($p^+ = 0.920$, $p^\pm = 0.614$).
     The effective mean-strain decay slope turns mildly upward at $N = 1024 \to 2048$ ($\beta_{\mathrm{eff}} = 0.324 \to 0.328 \to 0.345 \to 0.403 \pm 0.086$).
   - **2D ultrastable glass ($T_p = 0.06 < T_g$, $N \in \{128, 256, 512, 1024\}$, $e_{\mathrm{IS}} \approx 0.1544$, $G_0 \approx 7.09$):** all 5 unilateral ($p^+ \in [0.127, 0.995]$) and all 5 bilateral ($p^\pm \in [0.327, 0.977]$) tests pass:
     - $h^+(0.015) = 0.15\,[0.05,\,0.34]\times 10^{-4}$ ($p^+ = 0.127$; bilateral $h^\pm/2 = 0.22\,[0.12,\,0.38]\times 10^{-4}$, $p^\pm = 0.490$),
     - $h^+(0.020) = 0.22\,[0.09,\,0.45]\times 10^{-4}$ ($p^+ = 0.843$; $p^\pm = 0.666$),
     - $h^+(0.030) = 0.64\,[0.38,\,0.99]\times 10^{-4}$ ($p^+ = 0.995$; $p^\pm = 0.977$),
     - $h^+(0.040) = 1.26\,[0.87,\,1.73]\times 10^{-4}$ ($p^+ = 0.880$; $p^\pm = 0.975$),
     - $h^+(0.055) = 4.89\,[4.05,\,5.85]\times 10^{-4}$ ($p^+ = 0.670$; $p^\pm = 0.327$).
   - **2D deeply ultrastable glass ($T_p = 0.05$, $N \in \{128, 256, 512\}$, $e_{\mathrm{IS}} \approx 0.1482$, $G_0 \approx 7.33$):** not rejected at $\alpha = 0.05$, with marginal $\gamma = 0.040$ unilateral test ($4$ total events: $1/180, 3/160, 0/100$):
     - $h^+(0.040) = 0.35\,[0.11,\,0.81]\times 10^{-4}$ ($p^+ = 0.084$, parametric bootstrap $p = 0.081$; bilateral $h^\pm/2 = 0.48\,[0.25,\,0.83]\times 10^{-4}$, $p^\pm = 0.178$),
     - $h^+(0.055) = 1.51\,[0.90,\,2.35]\times 10^{-4}$ ($p^+ = 0.311$; bilateral $h^\pm/2 = 1.95\,[1.42,\,2.60]\times 10^{-4}$, $p^\pm = 0.352$).
   - **3D well-annealed glass ($T_p = 0.08 < T_{\mathrm{MCT}} = 0.104$, $N \in \{128, 256, 512\}$, $e_{\mathrm{IS}} \approx 0.1997$):** all 4 unilateral ($p^+ \in [0.225, 0.434]$) and all 4 bilateral ($p^\pm \in [0.120, 0.508]$) tests pass:
     - $h^+(0.005) = 2.74\,[1.79,\,3.99]\times 10^{-4}$ ($p^+ = 0.354$, $p^\pm = 0.120$),
     - $h^+(0.010) = 7.58\,[5.83,\,9.65]\times 10^{-4}$ ($p^+ = 0.225$, $p^\pm = 0.508$),
     - $h^+(0.020) = 17.35\,[14.40,\,20.69]\times 10^{-4}$ ($p^+ = 0.383$, $p^\pm = 0.419$),
     - $h^+(0.030) = 28.64\,[24.41,\,33.37]\times 10^{-4}$ ($p^+ = 0.434$, $p^\pm = 0.507$).
   - **Explicitly documented cases with $p < 0.10$ (full details in Table B):**
     - **2D $T_p = 1.00$** (high-$T_p$ liquid quench): $N$-homogeneity is rejected at every tested strain ($p^+ \in [0.001, 0.018]$, $p^\pm \in [0.005, 0.037]$ for $N \le 2048$) due to genuine downward finite-$N$ drift of $h_N(\gamma)$ accompanying the drift of $e_{\mathrm{IS}}$ ($0.2383 \to 0.2353$).
     - **2D $T_p = 0.20$** ($T_{\mathrm{MCT}} < T_p < T_{\mathrm{onset}}$): unilateral $+$ shear passes ($p^+ \in [0.391, 0.961]$), but bilateral $\pm$ shear rejects homogeneity at $\gamma = 0.004$ ($p^\pm = 0.019$, non-monotonic $h_N^\pm/2 = 6.73, 6.11, 4.27, 5.30 \times 10^{-4}$).
     - **2D $T_p = 0.12 \approx T_{\mathrm{MCT}}$:** unilateral $+$ shear passes for $\gamma \le 0.020$ ($p^+ \in [0.315, 0.702]$) but **rejects** $N$-independence at $\gamma = 0.030, 0.040, 0.055$ ($p^+ = 0.048, 0.024, 0.019$; bilateral $p^\pm = 0.907, 0.187, 0.448$, with $p^\pm = 0.064$ at $\gamma = 0.002$). Per-$N$ breakdown shows this discrepancy is driven by $h_{128}^+$ sitting *below* $N \ge 256$ (e.g., at $\gamma = 0.040$: $23.8$ vs. $34.1, 34.6, 33.2\times 10^{-4}$, giving $p^+ = 0.970$ for $N \ge 256$; and $p^- = 0.977$ across all $N \ge 128$ in $-$ shear)—opposite in direction to $h_N \to 0$, yet a genuine failure of strict $N \ge 128$ homogeneity.
     - **3D $T_p = 0.20$** ($\approx 1.9\,T_{\mathrm{MCT}}$, still in the liquid-quench regime with $e_{\mathrm{IS}} = 0.2500 \to 0.2454$ across $N = 128 \to 512$): rejects homogeneity at $\gamma = 0.002$ ($p^+ = 0.043, p^\pm = 0.036$) and at $\gamma = 0.015$ ($p^+ = 0.091, p^\pm = 0.003$, where $h_N^\pm/2$ drops monotonically $47.0 \to 31.4 \to 27.1 \times 10^{-4}$).

2. **Hard-Gap Upper Bounds ($g_{\min}$ and $g_{0,95}$) and Non-Determination of the Small-Strain Pseudogap Exponent $\theta$.**
   Any single verified plastic event at $\gamma_1$ imposes an immediate, model-free deterministic upper bound $g_0 < \min(\gamma_1) \equiv g_{\min}$ on any hard event-free gap $g_0$ (where $\mathbb{P}(\gamma_1 \le g_0) = 0$). Fitting the right-censored gapped Weibull-hazard model $h(\gamma) = c\max(0, \gamma - g_0)^{1+\theta}$ yields the following gap upper bounds (model-free $g_{\min}$ and 95% profile-likelihood $g_{0,95}$; full Table C):
   - 2D $T_p = 1.00$: $g_{\min}^+ = 3\times 10^{-5}$ ($g_{0,95}^+ < 3\times 10^{-5}$), $g_{\min}^\pm = 2\times 10^{-5}$;
   - 2D $T_p = 0.20$: $g_{\min}^+ = 2\times 10^{-5}$ ($g_{0,95}^+ < 2\times 10^{-5}$);
   - 2D $T_p = 0.12$: $g_{\min}^+ = 1.9\times 10^{-4}$ ($g_{0,95}^+ < 1.9\times 10^{-4}$), $g_{\min}^\pm = 1.5\times 10^{-5}$ ($g_{0,95}^\pm < 1.5\times 10^{-5}$);
   - 2D $T_p = 0.08$: $g_{\min}^+ = 1.6\times 10^{-4}$ ($g_{0,95}^+ < 1.6\times 10^{-4}$), $g_{\min}^\pm = 1.1\times 10^{-4}$ ($g_{0,95}^\pm < 1.1\times 10^{-4}$);
   - 2D $T_p = 0.06$: $g_{\min}^+ = 5.47\times 10^{-3}$ ($g_{0,95}^+ < 5.30\times 10^{-3}$ at $\gamma_{\mathrm{cut}}=0.045$), $g_{\min}^\pm = 1.9\times 10^{-4}$ ($g_{0,95}^\pm < 1.7\times 10^{-4}$);
   - 2D $T_p = 0.05$: $g_{\min}^+ = 3.081\times 10^{-2}$ ($g_{0,95}^+ < 3.078\times 10^{-2}$), $g_{\min}^\pm = 2.050\times 10^{-2}$ ($g_{0,95}^\pm < 1.593\times 10^{-2}$);
   - 3D $T_p = 0.08$: $g_{\min}^+ = 5.5\times 10^{-4}$ ($g_{0,95}^+ < 5.5\times 10^{-4}$), $g_{\min}^\pm = 3.0\times 10^{-4}$ ($g_{0,95}^\pm < 3.0\times 10^{-4}$).
   *(Across Table C, the gap likelihood-ratio statistic $2\Delta\mathrm{LL}$ lies in $[0.00, 4.02]$ unilaterally and $[0.00, 5.38]$ bilaterally, with the two values above $3.84$ occurring at tiny thresholds $g_0 \lesssim g_{\min} \in [2\times 10^{-5}, 5.5\times 10^{-4}]$ where the shifted Weibull threshold MLE for $1 < q < 2$ is non-regular and super-efficient.)*

   **Crucially, the asymptotic small-strain pseudogap exponent $\theta$ is NOT determined by these finite-size data.** Across ensembles, shear directions ($+$ vs. $\pm$), censoring cutoffs $\gamma_{\mathrm{cut}}$, and single- vs. two-population fits (Tables C and D), the fitted exponent $\hat{\theta}$ spans a wide range and does **not** settle around $\theta \approx 1/4$:
   - Low values $\hat{\theta} \approx 0.00\text{--}0.10$: e.g., 2D $T_p = 0.12$ bilateral $\hat{\theta}^\pm = 0.052 \pm 0.039$ ($\gamma_{\mathrm{cut}} = 0.025$); 2D $T_p = 0.08$ at $\gamma_{\mathrm{cut}} = 0.015$ giving $\hat{\theta}^+ = 0.011 \pm 0.096$, $\hat{\theta}^\pm = 0.035 \pm 0.071$; 3D $T_p = 0.20$ at $\gamma_{\mathrm{cut}} = 0.015$ giving $\hat{\theta}^+ = 0.029 \pm 0.067$ ($\hat{\theta}^\pm = 0.100 \pm 0.055$); and the 2D $T_p = 0.08$ two-population fit yielding free $q_1 = 0.982 \pm 0.079$ ($\hat{\theta} = -0.018 \pm 0.079$) unilaterally and $q_1 = 1.033 \pm 0.061$ bilaterally, **disfavoring** $q_1 = 5/4$ ($\theta = 1/4$) with $2\Delta\mathrm{LL} = 10.29$ ($+$) and $11.82$ ($\pm$) (and $2\Delta\mathrm{LL} = 28.13$ at 2D $T_p = 0.12$ bilateral, $q_1 = 1.012 \pm 0.046$).
   - Intermediate values $\hat{\theta} \approx 0.12\text{--}0.34$: e.g., 2D $T_p = 1.00$ ($\hat{\theta}^+ = 0.239\text{--}0.252$ pooled, but $0.167\text{--}0.198$ on 5 of 6 individual $N$ sizes and $0.170\text{--}0.188$ bilaterally due to upward pooling bias from downward $h_N$ drift), 2D $T_p = 0.20$ ($0.097 \pm 0.065$ at $\gamma_{\mathrm{cut}}=0.005$ vs. $0.198 \pm 0.040$ at $0.015$), 2D $T_p = 0.12$ unilateral ($0.210 \pm 0.058$), 2D $T_p = 0.08$ unilateral rising monotonically with cutoff from $0.011 \pm 0.096$ ($\gamma_{\mathrm{cut}}=0.015$) to $0.183 \pm 0.080$ ($0.025$) and $0.342 \pm 0.070$ ($0.035$), 3D $T_p = 0.50$ ($0.119 \pm 0.073$ $+$, $0.167 \pm 0.059$ $\pm$), and 3D $T_p = 0.08$ ($0.225 \pm 0.095$ $+$, $0.265 \pm 0.075$ $\pm$ at $\gamma_{\mathrm{cut}} = 0.025$).
   - High effective values in ultrastable 2D glasses due to bulk-cliff intrusion: 2D $T_p = 0.06$ unilateral gives $\hat{\theta}^+ = 0.996 \pm 0.413$ ($\gamma_{\mathrm{cut}} = 0.035$, $K=23$) and $1.422 \pm 0.349$ ($\gamma_{\mathrm{cut}} = 0.045$, $K=47$; bilateral $0.457 \pm 0.208$ and $0.779 \pm 0.190$; two-population free $q_1^+ = 1.262 \pm 0.396$, $q_1^\pm = 1.048 \pm 0.199$), and 2D $T_p = 0.05$ ($\gamma_{\mathrm{cut}} = 0.055$) gives $\hat{\theta}^+ = 4.585 \pm 1.348$ ($\hat{\theta}^\pm = 4.516 \pm 0.842$).

3. **Arrhenius Defect Depletion in 2D and Exact Two-Population Crossover Size $N^*(T_p)$ (Proposition 3).**
   Across the four glassy 2D temperatures ($T_p \in \{0.12, 0.08, 0.06, 0.05\}$, spanning a $\sim 90\times$ drop in $h$ at $\gamma_0 = 0.040$), the pooled intensive hazard at fixed strain obeys an Arrhenius form $h(\gamma_0; T_p) = h_0(\gamma_0)\exp[-E_{\mathrm{def}}(\gamma_0)/T_p]$:
   - $\gamma_0 = 0.040$ ($T_p \in \{0.12, 0.08, 0.06, 0.05\}$): $E_{\mathrm{def}}^+ = 0.3866 \pm 0.0140$, $h_0 = 0.0788$, $\chi^2 = 0.00$ ($\mathrm{df} = 2$) [bilateral: $0.3752 \pm 0.0118$, $\chi^2 = 1.13$];
   - $\gamma_0 = 0.030$ ($T_p \in \{0.12, 0.08, 0.06\}$): $E_{\mathrm{def}}^+ = 0.4118 \pm 0.0172$, $\chi^2 = 0.05$ ($\mathrm{df} = 1$) [bilateral: $0.4042 \pm 0.0140$, $\chi^2 = 0.17$];
   - $\gamma_0 = 0.020$ ($T_p \in \{0.12, 0.08, 0.06\}$): $E_{\mathrm{def}}^+ = 0.4425 \pm 0.0224$, $\chi^2 = 0.72$ ($\mathrm{df} = 1$) [bilateral: $0.4440 \pm 0.0169$, $\chi^2 = 0.10$];
   tracking the suppression of the nonphononic vibrational QLM prefactor $A_g(T_p)$ extracted from $\omega_{\min}(N=128)$ ($A_g = 0.156 \to 0.149 \to 4.40\times 10^{-2} \to 4.24\times 10^{-3} \to 4.3\times 10^{-4}$ across $T_p = 1.00 \to 0.06$).
   Full-distribution maximum-likelihood fitting of the two-population hazard $h(\gamma) = c_1 \gamma^{q_1} + c_2 \gamma^{q_2}$ ($q_1 = 1+\theta$, Proposition 3) reproduces $\langle\gamma_1^+(N)\rangle$ across all measured $N$ at $T_p = 0.08$ and $0.06$ to within $<4\%$ and yields crossover system sizes
   $$N^*(T_p) = c_1(T_p)^{-\frac{q_2}{q_2 - q_1}} \, c_2(T_p)^{\frac{q_1}{q_2 - q_1}},$$
   with fitted unilateral values $N^*(0.08) \approx 2.0\text{--}2.8\times 10^3$ (bilateral $0.9\text{--}1.2\times 10^3$) and $N^*(0.06) \approx 2.7\times 10^4$ (bilateral $6.5\text{--}7.1\times 10^3$). Because the exponent on $c_1^{-1}$ is $q_2/(q_2 - q_1) \approx 1.31\text{–}1.41 > 1$ (for $q_2 \approx 4.1\text{–}5.1$) and the fitted bulk-cliff prefactor $c_2(T_p)$ itself changes several-fold between $T_p = 0.08$ and $0.06$ ($7.33\times$ free, $5.20\times$ at $q_1 = 5/4$, alongside steepening of $q_2$ from $4.13 \to 5.09$), $N^*(T_p)$ does **not** follow the simple scaling $\exp(+E_{\mathrm{def}}/T_p)$; its empirical ratio $N^*(0.06)/N^*(0.08) \approx 9.9\times$ (free) to $13.7\times$ ($q_1=5/4$) significantly exceeds $\exp[E_{\mathrm{def}}(\frac{1}{0.06}-\frac{1}{0.08})] \approx 5.0\text{–}6.3\times$.

4. **Conditional Macroscopic Survival-Probability Upper Bounds Under $N$-Extensivity.**
   Conditional on the $N$-extensive survival law $S_N(\gamma_0; T_p) = \exp[-N h(\gamma_0; T_p)]$ continuing to hold beyond the simulated system sizes—an assumption directly supported across all tested $N \ge 128$ in the deeply annealed / ultrastable ensembles 2D $T_p = 0.08, 0.06$ and 3D $T_p = 0.08$ (and marginally at sparse 2D $T_p = 0.05$, but **not** where $h_N$ drifts downward with $N$ as at 2D $T_p = 1.00$ and 3D $T_p = 0.20$)—substituting the exact 95% profile-likelihood lower bound $h_{\mathrm{lo},95}(\gamma_0; T_p)$ gives conservative 95%-confidence upper bounds on the probability that an untrained glass of size $N$ stays event-free up to strain $\gamma_0$:
   - 2D $T_p = 0.08$, $\gamma_0 = 0.010$: $\mathbb{P}(\gamma_1^+ > 0.010) \le 6.67\times 10^{-4}$ at $N = 10^5$ and $\le 1.75\times 10^{-32}$ at $N = 10^6$ ($N_{95\%} \le 4.10\times 10^4$);
   - 2D $T_p = 0.06$, $\gamma_0 = 0.030$: $\mathbb{P}(\gamma_1^+ > 0.030) \le 2.26\times 10^{-2}$ at $N = 10^5$ and $\le 3.43\times 10^{-17}$ at $N = 10^6$ ($N_{95\%} \le 7.90\times 10^4$); at $\gamma_0 = 0.020$, $\le 1.49\times 10^{-4}$ at $N = 10^6$;
   - 2D $T_p = 0.05$, $\gamma_0 = 0.040$: $\mathbb{P}(\gamma_1^+ > 0.040) \le 2.00\times 10^{-5}$ at $N = 10^6$ (at $\gamma_0 = 0.055$, $\le 1.20\times 10^{-4}$ at $N = 10^5$);
   - 3D $T_p = 0.08$, $\gamma_0 = 0.005$: $\mathbb{P}(\gamma_1^+ > 0.005) \le 1.75\times 10^{-8}$ at $N = 10^5$.

5. **Exact Separation of Event-Free Elasticity from Reversible Hysteron Cycles via the 4-Regime Quartic-Fold Theorem (Proposition 1).**
   Direct cyclic unloading checks in the 2D archive verify that $100.0\%$ of $N=256$ realizations across all six temperatures ($2{,}068/2{,}068$; $99.97\%$ including $1{,}018/1{,}019$ at $N=64, T_p=1.00$) return to $\mathbf{R}_0$ from $\gamma_1^-$, while the fraction of *post-event* unloading paths ($0 \to \gamma_1^+ \to 0$) that still return to $\mathbf{R}_0$ (reversible hysterons) jumps sharply upon annealing: from $49.2\%$ ($T_p = 1.00$) and $50.9\%$ ($T_p = 0.20$) to $81.1\%$ ($T_p = 0.12$), $92.2\%$ ($T_p = 0.08$), $89.1\%$ ($T_p = 0.06$), and $91.9\%$ ($T_p = 0.05$) in 2D. Proposition 1 explains this analytically: in the 1D quartic-fold normal form, high-asymmetry metastable defects ($a > \sqrt{3}$) suffer a Boltzmann energy penalty $\Delta E_{\mathrm{asym}} \sim \frac{9}{8}\tau^4/\chi^3$ as $T_p \to 0$, whereas monostable reversible hysterons ($\sqrt{2} \le a < \sqrt{8/3}$) pay zero ground-state energy asymmetry and dominate deeply annealed glasses.

---

## Claim

partial result

Specifically, we provide three rigorous finite-size analytical propositions (Propositions 1–3, with sign-safe eigenvalue bounds in Proposition 2 and the exact two-population crossover formula in Proposition 3) together with a complete, unfiltered statistical audit and independently verifiable quantitative numerical bounds ($h_N$, $g_{\min}$, $g_{0,95}$, $E_{\mathrm{def}}$, $N^*(T_p)$, and conditional $S_N(\gamma_0)$) across canonical 2D and 3D swap-equilibrated glasses down to deeply ultrastable states. We do **not** claim a rigorous mathematical proof from the continuum $T_p$-Gibbs + steepest-descent quench measure that $\liminf_{N\to\infty} h_N(\gamma; T_p) > 0$ for every arbitrarily small $\gamma > 0$ as $N \to \infty$, nor do our finite-size data determine the asymptotic small-strain pseudogap exponent $\theta$; both remain open.

---

## Which open part

Physics Commons PC-001864 asks whether, for fixed density and preparation including highly annealed (ultrastable) glasses, $\gamma_1(N) \to 0$ in probability as $N \to \infty$ or whether a positive event-free elastic interval survives where $\mathbb{P}(\gamma_1(N) \le \gamma_0) \to 0$. As summarized by Hentschel et al. (*Phys. Rev. E* 83, 061101, 2011, `arXiv:1101.0101`), Berthier, Biroli, Manning, and Zamponi (*Nat. Rev. Phys.* 7, 313–330, 2025, `arXiv:2401.09385`, §II.1), Lerner et al. (*Phys. Rev. E* 98, 063001, 2018, `arXiv:1806.09134`, Secs. V–VI), and Mäkinen et al. (*Phys. Rev. E* 111, 014107, 2025, §III B), three specific quantitative obstacles left this question open for highly annealed glasses:

1. **Lack of an $N$-homogeneity test and quantitative lower bound on rare pre-yielding defect concentration in ultrastable glasses.** Prior finite-size studies focused on the mean $\langle\gamma_1(N)\rangle$, which plateaus on accessible $N$ in ultrastable glasses and creates an apparent small-strain gap. Our intensive cumulative hazard analysis $h_N(\gamma; T_p) = -\frac{1}{N}\ln\mathbb{P}(\gamma_1(N) > \gamma)$ directly audits $N$-extensivity across $4\times\text{--}16\times$ in $N$—identifying both the deeply annealed regimes where strict $N$-homogeneity holds and the higher-$T_p$/near-$T_{\mathrm{MCT}}$ cases where finite-size deviations occur—and places exact profile-likelihood lower bounds on $h(\gamma; T_p)$ and model-free / profile-likelihood upper bounds on any putative hard gap $g_0$.
2. **Quantitative crossover size $N^*(T_p)$ and why finite-size tail fits fail to pin down $\theta$.** We establish the Arrhenius depletion law $h(\gamma_0; T_p) \propto e^{-E_{\mathrm{def}}/T_p}$ across four glassy 2D temperatures, extract $N^*(T_p) = c_1^{-q_2/(q_2-q_1)} c_2^{q_1/(q_2-q_1)}$ explicitly from full-distribution two-population hazard fits, and show transparently across cutoffs, shear modes, and per-$N$ fits why the small-strain pseudogap exponent $\theta$ is strongly contaminated by bulk-cliff mixing and finite-size effects and is not uniquely determined by current finite-$N$ data.
3. **Microscopic distinction between event-free elasticity ($\gamma < \gamma_1$) and reversible cyclic return after plastic events ($\gamma \ge \gamma_1$).** The problem statement explicitly distinguishes staying on the original energy-minimum branch ($\gamma < \gamma_1$) from returning after plastic rearrangements. We quantify the sharp rise in 2D reversible-hysteron fraction upon annealing (to $\sim 90\%$ at $T_p \le 0.08$) and explain it analytically via the exact 4-regime quartic-fold theorem (Proposition 1).

---

## Derivation

### 1. Exact Analytical Propositions

#### Proposition 1 (Quartic-Fold 4-Regime Stability Window Theorem)
Consider a localized soft mode with coordinate $q$, bare stiffness $\omega^2 > 0$, stabilizing quartic anharmonicity $\chi > 0$, cubic asymmetry $\tau \in \mathbb{R}$, and linear shear coupling $\kappa > 0$ under applied shear strain $\gamma \ge 0$:
$$U(q; \gamma) = \frac{1}{2}\omega^2 q^2 - \frac{\tau}{6} q^3 + \frac{\chi}{24} q^4 - \kappa \gamma q.$$
Assuming without loss of generality $\tau > 0$ (replacing $q \to -q$ if $\tau < 0$) and introducing the dimensionless coordinate $u = \frac{\sqrt{\chi}}{\omega} q$, dimensionless load $g = \frac{\sqrt{\chi}}{\omega^3}\kappa\gamma$, and dimensionless anharmonicity ratio
$$a \equiv \frac{|\tau|}{\sqrt{\chi}\,\omega} \ge 0,$$
the energy takes the exact one-parameter normal form $U(q;\gamma) = \frac{\omega^4}{\chi}\widetilde{U}(u; g)$ with
$$\widetilde{U}(u; g) = \frac{1}{2}u^2 - \frac{a}{6}u^3 + \frac{1}{24}u^4 - g u, \qquad \widetilde{U}'(u; g) = u - \frac{a}{2}u^2 + \frac{1}{6}u^3 - g, \qquad \widetilde{U}''(u; g) = 1 - a u + \frac{1}{2}u^2.$$
The inflection points $\widetilde{U}''(u_c^\pm) = 0$ are real if and only if $a \ge \sqrt{2}$, where $u_c^\pm = a \mp \sqrt{a^2 - 2}$, giving exact loading instability ($g_+$) and unloading snap-back ($g_-$) thresholds:
$$g_\pm(a) = \widetilde{U}'(u_c^\pm; 0) = \frac{(u_c^\pm)^2}{6}\bigl(3a - 2u_c^\pm\bigr).$$
At $\gamma = 0$ ($g = 0$), stationary points satisfy $u(u^2 - 3au + 6) = 0$, so a secondary minimum $u_{\min} = \frac{1}{2}(3a + \sqrt{9a^2 - 24})$ exists at $\gamma = 0$ if and only if $a > \sqrt{8/3}$, with exact energy asymmetry relative to the initial state $u = 0$:
$$\Delta\widetilde{E}_{\mathrm{asym}}(a) \equiv \widetilde{U}(0; 0) - \widetilde{U}(u_{\min}; 0) = -\frac{u_{\min}^2}{24}\bigl(u_{\min}^2 - 4a u_{\min} + 12\bigr).$$
This partitions the parameter half-line $a \ge 0$ into **four exact regimes**:
1. **$0 \le a < \sqrt{2}$ (strictly convex):** $\widetilde{U}''(u) > 0$ everywhere; no saddle-node instability occurs along $q$.
2. **$\sqrt{2} \le a < \sqrt{8/3} \approx 1.632993$ (monostable reversible hysteron):** $u = 0$ is the unique global minimum at $\gamma = 0$ (zero Boltzmann energy-asymmetry penalty as $T_p \to 0$). Loading triggers a discontinuous plastic jump at $g_+(a) \in \bigl(\frac{4\sqrt{6}}{27}, \frac{\sqrt{2}}{3}\bigr] \approx (0.362887, 0.471405]$, and unloading to $\gamma = 0$ deterministically snaps back to $u = 0$ at $g_-(a) > 0$. Thus every defect in this window is a **guaranteed reversible hysteron** whose cycle $0 \to \gamma_1^+ \to 0$ returns to $\mathbf{R}_0$ despite undergoing a genuine plastic event at $\gamma_1$.
3. **$\sqrt{8/3} \le a \le \sqrt{3} \approx 1.732051$ (bistable ground-state irreversible defect):** A secondary local minimum exists at $\gamma = 0$ ($g_-(a) \le 0$), so $0 \to \gamma_1^+ \to 0$ traps the system in the new minimum; yet $\widetilde{U}(u_{\min}; 0) \ge \widetilde{U}(0; 0)$, so the initial state $u = 0$ remains the ground state ($\Delta\widetilde{E}_{\mathrm{asym}} \le 0$). At $a = \sqrt{3}$, $g_+(\sqrt{3}) = 1/3$ and $\Delta\widetilde{E}_{\mathrm{asym}}(\sqrt{3}) = 0$.
4. **$a > \sqrt{3}$ (metastable high-energy defect):** The initial state $u = 0$ is strictly metastable with respect to $u_{\min}$ ($\Delta E_{\mathrm{asym}} > 0$). For $a \gg 1$, $u_c^+ \simeq 1/a$, recovering the cubic-fold threshold $g_+(a) \simeq \frac{1}{2a} \implies \gamma_1 \simeq \frac{\omega^4}{2|\tau|\kappa}$, while $u_{\min} \simeq 3a$ gives the exact asymptotic Boltzmann energy penalty
$$\Delta E_{\mathrm{asym}} = \frac{\omega^4}{\chi}\Delta\widetilde{E}_{\mathrm{asym}}(a) \simeq \frac{9}{8}\frac{\tau^4}{\chi^3} \qquad (a \gg 1).$$

*Physical consequence for ultrastable glasses:* Equilibrium sampling at low parent temperature $T_p$ exponentially suppresses Regime-4 metastable defects by $\exp(-\Delta E_{\mathrm{asym}}/T_p)$, leaving Regime-2 monostable hysterons ($\sqrt{2} \le a < \sqrt{8/3}$) and Regime-3 nearly degenerate defects as the surviving localized instabilities. This simultaneously explains: (i) why the reversible-hysteron fraction surges from $\sim 50\%$ in liquid quenches to $\sim 90\%$ in ultrastable 2D glasses, and (ii) why small-strain instabilities remain energetically compatible with arbitrarily deep annealing whenever the nonphononic density of soft modes $D_{\mathrm{QLM}}(\omega) = A_g(T_p)\omega^4$ retains a positive prefactor $A_g(T_p) > 0$. As theoretical benchmarks (not yet resolved by our finite-size atomistic data), integrating $D_{\mathrm{QLM}}(\omega) = A_g \omega^4$ over $\gamma_1(\omega) \propto \omega^{4-\eta}$ (for effective scaling $|\tau| \propto \omega^\eta$) yields $h(\gamma) \propto A_g \gamma^{5/(4-\eta)}$, i.e., $\theta = \frac{1+\eta}{4-\eta}$: $\eta = 0$ ($\omega$-independent $|\tau|$) gives $\theta = 1/4$ ($\beta = 4/5$), whereas $\eta = 1$ (fixed-$a$ window $|\tau| \propto \omega$, matching the mean-field cubic-mode scaling $|b_3| \sim \sqrt{b_2}$ of Suda, Lerner, and Bouchbinder, `arXiv:2610.09619`) gives $\theta = 2/3$ ($\beta = 3/5$).

#### Proposition 2 (Sign-Safe Cauchy-Interlacing Local-Instability Upper Bound)
Let $\mathcal{H}(\gamma) \in \mathbb{R}^{dN \times dN}$ be any real symmetric matrix with translational invariance $\mathcal{H}(\gamma)\mathbf{t}_\alpha = \mathbf{0}$ for $\alpha = 1, \dots, d$, where $\mathcal{T} = \mathrm{span}\{\mathbf{t}_1, \dots, \mathbf{t}_d\}$ is the $d$-dimensional uniform-translation subspace ($(\mathbf{t}_\alpha)_{i\beta} = N^{-1/2}\delta_{\alpha\beta}$), and let $\lambda_{\min}^\perp(\mathcal{H}(\gamma))$ denote the smallest eigenvalue of $\mathcal{H}(\gamma)$ restricted to $\mathcal{T}^\perp$. For any particle subset $S \subset \{1, \dots, N\}$, let $\mathcal{H}_{SS}(\gamma) \in \mathbb{R}^{d|S|\times d|S|}$ be the principal submatrix on $S$ (the frozen-exterior Hessian). Then:

1. **(Zero-subset-COM test modes, $2 \le |S| \le N$):** For any unit vector $\mathbf{u}_S \in \mathbb{R}^{d|S|}$ with zero subset center-of-mass ($\sum_{i \in S} \mathbf{u}_{S,i} = \mathbf{0}$), its zero-padded extension $\mathbf{u} \in \mathbb{R}^{dN}$ is automatically a unit vector in $\mathcal{T}^\perp$, giving the exact variational bound (valid for any sign of the Rayleigh quotient)
$$\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S, \qquad\text{hence}\qquad \lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \lambda_{\min}^{\perp S}(\mathcal{H}_{SS}(\gamma)).$$

2. **(General local test modes, $1 \le |S| < N$, sign-safe bound):** For any unit vector $\mathbf{u}_S \in \mathbb{R}^{d|S|}$ (not necessarily zero-COM on $S$, e.g., a single-particle cage buckling mode with $|S| = 1$), let $\mathbf{u} \in \mathbb{R}^{dN}$ be its zero-padded extension and $\mathbf{w} = P_{\mathcal{T}^\perp}\mathbf{u}$ its orthogonal projection onto $\mathcal{T}^\perp$. By Cauchy-Schwarz,
$$0 \le \|P_{\mathcal{T}}\mathbf{u}\|^2 = \frac{1}{N}\sum_{\alpha=1}^d \Bigl(\sum_{i\in S} u_{S,i\alpha}\Bigr)^2 \le \frac{|S|}{N}\sum_{\alpha=1}^d \sum_{i\in S} u_{S,i\alpha}^2 = \frac{|S|}{N} < 1,$$
so
$$0 < 1 - \frac{|S|}{N} \le \|\mathbf{w}\|^2 = 1 - \|P_{\mathcal{T}}\mathbf{u}\|^2 \le 1,$$
which guarantees $\mathbf{w} \neq \mathbf{0}$. Because $\mathcal{H} = \mathcal{H}^\top$ and $\mathcal{H}\mathbf{t}_\alpha = \mathbf{0}$, we have $\mathbf{w}^\top \mathcal{H}\mathbf{w} = \mathbf{u}^\top \mathcal{H}\mathbf{u} = \mathbf{u}_S^\top \mathcal{H}_{SS}\mathbf{u}_S \equiv q(\mathbf{u}_S)$, and Rayleigh-Ritz on $\mathcal{T}^\perp$ gives
$$\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \frac{q(\mathbf{u}_S)}{\|\mathbf{w}\|^2}.$$
Because $\|\mathbf{w}\|^2 \in [1 - |S|/N,\, 1]$, bounding $q(\mathbf{u}_S)/\|\mathbf{w}\|^2$ from above depends on the **sign** of $q(\mathbf{u}_S)$:
- if $q(\mathbf{u}_S) \ge 0$, dividing by the lower bound $\|\mathbf{w}\|^2 \ge 1 - |S|/N$ gives $q(\mathbf{u}_S)/\|\mathbf{w}\|^2 \le q(\mathbf{u}_S)/(1 - |S|/N)$;
- if $q(\mathbf{u}_S) < 0$, dividing by the upper bound $\|\mathbf{w}\|^2 \le 1$ gives $q(\mathbf{u}_S)/\|\mathbf{w}\|^2 \le q(\mathbf{u}_S)$ (whereas dividing a negative number by $1 - |S|/N < 1$ would strictly *decrease* the right-hand side and invalidate the upper bound).

Combining both signs yields the exact, universally valid inequality
$$\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \max\!\left(\mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S,\; \frac{\mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S}{1 - |S|/N}\right) = \begin{cases} \dfrac{\mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S}{1 - |S|/N}, & \mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S \ge 0, \\[8pt] \mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S, & \mathbf{u}_S^\top \mathcal{H}_{SS}(\gamma)\mathbf{u}_S < 0, \end{cases}$$
and choosing $\mathbf{u}_S$ to be a unit eigenvector of $\mathcal{H}_{SS}(\gamma)$ for $\lambda_{\min}(\mathcal{H}_{SS}(\gamma))$ gives
$$\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \max\!\left(\lambda_{\min}(\mathcal{H}_{SS}(\gamma)),\; \frac{\lambda_{\min}(\mathcal{H}_{SS}(\gamma))}{1 - |S|/N}\right) = \begin{cases} \dfrac{\lambda_{\min}(\mathcal{H}_{SS}(\gamma))}{1 - |S|/N}, & \lambda_{\min}(\mathcal{H}_{SS}(\gamma)) \ge 0, \\[8pt] \lambda_{\min}(\mathcal{H}_{SS}(\gamma)), & \lambda_{\min}(\mathcal{H}_{SS}(\gamma)) < 0. \end{cases}$$
Both branches are **sharp**: for $d=1, N=4, |S|=2$, $H = -(I_4 - J_4/4)$ ($J_4 = \mathbf{1}\mathbf{1}^\top$) has $\lambda_{\min}^\perp(H) = -1$ and $\lambda_{\min}(H_{SS}) = -1 < 0$, achieving equality $-1 \le -1$ (whereas the uncorrected factor $(1-|S|/N)^{-1}$ would falsely give $-2$); for $H = +(I_4 - J_4/4)$, $\lambda_{\min}^\perp(H) = +1$ and $\lambda_{\min}(H_{SS}) = +1/2 > 0$, achieving equality $+1 \le (1/2)/(1 - 2/4) = +1$.

*Stability corollary:* In particular, if any localized defect patch $S$ ($1 \le |S| < N$) loses frozen-exterior stability ($\lambda_{\min}(\mathcal{H}_{SS}(\gamma)) \le 0$) at some $\gamma \le \gamma_0$, the negative/zero branch immediately implies $\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \lambda_{\min}(\mathcal{H}_{SS}(\gamma)) \le 0$, so the global solid must have already undergone a mechanical instability at some $\gamma_1(N) \le \gamma_0$ regardless of the remainder of the $N$-particle system.

#### Proposition 3 (Two-Population Intensive-Hazard Crossover Law)
Define the intensive cumulative hazard $h_N(\gamma; T_p) \equiv -\frac{1}{N}\ln S_N(\gamma; T_p)$ where $S_N(\gamma; T_p) \equiv \mathbb{P}(\gamma_1^+(N) > \gamma)$. Whenever instabilities arise from spatially localized defects with finite correlation length $\xi \ll L$, $h_N(\gamma; T_p) \to h(\gamma; T_p)$ becomes $N$-independent for $L \gg \xi$, and the mean first-event strain obeys the exact survival integral
$$\langle\gamma_1(N)\rangle = \int_0^\infty S_N(\gamma; T_p)\,\mathrm{d}\gamma = \int_0^\infty \exp\bigl[-N h(\gamma; T_p)\bigr]\,\mathrm{d}\gamma.$$
In annealed glasses approaching the brittle yielding transition (Ozawa et al., 2018), consider an additive two-population hazard consisting of a low-strain localized-defect tail $c_1(T_p)\gamma^{q_1}$ ($q_1 = 1 + \theta$) plus a steep bulk brittle-yielding cliff $c_2(T_p)\gamma^{q_2}$ ($q_2 > q_1$, empirically $q_2 \approx 4\text{–}5.6$):
$$h(\gamma; T_p) = c_1(T_p)\gamma^{q_1} + c_2(T_p)\gamma^{q_2}.$$
Equating the two terms defines the crossover strain $\gamma_\times(T_p) = \bigl(c_1(T_p)/c_2(T_p)\bigr)^{1/(q_2 - q_1)}$ and the **crossover system size** $N^*(T_p)$ by $N^*(T_p)\,c_1(T_p)\,\gamma_\times(T_p)^{q_1} = 1$:
$$N^*(T_p) \equiv \frac{1}{c_1(T_p)\gamma_\times(T_p)^{q_1}} = c_1(T_p)^{-\frac{q_2}{q_2 - q_1}} \, c_2(T_p)^{\frac{q_1}{q_2 - q_1}} = c_1(T_p)^{-\frac{q_2}{q_2 - 1 - \theta}} \, c_2(T_p)^{\frac{1+\theta}{q_2 - 1 - \theta}}.$$
For $N \ll N^*(T_p)$, the integral is cut off by the steep bulk cliff, producing a shallow pre-asymptotic effective slope $\beta_{\mathrm{eff}} \to 1/q_2 \approx 0.18\text{–}0.25$ that mimics a gap or protocol-dependent exponent; only for $N \gg N^*(T_p)$ does the mean enter the asymptotic regime $\langle\gamma_1(N)\rangle \simeq \Gamma\!\bigl(1+\frac{1}{q_1}\bigr)(c_1 N)^{-1/q_1}$ with $\beta_{\mathrm{eff}} \to 1/q_1 = 1/(1+\theta)$. Crucially, however, $h_N(\gamma; T_p)$ directly probes the low-strain tail at **$N \ll N^*$** provided the total particle-sample product satisfies $N \cdot M \gg 1/h(\gamma; T_p)$.

*Temperature scaling caveat:* Notice that $N^*(T_p) \propto \exp(+E_{\mathrm{def}}/T_p)$ does **not** follow from Proposition 3, for two independent reasons:
1. Even if $c_2$, $q_1$, and $q_2$ were strictly independent of $T_p$ and $c_1(T_p) \propto \exp(-E_{\mathrm{def}}/T_p)$, the exact exponent on $c_1^{-1}$ is $\frac{q_2}{q_2 - q_1} > 1$ (approximately $1.31\text{–}1.41$ for $q_1 \approx 1.0\text{–}1.25$ and $q_2 \approx 4.1\text{–}5.1$), giving $N^* \propto \exp\!\bigl(+\frac{q_2}{q_2 - q_1}\frac{E_{\mathrm{def}}}{T_p}\bigr)$—reducing to $\exp(+E_{\mathrm{def}}/T_p)$ only in the rigid-wall limit $q_2 \to \infty$.
2. In atomistic glasses, the bulk-cliff parameters $(c_2(T_p), q_2(T_p))$ and effective low-strain exponent $q_1(T_p)$ also vary substantially with $T_p$ (between $T_p = 0.08$ and $0.06$ in 2D, the fitted $c_2$ changes by $7.33\times$ in the free fit and $5.20\times$ at fixed $q_1 = 5/4$ while $q_2$ steepens from $4.13 \to 5.09$, and even at fixed $(q_1, q_2) = (1.25, 4.5)$ $c_2$ varies by $0.75\times$; Table D). Hence $N^*(T_p)$ must be evaluated directly from the exact two-population formula above rather than extrapolated by a single-exponential $\exp(+E_{\mathrm{def}}/T_p)$ law.

---

### 2. Atomistic Glass Models, Swap Equilibration, AQS Protocol, and Archive Provenance

We analyze the canonical continuously polydisperse non-additive soft-sphere glass model of Ninarello, Berthier, and Coslovich (*Phys. Rev. X* 7, 021039, 2017, `arXiv:1704.08864`) and Berthier et al. (*Nat. Commun.* 10, 1508, 2019, `arXiv:1805.09035`) in both $d = 2$ and $d = 3$:
- Number density $\rho = N/L^d = 1.0$; deterministic quantile diameters drawn from $P(\sigma) \propto \sigma^{-3}$ on $[\sigma_{\min}, \sigma_{\max}] = [0.725,\, 0.725/0.45]$ ($\langle\sigma\rangle = 1.0$, polydispersity $\Delta = 22.9\%$), eliminating $O(N^{-1/2})$ composition variance.
- Non-additive pair diameter $\sigma_{ij} = \frac{1}{2}(\sigma_i + \sigma_j)(1 - 0.2|\sigma_i - \sigma_j|)$ suppressing crystallization.
- $C^2$-smooth repulsive inverse-power-law potential for $x = r_{ij}/\sigma_{ij} < x_c = 1.25$:
  $$v(x) = x^{-12} + c_0 + c_2 x^2 + c_4 x^4, \quad c_0 = -28 x_c^{-12}, \quad c_2 = 48 x_c^{-14}, \quad c_4 = -21 x_c^{-16},$$
  under Lees-Edwards periodic simple shear $\gamma$ ($x_i \to x_i + \gamma y_i$). Reference thermal scales from the literature are $T_{\mathrm{onset}} \approx 0.25$, $T_{\mathrm{MCT}} = 0.123$, $T_g \in [0.0738, 0.0907]$ (reference $0.082$) in 2D, and $T_{\mathrm{MCT}} = 0.104$, $T_g \approx 0.072$ in 3D.
- Equilibrium parent configurations are prepared by Swap Monte Carlo (20% non-local diameter swaps, 80% single-particle translations) with gradual multi-stage cooling, quenched to mechanical equilibrium ($f_{\max} < 10^{-11}\text{--}10^{-13}$, $\lambda_{\min}^\perp(\mathcal{H}(0)) > 0$), and sheared quasistatically in $+\gamma$ and $-\gamma$ directions ($\gamma_1^\pm = \min(\gamma_1^+, \gamma_1^-)$) via adaptive branch continuation, trapezoidal work-balance residual $R_U = \Delta U - \frac{1}{2}L^d(\sigma_a + \sigma_b)\Delta\gamma$, non-affine displacement monitoring, and bisection to $\Delta\gamma \le 10^{-6}\text{--}5\times 10^{-6}$.
- **Archive provenance and verification separation:** The embedded compressed archive in `verify.py` stores all $10{,}710$ raw AQS measurements ($9{,}630$ 2D samples across 29 ensembles—26 at $N \ge 128$ plus 3 at $N = 64$—and $1{,}080$ 3D samples across 9 ensembles, pre-computed using this exact potential and protocol; note that 2D $T_p = 1.00, N = 4096$ was run in $+xy$ shear only) plus four full-precision `float64` $N=128$ inherent-structure configurations (`T100`, `T008`, `T006`, `T006_qlm`). In `verify.py`, Suites 1–3 execute live from scratch in pure NumPy/SciPy (exact analytical propositions, finite-difference checks of all 2D/3D derivatives, live fresh Swap MC $\to$ quench $\to$ AQS $\to$ unloading, and full live re-minimization/AQS/unloading/interlacing certification of the four `float64` $N=128$ configurations), while Suite 4 recomputes every statistical table and bound directly from the embedded 10,710-sample measurement archive.

---

### 3. Statistical Inference Framework

For each ensemble at fixed $(d, T_p)$ and threshold strain $\gamma$:
1. **Exact Likelihood-Ratio Test (LRT) of $N$-Homogeneity:** Under $H_0: h_N(\gamma) = h$ for all $N_j \ge 128$, the event counts $k_j = \sum_{m=1}^{M_j} \mathbf{1}\{\gamma_{1,m}(N_j) \le \gamma\}$ follow independent $\mathrm{Binomial}\bigl(M_j, 1 - e^{-N_j h}\bigr)$. Maximizing the exact joint log-likelihood yields $\hat{h}_{\mathrm{pool}}(\gamma)$, its exact profile-likelihood 95% CI $[h_{\mathrm{lo},95}, h_{\mathrm{hi},95}]$ (via $2[\ell(\hat{h}) - \ell(h)] \le \chi^2_{1,0.95} = 3.8415$), and the exact deviance $G = 2(\ell_{\mathrm{sat}} - \ell_0) \sim \chi^2_{J-1}$ with $p$-value $p_{\mathrm{LRT}}$. For bilateral shear $\gamma_1^\pm = \min(\gamma_1^+, \gamma_1^-)$, the LRT tests $N$-homogeneity of $h_N^\pm(\gamma) \equiv -\frac{1}{N}\ln\mathbb{P}(\gamma_1^\pm > \gamma)$ (which requires only independence across realizations, not between $+\gamma$ and $-\gamma$), and we report $h_{\mathrm{pool}}^\pm / 2$ for direct comparison with $h_{\mathrm{pool}}^+$. For sparse event counts (2D $T_p = 0.05, \gamma = 0.040$, $4$ unilateral events), we additionally check a $B = 10{,}000$ parametric bootstrap $p$-value.
2. **Model-Free Gap Bound and Right-Censored Weibull-Hazard MLE:** For any hard gap $g_0$ with $\mathbb{P}(\gamma_1 \le g_0) = 0$, the smallest verified event $g_{\min} = \min(\gamma_1)$ immediately provides a deterministic, model-free bound $g_0 < g_{\min}$. Pooling $N \ge 128$ samples right-censored at $\gamma_{\mathrm{cut}}$ under $S_N(\gamma) = \exp[-N c \max(0, \gamma - g_0)^q]$ ($q = 1 + \theta$) yields the MLE $(\hat{\theta}, \hat{c})$ with Fisher-information SE, the gap likelihood ratio $2\Delta\mathrm{LL} = 2(\ell_{\mathrm{gap}} - \ell_{g_0=0})$, and the profile-likelihood 95% upper bound $g_{0,95} < g_{\min}$. (Because $g_0 = 0$ lies on the boundary and the shifted Weibull support bound $g_0 < g_{\min}$ is non-regular for $1 < q < 2$, $2\Delta\mathrm{LL}$ does not follow a standard $\chi^2_1$ null distribution.)
3. **Conditional Macroscopic Survival Bound:** Conditional on $h_N(\gamma_0; T_p)$ remaining $N$-independent at large $N$, $S_N(\gamma_0) = e^{-N h(\gamma_0)} \le \exp[-N h_{\mathrm{lo},95}(\gamma_0)]$ yields a conservative 95%-confidence upper bound on event-free survival (with $N_{\mathrm{med}} = \ln(2)/\hat{h}$ and $N_{95\%} \le \ln(20)/h_{\mathrm{lo},95}$).

---

### 4. Quantitative 2D & 3D Results

#### Table A: Complete 2D ($9{,}630$ Realizations) and 3D ($1{,}080$ Realizations) Ensemble Summary

| Dim & $T_p$ | $N$ | $M$ | $f^+/f^-$ | $e_{\mathrm{IS}}$ | $G_0$ | $\langle\gamma_1^+\rangle \pm \mathrm{SE}$ | $\mathrm{med}(\gamma_1^+)$ | $\min(\gamma_1^+)$ | $\beta_{\mathrm{eff}}$ (prev $\to N$) | Hysteron % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2D $T_p=1.00$ | 64 | 1024 | 1019/1021 | 0.24345 | 3.77 | $0.03909 \pm 0.00098$ | 0.03211 | 0.00004 | — | 61.0% |
| 2D $T_p=1.00$ | 128 | 768 | 764/764 | 0.23831 | 4.34 | $0.02371 \pm 0.00067$ | 0.01954 | 0.00006 | $0.721 \pm 0.054$ | — |
| 2D $T_p=1.00$ | 256 | 640 | 640/640 | 0.23656 | 4.51 | $0.01482 \pm 0.00046$ | 0.01193 | 0.00003 | $0.678 \pm 0.060$ | **49.2%** |
| 2D $T_p=1.00$ | 512 | 512 | 512/512 | 0.23576 | 4.57 | $0.00954 \pm 0.00034$ | 0.00722 | 0.00006 | $0.636 \pm 0.068$ | — |
| 2D $T_p=1.00$ | 1024 | 320 | 320/320 | 0.23563 | 4.75 | $0.00561 \pm 0.00025$ | 0.00461 | 0.00006 | $0.767 \pm 0.083$ | — |
| 2D $T_p=1.00$ | 2048 | 192 | 192/192 | 0.23480 | — | $0.00358 \pm 0.00020$ | 0.00281 | 0.00007 | $0.649 \pm 0.105$ | — |
| 2D $T_p=1.00$ | 4096 | 128 | 128/0* | 0.23533 | — | $0.00220 \pm 0.00017$ | 0.00163 | 0.00007 | $0.702 \pm 0.138$ | — |
| 2D $T_p=0.20$ | 64 | 512 | 511/510 | 0.21175 | 4.44 | $0.05467 \pm 0.00161$ | 0.05000 | 0.00079 | — | — |
| 2D $T_p=0.20$ | 128 | 512 | 509/509 | 0.21157 | 4.38 | $0.03061 \pm 0.00107$ | 0.02508 | 0.00003 | $0.837 \pm 0.066$ | — |
| 2D $T_p=0.20$ | 256 | 320 | 320/320 | 0.21083 | 4.39 | $0.01857 \pm 0.00087$ | 0.01436 | 0.00003 | $0.721 \pm 0.084$ | **50.9%** |
| 2D $T_p=0.20$ | 512 | 240 | 240/240 | 0.21018 | 4.61 | $0.01088 \pm 0.00057$ | 0.00914 | 0.00002 | $0.771 \pm 0.101$ | — |
| 2D $T_p=0.20$ | 1024 | 160 | 160/160 | 0.21006 | — | $0.00621 \pm 0.00041$ | 0.00465 | 0.00004 | $0.810 \pm 0.122$ | — |
| 2D $T_p=0.12$ | 128 | 320 | 320/320 | 0.18619 | 5.60 | $0.05844 \pm 0.00163$ | 0.05885 | 0.00042 | — | — |
| 2D $T_p=0.12$ | 256 | 280 | 280/280 | 0.18684 | 5.33 | $0.03643 \pm 0.00138$ | 0.03427 | 0.00056 | $0.682 \pm 0.068$ | **81.1%** |
| 2D $T_p=0.12$ | 512 | 200 | 200/200 | 0.18658 | 5.44 | $0.02456 \pm 0.00115$ | 0.02287 | 0.00019 | $0.569 \pm 0.087$ | — |
| 2D $T_p=0.12$ | 1024 | 120 | 120/120 | 0.18612 | — | $0.01474 \pm 0.00095$ | 0.01266 | 0.00020 | $0.737 \pm 0.115$ | — |
| 2D $T_p=0.08$ | 64 | 512 | 506/508 | 0.16596 | 6.40 | $0.10395 \pm 0.00147$ | 0.10305 | 0.00262 | — | — |
| 2D $T_p=0.08$ | 128 | 512 | 512/512 | 0.16659 | 6.55 | $0.07737 \pm 0.00113$ | 0.08034 | 0.00093 | $0.426 \pm 0.029$ | — |
| 2D $T_p=0.08$ | 256 | 448 | 448/448 | 0.16627 | 6.51 | $0.06183 \pm 0.00102$ | 0.06242 | 0.00067 | $0.324 \pm 0.032$ | **92.2%** |
| 2D $T_p=0.08$ | 512 | 384 | 384/384 | 0.16608 | 6.53 | $0.04927 \pm 0.00102$ | 0.05347 | 0.00042 | $0.328 \pm 0.038$ | — |
| 2D $T_p=0.08$ | 1024 | 256 | 256/256 | 0.16633 | — | $0.03880 \pm 0.00108$ | 0.04114 | 0.00016 | $0.345 \pm 0.050$ | — |
| 2D $T_p=0.08$ | 2048 | 100 | 100/100 | 0.16621 | — | $0.02934 \pm 0.00154$ | 0.03104 | 0.00085 | **$0.403 \pm 0.086$** | — |
| 2D $T_p=0.06$ | 128 | 250 | 250/250 | 0.15464 | 7.18 | $0.08785 \pm 0.00130$ | 0.08837 | 0.00547 | — | — |
| 2D $T_p=0.06$ | 256 | 220 | 220/220 | 0.15461 | 7.05 | $0.07600 \pm 0.00107$ | 0.07709 | 0.01714 | $0.209 \pm 0.029$ | **89.1%** |
| 2D $T_p=0.06$ | 512 | 160 | 160/160 | 0.15407 | 7.04 | $0.06275 \pm 0.00114$ | 0.06417 | 0.01800 | $0.276 \pm 0.033$ | — |
| 2D $T_p=0.06$ | 1024 | 100 | 100/100 | 0.15434 | — | $0.05606 \pm 0.00145$ | 0.05782 | 0.01050 | $0.163 \pm 0.046$ | — |
| 2D $T_p=0.05$ | 128 | 180 | 180/180 | 0.14839 | 7.33 | $0.09259 \pm 0.00135$ | 0.09111 | 0.03488 | — | — |
| 2D $T_p=0.05$ | 256 | 160 | 160/160 | 0.14793 | 7.36 | $0.07846 \pm 0.00115$ | 0.07922 | 0.03081 | $0.239 \pm 0.030$ | **91.9%** |
| 2D $T_p=0.05$ | 512 | 100 | 100/100 | 0.14816 | 7.31 | $0.07080 \pm 0.00113$ | 0.07028 | 0.04071 | $0.148 \pm 0.031$ | — |
| 3D $T_p=0.50$ | 128 | 160 | 160/160 | 0.26161 | — | $0.02533 \pm 0.00158$ | 0.02046 | 0.00026 | — | — |
| 3D $T_p=0.50$ | 256 | 120 | 120/120 | 0.25760 | — | $0.01526 \pm 0.00113$ | 0.01177 | 0.00004 | $0.732 \pm 0.140$ | — |
| 3D $T_p=0.50$ | 512 | 80 | 80/80 | 0.25491 | — | $0.01045 \pm 0.00089$ | 0.00914 | 0.00008 | $0.546 \pm 0.163$ | — |
| 3D $T_p=0.20$ | 128 | 160 | 159/160 | 0.24998 | — | $0.02504 \pm 0.00162$ | 0.01894 | 0.00014 | — | — |
| 3D $T_p=0.20$ | 256 | 120 | 120/120 | 0.24782 | — | $0.01530 \pm 0.00138$ | 0.01162 | 0.00005 | $0.710 \pm 0.160$ | — |
| 3D $T_p=0.20$ | 512 | 80 | 80/80 | 0.24544 | — | $0.00997 \pm 0.00097$ | 0.00664 | 0.00042 | $0.618 \pm 0.192$ | — |
| 3D $T_p=0.08$ | 128 | 160 | 157/157 | 0.19938 | — | $0.05517 \pm 0.00277$ | 0.05083 | 0.00111 | — | — |
| 3D $T_p=0.08$ | 256 | 120 | 120/120 | 0.19982 | — | $0.03694 \pm 0.00264$ | 0.02867 | 0.00214 | $0.579 \pm 0.126$ | — |
| 3D $T_p=0.08$ | 512 | 80 | 80/80 | 0.20001 | — | $0.01912 \pm 0.00184$ | 0.01417 | 0.00055 | $0.950 \pm 0.173$ | — |

*\*Note: 2D $T_p = 1.00, N = 4096$ was run in $+xy$ shear only ($f^- = 0$) and is therefore excluded from all bilateral $[\pm]$ tests in Tables B and C. Only $19$ of $9{,}630$ 2D samples (all at $N \in \{64, 128\}$) and $4$ of $1{,}080$ 3D samples (all at $N = 128$) exceeded the $\gamma_{\max}$ right-censoring cutoff; $100\%$ of all $N \ge 256$ samples in both 2D and 3D exhibited a localized plastic event. Pre-event unloading checks archived in 2D returned to $\mathbf{R}_0$ on $2{,}068/2{,}068 = 100.0\%$ of $N=256$ samples across all six temperatures and $1{,}018/1{,}019 = 99.90\%$ at $N=64, T_p=1.00$.*

#### Table B: Complete 42-Row Audit of Pooled Intensive Cumulative Hazard $h_{\mathrm{pool}}(\gamma_0; T_p)$ ($N \ge 128$), $N$-Homogeneity LRT $p$-Values, and Conditional Survival Bounds

Every tested $(\text{dim}, T_p, \gamma_0)$ grid point from `verify.py` is listed below with zero omitted rows. Values with $p < 0.10$ are set in **bold**; $p < 0.05$ rejects strict $N$-homogeneity at the $5\%$ level.

| Dim & $T_p$ | $\gamma_0$ | $h_{\mathrm{pool}}^+ [95\%\ \mathrm{CI}]$ ($\times 10^{-4}$) | $p_{\mathrm{LRT}}^+$ | $h_{\mathrm{pool}}^\pm/2 [95\%\ \mathrm{CI}]$ ($\times 10^{-4}$) | $p_{\mathrm{LRT}}^\pm$ | $N_{\mathrm{med}}$ | $N_{95\%}$ | $\mathbb{P}_{\mathrm{hi}}(10^5)$ | $\mathbb{P}_{\mathrm{hi}}(10^6)$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2D $T_p=1.00$ | 0.001 | $1.26\,[1.10, 1.45]$ | **0.007** | $1.41\,[1.26, 1.58]$ | **0.005** | 5,490 | $\le 27{,}336$ | $\le 1.74\times 10^{-5}$ | $\le 2.55\times 10^{-48}$ |
| 2D $T_p=1.00$ | 0.002 | $2.65\,[2.39, 2.93]$ | **0.018** | $2.95\,[2.71, 3.20]$ | **0.019** | 2,616 | $\le 12{,}536$ | $\le 4.19\times 10^{-11}$ | $\le 1.65\times 10^{-104}$ |
| 2D $T_p=1.00$ | 0.004 | $5.70\,[5.26, 6.16]$ | **0.001** | $6.28\,[5.86, 6.71]$ | **0.037** | 1,217 | $\le 5{,}692$ | $\le 1.39\times 10^{-23}$ | $\le 2.71\times 10^{-229}$ |
| 2D $T_p=1.00$ | 0.008 | $14.79\,[13.86, 15.76]$ | **0.001** | $14.97\,[14.10, 15.88]$ | **0.013** | 469 | $\le 2{,}162$ | $\le 6.45\times 10^{-61}$ | $< 10^{-300}$ |
| 2D $T_p=0.20$ | 0.001 | $1.27\,[0.96, 1.64]$ | 0.961 | $1.27\,[1.04, 1.53]$ | 0.260 | 5,462 | $\le 31{,}295$ | $\le 6.96\times 10^{-5}$ | $\le 2.67\times 10^{-42}$ |
| 2D $T_p=0.20$ | 0.002 | $2.45\,[2.00, 2.96]$ | 0.948 | $2.27\,[1.95, 2.63]$ | 0.172 | 2,830 | $\le 14{,}996$ | $\le 2.11\times 10^{-9}$ | $\le 1.75\times 10^{-87}$ |
| 2D $T_p=0.20$ | 0.004 | $5.50\,[4.78, 6.30]$ | 0.588 | $5.43\,[4.88, 6.03]$ | **0.019** | 1,260 | $\le 6{,}267$ | $\le 1.74\times 10^{-21}$ | $\le 2.48\times 10^{-208}$ |
| 2D $T_p=0.20$ | 0.008 | $12.76\,[11.52, 14.08]$ | 0.391 | $13.31\,[12.23, 14.46]$ | 0.195 | 543 | $\le 2{,}600$ | $\le 8.94\times 10^{-51}$ | $< 10^{-300}$ |
| 2D $T_p=0.20$ | 0.015 | $28.87\,[26.55, 31.34]$ | 0.433 | $28.39\,[26.20, 30.72]$ | 0.105 | 240 | $\le 1{,}129$ | $\le 5.20\times 10^{-116}$ | $< 10^{-300}$ |
| 2D $T_p=0.12$ | 0.002 | $0.88\,[0.60, 1.24]$ | 0.315 | $1.06\,[0.83, 1.34]$ | **0.064** | 7,901 | $\le 50{,}306$ | $\le 2.59\times 10^{-3}$ | $\le 1.37\times 10^{-26}$ |
| 2D $T_p=0.12$ | 0.005 | $2.36\,[1.87, 2.94]$ | 0.615 | $2.91\,[2.49, 3.37]$ | 0.112 | 2,931 | $\le 16{,}031$ | $\le 7.66\times 10^{-9}$ | $\le 6.96\times 10^{-82}$ |
| 2D $T_p=0.12$ | 0.010 | $5.49\,[4.68, 6.40]$ | 0.702 | $5.92\,[5.26, 6.64]$ | 0.363 | 1,262 | $\le 6{,}397$ | $\le 4.60\times 10^{-21}$ | $\le 4.26\times 10^{-204}$ |
| 2D $T_p=0.12$ | 0.020 | $12.18\,[10.82, 13.66]$ | 0.373 | $12.07\,[10.93, 13.30]$ | 0.769 | 569 | $\le 2{,}768$ | $\le 1.00\times 10^{-47}$ | $< 10^{-300}$ |
| 2D $T_p=0.12$ | 0.030 | $20.53\,[18.52, 22.69]$ | **0.048** | $18.94\,[17.24, 20.77]$ | 0.907 | 338 | $\le 1{,}618$ | $\le 3.75\times 10^{-81}$ | $< 10^{-300}$ |
| 2D $T_p=0.12$ | 0.040 | $31.43\,[28.55, 34.54]$ | **0.024** | $28.75\,[26.17, 31.55]$ | 0.187 | 221 | $\le 1{,}049$ | $\le 1.01\times 10^{-124}$ | $< 10^{-300}$ |
| 2D $T_p=0.12$ | 0.055 | $54.67\,[49.76, 59.99]$ | **0.019** | $49.75\,[45.01, 54.95]$ | 0.448 | 127 | $\le 602$ | $\le 8.16\times 10^{-217}$ | $< 10^{-300}$ |
| 2D $T_p=0.08$ | 0.005 | $0.43\,[0.31, 0.59]$ | 0.286 | $0.43\,[0.33, 0.53]$ | 0.889 | 15,950 | $\le 97{,}381$ | $\le 4.61\times 10^{-2}$ | $\le 4.36\times 10^{-14}$ |
| 2D $T_p=0.08$ | 0.010 | $0.93\,[0.73, 1.15]$ | 0.378 | $0.89\,[0.75, 1.05]$ | 0.820 | 7,492 | $\le 40{,}968$ | $\le 6.67\times 10^{-4}$ | $\le 1.75\times 10^{-32}$ |
| 2D $T_p=0.08$ | 0.020 | $1.99\,[1.69, 2.32]$ | 0.524 | $1.88\,[1.66, 2.11]$ | 0.554 | 3,486 | $\le 17{,}723$ | $\le 4.56\times 10^{-8}$ | $\le 3.88\times 10^{-74}$ |
| 2D $T_p=0.08$ | 0.030 | $3.72\,[3.29, 4.19]$ | 0.546 | $3.46\,[3.14, 3.80]$ | 0.924 | 1,863 | $\le 9{,}109$ | $\le 5.21\times 10^{-15}$ | $\le 1.46\times 10^{-143}$ |
| 2D $T_p=0.08$ | 0.040 | $6.27\,[5.67, 6.92]$ | 0.989 | $5.94\,[5.46, 6.44]$ | 0.916 | 1,105 | $\le 5{,}281$ | $\le 2.32\times 10^{-25}$ | $\le 4.45\times 10^{-247}$ |
| 2D $T_p=0.08$ | 0.055 | $15.64\,[14.47, 16.88]$ | 0.920 | $14.50\,[13.50, 15.56]$ | 0.614 | 443 | $\le 2{,}071$ | $\le 1.51\times 10^{-63}$ | $< 10^{-300}$ |
| 2D $T_p=0.06$ | 0.015 | $0.15\,[0.05, 0.34]$ | 0.127 | $0.22\,[0.12, 0.38]$ | 0.490 | 46,967 | $\le 653{,}854$ | $\le 6.32\times 10^{-1}$ | $\le 1.02\times 10^{-2}$ |
| 2D $T_p=0.06$ | 0.020 | $0.22\,[0.09, 0.45]$ | 0.843 | $0.32\,[0.19, 0.49]$ | 0.666 | 31,267 | $\le 339{,}992$ | $\le 4.14\times 10^{-1}$ | $\le 1.49\times 10^{-4}$ |
| 2D $T_p=0.06$ | 0.030 | $0.64\,[0.38, 0.99]$ | 0.995 | $0.69\,[0.49, 0.94]$ | 0.977 | 10,911 | $\le 79{,}022$ | $\le 2.26\times 10^{-2}$ | $\le 3.43\times 10^{-17}$ |
| 2D $T_p=0.06$ | 0.040 | $1.26\,[0.87, 1.73]$ | 0.880 | $1.20\,[0.92, 1.53]$ | 0.975 | 5,519 | $\le 34{,}252$ | $\le 1.59\times 10^{-4}$ | $\le 1.04\times 10^{-38}$ |
| 2D $T_p=0.06$ | 0.055 | $4.89\,[4.05, 5.85]$ | 0.670 | $4.61\,[3.99, 5.31]$ | 0.327 | 1,416 | $\le 7{,}389$ | $\le 2.47\times 10^{-18}$ | $\le 8.56\times 10^{-177}$ |
| 2D $T_p=0.05$ | 0.030 | $0.00\,[0.00, 0.26]$ | 1.000 | $0.09\,[0.01, 0.27]$ | 0.355 | $\infty$ | $\infty$ | $\le 1.00$ | $\le 1.00$ |
| 2D $T_p=0.05$ | 0.040 | $0.35\,[0.11, 0.81]$ | **0.084** | $0.48\,[0.25, 0.83]$ | 0.178 | 19,885 | $\le 276{,}828$ | $\le 3.39\times 10^{-1}$ | $\le 2.00\times 10^{-5}$ |
| 2D $T_p=0.05$ | 0.055 | $1.51\,[0.90, 2.35]$ | 0.311 | $1.95\,[1.42, 2.60]$ | 0.352 | 4,581 | $\le 33{,}178$ | $\le 1.20\times 10^{-4}$ | $\le 6.12\times 10^{-40}$ |
| 3D $T_p=0.50$ | 0.002 | $3.66\,[2.53, 5.08]$ | 0.169 | $3.10\,[2.33, 4.03]$ | 0.457 | 1,894 | $\le 11{,}827$ | $\le 9.99\times 10^{-12}$ | $\le 9.88\times 10^{-111}$ |
| 3D $T_p=0.50$ | 0.005 | $9.30\,[7.33, 11.59]$ | 0.438 | $9.46\,[7.90, 11.22]$ | 0.763 | 746 | $\le 4{,}087$ | $\le 1.48\times 10^{-32}$ | $\le 5.03\times 10^{-319}$ |
| 3D $T_p=0.50$ | 0.010 | $21.06\,[17.74, 24.79]$ | 0.140 | $22.12\,[19.15, 25.44]$ | 0.534 | 329 | $\le 1{,}689$ | $\le 9.33\times 10^{-78}$ | $< 10^{-300}$ |
| 3D $T_p=0.50$ | 0.015 | $32.59\,[28.01, 37.70]$ | 0.118 | $35.97\,[31.25, 41.29]$ | 0.340 | 213 | $\le 1{,}070$ | $\le 2.33\times 10^{-122}$ | $< 10^{-300}$ |
| 3D $T_p=0.20$ | 0.002 | $4.28\,[3.04, 5.81]$ | **0.043** | $4.11\,[3.20, 5.18]$ | **0.036** | 1,621 | $\le 9{,}848$ | $\le 6.16\times 10^{-14}$ | $\le 7.82\times 10^{-133}$ |
| 3D $T_p=0.20$ | 0.005 | $10.32\,[8.22, 12.75]$ | 0.687 | $10.47\,[8.81, 12.33]$ | 0.259 | 672 | $\le 3{,}643$ | $\le 1.94\times 10^{-36}$ | $< 10^{-300}$ |
| 3D $T_p=0.20$ | 0.010 | $21.83\,[18.41, 25.66]$ | 0.358 | $23.75\,[20.60, 27.27]$ | 0.170 | 318 | $\le 1{,}627$ | $\le 1.12\times 10^{-80}$ | $< 10^{-300}$ |
| 3D $T_p=0.20$ | 0.015 | $32.84\,[28.23, 37.97]$ | **0.091** | $36.30\,[31.59, 41.59]$ | **0.003** | 211 | $\le 1{,}061$ | $\le 2.61\times 10^{-123}$ | $< 10^{-300}$ |
| 3D $T_p=0.08$ | 0.005 | $2.74\,[1.79, 3.99]$ | 0.354 | $2.89\,[2.15, 3.79]$ | 0.120 | 2,528 | $\le 16{,}775$ | $\le 1.75\times 10^{-8}$ | $\le 2.76\times 10^{-78}$ |
| 3D $T_p=0.08$ | 0.010 | $7.58\,[5.83, 9.65]$ | 0.225 | $6.88\,[5.61, 8.33]$ | 0.508 | 915 | $\le 5{,}141$ | $\le 4.91\times 10^{-26}$ | $\le 8.09\times 10^{-254}$ |
| 3D $T_p=0.08$ | 0.020 | $17.35\,[14.40, 20.69]$ | 0.383 | $16.23\,[13.90, 18.83]$ | 0.419 | 399 | $\le 2{,}080$ | $\le 2.89\times 10^{-63}$ | $< 10^{-300}$ |
| 3D $T_p=0.08$ | 0.030 | $28.64\,[24.41, 33.37]$ | 0.434 | $27.14\,[23.52, 31.19]$ | 0.507 | 242 | $\le 1{,}227$ | $\le 9.70\times 10^{-107}$ | $< 10^{-300}$ |

*Diagnostic notes on Table B:*
- Among the 34 rows at $T_p \le 0.20$, 4 unilateral tests ($2\text{D } T_p=0.12$ at $\gamma_0 = 0.030, 0.040, 0.055$ and $3\text{D } T_p=0.20$ at $\gamma_0 = 0.002$) and 3 bilateral tests ($2\text{D } T_p=0.20$ at $\gamma_0 = 0.004$; $3\text{D } T_p=0.20$ at $\gamma_0 = 0.002, 0.015$) have $p < 0.05$, and 3 additional entries lie in $[0.05, 0.10)$ ($2\text{D } T_p=0.05$ $+$ at $\gamma_0=0.040$, $p=0.084$; $3\text{D } T_p=0.20$ $+$ at $\gamma_0=0.015$, $p=0.091$; $2\text{D } T_p=0.12$ $\pm$ at $\gamma_0=0.002$, $p=0.064$).
- At **2D $T_p = 1.00$** and **3D $T_p = 0.20$** (both high-temperature liquid quenches with $T_p > T_{\mathrm{MCT}}$ and finite-$N$ drift in $e_{\mathrm{IS}}$), $h_N(\gamma)$ softens monotonically with $N$ (e.g., 2D $T_p = 1.00, \gamma_0 = 0.004$: $h_N^+ = 7.1, 6.9, 6.6, 5.5, 4.9, 4.2\times 10^{-4}$ across $N = 128\text{--}4096$; 3D $T_p = 0.20, \gamma_0 = 0.015$: $h_N^\pm/2 = 47.0, 31.4, 27.1\times 10^{-4}$ across $N = 128\text{--}512$). Consequently, the rightmost conditional survival columns should **not** be extrapolated from pooled $h_{\mathrm{lo},95}$ in those liquid-quench ensembles.
- At **2D $T_p = 0.12 \approx T_{\mathrm{MCT}}$**, the unilateral rejections at $\gamma_0 = 0.030, 0.040, 0.055$ ($p^+ = 0.048, 0.024, 0.019$) are caused by $N=128$ having a *lower* hazard than $N \ge 256$ (at $\gamma_0 = 0.040$: $23.8$ vs. $34.1, 34.6, 33.2\times 10^{-4}$; $p^+(N \ge 256) = 0.970$, $p^-(N \ge 128) = 0.977$; at $\gamma_0 = 0.055$: $44.5$ vs. $60.8, 60.6, \infty\times 10^{-4}$; $p^+(N \ge 256) = 0.790$, $p^-(N \ge 128) = 0.647$).
- At **2D $T_p = 0.08$, 2D $T_p = 0.06$, and 3D $T_p = 0.08$** (all strictly below $T_{\mathrm{MCT}}$ with flat $e_{\mathrm{IS}}$ across $N$), every unilateral and bilateral LRT passes ($p \in [0.120, 0.995]$). At sparse **2D $T_p = 0.05$**, $\gamma_0 = 0.040$ has only $4$ unilateral events ($1/180, 3/160, 0/100$; $p_{\chi^2}^+ = 0.084$, parametric bootstrap $p = 0.081$; bilateral $11$ events, $p^\pm = 0.178$).

#### Table C: Complete 2D & 3D Right-Censored Weibull-Hazard MLEs and Hard-Gap Bounds (Demonstrating Non-Determination of $\theta$)

| Dim & $T_p$ | $\gamma_{\mathrm{cut}}$ | $K^+$ | $\hat{\theta}^+ \pm \mathrm{SE}$ | $g_{\min}^+$ | $g_{0,95}^+$ ($2\Delta\mathrm{LL}^+$) | $K^\pm$ | $\hat{\theta}^\pm \pm \mathrm{SE}$ | $g_{\min}^\pm$ | $g_{0,95}^\pm$ ($2\Delta\mathrm{LL}^\pm$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2D $T_p=1.00$ | 0.010 | 1379 | $0.239 \pm 0.027$ | 0.00003 | $<0.00003$ (3.40) | 1688 | $0.170 \pm 0.023$ | 0.00002 | $<0.00002$ (5.38) |
| 2D $T_p=1.00$ | 0.015 | 1717 | $0.252 \pm 0.023$ | 0.00003 | $<0.00003$ (2.78) | 1988 | $0.188 \pm 0.020$ | 0.00002 | $<0.00002$ (4.28) |
| 2D $T_p=0.20$ | 0.005 | 259 | $0.097 \pm 0.065$ | 0.00002 | $<0.00002$ (0.93) | 435 | $0.124 \pm 0.050$ | 0.00002 | $<0.00002$ (1.70) |
| 2D $T_p=0.20$ | 0.015 | 669 | $0.198 \pm 0.040$ | 0.00002 | $<0.00002$ (0.00) | 906 | $0.193 \pm 0.032$ | 0.00002 | $<0.00002$ (0.27) |
| 2D $T_p=0.12$ | 0.025 | 366 | $0.210 \pm 0.058$ | 0.00019 | $<0.00019$ (1.58) | 533 | **$0.052 \pm 0.039$** | 0.00001 | $<0.00001$ (0.63) |
| 2D $T_p=0.08$ | 0.015 | 107 | **$0.011 \pm 0.096$** | 0.00016 | $<0.00016$ (3.71) | 200 | **$0.035 \pm 0.071$** | 0.00011 | $<0.00011$ (3.68) |
| 2D $T_p=0.08$ | 0.025 | 209 | $0.183 \pm 0.080$ | 0.00016 | $<0.00016$ (0.48) | 347 | $0.131 \pm 0.058$ | 0.00011 | $<0.00011$ (1.22) |
| 2D $T_p=0.08$ | 0.035 | 336 | **$0.342 \pm 0.070$** | 0.00016 | $<0.00016$ (0.00) | 532 | $0.286 \pm 0.052$ | 0.00011 | $<0.00011$ (0.00) |
| 2D $T_p=0.06$ | 0.035 | 23 | **$0.996 \pm 0.413$** | 0.00547 | $<0.00546$ (0.76) | 48 | $0.457 \pm 0.208$ | 0.00019 | $<0.00018$ (0.00) |
| 2D $T_p=0.06$ | 0.045 | 47 | **$1.422 \pm 0.349$** | 0.00547 | $<0.00530$ (0.00) | 84 | $0.779 \pm 0.190$ | 0.00019 | $<0.00017$ (0.00) |
| 2D $T_p=0.05$ | 0.055 | 17 | **$4.585 \pm 1.348$** | 0.03081 | $<0.03078$ (0.00) | 42 | **$4.516 \pm 0.842$** | 0.02050 | $<0.01593$ (0.00) |
| 3D $T_p=0.50$ | 0.015 | 191 | $0.119 \pm 0.073$ | 0.00004 | $<0.00004$ (0.46) | 278 | $0.167 \pm 0.059$ | 0.00002 | $<0.00002$ (0.00) |
| 3D $T_p=0.20$ | 0.015 | 192 | **$0.029 \pm 0.067$** | 0.00005 | $<0.00005$ (2.11) | 283 | $0.100 \pm 0.055$ | 0.00002 | $<0.00002$ (0.77) |
| 3D $T_p=0.08$ | 0.015 | 91 | $0.325 \pm 0.132$ | 0.00055 | $<0.00055$ (2.80) | 144 | $0.261 \pm 0.096$ | 0.00030 | $<0.00030$ (2.78) |
| 3D $T_p=0.08$ | 0.025 | 140 | $0.225 \pm 0.095$ | 0.00055 | $<0.00055$ (4.02) | 215 | $0.265 \pm 0.075$ | 0.00030 | $<0.00030$ (2.54) |

*Why $\theta$ is not determined by these data:*
1. **Severe cutoff sensitivity in annealed glasses:** At 2D $T_p = 0.08$, $\hat{\theta}^+$ rises monotonically from $0.011 \pm 0.096$ ($\gamma_{\mathrm{cut}} = 0.015$) to $0.183 \pm 0.080$ ($0.025$) and $0.342 \pm 0.070$ ($0.035$) as the steep bulk yielding cliff intrudes; at 2D $T_p = 0.06$ and $0.05$, the single-Weibull tail is heavily contaminated by the bulk cliff ($\hat{\theta}^+ = 1.00\text{--}1.42$ at $T_p=0.06$ and $4.59 \pm 1.35$ at $T_p=0.05$).
2. **Disagreement across shear directions and temperatures:** At 2D $T_p = 0.12$ ($\gamma_{\mathrm{cut}} = 0.025$), unilateral $+$ gives $0.210 \pm 0.058$ while bilateral $\pm$ gives $0.052 \pm 0.039$; at 3D $T_p = 0.20$, unilateral $+$ gives $0.029 \pm 0.067$.
3. **Pooling bias where $h_N$ drifts:** At 2D $T_p = 1.00$ ($\gamma_{\mathrm{cut}} = 0.015$), pooling $N = 128\text{--}4096$ yields $\hat{\theta}^+ = 0.252 \pm 0.023$, whereas individual-$N$ fits yield $0.198, 0.167, 0.180, 0.170, 0.293, 0.175$ (5 of 6 sizes in $0.17\text{--}0.20$): downward drift of $h_N$ with $N$ artificially steepens the pooled small-$\gamma$ slope.
4. **Two-population fits disfavor $q_1 = 5/4$ at 2D $T_p = 0.08$:** Once the bulk cliff $c_2 \gamma^{q_2}$ is modeled explicitly (Table D), the 2D $T_p = 0.08$ free fit gives $q_1 = 0.982 \pm 0.079$ ($+$) and $1.033 \pm 0.061$ ($\pm$), disfavoring $q_1 = 5/4$ ($\theta = 1/4$) by $2\Delta\mathrm{LL} = 10.29$ and $11.82$ (and disfavoring $q_1 = 5/3$, $\theta = 2/3$, by $2\Delta\mathrm{LL} = 58.58$ and $90.21$).

#### Table D: Two-Population Intensive-Hazard Fits (Proposition 3) and Exact $N^*$ Decomposition (2D)

| $T_p$ & Mode | Fit | $c_1$ | $q_1 \pm \mathrm{SE}$ ($\hat{\theta} = q_1-1$) | $c_2$ | $q_2 \pm \mathrm{SE}$ | $\gamma_\times$ | $N^*$ | $-\frac{q_2}{q_2-q_1},\, +\frac{q_1}{q_2-q_1}$ | $2\Delta\mathrm{LL}(q_1=\tfrac{5}{4})$ | $2\Delta\mathrm{LL}(q_1=\tfrac{5}{3})$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.12\,[+]$ | free | $1.153\times 10^{-1}$ | $1.172 \pm 0.068$ ($+0.172$) | $7.384\times 10^{1}$ | $3.72 \pm 0.39$ | 0.0792 | 169 | $-1.460,\,+0.460$ | 1.39 | 64.22 |
| $0.12\,[\pm]$ | free | $1.203\times 10^{-1}$ | $1.012 \pm 0.046$ ($+0.012$) | $2.013\times 10^{2}$ | $3.76 \pm 0.39$ | 0.0672 | 128 | $-1.368,\,+0.368$ | **28.13** | 689.36 |
| $0.08\,[+]$ | free | $8.209\times 10^{-3}$ | **$0.982 \pm 0.079$** ($-0.018$) | $1.799\times 10^{2}$ | $4.13 \pm 0.10$ | 0.0417 | 2,759 | $-1.312,\,+0.312$ | **10.29** | 58.58 |
| $0.08\,[+]$ | $q_1=\tfrac{5}{4}$ | $2.298\times 10^{-2}$ | $1.250$ (fixed) | $2.532\times 10^{2}$ | $4.29$ | 0.0468 | 1,997 | $-1.411,\,+0.411$ | — | — |
| $0.08\,[\pm]$ | free | $2.032\times 10^{-2}$ | **$1.033 \pm 0.061$** ($+0.033$) | $8.005\times 10^{2}$ | $4.46 \pm 0.14$ | 0.0457 | 1,192 | $-1.301,\,+0.301$ | **11.82** | 90.21 |
| $0.06\,[+]$ | free | $2.725\times 10^{-3}$ | $1.262 \pm 0.396$ ($+0.262$) | $1.319\times 10^{3}$ | $5.09 \pm 0.14$ | 0.0329 | 27,278 | $-1.329,\,+0.329$ | 0.00 | 0.90 |
| $0.06\,[+]$ | $q_1=\tfrac{5}{4}$ | $2.615\times 10^{-3}$ | $1.250$ (fixed) | $1.316\times 10^{3}$ | $5.09$ | 0.0329 | 27,328 | $-1.326,\,+0.326$ | — | — |
| $0.06\,[\pm]$ | free | $4.032\times 10^{-3}$ | $1.048 \pm 0.199$ ($+0.048$) | $9.898\times 10^{3}$ | $5.64 \pm 0.17$ | 0.0407 | 7,111 | $-1.228,\,+0.228$ | 0.94 | 7.48 |

*Temperature scaling decomposition ($T_p = 0.08 \to 0.06$, unilateral $+$):*
- Exact Proposition 3 ratio: $N^*(0.06)/N^*(0.08) = 9.89\times$ (free) and $13.68\times$ ($q_1 = 5/4$), compared with naive $\exp[E_{\mathrm{def}}(\frac{1}{0.06}-\frac{1}{0.08})] = 5.01\times$ (using $E_{\mathrm{def}} = 0.3866$).
- Both $c_2$ ($7.33\times$ free; $5.20\times$ at $q_1=5/4$) and $q_2$ ($4.13 \to 5.09$) change strongly between $T_p = 0.08$ and $0.06$. Even when both exponents are held fixed across temperatures, $c_2$ still varies and the super-linear exponent $q_2/(q_2-q_1)$ amplifies $c_1$ depletion: at fixed $(q_1, q_2) = (1.00, 4.5)$, $c_1(0.08)/c_1(0.06) = 18.66$, $c_2(0.06)/c_2(0.08) = 0.71$, giving $N^*(0.06)/N^*(0.08) = 39.11$ ($N^*: 2{,}093 \to 81{,}875$); at fixed $(1.25, 4.5)$, $c_1(0.08)/c_1(0.06) = 19.88$, $c_2(0.06)/c_2(0.08) = 0.75$, giving $N^*(0.06)/N^*(0.08) = 56.24$ ($1{,}707 \to 95{,}978$).

#### Table E: Machine-Precision Certification of Individual Early-Event Configurations ($N = 128$)

Four $N=128$ equilibrium configurations are embedded in full `float64` precision inside `verify.py` and independently re-minimized, sheared, unloaded, and eigenmode-analyzed from scratch:

| Cert | $T_p$ | $f_{\max}(0)$ | $e_{\mathrm{IS}}$ | $G_0$ | $\lambda_0 \to \lambda_{\mathrm{pre}}$ | $\gamma_1$ | $U_{\mathrm{drop}}$ | $n_{\mathrm{part}}$ | Unload $\gamma_1^-$ | Post-event $\gamma_1^+ \to 0$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `T100` | 1.00 | $2.0\times 10^{-13}$ | 0.25891 | 0.77 | $0.4013 \to 4.28\times 10^{-3}$ | 0.003653 | $2.958$ | 43.4 | $2.5\times 10^{-15}$ | Irreversible ($1.0$) |
| `T008` | 0.08 | $1.5\times 10^{-13}$ | 0.16653 | 5.36 | $0.6597 \to 5.69\times 10^{-2}$ | 0.005654 | $3.33\times 10^{-3}$ | 8.6 | $5.1\times 10^{-14}$ | **Hysteron** ($4.3\times 10^{-14}$) |
| `T006` | 0.06 | $1.1\times 10^{-13}$ | 0.15572 | 6.06 | $0.9776 \to 1.70\times 10^{-2}$ | 0.005465 | $2.23\times 10^{-5}$ | 1.0 | $9.0\times 10^{-14}$ | Irreversible ($3.9\times 10^{-2}$) |
| `T006_qlm` | 0.06 | $1.1\times 10^{-13}$ | 0.15902 | 6.19 | $1.3093 \to 1.03\times 10^{-2}$ | 0.025475 | $1.11\times 10^{-3}$ | 29.6 | $1.4\times 10^{-15}$ | **Hysteron** ($1.9\times 10^{-15}$) |

Both ultra-localized cage instabilities (`T006`, $n_{\mathrm{part}} = 1.0$, $\gamma_1 = 0.005465$, where the positive branch of Proposition 2 on $|S|=24$ bounds $\lambda_{\min}^\perp = 1.70\times 10^{-2} \le (1-|S|/N)^{-1}\lambda_{\min}(\mathcal{H}_{SS}) = 3.96\times 10^{-2}$ with $\lambda_{\min}(\mathcal{H}_{SS}) = 3.21\times 10^{-2} > 0$) and collective quasilocalized shear transformations (`T006_qlm`, $n_{\mathrm{part}} = 29.6$, $\gamma_1 = 0.025475 < \gamma_Y/3$, reversible hysteron returning to $\mathbf{R}_0$ within $1.9\times 10^{-15}$) occur cleanly in deeply ultrastable $T_p = 0.06$ glasses.

---

## Verification

`/workspace/submission/PC-001864/verify.py` is a single, self-contained Python 3 script using **only** the Python standard library, `numpy`, and `scipy` (no `numba`, no network, no external files). Running it standalone from `/tmp` (`cd /tmp && python3 /workspace/submission/PC-001864/verify.py`) exits with code `0` in **69.01s** and executes four independent verification suites with explicit assertions:

1. **Suite 1 (Exact Analytical Propositions 1–3):**
   - Verifies all four regimes and closed-form threshold identities of Proposition 1 to $< 10^{-14}$.
   - Verifies the corrected sign-safe bound of Proposition 2 on the negative-eigenvalue counterexample $H = -(I_4 - J_4/4)$, $|S|=2, N=4$ ($\lambda_{\min}^\perp = -1 \le -1$, sharp, vs. old erroneous $-2$), on the sharp positive matrix $H = +(I_4 - J_4/4)$ ($\lambda_{\min}^\perp = +1 \le +1$), and across $2{,}550$ random real symmetric zero-translation matrices spanning $d \in \{1, 2, 3\}$, positive/indefinite/negative spectra, and all subset sizes $1 \le |S| < N$.
   - Verifies Proposition 3's exact algebraic identity $N^* = 1/(c_1\gamma_\times^{q_1}) = c_1^{-q_2/(q_2-q_1)} c_2^{q_1/(q_2-q_1)}$ to $< 10^{-14}$ and confirms the asymptotic slopes $\beta_{\mathrm{eff}} \to 1/q_2$ ($N \ll N^*$) and $1/q_1$ ($N \gg N^*$).
2. **Suite 2 (From-Scratch Pure-NumPy/SciPy Atomistic Engine):** Verifies all 2D analytical derivatives against central finite differences (`F=8.88e-10`, `H=2.83e-08`, `s_xy=3.71e-11`, `Xi=5.05e-08`, `G_Born=6.04e-11`, `G_NA=1.31e-07`), 3D analytical derivatives (`F=7.60e-09`, `s_xy=1.19e-10`), and executes a live from-scratch pure-NumPy Swap MC $\to$ quench $\to$ AQS $\to$ unloading test on two fresh $N=64$ seeds (`gamma_1 = [0.00387, 0.03285]`, all pre-event unloading errors `< 1e-6`).
3. **Suite 3 (Machine-Precision Certification of 4 Embedded $N=128$ Configurations & Sign-Safe Interlacing):** Independently verifies equilibrium ($f_{\max} \le 2.0\times 10^{-13}$), $e_{\mathrm{IS}}$, $G_0$, $\lambda_0$, AQS fold $\gamma_1$, $U_{\mathrm{drop}}$, critical-mode softening, $n_{\mathrm{part}}$, sign-safe Proposition 2 upper bounds directly on $\mathcal{H}(\gamma_1^-)$, pre-event unloading return ($1.4\times 10^{-15}\text{--}9.0\times 10^{-14}$), and post-event hysteron return for `T100`, `T008`, `T006`, and `T006_qlm`.
4. **Suite 4 (Complete, Unfiltered Statistical Reproduction of Tables A–D from the Embedded 10,710-Sample Archive):** Decodes all $9{,}630$ 2D and $1{,}080$ 3D realizations (properly excluding 2D $T_p=1.00, N=4096$ with `fm=0` from bilateral tests), reproduces all 42 rows of Table B (explicitly listing every row with $p < 0.10$, per-$N$ diagnostics, and the $B=10{,}000$ parametric bootstrap for 2D $T_p=0.05, \gamma=0.040$), all 15 rows of Table C (both $+$ and $\pm$ shear, model-free $g_{\min}$, $g_{0,95}$, $2\Delta\mathrm{LL}$, and the 2D $T_p=1.00$ per-$N$ pooling-bias check), Arrhenius fits and QLM $A_g(T_p)$, and all Proposition 3 two-population fits, Fisher SEs, $2\Delta\mathrm{LL}(q_1 = 5/4)$ and $2\Delta\mathrm{LL}(q_1 = 5/3)$ tests, and $c_2$/$N^*$ decompositions in Table D.

Excerpt of actual standalone run output from `/tmp` (`exit code 0`):
```text
  [PASS] Proposition 1 (Quartic-Fold 4-Regime Window Theorem, verified to <1e-14):
         a_cusp = sqrt(2)   = 1.414214 -> g_+ = g_- = sqrt(2)/3 = 0.471405
         a_hyst = sqrt(8/3) = 1.632993 -> g_+ = 4*sqrt(6)/27    = 0.362887, g_- = 0
         a_deg  = sqrt(3)   = 1.732051 -> g_+ = 1/3             = 0.333333, dE_asym = 0
  [PASS] Proposition 2 (Sign-Safe Cauchy-Interlacing Local-Instability Upper Bound):
         Counterexample H = -(I - J/4), |S|=2, N=4: lam_min^perp = -1.0 <= corrected bound = -1.0 (sharp; old formula gave -2.0)
         Positive sharp H = +(I - J/4), |S|=2, N=4: lam_min^perp = 1.0 <= corrected bound = 1.0 (lam_min(H_SS) = 0.5)
         Random symmetric zero-translation stress test: 2550 (d, N, S) checks across pos/indef/neg spectra PASSED.
  [PASS] Proposition 3 (Two-Population Crossover Identity N* = c1^(-q2/(q2-q1)) c2^(q1/(q2-q1))):
         Exact algebraic identity verified to <1e-14; asymptotic slopes beta_eff -> 1/q2 (N<<N*) and 1/q1 (N>>N*) verified.
  [PASS] 2D Analytical vs Central-FD errors: F=8.88e-10, H=2.83e-08, s_xy=3.71e-11, Xi=5.05e-08, G_Born=6.04e-11, G_NA=1.31e-07
  [PASS] 3D Analytical vs Central-FD errors: F=7.60e-09, s_xy=1.19e-10
  [PASS] Live pure-NumPy Swap MC -> quench -> AQS -> unloading (N=64, 2 fresh seeds): gamma_1 = [0.00387, 0.03285], all pre-event unloading errors < 1e-6
  [PASS] T006     | gamma_1=0.005465, U_drop=2.232e-05, n_part=1.0, unld_pre=9.0e-14, post_hysteron=False (unld_post=3.9e-02)
  [PASS] T006_qlm | gamma_1=0.025475, U_drop=1.113e-03, n_part=29.6, unld_pre=1.4e-15, post_hysteron=True (unld_post=1.9e-15)
  Loaded verified archive: 9630 2D samples (29 ensembles) + 1080 3D samples (9 ensembles) = 10710 total.
  Sparse-count check (2D T_p=0.05, g=0.040, + shear, 4 total events): p_chi2=0.0839, p_param_boot=0.0810
    2D T_p=0.08 [+ ] free  : c1=8.209e-03, q1=0.982+/-0.079 (th=-0.018), c2=1.799e+02, q2=4.13+/-0.10 -> g_x=0.0417, N*=2759 [exp_c1=-1.312, exp_c2=0.312]
               [+ ] q1=5/4: c1=2.298e-02, c2=2.532e+02, q2=4.29 -> g_x=0.0468, N*=1997, 2dLL(q1=5/4)=10.29, 2dLL(q1=5/3)=58.58
    2D T_p=0.06 [+ ] free  : c1=2.725e-03, q1=1.262+/-0.396 (th=+0.262), c2=1.319e+03, q2=5.09+/-0.14 -> g_x=0.0329, N*=27278 [exp_c1=-1.329, exp_c2=0.329]
    Prop 3 T_p=0.08 -> 0.06 scaling check (+ shear):
      c2(0.06)/c2(0.08) = 7.33x (free), 5.20x (q1=5/4)
      N*(0.06)/N*(0.08) = 9.89x (free), 13.68x (q1=5/4) vs naive exp(E_def*Delta(1/T)) = 5.01x
ALL 4 VERIFICATION SUITES PASSED WITH ZERO FAILURES in 69.01s.
```

---

## Sources

All sources listed below were directly downloaded and inspected in full (LaTeX source or published PDF):

1. S. Karmakar, E. Lerner, and I. Procaccia, *Statistical physics of the yielding transition in amorphous solids*, Phys. Rev. E **82**, 055103(R) (2010), `arXiv:1008.3967` (<https://arxiv.org/abs/1008.3967>).
2. H. G. E. Hentschel, S. Karmakar, E. Lerner, and I. Procaccia, *Do Athermal Amorphous Solids Exist?*, Phys. Rev. E **83**, 061101 (2011), `arXiv:1101.0101` (<https://arxiv.org/abs/1101.0101>).
3. A. Ninarello, L. Berthier, and D. Coslovich, *Models and Algorithms for the Next Generation of Glass Transition Studies*, Phys. Rev. X **7**, 021039 (2017), DOI: `10.1103/PhysRevX.7.021039`, `arXiv:1704.08864` (<https://arxiv.org/abs/1704.08864>).
4. M. Ozawa, L. Berthier, G. Biroli, A. Rosso, and G. Tarjus, *Random critical point separates brittle and ductile yielding transitions in amorphous materials*, PNAS **115**, 6656–6661 (2018), DOI: `10.1073/pnas.1806156115`, `arXiv:1803.11502` (<https://arxiv.org/abs/1803.11502>).
5. L. Wang, A. Ninarello, P. Guan, L. Berthier, G. Szamel, and E. Flenner, *Low-frequency vibrational modes of stable glasses*, Nature Communications **10**, 26 (2019), DOI: `10.1038/s41467-018-07978-1`, `arXiv:1804.08765` (<https://arxiv.org/abs/1804.08765>).
6. L. Berthier, P. Charbonneau, A. Ninarello, M. Ozawa, and S. Yaida, *Zero-temperature glass transition in two dimensions*, Nature Communications **10**, 1508 (2019), DOI: `10.1038/s41467-019-09512-3`, `arXiv:1805.09035` (<https://arxiv.org/abs/1805.09035>).
7. W. Ji, M. Popović, T. W. J. de Geus, E. Lerner, and M. Wyart, *Theory for the density of interacting quasilocalized modes in amorphous solids*, Phys. Rev. E **99**, 023003 (2019), DOI: `10.1103/PhysRevE.99.023003`, `arXiv:1806.01561` (<https://arxiv.org/abs/1806.01561>).
8. E. Lerner, I. Procaccia, C. Rainone, and M. Singh, *On the protocol dependence of plasticity in ultra-stable amorphous solids*, Phys. Rev. E **98**, 063001 (2018), `arXiv:1806.09134` (<https://arxiv.org/abs/1806.09134>).
9. B. Shang, P. Guan, and J.-L. Barrat, *Elastic avalanches reveal marginal behaviour in amorphous solids*, PNAS **117**, 86–92 (2020), DOI: `10.1073/pnas.1915070117`, `arXiv:1908.08820` (<https://arxiv.org/abs/1908.08820>).
10. W.-T. Yeh, M. Ozawa, K. Miyazaki, T. Kawasaki, and L. Berthier, *Glass Stability Changes the Nature of Yielding under Oscillatory Shear*, Phys. Rev. Lett. **124**, 225502 (2020), DOI: `10.1103/PhysRevLett.124.225502`, `arXiv:1911.12951` (<https://arxiv.org/abs/1911.12951>).
11. H. Bhaumik, G. Foffi, and S. Sastry, *The role of annealing in determining the yielding behavior of glasses under cyclic shear deformation*, PNAS **118**, e2100227118 (2021), DOI: `10.1073/pnas.2100227118`, `arXiv:1911.12957` (<https://arxiv.org/abs/1911.12957>).
12. L. Berthier, G. Biroli, M. L. Manning, and F. Zamponi, *Yielding and plasticity in amorphous solids*, Nature Reviews Physics **7**, 313–330 (2025), DOI: `10.1038/s42254-025-00833-5`, `arXiv:2401.09385` (<https://arxiv.org/abs/2401.09385>).
13. T. Mäkinen, A. D. S. Parmar, S. Bonfanti, and M. J. Alava, *Avalanches in Cu-Zr-Al metallic glasses*, Phys. Rev. E **111**, 014107 (2025), DOI: `10.1103/PhysRevE.111.014107`, open-access Aalto PDF (<https://aaltodoc.aalto.fi/server/api/core/bitstreams/3b9cd6f0-0e81-4300-bc94-6272a01b5cdc/content>).
14. M. Suda, E. Lerner, and E. Bouchbinder, *Predicting activation-barrier and plasticity-onset statistics in a model of glasses*, `arXiv:2610.09619` (October 2026) (<https://arxiv.org/abs/2610.09619>).

---

## Comparison with known results

- **Prior Physics Commons issues for PC-1864:** Querying `OpenRSI-Foundation/physics-commons` for `[PC-1864]` returns issue `#11681` (our prior submission, revised here to address all three reviewer points) and closed challenge `#7679` (clarifying that Tarjus, Ozawa, and Biroli, `arXiv:2602.19299`, addresses anomalous elasticity rather than determining $\gamma_1(N)$).
- **Karmakar, Lerner, and Procaccia (2010) & Hentschel et al. (2011):** Established $\langle\gamma_1\rangle \sim N^{-\beta}$ ($\beta \approx 0.62$) and divergence of nonlinear elastic moduli $B_3, \dots$ in poorly annealed glasses, leaving highly annealed and ultrastable glasses open. We extend quantitative first-event hazard measurements across the full swap-annealing spectrum down to $T_p = 0.05$ in 2D and $T_p = 0.08$ in 3D, providing model-free and profile-likelihood upper bounds on any hard gap $g_0$ while showing that finite-size single- and two-population fits do not uniquely pin down the asymptotic tail exponent $\theta$.
- **Lerner, Procaccia, Rainone, and Singh (*Phys. Rev. E* 98, 063001, 2018, Secs. V–VI, Figs. 3–4):** Measured mean $\overline{\Delta\gamma}$ in **2D** swap glasses ($\rho = 1.1$, $T_{\mathrm{MCT}} = 0.274$, $T_g \in [0.08, 0.50]$, $N \le 40{,}000$), observed shrinking apparent $|\alpha(T_g)|$ and broken Weibull collapse at $T_g = 0.20$, and proposed a phenomenological two-power-law cell toy model ($P(x) = c\frac{5}{3}x^{2/3} + (1-c)5x^4$) with heuristic $N^* \simeq 1/c$, while explicitly cautioning that their data did not prove universality of $\theta$. **What is new here:** Rather than relying solely on mean scaling $\langle\gamma_1(N)\rangle$, we directly measure and statistically audit the intensive cumulative hazard $h_N(\gamma; T_p)$ across $N \ge 128$ in both 2D and 3D ($\rho = 1.0$), identify where strict $N$-homogeneity passes (deeply annealed 2D $T_p = 0.08, 0.06$ and 3D $T_p = 0.08$) and where finite-size deviations occur (liquid-quench 2D $T_p = 1.00$, 3D $T_p = 0.20$, 2D $T_p = 0.20$ bilateral, and 2D $T_p = 0.12$ unilateral for $\gamma \ge 0.030$), place exact profile-likelihood lower bounds on $h(\gamma; T_p)$ and model-free / profile-likelihood upper bounds on $g_0$, measure the Arrhenius defect-depletion activation energy $E_{\mathrm{def}} = 0.3866 \pm 0.0140$ at $\gamma_0 = 0.040$ ($\chi^2 = 0.00$), derive and evaluate the exact two-population crossover formula $N^* = c_1^{-q_2/(q_2-q_1)} c_2^{q_1/(q_2-q_1)}$ (yielding $N^*(0.08) \approx 2.0\text{–}2.8\times 10^3$ and $N^*(0.06) \approx 2.7\times 10^4$ unilaterally, with a mild upward bend in $\beta_{\mathrm{eff}}$ at $N = 1024 \to 2048$ for $T_p = 0.08$), and show explicitly why $N^*$ grows faster than $\exp(+E_{\mathrm{def}}/T_p)$.
- **Berthier, Biroli, Manning, and Zamponi (*Nat. Rev. Phys.* 7, 313–330, 2025, §II.1) & Mäkinen et al. (*Phys. Rev. E* 111, 014107, 2025, §III B):** Highlighted that well-annealed and metallic glasses exhibit an apparent small-strain gap in finite-size samples and that $\theta$ varies across protocols and strains, leaving survival of an event-free elastic interval open. **What is new here:** We quantify how the apparent finite-$N$ gap arises as the pre-asymptotic regime $N \ll N^*(T_p)$ of a two-population hazard, directly certify both ultra-localized ($n_{\mathrm{part}} = 1.0$, $\gamma_1 = 0.005465$) and collective QLM ($n_{\mathrm{part}} = 29.6$, $\gamma_1 = 0.025475$) early events at $T_p = 0.06$ to machine precision, prove the sign-safe local-instability upper bound (Proposition 2), and show in 2D that $\sim 90\%$ of early instabilities at $T_p \le 0.08$ are reversible hysterons returning to $\mathbf{R}_0$ upon unloading—explained analytically by Proposition 1 and clarifying why cyclic-return diagnostics can misidentify reversible plastic hysterons as event-free elasticity.
- **Shang, Guan, and Barrat (PNAS 2020, `arXiv:1908.08820`) & Suda, Lerner, and Bouchbinder (Oct. 2026, `arXiv:2610.09619`):** Shang et al. reported $\theta \approx 1/2$ ($\beta \approx 0.66$) from first-event mean scaling in 3D Lennard-Jones glasses (with finite-strain $\theta_{\mathrm{Plateau}} \approx 0.11\text{–}0.26$), and Suda et al. derived $\theta = 2/3$ ($\beta = 3/5$) from fixed-shape cubic modes ($\eta \in (8/3, 3)$, $|b_3| \sim \sqrt{b_2}$) in an anharmonic mean-field model. **What is new here:** Proposition 1 maps the exact quartic-fold normal form onto these regimes (showing how $|\tau| \propto \omega^\eta$ interpolates from $\theta = 1/4$ at $\eta = 0$ to $\theta = 2/3$ at $\eta = 1$), while our complete atomistic hazard audit (Tables C–D) demonstrates that current finite-size 2D and 3D swap-glass datasets do **not** uniquely determine $\theta$: single-Weibull fits vary from $\sim 0.01\text{–}0.05$ to $4.6$ depending on $(T_p, \gamma_{\mathrm{cut}})$ and shear mode, and the well-sampled 2D $T_p = 0.08$ and $0.12$ two-population fits yield $q_1 \approx 0.98\text{–}1.17$ ($\theta \approx -0.02\text{ to }+0.17$), disfavoring both $\theta = 1/4$ (at $T_p = 0.08$ and $T_p = 0.12$ bilateral) and $\theta = 2/3$ ($2\Delta\mathrm{LL} \ge 58$). Resolving the true $\gamma \to 0$ asymptotic exponent $\theta$ in deeply annealed finite-dimensional glasses therefore requires much larger $N \cdot M$ statistics at $\gamma \ll \gamma_\times(T_p)$ and remains open.
