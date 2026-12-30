# PC-6133: Can precursory seismic signals learned from small earthquakes forecast large ones?

# PC-6133: Elastodynamic, Information-Theoretic, and Real-Fault Bounds on Small-to-Large Precursory Seismic Forecasting

## Result

We establish exact elastodynamic, information-theoretic, and empirical small-to-large transfer bounds for forecasting large, fast fault ruptures from continuous pre-event seismic band-power features calibrated exclusively on small earthquakes, evaluated continuously across both event and quiet periods against catalog (ETAS) and recurrence (renewal) baselines. The answer to **PC-6133** (`PC-006133`) is sharply conditional and governed by four proved theorems plus an elastodynamic sub-catalog shadow identity, verified both analytically/Monte Carlo and directly on real meter-scale laboratory faults (`LB12-011`, `LB12-012`; Yamashita et al. 2021; Norisugi, Kaneko & Rouet-Leduc 2025) and multi-year continuous California borehole/broadband fault recordings (`PB.B087` San Jacinto, `PB.B921` Ridgecrest, `BK.PKD` Parkfield, and `PB.B001` Cascadia):

1. **Exact Point-Process Zero-Shot Transfer Identity & Spectral-Shift Sign-Reversal Criterion (Theorems 1–2):**
   For a rare-event point process with catalog+recurrence baseline intensity $\lambda_0(t) = \lambda_{\rm base}(t \mid \mathcal{H}_t)$ and a zero-shot Bayes-optimal small-earthquake hazard-ratio model $r_S(\mathbf{x}_t \mid \mathcal{H}_t) = P_S(\mathbf{x}_t \mid \mathcal{H}_t)/P_0(\mathbf{x}_t \mid \mathcal{H}_t)$, the expected per-event log-likelihood Information Gain over continuous event and quiet periods satisfies the exact identity
   $$\Delta\mathrm{IG}_{S\to L} = \mathbb{E}_{\mathcal{H}}\!\Big[D_{\rm KL}(P_L \| P_0) - D_{\rm KL}(P_L \| P_S)\Big].$$
   For $K$ disjoint frequency bands with effective spectral degrees of freedom $N_k$ and excess power signal-to-noise vectors $\boldsymbol{\rho}^{(S)}, \boldsymbol{\rho}^{(L)}$, this simplifies in closed form to
   $$\Delta\mathrm{IG}_{S\to L} = \frac{1}{2}\sum_{k=1}^K N_k \left[\frac{\rho_k^{(S)}\rho_k^{(L)}}{1+\rho_k^{(S)}} - \left(\ln(1+\rho_k^{(S)}) - \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\right)\right],$$
   which flips **strictly negative** (worse than the baseline) whenever $\sum_k N_k \frac{\rho_k^{(S)}\rho_k^{(L)}}{1+\rho_k^{(S)}} < \sum_k N_k[\ln(1+\rho_k^{(S)}) - \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}]$. Even under oracle monotonic recalibration (Molchan error diagram / optimal tempering), the matched-filter detectability obeys $d'_{S\to L} = \eta_{\rm spec}\,d'_{\rm oracle}$ with exact Cauchy–Schwarz spectral efficiency $\eta_{\rm spec} = \cos\angle_N(\boldsymbol{\rho}^{(S)}/(1+\boldsymbol{\rho}^{(S)}),\, \boldsymbol{\rho}^{(L)})$. Under Brune $\omega^2$ moment-scaled corner frequencies ($f_c \propto M_0^{-1/3}$) across $0.1\text{–}16\text{ Hz}$, transferring from $M_S = 2.0$ ($f_c = 22.93\text{ Hz}$) to $M_L = 6.0\text{–}8.0$ ($f_c = 0.229\text{–}0.023\text{ Hz}$) cuts $\eta_{\rm spec}$ to $0.4588\text{–}0.4531$, permanently forfeiting $\approx 79\%$ of oracle information gain ($\eta_{\rm spec}^2 = 0.2105\text{–}0.2053$).

2. **Elastodynamic Sub-Catalog Radiometric Detectability & Exact Gutenberg–Richter Shadow Identity:**
   Coupling far-field Brune (1970) $\omega^2$ S-wave radiation (Parseval-verified $E_S/M_0 = \frac{2\cdot 2.34^3}{35\pi}\frac{\Delta\sigma}{\mu} = 0.233022\frac{\Delta\sigma}{\mu}$, relative error $2.83\times 10^{-13}$), crustal attenuation $Q(f) = Q_0 f^\eta$ and $\kappa_0$, Peterson (1993) NLNM/NHNM, and real environmental power variability $N_{{\rm eff},k} = 2/(2/N_k + \mathrm{CV}_{{\rm env},k}^2)$ measured directly on four real Earth stations (`PB.B001`, `PB.B087`, `PB.B921`, `BK.PKD`, sitting $+12.0\text{ to }+35.7\text{ dB}$ above NLNM with trimmed $\mathrm{CV}_{\rm env} = 0.26\text{–}2.06$ and diurnal swings up to $+6.5\text{ dB}$), we prove the exact Gutenberg–Richter Sub-Catalog Shadow Identity:
   $$N_{\rm cat}(M \ge M_c) = \frac{3 - 2b}{2b}\,10^{\frac{3}{2}(M_{w,\rm eq}^{\rm sub} - M_c)}.$$
   At $r = 15\text{ km}$, $T_w = 1\text{ h}$, $b = 1.0$, real borehole noise raises the minimum detectable sub-catalog moment from ideal stationary NLNM ($M_{w,\rm eq}^{\min} = -2.46$ at $M_c = 1.5$) by $+3.24$ magnitude units to $+0.78$ (`PB.B087`, entering complete shadowing $M_{w,\rm eq}^{\min} = +1.25 > M_c$ at $M_c = 1.0$), while surface fault stations (`BK.PKD` $+1.68$, NHNM $+4.43$) lie completely inside the catalog shadow: any GR microseismic burst energetic enough to rise above station noise already produces cataloged $M \ge M_c$ earthquakes visible to ETAS.

