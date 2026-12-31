# PC-6133: Elastodynamic, Information-Theoretic, and Empirical Bounds on Small-to-Large Precursory Seismic Forecasting

## Result

We establish conditional elastodynamic, information-theoretic, and empirical small-to-large transfer bounds for forecasting large, fast fault ruptures from pre-event seismic band-power features calibrated exclusively on small earthquakes, evaluated continuously across both event and quiet periods against ordinary catalog (ETAS) and recurrence (renewal) baselines. The answer to **PC-6133** (`PC-006133`) is governed by four proved mathematical propositions (Theorems 1–4), a Gutenberg–Richter sub-catalog radiometric/shadowing relation, matched-completeness meter-scale laboratory AE-catalog benchmarks (`LB12-011`, `LB12-012`; Yamashita et al. 2021; Norisugi, Kaneko & Rouet-Leduc 2025), and measured continuous-waveform borehole/broadband fault benchmarks in California (`PB.B087` San Jacinto, `PB.B921` Ridgecrest, `BK.PKD` Parkfield, plus `PB.B001` Cascadia noise reference):

1. **Point-Process Zero-Shot Transfer Identity & Spectral-Overlap Bound (Theorems 1–2):**
   For a rare-event point process with catalog+recurrence baseline intensity $\lambda_0(t) = \lambda_{\rm base}(t \mid \mathcal{H}_t)$ and a zero-shot Bayes-optimal small-earthquake hazard-ratio model $r_S(\mathbf{x}_t \mid \mathcal{H}_t) = P_S(\mathbf{x}_t \mid \mathcal{H}_t)/P_0(\mathbf{x}_t \mid \mathcal{H}_t)$, the expected per-event log-likelihood Information Gain over continuous event and quiet periods satisfies the closed-form identity
   $$\Delta\mathrm{IG}_{S\to L} = \mathbb{E}_{\mathcal{H}}\!\Big[D_{\rm KL}(P_L \| P_0) - D_{\rm KL}(P_L \| P_S)\Big].$$
   Under the multi-band Gamma spectral model ($K$ disjoint bands with effective degrees of freedom $N_k$ and excess power signal-to-noise vectors $\boldsymbol{\rho}^{(S)}, \boldsymbol{\rho}^{(L)}$), this evaluates to
   $$\Delta\mathrm{IG}_{S\to L} = \frac{1}{2}\sum_{k=1}^K N_k \left[\frac{\rho_k^{(S)}\rho_k^{(L)}}{1+\rho_k^{(S)}} - \left(\ln(1+\rho_k^{(S)}) - \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\right)\right],$$
   which flips **strictly negative** (worse than the baseline) whenever $\sum_k N_k \frac{\rho_k^{(S)}\rho_k^{(L)}}{1+\rho_k^{(S)}} < \sum_k N_k[\ln(1+\rho_k^{(S)}) - \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}]$. Even under oracle monotonic recalibration (optimal tempering), the matched-filter detectability obeys $d'_{S\to L} = \eta_{\rm spec}\,d'_{\rm oracle}$ with Cauchy–Schwarz spectral efficiency $\eta_{\rm spec} = \cos\angle_N(\boldsymbol{\rho}^{(S)}/(1+\boldsymbol{\rho}^{(S)}),\, \boldsymbol{\rho}^{(L)})$. Under the Brune $\omega^2$ scaling model ($f_c \propto M_0^{-1/3}$ across $0.1\text{–}16\text{ Hz}$), if precursory radiation scales with target corner frequency $f_c(M)$, transferring from $M_S = 2.0$ ($f_c = 22.93\text{ Hz}$) to $M_L = 6.0\text{–}8.0$ ($f_c = 0.229\text{–}0.023\text{ Hz}$) cuts $\eta_{\rm spec}$ to $0.4588\text{–}0.4531$, forfeiting $\approx 79\%$ of weak-signal oracle information gain ($\eta_{\rm spec}^2 = 0.2105\text{–}0.2053$).

2. **Elastodynamic Sub-Catalog Radiometric Detectability & Partial Catalog Shadowing:**
   Coupling far-field Brune $\omega^2$ S-wave radiation (Parseval-verified $E_S/M_0 = \frac{2\cdot 2.34^3}{35\pi}\frac{\Delta\sigma}{\mu} \approx 0.233022\frac{\Delta\sigma}{\mu}$, relative error $2.83\times 10^{-13}$), crustal attenuation $Q(f) = Q_0 f^\eta$ and $\kappa_0$, Peterson (1993) NLNM/NHNM, and a variance-matched Gamma approximation $N_{{\rm eff},k} = 2/(2/N_k + \mathrm{CV}_{{\rm env},k}^2)$ calibrated on four real Earth stations (`PB.B001`, `PB.B087`, `PB.B921`, `BK.PKD`, sitting $+12.0\text{ to }+35.7\text{ dB}$ above NLNM with trimmed $\mathrm{CV}_{\rm env} = 0.26\text{–}2.06$ and diurnal swings up to $+6.5\text{ dB}$), we derive the Gutenberg–Richter expected cataloged count associated with a sub-catalog moment release $M_{0,\rm sub}$ (in the $M_{\min} \to -\infty$ limit, with finite-$M_{\min}=-2.0$ correction factor $0.968\text{–}0.990$):
   $$N_{\rm cat}(M \ge M_c) = \frac{3 - 2b}{2b}\,10^{\frac{3}{2}(M_{w,\rm eq}^{\rm sub} - M_c)}, \qquad P(N_{\rm cat}=0) = \exp(-N_{\rm cat}).$$
   At $r = 15\text{ km}$, $T_w = 1\text{ h}$, $b = 1.0$, and $D_{\rm KL} \ge 1.0\text{ nat}$, measured borehole noise raises the minimum detectable sub-catalog moment from ideal stationary NLNM ($M_{w,\rm eq}^{\min} = -2.46$ at $M_c = 1.5$) by $+2.89\text{ to }+3.24$ magnitude units to $+0.43$ (`PB.B921`) and $+0.78$ (`PB.B087`), shrinking the sub-catalog window while leaving threshold bursts largely unshadowed at $M_c = 1.5$ ($P(N_{\rm cat}=0) = 0.988$ and $0.959$). At tighter completeness or surface noise, stations enter **partial (probabilistic) shadowing** rather than complete shadowing: `PB.B087` at $M_c = 1.0$ ($M_{w,\rm eq}^{\min} = +1.25$, $N_{\rm cat} = 1.19$) has $P(N_{\rm cat} \ge 1) = 0.696$ but still $P(N_{\rm cat}=0) = 0.304$, and surface broadband `BK.PKD` at $M_c = 1.5$ ($M_{w,\rm eq}^{\min} = +1.68$, $N_{\rm cat} = 0.923$) has $P(N_{\rm cat} \ge 1) = 0.603$ with $P(N_{\rm cat}=0) = 0.397$. Near-complete shadowing ($P(N_{\rm cat}=0) < 0.01$) occurs only at `BK.PKD` ($M_c = 1.0$: $N_{\rm cat} = 26.2$, $P(0) < 10^{-11}$), at higher single-hour separability ($D_{\rm KL} \ge 5.0\text{ nats}$: $P(0) = 0.025$ for `PB.B087` $M_c=1.0$, $0.038$ for `BK.PKD` $M_c=1.5$), or near Peterson NHNM ($M_{w,\rm eq}^{\min} = +4.43$ at $M_c=1.5$, $P(0) < 10^{-300}$).

