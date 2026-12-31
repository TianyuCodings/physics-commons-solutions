# PC-5114: Finite-Horizon Predictability, Spatial Dilution, and Zero-Leakage Causal Multi-Swarm Evidence for Externally-Driven Nonstationary ETAS Forecasting in California

## Result

We establish four mathematical theorems governing next-day space-time predictability of nonstationary externally-driven Epidemic-Type Aftershock Sequence (ETAS) models against stationary and adaptive catalog-only ETAS, and test their predictions in a strict zero-leakage causal out-of-sample benchmark (with coordinate centers, spatial grids, static background KDEs, 400-day self-consistent ETAS MLEs, external driver parameters, and NBD dispersion parameters calibrated strictly on training-period data only, and spatial cell probabilities integrated analytically without cell-center aliasing) across **8 independent real California swarm evaluations** spanning 5 fault, geothermal, and caldera regions ($5{,}908$ out-of-sample target earthquakes from USGS ComCat, $19{,}074$ daily Nevada Geodetic Laboratory GNSS epochs, and $4{,}019$ daily USGS NWIS hydrological discharge observations; 2005–2026, including post-2019 swarms):

1. **Exact Count–Space KL Decomposition, Branching Contraction, and Finite-Horizon Renewal Amplification (Theorem 1):**
   - For any $\mathcal{F}_t$-predictable intensity $\hat\lambda(t,\mathbf{x}) = \hat\Lambda(t)\hat f(\mathbf{x}\mid t)$, expected log-likelihood regret and Information Gain Per Earthquake ($\mathrm{IGPE}$) factorize additively into rate (count) and spatial (location) divergences: $\mathrm{IGPE} = \mathrm{IGPE}_{\mathrm{cnt}} + \mathrm{IGPE}_{\mathrm{spc}}$ (Identity 1.1; verified to $4.26\times 10^{-14}$).
   - Pointwise exogenous KL divergence satisfies the non-asymptotic contraction sandwich $\frac{\min(\mu,\hat\mu)}{\min(\mu,\hat\mu)+\psi} D_{\mathrm{KL}}(\mu\|\hat\mu) \le D_{\mathrm{KL}}(\mu+\psi\|\hat\mu+\psi) \le \frac{\max(\mu,\hat\mu)}{\max(\mu,\hat\mu)+\psi} D_{\mathrm{KL}}(\mu\|\hat\mu)$ and is strictly convex in $\psi \ge 0$. By Jensen's inequality on $\psi$, the adiabatic mean-field IGPE $\mathrm{IGPE}_{\mathrm{inst}}^{\mathrm{adiab}} = \mathbb{E}[\eta\ln\frac{\eta}{n\eta+1-n}]$ (which itself satisfies the excursion bound $\le \ln(1/n)$, $\approx \frac{1}{2}(1-n)^2\mathrm{CV}^2(\mu)$ at small $\mathrm{CV}$) is a **lower bound** on the exact stochastic continuous-time IGPE; stochastic Hawkes fluctuations in $\psi(t)$ enhance small-$\mathrm{CV}$ continuous-time IGPE above the adiabatic mean-field value by the intermittency factor $\mathcal{J}_{\mathrm{stoch}} = \bar\lambda\,\mathbb{E}[1/\lambda^*] \ge 1$ (Theorem 1.2). This explains why Hainzl, Dahm & Tramelli (2026) found modest continuous-time AIC/IGPE separation between constant-$\mu$ ETAS and deformation-driven RS+ETAS when the branching ratio $n$ is large.
   - Moving from continuous time ($\Delta\to 0$) to an operational next-day forecast horizon ($\Delta = 1\text{ d}$), the Volterra renewal equation $m = \bar\mu + \psi_{\mathrm{hist}} + (ng_t)*m$ amplifies exogenous count leverage from $(1-n)$ to $\phi_\Delta = (1-n)\overline{M}_\Delta \in [1-n,1]$ via the intra-window progeny multiplier $M(u) = 1 + \int_0^u \Phi(v)\,dv \in [1+nG(u), (1-nG(u))^{-1}]$. At small $\mathrm{CV}$, the pure renewal amplification factor is $\overline{M}_\Delta^2$ ($2.492\times$ for exponential Hawkes $n=0.70, \omega=2.0, \Delta=1\text{ d}$; $2.21\times$ for Omori $c=0.005\text{ d}, p=1.15, n=0.70$), and the intermittency-adjusted next-day-to-continuous-time IGPE ratio is $\overline{M}_\Delta^2(\mathcal{J}_{1\mathrm{d}}/\mathcal{J}_{\mathrm{stoch}})$ (Theorem 1.3; verified in a $129{,}494$-event Ogata-thinning Cox–Hawkes Monte Carlo: $2.18\times$ observed vs $\overline{M}_{1\mathrm{d}}^2(\mathcal{J}_{1\mathrm{d}}/\mathcal{J}_{\mathrm{stoch}}) = 2.492 \times (1.161/1.255) = 2.31\times$ analytical).

2. **Martingale Deconvolution, Exact Wiener–Kalman Catalog Ceiling, Endo–Exo Branching Bias, and All-Lag External-Proxy Phase Boundary (Theorem 2):**
   - Deconvolving triggering via $dY(t) \equiv dN(t) - \psi(t)\,dt = \mu(t)\,dt + dM(t)$ yields white-noise observations of a strictly exogenous $\mu(t)$ with flat spectral density $R_{\mathrm{obs}} = \bar\mu/(1-n)$ (Lemma 2.0).
   - For an Ornstein–Uhlenbeck exogenous fluctuation with variance $\sigma_\mu^2 = \bar\mu^2 V_\mu$ and correlation time $\tau_c$, all causal linear catalog-only filters are governed by one dimensionless observability number $\gamma_{\mathrm{cat}} \equiv 2(1-n)(\bar\mu\tau_c)V_\mu$: the Wiener–Kalman ceiling is $R^2_{\mathrm{cat}}(\Delta) = e^{-2\Delta/\tau_c}\frac{\sqrt{1+\gamma_{\mathrm{cat}}}-1}{\sqrt{1+\gamma_{\mathrm{cat}}}+1}$, strictly dominating any unshrunk boxcar lookback window (Llenos & Michael, 2019). Matching the exact zero-frequency Fano factor $\mathrm{FF}_\infty = (1+\gamma_{\mathrm{cat}})/(1-n)^2$ with a stationary-background ETAS model inflates the inferred branching ratio to $\hat n_{\mathrm{eff}} = 1 - \frac{1-n}{\sqrt{1+\gamma_{\mathrm{cat}}}} > n$ (Corollary 2.3), explaining why stationary ETAS MLE pins the infinite-horizon branching ratio against the subcritical optimizer cap $\hat n \le 0.94$ on strongly transient California swarms (400-day effective branching ratio $n_{400} = n G(400) \in [0.44, 0.83]$), whereas at The Geysers steady geothermal injection yields a low 400-day effective branching ratio $n_{400} = 0.296$ (~75% exogenous background).
   - An independent geophysical proxy with dimensionless SNR $\gamma_{\mathrm{ext}}$, $\alpha_{\mathrm{ext}} \equiv \sqrt{1+\gamma_{\mathrm{ext}}}$, and lag $\tau_{\mathrm{lag}}$ ($\tau_{\mathrm{lag}} > 0$ for operational telemetry latency; $\tau_{\mathrm{lag}} < 0$ when deformation or injection physically leads delayed seismicity) achieves the exact $C^1$ piecewise predictability (Theorem 2.2):
     $$R^2_{\mathrm{ext}}(\Delta,\tau_{\mathrm{lag}}) = \begin{cases}
     e^{-2(\Delta+\tau_{\mathrm{lag}})/\tau_c}\,\dfrac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}+1}, & \Delta + \tau_{\mathrm{lag}} \ge 0 \;\;(\text{prediction / filtering}),\\[8pt]
     \dfrac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}+1} + \dfrac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}(\alpha_{\mathrm{ext}}+1)}\!\left(1 - e^{-2\alpha_{\mathrm{ext}}|\Delta+\tau_{\mathrm{lag}}|/\tau_c}\right), & \Delta + \tau_{\mathrm{lag}} < 0 \;\;(\text{fixed-lag smoothing}),
     \end{cases}$$
     where leads longer than the horizon ($\tau_{\mathrm{lag}} < -\Delta$) strictly exceed the filtering value $(\alpha_{\mathrm{ext}}-1)/(\alpha_{\mathrm{ext}}+1)$ via fixed-lag Kalman–Bucy smoothing and approach the non-causal Wiener smoother limit $1 - \alpha_{\mathrm{ext}}^{-1}$ as $\tau_{\mathrm{lag}} \to -\infty$ (verified against exact Toeplitz Schur complements to max error $4.33\times 10^{-6}$). Pure external driving beats optimal catalog-only adaptive ETAS iff $R^2_{\mathrm{ext}}(\Delta,\tau_{\mathrm{lag}}) > R^2_{\mathrm{cat}}(\Delta)$. Joint Kalman fusion ($\gamma_{\mathrm{fus}} = \gamma_{\mathrm{cat}} + \gamma_{\mathrm{ext}}$ at $\tau_{\mathrm{lag}} = 0$) strictly dominates both streams whenever $\gamma_{\mathrm{cat}}, \gamma_{\mathrm{ext}} > 0$ and falls back safely to optimal catalog-only filtering when $\gamma_{\mathrm{ext}} = 0$.

