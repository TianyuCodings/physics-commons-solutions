# PC-8056: Intrinsic incidence and duration of optical changing-state events in AGN

# Selection-Corrected Intrinsic Incidence, Round-Trip Censoring Bounds, and Window-Debiased Rest-Frame Durations of Optical Changing-State Events in AGN (PC-008056)

## Result

Combining 12 published multi-epoch spectroscopic and time-domain photometric surveys ($0.03 \le z \le 2.5$, $43.8 \le \log(L_{\rm bol}/\mathrm{erg\,s^{-1}}) \le 46.0$) with three-epoch blind reversion measurements (`arXiv:2605.24429`) and resolved ZTF/CSS photometric transitions (`10.3847/1538-4357/ae6b77`, `arXiv:2504.06065`), we establish four quantitative results for intrinsic optical/UV changing-state AGN (CS-AGN) transitions:

1. **Mixture-Invariant Round-Trip Censoring Bound & Falsification of Homogeneous Symmetric Switching (Theorem 1):**
   For any stationary Markovian population of unobscured AGNs—with arbitrary latent heterogeneity in $(M_{\rm BH}, \lambda_{\rm Edd}, L_{\rm bol}, \pi_0)$ and arbitrary independent survey baseline distributions $(\Delta t_1, \Delta t_2)$—the ratio of the population-averaged intrinsic turn-off rate per Type 1 AGN ($\bar{\mathcal{R}}_{\rm off}$) to the naive two-epoch rate ($\hat{\mathcal{R}}_{\rm naive} \equiv P_{1\to 0}/\bar{\Delta t}_1$) satisfies the proved lower bound
   $$\frac{\bar{\mathcal{R}}_{\rm off}}{\hat{\mathcal{R}}_{\rm naive}} \;\ge\; g_{\bar{\Delta t}_1/\bar{\Delta t}_2}(P_{\rm rev}) \;=\; \frac{-(\bar{\Delta t}_1/\bar{\Delta t}_2)\ln(1 - P_{\rm rev})}{1 - (1 - P_{\rm rev})^{\bar{\Delta t}_1/\bar{\Delta t}_2}},$$
   where $P_{\rm rev}$ is the blind third-epoch reversion probability over mean rest-frame interval $\bar{\Delta t}_2$. Applying this bound to Chen et al. (2026, `arXiv:2605.24429`, $12/30 = 40.0\%$ blind DESI DR1 reversion over binned mean $\bar{\Delta t}_2 = 3.75\,\mathrm{yr}$, Jeffreys 68% CI $[31.6\%, 49.1\%]$, 95% CI $[24.0\%, 57.8\%]$):
   - **Homogeneous symmetric Markov switching** ($\lambda_{\rm off}=\lambda_{\rm on}$) is falsified at **$6.8\sigma$ to $11.2\sigma$** ($2\Delta\ln L = 46.5\text{--}125.7$, $p \le 9.1\times 10^{-12}$) across every two-epoch survey from Amrutha et al. (2024) to Chen et al. (2026).
   - Under the conservative brief-excursion Markov lower-bound branch (M2, $\pi_0\to 0$, unbiased DESI cross-match $\beta_{\rm DESI}=1.0$), the implied relaxation rate is $\Gamma = \mathbf{0.148^{+0.055}_{-0.040}\,\mathrm{yr}^{-1}}$ (95% CI $[0.077, 0.269]\,\mathrm{yr}^{-1}$), giving a mean off-state residence time $\tau_{\rm off} = \Gamma^{-1} = \mathbf{6.74^{+2.55}_{-1.81}\,\mathrm{yr}}$ (95% CI $[3.71, 12.99]\,\mathrm{yr}$)—independently matching direct optical light-curve dim-state plateaus of $4\text{--}7\,\mathrm{yr}$ (`arXiv:2410.15587`) and $8.53\,\mathrm{yr}$ rest-frame in J1011 (`arXiv:2504.06065`).
   - Consequently, two-epoch spectroscopic surveys with $\Delta t_{\rm rest} \approx 10\text{--}17.5\,\mathrm{yr}$ systematically underestimate intrinsic transition hazards by a **round-trip censoring factor $C_{\rm rt} = 1.90\text{--}2.80$** (M2 fiducial; $1.44\text{--}2.17$ under hypothetical DESI targeting odds bias $\beta_{\rm DESI}=1.5\text{--}2.0$; $1.26\text{--}2.36$ under non-Markovian Erlang-$k$ limit cycles with $k=2\text{--}10$; and strictly higher, $C_{\rm rt} = 2.35\text{--}11.37$, for heterogeneous symmetric active-fraction mixtures M3 with $\pi_{0,\rm act}=0.5$).

