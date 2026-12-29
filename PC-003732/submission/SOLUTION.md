# Model Dependence of Quark-Interaction Constraints under Hadron–Quark Continuity (PC-003732)

## Result

We present a joint three-coupling $(g_V/G,\, H/G,\, K'/K)$ Bayesian inference and analytical sensitivity analysis for cold, charge-neutral, $\beta$-equilibrated neutron-star matter in the three-flavor Hatsuda–Kunihiro (HK) Nambu–Jona-Lasinio (NJL) quark model matched onto a $\beta$-equilibrated nuclear meta-model family across four distinct hadron–quark continuity prescriptions, uniformly evaluated on the **true three-phase thermodynamic quark ground state** $P_Q(\mu_B) = \max\{0,\, P_{\rm NQ}(\mu_B),\, P_{\rm 2SC}(\mu_B),\, P_{\rm CFL}(\mu_B)\}$:

- **`P1`**: Fixed-window QHC21 $C^2$ fifth-order polynomial $P(\mu_B)$ (`Poly5`) on $(n_L, n_U) = (1.5, 3.5)\,n_0$ matched to the true thermodynamic quark ground state at $n_U$ (2SC, CFL, or unpaired NQ) and following any subsequent first-order phase transition (notably 2SC$\to$CFL) above $n_U$ (supplemented by diagnostic **`P1_CFL`**, which forces CFL at $n_U = 3.5\,n_0$, to isolate the phase-matching mechanism);
- **`P2`**: Variable-window `Poly5` on $n_L \in [1.3, 2.0]\,n_0$, $n_U \in [3.5, 5.5]\,n_0$ matched to the true quark ground state at $n_U$ and following any phase transition above $n_U$;
- **`P3`**: Boundary-free Masuda energy-density crossover $\varepsilon_I(n_B) = [1-w(n_B)]\varepsilon_H + w(n_B)\varepsilon_Q$ with asymmetric exponential weight $w(n_B)=\exp[-(\bar{n}/n_B)^\Gamma]$ ($\bar{n}\in[2.0,6.5]\,n_0$, $\Gamma\in[2.0,8.0]$);
- **`P4`**: Smooth hyperbolic-tangent pressure switching $P_I(\varepsilon) = P_H(\varepsilon)f_-(\varepsilon) + P_Q(\varepsilon)f_+(\varepsilon)$ ($\bar{\varepsilon}\in[350,900]\text{ MeV/fm}^3$, $\Gamma_\varepsilon\in[50,350]\text{ MeV/fm}^3$), extending Grundler & Li (`2602.06696`) from a phenomenological trace-anomaly quark meta-model to the microscopic HK-NJL model.

Using direct two-zone RK4 Tolman–Oppenheimer–Volkoff (TOV) and Hinderer tidal-deformability integration—incorporating the Damour–Nagar / Postnikov–Prakash–Lattimer tidal jump across first-order quark phase transitions and without EOS surrogates or an extra ad hoc bag constant ($B=0$)—against PSR J0348+0432, the four 2024–2025 NICER bivariate $(M,R)$ measurements (PSR J0740+6620, J0030+0451, J0437$-$4715, J0614$-$3329), and GW170817 ($\tilde{\Lambda}$), together with explicit dataset (`Filter`, `NICER2`, `+pQCD`) and nuclear-EOS ($L, K_{\rm sym}, J_0$) sensitivity checks, we establish five quantitative findings:

### 1. Non-Absorbability and Local Sensitivity Jacobians of $K'$ in Both CFL and 2SC Phases
Contrary to the qualitative assumption in Baym et al. (`1903.08963`) that $K'$ can be absorbed into constant shifts of $(g_V, H)$ as far as the EOS is concerned, local $(\mu_B, P)$-preserving inversion yields **strongly phase- and density-dependent** sensitivity Jacobians:

| Phase & density $n_B$ | Reference $(g_V/G, H/G, K'/K)$ | $\left(\frac{\partial (g_V/G)}{\partial (K'/K)}\right)_{\mu_B, P}$ | $\left(\frac{\partial (H/G)}{\partial (K'/K)}\right)_{\mu_B, P}$ | Residual $\delta c_s^2$ | Residual $\delta M_s$ (MeV) | Residual $\delta(\Delta_{ud}-\Delta_{ds})$ (MeV) |
|---|---|---:|---:|---:|---:|---:|
| CFL, $3.8\,n_0$ | $(1.10, 1.55, 0.60)$ | $-0.0731$ | $-0.0593$ | $-0.0269$ | $+15.7$ | $+7.7$ |
| CFL, $5.0\,n_0$ | $(1.10, 1.55, 0.60)$ | $-0.0418$ | $-0.0476$ | $-0.0219$ | $+16.0$ | $+8.1$ |
| CFL, $7.0\,n_0$ | $(1.10, 1.55, 0.60)$ | $-0.0187$ | $-0.0346$ | $-0.0155$ | $+15.1$ | $+6.8$ |
| 2SC, $3.0\,n_0$ | $(0.65, 1.28, 1.00)$ | $+0.0015$ | $-0.0900$ | $-0.0003$ | $+11.0$ | — |
| 2SC, $3.5\,n_0$ | $(0.65, 1.28, 1.00)$ | $-0.0005$ | $-0.0910$ | $+0.0086$ | $+12.2$ | — |
| 2SC, $4.0\,n_0$ | $(0.65, 1.28, 1.00)$ | $-0.0088$ | $-0.0953$ | $+0.0383$ | $+14.9$ | — |

In the CFL phase, $|\sigma_s(n_B)|$ decays with density so the $g_V$ slope shrinks by $3.9\times$ and the $H$ slope by $1.7\times$ across $[3.8, 7.0]\,n_0$. Globally fitting $(1.10G, 1.50G, K')$ over $[4, 8]\,n_0$ by optimal $K'=0$ couplings yields the downward compensation shifts
$$
(\Delta g_V/G,\, \Delta H/G) \approx (-0.0256,\, -0.0508)\quad (K'=K), \qquad (-0.0509,\, -0.1048)\quad (K'=2K),
$$
with an irreducible density-tilted pressure residual ($-2.81\%$ at $4n_0$ to $+1.68\%$ at $8n_0$ for $K'=K$; $-5.24\%$ to $+3.31\%$ for $K'=2K$), a sound-speed shift $\max|\Delta c_s^2| = 0.0209$ ($K'=K$) and $0.0424$ ($K'=2K$), and non-absorbable microscopic shifts at $5n_0$: $\Delta M_s = +15.7\text{ MeV}$ ($+32.4\text{ MeV}$ at $2K$) and $\Delta(\Delta_{ud}-\Delta_{ds}) = +8.1\text{ MeV}$ ($+15.6\text{ MeV}$ at $2K$).

Crucially, in the **2SC** phase at $3.5\,n_0$, the strange quark remains heavy ($M_s \approx 479.9\text{ MeV}$), so $|\sigma_s|$ is nearly twice its CFL magnitude and the effective $ud$-diquark coupling $H_{\rm eff}^{\rm 2SC} = H - \frac{K'}{4}\sigma_s$ yields $\partial(H/G)/\partial(K'/K)|_{\mu_B, P} = -0.0910$—nearly double the $5\,n_0$ CFL slope. Simultaneously, because $|\sigma_s^{\rm 2SC}| > |\sigma_s^{\rm CFL}|$, $K' > 0$ stabilizes 2SC relative to CFL via $-\frac{K'}{2}\sigma_s|d_3|^2$ and pushes the first-order 2SC$\to$CFL transition density monotonically upward: at $(g_V, H) = (1.1G, 1.52G)$, the density jump shifts from $2.78 \to 3.34\,n_0$ ($K'=0$) to $2.95 \to 3.53\,n_0$ ($0.5K$), $3.12 \to 3.74\,n_0$ ($1.0K$), $3.30 \to 3.95\,n_0$ ($1.5K$), and $3.49 \to 4.18\,n_0$ ($2.0K$).

### 2. Joint Credible Regions, Phase Composition, and Factorized Evidences ($\ln\mathcal{Z}_{\rm data}$ vs. $f_{\rm acc}$)
Because each continuity prescription filters a different fraction $f_{\rm acc} = N_{\rm acc}/N_{\rm prior}$ of the uniform raw prior box $\pi_{\rm box}(\theta)$ via mechanical stability, causality, and construction conditions, the unconditional prior-box evidence factorizes identically as
$$
\mathcal{Z}_{\rm raw} \equiv \int \mathcal{L}_{\rm data}(\theta)\,\mathbb{I}_{\rm acc}(\theta)\,\pi_{\rm box}(\theta)\,d\theta = f_{\rm acc}\,\mathcal{Z}_{\rm data},
\qquad
\mathcal{Z}_{\rm data} \equiv \int \mathcal{L}_{\rm data}(\theta)\,\pi_{\rm acc}(\theta)\,d\theta = \langle \mathcal{L}_{\rm data} \rangle_{\rm acc},
$$
where $\pi_{\rm acc}(\theta) = \mathbb{I}_{\rm acc}(\theta)\pi_{\rm box}(\theta)/f_{\rm acc}$ is the normalized prior over physically admissible (causal, mechanically stable) EOSs. Below we report **both** the astronomical data evidence $\ln\mathcal{Z}_{\rm data}$ and the construction-filter acceptance fraction $f_{\rm acc}$ (along with $\ln\mathcal{Z}_{\rm raw} = \ln f_{\rm acc} + \ln\mathcal{Z}_{\rm data}$) for all 12 ground-state models and the 3 `P1_CFL` diagnostic runs under the baseline `J0348 + 4 NICER + GW170817` likelihood:

| Model | $f_{\rm acc}$ | $\ln\mathcal{Z}_{\rm data}$ (acc. prior) | $\ln\mathcal{Z}_{\rm raw}$ (raw box) | $g_V/G$ med [68%] | $H/G$ med [68%] | $K'/K$ med [68%] | $r(g_V,H)$ | $r(H,K')$ | $@n_U$ 2SC/CFL | $\bar{\Delta}_{\rm CFL}(5n_0)$ (MeV) | pQCD |
|---|---:|---:|---:|---|---|---|---:|---:|---|---:|---:|
| `P1_Kp0` | $4.4\%$ | $-14.252\pm 0.079$ | $-17.385$ | $1.098\,[0.940,1.303]$ | $1.542\,[1.510,1.574]$ | $0$ (fixed) | $+0.84$ | — | $1.6\% / 98.4\%$ | $221.4$ (100% CFL) | $0.26$ |
| `P1_Kp1` | $5.1\%$ | $-14.566\pm 0.063$ | $-17.541$ | $0.632\,[0.517,0.805]$ | $1.282\,[1.228,1.327]$ | $1$ (fixed) | $+0.87$ | — | $99.3\% / 0.7\%$ | $173.1$ (60% CFL) | $0.99$ |
| `P1_KpFree` | $5.0\%$ | $-14.413\pm 0.069$ | $-17.402$ | $0.664\,[0.473,1.098]$ | $1.261\,[1.170,1.531]$ | $1.27\,[0.31,1.76]$ | $+0.94$ | $-0.86$ | $79.0\% / 21.0\%$ | $186.9$ (43% CFL) | $0.84$ |
| `P2_Kp0` | $6.3\%$ | $-13.776\pm 0.066$ | $-16.547$ | $1.025\,[0.873,1.254]$ | $1.536\,[1.482,1.590]$ | $0$ (fixed) | $+0.80$ | — | $0.0\% / 100.0\%$ | $219.9$ (100% CFL) | $0.38$ |
| `P2_Kp1` | $7.0\%$ | $-13.878\pm 0.066$ | $-16.540$ | $0.987\,[0.760,1.204]$ | $1.485\,[1.375,1.553]$ | $1$ (fixed) | $+0.89$ | — | $10.4\% / 89.6\%$ | $216.9$ (92% CFL) | $0.50$ |
| `P2_KpFree` | $6.8\%$ | $-13.874\pm 0.044$ | $-16.560$ | $0.951\,[0.610,1.202]$ | $1.480\,[1.208,1.542]$ | $0.86\,[0.29,1.67]$ | $+0.90$ | $-0.62$ | $22.5\% / 77.5\%$ | $215.8$ (78% CFL) | $0.59$ |
| `P3_Kp0` | $21.1\%$ | $-13.660\pm 0.070$ | $-15.217$ | $0.900\,[0.536,1.311]$ | $1.487\,[1.134,1.687]$ | $0$ (fixed) | $+0.62$ | — | — | $219.8$ (81% CFL) | $0.55$ |
| `P3_Kp1` | $20.7\%$ | $-13.519\pm 0.073$ | $-15.095$ | $0.903\,[0.518,1.294]$ | $1.425\,[1.098,1.621]$ | $1$ (fixed) | $+0.59$ | — | — | $216.1$ (74% CFL) | $0.59$ |
| `P3_KpFree` | $21.1\%$ | $-13.479\pm 0.069$ | $-15.035$ | $0.914\,[0.504,1.300]$ | $1.439\,[1.083,1.645]$ | $0.97\,[0.41,1.70]$ | $+0.63$ | $-0.07$ | — | $224.4$ (73% CFL) | $0.53$ |
| `P4_Kp0` | $38.6\%$ | $-13.593\pm 0.061$ | $-14.545$ | $1.161\,[0.615,1.565]$ | $1.186\,[0.785,1.623]$ | $0$ (fixed) | $-0.47$ | — | — | $221.6$ (50% CFL) | $0.52$ |
| `P4_Kp1` | $35.3\%$ | $-13.542\pm 0.060$ | $-14.584$ | $1.110\,[0.566,1.573]$ | $1.052\,[0.743,1.575]$ | $1$ (fixed) | $-0.34$ | — | — | $229.7$ (41% CFL) | $0.55$ |
| `P4_KpFree` | $36.0\%$ | $-13.551\pm 0.043$ | $-14.573$ | $1.088\,[0.520,1.552]$ | $1.099\,[0.758,1.565]$ | $0.94\,[0.31,1.66]$ | $-0.41$ | $-0.11$ | — | $225.5$ (42% CFL) | $0.57$ |
| *`P1_CFL_Kp0`* | *$1.6\%$* | *$-13.183\pm 0.101$* | *$-17.338$* | *$1.096\,[0.972,1.325]$* | *$1.544\,[1.515,1.575]$* | *$0$ (diag.)* | *$+0.90$* | — | *$0\% / 100\%$* | *$221.9$ (100% CFL)* | *$0.23$* |
| *`P1_CFL_Kp1`* | *$0.03\%$* | *$-15.011\pm 0.327$* | *$-23.183$* | *$1.577\,[1.481,1.618]$* | *$1.563\,[1.559,1.574]$* | *$1$ (diag.)* | *$+0.79$* | — | *$0\% / 100\%$* | *$233.1$ (100% CFL)* | *$0.00$* |
| *`P1_CFL_KpFree`* | *$0.29\%$* | *$-13.445\pm 0.154$* | *$-19.289$* | *$1.194\,[1.040,1.354]$* | *$1.540\,[1.516,1.568]$* | *$0.17\,[0.07,0.48]$* | *$+0.83$* | *$+0.24$* | *$0\% / 100\%$* | *$222.6$ (100% CFL)* | *$0.24$* |

*(In the $\bar{\Delta}_{\rm CFL}(5n_0)$ column, the median is evaluated strictly over posterior draws that are in the CFL phase at $5n_0$, with the CFL posterior fraction at $5n_0$ in parentheses; the remaining draws at $5n_0$ are in 2SC or unpaired NQ with $\Delta_{ds}=\Delta_{su}=0$. Full 90% intervals, $\bar{\Delta}_{\rm CFL}(7n_0)$, flavor splitting $\Delta_{ud}-\Delta_{ds}(5n_0)$, and $M_s(5n_0)$ are given in Verification below.)*

### 3. Phase-Regime Switch in Fixed-Window (`P1`) and Variable-Window (`P2`) Continuity under $K'>0$
Matching `Poly5` to the **true quark ground state** at $n_U$ overturns the CFL-only artifact (`P1_CFL`) and reveals a genuine, large-amplitude phase-regime switch driven by $K'$:

- **No evidence collapse in `P1`**: On the true quark ground state, turning on $K'=K$ incurs essentially no Bayes-factor penalty in fixed-window QHC21 (`P1`): $\Delta\ln\mathcal{Z}_{\rm raw}(K'=K \text{ vs } 0) = -0.156 \pm 0.108$ and $\Delta\ln\mathcal{Z}_{\rm data}(K'=K \text{ vs } 0) = -0.314 \pm 0.101$ (and for $K'$ free vs. $K'=0$: $\Delta\ln\mathcal{Z}_{\rm raw} = -0.017$, $\Delta\ln\mathcal{Z}_{\rm data} = -0.161$). By contrast, artificially forbidding 2SC matching (`P1_CFL`) produces $\Delta\ln\mathcal{Z}_{\rm raw} = -5.845$ and pushes survivors to $(g_V/G, H/G) = (1.577, 1.563)$ with $0\%$ pQCD compatibility.
- **Physical mechanism of the CFL$\to$2SC switch in `P1`**:
  - At $K'=0$, the causal 2SC-at-$3.5n_0$ subpopulation ($2.82\%$ of raw draws, prior median $M_{\max}=1.84\,M_\odot$, only $25.6\%$ reaching $M_{\max}\ge 2.0\,M_\odot$, $\ln\langle\mathcal{L}\rangle_{\rm sub}=-17.933$) is far softer than the CFL-at-$3.5n_0$ corridor ($1.54\%$ of draws, $100\%$ reaching $\ge 2.0\,M_\odot$, $\ln\langle\mathcal{L}\rangle_{\rm sub}=-13.227$), so the `P1_Kp0` posterior is **$98.4\%$ CFL-matched** with $(g_V/G, H/G) = (1.098, 1.542)$.
  - At $K'=K$, two anomaly effects act in tandem: (i) the 2SC$\to$CFL coexistence density gap shifts across $n_U = 3.5\,n_0$ over nearly the entire high-$H$ QHC21 corridor (collapsing the CFL-at-$3.5n_0$ acceptance fraction from $1.54\%$ to $0.04\%$), while (ii) the large strange condensate in 2SC ($M_s \approx 480\text{ MeV}$) enhances $H_{\rm eff}^{\rm 2SC} = H - \frac{K'}{4}\sigma_s$, expanding causal 2SC-at-$3.5n_0$ acceptance to $5.07\%$, lifting its prior median $M_{\max}$ to $2.08\,M_\odot$ ($61.1\%$ reaching $\ge 2.0\,M_\odot$), and increasing $\ln\langle\mathcal{L}\rangle_{\rm sub}$ by $+3.37$ log units to $-14.565$.
  - Consequently, **`P1_Kp1` switches to $99.3\%$ 2SC-matched at $n_U = 3.5\,n_0$**, followed by a stable first-order 2SC$\to$CFL phase transition inside $98.9\%$ of maximum-mass neutron stars (median density jump $3.90 \to 4.93\,n_0$, with zero Gerlach–Seidov instability). This shifts the inferred couplings dramatically downward by **$\Delta g_V/G = -0.466$ ($1.098 \to 0.632$)** and **$\Delta H/G = -0.260$ ($1.542 \to 1.282$)**, lowers the high-density CFL gap from $221.4 \to 173.1\text{ MeV}$ at $5n_0$ ($237.0 \to 181.3\text{ MeV}$ at $7n_0$), and raises Komoltsev–Kurkela pQCD compatibility from **$0.26 \to 0.99$** (making `P1_Kp1` favored over `P1_Kp0` by $\Delta\ln\mathcal{Z}_{{\rm data},+{\rm pQCD}} = +1.042$ once pQCD is included).
  - With $K' \in [0, 2K]$ free (`P1_KpFree`), the posterior spans both regimes ($79.0\%$ 2SC, $21.0\%$ CFL), shifting the median $K'/K$ to **$1.27\,[0.31, 1.76]$** (strongly anticorrelated with bare $H/G$, $r(H, K') = -0.86$), moving $(g_V/G, H/G)$ to $(0.664\,[0.473, 1.098],\, 1.261\,[1.170, 1.531])$, and expanding the 68% CI width of $H/G$ by **$5.6\times$** ($0.064 \to 0.361$).
- **2SC-matched tail in variable-window `P2`**: Allowing ground-state matching in `P2` also opens a significant 2SC-at-$n_U$ branch at $K'>0$ ($0.0\%$ at $K'=0$, rising to $10.4\%$ at $K'=K$ and **$22.5\%$ with $K'$ free**), inducing $r(H, K') = -0.62$, expanding the 68% CI width of $H/G$ by **$3.1\times$** ($0.108 \to 0.334$) toward lower couplings ($H/G$ 16th percentile drops $1.482 \to 1.208$; $g_V/G$ 16th percentile drops $0.873 \to 0.610$), and lifting pQCD compatibility from $0.38 \to 0.59$.

### 4. Astronomical Data Evidence vs. Construction-Filter Prior Volume (`P1`–`P4` Model Comparison)
Separating the accepted-prior astronomical data evidence $\ln\mathcal{Z}_{\rm data}$ from the construction-filter acceptance fraction $f_{\rm acc}$ resolves the model-comparison interpretation:

- **Astronomical data alone do not strongly favor smooth boundary-free crossovers over `Poly5`**: Normalized over the physically admissible prior $\pi_{\rm acc}$, the multi-messenger data evidences across `P2`, `P3`, and `P4` are statistically close:
  - At $K'=0$: $\Delta\ln\mathcal{Z}_{\rm data}(\text{P4 vs P2}) = +0.183 \pm 0.090$, $\Delta\ln\mathcal{Z}_{\rm data}(\text{P3 vs P2}) = +0.116 \pm 0.096$, $\Delta\ln\mathcal{Z}_{\rm data}(\text{P4 vs P1}) = +0.658 \pm 0.100$.
  - With $K'$ free: `P3` ($-13.479$) and `P4` ($-13.551$) reverse order within $1\sigma$, and $\Delta\ln\mathcal{Z}_{\rm data}(\text{P4 vs P2}) = +0.323 \pm 0.062$, $\Delta\ln\mathcal{Z}_{\rm data}(\text{P3 vs P2}) = +0.395 \pm 0.082$, $\Delta\ln\mathcal{Z}_{\rm data}(\text{P4 vs P1}) = +0.862 \pm 0.081$.
  - Even with `+pQCD` included at $K'$ free, $\Delta\ln\mathcal{Z}_{{\rm data},+{\rm pQCD}}(\text{P4 vs P2}) = +0.289$ and $(\text{P4 vs P1}) = +0.484$ (whereas at $K'=0$, `+pQCD` gives $+1.374$ for `P4` over `P1` solely because `P1_Kp0` is stuck in the stiff CFL corner).
  - Furthermore, under the diagnostic `P1_CFL_Kp0` filter (which removes the softer 2SC-at-$3.5n_0$ region from $\pi_{\rm acc}$), $\ln\mathcal{Z}_{\rm data}(\text{P1\_CFL\_Kp0}) = -13.183 \pm 0.101$ actually exceeds `P4_Kp0` ($-13.593$) by $+0.410$!
- **Raw-box evidence differences reflect construction filters and prior-box volume**: The large raw-box differences $\Delta\ln\mathcal{Z}_{\rm raw}(\text{P4 vs P2}) = +2.002$ ($K'=0$) and $+1.986$ ($K'$ free) are $84\text{--}91\%$ accounted for by $\Delta\ln f_{\rm acc} = +1.819$ ($K'=0$) and $+1.663$ ($K'$ free), reflecting that `Poly5`'s Quartic Density Decomposition filter accepts only $4.4\text{--}7.0\%$ of the uniform box $[0.05, 1.75]\times[0.60, 1.85]$, versus $21\%$ for `P3` and $35\text{--}39\%$ for `P4`. Restricting the prior box to the sub-region $g_V/G \in [0.40, 1.40], H/G \in [1.15, 1.65]$ raises `P2`'s $f_{\rm acc}$ from $6.3\% \to 20.2\%$ ($K'=0$) and immediately cuts $\Delta\ln\mathcal{Z}_{\rm raw}(\text{P4 vs P2})$ from $+2.002 \to +0.695$ (and $+1.986 \to +0.779$ with $K'$ free), while $\Delta\ln\mathcal{Z}_{\rm data}$ stays near zero ($+0.069$ and $+0.133$).

### 5. Joint Impact of Admitting $K'$ vs. Varying the Crossover Prescription (and Dataset/Nuclear Robustness)
- **Effect of admitting $K'$ across prescriptions**: Across all four prescriptions, admitting $K'=K$ shifts bare $H/G$ **downward**—dramatically in fixed-window `P1` ($\Delta H/G = -0.260$, $\Delta g_V/G = -0.466$ via the CFL$\to$2SC phase switch), moderately in `P2` ($\Delta H/G = -0.051$ median, $-0.107$ at the 16th percentile; $-0.274$ at the 16th percentile when $K'$ is free), and mildly in boundary-free `P3` ($\Delta H/G = -0.062$) and `P4` ($\Delta H/G = -0.134$). In `P2`–`P4`, current neutron-star data do not constrain $K'/K$ ($|\Delta\ln\mathcal{Z}_{\rm data}| \le 0.18$, medians $0.86\text{--}0.97$), whereas in `P1` the 2SC branch tilts $K'/K$ upward to $1.27\,[0.31, 1.76]$ without a statistically significant Bayes-factor preference ($|\Delta\ln\mathcal{Z}| \le 0.16$). In the CFL phase (`P2`–`P4`), $K'=K$ drives non-absorbable increases in flavor gap splitting $\Delta_{ud}-\Delta_{ds}(5n_0)$ by $+8.3$ to $+9.5\text{ MeV}$ ($+46\text{--}52\%$) and strange quark mass $M_s(5n_0)$ by $+15\text{ MeV}$.
- **Dominance of crossover prescription & $r(g_V, H)$ sign reversal**: Varying the crossover prescription still dominates the inferred $(g_V, H)$ credible region. At $K'=0$, the 68% CI width of $H/G$ expands **$13.1\times$** from `P1` ($0.064$) $\to$ `P2` ($0.108$) $\to$ `P3` ($0.553$) $\to$ `P4` ($0.838$), and the 68% CI width of $g_V/G$ expands **$2.6\times$** ($0.363 \to 0.381 \to 0.775 \to 0.950$). Even with $K'$ free (which broadens `P1` to $0.361$ and `P2` to $0.334$ via the 2SC branch), the $H/G$ width still spans $2.4\times$ to `P4` ($0.807$), and the posterior correlation $r(g_V, H)$ **reverses sign** from strongly positive in `Poly5` (`+0.84` to `+0.94` in `P1`; `+0.80` to `+0.90` in `P2`) and Masuda (`+0.59` to `+0.63` in `P3`) to **negative (`-0.47` to `-0.34`) in $\tanh$ $P(\varepsilon)$ (`P4`)**.
- **Dataset, nuclear-EOS, and `+pQCD` robustness**: Macroscopic observables and nuclear symmetry parameters are stable across all four prescriptions ($M_{\max}\approx 2.16\text{--}2.30\,M_\odot$, $R_{1.4}\approx 11.97\text{--}12.19\text{ km}$, $\Lambda_{1.4}\approx 376\text{--}425$, $L\approx 43.0\text{--}45.2\text{ MeV}$, $K_{\rm sym}\approx -114\text{ to }-137\text{ MeV}$). Stratifying soft ($L<48\text{ MeV}$) vs. stiff ($L>56\text{ MeV}$) nuclear EOSs shifts couplings by $|\Delta H/G|\le 0.082$, $|\Delta g_V/G|\le 0.132$. Adding `+pQCD` caps $g_V/G$ below $\sim 0.85$ (`P1` free), $\sim 1.03$ (`P2` free), $\sim 0.96$ (`P3` free), and $\sim 1.16$ (`P4` free), while preserving the downward $H/G$ shift under $K'>0$ across all four prescriptions (`P1`: $1.518\to 1.248$; `P2`: $1.491\to 1.417$; `P3`: $1.400\to 1.335$; `P4`: $1.343\to 1.135$).

## Claim

`improvement of the published record`

*Scope qualification*: This result quantitatively resolves the joint $(g_V, H, K')$ inference, three-phase ground-state matching, and crossover model-dependence problem for the standard vacuum-calibrated three-flavor HK-NJL model with constant dense-regime couplings $(g_V, H, K')$, a $\beta$-equilibrated nuclear meta-model family ($E_0, K_0, J_0, E_{\rm sym,0}, L, K_{\rm sym}, J_{\rm sym}$), four continuity prescriptions, and 2024–2025 pulsar/NICER/GW170817 (+pQCD) likelihoods. Alternative vacuum NJL parameterizations (RHK/LKW), density-dependent couplings, explicit hyperon/$\Delta$-isobar hadronic sectors, and spatially inhomogeneous or non-BCS pairing phases remain outside the present scope.

## Which open part

This work directly addresses the open questions posed and restated across all four listed problem sources:

1. **Baym et al. (`1707.04966`, Sec. VI & Sec. VIII)**: Fixed $K'=0$ in QHC18 while qualitatively noting that $K'>0$ stiffens quark matter and permits larger $g_V$ at fixed $H$, and explicitly posed as open an exhaustive determination of quark-interaction ranges consistent with hadron–quark continuity and astrophysical data, including the axial-anomaly-induced KMT chiral–diquark coupling $K'$.
2. **Kojo, Baym & Hatsuda (`2111.11919`, QHC21, Sec. IV & App. B)**: Fixed $K'=0$ and $(n_L, n_U)=(1.5, 3.5)\,n_0$ deterministically without Bayesian inference, sampling only four discrete $(n_L, n_U)$ corners in Appendix B. We convert QHC21 into a full multi-messenger Bayesian analysis on the true three-phase quark ground state, add $K'\in[0,2K]$, and uncover the $K'$-induced CFL$\to$2SC phase-regime switch at $n_U=3.5\,n_0$ (shifting $g_V/G$ from $1.10\to 0.63$, $H/G$ from $1.54\to 1.28$, and pQCD compatibility from $0.26\to 0.99$).
3. **Grundler & Li (`2602.06696`, Sec. IV)**: Conducted a multi-messenger Bayesian inference with the smooth $\tanh$ $P(\varepsilon)$ crossover and 2024–2025 NICER data using a phenomenological trace-anomaly quark meta-model, restating microscopic quark-coupling inference as open. We replace their phenomenological quark sector with the full three-flavor HK-NJL model (`P4`) on the same 2024–2025 NICER dataset and compare directly against `P1`–`P3`.
4. **Huang & Gao (`2609.22450`, App. A & App. C)**: Compared `Poly5` and boundary-free Masuda crossovers in HK-NJL against a 10D PCA-KDE EOS surrogate trained with pQCD, fixing $K'\equiv 0$. We extend the comparison to $K'\neq 0$, evaluate direct TOV+tidal multi-messenger likelihoods without surrogates, include `P4`, separate accepted-prior astronomical evidence ($\ln\mathcal{Z}_{\rm data}$) from construction-filter volume ($\ln f_{\rm acc}$), and quantify how true ground-state 2SC matching alters `Poly5` coupling bounds and pairing gaps.

## Derivation

### 1. Three-Flavor HK-NJL Model with Axial-Anomaly Coupling $K'$

Following Abuki et al. (`1003.0408`), Kojo et al. (`1412.1108`, Sec. II), and Baym et al. (`1707.04966`, Sec. IV), the three-flavor NJL Lagrangian with scalar/pseudoscalar ($G$), color-flavor antitriplet diquark ($H$), universal vector ($g_V$), and six-quark KMT axial-anomaly ($K, K'$) interactions is
$$
\mathcal{L}_{\rm NJL} = \bar{q}\!\left(\gamma^\mu p_\mu - \hat{m}_q + \hat{\mu}\gamma^0\right)\!q
+ 8G\,\mathrm{tr}(\phi^\dagger\phi)
+ 2H\,\mathrm{tr}(d_L^\dagger d_L + d_R^\dagger d_R)
- g_V(\bar{q}\gamma^\mu q)^2
- 8K(\det_f\phi + \mathrm{h.c.})
+ K'\!\left(\mathrm{tr}[(d_R^\dagger d_L)\phi] + \mathrm{h.c.}\right),
$$
where $\phi_{ij} = (\bar{q}_R)^j_a (q_L)^i_a$ and $(d_{L,R})_{ia} = \epsilon_{ijk}\epsilon_{abc}(q_{L,R})^T_{jb} C (q_{L,R})_{kc}$. Vacuum chiral parameters are fixed to the Hatsuda–Kunihiro (HK) set (`1707.04966`, Table 1): $\Lambda = 631.4\text{ MeV}$, $m_{u,d}=5.5\text{ MeV}$, $m_s=135.7\text{ MeV}$, $G\Lambda^2=1.835$, $K\Lambda^5=9.29$. Tree-level Fierz transformation of the instanton vertex yields $K'/K=1$, with $K'>0$ favoring positive-parity pairing ($\langle d_L\rangle = -\langle d_R\rangle$).

In mean-field theory with chiral condensates $\sigma_i = \langle\bar{q}_i q_i\rangle$ ($i=1,2,3\leftrightarrow u,d,s$; $\sigma_i<0$), diquark condensates $d_i = \langle q^T C i\gamma_5 R_i q\rangle$ with $(R_1, R_2, R_3)=(\tau_7\lambda_7, \tau_5\lambda_5, \tau_2\lambda_2)$ for $(ds, su, ud)$ pairing, and total quark number density $n_q = \sum_{i=u,d,s}\langle q_i^\dagger q_i\rangle$, the constituent quark masses and pairing gaps are
$$
M_i = m_i - 4G\sigma_i + 2K\prod_{j\neq i}\sigma_j + \frac{K'}{4}|d_i|^2,
\qquad
\Delta_i = -2d_i\!\left(H - \frac{K'}{4}\sigma_i\right)
\qquad (i=1,2,3).
$$
In the 2SC phase ($d_1=d_2=0, d_3\neq 0$), the unpaired strange quark remains heavy ($M_s \approx 480\text{ MeV}$, $\sigma_s \approx -0.072\,\Lambda^3$), producing an effective $ud$ diquark coupling $H_{\rm eff}^{\rm 2SC} = H - \frac{K'}{4}\sigma_s \approx H + 0.091\,(K'/K)\,G$. In the CFL phase, partial restoration of chiral symmetry reduces $|\sigma_s|$, making the $K'$ sensitivity smaller and strongly density-dependent while generating flavor gap splitting $\Delta_{ud} - \Delta_{ds}$ and positive strange-mass feedback $+\frac{K'}{4}|d_3|^2$.

With effective chemical potential matrix $\hat{\mu} = \mu_q^*\,\mathbb{I} + \mu_3\lambda_3 + \mu_8\lambda_8 + \mu_Q Q$ ($\mu_q^* \equiv \mu_q - 2g_V n_q$, $\mu_q = \mu_B/3$, $\mu_e = \mu_\mu = -\mu_Q$) and sharp three-momentum cutoff $|\mathbf{p}| \le \Lambda$, the vacuum-subtracted grand potential (including free relativistic electrons and muons, $\Omega_l$) is
$$
\Omega(\mu_q) = \Omega_{\rm single}(M_i, \Delta_i, \mu_q^*, \mu_3, \mu_8, \mu_Q) + \Omega_{\rm cond} - \Omega_{\rm vac} + \sum_{l=e,\mu}\Omega_l(\mu_Q),
$$
with condensate energy
$$
\Omega_{\rm cond} = \sum_{i=1}^3\!\left[2G\sigma_i^2 + \left(H - \frac{K'}{2}\sigma_i\right)|d_i|^2\right] - 4K\sigma_u\sigma_d\sigma_s - g_V n_q^2.
$$

#### Block Reduction, Hellmann–Feynman Stationarity, and $g_V$-Decoupling
In the $72\times 72$ Nambu–Gorkov basis, helicity conservation decomposes the Bogoliubov–de Gennes Hamiltonian identically into two degenerate $36\times 36$ real symmetric sectors, each block-diagonalizing into three $4\times 4$ blocks for $(rd, gu)$, $(rs, bu)$, $(gs, bd)$ and one $12\times 12$ block for $(ru, gd, bs)$. Using a small smoothing temperature $T = 0.2\text{ MeV}$ in $\Omega_{\rm single} = -\int_0^\Lambda \frac{p^2\,dp}{2\pi^2}\sum_{k=1}^{36}[\frac{|\epsilon_k|}{2} + T\ln(1+e^{-|\epsilon_k|/T})]$, the Hellmann–Feynman theorem gives all 10 analytical derivatives $\partial\Omega_{\rm single}/\partial(M_i, \Delta_i, \mu_q^*, \mu_3, \mu_8, \mu_Q)$ directly from the eigenvectors, and the chain rule cancels all $(G, H, K, K')$ factors identically so stationarity is equivalent to $\sigma_i = \partial\Omega_{\rm single}/\partial M_i$, $d_i = \partial\Omega_{\rm single}/\partial\Delta_i$, and neutrality $n_3 = n_8 = n_Q^{\rm tot} = 0$.

Because $g_V$ enters $\Omega_{\rm single}$, the gap equations, and the neutrality equations solely through $\mu_q^* = \mu_q - 2g_V n_q$, any $g_V=0$ stationary solution $(\mu_q^*, P_0, n_q)$ at $(H, K')$ maps bijectively to any $g_V \ge 0$ via
$$
\mu_B = 3\!\left[\mu_q^* + 2g_V n_q(\mu_q^*)\right],
\qquad
P_Q(\mu_B) = P_0(\mu_q^*) + g_V n_q(\mu_q^*)^2,
\qquad
\varepsilon_Q(\mu_B) = \mu_B n_B - P_Q(\mu_B) = \varepsilon_0(\mu_q^*) + g_V n_q(\mu_q^*)^2,
$$
preserving $dP_Q/d\mu_B = n_B = n_q/3$. All three competing quark phases—unpaired normal quark (NQ, analytic $T=0$), 2SC (analytic unpaired + $4\times 4$ paired, traced from dual mid- and high-$\mu_q^*$ seeds to prevent chiral-restoration gaps at low $H$), and CFL (5D symmetric solver with full 9D residual verification and fallback)—are tabulated on a refined $18\times 5$ $(H/G, K'/K)$ grid at $g_V=0$ and re-indexed onto a common baryon-density mesh $\xi = n_B/n_0 \in [1.5, 11.5]$ with step $0.05\,n_0$. Because bilinear interpolation is performed at fixed $n_B$, linear combinations of $(P_0(n_B), \mu_q^*(n_B))$ preserve $\partial P_0/\partial n_B = 3 n_B\,\partial\mu_q^*/\partial n_B$ identically across grid cells (verified off-grid to $\le 0.064\%$ in $P$ for CFL and $\le 0.118\%$ in $P$ for 2SC against direct 10D/7D solves).

#### Three-Phase Thermodynamic Ground State and Convex-Envelope Uniqueness
At any $(g_V, H, K')$, the thermodynamic quark ground state is the convex upper envelope
$$
P_Q(\mu_B) = \max\!\big\{0,\, P_{\rm NQ}(\mu_B),\, P_{\rm 2SC}(\mu_B),\, P_{\rm CFL}(\mu_B)\big\}.
$$
Every crossing $\mu_{\rm tr}$ where two pure-phase pressures intersect ($P_a(\mu_{\rm tr}) = P_b(\mu_{\rm tr})$) is located by bisection to $<10^{-5}\text{ MeV}$, yielding a first-order Maxwell transition with constant pressure $P_{\rm tr}$, density jump $n_- \to n_+$, and energy-density jump $\Delta\varepsilon = \mu_{\rm tr}(n_+ - n_-)$.

By strict convexity of each pure-phase branch ($d^2 P_b/d\mu_B^2 = \chi_b > 0$), a pure phase $b \in \{\text{NQ}, \text{2SC}, \text{CFL}\}$ is the unique global thermodynamic ground state at baryon density $n_U$ if and only if, at the chemical potential $\mu_U^{(b)}$ solving $n_b(\mu_U^{(b)}) = n_U$, one has $P_b(\mu_U^{(b)}) > 0$ and $P_b(\mu_U^{(b)}) \ge P_{b'}(\mu_U^{(b)})$ for all other phases $b' \neq b$. If $n_U$ lies strictly inside a first-order coexistence density jump $[n_-, n_+]$ (where $c_s^2 = 0$, $\chi_B = \infty$), no pure phase dominates at its $\mu_U^{(b)}$ and $C^2$ `Poly5` matching at $n_U$ is rejected.

### 2. Low-Density Nuclear EOS Family and Four Crossover Prescriptions

#### Nuclear Meta-Model and Crust
Following Grundler & Li (`2602.06696`, Sec. II.A), uniform $\beta$-equilibrated $npe\mu$ nuclear matter is modeled by the third-order Taylor meta-model in $x = (n_B - n_0)/(3n_0)$ ($n_0 = 0.16\text{ fm}^{-3}$):
$$
E(n_B, \delta) = E_{\rm SNM}(n_B) + E_{\rm sym}(n_B)\delta^2, \qquad
E_{\rm SNM} = E_0 + \tfrac{1}{2}K_0 x^2 + \tfrac{1}{6}J_0 x^3, \qquad
E_{\rm sym} = E_{\rm sym,0} + L x + \tfrac{1}{2}K_{\rm sym}x^2 + \tfrac{1}{6}J_{\rm sym}x^3,
$$
with $(E_0, K_0, E_{\rm sym,0}, J_{\rm sym}) = (-16.0, 240.0, 31.7, 200.0)\text{ MeV}$ and uniform priors $L \in [38, 68]\text{ MeV}$, $K_{\rm sym} \in [-180, -20]\text{ MeV}$, $J_0 \in [-150, 250]\text{ MeV}$. At every density $n_B$, $\beta$-equilibrium $\mu_e = 4E_{\rm sym}(n_B)\delta$ and charge neutrality $n_B(1-\delta)/2 = n_e(\mu_e)+n_\mu(\mu_e)$ are solved to $<10^{-11}$ via Brent root-finding. Below $0.5\,n_0$, the four-segment analytic Togashi crust parameterization (`1707.04966`, Table 2) is joined via a monotone cubic Hermite bridge in $P(\mu_B)$ (with monotone log-linear fallback if needed so $dP/dn_B > 0$ across all 128 nuclear bank members).

#### Continuity Prescriptions `P1`, `P2`, `P3`, and `P4`
1. **`P1` and `P2` ($C^2$ `Poly5` in $P(\mu_B)$ on the true quark ground state)**: Matching $(P, n_B, \chi_B = dn_B/d\mu_B)$ at $(\mu_L, \mu_U)$ corresponding to $(n_L, n_U)$ yields a unique fifth-order polynomial governed by the Quartic Density Decomposition Identity (`2609.22450`, App. B.2):
   $$
   n_I(x) = n_{\rm cubic}(x) + 30\,\Delta\langle n\rangle\,x^2(1-x)^2,
   \qquad
   x = \frac{\mu_B - \mu_L}{\Delta\mu} \in [0, 1],
   \qquad
   \Delta\langle n\rangle \equiv \frac{P_U - P_L}{\Delta\mu} - \!\left[\frac{n_L + n_U}{2} + \frac{\Delta\mu}{12}(\chi_L - \chi_U)\right].
   $$
   In `P1`, $(n_L, n_U) = (1.5, 3.5)\,n_0$; in `P2`, $(n_L, n_U)$ carry uniform priors $[1.3, 2.0]\,n_0 \times [3.5, 5.5]\,n_0$. At $n_U$, $(\mu_U, P_U, \chi_U)$ are taken on the unique pure ground-state quark phase (2SC, CFL, or NQ). Above $\mu_U$, the EOS follows the true thermodynamic ground-state segment chain $P_Q(\mu_B)$, including any subsequent first-order Maxwell transition (e.g., 2SC$\to$CFL). Diagnostic `P1_CFL` restricts the match at $n_U=3.5\,n_0$ strictly to CFL.
2. **`P3` (Boundary-free Masuda energy-density crossover, `2609.22450`)**: For $n_B \ge 0.5\,n_0$, $\varepsilon_I(n_B) = [1 - w(n_B)]\varepsilon_H(n_B) + w(n_B)\varepsilon_Q(n_B)$ with $w(n_B) = \exp[-(\bar{n}/n_B)^\Gamma]$, using lever-rule interpolation of the three-phase ground state $\varepsilon_Q(n_B), P_Q(n_B)$ across any Maxwell coexistence plateau, Euler derivatives $\mu_I = (1-w)\mu_H + w\mu_Q + w'(\varepsilon_Q - \varepsilon_H)$ and $P_I = (1-w)P_H + wP_Q + n_B w'(\varepsilon_Q - \varepsilon_H)$, nuclear-saturation preservation $w(n_0) \le 0.02$, and uniform priors $\bar{n}\in[2.0, 6.5]\,n_0$, $\Gamma\in[2.0, 8.0]$.
3. **`P4` (Smooth $\tanh$ $P(\varepsilon)$ crossover, `2602.06696`)**: For $\varepsilon \ge \varepsilon_H(0.5\,n_0)$, $P_I(\varepsilon) = P_H(\varepsilon)f_-(\varepsilon) + P_Q(\varepsilon)f_+(\varepsilon)$ with $f_\pm(\varepsilon) = \frac{1}{2}[1 \pm \tanh((\varepsilon - \bar{\varepsilon})/\Gamma_\varepsilon)]$ using the three-phase ground-state $P_Q(\varepsilon)$, $n_B(\varepsilon) = 0.5\,n_0\exp\int d\varepsilon'/(\varepsilon' + P_I)$, $\mu_B = (\varepsilon + P_I)/n_B$, enforcing $\bar{\varepsilon} - 2\Gamma_\varepsilon \ge \varepsilon_H(n_0)$, $P_H > 0$ across $[\bar{\varepsilon}-2\Gamma_\varepsilon, \bar{\varepsilon}+2\Gamma_\varepsilon]$, and uniform priors $\bar{\varepsilon}\in[350, 900]\text{ MeV/fm}^3$, $\Gamma_\varepsilon\in[50, 350]\text{ MeV/fm}^3$.

Every accepted barotrope across `P1`–`P4` satisfies mechanical stability ($dP/dn_B > 0$ on every pure-phase segment, non-decreasing $P$ across any Maxwell plateau), causality ($0 < c_s^2 \le 1$ on every pure-phase segment and $c_s^2 = 0 \le 1$ across any Maxwell plateau) up to central densities beyond $M_{\max}$, and Gibbs–Duhem consistency ($|P+\varepsilon-\mu_B n_B|/\max(\varepsilon,1) < 10^{-11}$).

### 3. TOV + Hinderer Tidal Integration with First-Order Jump, Likelihoods, and Evidence Factorization

For each accepted EOS, the coupled TOV and Hinderer quadrupole tidal perturbation ($y(r) = r H'(r)/H(r)$) ODEs are integrated simultaneously across 18–22 log-spaced central pressures via a vectorized two-zone RK4 solver ($h=0.025\text{ km}$ for $r<0.15\text{ km}$ and crust $P \le 0.2\text{ MeV/fm}^3$, $h=0.10\text{ km}$ in the core). Whenever an integration step crosses a first-order quark phase transition at pressure $P_{\rm tr}$ with energy-density discontinuity $\Delta\varepsilon = \varepsilon_+ - \varepsilon_- > 0$, the solver applies the Damour–Nagar / Postnikov–Prakash–Lattimer jump condition
$$
\Delta y = y(r_d^+) - y(r_d^-) = -\frac{4\pi r_d^3 \Delta\varepsilon}{m(r_d) + 4\pi r_d^3 P_{\rm tr}}
$$
at the interpolated transition radius $r_d$, verified to $<0.001\,M_\odot$, $<0.002\text{ km}$, and $1.31\%$ in $\Lambda$ against an $h=0.005\text{ km}$ split two-domain reference integrator. The stable branch ($dM/dP_c > 0$) terminates at the first turning point $M_{\max}$.

Shared uniform quark-coupling priors are $g_V/G \in [0.05, 1.75]$, $H/G \in [0.60, 1.85]$, and $K'/K \in [0.00, 2.00]$ (or fixed $K'/K = 0, 1$). The multi-messenger log-likelihood is
$$
\ln\mathcal{L}_{\rm data}(\theta) = \ln\mathcal{L}_{\rm J0348}(M_{\max}) + \sum_{k=1}^{4}\ln\mathcal{L}_{{\rm NICER},k}(M,R) + \ln\mathcal{L}_{\rm GW170817}(M,\Lambda),
$$
with:
- **PSR J0348+0432**: $\mathcal{L}_{\rm J0348} = \Phi((M_{\max}-2.01)/0.04) - \Phi((1.00-2.01)/0.04)$.
- **2024–2025 NICER (`2602.06696`, Table 2)**: Bivariate normal densities for PSR J0740+6620 $(2.073, 0.069, 12.49, 1.080, 0.272)$, J0030+0451 $(1.400, 0.125, 11.71, 0.855, 0.878)$, J0437$-$4715 $(1.418, 0.037, 11.36, 0.790, 0.261)$, and J0614$-$3329 $(1.440, 0.065, 10.29, 0.935, 0.376)$, marginalized along $R(M)$ over $[1.0\,M_\odot, M_{\max}]$.
- **GW170817**: Asymmetric Gaussian density for $\tilde{\Lambda} = 300^{+420}_{-230}$ ($\mathcal{M}_c = 1.186\,M_\odot$) marginalized uniformly over $q = M_2/M_1 \in [0.73, 1.00]$.
- **Perturbative-QCD sensitivity (`+pQCD`)**: Komoltsev–Kurkela thermodynamic-causality check at $\mu_H = 2.6\text{ GeV}$ (three-flavor N$^2$LO pQCD plus CFL pairing contribution $\Delta_{\rm rms}^2\mu_H^2/(3\pi^2)$) averaged over log-uniform $X \in [1/2, 2]$ (`2604.08841`).

Using scrambled Sobol quasi-Monte Carlo sampling of size $N_{\rm prior}$ yielding $N_{\rm acc}$ physically admissible EOSs (including any admissible EOS whose astrophysical likelihood vanishes because $M_{\max}$ is too small), we compute both the **accepted-prior data evidence** $\hat{\mathcal{Z}}_{\rm data} = \frac{1}{N_{\rm acc}}\sum_{i=1}^{N_{\rm acc}}\mathcal{L}_{{\rm data},i}$ and the **filter acceptance fraction** $\hat{f}_{\rm acc} = N_{\rm acc}/N_{\rm prior}$, yielding $\ln\hat{\mathcal{Z}}_{\rm raw} = \ln\hat{f}_{\rm acc} + \ln\hat{\mathcal{Z}}_{\rm data}$ identically.

### 4. Analytic Origin of the $r(g_V, H)$ Sign Reversal and $r(H, K')$ Correlation
In `Poly5` (`P1`, `P2`), the Quartic Density Decomposition Identity requires sufficiently high quark pressure $P_Q(\mu_U)$ at fixed $n_U$ to avoid $\chi_I \le 0$ or $c_s^2 > 1$. Because raising $g_V$ shifts $\mu_U$ upward, maintaining a viable bridge requires raising the effective diquark coupling $H_{\rm eff}$ simultaneously—locking $(g_V, H)$ onto a positively correlated ridge ($r(g_V, H) = +0.80$ to $+0.94$) and locking bare $H$ against $K'$ via $H_{\rm eff}^{\rm 2SC} = H - \frac{K'}{4}\sigma_s$ ($r(H, K') = -0.86$ in `P1`, $-0.62$ in `P2`). In `P4`, by contrast, $P_I(\varepsilon)$ blends $P_H(\varepsilon)$ and $P_Q(\varepsilon)$ directly at fixed energy density without chemical-potential endpoint matching: raising either $g_V$ or $H$ stiffens $P_Q(\varepsilon)$ to support $M_{\max} \gtrsim 2.1\,M_\odot$ while satisfying NICER/GW170817 radius bounds, so $g_V$ and $H$ act as substitutes and $r(g_V, H)$ reverses sign to $-0.47$ to $-0.34$.

## Verification

All identities, vacuum calibrations, off-grid CFL and 2SC table accuracy checks, the two-domain TOV + Damour–Nagar tidal jump benchmark, literature benchmarks, CFL and 2SC $K'$ sensitivity Jacobians, likelihood normalizations, all 15 multi-messenger Bayesian runs, Bayes-factor factorizations, prior-box sensitivity tests, and dataset/nuclear-EOS checks are reproduced from scratch by `/workspace/submission/PC-003732/verify.py` using Python 3 standard library, `numpy`, and `scipy` only (no `numba`, no network).

Commands executed (verified bit-for-bit identical across all non-timing lines, exit code `0`, well under 5 minutes in both runs):
```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 /workspace/submission/PC-003732/verify.py
python3 /workspace/submission/PC-003732/verify.py
```

Actual output (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, exit code `0`, runtime `159.2 s`; `73.9 s` unloaded; default threads `270.9 s` under shared-host contention, `71 s` unloaded):
```text
================================================================================================
PC-003732 REVISED VERIFICATION SUITE (workers=10)
================================================================================================
[PASS] 72x72 Nambu-Gorkov block reduction diff = 3.64e-12
[PASS] HK Vacuum: M_u,d=335.51 MeV, M_s=528.07 MeV, B_NJL=295.48 MeV/fm^3 = (218.28 MeV)^4
[PASS] Vacuum diquark stability (d_i=0 at mu=0) verified up to H/G=1.85, K'/K=2.0
[PASS] Hellmann-Feynman gradients vs central FD (h=0.002) max rel err = 3.02e-09
[PASS] g_V decoupling (gV=G, H=1.5G, K'=K) vs direct 10D solve: |dP|=3.64e-12, |deps|=3.35e-09, |dnB|=1.48e-12
[PASS] Analytic T=0 2SC vs 72x72 GL192: P0=145.0952 vs 145.0932 (diff=2.02e-03)
[PASS] Built refined 3-phase HK-NJL table (18x5=90 pts, 0.05 n0 mesh) in 10.0 s
[PASS] Off-grid table accuracy: CFL max |dP/P|=0.064%, |dn/n|=0.004% | 2SC max |dP/P|=0.118%, |dn/n|=0.005%
[PASS] 2SC->CFL 2-domain TOV+tidal jump benchmark (gV=0.61, H=1.28, K'=K, P_tr=210.7, d_eps=240.0 MeV/fm^3):
       Pc=320 MeV/fm^3 (CFL core): M=2.13163 (ref 2.13213), R=11.6876 (ref 11.6858), Lam=15.89 (ref 16.10, err=1.31%)

--- Published Literature Benchmarks ---
[PASS] QHC18 Table IV (1707.04966, K'=0, xi=5,7,9): max |dP/P| = 0.99%
[PASS] Kojo et al. (1412.1108) Figs. 6-7 (H=1.5G): eps=1.0->P=0.3537(K'=0) vs 0.3793(K'=K); eps=1.4->P=0.6061 vs 0.6312 GeV/fm^3 (dP=+0.0251)
  QHC21 A_chi (1.0,1.50): Mmax=2.182 (pub 2.19), R14=12.46 (pub 12.4), R208=12.04 (pub 12.0), @3.5n0=CFL, gd_err=4.3e-16
  QHC21 B_chi (1.1,1.52): Mmax=2.245 (pub 2.25), R14=12.47 (pub 12.4), R208=12.30 (pub 12.2), @3.5n0=CFL, gd_err=4.3e-16
  QHC21 C_chi (1.2,1.54): Mmax=2.304 (pub 2.31), R14=12.47 (pub 12.4), R208=12.44 (pub 12.4), @3.5n0=CFL, gd_err=4.3e-16
  QHC21 D_chi (1.3,1.56): Mmax=2.360 (pub 2.37), R14=12.47 (pub 12.3), R208=12.54 (pub 12.5), @3.5n0=CFL, gd_err=4.3e-16
[PASS] QHC21 Table I benchmark (all 4 sets A_chi..D_chi on true ground state) verified!

--- K' Sensitivity Jacobians (CFL & 2SC) & Absorption-Residual Analysis ---
  CFL nB=3.8n0: (dgV, dH)/d(K'/K)|_(mu,P) = (-0.0731, -0.0593) | residuals: d(cs2)=-0.0269, d(Ms)=+15.7 MeV, d(D_ud-D_ds)=+7.7 MeV
  CFL nB=5.0n0: (dgV, dH)/d(K'/K)|_(mu,P) = (-0.0418, -0.0476) | residuals: d(cs2)=-0.0219, d(Ms)=+16.0 MeV, d(D_ud-D_ds)=+8.1 MeV
  CFL nB=7.0n0: (dgV, dH)/d(K'/K)|_(mu,P) = (-0.0187, -0.0346) | residuals: d(cs2)=-0.0155, d(Ms)=+15.1 MeV, d(D_ud-D_ds)=+6.8 MeV
  2SC nB=3.0n0: (dgV, dH)/d(K'/K)|_(mu,P) = (+0.0015, -0.0900) | residuals: d(cs2)=-0.0003, d(Ms)=+11.0 MeV (Ms=479.5 MeV)
  2SC nB=3.5n0: (dgV, dH)/d(K'/K)|_(mu,P) = (-0.0005, -0.0910) | residuals: d(cs2)=+0.0086, d(Ms)=+12.2 MeV (Ms=479.9 MeV)
  2SC nB=4.0n0: (dgV, dH)/d(K'/K)|_(mu,P) = (-0.0088, -0.0953) | residuals: d(cs2)=+0.0383, d(Ms)=+14.9 MeV (Ms=477.9 MeV)
  Global [4,8]n0 fit (1.10,1.50,K'=1K) <-> K'=0 (1.1256,1.5508): shift=(dgV=-0.0256, dH=-0.0508) | tilt dP/P: 4n0=-2.81% to 8n0=+1.68%, max|dcs2|=0.0209 | @5n0: dMs=+15.7, d(Dud-Dds)=+8.1, dDcfl=-5.7 MeV
  Global [4,8]n0 fit (1.10,1.50,K'=2K) <-> K'=0 (1.1509,1.6048): shift=(dgV=-0.0509, dH=-0.1048) | tilt dP/P: 4n0=-5.24% to 8n0=+3.31%, max|dcs2|=0.0424 | @5n0: dMs=+32.4, d(Dud-Dds)=+15.6, dDcfl=-11.3 MeV
  2SC->CFL transition density n_CFL^tr (gV=1.1G, H=1.52G):
    K'/K=0.0: mu_B=1306.4 MeV, nB jumps 2.78 -> 3.34 n0
    K'/K=0.5: mu_B=1344.5 MeV, nB jumps 2.95 -> 3.53 n0
    K'/K=1.0: mu_B=1386.2 MeV, nB jumps 3.12 -> 3.74 n0
    K'/K=1.5: mu_B=1430.7 MeV, nB jumps 3.30 -> 3.95 n0
    K'/K=2.0: mu_B=1477.6 MeV, nB jumps 3.49 -> 4.18 n0

[PASS] Likelihood normalizations: GW170817 int=1.00000000, NICER J0740 marginal int=0.999999

--- Full Multi-Messenger Bayesian Inference (Exact 3-Phase Ground State; J0348 + 4 NICER + GW170817) ---
[P1_Kp0       ]  4.8s | acc=1428( 4.4%) ESS= 142 | lnZ_data=-14.252+/-0.079 lnZ_raw=-17.385 | gV=1.098[0.940,1.303] H=1.542[1.510,1.574] Kp=0.00 r(gV,H)=+0.84 r(H,Kp)=+0.00
[P1_Kp1       ]  5.4s | acc=1673( 5.1%) ESS= 216 | lnZ_data=-14.566+/-0.063 lnZ_raw=-17.541 | gV=0.632[0.517,0.805] H=1.282[1.228,1.327] Kp=1.00 r(gV,H)=+0.87 r(H,Kp)=+0.00
[P1_KpFree    ]  5.4s | acc=1650( 5.0%) ESS= 188 | lnZ_data=-14.413+/-0.069 lnZ_raw=-17.402 | gV=0.664[0.473,1.098] H=1.261[1.170,1.531] Kp=1.27 r(gV,H)=+0.94 r(H,Kp)=-0.86
[P1_CFL_Kp0   ]  1.0s | acc= 257( 1.6%) ESS=  71 | lnZ_data=-13.183+/-0.101 lnZ_raw=-17.338 | gV=1.096[0.972,1.325] H=1.544[1.515,1.575] Kp=0.00 r(gV,H)=+0.90 r(H,Kp)=+0.00
[P1_CFL_Kp1   ]  2.0s | acc=  37( 0.0%) ESS=   7 | lnZ_data=-15.011+/-0.327 lnZ_raw=-23.183 | gV=1.577[1.481,1.618] H=1.563[1.559,1.574] Kp=1.00 r(gV,H)=+0.79 r(H,Kp)=+0.00
[P1_CFL_KpFree]  0.8s | acc=  95( 0.3%) ESS=  29 | lnZ_data=-13.445+/-0.154 lnZ_raw=-19.289 | gV=1.194[1.040,1.354] H=1.540[1.516,1.568] Kp=0.17 r(gV,H)=+0.83 r(H,Kp)=+0.24
[P2_Kp0       ]  3.3s | acc=1026( 6.3%) ESS= 188 | lnZ_data=-13.776+/-0.066 lnZ_raw=-16.547 | gV=1.025[0.873,1.254] H=1.536[1.482,1.590] Kp=0.00 r(gV,H)=+0.80 r(H,Kp)=+0.00
[P2_Kp1       ] 15.2s | acc=1144( 7.0%) ESS= 189 | lnZ_data=-13.878+/-0.066 lnZ_raw=-16.540 | gV=0.987[0.760,1.204] H=1.485[1.375,1.553] Kp=1.00 r(gV,H)=+0.89 r(H,Kp)=+0.00
[P2_KpFree    ] 14.7s | acc=2235( 6.8%) ESS= 425 | lnZ_data=-13.874+/-0.044 lnZ_raw=-16.560 | gV=0.951[0.610,1.202] H=1.480[1.208,1.542] Kp=0.86 r(gV,H)=+0.90 r(H,Kp)=-0.62
[P3_Kp0       ] 10.1s | acc= 863(21.1%) ESS= 163 | lnZ_data=-13.660+/-0.070 lnZ_raw=-15.217 | gV=0.900[0.536,1.311] H=1.487[1.134,1.687] Kp=0.00 r(gV,H)=+0.62 r(H,Kp)=+0.00
[P3_Kp1       ] 16.5s | acc= 847(20.7%) ESS= 153 | lnZ_data=-13.519+/-0.073 lnZ_raw=-15.095 | gV=0.903[0.518,1.294] H=1.425[1.098,1.621] Kp=1.00 r(gV,H)=+0.59 r(H,Kp)=+0.00
[P3_KpFree    ] 16.5s | acc= 864(21.1%) ESS= 171 | lnZ_data=-13.479+/-0.069 lnZ_raw=-15.035 | gV=0.914[0.504,1.300] H=1.439[1.083,1.645] Kp=0.97 r(gV,H)=+0.63 r(H,Kp)=-0.07
[P4_Kp0       ] 11.3s | acc= 791(38.6%) ESS= 203 | lnZ_data=-13.593+/-0.061 lnZ_raw=-14.545 | gV=1.161[0.615,1.565] H=1.186[0.785,1.623] Kp=0.00 r(gV,H)=-0.47 r(H,Kp)=+0.00
[P4_Kp1       ] 11.8s | acc= 722(35.3%) ESS= 199 | lnZ_data=-13.542+/-0.060 lnZ_raw=-14.584 | gV=1.110[0.566,1.573] H=1.052[0.743,1.575] Kp=1.00 r(gV,H)=-0.34 r(H,Kp)=+0.00
[P4_KpFree    ] 24.9s | acc=1474(36.0%) ESS= 390 | lnZ_data=-13.551+/-0.043 lnZ_raw=-14.573 | gV=1.088[0.520,1.552] H=1.099[0.758,1.565] Kp=0.94 r(gV,H)=-0.41 r(H,Kp)=-0.11

--- 90% Credible Intervals, Phase Diagnostics, & Observables ---
  P1_Kp0        | gV 90%:[0.875,1.462] H 90%:[1.499,1.599] Kp 68%:[0.00,0.00] | Mmax=2.24[2.15,2.37] R14=12.05[11.76,12.31] R208=11.94 L14=399[317,454] cs2max=0.78@3.1n0 pQCD=0.26
                | @nU:2SC=  1.6% CFL= 98.4% tr_star=  1.0% (tr=3.56->4.62n0) CFL@5n0=100.0% CFL@7n0=100.0% | Dc5(CFL)=221.4[213.7,229.3] Dc7(CFL)=237.0 Dspl5(CFL)=18.1[17.3,18.9] Ms5=302.9[301.3,304.3]
  P1_Kp1        | gV 90%:[0.469,0.892] H 90%:[1.188,1.356] Kp 68%:[1.00,1.00] | Mmax=2.16[2.10,2.31] R14=12.19[11.91,12.38] R208=12.27 L14=425[372,495] cs2max=0.79@2.8n0 pQCD=0.99
                | @nU:2SC= 99.3% CFL=  0.7% tr_star= 98.9% (tr=3.90->4.93n0) CFL@5n0= 59.6% CFL@7n0=100.0% | Dc5(CFL)=173.1[167.9,180.5] Dc7(CFL)=181.3 Dspl5(CFL)=21.6[21.0,22.3] Ms5=322.5[319.3,323.2]
  P1_KpFree     | gV 90%:[0.398,1.312] H 90%:[1.130,1.569] Kp 68%:[0.31,1.76] | Mmax=2.23[2.09,2.35] R14=12.13[11.86,12.37] R208=12.18 L14=410[367,482] cs2max=0.79@2.9n0 pQCD=0.84
                | @nU:2SC= 79.0% CFL= 21.0% tr_star= 68.3% (tr=4.16->5.23n0) CFL@5n0= 43.3% CFL@7n0= 99.8% | Dc5(CFL)=186.9[172.7,226.1] Dc7(CFL)=178.4 Dspl5(CFL)=20.8[18.4,23.7] Ms5=318.6[306.5,324.8]
  P1_CFL_Kp0    | gV 90%:[0.893,1.448] H 90%:[1.503,1.600] Kp 68%:[0.00,0.00] | Mmax=2.25[2.17,2.37] R14=11.98[11.73,12.28] R208=11.90 L14=392[314,441] cs2max=0.78@3.1n0 pQCD=0.23
                | @nU:2SC=  0.0% CFL=100.0% tr_star=  0.0% (tr=none) CFL@5n0=100.0% CFL@7n0=100.0% | Dc5(CFL)=221.9[214.7,229.5] Dc7(CFL)=237.5 Dspl5(CFL)=18.1[17.4,18.9] Ms5=302.8[301.3,304.1]
  P1_CFL_Kp1    | gV 90%:[1.479,1.645] H 90%:[1.558,1.575] Kp 68%:[1.00,1.00] | Mmax=2.53[2.48,2.55] R14=12.40[12.24,12.54] R208=12.58 L14=517[406,561] cs2max=0.98@2.9n0 pQCD=0.00
                | @nU:2SC=  0.0% CFL=100.0% tr_star=  0.0% (tr=none) CFL@5n0=100.0% CFL@7n0=100.0% | Dc5(CFL)=233.1[232.0,235.7] Dc7(CFL)=246.6 Dspl5(CFL)=28.0[27.9,28.3] Ms5=316.1[315.7,316.3]
  P1_CFL_KpFree | gV 90%:[0.980,1.472] H 90%:[1.508,1.579] Kp 68%:[0.07,0.48] | Mmax=2.29[2.22,2.39] R14=12.14[11.95,12.31] R208=12.10 L14=409[391,451] cs2max=0.82@2.9n0 pQCD=0.24
                | @nU:2SC=  0.0% CFL=100.0% tr_star=  0.0% (tr=none) CFL@5n0=100.0% CFL@7n0=100.0% | Dc5(CFL)=222.6[216.4,229.6] Dc7(CFL)=237.2 Dspl5(CFL)=20.2[18.4,22.9] Ms5=305.7[304.0,309.4]
  P2_Kp0        | gV 90%:[0.796,1.401] H 90%:[1.432,1.627] Kp 68%:[0.00,0.00] | Mmax=2.21[2.11,2.32] R14=12.03[11.68,12.28] R208=11.75 L14=394[317,443] cs2max=0.76@3.6n0 pQCD=0.38
                | @nU:2SC=  0.0% CFL=100.0% tr_star=  0.0% (tr=4.43->5.80n0) CFL@5n0=100.0% CFL@7n0=100.0% | Dc5(CFL)=219.9[207.0,233.3] Dc7(CFL)=235.5 Dspl5(CFL)=17.9[16.6,19.3] Ms5=303.2[300.5,305.6]
  P2_Kp1        | gV 90%:[0.489,1.324] H 90%:[1.206,1.570] Kp 68%:[1.00,1.00] | Mmax=2.21[2.10,2.32] R14=12.01[11.74,12.27] R208=11.76 L14=384[318,446] cs2max=0.78@3.6n0 pQCD=0.50
                | @nU:2SC= 10.4% CFL= 89.6% tr_star=  8.6% (tr=4.09->5.23n0) CFL@5n0= 92.1% CFL@7n0= 98.7% | Dc5(CFL)=216.9[198.8,231.1] Dc7(CFL)=228.2 Dspl5(CFL)=26.3[24.3,27.8] Ms5=318.3[316.3,320.6]
  P2_KpFree     | gV 90%:[0.377,1.379] H 90%:[1.048,1.585] Kp 68%:[0.29,1.67] | Mmax=2.21[2.11,2.33] R14=12.08[11.83,12.31] R208=12.01 L14=400[332,464] cs2max=0.78@3.3n0 pQCD=0.59
                | @nU:2SC= 22.5% CFL= 77.5% tr_star= 12.8% (tr=4.48->5.68n0) CFL@5n0= 78.4% CFL@7n0= 94.7% | Dc5(CFL)=215.8[200.1,232.1] Dc7(CFL)=226.2 Dspl5(CFL)=23.3[19.3,28.7] Ms5=315.3[307.4,326.4]
  P3_Kp0        | gV 90%:[0.260,1.530] H 90%:[0.843,1.777] Kp 68%:[0.00,0.00] | Mmax=2.29[2.13,2.43] R14=12.03[11.62,12.29] R208=11.82 L14=390[307,456] cs2max=0.82@4.0n0 pQCD=0.55
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 81.3% CFL@7n0= 93.9% | Dc5(CFL)=219.8[177.2,264.1] Dc7(CFL)=227.7 Dspl5(CFL)=17.9[13.4,22.0] Ms5=304.6[295.2,313.3]
  P3_Kp1        | gV 90%:[0.268,1.476] H 90%:[0.834,1.732] Kp 68%:[1.00,1.00] | Mmax=2.29[2.14,2.42] R14=11.99[11.63,12.27] R208=11.83 L14=376[312,444] cs2max=0.81@3.8n0 pQCD=0.59
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 73.5% CFL@7n0= 87.2% | Dc5(CFL)=216.1[185.0,255.9] Dc7(CFL)=221.0 Dspl5(CFL)=26.2[22.8,30.3] Ms5=319.4[312.6,323.4]
  P3_KpFree     | gV 90%:[0.322,1.481] H 90%:[0.816,1.734] Kp 68%:[0.41,1.70] | Mmax=2.30[2.16,2.41] R14=11.97[11.67,12.27] R208=11.75 L14=379[308,443] cs2max=0.84@4.0n0 pQCD=0.53
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 73.3% CFL@7n0= 85.3% | Dc5(CFL)=224.4[189.3,260.7] Dc7(CFL)=229.6 Dspl5(CFL)=26.9[20.8,33.8] Ms5=319.6[307.3,333.5]
  P4_Kp0        | gV 90%:[0.255,1.720] H 90%:[0.657,1.718] Kp 68%:[0.00,0.00] | Mmax=2.19[2.11,2.32] R14=12.04[11.82,12.32] R208=11.78 L14=395[340,463] cs2max=0.69@3.9n0 pQCD=0.52
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 49.5% CFL@7n0= 72.2% | Dc5(CFL)=221.6[176.7,260.8] Dc7(CFL)=209.5 Dspl5(CFL)=18.1[13.4,21.8] Ms5=313.4[298.7,450.5]
  P4_Kp1        | gV 90%:[0.170,1.677] H 90%:[0.654,1.670] Kp 68%:[1.00,1.00] | Mmax=2.20[2.12,2.33] R14=12.05[11.80,12.30] R208=11.81 L14=392[339,461] cs2max=0.72@3.8n0 pQCD=0.55
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 40.5% CFL@7n0= 50.4% | Dc5(CFL)=229.7[197.3,255.5] Dc7(CFL)=234.1 Dspl5(CFL)=27.6[24.1,30.2] Ms5=424.7[315.4,450.5]
  P4_KpFree     | gV 90%:[0.252,1.681] H 90%:[0.651,1.687] Kp 68%:[0.31,1.66] | Mmax=2.20[2.11,2.33] R14=12.04[11.83,12.31] R208=11.78 L14=389[343,462] cs2max=0.71@3.9n0 pQCD=0.57
                | @nU:2SC=  0.0% CFL=  0.0% tr_star=  0.0% (tr=none) CFL@5n0= 41.6% CFL@7n0= 53.5% | Dc5(CFL)=225.5[192.5,259.3] Dc7(CFL)=227.2 Dspl5(CFL)=25.6[19.9,32.5] Ms5=415.4[311.6,450.5]

--- P1 Subpopulation Diagnostic (2SC vs CFL at n_U = 3.5 n0) ---
  P1_Kp0    @nU=2SC: n_acc= 924 (2.82%), prior Mmax med=1.84 (>=2.0Msun:  25.6%), prior (gV,H)=(0.28,1.20), ln<L>_sub=-17.933
  P1_Kp0    @nU=CFL: n_acc= 504 (1.54%), prior Mmax med=2.33 (>=2.0Msun: 100.0%), prior (gV,H)=(1.23,1.54), ln<L>_sub=-13.227
  P1_Kp1    @nU=2SC: n_acc=1660 (5.07%), prior Mmax med=2.08 (>=2.0Msun:  61.1%), prior (gV,H)=(0.44,1.18), ln<L>_sub=-14.565
  P1_Kp1    @nU=CFL: n_acc=  13 (0.04%), prior Mmax med=2.52 (>=2.0Msun: 100.0%), prior (gV,H)=(1.57,1.56), ln<L>_sub=-14.655
  P1_KpFree @nU=2SC: n_acc=1543 (4.71%), prior Mmax med=2.06 (>=2.0Msun:  59.0%), prior (gV,H)=(0.42,1.17), ln<L>_sub=-14.582
  P1_KpFree @nU=CFL: n_acc= 107 (0.33%), prior Mmax med=2.38 (>=2.0Msun: 100.0%), prior (gV,H)=(1.33,1.55), ln<L>_sub=-13.238

--- Bayes Factor Factorization: lnZ_raw = ln(f_acc) + lnZ_data ---
  Mode Kp0:
    P1    : f_acc= 4.36% (ln f_acc=-3.133) | lnZ_data=-14.252+/-0.079 | lnZ_data(+pQCD)=-15.617 | lnZ_raw=-17.385+/-0.084
    P2    : f_acc= 6.26% (ln f_acc=-2.771) | lnZ_data=-13.776+/-0.066 | lnZ_data(+pQCD)=-14.734 | lnZ_raw=-16.547+/-0.072
    P3    : f_acc=21.07% (ln f_acc=-1.557) | lnZ_data=-13.660+/-0.070 | lnZ_data(+pQCD)=-14.250 | lnZ_raw=-15.217+/-0.077
    P4    : f_acc=38.62% (ln f_acc=-0.951) | lnZ_data=-13.593+/-0.061 | lnZ_data(+pQCD)=-14.243 | lnZ_raw=-14.545+/-0.067
    P1_CFL: f_acc= 1.57% (ln f_acc=-4.155) | lnZ_data=-13.183+/-0.101 | lnZ_data(+pQCD)=-14.655 | lnZ_raw=-17.338+/-0.119
    Deltas (P4-P2): dlnZ_data=+0.183, dln_f=+1.819, dlnZ_raw=+2.002, dlnZ_pq=+0.491
    Deltas (P3-P2): dlnZ_data=+0.116, dln_f=+1.213, dlnZ_raw=+1.329, dlnZ_pq=+0.483
    Deltas (P4-P1): dlnZ_data=+0.658, dln_f=+2.182, dlnZ_raw=+2.840, dlnZ_pq=+1.374
  Mode Kp1:
    P1    : f_acc= 5.11% (ln f_acc=-2.975) | lnZ_data=-14.566+/-0.063 | lnZ_data(+pQCD)=-14.575 | lnZ_raw=-17.541+/-0.068
    P2    : f_acc= 6.98% (ln f_acc=-2.662) | lnZ_data=-13.878+/-0.066 | lnZ_data(+pQCD)=-14.568 | lnZ_raw=-16.540+/-0.072
    P3    : f_acc=20.68% (ln f_acc=-1.576) | lnZ_data=-13.519+/-0.073 | lnZ_data(+pQCD)=-14.046 | lnZ_raw=-15.095+/-0.079
    P4    : f_acc=35.25% (ln f_acc=-1.043) | lnZ_data=-13.542+/-0.060 | lnZ_data(+pQCD)=-14.139 | lnZ_raw=-14.584+/-0.067
    P1_CFL: f_acc= 0.03% (ln f_acc=-8.173) | lnZ_data=-15.011+/-0.327 | lnZ_data(+pQCD)=   -inf | lnZ_raw=-23.183+/-0.366
    Deltas (P4-P2): dlnZ_data=+0.337, dln_f=+1.619, dlnZ_raw=+1.956, dlnZ_pq=+0.430
    Deltas (P3-P2): dlnZ_data=+0.359, dln_f=+1.086, dlnZ_raw=+1.445, dlnZ_pq=+0.523
    Deltas (P4-P1): dlnZ_data=+1.024, dln_f=+1.932, dlnZ_raw=+2.956, dlnZ_pq=+0.437
  Mode KpFree:
    P1    : f_acc= 5.04% (ln f_acc=-2.989) | lnZ_data=-14.413+/-0.069 | lnZ_data(+pQCD)=-14.593 | lnZ_raw=-17.402+/-0.073
    P2    : f_acc= 6.82% (ln f_acc=-2.685) | lnZ_data=-13.874+/-0.044 | lnZ_data(+pQCD)=-14.398 | lnZ_raw=-16.560+/-0.048
    P3    : f_acc=21.09% (ln f_acc=-1.556) | lnZ_data=-13.479+/-0.069 | lnZ_data(+pQCD)=-14.108 | lnZ_raw=-15.035+/-0.075
    P4    : f_acc=35.99% (ln f_acc=-1.022) | lnZ_data=-13.551+/-0.043 | lnZ_data(+pQCD)=-14.108 | lnZ_raw=-14.573+/-0.048
    P1_CFL: f_acc= 0.29% (ln f_acc=-5.843) | lnZ_data=-13.445+/-0.154 | lnZ_data(+pQCD)=-14.855 | lnZ_raw=-19.289+/-0.185
    Deltas (P4-P2): dlnZ_data=+0.323, dln_f=+1.663, dlnZ_raw=+1.986, dlnZ_pq=+0.289
    Deltas (P3-P2): dlnZ_data=+0.395, dln_f=+1.129, dlnZ_raw=+1.524, dlnZ_pq=+0.289
    Deltas (P4-P1): dlnZ_data=+0.862, dln_f=+1.967, dlnZ_raw=+2.828, dlnZ_pq=+0.484

--- Within-Prescription K' Evidence Comparison (Kp1 - Kp0, KpFree - Kp0) ---
  P1    : Kp1-Kp0: dlnZ_data=-0.314, dlnZ_raw=-0.156, dlnZ_pq=+1.042 | Free-Kp0: dlnZ_data=-0.161, dlnZ_raw=-0.017
  P1_CFL: Kp1-Kp0: dlnZ_data=-1.828, dlnZ_raw=-5.845, dlnZ_pq=-inf | Free-Kp0: dlnZ_data=-0.262, dlnZ_raw=-1.951
  P2    : Kp1-Kp0: dlnZ_data=-0.102, dlnZ_raw=+0.007, dlnZ_pq=+0.166 | Free-Kp0: dlnZ_data=-0.098, dlnZ_raw=-0.013
  P3    : Kp1-Kp0: dlnZ_data=+0.141, dlnZ_raw=+0.122, dlnZ_pq=+0.205 | Free-Kp0: dlnZ_data=+0.181, dlnZ_raw=+0.182
  P4    : Kp1-Kp0: dlnZ_data=+0.052, dlnZ_raw=-0.040, dlnZ_pq=+0.104 | Free-Kp0: dlnZ_data=+0.042, dlnZ_raw=-0.028

--- Prior-Box Sensitivity Test (Sub-box gV in [0.40, 1.40], H in [1.15, 1.65]) ---
  Sub-box Kp0    | f_acc: P1= 8.2%, P2=20.2%, P3=35.4%, P4=37.8% | P4-P2: dlnZ_raw=+0.695 (full: +2.002), dlnZ_data=+0.069
  Sub-box KpFree | f_acc: P1= 9.7%, P2=16.6%, P3=32.5%, P4=31.7% | P4-P2: dlnZ_raw=+0.779 (full: +1.986), dlnZ_data=+0.133

--- Dataset & Nuclear-EOS Sensitivity Summary ---
  P1_Kp0     | Filter: gV=0.427 H=1.249 | NICER2: gV=1.172 H=1.541 | +pQCD: gV=1.034[0.887,1.158] H=1.518[1.500,1.545] | L<48 vs L>56: dH=-0.006, dgV=-0.024
  P1_Kp1     | Filter: gV=0.447 H=1.177 | NICER2: gV=0.672 H=1.272 | +pQCD: gV=0.630[0.517,0.803] H=1.282[1.228,1.325] | L<48 vs L>56: dH=-0.003, dgV=+0.034
  P1_KpFree  | Filter: gV=0.447 H=1.176 | NICER2: gV=0.691 H=1.259 | +pQCD: gV=0.626[0.471,0.847] H=1.248[1.164,1.321] | L<48 vs L>56: dH=+0.004, dgV=+0.002
  P2_Kp0     | Filter: gV=0.838 H=1.456 | NICER2: gV=1.106 H=1.533 | +pQCD: gV=0.922[0.808,1.078] H=1.491[1.445,1.532] | L<48 vs L>56: dH=+0.005, dgV=-0.012
  P2_KpFree  | Filter: gV=0.610 H=1.329 | NICER2: gV=0.957 H=1.451 | +pQCD: gV=0.826[0.515,1.030] H=1.417[1.161,1.494] | L<48 vs L>56: dH=+0.031, dgV=+0.128
  P3_Kp0     | Filter: gV=0.856 H=1.353 | NICER2: gV=0.922 H=1.442 | +pQCD: gV=0.774[0.515,0.971] H=1.400[1.075,1.539] | L<48 vs L>56: dH=+0.070, dgV=+0.132
  P3_KpFree  | Filter: gV=0.808 H=1.280 | NICER2: gV=0.875 H=1.395 | +pQCD: gV=0.757[0.461,0.956] H=1.335[1.040,1.494] | L<48 vs L>56: dH=+0.082, dgV=+0.108
  P4_Kp0     | Filter: gV=1.021 H=1.189 | NICER2: gV=1.137 H=1.251 | +pQCD: gV=0.880[0.423,1.188] H=1.343[0.797,1.675] | L<48 vs L>56: dH=-0.082, dgV=+0.013
  P4_KpFree  | Filter: gV=0.960 H=1.054 | NICER2: gV=1.077 H=1.099 | +pQCD: gV=0.831[0.403,1.155] H=1.135[0.797,1.611] | L<48 vs L>56: dH=-0.055, dgV=+0.059

--- Crossover & Nuclear Posteriors ---
  P1_Kp0    : psi1=1.50[1.50,1.50], psi2=3.50[3.50,3.50], L=44.1[40.1,52.2], Ksym=-124[-166,-57]
  P1_Kp1    : psi1=1.50[1.50,1.50], psi2=3.50[3.50,3.50], L=44.1[40.0,52.6], Ksym=-114[-161,-55]
  P1_KpFree : psi1=1.50[1.50,1.50], psi2=3.50[3.50,3.50], L=43.0[39.4,52.5], Ksym=-118[-164,-57]
  P2_Kp0    : psi1=1.64[1.40,1.87], psi2=4.83[4.17,5.28], L=44.6[39.7,54.1], Ksym=-124[-164,-61]
  P2_KpFree : psi1=1.58[1.39,1.85], psi2=4.74[3.97,5.31], L=44.6[39.7,53.7], Ksym=-118[-161,-57]
  P3_Kp0    : psi1=4.67[3.44,5.84], psi2=2.97[2.27,4.73], L=44.2[39.7,53.2], Ksym=-129[-166,-62]
  P3_KpFree : psi1=4.70[3.46,5.93], psi2=2.90[2.30,4.47], L=45.2[39.7,52.8], Ksym=-127[-165,-64]
  P4_Kp0    : psi1=731.84[563.43,853.74], psi2=151.81[83.06,245.95], L=43.9[39.7,51.3], Ksym=-137[-166,-81]
  P4_KpFree : psi1=743.16[573.56,849.92], psi2=151.60[89.30,243.32], L=43.8[39.5,51.2], Ksym=-135[-166,-76]

================================================================================================
ALL VERIFICATION CHECKS PASSED! Total runtime: 159.2 s
================================================================================================
```

## Sources

Only primary sources directly downloaded and inspected in full (LaTeX source and/or PDF) are listed:

1. G. Baym, T. Hatsuda, T. Kojo, P. D. Powell, Y. Song, and T. Takatsuka, *From hadrons to quarks in neutron stars: a review*, Rep. Prog. Phys. **81**, 056902 (2018), https://arxiv.org/abs/1707.04966, DOI: `10.1088/1361-6633/aaae14`.
2. T. Kojo, G. Baym, and T. Hatsuda, *Implications of NICER for neutron star matter: the QHC21 equation of state*, Astrophys. J. **934**, 46 (2022), https://arxiv.org/abs/2111.11919, DOI: `10.3847/1538-4357/ac7876`.
3. X. Grundler and B.-A. Li, *Bayesian Constraints on the Neutron Star Equation of State with a Smooth Hadron–Quark Crossover*, Phys. Rev. D **113**, 103012 (2026), https://arxiv.org/abs/2602.06696, DOI: `10.1103/pn2b-vls3`.
4. Y.-J. Huang and B. Gao, *Evidence for a Continuous Hadron–Quark Transition in Cold Dense Matter* (2026), https://arxiv.org/abs/2609.22450.
5. H. Abuki, G. Baym, T. Hatsuda, and N. Yamamoto, *The NJL model of dense three-flavor matter with axial anomaly: the low temperature critical point and BEC-BCS diquark crossover*, Phys. Rev. D **81**, 125010 (2010), https://arxiv.org/abs/1003.0408, DOI: `10.1103/PhysRevD.81.125010`.
6. T. Kojo, P. D. Powell, Y. Song, and G. Baym, *Phenomenological QCD equation of state for massive neutron stars*, Phys. Rev. D **91**, 045003 (2015), https://arxiv.org/abs/1412.1108, DOI: `10.1103/PhysRevD.91.045003`.
7. G. Baym, S. Furusawa, T. Hatsuda, T. Kojo, and H. Togashi, *New Neutron Star Equation of State with Quark-Hadron Crossover*, Astrophys. J. **885**, 42 (2019), https://arxiv.org/abs/1903.08963, DOI: `10.3847/1538-4357/ab441e`.
8. B. Gao, T. Minamikawa, T. Kojo, and M. Harada, *Impacts of anomaly on nuclear and neutron star equation of state based on a parity doublet model*, Phys. Rev. C **106**, 065205 (2022), https://arxiv.org/abs/2207.05970, DOI: `10.1103/PhysRevC.106.065205`.
9. X. Geng, K. Huang, H. Shen, L. Li, and J. Hu, *Crossover Equation of State Constrained by Astronomical Observations and pQCD* (2026), https://arxiv.org/abs/2604.08841.

## Comparison with known results

**Earlier submissions in `OpenRSI-Foundation/physics-commons`:** One earlier submission exists for `PC-3732` / `PC-003732`: **Issue #11750** (https://github.com/OpenRSI-Foundation/physics-commons/issues/11750), which is the prior version revised here. In response to review on #11750, this revision (i) separates accepted-prior astronomical evidence ($\ln\mathcal{Z}_{\rm data}$) from construction-filter volume ($\ln f_{\rm acc}$), retracting the claim of a strong astronomical preference for smooth crossovers over `Poly5`, and (ii) replaces CFL-forced matching in `P1` and `P2` with true three-phase thermodynamic ground-state matching (2SC/CFL/NQ) including first-order phase transitions above $n_U$, replacing the artificial `P1` collapse with the physical CFL$\to$2SC phase-regime switch.

| Study | Quark EOS & $K'$ | Nuclear EOS & Crossover | Inference Method & Data | Inferred $g_V/G$ | Inferred $H/G$ | Inferred $K'/K$ & Key Comparison |
|---|---|---|---|---|---|---|
| **Kojo et al. (`1412.1108`)** | HK-NJL, $K'=0, K$ (Figs. 6–7) | APR, fixed Poly5 $(2, 5)\,n_0$ | Deterministic curves | $g_V^{(1707)}=1.0$ | $1.5$ | Noted $K'=K$ raises $P(\varepsilon)$ and 2SC$\to$CFL occurs below $4n_0$; Figs. 6–7 reproduced to $<0.1\%$ |
| **QHC18 (`1707.04966`)** | HK-NJL, $K'\equiv 0$ | Togashi+APR, fixed Poly5 $(2, 5)\,n_0$ | Deterministic ($M_{\max}\ge 2\,M_\odot$) | $\gtrsim 0.7$–$0.8$ | $\sim 1.4$–$1.6$ | Table 4 quark $P(\xi)$ reproduced to $\le 0.99\%$; posed $K'$ & exhaustive bounds as open |
| **QHC19 (`1903.08963`)** | HK-NJL, $K'\equiv 0$ | Togashi, fixed Poly5 $(2, 5)\,n_0$ | Deterministic causality + $M_{\max}$ | $[0.60, 1.30]$ | $1.25 + 0.30\,g_V/G$ | Claimed $K'$ absorbable into $(g_V, H)$; refuted by our density-dependent Jacobians, $\pm 3\text{--}5\%$ residual tilt, and 2SC phase switch |
| **QHC21 (`2111.11919`)** | HK-NJL, $K'\equiv 0$ | $\chi$EFT/Togashi, fixed Poly5 $(1.5, 3.5)\,n_0$ | Deterministic ($M_{\max}\ge 2.08\,M_\odot$) | $[0.84, 1.42]$ | $[1.45, 1.59]$ | All 4 sets $A_\chi$–$D_\chi$ reproduced within $0.01\,M_\odot$; admitting $K'=K$ on the true ground state switches `P1` to 2SC at $3.5n_0$, shifting $(g_V, H)/G \to (0.632, 1.282)$ with $99\%$ pQCD survival |
| **Grundler & Li (`2602.06696`)** | Trace-anomaly meta-model (no NJL) | 6-param nuclear meta-model, $\tanh$ $P(\varepsilon)$ | MCMC vs. 2024–2025 NICER + GW170817 | N/A | N/A | Our `P4` reproduces $\bar{\varepsilon}\approx 730\text{--}743\text{ MeV/fm}^3$, $L\approx 44\text{ MeV}$ and yields microscopic $(g_V, H, K')$ posteriors with $r(g_V,H)\approx -0.41$ |
| **Geng et al. (`2604.08841`)** | HK-NJL, $K'\equiv 0$ | 3 RMF sets, fixed Poly5 $(2, 5)\,n_0$ | Deterministic + Komoltsev–Kurkela pQCD | $[0.68, 1.10]$ | $\simeq 1.5$ | Our `P2+pQCD` ($K'=0$) matches closely ($g_V/G = 0.922\,[0.808, 1.078]$, $H/G = 1.491\,[1.445, 1.532]$); we extend to $K'>0$ & ground-state 2SC matching |
| **Huang & Gao (`2609.22450`)** | HK-NJL, $K'\equiv 0$ ($B\neq 0$ & $B=0$) | PDM, Poly5 vs. Masuda BF | Nested sampling vs. 10D pQCD-trained EOS surrogate | Poly5: $\approx 0.43$; BF ($B=0$): $0.21^{+0.13}_{-0.11}$ | Poly5 ($B=0$): $1.44$; BF ($B=0$): $0.76^{+0.30}_{-0.25}$ | Their strong BF $>$ Poly5 preference ($\Delta\ln\mathcal{Z}=+3.93$ at $B=0$) uses a pQCD-trained EOS surrogate up to $8.75n_0$ at $K'=0$; direct astro data alone show $|\Delta\ln\mathcal{Z}_{\rm data}|\le 0.40$ between `P2`–`P4` |
| **This work (`PC-003732`, revised)** | **HK-NJL, $K'=0, K, [0,2K]$ (3-phase ground state)** | **Nuclear meta-model + `P1`–`P4`** | **Direct TOV+tidal Sobol Bayesian (J0348 + 4 NICER + GW170817 + pQCD)** | **`P1`: $0.664\,[0.473,1.098]$; `P2`: $0.951\,[0.610,1.202]$; `P3`: $0.914\,[0.504,1.300]$; `P4`: $1.088\,[0.520,1.552]$ ($K'$ free)** | **`P1`: $1.261\,[1.170,1.531]$; `P2`: $1.480\,[1.208,1.542]$; `P3`: $1.439\,[1.083,1.645]$; `P4`: $1.099\,[0.758,1.565]$ ($K'$ free)** | **Quantifies $K'$-driven CFL$\to$2SC phase switch in `P1` (and 2SC tail in `P2`), downward $H/G$ shifts across `P1`–`P4`, $r(g_V,H)$ sign flip, and separation of $\ln\mathcal{Z}_{\rm data}$ from filter volume $\ln f_{\rm acc}$** |

Two methodological comparisons merit explicit explanation:
1. **Why Huang & Gao (`2609.22450`) obtain strong $\Delta\ln\mathcal{Z}_{\rm BF - Poly5} = +3.93$ ($B=0$) and smaller `P3` $g_V/G$ ($0.21$) than our direct astrophysical inference ($|\Delta\ln\mathcal{Z}_{\rm data}| \le 0.40$, `P3` $g_V/G = 0.900$ or $0.774$ with `+pQCD`)**: First, `2609.22450` confronts models against a 10D PCA-KDE surrogate of a non-parametric EOS posterior that already embeds pQCD softening up to $8.75\,n_0$ (at fixed $K'=0$), which penalizes stiff $K'=0$ `Poly5` branches across $5\text{--}8.75\,n_0$; our direct pulsar/NICER/GW170817 likelihood probes only neutron-star masses, radii, and tidal deformabilities, where `P2`, `P3`, and `P4` fit the data comparably well once conditioned on causal EOSs. Second, `2609.22450` uses the stiffer Parity Doublet Model ($M_0 \approx 828\text{ MeV}$) hadronic sector at $2$–$4\,n_0$, reducing the vector repulsion needed to reach $M_{\max} > 2.1\,M_\odot$.
2. **Comparison with Gao et al. (`2207.05970`)**: Gao et al. varied the six-quark *chiral* anomaly $K$ (at $H=0, K'=0$), which enlarges the vacuum bag constant and softens $P(\varepsilon)$. By contrast, the finite-density *chiral–diquark* anomaly $K'$ leaves the $d_i=0$ chiral vacuum strictly unchanged ($\Omega_{\rm vac}$ is independent of $K'$) and acts solely inside paired quark phases—boosting 2SC pairing much more strongly than CFL, triggering the CFL$\to$2SC matching switch in fixed-window continuity, shifting bare $H/G$ downward across all four prescriptions, and inducing non-absorbable increases in $M_s$ and $\Delta_{ud}-\Delta_{ds}$.