3. **Single-Kernel Anisotropy Penalty, Mixture Representation, and the Spatial Dilution Paradox (Theorems 3–4):**
   - For a migrating anisotropic Gaussian fault conduit of aspect ratio $a = \sqrt{\lambda_\parallel/\lambda_\perp}$, any **single isotropic Gaussian** spatial kernel incurs the exact irreducible KL penalty $\ln\frac{a + a^{-1}}{2}$ (Theorem 3; $0.6381\text{ nats/event}$ at $a=3.5$). This penalty applies strictly to a single isotropic Gaussian and **not** to mixtures of isotropic kernels: because $\mathcal{N}(\mathbf{x}_c, \Sigma_d)$ admits an exact continuous location mixture of isotropic Gaussians $\mathcal{N}(\mathbf{x}_c + s\mathbf{e}_\parallel, \lambda_\perp I_2)$ along strike, multi-event isotropic kernel mixtures reduce the anisotropy KL divergence arbitrarily close to zero (exact quadrature KL $= 7.43\times 10^{-10}$ at $K=64$ components).
   - **Theorem 4 (Spatial Dilution Paradox)** proves that boosting a purely temporal background $\hat\mu(t) > \mu_0$ on a static regional spatial map $f_0(\mathbf{x})$ while active swarm events localize to a conduit patch of prior mass $\epsilon = f_0(A_{\mathrm{sw}}) \ll 1$ induces a strict spatial penalty $\Delta\mathrm{IGPE}_{\mathrm{spc}} = \ln\frac{\Psi_{\mathrm{loc}} + \epsilon\overline{M}_1\hat\mu}{\Psi_{\mathrm{loc}} + \epsilon\overline{M}_1\mu_0} - \ln\frac{\Psi_{\mathrm{loc}} + \overline{M}_1\hat\mu}{\Psi_{\mathrm{loc}} + \overline{M}_1\mu_0} < 0$. Separating regional baseline from localized active-swarm anomaly via two-component conduit-scale localization $\hat\mu(t_d,\mathbf{x}) = \min(\hat\mu,\mu_0)f_0(\mathbf{x}) + \max(\hat\mu-\mu_0,0)\hat f_{\mathrm{active},d}(\mathbf{x})$ at physical ETAS length scale $h = d_0$ (adopted after our revision grid-stability audit revealed artificial cell-width coupling in v1's $0.55\,\Delta x$ floor) resolves spatial dilution without tying model physics to evaluation cell width.

4. **Strict Zero-Leakage Causal Multi-Swarm California Benchmark & Uncached Cell-Size Stability Audit:**
   - **Exact alias-free spatial integration & 400-day self-consistent ETAS MLE:** All cell-level spatial trigger and conduit probabilities are integrated analytically over each rectangular cell using a 32-node Gamma-Gaussian `erf` scale-mixture representation of the 2D power-law kernel $(q-1)/(\pi d^2)(1+r^2/d^2)^{-q}$ (max error $5.04\times 10^{-6}$ vs 2D `dblquad` at $d=0.09\text{ km}$ on a $4\text{ km}$ cell; eliminates $+98.7\text{ nats}$ of cell-center aliasing on Long Valley `24x24` and matches `15x15` midpoint quadrature to 4 decimal places). All ETAS MLEs enforce an exact 400-day self-consistent compensator matching the 400-day pair-sum horizon, with exact box constraint $n_{\mathrm{br}} \le 0.94$.
   - **Long Valley Caldera (2014–2025 OOS, 12 yr, $4{,}361$ days, $2{,}676$ $M\ge 1.7$ events; training-only center & $24\times 24$ grid, $\Delta x = 2.07\text{ km}$, trained strictly on 2007–2013 [$n_{\mathrm{tr}}=926$]; 1-day latency UNR GNSS `RDOM`–`MWTP`):** Because Long Valley uses a **physics-motivated** 3-parameter Dieterich Rate-and-State GNSS driver whose 2007–2013 training nested likelihood-ratio test gives $\mathrm{LRT} = +2.56$, $\Delta\mathrm{AIC} = -1.44 < 0$ (`RDOM U`: $\mathrm{LRT} = +1.94$, $\Delta\mathrm{AIC} = -2.06$), **Long Valley is NOT AIC-gated** (a strict uniform AIC gate across all regions would reject Long Valley GNSS and revert Long Valley `M5` to `M3`; we report both `M5_StrictAIC` and `M5_Fused_Hybrid` transparently below). Out of sample, pure GNSS-driven `M4b` beats stationary ETAS (`M1`) on both counts ($+0.0297$, $p_{\mathrm{HAC}}<10^{-4}$) and locations ($+0.0130$, $p_{\mathrm{spc}}=0.0110$, CSEP binary $\mathrm{IGPA}=+0.0100$), total $\mathrm{IGPE}=+0.0427$ ($p_{\mathrm{HAC}}<10^{-4}$), improving CSEP calibration area ($A=0.059$ vs $0.069$). Fused `M5` achieves $\mathrm{IGPE}_{\mathrm{tot}} = +0.1229$ ($p_{\mathrm{HAC}}=0.0001$; count $+0.1046$, space $+0.0183$ [$p_{\mathrm{spc}}=0.0480$], NBD $+0.0188$, $\mathrm{IGPA}=+0.0138$, best calibration area $A=0.050$), directly beating catalog-only Kalman `M3` ($+0.0976$, space $+0.0151$ [$p_{\mathrm{spc}}=0.0278$]) by $+0.0253$ ($p_{\mathrm{HAC}}<10^{-4}$) over all 12 years and by $+0.0188$ ($p_{\mathrm{HAC}}=0.0026$) on strictly causal active-swarm days (`prev7 >= 5`, $991$ days, $1{,}342$ events, where `M5` reaches $+0.1761$ [$p_{\mathrm{HAC}}=0.0012$; count $+0.1680$, space $+0.0081$, $p_{\mathrm{spc}}=0.4728$, $\mathrm{IGPA}=+0.0148$] and `M3` reaches $+0.1573$ [$p_{\mathrm{HAC}}=0.0016$; count $+0.1481$, space $+0.0092$, $p_{\mathrm{spc}}=0.3560$, $\mathrm{IGPA}=+0.0150$]). Notably, while Long Valley active-swarm spatial IGPE is positive across all 5 grid resolutions, it is **not individually statistically significant at $\alpha = 0.05$** ($p_{\mathrm{spc}} = 0.14\text{–}0.66$). Horizontal baseline extension (`RDOM`–`MWTP`) outperforms noisier single-station vertical uplift (`RDOM U`: $+0.1229$ vs $+0.1039$). In the zero-leakage GNSS latency sweep (holding increments identically at $0$ before $t_{\mathrm{GNSS},0} + \tau_{\mathrm{lag}}$ with zero backward `yg[0]` leak), `0 d` (`+0.0323` fixed-par / `+0.0254` refit) is a **non-causal same-day upper bound** (UNR `.tenv3` averages `00:00–24:00 UTC`), and real-time UNR rapid/final processing adds ~1–2 d / ~14 d latency beyond `1 d`. Under fixed `1 d` parameters, causal count skill is **non-monotone at short lags** (`1 d: +0.0297`, `7 d: +0.0270`, rising to `30 d: +0.0310`) before declining at multi-month to annual lags (`90 d: +0.0263`, `365 d: +0.0236`, all $p_{\mathrm{HAC}}<10^{-4}$); refitting all 3 RS parameters per lag on causally available training days preserves short-lag non-monotonicity (`1 d: +0.0297`, `7 d: +0.0314`, `30 d: +0.0295`, `90 d: +0.0327`) but exposes weak 3-parameter identifiability at `365 d` (`n_tr=2249`, losing 308 days of 2007 inflation: $t_a$ jumps to $118.9\text{ yr}$ and OOS count IGPE degrades to $-0.3808$).
   - **The Geysers (2019–2024 OOS, 6 yr, $2{,}191$ days, $1{,}184$ $M\ge 2.0$ events; training-only center & $20\times 20$ grid, $\Delta x=0.82\text{ km}$, trained strictly on 2015–2018 [$n_{\mathrm{tr}}=754$]; 2-day latency USGS NWIS `11463000` discharge):** Switching NWIS streamflow to **`lag = 2.0 d`** eliminates the 7–8 h PST/PDT–UTC daily-averaging overlap present at `lag = 1.0 d`. Under the 400-day self-consistent ETAS MLE ($n_{\mathrm{inf}}=0.807$, $p=1.030$ at lower bound mimicking persistent wellhead clustering, 400-day effective branching ratio $n_{400}=0.296$, $\mu_0=0.3964/\text{d}$ accounting for ~75% of events; improving `M1_StatETAS` itself by $+20.1\text{ nats}$ OOS over v2), independent hydrological forcing (`M4a`, AIC-gated on training: $\hat\beta=+0.062$, $\mathrm{LRT}=+2.34$, $\Delta\mathrm{AIC}=+0.34 > 0$, kept) beats stationary ETAS (`M1`) by $+0.0092$ ($p_{\mathrm{HAC}}=0.0005$; count $+0.0091$, $p=0.0009$; NBD $+0.0066$) and beats `M2a` by $+0.0394$ ($p_{\mathrm{HAC}}=0.0004$), while fused `M5` reaches $+0.0134$ ($p_{\mathrm{HAC}}=0.1838$; space $+0.0076$, $p_{\mathrm{spc}}=0.1180$, $\mathrm{IGPA}=+0.0067$).
   - **Five Tectonic/Fluid Active Swarms (training-only centers & grids for 2015 San Ramon [$n_{\mathrm{tr}}=280$], 2025–2026 San Ramon [$n_{\mathrm{tr}}=538$], and Cahuilla [Ross et al. 2020; small training sample $n_{\mathrm{tr}}=23$]; exact pre-specified regional box `[-18, 18] x [-22, 22] km + 5% pad` for BSZ [$n_{\mathrm{tr}}=575$]: 2012 Brawley, 2016 Bombay Beach, 2020 Westmorland):** Naive temporal-only `M2a_LMEns_StatSpc` loses in total IGPE on **all 8/8** evaluations (pooled $-0.2002$: count $+0.0282$, space $-0.2284$), with spatial dilution (`IGPE_spc < 0`) on **8/8** evaluations (**4/8** pure spatial dilution overturning positive count gains: Long Valley, 2015 San Ramon, Cahuilla, 2016 Bombay Beach; **4/8** combined negative count and spatial dilution: The Geysers, 2025–2026 San Ramon, 2012 Brawley, 2020 Westmorland). Two-component conduit localization (`M2b`) improves spatial IGPE over `M2a` on **all 8/8** evaluations (pooled spatial rescue $+0.2278$, lifting `M2b` pooled total to $+0.0276$). Catalog-only Kalman + two-component conduit (`M3`) is positive in total IGPE on **7/8** evaluations and statistically tied on the 8th (2020 Westmorland: $-0.0001$, $p_{\mathrm{tot}}=0.9832$; pooled `M3` $+0.0503$: count $+0.0421$, space $+0.0083$). `M3` outperforms static-space `M3a` (`+0.0159` pooled) on **6/8** evaluations, whereas on Systems 7–8 (**2016 Bombay Beach** and **2020 Westmorland**) static-space `M3a` (`+0.0253` [spc $+0.0137$] and $+0.0023$ [spc $+0.0015$]) outperforms `M3` (`+0.0112` [spc $-0.0004$] and $-0.0001$ [spc $-0.0010$]). In BSZ, monotonic nested LRT on 2,465 operational 2005–2011 UNR `P506` daily GNSS epochs yields $\hat\beta=0.0000$, $\Delta\mathrm{AIC}=-2.00$ (AIC-gated out). Across all 8 evaluations ($N=5{,}908$), **strict uniform AIC-gated `M5_StrictAIC`** (only Geysers kept; Long Valley & BSZ reverted to `M3`) achieves pooled $+0.0516$ (count $+0.0432$, space $+0.0084$), while **hybrid `M5_Fused_Hybrid`** (physics-motivated RS-GNSS on Long Valley + AIC-gated Geysers & BSZ) achieves $+0.0630$ (count $+0.0532$, space $+0.0099$).
   - **100% Uncached Cell-Size Stability & Discretization Audit (Part III):** Re-fitting training-only ETAS MLEs, external models, and temporal filters cleanly from scratch at every grid resolution (zero caching) with exact Gamma-`erf` cell integration confirms that physical $h=d_0$ eliminates the grid-coupled breakdown of v1's $h=\max(d_0, 0.55\,\Delta x)$ (whose Long Valley active-swarm spatial IGPE swings from $-0.0447/-0.0633$ at `12x12` and $-0.0160/-0.0239$ at `24x24` to $+0.0002/-0.0044$ at `36x36`). Under `h = d0`, Long Valley spatial IGPE is stably positive across `12x12`–`36x36` ($\Delta x = 4.15\text{–}1.38\text{ km}$: full `M3_spc` $+0.0119$ to $+0.0151$ [$p=0.014\text{–}0.054$], `M5_spc` $+0.0167$ to $+0.0202$ [$p=0.015\text{–}0.081$]; active-swarm `M3_spc` $+0.0067$ to $+0.0092$ [$p=0.237\text{–}0.467$], `M5_spc` $+0.0050$ to $+0.0081$ [$p=0.383\text{–}0.662$], positive active IGPA across all 5 grids). Across all 8 evaluations (`0.6x` coarse, `1.0x` base, `1.5x` fine; 100% uncached), pooled scores are invariant (`M3`: $+0.0468/+0.0503/+0.0495$ [spc $+0.0081/+0.0083/+0.0071$]; `M5_StrictAIC`: $+0.0480/+0.0516/+0.0509$; `M5_Hybrid`: $+0.0617/+0.0630/+0.0621$ [spc $+0.0104/+0.0099/+0.0087$]), with **4/8** systems (78.3% of events: Long Valley, The Geysers, 2025–2026 San Ramon, 2012 Brawley) stably positive in location skill at all 3 cell sizes, and **4/8** short/migrating swarms (2015 San Ramon, Cahuilla, 2016 Bombay Beach, 2020 Westmorland) retaining small negative spatial residuals ($-0.0003$ to $-0.0022$) relative to `M1_StatETAS` across all cell sizes.

## Claim

partial result

*Scope and Honesty Boundary:* Part I proves exact mathematical theorems for Cox–Hawkes / nonstationary ETAS point processes, and Parts II–III provide strict zero-leakage causal out-of-sample (pseudo-prospective) empirical evidence and uncached cell-size stability verification on real California swarm catalogs and real independent geophysical observations (including post-2019 swarms such as 2020 Westmorland and 2025–2026 San Ramon). Because the original PC-5114 specification requires testing *"on future swarms"* in the operational CSEP sense, a true pre-registered real-time prospective operational trial on yet-to-occur California swarms with live telemetry feeds remains inherently open and cannot be completed retrospectively. Additionally, removing the v1 $0.55\,\Delta x$ bandwidth floor in favor of $h = d_0$ was motivated by our revision's cell-size diagnostic rather than pure zero-touch pre-registration.

## Which open part

This contribution directly addresses the **Remaining question** of PC-5114:
> *"Can a probabilistic model that represents this varying background rate, using independent observations of the driving process when available, improve next-day forecasts of the number and locations of events during active swarms?"*

It closes three specific gaps left open by the listed sources (`Llenos & Michael 2019`, `Bayona et al. 2026 / s41467-026-76243-7`, `Li et al. 2026 / s41467-026-78210-8`, and `Hainzl, Dahm & Tramelli 2026 / s43247-026-03296-3`):
1. **Theory gap:** No analytical point-process theory previously determined the exact conditions (in branching ratio $n$, forecast horizon $\Delta=1\text{ d}$, catalog observability $\gamma_{\mathrm{cat}}$, external proxy SNR $\gamma_{\mathrm{ext}}$, operational latency or physical lead $\tau_{\mathrm{lag}}$ across both prediction/filtering and fixed-lag smoothing regimes, and spatial localization/dilution) under which externally-driven nonstationary ETAS outperforms both stationary and catalog-adaptive ETAS on next-day counts and locations.
2. **Spatial & next-day evaluation gap:** Hainzl et al. (2026) evaluated a purely 0D-temporal hybrid RS+ETAS model at Campi Flegrei on 7-day and 30-day CI coverage without spatial locations or quantitative out-of-sample IGPE comparisons against catalog-adaptive ETAS; Llenos & Michael (2019) evaluated 3-day temporal-only catalog ensembles on 2015 San Ramon; Li et al. (2026) presented retrospective microseismic/permeability reconstruction at The Geysers without forecasting tests; and Bayona et al. (2026) showed prospective next-day CSEP catalog models failed to consistently outperform static `HKJ-ADAPTIVE-M2` during the 2012 Brawley swarm.
3. **What remains open:** True future prospective CSEP-style operational testing on yet-to-occur California swarms using live real-time GNSS, borehole strainmeter, and wellhead fluid-injection telemetry streams, achieving individually significant ($p < 0.05$) active-swarm location gains on Long Valley and overcoming small residual advection lags (and `M3a > M3` cases on 2016 Bombay Beach and 2020 Westmorland) on rapidly migrating days-long tectonic swarms where intrusion jumps into previously quiescent cells ahead of recorded foreshocks.

## Derivation

### 1. Setup: Marked Spatio-Temporal Nonstationary ETAS (Cox–Hawkes) Process

Let $N(dt, d\mathbf{x}, dm)$ be a simple marked spatio-temporal point process on $[0,\infty) \times \mathcal{S} \times [M_c, \infty)$ adapted to filtration $\mathcal{F}_t = \sigma(\mathcal{H}_t, \mathcal{U}_t)$, combining catalog history $\mathcal{H}_t = \{(t_i,\mathbf{x}_i,m_i) : t_i < t\}$ and an external driving process $\mathcal{U}_t$. Assume Gutenberg–Richter marks $f_M(m) = \beta e^{-\beta(m-M_c)}$ ($\beta = b\ln 10$) independent of $(t,\mathbf{x})$ and true $\mathcal{F}_t$-predictable conditional intensity
$$\lambda^*(t,\mathbf{x}) = \mu(t,\mathbf{x}) + \psi(t,\mathbf{x}), \qquad \psi(t,\mathbf{x}) = \sum_{t_i < t} \kappa(m_i)\, g_t(t - t_i)\, g_x(\mathbf{x} - \mathbf{x}_i; m_i),$$
with normalized kernels $\int_0^\infty g_t(\tau)\,d\tau = 1$, $\int_{\mathcal{S}} g_x(\mathbf{r}; m)\,d\mathbf{r} = 1$, and subcritical branching ratio $n \equiv \mathbb{E}[\kappa(M)] < 1$. For Omori–Utsu ETAS, $\kappa(m) = K_0 10^{\alpha(m-M_c)}$ ($\alpha < b$), $g_t(\tau) = (p-1)c^{p-1}(c+\tau)^{-p}$ ($p>1$), $G(\tau) = 1 - (c/(c+\tau))^{p-1}$, and $n = K_0 b/(b-\alpha)$.

### 2. Theorem 1: Count–Space KL Factorization, Branching Contraction, and Finite-Horizon Renewal Amplification

**Identity 1.1 (Exact Count–Space Additive Regret / IGPE Factorization).**
For any strictly positive $\mathcal{F}_t$-predictable model $\hat\lambda(t,\mathbf{x}) = \hat\Lambda(t)\hat f(\mathbf{x}\mid t)$ ($\hat\Lambda = \int_{\mathcal{S}}\hat\lambda\,d\mathbf{x}$, $\int_{\mathcal{S}}\hat f\,d\mathbf{x}=1$), the continuous-time log-likelihood on $\mathcal{W} = [t_0, t_0+\Delta]\times\mathcal{S}$ is $\ell(\hat\lambda;\mathcal{W}) = \int_{\mathcal{W}} \ln\hat\lambda\,dN - \int_{\mathcal{W}}\hat\lambda\,dt\,d\mathbf{x}$. Because $N(dt,d\mathbf{x}) - \lambda^*(t,\mathbf{x})\,dt\,d\mathbf{x}$ is an $\mathcal{F}_t$-martingale measure, the expected regret relative to the oracle $\lambda^*$ is
$$\mathcal{R}(\hat\lambda) \equiv \mathbb{E}\!\left[\ell(\lambda^*;\mathcal{W}) - \ell(\hat\lambda;\mathcal{W})\right] = \mathbb{E}\!\left[\int_{t_0}^{t_0+\Delta}\!\int_{\mathcal{S}} D_{\mathrm{KL}}\!\big(\lambda^*(t,\mathbf{x})\,\|\,\hat\lambda(t,\mathbf{x})\big)\,d\mathbf{x}\,dt\right] \ge 0,$$
where $D_{\mathrm{KL}}(a\|b) = a\ln(a/b) - (a-b)$. Substituting $\lambda^* = \Lambda^* f^*$ and $\hat\lambda = \hat\Lambda \hat f$ and integrating over $\mathcal{S}$ yields the exact pointwise identity
$$\int_{\mathcal{S}} D_{\mathrm{KL}}(\lambda^*\|\hat\lambda)\,d\mathbf{x} = D_{\mathrm{KL}}(\Lambda^*\|\hat\Lambda) + \Lambda^* d_{\mathrm{KL}}(f^*\|\hat f), \qquad d_{\mathrm{KL}}(p\|q) = \int_{\mathcal{S}} p\ln\frac{p}{q}\,d\mathbf{x}.$$
Dividing $\mathcal{R}(\hat\lambda_B) - \mathcal{R}(\hat\lambda_A)$ by $\bar N_{\mathcal{W}} = \mathbb{E}[\int \Lambda^*\,dt]$ yields $\mathrm{IGPE}(A\text{ vs }B) = \mathrm{IGPE}_{\mathrm{cnt}} + \mathrm{IGPE}_{\mathrm{spc}}$ identically (and identically for discrete daily CSEP cell Poisson scores $\hat\Lambda_{d,j} = \hat\Lambda_d \hat p_{d,j}$). $\blacksquare$

**Theorem 1.2 (Pointwise Branching Contraction Sandwich, Convexity, and Adiabatic Mean-Field Lower Bound).**
Since $D_{\mathrm{KL}}(a\|b)$ is the Bregman divergence of $F(a) = a\ln a - a$ ($F''(a)=1/a$), the exact integral Taylor remainder gives
$$D_{\mathrm{KL}}(\mu+\psi\,\|\,\hat\mu+\psi) = (\mu-\hat\mu)^2 \int_0^1 \frac{1-\theta}{\hat\mu + \theta(\mu-\hat\mu) + \psi}\,d\theta \qquad (\mu,\hat\mu > 0,\;\psi \ge 0).$$
Since $\min(\mu,\hat\mu) \le \hat\mu + \theta(\mu-\hat\mu) \le \max(\mu,\hat\mu)$ for all $\theta\in[0,1]$, comparing integrands with $\psi=0$ yields the exact non-asymptotic pointwise sandwich:
$$\frac{\min(\mu,\hat\mu)}{\min(\mu,\hat\mu)+\psi}\,D_{\mathrm{KL}}(\mu\|\hat\mu) \;\le\; D_{\mathrm{KL}}(\mu+\psi\,\|\,\hat\mu+\psi) \;\le\; \frac{\max(\mu,\hat\mu)}{\max(\mu,\hat\mu)+\psi}\,D_{\mathrm{KL}}(\mu\|\hat\mu).$$
Differentiating twice with respect to $\psi$ gives $\frac{\partial}{\partial\psi}D_{\mathrm{KL}} = \ln\frac{\mu+\psi}{\hat\mu+\psi} + 1 - \frac{\mu+\psi}{\hat\mu+\psi} \le 0$ and
$$\frac{\partial^2}{\partial\psi^2}D_{\mathrm{KL}}(\mu+\psi\,\|\,\hat\mu+\psi) = \frac{(\mu-\hat\mu)^2}{(\mu+\psi)(\hat\mu+\psi)^2} \ge 0.$$
By strict convexity in $\psi$ and Jensen's inequality, conditioning on $\mu(t)$ yields $\mathbb{E}[D_{\mathrm{KL}}(\mu+\psi\|\bar\mu+\psi)\mid\mu] \ge D_{\mathrm{KL}}(\mu+\bar\psi\|\bar\mu+\bar\psi)$. In the slow-driving adiabatic limit ($\tau_c \gg \tau_{\mathrm{Omori}}$, $\bar\psi = \frac{n}{1-n}\mu$), writing $\eta = \mu/\bar\mu$ ($\mathbb{E}[\eta]=1$) and dividing by $\bar\lambda = \bar\mu/(1-n)$ shows that the exact stochastic continuous-time IGPE is **lower-bounded** by the adiabatic mean-field expression
$$\mathrm{IGPE}_{\mathrm{inst}}^{\mathrm{stoch}} \;\ge\; \mathrm{IGPE}_{\mathrm{inst}}^{\mathrm{adiab}}(\text{oracle vs stat}) = \mathbb{E}\!\left[\eta\ln\frac{\eta}{n\eta + 1 - n}\right] \;\le\; \ln\frac{1}{n},$$
where $\ln(1/n)$ upper-bounds the adiabatic mean-field term for arbitrarily large excursions ($\eta \to \infty$), with small-$\mathrm{CV}$ expansion $\frac{1}{2}(1-n)^2\mathrm{CV}^2(\mu) + O(\mathrm{CV}^3)$. Accounting for stochastic Hawkes fluctuations in $\psi(t)$ lifts the small-$\mathrm{CV}$ expectation above the adiabatic mean-field lower bound by the exact intermittency factor $\mathcal{J}_{\mathrm{stoch}} \equiv \bar\lambda\,\mathbb{E}[1/\lambda^*(t)] \ge 1$ (since during inter-cluster lulls $\psi(t) \ll \bar\psi$, $\mu(t)$ dominates $\lambda^*(t)$): $\mathrm{IGPE}_{\mathrm{inst}}^{\mathrm{stoch}} \approx \frac{1}{2}(1-n)^2\mathrm{CV}^2(\mu)\mathcal{J}_{\mathrm{stoch}}$. $\blacksquare$

**Theorem 1.3 (Exact Finite-Horizon Hawkes Renewal Cascade Amplification).**
For a next-day forecast issued at $t_d$ for $[t_d, t_d+\Delta)$, let $m(t_d+s\mid\mathcal{F}_{t_d}) \equiv \mathbb{E}[\lambda^*(t_d+s)\mid\mathcal{F}_{t_d}]$ integrate over unknown intra-day earthquakes. By linearity and the Hawkes branching property, $m$ satisfies the exact Volterra renewal equation
$$m(t_d+s\mid\mathcal{F}_{t_d}) = \bar\mu(t_d+s\mid\mathcal{F}_{t_d}) + \psi_{\mathrm{hist}}(t_d+s;t_d) + \int_0^s n\,g_t(s-u)\,m(t_d+u\mid\mathcal{F}_{t_d})\,du,$$
where $\psi_{\mathrm{hist}}(t_d+s;t_d) = \sum_{t_i < t_d}\kappa(m_i)g_t(t_d+s-t_i)$. Because $\|n g_t\|_{L^1} = n < 1$, the Neumann resolvent $\Phi(\tau) = \sum_{k=1}^\infty n^k g_t^{*k}(\tau)$ converges in $L^1(\mathbb{R}_+)$. Integrating $s\in[0,\Delta]$ gives the exact conditional expected next-day count
$$\Lambda_d^* \equiv \mathbb{E}[N_d\mid\mathcal{F}_{t_d}] = \int_0^\Delta M(\Delta-u)\,\bar\mu(t_d+u\mid\mathcal{F}_{t_d})\,du + \int_0^\Delta M(\Delta-u)\,\psi_{\mathrm{hist}}(t_d+u;t_d)\,du,$$
where $M(u) \equiv 1 + \int_0^u \Phi(v)\,dv \in [1, (1-n)^{-1}]$ satisfies $M(u) = 1 + n\int_0^u g_t(u-v)M(v)\,dv$. Since $M$ is non-decreasing ($1 \le M(v) \le M(u)$ for $v\in[0,u]$), $M(u)$ obeys the exact bounds
$$1 + n\,G(u) \;\le\; M(u) \;\le\; \frac{1}{1 - n\,G(u)},$$
and for an exponential kernel $g_t(\tau)=\omega e^{-\omega\tau}$ admits the closed form $M(u) = \frac{1 - n e^{-(1-n)\omega u}}{1-n}$, $\overline{M}_\Delta \equiv \frac{1}{\Delta}\int_0^\Delta M(u)\,du = \frac{1}{1-n}\big(1 - \frac{n}{(1-n)\omega\Delta}[1 - e^{-(1-n)\omega\Delta}]\big)$. Thus, for slowly varying $\mu$ over $[t_d,t_d+\Delta)$, the fraction of expected next-day counts attributable to day-$d$ exogenous immigrants plus their intra-day descendants is
$$\phi_\Delta \equiv (1-n)\,\overline{M}_\Delta \;\in\; [1-n,\, 1],$$
amplifying next-day Poisson count IGPE from $\frac{1}{2}(1-n)^2\mathrm{CV}^2(\mu)\mathcal{J}_{\mathrm{stoch}}$ ($\Delta\to 0$) to $\frac{1}{2}\phi_\Delta^2\mathrm{CV}^2(\mu)\mathcal{J}_\Delta$: a pure renewal leverage factor of $\overline{M}_\Delta^2$ ($2.492\times$ for $n=0.70, \omega=2.0, \Delta=1\text{ d}$; $2.21\times$ for Omori $c=0.005\text{ d}, p=1.15, n=0.70$), and an exact intermittency-adjusted ratio $\mathrm{IGPE}_{1\mathrm{d}}/\mathrm{IGPE}_{\mathrm{CT}} \approx \overline{M}_\Delta^2(\mathcal{J}_{1\mathrm{d}}/\mathcal{J}_{\mathrm{stoch}}) = 2.31\times$ (matching observed MC $2.18\times$). $\blacksquare$

### 3. Theorem 2: Martingale Deconvolution, Wiener–Kalman Ceiling, Endo–Exo Bias, and All-Lag External-Proxy Smoothing & Fusion

**Lemma 2.0 (Exact Martingale Deconvolution).**
Assume $\mu(t) = \bar\mu + \delta\mu(t)$ is strictly exogenous (independent of future earthquake martingale innovations) with wide-sense stationary OU dynamics $d(\delta\mu) = -\tau_c^{-1}\delta\mu\,dt + \sqrt{2\sigma_\mu^2/\tau_c}\,dW_t$ ($\sigma_\mu^2 = \bar\mu^2 V_\mu$, autocovariance $\sigma_\mu^2 e^{-|t-s|/\tau_c}$). Define the causally observable deconvolved stream $dY(t) \equiv dN(t) - \psi(t)\,dt = \mu(t)\,dt + dM(t)$. Since $dM(t) = dN(t) - \lambda^*(t)\,dt$ is an $\mathcal{F}_t$-martingale increment, $\mathbb{E}[dM(s)\,dM(t)] = \frac{\bar\mu}{1-n}\delta(t-s)\,dt\,ds$ and $\mathbb{E}[\delta\mu(s)\,dM(t)] = 0$ for all $s,t$. Hence $dY$ is an exact white-noise observation of $\mu(t)$ with flat spectral density $R_{\mathrm{obs}} = \bar\mu/(1-n)$. $\blacksquare$

**Theorem 2.1 (Wiener–Kalman Catalog Ceiling vs Lookback Windows).**
For the OU state observed via $dY(t)$ with noise $R_{\mathrm{obs}}$, the steady-state continuous-time algebraic Riccati equation $-\frac{2}{\tau_c}P_\infty + \frac{2\sigma_\mu^2}{\tau_c} - \frac{P_\infty^2}{R_{\mathrm{obs}}} = 0$ reduces, in terms of the dimensionless catalog observability number
$$\gamma_{\mathrm{cat}} \equiv \frac{2\,\sigma_\mu^2\,\tau_c}{R_{\mathrm{obs}}} = 2\,(1-n)\,(\bar\mu\tau_c)\,V_\mu,$$
to $\frac{\gamma_{\mathrm{cat}}}{4}u^2 + u - 1 = 0$ ($u = P_\infty/\sigma_\mu^2$), yielding the unique positive solution $u = \frac{2}{1+\sqrt{1+\gamma_{\mathrm{cat}}}}$ and optimal causal gain $K^* = P_\infty/R_{\mathrm{obs}} = (\sqrt{1+\gamma_{\mathrm{cat}}}-1)/\tau_c$. Thus the exact maximum achievable $\Delta$-ahead predictability $R^2$ of *any* causal linear filter of the catalog history is
$$R^2_{\mathrm{cat}}(\Delta) = e^{-2\Delta/\tau_c}\,\frac{\sqrt{1+\gamma_{\mathrm{cat}}} - 1}{\sqrt{1+\gamma_{\mathrm{cat}}} + 1}.$$
By contrast, an unshrunk boxcar lookback window of width $W = z\tau_c$ (Llenos & Michael, 2019), $\hat\delta_W(t_0) = W^{-1}\int_{t_0-W}^{t_0}(dY(s)-\bar\mu\,ds)$, has exact normalized $\Delta$-ahead MSE
$$\frac{\mathrm{MSE}_{\mathrm{LB}}(W)}{\sigma_\mu^2} = 1 - 2e^{-\Delta/\tau_c}\frac{1-e^{-z}}{z} + \frac{2(z - 1 + e^{-z})}{z^2} + \frac{2}{\gamma_{\mathrm{cat}} z} > 1 - R^2_{\mathrm{cat}}(\Delta),$$
which can exceed $1$ (negative $R^2$, i.e. negative count IGPE) when $\gamma_{\mathrm{cat}}$ is small or moderate—explaining mathematically why single lookback windows or unshrunk lookback ensembles can degrade on low-$\gamma_{\mathrm{cat}}$ or rapidly terminating sequences. $\blacksquare$

**Corollary 2.3 (Exact Endo–Exo Branching-Ratio Bias).**
From $(1-\tilde g(\omega))\widetilde{dN}(\omega) = \tilde\mu(\omega) + \widetilde{dM}(\omega)$, the exact zero-frequency count spectrum is $S_{dN}(0) = (\bar\lambda + 2\sigma_\mu^2\tau_c)/(1-n)^2$, giving the exact asymptotic Fano factor
$$\mathrm{FF}_\infty = \frac{S_{dN}(0)}{\bar\lambda} = \frac{1 + \gamma_{\mathrm{cat}}}{(1-n)^2}.$$
Matching $\mathrm{FF}_\infty$ with a stationary-background ETAS model ($\gamma_{\mathrm{cat}}=0$) forces $(1-\hat n_{\mathrm{eff}})^{-2} = (1+\gamma_{\mathrm{cat}})/(1-n)^2$, inflating the inferred branching ratio to $\hat n_{\mathrm{eff}} = 1 - \frac{1-n}{\sqrt{1+\gamma_{\mathrm{cat}}}} > n$. $\blacksquare$

**Theorem 2.2 (All-Lag External-Proxy Phase Boundary, Fixed-Lag Smoothing, and Strictly Dominant Fusion).**
Suppose an independent geophysical sensor provides $du(s) = \delta\mu(s - \tau_{\mathrm{lag}})\,ds + d\varepsilon(s)$ for $s \le t_0$ with white-noise spectral density $R_{\mathrm{ext}} > 0$ independent of $W$, dimensionless SNR $\gamma_{\mathrm{ext}} \equiv 2\sigma_\mu^2\tau_c / R_{\mathrm{ext}} > 0$, $\alpha_{\mathrm{ext}} \equiv \sqrt{1+\gamma_{\mathrm{ext}}} > 1$, and lag $\tau_{\mathrm{lag}} \in \mathbb{R}$ ($\tau_{\mathrm{lag}} > 0$ for operational telemetry latency; $\tau_{\mathrm{lag}} < 0$ for physical lead time when deformation or injection precedes delayed pore-pressure or rate-and-state failure). Changing variables to $v = s - \tau_{\mathrm{lag}}$, the available observations cover $v \in (-\infty, t_{\mathrm{obs}}]$ with $t_{\mathrm{obs}} \equiv t_0 - \tau_{\mathrm{lag}}$, while the target state is $\delta\mu(t_{\mathrm{tgt}})$ at $t_{\mathrm{tgt}} \equiv t_0 + \Delta$. Define the horizon offset $h \equiv t_{\mathrm{tgt}} - t_{\mathrm{obs}} = \Delta + \tau_{\mathrm{lag}}$.

*Case 1 ($h = \Delta + \tau_{\mathrm{lag}} \ge 0$, causal prediction / filtering).* Because $t_{\mathrm{tgt}} \ge t_{\mathrm{obs}}$, the Markov property of the OU process yields MMSE prediction $\hat{\delta\mu}(t_{\mathrm{tgt}}\mid t_{\mathrm{obs}}) = e^{-h/\tau_c}\hat{\delta\mu}(t_{\mathrm{obs}}\mid t_{\mathrm{obs}})$, with steady-state filtering variance $P_f = \frac{2\sigma_\mu^2}{\alpha_{\mathrm{ext}}+1}$ and
$$R^2_{\mathrm{ext}}(\Delta, \tau_{\mathrm{lag}}) = e^{-2(\Delta + \tau_{\mathrm{lag}})/\tau_c}\,\frac{\alpha_{\mathrm{ext}} - 1}{\alpha_{\mathrm{ext}} + 1} \qquad (\Delta + \tau_{\mathrm{lag}} \ge 0).$$

*Case 2 ($h = \Delta + \tau_{\mathrm{lag}} < 0$, fixed-lag Kalman–Bucy smoothing).* When the physical lead exceeds the forecast horizon ($\tau_{\mathrm{lag}} < -\Delta$), we have $t_{\mathrm{obs}} = t_{\mathrm{tgt}} + L$ with positive smoothing lead $L \equiv -(\Delta + \tau_{\mathrm{lag}}) > 0$. Thus the sensor observes noisy measurements of $\delta\mu(v)$ on *both* sides of the target time: past $(-\infty, t_{\mathrm{tgt}}]$ and future $(t_{\mathrm{tgt}}, t_{\mathrm{tgt}} + L]$. By time-reversibility and the Markov property of the stationary OU process, the past and future observation blocks are conditionally independent given $\delta\mu(t_{\mathrm{tgt}})$, so the Fraser–Potter two-filter identity gives exact smoothing precision
$$P_{\mathrm{smooth}}(L)^{-1} = P_f^{-1} + P_b(L)^{-1} - \sigma_\mu^{-2},$$
where $P_b(L) = \sigma_\mu^2 u(L/\tau_c)$ solves the finite-horizon Riccati ODE $\frac{du}{d\tilde s} = 2 - 2u - \frac{\gamma_{\mathrm{ext}}}{2}u^2 = -\frac{\gamma_{\mathrm{ext}}}{2}(u-u_+)(u-u_-)$ from stationary prior $u(0) = 1$, with roots $u_+ = \frac{2}{\alpha_{\mathrm{ext}}+1}$ and $u_- = -\frac{2}{\alpha_{\mathrm{ext}}-1}$. Letting $r \equiv \frac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}+1}$, separation of variables yields $\frac{u - u_+}{u - u_-} = \frac{1-u_+}{1-u_-}e^{-2\alpha_{\mathrm{ext}}\tilde s} = r^2 e^{-2\alpha_{\mathrm{ext}}\tilde s}$, hence
$$u(\tilde L) = \frac{2}{\alpha_{\mathrm{ext}}+1}\,\frac{1 + r e^{-2\alpha_{\mathrm{ext}}\tilde L}}{1 - r^2 e^{-2\alpha_{\mathrm{ext}}\tilde L}} \qquad (\tilde L = L/\tau_c).$$
Substituting into $\frac{\sigma_\mu^2}{P_{\mathrm{smooth}}(L)} = \frac{\alpha_{\mathrm{ext}}-1}{2} + \frac{1}{u(\tilde L)}$ and using $(\alpha_{\mathrm{ext}}-1)r = (\alpha_{\mathrm{ext}}+1)r^2$ gives the exact cancellation of the $e^{-2\alpha_{\mathrm{ext}}\tilde L}$ numerator terms, leaving
$$\frac{P_{\mathrm{smooth}}(L)}{\sigma_\mu^2} = \frac{1 + r\,e^{-2\alpha_{\mathrm{ext}} L/\tau_c}}{\alpha_{\mathrm{ext}}} = \frac{P_f}{\sigma_\mu^2} - \int_0^L \frac{P_f^2}{\sigma_\mu^2 R_{\mathrm{ext}}}\,e^{-2(1/\tau_c + K^*)s}\,ds,$$
which equivalently integrates the closed-loop decay $1/\tau_c + K^* = \alpha_{\mathrm{ext}}/\tau_c$ via the continuous-time fixed-lag smoothing variance identity (Fraser & Potter, 1969). Therefore, for $\Delta + \tau_{\mathrm{lag}} < 0$:
$$R^2_{\mathrm{ext}}(\Delta, \tau_{\mathrm{lag}}) = 1 - \frac{P_{\mathrm{smooth}}(L)}{\sigma_\mu^2} = \frac{\alpha_{\mathrm{ext}} - 1}{\alpha_{\mathrm{ext}} + 1} + \frac{\alpha_{\mathrm{ext}} - 1}{\alpha_{\mathrm{ext}}(\alpha_{\mathrm{ext}} + 1)}\!\left(1 - e^{-2\alpha_{\mathrm{ext}}|\Delta + \tau_{\mathrm{lag}}|/\tau_c}\right) = 1 - \frac{1}{\alpha_{\mathrm{ext}}}\!\left(1 + \frac{\alpha_{\mathrm{ext}} - 1}{\alpha_{\mathrm{ext}} + 1}\,e^{2\alpha_{\mathrm{ext}}(\Delta + \tau_{\mathrm{lag}})/\tau_c}\right).$$
This two-branch function is $C^1$-smooth across $\Delta + \tau_{\mathrm{lag}} = 0$ (both one-sided derivatives in $h$ equal $-\frac{2}{\tau_c}\frac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}+1}$), strictly monotonically decreasing in $\tau_{\mathrm{lag}}$ over $(-\infty, \infty)$, and for all $\tau_{\mathrm{lag}} < -\Delta$ strictly exceeds the filtering value $R^2_f = \frac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}+1}$, approaching the non-causal Wiener smoother ceiling $R^2_{\mathrm{nc}} = \frac{\alpha_{\mathrm{ext}}-1}{\alpha_{\mathrm{ext}}} = 1 - (1+\gamma_{\mathrm{ext}})^{-1/2}$ as $\tau_{\mathrm{lag}} \to -\infty$ (doubling low-SNR predictability from $\gamma_{\mathrm{ext}}/4$ to $\gamma_{\mathrm{ext}}/2$).