2. **Luminosity-Scaled Intrinsic Incidence Across 12 Surveys (Per Unobscured Nucleus Per Rest-Frame Year):**
   Reconstructing all 9 luminosity- and redshift-binned parent counts from SDSS-V (`arXiv:2401.01933`, Fig. 4 + `table5_mrt.txt`) and normalizing by rest-frame baseline ($\Delta t_{\rm rest}=12.00\,\mathrm{yr}$ at $0<z\le 0.5$ vs $6.11\,\mathrm{yr}$ at $0.5<z\le 1$) plus M2 round-trip censoring collapses both redshift shells onto a **single redshift-independent luminosity rate law** (deviance $= 6.32/7\,\mathrm{dof}$, $p = 0.503$; whereas $\log f_{\rm Edd}$ retains a $4\sigma$ redshift offset, $p = 8.5\times 10^{-6}$):
   $$\mathcal{R}_{\rm off}(L_{\rm bol}) = \mathbf{0.441^{+0.054}_{-0.048}\%\,\mathrm{yr}^{-1}} \left(\frac{L_{\rm bol}}{10^{44.5}\,\mathrm{erg\,s^{-1}}}\right)^{-0.702 \pm 0.086} \qquad (\text{SDSS-V lower-limit normalization, M2}),$$
   with bidirectional unobscured rate $\mathcal{R}_{\rm bidir} = 2(1-\pi_0)\mathcal{R}_{\rm off}$. Across the full 12-survey record (separating statistical 68% CIs from systematic model/completeness ranges):
   - **Local Seyferts ($z < 0.1$, $\log L_{\rm bol} \approx 44.0\text{--}44.4$):**
     - One-way Type 1 turn-off rate: **$\mathcal{R}_{\rm off} \in [0.50, 1.69]\,\%\,\mathrm{yr}^{-1}$** (M2 fiducial across hard-X-ray BASS `0.50%`, local SDSS Runco+16 `0.74%`, and volume-complete 6dFGS–ATLAS Amrutha+24 `1.53%` Sy1 turn-off / `1.69%` Sy2 detailed-balance turn-on; systematic floor $\approx 0.39\%\,\mathrm{yr}^{-1}$ under $f_{\rm obsc}=0.55$ or $\beta_{\rm DESI}=2$, upper branch up to $\sim 3\text{--}5\%\,\mathrm{yr}^{-1}$ under M3 symmetric mixtures).
     - Bidirectional transition rate per unobscured nucleus: **$\mathcal{R}_{\rm bidir} \in [0.98, 2.99]\,\%\,\mathrm{yr}^{-1}$** (i.e., **$\sim 10\text{--}30\%$** expected transitions per unobscured Seyfert per rest-frame decade), implying an equilibrium unobscured off-state ("true Type 2") duty cycle $\pi_0 \approx 3\text{--}11\%$ ($1.5\text{--}3.5\%$ of all local AGN after torus obscuration).
   - **Moderate-$z$ Seyferts / Low-$L$ Quasars ($0.1 \le z \le 0.9$, $\log L_{\rm bol} \approx 44.5\text{--}45.2$):**
     - One-way turn-off rate: **$\mathcal{R}_{\rm off} \in [0.13, 0.61]\,\%\,\mathrm{yr}^{-1}$** (Zeltyn+24 $0<z\le 0.5$: `0.42%`, $0.5<z\le 1$: `0.14%`; Guo+25 DR16Q turn-off lower bound: `0.13%`; Verrico+26 ZTF Sy1 turn-off `0.48%` after 15%-DRW subtraction with strict zero-FP 95% UL $<1.43\%\,\mathrm{yr}^{-1}$).
     - Bidirectional rate per unobscured nucleus: **$\mathcal{R}_{\rm bidir} \in [0.26, 0.86]\,\%\,\mathrm{yr}^{-1}$** ($\sim 2.6\text{--}8.6\%$ per rest-frame decade).
   - **Luminous / High-$z$ Quasars ($z \gtrsim 0.9$, $\log L_{\rm bol} \approx 45.8\text{--}46.0$):**
     - One-way turn-off rate: **$\mathcal{R}_{\rm off} \in [0.024, 0.069]\,\%\,\mathrm{yr}^{-1}$** (Shen 2021 $\Delta g>2$ M2-corrected `0.0685%/yr`, revising episodic on-state lifetime from $2500\,\mathrm{yr}$ to **$1460\,\mathrm{yr}$** and agreeing within $27\%$ with the Zeltyn+24 power-law extrapolation `0.0539%/yr`; Chen+25 high-ionization UV `0.0099%/yr` confirmed only and `0.0237%/yr` including transitional candidates, quantifying a residual $1.6\text{--}3.9\times$ UV Baldwin/flux-limit completeness factor relative to Balmer scaling).
     - Bidirectional rate per unobscured nucleus: **$\mathcal{R}_{\rm bidir} \in [0.047, 0.136]\,\%\,\mathrm{yr}^{-1}$** ($\sim 0.5\text{--}1.4\%$ per rest-frame decade).
   - This quantitatively decomposes the **226-fold** raw fraction spread between Amrutha+24 Sy1 (`9.56%`) and Chen+25 (`0.0423%`) into $2.79\times$ (rest-frame baseline + round-trip saturation) $\times\,13.3\times$ ($L_{\rm bol}^{-0.70}$ luminosity scaling) $\times\,6.1\times$ (UV line responsiveness / survey completeness / directionality).

3. **Window-Debiased Rest-Frame Transition Duration $\tau_{\rm tr}$ & Upper Bound on Ultra-Slow Transitions:**
   Correcting Verrico et al. (2026, Table 2) for the geometric finite-window edge-truncation kernel $W(\tau\mid z) = (T_{\rm eff}(z) - \tau)_+/T_{\rm rest}(z)$ ($T_{\rm obs}=6.3\,\mathrm{yr}$, plateau margin $\delta_{\rm plat} = 150\,\mathrm{d}$ varied over $90\text{--}250\,\mathrm{d}$), separating the 5 spectroscopically confirmed H$\alpha$ CL-AGNs ($86\text{--}560\,\mathrm{d}$, raw median $400\,\mathrm{d}$) from the 3 unconfirmed DRW-contaminated Sy1 candidates ($21, 86, 530\,\mathrm{d}$), and jointly incorporating Verrico+26's ZTF overlap recovery count ($k_{\rm ov}=4/52$ inside original brackets vs $5/52$ total, given $f_{\rm ov}=0.15$ and $\eta_{\rm phot}=22/25=0.88$):
   - **Debiased intrinsic median rest-frame transition duration** across three parametric families (Log-Normal, Weibull, Gamma) and $k_{\rm ov}\in\{4,5\}$:
     $$\tau_{\rm med} \in \mathbf{366\text{--}426\,\mathrm{rest\text{-}frame\ days}\;(1.00\text{--}1.17\,\mathrm{yr})}$$
     - Fiducial Log-Normal ($k_{\rm ov}=4$, $\delta_{\rm plat}=150\,\mathrm{d}$): **$\tau_{\rm med} = 426\,\mathrm{d}$**, **68% CI $[278, 782]\,\mathrm{d}$ ($0.76\text{--}2.14\,\mathrm{yr}$)**, **95% CI $[182, 1527]\,\mathrm{d}$ ($0.50\text{--}4.18\,\mathrm{yr}$)**; Weibull ($k_{\rm ov}=4$): **$401\,\mathrm{d}$**, 68% CI $[296, 632]\,\mathrm{d}$; Gamma ($k_{\rm ov}=4$): **$401\,\mathrm{d}$**, 68% CI $[278, 652]\,\mathrm{d}$.
     - Adding the independent CSS turn-off sigmoid of J1011 (`arXiv:2504.06065`, $423.8\pm 97.9\,\mathrm{d}$ rest-frame) yields **$453\,\mathrm{d}$** (68% CI $[305, 782]\,\mathrm{d}$).
   - **Self-consistent explanation of Verrico+26's recovery count:** The inferred mean finite-window visibility factor $\bar{w}_{\rm vis} \approx 0.51\text{--}0.58$ (midpoint $0.55$) predicts $52 \times 0.15 \times 0.88 \times 0.55 = \mathbf{3.78}$ inside-bracket detections, matching the observed **4** (vs $6.86$ predicted under an instantaneous-transition approximation).
   - **Upper bound on the unseen slow-transition tail ($\tau_{\rm tr} > 4\,\mathrm{yr}$):** **$f_{\rm slow} \equiv P(\tau_{\rm tr} > 4\,\mathrm{yr}) < 26\%\text{--}45\%$ (95% upper limit)** across all three distribution families (Log-Normal $<45.3\%$, Weibull $<37.7\%$, Gamma $<36.5\%$ at $k_{\rm ov}=4$; $<26.3\%\text{--}38.0\%$ at $k_{\rm ov}=5$).
   - **Independent corroboration:** In the 23 well-covered repeating CL-AGNs of Zhu et al. (2026, `arXiv:2607.15564`), the photometric first-reaching upper proxy $dt_1/(1+z)$ has median **$413.7\,\mathrm{d}$** (IQR $216\text{--}604\,\mathrm{d}$, 90th percentile $878\,\mathrm{d}$; $464.7\,\mathrm{d}$ for $|\Delta g|>0.4\,\mathrm{mag}$).