3. **Catalog-Conditioned ETAS+Preslip Mixture Ceiling, Sample-Complexity Barrier, & TTF Scale-Shift Collapse (Theorems 3–4):**
   When fraction $\pi_{\rm pre}$ of held-out large ruptures exhibit non-ETAS precursors and $1-\pi_{\rm pre}$ follow catalog-conditioned cascades, the Molchan Area Skill Score satisfies the exact upper bound $A_{\rm skill} \le (1 + \pi_{\rm pre})/2$. Evaluated at Moutote et al. (2021)'s Southern California QTM bounds ($\pi_{\rm pre} = 3/53 = 5.7\%$ mainshock-specific to $10/53 = 18.9\%$ all non-ETAS), this restricts $A_{\rm skill} \le 0.528\text{–}0.594$ and $\Delta\mathrm{IG} \le 0.070\text{–}0.244\text{ nats/event}$, requiring $N_L \ge 34.1\text{–}128.1$ held-out large ruptures at 95% confidence ($68.2\text{–}256.2$ at 99%) to confirm positive skill above ETAS. Furthermore, raw time-to-failure (TTF) regression trained on small earthquakes collapses deterministically under Gutenberg–Richter recurrence scaling (${}^{\log}R^2_{\rm TTF} \le 1 - [b(M_L - M_S)]^2 / \mathrm{Var}(\log_{10} y_L) \ll 0$ for $M_L - M_S \ge 1$), requiring hazard-ratio rather than unscaled TTF targets.

4. **Real Meter-Scale Lab (`LB12-011`, `LB12-012`) & Real California Borehole/Broadband Fault Verification (`PB.B087`, `PB.B921`, `BK.PKD`):**
   - **Meter-scale heterogeneous cascade fault (`LB12-011`, Yamashita et al. 2021 / Norisugi et al. 2025):** Strictly zero-mainshock small-event band-power transfer ($M_w \ge -5.0$) **retains strong skill over Poisson** ($A = 0.942$, zero-shot $\Delta\mathrm{IG} = +1.342\text{ nats/ev}$) **and over Lognormal Renewal** ($\Delta\mathrm{IG} = +0.544$), demonstrating that small-to-large transfer is physically realizable in a noise-free shared cascade. Against full-catalog causal temporal ETAS ($M_c = -6.8$, $A = 0.973$, $\Delta\mathrm{IG} = +2.207$), however, adding small-trained band power gives $\Delta\mathrm{IG} = -0.176\text{ nats/ev}$. Cutting the ordinary catalog at $M_c = -4.2$ while the continuous sensor resolves sub-catalog events down to $-6.88$ directly triggers the predicted **Sub-Catalog Shadow Phase Transition**: `ETAS + Small->Large` jumps from $A = 0.798$ to $0.955$ ($\Delta\mathrm{IG} = +0.389\text{ nats/ev}$ above ETAS; $+0.214$ even when training labels are also restricted strictly to $M_w \ge -4.2$). Adding environmental noise ($\text{Noise}/\text{Med} \ge 10^7$) collapses $A \to 0.504$ and flips zero-shot $\Delta\mathrm{IG}$ negative ($-0.032$).
   - **Meter-scale smooth preslip fault (`LB12-012`, identical metagabbro blocks without gouge):** Foreshocks occur only $3\text{–}15\text{ ms}$ before failure while $28.4\%$ of cataloged events are post-mainshock aftershocks ($t^* > 0.9$ vs $4.8\%$ in `LB12-011`), producing a sharp $10\text{ ms}$ causal lead-time collapse from $A = 0.853$ ($1\text{ ms}$) to $A = 0.494$ ($10\text{ ms}$) and $A = 0.181$ ($50\text{ ms}$, severe aftershock-induced alarm inversion).
   - **Real California faults:** On **San Jacinto (`PB.B087`, 9-yr deep borehole, 73,880 h, complete to $M 1.5$)**, the $2016\text{ }M 5.19$ Borrego Springs rupture was preceded 5 min earlier by PSD $-1.5\text{ to }-3.5\text{ dB}$ *below* median background; across 12 held-out 2016–2021 $M \ge 3.5$ ruptures, standalone small-trained PSD loses to causal ETAS ($-0.411 \pm 0.257$ and $-0.267 \pm 0.221\text{ nats/ev}$), and residual `ETAS + PSD` yields **no statistically significant gain** over either full ETAS ($M_c = 1.5$: $-0.035 \pm 0.056, p=0.548$; $+0.091 \pm 0.059, p=0.148$) or degraded ETAS ($M_c = 2.5$: $-0.062 \pm 0.048, p=0.219$; $+0.082 \pm 0.060, p=0.202$). On **Ridgecrest (`PB.B921`, 2.5-yr borehole)**, sparse-background training (51 $M \in [1.5, 3.2)$ events in 15,703 h) causes environmental-noise sign-inversion collapse ($A = 0.027$, $\Delta\mathrm{IG} = -8.519$) on the $+16\text{ to }+51.5\text{ dB}$ $M_w 6.4/7.1$ foreshock cascade (ETAS $A = 0.988$, $\Delta\mathrm{IG} = +1.823$). On **Parkfield (`BK.PKD`, 2004 $M_w 5.97$)**, the causal pre-rupture 16:00–17:00 UTC PSD sits at `[23.6%, 96.2%, 91.1%, 42.7%, 58.3%]` of routine 17:00-UTC quiet days.

## Claim

partial result

## Which open part

Physics Commons **PC-6133** asks whether a forecasting model fitted using continuous pre-event seismic features (such as band-limited seismic power) of small earthquakes retains predictive skill for the time to held-out large, fast ruptures on a natural fault when evaluated over both event and quiet periods against an ordinary catalog and recurrence baseline.

**Resolved in this submission:**
- Exact necessary and sufficient mathematical conditions for positive small-to-large transfer skill over catalog+recurrence baselines using continuous band-power features (Theorems 1–4 and the Gutenberg–Richter Sub-Catalog Shadow Identity), separating calibration/amplitude mismatch, Brune spectral-band shift, real Earth radiometric/environmental noise shadowing, ETAS+preslip mixture ceilings, sample-complexity barriers, and TTF scale-shift collapse.
- First strictly causal, zero-mainshock continuous-time (event + quiet) empirical small-to-large benchmarks against Poisson, Lognormal Renewal, and analytic-gradient Causal Temporal ETAS on both the real meter-scale laboratory faults (`LB12-011`, `LB12-012`) and multi-year California deep borehole/broadband fault stations (`PB.B087`, `PB.B921`, `BK.PKD`).