Pure external driving beats optimal catalog-only adaptive ETAS if and only if $R^2_{\mathrm{ext}}(\Delta, \tau_{\mathrm{lag}}) > R^2_{\mathrm{cat}}(\Delta)$ (and exceeds the zero-noise catalog ceiling $e^{-2\Delta/\tau_c}$ whenever physical lead time $-\tau_{\mathrm{lag}} > 0$ satisfies $R^2_{\mathrm{ext}}(\Delta,\tau_{\mathrm{lag}}) > e^{-2\Delta/\tau_c}$). At $\tau_{\mathrm{lag}} = 0$, joint Kalman–Riccati fusion of $(dY, du)$ adds inverse noise densities ($R_{\mathrm{tot}}^{-1} = R_{\mathrm{obs}}^{-1} + R_{\mathrm{ext}}^{-1}$), giving $\gamma_{\mathrm{fus}} = \gamma_{\mathrm{cat}} + \gamma_{\mathrm{ext}}$ and
$$R^2_{\mathrm{fus}}(\Delta) = e^{-2\Delta/\tau_c}\,\frac{\sqrt{1+\gamma_{\mathrm{cat}}+\gamma_{\mathrm{ext}}} - 1}{\sqrt{1+\gamma_{\mathrm{cat}}+\gamma_{\mathrm{ext}}} + 1} > \max\!\big(R^2_{\mathrm{cat}}(\Delta), R^2_{\mathrm{ext}}(\Delta, 0)\big) \quad \forall \gamma_{\mathrm{cat}}, \gamma_{\mathrm{ext}} > 0,$$
with expected next-day count IGPE $\approx \frac{1}{2}\phi_\Delta^2 V_\mu R^2 \mathcal{J}_\Delta$. (More generally, for any finite $\gamma_{\mathrm{cat}}, \gamma_{\mathrm{ext}} > 0$ and any $\tau_{\mathrm{lag}}\in\mathbb{R}$, optimal linear fusion of the two conditionally independent noisy streams strictly dominates either stream alone.) When $\gamma_{\mathrm{ext}} \to 0$, AIC/LRT gating sets the external precision weight to zero and collapses safely to optimal catalog-only filtering. $\blacksquare$