4. **Renewal-Reward Mid-Transition Fraction:**
   By the distribution-free renewal-reward identity $\pi_{\rm tr} = \mathcal{R}_{\rm bidir}\,\mathbb{E}[\tau_{\rm tr}]$, for $\mathbb{E}[\tau_{\rm tr}] \approx 1.31\,\mathrm{yr}$ ($\sim 480\,\mathrm{d}$), the instantaneous fraction of unobscured AGN caught mid-transition is **$\pi_{\rm tr} \approx 2.4\%$** in local Seyferts ($\log L_{\rm bol}\approx 44.0\text{--}44.4$) down to **$\approx 0.15\%$** in luminous quasars ($\log L_{\rm bol}\approx 45.8$).

---

## Claim

partial result

*(Establishes a proved mixture-invariant round-trip censoring theorem, falsifies homogeneous symmetric switching at $>6.8\sigma$, reconciles 12 real optical/UV/X-ray surveys onto a unified luminosity-dependent intrinsic rate axis, and derives window-debiased rest-frame transition duration bounds and slow-tail upper limits from published photometric and spectroscopic datasets; complete survey-specific spectroscopic incompleteness calibrations and follow-up confirmation of ZTF Seyfert 1 photometric candidates remain open.)*

---

## Which open part

This addresses the remaining open question of **PC-008056**: quantifying the intrinsic per-nucleus incidence rate (per rest-frame time interval) and typical rest-frame transition duration of accretion-driven optical/UV changing-state events while accounting for survey cadence, temporal baseline, round-trip censoring, torus obscuration, finite-window photometric truncation, and false-positive contamination. Specifically, prior published studies settled individual raw survey detection fractions ($0.03\%\text{--}12\%$), upper-limit spectroscopic brackets ($\sim 3\text{--}10\,\mathrm{yr}$), and un-debiased ZTF photometric durations ($21\text{--}560\,\mathrm{d}$), without jointly inverting two-epoch + three-epoch censoring or correcting finite-window photometric selection biases.

---

## Derivation

### 1. Continuous-Time Two-State Switching and Proof of Theorem 1

Consider an AGN population in which fraction $f_{\rm obsc}$ of nuclei have permanently torus-obscured broad-line regions (persistent optical Type 2) and fraction $1 - f_{\rm obsc}$ are unobscured. Each unobscured nucleus carries latent physical parameters $\theta$ (e.g., $M_{\rm BH}$, $L_{\rm bol}$, $\lambda_{\rm Edd}$) and transitions between broad-line-on ($S=1$) and broad-line-off ($S=0$) states as a stationary continuous-time Markov process with turn-off hazard $\lambda_{\rm off}(\theta) \ge 0$, turn-on hazard $\lambda_{\rm on}(\theta) > 0$, total relaxation rate $\Gamma(\theta) = \lambda_{\rm off}(\theta) + \lambda_{\rm on}(\theta)$, and stationary state probabilities $\pi_1(\theta) = \lambda_{\rm on}(\theta)/\Gamma(\theta)$ and $\pi_0(\theta) = \lambda_{\rm off}(\theta)/\Gamma(\theta) = 1 - \pi_1(\theta)$.

Over rest-frame baseline $\Delta t$, the transition probabilities are
$$P_{1\to 0}(\Delta t \mid \theta) = \pi_0(\theta)\big(1 - e^{-\Gamma(\theta)\Delta t}\big), \qquad P_{0\to 1}(\Delta t \mid \theta) = \pi_1(\theta)\big(1 - e^{-\Gamma(\theta)\Delta t}\big).$$
Detailed balance holds identically for every $\theta$ and every $\Delta t$: $\pi_1(\theta)P_{1\to 0}(\Delta t\mid\theta) = \pi_0(\theta)P_{0\to 1}(\Delta t\mid\theta)$. Consequently, in a volume-complete sample containing $N_1$ Type 1 nuclei and $N_2^{\rm tot} = N_0^{\rm unobsc} + N_{\rm obsc}$ Type 2 nuclei, the turn-on fraction among Type 2s is strictly related to the turn-off fraction among Type 1s by
$$P_{\rm on}^{(\mathrm{Type\,2})}(\Delta t) = \frac{N_0^{\rm unobsc}}{N_2^{\rm tot}} P_{0\to 1}(\Delta t) = \frac{N_1}{N_2^{\rm tot}} P_{1\to 0}(\Delta t).$$
For a stationary unobscured nucleus observed at two epochs, the bidirectional transition probability is $P_{\rm bidir}(\Delta t\mid\theta) = \pi_1 P_{1\to 0} + \pi_0 P_{0\to 1} = 2\pi_1(\theta)P_{1\to 0}(\Delta t\mid\theta)$, and the intrinsic bidirectional transition rate is $\mathcal{R}_{\rm bidir}(\theta) = \pi_1\lambda_{\rm off} + \pi_0\lambda_{\rm on} = 2\pi_1(\theta)\lambda_{\rm off}(\theta)$.