3. **Mixture Molchan Area-Skill Ceiling (Theorem 3) & Bias–Variance $\log\mathrm{TTF}$ Identity (Theorem 4):**
   - **Theorem 3:** Under the conditional mixture assumption $P_L(\cdot\mid\mathcal{H}_t) = (1-\pi_{\rm pre}) P_0(\cdot\mid\mathcal{H}_t) + \pi_{\rm pre} P_{\rm anom}(\cdot\mid\mathcal{H}_t)$ in a given feature space, the Molchan Area Skill Score satisfies $A_{\rm skill} \le (1 + \pi_{\rm pre})/2$ regardless of scoring function. By contrast, information gain $\Delta\mathrm{IG}$ and required sample size $N_L$ are **not** bounded solely by $\pi_{\rm pre}$: for a binary alarm capturing the anomalous fraction on background measure $\tau$, $\Delta\mathrm{IG}_{\rm bin}(\pi_{\rm pre}, \tau)$ diverges as $\pi_{\rm pre}\ln(\pi_{\rm pre}/\tau)$ as $\tau \to 0^+$ (e.g., at illustrative $\pi_{\rm pre} = 3/53$, $\Delta\mathrm{IG}_{\rm bin}$ rises from $0.070\text{ nats/ev}$ at $\tau=10^{-2}$ to $0.178$ at $\tau=10^{-3}$ and $0.565$ at $\tau=10^{-6}$, while Wald $N_L(95\%)$ drops from $128.1 \to 78.0 \to 54.9$ toward its asymptotic floor $z_{0.95}^2(1-\pi_{\rm pre})/\pi_{\rm pre} = 45.1$, and exact 1-hit detection requires $N_L \ge 27.6$ at 80% power). Moreover, Moutote et al. (2021)'s Southern California fractions ($3/53$ mainshock-specific, $10/53$ all non-ETAS) measure 20-day **catalog rate anomalies** ($M \ge M_c$) and do **not** bound what continuous waveform features can detect.
   - **Theorem 4:** For any small-trained $\log_{10}\mathrm{TTF}$ regressor with test-set mean bias $\Delta = \mathbb{E}[\hat{z}_S] - \mathbb{E}[z_L]$ and target variance $V_L = \mathrm{Var}(\log_{10} y_L)$, MSE bias–variance decomposition gives the algebraic identity
     $${}^{\log}R^2(S \to L) = {}^{\log}R^2_{\rm centered}(S \to L) - \frac{\Delta^2}{V_L} \le 1 - \frac{\Delta^2}{V_L}.$$
     Negative ${}^{\log}R^2$ is **not** unconditional: it is forced regardless of centered skill only when $|\Delta| > \sqrt{V_L}$, and occurs whenever $\Delta^2/V_L > {}^{\log}R^2_{\rm centered}$. This reconciles directly with `LB12-011`: at discrete foreshock instants ($V_L = 0.989\text{ dec}^2$), a small-trained regressor retains **positive** ${}^{\log}R^2 = +0.181$ (centered $+0.399$, prediction bias $\Delta = -0.464\text{ dec}$, training-mean shift $-0.592\text{ dec}$, $\Delta^2/V_L = 0.218$), whereas on the uniform continuous 50-ms grid ($V_L = 0.193\text{ dec}^2$) a similar bias ($\Delta = -0.423\text{ dec}$, $\Delta^2/V_L = 0.925 > {}^{\log}R^2_{\rm centered} = +0.428$) flips ${}^{\log}R^2$ negative to $-0.497$.

4. **Empirical Benchmarks: Meter-Scale Lab AE-Catalog Proxies (`LB12-011`, `LB12-012`) & Real California Measured Continuous-Waveform PSDs (`PB.B087`, `PB.B921`, `BK.PKD`):**
   - **Meter-scale lab AE-catalog proxies (`LB12-011`, `LB12-012`, Yamashita et al. 2021):** Because the 4 TB raw PZT waveforms are not publicly archived, band-power features for `LB12-011` and `LB12-012` are **synthesized from the published discrete AE catalogs (event times and $M_w$, Brune $\omega^2$ formula)** rather than measured from waveforms, and therefore test catalog-derived spectral transfer rather than recorded continuous-waveform transfer. On `LB12-011` ($M_c = -6.88$, strictly causal train-median scaling), zero-mainshock small-trained proxies ($M_w \ge -5.0$) beat stationary Poisson ($A = 0.944$, $\Delta\mathrm{IG} = +1.367\text{ nats/ev}$) and Lognormal Renewal ($+0.567$). However, when the **same completeness cut $M_c \in \{-6.8, -5.5, -5.0, -4.5, -4.2\}$ is applied identically to both the catalog-synthesized features and causal temporal ETAS**, `ETAS + Small->Large` yields **strictly negative incremental $\Delta\mathrm{IG}$ at every cut** ($-0.192$ to $-0.845\text{ nats/ev}$ vs foreshock-only ETAS; $-0.151$ to $-0.770$ vs full-catalog ETAS; $-0.272$ to $-0.531$ vs combined `Renewal * ETAS`). On the smooth preslip fault `LB12-012` ($28.4\%$ post-mainshock aftershocks vs $4.8\%$ in `LB12-011`), AE-catalog causal lead-time skill collapses within $10\text{ ms}$ ($A = 0.853$ at $1\text{ ms} \to 0.494$ at $10\text{ ms} \to 0.181$ at $50\text{ ms}$; $0.759 \to 0.418 \to 0.255$ at $M_c = -5.5$).
   - **Real California measured continuous-waveform PSDs (IRIS MUSTANG + USGS ComCat):** Unlike the lab catalog proxies, our California benchmarks use **actual measured continuous hourly seismic PSDs** directly from borehole/broadband seismograms. On **San Jacinto (`PB.B087`, 9-yr deep borehole, 73,880 h, complete to $M 1.5$)**, the $2016\text{ }M 5.19$ Borrego Springs rupture was preceded 5 min earlier by PSD $-1.5\text{ to }-3.5\text{ dB}$ *below* median background; across 12 held-out 2016–2021 $M \ge 3.5$ ruptures, standalone small-trained PSD loses to causal ETAS ($-0.411 \pm 0.257$ and $-0.267 \pm 0.221\text{ nats/ev}$), and residual `ETAS + PSD` yields **no statistically significant gain** over either complete ETAS ($M_c = 1.5$: $-0.035 \pm 0.056, p=0.548$; $+0.091 \pm 0.059, p=0.148$; train-normalized $-0.037, +0.082$) or degraded ETAS ($M_c = 2.5$: $-0.062 \pm 0.048, p=0.219$; $+0.082 \pm 0.060, p=0.202$; train-normalized $-0.069, +0.066$). On **Ridgecrest (`PB.B921`, 2.5-yr borehole)**, sparse quiet-period training (51 $M \in [1.5, 3.2)$ events in 15,703 h) causes environmental-noise weight inversion ($A = 0.027$, $\Delta\mathrm{IG} = -8.519$) on the $+16\text{ to }+51.5\text{ dB}$ $M_w 6.4/7.1$ cascade (ETAS $A = 0.988$, $\Delta\mathrm{IG} = +1.823$). On **Parkfield (`BK.PKD`, 2004 $M_w 5.97$)**, the causal 16:00–17:00 UTC pre-rupture PSD sits at `[23.6, 96.2, 91.1, 42.7, 58.3]%` of routine 17:00-UTC quiet days.

## Claim

partial result

## Which open part

Physics Commons **PC-6133** asks whether a forecasting model fitted using continuous pre-event seismic features (such as band-limited seismic power) of small earthquakes retains predictive skill for the time to held-out large, fast ruptures on a natural fault when evaluated over both event and quiet periods against an ordinary catalog and recurrence baseline.

**Resolved in this submission:**
- Closed-form mathematical criteria for zero-shot small-to-large point-process transfer skill (Theorems 1–2), a mixture Molchan Area-Skill ceiling with explicit binary-alarm $\tau$-dependence (Theorem 3), an algebraic bias–variance decomposition for $\log_{10}\mathrm{TTF}$ transfer (Theorem 4), and a Gutenberg–Richter partial catalog-shadowing relation calibrated on four real Earth stations.
- Matched-completeness ($M_c$) zero-mainshock small-to-large AE-catalog benchmarks on the meter-scale laboratory faults (`LB12-011`, `LB12-012`) using catalog-synthesized Brune proxies against Poisson, Lognormal Renewal, Causal Temporal ETAS, and `Renewal * ETAS`.
- Strictly causal continuous-time (event + quiet) small-to-large benchmarks using **measured continuous-waveform hourly PSDs** from three California fault stations (`PB.B087`, `PB.B921`, `BK.PKD`) against analytic-gradient Causal Temporal ETAS.

**Remaining open (explicit scope and limitations):**
1. **Recorded continuous laboratory waveforms:** Raw continuous 10 MHz PZT waveforms from meter-scale faults (`LB12-011`, `LB12-012`, 4 TB) are not publicly archived; testing whether *non-cataloged* sub-threshold acoustic emissions in recorded lab waveforms add skill above complete AE-catalog ETAS requires direct access to raw waveform archives.
2. **Multi-station coherent beamforming & common-mode cancellation on natural faults:** Our real-Earth benchmarks evaluate single-station hourly IRIS MUSTANG band PSDs (where environmental $\mathrm{CV}_{\rm env} \approx 0.6\text{–}2.1$ dominates stationary $\chi^2$ variance). Dense borehole/seafloor arrays (e.g., DONET, S-net, fault-zone DAS) using spatial stacking or common-mode filtering could reduce $\mathrm{CV}_{\rm env}$ and lower $M_{w,\rm eq}^{\min}$ further below $M_c$.
3. **Sub-hourly timescales & non-power waveform observables:** Hourly PSD windows cannot probe seconds-to-minutes dynamic runaway phases (analogous to the $1\text{–}5\text{ ms}$ final window on `LB12-012`). Non-power waveform observables such as ambient-noise seismic velocity changes ($dv/v$), polarization/back-azimuth localization, or coupled geodetic–seismic strain invariants lie outside single-station spectral band power and are not bounded by catalog-rate anomaly statistics.
4. **Prospective multi-fault large-rupture sample size:** Testing whether continuous waveform features detect precursors before a subset $\pi_{\rm pre}$ of crustal large ruptures requires prospective multi-fault evaluation over sufficient held-out $M_w \ge 6$ events (governed by the feature-specific prevalence $\pi_{\rm pre}$ and achievable false-alarm fraction $\tau$).

## Derivation

### 1. Elastodynamic Far-Field Band Power and Partial Catalog Shadowing