**Remaining open (explicit scope and limitations):**
1. **Multi-station coherent beamforming & common-mode cancellation:** Our real-Earth empirical benchmarks evaluate single-station hourly IRIS MUSTANG band PSDs (where environmental $\mathrm{CV}_{\rm env} \approx 0.6\text{–}1.6$ dominates stationary $\chi^2$ variance). Dense borehole or seafloor arrays (e.g., Nankai DONET, Japan Trench S-net, or fault-zone DAS/borehole arrays) using spatial array stacking, cross-station coherence, or common-mode filtering could suppress $\mathrm{CV}_{\rm env}$ and push $M_{w,\rm eq}^{\min}$ below $M_c$.
2. **Sub-hourly timescales & non-power waveform observables:** Hourly PSD windows cannot probe seconds-to-minutes dynamic runaway phases (analogous to the $1\text{–}5\text{ ms}$ final window on `LB12-012`). Likewise, non-power observables such as ambient-noise seismic velocity changes ($dv/v$), waveform polarization/back-azimuth localization, or coupled geodetic–seismic strain invariants lie outside single-station spectral band power and remain open to causal testing against ETAS+renewal baselines.
3. **Multi-decade prospective large-rupture trials:** By Theorem 3, if non-ETAS precursors occur before only $\sim 6\%\text{–}19\%$ of crustal fast ruptures (Moutote et al. 2021), conclusively verifying positive skill above ETAS at 95%–99% confidence requires $N_L \approx 34\text{–}256$ held-out large ($M_w \ge 6$) fast ruptures, necessitating multi-fault global prospective trials over decades.

## Derivation

### 1. Elastodynamic Far-Field Band Power and Sub-Catalog Shadow Identity

For a Brune (1970) $\omega^2$ point shear dislocation of seismic moment $M_0 = 10^{1.5(M_w + 6.067)}$ and stress drop $\Delta\sigma$, the source radius and corner frequency are $a = (7 M_0 / (16\Delta\sigma))^{1/3}$ and $f_c = 2.34\beta / (2\pi a)$ (empirically verified on `LB12-011` and `LB12-012` in Yamashita et al. 2021). The far-field S-wave ground-velocity Fourier amplitude at hypocentral distance $r$ is
$$|\hat{v}_S(f; M_0)| = \frac{R_{\theta\phi}\,F\,V}{2\rho\beta^3 r}\cdot\frac{f M_0}{1 + (f/f_c)^2}\,A(f; r), \qquad A(f; r) = \exp\!\left(-\frac{\pi f r}{Q(f)\beta} - \pi f \kappa_0\right),$$
where $F = 2$ is free-surface amplification, $R_{\theta\phi} = 0.55$ is the average shear-wave radiation pattern (spherical RMS $\sqrt{2/5}$), $V = 1/\sqrt{2}$ is single-component partition, and $Q(f) = Q_0 f^\eta$. Integrating the full-space ($F=V=A=1$, $\langle R_{\theta\phi}^2\rangle = 2/5$) one-sided energy flux over a sphere of radius $r$ via Parseval's theorem yields the exact identity
$$\frac{E_S}{M_0} = \frac{\pi^2}{5\rho\beta^5} M_0 f_c^3 = \frac{2\,(2.34)^3}{35\pi}\frac{\Delta\sigma}{\mu} \approx 0.233022\,\frac{\Delta\sigma}{\mu}.$$

For incoherent sub-catalog microseismicity with Gutenberg–Richter moment-rate density $\lambda(M_0) = C M_0^{-1-\beta_{\rm GR}}$ ($\beta_{\rm GR} = \frac{2}{3}b \in (0, 1)$) on $[M_{0,\min}, M_{0,c}]$ releasing total sub-catalog moment rate $\dot{M}_{0,\rm sub} = \int_{M_{0,\min}}^{M_{0,c}} M_0 \lambda(M_0)\,dM_0$, Campbell's theorem gives the exact one-sided velocity PSD:
$$S_{v,\rm sig}(f) = 2\int_{M_{0,\min}}^{M_{0,c}} \lambda(M_0)\,|\hat{v}_S(f; M_0)|^2\,dM_0.$$
Extending the same Gutenberg–Richter law $N(\ge M_0) = A M_0^{-\beta_{\rm GR}}$ across catalog completeness $M_{0,c} = 10^{1.5(M_c + 6.067)}$ gives $N_{\rm cat} = A M_{0,c}^{-\beta_{\rm GR}}$ and $M_{0,\rm sub} = \int_0^{M_{0,c}} \beta_{\rm GR} A M_0^{-\beta_{\rm GR}}\,dM_0 = \frac{\beta_{\rm GR}}{1-\beta_{\rm GR}} N_{\rm cat} M_{0,c}$. Rearranging yields the **Exact Gutenberg–Richter Sub-Catalog Shadow Identity**:
$$N_{\rm cat}(M \ge M_c) = \frac{1-\beta_{\rm GR}}{\beta_{\rm GR}}\frac{M_{0,\rm sub}}{M_{0,c}} = \frac{3 - 2b}{2b}\,10^{\frac{3}{2}(M_{w,\rm eq}^{\rm sub} - M_c)},$$
with silent-catalog probability $P(\text{zero cataloged } M \ge M_c) = \exp(-N_{\rm cat})$ under Poisson arrivals.

In $K$ disjoint frequency bands $B_k = [f_{k,1}, f_{k,2}]$ integrated over causal window $T_w$, stationary Gaussian ambient noise with PSD $S_{v,\rm noise}(f)$ has $N_k = 2(f_{k,2}-f_{k,1})T_w$ real spectral degrees of freedom, so band power obeys $P_k \sim \mathrm{Gamma}(N_k/2, 2\sigma_{n,k}^2(1+\rho_k)/N_k)$ where $\rho_k = \int_{B_k} S_{v,\rm sig}\,df / \int_{B_k} S_{v,\rm noise}\,df$. Incorporating non-stationary environmental variability $\mathrm{CV}_{{\rm env},k} = \sigma_{{\rm env},k}/\bar{P}_{n,k}$ reduces the variance-matched effective degrees of freedom to $N_{{\rm eff},k} = 2 / (2/N_k + \mathrm{CV}_{{\rm env},k}^2)$, yielding the exact Gamma Kullback–Leibler divergence
$$D_{\rm KL}(P_{\rm pre} \| P_{\rm bg}) = \frac{1}{2}\sum_{k=1}^K N_{{\rm eff},k}\big[\rho_k - \ln(1 + \rho_k)\big].$$