### 4. Theorems 3–4: Single-Kernel Anisotropy vs Mixtures, and the Spatial Dilution Paradox

**Theorem 3 (Spatial Mixture Bound, Single Isotropic Gaussian Anisotropy Penalty, and Exact Isotropic Mixture Representation).**
Writing the next-day spatial density as $f_d^* = \phi_\Delta f_{\mathrm{exo},d} + (1-\phi_\Delta)f_{\mathrm{hist},d}$, joint convexity of $d_{\mathrm{KL}}$ implies $d_{\mathrm{KL}}(f_d^*\|\hat f_d) \le \phi_\Delta d_{\mathrm{KL}}(f_{\mathrm{exo},d}\|\hat f_{\mathrm{exo},d})$ when models share $f_{\mathrm{hist},d}$, with equality whenever a migrating swarm breaks into a previously quiescent patch ($\operatorname{supp} f_{\mathrm{exo},d} \cap \operatorname{supp} f_{\mathrm{hist},d} = \emptyset$).

For a 2D anisotropic Gaussian fault conduit $f_{\mathrm{exo}} = \mathcal{N}(\mathbf{x}_c(t), \Sigma_d)$ with covariance eigenvalues $\lambda_\parallel \ge \lambda_\perp > 0$ and aspect ratio $a = \sqrt{\lambda_\parallel/\lambda_\perp}$, **any single isotropic Gaussian spatial kernel** $\hat f_{\mathrm{exo}}(\mathbf{x}) = \mathcal{N}(\hat{\mathbf{x}}_c, \sigma^2 I_2)$ incurs exact KL divergence
$$d_{\mathrm{KL}}\!\big(\mathcal{N}(\mathbf{x}_c,\Sigma_d)\,\|\,\mathcal{N}(\hat{\mathbf{x}}_c, \sigma^2 I_2)\big) = \frac{1}{2}\!\left[\frac{\lambda_\parallel + \lambda_\perp + \|\mathbf{x}_c - \hat{\mathbf{x}}_c\|^2}{\sigma^2} - 2 + \ln\frac{\sigma^4}{\lambda_\parallel\lambda_\perp}\right].$$
Minimizing over $\sigma^2 > 0$ yields $\sigma_*^2 = \frac{1}{2}(\lambda_\parallel + \lambda_\perp + \|\mathbf{x}_c - \hat{\mathbf{x}}_c\|^2)$ and the exact lower bound
$$\min_{\sigma > 0}\, d_{\mathrm{KL}}\!\big(\mathcal{N}(\mathbf{x}_c,\Sigma_d)\,\|\,\mathcal{N}(\hat{\mathbf{x}}_c, \sigma^2 I_2)\big) = \ln\!\left(\frac{\lambda_\parallel + \lambda_\perp + \|\mathbf{x}_c - \hat{\mathbf{x}}_c\|^2}{2\sqrt{\lambda_\parallel\lambda_\perp}}\right) \;\ge\; \ln\!\left(\frac{a + a^{-1}}{2}\right) \qquad (\forall a \neq 1),$$
with equality when $\hat{\mathbf{x}}_c = \mathbf{x}_c$ and $\sigma^2 = \frac{1}{2}(\lambda_\parallel + \lambda_\perp)$ (and for fixed $\sigma^2 = \frac{1}{2}(\lambda_\parallel + \lambda_\perp)$, centroid-lag advection adds $\frac{\|\mathbf{x}_c - \hat{\mathbf{x}}_c\|^2}{\lambda_\parallel + \lambda_\perp}$).