Now let $\mathrm{d}w_1(\theta)$ denote the distribution of $\theta$ among Type 1 parents, and let the first-epoch and second-epoch rest-frame baselines $\Delta t_1, \Delta t_2 > 0$ be drawn independently of $\theta$ with means $\bar{\Delta t}_1, \bar{\Delta t}_2$ and Laplace-averaged saturation factors $\psi_j(\Gamma) \equiv \mathbb{E}_{\Delta t_j}[1 - e^{-\Gamma\Delta t_j}]$ ($j=1,2$). The population-averaged two-epoch turn-off fraction, naive rate, intrinsic turn-off rate, and blind three-epoch reversion probability are:
$$P_{1\to 0} = \int \pi_0(\theta)\psi_1(\Gamma(\theta))\,\mathrm{d}w_1(\theta), \qquad \hat{\mathcal{R}}_{\rm naive} = \frac{P_{1\to 0}}{\bar{\Delta t}_1}, \qquad \bar{\mathcal{R}}_{\rm off} = \int \pi_0(\theta)\Gamma(\theta)\,\mathrm{d}w_1(\theta),$$
$$P_{\rm rev} = \int \big(1 - \pi_0(\theta)\big)\psi_2(\Gamma(\theta))\,\mathrm{d}\tilde{q}(\theta), \qquad \mathrm{d}\tilde{q}(\theta) \equiv \frac{\pi_0(\theta)\psi_1(\Gamma(\theta))}{P_{1\to 0}}\,\mathrm{d}w_1(\theta),$$
where $\tilde{q}$ is the posterior parameter distribution of turn-off events detected in the first interval.

**Proof of Theorem 1:**
1. Dividing $\bar{\mathcal{R}}_{\rm off}$ by $\hat{\mathcal{R}}_{\rm naive}$ gives the algebraic identity
   $$\frac{\bar{\mathcal{R}}_{\rm off}}{\hat{\mathcal{R}}_{\rm naive}} = \mathbb{E}_{\tilde{q}}\!\left[\frac{\Gamma(\theta)\bar{\Delta t}_1}{\psi_1(\Gamma(\theta))}\right].$$
2. Since $t \mapsto 1 - e^{-\Gamma t}$ is strictly concave on $(0,\infty)$ for every $\Gamma > 0$, Jensen's inequality gives $\psi_1(\Gamma) \le 1 - e^{-\Gamma\bar{\Delta t}_1}$ and $\psi_2(\Gamma) \le 1 - e^{-\Gamma\bar{\Delta t}_2}$. Thus
   $$\frac{\Gamma\bar{\Delta t}_1}{\psi_1(\Gamma)} \ge C_{\rm rt}(\Gamma\bar{\Delta t}_1), \qquad C_{\rm rt}(x) \equiv \frac{x}{1 - e^{-x}}.$$