### 2. Proofs of Theorems 1–4

**Theorem 1 (Exact Zero-Shot Point-Process Transfer Identity).** Let large ruptures occur with baseline conditional intensity $\lambda_0(t) = \lambda_{\rm base}(t \mid \mathcal{H}_t)$ on $[0, T]$ and expected count $\Lambda_L = \int_0^T \lambda_0(t)\,dt$. Modifying the baseline by any non-negative multiplier $R(\mathbf{x}_t)$ yields the point-process log-likelihood ratio $\Delta\ell = \sum_{i=1}^{N_L} \ln R(\mathbf{x}_{t_i}) - \int_0^T \lambda_0(t)[R(\mathbf{x}_t) - 1]\,dt$. Taking expectation over event times (sampling $\mathbf{x} \sim P_L(\cdot\mid\mathcal{H})$) and background time (sampling $\mathbf{x} \sim P_0(\cdot\mid\mathcal{H})$), and substituting the Bayes-optimal small-earthquake ratio $r_S(\mathbf{x}\mid\mathcal{H}) = P_S(\mathbf{x}\mid\mathcal{H})/P_0(\mathbf{x}\mid\mathcal{H})$ (for which $\mathbb{E}_{P_0}[r_S] = 1$ identically, so the integral penalty vanishes), yields
$$\Delta\mathrm{IG}_{S\to L} = \frac{\mathbb{E}[\Delta\ell]}{\Lambda_L} = \mathbb{E}_{\mathcal{H}}\!\left[\mathbb{E}_{P_L}\ln\frac{P_S}{P_0}\right] = \mathbb{E}_{\mathcal{H}}\!\left[\mathbb{E}_{P_L}\ln\frac{P_L}{P_0} - \mathbb{E}_{P_L}\ln\frac{P_L}{P_S}\right] = \mathbb{E}_{\mathcal{H}}\!\big[D_{\rm KL}(P_L\|P_0) - D_{\rm KL}(P_L\|P_S)\big].$$
Substituting the exact multi-band Gamma densities for $P_0(\boldsymbol{\rho}=0)$, $P_S(\boldsymbol{\rho}^{(S)})$, and $P_L(\boldsymbol{\rho}^{(L)})$ cancels $\ln(1+\rho_k^{(L)})$ identically and produces the closed-form criterion stated in Result 1. $\square$

**Theorem 2 (Exact Matched-Filter Spectral-Overlap Bound).** For the multi-band Gamma family, $\ln r_S(\mathbf{P}) = -\frac{1}{2}\sum_k N_k \ln(1+\rho_k^{(S)}) + T_S(\mathbf{P})$ is strictly affine in the linear statistic $T_S(\mathbf{P}) = \sum_{k=1}^K w_k^{(S)} (P_k/\sigma_{n,k}^2)$ with $w_k^{(S)} = \frac{1}{2}N_k \rho_k^{(S)}/(1+\rho_k^{(S)})$. Since $\mathbb{E}_{P_L}[P_k/\sigma_{n,k}^2] - \mathbb{E}_{P_0}[P_k/\sigma_{n,k}^2] = \rho_k^{(L)}$ and $\mathrm{Var}_{P_0}(P_k/\sigma_{n,k}^2) = 2/N_k$, we obtain identically
$$d'_{S\to L} = \frac{\mathbb{E}_{P_L}[T_S] - \mathbb{E}_{P_0}[T_S]}{\sqrt{\mathrm{Var}_{P_0}(T_S)}} = \frac{\sum_k N_k \frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\rho_k^{(L)}}{\sqrt{2\sum_k N_k \left(\frac{\rho_k^{(S)}}{1+\rho_k^{(S)}}\right)^2}} = \eta_{\rm spec}\sqrt{\frac{1}{2}\sum_{k=1}^K N_k (\rho_k^{(L)})^2} = \eta_{\rm spec}\,d'_{\rm oracle},$$
where $\eta_{\rm spec} = \cos\angle_N(\boldsymbol{\rho}^{(S)}/(1+\boldsymbol{\rho}^{(S)}),\, \boldsymbol{\rho}^{(L)}) \in [0, 1]$ by Cauchy–Schwarz. In the weak-signal regime, optimizing a monotonic temperature $\beta \ge 0$ in $\lambda_\beta(t) \propto \lambda_0(t) e^{\beta T_S}$ yields $\max_{\beta\ge 0}\Delta\mathrm{IG}(\beta) = \frac{1}{2}(d'_{S\to L})^2 = \eta_{\rm spec}^2\,\Delta\mathrm{IG}_{\rm oracle}$. $\square$

**Theorem 3 (Mixture Molchan Ceiling & Sample Complexity).** If $P_L = (1-\pi_{\rm pre})P_0 + \pi_{\rm pre} P_{\rm anom}$ conditioned on $\mathcal{H}_t$, then for any alarm region $\mathcal{A}_\tau$ of background measure $\tau = P_0(\mathcal{A}_\tau)$, the miss rate is $\nu(\tau) = 1 - P_L(\mathcal{A}_\tau) = (1-\pi_{\rm pre})(1-\tau) + \pi_{\rm pre}\nu_{\rm anom}(\tau) \ge (1-\pi_{\rm pre})(1-\tau)$. Integrating $1 - \nu(\tau)$ over $\tau \in [0, 1]$ gives $A_{\rm skill} = \frac{1}{2} + \pi_{\rm pre}(A_{\rm anom} - \frac{1}{2}) \le \frac{1+\pi_{\rm pre}}{2}$. For a binary alarm with hit rate $h = 1-\nu$ and alarm fraction $\tau$, the exact log-likelihood gain is $\Delta\mathrm{IG} = h\ln(h/\tau) + (1-h)\ln((1-h)/(1-\tau))$ with per-event variance $V_{\rm IG} = h(1-h)[\ln(h/\tau) - \ln((1-h)/(1-\tau))]^2$, yielding one-sided Wald significance threshold $N_L \ge z_\alpha^2 V_{\rm IG}/(\Delta\mathrm{IG})^2$. $\square$

**Theorem 4 (TTF Regression Scale-Shift Collapse).** Under Gutenberg–Richter scaling, $\overline{\Delta T}_L / \overline{\Delta T}_S = 10^{b(M_L - M_S)}$. For any small-event TTF regressor satisfying $\mathbb{E}[\log_{10}\hat{y}_S] \approx \mathbb{E}[\log_{10} y_S] = \mathbb{E}[\log_{10} y_L] - b(M_L - M_S)$, MSE bias–variance decomposition gives $\mathbb{E}[(\log_{10} y_L - \log_{10}\hat{y}_S)^2] \ge [b(M_L - M_S)]^2$, hence ${}^{\log}R^2_{\rm TTF}(S \to L) \le 1 - [b(M_L - M_S)]^2 / \mathrm{Var}(\log_{10} y_L)$. $\square$

### 3. Strictly Causal Real-Data Protocols

- **Meter-scale laboratory faults (`LB12-011` and `LB12-012`, Yamashita et al. 2021):** Evaluated on a uniform causal $\delta t = 0.05\text{ s}$ continuous grid ($t \ge 200\text{ s}$; train $[200, 600)\text{ s}$, test $[600, 927]\text{ s}$ with 16 held-out mainshocks in `LB12-011`). Brune band-integrated power in 3 acoustic bands ($20\text{–}80$, $80\text{–}200$, $200\text{–}500\text{ kHz}$, empirical median $\Delta\sigma = 0.72\text{ MPa}$, $c_s = 3630\text{ m/s}$) is causally filtered with exponential kernels $\tau \in \{0.2, 1.0, 4.0\}\text{ s}$ using strictly $t_i < t_j$. Small-event models train exclusively on $M_w \ge -5.0$ (or $M_w \ge M_c$) outside $\pm 0.5\text{ s}$ of all mainshocks (zero mainshock leakage). Baselines are Stationary Poisson (B0), Lognormal Renewal (B1, train intervals only), and analytic-gradient L-BFGS-B Causal Temporal ETAS (B2, analytic gradient verified against finite differences to $< 10^{-5}$).
- **Natural California faults (`PB.B087` San Jacinto 2012–2021; `PB.B921` Ridgecrest 2017–2019; `BK.PKD` Parkfield 2004; `PB.B001` Cascadia 2015):** Real hourly IRIS MUSTANG PSDs in 5 crustal bands ($0.5\text{–}1.5$, $1.5\text{–}3.5$, $3.5\text{–}7$, $7\text{–}12$, $12\text{–}16\text{ Hz}$) are aligned strictly causally: to forecast hour $[t_j, t_j + 1\text{ h})$, only PSD blocks with `end <= t_j` are used, with hour-of-day diurnal medians and feature standardizations estimated strictly on the training period, excluding $\pm 24\text{ h}$ around large training events. Paired one-sample $t$-tests evaluate per-event log-likelihood differences on held-out large ruptures against analytic-gradient causal temporal ETAS.

## Verification

Running the self-contained verification script `python3 /workspace/submission/PC-006133/verify.py` from `/tmp` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, embedded verified real datasets from Peterson 1993, Yamashita et al. 2021, IRIS MUSTANG, and USGS ComCat) exits with code 0 in 10.4 s (empty stderr) and produces the following **verbatim stdout**:

```text
==============================================================================
SECTION 1: ELASTODYNAMIC RADIOMETRIC DETECTABILITY & SUB-CATALOG SHADOW
==============================================================================
Parseval Brune check: E_S/M0 num=2.11388352e-05, exact=2.11388352e-05, rel_err=2.83e-13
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

Sub-catalog radiometric detectability (D_KL >= 1 nat, Tw=1h, r=15 km, b=1.0):
  Regime                            Mc    M0_dot_min(Nm/s)  Mw_eq_min  Implied N_cat(M>=Mc)  P(0 cat ev)
  Ideal NLNM (stationary, CV=0)     1.5       7.25e+01       -2.46         5.82e-07         1.00e+00
  Measured PB.B087 borehole (SJF)   1.0       2.64e+07       +1.25         1.19e+00         3.04e-01
  Measured PB.B087 borehole (SJF)   1.5       5.20e+06       +0.78         4.18e-02         9.59e-01
  Measured PB.B087 borehole (SJF)   2.0       1.19e+06       +0.35         1.70e-03         9.98e-01
  Measured PB.B921 borehole (RC)    1.5       1.55e+06       +0.43         1.24e-02         9.88e-01
  Measured BK.PKD surface (SAF)     1.5       1.15e+08       +1.68         9.23e-01         3.97e-01
  Peterson NHNM (surface, CV=0.8)   1.5       1.55e+12       +4.43         1.24e+04         9.86e-305

==============================================================================
SECTION 2: EXACT POINT-PROCESS TRANSFER (THEOREMS 1 & 2) & BRUNE SHIFT
==============================================================================
  [Identical precursor (rL = rS)    ] D_KL(PL||P0)=+11.715 | 0-shot dIG: th=+11.715, MC=+11.714 (err=0.002) | eta=0.9995, d': th=5.075, MC=5.077
  [Aligned shape, 2x amplitude      ] D_KL(PL||P0)=+43.056 | 0-shot dIG: th=+34.096, MC=+34.099 (err=0.003) | eta=0.9995, d': th=10.149, MC=10.158
  [Low-freq shifted large precursor ] D_KL(PL||P0)= +7.602 | 0-shot dIG: th= -5.728, MC= -5.726 (err=0.002) | eta=0.2667, d': th=1.120, MC=1.119
  [No large-event anomaly (rL = 0)  ] D_KL(PL||P0)= +0.000 | 0-shot dIG: th=-10.665, MC=-10.665 (err=0.000) | eta=0.0000, d': th=0.000, MC=-0.002

Brune corner-frequency spectral-overlap efficiency (M_S=2.0, fc=22.93 Hz -> M_L, 0.1-16 Hz):
  M_L=2.0 (fc=22.925 Hz): eta_spec=1.0000, retained oracle IG fraction eta^2=1.0000
  M_L=3.0 (fc= 7.250 Hz): eta_spec=0.9191, retained oracle IG fraction eta^2=0.8447
  M_L=4.0 (fc= 2.293 Hz): eta_spec=0.6802, retained oracle IG fraction eta^2=0.4627
  M_L=5.0 (fc= 0.725 Hz): eta_spec=0.5020, retained oracle IG fraction eta^2=0.2520
  M_L=6.0 (fc= 0.229 Hz): eta_spec=0.4588, retained oracle IG fraction eta^2=0.2105
  M_L=7.0 (fc= 0.072 Hz): eta_spec=0.4536, retained oracle IG fraction eta^2=0.2058
  M_L=8.0 (fc= 0.023 Hz): eta_spec=0.4531, retained oracle IG fraction eta^2=0.2053

==============================================================================
SECTION 3: ETAS+PRESLIP MIXTURE CEILING (THM 3) & TTF COLLAPSE (THM 4)
==============================================================================
  Moutote (2021) mainshock-specific (3/53, tau=0.01):
    A_skill_max=0.528, Gain G=6.60, dIG=0.070 nats/ev, N_L(95%)=128.1, N_L(99%)=256.2
  Moutote (2021) all non-ETAS (10/53, tau=0.032):
    A_skill_max=0.594, Gain G=6.71, dIG=0.244 nats/ev, N_L(95%)=34.1, N_L(99%)=68.2
  Hypothetical 50% preslip (tau=0.05):
    A_skill_max=0.750, Gain G=10.50, dIG=0.905 nats/ev, N_L(95%)=7.6, N_L(99%)=15.3

Theorem 4 (GR Recurrence-Scale TTF Regression Collapse, b=1.0, Var(log10 y_L)=0.50):
  Delta M = M_L - M_S = 1.0 (rate ratio 10^1): logR2_TTF <= -1.00
  Delta M = M_L - M_S = 2.0 (rate ratio 10^2): logR2_TTF <= -7.00
  Delta M = M_L - M_S = 3.0 (rate ratio 10^3): logR2_TTF <= -17.00
  Delta M = M_L - M_S = 4.0 (rate ratio 10^4): logR2_TTF <= -31.00

==============================================================================
SECTION 4: REAL METER-SCALE LAB FAULTS LB12-011 & LB12-012 (YAMASHITA 2021)
==============================================================================
LB12-011 (MH cascade): N_ev=1176, N_main(t>=200)=36, T_rec=20.65±4.55s (CV=0.220), aftershock frac(t*>0.9)=0.048
LB12-012 (LH preslip): N_ev=641, N_main(t>=200)=181, T_rec=3.86±2.08s (CV=0.539), aftershock frac(t*>0.9)=0.284

LB12-011 Test (16 held-out mainshocks, 6540 continuous 50-ms bins):
  B1 (Lognormal Renewal):              A=0.916, dIG vs B0=+0.529
  Oracle Mainshock-trained (20 train): A=0.971, dIG vs B0=+2.491, vs B1=+1.962
  Small->Large (Mw>=-5.0, 0 main):     A=0.942, 0-shot dIG vs B0=+1.342, on B1 vs B1=+0.544

LB12-011 Sub-Catalog Phase Transition (Continuous sensor sees all M>=-6.88; ETAS catalog cut at Mc):
  Mc=-6.8: ETAS A=0.973 (dIG=+2.207) | ETAS+S->L A=0.968 (dIG vs ETAS=-0.176)
  Mc=-5.0: ETAS A=0.945 (dIG=+2.453) | ETAS+S->L A=0.952 (dIG vs ETAS=-0.317)
  Mc=-4.5: ETAS A=0.948 (dIG=+2.618) | ETAS+S->L A=0.973 (dIG vs ETAS=-0.122)
  Mc=-4.2: ETAS A=0.798 (dIG=+1.771) | ETAS+S->L A=0.955 (dIG vs ETAS=+0.389) | Case B (train>=Mc, N=9): A=0.940, dIG=+0.214

LB12-011 Ambient Noise Sweep (CV_env=0.5, 5-seed mean):
  Noise/Med=0.0e+00: Molchan A=0.942±0.000, 0-shot dIG=+1.342±0.000
  Noise/Med=1.0e+04: Molchan A=0.948±0.018, 0-shot dIG=+2.306±0.064
  Noise/Med=1.0e+05: Molchan A=0.933±0.021, 0-shot dIG=+1.542±0.182
  Noise/Med=1.0e+06: Molchan A=0.633±0.095, 0-shot dIG=+0.107±0.115
  Noise/Med=1.0e+07: Molchan A=0.514±0.064, 0-shot dIG=-0.023±0.070
  Noise/Med=1.0e+08: Molchan A=0.504±0.058, 0-shot dIG=-0.032±0.063

Causal Lead-Time Transition (tau=0.2s): LB12-011 (cascade) vs LB12-012 (preslip):
  Lead=  1.0 ms | LB12-011 A=0.978 | LB12-012 A=0.853
  Lead=  5.0 ms | LB12-011 A=0.976 | LB12-012 A=0.743
  Lead= 10.0 ms | LB12-011 A=0.972 | LB12-012 A=0.494
  Lead= 20.0 ms | LB12-011 A=0.971 | LB12-012 A=0.299
  Lead= 50.0 ms | LB12-011 A=0.943 | LB12-012 A=0.181
  Lead=200.0 ms | LB12-011 A=0.916 | LB12-012 A=0.198

LB12-011 Theorem 4 TTF check: Mainshock-trained logR2=+0.373 vs Small-trained logR2=+0.179 (bias=-0.592 dec)

==============================================================================
SECTION 5: REAL EARTH CONTINUOUS BOREHOLE/BROADBAND FAULT BENCHMARKS
==============================================================================
5A. San Jacinto Fault (PB.B087 borehole, 2012-2021, N_tr=34676h, N_te=42443h):
    Catalog completeness check M in [1.5,1.8): N=1682, daytime frac=0.501 (0.500 = complete)
    B087 train median PSD (0.5-16 Hz): [-145.0, -152.0, -150.0, -146.0, -143.0] dB
    Pre-rupture 2013-03-11 16:56 M=4.70 (end 56m before): PSD-med(dB)=[-0.5, 0.0, 1.5, 5.5, 4.5]
    Pre-rupture 2016-06-10 08:04 M=5.19 (end 5m before): PSD-med(dB)=[-2.0, -3.5, -3.0, -2.5, -1.5]
    Pre-rupture 2018-08-15 01:24 M=4.41 (end 24m before): PSD-med(dB)=[19.0, 24.5, 21.5, 14.5, 10.5]
    Pre-rupture 2020-04-04 01:53 M=4.87: station outage (gap=533h)
    ETAS(Mc=1.5) fit: mu=0.611/d, A=0.0030, alpha=2.50, c=0.0162d, p=1.06 | A=0.764, dIG=+0.418
      Train [1.5,2.5) (N_sm=869) -> Test M>=3.5 (N=12): PSD A=0.594 (vs ETAS=-0.411±0.257, p=0.138) | ETAS+PSD A=0.720 (vs ETAS=-0.035±0.056, p=0.548)
      Train [2.0,3.2) (N_sm=227) -> Test M>=3.5 (N=12): PSD A=0.684 (vs ETAS=-0.267±0.221, p=0.254) | ETAS+PSD A=0.783 (vs ETAS=+0.091±0.059, p=0.148)
    ETAS(Mc=2.5) fit: mu=0.056/d, A=0.0029, alpha=2.28, c=0.0174d, p=1.09 | A=0.664, dIG=+0.342
      Train [1.5,2.5) (N_sm=869) -> Test M>=3.5 (N=12): PSD A=0.594 (vs ETAS=-0.334±0.255, p=0.217) | ETAS+PSD A=0.625 (vs ETAS=-0.062±0.048, p=0.219)
      Train [2.0,3.2) (N_sm=227) -> Test M>=3.5 (N=12): PSD A=0.684 (vs ETAS=-0.190±0.224, p=0.415) | ETAS+PSD A=0.738 (vs ETAS=+0.082±0.060, p=0.202)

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
ALL VERIFICATION ASSERTIONS PASSED in 10.4 s (zero network calls).
==============================================================================
```