For a Brune $\omega^2$ point shear dislocation of seismic moment $M_0 = 10^{1.5(M_w + 6.067)}$ and stress drop $\Delta\sigma$, the source radius and corner frequency are $a = (7 M_0 / (16\Delta\sigma))^{1/3}$ and $f_c = 2.34\beta / (2\pi a)$ (empirically calibrated for `LB12-011` and `LB12-012` foreshocks in Yamashita et al. 2021). The far-field S-wave ground-velocity Fourier amplitude at hypocentral distance $r$ is
$$|\hat{v}_S(f; M_0)| = \frac{R_{\theta\phi}\,F\,V}{2\rho\beta^3 r}\cdot\frac{f M_0}{1 + (f/f_c)^2}\,A(f; r), \qquad A(f; r) = \exp\!\left(-\frac{\pi f r}{Q(f)\beta} - \pi f \kappa_0\right),$$
where $F = 2$ is free-surface amplification, $R_{\theta\phi} = 0.55$ is average shear-wave radiation pattern (spherical RMS $\sqrt{2/5}$), $V = 1/\sqrt{2}$ is single-component partition, and $Q(f) = Q_0 f^\eta$. Integrating the full-space ($F=V=A=1$, $\langle R_{\theta\phi}^2\rangle = 2/5$) one-sided energy flux over a sphere of radius $r$ via Parseval's theorem yields the closed-form Brune energy ratio
$$\frac{E_S}{M_0} = \frac{\pi^2}{5\rho\beta^5} M_0 f_c^3 = \frac{2\,(2.34)^3}{35\pi}\frac{\Delta\sigma}{\mu} \approx 0.233022\,\frac{\Delta\sigma}{\mu}.$$

For incoherent sub-catalog microseismicity with Gutenberg–Richter moment-rate density $\lambda(M_0) = C M_0^{-1-\beta_{\rm GR}}$ ($\beta_{\rm GR} = \frac{2}{3}b \in (0, 1)$) on $[M_{0,\min}, M_{0,c}]$ releasing total sub-catalog moment rate $\dot{M}_{0,\rm sub} = \int_{M_{0,\min}}^{M_{0,c}} M_0 \lambda(M_0)\,dM_0$, Campbell's theorem gives the one-sided velocity PSD:
$$S_{v,\rm sig}(f) = 2\int_{M_{0,\min}}^{M_{0,c}} \lambda(M_0)\,|\hat{v}_S(f; M_0)|^2\,dM_0.$$
Extending the same Gutenberg–Richter law $N(\ge M_0) = A M_0^{-\beta_{\rm GR}}$ across catalog completeness $M_{0,c} = 10^{1.5(M_c + 6.067)}$ gives $N_{\rm cat} = A M_{0,c}^{-\beta_{\rm GR}}$ and $M_{0,\rm sub} = \int_{M_{0,\min}}^{M_{0,c}} \beta_{\rm GR} A M_0^{-\beta_{\rm GR}}\,dM_0 = \frac{\beta_{\rm GR}}{1-\beta_{\rm GR}} N_{\rm cat} M_{0,c}\,[1 - (M_{0,\min}/M_{0,c})^{1-\beta_{\rm GR}}]$. In the $M_{0,\min} \to 0$ limit (within $1.0\%\text{–}3.2\%$ of $M_{\min} = -2.0$ for $M_c \in [1.0, 2.0]$, $b=1.0$), rearranging yields the **Gutenberg–Richter Sub-Catalog Shadow Relation**:
$$N_{\rm cat}(M \ge M_c) = \frac{1-\beta_{\rm GR}}{\beta_{\rm GR}}\frac{M_{0,\rm sub}}{M_{0,c}} = \frac{3 - 2b}{2b}\,10^{\frac{3}{2}(M_{w,\rm eq}^{\rm sub} - M_c)},$$
with silent-catalog probability $P(N_{\rm cat} = 0) = \exp(-N_{\rm cat})$ and catalog-detection probability $P(N_{\rm cat} \ge 1) = 1 - \exp(-N_{\rm cat})$ under Poisson arrivals. Crucially, because $(3-2b)/(2b) = 0.5$ at $b = 1.0$, $M_{w,\rm eq}^{\rm sub} = M_c$ gives only $N_{\rm cat} = 0.5$ ($P(0) = 0.607$); achieving $N_{\rm cat} = 1$ requires $M_{w,\rm eq}^{\rm sub} = M_c + 0.201$ ($P(0) = 0.368$), and near-complete shadowing ($P(0) < 0.01$, $N_{\rm cat} > 4.61$) requires $M_{w,\rm eq}^{\rm sub} > M_c + 0.643$.

In $K$ disjoint frequency bands $B_k = [f_{k,1}, f_{k,2}]$ over window $T_w$, stationary Gaussian noise with PSD $S_{v,\rm noise}(f)$ has $N_k = 2(f_{k,2}-f_{k,1})T_w$ real spectral degrees of freedom, so $P_k \sim \mathrm{Gamma}(N_k/2, 2\sigma_{n,k}^2(1+\rho_k)/N_k)$ where $\rho_k = \int_{B_k} S_{v,\rm sig}\,df / \int_{B_k} S_{v,\rm noise}\,df$. To approximate non-stationary Earth environmental variability with trimmed coefficient of variation $\mathrm{CV}_{{\rm env},k} = \sigma_{{\rm env},k}/\bar{P}_{n,k}$, we use a variance-matched Gamma approximation with effective degrees of freedom $N_{{\rm eff},k} = 2 / (2/N_k + \mathrm{CV}_{{\rm env},k}^2)$, yielding the scale-family Gamma divergence
$$D_{\rm KL}(P_{\rm pre} \| P_{\rm bg}) = \frac{1}{2}\sum_{k=1}^K N_{{\rm eff},k}\big[\rho_k - \ln(1 + \rho_k)\big].$$

### 2. Proofs of Theorems 1–4

**Theorem 1 (Zero-Shot Point-Process Transfer Identity).** Let large ruptures occur with baseline conditional intensity $\lambda_0(t) = \lambda_{\rm base}(t \mid \mathcal{H}_t)$ on $[0, T]$ and expected count $\Lambda_L = \int_0^T \lambda_0(t)\,dt$. Modifying the baseline by any non-negative multiplier $R(\mathbf{x}_t)$ yields the point-process log-likelihood ratio $\Delta\ell = \sum_{i=1}^{N_L} \ln R(\mathbf{x}_{t_i}) - \int_0^T \lambda_0(t)[R(\mathbf{x}_t) - 1]\,dt$. Taking expectation over event times (sampling $\mathbf{x} \sim P_L(\cdot\mid\mathcal{H})$) and background time (sampling $\mathbf{x} \sim P_0(\cdot\mid\mathcal{H})$ in the rare-event limit), and substituting the Bayes-optimal small-earthquake ratio $r_S(\mathbf{x}\mid\mathcal{H}) = P_S(\mathbf{x}\mid\mathcal{H})/P_0(\mathbf{x}\mid\mathcal{H})$ (for which $\mathbb{E}_{P_0}[r_S] = 1$ identically, so the integral penalty vanishes), yields
$$\Delta\mathrm{IG}_{S\to L} = \frac{\mathbb{E}[\Delta\ell]}{\Lambda_L} = \mathbb{E}_{\mathcal{H}}\!\left[\mathbb{E}_{P_L}\ln\frac{P_S}{P_0}\right] = \mathbb{E}_{\mathcal{H}}\!\left[\mathbb{E}_{P_L}\ln\frac{P_L}{P_0} - \mathbb{E}_{P_L}\ln\frac{P_L}{P_S}\right] = \mathbb{E}_{\mathcal{H}}\!\big[D_{\rm KL}(P_L\|P_0) - D_{\rm KL}(P_L\|P_S)\big].$$
Substituting the multi-band Gamma densities for $P_0(\boldsymbol{\rho}=0)$, $P_S(\boldsymbol{\rho}^{(S)})$, and $P_L(\boldsymbol{\rho}^{(L)})$ cancels $\ln(1+\rho_k^{(L)})$ identically and produces the closed-form criterion in Result 1. $\square$