3. On $x \in (0,\infty)$, $C_{\rm rt}'(x) = e^x(e^x - 1 - x)/(e^x - 1)^2 > 0$ and $C_{\rm rt}''(x) = e^x[(x-2)e^x + x + 2]/(e^x - 1)^3$. Setting $h(x) = (x-2)e^x + x + 2$, we have $h(0)=0$, $h'(x)=(x-1)e^x + 1$ with $h'(0)=0$, and $h''(x) = xe^x > 0$ for all $x>0$; hence $h(x)>0$ and $C_{\rm rt}''(x)>0$ everywhere on $(0,\infty)$.
4. Let $y(\theta) \equiv 1 - e^{-\Gamma(\theta)\bar{\Delta t}_2} \in (0,1)$, $u(y) \equiv -\ln(1-y)$, and $\alpha \equiv \bar{\Delta t}_1/\bar{\Delta t}_2 > 0$. Then $u'(y) = (1-y)^{-1} > 0$, $u''(y) = (1-y)^{-2} > 0$, and $C_{\rm rt}(\Gamma\bar{\Delta t}_1) = C_{\rm rt}(\alpha u(y)) \equiv g_\alpha(y)$. As the composition of two strictly increasing, strictly convex functions, $g_\alpha'(y) = \alpha C_{\rm rt}'(\alpha u)u' > 0$ and $g_\alpha''(y) = \alpha^2 C_{\rm rt}''(\alpha u)(u')^2 + \alpha C_{\rm rt}'(\alpha u)u'' > 0$ on $(0,1)$.
5. Applying Jensen's inequality with respect to $\tilde{q}$ and using $0 \le \pi_0(\theta) < 1$ and $\psi_2(\Gamma) \le y$:
   $$\frac{\bar{\mathcal{R}}_{\rm off}}{\hat{\mathcal{R}}_{\rm naive}} \ge \mathbb{E}_{\tilde{q}}\!\big[g_\alpha(y)\big] \ge g_\alpha\!\big(\mathbb{E}_{\tilde{q}}[y]\big) \ge g_\alpha\!\big(\mathbb{E}_{\tilde{q}}[\psi_2(\Gamma)]\big) \ge g_\alpha\!\big(\mathbb{E}_{\tilde{q}}[(1-\pi_0)\psi_2(\Gamma)]\big) = g_{\bar{\Delta t}_1/\bar{\Delta t}_2}(P_{\rm rev}). \quad \square$$

Equality is approached only in the degenerate brief-excursion limit ($\mathrm{Var}_{\tilde{q}}(\Gamma)\to 0$, $\pi_0\to 0$, constant baselines). For any subpopulation switching symmetrically ($\pi_0 = 1/2$, Model M3), $(1-\pi_0) = 1/2$ forces $\mathbb{E}_{\tilde{q}}[y] \ge 2P_{\rm rev}$, producing a strictly larger relaxation rate $\Gamma_{\rm act}$ and censoring factor $C_{\rm rt}$.

### 2. Non-Markovian Process Checks (Erlang-$k$ Limit Cycles & Continuous OU/DRW)

Because Theorem 1 relies on the Markov memoryless property, we test two physically motivated non-Markovian alternatives directly:
- **Erlang-$k$ semi-Markov limit cycles (Model M4):** Replacing the exponential off-state dwell time with an Erlang($k$, $k/\tau_{\rm off}$) phase-type distribution ($\mathrm{CV} = 1/\sqrt{k}$, $k\in\{1,2,3,5,10\}$) yields a $(1+k)$-state generator matrix $Q$ whose transition matrices $P(\Delta t) = \exp(Q\Delta t)$ are computed via matrix exponentiation. Matching $P_{\rm rev}(3.75\,\mathrm{yr}) = 0.40$ gives $\tau_{\rm off} = 7.95\text{--}8.60\,\mathrm{yr}$ (for $k=2\text{--}10$) and $C_{\rm rt}(12.0\,\mathrm{yr}) = 1.47\text{--}1.77$, $C_{\rm rt}(17.45\,\mathrm{yr}) = 2.11\text{--}2.36$—moderately below the memoryless Markov bound ($2.09$ and $2.72$) on intermediate baselines because a refractory period suppresses rapid $<3\,\mathrm{yr}$ round trips, yet still exceeding $2.1\times$ on $\sim 17\,\mathrm{yr}$ baselines.
- **Continuous Ornstein-Uhlenbeck / DRW threshold-crossing (Model M5):** Modeling $X(t) = \log\lambda_{\rm Edd}(t) \sim \mathcal{N}(\mu, \sigma^2)$ with $\mathrm{Cov}(X(0),X(\Delta t)) = \sigma^2 e^{-\Delta t/\tau_{\rm DRW}}$, threshold $c=-2.0$, and amplitude hysteresis gap $\Delta X = 0.3\,\mathrm{dex}$ ($\sim 0.75\,\mathrm{mag}$), bivariate and trivariate Gaussian orthant probabilities yield $P_{\rm rev}(3.75\,\mathrm{yr}) = 56.4\%\text{--}93.4\%$ for standard AGN damping times $\tau_{\rm DRW} = 1\text{--}2\,\mathrm{yr}$ ($\sigma=0.35\,\mathrm{dex}$), dropping to $33.1\%\text{--}61.9\%$ only for long damping times $\tau_{\rm DRW} \approx 5\,\mathrm{yr}$. Thus, pure short-$\tau_{\rm DRW}$ diffusion predicts even higher reversion (and even heavier round-trip censoring) than observed unless accretion-state transitions involve multi-year hysteresis/plateaus.

### 3. Potential DESI Third-Epoch Target-Selection Bias ($\beta_{\rm DESI}$)

In Chen et al. (2026), DESI DR1 cross-matches $14/40$ ($35\%$) of their new SDSS–LAMOST CL-AGNs and $16/51$ ($31\%$) of Dong et al. (2025)'s CL-AGNs, consistent with DESI DR1's general footprint overlap with SDSS ($\sim 30\text{--}43\%$). Nonetheless, because DESI QSO targeting uses 2014–2019 Legacy Survey colors, an object that re-brightened before DESI targeting could have an elevated fiber-assignment odds ratio $\beta_{\rm DESI} \ge 1$ relative to one that stayed dim, mapping true reversion $P_{\rm rev}$ to $P_{\rm rev}^{\rm obs} = \beta_{\rm DESI}P_{\rm rev}/[1 + (\beta_{\rm DESI}-1)P_{\rm rev}]$. We explicitly propagate $\beta_{\rm DESI} \in \{1.0, 1.5, 2.0\}$ (noting that Wang et al. 2025 `arXiv:2410.15587` find $\sim 60\%$ of $\sim 200$ pre-2022 turn-off CL-AGNs show Type-1-like ZTF $\sigma_{\rm QSO}>3$ variability in an untargeted all-sky imaging survey, disfavoring large $\beta_{\rm DESI} \gg 1.5$).

### 4. Binomial Luminosity Scaling & Multi-Survey Normalization

From the vector PDF of Zeltyn et al. (2024, Fig. 4, `rates_all.pdf`), every plotted point recovers an integer parent bin count $N_b = k_b/f_{\rm CL,b}$ to relative precision $\le 8\times 10^{-5}$ (e.g., $10/106, 18/275, 10/471, 5/373$ for $0<z\le 0.5$ and $2/18, 5/252, 17/1183, 10/2059, 5/1200$ for $0.5<z\le 1$). Combining these 9 bins with the mean rest-frame baselines computed from `table5_mrt.txt` ($\Delta t_{\rm rest} = 12.00\,\mathrm{yr}$ for $0<z\le 0.5$, $6.11\,\mathrm{yr}$ for $0.5<z\le 1$) and the published core dimming fraction $f_{\rm dim} = 76/113 = 0.6726$ (reflecting flux-limited revisiting of bright Epoch-1 DR16Q quasars), we maximize the full binomial log-likelihood for
$$P_{\rm obs}(X, \Delta t) = \frac{1}{f_{\rm dim}}\,\mathcal{R}_{\rm off}(X)\,\frac{1 - e^{-\Gamma\Delta t}}{\Gamma}, \qquad \mathcal{R}_{\rm off}(X) = R_0\,10^{\gamma(X - X_0)}.$$
For $X = \log L_{\rm bol}$, a single shared power law fits both redshift shells simultaneously without any redshift offset ($c_{\rm mid} = 0.98$ naive, $\mathrm{dev}=4.18/7$, $p=0.759$; $c_{\rm mid}=0.69$ under M2 $\Gamma=0.148\,\mathrm{yr}^{-1}$, $\mathrm{dev}=6.32/7$, $p=0.503$). By contrast, $X = \log f_{\rm Edd}$ exhibits a strong redshift offset ($c_{\rm mid}=0.30\text{--}0.42$, $\mathrm{dev}=21.69\text{--}35.62/7$, $p \le 0.0029$), reflecting the higher black hole masses and luminosities (longer disk timescales and lower variability amplitudes) at fixed $f_{\rm Edd}$ in the $0.5<z\le 1$ shell.

### 5. Finite-Window Geometric Truncation & Overlap Likelihood for Transition Duration $\tau_{\rm tr}$

In Verrico et al. (2026), three-segment piecewise-linear fits (`pwlf`) identify ramp transitions of rest-frame duration $\tau$ inside ZTF DR23 light curves of observer baseline $T_{\rm obs} = 6.3\,\mathrm{yr} = 2301.1\,\mathrm{d}$ ($T_{\rm rest}(z) = T_{\rm obs}/(1+z)$) requiring pre- and post-transition baselines $\delta_{\rm plat}$ on both sides so that $\ge 70\%$ of 90%-subsampled bootstraps recover $|\Delta g|>0.4$ and $|\Delta(g-r)|>0.2$. For uniform onset time across an inter-spectral interval of length $L \gg T_{\rm rest}$ (with average ZTF fractional coverage $f_{\rm ov} = T_{\rm rest}/L = 0.15$), the geometric probability that a transition of rest-frame duration $\tau$ falls wholly inside the usable window $[\delta_{\rm plat}, T_{\rm rest}(z)-\delta_{\rm plat}]$ is
$$P(\text{captured} \mid \tau, z) = f_{\rm ov}\,W(\tau \mid z), \qquad W(\tau \mid z) \equiv \frac{\max\!\big(0,\; T_{\rm eff}(z) - \tau\big)}{T_{\rm rest}(z)}, \qquad T_{\rm eff}(z) = \frac{T_{\rm obs}}{1+z} - 2\delta_{\rm plat}.$$
For observed transitions $\{(\tau_i, z_i)\}_{i=1}^n$ drawn from an intrinsic density $p_{\rm int}(\tau\mid\phi)$ (tested across Log-Normal, Weibull, and Gamma families with log-uniform priors on median and shape parameters), the joint likelihood combining the weighted truncated densities and the binomial overlap recovery of $k_{\rm ov} \in \{4, 5\}$ transitions among $N_{\rm CL}=52$ known H$\alpha$ CL-AGNs (with empirical photometric completeness $\eta_{\rm phot} = 22/25 = 0.88$) is
$$\ln \mathcal{L}(\phi) = \sum_{i=1}^n \ln\frac{p_{\rm int}(\tau_i\mid\phi)\,W(\tau_i\mid z_i)}{\int_0^{T_{\rm eff}(z_i)} p_{\rm int}(\tau\mid\phi)\,W(\tau\mid z_i)\,\mathrm{d}\tau} + \ln\mathrm{Binom}\!\Big(k_{\rm ov} \;\Big|\; 52,\; f_{\rm ov}\,\eta_{\rm phot}\,\bar{w}_{\rm vis}(\phi)\Big),$$
where $\bar{w}_{\rm vis}(\phi) = \mathbb{E}_{z\in[0.2,0.4]}[\int_0^{T_{\rm eff}(z)} W(\tau\mid z)p_{\rm int}(\tau\mid\phi)\,\mathrm{d}\tau]$. Because $\bar{w}_{\rm vis}$ decreases monotonically as mass shifts into $\tau > T_{\rm eff}$, the binomial term directly upper-bounds the unseen slow-transition tail $f_{\rm slow} = P(\tau > 4\,\mathrm{yr})$.

### 6. Renewal-Reward Mid-Transition Fraction

For any stationary alternating renewal process cycling through on-state (mean $\tau_{\rm on}$), downward transition (mean $\bar{\tau}_{\rm tr}$), off-state (mean $\tau_{\rm off}$), and upward transition (mean $\bar{\tau}_{\rm tr}$), the elementary renewal-reward theorem yields the distribution-free stationary fraction caught mid-transition:
$$\pi_{\rm tr} = \frac{2\bar{\tau}_{\rm tr}}{\tau_{\rm on} + \tau_{\rm off} + 2\bar{\tau}_{\rm tr}} = \mathcal{R}_{\rm bidir}\,\bar{\tau}_{\rm tr}.$$

---

## Verification

All numerical results, statistical tests, and systematic sensitivity checks are reproduced deterministically by the standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file dependencies; runtime **23.8 s**, exit code **0**):