*Remark (Restriction to a single isotropic Gaussian; exact representation by isotropic mixtures).* This irreducible penalty applies **strictly to a single isotropic Gaussian** and does **not** hold for mixtures of isotropic kernels. Letting $\mathbf{e}_\parallel$ be the unit eigenvector along fault strike, $\Sigma_d = \lambda_\perp I_2 + (\lambda_\parallel - \lambda_\perp)\mathbf{e}_\parallel\mathbf{e}_\parallel^\top$, so $f_{\mathrm{exo}}$ admits the exact continuous location mixture of isotropic Gaussians
$$\mathcal{N}(\mathbf{x}_c, \Sigma_d) = \int_{-\infty}^{\infty} \mathcal{N}\!\big(\mathbf{x}_c + s\,\mathbf{e}_\parallel,\; \lambda_\perp I_2\big)\,\mathcal{N}\!\big(s;\, 0,\, \lambda_\parallel - \lambda_\perp\big)\,ds.$$
Consequently, finite mixtures of isotropic kernels placed along the active fault conduit reduce the anisotropy KL divergence arbitrarily close to $0$ (verified by exact 1D quadrature in `verify.py`: $K=64$ components give $\mathrm{KL} = 7.43\times 10^{-10}$ vs $0.6381$ for a single isotropic Gaussian at $a=3.5$). This motivates using a causal multi-event mixture of isotropic kernels $\hat f_{\mathrm{active},d}$ in Part II to track elongated migrating conduits without parametric directional covariance estimation. $\blacksquare$

**Theorem 4 (Spatial Dilution Paradox of Temporal-Only Nonstationary ETAS & Two-Component Physical-Scale Resolution).**
Suppose during an active swarm, seismicity localizes to a conduit patch $A_{\mathrm{sw}} \subset \mathcal{S}$ with regional static prior mass $\epsilon \equiv \int_{A_{\mathrm{sw}}} f_0(\mathbf{x})\,d\mathbf{x} \ll 1$, while historical triggering $\Psi_{\mathrm{loc}} = \int_{A_{\mathrm{sw}}}\Psi_d^{\mathrm{hist}}(\mathbf{x})\,d\mathbf{x}$ is concentrated on $A_{\mathrm{sw}}$. Under a model with temporal background $\hat\mu$ and static spatial map $f_0(\mathbf{x})$, the probability assigned to $A_{\mathrm{sw}}$ is $P(A_{\mathrm{sw}};\hat\mu) = \frac{\Psi_{\mathrm{loc}} + \epsilon\overline{M}_1\hat\mu}{\Psi_{\mathrm{loc}} + \overline{M}_1\hat\mu}$. Differentiating gives $\frac{\partial}{\partial\hat\mu}P(A_{\mathrm{sw}};\hat\mu) = -\frac{(1-\epsilon)\overline{M}_1\Psi_{\mathrm{loc}}}{(\Psi_{\mathrm{loc}}+\overline{M}_1\hat\mu)^2} < 0$. Consequently, raising $\hat\mu > \mu_0$ on static $f_0(\mathbf{x})$ strictly degrades the expected spatial log-score of swarm events by
$$\Delta\mathrm{IGPE}_{\mathrm{spc}} = \ln\!\left(\frac{\Psi_{\mathrm{loc}} + \epsilon\overline{M}_1\hat\mu}{\Psi_{\mathrm{loc}} + \epsilon\overline{M}_1\mu_0}\right) - \ln\!\left(\frac{\Psi_{\mathrm{loc}} + \overline{M}_1\hat\mu}{\Psi_{\mathrm{loc}} + \overline{M}_1\mu_0}\right) < 0,$$
which scales as $-\ln\frac{1+\overline{M}_1\hat\mu/\Psi_{\mathrm{loc}}}{1+\overline{M}_1\mu_0/\Psi_{\mathrm{loc}}}$ as $\epsilon\to 0$ and can exceed the count gain $\mathrm{IGPE}_{\mathrm{cnt}} > 0$.

**Resolution:** Decomposing background seismicity into steady regional tectonic loading plus localized transient swarm intrusion,
$$\hat\mu(t_d,\mathbf{x}) = \min\!\big(\hat\mu(t_d), \mu_0\big)\,f_0(\mathbf{x}) + \max\!\big(\hat\mu(t_d) - \mu_0, 0\big)\,\hat f_{\mathrm{active},d}(\mathbf{x}),$$
where $\hat f_{\mathrm{active},d}(\mathbf{x})$ is a causal exponentially-decayed multi-event isotropic kernel mixture ($\tau_x = 14\text{ d}$, $\kappa_0 = 2$, $5\%$ static-prior floor) evaluated at the grid-independent physical ETAS fault-conduit length scale $h = d_0$ (learned strictly by training-period ETAS MLE, matching $\Psi_d^{\mathrm{hist}}$ with zero coupling to cell width $\Delta x$), preserves baseline mass on $f_0(\mathbf{x})$ during quiescence while directing excess exogenous rate $\max(\hat\mu-\mu_0,0)$ onto active conduits ($\epsilon_{\mathrm{eff}} \to O(1)$). $\blacksquare$

### 5. Exact Cell Integration, Strict Zero-Leakage Causal Protocol, and Complete Hyperparameter Disclosure

1. **Exact Gamma-Gaussian `erf` cell integration (eliminating cell-center aliasing):**
   Because trained fault-conduit scales ($d_0 \approx 0.10\text{–}0.44\text{ km}$) can be an order of magnitude smaller than grid cell widths ($\Delta x \approx 0.44\text{–}4.15\text{ km}$), point evaluation at cell centers (`sub=1`) suffers severe spatial aliasing. Using the exact Gamma$(q-1,1)$ scale-mixture representation of the 2D isotropic power-law kernel ($q=1.6$),
   $$\frac{q-1}{\pi d^2}\!\left(1 + \frac{(x-x_i)^2+(y-y_i)^2}{d^2}\right)^{-q} = \int_0^\infty \frac{s^{q-2} e^{-s}}{\Gamma(q-1)}\cdot\frac{s}{\pi d^2}\exp\!\left(-\frac{s[(x-x_i)^2+(y-y_i)^2]}{d^2}\right)ds,$$
   the exact integral over any rectangular cell $[x_a,x_b]\times[y_a,y_b]$ separates into a 32-node quadrature ($s=e^z$, $z\in[-20,4]$) of 1D `erf` differences:
   $$\iint_{[x_a,x_b]\times[y_a,y_b]} g_x(\mathbf{x}-\mathbf{x}_i;d)\,dx\,dy = \int_0^\infty \frac{s^{q-2} e^{-s}}{4\Gamma(q-1)}\!\left[\operatorname{erf}\!\frac{\sqrt{s}(x_b-x_i)}{d} - \operatorname{erf}\!\frac{\sqrt{s}(x_a-x_i)}{d}\right]\!\left[\operatorname{erf}\!\frac{\sqrt{s}(y_b-y_i)}{d} - \operatorname{erf}\!\frac{\sqrt{s}(y_a-y_i)}{d}\right]ds.$$
   This achieves $5.04\times 10^{-6}$ max error against 2D `scipy.integrate.dblquad` at $d=0.09\text{ km}$ on a $4\text{ km}$ cell, eliminates $+98.7\text{ nats}$ of cell-center aliasing on Long Valley `24x24`, and matches `15x15` midpoint quadrature to 4 decimal places while running $4\times$ faster.

2. **Strict training-only geometry, self-consistent 400-day ETAS MLE, and zero-leakage telemetry:**
   - **Training-only grids & centers:** For Systems 1–5 (Long Valley, The Geysers, 2015 San Ramon, 2025–2026 San Ramon, Cahuilla), coordinate centers (training medians), spatial grids (`make_grid`, 1st–99th training percentiles + $15\%$ margin), static KDE $f_0(\mathbf{x})$, ETAS MLEs, NBD dispersion $r$, and external driver fits use **strictly training-period events only**. System 4 uses its own 2005–2015 training setup independent of System 3 (2005–2014). Out-of-box events are counted strictly on the evaluated test window $[d_{\mathrm{te},0}, d_{\mathrm{te},1})$ and clipped identically across all models `M0`–`M5`: `3/2676` Long Valley, `24/1184` The Geysers, `0/247` 2015 San Ramon, `1/450` 2025–2026 San Ramon, `2/455` Cahuilla, `2/317` 2012 Brawley, `0/139` 2016 Bombay Beach, `0/440` 2020 Westmorland. For BSZ Systems 6–8, an exact pre-specified regional box (`make_grid_box`, zero percentile shrinkage) centered at $(33.12^\circ, -115.60^\circ)$ spanning $[-18, 18]\times[-22, 22]\text{ km}$ ($+5\%$ pad, `cw = 2.00 km` at `20x24`) is used without inspecting test events.
   - **Self-consistent 400-day ETAS MLE & optimizer bounds:** Both the log-intensity pair sum and compensator integral use the exact same 400-day horizon (`rem0 = min(max(T0 - t, 0), 400)`, `rem1 = min(max(T1 - t, 0), 400)`). Parameterizing directly in $(\ln\mu, \ln n_{\mathrm{br}}, \alpha, \ln c, \ln(p-1), \ln d_0, \gamma)$ enforces exact box bounds $n_{\mathrm{br}} \in [10^{-4}, 0.94]$, $p-1 \in [0.03, 1.5]$, $c \in [10^{-4}, 0.5]\text{ d}$, $d_0 \in [0.05, 10.0]\text{ km}$, $\gamma \in [0, 0.6]$, $\alpha \in [0, \min(0.85\,b, 1.0)]$ (fixed $q=1.6$; weak quadratic regularization $0.05$ on $(\ln(p-1), \ln c, \ln d_0)$). Both infinite-horizon $n$ and 400-day effective branching ratio $n_{400} = n\,G(400)$ are reported.
   - **Strict causal telemetry:** `causal_locf` returns `NaN` whenever $d - \tau_{\mathrm{lag}} < t_{\mathrm{ext},0}$ (zero backward leak of `yg[0]`), and `causal_diff_ema` holds increments identically at $0.0$ before the first causally available day $k_0$. Long Valley UNR GNSS uses `lag = 1.0 d` (with `0.0 d` explicitly marked non-causal same-day upper bound, and operational UNR rapid/final latency ~1–2 d / ~14 d noted); The Geysers USGS NWIS `11463000` uses **`lag = 2.0 d`** so daily Pacific-time means end 16–17 h before UTC forecast day start (zero PST/UTC overlap); BSZ `P506` GNSS LRT runs strictly on the $2{,}465$ operational training days $t \ge t_{\mathrm{P506},0} + 1\text{ d}$.
   - **External driver selection rule (transparent disclosure):** AIC gating ($\Delta\mathrm{AIC} = \mathrm{LRT} - 2\Delta k > 0$) is applied to the 1-extra-parameter monotonic log-linear models in The Geysers ($\Delta\mathrm{AIC} = +0.34 > 0$, kept) and BSZ ($\Delta\mathrm{AIC} = -2.00 < 0$, gated out). Long Valley uses a **physics-motivated** 3-parameter Dieterich Rate-and-State GNSS driver (`RDOM`–`MWTP`, following Hainzl et al. 2026) whose 2007–2013 training $\mathrm{LRT} = +2.56$ yields $\Delta\mathrm{AIC} = -1.44 < 0$; both `M5_StrictAIC` (uniform AIC gate, reverting Long Valley to `M3`) and `M5_Fused_Hybrid` are reported.

3. **Complete Hyperparameter & Protocol Disclosure Table:**