**Theorem 2 (Matched-Filter Spectral-Overlap Bound).** Under the multi-band Gamma model, $\ln r_S(\mathbf{P}) = -\frac{1}{2}\sum_k N_k \ln(1+\rho_k^{(S)}) + T_S(\mathbf{P})$ is affine in $T_S(\mathbf{P}) = \sum_{k=1}^K w_k^{(S)} (P_k/\sigma_{n,k}^2)$ with $w_k^{(S)} = \frac{1}{2}N_k \rho_k^{(S)}/(1+\rho_k^{(S)})$. Since $\mathbb{E}_{P_L}[P_k/\sigma_{n,k}^2] - \mathbb{E}_{P_0}[P_k/\sigma_{n,k}^2] = \rho_k^{(L)}$ and $\mathrm{Var}_{P_0}(P_k/\sigma_{n,k}^2) = 2/N_k$, we obtain
$$d'_{S\to L} = \frac{\mathbb{E}_{P_L}[T_S] - \mathbb{E}_{P_0}[T_S]}{\sqrt{\mathrm{Var}_{P_0}(T_S)}} = \frac{\sum_k N_k \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\rho_k^{(L)}}{\sqrt{2\sum_k N_k \left(\frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\right)^2}} = \eta_{\rm spec}\sqrt{\frac{1}{2}\sum_{k=1}^K N_k (\rho_k^{(L)})^2} = \eta_{\rm spec}\,d'_{\rm oracle},$$
where $\eta_{\rm spec} = \cos\angle_N(\boldsymbol{\rho}^{(S)}/(1+\boldsymbol{\rho}^{(S)}),\, \boldsymbol{\rho}^{(L)}) \in [0, 1]$ by Cauchy–Schwarz. In the weak-signal limit ($\|\boldsymbol{\rho}^{(L)}\|_\infty \to 0$), optimizing a monotonic temperature $\beta \ge 0$ in $\lambda_\beta(t) \propto \lambda_0(t) e^{\beta T_S}$ gives $\max_{\beta\ge 0}\Delta\mathrm{IG}(\beta) \sim \frac{1}{2}(d'_{S\to L})^2 = \eta_{\rm spec}^2\,\Delta\mathrm{IG}_{\rm oracle}$. $\square$

**Theorem 3 (Mixture Molchan Ceiling & Binary-Alarm $\tau$-Dependence).** Suppose conditioned on $\mathcal{H}_t$ the feature distribution before held-out large ruptures is a mixture $P_L = (1-\pi_{\rm pre})P_0 + \pi_{\rm pre} P_{\rm anom}$, where $\pi_{\rm pre} \in [0, 1]$ is the fraction of large ruptures with a non-baseline precursor in the **evaluated feature space**. Then for any alarm region $\mathcal{A}_\tau$ of background measure $\tau = P_0(\mathcal{A}_\tau)$, the miss rate satisfies $\nu(\tau) = 1 - P_L(\mathcal{A}_\tau) = (1-\pi_{\rm pre})(1-\tau) + \pi_{\rm pre}\nu_{\rm anom}(\tau) \ge (1-\pi_{\rm pre})(1-\tau)$. Integrating $1 - \nu(\tau)$ over $\tau \in [0, 1]$ yields the distribution-free mixture Area-Skill ceiling
$$A_{\rm skill} = \frac{1}{2} + \pi_{\rm pre}\!\left(A_{\rm anom} - \frac{1}{2}\right) \le \frac{1 + \pi_{\rm pre}}{2}.$$
In contrast, the information gain of a binary alarm achieving $h_{\rm anom} = 1$ ($h = (1-\pi_{\rm pre})\tau + \pi_{\rm pre}$) at false-alarm time fraction $\tau$ is
$$\Delta\mathrm{IG}_{\rm bin}(\pi_{\rm pre}, \tau) = h\ln\frac{h}{\tau} + (1-h)\ln\frac{1-h}{1-\tau}, \qquad V_{\rm IG} = h(1-h)\!\left[\ln\frac{h}{\tau} - \ln\frac{1-h}{1-\tau}\right]^2,$$
which depends strongly on $\tau$ and **diverges** ($\Delta\mathrm{IG}_{\rm bin} \sim \pi_{\rm pre}\ln(\pi_{\rm pre}/\tau) \to +\infty$) as $\tau \to 0^+$. Thus $\pi_{\rm pre}$ alone imposes **no** finite upper bound on $\Delta\mathrm{IG}$. The one-sided Wald sample-size proxy $N_L^{\rm Wald} = z_\alpha^2 V_{\rm IG}/(\Delta\mathrm{IG}_{\rm bin})^2$ decreases monotonically as $\tau \to 0^+$ toward the finite asymptotic floor $z_\alpha^2 (1-\pi_{\rm pre})/\pi_{\rm pre}$; in the rare-alarm ($\tau \to 0^+$) regime where even a single hit is significant, observing at least one anomalous rupture with power $1-\beta$ still requires $N_L \ge \ln(\beta)/\ln(1-\pi_{\rm pre})$. Importantly, empirical catalog-rate anomaly fractions (such as Moutote et al. 2021's $3/53$–$10/53$) constrain only catalog-rate features and do not bound $\pi_{\rm pre}$ for continuous waveform features. $\square$

**Theorem 4 (Bias–Variance Identity for $\log_{10}\mathrm{TTF}$ Transfer).** Let $z_L = \log_{10} y_L$ be the log time-to-next-large-event with mean $\mu_L = \mathbb{E}[z_L]$ and variance $V_L = \mathrm{Var}(z_L) > 0$, and let $\hat{z}_S$ be any small-event-trained regressor with test-set mean $\hat{\mu}_S = \mathbb{E}[\hat{z}_S]$ and log-scale bias $\Delta \equiv \hat{\mu}_S - \mu_L$. Expanding $(z_L - \hat{z}_S) = [(z_L - \mu_L) - (\hat{z}_S - \hat{\mu}_S)] - \Delta$ gives the algebraic identity
$$\mathrm{MSE}(z_L, \hat{z}_S) = \mathrm{Var}(z_L - \hat{z}_S) + \Delta^2 \implies {}^{\log}R^2(S \to L) = \underbrace{\left(1 - \frac{\mathrm{Var}(z_L - \hat{z}_S)}{V_L}\right)}_{{}^{\log}R^2_{\rm centered} \le 1} - \frac{\Delta^2}{V_L} \le 1 - \frac{\Delta^2}{V_L}.$$
Hence ${}^{\log}R^2(S \to L) < 0$ is **not** guaranteed unconditionally: it occurs if and only if $\Delta^2 / V_L > {}^{\log}R^2_{\rm centered}$, and is forced regardless of centered correlation skill **only when** $|\Delta| > \sqrt{V_L}$. In particular, if an unshifted small-trained regressor inherits a Gutenberg–Richter recurrence shift $\Delta = -b(M_L - M_S)$, then negative ${}^{\log}R^2$ is forced whenever $b(M_L - M_S) > \sqrt{V_L}$, whereas positive ${}^{\log}R^2$ remains achievable whenever $|\Delta| < \sqrt{V_L}$ and centered predictive skill exceeds $\Delta^2/V_L$. $\square$

### 3. Strictly Causal Empirical Protocols

- **Meter-scale laboratory AE-catalog proxies (`LB12-011` and `LB12-012`, Yamashita et al. 2021):** Evaluated on a uniform causal $\delta t = 0.05\text{ s}$ continuous grid ($t \ge 200\text{ s}$; train $[200, 600)\text{ s}$, test $[600, 927]\text{ s}$ with 16 held-out mainshocks in `LB12-011`). Because the 4 TB continuous PZT waveforms are not publicly archived, we explicitly synthesize Brune band-integrated energy proxies from the published discrete AE catalogs `(t_ev, Mw)` in 3 acoustic bands ($20\text{–}80$, $80\text{–}200$, $200\text{–}500\text{ kHz}$, $\Delta\sigma = 0.72\text{ MPa}$, $c_s = 3630\text{ m/s}$) convolved causally with exponential kernels $\tau \in \{0.2, 1.0, 4.0\}\text{ s}$ ($t_i < t_j$), scaled strictly by training-period positive medians. Crucially, in our matched-$M_c$ comparisons ($M_c \in \{-6.8, -5.5, -5.0, -4.5, -4.2\}$), the **exact same completeness cut $M_w \ge M_c$ is applied to both the synthesized features and analytic-gradient L-BFGS-B Causal Temporal ETAS** (gradient verified against finite differences to $< 10^{-5}$), with strictly causal training-set normalization. Small-event models train exclusively on $M_w \ge \max(-5.0, M_c)$ outside $\pm 0.5\text{ s}$ of all mainshocks (zero mainshock leakage).
- **Natural California faults — measured continuous-waveform PSDs (`PB.B087` San Jacinto 2012–2021; `PB.B921` Ridgecrest 2017–2019; `BK.PKD` Parkfield 2004; `PB.B001` Cascadia 2015):** Actual measured hourly IRIS MUSTANG PSDs in 5 crustal bands ($0.5\text{–}1.5$, $1.5\text{–}3.5$, $3.5\text{–}7$, $7\text{–}12$, $12\text{–}16\text{ Hz}$) are aligned strictly causally: to forecast hour $[t_j, t_j + 1\text{ h})$, only PSD blocks with `end <= t_j` are used, with hour-of-day diurnal medians and feature standardizations estimated strictly on the training period, excluding $\pm 24\text{ h}$ around large training events. We report both strictly causal training-normalized $\Delta\mathrm{IG}$ (`tr-norm`) and test-mean-matched paired one-sample $t$-tests (`te-norm`) on held-out large ruptures against Causal Temporal ETAS.

## Verification

Running the self-contained verification script `python3 /workspace/submission/PC-006133/verify.py` from `/tmp` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, embedded verified public datasets from Peterson 1993/ObsPy, Yamashita et al. 2021, IRIS MUSTANG, and USGS ComCat) exits with code 0 in 27.0 s (empty stderr) and produces the following **verbatim stdout**:

```text
==============================================================================
SECTION 1: ELASTODYNAMIC RADIOMETRIC DETECTABILITY & PARTIAL SHADOWING
==============================================================================
Parseval Brune check: E_S/M0 num=2.11388352e-05, analytic=2.11388352e-05, rel_err=2.83e-13
Norisugi (2025) Table S1 nucleation length h*_RA = 20.01 mm (paper reports ~20 mm)

Peterson (1993) NLNM means [0.5-1.5, 1.5-3.5, 3.5-7, 7-12, 12-16 Hz]: [-164.5, -167.1, -166.8, -167.7, -168.0] dB
  PB.B001 (Cascadia borehole, 2015)          (N= 8395h):
    Excess over NLNM (dB): [33.0, 22.1, 16.3, 18.2, 20.5] | Day-Night (dB): [-1.0, 4.0, 6.5, 5.0, 3.5] | trim CV_env: [1.03, 0.65, 1.12, 0.89, 0.67]
  PB.B087 (San Jacinto borehole, 2012-2021)  (N=73880h):
    Excess over NLNM (dB): [20.0, 15.6, 17.8, 24.2, 26.5] | Day-Night (dB): [0.0, 3.0, 3.5, 5.0, 4.5] | trim CV_env: [1.08, 1.55, 1.32, 1.05, 1.01]
  PB.B921 (Ridgecrest borehole, 2017-2019)   (N=15965h):
    Excess over NLNM (dB): [12.0, 13.1, 15.8, 18.7, 21.0] | Day-Night (dB): [0.0, 1.5, 2.0, 5.5, 6.0] | trim CV_env: [0.26, 0.63, 0.68, 0.97, 1.08]
  BK.PKD  (Parkfield broadband, 2004)        (N= 3797h):
    Excess over NLNM (dB): [26.5, 23.6, 27.3, 35.7, 27.0] | Day-Night (dB): [-0.5, 3.0, 3.5, 3.5, 4.0] | trim CV_env: [0.61, 1.17, 1.11, 2.06, 1.59]

GR M_min=-2.0 sub-catalog moment fraction (vs M_min->-inf): Mc=1.0:0.9684, Mc=1.5:0.9822, Mc=2.0:0.9900

Sub-catalog radiometric detectability (variance-matched Gamma D_KL >= 1.0 nat, Tw=1h, r=15 km, b=1.0):
  Regime                            Mc    M0_dot_min(Nm/s)  Mw_eq_min   N_cat(M>=Mc)  P(0 cat)  P(>=1 cat)
  Ideal NLNM (stationary, CV=0)     1.0       3.64e+02       -1.99       1.65e-05       1.000      0.000
  Ideal NLNM (stationary, CV=0)     1.5       7.25e+01       -2.46       5.82e-07       1.000      0.000
  Ideal NLNM (stationary, CV=0)     2.0       1.70e+01       -2.88       2.43e-08       1.000      0.000
  Measured PB.B087 borehole (SJF)   1.0       2.64e+07       +1.25       1.19e+00       0.304      0.696
  Measured PB.B087 borehole (SJF)   1.5       5.20e+06       +0.78       4.18e-02       0.959      0.041
  Measured PB.B087 borehole (SJF)   2.0       1.19e+06       +0.35       1.70e-03       0.998      0.002
  Measured PB.B921 borehole (RC)    1.0       7.87e+06       +0.90       3.55e-01       0.701      0.299
  Measured PB.B921 borehole (RC)    1.5       1.55e+06       +0.43       1.24e-02       0.988      0.012
  Measured PB.B921 borehole (RC)    2.0       3.51e+05       +0.00       5.01e-04       0.999      0.001
  Measured BK.PKD surface (SAF)     1.0       5.80e+08       +2.15       2.62e+01       0.000      1.000
  Measured BK.PKD surface (SAF)     1.5       1.15e+08       +1.68       9.23e-01       0.397      0.603
  Measured BK.PKD surface (SAF)     2.0       2.66e+07       +1.25       3.80e-02       0.963      0.037
  Peterson NHNM (surface, CV=0.8)   1.0       8.30e+12       +4.92       3.75e+05       0.000      1.000
  Peterson NHNM (surface, CV=0.8)   1.5       1.55e+12       +4.43       1.24e+04       0.000      1.000
  Peterson NHNM (surface, CV=0.8)   2.0       3.00e+11       +3.95       4.28e+02       0.000      1.000

Sub-catalog radiometric detectability (variance-matched Gamma D_KL >= 5.0 nat, Tw=1h, r=15 km, b=1.0):
  Regime                            Mc    M0_dot_min(Nm/s)  Mw_eq_min   N_cat(M>=Mc)  P(0 cat)  P(>=1 cat)
  Ideal NLNM (stationary, CV=0)     1.0       8.18e+02       -1.75       3.70e-05       1.000      0.000
  Ideal NLNM (stationary, CV=0)     1.5       1.63e+02       -2.22       1.31e-06       1.000      0.000
  Measured PB.B087 borehole (SJF)   1.0       8.14e+07       +1.58       3.68e+00       0.025      0.975
  Measured PB.B087 borehole (SJF)   1.5       1.60e+07       +1.11       1.29e-01       0.879      0.121
  Measured PB.B921 borehole (RC)    1.0       2.42e+07       +1.23       1.09e+00       0.335      0.665
  Measured PB.B921 borehole (RC)    1.5       4.75e+06       +0.75       3.81e-02       0.963      0.037
  Measured BK.PKD surface (SAF)     1.0       2.06e+09       +2.51       9.30e+01       0.000      1.000
  Measured BK.PKD surface (SAF)     1.5       4.06e+08       +2.04       3.26e+00       0.038      0.962
  Peterson NHNM (surface, CV=0.8)   1.0       2.33e+13       +5.21       1.05e+06       0.000      1.000
  Peterson NHNM (surface, CV=0.8)   1.5       4.34e+12       +4.73       3.49e+04       0.000      1.000

==============================================================================
SECTION 2: POINT-PROCESS TRANSFER (THEOREMS 1 & 2) & BRUNE SHIFT
==============================================================================
  [Identical precursor (rL = rS)    ] D_KL(PL||P0)=+11.715 | 0-shot dIG: th=+11.715, MC=+11.714 (err=0.002) | eta=0.9995, d': th=5.075, MC=5.077
  [Aligned shape, 2x amplitude      ] D_KL(PL||P0)=+43.056 | 0-shot dIG: th=+34.096, MC=+34.099 (err=0.003) | eta=0.9995, d': th=10.149, MC=10.158
  [Low-freq shifted large precursor ] D_KL(PL||P0)= +7.602 | 0-shot dIG: th= -5.728, MC= -5.726 (err=0.002) | eta=0.2667, d': th=1.120, MC=1.119
  [No large-event anomaly (rL = 0)  ] D_KL(PL||P0)= +0.000 | 0-shot dIG: th=-10.665, MC=-10.665 (err=0.000) | eta=0.0000, d': th=0.000, MC=-0.002

Brune corner-frequency spectral-overlap efficiency (assuming precursor f_c scales with M; M_S=2.0, fc=22.93 Hz -> M_L, 0.1-16 Hz):
  M_L=2.0 (fc=22.925 Hz): eta_spec=1.0000, retained weak-signal oracle IG fraction eta^2=1.0000
  M_L=3.0 (fc= 7.250 Hz): eta_spec=0.9191, retained weak-signal oracle IG fraction eta^2=0.8447
  M_L=4.0 (fc= 2.293 Hz): eta_spec=0.6802, retained weak-signal oracle IG fraction eta^2=0.4627
  M_L=5.0 (fc= 0.725 Hz): eta_spec=0.5020, retained weak-signal oracle IG fraction eta^2=0.2520
  M_L=6.0 (fc= 0.229 Hz): eta_spec=0.4588, retained weak-signal oracle IG fraction eta^2=0.2105
  M_L=7.0 (fc= 0.072 Hz): eta_spec=0.4536, retained weak-signal oracle IG fraction eta^2=0.2058
  M_L=8.0 (fc= 0.023 Hz): eta_spec=0.4531, retained weak-signal oracle IG fraction eta^2=0.2053

==============================================================================
SECTION 3: MIXTURE CEILING & tau-SENSITIVITY (THM 3) + log-TTF IDENTITY (THM 4)
==============================================================================
Theorem 3A: Mixture Molchan Area-Skill ceiling A_skill <= (1 + pi_pre)/2
  (Note: pi_pre is feature-space prevalence; Moutote 2021 3/53 & 10/53 are
   20-day CATALOG-rate anomaly fractions and do NOT bound waveform features.)
Theorem 3B: Binary-alarm dIG(pi_pre, tau) & Wald N_L depend strongly on alarm fraction tau
  (dIG -> +inf as tau -> 0+; Wald N95 -> z95^2*(1-pi)/pi; 1-hit N(80%)=ln(0.2)/ln(1-pi)):

  Illustrative pi_pre = 3/53  (5.66%; Moutote catalog-specific):
    A_skill_max=0.5283 | Wald floor(tau->0) N95=45.1 | Exact 1-hit N(80% pwr)=27.6, N(95% pwr)=51.4
    tau= 1.0e-01: h=0.15094, Gain=      1.51, dIG_bin=0.013 nats/ev, N_Wald(95%)= 476.8, N_Wald(99%)= 953.7
    tau= 3.2e-02: h=0.08679, Gain=      2.71, dIG_bin=0.033 nats/ev, N_Wald(95%)= 214.5, N_Wald(99%)= 429.1
    tau= 1.0e-02: h=0.06604, Gain=      6.60, dIG_bin=0.070 nats/ev, N_Wald(95%)= 128.1, N_Wald(99%)= 256.2
    tau= 1.0e-03: h=0.05755, Gain=     57.55, dIG_bin=0.178 nats/ev, N_Wald(95%)=  78.0, N_Wald(99%)= 156.0
    tau= 1.0e-04: h=0.05670, Gain=    566.98, dIG_bin=0.305 nats/ev, N_Wald(95%)=  63.9, N_Wald(99%)= 127.8
    tau= 1.0e-06: h=0.05660, Gain=  56604.72, dIG_bin=0.565 nats/ev, N_Wald(95%)=  54.9, N_Wald(99%)= 109.8

  Illustrative pi_pre = 10/53 (18.87%; Moutote all non-ETAS cat):
    A_skill_max=0.5943 | Wald floor(tau->0) N95=11.6 | Exact 1-hit N(80% pwr)=7.7, N(95% pwr)=14.3
    tau= 1.0e-01: h=0.26981, Gain=      2.70, dIG_bin=0.115 nats/ev, N_Wald(95%)=  58.1, N_Wald(99%)= 116.2
    tau= 3.2e-02: h=0.21464, Gain=      6.71, dIG_bin=0.244 nats/ev, N_Wald(95%)=  34.1, N_Wald(99%)=  68.2
    tau= 1.0e-02: h=0.19679, Gain=     19.68, dIG_bin=0.418 nats/ev, N_Wald(95%)=  24.8, N_Wald(99%)=  49.7
    tau= 1.0e-03: h=0.18949, Gain=    189.49, dIG_bin=0.824 nats/ev, N_Wald(95%)=  18.2, N_Wald(99%)=  36.4
    tau= 1.0e-04: h=0.18876, Gain=   1887.60, dIG_bin=1.254 nats/ev, N_Wald(95%)=  15.8, N_Wald(99%)=  31.7
    tau= 1.0e-06: h=0.18868, Gain= 188680.06, dIG_bin=2.122 nats/ev, N_Wald(95%)=  14.0, N_Wald(99%)=  28.1

  Illustrative pi_pre = 0.50  (50.0%; hypothetical feature prev):
    A_skill_max=0.7500 | Wald floor(tau->0) N95=2.7 | Exact 1-hit N(80% pwr)=2.3, N(95% pwr)=4.3
    tau= 1.0e-01: h=0.55000, Gain=      5.50, dIG_bin=0.626 nats/ev, N_Wald(95%)=   9.8, N_Wald(99%)=  19.7
    tau= 3.2e-02: h=0.51600, Gain=     16.12, dIG_bin=1.099 nats/ev, N_Wald(95%)=   6.7, N_Wald(99%)=  13.5
    tau= 1.0e-02: h=0.50500, Gain=     50.50, dIG_bin=1.637 nats/ev, N_Wald(95%)=   5.4, N_Wald(99%)=  10.7
    tau= 1.0e-03: h=0.50050, Gain=    500.50, dIG_bin=2.765 nats/ev, N_Wald(95%)=   4.2, N_Wald(99%)=   8.4
    tau= 1.0e-04: h=0.50005, Gain=   5000.50, dIG_bin=3.913 nats/ev, N_Wald(95%)=   3.7, N_Wald(99%)=   7.5
    tau= 1.0e-06: h=0.50000, Gain= 500000.50, dIG_bin=6.215 nats/ev, N_Wald(95%)=   3.3, N_Wald(99%)=   6.7

Theorem 4 (Bias-Variance Identity for log10-TTF R^2: logR2 = logR2_centered - Delta^2/V_L <= 1 - Delta^2/V_L):
  Negative logR2 is forced unconditionally ONLY when |Delta| > sqrt(V_L) (i.e. Delta^2/V_L > 1):
  |Delta|/sqrt(V_L) = 0.50 -> bias penalty Delta^2/V_L =  0.25, upper bound 1 - Delta^2/V_L =  +0.75 (positive logR2 possible)
  |Delta|/sqrt(V_L) = 0.70 -> bias penalty Delta^2/V_L =  0.49, upper bound 1 - Delta^2/V_L =  +0.51 (positive logR2 possible)
  |Delta|/sqrt(V_L) = 1.00 -> bias penalty Delta^2/V_L =  1.00, upper bound 1 - Delta^2/V_L =  +0.00 (zero ceiling)
  |Delta|/sqrt(V_L) = 1.50 -> bias penalty Delta^2/V_L =  2.25, upper bound 1 - Delta^2/V_L =  -1.25 (negative logR2 forced)
  |Delta|/sqrt(V_L) = 2.00 -> bias penalty Delta^2/V_L =  4.00, upper bound 1 - Delta^2/V_L =  -3.00 (negative logR2 forced)

==============================================================================
SECTION 4: METER-SCALE LAB AE-CATALOG BENCHMARKS LB12-011 & LB12-012
  [PROVENANCE: Band power is SYNTHESIZED from published discrete AE catalogs
   (times & Mw, Brune formula; raw 4 TB waveforms are not publicly archived).
   Both synthesized features and ETAS receive the EXACT SAME catalog cut Mc.]
==============================================================================
LB12-011 (MH cascade): N_ev=1176, N_main(t>=200)=36, T_rec=20.65±4.55s (CV=0.220), aftershock frac(t*>0.9)=0.048
LB12-012 (LH preslip): N_ev=641, N_main(t>=200)=181, T_rec=3.86±2.08s (CV=0.539), aftershock frac(t*>0.9)=0.284

LB12-011 Test (16 held-out mainshocks, 6540 continuous 50-ms bins, full catalog Mc=-6.88):
  B1 (Lognormal Renewal):              A=0.916, dIG vs B0=+0.529
  Oracle Mainshock-trained (20 train): A=0.971, dIG vs B0=+2.500, vs B1=+1.971
  Small->Large (Mw>=-5.0, 0 main):     A=0.944, 0-shot dIG vs B0=+1.367, on B1 vs B1=+0.567

LB12-011 Matched-Mc Comparison (SAME cut Mc applied to BOTH catalog-synthesized Brune features AND ETAS):
  (4A-i) Foreshock-only catalog (both Brune features & ETAS use foreshocks Mw >= Mc; strictly causal train-norm):
    Mc=-6.8 (N_ev=1175, N_tgt=123): S->L A=0.944 (vs B0=+1.367, B1=+0.566) | ETAS A=0.977 (+2.287) | ETAS+S->L A=0.973 (vs ETAS=-0.192) | vs Ren*ETAS=-0.272
    Mc=-5.5 (N_ev= 695, N_tgt=123): S->L A=0.931 (vs B0=+1.268, B1=+0.482) | ETAS A=0.975 (+2.387) | ETAS+S->L A=0.972 (vs ETAS=-0.227) | vs Ren*ETAS=-0.246
    Mc=-5.0 (N_ev= 434, N_tgt=123): S->L A=0.872 (vs B0=+0.928, B1=+0.214) | ETAS A=0.950 (+2.522) | ETAS+S->L A=0.955 (vs ETAS=-0.334) | vs Ren*ETAS=-0.318
    Mc=-4.5 (N_ev= 219, N_tgt= 45): S->L A=0.690 (vs B0=+0.071, B1=-0.588) | ETAS A=0.955 (+2.625) | ETAS+S->L A=0.969 (vs ETAS=-0.711) | vs Ren*ETAS=-0.531
    Mc=-4.2 (N_ev=  72, N_tgt=  9): S->L A=0.271 (vs B0=-1.030, B1=-1.334) | ETAS A=0.781 (+1.900) | ETAS+S->L A=0.871 (vs ETAS=-0.845) | vs Ren*ETAS=-0.460
  (4A-ii) Full-catalog ETAS (incl. Mw=-2 mainshocks) vs matched-Mc foreshock Brune features:
    Mc=-6.8 (ETAS alpha=0.050): ETAS A=0.973 (+2.201) | ETAS+S->L A=0.969 (vs ETAS=-0.151)
    Mc=-5.5 (ETAS alpha=0.050): ETAS A=0.973 (+2.345) | ETAS+S->L A=0.969 (vs ETAS=-0.198)
    Mc=-5.0 (ETAS alpha=0.050): ETAS A=0.945 (+2.417) | ETAS+S->L A=0.953 (vs ETAS=-0.302)
    Mc=-4.5 (ETAS alpha=0.050): ETAS A=0.948 (+2.607) | ETAS+S->L A=0.969 (vs ETAS=-0.676)
    Mc=-4.2 (ETAS alpha=0.050): ETAS A=0.798 (+1.768) | ETAS+S->L A=0.834 (vs ETAS=-0.770)
  (4A-iii) Quiescence audit (Mc=-6.8): Mainshock-only decay indicator (ZERO foreshocks) on full-cat ETAS gives dIG=+0.308 (suppressing post-mainshock ETAS false alarms where alpha hit lower bound 0.050).

LB12-011 Synthetic Gamma Noise-Injection Ablation on Catalog-Synthesized Brune Proxy (CV_env=0.5, 5-seed mean):
  Noise/Med=0.0e+00: Molchan A=0.944±0.000, 0-shot dIG=+1.367±0.000
  Noise/Med=1.0e+04: Molchan A=0.948±0.018, 0-shot dIG=+2.304±0.065
  Noise/Med=1.0e+05: Molchan A=0.931±0.021, 0-shot dIG=+1.437±0.188
  Noise/Med=1.0e+06: Molchan A=0.620±0.093, 0-shot dIG=+0.091±0.111
  Noise/Med=1.0e+07: Molchan A=0.513±0.063, 0-shot dIG=-0.024±0.069
  Noise/Med=1.0e+08: Molchan A=0.504±0.058, 0-shot dIG=-0.032±0.063

AE-Catalog Causal Lead-Time Transition (tau=0.2s): LB12-011 (cascade) vs LB12-012 (preslip):
  Lead=  1.0 ms | LB12-011 (all) A=0.978 | LB12-012 (all) A=0.853 | LB12-012 (Mc=-5.5) A=0.759
  Lead=  5.0 ms | LB12-011 (all) A=0.976 | LB12-012 (all) A=0.743 | LB12-012 (Mc=-5.5) A=0.600
  Lead= 10.0 ms | LB12-011 (all) A=0.972 | LB12-012 (all) A=0.494 | LB12-012 (Mc=-5.5) A=0.418
  Lead= 20.0 ms | LB12-011 (all) A=0.971 | LB12-012 (all) A=0.299 | LB12-012 (Mc=-5.5) A=0.286
  Lead= 50.0 ms | LB12-011 (all) A=0.943 | LB12-012 (all) A=0.181 | LB12-012 (Mc=-5.5) A=0.255
  Lead=200.0 ms | LB12-011 (all) A=0.916 | LB12-012 (all) A=0.198 | LB12-012 (Mc=-5.5) A=0.269

LB12-011 Theorem 4 Bias-Variance log10-TTF Verification (logR2 = logR2_centered - Delta^2/V_L):
  (i)  Discrete foreshock instants (V_L=0.989 dec^2, std=0.995 dec):
       Mainshock-trained: logR2=+0.375 (centered=+0.394, pred_bias=+0.139 dec)
       Small-trained:     logR2=+0.181 (centered=+0.399, pred_bias=-0.464 dec, train_mean_shift=-0.592 dec, Delta^2/V_L=0.218, ceiling=+0.782)
  (ii) Uniform continuous 50-ms grid (V_L=0.193 dec^2, std=0.440 dec):
       Mainshock-trained: logR2=+0.490 (centered=+0.490, pred_bias=-0.004 dec)
       Small-trained:     logR2=-0.497 (centered=+0.428, pred_bias=-0.423 dec, train_mean_shift=-0.396 dec, Delta^2/V_L=0.925, ceiling=+0.075)

==============================================================================
SECTION 5: REAL EARTH MEASURED CONTINUOUS-WAVEFORM PSD BENCHMARKS (IRIS MUSTANG)
==============================================================================
5A. San Jacinto Fault (PB.B087 borehole, 2012-2021, N_tr=34676h, N_te=42443h):
    Catalog completeness check M in [1.5,1.8): N=1682, daytime frac=0.501 (0.500 = complete)
    B087 train median PSD (0.5-16 Hz): [-145.0, -152.0, -150.0, -146.0, -143.0] dB
    Pre-rupture 2013-03-11 16:56 M=4.70 (end 56m before): PSD-med(dB)=[-0.5, 0.0, 1.5, 5.5, 4.5]
    Pre-rupture 2016-06-10 08:04 M=5.19 (end 5m before): PSD-med(dB)=[-2.0, -3.5, -3.0, -2.5, -1.5]
    Pre-rupture 2018-08-15 01:24 M=4.41 (end 24m before): PSD-med(dB)=[19.0, 24.5, 21.5, 14.5, 10.5]
    Pre-rupture 2020-04-04 01:53 M=4.87: station outage (gap=533h)
    ETAS(Mc=1.5) fit: mu=0.611/d, A=0.0030, alpha=2.50, c=0.0162d, p=1.06 | A=0.764, dIG(tr-norm)=+0.422, (te-norm)=+0.418
      Train [1.5,2.5) (N_sm=869) -> Test M>=3.5 (N=12): PSD A=0.594 (vs ETAS tr=-0.412, te=-0.411±0.257, p=0.138) | ETAS+PSD A=0.720 (vs ETAS tr=-0.037, te=-0.035±0.056, p=0.548)
      Train [2.0,3.2) (N_sm=227) -> Test M>=3.5 (N=12): PSD A=0.684 (vs ETAS tr=-0.273, te=-0.267±0.221, p=0.254) | ETAS+PSD A=0.783 (vs ETAS tr=+0.082, te=+0.091±0.059, p=0.148)
    ETAS(Mc=2.5) fit: mu=0.056/d, A=0.0029, alpha=2.28, c=0.0174d, p=1.09 | A=0.664, dIG(tr-norm)=+0.344, (te-norm)=+0.342
      Train [1.5,2.5) (N_sm=869) -> Test M>=3.5 (N=12): PSD A=0.594 (vs ETAS tr=-0.334, te=-0.334±0.255, p=0.217) | ETAS+PSD A=0.625 (vs ETAS tr=-0.069, te=-0.062±0.048, p=0.219)
      Train [2.0,3.2) (N_sm=227) -> Test M>=3.5 (N=12): PSD A=0.684 (vs ETAS tr=-0.195, te=-0.190±0.224, p=0.415) | ETAS+PSD A=0.738 (vs ETAS tr=+0.066, te=+0.082±0.060, p=0.202)

5B. Ridgecrest (PB.B921 borehole, N_tr=15703h, N_sm=51 | N_te=864h, N_lg(M>=4)=19):
    ETAS baseline:              A=0.988, dIG vs Poisson=+1.823
    Diurnal-debiased PSD (S->L): A=0.027, 0-shot dIG vs Poisson=-8.519 (extrapolation sign-inversion collapse!)
    Pre-M6.4 (2019-07-04 17:00): PSD-med(dB)=[2.0, 16.0, 20.0, 22.0, 22.5]
    Pre-M7.1 (2019-07-06 03:00): PSD-med(dB)=[28.5, 45.0, 49.5, 51.5, 49.5]

5C. Parkfield SAF (BK.PKD broadband, 2004-09-28 17:15 UTC Mw 5.97, causal 16-17 UTC window):
    PSD minus overall median (dB):     [-3.5, 14.5, 11.0, -1.0, 3.5]
    PSD minus 17:00-UTC diurnal med:   [-3.5, 11.5, 9.5, -3.0, 1.5]
    Empirical 17:00-UTC percentiles:   [23.6, 96.2, 91.1, 42.7, 58.3]% (within ordinary 5%-10% quiet-day tail)

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 27.0 s (zero network calls).
==============================================================================
```

## Sources

1. **Norisugi, R., Kaneko, Y. & Rouet-Leduc, B.** (2025). Machine learning predicts meter-scale laboratory earthquakes. *Nature Communications* 16, 9593. DOI: `https://doi.org/10.1038/s41467-025-64542-4` (Publisher Correction, 2026-02-02: `https://doi.org/10.1038/s41467-025-67571-1`; SI: `https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-025-64542-4/MediaObjects/41467_2025_64542_MOESM1_ESM.pdf`; code/data: `https://doi.org/10.5281/zenodo.14925543`).
2. **Yamashita, F., Fukuyama, E., Xu, S., Kawakata, H., Mizoguchi, K. & Takizawa, S.** (2021). Two end-member earthquake preparations illuminated by foreshock activity on a meter-scale laboratory fault. *Nature Communications* 12, 4302. DOI: `https://doi.org/10.1038/s41467-021-24625-4` (Source Data `LB12-011` and `LB12-012`: `https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-021-24625-4/MediaObjects/41467_2021_24625_MOESM2_ESM.xlsx`).
3. **Hulbert, C., Rouet-Leduc, B., Jolivet, R. & Johnson, P. A.** (2020). An exponential build-up in seismic energy suggests a months-long nucleation of slow slip in Cascadia. *Nature Communications* 11, 4139. DOI: `https://doi.org/10.1038/s41467-020-17754-9`.
4. **Rouet-Leduc, B., Hulbert, C. & Johnson, P. A.** (2019). Continuous chatter of the Cascadia subduction zone revealed by machine learning. *Nature Geoscience* 12, 75–79. DOI: `https://doi.org/10.1038/s41561-018-0274-6`.
5. **Wang, K., Johnson, C. W., Bennett, K. C. & Johnson, P. A.** (2021). Predicting fault slip via transfer learning. *Nature Communications* 12, 7319. DOI: `https://doi.org/10.1038/s41467-021-27553-5`.
6. **Smart, A.** (2019). Artificial Intelligence Takes On Earthquake Prediction. *Quanta Magazine* (2019-09-19). URL: `https://www.quantamagazine.org/artificial-intelligence-takes-on-earthquake-prediction-20190919/`.
7. **Rouet-Leduc, B., Hulbert, C., Lubbers, N., Barros, K., Humphreys, C. & Johnson, P. A.** (2017). Machine learning predicts laboratory earthquakes. *Geophysical Research Letters* 44, 9276–9282. arXiv: `https://arxiv.org/abs/1702.05774`.
8. **Hulbert, C., Rouet-Leduc, B., Johnson, P. A., Ren, C. X., Rivière, J., Bolton, D. C. & Marone, C.** (2019). Similarity of fast and slow earthquakes illuminated by machine learning. *Nature Geoscience* 12, 69–74. arXiv: `https://arxiv.org/abs/1801.07806`.
9. **Moutote, L., Marsan, D., Lengliné, O. & Duputel, Z.** (2021). Rare occurrences of non-cascading foreshock activity in Southern California. *Geophysical Research Letters* 48, e2020GL091757. DOI: `https://doi.org/10.1029/2020GL091757` (PMC: `https://pmc.ncbi.nlm.nih.gov/articles/PMC8243970/`).
10. **Peterson, J. R.** (1993). Observations and modeling of seismic background noise. *U.S. Geological Survey Open-File Report 93-322*. URL: `https://pubs.usgs.gov/publication/ofr93322` (verified to $0.0006\text{ dB}$ against ObsPy reference tables: `https://raw.githubusercontent.com/obspy/obspy/master/obspy/signal/data/noise_models.npz` and `https://raw.githubusercontent.com/obspy/obspy/master/obspy/signal/spectral_estimation.py`).
11. **Köhler, J., Srivastava, N., Zhou, K., Quinteros, C., Faber, J. & Nava, F. A.** (2025). Neural earthquake forecasting with minimal information: Limits, interpretability, and the role of Markov structure. arXiv: `https://arxiv.org/abs/2509.14661`.
12. **Alvez, A., Furtlehner, C. & Landes, F.** (2026). Learning and extrapolating scale-invariant processes. arXiv: `https://arxiv.org/abs/2601.14810`.
13. **IRIS/EarthScope MUSTANG Noise-PSD & USGS ComCat embedded datasets** (verified in `verify.py` for `PB.B087..EHZ.M`, `PB.B921..EHZ.M`, `BK.PKD..BHZ.M`, `PB.B001..EHZ.M`, and California $M \ge 1.5$ catalogs) and **Physics Commons Issue `#14997`** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/14997`).

## Comparison with known results

- **Earlier Physics Commons submissions:** Querying `OpenRSI-Foundation/physics-commons` for `[PC-6133]` returned only Issue `#14997` (the previous version revised here; 0 other submissions).
- **Versus Norisugi, Kaneko & Rouet-Leduc (2025, `s41467-025-64542-4`):** Norisugi et al. used only the published discrete AE catalog of `LB12-011` (not raw waveforms), trained Random Forest / DNN / LSTM directly on 19 characteristic $M_w \approx -2.0$ mainshocks, and obtained test ${}^{\log}R^2 = 0.84$ (DNN $0.80$, LSTM $0.83$) at discrete foreshock instants against a countdown inter-event baseline (${}^{\rm lin}R^2 = 0.73$, ${}^{\log}R^2 = -0.28$/$-2.8$), collapsing to ${}^{\log}R^2 = -0.01$ with 2 training cycles (SI Fig. S13b) and $0.05$ in a swarm regime (SI Fig. S11). They did not test zero-mainshock small-to-large transfer, continuous quiet+active period scoring against temporal ETAS, or crustal ambient-noise transfer. Using catalog-synthesized Brune proxies on the same `LB12-011` catalog, our continuous-time benchmark shows that zero-mainshock small-to-large transfer beats Poisson ($+1.367\text{ nats/ev}$, $A = 0.944$) and Renewal ($+0.567$), but **never beats matched-completeness Causal Temporal ETAS** ($\Delta\mathrm{IG} = -0.192$ to $-0.845\text{ nats/ev}$ across $M_c \in [-6.8, -4.2]$, and $-0.272$ to $-0.531$ vs `Renewal * ETAS`) once the exact same catalog cut $M_c$ is applied to both. On the smooth preslip run `LB12-012` (which Norisugi et al. noted had too few foreshocks for their catalog method), we quantify the $10\text{ ms}$ causal AE-catalog lead-time collapse ($A = 0.853 \to 0.181$).
- **Versus Hulbert et al. (2020, `s41467-020-17754-9`) & Rouet-Leduc, Hulbert & Johnson (2019, `s41561-018-0274-6`):** Those studies forecasted recurring 14-month Cascadia *slow-slip* events ($\mathrm{CC} = 0.56$ on `PB.B001` time-to-SSE; continuous tremor tracking of GPS slip rate) by clipping out fast earthquakes and averaging 8–13 Hz tremor over 90-day windows, training on earlier slow-slip cycles to predict later slow-slip cycles. Our measured `PB.B001` noise profile ($+16.3\text{ to }+33.0\text{ dB}$ over NLNM, $\mathrm{CV}_{\rm env} = 0.65\text{–}1.12$) and partial catalog-shadowing analysis highlight why continuous magnitude-capped slow-slip tremor ($M_{\max} \ll M_c$ radiating over $\sim 100\text{ days}$) avoids catalog shadowing, whereas brittle crustal fast-fault seismicity obeying Gutenberg–Richter up to $M_c$ suffers severe detectability elevation ($+2.9\text{ to }+3.2$ mag units over NLNM) and enters partial-to-strong catalog shadowing as $M_c$ tightens or surface noise rises.
- **Versus Wang et al. (2021, `s41467-021-27553-5`), Rouet-Leduc et al. (2017, `arXiv:1702.05774`), Hulbert et al. (2019, `arXiv:1801.07806`):** Prior cm-scale laboratory studies achieved $R^2 = 0.86\text{–}0.89$ on same-size labquakes or transferred from FDEM simulations to `p4677`/`p4581` (MAPE $4.232\%$ zero-shot, $1.650\%$ after 6-cycle latent fine-tuning), while Wang et al. (p. 2) qualitatively observed that data-driven models on Earth had failed to extract signals from cultural and Earth noise. Our Theorems 1–2, partial-shadowing radiometric thresholds, and measured California borehole/broadband benchmarks (`PB.B087`, `PB.B921`, `BK.PKD`) quantify those noise, spectral-shift, and extrapolation barriers directly.
- **Versus Moutote et al. (2021, `PMC8243970`):** Moutote et al. showed on Southern California QTM catalogs that $10/53$ ($18.9\%$) of $M \ge 4$ mainshocks exceed 20-day ETAS rates ($p < 0.01$) and $3/53$ ($5.7\%$) are mainshock-specific ($\hat{p} < 0.01$). Under Theorem 3, if a *catalog-rate* precursor occurs with prevalence $\pi_{\rm pre} = 3/53\text{–}10/53$, its Molchan Area Skill is bounded by $A_{\rm skill} \le 0.528\text{–}0.594$, while binary-alarm $\Delta\mathrm{IG}$ and required $N_L$ depend sharply on the achievable alarm fraction $\tau$ (e.g., at $3/53$, $\Delta\mathrm{IG}_{\rm bin}$ spans $0.070$ at $\tau=10^{-2}$ to $0.565\text{ nats/ev}$ at $\tau=10^{-6}$, with Wald $N_{95} = 128.1 \to 54.9$ and 1-hit 80% power at $N_L = 27.6$). Crucially, those catalog-rate fractions do not bound continuous waveform observables, which must be evaluated independently (as in our Section 5 California PSD benchmarks).
- **Versus Köhler et al. (2025, `arXiv:2509.14661`) & Alvez, Furtlehner & Landes (2026, `arXiv:2601.14810`):** Köhler et al. documented temporal generalization breakdown of neural/hybrid catalog models on the held-out final quintile of Japanese $M_W \ge 6.5$ earthquakes (negative BSS across 40/40 fifth-quintile test splits), and Alvez et al. showed that even scale-invariant architectures (RieszNet, WaveletGNN) fail to extrapolate to unseen large avalanches in self-organized critical sandpiles. Our Theorems 1–4 and empirical lab/California benchmarks extend these extrapolation limits to seismic band-power transfer, identifying Brune spectral-overlap loss ($\eta_{\rm spec} \to 0.453$), $\log\mathrm{TTF}$ bias–variance degradation ($+0.181$ on discrete foreshocks vs $-0.497$ on the uniform continuous grid of `LB12-011`), and real-world sparse-background weight inversion ($A = 0.027$, $\Delta\mathrm{IG} = -8.519$ on `PB.B921`).