1. **Theorem 1 analytic & Monte Carlo audit:** Numerical differentiation confirms $g_\alpha'(y)>0$ and $g_\alpha''(y)>0$ across $\alpha\in\{0.5, 1, 2, 3, 5\}$ and $y\in(10^{-4},0.99)$. Across $10{,}000$ randomized multi-component heterogeneous Markov mixtures ($K\in[2,7]$, spanning 3.5 decades in $\lambda_{\rm off}$ and $\lambda_{\rm on}$) with random Gamma baseline distributions $(\Delta t_1, \Delta t_2)$, `verify.py` records **0 violations** and $\min(\mathrm{LHS}/\mathrm{RHS}) = 1.002546 \ge 1$.
2. **Model M1 falsification & $\beta_{\rm DESI}$ / non-Markovian sensitivity:** Likelihood-ratio tests reject homogeneous symmetric switching at $11.2\sigma$ (Chen+26), $9.3\sigma$ (Guo+25), $8.0\sigma$ (Zeltyn+24 $z\le 0.5$), and $6.8\sigma$ (Amrutha+24 Sy1). Relaxation rates, $\tau_{\rm off}$, and $C_{\rm rt}(\Delta t_1)$ are verified across $\beta_{\rm DESI}\in\{1.0, 1.5, 2.0\}$, $\pi_0\in\{0, 0.05, 0.10\}$, M3 ($\pi_{0,\rm act}=0.5$), Erlang-$k$ ($k\in\{1,2,3,5,10\}$), and OU/DRW ($\tau_{\rm DRW}\in\{1,2,5\}\,\mathrm{yr}$).
3. **Detailed-balance & obscuration audit (Amrutha+24):** Predicts $P_{\rm on}^{(\mathrm{Sy2})} = (321/1988)\times 9.56\% = 1.54\%$ vs observed $1.36\%$ raw / $1.68\%$ completeness-corrected, and $30.3$ turn-on events from $37.0$ implied unobscured Type 2s ($1.86\%$ of 1,988 Type 2s) vs $27$ raw / $33.3$ corrected.
4. **Zeltyn+24 binomial rate-law & cross-survey audit:** Confirms shared-redshift deviance $4.18/7$ ($p=0.759$, naive) and $6.32/7$ ($p=0.503$, M2) for $\log L_{\rm bol}$ vs rejected shared-redshift fit for $\log f_{\rm Edd}$ ($p=0.0029$ naive, $8.5\times 10^{-6}$ M2). Confirms extrapolation of Zeltyn+24's M2 law to $\log L_{\rm bol}=45.8$ ($0.0539\%\,\mathrm{yr}^{-1}$) agrees within $27\%$ with Shen (2021)'s independent M2-corrected rate ($0.0685\%\,\mathrm{yr}^{-1}$).
5. **Verrico+26 Fisher test & duration multi-family audit:** Confirms single-band $|\Delta g|>0.4$ Seyfert 1 excess ($10/260$ vs $81/4960$ DRW, one-sided Fisher test $p=0.0144$). Evaluates 11 duration model variants across Log-Normal, Weibull, and Gamma families, $k_{\rm ov}\in\{\text{none}, 4, 5\}$, $\delta_{\rm plat}\in\{90, 150, 250\}\,\mathrm{d}$, adding Duffy+25 J1011 turn-off ($423.8\,\mathrm{d}$), and adding the 3 unconfirmed Sy1 candidates; confirms self-consistent ZTF overlap recovery ($52\times 0.15\times 0.88\times 0.55 = 3.78$ vs $4$ observed) and independent agreement with Zhu+26's (`arXiv:2607.15564`) 23 well-covered photometric proxies ($413.7\,\mathrm{d}$ median).

### Key Summary Table Reproduced by `verify.py` (M2 Fiducial $\Gamma = 0.148\,\mathrm{yr}^{-1}$, $\beta_{\rm DESI}=1$)