| Parameter / Setting | Scope | Value & Justification / Notes |
| :--- | :--- | :--- |
| Kalman correlation time $\tau_c$, noise $q_{\log}$ | Shared (all 8) | $\tau_c = 14\text{ d}$, $q_{\log} = 0.18$ with `q_step = 6 * q_log^2 * (1 - a^2)` $\Rightarrow$ stationary log-rate std $\sigma_{\log} = \sqrt{6}\,q_{\log} = 0.441$ (variance $0.1944$; initial $P_0 = q_{\log}^2 = 0.0324$) |
| Llenos–Michael ensemble (`M2a`/`M2b`) | Shared (all 8) | Lookback windows $(1, 3, 7, 14, 30)\text{ d}$, exponential score half-life $14\text{ d}$ |
| Active-conduit kernel $\hat f_{\mathrm{active},d}$ | Shared (all 8) | $\tau_x = 14\text{ d}$, $\kappa_0 = 2$, $5\%$ static-prior mix, bandwidth $h = d_0$ (adopted during revision cell-size audit, removing v1's $0.55\,\Delta x$ floor) |
| ETAS kernel & optimizer bounds | Shared (all 8) | $q = 1.6$, 400-day pair-sum & compensator horizon, exact box cap $n_{\mathrm{br}} \le 0.94$, $p-1 \ge 0.03$, $c \ge 10^{-4}\text{ d}$ |
| Base grid size (`nx x ny`) | Region-specific | LV `24x24` (`2.07 km`), GY/SR15/SR25/CA `20x20` (`0.82/0.95/0.91/0.67 km`), BSZ `20x24` (`2.00 km`, fixed box) |
| Static KDE `floor_frac` | Region-specific | `0.02` (LV, GY), `0.05` (SR15, SR25, CA), `0.08` (BSZ regional transfer box) |
| ETAS training burn-in & sample size | Region-specific | `30 d` burn-in (LV $n_{\mathrm{tr}}=926$, GY $n_{\mathrm{tr}}=754$); `0 d` burn-in (SR15 $n_{\mathrm{tr}}=280$, SR25 $n_{\mathrm{tr}}=538$, **CA $n_{\mathrm{tr}}=23$ small sample**, BSZ $n_{\mathrm{tr}}=575$) |
| Magnitude cutoff $M_c$ | Region-specific | `1.5` (SR15, SR25), `1.7` (LV, CA), `2.0` (GY, BSZ) |
| External EMA window & causal lag | Region-specific | LV GNSS: `30 d` EMA, `1 d` lag (non-causal `0 d` UB + `1–365 d` sweep); GY NWIS: `21 d` EMA, `2 d` lag (zero PST/UTC overlap); BSZ P506: `3 d` EMA speed, `1 d` lag |

## Verification

All theoretical identities (including Theorem 2.2's Toeplitz Schur-complement check, Theorem 3's isotropic Gaussian mixture quadrature, and the exact Gamma-Gaussian `erf` 2D cell integral check against `dblquad`), stochastic Cox–Hawkes Monte Carlo simulations, all 8 zero-leakage California swarm benchmarks, and the 100% uncached Part III cell-size stability and discretization audit are verified end-to-end by running `python3 -W error verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, single-threaded BLAS, zero warnings, exit code `0`, runtime `23.1 s`).

Verbatim stdout of `python3 -W error verify.py`:

```text
====================================================================================================
PART I: EXACT POINT-PROCESS PREDICTABILITY THEOREMS (THEOREMS 1-4) & MONTE CARLO VERIFICATION
====================================================================================================
[Theorem 1.1] Exact Count-Space Bregman/KL Factorization max error = 4.26e-14 (< 1e-12 PASS)
[Theorem 1.2] Pointwise sandwich verified on 5000 samples (PASS); extreme-burst (CV=13.4) adiabatic mean-field IGPE(n=0.80) = 0.0865 <= ln(1/n) = 0.2231 (PASS)
[Theorem 1.3] Exp Volterra max err = 2.19e-07, phi_1d = 0.4736, Mbar_1d^2 = 2.492x; Omori(c=0.005d,p=1.15,n=0.70): Mbar_1d = 1.4875, phi_1d = 0.4463, Mbar_1d^2 = 2.21x (PASS)
[Cox-Hawkes MC N=129494] CT IGPE=0.00371 (th=0.00353, J_stoch=1.255) | 1d IGPE=0.00808 (th=0.00814, J_1d=1.161) | 1d/CT amp=2.18x (Mbar^2*J_1d/J_stoch=2.31x vs Mbar^2=2.492x)
[Theorem 2.0-2.3] R_obs MC=13.175 (exact 13.333, ac1=+0.0002); 30-seed Riccati MSE=0.7133 (exact 0.7136)
  1d IGPE vs Stat-ETAS: Cat-Kalman=0.00228 (th 0.00220) < Ext-only=0.00333 (th 0.00309) < Fused=0.00379 (th 0.00362)
  Corollary 2.3: 50d Fano MC=28.26 (inf th=36.11); stationary-ETAS bias n=0.70 -> n_eff=0.834
[Theorem 2.2 All-Lag Exact Check] (tau_c=10, Delta=1, gamma_ext=3: R2_filt=0.3333, R2_noncausal=0.5000; max Toeplitz-Schur err=4.33e-06 < 1e-5 PASS):
  lag=+5: 0.1004(0.1004) | lag=+1: 0.2234(0.2234) | lag=+0: 0.2729(0.2729) | lag=-1: 0.3333(0.3333) | lag=-2: 0.3883(0.3883) | lag=-4: 0.4498(0.4498) | lag=-8: 0.4899(0.4899) | lag=-15: 0.4994(0.4994) | lag=-30: 0.5000(0.5000)
[Theorem 3] Single isotropic Gaussian KL (a=3.5): MC=0.63745 vs exact ln((a+1/a)/2)=0.63809 (PASS)
  Isotropic Gaussian mixture along strike (exact quad KL): K=4:0.3755, K=16:4.96e-03, K=32:2.62e-05, K=64:7.43e-10 (< 1e-8 PASS)
[Theorem 4] Spatial Dilution Paradox (10x mu boost, eps=0.05): exact spatial loss = -0.8309 nats/event (PASS)
[Spatial Cell Integral] 32-node Gamma-Gaussian erf power-law (q=1.6, d=0.09km on 4km cell) max err vs dblquad = 5.04e-06 (< 1e-5 PASS)

====================================================================================================
PART II: STRICT ZERO-LEAKAGE CAUSAL NEXT-DAY CALIFORNIA BENCHMARK (8 OOS EVALUATIONS, 5 REGIONS)
====================================================================================================
[Embedded Real-Data Provenance (Zero Network Calls)]:
  lv_07_25      : n= 3616, sha256_16=b15100cee9ae4b67, src=usgs_longvalley_2007_2025.csv
  gy_15_24      : n= 1947, sha256_16=0cebac9c73db0a03, src=usgs_geysers_2015_2024.csv
  sr_05_14      : n=  280, sha256_16=bbc03dded5e1c9ce, src=usgs_sanramon_2005_2014.csv
  sr_15         : n=  258, sha256_16=a12c08a16ef56d1c, src=usgs_sanramon_2015.csv
  sr_25_26      : n=  456, sha256_16=1c6869417bda7ad5, src=usgs_sanramon_2025_2026.csv
  ca_15_20      : n=  500, sha256_16=d8e7c259be7a6827, src=usgs_cahuilla_2015_2020.csv
  bsz_05_11     : n=  575, sha256_16=d156e134aad12f5f, src=usgs_bsz_2005_2011.csv
  br_12         : n=  374, sha256_16=b0089b9bdb0d00ba, src=usgs_brawley_2012.csv
  bb_16         : n=  158, sha256_16=2babb4587336e0b1, src=usgs_bombay_2016.csv
  wm_20         : n=  493, sha256_16=d697ed3ec835bc06, src=usgs_westmorland_2020.csv
  gnss_RDOM     : n= 6589, sha256_16=d8c8b910ff4b90ee, src=gnss_RDOM.tenv3
  gnss_MWTP     : n= 6747, sha256_16=c69c4633157bb778, src=gnss_MWTP.tenv3
  gnss_P506     : n= 5738, sha256_16=4a9094c0927dc53c, src=gnss_P506.tenv3
  nwis_11463000 : n= 4019, sha256_16=03199c547328c99e, src=nwis_11463000.json

[System 1: Long Valley Caldera] Train-only grid 24x24 (cw=2.07km, center=(37.5370,-118.8453), OOS_clipped=3/2676, n_tr=926)
  Train 2007-2013 MLE (400d): n=0.940 (n400=0.553), mu0=0.1727/d, d0=0.101km, Mbar_1d=1.405, phi_1d=0.084
  Physics-motivated RS-GNSS (RDOM-MWTP dE, 1d lag): r=0.2269/d, Asig'=36.43mm, ta=7.27yr | Train LRT=+2.56, Delta-AIC=-1.44 (<0: NOT AIC-gated)
  Alternative RS-GNSS (RDOM U uplift, 1d lag):      r=0.2048/d, Asig'=205.34mm, ta=14.11yr | Train LRT=+1.94, Delta-AIC=-2.06

--- System 1a: Long Valley Caldera 2014-2025 (12 yr OOS, 4361d, UNR GNSS 1d lag, exact cell integral) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              | 1598.1/2676 |  -1.5972 |  -0.4378 |  -1.1593 |  -0.1067 |  -0.7542 | 0.0002 | 0.0040 | 0.0001 | 0.949
M1_StatETAS               | 1878.7/2676 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.959
M2a_LMEns_StatSpc         | 2811.5/2676 |  -0.0996 |  +0.0790 |  -0.1786 |  +0.0066 |  -0.1006 | 0.0374 | 0.0979 | 0.0043 | 0.963
M2b_LMEns_2CompCond       | 2811.5/2676 |  +0.0969 |  +0.0790 |  +0.0179 |  +0.0066 |  +0.0075 | 0.0578 | 0.0979 | 0.1657 | 0.963
M3a_Kalman_StatSpc        | 2185.7/2676 |  +0.0343 |  +0.0825 |  -0.0482 |  +0.0124 |  -0.0349 | 0.1539 | 0.0006 | 0.0012 | 0.963
M3_Kalman_2CompCond       | 2185.7/2676 |  +0.0976 |  +0.0825 |  +0.0151 |  +0.0124 |  +0.0111 | 0.0003 | 0.0006 | 0.0278 | 0.963
M4a_ExtRS_GNSS_StatSpc    | 1921.7/2676 |  +0.0191 |  +0.0297 |  -0.0106 |  +0.0096 |  -0.0056 | 0.0000 | 0.0000 | 0.0008 | 0.956
M4b_ExtRS_GNSS_2CompC     | 1921.7/2676 |  +0.0427 |  +0.0297 |  +0.0130 |  +0.0096 |  +0.0100 | 0.0000 | 0.0000 | 0.0110 | 0.956
M5_Fused_RSdE_Kal_2C      | 2254.6/2676 |  +0.1229 |  +0.1046 |  +0.0183 |  +0.0188 |  +0.0138 | 0.0001 | 0.0001 | 0.0480 | 0.962
M5u_Fused_RSU_Kal_2C      | 2082.7/2676 |  +0.1039 |  +0.0891 |  +0.0147 |  +0.0151 |  +0.0130 | 0.0001 | 0.0002 | 0.0224 | 0.958
  >> Paired HAC (M5_Fused_RSdE_Kal_2C vs M3_Kalman_2CompCond): dIGPE_tot=+0.0253 (p=0.0000, VIF=1.09), dIGPE_cnt=+0.0221 (p=0.0000)

--- System 1b: Long Valley CAUSAL ACTIVE SWARMS (prev7>=5, 991d) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |  363.1/1342 |  -2.5736 |  -0.8295 |  -1.7441 |  -0.1959 |  -1.1532 | 0.0022 | 0.0052 | 0.0017 | 0.854
M1_StatETAS               |  688.3/1342 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.898
M2a_LMEns_StatSpc         | 1627.7/1342 |  -0.1755 |  +0.1595 |  -0.3350 |  +0.0184 |  -0.2219 | 0.0633 | 0.0772 | 0.0047 | 0.941
M2b_LMEns_2CompCond       | 1627.7/1342 |  +0.1524 |  +0.1595 |  -0.0071 |  +0.0184 |  -0.0021 | 0.1065 | 0.0772 | 0.6861 | 0.941
M3a_Kalman_StatSpc        |  951.3/1342 |  +0.0639 |  +0.1481 |  -0.0842 |  +0.0184 |  -0.0730 | 0.1805 | 0.0011 | 0.0032 | 0.917
M3_Kalman_2CompCond       |  951.3/1342 |  +0.1573 |  +0.1481 |  +0.0092 |  +0.0184 |  +0.0150 | 0.0016 | 0.0011 | 0.3560 | 0.917
M4a_ExtRS_GNSS_StatSpc    |  730.8/1342 |  +0.0152 |  +0.0260 |  -0.0108 |  +0.0058 |  -0.0096 | 0.0164 | 0.0000 | 0.0177 | 0.901
M4b_ExtRS_GNSS_2CompC     |  730.8/1342 |  +0.0307 |  +0.0260 |  +0.0047 |  +0.0058 |  +0.0061 | 0.0000 | 0.0000 | 0.0612 | 0.901
M5_Fused_RSdE_Kal_2C      | 1018.9/1342 |  +0.1761 |  +0.1680 |  +0.0081 |  +0.0215 |  +0.0148 | 0.0012 | 0.0008 | 0.4728 | 0.926
M5u_Fused_RSU_Kal_2C      |  942.5/1342 |  +0.1622 |  +0.1533 |  +0.0089 |  +0.0199 |  +0.0152 | 0.0011 | 0.0007 | 0.3771 | 0.917
  >> Paired HAC (M5_Fused_RSdE_Kal_2C vs M3_Kalman_2CompCond): dIGPE_tot=+0.0188 (p=0.0026, VIF=1.47), dIGPE_cnt=+0.0199 (p=0.0016)
  [CSEP Binary Spatial Calibration (Bayona et al. 2026 Fig. 5)]:
    M1_StatETAS             : calibration area A = 0.069, frac(zeta>0.05) = 0.971
    M2a_LMEns_StatSpc       : calibration area A = 0.104, frac(zeta>0.05) = 0.973
    M3_Kalman_2CompCond     : calibration area A = 0.057, frac(zeta>0.05) = 0.967
    M4b_ExtRS_GNSS_2CompC   : calibration area A = 0.059, frac(zeta>0.05) = 0.967
    M5_Fused_RSdE_Kal_2C    : calibration area A = 0.050, frac(zeta>0.05) = 0.963
  [Long Valley UNR GNSS Latency Sweep (M4a_ExtRS vs M1_StatETAS; zero yg[0] backward leak)]:
    (Note: lag=0.0d is a NON-CAUSAL same-day upper bound [UNR .tenv3 averages 00:00-24:00 UTC]; real-time UNR rapid/final adds ~1-2d / ~14d.)
    lag=  0.0d (n_tr=2557): Fixed-1d-par cnt=+0.0323(p=0.0000,nbd=+0.0103) | Per-lag-refit cnt=+0.0254(p=0.0000,ta=8.6yr) [NON-CAUSAL SAME-DAY UB]
    lag=  1.0d (n_tr=2557): Fixed-1d-par cnt=+0.0297(p=0.0000,nbd=+0.0096) | Per-lag-refit cnt=+0.0297(p=0.0000,ta=7.3yr)
    lag=  7.0d (n_tr=2557): Fixed-1d-par cnt=+0.0270(p=0.0000,nbd=+0.0089) | Per-lag-refit cnt=+0.0314(p=0.0000,ta=6.7yr)
    lag= 30.0d (n_tr=2557): Fixed-1d-par cnt=+0.0310(p=0.0000,nbd=+0.0098) | Per-lag-refit cnt=+0.0295(p=0.0000,ta=7.8yr)
    lag= 90.0d (n_tr=2524): Fixed-1d-par cnt=+0.0263(p=0.0000,nbd=+0.0085) | Per-lag-refit cnt=+0.0327(p=0.0000,ta=7.1yr)
    lag=365.0d (n_tr=2249): Fixed-1d-par cnt=+0.0236(p=0.0000,nbd=+0.0073) | Per-lag-refit cnt=-0.3808(p=0.0000,ta=118.9yr)

[System 2: The Geysers] Train-only grid 20x20 (cw=0.82km, center=(38.8108,-122.7950), OOS_clipped=24/1184, n_tr=754)
  Train 2015-2018 MLE (400d): n=0.807 (n400=0.296, p=1.030), mu0=0.3964/d, d0=0.135km
  NWIS-Hydro 11463000 (2d lag, zero PST/UTC overlap): beta=+0.062, LRT=+2.34, Delta-AIC=+0.34 -> KEPT (AIC-gated)

--- System 2: The Geysers 2019-2024 (6 yr OOS, 2191d, USGS NWIS 11463000 2d lag) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              | 1144.2/1184 |  -0.0458 |  -0.0034 |  -0.0425 |  -0.0022 |  -0.0414 | 0.0001 | 0.4389 | 0.0000 | 0.965
M1_StatETAS               | 1203.4/1184 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.967
M2a_LMEns_StatSpc         | 1248.0/1184 |  -0.0301 |  -0.0275 |  -0.0026 |  -0.0192 |  -0.0019 | 0.0123 | 0.0232 | 0.1833 | 0.974
M2b_LMEns_2CompCond       | 1248.0/1184 |  -0.0219 |  -0.0275 |  +0.0057 |  -0.0192 |  +0.0051 | 0.1259 | 0.0232 | 0.3226 | 0.974
M3a_Kalman_StatSpc        | 1294.0/1184 |  -0.0031 |  +0.0002 |  -0.0034 |  +0.0012 |  -0.0028 | 0.6586 | 0.9740 | 0.0260 | 0.977
M3_Kalman_2CompCond       | 1294.0/1184 |  +0.0072 |  +0.0002 |  +0.0069 |  +0.0012 |  +0.0061 | 0.4665 | 0.9740 | 0.1593 | 0.977
M4a_ExtHydro_StatSpc      | 1144.6/1184 |  +0.0092 |  +0.0091 |  +0.0001 |  +0.0066 |  +0.0002 | 0.0005 | 0.0009 | 0.7907 | 0.968
M5_Fused_HydKal_2C        | 1257.3/1184 |  +0.0134 |  +0.0058 |  +0.0076 |  +0.0050 |  +0.0067 | 0.1838 | 0.4512 | 0.1180 | 0.976
  >> Paired HAC (M4a_ExtHydro_StatSpc vs M2a_LMEns_StatSpc): dIGPE_tot=+0.0394 (p=0.0004, VIF=0.68), dIGPE_cnt=+0.0367 (p=0.0011)

[System 3: 2015 San Ramon] Train-only grid 20x20 (cw=0.95km, center=(37.8025,-121.9667), OOS_clipped=0/247, n_tr=280); MLE n=0.940 (n400=0.582), d0=0.213km

--- System 3: 2015 San Ramon Swarm (Llenos & Michael 2019 event; Train 2005-2014) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |    4.7/247  |  -6.1739 |  -3.0281 |  -3.1457 |  -0.9805 |  -3.0909 | 0.0518 | 0.0610 | 0.0445 | 0.623
M1_StatETAS               |   76.0/247  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.787
M2a_LMEns_StatSpc         |  196.4/247  |  -0.4195 |  +0.3983 |  -0.8178 |  +0.0055 |  -0.7531 | 0.0357 | 0.1576 | 0.0835 | 0.770
M2b_LMEns_2CompCond       |  196.4/247  |  +0.3621 |  +0.3983 |  -0.0362 |  +0.0055 |  -0.0317 | 0.1540 | 0.1576 | 0.3720 | 0.770
M3a_Kalman_StatSpc        |   77.6/247  |  -0.0019 |  +0.0172 |  -0.0191 |  +0.0023 |  -0.0231 | 0.3970 | 0.0808 | 0.0735 | 0.787
M3_Kalman_2CompCond       |   77.6/247  |  +0.0154 |  +0.0172 |  -0.0018 |  +0.0023 |  -0.0017 | 0.0733 | 0.0808 | 0.2810 | 0.787

[System 4: 2025-2026 San Ramon] Train-only grid 20x20 (cw=0.91km, center=(37.7871,-121.9635), OOS_clipped=1/450, n_tr=538); MLE n=0.940 (n400=0.789), d0=0.174km

--- System 4: 2025-2026 San Ramon Swarm (Post-2019 OOS! Train 2005-2015) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |   97.2/450  |  -3.9534 |  -1.3986 |  -2.5548 |  -0.5571 |  -2.5558 | 0.0078 | 0.0255 | 0.0043 | 0.924
M1_StatETAS               |  315.7/450  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.963
M2a_LMEns_StatSpc         |  508.5/450  |  -0.4577 |  -0.1335 |  -0.3243 |  -0.0514 |  -0.4000 | 0.0008 | 0.0998 | 0.0045 | 0.957
M2b_LMEns_2CompCond       |  508.5/450  |  -0.1714 |  -0.1335 |  -0.0379 |  -0.0514 |  -0.0450 | 0.0328 | 0.0998 | 0.0239 | 0.957
M3a_Kalman_StatSpc        |  324.5/450  |  -0.0078 |  +0.0124 |  -0.0202 |  +0.0055 |  -0.0212 | 0.0455 | 0.0918 | 0.0194 | 0.963
M3_Kalman_2CompCond       |  324.5/450  |  +0.0145 |  +0.0124 |  +0.0021 |  +0.0055 |  +0.0014 | 0.0745 | 0.0918 | 0.1018 | 0.963

[System 5: Cahuilla] Train-only grid 20x20 (cw=0.67km, center=(33.5180,-116.7928), OOS_clipped=2/455, n_tr=23 [small sample!]); MLE n=0.940 (n400=0.439), d0=0.162km

--- System 5: Cahuilla Fluid Swarm 2017-2019 (Ross et al. 2020; Train 2015-2016, 23 events) ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |   34.5/455  |  -3.4772 |  -1.4400 |  -2.0373 |  -0.7893 |  -2.0553 | 0.0000 | 0.0000 | 0.0000 | 0.920
M1_StatETAS               |  142.2/455  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.929
M2a_LMEns_StatSpc         |  484.0/455  |  -0.3856 |  +0.4090 |  -0.7946 |  +0.1220 |  -0.8359 | 0.0000 | 0.0000 | 0.0000 | 0.969
M2b_LMEns_2CompCond       |  484.0/455  |  +0.3945 |  +0.4090 |  -0.0145 |  +0.1220 |  -0.0165 | 0.0000 | 0.0000 | 0.2838 | 0.969
M3a_Kalman_StatSpc        |  147.0/455  |  +0.0020 |  +0.0237 |  -0.0218 |  +0.0108 |  -0.0242 | 0.2605 | 0.0000 | 0.0000 | 0.929
M3_Kalman_2CompCond       |  147.0/455  |  +0.0229 |  +0.0237 |  -0.0008 |  +0.0108 |  -0.0007 | 0.0000 | 0.0000 | 0.2740 | 0.929

[BSZ Train 2005-2011] Exact fixed box [-18,18]x[-22,22]km+5% 20x24 (cw=2.00km, n_tr=575); MLE n=0.894 (n400=0.834), mu0=0.0538/d, d0=0.442km
  UNR P506-GNSS (2465 operational train days): monotonic beta=+0.0000, LRT=+0.00, Delta-AIC=-2.00 -> GATED OUT (AIC-gated)

--- System 6: 2012 Brawley Swarm (Bayona 2026 event; Train 2005-2011) [OOS_clipped=2/317] ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |   16.9/317  |  -2.1524 |  -1.3533 |  -0.7991 |  -0.2319 |  -1.0462 | 0.2510 | 0.2739 | 0.2155 | 0.827
M1_StatETAS               |  215.6/317  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.960
M2a_LMEns_StatSpc         |  255.2/317  |  -0.3197 |  -0.2786 |  -0.0411 |  -0.1741 |  -0.0568 | 0.2776 | 0.2846 | 0.3252 | 0.933
M2b_LMEns_2CompCond       |  255.2/317  |  -0.2650 |  -0.2786 |  +0.0136 |  -0.1741 |  +0.0256 | 0.2875 | 0.2846 | 0.2424 | 0.933
M3a_Kalman_StatSpc        |  219.8/317  |  +0.0139 |  +0.0148 |  -0.0009 |  +0.0136 |  +0.0035 | 0.4635 | 0.4573 | 0.7635 | 0.960
M3_Kalman_2CompCond       |  219.8/317  |  +0.0171 |  +0.0148 |  +0.0023 |  +0.0136 |  +0.0032 | 0.4512 | 0.4573 | 0.4122 | 0.960

--- System 7: 2016 Bombay Beach Swarm (Train 2005-2011) [OOS_clipped=0/139] ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |   16.9/139  |  -4.7850 |  -1.5175 |  -3.2675 |  -0.4383 |  -2.6795 | 0.2698 | 0.2729 | 0.2685 | 0.880
M1_StatETAS               |   68.9/139  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.947
M2a_LMEns_StatSpc         |  137.3/139  |  -0.4355 |  +0.2109 |  -0.6464 |  +0.0681 |  -0.7465 | 0.1335 | 0.5585 | 0.2388 | 0.920
M2b_LMEns_2CompCond       |  137.3/139  |  +0.1366 |  +0.2109 |  -0.0743 |  +0.0681 |  -0.1951 | 0.6891 | 0.5585 | 0.0616 | 0.920
M3a_Kalman_StatSpc        |   74.6/139  |  +0.0253 |  +0.0117 |  +0.0137 |  +0.0056 |  +0.0288 | 0.2738 | 0.6181 | 0.6160 | 0.933
M3_Kalman_2CompCond       |   74.6/139  |  +0.0112 |  +0.0117 |  -0.0004 |  +0.0056 |  -0.0054 | 0.6233 | 0.6181 | 0.8310 | 0.933

--- System 8: 2020 Westmorland Swarm (Train 2005-2011) [OOS_clipped=0/440] ---
Model                     |  Nfore/Nobs | IGPE_tot | IGPE_cnt | IGPE_spc | IGPE_nbd | IGPA_bin |  p_tot |  p_cnt |  p_spc | Cov95
------------------------------------------------------------------------------------------------------------------------
M0_StaticKDE              |   13.7/440  |  -5.9848 |  -3.9905 |  -1.9942 |  -0.7692 |  -1.4773 | 0.2829 | 0.2848 | 0.2795 | 0.820
M1_StatETAS               |  228.1/440  |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 |  +0.0000 | 1.0000 | 1.0000 | 1.0000 | 0.836
M2a_LMEns_StatSpc         |  401.4/440  |  -0.5305 |  -0.4035 |  -0.1270 |  -0.0906 |  -0.2148 | 0.2581 | 0.2592 | 0.2546 | 0.836
M2b_LMEns_2CompCond       |  401.4/440  |  -0.4483 |  -0.4035 |  -0.0448 |  -0.0906 |  -0.0572 | 0.2556 | 0.2592 | 0.2716 | 0.836
M3a_Kalman_StatSpc        |  232.8/440  |  +0.0023 |  +0.0008 |  +0.0015 |  +0.0008 |  +0.0037 | 0.7598 | 0.8961 | 0.8493 | 0.836
M3_Kalman_2CompCond       |  232.8/440  |  -0.0001 |  +0.0008 |  -0.0010 |  +0.0008 |  -0.0016 | 0.9832 | 0.8961 | 0.1351 | 0.836

====================================================================================================
POOLED CROSS-SWARM SYNTHESIS (8 INDEPENDENT OOS CALIFORNIA EVALUATIONS)
====================================================================================================
Total OOS target earthquakes: 5908 across 8 independent California swarm evaluations
  M2a_LMEns_StatSpc     (Llenos-Michael static space): IGPE_tot = -0.2002 (cnt +0.0282, spc -0.2284; 0/8 positive)
    M2a loss taxonomy: 8/8 spc<0, 4/8 cnt<0 | 4/8 pure spatial dilution, 4/8 both cnt&spc<0, 0/8 pure count loss
  M2b_LMEns_2CompCond   (+ Conduit 2-Comp spatial)   : IGPE_tot = +0.0276 (spatial rescue = +0.2278; improves spc on 8/8)
  M3a_Kalman_StatSpc    (Catalog Kalman static space): IGPE_tot = +0.0159 (spc -0.0262; beats M3 on Systems 7-8 Bombay Beach & Westmorland)
  M3_Kalman_2CompCond   (Catalog Kalman + 2-Comp)    : IGPE_tot = +0.0503 (cnt +0.0421, spc +0.0083; 7/8 positive, beats M3a on 6/8, Westmorland tie -0.0001)
  M5_StrictAIC          (Uniform AIC gate; LV->M3)   : IGPE_tot = +0.0516 (cnt +0.0432, spc +0.0084; Geysers kept, LV & BSZ gated out)
  M5_Fused_Hybrid       (LV phys RS-GNSS + AIC GY/BSZ): IGPE_tot = +0.0630 (cnt +0.0532, spc +0.0099; 7/8 positive)

====================================================================================================
PART III: UNCACHED CELL-SIZE STABILITY & DISCRETIZATION AUDIT (STRICT TRAINING-ONLY GRIDS)
====================================================================================================
[III.A Long Valley Caldera (100% Uncached Refits, Exact Gamma-erf Cell Integral): Legacy h=max(d0,0.55*cw) vs Physical h=d0]
 Grid |   cw |    d0 | Leg0.55 ACT(M3/M5) |     Phys d0 FULL M3(p) / M5(p) |      Phys d0 ACT M3(p) / M5(p) |  ACT IGPA(M3/M5)
------------------------------------------------------------------------------------------------------------------------------
12x12 | 4.15 | 0.113 | -0.0447 / -0.0633  | +0.0133(0.014) / +0.0202(0.020) | +0.0082(0.237) / +0.0076(0.383) | +0.0153/+0.0153
14x14 | 3.55 | 0.109 | -0.0390 / -0.0528  | +0.0119(0.027) / +0.0168(0.038) | +0.0077(0.314) / +0.0068(0.459) | +0.0154/+0.0155
18x18 | 2.76 | 0.105 | -0.0306 / -0.0431  | +0.0136(0.040) / +0.0174(0.069) | +0.0067(0.460) / +0.0050(0.644) | +0.0149/+0.0139
24x24 | 2.07 | 0.101 | -0.0160 / -0.0239  | +0.0151(0.028) / +0.0183(0.048) | +0.0092(0.356) / +0.0081(0.473) | +0.0150/+0.0148
36x36 | 1.38 | 0.100 | +0.0002 / -0.0044  | +0.0137(0.054) / +0.0167(0.081) | +0.0072(0.467) / +0.0050(0.662) | +0.0121/+0.0096
  [Spatial Discretization Cross-Check at Long Valley 24x24 (Exact Gamma-erf vs 15x15 Quadrature vs Cell-Center sub=1)]:
    Exact Gamma-erf (M1 OOS lls=-10292.1): FULL spc M3=+0.0151(p=0.0278), M5=+0.0183(p=0.0480) | ACT spc M3=+0.0092(p=0.3560,IGPA=+0.0150), M5=+0.0081(p=0.4728,IGPA=+0.0148)
    15x15 Midpoint  (M1 OOS lls=-10294.7): FULL spc M3=+0.0151(p=0.0279), M5=+0.0183(p=0.0485) | ACT spc M3=+0.0092(p=0.3534,IGPA=+0.0148), M5=+0.0082(p=0.4702,IGPA=+0.0145)
    Cell-Center 1x1 (M1 OOS lls=-10390.8): FULL spc M3=+0.0185(p=0.0060), M5=+0.0241(p=0.0082) | ACT spc M3=+0.0134(p=0.1574,IGPA=+0.0216), M5=+0.0139(p=0.1974,IGPA=+0.0235)

[III.B Cross-Swarm Cell-Size Stability across All 8 Evaluations (100% Uncached Refits; 0.6x Coarse, 1.0x Base, 1.5x Fine; Exact Gamma-erf, h=d0)]
Evaluation         |     0.6x cw/M3_tot/M3_spc |     1.0x cw/M3_tot/M3_spc |     1.5x cw/M3_tot/M3_spc |    M5_spc (0.6/1.0/1.5x)
--------------------------------------------------------------------------------------------------------------------------------
LongValley_14_25   | 3.55km +0.0865 +0.0119   | 2.07km +0.0976 +0.0151   | 1.38km +0.0971 +0.0137   |  +0.0168/+0.0183/+0.0167
Geysers_19_24      | 1.36km +0.0119 +0.0123   | 0.82km +0.0072 +0.0069   | 0.54km +0.0046 +0.0044   |  +0.0130/+0.0076/+0.0056
SanRamon_2015      | 1.59km +0.0149 -0.0022   | 0.95km +0.0154 -0.0018   | 0.64km +0.0152 -0.0020   |       (gated / cat-only)
SanRamon_25_26     | 1.52km +0.0148 +0.0024   | 0.91km +0.0145 +0.0021   | 0.61km +0.0145 +0.0021   |       (gated / cat-only)
Cahuilla_17_19     | 1.11km +0.0226 -0.0008   | 0.67km +0.0229 -0.0008   | 0.44km +0.0230 -0.0008   |       (gated / cat-only)
br_12              | 3.38km +0.0241 +0.0042   | 2.00km +0.0171 +0.0023   | 1.33km +0.0153 +0.0008   |       (gated / cat-only)
bb_16              | 3.38km +0.0130 -0.0004   | 2.00km +0.0112 -0.0004   | 1.33km +0.0109 -0.0008   |       (gated / cat-only)
wm_20              | 3.38km +0.0015 -0.0003   | 2.00km -0.0001 -0.0010   | 1.33km -0.0000 -0.0008   |       (gated / cat-only)
  POOLED [0.6x Coarse]: M2a=-0.1979, M2b=+0.0279, M3=+0.0468(spc=+0.0081), M5_StrictAIC=+0.0480(spc=+0.0082), M5_Hybrid=+0.0617(spc=+0.0104)
  POOLED [1.0x Base  ]: M2a=-0.2002, M2b=+0.0276, M3=+0.0503(spc=+0.0083), M5_StrictAIC=+0.0516(spc=+0.0084), M5_Hybrid=+0.0630(spc=+0.0099)
  POOLED [1.5x Fine  ]: M2a=-0.2049, M2b=+0.0242, M3=+0.0495(spc=+0.0071), M5_StrictAIC=+0.0509(spc=+0.0073), M5_Hybrid=+0.0621(spc=+0.0087)

ALL VERIFICATION CHECKS PASSED (elapsed 23.1s).
```

## Sources

Every source below was directly opened/verified during this study and is cited in this document:

1. **Llenos, A. L., & Michael, A. J. (2019).** *Ensembles of ETAS Models Provide Optimal Operational Earthquake Forecasting During Swarms: Insights from the 2015 San Ramon, California Swarm.* Bulletin of the Seismological Society of America, 109(6), 2145–2158. <https://doi.org/10.1785/0120190020> (Crossref metadata/abstract opened).
2. **Bayona, J. A., Serafini, F., Silva, F., Iturrieta, P., Savran, W. H., Herrmann, M., Marzocchi, W., Maechling, P. J., & Werner, M. J. (2026).** *Select earthquake forecasting models demonstrate consistency with prospective decadal observations in California.* Nature Communications. <https://www.nature.com/articles/s41467-026-76243-7> (full text opened).
3. **Li, L., Zeng, X., McBrearty, I. W., Cui, X., Tan, X., Mao, S., Beroza, G. C., Tan, J., Liu, J., Segall, P., & Ellsworth, W. L. (2026).** *Permeability heterogeneity controls fluid migration and microseismicity evolution in The Geysers geothermal field, California.* Nature Communications, 17, 11720. <https://www.nature.com/articles/s41467-026-78210-8> (PMC13774426; full text opened via Nature Communications).
4. **Hainzl, S., Dahm, T., & Tramelli, A. (2026).** *A deformation-driven earthquake interaction model for seismicity at Campi Flegrei.* Communications Earth & Environment, 7, 244. <https://www.nature.com/articles/s43247-026-03296-3> (full text opened).
5. **Ross, Z. E., Cochran, E. S., Trugman, D. T., & Smith, J. D. (2020).** *3D fault architecture controls the dynamism of earthquake swarms.* Science, 368(6497), 1357–1361. <https://doi.org/10.1126/science.abb0779> (Crossref metadata opened).
6. **Fraser, D. C., & Potter, J. E. (1969).** *The optimum linear smoother as a combination of two optimum linear filters.* IEEE Transactions on Automatic Control, 14(4), 387–390. <https://doi.org/10.1109/TAC.1969.1099196> (Crossref metadata opened).
7. **Bañales, I., Nishikawa, T., Ito, Y., Kostoglodov, V., Kazachkina, E., & Santiago, J. (2025).** *Inhomogeneous spatio-temporal epidemic-type aftershock sequence model incorporating seismicity-triggering slow slip events.* Scientific Reports. <https://doi.org/10.1038/s41598-025-30205-z> (Crossref metadata opened).
8. **Open observational data endpoints directly queried (2026-12-30) and embedded verbatim (quantized delta-int32 + zlib + base64 with SHA-256 provenance prefixes) in `verify.py`:**
   - **USGS ComCat FDSNWS Event API** (`https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&orderby=time-asc&eventtype=earthquake&starttime=...&endtime=...&minlatitude=...&maxlatitude=...&minlongitude=...&maxlongitude=...&minmagnitude=...`), 10 embedded catalogs (exact observed coordinate/time/magnitude spans):
     - `lv_07_25` ($n=3{,}616$, `minmagnitude=1.7`, `2007-01-01`–`2025-12-23`, lat `[37.4500, 37.8193]`, lon `[-119.1178, -118.6002]`)
     - `gy_15_24` ($n=1{,}947$, `minmagnitude=2.0`, `2015-01-13`–`2024-12-27`, lat `[38.7095, 38.9167]`, lon `[-122.9145, -122.6513]`)
     - `sr_05_14` ($n=280$, `minmagnitude=1.5`, `2005-02-10`–`2014-12-18`, lat `[37.7000, 37.8500]`, lon `[-122.0480, -121.8580]`)
     - `sr_15` ($n=258$, `minmagnitude=1.5`, `2015-04-02`–`2015-12-19`, lat `[37.7257, 37.8473]`, lon `[-121.9993, -121.9362]`)
     - `sr_25_26` ($n=456$, `minmagnitude=1.5`, `2025-01-31`–`2026-12-28`, lat `[37.7013, 37.8428]`, lon `[-122.0493, -121.8652]`)
     - `ca_15_20` ($n=500$, `minmagnitude=1.7`, `2015-04-08`–`2020-05-12`, lat `[33.4533, 33.5800]`, lon `[-116.8785, -116.7028]`)
     - `bsz_05_11` ($n=575$, `minmagnitude=2.0`, `2005-01-06`–`2011-12-23`, lat `[32.8665, 33.2415]`, lon `[-115.7468, -115.4987]`)
     - `br_12` ($n=374$, `minmagnitude=2.0`, `2012-01-08`–`2012-12-02`, lat `[32.8795, 33.2388]`, lon `[-115.7388, -115.4675]`)
     - `bb_16` ($n=158$, `minmagnitude=2.0`, `2016-07-29`–`2016-11-15`, lat `[33.1335, 33.3242]`, lon `[-115.7940, -115.5535]`)
     - `wm_20` ($n=493$, `minmagnitude=2.0`, `2020-06-02`–`2020-12-31`, lat `[32.9672, 33.2488]`, lon `[-115.7328, -115.5488]`)
   - **Nevada Geodetic Laboratory IGS20 daily GNSS `.tenv3` station time series:**
     - <https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/RDOM.IGS20.tenv3> (`2006-11-05`–`2026-01-04`, $n=6{,}589$)
     - <https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/MWTP.IGS20.tenv3> (`2006-11-05`–`2026-01-04`, $n=6{,}747$)
     - <https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/P506.IGS20.tenv3> (`2005-04-01`–`2021-11-26`, $n=5{,}738$)
   - **USGS National Water Information System (NWIS) Daily Streamflow Site `11463000` (Russian River near Cloverdale, CA):**
     - <https://waterservices.usgs.gov/nwis/dv/?format=json&sites=11463000&parameterCd=00060&startDT=2014-01-01&endDT=2025-01-01> (`2014-01-01`–`2025-01-01`, $n=4{,}019$)

## Comparison with known results

- **Prior Physics Commons submissions:** Issue **#14978** (*"[PC-5114] Solution: Theorems on externally driven ETAS swarm forecasting plus pseudo-prospective test on 8 California swarms"*, submitted 2026-12-30) is the sole prior submission on `PC-5114` / `PC-005114`, and this document is its direct revision addressing all three review items (`pc-intake:revision-1`) plus all 12 independent audit findings (documented in `CHANGES.md`): training-only grids/centers and exact Gamma-`erf` cell integration across 100% uncached Part III refits; exact Theorem 2.2 fixed-lag smoothing and Theorem 3 single-kernel restriction; transparent separation of physics-motivated Long Valley RS-GNSS (`Delta-AIC = -1.44`, NOT AIC-gated) from AIC-gated Geysers (`lag = 2.0 d`, zero PST/UTC overlap) and BSZ (`P506`, gated out); zero backward `yg[0]` leak in latency sweeps (with `0 d` explicitly marked non-causal upper bound and both fixed-par and per-lag refits reported); exact 400-day ETAS compensator consistency; honest disclosure of active-swarm spatial p-values, `M3a > M3` on Systems 7–8, Cahuilla's 23-event training sample, and all shared/region-specific hyperparameters.
- **Versus Llenos & Michael (2019, BSSA `10.1785/0120190020`):** Llenos & Michael demonstrated that catalog lookback-window ETAS ensembles beat fixed-background ETAS on 3-day **temporal-only** forecasts of the 2015 San Ramon swarm. We prove mathematically (Theorem 2.1) why unshrunk boxcar lookback windows are dominated by the deconvolved-ETAS Wiener–Kalman filter (and can lose even on counts when $\gamma_{\mathrm{cat}}$ is low or bursts terminate abruptly), prove (Theorem 4) that naively combining temporal lookback boosts with a static spatial map triggers the **Spatial Dilution Paradox**, and confirm both mechanisms empirically across 8 zero-leakage California evaluations: `M2a_LMEns_StatSpc` loses on 8/8 evaluations (pooled $-0.2002$: 4/8 pure spatial dilution overturning positive count gains, 4/8 combined negative count and spatial dilution). Two-component physical-scale conduit localization rescues `M2` spatially on all 8/8 evaluations ($+0.2278$ pooled rescue, lifting `M2b` pooled total to $+0.0276$), while `M3_Kalman_2CompCond` achieves $+0.0503$ pooled (7/8 positive, with 2020 Westmorland statistically tied at $-0.0001$, beating static-space `M3a` on 6/8 while `M3a` outperforms `M3` on 2016 Bombay Beach and 2020 Westmorland).
- **Versus Hainzl, Dahm & Tramelli (2026, Comm. Earth Env. `s43247-026-03296-3`):** Hainzl et al. tested a 0D-temporal hybrid RS+ETAS model at Campi Flegrei on 7-day and 30-day CI coverage without spatial forecasts or out-of-sample IGPE tests against catalog-adaptive ETAS, noting comparable AIC/IGPE vs constant-$\mu$ ETAS since 2005. Our Theorem 1.2 explains why continuous-time separation is compressed by $(1-n)^2$ (with adiabatic mean-field lower bound $\le \ln(1/n)$), Theorem 1.3 proves that next-day ($\Delta=1\text{ d}$) operational horizons amplify exogenous leverage by $\overline{M}_{1\mathrm{d}}^2$ ($2.31\times$ intermittency-adjusted vs $2.18\times$ MC), and our zero-leakage System 1 benchmark extends deformation-driven RS+ETAS into **California (Long Valley Caldera)** in **full space-time on a 1-day horizon**. Even though the 3-parameter RS-GNSS fit has $\mathrm{LRT}=+2.56, \Delta\mathrm{AIC}=-1.44 < 0$ on 2007–2013 training (so a strict uniform AIC gate would reject it), out-of-sample over 2014–2025 it delivers statistically significant gains over *both* stationary ETAS (`M5` $+0.1229$, $p_{\mathrm{HAC}}=0.0001$, space $+0.0183$ [$p_{\mathrm{spc}}=0.0480$]; active swarms $+0.1761$, $p_{\mathrm{HAC}}=0.0012$, space $+0.0081$ [$p_{\mathrm{spc}}=0.4728$, positive but not individually significant]) and catalog-only adaptive ETAS (`M5` vs `M3`: $+0.0253$, $p_{\mathrm{HAC}}<10^{-4}$; active swarms $+0.0188$, $p_{\mathrm{HAC}}=0.0026$).
- **Versus Li et al. (2026, Nat. Comm. `s41467-026-78210-8` / `PMC13774426`):** Li et al. linked seasonal fluid injection to persistent microseismic clusters and slight temporal lags at The Geysers retrospectively without forecasting tests. Our zero-leakage System 2 benchmark shows that an independent publicly telemetered hydrological recharge proxy (`USGS NWIS 11463000`, strictly causal 2-day lag with zero PST/UTC timezone overlap, AIC-gated $\Delta\mathrm{AIC}=+0.34$) significantly improves next-day forecasts at The Geysers over both stationary ETAS (`M4a` $+0.0092$, $p_{\mathrm{HAC}}=0.0005$) and catalog lookback ensembles ($+0.0394$, $p_{\mathrm{HAC}}=0.0004$), while fused `M5` reaches $+0.0134$ ($p_{\mathrm{HAC}}=0.1838$, cell-size-stable positive space $+0.0076$, $p_{\mathrm{spc}}=0.1180$), validating Theorem 2's low-effective-branching ($n_{400}=0.296$, ~75% exogenous background), low-$\gamma_{\mathrm{cat}}$ regime.
- **Versus Bayona et al. (2026, Nat. Comm. `s41467-026-76243-7`) and Bañales et al. (2025, Sci. Rep. `10.1038/s41598-025-30205-z`):** Bayona et al. found that over July–October 2012 (the 2012 Brawley seismic swarm), time-invariant `HKJ-ADAPTIVE-M2` remained statistically as informative as most next-day catalog-only models, calling for specific swarm components, while Bañales et al. fit GNSS-informed ETAS retrospectively on subduction SSE windows. Our System 6–8 BSZ transfer (trained strictly on 2005–2011 on an exact pre-specified regional box) explains why daily GNSS fails on rapid days-long BSZ swarms (`P506` monotonic nested LRT $\hat\beta=0$, $\Delta\mathrm{AIC}=-2.00$, AIC-gated out, confirming Theorem 2's SNR/latency boundary), and yields positive next-day gains on 2012 Brawley (`M3` $+0.0171$, cell-size-stable positive space $+0.0023$) and 2016 Bombay Beach (`M3` $+0.0112$, though static-space `M3a` reaches $+0.0253$) with a statistical tie on 2020 Westmorland (`M3` $-0.0001$, $p=0.98$; `M3a` $+0.0023$).