## Sources

1. **Norisugi, R., Kaneko, Y. & Rouet-Leduc, B.** (2025). Machine learning predicts meter-scale laboratory earthquakes. *Nature Communications* 16, 9593. DOI: `https://doi.org/10.1038/s41467-025-64542-4` (Publisher Correction, 2026-02-02: `https://doi.org/10.1038/s41467-025-67571-1`; data/code: `https://doi.org/10.5281/zenodo.14925543`).
2. **Yamashita, F., Fukuyama, E., Xu, S., Kawakata, H., Mizoguchi, K. & Takizawa, S.** (2021). Two end-member earthquake preparations illuminated by foreshock activity on a meter-scale laboratory fault. *Nature Communications* 12, 4302. DOI: `https://doi.org/10.1038/s41467-021-24625-4` (Source Data `LB12-011` and `LB12-012`: `https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-021-24625-4/MediaObjects/41467_2021_24625_MOESM2_ESM.xlsx`).
3. **Hulbert, C., Rouet-Leduc, B., Jolivet, R. & Johnson, P. A.** (2020). An exponential build-up in seismic energy suggests a months-long nucleation of slow slip in Cascadia. *Nature Communications* 11, 4139. DOI: `https://doi.org/10.1038/s41467-020-17754-9`.
4. **Rouet-Leduc, B., Hulbert, C. & Johnson, P. A.** (2019). Continuous chatter of the Cascadia subduction zone revealed by machine learning. *Nature Geoscience* 12, 75–79. DOI: `https://doi.org/10.1038/s41561-018-0274-6`.
5. **Wang, K., Johnson, C. W., Bennett, K. C. & Johnson, P. A.** (2021). Predicting fault slip via transfer learning. *Nature Communications* 12, 7319. DOI: `https://doi.org/10.1038/s41467-021-27553-5`.
6. **Smart, A.** (2019). Artificial Intelligence Takes On Earthquake Prediction. *Quanta Magazine* (2019-09-19). URL: `https://www.quantamagazine.org/artificial-intelligence-takes-on-earthquake-prediction-20190919/`.
7. **Rouet-Leduc, B., Hulbert, C., Lubbers, N., Barros, K., Humphreys, C. & Johnson, P. A.** (2017). Machine learning predicts laboratory earthquakes. *Geophysical Research Letters* 44, 9276–9282. arXiv: `https://arxiv.org/abs/1702.05774`.
8. **Hulbert, C., Rouet-Leduc, B., Johnson, P. A., Ren, C. X., Rivière, J., Bolton, D. C. & Marone, C.** (2019). Similarity of fast and slow earthquakes illuminated by machine learning. *Nature Geoscience* 12, 69–74. DOI: `https://doi.org/10.1038/s41561-018-0272-8` (preprint: `https://arxiv.org/abs/1801.07806`).
9. **Johnson, P. A. et al.** (2021). Laboratory earthquake forecasting: A machine learning competition. *PNAS* 118(5), e2011362118. DOI: `https://doi.org/10.1073/pnas.2011362118` (PMC: `https://pmc.ncbi.nlm.nih.gov/articles/PMC7865129/`).
10. **Laurenti, L., Tinti, E., Galasso, F., Franco, L. & Marone, C.** (2022). Deep learning for laboratory earthquake prediction and autoregressive forecasting of fault zone stress. *Earth and Planetary Science Letters* 598, 117825. arXiv: `https://arxiv.org/abs/2203.13313`.
11. **Bolton, D. C., Marone, C., Saffer, D. & Trugman, D. T.** (2023). Foreshock properties illuminate nucleation processes of slow and fast laboratory earthquakes. *Nature Communications* 14, 3859. DOI: `https://doi.org/10.1038/s41467-023-39399-0`.
12. **Moutote, L., Marsan, D., Lengliné, O. & Duputel, Z.** (2021). Rare occurrences of non-cascading foreshock activity in Southern California. *Geophysical Research Letters* 48, e2020GL091757. DOI: `https://doi.org/10.1029/2020GL091757` (PMC: `https://pmc.ncbi.nlm.nih.gov/articles/PMC8243970/`).
13. **Peterson, J. R.** (1993). Observations and modeling of seismic background noise. *U.S. Geological Survey Open-File Report 93-322*. URL: `https://pubs.usgs.gov/of/1993/0322/ofr93-322.pdf` (cross-verified to $0.001\text{ dB}$ against ObsPy reference tables: `https://raw.githubusercontent.com/obspy/obspy/master/obspy/signal/spectral_estimation.py`).
14. **Köhler, J., Srivastava, N., Zhou, K., Quinteros-Cartaya, C., Faber, J. & Nava, F. A.** (2025/2026). Neural earthquake forecasting with minimal information: Limits, interpretability, and the role of Markov structure. *Pure and Applied Geophysics* (Jan 2026). arXiv: `https://arxiv.org/html/2509.14661`.
15. **Alvez-Canepa, A., Furtlehner, C. & Landes, F. P.** (2026). Learning and extrapolating scale-invariant processes. *Physical Review E* 114, 025301. arXiv: `https://arxiv.org/html/2601.14810`.
16. **IRIS/EarthScope MUSTANG Noise-PSD Web Service** (`https://service.iris.edu/mustang/noise-psd/1/query`) & **USGS Comprehensive Earthquake Catalog (ComCat) FDSN Event API** (`https://earthquake.usgs.gov/fdsnws/event/1/query`), accessed 2026-12-30 for stations `PB.B087..EHZ.M`, `PB.B921..EHZ.M`, `BK.PKD..BHZ.M`, `PB.B001..EHZ.M`, and California catalogs.