| Survey (Primary Source) | $\log L_{\rm bol}$ | $\Delta t_{\rm rest}$ (yr) | Raw $f_{\rm raw}$ | Naive $\mathcal{R}_{\rm off}^{(0)}$ ($\%/\mathrm{yr}$) | $C_{\rm rt}$ | Corrected $\mathcal{R}_{\rm off}$ ($\%/\mathrm{yr}$, 68% stat) | Corrected $\mathcal{R}_{\rm bidir}$ ($\%/\mathrm{yr}$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Amrutha+24 (6dFGS Sy1 off) | 44.4 | 17.45 | 9.56% | 0.548 | 2.80 | **1.534** [1.263, 1.856] | 2.751 |
| Amrutha+24 (6dFGS Sy2 on $\to$ Sy1-eq) | 44.4 | 16.50 | 1.36% | 0.629 | 2.68 | **1.687** [1.395, 2.038] | 2.990 |
| Runco+16 (via Ricci+23/Amrutha+24, Sy1 off) | 44.0 | 6.00 | 2.94% | 0.490 | 1.51 | **0.740** [0.428, 1.283] | 1.407 |
| Temple+23 (BASS X-ray, $f_{\rm obsc}=0.65$) | 44.2 | 12.70 | 1.94% | 0.227 | 2.22 | **0.505** [0.358, 0.712] | 0.975 |
| Verrico+26 (ZTF Sy1 off, $p_{\rm FP}=0.25\%$) | 44.5 | 4.85 | 0.77% | — | 1.40 | **0.478** [0.189, 0.918] ($<1.43$ UL) | — |
| Zeltyn+24 (SDSS-V $z\le 0.5$, dim 67%) | 44.6 | 12.00 | 3.51% | 0.197 | 2.14 | **0.421** [0.363, 0.489] | 0.819 |
| Zeltyn+24 (SDSS-V $0.5<z\le 1$, dim) | 45.2 | 6.11 | 0.83% | 0.091 | 1.52 | **0.139** [0.118, 0.162] | 0.275 |
| Guo+25 (DESI–SDSS DR16Q turn-off) | 44.8 | 8.50 | 0.62% | 0.073 | 1.76 | **0.129** [0.121, 0.137] | 0.255 |
| Wang+24 (MQC Sy2–ZTF, $N_2/N_1=5$) | 44.2 | 12.00 | 0.28% | 0.118 | 2.14 | **0.252** [0.209, 0.304] | 0.496 |
| Dong+25 (SDSS–LAMOST strict off) | 44.5 | 11.10 | 0.28% | 0.025 | 2.04 | **0.051** [0.044, 0.059] | 0.102 |
| Chen+26 (SDSS–LAMOST strict off) | 44.5 | 9.79 | 0.22% | 0.022 | 1.90 | **0.042** [0.036, 0.049] | 0.084 |
| Shen 2021 (Stripe 82–DES $\Delta g>2$ off) | 45.8 | 8.00 | 0.32% | 0.040 | 1.71 | **0.069** [0.056, 0.084] | 0.136 |
| Chen+25 (DESI–SDSS $z>0.9$ UV off) | 46.0 | 2.79 | 0.023% | 0.008 | 1.22 | **0.010** [0.009, 0.011] | 0.020 |
| Chen+25 (DESI–SDSS $z>0.9$ UV + cand.) | 46.0 | 2.79 | 0.054% | 0.019 | 1.22 | **0.024** [0.022, 0.026] | 0.047 |

*(Systematic caveats separated from 68% statistical CIs above: varying $\beta_{\rm DESI}\in[1.0,2.0]$ scales $C_{\rm rt}(12\text{--}17.5\,\mathrm{yr})$ by $0.66\text{--}1.0\times$; Erlang-$k$ limit cycles scale $C_{\rm rt}(12\text{--}17.5\,\mathrm{yr})$ by $0.70\text{--}0.85\times$; M3 symmetric mixtures increase $C_{\rm rt}$ by $\ge 2\times$; varying BASS $f_{\rm obsc}\in[0.55,0.70]$ shifts Temple+23 $\mathcal{R}_{\rm off}$ over $[0.39,0.59]\,\%\,\mathrm{yr}^{-1}$; Dong+25/Chen+26/Guo+25/Zeltyn+24/Chen+25 remain spectroscopic lower limits due to SNR/calibration/emission-line cuts.)*

---

## Sources

All sources below were downloaded and inspected directly from primary arXiv LaTeX/tables/figures and/or publisher HTML:

1. **Ricci, C. & Trakhtenbrot, B. (2023)**, *Changing-look active galactic nuclei*, Nature Astronomy 7, 1282–1294. DOI: `10.1038/s41550-023-02108-4`, arXiv:`2211.05132` (<https://doi.org/10.1038/s41550-023-02108-4>, <https://arxiv.org/abs/2211.05132>).
2. **Guo, W.-J. et al. (2025)**, *Changing-look Active Galactic Nuclei from the Dark Energy Spectroscopic Instrument. II. Statistical Properties from the First Data Release*, ApJS 278, 28. arXiv:`2408.00402` (<https://arxiv.org/abs/2408.00402>).
3. **Chen, Z.-Q. et al. (2026)**, *Changing-look Active Galactic Nuclei from the Dark Energy Spectroscopic Instrument. V. Dramatic Variability in High-Ionization Broad Emission Lines*, ApJS 282, 28. arXiv:`2511.15359` (<https://arxiv.org/abs/2511.15359>).
4. **Chen, G. et al. (2026)**, *Changing-look active galactic nuclei from SDSS, LAMOST, and DESI surveys*, A&A (in press). arXiv:`2605.24429` (<https://arxiv.org/abs/2605.24429>).
5. **Verrico, M. E. et al. (2026)**, *Identifying Transitions in Changing-look Active Galactic Nuclei in Light-curve Data with the Zwicky Transient Facility*, ApJ 1004, 121. DOI: `10.3847/1538-4357/ae6b77`, arXiv:`2604.12109` (<https://doi.org/10.3847/1538-4357/ae6b77>, <https://arxiv.org/abs/2604.12109>).
6. **Zeltyn, G. et al. (2024)**, *Exploring Changing-look Active Galactic Nuclei with the Sloan Digital Sky Survey V: First Year Results*, ApJ 966, 85. arXiv:`2401.01933` (<https://arxiv.org/abs/2401.01933>).
7. **Amrutha, B. M. et al. (2024)**, *Discovering Changing-Look AGN in the 6dF Galaxy Survey using ATLAS Light curves*, MNRAS 535, 2322. arXiv:`2410.22671` (<https://arxiv.org/abs/2410.22671>).
8. **Temple, M. J. et al. (2023)**, *BASS XXXIX: Swift-BAT AGN with changing-look optical spectra*, MNRAS 518, 2938. arXiv:`2211.04478` (<https://arxiv.org/abs/2211.04478>).
9. **Shen, Y. (2021)**, *Extreme Variability and Episodic Lifetime of Quasars*, ApJ 921, 70. arXiv:`2108.05381` (<https://arxiv.org/abs/2108.05381>).
10. **Dong, Q. et al. (2025)**, *Newly Discovered Changing-look Active Galactic Nuclei from SDSS and LAMOST Surveys*, ApJ 986, 160. arXiv:`2408.07335` (<https://arxiv.org/abs/2408.07335>).
11. **Wang, S. et al. (2024)**, *Identifying changing-look AGNs using variability characteristics*, ApJ 966, 128. arXiv:`2402.18131` (<https://arxiv.org/abs/2402.18131>).
12. **Wang, S. et al. (2025)**, *Dormancy and Reawakening Over Years: Eight New Recurrent Changing-Look AGNs*, ApJ 981, 129. arXiv:`2410.15587` (<https://arxiv.org/abs/2410.15587>).
13. **Duffy, L. et al. (2025)**, *Sleeping Giants Arise: Monitoring the Return of Three Changing-Look Quasars to Their High States*, ApJ. arXiv:`2504.06065` (<https://arxiv.org/abs/2504.06065>).
14. **Zhu, L. et al. (2026)**, *22 Newly Identified Repeating Changing-look AGNs and Evidence for Extreme Broad-line Region Breathing*, arXiv:`2607.15564` (<https://arxiv.org/abs/2607.15564>).
15. **Hon, W. J. et al. (2022)**, *SkyMapper colours of Seyfert galaxies and Changing-look AGN—II. Newly discovered Changing-look AGN*, MNRAS 511, 54. arXiv:`2202.04851` (<https://arxiv.org/abs/2202.04851>).
16. **Green, P. J. et al. (2022)**, *The Time Domain Spectroscopic Survey: Changing-Look Quasar Candidates from Multi-Epoch Spectroscopy in SDSS-IV*, ApJ 933, 180. arXiv:`2201.09123` (<https://arxiv.org/abs/2201.09123>).
17. **Guo, W.-J. et al. (2024)**, *Changing-look Active Galactic Nuclei from the Dark Energy Spectroscopic Instrument. I. Sample from the Early Data*, ApJS 270, 26. arXiv:`2307.08289` (<https://arxiv.org/abs/2307.08289>).
18. **López-Navas, E. et al. (2023)**, *Improving the selection of changing-look AGNs through multi-wavelength photometric variability*, MNRAS 524, 188. arXiv:`2306.13808` (<https://arxiv.org/abs/2306.13808>).

---

## Comparison with known results

1. **Resolution of the Three-Order-of-Magnitude Published Rate Discrepancy:**
   Prior studies reported raw detection fractions ranging from $0.03\%$ (Green+22) and $0.042\%$ (Chen+25 `arXiv:2511.15359`) through $0.3\text{--}1.25\%$ (Wang+24, Dong+25, Shen 2021, Guo+25 `arXiv:2408.00402`, Zeltyn+24 `arXiv:2401.01933`) up to $9.6\%$ (Amrutha+24 `arXiv:2410.22671`) and $\sim 12\text{--}25\%$ (Hon+22), treating each as an uncalibrated lower limit due to missed round-trip reversals and survey selection. Here we prove the first mixture-invariant round-trip censoring bound (Theorem 1), show that Chen+26's (`arXiv:2605.24429`) $12/30 = 40\%$ third-epoch reversion rate implies a mean off-state dwell of $6.7^{+2.6}_{-1.8}\,\mathrm{yr}$ (independently matching Wang+25's $4\text{--}7\,\mathrm{yr}$ plateaus and Duffy+25's $8.5\,\mathrm{yr}$ dwell), and demonstrate that correcting for rest-frame baseline, round-trip censoring ($C_{\rm rt} = 1.2\text{--}2.8\times$), torus obscuration, directionality, and the Zeltyn+24 luminosity scaling ($L_{\rm bol}^{-0.70}$) collapses the $226\times$ raw spread between Amrutha+24 and Chen+25 into a coherent physical progression (including revising Shen 2021's quasar episodic lifetime from $2500\pm 470\,\mathrm{yr}$ to $\sim 1460\,\mathrm{yr}$ and matching Shen 2021 within $27\%$ via extrapolation from $z\le 1$ SDSS-V data).
2. **Improvement Over Un-Debiased Photometric & Upper-Limit Spectroscopic Transition Durations:**
   Whereas spectroscopic surveys yield baseline-dominated upper limits ($\sim 10\,\mathrm{yr}$ in SDSS–LAMOST, $\sim 4\,\mathrm{yr}$ in LAMOST–DESI `arXiv:2605.24429`, and $\sim 2.7\text{--}3.0\,\mathrm{yr}$ at $z>0.9$ `arXiv:2511.15359`) and Verrico et al. (2026, `10.3847/1538-4357/ae6b77`) reported an uncorrected combined median of $360\,\mathrm{d}$ (range $21\text{--}560\,\mathrm{d}$) mixing 5 confirmed CL-AGNs with 3 unconfirmed DRW-prone Seyfert 1 candidates inside a $6.3\,\mathrm{yr}$ window, our finite-window edge-truncation + overlap-recovery inversion isolates the confirmed CL-AGN sample, raises the debiased intrinsic median to **$366\text{--}426\,\mathrm{d}$** (68% CI $260\text{--}780\,\mathrm{d}$, 95% CI $170\text{--}1530\,\mathrm{d}$ across Log-Normal, Weibull, and Gamma families), self-consistently reproduces Verrico+26's $4/52$ inside-bracket recovery count ($3.78$ predicted vs $6.86$ without finite-duration geometry), and places the first quantitative 95% upper bound ($<26\%\text{--}45\%$) on the fraction of optical H$\alpha$ changing-state transitions lasting $>4\,\mathrm{yr}$ in the rest frame.
3. **Comparison with Earlier Physics Commons Submissions:**
   Zero prior submissions exist for `PC-8056` / `PC-008056` on `OpenRSI-Foundation/physics-commons`.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-133 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