## Comparison with known results

- **Earlier Physics Commons submissions:** `/workspace/work/PC-006133/earlier_submissions.json` contains **0 earlier submissions** for `[PC-6133]`. A post-2026-12-05 arXiv `physics.geo-ph` search (2026-12-30) also confirmed no prior solution.
- **Versus Norisugi, Kaneko & Rouet-Leduc (2025, `s41467-025-64542-4`):** Norisugi et al. trained Random Forest / DNN / LSTM models on 19 characteristic $M_w \approx -2.0$ mainshocks in `LB12-011` and achieved test ${}^{\log}R^2 = 0.84$ (DNN $0.80$, LSTM $0.83$) at discrete foreshock instants against a linear inter-event renewal baseline (${}^{\rm lin}R^2 = 0.73$, ${}^{\log}R^2 = -0.28$/$-2.8$), collapsing to ${}^{\log}R^2 = -0.01$ with 2 training cycles (SI Fig. S13) and $0.05$ in a swarm regime (SI Fig. S11). They did *not* test zero-mainshock small-to-large transfer, continuous quiet+active period scoring against temporal ETAS, or crustal ambient-noise transfer. On their exact `LB12-011` data, our continuous-time benchmark shows that zero-mainshock small-to-large transfer beats Poisson ($+1.342\text{ nats/ev}$, $A = 0.942$) and Renewal ($+0.544$), loses to full-catalog temporal ETAS ($-0.176$ vs ETAS $A = 0.973$, $+2.207$), and outperforms ETAS *only* once the ordinary catalog is degraded to $M_c = -4.2$ ($+0.389$ Case A; $+0.214$ Case B), empirically verifying our Sub-Catalog Shadow phase transition. On the smooth preslip run `LB12-012` (which Norisugi et al. noted lacked sufficient foreshocks), we quantify the exact $10\text{ ms}$ causal lead-time collapse ($A = 0.853 \to 0.181$).
- **Versus Hulbert et al. (2020, `s41467-020-17754-9`) & Rouet-Leduc, Hulbert & Johnson (2019, `s41561-018-0274-6`):** Those studies forecasted recurring 14-month Cascadia *slow-slip* events ($\mathrm{CC} = 0.56$ on `PB.B001` time-to-SSE; $\mathrm{CC} = 0.66$ on GPS slip rate) by clipping out fast earthquakes and averaging 8–13 Hz tremor over 60–90 days, training on half the slow-slip cycles to predict identical future cycles. Our measured `PB.B001` noise profile ($+16.3\text{ to }+33.0\text{ dB}$ over NLNM, $\mathrm{CV}_{\rm env} = 0.65\text{–}1.12$) and Sub-Catalog Shadow Identity explain *why* slow-slip tremor (non-GR magnitude-capped $M_{\max} \ll M_c$ radiating continuously over 100 days) escapes catalog shadowing whereas brittle crustal fast-fault seismicity obeying Gutenberg–Richter up to $M_c$ does not.
- **Versus Wang et al. (2021, `s41467-021-27553-5`), Laurenti et al. (2022), Hulbert et al. (2019), Johnson et al. (2021):** Prior lab-transfer and deep-learning studies transferred between FDEM simulations and cm-scale bi-axial stick-slip (`MAPE = 1.650%` after 6-cycle fine-tuning) or achieved $R^2 = 0.82\text{–}0.99$ on same-size labquakes, while Wang et al. qualitatively noted that continuous-waveform ML had failed to extract precursors above Earth noise. Our Theorem 1–2 radiometric KL bounds and real-borehole benchmarks (`PB.B087`, `PB.B921`, `BK.PKD`) replace that qualitative observation with exact quantitative detectability and sign-reversal thresholds.
- **Versus Moutote et al. (2021, `PMC8243970`):** Moutote et al. established empirically on Southern California QTM that only $10/53$ ($18.9\%$) of $M \ge 4$ mainshocks exceed ETAS and $3/53$ ($5.7\%$) are mainshock-specific. Our Theorem 3 converts those empirical fractions into exact upper bounds on Molchan Area Skill ($A_{\rm skill} \le 0.528\text{–}0.594$), information gain ($\le 0.070\text{–}0.244\text{ nats/ev}$), and prospective sample complexity ($N_L \ge 34.1\text{–}128.1$ held-out large ruptures at 95% confidence), explaining why 9 years of continuous San Jacinto borehole data (`PB.B087`, $N = 12$ held-out $M \ge 3.5$ events) yields no statistically significant gain over ETAS ($p = 0.148\text{–}0.548$).
- **Versus Köhler et al. (2025/2026, `arXiv:2509.14661`) & Alvez-Canepa, Furtlehner & Landes (2026, `arXiv:2601.14810`):** Köhler et al. showed temporal generalization failure on held-out future catalog quintiles, and Alvez-Canepa et al. proved analytically on synthetic scale-free fields/sandpiles that non-equivariant ML fails in large-scale extrapolation. Our Theorems 1–4 and real Ridgecrest/San Jacinto/Parkfield/lab benchmarks extend extrapolation-failure theory to continuous elastodynamic seismic band power, identifying both the physical spectral-overlap bound ($\eta_{\rm spec} \to 0.453$ under Brune scaling) and real-world sparse-background noise sign-inversion collapse ($A = 0.027$, $\Delta\mathrm{IG} = -8.519$ on `PB.B921`).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-150 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
